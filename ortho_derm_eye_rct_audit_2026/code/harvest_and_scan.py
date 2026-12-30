"""Run with search, fetch or scan. Cached batches preserve EFetch bytes."""

import collections
import gzip
import hashlib
import json
import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import unquote, urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results"
S = ROOT / "raw_sources"
B = S / "batches"
B.mkdir(exist_ok=True)


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def read(path):
    return json.loads(path.read_text())


def lines(path):
    return [json.loads(l) for l in path.open()]


def emit(f, obj):
    print(json.dumps(obj, ensure_ascii=False), file=f, flush=True)


def doi(value):
    return re.sub(r"^(?:https?://(?:dx\.)?doi.org/|doi:\s*)", "", unquote(value.strip()).casefold())


def excluded():
    return {
        doi(l)
        for l in (ROOT.parent / "ALREADY_AUDITED_OR_POSTED_DOIS.txt").read_text().splitlines()
        if l.strip()
    }


last = 0


def request(url, data=None, attempts=4):
    global last
    for i in range(attempts):
        if "ncbi.nlm.nih.gov" in url:
            time.sleep(max(0, last + 0.45 - time.monotonic()))
            last = time.monotonic()
        try:
            with urlopen(
                Request(
                    url,
                    data,
                    headers={"User-Agent": "ClinicalTrialReportingAudit/1.0", "Accept-Encoding": "gzip"},
                ),
                timeout=30,
            ) as response:
                raw = response.read()
                return (
                    gzip.decompress(raw) if response.headers.get("Content-Encoding") == "gzip" else raw
                )
        except Exception as e:
            if i == attempts - 1 or (isinstance(e, HTTPError) and e.code in (400, 403, 404)):
                raise
            time.sleep(2 ** (i + 1))


def ncbi(action, post=False, **args):
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/" + action + ".fcgi"
    data = urlencode(args)
    return request(url, data.encode()) if post else request(url + "?" + data)


base = '"open access"[filter] AND ("2018"[PDAT] : "2026"[PDAT]) AND ("randomized controlled trial"[Title/Abstract] OR "randomised controlled trial"[Title/Abstract] OR "randomly assigned"[Title/Abstract] OR "randomized"[Title])'
terms = {
    "ortho": "knee arthroplasty|hip arthroplasty|knee replacement|hip replacement|lumbar|spine surgery|spinal fusion|low back pain|sciatica|disc herniation|osteoarthritis|rotator cuff|anterior cruciate ligament|ACL reconstruction|platelet-rich plasma|intra-articular|total knee|total hip",
    "derm": "hair loss|alopecia|minoxidil|finasteride|acne|atopic dermatitis|eczema|psoriasis|rosacea|vitiligo|melasma|urticaria",
    "eye": "glaucoma|cataract|macular degeneration|diabetic retinopathy|diabetic macular edema|diabetic macular oedema|dry eye|myopia|uveitis|refractive surgery|LASIK|photorefractive keratectomy",
}


def search():
    for d, t in terms.items():
        if (R / (d + "_search.json")).exists():
            continue
        q = base + " AND (" + " OR ".join('"' + s + '"[Title/Abstract]' for s in t.split("|")) + ")"
        a = json.loads(ncbi("esearch", db="pmc", term=q, retmode="json", retmax=9999))["esearchresult"]
        print(d, a["count"], a.get("warninglist"), a.get("errorlist"), flush=True)
        save(R / (d + "_search.json"), dict(query=q, **a))


def ids():
    found = {d: read(R / (d + "_search.json"))["idlist"] for d in terms}
    return found


def searches():
    return {p.stem: read(p)["idlist"] for p in [*R.glob("*_search.json"), *R.glob("*_additional.json")]}


if __name__ == "__main__" and sys.argv[1:] == ["search"]:
    search()


def articles(raw):
    return re.findall(rb"<article(?=[ >])[^>]*>.*?</article>", raw, re.S)


def fetch():
    seen = set()
    for d in ("derm", "eye", "ortho"):
        group = ids()[d]
        for i in range(0, len(group), 50):
            part = [v for v in group[i : i + 50] if v not in seen]
            seen.update(part)
            if not part:
                continue
            path = B / f"{d}_{i:05}.xml.gz"
            if path.exists():
                continue
            try:
                raw = ncbi("efetch", True, db="pmc", id=",".join(part), retmode="xml")
                if not raw.rstrip().endswith(b"</pmc-articleset>"):
                    raise ValueError(raw[:150])
                print(d, i, len(articles(raw)), len(raw), flush=True)
                path.write_bytes(gzip.compress(raw, compresslevel=1))
            except Exception as e:
                print("error", path, e, flush=True)


if __name__ == "__main__" and sys.argv[1:] == ["fetch"]:
    fetch()


def txt(x):
    return " ".join("".join(x.itertext()).split()).replace("−", "-") if x is not None else ""


def joined(x, path):
    return " ".join(map(txt, x.findall(path)))


def meta(x):
    m = x.find("front/article-meta")
    a = {node.get("pub-id-type"): txt(node) for node in m.findall("article-id")}
    pmc = a.get("pmcid") or a.get("pmc") or a["pmcaid"]
    dates = [int(txt(y)) for y in m.findall("pub-date/year") if txt(y).isdigit()]
    return dict(
        pmcid="PMC" + pmc.removeprefix("PMC"),
        doi=doi(a.get("doi", "")),
        pmid=a.get("pmid", ""),
        years=dates,
        title=txt(m.find("title-group/article-title")),
        journal=txt(x.find("front/journal-meta/journal-title-group/journal-title")),
        article_type=x.get("article-type"),
    )


def ncts(v):
    return sorted({"NCT" + k for k in re.findall(r"\bNCT[ :#-]*(\d{8})(?!\d)", v, re.I)})


topic = {
    "ortho": r"knee|\bhip\b|lumbar|spine|spinal fusion|back pain|sciatica|disc hernia|epidural steroid|platelet.rich plasma|\bPRP\b|osteoarth|rotator cuff|cruciate ligament|\bACL\b|intra.articular|tendin|shoulder|arthroplast|radiculopathy|musculoskeletal|epicondyl|plantar fasci|joint pain",
    "derm": r"hair loss|hair growth|alopecia|minoxidil|finasteride|acne|dermatitis|eczema|psoria|rosacea|vitiligo|melasma|urticaria|hair density|hair thinning|hair transplant|baldness|effluvium|hair regrowth|comedon|depigment|leukoderma|chloasma|hives|prurigo|hidradenitis",
    "eye": r"glaucoma|cataract|macular|retino|dry eye|myopi|uveitis|refractive|lasik|keratectomy|keratoconjunctivitis|ocular surface|meibomian|lens implant|intraocular|phacoemulsification|trabecul|keratomileusis|orthokeratology|keratorefractive|retinal|tear film|tear break|tear production|lenticule extraction|ocular hypertension|choroidal|\bDME\b|\bn?AMD\b|axial elongation|cyclophotocoagulation",
}


def screen(x, d, a):
    title = a["title"]
    ab = joined(x, "front/article-meta/abstract")
    both = title + " " + ab

    def has(p, s=both):
        return bool(re.search(p, s, re.I))

    if not any(2018 <= y <= 2026 for y in a["years"]):
        return "year"
    if (
        a["article_type"] not in ["research-article", "brief-report"]
        or not a["pmid"]
        or not a["doi"]
        or x.find("body") is None
    ):
        return "metadata_or_type"
    if x.find('.//related-article[@related-article-type="retraction-forward"]') is not None or has(
        r"\bretract|correction:|erratum|corrigendum|expression of concern|protocol|systematic review|meta.analysis|network meta|review of|guideline|study design and rationale|rationale and design|scoping review|case report|preclinical|in vitro|cadaver|guinea pig|in rats|in mice|mouse model|rabbit model|bibliometric|non.randomi[sz]ed|prospective cohort|retrospective cohort|observational study|cross.sectional",
        title,
    ):
        return "design_or_notice"
    if has(
        r"(?:will be|plan to|will recruit|to be) (?:random|allocat|enroll|recruit|assign)|systematic(?:ally)? (?:literature )?(?:search|reviewed)|searched (?:the |for )?(?:pubmed|medline|embase|cochrane)|randomi[sz]ed controlled trials? (?:were|was) (?:included|identified)|we (?:searched|will random)|this (?:study|trial) will|trial registration.*?prospective.*?will enroll",
        ab,
    ):
        return "nonreport"
    if has(
        r"\b(?:rats?|mice|murine|rabbits?|dogs?|canine|cats|feline|porcine|ovine|equine|horses|guinea pigs|rodents|beagles|cadavers?|goats|piglets|monkeys|sheep)\b",
        title + " " + ab[:750],
    ) or has(
        r"quasi.experimental|mendelian random|non.randomi|case.control|cohort study|retrospective|pooled (?:data|analysis)|meta.analysis|economic evaluation|cost.effectiveness|post.hoc analys|secondary analys|in vitro|protocol for|protocol of|study rationale|simulation study|trial design|study design|statistical analysis plan|subgroup analys|observational|exploratory analysis",
        title,
    ):
        return "design_or_notice"
    if has(
        r"we will (?:investigate|assess|compare|evaluate)|this (?:trial|study) (?:is designed|aims) to.{0,160}will |will be (?:included|assessed|measured|conducted)|randomi[sz]ed controlled trials? \(RCTs\).{0,50}(?:included|eligible)|electronic databases|veterinary|mendelian randomi",
        ab,
    ):
        return "nonreport"
    if d == "ortho" and not has(
        r"\bknee|\bhip\b|back pain|spine|lumbar|rotator cuff|cruciate|osteoarth|\bACL|sciatica|spinal fusion|disc hernia|arthroplast|intra.articular|platelet.rich plasma|\bPRP\b|epidural steroid|radiculopathy|\bTKA\b|\bTHA\b|\bLBP\b",
        title + " " + ab[:220],
    ):
        return "topic"
    if not has(topic[d], title + " " + ab[:450]) or (
        d == "derm"
        and has(r"psoriatic arthritis|prostatic hyperplasia|prostate cancer", title)
        and not has("psoriasis|alopecia", title)
    ):
        return "topic"
    if not has(r"random(?:i[sz]|ly)") or not has(r"\d"):
        return "insufficient"
    if not has(
        r"group|arm[s ]|control|compar|versus|placebo|\bvs\b|parallel|crossover|cross-over|split.face|split.body",
        ab,
    ):
        return "comparison"
    if not has(
        r"(?:\d+\s*(?:%|patients|participants|subjects|adults|children|eyes|women|men|individuals|people|knees)|[pP]\s*[<=>]|confidence interval|\bCI\b|significantly|difference|randomi[sz]ed \d+|\bn\s*=)",
        ab,
    ):
        return "results"
    if not (
        has(r"\brandomi[sz]ed|\brandomi[sz]ation", title)
        or has(
            r"randomly|(?:were|was|we|patients|participants|subjects|eyes|knees|were then|underwent) (?:randomi[sz]|assigned)|randomi[sz]ed (?:to |into |1|patients|participants|trial|clinical trial)|(?:in |this |a |the )(?:[\w-]+[ ,]+){0,6}randomi[sz]ed (?:control|double|parallel|clinical|prospective|open|placebo|multic|single|blind|trial)",
            ab,
        )
    ):
        return "unclear_randomization"
    return "eligible"


def index():
    skip = excluded()
    for path in sorted(B.glob("*.xml.gz")):
        out = path.with_suffix(".jsonl")
        if out.exists():
            continue
        records = []
        for raw in articles(gzip.open(path).read()):
            x = ET.fromstring(raw)
            a = meta(x)
            d = path.name.split("_")[0]
            status = "excluded_doi" if a["doi"] in skip else screen(x, d, a)
            if status == "eligible":
                ab = joined(x, "front/article-meta/abstract")
                body = txt(x.find("body"))
                a.update(
                    nct=ncts(txt(x.find("front")) + " " + body + " " + txt(x.find("back"))),
                    abstract_nct=ncts(ab),
                    focus=bool(re.search(topic[d], a["title"], re.I)),
                    abstract=ab,
                )
            records.append(dict(a, domain=d, batch=path.name, status=status))
        with out.open("w") as f:
            for a in records:
                emit(f, a)
    print(
        collections.Counter((a["domain"], a["status"]) for p in B.glob("*.jsonl") for a in lines(p)),
        flush=True,
    )


if __name__ == "__main__" and sys.argv[1:] == ["index"]:
    index()


def run_scan():
    from eligibility import decision
    from statistics_checks import scan
    from validate_corpus import validate

    index()
    if not (R / "pubmed_screen.json").exists():
        validate()
    pm = read(R / "pubmed_screen.json")
    skip = excluded()
    seen = set()
    report = collections.Counter()
    domain = collections.Counter()
    counts = collections.Counter()
    all_nct = set()
    searched = set(v for group in searches().values() for v in group)
    eligible = []
    with (R / "screening.jsonl").open("w") as log:
        for p in sorted(q.with_suffix(".gz") for q in B.glob("*.xml.jsonl")):
            rows = lines(p.with_suffix(".jsonl"))
            cache = p.with_suffix(".flags")
            if not cache.exists() or cache.stat().st_mtime < max(
                p.with_suffix(".jsonl").stat().st_mtime,
                (ROOT / "code/statistics_checks.py").stat().st_mtime,
            ):
                output = {}
                for raw, a in zip(articles(gzip.open(p).read()), rows, strict=True):
                    if a["status"] != "eligible" or a["doi"] in skip:
                        continue
                    hits = list(scan(ET.fromstring(raw)))
                    if hits:
                        output[a["pmcid"]] = hits
                save(cache, output)
            flags = read(cache)
            for a in rows:
                if a["doi"] in skip:
                    a["status"] = "excluded_doi"
                if a["status"] == "eligible":
                    a["pubmed"] = pm[a["pmid"]]
                    a["status"] = decision(a, a["pubmed"])
                if a["status"] == "eligible":
                    if a["doi"] in seen:
                        a["status"] = "duplicate"
                    else:
                        seen.add(a["doi"])
                        eligible.append((a, flags.get(a["pmcid"], [])))
                report[a["status"]] += 1
                emit(log, {k: v for k, v in a.items() if k not in ("abstract", "nct", "abstract_nct")})
    eligible.sort(
        key=lambda pair: (pair[0]["domain"] == "ortho", not pair[0]["focus"], pair[0]["pmcid"])
    )
    with (
        (R / "corpus_manifest.jsonl").open("w") as manifest,
        (R / "detector_flags.jsonl").open("w") as f,
    ):
        for a, hits in eligible[:4800]:
            emit(manifest, a)
            domain[a["domain"]] += 1
            all_nct.update(a["nct"])
            for h in hits:
                counts[h["detector"]] += 1
                emit(f, dict(pmcid=a["pmcid"], **h))
    summary = dict(
        total_pmcids_queried=len(searched),
        search_by_domain={d: len(v) for d, v in searches().items()},
        total_xmls_parsed=sum(report.values()),
        screening=report,
        excluded_already_audited_dois=report["excluded_doi"],
        domain_breakdown=domain,
        corpus=sum(domain.values()),
        nct_linked_papers=sum(bool(a["nct"]) for a, _ in eligible[:4800]),
        unique_nct=len(all_nct),
        raw_detector_flags=counts,
    )
    parsed = [v["pmcid"][3:] for v in lines(R / "screening.jsonl")]
    assert len(parsed) == len(set(parsed)) and set(parsed) <= searched
    summary.update(
        missing_xml=sorted(searched - set(parsed)),
        unique_dois_excluded=len(
            {v["doi"] for v in lines(R / "screening.jsonl") if v["status"] == "excluded_doi"}
        ),
        raw_flagged_papers=len({a["pmcid"] for a, h in eligible[:4800] if h}),
        eligible_over_cap=max(0, len(eligible) - 4800),
    )
    summary["pubmed_rct_type"] = sum(
        "Randomized Controlled Trial" in a["pubmed"]["kinds"] for a, h in eligible[:4800]
    )
    summary["pubmed_checked"] = len(pm)
    summary["detector_D"] = {
        "NCT_EXTRACT": summary["nct_linked_papers"],
        "papers_with_abstract_identifier": sum(bool(a["abstract_nct"]) for a, h in eligible[:4800]),
    }
    summary["domain_details"] = {
        d: dict(
            nct_linked=sum(bool(a["nct"]) for a, h in eligible[:4800] if a["domain"] == d),
            pubmed_rct=sum(
                "Randomized Controlled Trial" in a["pubmed"]["kinds"]
                for a, h in eligible[:4800]
                if a["domain"] == d
            ),
        )
        for d in domain
    }
    summary["exclusion_list_sha256"] = hashlib.sha256(
        (ROOT.parent / "ALREADY_AUDITED_OR_POSTED_DOIS.txt").read_bytes()
    ).hexdigest()
    save(R / "scan_summary.json", summary)
    print(summary)


if __name__ == "__main__" and sys.argv[1:] in ([], ["scan"]):
    run_scan()
