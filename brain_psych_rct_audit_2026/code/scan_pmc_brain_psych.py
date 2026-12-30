"""Build a stratified Europe PMC corpus, then cache JATS full text."""
from common import *
import argparse, html, hashlib, random, collections
from concurrent.futures import ThreadPoolExecutor, as_completed
from xml.etree import ElementTree as ET

BASE='https://www.ebi.ac.uk/europepmc/webservices/rest/'
EXCLUDE=re.compile(r'\b(?:retracted|retraction|erratum|corrigendum|correction|protocols?|editorial|preprint|expression of concern|withdrawn|commentary|letter to the editor)\b',re.I)
def plain(s):
    return ' '.join(html.unescape(re.sub('<[a-zA-Z/][^>]*>',' ',s or '')).split())
def records(topic):
    terms=' OR '.join(t if '*' in t else '"'+t+'"' for t in TOPICS[topic].split('|'))
    q=('OPEN_ACCESS:Y AND IN_PMC:Y AND SRC:MED AND FIRST_PDATE:[2015-01-01 TO 2026-12-31] '
       'AND (PUB_TYPE:"Randomized Controlled Trial" OR PUB_TYPE:"Clinical Trial" OR PUB_TYPE:"Meta-Analysis") '
       f'AND (TITLE:({terms}) OR (ABSTRACT:({terms}) AND TITLE:(randomized OR randomised OR "meta-analysis"))) '
       'NOT (PUB_TYPE:"Retracted Publication" OR PUB_TYPE:"Published Erratum" OR PUB_TYPE:"Retraction of Publication" OR TITLE:protocol)')
    cur='*'
    for i in range(2):
        params=dict(query=q,pageSize=1000,cursorMark=cur,resultType='core',format='json')
        path=CACHE/'search'/(topic+'_'+hashlib.sha256(json.dumps(params).encode()).hexdigest()[:12]+'.gz')
        if not path.exists():
            r=get(BASE+'search',params)
            d=r.json()
            save(path,gzip.compress(r.content,compresslevel=2))
        else: d=json.loads(gzip.decompress(path.read_bytes()))
        items=d['resultList']['result']
        print(topic,i,d['hitCount'],len(items),flush=True)
        yield from items
        nxt=d.get('nextCursorMark')
        if not nxt or cur==nxt or len(items)<1000: break
        cur=nxt


def collect(topic,blocked):
    pool={}
    for v in records(topic):
        pid=v.get('pmcid','')
        title=plain(v.get('title'))
        types=v.get('pubTypeList',{}).get('pubType',[])
        kinds=' '.join(types).lower()
        pubdoi=doi(v.get('doi'))
        if (not re.fullmatch('PMC[0-9]+',pid) or not title or pubdoi in blocked or
            v.get('isOpenAccess')!='Y' or v.get('inPMC')!='Y' or v.get('source')!='MED' or
            EXCLUDE.search(title+' '+kinds) or not re.search('clinical trial|randomized controlled trial|meta-analysis',kinds)
            or not 2015<=int(v.get('firstPublicationDate',v['pubYear'])[:4])<=2026): continue
        abstract=plain(v.get('abstractText'))
        ncts=sorted(set(re.findall(r'\bNCT\d{8}\b',(title+' '+abstract).upper())))
        keyterms=TOPICS[topic].replace('*','').replace('-','[- ]')
        if not re.search(r'\b(?:'+keyterms+r')',title+' '+abstract,re.I):continue
        if 'Journal Article' not in types or 'letter' in kinds or not pubdoi:continue
        if re.search(r'\b(mice|murine|rats?|rodents?|animal models?|animal studies|laboratory animals|zebrafish)\b',title+' '+abstract,re.I) and not re.search(r'\b(patients|participants|human subjects|clinical trials)\b',abstract,re.I):continue
        pool[pid]=dict(pmcid=pid,pmid=v.get('pmid'),doi=pubdoi,topic=topic,title=title,abstract=abstract,
                       journal=v.get('journalInfo',{}).get('journal',{}).get('title'),year=int(v.get('firstPublicationDate',v['pubYear'])[:4]),issue_year=int(v['pubYear']),
                       published=v.get('firstPublicationDate'),pub_types=types,ncts=ncts,
                       meta='meta-analysis' in kinds,rct='randomized controlled trial' in kinds,
                       title_match=bool(re.search(r'\b(?:'+keyterms+r')',title,re.I)))
    print('eligible',topic,len(pool),flush=True)
    return list(pool.values())

def index():
    blocked=exclusions()
    with ThreadPoolExecutor(max_workers=3) as ex:
        pools=dict(zip(TOPICS,ex.map(lambda t:collect(t,blocked),TOPICS)))
    rng=random.Random(2026)
    for pool in pools.values():
        rng.shuffle(pool)
        # Keep randomized and synthesis strata, including papers without abstract registrations.
        pool.sort(key=lambda x:(2*x['title_match']+x['rct']+bool(x['ncts'])+x['meta']),reverse=True)
    selected={}
    seen=set()
    for i in range(max(map(len,pools.values()))):
        for pool in sorted(pools.values(),key=len):
            if i>=len(pool): continue
            row=pool[i]
            if row['pmcid'] in selected or (row['doi'] and row['doi'] in seen): continue
            selected[row['pmcid']]=row
            seen.add(row['doi'])
            if len(selected)>=4250:break
        if len(selected)>=4250:break
    print('selected',len(selected),collections.Counter(r['topic'] for r in selected.values()),flush=True)
    if len(selected)<3000:raise ValueError('insufficient corpus')
    lines(OUT/'pmc_corpus_index.jsonl',selected.values())
    return list(selected.values())

def xmlfile(pid):return CACHE/'xml'/(pid+'.xml.gz')
def archive(pid,version=1):
    key=f'{pid}.{version}'
    return f'https://pmc-oa-opendata.s3.amazonaws.com/{key}/{key}.xml'

def fetch(row,mirror=False):
    pid=row['pmcid']
    dest=xmlfile(pid)
    try:
        if dest.exists():data=gzip.decompress(dest.read_bytes())
        else:
            if not mirror:
                try:data=get(BASE+pid+'/fullTextXML',interval=.2,attempts=2).content
                except requests.RequestException:mirror=True
            if mirror:
                try:data=get(archive(pid),interval=.12,attempts=3).content
                except requests.HTTPError as e:
                    if e.response.status_code!=404:raise
                    data=get(archive(pid,2),interval=.12,attempts=2).content
        root=ET.fromstring(data)
        if root.tag.split('}')[-1]!='article':raise ValueError('not an article')
        ids=[e.text for e in root.findall('./front/article-meta/article-id') if e.get('pub-id-type') in ('pmc','pmcid')]
        if ids and pid not in ['PMC'+str(n).removeprefix('PMC') for n in ids]:raise ValueError('ID mismatch')
        if not dest.exists():
            if mirror:save(dest.with_suffix('.sha256'),hashlib.sha256(data).hexdigest().encode())
            save(dest,gzip.compress(data,compresslevel=2))
        return pid,len(root.findall('.//table-wrap')),None
    except Exception as e:return pid,0,str(e)

def download(rows,target,mirror=False):
    # Interleave subject areas and prioritize registered RCTs and meta-analyses.
    rows=sorted(rows,key=lambda x: 2*(x['rct'] and bool(x['ncts']))+x['meta']+('table ' in x['abstract'].lower()),reverse=True)
    good,errors={},{}
    with ThreadPoolExecutor(max_workers=8) as ex:
        for i in range(0,len(rows),100):
            for f in as_completed([ex.submit(fetch,row,mirror) for row in rows[i:i+100]]):
                pid,n,error=f.result()
                if error:errors[pid]=error
                else:good[pid]=n
            print('attempted',min(i+100,len(rows)),'parsed',len(good),'with tables',sum(n>0 for n in good.values()),'errors',list(errors.values())[-1:],flush=True)
            dump(OUT/'xml_downloads.json',dict(tables=good,errors=errors))
            if len(good)>=target:break
    if len(good)<2500:raise RuntimeError('fewer than 2500 parsed XMLs')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--mirror',action='store_true',help='Use PMC OA directly during Europe PMC service disruption')
    p.add_argument('--reuse-index',action='store_true')
    p.add_argument('--target',type=int,default=4250)
    a=p.parse_args()
    rows=read(OUT/'pmc_corpus_index.jsonl') if a.reuse_index else index()
    if a.target:download(rows,a.target,a.mirror)
