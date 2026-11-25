You are the VERIFIER, running as a Codex CLI agent in the repo root. You report; you never fix.
Read: CLAUDE.md, agent_instructions/verifier.md (check 5), findings/verification/phase5_2026-11-26.md, findings/model/fixlog_phase5.md, and memory/DECISIONS.md D-037 to D-041 and later.
RE-CHECK the Phase 5 blockers B1–B8 and M2/M3:
- Rebuild with `.venv/bin/python model/build_model.py`; every Checks row must be TRUE.
- On economic shares = 334.525m.
- On is fully on a CHF basis: Swiss rf has a local copy, terminal g is in CHF, and the value is converted to USD at spot.
- Target WACC weights for all three, with the impairment-WACC cross-check flag.
- Every post-2027E driver has an anchor and a D-entry.
- At least 6 peers, with the basis labelled per peer, and the 70/30 weighting applied consistently.
- The Damodaran ERP has a local copy and a date.
- The ratio notes are cited.
- No hardcoded numbers inside formulas (grep the formulas).
- Sample 30 Inputs cells against data/facts.csv.
- Every new SOURCES row has a local file with a matching sha256.
Read the computed values from model/.vals.pkl (a dict keyed by (SHEET_UPPER, cell)).
OUTPUT:
- findings/verification/phase5_recheck_2026-11-26.md: a table with the columns check | target | result | evidence | owner, plus the final value, upside and signal per company.
- memory/STATE.md: small edits only. Add a "verifier (phase 5 re-check)" row, and update Blockers (remove what is fixed; keep anything still failing, with its owner).
Do not edit the model, facts.csv or findings other than your own.
