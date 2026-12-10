# Vacancy-to-Project Competency Mapping

**Target role:** Data Analyst (Ecosystem Analytics), Bir ecosystem, Baku.
**Original posting:** https://careers.bir.az/vacancies/9189. The page renders client-side only and returned no text to automated retrieval on 2026-12-09.
**Verified copy used:** hellojob.az listing "Data Analyst (Ecosystem Analytics)", posted 17 July 2026, deadline 21 August 2026
(https://www.hellojob.az/vakansiya/data-analyst-ecosystem-analytics-7890, accessed 2026-12-09). An earlier Bir posting
(careers.bir.az/vacancies/8415, *Junior Data Analyst*) describes the same outward-facing mandate: "cash turnover dynamics,
e-commerce activity and banking sector trends".

## A. Explicitly stated requirements and responsibilities (paraphrased from the posting)

| Vacancy item | Where the project demonstrates it |
|---|---|
| Design independent research questions and hypotheses on cash turnover, e-commerce growth and banking/fintech dynamics in Azerbaijan **and comparable markets** | RQ1–RQ8 (README); H1–H4 in `notebooks/06_statistical_analysis.ipynb`; Georgia/Kazakhstan/Türkiye benchmark (`notebooks/07`) |
| Monitor, collect and synthesise external data (industry reports, competitors, regulation, macro indicators) | 5 official datasets + World Bank macro/Findex + competitor matrix (`data/source_register.csv`, `docs/competitive_intelligence.md`) |
| Turn observations into testable hypotheses, validate them, state business implications | Hypothesis tests with H0/H1, effect sizes, decisions and business interpretation; e.g. H4 "cash plateau" |
| Build decision-oriented decks and briefs for senior stakeholders | `presentation/executive_presentation.pptx`, `reports/executive_summary.pdf`, `reports/market_intelligence_report.pdf` |
| Track market positioning of Bir products (Birbank, Birmarket, m10) | Competitor matrix with verified, dated public facts; recommendations R1–R5 mapped to brands |
| Maintain recurring external market reports | `reports/market_pulse_report.pdf` + `scripts/update_market_data.py` + `docs/market_monitoring.md` |
| Feed market perspective into strategy, product and business planning | `docs/strategic_recommendations.md` (prioritised, with KPIs, risks and data needs) |
| Keep documented research (methods, sources, assumptions) | `docs/methodology.md`, `docs/data_audit.md`, transformation log, data dictionary |
| Working proficiency in **SQL** for independent extraction and validation | PostgreSQL star schema, 23 business queries, 11 validation checks, all executed (`sql/`) |
| Clear data visualisations and professional slide decks | 19 branded charts (PNG + SVG), 6-page dashboard spec and previews, executive deck |
| Background in market research / competitive intelligence / economic-financial analysis; exposure to payments, e-commerce, banking | Market sizing, nominal vs real growth, cash/M0 analysis, payment-channel economics |
| Fluent English (and Azerbaijani) | All deliverables in professional English; source parsing from Azerbaijani headers with a translation map |

## B. Additional analytical competencies selected for this project (not stated in the posting)

| Competency | Rationale |
|---|---|
| Python ETL (pandas, openpyxl, xlrd) with transformation log | Reproducible ingestion of messy official workbooks |
| Time-series statistics (Mann-Kendall, Sen slope, HAC regression, ADF) | Avoid spurious correlation in trending data |
| Forecasting with baselines and back-testing | Turns monitoring into forward-looking bands |
| Power BI data model, DAX and Power Query | Common BI stack in Azerbaijani banking; complements SQL |
| Data-quality engineering (identity checks, source-issue register) | Mirrors the "Data Governance" liaison duty described in the Bir junior posting |
| Visual identity / design system | Executive-ready output |

## C. Business purpose of each major component

| Component | Business purpose |
|---|---|
| Data audit and ETL | Trustworthy numbers; prevents errors like DQ-03 (88% understatement) reaching management |
| SQL database | Fast, repeatable answers to ad-hoc questions |
| Statistical analysis | Separates real shifts (cash plateau) from noise and seasonality |
| Benchmarking | Frames Azerbaijan's headroom against comparable markets |
| Competitive intelligence | Positions Bir brands using verified facts only |
| Dashboard and Market Pulse | Recurring monitoring for leadership |
| Recommendations | Converts findings into prioritised, testable initiatives |
