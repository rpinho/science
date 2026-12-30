"""Manual dispositions from review of raw article, footnotes and registry records.
Unknown records must be reviewed before a new harvest is presented as adjudicated.
"""

DISPOSITIONS = {
    "PMC12730254": "The text specifies Wilcoxon p = 0.03639 for genotype multiplicity among those acquiring new genotypes (17/11 versus 8/8). Table 13 cannot be interpreted as a simple binary incidence test.",
    "PMC13111620": "Single grade of a multilevel scale. The headline total combines two grades and has a different comparison.",
    "PMC12435606": "The two screen rows concern first weaning failure and tracheotomy. Separate examination of Table 7 identifies two abstract outcomes and weaning success. See reproduced comparisons.",
    "PMC11827159": "Use the defined combined responder rate only. The individual grades are components of the same scale.",
    "PMC9671241": "Baseline sex distribution.",
    "PMC11579354": "Baseline obesity distribution.",
    "PMC11078321": "The following line gives complete healing among those with open abscesses. The alignment of the subgroup test is ambiguous.",
    "PMC10082319": "Phase-specific missing urine cultures. The full randomized denominators do not describe the subset with observed cultures.",
    "PMC8287620": "Cluster trial with an adjusted comparison.",
    "PMC8025764": "Rural residency covariate. Rounded model estimate without an independently verifiable randomized effect.",
    "PMC7708638": "Model covariate. Multiple models with different adjustments, no reproducible test from arm totals.",
    "PMC7083321": "Multilevel baseline measure in a cluster trial.",
    "PMC6039393": "Noninferiority test uses a prespecified margin.",
    "PMC6358196": "Noninferiority test uses a prespecified margin.",
    "PMC12460919": "Prognostic Cox regression covariate. No independently reconstructable arm test.",
    "PMC12359153": "Cluster-adjusted analyses, clinical subgroups or baseline characteristics. Marginal counts cannot adjudicate those tests.",
    "PMC6926802": "Underlying disease at baseline.",
    "PMC12538039": "Adjusted workload predictor of HCV screening. No primary contrast or independently reconstructable regression.",
    "PMC11879799": "Sex distribution, not an infection endpoint.",
    "PMC11040948": "Socio-demographic or baseline variables, including multilevel categories.",
    "PMC9806404": "The severity rows have one shared p value. Mild events alone do not represent this comparison.",
    "PMC10035220": "Clinical characteristics table. Exposure to steroids rather than an efficacy endpoint.",
    "PMC9891789": "Length of stay has overlapping duration categories and inconsistent totals. Ambiguous global versus final-category test.",
    "PMC7406927": "Peptic ulcer model covariate. No randomized contrast established.",
    "PMC6889532": "Education association in community-randomized analysis. No trial-arm claim.",
    "PMC7222430": "One decimal reporting near a boundary can produce this mismatch.",
    "PMC7618906": "Interaction model covariate. No arm comparison from the displayed estimates.",
    "PMC5836456": "Baseline ethnicity.",
    "PMC5952437": "Baseline or demographic category.",
    "PMC6238264": "The article reports the crude logistic test separately. Table 2 uses the donor and immunosuppression adjusted model.",
    "PMC7238523": "Three active device arms in the full table.",
}
REGISTRY = {
    "PMC6324503": "The two groups had similar reductions in smoke exposure. No improvement in 12-month abstinence was claimed.",
    "PMC12828426": "Within-group 400-metre walk improvements. The abstract reports a null between-group result.",
    "PMC13211981": "Body composition and within-group changes. Between-arm results reported as null.",
    "PMC13712770": "Drug bioavailability comparisons differ from the registered severe adverse-event endpoint.",
    "PMC9437787": "Carbon monoxide changed over time in pooled arms. This does not compare verified abstinence by arm.",
    "PMC9872796": "Respiratory pressure and other secondary measures improved. The abstract explicitly reports null weaning success.",
    "PMC13532557": "Two-year linkage and adherence follow-up. The registered primary analysis addresses mortality in the first year.",
    "PMC13034210": "Household food insecurity and mental health measures. The abstract names another registration. The linked record tests viral suppression.",
    "PMC12614433": "Psychosocial effects among index participants and associations within the intervention arm. No significant randomized testing or condom-use contrast claimed.",
    "PMC5877500": "Inflammatory response in a challenge experiment. The COPD exacerbation comparison is distinct.",
    "PMC12542473": "Implementation process and completion of order-set changes. The registered endpoint measures prophylaxis among surgical cases.",
    "PMC12408919": "The positive effect was at week four. The abstract reports that it did not persist to the registered week twelve.",
    "PMC6330967": "Pulmonary function and patient-reported outcomes improved. Nighttime oxygenation is explicitly described as null.",
}


def adjudicate(reports):
    import collections

    from audit_ctgov import readrows
    from harvest_and_scan import OUT, writejson

    levels = {r["citation"]["pmcid"]: r["level"] for r in reports}
    hits = collections.Counter(x["pmcid"] for x in readrows("scanner_hits.jsonl"))
    assert not set(hits) - set(levels) - set(DISPOSITIONS), set(hits) - set(levels) - set(DISPOSITIONS)
    assert set(levels) <= set(hits)
    screen = [
        dict(
            pmcid=p,
            hit_count=hits[p],
            level=levels.get(p),
            review=DISPOSITIONS.get(p, "See verified_findings.json for the retained comparison."),
        )
        for p in hits
    ]
    links = readrows("ctgov_hits.jsonl")
    assert not {r["pmcid"] for r in links} - set(REGISTRY), {r["pmcid"] for r in links} - set(REGISTRY)
    registry = [dict(pmcid=r["pmcid"], nct=r["nct"], decision=REGISTRY[r["pmcid"]]) for r in links]
    writejson(OUT / "adjudications.json", dict(scanner=screen, registry=registry))
    return dict(reviewed_registry_candidates=len(registry), verified_registry_discrepancies=0)
