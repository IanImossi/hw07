# `growth_extract.csv`

Built by `scripts/00_make_extract.py` with pandas, from the same clean CSVs the Assignment 6 script reads (`hw06/Wildcat Capital Clean/`). Nothing comes from Power BI.

**Grain:** one row per **year × client tier × region**. That's 5 years (2020–2024) × 3 tiers (HNW, Retail, UHNW) × 5 regions (Mid-Atlantic, Midwest, Northeast, Southeast, West), for **75 rows**.

- **Region** is `dim_advisor[region]`. It's reached through the fact row's `advisor_id`, the same relationship the Power BI model uses.
- **Tier** is `dim_client[client_tier]`, reached through `client_id`.

| Column | Type | Meaning |
|---|---|---|
| `year` | key | Calendar year, from the snapshot or transaction date (= `dim_date[year]`) |
| `client_tier` | key | `dim_client[client_tier]` |
| `region` | key | `dim_advisor[region]` |
| `ending_aum` | **balance** | AUM on the December snapshot of that year. Snapshots are dated the 1st of the month, so this is the row dated `YYYY-12-01`, which matches the `Ending AUM` measure. |
| `ending_aum_ly` | **balance** | The same balance one year earlier (prior December, same tier and region). **Blank for 2020**: there is no prior year in the data. |
| `net_flows` | **flow** | Deposits minus withdrawals over the calendar year. This is the `Net Flows` measure: `[Deposit] - [Withdraws]`. Withdrawal amounts are stored as positive numbers, so they are subtracted. |
| `market_change` | **flow** | `ending_aum − ending_aum_ly − net_flows`, the part of the year's AUM change not explained by net new money. **Blank for 2020.** |

## How to add these up

- **Balances** (`ending_aum`, `ending_aum_ly`) are point-in-time snapshots. You can add them across tiers and regions **within one year**: the 15 rows for 2024 sum to the firm's Ending AUM of $12,729,572,078.86. **Never add them across years.** Five Decembers added together is not an amount of money anyone holds.
- **Flows** (`net_flows`, `market_change`) are amounts for a period. You can add them across tiers and regions, and across years if you want a multi-year total, such as 2021–2024 net flows.
- **Watch the blanks for 2020.** pandas `sum()` turns a column that's all blank into **0**, so a 2020 `market_change` total would show as $0 when it is actually unknown. Use `sum(min_count=1)`, or leave out 2020.

## 2024 check (firm level)

| | Value | Same number in HW06 reconciliation |
|---|---:|---|
| Σ `ending_aum` | $12,729,572,078.86 | `Ending AUM`, Year 2024 ✔ |
| Σ `ending_aum_ly` | $10,644,971,737.00 | `Ending AUM LY`, Year 2024 ✔ |
| Σ `net_flows` | $77,513,055.26 | `Net Flows` 2024 (Organic Growth Rate 2024 × Ending AUM LY) |
| Σ `market_change` | $2,007,087,286.60 | new in HW7; reconciled in Part D |

**Caveat:** `market_change` is a residual, not a measured return. Besides investment performance, it also picks up fees debited from accounts, dividends and other cash movements, and the balances of clients who left during the year.
