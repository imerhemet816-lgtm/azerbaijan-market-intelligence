"""
generate_visuals.py
===================
Produces all analytical charts (PNG 220 dpi + SVG) in visuals/<theme>/ using the
project visual identity in src/style.py, and writes statistical results to
data/processed/ (statistical_tests.csv, forecast_*.csv, growth_correlation.csv).

Run after scripts/build_analytical_datasets.py
"""
from __future__ import annotations

import sys
import warnings
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import stats_analysis as sa  # noqa: E402
from style import (AMBER, BLUE, EMERALD, GRID, INK, NAVY, RED, SKY, SLATE, TEAL, VIOLET, WHITE,  # noqa: E402
                   accent_bar, apply_style, fmt_pct, fmt_thousands, label_last, save, source, subtitle)

warnings.filterwarnings("ignore")
apply_style()
P, C, E = ROOT / "data" / "processed", ROOT / "data" / "clean", ROOT / "data" / "external"
CBAR = "Source: Central Bank of the Republic of Azerbaijan (CBAR), payment statistics tables 4.5-4.12; author's calculations."
SSC = "Source: State Statistical Committee of Azerbaijan, table 2.64; author's calculations."
WB = "Source: World Bank Global Findex Database 2025 and WDI (API, accessed 2026-12-09)."

panel = pd.read_csv(P / "analytical_monthly_panel.csv", parse_dates=["date"])
annual = pd.read_csv(P / "annual_summary.csv")
ecom = pd.read_csv(P / "ecommerce_annual.csv")
bench = pd.read_csv(E / "benchmark_findex_wdi.csv")
card = pd.read_csv(C / "card_transactions_monthly.csv", parse_dates=["date"])
eret = pd.read_csv(C / "electronic_retail_trade_annual.csv")
m0 = pd.read_csv(E / "cash_m0_secondary.csv", parse_dates=["reference_date"])
full = annual[annual["complete_year"]]


def fig_ax(w=10, h=5.2, color=BLUE):
    fig, ax = plt.subplots(figsize=(w, h))
    accent_bar(fig, color)
    return fig, ax


def date_axis(ax, interval=6):
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7] if interval == 6 else [1]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%Y" if interval == 6 else "%Y"))


# =============================================================================
# BANKING
# =============================================================================
def chart_card_base():
    d = full[full.year >= 2016]
    fig, ax = fig_ax(color=BLUE)
    bars = ax.bar(d.year, d.cards_total / 1000, color=BLUE, width=0.62, zorder=3, label="Payment cards in circulation (mln)")
    for b, v in zip(bars, d.cards_total / 1000):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.3, f"{v:.1f}", ha="center", fontsize=9, color=NAVY, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.15", fc=WHITE, ec="none", alpha=0.85), zorder=6)
    ax.set_ylabel("Cards, million")
    ax.set_ylim(0, 26)
    ax2 = ax.twinx()
    ax2.plot(d.year, 100 * d.cards_contactless / d.cards_total, color=TEAL, lw=2.6, marker="o", ms=6, zorder=4,
             label="Contactless share of cards (%)")
    ax2.set_ylim(0, 100)
    ax2.yaxis.set_major_formatter(fmt_pct())
    ax2.grid(False)
    ax2.spines[["right", "top", "left"]].set_visible(False)
    ax2.tick_params(colors=TEAL)
    ax.set_title("The card base quadrupled since 2016 and 4 in 5 cards are now contactless")
    subtitle(ax, "Payment cards issued by resident institutions (end of December) and contactless share of the card base")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left")
    source(fig, CBAR)
    return save(fig, "banking", "01_card_base_contactless")


def chart_customers():
    acc = pd.read_csv(C / "bank_accounts_ebanking_monthly.csv", parse_dates=["date"])
    d = acc[(acc.month == 12) & (acc.year >= 2016) & (acc.year <= 2025)].copy()
    base = d.iloc[0]
    fig, ax = fig_ax(color=BLUE)
    series = [("customers_individuals", "Individuals", BLUE), ("customers_entrepreneurs", "Individual entrepreneurs", VIOLET),
              ("customers_legal_entities", "Legal entities", SLATE), ("accounts_total", "Customer accounts", TEAL)]
    for col, lab, c in series:
        idx = 100 * d[col] / base[col]
        ax.plot(d.year, idx, color=c, lw=2.6 if col != "customers_legal_entities" else 1.8, marker="o", ms=4.5)
        label_last(ax, d.year.iloc[-1], idx.iloc[-1], f"{lab}  {idx.iloc[-1]:.0f}", c)
    ax.set_xlim(2015.6, 2027.6)
    ax.set_xticks(range(2016, 2026))
    ax.set_ylabel("Index, Dec 2016 = 100")
    ax.set_title("Entrepreneurs are the fastest-growing bank customer segment")
    subtitle(ax, "Number of bank customers and customer accounts, December of each year, index 2016 = 100")
    source(fig, CBAR + " Azerpost LLC included from 2016.")
    return save(fig, "banking", "02_bank_customer_growth")


def chart_infrastructure():
    d = panel.copy()
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    accent_bar(fig, BLUE, y=1.12)
    ax = axes[0]
    ax.plot(d.date, d.atm_count_est_pop, color=BLUE, lw=2.4, label="Population-based estimate")
    ax.plot(d.date, d.atm_count_est_ops, color=SKY, lw=1.4, ls="--", label="Transaction-based estimate")
    ax.set_title("ATMs: steady expansion", fontsize=12.5)
    subtitle(ax, "Estimated number of ATMs")
    ax.yaxis.set_major_formatter(fmt_thousands())
    ax.legend(loc="upper left")
    date_axis(ax, 12)
    ax = axes[1]
    ax.plot(d.date, d.pos_count_est_pop / 1000, color=VIOLET, lw=2.4, label="Population-based estimate")
    ax.plot(d.date, d.pos_count_est_ops / 1000, color="#C4B5FD", lw=1.4, ls="--", label="Transaction-based estimate")
    peak = d.loc[d.pos_count_est_pop.idxmax()]
    ax.annotate(f"Peak ~{peak.pos_count_est_pop/1000:.0f}k\n({peak.date:%b %Y})", (peak.date, peak.pos_count_est_pop / 1000),
                xytext=(-95, -10), textcoords="offset points", fontsize=9, color=NAVY,
                arrowprops=dict(arrowstyle="-", color=SLATE, lw=0.8))
    last = d.iloc[-1]
    ax.annotate(f"{last.pos_count_est_pop/1000:.0f}k in {last.date:%b %Y}", (last.date, last.pos_count_est_pop / 1000),
                xytext=(-80, -32), textcoords="offset points", fontsize=9, color=AMBER, fontweight="bold",
                arrowprops=dict(arrowstyle="-", color=AMBER, lw=0.8))
    ax.set_title("POS terminals: tripled, then contracted in 2026", fontsize=12.5)
    subtitle(ax, "Estimated number of POS terminals, thousands")
    ax.legend(loc="upper left")
    date_axis(ax, 12)
    fig.suptitle("Acceptance network: two independent derivations agree within about 2%", x=0.01, ha="left",
                 fontsize=14, fontweight="bold", color=NAVY, y=1.07)
    source(fig, "Derived estimates: World Bank population / CBAR 'population per terminal' (solid) and CBAR transaction counts / "
                "'operations per terminal' (dashed). Not official counts.")
    fig.tight_layout()
    return save(fig, "banking", "03_payment_infrastructure")


# =============================================================================
# FINTECH / CASHLESS
# =============================================================================
def chart_cashless_share():
    d = full[(full.year >= 2016)]
    fig, ax = fig_ax(color=TEAL)
    ax.bar(d.year, d.card_cash_value / 1000, color="#CBD5E1", width=0.62, label="Cash withdrawals (ATM + POS)", zorder=3)
    ax.bar(d.year, d.card_noncash_value / 1000, bottom=d.card_cash_value / 1000, color=TEAL, width=0.62,
           label="Non-cash payments (POS, online, P2P)", zorder=3)
    ax.set_ylabel("Domestic card value, bn AZN")
    ax.yaxis.set_major_formatter(fmt_thousands())
    ax2 = ax.twinx()
    ax2.plot(d.year, d.cashless_share_value_pct, color=NAVY, lw=2.4, marker="o", ms=6, zorder=5, label="Cashless share (%)")
    for x, y in zip(d.year, d.cashless_share_value_pct):
        ax2.text(x, y + 4, f"{y:.0f}%", ha="center", fontsize=9, color=NAVY, fontweight="bold")
    ax2.set_ylim(0, 100)
    ax2.grid(False)
    ax2.yaxis.set_major_formatter(fmt_pct())
    ax2.spines[["right", "top", "left"]].set_visible(False)
    ax.set_title("Two-thirds of domestic card value is now non-cash, up from 10% in 2016")
    subtitle(ax, "Domestic card turnover split into cash withdrawals and non-cash payments; line = non-cash share of value")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left")
    source(fig, CBAR)
    return save(fig, "fintech", "04_cashless_transition")


def chart_channel_mix():
    d = full[full.year >= 2022].copy()
    other = d.dom_noncash_atm_value.fillna(0) + d.dom_noncash_selfservice_value.fillna(0)
    parts = [("dom_noncash_pos_value", "POS (in-store)", BLUE), ("dom_ecom_goods_value", "E-commerce: goods", VIOLET),
             ("dom_ecom_services_value", "E-commerce: services", "#C4B5FD"), ("dom_card_to_card_value", "Card-to-card transfers", TEAL)]
    tot = d[[p[0] for p in parts]].sum(axis=1) + other
    fig, ax = fig_ax(10, 4.8, TEAL)
    left = np.zeros(len(d))
    for col, lab, c in parts:
        share = 100 * d[col].values / tot.values
        ax.barh(d.year.astype(str), share, left=left, color=c, label=lab, height=0.62, zorder=3)
        for i, (l, s) in enumerate(zip(left, share)):
            if s > 5:
                ax.text(l + s / 2, i, f"{s:.0f}%", ha="center", va="center", color=WHITE, fontsize=9.5, fontweight="bold")
        left += share
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(fmt_pct())
    ax.grid(axis="x")
    ax.grid(axis="y", visible=False)
    ax.set_title("P2P transfers drive the cashless story: two-thirds of non-cash card value")
    subtitle(ax, "Composition of domestic non-cash card payments by value (ATM/self-service payments < 0.3%, not labelled)")
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.08))
    source(fig, CBAR)
    return save(fig, "fintech", "05_noncash_channel_mix")


def chart_cash_vs_noncash_monthly():
    d = panel
    fig, ax = fig_ax(color=TEAL)
    ax.plot(d.date, d.card_noncash_value / 1000, color=TEAL, lw=1.0, alpha=0.35)
    ax.plot(d.date, d.card_noncash_value_roll3 / 1000, color=TEAL, lw=2.8, label="Non-cash payments (3-month avg)")
    ax.plot(d.date, d.card_cash_value / 1000, color=SLATE, lw=1.0, alpha=0.35)
    ax.plot(d.date, d.card_cash_value_roll3 / 1000, color=SLATE, lw=2.8, label="Cash withdrawals (3-month avg)")
    cross = d.loc[(d.card_noncash_value_roll3 > d.card_cash_value_roll3).idxmax(), "date"]
    ax.axvline(cross, color=AMBER, lw=1, ls=":")
    ax.text(cross, ax.get_ylim()[1] * 0.92, f"  Non-cash overtakes cash\n  ({cross:%b %Y})", color=AMBER, fontsize=9, fontweight="bold")
    ax.axvspan(pd.Timestamp("2026-01-01"), d.date.max(), color=AMBER, alpha=0.07)
    ax.text(pd.Timestamp("2026-01-15"), 1.0, "2026: cash flat YoY\nnon-cash +7%", fontsize=8.5, color=NAVY)
    ax.set_ylabel("bn AZN per month")
    date_axis(ax)
    ax.legend(loc="upper left")
    ax.set_title("Cash withdrawals have stopped growing in 2026 while non-cash keeps rising")
    subtitle(ax, "Monthly domestic card cash withdrawals vs non-cash payments, bn AZN (thin lines = monthly values)")
    source(fig, CBAR)
    return save(fig, "fintech", "06_cash_vs_noncash_monthly")


def chart_cash_paradox():
    d = panel[panel.date >= "2025-01-01"].copy()
    fig, ax = fig_ax(10, 4.8, AMBER)
    ax.bar(d.date, d.card_cash_value_yoy_pct, width=20, color=[AMBER if v < 5 else SLATE for v in d.card_cash_value_yoy_pct],
           zorder=3, label="Card cash withdrawals, YoY %")
    ax.axhline(0, color=INK, lw=0.8)
    m = m0[m0.yoy_pct_reported.notna()]
    ax.plot(m.reference_date, m.yoy_pct_reported, color=RED, marker="D", lw=0, ms=8, zorder=4,
            label="Cash in circulation (M0), YoY % - secondary reports")
    ax.yaxis.set_major_formatter(fmt_pct())
    date_axis(ax)
    ax.legend(loc="upper right")
    ax.set_title("The cash paradox: ATM withdrawals stall while cash in circulation still grows ~13%")
    subtitle(ax, "Year-over-year growth of card cash withdrawals (bars) vs M0 money supply growth (diamonds)")
    source(fig, CBAR + " M0: CBAR data as reported by Report.az and Trend (secondary sources).")
    return save(fig, "fintech", "07_cash_paradox")


def chart_ebanking():
    d = panel[panel.date >= "2022-01-01"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    accent_bar(fig, TEAL, y=1.12)
    ax = axes[0]
    ax.stackplot(d.date, d.mobile_banking_count / 1000, d.internet_banking_count / 1000, colors=[TEAL, BLUE],
                 labels=["Mobile banking", "Internet banking"], alpha=0.9)
    ax.set_title("Mobile is 97% of e-banking operations", fontsize=12.5)
    subtitle(ax, "Operations per month, millions")
    ax.legend(loc="upper left")
    date_axis(ax, 12)
    ax = axes[1]
    ax.plot(d.date, d.avg_mobile_txn_azn, color=TEAL, lw=2.6, label="Mobile banking")
    ax.set_title("...and the average mobile ticket fell by ~45%", fontsize=12.5)
    subtitle(ax, "Average value per mobile banking operation, AZN")
    ax.yaxis.set_major_formatter(fmt_thousands())
    date_axis(ax, 12)
    for x, lbl in [(d.iloc[0], "start"), (d.iloc[-1], "end")]:
        ax.annotate(f"{x.avg_mobile_txn_azn:.0f} AZN", (x.date, x.avg_mobile_txn_azn), xytext=(0, 10), textcoords="offset points",
                    ha="center", fontsize=9, color=NAVY, fontweight="bold")
    fig.suptitle("Digital banking has become an everyday, small-ticket habit", x=0.01, ha="left",
                 fontsize=14, fontweight="bold", color=NAVY, y=1.07)
    source(fig, CBAR + " E-banking series available from January 2022.")
    fig.tight_layout()
    return save(fig, "fintech", "08_mobile_internet_banking")


def chart_emoney():
    em = pd.read_csv(C / "electronic_money_monthly.csv", parse_dates=["date"])
    fig, ax = fig_ax(10, 4.6, TEAL)
    comps = [("emoney_transfer_value", "Transfers to accounts/instruments", TEAL), ("emoney_ecom_value", "E-commerce payments", VIOLET),
             ("emoney_terminal_value", "ATM/POS/kiosk payments", BLUE), ("emoney_cash_value", "Cash withdrawals", SLATE),
             ("emoney_other_value", "Other", GRID)]
    bottom = np.zeros(len(em))
    for col, lab, c in comps:
        ax.bar(em.date, em[col], bottom=bottom, width=22, color=c, label=lab, zorder=3)
        bottom += em[col].values
    ax.set_ylabel("mln AZN per month")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.08))
    share = 100 * em.emoney_transfer_value.sum() / em.emoney_total_value.sum()
    ax.set_title(f"E-money is mainly a transfer rail: {share:.0f}% of 2026 e-money spending is transfers")
    subtitle(ax, "Expenditure transactions with electronic money by purpose, Jan-Oct 2026 (only period published)")
    source(fig, CBAR + " Table 4.12.", y=-0.13)
    return save(fig, "fintech", "09_emoney_mix_2026")


# =============================================================================
# E-COMMERCE
# =============================================================================
def chart_eretail():
    d = ecom
    fig, ax = fig_ax(color=VIOLET)
    ax.bar(d.year, d.eretail_turnover_mln, color=VIOLET, width=0.62, zorder=3, label="E-retail turnover, mln AZN")
    for x, v in zip(d.year, d.eretail_turnover_mln):
        ax.text(x, v + 5, f"{v:.0f}", ha="center", fontsize=8.5, color=NAVY,
                bbox=dict(boxstyle="round,pad=0.12", fc=WHITE, ec="none", alpha=0.85), zorder=6)
    ax.set_ylabel("mln AZN")
    ax2 = ax.twinx()
    ax2.plot(d.year, d.eretail_share_of_retail, color=AMBER, lw=2.4, marker="o", ms=5, label="Share of total retail (%)")
    ax2.set_ylim(0, 0.6)
    ax2.yaxis.set_major_formatter(fmt_pct(2))
    ax2.grid(False)
    ax2.spines[["right", "top", "left"]].set_visible(False)
    ax.annotate("2025: +80% nominal,\n+72% real", (2025, 285), xytext=(-150, -10), textcoords="offset points", fontsize=9,
                color=NAVY, fontweight="bold", arrowprops=dict(arrowstyle="-", color=SLATE, lw=0.8))
    ax.set_title("Official e-retail nearly doubled in 2025 but is still only 0.42% of retail trade")
    subtitle(ax, "Electronic retail trade turnover (bars) and its share of total retail trade turnover (line)")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left")
    source(fig, SSC)
    return save(fig, "ecommerce", "10_eretail_turnover_share")


def chart_measurement_gap():
    d = ecom[ecom.year >= 2022]
    x = np.arange(len(d))
    w = 0.26
    fig, ax = fig_ax(color=VIOLET)
    ax.bar(x - w, d.eretail_turnover_mln, w, color=AMBER, label="Official e-retail turnover (SSC)", zorder=3)
    ax.bar(x, d.dom_ecom_goods_value, w, color=VIOLET, label="Card e-commerce: goods (CBAR)", zorder=3)
    ax.bar(x + w, d.dom_ecom_services_value, w, color="#C4B5FD", label="Card e-commerce: services (CBAR)", zorder=3)
    for i, r in enumerate(d.itertuples()):
        ax.text(i - w, r.eretail_turnover_mln + 250, f"{r.eretail_turnover_mln:.0f}", ha="center", fontsize=8.5, color=NAVY)
        ax.text(i, r.dom_ecom_goods_value + 250, f"{r.dom_ecom_goods_value:,.0f}", ha="center", fontsize=8.5, color=NAVY)
        ax.text(i + w, r.dom_ecom_services_value + 250, f"{r.dom_ecom_services_value:,.0f}", ha="center", fontsize=8.5, color=NAVY)
    ax.set_xticks(x, d.year.astype(str))
    ax.set_ylabel("mln AZN")
    ax.yaxis.set_major_formatter(fmt_thousands())
    ax.legend(loc="upper left")
    ax.set_title("Card payments for online goods are 10x official e-retail turnover")
    subtitle(ax, "Three e-commerce metrics that are often confused: they measure different things and must not be interchanged")
    source(fig, "Sources: SSC table 2.64; CBAR table 4.5. Official e-retail covers enterprise-reported online retail sales; card "
                "e-commerce covers all online card payments.")
    return save(fig, "ecommerce", "11_ecommerce_measurement_gap")


def chart_card_ecom_monthly():
    d = panel[panel.date >= "2022-01-01"]
    fig, ax = fig_ax(color=VIOLET)
    ax.plot(d.date, d.dom_ecom_services_value, color="#A78BFA", lw=1.8, label="Services (mln AZN)")
    ax.plot(d.date, d.dom_ecom_goods_value, color=VIOLET, lw=2.6, label="Goods (mln AZN)")
    ax.fill_between(d.date, 0, d.dom_ecom_goods_value, color=VIOLET, alpha=0.08)
    ax.set_ylabel("mln AZN per month")
    date_axis(ax)
    ax.legend(loc="upper left")
    ax.set_title("Online card spending is dominated by services; goods are a smaller, steadier stream")
    subtitle(ax, "Domestic card e-commerce payments by type, monthly")
    source(fig, CBAR)
    return save(fig, "ecommerce", "12_card_ecommerce_monthly")


# =============================================================================
# STATISTICS
# =============================================================================
def chart_seasonality():
    c = card[(card.year >= 2020) & (card.year <= 2025)].copy()
    c["idx"] = 100 * c.txn_all_value / c.groupby("year").txn_all_value.transform("mean")
    pv = c.pivot(index="year", columns="month", values="idx")
    fig, ax = plt.subplots(figsize=(11, 4.9))
    accent_bar(fig, BLUE)
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("brand", ["#E0F2FE", "#7DD3FC", BLUE, NAVY])
    im = ax.imshow(pv.values, cmap=cmap, aspect="auto", vmin=65, vmax=140)
    ax.set_xticks(range(12), ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
    ax.set_yticks(range(len(pv)), pv.index)
    ax.grid(False)
    for i in range(pv.shape[0]):
        for j in range(12):
            v = pv.values[i, j]
            ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=8.5, color=WHITE if v > 105 else NAVY)
    cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01)
    cb.outline.set_visible(False)
    ax.set_title("December peaks at ~130% of an average month; January troughs at ~75%")
    subtitle(ax, "Seasonal index of total card turnover: month value / annual monthly mean x 100")
    source(fig, CBAR)
    return save(fig, "statistical_analysis", "13_seasonality_heatmap")


def chart_h3(h3):
    d = h3["_data"]
    fig, ax = fig_ax(9, 5.4, BLUE)
    sc = ax.scatter(d.g_terminals, d.g_pos_txn, c=d.date.dt.year, cmap="viridis", s=40, zorder=3, edgecolor=WHITE, lw=0.5)
    xs = np.linspace(d.g_terminals.min(), d.g_terminals.max(), 50)
    a = d.g_pos_txn.mean() - h3["_beta"] * d.g_terminals.mean()
    ax.plot(xs, a + h3["_beta"] * xs, color=RED, lw=1.8, ls="--", label=f"OLS fit, beta = {h3['_beta']:.2f} (HAC p = {h3['p_value']:.3f})")
    cb = fig.colorbar(sc, ax=ax, fraction=0.035, pad=0.01)
    cb.set_label("Year", color=SLATE)
    cb.outline.set_visible(False)
    ax.set_xlabel("POS terminal network, YoY log growth (%)")
    ax.set_ylabel("POS card payments (count), YoY log growth (%)")
    ax.grid(axis="x")
    ax.legend(loc="upper right")
    ax.set_title("H3: terminal expansion did not coincide with faster payment growth")
    subtitle(ax, "Monthly year-over-year growth, 2021-2026; colour = year. Association only, not causal")
    source(fig, CBAR + " Terminal counts derived from population-per-terminal ratios.")
    return save(fig, "statistical_analysis", "14_h3_infrastructure_vs_payments")


def chart_corr(cm, n):
    fig, ax = plt.subplots(figsize=(8, 6.4))
    accent_bar(fig, BLUE)
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("div", [RED, "#FEE2E2", WHITE, "#CCFBF1", TEAL])
    im = ax.imshow(cm.values, cmap=cmap, vmin=-1, vmax=1)
    ax.set_xticks(range(len(cm)), cm.columns, rotation=35, ha="right")
    ax.set_yticks(range(len(cm)), cm.index)
    ax.grid(False)
    for i in range(len(cm)):
        for j in range(len(cm)):
            ax.text(j, i, f"{cm.values[i, j]:.2f}", ha="center", va="center", fontsize=9.5, color=NAVY)
    cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
    cb.outline.set_visible(False)
    ax.set_title("Growth rates move together - one shared adoption cycle")
    subtitle(ax, f"Spearman correlation of YoY growth rates, monthly 2023-2026 (n = {n})")
    source(fig, CBAR + " Growth rates used instead of levels to avoid spurious trend correlation.")
    return save(fig, "statistical_analysis", "15_growth_correlation_heatmap")


def chart_forecast(test_pred, fwd, best, res):
    hist = panel[["date", "txn_all_value"]]
    fwd = fwd.copy()
    fwd["date"] = pd.to_datetime(fwd["date"])
    fig, ax = fig_ax(11, 5.2, BLUE)
    ax.plot(hist.date, hist.txn_all_value / 1000, color=NAVY, lw=2.2, label="Actual")
    ax.plot(test_pred.date, test_pred[best] / 1000, color=SKY, lw=2, ls="--", label=f"Back-test: {best}")
    ax.plot(test_pred.date, test_pred["Seasonal naive"] / 1000, color=SLATE, lw=1.4, ls=":", label="Back-test: seasonal naive baseline")
    ax.fill_between(fwd.date, fwd.lo95 / 1000, fwd.hi95 / 1000, color=BLUE, alpha=0.12, label="95% interval")
    ax.fill_between(fwd.date, fwd.lo80 / 1000, fwd.hi80 / 1000, color=BLUE, alpha=0.22, label="80% interval")
    ax.plot(fwd.date, fwd.forecast / 1000, color=BLUE, lw=2.6, label="Forecast")
    ax.axvline(test_pred.date.min(), color=GRID, lw=1)
    ax.text(test_pred.date.min(), ax.get_ylim()[1] * 0.97, "  hold-out test", fontsize=8.5, color=SLATE, va="top")
    ax.set_ylabel("bn AZN per month")
    date_axis(ax)
    ax.legend(loc="upper left", ncol=2, fontsize=8.5)
    r = res.set_index("model")
    ax.set_title("Card turnover outlook: growth continues, but slower")
    subtitle(ax, f"Monthly card turnover with 8-month forecast. Hold-out MAPE: {best} {r.loc[best,'MAPE_pct']:.1f}% vs seasonal naive "
                 f"{r.loc['Seasonal naive','MAPE_pct']:.1f}%")
    source(fig, CBAR + " Forecast is a monitoring band, not a target.")
    return save(fig, "statistical_analysis", "16_card_turnover_forecast")


# =============================================================================
# BENCHMARKING & MACRO
# =============================================================================
def chart_benchmark():
    latest = bench.sort_values("year").groupby(["country", "indicator_code"]).tail(1)
    pv = latest.pivot(index="country", columns="indicator_code", values="value_pct")
    pv = pv.sort_values("FX.OWN.TOTL.ZS")
    fig, ax = fig_ax(10.5, 5, BLUE)
    y = np.arange(len(pv))
    h = 0.26
    ax.barh(y + h, pv["IT.NET.USER.ZS"], h, color="#CBD5E1", label="Internet users (% of population, 2024)", zorder=3)
    ax.barh(y, pv["FX.OWN.TOTL.ZS"], h, color=[AMBER if c == "Azerbaijan" else BLUE for c in pv.index],
            label="Account ownership (% adults 15+, 2024)", zorder=3)
    ax.barh(y - h, pv["fin2.t.d"], h, color=[("#FCD34D" if c == "Azerbaijan" else SKY) for c in pv.index],
            label="Debit card ownership (% adults 15+, 2024)", zorder=3)
    for i, c in enumerate(pv.index):
        for off, col in [(h, "IT.NET.USER.ZS"), (0, "FX.OWN.TOTL.ZS"), (-h, "fin2.t.d")]:
            ax.text(pv.loc[c, col] + 0.8, i + off, f"{pv.loc[c, col]:.0f}", va="center", fontsize=8.5, color=NAVY)
    ax.set_yticks(y, pv.index)
    ax.set_xlim(0, 105)
    ax.xaxis.set_major_formatter(fmt_pct())
    ax.grid(axis="x")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right", fontsize=8.5)
    ax.set_title("Azerbaijan is the most connected but least banked of its peers")
    subtitle(ax, "Internet use vs account and debit card ownership, latest Global Findex wave (2024 survey)")
    source(fig, WB)
    return save(fig, "benchmarking", "17_findex_benchmark")


def chart_account_trend():
    d = bench[bench.indicator_code == "FX.OWN.TOTL.ZS"]
    fig, ax = fig_ax(10, 5, BLUE)
    colors = {"Azerbaijan": AMBER, "Georgia": TEAL, "Kazakhstan": BLUE, "Turkiye": VIOLET}
    for c, g in d.groupby("country"):
        g = g.sort_values("year")
        ax.plot(g.year, g.value_pct, color=colors[c], lw=3 if c == "Azerbaijan" else 2, marker="o", ms=6)
        dy = {"Turkiye": 5, "Georgia": -6}.get(c, 0)
        label_last(ax, g.year.iloc[-1], g.value_pct.iloc[-1], f"{c} {g.value_pct.iloc[-1]:.0f}%", colors[c], dy=dy)
    ax.set_xlim(2010.5, 2026.8)
    ax.set_xticks([2011, 2014, 2017, 2021, 2024])
    ax.set_ylim(0, 100)
    ax.yaxis.set_major_formatter(fmt_pct())
    ax.set_title("Azerbaijan is catching up fast - +4 pp a year since 2017 - but still ~25 pp behind")
    subtitle(ax, "Account ownership, % of adults 15+, Global Findex survey waves (2021/2022 wave year differs by country)")
    source(fig, WB)
    return save(fig, "benchmarking", "18_account_ownership_trend")


def chart_macro():
    d = full[full.year >= 2019]
    fig, ax = fig_ax(10, 5, SLATE)
    ax.plot(d.year, d.card_noncash_value / 1000, color=TEAL, lw=2.6, marker="o", label="Non-cash card value, nominal")
    ax.plot(d.year, d.card_noncash_value_real2020 / 1000, color=TEAL, lw=2, ls="--", marker="o", mfc=WHITE,
            label="Non-cash card value, real (2020 prices, CPI-deflated)")
    ax.set_ylabel("bn AZN")
    ax2 = ax.twinx()
    ax2.bar(d.year, d.cpi_inflation_pct, color=AMBER, alpha=0.35, width=0.5, label="CPI inflation (%, right)")
    ax2.set_ylim(0, 40)
    ax2.grid(False)
    ax2.yaxis.set_major_formatter(fmt_pct())
    ax2.spines[["right", "top", "left"]].set_visible(False)
    r = d.set_index("year")
    real_cagr = 100 * ((r.loc[2025, "card_noncash_value_real2020"] / r.loc[2020, "card_noncash_value_real2020"]) ** (1 / 5) - 1)
    ax.set_title(f"Inflation explains little of the boom: real non-cash value grew {real_cagr:.0f}% a year 2020-2025")
    subtitle(ax, "Domestic non-cash card value, nominal vs real; CPI inflation on right axis")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left")
    source(fig, CBAR + " CPI: World Bank WDI (FP.CPI.TOTL.ZG).")
    return save(fig, "macro", "19_nominal_vs_real_growth")


def main():
    made = []
    for fn in [chart_card_base, chart_customers, chart_infrastructure, chart_cashless_share, chart_channel_mix,
               chart_cash_vs_noncash_monthly, chart_cash_paradox, chart_ebanking, chart_emoney, chart_eretail,
               chart_measurement_gap, chart_card_ecom_monthly, chart_seasonality, chart_benchmark,
               chart_account_trend, chart_macro]:
        made += fn()

    # ---- statistics + forecast ------------------------------------------
    h1 = sa.test_h1_cashless_trend(panel)
    h2 = sa.test_h2_eretail_vs_cashless(card, eret)
    h3 = sa.test_h3_infrastructure(panel)
    h4 = sa.test_h4_cash_plateau(panel)
    made += chart_h3(h3)
    cm, n = sa.growth_correlation(panel)
    cm.to_csv(P / "growth_correlation.csv", index_label="variable")
    made += chart_corr(cm, n)
    res, test_pred, fwd, best = sa.forecast_card_turnover(panel)
    res.to_csv(P / "forecast_model_comparison.csv", index=False)
    test_pred.to_csv(P / "forecast_backtest.csv", index=False)
    fwd.to_csv(P / "forecast_card_turnover.csv", index=False)
    made += chart_forecast(test_pred, fwd, best, res)
    tests = pd.DataFrame([{k: v for k, v in t.items() if not k.startswith("_")} for t in [h1, h2, h3, h4]])
    tests.to_csv(P / "statistical_tests.csv", index=False)
    print(f"{len(made)} chart files written; best forecast model: {best}")


if __name__ == "__main__":
    main()
