<p align="center"><img src="assets/project_banner.png" alt="Azerbaijan Banking, Fintech & E-commerce Market Intelligence" width="100%"></p>

<p align="center">
<img src="https://img.shields.io/badge/Python-3.13-2563EB?logo=python&logoColor=white" alt="Python">
<img src="https://img.shields.io/badge/PostgreSQL-16-14B8A6?logo=postgresql&logoColor=white" alt="PostgreSQL">
<img src="https://img.shields.io/badge/Power%20BI-implementation%20package-F59E0B?logo=powerbi&logoColor=white" alt="Power BI">
<img src="https://img.shields.io/badge/tests-21%20passed-10B981" alt="Tests">
<img src="https://img.shields.io/badge/data-official%20public%20statistics-64748B" alt="Data">
</p>

# Azerbaijan Banking, Fintech & E-commerce Market Intelligence
**Cashless Payment Trends, Digital Commerce and Strategic Growth Opportunities**

An end-to-end market-intelligence case study built on official statistics from the Central Bank of Azerbaijan (CBAR), the State Statistical Committee (SSC) and the World Bank. It is designed around the **Data Analyst (Ecosystem Analytics)** role at the Bir ecosystem.

> 📁 **Start here:** [`PROJECT_MANIFEST.md`](PROJECT_MANIFEST.md) maps every component to its file. Power BI assembly guide: [`power_bi/README.md`](power_bi/README.md).

> **Independent portfolio project** by **Marhamat Ismayilov**. It uses public data only. It is not an official Bir project, and no internal or confidential data were used.

---

## 1. The business question

The Bir ecosystem (Birbank, Birmarket, m10, MilliÖn, plus partners BakıKart and Trendyol Azerbaijan) operates across payments, banking and commerce. This project builds the outward-facing view such an ecosystem needs:

> *How fast is Azerbaijan moving from cash to digital payments and e-commerce, what is driving it, how does it compare with peer markets, and where are the opportunities?*

| # | Research question | Answer quality |
|---|---|---|
| RQ1 | How is Azerbaijan moving from cash to cashless payments? | Strong |
| RQ2 | How has electronic retail trade developed? | Moderate |
| RQ3 | How are banking, payment infrastructure and digital banking evolving? | Moderate |
| RQ4 | What trends exist in e-money, mobile and internet banking? | Moderate |
| RQ5 | Is e-retail growth associated with cashless payment growth? | Tested: **inconclusive** (n = 12) |
| RQ6 | How does Azerbaijan compare with Georgia, Kazakhstan, Türkiye? | Moderate |
| RQ7 | What opportunities arise for the Bir ecosystem? | Evidence-based hypotheses |
| RQ8 | Which indicators should be monitored monthly? | Strong |

## 2. Verified key findings

| | Finding | Evidence |
|---|---|---|
| 💳 | **Card turnover grew 6.3x** from AZN 23.8 bn (2019) to **AZN 150.8 bn (2025)**. Growth is now maturing: **+7.0%** YoY in Jan–Oct 2026, and October was flat. | CBAR 4.5, SQL Q01/Q04 |
| 🔄 | The **cashless share** of domestic card value rose from **10% (2016) to 67.6% (2025)**; Mann-Kendall τ = 0.94, p < 0.001. | H1 |
| 👥 | **66.6% of non-cash card value is card-to-card P2P** (44.6% in 2022). In-store POS is only 12.8%. | SQL Q05 |
| 🏧 | **Card cash withdrawals plateaued in 2026** (–0.2% YoY; H4 p = 0.008), while cash in circulation (M0) still grew ~12.5%. | H4, M0 reports |
| 🛒 | Official **e-retail: AZN 285 mln (2025), +72% real, but only 0.42% of retail**. Card payments for goods online are **~10x** larger. | SSC 2.64, Q13 |
| 🧑‍💼 | **Individual entrepreneurs** are the fastest-growing bank customer segment (**+21% CAGR**, 2019–2025). | CBAR 4.7, Q15 |
| 📍 | The derived POS network **tripled, then shrank ~26% in 2026**, while operations per terminal reached records. | CBAR 4.6 (estimate) |
| 🌍 | **56% account ownership vs 79–87%** in Georgia, Kazakhstan and Türkiye, despite 90% internet use: the widest gap among peers. | Findex 2025 |

<p align="center"><img src="visuals/fintech/05_noncash_channel_mix.png" width="49%"> <img src="visuals/fintech/06_cash_vs_noncash_monthly.png" width="49%"></p>

## 3. Strategic recommendations (hypotheses for validation)

| # | Opportunity | Lead brand(s) | Priority |
|---|---|---|---|
| R1 | Convert P2P transfer flows into merchant payments (QR / request-to-pay) | Birbank, m10 | High |
| R2 | Micro-merchant acquiring + entrepreneur banking + revenue-based credit | Birbank Biznes, MilliÖn | High |
| R3 | Online goods growth through checkout credit / BNPL | Birmarket, Birbank | High |
| R4 | Capture residual cash demand (cash-in, savings, digital salaries) | m10, MilliÖn | Medium |
| R5 | Phone-only first accounts for unbanked adults | m10 → Birbank | Medium |
| R6 | Monthly Market Pulse with KPI triggers | Ecosystem analytics | Medium |

Each recommendation lists its evidence, mechanism, KPIs, risks and data needs in [`docs/strategic_recommendations.md`](docs/strategic_recommendations.md). The project makes no revenue, ROI or market-share projections.

## 4. Dashboard (Power BI implementation package)

Six 16:9 pages, specified to the pixel, with Power Query M, around 45 DAX measures, a star-schema model and a theme.
**No `.pbix` is included**, because Power BI Desktop was not available in the build environment. The images below are **design previews rendered from the project data** (Python/HTML), clearly labelled as such.

<p align="center"><img src="assets/dashboard_previews/page1_executive_market_overview.png" width="49%"> <img src="assets/dashboard_previews/page3_cashless_payments_fintech.png" width="49%"></p>
<p align="center"><img src="assets/dashboard_previews/page4_e-commerce_market_intelligence.png" width="49%"> <img src="assets/dashboard_previews/page6_strategic_opportunities_market_pulse.png" width="49%"></p>

Build guide: [`docs/dashboard_documentation.md`](docs/dashboard_documentation.md) · DAX: [`power_bi/dax_measures.md`](power_bi/dax_measures.md) · Layouts: [`power_bi/dashboard/page_layouts.md`](power_bi/dashboard/page_layouts.md)

## 5. Statistical findings

| Hypothesis | Method | Result | Decision |
|---|---|---|---|
| H1 Cashless share increased | Mann-Kendall + Sen slope; OLS-HAC (82 months) | τ = 0.94; +8.7 pp/yr | Supported |
| H2 E-retail growth ~ POS payment growth | Spearman, annual log growth (12 years) | ρ = –0.25, p = 0.44 | Inconclusive (low power) |
| H3 Terminal growth ~ POS payment growth | YoY OLS, Newey-West SE (70 months) | β = –0.82, p = 0.007 | Negative association |
| H4 Card cash growth slowed in 2026 | Mann-Whitney U (12 + 10 months) | 8.1% → 0.5%, p = 0.008, d = 0.87 | Supported |

**Forecast:** four models were back-tested on 12 hold-out months. None beat the seasonal-naive baseline on MAPE (8.7%), so the Holt-Winters forecast is published as a **monitoring band** with 80%/95% intervals.

<p align="center"><img src="visuals/statistical_analysis/16_card_turnover_forecast.png" width="70%"></p>

## 6. Data sources

| Dataset | Publisher | Frequency | Coverage |
|---|---|---|---|
| Table 4.5 Payment card transactions | CBAR | Monthly | 2010-01 → 2026-10 |
| Table 4.6 Payment cards & terminals | CBAR | Monthly | 2010-01 → 2026-10 |
| Table 4.7 Bank accounts & e-banking | CBAR | Monthly | 2009-12 → 2026-10 (e-banking 2022+) |
| Table 4.12 Electronic money | CBAR | Monthly | 2026-01 → 2026-10 |
| Table 2.64 Electronic retail trade | SSC | Annual | 2013 → 2025 |
| GDP, CPI, population, internet use | World Bank WDI | Annual | 2015 → 2025 |
| Account & debit-card ownership | World Bank Global Findex 2025 | Survey waves | 2011 → 2024 |
| M0, competitor facts | News reports of CBAR data; company sites | Point values | 2025–2026 |

Full register with URLs and access dates: [`data/source_register.csv`](data/source_register.csv). The five original source spreadsheets are omitted from this public release because their redistribution terms have not been confirmed. See [raw data setup](data/raw/README.md) to download them from the publishers before rebuilding the analysis. Cleaned and derived project outputs are included.

## 7. Workflow and architecture

<p align="center"><img src="assets/diagrams/project_workflow.png" width="90%"></p>

<details><summary><b>Database ERD (PostgreSQL star schema)</b></summary><p align="center"><img src="assets/diagrams/erd.png" width="90%"></p></details>

**Technology:** Python (pandas, NumPy, SciPy, statsmodels, Matplotlib, openpyxl, xlrd), PostgreSQL 16, Jupyter, Power BI (M/DAX), Node.js (docx, pptxgenjs), Playwright/Chrome, Graphviz.

## 8. Methodology highlights

- **Data audit first.** It found an inconsistent annual row (using it would have understated 2025 mobile banking by 88%), a unit mislabel and a 2016 methodology break. See [`docs/data_audit.md`](docs/data_audit.md).
- **Annual values are always re-derived** (flows = sum of 12 months; stocks = December). **2026 is compared like-for-like** (Jan–Oct), never treated as a full year.
- **Four e-commerce metrics are never interchanged:** official e-retail, online card payments, electronic payments and marketplace GMV/revenue.
- **No spurious correlation:** tests use growth rates and trend tests with HAC errors. Every test reports H0/H1, n, α, statistic, p-value, CI, effect size and limitations.
- **Labels everywhere:** official figure, derived calculation, estimate or hypothesis. See [`docs/methodology.md`](docs/methodology.md).

## 9. Repository structure

```text
azerbaijan-market-intelligence/
├── data/            raw/ (download instructions) · clean/ · processed/ · external/
│                    data_dictionary.csv · source_register.csv · field_translation_map.csv · transformation_log.csv
├── scripts/         ETL, analytics, charts, notebooks, previews, Market Pulse, report, update pipeline
├── src/             style.py (visual identity) · stats_analysis.py (tests & forecasting)
├── sql/             schema · import · validation · 23 analysis queries · query_results/ (one CSV per query)
├── notebooks/       01–07 executed Jupyter notebooks
├── visuals/         19 charts (PNG + SVG): banking, fintech, ecommerce, statistical_analysis, benchmarking, macro
├── power_bi/        README (assembly guide) · datasets · power_query/*.pq · dax_measures.md · measures.dax · data_model/ · theme.json · dashboard/
├── reports/         market_intelligence_report.docx/.pdf · market_pulse_report.pdf · executive_summary.pdf
├── presentation/    executive_presentation.pptx (+ build script)
├── docs/            methodology · data_audit · vacancy_alignment · competitive_intelligence ·
│                    strategic_recommendations · market_monitoring · database & dashboard documentation
├── assets/          banner · dashboard previews · diagrams
└── tests/           test_data_quality.py · quality_assurance_report.md
```

## 10. Installation and reproduction

```bash
git clone https://github.com/imerhemet816-lgtm/azerbaijan-market-intelligence.git azerbaijan-market-intelligence && cd azerbaijan-market-intelligence
python -m pip install -r requirements.txt
python -m playwright install chromium        # or use a local Chrome (scripts point to /usr/bin/google-chrome)

# 1) Rebuild data, charts, statistics, Market Pulse and dashboard previews from data/raw/
python scripts/update_market_data.py --skip-db

# 2) PostgreSQL (optional)
createdb az_market_intel
export PGDATABASE=az_market_intel PGHOST=localhost PGUSER=your_postgres_user
# PostgreSQL prompts for a password when required.
psql -f sql/database_schema.sql && psql -f sql/data_import.sql
psql -f sql/data_validation.sql && psql -f sql/market_analysis.sql

# 3) Notebooks, tests, documents
jupyter nbconvert --to notebook --execute --inplace notebooks/*.ipynb
pytest -q tests
npm install docx pptxgenjs && bash scripts/render_report.sh && node presentation/build_deck.js
```

Monthly refresh: drop the new CBAR files into `data/raw/` and run `python scripts/update_market_data.py`. See [`docs/market_monitoring.md`](docs/market_monitoring.md).

## 11. Limitations

- Card statistics cover card-based activity only. "Non-cash" includes P2P transfers.
- Banking balance-sheet data (assets, loans, deposits) were not in the provided datasets, so credit and deposit KPIs are not built.
- Official e-retail is annual (13 points), so RQ5 is underpowered. E-money covers 2026 only.
- ATM/POS counts are **derived estimates** from CBAR ratios. The 2026 POS contraction needs verification.
- M0 values come from news reports of CBAR data, because the primary file host was blocked in the build environment.
- Findex digital-payment indicators could not be retrieved through the API. Account and debit-card ownership are used instead.
- National statistics are never attributed to Birbank, Birmarket, m10 or any single company.

## 12. AI assistance disclosure

I used AI to brainstorm ideas and help choose the project’s direction. I carried out the analysis and implementation myself. Every number comes from executed code on the cited source files, SQL and Python results were reconciled by automated tests, and narrative text was checked against computed outputs. See [`tests/quality_assurance_report.md`](tests/quality_assurance_report.md).

## 13. Author

**Marhamat Ismayilov**: data analytics portfolio project, December 2026.
Vacancy alignment: [`docs/vacancy_alignment.md`](docs/vacancy_alignment.md)
