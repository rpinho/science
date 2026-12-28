#!/usr/bin/env python3
"""
Build reproducible CoC-level (2007-2025) and State-level (2007-2025) panels
directly from official HUD PIT (CoC & State), HUD HIC (CoC & State), HUD FMR,
Census PopEst, Census HVS, and USAspending federal grant files in raw_sources/.

Fixes applied after 3-Model Adversarial Court review:
- CoC regex accepts multistate suffixes (e.g., MO-604a Kansas City) so CoC sums
  match official HUD AHAR national totals (771,480 in 2024; 745,652 in 2025).
- State-level PIT and HIC panels are parsed directly from HUD's official
  2007-2025-PIT-Counts-by-State.xlsb and 2007-2025-HIC-Counts-by-State.xlsx
  workbooks to eliminate historical CoC merger mismatches and multistate splits.
"""
import os
import re
import warnings
import numpy as np
import pandas as pd
import pyxlsb
import openpyxl

warnings.filterwarnings("ignore")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "raw_sources")
OUT = os.path.join(ROOT, "results")
os.makedirs(OUT, exist_ok=True)

COC_RE = re.compile(r"^[A-Z]{2}-\d{3}[a-z]?$")
US51 = {
    'AL','AK','AZ','AR','CA','CO','CT','DE','DC','FL','GA','HI','ID','IL','IN','IA','KS',
    'KY','LA','ME','MD','MA','MI','MN','MS','MO','MT','NE','NV','NH','NJ','NM','NY','NC',
    'ND','OH','OK','OR','PA','RI','SC','SD','TN','TX','UT','VT','VA','WA','WV','WI','WY'
}


def to_num(val):
    if val is None or val == "" or val == "." or str(val).strip() in {".", "N/A", "NA", "-"}:
        return np.nan
    try:
        return float(val)
    except Exception:
        s = re.sub(r"[,$%]", "", str(val).strip())
        try:
            return float(s)
        except Exception:
            return np.nan


def find_col(headers, exact_candidates, contains_candidates=None):
    norm = {str(h).strip().lower(): i for i, h in enumerate(headers) if h is not None}
    for cand in exact_candidates:
        if cand.lower() in norm:
            return norm[cand.lower()]
    if contains_candidates:
        for h, i in norm.items():
            for c in contains_candidates:
                if c.lower() in h:
                    return i
    return None


def parse_pit_by_coc():
    path = os.path.join(RAW, "2007-2025-PIT-Counts-by-CoC.xlsb")
    records = []
    with pyxlsb.open_workbook(path) as wb:
        for yr in range(2007, 2026):
            sh_name = str(yr)
            if sh_name not in wb.sheets:
                continue
            with wb.get_sheet(sh_name) as sh:
                rows = list(sh.rows())
                hdr_idx = 0
                for idx in range(min(5, len(rows))):
                    vals = [c.v for c in rows[idx]]
                    if any(v is not None and "coc number" in str(v).lower() for v in vals):
                        hdr_idx = idx
                        break
                headers = [c.v for c in rows[hdr_idx]]
                i_coc = find_col(headers, ["CoC Number"])
                i_name = find_col(headers, ["CoC Name"])
                i_cat = find_col(headers, ["CoC Category"])
                i_overall = find_col(headers, ["Overall Homeless"])
                i_sh_tot = find_col(headers, ["Sheltered Total Homeless"])
                i_sh_es = find_col(headers, ["Sheltered ES Homeless"])
                i_sh_th = find_col(headers, ["Sheltered TH Homeless"])
                i_unsh = find_col(headers, ["Unsheltered Homeless"])
                i_chr_ind = find_col(headers, ["Overall Chronically Homeless Individuals"])
                i_vet = find_col(headers, ["Overall Homeless Veterans"])
                i_vet_unsh = find_col(headers, ["Unsheltered Homeless Veterans"])
                i_vet_sh = find_col(headers, ["Sheltered Total Homeless Veterans"])

                for r in rows[hdr_idx + 1:]:
                    vals = [c.v for c in r]
                    if i_coc is None or i_coc >= len(vals) or vals[i_coc] is None:
                        continue
                    coc = str(vals[i_coc]).strip()
                    if not COC_RE.match(coc):
                        continue
                    def get(i):
                        return to_num(vals[i]) if (i is not None and i < len(vals)) else np.nan
                    records.append({
                        "year": yr,
                        "coc_number": coc,
                        "state": coc[:2],
                        "coc_name": str(vals[i_name]).strip() if (i_name is not None and i_name < len(vals) and vals[i_name]) else "",
                        "coc_category": str(vals[i_cat]).strip() if (i_cat is not None and i_cat < len(vals) and vals[i_cat]) else "",
                        "overall_homeless": get(i_overall),
                        "sheltered_total": get(i_sh_tot),
                        "sheltered_es": get(i_sh_es),
                        "sheltered_th": get(i_sh_th),
                        "unsheltered": get(i_unsh),
                        "chronic_individuals": get(i_chr_ind),
                        "veterans_total": get(i_vet),
                        "veterans_sheltered": get(i_vet_sh),
                        "veterans_unsheltered": get(i_vet_unsh),
                    })
    df = pd.DataFrame(records)
    print(f"PIT by CoC parsed: {len(df)} rows, {df['coc_number'].nunique()} unique CoCs, years {df['year'].min()}-{df['year'].max()}")
    return df


def parse_hic_by_coc():
    path = os.path.join(RAW, "2007-2025-HIC-Counts-by-CoC.xlsx")
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    records = []
    for yr in range(2007, 2026):
        sh_name = str(yr)
        if sh_name not in wb.sheetnames:
            continue
        ws = wb[sh_name]
        rows_iter = ws.iter_rows(values_only=True)
        first_rows = []
        for _ in range(5):
            try:
                first_rows.append(next(rows_iter))
            except StopIteration:
                break
        hdr_idx = 0
        for idx, r in enumerate(first_rows):
            if any(v is not None and str(v).strip().lower() in {"coc number", "coc"} for v in r):
                hdr_idx = idx
                break
        headers = list(first_rows[hdr_idx])
        i_coc = find_col(headers, ["CoC Number", "CoC"])
        i_es = find_col(headers, [
            "Total Year-Round Beds (ES)",
            "Total Year-Round ES Beds",
            "Total Emergency Shelter (ES) Beds (excluding seasonal+overflow)",
            "Total Emergency Shelter (ES) Beds (excluding seasonal+O/V)"
        ])
        i_th = find_col(headers, [
            "Total Year-Round Beds (TH)",
            "Total Year-Round TH Beds",
            "Total Transitional Housing (TH) Beds"
        ])
        i_sh = find_col(headers, [
            "Total Year-Round Beds (SH)",
            "Total Year-Round SH Beds",
            "Total Safe Haven (SH) Beds"
        ])
        i_rrh = find_col(headers, [
            "Total Year-Round Beds (RRH)",
            "Total Year-Round RRH Beds",
            "Total Rapid Re-Housing (RRH) Beds",
            "Total Rapid Rehousing (RRH) Beds"
        ])
        i_psh = find_col(headers, [
            "Total Year-Round Beds (PSH)",
            "Total Year-Round PSH Beds",
            "Total Permanent Supportive Housing (PSH) Beds",
            "Total PSH Beds"
        ])
        i_oph = find_col(headers, [
            "Total Year-Round Beds (OPH)",
            "Total Year-Round OPH Beds",
            "Total Other Permanent Housing (OPH) Beds"
        ])
        i_vet_psh = find_col(headers, ["Dedicated Veteran Beds (PSH)"])
        i_vet_rrh = find_col(headers, ["Dedicated Veteran Beds (RRH)"])

        def emit_row(r):
            if not r or i_coc is None or i_coc >= len(r) or r[i_coc] is None:
                return
            coc = str(r[i_coc]).strip()
            if not COC_RE.match(coc):
                return
            def get(i):
                return to_num(r[i]) if (i is not None and i < len(r)) else np.nan
            records.append({
                "year": yr,
                "coc_number": coc,
                "beds_es": get(i_es),
                "beds_th": get(i_th),
                "beds_sh": get(i_sh),
                "beds_rrh": get(i_rrh),
                "beds_psh": get(i_psh),
                "beds_oph": get(i_oph),
                "beds_vet_psh": get(i_vet_psh),
                "beds_vet_rrh": get(i_vet_rrh),
            })

        for r in first_rows[hdr_idx + 1:]:
            emit_row(r)
        for r in rows_iter:
            emit_row(r)
    wb.close()
    df = pd.DataFrame(records)
    print(f"HIC by CoC parsed: {len(df)} rows, {df['coc_number'].nunique()} unique CoCs, years {df['year'].min()}-{df['year'].max()}")
    return df


def parse_pit_by_state():
    path = os.path.join(RAW, "2007-2025-PIT-Counts-by-State.xlsb")
    records = []
    with pyxlsb.open_workbook(path) as wb:
        for yr in range(2007, 2026):
            sh_name = str(yr)
            if sh_name not in wb.sheets:
                continue
            with wb.get_sheet(sh_name) as sh:
                rows = list(sh.rows())
                hdr_idx = 0
                for idx in range(min(5, len(rows))):
                    vals = [c.v for c in rows[idx]]
                    if any(v is not None and str(v).strip().lower() == "state" for v in vals):
                        hdr_idx = idx
                        break
                headers = [c.v for c in rows[hdr_idx]]
                i_st = find_col(headers, ["State"])
                i_overall = find_col(headers, ["Overall Homeless"])
                i_sh_tot = find_col(headers, ["Sheltered Total Homeless"])
                i_unsh = find_col(headers, ["Unsheltered Homeless"])
                i_chr_ind = find_col(headers, ["Overall Chronically Homeless Individuals"])
                i_vet = find_col(headers, ["Overall Homeless Veterans"])
                i_vet_unsh = find_col(headers, ["Unsheltered Homeless Veterans"])

                for r in rows[hdr_idx + 1:]:
                    vals = [c.v for c in r]
                    if i_st is None or i_st >= len(vals) or vals[i_st] is None:
                        continue
                    st_code = str(vals[i_st]).strip()
                    if st_code not in US51 and st_code not in {"Total", "PR", "GU", "VI", "MP", "AS"}:
                        continue
                    def get(i):
                        return to_num(vals[i]) if (i is not None and i < len(vals)) else np.nan
                    records.append({
                        "year": yr,
                        "state": st_code,
                        "overall_homeless": get(i_overall),
                        "sheltered_total": get(i_sh_tot),
                        "unsheltered": get(i_unsh),
                        "chronic_individuals": get(i_chr_ind),
                        "veterans_total": get(i_vet),
                        "veterans_unsheltered": get(i_vet_unsh),
                    })
    df = pd.DataFrame(records)
    print(f"PIT by State parsed: {len(df)} rows, years {df['year'].min()}-{df['year'].max()}")
    return df


def parse_hic_by_state():
    path = os.path.join(RAW, "2007-2025-HIC-Counts-by-State.xlsx")
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    records = []
    for yr in range(2007, 2026):
        sh_name = str(yr)
        if sh_name not in wb.sheetnames:
            continue
        ws = wb[sh_name]
        rows_iter = ws.iter_rows(values_only=True)
        first_rows = []
        for _ in range(5):
            try:
                first_rows.append(next(rows_iter))
            except StopIteration:
                break
        hdr_idx = 0
        for idx, r in enumerate(first_rows):
            if any(v is not None and str(v).strip().lower() == "state" for v in r):
                hdr_idx = idx
                break
        headers = list(first_rows[hdr_idx])
        i_st = find_col(headers, ["State"])
        i_es = find_col(headers, [
            "Total Year-Round Beds (ES)",
            "Total Year-Round ES Beds",
            "Total Emergency Shelter (ES) Beds (excluding seasonal+overflow)",
            "Total Emergency Shelter (ES) Beds (excluding seasonal+O/V)"
        ])
        i_th = find_col(headers, [
            "Total Year-Round Beds (TH)",
            "Total Year-Round TH Beds",
            "Total Transitional Housing (TH) Beds"
        ])
        i_rrh = find_col(headers, [
            "Total Year-Round Beds (RRH)",
            "Total Year-Round RRH Beds",
            "Total Rapid Re-Housing (RRH) Beds",
            "Total Rapid Rehousing (RRH) Beds"
        ])
        i_psh = find_col(headers, [
            "Total Year-Round Beds (PSH)",
            "Total Year-Round PSH Beds",
            "Total Permanent Supportive Housing (PSH) Beds",
            "Total PSH Beds"
        ])
        i_vet_psh = find_col(headers, ["Dedicated Veteran Beds (PSH)"])

        def emit_row(r):
            if not r or i_st is None or i_st >= len(r) or r[i_st] is None:
                return
            st_code = str(r[i_st]).strip()
            if st_code not in US51 and st_code not in {"Total", "PR", "GU", "VI", "MP", "AS"}:
                return
            def get(i):
                return to_num(r[i]) if (i is not None and i < len(r)) else np.nan
            records.append({
                "year": yr,
                "state": st_code,
                "beds_es": get(i_es),
                "beds_th": get(i_th),
                "beds_rrh": get(i_rrh),
                "beds_psh": get(i_psh),
                "beds_vet_psh": get(i_vet_psh),
            })

        for r in first_rows[hdr_idx + 1:]:
            emit_row(r)
        for r in rows_iter:
            emit_row(r)
    wb.close()
    df = pd.DataFrame(records)
    print(f"HIC by State parsed: {len(df)} rows, years {df['year'].min()}-{df['year'].max()}")
    return df


def parse_state_pop():
    state_abbrev = {
        'Alabama':'AL','Alaska':'AK','Arizona':'AZ','Arkansas':'AR','California':'CA','Colorado':'CO',
        'Connecticut':'CT','Delaware':'DE','District of Columbia':'DC','Florida':'FL','Georgia':'GA',
        'Hawaii':'HI','Idaho':'ID','Illinois':'IL','Indiana':'IN','Iowa':'IA','Kansas':'KS',
        'Kentucky':'KY','Louisiana':'LA','Maine':'ME','Maryland':'MD','Massachusetts':'MA','Michigan':'MI',
        'Minnesota':'MN','Mississippi':'MS','Missouri':'MO','Montana':'MT','Nebraska':'NE','Nevada':'NV',
        'New Hampshire':'NH','New Jersey':'NJ','New Mexico':'NM','New York':'NY','North Carolina':'NC',
        'North Dakota':'ND','Ohio':'OH','Oklahoma':'OK','Oregon':'OR','Pennsylvania':'PA','Rhode Island':'RI',
        'South Carolina':'SC','South Dakota':'SD','Tennessee':'TN','Texas':'TX','Utah':'UT','Vermont':'VT',
        'Virginia':'VA','Washington':'WA','West Virginia':'WV','Wisconsin':'WI','Wyoming':'WY','Puerto Rico':'PR'
    }
    rows = []
    df00 = pd.read_csv(os.path.join(RAW, "st-est00int-alldata.csv"), low_memory=False)
    df00_tot = df00[(df00["SEX"] == 0) & (df00["ORIGIN"] == 0) & (df00["RACE"] == 0) & (df00["AGEGRP"] == 0)]
    for _, r in df00_tot.iterrows():
        st = state_abbrev.get(r["NAME"])
        if st:
            for yr in [2007, 2008, 2009]:
                rows.append({"state": st, "year": yr, "population": float(r[f"POPESTIMATE{yr}"])})

    df10 = pd.read_csv(os.path.join(RAW, "NST-EST2020-ALLDATA.csv"), low_memory=False)
    for _, r in df10.iterrows():
        st = state_abbrev.get(r["NAME"])
        if st:
            for yr in range(2010, 2020):
                rows.append({"state": st, "year": yr, "population": float(r[f"POPESTIMATE{yr}"])})

    df20 = pd.read_csv(os.path.join(RAW, "NST-EST2024-ALLDATA.csv"), low_memory=False)
    for _, r in df20.iterrows():
        st = state_abbrev.get(r["NAME"])
        if st:
            for yr in range(2020, 2025):
                rows.append({"state": st, "year": yr, "population": float(r[f"POPESTIMATE{yr}"])})

    return pd.DataFrame(rows).drop_duplicates(["state", "year"])


def parse_state_fmr():
    fips_to_state = {
        1:'AL',2:'AK',4:'AZ',5:'AR',6:'CA',8:'CO',9:'CT',10:'DE',11:'DC',12:'FL',13:'GA',15:'HI',16:'ID',
        17:'IL',18:'IN',19:'IA',20:'KS',21:'KY',22:'LA',23:'ME',24:'MD',25:'MA',26:'MI',27:'MN',28:'MS',
        29:'MO',30:'MT',31:'NE',32:'NV',33:'NH',34:'NJ',35:'NM',36:'NY',37:'NC',38:'ND',39:'OH',40:'OK',
        41:'OR',42:'PA',44:'RI',45:'SC',46:'SD',47:'TN',48:'TX',49:'UT',50:'VT',51:'VA',53:'WA',54:'WV',
        55:'WI',56:'WY',72:'PR'
    }
    fmr = pd.read_csv(os.path.join(RAW, "FMR_2Bed_1983_2027.csv"), encoding="latin1", low_memory=False)
    fmr["state_num"] = pd.to_numeric(fmr["state"], errors="coerce")
    fmr["state_abbr"] = fmr["state_num"].map(fips_to_state)
    fmr = fmr[fmr["state_abbr"].notna()].copy()

    rows = []
    for yr in range(2007, 2026):
        yy = str(yr)[-2:]
        col = f"fmr{yy}_2"
        if col not in fmr.columns:
            continue
        vals = pd.to_numeric(fmr[col], errors="coerce")
        tmp = pd.DataFrame({"state": fmr["state_abbr"], "fmr2": vals}).dropna()
        grp = tmp.groupby("state")["fmr2"].agg(["mean", "median", lambda s: np.percentile(s, 75)]).reset_index()
        grp.columns = ["state", "fmr_2br_mean", "fmr_2br_median", "fmr_2br_p75"]
        grp["year"] = yr
        rows.append(grp)
    return pd.concat(rows, ignore_index=True)


def parse_state_rvr():
    state_abbrev = {
        'Alabama':'AL','Alaska':'AK','Arizona':'AZ','Arkansas':'AR','California':'CA','Colorado':'CO',
        'Connecticut':'CT','Delaware':'DE','District of Columbia':'DC','Florida':'FL','Georgia':'GA',
        'Hawaii':'HI','Idaho':'ID','Illinois':'IL','Indiana':'IN','Iowa':'IA','Kansas':'KS',
        'Kentucky':'KY','Louisiana':'LA','Maine':'ME','Maryland':'MD','Massachusetts':'MA','Michigan':'MI',
        'Minnesota':'MN','Mississippi':'MS','Missouri':'MO','Montana':'MT','Nebraska':'NE','Nevada':'NV',
        'New Hampshire':'NH','New Jersey':'NJ','New Mexico':'NM','New York':'NY','North Carolina':'NC',
        'North Dakota':'ND','Ohio':'OH','Oklahoma':'OK','Oregon':'OR','Pennsylvania':'PA','Rhode Island':'RI',
        'South Carolina':'SC','South Dakota':'SD','Tennessee':'TN','Texas':'TX','Utah':'UT','Vermont':'VT',
        'Virginia':'VA','Washington':'WA','West Virginia':'WV','Wisconsin':'WI','Wyoming':'WY'
    }
    wb = openpyxl.load_workbook(os.path.join(RAW, "tab1_state05_2026_rvr.xlsx"), data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    out = []
    cur_year = None
    q_cols = []
    for r_idx, r in enumerate(rows):
        if not r or r[0] is None:
            continue
        c0 = str(r[0]).strip()
        if c0.lower() == "state":
            q_cols = []
            found_yr = None
            for idx, val in enumerate(r[1:], start=1):
                if val is None or "margin" in str(val).lower():
                    continue
                m = re.search(r"(20\d{2})", str(val))
                if m:
                    found_yr = int(m.group(1))
                    q_cols.append(idx)
            if found_yr is None:
                for back in [1, 2]:
                    if r_idx - back >= 0:
                        prev_txt = " ".join(str(x) for x in rows[r_idx - back] if x is not None)
                        m = re.search(r"(20\d{2})", prev_txt)
                        if m:
                            found_yr = int(m.group(1))
                            break
                if found_yr is None and cur_year is not None:
                    found_yr = cur_year - 1
                q_cols = [1, 3, 5, 7]
            cur_year = found_yr
            continue
        if cur_year is None or not q_cols:
            continue
        name = re.sub(r"\.+", "", c0).strip()
        st = state_abbrev.get(name)
        if not st:
            continue
        vals = [to_num(r[i]) for i in q_cols if i < len(r)]
        vals = [v for v in vals if not np.isnan(v)]
        if vals:
            out.append({"state": st, "year": cur_year, "rental_vacancy_rate": float(np.mean(vals))})
    return pd.DataFrame(out).drop_duplicates(["state", "year"])


def main():
    pit_coc = parse_pit_by_coc()
    hic_coc = parse_hic_by_coc()
    coc = pit_coc.merge(hic_coc, on=["year", "coc_number"], how="left")
    coc.to_csv(os.path.join(OUT, "coc_panel_2007_2025.csv"), index=False)

    # Official HUD State workbooks (eliminates MO-604a multistate & HIC merger dropouts)
    pit_st = parse_pit_by_state()
    hic_st = parse_hic_by_state()

    # National official totals (directly from HUD State workbooks "Total" row)
    nat_pit = pit_st[pit_st["state"] == "Total"].drop(columns=["state"]).sort_values("year")
    nat_hic = hic_st[hic_st["state"] == "Total"].drop(columns=["state"]).sort_values("year")
    nat = nat_pit.merge(nat_hic, on="year", how="outer").sort_values("year")
    nat.to_csv(os.path.join(OUT, "national_hud_totals_2007_2025.csv"), index=False)

    # 50 States + DC panel
    st = pit_st[pit_st["state"].isin(US51)].merge(
        hic_st[hic_st["state"].isin(US51)], on=["state", "year"], how="left"
    )
    st = st.merge(parse_state_pop(), on=["state", "year"], how="left")
    st = st.merge(parse_state_fmr(), on=["state", "year"], how="left")
    st = st.merge(parse_state_rvr(), on=["state", "year"], how="left")

    usa_path = os.path.join(RAW, "usaspending_state_homelessness_fy2008_2025.csv")
    if os.path.exists(usa_path):
        usa = pd.read_csv(usa_path)
        usa_piv = usa.pivot_table(index=["state", "fy"], columns="program", values="amount", aggfunc="sum").reset_index()
        usa_piv = usa_piv.rename(columns={"fy": "year"})
        for col in ["coc_14_267", "esg_14_231", "ssvf_64_033"]:
            if col not in usa_piv.columns:
                usa_piv[col] = 0.0
        st = st.merge(usa_piv, on=["state", "year"], how="left")

    st.to_csv(os.path.join(OUT, "state_panel_2007_2025.csv"), index=False)

    print("\n=== OFFICIAL HUD NATIONAL TOTALS (FROM STATE WORKBOOKS, 2007-2025) ===")
    cols = ["year", "overall_homeless", "sheltered_total", "unsheltered", "chronic_individuals",
            "veterans_total", "beds_es", "beds_psh", "beds_rrh", "beds_vet_psh"]
    print(nat[cols].to_string(index=False))


if __name__ == "__main__":
    main()
