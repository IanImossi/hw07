# Executive Summary: Where 2024 Growth Came From

*To: Managing Director, Wildcat Capital. Dashboard: `dashboard/hw07.pbix`*

Markets, not new money, drove 2024 growth. AUM rose $2.08 billion (19.6%) to $12.73 billion. Of that, $2.01 billion (96%) was market change and only $77.5 million (4%) came from net client flows, an organic growth rate of 0.73%.

The concentration matters. UHNW clients hold $9.65 billion, about three-quarters of the book, and added $1.58 billion. Almost none of that was new money: UHNW net flows were $8.1 million, an organic growth rate of 0.10%. Retail is the reverse: it is the smallest tier, but its $44.2 million of net flows was more than half the firm's total, for organic growth of 9.9%. By region, the Northeast added the most AUM ($735 million) and the Midwest the least ($60 million).

The risk is that a weak market reverses this. In 2022, markets cost $0.78 billion and AUM fell even though clients added $76 million.

Recommendation: set an organic-growth target for HNW and UHNW advisors. Note that "market change" is a residual: it also includes fees debited and departed clients' balances, not pure investment return.

---

### Number audit

Every number in the summary, matched to its row in `reports/reconciliation.csv` (`slice` | `measure`). **All rows below say `match = True`:** the reconciliation passed 102/102 against the Power BI export.

| Number in summary | Measure (rounded) | reconciliation.csv row (slice \| measure) | Pandas value | Match |
|---|---|---|---|---|
| $2.08 billion | AUM Change | Page 1 \| Firm 2024 \| AUM Change | 2,084,600,341.86 | ✓ |
| 19.6% | AUM YoY % | Page 1 \| Firm 2024 \| AUM YoY % | 0.195830 | ✓ |
| $12.73 billion | Ending AUM | Page 1 \| Firm 2024 \| Ending AUM | 12,729,572,078.86 | ✓ |
| $2.01 billion | Market Change | Page 1 \| Firm 2024 \| Market Change | 2,007,087,286.60 | ✓ |
| 96% | Market Change ÷ AUM Change | derived from the two rows above (2,007,087,286.60 ÷ 2,084,600,341.86 = 0.9628) | 0.9628 | ✓ (both inputs) |
| $77.5 million | Net Flows | Page 1 \| Firm 2024 \| Net Flows | 77,513,055.26 | ✓ |
| 4% | Net Flows Share of Growth | derived: 77,513,055.26 ÷ 2,084,600,341.86 = 0.0372 | 0.0372 | ✓ (both inputs) |
| 0.73% | Organic Growth Rate | Page 1 \| Firm 2024 \| Organic Growth Rate | 0.007282 | ✓ |
| $9.65 billion | Ending AUM (UHNW) | Page 2 KPI \| UHNW 2024 \| Ending AUM | 9,647,598,426.64 | ✓ |
| about three-quarters | UHNW ÷ firm Ending AUM | derived: 9,647,598,426.64 ÷ 12,729,572,078.86 = 0.758 | 0.758 | ✓ (both inputs) |
| $1.58 billion | AUM Change (UHNW) | Page 1 tier bar \| UHNW 2024 \| AUM Change | 1,580,576,488.73 | ✓ |
| $8.1 million | Net Flows (UHNW) | Page 1 tier bar \| UHNW 2024 \| Net Flows | 8,101,601.39 | ✓ |
| 0.10% | Organic Growth Rate (UHNW) | Page 1 tier bar \| UHNW 2024 \| Organic Growth Rate | 0.001004 | ✓ |
| $44.2 million | Net Flows (Retail) | Page 1 tier bar \| Retail 2024 \| Net Flows | 44,184,047.61 | ✓ |
| more than half | Retail ÷ firm Net Flows | derived: 44,184,047.61 ÷ 77,513,055.26 = 0.570 | 0.570 | ✓ (both inputs) |
| 9.9% | Organic Growth Rate (Retail) | Page 1 tier bar \| Retail 2024 \| Organic Growth Rate | 0.098670 | ✓ |
| $735 million | AUM Change (Northeast) | Page 1 region bar \| Northeast 2024 \| AUM Change | 735,281,889.54 | ✓ |
| $60 million | AUM Change (Midwest) | Page 1 region bar \| Midwest 2024 \| AUM Change | 60,460,851.31 | ✓ |
| $0.78 billion | Market Change 2022 | Page 1 \| Firm 2022 \| Market Change | −777,716,973.41 | ✓ |
| $76 million | Net Flows 2022 | Page 1 \| Firm 2022 \| Net Flows | 75,574,310.83 | ✓ |

*Derived shares are computed from reconciled rows, not exported separately. If both inputs match, the share matches.*
