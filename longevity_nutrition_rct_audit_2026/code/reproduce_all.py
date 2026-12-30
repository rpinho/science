"""Offline verification. Run with Python 3.10+ from any directory. No external packages."""
import hashlib, json, math, re, sys
from pathlib import Path
from xml.etree import ElementTree as ET
from math import exp, log, log1p, sqrt, lgamma, erfc, fsum

def exact(a,n,b,m):
    if not (0<=a<=n and 0<=b<=m and n*m>0): raise ValueError('invalid table')
    s=a+b
    total=n+m
    if s in (0,total): return dict(fisher=1.,pearson=1.,yates=1.)
    def lc(x,k): return lgamma(x+1)-lgamma(k+1)-lgamma(x-k+1)
    def weight(i): return lc(n,i)+lc(m,s-i)
    # Sum all hypergeometric masses no larger than the observed mass.
    w0=weight(a)
    mode=max(0,s-m,min(n,s,int((n+1)*(s+1)/(total+2))))
    peak=weight(mode)
    masses=[weight(i)-peak for i in range(max(0,s-m),min(n,s)+1)]
    pf=fsum(exp(w) for w in masses if w<=w0-peak+1.e-8)/fsum(exp(w) for w in masses)
    d=abs(a*m-b*n)
    scale=sqrt(total/(2*n*m*s*(total-s)))
    return dict(fisher=pf,pearson=erfc(d*scale),yates=erfc(max(d-total/2,0)*scale))

def beta_cf(a,b,x):
    def guard(v): return v if abs(v)>1e-300 else 1e-300
    c=1.
    d=1/guard(1-(a+b)*x/(a+1))
    result=d
    for m in range(1,10001):
        t=a+2*m
        for q in (m*(b-m)*x/((t-1)*t),-(a+m)*(a+b+m)*x/(t*(t+1))):
            d=1/guard(1+q*d)
            c=guard(1+q/c)
            step=d*c
            result*=step
        if abs(step-1)<2.e-14: return result
    raise ArithmeticError('beta fraction did not converge')
def t_probability(t,df):
    a=df/2
    b=.5
    x=df/(df+t*t)
    if x>=1: return 1.
    if x<=0: return 0.
    v=exp(lgamma(a+b)-lgamma(a)-lgamma(b)+a*log(x)+b*log1p(-x))
    return v*beta_cf(a,b,x)/a if x<(a+1)/(a+b+2) else 1-v*beta_cf(b,a,1-x)/b
def means(x,s,n,y,r,m):
    v,w=s*s/n,r*r/m
    df=n+m-2
    se=sqrt(((n-1)*s*s+(m-1)*r*r)/df*(1/n+1/m))
    wd=(v+w)**2/(v*v/(n-1)+w*w/(m-1))
    t=(x-y)/se
    u=(x-y)/sqrt(v+w)
    return dict(student=t_probability(t,df),welch=t_probability(u,wd),
                student_t=t,welch_t=u,student_df=df,welch_df=wd)

def txt(e):
    return ' '.join(''.join(e.itertext()).split()) if e is not None else ''
NUM=r'[+\-]?(?:\d+(?:\.\d+)?|\.\d+)'
def norm(s):
    return re.sub(r'\s+',' ',s.translate(str.maketrans('−–—‐‑﹣，％','------,%'))).strip()
def grid(table):
    pending={}
    for tr in table.findall('.//tr'):
        row={}
        for col,(left,text) in list(pending.items()):
            row[col]=text
            if left==1: del pending[col]
            else: pending[col]=(left-1,text)
        i=0
        for x in tr:
            if x.tag not in ('th','td'): continue
            while i in row: i+=1
            for _ in range(min(100,int(x.get('colspan','1') or 1))):
                row[i]=txt(x)
                left=int(x.get('rowspan','1') or 1)-1
                if left>0: pending[i]=(left,txt(x))
                i+=1
        yield [row.get(j,'') for j in range(max(row,default=-1)+1)]
def header(t):
    h=list(grid(t.find('thead'))) if t.find('thead') is not None else list(grid(t))[:1]
    return [' '.join(dict.fromkeys(r[i] for r in h if len(r)>i)).strip() for i in range(max(map(len,h),default=0))]
def size(s):
    m=re.search(r'(?i)(?:\bn|(?<=\d)n|(?<=\))n|(?<=[a-z])n(?=\s*=))\.?\s*[:=]?\s*(\d[\d,]*)',s)
    if m: return int(m[1].rstrip(',').replace(',',''))
def countval(s):
    m=re.fullmatch(r'(\d[\d,]*)\s*\(\s*(\d+(?:\.\d+)?)\s*%?\s*\)\s*[*a-z†‡]*',norm(s))
    if m: return int(m[1].replace(',','')),float(m[2])
def meanval(s):
    m=re.fullmatch(r'('+NUM+r')\s*(?:±|\+/-|\()\s*('+NUM+r')\s*\)?\s*[a-z*†‡#]*',norm(s))
    if m and float(m[2])>=0: return float(m[1]),float(m[2])
ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/'results'
RAW=ROOT/'raw_sources'
def load(path): return json.loads(path.read_bytes())
def require(ok,where):
    if not ok: raise ValueError(where)
def authors(e):
    out=[]
    for a in e.findall('./front/article-meta//contrib'):
        ref=a.find('xref[@ref-type="corresp"]')
        if ref is None and a.get('corresp')!='yes': continue
        name=txt(a.find('name/given-names'))+' '+txt(a.find('name/surname'))
        mail=a.find('.//email')
        if mail is None:
            choices=[x for x in e.findall('.//corresp') if ref is None or x.get('id')==ref.get('rid')]
            require(len(choices)==1,name)
            mail=choices[0].find('.//email')
        require('@' in txt(mail),name)
        out.append(dict(name=name,email=txt(mail)))
    require(out,'corresponding author')
    return out
def vrs(n,mu,sd):
    """Exhaust the frequency vectors of n integer grades in {0,1,2,3}."""
    out=set()
    for a in range(n+1):
        for b in range(n-a+1):
            for c in range(n-a-b+1):
                total=a+2*b+3*c
                avg=total/n
                s=math.sqrt((a+4*b+9*c-total*avg)/(n-1))
                if abs(avg-mu)<=.05000001 and abs(s-sd)<=.05000001:
                    out.add((avg,s))
    return sorted(out)
def interval(text):
    nums=re.findall(r'\d+(?:\.\d+)?',text.replace('95%',''))
    value,lo,hi=map(float,nums)
    require(0<=lo<hi and (value<lo or value>hi),text)
    return dict(printed=text,estimate=value,lower=lo,upper=hi,contains_one=lo<=1<=hi,
                outside_by=max(lo-value,value-hi),direction='below' if value<lo else 'above')
def compute(name,spec):
    raw=(RAW/(name+'.xml')).read_bytes()
    e=ET.fromstring(raw)
    full=txt(e)
    meta=e.find('./front/article-meta')
    ids={x.get('pub-id-type'):txt(x) for x in meta.findall('article-id')}
    require(ids['pmcid']==name,name)
    for quote in [spec['methods'],*spec['quotes'],*spec.get('ci_text',[])]:
        require(quote in full,name+' missing '+quote)
    item=dict(pmcid=name,pmid=ids['pmid'],doi=ids['doi'].lower(),title=txt(meta.find('title-group/article-title')),
              journal=txt(e.find('./front/journal-meta/journal-title-group/journal-title')),
              year=int(txt(meta.find('pub-date/year'))),corresponding_authors=authors(e),
              xml_sha256=hashlib.sha256(raw).hexdigest(),**spec)
    item['registry']=[]
    for i in sorted(set(re.findall(r'(?i)\bNCT\s*([0-9]{8})\b',raw.decode()))):
        nct='NCT'+i
        path=RAW/(nct+'.json')
        rec=load(path)['protocolSection']
        require(rec['identificationModule']['nctId']==nct,nct)
        item['registry'].append(dict(nct=nct,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
             primary=[a['measure'] for a in rec.get('outcomesModule',{}).get('primaryOutcomes',[])]))
    if 'table' in spec:
        w=e.findall('.//table-wrap')[spec['table']]
        t=w.find('.//table')
        h=header(t)
        rows=list(grid(t))
        item['printed']=dict(label=txt(w.find('label')),caption=txt(w.find('caption')),
                headers=h,footnotes=txt(w.find('table-wrap-foot')),cells=[rows[i] for i in spec['rows']])
    calc={}
    if 'ci_text' in spec: calc['intervals']=[interval(q) for q in spec['ci_text']]
    if 'ci_column' in spec: calc['intervals']=[interval(rows[j][spec['ci_column']]) for j in spec['rows']]
    if spec['detector']=='TABLE_2X2_FLIP':
        row=next(rows[i] for i in spec['rows'] if countval(rows[i][1]))
        n,m=size(h[1]),size(h[2])
        (a,p),(b,q)=countval(row[1]),countval(row[2])
        require(abs(100*a/n-p)<=1.5 and abs(100*b/m-q)<=1.5,name)
        tests=exact(a,n,b,m)
        require(float(row[3])<.05 and min(tests.values())>.12,name)
        calc.update(printed_p=row[3],counts=[[a,n-a],[b,m-b]],percentages=[100*a/n,100*b/m],**tests)
    elif name=='PMC10916465':
        row=rows[5]
        require(row[:2]==['Severity score (VRS)','After treatment'] and 'Mean (SD)' in h,name)
        n,m=size(h[2]),size(h[3])
        x,s=meanval(row[2])
        y,r=meanval(row[3])
        tests=means(x,s,n,y,r,m)
        require(float(row[4])<.05 and min(tests['student'],tests['welch'])>.15,name)
        a,b=vrs(n,x,s),vrs(m,y,r)
        vals=[means(*u,n,*v,m) for u in a for v in b]
        bounds={k:min(o[k] for o in vals) for k in ('student','welch')}
        require(min(bounds.values())/2>float(row[4])+.005,name)
        calc.update(printed_p=row[4],n=[n,m],**tests,distinct_summary_pairs=len(vals),
                    minimum_two_sided_p=bounds,minimum_one_sided_p=min(bounds.values())/2)
    elif name=='PMC12271695':
        data=[[countval(v)[0] for v in rows[i][1:4]] for i in (16,17)]
        n=[size(s) for s in h[1:4]]
        derived=[sum(x) for x in zip(*data)]
        require(derived!=n and all(sum(r[1:])!=r[0] for r in data),name)
        calc.update(header_sizes=n,observed_column_sums=derived,observed_arm_sums=[sum(r[1:]) for r in data],
                    printed_row_totals=[r[0] for r in data])
    elif name=='PMC12134193':
        (a,b),(c,d)=[[countval(s)[0] for s in rows[i][1:3]] for i in [5,6]]
        require(a+b+c+d==size(rows[4][0]) and abs(100*d/(b+d)-countval(rows[6][2])[1])>1.5,name)
        calc.update(subgroup_n=[a+c,b+d],study_no_response_pct=100*d/(b+d),
                    printed_pct=countval(rows[6][2])[1],**exact(a,a+c,b,b+d))
    elif name=='PMC8066586':
        n,m=size(rows[8][0]),size(rows[9][0])
        a,b=countval(rows[8][2])[0],countval(rows[9][2])[0]
        calc.update(odds_ratio=a*(m-b)/((n-a)*b),**exact(a,n,b,m))
    require(calc,name)
    item['recomputed']=calc
    return item
def compare(a,b):
    if type(a)!=type(b): return False
    if isinstance(a,float): return math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-12)
    if isinstance(a,dict): return a.keys()==b.keys() and all(compare(a[k],b[k]) for k in a)
    if isinstance(a,list): return len(a)==len(b) and all(compare(x,y) for x,y in zip(a,b))
    return a==b
def main():
    specs=load(RESULTS/'reviewed.json')
    saved=load(RESULTS/'verified_findings.json')
    require(len(saved)==len(specs)>0,'manifest')
    for record in saved:
        name=record['pmcid']
        item=compute(name,specs.pop(name))
        require(compare(item,{k:v for k,v in record.items() if k not in ('integrity','domain')}),name)
        require(record['integrity']['doi']==item['doi'] and not record['integrity']['notice_flags'],name)
        print('Level',item['level'],name,item['detector'],json.dumps(item['recomputed'],ensure_ascii=False))
    require(not specs,'missing records')
    print('Verified',len(saved),'article records offline.')
if __name__=='__main__': main()
