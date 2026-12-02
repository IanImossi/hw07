"""
HW7 Part A.5 - Build data/growth_extract.csv for prototyping the flows-vs-market split.

Run from the hw07 folder (or anywhere):
    python scripts/00_make_extract.py

Input
    The same clean CSVs that the Assignment 6 script (hw06/scripts/01_reconcile_measures.py) reads:
    ../hw06/Wildcat Capital Clean/*.csv
    Set the WILDCAT_DATA environment variable to point somewhere else.
    Nothing here reads from Power BI.

Output
    data/growth_extract.csv, one row per year x client tier x region (5 x 3 x 5 = 75 rows):
        year, client_tier, region, ending_aum, ending_aum_ly, net_flows, market_change

Model relationships recreated by hand (same as ICE12.pbix / hw07.pbix):
    fact_*[client_id]  -> dim_client[client_id]   (client_tier)
    fact_*[advisor_id] -> dim_advisor[advisor_id] (region)
    fact_portfolio_snapshot[snapshot_date] -> dim_date[date]
    fact_transactions[txn_date]            -> dim_date[date]
So each client's AUM and flows are assigned to the region of the advisor on that fact row,
exactly as a dim_advisor[region] filter does in Power BI.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("WILDCAT_DATA", ROOT.parent / "hw06" / "Wildcat Capital Clean"))
OUT = ROOT / "data" / "growth_extract.csv"

KEYS = ["year", "client_tier", "region"]


def load():
    need = ["fact_portfolio_snapshot.csv", "fact_transactions.csv", "dim_client.csv", "dim_advisor.csv", "dim_date.csv"]
    missing = [f for f in need if not (DATA / f).exists()]
    if missing:
        sys.exit(f"Source CSVs not found in {DATA}: {missing}. Set WILDCAT_DATA to the folder with the clean CSVs.")
    snap = pd.read_csv(DATA / "fact_portfolio_snapshot.csv", parse_dates=["snapshot_date"])
    txn = pd.read_csv(DATA / "fact_transactions.csv", parse_dates=["txn_date"])
    client = pd.read_csv(DATA / "dim_client.csv")
    advisor = pd.read_csv(DATA / "dim_advisor.csv")
    date = pd.read_csv(DATA / "dim_date.csv", parse_dates=["date"])
    return snap, txn, client, advisor, date


def attach_dims(df: pd.DataFrame, client: pd.DataFrame, advisor: pd.DataFrame) -> pd.DataFrame:
    """Add client_tier (via client_id) and region (via the fact row's advisor_id), like the model's relationships.
    validate='many_to_one' fails loudly if a dimension key is duplicated (which would double-count AUM)."""
    out = df.merge(client[["client_id", "client_tier"]], on="client_id", how="left", validate="many_to_one")
    out = out.merge(advisor[["advisor_id", "region"]], on="advisor_id", how="left", validate="many_to_one")
    unmatched = out["client_tier"].isna().sum() + out["region"].isna().sum()
    if unmatched:
        # In Power BI these rows would fall under a (Blank) tier/region; stop rather than silently drop them.
        sys.exit(f"{unmatched} fact rows have no matching dim_client or dim_advisor row.")
    return out


def main():
    snap, txn, client, advisor, date = load()
    snap = attach_dims(snap, client, advisor)
    txn = attach_dims(txn, client, advisor)

    # Year comes from the date column that joins to dim_date, as a dim_date[year] filter would.
    snap["year"] = snap["snapshot_date"].dt.year
    txn["year"] = txn["txn_date"].dt.year

    # Full 75-row grid: every year in dim_date x every tier x every region, so empty combinations still appear.
    years = sorted(date["year"].unique())
    grid = pd.MultiIndex.from_product(
        [years, sorted(client["client_tier"].unique()), sorted(advisor["region"].unique())], names=KEYS
    ).to_frame(index=False)

    # ending_aum: BALANCE on the December month-end snapshot of each year.
    # Snapshots are dated the 1st of each month, so "December" is the row dated YYYY-12-01.
    dec = snap[snap["snapshot_date"].dt.month == 12]
    ending = dec.groupby(KEYS, as_index=False)["aum"].sum().rename(columns={"aum": "ending_aum"})

    # net_flows: FLOW summed over the calendar year. Same definition as the Net Flows measure:
    # [Deposit] - [Withdraws] = SUM(amount | Deposit) - SUM(amount | Withdrawal).
    # Withdrawal amounts are stored as positive numbers, so they are subtracted.
    t = txn[txn["txn_type"].isin(["Deposit", "Withdrawal"])].copy()
    t["signed"] = np.where(t["txn_type"] == "Deposit", t["amount"], -t["amount"])
    flows = t.groupby(KEYS, as_index=False)["signed"].sum().rename(columns={"signed": "net_flows"})

    out = grid.merge(ending, on=KEYS, how="left").merge(flows, on=KEYS, how="left")

    # ending_aum_ly: the same balance one year earlier (same tier and region). Blank for the first year.
    prior = ending.assign(year=ending["year"] + 1).rename(columns={"ending_aum": "ending_aum_ly"})
    out = out.merge(prior, on=KEYS, how="left")
    out.loc[out["year"] == years[0], "ending_aum_ly"] = np.nan  # explicit: the first year has no prior year

    # A combination with no transactions has 0 net flows in this extract (Power BI would show blank).
    empty_flows = out["net_flows"].isna().sum()
    if empty_flows:
        print(f"NOTE: {empty_flows} combinations have no deposits or withdrawals; net_flows set to 0.")
    out["net_flows"] = out["net_flows"].fillna(0.0)

    # Round the inputs to cents first, then derive market_change from the rounded values,
    # so ending_aum - ending_aum_ly - net_flows == market_change exactly in the saved CSV.
    for col in ["ending_aum", "ending_aum_ly", "net_flows"]:
        out[col] = out[col].round(2)

    # market_change = ending_aum - ending_aum_ly - net_flows (blank when ending_aum_ly is blank).
    out["market_change"] = (out["ending_aum"] - out["ending_aum_ly"] - out["net_flows"]).round(2)

    out = out[["year", "client_tier", "region", "ending_aum", "ending_aum_ly", "net_flows", "market_change"]]
    out = out.sort_values(KEYS).reset_index(drop=True)

    assert len(out) == len(years) * client["client_tier"].nunique() * advisor["region"].nunique()
    if out["ending_aum"].isna().any():
        print("WARNING: some combinations have no December snapshot:")
        print(out[out["ending_aum"].isna()].to_string(index=False))

    OUT.parent.mkdir(exist_ok=True)
    out.to_csv(OUT, index=False)
    print(f"{len(out)} rows -> {OUT.relative_to(ROOT)}")

    # Sanity check printed for the README: 2024 firm totals (sum across tier x region within ONE year only).
    y = out[out["year"] == years[-1]]
    # min_count=1 keeps an all-blank column blank instead of turning it into 0 (pandas' default).
    tot = {c: y[c].sum(min_count=1) for c in ["ending_aum", "ending_aum_ly", "net_flows", "market_change"]}
    print(f"{years[-1]} firm totals: " + "  ".join(f"{k}={v:,.2f}" for k, v in tot.items()))


if __name__ == "__main__":
    main()
