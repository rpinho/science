"""Conservative exclusions following title and abstract review."""

import re

# Records where the reported contrast is peripheral or is not a trial intervention.
REVIEWED = set(
    """
PMC10919207 PMC6306997 PMC10413090 PMC10655321 PMC7713316 PMC6428329
PMC12700655 PMC13014530 PMC12398107 PMC11570767 PMC10583963 PMC11069469
PMC12290201 PMC12104981 PMC12103118 PMC10351105 PMC7478715 PMC7016109
PMC10984580 PMC13748938 PMC13599344 PMC13276252 PMC13035032 PMC8529461
PMC8264331 PMC10177265 PMC9024140 PMC9953420 PMC5968464 PMC9450250
PMC11001138 PMC7770437 PMC13405065 PMC7670010 PMC6257196 PMC12033458
PMC8021558 PMC11740771 PMC12890545 PMC7126164 PMC11449881 PMC13456473
PMC6257196 PMC11453010 PMC10262387 PMC6797216 PMC9405886 PMC8517815
PMC8513194 PMC8818796 PMC9112319 PMC12219134 PMC13320570 PMC12244921
PMC10464960 PMC9326532 PMC13547050 PMC6856034 PMC10413090 PMC13038195
PMC10290891 PMC12551136 PMC13306301 PMC13308628 PMC12495669 PMC7595475
PMC12686862 PMC11641061 PMC12700914 PMC12150551 PMC9805097 PMC11980642
PMC13573271 PMC12468758 PMC12315614 PMC13313864
""".split()
)
# Additional exclusions after checking elective procedures, ancillary analyses and nonclinical studies.
REVIEWED.update(
    """
PMC10038178 PMC10103409 PMC10112360 PMC10199113 PMC10320042 PMC10325040 PMC10436719 PMC10438450
PMC10661644 PMC10669262 PMC10901023 PMC11001159 PMC11001987 PMC11008486 PMC11044788 PMC11064899
PMC11084010 PMC11129131 PMC11142559 PMC11239980 PMC11243164 PMC11301379 PMC11368128 PMC11406428
PMC11465541 PMC11467505 PMC11514193 PMC11576085 PMC11635261 PMC11702073 PMC11788807 PMC11811835
PMC11818029 PMC11834893 PMC11837821 PMC11965984 PMC12187151 PMC12211795 PMC12325212 PMC12482489
PMC12486357 PMC12502985 PMC12540327 PMC12563966 PMC12629329 PMC12642247 PMC12662867 PMC12666233
PMC12678109 PMC12681164 PMC12688560 PMC12692048 PMC12693371 PMC12823792 PMC12850768 PMC12869346
PMC12888284 PMC12888716 PMC12975348 PMC13013722 PMC13097349 PMC13131072 PMC13137085 PMC13140613
PMC13169685 PMC13227735 PMC13318959 PMC13328129 PMC13350143 PMC13358853 PMC13379963 PMC13399265
PMC13418942 PMC13459460 PMC13524796 PMC13526082 PMC13557381 PMC13579098 PMC13579888 PMC13613697
PMC13635236 PMC13706700 PMC13721442 PMC13724820 PMC13743105 PMC13773934 PMC13788953 PMC13796059
PMC5977021 PMC6006538 PMC6009814 PMC6011323 PMC6037362 PMC6078032 PMC6142393 PMC6190409
PMC6196461 PMC6283509 PMC6310589 PMC6319250 PMC6392290 PMC6440026 PMC6456150 PMC6521431
PMC6542000 PMC6571650 PMC6642802 PMC6662466 PMC6770460 PMC6850316 PMC6913376 PMC6913514
PMC6947474 PMC6964847 PMC7041255 PMC7186666 PMC7320587 PMC7415386 PMC7458072 PMC7507440
PMC7523379 PMC7561201 PMC7684457 PMC7685924 PMC7711371 PMC7712278 PMC7713828 PMC7713869
PMC7790535 PMC7899844 PMC8050996 PMC8081131 PMC8219794 PMC8281412 PMC8381681 PMC8486132
PMC8572840 PMC8590868 PMC8591908 PMC8653643 PMC8666135 PMC8797957 PMC8948751 PMC9040346
PMC9059212 PMC9083368 PMC9141236 PMC9205077 PMC9241187 PMC9241309 PMC9276131 PMC9292718
PMC9332558 PMC9375117 PMC9377073 PMC9418419 PMC9448459 PMC9487341 PMC9518885 PMC9553669
PMC9615168 PMC9628057 PMC9826500 PMC9854322
""".split()
)
REVIEWED.update(
    """
PMC10209198 PMC10258400 PMC10304403 PMC10615902 PMC10675882 PMC11292991 PMC11300071 PMC11515285
PMC12008125 PMC12270115 PMC12359098 PMC12522292 PMC13394757 PMC6209896 PMC7057547 PMC7239853
PMC7243359 PMC7305458 PMC7587612 PMC7616760 PMC7693966 PMC7904800 PMC9060332 PMC9359570
PMC9879157
""".split()
)
REVIEWED.update(
    """
PMC12366666 PMC13398447 PMC8983200
""".split()
)
LAB = re.compile(r"""(?ix)\b(?:
tigerfish|livestock|macaques?|feed\s+conversion|quails?|broilers?|aquaculture|weanling|piglet\w*|
rumen|livestock|zebrafish|rodents?|laying\s+hens|veal|chicks?|goat\s+kids|postweaning|
tilapia|maize|egg\s+production|fertile\s+eggs|broiler\s+chickens|chicken\s+meat|
sperm|feed\s+additive|dietary\s+supplementation\s+of|animal\s+model|rat\s+model|
fertilized\s+eggs|coccidiosis|growth\s+performance|in[\s‐–-]vitro|in[\s‐–-]silico|
agar\s+diffusion|disk\s+diffusion\s+assay|artificial\s+saliva|extracted\s+\w+\s+teeth|
endodontic\w*|dentinal|dentistry|salivary\s+streptococc\w*|endodontically|
root\s+canals?|orthodontic|intracanal|microhardness|dental\s+caries|toothpastes?|
premolars?|dentin|glass\s+ionomer|human\s+molars|teeth\s+were|teeth\s+randomly|
resin\s+composite|smear\s+layer|nanosilver\s+fluoride|bioceramic|zirconia|pulpotom\w*|
carious|salivary\s+bacteria|cariogenic|bacterial\s+isolates\s+were\s+randomly|
training\s+(?:data|sample|group|cohort)|validation\s+group|training\s+and\s+(?:test|validation)|
trial\s+emulation|mendelian\s+randomi[zs]ation|randomi[zs]ed\s+response\s+technique|
randomi[zs]ed\s+controlled\s+trials\s+were|will\s+be\s+randomi[zs]ed|
trial\s+simulation|case.control\s+study|nested\s+case.control|random\s+sample\s+of
)\b""")
PERIPHERAL = re.compile(r"""(?ix)\b(?:
association\s+(?:between|of|with)|post.herpetic|postherpetic|mediation\s+(?:effects|analys\w+)|
pooled\s+(?:cohorts|data)|prognostic\s+(?:role|marker|model|value|association\w*)|
predicts?|predictor\s+of|evaluation\s+of\s+the\s+acceptability|trial\s+emulation|cohort\s+analysis|
risk\s+stratification\s+model|seroprevalence|diagnostic\s+performance|determinants\s+of|
etiology\s+of|cross.sectional|epidemiology|survey\s+of|characteri[sz]ation\s+of|
simulation.based|simulation\s+(?:study|training)|medical\s+students|health\s+economic|
postoperative\s+sore\s+throat|postoperative\s+nausea|airway\s+management\s+in\s+elective|
salivary|fluoride|plaque\s+inhibitory|shear\s+bond|caries|sodium\s+hypochlorite|
endotracheal\s+tube\s+cuff\s+pressure|denture|chewing\s+gum|disinfecting\s+solutions?|
hepato(?:cellular|blastoma)\s+carcinoma|cancer\s+immunotherapy|genome.wide|
target\s+trial|animal\s+experiment|smoking\s+behavior|virtual\s+reality\s+simulation
)\b""")
ALLOCATION = re.compile(
    r"(?i)\b(?:randomly (?:assign|allocat|divid|distribut|given|administered|receiv)|randomi[sz]ed (?:to|in|into|between|using|either|1|[a-z-]+ trial|double.blind|placebo.controlled|controlled|clinical trial|parallel.group|open.label|crossover)|randomi[sz]ation (?:was|to|in|of|ratio)|(?:in|this|our) (?:the |a |an )?(?:multicenter |multicentre |prospective |open.label |controlled |double.blind |parallel.group )*randomi[sz]ed|random (?:allocation|assignment|number table))"
)


def exclude(p, title, ab, index):
    if p in {"PMC9465853", "PMC13284511", "PMC7069004", "PMC12959675", "PMC7296457", "PMC13224548"}:
        return "review_exclusion"
    if re.search(
        r"(?i)\b(?:manikin|mannequin|simulated|simulator|simulation training|laryngoscope|videolaryngoscop\w*|oropharyngeal leak|laryngeal mask|i.gel|supraglottic airway|tracheal intubation through|intubation device|airway devices|fiberoptic intubation|awake intubation|difficult intubation|bronchoscope|statistical analysis plan|study rationale|design and rationale|pilot and feasibility protocol|protocol paper|anesthesia induction|insertion conditions|operative field|nasotracheal intubation|emergence agitation|orotracheal intubation|test lung|resuscitation training|endotracheal tube placement|prediction of|experimental study in|endotracheal tube size)\b",
        title,
    ):
        return "scope_or_design"
    if p in REVIEWED:
        return "review_exclusion"
    if PERIPHERAL.search(title) or LAB.search(title + " " + ab):
        return "scope_or_design"
    if index in (21, 22, 23) and not ALLOCATION.search(ab):
        return "no_direct_allocation"
    if (
        index >= 24
        and re.search(r"(?i)critical(ly)? (?:ill|care)|intensive care", ab)
        and not re.search(
            r"(?i)ventilat|respiratory|pneumoni|septic|sepsis|weaning|hypoxem|hypoxae|asthm|copd|antimicrobial|antibiotic|infection|extubation|acute lung injury|ards\b",
            title + " " + ab[:550],
        )
    ):
        return "topic"
    return None
