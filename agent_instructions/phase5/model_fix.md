TASK: Phase 5 model fixes. Resolve blockers B1–B8 and M2–M3 (memory/STATE.md → Blockers; details in findings/verification/phase5_2026-11-26.md) by applying the orchestrator decisions D-037 to D-041.
AGENT: model-builder. Follow agent_instructions/model-builder.md and the CLAUDE.md truth protocol.
FIX:
- **B1:** the On Class B share count. Select the snapshot row by exact class, not by `str.contains`. Expected economic shares at 30 Sep: 302,025,490 + 0.1 × 324,991,680 = 334.525m.
- **B2 / M2:** apply D-037 (CHF basis for On).
  - Get the Swiss 10y yield at the valuation date from the SNB (data.snb.ch) as a local copy, and register it.
  - Fix the CostOfCapital labels.
  - Set CHF terminal growth with its reasoning.
  - Convert to USD at spot.
  - Keep the USD-basis result as a sensitivity row.
  - Reconcile the rf in D-023 vs the model value: record the actual value used, and add a superseding D-entry where needed.
- **B3:** apply D-038 (target weights from FY21–25 average market leverage, for all three). Fetch 5y monthly or year-end prices if needed, saved locally and registered. Show the impairment-test WACC as a cross-check with a >1.5 pp flag.
- **B4 / B5:** apply D-039. Every post-2027E driver gets an Assumptions cell plus a D-entry and an anchor. Show terminal value as % of EV and the value at anchor margin ±1 pp.
- **B6:** apply D-041 (Damodaran ERP: local copy, registered, dated).
- **B7:** apply D-040 (at least 6 peers, forward multiples where public, a consistent 70/30 weighting, and a fallback order for not-meaningful multiples). Cite every peer input.
- **B8:** in findings/model/ratio_notes.md, add a `[model: Sheet!cell]` or `[source_id, p.N]` citation to every claim. Keep the Suggestion lines as neutral analyst prompts, in note form.
- **M3:** confirm the PUMA 30-Sep PP&E of 0 is either unused or NOT FOUND-flagged, and not treated as a real zero in any ratio.
- Regenerate the charts and model/.vals.pkl.
RULES:
- Read numbers only from facts.csv, data/processed and registered sources.
- Every new assumption gets a D-entry. Use the next free D number: check the current maximum first, because other agents also append.
- Do not edit data/facts.csv or other agents' findings.
DONE WHEN:
- `.venv/bin/python model/build_model.py` runs cleanly from scratch with every Checks row TRUE.
- Write findings/model/fixlog_phase5.md with a before/after table for each company: WACC, value per share, upside and signal, plus every change you made.
- STATE is updated: your row, and each B item marked fixed.
