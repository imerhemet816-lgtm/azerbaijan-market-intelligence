# Power BI Page Layouts (exact specification)

Canvas: **1280 × 720 px (16:9)**, page background `#F8FAFC`, theme `power_bi/theme.json`.
Common elements on every page:

| Element | x | y | w | h | Notes |
|---|---|---|---|---|---|
| Navigation rail (shape) | 0 | 0 | 72 | 720 | Fill `#0F172A`; 6 page-navigator buttons, 60×48, 8 px gap, active state fill `#1E293B` + accent bar |
| Page title (text box) | 88 | 12 | 700 | 28 | Segoe UI Semibold 21 pt, `#0F172A` |
| Subtitle (text box) | 88 | 40 | 700 | 18 | 11 pt, `#64748B` |
| Slicers: Period (between), Category (dropdown) + freshness card | 830 | 16 | 434 | 34 | Data freshness = measure `Data Freshness Label` |
| KPI row: 5 cards | 88 | 72 | 1176 | 100 | Each ≈ 226 px wide, 12 px gap, 4 px left accent bar, delta via `YoY Arrow` + `YoY Color` |
| Footer source note | 88 | 704 | 900 | 14 | 8.5 pt `#94A3B8` |

## Executive Market Overview

Accent colour `#2563EB`. KPI cards: Card turnover 2025; Cashless share of card value; Card turnover Jan-Oct 2026; Official e-retail 2025; Mobile share of e-banking ops.

| Visual | Type | x | y | w | h | Subtitle |
|---|---|---|---|---|---|---|
| Card turnover and cashless share | Combo: stacked column + line | 88 | 184 | 584 | 262 | Annual domestic card value, bn AZN |
| Cash has stopped growing in 2026 | Line chart | 680 | 184 | 584 | 262 | Monthly, 3-month average, bn AZN |
| What 'cashless' is made of | 100% stacked bar | 88 | 454 | 584 | 254 | Share of non-cash card value by channel |
| Executive insights | Smart narrative / text box | 680 | 454 | 584 | 254 | Evidence-based, auto-refreshed with data |

## Banking Sector Analysis

Accent colour `#2563EB`. KPI cards: Bank customers; Customer accounts; Payment cards; ATMs (est.); POS terminals (est.).

| Visual | Type | x | y | w | h | Subtitle |
|---|---|---|---|---|---|---|
| Entrepreneurs: fastest-growing segment | Line chart | 88 | 184 | 584 | 262 | Index, December 2016 = 100 |
| Card base and contactless share | Combo chart | 680 | 184 | 584 | 262 | Cards, mln (bars); contactless % (line) |
| Acceptance network (derived) | Line chart, dual axis | 88 | 454 | 584 | 254 | POS terminals and ATMs, CBAR ratios x population |
| POS productivity at record high | Area chart | 680 | 454 | 584 | 254 | Monthly operations per POS terminal |

## Cashless Payments & Fintech

Accent colour `#14B8A6`. KPI cards: P2P share of non-cash value; Cash withdrawals Jan-Oct 2026; POS payments Jan-Oct 2026; Contactless share at POS; E-money spend Jan-Oct 2026.

| Visual | Type | x | y | w | h | Subtitle |
|---|---|---|---|---|---|---|
| Cash vs non-cash, monthly | Line chart | 88 | 184 | 584 | 262 | 3-month average, bn AZN; 2026 shaded |
| Mobile is 97% of e-banking operations | Stacked area | 680 | 184 | 584 | 262 | Operations per month, mln |
| Contactless adoption at POS | Line chart | 88 | 454 | 584 | 254 | Share of POS payments (count) |
| E-money is a transfer rail | Stacked column | 680 | 454 | 584 | 254 | E-money spending by purpose, 2026, mln AZN |

## E-commerce Market Intelligence

Accent colour `#8B5CF6`. KPI cards: Official e-retail 2025; Real e-retail growth 2025; E-retail share of retail; Card e-com 2025; Card e-com Jan-Oct 2026.

| Visual | Type | x | y | w | h | Subtitle |
|---|---|---|---|---|---|---|
| Official e-retail and share of retail | Combo chart | 88 | 184 | 584 | 262 | mln AZN (bars); share % (line) |
| Measurement gap: 10x | Clustered column | 680 | 184 | 584 | 262 | Official e-retail vs card e-commerce, mln AZN |
| Online card spending, monthly | Line chart | 88 | 454 | 584 | 254 | Goods vs services (÷10), mln AZN |
| Statistical relationship (H2) | Card + text | 680 | 454 | 584 | 254 | Annual growth, e-retail vs POS payments |

## Regional & Competitive Intelligence

Accent colour `#2563EB`. KPI cards: Account ownership, AZ; Peer average; Debit card ownership, AZ; Internet users, AZ; Catch-up speed, AZ.

| Visual | Type | x | y | w | h | Subtitle |
|---|---|---|---|---|---|---|
| Most connected, least banked | Clustered bar | 88 | 184 | 584 | 262 | Latest Findex wave (2024), % adults 15+ |
| Account ownership over survey waves | Line chart | 680 | 184 | 584 | 262 | % adults 15+ |
| Competitor matrix (publicly verifiable facts only) | Table | 88 | 454 | 1176 | 254 | Unverified metrics shown as 'Not publicly disclosed' |

## Strategic Opportunities & Market Pulse

Accent colour `#10B981`. KPI cards: Latest data; Non-cash payments, Oct 2026; POS payments, Oct 2026; Card e-com, Oct 2026; Cash withdrawals, Oct 2026.

| Visual | Type | x | y | w | h | Subtitle |
|---|---|---|---|---|---|---|
| Prioritised opportunities | Table / text | 88 | 184 | 584 | 524 | Impact x feasibility x evidence strength |
| Card turnover outlook | Line + error band | 680 | 184 | 584 | 262 | Holt-Winters forecast with 80% band (monitoring band) |
| Market pulse watch-list | Table with conditional icons | 680 | 454 | 584 | 254 | Thresholds trigger an analyst review |

## Interactions

* **Period slicer** (between, on `dim_date[month_start]`) is synced across pages 1-4 and 6. Page 5 uses survey-wave data and is excluded from sync.
* **Category slicer** on `dim_indicator[category]` filters the trend visuals on pages 1 and 3.
* **Drill-through:** right-click any month on pages 1-3, then choose *Month detail* (a hidden page that lists every indicator for that month, with MoM and YoY).
* **Tooltips:** report-page tooltip *Indicator card* (320×240) shows value, YoY, unit and source table.
* **Conditional formatting:** KPI deltas use the `YoY Color` measure; watch-list statuses use rules (Review = amber `#F59E0B`, On track = emerald `#10B981`), always paired with text labels, never colour alone.
* **Bookmarks:** 'Nominal / Real' toggle on page 1; 'Show methodology notes' overlay on page 4.
