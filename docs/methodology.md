# Methodology

## 1. Research design
An independent, desk-based market-intelligence study built on official statistics. Each research question maps to data
that can answer it (see `docs/data_audit.md` §5). Questions are narrowed where the data are weak: RQ5 is tested but
reported as inconclusive. No predetermined conclusions are forced.

## 2. Analysis window and frequency
* Monthly CBAR data: analytical panel **Jan 2020 – Oct 2026** (82 months). Trend context back to 2016 (methodology break: Azerpost from 2016).
* Annual data: complete calendar years only. **2026 is never treated as a full year.** Like-for-like Jan–Oct comparisons are used instead.
* Annual flows = sum of 12 months. Annual stocks = December value.

## 3. Metric definitions (key)
| Metric | Definition | Caveat |
|---|---|---|
| Cashless share (value) | Domestic non-cash card value / (non-cash + cash withdrawals) | Includes P2P transfers |
| Purchases | POS + e-commerce goods + services + ATM/self-service payments | Available from 2022 |
| Card e-commerce | Online card payments for goods + works/services | ≠ e-retail turnover ≠ GMV ≠ revenue |
| Official e-retail | SSC electronic retail trade turnover | Enterprise-reported, narrow scope |
| Terminal counts | Population ÷ CBAR "population per terminal"; cross-checked with transactions ÷ "operations per terminal" | Derived estimates (agree within ~2%) |
| Real values | Nominal ÷ CPI index (2020 = 100, annual average WB CPI) | Annual deflation only |

### Four e-commerce measures that are never interchanged
1. **Electronic retail trade turnover** (SSC): sales of goods by enterprises through electronic channels.
2. **Online card transactions** (CBAR): payments made with resident-issued cards through websites/apps, split into goods, services and card-to-card transfers.
3. **Electronic payments** (CBAR e-money, e-banking): broader payment flows, mostly transfers.
4. **Marketplace GMV / company revenue**: not publicly available for Birmarket; never estimated.

## 4. Statistical approach
* Trending levels are not correlated with each other. Tests use **YoY log growth** (which also removes seasonality), **first differences** or **trend tests**.
* **H1:** Mann-Kendall (Kendall's tau vs time) + Sen's slope; OLS trend with Newey-West HAC SE (12 lags).
* **H2:** Spearman (primary) and Pearson on annual log differences, with a bootstrap CI and power calculation (minimum detectable |r|).
* **H3:** OLS of YoY POS-payment growth on YoY terminal growth with HAC SE; ADF stationarity check reported.
* **H4:** one-sided Mann-Whitney U and Welch t-test on monthly YoY cash-withdrawal growth, 2025 vs 2026; Cohen's d and rank-biserial effect sizes.
* α = 0.05. Results are associations, never causal claims.

## 5. Forecasting
Target: monthly card turnover. Chronological split: train to Oct 2025, test Nov 2025 – Oct 2026. Models: seasonal naive,
seasonal naive × trailing growth, Holt-Winters (log, damped trend, additive seasonality) and SARIMA(1,1,1)(0,1,1)12 on
logs. Metrics: MAE, RMSE, MAPE. The best non-naive model is refitted on the full sample to give an 8-month forecast
with 80%/95% intervals. Because no model beat the seasonal naive baseline on MAPE, the forecast is presented as a
**monitoring band**, not a planning target.

## 6. Benchmarking
World Bank Global Findex (adults 15+, 2024 wave) and WDI internet use. Earlier waves differ by country (2021 vs
2022), so the waves are labelled. Survey data are never merged with monthly transaction data.

## 7. Competitive intelligence
Only facts verifiable from company websites, app-store listings, regulator documents or reputable news are recorded,
each with a URL and date. Company-reported figures are marked as such. Missing metrics are shown as "Not publicly
disclosed". No scores or rankings are invented.

## 8. Fact / estimate / hypothesis labelling
* **Official figure:** published value from a source file.
* **Derived calculation:** arithmetic on official figures (documented formula in `data/data_dictionary.csv`).
* **Estimate:** a modelled or interpolated value (terminal counts, population by month, total retail, forecast).
* **Hypothesis:** a proposed explanation or initiative (recommendations, P2P-commercial inference).

## 9. AI assistance
The project was produced with AI assistance (Claude, Anthropic) under the author's direction. All numbers come from
executed code on the source files. AI-generated narrative was checked against computed outputs, and figures in the
documents reconcile with `data/processed/` and `sql/query_results/`.
