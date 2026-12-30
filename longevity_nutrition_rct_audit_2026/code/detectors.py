"""Sensitive table and text screening. Flags require review against the source."""
from common import *
from reproduce_all import exact, means, grid, header, size, meanval, countval, norm, NUM
from collections import Counter
def pvalue(s):
    m=re.fullmatch(r'\s*(?:p\s*)?([=<>]?)\s*('+NUM+r')\s*[a-z*†‡#§¶⁎]*',norm(s),re.I)
    if m and 0<=float(m[2])<=1: return m[1],float(m[2])
def flip(p,ps,cut):
    op,v=p
    return ((op!='>' and (v<.05 or (op=='<' and v==.05)) and min(ps)>cut)
            or (op!='<' and (v>cut or (op=='>' and v==cut)) and max(ps)<.01))
RATIO=r'(?i)\b(?:a?HR|a?OR|a?RR|hazard ratio|odds ratio|risk ratio|relative risk)\b'
CI=re.compile(r'(?i)\b(a?HR|a?OR|a?RR|hazard ratio|odds ratio|risk ratio|relative risk)\b\s*(?:\(95\s*%\s*CI\))?\s*(?:of|was|is|[=:,])?\s*([\d.]+)[ ,;:\[(]+(?:95\s*%\s*(?:CI|confidence interval)[ ,;:=\[(]*)?(\d*\.\d+|\d+)\s*(?:-|to|,)\s*(\d*\.\d+|\d+)')
def outlier(v):
    a,l,h=v
    return 0<=l<h and (a<l or a>h)
def paper(name):
    return ET.fromstring(gzip.decompress((CACHE/'xml'/(name+'.gz')).read_bytes()))
def scan_one(e,name,stats):
    flags=[]
    def flag(kind,**data):
        flags.append(dict(pmc=name,detector=kind,**data))
    for p in e.findall('.//abstract//p')+e.findall('.//body//p'):
        if p.find('.//table') is not None: continue
        line=norm(txt(p))
        for m in CI.finditer(line):
            try: v=list(map(float,m.groups()[1:]))
            except ValueError: continue
            if '95' in m[0] and 'ci' in m[0].lower() and outlier(v):
                flag('CI_OUTSIDE',quote=m[0],values=v)
    seen={}
    for ti,w in enumerate(e.findall('.//table-wrap')):
        cap=txt(w.find('caption'))
        note=txt(w.find('table-wrap-foot'))
        t=w.find('.//table')
        if t is None: continue
        stats['tables']+=1
        h=header(t)
        context=norm(' '.join([cap,*h,note]))
        sd=bool(re.search(r'\bSDs?\b|standard deviations?',context,re.I)) and not re.search(r'\bSEMs?\b|\bSE\b|standard error',context,re.I)
        pct='%' in context
        ns={i:size(s) for i,s in enumerate(h) if size(s) and size(s)>1}
        totals=[i for i in ns if re.search(r'\b(overall|all|total|combined)\b',h[i],re.I)]
        arms=[i for i in ns if i not in totals]
        ps=[i for i,s in enumerate(h) if re.search(r'(?i)(?:^|\W)p(?:[a-e]?\b|value)',norm(s))]
        def add(kind,**values):
            flag(kind,table=ti,label=txt(w.find('label')),headers=h,**values)
        if len(arms)==2 and len(totals)==1 and sum(ns[i] for i in arms)!=ns[totals[0]]:
            add('IMPOSSIBLE_COUNTS_PCT_DUP',reason='arm_sum',sizes=ns)
        for ri,row in enumerate(grid(t)):
            if not row: continue
            sig=tuple(x for x in row if re.search(r'\d[.±(]|\d\s+[(±]',x))
            if len(sig)>=2 and len(set(sig))>1 and len(''.join(sig))>=14 and re.search('[1-9]',str(sig)):
                if sig in seen and seen[sig][2]!=row[0] and not re.search(r'(?i)\bn\s*=',str(sig)):
                    add('IMPOSSIBLE_COUNTS_PCT_DUP',reason='duplicate',row=ri,cells=row,other=seen[sig])
                else: seen[sig]=(ti,ri,row[0])
            for j,s in enumerate(row[:len(h)]):
                if re.search(RATIO,h[j]) and re.search(r'95\s*%',context):
                    m=re.fullmatch(r'([\d.]+)\s*[(\[]\s*([\d.]+)\s*(?:-|to|,)\s*([\d.]+)\s*[])]',norm(s))
                    if m:
                        try: v=list(map(float,m.groups()))
                        except ValueError: continue
                        if outlier(v): add('CI_OUTSIDE',row=ri,cells=row,values=v,column=j)
            if len(arms)!=2 or max(arms)>=len(row): continue
            i,j=arms
            n,m=ns[i],ns[j]
            a,b=map(countval,(row[i],row[j]))
            u,v=map(meanval,(row[i],row[j]))
            both=a and b and (pct or '%' in row[i]+row[j])
            ok=False
            if both:
                stats['count_pairs']+=1
                errors=[abs(z[0]*100/k-z[1]) for z,k in [(a,n),(b,m)]]
                ok=max(errors)<=1.5 and a[0]<=n and b[0]<=m
                if not ok and (min(errors)<=1.5 or a[0]>n or b[0]>m) and max(a[1],b[1])<=100:
                    add('IMPOSSIBLE_COUNTS_PCT_DUP',reason='count_percentage',row=ri,cells=row,sizes=[n,m],errors=errors)
            for pi in ps:
                if pi>=len(row) or pi in arms: continue
                p=pvalue(row[pi])
                if not p: continue
                kw=dict(row=ri,cells=row,sizes=[n,m],columns=[i,j,pi])
                if ok:
                    stats['count_comparisons']+=1
                    pv=exact(a[0],n,b[0],m)
                    if flip(p,list(pv.values()),.12):
                        add('TABLE_2X2_FLIP',**kw,tests=pv)
                if sd and u and v and u[1]+v[1]>0 and not ok and not (both and ('%' in row[i]+row[j] or '%' in row[0])):
                    stats['sd_comparisons']+=1
                    pv=means(*u,n,*v,m)
                    if flip(p,[pv['student'],pv['welch']],.15):
                        add('TABLE_MEAN_SD_FLIP',**kw,tests=pv)
    return flags
def scan(corpus):
    flags=[]
    stats=Counter()
    links={}
    for k,name in enumerate(corpus):
        e=paper(name)
        flags.extend(scan_one(e,name,stats))
        for reg in set(re.findall(rb'(?i)\bNCT\s*([0-9]{8})\b',gzip.decompress((CACHE/'xml'/(name+'.gz')).read_bytes()))):
            links.setdefault('NCT'+reg.decode(),[]).append(name)
        if k%500==0: print('Screened',k,len(flags),flush=True)
    write(RES/'nct_links.json',links)
    write(CACHE/'flags.json',flags)
    write(RES/'screening_index.json',[{k:f[k] for k in ('pmc','detector','reason','table','row','columns','column','values') if k in f} for f in flags])
    write(CACHE/'scan.json',dict(raw_hits=Counter(x['detector'] for x in flags),coverage=stats))
    print(len(links),stats,Counter(x['detector'] for x in flags))
if __name__=='__main__': scan(read(CACHE/'corpus.json'))
