-- =============================================================================
-- Azerbaijan Market Intelligence - business-oriented SQL analysis (PostgreSQL)
-- All queries executed against PostgreSQL 16.15; outputs saved in
-- sql/query_results/. Units: values in million AZN, counts in thousand
-- transactions unless stated otherwise.
-- =============================================================================
SET search_path TO ami;

-- -----------------------------------------------------------------------------
-- Q01  Annual card turnover: how large is card activity and how fast is it growing?
--      (only complete calendar years; flows are summed over 12 months)
-- -----------------------------------------------------------------------------
WITH annual AS (
    SELECT year,
           COUNT(*)                      AS months,
           SUM(txn_all_value)            AS card_value_mln,
           SUM(txn_all_count) / 1000.0   AS card_txn_mln
    FROM vw_payments_monthly
    WHERE year >= 2019
    GROUP BY year
    HAVING COUNT(*) = 12                 -- exclude incomplete 2026
)
SELECT year,
       ROUND(card_value_mln, 0)                                                     AS card_value_mln_azn,
       ROUND(card_txn_mln, 1)                                                       AS card_transactions_mln,
       ROUND(100 * (card_value_mln / LAG(card_value_mln) OVER (ORDER BY year) - 1), 1) AS value_yoy_pct,
       ROUND(100 * (card_txn_mln  / LAG(card_txn_mln)  OVER (ORDER BY year) - 1), 1) AS count_yoy_pct
FROM annual ORDER BY year;

-- -----------------------------------------------------------------------------
-- Q02  Cashless transition: share of domestic card value that is non-cash
--      (non-cash = POS + online + ATM non-cash + self-service; cash = ATM + POS withdrawals)
-- -----------------------------------------------------------------------------
SELECT year,
       ROUND(SUM(cash_atm_value + cash_pos_value), 0)                                                   AS cash_withdrawals_mln,
       ROUND(SUM(noncash_atm_value + noncash_pos_value + online_value + COALESCE(selfservice_value,0)), 0) AS noncash_payments_mln,
       ROUND(100 * SUM(noncash_atm_value + noncash_pos_value + online_value + COALESCE(selfservice_value,0))
             / SUM(cash_atm_value + cash_pos_value + noncash_atm_value + noncash_pos_value + online_value + COALESCE(selfservice_value,0)), 1)
                                                                                                         AS cashless_share_value_pct
FROM vw_payments_monthly
WHERE year BETWEEN 2016 AND 2025
GROUP BY year
ORDER BY year;

-- -----------------------------------------------------------------------------
-- Q03  Month-over-month and year-over-year growth of non-cash card payments (latest 13 months)
-- -----------------------------------------------------------------------------
WITH m AS (
    SELECT month_start,
           noncash_atm_value + noncash_pos_value + online_value + COALESCE(selfservice_value,0) AS noncash_value
    FROM vw_payments_monthly
)
SELECT month_start,
       ROUND(noncash_value, 1)                                                                  AS noncash_value_mln,
       ROUND(100 * (noncash_value / LAG(noncash_value, 1)  OVER w - 1), 1)                      AS mom_pct,
       ROUND(100 * (noncash_value / LAG(noncash_value, 12) OVER w - 1), 1)                      AS yoy_pct
FROM m
WINDOW w AS (ORDER BY month_start)
ORDER BY month_start DESC
LIMIT 13;

-- -----------------------------------------------------------------------------
-- Q04  Like-for-like year-to-date comparison (Jan-Oct 2026 vs Jan-Oct 2025)
--      Avoids treating an incomplete 2026 as a full year.
-- -----------------------------------------------------------------------------
WITH last_month AS (SELECT MAX(month) AS m FROM vw_payments_monthly WHERE year = (SELECT MAX(year) FROM vw_payments_monthly)),
ytd AS (
    SELECT year,
           SUM(txn_all_value)                          AS card_value,
           SUM(cash_atm_value + cash_pos_value)        AS cash_value,
           SUM(noncash_pos_value)                      AS pos_value,
           SUM(ecom_goods_value + ecom_services_value) AS ecom_value,
           SUM(card_to_card_value)                     AS p2p_value,
           SUM(mobile_banking_value)                   AS mobile_banking_value
    FROM vw_payments_monthly, last_month
    WHERE month <= last_month.m AND year IN (2025, 2026)
    GROUP BY year
)
SELECT metric, ROUND(prior, 1) AS jan_oct_2025, ROUND(curr, 1) AS jan_oct_2026, ROUND(100 * (curr / prior - 1), 1) AS yoy_pct
FROM (
    SELECT 'Card turnover'          AS metric, MAX(card_value) FILTER (WHERE year=2025) prior, MAX(card_value) FILTER (WHERE year=2026) curr FROM ytd
    UNION ALL SELECT 'Cash withdrawals',      MAX(cash_value) FILTER (WHERE year=2025), MAX(cash_value) FILTER (WHERE year=2026) FROM ytd
    UNION ALL SELECT 'POS payments',          MAX(pos_value)  FILTER (WHERE year=2025), MAX(pos_value)  FILTER (WHERE year=2026) FROM ytd
    UNION ALL SELECT 'Card e-commerce',       MAX(ecom_value) FILTER (WHERE year=2025), MAX(ecom_value) FILTER (WHERE year=2026) FROM ytd
    UNION ALL SELECT 'Card-to-card transfers',MAX(p2p_value)  FILTER (WHERE year=2025), MAX(p2p_value)  FILTER (WHERE year=2026) FROM ytd
    UNION ALL SELECT 'Mobile banking value',  MAX(mobile_banking_value) FILTER (WHERE year=2025), MAX(mobile_banking_value) FILTER (WHERE year=2026) FROM ytd
) t;

-- -----------------------------------------------------------------------------
-- Q05  Composition of domestic non-cash card payments by channel (CASE WHEN bucketing)
--      Shows how much "digital" activity is P2P transfers rather than purchases.
-- -----------------------------------------------------------------------------
SELECT d.year,
       CASE
           WHEN f.indicator_code = 'dom_noncash_pos_value'           THEN '1. POS (in-store)'
           WHEN f.indicator_code = 'dom_ecom_goods_value'            THEN '2. E-commerce: goods'
           WHEN f.indicator_code = 'dom_ecom_services_value'         THEN '3. E-commerce: services'
           WHEN f.indicator_code = 'dom_card_to_card_value'          THEN '4. Card-to-card transfers'
           ELSE '5. ATM & self-service payments'
       END                                                         AS channel,
       ROUND(SUM(f.value), 0)                                      AS value_mln_azn,
       ROUND(100 * SUM(f.value) / SUM(SUM(f.value)) OVER (PARTITION BY d.year), 1) AS share_pct
FROM fact_monthly_indicator f
JOIN dim_date d USING (date_key)
WHERE f.indicator_code IN ('dom_noncash_pos_value','dom_ecom_goods_value','dom_ecom_services_value',
                           'dom_card_to_card_value','dom_noncash_atm_value','dom_noncash_selfservice_value')
  AND d.year BETWEEN 2022 AND 2025
GROUP BY d.year, channel
ORDER BY d.year, channel;

-- -----------------------------------------------------------------------------
-- Q06  Cash withdrawal trend: is cash use falling in absolute terms or only in share?
--      3-month rolling average of ATM cash withdrawals and average ticket size.
-- -----------------------------------------------------------------------------
SELECT month_start,
       ROUND(cash_atm_value, 1)                                                             AS atm_cash_mln,
       ROUND(AVG(cash_atm_value) OVER (ORDER BY month_start ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 1) AS atm_cash_roll3,
       ROUND(1000 * cash_atm_value / NULLIF(cash_atm_count, 0), 1)                          AS avg_withdrawal_azn
FROM vw_payments_monthly
WHERE month_start >= DATE '2024-01-01'
ORDER BY month_start;

-- -----------------------------------------------------------------------------
-- Q07  Payment card base growth and contactless penetration (December stock levels)
-- -----------------------------------------------------------------------------
SELECT year,
       ROUND(cards_total / 1000, 2)                                            AS cards_mln,
       ROUND(100 * cards_contactless / cards_total, 1)                         AS contactless_card_share_pct,
       ROUND(100 * (cards_total / LAG(cards_total) OVER (ORDER BY year) - 1), 1) AS card_base_yoy_pct
FROM vw_payments_monthly
WHERE month = 12 AND year >= 2016
ORDER BY year;

-- -----------------------------------------------------------------------------
-- Q08  Contactless adoption at POS: share of POS payments that are contactless (annual)
-- -----------------------------------------------------------------------------
SELECT year,
       ROUND(SUM(noncash_pos_count) / 1000, 1)                         AS pos_payments_mln,
       ROUND(100 * SUM(contactless_pos_count) / SUM(noncash_pos_count), 1) AS contactless_share_pct
FROM vw_payments_monthly
WHERE year >= 2017
GROUP BY year
HAVING COUNT(*) = 12
ORDER BY year;

-- -----------------------------------------------------------------------------
-- Q09  ATM and POS infrastructure density (population per terminal -> terminals per capita)
--      Infrastructure derived from CBAR ratios and World Bank population (estimate).
-- -----------------------------------------------------------------------------
SELECT v.year,
       ROUND(100 / v.people_per_atm_th, 1)                                    AS atms_per_100k_people,
       ROUND(10  / v.people_per_pos_th, 1)                                    AS pos_per_10k_people,
       ROUND(m.population / (v.people_per_atm_th * 1000))                     AS atm_count_estimate,
       ROUND(m.population / (v.people_per_pos_th * 1000))                     AS pos_count_estimate
FROM vw_payments_monthly v
JOIN fact_macro_annual m ON m.year = v.year
WHERE v.month = 12 AND v.year >= 2018
ORDER BY v.year;

-- -----------------------------------------------------------------------------
-- Q10  POS productivity: does the terminal network keep up with payment volumes?
--      Monthly operations per POS terminal, ranked months (top 10 since 2020).
-- -----------------------------------------------------------------------------
SELECT d.year_month,
       ROUND(f.value, 0)                                       AS ops_per_pos_terminal,
       RANK()       OVER (ORDER BY f.value DESC)               AS rank_high,
       DENSE_RANK() OVER (PARTITION BY d.year ORDER BY f.value DESC) AS rank_within_year
FROM fact_monthly_indicator f JOIN dim_date d USING (date_key)
WHERE f.indicator_code = 'ops_per_pos_count' AND d.year >= 2020
ORDER BY rank_high
LIMIT 10;

-- -----------------------------------------------------------------------------
-- Q11  Card e-commerce growth by segment (goods vs services), complete years
-- -----------------------------------------------------------------------------
WITH e AS (
    SELECT year, SUM(ecom_goods_value) AS goods, SUM(ecom_services_value) AS services
    FROM vw_payments_monthly WHERE year BETWEEN 2022 AND 2025 GROUP BY year
)
SELECT year,
       ROUND(goods, 0) AS ecom_goods_mln, ROUND(services, 0) AS ecom_services_mln,
       ROUND(100 * services / (goods + services), 1) AS services_share_pct,
       ROUND(100 * (goods    / LAG(goods)    OVER (ORDER BY year) - 1), 1) AS goods_yoy_pct,
       ROUND(100 * (services / LAG(services) OVER (ORDER BY year) - 1), 1) AS services_yoy_pct
FROM e ORDER BY year;

-- -----------------------------------------------------------------------------
-- Q12  Official electronic retail trade: penetration and real vs nominal growth
-- -----------------------------------------------------------------------------
SELECT e.year,
       ROUND(e.eretail_turnover_th_azn / 1000, 1)                                                  AS eretail_mln_azn,
       e.share_of_retail_pct                                                                       AS share_of_retail_pct,
       ROUND(100 * (e.eretail_turnover_th_azn / LAG(e.eretail_turnover_th_azn) OVER (ORDER BY e.year) - 1), 1) AS nominal_growth_pct,
       ROUND(e.volume_index_pct - 100, 1)                                                          AS real_growth_pct,
       ROUND(e.eretail_turnover_th_azn * 1000 / m.population, 1)                                   AS eretail_per_capita_azn
FROM fact_eretail_annual e
LEFT JOIN fact_macro_annual m USING (year)
WHERE e.year >= 2018
ORDER BY e.year;

-- -----------------------------------------------------------------------------
-- Q13  Measurement gap: card payments for goods online vs official e-retail turnover
--      (they are NOT the same metric - see docs/methodology.md)
-- -----------------------------------------------------------------------------
SELECT e.year,
       ROUND(e.eretail_turnover_th_azn / 1000, 0)          AS official_eretail_mln,
       ROUND(c.ecom_goods_mln, 0)                          AS card_ecom_goods_mln,
       ROUND(c.ecom_goods_mln / (e.eretail_turnover_th_azn / 1000), 1) AS ratio_card_to_official
FROM fact_eretail_annual e
JOIN (SELECT year, SUM(ecom_goods_value) AS ecom_goods_mln FROM vw_payments_monthly
      WHERE year BETWEEN 2022 AND 2025 GROUP BY year HAVING COUNT(*) = 12) c USING (year)
ORDER BY e.year;

-- -----------------------------------------------------------------------------
-- Q14  Digital banking: mobile vs internet banking (count share and average ticket)
-- -----------------------------------------------------------------------------
SELECT d.year,
       ROUND(SUM(f.value) FILTER (WHERE f.indicator_code = 'mobile_banking_count')   / 1000, 1) AS mobile_ops_mln,
       ROUND(SUM(f.value) FILTER (WHERE f.indicator_code = 'internet_banking_count') / 1000, 1) AS internet_ops_mln,
       ROUND(100 * SUM(f.value) FILTER (WHERE f.indicator_code = 'mobile_banking_count')
             / SUM(f.value) FILTER (WHERE f.indicator_code IN ('mobile_banking_count','internet_banking_count')), 1) AS mobile_share_count_pct,
       ROUND(1000 * SUM(f.value) FILTER (WHERE f.indicator_code = 'mobile_banking_value')
             / SUM(f.value) FILTER (WHERE f.indicator_code = 'mobile_banking_count'), 0)   AS avg_mobile_ticket_azn,
       ROUND(1000 * SUM(f.value) FILTER (WHERE f.indicator_code = 'internet_banking_value')
             / SUM(f.value) FILTER (WHERE f.indicator_code = 'internet_banking_count'), 0) AS avg_internet_ticket_azn
FROM fact_monthly_indicator f JOIN dim_date d USING (date_key)
WHERE f.indicator_code LIKE '%banking%' AND d.year BETWEEN 2022 AND 2025
GROUP BY d.year
ORDER BY d.year;

-- -----------------------------------------------------------------------------
-- Q15  Bank customer and account growth: individuals, entrepreneurs, legal entities (Dec)
-- -----------------------------------------------------------------------------
WITH dec AS (
    SELECT d.year, f.indicator_code, f.value
    FROM fact_monthly_indicator f JOIN dim_date d USING (date_key)
    WHERE d.month = 12 AND d.year BETWEEN 2019 AND 2025
      AND f.indicator_code IN ('customers_individuals','customers_entrepreneurs','customers_legal_entities','accounts_total')
)
SELECT indicator_code,
       MAX(value) FILTER (WHERE year = 2019) AS dec_2019,
       MAX(value) FILTER (WHERE year = 2025) AS dec_2025,
       ROUND(100 * (POWER(MAX(value) FILTER (WHERE year = 2025) / MAX(value) FILTER (WHERE year = 2019), 1.0/6) - 1), 1) AS cagr_2019_2025_pct
FROM dec GROUP BY indicator_code ORDER BY cagr_2019_2025_pct DESC;

-- -----------------------------------------------------------------------------
-- Q16  Electronic money: channel mix in 2026 (only year published in the dataset)
-- -----------------------------------------------------------------------------
SELECT d.year_month,
       ROUND(MAX(f.value) FILTER (WHERE indicator_code='emoney_total_value'), 1)    AS total_mln,
       ROUND(100 * MAX(f.value) FILTER (WHERE indicator_code='emoney_transfer_value')
             / MAX(f.value) FILTER (WHERE indicator_code='emoney_total_value'), 1) AS transfers_pct,
       ROUND(100 * MAX(f.value) FILTER (WHERE indicator_code='emoney_ecom_value')
             / MAX(f.value) FILTER (WHERE indicator_code='emoney_total_value'), 1) AS ecommerce_pct,
       ROUND(100 * MAX(f.value) FILTER (WHERE indicator_code='emoney_terminal_value')
             / MAX(f.value) FILTER (WHERE indicator_code='emoney_total_value'), 1) AS terminals_pct,
       ROUND(1000 * MAX(f.value) FILTER (WHERE indicator_code='emoney_terminal_value')
             / MAX(f.value) FILTER (WHERE indicator_code='emoney_terminal_count'), 2) AS avg_terminal_ticket_azn
FROM fact_monthly_indicator f JOIN dim_date d USING (date_key)
WHERE f.indicator_code LIKE 'emoney%'
GROUP BY d.year_month ORDER BY d.year_month;

-- -----------------------------------------------------------------------------
-- Q17  Seasonality: average index of card turnover by calendar month (2022-2025)
--      index = month value / annual monthly mean * 100
-- -----------------------------------------------------------------------------
WITH base AS (
    SELECT year, month, txn_all_value,
           AVG(txn_all_value) OVER (PARTITION BY year) AS year_mean
    FROM vw_payments_monthly WHERE year BETWEEN 2022 AND 2025
)
SELECT month,
       ROUND(AVG(100 * txn_all_value / year_mean), 1) AS seasonal_index,
       ROUND(MIN(100 * txn_all_value / year_mean), 1) AS min_index,
       ROUND(MAX(100 * txn_all_value / year_mean), 1) AS max_index
FROM base GROUP BY month ORDER BY month;

-- -----------------------------------------------------------------------------
-- Q18  Peak months: top 3 months by non-cash POS value each year (ROW_NUMBER)
-- -----------------------------------------------------------------------------
SELECT year, month_start, ROUND(noncash_pos_value, 1) AS pos_value_mln, rn
FROM (
    SELECT year, month_start, noncash_pos_value,
           ROW_NUMBER() OVER (PARTITION BY year ORDER BY noncash_pos_value DESC) AS rn
    FROM vw_payments_monthly WHERE year BETWEEN 2023 AND 2026
) t
WHERE rn <= 3
ORDER BY year, rn;

-- -----------------------------------------------------------------------------
-- Q19  Next-month look-ahead with LEAD: months where mobile banking value fell next month
--      (identifies dips worth monitoring; 2024 onward)
-- -----------------------------------------------------------------------------
SELECT month_start, ROUND(mobile_banking_value, 0) AS mobile_value_mln,
       ROUND(next_value, 0) AS next_month_mln,
       ROUND(100 * (next_value / mobile_banking_value - 1), 1) AS change_next_month_pct
FROM (
    SELECT month_start, mobile_banking_value,
           LEAD(mobile_banking_value) OVER (ORDER BY month_start) AS next_value
    FROM vw_payments_monthly WHERE month_start >= DATE '2024-01-01'
) t
WHERE next_value < mobile_banking_value * 0.95
ORDER BY change_next_month_pct;

-- -----------------------------------------------------------------------------
-- Q20  Above-trend months: POS value vs its own 12-month trailing average (window),
--      restricted to months above the 2024 monthly average (scalar subquery)
-- -----------------------------------------------------------------------------
SELECT month_start, pos_value, trailing_12m_avg, ROUND(100 * (pos_value / trailing_12m_avg - 1), 1) AS gap_pct
FROM (
    SELECT month_start,
           ROUND(noncash_pos_value, 1) AS pos_value,
           ROUND(AVG(noncash_pos_value) OVER (ORDER BY month_start ROWS BETWEEN 12 PRECEDING AND 1 PRECEDING), 1) AS trailing_12m_avg
    FROM vw_payments_monthly
) s
WHERE month_start >= DATE '2025-01-01'
  AND pos_value > (SELECT AVG(noncash_pos_value) FROM vw_payments_monthly WHERE year = 2024)
ORDER BY month_start;

-- -----------------------------------------------------------------------------
-- Q21  International benchmarking: account and debit card ownership, latest Findex wave
-- -----------------------------------------------------------------------------
WITH latest AS (
    SELECT b.*, RANK() OVER (PARTITION BY iso3, indicator_code ORDER BY survey_year DESC) AS rk
    FROM fact_benchmark b
)
SELECT c.country_name,
       MAX(l.value_pct) FILTER (WHERE indicator_code = 'FX.OWN.TOTL.ZS') AS account_ownership_pct,
       MAX(l.value_pct) FILTER (WHERE indicator_code = 'fin2.t.d')       AS debit_card_ownership_pct,
       MAX(l.value_pct) FILTER (WHERE indicator_code = 'IT.NET.USER.ZS') AS internet_users_pct,
       ROUND(MAX(l.value_pct) FILTER (WHERE indicator_code = 'IT.NET.USER.ZS')
           - MAX(l.value_pct) FILTER (WHERE indicator_code = 'FX.OWN.TOTL.ZS'), 1) AS connectivity_minus_account_gap_pp
FROM latest l JOIN dim_country c USING (iso3)
WHERE rk = 1
GROUP BY c.country_name
ORDER BY account_ownership_pct DESC;

-- -----------------------------------------------------------------------------
-- Q22  Catch-up speed: change in account ownership since 2017 (pp per year)
-- -----------------------------------------------------------------------------
SELECT c.country_name,
       MAX(value_pct) FILTER (WHERE survey_year = 2017)                         AS acct_2017,
       MAX(value_pct) FILTER (WHERE survey_year = 2024)                         AS acct_2024,
       ROUND((MAX(value_pct) FILTER (WHERE survey_year = 2024)
            - MAX(value_pct) FILTER (WHERE survey_year = 2017)) / 7.0, 2)       AS pp_per_year
FROM fact_benchmark b JOIN dim_country c USING (iso3)
WHERE indicator_code = 'FX.OWN.TOTL.ZS'
GROUP BY c.country_name
ORDER BY pp_per_year DESC;

-- -----------------------------------------------------------------------------
-- Q23  Card turnover intensity relative to GDP (nominal; not a share of GDP -
--      card flows include transfers and are gross, GDP is value added)
-- -----------------------------------------------------------------------------
SELECT m.year,
       ROUND(m.gdp_nominal_mln_azn, 0)                       AS gdp_mln_azn,
       ROUND(a.card_value, 0)                                AS card_turnover_mln,
       ROUND(100 * a.card_value / m.gdp_nominal_mln_azn, 1)  AS card_turnover_to_gdp_pct,
       ROUND(m.cpi_inflation_pct, 1)                         AS cpi_inflation_pct
FROM fact_macro_annual m
JOIN (SELECT year, SUM(txn_all_value) AS card_value FROM vw_payments_monthly GROUP BY year HAVING COUNT(*) = 12) a USING (year)
WHERE m.year >= 2019
ORDER BY m.year;
