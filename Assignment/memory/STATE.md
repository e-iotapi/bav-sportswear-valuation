# STATE — single source of truth

The project is on phase **0 — Setup** of the pipeline (phases 0–6, defined in `Assignment/agent_instructions/orchestrator.md`).

**Valuation date:** not yet set. The orchestrator records it in DECISIONS.

## Agent status

| Agent | Model | Status | Last output | Next step |
|---|---|---|---|---|
| orchestrator | main session | setup done | repo scaffold | Phase 1: build the source list and get the user's OK to download |
| filings-analyst | opus | not started | — | — |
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

- (none)

## Blockers

- (none)
