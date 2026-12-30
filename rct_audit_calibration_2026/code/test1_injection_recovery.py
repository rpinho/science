#!/usr/bin/env python3
"""Test 1: Ground-Truth Synthetic XML Mutation Injection-Recovery Diagnostic (N = 100).

Pulls 100 v1-unflagged PMC JATS XMLs from the retained archive on disk, injects 50
known mutations across 5 classes (10 each) into 50 XMLs while keeping 50 untouched
controls, and runs both v1 (calibration implementation) and v2 (development patch)
blind on all 100 XMLs. Reports BOTH any-new-flag and strict matching-detector
recovery metrics.
"""

import copy
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

CODE_DIR = Path(__file__).resolve().parent
ROOT = CODE_DIR.parent
RESULTS = ROOT / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(CODE_DIR))
import scanner

SEED = 20261230
CORPUS_DIRS = [
    ("respiratory_sepsis", Path("../respiratory_sepsis_rct_audit_2026/raw_sources")),
    ("pediatrics_fertility", Path("../pediatrics_fertility_rct_audit_2026/raw_sources")),
]


def load_clean_pool():
    """Load and shuffle all XML paths from our two retained source archives."""
    pool = []
    seen = set()
    for corpus_name, d in CORPUS_DIRS:
        for p in sorted(d.glob("PMC*.xml")):
            pmc = p.stem
            if pmc not in seen:
                seen.add(pmc)
                pool.append((corpus_name, pmc, p))
    rng = random.Random(SEED)
    rng.shuffle(pool)
    return pool


def find_2x2_target(root):
    """Find a real 2-arm count table row suitable for a 2x2 p-value flip or impossible pct mutation."""
    for ti, w in enumerate(root.findall(".//table-wrap")):
        t = w.find(".//table")
        if t is None:
            continue
        cap = scanner.txt(w.find("caption"))
        note = scanner.txt(w.find("table-wrap-foot"))
        h = scanner.header(t)
        context = scanner.norm(" ".join([cap, *h, note]))
        pct = "%" in context
        ns = {i: scanner.size(s) for i, s in enumerate(h) if scanner.size(s) and scanner.size(s) > 1}
        totals = [i for i in ns if re.search(r"\b(overall|all|total|combined)\b", h[i], re.I)]
        arms = [i for i in ns if i not in totals]
        ps = [i for i, s in enumerate(h) if re.search(r"(?i)(?:^|\W)p(?:[a-e]?\b|value)", scanner.norm(s))]
        if len(arms) != 2 or not ps:
            continue
        i, j = arms
        pi = ps[0]
        if pi in arms:
            continue
        n, m = ns[i], ns[j]
        trs = t.findall(".//tbody/tr") or t.findall(".//tr")[1:]
        for tr in trs:
            cells = [c for c in tr if c.tag in ("td", "th")]
            if len(cells) != len(h) or any(c.get("colspan", "1") != "1" or c.get("rowspan", "1") != "1" for c in cells):
                continue
            ci_txt, cj_txt, cp_txt = scanner.txt(cells[i]), scanner.txt(cells[j]), scanner.txt(cells[pi])
            a, b = scanner.countval(ci_txt), scanner.countval(cj_txt)
            pv = scanner.pvalue(cp_txt)
            if not (a and b and pv and (pct or "%" in ci_txt + cj_txt)):
                continue
            if a[0] > n or b[0] > m or a[0] + b[0] in (0, n + m):
                continue
            if max(abs(a[0] * 100.0 / n - a[1]), abs(b[0] * 100.0 / m - b[1])) > 1.5:
                continue
            ex = scanner.exact_2x2(a[0], n, b[0], m)
            if min(ex["fisher"], ex["pearson"]) > 0.25 or max(ex["fisher"], ex["pearson"], ex["yates"]) < 0.005:
                return dict(table_idx=ti, tr=tr, cells=cells, arms=(i, j), n=(n, m), counts=(a, b), p_idx=pi, exact=ex)
    return None


def find_ci_target(root):
    """Find a real paragraph containing HR/OR/RR + 95% CI where we can shift the estimate outside the CI."""
    for p in root.findall(".//abstract//p") + root.findall(".//body//p"):
        if p.find(".//table") is not None:
            continue
        # Require plain text paragraph (no nested tags splitting the match) so mutation is clean & exact
        if len(list(p)) > 0 or not p.text:
            continue
        line = scanner.norm(p.text)
        for m in scanner.CI_TEXT_RE.finditer(line):
            if "95" not in m[0] or "ci" not in m[0].lower():
                continue
            try:
                est, lo, hi = map(float, m.groups()[1:])
            except ValueError:
                continue
            if 0 < lo < hi and lo <= est <= hi:
                return dict(elem=p, match=m, est=est, lo=lo, hi=hi)
    return None


def find_dup_col_target(root):
    """Find a real table with >= 4 body rows and >= 2 distinct numeric data columns (each >= 3 distinct values)."""
    for ti, w in enumerate(root.findall(".//table-wrap")):
        t = w.find(".//table")
        if t is None:
            continue
        h = scanner.header(t)
        if len(h) < 3:
            continue
        trs = t.findall(".//tbody/tr")
        if len(trs) < 4:
            continue
        # Require uniform rows without colspan/rowspan for clean column duplication
        if any(
            len([c for c in tr if c.tag in ("td", "th")]) != len(h)
            or any(c.get("colspan", "1") != "1" or c.get("rowspan", "1") != "1" for c in tr)
            for tr in trs
        ):
            continue
        numeric_cols = []
        for c_idx in range(1, len(h)):
            vals = [scanner.norm(scanner.txt([c for c in tr if c.tag in ("td", "th")][c_idx])) for tr in trs]
            num_vals = [v for v in vals if re.search(r"\d[.±(]|\d\s+[(±]", v)]
            if len(num_vals) >= 3 and len(set(num_vals)) >= 3:
                numeric_cols.append((c_idx, vals))
        if len(numeric_cols) >= 2 and numeric_cols[0][1] != numeric_cols[1][1]:
            return dict(table_idx=ti, trs=trs, col_src=numeric_cols[0][0], col_dst=numeric_cols[1][0], headers=h)
    return None


def find_ttest_2arm_target(root):
    """Find a real 2-arm mean ± SD table row with explicit SD context and p-value column."""
    for ti, w in enumerate(root.findall(".//table-wrap")):
        t = w.find(".//table")
        if t is None:
            continue
        cap = scanner.txt(w.find("caption"))
        note = scanner.txt(w.find("table-wrap-foot"))
        h = scanner.header(t)
        context = scanner.norm(" ".join([cap, *h, note]))
        sd = bool(re.search(r"\bSDs?\b|standard deviations?", context, re.I)) and not re.search(
            r"\bSEMs?\b|\bSE\b|standard error", context, re.I
        )
        if not sd:
            continue
        ns = {i: scanner.size(s) for i, s in enumerate(h) if scanner.size(s) and scanner.size(s) > 1}
        totals = [i for i in ns if re.search(r"\b(overall|all|total|combined)\b", h[i], re.I)]
        arms = [i for i in ns if i not in totals]
        ps = [i for i, s in enumerate(h) if re.search(r"(?i)(?:^|\W)p(?:[a-e]?\b|value)", scanner.norm(s))]
        if len(arms) != 2 or not ps or ps[0] in arms:
            continue
        i, j = arms
        pi = ps[0]
        n, m = ns[i], ns[j]
        trs = t.findall(".//tbody/tr") or t.findall(".//tr")[1:]
        for tr in trs:
            cells = [c for c in tr if c.tag in ("td", "th")]
            if len(cells) != len(h) or any(c.get("colspan", "1") != "1" or c.get("rowspan", "1") != "1" for c in cells):
                continue
            ci_txt, cj_txt, cp_txt = scanner.txt(cells[i]), scanner.txt(cells[j]), scanner.txt(cells[pi])
            if "%" in ci_txt + cj_txt + scanner.txt(cells[0]):
                continue
            u, v = scanner.meanval(ci_txt), scanner.meanval(cj_txt)
            pv = scanner.pvalue(cp_txt)
            if not (u and v and pv and u[1] > 0 and v[1] > 0):
                continue
            if scanner.countval(ci_txt) and scanner.countval(cj_txt) and "%" in context:
                continue
            ms = scanner.means_2arm(u[0], u[1], n, v[0], v[1], m)
            if min(ms["student"], ms["welch"]) > 0.25 or max(ms["student"], ms["welch"]) < 0.005:
                return dict(table_idx=ti, tr=tr, cells=cells, arms=(i, j), n=(n, m), means=(u, v), p_idx=pi, stats=ms)
    return None


def find_anova_3arm_target(root):
    """Find a genuine >=3-arm independent-group mean ± SD table row with p-value column.
    Strictly excludes pre/post repeated-measures tables, nested parent totals, and count(%) cells.
    """
    for ti, w in enumerate(root.findall(".//table-wrap")):
        t = w.find(".//table")
        if t is None:
            continue
        cap = scanner.txt(w.find("caption"))
        note = scanner.txt(w.find("table-wrap-foot"))
        h = scanner.header(t)
        context = scanner.norm(" ".join([cap, *h, note]))
        # Exclude repeated measures / timepoint / crossover / non-parametric tables
        if re.search(r"\b(?:before|after|pre|post|pre-?treatment|post-?treatment|baseline|week\s*\d|month\s*\d|day\s*\d|time\s*point|repeated|early|late)\b", " ".join(h).lower()):
            continue
        if re.search(r"\b(?:kruskal|friedman)\b", context.lower()):
            continue
        ns = {
            i: scanner.size(s)
            for i, s in enumerate(h)
            if scanner.size(s) and scanner.size(s) > 1 and len(re.findall(r"(?i)\bn\s*[:=]\s*[\d,]+", s)) == 1
        }
        totals = [i for i in ns if re.search(r"\b(overall|all|total|combined|entire)\b", h[i], re.I)]
        arms = [i for i in ns if i not in totals]
        # Reject duplicated parent totals across columns (e.g., same header text prefix or >4 arms)
        if not (3 <= len(arms) <= 4):
            continue
        # Require distinct arm labels (excluding n=...)
        arm_labels = [re.sub(r"\(?\s*n\s*[:=]\s*[\d,]+\s*\)?", "", h[ai], flags=re.I).strip().lower() for ai in arms]
        if len(set(arm_labels)) != len(arms):
            continue
        ps = [i for i, s in enumerate(h) if re.search(r"(?i)(?:^|\W)p(?:[a-e]?\b|value)", scanner.norm(s))]
        if not ps or ps[0] in arms:
            continue
        pi = ps[0]
        trs = t.findall(".//tbody/tr") or t.findall(".//tr")[1:]
        for tr in trs:
            cells = [c for c in tr if c.tag in ("td", "th")]
            if len(cells) != len(h) or any(c.get("colspan", "1") != "1" or c.get("rowspan", "1") != "1" for c in cells):
                continue
            row_lbl = scanner.txt(cells[0]).lower()
            if re.search(r"\b(?:sex|gender|male|female|n\s*\(%\)|%|count|smoke|hypertension|diabetes)\b", row_lbl):
                continue
            cp_txt = scanner.txt(cells[pi])
            pv = scanner.pvalue(cp_txt)
            if not pv:
                continue
            raw_arms = [scanner.txt(cells[ai]) for ai in arms]
            # Strictly require explicit +/- or ± in EVERY arm cell (never count(pct))
            if not all("±" in s or "+/-" in s for s in raw_arms):
                continue
            parsed = [scanner.meanval(s) for s in raw_arms]
            if not all(parsed) or not all(m[1] > 0 for m in parsed):
                continue
            groups = [(m[0], m[1], ns[ai]) for m, ai in zip(parsed, arms)]
            an = scanner.anova_from_summary(groups)
            if an and (an["anova_p"] > 0.25 or an["anova_p"] < 0.005):
                return dict(
                    table_idx=ti,
                    tr=tr,
                    cells=cells,
                    arms=arms,
                    arm_headers=[h[ai] for ai in arms],
                    row_label=scanner.txt(cells[0]),
                    groups=groups,
                    p_idx=pi,
                    anova=an,
                )
    return None


def set_cell_text(cell, new_text):
    for child in list(cell):
        cell.remove(child)
    cell.text = new_text


def apply_mutation(root, mut_class, subtype, target):
    """Apply a ground-truth mutation in place and return a human-readable mutation record."""
    if mut_class == "flipped_2x2_p":
        p_cell = target["cells"][target["p_idx"]]
        old_p = scanner.txt(p_cell)
        true_min = min(target["exact"]["fisher"], target["exact"]["pearson"])
        new_p = "0.012" if true_min > 0.25 else "0.684"
        set_cell_text(p_cell, new_p)
        return dict(
            mutation="flipped_2x2_p",
            old_p=old_p,
            new_p=new_p,
            counts=target["counts"],
            n=target["n"],
            true_fisher=round(target["exact"]["fisher"], 6),
        )
    elif mut_class == "ci_outside_estimate":
        p = target["elem"]
        old_match = target["match"].group(0)
        old_est_str = target["match"].group(2)
        new_est = round(target["hi"] + 0.35, 2)
        new_match = old_match.replace(old_est_str, f"{new_est:.2f}", 1)
        p.text = scanner.norm(p.text).replace(old_match, new_match, 1)
        return dict(
            mutation="ci_outside_estimate",
            old_snippet=old_match,
            new_snippet=new_match,
            new_est=new_est,
            ci=[target["lo"], target["hi"]],
        )
    elif mut_class == "duplicated_table_column":
        src, dst = target["col_src"], target["col_dst"]
        copied = 0
        for tr in target["trs"]:
            cells = [c for c in tr if c.tag in ("td", "th")]
            set_cell_text(cells[dst], scanner.txt(cells[src]))
            copied += 1
        return dict(
            mutation="duplicated_table_column",
            table_idx=target["table_idx"],
            src_col=src,
            dst_col=dst,
            headers=[target["headers"][src], target["headers"][dst]],
            rows_copied=copied,
        )
    elif mut_class == "impossible_pct_or_kn":
        i, _ = target["arms"]
        n, _ = target["n"]
        (k, pct), _ = target["counts"]
        cell = target["cells"][i]
        old_val = scanner.txt(cell)
        if subtype == "pct_gt_100":
            bad_k = n + 7
            bad_pct = round(100.0 * bad_k / n, 1)
            new_val = f"{bad_k} ({bad_pct:.1f}%)"
        else:
            # Non-integer k/n percentage mismatch while keeping pct <= 100
            bad_pct = round(pct + 7.34, 1) if pct + 7.34 <= 98.7 else round(max(1.3, pct - 7.34), 1)
            new_val = f"{k} ({bad_pct:.1f}%)"
        set_cell_text(cell, new_val)
        return dict(
            mutation="impossible_pct_or_kn",
            subtype=subtype,
            old_cell=old_val,
            new_cell=new_val,
            arm_n=n,
        )
    elif mut_class == "flipped_ttest_anova_p":
        p_cell = target["cells"][target["p_idx"]]
        old_p = scanner.txt(p_cell)
        if subtype == "ttest_2arm":
            true_min = min(target["stats"]["student"], target["stats"]["welch"])
            new_p = "0.008" if true_min > 0.25 else "0.712"
            set_cell_text(p_cell, new_p)
            return dict(
                mutation="flipped_ttest_anova_p",
                subtype="ttest_2arm",
                old_p=old_p,
                new_p=new_p,
                true_welch=round(target["stats"]["welch"], 6),
            )
        else:
            true_p = target["anova"]["anova_p"]
            new_p = "0.004" if true_p > 0.25 else "0.691"
            set_cell_text(p_cell, new_p)
            return dict(
                mutation="flipped_ttest_anova_p",
                subtype="anova_3arm",
                arm_headers=target["arm_headers"],
                row_label=target["row_label"],
                old_p=old_p,
                new_p=new_p,
                true_anova_p=round(true_p, 6),
            )
    raise ValueError(mut_class)


def compute_metrics(records, pred_key):
    tp = sum(1 for r in records if r["is_mutated"] and r[pred_key]["flagged"])
    fn = sum(1 for r in records if r["is_mutated"] and not r[pred_key]["flagged"])
    fp = sum(1 for r in records if not r["is_mutated"] and r[pred_key]["flagged"])
    tn = sum(1 for r in records if not r["is_mutated"] and not r[pred_key]["flagged"])
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    by_class = {}
    for cls in [
        "flipped_2x2_p",
        "ci_outside_estimate",
        "duplicated_table_column",
        "impossible_pct_or_kn",
        "flipped_ttest_anova_p",
    ]:
        sub = [r for r in records if r["mutation_class"] == cls]
        c_tp = sum(1 for r in sub if r[pred_key]["flagged"])
        c_fn = len(sub) - c_tp
        by_class[cls] = dict(
            n=len(sub),
            tp=c_tp,
            fn=c_fn,
            recall=round(c_tp / len(sub), 4) if sub else 0.0,
        )
        # Subtype breakdown where applicable
        subtypes = sorted({r.get("subtype") for r in sub if r.get("subtype")})
        if len(subtypes) > 1:
            by_class[cls]["by_subtype"] = {
                st: dict(
                    n=sum(1 for r in sub if r.get("subtype") == st),
                    tp=sum(1 for r in sub if r.get("subtype") == st and r[pred_key]["flagged"]),
                )
                for st in subtypes
            }
    return dict(
        tp=tp,
        fp=fp,
        fn=fn,
        tn=tn,
        precision=round(prec, 4),
        recall=round(rec, 4),
        f1=round(f1, 4),
        by_class=by_class,
    )


def main():
    pool = load_clean_pool()
    print(f"Loaded {len(pool)} candidate RCT XMLs from disk.", flush=True)

    quotas = {
        "flipped_2x2_p": 10,
        "ci_outside_estimate": 10,
        "duplicated_table_column": 10,
        "impossible_pct_gt_100": 5,
        "impossible_pct_nonint_kn": 5,
        "ttest_2arm_flip": 5,
        "anova_3arm_flip": 5,
        "negative_control": 50,
    }
    selected = defaultdict(list)
    used_pmcs = set()
    scanned_count = 0

    for corpus_name, pmc, xml_path in pool:
        if all(len(selected[k]) >= v for k, v in quotas.items()):
            break
        if pmc in used_pmcs:
            continue
        try:
            raw_bytes = xml_path.read_bytes()
            root = ET.fromstring(raw_bytes)
        except Exception:
            continue
        scanned_count += 1
        # Must be strictly unflagged by unified calibration v1 scanner prior to mutation
        if scanner.scan_xml(root, pmc, version="v1"):
            continue

        # Check rarer targets first so we fill all quotas cleanly without wasting rare 3-arm ANOVA papers
        assigned = None
        if len(selected["anova_3arm_flip"]) < quotas["anova_3arm_flip"]:
            t = find_anova_3arm_target(root)
            if t:
                assigned = ("anova_3arm_flip", "flipped_ttest_anova_p", "anova_3arm", t)
        if not assigned and len(selected["ci_outside_estimate"]) < quotas["ci_outside_estimate"]:
            t = find_ci_target(root)
            if t:
                assigned = ("ci_outside_estimate", "ci_outside_estimate", None, t)
        if not assigned and len(selected["ttest_2arm_flip"]) < quotas["ttest_2arm_flip"]:
            t = find_ttest_2arm_target(root)
            if t:
                assigned = ("ttest_2arm_flip", "flipped_ttest_anova_p", "ttest_2arm", t)
        if not assigned and len(selected["flipped_2x2_p"]) < quotas["flipped_2x2_p"]:
            t = find_2x2_target(root)
            if t:
                assigned = ("flipped_2x2_p", "flipped_2x2_p", None, t)
        if not assigned and len(selected["impossible_pct_gt_100"]) < quotas["impossible_pct_gt_100"]:
            t = find_2x2_target(root)
            if t:
                assigned = ("impossible_pct_gt_100", "impossible_pct_or_kn", "pct_gt_100", t)
        if not assigned and len(selected["impossible_pct_nonint_kn"]) < quotas["impossible_pct_nonint_kn"]:
            t = find_2x2_target(root)
            if t:
                assigned = ("impossible_pct_nonint_kn", "impossible_pct_or_kn", "non_integer_kn", t)
        if not assigned and len(selected["duplicated_table_column"]) < quotas["duplicated_table_column"]:
            t = find_dup_col_target(root)
            if t:
                assigned = ("duplicated_table_column", "duplicated_table_column", None, t)
        if not assigned and len(selected["negative_control"]) < quotas["negative_control"]:
            # Require at least one table-wrap so controls are comparable RCT papers with tables
            if root.find(".//table-wrap") is not None:
                assigned = ("negative_control", "negative_control", None, None)

        if assigned:
            bucket, mut_cls, subtype, target = assigned
            used_pmcs.add(pmc)
            selected[bucket].append((corpus_name, pmc, xml_path, raw_bytes, root, mut_cls, subtype, target))

    counts_str = {k: len(v) for k, v in selected.items()}
    print(f"Scanned {scanned_count} clean XMLs to fill quotas: {counts_str}", flush=True)
    for k, q in quotas.items():
        if len(selected[k]) < q:
            raise RuntimeError(f"Could not fill quota for {k}: got {len(selected[k])}/{q}")

    # Apply mutations, serialize to XML bytes, re-parse fresh, and run blind scans
    records = []
    all_items = [item for items in selected.values() for item in items]
    rng = random.Random(SEED + 1)
    rng.shuffle(all_items)

    def matches_expected(flags, mut_cls, subtype):
        if mut_cls == "flipped_2x2_p":
            return any(f["detector"] == "TABLE_2X2_FLIP" for f in flags)
        if mut_cls == "ci_outside_estimate":
            return any(f["detector"] == "CI_OUTSIDE" for f in flags)
        if mut_cls == "duplicated_table_column":
            return any(f["detector"] == "DUPLICATED_COLUMN" for f in flags)
        if mut_cls == "impossible_pct_or_kn":
            return any(f["detector"] == "IMPOSSIBLE_COUNTS_PCT_DUP" for f in flags)
        if mut_cls == "flipped_ttest_anova_p":
            want = "TABLE_ANOVA_FLIP" if subtype == "anova_3arm" else "TABLE_MEAN_SD_FLIP"
            return any(f["detector"] == want for f in flags)
        return False

    for corpus_name, pmc, xml_path, raw_bytes, root, mut_cls, subtype, target in all_items:
        is_mut = mut_cls != "negative_control"
        # Baseline flags on pristine unmutated XML (to enforce strict new-flag recovery)
        pristine_root = ET.fromstring(raw_bytes)
        v1_base = scanner.scan_xml(pristine_root, pmc, version="v1")
        v2_base = scanner.scan_xml(pristine_root, pmc, version="v2")
        v1_base_sig = {(f["detector"], f.get("table"), f.get("row"), f.get("paragraph")) for f in v1_base}
        v2_base_sig = {(f["detector"], f.get("table"), f.get("row"), f.get("paragraph")) for f in v2_base}

        mut_detail = None
        if is_mut:
            mut_detail = apply_mutation(root, mut_cls, subtype, target)
            test_bytes = ET.tostring(root, encoding="utf-8")
        else:
            test_bytes = raw_bytes

        # Re-parse fresh from bytes so blind scanner sees exact serialized XML
        blind_root = ET.fromstring(test_bytes)
        v1_flags = scanner.scan_xml(blind_root, pmc, version="v1")
        v2_flags = scanner.scan_xml(blind_root, pmc, version="v2")

        v1_new = [f for f in v1_flags if (f["detector"], f.get("table"), f.get("row"), f.get("paragraph")) not in v1_base_sig]
        v2_new = [f for f in v2_flags if (f["detector"], f.get("table"), f.get("row"), f.get("paragraph")) not in v2_base_sig]

        v1_match = matches_expected(v1_new, mut_cls, subtype) if is_mut else (len(v1_flags) > 0)
        v2_match = matches_expected(v2_new, mut_cls, subtype) if is_mut else (len(v2_flags) > 0)

        records.append(
            dict(
                pmcid=pmc,
                corpus=corpus_name,
                orig_sha256=hashlib.sha256(raw_bytes).hexdigest()[:16],
                is_mutated=is_mut,
                mutation_class=mut_cls,
                subtype=subtype,
                mutation_detail=mut_detail,
                v1=dict(
                    flagged=v1_match,
                    any_new_flag=len(v1_new) > 0,
                    n_flags=len(v1_flags),
                    n_new_flags=len(v1_new),
                    detectors=sorted({f["detector"] for f in v1_flags}),
                ),
                v2=dict(
                    flagged=v2_match,
                    any_new_flag=len(v2_new) > 0,
                    any_flag=len(v2_flags) > 0,
                    had_pristine_flag=len(v2_base) > 0,
                    n_flags=len(v2_flags),
                    n_new_flags=len(v2_new),
                    detectors=sorted({f["detector"] for f in v2_flags}),
                    new_detectors=sorted({f["detector"] for f in v2_new}),
                ),
            )
        )

    v1_metrics = compute_metrics(records, "v1")
    v2_metrics = compute_metrics(records, "v2")

    out = dict(
        study="rct_audit_calibration_2026_test1_injection_recovery",
        scoring_rule="strict_matching_new_detector_flag",
        seed=SEED,
        n_total=len(records),
        n_mutated=50,
        n_controls=50,
        v1_calibration_scanner=v1_metrics,
        v2_remediated_dev_check=v2_metrics,
        records=records,
    )
    out_path = RESULTS / "test1_injection_recovery.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print("\n=== TEST 1 RESULTS: UNIFIED v1 CALIBRATION SCANNER (STRICT MATCHING RECOVERY) ===")
    print(json.dumps(v1_metrics, indent=2))
    print("\n=== TEST 1 RESULTS: REMEDIATED v2 DEV CHECK (STRICT MATCHING RECOVERY) ===")
    print(json.dumps(v2_metrics, indent=2))


if __name__ == "__main__":
    main()
