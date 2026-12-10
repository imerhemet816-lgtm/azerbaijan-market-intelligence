"""
Automated data-quality and reconciliation tests.   Run:  pytest -q tests
The SQL reconciliation tests run only when PostgreSQL connection settings are present
(PGHOST/PGDATABASE/PGUSER/PGPASSWORD); otherwise they are skipped.
"""
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
C, P, E = ROOT / "data" / "clean", ROOT / "data" / "processed", ROOT / "data" / "external"


@pytest.fixture(scope="module")
def card():
    return pd.read_csv(C / "card_transactions_monthly.csv", parse_dates=["date"])


@pytest.fixture(scope="module")
def panel():
    return pd.read_csv(P / "analytical_monthly_panel.csv", parse_dates=["date"])


@pytest.fixture(scope="module")
def annual():
    return pd.read_csv(P / "annual_summary.csv").set_index("year")


def test_raw_files_preserved():
    names = {"cbar_payment_card_transactions.xlsx", "cbar_payment_cards_terminals.xlsx", "cbar_electronic_money.xlsx",
             "cbar_bank_accounts_ebanking.xlsx", "stat_002_64_electronic_retail_trade.xls"}
    assert names <= {p.name for p in (ROOT / "data" / "raw").iterdir()}


def test_monthly_continuity(card):
    full = pd.date_range(card.date.min(), card.date.max(), freq="MS")
    assert len(full.difference(card.date)) == 0 and not card.date.duplicated().any()


def test_card_value_identity(card):
    c = card[card.date >= "2016-01-01"].fillna(0)
    parts = c[["dom_cash_atm_value", "dom_cash_pos_value", "dom_noncash_atm_value", "dom_noncash_pos_value",
               "dom_noncash_online_value", "dom_noncash_selfservice_value", "abroad_total_value"]].sum(axis=1)
    assert ((c.txn_all_value - parts).abs() / c.txn_all_value).max() < 1e-4


def test_annual_flows_equal_sum_of_months(card, annual):
    for y in [2023, 2024, 2025]:
        assert np.isclose(card.loc[card.year == y, "txn_all_value"].sum(), annual.loc[y, "txn_all_value"])


def test_annual_stock_is_december(card, annual):
    assert np.isclose(card.loc[(card.year == 2025) & (card.month == 12), "cards_total"].iloc[0], annual.loc[2025, "cards_total"])


def test_incomplete_year_not_treated_as_full(annual):
    assert not annual.loc[2026, "complete_year"]
    assert pd.isna(annual.loc[2026, "txn_all_value"])


def test_dq03_mobile_banking_2025_derived_from_months(annual):
    # Source annual row shows the December value (8,711); the correct annual flow is the 12-month sum.
    assert annual.loc[2025, "mobile_banking_value"] > 70000


def test_dq04_pos_value_unit_is_azn():
    t = pd.read_csv(C / "cards_terminals_ratios_monthly.csv")
    implied = t.ops_per_pos_count * t.avg_pos_txn_value
    assert ((implied / t.value_per_pos - 1).abs().dropna() < 0.02).mean() > 0.95


def test_no_zero_filled_structural_gaps(card):
    assert card.loc[card.date < "2022-01-01", "dom_ecom_goods_value"].isna().all()


def test_cashless_share_headline(annual):
    assert round(annual.loc[2025, "cashless_share_value_pct"], 1) == 67.6
    assert round(annual.loc[2016, "cashless_share_value_pct"], 1) == 10.0


def test_p2p_share_headline(annual):
    assert round(100 * annual.loc[2025, "dom_card_to_card_value"] / annual.loc[2025, "card_noncash_value"], 1) == 66.6


def test_ytd_like_for_like():
    y = pd.read_csv(P / "ytd_comparison.csv").set_index("indicator")
    assert round(y.loc["txn_all_value", "yoy_pct"], 1) == 7.0


def test_terminal_estimates_agree(panel):
    rel = (panel.pos_count_est_pop / panel.pos_count_est_ops - 1).abs()
    assert rel.median() < 0.03


def test_statistical_results_recorded():
    t = pd.read_csv(P / "statistical_tests.csv").set_index("test_id")
    assert t.loc["H1", "decision"] == "Reject H0" and t.loc["H2", "decision"] == "Fail to reject H0"
    for col in ["h0", "h1", "n", "alpha", "method", "statistic", "p_value", "ci", "effect_size", "interpretation", "limitations"]:
        assert t[col].notna().all()


def test_forecast_intervals_ordered():
    f = pd.read_csv(P / "forecast_card_turnover.csv")
    assert (f.lo95 <= f.lo80).all() and (f.lo80 <= f.forecast).all() and (f.forecast <= f.hi80).all() and (f.hi80 <= f.hi95).all()


def test_benchmark_values_in_range():
    b = pd.read_csv(E / "benchmark_findex_wdi.csv")
    assert b.value_pct.between(0, 100).all() and set(b.iso3) == {"AZE", "GEO", "KAZ", "TUR"}


def test_competitor_facts_have_sources():
    c = pd.read_csv(E / "competitive_intelligence.csv")
    assert c.source_url.str.startswith("http").all()


def test_deliverables_exist_and_nonempty():
    for rel in ["reports/market_intelligence_report.docx", "reports/market_intelligence_report.pdf", "reports/market_pulse_report.pdf",
                "reports/executive_summary.pdf", "presentation/executive_presentation.pptx", "power_bi/theme.json", "power_bi/dax_measures.md"]:
        p = ROOT / rel
        assert p.exists() and p.stat().st_size > 1000, rel


def _psql(sql):
    return subprocess.run(["psql", "-At", "-c", sql], capture_output=True, text=True, check=True).stdout.strip()


needs_pg = pytest.mark.skipif(not (shutil.which("psql") and os.environ.get("PGDATABASE")), reason="PostgreSQL not configured")


@needs_pg
def test_sql_python_reconcile_annual_turnover(annual):
    v = float(_psql("SELECT SUM(txn_all_value) FROM ami.vw_payments_monthly WHERE year = 2025"))
    assert abs(v - annual.loc[2025, "txn_all_value"]) < 0.1


@needs_pg
def test_sql_python_reconcile_cashless_share(annual):
    v = float(_psql("""SELECT 100*SUM(noncash_atm_value+noncash_pos_value+online_value+COALESCE(selfservice_value,0))
        / SUM(cash_atm_value+cash_pos_value+noncash_atm_value+noncash_pos_value+online_value+COALESCE(selfservice_value,0))
        FROM ami.vw_payments_monthly WHERE year = 2025"""))
    assert abs(v - annual.loc[2025, "cashless_share_value_pct"]) < 0.01


@needs_pg
def test_sql_row_counts():
    assert int(_psql("SELECT COUNT(*) FROM ami.fact_monthly_indicator")) == len(pd.read_csv(P / "fact_monthly_indicator.csv"))
