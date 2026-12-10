-- =============================================================================
-- Data import (run with psql from the repository root):
--   psql -d az_market_intel -f sql/database_schema.sql
--   psql -d az_market_intel -f sql/data_import.sql
-- Uses client-side \copy so no server file access is needed.
-- Source CSVs are produced by scripts/data_cleaning.py and
-- scripts/build_analytical_datasets.py
-- =============================================================================
SET search_path TO ami;

-- dim_date (CSV columns: date,date_key,year,quarter,month,month_name,year_month,is_q4)
CREATE TEMP TABLE stg_date (date DATE, date_key INT, year SMALLINT, quarter SMALLINT, month SMALLINT,
                            month_name CHAR(3), year_month CHAR(7), is_q4 BOOLEAN);
\copy stg_date FROM 'data/processed/dim_date.csv' WITH (FORMAT csv, HEADER true)
INSERT INTO dim_date (date_key, month_start, year, quarter, month, month_name, year_month, is_q4)
SELECT date_key, date, year, quarter, month, month_name, year_month, is_q4 FROM stg_date;

-- dim_dataset (static reference)
INSERT INTO dim_dataset VALUES
 ('card_txn',  'CBAR Table 4.5',  'Transactions with payment cards issued by resident statistical units', 'Central Bank of the Republic of Azerbaijan', 'monthly', 'https://uploads.cbar.az/assets/790aacbd78f4ad80287ff7360.xlsx'),
 ('terminals', 'CBAR Table 4.6',  'Statistics on operations with payment cards and terminals',            'Central Bank of the Republic of Azerbaijan', 'monthly', 'https://uploads.cbar.az/assets/9347497631ca6e8aa61eed6b9.xlsx'),
 ('accounts',  'CBAR Table 4.7',  'Structure of customers bank accounts and electronic banking',          'Central Bank of the Republic of Azerbaijan', 'monthly', 'https://uploads.cbar.az/assets/638c462b7ed4901d9c7666d50.xlsx'),
 ('emoney',    'CBAR Table 4.12', 'Expenditure transactions made using electronic money',                 'Central Bank of the Republic of Azerbaijan', 'monthly', 'https://uploads.cbar.az/assets/3a5fbf1579b8f2290912fc7b5.xlsx'),
 ('eretail',   'SSC Table 2.64',  'Main indicators of electronic retail trade turnover',                  'State Statistical Committee of Azerbaijan',  'annual',  'https://stat.gov.az/source/trade/az/002_64.xls');

\copy dim_indicator (indicator_code, indicator_name, indicator_name_az, dataset_code, source_table, unit, measure_type, category) FROM 'data/processed/dim_indicator.csv' WITH (FORMAT csv, HEADER true)

-- fact_monthly_indicator (CSV columns: date,indicator_code,value)
CREATE TEMP TABLE stg_fact (date DATE, indicator_code VARCHAR(60), value NUMERIC);
\copy stg_fact FROM 'data/processed/fact_monthly_indicator.csv' WITH (FORMAT csv, HEADER true)
INSERT INTO fact_monthly_indicator (date_key, indicator_code, value)
SELECT (EXTRACT(YEAR FROM date)::INT * 100 + EXTRACT(MONTH FROM date)::INT), indicator_code, value
FROM stg_fact;

-- fact_eretail_annual (CSV: year,eretail_turnover,eretail_volume_index,eretail_share_of_retail)
\copy fact_eretail_annual (year, eretail_turnover_th_azn, volume_index_pct, share_of_retail_pct) FROM 'data/clean/electronic_retail_trade_annual.csv' WITH (FORMAT csv, HEADER true)

-- fact_macro_annual
\copy fact_macro_annual (year, gdp_nominal_mln_azn, gdp_real_growth_pct, cpi_inflation_pct, population, internet_users_pct) FROM 'data/external/macro_azerbaijan_annual.csv' WITH (FORMAT csv, HEADER true, NULL '')

-- benchmark
CREATE TEMP TABLE stg_bench (country TEXT, iso3 CHAR(3), year SMALLINT, indicator_code TEXT, indicator_name TEXT,
                             value_pct NUMERIC, source TEXT, source_url TEXT);
\copy stg_bench FROM 'data/external/benchmark_findex_wdi.csv' WITH (FORMAT csv, HEADER true)
INSERT INTO dim_country (iso3, country_name) SELECT DISTINCT iso3, country FROM stg_bench;
INSERT INTO fact_benchmark (iso3, survey_year, indicator_code, indicator_name, value_pct, source_url)
SELECT iso3, year, indicator_code, indicator_name, value_pct, source_url FROM stg_bench;

ANALYZE;
SELECT 'dim_date' AS table_name, COUNT(*) FROM dim_date UNION ALL
SELECT 'dim_indicator', COUNT(*) FROM dim_indicator UNION ALL
SELECT 'fact_monthly_indicator', COUNT(*) FROM fact_monthly_indicator UNION ALL
SELECT 'fact_eretail_annual', COUNT(*) FROM fact_eretail_annual UNION ALL
SELECT 'fact_macro_annual', COUNT(*) FROM fact_macro_annual UNION ALL
SELECT 'fact_benchmark', COUNT(*) FROM fact_benchmark;
