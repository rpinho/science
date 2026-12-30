"""Shared query terms and network policy."""
import gzip, json, re, threading, time, requests
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
OUT, RAW, CACHE = (ROOT / k for k in ('results', 'raw_sources', 'cache'))
for d in [OUT,RAW/'pmc_xml',RAW/'ctgov',CACHE/'xml',CACHE/'search',CACHE/'registry']:
    d.mkdir(exist_ok=True,parents=True)
TOPICS = {
    'cognition': 'Alzheimer*|dementia|cognitive decline|cognitive impairment|anti-amyloid|lecanemab|donanemab|aducanumab|donepezil|memantine|cognitive training',
    'depression': 'depression|depressive disorder|depressive symptoms|MDD|SSRI|ketamine|esketamine|psilocybin|TMS|transcranial magnetic stimulation|CBT|cognitive behavioral therapy',
    'anxiety': 'anxiety|GAD|PTSD|posttraumatic stress|post-traumatic stress|panic disorder|OCD|obsessive compulsive',
    'adhd': 'ADHD|attention deficit|methylphenidate|amphetamine|atomoxetine',
    'sleep': 'sleep|insomnia|CBT-I|melatonin|orexin|suvorexant|lemborexant|daridorexant'
}

def doi(s):
    return re.sub(r'^(?:doi:\s*|https?://(?:dx\.)?doi\.org/)', '',unquote(s or '').lower().strip())

def exclusions():
    return {doi(s) for s in (ROOT.parent/'ALREADY_AUDITED_OR_POSTED_DOIS.txt').read_text().splitlines() if s.strip()}

def save(path, data):
    tmp=path.with_suffix(path.suffix+'.tmp')
    tmp.write_bytes(data)
    tmp.replace(path)

def dump(path,data):
    save(path,json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False).encode())

def lines(path,rows):
    save(path, ''.join(json.dumps(row,ensure_ascii=False,allow_nan=False)+'\n' for row in rows).encode())

def read(path):
    return [json.loads(s) for s in path.read_text().splitlines()]

lock=threading.Lock()
last=0
local=threading.local()
def get(url,params=None,interval=.25,attempts=4):
    global last
    if not hasattr(local,'client'):
        local.client=requests.Session()
        local.client.headers.update({'User-Agent':'OpenScienceTrialAudit/1.0 (research; public trial reporting)'})
    for i in range(attempts):
        with lock:
            time.sleep(max(0,last+interval-time.monotonic()))
            last=time.monotonic()
        try:
            r=local.client.get(url,params=params,timeout=30)
            r.raise_for_status()
            if not r.content: raise ValueError('empty response')
            return r
        except (requests.RequestException,ValueError) as e:
            if i==attempts-1 or getattr(getattr(e,'response',None),'status_code',0) in (400,404): raise
            delay=getattr(getattr(e,'response',None),'headers',{}).get('Retry-After','')
            time.sleep(max(2**i,int(delay) if delay.isdigit() else 0))
