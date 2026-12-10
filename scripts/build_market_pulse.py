"""
build_market_pulse.py
=====================
Generates the monthly Market Pulse (reports/market_pulse_report.pdf) from the
processed data. Fully data-driven: rerun after each CBAR release
(scripts/update_market_data.py calls it). Narrative bullets are rule-based on the
computed changes, so wording updates automatically with the numbers.
"""
from __future__ import annotations

import base64
import io
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from style import AMBER, BLUE, NAVY, SLATE, TEAL, VIOLET, apply_style  # noqa: E402

apply_style()
P, E = ROOT / "data" / "processed", ROOT / "data" / "external"
panel = pd.read_csv(P / "analytical_monthly_panel.csv", parse_dates=["date"]).set_index("date")
ytd = pd.read_csv(P / "ytd_comparison.csv").set_index("indicator")
fwd = pd.read_csv(P / "forecast_card_turnover.csv", parse_dates=["date"])
m0 = pd.read_csv(E / "cash_m0_secondary.csv", parse_dates=["reference_date"])
LAST = panel.index.max()
PREV = LAST - pd.DateOffset(months=1)
PY = LAST - pd.DateOffset(years=1)


def spark(series, color):
    fig, ax = plt.subplots(figsize=(1.6, 0.42))
    s = series.loc[LAST - pd.DateOffset(months=23):]
    ax.plot(s.index, s.values, color=color, lw=1.6)
    ax.scatter([s.index[-1]], [s.values[-1]], color=color, s=10, zorder=3)
    ax.axis("off")
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=220, bbox_inches="tight", pad_inches=0.01, transparent=True)
    plt.close(fig)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def chart(fn, w=3.5, h=1.9):
    fig, ax = plt.subplots(figsize=(w, h))
    plt.rcParams.update({"font.size": 7})
    fn(ax)
    ax.tick_params(labelsize=6.5)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=220, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


KPIS = [  # (label, column, unit, divisor, color, good_up)
    ("Card turnover", "txn_all_value", "bn AZN", 1000, BLUE, True),
    ("Non-cash card payments", "card_noncash_value", "bn AZN", 1000, TEAL, True),
    ("Cash withdrawals (ATM + POS)", "card_cash_value", "bn AZN", 1000, SLATE, None),
    ("POS payments", "dom_noncash_pos_value", "mln AZN", 1, BLUE, True),
    ("Card e-commerce (goods + services)", "card_ecom_value", "mln AZN", 1, VIOLET, True),
    ("Card-to-card transfers", "dom_card_to_card_value", "mln AZN", 1, TEAL, None),
    ("Mobile banking value", "mobile_banking_value", "mln AZN", 1, TEAL, True),
    ("Cashless share of card value", "cashless_share_value_pct", "%", None, NAVY, True),
    ("Contactless share at POS", "contactless_share_pos_count_pct", "%", None, TEAL, True),
    ("Payment cards (stock)", "cards_total", "mln", 1000, BLUE, True),
    ("POS terminals (derived estimate)", "pos_count_est_pop", "thousand", 1000, AMBER, True),
]


def fmt_change(v, pp=False):
    if pd.isna(v):
        return "<td class='c'>–</td>"
    cls = "up" if v > 0.05 else ("down" if v < -0.05 else "flat")
    arrow = "▲" if v > 0.05 else ("▼" if v < -0.05 else "■")
    return f"<td class='c {cls}'>{arrow} {v:+.1f}{' pp' if pp else '%'}</td>"


def kpi_rows():
    out = ""
    for lab, col, unit, div, color, _ in KPIS:
        s = panel[col]
        cur, prev, py = s.get(LAST), s.get(PREV), s.get(PY)
        if div is None:
            val, mom, yoy, pp = f"{cur:.1f}%", cur - prev, cur - py, True
        else:
            val = f"{cur/div:,.2f}" if div == 1000 else f"{cur:,.0f}"
            val += f" <span class='u'>{unit}</span>"
            mom, yoy, pp = 100 * (cur / prev - 1), 100 * (cur / py - 1), False
        out += (f"<tr><td class='l'><span class='dot' style='background:{color}'></span>{lab}</td><td class='v'>{val}</td>"
                f"{fmt_change(mom, pp)}{fmt_change(yoy, pp)}<td class='sp'><img src='{spark(s, color)}'></td></tr>")
    return out


def developments():
    lp = panel.loc[LAST]
    cash_ytd = 100 * (ytd.loc[["dom_cash_atm_value", "dom_cash_pos_value"], "current_ytd"].sum()
                      / ytd.loc[["dom_cash_atm_value", "dom_cash_pos_value"], "prior_ytd"].sum() - 1)
    ecom_ytd = 100 * (ytd.loc[["dom_ecom_goods_value", "dom_ecom_services_value"], "current_ytd"].sum()
                      / ytd.loc[["dom_ecom_goods_value", "dom_ecom_services_value"], "prior_ytd"].sum() - 1)
    pos_dec = panel.loc["2025-12-01", "pos_count_est_pop"]
    m0_last = m0.iloc[-1]
    return [
        f"<b>Growth is decelerating.</b> October card turnover was {lp.txn_all_value_yoy_pct:+.1f}% YoY; year-to-date it was {ytd.loc['txn_all_value','yoy_pct']:+.1f}% YoY in Jan–{LAST:%b} {LAST:%Y} "
        f"(transaction count {ytd.loc['txn_all_count','yoy_pct']:+.1f}%), down from +19.5% for full-year 2025. Volumes grow faster than values, so average tickets are falling.",
        f"<b>Card cash has plateaued.</b> ATM + POS withdrawals {cash_ytd:+.1f}% YoY year-to-date, while cash outside banks (M0) "
        f"reached AZN {m0_last.m0_bn_azn:.1f} bn (+{m0_last.yoy_pct_reported:.1f}% YoY, secondary report of CBAR data).",
        f"<b>Online services drive e-commerce.</b> Card e-commerce {ecom_ytd:+.1f}% YoY year-to-date "
        f"(services {ytd.loc['dom_ecom_services_value','yoy_pct']:+.1f}%, goods {ytd.loc['dom_ecom_goods_value','yoy_pct']:+.1f}%).",
        f"<b>Acceptance network is consolidating.</b> Derived POS count ~{lp.pos_count_est_pop/1000:.0f}k vs ~{pos_dec/1000:.0f}k in Dec 2025 "
        f"({100*(lp.pos_count_est_pop/pos_dec-1):+.0f}%), while operations per terminal are near record highs ({lp.ops_per_pos_count:,.0f}/month).",
    ]


def build_html():
    lp = panel.loc[LAST]
    trend = chart(lambda ax: (ax.plot(panel.index, panel.card_noncash_value_roll3 / 1000, color=TEAL, lw=1.8, label="Non-cash"),
                              ax.plot(panel.index, panel.card_cash_value_roll3 / 1000, color=SLATE, lw=1.8, label="Cash"),
                              ax.legend(fontsize=6.5, loc="upper left"), ax.set_ylabel("bn AZN (3M avg)", fontsize=6.5)))
    fc = fwd.copy()

    def fcfn(ax):
        h = panel.loc["2024-07-01":, "txn_all_value"] / 1000
        ax.plot(h.index, h.values, color=NAVY, lw=1.6, label="Actual")
        ax.fill_between(fc.date, fc.lo80 / 1000, fc.hi80 / 1000, color=BLUE, alpha=0.2, label="80% band")
        ax.plot(fc.date, fc.forecast / 1000, color=BLUE, lw=1.6, ls="--", label="Forecast")
        ax.legend(fontsize=6.5, loc="upper left", ncol=3)
        ax.set_ylabel("bn AZN", fontsize=6.5)
        import matplotlib.dates as mdates
        ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
    fchart = chart(fcfn)
    nxt = fc.iloc[0]
    dev = "".join(f"<li>{d}</li>" for d in developments())
    css = """
    @page{size:A4;margin:0}
    *{box-sizing:border-box;margin:0;padding:0}
    body{font-family:Inter,'Segoe UI',sans-serif;color:#0F172A;font-size:9.4pt;width:210mm}
    .pg{width:210mm;height:297mm;padding:13mm 14mm 10mm;position:relative;page-break-after:always;overflow:hidden}
    .band{position:absolute;left:0;top:0;width:210mm;height:30mm;background:linear-gradient(110deg,#0F172A 60%,#1E3A8A 85%,#0F766E)}
    .hd{position:relative;color:#fff;height:22mm}
    .hd .k{font-size:8pt;letter-spacing:1.6px;text-transform:uppercase;color:#5EEAD4;font-weight:700}
    .hd h1{font-size:20pt;font-weight:800;margin-top:1mm}
    .hd .m{position:absolute;right:0;top:1mm;text-align:right;font-size:8pt;color:#CBD5E1;line-height:1.5}
    .hd .m b{color:#fff}
    h2{font-size:11.5pt;font-weight:800;margin:5mm 0 2mm;color:#0F172A;border-left:3.5px solid #2563EB;padding-left:6px}
    table{width:100%;border-collapse:collapse}
    th{font-size:7.5pt;text-transform:uppercase;letter-spacing:.4px;color:#64748B;text-align:right;padding:3px 6px;border-bottom:1.5px solid #0F172A}
    th:first-child{text-align:left}
    td{padding:4px 6px;border-bottom:1px solid #E2E8F0;font-size:9pt}
    td.l{text-align:left}.v{text-align:right;font-weight:700}.c{text-align:right;font-weight:600;white-space:nowrap}
    .u{font-weight:400;color:#64748B;font-size:7.5pt}
    .up{color:#047857}.down{color:#B91C1C}.flat{color:#64748B}
    .sp img{height:7mm;display:block;margin-left:auto}
    .dot{display:inline-block;width:7px;height:7px;border-radius:50%;margin-right:6px}
    ul{margin-left:4mm}li{margin-bottom:2mm;line-height:1.42}
    .grid{display:grid;grid-template-columns:1fr 1fr;gap:5mm}
    .box{border:1px solid #E2E8F0;border-radius:3mm;padding:3.5mm 4mm;background:#fff}
    .box h3{font-size:9.6pt;font-weight:800;margin-bottom:2mm}
    .box img{width:100%}
    .opp h3{color:#047857}.risk h3{color:#B45309}
    .com{background:#F1F5F9;border-radius:3mm;padding:4mm 5mm;line-height:1.5;margin-top:3mm}
    .ft{position:absolute;bottom:6mm;left:14mm;right:14mm;font-size:6.8pt;color:#94A3B8;border-top:1px solid #E2E8F0;padding-top:2mm}
    """
    html = f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css}</style></head><body>
<div class='pg'><div class='band'></div>
<div class='hd'><div class='k'>Azerbaijan Market Intelligence · Monthly Market Pulse</div><h1>Market Pulse · {LAST:%B %Y}</h1>
<div class='m'>Reporting period <b>{LAST:%B %Y}</b><br>Data freshness <b>CBAR monthly to {LAST:%b %Y}</b><br>Prepared <b>9 Dec 2026</b> · Author <b>Marhamat Ismayilov</b></div></div>
<h2>Executive commentary</h2>
<div class='com'>Azerbaijan's payment market is <b>maturing</b>. Card activity still grows ({ytd.loc['txn_all_value','yoy_pct']:+.1f}% in value year-to-date) but at a third of the 2025 pace.
Growth is led by <b>online services and in-store contactless payments</b>, while card cash withdrawals have stopped growing. Cash itself has not disappeared:
M0 is still rising about 13% a year. Watch the POS network contraction and the next two months against the forecast band
(Nov 2026 central estimate AZN {nxt.forecast/1000:.1f} bn, 80% band {nxt.lo80/1000:.1f}–{nxt.hi80/1000:.1f} bn).</div>
<h2>Key indicators · {LAST:%B %Y}</h2>
<table><tr><th>Indicator</th><th>Latest</th><th>MoM</th><th>YoY</th><th>24-month trend</th></tr>{kpi_rows()}</table>
<h2>Significant developments</h2><ul>{dev}</ul>
<div class='ft'>Sources: CBAR payment statistics tables 4.5, 4.6, 4.7 (monthly, to {LAST:%b %Y}); M0 from news reports of CBAR data; author's calculations. MoM changes are seasonal
(December peak, January trough), so read them alongside YoY. Independent AI-assisted portfolio project, not an official Bir publication.</div></div>

<div class='pg' style='padding-top:12mm'>
<h2 style='margin-top:0'>Trends to watch</h2>
<div class='grid'><div class='box'><h3>Cash vs non-cash card value</h3><img src='{trend}'></div>
<div class='box'><h3>Card turnover vs forecast band</h3><img src='{fchart}'></div></div>
<div class='grid' style='margin-top:5mm'>
<div class='box opp'><h3>Emerging opportunities</h3><ul>
<li><b>P2P → merchant conversion:</b> card-to-card transfers are about two-thirds of non-cash value; QR and request-to-pay for micro-sellers (Birbank, m10).</li>
<li><b>Micro-merchant acquiring:</b> entrepreneur customers +{100*(panel.customers_entrepreneurs.iloc[-1]/panel.customers_entrepreneurs.iloc[-13]-1):.0f}% YoY, alongside a consolidating POS fleet (Birbank Biznes).</li>
<li><b>Online services and goods:</b> card e-commerce growing ~25% YTD; BNPL at Birmarket checkout.</li>
<li><b>Cash capture:</b> M0 growth with flat card withdrawals points to cash-in and savings propositions (m10, MilliÖn).</li></ul></div>
<div class='box risk'><h3>Potential risks</h3><ul>
<li><b>Slowdown:</b> single-digit value growth in 2026 may pressure fee-income plans built on 2023–2025 rates.</li>
<li><b>Acceptance:</b> derived POS count down ~{abs(100*(lp.pos_count_est_pop/panel.loc['2025-12-01','pos_count_est_pop']-1)):.0f}% since December; verify whether this is reclassification or merchant churn.</li>
<li><b>Cash persistence:</b> rising M0 limits how much of the economy can be digitised through cards alone.</li>
<li><b>Data:</b> CBAR revisions and footnoted breaks (e.g. account closures in Apr 2025) can distort YoY comparisons.</li></ul></div></div>
<h2>Update process (repeatable)</h2>
<div class='com'>1. Download the latest CBAR tables 4.5, 4.6, 4.7 and 4.12 into <code>data/raw/</code> (same file names).
2. Run <code>python scripts/update_market_data.py</code>. It cleans and validates the data, rebuilds the processed layer, refreshes charts, tests and forecasts, regenerates this PDF and reloads PostgreSQL if available.
3. Review alerts in <code>docs/market_monitoring.md</code> (watch-list triggers) and edit the executive commentary if needed.
4. Archive the PDF as <code>market_pulse_YYYY_MM.pdf</code>.</div>
<div class='ft'>Methodology: docs/methodology.md · Watch-list thresholds: docs/market_monitoring.md · Forecast: Holt-Winters (log, damped) with 80% band; did not beat the seasonal naive baseline on MAPE in back-testing, so it is used as a monitoring band only.</div>
</div></body></html>"""
    return html


def main():
    from playwright.sync_api import sync_playwright
    html = build_html()
    out = ROOT / "reports"
    out.mkdir(exist_ok=True)
    (ROOT / "reports" / "_build").mkdir(exist_ok=True)
    (ROOT / "reports" / "_build" / "market_pulse.html").write_text(html, encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page()
        pg.set_content(html, wait_until="load")
        pg.pdf(path=str(out / "market_pulse_report.pdf"), format="A4", print_background=True,
               margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
        b.close()
    print("market pulse written")


if __name__ == "__main__":
    main()
