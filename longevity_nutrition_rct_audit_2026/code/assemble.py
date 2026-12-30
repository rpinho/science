"""Archive source bytes, validate curated evidence, and finalize counts."""
from common import *
from reproduce_all import compute,authors,require
from collections import Counter
DISCLOSED={'PMC6946471':('NCT01285401','During the study, we changed the primary outcome','The paper reports a change to NEDA-3 at week 48 and says no interim analysis took place when the endpoint changed.'),
'PMC6379931':('NCT02197702','the primary outcome was modified post hoc','The paper reports revising the primary outcome to change in serum 25OHD after early cessation.')}
def archive(name):
    data=gzip.decompress((CACHE/'xml'/(name+'.gz')).read_bytes())
    (RAW/(name+'.xml')).write_bytes(data)
    for i in set(re.findall(r'(?i)\bNCT\s*([0-9]{8})\b',data.decode())):
        nct='NCT'+i
        b=get('https://clinicaltrials.gov/api/v2/studies/'+nct,cache=CACHE/'ct'/(nct+'.gz'))
        require(json.loads(b)['protocolSection']['identificationModule']['nctId']==nct,nct)
        (RAW/(nct+'.json')).write_bytes(b)
    return ET.fromstring(data)
def assemble():
    corpus=read(RES/'corpus.json')
    specs=read(RES/'reviewed.json')
    findings=[]
    disclosures=[]
    deny=excluded()
    require(not any(r['doi'] in deny for r in corpus.values()),'DOI exclusion')
    for name in [*specs,*DISCLOSED]:
        row=corpus[name]
        e=archive(name)
        status=read(CACHE/'check'/(name+'.json'))
        require(row['doi']==status['doi'] and not status['notice_flags'],name)
        if name in DISCLOSED:
            nct,phrase,note=DISCLOSED[name]
            statement=next(txt(x) for x in e.findall('./body//p') if phrase in txt(x))
            outcomes=read(RAW/(nct+'.json'))['protocolSection']['outcomesModule']['primaryOutcomes']
            disclosures.append(dict(pmcid=name,pmid=row['pmid'],doi=row['doi'],nct=nct,
                title=txt(e.find('.//article-title')),corresponding_authors=authors(e),
                published_statement=statement,registry_primary=outcomes,assessment=note,integrity=status))
            continue
        item=compute(name,specs[name])
        require(item['doi']==row['doi'] and item['pmid']==row['pmid'],name)
        item.update(domain=row['topic'],integrity=status)
        print(name,item['recomputed'])
        findings.append(item)
    write(RES/'verified_findings.json',findings)
    write(RES/'disclosed_changes.json',disclosures)
    counts=read(CACHE/'counts.json')
    registry=read(CACHE/'ct_counts.json')
    stats=read(CACHE/'scan.json')
    stats['raw_hits']['CTGOV_PRIMARY_SWITCH']=registry['raw_hits']
    counts.update(stats)
    counts.update(exclusion_list_unique=len(deny),exclusion_list_sha256=hashlib.sha256(EXCLUDE.read_bytes()).hexdigest(),
        domains=Counter(x['topic'] for x in corpus.values()),unique_dois=len({x['doi'] for x in corpus.values()}),
        ctgov=registry,ctgov_trials_scanned=registry['unique_trials_scanned'],disclosed_changes=len(disclosures),
        verified_level_3=sum(f['level']==3 for f in findings),verified_level_2=sum(f['level']==2 for f in findings),
        count_unit='Verified counts are unique papers. Raw hits are screening instances, including related rows and repeated text.',
        pubpeer_unknown=sum(f['integrity']['pubpeer_comments'] is None for f in findings),
        limitations=['The sample uses PubMed RCT indexing and PMC open-access filtering. It includes substudies and baseline analyses. Topic matches and peer review were not manually adjudicated for all papers.',
        'Table screening depends on parseable HTML headers and cells. Flags include multi-category tests, repeated comparisons and adjusted analyses. Only curated records were verified.',
        'The CT.gov screen uses current v2 records and text matching. It cannot establish the original registration or exclude all endpoint changes. NCT mentions may refer to other trials.',
        'PubPeer required an interactive challenge. No comment count was inferred.'])
    write(RES/'scan_summary.json',counts)
if __name__=='__main__': assemble()
