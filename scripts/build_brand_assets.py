"""Renders the project banner (README) and report cover art with headless Chrome."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "data" / "processed"
a = pd.read_csv(P / "annual_summary.csv").set_index("year")
e = pd.read_csv(P / "ecommerce_annual.csv").set_index("year")

BARS = "".join(
    f"<div class='b' style='height:{h}%;background:{c}'></div>"
    for h, c in zip([14, 18, 24, 38, 60, 82, 100], ["#1E3A8A", "#1D4ED8", "#2563EB", "#0EA5E9", "#14B8A6", "#10B981", "#5EEAD4"]))

KPIS = [(f"{a.loc[2025,'txn_all_value']/1000:,.0f} bn AZN", "card turnover 2025"),
        (f"{a.loc[2025,'cashless_share_value_pct']:.0f}%", "cashless share of card value"),
        (f"{100*a.loc[2025,'dom_card_to_card_value']/a.loc[2025,'card_noncash_value']:.0f}%", "of non-cash is P2P"),
        (f"+{e.loc[2025,'eretail_real_growth_pct']:.0f}%", "real e-retail growth 2025")]


def page(w, h, title_size, cover=False):
    k = "".join(f"<div class='k'><div class='kv'>{v}</div><div class='kl'>{l}</div></div>" for v, l in KPIS)
    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{w}px;height:{h}px;font-family:Inter,sans-serif;overflow:hidden;
background:radial-gradient(circle at 85% 20%,#134E4A 0,transparent 38%),radial-gradient(circle at 70% 90%,#1E3A8A 0,transparent 45%),#0F172A;color:#fff;position:relative}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(#ffffff08 1px,transparent 1px),linear-gradient(90deg,#ffffff08 1px,transparent 1px);background-size:40px 40px}}
.wrap{{position:absolute;left:{int(w*0.055)}px;top:{int(h*(0.16 if cover else 0.17))}px;width:{int(w*0.64)}px}}
.tag{{font-size:{int(title_size*0.28)}px;letter-spacing:3px;text-transform:uppercase;color:#5EEAD4;font-weight:700}}
h1{{font-size:{title_size}px;line-height:1.05;font-weight:800;letter-spacing:-1.5px;margin-top:{int(title_size*0.3)}px}}
h1 span{{background:linear-gradient(90deg,#38BDF8,#14B8A6,#A78BFA);-webkit-background-clip:text;color:transparent}}
.sub{{font-size:{int(title_size*0.36)}px;color:#CBD5E1;margin-top:{int(title_size*0.35)}px;line-height:1.4}}
.chart{{position:absolute;right:{int(w*0.06)}px;bottom:{int(h*(0.30 if cover else 0.2))}px;width:{int(w*0.28)}px;height:{int(h*0.42)}px;display:flex;align-items:flex-end;gap:{int(w*0.008)}px}}
.b{{flex:1;border-radius:8px 8px 2px 2px;opacity:.95}}
.line{{position:absolute;right:{int(w*0.06)}px;bottom:{int(h*(0.30 if cover else 0.2))}px;width:{int(w*0.28)}px;height:{int(h*0.42)}px}}
.kpis{{position:absolute;left:{int(w*0.055)}px;bottom:{int(h*(0.09 if cover else 0.1))}px;display:flex;gap:{int(w*0.02)}px}}
.k{{border-left:3px solid #14B8A6;padding-left:12px}}
.kv{{font-size:{int(title_size*0.5)}px;font-weight:800}}
.kl{{font-size:{int(title_size*0.24)}px;color:#94A3B8;margin-top:2px}}
.au{{position:absolute;right:{int(w*0.06)}px;bottom:{int(h*0.09 if cover else h*0.1)}px;text-align:right;font-size:{int(title_size*0.24)}px;color:#94A3B8;line-height:1.5}}
.au b{{color:#fff;font-size:{int(title_size*0.3)}px}}
</style></head><body><div class='grid'></div>
<div class='wrap'><div class='tag'>Market Intelligence · Portfolio Case Study</div>
<h1>Azerbaijan Banking, <span>Fintech</span> &amp; E&#8209;commerce</h1>
<div class='sub'>Cashless payment trends, digital commerce and strategic growth opportunities</div></div>
<div class='chart'>{BARS}</div>
<div class='kpis'>{k}</div>
<div class='au'><b>Marhamat Ismayilov</b><br>Independent, AI-assisted project · Data to Oct 2026</div>
</body></html>"""


def main():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        for name, w, h, ts, cover in [("assets/project_banner.png", 1600, 520, 54, False),
                                      ("assets/report_cover.png", 1600, 1000, 62, True)]:
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
            pg.set_content(page(w, h, ts, cover), wait_until="load")
            pg.screenshot(path=str(ROOT / name))
        b.close()
    print("brand assets written")


if __name__ == "__main__":
    main()
