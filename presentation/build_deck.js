// build_deck.js - executive presentation (structured pptxgenjs deck). Run: node presentation/build_deck.js
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require("/root/.claude/skills/synced/c443c241-bf1c-460d-a918-57bcef737794_de068de2-9eeb-44f6-a142-4fb2c25cea12/pptx/scripts/apply_theme.js");

const ROOT = path.resolve(__dirname, "..");
const D = JSON.parse(fs.readFileSync(path.join(__dirname, "deck_data.json"), "utf8"));
const OUT = path.join(__dirname, "executive_presentation.pptx");

const THEME = {
  name: "AZ Market Intelligence", headFontFace: "Calibri", bodyFontFace: "Calibri",
  colors: { dk1: "0F172A", lt1: "FFFFFF", dk2: "1E293B", lt2: "F1F5F9",
    accent1: "2563EB", accent2: "14B8A6", accent3: "8B5CF6", accent4: "F59E0B", accent5: "10B981", accent6: "64748B",
    hlink: "2563EB", folHlink: "8B5CF6" },
};
const HEX = { navy: "0F172A", blue: "2563EB", teal: "14B8A6", violet: "8B5CF6", amber: "F59E0B", green: "10B981", slate: "64748B", grid: "E2E8F0", light: "F1F5F9", red: "EF4444" };

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.author = "Marhamat Ismayilov";
pres.title = "Azerbaijan Banking, Fintech and E-commerce Market Intelligence";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

// ---------------------------------------------------------------- layouts
pres.defineSlideMaster({
  title: "TITLE_DARK", background: { color: HEX.navy },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.7, y: 1.55, w: 8.2, h: 1.9, fontSize: 40, bold: true, color: C.background1, valign: "top", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.7, y: 3.5, w: 8.0, h: 0.9, fontSize: 18, color: "CBD5E1", valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: "FFFFFF" },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.75, fontSize: 26, bold: true, color: C.text1, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 1.05, w: 12.1, h: 0.45, fontSize: 15, color: C.accent6, valign: "top", align: "left", margin: 0 }, text: "" } },
    { text: { text: "Azerbaijan Market Intelligence · Independent AI-assisted portfolio project · Data: CBAR, SSC, World Bank", options: { x: 0.6, y: 7.05, w: 10, h: 0.3, fontSize: 9, color: C.accent6, margin: 0 } } },
  ],
  slideNumber: { x: 12.3, y: 7.05, w: 0.5, h: 0.3, fontSize: 9, color: C.accent6, align: "right" },
});
pres.defineSlideMaster({
  title: "CLOSING_DARK", background: { color: HEX.navy },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.7, y: 0.5, w: 12, h: 1.2, fontSize: 32, bold: true, color: C.background1, align: "left", valign: "top", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.3, y: 7.05, w: 0.5, h: 0.3, fontSize: 9, color: "94A3B8", align: "right" },
});

// ---------------------------------------------------------------- helpers
const shadow = () => ({ type: "outer", color: "0F172A", opacity: 0.08, blur: 6, offset: 2, angle: 90 });
function card(s, x, y, w, h, name, fill = "FFFFFF") {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: { color: HEX.grid, width: 0.75 }, shadow: shadow(), objectName: name });
}
function badge(s, x, y, label, color, name) { // motif: number in a coloured circle
  s.addShape(pres.shapes.OVAL, { x, y, w: 0.46, h: 0.46, fill: { color }, line: { color }, objectName: name + " circle" });
  s.addText(label, { x, y, w: 0.46, h: 0.46, fontSize: 13, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: name + " label" });
}
function stat(s, x, y, w, value, label, color, name) {
  s.addText(value, { x, y, w, h: 0.75, fontSize: 36, bold: true, color, margin: 0, isTextBox: true, objectName: name + " value" });
  s.addText(label, { x, y: y + 0.75, w, h: 0.55, fontSize: 13, color: HEX.slate, margin: 0, valign: "top", isTextBox: true, objectName: name + " label" });
}
const axis = { catAxisLabelColor: HEX.slate, valAxisLabelColor: HEX.slate, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  catAxisLabelFontSize: 11, valAxisLabelFontSize: 11, valGridLine: { color: HEX.grid, size: 0.5 }, catGridLine: { style: "none" },
  legendFontFace: "+mn-lt", legendFontSize: 11, legendColor: HEX.slate, dataLabelFontFace: "+mn-lt", dataLabelFontSize: 10, titleFontFace: "+mn-lt" };
const src = (s, t) => s.addText(t, { x: 0.6, y: 6.7, w: 12.1, h: 0.3, fontSize: 10, color: HEX.slate, italic: true, margin: 0, isTextBox: true, objectName: "source note" });

// ================================================================ 1 Title
pres.addSection({ title: "Introduction" });
let s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Introduction" });
[0.9, 1.25, 1.6, 2.4, 3.3, 4.1, 4.8].forEach((hh, i) => {  // growth-bar motif (card turnover 2019-2025, stylised)
  const cols = ["1E3A8A", "1D4ED8", "2563EB", "0EA5E9", "14B8A6", "10B981", "5EEAD4"];
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 9.3 + i * 0.5, y: 5.9 - hh, w: 0.38, h: hh, rectRadius: 0.06, fill: { color: cols[i] }, line: { color: cols[i] }, objectName: "motif bar " + i });
});
s.addText("MARKET INTELLIGENCE · PORTFOLIO CASE STUDY", { x: 0.7, y: 1.0, w: 8, h: 0.4, fontSize: 13, bold: true, color: HEX.teal, charSpacing: 3, margin: 0, isTextBox: true, objectName: "kicker" });
s.addText("Azerbaijan Banking, Fintech & E\u2011commerce Market Intelligence", { placeholder: "title" });
s.addText("Cashless payment trends, digital commerce and strategic growth opportunities for the Bir ecosystem", { placeholder: "body" });
[["AZN 151 bn", "card turnover 2025"], ["68%", "cashless share of card value"], ["67%", "of non-cash value is P2P"], ["+7%", "turnover growth Jan–Oct 2026"]].forEach(([v, l], i) => {
  s.addText(v, { x: 0.7 + i * 2.05, y: 5.0, w: 1.95, h: 0.6, fontSize: 26, bold: true, color: "FFFFFF", margin: 0, isTextBox: true, objectName: "title stat " + i });
  s.addText(l, { x: 0.7 + i * 2.05, y: 5.6, w: 1.9, h: 0.5, fontSize: 12, color: "94A3B8", margin: 0, valign: "top", isTextBox: true, objectName: "title stat label " + i });
});
s.addText("Marhamat Ismayilov  ·  December 2026  ·  Independent, AI-assisted project using public data (not an official Bir publication)", { x: 0.7, y: 6.7, w: 9.5, h: 0.35, fontSize: 11, color: "94A3B8", margin: 0, isTextBox: true, objectName: "author line" });
s.addNotes("Purpose: an outward-facing view of the markets the Bir ecosystem operates in, built entirely from official public statistics. Four headline numbers frame the story: scale, cashless share, the dominance of P2P transfers and the 2026 slowdown.");

// ================================================================ 2 Context
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Introduction" });
s.addText("An ecosystem of payments, banking and commerce needs an outside-in view", { placeholder: "title" });
s.addText("Business context and the eight research questions this study answers", { placeholder: "body" });
card(s, 0.6, 1.75, 4.6, 4.8, "context card", HEX.light);
s.addText([
  { text: "Bir ecosystem (PASHA Holding, launched Feb 2025)", options: { bold: true, color: HEX.navy, breakLine: true } },
  { text: "Birbank: digital bank of Kapital Bank", options: { bullet: true, breakLine: true } },
  { text: "Birmarket: marketplace (ex-Umico, Jul 2025)", options: { bullet: true, breakLine: true } },
  { text: "m10 e-wallet and MilliÖn terminals (PashaPay)", options: { bullet: true, breakLine: true } },
  { text: "Partners: BakıKart, Trendyol Azerbaijan", options: { bullet: true, breakLine: true } },
  { text: "Linked by Bir ID and Bir Bonus", options: { bullet: true } },
], { x: 0.85, y: 1.95, w: 4.15, h: 4.4, fontSize: 15, color: HEX.navy, paraSpaceAfter: 8, valign: "top", isTextBox: true, objectName: "context text" });
const rqs = [["Cashless transition", HEX.teal], ["E-commerce growth", HEX.violet], ["Banking & infrastructure", HEX.blue], ["Fintech & e-banking", HEX.teal],
  ["E-retail ↔ cashless link", HEX.slate], ["Peer benchmarking", HEX.blue], ["Opportunities for Bir", HEX.green], ["Monitoring KPIs", HEX.amber]];
rqs.forEach(([t, c], i) => {
  const col = i % 2, row = Math.floor(i / 2), x = 5.55 + col * 3.6, y = 1.75 + row * 1.22;
  card(s, x, y, 3.4, 1.0, "RQ card " + (i + 1));
  badge(s, x + 0.22, y + 0.27, String(i + 1), c, "RQ" + (i + 1));
  s.addText(t, { x: x + 0.85, y: y + 0.15, w: 2.4, h: 0.7, fontSize: 15, bold: true, color: HEX.navy, valign: "middle", margin: 0, isTextBox: true, objectName: "RQ text " + (i + 1) });
});
s.addNotes("The vacancy asks for independent research questions on cash turnover, e-commerce and banking/fintech dynamics in Azerbaijan and comparable markets. RQ5 was tested but the data only support an inconclusive answer, which is reported honestly.");

// ================================================================ 3 Data & method
pres.addSection({ title: "Approach" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Approach" });
s.addText("Five official datasets, audited and reconciled before any analysis", { placeholder: "title" });
s.addText("Reproducible pipeline: Python ETL → PostgreSQL star schema → statistics → Power BI and reports", { placeholder: "body" });
s.addImage({ path: path.join(ROOT, "assets/diagrams/project_workflow.png"), x: 0.6, y: 1.75, w: 8.0, h: 8.0 * (1 / 3.3), objectName: "workflow diagram" });
[["5", "official datasets: CBAR 4.5 / 4.6 / 4.7 / 4.12, SSC 2.64", HEX.blue], ["0.004%", "max gap in accounting identity checks", HEX.teal], ["23", "SQL business queries, all executed", HEX.violet], ["4", "hypothesis tests with effect sizes", HEX.amber]].forEach(([v, l, c], i) => {
  const x = 0.6 + i * 3.05;
  card(s, x, 4.55, 2.85, 1.85, "method stat card " + i);
  stat(s, x + 0.25, 4.7, 2.4, v, l, c, "method stat " + i);
});
card(s, 8.9, 1.75, 3.8, 2.55, "audit card", HEX.light);
s.addText([
  { text: "Audit caught before analysis", options: { bold: true, color: HEX.navy, breakLine: true } },
  { text: "2025 annual row = December, not sum (would understate mobile banking by 88%)", options: { bullet: true, breakLine: true } },
  { text: "Unit mislabel corrected (manat vs thousand)", options: { bullet: true, breakLine: true } },
  { text: "2016 methodology break flagged", options: { bullet: true } },
], { x: 9.1, y: 1.85, w: 3.45, h: 2.35, fontSize: 14, color: HEX.navy, paraSpaceAfter: 6, valign: "top", isTextBox: true, objectName: "audit text" });
src(s, "Sources: CBAR payment statistics; State Statistical Committee; World Bank Findex/WDI. Full register: data/source_register.csv");
s.addNotes("All annual values are re-derived from months because the source annual rows are inconsistent. 2026 is only compared like-for-like (Jan–Oct).");

// ================================================================ 4 Banking
pres.addSection({ title: "Market analysis" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Market analysis" });
s.addText("Banking: entrepreneurs are the fastest-growing customer segment", { placeholder: "title" });
s.addText("Bank customers by segment, December of each year, index 2019 = 100", { placeholder: "body" });
s.addChart(pres.charts.LINE, [
  { name: "Individual entrepreneurs", labels: D.cust_years.map(String), values: D.customers_entrepreneurs },
  { name: "Individuals", labels: D.cust_years.map(String), values: D.customers_individuals },
  { name: "Legal entities", labels: D.cust_years.map(String), values: D.customers_legal_entities },
], { x: 0.6, y: 1.65, w: 8.0, h: 4.9, ...axis, chartColors: [HEX.violet, HEX.blue, HEX.slate], lineSize: 3, lineDataSymbolSize: 7,
  showLegend: true, legendPos: "t", valAxisMinVal: 50, objectName: "customer index chart" });
[["17.2 m", "bank customers, Oct 2026 (8.5 m in 2019)", HEX.blue], ["+21%", "a year: entrepreneur customers 2019–2025", HEX.violet], ["23.5 m", "payment cards, 82% contactless", HEX.teal]].forEach(([v, l, c], i) => {
  card(s, 9.0, 1.7 + i * 1.62, 3.7, 1.45, "banking stat card " + i);
  stat(s, 9.25, 1.8 + i * 1.62, 3.3, v, l, c, "banking stat " + i);
});
src(s, "Source: CBAR Table 4.7, 4.5. Customers are records, not unique people. Derived POS network fell ~26% in 2026 (estimate).");
s.addNotes("Accounts grew 17% a year to 55 million. The POS network tripled to ~186k and then contracted to ~135k in 2026 while productivity hit records. That is a supply-side signal for merchant acquiring (R2), to be verified with CBAR.");

// ================================================================ 5 Cashless
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Market analysis" });
s.addText("Two-thirds of card value is now non-cash, up from 10% in 2016", { placeholder: "title" });
s.addText("Domestic card value, bn AZN (columns) and cashless share, % (line)", { placeholder: "body" });
const yrs = D.years.map(String);
s.addChart([
  { type: pres.charts.BAR, data: [{ name: "Cash withdrawals", labels: yrs, values: D.cash }, { name: "Non-cash payments", labels: yrs, values: D.noncash }],
    options: { barGrouping: "stacked", chartColors: ["CBD5E1", HEX.teal], barGapWidthPct: 45 } },
  { type: pres.charts.LINE, data: [{ name: "Cashless share (%)", labels: yrs, values: D.share }],
    options: { chartColors: [HEX.navy], lineSize: 3, lineDataSymbolSize: 7, secondaryValAxis: true, secondaryCatAxis: true,
      showValue: true, dataLabelPosition: "t", dataLabelFormatCode: "0\"%\"", dataLabelColor: HEX.navy } },
], { x: 0.6, y: 1.65, w: 8.4, h: 4.95, ...axis, showLegend: true, legendPos: "t",
  valAxes: [{ showValAxisTitle: false, valAxisMinVal: 0, valAxisLabelFormatCode: "0" }, { showValAxisTitle: false, valAxisMinVal: 0, valAxisMaxVal: 100, valAxisHidden: true, valGridLine: { style: "none" } }],
  catAxes: [{ catAxisTitle: "" }, { catAxisHidden: true }], objectName: "cashless combo chart" });
card(s, 9.35, 1.7, 3.35, 4.85, "cashless insight card", HEX.light);
s.addText([
  { text: "Mar 2023", options: { fontSize: 30, bold: true, color: HEX.teal, breakLine: true } },
  { text: "non-cash overtook cash (3-month average)", options: { fontSize: 14, color: HEX.slate, breakLine: true } },
  { text: " ", options: { fontSize: 10, breakLine: true } },
  { text: "61% / yr", options: { fontSize: 30, bold: true, color: HEX.navy, breakLine: true } },
  { text: "real growth of non-cash value 2020–2025: inflation explains little", options: { fontSize: 14, color: HEX.slate, breakLine: true } },
  { text: " ", options: { fontSize: 10, breakLine: true } },
  { text: "τ = 0.94", options: { fontSize: 30, bold: true, color: HEX.blue, breakLine: true } },
  { text: "Mann-Kendall trend (H1), p < 0.001", options: { fontSize: 14, color: HEX.slate } },
], { x: 9.6, y: 1.9, w: 2.9, h: 4.5, valign: "top", margin: 0, isTextBox: true, objectName: "cashless insights" });
src(s, "Source: CBAR Table 4.5; author's calculations. Non-cash = POS + online (incl. P2P) + ATM/self-service payments.");
s.addNotes("Annual gains narrowed from ~12 pp (2022–23) to ~3 pp (2025). The transition is largely complete for card holders.");

// ================================================================ 6 Fintech
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Market analysis" });
s.addText("The cashless boom is mostly P2P, and card cash has stopped growing", { placeholder: "title" });
s.addText("Composition of domestic non-cash card value, % by channel", { placeholder: "body" });
const my = D.mix_years.map(String);
s.addChart(pres.charts.BAR, [
  { name: "POS (in-store)", labels: my, values: D.mix_pos }, { name: "E-com goods", labels: my, values: D.mix_goods },
  { name: "E-com services", labels: my, values: D.mix_serv }, { name: "Card-to-card P2P", labels: my, values: D.mix_p2p },
], { x: 0.6, y: 1.65, w: 7.6, h: 4.95, barDir: "bar", barGrouping: "percentStacked", ...axis, chartColors: [HEX.blue, HEX.violet, "C4B5FD", HEX.teal],
  showValue: true, dataLabelPosition: "ctr", dataLabelColor: "FFFFFF", dataLabelFormatCode: "0\"%\";;", catAxisOrientation: "maxMin", barGapWidthPct: 40,
  showLegend: true, legendPos: "t", valAxisHidden: true, valGridLine: { style: "none" }, objectName: "channel mix chart" });
[["–0.2%", "card cash withdrawals, Jan–Oct 2026 YoY (H4 p = 0.008)", HEX.amber], ["+12.5%", "cash in circulation (M0), Oct 2026 YoY: cash moves elsewhere", HEX.red], ["96.8%", "of e-banking operations are mobile; average ticket 187 → 82 AZN", HEX.teal]].forEach(([v, l, c], i) => {
  card(s, 8.6, 1.7 + i * 1.62, 4.1, 1.45, "fintech stat card " + i);
  stat(s, 8.85, 1.8 + i * 1.62, 3.7, v, l, c, "fintech stat " + i);
});
src(s, "Sources: CBAR Tables 4.5, 4.7; M0 from news reports of CBAR data (Trend, Oct 2026). E-money: 73% of 2026 spending is transfers.");
s.addNotes("P2P grew from 45% to 67% of non-cash value. In-store POS is only 13% of the mix even though its value doubled. That matters for anyone sizing merchant-payment revenue (R1).");

// ================================================================ 7 E-commerce
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Market analysis" });
s.addText("E-commerce is ~10x larger than official e-retail statistics suggest", { placeholder: "title" });
s.addText("Three different metrics, mln AZN, never interchanged", { placeholder: "body" });
const ey = D.er_years.map(String);
s.addChart(pres.charts.BAR, [
  { name: "Official e-retail (SSC)", labels: ey, values: D.er }, { name: "Card e-com: goods", labels: ey, values: D.goods }, { name: "Card e-com: services", labels: ey, values: D.serv },
], { x: 0.6, y: 1.65, w: 8.0, h: 4.95, barGrouping: "clustered", ...axis, chartColors: [HEX.amber, HEX.violet, "C4B5FD"], showValue: true,
  dataLabelPosition: "outEnd", dataLabelColor: HEX.navy, dataLabelFormatCode: "#,##0", showLegend: true, legendPos: "t", valAxisLabelFormatCode: "#,##0", barGapWidthPct: 60, objectName: "ecommerce gap chart" });
[["AZN 285 m", "official e-retail 2025: +72% real", HEX.violet], ["0.42%", "share of total retail trade", HEX.amber], ["+24.6%", "card e-commerce, Jan–Oct 2026 YoY", HEX.teal]].forEach(([v, l, c], i) => {
  card(s, 9.0, 1.7 + i * 1.62, 3.7, 1.45, "ecom stat card " + i);
  stat(s, 9.25, 1.8 + i * 1.62, 3.3, v, l, c, "ecom stat " + i);
});
src(s, "Sources: SSC Table 2.64; CBAR Table 4.5. Card e-commerce ≠ e-retail turnover ≠ marketplace GMV ≠ company revenue.");
s.addNotes("Official e-retail covers enterprise-reported online retail. Card data include omnichannel and foreign merchants and services such as bills. Penetration is low and growth accelerating, which supports R3 (Birmarket checkout credit).");

// ================================================================ 8 Stats
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Market analysis" });
s.addText("Statistical tests separate real shifts from noise", { placeholder: "title" });
s.addText("Growth rates and trend tests with autocorrelation-robust errors; associations only, never causal claims", { placeholder: "body" });
const tests = [
  ["H1", "Cashless share has increased", "Mann-Kendall τ = 0.94; Sen slope +8.7 pp/yr; p < 0.001 (n = 82 months)", "Supported", HEX.green],
  ["H2", "E-retail growth tracks card payment growth", "Spearman ρ = –0.25; p = 0.44 (n = 12 years); only |r| > 0.73 detectable", "Inconclusive", HEX.slate],
  ["H3", "Terminal growth tracks POS payment growth", "β = –0.82, HAC p = 0.007: network expansion came after the adoption surge", "Negative association", HEX.amber],
  ["H4", "Card cash growth slowed in 2026", "Mean YoY 8.1% → 0.5%; Mann-Whitney p = 0.008; Cohen's d = 0.87", "Supported", HEX.green],
];
tests.forEach(([id, h, r, v, c], i) => {
  const x = 0.6 + (i % 2) * 6.15, y = 1.75 + Math.floor(i / 2) * 2.45;
  card(s, x, y, 5.95, 2.25, "test card " + id);
  badge(s, x + 0.25, y + 0.25, id, HEX.navy, id);
  s.addText(h, { x: x + 0.9, y: y + 0.2, w: 4.85, h: 0.55, fontSize: 17, bold: true, color: HEX.navy, valign: "middle", margin: 0, isTextBox: true, objectName: id + " title" });
  s.addText(r, { x: x + 0.3, y: y + 0.85, w: 5.4, h: 0.8, fontSize: 14, color: HEX.slate, valign: "top", margin: 0, isTextBox: true, objectName: id + " result" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 0.3, y: y + 1.68, w: 2.6, h: 0.38, rectRadius: 0.19, fill: { color: c, transparency: 82 }, line: { color: c, width: 0.75 }, objectName: id + " verdict chip" });
  s.addText(v, { x: x + 0.3, y: y + 1.68, w: 2.6, h: 0.38, fontSize: 13, bold: true, color: HEX.navy, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: id + " verdict" });
});
src(s, "Forecast: no model beat the seasonal naive baseline on MAPE (8.7%), so the Holt-Winters forecast is used as a monitoring band only.");
s.addNotes("H2 is a power problem, not evidence of independence. H3's negative sign reflects timing: payments surged in 2021–23, terminals expanded in 2024–25.");

// ================================================================ 9 Benchmark
pres.addSection({ title: "Benchmarking" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Benchmarking" });
s.addText("Most connected, least banked: the widest inclusion gap among peers", { placeholder: "title" });
s.addText("Global Findex 2024 wave (% adults 15+) and internet use; competitor facts verified from public sources", { placeholder: "body" });
const ctry = ["Azerbaijan", "Georgia", "Türkiye", "Kazakhstan"];
s.addChart(pres.charts.BAR, [
  { name: "Internet users", labels: ctry, values: [90.4, 83.8, 87.3, 93.4] }, { name: "Account ownership", labels: ctry, values: [56.3, 78.8, 81.6, 87.0] },
  { name: "Debit card ownership", labels: ctry, values: [49.3, 64.5, 79.1, 67.7] },
], { x: 0.6, y: 1.65, w: 6.3, h: 4.95, barDir: "bar", barGrouping: "clustered", ...axis, chartColors: ["CBD5E1", HEX.blue, HEX.teal], showValue: true,
  dataLabelPosition: "outEnd", dataLabelColor: HEX.navy, dataLabelFormatCode: "0", valAxisMaxVal: 100, valAxisHidden: true, valGridLine: { style: "none" },
  showLegend: true, legendPos: "t", catAxisOrientation: "maxMin", barGapWidthPct: 50, objectName: "findex chart" });
const rows = [["Brand", "Role", "Public indicator (as reported)"],
  ["Birbank", "Bir: bank", "3.5 m users; 34.1% consumer-loan share"], ["Birmarket", "Bir: marketplace", ">2 m users at 2025 rebrand"],
  ["m10", "Bir: e-wallet", "E-money licence; PashaPay 4 m+ users"], ["ABB mobile", "Competitor", "2.6 m users (2025); 94.8% satisfaction"],
  ["Leobank", "Competitor", ">1.5 m customers; 93.9% satisfaction"]];
s.addTable(rows.map((r, i) => r.map(t => ({ text: t, options: { bold: i === 0, color: i === 0 ? "FFFFFF" : HEX.navy, fill: { color: i === 0 ? HEX.navy : (i % 2 ? "FFFFFF" : HEX.light) } } }))),
  { x: 7.2, y: 1.75, w: 5.5, colW: [1.35, 1.45, 2.7], fontSize: 12, rowH: 0.5, border: { type: "solid", color: HEX.grid, pt: 0.5 }, valign: "middle", objectName: "competitor table" });
s.addText("Azerbaijan gains ~4 pp of account ownership a year, as fast as Kazakhstan. Company figures are self-reported; no rankings invented.", { x: 7.2, y: 5.05, w: 5.5, h: 1.2, fontSize: 14, color: HEX.navy, margin: 0, valign: "top", isTextBox: true, objectName: "benchmark takeaway" });
src(s, "Sources: World Bank Global Findex 2025 / WDI; company websites, app stores and press (docs/competitive_intelligence.md).");
s.addNotes("Gap between internet use and account ownership: Azerbaijan 34 pp vs 5–6 pp for peers. Findex counts people; CBAR counts cards, so the two are never merged.");

// ================================================================ 10 Opportunities
pres.addSection({ title: "Strategy" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Strategy" });
s.addText("Six evidence-based opportunities for the Bir ecosystem", { placeholder: "title" });
s.addText("Hypotheses to validate with internal data; no revenue or market-share projections", { placeholder: "body" });
const recs = [
  ["R1", "P2P → merchant payments", "QR / request-to-pay for micro-sellers. Evidence: P2P = 67% of non-cash.", "Birbank · m10", "High", HEX.teal],
  ["R2", "Micro-merchant acquiring", "Acceptance + account + revenue-based credit. Evidence: entrepreneurs +21% CAGR.", "Birbank Biznes · MilliÖn", "High", HEX.blue],
  ["R3", "Online goods + BNPL", "Checkout credit and loyalty. Evidence: e-retail +72% real, 0.42% share.", "Birmarket · Birbank", "High", HEX.violet],
  ["R4", "Capture residual cash", "Cash-in bonus, digital salaries. Evidence: card cash flat, M0 +12.5%.", "m10 · MilliÖn", "Medium", HEX.amber],
  ["R5", "First accounts", "Phone-only onboarding. Evidence: 56% ownership vs 79–87% in peers.", "m10 → Birbank", "Medium", HEX.green],
  ["R6", "Monthly market pulse", "Watch-list with triggers. Evidence: 2026 turning points seen monthly.", "Ecosystem analytics", "Medium", HEX.slate],
];
recs.forEach(([id, t, d, b, p, c], i) => {
  const x = 0.6 + (i % 3) * 4.1, y = 1.75 + Math.floor(i / 3) * 2.45;
  card(s, x, y, 3.9, 2.25, "rec card " + id);
  badge(s, x + 0.22, y + 0.22, id, c, id);
  s.addText(t, { x: x + 0.82, y: y + 0.17, w: 2.95, h: 0.56, fontSize: 16, bold: true, color: HEX.navy, valign: "middle", margin: 0, isTextBox: true, objectName: id + " title" });
  s.addText(d, { x: x + 0.25, y: y + 0.82, w: 3.45, h: 0.9, fontSize: 13, color: HEX.slate, valign: "top", margin: 0, isTextBox: true, objectName: id + " body" });
  s.addText([{ text: b, options: { color: HEX.navy, bold: true } }, { text: "   ·   " + p + " priority", options: { color: p === "High" ? HEX.green : HEX.amber, bold: true } }],
    { x: x + 0.25, y: y + 1.78, w: 3.5, h: 0.32, fontSize: 12, margin: 0, isTextBox: true, objectName: id + " footer" });
});
src(s, "Priority = impact, feasibility, evidence strength, strategic relevance (author's scoring, shown in docs/strategic_recommendations.md).");
s.addNotes("Each recommendation has supporting evidence, mechanism, KPIs, risks and data needs in the documentation. R1 and R2 are the strongest because they combine strong market evidence with ecosystem integration.");

// ================================================================ 11 Market pulse
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Strategy" });
s.addText("Market pulse: growth is slowing; these KPIs show what comes next", { placeholder: "title" });
s.addText("Monthly card turnover, bn AZN, with Holt-Winters forecast and 80% band (monitoring band)", { placeholder: "body" });
const lab = [...D.f_hist_lab, ...D.f_lab];
const pad = (arr, before, after) => [...Array(before).fill(null), ...arr, ...Array(after).fill(null)];
s.addChart(pres.charts.LINE, [
  { name: "Actual", labels: lab, values: pad(D.f_hist, 0, D.f.length) },
  { name: "Forecast", labels: lab, values: pad(D.f, D.f_hist.length, 0) },
  { name: "80% low", labels: lab, values: pad(D.flo, D.f_hist.length, 0) },
  { name: "80% high", labels: lab, values: pad(D.fhi, D.f_hist.length, 0) },
], { x: 0.6, y: 1.65, w: 7.2, h: 4.95, ...axis, chartColors: [HEX.navy, HEX.blue, "93C5FD", "93C5FD"], lineSize: 2.5, lineDataSymbol: "none",
  showLegend: true, legendPos: "t", valAxisMinVal: 8, catAxisLabelFrequency: 4, objectName: "forecast chart" });
const kp = [["Indicator", "Oct 2026 YoY", "Trigger", "Status"],
  ["Card turnover", "–0.2%", "< 0% for 2 months", "Watch"], ["Cash withdrawals", "–3.7%", "< 0% for 3 months", "Review"],
  ["POS payments", "+9.1%", "< 5%", "On track"], ["Card e-commerce", "+30.1%", "< 10%", "On track"],
  ["Mobile banking value", "+1.6%", "< 5%", "Review"], ["POS terminals (est.)", "–22.4%", "–10% vs Dec", "Review"]];
s.addTable(kp.map((r, i) => r.map((t, j) => ({ text: t, options: { bold: i === 0 || j === 3, align: j === 0 ? "left" : "center",
  color: i === 0 ? "FFFFFF" : (j === 3 ? (t === "On track" ? "047857" : "B45309") : HEX.navy), fill: { color: i === 0 ? HEX.navy : (i % 2 ? "FFFFFF" : HEX.light) } } }))),
  { x: 8.1, y: 1.75, w: 4.6, colW: [1.6, 1.0, 1.2, 0.8], fontSize: 11, rowH: 0.52, border: { type: "solid", color: HEX.grid, pt: 0.5 }, valign: "middle", objectName: "kpi watch table" });
s.addText("Status always shown as text, not colour alone. Refresh: python scripts/update_market_data.py after each CBAR release.", { x: 8.1, y: 5.6, w: 4.6, h: 0.9, fontSize: 12, color: HEX.slate, margin: 0, valign: "top", isTextBox: true, objectName: "pulse note" });
src(s, "Source: CBAR Tables 4.5–4.7 to Oct 2026; author's forecast. November 2026 central estimate AZN 13.2 bn (80% band 12.2–14.3 bn).");
s.addNotes("The forecast did not beat the seasonal naive baseline in back-testing, so it is a monitoring band. Three of six watch-list KPIs trigger a review this month.");

// ================================================================ 12 Conclusion
pres.addSection({ title: "Conclusion" });
s = pres.addSlide({ masterName: "CLOSING_DARK", sectionTitle: "Conclusion" });
s.addText("The next stage: from paying digitally to transacting in the ecosystem", { placeholder: "title" });
const concl = [["1", "Cashless is achieved for card holders", "68% non-cash; growth now maturing (+7% YTD)", HEX.teal],
  ["2", "Value shifts to commerce and merchants", "Convert P2P, serve micro-business, grow online goods", HEX.blue],
  ["3", "Headroom remains in inclusion and cash", "44% of adults unbanked; M0 still +12.5%", HEX.violet]];
concl.forEach(([n, h, d, c], i) => {
  const x = 0.7 + i * 4.1;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.9, w: 3.85, h: 2.7, rectRadius: 0.12, fill: { color: "1E293B" }, line: { color: "334155", width: 0.75 }, objectName: "conclusion card " + n });
  badge(s, x + 0.3, 2.15, n, c, "conclusion " + n);
  s.addText(h, { x: x + 0.3, y: 2.8, w: 3.3, h: 0.9, fontSize: 19, bold: true, color: "FFFFFF", margin: 0, valign: "top", isTextBox: true, objectName: "conclusion head " + n });
  s.addText(d, { x: x + 0.3, y: 3.7, w: 3.3, h: 0.8, fontSize: 14, color: "CBD5E1", margin: 0, valign: "top", isTextBox: true, objectName: "conclusion text " + n });
});
s.addText("Next steps", { x: 0.7, y: 5.0, w: 4, h: 0.45, fontSize: 18, bold: true, color: HEX.teal, margin: 0, isTextBox: true, objectName: "next steps head" });
s.addText([
  { text: "Validate R1–R2 with internal transfer and merchant data", options: { bullet: true, breakLine: true } },
  { text: "Verify the 2026 POS-network contraction with CBAR methodology notes", options: { bullet: true, breakLine: true } },
  { text: "Adopt the monthly Market Pulse and watch-list", options: { bullet: true } },
], { x: 0.7, y: 5.45, w: 11.8, h: 1.3, fontSize: 15, color: "E2E8F0", paraSpaceAfter: 4, margin: 0, valign: "top", isTextBox: true, objectName: "next steps" });
s.addNotes("Close on the decision ask: which recommendations to validate first with internal data. All findings are reproducible from the repository.");

pres.writeFile({ fileName: OUT }).then(async () => { await applyTheme(OUT, THEME); console.log("deck written"); });
