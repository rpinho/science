"""Additional PubMed and topical restrictions applied before counting the corpus."""

import re

# Manual review of abbreviations, device names and diagnoses explicit in abstracts.
reviewed = {
    "derm": "13728885 13425418 12124275 11511931 8184496 8284722 7353265 6540397",
    "eye": "11721273 10126147 13582128 12340175 12167193 11736754 11459852 11564627 11584570 10885856 10810745 10788760 10441632 10427524 9415196 9115965 7933202 6278944 12559067 6362801",
    "ortho": "13500714 12462805 11542319 10015953 9803417 9794348 9711981 8023900 6461099 7263152 10299137 8023918 10084539 7718638 6018837 6861078 8766592 6819163",
}


def decision(a, v):
    if any(
        re.search("erratum|concern|retract|correct|update", x, re.I) for x in v["notices"] + v["kinds"]
    ):
        return "notice_link"
    if set(v["kinds"]) & {
        "Clinical Trial Protocol",
        "Preprint",
        "Observational Study",
        "Review",
        "Meta-Analysis",
        "Case Reports",
        "Retracted Publication",
    } or (v["animals"] and not v["humans"]):
        return "pubmed_type"
    title = a["title"]
    ab = a["abstract"]
    if re.search(
        r"\b(?:pooled|meta-analys|trial protocol|subgroup analysis|secondary analysis|study protocol|clinical trial design|randomi[sz]ed trials|controlled trials|systematic review|study rationale|post.hoc|pilot protocol|proof.of.concept protocol)\b",
        title,
        re.I,
    ):
        return "secondary_or_design"
    if re.search(
        r"^predicting |^prediction of|^association of |^promoting adherence|predictors of|design features and rationale",
        title,
        re.I,
    ):
        return "secondary_or_design"
    for d, ids in reviewed.items():
        if a["pmcid"][3:] in ids.split():
            a["domain"] = d
            a["abstract_review"] = True
            return "eligible"
    if not a["focus"] and not re.search(
        {
            "ortho": r"\bTKA\b|\bTHA\b|\bLBP\b|\bTKR\b|\bTHR\b|\bACL[R]?\b|arthroscop|nerve block|joint replacement|epidural|sciatic|pain|joint injection",
            "derm": r"\bhair\b|scalp|comedogen|acne scar|psoria|atopic|eczema|rosacea|alopecia|melasma|vitiligo|urticaria",
            "eye": r"\beye|ocular|cornea|visual acuity|lens|retina|intra.ocular|myopi|glaucoma|macular|tear film|phacoemulsification",
        }[a["domain"]],
        title,
        re.I,
    ):
        return "focus"
    if a["domain"] == "ortho":
        if re.search(
            r"dental|teeth|tooth|endomet|ovaria|intrauter|erectile|in vitro|fertility|wound healing|ulcer|vaginal|periodont|oral surg|lumbar puncture|bone mineral density|osteoporos|lumbar anesthesia|cesarean|lumbar epidural analgesia|lumbar spinal anaesthesia|breast cancer|carpal tunnel|endodont|fat graft|tonsillectomy|waist.to.hip|skin graft|mandibular|gingiv|implant site|diabetic foot|intraovarian|oocyte|infertility|tissue graft",
            title,
            re.I,
        ) and not re.search(
            r"arthroplast|back pain|spine surgery|spinal fusion|knee|lumbar fusion|osteoarthritis",
            title,
            re.I,
        ):
            return "focus"
        if not re.search(
            r"joint|musculoskeletal|rotator|shoulder|tendon|knee|elbow|tendin|osteoarth|spine|back pain|epidural steroid|lumbar|cruciate|hip\b|sciatic|arthroplasty|ligament|fasciitis|epicondyl|spinal|ankle|radiculopathy|\bACL|\bTKA\b",
            title + " " + ab[:250],
            re.I,
        ):
            return "focus"
    if "Randomized Controlled Trial" not in v["kinds"]:
        if not re.search(
            r"\b(?:patients?|participants?|males?|females?|subjects?|adults?|people|men|women|volunteers?|persons?|children|infants?|individuals?|athletes?|eyes|adolescents?|students?|workers?|knees|residents?|families|human|surgeons?|elderly|girls|boys|patients|outpatients?)\b",
            ab,
            re.I,
        ):
            return "human_uncertain"
        if not re.search(r"random(?:i[sz](?:ed|ation)|ly)", title + " " + ab, re.I) or re.search(
            r"will be randomly|will be evaluated|will be compared|we plan to|will be performed|will receive|will be analyzed|will be analysed",
            ab,
            re.I,
        ):
            return "nonreport"
    return "eligible"
