# STATE — single source of truth

The project is on phase **1 — Sourcing (done)**; next is **2 — Extraction** of the pipeline (phases 0–6, defined in `agent_instructions/orchestrator.md`).

**Valuation date:** not yet set. The orchestrator records it in DECISIONS.

## Agent status

| Agent | Model | Status | Last output | Next step |
|---|---|---|---|---|
| orchestrator | main session | phase 1 done (2026-11-25) | 26 docs downloaded with curl (user approved); data/SOURCES.md filled with sha256; D-006 | Phase 2 running (D-008): adidas = Claude subagent; puma, on = claude CLI in terminal; market-ir = Codex gpt-6-sol; sentiment = Codex gpt-6.1-terra. Then merge staging facts → data/facts.csv, fold Codex STATUS.md files into STATE |
| filings-analyst | opus | phase 1 list done; downloads completed by orchestrator (2026-11-25) | findings/filings/download_list.md (26 required docs: 10 ARs, 5 On 20-Fs, 5 On AR PDFs, 6 interims; 8 optional extras; 0 NOT FOUND) | Phase 2 extraction, one instance per company |
| market-ir-analyst | sonnet | not started | — | — |
| sentiment-analyst | haiku | not started | — | — |
| model-builder | sonnet | not started | — | — |
| verifier | sonnet | not started | — | — |

## Coverage matrix (filings → facts.csv)

Status codes:
- `-` = not started
- `S` = sourced
- `E` = extracted
- `V` = verified

| Company | FY21 | FY22 | FY23 | FY24 | FY25 | H1-26 | Q3-26 |
|---|---|---|---|---|---|---|---|
| adidas | S | S | S | S | S | S | S |
| puma | S | S | S | S | S | S | S |
| on | S | S | S | S | S | S | S |

## Open questions

Format: `[agent] question — blocking? (y/n)`

- [orchestrator] Optional extras X1–X8 (APM reconciliations, Q3 supplement, On MD&A, compensation report) not downloaded yet; fetch in Phase 2 if needed — blocking? n
- [filings-analyst] On's EDGAR filings are HTML, not PDF, so they don't fit the `data/raw/<company>/<id>.pdf` convention. Proposal: save them as `.htm`, and use On's IR-site annual-report PDF (R20–R24, which bundles the 20-F) as the page-cited reading copy, with the 20-F .htm (R15–R19) as the SEC-filed cross-check. OK? — blocking? n → RESOLVED by D-006 (accepted)
- [filings-analyst] The URL for adidas-AR-FY2025 carries a Cloudinary version stamp from around Sep 2026, after the Mar 2026 publication, so it may be a re-uploaded or corrected version. Check the imprint after download — blocking? n
- [filings-analyst] On's Q3 2026 6-K has no full interim FS (only the release and MD&A), so Q3-26 balance-sheet and cash-flow detail is limited to the condensed tables in the release — blocking? n

## Blockers

- (none)
