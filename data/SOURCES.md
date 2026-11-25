# Source register

Every document an agent relies on gets one row here. `data/facts.csv` → `source_id` must match an `id` in this table.

`id` format: `<company>-<type>-<period>`. Examples: `adidas-AR-FY2024`, `on-20F-FY2023`, `puma-Q3-2026`.

The `type` part of the id is one of:
- `AR` = annual report
- `20F` = Form 20-F
- `IR` = investor relations release or presentation
- `CALL` = earnings call transcript
- `BRK` = broker or analyst source
- `WEB` = other web page
- `MKT` = market data

For downloaded files, compute `sha256` with `sha256sum`.

| id | company | title | type | period | url | local_path | sha256 | retrieved |
|---|---|---|---|---|---|---|---|---|
| adidas-AR-FY2021 | adidas | adidas Annual Report 2021 (EN) | AR | FY2021 | https://res.cloudinary.com/confirmed-web/raw/upload/v1706005125/adidas-group/investors/financial-publications/2021/ar21_en_gfzgnv.pdf | data/raw/adidas/adidas-AR-FY2021.pdf | f314dd9b788d4b33c84a98682ef186ba2aec47f0251715bc355f12fe880bbdf2 | 2026-11-25 |
| adidas-AR-FY2022 | adidas | adidas Annual Report 2022 (EN) | AR | FY2022 | https://res.cloudinary.com/confirmed-web/raw/upload/v1712819567/adidas-group/investors/financial-publications/2022/annual_report_2022_en_secured_o5hwex.pdf | data/raw/adidas/adidas-AR-FY2022.pdf | ab7baf37599c99ac463a2ee57c4e191b41677e170054ca2129b9903f69081431 | 2026-11-25 |
| adidas-AR-FY2023 | adidas | adidas Annual Report 2023 (EN) | AR | FY2023 | https://res.cloudinary.com/confirmed-web/image/upload/v1714487129/adidas-group/investors/financial-publications/2023/2023_annual_report_adidas_EN_final_cctsob.pdf | data/raw/adidas/adidas-AR-FY2023.pdf | 9ce6c518333b01de24c727cb638e5b5a927842676a5affc8d5c9e5583059af36 | 2026-11-25 |
| adidas-AR-FY2024 | adidas | adidas Annual Report 2024 (EN) | AR | FY2024 | https://res.cloudinary.com/confirmed-web/image/upload/v1742283416/adidas-group/investors/financial-publications/2024/Q4/adidas_annual_report_2024_EN_Final_secured_c8nukv.pdf | data/raw/adidas/adidas-AR-FY2024.pdf | 4421845e7bd4a0a62794cb1f6912d9ee91a9ea6c105ae50d0e3d9fedfba452f8 | 2026-11-25 |
| adidas-AR-FY2025 | adidas | adidas Annual Report 2025 (EN) | AR | FY2025 | https://res.cloudinary.com/confirmed-web/image/upload/v1790580010/adidas-group/investors/financial-publications/2025/FY/2025_annual_report_adidas_EN_kpmxtm.pdf | data/raw/adidas/adidas-AR-FY2025.pdf | 084a0d2adb6100f095b5c02978ca4d0febe0cdf196d65173d89efd7876626379 | 2026-11-25 |
| adidas-H1-2026 | adidas | adidas Half-Year Report 2026 (EN) | IR | H1-2026 | https://res.cloudinary.com/confirmed-web/image/upload/v1785388904/adidas-group/investors/financial-publications/2026/Q2/EN/H1_Report_2026_en_emhpcd.pdf | data/raw/adidas/adidas-H1-2026.pdf | 4484e547163d5599c2e611f1ed8eafec8d84a58060100d8d18bb3bf2494e496e | 2026-11-25 |
| adidas-Q3-2026 | adidas | adidas AG Q3 2026 Results (EN) | IR | Q3-2026 | https://res.cloudinary.com/confirmed-web/image/upload/v1793254983/adidas-group/investors/financial-publications/2026/Q3/EN/adidas_AG_Q3_2026_Results_EN_Final_g9q4fz.pdf | data/raw/adidas/adidas-Q3-2026.pdf | 0d802908edc10d0b8fd737250bc75a4ed478997029d282022168f00c4d2f50dd | 2026-11-25 |
| puma-AR-FY2021 | puma | PUMA Annual Report 2021 | AR | FY2021 | https://about.puma.com/sites/default/files/financial-report/2021/puma-annual-report-2021.pdf | data/raw/puma/puma-AR-FY2021.pdf | 9e4cc4dbd36b6fa7518660df1faf8dfc091ef55ccb5927d145b9557a8421e338 | 2026-11-25 |
| puma-AR-FY2022 | puma | PUMA Annual Report 2022 | AR | FY2022 | https://about.puma.com/sites/default/files/financial-report/2022/puma-annual-report-2022-1.pdf | data/raw/puma/puma-AR-FY2022.pdf | c2709cc92f54400c0f0a8ccdb26edc503b372ec9d91c8997387286214af38835 | 2026-11-25 |
| puma-AR-FY2023 | puma | PUMA Annual Report 2023 | AR | FY2023 | https://about.puma.com/sites/default/files/financial-report/2023/puma-annual-report-2023.pdf | data/raw/puma/puma-AR-FY2023.pdf | dbd886001d6618faad3295243505c708ac208c240d9fdb7e277f39fc015d6b3a | 2026-11-25 |
| puma-AR-FY2024 | puma | PUMA Annual Report 2024 (EN) | AR | FY2024 | https://about.puma.com/sites/default/files/financial-report/2024/puma-annual-report-2024-en-final_0.pdf | data/raw/puma/puma-AR-FY2024.pdf | 17138f1d8e4cdb0051b04a61026b294422dee2582020025f59b77104dec56756 | 2026-11-25 |
| puma-AR-FY2025 | puma | PUMA Annual Report 2025 (EN) | AR | FY2025 | https://about.puma.com/sites/default/files/financial-report/2025/puma-annual-report-2025-en_1.pdf | data/raw/puma/puma-AR-FY2025.pdf | d376e7dc2454df73f0750285e2cba255dc9ad05d61faa1aa5d508eb16991e13e | 2026-11-25 |
| puma-H1-2026 | puma | PUMA Half-Year Financial Report 2026 | IR | H1-2026 | https://about.puma.com/sites/default/files/financial-report/2026/2026-half-year-financial-report-final_0.pdf | data/raw/puma/puma-H1-2026.pdf | 6330dc65f27fa3b86bf387cc2cb95d5e5655fa2db48fda3f9b9930c732dc3de3 | 2026-11-25 |
| puma-Q3-2026 | puma | PUMA Q3 2026 results release (EN) | IR | Q3-2026 | https://about.puma.com/sites/default/files/financial-report/2026/puma-q3-2026-release-eng-final.pdf | data/raw/puma/puma-Q3-2026.pdf | 65595e79319f5243f2b576b0fafb90ecc49e6ffdd092fb73a1259515387561de | 2026-11-25 |
| on-20F-FY2021 | on | On Holding AG Form 20-F, FY ended 31 Dec 2021 (filed 2022-03-18) | 20F | FY2021 | https://www.sec.gov/Archives/edgar/data/1858985/000185898522000006/onholdingag-20211231.htm | data/raw/on/on-20F-FY2021.htm | 373224a60925b195aa1b249daa38918e3fc1dc2e1889ff58da334db162fe65a2 | 2026-11-25 |
| on-20F-FY2022 | on | On Holding AG Form 20-F, FY2022 (filed 2023-03-21) | 20F | FY2022 | https://www.sec.gov/Archives/edgar/data/1858985/000185898523000011/onholdingag-20221231.htm | data/raw/on/on-20F-FY2022.htm | 6a8a30d302492f437bbe981731ec0181f143b0cef755a2a4250b0f402f982d29 | 2026-11-25 |
| on-20F-FY2023 | on | On Holding AG Form 20-F, FY2023 (filed 2024-03-12) | 20F | FY2023 | https://www.sec.gov/Archives/edgar/data/1858985/000185898524000012/onholdingag-20231231.htm | data/raw/on/on-20F-FY2023.htm | 8b6ae976659da79e76e8bad945fed2265825f286fbda4f16d459ed58f79356ae | 2026-11-25 |
| on-20F-FY2024 | on | On Holding AG Form 20-F, FY2024 (filed 2025-03-04) | 20F | FY2024 | https://www.sec.gov/Archives/edgar/data/1858985/000185898525000003/onholdingag-20241231.htm | data/raw/on/on-20F-FY2024.htm | 3b3852355d3b2efe7d90c3aca56b2a3051e8ef932457bb9b3c1dd90338bab356 | 2026-11-25 |
| on-20F-FY2025 | on | On Holding AG Form 20-F, FY2025 (filed 2026-03-03) | 20F | FY2025 | https://www.sec.gov/Archives/edgar/data/1858985/000185898526000008/onholdingag-20251231.htm | data/raw/on/on-20F-FY2025.htm | 93a2d67180193079d87064fd668d8714f0876cd3d648f36e0f49ad206b18b841 | 2026-11-25 |
| on-AR-FY2021 | on | On Annual Report 2021 (IR-site PDF) | AR | FY2021 | https://investors.on-running.com/files/doc_financials/2021/ar/On-Annual-Report_2021_vF.pdf | data/raw/on/on-AR-FY2021.pdf | 8f63b11dd1b1db7824675db9173673624c0f011db11325e5f4ea72ae95c9e059 | 2026-11-25 |
| on-AR-FY2022 | on | On Annual Report 2022 (IR-site PDF) | AR | FY2022 | https://investors.on-running.com/files/doc_financials/2022/ar/2022-Annual-Report.pdf | data/raw/on/on-AR-FY2022.pdf | bb53b6d2f4e61266527b8830fc4cfb320d48fbb8c433dc65bc06032aeecc9249 | 2026-11-25 |
| on-AR-FY2023 | on | On Annual Report 2023 (IR-site PDF) | AR | FY2023 | https://investors.on-running.com/files/doc_financials/2023/ar/Annual-Report_FY2023.pdf | data/raw/on/on-AR-FY2023.pdf | 3819fd48c7e8f3ad39e3a64abd022af76e2085f06edabf97e13b914d92c5ee36 | 2026-11-25 |
| on-AR-FY2024 | on | On Annual Report FY2024 (Ex-99.3, website version) | AR | FY2024 | https://investors.on-running.com/files/doc_financials/2024/ar/Ex-99-3_Annual-Report_FY2024-Website.pdf | data/raw/on/on-AR-FY2024.pdf | 27bd8c75ac262988bc0e848d10798dc2899f7b89d3217b1373cbe25cf5bab9a9 | 2026-11-25 |
| on-AR-FY2025 | on | On Annual Report FY2025 (Ex-99.3) | AR | FY2025 | https://investors.on-running.com/files/doc_financials/2025/ar/Ex-99-3_Annual-Report_FY2025-1.pdf | data/raw/on/on-AR-FY2025.pdf | f7c95b30e347ce780b7a1d428ece80a24b7e07d22f3bc21c681aa47ba0cf7a20 | 2026-11-25 |
| on-H1-2026 | on | On 6-K (filed 2026-08-11), Ex-99.1: Unaudited Interim Condensed Consolidated FS, six months to 30 Jun 2026 | IR | H1-2026 | https://www.sec.gov/Archives/edgar/data/1858985/000185898526000018/onholdingag-20260630_d2.htm | data/raw/on/on-H1-2026.htm | bbaf2a03ba3fb4d34b0223769a451123a1bfa5c08ee7dc9661b75d76d9d0c723 | 2026-11-25 |
| on-Q3-2026 | on | On 6-K (filed 2026-11-10), Ex-99.1: Press release, Q3 and 9M to 30 Sep 2026 | IR | Q3-2026 | https://www.sec.gov/Archives/edgar/data/1858985/000185898526000025/a26q3-ex991xpressrelease.htm | data/raw/on/on-Q3-2026.htm | 51b55b8d516d94dadccc8d4203409a34e99e3e1e7ff418263dfec24d287ad1f9 | 2026-11-25 |
| on-IR-H1-2026-MDA | on | On 6-K (filed 2026-08-11), Ex-99.2: MD&A Q2/H1 2026 (extra X4) | IR | H1-2026 | https://www.sec.gov/Archives/edgar/data/1858985/000185898526000018/a26q2-exhibit992xmda.htm | data/raw/on/on-IR-H1-2026-MDA.htm | a6afcac8193b3c89c68b6a35491cc17b733da85f786b83a688866c15794b7eb3 | 2026-11-25 |
| on-IR-Q3-2026-MDA | on | On 6-K (filed 2026-11-10), Ex-99.2: MD&A Q3/9M 2026 (extra X6) | IR | Q3-2026 | https://www.sec.gov/Archives/edgar/data/1858985/000185898526000025/a26q3-exhibit992xmda.htm | data/raw/on/on-IR-Q3-2026-MDA.htm | d28b3b22674975753428197a45cb1e18bd67f0e9b635d2f8166430a88d4c306a | 2026-11-25 |
