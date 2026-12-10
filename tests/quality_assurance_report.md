# Quality Assurance Report

Review date: 2026-12-09 · Environment: Linux, Python 3.13, PostgreSQL 16.15, Node 22, LibreOffice (rendering), headless Chrome.
Status legend: **PASS** = verified by execution or inspection · **FAIL** · **NOT TESTED** · **NOT APPLICABLE**.

## Data quality
| Check | Status | Evidence |
|---|---|---|
| Data authenticity: five official files supplied by the author; titles verified against CBAR/SSC table headers | PASS | `data/raw/`, notebook 01 |
| Source traceability: URL + access date for every source | PASS | `data/source_register.csv` |
| Missing values handled (structural NULLs, no imputation) | PASS | `tests` P11, `test_no_zero_filled_structural_gaps` |
| Duplicate handling (no duplicate months) | PASS | P01, SQL V01 |
| Date consistency (continuous monthly index) | PASS | P01 |
| Unit consistency (incl. DQ-04 correction) | PASS | `test_dq04_pos_value_unit_is_azn` |
| Currency consistency (all AZN) | PASS | data dictionary |
| Transformation accuracy (identities ≤ 0.01%) | PASS | P03–P06, SQL V03–V08 |
| Correct aggregation (flows summed, stocks = December, 2026 not annualised) | PASS | `test_annual_*`, `test_incomplete_year_not_treated_as_full` |
| No double counting (sub-items such as contactless and P2P never added to their parents) | PASS | SQL V04/V06, code review |
| Known source inconsistencies (DQ-06/07/08) | PASS (documented as WARN) | `sql/validation_results.txt` |

## Technical quality
| Check | Status | Evidence |
|---|---|---|
| Python scripts execute end-to-end | PASS | `python scripts/update_market_data.py` completed |
| Jupyter notebooks run (7/7, 0 errors) | PASS | executed with nbconvert |
| SQL syntax correct; schema, import and validation run with ON_ERROR_STOP | PASS | PostgreSQL 16.15 |
| SQL queries produce expected results (23/23 executed) | PASS | `sql/query_results/market_analysis_output.txt` |
| SQL and Python calculations reconcile | PASS | 3 pytest SQL tests (turnover, cashless share, row count) |
| DAX formulas logically correct | NOT TESTED in Power BI (unavailable); logic reviewed against SQL targets | `power_bi/dax_measures.md` §8 |
| Power Query M | NOT TESTED in Power BI; column names checked against the CSV headers | `power_bi/power_query/` |
| Data relationships appropriate (grains separated) | PASS | ERD, model specification |
| Required libraries documented | PASS | `requirements.txt` |
| File paths reproducible (relative to the repo root) | PASS (preview/PDF scripts expect a Chrome binary at `/usr/bin/google-chrome`; edit if different) | scripts |
| `scripts/data_extraction.py` downloads | NOT TESTED (source hosts blocked by the build network policy) | script header |
| Automated tests | PASS: 21/21 | `pytest -q tests` |

## Statistical quality
| Check | Status | Evidence |
|---|---|---|
| Assumptions stated per test (incl. ADF stationarity for H3) | PASS | `data/processed/statistical_tests.csv` |
| Sample sizes reported; power limits stated (H2 MDE \|r\| = 0.73) | PASS | notebook 06 |
| P-values, CIs and effect sizes computed by code | PASS | `src/stats_analysis.py` |
| Time-series treatment (growth rates, HAC SE, no level-on-level correlation) | PASS | methodology |
| Forecast evaluation (chronological split, baselines, MAE/RMSE/MAPE, intervals) | PASS | `forecast_model_comparison.csv` |
| No unsupported causal claims | PASS | text review of report, deck and README |

## Business quality
| Check | Status | Evidence |
|---|---|---|
| Relevance to the Bir vacancy (verified via hellojob.az copy) | PASS | `docs/vacancy_alignment.md` |
| Correct interpretation (e.g. P2P inside "cashless"; e-commerce metrics separated) | PASS | report §6–7 |
| Evidence-based recommendations with KPIs, risks and data needs | PASS | `docs/strategic_recommendations.md` |
| Competitive comparisons use verified, dated facts only; no invented scores | PASS | `competitive_intelligence.csv` |
| Facts vs estimates vs hypotheses distinguished | PASS | methodology §8 |
| No invented company-level metrics | PASS | review |

## Visual quality
| Check | Status | Evidence |
|---|---|---|
| Consistent palette and typography (Inter in charts/previews; Calibri in deck for Office fidelity) | PASS | `src/style.py`, `theme.json` |
| Chart values correct (charts generated from processed data) | PASS | code |
| Readable labels, no overlap or cropping (all 19 charts, 6 previews, 12 slides, report pages inspected; issues fixed and re-rendered) | PASS | visual review |
| Professional dashboard layout (16:9, aligned grid) | PASS (previews) | `assets/dashboard_previews/` |
| Deck passes structural validation | PASS | `validate.py`: all validations passed |

## File quality
| Check | Status | Evidence |
|---|---|---|
| Generated files open (DOCX via pandoc/LibreOffice, PPTX via python-pptx/LibreOffice, PDFs via pdfinfo) | PASS | QA run |
| Internal Markdown links resolve | PASS | link checker run on README and docs |
| No empty or corrupted files | PASS | `test_deliverables_exist_and_nonempty` |
| No fabricated deliverables (no `.pbix`; previews labelled as previews) | PASS | — |
| Native Power BI `.pbix` | NOT APPLICABLE (tool unavailable; implementation package provided instead) | `docs/dashboard_documentation.md` |

## Known residual limitations
1. Power BI report must be assembled manually (2–3 h) from the package.
2. M0 figures are secondary reports of CBAR data. Replace them with the primary CBAR monetary file where downloadable.
3. Findex digital-payment indicators were not retrievable via the API in this environment.
4. The derived POS contraction in 2026 should be confirmed with CBAR before external use.
