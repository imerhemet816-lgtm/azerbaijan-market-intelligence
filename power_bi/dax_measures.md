# DAX Measures

All measures live in a dedicated `_Measures` table. Base units follow the source data:
**values in million AZN, counts in thousand transactions, cards in thousands.**
Measures are written for the star schema in [`data_model/model_specification.md`](data_model/model_specification.md).

> **Status:** written and logically reviewed against the SQL and Python results (see the reconciliation
> column). They have **not** been executed inside Power BI Desktop, because Power BI is not available
> in the build environment.

## 1. Base measures

```dax
-- Helper: value of one indicator for the current filter context (flows are additive)
Indicator Value =
SUM ( fact_monthly_indicator[value] )

Total Transaction Value (mln AZN) =
CALCULATE ( [Indicator Value], dim_indicator[indicator_code] = "txn_all_value" )

Transaction Count (mln) =
DIVIDE ( CALCULATE ( [Indicator Value], dim_indicator[indicator_code] = "txn_all_count" ), 1000 )

Cash Withdrawals (mln AZN) =
CALCULATE (
    [Indicator Value],
    dim_indicator[indicator_code] IN { "dom_cash_atm_value", "dom_cash_pos_value" }
)

Non-Cash Payments (mln AZN) =
CALCULATE (
    [Indicator Value],
    dim_indicator[indicator_code] IN {
        "dom_noncash_atm_value", "dom_noncash_pos_value",
        "dom_noncash_online_value", "dom_noncash_selfservice_value" }
)

POS Payments (mln AZN) =
CALCULATE ( [Indicator Value], dim_indicator[indicator_code] = "dom_noncash_pos_value" )

Card E-commerce (mln AZN) =
CALCULATE (
    [Indicator Value],
    dim_indicator[indicator_code] IN { "dom_ecom_goods_value", "dom_ecom_services_value" }
)

Card-to-Card Transfers (mln AZN) =
CALCULATE ( [Indicator Value], dim_indicator[indicator_code] = "dom_card_to_card_value" )

Mobile Banking Value (mln AZN) =
CALCULATE ( [Indicator Value], dim_indicator[indicator_code] = "mobile_banking_value" )

Mobile Banking Ops (mln) =
DIVIDE ( CALCULATE ( [Indicator Value], dim_indicator[indicator_code] = "mobile_banking_count" ), 1000 )

Internet Banking Ops (mln) =
DIVIDE ( CALCULATE ( [Indicator Value], dim_indicator[indicator_code] = "internet_banking_count" ), 1000 )
```

## 2. Stock (end-of-period) measures

Stocks must **not** be summed across months. They take the value of the last month in context.

```dax
Last Month In Context =
CALCULATE ( MAX ( dim_date[month_start] ), fact_monthly_indicator )

Stock Value (EoP) =
VAR _last = [Last Month In Context]
RETURN CALCULATE ( [Indicator Value], dim_date[month_start] = _last )

Payment Cards (mln) =
DIVIDE ( CALCULATE ( [Stock Value (EoP)], dim_indicator[indicator_code] = "cards_total" ), 1000 )

Contactless Card Share % =
DIVIDE (
    CALCULATE ( [Stock Value (EoP)], dim_indicator[indicator_code] = "cards_contactless" ),
    CALCULATE ( [Stock Value (EoP)], dim_indicator[indicator_code] = "cards_total" )
)

Bank Customers (mln) =
DIVIDE ( CALCULATE ( [Stock Value (EoP)], dim_indicator[indicator_code] = "customers_total" ), 1000000 )

Entrepreneur Customers =
CALCULATE ( [Stock Value (EoP)], dim_indicator[indicator_code] = "customers_entrepreneurs" )
```

## 3. Ratio KPIs

```dax
Cashless Payment Share % =
DIVIDE ( [Non-Cash Payments (mln AZN)], [Non-Cash Payments (mln AZN)] + [Cash Withdrawals (mln AZN)] )

P2P Share of Non-Cash % =
DIVIDE ( [Card-to-Card Transfers (mln AZN)], [Non-Cash Payments (mln AZN)] )

Contactless Share of POS Payments % =
DIVIDE (
    CALCULATE ( [Indicator Value], dim_indicator[indicator_code] = "dom_noncash_pos_contactless_count" ),
    CALCULATE ( [Indicator Value], dim_indicator[indicator_code] = "dom_noncash_pos_count" )
)

Mobile Share of E-banking Ops % =
DIVIDE ( [Mobile Banking Ops (mln)], [Mobile Banking Ops (mln)] + [Internet Banking Ops (mln)] )

Avg Mobile Ticket (AZN) =
DIVIDE ( [Mobile Banking Value (mln AZN)] * 1000, [Mobile Banking Ops (mln)] * 1000 )

Avg Cash Withdrawal (AZN) =
DIVIDE (
    [Cash Withdrawals (mln AZN)] * 1000,
    CALCULATE ( [Indicator Value], dim_indicator[indicator_code] IN { "dom_cash_atm_count", "dom_cash_pos_count" } )
)
```

## 4. Payment infrastructure ratios

CBAR publishes *population per terminal* (thousand persons). These ratios are averaged, never summed.

```dax
Population per ATM (persons) =
CALCULATE ( [Stock Value (EoP)], dim_indicator[indicator_code] = "people_per_atm" ) * 1000

ATMs per 100k People =
DIVIDE ( 100000, [Population per ATM (persons)] )

POS per 10k People =
DIVIDE ( 10000, CALCULATE ( [Stock Value (EoP)], dim_indicator[indicator_code] = "people_per_pos" ) * 1000 )

POS Terminals (estimate) =
VAR _pop = LOOKUPVALUE ( fact_macro_annual[population], fact_macro_annual[year], YEAR ( [Last Month In Context] ) )
RETURN DIVIDE ( _pop, CALCULATE ( [Stock Value (EoP)], dim_indicator[indicator_code] = "people_per_pos" ) * 1000 )

Ops per POS (monthly avg) =
AVERAGEX (
    VALUES ( dim_date[month_start] ),
    CALCULATE ( [Indicator Value], dim_indicator[indicator_code] = "ops_per_pos_count" )
)
```

## 5. Time intelligence

`dim_date` is marked as a date table on `month_start`. Measures take any base measure via a field-parameter pattern, written out here for card turnover.

```dax
Card Value PY =
CALCULATE ( [Total Transaction Value (mln AZN)], DATEADD ( dim_date[month_start], -12, MONTH ) )

Card Value YoY % =
DIVIDE ( [Total Transaction Value (mln AZN)] - [Card Value PY], [Card Value PY] )

Card Value PM =
CALCULATE ( [Total Transaction Value (mln AZN)], DATEADD ( dim_date[month_start], -1, MONTH ) )

Card Value MoM % =
DIVIDE ( [Total Transaction Value (mln AZN)] - [Card Value PM], [Card Value PM] )

Card Value YTD =
TOTALYTD ( [Total Transaction Value (mln AZN)], dim_date[month_start] )

-- Like-for-like YTD: prior year restricted to the same months as the latest data
Card Value PYTD (like-for-like) =
VAR _lastData = CALCULATE ( MAX ( fact_monthly_indicator[date_key] ), ALL ( dim_date ) )
VAR _lastMonth = MOD ( _lastData, 100 )
RETURN
    CALCULATE (
        [Total Transaction Value (mln AZN)],
        DATEADD ( dim_date[month_start], -12, MONTH ),
        dim_date[month] <= _lastMonth
    )

Card Value YTD YoY % (like-for-like) =
VAR _cur = CALCULATE ( [Card Value YTD], dim_date[month] <= MOD ( CALCULATE ( MAX ( fact_monthly_indicator[date_key] ), ALL ( dim_date ) ), 100 ) )
RETURN DIVIDE ( _cur - [Card Value PYTD (like-for-like)], [Card Value PYTD (like-for-like)] )

Card Value 3M Rolling Avg =
AVERAGEX (
    DATESINPERIOD ( dim_date[month_start], MAX ( dim_date[month_start] ), -3, MONTH ),
    [Total Transaction Value (mln AZN)]
)

-- CAGR between first and last complete year in context
Card Value CAGR % =
VAR _y0 = CALCULATE ( MIN ( dim_date[year] ), fact_monthly_indicator )
VAR _y1 = CALCULATE ( MAX ( dim_date[year] ), fact_monthly_indicator )
VAR _v0 = CALCULATE ( [Total Transaction Value (mln AZN)], dim_date[year] = _y0 )
VAR _v1 = CALCULATE ( [Total Transaction Value (mln AZN)], dim_date[year] = _y1 )
VAR _months0 = CALCULATE ( DISTINCTCOUNT ( dim_date[month] ), dim_date[year] = _y0, fact_monthly_indicator )
VAR _months1 = CALCULATE ( DISTINCTCOUNT ( dim_date[month] ), dim_date[year] = _y1, fact_monthly_indicator )
RETURN
    IF ( _months0 = 12 && _months1 = 12 && _y1 > _y0,
         POWER ( DIVIDE ( _v1, _v0 ), 1 / ( _y1 - _y0 ) ) - 1 )   -- blank when a year is incomplete
```

## 6. E-commerce (annual grain - separate fact table)

```dax
E-retail Turnover (mln AZN) =
DIVIDE ( SUM ( fact_eretail_annual[eretail_turnover_th_azn] ), 1000 )

E-commerce Share of Retail % =
DIVIDE ( AVERAGE ( fact_eretail_annual[share_of_retail_pct] ), 100 )

E-retail Real Growth % =
DIVIDE ( AVERAGE ( fact_eretail_annual[volume_index_pct] ), 100 ) - 1

Card E-com Goods to Official E-retail (x) =
DIVIDE (
    CALCULATE ( [Indicator Value], dim_indicator[indicator_code] = "dom_ecom_goods_value",
                TREATAS ( VALUES ( fact_eretail_annual[year] ), dim_date[year] ) ),
    [E-retail Turnover (mln AZN)]
)
```

## 7. Dynamic titles and formatting helpers

```dax
Data Freshness Label =
"Latest data: " & FORMAT ( CALCULATE ( MAX ( dim_date[month_start] ), fact_monthly_indicator, ALL ( dim_date ) ), "mmm yyyy" )

Dynamic Title - Card Turnover =
"Card turnover " & FORMAT ( MIN ( dim_date[month_start] ), "mmm yyyy" ) & " – " &
FORMAT ( MAX ( dim_date[month_start] ), "mmm yyyy" ) & ": " &
FORMAT ( [Total Transaction Value (mln AZN)] / 1000, "#,0.0" ) & " bn AZN"

YoY Arrow =
VAR _v = [Card Value YoY %]
RETURN IF ( ISBLANK ( _v ), "", IF ( _v >= 0, "▲ ", "▼ " ) & FORMAT ( _v, "0.0%" ) )

YoY Color =                      -- use in conditional formatting (field value)
VAR _v = [Card Value YoY %]
RETURN SWITCH ( TRUE (), ISBLANK ( _v ), "#64748B", _v >= 0.05, "#10B981", _v >= 0, "#F59E0B", "#EF4444" )
```

## 8. Reconciliation targets (from SQL / Python)

| Measure | Filter | Expected value | Verified in |
|---|---|---|---|
| Total Transaction Value | 2025 | 150,813.0 mln AZN | SQL Q01, `annual_summary.csv` |
| Cashless Payment Share % | 2025 | 67.6% | SQL Q02 |
| P2P Share of Non-Cash % | 2025 | 66.6% | SQL Q05 |
| Contactless Share of POS Payments % | 2025 | 96.6% | SQL Q08 |
| Card Value YTD YoY % (like-for-like) | Jan–Oct 2026 | +7.0% | SQL Q04 |
| Mobile Share of E-banking Ops % | 2025 | 96.8% | SQL Q14 |
| E-retail Turnover | 2025 | 284.9 mln AZN | SQL Q12 |
