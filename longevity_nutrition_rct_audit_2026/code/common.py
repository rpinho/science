import hashlib, gzip, json, re, sys, time, urllib.request, urllib.parse, urllib.error
from pathlib import Path
from xml.etree import ElementTree as ET
BASE=Path(__file__).resolve().parents[1]
CACHE=BASE/'.cache'
RES=BASE/'results'
RAW=BASE/'raw_sources'
EXCLUDE=BASE.parent/'ALREADY_AUDITED_OR_POSTED_DOIS.txt'
for path in [CACHE/'pubmed', CACHE/'pmc', CACHE/'ct', CACHE/'check', RES, RAW]:
    path.mkdir(exist_ok=True,parents=True)
def excluded():
    return {line.strip().lower() for line in EXCLUDE.read_text().splitlines() if line.strip()}
def write(path,data):
    tmp=path.with_suffix(path.suffix+'.part')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    tmp.replace(path)
def read(path):
    return json.loads(path.read_bytes())
def get(url,data=None,cache=None):
    if cache and cache.exists(): return gzip.decompress(cache.read_bytes())
    req=urllib.request.Request(url,urllib.parse.urlencode(data).encode() if data else None,
        headers={'User-Agent':'ResearchAudit/1.0','Accept-Encoding':'gzip'})
    for attempt in range(12):
        try:
            if 'eutils.ncbi' in url: time.sleep(.35)
            with urllib.request.urlopen(req,timeout=30) as r:
                raw=r.read()
                if r.headers.get('Content-Encoding')=='gzip': raw=gzip.decompress(raw)
            if not raw: raise ValueError('empty response')
            if cache:
                tmp=cache.with_suffix('.part')
                tmp.write_bytes(gzip.compress(raw,compresslevel=2))
                tmp.replace(cache)
            return raw
        except Exception as exc:
            if isinstance(exc,urllib.error.HTTPError) and exc.code<500 and exc.code!=429: raise
            if attempt==11: raise
            print('retry',url[:75],str(exc)[:90],flush=True)
            time.sleep(min(40,2**attempt))
def ncbi(method,db,**kw):
    data=dict(db=db,tool='nutrition_rct_audit',**kw)
    tag=hashlib.sha256(json.dumps(data).encode()).hexdigest()[:20]
    return get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'+method+'.fcgi',data,CACHE/db/(method+tag+'.gz'))
def batches(items,n=50):
    for i in range(0,len(items),n): yield items[i:i+n]
def txt(e):
    return ' '.join(''.join(e.itertext()).split()) if e is not None else ''
def search(db,term):
    out=json.loads(ncbi('esearch',db,term=term,retmode='json',retmax=9999))['esearchresult']
    if len(out['idlist'])!=int(out['count']): raise ValueError(out['count'])
    return out['idlist']
TOPICS={
'Longevity':'nicotinamide riboside|nicotinamide mononucleotide|NMN|NAD+|resveratrol|fisetin|quercetin|senolytic*|rapamycin|metformin',
'Exercise':'resistance exercise|strength training|resistance training|HIIT|interval training|aerobic training|aerobic exercise|endurance training|endurance exercise|weight training|resistance band*|resistance-type exercise',
'Diet':'ketogenic|low carb*|low-carbohydrate|carbohydrate restriction|Mediterranean|intermittent fasting|time restricted|time-restricted|plant based|plant-based|high protein|high-protein|vegan diet|protein enriched|alternate day fasting',
'Supplements':'vitamin D|vitamin D3|cholecalciferol|calcifediol|omega-3|omega 3|fish oil|DHA|EPA|eicosapentaenoic|docosahexaenoic|creatine|melatonin|collagen|magnesium|probiotic*|synbiotic*|curcumin|turmeric|berberine|ashwagandha|withania somnifera|zinc|coenzyme Q10|CoQ10|ubiquinol'}
def query(topic,field='ti'):
    terms=' OR '.join('"'+t+'"['+field+']' for t in TOPICS[topic].split('|') if t!='metformin')
    if topic=='Longevity': terms+=' OR (metformin['+field+'] AND (aging[tiab] OR ageing[tiab] OR healthspan[tiab] OR frailty[tiab]))'
    return '('+terms+')'
