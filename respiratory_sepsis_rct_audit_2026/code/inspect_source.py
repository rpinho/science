"""Read JATS evidence for adjudication by PMC identifier."""

import re
import sys

from harvest_and_scan import ET, RAW, abstract, titleof, txt


def show(p, pattern):
    a = ET.parse(RAW / (p + ".xml")).getroot()
    print(p, titleof(a), abstract(a))
    for para in a.findall("./body//p"):
        t = txt(para)
        if re.search(pattern, t, re.I):
            print(t[:1800])
    for i, w in enumerate(a.iter("table-wrap")):
        print(i, txt(w.find("label")), txt(w.find("caption"))[:150])
        if re.search(pattern, txt(w), re.I):
            for r in w.iter("tr"):
                print(" | ".join(map(txt, r)))
            print(txt(w.find("table-wrap-foot")))
    print(
        "correspondence",
        [(e.tag, txt(e)) for tag in ["corresp", "email"] for e in a.findall("./front//" + tag)],
    )


if __name__ == "__main__":
    show(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else r"chi.square|primary outcome")
