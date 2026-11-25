TASK: Phase 3 RE-RUN. Re-verify data/facts.csv (now 4,133 rows, re-merged on 2026-11-26 after the fix round) and close or confirm every FAIL in findings/verification/phase3_2026-11-25.md.
AGENT: verifier. Follow agent_instructions/verifier.md, along with the CLAUDE.md truth protocol. Skip check 5: a model-builder is running in parallel, and Phase 5 audits the model.
READ FIRST:
- the previous report, findings/verification/phase3_2026-11-25.md
- the fix logs: findings/filings/{adidas,puma,on}_fixlog.md
- findings/sentiment/STATUS_fix.md
- memory/DECISIONS.md, D-018 to D-022
- memory/STATE.md → Blockers
DO:
1. Source integrity: every file in data/raw/ (now including 43 collector files and 3 Yahoo MKT JSONs) is in SOURCES with a matching sha256. Rows whose local_path is "—" are allowed only for web pages that blocked fetching: list them.
2. Re-test every previous FAIL row, plus the new rows the fixes added: the D-019 net-debt rows (recompute each from its components), the FX rows, the reconciling split rows, the NCI signs and the D-018 names. Check that the net-debt `statement` code is consistent across companies (adidas/PUMA use KPI, On uses BS) and flag it if not.
3. Re-trace the headline cells for PUMA and On, plus a fresh seeded random 10% sample over all rows.
4. MKT: confirm the 24 Nov closes against data/raw/*/*-MKT-yahoo-2026-11-24.json.
OUTPUTS:
- findings/verification/phase3_rerun_2026-11-26.md
- memory/STATE.md (small Edits only): your row; coverage cells (V where all headline checks pass); Blockers (remove the items you confirm fixed, and keep or add anything still failing, with its owner).
Do NOT edit facts.csv or any other agent's files.
