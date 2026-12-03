# Part E: Design Critique Log

**Input given to Claude:**
- `page1.png` and `page2.png` (the first full build)
- Audience: the managing director
- Question: did 2024 AUM growth come from markets or new money, and which segments and regions drove it?
- Request: critique the pages against the Week 11 checklist (insight titles, sorting, zero baselines, one accent color, accessible color, labels) and name the top three changes.

*Note: this critique was produced by Claude in the same working session that helped build the report, reading the two screenshots and the saved `hw07.pbix` layout. It was not a fresh Claude Desktop chat. If your instructor requires the Claude Desktop step, upload the two screenshots there with the same prompt and update this log.*

## Claude's top three changes
1. **Fix the region chart's colors.** Both series are blue, which breaks the one-accent rule the rest of the page follows.
2. **Put Page 1 on the required 1280 × 720 canvas** and close the empty space. The caveat floats far from the chart it explains.
3. **Make the KPI numbers glanceable.** $12,729,572,078.86 takes several seconds to read. $12.73B takes one.

## Suggestions and decisions

| # | Claude's suggestion | Decision | Reason |
|---|---|---|---|
| 1 | The region chart draws Net Flows **and** Market Change in the same blue (#1F5FAD), so the reader can't see the split there, and it contradicts the tier chart, where Market Change is gray. | **Accept** | This is the one accent rule from my design plan: blue means new money, gray means markets. Fix: set Market Change to #A6A6A6 on the region chart (see `before.png` and `after.png`). |
| 2 | Page 1 is on a 1920 × 1080 canvas, not the required 1280 × 720. The right third and the bottom are empty, and the caveat sits top-right, away from the waterfall. | **Accept** | It's an assignment requirement, and moving the caveat under the waterfall keeps the explanation next to the number it qualifies. Fix: Format page → Canvas settings → Type 16:9, then rearrange the visuals. |
| 3 | The KPIs show full-precision dollars ($12,729,572,078.86). A manager needs $12.73B. | **Adapt** | I agree with the goal, but Power BI in Apporto wouldn't accept the custom `$#,0.00,,,"B"` format string, and the table visual stands in for cards because the Card visual didn't render in Apporto. I kept exact dollars on the KPIs, because they also make the Part D reconciliation easy to eyeball, and the charts show $bn / $M. |
| 4 | The two bar-chart titles are fixed text ("UHNW added the most AUM, almost all from markets"). Pick 2022 and they become false: UHNW *lost* the most that year. | **Adapt** | The report is saved and delivered on 2024, where the titles are true. The dynamic waterfall title (`Growth Title`) carries the headline for any year. I noted the limitation in `design_plan.md` section 6 instead of building two more dynamic-title measures. |
| 5 | Page 2's Top-10 table uses dark-blue data bars behind dark text, so the dollar amounts have poor contrast. | **Accept** | It's an accessibility issue: text over a bar must stay readable. Fix: lighten the data bar to #BBD0EC. |
| 6 | Page 2 shows clutter: the "Segment Subtitle" column header with a sort arrow above the subtitle, and a **Total** row on the Top-10 table. That row adds 10 clients' AUM and shows "1.73% · In line" as if it were a segment alpha. | **Accept** | The Total row is misleading: it isn't the segment's alpha (the segment KPI shows 1.41%). Fix: turn off totals and the subtitle's column header. |
| 7 | Replace the waterfall with a 100% stacked bar to show the 96% / 4% split directly. | **Reject** | I tested this in Part A (prototype C). A 100% bar hides that the growth was $2.08B, and it can't show a negative part, so 2022 (market change −$0.78B) would break it. The waterfall plus the dynamic title already states the 96%. |
| 8 | Add a 2020–2024 trend of net flows vs market change to Page 1. | **Reject** | Useful context (prototype D), but outside the MD's question about 2024. It would crowd a page that already holds 3 charts and 4 KPIs on 1280 × 720. |

## One claim Claude got wrong
While helping build Page 1, Claude made two wrong claims about this dashboard:
- **Number format:** Claude said the custom format string `$#,0.00,,,"B"` would display Ending AUM as **$12.73B**. In this version of Power BI it doesn't. It dropped the thousands separators and showed **12729572078.86**, so the format had to be reset to Currency.
- **Multi-row card:** Claude said a "multi-row card" sat in row 5 of the visual grid. That position holds the slicer in this version, and the multi-row card isn't in the default pane at all.

Both were checked against what Power BI actually displayed, which is why the KPIs ended up as formatted single-row tables.

## Before / after (suggestion 1, accepted)
| Before | After |
|---|---|
| ![before](before.png) | ![after](after.png) |

*Before:* the region chart shows both series in blue, so the market/new-money split disappears.
*After:* Market Change is gray and Net Flows blue, the same as the tier chart and the waterfall.
