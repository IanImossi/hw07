# HW7: Where Did 2024 Growth Come From? A Two-Page Wildcat Dashboard

A two-page Power BI report that answers the managing director's question: did 2024 AUM growth come from markets or new money, and which client segments and regions drove it? Every number is verified against pandas.

**Status:** Parts A–F complete; Part D reconciles 102/102. Remaining fixes are listed under *Open items* at the bottom.

## Structure

```
hw07/
├── README.md                          this file (script reviews, extract check, filter audit)
├── HW07_Dashboard_Growth_Drivers.md   assignment directions
├── design_plan.md                     Part A (sections 1–6)
├── executive_summary.md               Part F (summary + number audit)
├── design/
│   ├── wireframe_page1.png
│   ├── wireframe_page2.png
│   └── prototypes/                    Claude's 4 options for the flows-vs-market split
├── scripts/
│   ├── 00_make_extract.py             builds data/growth_extract.csv from the clean CSVs
│   └── 01_reconcile_kpis.py           Part D: pandas vs Power BI for every number on both pages
├── data/
│   ├── growth_extract.csv             75 rows: year × client tier × region
│   └── README.md                      column definitions; balance vs. flow
├── dashboard/
│   ├── hw07.pbix                      the two-page report (saved on Page 1, year 2024)
│   ├── page1.png, page2.png           screenshots (page 2 = drill-through on UHNW, 2024)
│   ├── measures_to_add.dax            every measure added to ICE12.pbix
│   └── export_kpis.dax                DAX query that exports every dashboard number
├── reports/
│   ├── pandas_values.csv              102 values computed in pandas
│   ├── powerbi_values.csv             the same 102 values exported from Power BI
│   ├── reconciliation.csv             side-by-side comparison, match = True/False
│   └── extract_check.csv              growth_extract.csv 2024 totals vs Power BI
└── claude/
    ├── design_critique.md             Part E log
    ├── before.png
    └── after.png
```

## How to run

Requires Python 3 with `pandas` and `numpy`. Both scripts expect the Assignment 6 folder next to this one (`../hw06/`). They read the clean CSVs in `../hw06/Wildcat Capital Clean/`, and `01_reconcile_kpis.py` also imports `../hw06/scripts/01_reconcile_measures.py`. If either is somewhere else, set `WILDCAT_DATA` or `HW06_SCRIPT`.

```bash
cd hw07
python scripts/00_make_extract.py     # -> data/growth_extract.csv (75 rows)
python scripts/01_reconcile_kpis.py   # -> reports/pandas_values.csv, then reconciliation.csv + extract_check.csv
```

**Getting the Power BI side (`reports/powerbi_values.csv`):**
1. Open `dashboard/hw07.pbix`, go to **DAX query view** (left sidebar), paste in `dashboard/export_kpis.dax`, and click **Run**.
2. Copy the result grid (**Copy** above the results) and paste it into `reports/powerbi_values.csv`, keeping the header row (`slice, measure, value, text`). Tab-separated paste is fine.
3. Run `python scripts/01_reconcile_kpis.py`. It exits with an error and prints any mismatches.

`python scripts/01_reconcile_kpis.py --dax` regenerates `export_kpis.dax` from the same slice list the pandas side uses, so the two can't drift apart.

## Review of `scripts/00_make_extract.py`

I asked Claude to review the extract script before committing it. *(This review was run in a Claude session working on the files directly, not in Claude Code inside VS Code. If your instructor wants the Claude Code review itself, run Claude Code in VS Code with "Review scripts/00_make_extract.py for correctness against data/README.md and the Power BI model" and update this table.)*

After the fixes, I re-ran the script. It still writes 75 rows, and the 2024 firm totals are unchanged.

| # | Flagged | Why it matters | What I did |
|---|---|---|---|
| 1 | **`market_change` was calculated before rounding.** The first draft computed `market_change` from full-precision values, then rounded every column to cents on write. | In the saved CSV, `ending_aum − ending_aum_ly − net_flows` could differ from `market_change` by a cent. That's enough to fail an exact check in Part D for no real reason. | **Fixed.** Inputs are rounded to cents first, and `market_change` is calculated from the rounded values. Checked: the identity holds on all 60 non-blank rows (largest difference 4e-7, float noise). |
| 2 | **pandas sums blanks as 0.** The 2024 total printed by the script used `.sum()`. Run on 2020, `market_change` would print $0, not blank. | Anyone summing the CSV in pandas would get a false "$0 market change in 2020". | **Fixed** in the script (`sum(min_count=1)`). Added a warning to `data/README.md`. |
| 3 | **Missing transactions become 0 silently.** `net_flows.fillna(0)` turns "no deposits or withdrawals" into $0, while Power BI shows BLANK. | It could hide a broken join. | **Partly fixed.** The script now prints how many combinations had no flows (currently **0**, so no effect). It keeps the 0 because a segment with no flows did have $0 of net new money. |
| 4 | **December is hard-coded.** If a tier × region had no December snapshot, Power BI's `LASTNONBLANK` would fall back to November, but the extract would show blank. | The extract and Power BI could disagree for that row. | **Kept**, because the assignment defines `ending_aum` as the December snapshot. The script warns if any `ending_aum` is blank (currently **none**). |
| 5 | **Which `advisor_id` sets the region?** Both `dim_client` and every fact table have an `advisor_id`. The model filters through the fact table's `advisor_id`. | If a client changed advisors, the two choices would assign AUM to different regions. | **Checked.** The script uses the fact row's `advisor_id` (the model's relationship). In this data the two agree on all 129,547 snapshot rows and all 298,572 transactions, so the choice doesn't change any number. `validate="many_to_one"` also stops the script if a duplicate dimension key would double-count AUM. |

## Part B/C build notes

- **KPI "cards" are single-row tables.** The Card visual wouldn't render in Apporto: the table visual showed the number, the card stayed blank. So each KPI is a one-row table with no gridlines. The Ending AUM table carries AUM YoY % ("vs prior year") as its comparison.
- **AUM-Weighted Alpha** in `ICE12.pbix` weighted every snapshot and kept suspect returns. It was replaced with the HW6 version (last snapshot, suspect rows excluded), the one that reconciled in HW6.
- **Market Change and AUM Change return BLANK when there's no prior year.** Testing 2020 showed the first version reporting the whole $8.08B balance as market change (details in `design_plan.md` section 6).
- **The waterfall uses a disconnected helper table** `Growth Component` (Net Flows, Market Change) and the measure `Growth Component Value`. Its title is bound to `Growth Title (Claude draft)` with fx.
- **Top-10 table client names include the client ID**, e.g. "Amy Brooks (469)". Two different UHNW clients are both named Amy Brooks (IDs 469 and 1768), and a Top N filter on the bare name merged them and showed 11 rows.

## Part D: Verification

### Review of `scripts/01_reconcile_kpis.py`
*(Claude reviewed this script in the same working session that wrote it, not in Claude Code inside VS Code. If Claude Code is required, run it on this file and update the table.)*

| # | Flagged | What I did |
|---|---|---|
| 1 | **Importing the HW6 script crashed** (`AttributeError` inside `@dataclass`). `importlib` ran the module before registering it in `sys.modules`, and the HW6 `Ctx` dataclass looks its own module up while being created. | **Fixed.** The module is now registered in `sys.modules` before `exec_module`. Re-ran: 102 pandas values written. |
| 2 | **Could the labels drift?** If the Power BI query and the pandas side were written separately, a typo in a slice label would turn a real match into a "missing" row. | **Fixed by design.** `--dax` writes `export_kpis.dax` from the same `slices()` list that the pandas side loops over. Rows present on only one side are reported as mismatches, never silently dropped. |
| 3 | **Do blanks match?** 2020 has no prior year, so Market Change, AUM Change, YoY and Organic Growth are BLANK in Power BI. A naive comparison would call NaN vs NaN a mismatch, or treat a blank as 0 and hide the 2020 bug. | **Kept explicit.** Both-blank counts as a match. Blank on one side only is a mismatch, so the old 2020 bug ($8.08B "market change") would fail here. |
| 4 | **Top-10 ties.** DAX `TOPN` keeps every row tied with the 10th value, so the table could show more than 10 rows. | **Mirrored.** pandas keeps every client ≥ the 10th-largest balance, as in HW6. |
| 5 | **Does the comparison catch a wrong value?** | **Tested** with a simulated Power BI file containing one deliberately wrong value (+$5 on firm Ending AUM). The script reported 101/102 matches, printed the bad row, failed the extract check on Ending AUM, and exited with an error. The test file was deleted afterwards. |

### What is reconciled (102 values)
Every number a reader can see on the two pages, with Page 1 at its saved state (year 2024, risk profile All) and Page 2 drilled through on UHNW:

| Slice | Measures |
|---|---|
| Page 1 \| Firm 2024 (also 2022 and 2020, to test the negative and no-prior-year cases) | Ending AUM, Ending AUM LY, AUM YoY %, Net Flows, Market Change, AUM Change (waterfall total), Organic Growth Rate |
| Page 1 tier bar \| HNW / Retail / UHNW 2024 | Net Flows, Market Change, AUM Change (bar total), plus the tooltip measures AUM YoY %, Organic Growth Rate, Net Flows Share of Growth |
| Page 1 region bar \| each of 5 regions, 2024 | Net Flows, Market Change, AUM Change |
| Page 2 KPI \| HNW / Retail / UHNW 2024 | Ending AUM, Ending Clients, Avg AUM per Client, Fee Yield (bps), AUM-Weighted Alpha, Alpha Signal (text) |
| Page 2 top 10 \| UHNW 2024 \| each client | Ending AUM, AUM YoY %, AUM-Weighted Alpha |

**Tolerances:** currency within $0.01; ratios within 0.0001; text must match exactly (the HW6 rules).

**Result** (Power BI export from `hw07.pbix`, run 2 Dec 2026):

```
pandas: 102 values -> reports/pandas_values.csv
reconciliation: 102 rows, 102 match, 0 mismatch -> reports/reconciliation.csv
extract check: 4/4 match -> reports/extract_check.csv
```

All 102 values match. The largest difference is $0.0000095, floating-point noise far inside the $0.01 tolerance. This includes the blank 2020 values, which are blank on both sides, and the three Alpha Signal labels.

### Extract check
`reports/extract_check.csv` compares the 2024 totals in `data/growth_extract.csv` with the Power BI firm values. **All 4 match:**

| Extract column (2024 total) | Extract | Power BI measure | Power BI | Difference |
|---|---:|---|---:|---:|
| ending_aum | 12,729,572,078.86 | Ending AUM | 12,729,572,078.86 | 0.000004 |
| ending_aum_ly | 10,644,971,737.00 | Ending AUM LY | 10,644,971,737.00 | 0.000006 |
| net_flows | 77,513,055.26 | Net Flows | 77,513,055.26 | 0.00000001 |
| market_change | 2,007,087,286.60 | Market Change | 2,007,087,286.60 | 0.000009 |

**How a pandas mistake would show up:** if the extract had summed balances across months or years instead of taking the December snapshot, `ending_aum` would come out tens of times too large (the HW6 "naive SUM" gave $566.7B instead of $12.73B). That row of `extract_check.csv` would fail, and the waterfall's Total would no longer equal `ending_aum − ending_aum_ly`. If withdrawals were added instead of subtracted, `net_flows` and `market_change` would fail together, by the same amount in opposite directions.

### Filter audit
Read from the saved `hw07.pbix` (report definition), so it reflects the file as delivered:

| Level | Where | Filter / interaction | Effect |
|---|---|---|---|
| Report | all pages | **none** | — |
| Page | Page 1 | **none** (filtering comes only from the slicers) | — |
| Slicer | Page 1 | `dim_date[year]`, dropdown, single select, **saved = 2024** | every Page 1 visual shows 2024; carried into Page 2 by drill-through |
| Slicer | Page 1 | `dim_client[risk_profile]`, dropdown, **saved = All** | no effect in the saved view |
| Page (drill-through) | Segment Detail | `dim_client[client_tier]` (saved = UHNW); **Keep all filters = On**; page hidden | Page 2 shows one tier plus the year and risk profile from Page 1 |
| Visual | Page 2 top-10 table | **Top N = 10 on `dim_client[Client]` by `[Ending AUM]`** | only the 10 largest clients in the drilled tier |
| Interaction | tier bar → region bar | **Filter** (changed from Highlight) | clicking a tier redraws the region bars for that tier |
| Interaction | region bar → tier bar | **Filter** (changed from Highlight) | clicking a region redraws the tier bars for that region |
| Interaction | waterfall → region bar | **Filter** | no visible effect: the waterfall's categories come from the disconnected `Growth Component` table |
| Interaction | all others | default | cards and the waterfall filter when a bar is clicked |

No hidden page-level or visual-level filters change the saved numbers. The only visual-level filter is the Top N on Page 2, and it is in the reconciliation.

## Open items before submitting
- [ ] Add alt text to the 10 tables, slicers, text box and button (the 5 charts are done).
- [ ] Page 1: set the canvas to 16:9 (1280 × 720) and rearrange.
- [ ] Page 2 polish: lighter data bars, totals off, subtitle header off.
- [ ] Retake `dashboard/page1.png`, `page2.png` and `claude/after.png` after the fixes.
- [ ] Rewrite `executive_summary.md` in your own words.
