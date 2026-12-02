# HW7: Where Did 2024 Growth Come From? A Two-Page Wildcat Dashboard

A two-page Power BI report that answers the managing director's question: did 2024 AUM growth come from markets or new money, and which client segments and regions drove it? Every number is verified against pandas.

**Status:** Part A complete. Parts B–F to do.

## Structure

```
hw07/
├── README.md                          this file
├── HW07_Dashboard_Growth_Drivers.md   assignment directions
├── design_plan.md                     Part A (section 6 is finished after Page 1 is built)
├── design/
│   ├── wireframe_page1.png
│   ├── wireframe_page2.png
│   └── prototypes/                    Claude's 4 options for the flows-vs-market split
├── scripts/
│   ├── 00_make_extract.py             builds data/growth_extract.csv from the clean CSVs
│   └── 01_reconcile_kpis.py           (Part D, to do)
├── data/
│   ├── growth_extract.csv             75 rows: year × client tier × region
│   └── README.md                      column definitions; balance vs. flow
├── dashboard/
│   ├── measures_to_add.dax            every measure to add to ICE12.pbix
│   └── hw07.pbix, page1.png, page2.png   (Parts B–C, to do)
├── reports/                           (Part D, to do)
├── claude/                            (Part E, to do)
└── executive_summary.md               (Part F, to do)
```

## How to run

Requires Python 3 with `pandas` and `numpy` (`pip install pandas numpy`). The script reads the same clean CSVs as Assignment 6, from `../hw06/Wildcat Capital Clean/`. If they're somewhere else, set `WILDCAT_DATA` to that folder.

```bash
cd hw07
python scripts/00_make_extract.py
# 75 rows -> data/growth_extract.csv
# 2024 firm totals: ending_aum=12,729,572,078.86  ending_aum_ly=10,644,971,737.00  net_flows=77,513,055.26  market_change=2,007,087,286.60
```

On Windows PowerShell, to point the script at another folder:

```powershell
$env:WILDCAT_DATA = "C:\path\to\Wildcat Capital Clean"
```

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

## Notes for Parts B–D

- **Building in Power BI:** start from `ICE12.pbix`, add the measures in `dashboard/measures_to_add.dax`, and save the file as `dashboard/hw07.pbix`.
- **AUM-Weighted Alpha:** `ICE12.pbix` has an older version that weights every snapshot and keeps suspect returns. The `.dax` file replaces it with the HW6 version that reconciled.
- **Still to add:** Claude Code findings for `01_reconcile_kpis.py`, the extract check, and the filter audit (Part D).
