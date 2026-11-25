# Market and IR status

- **Status:** staged for orchestrator review; five playbook areas covered, with explicit `NOT FOUND` gaps.
- **Validation:** staged `facts_mkt.csv` passed `scripts/validate_facts.py` against the combined existing and staged source IDs: 10 rows, 0 errors.
- **Files written:** `guidance_adidas.md`, `guidance_puma.md`, `guidance_on.md`, `narrative_adidas.md`, `narrative_puma.md`, `narrative_on.md`, `consensus.md`, `industry.md`, `facts_mkt.csv`, `sources.md`, `decisions_proposed.md`, `STATUS.md`; `data/processed/market_snapshot_2026-11-24.csv`, `dividends_FY2021_FY2025.csv`, `share_counts_snapshot.csv`, `market_data_notes.md`.
- **Open question, blocking y:** exact 2026-11-24 share counts and finalized market caps for adidas/PUMA if the model requires unqualified spot caps; current staged figures are labelled estimates.
- **Open question, blocking n:** exact number of annual guidance revisions FY2021–FY2026, especially older years; at-least counts and `NOT FOUND` labels are in guidance notes.
- **Open question, blocking n:** category relative market shares for formal BCG quadrants; current BCG section lists only category observations.
- **Open question, blocking n:** post-Q3 company-published consensus snapshot; current adidas/PUMA IR figures pre-date Q3 releases, and On company consensus NOT FOUND.
- **Open question, blocking n:** ONON USD/CHF/EUR valuation-date FX rate; model builder to source dated rate under D-003.
- **Next step:** orchestrator merges source rows and staged market facts into shared ledgers, validates them, and reviews proposed decisions; model builder uses 24 Nov closes and explicitly estimated caps.
