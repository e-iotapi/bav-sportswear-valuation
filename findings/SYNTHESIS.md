# SYNTHESIS — Phase 6 evidence pack (adidas AG, PUMA SE, On Holding AG)

Notes for the group only. **Not report text.** Rewrite everything in your own words (D-004; Turnitin AI limit 50%, plagiarism limit 15%).

- Drafted 2026-11-26 by the orchestrator session (synthesis); refreshed after the Phase 5 re-check from model/.vals.pkl and findings/verification/phase5_recheck_2026-11-26.md [D-037–D-046].
- Valuation date 2026-11-25; prices = 2026-11-24 close [D-007, D-010].
- Citation keys:
  - `[source_id, p.N]` = page in a registered source (data/SOURCES.md), via data/facts.csv
  - `[findings/<file>]` = agent notes
  - `[model: Sheet!cell]` = recalculated model value (model/.vals.pkl)
  - `[D-NNN]` = assumption in memory/DECISIONS.md
- Phase 5 re-check: 155/155 Checks TRUE. B2 source timing and B8 filing-page citations remain open; a formula literal also fails the verifier scan [findings/verification/phase5_recheck_2026-11-26.md].
- Units: EUR m (adidas, PUMA), CHF m (On) unless stated. Per-share values are in the listing currency: EUR for ADS/PUM, USD for ONON.

---

## 0. Executive summary (evidence)

### 0.1 Revenue level and index (2021 = 100)

| | FY21 | FY22 | FY23 | FY24 | FY25 | source |
|---|---:|---:|---:|---:|---:|---|
| adidas revenue, EUR m | 21,234 | 22,511 | 21,427 | 23,683 | 24,811 | [adidas-AR-FY2021, p.215]; [adidas-AR-FY2022, p.184]; [adidas-AR-FY2023, p.191]; [adidas-AR-FY2024, p.361]; [adidas-AR-FY2025, p.311] |
| PUMA revenue, EUR m | 6,805.4 | 8,465.1 | 8,601.7 | 8,398.0 (restated) | 7,296.2 | [puma-AR-FY2021, p.218]; [puma-AR-FY2022, p.255]; [puma-AR-FY2023, p.277]; [puma-AR-FY2025, p.233] |
| On revenue, CHF m | 724.6 | 1,222.1 | 1,792.1 | 2,318.3 | 3,014.0 | [on-AR-FY2021, p.F-3/pdf149]; [on-AR-FY2022, p.F-2/pdf161]; [on-AR-FY2023, p.F-4/pdf159]; [on-AR-FY2024, p.F-4/pdf159]; [on-AR-FY2025, p.F-4/pdf160] |
| On revenue, EUR m (ECB avg) | 670.2 | 1,216.4 | 1,844.1 | 2,433.6 | 3,216.5 | [model: Compare_EUR!C7:G7] [D-003, D-035] |
| Index adidas (EUR = native) | 100 | 106.0 | 100.9 | 111.5 | 116.8 | [model: Compare_EUR!C37:G37] |
| Index PUMA (EUR = native) | 100 | 124.4 | 126.4 | 123.4 | 107.2 | [model: Compare_EUR!C38:G38] |
| Index On, native CHF | 100 | 168.7 | 247.3 | 319.9 | 416.0 | [model: Compare_EUR!C42:G42] |
| Index On, EUR | 100 | 181.5 | 275.2 | 363.1 | 479.9 | [model: Compare_EUR!C39:G39] |

- PUMA FY24 is the restated continuing-operations figure (PUMA United discontinued). FY24 as originally reported was 8,817.2 [puma-AR-FY2024, p.223]. FY21–23 were not restated, so the series breaks in FY24 [D-016; findings/filings/puma_accounting_summary.md].
- The On EUR index is above the CHF index because the CHF strengthened against the EUR: avg CHF per EUR 1.081 (2021) to 0.937 (2025) [model: MarketData!B14, F14].

### 0.2 CAGR FY21–25

| Company | Native ccy | CAGR native | CAGR EUR | basis |
|---|---|---:|---:|---|
| adidas | EUR | 4.0% | 4.0% | [model: Ratios!H6] |
| PUMA | EUR | 1.8% | 1.8% | [model: Ratios!H57]; mixed basis (FY25 continuing ops vs FY21 total), see 0.1 |
| On | CHF | 42.8% | 48.0% | native [model: Ratios!H108]; EUR = (3,216.5 / 670.2)^(1/4) − 1, inputs [model: Compare_EUR!C7, G7] |

### 0.3 2026 year to date (9M, unaudited)

| Company | 9M-26 revenue | 9M-25 revenue | y/y (calc.) | 9M-26 EBIT reported | one-off inside 9M-26 | source |
|---|---:|---:|---:|---:|---|---|
| adidas | 20,587 | 18,735 | +9.9% | 2,287 | ~200 US tariff refund in GP | [adidas-Q3-2026, p.12]; [adidas-Q3-2026, p.5-6] |
| PUMA | 5,330.6 | 5,731.2 (restated) | −7.0% | −12.6 | +29.8 tariff refund (Q3) in GP; one-time costs 35.5 | [puma-Q3-2026, p.9]; [puma-Q3-2026, p.4]; [D-026] |
| On | 2,613.6 | 2,270.2 | +15.1% | 431.9 | 52.6 tariff refund in COGS | [on-Q3-2026, Ex99.1 IS]; [findings/filings/on_accounting_summary.md] |

- y/y = 9M-26 / 9M-25 − 1, from the ledger values shown.

### 0.4 Headline valuation [model: Summary!B5:D35]

| | adidas | PUMA | On | cell |
|---|---:|---:|---:|---|
| Price 24-Nov-26 | EUR 168.15 | EUR 23.05 | USD 31.48 | [model: Summary!B5:D5] |
| Scenario-weighted DCF / share | 149.38 | 22.31 | 45.99 | [model: Summary!B16:D16] |
| Relative used | 133.53 | 11.74 (2027E EV/EBITDA) | 22.24 | [model: Summary!B31:D32] [D-040, D-045] |
| Final value (70% DCF / 30% relative) | 144.63 | 19.14 | 38.86 | [model: Summary!B33:D33] [D-040] |
| Upside / (downside) | −13.99% | −16.96% | +23.45% | [model: Summary!B34:D34] |
| Model signal | HOLD | SELL | BUY | [model: Summary!B35:D35] |

### 0.5 Thesis, 3 lines per company (notes; rewrite)

- **adidas**
  - Post-Yeezy recovery is in the numbers: adj. EBIT margin 1.4% (FY23) to 8.3% (FY25); 9M-26 revenue +9.9% [model: Ratios!E13, G13]; 0.3 above.
  - Cash conversion lags: CFO/NI 0.54x FY25; DIO 177 days [model: Ratios!G47, G36].
  - Model value is 13.99% below price. Reverse DCF: market implies 10.58% revenue CAGR vs 5.85% base [model: Summary!B34, B36:B37].
- **PUMA**
  - In a reset: FY25 revenue −13.1%, adj. EBIT −165.6, NI −615.2 [model: Ratios!G57; Recast!G86, G96].
  - Leverage is stretched: ND incl. leases / adj. EBITDA 7.4x FY25 [model: Ratios!G92]. The new ANTA anchor shareholder (29.06%) was completed Oct 2026 [findings/market_ir/narrative_puma.md].
  - Model SELL (−16.96%) rests on a recovery to a 7.38% margin by 2030, a 7.73% WACC and a Gordon TV of 90.74% of EV [model: Summary!C34:C35; DCF!H68, C87, C94] [D-038, D-046].
- **On**
  - Growth compounder: 42.8% CAGR, gross margin 62.8%, ROIC 30.7% FY25, net cash [model: Ratios!H108, G112, G132; Recast!G201].
  - Reverse DCF revenue CAGR is outside its search grid; market-implied 2030E margin is 10.39% vs 17.77% base [model: Summary!D36:D39].
  - BUY (+23.45%). CHF discounting and economic shares are corrected; the SNB valuation-date source gap remains open [model: Summary!D34:D35; MarketData!D10; findings/verification/phase5_recheck_2026-11-26.md] [D-037, D-043].

---

## 1. Industry and strategy (Module 2)

Scores are analyst judgement, not reported data [D-012; findings/market_ir/industry.md].

### 1.1 Porter five forces (1 = low pressure, 5 = high)

| Force | adidas | PUMA | On | evidence (short) |
|---|---:|---:|---:|---|
| Rivalry | 5 | 5 | 5 | Nike, ASICS, HOKA, ANTA; promotions [nike-WEB-10K-FY2026]; [deckers-WEB-10K-FY2026]; [puma-AR-FY2025, sales development] |
| Buyer power | 3 | 4 | 3 | wholesale can refuse stock; PUMA exited low-quality retailers [puma-AR-FY2025]; [on-IR-FY2025-release, channel] |
| Supplier power | 3 | 3 | 4 | outsourced manufacturing; On narrower scale [on-AR-FY2025, Manufacturing and risk] |
| New entrants | 3 | 3 | 4 | On/HOKA show focused entrants can scale [deckers-WEB-10K-FY2026, HOKA] |
| Substitutes | 3 | 3 | 3 | spend shifts to non-athletic fashion [*-AR-FY2025, risk sections] |

- Source for the whole table: [findings/market_ir/industry.md, Porter forces].
- Peer datapoints: Nike Brand mix 61% wholesale / 39% direct (FY2026) [nike-WEB-10K-FY2026]; HOKA net sales +15.9% to USD 2.587bn [deckers-WEB-10K-FY2026, MD&A].

### 1.2 PESTLE (one line each)

| Factor | Evidence | Valuation question | source |
|---|---|---|---|
| Political | US IEEPA tariffs, then refunds after the 20 Feb 2026 SCOTUS ruling: adidas ~200, PUMA 15.4 (H1) + 29.8 (Q3), On 52.6 | strip refunds from run-rate margins | [adidas-Q3-2026, p.5-6]; [puma-H1-2026, p.21/pdf22]; [puma-Q3-2026, p.4]; [on-IR-Q3-2026-release, Outlook] |
| Economic | consumer demand; FX (CHF/EUR/USD translation) | On functional currency moved to USD from 1 Jan 2026 | [on-AR-FY2025, note 6.6]; [on-H1-2026, p.F-8] |
| Social | running participation, athleisure, premium lifestyle | category preference can turn fast | [on-IR-strategy-2026]; [asics-WEB-FY2025] |
| Technological | foam/material innovation (e.g. On LightSpray) | imitation and launch risk | [on-IR-strategy-2026]; [puma-AR-FY2025, Product strategy] |
| Legal | IP, labour, advertising; adidas German customs/EPPO case; SARS claim | provision 228 (adidas FY25); SARS ZAR 1,871m unprovided | [adidas-AR-FY2025, p.348, 400-401] |
| Environmental | material inputs, emissions | quantified cost NOT FOUND | [findings/market_ir/industry.md, PESTLE] |

### 1.3 SWOT (one cue per cell)

| | Strength | Weakness | Opportunity | Threat |
|---|---|---|---|---|
| adidas | football + lifestyle franchises; 9M-26 performance/apparel momentum | footwear and Europe lag (9M footwear +1%, Europe +2%) | running; full-price DTC | promotions, tariffs, no more Yeezy profit |
| PUMA | football/performance heritage; ANTA as strategic holder | brand desirability, excess stock, FY25 sales decline | channel reset; ANTA China know-how (unproven) | rival innovation; FY26 EBIT loss guided (−80 to −130) |
| On | premium full-price; fast DTC/apparel growth | footwear 93.0% of revenue FY25 | apparel, stores, new sports | running rivals; tariff refund flatters margin |

- Sources: [findings/market_ir/industry.md, SWOT]; [findings/market_ir/narrative_adidas.md]; [puma-IR-Q3-2026-release, FY2026 outlook]; [model: Ratios!G119].

### 1.4 SPACE matrix (provisional, analyst scores)

| Company | IS | CA | FS | ES | x | y | posture |
|---|---:|---:|---:|---:|---:|---:|---|
| adidas | 4 | −2 | 4 | −3 | 2 | 1 | aggressive |
| PUMA | 4 | −4 | 1 | −3 | 0 | −2 | defensive |
| On | 4 | −2 | 4 | −3 | 2 | 1 | aggressive |

- [findings/market_ir/industry.md, SPACE] [D-012].
- Group to sanity-check: FS = 4 for adidas against ND/EBITDA 1.2x and FS = 1 for PUMA against 7.4x [model: Ratios!G41, G92].

### 1.5 BCG and key success factors

- BCG: relative market share by category is **NOT FOUND**, so no formal quadrant labels [D-012; findings/market_ir/industry.md, BCG].
  - adidas: performance running/football and apparel growing; footwear near flat in 9M-26 [adidas-IR-Q3-2026-release].
  - PUMA: football and NITRO running are bets; aggregate growth negative in FY25 [puma-AR-FY2025].
  - On: shoes CHF 2,804.4m vs apparel CHF 169.9m in FY25; apparel up from 101.0 [on-IR-FY2025-release, product table].
- Key success factors: product innovation and fit; athlete credibility; brand desirability; inventory discipline and full-price sell-through; selective wholesale; profitable DTC; sourcing/FX resilience [findings/market_ir/industry.md, KSF].
- Generic strategy: all three are differentiators, not cost leaders [findings/market_ir/industry.md, positioning].
- Blind spots to test:
  - adidas: lifestyle wins mask soft core footwear.
  - PUMA: channel clean-up read as a demand recovery.
  - On: tariff refund read as a durable margin.
  - Source: [findings/market_ir/industry.md, Blind spots].

### 1.6 Management narrative and guidance credibility

| Company | Leadership / strategy cue | Guidance track record | source |
|---|---|---|---|
| adidas | Gulden CEO since 1 Jan 2023; franchise rebuild; EUR 1bn buyback in 9M-26; shares 172.4m | FY22 big miss (NI EUR 254m vs 1.8–1.9bn guided); FY23–25 beat initial guides (FY25 OP 2,056 vs 1.7–1.8bn); FY26 OP guide raised to c.2.5bn on 20 Oct | [findings/market_ir/narrative_adidas.md]; [findings/market_ir/guidance_adidas.md] |
| PUMA | Hoeld CEO from 1 Jul 2025; reset; ANTA 29.06% completed 7 Oct 2026; capex cut to <150m | FY21–23 beat or in range; FY25 big miss (adj. EBIT −165.6 vs 520–600 guided); FY26 EBIT loss −80 to −130 | [findings/market_ir/narrative_puma.md]; [findings/market_ir/guidance_puma.md] |
| On | founders co-CEOs from 1 May 2026; USD 1bn buyback authorised to Dec 2029 | beat opening sales guide every year FY22–25; FY26 low-20s% c.c. growth, CHF 3.47–3.56bn; GM ex refund c.66% | [findings/market_ir/narrative_on.md]; [findings/market_ir/guidance_on.md] |

- Exact guidance-revision counts: NOT FOUND for all years [findings/market_ir/guidance_*.md].
- On Investor Day 2029 targets: CHF 5.6bn+ sales, 65%+ GM, 22%+ adj. EBITDA margin (management ambition, not a forecast) [on-IR-investor-day-2026; findings/sentiment/on.md].

### 1.7 Market view (consensus and brokers)

| Company | Snapshot | Datapoint | caution | source |
|---|---|---|---|---|
| adidas | IR median, 20 Oct 2026 | FY26 sales 27,003; OP 2,393; EPS 9.30 | pre-Q3; guide then raised to c.2.5bn | [adidas-IR-consensus-Q3-2026, p.1] |
| PUMA | Vara mean, 15 Oct 2026 | FY26 sales 6,910.9, EBIT −99.6; FY27 sales 7,274.1, EBIT 188.1 | pre-Q3 | [puma-IR-consensus-Q3-2026, p.1] |
| On | none published | NOT FOUND | model uses guidance | [findings/market_ir/consensus.md] |
| adidas broker | UBS Neutral → Sell; TP 160 → 156 (3 Nov) | | news page only | [adidas-BRK-UBS-2026-11-03] |
| PUMA broker | RBC TP 23 → 28, Sector Perform (6 Nov) | | | [puma-BRK-RBC-2026-11-06] |
| On broker | Wells Fargo Overweight USD 48 (4 Nov); UBS TP 73 → 65, Buy (11 Nov) | | wide dispersion | [on-BRK-WF-2026-11-04]; [on-BRK-UBS-2026-11-11] |

- Broker PDFs: NOT FOUND (paywalled) [findings/market_ir/consensus.md].

### 1.8 Sentiment evidence (supporting colour only)

| Signal | adidas | PUMA | On | source |
|---|---|---|---|---|
| US teen survey (Piper Sandler Fall 2025, n = 10,969) | 14% top footwear brand (Nike 46%, New Balance 8%) | not in top 3 | not in top 3 | [industry-WEB-piper-sandler-TS-Fall25-infographic] |
| Lyst hottest product | Taekwondo #2 (Q1-25) | Speedcat OG #3 (Q3-24), Speedcat Ballet #3 (Q1-25) | — | [adidas-WEB-sent-lyst-index]; [puma-WEB-sent-lyst-index] |
| RunRepeat scores (archived) | Samba OG 87, Gazelle 84, Adizero Adios Pro 4 93 | Speedcat OG 85, Deviate Pure Nitro 93, Deviate Nitro 77, Velocity Nitro 3 85 | Cloud 5 84, Cloud 6 80, Cloudmonster 84 | [*-WEB-sent-runrepeat-*] |
| Resale (cached StockX, one style) | Samba OG last USD 87 vs retail 100 | Speedcat OG 3-month avg USD 91 vs retail 120 | Cloudmonster last USD 178 vs retail 170 (1 sale) | [adidas-WEB-sent-samba-og-…]; [puma-WEB-sent-speedcat-og-…]; [on-WEB-sent-cloudmonster-frost-black-61-97728] |
| Visibility | FIFA World Cup 2026 ball + federation kits | McLaren F1 (2026); Rosé | Zendaya; Federer | [findings/sentiment/*.md] |

- Limitations (state them if used):
  - Purposive samples, not representative. One style per resale datapoint. StockX pages cached and undated.
  - Sentiment figures are **not** in data/facts.csv; register them before quoting [STATE, Open questions].
  - Conflict: findings/sentiment/on.md says On ranked #4 in the 2025 Piper Sandler page text, but the archived infographic does not confirm it. Do not use the #4 claim [findings/sentiment/on.md].
  - PUMA Deviate Nitro 3 score: NOT FOUND in an archived copy.
  - Google Trends and markdown frequency: NOT FOUND.

---

## 2. Accounting analysis (Modules 3–4)

### 2.1 adidas (EUR m)

| item | amount | why it matters | source |
|---|---|---|---|
| Auditor KPMG → PwC | from FY2023 | first PwC year = Yeezy wind-down; unqualified FY21–25 | [adidas-AR-FY2022, p.31]; [adidas-AR-FY2023, p.283, 291] |
| KAM: inventory | write-down allowance 225 / 317 / 173 / 143 (FY22–25) | NRV judgement; 2024 allowance release (98) helped margin | [adidas-AR-FY2025, p.413]; [adidas-AR-FY2024, p.388] |
| KAM: returns | returns/warranty provision 709/815/646/691/664 (FY21–25) | revenue cut-off estimate | [adidas-AR-FY2025, p.348, 413] |
| KAM: German customs (FY24) | provision 268 (24), 228 (25) | EPPO probe; reimbursement asset booked | [adidas-AR-FY2024, p.464-465] |
| Yeezy | revenue ~1,200 / ~750 / ~650 (22–24); OP ~300 (23), ~200 (24) | non-recurring profit in FY23–24 base | [adidas-AR-FY2023, p.126, 130]; [adidas-AR-FY2024, p.80, 85] |
| One-off costs | 350 (22), >340 (23) | stripped in recast | [adidas-AR-FY2022, p.119]; [adidas-AR-FY2023, p.130] |
| Tariff refund 2026 | ~200 GP + ~10 interest | strip from run-rate | [adidas-Q3-2026, p.5-6] |
| CF restatements (IAS 29) | FY22 CFO −543 → −479; FY23 2,630 → 2,550 | use restated | [adidas-AR-FY2023, p.195-196]; [adidas-AR-FY2024, p.364] |
| Segment redefinitions | 4 changes in 5 years | segment trends unreliable | [findings/filings/adidas_accounting_summary.md] |
| Sponsorship commitments (off-BS) | 5,712 / 4,942 / 6,418 / 8,122 / 7,897 | quasi-debt; 2.46x adj. EBITDA FY25 | [adidas-AR-FY2025, p.399]; [model: Ratios!G18] |
| Leases | liability 2,913 (FY25) | treated as debt | [adidas-AR-FY2025, p.349] [D-024] |
| Supplier finance | none disclosed | payables not flattered by SCF | [adidas-AR-FY2025, p.336] |
| Factoring | 99 / 112 / 70 / 21 / 0 | small, now nil | [adidas-AR-FY2025, p.361] |
| SARS customs claim | ZAR 1,871m (~EUR 96m), no provision | contingent liability | [adidas-AR-FY2025, p.400] |
| Reebok | gain 522; NI FY21–22 includes discontinued ops (666, 384) | inflates FY21–22 NI; DuPont tax burden > 1 in FY22 | [adidas-AR-FY2022, p.212-214]; [model: Ratios!D23] |
| ETR | 19.4 / 34.5 / 189.2 / 26.5 / 24.3% | FY22–23 distorted | [adidas-AR-FY2025, p.390] |
| Goodwill test | pre-tax WACC 11.7–16.4% (2025); TV g 1.4–3.3% | Module 6 cross-check (pre-tax, not comparable 1:1) | [adidas-AR-FY2025, p.342-343] |
| Covenants | none; ratings S&P A / Moody's A3 | low refinancing risk | [adidas-AR-FY2025, p.93, 346] |
| Red flag 2025 | CFO 751 vs NI 1,385; inventory +17%, receivables +9% vs sales +5% | WC absorption | [adidas-AR-FY2025, p.309-314] |
| Red flag H1-26 | inventory +13.5%, receivables +13.9% vs sales +10.2% | continuing | [adidas-H1-2026, p.17, 19] |

### 2.2 PUMA (EUR m)

| item | amount | why it matters | source |
|---|---|---|---|
| Auditor Deloitte → KPMG | FY2022 first KPMG year | KAM focus moved to wholesale cut-off and retail RoU | [puma-AR-FY2021, p.312]; [puma-AR-FY2022, p.362] |
| KAM: wholesale revenue cut-off | wholesale 6,513.7 / 6,468.6 / 6,391.8 / 4,935.0 (FY22–25) | year-end sell-in risk; wholesale 68–77% of sales | [puma-AR-FY2022, p.355]; [puma-AR-FY2025, p.342] |
| No KAM on goodwill / DTA in FY25 | goodwill impairment 41.4; DTA write-down 216.2 | biggest judgements sit outside KAMs | [puma-AR-FY2025, p.272, 318, 342-344] |
| Discontinued op (PUMA United) | FY24 sales 8,817.2 → 8,398.0; EBIT 622.0 → 548.7 | series break; use restated base | [puma-AR-FY2025, p.233, 241] |
| Adjusted EBIT (new APM 2025) | −165.6 vs IFRS −357.2; one-time −191.6 | asymmetric: 2026 tariff refunds not excluded by PUMA | [puma-AR-FY2025, p.29, 40, 326]; [puma-Q3-2026, p.4] |
| Inventory 2022 | +50.5% vs sales +24.4% | classic red flag | [puma-AR-FY2022, p.284] |
| Inventory 2025 | +2.3% vs sales −13.1%; NRV allowance 111.4 → 205.9 | clean-up; 30 Sep 26 stock −24.3% y/y | [puma-AR-FY2025, p.259]; [puma-Q3-2026, p.5] |
| Refund liabilities | 351.2 / 373.9 / 236.9 / 213.5 / 302.1 | FY25 +41% while sales fell | [puma-AR-FY2025, p.276] |
| Factoring | 141.7 (23) → 269.7 (24) → 59.7 (25) | FY24 CFO flattered ~+128; FY25 unwind ~−210 | [puma-AR-FY2024, p.251]; [puma-AR-FY2025, p.261] |
| Supplier finance | 362.0 / 352.3 / 311.5 (+ local) | ~21% (FY24), ~27% (FY25) of payables; inflates DPO | [puma-AR-FY2025, p.278] |
| Sponsorship commitments | 1,157 (21) → 2,732 (25) | 8.8x adj. EBITDA FY25 | [puma-AR-FY2025, p.329]; [model: Ratios!G69] |
| Impairment-test WACC (post-tax) | Europe 9.6%, NA 8.9% (FY25) | above model WACC 7.73%; 1.52 pp gap to midpoint, see §4 | [puma-AR-FY2025, p.273]; [model: CostOfCapital!D27, D68:D71] |
| Headroom | stichd 186.0 → 78.7; Cobra 15.0; Argentina 248.6 → 9.8 | thin; more impairment risk | [puma-AR-FY2025, p.272-274] |
| Mgmt plan in impairment test | 2026 slight decline, then mid-to-high single-digit growth; EBIT margin slightly above mid-single-digit | compare with DCF path (§5) | [puma-AR-FY2025, p.271] |
| DTA / tax | ETR −23.1%; unrecognised losses 465.2 | future tax shield upside | [puma-AR-FY2025, p.262, 318] |
| Liquidity | borrowings 1,353.5 (current 929.3); RCF 1.2bn to 2029; bridge 350 drawn Feb-26 | short-dated funding; covenants NOT FOUND | [puma-AR-FY2025, p.53, 276, 333]; [puma-H1-2026, p.23-24/pdf24-25] |
| Dividend | DPS 0.72 / 0.82 / 0.82 / 0.61 / 0.00 | payout cut | [puma-AR-FY2025, p.305-306] |
| Capex → opex shift 2026 | some IT expensed | flatters FCF/capex optics | [puma-Q3-2026, p.7] |
| Store count | NOT FOUND | | [findings/filings/puma_accounting_summary.md] |

### 2.3 On (CHF m)

| item | amount | why it matters | source |
|---|---|---|---|
| Auditor | PwC since 2013; unmodified FY21–25 | no change | [on-AR-FY2025, pdf154, pdf159] |
| ICFR | material weakness FY20–22; adverse ICFR opinion FY22; remediated FY23 | IPO-era reporting risk | [on-20F-FY2022, Item 15]; [on-20F-FY2023, Item 15] |
| KAMs | FY21 SBC; FY22–25 lease accounting | leases = main judgement | [on-AR-FY2021, pdf145]; [on-AR-FY2025, pdf156] |
| SBC | 198.5 (27.4% of sales, FY21) → 62.6 (FY25) | recurring cost excluded from adj. EBITDA | [on-AR-FY2025, p.F-40/pdf196] |
| FX result below EBIT | −173.2 (FY25) | FY25 NI −16% while EBIT +78% | [on-AR-FY2025, p.F-29/pdf185] |
| Functional ccy → USD (2026) | H1-26 OCI +35.0 | 2026 NI not comparable with 2025 | [on-H1-2026, p.F-3, p.F-8] |
| Leases | 180.9 (FY21) → 521.5 (FY25) → 732.6 (30 Sep 26) | only debt-like item; Q3 jump unexplained (Beringen likely) | [on-AR-FY2025, p.F-22/pdf178]; [findings/filings/on_2026_interim.md] |
| Lease payment gap | note 65.9 vs CF 69.9 (FY25) | gap is in the source; use 69.9 | [on-AR-FY2025, p.F-22/pdf178, p.F-7/pdf163]; [STATE] |
| Inventory FY22 | 134.2 → 395.6 (×2.9 vs sales ×1.7) | overstock cleared FY23–24 | [on-AR-FY2022, p.F-15/pdf174] |
| Returns reserve | 9.5 → 55.8 (FY22–25) | ×3.3 in FY24; DTC mix | [on-AR-FY2025, p.F-28/pdf184] |
| Non-IFRS adj. EBITDA | 567.0 (FY25) adds back SBC + FX | model EBITDA 504.4 on its own definition; always pair | [on-AR-FY2025, pdf91]; [model: Recast!G161] |
| ETR | −6.7 / 25.9 / −15.1 / 13.4 / 0.7% | not run-rate; cash tax 64.0 vs P&L 1.5 FY25 | [on-AR-FY2025, p.F-50/pdf206] |
| Tariff refund Q3-26 | 52.6 in COGS (+570bp GM: 72.6% vs 66.9%) | one-off | [on-IR-Q3-2026-release, Highlights] |
| Dual-class | founders 56.1% of votes FY25; controlled company | governance discount | [on-AR-FY2025, pdf58] |
| Customer concentration | first >10% customer 11.0% (FY25), 11.6% (H1-26) | wholesale dependence | [on-AR-FY2025, p.F-13/pdf169]; [on-H1-2026, p.F-11] |
| Debt / covenants | no borrowings; CHF 700m RCF undrawn; covenants on equity and ND/adj. EBITDA | secured facility | [on-AR-FY2025, p.F-37/pdf193] |
| Goodwill test | goodwill 1.8; no WACC disclosed | nothing for Module 6 | [on-AR-FY2024, p.F-25/pdf180] |

### 2.4 Recast adjustments in the model [model: Recast]

| Adjustment | adidas | PUMA | On | ref |
|---|---|---|---|---|
| One-off add-back to EBIT FY21–25 | 0 / +350 / +40 (= +340 − 300 Yeezy) / −200 (Yeezy) / 0 | 0 / 0 / 0 / 0 / +191.6 | +7.2 (IPO) / 0 / 0 / 0 / 0 | [model: Recast!C12:G12, C85:G85, C158:G158] [D-026] |
| 9M-26 one-offs | −200 tariff refund | +5.7 (= +35.5 one-time − 29.8 refund) | −52.6 refund | [model: Recast!H12, H85, H158] [D-026] |
| Adjusted EBIT FY25 | 2,056.0 | −165.6 | 377.0 | [model: Recast!G13, G86, G159] |
| Leases | IFRS 16 kept; liabilities = debt; lease principal deducted in FCFF | same | same | [D-024] |
| EBITDA after lease cash cost (peer basis) FY25 | 2,458.0 | 6.0 | 413.1 | [model: Recast!G18, G91, G164] |
| Sponsorship commitments | memo only, not capitalised: 7,897 | 2,731.6 | 112.7 | [model: Summary!B28:D28] [D-025] |
| Net debt incl. leases FY25 | 3,937.0 | 2,292.3 | −498.4 | [model: Recast!G56, G129, G202] [D-019] |
| Not stripped | other restructuring; Yeezy FY22 profit (not disclosed) | retail RoU impairment | SBC, FX result | [D-026] |

---

## 3. Financial analysis (Module 5)

Source sheet: [model: Ratios] (native currency). Row refs: adidas rows 6–54, PUMA 57–105, On 108–156. Narrative cues: [findings/model/ratio_notes.md].

### 3.1 Growth

| y/y revenue | FY22 | FY23 | FY24 | FY25 | CAGR 21–25 | cells |
|---|---:|---:|---:|---:|---:|---|
| adidas | 6.0% | −4.8% | 10.5% | 4.8% | 4.0% | Ratios!D6:H6 |
| PUMA | 24.4% | 1.6% | −2.4%* | −13.1% | 1.8% | Ratios!D57:H57 |
| PUMA currency-adj. (non-IFRS) | 18.9% | 6.6% | 4.4% | −8.1% | (FY21 31.7%) | Ratios!C60:G60 |
| On | 68.7% | 46.6% | 29.4% | 30.0% | 42.8% | Ratios!D108:H108 |

- *PUMA FY24: restated continuing-ops 8,398.0 vs FY23 8,601.7 including PUMA United, so not like-for-like. On the reported basis FY24 was 8,817.2 [puma-AR-FY2024, p.223].
- **Observation:** On is the only steady grower; adidas dipped in FY23 (Yeezy/Russia); PUMA fell in FY25 in the reset.
- **Suggestion:** pair reported growth with currency-neutral growth: adidas 9M-26 c.n. +11%; On FY25 c.c. +35.6% [findings/market_ir/narrative_adidas.md; findings/market_ir/guidance_on.md].
- **Limitation:** currency-neutral growth is in the ledger for PUMA only [findings/model/ratio_notes.md].

### 3.2 Margins

| | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|
| adidas gross margin | 50.7% | 47.3% | 47.5% | 50.8% | 51.6% |
| adidas adj. EBIT margin | 9.4% | 4.5% | 1.4% | 4.8% | 8.3% |
| adidas adj. EBITDA margin | 14.8% | 10.6% | 7.1% | 9.9% | 12.9% |
| adidas net margin | 10.2% | 2.8% | −0.1% | 3.5% | 5.6% |
| PUMA gross margin | 47.9% | 46.1% | 46.4% | 47.6% | 45.0% |
| PUMA adj. EBIT margin | 8.2% | 7.6% | 7.2% | 6.5% | −2.3% |
| PUMA adj. EBITDA margin | 12.7% | 11.8% | 11.4% | 11.1% | 4.2% |
| PUMA net margin | 5.5% | 5.0% | 4.2% | 4.1% | −8.4% |
| On gross margin | 59.4% | 56.0% | 59.6% | 60.6% | 62.8% |
| On adj. EBIT margin | −18.5% | 7.0% | 10.1% | 9.1% | 12.5% |
| On adj. EBITDA margin | −14.1% | 10.8% | 13.7% | 13.6% | 16.7% |
| On net margin | −23.5% | 4.7% | 4.4% | 10.5% | 6.8% |

- Cells: [model: Ratios!C10:G14, C61:G65, C112:G116].
- **Observation:** structural gross-margin ladder: On > adidas > PUMA. PUMA is the only one falling.
- **Suggestion:** marketing spend is the swing line: adidas 12.4%, On 12.5% of sales in FY25; PUMA NOT FOUND in the ledger [model: Ratios!G15, G117, G66].
- **Limitation:**
  - On FY21 is hit by SBC of 198.5 [on-AR-FY2025, p.F-40/pdf196].
  - On FY25 net margin is hit by the −173.2 FX result [on-AR-FY2025, p.F-29/pdf185].
  - The adjusted EBIT recast strips only the items quantified in the ledger [D-026].

### 3.3 DuPont (3-step = 5-step tie-out)

| ROE | FY22 | FY23 | FY24 | FY25 | cells |
|---|---:|---:|---:|---:|---|
| adidas | 9.7% | −0.3% | 15.4% | 23.1% | Ratios!D22:G22 |
| PUMA | 17.6% | 14.1% | 12.7% | −26.8% | Ratios!D73:G73 |
| On | 6.3% | 7.8% | 19.7% | 13.5% | Ratios!D124:G124 |

| FY25 driver | adidas | PUMA | On |
|---|---:|---:|---:|
| Net margin | 5.6% | −8.4% | 6.8% |
| Asset turnover | 1.21x | 1.07x | 1.16x |
| Equity multiplier | 3.41x | 2.96x | 1.72x |
| Tax burden (NI/PBT) | 0.76 | 1.18 | 0.99 |
| Interest burden (PBT/EBIT) | 0.89 | 1.46 | 0.54 |
| EBIT margin (reported) | 8.3% | −4.9% | 12.5% |

- Cells: [model: Ratios!G19:G25, G70:G76, G121:G127].
- **Observation:** adidas ROE is driven by leverage (3.4x) plus margin recovery. On has low leverage. PUMA's ratios above 1 come from losses (a negative PBT and a negative EBIT).
- **Suggestion:** for On, explain the 0.54 interest burden by the FX loss below EBIT [findings/filings/on_accounting_summary.md].
- **Limitation:** NI includes discontinued ops (adidas FY21–23, PUMA FY24–25), so the adidas FY22 tax burden is 1.64 [model: Ratios!D23]. Averages use two points [findings/model/ratio_notes.md].

### 3.4 Returns: ROIC, ROCE, vs WACC

| | FY21 | FY22 | FY23 | FY24 | FY25 | WACC [model: CostOfCapital!C27:E27] |
|---|---:|---:|---:|---:|---:|---:|
| adidas ROIC | — | 7.4% | 2.3% | 9.3% | 16.0% | 7.33% |
| PUMA ROIC | — | 14.1% | 12.1% | 9.9% | −2.9% | 7.73% |
| On ROIC | — | 11.9% | 18.3% | 20.7% | 30.7% | 5.31% |
| adidas ROCE | 15.1% | 6.1% | 2.7% | 12.1% | 18.4% | |
| PUMA ROCE | 15.6% | 16.3% | 15.2% | 12.9% | −11.0% | |
| On ROCE | −13.7% | 7.5% | 14.0% | 12.3% | 17.9% | |

- Cells: [model: Ratios!D30:G31, D81:G82, D132:G133; CostOfCapital!C27:E27].
- **Observation:** FY25 ROIC > WACC for adidas and On; < WACC for PUMA.
- **Suggestion:** terminal RONIC is 8.73% / 8.31% / 20.40%, the average FY22–25 ROIC for adidas / PUMA / On [model: DCF!C29, C89, C149] [D-044].
- **Limitation:** invested capital is measured from the financing side; NOPAT uses the normalised tax rate [findings/model/ratio_notes.md].

### 3.5 Working capital (year-end days)

| | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|
| adidas DIO / DSO / DPO | 140 / 37 / 80 | 184 / 41 / 89 | 147 / 33 / 74 | 156 / 37 / 97 | 177 / 39 / 89 |
| adidas CCC | 97 | 135 | 106 | 97 | 128 |
| PUMA DIO / DSO / DPO | 154 / 46 / 121 | 180 / 46 / 139 | 143 / 48 / 119 | 167 / 54 / 157 | 187 / 46 / 116 |
| PUMA CCC | 78 | 87 | 72 | 64 | 117 |
| On DIO / DSO / DPO | 166 / 50 / 57 | 269 / 52 / 75 | 180 / 42 / 33 | 168 / 39 / 67 | 137 / 37 / 50 |
| On CCC | 159 | 246 | 189 | 140 | 123 |

- Cells: [model: Ratios!C36:G39, C87:G90, C138:G141]. Days rounded from the model values.
- **Observation:** adidas and PUMA CCC jumped in FY25; On improved for 3 years.
- **Suggestion:**
  - Adjust PUMA's DPO for supplier finance (~27% of payables) [puma-AR-FY2025, p.278].
  - Adjust PUMA's DSO for factoring (FY24 269.7 → FY25 59.7) [puma-AR-FY2025, p.261].
- **Limitation:** year-end balances, not averages; seasonality; no SCF/factoring strip in the model [findings/model/ratio_notes.md].

### 3.6 Leverage and liquidity

| | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|
| adidas ND incl. leases / adj. EBITDA | 0.48x | 2.37x | 2.70x | 1.34x | 1.23x |
| PUMA | 0.75x | 1.10x | 1.28x | 1.44x | 7.41x |
| On | n.m. | −1.60x | −1.08x | −1.82x | −0.99x |
| adidas interest cover (adj. EBIT / fin. exp.) | 13.0x | 3.2x | 1.1x | 3.6x | 6.6x |
| PUMA | 6.8x | 3.8x | 2.4x | 1.9x | −0.7x |
| On | −37.5x (EBIT loss) | 13.3x | 15.9x | 9.2x | 12.7x |

- FY25 current ratio 1.32 / 1.18 / 2.71; quick ratio 0.68 / 0.54 / 2.13; equity ratio 30.2% / 27.3% / 57.6% (adidas / PUMA / On).
- Cells: [model: Ratios!C41:G41, C44:G46, C43:G43 and the PUMA/On equivalents rows 92–97, 143–148].
- **Observation:** PUMA current borrowings rose 131.6 → 929.3 in FY25 while EBITDA fell [model: Recast!F120, G120].
- **Suggestion:** On is net cash even after leases (−498.4 FY25; −606.4 at 30 Sep 26) [model: Recast!G202, H202].
- **Limitation:** sponsorship commitments are not in net debt [D-025].

### 3.7 Cash flow

| FY25 | adidas | PUMA | On | cells |
|---|---:|---:|---:|---|
| CFO | 751 | −319.3 | 359.5 | Recast!G59, G132, G205 |
| CFI | −404 | −211.0 | −78.6 | Recast!G60, G133, G206 |
| CFF | −1,103 | 396.9 | −78.5 | Recast!G61, G134, G207 |
| FCF after leases | −369 | −773.4 | 211.0 | Recast!G70, G143, G216 |
| CFO / NI | 0.54x | n.m. | 1.77x | Ratios!G47, G98, G149 |
| FCF after leases / revenue | −1.5% | −10.6% | 7.0% | Ratios!G49, G100, G151 |
| Capex / D&A | 0.41x | 0.43x | 0.62x | Ratios!G51, G102, G153 |

- FCF after leases FY21–25:
  - adidas 1,953 / −1,805 / 1,443 / 1,714 / −369
  - PUMA 96.8 / −35.3 / 145.2 / 209.3 / −773.4
  - On −32.6 / −325.4 / 159.4 / 394.3 / 211.0
  - Cells: [model: Recast!C70:G70, C143:G143, C216:G216].
- adidas FY22 shareholder payouts: buyback 2,500 + dividend 610 against negative FCF [model: Recast!D68:D69, D70].
- **Observation:** cash conversion breaks in inventory-build years: adidas FY22 and FY25, PUMA FY25, On FY22.
- **Suggestion:** explain PUMA FY24 CFO with factoring (~+128) and its FY25 unwind (~−210) [findings/filings/puma_accounting_summary.md].
- **Limitation:** the CF D&A line includes impairment for adidas and PUMA [D-036]. Q3-26 cash flow is NOT FOUND for adidas and PUMA [STATE].

### 3.8 EVA / CVA (native m; refreshed WACC) [model: Ratios!D53:G54, D104:G105, D155:G156]

| | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|
| adidas EVA / CVA | 59.9 / −2,404.4 | −585.0 / 749.2 | 181.0 / 1,205.0 | 871.6 / −874.4 |
| PUMA EVA / CVA | 239.3 / −224.4 | 171.3 / −68.4 | 102.6 / 4.2 | −445.8 / −1,011.0 |
| On EVA / CVA | 47.8 / −341.9 | 103.5 / 124.0 | 126.2 / 363.5 | 257.9 / 184.5 |

- Cells: [model: Ratios!D53:G54, D104:G105, D155:G156].
- **Limitation:** one constant WACC for all years; CVA is simplified (FCFF proxy − capital charge) [D-029].

### 3.9 Sportswear KPIs

| | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|
| DTC share adidas / PUMA / On | 38% / 25.3% / 38.1% | 39% / 23.1% / 36.4% | 41% / 24.8% / 37.5% | 40.1% / 28.9% / 40.7% | 40.0% / 32.4% / 41.8% |
| Footwear share adidas / PUMA / On | 53.4% / 46.5% / 94.3% | 55.1% / 51.0% / 95.5% | 56.4% / 53.3% / 95.5% | 59.0% / 56.4% / 94.9% | 57.4% / 56.4% / 93.0% |
| Marketing % sales adidas / On | 12.0% / 13.9% | 12.3% / 10.7% | 11.8% / 10.9% | 12.0% / 11.9% | 12.4% / 12.5% |
| Sponsorship commitments / adj. EBITDA adidas / PUMA / On | 1.8x / 1.3x / n/a | 2.1x / 1.3x / n/a | 4.2x / 2.0x / n/a | 3.5x / 3.0x / 0.29x | 2.5x / 8.8x / 0.22x |

- Cells: [model: Ratios!C15:G18, C66:G69, C117:G120].
- **Limitation:** adidas FY21–23 DTC share is a company-printed %, not a EUR split. The splits carry reconciling items [D-021].

### 3.10 EUR cross-company snapshot FY25 (EUR m)

| | adidas | PUMA | On | cells |
|---|---:|---:|---:|---|
| Revenue | 24,811 | 7,296.2 | 3,216.5 | Compare_EUR!G5:G7 |
| Adj. EBIT | 2,056 | −165.6 | 402.3 | Compare_EUR!G13:G15 |
| Net income | 1,385 | −615.2 | 217.4 | Compare_EUR!G17:G19 |
| FCF after leases | −369 | −773.4 | 225.2 | Compare_EUR!G25:G27 |
| Net debt incl. leases | 3,937 | 2,292.3 | −535.1 | Compare_EUR!G29:G31 |
| Total equity | 6,125 | 1,760.9 | 1,752.6 | Compare_EUR!G33:G35 |
| Market cap 24-Nov-26 | 28,990.9 | 3,393.2 | 9,605.8 | [model: Compare_EUR!D45:D47] |

---

## 4. Cost of capital (Module 6) [model: CostOfCapital!C7:E71]

- CAPM: 96 weekly returns, Blume-adjusted beta; 1-Nov-2026 Damodaran implied ERP 3.79%; target debt weight = average of five FY2021–25 year-end market D/(D+E) observations. Spot weights are memo only [model: CostOfCapital!C7:E27; MarketData!B36] [D-038, D-041].
- On base: CHF cash flows, Swiss 10-year rf 0.53%, CHF terminal growth 1.0%, USD conversion at ECB spot; the registered Swiss rate is from a 25-Nov Trading Economics page, not a valuation-date SNB print **(open: B2 source timing)** [model: Assumptions!E10, E54; MarketData!G27, B33:B34] [D-037, D-043; findings/verification/phase5_recheck_2026-11-26.md].

| Assumption | adidas | PUMA | On | cells / decision |
|---|---:|---:|---:|---|
| Raw beta / R² | 1.27 / 0.39 | 1.57 / 0.24 | 1.39 / 0.24 | [model: CostOfCapital!C7:E8] |
| Blume beta | 1.18 | 1.38 | 1.26 | [model: CostOfCapital!C9:E9] |
| Risk-free / ERP | 3.33% / 3.79% | 3.33% / 3.79% | 0.53% / 3.79% | [model: CostOfCapital!C11:E12] [D-041, D-043] |
| Cost of equity | 7.81% | 8.58% | 5.31% | [model: CostOfCapital!C13:E13] |
| Pre-tax debt cost | 4.33% | 5.08% | 2.03% | [model: CostOfCapital!C15:E15] |
| Normalised tax rate | 25% | 27% | 20% | [model: CostOfCapital!C16:E16] |
| Debt incl. leases, Sep-26 (m) | 5,984.0 | 2,611.5 | 732.6 | [model: CostOfCapital!C23:E23] |
| Spot debt weight (memo) | 17.11% | 43.49% | 7.67% | [model: CostOfCapital!C24:E24] |
| Target debt weight (used) | 10.49% | 17.51% | 0% | [model: CostOfCapital!C26:E26] [D-038] |
| WACC | 7.33% | 7.73% | 5.31% | [model: CostOfCapital!C27:E27] |
| Impairment-rate gap / flag | −2.07 pp / FLAG | −1.52 pp / FLAG | NOT FOUND / n.a. | [model: CostOfCapital!C68:E71] [D-038] |

- adidas's impairment comparison uses a pre-tax proxy; PUMA's is post-tax and its 1.52 pp gap merits group review. On's disclosed 2020 licence rate is not a current impairment WACC [model: CostOfCapital!C68:E71] [findings/model/fixlog_phase5.md].

---

## 5. DCF (Module 7) [model: DCF; D-029, D-043–D-046]

- FCFF from 30-Sep-26: Q4-26 stub, FY2027E–30E; TV blends Gordon value-driver and exit EV/EBITDA after leases, each 50%. CHF growth is 1% for On and 2% for adidas/PUMA [model: DCF!C28, C88, C148; Assumptions!C54:E54] [D-029, D-043].

### 5.1 Base drivers [model: DCF!C6:H128]

| Driver | FY25A | 2026E | 2027E | 2028E | 2029E | 2030E | cells |
|---|---:|---:|---:|---:|---:|---:|---|
| adidas revenue growth | 4.8% | 8.8% | 7.0% | 5.8% | 4.5% | 3.3% | [model: DCF!C6:H6] |
| adidas adj. EBIT margin | 8.3% | 8.5% | 9.2% | 9.0% | 8.6% | 8.3% | [model: DCF!C8:H8] [D-046] |
| PUMA revenue growth | −13.1% | −5.3% | 5.3% | 4.4% | 3.6% | 2.8% | [model: DCF!C66:H66] |
| PUMA adj. EBIT margin | −2.3% | −1.4% | 2.6% | 4.2% | 5.8% | 7.4% | [model: DCF!C68:H68] [D-046] |
| On revenue growth | 30.0% | 16.6% | 14.0% | 10.8% | 7.5% | 4.3% | [model: DCF!C126:H126] |
| On adj. EBIT margin | 12.5% | 14.5% | 15.0% | 15.9% | 16.8% | 17.8% | [model: DCF!C128:H128] [D-046] |

- 2026E adidas sales/EBIT use EUR 27,003m / EUR 2,300m (guide less refund); PUMA 2026E/27E use Vara consensus; On 2026E sales CHF 3,515m is guidance midpoint [model: DCF!D7, D9, D67, E67, D127] [D-030].
- 2030E margin anchors: adidas FY25 recast 8.29%; PUMA pre-reset FY21–24 recast average 7.38%; On published 2029E adjusted EBITDA lower bound 22% less FY25 D&A/sales = 17.77%. The FY21–24 average is a downside sensitivity for adidas and On [model: Summary!B21:D22] [D-046; findings/model/fixlog_phase5.md].

### 5.2 EV build (base) [model: DCF!C30:C176]

| Item | adidas EUR m | PUMA EUR m | On CHF m | cells |
|---|---:|---:|---:|---|
| PV explicit FCFF | 6,144.3 | 438.9 | 1,808.2 | [model: DCF!C30, C90, C150] |
| PV TV (Gordon) | 22,368.3 | 4,298.3 | 12,650.6 | [model: DCF!C32, C92, C152] |
| EV incl. leases (Gordon) | 28,512.6 | 4,737.2 | 14,458.8 | [model: DCF!C33, C93, C153] |
| TV / EV (Gordon / exit) | 78.45% / 80.89% | 90.74% / 93.03% | 87.49% / 81.74% | [model: DCF!C34, C41, C94, C101, C154, C161] |
| Gordon EV / exit EBITDA | 7.78x | 6.29x | 15.14x | [model: DCF!C42, C102, C162] |
| EV-to-equity deductions | 4,806.0 | 2,283.6 | −597.2 (net cash) | [model: DCF!C49, C109, C169] |
| Economic shares (m) | 172.411 | 147.209 | 334.525 | [model: DCF!C52, C112, C172] [D-037] |
| Gordon / exit / blended per share (listing ccy) | 137.50 / 158.61 / 148.05 | 16.67 / 27.28 / 21.97 | USD 53.73 / 37.46 / 45.60 | [model: DCF!C54:C56, C114:C116, C174:C176] |

- PUMA Gordon TV is 90.74% of EV, an economic risk even though the Phase 5 correction passed [model: DCF!C94; findings/verification/phase5_recheck_2026-11-26.md].

### 5.3 Scenarios (25% bear / 50% base / 25% bull) [model: Scenarios!C5:F21; D-030]

| Blended per share | bear | base | bull | weighted | TV / EV Gordon (bear/base/bull) | cells |
|---|---:|---:|---:|---:|---|---|
| adidas EUR | 100.66 | 148.05 | 200.77 | 149.38 | 75.59% / 78.45% / 80.17% | [model: Scenarios!C5:F5, C8:E8] |
| PUMA EUR | 10.01 | 21.97 | 35.30 | 22.31 | 93.72% / 90.74% / 88.96% | [model: Scenarios!C11:F11, C14:E14] |
| On USD | 36.25 | 45.60 | 56.50 | 45.99 | 85.96% / 87.49% / 88.84% | [model: Scenarios!C17:F17, C20:E20] |

### 5.4 Sensitivity (Gordon per share) [model: Sensitivity]

| | WACC ±1 pp × g grid | margin ±2 pp × WACC ±1 pp | centre | cells |
|---|---:|---:|---:|---|
| adidas EUR | 110.07–194.40 | 77.34–224.63 | 137.50 | [model: Sensitivity!B6:F10, B14:F18] |
| PUMA EUR | 11.22–27.25 | 2.19–37.09 | 16.67 | [model: Sensitivity!B23:F27, B31:F35] |
| On USD | 39.25–92.80 | 38.73–77.85 | 53.73 | [model: Sensitivity!B40:F44, B48:F52] |

- Anchor-margin ±1 pp changes base blended DCF per share to EUR 131.52–164.59 (adidas), EUR 17.54–26.40 (PUMA), USD 43.44–47.75 (On) [model: Summary!B23:D24] [D-039, D-046].

### 5.5 Reverse DCF (24-Nov price, Gordon basis) [model: Summary!B36:D39]

| | Implied FY25–30 revenue CAGR | Base CAGR | Implied 2030E margin | Base margin | cells |
|---|---:|---:|---:|---:|---|
| adidas | 10.58% | 5.85% | 9.79% | 8.29% | [model: Summary!B36:B39] |
| PUMA | 7.11% | 2.10% | 8.59% | 7.38% | [model: Summary!C36:C39] |
| On | outside grid | 10.54% | 10.39% | 17.77% | [model: Summary!D36:D39] |

- On's implied-growth search does not return a number; do not interpret the boundary as an estimate [model: Summary!D36].

---

## 6. Relative valuation (Module 8) [model: Relative; D-040, D-045]

### 6.1 Peer set (trailing TTM; EV excludes leases) [model: Relative!A5:Q11]

| Peer | GAAP | EV/Sales | EV/EBITDA | P/E | PEG | cells |
|---|---|---:|---:|---:|---:|---|
| Nike | US GAAP | 1.15x | 11.53x | 17.15x | n.m. | [model: Relative!K5:Q5] |
| ASICS | IFRS | 2.83x | 13.45x | 22.93x | 0.32 | [model: Relative!K6:Q6] |
| Deckers | US GAAP | 1.80x | 6.93x | 10.63x | 0.42 | [model: Relative!K7:Q7] |
| Lululemon | US GAAP | 0.99x | 4.37x | 8.74x | 0.38 | [model: Relative!K8:Q8] |
| Amer Sports | IFRS | 2.26x | 12.23x | 27.28x | n.m. | [model: Relative!B9, K9:Q9] |
| Anta Sports | HKFRS (IFRS-equivalent) | 2.08x | 6.90x | 11.80x | 0.55 | [model: Relative!B10, K10:Q10] |
| Median | mixed | 1.94x | 9.23x | 14.47x | 0.40 | [model: Relative!K11:O11] |

- Forward peer consensus NOT FOUND in local public copies; every peer is labelled trailing. Different accounting bases and financial year ends limit comparability [model: Relative!Q5:Q10; findings/model/fixlog_phase5.md] [D-045].

### 6.2 Subjects on 2026E base metrics [model: Relative!F16:N18]

| | EV (m) | EV/Sales | EV/EBITDA after leases | P/E | PEG | cells |
|---|---:|---:|---:|---:|---:|---|
| adidas | 30,891.9 | 1.14x | 10.89x | 19.29x | 0.65 | [model: Relative!F16:N16] |
| PUMA | 4,496.5 | 0.65x | 334.0x (n.m.) | n.m. | n.m. | [model: Relative!F17:N17] |
| On CHF | 7,491.2 | 2.13x | 13.26x | 21.56x | 0.41 | [model: Relative!F18:N18] |

### 6.3 Implied prices (listing currency) [model: Summary!B28:D32]

| | EV/Sales (reference) | EV/EBITDA | P/E | relative used | price | cells |
|---|---:|---:|---:|---:|---:|---|
| adidas EUR | 292.69 | 140.90 | 126.17 | 133.53 (2026E EBITDA/P-E avg) | 168.15 | [model: Summary!B5, B28:B32] |
| PUMA EUR | 83.54 | n.m. | n.m. | 11.74 (2027E EV/EBITDA) | 23.05 | [model: Summary!C5, C28:C32] [D-040] |
| On USD | 29.07 | 23.35 | 21.13 | 22.24 (2026E EBITDA/P-E avg) | 31.48 | [model: Summary!D5, D28:D32] |

- Peer multiple basis is trailing, subject metrics are 2026E; PUMA's 2027E fallback is not discounted back. The relative leg is 30% for each final value [model: Summary!B31:D33; Assumptions!C76:E76] [D-040, D-045].

---

## 7. Investment recommendation per company [model: Summary!B33:D58]

| | adidas | PUMA | On | cells / source |
|---|---|---|---|---|
| Model signal | HOLD | SELL | BUY | [model: Summary!B35:D35] |
| Final value vs price | EUR 144.63 vs 168.15 (−13.99%) | EUR 19.14 vs 23.05 (−16.96%) | USD 38.86 vs 31.48 (+23.45%) | [model: Summary!B5:D5, B33:D34] |
| Football-field span; 2y trading | 100.66–200.77; 134.9–258.8 | 10.01–35.30; 15.63–46.53 | 21.13–67.41; 27.26–60.15 | [model: Summary!C44:D58] |
| Market-implied vs base CAGR | 10.58% vs 5.85% | 7.11% vs 2.10% | outside grid vs 10.54% | [model: Summary!B36:D37] |
| Key risks | CFO/NI 0.54x; footwear/Europe lag; tariff refund; commitments 7,897m | 7.41x leverage; terminal concentration 90.74%; impairment gap 1.52 pp | footwear 93%; tariff refund; dual-class shares; CHF rf timing open | [model: Ratios!G47, G92, G119; Summary!B19:D19, C11, B40:D40] [findings/verification/phase5_recheck_2026-11-26.md] |
| Swing factor | 2030E margin ±1 pp: EUR 131.52–164.59 base DCF | margin ±1 pp: EUR 17.54–26.40 base DCF | margin ±1 pp: USD 43.44–47.75 base DCF; USD rate sensitivity 28.29 Gordon | [model: Summary!B23:D24, D27] |

- Group review: PUMA's 1.52 pp gap to its impairment rate and 90.74% Gordon TV/EV make the SELL sensitive to the recovery path; adidas's impairment gap uses a pre-tax proxy; On's CHF rate has the B2 source-timing limitation [model: Summary!B11:D12, B19:D19] [findings/verification/phase5_recheck_2026-11-26.md].
- Brokers are context only: adidas UBS Sell TP EUR 156; PUMA RBC TP EUR 28; On WF USD 48 / UBS USD 65 [findings/market_ir/consensus.md].

---

## 8. Slide map (10-minute deck, ~12 slides) [model: Summary; model/charts/]

| # | Title idea | Chart file (model/charts/) | 3 data points / source |
|---|---|---|---|
| 1 | Three brands, three stories | none | HOLD / SELL / BUY; −13.99% / −16.96% / +23.45%; 25-Nov-26 valuation [model: Summary!B34:D35] [D-007] |
| 2 | Industry: crowded, promotional | none | rivalry 5/5/5; PUMA buyer power 4; HOKA +15.9% [findings/market_ir/industry.md] |
| 3 | Growth divergence | 01_indexed_revenue.png | On EUR index 479.9; PUMA 107.2; CAGR 42.8% / 4.0% / 1.8% [model: Compare_EUR!G39, G38; Ratios!H108, H6, H57] |
| 4 | Strategy and credibility | none | SPACE PUMA (0, −2); adidas FY25 OP 2,056 vs 1.7–1.8bn guide; PUMA FY25 adj. EBIT −165.6 vs 520–600 guide [findings/market_ir/industry.md; findings/market_ir/guidance_adidas.md; findings/market_ir/guidance_puma.md] |
| 5 | Accounting red flags | none | PUMA supplier finance ~27% of payables; adidas CFO 751 vs NI 1,385; On FX loss −173.2 [puma-AR-FY2025, p.278; model: Recast!G59, G64; on-AR-FY2025, p.F-29/pdf185] |
| 6 | Margins | 02_margin_trends.png | GM 51.6% / 45.0% / 62.8%; adj. EBIT 8.3% / −2.3% / 12.5% [model: Ratios!G10:G14, G61:G65, G112:G116] |
| 7 | Returns (DuPont) | 03_dupont.png | ROE 23.1% / −26.8% / 13.5%; equity multiplier 3.41x vs 1.72x; ROIC 16.0% / −2.9% / 30.7% [model: Ratios!G22, G73, G124, G25, G127, G30, G81, G132] |
| 8 | Working capital and cash | 04_ccc.png | CCC 128 / 117 / 123 days; FCF after leases −369 / −773.4 / 211.0; ND/EBITDA 1.23x / 7.41x / −0.99x [model: Ratios!G39, G90, G141, G41, G92, G143; Recast!G70, G143, G216] |
| 9 | Cost of capital | 05_wacc_buildup.png | WACC 7.33% / 7.73% / 5.31%; beta 1.18 / 1.38 / 1.26; PUMA impairment gap −1.52 pp [model: Summary!B8:D11] |
| 10 | DCF scenarios | 09_scenario_values.png | weighted 149.38 / 22.31 / 45.99; PUMA Gordon TV 90.74% of EV; adidas bear–bull 100.66–200.77 [model: Summary!B16:D19, B17:B18] |
| 11 | Sensitivity and reverse DCF | 07_sensitivity_heatmap.png | implied CAGR 10.58% / 7.11% / outside grid vs base 5.85% / 2.10% / 10.54% [model: Summary!B36:D37] |
| 12 | Multiples vs peers | 08_multiples_vs_peers.png | peer EV/EBITDA median 9.23x; adidas 10.89x, On 13.26x; PUMA n.m. on 2026E [model: Relative!L11, K16:K18] |
| 13 | Football fields and verdict | 06_football_adidas.png, 06_football_puma.png, 06_football_on.png | final 144.63 / 19.14 / USD 38.86 vs price 168.15 / 23.05 / 31.48 [model: Summary!B5:D5, B33:D33] |

- All chart files named above exist in model/charts/ (checked 2026-11-26) [model/charts/].
- Timing: ~45 s per slide; merge slides 2 and 4 if needed [findings/SYNTHESIS.md, slide map].

---

## 9. Page budget (report: min 10, max 20 pages; guidelines)

| Section | Pages | Main content |
|---|---:|---|
| 0 Executive summary | 1.5 | index chart, CAGR table, signal table |
| 1 Industry and strategy | 3.0 | Porter, PESTLE, SWOT, SPACE, KSF; sentiment box (0.25) |
| 2 Accounting analysis | 3.0 | 3 item/amount/why tables + recast table |
| 3 Financial analysis | 4.0 | growth/margins, DuPont, WC, leverage, cash flow, EVA, KPIs |
| 4 Cost of capital | 1.5 | 3 assumption tables + WACC chart |
| 5 DCF | 3.0 | drivers, EV build, scenarios, sensitivity, reverse DCF |
| 6 Relative valuation | 1.0 | peer table + implied prices |
| 7 Recommendation | 1.5 | per-company verdict, risks, football fields |
| 8 Limitations / disclosures | 0.5 | §10 items |
| **Total** | **19.0** | 1 page slack |

- Whether references and an appendix count toward the 20 pages is NOT FOUND in the guidelines text. Ask the instructor, or keep them within the slack.

---

## 10. Open issues and caveats (address or disclose)

### Model issues (Phase 5 re-check) [findings/verification/phase5_recheck_2026-11-26.md]

1. **B1 On economic shares — resolved.** Class A 302.025490m + 0.1 × Class B 324.991680m = 334.524658m; valuation now uses the economic count [model: MarketData!D7:D10; DCF!C172] [D-037, D-043; findings/verification/phase5_recheck_2026-11-26.md].
2. **B2 On CHF basis — open: SNB source timing.** CHF cash flows/WACC, 1% CHF terminal growth and USD spot conversion are implemented. The base 0.53% Swiss rf is sourced from a registered 25-Nov market page; the local SNB cube's latest available print is 30-Oct 0.505%, so D-037's valuation-date SNB print is unmet [model: Assumptions!E10, E54; MarketData!B33:B34, G27] [D-037, D-043; findings/verification/phase5_recheck_2026-11-26.md].
3. **B3 target weights — resolved; impairment gap remains a review risk.** Five FY21–25 year-end observations replace spot debt weights: 10.49% / 17.51% / 0%; PUMA's model WACC is still 1.52 pp below its impairment rate [model: CostOfCapital!C26:E27, C68:E71] [D-038; findings/verification/phase5_recheck_2026-11-26.md].
4. **B4/B5 forecast drivers — resolved; terminal dependence remains a review risk.** Assumptions cite growth/margin glides, RONIC, floor and PV factor; PUMA's 2030E margin anchor is 7.38%, its Gordon TV/EV 90.74%, and ±1 pp anchor value is EUR 17.54–26.40 base DCF/share [model: Assumptions!C36:E56; Summary!C19, C21, C23:C24] [D-039, D-044, D-046; findings/verification/phase5_recheck_2026-11-26.md].
5. **B6 ERP — resolved.** Registered local Damodaran 1-Nov-2026 implied ERP is 3.79% [model: CostOfCapital!C12:E12; MarketData!B36] [D-041; findings/verification/phase5_recheck_2026-11-26.md].
6. **B7 peers and blend — resolved, with a basis limitation.** Six peers, all trailing TTM; forward consensus NOT FOUND in local public copies. PUMA uses 2027E EV/EBITDA as fallback; all three final values use 70% scenario DCF / 30% relative. Mixed accounting bases and no discounting of the PUMA fallback require disclosure [model: Relative!A5:Q11; Summary!B31:D33] [D-040, D-045; findings/verification/phase5_recheck_2026-11-26.md].
7. **B8 ratio-note citations — open: no filing source/page on observations.** Cell citations and note form pass, but the stricter findings audit requires `[source_id, page]` on observations [findings/model/ratio_notes.md; findings/verification/phase5_recheck_2026-11-26.md].
8. **M2 rate labels — resolved subject to B2.** USD 4.904% is labelled a memo sensitivity, while CHF 0.53% is the base rf [model: MarketData!B32:B34; CostOfCapital!E11] [D-037, D-043; findings/verification/phase5_recheck_2026-11-26.md].
9. **M3 PUMA interim PP&E — resolved.** 30-Sep-26 is `NOT FOUND`, and fixed-asset turnover uses FY21–25 only [model: Recast!H107; findings/verification/phase5_recheck_2026-11-26.md].
10. **Formula literal — open.** `Checks!D159` embeds the 96-observation target in a formula; verifier formula-literal check fails, while 155/155 model identity checks pass [model: Checks!D159; findings/verification/phase5_recheck_2026-11-26.md].
11. **Consensus timing / commitments.** adidas/PUMA consensus pre-dates Q3; sponsorship commitments remain outside base net debt with the optional capitalisation switch off [findings/market_ir/consensus.md; model: Assumptions!C79:E80] [D-025, D-030].
12. **Workbook cache.** Recalculate in Excel before taking screenshots; `.vals.pkl` contains the verified computed results [D-034; findings/verification/phase5_recheck_2026-11-26.md].

### Data and accounting caveats
10. PUMA FY21–25 growth/CAGR mixes bases (FY24–25 continuing ops vs FY21–23 incl. PUMA United) [D-016].
11. NI includes discontinued ops (adidas FY21–23 Reebok; PUMA FY24–25), which distorts DuPont and CFO/NI [findings/model/ratio_notes.md].
12. Q3/9M-26 cash flow is NOT FOUND for adidas and PUMA. On Q3 detail is limited to the release [STATE, Open questions].
13. PUMA adjusted EBIT keeps tariff refunds; the model strips them [findings/filings/puma_accounting_summary.md] [D-026].
14. On adj. EBITDA: company 567.0 vs model 504.4 (definitions differ: SBC + FX add-back). Always pair with IFRS [findings/filings/on_accounting_summary.md; model: Recast!G161].
15. On FY25 lease payments: note 65.9 vs CF 69.9. The gap is in the source [STATE].
16. Not disclosed / NOT FOUND:
    - BCG relative market share
    - guidance-revision counts
    - On impairment WACC
    - PUMA store count
    - PUMA covenants
    - On inventory ageing
    - Google Trends series
    - broker PDFs
    - Sources: [STATE; findings/market_ir/*; findings/filings/*_accounting_summary.md]
17. Swiss 10-year base source is locally registered but dated 25-Nov; SNB local cube has no 24-Nov observation. The Damodaran Nov-2026 ERP has a registered local copy [D-041, D-043; findings/verification/phase5_recheck_2026-11-26.md].
18. Ledger status per the Phase 3 re-run (2026-11-26): 27/32 PASS, 5 low-severity FAILs open [findings/verification/phase3_rerun_2026-11-26.md].
    - V: FY21–25 and H1-26 for all three companies, plus On Q3-26.
    - Still E: adidas and PUMA Q3-26 (no Q3 cash flow).
    - Open FAILs: F1 duplicate SOURCES ids; F2 net-debt statement code; F3 metric-name mapping; F4 PUMA 147.21m shares and the On YCharts cap are web-only.
    - F5: the PUMA Deviate Nitro 3 "85/100" must not be used.
    - F4 also confirms that On Class B is 324,991,680 in on-IR-Q3-2026-MDA; B1 is now resolved [findings/verification/phase5_recheck_2026-11-26.md].
19. Sentiment figures are not in facts.csv. Register any figure before quoting it. Sample limits are in §1.8.

### Writing and process caveats
20. Do not reuse sample-report wording, tables or charts [references/sample_reports.md].
21. Every number in the report needs a citation back to facts.csv or the model; the Phase 5 results above are refreshed from `model/.vals.pkl` [CLAUDE.md; findings/verification/phase5_recheck_2026-11-26.md].

---

## 11. Decisions the group must review and defend in Q&A [D-037–D-040; findings/model/fixlog_phase5.md]

| Decision | Chosen basis and alternative | Effect on value and signal | source |
|---|---|---|---|
| D-037 On currency | CHF cash flows at CHF WACC, 1% CHF g, then USD spot conversion; alternative: old USD discount rate/2% growth | Current CHF-basis Gordon USD 53.73 vs old USD-basis Gordon sensitivity USD 28.29. Combined Phase 5 final USD 27.82 HOLD → USD 38.86 BUY; B2 source timing stays open. | [model: DCF!C174; Summary!D27, D33:D35] [D-037, D-043; findings/model/fixlog_phase5.md] |
| D-038 WACC weights | Five FY21–25 year-end target debt weights; alternative: 24-Nov spot weights | PUMA debt weight 43.49% spot → 17.51% target; WACC 6.80% pre-fix → 7.73% current. Combined Phase 5 final EUR 27.07 BUY → EUR 19.14 SELL; rate change alone is not isolated. | [model: CostOfCapital!D24, D26:D27; Summary!C33:C35] [D-038; findings/model/fixlog_phase5.md] |
| D-039 forecast anchors | Documented 2028E–30E glides; D-046 selects company target, FY25 recast, or PUMA pre-reset average; alternative: earlier undocumented margin paths or mechanical FY21–24 average | D-046 anchor change alone: adidas EUR 130.66 SELL → 144.63 HOLD; On USD 25.16 SELL → 38.86 BUY; PUMA remains EUR 19.14 SELL. PUMA TV/EV remains 90.74%. | [model: Summary!B19:D21, B33:D35] [D-039, D-044, D-046; findings/model/fixlog_phase5.md] |
| D-040 peers and weights | Six trailing peers and 70% DCF / 30% relative for all; alternative: four peers and PUMA 100% DCF | PUMA current DCF leg EUR 22.31 and relative leg EUR 11.74 blend to EUR 19.14 SELL. Combined Phase 5 final EUR 27.07 BUY → 19.14 SELL; peer and weight effect alone is not isolated. | [model: Summary!C16, C31:C35; Relative!A5:A11] [D-040, D-045; findings/model/fixlog_phase5.md] |

- Before/after figures in the fixlog combine rate, forecast, peer and share-count corrections; only the D-046 anchor table isolates its later anchor revision [findings/model/fixlog_phase5.md].
