"""Title/abstract disambiguation for intervention terms."""
from common import *
def scope(e,r):
    title=r['title']
    text=title+' '+txt(e.find('.//abstract'))
    text=re.sub(r'[-‐‑–]',' ',text.lower())
    if re.search(r'\b(?:scaffold|guided bone regeneration|dental implant|collagen (?:membrane|matrix|sponge|dressing)|magnesium (?:alloy|screw)|wound dressing|zinc oxide cement|zinc oxide eugenol|creatine kinase|type 1 collagen marker|magnesium sulphate|magnesium sulfate|intravenous magnesium|intrathecal magnesium)\b',text) and not re.search(r'\b(?:supplement\w*|dietary|oral magnesium|oral collagen|aerobic exercise|resistance training|probiotics?)\b',text): return False
    if r['topic']=='Longevity':
        return bool(re.search(r'\b(resveratrol|nicotinamide (?:mononucleotide|riboside)|nmn|nad\+|quercetin|fisetin|senolytic\w*|rapamycin)\b',text) or ('metformin' in text and re.search('healthspan|aging|ageing|frailty',text)))
    if r['topic']=='Diet':
        return bool(re.search(r'ketogenic|carbohydrate restrict|low carb|mediterranean (?:style |type )?(?:diet|eating|pattern)|intermittent fast|time restricted (?:eat|feed|diet)|plant based|vegan|high protein|protein enriched|alternate day fast',text))
    if r['topic']=='Exercise':
        return bool(re.search(r'resistance (?:band|exercise|training)|strength training|hiit|interval training|aerobic (?:exercise|training)|endurance (?:exercise|training)|weight training|resistance type exercise',text))
    return bool(re.search(r'\b(?:vitamin d\d?|cholecalciferol|calcifediol|omega 3|fish oil|dha|epa|eicosapentaenoic|docosahexaenoic|creatine(?! kinase)|melatonin|collagen|magnesium|probiotic\w*|synbiotic\w*|curcumin|turmeric|berberine|ashwagandha|withania somnifera|zinc|coenzyme q10|coq10|ubiquinol)\b',text))
