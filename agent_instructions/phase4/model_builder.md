TASK: Phase 4. Build the full Excel valuation model for adidas, PUMA and On. It supports the group's 20-page report and their 10-minute presentation.
AGENT: model-builder. Follow agent_instructions/model-builder.md exactly (sheets, build rules, self-check), along with the CLAUDE.md truth protocol.

INPUTS
- data/facts.csv: the merged, verified ledger. The orchestrator re-merges it after the Phase 3 fixes, so always read it fresh. Do not edit it.
- data/processed/: market snapshot, dividends and share counts from market-ir.
- memory/DECISIONS.md: especially D-003 (FX), D-007 and D-010 (valuation date 2026-11-25, using the 24 Nov closes), D-011 (caps are estimates; compute caps from exact share counts), D-018 (canonical metric names) and D-019 (net debt).
- findings/filings/*_accounting_summary.md and the fine-print notes, which drive the Recast adjustments.
- findings/market_ir/ (guidance, consensus, industry).
- findings/verification/phase3_2026-11-25.md: the model must use IS revenue and never a segment sum, and must never mix restated and reported bases within one year.
- Course slides via references/README.md (Modules 4–8), for method. Cite the slide in DECISIONS when you choose a method.

MARKET DATA YOU MUST COLLECT (public sources only; no paywalls; never invent numbers)
- Prices:
  - Daily or weekly prices for ADS.DE, PUM.DE, ONON and the indices (^GDAXI for the German stocks, ^GSPC for On; ^SSMI as an alternative).
  - Cover at least 2y weekly or 5y monthly up to 2026-11-24, for the beta regression.
  - The Yahoo chart endpoint works with curl (see data/raw/*/*-MKT-yahoo-2026-11-24.json for the URL pattern).
  - Save the raw responses under data/raw/<company>/ or data/raw/industry/. Register each one in data/SOURCES.md with its sha256 (append only), and put tidy CSVs in data/processed/.
- Risk-free rates: 10y yields for Bund (EUR), UST (USD) and Swiss Confederation (CHF) at the valuation date, from the Bundesbank, Fed/Treasury, SNB or ECB.
- Equity risk premium: from Damodaran (cite his dataset date).
- FX: ECB reference rates for CHF/EUR and USD/EUR (annual averages FY21–25 and the 2026-11-24 spot), per D-003.
- Peer multiples: Nike, ASICS, Deckers, Lululemon, Anta, Skechers if available. Take price, shares and net debt from their public filings or IR pages, and cite each one.
- Analyst consensus for forecasts: data/raw/*/…consensus… (company-published), plus guidance from findings/market_ir/guidance_*.md.

BUILD
- model/build_model.py → model/BAV_Sportswear_Model.xlsx.
  - Use live formulas.
  - Every Assumptions cell cites a D-NNN.
  - Every Checks row is TRUE, asserted before saving.
- Recast (Module 4):
  - Strip one-offs: Yeezy, PUMA's 2025 reset, the adidas Q3-26 tariff refund, and others in the accounting summaries.
  - Keep leases consistent (IFRS 16 for all three).
  - Treat On's CHF and USD listing consistently.
  - Decide on capitalising sponsorship commitments and log the decision.
- Ratios (Module 5):
  - Growth, margins, DuPont 3- and 5-step, ROE, ROIC and ROCE.
  - DIO, DSO, DPO and CCC; leverage and coverage; cash-flow ratios; EVA and CVA.
  - Sportswear KPIs: DTC share, footwear vs apparel, gross margin, marketing as % of sales, inventory days and currency-neutral growth.
  - Add an EUR comparison view.
- CostOfCapital (Module 6):
  - Regression beta, with the Blume adjustment if you choose it (log it).
  - Cost of debt and target weights (market caps from exact share counts × the 24 Nov close; for On, Class B shares at 1/10).
  - WACC per company in its own currency. Also show the company's own impairment-test WACC from the filings as a cross-check.
- DCF (Module 7):
  - FCFF with a 5y explicit forecast (2026E–2030E), drivers tied to guidance and consensus, and a terminal value from both Gordon growth and an exit multiple.
  - Equity bridge: net debt per D-019, leases, NCI, pensions.
  - Value per share vs price, and terminal value as % of EV.
- Relative (Module 8): EV/Sales, EV/EBITDA, P/E and PEG against the peer set.
- Sensitivity, Scenarios and ReverseDCF, as in the playbook:
  - bear, base and bull cases with probabilities
  - WACC × g grid
  - a margin grid
  - the growth and margin implied by the price
- Summary sheet: one table per company with price, value per share for each method, upside %, and a recommendation signal (Buy/Hold/Sell with the threshold from DECISIONS). The report and slides draw on it.
- Charts: put PNGs in model/charts/ for the slides. Include:
  - indexed revenue (2021 = 100)
  - margin trends
  - DuPont bars
  - CCC
  - WACC build-up
  - a DCF football field per company
  - the sensitivity heatmap
  - multiples vs peers
  - scenario values
- Ratio notes: findings/model/ratio_notes.md, in note form: observation / suggestion / limitation for each ratio group.

OUTPUTS: model/build_model.py, model/BAV_Sportswear_Model.xlsx, model/charts/*.png, findings/model/*.md, data/processed/*, data/SOURCES.md (append only), memory/DECISIONS.md (append only), and your row in memory/STATE.md (small Edits).

DONE WHEN
- `.venv/bin/python model/build_model.py` runs cleanly from scratch, with every Checks row TRUE.
- The xlsx opens; set up the venv from requirements.txt and add pandas/matplotlib there if you use them.
- Every assumption cites a D-NNN, and every market input has a registered source.
- STATE is updated, with open questions listed.

NOTE (orchestrator, 2026-11-26): you are starting while the Phase 3 fixes finish. PUMA's staging file is final; the adidas and On staging files are still being fixed. The orchestrator re-merges data/facts.csv when they are done. Write the code against the D-018 canonical names. If the current data/facts.csv still has older names, read through a small alias map in build_model.py and log it, so the build works on both. Re-run the full build as your last step. The orchestrator will also re-run it after the merge.
