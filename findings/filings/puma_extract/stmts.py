"""Parse PUMA primary statements (2-column tables) into fact rows."""
import re, subprocess, csv, sys, json
RAW = "/home/eiotapi/Desktop/Acads/BAV/Assignment/data/raw/puma/"
NUM = r"-?[\d,]+\.\d+"
LINE = re.compile(rf"^\s*(.*?)\s+(?:\d+(?:,\s*\d+)*\s+)?({NUM})\s+({NUM})\s*$")

def page(src, i):
    t = subprocess.run(["pdftotext", "-layout", "-f", str(i), "-l", str(i), RAW + src + ".pdf", "-"],
                       capture_output=True, text=True).stdout
    return [re.sub(r"\s+", " ", l).strip() for l in t.splitlines() if l.strip()]

# (statement, regex on label, metric) — first match wins; order matters
MAP = [
 ("BS", r"^cash and cash equivalents$", "cash_and_equivalents"),
 ("BS", r"^inventories$", "inventories"),
 ("BS", r"^trade receivables$", "trade_receivables"),
 ("BS", r"^income tax receivables$", "income_tax_receivables"),
 ("BS", r"^other current financial assets$", "other_current_financial_assets"),
 ("BS", r"^other current assets$", "other_current_assets"),
 ("BS", r"^current assets$", "total_current_assets"),
 ("BS", r"^deferred tax assets$", "deferred_tax_assets"),
 ("BS", r"^property, plant and equipment$", "ppe"),
 ("BS", r"^right-of-use assets$", "right_of_use_assets"),
 ("BS", r"^intangible assets$", "intangible_assets"),
 ("BS", r"^other non-current financial assets$", "other_noncurrent_financial_assets"),
 ("BS", r"^other non-current assets$", "other_noncurrent_assets"),
 ("BS", r"^non-current assets$", "total_noncurrent_assets"),
 ("BS", r"^total assets$", "total_assets"),
 ("BS", r"^current (borrowings|financial liabilities)$", "current_borrowings"),
 ("BS", r"^trade payables$", "trade_payables"),
 ("BS", r"^income tax(es| liabilities)$", "income_tax_liabilities"),
 ("BS", r"^current lease liabilities$", "lease_liabilities_current"),
 ("BS", r"^other current provisions$", "other_current_provisions"),
 ("BS", r"^other current financial liabilities$", "other_current_financial_liabilities"),
 ("BS", r"^other current liabilities$", "other_current_liabilities"),
 ("BS", r"^current liabilities$", "total_current_liabilities"),
 ("BS", r"^non-current borrowings1?$", "noncurrent_borrowings"),
 ("BS", r"^non-current lease liabilities$", "lease_liabilities_noncurrent"),
 ("BS", r"^deferred tax liabilities$", "deferred_tax_liabilities"),
 ("BS", r"^pension provisions$", "pension_provisions"),
 ("BS", r"^other non-current provisions$", "other_noncurrent_provisions"),
 ("BS", r"^other non-current financial liabilities$", "other_noncurrent_financial_liabilities"),
 ("BS", r"^other non-current liabilities$", "other_noncurrent_liabilities"),
 ("BS", r"^non-current liabilities$", "total_noncurrent_liabilities"),
 ("BS", r"^subscribed capital$", "subscribed_capital"),
 ("BS", r"^capital reserve$", "capital_reserve"),
 ("BS", r"^other reserves$", "other_reserves"),
 ("BS", r"^treasury (stock|shares)$", "treasury_shares"),
 ("BS", r"^(equity attributable to the shareholders of (puma se|the parent)|shareholders’ equity)$", "equity_attrib"),
 ("BS", r"^non-controlling interests$", "nci_equity"),
 ("BS", r"^(total equity|shareholders' equity)$", "total_equity"),
 ("BS", r"^total liabilities and (shareholders' )?equity$", "total_liabilities_and_equity"),
 ("IS", r"^sales$", "revenue"),
 ("IS", r"^cost of sales$", "cost_of_sales"),
 ("IS", r"^gross profit$", "gross_profit"),
 ("IS", r"^royalty and commission income$", "royalty_commission_income"),
 ("IS", r"^other operating income and expenses$", "other_operating_income_expenses"),
 ("IS", r"^(thereof )?impairment losses on trade receivables and other financial( assets)?$", "impairment_losses_receivables"),
 ("IS", r"^(and other financial )?assets$", "impairment_losses_receivables"),
 ("IS", r"^operating result \(ebit\)$", "operating_profit"),
 ("IS", r"^financial income$", "financial_income"),
 ("IS", r"^financial expenses$", "financial_expenses"),
 ("IS", r"^financial result$", "financial_result"),
 ("IS", r"^(loss/)?earnings before taxes \(ebt\)$", "ebt"),
 ("IS", r"^(income taxes|taxes on income)$", "income_taxes"),
 ("IS", r"^loss/gain from continued operations$", "net_income_continuing"),
 ("IS", r"^profit from discontinued operations, net of tax$", "net_income_discontinued"),
 ("IS", r"^consolidated (loss/)?net (income|earnings) (of|for) the year$", "net_income"),
 ("IS", r"^(non-controlling interests( 17, 2\d)?)$", "net_income_nci"),
 ("IS", r"^(consolidated )?net (income|earnings) attributable to (the )?shareholders of puma se$|^equity holders of the parent \(net earnings\)$", "net_income_attrib"),
 ("IS", r"^earnings per share \(€\)$", "eps_basic"),
 ("IS", r"^earnings per share \(€\) (-|–) diluted$", "eps_diluted"),
 ("IS", r"^earnings per share from continued operations ?\(€\)$", "eps_continuing_basic"),
 ("IS", r"^earnings per share from continued operations ?\(€\) - diluted$", "eps_continuing_diluted"),
 ("IS", r"^weighted average (number of outstanding shares \(million shares\)|shares outstanding \(million\))$", "shares_weighted_basic"),
 ("IS", r"^weighted average (number of outstanding shares, diluted \(million shares\)|shares outstanding, diluted \(million\))$", "shares_outstanding_diluted"),
 ("OCI", r"^(currency translation differences|foreign exchange differences|currency changes)$", "oci_fx_translation"),
 ("OCI", r"^other (comprehensive income|result)$", "oci_total"),
 ("OCI", r"^(total )?comprehensive income$", "total_comprehensive_income"),
 ("CF", r"^depreciation(, amortisation)? and impairment( losses)?$", "da_and_impairment"),
 ("CF", r"^reversal of impairment losses$", "impairment_reversals"),
 ("CF", r"^gross cash flow$", "gross_cash_flow"),
 ("CF", r"^changes in receivables and other current assets$", "cf_change_receivables"),
 ("CF", r"^changes in inventories$", "cf_change_inventories"),
 ("CF", r"^changes in trade payables and other current liabilities$", "cf_change_payables"),
 ("CF", r"^(net cash from operational business activities|cash flows from operating activities before taxes and dividends received)$", "cfo_before_tax"),
 ("CF", r"^dividends received$", "dividends_received"),
 ("CF", r"^income taxes paid$", "income_taxes_paid"),
 ("CF", r"^(net cash from operating activities|cash flows from operating activities)$", "cfo"),
 ("CF", r"^purchase of (property and equipment|fixed assets)$", "capex"),
 ("CF", r"^proceeds from sale of (property and equipment|fixed assets)$", "proceeds_sale_fixed_assets"),
 ("CF", r"^payments? for other assets$", "payments_other_assets"),
 ("CF", r"^interest received$", "interest_received"),
 ("CF", r"^(net cash used in investing activities|cash flows from investing activities)$", "cfi"),
 ("CF", r"^repayment of lease liabilities$", "lease_repayments"),
 ("CF", r"^repayment of current (borrowings|financial liabilities)$", "repayment_current_borrowings"),
 ("CF", r"^raising of current (borrowings|financial liabilities)$", "raising_current_borrowings"),
 ("CF", r"^repayment of non-current (borrowings|financial liabilities)$", "repayment_noncurrent_borrowings"),
 ("CF", r"^raising of non-current (borrowings|financial liabilities)$", "raising_noncurrent_borrowings"),
 ("CF", r"^dividend (payments|distribution) to (shareholders of puma se|equity holders of the parent)$", "dividends_paid"),
 ("CF", r"^dividend (payments|distribution) to non-controlling interests$", "dividends_paid_nci"),
 ("CF", r"^repurchase of (own|treasury) shares$", "share_buyback"),
 ("CF", r"^interest paid$", "interest_paid"),
 ("CF", r"^(net cash used in financing activities|cash flows from financing activities)$", "cff"),
 ("CF", r"^(exchange rate-related|foreign exchange-related) changes in cash and cash equivalents$", "cf_fx_effect"),
 ("CF", r"^change in cash and cash equivalents$", "change_in_cash"),
]

PAGES = {  # source -> (fiscal_year, {pdf_page: stmt}); printed page == pdf page for all PUMA ARs
 "puma-AR-FY2021": (2021, {216:"BS",217:"BS",218:"IS",219:"OCI",220:"CF",221:"CF"}),
 "puma-AR-FY2022": (2022, {253:"BS",254:"BS",255:"IS",256:"OCI",257:"CF",258:"CF"}),
 "puma-AR-FY2023": (2023, {275:"BS",276:"BS",277:"IS",278:"OCI",279:"CF",280:"CF"}),
 "puma-AR-FY2024": (2024, {221:"BS",222:"BS",223:"IS",224:"OCI",225:"CF",226:"CF"}),
 "puma-AR-FY2025": (2025, {231:"BS",232:"BS",233:"IS",234:"OCI",235:"CF",236:"CF"}),
}

def parse(src, pg, stmt):
    out, unmatched = [], []
    for l in page(src, pg):
        m = LINE.match(l)
        if not m:
            continue
        label = re.sub(r"\s+\d+(,\s*\d+)*$", "", m.group(1)).strip().lower()
        for st, rx, metric in MAP:
            if st == stmt and re.search(rx, label):
                out.append((metric, m.group(2), m.group(3), l)); break
        else:
            unmatched.append(l)
    return out, unmatched

if __name__ == "__main__":
    res = {}
    for src, (fy, pages) in PAGES.items():
        for pg, stmt in pages.items():
            rows, um = parse(src, pg, stmt)
            for metric, cur, prev, l in rows:
                res.setdefault(src, []).append(dict(stmt=stmt, metric=metric, cur=cur, prev=prev, page=pg))
            for l in um:
                print("UNMATCHED", src, pg, l, file=sys.stderr)
    json.dump(res, open(sys.argv[1], "w"), indent=0)
