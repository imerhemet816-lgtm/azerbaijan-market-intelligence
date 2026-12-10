"""
Statistical analysis: hypothesis tests and forecasting.

Design principles
-----------------
* Levels of trending series are never correlated directly (spurious-regression
  risk). Tests use growth rates (YoY removes seasonality) or log differences.
* Time-series regressions use Newey-West (HAC) standard errors to account for
  autocorrelation.
* Every test returns a dict with objective, H0, H1, n, alpha, method, statistic,
  p-value, CI, effect size, decision and interpretation.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm
from statsmodels.tsa.stattools import adfuller
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX

ALPHA = 0.05


def _decision(p: float) -> str:
    return "Reject H0" if p < ALPHA else "Fail to reject H0"


def bootstrap_corr_ci(x, y, method="spearman", n_boot=5000, seed=42):
    rng = np.random.default_rng(seed)
    x, y = np.asarray(x), np.asarray(y)
    vals = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(x), len(x))
        if np.unique(idx).size < 3:
            continue
        r = stats.spearmanr(x[idx], y[idx])[0] if method == "spearman" else stats.pearsonr(x[idx], y[idx])[0]
        if np.isfinite(r):
            vals.append(r)
    return np.percentile(vals, [2.5, 97.5])


def fisher_ci(r, n):
    z = np.arctanh(r)
    se = 1 / np.sqrt(n - 3)
    return np.tanh([z - 1.96 * se, z + 1.96 * se])


def adf_p(series) -> float:
    s = pd.Series(series).dropna()
    return float(adfuller(s, autolag="AIC")[1])


# ---------------------------------------------------------------------------
# H1 - cashless share trend
# ---------------------------------------------------------------------------
def test_h1_cashless_trend(panel: pd.DataFrame) -> dict:
    d = panel[["date", "cashless_share_value_pct"]].dropna().reset_index(drop=True)
    t = np.arange(len(d))
    y = d["cashless_share_value_pct"].values
    tau, p_mk = stats.kendalltau(t, y)
    sen = stats.theilslopes(y, t)
    X = sm.add_constant(t)
    ols = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": 12})
    slope, (lo, hi) = ols.params[1], ols.conf_int()[1]
    return {
        "test_id": "H1",
        "objective": "Has the cashless share of domestic card value increased over 2020-2026?",
        "h0": "No monotonic trend in the monthly cashless share (tau = 0)",
        "h1": "A monotonic upward trend exists (tau > 0)",
        "n": len(d), "alpha": ALPHA,
        "method": "Mann-Kendall trend test (Kendall tau vs time) + Sen slope; OLS trend with Newey-West HAC SE (12 lags)",
        "assumptions": "Monotonic trend; HAC SE handle serial correlation; no distributional assumption for Mann-Kendall",
        "statistic": f"Kendall tau = {tau:.3f}; OLS slope = {slope:.3f} pp/month (z = {ols.tvalues[1]:.2f})",
        "p_value": float(p_mk),
        "p_value_secondary": float(ols.pvalues[1]),
        "ci": f"Sen slope {sen.slope:.3f} pp/month [95% CI {sen.low_slope:.3f}, {sen.high_slope:.3f}]; OLS-HAC [{lo:.3f}, {hi:.3f}]",
        "effect_size": f"tau = {tau:.2f} (very strong); approx. {12*sen.slope:.1f} pp per year",
        "decision": _decision(p_mk),
        "interpretation": (f"The cashless share rose persistently, by about {12*sen.slope:.1f} pp per year (Sen's slope). "
                           "The trend is statistically robust, but the annual gain narrowed from about 12 pp (2022-2023) to about 3 pp (2025)."),
        "limitations": "Share is card-based only (excludes bank transfers outside cards); includes P2P transfers in non-cash.",
    }


# ---------------------------------------------------------------------------
# H2 - e-retail growth vs cashless payment growth (annual, small n)
# ---------------------------------------------------------------------------
def test_h2_eretail_vs_cashless(card_monthly: pd.DataFrame, eretail: pd.DataFrame) -> dict:
    c = card_monthly.copy()
    c["year"] = pd.to_datetime(c["date"]).dt.year
    # POS non-cash value: definitionally consistent series since 2010 (online payments only from 2016)
    a = c.groupby("year").agg(pos=("dom_noncash_pos_value", "sum"), n=("date", "size"))
    a = a[a["n"] == 12]
    m = eretail.set_index("year")[["eretail_turnover", "eretail_volume_index"]].join(a, how="inner")
    m["g_eretail"] = np.log(m["eretail_turnover"]).diff()
    m["g_pos"] = np.log(m["pos"]).diff()
    m = m.dropna()
    rho, p_s = stats.spearmanr(m["g_eretail"], m["g_pos"])
    r, p_p = stats.pearsonr(m["g_eretail"], m["g_pos"])
    ci = bootstrap_corr_ci(m["g_eretail"], m["g_pos"])
    n = len(m)
    # minimum detectable |r| at 80% power, alpha 0.05 (Fisher z approximation)
    mde = np.tanh((1.96 + 0.84) / np.sqrt(n - 3))
    return {
        "test_id": "H2",
        "objective": "Is annual growth in official e-retail turnover associated with growth in card (POS) non-cash payments?",
        "h0": "No association between annual log-growth rates (rho = 0)",
        "h1": "An association exists (rho != 0; two-sided test)",
        "n": n, "alpha": ALPHA,
        "method": "Spearman rank correlation on annual log-differences (2014-2025); Pearson as sensitivity; bootstrap 95% CI",
        "assumptions": "Growth rates (first differences of logs) remove common trend; annual frequency matches e-retail data",
        "statistic": f"Spearman rho = {rho:.3f}; Pearson r = {r:.3f}",
        "p_value": float(p_s), "p_value_secondary": float(p_p),
        "ci": f"Bootstrap 95% CI for rho [{ci[0]:.2f}, {ci[1]:.2f}]",
        "effect_size": f"rho = {rho:.2f}; minimum detectable |r| at 80% power with n={n}: {mde:.2f}",
        "decision": _decision(p_s),
        "interpretation": ("No statistically reliable association at annual frequency. With only "
                           f"{n} annual observations the test can only detect very large correlations (|r| > {mde:.2f}); "
                           "the result is inconclusive rather than evidence of no relationship."),
        "limitations": "Very small sample; e-retail covers a narrow enterprise-based definition; one-off 2020 COVID shock dominates.",
        "_data": m.reset_index(),
    }


# ---------------------------------------------------------------------------
# H3 - infrastructure growth vs POS payment growth (monthly YoY, HAC)
# ---------------------------------------------------------------------------
def test_h3_infrastructure(panel: pd.DataFrame) -> dict:
    d = panel[["date", "pos_count_est_pop", "dom_noncash_pos_count"]].copy()
    d["g_terminals"] = 100 * np.log(d["pos_count_est_pop"]).diff(12)
    d["g_pos_txn"] = 100 * np.log(d["dom_noncash_pos_count"]).diff(12)
    d = d.dropna().reset_index(drop=True)
    X = sm.add_constant(d["g_terminals"])
    ols = sm.OLS(d["g_pos_txn"], X).fit(cov_type="HAC", cov_kwds={"maxlags": 12})
    b, (lo, hi), p = ols.params.iloc[1], ols.conf_int().iloc[1], ols.pvalues.iloc[1]
    rho, p_s = stats.spearmanr(d["g_terminals"], d["g_pos_txn"])
    adf_x, adf_y = adf_p(d["g_terminals"]), adf_p(d["g_pos_txn"])
    return {
        "test_id": "H3",
        "objective": "Is growth in the POS terminal network associated with growth in POS card payments?",
        "h0": "Slope of POS-payment YoY growth on terminal YoY growth = 0",
        "h1": "Slope != 0",
        "n": len(d), "alpha": ALPHA,
        "method": "OLS on year-over-year log growth (monthly 2021-2026) with Newey-West HAC SE (12 lags); Spearman as robustness",
        "assumptions": (f"YoY differencing removes seasonality; ADF p-values: terminals {adf_x:.2f}, payments {adf_y:.2f} "
                        "(> 0.05 means stationarity is not confirmed; inference is indicative)"),
        "statistic": f"beta = {b:.3f} (z = {ols.tvalues.iloc[1]:.2f}); R2 = {ols.rsquared:.2f}; Spearman rho = {rho:.2f}",
        "p_value": float(p), "p_value_secondary": float(p_s),
        "ci": f"beta 95% CI [{lo:.3f}, {hi:.3f}]",
        "effect_size": f"R2 = {ols.rsquared:.2f}; 1 pp faster terminal growth ~ {b:.2f} pp faster payment growth",
        "decision": _decision(p),
        "interpretation": ("" if p >= ALPHA else
                           ("The association is negative: terminal growth accelerated in 2024-2025 while POS payment growth was "
                            "decelerating from very high post-2021 rates. Network expansion did not coincide with faster payment growth, "
                            "suggesting acceptance infrastructure was not the binding constraint. Both series are non-stationary "
                            "and share a maturity cycle, so this is descriptive, not causal.") if b < 0 else
                           "Faster terminal growth coincides with faster POS payment growth (association only)."),
        "limitations": "Terminal counts are derived from CBAR population-per-terminal ratios; overlapping YoY windows; association, not causation.",
        "_data": d,
        "_beta": b,
    }


# ---------------------------------------------------------------------------
# H4 - has growth in cash withdrawals stalled in 2026?
# ---------------------------------------------------------------------------
def test_h4_cash_plateau(panel: pd.DataFrame) -> dict:
    d = panel[["date", "card_cash_value"]].copy()
    d["yoy"] = 100 * d["card_cash_value"].pct_change(12)
    a = d[(d["date"] >= "2025-01-01") & (d["date"] <= "2025-12-01")]["yoy"].dropna()
    b = d[d["date"] >= "2026-01-01"]["yoy"].dropna()
    u, p = stats.mannwhitneyu(a, b, alternative="greater")
    t, p_t = stats.ttest_ind(a, b, equal_var=False, alternative="greater")
    diff = a.mean() - b.mean()
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    pooled = np.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1)) / (len(a) + len(b) - 2))
    cohen = diff / pooled
    rank_biserial = 1 - 2 * u / (len(a) * len(b))
    return {
        "test_id": "H4",
        "objective": "Has year-over-year growth of card cash withdrawals slowed in 2026 vs 2025?",
        "h0": "Monthly YoY growth of cash withdrawals in 2026 is not lower than in 2025",
        "h1": "Monthly YoY growth in 2026 is lower than in 2025",
        "n": f"{len(a)} (2025) + {len(b)} (2026 Jan-Oct)", "alpha": ALPHA,
        "method": "One-sided Mann-Whitney U (primary) and Welch t-test (sensitivity) on monthly YoY growth rates",
        "assumptions": "Independent monthly observations (approximation); Mann-Whitney is distribution-free",
        "statistic": f"U = {u:.0f}; Welch t = {t:.2f}",
        "p_value": float(p), "p_value_secondary": float(p_t),
        "ci": f"Mean difference {diff:.1f} pp [approx. 95% CI {diff-1.96*se:.1f}, {diff+1.96*se:.1f}]",
        "effect_size": f"Cohen's d = {cohen:.2f}; rank-biserial = {-rank_biserial:.2f}",
        "decision": _decision(p),
        "interpretation": (f"Cash withdrawal growth fell from an average of {a.mean():.1f}% YoY in 2025 to {b.mean():.1f}% in 2026. "
                           "Card cash use has stopped growing even though cash in circulation (M0) is still rising."),
        "limitations": "10 months of 2026; card-based cash only (excludes over-the-counter cash).",
    }


# ---------------------------------------------------------------------------
# Correlation matrix on YoY growth rates
# ---------------------------------------------------------------------------
GROWTH_VARS = {
    "card_cash_value": "Cash withdrawals",
    "dom_noncash_pos_value": "POS payments",
    "card_ecom_value": "Card e-commerce",
    "dom_card_to_card_value": "Card-to-card P2P",
    "mobile_banking_value": "Mobile banking",
    "cards_total": "Card base",
}


def growth_correlation(panel: pd.DataFrame) -> pd.DataFrame:
    g = pd.DataFrame({lab: 100 * np.log(panel[c]).diff(12) for c, lab in GROWTH_VARS.items()})
    g = g[panel["date"] >= "2023-01-01"].dropna()
    return g.corr(method="spearman"), len(g)


# ---------------------------------------------------------------------------
# Forecasting - monthly total card turnover
# ---------------------------------------------------------------------------
def _metrics(actual, pred):
    actual, pred = np.asarray(actual), np.asarray(pred)
    err = actual - pred
    return {"MAE": np.mean(np.abs(err)), "RMSE": np.sqrt(np.mean(err ** 2)),
            "MAPE_pct": 100 * np.mean(np.abs(err / actual))}


def forecast_card_turnover(panel: pd.DataFrame, target="txn_all_value", test_months=12, horizon=8):
    s = panel.set_index("date")[target].asfreq("MS")
    train, test = s.iloc[:-test_months], s.iloc[-test_months:]
    results, preds = [], {}

    # 1. Seasonal naive with drift-free baseline: value 12 months earlier
    sn = s.shift(12).iloc[-test_months:]
    preds["Seasonal naive"] = sn.values
    # 2. Seasonal naive x trailing YoY growth (simple growth baseline)
    g = (train.iloc[-12:].sum() / train.iloc[-24:-12].sum())
    preds["Seasonal naive x growth"] = (s.shift(12).iloc[-test_months:] * g).values
    # 3. Holt-Winters on log (additive damped trend, additive seasonality on log scale)
    hw = ExponentialSmoothing(np.log(train), trend="add", damped_trend=True, seasonal="add",
                              seasonal_periods=12).fit(optimized=True)
    preds["Holt-Winters (log, damped)"] = np.exp(hw.forecast(test_months)).values
    # 4. SARIMA(1,1,1)(0,1,1)12 on log
    sar = SARIMAX(np.log(train), order=(1, 1, 1), seasonal_order=(0, 1, 1, 12),
                  enforce_stationarity=False, enforce_invertibility=False).fit(disp=False)
    preds["SARIMA(1,1,1)(0,1,1)12 (log)"] = np.exp(sar.get_forecast(test_months).predicted_mean).values

    for name, p in preds.items():
        results.append({"model": name, **_metrics(test.values, p)})
    res = pd.DataFrame(results).sort_values("MAPE_pct").reset_index(drop=True)

    # Refit best statistical model on full sample for the forward forecast
    best = res.loc[~res["model"].str.startswith("Seasonal naive"), "model"].iloc[0]
    if best.startswith("SARIMA"):
        full = SARIMAX(np.log(s), order=(1, 1, 1), seasonal_order=(0, 1, 1, 12),
                       enforce_stationarity=False, enforce_invertibility=False).fit(disp=False)
        fc = full.get_forecast(horizon)
        ci = fc.conf_int(alpha=0.2)  # 80% interval
        ci95 = fc.conf_int(alpha=0.05)
        fwd = pd.DataFrame({"forecast": np.exp(fc.predicted_mean), "lo80": np.exp(ci.iloc[:, 0]),
                            "hi80": np.exp(ci.iloc[:, 1]), "lo95": np.exp(ci95.iloc[:, 0]),
                            "hi95": np.exp(ci95.iloc[:, 1])})
    else:
        full = ExponentialSmoothing(np.log(s), trend="add", damped_trend=True, seasonal="add",
                                    seasonal_periods=12).fit(optimized=True)
        mean = full.forecast(horizon)
        resid_sd = np.std(full.resid, ddof=1)
        steps = np.arange(1, horizon + 1)
        sd = resid_sd * np.sqrt(steps)
        fwd = pd.DataFrame({"forecast": np.exp(mean), "lo80": np.exp(mean - 1.2816 * sd),
                            "hi80": np.exp(mean + 1.2816 * sd), "lo95": np.exp(mean - 1.96 * sd),
                            "hi95": np.exp(mean + 1.96 * sd)})
    test_pred = pd.DataFrame({"date": test.index, "actual": test.values, **{k: v for k, v in preds.items()}})
    fwd.index.name = "date"
    return res, test_pred, fwd.reset_index(), best
