"""
build_analytical_datasets.py
============================
Builds the integrated analytical layer from data/clean/ and data/external/:

  data/processed/dim_date.csv                  calendar dimension (monthly)
  data/processed/dim_indicator.csv             indicator dimension (code, label, unit, type)
  data/processed/fact_monthly_indicator.csv    long fact table (date x indicator)
  data/processed/analytical_monthly_panel.csv  wide monthly panel 2020-01 onward + derived KPIs
  data/processed/annual_summary.csv            annual aggregates (flows summed, stocks = Dec)
  data/processed/ytd_comparison.csv            Jan-Oct 2026 vs Jan-Oct 2025 (like-for-like)
  data/processed/ecommerce_annual.csv          e-retail + derived retail total + card e-commerce + macro
  data/processed/benchmark_latest.csv          harmonised country benchmark (Findex / WDI)

Every derived metric is documented in data/data_dictionary.csv
(column `derivation`). Run after scripts/data_cleaning.py.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import etl_config as cfg

P = cfg.PROCESSED


def load():
    rd = lambda f: pd.read_csv(cfg.CLEAN / f, parse_dates=["date"])  # noqa: E731
    card = rd("card_transactions_monthly.csv")
    term = rd("cards_terminals_ratios_monthly.csv")
    acc = rd("bank_accounts_ebanking_monthly.csv")
    em = rd("electronic_money_monthly.csv")
    er = pd.read_csv(cfg.CLEAN / "electronic_retail_trade_annual.csv")
    macro = pd.read_csv(cfg.EXTERNAL / "macro_azerbaijan_annual.csv")
    bench = pd.read_csv(cfg.EXTERNAL / "benchmark_findex_wdi.csv")
    return card, term, acc, em, er, macro, bench


def monthly_population(macro: pd.DataFrame, dates: pd.Series) -> pd.Series:
    """Linear interpolation of mid-year WB population to months; held flat after last year."""
    pts = pd.Series(macro.set_index("year")["population"].values,
                    index=pd.to_datetime(macro["year"].astype(str) + "-07-01"))
    idx = pd.DatetimeIndex(sorted(set(pts.index) | set(dates)))
    s = pts.reindex(idx).interpolate("time").ffill().bfill()
    return s.reindex(dates).values


def build_panel(card, term, acc, em, macro) -> pd.DataFrame:
    df = card.merge(term.drop(columns=["year", "month"]), on="date", how="left") \
             .merge(acc.drop(columns=["year", "month"]), on="date", how="left") \
             .merge(em.drop(columns=["year", "month"]), on="date", how="left")
    df = df[df["date"] >= cfg.ANALYSIS_START].copy()
    f0 = lambda c: df[c].fillna(0)  # noqa: E731  (used only where a component is structurally zero)

    # --- Cash vs cashless (domestic card activity) -------------------------
    df["card_cash_value"] = df["dom_cash_atm_value"] + f0("dom_cash_pos_value")
    df["card_cash_count"] = df["dom_cash_atm_count"] + f0("dom_cash_pos_count")
    df["card_noncash_value"] = (f0("dom_noncash_atm_value") + df["dom_noncash_pos_value"]
                                + df["dom_noncash_online_value"] + f0("dom_noncash_selfservice_value"))
    df["card_noncash_count"] = (f0("dom_noncash_atm_count") + df["dom_noncash_pos_count"]
                                + df["dom_noncash_online_count"] + f0("dom_noncash_selfservice_count"))
    df["cashless_share_value_pct"] = 100 * df["card_noncash_value"] / (df["card_noncash_value"] + df["card_cash_value"])
    df["cashless_share_count_pct"] = 100 * df["card_noncash_count"] / (df["card_noncash_count"] + df["card_cash_count"])

    # Merchant-payment view (excludes P2P card-to-card transfers) - consistent only from 2022
    has_split = df["dom_card_to_card_value"].notna()
    df["card_purchase_value"] = np.where(
        has_split,
        f0("dom_noncash_atm_value") + df["dom_noncash_pos_value"] + f0("dom_ecom_goods_value")
        + f0("dom_ecom_services_value") + f0("dom_noncash_selfservice_value"), np.nan)
    df["card_purchase_count"] = np.where(
        has_split,
        f0("dom_noncash_atm_count") + df["dom_noncash_pos_count"] + f0("dom_ecom_goods_count")
        + f0("dom_ecom_services_count") + f0("dom_noncash_selfservice_count"), np.nan)
    df["purchase_to_cash_ratio_value"] = df["card_purchase_value"] / df["card_cash_value"]
    df["pos_payment_to_cash_ratio_value"] = df["dom_noncash_pos_value"] / df["card_cash_value"]
    df["p2p_share_of_noncash_value_pct"] = 100 * df["dom_card_to_card_value"] / df["card_noncash_value"]

    # --- E-commerce via cards ----------------------------------------------
    df["card_ecom_value"] = np.where(has_split, f0("dom_ecom_goods_value") + f0("dom_ecom_services_value"), np.nan)
    df["card_ecom_count"] = np.where(has_split, f0("dom_ecom_goods_count") + f0("dom_ecom_services_count"), np.nan)
    df["contactless_share_pos_count_pct"] = 100 * df["dom_noncash_pos_contactless_count"] / df["dom_noncash_pos_count"]
    df["contactless_card_share_pct"] = 100 * df["cards_contactless"] / df["cards_total"]
    df["avg_cash_withdrawal_azn"] = 1000 * df["card_cash_value"] / df["card_cash_count"]
    df["avg_pos_payment_azn"] = 1000 * df["dom_noncash_pos_value"] / df["dom_noncash_pos_count"]
    df["avg_ecom_payment_azn"] = 1000 * df["card_ecom_value"] / df["card_ecom_count"]

    # --- Infrastructure (two independent derivations, cross-validated) ----
    pop = monthly_population(macro, df["date"])
    df["population_est"] = pop
    df["atm_count_est_ops"] = (df["dom_cash_atm_count"] + f0("dom_noncash_atm_count")) * 1000 / df["ops_per_atm_count"]
    df["pos_count_est_ops"] = (f0("dom_cash_pos_count") + df["dom_noncash_pos_count"]) * 1000 / df["ops_per_pos_count"]
    df["atm_count_est_pop"] = pop / (df["people_per_atm"] * 1000)
    df["pos_count_est_pop"] = pop / (df["people_per_pos"] * 1000)
    df["atm_per_100k"] = 100 / df["people_per_atm"]  # people_per_atm is in thousands
    df["pos_per_10k"] = 10 / df["people_per_pos"]
    df["cards_per_capita"] = df["cards_total"] * 1000 / pop
    df["credit_card_share_pct"] = 100 * df["credit_cards"] / df["cards_total"]

    # --- Banking / digital banking ----------------------------------------
    df["accounts_per_customer"] = df["accounts_total"] / df["customers_total"]
    df["ebanking_value"] = df["internet_banking_value"] + df["mobile_banking_value"]
    df["ebanking_count"] = df["internet_banking_count"] + df["mobile_banking_count"]
    df["mobile_share_ebanking_count_pct"] = 100 * df["mobile_banking_count"] / df["ebanking_count"]
    df["mobile_share_ebanking_value_pct"] = 100 * df["mobile_banking_value"] / df["ebanking_value"]
    df["avg_mobile_txn_azn"] = 1000 * df["mobile_banking_value"] / df["mobile_banking_count"]
    df["avg_internet_txn_azn"] = 1000 * df["internet_banking_value"] / df["internet_banking_count"]

    # --- E-money -----------------------------------------------------------
    df["emoney_ecom_share_value_pct"] = 100 * df["emoney_ecom_value"] / df["emoney_total_value"]
    df["emoney_transfer_share_value_pct"] = 100 * df["emoney_transfer_value"] / df["emoney_total_value"]

    # --- Growth metrics for headline series --------------------------------
    df = df.sort_values("date").reset_index(drop=True)
    for col in ["txn_all_value", "card_noncash_value", "card_cash_value", "dom_noncash_pos_value",
                "dom_noncash_online_value", "card_ecom_value", "mobile_banking_value", "cards_total"]:
        df[f"{col}_mom_pct"] = 100 * df[col].pct_change(1, fill_method=None)
        df[f"{col}_yoy_pct"] = 100 * df[col].pct_change(12, fill_method=None)
        df[f"{col}_roll3"] = df[col].rolling(3).mean()
    return df


def build_annual(card, acc, term, em, macro) -> pd.DataFrame:
    card_flow = [v[0] for v in cfg.CARD_TXN["columns"].values() if v[4] == "flow"]
    card_stock = [v[0] for v in cfg.CARD_TXN["columns"].values() if v[4] == "stock"]
    acc_flow = [v[0] for v in cfg.ACCOUNTS["columns"].values() if v[4] == "flow"]
    acc_stock = [v[0] for v in cfg.ACCOUNTS["columns"].values() if v[4] == "stock"]

    def agg(df, flow_cols, stock_cols):
        g = df.groupby("year")
        out = g[flow_cols].sum(min_count=12)          # require complete year for annual flows
        out = out.join(g[stock_cols].last())           # December (or last available) level
        out["months_available"] = g.size()
        return out

    a = agg(card, card_flow, card_stock).join(agg(acc, acc_flow, acc_stock).drop(columns="months_available"))
    t = term.groupby("year")[["people_per_atm", "people_per_pos"]].last()
    a = a.join(t)
    a["complete_year"] = a["months_available"] == 12
    a = a.reset_index()
    a = a.merge(macro, on="year", how="left")
    a["card_cash_value"] = a["dom_cash_atm_value"] + a["dom_cash_pos_value"].fillna(0)
    a["card_noncash_value"] = (a["dom_noncash_atm_value"].fillna(0) + a["dom_noncash_pos_value"]
                               + a["dom_noncash_online_value"] + a["dom_noncash_selfservice_value"].fillna(0))
    a["cashless_share_value_pct"] = 100 * a["card_noncash_value"] / (a["card_noncash_value"] + a["card_cash_value"])
    a["card_ecom_value"] = a["dom_ecom_goods_value"] + a["dom_ecom_services_value"]
    a["card_value_to_gdp_pct"] = 100 * a["txn_all_value"] / a["gdp_nominal_mln_azn"]
    a["noncash_value_to_gdp_pct"] = 100 * a["card_noncash_value"] / a["gdp_nominal_mln_azn"]
    a["ebanking_value"] = a["internet_banking_value"] + a["mobile_banking_value"]
    a["cpi_index_2020"] = np.nan
    # CPI index (2020 = 100) built from annual average inflation
    base = a.set_index("year")["cpi_inflation_pct"]
    idx, level = {}, 100.0
    years = sorted(y for y in base.index if y >= 2020 and pd.notna(base.get(y)))
    for y in years:
        if y == 2020:
            idx[y] = 100.0
        else:
            level *= 1 + base[y] / 100
            idx[y] = level
    a["cpi_index_2020"] = a["year"].map(idx)
    a["card_noncash_value_real2020"] = a["card_noncash_value"] / a["cpi_index_2020"] * 100
    a["txn_all_value_real2020"] = a["txn_all_value"] / a["cpi_index_2020"] * 100
    for col in ["txn_all_value", "card_noncash_value", "card_cash_value", "card_ecom_value",
                "card_noncash_value_real2020", "mobile_banking_value", "cards_total", "customers_total"]:
        a[f"{col}_yoy_pct"] = 100 * a[col].pct_change(fill_method=None)
    return a


def build_ytd(card, acc) -> pd.DataFrame:
    """Like-for-like Jan-Oct comparison (latest complete months in 2026)."""
    last_m = int(card.loc[card["year"] == card["year"].max(), "month"].max())
    cols_c = ["txn_all_value", "txn_all_count", "dom_cash_atm_value", "dom_cash_pos_value",
              "dom_noncash_pos_value", "dom_noncash_online_value", "dom_ecom_goods_value",
              "dom_ecom_services_value", "dom_card_to_card_value", "dom_noncash_pos_contactless_count",
              "dom_noncash_pos_count", "abroad_total_value"]
    cols_a = ["internet_banking_value", "mobile_banking_value", "internet_banking_count", "mobile_banking_count"]
    rows = []
    for y in [card["year"].max() - 1, card["year"].max()]:
        c = card[(card["year"] == y) & (card["month"] <= last_m)][cols_c].sum()
        a = acc[(acc["year"] == y) & (acc["month"] <= last_m)][cols_a].sum()
        rows.append(pd.concat([c, a]).rename(f"{y}_jan_{last_m:02d}"))
    out = pd.DataFrame(rows).T
    out.columns = ["prior_ytd", "current_ytd"]
    out["yoy_pct"] = 100 * (out["current_ytd"] / out["prior_ytd"] - 1)
    out.index.name = "indicator"
    out.attrs["months"] = last_m
    return out.reset_index()


def build_ecommerce(er, annual, macro) -> pd.DataFrame:
    e = er.merge(macro, on="year", how="left")
    # Derived estimate: share is published to 2 decimals, so precision is limited
    e["retail_turnover_derived_mln"] = e["eretail_turnover"] / 1000 / (e["eretail_share_of_retail"] / 100)
    e["retail_derivation_rel_error_pct"] = 100 * 0.005 / e["eretail_share_of_retail"]
    e["eretail_turnover_mln"] = e["eretail_turnover"] / 1000
    e["eretail_nominal_growth_pct"] = 100 * e["eretail_turnover"].pct_change()
    e["eretail_real_growth_pct"] = e["eretail_volume_index"] - 100
    e["implied_eretail_deflator_pct"] = 100 * ((1 + e["eretail_nominal_growth_pct"] / 100) / (e["eretail_volume_index"] / 100) - 1)
    e["eretail_per_capita_azn"] = e["eretail_turnover"] * 1000 / e["population"]
    e["eretail_to_gdp_pct"] = 100 * e["eretail_turnover_mln"] / e["gdp_nominal_mln_azn"]
    e = e.merge(annual[["year", "card_ecom_value", "dom_ecom_goods_value", "dom_ecom_services_value", "complete_year"]],
                on="year", how="left")
    e.loc[e["complete_year"] != True, ["card_ecom_value", "dom_ecom_goods_value", "dom_ecom_services_value"]] = np.nan  # noqa: E712
    e["card_ecom_goods_to_eretail_ratio"] = e["dom_ecom_goods_value"] / e["eretail_turnover_mln"]
    return e.drop(columns=["complete_year"])


def build_benchmark(bench: pd.DataFrame) -> pd.DataFrame:
    latest = bench.sort_values("year").groupby(["iso3", "indicator_code"]).tail(1)
    return latest.pivot_table(index=["country", "iso3"], columns="indicator_code", values="value_pct").reset_index()


def build_long(panel_src: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, pd.DataFrame]:
    facts, dims = [], []
    for spec in [cfg.CARD_TXN, cfg.TERMINALS, cfg.ACCOUNTS, cfg.EMONEY]:
        df = panel_src[spec["dataset_code"]]
        for idx, (field, en, az, unit, mtype) in spec["columns"].items():
            dims.append({"indicator_code": field, "indicator_name": en, "indicator_name_az": az,
                         "dataset_code": spec["dataset_code"], "source_table": spec["table"], "unit": unit,
                         "measure_type": mtype, "category": category_of(field, spec["dataset_code"])})
            sub = df[["date", field]].dropna().rename(columns={field: "value"})
            sub["indicator_code"] = field
            facts.append(sub)
    fact = pd.concat(facts)[["date", "indicator_code", "value"]].sort_values(["indicator_code", "date"])
    return fact, pd.DataFrame(dims)


def category_of(field: str, ds: str) -> str:
    if ds == "emoney":
        return "Fintech"
    if ds == "terminals":
        return "Payment infrastructure"
    if ds == "accounts":
        return "Digital banking" if "banking" in field else "Banking"
    if "ecom" in field:
        return "E-commerce"
    if field.startswith(("cards", "debit_cards", "credit_cards")):
        return "Payment cards"
    if "cash" in field and "noncash" not in field:
        return "Cash"
    return "Cashless payments"


def build_dim_date(start="2009-01-01", end="2026-12-01") -> pd.DataFrame:
    d = pd.DataFrame({"date": pd.date_range(start, end, freq="MS")})
    d["date_key"] = d["date"].dt.strftime("%Y%m").astype(int)
    d["year"] = d["date"].dt.year
    d["quarter"] = d["date"].dt.quarter
    d["month"] = d["date"].dt.month
    d["month_name"] = d["date"].dt.strftime("%b")
    d["year_month"] = d["date"].dt.strftime("%Y-%m")
    d["is_q4"] = d["quarter"] == 4
    return d


def main():
    P.mkdir(parents=True, exist_ok=True)
    card, term, acc, em, er, macro, bench = load()
    panel = build_panel(card, term, acc, em, macro)
    annual = build_annual(card, acc, term, em, macro)
    ytd = build_ytd(card, acc)
    ecom = build_ecommerce(er, annual, macro)
    bl = build_benchmark(bench)
    fact, dim_ind = build_long({"card_txn": card, "terminals": term, "accounts": acc, "emoney": em})
    dim_date = build_dim_date()

    panel.to_csv(P / "analytical_monthly_panel.csv", index=False, date_format="%Y-%m-%d")
    annual.to_csv(P / "annual_summary.csv", index=False)
    ytd.to_csv(P / "ytd_comparison.csv", index=False)
    ecom.to_csv(P / "ecommerce_annual.csv", index=False)
    bl.to_csv(P / "benchmark_latest.csv", index=False)
    fact.to_csv(P / "fact_monthly_indicator.csv", index=False, date_format="%Y-%m-%d")
    dim_ind.to_csv(P / "dim_indicator.csv", index=False)
    dim_date.to_csv(P / "dim_date.csv", index=False, date_format="%Y-%m-%d")
    print(f"panel {panel.shape}, annual {annual.shape}, fact {fact.shape}, indicators {len(dim_ind)}")


if __name__ == "__main__":
    main()
