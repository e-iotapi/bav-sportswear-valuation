# STATE — single source of truth

The project is on phase **0 — Setup** of the pipeline (phases 0–6, defined in `agent_instructions/orchestrator.md`).

**Valuation date:** not yet set. The orchestrator records it in DECISIONS.

## Agent status

| Agent | Model | Status | Last output | Next step |
|---|---|---|---|---|
| orchestrator | main session | setup done | repo scaffold | Phase 1: build the source list and get the user's OK to download |
| filings-analyst | opus | phase 1 list ready, awaiting user approval (2026-11-25) | findings/filings/download_list.md (26 required docs: 10 ARs, 5 On 20-Fs, 5 On AR PDFs, 6 interims; 8 optional extras; 0 NOT FOUND) | On approval: download, sha256, register in data/SOURCES.md, mark coverage `S` |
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
| adidas | - | - | - | - | - | - | - |
| puma | - | - | - | - | - | - | - |
| on | - | - | - | - | - | - | - |

## Open questions

Format: `[agent] question — blocking? (y/n)`

- [orchestrator] references/ holds other groups' sample reports, not company filings. The company annual reports, 20-Fs and 2026 interims still need to be downloaded to data/raw/ — blocking? y (Phase 1)

- [filings-analyst] Downloads need user approval for findings/filings/download_list.md (R1–R26 required, X1–X8 optional), so nothing has been downloaded — blocking? y
- [filings-analyst] On's EDGAR filings are HTML, not PDF, so they don't fit the `data/raw/<company>/<id>.pdf` convention. Proposal: save them as `.htm`, and use On's IR-site annual-report PDF (R20–R24, which bundles the 20-F) as the page-cited reading copy, with the 20-F .htm (R15–R19) as the SEC-filed cross-check. OK? — blocking? n
- [filings-analyst] The URL for adidas-AR-FY2025 carries a Cloudinary version stamp from around Sep 2026, after the Mar 2026 publication, so it may be a re-uploaded or corrected version. Check the imprint after download — blocking? n
- [filings-analyst] On's Q3 2026 6-K has no full interim FS (only the release and MD&A), so Q3-26 balance-sheet and cash-flow detail is limited to the condensed tables in the release — blocking? n

## Blockers

- (none)
