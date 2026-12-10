# Market Monitoring Framework (RQ8)

## Release calendar and refresh process

| Source | Release | Typical lag | Refresh action |
|---|---|---|---|
| CBAR payment statistics (tables 4.5, 4.6, 4.7, 4.12) | Monthly | ~1–2 months | Download the four workbooks into `data/raw/`, run `python scripts/update_market_data.py` |
| SSC electronic retail (table 2.64) | Annual (spring) | ~3–4 months | Replace `.xls`, rerun the pipeline |
| CBAR monetary aggregates (M0) | Monthly | ~1 month | Add the value to `data/external/cash_m0_secondary.csv` (or switch to the primary CBAR file where downloadable) |
| World Bank Findex | Survey waves (~3 years) | – | `python scripts/update_market_data.py --findex` (requires internet) |
| Competitor facts | Quarterly review | – | Update `data/external/competitive_intelligence.csv` with source URL and date |

`update_market_data.py` runs cleaning, builds the processed layer, regenerates charts, statistics and the Market Pulse PDF, reloads PostgreSQL if available, and runs the test suite.

## KPI watch-list

| # | Indicator | Source | Why it matters | Review trigger |
|---|---|---|---|---|
| 1 | Card cash withdrawals, YoY | CBAR 4.5 | Cash demand via cards | < 0% for 3 consecutive months |
| 2 | Cash outside banks (M0), YoY | CBAR monetary | Total cash demand | Gap vs indicator 1 > 10 pp |
| 3 | Cashless share of domestic card value | CBAR 4.5 | Core transition KPI | Monthly gain < 0 pp YoY |
| 4 | P2P share of non-cash value | CBAR 4.5 | Purchase vs transfer mix (R1) | +3 pp YoY |
| 5 | POS payments value, YoY | CBAR 4.5 | In-store digital adoption | < 5% |
| 6 | Card e-commerce (goods / services), YoY | CBAR 4.5 | Online demand (R3) | Goods < 10% |
| 7 | Mobile banking value and operations, YoY | CBAR 4.7 | Digital engagement | < 5% |
| 8 | Average mobile ticket | CBAR 4.7 | Everyday usage depth | Reversal > +20% YoY |
| 9 | POS terminals (derived), ops per POS | CBAR 4.6 | Acceptance network (R2) | Terminals -10% vs Dec |
| 10 | Entrepreneur customers, YoY | CBAR 4.7 | SME pipeline (R2) | < 10% |
| 11 | Card base and contactless share | CBAR 4.5 | Instrument penetration | Card YoY < 5% |
| 12 | E-money transfer vs e-commerce share | CBAR 4.12 | Wallet usage mix | E-com share < 15% |
| 13 | Official e-retail share of retail | SSC 2.64 | Penetration benchmark | Annual |
| 14 | Card turnover vs forecast band | Model | Early warning | Outside the 80% band two months in a row |

Every alert triggers an analyst review: check data revisions first, then seasonality (December/January effects, Novruz in March), then business explanation.

## Opportunity and risk signals

* **Opportunity:** POS and e-commerce growth outpacing P2P growth. Rising entrepreneur base. Narrowing account-ownership gap.
* **Risk:** card turnover slowing toward single digits (Jan–Oct 2026: +7%); POS network contraction; cash demand migrating outside cards; consumer-credit tightening.
