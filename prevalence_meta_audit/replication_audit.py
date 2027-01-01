#!/usr/bin/env python3
"""Rebuild replication_audit.json and print narration tables. Python 3.10+, offline."""

import json
from math import comb, exp, log, sqrt
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parent
SOC = "Psychology and social science"
ECO = "Experimental economics"
BIO = "Preclinical biology"
CLIN = "Clinical follow-up"
CODE = "Computational reproduction"
Z = NormalDist().inv_cdf(.975)
# Two-sided 95% Student critical values, indexed by df, from R qt(.975, 1:12).
T = (None, 12.7062047361747, 4.30265272974946, 3.18244630528371,
     2.77644510519779, 2.57058183563631, 2.44691185114497, 2.36462425159278,
     2.30600413520417, 2.2621571627982, 2.22813885198627, 2.20098516009164,
     2.17881282966723)


def outcome(field, name, doi, x, n, criterion, role="direct"):
    if not 0 < x < n:
        raise ValueError(f"Review boundary count for {name}")
    return dict(field=field, name=name, doi=doi, success=x, n=n, criterion=criterion,
                role=role, success_pct=100*x/n, unmet_pct=100*(n-x)/n)


# One row per project in the principal analysis. Keys also identify linked alternatives.
ROWS = {
    "osc": outcome(SOC, "OSC 2015", "10.1126/science.aac4716", 35, 97,
                   "Originally significant targets, same direction and significance"),
    "ml1": outcome(SOC, "Many Labs 1", "10.1027/1864-9335/a000178", 11, 13,
                   "Aggregate support including weak imagined contact effect"),
    "ml2": outcome(SOC, "Many Labs 2", "10.1177/2515245918810225", 15, 28,
                   "Same direction at nominal p < .05"),
    "ml3": outcome(SOC, "Many Labs 3", "10.1016/j.jesp.2015.10.012", 3, 10,
                   "Original target effects supported, excluding added main effects"),
    "ssrp": outcome(SOC, "Camerer 2018", "10.1038/s41562-018-0399-z", 13, 21,
                    "Nature and Science experiments, same direction and significance"),
    "score": outcome(SOC, "SCORE 2026", "10.1038/s41586-025-10078-y", 151, 274,
                     "Significant original pattern, claims nested in 164 papers"),
    "econ": outcome(ECO, "Camerer 2016", "10.1126/science.aaf0918", 11, 18,
                    "Lab experiments, same direction and significance"),
    "rpcb": outcome(BIO, "Cancer RP:CB", "10.7554/eLife.71601", 42, 97,
                    "Original positive effects, same direction and significance"),
    "bri": outcome(BIO, "Brazil 2026", "10.7554/eLife.111001.1", 9, 45,
                   "Significant aggregate in original direction, reviewed preprint"),
    "xphi": outcome(SOC, "Experimental philosophy", "10.1007/s13164-018-0400-9",
                    29, 37, "Table 2, significance criterion", "extension"),
    "marketing": outcome(SOC, "Sensory marketing", "10.3389/fcomm.2022.1048896",
                         2, 10, "Influential targets, online in Japan", "extension"),
    "amgen": outcome(BIO, "Amgen 2012", "10.1038/483531a", 6, 53,
                     "Landmark papers confirmed internally", "proprietary"),
    "protzko": outcome(SOC, "Protzko 2023", "10.1038/s41562-023-01749-9", 55, 64,
                       "Reported successes across attempts on 16 discoveries", "retracted"),
    "clinical": outcome(CLIN, "Ioannidis 2005", "10.1001/jama.294.2.218", 20, 45,
                        "Replicated among positive claims, 11 unchallenged", "follow-up"),
    "hard": outcome(CODE, "Hardwicke 2018", "10.1098/rsos.180448", 22, 35,
                    "All target values reproduced with help allowed", "reanalysis"),
    "chang": outcome(CODE, "Chang and Li 2022", "10.1561/104.00000053", 29, 59,
                     "Key qualitative conclusions with help, eligible papers", "reanalysis"),
    "raff": outcome(CODE, "Raff 2019", "10.48550/arXiv.1909.06674", 162, 255,
                    "Independent implementations of machine learning papers", "reimplementation"),
    "r": outcome(CODE, "Trisovic 2022", "10.1038/s41597-022-01143-6", 1472, 3695,
                 "Cleaned R files, success vs error only, time limits excluded", "execution"),
}
CORE = [key for key, row in ROWS.items() if row["role"] == "direct"]


def alternate(key, x, n, criterion, doi=None):
    row = ROWS[key]
    return dict(outcome(row["field"], row["name"], doi or row["doi"], x, n,
                        criterion, "alternative"), project=key)


ROWS.update({
    "osc_judged": alternate("osc", 39, 100, "Team judgment across all targets"),
    "ml1_consistent": alternate("ml1", 10, 13, "Consistent effects only"),
    "ml2_adjusted": alternate("ml2", 14, 28, "Multiplicity-adjusted"),
    "rpcb_composite": alternate("rpcb", 51, 112, "At least three of five criteria, including nulls"),
    "rpcb_positive": alternate("rpcb", 39, 97, "At least three of five criteria, positive effects"),
    "bri_2025": alternate("bri", 9, 47, "Original preprint, aggregate significance",
                          "10.1101/2025.04.02.645026"),
    "bri_composite": alternate("bri", 12, 45, "At least half of applicable criteria"),
    "xphi_cited": alternate("xphi", 9, 14, "Most cited, significance criterion"),
    "xphi_random": alternate("xphi", 20, 23, "Random selection, significance criterion"),
    "clinical_challenged": alternate("clinical", 20, 34, "Replicated among challenged claims"),
    "hard_alone": alternate("hard", 11, 35, "All values without help"),
    "chang_alone": alternate("chang", 22, 67, "Without contact, all papers",
                             "10.17016/FEDS.2015.083"),
    "r_raw": alternate("r", 952, 3830, "Original R files, success vs error only"),
})

CONTEXT = {
    "protzko_retraction_doi": "10.1038/s41562-024-01997-3",
    "bayer": dict(doi="10.1038/nrd3439-c1", projects=67, complete_agreement_pct=[20, 25],
                  role="Proprietary, approximate range only"),
    "rpcb_completion": dict(doi="10.7554/eLife.67995", planned=193, completed=50, papers=23),
    "bri_validation": dict(attempts=143, valid=90, experiments=45,
                           with_multiple_valid_attempts=36, reported_pi_denominator=39,
                           note="Unresolved denominator difference outside the pooled endpoint"),
    "clinical_categories": dict(replicated=20, contradicted=7, initially_stronger=7, unchallenged=11),
    "r_time_limits": dict(raw=3829, cleaned=3719),
    "no_comparable_rate": ["Mathematics", "Physics", "Chemistry"],
}


def logit(p):
    return log(p/(1-p))


def percent(y):
    return 100/(1+exp(-y))


def fit(keys, paper_sensitivity=False):
    """Logit DL, modified Knapp-Hartung CI, approximate t prediction interval."""
    k = len(keys)
    projects = [ROWS[i].get("project", i) for i in keys]
    if k < 2 or len(set(projects)) != k or k > len(T):
        raise ValueError("Check project count, duplicate outcomes or t table")
    y, v = [], []
    for i in keys:
        row = ROWS[i]
        x, n = row["success"], row["n"]
        y.append(logit(x/n))
        v.append(1/x + 1/(n-x))
        if paper_sensitivity and i in ("rpcb", "score"):
            # Approximate logit SE from published interval endpoints.
            if i == "score":
                y[-1] = logit(.493)
                lo, hi = .438, .547
            else:
                lo, hi = .25, .62
            v[-1] = ((logit(hi)-logit(lo))/(2*Z))**2

    def summarize(w):
        mean = sum(a*b for a, b in zip(w, y))/sum(w)
        return mean, sum(a*(b-mean)**2 for a, b in zip(w, y))

    w = [1/a for a in v]
    _, q = summarize(w)
    df = k-1
    c = sum(w)-sum(a*a for a in w)/sum(w)
    tau2 = max(0, (q-df)/c)
    w = [1/(a+tau2) for a in v]
    mu, residual = summarize(w)
    se2 = max(1, residual/df)/sum(w)

    def interval(width):
        return [percent(mu-width), percent(mu+width)]

    ci = interval(T[df]*sqrt(se2))
    pi = interval(T[k-2]*sqrt(tau2+se2)) if k > 2 else None
    return dict(k=k, weights_pct={i: 100*a/sum(w) for i, a in zip(keys, w)},
                Q=q, df=df, I2_pct=100*max(0, 1-df/q) if q else 0,
                tau2_logit=tau2, mean_logit=mu, se_logit=sqrt(se2),
                replicated_pct=percent(mu), ci95_pct=ci, pi95_pct=pi,
                not_replicated_pct=percent(-mu), not_replicated_ci95_pct=complement(ci),
                not_replicated_pi95_pct=complement(pi) if pi else None)


def complement(bounds):
    return [100-p for p in reversed(bounds)]


def citation_contrast():
    """Two-sided Fisher test, conditional on both margins of Cova et al. Table 2."""
    cited, random = ROWS["xphi_cited"], ROWS["xphi_random"]
    a, m = cited["success"], cited["n"]
    b, n = random["success"], random["n"]
    if (a+b, m+n) != (ROWS["xphi"]["success"], ROWS["xphi"]["n"]):
        raise ValueError("Citation strata do not reconcile")
    ways = {i: comb(m, i)*comb(n, a+b-i)
            for i in range(max(0, a+b-n), min(m, a+b)+1)}
    return dict(cited_minus_random_pp=100*(a/m-b/n),
                fisher_two_sided=sum(v for v in ways.values() if v <= ways[a])/sum(ways.values()))


def legacy():
    saved = json.loads((ROOT / "triangulation_results.json").read_text())
    tier = saved["multi_pillar_triangulation"]["floor_to_ceiling_ladder"][
        "4_hard_ceiling_non_reproducibility"]
    anchors = ["osc", "rpcb_composite", "ssrp", "hard"]
    return dict(anchors=anchors, failures=[ROWS[i]["n"]-ROWS[i]["success"] for i in anchors],
                seed=saved["seed"], draws=saved["n_mc_draws"],
                method="Equal mixture of Beta(failures + 0.5, successes + 0.5)",
                four=tier["pooled_empirical_benchmarks"],
                first_three=tier["direct_replication_three_study_mixture"])


def analyze():
    def replace(**mapping):
        return fit([mapping.get(i, i) for i in CORE])

    def drop(*omit):
        return fit([i for i in CORE if i not in omit])

    fields = {}
    for field in (SOC, ECO, BIO, CLIN, CODE):
        keys = [i for i in CORE if ROWS[i]["field"] == field]
        fields[field] = dict(outcomes=[i for i, r in ROWS.items() if r["field"] == field],
                             direct=keys, estimate=fit(keys) if len(keys) >= 2 else None)
    scenarios = {
        "Consistent ML1 and adjusted ML2": replace(ml1="ml1_consistent", ml2="ml2_adjusted"),
        "Subjective OSC": replace(osc="osc_judged"),
        "Cancer composite including nulls": replace(rpcb="rpcb_composite"),
        "Original Brazil preprint": replace(bri="bri_2025"),
        "Without reviewed preprint": drop("bri"),
        "SCORE paper weights and cancer CI": fit(CORE, paper_sensitivity=True),
        "Omit both clustered projects": drop("score", "rpcb"),
        "Omit Nature/Science and high-impact cancer": drop("ssrp", "rpcb"),
        "High-impact pair only": fit(["ssrp", "rpcb"]),
        "Many Labs series only": fit(["ml1", "ml2", "ml3"]),
        "Add proprietary Amgen (stress only)": fit(CORE + ["amgen"]),
        "Add philosophy and sensory marketing": fit(CORE + ["xphi", "marketing"]),
    }
    pooled = fit(CORE)
    # Hypothetical inclusion probability ratio for successes relative to misses.
    selection = {str(r): percent(pooled["mean_logit"]-log(r)) for r in (0.5, 1, 2)}
    return dict(as_of="2027-01-01", method="Logit DL, modified KH t CI, t(k-2) PI",
                estimand="Back-transformed mean log odds of replication in selected projects",
                legacy_non_reproduction=legacy(), outcomes=ROWS, context=CONTEXT,
                primary=CORE, pooled=pooled, fields=fields,
                xphi_citation_contrast=citation_contrast(),
                selection_ratio_to_implied_replication_pct=selection,
                leave_one_out={i: drop(i) for i in CORE}, sensitivity=scenarios)


def span(bounds):
    return "unavailable" if bounds is None else " to ".join(f"{v:.4f}%" for v in bounds)


def display(label, result):
    print(f"{label} | {result['k']} | {result['replicated_pct']:.4f}% | "
          f"{span(result['ci95_pct'])} | {span(result['pi95_pct'])} | "
          f"{result['not_replicated_pct']:.4f}% | {result['I2_pct']:.4f}% | "
          f"{result['tau2_logit']:.6f}")


def main():
    audit = analyze()
    (ROOT / "replication_audit.json").write_text(
        json.dumps(audit, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    old = audit["legacy_non_reproduction"]["four"]
    print(f"Legacy mixed non-reproduction {old['median_pct']}%, 95% simulation "
          f"{old['ci95_lo_pct']}% to {old['ci95_hi_pct']}%")
    print("Selected projects | k | replicated | 95% CI | 95% PI | missed | I² | tau² (logit)")
    pooled = audit["pooled"]
    display("Primary", pooled)
    print(f"Non-replication 95% CI {span(pooled['not_replicated_ci95_pct'])}, "
          f"95% PI {span(pooled['not_replicated_pi95_pct'])}, Q={pooled['Q']:.6f}")
    print("\nLeave one project out")
    for i, result in audit["leave_one_out"].items():
        display("Omit " + ROWS[i]["name"], result)
    print("\nSensitivity")
    for name, result in audit["sensitivity"].items():
        display(name, result)
    contrast = audit["xphi_citation_contrast"]
    print(f"Experimental philosophy, cited minus random {contrast['cited_minus_random_pp']:.4f} "
          f"percentage points, two-sided Fisher p={contrast['fisher_two_sided']:.6f}")
    for ratio, rate in audit["selection_ratio_to_implied_replication_pct"].items():
        print(f"Hypothetical inclusion ratio (success/miss) {ratio} implies {rate:.4f}% replication")
    for name, field in audit["fields"].items():
        print(f"\n{name}")
        if field["estimate"]:
            display("Direct subset", field["estimate"])
        for i in field["outcomes"]:
            r = ROWS[i]
            print(f"{r['name']} [{r['role']}] {r['success']}/{r['n']} = "
                  f"{r['success_pct']:.4f}% | {r['criterion']}")
    print("Clinical remainder: 7 contradicted, 7 initially stronger, 11 unchallenged.")
    print("Bayer: about 20% to 25% full agreement across 67 proprietary projects.")
    print("Math, physics, chemistry: no comparable field rate. Failed tests do not establish fraud.")


if __name__ == "__main__":
    main()
