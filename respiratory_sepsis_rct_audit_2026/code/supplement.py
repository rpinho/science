"""Supplemental search terms for named agents, infections and respiratory support."""

import re

TERMS = [
    '"HIV-1" OR "PrEP" OR "pre-exposure prophylaxis" OR "HIV prevention" OR "sexually transmitted" OR "human immunodeficiency" OR "human papillomavirus" OR "people living with" OR dolutegravir OR "ART adherence" OR tenofovir OR efavirenz OR "viral suppression" OR cabotegravir OR "viral load" OR "hepatitis B" OR "hepatitis C" OR "HBsAg" OR "HBeAg" OR "viral hepatitis" OR "direct acting antiviral" OR "virologic response" OR "viral clearance" OR entecavir OR sofosbuvir OR "chronic HCV" OR HPV',
    '"TB" OR "antitubercular" OR "antituberculosis" OR "tuberculous" OR rifampicin OR isoniazid OR bedaquiline OR malaria* OR plasmodium OR parasitaemia OR parasitemia OR artemisinin OR artemether OR ivermectin OR filariasis OR onchocerciasis OR "schistosoma" OR deworming OR "mass drug administration" OR "intestinal parasites" OR trypanosomiasis OR chagas OR scabies OR trichuriasis OR chikungunya OR dengue OR "japanese encephalitis" OR mycobacterial OR leprosy OR trachoma OR leishmania* OR "trichomonas"',
    '"Helicobacter pylori" OR "H pylori" OR "eradication therapy" OR "H. pylori" OR "Clostridium difficile" OR "Clostridioides difficile" OR "candida" OR "dermatophytosis" OR tinea OR onychomycosis OR "bacterial vaginosis" OR vaginitis OR "streptococcal" OR cellulitis OR UTI OR "urinary tract" OR pyelonephritis OR "infectious disease" OR "Chlamydia" OR "syphilis" OR aspergillosis OR pneumocystis OR giardia OR rotavirus OR "rhinovirus" OR "upper respiratory tract" OR "common cold" OR "respiratory tract infection" OR "acute bronchitis" OR "respiratory syncytial" OR otitis OR "herpes simplex" OR "herpes zoster" OR "genital warts" OR "impetigo" OR "gastroenteritis" OR "antimicrobial resistance"',
    '"ventilator" OR "ventilatory support" OR "extubation" OR "tracheostomy" OR "intubated" OR "PEEP" OR "noninvasive ventilation" OR "non-invasive ventilation" OR "high-flow nasal" OR "respiratory support" OR "oxygenation" OR "prone positioning" OR "lung protective" OR "acute lung injury" OR "respiratory distress" OR "hypoxemic" OR "critical care" OR "intensive care" OR "COPD" OR "chronic obstructive" OR "asthmatic" OR "emphysema" OR "bronchospasm" OR "asthma" OR "bronchodilator" OR "sepsis" OR "septic shock" OR "septicemia" OR "pneumonia"',
    'azithromycin OR ciprofloxacin OR "empirical therapy" OR meropenem OR metronidazole OR piperacillin OR teicoplanin OR '
    + 'vancomycin OR doxycycline OR cephalosporin OR amoxicillin OR ceftriaxone OR clarithromycin OR levofloxacin OR "antibiotic use" OR "wound infection" OR "infection prevention" OR "surgical site" OR "catheter-associated" OR "infection control" OR "hand hygiene" OR "surgical prophylaxis" OR bacteriuria OR bacteremia OR "bloodstream" OR "colonization" OR "MRSA" OR "decolonization" OR "bacterial keratitis" OR "endocarditis" OR "meningitis" OR "peritonitis" OR fluconazole OR "infected wounds" OR "infection rates" OR "infectious complications" OR "antibiotic prophylaxis"',
]
ALLOCATION = 'TITLE_ABS:("randomly assigned" OR "randomly allocated" OR "randomly divided" OR "we randomized" OR "we randomised" OR "were randomised" OR "were randomized" OR "randomized trial" OR "randomized controlled" OR "randomised controlled" OR "randomised trial" OR "randomized clinical trial" OR "randomised clinical trial" OR "randomized double-blind" OR "randomised double-blind" OR "randomized open-label" OR "randomised open-label" OR "randomized placebo-controlled" OR "randomised placebo-controlled" OR "randomly selected to receive")'


def extend(query, base):
    return [
        query(
            t, "(" + base + " OR TITLE:(randomized OR randomised) OR " + ALLOCATION + ")", "TITLE_ABS"
        ).replace("NOT (COVID*", "NOT TITLE_ABS:(COVID*")
        for t in TERMS
    ]


def relevant(i, title, ab):
    if i < 32 or i >= 37:
        return False
    patterns = [
        r"\bhiv|antiretroviral|viral suppression|virologic response|hepatitis [bc]|\b(?:hpv|hbv|hcv|prep|hbsag)\b|sexually transmitted|human immunodeficiency|papillomavirus",
        r"\bTB\b|tubercul|malaria|plasmodi|parasitemia|parasitaemia|filariasis|onchocerciasis|schistosom|deworming|intestinal parasit|trypanosom|chagas|scabies|trichuriasis|chikungunya|dengue|encephalitis|mycobacter|leprosy|trachoma|leishmani|trichomon",
        r"pylori|clostridi|candida|dermatophyt|tinea|onychomycosis|bacterial vaginosis|vaginitis|streptococc|cellulitis|\bUTI\b|pyelonephritis|infectio|chlamydia|syphilis|aspergillos|pneumocystis|giardia|rotavirus|rhinovirus|common cold|acute bronchitis|respiratory syncytial|otitis|herpes|genital wart|impetigo|gastroenteritis|antimicrobial resistance",
        r"ventilat|respiratory support|respiratory distress|high.flow nasal|prone position|lung protect|acute lung injury|hypox[ae]+mic|copd|obstructive pulmonary|asthm|sepsis|septic shock|septicemia|pneumoni",
        r"antibiotic|infections?\b|infectious|antimicrobial|bacteriuria|bacteremia|bloodstream|mrsa|decoloni[zs]ation|bacterial keratitis|endocarditis|meningitis|peritonitis|infected wound|hand hygiene",
    ]
    return bool(re.search(patterns[i - 32], title + " " + ab[:500], re.I))


def additional_searches(query, base):
    disease_groups = [
        'infect* OR antibiotics OR antibiotic OR sepsis OR septic OR pneumonia OR "respiratory failure" OR malaria OR influenza OR HIV OR tuberculosis OR asthma OR COPD OR "obstructive pulmonary disease" OR ARDS',
        'asthma* OR COPD OR "chronic obstructive pulmonary" OR pneumonia OR sepsis OR septic OR tuberculosis OR malaria OR ARDS OR "respiratory distress syndrome" OR "mechanical ventilation" OR "mechanically ventilated" OR "respiratory failure" OR HIV* OR "hepatitis B" OR "hepatitis C" OR "H. pylori" OR "Helicobacter pylori" OR "infection" OR "infections" OR antibiotic* OR antiretroviral*',
        'parasit* OR helminth* OR leishmani* OR HSV OR CMV OR papillomavirus OR herpes OR RSV OR bronchitis OR "acute otitis" OR bronchiolitis OR "epstein barr" OR "sexually transmitted" OR "viral load" OR "bacterial vaginosis" OR meningitis OR "acute diarrhea" OR "acute diarrhoea" OR "respiratory tract" OR sinusitis OR bacteri* OR "bloodstream infection" OR "hand hygiene" OR "hospital acquired" OR "urinary tract" OR chlamydia OR scabies OR "viral infection" OR "human immunodeficiency" OR "antiviral" OR "antimicrobial" OR "antifungal" OR "fungal infection" OR "surgical site infection"',
    ]
    return [
        query(
            t,
            ALLOCATION
            if i == 0
            else "TITLE_ABS:(randomly OR randomized OR randomised OR randomization OR randomisation OR RCT)",
            "TITLE_ABS" if i == 0 else "TITLE",
        ).replace("NOT (COVID*", "NOT TITLE_ABS:(COVID*")
        for i, t in enumerate(disease_groups)
    ]
