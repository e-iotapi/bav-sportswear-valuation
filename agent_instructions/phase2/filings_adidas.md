TASK: Phase 2 extraction and fine-print analysis for **adidas**, FY2021–FY2025 plus H1-2026 and Q3-2026.
AGENT: filings-analyst. Follow agent_instructions/filings-analyst.md exactly, along with the CLAUDE.md truth protocol.
SCOPE: company=adidas only. All periods are marked S in STATE. Raw files are already in data/raw/adidas/ and registered in data/SOURCES.md (D-006: for On, cite the IR annual-report PDF pages and use the 20-F .htm as a cross-check).
INPUTS: CLAUDE.md, memory/STATE.md, memory/DECISIONS.md (especially D-003, D-006, D-007 and D-008), data/SOURCES.md, findings/filings/download_list.md, data/raw/adidas/.
OUTPUTS:
  - findings/filings/facts_adidas.csv: **staging file (D-008)**. Use the same header and columns as data/facts.csv. Do NOT write data/facts.csv; the orchestrator merges the staging files. Validate with: python3 scripts/validate_facts.py findings/filings/facts_adidas.csv data/SOURCES.md
  - findings/filings/adidas_FY2021.md … adidas_FY2025.md, plus adidas_2026_interim.md: all 20 fine-print items for each year, with pages cited.
  - findings/filings/adidas_accounting_summary.md
  - memory/STATE.md: update ONLY your own lines, and use small Edit calls because other agents are editing it at the same time. Your lines are: the coverage-matrix row for adidas (set E), a "filings-analyst (adidas)" status line you add under the agent table, and your open questions. If an Edit fails because the file changed, re-read it and retry. Never rewrite the whole file.
  - memory/DECISIONS.md: append only.
DOWNLOADS APPROVED: only the optional extras X1–X8 in download_list.md that belong to adidas, and only if you need them. Register them in data/SOURCES.md (append only).
DONE WHEN: the staging CSV passes the validator; it covers the full IS, BS and CF, segments, share count, dividends, employees and stores for every period; restatements are recorded as restated plus reported rows; and every fine-print item is checked or marked NOT FOUND for every year.
