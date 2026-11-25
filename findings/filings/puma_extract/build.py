"""Build findings/filings/facts_puma.csv from PUMA PDFs. Values are pulled from the PDF text
(table grabs) or typed and verified to appear on the cited page."""
import csv, sys, re
sys.path.insert(0, sys.argv[1])
from lib import grab, verify
import stmts

SRC = {y: f"puma-AR-FY{y}" for y in range(2021, 2026)}
SRC.update(H1="puma-H1-2026", Q3="puma-Q3-2026")
rows, reported = [], {}

def page(src, pg):
    return f"{pg-1}/pdf{pg}" if src == "puma-H1-2026" else str(pg)

def unitcur(metric, unit=None, cur=None):
    if unit: return unit, cur or "EUR"
    if metric.startswith("eps") or metric == "dps": return "units", "EUR"
    if metric.startswith("shares_"): return "m", "n/a"
    return "m", "EUR"

def add(fy, per, st, metric, val, src, pg, basis="reported", note="", unit=None, cur=None):
    u, c = unitcur(metric, unit, cur)
    v = val if isinstance(val, str) else str(val)
    rows.append(dict(company="puma", fiscal_year=fy, period=per, statement=st, metric=metric, value=v,
                     unit=u, currency=c, basis=basis, source_id=src, page=page(src, pg),
                     extracted_by="filings-analyst", note=note))
    if basis == "reported":
        reported[(fy, per, metric)] = float(v)

# ---------- A. primary statements (all five ARs) ----------
RESTATE_NOTE = {
 ("puma-AR-FY2022", "other_noncurrent_financial_assets"): "FY2021 face shows 64.4 but FY2021 note 12 (p258) and the non-current subtotal 2,238.4 imply 64.6; corrected in FY2022 AR",
 ("puma-AR-FY2022", "shares_outstanding_diluted"): "weighted avg diluted shares 149.59 -> 149.60 (recalculation/rounding in FY2022 AR)",
 ("puma-AR-FY2023", "noncurrent_borrowings"): "re-presentation: non-current borrowings shown as separate BS line from FY2023, previously inside other non-current financial liabilities (FY2023 AR p276 fn1)",
 ("puma-AR-FY2023", "other_noncurrent_financial_liabilities"): "re-presentation: non-current borrowings (251.5) carved out into separate line (FY2023 AR p276 fn1)",
}
DISC = "re-presented: PUMA United (51% partnership, socks/underwear US/Canada) sold 31-Oct-2025 and shown as discontinued operation; prior-year IS adjusted (FY2025 AR p241, p321)"
ST = {"OCI": "IS"}
pending = []
for src, (fy, pages) in stmts.PAGES.items():
    for pg, stmt in pages.items():
        parsed, _ = stmts.parse(src, pg, stmt)
        for metric, cur, prev, _l in parsed:
            st = ST.get(stmt, stmt)
            note = "OCI statement" if stmt == "OCI" else ""
            if metric == "impairment_losses_receivables": note = "'thereof' line within other operating income/expenses"
            add(fy, "FY", st, metric, cur.replace(",", ""), src, pg, note=note)
            if fy > 2021:
                pending.append((fy - 1, st, metric, prev.replace(",", ""), src, pg, stmt))
for fy, st, metric, val, src, pg, stmt in pending:
    old = reported.get((fy, "FY", metric))
    if old is not None and abs(old - float(val)) < 1e-9:
        continue
    if old is None and float(val) == 0.0:
        continue  # line newly shown with zero prior value
    note = RESTATE_NOTE.get((src, metric), DISC if src == "puma-AR-FY2025" else "prior-year figure as shown in later AR")
    add(fy, "FY", st, metric, val, src, pg, basis="restated", note=note)

# ---------- B. notes, segments, KPIs (ARs) ----------
def T(fy, st, metric, y, pg, label, col, nth=0, basis="reported", note="", german=False, **kw):
    src = SRC[y]
    add(fy, "FY", st, metric, grab(src, pg, label, col, nth, german), src, pg, basis, note, **kw)

def V(fy, st, metric, y, pg, val, basis="reported", note="", per="FY", **kw):
    src = SRC[y]
    verify(src, pg, val)
    add(fy, per, st, metric, val, src, pg, basis, note, **kw)

def pair(fy, st, metric, y, pg, label, ccur, cprev, nth=0, note="", note_prev="", **kw):
    """current-year reported + prior-year restated if it differs from what was reported."""
    T(fy, st, metric, y, pg, label, ccur, nth, note=note, **kw)
    src = SRC[y]
    pv = grab(src, pg, label, cprev, nth)
    old = reported.get((fy - 1, "FY", metric))
    if old is None or abs(old - float(pv)) > 1e-9:
        if old is None and fy - 1 < 2021: return
        add(fy - 1, "FY", st, metric, pv, src, pg, "restated", note_prev or "prior-year figure as shown in later AR", **kw)

PCT = dict(unit="%", cur="n/a")
CNT = dict(unit="units", cur="n/a")

# channel + product sales (note 19) and product gross margin (segment note)
CH = {2021: (279, r"Retail(?= \d)"), 2022: (329, r"Direct-to-consumer"), 2023: (351, r"Direct-to-consumer"),
      2024: (302, r"Direct-to-consumer"), 2025: (314, r"Direct-to-consumer")}
GM = {2021: 288, 2022: 337, 2023: 359, 2024: 310, 2025: 325}
for y in range(2021, 2026):
    pg, dtc = CH[y]
    np_ = DISC if y == 2025 else ""
    pair(y, "SEG", "sales_wholesale", y, pg, r"Wholesale", -2, -1, note_prev=np_)
    pair(y, "SEG", "sales_dtc", y, pg, dtc, -2, -1, note_prev=np_,
         note="DTC = own retail + e-commerce; labelled 'Retail' in FY2021 AR" if y == 2021 else "")
    for prod in ("Footwear", "Apparel", "Accessories"):
        pair(y, "SEG", f"sales_{prod.lower()}", y, pg, prod, -2, -1, note_prev=np_)
        pair(y, "SEG", f"gross_margin_{prod.lower()}", y, GM[y], prod, -2, -1, note_prev=np_, **PCT)
    pair(y, "SEG", "gross_margin", y, GM[y], r"Total(?= [\d-])", -2, -1, note_prev=np_, **PCT)

# segments
OLD = [("europe", r"Europe"), ("eemea", r"EEMEA"), ("north_america", r"North America"),
       ("latin_america", r"Latin America"), ("greater_china", r"Greater China(?= \d)"),
       ("stichd", r"stichd"), ("total", r"Total business segments")]
APAC = {2021: r"\(without Greater China\)", 2022: r"\(excluding Greater China\)",
        2023: r"Greater China\)", 2024: r"China\)\*"}
SEGP = {2021: 287, 2022: 336, 2023: 358, 2024: 309}
REC = {2021: 289, 2022: 338, 2023: 360, 2024: 311}
SEGNOTE = {2024: "FY2024 AR restated 2023: Oceania moved from Asia/Pacific to EEMEA (FY2024 AR p309 fn)"}
for y in range(2021, 2025):
    for name, lab in OLD + [("apac_ex_gc", APAC[y])]:
        pair(y, "SEG", f"seg_sales_{name}", y, SEGP[y], lab, -6, -5, note_prev=SEGNOTE.get(y, ""))
        pair(y, "SEG", f"seg_ebit_{name}", y, SEGP[y], lab, -4, -3, note_prev=SEGNOTE.get(y, ""))
    n = 0
    if y >= 2023:  # sales reconciliation present
        pair(y, "SEG", "seg_sales_central", y, REC[y], r"Central areas", -2, -1, 0)
        n = 1
    pair(y, "SEG", "seg_ebit_central_areas", y, REC[y], r"Central areas", -2, -1, n)
    pair(y, "SEG", "seg_ebit_central_marketing", y, REC[y], r"Central expenses marketing", -2, -1)
# FY2025 new structure
N25 = "new FY2025 segment structure (Eastern Europe -> Europe; Oceania+SE Asia -> Rest of APAC; MEA&I split out; PUMA United removed from North America); segment profit = adjusted EBIT (FY2025 AR p322-324)"
NEW = [("europe", r"Europe"), ("mea_i", r"MEA&I"), ("north_america", r"North America"),
       ("latin_america", r"Latin America"), ("greater_china", r"Greater China"),
       ("rest_apac", r"Rest of Asia-Pacific"), ("stichd", r"stichd"), ("total", r"Total business segments")]
for name, lab in NEW:
    pair(2025, "SEG", f"seg_sales_{name}", 2025, 324, lab, -6, -5, note=N25, note_prev=N25)
    pair(2025, "SEG", f"seg_ebit_{name}", 2025, 324, lab, -2, -1, note=N25, note_prev=N25)
    T(2025, "SEG", f"seg_gross_profit_{name}", 2025, 324, lab, -4, note=N25)
pair(2025, "SEG", "seg_sales_central", 2025, 326, r"Central areas", -4, -3, 0, note_prev=DISC)
pair(2025, "SEG", "seg_ebit_central_areas", 2025, 326, r"Central areas", -2, -1, 1, note_prev=DISC)
pair(2025, "SEG", "seg_ebit_central_marketing", 2025, 326, r"Central expenses marketing", -2, -1)
T(2025, "IS", "adjusted_ebit", 2025, 326, r"Adjusted EBIT(?= -?\d)", -2, basis="non-IFRS", note="EBIT before one-time effects (cost-efficiency programme + goodwill impairment); IFRS EBIT -357.2")
T(2024, "IS", "adjusted_ebit", 2025, 326, r"Adjusted EBIT(?= -?\d)", -1, basis="non-IFRS", note="no one-time effects in 2024; equals continuing-ops EBIT 548.7 (restated)")
T(2025, "IS", "one_time_effects", 2025, 326, r"One-time effects", -2, note="cost-efficiency programme 150.2 (personnel 101.6) + goodwill impairment 41.4 (AR p40)")
V(2025, "NOTE", "one_time_effects_personnel", 2025, 40, "101.6")
V(2025, "NOTE", "one_time_effects_efficiency_programme", 2025, 40, "150.2")

# non-IFRS KPIs
for y, pg, v in [(2021, 173, "862.8"), (2022, 205, "999.3"), (2023, 236, "967.1"), (2024, 37, "970.7"), (2025, 40, "116.0")]:
    V(y, "KPI", "ebitda", y, pg, v, basis="non-IFRS", note="PUMA definition: EBIT + D&A incl. impairment/reversals; pair with IFRS EBIT")
V(2024, "KPI", "ebitda_restated_continuing", 2025, 40, "897.3", basis="non-IFRS", note="2024 EBITDA excl. PUMA United (discontinued) as shown in FY2025 AR")
for y, v in [(2021, "727.9"), (2022, "1086.8"), (2023, "1177.3"), (2024, "1278.2"), (2025, "1536.6")]:
    V(y, "KPI", "working_capital", 2025, 359, v, basis="non-IFRS", note="multi-year table (German number format); PUMA def: current assets less current liabilities excl. cash, derivatives, borrowings, leases")
for y, v in [(2021, "276.2"), (2022, "177.5"), (2023, "369.0"), (2024, "464.3"), (2025, "-530.3")]:
    V(y, "KPI", "free_cash_flow", 2025, 359, v, basis="non-IFRS", note="FCF before acquisitions = CFO + CFI excl. acquisitions; 2024-25 include PUMA United cash flows")
for y, pg, v in [(2021, 165, "31.7"), (2022, 214, "18.9"), (2023, 231, "6.6"), (2024, 5, "4.4"), (2025, 31, "-8.1")]:
    V(y, "KPI", "sales_growth_currency_adjusted", y, pg, v, basis="non-IFRS", note="pair with reported EUR growth", **PCT)
for y, v in [(2021, "31.9"), (2022, "28.4"), (2023, "25.1"), (2024, "20.3"), (2025, "-12.3")]:
    V(y, "KPI", "roce_company_def", 2025, 359, v, basis="non-IFRS", note="company-defined ROCE, multi-year table", **PCT)

# employees, dividends, shares
EMP = {2021: 281, 2022: 331, 2023: 353, 2024: 304, 2025: 316}
for y, pg in EMP.items():
    T(y, "KPI", "employees_avg", y, pg, r"Total annual average", -2, **CNT)
for y, pg, v in [(2021, 281, "16125"), (2022, 331, "18071"), (2023, 353, "18681"), (2024, 304, "19599"), (2025, 316, "18488")]:
    V(y, "KPI", "employees_yearend", y, pg, v, note="headcount at 31 Dec", **CNT)
for y, pg in [(2021, 274), (2022, 323), (2023, 345), (2024, 295), (2025, 306)]:
    T(y, "NOTE", "dps", y, pg, r"Dividend per share", -2, note="dividend per share for the financial year (paid following year)")
for y, pg in [(2021, 274), (2022, 323), (2023, 345), (2024, 295)]:
    T(y, "NOTE", "dividend_total_proposed", y, pg, r"Total dividend", -2)
V(2024, "NOTE", "dividend_total_proposed", 2025, 306, "89.8", basis="restated", note="adjusted to AGM outcome (shares outstanding at payment); paid 2025")
V(2025, "NOTE", "dividend_total_proposed", 2025, 306, "0.0", note="no dividend for FY2025 (net loss)")
for y, pg, v in [(2022, 321, "149758644"), (2023, 343, "149844544"), (2024, 292, "148824413"), (2025, 303, "147208905")]:
    V(y, "NOTE", "shares_outstanding_yearend", y, pg, v, unit="units", cur="n/a")
V(2021, "NOTE", "shares_outstanding_yearend", 2022, 321, "149605600", unit="units", cur="n/a", note="from FY2022 AR prior-year column; FY2021 AR key figures show 149.61m (p318)")
for y, pg, v in [(2021, 273, "1219040"), (2022, 322, "1065996"), (2023, 344, "980096"), (2024, 293, "873783"), (2025, 305, "799021")]:
    V(y, "NOTE", "treasury_shares_held", y, pg, v, unit="units", cur="n/a")
V(2025, "NOTE", "subscribed_shares", 2025, 303, "148007926", unit="units", cur="n/a", note="capital reduced by 1,690,270 cancelled shares in 2025")
V(2025, "NOTE", "buyback_shares", 2025, 305, "1687753", unit="units", cur="n/a", note="EUR 50.0m at avg EUR 29.63; programme completed 31-Mar-2025")
V(2024, "NOTE", "buyback_shares", 2025, 303, "1128961", unit="units", cur="n/a", note="first tranche of EUR 100m programme started Mar-2024")

# leases
for y, pg, v in [(2021, 253, "1023.4"), (2022, 340, "1230.4"), (2023, 311, "1232.4"), (2024, 258, "1230.6"), (2025, 266, "1228.9")]:
    V(y, "NOTE", "lease_liabilities", y, pg, v, note="current + non-current lease liabilities")
for y, pg, v, n in [(2021, 254, "197.3", "AR labels bucket '1 to 2 years' but buckets sum to total, so it is the first bucket"),
                    (2022, 291, "234.0", "AR labels bucket 'up to 2 years'; FY2023 AR shows 234.0 as 'due within one year'"),
                    (2023, 311, "255.8", ""), (2024, 258, "265.0", ""), (2025, 268, "265.0", "")]:
    V(y, "NOTE", "lease_payments_undiscounted_lt1y", y, pg, v, note=n)
for y, pg in [(2021, 254), (2022, 291), (2023, 311), (2024, 258), (2025, 268)]:
    T(y, "NOTE", "lease_payments_undiscounted_total", y, pg, r"Total \(undiscounted\)", -2)
for y, pg, v in [(2021, 282, "31.5"), (2022, 332, "38.6"), (2023, 354, "46.8"), (2024, 305, "51.1"), (2025, 317, "55.7")]:
    V(y, "NOTE", "lease_interest_expense", y, pg, v)
for y, pg, v in [(2021, 253, "192.4"), (2022, 290, "228.7"), (2023, 310, "254.8"), (2024, 257, "273.6"), (2025, 267, "303.4")]:
    V(y, "NOTE", "lease_cash_outflow_total", y, pg, v, note="principal + interest")
for y, pg, v in [(2021, 253, "18.5"), (2022, 356, "25.4"), (2023, 375, "5.7"), (2024, 257, "7.3"), (2025, 267, "19.6")]:
    V(y, "NOTE", "rou_impairment_retail", y, pg, v, note="RoU impairment for own retail stores" + ("; incl. Russia stores (auditor KAM)" if y == 2022 else ""))
V(2025, "NOTE", "rou_impairment_cgu_canada", 2025, 267, "11.5")
for y, pg, v in [(2021, 252, "382.9"), (2022, 356, "430.9"), (2023, 375, "464.2"), (2024, 328, "528.9"), (2025, 266, "478.3")]:
    V(y, "NOTE", "rou_assets_retail_stores", y, pg, v)

# inventories / receivables / returns
for y, pg, v in [(2021, 247, "169.3"), (2022, 284, "217.0"), (2023, 302, "157.1"), (2024, 249, "111.4"), (2025, 259, "205.9")]:
    V(y, "NOTE", "inventory_writedown_allowance", y, pg, v, note="NRV value adjustments on inventories (stock at year end)")
for y, pg, v in [(2021, 247, "58.1"), (2022, 284, "67.5"), (2023, 302, "64.3"), (2024, 249, "67.2"), (2025, 259, "71.3")]:
    V(y, "NOTE", "inventory_allowance_share_through_cogs", y, pg, v, note="share of value adjustments recognised in cost of sales", **PCT)
INV = {2021: 247, 2022: 284, 2023: 302, 2024: 249, 2025: 259}
for y, pg in INV.items():
    T(y, "NOTE", "inventory_return_assets", y, pg, r"Inventory adjustments related to returns", -2, note="right-of-return asset in inventories")
    T(y, "NOTE", "inventory_goods_in_transit", y, pg, r"Goods in transit", -2)
REC5 = {2021: 248, 2022: 285, 2023: 303, 2024: 250, 2025: 260}
for y, pg in REC5.items():
    T(y, "NOTE", "trade_receivables_gross", y, pg, r"Trade receivables, gross", -2)
    T(y, "NOTE", "receivables_loss_allowance", y, pg, r"(Less provision for risks|Status of provision for risks as of 31 December|Status of provision for risks as of December 31)", -2)
for y, pg, v in [(2021, 248, "38.0"), (2022, 285, "39.7"), (2023, 303, "41.4"), (2024, 250, "62.6"), (2025, 260, "38.6")]:
    V(y, "NOTE", "receivables_overdue_gt180d_gross", y, pg, v)
for y, pg, v in [(2023, 251, "141.7"), (2024, 251, "269.7"), (2025, 261, "59.7")]:
    V(y, "NOTE", "receivables_factored_derecognised", y if y != 2023 else 2024, pg, v,
      note="non-recourse factoring at year end; flatters receivables/CFO" + ("; 2023 figure first disclosed in FY2024 AR" if y == 2023 else ""))
for y, pg, v in [(2021, 259, "351.2"), (2022, 296, "373.9"), (2023, 319, "236.9"), (2024, 266, "213.5"), (2025, 276, "302.1")]:
    V(y, "NOTE", "refund_liabilities", y, pg, v, note="liabilities from refund obligations (customer returns/rebates)")
V(2024, "NOTE", "factoring_interest_expense", 2025, 317, "25.5")
V(2025, "NOTE", "factoring_interest_expense", 2025, 317, "11.5", note="interest for factoring and other matters")

# supplier finance (IAS 7 disclosures from FY2024)
V(2023, "NOTE", "supplier_finance_payables_pvfp", 2024, 267, "362.0")
V(2023, "NOTE", "supplier_finance_payables_other", 2024, 267, "35.0")
V(2024, "NOTE", "supplier_finance_payables_pvfp", 2024, 267, "352.3")
V(2024, "NOTE", "supplier_finance_payables_other", 2024, 267, "42.9")
V(2024, "NOTE", "supplier_finance_paid_by_bank", 2024, 267, "139.1", note="PVFP portion already paid to suppliers by banks (other programmes 17.7)")
V(2025, "NOTE", "supplier_finance_payables_pvfp", 2025, 278, "311.5")
V(2025, "NOTE", "supplier_finance_payables_other", 2025, 278, "30.8")
V(2025, "NOTE", "supplier_finance_paid_by_bank", 2025, 278, "91.2", note="PVFP portion already paid by banks (other programmes 26.5)")

# impairment testing
for y, pg in [(2021, 256), (2022, 293), (2023, 316), (2024, 263), (2025, 273)]:
    T(y, "NOTE", "goodwill", y, pg, r"Total(?= [\d-])", -2)
V(2025, "NOTE", "goodwill_impairment", 2025, 272, "41.4", note="PUMA Japan 32.4 (H1) + Canada 9.0")
for y, pg, v in [(2021, 255, "125.6"), (2022, 292, "133.4"), (2023, 315, "128.7"), (2024, 262, "136.9"), (2025, 272, "121.1")]:
    V(y, "NOTE", "cobra_brand_carrying", y, pg, v)
for y, pg, v in [(2021, 255, "7.4"), (2022, 292, "9.4"), (2023, 315, "10.6"), (2024, 262, "10.0"), (2025, 272, "9.4")]:
    V(y, "NOTE", "cobra_discount_rate", y, pg, v, **PCT)
for y, pg, v in [(2021, 255, "8.0"), (2022, 292, "8.0"), (2023, 315, "6.0"), (2024, 262, "6.0"), (2025, 272, "6.0")]:
    V(y, "NOTE", "cobra_royalty_rate", y, pg, v, **PCT)
V(2023, "NOTE", "cobra_headroom", 2024, 262, "15.4", note="first disclosed in FY2024 AR (prior-year)")
V(2024, "NOTE", "cobra_headroom", 2024, 262, "19.9")
V(2025, "NOTE", "cobra_headroom", 2025, 272, "15.0", note="breakeven royalty 5.4% or -20.8% sales")
for y, pg, v in [(2021, 257, "7.1"), (2022, 294, "9.4"), (2023, 317, "10.2"), (2024, 264, "9.7"), (2025, 274, "8.8")]:
    V(y, "NOTE", "stichd_discount_rate", y, pg, v, note="post-tax discount rate for stichd CGU (goodwill 139.4)", **PCT)
V(2024, "NOTE", "stichd_headroom", 2025, 274, "186.0", note="prior-year figure disclosed in FY2025 AR")
V(2025, "NOTE", "stichd_headroom", 2025, 274, "78.7", note="breakeven WACC ~10.3% or -16.5% EBIT")
for y, pg, v in [(2021, 257, "1.7"), (2022, 294, "2.0"), (2023, 317, "2.0"), (2024, 264, "2.0"), (2025, 274, "2.0")]:
    V(y, "NOTE", "impairment_terminal_growth", y, pg, v, note="standard long-term growth rate in goodwill tests", **PCT)
WACC = {2021: (256, "7.6", "7.3", "7.1"), 2022: (293, "10.4", "9.1", "9.4"), 2023: (316, "11.1", "10.3", "10.2"),
        2024: (263, "10.4", "9.8", "9.7"), 2025: (273, "9.6", "8.9", "8.8")}
for y, (pg, eu, na, st_) in WACC.items():
    V(y, "NOTE", "wacc_post_tax_europe", y, pg, eu, note="company impairment-test WACC (after tax)", **PCT)
    V(y, "NOTE", "wacc_post_tax_north_america", y, pg, na, note="company impairment-test WACC (after tax)", **PCT)
    V(y, "NOTE", "wacc_post_tax_stichd", y, pg, st_, note="company impairment-test WACC (after tax)", **PCT)
V(2025, "NOTE", "japan_recoverable_amount", 2025, 274, "128.6", note="VIU at 9.3% discount, 1.4% growth")

# provisions, contingencies, commitments
PROV = {2021: 271, 2022: 320, 2023: 342, 2024: 291, 2025: 302}
for y, pg in PROV.items():
    T(y, "NOTE", "other_provisions_total", y, pg, r"Total(?= [\d-])", -3)
    T(y, "NOTE", "provisions_legal", y, pg, r"(Legal risks|Litigation risks)", -3)
V(2025, "NOTE", "provisions_termination", 2025, 302, "25.1", note="voluntary severance programme")
add(2021, "FY", "NOTE", "contingent_liabilities_legal", "0", SRC[2021], 291, note="text: 'there were no reportable contingencies'")
for y, pg, v in [(2022, 341, "3.1"), (2023, 363, "0.8"), (2024, 314, "0.3"), (2025, 329, "0.6")]:
    V(y, "NOTE", "contingent_liabilities_legal", y, pg, v, note="plus unquantified tax/customs matters (India; Netherlands from 2024; Ukraine 2025)" if y >= 2023 else "")
COMM = {2021: (291, 0), 2022: (340, 1), 2023: (362, 1), 2024: (314, 0), 2025: (329, 0)}
for y, (pg, nth) in COMM.items():
    T(y, "NOTE", "commitments_promo_licence_total", y, pg, r"Total(?= [\d-])", -2, nth, note="licence, promotional & advertising (sponsorship) commitments, undiscounted, off-balance-sheet")
for y, pg, v in [(2021, 291, "301.3"), (2022, 340, "348.6"), (2023, 362, "402.4"), (2024, 314, "491.6"), (2025, 329, "479.7")]:
    V(y, "NOTE", "commitments_promo_licence_lt1y", y, pg, v)
for y, pg, v in [(2021, 291, "160.8"), (2022, 340, "186.8"), (2023, 362, "246.5"), (2024, 314, "278.8"), (2025, 329, "317.1")]:
    V(y, "NOTE", "commitments_other", y, pg, v, note="mainly service contracts")

# share-based pay, pensions, tax, credit lines, related parties, FX
for y, pg in EMP.items():
    T(y, "NOTE", "share_based_comp_expense", y, pg, r"Expenses from share-based (payments|remuneration)", -2, note="cash-settled plans (MUP/PSP/LTIP) within personnel expense")
for y, pg, v in [(2021, 267, "122.3"), (2022, 316, "104.3"), (2023, 338, "107.3"), (2024, 287, "112.5"), (2025, 298, "113.6")]:
    V(y, "NOTE", "pension_dbo", y, pg, v)
for y, pg, v in [(2021, 267, "90.7"), (2022, 316, "82.4"), (2023, 338, "85.2"), (2024, 287, "85.6"), (2025, 298, "89.2")]:
    V(y, "NOTE", "pension_plan_assets", y, pg, v)
for y, pg, v in [(2021, 270, "1.62"), (2022, 319, "4.35"), (2023, 341, "4.55"), (2024, 290, "4.17"), (2025, 301, "4.29")]:
    V(y, "NOTE", "pension_discount_rate", y, pg, v, **PCT)
for y, pg, v in [(2021, 283, "25.4"), (2022, 333, "23.1"), (2023, 355, "24.6"), (2024, 306, "25.9"), (2025, 318, "-23.1")]:
    V(y, "NOTE", "effective_tax_rate", y, pg, v, **PCT)
V(2024, "NOTE", "effective_tax_rate", 2025, 318, "29.8", basis="restated", note=DISC, **PCT)
V(2025, "NOTE", "dta_writedown", 2025, 318, "216.2", note="deferred tax expense from write-down of DTAs (Germany/other loss entities)")
V(2025, "NOTE", "tax_loss_carryforwards", 2025, 262, "756.4")
V(2024, "NOTE", "tax_loss_carryforwards", 2025, 262, "417.2", note="prior-year figure in FY2025 AR")
V(2025, "NOTE", "tax_losses_unrecognised", 2025, 262, "465.2")
V(2025, "NOTE", "tax_rate_statutory_germany", 2025, 318, "27.22", **PCT)
for y, pg, tot, un in [(2021, 181, "1322.0", "942.0"), (2022, 213, "1271.0", "943.7"), (2023, 244, "1552.8", "986.1"),
                       (2024, 46, "1842.9", "1360.2"), (2025, 53, "2562.8", "1202.2")]:
    V(y, "NOTE", "credit_lines_total", y, pg, tot)
    V(y, "NOTE", "credit_lines_unutilised", y, pg, un)
V(2025, "NOTE", "syndicated_loan_facility", 2025, 276, "1.2", unit="bn", note="syndicated RCF, term to 2029; EUR 650m utilisation increase in 2025")
V(2021, "NOTE", "noncurrent_borrowings", 2021, 291, "311.5", note="shown within other non-current financial liabilities on FY2021 face")
V(2022, "NOTE", "noncurrent_borrowings", 2022, 340, "251.5", note="shown within other non-current financial liabilities on FY2022 face")
for y, pg, v, n in [(2021, 294, "32.5", "Artémis + Kering combined"), (2022, 343, "32.48", "Artémis + Kering combined"),
                    (2023, 365, "29.99", "Artémis + Kering combined at 18-Sep-2023 (Kering 1.47%)"),
                    (2024, 317, "28.7", "Artémis; Kering 0.0%"), (2025, 332, "29.1", "Artémis; stake sold to ANTA Sports (announced 27-Jan-2026)")]:
    V(y, "NOTE", "major_shareholder_stake", y, pg, v, note=n, **PCT)
for y, pg, v in [(2022, 312, "-186.6"), (2023, 330, "-151.3"), (2024, 290, "-286.1"), (2025, 290, "-94.5")]:
    V(y, "NOTE", "fx_sens_usd_equity_eur_plus10", y if y != 2024 else 2025, pg, v, note="equity (CF hedge reserve) effect if EUR +10% vs USD")
V(2021, "NOTE", "fx_sens_usd_equity_eur_plus10", 2022, 312, "-280.9", note="2021 comparative from FY2022 AR")
V(2025, "NOTE", "mgmt_board_comp_ias24_total", 2025, 333, "13.2", note="incl. termination benefits 7.5")
V(2025, "NOTE", "auditor_fees_total", 2025, 315, "2.8", note="KPMG")
V(2025, "NOTE", "hyperinflation_monetary_loss", 2025, 317, "7.8", note="IAS 29 (Argentina)")
V(2025, "NOTE", "disc_ops_external_sales", 2025, 321, "268.3", note="PUMA United to 31-Oct-2025")
V(2024, "NOTE", "disc_ops_external_sales", 2025, 321, "419.2", note="PUMA United (re-presented)")

# fix: rows added via V/T with y used as fiscal year but source from a later AR

# ---------- C. interims ----------
def I(fy, per, st, metric, key, pg, label, col, nth=0, basis="reported", note="", **kw):
    src = SRC[key]
    add(fy, per, st, metric, grab(src, pg, label, col, nth), src, pg, basis, note, **kw)

def IV(fy, per, st, metric, key, pg, val, basis="reported", note="", **kw):
    src = SRC[key]
    verify(src, pg, val)
    add(fy, per, st, metric, val, src, pg, basis, note, **kw)

RESTI = "prior-year comparative re-presented for PUMA United discontinued operation"
ISL = [("revenue", r"Sales"), ("cost_of_sales", r"Cost of sales"), ("gross_profit", r"Gross profit"),
       ("royalty_commission_income", r"Royalty and commission income"),
       ("opex_adjusted", r"Other operating income and expenses"), ("adjusted_ebit", r"Adjusted operating result"),
       ("one_time_effects", r"One-time effects"), ("operating_profit", r"Operating result \(EBIT\)"),
       ("financial_result", r"Financial result"), ("ebt", r"Loss before taxes"), ("income_taxes", r"Income taxes"),
       ("net_income_continuing", r"Loss from continuing operations"),
       ("net_income_discontinued", r"Profit from discontinued operations"),
       ("net_income_nci", r"Consolidated net income attributable to"),
       ("net_income_attrib", r"Consolidated net income(?= -?\d)"),
       ("shares_weighted_basic", r"Weighted average number of outstanding(?= \d)"),
       ("eps_basic", r"Earnings per share \(€\)(?= -?\d)"), ("eps_diluted", r"Earnings per share \(€\) - diluted")]
NONIFRS = {"opex_adjusted", "adjusted_ebit"}
def isrows(key, pg, specs):  # specs: list of (fy, per, col, basis)
    for metric, lab in ISL:
        for fy, per, col, basis in specs:
            b = "non-IFRS" if metric in NONIFRS else basis
            n = RESTI if basis == "restated" else ""
            if metric == "net_income_nci" and fy == 2026: n = "zero after PUMA United disposal"
            if metric == "opex_adjusted": n = (n + "; " if n else "") + "OPEX excl. one-time effects"
            I(fy, per, "IS", metric, key, pg, lab, col, basis=b, note=n)
        for fy, per, col, basis in specs:
            pass
    for fy, per, col, basis in specs:
        I(fy, per, "IS", "shares_outstanding_diluted", key, pg, r"Weighted average number of outstanding(?= \d)", col, nth=1,
          basis=basis, note="weighted average diluted")
isrows("H1", 15, [(2026, "H1", -3, "reported"), (2025, "H1", -2, "restated"), (2026, "Q2", 0, "reported")])
isrows("Q3", 9, [(2026, "Q3", 0, "reported"), (2025, "Q3", 1, "restated"), (2026, "9M", 3, "reported"), (2025, "9M", 4, "restated")])

BSL = [("cash_and_equivalents", r"Cash and cash equivalents"), ("inventories", r"Inventories\*"),
       ("trade_receivables", r"Trade receivables\*"), ("other_current_assets_wc", r"Other current assets\*"),
       ("other_current_assets_nonwc", r"Other current assets(?= \d)"), ("total_current_assets", r"Current assets"),
       ("deferred_tax_assets", r"Deferred tax assets"), ("right_of_use_assets", r"Right-of-use assets"),
       ("other_noncurrent_assets_condensed", r"Other non-current assets"), ("total_noncurrent_assets", r"Non-current assets"),
       ("total_assets", r"Total assets"), ("current_borrowings", r"Current borrowings"),
       ("trade_payables", r"Trade payables\*"), ("lease_liabilities_current", r"Current lease liabilities"),
       ("other_current_liabilities_wc", r"Other current liabilities\*/"),
       ("other_current_liabilities_nonwc", r"Other current liabilities(?= \d)"),
       ("total_current_liabilities", r"Current liabilities"), ("noncurrent_borrowings", r"Non-current borrowings"),
       ("deferred_tax_liabilities", r"Deferred tax liabilities"), ("pension_provisions", r"Pension provisions"),
       ("lease_liabilities_noncurrent", r"Non-current lease liabilities"),
       ("other_noncurrent_liabilities_condensed", r"Other non-current liabilities"),
       ("total_noncurrent_liabilities", r"Non-current liabilities"), ("total_equity", r"Equity"),
       ("total_liabilities_and_equity", r"Total liabilities and equity"), ("working_capital", r"Working capital")]
CONDN = {"other_noncurrent_assets_condensed": "condensed: PPE + intangibles + other non-current assets",
         "other_noncurrent_liabilities_condensed": "condensed: other non-current provisions + other non-current liabilities",
         "other_current_liabilities_wc": "condensed, in working capital, incl. current provisions",
         "other_current_assets_wc": "condensed, in working capital", "other_current_assets_nonwc": "mainly derivatives (outside WC)",
         "other_current_liabilities_nonwc": "mainly derivatives/other (outside WC)"}
for key, pg, per in [("H1", 14, "H1"), ("Q3", 10, "Q3")]:
    for metric, lab in BSL:
        b = "non-IFRS" if metric == "working_capital" else "reported"
        I(2026, per, "BS", metric, key, pg, lab, 0, basis=b, note=CONDN.get(metric, ""))

CFL = [("gross_cash_flow", r"Gross cash flow"), ("cf_change_working_capital", r"Change in current assets, net"),
       ("dividends_received_and_taxes_paid", r"Dividends received and income taxes paid"),
       ("cfo", r"Cash flows from operating activities"), ("capex", r"Payments for investing in fixed assets"),
       ("cfi", r"Cash flows from investing activities"), ("free_cash_flow", r"Free cash flow(?= -?\d)"),
       ("dividends_paid", r"Dividend distribution to shareholders"), ("dividends_paid_nci", r"Dividend distribution to non-controlling"),
       ("proceeds_borrowings", r"Proceeds from borrowings"), ("repayment_borrowings", r"Cash repayments of borrowings"),
       ("lease_repayments", r"Repayments of lease liabilities"), ("share_buyback", r"Repurchase of treasury shares"),
       ("interest_paid", r"Interest paid"), ("cff", r"Cash flows from financing activities"),
       ("change_in_cash", r"Changes in cash and cash equivalents")]
for metric, lab in CFL:
    for fy, col in [(2026, 0), (2025, 1)]:
        b = "non-IFRS" if metric == "free_cash_flow" else "reported"
        n = "H1-2025 comparative from H1-2026 report (includes PUMA United cash flows)" if fy == 2025 else ""
        I(fy, "H1", "CF", metric, "H1", 17, lab, col, basis=b, note=n)

# H1 notes/segments
for fy, col in [(2026, 0), (2025, 1)]:
    b = "reported" if fy == 2026 else "restated"
    n = "" if fy == 2026 else RESTI
    I(fy, "H1", "SEG", "sales_wholesale", "H1", 22, r"Wholesale", col, basis=b, note=n)
    I(fy, "H1", "SEG", "sales_dtc", "H1", 22, r"Direct-to-consumer", col, basis=b, note=n)
for prod in ("Footwear", "Apparel", "Accessories"):
    I(2026, "H1", "SEG", f"sales_{prod.lower()}", "H1", 31, prod, -4)
    I(2026, "H1", "SEG", f"gross_margin_{prod.lower()}", "H1", 31, prod, -2, unit="%", cur="n/a")
I(2026, "H1", "SEG", "gross_margin", "H1", 31, r"Total(?= [\d-])", -2, unit="%", cur="n/a")
for name, lab in NEW:
    I(2026, "H1", "SEG", f"seg_sales_{name}", "H1", 30, lab, -6)
    I(2026, "H1", "SEG", f"seg_ebit_{name}", "H1", 30, lab, -2, note="segment adjusted EBIT")
I(2026, "H1", "SEG", "seg_sales_central", "H1", 32, r"Central areas", -4)
I(2026, "H1", "SEG", "seg_ebit_central_areas", "H1", 32, r"Central areas", -2, nth=1)
I(2026, "H1", "SEG", "seg_ebit_central_marketing", "H1", 32, r"Central expenses marketing", -2)
I(2026, "H1", "KPI", "employees_period_end", "H1", 23, r"Employees as of 30 June", 0, unit="units", cur="n/a", note="FTE basis")
I(2026, "H1", "KPI", "employees_avg", "H1", 23, r"Average number of employees", 0, unit="units", cur="n/a", note="FTE basis")
I(2026, "H1", "NOTE", "shares_outstanding_period_end", "H1", 25, r"Outstanding shares as of 30 June", 0, unit="units", cur="n/a")
I(2026, "H1", "NOTE", "treasury_shares_held", "H1", 25, r"Treasury shares", 0, unit="units", cur="n/a")
IV(2026, "H1", "NOTE", "rou_impairment_retail", "H1", 23, "10.3")
IV(2026, "H1", "NOTE", "us_tariff_refunds_received", "H1", 22, "15.4", note="after US Supreme Court ruling 20-Feb-2026; +11.5 gross profit, -4.4 inventory cost")
IV(2026, "H1", "NOTE", "us_tariff_refund_contingent_asset", "H1", 22, "35", note="not recognised at 30-Jun-2026; 33.8 received after period end (p32/pdf33)")

# Q3 release extras
for nth, per in [(0, "Q3"), (1, "9M")]:
    for metric, lab in [("revenue_check", r"Group Sales"), ("sales_emea", r"EMEA"), ("sales_americas", r"Americas"),
                        ("sales_asia_pacific", r"Asia/Pacific"), ("sales_footwear", r"Footwear"), ("sales_apparel", r"Apparel"),
                        ("sales_accessories", r"Accessories"), ("sales_wholesale", r"Wholesale"), ("sales_dtc", r"Direct-to-Consumer")]:
        if metric == "revenue_check": continue
        I(2026, per, "SEG", metric, "Q3", 8, lab, 0, nth=nth, note="regions by customer site")
        I(2025, per, "SEG", metric, "Q3", 8, lab, 1, nth=nth, basis="restated", note=RESTI)
    I(2026, per, "KPI", "sales_growth_currency_adjusted", "Q3", 8, r"Group Sales", -1, nth=nth, basis="non-IFRS", unit="%", cur="n/a")
IV(2026, "Q3", "KPI", "free_cash_flow", "Q3", 5, "92.0", basis="non-IFRS", note="Q3 2025: -43.0")
IV(2026, "Q3", "CF", "capex", "Q3", 5, "29.9", note="Q3 2025: 45.1")
IV(2026, "Q3", "KPI", "net_debt", "Q3", 6, "1078.3", basis="non-IFRS", note="30-Sep-2025: 1,205.2; definition not given in release")
IV(2026, "Q3", "NOTE", "credit_lines_total", "Q3", 6, "2258.2")
IV(2026, "Q3", "NOTE", "credit_lines_unutilised", "Q3", 6, "827.0")
IV(2026, "Q3", "NOTE", "us_tariff_refunds_in_gross_profit", "Q3", 4, "29.8", note="~170bp of Q3 gross margin")

# ---------- write ----------
COLS = ["company", "fiscal_year", "period", "statement", "metric", "value", "unit", "currency", "basis",
        "source_id", "page", "extracted_by", "note"]
seen, out = set(), []
for r in rows:
    k = tuple(r[c] for c in COLS[:12])
    if k not in seen:
        seen.add(k); out.append(r)
with open(sys.argv[2], "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(out)
print(len(out), "rows")
