# DECISIONS — assumptions and judgement calls

Use this format for each entry: `D-NNN | date | agent | decision | why | affects`.

Never delete an entry. To change a decision, add a new entry that says which one it supersedes.

- **D-001** | 2026-11-25 | orchestrator
  - **Decision:** the industry is sportswear, and the companies are adidas AG, PUMA SE and On Holding AG.
  - **Why:** all three report under IFRS with a January–December year, so periods line up; all are prestigious; and their groups have only a shallow layer of subsidiaries. Nike (May year-end) and Lululemon (year-end around 1 Feb) were rejected because their periods don't match.
  - **Affects:** everything.
- **D-002** | 2026-11-25 | orchestrator
  - **Decision:** the analysis window is FY2021–FY2025 actuals, plus the 2026 H1 and Q3 interim results.
  - **Why:** the guidelines require 5 years of listing history, and On IPO'd in September 2021.
  - **Affects:** filings, model.
- **D-003** | 2026-11-25 | orchestrator
  - **Decision:** `facts.csv` keeps each company's native currency. For cross-company comparisons, P&L and cash-flow items are converted at the annual average EUR rate and balance-sheet items at the year-end rate.
  - **Why:** this is the standard translation convention.
  - **Affects:** model.
  - **Still open:** the FX rate source (ECB reference rates suggested).
- **D-004** | 2026-11-25 | orchestrator
  - **Decision:** agents produce evidence, numbers and notes only. The group writes all report and slide prose.
  - **Why:** the Turnitin AI-content rule in the guidelines.
  - **Affects:** all agents.
- **D-005** | 2026-11-25 | orchestrator
  - **Decision:** the report follows the section scope of the sample reports (see `references/sample_reports.md`), within a 20-page cap.
  - **Why:** the samples show what this professor's past groups covered. Our edge is deeper analysis of the fine print in the notes.
  - **Affects:** market-ir (adds PESTLE, SWOT, SPACE, BCG and Porter scores), model (adds scenarios and reverse DCF), filings (adds the accounting summary table), synthesis.
- **D-006** | 2026-11-25 | orchestrator
  - **Decision:** On's EDGAR filings are stored as `.htm`. On's IR-site annual-report PDFs (on-AR-FY2021…FY2025) are the page-cited reading copy, with the 20-F .htm as the SEC-filed cross-check. Only R1–R26 were downloaded; extras X1–X8 wait until needed.
  - **Why:** EDGAR serves iXBRL HTML, which has no printed page numbers. The PDF bundles the 20-F and gives citable pages.
  - **Affects:** filings (citation pages for On), verifier.
- **D-007** | 2026-11-25 | orchestrator
  - **Decision:** the valuation date is 2026-11-25. Market data uses the last close on or before that date. On's market data is in USD (NYSE: ONON) and its financials are in CHF.
  - **Why:** this is the date the analysis runs, and it comes after the Q3-2026 releases (adidas, PUMA and On all reported Q3 by 2026-11-10).
  - **Affects:** market-ir (prices and market caps), model (WACC, DCF, multiples).
- **D-008** | 2026-11-25 | orchestrator
  - **Decision:** Phase 2 runs agents in parallel, so each one writes facts to its own staging file instead of `data/facts.csv`:
    - filings: `findings/filings/facts_<company>.csv`
    - market-ir: `findings/market_ir/facts_mkt.csv`
  - The orchestrator merges the staging files into `data/facts.csv` and runs the validator. Codex agents report their status in `findings/<lane>/STATUS.md`, and the orchestrator copies it into STATE.
  - **Why:** five writers working at once would clobber the shared files. This also follows the user's instruction to put Codex CLI (gpt-6-sol and gpt-6.1-terra) on the non-critical tasks.
  - **Affects:** Phase 2 workflow only.
- **D-009** | 2026-11-25 | filings-analyst (adidas)
  - **Decision:** fact-ledger conventions used in `findings/filings/facts_adidas.csv`:
    - Cash-flow items keep the sign as printed (outflows negative); IS expense lines are positive as printed.
    - EPS and DPS: unit `units`, currency `EUR`, note "EUR per share". Non-monetary rows (%, headcount, share counts, ratios) use currency `n/a`; leverage ratios use unit `units` with note "ratio (x)".
    - Each AR's current-year column is `reported`. A prior-year column from the next AR is added as `restated` only if it differs from the original (zero-value new lines skipped), with the reason in `note`.
    - Interim balance sheets: 30 Jun -> period `H1`, 30 Sep -> period `Q3`; 9-month P&L -> `9M`; Q2 standalone P&L -> `Q2`. Prior-year interim comparatives are kept as `reported` from the 2026 document.
    - Company-defined KPIs (EBITDA, operating working capital, adjusted net borrowings, "capital expenditure" KPI, Yeezy/one-off amounts, tariff refund) are `non-IFRS`; the IFRS pairs (operating_profit, capex_ppe/capex_intangibles, borrowings) are in the same file.
    - Goodwill discount rates: FY2021-22 are after-tax, FY2023+ pre-tax (as disclosed); FY2023 AR's pre-tax 2022 rates stored as `restated`.
    - Segment metrics: `seg_revenue_<segment>`, `seg_gross_profit_<segment>`, `seg_operating_profit_<segment>`; product: `revenue_footwear/apparel/accessories`; channel: `revenue_wholesale/revenue_dtc`.
  - **Why:** consistent, machine-checkable rows across years and companies; restated values preferred for modelling per CLAUDE.md.
  - **Affects:** orchestrator merge, model-builder (sign handling, which basis to pick), verifier.
