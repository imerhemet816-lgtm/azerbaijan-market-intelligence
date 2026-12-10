-- =============================================================================
-- Azerbaijan Banking, Fintech & E-commerce Market Intelligence
-- PostgreSQL analytical schema (star schema, tested on PostgreSQL 16.15)
-- -----------------------------------------------------------------------------
-- Grain decisions
--   * fact_monthly_indicator : one row per month x indicator (CBAR tables 4.5,
--     4.6, 4.7, 4.12). Values stay in their published unit (see dim_indicator).
--   * fact_eretail_annual    : one row per year (SSC table 2.64) - annual grain,
--     deliberately NOT mixed into the monthly fact table.
--   * fact_macro_annual      : one row per year (World Bank WDI).
--   * fact_benchmark         : one row per country x survey year x indicator
--     (Global Findex survey waves - irregular years, never joined to months).
-- =============================================================================

DROP SCHEMA IF EXISTS ami CASCADE;
CREATE SCHEMA ami;
SET search_path TO ami;

-- ---------------------------------------------------------------- dimensions
CREATE TABLE dim_date (
    date_key     INTEGER     PRIMARY KEY,               -- YYYYMM
    month_start  DATE        NOT NULL UNIQUE,
    year         SMALLINT    NOT NULL CHECK (year BETWEEN 2000 AND 2100),
    quarter      SMALLINT    NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month        SMALLINT    NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name   CHAR(3)     NOT NULL,
    year_month   CHAR(7)     NOT NULL,
    is_q4        BOOLEAN     NOT NULL
);

CREATE TABLE dim_dataset (
    dataset_code  VARCHAR(20)  PRIMARY KEY,
    source_table  VARCHAR(40)  NOT NULL,
    dataset_name  VARCHAR(120) NOT NULL,
    publisher     VARCHAR(120) NOT NULL,
    frequency     VARCHAR(10)  NOT NULL CHECK (frequency IN ('monthly','annual')),
    source_url    TEXT         NOT NULL
);

CREATE TABLE dim_indicator (
    indicator_code     VARCHAR(60)  PRIMARY KEY,
    indicator_name     TEXT         NOT NULL,
    indicator_name_az  TEXT,
    dataset_code       VARCHAR(20)  NOT NULL REFERENCES dim_dataset(dataset_code),
    source_table       VARCHAR(40)  NOT NULL,
    unit               VARCHAR(40)  NOT NULL,
    measure_type       VARCHAR(10)  NOT NULL CHECK (measure_type IN ('flow','stock','ratio')),
    category           VARCHAR(40)  NOT NULL
);

CREATE TABLE dim_country (
    iso3          CHAR(3)      PRIMARY KEY,
    country_name  VARCHAR(60)  NOT NULL UNIQUE
);

-- ---------------------------------------------------------------- facts
CREATE TABLE fact_monthly_indicator (
    date_key        INTEGER      NOT NULL REFERENCES dim_date(date_key),
    indicator_code  VARCHAR(60)  NOT NULL REFERENCES dim_indicator(indicator_code),
    value           NUMERIC(20,6) NOT NULL,
    PRIMARY KEY (date_key, indicator_code)
);
CREATE INDEX ix_fmi_indicator ON fact_monthly_indicator (indicator_code, date_key);

CREATE TABLE fact_eretail_annual (
    year                     SMALLINT     PRIMARY KEY,
    eretail_turnover_th_azn  NUMERIC(14,1) NOT NULL CHECK (eretail_turnover_th_azn >= 0),
    volume_index_pct         NUMERIC(7,1)  CHECK (volume_index_pct > 0),
    share_of_retail_pct      NUMERIC(6,2)  CHECK (share_of_retail_pct BETWEEN 0 AND 100)
);

CREATE TABLE fact_macro_annual (
    year                  SMALLINT      PRIMARY KEY,
    gdp_nominal_mln_azn   NUMERIC(14,1) CHECK (gdp_nominal_mln_azn > 0),
    gdp_real_growth_pct   NUMERIC(8,4),
    cpi_inflation_pct     NUMERIC(8,4),
    population            BIGINT        CHECK (population > 0),
    internet_users_pct    NUMERIC(6,2)  CHECK (internet_users_pct BETWEEN 0 AND 100)
);

CREATE TABLE fact_benchmark (
    iso3            CHAR(3)       NOT NULL REFERENCES dim_country(iso3),
    survey_year     SMALLINT      NOT NULL,
    indicator_code  VARCHAR(30)   NOT NULL,
    indicator_name  TEXT          NOT NULL,
    value_pct       NUMERIC(7,2)  NOT NULL CHECK (value_pct BETWEEN 0 AND 100),
    source_url      TEXT          NOT NULL,
    PRIMARY KEY (iso3, survey_year, indicator_code)
);

-- ---------------------------------------------------------------- analytical view
-- Wide monthly view of the most-used indicators (pivot with FILTER).
CREATE VIEW vw_payments_monthly AS
SELECT d.date_key, d.month_start, d.year, d.month,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'txn_all_value')               AS txn_all_value,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'txn_all_count')               AS txn_all_count,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'dom_cash_atm_value')          AS cash_atm_value,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'dom_cash_pos_value')          AS cash_pos_value,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'dom_cash_atm_count')          AS cash_atm_count,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'dom_noncash_atm_value')       AS noncash_atm_value,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'dom_noncash_pos_value')       AS noncash_pos_value,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'dom_noncash_pos_count')       AS noncash_pos_count,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'dom_noncash_pos_contactless_count') AS contactless_pos_count,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'dom_noncash_online_value')    AS online_value,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'dom_noncash_selfservice_value') AS selfservice_value,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'dom_ecom_goods_value')        AS ecom_goods_value,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'dom_ecom_services_value')     AS ecom_services_value,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'dom_card_to_card_value')      AS card_to_card_value,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'cards_total')                 AS cards_total,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'cards_contactless')           AS cards_contactless,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'people_per_atm')              AS people_per_atm_th,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'people_per_pos')              AS people_per_pos_th,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'internet_banking_value')      AS internet_banking_value,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'mobile_banking_value')        AS mobile_banking_value,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'mobile_banking_count')        AS mobile_banking_count,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'customers_total')             AS customers_total,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'accounts_total')              AS accounts_total,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'emoney_total_value')          AS emoney_total_value,
       MAX(f.value) FILTER (WHERE f.indicator_code = 'emoney_ecom_value')           AS emoney_ecom_value
FROM dim_date d
JOIN fact_monthly_indicator f USING (date_key)
GROUP BY d.date_key, d.month_start, d.year, d.month;

COMMENT ON VIEW vw_payments_monthly IS
  'Wide monthly pivot of key CBAR indicators. Units: values in million AZN, counts in thousand transactions, cards in thousands.';
