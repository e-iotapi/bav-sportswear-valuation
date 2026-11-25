TASK: Phase 5. Independently audit the Excel model and the findings, before the group writes the report and slides.
AGENT: verifier. Follow agent_instructions/verifier.md, check 5 (model audit) in full plus check 6 (findings audit) for findings/model/, along with the CLAUDE.md truth protocol.
INPUTS:
- model/build_model.py, model/prep_market_data.py and model/notes_and_charts.py
- model/BAV_Sportswear_Model.xlsx (live formulas; the computed values are in model/.vals.pkl, a dict keyed by (SHEET_UPPER, cell))
- data/facts.csv, data/processed/*, data/SOURCES.md
- memory/DECISIONS.md, D-023 to D-036
- findings/model/ratio_notes.md and model/charts/
CHECKS:
1. Rebuild from scratch: `.venv/bin/python model/build_model.py`. It must run cleanly with every Checks row TRUE.
2. The Inputs sheet ties to facts.csv. Sample at least 50 cells across all companies and years, and every value the DCF bridge uses.
3. No hardcoded numbers inside formulas, apart from structural constants such as 1 or 12. Grep the generated formulas.
4. Every Assumptions cell cites a D-NNN, and that entry exists and says the same thing.
5. Every market input has a registered source with a local copy: prices, risk-free rates, ERP, FX, peers and consensus. Recompute the betas from data/processed/prices_weekly_2y.csv.
6. Economic sanity. Flag anything implausible, with evidence. Specifically:
   - PUMA's WACC of 6.8% with beta 1.385. Check rf, ERP, the debt weight and the cost of debt, and whether it is consistent with PUMA's own impairment-test WACC in its filings.
   - PUMA's terminal value at 93% of EV. Is the base case driven by a recovery assumption?
   - On's WACC of 9.8%. Which currency is it in? It must match the cash-flow currency (CHF), with a consistent rf and inflation basis.
   - The On equity bridge: Class B shares at 1/10, the USD/CHF conversion and the D-019 net cash incl. leases at 30 Sep.
   - adidas: the one-offs stripped in Recast (Yeezy, tariff refund), and no double counting.
   - Terminal growth below nominal GDP in each currency, and consistent with the inflation embedded in rf.
   - The relative-valuation peer set and the date of each multiple.
   - The Buy/Hold/Sell thresholds (D-033) and the weights.
7. The chart PNGs match the model values: spot-check the football fields and the sensitivity grid.
8. Ratio notes (findings/model/ratio_notes.md) are cited and in note form.
OUTPUTS:
- findings/verification/phase5_2026-11-26.md: a table with the columns check | target | result | evidence | owner, plus a list of material issues ranked by their impact on value per share.
- memory/STATE.md (small Edits): your row, plus Blockers listing every FAIL with its owner (model-builder).
Do NOT edit the model, facts.csv or other agents' files.

ALSO, from the Phase 3 re-run (findings/verification/phase3_rerun_2026-11-26.md), confirm that the model handles:
- F2: the net-debt statement code (KPI vs BS)
- F3: residual name differences (`current_assets` vs `total_current_assets`, `_non_current_`, and the per-company product/channel/region names)
- F4: market caps computed from exact filing share counts (On = 302,025,490 Class A + 0.1 × 324,991,680 Class B at 30 Sep). The PUMA count must come from a filing, not the web-only 147.21m.
State PASS or FAIL for each.
