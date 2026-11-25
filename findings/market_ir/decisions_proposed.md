# Proposed decisions for orchestrator

- **D-NNN** | 2026-11-25 | market-ir
  - **Decision:** use the completed 2026-11-24 close for all three listings at the 2026-11-25 valuation cut-off; retain native trading currencies, EUR for ADS/PUM and USD for ONON.
  - **Why:** 25 Nov quotes were intraday during extraction; D-007 requires a completed close on or before the valuation date.
  - **Affects:** market snapshot, WACC, DCF, multiples. [adidas-MKT-2026-11-24, Historical Data; puma-MKT-2026-11-24, Historical Data; on-MKT-2026-11-24, Historical Prices]
- **D-NNN** | 2026-11-25 | market-ir
  - **Decision:** label adidas and PUMA 24 Nov market caps as estimates because the cited share counts are not exact as-of-date counts; use On's historical vendor cap with a Class B economic-rights cross-check.
  - **Why:** prevents false precision; On Class B shares have one tenth Class A economic rights.
  - **Affects:** peer market multiples and implied equity values. [adidas-Q3-2026, share section; puma-MKT-statistics-2026-11-25, Share Statistics; on-IR-Q3-2026-MDA, Capital Management p. 16; on-MKT-cap-2026-11-24, historical table]
- **D-NNN** | 2026-11-25 | market-ir
  - **Decision:** treat Porter and SPACE scores as explicit analyst judgments, and withhold formal BCG quadrant labels until relative market-share evidence exists.
  - **Why:** these frameworks are interpretation; category share data are NOT FOUND.
  - **Affects:** Module 2 strategy analysis. [industry.md, framework tables]
