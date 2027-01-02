#!/usr/bin/env python3
"""Synthetic injection-recovery, statistical estimator verification, and AST Assert==0 gate.
Must pass identically under `python3 -O`. Zero assert statements.
"""
import ast
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path("/tmp/rpinho-science-missing-nulls/missing_nulls_ctgov_census_2027")
sys.path.insert(0, str(ROOT / "scripts"))
import analyze_census as ac  # noqa: E402


def require(cond, msg):
    if not cond:
        raise RuntimeError(f"VALIDATION FAILED: {msg}")


def check_ast_zero_asserts():
    py_files = sorted((ROOT / "scripts").glob("*.py"))
    require(len(py_files) >= 3, f"Expected >= 3 scripts, found {len(py_files)}")
    total_asserts = 0
    for pf in py_files:
        tree = ast.parse(pf.read_text(encoding="utf-8"), filename=str(pf))
        cnt = sum(1 for node in ast.walk(tree) if isinstance(node, ast.Assert))
        total_asserts += cnt
        require(cnt == 0, f"{pf.name} contains {cnt} ast.Assert nodes (must be 0)")
    return {"scripts_checked": len(py_files), "ast_assert_count": total_asserts}


def check_clopper_pearson_exact():
    cases = [
        (0, 10, 0.0, 0.30850),
        (5, 10, 0.18709, 0.81291),
        (50, 100, 0.39832, 0.60168),
        (10, 10, 0.69150, 1.0),
    ]
    for k, n, exp_lo, exp_hi in cases:
        p, lo, hi = ac.clopper_pearson_ci(k, n)
        require(abs(p - k / n) < 1e-12, f"Point estimate mismatch for {k}/{n}")
        require(abs(lo - exp_lo) < 5e-4, f"CI lo mismatch for {k}/{n}: got {lo:.5f}, exp {exp_lo:.5f}")
        require(abs(hi - exp_hi) < 5e-4, f"CI hi mismatch for {k}/{n}: got {hi:.5f}, exp {exp_hi:.5f}")
    return {"exact_cases_passed": len(cases)}


def check_synthetic_injection_recovery():
    rng = random.Random(42)

    def sim_group(n, true_silent, true_median_m):
        lam = math.log(2.0) / true_median_m
        times, events = [], []
        silent_flags = []
        for _ in range(n):
            censor = rng.uniform(36.0, 96.0)
            if rng.random() < true_silent:
                times.append(round(censor, 2))
                events.append(0)
                silent_flags.append(1)
            else:
                t_ev = rng.expovariate(lam)
                if t_ev <= censor:
                    times.append(round(t_ev, 2))
                    events.append(1)
                    silent_flags.append(0)
                else:
                    times.append(round(censor, 2))
                    events.append(0)
                    silent_flags.append(1)
        return times, events, silent_flags

    t1, e1, s1 = sim_group(1200, true_silent=0.10, true_median_m=12.0)
    t2, e2, s2 = sim_group(800, true_silent=0.28, true_median_m=24.0)

    c1 = ac.kaplan_meier(t1, e1)
    c2 = ac.kaplan_meier(t2, e2)
    m1 = ac.km_median(c1)
    m2 = ac.km_median(c2)
    lr = ac.log_rank_test(t1, e1, t2, e2)

    # Note: overall median of mixture (1-p_s)*Exp(lam) + p_s*inf is slightly above conditional median
    # Analytical unconditional median satisfies (1-p_s)*exp(-lam*t) + p_s = 0.5 => exp(-lam*t) = (0.5 - p_s)/(1 - p_s)
    exp_m1 = -math.log((0.5 - 0.10) / 0.90) / (math.log(2.0) / 12.0)
    exp_m2 = -math.log((0.5 - 0.28) / 0.72) / (math.log(2.0) / 24.0)

    require(m1 is not None and abs(m1 - exp_m1) < 2.0, f"Group 1 median {m1} too far from analytical {exp_m1:.2f}")
    require(m2 is not None and abs(m2 - exp_m2) < 4.0, f"Group 2 median {m2} too far from analytical {exp_m2:.2f}")
    require(lr["p_value"] < 1e-6, f"Log-rank failed to detect injected hazard difference: p={lr['p_value']}")

    # Null simulation check
    tn1, en1, _ = sim_group(400, true_silent=0.15, true_median_m=18.0)
    tn2, en2, _ = sim_group(400, true_silent=0.15, true_median_m=18.0)
    lr_null = ac.log_rank_test(tn1, en1, tn2, en2)
    require(lr_null["p_value"] > 0.01, f"Null simulation produced unexpected extreme p={lr_null['p_value']}")

    return {
        "group1_median_recovered": m1,
        "group1_median_analytical": round(exp_m1, 2),
        "group2_median_recovered": m2,
        "group2_median_analytical": round(exp_m2, 2),
        "injected_log_rank_chi2": lr["chi2"],
        "injected_log_rank_p": lr["p_value"],
        "null_log_rank_p": round(lr_null["p_value"], 4),
    }


def check_dataset_integrity():
    p = ROOT / "data" / "ctgov_census_enriched.jsonl"
    require(p.exists(), f"Missing enriched dataset: {p}")
    recs = [json.loads(line) for line in p.open(encoding="utf-8")]
    ncts = [r["nct_id"] for r in recs]
    require(len(ncts) == len(set(ncts)), "Duplicate NCT IDs detected")
    require(len(recs) >= 5000, f"Expected full census >= 5000 trials, got {len(recs)}")
    for r in recs:
        require(r["overall_status"] == "COMPLETED", f"Non-completed trial: {r['nct_id']}")
        require((r["enrollment_count"] or 0) >= 100, f"Enrollment < 100: {r['nct_id']}")
        yr = int(r["completion_date"][:4])
        require(2018 <= yr <= 2023, f"Out-of-range completion year {yr}: {r['nct_id']}")
    return {"records_verified": len(recs), "unique_ncts": len(set(ncts))}


def main():
    report = {
        "python_optimize_flag": sys.flags.optimize,
        "ast_check": check_ast_zero_asserts(),
        "clopper_pearson_check": check_clopper_pearson_exact(),
        "synthetic_injection_recovery": check_synthetic_injection_recovery(),
        "dataset_integrity": check_dataset_integrity(),
        "status": "PASS",
    }
    out = ROOT / "data" / "validation_report.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
