# On — Phase 3 fix log (filings-analyst, 2026-11-26)

Task: agent_instructions/phase3/fix_on.md. Verifier report: findings/verification/phase3_2026-11-25.md. Conventions: D-018, D-019, D-022.

## Fixes made (facts_on.csv: 1,173 → 1,232 rows)

| # | verifier item | fix | rows |
|---|---|---|---|
| 1 | Net debt absent | `net_debt_excl_leases` + `net_debt_incl_leases` (non-IFRS, derived per D-019) for FY21–25, H1-26 (30 Jun), 9M-26 (30 Sep). Borrowings nil; fixed deposits are inside cash (note 4.1) [on-AR-FY2025, p.F-26/pdf182]. Company-printed "Net cash and cash equivalents" kept as `net_cash_and_equivalents_company` FY21–25 | +14, +5 |
| 2 | CF bridge | Interim `cash_begin`, `cash_end`, `fx_effect_on_cash`, `net_change_in_cash_before_fx` for H1-25/26 [on-H1-2026, p.F-5] and 9M-25/26 [on-Q3-2026, release CF]; FY `cash_begin`; `net_change_in_cash` (incl. FX, derived) all 9 periods; printed pre-FX line renamed `net_change_in_cash_before_fx` (D-022) | +16, +5, +9 |
| 3 | Split sums | Added the missing old-basis `revenue_asia_pacific_old` FY21 42.73 [on-AR-FY2021, p.F-12/pdf158], FY22 80.2 [on-AR-FY2022, p.F-11/pdf170]. On has no HQ/consolidation reconciling item (single segment); channel/product/region tables sum to net sales | +2 |
| 4 | NCI sign | n/a: On has no NCI in any period; NI = Class A + Class B allocation (check below) | 0 |
| 5 | Names | cash → cash_and_equivalents; lease_liabilities_non_current → _noncurrent; shares_outstanding_class_a/b → shares_outstanding_period_end_class_a/b; shares_outstanding_diluted_class_a/b (weighted avg) → shares_weighted_diluted_class_a/b; BS treasury_shares (CHF) → treasury_shares_equity; added `capex_total` (derived) for 9 periods. Currency already n/a on all count/% rows; EPS rows keep CHF (per-share money) | renamed 51; +9 |
| 6 | Page cites | FY22 rou_additions / rou_depreciation / rou_lease_modification → p.F-18/pdf177; FY23 goodwill → p.F-22/pdf177; FY24 credit_facility_committed → p.F-36/pdf191. FY21 total_assets / total_equity_and_liabilities 1236.52 → 1236.524 and capital_reserves 1043.99 → 1043.987 (full CHF-thousand precision) [on-AR-FY2021, p.F-5/pdf151]. FY21 own_retail_stores page correct (number in words "ten") [on-AR-FY2021, p.76/pdf79]; FY25 >90d receivables page correct (derived 2.0 + 6.2) [on-AR-FY2025, p.F-15/pdf171] | 8 |
| 6 | Zero rows | All On zero rows re-read on their cited pages: FY22/23 CF IPO/contingent lines, FY25 disposal proceeds, FY22 other reserves, FY23 restated other NCFL, dividends FY21–25 — all on page. FY21 `restricted_cash` = 0 **deleted**: no restricted-cash disclosure anywhere in the FY21 AR (NOT FOUND) | −1 |
| 7 | Notes format | every claim line in on_FY2021–25.md, on_2026_interim.md and on_accounting_summary.md now ends with `[source_id, page]`; derived and "none disclosed" lines cite the page read; red-flag lines checked by hand. Net-debt line added under item 15 in each note | — |

## Page re-check (script: value searched on the cited pdf page of every on-AR row)
- 16 rows not found verbatim on the page; all 16 are derived (sums of printed figures on that page: net_debt_incl_leases ×5, net_change_in_cash ×4, capex_total ×1, own-store sums ×4, >90d receivables ×2). 0 printed values off-page.

## Validator
```

```

## Identity checks (scratchpad script; tolerances: ±0.15 default, ±0.21 CF subtotals, ±0.25 split sums; restated FY23 BS lease lines used)
| check | period | lhs | rhs | diff | result |
|---|---|---|---|---|---|
| BS: TA = TE&L | 2021 FY | 1,236.524 | 1,236.524 | +0.000 | PASS |
| BS: TA = CA + NCA | 2021 FY | 1,236.524 | 1,236.524 | +0.000 | PASS |
| BS: TE&L = CL + NCL + E | 2021 FY | 1,236.524 | 1,236.523 | +0.001 | PASS |
| BS: CL = sum of lines (no borrowings line) | 2021 FY | 205.011 | 205.012 | -0.001 | PASS |
| BS: NCL = sum of lines (no borrowings line) | 2021 FY | 183.133 | 183.134 | -0.001 | PASS |
| BS: equity = sum of components (no NCI) | 2021 FY | 848.379 | 848.380 | -0.001 | PASS |
| CF: CFO+CFI+CFF = change before FX | 2021 FY | 576.354 | 576.354 | +0.000 | PASS |
| CF: CFO+CFI+CFF+FX = net_change_in_cash | 2021 FY | 562.486 | 562.486 | +0.000 | PASS |
| CF: begin + net change = end | 2021 FY | 653.081 | 653.081 | +0.000 | PASS |
| CF end = BS cash | 2021 FY | 653.081 | 653.081 | +0.000 | PASS |
| net_debt_excl = -cash | 2021 FY | -653.081 | -653.081 | +0.000 | PASS |
| net_debt_incl = excl + leases | 2021 FY | -472.222 | -472.222 | +0.000 | PASS |
| SEG: channel sum = revenue | 2021 FY | 724.591 | 724.591 | +0.000 | PASS |
| SEG: product sum = revenue | 2021 FY | 724.591 | 724.591 | +0.000 | PASS |
| SEG: region sum = revenue | 2021 FY | 724.630 | 724.591 | +0.039 | PASS |
| SEG: region_old sum = revenue | 2021 FY | 724.590 | 724.591 | -0.001 | PASS |
| NI = class A + class B allocation (no NCI) | 2021 FY | -170.228 | -170.227 | -0.001 | PASS |
| GP = revenue + cost_of_sales | 2021 FY | 430.286 | 430.286 | +0.000 | PASS |
| BS: TA = TE&L | 2022 FY | 1,382.400 | 1,382.400 | +0.000 | PASS |
| BS: TA = CA + NCA | 2022 FY | 1,382.400 | 1,382.400 | +0.000 | PASS |
| BS: TE&L = CL + NCL + E | 2022 FY | 1,382.400 | 1,382.400 | +0.000 | PASS |
| BS: CL = sum of lines (no borrowings line) | 2022 FY | 242.700 | 242.800 | -0.100 | PASS |
| BS: NCL = sum of lines (no borrowings line) | 2022 FY | 170.200 | 170.200 | -0.000 | PASS |
| BS: equity = sum of components (no NCI) | 2022 FY | 969.500 | 969.600 | -0.100 | PASS |
| CF: CFO+CFI+CFF = change before FX | 2022 FY | -303.600 | -303.600 | +0.000 | PASS |
| CF: CFO+CFI+CFF+FX = net_change_in_cash | 2022 FY | -282.100 | -282.100 | +0.000 | PASS |
| CF: begin + net change = end | 2022 FY | 371.000 | 371.000 | +0.000 | PASS |
| CF end = BS cash | 2022 FY | 371.000 | 371.000 | +0.000 | PASS |
| net_debt_excl = -cash | 2022 FY | -371.000 | -371.000 | +0.000 | PASS |
| net_debt_incl = excl + leases | 2022 FY | -210.600 | -210.600 | -0.000 | PASS |
| SEG: channel sum = revenue | 2022 FY | 1,222.100 | 1,222.100 | +0.000 | PASS |
| SEG: product sum = revenue | 2022 FY | 1,222.200 | 1,222.100 | +0.100 | PASS |
| SEG: region sum = revenue | 2022 FY | 1,222.100 | 1,222.100 | +0.000 | PASS |
| SEG: region_old sum = revenue | 2022 FY | 1,222.100 | 1,222.100 | +0.000 | PASS |
| NI = class A + class B allocation (no NCI) | 2022 FY | 57.700 | 57.700 | +0.000 | PASS |
| GP = revenue + cost_of_sales | 2022 FY | 684.900 | 684.900 | +0.000 | PASS |
| BS: TA = TE&L | 2023 FY | 1,593.000 | 1,593.000 | +0.000 | PASS |
| BS: TA = CA + NCA | 2023 FY | 1,593.000 | 1,593.000 | +0.000 | PASS |
| BS: TE&L = CL + NCL + E | 2023 FY | 1,593.000 | 1,593.000 | +0.000 | PASS |
| BS: CL = sum of lines (no borrowings line) | 2023 FY | 305.600 | 305.600 | +0.000 | PASS |
| BS: NCL = sum of lines (no borrowings line) | 2023 FY | 212.900 | 213.000 | -0.100 | PASS |
| BS: equity = sum of components (no NCI) | 2023 FY | 1,074.500 | 1,074.500 | +0.000 | PASS |
| CF: CFO+CFI+CFF = change before FX | 2023 FY | 163.200 | 163.200 | +0.000 | PASS |
| CF: CFO+CFI+CFF+FX = net_change_in_cash | 2023 FY | 123.600 | 123.600 | +0.000 | PASS |
| CF: begin + net change = end | 2023 FY | 494.600 | 494.600 | +0.000 | PASS |
| CF end = BS cash | 2023 FY | 494.600 | 494.600 | +0.000 | PASS |
| net_debt_excl = -cash | 2023 FY | -494.600 | -494.600 | +0.000 | PASS |
| net_debt_incl = excl + leases | 2023 FY | -265.600 | -265.600 | +0.000 | PASS |
| SEG: channel sum = revenue | 2023 FY | 1,792.100 | 1,792.100 | +0.000 | PASS |
| SEG: product sum = revenue | 2023 FY | 1,792.100 | 1,792.100 | +0.000 | PASS |
| SEG: region sum = revenue | 2023 FY | 1,792.000 | 1,792.100 | -0.100 | PASS |
| NI = class A + class B allocation (no NCI) | 2023 FY | 79.600 | 79.500 | +0.100 | PASS |
| GP = revenue + cost_of_sales | 2023 FY | 1,067.200 | 1,067.300 | -0.100 | PASS |
| BS: TA = TE&L | 2024 FY | 2,376.700 | 2,376.700 | +0.000 | PASS |
| BS: TA = CA + NCA | 2024 FY | 2,376.700 | 2,376.700 | +0.000 | PASS |
| BS: TE&L = CL + NCL + E | 2024 FY | 2,376.700 | 2,376.700 | +0.000 | PASS |
| BS: CL = sum of lines (no borrowings line) | 2024 FY | 660.400 | 660.400 | +0.000 | PASS |
| BS: NCL = sum of lines (no borrowings line) | 2024 FY | 324.500 | 324.500 | +0.000 | PASS |
| BS: equity = sum of components (no NCI) | 2024 FY | 1,391.800 | 1,391.800 | +0.000 | PASS |
| CF: CFO+CFI+CFF = change before FX | 2024 FY | 390.300 | 390.400 | -0.100 | PASS |
| CF: CFO+CFI+CFF+FX = net_change_in_cash | 2024 FY | 429.700 | 429.700 | +0.000 | PASS |
| CF: begin + net change = end | 2024 FY | 924.300 | 924.300 | +0.000 | PASS |
| CF end = BS cash | 2024 FY | 924.300 | 924.300 | +0.000 | PASS |
| net_debt_excl = -cash | 2024 FY | -924.300 | -924.300 | +0.000 | PASS |
| net_debt_incl = excl + leases | 2024 FY | -576.700 | -576.700 | -0.000 | PASS |
| SEG: channel sum = revenue | 2024 FY | 2,318.300 | 2,318.300 | +0.000 | PASS |
| SEG: product sum = revenue | 2024 FY | 2,318.300 | 2,318.300 | -0.000 | PASS |
| SEG: region sum = revenue | 2024 FY | 2,318.300 | 2,318.300 | -0.000 | PASS |
| NI = class A + class B allocation (no NCI) | 2024 FY | 242.300 | 242.200 | +0.100 | PASS |
| GP = revenue + cost_of_sales | 2024 FY | 1,405.700 | 1,405.700 | -0.000 | PASS |
| CF: CFO+CFI+CFF = change before FX | 2025 9M | 138.100 | 138.100 | +0.000 | PASS |
| CF: CFO+CFI+CFF+FX = net_change_in_cash | 2025 9M | 37.600 | 37.500 | +0.100 | PASS |
| CF: begin + net change = end | 2025 9M | 961.800 | 961.800 | +0.000 | PASS |
| SEG: channel sum = revenue | 2025 9M | 2,270.200 | 2,270.200 | +0.000 | PASS |
| SEG: product sum = revenue | 2025 9M | 2,270.200 | 2,270.200 | +0.000 | PASS |
| SEG: region sum = revenue | 2025 9M | 2,270.200 | 2,270.200 | +0.000 | PASS |
| GP = revenue + cost_of_sales | 2025 9M | 1,418.300 | 1,418.300 | +0.000 | PASS |
| BS: TA = TE&L | 2025 FY | 2,835.400 | 2,835.400 | +0.000 | PASS |
| BS: TA = CA + NCA | 2025 FY | 2,835.400 | 2,835.400 | +0.000 | PASS |
| BS: TE&L = CL + NCL + E | 2025 FY | 2,835.400 | 2,835.400 | +0.000 | PASS |
| BS: CL = sum of lines (no borrowings line) | 2025 FY | 724.400 | 724.300 | +0.100 | PASS |
| BS: NCL = sum of lines (no borrowings line) | 2025 FY | 478.600 | 478.600 | +0.000 | PASS |
| BS: equity = sum of components (no NCI) | 2025 FY | 1,632.400 | 1,632.400 | +0.000 | PASS |
| CF: CFO+CFI+CFF = change before FX | 2025 FY | 202.400 | 202.200 | +0.200 | PASS |
| CF: CFO+CFI+CFF+FX = net_change_in_cash | 2025 FY | 95.700 | 95.600 | +0.100 | PASS |
| CF: begin + net change = end | 2025 FY | 1,019.900 | 1,019.900 | +0.000 | PASS |
| CF end = BS cash | 2025 FY | 1,019.900 | 1,019.900 | +0.000 | PASS |
| net_debt_excl = -cash | 2025 FY | -1,019.900 | -1,019.900 | +0.000 | PASS |
| net_debt_incl = excl + leases | 2025 FY | -498.400 | -498.400 | -0.000 | PASS |
| SEG: channel sum = revenue | 2025 FY | 3,013.900 | 3,014.000 | -0.100 | PASS |
| SEG: product sum = revenue | 2025 FY | 3,013.900 | 3,014.000 | -0.100 | PASS |
| SEG: region sum = revenue | 2025 FY | 3,013.900 | 3,014.000 | -0.100 | PASS |
| NI = class A + class B allocation (no NCI) | 2025 FY | 203.700 | 203.700 | +0.000 | PASS |
| GP = revenue + cost_of_sales | 2025 FY | 1,893.600 | 1,893.700 | -0.100 | PASS |
| CF: CFO+CFI+CFF = change before FX | 2025 H1 | 22.700 | 22.600 | +0.100 | PASS |
| CF: CFO+CFI+CFF+FX = net_change_in_cash | 2025 H1 | -77.600 | -77.700 | +0.100 | PASS |
| CF: begin + net change = end | 2025 H1 | 846.600 | 846.600 | -0.000 | PASS |
| SEG: channel sum = revenue | 2025 H1 | 1,475.800 | 1,475.800 | +0.000 | PASS |
| SEG: product sum = revenue | 2025 H1 | 1,475.800 | 1,475.800 | +0.000 | PASS |
| SEG: region sum = revenue | 2025 H1 | 1,475.800 | 1,475.800 | +0.000 | PASS |
| GP = revenue + cost_of_sales | 2025 H1 | 896.100 | 896.100 | +0.000 | PASS |
| SEG: channel sum = revenue | 2025 Q2 | 749.300 | 749.200 | +0.100 | PASS |
| SEG: product sum = revenue | 2025 Q2 | 749.300 | 749.200 | +0.100 | PASS |
| SEG: region sum = revenue | 2025 Q2 | 749.300 | 749.200 | +0.100 | PASS |
| GP = revenue + cost_of_sales | 2025 Q2 | 460.800 | 460.800 | -0.000 | PASS |
| SEG: channel sum = revenue | 2025 Q3 | 794.300 | 794.400 | -0.100 | PASS |
| SEG: product sum = revenue | 2025 Q3 | 794.400 | 794.400 | +0.000 | PASS |
| SEG: region sum = revenue | 2025 Q3 | 794.400 | 794.400 | +0.000 | PASS |
| GP = revenue + cost_of_sales | 2025 Q3 | 522.200 | 522.300 | -0.100 | PASS |
| BS: TA = TE&L | 2026 9M | 3,661.100 | 3,661.100 | +0.000 | PASS |
| BS: TA = CA + NCA | 2026 9M | 3,661.100 | 3,661.100 | +0.000 | PASS |
| BS: TE&L = CL + NCL + E | 2026 9M | 3,661.100 | 3,661.100 | +0.000 | PASS |
| BS: CL = sum of lines (no borrowings line) | 2026 9M | 813.400 | 813.400 | +0.000 | PASS |
| BS: NCL = sum of lines (no borrowings line) | 2026 9M | 671.800 | 671.700 | +0.100 | PASS |
| BS: equity = sum of components (no NCI) | 2026 9M | 2,175.900 | 2,175.900 | +0.000 | PASS |
| CF: CFO+CFI+CFF = change before FX | 2026 9M | 253.200 | 253.200 | +0.000 | PASS |
| CF: CFO+CFI+CFF+FX = net_change_in_cash | 2026 9M | 318.900 | 319.100 | -0.200 | PASS |
| CF: begin + net change = end | 2026 9M | 1,339.000 | 1,339.000 | +0.000 | PASS |
| CF end = BS cash | 2026 9M | 1,339.000 | 1,339.000 | +0.000 | PASS |
| net_debt_excl = -cash | 2026 9M | -1,339.000 | -1,339.000 | +0.000 | PASS |
| net_debt_incl = excl + leases | 2026 9M | -606.400 | -606.400 | +0.000 | PASS |
| SEG: channel sum = revenue | 2026 9M | 2,613.700 | 2,613.600 | +0.100 | PASS |
| SEG: product sum = revenue | 2026 9M | 2,613.700 | 2,613.600 | +0.100 | PASS |
| SEG: region sum = revenue | 2026 9M | 2,613.600 | 2,613.600 | +0.000 | PASS |
| GP = revenue + cost_of_sales | 2026 9M | 1,766.000 | 1,766.000 | +0.000 | PASS |
| BS: TA = TE&L | 2026 H1 | 3,242.900 | 3,242.900 | +0.000 | PASS |
| BS: TA = CA + NCA | 2026 H1 | 3,242.900 | 3,242.900 | +0.000 | PASS |
| BS: TE&L = CL + NCL + E | 2026 H1 | 3,242.900 | 3,242.900 | +0.000 | PASS |
| BS: CL = sum of lines (no borrowings line) | 2026 H1 | 810.000 | 809.900 | +0.100 | PASS |
| BS: NCL = sum of lines (no borrowings line) | 2026 H1 | 521.500 | 521.400 | +0.100 | PASS |
| BS: equity = sum of components (no NCI) | 2026 H1 | 1,911.400 | 1,911.300 | +0.100 | PASS |
| CF: CFO+CFI+CFF = change before FX | 2026 H1 | 164.500 | 164.600 | -0.100 | PASS |
| CF: CFO+CFI+CFF+FX = net_change_in_cash | 2026 H1 | 185.600 | 185.700 | -0.100 | PASS |
| CF: begin + net change = end | 2026 H1 | 1,205.600 | 1,205.600 | +0.000 | PASS |
| CF end = BS cash | 2026 H1 | 1,205.600 | 1,205.600 | +0.000 | PASS |
| net_debt_excl = -cash | 2026 H1 | -1,205.600 | -1,205.600 | +0.000 | PASS |
| net_debt_incl = excl + leases | 2026 H1 | -643.100 | -643.100 | -0.000 | PASS |
| SEG: channel sum = revenue | 2026 H1 | 1,682.200 | 1,682.200 | +0.000 | PASS |
| SEG: product sum = revenue | 2026 H1 | 1,682.200 | 1,682.200 | +0.000 | PASS |
| SEG: region sum = revenue | 2026 H1 | 1,682.200 | 1,682.200 | -0.000 | PASS |
| GP = revenue + cost_of_sales | 2026 H1 | 1,090.000 | 1,090.000 | +0.000 | PASS |
| SEG: channel sum = revenue | 2026 Q2 | 850.300 | 850.300 | +0.000 | PASS |
| SEG: product sum = revenue | 2026 Q2 | 850.300 | 850.300 | +0.000 | PASS |
| SEG: region sum = revenue | 2026 Q2 | 850.300 | 850.300 | +0.000 | PASS |
| GP = revenue + cost_of_sales | 2026 Q2 | 555.700 | 555.700 | +0.000 | PASS |
| SEG: channel sum = revenue | 2026 Q3 | 931.500 | 931.400 | +0.100 | PASS |
| SEG: product sum = revenue | 2026 Q3 | 931.300 | 931.400 | -0.100 | PASS |
| SEG: region sum = revenue | 2026 Q3 | 931.400 | 931.400 | +0.000 | PASS |
| GP = revenue + cost_of_sales | 2026 Q3 | 676.000 | 675.900 | +0.100 | PASS |

TOTAL 149 checks, 0 FAIL

- FY2025 CFO+CFI+CFF = 202.4 vs printed 202.2: source rounding [on-AR-FY2025, p.F-7/pdf163].
