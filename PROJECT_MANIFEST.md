# Project Manifest: where everything is

| Requested component | Location | Status |
|---|---|---|
| Original datasets (5 official source files) | [Download instructions](data/raw/README.md) | Obtain from the publishers |
| Cleaned datasets | `data/clean/` (5 CSV) | Included |
| Processed analytical datasets | `data/processed/` (13 CSV: star-schema tables, panel, annual, YTD, stats, forecast) | Included |
| External / supplementary data | `data/external/` (macro, Findex benchmark, M0, competitor facts) | Included |
| Python data cleaning and ETL | `scripts/etl_config.py`, `data_cleaning.py`, `build_analytical_datasets.py`, `data_validation.py`, `data_extraction.py`, `update_market_data.py` | Executed |
| Field translation map and transformation log | `data/field_translation_map.csv`, `data/transformation_log.csv` | Included |
| Jupyter notebooks with executed outputs | `notebooks/01`–`07` (0 errors) | Executed |
| PostgreSQL schema | `sql/database_schema.sql` | Executed on PostgreSQL 16.15 |
| Data import | `sql/data_import.sql` | Executed |
| Analytical SQL queries (23) | `sql/market_analysis.sql` | Executed |
| SQL execution results | `sql/query_results/Q01…Q23_*.csv` + `market_analysis_output.txt` | Included |
| SQL validation results | `sql/data_validation.sql`, `sql/validation_results.txt`, `sql/query_results/validation_results.csv` | Executed |
| Entity Relationship Diagram | `assets/diagrams/erd.png` / `.svg` / `.dot` | Included |
| Statistical analysis & hypothesis tests (H1–H4) | `src/stats_analysis.py`, `notebooks/06_statistical_analysis.ipynb`, `data/processed/statistical_tests.csv` | Executed |
| Forecasting (4 models, back-test, intervals) | `data/processed/forecast_*.csv` | Executed |
| Analytical charts (19 × PNG + SVG) | `visuals/banking`, `fintech`, `ecommerce`, `statistical_analysis`, `benchmarking`, `macro` | Generated |
| Visual identity | `src/style.py`, `power_bi/theme.json` | Included |
| Power BI-ready datasets | `power_bi/datasets/` | Included |
| DAX measures | `power_bi/dax_measures.md`, `power_bi/measures.dax` | Included |
| Power Query M code | `power_bi/power_query/*.pq` | Included |
| Power BI data model | `power_bi/data_model/model_specification.md` | Included |
| Dashboard layouts | `power_bi/dashboard/page_layouts.md` | Included |
| Power BI theme JSON | `power_bi/theme.json` | Included |
| Power BI assembly guide | `power_bi/README.md`, `docs/dashboard_documentation.md` | Included |
| Dashboard previews (6 pages) | `assets/dashboard_previews/` | Generated (labelled previews; no `.pbix`) |
| README / requirements | `README.md`, `requirements.txt`, `.gitignore` | Included |
| Data dictionary | `data/data_dictionary.csv` (422 fields) | Included |
| Source register | `data/source_register.csv` | Included |
| Automated tests | `tests/test_data_quality.py` (21 passed, incl. SQL–Python reconciliation) | Executed |
| Quality assurance report | `tests/quality_assurance_report.md` | Included |
| Documentation | `docs/` (methodology, data audit, vacancy alignment, competitive intelligence, recommendations, monitoring, database, dashboard) | Included |
| **Supplementary:** report (Word/PDF), executive summary, Market Pulse | `reports/` | Included |
| **Supplementary:** executive presentation | `presentation/executive_presentation.pptx` | Included |

## Reproduce from scratch
```bash
pip install -r requirements.txt
python scripts/update_market_data.py --skip-db        # ETL → validation → analytics → charts → stats → Market Pulse → previews → tests
jupyter nbconvert --to notebook --execute --inplace notebooks/*.ipynb
psql -d az_market_intel -f sql/database_schema.sql -f sql/data_import.sql -f sql/data_validation.sql -f sql/market_analysis.sql
```
