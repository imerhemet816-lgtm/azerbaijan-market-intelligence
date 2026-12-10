// build_report.js - Market Intelligence Report (Word). Run from repo root: node scripts/build_report.js
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, ShadingType,
  AlignmentType, HeadingLevel, PageBreak, Footer, Header, PageNumber, TableOfContents, LevelFormat,
  BorderStyle, TabStopType, VerticalAlign,
} = require("docx");

const ROOT = path.resolve(__dirname, "..");
const NAVY = "0F172A", BLUE = "2563EB", TEAL = "14B8A6", VIOLET = "8B5CF6", SLATE = "64748B", AMBER = "F59E0B";
const FONT = "Inter";
const W = 9638; // A4 text width in DXA with 0.79in margins (11906 - 2*1134)

const img = (rel, widthPx, ratio) => {
  const p = path.join(ROOT, rel);
  return new ImageRun({ type: "png", data: fs.readFileSync(p), transformation: { width: widthPx, height: Math.round(widthPx * ratio) } });
};
const ratioOf = (rel) => { // read PNG IHDR for aspect ratio
  const b = fs.readFileSync(path.join(ROOT, rel));
  return b.readUInt32BE(20) / b.readUInt32BE(16);
};
const figure = (rel, caption, width = 560) => [
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 }, keepNext: true, children: [img(rel, width, ratioOf(rel))] }),
  new Paragraph({ style: "Caption", children: [new TextRun(caption)] }),
];
const P = (text, opts = {}) => new Paragraph({ spacing: { after: 120, line: 288 }, ...opts, children: runs(text) });
// lightweight **bold** markup
function runs(text) {
  return text.split(/(\*\*[^*]+\*\*)/).filter(Boolean).map(t =>
    t.startsWith("**") ? new TextRun({ text: t.slice(2, -2), bold: true }) : new TextRun(t));
}
const B = (text) => new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 70, line: 276 }, children: runs(text) });
const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const brk = () => new Paragraph({ children: [new PageBreak()] });

const border = { style: BorderStyle.SINGLE, size: 4, color: "E2E8F0" };
const borders = { top: border, bottom: border, left: border, right: border };
function table(headers, rows, widths, opts = {}) {
  const total = widths.reduce((a, b) => a + b, 0);
  const mk = (txt, i, head, shade) => new TableCell({
    borders, width: { size: widths[i], type: WidthType.DXA }, verticalAlign: VerticalAlign.CENTER,
    shading: { fill: head ? NAVY : (shade ? "F8FAFC" : "FFFFFF"), type: ShadingType.CLEAR, color: "auto" },
    margins: { top: 60, bottom: 60, left: 90, right: 90 },
    children: [new Paragraph({ alignment: (i > 0 && opts.numeric && !head) ? AlignmentType.RIGHT : AlignmentType.LEFT,
      children: [new TextRun({ text: String(txt).replace(/\*\*/g, ""), bold: head || String(txt).startsWith("**"), color: head ? "FFFFFF" : "1E293B", size: 17, font: FONT })] })],
  });
  return new Table({
    width: { size: total, type: WidthType.DXA }, columnWidths: widths,
    rows: [new TableRow({ tableHeader: true, children: headers.map((h, i) => mk(h, i, true)) }),
      ...rows.map((r, ri) => new TableRow({ children: r.map((c, i) => mk(c, i, false, ri % 2 === 1)) }))],
  });
}
const space = (n = 120) => new Paragraph({ spacing: { after: n }, children: [] });

// KPI strip (4 coloured cells)
function kpiStrip(items) {
  const w = Math.floor(W / items.length);
  return new Table({
    width: { size: w * items.length, type: WidthType.DXA }, columnWidths: items.map(() => w),
    rows: [new TableRow({ children: items.map(([v, l, c]) => new TableCell({
      width: { size: w, type: WidthType.DXA },
      borders: { top: { style: BorderStyle.SINGLE, size: 24, color: c }, bottom: border, left: border, right: border },
      shading: { fill: "F8FAFC", type: ShadingType.CLEAR, color: "auto" }, margins: { top: 120, bottom: 120, left: 140, right: 100 },
      children: [new Paragraph({ children: [new TextRun({ text: v, bold: true, size: 34, color: NAVY, font: FONT })] }),
        new Paragraph({ children: [new TextRun({ text: l, size: 16, color: SLATE, font: FONT })] })],
    })) })],
  });
}

function tocEntries() {
  const f = path.join(ROOT, "reports", "_build", "toc.json");
  const pages = fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, "utf8")) : {};
  const items = ["1. Executive Summary", "2. Business Context and Research Objectives", "3. Data Sources and Methodology",
    "4. Data Quality and Limitations", "5. Azerbaijan Banking Market Analysis", "6. Cashless Payments and Fintech Analysis",
    "7. E-commerce Market Analysis", "8. Statistical Analysis and Findings", "9. International Benchmarking",
    "10. Competitive Intelligence", "11. Strategic Business Recommendations", "12. Market Monitoring Framework",
    "13. Conclusion", "14. References", "15. Appendices"];
  return items.map(t => new Paragraph({ spacing: { after: 110 },
    tabStops: [{ type: TabStopType.RIGHT, position: W, leader: "dot" }],
    children: [new TextRun({ text: t, size: 22, color: NAVY }), new TextRun({ text: "\t" + (pages[t] || ""), size: 22, color: SLATE })] }));
}

// ------------------------------------------------------------------ content
const cover = [
  new Paragraph({ spacing: { after: 300 }, children: [img("assets/report_cover.png", 640, ratioOf("assets/report_cover.png"))] }),
  new Paragraph({ spacing: { after: 80 }, children: [new TextRun({ text: "MARKET INTELLIGENCE REPORT", bold: true, color: TEAL, size: 20, font: FONT, characterSpacing: 40 })] }),
  new Paragraph({ spacing: { after: 120 }, children: [new TextRun({ text: "Azerbaijan Banking, Fintech & E-commerce Market Intelligence", bold: true, size: 44, color: NAVY, font: FONT })] }),
  new Paragraph({ spacing: { after: 360 }, children: [new TextRun({ text: "Cashless Payment Trends, Digital Commerce and Strategic Growth Opportunities", size: 26, color: SLATE, font: FONT })] }),
  table(["Item", "Detail"], [
    ["Author", "Marhamat Ismayilov"],
    ["Prepared for", "Portfolio review, Data Analyst (Ecosystem Analytics), Bir ecosystem"],
    ["Data coverage", "CBAR monthly payment statistics to October 2026; SSC e-retail to 2025; World Bank Findex 2024 wave"],
    ["Date", "9 December 2026"],
    ["Status", "Independent, AI-assisted portfolio project based on public data. Not an official Bir publication; no internal data used."],
  ], [2400, 7238]),
  brk(),
];

const toc = [
  new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun("Contents")] }),
  ...tocEntries(),
  brk(),
];

const execSummary = [
  H1("1. Executive Summary"),
  kpiStrip([["150.8 bn", "card turnover 2025 (AZN), +19.5%", BLUE], ["67.6%", "cashless share of card value 2025", TEAL],
            ["66.6%", "of non-cash value is P2P transfers", VIOLET], ["+7.0%", "card turnover Jan–Oct 2026 YoY", AMBER]]),
  space(160),
  P("Azerbaijan has moved from a cash-first to a **card- and app-first payment market** in five years. Card turnover grew more than six-fold, from AZN 23.8 bn (2019) to AZN 150.8 bn (2025). Non-cash payments rose from 10% of domestic card value in 2016 to 68% in 2025. The market is now **maturing**: growth slowed to +7% year-on-year in January–October 2026, and October itself was flat (–0.2%)."),
  H2("Five findings that matter for strategy"),
  B("**The 'cashless' boom is mostly transfers.** Card-to-card P2P transfers made up 66.6% of non-cash card value in 2025, up from 44.6% in 2022. In-store POS fell to 12.8%. Merchant payments are a far smaller base than headline cashless figures suggest."),
  B("**Card cash use has plateaued; cash has not.** ATM and POS withdrawals were flat in Jan–Oct 2026 (–0.2%; H4 test p = 0.008). Cash outside banks (M0) still grew about 12.5% to AZN 19.2 bn (secondary reports of CBAR data)."),
  B("**E-commerce is larger than official statistics show.** Official e-retail was AZN 285 mln in 2025 (+72% real, 0.42% of retail). Card payments for goods online were about 10 times higher (AZN 2.84 bn), and online services AZN 17.6 bn."),
  B("**Micro-business is the fastest-growing banking segment.** Individual-entrepreneur customers grew 21% a year (2019–2025). Meanwhile the derived POS network contracted by about 26% in 2026 while terminal productivity hit record highs."),
  B("**The inclusion gap is the widest among peers.** 56% of adults own an account, against 79–87% in Georgia, Kazakhstan and Türkiye, despite 90% internet use. Azerbaijan is catching up at about 4 pp a year."),
  H2("Priority opportunities for the Bir ecosystem (hypotheses)"),
  table(["#", "Opportunity", "Lead brands", "Priority"], [
    ["R1", "Convert P2P flows into identified merchant payments (QR / request-to-pay)", "Birbank, m10", "High"],
    ["R2", "Micro-merchant acquiring bundled with entrepreneur banking and credit", "Birbank Biznes, MilliÖn", "High"],
    ["R3", "Online goods growth through checkout credit / BNPL", "Birmarket, Birbank", "High"],
    ["R4", "Capture residual cash demand (cash-in, savings)", "m10, MilliÖn", "Medium"],
    ["R5", "First accounts for unbanked adults", "Birbank, m10", "Medium"],
    ["R6", "Monthly market-intelligence cadence", "Ecosystem analytics", "Medium"],
  ], [600, 5438, 2200, 1400]),
  brk(),
];

const context = [
  H1("2. Business Context and Research Objectives"),
  P("PASHA Holding launched the **Bir ecosystem** in February 2025. It combines Birbank (the digital banking brand of Kapital Bank), Birmarket (the Umico marketplace, rebranded in July 2025), the m10 e-wallet and MilliÖn terminals (both operated by PashaPay), with partners BakıKart and Trendyol Azerbaijan. An ecosystem that spans payments, banking and commerce needs an outward-facing view of the markets it operates in: how cash is used, how payments migrate to digital channels, and how fast online commerce is growing."),
  P("This study answers eight research questions with official public data:"),
  table(["RQ", "Question", "Data support"], [
    ["RQ1", "How is Azerbaijan transitioning from cash to cashless payments?", "Strong (monthly 2016–2026)"],
    ["RQ2", "How has electronic retail trade developed?", "Moderate (annual + card proxy)"],
    ["RQ3", "How are banking, payment infrastructure and digital banking evolving?", "Moderate (no balance sheet)"],
    ["RQ4", "What trends exist in e-money, mobile and internet banking?", "Moderate (2022+ / 2026)"],
    ["RQ5", "Is e-retail growth associated with cashless payment growth?", "Weak: tested, inconclusive"],
    ["RQ6", "How does Azerbaijan compare with Georgia, Kazakhstan, Türkiye?", "Moderate (Findex)"],
    ["RQ7", "What opportunities arise for the Bir ecosystem?", "Hypotheses"],
    ["RQ8", "Which indicators should be monitored?", "Strong"],
  ], [800, 6038, 2800]),
  H1("3. Data Sources and Methodology"),
  P("Five official datasets form the core: CBAR tables 4.5 (card transactions), 4.6 (cards and terminals), 4.7 (bank accounts and e-banking), 4.12 (electronic money) and SSC table 2.64 (electronic retail trade). They are supplemented by World Bank WDI (GDP, CPI, population, internet use) and Global Findex 2025, by CBAR M0 figures as reported by news agencies, and by verified public company information. All sources, URLs and access dates are listed in data/source_register.csv."),
  P("A reproducible Python pipeline parses the bilingual multi-level workbooks, keeps only monthly observations and re-derives annual values (flows summed, stocks at December). A PostgreSQL star schema with 11 validation checks and 23 business queries mirrors the analysis, and the SQL and Python results reconcile. Statistical tests use growth rates or trend tests with autocorrelation-robust errors to avoid spurious correlation. Every derived or estimated figure is labelled."),
  ...figure("assets/diagrams/project_workflow.png", "Figure 1. Project workflow: from official sources to decision-ready outputs", 600),
  H1("4. Data Quality and Limitations"),
  P("All four CBAR tables reconcile with their internal accounting identities (maximum gap 0.004%). The audit found issues that would have distorted results if missed:"),
  B("**Inconsistent annual rows (DQ-03):** the 2025 annual row of table 4.7 shows the December value, while 2022–2024 rows show annual sums. Using it would understate 2025 mobile-banking value by 88%."),
  B("**Unit mislabel (DQ-04):** the English header of one table 4.6 column says 'thousand manat'; the Azerbaijani header and the arithmetic confirm manat."),
  B("**Breaks and structural gaps:** Azerpost was included from 2016, the e-commerce/P2P split starts in 2022, e-banking in 2022 and e-money in 2026 only. Missing periods are never zero-filled."),
  P("**Main limitations:** card data exclude account-to-account transfers outside cards; non-cash includes P2P; official e-retail is annual (n = 13) and narrowly defined; banking balance-sheet data were not available; terminal counts are derived estimates; and national data cannot be attributed to any single company."),
];

const banking = [
  H1("5. Azerbaijan Banking Market Analysis"),
  P("Bank customers almost doubled from 8.5 mln (Dec 2019) to 16.2 mln (Dec 2025) and reached 17.2 mln in October 2026. These are customer records, not unique people. Customer accounts grew faster (17% CAGR to 55.1 mln), so customers now hold about 3.4 accounts each. **Individual entrepreneurs were the fastest-growing segment (21.3% CAGR, to 1.03 mln)**, against 11.5% for individuals and 5.8% for legal entities."),
  ...figure("visuals/banking/02_bank_customer_growth.png", "Figure 2. Bank customer and account growth by segment (index, 2016 = 100)"),
  P("The payment-card base reached 22.0 mln in December 2025 (23.5 mln in October 2026), about 2.1 cards per person, and 82% of cards are contactless. Credit cards fell from 13.4% of the base (2022) to 9.4% (2025), so the growth is debit-led."),
  ...figure("visuals/banking/01_card_base_contactless.png", "Figure 3. Payment cards in circulation and contactless share"),
  P("**Acceptance infrastructure.** CBAR publishes population per terminal. Converting this with World Bank population, and cross-checking against transactions per terminal, gives two estimates that agree within about 2%. ATMs grew steadily to about 3,570 (35 per 100,000 people). The POS network tripled from about 61k (2021) to about 186k (early 2026), then **contracted to about 135k by October 2026**, while operations per POS reached a record 777 per month (September 2026). This pattern fits the removal of inactive terminals, but it should be verified against CBAR methodology notes before any conclusion is drawn."),
  ...figure("visuals/banking/03_payment_infrastructure.png", "Figure 4. ATM and POS network (derived estimates; not official counts)"),
];

const fintech = [
  H1("6. Cashless Payments and Fintech Analysis"),
  P("Non-cash payments rose from 10% of domestic card value in 2016 to 21% in 2019 and **67.6% in 2025**. On a three-month average, non-cash value overtook cash withdrawals in March 2023. Adjusted for inflation, non-cash card value still grew about 61% a year between 2020 and 2025, so the boom is real, not nominal."),
  ...figure("visuals/fintech/04_cashless_transition.png", "Figure 5. Cash withdrawals vs non-cash card payments, and cashless share"),
  P("**What 'cashless' is made of.** From 2022, CBAR splits online card payments into goods, services and card-to-card transfers. The split changes the story: P2P transfers grew from 44.6% to **66.6% of non-cash value** (2022–2025). POS (in-store) payments fell from 23.8% to 12.8% of the mix, even though their value more than doubled. E-money tells the same story: 73% of 2026 e-money spending is transfers."),
  ...figure("visuals/fintech/05_noncash_channel_mix.png", "Figure 6. Composition of domestic non-cash card payments"),
  P("**2026: a turning point for cash.** In January–October 2026 card cash withdrawals were flat (–0.2% YoY). POS payments grew +12.2%, card e-commerce +24.6% and card-to-card transfers +5.9%. Cash outside banks (M0) nevertheless grew about 12.5% to AZN 19.2 bn by October 2026 (secondary reports of CBAR data). Cash demand appears to be shifting away from card withdrawals rather than disappearing. The average ATM withdrawal rose from 214 to 264 AZN, so people withdraw less often but in larger amounts."),
  ...figure("visuals/fintech/07_cash_paradox.png", "Figure 7. Card cash withdrawals vs M0 growth"),
  P("**Digital banking.** Mobile banking accounts for 96.8% of e-banking operations (2025). The average mobile operation fell from about 187 AZN (2022) to 82 AZN (2025), so mobile banking has become a high-frequency, everyday channel. Contactless payments are 96.6% of POS transactions, which means further contactless growth adds little."),
  ...figure("visuals/fintech/08_mobile_internet_banking.png", "Figure 8. Mobile vs internet banking operations and average mobile ticket", 600),
];

const ecom = [
  H1("7. E-commerce Market Analysis"),
  P("Official electronic retail trade reached **AZN 284.9 mln in 2025**: +80% nominal and +72% in real terms (volume index). That is about AZN 28 per person. It is still only **0.42% of retail trade** (total retail ≈ AZN 68 bn, derived from the published share with ±1.2% precision). Growth has been uneven: e-retail fell in 2018–2019 and 2022, jumped in 2020 (pandemic) and accelerated again in 2024–2025."),
  ...figure("visuals/ecommerce/10_eretail_turnover_share.png", "Figure 9. Official electronic retail trade turnover and share of retail"),
  P("**Four metrics, not one.** Official e-retail, online card transactions, broader electronic payments and marketplace GMV/company revenue measure different things and are never interchanged in this report. Card payments for goods online (AZN 2.84 bn, 2025) are about **10 times** official e-retail, because they include omnichannel and foreign merchants that are not counted as e-retail enterprises. Online services (utilities, telecoms, government fees and digital services) are larger still at AZN 17.6 bn, 86% of card e-commerce value."),
  ...figure("visuals/ecommerce/11_ecommerce_measurement_gap.png", "Figure 10. Official e-retail vs card e-commerce (goods, services)"),
  P("**Implications for e-commerce businesses such as Birmarket.** The online goods market is larger and steadier than official statistics suggest: card goods e-commerce grew +14.8% in 2025 and +5.9% in Jan–Oct 2026. Seasonal planning matters, with December card turnover at about 128% of an average month and January at about 75%. Risks include competition from cross-border marketplaces, consumer-credit tightening and slowing goods growth in 2026."),
];

const stats = [
  H1("8. Statistical Analysis and Findings"),
  P("All tests use α = 0.05 and report associations, not causal effects. Levels of trending series are never correlated directly."),
  table(["Test", "Method (n)", "Result", "Decision", "Business meaning"], [
    ["H1 Cashless share has increased", "Mann-Kendall + Sen slope; OLS-HAC (82 months)", "tau = 0.94; slope 0.73 pp/month [0.68, 0.78]; p < 0.001", "Reject H0", "Robust upward trend (~8.7 pp/yr), slowing since 2024"],
    ["H2 E-retail growth ~ card POS growth", "Spearman on annual log growth (12 years)", "rho = –0.25 [–0.69, 0.37]; p = 0.44", "Fail to reject", "Inconclusive: only |r| > 0.73 detectable"],
    ["H3 Terminal growth ~ POS payment growth", "OLS on YoY growth, HAC SE (70 months)", "beta = –0.82 [–1.41, –0.23]; p = 0.007; R² = 0.34", "Reject H0 (negative)", "Network expansion did not coincide with faster payment growth"],
    ["H4 Card cash growth slowed in 2026", "Mann-Whitney U, one-sided (12 + 10 months)", "8.1% → 0.5% mean YoY; p = 0.008; d = 0.87", "Reject H0", "Cash-withdrawal plateau is statistically significant"],
  ], [1800, 2000, 2338, 1300, 2200]),
  space(120),
  P("**Interpretation of H3.** The negative slope reflects timing. Payment growth surged in 2021–2023, when the terminal network grew modestly. The terminal build-out peaked in 2024–2025, when payment growth was already slowing from a high base. Acceptance infrastructure does not appear to have been the binding constraint on card adoption. Both series are non-stationary (ADF p > 0.5), so the result is descriptive."),
  ...figure("visuals/statistical_analysis/14_h3_infrastructure_vs_payments.png", "Figure 11. H3: terminal growth vs POS payment growth (YoY, monthly)", 500),
  P("**Forecasting.** Four models were back-tested on November 2025 – October 2026. The seasonal naive baseline had the lowest MAPE (8.7%), ahead of Holt-Winters (10.0%) and SARIMA (10.4%); Holt-Winters had the lowest RMSE. The models extrapolated the 2025 growth rate into a year in which growth slowed sharply. The Holt-Winters forecast (November 2026: AZN 13.2 bn, 80% band 12.2–14.3 bn) is therefore used as a **monitoring band**, not a planning target."),
  ...figure("visuals/statistical_analysis/16_card_turnover_forecast.png", "Figure 12. Card turnover forecast with back-test and uncertainty bands"),
];

const bench = [
  H1("9. International Benchmarking"),
  P("World Bank Global Findex (adults 15+, 2024 wave) provides harmonised survey indicators. Survey data describe people, while CBAR counts cards and customer records. That difference explains why 22 mln cards co-exist with 49% debit-card ownership. The two sources are never merged."),
  table(["Country", "Account ownership", "Debit card ownership", "Internet users", "Gap: internet – account", "Δ account/yr 2017–24"], [
    ["Kazakhstan", "87.0%", "67.7%", "93.4%", "6.3 pp", "+4.1 pp"],
    ["Türkiye", "81.6%", "79.1%", "87.3%", "5.8 pp", "+1.9 pp"],
    ["Georgia", "78.8%", "64.5%", "83.8%", "5.0 pp", "+2.5 pp"],
    ["**Azerbaijan**", "**56.3%**", "**49.3%**", "**90.4%**", "**34.1 pp**", "**+4.0 pp**"],
  ], [1700, 1550, 1650, 1450, 1688, 1600], { numeric: true }),
  ...figure("visuals/benchmarking/17_findex_benchmark.png", "Figure 13. Connectivity vs financial inclusion, latest Findex wave", 560),
  P("Azerbaijan is the most connected but least banked of the four, and it is catching up at Kazakhstan's pace. Kazakhstan's experience with a single super-app for account, payments and marketplace is the closest comparable pattern. That makes it a relevant hypothesis for Bir, but not a template to transfer directly, given differences in regulation, market structure and trust."),
];

const competition = [
  H1("10. Competitive Intelligence"),
  P("Only publicly verifiable facts are used. Company-reported figures are labelled, and missing metrics are marked 'Not publicly disclosed'. No scores or rankings are invented. Full sources: docs/competitive_intelligence.md."),
  table(["Brand", "Operator / role", "Offer", "Public indicator (as reported)"], [
    ["Birbank", "Kapital Bank; Bir core", "Digital bank, QR, credit, investing, Biznes app", "3.5 m users; 34.1% consumer-loan share; QR points 20k → 40k in 2025 (company)"],
    ["Birmarket", "Bir core (ex-Umico)", "Marketplace with Birbank credit/instalments", ">2 m users at July 2025 rebrand (company)"],
    ["m10", "PashaPay; Bir core", "E-wallet: transfers, QR, bills, digital card", "E-money licence EPT-004; PashaPay 4 m+ users (company)"],
    ["ABB mobile", "ABB; competitor", "Bank super-app, AI assistant beta", "2.6 m users (2025, IE case); 94.8% satisfaction (2025 survey)"],
    ["Leobank", "Unibank; competitor", "Mobile-only bank", ">1.5 m customers (App Store); 93.9% satisfaction"],
  ], [1500, 2000, 2838, 3300]),
  space(120),
  P("**Positioning.** Bir's distinctive asset is breadth: banking, wallet, marketplace, terminals and transport payments, linked by Bir ID and the Bir Bonus loyalty currency. Competitors are mostly bank-led super-apps (ABB) or single-product challengers (Leobank). In the 2025 survey, user-satisfaction scores for ABB mobile and Leobank were higher than for Birbank (91.2%). That gap is a customer-experience signal worth monitoring."),
];

const recs = [
  H1("11. Strategic Business Recommendations"),
  P("Recommendations are hypotheses built on market-level evidence and are separated from observed trends. They include no revenue, ROI or market-share projections. Full cards with mechanism, implementation, risks and data needs: docs/strategic_recommendations.md."),
  table(["#", "Initiative", "Evidence", "KPIs", "Key risk"], [
    ["R1", "Convert P2P into merchant payments: QR / request-to-pay for micro-sellers; repeat-recipient prompts (Birbank, m10)", "P2P = 66.6% of non-cash value; e-money 73% transfers", "P2P share; active QR merchants; merchant-to-P2P ratio", "Fee sensitivity; tax visibility"],
    ["R2", "Micro-merchant starter kit: free QR/SoftPOS + settlement account + revenue-based micro-loans (Birbank Biznes, MilliÖn)", "Entrepreneurs +21% CAGR; POS fleet –26% in 2026", "Entrepreneur customers; ops/POS; merchant TPV", "Thin-file credit risk"],
    ["R3", "Checkout credit/BNPL and cross-app loyalty at Birmarket", "E-retail +72% real but 0.42% share; card goods e-com 10x", "E-retail share; card goods e-com; BNPL attach", "Over-indebtedness; cross-border rivals"],
    ["R4", "Cash-in with instant bonus; digital salaries; savings vs cash (m10, MilliÖn)", "Card cash flat; M0 +12.5%", "Card cash YoY; M0 YoY; cash-in volume", "Structural cash preference"],
    ["R5", "Phone-only first account with upgrade path (m10 → Birbank)", "56% account ownership vs 79–87% in peers", "Findex ownership; new-to-bank share", "KYC friction"],
    ["R6", "Monthly Market Pulse and watch-list", "2026 turning points visible only monthly", "Release-to-brief time", "None material"],
  ], [500, 3000, 2338, 2200, 1600]),
  H1("12. Market Monitoring Framework"),
  P("A monthly pulse covers 14 indicators with explicit review triggers, for example card cash withdrawals below 0% YoY for three months, POS payments growth below 5%, derived POS terminals more than 10% below December, or actual turnover outside the 80% forecast band for two months. A single script (scripts/update_market_data.py) refreshes the data, tests, charts, forecast and the Market Pulse PDF after each CBAR release. Thresholds and the release calendar are in docs/market_monitoring.md."),
  H1("13. Conclusion"),
  P("Azerbaijan's payment market has digitised quickly and is entering a slower, more competitive phase. The next stage of value is less about getting people to pay without cash, which is largely achieved for card holders. It is more about **turning transfers into commerce, serving the fast-growing micro-business segment, capturing online goods demand and closing the inclusion gap**. These are areas where an integrated ecosystem such as Bir is structurally well placed. Each recommendation should be validated with internal data before investment."),
];

const refs = [
  brk(),
  H1("14. References"),
  ...[
    "Central Bank of the Republic of Azerbaijan (2026). Payment statistics: Tables 4.5, 4.6, 4.7, 4.12 [Excel]. https://www.cbar.az/page-45/payment-cards (files accessed 9 Dec 2026).",
    "State Statistical Committee of the Republic of Azerbaijan (2026). Table 2.64 Main indicators of electronic retail trade turnover. https://stat.gov.az/source/trade/az/002_64.xls",
    "World Bank (2025). The Global Findex Database 2025. API indicators FX.OWN.TOTL.ZS, fin2.t.d. https://api.worldbank.org/v2/",
    "World Bank (2026). World Development Indicators: NY.GDP.MKTP.CN, NY.GDP.MKTP.KD.ZG, FP.CPI.TOTL.ZG, SP.POP.TOTL, IT.NET.USER.ZS. https://api.worldbank.org/v2/",
    "Trend News Agency (2026). Azerbaijan's broad money supply rises by late October (M0 AZN 19.22 bn). https://www.trend.az/azerbaijan/4254962.html",
    "Report.az (2026). Azerbaijan's broad money supply reaches 55 billion manats. https://report.az/en/finance/azerbaijan-s-broad-money-supply-reaches-55-billion-manats",
    "Bir ecosystem (2025). Bir ecosystem strengthens its position with Birmarket. https://bir.az/en/news/",
    "Birbank (2026). Ecosystem page. https://birbank.az/en/ecosystem",
    "Trend (2026). PASHA Financial Holding launches as a unified powerhouse. https://www.trend.az/azerbaijan/business/4144640.html",
    "Trend (2025). Birbank retains top position in mobile banking sector, survey shows. https://www.trend.az/azerbaijan/business/4108003.html",
    "hellojob.az (2026). Data Analyst (Ecosystem Analytics), vacancy listing. https://www.hellojob.az/vakansiya/data-analyst-ecosystem-analytics-7890",
  ].map(t => new Paragraph({ numbering: { reference: "refs", level: 0 }, spacing: { after: 80 }, children: [new TextRun({ text: t, size: 18 })] })),
  H1("15. Appendices"),
  H2("A. Repository map"),
  table(["Folder", "Contents"], [
    ["data/", "raw (original files), clean, processed, external; data_dictionary.csv; source_register.csv; transformation_log.csv"],
    ["scripts/", "ETL, analytical layer, visuals, notebooks, dashboard previews, Market Pulse, report, update pipeline"],
    ["sql/", "schema, import, validation, 23 analysis queries, executed outputs"],
    ["notebooks/", "7 executed Jupyter notebooks"],
    ["power_bi/", "datasets, Power Query M, DAX, data model, theme, page layouts"],
    ["docs/", "methodology, data audit, vacancy alignment, competitive intelligence, recommendations, monitoring"],
    ["tests/", "pytest data-quality suite and QA report"],
  ], [2000, 7638]),
  H2("B. Selected data-quality issues"),
  table(["ID", "Issue", "Decision"], [
    ["DQ-03", "Table 4.7 annual rows inconsistent (2025 = December value)", "Annual values always derived from months"],
    ["DQ-04", "Table 4.6 col. 11 unit mislabelled (thousand manat vs manat)", "Corrected to AZN after arithmetic check"],
    ["DQ-05", "Methodology break: Azerpost included from 2016", "Trend analysis from 2016 / panel from 2020"],
    ["DQ-09", "Inactive accounts closed in Apr 2025", "Kept; YoY around April 2025 read with care"],
    ["DQ-14", "Derived POS count –26% in 2026", "Reported as estimate; verification recommended"],
  ], [1100, 4838, 3700]),
  H2("C. AI assistance disclosure"),
  P("This report was produced with AI assistance (Claude, Anthropic) under the author's direction. All figures come from executed code on the cited source files and were cross-checked between Python and SQL. Narrative was reviewed against computed outputs."),
];

const doc = new Document({
  creator: "Marhamat Ismayilov", title: "Azerbaijan Banking, Fintech & E-commerce Market Intelligence",
  description: "Independent AI-assisted portfolio project",
  styles: {
    default: { document: { run: { font: FONT, size: 21, color: "1E293B" } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 32, bold: true, color: NAVY, font: FONT },
        paragraph: { spacing: { before: 280, after: 140 }, keepNext: true, outlineLevel: 0,
          border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: BLUE, space: 4 } } } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 25, bold: true, color: BLUE, font: FONT },
        paragraph: { spacing: { before: 220, after: 100 }, keepNext: true, outlineLevel: 1 } },
      { id: "Caption", name: "Caption", basedOn: "Normal", run: { size: 16, italics: true, color: SLATE, font: FONT },
        paragraph: { alignment: AlignmentType.CENTER, spacing: { before: 0, after: 200 } } },
    ],
  },
  numbering: { config: [
    { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 400, hanging: 260 } }, run: { color: TEAL } } }] },
    { reference: "refs", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "[%1]", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 500, hanging: 500 } } } }] },
  ] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } },
    headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
      children: [new TextRun({ text: "Azerbaijan Market Intelligence · Independent portfolio project", size: 15, color: SLATE })] })] }) },
    footers: { default: new Footer({ children: [new Paragraph({
      tabStops: [{ type: TabStopType.RIGHT, position: W }],
      children: [new TextRun({ text: "Marhamat Ismayilov · Data: CBAR, SSC, World Bank", size: 15, color: SLATE }),
        new TextRun({ text: "\tPage ", size: 15, color: SLATE }), new TextRun({ children: [PageNumber.CURRENT], size: 15, color: SLATE })] })] }) },
    children: [...cover, ...toc, ...execSummary, ...context, ...banking, ...fintech, ...ecom, ...stats, ...bench, ...competition, ...recs, ...refs],
  }],
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync(path.join(ROOT, "reports", "market_intelligence_report.docx"), buf);
  console.log("report written");
});
