"""Collect completed randomized trials, link publications, screen primary results."""
from common import *
from concurrent.futures import ThreadPoolExecutor
import argparse, hashlib, collections, math
URL='https://clinicaltrials.gov/api/v2/studies'
CONDITIONS={
 'cognition':'Alzheimer Disease|Dementia|Cognitive Decline|Mild Cognitive Impairment',
 'depression':'Depression|Major Depressive Disorder|MDD',
 'anxiety':'Anxiety|Generalized Anxiety Disorder|GAD|PTSD|Post Traumatic Stress Disorder|Panic Disorder|OCD|Obsessive Compulsive Disorder',
 'adhd':'ADHD|Attention Deficit Hyperactivity Disorder',
 'sleep':'Sleep|Insomnia|Sleep Disorders'
}
def pages(topic):
    params={'query.cond':' OR '.join('"'+w+'"' for w in CONDITIONS[topic].split('|')),
            'filter.overallStatus':'COMPLETED','filter.advanced':'AREA[DesignAllocation]RANDOMIZED AND AREA[HasResults]true',
            'pageSize':100,'countTotal':'true'}
    for i in range(100):
        path=CACHE/'registry'/f'{topic}_{i:03d}.json.gz'
        if not path.exists():
            res=get(URL,params,interval=.5)
            data=res.json()
            save(path,gzip.compress(res.content,compresslevel=2))
        else:data=json.loads(gzip.decompress(path.read_bytes()))
        if i==0:print(topic,data.get('totalCount'),flush=True)
        yield from data['studies']
        if not data.get('nextPageToken'):break
        params['pageToken']=data['nextPageToken']
    print(topic,'pages',i+1,flush=True)

def extract(s):
    p=s['protocolSection']
    if (p['statusModule']['overallStatus']!='COMPLETED' or not s.get('hasResults') or
        p['designModule'].get('designInfo',{}).get('allocation')!='RANDOMIZED'):return
    nct=p['identificationModule']['nctId']
    refs=p.get('referencesModule',{}).get('references',[])
    measures=s.get('resultsSection',{}).get('outcomeMeasuresModule',{}).get('outcomeMeasures',[])
    return dict(nctId=nct,title=p['identificationModule']['briefTitle'],conditions=p.get('conditionsModule',{}).get('conditions',[]),
        interventions=[i['name'] for i in p.get('armsInterventionsModule',{}).get('interventions',[]) if 'name' in i],
        protocolPrimary=p.get('outcomesModule',{}).get('primaryOutcomes',[]),
        primaryOutcomes=[m for m in measures if m.get('type')=='PRIMARY'],
        secondaryTitles=[m.get('title','') for m in measures if m.get('type')=='SECONDARY'],
        pmids=sorted({r['pmid'] for r in refs if r.get('pmid') and r.get('type') in ('RESULT','DERIVED')}),
        referencePMCIDs=sorted(set(re.findall(r'PMC\d{5,}',str([r for r in refs if r.get('type')!='BACKGROUND'])))))
def harvest(topic):
    return [row for s in pages(topic) if (row:=extract(s))]
def registry():
    trials={}
    with ThreadPoolExecutor(max_workers=3) as pool:
        for topic,group in zip(CONDITIONS,pool.map(harvest,CONDITIONS)):
            for r in group:
                trials.setdefault(r['nctId'],r).setdefault('topics',[]).append(topic)
    lines(OUT/'ctgov_studies.jsonl',trials.values())
    print('unique',len(trials),flush=True)
    return list(trials.values())

def lookup(ids):
    from scan_pmc_brain_psych import BASE,plain,EXCLUDE
    q='SRC:MED AND IN_PMC:Y AND OPEN_ACCESS:Y AND FIRST_PDATE:[2015-01-01 TO 2026-12-31] AND EXT_ID:('+' OR '.join(ids)+')'
    path=CACHE/'search'/('links_'+hashlib.sha256(q.encode()).hexdigest()[:14]+'.gz')
    if not path.exists():
        r=get(BASE+'search',dict(query=q,format='json',resultType='core',pageSize=1000,cursorMark='*'),interval=.5)
        r.json()
        save(path,gzip.compress(r.content,compresslevel=2))
    data=json.loads(gzip.decompress(path.read_bytes()))
    matches=[]
    for v in data['resultList']['result']:
        title=plain(v.get('title'))
        abstract=plain(v.get('abstractText'))
        types=v.get('pubTypeList',{}).get('pubType',[])
        if ('Journal Article' not in types or not v.get('doi') or 'letter' in types or v.get('pmid') not in ids or not v.get('pmcid') or v.get('isOpenAccess')!='Y' or
            EXCLUDE.search(title+' '+' '.join(types))): continue
        matches.append(dict(pmcid=v['pmcid'],pmid=v['pmid'],title=title,abstract=abstract,
                         doi=doi(v.get('doi')),pub_types=types,year=int(v.get('firstPublicationDate',v['pubYear'])[:4]),
                         ncts=sorted(set(re.findall(r'\bNCT\d{8}\b',abstract.upper())))))
    return matches

def publications(trials):
    ids=sorted(set(n for t in trials for n in t['pmids'] if n.isdigit()))
    blocked=exclusions()
    with ThreadPoolExecutor(max_workers=3) as ex:
        rows=[p for batch in ex.map(lookup,[ids[i:i+140] for i in range(0,len(ids),140)]) for p in batch if p['doi'] not in blocked]
    print('linked OA',len(rows),flush=True)
    lines(OUT/'ctgov_publications.jsonl',rows)
    return rows

from audit_pmc_tables import pval,txt,ET
from scan_pmc_brain_psych import xmlfile,fetch

def control_direction(m):
    """Only infer direction for a single two-group mean and explicit scale polarity."""
    groups=m.get('groups',[])
    if len(groups)!=2 or m.get('paramType') not in ('MEAN','LEAST_SQUARES_MEAN'):return
    control=[g['id'] for g in groups if re.search(r'\b(?:placebo|control|sham|usual care|waitlist)\b',g['title'],re.I)]
    if len(control)!=1:return
    desc=m.get('description','')
    if re.search(r'\b(?:change|difference|improvement|reduction|decrease|increase|percent)\b',m.get('title','')+' '+desc,re.I):return
    pol=set()
    for x in re.finditer(r'\b(higher|lower) (?:values?|scores?|numbers?)[^.]{0,45}?\b(worse|better|poorer|greater severity|more severe|improvement)\b',desc,re.I):
        pol.add((x[1].lower()=='higher')==(x[2].lower() in ('better','improvement')))
    if len(pol)!=1:return
    vals=[v for c in m.get('classes',[]) for b in c.get('categories',[]) for v in b.get('measurements',[])]
    if len(vals)!=2 or set(x['groupId'] for x in vals)!=set(x['id'] for x in groups):return
    try:values={v['groupId']:float(v['value']) for v in vals}
    except (KeyError,ValueError):return
    if len(set(values.values()))!=2 or not all(map(math.isfinite,values.values())):return
    higher=pol.pop()
    if (max if higher else min)(values,key=values.get)==control[0]:
        return dict(higher_better=higher,values=values,control=control[0],scale_description=desc)

def nulls(t):
    out=[]
    for m in t['primaryOutcomes']:
        direction=control_direction(m)
        vals=[]
        for a in m.get('analyses',[]):
            if re.search('INFERIORITY|EQUIVALENCE',a.get('nonInferiorityType','')):continue
            val=pval(a.get('pValue','').strip())
            if val:vals.append((val[0],a))
        if not direction and (not vals or any(sig for sig,a in vals)):continue
        out.append(dict(title=m['title'],timeFrame=m.get('timeFrame'),analyses=[a for sig,a in vals],
                   groups={g['id']:g['title'] for g in m.get('groups',[])},classes=m.get('classes',[]),control_favored=direction))
    return out

STOP=set('primary outcome measure measures endpoint end point change changes from baseline week weeks month months day days time total study group groups index questionnaire score scores scale difference between assessment assessed participants number severity symptoms patients treatment intervention after trial compared with placebo measured using were results mean improvement improved proportion percentage that this also overall hours rated reduction rating randomized health clinical effects effect significant significantly greater significantly more than reduced during follow final depression anxiety sleep disorder quality self reported'.split())
def tokens(s):
    return set(re.findall('[a-z]{3,}[0-9]*',s.lower()))-STOP
def overlap(s,titles):
    a=tokens(s)
    return max(((len(a&tokens(t))/max(3,len(tokens(t))),t) for t in titles),default=(0,''))
def sentences(text):
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+(?=[A-Z])',text) if 15<len(s)<1400]
PAPER_P=re.compile(r'\bp\s*([<≤=]\s*(?:0?\.\d+|0\b))',re.I)
BENEFIT=re.compile(r'\b(?:benefit\w*|improv\w*|reduc\w*|decreas\w*|superior|greater|lower|better|higher (?:response|remission)|favo[u]?r\w*)\b',re.I)
PRIMARY=re.compile(r'\bprimary (?:efficacy |clinical |study |composite )?(?:outcome|endpoint|end point|measure|objective)',re.I)
NEG=re.compile(r'\b(?:no|not|neither|nonsignificant|non-significant|failed|without|didn.t)\b',re.I)
ANCILLARY=re.compile(r'\b(?:post[- ]hoc|secondary (?:analysis|analyses|outcomes?)|subgroup|exploratory analysis|pooled|biomarker|predictors?|mediators?|moderators?|protocol|meta-analysis|systematic review)\b',re.I)
def evidence(pub,t,abnormal):
    if ANCILLARY.search(pub['title']) or len(pub['ncts'])>1 or (pub['ncts'] and t['nctId'] not in pub['ncts']):return
    if not re.search(r'randomi[sz]|clinical trial|controlled trial',pub['title']+' '+pub['abstract']+' '+' '.join(pub['pub_types']),re.I):return
    if re.search(r'\b(?:secondary analys[ie]s|post[- ]hoc analys[ie]s|pooled analysis)\b',pub['abstract'],re.I):return
    parts=[('abstract',s) for s in sentences(pub['abstract'])]
    path=xmlfile(pub['pmcid'])
    if path.exists():
        root=ET.fromstring(gzip.decompress(path.read_bytes()))
        for sec in root.findall('./body/sec'):
            title=txt(sec.find('title'))
            if re.search(r'\b(?:methods|results|findings|outcome measures)\b',title,re.I):
                for para in sec.iter('p'):
                    for s in sentences(txt(para)):
                        if PRIMARY.search(s) or re.search('results|findings',title,re.I) and re.search('between[- ]group|compared with|versus|than (?:the )?(?:control|placebo)',s,re.I):
                            parts.append((title,s))
    allprim=[m['title'] for m in t['primaryOutcomes']]
    hits=[]
    for section,s in parts:
        if (re.search(r'\bprimary (?:efficacy |clinical |study |composite )?(?:outcome|endpoint|end point|measure)s? (?:was|were|is|included|consisted)\b',s,re.I)
            and not re.search('significance|tested|analysis|analysed|analyzed|model|assessed with|powered',s,re.I)):
            ps,pt=overlap(s,allprim)
            ss,st=overlap(s,t['secondaryTitles'])
            if (ps==0 and len(tokens(s))>=3 and len(s)<430 and
                not re.search(r'\b(?:not met|missing|applied|were conducted|if the primary|were not|was at|were at|only considered|analysis set|baseline evaluation|anxiety level|randomized subjects)\b',s,re.I)):
                hits.append(dict(detector='possible_endpoint_switch',score=74 if ss>=.5 else 46,
                                 section=section,quote=s,closest_posted_secondary=st if ss>=.5 else None))
        if BENEFIT.search(s) and not NEG.search(s) and not re.search(r'within[- ]group|baseline differences|sensitivity analysis|key secondary|subgroup|associated with|meaningful within|stratified by',s,re.I):
            if re.search(r'baseline concentrations|in mice|lower baseline|higher baseline|compared to before|among control|bone density loss|significant difference between change',s,re.I):continue
            s=s.replace('·','.')
            pv=[v[0] for v in PAPER_P.finditer(s) if (parsed:=pval(v[1])) and parsed[0]]
            if not pv or any((q:=pval(m[1])) and not q[0] for m in PAPER_P.finditer(s)) and 'respectively' in s:continue
            if not re.search(r'between[- ]group|vs[.]? |compared|versus|than |relative to|primary (?:outcome|endpoint)',s,re.I):continue
            score=49+13*bool(PRIMARY.search(s))+8*bool(re.search('between[- ]group|vs[.]? |compared|versus|than |relative to',s,re.I))
            score+=6*bool(overlap(s,allprim)[0]>=.5)
            for item in abnormal:
                values={v.get('value','') for c in item['classes'] for b in c.get('categories',[]) for v in b.get('measurements',[])}
                if len(values)==2 and all('.' in v and re.search(r'(?<![.0-9])'+re.escape(v)+r'(?![.0-9])',s) for v in values):
                    score+=29
                    break
            hits.append(dict(detector='registry_vs_positive',section=section,quote=s,significant_p=pv,score=score))
    if not hits:return
    for h in hits:
        if h['detector']=='registry_vs_positive' and not overlap(h['quote'],allprim)[0]:
            h['score']-=18
            h['qualification']='Positive passage may concern a different or secondary endpoint.'
    best=max(hits,key=lambda x:x['score'])
    partial=len(abnormal)<len(t['primaryOutcomes'])
    score=best['score']+6*(t['nctId'] in pub['ncts'])-20*partial
    return dict(nctId=t['nctId'],pmcid=pub['pmcid'],pmid=pub['pmid'],title=pub['title'],doi=pub['doi'],
                detector=best['detector'],score=score,registry_evidence=abnormal,
                all_posted_primary=allprim,partial_primary_coverage=partial,
                paper_evidence=sorted(hits,key=lambda x:-x['score'])[:5],
                warning='Check analysis population, time, arm, secondary outcomes and registration history before interpreting.')
def screen(trials,pubs,mirror=False):
    corpus=read(OUT/'pmc_corpus_index.jsonl')
    lookup_pmc={r['pmcid']:r for r in pubs+corpus}
    lookup_pmid={r['pmid']:r['pmcid'] for r in pubs+corpus}
    corpus_ids={p['pmcid'] for p in corpus}
    by_nct=collections.defaultdict(set)
    for p in corpus:
        for n in p['ncts']:by_nct[n].add(p['pmcid'])
    if (OUT/'pmc_audit.jsonl').exists():
        for p in read(OUT/'pmc_audit.jsonl'):
            for n in p['ncts']:by_nct[n].add(p['pmcid'])
    flags=[]
    pending={p for t in trials if nulls(t) for p in t['pmids'] if p in lookup_pmid}
    with ThreadPoolExecutor(max_workers=8) as ex:
        for pid,n,err in ex.map(lambda x:fetch(lookup_pmc[lookup_pmid[x]],mirror),sorted(pending)):
            if err:print('text unavailable',pid,err)
    for t in trials:
        n=t['nctId']
        pmids={lookup_pmid[x] for x in t['pmids'] if x in lookup_pmid}
        linked=pmids|by_nct[n]|(set(t['referencePMCIDs'])&lookup_pmc.keys())
        t['pmcids']=sorted(linked)
        t['corpus_matches']=sorted(linked&corpus_ids)
        t['nct_matches']=sorted(by_nct[n])
        abnormal=nulls(t)
        if not abnormal:continue
        for pid in sorted(linked):
            pub=lookup_pmc[pid]
            if pid not in pmids and n not in pub['ncts'] and pid not in t['referencePMCIDs']:continue
            hit=evidence(pub,t,abnormal)
            if hit:
                hit['corpus_member']=pid in corpus_ids
                hit['link']=[k for k,v in [('reference PMID',pid in pmids),('abstract NCT',n in pub['ncts']),('full-text or abstract NCT',pid in by_nct[n]),('reference PMCID',pid in t['referencePMCIDs'])] if v]
                flags.append(hit)
    lines(OUT/'ctgov_studies.jsonl',trials)
    ids={h['nctId'] for h in flags}
    for path in (CACHE/'registry').glob('*.json.gz'):
        for s in json.loads(gzip.decompress(path.read_bytes()))['studies']:
            n=s['protocolSection']['identificationModule']['nctId']
            if n in ids:dump(RAW/'ctgov'/(n+'.json'),s)
    already={f['pmcid'] for f in json.loads((OUT/'pmc_flags.json').read_text())} if (OUT/'pmc_flags.json').exists() else set()
    with ThreadPoolExecutor(max_workers=8) as ex:
        for pid,nt,err in ex.map(lambda p:fetch(lookup_pmc[p],mirror),sorted({h['pmcid'] for h in flags})):
            if err:print(pid,err)
            elif pid not in already:save(RAW/'pmc_xml'/(pid+'.xml'),gzip.decompress(xmlfile(pid).read_bytes()))
    # Keep screening evidence available separately when manual checks rule out a direct conflict.
    excluded={
        'PMC8785267':'Matching week-three ADHD-RS-IV group means. Check p=.05 in the registry against p=.002 in the paper and confirm the analysis method.',
        'PMC12618238':'Positive passage is for the subset off antidopaminergic medications.',
        'PMC12501329':'Significant biomarkers are different from the prespecified cognitive and global measures.',
        'PMC9419328':'Beneficiary depression is distinct from adoption and sustainability outcomes.',
        'PMC13387169':'Emotional quality of life is distinct from pain interference.',
        'PMC8066344':'Caregiver strain is distinct from the registered ADHD rating scale.',
        'PMC12187955':'Different study (US POINTER) discussed in a linked publication.',
        'PMC4657576':'Two trials discussed. Diabetes incidence belongs to DPP.',
        'PMC4513328':'Citation does not establish the same trial.',
        'PMC4839171':'MRI ancillary study with its own primary outcome. Compare with its parent trial only as context.',
        'PMC10746966':'Registry interaction test and abstract comparison involve different contrasts.',
        'PMC13280705':'Positive comparison uses PTCI rather than the primary PCL-5.',
        'PMC12647318':'Sleep onset latency at six weeks differs from the six-month PSQI.',
        'PMC8157623':'CSF biomarkers differ from the primary verbal recall measure.'}
    for h in flags:
        if h['pmcid'] in excluded:h['review']=excluded[h['pmcid']]
        h['assessment']=('same reported group means' if h['pmcid']=='PMC8785267' else
            'ancillary study' if h['pmcid']=='PMC4839171' else
            'different contrast or endpoint' if h['pmcid'] in excluded else 'unresolved screen')
    flags.sort(key=lambda h:-h['score'])
    dump(OUT/'ctgov_screen.json',flags)
    flags=[h for h in flags if h['pmcid'] not in ('PMC12187955','PMC4657576','PMC4513328','PMC10162709','PMC10348976','PMC6818027','PMC13554978','PMC7770962','PMC12125640')
           and not (h['partial_primary_coverage'] and h['score']<50)
           and (h['detector']=='possible_endpoint_switch' or h['score']>=45)]
    dump(OUT/'ctgov_flags.json',flags)
    print('registry candidates',len(flags),'trials',len({h['nctId'] for h in flags}),flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--mirror',action='store_true')
    args=parser.parse_args()
    ts=registry()
    screen(ts,publications(ts),args.mirror)
