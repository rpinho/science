#!/usr/bin/env python3
"""Registry-first reporting audit. Run without options to fetch, or --cached for saved registry data."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import time

import requests
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw_sources/ctgov"
PMC = ROOT / "raw_sources/codex_epmc"
OUT = ROOT / "results"
INDEX = OUT / "codex_ctgov_index.json"
CT = "https://clinicaltrials.gov/api/v2/studies"
EP = "https://www.ebi.ac.uk/europepmc/webservices/rest"
DIETS = '("intermittent fasting" OR "time restricted eating" OR "time restricted feeding" OR "alternate day fasting" OR "ketogenic diet")'
WEIGHT = '(obesity OR "weight loss" OR "weight reduction" OR "weight management")'
QUERIES = {
    'GLP1': {'query.intr':'semaglutide OR tirzepatide OR liraglutide OR dulaglutide OR exenatide'},
    'SGLT2i': {'query.intr':'empagliflozin OR dapagliflozin'},
    'metformin': {'query.intr':'metformin'},
    'diet': {'query.term':DIETS},
    'obesity': {'query.cond':'obesity OR "weight loss" OR overweight'},
    'metabolic_terms': {'query.term': WEIGHT+' OR semaglutide OR tirzepatide OR liraglutide OR dulaglutide OR exenatide OR empagliflozin OR dapagliflozin OR metformin'},
    'weight': {'query.term':f'AREA[Condition]{WEIGHT} OR AREA[BriefTitle]{WEIGHT} OR AREA[InterventionName]{WEIGHT}'},
}
FILTER = {'filter.overallStatus':'COMPLETED', 'filter.advanced':
          'AREA[StudyType]INTERVENTIONAL AND AREA[DesignAllocation]RANDOMIZED AND AREA[HasResults]true'}
for folder in (RAW, PMC, OUT):
    folder.mkdir(parents=True,exist_ok=True)


def save(path, data):
    temp = path.with_suffix(path.suffix+'.codex_part')
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
    temp.replace(path)


def get(url, params=None, xml=False):
    for attempt in range(4):
        try:
            r = requests.get(url, params=params, timeout=30, headers={'User-Agent':'OpenScienceRegistryAudit/1.0'})
            r.raise_for_status()
            if xml:
                etree.fromstring(r.content,parser=etree.XMLParser(resolve_entities=False, no_network=True))
                return r.content
            return r.json()
        except (ValueError, requests.RequestException, etree.XMLSyntaxError) as exc:
            if attempt == 3 or getattr(getattr(exc,'response',None),'status_code',None) in (400,404):
                raise
            time.sleep(2**attempt)


def eligible(s):
    p = s['protocolSection']
    d = p['designModule']
    return (s.get('hasResults') is True and p['statusModule']['overallStatus']=='COMPLETED'
            and d['studyType']=='INTERVENTIONAL' and d['designInfo']['allocation']=='RANDOMIZED'
            and bool(s.get('resultsSection')))


def harvest(resume=False):
    index = {'started_utc':datetime.now(timezone.utc).isoformat(), 'api':CT, 'filter':FILTER,
             'queries':QUERIES, 'ids':{}}
    if resume:
        old = json.loads(INDEX.read_text())
        index['started_utc'] = old['started_utc']
        index['ids'] = {k:v for k,v in old['ids'].items() if old['queries'][k]==QUERIES.get(k) and old['filter']==FILTER}
    seen = set().union(*index['ids'].values())
    for group, query in QUERIES.items():
        if group in index['ids']:
            continue
        params = {**query, **FILTER, 'countTotal':'true', 'pageSize':70}
        ids = index['ids'][group] = []
        while True:
            page = get(CT, params)
            if not ids:
                total = page['totalCount']
            for study in page['studies']:
                nct = study['protocolSection']['identificationModule']['nctId']
                if not eligible(study):
                    raise ValueError(nct)
                ids.append(nct)
                if nct not in seen:
                    save(RAW / f'{nct}.json', study)
                    seen.add(nct)
            print(group, len(ids), '/', total, 'unique',len(seen), flush=True)
            if not page.get('nextPageToken'):
                break
            params['pageToken'] = page['nextPageToken']
            time.sleep(.2)
        if len(set(ids)) != total:
            raise ValueError('Registry count changed during download')
        save(INDEX,index)
    return index


def primary(study):
    return [o for o in study['resultsSection'].get('outcomeMeasuresModule',{}).get('outcomeMeasures',[])
            if o['type']=='PRIMARY']


def classify(x):
    m = re.fullmatch(r'(<=|>=|[<>≤≥=])?((?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?)',
                     re.sub(r'\s+','',str(x)).lower())
    if not m or not 0 <= (p:=float(m[2])) <= 1:
        return 'unknown'
    if m[1] in ('<','<=','≤'):
        return 'sig' if p < .05 or (p == .05 and m[1]=='<') else 'unknown'
    if m[1] in ('>','>=','≥'):
        return 'null' if p >= .05 else 'unknown'
    return 'null' if p >= .05 else 'sig'


def screen(index):
    ids = sorted(set().union(*index['ids'].values()))
    if len(ids)<600 or index['queries']!=QUERIES or index['filter']!=FILTER:
        raise ValueError('Registry index incomplete or stale')
    trials = {}
    for nct in ids:
        s = json.loads((RAW/f'{nct}.json').read_text())
        assert eligible(s) and s['protocolSection']['identificationModule']['nctId']==nct
        pro = s['protocolSection']
        outcomes = primary(s)
        ps = [[a.get('pValue') for a in o.get('analyses',[])] or [None] for o in outcomes]
        states = {classify(x) for row in ps for x in row}
        state = ('all_null' if states=={'null'} else 'any_significant' if 'sig' in states else 'incomplete')
        trials[nct] = dict(title=pro['identificationModule']['briefTitle'], groups=[g for g,ns in index['ids'].items() if nct in ns],
            state=state, primary=[dict(title=o['title'],time=o.get('timeFrame'),p_values=p)
                                 for o,p in zip(outcomes,ps)],
            pmids={r['pmid']:r.get('type') for r in pro.get('referencesModule',{}).get('references',[])
                   if r.get('pmid','').isdigit() and r.get('type')!='BACKGROUND'})
    print(Counter(t['state'] for t in trials.values()),flush=True)
    save(OUT/'codex_ctgov_screen.json',trials)
    return trials


def search(query, core):
    query = f'({query}) AND OPEN_ACCESS:y AND IN_PMC:y'
    key = hashlib.sha256((query+str(core)).encode()).hexdigest()
    cache = PMC/f'search_{key}.json'
    if cache.exists():
        return json.loads(cache.read_text())['results']
    cursor = '*'
    results = []
    while True:
        d = get(EP+'/search',dict(query=query,format='json',pageSize=100,cursorMark=cursor,
                                 resultType='core' if core else 'lite'))
        for r in d['resultList']['result']:
            results.append({k:r[k] for k in ['title','pmcid','pmid','doi','journalTitle','pubType',
                                             'pubTypeList','isOpenAccess','abstractText','pubYear','source'] if k in r})
        if len(results)>=d['hitCount']:
            break
        if not d.get('nextCursorMark') or cursor==d['nextCursorMark']:
            raise ValueError('incomplete Europe PMC search')
        cursor = d['nextCursorMark']
    save(cache,dict(query=query,results=results,utc=datetime.now(timezone.utc).isoformat()))
    return results


def batches(items,size):
    items = sorted(items)
    for i in range(0,len(items),size):
        yield items[i:i+size]


def find_articles(trials):
    reverse = defaultdict(set)
    for n,t in trials.items():
        for pid in t['pmids']:
            reverse[pid].add(n)
    jobs = [('refs',b) for b in batches(reverse,65)]
    jobs += [('abstract',b) for b in batches(trials,45)]
    jobs += [('full',[n]) for n,t in trials.items() if t['state']=='all_null']

    def lookup(job):
        how,b = job
        term = {'refs':'EXT_ID:', 'abstract':'TITLE_ABS:', 'full':''}[how]
        q = ' OR '.join(term+i for i in b)
        if how=='refs':
            q = 'SRC:MED AND ('+q+')'
        try:
            hits = search(q,how=='abstract')
        except Exception as exc:
            return [], str(exc)
        links = []
        for r in hits:
            if not r.get('pmcid') or r.get('isOpenAccess')!='Y':
                continue
            types = str(r.get('pubTypeList',r.get('pubType','')))
            if re.search(r'review|meta.analysis|editorial|comment\b|preprint|retracted|correction|letter\b',types,re.I):
                continue
            if re.search(r'meta.analysis|systematic review|study protocol|design and rationale|rationale and design|protocol for',r.get('title',''),re.I):
                continue
            if how=='refs':
                ids = reverse.get(r.get('pmid'),[])
            elif how=='abstract':
                ids = set(re.findall('NCT[0-9]{8}',(r.get('abstractText','')+r.get('title','')).upper())) & set(b)
            else:
                ids = b
            for n in ids:
                links.append((n,how,r))
        return links,None

    found = defaultdict(dict)
    errors = []
    with ThreadPoolExecutor(4) as pool:
        for i,(links,error) in enumerate(pool.map(lookup,jobs)):
            if error:
                errors.append([jobs[i],error])
            for n,how,r in links:
                entry = found[n].setdefault(r['pmcid'],dict(paths=[],metadata={}))
                entry['paths'].append(how)
                entry['metadata'].update(r)
            if i%50==0:
                print('Europe PMC',i,'/',len(jobs),'pairs',sum(map(len,found.values())),'errors',len(errors),flush=True)
    save(OUT/'codex_ctgov_links.json',dict(pairs=found,errors=errors))
    return found,errors


def xmlfile(pid):
    return PMC/(pid+'.xml')


def fetch_xml(pid):
    path = xmlfile(pid)
    if not path.exists():
        try:
            try:
                data = get(f'https://pmc-oa-opendata.s3.amazonaws.com/{pid}.1/{pid}.1.xml',xml=True)
            except requests.RequestException:
                bucket = 'https://pmc-oa-opendata.s3.amazonaws.com/'
                listing = get(bucket, {'list-type':2,'prefix':pid+'.'}, xml=True)
                keys = [el.text for el in etree.fromstring(listing).findall('.//{*}Key')
                        if el.text.endswith('.xml') and el.text.split('/')[-1].startswith(pid+'.')]
                if keys:
                    key = max(keys,key=lambda k:int(k.split('.')[1].split('/')[0]))
                    data = get(bucket+key,xml=True)
                else:
                    data = get(f'{EP}/{pid}/fullTextXML',xml=True)
            path.write_bytes(data)
        except Exception as e:
            return (pid,str(e))


def download(trials,found,cached=False):
    ids = sorted({p for n in found for p in found[n]},key=lambda p:p)
    priority = {p for n in found if trials[n]['state']=='all_null' for p in found[n]}
    ids.sort(key=lambda p:p not in priority)
    print('Full texts',len(ids),'including',len(priority),'for all-null trials',flush=True)
    errors = {}
    previous = OUT/'codex_ctgov_xml_errors.json'
    if cached and previous.exists():
        errors = {p:v for p,v in json.loads(previous.read_text()).items() if p in ids and not xmlfile(p).exists()}
        ids = [p for p in ids if p not in errors]
    with ThreadPoolExecutor(5) as pool:
        for i,result in enumerate(pool.map(fetch_xml,ids)):
            if result:
                errors.update([result])
            if i%100==0:
                print('XML',i,'/',len(ids),'errors',len(errors),flush=True)
    save(OUT/'codex_ctgov_xml_errors.json',errors)
    return errors


def plain(node):
    if node is None:
        return ''
    return ' '.join(''.join(node.itertext()).split())


def article(pid):
    tree = etree.parse(str(xmlfile(pid)),parser=etree.XMLParser(resolve_entities=False,no_network=True))
    root = tree.getroot()
    front = root.find('front/article-meta')
    if front is None:
        raise ValueError('no article-meta')
    abstract = ' '.join(plain(a) for a in front.findall('abstract') if a.get('abstract-type')!='graphical')
    conclusion = ' '.join(plain(p) for section in root.findall('body//sec')
                          if re.search(r'conclu|summary',plain(section.find('title')),re.I)
                          for p in section.findall('p'))
    paras = [plain(p) for p in root.findall('body//p')]
    if not conclusion:
        conclusion = ' '.join(p for p in paras if re.match(r'(in (summary|conclusion)|to conclude|in sum,)',p,re.I))
    ncts = set(re.findall(r'NCT\d{8}',(abstract+' '+' '.join(paras)).upper()))
    tables = []
    for table in root.findall('body//table-wrap'):
        rows = [[plain(cell) for cell in tr if cell.tag in ('td','th')] for tr in table.findall('.//tr')]
        if rows:
            tables.append(dict(label=plain(table.find('label')),caption=plain(table.find('caption')),
                               headers=' '.join(plain(x) for x in table.findall('.//thead//th')+table.findall('.//thead//td')),rows=rows))
    return dict(title=plain(front.find('title-group/article-title')),article_type=root.get('article-type'),
                journal=plain(root.find('front/journal-meta/journal-title-group/journal-title')),
                doi=plain(front.find('article-id[@pub-id-type="doi"]')),abstract=abstract,
                conclusion=conclusion,ncts=sorted(ncts),tables=tables)


P_RE = re.compile(r'(?<![a-z])p(?:[- ]?value|\s*(?:for\s+)?(?:interaction|trend))?\s*([<=>≤≥]=?)\s*((?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?)',re.I)
EFFECT = re.compile(r'improv|reduc|decreas|increas|lower|superior|benefi|efficac|greater|more likely|less likely|effectiv|weight loss|protect|better|attenuat',re.I)
NULL = re.compile(r'no (?:\w+ ){0,3}(?:differ|significan|improve|benefit|effect)|not (?:\w+ ){0,2}(?:significan|improve|differ|reduce|affect|superior)|similar (?:in|between)|failed to',re.I)


def signals(a):
    content = a['abstract']+' '+a['conclusion']
    ps = [m[1]+m[2] for m in P_RE.finditer(content.replace('·','.'))]
    return dict(sig=[p for p in ps if classify(p)=='sig'], null=[p for p in ps if classify(p)=='null'],
                benefit_language=bool(EFFECT.search(content)),null_language=bool(NULL.search(content)),
                significant_language=bool(re.search('significant',content,re.I)))


def words(s):
    stop = set('the from change over after with between baseline percent percentage weeks week months month participants number proportion mean difference score time intervention group total subjects level levels compared study treatment patients values'.split())
    s = re.sub(r'body mass index','bmi',s.lower())
    s = re.sub(r'glycated (?:hemoglobin|haemoglobin)|hemoglobin a1c','hba1c',s)
    return {w.rstrip('s') for w in re.findall(r'[a-z][a-z0-9]{2,}',s) if w not in stop}


def values(o):
    return [m['value'] for cl in o.get('classes',[]) for cat in cl.get('categories',[])
            for m in cat.get('measurements',[]) if m.get('value')]


def table_flags(study,a):
    # Triage only. The final numeric column is usable as a p-value only under a p header.
    for i,o in enumerate(primary(study)):
        ps = [x.get('pValue') for x in o.get('analyses',[])]
        states = {classify(x) for x in ps}
        vals = values(o)
        if not vals:
            continue
        for tab in a['tables']:
            if not re.search(r'\bp\b|p[- ]?value',tab['headers'],re.I):
                continue
            label = ''
            for row in tab['rows']:
                if row and not any(row[1:]):
                    label = row[0]
                    continue
                if len(row)<4:
                    continue
                p = re.sub(r'[†‡*§¶a-f]+$','',row[-1].strip()).strip()
                state = classify(p)
                if state=='unknown' or (states=={state}):
                    continue
                overlap = words(label+' '+row[0]) & words(o['title'])
                if not overlap:
                    continue
                nums = [re.search(r'[+−–-]?(?:\d*\.)?\d+',cell) for cell in row[1:-1]]
                nums = [float(re.sub('[−–]','-',m[0])) for m in nums if m]
                if len(nums)<2:
                    continue
                posted = [float(v) for v in vals if re.fullmatch(r'-?(?:\d*\.)?\d+',v)]
                if len(posted)<2 or sorted(nums)==sorted(posted):
                    continue
                yield dict(primary_index=i,registry_values=vals,registry_p=ps,label=tab['label'],row=row,
                           header=tab['headers'],section=label,caption=tab['caption'],
                           paper_p=p,shared_terms=sorted(overlap),opposite=('sig' if state=='null' else 'null') in states)


def independent_check(study,o):
    """Exploratory only. Cannot reconstruct adjusted models, paired or time-to-event tests."""
    from scipy.stats import fisher_exact,ttest_ind_from_stats
    if study['protocolSection']['designModule']['designInfo'].get('interventionModel')!='PARALLEL':
        return
    cats = [cat for cl in o.get('classes',[]) for cat in cl.get('categories',[])]
    if len(cats)!=1 or len(cats[0].get('measurements',[]))!=2 or len(o.get('groups',[]))!=2:
        return
    m = cats[0]['measurements']
    try:
        den = next(d for d in o['denoms'] if d['units'].lower()=='participants')
        sizes = {c['groupId']:int(c['value']) for c in den['counts']}
        n,k = [sizes[x['groupId']] for x in m]
        if min(n,k)<2:
            return
        a,b = [float(x['value']) for x in m]
        if o.get('paramType')=='MEAN' and o.get('dispersionType')=='STANDARD_DEVIATION':
            sd,se = [float(x['spread']) for x in m]
            if min(sd,se)<=0:
                return
            method = 'unadjusted Welch'
            p = ttest_ind_from_stats(a,sd,n,b,se,k,equal_var=False).pvalue
        elif o.get('paramType')=='COUNT_OF_PARTICIPANTS' and a.is_integer() and b.is_integer() and 0<=a<=n and 0<=b<=k:
            method = 'two-sided Fisher'
            p = fisher_exact([[a,n-a],[b,k-b]]).pvalue
        else:
            return
        if 0<=p<=1:
            return dict(method=method,p=float(p),n=[n,k])
    except (ValueError,KeyError,TypeError,StopIteration):
        return


def audit(trials,found):
    queue,flags,errors = [],[],{}
    stats = Counter()
    for n,links in sorted(found.items()):
        trial = trials[n]
        study = json.loads((RAW/f'{n}.json').read_text())
        outcomes = primary(study)
        for pid,r in links.items():
            if not xmlfile(pid).exists():
                continue
            try:
                a = article(pid)
            except (ValueError,etree.XMLSyntaxError) as exc:
                errors[pid] = str(exc)
                continue
            stats['pairs_parsed'] += 1
            if 'refs' not in r['paths'] and n not in a['ncts'] and 'abstract' not in r['paths']:
                continue
            stats['pairs_with_reference_or_text_link'] += 1
            if trial['state']=='all_null':
                s = signals(a)
                if s['sig'] or s['significant_language']:
                    queue.append(dict(nct=n,pmcid=pid,title=a['title'],paths=r['paths'],**s))
            if a['tables']:
                stats['pairs_with_tables'] += 1
            for flag in table_flags(study,a):
                if not flag['opposite']:
                    estimate = independent_check(study,outcomes[flag['primary_index']])
                    if not estimate or classify(estimate['p'])==classify(flag['paper_p']):
                        continue
                    flag['screen_estimate_only'] = estimate
                flags.append(dict(nct=n,pmcid=pid,**flag))
    save(OUT/'codex_ctgov_triage.json',dict(
        warning='Unreviewed search hits only. Links can be incidental. Row matches can be unrelated contrasts, baseline rows or other populations. Estimates are never posted p-values.',
        abstract_or_conclusion=queue,table_rows=flags,parse_errors=errors))
    return dict(**stats,language_hits=len(queue),table_row_hits=len(flags),parse_errors=len(errors))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def adjudicate(trials,found):
    # Manual reading supplies the claim interpretation. Never promote a keyword hit.
    reviews = json.loads(Path(__file__).with_name('codex_ctgov_review.json').read_text())
    candidates,stale = [],[]
    for row in reviews['included']:
        n,p = row['nct'],row['pmcid']
        path = RAW/f'{n}.json'
        if (p not in found.get(n,{}) or not xmlfile(p).exists() or
            digest(path)!=row['registry_sha256'] or digest(xmlfile(p))!=row['xml_sha256']):
            stale.append([n,p])
            continue
        trial = trials[n]
        meta = found[n][p]['metadata']
        a = article(p)
        assert trial['state']=='all_null' and a['article_type']=='research-article'
        assert a['doi'].lower()==meta['doi'].lower() and meta['isOpenAccess']=='Y'
        assert row['anchor'] in a['abstract'] and row['claim_p'] in signals(dict(abstract=a['abstract'],conclusion=''))['sig']
        assert row['primary_p']==[v for o in trial['primary'] for v in o['p_values']]
        candidates.append(dict(**row,doi=a['doi'],pmid=meta['pmid'],journal=a['journal'],title=a['title'],
            trial=trial['title'],primary=trial['primary'],queries=trial['groups'],
            link_paths=found[n][p]['paths'],reference_type=trial['pmids'].get(meta['pmid']),
            registry_url=f'https://clinicaltrials.gov/study/{n}?tab=results',
            paper_url=f'https://pmc.ncbi.nlm.nih.gov/articles/{p}/'))
    return candidates,stale,reviews['excluded_examples']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cached',action='store_true',help='Reuse registry and failed XML request log. Fetch uncached article data.')
    parser.add_argument('--verify-live',action='store_true',help='Recheck reviewed outcomes against live v2 records.')
    args = parser.parse_args()
    index = json.loads(INDEX.read_text()) if args.cached else harvest()
    trials = screen(index)
    found,search_errors = find_articles(trials)
    xml_errors = download(trials,found,args.cached)
    stats = audit(trials,found)
    candidates,stale,excluded = adjudicate(trials,found)
    stats.update(unique_trials=len(trials),by_state=Counter(t['state'] for t in trials.values()),
                 focused_by_state=Counter(t['state'] for t in trials.values() if t['groups']!=['metabolic_terms']),
                 by_query={k:len(v) for k,v in index['ids'].items()},trials_with_search_hits=len(found),
                 null_trials_with_search_hits=sum(trials[n]['state']=='all_null' for n in found),
                 unique_pmcids=len({p for links in found.values() for p in links}),
                 search_errors=len(search_errors),xml_errors=len(xml_errors))
    if args.verify_live:
        for row in candidates:
            live = get(CT+'/'+row['nct'])
            if not eligible(live) or primary(live)!=primary(json.loads((RAW/(row['nct']+'.json')).read_text())):
                raise ValueError('Changed registry outcomes for '+row['nct'])
            row['primary_checked_utc'] = datetime.now(timezone.utc).isoformat()
    result = dict(xml_unavailable=sorted(xml_errors),registry_started_utc=index['started_utc'],stats=stats,
        method=[
            'One record per NCT. All PRIMARY results measures and every associated analysis must have an unambiguous posted p >= 0.05 for the omission screen. This threshold alone does not determine noninferiority.',
            'Europe PMC open access with PMC ID via non-background registry PMIDs and NCT title/abstract queries. Also searched full text by NCT for all-null trials. Journal research articles reviewed for the shortlist.',
            'Ranked by relevance to the main trial report and specificity of the significant benefit. Omission refers to the abstract. Explicitly separate secondary reports may reasonably focus on other outcomes.',
            'Automated table triage uses shared endpoint terms, numeric cells and a possible last-column p-value under a table with a p header. Missing registry p-values can trigger exploratory independent-arm checks only. No exhaustive table reconciliation or supplementary file review.',
            'Screening signals do not establish misleading conduct. See codex_ctgov_triage.json for unadjudicated hits. Changed source files require re-review.'],
        candidates=candidates,stale_reviews=stale,excluded_examples=excluded)
    save(OUT/'codex_ctgov_candidates.json',result)
    print(json.dumps(stats,indent=2))
    print('Top Level-3 screening candidates by abstract omission (secondary reports labeled)')
    for row in candidates[:5]:
        print(row['nct'],row['doi'],row['pmcid'],'primary p',', '.join(row['primary_p']),row['report_type'],row['claim'],sep=' | ')
    print('No verified significance-flipping table contradiction in reviewed evidence.')
    if stale:
        print('Changed or unavailable sources, re-review required:',stale)


if __name__=='__main__':
    main()
