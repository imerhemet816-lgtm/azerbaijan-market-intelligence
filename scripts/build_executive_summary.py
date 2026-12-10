"""Two-page executive summary PDF (HTML -> PDF via headless Chrome)."""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def b64(rel):
    return "data:image/png;base64," + base64.b64encode((ROOT / rel).read_bytes()).decode()


CSS = """@page{size:A4;margin:0}*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Inter,sans-serif;color:#0F172A;font-size:9.6pt;width:210mm}
.pg{width:210mm;height:297mm;padding:0 14mm 10mm;position:relative;page-break-after:always;overflow:hidden}
.top{margin:0 -14mm 4mm}.top img{width:100%}
h2{font-size:12pt;font-weight:800;margin:4mm 0 2mm;border-left:3.5px solid #14B8A6;padding-left:6px}
.k{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm;margin-bottom:2mm}
.kc{border:1px solid #E2E8F0;border-top:3px solid var(--c);border-radius:2.5mm;padding:3mm}
.kc b{font-size:15pt;display:block}.kc span{font-size:7.6pt;color:#64748B}
li{margin:0 0 2mm 4mm;line-height:1.42}
.two{display:grid;grid-template-columns:1fr 1fr;gap:4mm}.two img{width:100%;border:1px solid #E2E8F0;border-radius:2mm}
table{width:100%;border-collapse:collapse;font-size:8.6pt}th{background:#0F172A;color:#fff;text-align:left;padding:4px 6px}
td{padding:4px 6px;border-bottom:1px solid #E2E8F0;vertical-align:top}
.ft{position:absolute;bottom:6mm;left:14mm;right:14mm;font-size:6.8pt;color:#94A3B8;border-top:1px solid #E2E8F0;padding-top:2mm}
"""


def html():
    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>
<div class='pg'><div class='top'><img src='{b64("assets/project_banner.png")}'></div>
<h2>Executive summary</h2>
<div class='k'><div class='kc' style='--c:#2563EB'><b>AZN 150.8 bn</b><span>card turnover 2025, +19.5% (6.3x 2019)</span></div>
<div class='kc' style='--c:#14B8A6'><b>67.6%</b><span>cashless share of domestic card value (10% in 2016)</span></div>
<div class='kc' style='--c:#8B5CF6'><b>66.6%</b><span>of non-cash value is card-to-card P2P (2025)</span></div>
<div class='kc' style='--c:#F59E0B'><b>+7.0%</b><span>card turnover Jan–Oct 2026 YoY: growth is maturing</span></div></div>
<ul>
<li><b>Cashless is now the norm, but it is mostly transfers.</b> P2P rose from 45% to 67% of non-cash card value between 2022 and 2025; in-store POS is only 13%.</li>
<li><b>Card cash has plateaued; cash has not.</b> ATM and POS withdrawals were flat in Jan–Oct 2026 (–0.2%, p = 0.008) while M0 grew about 12.5% to AZN 19.2 bn.</li>
<li><b>E-commerce is bigger than official data show.</b> Official e-retail was AZN 285 mln (+72% real, 0.42% of retail); card payments for goods online were about 10 times that.</li>
<li><b>Micro-business is the growth segment.</b> Entrepreneur customers +21% CAGR (2019–2025); the derived POS fleet shrank about 26% in 2026 while productivity hit records.</li>
<li><b>Widest inclusion gap among peers.</b> 56% account ownership vs 79–87% in GE/KZ/TR despite 90% internet use; catching up at about 4 pp a year.</li></ul>
<div class='two'><img src='{b64("visuals/fintech/05_noncash_channel_mix.png")}'><img src='{b64("visuals/fintech/06_cash_vs_noncash_monthly.png")}'></div>
<div class='ft'>Independent, AI-assisted portfolio project by Marhamat Ismayilov using public data (CBAR, SSC, World Bank). Not an official Bir publication. Data to Oct 2026.</div></div>
<div class='pg' style='padding-top:12mm'>
<h2 style='margin-top:0'>Priority opportunities for the Bir ecosystem (hypotheses for validation)</h2>
<table><tr><th>#</th><th>Initiative</th><th>Evidence</th><th>KPIs to track</th></tr>
<tr><td><b>R1</b></td><td>Convert P2P flows into merchant payments: QR / request-to-pay for micro-sellers (Birbank, m10)</td><td>P2P = 67% of non-cash value; e-money 73% transfers</td><td>P2P share, active QR merchants</td></tr>
<tr><td><b>R2</b></td><td>Micro-merchant starter kit: acceptance + settlement account + revenue-based credit (Birbank Biznes, MilliÖn)</td><td>Entrepreneurs +21% CAGR; POS fleet –26%</td><td>Entrepreneur customers, ops per POS</td></tr>
<tr><td><b>R3</b></td><td>Checkout credit / BNPL and cross-app loyalty (Birmarket, Birbank)</td><td>E-retail +72% real yet 0.42% share</td><td>Card goods e-com, BNPL attach</td></tr>
<tr><td><b>R4</b></td><td>Cash-in, digital salaries and savings vs cash (m10, MilliÖn)</td><td>Card cash flat; M0 +12.5%</td><td>Card cash vs M0 YoY</td></tr>
<tr><td><b>R5</b></td><td>Phone-only first accounts with an upgrade path (m10 → Birbank)</td><td>56% account ownership</td><td>Findex ownership, new-to-bank share</td></tr>
<tr><td><b>R6</b></td><td>Monthly Market Pulse and KPI watch-list</td><td>2026 turning points visible only monthly</td><td>Release-to-brief time</td></tr></table>
<h2>Statistical evidence</h2>
<table><tr><th>Hypothesis</th><th>Result</th><th>Decision</th></tr>
<tr><td>H1 Cashless share increased (82 months)</td><td>Mann-Kendall tau = 0.94; Sen slope 8.7 pp/yr; p &lt; 0.001</td><td>Supported</td></tr>
<tr><td>H2 E-retail growth ~ POS payment growth (12 years)</td><td>Spearman rho = –0.25; p = 0.44; only |r| &gt; 0.73 detectable</td><td>Inconclusive</td></tr>
<tr><td>H3 Terminal growth ~ POS payment growth (70 months)</td><td>beta = –0.82 (HAC p = 0.007): expansion lagged the adoption surge</td><td>Negative association</td></tr>
<tr><td>H4 Card cash growth slowed in 2026</td><td>8.1% → 0.5% mean YoY; Mann-Whitney p = 0.008; d = 0.87</td><td>Supported</td></tr></table>
<h2>Benchmark and outlook</h2>
<div class='two'><img src='{b64("visuals/benchmarking/17_findex_benchmark.png")}'><img src='{b64("visuals/statistical_analysis/16_card_turnover_forecast.png")}'></div>
<h2>Method and limits</h2>
<ul><li>Five official datasets audited and reconciled (identity gaps ≤ 0.004%); PostgreSQL star schema with 23 executed queries; SQL and Python results reconcile.</li>
<li>Card data exclude non-card transfers; non-cash includes P2P; terminal counts are derived estimates; no company-level metrics are estimated.</li></ul>
<div class='ft'>Full report: reports/market_intelligence_report.pdf · Repository: azerbaijan-market-intelligence · Methodology: docs/methodology.md</div></div></body></html>"""


def main():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page()
        pg.set_content(html(), wait_until="load")
        pg.pdf(path=str(ROOT / "reports" / "executive_summary.pdf"), format="A4", print_background=True)
        b.close()
    print("executive summary written")


if __name__ == "__main__":
    main()
