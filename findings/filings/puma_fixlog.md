# PUMA — Phase 3 fix log (2026-11-26, filings-analyst)

Task: `agent_instructions/phase3/fix_puma.md`. Verifier report: `findings/verification/phase3_2026-11-25.md`.
Staging file: `findings/filings/facts_puma.csv`, 1,208 → 1,244 rows. Fix scripts (session scratchpad, not committed) were applied as a post-process. Note: if `puma_extract/build.py` is re-run it will **drop these fixes**; re-apply them or port them into build.py first.

## Changes

| # | Verifier item | Fix | Rows |
|---|---|---|---|
| 1 | Net debt missing (FY21–H1-26) | Added `net_debt_excl_leases` and `net_debt_incl_leases` (non-IFRS, derived per D-019) for all 7 BS dates: FY21–25, H1-26, Q3-26 (30 Sep). FY21 non-current borrowings come from the note ([puma-AR-FY2021, p.291]; on the face they sit inside other non-current financial liabilities); FY22 from [puma-AR-FY2022, p.340]. PUMA has no short-term investments line. Company-printed `net_debt` kept or added: H1-26 1,103.9 and H1-25 1,051.3 [puma-H1-2026, p.3/pdf4]; Q3-26 1,078.3 and Q3-25 1,205.2 [puma-Q3-2026, p.6]. Printed = borrowings − cash (ties to the derivation exactly) | +17 |
| 2 | CF bridge H1-26 / H1-25 | Added `fx_effect_on_cash` −1.7 / +45.6 [puma-H1-2026, p.16/pdf17] | +2 |
| 3 | Split sums | PUMA's reconciling row is `seg_sales_central` ("central areas"), already present for FY23–25 and H1-26. For the FY2024 restated (new 8-segment) set, added the unchanged comparatives from [puma-AR-FY2025, p.314, p.324, p.326] (dtc, footwear, LatAm, GC, stichd sales + EBIT, central sales, central marketing), so the set sums on its own (D-020) | +10 |
| 4 | NCI sign / interim total NI | `net_income_nci` H1-25 / Q3-25 / 9M-25 flipped to +19.0 / +10.0 / +29.0 (note says "printed as deduction"). Added total `net_income` for H1-26, H1-25, Q2-26, Q3-26, Q3-25, 9M-26, 9M-25 = continuing + discontinued (no single printed line; PUMA's "Consolidated net income" line = attributable to shareholders) [puma-H1-2026, p.14/pdf15], [puma-Q3-2026, p.9] | 3 edits, +7 |
| 5 | D-018 names | `da_and_impairment`→`depreciation_amortization` (note: combined line includes impairment); `cf_fx_effect`→`fx_effect_on_cash`; `change_in_cash`→`net_change_in_cash`; `total_liabilities_and_equity`→`total_equity_and_liabilities`; `capex`→`capex_total` ("purchase of fixed assets" = PPE + intangibles; no split printed in the CF); `shares_outstanding_diluted`→`shares_weighted_diluted` (the IS line is the weighted diluted count); `shares_outstanding_yearend`→`shares_outstanding_period_end`; `treasury_shares_held`→`treasury_shares` (count); BS `treasury_shares` (EUR m)→`treasury_shares_value`; `employees_yearend`→`employees_period_end`; `employees_avg`→`employees_average`. Currency is already n/a on every non-monetary row (EPS/DPS stay EUR per share) | renames |
| 5b | Sign | Q3-26 `capex_total` 29.9 (text, unsigned) stored as −29.9, an outflow per D-016 [puma-Q3-2026, p.5] | 1 edit |
| 6 | Page cites | The verifier flagged no non-zero PUMA row. All 22 zero-valued rows were re-checked on the cited page: all correct (e.g. FY23 CF "Raising of current borrowings 0.0" [puma-AR-FY2023, p.280]; FY25 BS NCI 0.0 [puma-AR-FY2025, p.232]; FY21 "no reportable contingencies" [puma-AR-FY2021, p.291]) | 0 |
| 7 | Notes format | Every page cell and header bullet in `puma_FY2021..2025.md`, `puma_2026_interim.md` and `puma_accounting_summary.md` now carries inline `[source_id, p.N]`; cells marked "derived" now cite the primary-statement pages. Fixed one ambiguous cross-document cite (IAS 29 → [puma-AR-FY2024, p.238]). No prose added | — |

## Validator

```
$ python3 scripts/validate_facts.py findings/filings/facts_puma.csv data/SOURCES.md

```

## Identity checks (script: scratchpad check_puma.py; restated sets overlay the reported set of the same period, per D-016)

| check | period | formula | lhs | rhs | result |
|---|---|---|---|---|---|
| A = E + L | 2021 FY reported | total_assets vs total_equity_and_liabilities | 5728.3 | 5728.3 | PASS |
| A = E + CL + NCL | 2021 FY reported | TA vs E + CL + NCL | 5728.3 | 5728.3 | PASS |
| Equity = attrib + NCI | 2021 FY reported | total_equity vs attrib + nci | 2278.5 | 2278.5 | PASS |
| CF bridge | 2021 FY reported | cfo + cfi + cff + fx vs net_change_in_cash | 101.8 | 101.7 | PASS |
| NI = attrib + NCI | 2021 FY reported | net_income vs attrib + nci (nci positive) | 376.8 | 376.8 | PASS |
| channel split | 2021 FY reported | sales_wholesale + sales_dtc vs revenue | 6805.4 | 6805.4 | PASS |
| product split | 2021 FY reported | sales_footwear + sales_apparel + sales_accessories vs revenue | 6805.4 | 6805.4 | PASS |
| segments | 2021 FY reported | 7 segments vs seg_sales_total | 6805.3 | 6805.4 | PASS |
| segments + central | 2021 FY reported | seg_sales_total + seg_sales_central (HQ reconciling) vs revenue | 6805.4 | 6805.4 | PASS |
| A = E + L | 2022 FY reported | total_assets vs total_equity_and_liabilities | 6772.7 | 6772.7 | PASS |
| A = E + CL + NCL | 2022 FY reported | TA vs E + CL + NCL | 6772.7 | 6772.7 | PASS |
| Equity = attrib + NCI | 2022 FY reported | total_equity vs attrib + nci | 2538.8 | 2538.8 | PASS |
| CF bridge | 2022 FY reported | cfo + cfi + cff + fx vs net_change_in_cash | -294.5 | -294.4 | PASS |
| NI = attrib + NCI | 2022 FY reported | net_income vs attrib + nci (nci positive) | 424.4 | 424.4 | PASS |
| channel split | 2022 FY reported | sales_wholesale + sales_dtc vs revenue | 8465.1 | 8465.1 | PASS |
| product split | 2022 FY reported | sales_footwear + sales_apparel + sales_accessories vs revenue | 8465.2 | 8465.1 | PASS |
| segments | 2022 FY reported | 7 segments vs seg_sales_total | 8465.1 | 8465.1 | PASS |
| segments + central | 2022 FY reported | seg_sales_total + seg_sales_central (HQ reconciling) vs revenue | 8465.1 | 8465.1 | PASS |
| channel split | 2022 FY restated | sales_wholesale + sales_dtc vs revenue | 8465.1 | 8465.1 | PASS |
| product split | 2022 FY restated | sales_footwear + sales_apparel + sales_accessories vs revenue | 8465.2 | 8465.1 | PASS |
| segments | 2022 FY restated | 7 segments vs seg_sales_total | 8465.1 | 8465.1 | PASS |
| segments + central | 2022 FY restated | seg_sales_total + seg_sales_central (HQ reconciling) vs revenue | 8465.1 | 8465.1 | PASS |
| A = E + L | 2023 FY reported | total_assets vs total_equity_and_liabilities | 6640.4 | 6640.4 | PASS |
| A = E + CL + NCL | 2023 FY reported | TA vs E + CL + NCL | 6640.4 | 6640.4 | PASS |
| Equity = attrib + NCI | 2023 FY reported | total_equity vs attrib + nci | 2582.3 | 2582.3 | PASS |
| CF bridge | 2023 FY reported | cfo + cfi + cff + fx vs net_change_in_cash | 89.8 | 89.8 | PASS |
| NI = attrib + NCI | 2023 FY reported | net_income vs attrib + nci (nci positive) | 360.6 | 360.6 | PASS |
| channel split | 2023 FY reported | sales_wholesale + sales_dtc vs revenue | 8601.6 | 8601.7 | PASS |
| product split | 2023 FY reported | sales_footwear + sales_apparel + sales_accessories vs revenue | 8601.7 | 8601.7 | PASS |
| segments | 2023 FY reported | 7 segments vs seg_sales_total | 8571.3 | 8571.3 | PASS |
| segments + central | 2023 FY reported | seg_sales_total + seg_sales_central (HQ reconciling) vs revenue | 8601.7 | 8601.7 | PASS |
| channel split | 2023 FY restated | sales_wholesale + sales_dtc vs revenue | 8601.6 | 8601.7 | PASS |
| product split | 2023 FY restated | sales_footwear + sales_apparel + sales_accessories vs revenue | 8601.7 | 8601.7 | PASS |
| segments | 2023 FY restated | 7 segments vs seg_sales_total | 8571.4 | 8571.3 | PASS |
| segments + central | 2023 FY restated | seg_sales_total + seg_sales_central (HQ reconciling) vs revenue | 8601.7 | 8601.7 | PASS |
| A = E + L | 2024 FY reported | total_assets vs total_equity_and_liabilities | 7140.6 | 7140.6 | PASS |
| A = E + CL + NCL | 2024 FY reported | TA vs E + CL + NCL | 7140.6 | 7140.5 | PASS |
| Equity = attrib + NCI | 2024 FY reported | total_equity vs attrib + nci | 2828.6 | 2828.6 | PASS |
| CF bridge | 2024 FY reported | cfo + cfi + cff + fx vs net_change_in_cash | -184.7 | -184.7 | PASS |
| NI = attrib + NCI | 2024 FY reported | net_income vs attrib + nci (nci positive) | 342.3 | 342.3 | PASS |
| channel split | 2024 FY reported | sales_wholesale + sales_dtc vs revenue | 8817.2 | 8817.2 | PASS |
| product split | 2024 FY reported | sales_footwear + sales_apparel + sales_accessories vs revenue | 8817.2 | 8817.2 | PASS |
| segments | 2024 FY reported | 7 segments vs seg_sales_total | 8796.2 | 8796.2 | PASS |
| segments + central | 2024 FY reported | seg_sales_total + seg_sales_central (HQ reconciling) vs revenue | 8817.1 | 8817.2 | PASS |
| channel split | 2024 FY restated | sales_wholesale + sales_dtc vs revenue | 8398.0 | 8398.0 | PASS |
| product split | 2024 FY restated | sales_footwear + sales_apparel + sales_accessories vs revenue | 8398.0 | 8398.0 | PASS |
| segments | 2024 FY restated | 7 segments vs seg_sales_total | 8377.1 | 8377.1 | PASS |
| segments + central | 2024 FY restated | seg_sales_total + seg_sales_central (HQ reconciling) vs revenue | 8398.0 | 8398.0 | PASS |
| NI = attrib + NCI | 2025 9M restated | net_income vs attrib + nci (nci positive) | -279.9 | -279.9 | PASS |
| channel split | 2025 9M restated | sales_wholesale + sales_dtc vs revenue | 5731.2 | 5731.2 | PASS |
| product split | 2025 9M restated | sales_footwear + sales_apparel + sales_accessories vs revenue | 5731.2 | 5731.2 | PASS |
| region split | 2025 9M restated | sales_emea + sales_americas + sales_asia_pacific vs revenue | 5731.2 | 5731.2 | PASS |
| A = E + L | 2025 FY reported | total_assets vs total_equity_and_liabilities | 6454.6 | 6454.6 | PASS |
| A = E + CL + NCL | 2025 FY reported | TA vs E + CL + NCL | 6454.6 | 6454.6 | PASS |
| Equity = attrib + NCI | 2025 FY reported | total_equity vs attrib + nci | 1760.9 | 1760.9 | PASS |
| CF bridge | 2025 FY reported | cfo + cfi + cff + fx vs net_change_in_cash | -78.2 | -78.2 | PASS |
| NI = attrib + NCI | 2025 FY reported | net_income vs attrib + nci (nci positive) | -615.2 | -615.2 | PASS |
| channel split | 2025 FY reported | sales_wholesale + sales_dtc vs revenue | 7296.1 | 7296.2 | PASS |
| product split | 2025 FY reported | sales_footwear + sales_apparel + sales_accessories vs revenue | 7296.2 | 7296.2 | PASS |
| segments | 2025 FY reported | 7 segments vs seg_sales_total | 7272.9 | 7272.9 | PASS |
| segments + central | 2025 FY reported | seg_sales_total + seg_sales_central (HQ reconciling) vs revenue | 7296.2 | 7296.2 | PASS |
| CF bridge | 2025 H1 reported | cfo + cfi + cff + fx vs net_change_in_cash | -75.7 | -75.6 | PASS |
| NI = attrib + NCI | 2025 H1 restated | net_income vs attrib + nci (nci positive) | -227.6 | -227.6 | PASS |
| channel split | 2025 H1 restated | sales_wholesale + sales_dtc vs revenue | 3861.1 | 3861.1 | PASS |
| NI = attrib + NCI | 2025 Q3 restated | net_income vs attrib + nci (nci positive) | -52.2 | -52.3 | PASS |
| channel split | 2025 Q3 restated | sales_wholesale + sales_dtc vs revenue | 1870.1 | 1870.1 | PASS |
| product split | 2025 Q3 restated | sales_footwear + sales_apparel + sales_accessories vs revenue | 1870.2 | 1870.1 | PASS |
| region split | 2025 Q3 restated | sales_emea + sales_americas + sales_asia_pacific vs revenue | 1870.2 | 1870.1 | PASS |
| NI = attrib + NCI | 2026 9M reported | net_income vs attrib + nci (nci positive) | -101.2 | -101.2 | PASS |
| channel split | 2026 9M reported | sales_wholesale + sales_dtc vs revenue | 5330.6 | 5330.6 | PASS |
| product split | 2026 9M reported | sales_footwear + sales_apparel + sales_accessories vs revenue | 5330.6 | 5330.6 | PASS |
| region split | 2026 9M reported | sales_emea + sales_americas + sales_asia_pacific vs revenue | 5330.5 | 5330.6 | PASS |
| A = E + L | 2026 H1 reported | total_assets vs total_equity_and_liabilities | 6363.4 | 6363.4 | PASS |
| A = E + CL + NCL | 2026 H1 reported | TA vs E + CL + NCL | 6363.4 | 6363.4 | PASS |
| CF bridge | 2026 H1 reported | cfo + cfi + cff + fx vs net_change_in_cash | 82.5 | 82.5 | PASS |
| NI = attrib + NCI | 2026 H1 reported | net_income vs attrib + nci (nci positive) | -46.3 | -46.3 | PASS |
| channel split | 2026 H1 reported | sales_wholesale + sales_dtc vs revenue | 3554.4 | 3554.4 | PASS |
| product split | 2026 H1 reported | sales_footwear + sales_apparel + sales_accessories vs revenue | 3554.4 | 3554.4 | PASS |
| segments | 2026 H1 reported | 7 segments vs seg_sales_total | 3533.4 | 3533.3 | PASS |
| segments + central | 2026 H1 reported | seg_sales_total + seg_sales_central (HQ reconciling) vs revenue | 3554.4 | 3554.4 | PASS |
| NI = attrib + NCI | 2026 Q2 reported | net_income vs attrib + nci (nci positive) | -72.8 | -72.8 | PASS |
| A = E + L | 2026 Q3 reported | total_assets vs total_equity_and_liabilities | 6195.2 | 6195.2 | PASS |
| A = E + CL + NCL | 2026 Q3 reported | TA vs E + CL + NCL | 6195.2 | 6195.3 | PASS |
| NI = attrib + NCI | 2026 Q3 reported | net_income vs attrib + nci (nci positive) | -54.9 | -54.9 | PASS |
| channel split | 2026 Q3 reported | sales_wholesale + sales_dtc vs revenue | 1776.2 | 1776.2 | PASS |
| product split | 2026 Q3 reported | sales_footwear + sales_apparel + sales_accessories vs revenue | 1776.1 | 1776.2 | PASS |
| region split | 2026 Q3 reported | sales_emea + sales_americas + sales_asia_pacific vs revenue | 1776.2 | 1776.2 | PASS |
| printed net debt | 2026 H1 non-IFRS | net_debt (printed) vs net_debt_excl_leases | 1103.9 | 1103.9 | PASS |
| printed net debt | 2026 Q3 non-IFRS | net_debt (printed) vs net_debt_excl_leases | 1078.3 | 1078.3 | PASS |
89 checks, 0 FAIL (tolerance +/-0.15)
