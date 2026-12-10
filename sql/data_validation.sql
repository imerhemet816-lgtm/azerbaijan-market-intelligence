-- =============================================================================
-- Data validation checks. Every check returns one row:
--   check_id | check_name | failing_rows | status ('PASS' when failing_rows = 0)
-- =============================================================================
SET search_path TO ami;

WITH checks AS (
    -- V01: no month gaps per indicator between its first and last observation
    SELECT 'V01' AS check_id, 'No missing months inside each indicator series (known: 1 blank source cell, DQ-08)' AS check_name,
           COALESCE(SUM(expected - actual), 0) AS failing_rows
    FROM (
        SELECT indicator_code,
               COUNT(*) AS actual,
               ((MAX(date_key)/100 - MIN(date_key)/100) * 12 + (MAX(date_key)%100 - MIN(date_key)%100) + 1) AS expected
        FROM fact_monthly_indicator GROUP BY indicator_code
    ) s
    UNION ALL
    -- V02: flow values must be non-negative
    SELECT 'V02', 'Flow indicators are non-negative', COUNT(*)
    FROM fact_monthly_indicator f JOIN dim_indicator i USING (indicator_code)
    WHERE i.measure_type = 'flow' AND f.value < 0
    UNION ALL
    -- V03: accounting identity - total card transactions = domestic components + abroad (value)
    SELECT 'V03', 'Card value identity: total = domestic components + abroad (relative diff > 0.01%)', COUNT(*)
    FROM (
        SELECT date_key,
               MAX(value) FILTER (WHERE indicator_code='txn_all_value') AS total,
               COALESCE(SUM(value) FILTER (WHERE indicator_code IN ('dom_cash_atm_value','dom_cash_pos_value',
                    'dom_noncash_atm_value','dom_noncash_pos_value','dom_noncash_online_value',
                    'dom_noncash_selfservice_value','abroad_total_value')),0) AS parts
        FROM fact_monthly_indicator WHERE date_key >= 201601 GROUP BY date_key
    ) x WHERE ABS(total - parts) > 0.0001 * total
    UNION ALL
    -- V04: online payments = e-commerce goods + e-commerce services + card-to-card transfers (count, from 2022)
    SELECT 'V04', 'Online count identity: online = goods + services + card-to-card (|diff| > 1 thousand)', COUNT(*)
    FROM (
        SELECT date_key,
               MAX(value) FILTER (WHERE indicator_code='dom_noncash_online_count') AS online,
               SUM(value) FILTER (WHERE indicator_code IN ('dom_ecom_goods_count','dom_ecom_services_count','dom_card_to_card_count')) AS parts
        FROM fact_monthly_indicator WHERE date_key >= 202201 GROUP BY date_key
    ) x WHERE ABS(online - parts) > 1
    UNION ALL
    -- V05: debit + credit = total transactions (count)
    SELECT 'V05', 'Debit + credit transactions = total (count, |diff| > 1 thousand)', COUNT(*)
    FROM (
        SELECT date_key,
               MAX(value) FILTER (WHERE indicator_code='txn_all_count') AS total,
               SUM(value) FILTER (WHERE indicator_code IN ('debit_txn_count','credit_txn_count')) AS parts
        FROM fact_monthly_indicator GROUP BY date_key
        HAVING MAX(value) FILTER (WHERE indicator_code='txn_all_count') IS NOT NULL
    ) x WHERE ABS(total - parts) > 1
    UNION ALL
    -- V06: contactless POS is a subset of POS non-cash payments
    SELECT 'V06', 'Contactless POS count <= total POS non-cash count', COUNT(*)
    FROM vw_payments_monthly WHERE contactless_pos_count > noncash_pos_count
    UNION ALL
    -- V07: customers - individuals + legal entities = total
    SELECT 'V07', 'Bank customers: individuals + legal entities = total (known source issue DQ-07, all pre-2016)', COUNT(*)
    FROM (
        SELECT date_key,
               MAX(value) FILTER (WHERE indicator_code='customers_total') AS total,
               SUM(value) FILTER (WHERE indicator_code IN ('customers_individuals','customers_legal_entities')) AS parts
        FROM fact_monthly_indicator GROUP BY date_key
    ) x WHERE total IS NOT NULL AND ABS(total - parts) > 0
    UNION ALL
    -- V08: e-money components sum to total value (cash + terminal + online)
    SELECT 'V08', 'E-money value: cash + terminals + online = total (|diff| > 0.01)', COUNT(*)
    FROM (
        SELECT date_key,
               MAX(value) FILTER (WHERE indicator_code='emoney_total_value') AS total,
               SUM(value) FILTER (WHERE indicator_code IN ('emoney_cash_value','emoney_terminal_value','emoney_online_value')) AS parts
        FROM fact_monthly_indicator GROUP BY date_key
        HAVING MAX(value) FILTER (WHERE indicator_code='emoney_total_value') IS NOT NULL
    ) x WHERE ABS(total - parts) > 0.01
    UNION ALL
    -- V09: e-retail share within 0-100 and turnover positive
    SELECT 'V09', 'E-retail share in valid range and turnover positive', COUNT(*)
    FROM fact_eretail_annual WHERE share_of_retail_pct NOT BETWEEN 0 AND 100 OR eretail_turnover_th_azn <= 0
    UNION ALL
    -- V10: every fact row maps to a known indicator and date (orphans)
    SELECT 'V10', 'No orphan fact rows', COUNT(*)
    FROM fact_monthly_indicator f
    LEFT JOIN dim_indicator i USING (indicator_code)
    LEFT JOIN dim_date d USING (date_key)
    WHERE i.indicator_code IS NULL OR d.date_key IS NULL
    UNION ALL
    -- V11: trade-and-service POS ratio consistency (people per trade POS >= people per POS)
    --      Expected to FLAG known source inconsistencies (documented as DQ-06).
    SELECT 'V11', 'People per trade/service POS >= people per POS (known source issue DQ-06)', COUNT(*)
    FROM (
        SELECT date_key,
               MAX(value) FILTER (WHERE indicator_code='people_per_pos') AS all_pos,
               MAX(value) FILTER (WHERE indicator_code='people_per_pos_trade') AS trade_pos
        FROM fact_monthly_indicator GROUP BY date_key
    ) x WHERE trade_pos < all_pos - 0.0005
)
SELECT check_id, check_name, failing_rows,
       CASE WHEN failing_rows = 0 THEN 'PASS'
            WHEN check_id IN ('V01','V07','V11') THEN 'WARN - source issue documented'
            ELSE 'FAIL' END AS status
FROM checks ORDER BY check_id;
