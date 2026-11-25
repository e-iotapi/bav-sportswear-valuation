# Phase 5 re-check (2026-11-26)

Scope: B1–B8 and M2/M3 against D-037–D-046; model audit check 5 and ratio-note citation check. Rebuilt with `.venv/bin/python model/build_model.py`; read formulas from the workbook and computed results from `model/.vals.pkl` (keys `(SHEET_UPPER, cell)`). `PASS` means the specified correction is present; source and economic limitations are stated separately.

| check | target | result | evidence | owner |
|---|---|---|---|---|
| Rebuild / Checks | All Checks rows TRUE | PASS | Build printed `all 155 checks TRUE`; `.vals.pkl` has `Checks!H5:H159` all `True` and `H161=True`. | model-builder |
| B1 On economic shares | 302,025,490 A + 0.1 × 324,991,680 B = 334.524658m | PASS | `MarketData!D7:D10` = 302.025490m, 324.991680m, 0.1, 334.524658m. | model-builder |
| B2 On CHF basis | CHF cash flows, CHF rf and terminal g, USD spot conversion; D-037 local SNB copy | FAIL (source basis) | `Assumptions!E10=0.53%`, `E54=1%`; `CostOfCapital!E27=5.309%`; `MarketData!G27=1.193836 USD/CHF`. Base uses registered 25-Nov Trading Economics quote, while the local SNB cube has only 30-Oct 0.505% (`MarketData!B33:B34`, D-043). Currency conversion is corrected; the base rf is not sourced to a valuation-date SNB print as D-037 specified. | model-builder / market-ir |
| B3 target WACC and impairment flag | Five FY2021–25 year-end market debt weights for all three; gap >1.5 pp flagged | PASS | `CostOfCapital!C26:E26` = 10.49%, 17.51%, 0%; WACCs `C27:E27` = 7.33%, 7.73%, 5.31%. `C71:D71=FLAG`, `E71=n/a (not disclosed)`. PUMA gap −1.52 pp remains a material group-review sensitivity. | model-builder |
| B4 terminal concentration and margin anchor | Documented recovery anchor, terminal-value and ±1 pp sensitivity | PASS (risk) | `Assumptions!C36:E37` uses D-046 source order; `Summary!B19:D19` = 78.45%, 90.74%, 87.49% Gordon TV/EV; `Summary!B23:D24` gives ±1 pp values. PUMA remains highly terminal-dependent. | model-builder |
| B5 post-2027E drivers | Every growth, margin, reinvestment, RONIC, floor and PV-factor assumption anchored and in a D-entry | PASS | `Assumptions!C41:E48` glides to `C36:E36` margin anchors and `C54:E54` terminal growth using `C23:E28`; D&A, capex, leases and NWC in rows 49–53 cite D-024/D-029; RONIC row 56, floor row 16 and PV factor row 80 cite D-044. D-043, D-044 and D-046 record the choices and source/fallback order. | model-builder |
| B6 Damodaran ERP | Local copy and date | PASS | `MarketData!B36=3.79%`, source `industry-MKT-erp-damodaran-ERPbymonth-2026-11`, identified as 1-Nov-2026; registered workbook exists and sha256 matches. | model-builder |
| B7 peers and blend | At least six peers, basis per peer, 70/30 for all three | PASS (basis limitation) | `Relative!A5:A10` has Nike, ASICS, Deckers, Lululemon, Amer Sports, Anta; `Relative!Q5:Q10` pulls each peer's trailing TTM basis from `MarketData!U55:U60`. `Summary!B31:D33` has a numeric relative leg for each; final formulas use `Assumptions!C76=0.70`. PUMA uses 2027E EV/EBITDA fallback. Forward peer consensus remains NOT FOUND; mixed accounting bases remain. | model-builder |
| B8 ratio notes citations | Each claim cited to source and page under verifier check 6 | FAIL (partial fix) | All 8 sections in `ratio_notes.md` have `[model: Sheet!cell]` citations and are in note form. No observation has a `[source_id, page]` filing citation, so the stricter findings-audit rule in `.claude/agents/verifier.md` remains unmet. | model-builder |
| M2 rate memo and labels | USD 4.904% memo separated from CHF base | PASS | D-043 corrects D-023; `MarketData!B32=4.904%` is labelled USD sensitivity only; `Assumptions!E10` and `CostOfCapital` use CHF base, `Summary!D27` labels the USD sensitivity. B2 source-timing gap remains. | model-builder |
| M3 absent interim PP&E | Missing PUMA 30-Sep-2026 PP&E not treated as zero | PASS | `Recast!H107` evaluates to `NOT FOUND`; fixed-asset-turnover ratios use FY2021–25. | model-builder |
| Inputs sample | 30 cells against `data/facts.csv` | PASS | Seeded sample (2605), 10 numeric FY cells per company across 2021–25: 30/30 matched company, metric, year, FY period and value exactly to 1e-6. Sample coordinates: adidas F6 D42 F51 E7 D14 E12 D49 D41 E45 E33; PUMA D91 C91 C97 G95 D102 E97 E89 E105 G100 F75; On D159 C122 E141 C147 C145 F120 F132 F135 C164 G143. | model-builder |
| Formula literals | No hardcoded nonstructural numbers inside generated formulas | FAIL | Formula scan found structural `0`, `1`, `2`, `100`, and year-span exponents `3/4/5`. `Checks!D159` still has `=MIN(0,COUNT(Prices!$H$6:$H$101)-96)`; the weekly-observation target `96` is embedded rather than referenced from an assumption or derived from the range. | model-builder |
| New SOURCES rows | Every added source has a local file and matching sha256 | PASS | All 12 added rows (`data/SOURCES.md` 159–170: ERP, HKD/CNY, Swiss CPI, Amer price/fundamentals, four CHF-rate files, three year-end daily price files) exist and match registered sha256. | model-builder / market-ir |

## Final computed values

From `.vals.pkl`, `Summary!B33:D35` (listing currency per share; upside versus 24-Nov close):

| Company | Final value | Upside | Signal |
|---|---:|---:|---|
| adidas | EUR 144.63 | −13.99% | HOLD |
| PUMA | EUR 19.14 | −16.96% | SELL |
| On | USD 38.86 | +23.45% | BUY |

Open: B2 valuation-date SNB basis (model-builder / market-ir), B8 filing-page citations in ratio notes (model-builder), and the `Checks!D159` literal (model-builder). PUMA's 90.74% Gordon TV/EV and 1.52 pp impairment-WACC gap are disclosed risks for group review, not failed implementation checks.
