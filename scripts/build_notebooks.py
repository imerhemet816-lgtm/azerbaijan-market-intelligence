"""
build_notebooks.py - assembles the analysis notebooks in notebooks/ from
markdown + code cells. Execute them with:

    jupyter nbconvert --to notebook --execute --inplace notebooks/*.ipynb
"""
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
NB = ROOT / "notebooks"

SETUP = """import sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
from IPython.display import Image, display
warnings.filterwarnings("ignore")
ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(ROOT / "src"))
P, C, E, V = ROOT/"data"/"processed", ROOT/"data"/"clean", ROOT/"data"/"external", ROOT/"visuals"
pd.set_option("display.max_columns", 40); pd.set_option("display.width", 160)
panel  = pd.read_csv(P/"analytical_monthly_panel.csv", parse_dates=["date"])
annual = pd.read_csv(P/"annual_summary.csv")
full   = annual[annual.complete_year]"""


def md(t):
    return nbf.v4.new_markdown_cell(t.strip())


def code(t):
    return nbf.v4.new_code_cell(t.strip())


def header(title, objective, rq):
    return [md(f"""# {title}
**Project:** Azerbaijan Banking, Fintech & E-commerce Market Intelligence &nbsp;|&nbsp; **Author:** Marhamat Ismayilov

**Business objective.** {objective}

**Research question(s):** {rq}

*Independent, AI-assisted portfolio project based on public official statistics. Not an official Bir project.*"""),
            code(SETUP)]


NOTEBOOKS = {}

# ---------------------------------------------------------------------------
NOTEBOOKS["01_data_audit"] = header(
    "01 · Data Audit", "Establish what the five official workbooks contain, how reliable they are and which analyses they can support.",
    "Prerequisite for RQ1-RQ8") + [
    md("## Data preparation\nThe raw workbooks are parsed by `scripts/data_cleaning.py`; this notebook inspects the raw files and the cleaned outputs side by side."),
    code("""import openpyxl, xlrd
raw = ROOT/"data"/"raw"
rows = []
for f in sorted(raw.glob("*.xls*")):
    if f.suffix == ".xls":
        sh = xlrd.open_workbook(f).sheet_by_index(0); rows.append((f.name, sh.name, sh.nrows, sh.ncols, "n/a (xls)"))
    else:
        ws = openpyxl.load_workbook(f, data_only=True).worksheets[0]
        rows.append((f.name, ws.title, ws.max_row, ws.max_column, len(ws.merged_cells.ranges)))
pd.DataFrame(rows, columns=["workbook","sheet","rows","columns","merged_ranges"])"""),
    md("## Coverage of the cleaned monthly series"),
    code("""cov = []
for f in ["card_transactions_monthly.csv","cards_terminals_ratios_monthly.csv","bank_accounts_ebanking_monthly.csv","electronic_money_monthly.csv"]:
    d = pd.read_csv(C/f, parse_dates=["date"])
    cov.append((f, len(d), d.date.min().strftime("%Y-%m"), d.date.max().strftime("%Y-%m"), d.shape[1]-3, int(d.isna().sum().sum())))
er = pd.read_csv(C/"electronic_retail_trade_annual.csv")
cov.append(("electronic_retail_trade_annual.csv", len(er), str(er.year.min()), str(er.year.max()), er.shape[1]-1, int(er.isna().sum().sum())))
pd.DataFrame(cov, columns=["clean file","periods","from","to","indicators","null cells"])"""),
    md("## Missing values: structural, not random\nNulls mark periods before a series was collected (e.g. e-commerce split from 2022). They are never zero-filled."),
    code("""card = pd.read_csv(C/"card_transactions_monthly.csv", parse_dates=["date"])
first = {c: card.loc[card[c].notna(),"date"].min().strftime("%Y-%m") for c in card.columns[3:]}
pd.Series(first, name="first month reported").value_counts().rename_axis("first month").to_frame("indicators")"""),
    md("## Identity checks (accounting reconciliation)"),
    code("""c = card[card.date >= "2016-01-01"].fillna(0)
parts = c[["dom_cash_atm_value","dom_cash_pos_value","dom_noncash_atm_value","dom_noncash_pos_value",
           "dom_noncash_online_value","dom_noncash_selfservice_value","abroad_total_value"]].sum(axis=1)
rel = (c.txn_all_value - parts).abs() / c.txn_all_value
print(f"Max relative gap total vs components: {rel.max():.5%} (months > 0.01%: {(rel > 1e-4).sum()})")
on = card[card.date >= "2022-01-01"]
print("Online = goods + services + card-to-card (max abs diff, thousand txns):",
      round((on.dom_noncash_online_count - on[["dom_ecom_goods_count","dom_ecom_services_count","dom_card_to_card_count"]].sum(axis=1)).abs().max(), 3))"""),
    md("## Annual-row inconsistency in Table 4.7 (DQ-03)"),
    code("""import openpyxl
ws = openpyxl.load_workbook(ROOT/"data"/"raw"/"cbar_bank_accounts_ebanking.xlsx", data_only=True).worksheets[0]
src_annual = {int(str(r[0])): r[15] for r in ws.iter_rows(values_only=True) if r[0] is not None and str(r[0]).strip() in ("2022","2023","2024","2025")}
acc = pd.read_csv(C/"bank_accounts_ebanking_monthly.csv")
derived = acc.groupby("year").mobile_banking_value.sum()
pd.DataFrame({"source annual row": src_annual, "sum of 12 months": derived.reindex(src_annual.keys()).round(1)})"""),
    md("""## Key findings
* All four CBAR tables reconcile with their own accounting identities to < 0.01%; no duplicate months; no gaps in the analysis window.
* The 2025 annual row of Table 4.7 reports **December** e-banking values while 2022-2024 rows report **annual sums** - annual values are therefore always re-derived from months.
* The English header of Table 4.6 column 11 says "thousand manat"; arithmetic confirms **manat** (DQ-04).
* E-money (Table 4.12) covers only Jan-Oct 2026 - suitable for structure, not trends.

## Business interpretation
The CBAR card data support robust monthly trend analysis from 2016 (online payments) and channel-level analysis from 2022. Official e-retail is annual (13 points), which limits statistical testing.

## Limitations
Card statistics capture card-based activity only (not account-to-account transfers outside cards); 2016 methodology break (Azerpost included)."""),
]

# ---------------------------------------------------------------------------
NOTEBOOKS["02_exploratory_analysis"] = header(
    "02 · Exploratory Analysis", "Describe distributions, trends, seasonality and outliers of the core payment series.", "RQ1, RQ3") + [
    md("## Descriptive statistics (monthly, 2020-01 to 2026-10, mln AZN)"),
    code("""cols = ["txn_all_value","card_cash_value","card_noncash_value","dom_noncash_pos_value","dom_noncash_online_value","mobile_banking_value"]
panel[cols].describe().T.round(1)"""),
    md("## Outliers: months more than 2.5 robust z-scores from the 12-month rolling median of YoY growth"),
    code("""g = panel.set_index("date")["txn_all_value_yoy_pct"].dropna()
med = g.rolling(12, center=True, min_periods=6).median(); mad = (g-med).abs().rolling(12, center=True, min_periods=6).median()
z = 0.6745*(g-med)/mad
g[z.abs() > 2.5].round(1).to_frame("YoY % flagged")"""),
    md("## Seasonality"), code('display(Image(V/"statistical_analysis"/"13_seasonality_heatmap.png", width=900))'),
    md("## Trend: cash vs non-cash"), code('display(Image(V/"fintech"/"06_cash_vs_noncash_monthly.png", width=900))'),
    md("## Correlation of growth rates (not levels)"),
    code("""import stats_analysis as sa
cm, n = sa.growth_correlation(panel); print("n =", n); cm.round(2)"""),
    md("""## Key findings
* Card turnover shows strong, stable seasonality: December about 130% of an average month and January about 75%. Month-on-month comparisons are therefore misleading; YoY or seasonally aligned comparisons are used throughout.
* Monthly non-cash value overtook cash withdrawals in **March 2023** (3-month average).
* Growth rates of all payment channels are positively correlated (Spearman 0.4-0.9). This is consistent with one shared adoption cycle rather than channel substitution.

## Limitations
Correlations are descriptive; the overlapping YoY windows inflate apparent co-movement."""),
]

# ---------------------------------------------------------------------------
NOTEBOOKS["03_banking_analysis"] = header(
    "03 · Banking Market Analysis", "Assess customer, account, card and infrastructure development in Azerbaijan's banking sector.", "RQ3") + [
    md("## Customers and accounts (December levels)"),
    code("""acc = pd.read_csv(C/"bank_accounts_ebanking_monthly.csv")
d = acc[(acc.month==12)&(acc.year.between(2019,2025))].set_index("year")[["customers_total","customers_individuals","customers_entrepreneurs","customers_legal_entities","accounts_total"]]
cagr = (d.loc[2025]/d.loc[2019])**(1/6)-1
pd.concat([d.loc[[2019,2025]].T, (100*cagr).round(1).rename("CAGR 2019-25 %")], axis=1)"""),
    code('display(Image(V/"banking"/"02_bank_customer_growth.png", width=900))'),
    md("## Payment cards"),
    code("""full.set_index("year").loc[2019:2025, ["cards_total","cards_contactless","credit_cards"]].assign(
    contactless_pct=lambda x: (100*x.cards_contactless/x.cards_total).round(1),
    credit_share_pct=lambda x: (100*x.credit_cards/x.cards_total).round(1))"""),
    code('display(Image(V/"banking"/"01_card_base_contactless.png", width=900))'),
    md("## ATM and POS infrastructure (derived)\nTwo independent derivations: population / (population per terminal) and transactions / (operations per terminal)."),
    code("""x = panel.set_index("date")[["atm_count_est_pop","atm_count_est_ops","pos_count_est_pop","pos_count_est_ops"]]
x.loc[["2020-12-01","2023-12-01","2025-12-01","2026-10-01"]].round(0)"""),
    code('display(Image(V/"banking"/"03_payment_infrastructure.png", width=900))'),
    md("""## Key findings
* Bank customers grew from 8.5 million (Dec 2019) to 16.2 million (Dec 2025). **Individual entrepreneurs grew fastest, at a 21% CAGR**, which points to an expanding micro-business segment.
* The card base reached 22.0 million in Dec 2025 (23.5 million in Oct 2026), about 2.1 cards per person. Roughly 82% of cards are contactless.
* The derived POS network roughly tripled from ~61k (2021) to ~183k (Dec 2025), then contracted to ~135k by Oct 2026. Over the same period, operations per POS hit record highs. One possible reading is that inactive terminals were removed. This needs verification against CBAR methodology notes.

## Limitations
Credit portfolio, deposits and total banking assets are **not** in the provided datasets. CBAR monetary files could not be downloaded in this environment, so balance-sheet analysis is out of scope (documented)."""),
]

# ---------------------------------------------------------------------------
NOTEBOOKS["04_fintech_analysis"] = header(
    "04 · Cashless Payments & Fintech", "Quantify the cash-to-cashless transition and the role of digital channels.", "RQ1, RQ4") + [
    md("## Cashless share of domestic card value"),
    code("""full.set_index("year").loc[2016:2025, ["card_cash_value","card_noncash_value","cashless_share_value_pct"]].round(1)"""),
    code('display(Image(V/"fintech"/"04_cashless_transition.png", width=900))'),
    md("## What is inside 'non-cash'? Channel mix"),
    code("""m = full.set_index("year").loc[2022:2025]
mix = pd.DataFrame({"POS": m.dom_noncash_pos_value, "E-com goods": m.dom_ecom_goods_value,
                    "E-com services": m.dom_ecom_services_value, "Card-to-card P2P": m.dom_card_to_card_value})
(100*mix.div(m.card_noncash_value, axis=0)).round(1)"""),
    code('display(Image(V/"fintech"/"05_noncash_channel_mix.png", width=900))'),
    md("## 2026 like-for-like (Jan-Oct)"), code('pd.read_csv(P/"ytd_comparison.csv").round(1)'),
    md("## Cash paradox"), code('display(Image(V/"fintech"/"07_cash_paradox.png", width=900))'),
    md("## Mobile and internet banking"), code('display(Image(V/"fintech"/"08_mobile_internet_banking.png", width=900))'),
    md("## Electronic money (2026 only)"), code('display(Image(V/"fintech"/"09_emoney_mix_2026.png", width=900))'),
    md("""## Key findings
* The cashless share of domestic card value rose from **10% (2016) to 68% (2025)**. Annual gains narrowed from about 12 pp (2022-23) to about 3 pp (2025).
* **Card-to-card P2P transfers made up 67% of non-cash card value in 2025**, up from 45% in 2022. A large part of the "cashless" growth is money moving between people, not purchases.
* In Jan-Oct 2026, card cash withdrawals were **flat (-0.2% YoY)**, while POS payments grew +12% and card e-commerce +25%. Over the same period, cash in circulation (M0) still grew about 12-15% YoY (secondary reports of CBAR data), so cash demand has shifted away from card withdrawals rather than disappeared.
* Mobile accounts for 97% of e-banking operations, and the average mobile ticket fell from about 173 AZN to under 100 AZN. Mobile banking has become a high-frequency, everyday channel.
* E-money is mainly a transfer rail: 73% of e-money spending in 2026 is transfers, and 18% is e-commerce.

## Limitations
National statistics do not represent m10, Birbank or any single company. P2P is identified only from 2022."""),
]

# ---------------------------------------------------------------------------
NOTEBOOKS["05_ecommerce_analysis"] = header(
    "05 · E-commerce Market Analysis", "Size and characterise e-commerce while keeping incompatible metrics separate.", "RQ2") + [
    md("## Official electronic retail trade (SSC)"),
    code("""e = pd.read_csv(P/"ecommerce_annual.csv")
e[["year","eretail_turnover_mln","eretail_share_of_retail","eretail_nominal_growth_pct","eretail_real_growth_pct","eretail_per_capita_azn","retail_turnover_derived_mln","retail_derivation_rel_error_pct"]].round(2)"""),
    code("""cagr = lambda a,b,n: 100*((b/a)**(1/n)-1)
r = e.set_index("year")
print(f"E-retail CAGR 2019-2025 (nominal): {cagr(r.loc[2019,'eretail_turnover'], r.loc[2025,'eretail_turnover'], 6):.1f}%")
real = np.prod(r.loc[2020:2025,'eretail_volume_index']/100)
print(f"E-retail real growth 2019-2025 (chained volume indices): x{real:.2f}, CAGR {100*(real**(1/6)-1):.1f}%")"""),
    code('display(Image(V/"ecommerce"/"10_eretail_turnover_share.png", width=900))'),
    md("## Measurement gap: four e-commerce metrics that must not be interchanged"),
    code("""e.loc[e.year>=2022, ["year","eretail_turnover_mln","dom_ecom_goods_value","dom_ecom_services_value","card_ecom_goods_to_eretail_ratio"]].round(1)"""),
    code('display(Image(V/"ecommerce"/"11_ecommerce_measurement_gap.png", width=900))'),
    code('display(Image(V/"ecommerce"/"12_card_ecommerce_monthly.png", width=900))'),
    md("""## Key findings
* Official e-retail turnover reached **AZN 284.9 mln in 2025** (+80% nominal, +72% real), but that is only **0.42% of retail trade**. Per capita it is about AZN 28.
* **Card payments for goods online (AZN 2.84 bn in 2025) are about 10 times official e-retail.** Card payments for online services (AZN 17.6 bn) are larger still. The official series covers enterprise-reported online retail sales only. Card data include payments to any merchant (including omnichannel retailers, foreign and marketplace sellers) plus services such as utilities, telecoms and government fees. None of these is marketplace GMV or company revenue.
* Online goods spending grew steadily (+15% in 2025), while online services spending is larger and more volatile.

## Business interpretation
Official statistics understate the online goods market a marketplace like Birmarket competes in. A planning baseline should triangulate card e-commerce data with official e-retail, not rely on either alone.

## Limitations
The derived total retail turnover inherits ±1-5% error from the 2-decimal share (column `retail_derivation_rel_error_pct`). There is no monthly official e-retail data."""),
]

# ---------------------------------------------------------------------------
NOTEBOOKS["06_statistical_analysis"] = header(
    "06 · Statistical Analysis & Forecasting", "Test the research hypotheses rigorously and produce a monitoring forecast.", "RQ1, RQ5, RQ3") + [
    md("## Method notes\n* Levels of trending series are not correlated (spurious regression). Tests use growth rates or trend tests.\n* Time-series regressions use Newey-West HAC standard errors.\n* alpha = 0.05 throughout; all results are associations, not causal effects."),
    code("""import stats_analysis as sa
card = pd.read_csv(C/"card_transactions_monthly.csv", parse_dates=["date"]); eret = pd.read_csv(C/"electronic_retail_trade_annual.csv")
tests = [sa.test_h1_cashless_trend(panel), sa.test_h2_eretail_vs_cashless(card, eret), sa.test_h3_infrastructure(panel), sa.test_h4_cash_plateau(panel)]
for t in tests:
    print(f"\\n=== {t['test_id']}: {t['objective']}")
    for k in ["h0","h1","n","alpha","method","assumptions","statistic","p_value","ci","effect_size","decision","interpretation","limitations"]:
        v = t[k]; v = f"{v:.4g}" if isinstance(v, float) else v
        print(f"  {k:15s}: {v}")"""),
    code('display(Image(V/"statistical_analysis"/"14_h3_infrastructure_vs_payments.png", width=800))'),
    md("## Forecast: monthly card turnover\nChronological split: train to 2025-10, test on 2025-11 to 2026-10 (12 months). Four methods including two naive baselines."),
    code("""res, bt, fwd, best = sa.forecast_card_turnover(panel)
print("Best non-naive model:", best); res.round(2)"""),
    code("fwd.round(0)"),
    code('display(Image(V/"statistical_analysis"/"16_card_turnover_forecast.png", width=900))'),
    md("""## Key findings
* **H1 supported.** The cashless share has a very strong upward trend (Kendall tau 0.94, p < 0.001), about 8.7 pp per year on Sen's slope.
* **H2 not supported / inconclusive.** Annual e-retail growth vs POS payment growth gives rho = -0.25 (p = 0.44, n = 12). With 12 observations, only correlations above |0.73| are detectable, so this is a power problem, not evidence of independence.
* **H3: significant but negative association** (beta = -0.82, HAC p = 0.007). Terminal expansion peaked in 2024-25 while payment growth was slowing from its 2021-23 surge, so infrastructure was not the binding constraint. Both series are non-stationary, so treat this as descriptive.
* **H4 supported.** YoY growth of card cash withdrawals fell from 8.1% (2025 average) to 0.5% (Jan-Oct 2026), p = 0.008, Cohen's d = 0.87.
* **Forecast:** no model beat the seasonal naive baseline on MAPE (8.7%) in a year when growth slowed sharply. The forecast is used as a monitoring band, with 80% and 95% intervals, not as a target.

## Limitations
Small annual samples; overlapping YoY windows; derived terminal counts; the structural slowdown in 2026 lies inside the test window."""),
]

# ---------------------------------------------------------------------------
NOTEBOOKS["07_international_benchmarking"] = header(
    "07 · International Benchmarking", "Compare Azerbaijan's financial inclusion with Georgia, Kazakhstan and Türkiye on harmonised survey indicators.", "RQ6") + [
    code("""b = pd.read_csv(E/"benchmark_findex_wdi.csv")
latest = b.sort_values("year").groupby(["country","indicator_code"]).tail(1)
t = latest.pivot(index="country", columns="indicator_name", values="value_pct").round(1)
t["Gap: internet use minus account ownership (pp)"] = (t["Individuals using the Internet (% of population)"] - t["Account ownership (% age 15+)"]).round(1)
t.sort_values("Account ownership (% age 15+)", ascending=False)"""),
    code("""acc = b[b.indicator_code=="FX.OWN.TOTL.ZS"].pivot(index="country", columns="year", values="value_pct")
acc.assign(pp_per_year_2017_2024=lambda x: ((x[2024]-x[2017])/7).round(2))"""),
    code('display(Image(V/"benchmarking"/"17_findex_benchmark.png", width=900)); display(Image(V/"benchmarking"/"18_account_ownership_trend.png", width=900))'),
    md("""## Key findings
* Azerbaijan has the **lowest account ownership (56%)** and **debit card ownership (49%)** of the four peers, but **90% internet use**. That leaves a 34 pp connectivity-to-account gap, against 5-6 pp in Georgia, Kazakhstan and Türkiye.
* Azerbaijan is catching up quickly: +4.0 pp per year since 2017, second only to Kazakhstan (+4.1 pp) and well ahead of Georgia (+2.5) and Türkiye (+1.9).
* Kazakhstan's single-app ecosystem model (account, payments and marketplace in one app) is the closest comparable pattern. It is a hypothesis for Bir, not a template that transfers automatically.

## Comparability notes
Findex is a household survey of adults 15+ (2024 wave; earlier waves 2021 or 2022 depending on country). It is never merged with monthly CBAR transaction data. CBAR counts *cards and customer records*, while Findex counts *people*. Multiple cards per person explain why 22 million cards co-exist with 49% debit card ownership.

## Limitations
Findex digital-payment indicators (made/received digital payment, merchant payments) could not be retrieved through the API in this environment. `scripts/update_market_data.py --findex` documents the indicator list to add."""),
]


def main():
    NB.mkdir(exist_ok=True)
    for name, cells in NOTEBOOKS.items():
        nb = nbf.v4.new_notebook()
        nb.cells = cells
        nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
        nbf.write(nb, NB / f"{name}.ipynb")
    print(f"{len(NOTEBOOKS)} notebooks written")


if __name__ == "__main__":
    main()
