# Power BI Data Model Specification

Star schema with two grains, kept apart on purpose:

```text
                 dim_indicator (85 rows)
                        │ 1
                        │
                        ▼ *
dim_date (216 months) ─1──*─► fact_monthly_indicator (11,816 rows)
      │ year (*)
      ▼
   dim_year (1) ─1──*─► fact_eretail_annual (13)     annual grain
               ─1──1─► fact_macro_annual (11)        annual grain

fact_benchmark (48)       standalone: survey waves, filtered by its own country/year columns
competitors (8)           standalone text table
forecast (8)              standalone, joined visually on the date axis only
```

## Tables

| Table | Grain | Key | Source file (`power_bi/datasets/`) | Storage |
|---|---|---|---|---|
| `dim_date` | month | `date_key` (YYYYMM), `month_start` | `dim_date.csv` | Import |
| `dim_year` | year | `year` | generated in Power Query | Import |
| `dim_indicator` | indicator | `indicator_code` | `dim_indicator.csv` | Import |
| `fact_monthly_indicator` | month × indicator | (`date_key`, `indicator_code`) | `fact_monthly_indicator.csv` | Import |
| `fact_eretail_annual` | year | `year` | `ecommerce_annual.csv` | Import |
| `fact_macro_annual` | year | `year` | `macro_azerbaijan_annual.csv` | Import |
| `fact_benchmark` | country × wave × indicator | composite | `benchmark_findex_wdi.csv` | Import |
| `competitors` | company | `entity` | `competitive_intelligence.csv` | Import |
| `forecast` | month | `date` | `forecast_card_turnover.csv` | Import |

## Relationships

| From (many) | To (one) | Cardinality | Cross-filter | Active |
|---|---|---|---|---|
| `fact_monthly_indicator[date_key]` | `dim_date[date_key]` | * : 1 | Single | Yes |
| `fact_monthly_indicator[indicator_code]` | `dim_indicator[indicator_code]` | * : 1 | Single | Yes |
| `dim_date[year]` | `dim_year[year]` | * : 1 | Single | Yes |
| `fact_eretail_annual[year]` | `dim_year[year]` | 1 : 1 (treat as * : 1) | Single | Yes |
| `fact_macro_annual[year]` | `dim_year[year]` | 1 : 1 (treat as * : 1) | Single | Yes |

## Modelling rules

1. **Mark `dim_date` as the date table** (column `month_start`). All time-intelligence measures use it.
2. **Flows vs stocks vs ratios.** `dim_indicator[measure_type]` drives the aggregation: flows use `SUM`, stocks use the *last month in context* (`Stock Value (EoP)`), and ratios are never summed.
3. **Annual and survey data are never pushed down to months.** E-retail and macro data filter through `dim_year`. Findex data are filtered only by their own columns.
4. **Hide technical columns** (`date_key`, `dataset_code`, `indicator_name_az`) from report view, and set `month_start` to sort by `date_key`.
5. **Formatting:** values in million AZN use the format `#,0`; shares use `0.0%`; terminal estimates use `#,0` with the suffix "(est.)".
6. **Row-level security** is not required (public data).

## Field parameters

`Metric Selector` = field parameter over { Total Transaction Value, Non-Cash Payments, Cash Withdrawals, POS Payments,
Card E-commerce, Card-to-Card Transfers, Mobile Banking Value }. It drives the main trend visual on Page 1 and
the dynamic title.
