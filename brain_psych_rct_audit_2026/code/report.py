"""Verify evidence and write the cross-detector review queue."""
from audit_pmc_tables import *
from scan_ctgov_discordance import nulls
from collections import Counter, defaultdict
from datetime import datetime, timezone

def validate(f,root):
    if 'nctId' in f:
        s=json.loads((RAW/'ctgov'/(f['nctId']+'.json')).read_text())
        assert s['protocolSection']['identificationModule']['nctId']==f['nctId']
        measures=s['resultsSection']['outcomeMeasuresModule']['outcomeMeasures']
        for r in f['registry_evidence']:
            assert any(m['type']=='PRIMARY' and m['title']==r['title'] and
                       all(a in m.get('analyses',[]) for a in r['analyses']) for m in measures)
        return
    tables=[t for t in root.findall('.//table-wrap') if t.get('id')==f['table_id']]
    assert tables
    if 'computed_p' in f:
        ps=f['computed_p']
        assert len(ps)==2 and all((p<.05)!=f['reported_significant'] for p in ps.values())
        assert any(f['source_row'] in grid(table)[1] for t in tables for table in t.findall('.//table'))
    elif 'matched_cells' in f:
        assert len(f['matched_cells'])>=4 and all(numeric(x) for x in f['matched_cells'])
        start=f['start']-(2 if f['detector']=='duplicate_row' else 1)
        def reproduced(table):
            heads,rows=grid(table)
            if not rows:return False
            vectors=[r[1:] for r in rows] if f['detector']=='duplicate_row' else list(zip(*rows))
            return all(k<=len(vectors) and [numeric(c) for c in vectors[k-1][start:start+len(f['matched_cells'])]]==f['matched_cells'] for k in f['positions'])
        assert any(reproduced(table) for t in tables for table in t.findall('.//table'))
    else:
        assert len(f['variables'])>=5 and f['p']<1e-6

def report():
    papers=read(OUT/'pmc_corpus_index.jsonl')
    meta={v['pmcid']:v for v in papers}
    audited=read(OUT/'pmc_audit.jsonl')
    audited_map={v['pmcid']:v for v in audited}
    trials=read(OUT/'ctgov_studies.jsonl')
    flags=json.loads((OUT/'pmc_flags.json').read_text())
    registry=json.loads((OUT/'ctgov_flags.json').read_text())
    notes=json.loads((ROOT/'code'/'review_notes.json').read_text())
    assert len(papers)==len(meta)>=3000 and len(audited_map)==len(audited)>=2500
    assert len(trials)==len({t['nctId'] for t in trials})>=1000
    assert not ({doi(p['doi']) for p in papers+registry}&BLOCKED)
    assert all(2015<=p['year']<=2026 and 'Journal Article' in p['pub_types'] for p in papers)
    groups=defaultdict(list)
    for f in flags+registry:groups[f['pmcid']].append(f)
    queue=[]
    for pid,ff in groups.items():
        source=RAW/'pmc_xml'/(pid+'.xml')
        data=source.read_bytes()
        root=ET.fromstring(data)
        ids={e.get('pub-id-type'):txt(e) for e in root.findall('./front/article-meta/article-id')}
        assert ids.get('pmcid',ids.get('pmc','')).removeprefix('PMC')==pid[3:]
        assert doi(ids.get('doi')) not in BLOCKED
        if pid in audited_map and any('nctId' not in e for e in ff):assert audited_map[pid]['sha256']==hashlib.sha256(data).hexdigest(),pid
        for f in ff:validate(f,root)
        if pid not in notes:continue
        score,review=notes[pid]
        best=max(ff,key=lambda v:v['score'])
        if any('nctId' in v for v in ff) and pid in ('PMC8785267','PMC10746966','PMC4839171','PMC13280705','PMC12647318'):
            best=next(v for v in ff if 'nctId' in v)
        paper=meta.get(pid,best)
        entry=dict(pmcid=pid,title=paper['title'],doi=paper['doi'],pmid=paper['pmid'],
                   priority=score,detector=best['detector'],review=review,flag_count=len(ff),
                   evidence=best,xml=str(source.relative_to(ROOT)),paper_url=f'https://pmc.ncbi.nlm.nih.gov/articles/{pid}/')
        if 'nctId' in best:
            entry['registry_url']='https://clinicaltrials.gov/study/'+best['nctId']
            entry['registry_json']='raw_sources/ctgov/'+best['nctId']+'.json'
        queue.append(entry)
    queue=sorted(queue,key=lambda e:-e['priority'])[:30]
    for i,e in enumerate(queue,1):e['rank']=i
    counts=Counter()
    for p in audited:counts.update({k:v for k,v in p.items() if isinstance(v,int)})
    summary=dict(generated_utc=datetime.now(timezone.utc).isoformat(),
        interpretation='Ranked leads for Level-3 review. No inference of misconduct. Score is ordinal review priority, not a probability.',
        corpus=dict(unique_pmcids=len(meta),unique_dois=len({r['doi'] for r in papers}),blocked_doi_matches=0,
            year_basis='First publication date',years=Counter(r['year'] for r in papers),topics=Counter(r['topic'] for r in papers),
            randomized=sum(r['rct'] for r in papers),meta_analyses=sum(r['meta'] for r in papers),
            eligibility='Open access MED records in PMC with journal and trial or meta-analysis publication types. Journal indexing is a peer-review proxy. Retraction and correction filters use available metadata.'),
        xml=dict(**counts,with_table_wraps=sum(bool(p.get('table_wraps')) for p in audited),
            by_topic=Counter(p['topic'] for p in audited),
            by_source=Counter('Europe PMC' if p['url'].startswith(BASE) else 'PMC OA archive' for p in audited),
            parse_errors=len(json.loads((OUT/'pmc_errors.json').read_text())),
            unavailable=len(meta)-len(audited),flagged_papers=len({f['pmcid'] for f in flags}),flags=Counter(f['detector'] for f in flags)),
        registry=dict(completed_randomized_with_results=len(trials),
            by_topic_including_overlap=Counter(k for t in trials for k in t['topics']),
            with_posted_primary_p=sum(any(a.get('pValue') for m in t['primaryOutcomes'] for a in m.get('analyses',[])) for t in trials),
            null_or_control_screen=sum(bool(nulls(t)) for t in trials),linked_open_access=sum(bool(t['pmcids']) for t in trials),
            linked_corpus=sum(bool(t['corpus_matches']) for t in trials),corpus_nct_mentions=sum(bool(t['nct_matches']) for t in trials),
            flagged_trials=len({f['nctId'] for f in registry}),flags=Counter(f['detector'] for f in registry)),
        ranking=dict(count=len(queue),detectors=Counter(e['detector'] for e in queue),unique_flagged_papers=len(groups),
            method='One entry per paper. Review notes prioritize distinctive repeated outcome values, matching contrasts, stated tests, and large threshold crossings. Ambiguous analysis sets, rounding, correlated scales and alternate contrasts lower priority.'),
        limitations=['Recent papers predominate. Topic terms include interventions used for other indications.',
            'Unadjusted comparisons may differ from modeled, adjusted, paired, clustered or nonparametric analyses. Arm totals may exceed analyzed counts.',
            'Stouffer uses two-sided Welch p-values with numerical clipping. Equal rounded means and correlated outcomes can inflate the signal. The sensitivity calculation clips inputs to [0.005, 0.995].',
            'Duplicate runs include shared inputs, repeated subgroups, and XML layout artifacts. No correction for multiple screening comparisons.',
            'Registry matches include referenced publications outside the corpus. Current posted results cannot establish a prospective change. Positive passages may refer to secondary analyses.'],
        verification='Validated identifiers, source XML, raw registry analyses, numeric run matches and threshold criteria for retained flags.')
    dump(OUT/'scan_summary.json',summary)
    dump(OUT/'top_candidates.json',queue)
    print(summary['xml'],summary['registry'],summary['ranking'])
    assert len(queue)==30
if __name__=='__main__':report()
