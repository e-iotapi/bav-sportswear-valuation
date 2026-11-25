TASK: Fix the Phase 3 verifier FAILs for **adidas** in your staging data and notes.
AGENT: filings-analyst. Follow the CLAUDE.md truth protocol.
READ FIRST:
- findings/verification/phase3_2026-11-25.md (every FAIL row naming adidas, plus the cross-company FAILs)
- memory/DECISIONS.md, especially D-018 (canonical metric names) and D-019 (net-debt rows)
- memory/STATE.md → Blockers
FIX, all of these that apply to adidas:
1. Net debt: add the D-019 rows (net_debt_excl_leases and net_debt_incl_leases) for every period that has a balance sheet. Where the company prints its own net debt / net cash figure, keep it as an extra reported non-IFRS row.
2. Cash-flow bridge: add any missing `fx_effect_on_cash` rows (PUMA H1-26 / H1-25: source p16/pdf17). Make sure CFO + CFI + CFF + FX = net change in cash for every period, on ONE basis.
3. Segment / product / channel / region tables: add the reconciling rows (HQ / consolidation / other) so each split sums to group revenue exactly, citing the source table's page.
4. Sign conventions: store net_income_nci as the positive NCI share in every period, and add total `net_income` rows for interims where they are missing (PUMA).
5. Rename metrics to the D-018 canonical names. Use currency=n/a on non-monetary rows.
6. Correct the page cites the verifier flagged as off by 1–3 pages, and re-check every zero-valued row's page.
7. Findings notes (findings/filings/adidas_*.md): make every claim line carry `[source_id, p.N]` inline. Do NOT add prose.
EDIT ONLY:
- findings/filings/facts_adidas.csv (staging)
- findings/filings/adidas_*.md
- memory/STATE.md: small Edit calls on your own lines only; other agents run in parallel
- memory/DECISIONS.md: append only
Do NOT edit data/facts.csv (the orchestrator re-merges it) or anything else.
DONE WHEN:
- `python3 scripts/validate_facts.py findings/filings/facts_adidas.csv data/SOURCES.md` passes.
- Your own identity checks pass: assets = liabilities + equity, the CF bridge, the split sums, and NCI. Paste the results into findings/filings/adidas_fixlog.md.
- STATE is updated with your line marked "phase 3 fixes done".
