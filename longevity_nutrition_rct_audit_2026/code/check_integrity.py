"""Article-level metadata checks. Unknown comment counts stay null."""
from common import *
import datetime
def check(name):
    row=read(CACHE/'corpus.json')[name]
    doi=row['doi']
    if doi in excluded(): raise ValueError('Excluded DOI')
    pubmed=ncbi('efetch','pubmed',id=row['pmid'],retmode='xml')
    pm=ET.fromstring(pubmed)
    if not any(txt(x).lower()==doi for x in pm.findall('.//ArticleId[@IdType="doi"]')): raise ValueError('PubMed mismatch')
    pm_notes=[x.get('RefType') for x in pm.findall('.//CommentsCorrections')]
    pm_types=[txt(x) for x in pm.findall('.//PublicationType')]
    cr_url='https://api.crossref.org/works/'+urllib.parse.quote(doi,safe='/')
    cr=json.loads(get(cr_url,cache=CACHE/'check'/(name+'-cr.gz')))['message']
    if cr['DOI'].lower()!=doi: raise ValueError('Crossref mismatch')
    updates={k:cr[k] for k in ('update-to','updated-by','update-by','relation') if cr.get(k)}
    flags=[x for x in pm_types+pm_notes if re.search('retract|errat|correct|concern|republish',x,re.I)]
    if re.search('retract|errat|corrig|correct|concern|withdraw|republish',str(updates),re.I): flags.append('Crossref update')
    pp='https://pubpeer.com/search?'+urllib.parse.urlencode({'q':doi})
    count=None
    status='unknown'
    try:
        raw=get(pp,cache=CACHE/'check'/(name+'-pp.gz')).decode()
        page=re.search(r'<script data-page="app" type="application/json">(.*?)</script>',raw,re.S)
        if page:
            props=json.loads(page[1])['props']
            if props.get('challengeRequired'): status='challenge required'
            elif props.get('query','').lower()==doi:
                for p in props.get('publications',[]):
                    if str(p.get('doi','')).lower()==doi:
                        count=p.get('comments_count',p.get('commentsCount'))
                        if isinstance(count,int): status='matched'
    except urllib.error.HTTPError as err: status='HTTP '+str(err.code)
    outcome=dict(doi=doi,date_utc=datetime.datetime.now(datetime.timezone.utc).date().isoformat(),
        pubmed_url='https://pubmed.ncbi.nlm.nih.gov/'+row['pmid']+'/',pubmed_types=pm_types,pubmed_links=pm_notes,
        crossref_url=cr_url,crossref_updates=updates,notice_flags=flags,
        retraction_erratum_correction_concern='review required' if flags else 'none identified in checked metadata',
        pubpeer_url=pp,pubpeer_comments=count,pubpeer_status=status)
    write(CACHE/'check'/(name+'.json'),outcome)
    print(name,doi,flags,status,flush=True)
    return outcome
if __name__=='__main__':
    from assemble import DISCLOSED
    names=sys.argv[1:] or list(read(RES/'reviewed.json'))+list(DISCLOSED)
    for name in names: check(name)
