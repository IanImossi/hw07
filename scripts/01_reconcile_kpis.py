"""
HW7 Part D - Reconcile every number on the two dashboard pages to independent pandas calculations.

Extends the Assignment 6 script (hw06/scripts/01_reconcile_measures.py): it reuses that script's
DAX-style helpers (BLANK handling, DIVIDE, Power BI value parsing, tolerances) and adds
  * a region filter (dim_advisor[region] through each fact row's advisor_id),
  * the HW7 measures (Market Change, AUM Change, Net Flows Share of Growth),
  * per-client values for the Page 2 top-10 table, and
  * the extract check (data/growth_extract.csv vs Power BI).

Run from the hw07 folder:
    python scripts/01_reconcile_kpis.py            # pandas values + comparison (if Power BI values exist)
    python scripts/01_reconcile_kpis.py --dax      # also rewrite dashboard/export_kpis.dax from the slice list

Inputs
    ../hw06/Wildcat Capital Clean/*.csv   (or set WILDCAT_DATA)
    ../hw06/scripts/01_reconcile_measures.py   (or set HW06_SCRIPT)
    reports/powerbi_values.csv   columns slice, measure, value, text - pasted from DAX query view
                                 after running dashboard/export_kpis.dax
    data/growth_extract.csv
Outputs
    reports/pandas_values.csv
    reports/reconciliation.csv      slice, measure, powerbi_value, pandas_value, abs_diff, match
    reports/extract_check.csv       2024 extract totals vs Power BI
"""

from __future__ import annotations

import importlib.util
import os
import sys
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("WILDCAT_DATA", ROOT.parent / "hw06" / "Wildcat Capital Clean"))
HW06_SCRIPT = Path(os.environ.get("HW06_SCRIPT", ROOT.parent / "hw06" / "scripts" / "01_reconcile_measures.py"))
REPORTS = ROOT / "reports"

# ---- Reuse the Assignment 6 helpers ---------------------------------------------------------
if not HW06_SCRIPT.exists():
    sys.exit(f"Assignment 6 script not found at {HW06_SCRIPT}. Set HW06_SCRIPT to its path.")
if not (DATA / "fact_portfolio_snapshot.csv").exists():
    sys.exit(f"Clean CSVs not found in {DATA}. Set WILDCAT_DATA to the folder with the clean CSVs.")
_spec = importlib.util.spec_from_file_location("hw06_reconcile", HW06_SCRIPT)
hw06 = importlib.util.module_from_spec(_spec)
sys.modules["hw06_reconcile"] = hw06  # must be registered before exec (its @dataclass looks itself up)
_spec.loader.exec_module(hw06)  # HW6 helpers: divide (DAX DIVIDE), to_number (Power BI value parser), tolerances

divide, to_number = hw06.divide, hw06.to_number
CURRENCY_TOL, RATIO_TOL = hw06.CURRENCY_TOL, hw06.RATIO_TOL

KIND = {
    "Ending AUM": "currency", "Ending AUM LY": "currency", "Net Flows": "currency", "Market Change": "currency",
    "AUM Change": "currency", "Ending Clients": "currency", "Avg AUM per Client": "currency",
    "AUM YoY %": "ratio", "Organic Growth Rate": "ratio", "Net Flows Share of Growth": "ratio",
    "Fee Yield (bps)": "ratio", "AUM-Weighted Alpha": "ratio", "Alpha Signal": "text",
}


# ---- Data with both model relationships used by the report (tier via client_id, region via advisor_id) ----
def load():
    snap = pd.read_csv(DATA / "fact_portfolio_snapshot.csv", parse_dates=["snapshot_date"])
    fees = pd.read_csv(DATA / "fact_fees.csv", parse_dates=["fee_date"])
    txn = pd.read_csv(DATA / "fact_transactions.csv", parse_dates=["txn_date"])
    client = pd.read_csv(DATA / "dim_client.csv")
    advisor = pd.read_csv(DATA / "dim_advisor.csv")
    date = pd.read_csv(DATA / "dim_date.csv", parse_dates=["date"])
    tier = client.set_index("client_id")["client_tier"]
    region = advisor.set_index("advisor_id")["region"]
    for df in (snap, fees, txn):
        df["client_tier"] = df["client_id"].map(tier)
        df["region"] = df["advisor_id"].map(region)
    # Same label as the calculated column dim_client[Client] in hw07.pbix.
    client["Client"] = client["first_name"] + " " + client["last_name"] + " (" + client["client_id"].astype(str) + ")"
    return snap, fees, txn, client, date


SNAP, FEES, TXN, CLIENT, DATE = load()
CAL_MIN, CAL_MAX = DATE["date"].min(), DATE["date"].max()


@dataclass(frozen=True)
class Ctx:
    """The rows of dim_date, dim_client and dim_advisor a visual's filter context leaves visible."""
    start: pd.Timestamp
    end: pd.Timestamp
    tier: str | None = None
    region: str | None = None
    client_id: int | None = None

    def last_year(self) -> "Ctx":  # SAMEPERIODLASTYEAR, clipped to dim_date
        return replace(self, start=max(self.start - pd.DateOffset(years=1), CAL_MIN),
                       end=min(self.end - pd.DateOffset(years=1), CAL_MAX))


def year_ctx(y, **kw):
    return Ctx(pd.Timestamp(y, 1, 1), pd.Timestamp(y, 12, 31), **kw)


def rows(df, date_col, ctx):
    m = df[date_col].between(ctx.start, ctx.end)
    if ctx.tier is not None:
        m &= df["client_tier"] == ctx.tier
    if ctx.region is not None:
        m &= df["region"] == ctx.region
    if ctx.client_id is not None:
        m &= df["client_id"] == ctx.client_id
    return df[m]


def last_snapshot(s):
    return s[s["snapshot_date"] == s["snapshot_date"].max()] if len(s) else s


# ---- pandas twins of the DAX measures in dashboard/measures_to_add.dax ----------------------------
def ending_aum(c):
    s = last_snapshot(rows(SNAP, "snapshot_date", c))
    return s["aum"].sum() if len(s) else np.nan


def ending_aum_ly(c):
    return ending_aum(c.last_year())


def aum_change(c):  # IF(ISBLANK([Ending AUM LY]), BLANK(), [Ending AUM] - [Ending AUM LY])
    ly = ending_aum_ly(c)
    if pd.isna(ly):
        return np.nan
    e = ending_aum(c)
    return (0 if pd.isna(e) else e) - ly


def aum_yoy(c):
    ly = ending_aum_ly(c)
    e = ending_aum(c)
    return divide((0 if pd.isna(e) else e) - ly, ly) if not pd.isna(ly) else np.nan


def net_flows(c):  # [Deposit] - [Withdraws]
    t = rows(TXN, "txn_date", c)
    dep = t.loc[t.txn_type == "Deposit", "amount"]
    wd = t.loc[t.txn_type == "Withdrawal", "amount"]
    if dep.empty and wd.empty:
        return np.nan
    return dep.sum() - wd.sum()


def market_change(c):  # IF(ISBLANK(LY), BLANK(), (Ending AUM - LY) - Net Flows)
    ch = aum_change(c)
    if pd.isna(ch):
        return np.nan
    nf = net_flows(c)
    return ch - (0 if pd.isna(nf) else nf)


def organic_growth(c):
    return divide(net_flows(c), ending_aum_ly(c))


def net_flows_share(c):
    return divide(net_flows(c), aum_change(c))


def ending_clients(c):
    s = last_snapshot(rows(SNAP, "snapshot_date", c))
    return s["client_id"].nunique() if len(s) else np.nan


def avg_aum_per_client(c):
    return divide(ending_aum(c), ending_clients(c))


def fee_yield_bps(c):
    f = rows(FEES, "fee_date", c)["amount"]
    a = rows(SNAP, "snapshot_date", c)["aum"]
    return divide(f.sum() * 12 * 10000 if len(f) else np.nan, a.sum() if len(a) else np.nan)


def weighted_alpha(c):
    s = last_snapshot(rows(SNAP, "snapshot_date", c))  # last date found BEFORE dropping suspect rows
    s = s[s["is_return_suspect"] == 0]
    return divide((s["aum"] * s["active_alpha_ytd"]).sum(), s["aum"].sum()) if len(s) else np.nan


def alpha_signal(c):
    a = weighted_alpha(c)
    if pd.isna(a):
        return ""
    return "Outperforming" if a >= 0.02 else "Lagging" if a <= -0.02 else "In line"


MEASURES = {
    "Ending AUM": ending_aum, "Ending AUM LY": ending_aum_ly, "AUM YoY %": aum_yoy, "Net Flows": net_flows,
    "Market Change": market_change, "AUM Change": aum_change, "Organic Growth Rate": organic_growth,
    "Net Flows Share of Growth": net_flows_share, "Ending Clients": ending_clients,
    "Avg AUM per Client": avg_aum_per_client, "Fee Yield (bps)": fee_yield_bps,
    "AUM-Weighted Alpha": weighted_alpha, "Alpha Signal": alpha_signal,
}

# ---- Every number shown on the two pages, as (slice label, DAX filters, pandas Ctx, measures) -------------
TIERS = ["HNW", "Retail", "UHNW"]
REGIONS = ["Mid-Atlantic", "Midwest", "Northeast", "Southeast", "West"]
PAGE1_KPIS = ["Ending AUM", "Ending AUM LY", "AUM YoY %", "Net Flows", "Market Change", "AUM Change", "Organic Growth Rate"]
TIER_BARS = ["Net Flows", "Market Change", "AUM Change", "AUM YoY %", "Organic Growth Rate", "Net Flows Share of Growth"]
REGION_BARS = ["Net Flows", "Market Change", "AUM Change"]
PAGE2_KPIS = ["Ending AUM", "Ending Clients", "Avg AUM per Client", "Fee Yield (bps)", "AUM-Weighted Alpha", "Alpha Signal"]
TOP10_COLS = ["Ending AUM", "AUM YoY %", "AUM-Weighted Alpha"]
TOP10_TIER = "UHNW"  # the tier shown in dashboard/page2.png


def slices():
    """(label, dax_filters, ctx, measures). Years 2022 and 2020 test the negative and no-prior-year cases."""
    for y in (2024, 2022, 2020):
        yield f"Page 1 | Firm {y}", [f"TREATAS ( {{ {y} }}, dim_date[year] )"], year_ctx(y), PAGE1_KPIS
    for t in TIERS:
        f = ["TREATAS ( { 2024 }, dim_date[year] )", f'TREATAS ( {{ "{t}" }}, dim_client[client_tier] )']
        yield f"Page 1 tier bar | {t} 2024", f, year_ctx(2024, tier=t), TIER_BARS
        yield f"Page 2 KPI | {t} 2024", f, year_ctx(2024, tier=t), PAGE2_KPIS
    for r in REGIONS:
        f = ["TREATAS ( { 2024 }, dim_date[year] )", f'TREATAS ( {{ "{r}" }}, dim_advisor[region] )']
        yield f"Page 1 region bar | {r} 2024", f, year_ctx(2024, region=r), REGION_BARS


def top10_clients(tier=TOP10_TIER, year=2024):
    """TOPN(10, VALUES(dim_client[Client]), [Ending AUM], DESC) inside the tier and year filter."""
    ctx = year_ctx(year, tier=tier)
    s = rows(SNAP, "snapshot_date", ctx)
    last = s.groupby("client_id")["snapshot_date"].transform("max")  # each client's own last date (context transition)
    per = s[s["snapshot_date"] == last].groupby("client_id")["aum"].sum()
    cutoff = per.sort_values(ascending=False).iloc[9]
    ids = per[per >= cutoff].index  # TOPN keeps ties at the 10th value
    return CLIENT.set_index("client_id").loc[ids, "Client"]


def pandas_values():
    out = []
    for label, _, ctx, names in slices():
        for m in names:
            v = MEASURES[m](ctx)
            out.append({"slice": label, "measure": m, "value": np.nan if m == "Alpha Signal" else v,
                        "text": v if m == "Alpha Signal" else ""})
    for cid, name in top10_clients().items():
        ctx = year_ctx(2024, tier=TOP10_TIER, client_id=cid)
        for m in TOP10_COLS:
            out.append({"slice": f"Page 2 top 10 | {TOP10_TIER} 2024 | {name}", "measure": m,
                        "value": MEASURES[m](ctx), "text": ""})
    return pd.DataFrame(out)


# ---- The DAX query that exports the same rows from Power BI -----------------------------------------
def dax_query() -> str:
    parts = []
    for label, filters, _, names in slices():
        for m in names:
            calc = f"CALCULATE ( [{m}], {', '.join(filters)} )"
            if m == "Alpha Signal":
                parts.append(f'ROW ( "slice", "{label}", "measure", "{m}", "value", BLANK (), "text", {calc} )')
            else:
                parts.append(f'ROW ( "slice", "{label}", "measure", "{m}", "value", {calc}, "text", "" )')
    for m in TOP10_COLS:
        parts.append(
            "SELECTCOLUMNS (\n"
            "        CALCULATETABLE (\n"
            f'            ADDCOLUMNS ( TOPN ( 10, VALUES ( dim_client[Client] ), [Ending AUM], DESC ), "@v", [{m}] ),\n'
            f'            TREATAS ( {{ 2024 }}, dim_date[year] ), TREATAS ( {{ "{TOP10_TIER}" }}, dim_client[client_tier] )\n'
            "        ),\n"
            f'        "slice", "Page 2 top 10 | {TOP10_TIER} 2024 | " & dim_client[Client], "measure", "{m}", "value", [@v], "text", ""\n'
            "    )")
    body = ",\n    ".join(parts)
    return ("// HW7 Part D - run in Power BI DAX query view (left sidebar, DAX icon), then copy the result grid\n"
            "// into reports/powerbi_values.csv (keep the header row: slice, measure, value, text).\n"
            "// Generated by: python scripts/01_reconcile_kpis.py --dax\n"
            f"EVALUATE\nUNION (\n    {body}\n)\nORDER BY [slice], [measure]\n")


# ---- Compare -----------------------------------------------------------------------------------------
def compare(pbi, pdv):
    df = pdv.merge(pbi, on=["slice", "measure"], how="outer", suffixes=("_pandas", "_pbi"), indicator="side")
    recs = []
    for r in df.itertuples(index=False):
        kind = KIND.get(r.measure, "currency")
        if r.side != "both":  # row exists on only one side
            recs.append((r.slice, r.measure, r.value_pbi, r.value_pandas, np.nan, False))
            continue
        if kind == "text":
            a, b = str(r.text_pbi or "").strip(), str(r.text_pandas or "").strip()
            recs.append((r.slice, r.measure, a, b, np.nan, a == b))
            continue
        try:
            a = to_number(r.value_pbi)
        except ValueError:
            recs.append((r.slice, r.measure, r.value_pbi, r.value_pandas, np.nan, False))
            continue
        b = r.value_pandas
        if pd.isna(a) and pd.isna(b):  # both BLANK, e.g. Market Change 2020
            recs.append((r.slice, r.measure, a, b, 0.0, True))
            continue
        diff = abs(a - b) if not (pd.isna(a) or pd.isna(b)) else np.nan
        tol = CURRENCY_TOL if kind == "currency" else RATIO_TOL
        recs.append((r.slice, r.measure, a, b, diff, bool(diff <= tol) if not pd.isna(diff) else False))
    return pd.DataFrame(recs, columns=["slice", "measure", "powerbi_value", "pandas_value", "abs_diff", "match"])


def read_powerbi(path):
    pbi = pd.read_csv(path, sep=None, engine="python", dtype=str, keep_default_na=False, encoding="utf-8-sig")
    pbi.columns = [c.strip().strip("﻿").strip("[]").lower() for c in pbi.columns]
    missing = {"slice", "measure", "value"} - set(pbi.columns)
    if missing:
        sys.exit(f"{path.name} is missing columns {sorted(missing)}")
    if "text" not in pbi.columns:
        pbi["text"] = ""
    pbi = pbi[pbi["measure"].str.strip().str.lower() != "measure"][["slice", "measure", "value", "text"]]
    for c in pbi.columns:
        pbi[c] = pbi[c].str.strip()
    dupes = pbi[pbi.duplicated(["slice", "measure"], keep=False)]
    if not dupes.empty:
        sys.exit("Duplicate slice/measure rows in powerbi_values.csv:\n" + dupes.to_string(index=False))
    return pbi


def extract_check(pbi):
    """data/growth_extract.csv 2024 totals vs the Power BI firm values (Page 1 | Firm 2024)."""
    ext = pd.read_csv(ROOT / "data" / "growth_extract.csv")
    y = ext[ext["year"] == 2024]
    firm = pbi[pbi["slice"] == "Page 1 | Firm 2024"].set_index("measure")["value"]
    recs = []
    for col, m in [("ending_aum", "Ending AUM"), ("ending_aum_ly", "Ending AUM LY"),
                   ("net_flows", "Net Flows"), ("market_change", "Market Change")]:
        e = y[col].sum(min_count=1)
        p = to_number(firm.get(m, np.nan))
        d = abs(e - p) if not pd.isna(p) else np.nan
        recs.append((col, m, e, p, d, bool(d <= CURRENCY_TOL) if not pd.isna(d) else False))
    return pd.DataFrame(recs, columns=["extract_column", "powerbi_measure", "extract_2024_total", "powerbi_value",
                                       "abs_diff", "match"])


def main():
    REPORTS.mkdir(exist_ok=True)
    if "--dax" in sys.argv:
        (ROOT / "dashboard" / "export_kpis.dax").write_text(dax_query(), encoding="utf-8")
        print("wrote dashboard/export_kpis.dax")
    pdv = pandas_values()
    pdv.to_csv(REPORTS / "pandas_values.csv", index=False)
    print(f"pandas: {len(pdv)} values -> reports/pandas_values.csv")

    path = REPORTS / "powerbi_values.csv"
    if not path.exists():
        sys.exit("reports/powerbi_values.csv not found. Run dashboard/export_kpis.dax in DAX query view, paste the "
                 "result into that file, then run this script again.")
    pbi = read_powerbi(path)
    rec = compare(pbi, pdv)
    rec.to_csv(REPORTS / "reconciliation.csv", index=False)
    ext = extract_check(pbi)
    ext.to_csv(REPORTS / "extract_check.csv", index=False)

    n, ok = len(rec), int(rec["match"].sum())
    print(f"reconciliation: {n} rows, {ok} match, {n - ok} mismatch -> reports/reconciliation.csv")
    print(f"extract check: {int(ext['match'].sum())}/{len(ext)} match -> reports/extract_check.csv")
    if ok < n or not ext["match"].all():
        print(rec[~rec["match"]].to_string(index=False))
        print(ext.to_string(index=False))
        sys.exit(1)


if __name__ == "__main__":
    main()
