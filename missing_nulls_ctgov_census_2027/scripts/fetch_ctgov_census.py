#!/usr/bin/env python3
"""Fetch full census of completed interventional Phase 2/3 & Phase 3 clinical trials
(CompletionDate 2018-01-01 to 2023-12-31, EnrollmentCount >= 100) from ClinicalTrials.gov v2 API.
"""
import hashlib
import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE_URL = "https://clinicaltrials.gov/api/v2/studies"
QUERY_TERM = (
    "AREA[StudyType]INTERVENTIONAL "
    "AND AREA[Phase]PHASE3 "
    "AND AREA[CompletionDate]RANGE[2018-01-01,2023-12-31] "
    "AND AREA[EnrollmentCount]RANGE[100,MAX]"
)
FIELDS = ",".join([
    "NCTId",
    "BriefTitle",
    "OverallStatus",
    "Phase",
    "StudyType",
    "EnrollmentCount",
    "EnrollmentType",
    "StartDate",
    "CompletionDate",
    "PrimaryCompletionDate",
    "ResultsFirstPostDate",
    "StudyFirstPostDate",
    "LeadSponsorClass",
    "LeadSponsorName",
    "Condition",
    "Reference",
    "ConditionMeshTerm",
    "ConditionAncestorTerm",
    "HasResults",
])


def fetch_page(page_token=None, page_size=1000, timeout=30):
    params = {
        "query.term": QUERY_TERM,
        "filter.overallStatus": "COMPLETED",
        "countTotal": "true",
        "pageSize": str(page_size),
        "fields": FIELDS,
    }
    if page_token:
        params["pageToken"] = page_token
    url = f"{BASE_URL}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "rpinho-science-ctgov-census/1.0 (open-science-audit)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        return json.loads(raw.decode("utf-8")), url


def normalize_study(study):
    ps = study.get("protocolSection", {})
    ident = ps.get("identificationModule", {})
    status = ps.get("statusModule", {})
    sponsor = ps.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {})
    design = ps.get("designModule", {})
    conds = ps.get("conditionsModule", {}).get("conditions", [])
    refs = ps.get("referencesModule", {}).get("references", [])
    derived = study.get("derivedSection", {}).get("conditionBrowseModule", {})
    meshes = [m.get("term", "") for m in derived.get("meshes", []) if m.get("term")]
    ancestors = [a.get("term", "") for a in derived.get("ancestors", []) if a.get("term")]

    result_pmids = []
    derived_pmids = []
    background_pmids = []
    other_ref_count = 0
    for r in refs:
        rtype = (r.get("type") or "").upper()
        pmid = r.get("pmid")
        if rtype == "RESULT":
            if pmid:
                result_pmids.append(str(pmid))
            else:
                other_ref_count += 1
        elif rtype == "DERIVED":
            if pmid:
                derived_pmids.append(str(pmid))
        elif rtype == "BACKGROUND":
            if pmid:
                background_pmids.append(str(pmid))

    return {
        "nct_id": ident.get("nctId", ""),
        "brief_title": ident.get("briefTitle", ""),
        "overall_status": status.get("overallStatus", ""),
        "study_type": design.get("studyType", ""),
        "phases": design.get("phases", []),
        "enrollment_count": design.get("enrollmentInfo", {}).get("count"),
        "enrollment_type": design.get("enrollmentInfo", {}).get("type", ""),
        "start_date": status.get("startDateStruct", {}).get("date", ""),
        "primary_completion_date": status.get("primaryCompletionDateStruct", {}).get("date", ""),
        "completion_date": status.get("completionDateStruct", {}).get("date", ""),
        "results_first_post_date": status.get("resultsFirstPostDateStruct", {}).get("date", ""),
        "study_first_post_date": status.get("studyFirstPostDateStruct", {}).get("date", ""),
        "lead_sponsor_class": sponsor.get("class", "UNKNOWN"),
        "lead_sponsor_name": sponsor.get("name", ""),
        "conditions": conds,
        "mesh_terms": meshes,
        "ancestor_terms": ancestors,
        "has_results": bool(study.get("hasResults", False)),
        "ctgov_result_pmids": sorted(set(result_pmids)),
        "ctgov_derived_pmids": sorted(set(derived_pmids)),
        "ctgov_background_pmids": sorted(set(background_pmids)),
        "ctgov_result_non_pmid_count": other_ref_count,
    }


def main():
    out_dir = Path("/tmp/rpinho-science-missing-nulls/missing_nulls_ctgov_census_2027/data")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_jsonl = out_dir / "ctgov_census_2018_2023.jsonl"
    manifest_path = out_dir / "fetch_manifest.json"

    all_records = []
    seen_ncts = set()
    page_token = None
    page_num = 0
    reported_total = None

    started_utc = datetime.now(timezone.utc).isoformat()
    while True:
        page_num += 1
        data, _ = fetch_page(page_token=page_token, page_size=1000, timeout=30)
        if reported_total is None:
            reported_total = data.get("totalCount")
        studies = data.get("studies", [])
        for s in studies:
            rec = normalize_study(s)
            nct = rec["nct_id"]
            if nct and nct not in seen_ncts:
                seen_ncts.add(nct)
                all_records.append(rec)
        print(
            f"Page {page_num}: fetched {len(studies)} studies "
            f"(cumulative unique={len(all_records)} / totalCount={reported_total})",
            flush=True,
        )
        page_token = data.get("nextPageToken")
        if not page_token:
            break
        time.sleep(0.5)

    all_records.sort(key=lambda r: r["nct_id"])
    with out_jsonl.open("w", encoding="utf-8") as f:
        for rec in all_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    sha256 = hashlib.sha256(out_jsonl.read_bytes()).hexdigest()
    manifest = {
        "source": "ClinicalTrials.gov REST API v2",
        "base_url": BASE_URL,
        "query_term": QUERY_TERM,
        "filter_overall_status": "COMPLETED",
        "started_utc": started_utc,
        "finished_utc": datetime.now(timezone.utc).isoformat(),
        "reported_total_count": reported_total,
        "fetched_unique_records": len(all_records),
        "pages_fetched": page_num,
        "output_file": out_jsonl.name,
        "sha256": sha256,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Done. Wrote {len(all_records)} records to {out_jsonl} (sha256={sha256[:12]}...)")


if __name__ == "__main__":
    main()
