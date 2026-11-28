# STATE — single source of truth

The project is on phase **6 — Synthesis (done, 2026-11-26)**. It is handed to the group for report and slide writing (D-004).

**Valuation date:** 2026-11-25, using the 2026-11-24 closes (D-007, D-010).

## Agent status

| Agent | Model | Status | Last output | Next step |
|---|---|---|---|---|
| orchestrator | main session | report drafted + reformatted + slides built + strategy tables expanded + Excel model restyled (2026-11-26; D-047–D-054; model/style_workbook.py: Contents sheet, template styling, cached values embedded; PESTLE/SWOT/SPACE now full company-level tables in 2.2–2.4, 8 tables total; deck: deliverables/slides/build_deck.py → Slides artifact TbtNf9jUvPtyMmfqPGr1MF, 15 slides; report figures restyled to the template; fig10 peer-column bug fixed; five forces now industry-level; TNR 12, single spacing, H1 14 bold, H2 14 italic, title 15, bold only on headings) | deliverables/BAV_Sportswear_Valuation_Report.docx: title page + 9 sections + references; 12 figures (deliverables/report/make_figures.py from model/.vals.pkl), 7 tables, 7 native Word equations, 11 APA 7 references, all cited. Built by deliverables/report/build_report.py. Syllabus digest in references/syllabus_report.md (Codex; 174/174 pages and slides). Every number traced to SYNTHESIS/fixlog (only roundings differ). Lint clean except the APA multi-citation semicolon and the PUMA title's published dash. restyled to the D-056 doc template (D-057), 19 pages via ONLYOFFICE render 2026-11-28; content per D-055 (guidance table, accruals, revenue mix, EVA, margin/WACC sensitivity, reverse DCF; 13 figures, 13 tables) | 2026-11-28 (in progress): orchestrating the Excel, Doc and Slides sessions. Chart-book redesign (D-063 colours, user-approved for report and deck) delegated: Slides and Doc sessions run headless claude -p workers; changes to make_doc_template.py, build_report.py, make_figures.py and deliverables/slides/* are their work, not the orchestrator's. Figure, slide and report files changing now are their in-progress work. Excel and Slides sessions done (Google Sheets and Slides copies are now master). Doc session still editing the report. Open with the user: final-value method (options A/B/C put to them) and the valuation date |
| slide-template | main session | slide template redesigned as a design system for the 23-slide deck (2026-11-28, D-065); v9: key figures as open stats (dotted company-colour rule, hairline dividers, no boxes); v10: clean one-line heading + separate description with a rust left rule (user artifact comments; Slides session told); v11: source in footer (no group name), L3b two-visual layout, takeaways = bold lead + support, more text beside a single chart | Slides artifact https://claude.ai/artifact/MjhENbLY8HNSAJKU7fqND5 v11 (8 generic layouts with placeholders: cover, agenda, chart + takeaways, very wide chart, table, conclusion, closing; old divider/insight/kpis/quote/c_* slides removed); spec deliverables/slides/template/DESIGN_SPEC.md (inch boxes, type scale, tokens); PowerPoint assets deliverables/slides/template/assets/ (cover_bg, closing_bg, corner, cover_title, qa_title PNGs, 2x); generator deliverables/slides/template/gen_template.py; file copy in deliverables/slides/template/project/. deliverables/slides/slide_charts.py: bars, line, hbar, waterfall, football, heatmap, scatter, donut → one slide <section> each, matching deck.css Word document template (D-056): deliverables/docs/make_doc_template.py → BAV_Doc_Template.docx/.dotx (Doto cover title + section headings, Montserrat + Lato, Google Docs-safe; Doto render checked 2026-11-28 via ONLYOFFICE after installing Doto Regular/Bold in ~/.local/share/fonts/doto (user approved the download); ink + one orange accent, typographic cover with one dot-ramp strip, no hero image; helpers h1/kpis/table/figure/callout importable) Chart book artifact (2026-11-28): https://claude.ai/artifact/8A673LagDhaFFWkjGSdNRU — all 14 report figures redrawn in the deck style from model/.vals.pkl via deliverables/charts/export_chart_data.py (same cells as make_figures.py) → chart_data.json → chart_book.html; verdicts: 2 keep, 5 restyle, 7 switch (margins, DuPont, ROIC spread, CCC/leverage heat tables, WACC build, scenarios vs price, five-forces dot ratings). Proposals only; report figures unchanged. v2 (2026-11-28, user feedback): f3 DuPont small multiples with years, f4 ROIC dot trail vs WACC per company, f4B/f6 one grouped EUR chart with value strip (D-062), f5 cash-cycle diagram + leverage cards, f8 leader-line pills, f9 red–yellow–green kept, f10/f11 pill labels. v3 (2026-11-28, user feedback): wide figures go full width; f3 = FY25 DuPont equation + one trend chart per factor; f4 = ROIC bar per year vs WACC line per company with yearly spread; f4B/f6 values on bars; f5 cash-cycle bar for every year FY21–FY25 with the sum beside it; f11 companies side by side. v4: f4B/f6 bold value labels + year dividers; f5 key explaining each shade, sums shaded like their bar parts, leverage as one grouped chart with an x-scale (net cash below zero). v5: grouped charts tightened (fixed 40px bars, 20px year gaps); chart captions and legends cut to essentials. v6 (artifact comment): company legend on f1 and f3 trend charts instead of line-end names; a title on every chart. v7: Total panel in grouped charts (f4B, f6) runs to the right edge of the plot. v8: SPACE matrix legend (companies + axis meaning). v9: f2 legend (gross solid, EBIT dashed, gap shaded), line ends show values only. v10/v16: f3 asset-turnover axis fitted to the data (0.9x–1.4x). v11: SPACE axis text removed (company legend kept). v12: f12a chart title "Porter’s Five Forces"; scale note removed. v14: SPACE shared point drawn as one half-split dot (adidas left, On right). v15: f11 low/high values at the bar ends. v17: PUMA relative point labelled "point only*" with D-040 footnote. v18: f9 grids use drawn axis arrows (g across, WACC down) instead of arrow glyphs; v19 arrows shortened to small pointers. v20: official terms in titles/labels (DuPont Analysis, CCC with DIO/DSO/DPO, Net Debt / EBITDA, EVA, CAPM, Football field, ROIC − WACC). v21: no arrow glyphs anywhere; net cash shown as a shaded zone below zero. v22 (D-063): white page, PUMA #E0301E + On #C28A00 for >=3:1 on white; ?export mode + export_pngs.py -> deliverables/charts/png/ (16 transparent 2x PNGs). v23: dark theme removed, page always light, so adidas is always black. v24–25: CCC chart keeps its original layout; colours only changed for white (dark hatch on PUMA/On, white hatch on adidas, DSO tint .5); PNGs re-exported | Slides session rebuilds build_pptx.py to DESIGN_SPEC.md |
| slides | headless claude -p x2 + main | deck re-checked and layout fixed (2026-11-28, D-064) | deliverables/slides/Valuing_the_Race.pptx: 23 slides, all 16 charts; ONLYOFFICE render reviewed slide by slide; contact sheet deliverables/slides/contact_sheet.png | Google import ON HOLD until the orchestrator or user approves the contact sheet. Open: final-value method; [Group name] |
| doc | doc session | DONE 2026-11-28 (D-064): report figures switched to all 16 chart-book PNGs, D-063 colours in template and make_figures, captions one line each, 2.1 and section 5 condensed to hold 20 pages (ONLYOFFICE), chart-book export clipping fixed; Google Doc text synced, 4 comments kept, 16 figure slots. OPEN: user swaps 16 images in the Doc by hand (list in side-session note doc-session-handover.md); final-value decision items unchanged from D-061. Previous: report + Google Doc updated for the raw-beta model (2026-11-28; D-061): no 70/30 final value or signal, reverse DCF removed, meta remarks removed, 2.1 five forces force by force, section 3 recasting itemised, section 5 inputs explained, PUMA marketing/retail 22.0% added, Palepu et al. (2022) as 12th reference, table body 9.5 pt, cover date 29 Nov 2026, five forces and SPACE split into two figures (14 figures, 12 tables) | deliverables/BAV_Sportswear_Valuation_Report.docx (20 pages, ONLYOFFICE render) via deliverables/report/build_report.py and make_figures.py; Google Doc 1hpjeKmL… updated in place and read back (text identical to the docx, 4 comment threads intact) | User: swap figure images in the Doc by hand (list in D-061); decide the final-value method, then fill Table 1, Executive Summary para 2 and section 8 |
| filings-analyst | opus (adidas subagent; puma/on via claude CLI) | phase 2 done for all 3 companies (2026-11-25); see the lines below | findings/filings/download_list.md (26 required docs: 10 ARs, 5 On 20-Fs, 5 On AR PDFs, 6 interims; 8 optional extras; 0 NOT FOUND) | Respond to verifier findings |
| market-ir-analyst | Codex gpt-6-sol | phase 2 done (2026-11-25); reviewed by orchestrator | findings/market_ir/ (guidance ×3, narrative ×3, consensus, industry incl. Porter/PESTLE/SWOT/SPACE/BCG); facts_mkt.csv (10 rows, staged); data/processed/ market snapshot, dividends, share counts; 36 sources merged into SOURCES; D-010–D-012 | Thin notes, so the verifier should spot-check. Exact valuation-date share counts are needed for the caps |
| sentiment-analyst | Codex gpt-6.1-terra | phase 2 done (2026-11-25); reviewed by orchestrator | findings/sentiment/{adidas,puma,on}.md (5 evidence categories each, sampling labelled) | Phase 3 fix done (2026-11-26, Codex Terra): no inline URLs left; 56 citations by source id; 11 review scores verified from archived copies (PUMA Deviate Nitro 3 score NOT FOUND); 16 URL-only sources merged into SOURCES. Group picks evidence; register any figure used in the report |
| model-builder | Excel session | raw betas, no final value/signal, no reverse DCF, workbook text scrubbed (2026-11-28; D-058): 152/152 checks TRUE; numeric values unchanged by the scrub; layout frozen (other sessions read fixed cells) | model/BAV_Sportswear_Model.xlsx (17 sheets, cached values embedded), model/.vals.pkl, model/charts/ | Open: final-value method (user decision pending). Google Sheets master (uploaded 2026-11-28, verified: 17 tabs, 152 checks TRUE, Summary identical): https://docs.google.com/spreadsheets/d/1BXt7c6CbCQA1nsm73p5AXpBVdRjgl4OIZzBcq773iIY/edit. Open: PUMA relative football-field Summary C45:D45 shows 0.00 (MIN/MAX of two n.m. multiples; should read n.m.). Do not move rows/columns/sheets |
| verifier | sonnet | phase 3 re-run done (2026-11-26): 32 checks, 27 PASS, 5 FAIL (low severity) | findings/verification/phase3_rerun_2026-11-26.md. 100/100 raw files in SOURCES, sha256 OK. 4,133 rows: no wrong values (3,957 on the exact page or in the document; the rest are zeros, derived sums or MKT, all explained). Net debt recomputed 46/46. Identities pass (BS 23, CF 25, splits 100). 24 Nov closes match the Yahoo JSONs. | Phase 5 model audit done 2026-11-26 (see the next line). Fix F1-F5 and B1-B8 (Blockers) |
| verifier (phase 5) | sonnet | model audit done (2026-11-26): 20 checks, 11 PASS, 9 FAIL | findings/verification/phase5_2026-11-26.md. Rebuild clean, 152/152 TRUE. 839/839 Inputs cells tie to facts.csv. Betas recomputed exactly. Bridge ties. F2 and F3 PASS, F4 FAIL (On Class B bug). Material issues: On CHF flows discounted at a USD WACC; PUMA WACC 6.8% vs its own 8.9–9.6% (BUY flips to SELL); PUMA TV 93% on an unexplained recovery path | Model-builder fixes B1–B8; verifier re-checks |
| verifier (phase 5 re-check) | Codex | 2026-11-26: 155/155 Checks TRUE; B1, B3–B7, M2/M3 PASS; B2 source basis and B8 filing-page citations remain open; formula-literal check FAIL | findings/verification/phase5_recheck_2026-11-26.md. 30/30 Inputs sample matches facts.csv; 12/12 new source hashes match. Final values: adidas EUR 144.63 HOLD, PUMA EUR 19.14 SELL, On USD 38.86 BUY | Model-builder / market-ir resolve Blockers; group reviews impairment gap and PUMA terminal concentration |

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

- [slide-template] 2026-11-28: D-063 changed chart-book PUMA/On colours for white-background readability (#E0301E / #C28A00). Slide template (D-051) and report figures (D-052) still use #EE4B1F / #FFA62A. Align them? — n
- [orchestrator] 2026-11-28: three working sessions in this checkout:
  - Excel session: model/.
  - Doc session: deliverables/report/ and Google Doc 1hpjeKmL….
  - Slides session: deliverables/slides/.
- [slide-template] 2026-11-28: the stop hook in the template session flagged uncommitted changes it did not make (data/facts.csv, model/build_model.py, model/.vals.pkl, model/BAV_Sportswear_Model.xlsx, deliverables/slides/build_pptx.py, deliverables/slides/Valuing_the_Race.pptx; modified 01:52–01:54). They belong to the Excel and Slides sessions, which should log them in their own rows — blocking? (n)
  - Orchestrator changes already in model/build_model.py: raw betas, 70/30 final value and signal removed, reverse DCF sheet removed; rebuilt, checks pass. The Excel session logs the D-NNN entry. Still open with the user: the new valuation date (SNB data availability), how the final value is derived once the 70/30 blend is gone, and Google Sheets/Slides links once the user uploads them — blocking? n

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

Phase 5 re-check (2026-11-26): [findings/verification/phase5_recheck_2026-11-26.md](../findings/verification/phase5_recheck_2026-11-26.md). B1, B3–B7 and M2/M3 pass. Phase 3 F1–F5 are resolved or handled in the model. All 155 workbook Checks rows are TRUE, but the independent audit still has these open items:

- **B2, Swiss rf source basis:** On's CHF valuation uses a saved 25-Nov Trading Economics 0.53% quote. The locally saved SNB series has only a 30-Oct 0.505% observation, not the valuation-date print specified in D-037. Owner: model-builder / market-ir.
- **B8, ratio-note filing citations:** `findings/model/ratio_notes.md` cites model cells but no `[source_id, page]` for its observations, as verifier check 6 requires. Owner: model-builder.
- **Formula literal:** `Checks!D159` contains the numeric weekly-observation target `96` in the formula. Owner: model-builder.

Disclosed valuation sensitivities for group review: PUMA's Gordon terminal value is 90.74% of EV, and its model WACC is 1.52 pp below the average post-tax impairment-test rate. Owner: group / model-builder.
