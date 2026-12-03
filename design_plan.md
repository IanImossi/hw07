# HW7 Design Plan: Where Did 2024 Growth Come From?

## 1. Audience and question

- **Audience:** Wildcat Capital's managing director, a senior, time-poor reader who knows the business but not the data model.
- **Question:** Did 2024 AUM growth come from markets or from new money, and which client segments and regions drove it?
- **The 10-second conclusion:** AUM grew **$2.08B (+19.6%)** to **$12.73B** in 2024, and markets drove it. **Market change was $2.01B (96%)**, while **net flows added only $78M (4%)**, an organic growth rate of **0.73%**. UHNW clients and the Northeast added the most dollars. Retail is the only tier where new money is a real growth engine: about half its growth came from net flows, for organic growth of 9.9%.

*Every number above comes from `data/growth_extract.csv` (2024 rows) and matches the HW6 reconciliation for Ending AUM, Ending AUM LY, AUM YoY % and Organic Growth Rate. They will be reconciled again from Power BI in Part D.*

## 2. Wireframes

| Page | Image |
|---|---|
| Page 1: Growth Drivers | ![Page 1 wireframe](design/wireframe_page1.png) |
| Page 2: Segment Detail (drill-through) | ![Page 2 wireframe](design/wireframe_page2.png) |

Each box is labeled with its visual type, its fields and measures, and the question it answers. All measure DAX is in `dashboard/measures_to_add.dax`.

**Page 1 visuals**

| ID | Visual | Fields / measures | Question it answers |
|---|---|---|---|
| 1 | Insight title (card bound to a measure) | `[Growth Title]` | What's the answer, in one sentence? |
| S1 | Slicer (dropdown, single select) | `dim_date[year]`, saved as 2024 | Which year? |
| S2 | Slicer (dropdown, multi-select) | `dim_client[risk_profile]` | Does the story change for conservative vs. aggressive clients? |
| K1 | Card | `[Ending AUM]`, reference label `[AUM YoY %]` | How big is the book, and how much did it grow? |
| K2 | Card | `[Net Flows]` | How much new money came in? |
| K3 | Card | `[Market Change]` | How much of the change was not new money? |
| K4 | Card | `[Organic Growth Rate]` | Is new money growing the firm? |
| V1 | Waterfall | Category `'Growth Component'[Component]`, Y `[Growth Component Value]` | Was the year's growth markets or new money? |
| V2 | Stacked bar (horizontal) | Y `dim_client[client_tier]`; X `[Net Flows]`, `[Market Change]` | Which tiers drove growth, and how? |
| V3 | Stacked bar (horizontal) | Y `dim_advisor[region]`; X `[Net Flows]`, `[Market Change]` | Which regions drove growth? |
| T1 | Text box | Market Change caveat | What does "Market Change" actually include? |

**Page 2 visuals**

| ID | Visual | Fields / measures | Question it answers |
|---|---|---|---|
| B | Back button | Action: Back | How do I return to Page 1? |
| H | Card bound to a measure (subtitle) | `[Segment Subtitle]` (SELECTEDVALUE) | Which segment and year am I looking at? |
| C1–C5 | Cards | `[Ending AUM]`, `[Ending Clients]`, `[Avg AUM per Client]`, `[Fee Yield (bps)]`, `[AUM-Weighted Alpha]` with `[Alpha Signal]` as its reference label | How big, how many clients, how profitable, how well managed is this segment? |
| V4 | Line chart | X `dim_date[date]` (month); Y `[Ending AUM]`, `[Ending AUM LY]` | How did this segment's AUM move through the year, compared with last year? |
| V5 | Table (Top N = 10) | `dim_client[Client]`, `dim_advisor[region]`, `[Ending AUM]`, `[AUM YoY %]`, `[AUM-Weighted Alpha]`, `[Alpha Signal]` | Which clients move this segment? |

## 3. Visual choices (Week 11 reasoning)

For each visual, the reasoning covers the **data types** (categorical, temporal, quantitative), the **number of measures**, and the **analysis type** (KPI, comparison, composition, trend, ranking/detail).

| Visual | Data types | Measures | Analysis type | Why this visual, and why not the alternatives |
|---|---|---|---|---|
| K1–K4 cards | Quantitative only, single value | 1 each (K1 adds a comparison) | KPI | One number per question, read in about a second. AUM YoY % sits on the Ending AUM card as a reference label, so growth is read in context. Gauges were ruled out: no target is defined. |
| V1 waterfall | 1 categorical (component) + quantitative | 1 measure, split into 2 components plus a total | **Composition of a change** | A waterfall is built for "how did we get from A to B." It shows that the $2.08B total is almost all one bar. A pie can't show a change or negative parts (2022 market change was −$0.78B). Bars start at 0. |
| V2 / V3 stacked horizontal bars | 1 categorical (3 tiers, or 5 regions) + quantitative | 2 additive measures | **Comparison + composition** | Horizontal bars keep long category labels readable. Stacking works because the two parts add up exactly to AUM Change, so bar length is total growth and the colors show its source. Sorted by total change. One accent (blue) for net flows, the "new money" the MD asked about; markets are neutral gray. A clustered bar would hide the total; 100% stacked (prototype C) would hide that UHNW is 18× Retail in dollars. |
| V4 line chart | Temporal (month) + quantitative | 2 (this year, last year) | **Trend** | Lines are the standard for change over continuous time. The LY line gives the comparison without a second chart. |
| V5 table, top 10 | Categorical (client) + several quantitative and text columns | 4 measures + 1 text | **Ranking / detail** | The MD needs names and exact values, which only a table gives. Data bars make the ranking visible without a separate chart. |
| Slicers | Categorical (year, risk profile) | — | Filtering | Dropdowns save space. Year is single select because "Ending AUM LY" only makes sense for one year at a time. |

**Principles applied throughout:** insight titles, not labels (for example "UHNW added the most AUM, almost all from markets" rather than "AUM by tier"); bars sorted by value; all bars start at zero; one accent color (#1F5FAD); every other series gray (#A6A6A6); and color never the only signal (Alpha Signal is printed as text, and net flows / market change are also named in the legend and in the alt text). Currency is shown in $M/$B on the visuals and in full dollars in the alt text.

## 4. Interaction plan

- **Slicers:** `dim_date[year]` (single select, saved as **2024**) and `dim_client[risk_profile]` (multi-select, default All). Both filter every visual on Page 1 and carry into Page 2 through **Keep all filters**.
- **Edited interactions (Format → Edit interactions):**
  - V2 (tier) → V3 (region): **Filter** instead of the default highlight. Highlighting a stacked bar shades just part of each segment, which is hard to read. Filtering redraws the region bars for the selected tier.
  - V3 (region) → V2 (tier): **Filter**, for the same reason.
  - V2/V3 → V1 waterfall and K1–K4 cards: left as the default (filter), so clicking UHNW shows UHNW's split and KPIs.
  - V2/V3 → T1 caveat text box: no interaction (static text).
- **Drill-through:** Page 2 is a drill-through page on `dim_client[client_tier]`, with **Keep all filters = On**. The path is: right-click a tier bar on V2 → *Drill through* → *Segment Detail*. Region (`dim_advisor[region]`) is added as an optional second drill-through field, so a right-click on V3 also works. Page 2 has a Back button (top left) and is hidden from page navigation.
- **Tooltips:** the default tooltips on V2 and V3 add `[AUM YoY %]`, `[Organic Growth Rate]` and `[Net Flows Share of Growth]`. This brings back the "share of growth from new money" view from prototype C without a third chart.
- **Visual-level filters (planned, for the Part D filter audit):** V5 Top N = 10 on `dim_client[client_id]` by `[Ending AUM]`. No page- or report-level filters are planned; the year comes only from the slicer.

## 5. Prototype with Claude

### 5a. Extract script and CSV

- `scripts/00_make_extract.py` builds `data/growth_extract.csv` with pandas from `hw06/Wildcat Capital Clean/*.csv`, the same files the HW6 script reads. Nothing comes from Power BI.
- The output is **75 rows** (5 years × 3 tiers × 5 regions).
- Region comes through the fact row's `advisor_id` → `dim_advisor[region]`, the same relationship the model uses.
- Column definitions and the balance-vs-flow labels are in `data/README.md`. The script review is logged in `README.md`.

**Check:** the 2024 rows sum to Ending AUM $12,729,572,078.86 and Ending AUM LY $10,644,971,737.00. Both are identical to the reconciled HW6 values.

### 5b. Prototypes

Claude was given the CSV and its README and asked for at least three visual options for the flows-vs-market split, each available in Power BI Desktop. It produced four, saved in `design/prototypes/`. *(These were made in a Claude session working on the files directly, not in the Claude Desktop chat window. If your instructor wants the Claude Desktop upload itself, repeat the prompt there and replace these images.)*

| Option | Image | Power BI visual |
|---|---|---|
| A. Waterfall, firm level | `option_a_waterfall.png` | Waterfall (needs a small "Growth Component" helper table) |
| B. Stacked horizontal bars in $, by tier and by region | `option_b_stacked_bar_dollars.png` | Stacked bar chart |
| C. 100% stacked bars, by tier and by region | `option_c_100pct_stacked.png` | 100% stacked bar chart |
| D. Clustered columns by year, 2021–2024 | `option_d_clustered_by_year.png` | Clustered column chart |

![A](design/prototypes/option_a_waterfall.png)
![B](design/prototypes/option_b_stacked_bar_dollars.png)
![C](design/prototypes/option_c_100pct_stacked.png)
![D](design/prototypes/option_d_clustered_by_year.png)

### 5c. Comparison in Week 11 terms

| Option | Analysis type it serves | Strength | Weakness |
|---|---|---|---|
| A waterfall | Composition of a **change** (one total, 2 parts) | Answers "markets or new money?" in one glance, and handles negative parts (2022) | Firm level only; with an axis from $0 the $78M bar is a hairline (true, but the label has to carry it) |
| B stacked bars ($) | **Comparison + composition** across a categorical dimension | Bar length is the dollar growth, so the biggest drivers (UHNW, Northeast) stand out, and each bar's color shows the source | Small segments (Retail, Midwest) are short, so their mix is hard to read |
| C 100% stacked | **Composition only** (part-to-whole) | Makes Retail's ~52% new-money share obvious | Hides scale: Retail's $86M growth looks as big as UHNW's $1.58B. Breaks if a component is negative (2022) |
| D clustered by year | **Trend** of two flows | Shows that flows are steady (~$50–78M a year) while markets swing from −$0.78B to +$2.01B | Answers "is 2024 unusual?", not "which segments?" Adds a time axis the MD didn't ask for |

**Decision:** build **B** for the tier and region splits (V2, V3) and **A** for the firm-level split (V1).

- **Why B:** the MD asked *which* segments "drove" growth, which is a question about dollars, so bar length must be dollars. B is the only option that shows both the size and the source.
- **Why A alongside it:** A gives the firm-level answer in one visual and is the natural target for the insight title.
- **What C adds:** C's insight (Retail is the only tier growing on new money) is kept through the V2 tooltip (`Net Flows Share of Growth`) and the K4 Organic Growth card, instead of a third chart.
- **Why not D:** good context, but outside the question. It is a candidate for Page 2 or a later version.

### 5d. What Claude got wrong in the prototypes

I checked every prototype for the trap the assignment warns about (adding balances across years). **None of them adds balances across years.** Option A sums `ending_aum` only within 2024, and Option D plots only flow columns. These problems did turn up:

1. **Wrong footnote on Option D.** The caption says "2024 rows" but the chart uses 2021–2024. The data is right; the label is wrong. I left the image as Claude produced it, so it's on the record.
2. **Negative axis label formatted as `$-500M`** on Option D, instead of `−$500M`.
3. **First drafts of A and B didn't render correctly.** Option A's title lost its dollar signs (matplotlib read `$…$` as math), and Option B's x-axis labels overlapped. Both were fixed before saving.
4. **Option C is unsafe for other years.** Claude offered it without noting that a 100% stacked bar can't show a negative part. With 2022 selected (market change −$0.78B), its shares would be meaningless. This is part of why I didn't build C.
5. **Option A's Power BI feasibility was understated.** Power BI's built-in waterfall can't show a starting "Ending AUM 2023" bar from a single measure. In Power BI the waterfall starts at 0 and its Total bar is the AUM change, not the 2024 balance, so I'll use a helper table (`Growth Component`) and show the balances on the K1 card instead.

## 6. Claude-assisted formatting measure (complete after building Page 1)

**Measure:** a dynamic insight title for Page 1 (`[Growth Title]`), shown as a card or as a title bound with fx.

**Claude's draft:**

```DAX
Growth Title (Claude draft) =
VAR yr = SELECTEDVALUE ( dim_date[year] )
VAR chg = [AUM Change]
VAR nf = [Net Flows]
VAR mc = [Market Change]
VAR mktShare = DIVIDE ( mc, chg )
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( yr ), "Select one year to see where AUM growth came from",
        ISBLANK ( [Ending AUM LY] ), yr & ": no prior year in the data, so growth cannot be split",
        chg < 0,
            "AUM fell " & FORMAT ( -chg / 1e9, "$0.00" ) & "B in " & yr & ": markets cost "
                & FORMAT ( -mc / 1e9, "$0.00" ) & "B while net flows added " & FORMAT ( nf / 1e6, "$0" ) & "M",
        mktShare >= 0.5,
            "Markets, not new money, drove " & yr & " growth: " & FORMAT ( mktShare, "0%" ) & " of the "
                & FORMAT ( chg / 1e9, "$0.00" ) & "B increase",
        "New money drove " & yr & " growth: net flows were " & FORMAT ( 1 - mktShare, "0%" ) & " of the "
            & FORMAT ( chg / 1e9, "$0.00" ) & "B increase"
    )
```

**Expected output for 2024:** "Markets, not new money, drove 2024 growth: 96% of the $2.08B increase."

**Where it's used:** the dynamic title of the Page 1 waterfall (General → Title → Text → fx → Field value).

**How I tested it:** I switched the year slicer between 2024, 2022 and 2020 and read the title against the KPI tables and the waterfall each time.

| Year | Title shown in Power BI | Correct? |
|---|---|---|
| 2024 | Markets, not new money, drove 2024 growth: 96% of the $2.08B increase | Yes. Market change $2,007.1M ÷ AUM change $2,084.6M = 96% |
| 2022 | AUM fell $0.70B in 2022: markets cost $0.78B while net flows added $76M | Yes. All three numbers match the waterfall and the KPIs |
| 2020 | 2020: no prior year in the data, so growth cannot be split | Yes |

**My final DAX:** the title measure itself needed no changes, so it keeps its name `Growth Title (Claude draft)` in `hw07.pbix`. The fixes were in two measures it depends on (below).

```DAX
Growth Title (Claude draft) =
VAR yr = SELECTEDVALUE ( dim_date[year] )
VAR chg = [AUM Change]
VAR nf = [Net Flows]
VAR mc = [Market Change]
VAR mktShare = DIVIDE ( mc, chg )
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( yr ), "Select one year to see where AUM growth came from",
        ISBLANK ( [Ending AUM LY] ), yr & ": no prior year in the data, so growth cannot be split",
        chg < 0,
            "AUM fell " & FORMAT ( -chg / 1e9, "$0.00" ) & "B in " & yr & ": markets cost "
                & FORMAT ( -mc / 1e9, "$0.00" ) & "B while net flows added " & FORMAT ( nf / 1e6, "$0" ) & "M",
        mktShare >= 0.5,
            "Markets, not new money, drove " & yr & " growth: " & FORMAT ( mktShare, "0%" ) & " of the "
                & FORMAT ( chg / 1e9, "$0.00" ) & "B increase",
        "New money drove " & yr & " growth: net flows were " & FORMAT ( 1 - mktShare, "0%" ) & " of the "
            & FORMAT ( chg / 1e9, "$0.00" ) & "B increase"
    )
```

```DAX
Market Change =
IF ( ISBLANK ( [Ending AUM LY] ), BLANK (), ( [Ending AUM] - [Ending AUM LY] ) - [Net Flows] )

AUM Change =
IF ( ISBLANK ( [Ending AUM LY] ), BLANK (), [Ending AUM] - [Ending AUM LY] )
```

**What I changed and why:**

1. **Made Market Change and AUM Change blank when there is no prior year.** Claude's draft title handled 2020 correctly: its `ISBLANK([Ending AUM LY])` branch printed the "no prior year" message. But testing 2020 showed that the measures it depends on did not. `Market Change` treated the blank prior-year balance as zero and reported the entire $8.08B balance as "market change". That wrong number appeared on the Market Change KPI, the waterfall ($8,083.8M) and both bar charts (UHNW $6.14bn). Wrapping both measures in `IF(ISBLANK([Ending AUM LY]), BLANK(), …)` makes 2020 show blank everywhere, which matches `data/growth_extract.csv`, where 2020 `market_change` is blank. The 2022 and 2024 values did not change.
2. **Removed hard-coded years from the KPI labels.** The same tests showed "Ending AUM (2024)" and "vs 2023" in the KPI table even with 2022 or 2020 selected. I renamed them "Ending AUM" and "vs prior year" so they're right for any year. The dynamic title already says which year is shown.
3. **Kept the title text as Claude wrote it.** The wording leads with the finding, and the 0.5 threshold sends 2024 to the "markets" sentence and would send a flow-driven year to the "new money" sentence. The 2022 branch shows that a negative year doesn't produce a nonsense percentage (−0.78 ÷ −0.70 would be 111%).
4. **Known limitation, not changed:** the two bar-chart titles ("UHNW added the most AUM, almost all from markets", "Northeast added most AUM; Midwest the least") are static text written for 2024, the saved view. In 2022 UHNW lost the most AUM, so those titles would be wrong. I left them static because the report is delivered on 2024 and the dynamic waterfall title carries the headline for any year. Making them dynamic is a candidate change for Part E.
