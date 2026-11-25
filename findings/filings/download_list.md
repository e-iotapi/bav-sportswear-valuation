# Phase 1 download list: primary filings

- **Status 2026-11-25:** the user approved R1–R26 and all 26 were downloaded with curl by the orchestrator. Every PDF opens in pdfinfo, and sha256 checksums are in data/SOURCES.md. on-AR-FY2021 and on-AR-FY2024 hit a TLS drop and were re-fetched in full with resume. Extras X1–X8 were not downloaded.

- Prepared 2026-11-25 by filings-analyst. **Downloads approved: no.**
- Every URL was located on the company IR page or SEC EDGAR, then HEAD-checked on 2026-11-25. All returned HTTP 200, and the sizes below are the `content-length` values from those checks.
  - adidas IR page: https://www.adidas-group.com/en/investors/financial-reports
  - PUMA IR page: https://about.puma.com/en/investor-relations/financial-publications
  - On IR page: https://investors.on-running.com/financials/annual-reports/default.aspx
  - On on EDGAR: CIK 1858985
- adidas PDFs are hosted on `res.cloudinary.com/confirmed-web/...`. That is the CDN adidas-group.com links to directly from its IR page, so it counts as an official company source.
- On's IR PDFs go through a 302 redirect from `investors.on-running.com/files/...` to `s21.q4cdn.com/241001792/...`, which is On's Q4 Inc. IR host.
- EDGAR documents are HTML, not PDF, so their proposed local paths end in `.htm`. See open question 1.
- Required rows: R1–R26. Recommended extras: X1–X8, which support Module 3/4 items (non-IFRS reconciliation, interim cash flow and segment data).

## Required documents

| # | proposed id | title | official URL | type | approx size | proposed local_path | notes |
|---|---|---|---|---|---|---|---|
| R1 | adidas-AR-FY2021 | adidas Annual Report 2021 (EN) | https://res.cloudinary.com/confirmed-web/raw/upload/v1706005125/adidas-group/investors/financial-publications/2021/ar21_en_gfzgnv.pdf | PDF | 6.5 MB | data/raw/adidas/adidas-AR-FY2021.pdf | Group IFRS annual report. The Reebok divestment (discontinued ops) falls in this year. |
| R2 | adidas-AR-FY2022 | adidas Annual Report 2022 (EN) | https://res.cloudinary.com/confirmed-web/raw/upload/v1712819567/adidas-group/investors/financial-publications/2022/annual_report_2022_en_secured_o5hwex.pdf | PDF | 11.8 MB | data/raw/adidas/adidas-AR-FY2022.pdf | "secured" = locked PDF. Check that pdftotext can still extract text. |
| R3 | adidas-AR-FY2023 | adidas Annual Report 2023 (EN) | https://res.cloudinary.com/confirmed-web/image/upload/v1714487129/adidas-group/investors/financial-publications/2023/2023_annual_report_adidas_EN_final_cctsob.pdf | PDF | 21.0 MB | data/raw/adidas/adidas-AR-FY2023.pdf | Yeezy write-down and sell-off year |
| R4 | adidas-AR-FY2024 | adidas Annual Report 2024 (EN) | https://res.cloudinary.com/confirmed-web/image/upload/v1742283416/adidas-group/investors/financial-publications/2024/Q4/adidas_annual_report_2024_EN_Final_secured_c8nukv.pdf | PDF | 18.7 MB | data/raw/adidas/adidas-AR-FY2024.pdf | locked PDF |
| R5 | adidas-AR-FY2025 | adidas Annual Report 2025 (EN) | https://res.cloudinary.com/confirmed-web/image/upload/v1790580010/adidas-group/investors/financial-publications/2025/FY/2025_annual_report_adidas_EN_kpmxtm.pdf | PDF | 38.8 MB | data/raw/adidas/adidas-AR-FY2025.pdf | The Cloudinary version stamp (v1790580010) points to an upload around Sep 2026, well after the Mar 2026 publication. It may be a re-upload or corrected version. Check the cover and imprint date once downloaded. |
| R6 | adidas-H1-2026 | adidas Half-Year Report 2026 (EN) | https://res.cloudinary.com/confirmed-web/image/upload/v1785388904/adidas-group/investors/financial-publications/2026/Q2/EN/H1_Report_2026_en_emhpcd.pdf | PDF | 8.0 MB | data/raw/adidas/adidas-H1-2026.pdf | interim management report and condensed FS |
| R7 | adidas-Q3-2026 | adidas AG Q3 2026 Results (EN) | https://res.cloudinary.com/confirmed-web/image/upload/v1793254983/adidas-group/investors/financial-publications/2026/Q3/EN/adidas_AG_Q3_2026_Results_EN_Final_g9q4fz.pdf | PDF | 0.4 MB | data/raw/adidas/adidas-Q3-2026.pdf | adidas issues a results release for Q3, not a separate quarterly statement. X2 adds more detail. |
| R8 | puma-AR-FY2021 | PUMA Annual Report 2021 | https://about.puma.com/sites/default/files/financial-report/2021/puma-annual-report-2021.pdf | PDF | 12.0 MB | data/raw/puma/puma-AR-FY2021.pdf | |
| R9 | puma-AR-FY2022 | PUMA Annual Report 2022 | https://about.puma.com/sites/default/files/financial-report/2022/puma-annual-report-2022-1.pdf | PDF | 11.5 MB | data/raw/puma/puma-AR-FY2022.pdf | |
| R10 | puma-AR-FY2023 | PUMA Annual Report 2023 | https://about.puma.com/sites/default/files/financial-report/2023/puma-annual-report-2023.pdf | PDF | 12.5 MB | data/raw/puma/puma-AR-FY2023.pdf | |
| R11 | puma-AR-FY2024 | PUMA Annual Report 2024 (EN) | https://about.puma.com/sites/default/files/financial-report/2024/puma-annual-report-2024-en-final_0.pdf | PDF | 7.4 MB | data/raw/puma/puma-AR-FY2024.pdf | |
| R12 | puma-AR-FY2025 | PUMA Annual Report 2025 (EN) | https://about.puma.com/sites/default/files/financial-report/2025/puma-annual-report-2025-en_1.pdf | PDF | 9.6 MB | data/raw/puma/puma-AR-FY2025.pdf | Inventory clean-up year. The `_1` suffix suggests a replaced upload. |
| R13 | puma-H1-2026 | PUMA Half-Year Financial Report 2026 | https://about.puma.com/sites/default/files/financial-report/2026/2026-half-year-financial-report-final_0.pdf | PDF | 2.0 MB | data/raw/puma/puma-H1-2026.pdf | |
| R14 | puma-Q3-2026 | PUMA Q3 2026 results release (EN) | https://about.puma.com/sites/default/files/financial-report/2026/puma-q3-2026-release-eng-final.pdf | PDF | 0.3 MB | data/raw/puma/puma-Q3-2026.pdf | Since 2023 PUMA has published only a release for Q1/Q3 (no "quarterly statement" PDF listed). |
| R15 | on-20F-FY2021 | On Holding AG Form 20-F, FY ended 31 Dec 2021 (filed 2022-03-18) | https://www.sec.gov/Archives/edgar/data/1858985/000185898522000006/onholdingag-20211231.htm | HTML (iXBRL) | 4.8 MB | data/raw/on/on-20F-FY2021.htm | accession 0001858985-22-000006 |
| R16 | on-20F-FY2022 | On Holding AG Form 20-F, FY2022 (filed 2023-03-21) | https://www.sec.gov/Archives/edgar/data/1858985/000185898523000011/onholdingag-20221231.htm | HTML (iXBRL) | 4.4 MB | data/raw/on/on-20F-FY2022.htm | accession 0001858985-23-000011 |
| R17 | on-20F-FY2023 | On Holding AG Form 20-F, FY2023 (filed 2024-03-12) | https://www.sec.gov/Archives/edgar/data/1858985/000185898524000012/onholdingag-20231231.htm | HTML (iXBRL) | 4.2 MB | data/raw/on/on-20F-FY2023.htm | accession 0001858985-24-000012 |
| R18 | on-20F-FY2024 | On Holding AG Form 20-F, FY2024 (filed 2025-03-04) | https://www.sec.gov/Archives/edgar/data/1858985/000185898525000003/onholdingag-20241231.htm | HTML (iXBRL) | 4.0 MB | data/raw/on/on-20F-FY2024.htm | Accession 0001858985-25-000003. Exhibit 97.1 (clawback policy) is in the same filing. |
| R19 | on-20F-FY2025 | On Holding AG Form 20-F, FY2025 (filed 2026-03-03) | https://www.sec.gov/Archives/edgar/data/1858985/000185898526000008/onholdingag-20251231.htm | HTML (iXBRL) | 4.1 MB | data/raw/on/on-20F-FY2025.htm | accession 0001858985-26-000008 |
| R20 | on-AR-FY2021 | On Annual Report 2021 (IR-site PDF) | https://investors.on-running.com/files/doc_financials/2021/ar/On-Annual-Report_2021_vF.pdf | PDF | 48.1 MB | data/raw/on/on-AR-FY2021.pdf | A separate PDF. The FY2025 version bundles the 20-F, the IFRS consolidated FS and Swiss statutory parent FS; FY2021–24 are assumed to follow the same pattern (check on download). Proposed as the **reading copy** because it has printed page numbers. See open question 1. |
| R21 | on-AR-FY2022 | On Annual Report 2022 (IR-site PDF) | https://investors.on-running.com/files/doc_financials/2022/ar/2022-Annual-Report.pdf | PDF | 7.5 MB | data/raw/on/on-AR-FY2022.pdf | as R20 |
| R22 | on-AR-FY2023 | On Annual Report 2023 (IR-site PDF) | https://investors.on-running.com/files/doc_financials/2023/ar/Annual-Report_FY2023.pdf | PDF | 15.6 MB | data/raw/on/on-AR-FY2023.pdf | as R20 |
| R23 | on-AR-FY2024 | On Annual Report FY2024 (Ex-99.3, website version) | https://investors.on-running.com/files/doc_financials/2024/ar/Ex-99-3_Annual-Report_FY2024-Website.pdf | PDF | 11.8 MB | data/raw/on/on-AR-FY2024.pdf | Also filed as Ex-99.3 to the FY results 6-K |
| R24 | on-AR-FY2025 | On Annual Report FY2025 (Ex-99.3) | https://investors.on-running.com/files/doc_financials/2025/ar/Ex-99-3_Annual-Report_FY2025-1.pdf | PDF | 19.9 MB | data/raw/on/on-AR-FY2025.pdf | Also filed on EDGAR as Ex-99.3 to 6-K 0001858985-26-000010 |
| R25 | on-H1-2026 | On 6-K (filed 2026-08-11), Ex-99.1: Unaudited Interim Condensed Consolidated FS, six months to 30 Jun 2026 | https://www.sec.gov/Archives/edgar/data/1858985/000185898526000018/onholdingag-20260630_d2.htm | HTML (iXBRL) | 1.2 MB | data/raw/on/on-H1-2026.htm | Accession 0001858985-26-000018. Verified that the document opens with the interim income statement. |
| R26 | on-Q3-2026 | On 6-K (filed 2026-11-10), Ex-99.1: Press release, Q3 and 9M to 30 Sep 2026 | https://www.sec.gov/Archives/edgar/data/1858985/000185898526000025/a26q3-ex991xpressrelease.htm | HTML | 0.4 MB | data/raw/on/on-Q3-2026.htm | Accession 0001858985-26-000025. This 6-K has **no** full interim FS exhibit, only 99.1 (release) and 99.2 (MD&A). Condensed statements are in the release. |

## Recommended extras (approve separately if wanted)

| # | proposed id | title | official URL | type | approx size | proposed local_path | why |
|---|---|---|---|---|---|---|---|
| X1 | adidas-IR-H1-2026-APM | adidas Alternative Performance Measures Q2 2026 | https://res.cloudinary.com/confirmed-web/image/upload/v1785388904/adidas-group/investors/financial-publications/2026/Q2/EN/Alternative_Performance_Measures_EN_q2_2026_sri21u.pdf | PDF | not checked | data/raw/adidas/adidas-IR-H1-2026-APM.pdf | non-IFRS reconciliation (item 16) |
| X2 | adidas-IR-Q3-2026-SUPP | adidas Financial Supplement Q3 2026 | https://res.cloudinary.com/confirmed-web/image/upload/v1793255013/adidas-group/investors/financial-publications/2026/Q3/EN/Financial_supplement_EN_q3_2026_ztlnti.pdf | PDF | not checked | data/raw/adidas/adidas-IR-Q3-2026-SUPP.pdf | Q3 segment and quarterly detail beyond the release |
| X3 | adidas-IR-Q3-2026-APM | adidas Alternative Performance Measures Q3 2026 | https://res.cloudinary.com/confirmed-web/image/upload/v1793255142/adidas-group/investors/financial-publications/2026/Q3/EN/Alternative_Performance_Measures_EN_q3_2026_cx81rb.pdf | PDF | 0.04 MB | data/raw/adidas/adidas-IR-Q3-2026-APM.pdf | non-IFRS reconciliation |
| X4 | on-IR-H1-2026-MDA | On 6-K Ex-99.2: MD&A, Q2 2026 | https://www.sec.gov/Archives/edgar/data/1858985/000185898526000018/a26q2-exhibit992xmda.htm | HTML | 0.6 MB | data/raw/on/on-IR-H1-2026-MDA.htm | KPIs, channel mix, non-IFRS reconciliation |
| X5 | on-IR-H1-2026-PR | On 6-K Ex-99.3: Press release, 11 Aug 2026 | https://www.sec.gov/Archives/edgar/data/1858985/000185898526000018/a26q2-ex993xpressrelease.htm | HTML | 0.4 MB | data/raw/on/on-IR-H1-2026-PR.htm | guidance, adjusted EBITDA |
| X6 | on-IR-Q3-2026-MDA | On 6-K Ex-99.2: MD&A, Q3 2026 | https://www.sec.gov/Archives/edgar/data/1858985/000185898526000025/a26q3-exhibit992xmda.htm | HTML | 0.9 MB | data/raw/on/on-IR-Q3-2026-MDA.htm | Q3 detail. The Q3 2026 tariff-refund one-off is reported in the press (to verify from primary). |
| X7 | on-IR-FY2025-COMP | On 6-K Ex-99.2: Compensation Report FY2025 | https://www.sec.gov/Archives/edgar/data/1858985/000185898526000010/ex992_compensationreport.htm | HTML | 0.09 MB | data/raw/on/on-IR-FY2025-COMP.htm | SBC and key management pay (items 11, 14) |
| X8 | on-20F-FY2025-EX21 | On 20-F FY2025 Ex-2.1: Description of securities | https://www.sec.gov/Archives/edgar/data/1858985/000185898526000008/exhibit21_descriptionofsec.htm | HTML | 0.2 MB | data/raw/on/on-20F-FY2025-EX21.htm | Class A/B share rights (item 15) |

## NOT FOUND

- None. Every required document (R1–R26) was located at an official source.
- The task card's own count (10 ARs + 5 20-Fs + 6 interims = 21) leaves out the 5 separate On annual-report PDFs (R20–R24), which are included above.

## Notes for the downloader (after approval)

- **EDGAR:** send a descriptive User-Agent and stay at or below 10 requests per second (SEC fair-access policy).
- **On IR PDFs:** follow the 302 redirect (`curl -L`).
- After each download, compute sha256 and register the file in `data/SOURCES.md`. Never modify raw files.
