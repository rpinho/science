"""Screen JATS tables. Each result is a reproducible lead for source review."""
from common import *
from scan_pmc_brain_psych import xmlfile, archive, BASE
from xml.etree import ElementTree as ET
import math, itertools, collections, hashlib, argparse
from scipy import special, stats

def clean(s):
    return ' '.join(s.translate(str.maketrans('−‐–\u2014﹣','-----')).replace('\u200b','').split())
def txt(e):
    return clean(''.join(e.itertext())) if e is not None else ''
def cell(e):
    s=e.text or ''
    for child in e:
        if child.tag not in ('sup','xref','fn'):s+=' '+txt(child)
        s+=child.tail or ''
    return clean(s)

def grid(table):
    """Expand header spans. Keep body spans out of numeric matches."""
    grid,carry=[],{}
    h=len(table.findall('./thead/tr'))
    for i,tr in enumerate(table.findall('.//tr')):
        slots={j:x for j,(last,x) in carry.items() if i<=last}
        j=0
        for e in tr:
            if e.tag not in ('th','td'):continue
            while j in slots:j+=1
            x=cell(e)
            for k in range(min(100,int(e.get('colspan') or 1))):
                slots[j]=x if i<h or not k else ''
                if e.get('rowspan'):carry[j]=(i+int(e.get('rowspan'))-1,x if i<h or j==0 else '')
                j+=1
        grid.append([slots.get(k,'') for k in range(max(slots,default=-1)+1)])
    if not grid:return [],[]
    h=h or 1
    width=max(map(len,grid))
    for row in grid:row.extend(['']*(width-len(row)))
    heads=[' '.join(dict.fromkeys(x for x in cells if x)) for cells in zip(*grid[:h])]
    return heads,grid[h:]

NUM=r'[+-]?(?:\d+(?:\.\d+)?|\.\d+)'
MS=re.compile(fr'({NUM})\s*(?:±|\+\s*/\s*-|\()\s*({NUM})\s*\)?[*†‡]*')
N=re.compile(r'\bn\s*[=:]?\s*(\d[\d,]*)\b(?!\s*\d)',re.I)
PH=re.compile(r'^(?:between[- ](?:group|arm)s?\s*)?p(?:\s*[- ]?\s*val(?:ue)?s?)?(?:\s*\(.*?\))?[.*†‡]*$',re.I)
BAD=re.compile(r'\b(?:adjusted|ANCOVA|ANOVA|Mann[- ]Whitney|Wilcoxon|logistic|mixed[- ](?:effects?|model)|regression|median|IQR|standard error|SEM|SE|GEE|nonparametric|paired t|rank[- ]sum)\b',re.I)
def pval(s):
    m=re.fullmatch(r'(?:p\s*)?([=<>≤≥]?)\s*((?:0?\.\d+|[01])(?:[eE]-\d+)?)[*†‡]*',s,re.I)
    if not m:return
    op,x=m.groups()
    x=float(x)
    if x>1:return
    if op in ('<','≤'):
        if x<.05 or x==.05 and op=='<':return True,x
    elif op in ('>','≥'):
        if x>=.05:return False,x
    else:return x<.05,x

def sample_sizes(heads,caption):
    sizes={}
    for j,s in enumerate(heads):
        nums=set(int(t.replace(',','')) for t in N.findall(s))
        if j and len(nums)==1 and not re.search(r'\b(total|overall|all participants|entire|combined)\b',s,re.I):
            sizes[j]=nums.pop()
    if not sizes:
        ns=N.findall(caption)
        labs=[j for j,h in enumerate(heads) if j and h and not PH.fullmatch(h)]
        if len(ns)==len(labs)==2 and all(heads[j].lower() in caption.lower() for j in labs):
            ordered=sorted(labs,key=lambda j:caption.lower().index(heads[j].lower()))
            sizes=dict(zip(ordered,[int(x.replace(',','')) for x in ns]))
    if len(sizes)==2 and min(sizes.values())>=2 and max(sizes.values())<1000000:return sizes

def ms(s,sd):
    m=MS.fullmatch(s)
    if m and ('(' not in s or sd) and float(m[2])>0:
        return tuple(map(float,m.groups()))

def count(s,n,context):
    m=re.fullmatch(r'(\d+)(?:\s*/\s*(\d+))?\s*(?:\(\s*(\d*\.?\d+)\s*%?\s*\)|\s+(\d*\.?\d+)\s*%)?[*†‡]*',s)
    if not m:return
    a,den,pc1,pc2=m.groups()
    a=int(a)
    pc=pc1 or pc2
    if a>n or den and int(den)!=n:return
    if pc:
        tol=.5*10**(-len(pc.partition('.')[2]))+.00001
        if abs(float(pc)-100*a/n)>tol:return
    elif not den and not re.search(r'%|\b(?:number|events|counts?)\b',context,re.I):return
    return a

def ttests(a,b,n,m):
    v,w=a[1]**2,b[1]**2
    delta=abs(a[0]-b[0])
    se=v/n+w/m
    df=se**2/((v/n)**2/(n-1)+(w/m)**2/(m-1))
    pooled=((n-1)*v+(m-1)*w)/(n+m-2)*(1/n+1/m)
    return dict(welch=float(2*special.stdtr(df,-delta/math.sqrt(se))),
                student=float(2*special.stdtr(n+m-2,-delta/math.sqrt(pooled))))
def binary(a,b,n,m):
    if a+b in (0,n+m):return
    mat=[[a,n-a],[b,m-b]]
    return dict(fisher=float(stats.fisher_exact(mat).pvalue),
                pearson=float(stats.chi2_contingency(mat,correction=False).pvalue))

def stouffer(ps):
    # Under the randomization null, two-sided test p-values are uniform.
    z=sum(float(special.ndtri(min(1-1e-12,max(p,1e-300)))) for p in ps)/math.sqrt(len(ps))
    return z,float(2*special.ndtr(-abs(z)))

def flips(heads,rows,base,foot,counts):
    sz=sample_sizes(heads,base['caption'])
    if not sz:return
    i,j=sz
    if abs(i-j)>1:return
    n,m=sz.values()
    arms=heads[i]+' '+heads[j]
    if re.search(r'\b(?:baseline|pretest|pre-test|before|responders?|without|cohorts?|completers?|overall|low|high|women|men|males?|females?)\b|[<>≥≤]\s*\d',arms,re.I):return
    context=' '.join([base['caption'],foot]+heads)
    if re.search(r'\b(?:SE|SEM|[as]tandard error)s?\b',context,re.I):return
    if re.search(r'\b(?:time [x×] group|group [x×] time|group by time)\b',str(rows),re.I):return
    sd=bool(re.search(r'\bSDs?\b|standard deviation|±',context,re.I))
    caution=sorted(set(BAD.findall(context)))
    pcols=[k for k,s in enumerate(heads) if PH.fullmatch(s)]
    pk=pcols[0] if len(pcols)==1 else None
    baseline=bool(re.search(r'\b(?:baseline|demographic|characteristics|pretreatment|pre-treatment)\b',base['caption'],re.I))
    eligible=baseline and bool(re.search(r'\b1\b',base['table'])) and base['rct']
    if not re.search(r'control|placebo|usual care|sham|intervention|treatment|group|therapy|training|active|waitlist|arm',arms,re.I):eligible=False
    if re.search(r'\b(?:ADHD group|healthy controls?)\b',arms,re.I):eligible=False
    variables={}
    counts['two_arm_tables']+=1
    for pos,row in enumerate(rows,1):
        label=' | '.join(x for k,x in enumerate(row[:min(i,j)]) if x and k!=pk and (k==0 or not numeric(x)))
        if not label or not row[i] or not row[j]:continue
        if re.search(r'^(?:total|overall)\b',label,re.I) and re.search(r'\bpercent',label,re.I):continue
        a,b=[ms(row[k],sd or bool(re.search(r'\bSD\b',label,re.I))) for k in (i,j)]
        reported=None if pk is None else pval(row[pk])
        ca,cb=[count(row[k],sz[k],label+' '+heads[k]) for k in (i,j)]
        brackets='(' in row[i] or '(' in row[j]
        categorical=ca is not None and cb is not None
        if a and b and not categorical:
            if re.search(r'median|IQR|\bSE(M)?\b|\bN\s*\(\s*%|\bpercent',label,re.I):continue
            if brackets and (ca is not None or cb is not None or
                not(re.search(r'\b(?:mean|SD|SDs)\b',label,re.I) or
                    all(re.match(r'[-+]?\d*\.\d+',row[k]) for k in (i,j)))):continue
            tests=ttests(a,b,n,m)
            kind='continuous'
            if eligible and label not in variables and not re.search(r'\b(?:post\w*|posmiddleerative|change|follow.up|after|end of|anesthesia time|time interval between)\b',label,re.I):
                variables[label]=dict(row=pos,cells=[row[i],row[j]],p=tests['welch'])
        elif reported:
            # A single p value on a multilevel categorical block can be omnibus.
            neighbors=rows[max(0,pos-3):pos-1]+rows[pos:pos+2]
            if any(not rr[pk] and all(count(rr[k],sz[k],'') is not None for k in (i,j)) for rr in neighbors):continue
            a,b=ca,cb
            if a is None or b is None:continue
            tests=binary(a,b,n,m)
            kind='binary'
        else:continue
        if not tests or not reported:continue
        if re.search('comparing the change values',foot,re.I) and not re.search('change',label,re.I):continue
        counts[kind+'_comparisons']+=1
        sig,p=reported
        if (sig and min(tests.values())>.05) or (not sig and max(tests.values())<.05):
            nearest=min(tests.values()) if sig else max(tests.values())
            margin=abs(math.log10(max(nearest,1e-12)/max(.0001,p)))
            score=57+min(28,margin*11)+5*sig-15*bool(caution)-7*baseline
            if not sig and p<=.05:score-=8
            yield dict(base,detector=kind+'_flip',row=pos,label=label,arm_n=[n,m],
                       arms=[heads[i],heads[j]],cells=[row[i],row[j]],reported_p=row[pk],
                       reported_significant=sig,computed_p=tests,headers=heads,source_row=row,
                       caution=caution,footnote=foot[:650],score=round(score,2))
    if len(variables)>=5:
        counts['stouffer_tables']+=1
        ps=[v['p'] for v in variables.values()]
        z,p=stouffer(ps)
        if p<1e-6:
            robust=stouffer([min(.995,max(.005,v)) for v in ps])[1]
            yield dict(base,detector='baseline_stouffer',arms=[heads[i],heads[j]],arm_n=[n,m],
                       z=z,p=p,direction='similar' if z>0 else 'imbalanced',variables=variables,
                       winsorized_p=robust,score=round(72+min(20,-math.log10(max(p,1e-30))-6)-18*(robust>.001),2))

def numeric(x):
    x=re.sub(r'\s+','',x).rstrip('*†‡')
    if not re.fullmatch(r'[+<>≤≥=±.,%:/()\[\]0-9-]+',x):return ''
    return x if re.search('[1-9]',x) else ''

def duplicates(heads,rows,base):
    """Require runs of four individually nonzero cells, with no imputed cells."""
    for axis in ['row','column']:
        if axis=='row':
            vectors=[(idx+1,row[0],row[1:]) for idx,row in enumerate(rows)]
        else:
            vectors=[(k+1,heads[k],[r[k] for r in rows]) for k in range(1,len(heads))]
        seen={}
        for idx,label,cells in vectors:
            if not label:continue
            vals=[numeric(c) for c in cells]
            for start in range(len(vals)-3):
                key=(start,*vals[start:start+4])
                if '' in key:continue
                if key not in seen:
                    seen[key]=(idx,label,vals)
                    continue
                other,prev,old=seen[key]
                if re.sub(r'\s+','',label.casefold())==re.sub(r'\s+','',prev.casefold()):continue
                end=start+4
                while end<len(vals) and vals[end] and vals[end]==old[end]:end+=1
                match=vals[start:end]
                decimals=sum(bool(re.search(r'\.\d{2,}',t)) for t in match)
                varied=len(set(match))
                if varied==1:continue
                score=40+min(29,4*decimals)+min(14,2*varied)+min(12,(len(match)-4)*4)
                if varied<3:score-=28
                if re.search(r'baseline|demographic|characteristic|adverse events|included studies|risk of bias',base['caption'],re.I):score-=15
                if base['meta']:score-=8
                yield dict(base,detector='duplicate_'+axis,positions=[other,idx],labels=[prev,label],
                           start=start+(2 if axis=='row' else 1),matched_cells=match,headers=heads,
                           cross_labels=([r[0] for r in rows[start:end]] if axis=='column' else heads[start+1:end+1]),
                           score=score)
                break

def audit(row):
    pid=row['pmcid']
    path=xmlfile(pid)
    data=gzip.decompress(path.read_bytes())
    root=ET.fromstring(data)
    for el in root.iter():
        el.tag=el.tag.split('}')[-1]
    ids={v.get('pub-id-type'):txt(v) for v in root.findall('front/article-meta/article-id')}
    if ids.get('pmcid',ids.get('pmc','')).removeprefix('PMC')!=pid[3:]:raise ValueError('ID mismatch')
    if ids.get('pmid') and ids['pmid']!=row['pmid']:raise ValueError('PMID mismatch')
    if doi(ids.get('doi')) in BLOCKED:raise ValueError('blocked DOI in XML')
    if root.get('article-type') in ['correction','retraction','retracted-article']:raise ValueError('withdrawn/correction XML')
    body=root.find('body')
    ncts=sorted(set(re.findall(r'\bNCT\d{8}\b',txt(body).upper()))|set(row['ncts']))
    sha=hashlib.sha256(data).hexdigest()
    mirror=path.with_suffix('.sha256')
    url=archive(pid,ids.get('pmcid-ver','id.1').split('.')[-1]) if mirror.exists() and mirror.read_text()==sha else BASE+pid+'/fullTextXML'
    counters=collections.Counter(papers=1)
    flags=[]
    for k,t in enumerate(root.findall('.//table-wrap'),1):
        counters['table_wraps']+=1
        label=txt(t.find('label')) or f'Table {k}'
        base=dict(pmcid=pid,table=label,table_id=t.get('id'),caption=txt(t.find('caption'))[:400],
                  rct=row['rct'],meta=row['meta'])
        foot=txt(t.find('table-wrap-foot'))
        for table in t.findall('.//table'):
            heads,rows=grid(table)
            if not heads or not rows:continue
            counters['parsed_tables']+=1
            flags.extend(flips(heads,rows,base,foot,counters))
            flags.extend(duplicates(heads,rows,base))
    if flags:save(RAW/'pmc_xml'/(pid+'.xml'),data)
    return dict(pmcid=pid,sha256=sha,url=url,topic=row['topic'],ncts=ncts,**counters),flags
BLOCKED=exclusions()

def run():
    papers,flags,errors=[],[],{}
    for row in read(OUT/'pmc_corpus_index.jsonl'):
        if not xmlfile(row['pmcid']).exists():continue
        try:detail,ff=audit(row)
        except Exception as e:
            errors[row['pmcid']]=repr(e)
            continue
        papers.append(detail)
        flags.extend(ff)
        if len(papers)%500==0:print(len(papers),len(flags),len(errors),flush=True)
    lines(OUT/'pmc_audit.jsonl',papers)
    dump(OUT/'pmc_errors.json',errors)
    dump(OUT/'pmc_flags.json',sorted(flags,key=lambda f:-f['score']))
    print('parsed',len(papers),'errors',len(errors),collections.Counter(f['detector'] for f in flags))
if __name__=='__main__':run()
