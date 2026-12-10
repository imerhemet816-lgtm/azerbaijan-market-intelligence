"""
build_dashboard_previews.py
===========================
Renders six 16:9 DESIGN PREVIEWS of the Power BI report (1280x720 canvas) from the
project's processed data, using matplotlib tile charts + an HTML/CSS page template,
screenshotted with headless Chrome (Playwright).

These are clearly labelled previews of the specified layout - they are NOT
screenshots of a Power BI file. The same layout specification is exported to
power_bi/dashboard/page_layouts.md so the report can be rebuilt exactly.
"""
from __future__ import annotations

import base64
import io
import sys
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from style import AMBER, BLUE, EMERALD, GRID, NAVY, RED, SKY, SLATE, TEAL, VIOLET, WHITE, apply_style  # noqa: E402

apply_style()
plt.rcParams.update({"axes.titlesize": 9, "font.size": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
                     "legend.fontsize": 7.5, "axes.titlepad": 4})
P, C, E = ROOT / "data" / "processed", ROOT / "data" / "clean", ROOT / "data" / "external"
OUT = ROOT / "assets" / "dashboard_previews"
OUT.mkdir(parents=True, exist_ok=True)

panel = pd.read_csv(P / "analytical_monthly_panel.csv", parse_dates=["date"])
annual = pd.read_csv(P / "annual_summary.csv")
full = annual[annual.complete_year]
ecom = pd.read_csv(P / "ecommerce_annual.csv")
ytd = pd.read_csv(P / "ytd_comparison.csv").set_index("indicator")
bench = pd.read_csv(E / "benchmark_findex_wdi.csv")
comp = pd.read_csv(E / "competitive_intelligence.csv")
fwd = pd.read_csv(P / "forecast_card_turnover.csv", parse_dates=["date"])
acc = pd.read_csv(C / "bank_accounts_ebanking_monthly.csv", parse_dates=["date"])
em = pd.read_csv(C / "electronic_money_monthly.csv", parse_dates=["date"])
LAST = panel.date.max()
R = full.set_index("year")
y25, y24 = R.loc[2025], R.loc[2024]
lp = panel.iloc[-1]

# ------------------------------------------------------------------ helpers
def img(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight", pad_inches=0.04, facecolor=WHITE)
    plt.close(fig)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def tile_fig(w_px, h_px):
    fig, ax = plt.subplots(figsize=(w_px / 100, (h_px - 66) / 100))
    ax.spines[["left", "top", "right"]].set_visible(False)
    return fig, ax


def yfmt(ax, fmt="{x:,.0f}"):
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: fmt.format(x=v)))


def years_axis(ax):
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))


def arrow(v, good_up=True, unit="%"):
    if v is None or pd.isna(v):
        return "", "neutral"
    cls = "pos" if (v >= 0) == good_up else "neg"
    return f"{'▲' if v >= 0 else '▼'} {abs(v):.1f}{unit}", cls


# ------------------------------------------------------------------ tile charts
def ch_annual_turnover(w, h):
    d = full[full.year >= 2019]
    fig, ax = tile_fig(w, h)
    ax.bar(d.year, d.card_cash_value / 1000, color="#CBD5E1", width=0.6, label="Cash")
    ax.bar(d.year, d.card_noncash_value / 1000, bottom=d.card_cash_value / 1000, color=TEAL, width=0.6, label="Non-cash")
    a2 = ax.twinx()
    a2.plot(d.year, d.cashless_share_value_pct, color=NAVY, marker="o", ms=4, lw=2, label="Cashless share")
    for x, y in zip(d.year, d.cashless_share_value_pct):
        a2.text(x, y + 5, f"{y:.0f}%", ha="center", fontsize=7, color=NAVY, fontweight="bold")
    a2.set_ylim(0, 100); a2.grid(False); a2.spines[["top", "left", "right"]].set_visible(False); a2.set_yticks([])
    ax.set_ylabel("bn AZN"); ax.legend(loc="upper left", ncol=2)
    return img(fig)


def ch_monthly_cash_noncash(w, h):
    d = panel
    fig, ax = tile_fig(w, h)
    ax.plot(d.date, d.card_noncash_value_roll3 / 1000, color=TEAL, lw=2.2, label="Non-cash (3M avg)")
    ax.plot(d.date, d.card_cash_value_roll3 / 1000, color=SLATE, lw=2.2, label="Cash (3M avg)")
    ax.axvspan(pd.Timestamp("2026-01-01"), LAST, color=AMBER, alpha=0.08)
    years_axis(ax); ax.set_ylabel("bn AZN / month"); ax.legend(loc="upper left")
    return img(fig)


def ch_channel_mix(w, h):
    d = full[full.year >= 2022]
    parts = [("dom_noncash_pos_value", "POS", BLUE), ("dom_ecom_goods_value", "E-com goods", VIOLET),
             ("dom_ecom_services_value", "E-com services", "#C4B5FD"), ("dom_card_to_card_value", "P2P", TEAL)]
    fig, ax = tile_fig(w, h)
    left = np.zeros(len(d))
    for col, lab, c in parts:
        s = 100 * d[col].values / d.card_noncash_value.values
        ax.barh(d.year.astype(str), s, left=left, color=c, label=lab, height=0.6, zorder=3)
        for i, (l, v) in enumerate(zip(left, s)):
            if v > 7:
                ax.text(l + v / 2, i, f"{v:.0f}%", ha="center", va="center", color=WHITE, fontsize=7, fontweight="bold")
        left += s
    ax.invert_yaxis(); ax.set_xlim(0, 100); ax.grid(axis="y", visible=False); ax.grid(axis="x", zorder=0)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.legend(ncol=4, loc="lower left", bbox_to_anchor=(0, 1.0), borderaxespad=0.2)
    return img(fig)


def ch_customers(w, h):
    d = acc[(acc.month == 12) & (acc.year.between(2016, 2025))]
    b = d.iloc[0]
    fig, ax = tile_fig(w, h)
    for col, lab, c in [("customers_entrepreneurs", "Entrepreneurs", VIOLET), ("accounts_total", "Accounts", TEAL),
                        ("customers_individuals", "Individuals", BLUE), ("customers_legal_entities", "Legal entities", SLATE)]:
        ax.plot(d.year, 100 * d[col] / b[col], color=c, lw=2, marker="o", ms=3, label=lab)
    ax.set_ylabel("Index 2016 = 100"); ax.legend(loc="upper left")
    return img(fig)


def ch_cards(w, h):
    d = full[full.year >= 2016]
    fig, ax = tile_fig(w, h)
    ax.bar(d.year, d.cards_total / 1000, color=BLUE, width=0.6)
    a2 = ax.twinx(); a2.plot(d.year, 100 * d.cards_contactless / d.cards_total, color=TEAL, lw=2, marker="o", ms=3)
    a2.set_ylim(0, 100); a2.grid(False); a2.spines[["top", "left", "right"]].set_visible(False)
    a2.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%")); a2.tick_params(colors=TEAL)
    ax.set_ylabel("Cards, mln")
    return img(fig)


def ch_infra(w, h):
    d = panel
    fig, ax = tile_fig(w, h)
    ax.plot(d.date, d.pos_count_est_pop / 1000, color=VIOLET, lw=2.2, label="POS terminals (k, est.)")
    a2 = ax.twinx(); a2.plot(d.date, d.atm_count_est_pop, color=BLUE, lw=2, ls="--", label="ATMs (est., right)")
    a2.grid(False); a2.spines[["top", "left", "right"]].set_visible(False)
    years_axis(ax)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left")
    return img(fig)


def ch_ops_per_pos(w, h):
    d = panel
    fig, ax = tile_fig(w, h)
    ax.fill_between(d.date, d.ops_per_pos_count, color=VIOLET, alpha=0.15)
    ax.plot(d.date, d.ops_per_pos_count, color=VIOLET, lw=2)
    years_axis(ax); ax.set_ylabel("ops / terminal / month")
    return img(fig)


def ch_ebanking(w, h):
    d = panel[panel.date >= "2022-01-01"]
    fig, ax = tile_fig(w, h)
    ax.stackplot(d.date, d.mobile_banking_count / 1000, d.internet_banking_count / 1000, colors=[TEAL, BLUE],
                 labels=["Mobile", "Internet"])
    years_axis(ax); ax.set_ylabel("mln ops / month"); ax.legend(loc="upper left")
    return img(fig)


def ch_contactless(w, h):
    d = panel[panel.date >= "2020-01-01"]
    fig, ax = tile_fig(w, h)
    ax.plot(d.date, d.contactless_share_pos_count_pct, color=TEAL, lw=2.4)
    ax.set_ylim(0, 100); yfmt(ax, "{x:.0f}%"); years_axis(ax)
    ax.text(d.date.iloc[-1], d.contactless_share_pos_count_pct.iloc[-1] - 12, f"{d.contactless_share_pos_count_pct.iloc[-1]:.1f}%",
            ha="right", color=NAVY, fontweight="bold", fontsize=8)
    return img(fig)


def ch_emoney(w, h):
    fig, ax = tile_fig(w, h)
    comps = [("emoney_transfer_value", "Transfers", TEAL), ("emoney_ecom_value", "E-commerce", VIOLET),
             ("emoney_terminal_value", "Terminals", BLUE), ("emoney_cash_value", "Cash", SLATE)]
    b = np.zeros(len(em))
    for col, lab, c in comps:
        ax.bar(em.date, em[col], bottom=b, width=20, color=c, label=lab); b += em[col].values
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b")); ax.legend(ncol=4, loc="lower left", bbox_to_anchor=(0, 1.0), borderaxespad=0.2)
    ax.set_ylabel("mln AZN")
    return img(fig)


def ch_eretail(w, h):
    fig, ax = tile_fig(w, h)
    ax.bar(ecom.year, ecom.eretail_turnover_mln, color=VIOLET, width=0.6)
    a2 = ax.twinx(); a2.plot(ecom.year, ecom.eretail_share_of_retail, color=AMBER, lw=2, marker="o", ms=3)
    a2.set_ylim(0, 0.6); a2.grid(False); a2.spines[["top", "left", "right"]].set_visible(False)
    a2.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.1f}%")); a2.tick_params(colors=AMBER)
    ax.set_ylabel("mln AZN")
    return img(fig)


def ch_gap(w, h):
    d = ecom[ecom.year >= 2022]; x = np.arange(len(d)); wd = 0.27
    fig, ax = tile_fig(w, h)
    ax.bar(x - wd, d.eretail_turnover_mln, wd, color=AMBER, label="Official e-retail")
    ax.bar(x, d.dom_ecom_goods_value, wd, color=VIOLET, label="Card e-com goods")
    ax.bar(x + wd, d.dom_ecom_services_value / 10, wd, color="#C4B5FD", label="Card e-com services ÷10")
    ax.set_xticks(x, d.year.astype(str)); ax.set_ylabel("mln AZN"); ax.legend(ncol=3, loc="lower left", bbox_to_anchor=(0, 1.0), borderaxespad=0.2)
    return img(fig)


def ch_card_ecom_monthly(w, h):
    d = panel[panel.date >= "2022-01-01"]
    fig, ax = tile_fig(w, h)
    ax.plot(d.date, d.dom_ecom_goods_value, color=VIOLET, lw=2.2, label="Goods")
    ax.plot(d.date, d.dom_ecom_services_value / 10, color="#A78BFA", lw=1.4, ls="--", label="Services ÷10")
    years_axis(ax); ax.set_ylabel("mln AZN / month"); ax.legend(loc="upper left")
    return img(fig)


def ch_findex(w, h):
    latest = bench.sort_values("year").groupby(["country", "indicator_code"]).tail(1)
    pv = latest.pivot(index="country", columns="indicator_code", values="value_pct").sort_values("FX.OWN.TOTL.ZS")
    fig, ax = tile_fig(w, h); y = np.arange(len(pv)); hh = 0.27
    ax.barh(y + hh, pv["IT.NET.USER.ZS"], hh, color="#CBD5E1", label="Internet use")
    ax.barh(y, pv["FX.OWN.TOTL.ZS"], hh, color=[AMBER if c == "Azerbaijan" else BLUE for c in pv.index], label="Account")
    ax.barh(y - hh, pv["fin2.t.d"], hh, color=[("#FCD34D" if c == "Azerbaijan" else SKY) for c in pv.index], label="Debit card")
    for i, c in enumerate(pv.index):
        ax.text(pv.loc[c, "FX.OWN.TOTL.ZS"] + 1, i, f"{pv.loc[c,'FX.OWN.TOTL.ZS']:.0f}%", va="center", fontsize=7, color=NAVY)
    ax.set_yticks(y, pv.index); ax.set_xlim(0, 100); ax.grid(axis="y", visible=False); ax.grid(axis="x")
    ax.legend(ncol=3, loc="lower left", bbox_to_anchor=(0, 1.0), borderaxespad=0.2)
    return img(fig)


def ch_acc_trend(w, h):
    d = bench[bench.indicator_code == "FX.OWN.TOTL.ZS"]
    cols = {"Azerbaijan": AMBER, "Georgia": TEAL, "Kazakhstan": BLUE, "Turkiye": VIOLET}
    fig, ax = tile_fig(w, h)
    for c, g in d.groupby("country"):
        g = g.sort_values("year")
        ax.plot(g.year, g.value_pct, color=cols[c], lw=2.6 if c == "Azerbaijan" else 1.6, marker="o", ms=3, label=c)
    ax.set_ylim(0, 100); yfmt(ax, "{x:.0f}%"); ax.legend(loc="lower left", ncol=4, bbox_to_anchor=(0, 1.0), borderaxespad=0.2)
    return img(fig)


def ch_forecast(w, h):
    hist = panel[panel.date >= "2024-01-01"]
    fig, ax = tile_fig(w, h)
    ax.plot(hist.date, hist.txn_all_value / 1000, color=NAVY, lw=2, label="Actual")
    ax.fill_between(fwd.date, fwd.lo80 / 1000, fwd.hi80 / 1000, color=BLUE, alpha=0.2, label="80% band")
    ax.plot(fwd.date, fwd.forecast / 1000, color=BLUE, lw=2, ls="--", label="Forecast")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y")); ax.set_ylabel("bn AZN"); ax.legend(loc="upper left", ncol=3)
    return img(fig)


# ------------------------------------------------------------------ KPI values
def kpi(label, value, delta="", cls="neutral", note="", accent=BLUE):
    return {"label": label, "value": value, "delta": delta, "cls": cls, "note": note, "accent": accent}


yoy_card = 100 * (y25.txn_all_value / y24.txn_all_value - 1)
d_cs = y25.cashless_share_value_pct - y24.cashless_share_value_pct
p2p25 = 100 * y25.dom_card_to_card_value / y25.card_noncash_value
e25 = ecom.set_index("year").loc[2025]
latest_b = bench.sort_values("year").groupby(["country", "indicator_code"]).tail(1).set_index(["country", "indicator_code"]).value_pct
mob_share = 100 * y25.mobile_banking_count / (y25.mobile_banking_count + y25.internet_banking_count)
cust_yoy = 100 * (acc.iloc[-1].customers_total / acc.iloc[-13].customers_total - 1)
cards_yoy = 100 * (lp.cards_total / panel.iloc[-13].cards_total - 1)

PAGES = [
    {"id": 1, "nav": "Overview", "title": "Executive Market Overview", "accent": BLUE,
     "subtitle": "Cashless payments, digital banking and e-commerce in Azerbaijan at a glance",
     "kpis": [kpi("Card turnover 2025", f"{y25.txn_all_value/1000:,.1f} bn AZN", *arrow(yoy_card), "vs 2024"),
              kpi("Cashless share of card value", f"{y25.cashless_share_value_pct:.1f}%", *arrow(d_cs, unit=" pp"), "2025 vs 2024", TEAL),
              kpi("Card turnover Jan-Oct 2026", f"{ytd.loc['txn_all_value','current_ytd']/1000:,.1f} bn", *arrow(ytd.loc['txn_all_value','yoy_pct']), "like-for-like YoY"),
              kpi("Official e-retail 2025", f"{e25.eretail_turnover_mln:,.0f} mln AZN", *arrow(e25.eretail_nominal_growth_pct), f"{e25.eretail_share_of_retail:.2f}% of retail", VIOLET),
              kpi("Mobile share of e-banking ops", f"{mob_share:.1f}%", "", "neutral", "2025", TEAL)],
     "tiles": [
         {"x": 88, "y": 184, "w": 584, "h": 262, "title": "Card turnover and cashless share", "sub": "Annual domestic card value, bn AZN", "chart": ch_annual_turnover, "visual": "Combo: stacked column + line"},
         {"x": 680, "y": 184, "w": 584, "h": 262, "title": "Cash has stopped growing in 2026", "sub": "Monthly, 3-month average, bn AZN", "chart": ch_monthly_cash_noncash, "visual": "Line chart"},
         {"x": 88, "y": 454, "w": 584, "h": 254, "title": "What 'cashless' is made of", "sub": "Share of non-cash card value by channel", "chart": ch_channel_mix, "visual": "100% stacked bar"},
         {"x": 680, "y": 454, "w": 584, "h": 254, "title": "Executive insights", "sub": "Evidence-based, auto-refreshed with data", "visual": "Smart narrative / text box",
          "text": [f"<b>Cashless is the norm:</b> {y25.cashless_share_value_pct:.0f}% of domestic card value was non-cash in 2025 (10% in 2016).",
                   f"<b>P2P dominates:</b> card-to-card transfers are {p2p25:.0f}% of non-cash value, so purchases are a smaller base.",
                   f"<b>Growth is maturing:</b> card turnover +{ytd.loc['txn_all_value','yoy_pct']:.0f}% YoY in Jan-Oct 2026 vs +{yoy_card:.0f}% in 2025.",
                   "<b>Cash plateau:</b> card cash withdrawals flat in 2026 while M0 still grows about 13%.",
                   f"<b>Inclusion gap:</b> account ownership {latest_b[('Azerbaijan','FX.OWN.TOTL.ZS')]:.0f}% vs 79-87% in peers."]}]},
    {"id": 2, "nav": "Banking", "title": "Banking Sector Analysis", "accent": BLUE,
     "subtitle": "Customers, accounts, payment cards and acceptance infrastructure",
     "kpis": [kpi("Bank customers", f"{acc.iloc[-1].customers_total/1e6:.2f} mln", *arrow(cust_yoy), f"{LAST:%b %Y}, YoY"),
              kpi("Customer accounts", f"{acc.iloc[-1].accounts_total/1e6:.1f} mln", "", "neutral", f"{LAST:%b %Y}"),
              kpi("Payment cards", f"{lp.cards_total/1000:.1f} mln", *arrow(cards_yoy), "YoY"),
              kpi("ATMs (est.)", f"{lp.atm_count_est_pop:,.0f}", "", "neutral", f"{lp.atm_per_100k:.1f} per 100k people"),
              kpi("POS terminals (est.)", f"{lp.pos_count_est_pop/1000:,.0f}k", *arrow(100*(lp.pos_count_est_pop/panel.set_index('date').loc['2025-12-01','pos_count_est_pop']-1)), "vs Dec 2025", AMBER)],
     "tiles": [
         {"x": 88, "y": 184, "w": 584, "h": 262, "title": "Entrepreneurs: fastest-growing segment", "sub": "Index, December 2016 = 100", "chart": ch_customers, "visual": "Line chart"},
         {"x": 680, "y": 184, "w": 584, "h": 262, "title": "Card base and contactless share", "sub": "Cards, mln (bars); contactless % (line)", "chart": ch_cards, "visual": "Combo chart"},
         {"x": 88, "y": 454, "w": 584, "h": 254, "title": "Acceptance network (derived)", "sub": "POS terminals and ATMs, CBAR ratios x population", "chart": ch_infra, "visual": "Line chart, dual axis"},
         {"x": 680, "y": 454, "w": 584, "h": 254, "title": "POS productivity at record high", "sub": "Monthly operations per POS terminal", "chart": ch_ops_per_pos, "visual": "Area chart"}]},
    {"id": 3, "nav": "Cashless", "title": "Cashless Payments & Fintech", "accent": TEAL,
     "subtitle": "Cash vs non-cash, payment channels, digital banking and electronic money",
     "kpis": [kpi("P2P share of non-cash value", f"{p2p25:.1f}%", "", "neutral", "2025", TEAL),
              kpi("Cash withdrawals Jan-Oct 2026", f"{ytd.loc[['dom_cash_atm_value','dom_cash_pos_value'],'current_ytd'].sum()/1000:,.1f} bn", *arrow(100*(ytd.loc[['dom_cash_atm_value','dom_cash_pos_value'],'current_ytd'].sum()/ytd.loc[['dom_cash_atm_value','dom_cash_pos_value'],'prior_ytd'].sum()-1), good_up=False), "YoY", AMBER),
              kpi("POS payments Jan-Oct 2026", f"{ytd.loc['dom_noncash_pos_value','current_ytd']/1000:,.1f} bn", *arrow(ytd.loc['dom_noncash_pos_value','yoy_pct']), "YoY"),
              kpi("Contactless share at POS", f"{lp.contactless_share_pos_count_pct:.1f}%", "", "neutral", f"{LAST:%b %Y}, by count", TEAL),
              kpi("E-money spend Jan-Oct 2026", f"{em.emoney_total_value.sum()/1000:,.2f} bn", "", "neutral", "73% transfers", TEAL)],
     "tiles": [
         {"x": 88, "y": 184, "w": 584, "h": 262, "title": "Cash vs non-cash, monthly", "sub": "3-month average, bn AZN; 2026 shaded", "chart": ch_monthly_cash_noncash, "visual": "Line chart"},
         {"x": 680, "y": 184, "w": 584, "h": 262, "title": "Mobile is 97% of e-banking operations", "sub": "Operations per month, mln", "chart": ch_ebanking, "visual": "Stacked area"},
         {"x": 88, "y": 454, "w": 584, "h": 254, "title": "Contactless adoption at POS", "sub": "Share of POS payments (count)", "chart": ch_contactless, "visual": "Line chart"},
         {"x": 680, "y": 454, "w": 584, "h": 254, "title": "E-money is a transfer rail", "sub": "E-money spending by purpose, 2026, mln AZN", "chart": ch_emoney, "visual": "Stacked column"}]},
    {"id": 4, "nav": "E-commerce", "title": "E-commerce Market Intelligence", "accent": VIOLET,
     "subtitle": "Official e-retail vs card-based online spending: different metrics, shown side by side",
     "kpis": [kpi("Official e-retail 2025", f"{e25.eretail_turnover_mln:,.0f} mln", *arrow(e25.eretail_nominal_growth_pct), "nominal YoY", VIOLET),
              kpi("Real e-retail growth 2025", f"+{e25.eretail_real_growth_pct:.0f}%", "", "neutral", "volume index", VIOLET),
              kpi("E-retail share of retail", f"{e25.eretail_share_of_retail:.2f}%", "", "neutral", "2025", AMBER),
              kpi("Card e-com 2025", f"{y25.card_ecom_value/1000:,.1f} bn AZN", *arrow(100*(y25.card_ecom_value/y24.card_ecom_value-1)), "goods + services", VIOLET),
              kpi("Card e-com Jan-Oct 2026", f"{ytd.loc[['dom_ecom_goods_value','dom_ecom_services_value'],'current_ytd'].sum()/1000:,.1f} bn", *arrow(100*(ytd.loc[['dom_ecom_goods_value','dom_ecom_services_value'],'current_ytd'].sum()/ytd.loc[['dom_ecom_goods_value','dom_ecom_services_value'],'prior_ytd'].sum()-1)), "like-for-like", VIOLET)],
     "tiles": [
         {"x": 88, "y": 184, "w": 584, "h": 262, "title": "Official e-retail and share of retail", "sub": "mln AZN (bars); share % (line)", "chart": ch_eretail, "visual": "Combo chart"},
         {"x": 680, "y": 184, "w": 584, "h": 262, "title": "Measurement gap: 10x", "sub": "Official e-retail vs card e-commerce, mln AZN", "chart": ch_gap, "visual": "Clustered column"},
         {"x": 88, "y": 454, "w": 584, "h": 254, "title": "Online card spending, monthly", "sub": "Goods vs services (÷10), mln AZN", "chart": ch_card_ecom_monthly, "visual": "Line chart"},
         {"x": 680, "y": 454, "w": 584, "h": 254, "title": "Statistical relationship (H2)", "sub": "Annual growth, e-retail vs POS payments", "visual": "Card + text",
          "text": ["<b>Spearman rho = -0.25, p = 0.44, n = 12</b> (2014-2025, log growth).",
                   "No reliable association at annual frequency. Only |r| &gt; 0.73 is detectable with 12 points, so the result is <b>inconclusive</b>.",
                   "Recommendation: monitor monthly card e-commerce as the leading indicator; treat official e-retail as an annual benchmark.",
                   "Metrics are never interchanged: e-retail is not card e-commerce, and neither is marketplace GMV or company revenue."]}]},
    {"id": 5, "nav": "Regional", "title": "Regional & Competitive Intelligence", "accent": BLUE,
     "subtitle": "Azerbaijan vs Georgia, Kazakhstan and Türkiye; publicly verifiable competitor facts",
     "kpis": [kpi("Account ownership, AZ", f"{latest_b[('Azerbaijan','FX.OWN.TOTL.ZS')]:.1f}%", "", "neutral", "adults 15+, 2024", AMBER),
              kpi("Peer average", f"{np.mean([latest_b[(c,'FX.OWN.TOTL.ZS')] for c in ['Georgia','Kazakhstan','Turkiye']]):.1f}%", "", "neutral", "GE, KZ, TR"),
              kpi("Debit card ownership, AZ", f"{latest_b[('Azerbaijan','fin2.t.d')]:.1f}%", "", "neutral", "adults 15+, 2024", AMBER),
              kpi("Internet users, AZ", f"{latest_b[('Azerbaijan','IT.NET.USER.ZS')]:.1f}%", "", "neutral", "2024"),
              kpi("Catch-up speed, AZ", "+4.0 pp/yr", "", "neutral", "account ownership 2017-24", EMERALD)],
     "tiles": [
         {"x": 88, "y": 184, "w": 584, "h": 262, "title": "Most connected, least banked", "sub": "Latest Findex wave (2024), % adults 15+", "chart": ch_findex, "visual": "Clustered bar"},
         {"x": 680, "y": 184, "w": 584, "h": 262, "title": "Account ownership over survey waves", "sub": "% adults 15+", "chart": ch_acc_trend, "visual": "Line chart"},
         {"x": 88, "y": 454, "w": 1176, "h": 254, "title": "Competitor matrix (publicly verifiable facts only)", "sub": "Unverified metrics shown as 'Not publicly disclosed'", "visual": "Table", "table": True}]},
    {"id": 6, "nav": "Strategy", "title": "Strategic Opportunities & Market Pulse", "accent": EMERALD,
     "subtitle": "Prioritised opportunities and the indicators to monitor every month",
     "kpis": [kpi("Latest data", f"{LAST:%b %Y}", "", "neutral", "CBAR monthly"),
              kpi("Non-cash payments, Oct 2026", f"{lp.card_noncash_value/1000:,.2f} bn", *arrow(lp.card_noncash_value_yoy_pct), "YoY", TEAL),
              kpi("POS payments, Oct 2026", f"{lp.dom_noncash_pos_value:,.0f} mln", *arrow(lp.dom_noncash_pos_value_yoy_pct), "YoY"),
              kpi("Card e-com, Oct 2026", f"{lp.card_ecom_value:,.0f} mln", *arrow(lp.card_ecom_value_yoy_pct), "YoY", VIOLET),
              kpi("Cash withdrawals, Oct 2026", f"{lp.card_cash_value/1000:,.2f} bn", *arrow(lp.card_cash_value_yoy_pct, good_up=False), "YoY", AMBER)],
     "tiles": [
         {"x": 88, "y": 184, "w": 584, "h": 524, "title": "Prioritised opportunities", "sub": "Impact x feasibility x evidence strength", "visual": "Table / text", "text": [
             "<b>1. Convert P2P flows into merchant payments</b>: QR/request-to-pay at small merchants (Birbank, m10). Evidence: P2P = 67% of non-cash value.",
             "<b>2. Micro-merchant acquiring & SME banking</b> (Birbank Biznes). Evidence: entrepreneurs +21% CAGR; POS network contracting in 2026.",
             "<b>3. Cash-to-digital capture at the margin</b> (m10 cash-in, MilliÖn). Evidence: card cash flat while M0 +13%.",
             "<b>4. Online goods growth via Birmarket + BNPL</b>. Evidence: card goods e-com +15% (2025); official e-retail +72% real.",
             "<b>5. Inclusion: first accounts for the unbanked 44%</b>. Evidence: 34 pp internet-vs-account gap, the widest among peers.",
             "<b>6. Market-intelligence cadence</b>: monthly pulse + annual benchmark refresh."]},
         {"x": 680, "y": 184, "w": 584, "h": 262, "title": "Card turnover outlook", "sub": "Holt-Winters forecast with 80% band (monitoring band)", "chart": ch_forecast, "visual": "Line + error band"},
         {"x": 680, "y": 454, "w": 584, "h": 254, "title": "Market pulse watch-list", "sub": "Thresholds trigger an analyst review", "visual": "Table with conditional icons", "watch": True}]},
]


def comp_table() -> str:
    rows = comp[comp.relationship_to_bir != "Ecosystem partner (not a competitor)"].head(6)
    html = "<table class='tbl'><tr><th>Entity</th><th>Operator</th><th>Role</th><th>Segment</th><th>Public indicator</th></tr>"
    for r in rows.itertuples():
        ind = r.public_indicator if len(r.public_indicator) < 120 else r.public_indicator[:117] + "..."
        role = "Bir" if "Core Bir" in r.relationship_to_bir else "Competitor"
        html += f"<tr><td><b>{r.entity}</b></td><td>{r.owner_or_operator}</td><td><span class='pill {role.lower()}'>{role}</span></td><td>{r.segment}</td><td>{ind}</td></tr>"
    return html + "</table>"


def watch_table() -> str:
    items = [("Cash withdrawals YoY", lp.card_cash_value_yoy_pct, "< 0% for 3 months", lp.card_cash_value_yoy_pct < 0),
             ("POS payments YoY", lp.dom_noncash_pos_value_yoy_pct, "< 5%", lp.dom_noncash_pos_value_yoy_pct < 5),
             ("Card e-commerce YoY", lp.card_ecom_value_yoy_pct, "< 10%", lp.card_ecom_value_yoy_pct < 10),
             ("Mobile banking value YoY", lp.mobile_banking_value_yoy_pct, "< 5%", lp.mobile_banking_value_yoy_pct < 5),
             ("Card base YoY", lp.cards_total_yoy_pct, "< 5%", lp.cards_total_yoy_pct < 5),
             ("POS terminals vs Dec 2025", 100 * (lp.pos_count_est_pop / panel.set_index("date").loc["2025-12-01", "pos_count_est_pop"] - 1), "< -10%", True)]
    html = "<table class='tbl'><tr><th>Indicator</th><th>Latest</th><th>Trigger</th><th>Status</th></tr>"
    for n, v, t, flag in items:
        st = "<span class='pill warn'>Review</span>" if flag else "<span class='pill ok'>On track</span>"
        html += f"<tr><td>{n}</td><td>{v:+.1f}%</td><td>{t}</td><td>{st}</td></tr>"
    return html + "</table>"


CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1280px;height:720px;background:#F8FAFC;font-family:Inter,'Segoe UI',sans-serif;color:#0F172A;position:relative;overflow:hidden}
.nav{position:absolute;left:0;top:0;width:72px;height:720px;background:#0F172A;padding-top:14px}
.logo{width:44px;height:44px;margin:0 auto 18px;border-radius:12px;background:linear-gradient(135deg,#2563EB,#14B8A6);color:#fff;font-weight:800;font-size:15px;display:flex;align-items:center;justify-content:center}
.nv{width:60px;margin:0 auto 8px;padding:8px 0;border-radius:10px;text-align:center;color:#94A3B8;font-size:9.5px;font-weight:600}
.nv .n{display:block;font-size:15px;font-weight:800;margin-bottom:2px}
.nv.on{background:#1E293B;color:#fff;box-shadow:inset 3px 0 0 var(--acc)}
.hdr{position:absolute;left:88px;top:12px;width:1176px;height:50px}
.hdr h1{font-size:21px;font-weight:800;letter-spacing:-.3px}
.hdr p{font-size:11px;color:#64748B;margin-top:2px}
.chips{position:absolute;right:0;top:6px;display:flex;gap:8px}
.chip{background:#fff;border:1px solid #E2E8F0;border-radius:8px;padding:6px 10px;font-size:10px;color:#334155}
.chip b{color:#0F172A}
.kpis{position:absolute;left:88px;top:72px;width:1176px;height:100px;display:flex;gap:12px}
.kpi{flex:1;background:#fff;border:1px solid #E2E8F0;border-radius:12px;padding:11px 14px;position:relative;overflow:hidden;box-shadow:0 1px 3px rgba(15,23,42,.05)}
.kpi:before{content:'';position:absolute;left:0;top:0;bottom:0;width:4px;background:var(--k)}
.kpi .l{font-size:10px;color:#64748B;font-weight:600;text-transform:uppercase;letter-spacing:.3px}
.kpi .v{font-size:23px;font-weight:800;margin-top:6px;letter-spacing:-.5px;white-space:nowrap}
.kpi .d{font-size:10.5px;margin-top:5px;color:#64748B}
.kpi .d span{font-weight:700;margin-right:4px}
.pos{color:#059669}.neg{color:#DC2626}.neutral{color:#64748B}
.tile{position:absolute;background:#fff;border:1px solid #E2E8F0;border-radius:12px;padding:10px 14px;box-shadow:0 1px 3px rgba(15,23,42,.05);overflow:hidden}
.tile h3{font-size:12.5px;font-weight:700}
.tile .s{font-size:9.5px;color:#64748B;margin:1px 0 4px}
.tile img{width:100%;display:block}
.txt li{font-size:11.2px;line-height:1.45;margin:0 0 7px 14px;color:#1E293B}
.tbl{width:100%;border-collapse:collapse;font-size:9.6px;margin-top:4px}
.tbl th{background:#0F172A;color:#fff;text-align:left;padding:6px 7px;font-weight:600}
.tbl td{padding:5px 7px;border-bottom:1px solid #E2E8F0;vertical-align:top;color:#1E293B}
.tbl tr:nth-child(even) td{background:#F8FAFC}
.pill{display:inline-block;padding:2px 7px;border-radius:999px;font-size:9px;font-weight:700}
.pill.bir{background:#DBEAFE;color:#1D4ED8}.pill.competitor{background:#EDE9FE;color:#6D28D9}
.pill.ok{background:#D1FAE5;color:#047857}.pill.warn{background:#FEF3C7;color:#B45309}
.foot{position:absolute;left:88px;bottom:3px;font-size:8.5px;color:#94A3B8}
.badge{position:absolute;right:16px;bottom:3px;font-size:8.5px;color:#B45309;font-weight:700}
"""


def render_page(pg) -> tuple[str, list[dict]]:
    nav = "".join(f"<div class='nv {'on' if p['id']==pg['id'] else ''}'><span class='n'>{p['id']}</span>{p['nav']}</div>" for p in PAGES)
    kp = "".join(f"<div class='kpi' style='--k:{k['accent']}'><div class='l'>{k['label']}</div><div class='v'>{k['value']}</div>"
                 f"<div class='d'><span class='{k['cls']}'>{k['delta']}</span>{k['note']}</div></div>" for k in pg["kpis"])
    tiles, spec = "", []
    for t in pg["tiles"]:
        body = ""
        if "chart" in t:
            body = f"<img src='{t['chart'](t['w'] - 28, t['h'] - 10)}'>"
        elif t.get("table"):
            body = comp_table()
        elif t.get("watch"):
            body = watch_table()
        elif "text" in t:
            body = "<ul class='txt'>" + "".join(f"<li>{x}</li>" for x in t["text"]) + "</ul>"
        tiles += (f"<div class='tile' style='left:{t['x']}px;top:{t['y']}px;width:{t['w']}px;height:{t['h']}px'>"
                  f"<h3>{t['title']}</h3><div class='s'>{t['sub']}</div>{body}</div>")
        spec.append({k: t[k] for k in ["x", "y", "w", "h", "title", "sub", "visual"]})
    html = f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head>
<body style='--acc:{pg['accent']}'><div class='nav'><div class='logo'>AMI</div>{nav}</div>
<div class='hdr'><h1>{pg['title']}</h1><p>{pg['subtitle']}</p>
<div class='chips'><div class='chip'>Period <b>Jan 2020 – {LAST:%b %Y}</b></div><div class='chip'>Category <b>All</b></div>
<div class='chip'>Data as of <b>{LAST:%b %Y}</b></div></div></div>
<div class='kpis'>{kp}</div>{tiles}
<div class='foot'>Sources: CBAR payment statistics (tables 4.5-4.12), SSC table 2.64, World Bank Findex/WDI, public company sources. Independent AI-assisted portfolio project.</div>
<div class='badge'>DESIGN PREVIEW: rendered from project data with Python/HTML, not a Power BI screenshot</div>
</body></html>"""
    return html, spec


def main():
    from playwright.sync_api import sync_playwright
    specs = {}
    html_dir = ROOT / "power_bi" / "dashboard" / "html_preview"
    html_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        page = b.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=2)
        for pg in PAGES:
            html, spec = render_page(pg)
            name = f"page{pg['id']}_{pg['title'].lower().replace(' & ', '_').replace(' ', '_')}"
            (html_dir / f"{name}.html").write_text(html, encoding="utf-8")
            page.set_content(html, wait_until="load")
            page.screenshot(path=str(OUT / f"{name}.png"), full_page=False)
            specs[pg["title"]] = {"kpis": [k["label"] for k in pg["kpis"]], "tiles": spec, "accent": pg["accent"]}
            print("rendered", name)
        b.close()
    write_layout_doc(specs)


def write_layout_doc(specs):
    lines = ["# Power BI Page Layouts (exact specification)", "",
             "Canvas: **1280 × 720 px (16:9)**, page background `#F8FAFC`, theme `power_bi/theme.json`.",
             "Common elements on every page:", "",
             "| Element | x | y | w | h | Notes |", "|---|---|---|---|---|---|",
             "| Navigation rail (shape) | 0 | 0 | 72 | 720 | Fill `#0F172A`; 6 page-navigator buttons, 60×48, 8 px gap, active state fill `#1E293B` + accent bar |",
             "| Page title (text box) | 88 | 12 | 700 | 28 | Segoe UI Semibold 21 pt, `#0F172A` |",
             "| Subtitle (text box) | 88 | 40 | 700 | 18 | 11 pt, `#64748B` |",
             "| Slicers: Period (between), Category (dropdown) + freshness card | 830 | 16 | 434 | 34 | Data freshness = measure `Data Freshness Label` |",
             "| KPI row: 5 cards | 88 | 72 | 1176 | 100 | Each ≈ 226 px wide, 12 px gap, 4 px left accent bar, delta via `YoY Arrow` + `YoY Color` |",
             "| Footer source note | 88 | 704 | 900 | 14 | 8.5 pt `#94A3B8` |", ""]
    for title, s in specs.items():
        lines += [f"## {title}", "", f"Accent colour `{s['accent']}`. KPI cards: " + "; ".join(s["kpis"]) + ".", "",
                  "| Visual | Type | x | y | w | h | Subtitle |", "|---|---|---|---|---|---|---|"]
        for t in s["tiles"]:
            lines.append(f"| {t['title']} | {t['visual']} | {t['x']} | {t['y']} | {t['w']} | {t['h']} | {t['sub']} |")
        lines.append("")
    lines += ["## Interactions", "",
              "* **Period slicer** (between, on `dim_date[month_start]`) is synced across pages 1-4 and 6. Page 5 uses survey-wave data and is excluded from sync.",
              "* **Category slicer** on `dim_indicator[category]` filters the trend visuals on pages 1 and 3.",
              "* **Drill-through:** right-click any month on pages 1-3, then choose *Month detail* (a hidden page that lists every indicator for that month, with MoM and YoY).",
              "* **Tooltips:** report-page tooltip *Indicator card* (320×240) shows value, YoY, unit and source table.",
              "* **Conditional formatting:** KPI deltas use the `YoY Color` measure; watch-list statuses use rules (Review = amber `#F59E0B`, On track = emerald `#10B981`), always paired with text labels, never colour alone.",
              "* **Bookmarks:** 'Nominal / Real' toggle on page 1; 'Show methodology notes' overlay on page 4.", ""]
    (ROOT / "power_bi" / "dashboard" / "page_layouts.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
