"""Run from the lane directory. All downloaded batches are cached for resumption."""
from common import *
import random
from scope import scope
def candidates():
    pools={}
    for topic in TOPICS:
        term=query(topic)+' AND randomized controlled trial[pt] AND "pubmed pmc"[filter] AND 2018:2026[dp] NOT (retracted publication[pt] OR published erratum[pt] OR preprint[pt] OR protocol[ti] OR meta-analysis[pt] OR (animals[mh] NOT humans[mh]))'
        ids=search('pubmed',term)
        print(topic,len(ids),flush=True)
        random.Random(10106).shuffle(ids)
        pools[topic]=ids
    return {i:t for t,v in pools.items() for i in v}
def records(pool,tag="records"):
    deny=excluded()
    rows=[]
    for j,ids in enumerate(batches(list(pool))):
        xml=ncbi('efetch','pubmed',id=','.join(ids),retmode='xml')
        for article in ET.fromstring(xml).findall('PubmedArticle'):
            a={x.get('IdType'):txt(x) for x in article.findall('./PubmedData/ArticleIdList/ArticleId')}
            pmid=txt(article.find('./MedlineCitation/PMID'))
            pmc=a.get('pmc','').split('.')[0]
            doi=a.get('doi','').strip().lower()
            types=[txt(x) for x in article.findall('.//PublicationType')]
            notes=[x.get('RefType') for x in article.findall('.//CommentsCorrections')]
            title=txt(article.find('.//ArticleTitle'))
            reason=None
            if doi in deny: reason='previous'
            elif not doi or not pmc: reason='missing_id'
            elif 'Randomized Controlled Trial' not in types or set(types)&{'Preprint','Retracted Publication','Published Erratum','Retraction of Publication'} or any(re.search('Erratum|Retract|Concern|Correct',s) for s in notes): reason='type_or_notice'
            elif re.search(r'\b(protocol|meta-analysis|systematic review)\b',title,re.I): reason='title'
            rows.append(dict(topic=pool[pmid],pmid=pmid,pmc=pmc,doi=doi,exclude=reason))
        if j%10==0: print('PubMed',len(rows),flush=True)
        write(CACHE/(tag+'.json'),rows)
    return rows
def extended(pool):
    extra={}
    for t in TOPICS:
        term=query(t,'tiab')+' AND randomized controlled trial[pt] AND "pubmed pmc"[filter] AND 2018:2026[dp] AND (randomized[ti] OR randomised[ti] OR placebo[ti]) NOT (retracted publication[pt] OR published erratum[pt] OR protocol[ti] OR preprint[pt] OR (animals[mh] NOT humans[mh]))'
        ids=search('pubmed',term)
        random.Random(106).shuffle(ids)
        group=[i for i in ids if i not in pool and i not in extra]
        print('additional',t,len(group),flush=True)
        extra.update({i:t for i in group[:{'Longevity':180,'Exercise':800,'Diet':700,'Supplements':1200}[t]]})
    write(RES/'additional_sample.json',extra)
    return records(extra,'extra')
def oa(rows):
    keep={r['pmc'][3:]:r for r in rows if not r['exclude']}
    eligible={}
    for ids in batches(list(keep),400):
        sel=set(search('pmc','('+' OR '.join(i+'[uid]' for i in ids)+') AND open access[filter]'))
        eligible.update({i:keep[i] for i in ids if i in sel})
    return eligible
def articles(raw):
    # Slice the original bytes so namespace prefixes, whitespace and entities survive.
    chunks=re.findall(rb'<article(?=[\s>]).*?</article>',raw,re.S)
    if len(chunks)!=len(ET.fromstring(raw)): raise ValueError('article boundaries')
    for b in chunks:
        e=ET.fromstring(b)
        ids={x.get('pub-id-type'):txt(x) for x in e.findall('./front/article-meta/article-id')}
        yield ids,e,b
def harvest(rows,limit=4650):
    eligible=oa(rows)
    print('OA',len(eligible),flush=True)
    corpus={}
    queried=[]
    parsed=[]
    deny=excluded()
    for ids in batches(list(eligible)):
        if len(corpus)>=limit: break
        raw=ncbi('efetch','pmc',id=','.join(ids),retmode='xml')
        queried.extend(ids)
        for info,e,b in articles(raw):
            i=info.get('pmcid','')[3:]
            parsed.append(i)
            if i not in eligible: continue
            r=eligible[i]
            doi=info.get('doi','').strip().lower()
            if doi!=r['doi'] or doi in deny or info.get('pmid')!=r['pmid']: continue
            if e.get('article-type')!='research-article' or e.find('body') is None: continue
            if any(re.search('retract|errat|correct|concern',x.get('related-article-type',''),re.I) for x in e.findall('.//related-article')): continue
            if not re.search(r'randomi[sz]|randomly|random allocation',txt(e.find('front'))+' '+txt(e.find('body')),re.I): continue
            if not scope(e,dict(r,title=txt(e.find('.//article-title')))) or len(corpus)>=limit: continue
            name=r['pmc']
            (CACHE/'xml'/(name+'.gz')).write_bytes(gzip.compress(b,compresslevel=1))
            corpus[name]=r
        print('PMC',len(queried),len(parsed),len(corpus),flush=True)
        write(CACHE/'corpus.json',corpus)
        write(CACHE/'counts.json',dict(pubmed_records=len(rows),previously_audited_dois=len({r['doi'] for r in rows if r['exclude']=='previous'}),pmc_oa_eligible=len(eligible),pmc_ids_queried=len(set(queried)),pmc_xml_downloaded=len(parsed),pmc_xml_parsed=len(set(parsed)),pmc_scanned=len(corpus)))
    return corpus
if __name__=='__main__':
    (CACHE/'xml').mkdir(exist_ok=True)
    if '--refresh' not in sys.argv and (RES/'pubmed_sample.json').exists():
        pool=read(RES/'pubmed_sample.json')
        rows=records(pool)
    elif '--cached' in sys.argv:
        rows=read(CACHE/'records.json')
        pool=read(CACHE/'pool.json')
    else:
        pool=candidates()
        write(CACHE/'pool.json',pool)
        rows=records(pool)
        write(RES/'pubmed_sample.json',pool)
    if '--first' in sys.argv: harvest(rows)
    else:
        extra=records(read(RES/'additional_sample.json'),'extra') if '--refresh' not in sys.argv and (RES/'additional_sample.json').exists() else extended(pool)
        corpus=harvest(rows+extra)
        write(RES/"corpus.json",corpus)
        from detectors import scan
        scan(corpus)
