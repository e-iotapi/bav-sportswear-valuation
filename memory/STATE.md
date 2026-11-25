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

- filings-analyst (adidas): phase 2 extraction done (2026-11-25). Outputs: findings/filings/facts_adidas.csv (1,604 rows, validator 0 errors; IS/BS/CF FY21-25 + H1/Q2/Q3/9M-26, segments, product, channel, shares, DPS, employees, stores, notes; 70 restated rows), adidas_FY2021..FY2025.md, adidas_2026_interim.md, adidas_accounting_summary.md; D-009. Next: orchestrator merge into data/facts.csv; verifier spot-check.

## Coverage matrix (filings → facts.csv)

Status codes:
- `-` = not started
- `S` = sourced
- `E` = extracted
- `V` = verified

| Company | FY21 | FY22 | FY23 | FY24 | FY25 | H1-26 | Q3-26 |
|---|---|---|---|---|---|---|---|
| adidas | E | E | E | E | E | E | E |
| puma | S | S | S | S | S | S | S |
| on | S | S | S | S | S | S | S |

## Open questions

Format: `[agent] question — blocking? (y/n)`

- [orchestrator] Optional extras X1–X8 (APM reconciliations, Q3 supplement, On MD&A, compensation report) not downloaded yet; fetch in Phase 2 if needed — blocking? n
- [filings-analyst] On's EDGAR filings are HTML, not PDF, so they don't fit the `data/raw/<company>/<id>.pdf` convention. Proposal: save them as `.htm`, and use On's IR-site annual-report PDF (R20–R24, which bundles the 20-F) as the page-cited reading copy, with the 20-F .htm (R15–R19) as the SEC-filed cross-check. OK? — blocking? n → RESOLVED by D-006 (accepted)
- [filings-analyst] The URL for adidas-AR-FY2025 carries a Cloudinary version stamp from around Sep 2026, after the Mar 2026 publication, so it may be a re-uploaded or corrected version. Check the imprint after download — blocking? n → CHECKED (adidas filings-analyst): PDF created 3 Mar 2026, modified 25 Sep 2026; auditor report 24 Feb 2026; figures tie to statements; no correction notice found
- [filings-analyst (adidas)] Q3-2026 release has no cash-flow statement or notes, so Q3/9M-26 CFO, capex and segment operating profit are NOT FOUND. Optional X2 (Q3 financial supplement) / X3 (Q3 APM) were not downloaded; fetch if the model needs 9M cash flow — blocking? n
- [filings-analyst (adidas)] Channel split in EUR (wholesale/DTC) exists only for FY2024-25 and Q3/9M-26; FY2021-23 have DTC share % only; H1-26 only growth rates — blocking? n
- [filings-analyst (adidas)] FY2021 adjusted net borrowings/EBITDA shown as 1.0x in AR21 but 0.7x in AR22 comparative; reason not stated — blocking? n
- [filings-analyst] On's Q3 2026 6-K has no full interim FS (only the release and MD&A), so Q3-26 balance-sheet and cash-flow detail is limited to the condensed tables in the release — blocking? n

## Blockers

- (none)
