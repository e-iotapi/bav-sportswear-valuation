# STATE — single source of truth

The project is on phase **2 — Extraction (done)**; next is **3 — Verify facts** of the pipeline (phases 0–6, defined in `agent_instructions/orchestrator.md`).

**Valuation date:** 2026-11-25, using the 2026-11-24 closes (D-007, D-010).

## Agent status

| Agent | Model | Status | Last output | Next step |
|---|---|---|---|---|
| orchestrator | main session | phase 5 fix → re-check → synthesis refresh running on Codex (D-042, 2026-11-26) | The paused Claude model-builder was closed (no 4am auto-resume). Cards: agent_instructions/phase5/codex_model_fix.md, codex_verify.md, phase6/codex_synthesis_refresh.md. Sentiment F5 fixed | Check the chain result: build TRUE, fixlog_phase5.md, phase5_recheck, refreshed SYNTHESIS → hand over to the group |
| filings-analyst | opus (adidas subagent; puma/on via claude CLI) | phase 2 done for all 3 companies (2026-11-25); see the lines below | findings/filings/download_list.md (26 required docs: 10 ARs, 5 On 20-Fs, 5 On AR PDFs, 6 interims; 8 optional extras; 0 NOT FOUND) | Respond to verifier findings |
| market-ir-analyst | Codex gpt-6-sol | phase 2 done (2026-11-25); reviewed by orchestrator | findings/market_ir/ (guidance ×3, narrative ×3, consensus, industry incl. Porter/PESTLE/SWOT/SPACE/BCG); facts_mkt.csv (10 rows, staged); data/processed/ market snapshot, dividends, share counts; 36 sources merged into SOURCES; D-010–D-012 | Thin notes, so the verifier should spot-check. Exact valuation-date share counts are needed for the caps |
| sentiment-analyst | Codex gpt-6.1-terra | phase 2 done (2026-11-25); reviewed by orchestrator | findings/sentiment/{adidas,puma,on}.md (5 evidence categories each, sampling labelled) | Phase 3 fix done (2026-11-26, Codex Terra): no inline URLs left; 56 citations by source id; 11 review scores verified from archived copies (PUMA Deviate Nitro 3 score NOT FOUND); 16 URL-only sources merged into SOURCES. Group picks evidence; register any figure used in the report |
| model-builder | Codex | D-046 margin-anchor order applied (2026-11-26): 155/155 checks TRUE; B2 SNB-date source gap open | model/BAV_Sportswear_Model.xlsx (17 sheets), model/.vals.pkl, charts, findings/model/{ratio_notes,fixlog_phase5}.md; source-cited On 2029 target, adidas FY2025 fallback, PUMA pre-reset fallback; D-043–D-046 | Verifier re-check; group reviews SNB-date gap, impairment flags, terminal-value concentration and revised signals |
| verifier | sonnet | phase 3 re-run done (2026-11-26): 32 checks, 27 PASS, 5 FAIL (low severity) | findings/verification/phase3_rerun_2026-11-26.md. 100/100 raw files in SOURCES, sha256 OK. 4,133 rows: no wrong values (3,957 on the exact page or in the document; the rest are zeros, derived sums or MKT, all explained). Net debt recomputed 46/46. Identities pass (BS 23, CF 25, splits 100). 24 Nov closes match the Yahoo JSONs. | Phase 5 model audit done 2026-11-26 (see the next line). Fix F1-F5 and B1-B8 (Blockers) |
| verifier (phase 5) | sonnet | model audit done (2026-11-26): 20 checks, 11 PASS, 9 FAIL | findings/verification/phase5_2026-11-26.md. Rebuild clean, 152/152 TRUE. 839/839 Inputs cells tie to facts.csv. Betas recomputed exactly. Bridge ties. F2 and F3 PASS, F4 FAIL (On Class B bug). Material issues: On CHF flows discounted at a USD WACC; PUMA WACC 6.8% vs its own 8.9–9.6% (BUY flips to SELL); PUMA TV 93% on an unexplained recovery path | Model-builder fixes B1–B8; verifier re-checks |

- filings-analyst (adidas): phase 2 extraction done (2026-11-25). Outputs: findings/filings/facts_adidas.csv (1,604 rows, validator 0 errors; IS/BS/CF FY21-25 + H1/Q2/Q3/9M-26, segments, product, channel, shares, DPS, employees, stores, notes; 70 restated rows), adidas_FY2021..FY2025.md, adidas_2026_interim.md, adidas_accounting_summary.md; D-009.
  - **phase 3 fixes done (2026-11-26):** facts_adidas.csv now 1,647 rows, validator 0 errors. Added D-019 net debt (9 BS dates x 2), completed restated CF sets FY22/FY23, split reconciling rows (regional HQ, product, channel), D-018 renames, 2 page fixes (HQ revenue FY24 p445, FY25 p395); notes cite `[source_id, p.N]` per row. Identity checks 142/142 pass (BS, NCI, GP, CF bridge, splits, net debt): findings/filings/adidas_fixlog.md. D-021. Next: orchestrator re-merge into data/facts.csv; verifier re-run.

- filings-analyst (on): phase 2 extraction done (2026-11-25).
  - Outputs:
    - findings/filings/facts_on.csv: 1,173 rows, validator 0 errors.
      - Covers IS/BS/CF FY21–25, plus H1/Q2-26 (with 2025 comparatives), and Q3/9M-26 IS/CF with the 30 Sep BS.
      - Also: channel/product/region revenue, share counts by class, dividends (nil), FTE, own stores, non-IFRS, and notes data.
      - Restated rows cover the FY23 BS lease lines and the FY21–22 regions.
    - on_FY2021..FY2025.md, on_2026_interim.md and on_accounting_summary.md.
    - X4/X6 MD&A extras downloaded and registered.
    - D-013 to D-015.
  - Next: the orchestrator merges into data/facts.csv; the verifier spot-checks.
  - **phase 3 fixes done (2026-11-26):** facts_on.csv now 1,232 rows, validator 0 errors. Added D-019 net debt (7 BS dates × 2) + company-printed net cash FY21–25; interim CF bridge rows (begin/FX/end, H1+9M 2025/26) and `net_change_in_cash` incl. FX (pre-FX line → `net_change_in_cash_before_fx`); `capex_total`; old-basis APAC region FY21–22; D-018 renames (share names keep `_class_a/_b`); 3 page fixes + FY21 precision fixes; FY21 restricted_cash=0 deleted (NOT FOUND). Notes: every claim line carries `[source_id, page]`. Identity checks 149/149 pass: findings/filings/on_fixlog.md. D-022. Next: orchestrator re-merge into data/facts.csv; verifier re-run.

- filings-analyst (puma): **phase 3 fixes done** (2026-11-26). Verifier blockers 1, 2, 4, 5, 6 and 7 for PUMA are fixed; 3 needed only the FY2024 restated set completed.
  - facts_puma.csv: 1,244 rows (+36), validator 0 errors. 89 identity checks pass (A = E + L, CF bridge incl. FX, channel/product/region/segment + central sums, NI = attrib + NCI with NCI positive, printed vs derived net debt). Details: findings/filings/puma_fixlog.md.
  - Added: D-019 net-debt rows for all 7 BS dates, H1 FX-on-cash, interim total net_income, and the complete FY2024 restated segment set. D-018 renames done. Q3-26 capex is now stored as −29.9. Notes carry inline [source_id, p.N]. D-020.
  - Next: the orchestrator re-merges facts_puma.csv into data/facts.csv; the verifier re-runs. Caveat: re-running puma_extract/build.py would drop these fixes.
- filings-analyst (puma): phase 2 extraction done (2026-11-25).
  - Outputs:
    - findings/filings/facts_puma.csv: 1,208 rows, validator 0 errors, 83 sum checks pass.
      - Covers IS/BS/CF FY21–25, H1/Q2-26 IS, H1 BS/CF, Q3/9M-26 IS with the 30 Sep BS, and 2025 interim comparatives.
      - Also: segments, product (incl. GM%), channel, shares, DPS, employees, and notes data (leases, impairment WACC, factoring, supplier finance, commitments, tax, pensions).
      - 111 restated rows; 50 non-IFRS rows.
    - puma_FY2021..FY2025.md, puma_2026_interim.md and puma_accounting_summary.md.
    - Extraction scripts in findings/filings/puma_extract/.
    - D-016. No extras downloaded.
  - Next: the orchestrator merges into data/facts.csv; the verifier spot-checks.

## Coverage matrix (filings → facts.csv)

Status codes:
- `-` = not started
- `S` = sourced
- `E` = extracted
- `V` = verified

| Company | FY21 | FY22 | FY23 | FY24 | FY25 | H1-26 | Q3-26 |
|---|---|---|---|---|---|---|---|
| adidas | V | V | V | V | V | V | E |
| puma | V | V | V | V | V | V | E |
| on | V | V | V | V | V | V | V |

## Open questions

Format: `[agent] question — blocking? (y/n)`

- [orchestrator] Optional extras X1–X8 (APM reconciliations, Q3 supplement, On MD&A, compensation report) not downloaded yet; fetch in Phase 2 if needed — blocking? n
- [filings-analyst] On's EDGAR filings are HTML, not PDF, so they don't fit the `data/raw/<company>/<id>.pdf` convention. Proposal: save them as `.htm`, and use On's IR-site annual-report PDF (R20–R24, which bundles the 20-F) as the page-cited reading copy, with the 20-F .htm (R15–R19) as the SEC-filed cross-check. OK? — blocking? n → RESOLVED by D-006 (accepted)
- [filings-analyst] The URL for adidas-AR-FY2025 carries a Cloudinary version stamp from around Sep 2026, after the Mar 2026 publication, so it may be a re-uploaded or corrected version. Check the imprint after download — blocking? n → CHECKED (adidas filings-analyst): PDF created 3 Mar 2026, modified 25 Sep 2026; auditor report 24 Feb 2026; figures tie to statements; no correction notice found
- [filings-analyst (adidas)] Q3-2026 release has no cash-flow statement or notes, so Q3/9M-26 CFO, capex and segment operating profit are NOT FOUND. Optional X2 (Q3 financial supplement) / X3 (Q3 APM) were not downloaded; fetch if the model needs 9M cash flow — blocking? n
- [filings-analyst (adidas)] Channel split in EUR (wholesale/DTC) exists only for FY2024-25 and Q3/9M-26; FY2021-23 have DTC share % only; H1-26 only growth rates — blocking? n
- [filings-analyst (adidas)] FY2021 adjusted net borrowings/EBITDA shown as 1.0x in AR21 but 0.7x in AR22 comparative; reason not stated — blocking? n
- [filings-analyst] On's Q3 2026 6-K has no full interim FS (only the release and MD&A), so Q3-26 balance-sheet and cash-flow detail is limited to the condensed tables in the release — blocking? n
- [filings-analyst (on)] FY2025 lease payments: note 3.4 shows 65.9 but the CF shows 69.9; 4.0 is unreconciled. Verifier to check — blocking? n → CHECKED (verifier): both figures are printed in the AR (note p.F-22 "Payments (65.9)"; CF p.F-7 "(69.9)"). The ledger is right and the 4.0 gap is in the source. Use 69.9 for cash flow.
- [filings-analyst (on)] The FY2021 20-F gives founder voting power as 23.7% (28 Feb 2022). This conflicts with 59.7% in FY2022 and with the share arithmetic; flagged and not to be used (D-015) — blocking? n
- [filings-analyst (on)] Not disclosed in any filing: goodwill impairment WACC/growth/headroom, inventory ageing, rebate amounts, sell-through data and uncertain tax positions. Interims give no store count, FTE or founder voting %. The only On-own discount rate is 9.3% (2020 licence valuation) — blocking? n
- [filings-analyst (on)] Q3-26 RoU/lease liabilities jumped to 701.0/732.6 from 530.7/562.5 at H1, and the release does not explain it (Beringen warehouse commencement is likely). The model should use the 30 Sep figures for net debt incl. leases — blocking? n
- [filings-analyst (on) → market-ir] On's USD 1bn buyback authorisation (Sep 2026) is in facts_on.csv (on-IR-Q3-2026-MDA). Share counts at 30 Jun 2026: 301,715,535 Class A and 324,991,680 Class B. Class B carries 1/10 of the economic rights — blocking? n

- [market-ir] adidas and PUMA 24 Nov market caps use the 30 Sep or rounded share counts (labelled estimates, D-011). On's cap is a third-party rounded figure; cross-check Class B shares at 1/10 economic rights. Model-builder must compute caps from exact share counts (filings) before using them — blocking? n for phase 2, y for phase 4
- [market-ir] Exact guidance-revision counts FY2021–26 NOT FOUND (at-least counts given); BCG relative market share NOT FOUND; post-Q3 company consensus snapshot NOT FOUND (On has none) — blocking? n
- [market-ir] USD/CHF/EUR FX at the valuation date is still to be sourced (D-003, ECB) — blocking? n (phase 4)
- [sentiment] Comparable Google Trends series and retailer markdown frequency NOT FOUND; StockX data is cached and undated, and On's sample is thin — blocking? n
- [sentiment] Sentiment figures are not in facts.csv; register and verify any figure before the report uses it — blocking? n
- [filings-analyst (puma)] Store count is NOT FOUND in any PUMA AR or 2026 interim. If needed, use an IR presentation, which is a new download needing approval — blocking? n
- [filings-analyst (puma)] Q3-2026 release has no cash-flow statement or notes. Q3/9M-26 CFO, segment data and commitments are NOT FOUND; only FCF 92.0, capex 29.9 and net debt 1,078.3 are available — blocking? n
- [filings-analyst (puma)] Not disclosed: factoring amounts FY2021–22, Cobra/goodwill headroom FY2021–22, debt covenants (all years), and an auditor review report for H1-26 (none included) — blocking? n
- [filings-analyst (puma) → model] Use the restated FY2024 (continuing ops, sales 8,398.0) as the base for FY2025 growth. The FY2024 BS still includes PUMA United; it was not restated — blocking? n

- [orchestrator] The Phase 3 online collector (Haiku) left 43 files. The orchestrator checked them (sha256 OK, real content), and they are now MERGED into data/raw/ and SOURCES (D-017). Gaps:
  - No broker PDFs: all are paywalled; the UBS, RBC and Wells Fargo news pages returned 403.
  - No consensus taken after Q3; On publishes no consensus.
  - Reddit, StockX and GOAT returned 403, so there are 0 threads and 0 resale snapshots.
  - No capital markets day decks for adidas or PUMA (On's 2026 Investor Day deck was saved).
  - Blocking? n for phase 3, y if the valuation uses broker targets.
- [orchestrator] The online collector says the auto-mode classifier denied one Bash batch, which it did not retry. For the user's awareness — blocking? n

- [orchestrator] stockanalysis.com shows a Cloudflare bot check (not bypassed). The prices are instead confirmed via the Yahoo chart data. The PUMA 147.21m share count and the YCharts On cap are still web-only; the model-builder must compute caps from exact filing share counts (D-011) — blocking? n

- [model-builder] Swiss 10y (0.54%) and Damodaran ERP are web-viewed only (no local copy); CHF rate is a cross-check, not used (D-028) — blocking? n
- [model-builder] Consensus pre-dates Q3 and On has none; 2026E-27E anchors use guidance (D-030). Forecast years 2028-30 are analyst judgement — blocking? n
- [model-builder] Peer data is Yahoo aggregation, trailing, mixed GAAP; only 4 peers (D-023, D-031). PUMA 2026E multiples n.m., so its final value = DCF only; PUMA WACC 6.8% is below its own impairment WACC 8.9-9.6% — group to review — blocking? n
- [model-builder] xlsx has no cached values (no LibreOffice); open in Excel to recalc. Recalc via `formulas` in the build — blocking? n

## Blockers

Verifier Phase 3 re-run (2026-11-26; details: findings/verification/phase3_rerun_2026-11-26.md). The 2026-11-25 FAILs on net debt, the CF bridge, split sums, NCI sign, page cites and the filings-notes format are confirmed fixed. None of the items below blocks Phase 4:
1. **F1: duplicate ids in SOURCES** — RESOLVED by orchestrator 2026-11-26 (5 identical duplicate rows removed). 5 ids are registered twice (industry-MKT-idx-{CHFEUR,GDAXI,GSPC,SSMI,USDEUR}-yahoo-weekly-2y-2026-11-24). Owner: orchestrator.
2. **F2: net-debt `statement` code.** adidas and PUMA use KPI; On uses BS (14 rows). Owner: filings-analyst (on), or model-builder maps both.
3. **F3: residual metric-name differences** not covered by D-018. On BS subtotals (`current_assets` vs `total_current_assets`, etc.), `_non_current_` vs `_noncurrent_`, and the product/channel/region names (adidas `revenue_*`, PUMA `sales_*`, On `revenue_shoes`). Owner: model-builder (mapping table), or filings-analyst.
4. **F4: market caps.** PUMA 147.21m shares and the YCharts On cap have no local copy; the caps use 30 Sep counts. The model must compute caps from exact filing counts (On: 302,025,490 A + 0.1 x 324,991,680 B at 30 Sep). Owner: market-ir; model-builder.
5. **F5: sentiment.** PUMA Deviate Nitro 3 "85/100" is printed although the same line says NOT FOUND in the archive; 16 sentiment sources are URL-only. Do not use any sentiment figure in the report until registered and checked. Owner: sentiment-analyst.
Verifier Phase 5 FAILs (2026-11-26; details: findings/verification/phase5_2026-11-26.md). Owner: model-builder unless stated:
- **B1 FIXED:** Exact class selection gives 324,991,680 Class B and 334.524658m economic shares (MarketData D8/D10); see findings/model/fixlog_phase5.md.
- **B2 OPEN (source timing only):** CHF cash flows, CHF WACC, CHF terminal growth, USD spot conversion and labels are fixed (D-037/D-043). SNB's replacement cube has no 24-Nov-2026 print; its latest is 0.505% at 30-Oct. Base uses a registered 0.53% market quote from 25-Nov, with SNB as cross-check, so the strict same-day SNB source requirement remains unmet.
- **B3 FIXED:** All three use average FY2021–25 year-end market leverage; PUMA WACC is 7.73% and the 1.52 pp post-tax impairment gap is flagged on Summary. The gap remains a group-review sensitivity.
- **B4 FIXED (risk disclosed):** 2028E–30E margin glides to the FY2021–24 recast average, 7.38% for PUMA (D-044). Terminal value % and anchor margin ±1 pp values appear on Summary/AnchorSens; PUMA's Gordon TV is still 90.7% of EV.
- **B5 FIXED:** D-043/D-044 document the actual 4.904% UST memo, 2027E judgement values, post-2027E paths, RONIC, 2 pp check floor and optional 0.75 PV factor; all Assumptions rows cite a D-entry.
- **B6 FIXED:** Local registered Damodaran monthly workbook supplies 1-Nov-2026 ERP of 3.79% (D-041); sha256 verified.
- **B7 FIXED (forward data NOT FOUND):** Six cited peers, labelled trailing basis, PUMA's 2027E EV/EBITDA fallback and a required 70/30 DCF/relative blend for all three (D-045). Public forward consensus was unavailable in the saved sources; mixed accounting bases remain a limitation.
- **F5 RESOLVED** (Codex Terra, 2026-11-26): the unverified PUMA score is removed from the sentiment notes.
- **B8 FIXED:** Regenerated ratio_notes.md has `[model: Sheet!cell]` citations on each claim and neutral analyst prompts on Suggestion lines.
6. adidas and PUMA Q3-26 cells stay E: the CFO (and adidas capex) are NOT FOUND in the releases (source gap, not an extraction fault).
- **M1 (orchestrator, CONFIRMED): On Class B share count bug.** model/build_model.py ~l.401 filters `basis.str.contains('Class B')`, but the Class A row's basis text also contains "Class B", so MarketData!D8 = 302.03m instead of 324.99m. On's economic shares, market cap, WACC weights, value per share and signal are wrong until this is fixed. Owner: model-builder. Fix: match on an exact class label.
- **M2 FIXED:** D-043 reconciles UST 4.904% (old USD memo only) against D-023's 4.84%; CHF base WACC and CostOfCapital labels match D-037. SNB date caveat remains under B2.
- **M3 FIXED:** Recast!H107 displays `NOT FOUND` when Inputs lacks the 30-Sep PP&E; the fixed-asset-turnover ratio uses FY2021–25 only, so no interim zero enters it.
