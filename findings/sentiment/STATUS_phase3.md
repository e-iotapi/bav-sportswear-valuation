# Phase 3 status: online collector, customer sentiment

Date: 2026-11-25. Register: `data/incoming/sources_sentiment.md`. Notes appended to `findings/sentiment/adidas.md`, `puma.md`, `on.md`.

## Status
- Partial. Product-review archives, Piper Sandler teen-survey files and brand-ranking landing pages are saved. Reddit, resale (StockX, GOAT) and sponsorship pages were blocked or not reachable. Retailer markdown evidence not collected.

## Counts (files saved under data/incoming/<company>/sentiment/ or data/incoming/industry/)
| Category | adidas | PUMA | On | Industry | Notes |
|---|---|---|---|---|---|
| Product reviews | 4 (3 RunRepeat, 1 roundup) | 6 (4 RunRepeat, 1 RTINGS, 1 Outdoor Gear Lab) | 5 (3 RunRepeat, 1 Outdoor Gear Lab, 1 RTINGS) | 0 | Cloudmonster coverage is one RunRepeat page; Speedcat has one RunRepeat page; Samba is 3 product pages plus a roundup |
| Brand rankings | 0 | 0 | 0 | 5 (Piper release, Piper infographic, Interbrand PR, Brand Finance preview, Kantar campaign page) | Kantar full report gated; Interbrand official PDF not found |
| Reddit | 0 | 0 | 0 | 0 | Public JSON search returned HTTP 403; 0 of 5–10 threads per company |
| Resale (StockX, GOAT) | 0 | 0 | 0 | 0 | HTTP 403 on all tested product pages |
| Sponsorship news | 0 (adidas magazine page unreachable) | 0 | 0 | 0 | Existing notes cite news; no new archive |
| Retailer markdown | 0 | 0 | 0 | 0 | Not attempted |

Total saved in this run: 20 files (15 company product reviews, 5 industry ranking or survey files), within the per-company limit.

## Open questions
1. Reddit threads (5–10 per company, with N): blocked (HTTP 403). Public JSON, the HTML search pages and the old.reddit mirror were not tried, to avoid working around the block. Blocking: n for notes; y if Reddit sample sizes are needed as evidence. Needs a different, permitted route or a decision by the group.
2. Resale snapshots: StockX and GOAT returned HTTP 403. The existing StockX cached notes remain the only resale observations. Blocking: n.
3. Thin On sample: 5 review pages across 3 lines. Blocking: n.
4. Brand rankings: Piper Sandler infographic verified for 2025 footwear (n = 10,969 teens). Interbrand 2025 and Brand Finance adidas and PUMA values are not verified from the official source. Blocking: n for notes; y if used as project facts.
5. Retailer markdown frequency: NOT FOUND (not collected). Blocking: n.
6. Sponsorship: adidas magazine page unreachable (connection failure). Blocking: n.
7. Search-summary figures conflict with the PDFs (Piper Sandler adidas 9% vs PDF 14%). The PDF is used. Blocking: n.

## Next step
Orchestrator to decide whether to pursue Reddit access by another permitted route, and to merge sources_sentiment.md rows once verified. Sentiment analyst to re-read the archived review pages before quoting any score, since RunRepeat scores were not re-extracted from the files.
