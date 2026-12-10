# Data Audit Report

Audit date: 2026-12-09. Executable version: `notebooks/01_data_audit.ipynb`. Cleaning log: `data/transformation_log.csv`.

## 1. Dataset overview

| # | Workbook (original file) | Sheet | Rows × cols | Merged ranges | Frequency | Coverage (monthly) | Indicators used |
|---|---|---|---|---|---|---|---|
| 1 | CBAR Table 4.5 – Payment card transactions (`790aacbd….xlsx`) | 4.5 | 241 × 145 | 224 | Monthly + annual rows | 2010-01 → 2026-10 (annual 2008-09) | 42 of 70 populated columns |
| 2 | CBAR Table 4.6 – Payment cards & terminals (`9347497….xlsx`) | 4.6 | 232 × 15 | 20 | Monthly + annual | 2010-01 → 2026-10 | 14 |
| 3 | CBAR Table 4.12 – Electronic money (`3a5fbf15….xlsx`) | 4.12 | 35 × 19 | 46 | Monthly | 2026-01 → 2026-10 only | 14 |
| 4 | CBAR Table 4.7 – Bank accounts & e-banking (`638c462b….xlsx`) | 4.7 | 237 × 16 | 41 | Monthly + annual | 2009-12 → 2026-10 (e-banking from 2022-01) | 15 |
| 5 | SSC Table 2.64 – Electronic retail trade (`002_64.xls`, legacy BIFF, read with `xlrd`) | 2,64 | 17 × 5 | n/a | Annual | 2013 → 2025 | 3 |

**Structure common to CBAR files:** bilingual multi-level headers (Azerbaijani rows 5–9, English rows 10–14), 3–5 header levels with merged cells, a year header row followed by twelve month rows, and footnotes at the bottom ("Azerpost LLC included since 2016", source line, account-closure note). Month labels appear as `'01'` strings, integers (`1`–`9` in 2016 in Table 4.6), `'04*'` (footnoted) and `'dekabr'` (Table 4.7, 2009).

**Measurement units:** values in million AZN, counts in thousand transactions, cards in thousand units, customers and accounts in persons/units, terminal ratios in thousand persons per terminal, and averages in AZN. E-retail is in thousand AZN.

**Stock vs flow:** cards, customers and accounts are end-of-period stocks. Transactions and e-banking are monthly flows. Table 4.6 holds CBAR-computed ratios and monthly averages, which are never summed.

## 2. Data-quality findings

| ID | Issue | Evidence | Severity | Decision |
|---|---|---|---|---|
| DQ-01 | Multi-level merged headers; column meaning depends on header hierarchy | 224 merged ranges in Table 4.5 | High (parsing) | Columns mapped explicitly by position in `scripts/etl_config.py`, verified against both language headers |
| DQ-02 | Annual rows mixed with monthly rows | 18 annual rows in 4.5 | Medium | Annual rows excluded; annual values re-derived (flows = sum of 12 months; stocks = December) |
| DQ-03 | **Inconsistent annual rows in Table 4.7:** 2022–2024 e-banking annual rows = sum of months, 2025 annual row = December value (e.g. mobile banking value 8,711 vs 73,040 sum) | notebook 01 | High (would understate 2025 by 88%) | Annual values always derived from months |
| DQ-04 | **Unit mislabel in Table 4.6 col. 11:** English header says "thousand manat", Azerbaijani header says "manat"; arithmetic (ops × average value = 7,941 ≈ published 7,941) confirms AZN | `etl_config.py` note | Medium | Unit corrected to AZN |
| DQ-05 | Methodology break 2016: Azerpost LLC included | footnote | Medium | Trend analysis starts 2016+ (cashless share) and 2020+ (panel) |
| DQ-06 | People per *trade/service* POS < people per *all* POS in 3 months (2023-08, 2024-04, 2026-08); trade POS is a subset so the ratio should be ≥ | SQL V11 | Low | Kept as published, flagged; trade-POS ratio not used in KPIs |
| DQ-07 | Customers: individuals + legal entities ≠ total in 7 months (one 82,818 gap in 2010-09; others ±1–214), all before 2016 | SQL V07 | Low | Outside analysis window; documented |
| DQ-08 | One blank cell: `ops_per_1000_cards_value` 2011-10 | SQL V01 | Low | Left NULL, not imputed |
| DQ-09 | Account closures in 2025-04 (footnote `*`): inactive accounts closed under new regulation; customers fell 15.58 mln from 16.20 mln | Table 4.7 footnote | Medium | Kept; flagged in the transformation log; customer YoY around April 2025 interpreted with care |
| DQ-10 | Precision change: some 2025–2026 e-banking months are published as integers (e.g. 2576 vs 2158.77) | Table 4.7 | Low | Kept as published |
| DQ-11 | Structural missing values: sub-series start later (online payments 2016-01, contactless 2016-01, self-service 2020-06, e-commerce/P2P split 2022-01, e-banking 2022-01) | transformation log | Medium | NULL, never zero-filled; ratios computed only where both parts exist |
| DQ-12 | E-money table covers only 10 months (2026) | Table 4.12 | High for trends | Used for structure only, no trend tests |
| DQ-13 | E-retail share published to 2 decimals | Table 2.64 | Low | Derived total retail turnover carries an error band of ±1.2% (2025) to ±50% (2013); column `retail_derivation_rel_error_pct` |
| DQ-14 | Derived POS terminal count fell 26% between Dec 2025 and Oct 2026 | Table 4.6 ratios | Medium (interpretation) | Reported as derived; recommend verifying with CBAR methodology notes |

**Reconciliation results** (all executed, see `sql/validation_results.txt`):
- Total card value = domestic components + abroad: max relative gap **0.004%** (PASS).
- Online payments = goods + services + card-to-card (2022+): max gap 0.18 thousand transactions (PASS).
- Debit + credit = total transactions; e-money components = total; contactless ≤ POS (PASS).
- No duplicate months; no missing months inside the analysis window.

## 3. Cleaning decisions

1. Only monthly observations are kept from CBAR files; annual figures are recomputed.
2. Original values are preserved. No outliers are removed: CBAR values are administrative, and spikes (e.g. December) are real.
3. No imputation of missing months or structurally missing sub-series.
4. Field names are translated to English snake_case; original Azerbaijani labels are kept in `data/field_translation_map.csv`.
5. Derived estimates (terminal counts, population interpolation, total retail) are labelled *estimate* everywhere.

## 4. Analytical limitations

- Card statistics measure **card-based** activity. Account-to-account transfers outside cards and cash use outside ATMs/POS are not observed.
- "Non-cash" includes card-to-card P2P transfers (two-thirds of value), which are not purchases.
- There are no official monthly e-commerce turnover figures. E-retail is annual and narrowly defined.
- Banking balance-sheet data (assets, loans, deposits) and CBAR monetary aggregates were not among the provided files, and the download host was blocked in the build environment.
- National statistics cannot be attributed to Birbank, m10, Birmarket or any single company.

## 5. Research opportunities supported

| Research question | Support | Data |
|---|---|---|
| RQ1 Cashless transition | Strong | 4.5 monthly 2016–2026 |
| RQ2 E-commerce development | Moderate (annual official + monthly card proxy from 2022) | 2.64, 4.5 |
| RQ3 Banking & infrastructure | Moderate (customers, accounts, cards, terminals; no balance sheet) | 4.5, 4.6, 4.7 |
| RQ4 Fintech / e-banking / e-money | Moderate (e-banking 2022+, e-money 2026 only) | 4.7, 4.12 |
| RQ5 Statistical relationship e-retail ↔ cashless | Weak (n = 12 annual) – tested, reported as inconclusive | 2.64, 4.5 |
| RQ6 International benchmarking | Moderate (Findex account & debit card; internet) | World Bank |
| RQ7 Opportunities | Supported as hypotheses | all |
| RQ8 Monitoring | Strong | 4.5–4.12 monthly |
