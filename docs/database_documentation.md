# Database Documentation (PostgreSQL)

**Tested on:** PostgreSQL 16.15 (Ubuntu), 2026-12-09. Schema: `ami`.

![ERD](../assets/diagrams/erd.png)

## Build

```bash
createdb az_market_intel
psql -d az_market_intel -f sql/database_schema.sql     # tables, keys, constraints, view
psql -d az_market_intel -f sql/data_import.sql         # \copy from data/processed (run from repo root)
psql -d az_market_intel -f sql/data_validation.sql     # 11 checks
psql -d az_market_intel -f sql/market_analysis.sql     # 23 business queries
```

Loaded row counts: dim_date 216, dim_indicator 85, fact_monthly_indicator 11,816, fact_eretail_annual 13,
fact_macro_annual 11, fact_benchmark 48.

## Design decisions
* **Long (EAV-style) fact table** with an indicator dimension: new CBAR indicators need no schema change, and unit/measure type travel with each indicator.
* **Separate annual and survey facts** so incompatible frequencies are never joined row-by-row.
* **Constraints:** PK/FK on all relationships; CHECK on measure type, year/month ranges, percentage ranges and non-negative turnover.
* **View `vw_payments_monthly`:** pivot (FILTER aggregation) of 25 key indicators for readable analysis queries.

## Validation results (executed)
| Check | Result |
|---|---|
| V02 non-negative flows, V03 value identity (≤ 0.01%), V04 online identity, V05 debit + credit = total, V06 contactless ≤ POS, V08 e-money identity, V09 e-retail ranges, V10 no orphans | PASS |
| V01 missing months (1 blank source cell), V07 customer identity (7 pre-2016 months), V11 trade-POS ratio (3 months) | WARN: source issues DQ-06/07/08, documented |

## Query catalogue (`sql/market_analysis.sql`; outputs in `sql/query_results/market_analysis_output.txt`)
| # | Business question | Techniques |
|---|---|---|
| Q01 | Annual card turnover and growth | CTE, GROUP BY/HAVING, LAG |
| Q02 | Cashless share 2016–2025 | aggregates, COALESCE |
| Q03 | MoM / YoY non-cash growth | window LAG(1), LAG(12), named WINDOW |
| Q04 | Jan–Oct 2026 vs 2025 like-for-like | CTE, FILTER, UNION ALL |
| Q05 | Non-cash channel composition | CASE WHEN, window share |
| Q06 | ATM cash trend, rolling average, ticket size | rolling AVG window, NULLIF |
| Q07 | Card base and contactless penetration | December stocks, LAG |
| Q08 | Contactless share at POS | HAVING complete years |
| Q09 | ATM/POS density and derived counts | JOIN to macro |
| Q10 | POS productivity ranking | RANK, DENSE_RANK |
| Q11 | E-commerce goods vs services | CTE, LAG |
| Q12 | Official e-retail penetration, real vs nominal | LEFT JOIN, LAG |
| Q13 | Measurement gap card vs official e-retail | subquery JOIN |
| Q14 | Mobile vs internet banking | conditional aggregation |
| Q15 | Customer segment CAGR | CTE, POWER |
| Q16 | E-money channel mix 2026 | FILTER pivots |
| Q17 | Seasonal index by month | window AVG by partition |
| Q18 | Top-3 POS months per year | ROW_NUMBER |
| Q19 | Next-month dips in mobile banking | LEAD |
| Q20 | Above-trend months | trailing window + scalar subquery |
| Q21 | Findex benchmark latest wave | RANK, FILTER |
| Q22 | Account-ownership catch-up speed | conditional aggregation |
| Q23 | Card turnover relative to GDP | JOIN, HAVING |

**SQL–Python reconciliation** (automated in `tests/test_data_quality.py`): annual card turnover, the cashless share,
the 2026 YTD growth and the e-retail values match the Python outputs to within 0.1.
