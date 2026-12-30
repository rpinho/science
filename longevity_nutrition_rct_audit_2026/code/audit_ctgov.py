"""Registry screening with separate discovery and article linkage denominators."""
from common import *
URL='https://clinicaltrials.gov/api/v2/studies'
def api(params):
    url=URL+'?'+urllib.parse.urlencode(params)
    path=CACHE/'ct'/(hashlib.sha256(url.encode()).hexdigest()[:24]+'.gz')
    try: return json.loads(get(url,cache=path))
    except urllib.error.HTTPError as exc:
        print(exc.code,exc.read(250)); raise
def nct(s):
    return s['protocolSection']['identificationModule']['nctId']
def relevant(s):
    p=s['protocolSection']
    names=[p['identificationModule'].get('briefTitle','')]
    names.extend(x.get('name','') for x in p.get('armsInterventionsModule',{}).get('interventions',[]))
    pattern=r'\b(?:exercis\w*|aerobic|weight lifting|endurance training|resistance training|strength training|running|physical activity|walking|cycle training|interval training|hiit|nutrition\w*|diet\w*|caloric restriction|calorie restriction|ketogenic|mediterranean diet|fasting|time.restricted eating|plant.based|protein supplement\w*|vitamin d[23]?|cholecalciferol|calcifediol|omega.3|fish oil|dha|epa|docosahexaenoic|eicosapentaenoic|creatine|melatonin|collagen peptides|magnesium|probiotic\w*|synbiotic\w*|curcumin|turmeric|berberine|ashwagandha|withania|zinc|coenzyme q10|coq10|ubiquinol|nicotinamide riboside|nicotinamide mononucleotide|nmn|resveratrol|rapamycin|senolytics?|fisetin|quercetin)\b'
    return any(re.search(pattern,x,re.I) for x in names) or ('metformin' in str(names).lower() and re.search('aging|ageing|healthspan',str(names),re.I))
def discovery():
    trials={}
    for group,terms in {**TOPICS,'Titles':'exercise','Additional':'exercise|physical activity|diet|nutrition|strength exercise|training program|supplementation|weight lifting|endurance|aerobics|dietary supplement|calorie restriction'}.items():
        tokens=[t.replace('*','') for t in terms.split('|') if t not in ['metformin','EPA','DHA','NAD+']]
        query='('+' OR '.join('"'+t+'"' for t in tokens)+')'
        if group=='Longevity': query+=' OR (metformin AND (aging OR healthspan))'
        params={'query.intr':query,'filter.overallStatus':'COMPLETED',
                'filter.advanced':'AREA[StudyType]INTERVENTIONAL AND AREA[DesignAllocation]RANDOMIZED AND AREA[CompletionDate]RANGE[2018-01-01, 2026-12-31] AND AREA[HasResults]true',
                'pageSize':100,'countTotal':'true'}
        if group=='Titles':
            params.pop('query.intr')
            params={'query.titles':'(exercise OR "physical activity" OR diet OR nutrition OR "resistance training" OR walking OR vitamin OR omega-3 OR probiotic OR fasting OR "aerobic training")',**params}
        seen=0
        while True:
            response=api(params)
            for s in response['studies']:
                if relevant(s) and any(x.get('type')=='PRIMARY' and x.get('reportingStatus')=='POSTED' for x in s.get('resultsSection',{}).get('outcomeMeasuresModule',{}).get('outcomeMeasures',[])):
                    trials[nct(s)]=s
                    seen+=1
            print(group,response.get('totalCount'),seen,len(trials),flush=True)
            if not response.get('nextPageToken'): break
            params['pageToken']=response['nextPageToken']
    return trials
def words(s):
    stop=set('with from between among change changes baseline week weeks months month after outcome primary outcomes endpoint trial intervention groups group study difference compared time participants were score scores'.split())
    return set(re.findall(r'[a-z0-9]{3,}',s.lower()))-stop
def similarity(a,b):
    x,y=words(a),words(b)
    return len(x&y)/max(1,min(len(x),len(y)))
def sig(s):
    m=re.fullmatch(r'\s*([=<>]?)\s*(0?\.\d+|1|0)\s*',s)
    if not m: return None
    return True if m[1]!='>' and (float(m[2])<.05 or (m[1]=='<' and float(m[2])==.05)) else False if m[1]!='<' and float(m[2])>=.05 else None
def pub_primary(name):
    from detectors import paper
    e=paper(name)
    return [s for x in e.findall('.//abstract//p')+e.findall('./body//p') if x.find('.//table-wrap') is None for s in re.split(r'(?<=[.!?])\s+',txt(x)) if re.search(r'\bprimary (?:efficacy |clinical |study )?(?:outcome|end[ -]?point|measure)',s,re.I)]
def audit():
    trials=discovery()
    broad=set(trials)
    links=read(RES/'nct_links.json')
    for ids in batches(sorted(set(links)-broad)):
        response=api({'filter.ids':','.join(ids),'pageSize':50})
        trials.update({nct(s):s for s in response['studies']})
    missing=sorted(set(links)-trials.keys())
    for i in missing:
        try: trials[i]=json.loads(get(URL+'/'+i,cache=CACHE/'ct'/(i+'.gz')))
        except urllib.error.HTTPError as err:
            if err.code not in [400,404]: raise
    hits=[]
    rows=[]
    pub={}
    for i,s in sorted(trials.items()):
        p=s['protocolSection']
        registered=[x['measure'] for x in p.get('outcomesModule',{}).get('primaryOutcomes',[])]
        outcomes=s.get('resultsSection',{}).get('outcomeMeasuresModule',{}).get('outcomeMeasures',[])
        posted=[x for x in outcomes if x.get('type')=='PRIMARY']
        labels=[x['title'] for x in posted]
        secondary=[x['title'] for x in outcomes if x.get('type')=='SECONDARY']
        ps=[(x['title'],a['pValue']) for x in posted for a in x.get('analyses',[]) if a.get('pValue')]
        rows.append(dict(nct=i,discovery=i in broad,pmcs=links.get(i,[]),registered=registered,posted=labels,primary_p=ps))
        for label in registered:
            if posted and max(similarity(label,t) for t in labels)<.35 and any(similarity(label,t)>=.8 for t in secondary):
                hits.append(dict(nct=i,reason='protocol_primary_matches_posted_secondary',measure=label,posted=labels))
        for name in links.get(i,[]):
            if name not in pub: pub[name]=pub_primary(name)
            for line in pub[name]:
                if registered and max(similarity(line,t) for t in registered)<.25 and any(similarity(line,t)>.7 for t in secondary):
                    hits.append(dict(nct=i,pmc=name,reason='publication_primary_matches_posted_secondary',line=line,registered=registered))
                for title,pval in ps:
                    if similarity(line,title)<.5 or sig(pval) is None: continue
                    for val in re.findall(r'\bp\s*([<>=]\s*0?\.\d+)',line,re.I):
                        if sig(val) is not None and sig(pval)!=sig(val):
                            hits.append(dict(nct=i,pmc=name,reason='primary_p_contrast',line=line,posted=title,p_value=pval))
    write(RES/'registry_screen.json',[dict(nct=r['nct'],discovery=r['discovery'],pmcs=r['pmcs'],registered_primary_count=len(r['registered']),posted_primary_count=len(r['posted']),primary_p_count=len(r['primary_p'])) for r in rows])
    write(RES/'registry_review.json',hits)
    count=dict(discovery_completed_with_results=len(broad),nct_ids_extracted=len(links),nct_ids_resolved=len(links.keys()&trials.keys()),unresolved=sorted(links.keys()-trials.keys()),linked_with_posted_primary=sum(bool(r['pmcs'] and r['posted']) for r in rows),unique_trials_scanned=len(trials),with_primary_p=sum(bool(r['primary_p']) for r in rows),articles_with_primary_statements=sum(bool(v) for v in pub.values()),raw_hits=len(hits))
    write(CACHE/'ct_counts.json',count)
    print(count)
if __name__=='__main__': audit()
