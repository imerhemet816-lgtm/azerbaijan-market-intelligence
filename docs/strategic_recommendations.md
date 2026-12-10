# Strategic Business Recommendations

> **Scope.** These are evidence-based *hypotheses for discussion*. They come from national public statistics,
> not from Bir's internal data. Observed market trends (left column of each card) are kept separate from
> proposed company-level initiatives. No revenue, ROI, conversion or market-share projections are made.
> All figures are verified in `data/processed/` and `sql/query_results/`.

## Prioritisation

Each recommendation is scored 1–5 on impact, feasibility, strength of evidence and strategic relevance.
Priority = the average score, rounded.

| # | Recommendation | Lead brand(s) | Impact | Feasibility | Evidence | Relevance | Priority |
|---|---|---|---|---|---|---|---|
| R1 | Convert P2P transfer flows into merchant payments | Birbank, m10 | 5 | 4 | 5 | 5 | **High** |
| R2 | Micro-merchant acquiring and entrepreneur banking | Birbank Biznes, MilliÖn | 5 | 4 | 4 | 5 | **High** |
| R3 | Online goods growth through Birmarket credit/BNPL | Birmarket, Birbank | 4 | 4 | 3 | 5 | **High** |
| R4 | Capture the residual cash economy at the margin | m10, MilliÖn | 4 | 3 | 4 | 4 | Medium |
| R5 | First accounts for the unbanked 44% of adults | Birbank, m10 | 5 | 3 | 4 | 4 | Medium |
| R6 | Institutionalise a monthly market-intelligence cadence | Ecosystem analytics | 3 | 5 | 5 | 4 | Medium |

*The scores are the author's judgement and are shown so they can be challenged. They are not model outputs.*

---

## R1 · Convert P2P transfer flows into merchant payments

| Field | Content |
|---|---|
| **Supporting evidence** | Card-to-card transfers grew from 44.6% (2022) to **66.6% (2025)** of domestic non-cash card value (AZN 66.0 bn). In-store POS fell to 12.8% of non-cash value. E-money spending is 73% transfers (Jan–Oct 2026). Many small payments to individuals and micro-sellers are probably made as P2P transfers rather than merchant payments. *This is an inference, not directly measured.* |
| **Business problem / opportunity** | P2P flows generate little merchant-fee revenue and no merchant data. Turning even part of them into identified merchant payments would create acquiring revenue, merchant relationships and richer data for credit scoring. |
| **Proposed initiative** | "Pay a business" flows in Birbank and m10: QR / request-to-pay links for sole traders. Add a prompt when a user repeatedly sends money to the same recipient ("Is this a business? Invite them to accept payments"). Offer the merchant instant settlement to a Birbank Biznes account. |
| **Customer segment** | Micro-sellers and individual entrepreneurs (1.03 million entrepreneur customers in Dec 2025); urban consumers who already use P2P. |
| **Business mechanism** | Shift from free transfers to merchant transactions with an MDR or subscription fee. Bir Bonus gives payers a reason to choose merchant payment over P2P. |
| **Strategic value** | Strengthens the ecosystem flywheel (payer, merchant, lending) and differentiates against bank apps competing on transfers. |
| **KPIs** | Share of P2P value (CBAR, market-level); internal: payers' merchant-to-P2P ratio, active QR merchants, repeat-recipient conversion rate. |
| **Implementation considerations** | Regulation of P2P vs merchant classification (CBAR), tax-registration requirements for micro-sellers, UX that does not penalise genuine P2P. |
| **Risks** | Users may move back to P2P if fees are passed on; merchants may resist visibility to tax authorities. |
| **Additional information required** | Internal transfer graph analysis (recipient concentration), merchant-category data, CBAR rules on P2P commercial use. |
| **Limitations** | National data cannot separate commercial from personal P2P. |

## R2 · Micro-merchant acquiring and entrepreneur banking

| Field | Content |
|---|---|
| **Supporting evidence** | Individual-entrepreneur customers grew at a **21.3% CAGR** (2019–2025), against 11.5% for individuals and 5.8% for legal entities. The derived POS network peaked at about 186k terminals (early 2026) and then **contracted ~26% to ~135k by Oct 2026**, while operations per POS hit a record 777 per month (Sep 2026). Bir reports doubling its QR merchant network from 20k to 40k points in 2025 (company-reported). |
| **Opportunity** | A growing micro-business base plus a shrinking, consolidating terminal fleet creates room for low-cost acceptance (QR, SoftPOS) bundled with business accounts and working-capital credit. |
| **Proposed initiative** | Birbank Biznes "starter kit": free QR/SoftPOS acceptance, a same-day settlement account, a cash-flow dashboard and revenue-based micro-loans scored on acceptance data. MilliÖn terminals act as cash-in points for merchants who still handle cash. |
| **Customer segment** | Individual entrepreneurs, market traders, service micro-businesses. |
| **Mechanism** | Acceptance fees, deposit balances, lending on transaction data. |
| **KPIs** | Entrepreneur customer growth (CBAR 4.7); POS density and ops per terminal (CBAR 4.6); internal: active acceptance merchants, merchant TPV, loan uptake. |
| **Implementation** | Onboarding with digital KYC, simplified tax registration links, partnerships with marketplaces. |
| **Risks** | Credit risk in thin-file businesses; pricing competition from other banks' QR schemes. |
| **Additional info required** | Why the POS count fell in 2026 (reclassification vs real closures), merchant churn data. |
| **Limitations** | POS counts are derived from CBAR ratios, not official counts. |

## R3 · Online goods growth through Birmarket credit and BNPL

| Field | Content |
|---|---|
| **Supporting evidence** | Official e-retail grew **+72% in real terms in 2025** (AZN 284.9 mln), but it is still only **0.42%** of retail trade. Card payments for goods online were AZN 2.84 bn (2025, +14.8%), about 10 times official e-retail, which shows a much larger online goods market than the official series suggests. Card e-commerce overall grew +24.6% YoY in Jan–Oct 2026. |
| **Opportunity** | Low penetration plus accelerating growth: online goods remain a small share of a large retail market (≈AZN 68 bn derived estimate). |
| **Proposed initiative** | Embed Birbank instalments/BNPL at Birmarket checkout. Use Bir Bonus to cross-sell from Birbank card spenders to Birmarket. Plan categories around December peaks (seasonal index 128 vs 75 in January). |
| **Segment** | Card-active consumers who shop online for services but not goods. Services are 86% of card e-commerce value. |
| **Mechanism** | Marketplace take rate, credit income and loyalty-driven retention. |
| **KPIs** | Official e-retail share (SSC annual); card e-com goods value and YoY (CBAR monthly); internal: Birmarket GMV, BNPL attach rate, cross-app users. |
| **Risks** | Consumer over-indebtedness; competition from cross-border marketplaces; logistics cost. |
| **Additional info required** | Birmarket GMV and category mix; definitions behind SSC e-retail coverage. |
| **Limitations** | Card e-commerce ≠ marketplace GMV ≠ company revenue (never interchanged in this project). |

## R4 · Capture the residual cash economy at the margin

| Field | Content |
|---|---|
| **Evidence** | Card cash withdrawals were **flat (-0.2% YoY) in Jan–Oct 2026**: H4 test p = 0.008, Cohen's d = 0.87. Over the same period, cash outside banks (M0) grew about **12.5% YoY to AZN 19.2 bn** (Oct 2026, secondary reports of CBAR data). The average ATM withdrawal rose from 214 to 264 AZN (Jan 2024 to Oct 2026), so people make fewer but larger withdrawals. |
| **Interpretation** | Cash demand is not disappearing. It is moving away from card withdrawals, possibly into hoarding or salary-in-cash channels (hypothesis). |
| **Initiative** | m10 cash-in at MilliÖn terminals with an instant bonus for depositing cash. Digital salary products for SMEs. Savings products (e.g. Birbank daily-interest savings) positioned against cash holding. |
| **KPIs** | Card cash YoY, M0 YoY, average withdrawal size; internal: cash-in volumes, salary-account adoption. |
| **Risks** | Cash preference is structural (trust, informality); incentives may attract only already-digital users. |
| **Additional info** | M0 breakdown and primary CBAR monetary file (download blocked in this environment). |

## R5 · First accounts for the unbanked 44% of adults

| Field | Content |
|---|---|
| **Evidence** | Account ownership is **56.3%** (Findex 2024) against 78.8–87.0% in Georgia, Kazakhstan and Türkiye, while internet use is 90.4%. That is a **34 pp connectivity-to-account gap**, compared with 5–6 pp for peers. Azerbaijan is closing the gap at about 4 pp a year. |
| **Initiative** | Zero-fee, phone-only e-wallet onboarding (m10) with an upgrade path to a Birbank account. Target groups with lower ownership (women: 46.2% per Findex as reported by secondary sources). |
| **KPIs** | Findex account ownership (survey waves); CBAR individual customers; internal: new-to-bank share of onboarding. |
| **Risks** | Survey vs administrative data differ (cards and customer records are not people). KYC friction. |
| **Limitations** | Findex is a survey with sampling error. Gender split comes from a secondary source and was not verified through the API. |

## R6 · Institutionalise a monthly market-intelligence cadence

| Field | Content |
|---|---|
| **Evidence** | The CBAR releases monthly data with a lag of about 1–2 months. Several turning points in 2026 (cash plateau, POS contraction, services e-com rebound) would show up only in a monthly review. |
| **Initiative** | Adopt the Market Pulse (`reports/market_pulse_report.pdf`), the update script (`scripts/update_market_data.py`) and the watch-list thresholds in [`market_monitoring.md`](market_monitoring.md). |
| **KPIs** | Time from CBAR release to internal brief; number of triggered reviews acted on. |
