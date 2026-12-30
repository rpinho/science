"""Run from the workspace root. Cached harvest and PMC batch retrieval."""

import re
import json
import gzip
import time
import zipfile
import sys
import requests
import random
from pathlib import Path
from lxml import etree as ET

R = Path("results")
S = Path("raw_sources")
C = S / "cache"
C.mkdir(exist_ok=True)


def write(p, x):
    p.write_text(json.dumps(x, ensure_ascii=False, indent=2) + "\n")


def lines(p, rows):
    p.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows))


def read(p):
    return [json.loads(x) for x in p.read_text().splitlines()]


def exclusions():
    pattern = re.compile(rb"10\.\d{4,9}/[-._;()/:a-z0-9+%]+", re.I)

    def extract(b):
        for match in pattern.finditer(b):
            s = match[0].decode().lower().rstrip(".,;:")
            while s.endswith(")") and s.count(")") > s.count("("):
                s = s[:-1]
            if s:
                yield s

    base = Path("../ALREADY_AUDITED_OR_POSTED_DOIS.txt")
    pool = set(base.read_text().lower().split()) | set(extract(base.read_bytes()))
    counts = {base.name: len(pool)}
    for d in sorted(Path("..").glob("disease_audit_*_2026")) + [
        Path("../_release_oncology_rct_audit_2026")
    ]:
        found = set()
        for p in d.rglob("*"):
            if not p.is_file():
                continue
            if p.suffix == ".zip":
                with zipfile.ZipFile(p) as z:
                    for f in z.namelist():
                        b = z.read(f)
                        found.update(
                            extract(
                                gzip.decompress(b) if b.startswith(b"\x1f\x8b") else b
                            )
                        )
            else:
                b = p.read_bytes()
                found.update(
                    extract(gzip.decompress(b) if b.startswith(b"\x1f\x8b") else b)
                )
        counts[d.name] = len(found)
        pool.update(found)
    (R / "excluded_dois.txt").write_text("".join(s + "\n" for s in sorted(pool)))
    write(R / "exclusions.json", dict(counts=counts, unique=len(pool)))
    print("exclusions", len(pool), flush=True)
    return pool


session = requests.Session()


def request(url, post=False, **kwargs):
    for attempt in range(5):
        try:
            r = session.request("POST" if post else "GET", url, timeout=30, **kwargs)
            r.raise_for_status()
            return r
        except requests.RequestException as e:
            print(str(e)[:150], flush=True)
            if attempt == 4:
                raise
            time.sleep(2**attempt)
        finally:
            time.sleep(0.35)


groups = {
    "ADHD": 'ADHD|"attention deficit hyperactivity"|"attention-deficit/hyperactivity"|"attention-deficit hyperactivity"',
    "autism": "autism|autistic",
    "fertility": 'fertility|infertility|IVF|ICSI|"in vitro fertilization"|"in vitro fertilisation"|"assisted reproduction"|"assisted reproductive"|PCOS|"polycystic ovary"|"embryo transfer"|"ovarian stimulation"',
    "obstetrics": 'pregnancy|pregnant|obstetric|obstetrical|antenatal|prenatal|"gestational diabetes"|preeclampsia|pre-eclampsia|"preterm birth"|labor|labour|cesarean|caesarean|parturients',
    "neonatal": "neonatal|neonates|newborn|newborns|infants|infant|preterm",
    "pediatrics": "pediatric|paediatric|children|child|adolescents|schoolchildren",
}


def eligible(a):
    return not (
        re.search(
            r"\b(mendelian|animal models?|farm animals|cows|ewes|sows|rodents?|rabbits?|rats?|bitches|gilts|murine|stallions|bulls?|heifers|dogs?|equine|mares|cattle|sheep|pigs?|buffalo|goats?|SCNT|lambs|calves|mice|quasi-randomi[sz]ed)\b",
            a["title"],
            re.I,
        )
        or re.search(r"\bVet\b|Domest Anim", a["journal"], re.I)
        and "children" not in a["title"].lower()
    )


def finalize(rows):
    lines(R / "harvest_exclusions.jsonl", [a for a in rows if not eligible(a)])
    lines(R / "corpus_manifest.jsonl", [a for a in rows if eligible(a)])


def harvest():
    pool = exclusions()
    seen = set()
    rows = []
    log = []
    for group, terms in groups.items():
        qry = (
            'OPEN_ACCESS:y AND HAS_FT:Y AND PUB_YEAR:[2018 TO 2026] AND SRC:MED AND (PUB_TYPE:"randomized controlled trial" OR PUB_TYPE:"meta-analysis") AND ('
            + " OR ".join("TITLE:" + w for w in terms.split("|"))
            + ")"
        )
        cursor = "*"
        initial = len(rows)
        quota = min(
            5400 - initial,
            dict(fertility=1050, obstetrics=1550, neonatal=825).get(group, 5400),
        )
        while len(rows) - initial < quota:
            res = request(
                "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
                params=dict(query=qry, format="json", pageSize=1000, cursorMark=cursor),
            ).json()
            page = res["resultList"]["result"]
            log.append(
                dict(
                    group=group,
                    query=qry,
                    total=res["hitCount"],
                    page=len(page),
                    cursor=cursor,
                )
            )
            for a in page:
                doi = a.get("doi", "").lower().strip()
                pmc = a.get("pmcid")
                ty = a.get("pubType", "").lower()
                if (
                    not (
                        doi
                        and pmc
                        and a.get("pmid")
                        and a["isOpenAccess"] == "Y"
                        and a["inPMC"] == "Y"
                    )
                    or doi in pool
                    or pmc in seen
                ):
                    continue
                if re.search(
                    "retract|correction|erratum|preprint|protocol|editorial|comment|letter",
                    ty + " " + a["title"].lower(),
                ):
                    continue
                if not re.search("randomized controlled trial|meta-analysis", ty):
                    continue
                rows.append(
                    dict(
                        pmcid=pmc,
                        doi=doi,
                        pmid=a["pmid"],
                        journal=a["journalTitle"],
                        year=int(a["pubYear"]),
                        title=a["title"],
                        pubtype=ty,
                        group=group,
                    )
                )
                seen.add(pmc)
                pool.add(doi)
                if len(rows) - initial >= quota:
                    break
            if (
                not page
                or cursor == res.get("nextCursorMark")
                or not res.get("nextCursorMark")
            ):
                break
            cursor = res["nextCursorMark"]
        print(group, len(rows) - initial, flush=True)
    random.Random(101).shuffle(rows)
    write(R / "queries.json", log)
    finalize(rows)


def fetch(rows):
    todo = [a["pmcid"] for a in rows if not (C / (a["pmcid"] + ".xml.gz")).exists()]
    for i in range(0, len(todo), 40):
        ids = todo[i : i + 40]
        try:
            b = request(
                "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi",
                True,
                data=dict(db="pmc", id=",".join(x[3:] for x in ids), retmode="xml"),
            ).content
            root = ET.fromstring(
                b, ET.XMLParser(resolve_entities=False, huge_tree=True)
            )
            n = 0
            for article in root.findall("article"):
                for t in ("pmcid", "pmc", "pmcaid"):
                    num = article.findtext(
                        f'front/article-meta/article-id[@pub-id-type="{t}"]'
                    )
                    if num:
                        break
                if not num:
                    continue
                key = "PMC" + num.removeprefix("PMC")
                if key in ids:
                    (C / (key + ".xml.gz")).write_bytes(
                        gzip.compress(
                            ET.tostring(article, encoding="UTF-8"), compresslevel=1
                        )
                    )
                    n += 1
            print(i, n, len(b), flush=True)
            if i == 0 and not n:
                print(b[:1200], flush=True)
        except Exception as e:
            print("batch error", i, e, flush=True)


if __name__ == "__main__":
    if not (R / "corpus_manifest.jsonl").exists():
        harvest()
    corpus = read(R / "corpus_manifest.jsonl")
    if "--scan-only" not in sys.argv:
        fetch(corpus)
    if "--fetch-only" not in sys.argv:
        from screening import scan

        scan(corpus)
