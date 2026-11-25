# Phase 3 status: online collector, broker and IR (market-ir)

Date: 2026-11-25. Index: `findings/market_ir/broker_ir_index.md`. Register: `data/incoming/sources_broker_ir.md`.

## Status
- Partial. Investor-relations releases, consensus PDFs and the On Investor Day 2026 deck are saved. The PUMA transcripts are saved. Broker PDFs, adidas and On call transcripts, the CMD decks, and most industry reports are NOT FOUND or blocked.
- Files saved under `data/incoming/` only: 28 broker, IR and industry files (see register); 5 of the industry files are also cited in the sentiment register. Nothing written to data/SOURCES.md, data/facts.csv, memory/STATE.md, data/raw/ or any verifier folder.

## Counts (broker, IR and industry)
| Company | Downloaded | Paywalled / gated | Fetch failed (blocked or 404) | NOT FOUND |
|---|---|---|---|---|
| adidas | 3 (consensus PDF, Q3 factsheet, Q3 release) | 0 | 2 (UBS news page 403; AGM page connection failure) | CMD deck; Q3 call transcript (IR); broker PDFs |
| PUMA | 10 (consensus, Q1, Q2 DE, Q3 release, 3 transcript or call PDFs, ANTA x2, share page) | 0 | 2 (CMD 2024 deck 404; RBC news page blocked) | newer CMD; broker PDFs |
| On | 10 (investor day deck, strategy release, Q3 release, Q3 MD&A PDF, FY2021–FY2025 release pages, co-CEO page) | 0 | 2 (Wells Fargo and UBS broker pages blocked) | IR call transcript (Q3 2026); company consensus |
| Industry | 5 (Piper release and infographic, Interbrand PR release, Brand Finance preview, Kantar campaign page) | 1 (Kantar full report behind a form) | 0 | Interbrand official PDF; full Brand Finance report; McKinsey/BoF, WFSGI, Euromonitor not attempted |

## Open questions
1. Consensus or broker targets: the adidas and PUMA consensus snapshots pre-date Q3. Broker PDFs are not public. The UBS, RBC and Wells Fargo targets rest on news coverage that could not be fetched (blocked). Blocking: y, for any broker-based valuation input. Refresh with a post-Q3 company consensus if one is issued.
2. adidas and On call transcripts are not IR-published as files in this run; only third-party summaries were found. Blocking: n.
3. adidas Capital Markets Day deck: not found on the IR site via search. Blocking: n.
4. Interbrand, Brand Finance and Kantar sector figures: the official full reports were not reached, and the Interbrand press-release copy contains no ranking. Use only after verifying against the publisher. Blocking: n for notes; y if these values feed the model.
5. The Piper Sandler infographic shows adidas at 14% of teen footwear brand preference, not the 9% in one search summary. The PDF is treated as correct. Blocking: n.
6. The PUMA Q3 2025 file "earnings-call" is confirmed as a PDF but its content type (transcript or slides) is not checked. Blocking: n.
7. Market data (MKT rows) and share counts are outside this card and were not collected. Blocking: n.
8. Fetches blocked or 404 on several IR and broker sites (the Wells Fargo, UBS and RBC news pages, and the PUMA CMD 2024 deck). The site-specific cause is logged; no bypass was attempted. Blocking: n.
9. Note on the adidas Q3 2026 release: it reports operating profit outlook of about €2.5bn. The adidas-IR-Q3-2026-release file has not been checked against that figure. Blocking: n.

## Notes on the run
- A permission request for a Bash command (a batch of downloads with a browser-style user agent) was denied by the auto-mode classifier. I did not retry it. Later downloads used the research user agent from the card.
- Reddit public JSON returned HTTP 403 to curl (sentiment card; recorded in findings/sentiment/STATUS_phase3.md).
- No pages with instructions aimed at the collector were found in what was downloaded.

## Next step
Orchestrator to merge the staging register rows into data/SOURCES.md and facts (after verification), and decide whether the open questions above block the valuation inputs. Verifier to check the sha256 values in data/incoming/sources_broker_ir.md against the files.
