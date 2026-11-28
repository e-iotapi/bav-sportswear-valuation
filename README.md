# Valuing the Race: adidas, PUMA and On

A fundamental valuation of three listed sportswear companies:
- **adidas AG** (Xetra: ADS)
- **PUMA SE** (Xetra: PUM)
- **On Holding AG** (NYSE: ONON)

This document explains *how the analysis was done*: the companies chosen, how the accounts were read and adjusted, how the model is built, and how each value was reached. It covers the finance only, not the software.

**Valuation date:** 25 November 2026, using closing prices of 24 November 2026.
**Analysis window:** FY2021–FY2025 actuals, plus the 2026 half-year and Q3 interim results.

**The results:** [valuation workbook](model/BAV_Sportswear_Model.xlsx) · [report](deliverables/BAV_Sportswear_Valuation_Report.docx) · [slide deck](deliverables/slides/Valuing_the_Race.pptx) · [charts](deliverables/charts/png/). New to the workbook? Start with [How to read the Excel model](#14-how-to-read-the-excel-model).

---

## 1. Why these three companies

- **Comparable periods.** All three report under IFRS with a January–December financial year, so every year lines up. Nike (May year-end) and Lululemon (around 1 February) were left out of the core set for this reason. They still appear in the peer group (section 8).
- **Five years of listed history.** On listed in September 2021, which fixes the start of the window at FY2021.
- **Three different stories in one industry:**
  - adidas, a large incumbent recovering from the Yeezy write-off
  - PUMA, a mid-sized brand in a declared reset
  - On, a young, fast-growing premium running brand

## 2. Ground rules for the numbers

- **Every number traces to a source.** Each figure used anywhere sits in a single fact ledger, [data/facts.csv](data/facts.csv), with the document and page it came from: annual reports, the 20-F, interim reports, IR releases and market data. Nothing is estimated where a reported figure exists. Where something could not be found, it is marked "not found" rather than guessed. Every document is listed, with its link, in the [source register](data/SOURCES.md). The ledger's `source_id` column points to an entry there, and the `page` column gives the page.
- **Restatements:** the latest restated figure is used, and the original is kept alongside for reference. Example: PUMA's FY2024 was restated for the discontinued PUMA United business.
- **Non-IFRS measures** (adjusted EBIT, EBITDA, currency-neutral growth) are always shown next to their IFRS equivalent.
- **Currency:**
  - Each company is analysed in its own reporting currency: EUR for adidas and PUMA, CHF for On.
  - For side-by-side comparison, On is converted to EUR. The P&L and cash flow use the ECB annual average rate, and the balance sheet uses the year-end rate.
  - On's share price is in USD, so its CHF value per share is converted to USD at the valuation-date rate before it is compared with the price.
- **Every judgement call is logged** in the [decision log](memory/DECISIONS.md) (D-001 onwards) with its date, reasoning and what it affects: WACC inputs, margin anchors, peer choices and so on. Superseded decisions are kept, so the reasoning can be followed.

## 3. Industry and strategy analysis

The strategy work sets up the forecast. It explains *why* margins and growth should move the way the model assumes.

Working notes: [industry and competitor analysis](findings/market_ir/industry.md), management narratives ([adidas](findings/market_ir/narrative_adidas.md), [PUMA](findings/market_ir/narrative_puma.md), [On](findings/market_ir/narrative_on.md)) and the [evidence pack, section 1](findings/SYNTHESIS.md#1-industry-and-strategy-module-2).

- **Porter's five forces** were scored for branded sportswear as a whole, from 1 (low pressure) to 5 (high):
  - Rivalry scored **5**: Nike, ASICS, HOKA and ANTA chase the same running and lifestyle shelf.
  - Buyer power, supplier power, threat of entry and substitutes each scored **3**.
  - Production is outsourced, so the margin is earned by the brand, not the factory.
  - Exposure differs by firm: PUMA leans hardest on wholesale buyers, and On relies on a few suppliers.
- **PESTLE:** one line per factor and company. The dominant themes are US tariffs (and the later refunds), currency, and brand heat.
- **SWOT:** one cue per cell per company, drawn from the filings and management commentary.
- **SPACE matrix:**
  - adidas and On plot at (2, 1), in the aggressive quadrant.
  - PUMA plots at (0, −2), in the defensive quadrant, held down by its balance sheet and brand gap.
  - The scores are explicit analyst judgements and are labelled as such.
- **Management guidance and market view:**
  - 2026 guidance was tracked against delivery: [adidas](findings/market_ir/guidance_adidas.md), [PUMA](findings/market_ir/guidance_puma.md), [On](findings/market_ir/guidance_on.md).
  - [Analyst consensus](findings/market_ir/consensus.md) was used to anchor the first forecast years.
  - Online sentiment evidence ([adidas](findings/sentiment/adidas.md), [PUMA](findings/sentiment/puma.md), [On](findings/sentiment/on.md)) was gathered as supporting colour only.

## 4. Accounting analysis: making the numbers comparable

Before any ratio is computed, each company's reported profit is **recast** to show the recurring business. In the workbook this is the **Recast** tab. The note-by-note reading of each annual report is in the accounting summaries ([adidas](findings/filings/adidas_accounting_summary.md), [PUMA](findings/filings/puma_accounting_summary.md), [On](findings/filings/on_accounting_summary.md)), with one file per company and year in [findings/filings](findings/filings/), for example [adidas FY2025](findings/filings/adidas_FY2025.md).

| Adjustment | adidas | PUMA | On |
|---|---|---|---|
| One-off items removed from EBIT | FY22 one-off costs (+€350m); FY23 one-offs (+€340m) and Yeezy profit (−€300m); FY24 Yeezy profit (−€200m) | FY25 one-time effects (+€191.6m) | FY21 IPO costs (+CHF 7.2m) |
| 2026 one-offs removed | US tariff refund (−€200m) | One-time costs (+€35.5m), tariff refund (−€29.8m) | Tariff refund (−CHF 52.6m) |
| FY25 adjusted EBIT | €2,056m | −€165.6m | CHF 377.0m |

- **Leases are treated as debt.** All three report under IFRS 16. Lease liabilities are added to net debt and to the debt used in the WACC.
  - In the cash-flow forecast, lease repayments are deducted. This stops the depreciation add-back from flattering free cash flow.
- **Net debt** is defined the same way for all three: borrowings less cash and short-term investments, shown both with and without leases.
  - FY25 net debt including leases: adidas €3,937m, PUMA €2,292m, and On a net cash position of CHF 498m.
- **Sponsorship commitments** (adidas €7.9bn, PUMA €2.7bn, On CHF 113m) are shown as a memo but not capitalised. They are executory contracts, and capitalising them would double-count future marketing costs already in the forecast.
- **Not stripped out** because it could not be cleanly separated: other restructuring, any Yeezy profit in FY22 (not disclosed), and On's share-based pay and FX results.
- An accounting-quality review per company looked at revenue recognition, inventory provisions, impairments, accruals and cash conversion, all with note references.

## 5. Financial analysis

All ratios are computed on the recast figures, mostly on average balances, for FY2021–FY2025. They are in the **Ratios** tab, with EUR side-by-side figures in **Compare_EUR**. Definitions are in the [ratio notes](findings/model/ratio_notes.md), and the tables in the [evidence pack, section 3](findings/SYNTHESIS.md#3-financial-analysis-module-5).

- **Growth:** revenue indexed to FY21 = 100. By FY25, On reached 416 in CHF (480 in EUR), a 42.8% compound annual rate. adidas reached 117 (4.0% a year), and PUMA 107, after shrinking 13.1% in FY25.
- **Margins:**
  - FY25 gross margin: On 62.8%, adidas 51.6%, PUMA 45.0%.
  - Recast EBIT margin: On 12.5%, adidas 8.3% (up from 1.4% in FY23), PUMA −2.3%.
- **Five-step DuPont** (tax burden × interest burden × EBIT margin × asset turnover × equity multiplier). It ties exactly to the three-step version.
  - FY25 ROE: adidas **23.1%**, driven by a 3.41× equity multiplier (leverage). On **13.5%**, driven by margin with little leverage. PUMA **−26.8%**.
- **Returns against the cost of capital:** ROIC is compared with each company's WACC every year.
  - On earns far above its hurdle: 30.7% ROIC in FY25.
  - adidas moved back above its WACC: 16.0% ROIC in FY25.
  - PUMA fell below it: −2.9% ROIC in FY25.
- **Economic value added:** EVA = NOPAT − WACC × opening invested capital. On is converted to EUR at the annual average rate for comparison.
  - FY25: adidas about €897m, On CHF 264m, PUMA about −€423m.
- **Working capital:** inventory, receivable and payable days, and the cash conversion cycle.
  - FY25 cycle: adidas 128 days, On 123 days, PUMA 117 days.
  - PUMA's cycle nearly doubled from 64 days in FY24, because payable days collapsed.
- **Leverage and liquidity:**
  - Net debt (including leases) to adjusted EBITDA in FY25: PUMA **7.4×**, adidas 1.2×. On holds net cash.
  - Interest cover was also checked.
- **Cash flow:** free cash flow after leases (FY25): On positive at about €225m, adidas about −€369m, PUMA about −€773m. Cash conversion (operating cash flow / net income) was also checked.

## 6. Forecast

The model forecasts a **Q4-2026 stub, then 2027E–2030E**. Every driver below is on the **Assumptions** tab, with its source next to it. The valuation base is the latest balance sheet (30 September 2026).

1. **2026E–2027E** are anchored on company guidance and analyst consensus, with the 2026 one-offs stripped out.
2. **2028E–2030E**: the EBIT margin glides in a straight line to a documented **steady-state anchor** for 2030E, chosen in this order:
   1. the company's own published medium-term target. On's Investor Day target of 22%+ adjusted EBITDA by 2029, converted to EBIT, gives **17.8%**.
   2. otherwise, the FY2025 recast margin: adidas **8.3%**.
   3. for a company in a declared reset, its pre-reset FY2021–24 average: PUMA **7.4%**.
3. **Revenue growth** glides from the 2027E rate to terminal growth.
4. **Reinvestment** (capex, depreciation, leases and working capital) is set as a percentage of sales from recent history (FY23–25 averages).
5. **Terminal growth:** 2.0% for adidas and PUMA (EUR) and 1.0% for On (CHF), the latter bracketed by Swiss long-run inflation.
   - The terminal value uses the value-driver formula NOPAT × (1 − g / RONIC) / (WACC − g), so growth is only worth what it costs to fund.

Every forecast driver is a labelled input, with its source or reasoning recorded.

## 7. Cost of capital

WACC follows the course method: Module 6, summarised in the [course method notes](references/syllabus_report.md). Workbook tab: **CostOfCapital**. Market inputs come from [macro inputs](data/processed/macro_inputs.csv), [weekly prices](data/processed/prices_weekly_2y.csv), [peer weekly prices](data/processed/prices_weekly_2y_peers.csv), [peer data](data/processed/peers_2026-11-24.csv) and [peer tax rates](data/processed/peer_tax_rates.csv). The reasoning is in decisions D-068 to D-072 of the [decision log](memory/DECISIONS.md).

| | adidas | PUMA | On |
|---|---|---|---|
| Risk-free rate (10-year government, currency of the cash flows) | 3.33% (Bund) | 3.33% (Bund) | 0.53% (Swiss) |
| Equity risk premium (Damodaran implied, November 2026) | 3.79% | 3.79% | 3.79% |
| Beta: bottom-up, relevered | 1.17 | 1.24 | 1.06 |
| Cost of equity (CAPM: rf + β × ERP) | 7.76% | 8.04% | 4.54% |
| Pre-tax cost of debt: rate actually paid | 3.95% | 5.57% | 4.95% |
| Tax rate | 25% | 27% | 20% |
| Target debt weight | 14.7% | 21.5% | 2.8% |
| **WACC** | **7.06%** | **7.18%** | **4.53%** |

- **Beta (bottom-up):**
  1. Two-year weekly return regressions were run for nine firms: the three subjects plus Nike, ASICS, Deckers, Lululemon, Amer Sports and Anta. Each is regressed against its home index: DAX, S&P 500, Nikkei 225 or Hang Seng.
  2. Each beta is **unlevered** at the firm's own debt-to-equity and tax rate: βU = βL / [1 + (1 − t) D/E].
  3. The nine unlevered betas are averaged, giving 1.04.
  4. The average is **relevered** at each subject's target debt-to-equity.
  - Raw regression betas (1.27 / 1.57 / 1.39) are kept for comparison only. They had low R² and reflect each firm's own recent leverage.
- **Cost of debt:** FY25 interest paid divided by average FY24–25 debt plus leases. This is the rate the company actually pays, not a judgemental spread.
- **Capital structure:** a **target** weight, the average of the five FY21–25 year-end market-value weights, with debt measured **gross** (borrowings plus leases, cash not netted).
  - This avoids PUMA's trough share price inflating its debt weight.
  - On gets a small, lease-driven debt weight.
- **On is valued entirely in CHF.** It uses CHF cash flows, a CHF risk-free rate and CHF terminal growth, so the currency of the cash flows matches the discount rate. The result is converted to USD at the end.
- **Cross-check:** the model WACC is compared with the discount rates adidas and PUMA use in their own impairment tests. Both sit about 2 points higher (11.85% pre-tax for adidas and 9.25% for PUMA), so the DCF values should be read as upper estimates.

## 8. Valuation

### Discounted cash flow (main method)
Workbook tabs: **DCF** (base case), **Scenarios**, **Sensitivity** and **AnchorSens**.

- **Free cash flow to the firm** = NOPAT − net capital expenditure − change in working capital − lease repayments, discounted at WACC.
- **Terminal value** is a 50/50 blend:
  - a Gordon growth value (value-driver form)
  - an exit EV/EBITDA multiple at the peer median
- **Enterprise value to equity:** deduct net debt, lease liabilities, pensions and minority interests (book value at 30 September 2026), then divide by shares outstanding.
  - On has two share classes. Class B shares carry one tenth of Class A's economic rights, and the share count reflects that.
- **Three scenarios**, weighted 25% / 50% / 25%:
  - downside: growth −2.5 pp, margin −2 pp, terminal growth −0.5 pp
  - base case
  - upside: growth +2.0 pp, margin +2 pp, terminal growth +0.5 pp

| Value per share | adidas (EUR) | PUMA (EUR) | On (USD) |
|---|---|---|---|
| Downside | 104.15 | 11.49 | 40.62 |
| Base | 153.43 | 24.33 | 52.08 |
| Upside | 208.59 | 38.78 | 66.13 |
| **Scenario-weighted DCF** | **154.90** | **24.73** | **52.73** |
| Terminal value share of EV (base) | 79% | 92% | 90% |

- **Sensitivity:** each value is re-run over a grid of WACC (±0.5 pp steps) against terminal growth, and of margin (±1 pp) against WACC. The tables show which assumptions the conclusion depends on.

### Relative valuation (cross-check)
Workbook tab: **Relative**. Peer inputs: [peers_2026-11-24.csv](data/processed/peers_2026-11-24.csv).

- **Peer set:** Nike, ASICS, Deckers, Lululemon, Amer Sports and Anta, on trailing multiples. The peer medians are 9.2× EV/EBITDA and 14.5× P/E.
- These are applied to each subject's 2026E EBITDA and earnings. For comparability, EBITDA is taken *after* lease costs and enterprise value excludes leases.
- Where a subject's multiple is not meaningful, the next one in a fixed order is used. PUMA's 2026E earnings are a trough, so it falls back to 2027E EV/EBITDA.
- **Implied values:** adidas €133.53, PUMA €11.74, On $22.24.
- Peers value all three below price, mainly because the peer set grows more slowly and reports under mixed accounting rules.

### Football field
See the [football field chart](deliverables/charts/png/fig11.png) and the Summary tab's football-field block.
All methods are shown side by side against the share price: Gordon, exit multiple, scenarios, peer multiples and the two-year trading range.

## 9. Final value

The **final value is the scenario-weighted DCF** (decision D-073). It is on the **Summary** tab, row 16, with the gap to price in row 53. Peer multiples are reported as a cross-check and are not averaged in. No buy/sell rating is given.

| | Share price (24 Nov 2026) | Final value (DCF) | Gap to price | Peer cross-check |
|---|---|---|---|---|
| adidas | €168.15 | €154.90 | −7.9% | €133.53 |
| PUMA | €23.05 | €24.73 | +7.3% | €11.74 |
| On | $31.48 | $52.73 | +67.5% | $22.24 |

- **adidas:** the recovery is real, but the price already sits above the DCF. Only a WACC near 6.6% with growth of 2.5% or more reaches the price.
- **PUMA:** the DCF depends almost entirely on the margin recovering to its pre-reset level, which accounts for 92% of value in the terminal. Its peer value is far lower, and leverage is the key risk.
- **On:** the highest-quality business of the three, worth more than its price on a DCF basis. However, the value is sensitive to its very low CHF discount rate, and its peer value is below price.

## 10. How the method evolved

The model was reviewed several times, and the main changes are recorded in the decision log. Changes made during review:

- **On moved from USD to CHF discounting**, so the cash flows and the discount rate share one currency.
- **WACC weights:** spot market weights were replaced by a five-year **target** structure.
- **Margin anchors:** each company's own medium-term target replaced a mechanical historical average.
- **Peer set:** widened from four to six peers.
- **Beta:**
  1. first Blume-adjusted
  2. then the raw regression beta
  3. finally the **bottom-up beta**, following the course method
- **Cost of debt:** changed from a risk-free rate plus a judgemental spread to the **interest rate actually paid**.
- **Debt for capital structure:** changed from net to **gross** debt including leases, following the course's adjusted-debt definition.
- **Final value:** a fixed 70/30 DCF/peer blend with buy/sell thresholds was dropped. The final value is now the DCF alone, with peers as a cross-check.
- **Reverse DCF and Blume beta:** dropped from the final deliverables.

## 11. Checks

- **152 automated checks**, all passing:
  - balance sheets balance
  - cash flows reconcile
  - segment splits sum to totals
  - WACC weights sum to one
  - WACC exceeds terminal growth by a safe margin
  - every beta regression uses the full sample
  - every sensitivity grid's centre cell matches the base DCF
- These are on the **Checks** tab: each row shows the check, its value, the target and TRUE/FALSE.
- **Independent verification:** facts were re-traced to their source pages, and the model inputs and formulas were audited, after each phase. See the [verification reports](findings/verification/), for example the [final re-check](findings/verification/phase5_recheck_2026-11-26.md).

## 12. Limitations

- Model WACCs sit about 2 points below adidas's and PUMA's own impairment-test rates, so the DCF values lean high.
- Terminal value is 79–92% of enterprise value, so long-run margin and growth assumptions dominate.
- Peer multiples are trailing, not forward (public forward consensus was not available), and the peers mix US GAAP and IFRS.
- Peer betas use each firm's latest effective tax rate in place of a marginal rate. With low peer leverage, the effect is small.
- Strategy scores (Porter, SPACE) are analyst judgements.
- On's Swiss risk-free rate is a near-date quote, cross-checked against the central bank's latest monthly figure.

## 13. Where to find things

| What | Where |
|---|---|
| Valuation workbook: inputs, recast, ratios, cost of capital, DCF, scenarios, sensitivity, peers, summary, checks | [BAV_Sportswear_Model.xlsx](model/BAV_Sportswear_Model.xlsx) |
| Report (20 pages maximum) | [BAV_Sportswear_Valuation_Report.docx](deliverables/BAV_Sportswear_Valuation_Report.docx) |
| Slide deck | [Valuing_the_Race.pptx](deliverables/slides/Valuing_the_Race.pptx) |
| Charts used in the report and deck | [deliverables/charts/png](deliverables/charts/png/) |
| Every number with its source and page | [data/facts.csv](data/facts.csv) |
| Every source document, with its link | [data/SOURCES.md](data/SOURCES.md) |
| Market data used (prices, FX, rates, peers) | [data/processed](data/processed/) |
| Every judgement call and its reasoning | [memory/DECISIONS.md](memory/DECISIONS.md) |
| Evidence pack by topic | [findings/SYNTHESIS.md](findings/SYNTHESIS.md) |
| Annual-report notes per company and year | [findings/filings](findings/filings/) |
| Strategy, guidance, consensus and narrative notes | [findings/market_ir](findings/market_ir/) |
| Independent verification reports | [findings/verification](findings/verification/) |
| Course method notes | [references/syllabus_report.md](references/syllabus_report.md) |

## 14. How to read the Excel model

Open [BAV_Sportswear_Model.xlsx](model/BAV_Sportswear_Model.xlsx). The tabs run in the order the analysis does, so each tab reads from the ones before it. Blue numbers are hard inputs taken from a source; black numbers are formulas. Most rows carry a source or decision reference in their last column.

| Tab | What it holds | How to use it |
|---|---|---|
| **Contents** | A map of every tab | Start here |
| **Summary** | The answer: price, WACC, beta, DCF values (Gordon, exit, base, scenario-weighted), peer values, the final value (row 16), the gap to price (row 53), and the football-field ranges | Read this first. Columns B, C and D are adidas, PUMA and On. On's values per share are in USD. |
| **Assumptions** | Every forecast and valuation driver: guidance, growth and margin paths, margin anchors, terminal growth, scenario shifts, sensitivity steps | Change a driver here to see its effect everywhere |
| **Inputs** | FY2021–FY2025 and 2026 interim financial statements for each company, exactly as reported | Each value comes from [data/facts.csv](data/facts.csv), with the source shown |
| **MarketData** | Share prices, share counts, FX rates, risk-free rates, ERP and the peer table | The market side of the inputs |
| **Prices** | Two years of weekly prices and returns for the three companies, six peers and their indices | The data behind every beta regression |
| **Recast** | Reported to recurring profit: one-offs removed, adjusted EBIT and EBITDA, net debt with and without leases | Section 4 of this README |
| **Ratios** | Growth, margins, five-step DuPont, ROIC and ROCE, working capital days, leverage, cash flow, EVA | Section 5 |
| **Compare_EUR** | The three companies side by side in EUR, plus revenue indices | For cross-company charts |
| **CostOfCapital** | Risk-free rate, ERP, bottom-up beta (unlever, average, relever), cost of equity, cost of debt, target weights, WACC, and the impairment-test cross-check | Section 7 |
| **DCF** | Base-case forecast: revenue, EBIT, NOPAT, reinvestment, free cash flow, discounting, terminal value, the enterprise-to-equity bridge and value per share | Section 8 |
| **Scenarios** | Downside, base and upside cases and their 25/50/25 weighted value | Section 8 |
| **Sensitivity** | Value per share across WACC × terminal growth, and margin × WACC | Shows which assumptions the conclusion depends on |
| **AnchorSens** | The base DCF with the 2030 margin anchor moved down and up | Tests the most important forecast assumption |
| **Relative** | The peer multiples, their medians, and the implied value for each company | Section 8, peer cross-check |
| **Checks** | 152 integrity checks, all TRUE | If any reads FALSE, something upstream is wrong |
| **Notes** | Method notes and conventions | Background |

**To trace any number back to its source:** find it on its tab, follow the formula to the **Inputs** or **MarketData** row, and look that metric up in [data/facts.csv](data/facts.csv). The `source_id` column points to the document in [data/SOURCES.md](data/SOURCES.md), and the `page` column gives the page.
