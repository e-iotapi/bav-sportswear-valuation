TASK: Phase 3 fact verification of data/facts.csv (3,995 rows) and the Phase 2 findings.
AGENT: verifier. Follow agent_instructions/verifier.md exactly (checks 1–4 and 6; check 5 is skipped because model/ does not exist yet), along with the CLAUDE.md truth protocol.
SCOPE:
- All 3 companies, FY2021–FY2025, H1-2026 and Q3-2026.
- The MKT rows.
- Findings in findings/filings/, findings/market_ir/ and findings/sentiment/.
INPUTS: CLAUDE.md, memory/STATE.md, memory/DECISIONS.md (D-001 to D-016), data/SOURCES.md, data/facts.csv, data/raw/, findings/.
NOTES:
- On (D-006): cite the IR annual-report PDF pages, and use the 20-F .htm as a cross-check.
- Source integrity: check only data/raw/. IGNORE data/incoming/; other agents are downloading there right now.
- The market-ir and sentiment notes came from Codex agents and are short. Spot-check their citations against the sources harder than usual: are the sources real and dated, and do the numbers match?
- Headline checks must cover every company × year: revenue, operating profit, net income, total assets, equity, CFO, capex and net debt. Re-trace a random ≥15% sample of the remaining rows (seed the RNG and record the seed).
OUTPUTS:
- findings/verification/phase3_2026-11-25.md: one table with the columns check | target | result | evidence | owner, plus a summary of pass/fail counts.
- memory/STATE.md: make small Edit calls only, because other agents run in parallel. Change your verifier row; the coverage cells (V only where all headline checks pass); Blockers (every FAIL, with its owner named); and open questions.
- Do NOT edit facts.csv or any other agent's findings.
DONE WHEN: every headline cell is traced; the identities are tested for every company-year; the sample is done; and STATE is updated.
