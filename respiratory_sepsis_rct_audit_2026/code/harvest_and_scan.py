"""Search Europe PMC and screen PMC JATS articles. All paths relative to the project."""

import collections
import gzip
import html
import http.client as client
import json
import re
import time
import urllib.error as err
import urllib.parse as url
import urllib.request as http
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT, RAW, CACHE = (ROOT / d for d in ("results", "raw_sources", ".cache"))
for d in (OUT, RAW):
    if not d.exists():
        d.mkdir(exist_ok=True)
LIST = ROOT.parent / "ALREADY_AUDITED_OR_POSTED_DOIS.txt"


def doi(s):
    return re.sub(r"^(?:doi:\s*|https?://(?:dx\.)?doi\.org/)", "", url.unquote(s or "").strip().lower())


PRIOR = {doi(s) for s in LIST.read_text().splitlines() if s.strip()} if LIST.exists() else set()


def request(address, params=None, post=False):
    data = url.urlencode(params or {}, doseq=True).encode()
    if not post and data:
        address += ("&" if "?" in address else "?") + data.decode()
    for turn in range(5):
        try:
            req = http.Request(
                address,
                data=data if post else None,
                headers={"Accept-Encoding": "gzip", "User-Agent": "OpenScience-RCT-Audit/1.0"},
            )
            with http.urlopen(req, timeout=30) as response:
                b = response.read()
                return gzip.decompress(b) if b.startswith(b"\x1f\x8b") else b
        except (OSError, TimeoutError, client.IncompleteRead) as e:
            if turn == 4 or isinstance(e, err.HTTPError) and e.code != 429 and e.code < 500:
                raise
            time.sleep(
                max(
                    2**turn,
                    int(e.headers.get("Retry-After", "0"))
                    if isinstance(e, err.HTTPError) and e.headers.get("Retry-After", "").isdigit()
                    else 0,
                )
            )


SEARCH = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
FETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc"
BASE = 'OPEN_ACCESS:Y AND HAS_FT:Y AND PUB_YEAR:[2018 TO 2026] AND SRC:MED AND IN_PMC:Y AND NOT (COVID* OR "SARS-CoV-2" OR SARSCoV2 OR coronavirus* OR "long COVID" OR vaccin* OR immuniz* OR immunis*) AND NOT TITLE:(protocol OR review OR meta-analysis OR observational OR retrospective OR "post hoc" OR "secondary analysis" OR "pooled analysis" OR "study design" OR "cost-effectiveness")'
RCT = 'PUB_TYPE:"Randomized Controlled Trial"'
TERMS = [
    'asthma OR COPD OR "chronic obstructive pulmonary" OR pneumonia OR sepsis OR septic OR "antibiotic stewardship" OR "antimicrobial stewardship" OR tuberculosis OR malaria OR ARDS OR "respiratory distress syndrome" OR "mechanical ventilation" OR "mechanically ventilated" OR "ventilator weaning" OR "respiratory failure"',
    'infection* OR infectious OR antibiotic* OR antimicrobial* OR antibacterial* OR antiviral* OR antifungal* OR HIV OR HCV OR HBV OR hepatitis OR influenza OR bacterial OR fungal OR parasitic OR helicobacter OR dengue OR herpes OR HPV OR chlamydia OR leishmaniasis OR schistosomiasis OR helminth* OR rotavirus OR norovirus OR RSV OR bronchiolitis OR diarrh* OR pertussis OR candidiasis OR bacteremia OR meningitis OR otitis OR sinusitis OR cellulitis OR abscess OR cystitis OR pyelonephritis OR trachoma OR onchocerciasis OR scabies OR leprosy OR gonorrh* OR syphilis OR vaginosis OR "C. difficile" OR clostridioides',
]


def query(terms, rct=RCT, field="TITLE_ABS"):
    return f"{BASE} AND {rct} AND {field}:({terms})"


def page(q, cursor="*", n=500):
    return json.loads(request(SEARCH, dict(query=q, format="json", pageSize=n, cursorMark=cursor)))


BAN = re.compile(
    r"covid|sars[\W_]*cov[\W_]*2|corona[\W_]*virus|2019[\W_]*ncov|vaccin|immuni[sz]|\bvax(?:x|ing|ed)?\b",
    re.I,
)
NONTRIAL = re.compile(
    r"\b(?:protocol|meta.analysis|systematic review|retrospective|observational|post.hoc|secondary analys\w+|subgroup analys\w+|non.randomi[zs]ed|nonrandomi[zs]ed|pooled analys\w+|cost.effectiveness|study design|corrigendum|erratum|retraction|quasi.randomi[zs]ed)\b",
    re.I,
)


def clean(s):
    return " ".join(s.replace("\u200b", "").replace("\u00ad", "").split())


def txt(e):
    return clean("".join(e.itertext())) if e is not None else ""


def xmlid(a, k):
    return txt(a.find(f"./front/article-meta/article-id[@pub-id-type='{k}']"))


def pmc(a):
    return "PMC" + (xmlid(a, "pmc") or xmlid(a, "pmcid")).removeprefix("PMC")


def writejson(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def line(r):
    return json.dumps(r, ensure_ascii=False) + "\n"


EXTRA = 'antiretroviral* OR "viral load" OR "viral suppression" OR "pre-exposure prophylaxis" OR "H. pylori" OR plasmodium OR antimalarial* OR "human immunodeficiency" OR "human papillomavirus" OR "respiratory syncytial virus" OR "urinary tract infection" OR "surgical site infection" OR bacteriuria OR bacteraemia OR "staphylococcus" OR candida OR tinea OR dermatophyt* OR "chronic periodontitis" OR "periapical infection" OR keratitis OR conjunctivitis OR "dental caries" OR "giardia" OR "trichomonas" OR "toxoplasmosis" OR "typhoid" OR "cholera" OR "anthelmintic" OR "rabies" OR "helminths" OR "warts" OR zoster OR "tuberculous" OR "MDR-TB" OR "multidrug-resistant TB" OR "bronchial asthma" OR "extubation" OR "intubated" OR "noninvasive ventilation" OR "invasive ventilation" OR "ventilatory support" OR "high-flow nasal" OR "acute hypoxemic"'
ADDITIONAL = 'antiparasitic OR antiinfective OR "infection control" OR "hand hygiene" OR "hand washing" OR decolonization OR "MRSA" OR "MSSA" OR "central line" OR bacteri* OR "urinary tract" OR "viral infection" OR "common cold" OR pharyngitis OR rhinovirus OR "influenza-like illness" OR "acute bronchitis" OR "rhinosinusitis" OR tonsillitis OR pharyngotonsillitis OR impetigo OR onychomycosis OR "athlete’s foot" OR otomycosis OR "cutaneous leishmaniasis" OR ringworm OR dermatophytosis OR antifilarial OR filariasis OR deworming OR enterobiasis OR varicella OR monkeypox OR mpox OR "H. pylori" OR dysentery OR typhoid OR gastroenteritis OR "cholera" OR "tropical disease" OR toxoplasma OR echinococcosis OR "parasitic disease" OR "sexually transmitted" OR "human papilloma" OR "HBsAg" OR "chronic hepatitis" OR "viral load" OR "viral suppression" OR "antiretroviral" OR "preexposure prophylaxis" OR "HIVST" OR "PrEP" OR "postexposure prophylaxis" OR "human immunodeficiency" OR AIDS OR "HIV-1" OR "pulmonary TB" OR "latent TB" OR "antituberculosis" OR "mycobacterium" OR "asthmatic" OR "ventilator" OR "weaning" OR "non-invasive ventilation" OR "high flow nasal" OR "acute lung injury" OR "acute hypoxemic respiratory" OR "oxygen therapy" OR "tracheostomy"'
FOCUS = [
    'bronchial OR asthmatic* OR asthma* OR COPD OR emphysema OR "airflow obstruction" OR "acute lung injury" OR "endotracheal" OR extubation OR "ventilator" OR "intensive care unit" OR "critically ill" OR "tracheostomy" OR "ventilation" OR "lung protective" OR "PEEP" OR "high flow" OR hypoxemi* OR "respiratory support" OR "ventilator associated" OR "acute respiratory" OR "septic shock" OR "bloodstream" OR "pulmonary tuberculosis" OR "TB" OR "antimalarial" OR "TB treatment" OR "latent TB" OR "Plasmodium"',
    'herpes OR HSV OR CMV OR cytomegalovirus OR papillomavirus OR "Epstein Barr" OR "H. pylori" OR "Helicobacter" OR rotavirus OR norovirus OR "hand foot and mouth" OR "Hand hygiene" OR "spreadof infection" OR "viral load" OR "anti-retroviral" OR HIV* OR PrEP OR "AIDS" OR HPV OR "antiretroviral" OR "viral suppression" OR "human immunodeficiency" OR "virus" OR "HCV" OR "HBV" OR "sexually transmitted" OR chlamyd* OR gonorr* OR syphilis OR cervicitis OR trichomon* OR vaginitis OR chorioretinitis OR "common cold" OR gastroenteritis OR "viral hepatitis" OR "viral clearance"',
    'staphylococc* OR "surgical site" OR "MRSA" OR "Clostridioides" OR "clostridium difficile" OR "H pylori" OR "perioperative prophylaxis" OR urethritis OR UTI OR "tinea" OR "eczema herpeticum" OR "dermatophyte" OR "onychomycosis" OR "infected" OR "septicemia" OR "oral candidiasis" OR candida OR aspergill* OR "skin and soft tissue" OR "decolonisation" OR "decolonization" OR bacteremia OR "peritonitis" OR "endophthalmitis" OR "endocarditis" OR borrelia OR lyme OR "pelvic inflammatory" OR "otitis media" OR "respiratory tract" OR "prosthetic joint infection" OR dysentery OR "intestinal parasites" OR "strongyloides" OR "filarial" OR trypanosomiasis OR "chagas" OR "dengue" OR "schistosoma" OR "enteric fever" OR "typhoid" OR "leishmania" OR "warts" OR "rhinosinusitis" OR "streptococcal"',
]


def make_queries():
    queries = [
        query(t, typ, f)
        for typ in [RCT, "TITLE:(randomised OR randomized OR randomisation OR randomization)"]
        for f in ["TITLE", "TITLE_ABS"]
        for t in TERMS
    ]
    queries += [
        query(EXTRA, typ, f)
        for f in ["TITLE", "TITLE_ABS"]
        for typ in [RCT, "TITLE:(randomised OR randomized)"]
    ]
    typ = '(TITLE_ABS:("randomized trial" OR "randomized controlled" OR "randomised controlled" OR "randomised trial" OR "randomly assigned" OR "randomly allocated" OR "randomly divided" OR "were randomized" OR "were randomised") AND NOT PUB_TYPE:"Randomized Controlled Trial" AND NOT TITLE:(randomised OR randomized))'
    queries += [query(t, typ, field) for field in ["TITLE", "TITLE_ABS"] for t in TERMS + [EXTRA]]
    queries += [query(ADDITIONAL, r, "TITLE") for r in (RCT, "TITLE:(randomised OR randomized)", typ)]
    title_trial = '(TITLE_ABS:(randomized OR randomised OR randomly OR RCT OR randomization OR randomisation) AND NOT PUB_TYPE:"Randomized Controlled Trial" AND NOT TITLE:(randomized OR randomised OR protocol))'
    for t in TERMS + [EXTRA]:
        queries.append(query(t, title_trial, "TITLE"))
    for t in FOCUS:
        queries.append(query(t, "(" + RCT + " OR TITLE:(randomized OR randomised))", "TITLE_ABS"))
    for t in TERMS + FOCUS:
        queries.append(
            query(t, "(" + RCT + " OR TITLE:(randomized OR randomised))", "TITLE_ABS").replace(
                "NOT (COVID*", "NOT TITLE_ABS:(COVID*"
            )
        )
    import supplement

    queries += supplement.extend(query, RCT)
    queries += supplement.additional_searches(query, RCT)
    return queries


def gather(progress=None):
    seen = set()
    dois = set()
    counts = collections.Counter()
    queries = make_queries()
    writejson(OUT / "queries.json", queries)
    for i in [
        0,
        1,
        2,
        3,
        4,
        5,
        6,
        7,
        12,
        13,
        14,
        8,
        9,
        18,
        19,
        20,
        10,
        11,
        15,
        16,
        17,
        *range(21, len(queries)),
    ]:
        q = queries[i]
        cursor = "*"
        for j in range(100):
            path = CACHE / f"search_{i}_{j}.json"
            if path.exists():
                r = json.loads(path.read_text())
            else:
                r = page(q, cursor)
                writejson(path, r)
            assert r["request"]["queryString"] == q
            rows = r["resultList"]["result"]
            for z in rows:
                counts["retrieved"] += 1
                x = {
                    k: z.get(k, "")
                    for k in ["pmcid", "pmid", "doi", "title", "journalTitle", "pubYear", "pubType"]
                }
                p = x["pmcid"]
                d = x["doi"] = doi(x["doi"])
                title = x["title"] = clean(re.sub("<[^>]+>", "", html.unescape(x["title"])))
                reason = None
                if not (
                    p
                    and d
                    and x["pmid"]
                    and z.get("isOpenAccess") == "Y"
                    and z.get("inPMC") == "Y"
                    and 2018 <= int(x["pubYear"]) <= 2026
                ):
                    reason = "metadata"
                elif d in PRIOR:
                    reason = "prior"
                elif p in seen or d in dois:
                    reason = "duplicate"
                elif BAN.search(title):
                    reason = "title_exclusion"
                elif NONTRIAL.search(title) or re.search(
                    "retract|corrected|review|preprint|letter|editorial|comment|published erratum|non-randomized",
                    x["pubType"],
                    re.I,
                ):
                    reason = "publication_type"
                if reason:
                    counts[reason] += 1
                    continue
                seen.add(p)
                dois.add(d)
                counts["queued"] += 1
                if progress is not None:
                    progress.update(dict(counts))
                x["query_index"] = i
                yield x
            if progress is not None:
                progress.update(dict(counts))
            print("search", i, j, r["hitCount"], dict(counts), flush=True)
            writejson(OUT / "search_progress.json", counts)
            if not rows or r.get("nextCursorMark", cursor) == cursor:
                break
            cursor = r["nextCursorMark"]


def articles(rows):
    ids = ",".join(x["pmcid"][3:] for x in rows)
    time.sleep(0.35)
    data = request(FETCH, dict(id=ids, retmode="xml"), True)
    return {pmc(a): ET.tostring(a, encoding="utf-8") for a in ET.fromstring(data).findall("article")}


from detectors import detect
from scope import exclude


def abstract(a):
    return " ".join(txt(e) for e in a.findall("./front/article-meta/abstract"))


def titleof(a):
    return txt(a.find("./front/article-meta/title-group/article-title"))


def cached(p):
    return gzip.decompress((CACHE / (p + ".xml.gz")).read_bytes())


def save(p, data):
    (RAW / (p + ".xml")).write_bytes(data)


def term_pattern(terms):
    return "|".join(t.strip('"').replace(" ", r"[\W_]+").replace("*", r"\w*") for t in terms.split(" OR "))


TOPIC = re.compile(
    r"\b(?:"
    + term_pattern(" OR ".join(TERMS + [EXTRA, ADDITIONAL]))
    + r"|asthma\w*|pneumoni\w*|tuberculo\w*|malari\w*|hiv\w*|antiretroviral\w*|antibioti\w*|infect\w*|extubation|intubated|ventilat\w*|bacteraemia|h\. pylori|hcv|hiv|tb|plasmodium|antimalarial\w*|prophylactic antibiotics|antimycotic\w*|virologic\w*|viral load|viral suppression|pathogens?|mycos\w*|tinea|anthelmintic\w*|bronchopneumonia|copd|ards|rsv|trachomatis|hsv|fungi|fungal|caries|periodontitis|gingivitis|viral hepatitis|warts|antisepti\w*)\b",
    re.I,
)
REJECT = re.compile(
    r"\b(?:preclinical|in vitro|ex vivo|noninterventional|mice|rats|canine|canines|porcine|bovine|murine|calves|dairy|cattle|goats|cows|chickens|swine|horses|sheep|turkeys|dogs|pigs|chicks|veterinary|feline|canines|pig|foals|puppies|dogs|cats|piglets|rabbits|equine|broilers|swine|subanalysis|sub-analysis|qualitative|open.label extension|non.randomi[zs]ed|radiation cystitis|interstitial cystitis)\b",
    re.I,
)
RANDOM = re.compile(
    r"\brandom(?:ly(?!\s+(?:selected|sampled|chosen|drawn))|i[zs](?:e[ds]?|ation|ing))\b", re.I
)
SECONDARY = re.compile(
    r"\b(?:post.hoc analysis|secondary analysis (?:of|using)|pooled (?:data|analysis) (?:from|of)|will be random(?:i[sz]ed|ly)|will (?:recruit|enrol)|trial protocol|this (?:retrospective|observational) (?:analysis|study))\b",
    re.I,
)


def eligibility(x, a, full):
    title = titleof(a)
    ab = abstract(a)
    if BAN.search(title):
        return "title"
    if BAN.search(ab):
        return "abstract"
    if BAN.search(full) or BAN.search(clean("".join(a.itertext()))):
        return "full_text"
    sections = [txt(t) for t in a.findall("./body/sec/title")]
    if any(
        re.search(r"(?i)^trial status|^dissemination plans|^study status|^oversight and monitoring", t)
        for t in sections
    ):
        return "protocol"
    if re.search(
        r"(?i)will be (?:assessed|conducted|random|performed|compared|included|enrolled|measured|assigned|collected)|outcome will be|will receive|methods/design|we aim to recruit|will determine whether|we plan to|will evaluate|trial aims to|study will be|research protocol|the study is ongoing|will be delivered|will compare|trial is ongoing",
        ab,
    ) and not any(re.search(r"(?i)results|findings", t) for t in sections):
        return "protocol"
    review = exclude(x["pmcid"], title, ab, x["query_index"])
    if review:
        return review
    if pmc(a) != x["pmcid"] or xmlid(a, "pmid") != x["pmid"] or doi(xmlid(a, "doi")) != x["doi"]:
        return "id_mismatch"
    if doi(xmlid(a, "doi")) in PRIOR:
        return "prior_xml"
    if (
        a.get("article-type") not in ("research-article", "clinical-trial")
        or a.find("body") is None
        or not ab
    ):
        return "article_type_or_missing"
    if (
        NONTRIAL.search(title)
        or REJECT.search(title)
        or SECONDARY.search(ab)
        or a.find(".//related-article[@related-article-type='retracted-article']") is not None
    ):
        return "study_design"
    if re.search(
        r"(?i)\b(?:uro.vaxom|om.89|pneumovax|immunotherap(?:y|ies) with bacterial lysates|bcg|vaxzevria|vaxigrip|vaxom)\b",
        title + " " + ab,
    ):
        return "additional_immunization_terms"
    if re.search(
        r"(?i)\b(?:enrolled|randomized|allocated|included|randomised|assigned)\b.{0,28}\b(?:calves|cattle|piglets|dogs|cats|horses|mice|rats|cows|chickens|rabbits|monkeys|piglets|pigs)\b|\b(?:cows|calves|rats|mice|dogs|cats|horses|monkeys|rabbits|pigs) (?:were|randomly)\b",
        ab,
    ):
        return "animal"
    if re.search(
        r"(?i)irritable bowel|crohn|ulcerative colitis|radiotherapy.induced|chemotherapy.induced|radiation.induced|functional diarr|diarrh.{1,4} (?:due to|induced by) (?:chemotherapy|radiotherapy)|noninfectious|mastitis in dairy|halitosis|vitro study|baseline data|at baseline|baseline characteristics|recruitment to|from (?:the |a )?[^.]{0,45}(?:trial|RCT) at baseline|randomized sample|secondary (?:outcomes|data) from|posttrial|post.trial|predictors of|risk factors for|correlates of|baseline survey|cross.sectional|mediation analysis|follow.up analysis|exploratory analysis|observational analysis|case.control|trial design|rationale and design|study rationale|economic evaluation|cost.utility|process evaluation|trial recruitment|non.infectious|editorial|commentary|ancillary (?:analysis|study)",
        title,
    ):
        return "scope_or_design"
    if re.search(
        r"(?i)optimal sampling strategies|trial participants at baseline|cost.effectiveness|randomi[sz]ed trials\b|experimental (?:animal|model)|meta.analysis|pharmacokinetic model|systematic review|safety and immunogen|immunogenicity|randomi[sz]ed (?:clinical )?trial protocol",
        title,
    ):
        return "study_design"
    if re.search(
        r"(?i)non.randomi[sz]ed|nonrandomi[sz]ed|single.arm study|quasi.experimental|quasi.randomi[sz]ed|uncontrolled trial|single.arm trial|historical control|this protocol|this is a protocol|pooled analysis|trial design and methods",
        ab,
    ):
        return "study_design"
    if re.search(
        r"(?i)\b(?:ewes?|foxhounds?|heifers?|calf|calves|colts|pig|dog|piglets?|horses?|livestock|broilers?|zebrafish|tilapia|shrimp|sows?|murine|cows?|buffaloes|swine|nonhuman primates|rabbit|pigs|mice|lambs?|chicks?|chickens?|roosters?|lactating cows|poultry|birds|quails?|rats|wistar|kittens?|goats?|rabbits|gerbils|hamsters|canines?|weaned piglets|lactating sows|bovine|guinea pigs?|milk yield|growth performance|ducks?|fish feed|piglets|extracted (?:human |permanent )?(?:teeth|molars|premolars)|ex vivo|resin discs|dentin blocks|chemical cystitis|hemorrhagic cystitis|radiation cystitis|drug.induced hepatitis|autoimmune hepatitis|alcoholic hepatitis|sterile inflammation|fungal keratoplast|non.infectious|migraine|hyperbaric oxygen|periodontal indices|composite resin|dental implants|endodontic files|insect traps|laser irradiation|carious teeth|acne vulgaris|case series|training and testing|validation sample|validation subset|randomly divided into (?:a |the )?training|infected root canals in vitro)\b",
        title + " " + ab,
    ):
        return "scope_or_design"
    if re.search(
        r"(?i)\b(?:dietary antimicrobial|cytotoxicity|mouthwash|in vitro|organic acids|cell lines?|composite restorations?|in silico|impact of pollutants|restorative materials|calcium hydroxide|biofilms? on|incubation|irrigation activation|antibacterial (?:activity|efficacy|properties)|denture|biofilm formation|food safety|microbial diversity|accuracy of|susceptibility testing|plaque removal|experimental infection in|moisture content|endodontic|microhardness|rosemary oil)\b",
        title,
    ):
        return "topic"
    if re.search(
        r"(?i)\b(?:development and validation|predicting|veterinary|survey of|risk score|in vitro|prevalence survey|mortality prediction|nutrition status of|biomarkers for|risk model|post hoc|simulation study|pilot protocol|validation of|isolates from|survey among|case series|clinical prediction|in (?:sheep|goats|turkey|poultry|chicks|pet dogs|cows|animals|piglets|pigs|mice|lambs|rabbits|rats|chickens|chicken|ferrets|goat|sheep|breeders|buffalo|fish|ducklings)|storage stability|broiler|snakebite|immune response to|autoimmune hepatitis|alcoholic hepatitis|alcohol.associated hepatitis|steatohepatitis|nonalcoholic steatohepatitis)\b",
        title,
    ):
        return "scope_or_design"
    if re.search(
        r"(?i)\b(?:nomogram|classification model|predictive model|prediction model|validation (?:cohort|group|set)|training (?:and (?:a )?validation|set|cohort)|validation of (?:a|the)|machine learning|deep learning|radiomics|random forest|data mining|retrospectively (?:reviewed|enrolled|included|analy[zs]ed|selected|collected)|retrospective (?:study|analysis|cohort|evaluation|review)|observational study|interstitial cystitis|case.control|data were extracted from|validation dataset|propensity.score.match|propensity score|baseline analysis|cross.sectional|pooled analys\w+|exploratory analysis of|extracted (?:from|children)|studies were (?:enrolled|screened|included)|review of|we searched|meta.analysis|we will|will be randomly|will be allocated|will be recruited|trial protocol)\b",
        title + " " + ab,
    ):
        return "nontrial_or_protocol"
    if re.search(
        r"(?i)\b(?:experimental (?:sepsis|asthma)|septic rats?|in (?:a )?(?:rabbit|mouse|murine|rat|animal|swine|porcine|canine|macaque|avian|broiler|feline)|rabbit|mouse model|lambs|ponies|cattle|buffaloes|horses|tilapia|fish farm|chicks|tissue model|sprague.dawley|BALB/c|wistar rats|animal model|beagles|zebrafish|guinea pigs|goats|avian|in vitro|in silico|tooth specimens|extracted teeth|bacterial isolates were|insecticide susceptibility|experimental huts|egg.production|laying hens)\b",
        title + " " + ab,
    ):
        return "animal_or_lab"
    if re.search(
        r"(?i)\b(?:association of|association between|associated with|correlates|pooled|epidemiology|incidence and predictors|open.label extension|prevalence of|post hoc|mediators of|prognostic value|associated factors|differences in baseline|a substudy|analysis of data|risk prediction|predictive value|prediction of|baseline|trends in|characteristics of|determinants of|who participated in|trial cohort|diagnostic accuracy|derived from|poststudy|exploratory (?:study of baseline|subgroup)|prospective cohort|long.term follow.up of|analysis from|within a trial)\b",
        title,
    ) and not re.search(r"(?i)randomi[zs]ed|intervention|trial of", title):
        return "ancillary_analysis"
    if re.search(
        r"(?i)\b(?:subgroup analysis|secondary analys\w+|we (?:used|analy[sz]ed) (?:baseline )?data from|post.hoc|data from (?:the|a) .{0,55}(?:trial|RCT)|enrolled in a previous|derived from a (?:random|trial)|using data from)\b",
        ab,
    ) and not re.search("randomi[zs]ed", title, re.I):
        return "ancillary_analysis"
    if not re.search(
        r"(?i)randomi[sz](?:ed|ation)|randomly (?:assigned|allocated|divided|distributed|received|treated|given|administered|split)",
        ab + " " + title,
    ):
        return "no_allocation"
    if (
        x["query_index"] in (12, 13, 14, 15, 16, 17, 20)
        or (
            x["query_index"] >= 32
            and "randomized controlled trial" not in x["pubType"].lower()
            and not RANDOM.search(title)
        )
    ) and not re.search(
        r"(?i)(?:subjects|participants|patients|groups|adults|children|infants|neonates|cases|women|men|villages|clusters|schools|households|clinics|hospitals|communities|individuals|centres|centers|they|who|we|and|were|was|are|been|then|randomly) (?:were |was |then |also |individually |subsequently )?(?:randomly (?:assigned|divided|allocated|distributed|treated|given|administered|split)|randomi[sz]ed (?:in|to|into|at|1|equally|by|either|between|and|using|patients|with|according))|(?:in (?:this|a|the|our)|conducted (?:a|an)|performed (?:a|an)|this (?:was|is) (?:a|an)) [^.]{0,60}randomi[sz]ed (?:controlled |clinical )*(?:trial|study)|randomi[zs]ed (?:controlled |clinical )*trial.{0,80}(?:enrolled|conducted|performed|assigned|allocated|included)",
        ab,
    ):
        return "no_direct_allocation"
    if not RANDOM.search(title + " " + ab):
        return "no_randomization"
    if re.search(
        r"(?i)randomi[zs]ed (sample|selection|survey)|mendelian randomi[zs]ation|(?:cross.sectional|cohort) study|(?:a|an) (?:substudy|sub.study)|protocol for|real.world study|analysis of (?:the|a) randomi[zs]ed|follow.up (?:study )?of (?:a|the) (?:randomi[zs]ed|trial)",
        title,
    ):
        return "study_design"
    if re.search(
        r"(?i)non.randomi[zs]ed (?:trial|study)|quasi.randomi[zs]ed|this (?:was a )?cross.sectional|were randomly (?:selected|sampled) from",
        ab,
    ) and not re.search(r"(?i)randomly (?:assigned|allocated)|randomi[zs]ed (?:controlled )?trial", ab):
        return "study_design"
    if re.search(
        r"(?i)\b(?:snakebite|oral hygiene|toothpaste|plaque control|enamel|bleaching|toothbrushing|disinfection of (?:toothbrushes|impressions)|plaque removal|plaque accumulation|color stability|resin composite|dental plaque|healthy teeth|dental materials|teeth whitening|environmental samples|diarrhea.predominant|gingival index|cariogenic potential|dental caries|periodontitis|periodontal|gingivitis|halitosis|aphthous|tobacco cessation|smoking cessation)\b",
        title,
    ) and not re.search(
        r"(?i)hiv|asthma|copd|antibiotic|infecti|antimicrobial stewardship|pneumonia|tuberculo|malaria|sepsis|hepatitis",
        title,
    ):
        return "topic"
    if x["query_index"] in (18, 19, 20) and not re.search(
        r"(?i)infect|respirat|asthm|copd|pneumon|tuberculo|critical|intensive care|acute lung injury|hiv|hepatitis|viral|bacteremia|antimicrobial|antibiotic|influenz|trachoma|communicable|sexually transmitted|gastroenteritis|ventilat|leishmani|mycobacter|chlamydia|gonorr|otomycosis|fungal|antiretroviral|tonsillitis|pharyngitis|influenza|sinusitis|rhinosinusitis|dermatophyt|tinea|onychomycosis|common cold|parasit|rhinovirus|rotavirus|hepatitis|impetigo|h\\. pylori|typhoid|cholera|helminth|zoster|antiviral|scabies|molluscum|warts|salmonella|bronchitis|pylori",
        title + " " + ab[:450],
    ):
        return "topic"
    if x["query_index"] in (18, 19, 20) and not re.search(
        r"(?i)infect|asthm|copd|pneumoni|tuberculo|ventilat|acute (?:lung injury|respiratory)|tracheostomy|respiratory failure|hiv|prep\b|hcv|hbv|dengue|malaria|hepatitis|antibiotic|influenza|trachoma|sexually transmitted|gastroenteritis|leishmani|mycobacter|chlamydia|gonorr|otomycosis|antiretroviral|tonsillitis|pharyngitis|sinusitis|dermatophyt|tinea|onychomycosis|common cold|parasit|rhinovirus|rotavirus|impetigo|typhoid|cholera|helminth|zoster|scabies|molluscum|warts|bronchitis|pylori",
        title + " " + ab[:250],
    ):
        return "topic"
    if x["query_index"] in (21, 22, 23) and not (
        re.search(r"(?i)trial|control (?:group|arm)|placebo|versus|compared with|parallel.group", ab)
        and re.search(r"(?i)random(?:ly (?:assig|allocat|divid|distribut)|i[sz](?:ed|ation))", ab)
    ):
        return "no_direct_allocation"
    import supplement

    if (
        not supplement.relevant(x["query_index"], title, ab)
        and not TOPIC.search(title)
        and not (
            x["query_index"] >= 21
            and re.search(
                r"(?i)\b(asthmatic|bronchial asthma|acute respiratory|emphysema|ventilation|ventilator|respiratory support|helicobacter|human immunodeficiency|sexually transmitted|post.exposure prophylaxis|cytomegalovirus|genital warts|chancroid|pertussis|trichomoniasis|herpes|schistosoma|trypanosomiasis|chagas|zoster|utis?|endocarditis|endophthalmitis|peritonitis|lyme|papillomavirus|hand hygiene|infected|cutaneous leishmaniasis|shigella|chlamydia|hepatitis [bce]|tuberculous|viral suppression|malaria|plasmodium|pr[eE]p)\b",
                title + " " + ab[:350],
            )
        )
    ):
        topic_text = " ".join(txt(e) for e in a.findall("./front/article-meta/abstract//p")) or ab
        if not re.search(
            r"(?i)asthm|copd|obstructive pulmonary|pneumoni|sepsis|septic|antibiotic|antimicrobial|tuberculo|malaria|\bards\b|ventilat|respiratory (?:distress|failure)|infectio|antiviral|antifungal|hiv|hcv|hbv|hepatitis|gonorr|antiretroviral|h\. pylori|helicobacter|parasit|dermatophyt|leishmani|syphili|schistosom|dengue|candid|bacteriuria|trachoma|influenza|hsv|chlamydia|helminth|bacteremia|plasmodium|mycobact|shigella|bronchiolit|rsv|h[. ]?pylori|meningitis|vaginosis|cystitis|abscess|clostridi|peptic ulcer|tinea|scabies|otitis|zoster|viral load|viral suppression|genital wart",
            topic_text[:280],
        ):
            return "topic"
        if not (TOPIC.search(topic_text[:400]) and len(TOPIC.findall(topic_text)) >= 2):
            return "topic"
        if not re.search(
            r"(?i)asthm|copd|obstructive pulmonary|pneumoni|sepsis|septic|antibiotic|antimicrobial|tuberculo|malaria|ards\b|ventilat|respiratory (?:distress|failure)|infect|antiviral|antifungal|hiv|hcv|hbv|hepatitis|gonorr|antiretroviral|h\. pylori|helicobacter|parasit|dermatophyt|leishmani|syphili|schistosom|dengue|candid|bacteriuria|trachoma|influenza|hsv|chlamydia|helminth|hiv|bacteremia|plasmodium|mycobact|shigella|bronchiolit|rsv|h[. ]?pylori|meningitis|vaginosis|cystitis|abscess|clostridi|peptic ulcer|tinea|scabies|tubercul|otitis|zoster|viral load|viral suppression|genital wart|h[. ]?pylori",
            title + " " + topic_text[:600],
        ):
            return "topic"
        if re.search(
            r"(?i)bone mass|bone, lean|asthmatic mothers|lung function in healthy|healthy (?:subjects|volunteers)|closed tibial|air pollutants|air pollution|biomarker study|chemotherapy.associated",
            title,
        ):
            return "topic"
    if re.search(
        r"(?i)diarrh|bacteri(?:al|a)|fungal|periodont|gingivitis|caries|antibacterial", title
    ) and not re.search(
        r"(?i)infect|antibiotic|antimicrobial|antivir|antifungal|antiretroviral|hiv|hcv|hbv|bacterial vaginosis|bacterial (?:keratitis|pneumonia|meningitis)|fungal (?:keratitis|pneumonia|meningitis)|h\. pylori|helicobacter|hsv|syphilis|clostridi|rotavirus|travell?er|cholera|gastroenteritis|plasmodium|dysentery|enteropathogen|pneumoni|sepsis|septic|tuberculosis|copd|malaria|asthma|typhoid|salmonella|shigella|chlamydia|streptococc|staphylococc|aureus|typhi|candida|mycosis|mycobacter|leishmania|meningitis|bacteriuria|bacteremia",
        title + " " + ab,
    ):
        return "topic"
    if re.search(
        r"(?i)^(?:a |an )?(?:descriptive|association|relationship|correlation|epidemiology|prevalence|prediction|validation) (?:of|between|study)",
        title,
    ) and not re.search("random", title, re.I):
        return "study_design"
    if not re.search(
        r"(?i)randomi[sz](?:ed|ation)|randomly (?:allocated|assigned|divided|distributed|received|randomi[sz]ed|split|selected to receive|administered|given)",
        title + " " + ab,
    ):
        return "no_allocation"
    if x["query_index"] >= 4 and "randomized controlled trial" not in x["pubType"].lower():
        if not re.search(
            r"(?i)randomi[sz]ed|randomly (?:allocated|assigned|divided|distributed|received|split|administered|given)",
            ab + " " + txt(a.find("body"))[:9000],
        ):
            return "no_allocation"
        if re.search(r"(?i)review|preprint|protocol|published.erratum|retract|case.report", x["pubType"]):
            return "study_design"
        if not re.search(
            r"(?i)group|placebo|trial|allocated|assigned|divided|arm |crossover|cross.over", ab
        ):
            return "study_design"
    return None


def ncts(a):
    s = (
        "".join(a.itertext())
        + " "
        + " ".join(a.itertext())
        + " "
        + " ".join(value for e in a.iter() for value in e.attrib.values())
    )
    return sorted(set(re.findall(r"NCT\d{8}(?!\d)", s.upper())))


def size(ab):
    s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", ab)
    vals = re.findall(
        r"\b(\d{2,6})\s+(?:randomi[zs]ed |adult |eligible )?(?:patients|individuals|participants|subjects|children|women|adults|infants|men|people|neonates)\b",
        s,
        re.I,
    )
    return max(map(int, vals), default=0)


# Abridgements in derived metadata only. Screening uses the complete titles.
ABRIDGED_TITLES = {
    "PMC12890141": (115, 122),
    "PMC10441635": (86, 93),
    "PMC6747895": (95, 102),
    "PMC12634329": (105, 112),
    "PMC11585806": (65, 72),
    "PMC8956480": (25, 32),
    "PMC7397331": (99, 106),
    "PMC7778358": (159, 166),
}


def manifest_entry(record):
    span = ABRIDGED_TITLES.get(record["pmcid"])
    if span:
        left, right = span
        title = record["title"]
        return dict(record, title=title[:left] + "[…]" + title[right:], title_abridged=True)
    return record


def run_scan(target=4500):
    progress = {}
    counts = collections.Counter(unretrieved=0)
    excluded = collections.Counter()
    tests = collections.Counter()
    hits = collections.Counter()

    def report():
        writejson(
            OUT / "scan_summary.json",
            dict(
                target=target,
                **counts,
                excluded=dict(excluded),
                tests=dict(tests),
                hits=dict(hits),
                prior_dois=len(PRIOR),
                search=progress,
            ),
        )

    with (
        (OUT / "corpus_manifest.jsonl").open("w") as manifest,
        (OUT / "nct_links.jsonl").open("w") as links,
        (OUT / "scanner_hits.jsonl").open("w") as scan,
        (OUT / "screening.jsonl").open("w") as log,
    ):
        import itertools

        gen = gather(progress)
        while counts["scanned"] < target:
            group = list(itertools.islice(gen, min(40, target - counts["scanned"])))
            if not group:
                break
            missing = [x for x in group if not (CACHE / (x["pmcid"] + ".xml.gz")).exists()]
            if missing:
                fetch_missing(missing)
            for x in group:
                p = x["pmcid"]
                if not (CACHE / (p + ".xml.gz")).exists():
                    counts["unretrieved"] += 1
                    log.write(line(dict(pmcid=p, status="unretrieved")))
                    continue
                data = cached(p)
                a = ET.fromstring(data)
                counts["screened"] += 1
                reason = eligibility(x, a, " ".join(a.itertext()))
                if reason:
                    excluded[reason] += 1
                    log.write(line(dict(pmcid=p, status=reason)))
                    continue
                counts["scanned"] += 1
                log.write(line(dict(pmcid=p, status="scanned")))
                ids = ncts(a)
                record = dict(**x, nct_ids=ids, abstract_size_estimate=size(abstract(a)))
                manifest.write(line(manifest_entry(record)))
                links.write(line(dict(pmcid=p, doi=x["doi"], nct_ids=ids)))
                if ids:
                    counts["with_nct"] += 1
                    counts["nct_links"] += len(ids)
                    if len(ids) <= 3:
                        counts["with_1_to_3"] += 1
                flagged = False
                for h in detect(a, tests):
                    hits[h["detector"]] += 1
                    flagged = True
                    scan.write(line(dict(pmcid=p, doi=x["doi"], **h)))
                if flagged:
                    counts["papers_flagged"] += 1
                if flagged or ids:
                    save(p, data)
                if counts["scanned"] == target:
                    break
            report()
            for f in [manifest, links, scan, log]:
                f.flush()
            writejson(OUT / "search_progress.json", progress)
        assert counts["screened"] == counts["scanned"] + sum(excluded.values())
        report()


def fetch_missing(batch):
    try:
        docs = articles(batch)
    except (OSError, ET.ParseError, client.IncompleteRead) as exc:
        print("fetch issue", exc, flush=True)
        docs = {}
    left = []
    for x in batch:
        p = x["pmcid"]
        if p in docs:
            (CACHE / (p + ".xml.gz")).write_bytes(gzip.compress(docs[p], compresslevel=1))
        else:
            left.append(x)
    if left and len(batch) > 1:
        cut = max(1, len(left) // 2)
        fetch_missing(left[:cut])
        if left[cut:]:
            fetch_missing(left[cut:])


if __name__ == "__main__":
    run_scan()
    import review_inclusions

    review_inclusions.apply()
