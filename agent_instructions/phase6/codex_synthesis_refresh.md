You are refreshing findings/SYNTHESIS.md, running as a Codex CLI agent in the repo root. The draft was written before the Phase 5 model fixes.
Read: CLAUDE.md (truth protocol: note form only, no report prose, never invent numbers), findings/SYNTHESIS.md, findings/model/fixlog_phase5.md, findings/verification/phase5_recheck_2026-11-26.md and memory/DECISIONS.md D-037 onwards.
DO:
1. Re-read every model-derived number in SYNTHESIS (§0 executive summary, §3 where it uses Ratios, §4 cost of capital, §5 DCF, §6 relative, §7 recommendation, §8 slide map). Take them from model/.vals.pkl, a pickle dict keyed by (SHEET_UPPER, cell); load it with `.venv/bin/python`. Update every one of them.
2. Remove the "(pending P5 audit)" tags only for values the phase 5 re-check marked PASS. Keep a tag such as "(open: <reason>)" on anything still failing.
3. Rewrite the Phase 5 items in §10 open issues: mark each one resolved or open, citing D-037 to D-041.
4. Add a short §11, "Decisions the group must review and defend in Q&A": D-037 (On on a CHF basis), D-038 (target WACC weights), D-039 (forecast anchors) and D-040 (peers and weights). For each, give the alternative and its effect on value and signal, citing the fixlog before/after table.
5. Check that the chart files listed in the §8 slide map exist in model/charts/.
Keep the bullets and tables format, and keep a citation on every line.
Edit ONLY findings/SYNTHESIS.md. When you finish, also write findings/STATUS_synthesis.md with: what changed, and any numbers you could not trace.
