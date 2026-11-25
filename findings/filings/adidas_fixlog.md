# adidas — Phase 3 fix log (2026-11-26, filings-analyst)

Task: agent_instructions/phase3/fix_adidas.md. Verifier report: findings/verification/phase3_2026-11-25.md. Decisions: D-018, D-019, D-021.

## Changes to findings/filings/facts_adidas.csv (1,604 -> 1,647 rows)

| # | verifier FAIL | fix | rows |
|---|---|---|---|
| 1 | net debt (D-019) | `net_debt_excl_leases` + `net_debt_incl_leases` (non-IFRS, derived) for all 9 BS dates: FY21-25, H1-25, H1-26, Q3-25, Q3-26; kept own `net_cash` FY21 1,334 [adidas-AR-FY2021, p.169] and `adjusted_net_borrowings` | +18 |
| 2 | CF bridge, one basis | restated FY22 set completed: cfi 495, cff -2,963, cash_end 798 [adidas-AR-FY2023, p.195-196]; restated FY23 set completed: cff -1,425 [adidas-AR-FY2024, p.364], fx -40, net change 633, cash_begin 798, cash_end 1,431 [adidas-AR-FY2024, p.365]. adidas already had fx_effect_on_cash for every CF period (no PUMA-type gap) | +8 |
| 3 | split sums | regional HQ: H1-26 91, H1-25 41 printed [adidas-H1-2026, p.31]; FY23 restated 83 [adidas-AR-FY2024, p.445]; Q3/9M-26/25 derived [adidas-Q3-2026, p.11, 13]. product: FY22 -117 [adidas-AR-FY2022, p.276], FY23 83 [adidas-AR-FY2023, p.275] printed; FY24 -7 [adidas-AR-FY2024, p.445] and FY24 restated -10 [adidas-AR-FY2025, p.395] derived. channel: FY24 21, FY25 47 [adidas-AR-FY2025, p.80], Q3/9M derived [adidas-Q3-2026, p.11, 13] | +17 |
| 4 | NCI sign | adidas net_income_nci already positive in all 13 periods; total net_income present for every period (checked below) | 0 |
| 5 | names (D-018) | cash -> cash_and_equivalents; da_and_impairment -> depreciation_amortization; net_change_cash -> net_change_in_cash; short/long_term_borrowings -> current/noncurrent_borrowings; total_liabilities_and_equity -> total_equity_and_liabilities; shares_outstanding_basic/diluted -> shares_weighted_basic/diluted; shares_outstanding_year_end -> shares_outstanding_period_end; employees_year_end -> employees_period_end. All non-monetary rows already currency n/a (EPS/DPS keep EUR, tariff refund keeps USD: monetary) | renamed |
| 6 | page cites | seg_revenue_hq_consolidation FY24 446 -> 445 [adidas-AR-FY2024, p.445]; FY25 396 -> 395 [adidas-AR-FY2025, p.395] (value "51" printed on p.395, not p.397 as the verifier noted). All 27 zero-valued rows re-read on their cited page: all show "–"/"—"/"0" on the cited page's label line; no change | 2 |
| 7 | notes format | adidas_FY2021..FY2025.md: Page column -> Source column `[source_id, p.N]` per row; adidas_2026_interim.md: every `(pN)` -> `[adidas-H1-2026 / adidas-Q3-2026, p.N]`, uncited cells given search-range cites; adidas_accounting_summary.md: every "..." range expanded to per-year cites; one net-debt row added | — |

Page re-check script (pdftotext per cited page, all non-zero rows): only text-form values (e.g. "€ 0.4 billion", "€ 770,208,985.42", "22.0") and derived rows (net debt, derived reconciling items) are not matched literally; all checked by eye.

Basis note for model: no `capex_total` sign change; it is the printed KPI (positive) while CF parts are negative (D-021).

## Validator

`python3 scripts/validate_facts.py findings/filings/facts_adidas.csv data/SOURCES.md` -> `facts.csv: 1647 rows, 0 errors`

## Identity checks (script in session scratchpad; tolerance 1 = rounding in printed figures)

Restated sets: CF = restated rows only; regions = restated rows only where the segment structure changed (FY23), else restated overlaid on reported (D-009 stores only changed lines).

| check | lhs | rhs | diff | result |
|---|---|---|---|---|
| 2021 FY reported TA = E+L | 22137 | 22137 | +0 | PASS |
| 2021 FY reported TA = CA+NCA | 22137 | 22137 | +0 | PASS |
| 2021 FY reported E+L = E+CL+NCL | 22137 | 22136 | +1 | PASS |
| 2021 FY reported equity = attrib + NCI | 7837 | 7837 | +0 | PASS |
| 2021 FY reported net_debt_excl_leases recompute | -1333 | -1333 | +0 | PASS |
| 2021 FY reported net_debt_incl_leases recompute | 1503 | 1503 | +0 | PASS |
| 2021 FY reported NI = attrib + NCI (NCI=42, >=0: True) | 2158 | 2158 | +0 | PASS |
| 2021 FY reported GP = revenue - COGS | 10765 | 10765 | +0 | PASS |
| 2021 FY reported CFO+CFI+CFF+IAS29+FX = net change in cash | -166 | -165 | -1 | PASS |
| 2021 FY reported cash_begin + net change = cash_end | 3829 | 3828 | +1 | PASS |
| 2021 FY reported regions+HQ (6 rows) = revenue | 21233 | 21234 | -1 | PASS |
| 2021 FY reported product+reconciliation = revenue | 21234 | 21234 | +0 | PASS |
| 2021 FY restated regions+HQ (6 rows) = revenue | 21233 | 21234 | -1 | PASS |
| 2021 FY restated product+reconciliation = revenue | 21234 | 21234 | +0 | PASS |
| 2022 FY reported TA = E+L | 20296 | 20296 | +0 | PASS |
| 2022 FY reported TA = CA+NCA | 20296 | 20295 | +1 | PASS |
| 2022 FY reported E+L = E+CL+NCL | 20296 | 20296 | +0 | PASS |
| 2022 FY reported equity = attrib + NCI | 5351 | 5351 | +0 | PASS |
| 2022 FY reported net_debt_excl_leases recompute | 2675 | 2675 | +0 | PASS |
| 2022 FY reported net_debt_incl_leases recompute | 5661 | 5661 | +0 | PASS |
| 2022 FY reported NI = attrib + NCI (NCI=26, >=0: True) | 638 | 638 | +0 | PASS |
| 2022 FY reported GP = revenue - COGS | 10644 | 10644 | +0 | PASS |
| 2022 FY reported CFO+CFI+CFF+IAS29+FX = net change in cash | -3030 | -3031 | +1 | PASS |
| 2022 FY reported cash_begin + net change = cash_end | 797 | 798 | -1 | PASS |
| 2022 FY reported regions+HQ (7 rows) = revenue | 22511 | 22511 | +0 | PASS |
| 2022 FY reported product+reconciliation = revenue | 22510 | 22511 | -1 | PASS |
| 2022 FY restated CFO+CFI+CFF+IAS29 = sum of cash flows | -3011 | -3011 | +0 | PASS |
| 2022 FY restated CFO+CFI+CFF+IAS29+FX = net change in cash | -3050 | -3051 | +1 | PASS |
| 2022 FY restated cash_begin + net change = cash_end | 798 | 798 | +0 | PASS |
| 2022 FY restated regions+HQ (7 rows) = revenue | 22511 | 22511 | +0 | PASS |
| 2022 FY restated product+reconciliation = revenue | 22510 | 22511 | -1 | PASS |
| 2023 FY reported TA = E+L | 18020 | 18020 | +0 | PASS |
| 2023 FY reported TA = CA+NCA | 18020 | 18020 | +0 | PASS |
| 2023 FY reported E+L = E+CL+NCL | 18020 | 18020 | +0 | PASS |
| 2023 FY reported equity = attrib + NCI | 4925 | 4925 | +0 | PASS |
| 2023 FY reported net_debt_excl_leases recompute | 1514 | 1514 | +0 | PASS |
| 2023 FY reported net_debt_incl_leases recompute | 4098 | 4098 | +0 | PASS |
| 2023 FY reported NI = attrib + NCI (NCI=61, >=0: True) | -14 | -14 | +0 | PASS |
| 2023 FY reported GP = revenue - COGS | 10184 | 10183 | +1 | PASS |
| 2023 FY reported CFO+CFI+CFF+IAS29 = sum of cash flows | 673 | 673 | +0 | PASS |
| 2023 FY reported CFO+CFI+CFF+IAS29+FX = net change in cash | 633 | 633 | +0 | PASS |
| 2023 FY reported cash_begin + net change = cash_end | 1431 | 1431 | +0 | PASS |
| 2023 FY reported regions+HQ (7 rows) = revenue | 21427 | 21427 | +0 | PASS |
| 2023 FY reported product+reconciliation = revenue | 21428 | 21427 | +1 | PASS |
| 2023 FY restated CFO+CFI+CFF+IAS29 = sum of cash flows | 674 | 674 | +0 | PASS |
| 2023 FY restated CFO+CFI+CFF+IAS29+FX = net change in cash | 634 | 633 | +1 | PASS |
| 2023 FY restated cash_begin + net change = cash_end | 1431 | 1431 | +0 | PASS |
| 2023 FY restated regions+HQ (8 rows) = revenue | 21427 | 21427 | +0 | PASS |
| 2023 FY restated product+reconciliation = revenue | 21427 | 21427 | +0 | PASS |
| 2024 FY reported TA = E+L | 20655 | 20655 | +0 | PASS |
| 2024 FY reported TA = CA+NCA | 20655 | 20655 | +0 | PASS |
| 2024 FY reported E+L = E+CL+NCL | 20655 | 20654 | +1 | PASS |
| 2024 FY reported equity = attrib + NCI | 5867 | 5868 | -1 | PASS |
| 2024 FY reported net_debt_excl_leases recompute | 30 | 30 | +0 | PASS |
| 2024 FY reported net_debt_incl_leases recompute | 3132 | 3132 | +0 | PASS |
| 2024 FY reported NI = attrib + NCI (NCI=68, >=0: True) | 832 | 832 | +0 | PASS |
| 2024 FY reported GP = revenue - COGS | 12026 | 12025 | +1 | PASS |
| 2024 FY reported CFO+CFI+CFF+IAS29 = sum of cash flows | 995 | 995 | +0 | PASS |
| 2024 FY reported CFO+CFI+CFF+IAS29+FX = net change in cash | 1024 | 1024 | +0 | PASS |
| 2024 FY reported cash_begin + net change = cash_end | 2455 | 2455 | +0 | PASS |
| 2024 FY reported regions+HQ (8 rows) = revenue | 23684 | 23683 | +1 | PASS |
| 2024 FY reported product+reconciliation = revenue | 23683 | 23683 | +0 | PASS |
| 2024 FY reported channel+reconciliation = revenue | 23683 | 23683 | +0 | PASS |
| 2024 FY restated regions+HQ (8 rows) = revenue | 23684 | 23683 | +1 | PASS |
| 2024 FY restated product+reconciliation = revenue | 23683 | 23683 | +0 | PASS |
| 2024 FY restated channel+reconciliation = revenue | 23683 | 23683 | +0 | PASS |
| 2025 9M reported NI = attrib + NCI (NCI=36, >=0: True) | 1295 | 1295 | +0 | PASS |
| 2025 9M reported GP = revenue - COGS | 9717 | 9717 | +0 | PASS |
| 2025 9M reported regions+HQ (7 rows) = revenue | 18735 | 18735 | +0 | PASS |
| 2025 9M reported product+reconciliation = revenue | 18735 | 18735 | +0 | PASS |
| 2025 9M reported channel+reconciliation = revenue | 18735 | 18735 | +0 | PASS |
| 2025 FY reported TA = E+L | 20262 | 20262 | +0 | PASS |
| 2025 FY reported TA = CA+NCA | 20262 | 20262 | +0 | PASS |
| 2025 FY reported E+L = E+CL+NCL | 20262 | 20262 | +0 | PASS |
| 2025 FY reported equity = attrib + NCI | 6125 | 6125 | +0 | PASS |
| 2025 FY reported net_debt_excl_leases recompute | 1024 | 1024 | +0 | PASS |
| 2025 FY reported net_debt_incl_leases recompute | 3937 | 3937 | +0 | PASS |
| 2025 FY reported NI = attrib + NCI (NCI=45, >=0: True) | 1385 | 1385 | +0 | PASS |
| 2025 FY reported GP = revenue - COGS | 12804 | 12805 | -1 | PASS |
| 2025 FY reported CFO+CFI+CFF+IAS29 = sum of cash flows | -756 | -755 | -1 | PASS |
| 2025 FY reported CFO+CFI+CFF+IAS29+FX = net change in cash | -838 | -838 | +0 | PASS |
| 2025 FY reported cash_begin + net change = cash_end | 1617 | 1617 | +0 | PASS |
| 2025 FY reported regions+HQ (8 rows) = revenue | 24811 | 24811 | +0 | PASS |
| 2025 FY reported product+reconciliation = revenue | 24811 | 24811 | +0 | PASS |
| 2025 FY reported channel+reconciliation = revenue | 24811 | 24811 | +0 | PASS |
| 2025 H1 reported TA = E+L | 19499 | 19499 | +0 | PASS |
| 2025 H1 reported TA = CA+NCA | 19499 | 19499 | +0 | PASS |
| 2025 H1 reported E+L = E+CL+NCL | 19499 | 19499 | +0 | PASS |
| 2025 H1 reported equity = attrib + NCI | 5554 | 5555 | -1 | PASS |
| 2025 H1 reported net_debt_excl_leases recompute | 1844 | 1844 | +0 | PASS |
| 2025 H1 reported net_debt_incl_leases recompute | 4708 | 4708 | +0 | PASS |
| 2025 H1 reported NI = attrib + NCI (NCI=12, >=0: True) | 810 | 810 | +0 | PASS |
| 2025 H1 reported GP = revenue - COGS | 6282 | 6282 | +0 | PASS |
| 2025 H1 reported CFO+CFI+CFF+IAS29 = sum of cash flows | -1619 | -1619 | +0 | PASS |
| 2025 H1 reported CFO+CFI+CFF+IAS29+FX = net change in cash | -1687 | -1687 | +0 | PASS |
| 2025 H1 reported cash_begin + net change = cash_end | 768 | 768 | +0 | PASS |
| 2025 H1 reported regions+HQ (7 rows) = revenue | 12106 | 12105 | +1 | PASS |
| 2025 H1 reported product+reconciliation = revenue | 12106 | 12105 | +1 | PASS |
| 2025 Q2 reported NI = attrib + NCI (NCI=11, >=0: True) | 381 | 380 | +1 | PASS |
| 2025 Q2 reported GP = revenue - COGS | 3077 | 3077 | +0 | PASS |
| 2025 Q3 reported TA = E+L | 20147 | 20147 | +0 | PASS |
| 2025 Q3 reported TA = CA+NCA | 20147 | 20148 | -1 | PASS |
| 2025 Q3 reported E+L = E+CL+NCL | 20147 | 20147 | +0 | PASS |
| 2025 Q3 reported equity = attrib + NCI | 6079 | 6080 | -1 | PASS |
| 2025 Q3 reported net_debt_excl_leases recompute | 1528 | 1528 | +0 | PASS |
| 2025 Q3 reported net_debt_incl_leases recompute | 4399 | 4399 | +0 | PASS |
| 2025 Q3 reported NI = attrib + NCI (NCI=23, >=0: True) | 485 | 484 | +1 | PASS |
| 2025 Q3 reported GP = revenue - COGS | 3435 | 3435 | +0 | PASS |
| 2025 Q3 reported regions+HQ (7 rows) = revenue | 6630 | 6630 | +0 | PASS |
| 2025 Q3 reported product+reconciliation = revenue | 6630 | 6630 | +0 | PASS |
| 2025 Q3 reported channel+reconciliation = revenue | 6630 | 6630 | +0 | PASS |
| 2026 9M reported NI = attrib + NCI (NCI=43, >=0: True) | 1586 | 1586 | +0 | PASS |
| 2026 9M reported GP = revenue - COGS | 10850 | 10849 | +1 | PASS |
| 2026 9M reported regions+HQ (7 rows) = revenue | 20587 | 20587 | +0 | PASS |
| 2026 9M reported product+reconciliation = revenue | 20586 | 20587 | -1 | PASS |
| 2026 9M reported channel+reconciliation = revenue | 20587 | 20587 | +0 | PASS |
| 2026 H1 reported TA = E+L | 21064 | 21064 | +0 | PASS |
| 2026 H1 reported TA = CA+NCA | 21064 | 21064 | +0 | PASS |
| 2026 H1 reported E+L = E+CL+NCL | 21064 | 21064 | +0 | PASS |
| 2026 H1 reported equity = attrib + NCI | 6351 | 6351 | +0 | PASS |
| 2026 H1 reported net_debt_excl_leases recompute | 1890 | 1890 | +0 | PASS |
| 2026 H1 reported net_debt_incl_leases recompute | 4819 | 4819 | +0 | PASS |
| 2026 H1 reported NI = attrib + NCI (NCI=34, >=0: True) | 871 | 871 | +0 | PASS |
| 2026 H1 reported GP = revenue - COGS | 6909 | 6908 | +1 | PASS |
| 2026 H1 reported CFO+CFI+CFF+IAS29 = sum of cash flows | -479 | -480 | +1 | PASS |
| 2026 H1 reported CFO+CFI+CFF+IAS29+FX = net change in cash | -457 | -458 | +1 | PASS |
| 2026 H1 reported cash_begin + net change = cash_end | 1159 | 1159 | +0 | PASS |
| 2026 H1 reported regions+HQ (7 rows) = revenue | 13334 | 13335 | -1 | PASS |
| 2026 H1 reported product+reconciliation = revenue | 13336 | 13335 | +1 | PASS |
| 2026 Q2 reported NI = attrib + NCI (NCI=29, >=0: True) | 384 | 384 | +0 | PASS |
| 2026 Q2 reported GP = revenue - COGS | 3540 | 3540 | +0 | PASS |
| 2026 Q3 reported TA = E+L | 21447 | 21447 | +0 | PASS |
| 2026 Q3 reported TA = CA+NCA | 21447 | 21447 | +0 | PASS |
| 2026 Q3 reported E+L = E+CL+NCL | 21447 | 21448 | -1 | PASS |
| 2026 Q3 reported equity = attrib + NCI | 6660 | 6660 | +0 | PASS |
| 2026 Q3 reported net_debt_excl_leases recompute | 1428 | 1428 | +0 | PASS |
| 2026 Q3 reported net_debt_incl_leases recompute | 4333 | 4333 | +0 | PASS |
| 2026 Q3 reported NI = attrib + NCI (NCI=9, >=0: True) | 715 | 715 | +0 | PASS |
| 2026 Q3 reported GP = revenue - COGS | 3941 | 3941 | +0 | PASS |
| 2026 Q3 reported regions+HQ (7 rows) = revenue | 7252 | 7252 | +0 | PASS |
| 2026 Q3 reported product+reconciliation = revenue | 7252 | 7252 | +0 | PASS |
| 2026 Q3 reported channel+reconciliation = revenue | 7252 | 7252 | +0 | PASS |

TOTAL 142 checks, 0 FAIL (tolerance 1 = source rounding; net-debt recompute tolerance 0)
