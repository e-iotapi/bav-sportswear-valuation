# Phase 5 model fix log (2026-11-26)

Baseline: the pre-fix workbook and `model/.vals.pkl` in git immediately before the Phase 5 partial edit (`2e3dd33^`). After: rebuilt workbook and `model/.vals.pkl` in the current working tree. All per-share values are in listing currency (EUR for adidas/PUMA, USD for On). These are *combined* effects of the rate, forecast and peer changes, not isolated effects of a single fix.

| Company | WACC before → after | Final value/share before → after | Upside before → after | Signal before → after |
|---|---:|---:|---:|---|
| adidas | 7.46% → 7.33% | EUR 174.04 → 130.66 | +3.50% → −22.30% | HOLD → SELL |
| PUMA | 6.80% → 7.73% | EUR 27.07 → 19.14 | +17.43% → −16.96% | BUY → SELL |
| On | 9.84% → 5.31% | USD 27.82 → 25.16 | −11.62% → −20.07% | HOLD → SELL |

## Changes and checks

- **B1:** Exact On class selection in `share_counts_snapshot.csv`. Class A = 302,025,490 and Class B = 324,991,680; economic shares = 334.524658m [model: MarketData!D7] [model: MarketData!D8] [model: MarketData!D10]. Class B economic weight is 0.1 [model: MarketData!D9].
- **B2 / M2:** On's base is CHF cash flows at CHF WACC, CHF terminal growth 1%, then USD conversion at ECB spot. The old USD rate/growth basis is a labelled sensitivity [model: Summary!D26]. CostOfCapital labels now match the CHF basis. Actual UST input is 4.904%, correcting D-023's 4.84% statement. The SNB replacement cube `rendeiduebd` was downloaded and registered; its latest published 10-year CHF print at the valuation date is 0.505% on 30-Oct-2026. There is no SNB 24-Nov print. The base uses the registered 25-Nov Trading Economics page's 0.53% quote, described there as holding steady, and shows SNB and OECD as cross-checks (D-043). This is a source-timing limitation, not a same-day SNB observation.
- **B3:** WACC debt weights now average the five FY2021–25 year-end market D/(D+E) observations, with net debt including leases and year-end share counts. The daily price files are local and registered. Spot weights remain memo only. Target debt weights are adidas 10.49%, PUMA 17.51%, On 0% [model: Summary!B10] [model: Summary!C10] [model: Summary!D10]. Company's impairment-test rate and model gap are shown; adidas and PUMA are both flagged above the 1.5 pp threshold [model: Summary!B12] [model: Summary!C12]. adidas uses a pre-tax proxy for comparison, so its flag is less comparable than PUMA's post-tax flag. On impairment WACC is NOT FOUND.
- **B4 / B5:** Post-2027E growth glides to the terminal rate in 2031; adjusted EBIT margin glides to each company's normalised FY2021–24 recast average in 2030. PUMA's anchor is 7.38% [model: Summary!C21]. RONIC is anchored to average historical ROIC. The 2 pp WACC-growth check floor and optional 0.75 commitments PV factor are cited in D-044. Terminal value % of enterprise value is shown [model: Summary!B19] [model: Summary!C19] [model: Summary!D19], with full DCF blocks at anchor margin ±1 pp [model: Summary!B22] [model: Summary!C22] [model: Summary!D22] [model: Summary!B23] [model: Summary!C23] [model: Summary!D23]. PUMA's Gordon terminal value remains 90.7% of EV, an economic sensitivity for group review.
- **B6:** The locally saved Damodaran `ERPbymonth.xlsx` supplies the 1-Nov-2026 implied ERP of 3.79%, replacing the unarchived Jan value of 4.23% [model: CostOfCapital!C12]. Registered source and sha256 are in `data/SOURCES.md`.
- **B7:** Six peers now appear, each with separate registered chart-price and fundamental source IDs (plus FX for Anta) and a labelled trailing basis. Forward consensus in the available public copies is NOT FOUND, so forward multiples are not represented as observed. PUMA's non-meaningful 2026E multiples use 2027E EV/EBITDA [model: Summary!C31]. The Summary uses 70% scenario-weighted DCF / 30% relative for every company, with a missing-relative check that fails rather than silently dropping the leg [model: Summary!B32] [model: Summary!C32] [model: Summary!D32].
- **B8:** `ratio_notes.md` is regenerated with a cell citation on each observation, neutral suggestion and limitation line; the Notes sheet uses the same content.
- **M3:** PUMA 30-Sep-2026 PP&E is absent from the ledger and now displays `NOT FOUND` [model: Recast!H107]. Fixed-asset turnover is calculated for FY2021–25 only, so the missing interim input is not used as a zero in a ratio.
- The omitted `build_anchorsens()` call was restored before Summary formulas reference its blocks. The final rebuild reported **155/155 Checks TRUE** (including three relative-leg checks), no recalculation error values, and regenerated all charts plus `model/.vals.pkl`.

## Source and judgement limits

- The SNB source is month-end. A same-day 24-Nov SNB yield cannot be produced from this cube; the model's 0.53% CHF rate uses the registered market page. This remains open against the strict SNB-at-valuation-date wording of D-037.
- Peer fundamentals are Yahoo aggregation with mixed IFRS/US GAAP and varying balance-sheet dates; forward multiples remain NOT FOUND. The 2027E PUMA fallback is not discounted back. The group should review the three SELL signals alongside these limitations, the impairment flags and PUMA's terminal-value concentration.

## D-046 anchor change

- **Source review:** On's Investor Day sets FY2029 gross margin at 65%+ and adjusted EBITDA margin at 22%+ [on-IR-investor-day-2026, PDF p.143]. The model uses the 22% lower bound, less FY2025 D&A/sales: CHF 127.4m [on-AR-FY2025, p.F-7/pdf163] / CHF 3,014.0m sales [on-AR-FY2025, p.F-4/pdf160]. This yields a 17.77% adjusted EBIT anchor. The 22%+ is a company ambition, not a guaranteed result; the lower-bound conversion is a model choice under D-046.
- **adidas:** numeric medium-term operating-margin target **NOT FOUND** in the reviewed FY2024/FY2025 annual reports [adidas-AR-FY2024, PDF p.392; adidas-AR-FY2025, PDF p.342] or Q3-2026 release [adidas-IR-Q3-2026-release, n.p.]. The FY2025 report says “low double-digit” by 2028, but supplies no point value. D-046 rule 2 uses FY2025 recast EBIT/sales: €2,056m / €24,811m [adidas-AR-FY2025, p.311].
- **PUMA:** numeric medium-term EBIT-margin target **NOT FOUND** in the FY2025 annual report [puma-AR-FY2025, PDF p.271] or Q3-2026 release [puma-IR-Q3-2026-release, n.p.]. The report says “slightly above a mid-single-digit percentage range,” without a point value. The FY2025 reset distorts that year's margin, so D-046 rule 3 retains the pre-reset FY2021–24 recast average. Source rows: [puma-AR-FY2021, p.218], [puma-AR-FY2022, p.255], [puma-AR-FY2023, p.277], and restated FY2024 [puma-AR-FY2025, p.233].
- `Assumptions` now shows the target, D&A conversion, historical average, chosen anchor and company-specific source/rule. `Summary` labels the FY2021–24 average as a downside sensitivity; PUMA's historical average is also its base anchor. Rebuilt workbook, `model/.vals.pkl`, notes and charts; **155/155 Checks TRUE**, no formula error values.

| Company | Anchor margin before → after | Value/share before → after | Upside before → after | Signal before → after | Gordon terminal value / EV before → after |
|---|---:|---:|---:|---|---:|
| adidas | 7.08% → 8.29% | EUR 130.66 → 144.63 | −22.30% → −13.99% | SELL → HOLD | 77.05% → 78.45% |
| PUMA | 7.38% → 7.38% | EUR 19.14 → 19.14 | −16.96% → −16.96% | SELL → SELL | 90.74% → 90.74% |
| On | 8.72% → 17.77% | USD 25.16 → 38.86 | −20.07% → +23.45% | SELL → BUY | 83.47% → 87.49% |
