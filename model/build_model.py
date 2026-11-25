"""Regenerates model/BAV_Sportswear_Model.xlsx from data/facts.csv + data/processed/ (D-023..D-036).

Run:  .venv/bin/python model/prep_market_data.py   (only if raw market files change)
      .venv/bin/python model/build_model.py
Python only places inputs and live Excel formulas. The workbook is then recalculated with the
`formulas` package, every Checks row is asserted TRUE, and charts / notes are drawn from the
recalculated values. A failing check = failed run.
"""
import os, sys, json, math, datetime as dt, warnings
import numpy as np, pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as CL
warnings.filterwarnings('ignore')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
XLSX = 'model/BAV_Sportswear_Model.xlsx'
facts = pd.read_csv('data/facts.csv')
CO = ['adidas', 'puma', 'on']
NAME = {'adidas': 'adidas AG', 'puma': 'PUMA SE', 'on': 'On Holding AG'}
CCY = {'adidas': 'EUR', 'puma': 'EUR', 'on': 'CHF'}
LIST_CCY = {'adidas': 'EUR', 'puma': 'EUR', 'on': 'USD'}
YEARS = [2021, 2022, 2023, 2024, 2025]
YC = dict(zip(YEARS, 'CDEFG'))   # year -> column letter on Inputs / Recast / Ratios
LAT = 'H'                         # latest balance sheet / 9M-26 column
FC = list('DEFGH')                # DCF forecast columns 2026E..2030E
FYR = [2026, 2027, 2028, 2029, 2030]
MKT_DATE = '2026-11-24'

# ---------------------------------------------------------------- styles
BLUE = Font(color='0000FF'); BOLD = Font(bold=True); WHITE_B = Font(bold=True, color='FFFFFF')
HDR = PatternFill('solid', fgColor='1F3864'); SUB = PatternFill('solid', fgColor='D9E1F2'); INP = PatternFill('solid', fgColor='FFF2CC')
GOOD = PatternFill('solid', fgColor='E2EFDA')
PCT, NUM, NUM1, MULT, DAY = '0.0%', '#,##0;(#,##0);-', '#,##0.0;(#,##0.0);-', '0.0"x"', '0.0'

def put(ws, ref, v, fmt=None, font=None, fill=None, wrap=False):
    c = ws[ref]; c.value = v
    if fmt: c.number_format = fmt
    if font: c.font = font
    if fill: c.fill = fill
    if wrap: c.alignment = Alignment(wrap_text=True, vertical='top')
    return c

def header(ws, row, vals, start=1):
    for i, v in enumerate(vals):
        c = ws.cell(row, start + i, v); c.font = WHITE_B; c.fill = HDR; c.alignment = Alignment(horizontal='center', wrap_text=True)

def title(ws, text, sub=None):
    ws['A1'] = text; ws['A1'].font = Font(bold=True, size=14)
    if sub: ws['A2'] = sub; ws['A2'].font = Font(italic=True, color='595959')

# ================================================================ 1. LEDGER ACCESS (alias map, D-036)
ALIAS = {  # D-018 canonical name -> ledger names (new first, old second) so the build works before/after the re-merge
    'cash_and_equivalents': ['cash_and_equivalents', 'cash'],
    'depreciation_amortization': ['depreciation_amortization', 'da_and_impairment'],
    'fx_effect_on_cash': ['fx_effect_on_cash', 'cf_fx_effect'],
    'net_change_in_cash': ['net_change_in_cash', 'net_change_cash', 'change_in_cash'],
    'current_borrowings': ['current_borrowings', 'short_term_borrowings'],
    'noncurrent_borrowings': ['noncurrent_borrowings', 'long_term_borrowings'],
    'lease_liabilities_noncurrent': ['lease_liabilities_noncurrent', 'lease_liabilities_non_current'],
    'total_equity_and_liabilities': ['total_equity_and_liabilities', 'total_liabilities_and_equity'],
    'capex_total': ['capex_total', 'capex'],
    'lease_interest': ['lease_interest', 'lease_interest_expense'],
    'lease_payments': ['lease_repayments', 'lease_principal_paid'],
    'pretax_income': ['pretax_income', 'ebt'],
    'tax': ['income_tax_expense', 'income_taxes', 'income_tax'],
    'total_current_assets': ['total_current_assets', 'current_assets'],
    'total_noncurrent_assets': ['total_noncurrent_assets', 'non_current_assets'],
    'total_current_liabilities': ['total_current_liabilities', 'current_liabilities'],
    'total_noncurrent_liabilities': ['total_noncurrent_liabilities', 'non_current_liabilities'],
    'intangibles': ['other_intangible_assets', 'intangible_assets'],
    'pension': ['pension_obligations', 'pension_provisions', 'employee_benefit_obligations'],
    'netchg': ['net_change_in_cash', 'net_change_cash', 'change_in_cash'],
    'netchg_pre_fx': ['net_change_in_cash_before_fx', 'net_change_in_cash'],
    'marketing': ['marketing_pos_expenses', 'marketing_expenses'],
    'dtc_rev': ['revenue_dtc', 'sales_dtc'],
    'commit': ['commitments_promotion_advertising', 'commitments_promo_licence_total', 'endorsement_commitments'],
    'int_paid': ['interest_paid'],
    'cc_growth': ['sales_growth_currency_adjusted'],
}
BS_KEYS = {'cash_and_equivalents', 'trade_receivables', 'inventories', 'trade_payables', 'ppe', 'right_of_use_assets', 'goodwill',
           'intangibles', 'total_assets', 'current_borrowings', 'noncurrent_borrowings', 'lease_liabilities_current',
           'lease_liabilities_noncurrent', 'lease_liabilities_total', 'pension', 'short_term_financial_assets', 'total_equity', 'nci_equity',
           'total_current_assets', 'total_noncurrent_assets', 'total_current_liabilities', 'total_noncurrent_liabilities',
           'total_equity_and_liabilities', 'equity_attrib', 'treasury_shares_value'}
BPRI = {'restated': 0, 'reported': 1, 'non-IFRS': 2}

def fact(co, key, fy, periods=('FY',), bs=False):
    """Latest restated figure wins (CLAUDE.md). Returns (value, metric, source_id, page, basis) or None."""
    names = ALIAS.get(key, [key])
    sub = facts[(facts.company == co) & (facts.fiscal_year == fy) & facts.period.isin(periods) & facts.metric.isin(names)]
    if bs: sub = sub[sub.statement == 'BS']
    if sub.empty: return None
    sub = sub.assign(a=sub.metric.map(names.index), b=sub.basis.map(BPRI), p=sub.period.map(list(periods).index)).sort_values(['a', 'p', 'b'])
    r = sub.iloc[0]
    return float(r.value), r.metric, r.source_id, str(r.page), r.basis

def latest(co, key, per=None):
    if per: return fact(co, key, 2026, (per,))
    if key in BS_KEYS: return fact(co, key, 2026, ('Q3', '9M'), bs=True)
    return fact(co, key, 2026, ('9M',))

# ================================================================ 2. CONFIG: how each company maps into the standard recast
# mode: pos=+x, neg=-x, abs=|x|, sub=-|x|.  Optional 3rd item = ledger period for the latest column.
P = lambda k, *r: ('pos', k)
CFG = {}
common_in = {
    'rev': [('pos', 'revenue')], 'gp_rep': [('pos', 'gross_profit')], 'cogs': [('abs', 'cost_of_sales')], 'ebit': [('pos', 'operating_profit')],
    'da': [('abs', 'depreciation_amortization')], 'fin_inc': [('abs', 'financial_income')], 'fin_exp': [('abs', 'financial_expenses')],
    'pretax': [('pos', 'pretax_income')], 'ni': [('pos', 'net_income')],
    'cash': [('pos', 'cash_and_equivalents')], 'recv': [('pos', 'trade_receivables')], 'inv': [('pos', 'inventories')], 'pay': [('pos', 'trade_payables')],
    'ppe': [('pos', 'ppe')], 'rou': [('pos', 'right_of_use_assets')], 'ta': [('pos', 'total_assets')], 'te': [('pos', 'total_equity')],
    'tca': [('pos', 'total_current_assets')], 'tnca': [('pos', 'total_noncurrent_assets')], 'tcl': [('pos', 'total_current_liabilities')],
    'tncl': [('pos', 'total_noncurrent_liabilities')], 'tle': [('pos', 'total_equity_and_liabilities')],
    'lease_c': [('pos', 'lease_liabilities_current')], 'lease_nc': [('pos', 'lease_liabilities_noncurrent')],
    'cfo': [('pos', 'cfo')], 'cfi': [('pos', 'cfi')], 'cff': [('pos', 'cff')], 'fxc': [('pos', 'fx_effect_on_cash')], 'netchg': [('pos', 'netchg')],
    'lease_pay': [('abs', 'lease_payments')], 'int_paid': [('abs', 'int_paid')], 'lease_int': [('abs', 'lease_interest')],
    'pens': [('pos', 'pension')], 'commit': [('pos', 'commit')], 'marketing': [('abs', 'marketing')],
}
CFG['adidas'] = dict(common_in, **{
    'tax': [('abs', 'income_tax_expense')], 'nci': [('pos', 'net_income_nci')], 'ni_attrib_rep': [('pos', 'net_income_attrib')],
    'goodwill': [('pos', 'goodwill')], 'intang': [('pos', 'intangibles')], 'cdebt': [('pos', 'current_borrowings')], 'ncdebt': [('pos', 'noncurrent_borrowings')],
    'stfa': [('pos', 'short_term_financial_assets')], 'nci_eq': [('pos', 'nci_equity')], 'cash_end': [('pos', 'cash_end')],
    'capex': [('abs', 'capex_ppe'), ('abs', 'capex_intangibles')], 'div': [('abs', 'dividends_paid')], 'bb': [('abs', 'share_buyback')],
    'cf_other': {2022: [('pos', 'hyperinflation_cf_total')]},
    'oneoff': {2022: [('pos', 'one_off_costs')], 2023: [('pos', 'one_off_costs'), ('neg', 'yeezy_operating_profit_contribution')],
               2024: [('neg', 'yeezy_operating_profit_contribution')], 'L': [('neg', 'us_tariff_refund_gross_profit', 'Q3')]},
    'dtc': {2021: [('pos', 'dtc_share_of_revenue')], 2022: [('pos', 'dtc_share_of_revenue')], 2023: [('pos', 'dtc_share_of_revenue')], 2024: [('pos', 'dtc_rev')], 2025: [('pos', 'dtc_rev')]},
    'footwear': [('pos', 'revenue_footwear')], 'lease_total': [], 'eff_tax': [('pos', 'effective_tax_rate')],
})
CFG['puma'] = dict(common_in, **{
    'tax': [('abs', 'income_taxes')], 'nci': [('pos', 'net_income_nci')], 'ni_attrib_rep': [('pos', 'net_income_attrib')],
    'goodwill': [('pos', 'goodwill')], 'intang': [('pos', 'intangibles')], 'cdebt': [('pos', 'current_borrowings')], 'ncdebt': [('pos', 'noncurrent_borrowings')],
    'stfa': [], 'nci_eq': [('pos', 'nci_equity')], 'cash_end': [],
    'capex': [('abs', 'capex_total')], 'div': [('abs', 'dividends_paid')], 'bb': [('abs', 'share_buyback')], 'cf_other': [],
    'oneoff': {2025: [('abs', 'one_time_effects')], 'L': [('abs', 'one_time_effects'), ('neg', 'us_tariff_refunds_in_gross_profit', 'Q3')]},
    'dtc': [('pos', 'dtc_rev')], 'footwear': [('pos', 'sales_footwear')], 'lease_total': [], 'eff_tax': [('pos', 'effective_tax_rate')],
    'cc': [('pos', 'cc_growth')],
})
CFG['on'] = dict(common_in, **{
    'tax': [('neg', 'income_tax')], 'nci': [], 'ni_attrib_rep': [('pos', 'net_income')], 'netchg': [('pos', 'netchg_pre_fx')],
    'goodwill': [('pos', 'goodwill')], 'intang': [('pos', 'intangibles')], 'cdebt': [], 'ncdebt': [], 'stfa': [], 'nci_eq': [], 'cash_end': [('pos', 'cash_end')],
    'capex': [('abs', 'capex_ppe'), ('abs', 'capex_intangibles')], 'div': [('abs', 'dividends_paid')], 'bb': [], 'cf_other': [],
    'lease_c': {2021: [('pos', 'lease_liabilities_total')], 2022: [('pos', 'lease_liabilities_total')], 'D': [('pos', 'lease_liabilities_current')]},
    'lease_nc': {2021: [], 2022: [], 'D': [('pos', 'lease_liabilities_noncurrent')]},
    'oneoff': {2021: [('abs', 'ipo_costs_expensed')], 'L': [('neg', 'us_tariff_refunds_recognised', 'Q3')]},
    'dtc': [('pos', 'dtc_rev')], 'footwear': [('pos', 'revenue_shoes')], 'lease_total': [], 'eff_tax': [('pos', 'effective_tax_rate')],
    'marketing': [('abs', 'marketing')],
})

def terms_for(co, std, y):
    spec = CFG[co].get(std, [])
    if isinstance(spec, dict):
        if y in spec: return spec[y]
        return spec.get('D', [])
    return spec

# ----------------------------------------------------------------- scan CFG -> needed ledger keys per company (fixed Inputs layout)
def needed_keys(co):
    ks = []
    for std in CFG[co]:
        spec = CFG[co][std]
        lists = [spec] if not isinstance(spec, dict) else list(spec.values())
        for l in lists:
            for t in l:
                if t[1] not in ks: ks.append(t[1])
    for extra in ['cc_growth', 'lease_liabilities_total', 'revenue_apparel', 'adjusted_ebitda', 'shares_weighted_basic', 'eps_basic']:
        pass
    return ks

# Inputs layout: one block per company, fixed rows
INR = {}   # (co,key) -> row on Inputs
def layout_inputs():
    r = 5
    for co in CO:
        INR[(co, '__hdr__')] = r; r += 1
        for k in needed_keys(co) + ['__extra__']:
            if k == '__extra__': break
            INR[(co, k)] = r; r += 1
        r += 1
    return r
layout_inputs()
EXTRA_IN = {   # additional ledger rows that sit in Inputs per company for ratios/WACC cross-checks (key list), appended after layout
}

def inref(co, key, col, absolute=False):
    r = INR[(co, key)]
    return f"Inputs!${col}${r}" if absolute else f"Inputs!{col}{r}"

def term_formula(co, terms, col):
    parts = []
    for t in terms:
        m, k = t[0], t[1]
        ref = inref(co, k, col)
        parts.append({'pos': f'+{ref}', 'neg': f'-{ref}', 'abs': f'+ABS({ref})', 'sub': f'-ABS({ref})'}[m])
    if not parts: return None
    s = ''.join(parts)
    return '=' + (s[1:] if s.startswith('+') else s)

# ================================================================ 3. ASSUMPTIONS REGISTRY (every cell cites a D-NNN)
AS, AROWS = {}, []
ACOL = {'adidas': 'C', 'puma': 'D', 'on': 'E'}
def areg(key, label, vals, dref, note='', fmt=PCT):
    """vals: scalar (applies to all three), or dict co->scalar/str/callable(co)->str (formulas start with '=')."""
    AS[key] = 5 + len(AROWS); AROWS.append((key, label, vals, dref, note, fmt))
def a(key, co, absolute=True):
    return f"Assumptions!${ACOL[co]}${AS[key]}"
def a_all(key):  # single global value (column C)
    return f"Assumptions!$C${AS[key]}"

# ================================================================ 4. BUILD
wb = openpyxl.Workbook()
wsSum = wb.active; wsSum.title = 'Summary'
S = {n: wb.create_sheet(n) for n in ['Assumptions', 'Inputs', 'MarketData', 'Prices', 'Recast', 'Ratios', 'Compare_EUR', 'CostOfCapital', 'DCF',
                                    'Relative', 'Sensitivity', 'AnchorSens', 'Scenarios', 'ReverseDCF', 'Checks', 'Notes']}
S['Summary'] = wsSum

# ---------------------------------------------------------------- 4.1 Inputs
def build_inputs():
    ws = S['Inputs']
    title(ws, 'Inputs - fact ledger pivoted by company and year (native currency, millions unless stated)',
          'Values are copied unchanged from data/facts.csv (restated basis preferred, D-036). Blank = not in ledger. H = latest 2026 balance sheet (Q3/9M) or 9M-26 flow. Signs as printed.')
    header(ws, 4, ['key', 'ledger metric used', 'FY2021', 'FY2022', 'FY2023', 'FY2024', 'FY2025', 'Latest 2026 (BS 30-Sep / 9M)', 'currency/unit',
                   'cite FY2021', 'cite FY2022', 'cite FY2023', 'cite FY2024', 'cite FY2025', 'cite latest'])
    for co in CO:
        h = INR[(co, '__hdr__')]
        put(ws, f'A{h}', f'{NAME[co]} ({CCY[co]} m)', font=BOLD, fill=SUB)
        for c in range(2, 16): ws.cell(h, c).fill = SUB
        for k in needed_keys(co):
            r = INR[(co, k)]
            put(ws, f'A{r}', k)
            used, cites = None, []
            for i, y in enumerate(YEARS + ['L']):
                col = YC[y] if y != 'L' else LAT
                f = fact(co, k, y) if y != 'L' else None
                if y == 'L':
                    per = None
                    for std, spec in CFG[co].items():
                        lists = [spec] if not isinstance(spec, dict) else list(spec.values())
                        for l in lists:
                            for t in l:
                                if t[1] == k and len(t) > 2: per = t[2]
                    f = latest(co, k, per)
                if f:
                    put(ws, f'{col}{r}', f[0], NUM1 if abs(f[0]) < 1e5 else NUM, BLUE)
                    used = used or f[1]
                    cites.append(f"{f[2]} p.{f[3]}" + (' [restated]' if f[4] == 'restated' else ''))
                else: cites.append('')
                put(ws, f'{CL(10 + i)}{r}', cites[-1])
            put(ws, f'B{r}', used or 'NOT IN LEDGER'); put(ws, f'I{r}', CCY[co] if (used or '').find('rate') < 0 else '%')
    ws.column_dimensions['A'].width = 24; ws.column_dimensions['B'].width = 30
    for c in 'CDEFGH': ws.column_dimensions[c].width = 12
    for c in 'JKLMNO': ws.column_dimensions[c].width = 34
    ws.freeze_panes = 'C5'

# ---------------------------------------------------------------- 4.2 Recast
RC = {}
STD = [  # key, label, kind ('in' / 'calc'), fmt, section
    ('sec_is', 'INCOME STATEMENT (recast: one-offs stripped, IFRS 16 kept for all three)', 'sec'),
    ('rev', 'Revenue (IS, never a segment sum)', 'in', NUM1), ('cogs', 'Cost of sales (positive)', 'in', NUM1), ('gp', 'Gross profit (rev - COGS)', 'calc', NUM1),
    ('gp_rep', 'Gross profit as reported (tie-out)', 'in', NUM1), ('ebit', 'EBIT as reported (operating profit)', 'in', NUM1),
    ('oneoff', 'One-off add-back to EBIT (+ cost added back / - gain removed)', 'in', NUM1), ('ebit_adj', 'Adjusted EBIT (recast)', 'calc', NUM1),
    ('da', 'D&A (CF; includes impairment where ledger combines, D-036)', 'in', NUM1), ('ebitda_adj', 'Adjusted EBITDA (IFRS 16 basis)', 'calc', NUM1),
    ('lease_pay', 'Lease principal paid (CF financing)', 'in', NUM1), ('lease_int', 'Lease interest', 'in', NUM1),
    ('ebitda_al', 'Adjusted EBITDA after lease cash cost (pre-IFRS16-like; peer-comparable, D-024)', 'calc', NUM1),
    ('fin_inc', 'Financial income', 'in', NUM1), ('fin_exp', 'Financial expenses (positive)', 'in', NUM1), ('pretax', 'Profit before tax', 'in', NUM1),
    ('tax', 'Income tax expense (positive = expense)', 'in', NUM1), ('ni', 'Net income (total)', 'in', NUM1), ('nci', 'Net income to NCI', 'in', NUM1),
    ('ni_attrib', 'Net income to shareholders (NI - NCI)', 'calc', NUM1), ('ni_attrib_rep', 'Net income to shareholders as reported (tie-out)', 'in', NUM1),
    ('etr', 'Effective tax rate (tax / PBT)', 'calc', PCT),
    ('sec_bs', 'BALANCE SHEET (year-end; H = 30 Sep 2026)', 'sec'),
    ('cash', 'Cash & equivalents', 'in', NUM1), ('recv', 'Trade receivables', 'in', NUM1), ('inv', 'Inventories', 'in', NUM1), ('pay', 'Trade payables', 'in', NUM1),
    ('nwc', 'Trade working capital (recv + inv - pay)', 'calc', NUM1), ('ppe', 'PP&E', 'in', NUM1), ('rou', 'Right-of-use assets', 'in', NUM1),
    ('goodwill', 'Goodwill', 'in', NUM1), ('intang', 'Other intangibles', 'in', NUM1), ('ta', 'Total assets', 'in', NUM1),
    ('tca', 'Total current assets', 'in', NUM1), ('tnca', 'Total non-current assets', 'in', NUM1), ('tcl', 'Total current liabilities', 'in', NUM1),
    ('tncl', 'Total non-current liabilities', 'in', NUM1), ('te', 'Total equity', 'in', NUM1), ('nci_eq', 'Non-controlling interests (BS)', 'in', NUM1),
    ('eq_attr', 'Equity to shareholders (TE - NCI)', 'calc', NUM1), ('tle', 'Total equity and liabilities', 'in', NUM1),
    ('cdebt', 'Current borrowings', 'in', NUM1), ('ncdebt', 'Non-current borrowings', 'in', NUM1), ('debt', 'Financial debt', 'calc', NUM1),
    ('lease_c', 'Lease liabilities - current', 'in', NUM1), ('lease_nc', 'Lease liabilities - non-current', 'in', NUM1), ('leases', 'Lease liabilities (IFRS 16)', 'calc', NUM1),
    ('stfa', 'Short-term financial assets (D-019 deduction)', 'in', NUM1), ('pens', 'Pension / employee-benefit obligations (net)', 'in', NUM1),
    ('nd_ex', 'Net debt excl. leases (D-019; negative = net cash)', 'calc', NUM1), ('nd_in', 'Net debt incl. leases (D-019)', 'calc', NUM1),
    ('ic', 'Invested capital, financing side (equity + net debt incl. leases + pensions)', 'calc', NUM1),
    ('sec_cf', 'CASH FLOW', 'sec'),
    ('cfo', 'Cash flow from operations', 'in', NUM1), ('cfi', 'Cash flow from investing', 'in', NUM1), ('cff', 'Cash flow from financing', 'in', NUM1),
    ('fxc', 'FX effect on cash', 'in', NUM1), ('cf_other', 'Other CF bridge item (adidas FY22 IAS 29 line)', 'in', NUM1), ('netchg', 'Net change in cash (reported)', 'in', NUM1),
    ('cash_end', 'Cash at end per CF statement', 'in', NUM1), ('capex', 'Capex (PP&E + intangibles, positive)', 'in', NUM1),
    ('int_paid', 'Interest paid (positive)', 'in', NUM1), ('div', 'Dividends paid (positive)', 'in', NUM1), ('bb', 'Share buybacks (positive)', 'in', NUM1),
    ('fcf', 'Free cash flow after leases (CFO - capex - lease principal)', 'calc', NUM1),
    ('sec_memo', 'MEMO / KPI', 'sec'),
    ('commit', 'Sponsorship / endorsement commitments, undiscounted (off-BS, D-025)', 'in', NUM1), ('marketing', 'Marketing / demand-creation expense', 'in', NUM1),
    ('dtc', 'DTC revenue or share (adidas FY21-23 = % of sales)', 'in', NUM1), ('footwear', 'Footwear revenue', 'in', NUM1),
    ('eff_tax', 'Effective tax rate as reported (%)', 'in', NUM1),
]
STDK = [s[0] for s in STD]
CALC = {
    'gp': lambda c, o: f'={c}{o["rev"]}-{c}{o["cogs"]}',
    'ebit_adj': lambda c, o: f'={c}{o["ebit"]}+{c}{o["oneoff"]}',
    'ebitda_adj': lambda c, o: f'={c}{o["ebit_adj"]}+{c}{o["da"]}',
    'ebitda_al': lambda c, o: f'={c}{o["ebitda_adj"]}-{c}{o["lease_pay"]}-{c}{o["lease_int"]}',
    'ni_attrib': lambda c, o: f'={c}{o["ni"]}-{c}{o["nci"]}',
    'etr': lambda c, o: f'=IF({c}{o["pretax"]}=0,0,{c}{o["tax"]}/{c}{o["pretax"]})',
    'nwc': lambda c, o: f'={c}{o["recv"]}+{c}{o["inv"]}-{c}{o["pay"]}',
    'eq_attr': lambda c, o: f'={c}{o["te"]}-{c}{o["nci_eq"]}',
    'debt': lambda c, o: f'={c}{o["cdebt"]}+{c}{o["ncdebt"]}',
    'leases': lambda c, o: f'={c}{o["lease_c"]}+{c}{o["lease_nc"]}',
    'nd_ex': lambda c, o: f'={c}{o["debt"]}-{c}{o["cash"]}-{c}{o["stfa"]}',
    'nd_in': lambda c, o: f'={c}{o["nd_ex"]}+{c}{o["leases"]}',
    'ic': lambda c, o: f'={c}{o["te"]}+{c}{o["nd_in"]}+{c}{o["pens"]}',
    'fcf': lambda c, o: f'={c}{o["cfo"]}-{c}{o["capex"]}-{c}{o["lease_pay"]}',
}
LATEST_KEYS = {'rev', 'ebit', 'oneoff', 'ebit_adj', 'ni', 'cash', 'recv', 'inv', 'pay', 'nwc', 'ppe', 'rou', 'ta', 'te', 'nci_eq', 'eq_attr', 'cdebt', 'ncdebt', 'debt',
               'lease_c', 'lease_nc', 'leases', 'stfa', 'pens', 'nd_ex', 'nd_in', 'tle', 'tca', 'tnca', 'tcl', 'tncl', 'ic'}

def layout_recast():
    r = 5
    for co in CO:
        RC[(co, '__hdr__')] = r; r += 1
        for s in STD:
            RC[(co, s[0])] = r; r += 1
        r += 1
layout_recast()
def rc(co, key, col, absolute=False):
    r = RC[(co, key)]
    return f"Recast!${col}${r}" if absolute else f"Recast!{col}{r}"

def build_recast():
    ws = S['Recast']
    title(ws, 'Recast - standardised statements (Module 4). Native currency, millions.',
          'Formulas only: every line references Inputs. Lease treatment: IFRS 16 for all three (D-024). Sponsorship commitments NOT capitalised (D-025). One-offs per D-026.')
    header(ws, 4, ['line', 'sign / note', 'FY2021', 'FY2022', 'FY2023', 'FY2024', 'FY2025', 'H: 30-Sep-26 BS / 9M-26 flows'])
    for co in CO:
        h = RC[(co, '__hdr__')]
        put(ws, f'A{h}', f'{NAME[co]} ({CCY[co]} m)', font=BOLD, fill=SUB)
        for c in range(2, 9): ws.cell(h, c).fill = SUB
        o = {s[0]: RC[(co, s[0])] for s in STD}
        for s in STD:
            k, label, kind = s[0], s[1], s[2]; r = RC[(co, k)]
            put(ws, f'A{r}', label, font=BOLD if kind == 'sec' else None)
            if kind == 'sec':
                for c in range(1, 9): ws.cell(r, c).fill = SUB
                continue
            fmt = s[3]
            for y in YEARS + ['L']:
                col = YC[y] if y != 'L' else LAT
                if y == 'L' and k not in LATEST_KEYS: continue
                if kind == 'calc':
                    f = CALC[k](col, o)
                else:
                    spec_year = y if y != 'L' else 'L'
                    spec = CFG[co].get(k, [])
                    if isinstance(spec, dict):
                        t = spec.get(spec_year, spec.get('D', []) if y != 'L' else spec.get('L', spec.get('D', [])))
                    else:
                        t = spec if y != 'L' or k not in ('oneoff',) else []
                    if y == 'L' and k == 'oneoff':
                        t = spec.get('L', []) if isinstance(spec, dict) else []
                    # fallback pension / NCI latest = FY2025 if the interim does not report it
                    f = term_formula(co, t, col) if t else None
                    if f is None: f = '=0' if k in ('oneoff', 'cf_other', 'stfa', 'cdebt', 'ncdebt', 'nci', 'nci_eq', 'bb', 'lease_nc', 'lease_c', 'pens', 'div') else None
                    if y == 'L' and k in ('pens', 'nci_eq') and t:
                        ref = inref(co, t[0][1], LAT); prev = inref(co, t[0][1], YC[2025])
                        f = f'=IF(ISNUMBER({ref}),{ref},{prev})'
                if f is None: continue
                if y == 'L' and k == 'rev': f = f  # 9M revenue
                if y == 'L' and co == 'puma' and k == 'ppe':
                    ref = inref(co, 'ppe', LAT)
                    f = f'=IF(ISNUMBER({ref}),{ref},"NOT FOUND")'
                put(ws, f'{col}{r}', f, fmt)
            put(ws, f'B{r}', 'calc' if kind == 'calc' else '')
        if co == 'on':
            put(ws, f'B{o["lease_c"]}', 'FY21-22: total lease liability from note (current/non-current split not in ledger)')
    ws.column_dimensions['A'].width = 74; ws.column_dimensions['B'].width = 22
    for c in 'CDEFGH': ws.column_dimensions[c].width = 13
    ws.freeze_panes = 'C5'

# ---------------------------------------------------------------- 4.3 MarketData
MD = {}
def build_marketdata():
    ws = S['MarketData']
    title(ws, 'MarketData - processed market inputs (data/processed/*.csv). Native units.', 'Prices 24-Nov-2026 close (D-010); FX = ECB reference rates, units of currency per 1 EUR (D-003, D-023).')
    snap = pd.read_csv('data/processed/market_snapshot_2026-11-24.csv').set_index('company')
    shares = pd.read_csv('data/processed/share_counts_snapshot.csv')
    fx = pd.read_csv('data/processed/fx_ecb_per_eur.csv')
    macro = pd.read_csv('data/processed/macro_inputs.csv').set_index('item')
    gd = pd.read_csv('data/processed/guidance_consensus.csv')
    peers = pd.read_csv('data/processed/peers_2026-11-24.csv', keep_default_na=False)
    r = 4
    header(ws, r, ['Market snapshot', 'adidas', 'puma', 'on', 'source']); r += 1
    rows = [('close price (24-Nov-26)', 'close', 'price', '0.00'), ('price currency', 'price_currency', None, None)]
    MD['price'] = {}; MD['pccy'] = {}
    put(ws, f'A{r}', 'close price, listing currency (EUR / EUR / USD)')
    for i, co in enumerate(CO):
        put(ws, f'{CL(2+i)}{r}', float(snap.loc[co, 'close']), '0.00', BLUE); MD['price'][co] = f'MarketData!${CL(2+i)}${r}'
    put(ws, f'E{r}', 'data/processed/market_snapshot_2026-11-24.csv (adidas-MKT-2026-11-24, puma-MKT-2026-11-24, on-MKT-2026-11-24)'); r += 1
    # share counts
    def sh(co):
        if co == 'adidas': return shares[(shares.company == 'adidas')].iloc[0]
    MD['sh'] = {}
    put(ws, f'A{r}', 'shares outstanding for valuation (m; On = Class A + Class B/10 economic equivalents, D-011)')
    adi = float(shares[shares.company == 'adidas'].shares.iloc[0]) / 1e6
    pu = fact('puma', 'shares_outstanding_period_end', 2026, ('H1',))
    pu_v = pu[0] / 1e6 if pu else float(shares[shares.company == 'puma'].shares.iloc[0]) / 1e6
    class_label = shares.basis.str.split(';').str[0].str.strip()
    on_a_rows = shares[(shares.company == 'on') & class_label.eq('Class A outstanding only')]
    on_b_rows = shares[(shares.company == 'on') & class_label.eq('Class B outstanding')]
    assert len(on_a_rows) == len(on_b_rows) == 1, 'Expected exactly one snapshot row for each On share class (B1)'
    ona = float(on_a_rows.shares.iloc[0]) / 1e6
    onb = float(on_b_rows.shares.iloc[0]) / 1e6
    assert abs(ona - onb) > 1, 'On Class A and Class B share counts must differ (B1)'
    put(ws, f'B{r}', adi, '0.000', BLUE); put(ws, f'C{r}', pu_v, '0.000', BLUE); MD['sh']['adidas'] = f'MarketData!$B${r}'; MD['sh']['puma'] = f'MarketData!$C${r}'
    put(ws, f'E{r}', 'adidas: 172,410,737 at 30-Sep-26 (adidas-IR-Q3-2026-factsheet); PUMA: 147,208,900 at 30-Jun-26 exact filing count (puma H1-26 ledger; provider page 147.21m agrees); On: see next rows'); r += 1
    put(ws, f'A{r}', 'On Class A outstanding (m, 30-Sep-26)'); put(ws, f'D{r}', ona, '0.000', BLUE); rA = r; r += 1
    put(ws, f'A{r}', 'On Class B outstanding (m, 30-Sep-26)'); put(ws, f'D{r}', onb, '0.000', BLUE); rB = r; r += 1
    put(ws, f'A{r}', 'Class B economic weight vs Class A (1/10)'); put(ws, f'D{r}', 0.1, '0.00', BLUE); put(ws, f'E{r}', 'on-IR-Q3-2026-MDA p.16 / on-AR-FY2025 Share Capital; D-011'); rW = r; r += 1
    put(ws, f'A{r}', 'On economic share count (m) = A + B x weight'); put(ws, f'D{r}', f'=D{rA}+D{rB}*D{rW}', '0.000'); MD['sh']['on'] = f'MarketData!$D${r}'; MD['onA'] = f'MarketData!$D${rA}'; MD['onB'] = f'MarketData!$D${rB}'; MD['onW'] = f'MarketData!$D${rW}'; r += 2
    # year-end closes and share counts FY2021-25 for target WACC weights (D-038)
    ye = pd.read_csv('data/processed/prices_yearend_2021_2025.csv')
    header(ws, r, ['Year-end close, listing ccy (D-038)', 'FY2021', 'FY2022', 'FY2023', 'FY2024', 'FY2025', 'source']); r += 1
    MD['ye_px'] = {}
    for co in CO:
        put(ws, f'A{r}', f'{co} close on last trading day of year ({LIST_CCY[co]})')
        for i, y in enumerate(YEARS):
            q = ye[(ye.company == co) & (ye.year == y)].iloc[0]
            put(ws, f'{CL(2+i)}{r}', float(q.close), '0.00', BLUE)
        put(ws, f'G{r}', f'data/processed/prices_yearend_2021_2025.csv <- {q.file} (dates {ye[ye.company == co].date.min()} .. {ye[ye.company == co].date.max()})')
        MD['ye_px'][co] = r; r += 1
    header(ws, r, ['Year-end shares outstanding (m; On economic = A + B x weight)', 'FY2021', 'FY2022', 'FY2023', 'FY2024', 'FY2025', 'source (ledger)']); r += 1
    MD['ye_sh'] = {}
    for co in CO:
        if co == 'on':
            rows_on = {}
            for cls in ('a', 'b'):
                put(ws, f'A{r}', f'on Class {cls.upper()} shares outstanding at year-end (m)')
                cites = []
                for i, y in enumerate(YEARS):
                    f_ = fact(co, f'shares_outstanding_period_end_class_{cls}', y)
                    put(ws, f'{CL(2+i)}{r}', f_[0] / 1e6, '0.000', BLUE); cites.append(f'{y}: {f_[2]} p.{f_[3]}')
                put(ws, f'G{r}', '; '.join(cites)); rows_on[cls] = r; r += 1
            put(ws, f'A{r}', 'on economic shares at year-end (m) = A + B x weight (D-011)')
            for i in range(5): put(ws, f'{CL(2+i)}{r}', f'={CL(2+i)}{rows_on["a"]}+{CL(2+i)}{rows_on["b"]}*{MD["onW"].split("!")[1]}', '0.000')
            MD['ye_sh'][co] = r; r += 1
        else:
            put(ws, f'A{r}', f'{co} shares outstanding at year-end (m)')
            cites = []
            for i, y in enumerate(YEARS):
                f_ = fact(co, 'shares_outstanding_period_end', y)
                put(ws, f'{CL(2+i)}{r}', f_[0] / 1e6, '0.000', BLUE); cites.append(f'{y}: {f_[2]} p.{f_[3]}')
            put(ws, f'G{r}', '; '.join(cites)); MD['ye_sh'][co] = r; r += 1
    r += 1
    # FX
    header(ws, r, ['FX: units per 1 EUR (ECB)', 'avg 2021', 'avg 2022', 'avg 2023', 'avg 2024', 'avg 2025', 'spot 24-Nov-26', 'YE 2021', 'YE 2022', 'YE 2023', 'YE 2024', 'YE 2025']); r += 1
    MD['fx'] = {}
    for ccy in ['EUR', 'CHF', 'USD']:
        put(ws, f'A{r}', ccy)
        if ccy == 'EUR':
            for c in range(2, 13): put(ws, f'{CL(c)}{r}', 1, '0.0000', BLUE)
        else:
            f = fx[fx.ccy == ccy].set_index('year')
            for i, y in enumerate(YEARS): put(ws, f'{CL(2+i)}{r}', float(f.loc[y, 'per_eur_avg']), '0.0000', BLUE); put(ws, f'{CL(8+i)}{r}', float(f.loc[y, 'per_eur_yearend']), '0.0000', BLUE)
            put(ws, f'G{r}', float(f.loc[2026, 'per_eur_avg']), '0.0000', BLUE)
        MD['fx'][ccy] = r; r += 1
    put(ws, f'A{r}', 'USD per CHF at spot (= USD/EUR / CHF/EUR)'); put(ws, f'G{r}', f'=G{MD["fx"]["USD"]}/G{MD["fx"]["CHF"]}', '0.0000'); MD['usdchf'] = f'MarketData!$G${r}'; r += 1
    put(ws, f'A{r}', 'source: data/raw/industry/fx-*-ecb-*.csv (ECB SDW EXR, annual averages and last business day of year)'); r += 2
    # macro
    header(ws, r, ['Macro inputs', 'value (%)', 'source_id', 'description']); r += 1
    MD['macro'] = {}
    for item, row in macro.iterrows():
        put(ws, f'A{r}', item); put(ws, f'B{r}', float(row.value), '0.000', BLUE); put(ws, f'C{r}', row.source_id); put(ws, f'D{r}', row.description)
        MD['macro'][item] = f'MarketData!$B${r}'; r += 1
    r += 1
    header(ws, r, ['Guidance / consensus anchors', 'value', 'unit', 'source']); r += 1
    MD['g'] = {}
    for _, row in gd.iterrows():
        put(ws, f'A{r}', f'{row.company}: {row["item"]}'); put(ws, f'B{r}', float(row.value), '#,##0.0', BLUE); put(ws, f'C{r}', row.unit); put(ws, f'D{r}', row.source)
        MD['g'][(row.company, row['item'])] = f'MarketData!$B${r}'; r += 1
    r += 1
    cols = ['peer', 'ticker', 'gaap', 'currency', 'price', 'shares_m', 'debt_m', 'lease_m', 'cash_m', 'nci_m', 'ttm_revenue_m', 'ttm_ebitda_m', 'ttm_net_income_m', 'ni_first_m', 'ni_last_m', 'ni_cagr_years', 'bs_date', 'source_id', 'fund_source_id', 'fx_source_id', 'basis']
    header(ws, r, ['Peer raw data (Yahoo fundamentals-timeseries, local currency m; debt excl. leases)'] + cols[1:]); r += 1
    MD['peer'] = {}
    for _, p in peers.iterrows():
        MD['peer'][p.peer] = r
        for i, cname in enumerate(cols):
            v = p[cname]
            put(ws, f'{CL(1+i)}{r}', v if isinstance(v, str) else float(v), None if isinstance(v, str) else '#,##0.0', None if isinstance(v, str) else BLUE)
        r += 1
    MD['peer_cols'] = {c: CL(1 + i) for i, c in enumerate(cols)}
    ws.column_dimensions['A'].width = 62
    for c in 'BCDEFGHIJKL': ws.column_dimensions[c].width = 14

# ---------------------------------------------------------------- 4.4 Prices + beta
PR = {}
def build_prices():
    ws = S['Prices']
    w = pd.read_csv('data/processed/prices_weekly_2y.csv')
    title(ws, 'Prices - weekly closes (Yahoo chart data, data/processed/prices_weekly_2y.csv) and returns for beta regression (Module 6)')
    header(ws, 4, ['week start', 'ADS.DE', 'PUM.DE', 'ONON', '^GDAXI', '^GSPC', '^SSMI', 'r ADS', 'r PUM', 'r ONON', 'r DAX', 'r S&P', 'r SMI'])
    n = len(w)
    for i, row in w.iterrows():
        r = 5 + i
        put(ws, f'A{r}', row.week_start)
        for j, cname in enumerate(['ADS', 'PUM', 'ONON', 'GDAXI', 'GSPC', 'SSMI']):
            put(ws, f'{CL(2+j)}{r}', float(row[cname]), '#,##0.00', BLUE)
            if i > 0: put(ws, f'{CL(8+j)}{r}', f'={CL(2+j)}{r}/{CL(2+j)}{r-1}-1', '0.00%')
    PR.update(first=6, last=4 + n, n=n)
    f, l = PR['first'], PR['last']
    rng = lambda c: f'Prices!${c}${f}:${c}${l}'
    PR['beta'] = {'adidas': (f'SLOPE({rng("H")},{rng("K")})', f'CORREL({rng("H")},{rng("K")})^2', 'DAX'),
                  'puma': (f'SLOPE({rng("I")},{rng("K")})', f'CORREL({rng("I")},{rng("K")})^2', 'DAX'),
                  'on': (f'SLOPE({rng("J")},{rng("L")})', f'CORREL({rng("J")},{rng("L")})^2', 'S&P 500')}
    PR['beta_alt'] = {'on': f'SLOPE({rng("J")},{rng("M")})'}
    PR['rng'] = rng
    r = 6 + n
    put(ws, f'A{r}', '2y weekly close: low / high', font=BOLD)
    PR['lohi'] = {}
    for j, co in enumerate(CO):
        c = ['B', 'C', 'D'][j]
        put(ws, f'{c}{r}', f'=MIN({c}5:{c}{4+n})', '0.00'); put(ws, f'{c}{r+1}', f'=MAX({c}5:{c}{4+n})', '0.00')
        PR['lohi'][co] = (f'Prices!${c}${r}', f'Prices!${c}${r+1}')
    ws.column_dimensions['A'].width = 14

# ================================================================ 5. ASSUMPTIONS definitions
def define_assumptions():
    G = lambda y: f'g_{y}'; M = lambda y: f'm_{y}'
    # ---- general / checks
    areg('tol', 'Check tolerance (ledger rounding), native m', {'adidas': 1.5, 'puma': 0.6, 'on': 0.35}, 'D-034', 'adidas integers, PUMA/On 1 decimal; sums of up to ~12 rounded items', '0.00')
    areg('days', 'Days per year', 365, 'D-034', '', '0')
    areg('anchor', 'DCF anchor date = latest balance sheet (30-Sep-2026)', dt.date(2026, 9, 30), 'D-029', 'net debt is taken at this date; cash flows from 1-Oct-26', 'dd-mmm-yyyy')
    areg('ye26', 'End of first forecast year', dt.date(2026, 12, 31), 'D-029', '', 'dd-mmm-yyyy')
    areg('stub', 'Stub fraction of 2026E FCFF counted (= years anchor -> 31-Dec-26)', lambda co: f'=({a_all("ye26")}-{a_all("anchor")})/{a_all("days")}', 'D-029', 'formula', '0.000')
    # ---- cost of capital
    areg('rf', 'Risk-free rate (10y government, currency of cash flows)', {'adidas': '=' + MD['macro']['rf_EUR'] + '/100', 'puma': '=' + MD['macro']['rf_EUR'] + '/100', 'on': '=' + MD['macro']['rf_CHF'] + '/100'}, 'D-037 / D-043', 'Bund 3.33% / Bund 3.33% / Swiss 10y 0.53% (CHF cash flows at CHF WACC). SNB October 30 cross-check 0.505%, not a valuation-date print; D-043 supersedes D-023 UST 4.84% and D-028 UST choice for On', '0.00%')
    areg('erp', 'Equity risk premium (mature market)', '=' + MD['macro']['erp_mature'] + '/100', 'D-041', 'Damodaran implied ERP (T12m), start of month Nov-2026, local copy erp-damodaran-ERPbymonth-2026-11.xlsx; supersedes the 4.23% of D-028', '0.00%')
    areg('blume_w', 'Blume weight on raw beta', 0.67, 'D-027', 'adjusted beta = w x raw + (1-w) x 1', '0.00')
    areg('use_blume', 'Use Blume-adjusted beta? (1 = yes, 0 = raw)', 1, 'D-027', '', '0')
    areg('spread', 'Credit spread over risk-free (pre-tax cost of debt)', {'adidas': 0.010, 'puma': 0.0175, 'on': 0.015}, 'D-028', 'judgement: adidas A-/BBB+ type, PUMA BBB-, On has no bank debt (lease-driven); spread added to the Swiss rf for On', '0.00%')
    areg('tax', 'Marginal / normalised tax rate (NOPAT, tax shield)', {'adidas': 0.25, 'puma': 0.27, 'on': 0.20}, 'D-028', 'adidas FY25 ETR 24.3%; PUMA German statutory 27.2%; On between Swiss (~15-20%) and US 21%', '0.0%')
    areg('wacc_floor', 'Minimum WACC - terminal growth spread (sanity floor)', 0.02, 'D-044', 'model sanity threshold, not a value driver: Checks fail if WACC - g is below 2 pp (Gordon TV explodes as the spread -> 0); not anchored to a company figure', '0.0%')
    areg('imp_flag', 'Impairment-test WACC cross-check: flag if gap exceeds (pp)', 0.015, 'D-038', 'flag on CostOfCapital and Summary', '0.0%')
    # ---- forecast drivers (base)
    # D-044 (implements D-039): 2026E-27E from guidance / consensus / stated judgement; 2028E-30E are formulas that glide to explicit anchors.
    gb = {
        'adidas': {2026: lambda co: f'={MD["g"][("adidas","cons_revenue_2026")]}/{rc("adidas","rev","G")}-1', 2027: 0.070},
        'puma': {2026: lambda co: f'={MD["g"][("puma","cons_revenue_2026")]}/{rc("puma","rev","G")}-1', 2027: lambda co: f'={MD["g"][("puma","cons_revenue_2027")]}/{MD["g"][("puma","cons_revenue_2026")]}-1'},
        'on': {2026: lambda co: f'=AVERAGE({MD["g"][("on","guid_revenue_2026_low")]},{MD["g"][("on","guid_revenue_2026_high")]})/{rc("on","rev","G")}-1', 2027: 0.14},
    }
    mb = {
        'adidas': {2026: lambda co: f'=({MD["g"][("adidas","guid_ebit_2026")]}-{MD["g"][("adidas","tariff_refund_Q3_26")]})/{MD["g"][("adidas","cons_revenue_2026")]}', 2027: 0.092},
        'puma': {2026: lambda co: f'=({MD["g"][("puma","guid_ebit_2026_mid")]}+{rc("puma","oneoff","H")})/{MD["g"][("puma","cons_revenue_2026")]}', 2027: lambda co: f'={MD["g"][("puma","cons_ebit_2027")]}/{MD["g"][("puma","cons_revenue_2027")]}'},
        'on': {2026: lambda co: f'={rc("on","ebit_adj","H")}/{rc("on","rev","H")}', 2027: 0.150},
    }
    for y in (2027, 2028, 2029, 2030, 2031):
        areg(f'yr_{y}', f'Calendar year {y} (glide arithmetic)', y, 'D-044', 'structural constant for the glide weights', '0')
    for y in (2028, 2029, 2030):
        areg(f'glm_{y}', f'Margin glide weight {y}E = (year - 2027) / (2030 - 2027)', lambda co, y=y: f'=({a_all("yr_%d" % y)}-{a_all("yr_2027")})/({a_all("yr_2030")}-{a_all("yr_2027")})', 'D-044', 'reaches the margin anchor in 2030E', '0.000')
        areg(f'glg_{y}', f'Growth glide weight {y}E = (year - 2027) / (2031 - 2027)', lambda co, y=y: f'=({a_all("yr_%d" % y)}-{a_all("yr_2027")})/({a_all("yr_2031")}-{a_all("yr_2027")})', 'D-044', 'reaches terminal growth in 2031 (first year after the explicit forecast)', '0.000')
    nf = {'adidas': {2021: 1, 2022: 0, 2023: 0, 2024: 1}, 'puma': {2021: 1, 2022: 1, 2023: 1, 2024: 1}, 'on': {2021: 0, 2022: 1, 2023: 1, 2024: 1}}
    for y in (2021, 2022, 2023, 2024):
        areg(f'nf_{y}', f'Normal-year flag FY{y} (1 = in the normalised margin average)', {c: nf[c][y] for c in CO}, 'D-044', 'adidas FY22-23 excluded (Yeezy unwind / reset, FY22 Yeezy profit undisclosed); On FY21 excluded (IPO year, margin -18.5%, pre-scale); PUMA FY21-24 all included (D-039)', '0')
    ycol = {2021: 'C', 2022: 'D', 2023: 'E', 2024: 'F'}
    areg('m_hist', 'FY21-24 normalised recast EBIT margin average (downside sensitivity)', lambda co: '=(' + '+'.join(f'{a("nf_%d" % y, co)}*{rc(co,"ebit_adj",ycol[y])}/{rc(co,"rev",ycol[y])}' for y in ycol) + ')/(' + '+'.join(a("nf_%d" % y, co) for y in ycol) + ')', 'D-046 (D-044)', 'Recast FY21-24; flagged years above. PUMA uses this as its reset anchor; adidas and On show it as downside context.', '0.0%')
    areg('m_target_ebitda', 'Published medium-term adjusted EBITDA margin target (lower bound)', {'adidas': 'NOT FOUND', 'puma': 'NOT FOUND', 'on': 0.22}, 'D-046', 'On: 22%+ in FY2029 [on-IR-investor-day-2026, PDF p.143]. adidas/PUMA: no numeric adjusted EBITDA target in the reviewed sources.', '0.0%')
    areg('m_da_2025', 'FY2025 D&A / sales for EBITDA-to-EBIT target conversion', {'adidas': 'n/a', 'puma': 'n/a', 'on': lambda co: f'={rc(co,"da","G")}/{rc(co,"rev","G")}'}, 'D-046', 'On: D&A CHF 127.4m [on-AR-FY2025, p.F-7/pdf163] / sales CHF 3,014.0m [on-AR-FY2025, p.F-4/pdf160]; Recast FY2025.', '0.0%')
    areg('m_anchor', 'Adjusted EBIT margin anchor (2030E), D-046 source order', {'adidas': lambda co: f'={rc(co,"ebit_adj","G")}/{rc(co,"rev","G")}', 'puma': lambda co: f'={a("m_hist",co)}', 'on': lambda co: f'={a("m_target_ebitda",co)}-{a("m_da_2025",co)}'}, 'D-046', 'adidas: FY2025 recast EBIT / sales [adidas-AR-FY2025, p.311]; On: 22%+ FY2029 adjusted EBITDA less FY2025 D&A/sales; PUMA: pre-reset FY21-24 average. See source row.', '0.0%')
    areg('m_anchor_source', 'Margin anchor source and fallback rule', {'adidas': 'Rule 2: FY2025 recast [adidas-AR-FY2025, p.311]; numeric target NOT FOUND [adidas-AR-FY2024, PDF p.392; adidas-AR-FY2025, PDF p.342; adidas-IR-Q3-2026-release, n.p.]', 'puma': 'Rule 3: pre-reset FY2021-24 recast [puma-AR-FY2021 p.218; FY2022 p.255; FY2023 p.277; FY2025 p.233 restated FY2024]; numeric target NOT FOUND [puma-AR-FY2025, PDF p.271; puma-IR-Q3-2026-release, n.p.]', 'on': 'Rule 1: FY2029 adjusted EBITDA 22%+ [on-IR-investor-day-2026, PDF p.143] minus FY2025 D&A/sales [on-AR-FY2025, p.F-7/pdf163 and p.F-4/pdf160]'}, 'D-046', 'Qualitative adidas and PUMA ambitions are disclosed in the cited reports but not turned into invented point estimates.', None)
    areg('anchor_step', 'Anchor sensitivity: +/- margin shift on the anchor (pp)', 0.01, 'D-039', 'AnchorSens sheet; value per share at anchor -1pp / +1pp', '0.0%')
    for y in FYR:
        if y <= 2027:
            areg(G(y), f'Revenue growth {y}E (base)', {c: gb[c][y] for c in CO}, 'D-044 (D-030)', '2026E guidance / consensus formula; 2027E: PUMA consensus formula, adidas 7.0% and On 14.0% = stated analyst judgement (adidas: high-single-digit 2026 guide fading, On: 2026 guide midpoint growth fading; no consensus available)')
        else:
            areg(G(y), f'Revenue growth {y}E (base) = glide from 2027E to terminal growth', lambda co, y=y: f'={a(G(2027), co)}+({a("g_term", co)}-{a(G(2027), co)})*{a_all("glg_%d" % y)}', 'D-044 (D-039)', 'anchor = terminal growth (reached in 2031); formula')
    for y in FYR:
        if y <= 2027:
            areg(M(y), f'Adjusted EBIT margin {y}E (base)', {c: mb[c][y] for c in CO}, 'D-044 (D-030)', '2026E guidance / 9M run-rate ex refunds and one-offs (formula); 2027E: PUMA consensus formula, adidas 9.2% and On 15.0% = stated analyst judgement')
        else:
            areg(M(y), f'Adjusted EBIT margin {y}E (base) = glide from 2027E to anchor', lambda co, y=y: f'={a(M(2027), co)}+({a("m_anchor", co)}-{a(M(2027), co)})*{a_all("glm_%d" % y)}', 'D-044 (D-039)', 'anchor = m_anchor (2030E); formula')
    def avg3(key, sgn=''):
        return lambda co: f'=AVERAGE({rc(co,key,"E")}/{rc(co,"rev","E")},{rc(co,key,"F")}/{rc(co,"rev","F")},{rc(co,key,"G")}/{rc(co,"rev","G")})'
    areg('da_pct', 'D&A % revenue (avg FY23-25 actual)', avg3('da'), 'D-029', 'formula on Recast')
    areg('capex_pct', 'Capex % revenue (avg FY23-25 actual)', avg3('capex'), 'D-029', 'formula on Recast')
    areg('lease_pct', 'Lease principal % revenue = RoU reinvestment proxy (avg FY23-25)', avg3('lease_pay'), 'D-024', 'IFRS 16 as debt: lease principal proxies new RoU assets so FCFF is not inflated')
    areg('lease_cash_pct', 'Lease cash cost (principal + interest) % revenue (avg FY23-25)', lambda co: f'=AVERAGE(({rc(co,"lease_pay","E")}+{rc(co,"lease_int","E")})/{rc(co,"rev","E")},({rc(co,"lease_pay","F")}+{rc(co,"lease_int","F")})/{rc(co,"rev","F")},({rc(co,"lease_pay","G")}+{rc(co,"lease_int","G")})/{rc(co,"rev","G")})', 'D-024', 'for EBITDA after leases at exit year')
    areg('nwc_pct', 'Trade working capital % revenue (FY25 level held)', lambda co: f'={rc(co,"nwc","G")}/{rc(co,"rev","G")}', 'D-029', 'ΔNWC = % × Δrevenue')
    areg('g_term', 'Terminal growth rate (nominal, cash-flow currency: adidas/PUMA EUR, On CHF)', {'adidas': 0.02, 'puma': 0.02, 'on': 0.01}, 'D-043 (adidas/PUMA: D-029)', 'EUR 2.0% = ECB price-stability aim, below Bund 3.33%. On CHF 1.0%: between the Swiss CPI mean of last 10y (0.61%) and last 5y (1.18%), MarketData macro rows; CHF nominal growth is lower than EUR/USD', '0.0%')
    areg('g_term_usd', 'On USD-basis sensitivity only: terminal growth (old D-028 value)', 0.02, 'D-043', 'memo for the USD-basis sensitivity row; not used in the base valuation', '0.0%')
    areg('ronic', 'Return on new invested capital in terminal value = average ROIC FY22-25 (own history)', lambda co: f'=Ratios!$H${RR[(co, "roic")]}', 'D-044 (D-039)', 'anchor = company average ROIC FY22-25 (Ratios, NOPAT / avg invested capital); reinvestment rate = g / RONIC (value-driver formula)', '0.0%')
    areg('exit_factor', 'Exit EV/EBITDA multiple = peer median x factor', 1.0, 'D-029', 'peer median from Relative', '0.00')
    areg('exit_range', 'Exit multiple range for football field (+/-)', 0.2, 'D-029', '', '0%')
    areg('w_gordon', 'Weight of Gordon growth TV in blended DCF (rest = exit multiple)', 0.5, 'D-029', '', '0%')
    # ---- scenarios
    for sc, dg, dm, dgt, p in [('bear', -0.025, -0.020, -0.005, 0.25), ('base', 0, 0, 0, 0.50), ('bull', 0.020, 0.020, 0.005, 0.25)]:
        areg(f'dg_{sc}', f'Scenario {sc}: revenue growth delta (pp, 2027E+)', dg, 'D-030', '', '0.0%')
        areg(f'dm_{sc}', f'Scenario {sc}: adj. EBIT margin delta (pp, 2027E+)', dm, 'D-030', '', '0.0%')
        areg(f'dgt_{sc}', f'Scenario {sc}: terminal growth delta (pp)', dgt, 'D-030', '', '0.0%')
        areg(f'p_{sc}', f'Scenario {sc}: probability', p, 'D-030', 'sum must be 100% (Checks)', '0%')
    # ---- sensitivity / reverse
    areg('step_w', 'Sensitivity step: WACC (pp)', 0.005, 'D-032', '', '0.0%')
    areg('step_g', 'Sensitivity step: terminal growth (pp)', 0.005, 'D-032', '', '0.0%')
    areg('step_m', 'Sensitivity step: margin shift (pp)', 0.01, 'D-032', '', '0.0%')
    areg('step_rev', 'Reverse DCF: growth-shift grid step (pp)', 0.005, 'D-032', '', '0.0%')
    # ---- valuation blend / recommendation
    areg('w_dcf', 'Weight of probability-weighted DCF in final value', 0.7, 'D-033', 'rest = relative valuation', '0%')
    areg('buy', 'Buy if upside >=', 0.15, 'D-033', '', '0%')
    areg('sell', 'Sell if upside <=', -0.15, 'D-033', '', '0%')
    areg('capitalise', 'Capitalise sponsorship commitments in EV bridge? (1 = yes, 0 = no)', 0, 'D-025', 'default no: executory contracts; memo shown on Recast / Summary', '0')
    areg('commit_pv', 'PV factor applied to undiscounted commitments if capitalised', 0.75, 'D-044', 'judgement, no maturity schedule in the ledger to derive it; only used if the switch = 1 (base: 0, so it does not affect any value); switch-on effect visible by setting the switch', '0.00')
    areg('pe_floor', 'PEG: minimum growth (%) for a meaningful PEG', 0.0, 'D-031', 'PEG shown as n.m. if growth <= this', '0.0%')

def write_assumptions():
    ws = S['Assumptions']
    title(ws, 'Assumptions - every input the valuation uses; each row cites a D-NNN in memory/DECISIONS.md',
          'Blue = typed input (judgement or processed data); black = formula. Columns C-E per company; global rows repeat the value.')
    header(ws, 4, ['key', 'assumption', 'adidas', 'PUMA', 'On', 'D-ref', 'note'])
    for key, label, vals, dref, note, fmt in AROWS:
        r = AS[key]
        put(ws, f'A{r}', key); put(ws, f'B{r}', label)
        for i, co in enumerate(CO):
            col = CL(3 + i)
            if isinstance(vals, dict): v = vals[co]
            else: v = vals
            if callable(v): v = v(co)
            if not isinstance(vals, dict) and i > 0 and not callable(vals):
                put(ws, f'{col}{r}', f'=$C{r}', fmt)
                continue
            is_f = isinstance(v, str) and v.startswith('=')
            put(ws, f'{col}{r}', v, fmt, None if is_f else BLUE, None if is_f else INP)
        put(ws, f'F{r}', dref); put(ws, f'G{r}', note)
    ws.column_dimensions['A'].width = 14; ws.column_dimensions['B'].width = 70
    for c in 'CDE': ws.column_dimensions[c].width = 14
    ws.column_dimensions['G'].width = 80; ws.freeze_panes = 'C5'

# ================================================================ 6. RATIOS
RR = {}
RATIO_DEFS = []   # (key, label, fn(co,col,prevcol,y)->formula or None, fmt, group, first_year)
def rdef(key, label, fn, fmt, group, y0=2021): RATIO_DEFS.append((key, label, fn, fmt, group, y0))

def define_ratios():
    R = lambda co, k, c: rc(co, k, c)
    avg = lambda co, k, c, p: f'AVERAGE({R(co,k,c)},{R(co,k,p)})'
    rdef('rev_g', 'Revenue growth y/y', lambda co, c, p, y: f'={R(co,"rev",c)}/{R(co,"rev",p)}-1', PCT, 'Growth', 2022)
    rdef('ebit_g', 'Adjusted EBIT growth y/y', lambda co, c, p, y: f'=IF({R(co,"ebit_adj",p)}<=0,"n.m.",{R(co,"ebit_adj",c)}/{R(co,"ebit_adj",p)}-1)', PCT, 'Growth', 2022)
    rdef('ni_g', 'Net income growth y/y', lambda co, c, p, y: f'=IF({R(co,"ni",p)}<=0,"n.m.",{R(co,"ni",c)}/{R(co,"ni",p)}-1)', PCT, 'Growth', 2022)
    rdef('cc_g', 'Currency-adjusted sales growth (company, non-IFRS; PUMA only in ledger)', lambda co, c, p, y: (f'={inref(co,"cc_growth",c)}/100' if (co, 'cc_growth') in INR else None), PCT, 'Growth')
    rdef('gm', 'Gross margin', lambda co, c, p, y: f'={R(co,"gp",c)}/{R(co,"rev",c)}', PCT, 'Margins')
    rdef('ebitda_m', 'Adjusted EBITDA margin (IFRS 16)', lambda co, c, p, y: f'={R(co,"ebitda_adj",c)}/{R(co,"rev",c)}', PCT, 'Margins')
    rdef('ebit_m', 'EBIT margin (reported)', lambda co, c, p, y: f'={R(co,"ebit",c)}/{R(co,"rev",c)}', PCT, 'Margins')
    rdef('ebit_adj_m', 'Adjusted EBIT margin (recast)', lambda co, c, p, y: f'={R(co,"ebit_adj",c)}/{R(co,"rev",c)}', PCT, 'Margins')
    rdef('net_m', 'Net margin (NI / revenue)', lambda co, c, p, y: f'={R(co,"ni",c)}/{R(co,"rev",c)}', PCT, 'Margins')
    rdef('mkt_pct', 'Marketing / demand creation % sales', lambda co, c, p, y: (f'={R(co,"marketing",c)}/{R(co,"rev",c)}' if co != 'puma' else None), PCT, 'KPIs (sportswear)')
    rdef('dtc_share', 'DTC share of revenue', lambda co, c, p, y: (f'={R(co,"dtc",c)}/100' if (co == 'adidas' and y <= 2023) else f'={R(co,"dtc",c)}/{R(co,"rev",c)}'), PCT, 'KPIs (sportswear)')
    rdef('fw_share', 'Footwear share of revenue', lambda co, c, p, y: f'={R(co,"footwear",c)}/{R(co,"rev",c)}', PCT, 'KPIs (sportswear)')
    rdef('commit_ebitda', 'Sponsorship commitments / adj. EBITDA (x)', lambda co, c, p, y: f'=IF({R(co,"commit",c)}=0,"n/a",{R(co,"commit",c)}/{R(co,"ebitda_adj",c)})', MULT, 'KPIs (sportswear)')
    rdef('npm', 'DuPont-3: net profit margin (NI / revenue)', lambda co, c, p, y: f'={R(co,"ni",c)}/{R(co,"rev",c)}', PCT, 'DuPont', 2022)
    rdef('at', 'DuPont-3: asset turnover (revenue / avg assets)', lambda co, c, p, y: f'={R(co,"rev",c)}/{avg(co,"ta",c,p)}', '0.00"x"', 'DuPont', 2022)
    rdef('em', 'DuPont-3: equity multiplier (avg assets / avg equity)', lambda co, c, p, y: f'={avg(co,"ta",c,p)}/{avg(co,"te",c,p)}', '0.00"x"', 'DuPont', 2022)
    rdef('roe3', 'ROE (3-step product)', lambda co, c, p, y: f'={RR_ref(co,"npm",c)}*{RR_ref(co,"at",c)}*{RR_ref(co,"em",c)}', PCT, 'DuPont', 2022)
    rdef('tb', 'DuPont-5: tax burden (NI / PBT)', lambda co, c, p, y: f'={R(co,"ni",c)}/{R(co,"pretax",c)}', '0.00', 'DuPont', 2022)
    rdef('ib', 'DuPont-5: interest burden (PBT / EBIT)', lambda co, c, p, y: f'={R(co,"pretax",c)}/{R(co,"ebit",c)}', '0.00', 'DuPont', 2022)
    rdef('om', 'DuPont-5: operating margin (EBIT / revenue)', lambda co, c, p, y: f'={R(co,"ebit",c)}/{R(co,"rev",c)}', PCT, 'DuPont', 2022)
    rdef('roe5', 'ROE (5-step product)', lambda co, c, p, y: f'={RR_ref(co,"tb",c)}*{RR_ref(co,"ib",c)}*{RR_ref(co,"om",c)}*{RR_ref(co,"at",c)}*{RR_ref(co,"em",c)}', PCT, 'DuPont', 2022)
    rdef('roe', 'ROE (NI / avg equity) - tie-out', lambda co, c, p, y: f'={R(co,"ni",c)}/{avg(co,"te",c,p)}', PCT, 'Returns', 2022)
    rdef('roa', 'ROA (NI / avg assets)', lambda co, c, p, y: f'={R(co,"ni",c)}/{avg(co,"ta",c,p)}', PCT, 'Returns', 2022)
    rdef('nopat', 'NOPAT = adj. EBIT x (1 - normalised tax)', lambda co, c, p, y: f'={R(co,"ebit_adj",c)}*(1-{a("tax",co)})', NUM1, 'Returns')
    rdef('roic', 'ROIC (NOPAT / avg invested capital)', lambda co, c, p, y: f'={RR_ref(co,"nopat",c)}/{avg(co,"ic",c,p)}', PCT, 'Returns', 2022)
    rdef('roce', 'ROCE (EBIT / (total assets - current liabilities))', lambda co, c, p, y: f'={R(co,"ebit",c)}/({R(co,"ta",c)}-{R(co,"tcl",c)})', PCT, 'Returns')
    rdef('inv_t', 'Inventory turnover (COGS / avg inventory)', lambda co, c, p, y: f'={R(co,"cogs",c)}/{avg(co,"inv",c,p)}', '0.0"x"', 'Turnover', 2022)
    rdef('rec_t', 'Receivables turnover (revenue / avg receivables)', lambda co, c, p, y: f'={R(co,"rev",c)}/{avg(co,"recv",c,p)}', '0.0"x"', 'Turnover', 2022)
    rdef('pay_t', 'Payables turnover (COGS / avg payables)', lambda co, c, p, y: f'={R(co,"cogs",c)}/{avg(co,"pay",c,p)}', '0.0"x"', 'Turnover', 2022)
    rdef('fa_t', 'Fixed-asset turnover (revenue / PP&E + RoU)', lambda co, c, p, y: f'={R(co,"rev",c)}/({R(co,"ppe",c)}+{R(co,"rou",c)})', '0.0"x"', 'Turnover')
    rdef('dio', 'DIO (inventory / COGS x days; year-end)', lambda co, c, p, y: f'={R(co,"inv",c)}/{R(co,"cogs",c)}*{a("days",co)}', DAY, 'Working capital')
    rdef('dso', 'DSO (receivables / revenue x days)', lambda co, c, p, y: f'={R(co,"recv",c)}/{R(co,"rev",c)}*{a("days",co)}', DAY, 'Working capital')
    rdef('dpo', 'DPO (payables / COGS x days)', lambda co, c, p, y: f'={R(co,"pay",c)}/{R(co,"cogs",c)}*{a("days",co)}', DAY, 'Working capital')
    rdef('ccc', 'Cash conversion cycle = DIO + DSO - DPO', lambda co, c, p, y: f'={RR_ref(co,"dio",c)}+{RR_ref(co,"dso",c)}-{RR_ref(co,"dpo",c)}', DAY, 'Working capital')
    rdef('nd_ebitda', 'Net debt excl. leases / adj. EBITDA', lambda co, c, p, y: f'=IF({R(co,"ebitda_adj",c)}<=0,"n.m.",{R(co,"nd_ex",c)}/{R(co,"ebitda_adj",c)})', MULT, 'Leverage & coverage')
    rdef('ndl_ebitda', 'Net debt incl. leases / adj. EBITDA', lambda co, c, p, y: f'=IF({R(co,"ebitda_adj",c)}<=0,"n.m.",{R(co,"nd_in",c)}/{R(co,"ebitda_adj",c)})', MULT, 'Leverage & coverage')
    rdef('de', 'Debt incl. leases / equity', lambda co, c, p, y: f'=({R(co,"debt",c)}+{R(co,"leases",c)})/{R(co,"te",c)}', '0.00"x"', 'Leverage & coverage')
    rdef('eq_ratio', 'Equity ratio (equity / total assets)', lambda co, c, p, y: f'={R(co,"te",c)}/{R(co,"ta",c)}', PCT, 'Leverage & coverage')
    rdef('cov', 'Interest cover (adj. EBIT / financial expenses)', lambda co, c, p, y: f'=IF({R(co,"fin_exp",c)}=0,"n/a",{R(co,"ebit_adj",c)}/{R(co,"fin_exp",c)})', MULT, 'Leverage & coverage')
    rdef('cur', 'Current ratio', lambda co, c, p, y: f'={R(co,"tca",c)}/{R(co,"tcl",c)}', '0.00"x"', 'Leverage & coverage')
    rdef('quick', 'Quick ratio ((CA - inventories) / CL)', lambda co, c, p, y: f'=({R(co,"tca",c)}-{R(co,"inv",c)})/{R(co,"tcl",c)}', '0.00"x"', 'Leverage & coverage')
    rdef('cfo_ni', 'CFO / net income', lambda co, c, p, y: f'=IF({R(co,"ni",c)}<=0,"n.m.",{R(co,"cfo",c)}/{R(co,"ni",c)})', '0.00"x"', 'Cash flow')
    rdef('cfo_rev', 'CFO / revenue', lambda co, c, p, y: f'={R(co,"cfo",c)}/{R(co,"rev",c)}', PCT, 'Cash flow')
    rdef('fcf_rev', 'FCF after leases / revenue', lambda co, c, p, y: f'={R(co,"fcf",c)}/{R(co,"rev",c)}', PCT, 'Cash flow')
    rdef('capex_rev', 'Capex / revenue', lambda co, c, p, y: f'={R(co,"capex",c)}/{R(co,"rev",c)}', PCT, 'Cash flow')
    rdef('capex_da', 'Capex / D&A', lambda co, c, p, y: f'={R(co,"capex",c)}/{R(co,"da",c)}', '0.00"x"', 'Cash flow')
    rdef('payout', '(Dividends + buybacks) / FCF after leases', lambda co, c, p, y: f'=IF({R(co,"fcf",c)}<=0,"n.m.",({R(co,"div",c)}+{R(co,"bb",c)})/{R(co,"fcf",c)})', PCT, 'Cash flow')
    rdef('eva', 'EVA = NOPAT - WACC x opening invested capital', lambda co, c, p, y: f'={RR_ref(co,"nopat",c)}-CostOfCapital!${ACOL[co]}${COC["wacc"]}*{R(co,"ic",p)}', NUM1, 'Value added', 2022)
    rdef('cva', 'CVA = FCFF proxy - WACC x opening invested capital', lambda co, c, p, y: f'=({R(co,"cfo",c)}+{R(co,"int_paid",c)}*(1-{a("tax",co)})-{R(co,"capex",c)}-{R(co,"lease_pay",c)})-CostOfCapital!${ACOL[co]}${COC["wacc"]}*{R(co,"ic",p)}', NUM1, 'Value added', 2022)

COC = {}   # CostOfCapital rows
def RR_ref(co, key, col): return f'{col}{RR[(co, key)]}'

def build_ratios():
    ws = S['Ratios']
    title(ws, 'Ratios - Module 5 (native currency; ratios are unit-free). Observation / suggestion / limitation per group on Notes sheet.',
          'EVA/CVA use the WACC from CostOfCapital as a constant (D-029); CVA = after-tax FCFF proxy minus capital charge (D-029). H = CAGR FY21-25 where meaningful.')
    header(ws, 4, ['ratio', 'group', 'FY2021', 'FY2022', 'FY2023', 'FY2024', 'FY2025', 'CAGR / avg 21-25'])
    r = 5
    for co in CO:
        put(ws, f'A{r}', f'{NAME[co]}', font=BOLD, fill=SUB)
        for c in range(2, 9): ws.cell(r, c).fill = SUB
        r += 1
        for d in RATIO_DEFS:
            RR[(co, d[0])] = r; r += 1
        r += 1
    for co in CO:
        for key, label, fn, fmt, group, y0 in RATIO_DEFS:
            row = RR[(co, key)]
            put(ws, f'A{row}', label); put(ws, f'B{row}', group)
            for y in YEARS:
                if y < y0: continue
                c = YC[y]; p = YC.get(y - 1)
                f = fn(co, c, p, y)
                if f is None: put(ws, f'{c}{row}', 'n/a'); continue
                put(ws, f'{c}{row}', f, fmt)
            if key in ('rev',):
                pass
        # CAGR column
        rr = RR[(co, 'rev_g')]
        put(ws, f'H{rr}', f'=({rc(co,"rev","G")}/{rc(co,"rev","C")})^(1/4)-1', PCT)
        for key in ['ebit_adj_m', 'gm', 'roic', 'ccc', 'dio']:
            row = RR[(co, key)]
            first = 'C' if key in ('ebit_adj_m', 'gm', 'ccc', 'dio') else 'D'
            put(ws, f'H{row}', f'=AVERAGE({first}{row}:G{row})', RATIO_DEFS[[d[0] for d in RATIO_DEFS].index(key)][3])
    ws.column_dimensions['A'].width = 62; ws.column_dimensions['B'].width = 18
    for c in 'CDEFGH': ws.column_dimensions[c].width = 12
    ws.freeze_panes = 'C5'

# ================================================================ 7. EUR comparison
CMP = {}
def build_compare():
    ws = S['Compare_EUR']
    title(ws, 'Compare_EUR - cross-company view in EUR m (D-003, D-035): P&L / CF at ECB annual-average rate, balance sheet at year-end rate',
          'EUR = native / (currency per EUR). On is CHF. Indexed revenue uses the EUR series and the native series so FX effects are visible.')
    header(ws, 4, ['line', 'company', 'FY2021', 'FY2022', 'FY2023', 'FY2024', 'FY2025'])
    r = 5
    lines = [('rev', 'Revenue', 'avg'), ('ebitda_adj', 'Adjusted EBITDA', 'avg'), ('ebit_adj', 'Adjusted EBIT', 'avg'), ('ni', 'Net income', 'avg'),
             ('cfo', 'CFO', 'avg'), ('fcf', 'FCF after leases', 'avg'), ('nd_in', 'Net debt incl. leases', 'ye'), ('te', 'Total equity', 'ye')]
    for key, label, kind in lines:
        for co in CO:
            CMP[(key, co)] = r
            put(ws, f'A{r}', f'{label} (EUR m)'); put(ws, f'B{r}', co)
            fr = MD['fx'][CCY[co]]
            for i, y in enumerate(YEARS):
                fxc = CL(2 + i) if kind == 'avg' else CL(8 + i)
                put(ws, f'{CL(3+i)}{r}', f'={rc(co,key,YC[y])}/MarketData!${fxc}${fr}', NUM)
            r += 1
        r += 1
    for co in CO:
        CMP[('idx_eur', co)] = r
        put(ws, f'A{r}', 'Revenue index EUR (2021 = 100)'); put(ws, f'B{r}', co)
        for i in range(5): put(ws, f'{CL(3+i)}{r}', f'={CL(3+i)}{CMP[("rev",co)]}/$C{CMP[("rev",co)]}*100', '0.0')
        r += 1
    for co in CO:
        CMP[('idx_nat', co)] = r
        put(ws, f'A{r}', 'Revenue index native currency (2021 = 100)'); put(ws, f'B{r}', co)
        for i, y in enumerate(YEARS): put(ws, f'{CL(3+i)}{r}', f'={rc(co,"rev",YC[y])}/{rc(co,"rev","C")}*100', '0.0')
        r += 1
    r += 1
    header(ws, r, ['Market value (24-Nov-26)', 'company', 'market cap (listing ccy m)', 'market cap (EUR m)', 'EV excl. leases (EUR m)', 'EV incl. leases (EUR m)']); r += 1
    for co in CO:
        CMP[('mcap', co)] = r
        put(ws, f'A{r}', 'Market capitalisation'); put(ws, f'B{r}', co)
        put(ws, f'C{r}', f'={MD["price"][co]}*{MD["sh"][co]}', NUM)
        lc = LIST_CCY[co]
        put(ws, f'D{r}', f'=C{r}/MarketData!$G${MD["fx"][lc]}', NUM)
        fxn = MD['fx'][CCY[co]]
        put(ws, f'E{r}', f'=D{r}+{rc(co,"nd_ex",LAT)}/MarketData!$G${fxn}+{rc(co,"pens",LAT)}/MarketData!$G${fxn}+{rc(co,"nci_eq",LAT)}/MarketData!$G${fxn}', NUM)
        put(ws, f'F{r}', f'=E{r}+{rc(co,"leases",LAT)}/MarketData!$G${fxn}', NUM)
        r += 1
    ws.column_dimensions['A'].width = 44
    for c in 'CDEFG': ws.column_dimensions[c].width = 16

# ================================================================ 8. COST OF CAPITAL
def build_coc():
    ws = S['CostOfCapital']
    title(ws, 'CostOfCapital - Module 6. WACC per company in its own cash-flow currency (adidas, PUMA: EUR; On: CHF, D-037).',
          'Beta by regression (2y weekly, Prices sheet) against DAX (German stocks) / S&P 500 (On), Blume-adjusted (D-027). Weights = TARGET structure: average FY21-25 year-end market D/(D+E) (D-038). ERP: Damodaran Nov-2026 (D-041).')
    header(ws, 4, ['item', 'unit', 'adidas', 'PUMA', 'On', 'basis / source'])
    rows = [
        ('idx', 'Regression index', None, lambda co: PR['beta'][co][2], None, 'D-027'),
        ('nobs', 'Observations (weekly returns)', None, lambda co: PR['n'] - 1, '0', ''),
        ('beta_raw', 'Raw beta (SLOPE of stock on index weekly returns)', 'x', lambda co: '=' + PR['beta'][co][0], '0.00', 'Prices sheet'),
        ('r2', 'R-squared', '', lambda co: '=' + PR['beta'][co][1], '0.00', 'Prices sheet'),
        ('beta_adj', 'Blume-adjusted beta = w x raw + (1-w)', 'x', lambda co: f'={a("blume_w",co)}*{{c}}{{beta_raw}}+(1-{a("blume_w",co)})', '0.00', 'D-027'),
        ('beta', 'Beta used', 'x', lambda co: f'=IF({a("use_blume",co)}=1,{{c}}{{beta_adj}},{{c}}{{beta_raw}})', '0.00', 'Assumptions use_blume'),
        ('rf', 'Risk-free rate (10y govt, currency of cash flows)', '%', lambda co: f'={a("rf",co)}', '0.00%', 'Bund (adidas, PUMA) / Swiss Confederation 10y (On, CHF basis, D-037)'),
        ('erp', 'Equity risk premium', '%', lambda co: f'={a("erp",co)}', '0.00%', 'Damodaran implied ERP, Nov-2026 (D-041)'),
        ('ke', 'Cost of equity = rf + beta x ERP', '%', lambda co: '={c}{rf}+{c}{beta}*{c}{erp}', '0.00%', 'CAPM'),
        ('spread', 'Credit spread', '%', lambda co: f'={a("spread",co)}', '0.00%', 'D-028'),
        ('kd', 'Pre-tax cost of debt = rf + spread', '%', lambda co: '={c}{rf}+{c}{spread}', '0.00%', ''),
        ('tax', 'Tax rate', '%', lambda co: f'={a("tax",co)}', '0.0%', ''),
        ('kd_at', 'After-tax cost of debt', '%', lambda co: '={c}{kd}*(1-{c}{tax})', '0.00%', ''),
        ('kd_chk', 'Cross-check: FY25 interest paid / avg FY24-25 (debt + leases)', '%', lambda co: f'={rc(co,"int_paid","G")}/AVERAGE({rc(co,"debt","F")}+{rc(co,"leases","F")},{rc(co,"debt","G")}+{rc(co,"leases","G")})', '0.00%', 'ledger (interest paid incl. lease interest)'),
        ('price', 'Share price, listing currency (24-Nov-26)', 'ccy', lambda co: f'={MD["price"][co]}', '0.00', 'D-010'),
        ('shares', 'Shares for market cap (m; On = A + B/10)', 'm', lambda co: f'={MD["sh"][co]}', '0.000', 'D-011'),
        ('fxlc', 'Cash-flow ccy per 1 unit of listing ccy (On: CHF per USD)', 'x', lambda co: ('=MarketData!$G$%d/MarketData!$G$%d' % (MD['fx']['CHF'], MD['fx']['USD'])) if co == 'on' else '=MarketData!$G$%d/MarketData!$G$%d' % (MD['fx']['EUR'], MD['fx']['EUR']), '0.0000', 'ECB spot 24-Nov-26'),
        ('mcap', 'Spot market capitalisation (cash-flow currency m) - memo, not used for weights', 'm', lambda co: '={c}{price}*{c}{shares}*{c}{fxlc}', NUM, 'D-038: spot weights reflect the current (trough) price'),
        ('dbt', 'Debt = financial debt + leases (30-Sep-26, book) - memo', 'm', lambda co: f'={rc(co,"debt",LAT)}+{rc(co,"leases",LAT)}', NUM, 'Recast H'),
        ('wd_spot', 'Memo: spot weight of debt D/(D+E) (NOT used)', '%', lambda co: '={c}{dbt}/({c}{mcap}+{c}{dbt})', PCT, 'old D-028 basis; kept for comparison'),
        ('we', 'Weight of equity E/(D+E) = 1 - target debt weight', '%', lambda co: '=1-{c}{wd_t}', PCT, 'D-038 target = average FY21-25 year-end market weights (block below)'),
        ('wd', 'Weight of debt (target)', '%', lambda co: '={c}{wd_t}', PCT, 'D-038'),
        ('wacc', 'WACC = We x Ke + Wd x Kd(1-t)', '%', lambda co: '={c}{we}*{c}{ke}+{c}{wd}*{c}{kd_at}', '0.00%', ''),
    ]
    r = 5
    for key, *_ in rows: COC[key] = r; r += 1
    tb0 = r + 1                               # target-weight block starts here; first row = the average (wd_t)
    COC['wd_t'] = tb0 + 1
    for key, label, unit, fn, fmt, src in rows:
        row = COC[key]
        put(ws, f'A{row}', label); put(ws, f'B{row}', unit)
        for i, co in enumerate(CO):
            c = CL(3 + i)
            v = fn(co)
            if isinstance(v, str):
                v = v.format(c=c, **COC) if '{' in v else v
            put(ws, f'{c}{row}', v, fmt)
        put(ws, f'F{row}', src)
    # ---- target capital structure block (D-038)
    header(ws, tb0, ['Target weights (D-038): year-end market values, cash-flow currency m', 'unit', 'adidas', 'PUMA', 'On', 'basis / source'])
    r = tb0 + 1
    put(ws, f'A{r}', 'Target debt weight = average of the five year-end D/(D+E)', font=BOLD); put(ws, f'B{r}', '%')
    yrow = {}
    nxt = r + 1
    for y in YEARS:
        yrow[y] = dict(px=nxt, mc=nxt + 1, nd=nxt + 2, wd=nxt + 3); nxt += 4
    for i, co in enumerate(CO):
        c = CL(3 + i)
        put(ws, f'{c}{r}', f'=AVERAGE({",".join(c + str(yrow[y]["wd"]) for y in YEARS)})', PCT)
    put(ws, f'F{r}', 'D = max(0, net debt incl. leases per D-019): On is in net cash so its debt weight is floored at 0 (negative debt is not a financing weight)')
    for k, y in enumerate(YEARS):
        ye_col = CL(2 + k); fxcol = CL(8 + k)
        q = yrow[y]
        put(ws, f'A{q["px"]}', f'FY{y} year-end close in cash-flow currency'); put(ws, f'B{q["px"]}', 'ccy')
        put(ws, f'A{q["mc"]}', f'FY{y} year-end market cap (m)'); put(ws, f'B{q["mc"]}', 'm')
        put(ws, f'A{q["nd"]}', f'FY{y} debt = max(0, net debt incl. leases) (m)'); put(ws, f'B{q["nd"]}', 'm')
        put(ws, f'A{q["wd"]}', f'FY{y} year-end D/(D+E)'); put(ws, f'B{q["wd"]}', '%')
        for i, co in enumerate(CO):
            c = CL(3 + i)
            fxf = f'*MarketData!${fxcol}${MD["fx"]["CHF"]}/MarketData!${fxcol}${MD["fx"]["USD"]}' if co == 'on' else ''   # USD price -> CHF at the year-end ECB rates
            put(ws, f'{c}{q["px"]}', f'=MarketData!{ye_col}{MD["ye_px"][co]}{fxf}', '0.00')
            put(ws, f'{c}{q["mc"]}', f'={c}{q["px"]}*MarketData!{ye_col}{MD["ye_sh"][co]}', NUM)
            put(ws, f'{c}{q["nd"]}', f'=MAX(0,{rc(co,"nd_in",YC[y])})', NUM)
            put(ws, f'{c}{q["wd"]}', f'={c}{q["nd"]}/({c}{q["nd"]}+{c}{q["mc"]})', PCT)
        put(ws, f'F{q["px"]}', 'MarketData year-end close (Yahoo daily chart) x year-end ECB cross rate for On'); put(ws, f'F{q["mc"]}', 'x year-end shares outstanding (ledger, MarketData)')
        put(ws, f'F{q["nd"]}', 'Recast nd_in (D-019 net debt + leases)')
    r = nxt + 1
    # ---- On USD-basis sensitivity (D-037: previous result kept as a disclosed sensitivity only)
    put(ws, f'A{r}', 'On USD-basis sensitivity (D-037): old approach = UST rf, same beta / ERP / target weights; used only on Sensitivity / Summary memo rows', font=BOLD); r += 1
    COC['usd_rf'] = r; put(ws, f'A{r}', 'UST 10y (24-Nov-26)'); put(ws, f'E{r}', '=' + MD['macro']['rf_USD'] + '/100', '0.00%'); r += 1
    COC['usd_ke'] = r; put(ws, f'A{r}', 'Cost of equity, USD basis'); put(ws, f'E{r}', f'=E{COC["usd_rf"]}+E{COC["beta"]}*E{COC["erp"]}', '0.00%'); r += 1
    COC['usd_kd'] = r; put(ws, f'A{r}', 'After-tax cost of debt, USD basis'); put(ws, f'E{r}', f'=(E{COC["usd_rf"]}+E{COC["spread"]})*(1-E{COC["tax"]})', '0.00%'); r += 1
    COC['usd_wacc'] = r; put(ws, f'A{r}', 'WACC, USD basis (memo)'); put(ws, f'E{r}', f'=E{COC["we"]}*E{COC["usd_ke"]}+E{COC["wd"]}*E{COC["usd_kd"]}', '0.00%'); r += 2
    put(ws, f'A{r}', 'Cross-checks (not used in valuation)', font=BOLD); r += 1
    put(ws, f'A{r}', 'Alt. beta: ONON vs S&P is primary; ONON vs SMI (weekly, SLOPE)'); put(ws, f'E{r}', '=' + PR['beta_alt']['on'], '0.00'); r += 1
    put(ws, f'A{r}', 'Swiss 10y cross-checks: SNB latest 30-Oct-26 / OECD monthly Oct-26'); put(ws, f'C{r}', '=' + MD['macro']['rf_CHF_snb_last'] + '/100', '0.00%'); put(ws, f'D{r}', '=' + MD['macro']['rf_CHF_oecd_oct26'] + '/100', '0.00%')
    put(ws, f'F{r}', 'SNB replacement cube rendeiduebd, latest month-end 30-Oct-26 (D-043); OECD monthly October'); r += 1
    xs = [('adidas', 'adidas goodwill-test discount rate, North America FY25 (pre-tax, reported)', 'gw_discount_rate_north_america'),
          ('adidas', 'adidas goodwill-test discount rate, Europe FY25 (pre-tax, reported)', 'gw_discount_rate_europe'),
          ('puma', 'PUMA impairment-test WACC post-tax Europe FY25', 'wacc_post_tax_europe'),
          ('puma', 'PUMA impairment-test WACC post-tax North America FY25', 'wacc_post_tax_north_america')]
    xr = {}
    for co, label, k in xs:
        f = fact(co, k, 2025)
        put(ws, f'A{r}', label); put(ws, f'{ACOL[co]}{r}', (f[0] / 100) if f else 'NOT FOUND', '0.00%', BLUE if f else None)
        put(ws, f'F{r}', f'{f[2]} p.{f[3]}' if f else 'NOT FOUND in ledger'); xr.setdefault(co, []).append(r); r += 1
    put(ws, f'A{r}', 'On: no impairment-test WACC disclosed (only 9.3% for the 2020 licence valuation, D-015 / STATE) - NOT USED'); r += 2
    put(ws, f'A{r}', 'Impairment-test WACC cross-check (D-038): flag if gap > threshold on Assumptions', font=BOLD); r += 1
    COC['imp_cmp'] = r; put(ws, f'A{r}', 'Company impairment-test rate (average of disclosed regions; adidas pre-tax, PUMA post-tax)')
    put(ws, f'C{r}', f'=AVERAGE(C{xr["adidas"][0]}:C{xr["adidas"][1]})', '0.00%'); put(ws, f'D{r}', f'=AVERAGE(D{xr["puma"][0]}:D{xr["puma"][1]})', '0.00%'); put(ws, f'E{r}', 'NOT FOUND'); r += 1
    COC['imp_mod'] = r; put(ws, f'A{r}', 'Model WACC on the same basis (adidas: WACC / (1 - tax) as pre-tax proxy; PUMA: WACC post-tax)')
    put(ws, f'C{r}', f'=C{COC["wacc"]}/(1-C{COC["tax"]})', '0.00%'); put(ws, f'D{r}', f'=D{COC["wacc"]}', '0.00%'); put(ws, f'E{r}', 'n/a'); r += 1
    COC['imp_gap'] = r; put(ws, f'A{r}', 'Gap: model minus impairment-test rate (pp as %)')
    for c in 'CDE': put(ws, f'{c}{r}', f'=IF(ISNUMBER({c}{COC["imp_cmp"]}),{c}{COC["imp_mod"]}-{c}{COC["imp_cmp"]},"n/a")', '0.00%')
    r += 1
    COC['imp_flag'] = r; put(ws, f'A{r}', 'Flag (|gap| > threshold)')
    for c in 'CDE': put(ws, f'{c}{r}', f'=IF(ISNUMBER({c}{COC["imp_gap"]}),IF(ABS({c}{COC["imp_gap"]})>{a_all("imp_flag")},"FLAG","ok"),"n/a (not disclosed)")')
    ws.column_dimensions['A'].width = 78; ws.column_dimensions['F'].width = 70
    for c in 'CDE': ws.column_dimensions[c].width = 13

# ================================================================ 9. RELATIVE (peers first: exit multiple feeds DCF)
REL = {}
def build_relative_peers():
    ws = S['Relative']
    title(ws, 'Relative - Module 8. Six peers (24-Nov-26 price, latest reported balance sheet, trailing-12m P&L) vs the three companies (D-040, D-045).',
          'EV = market cap + financial debt (excl. leases) + NCI - cash. Basis per peer in column Q: trailing TTM for all six, because forward consensus is not available without an authenticated feed (NOT FOUND). US GAAP peers EBITDA is after rent; IFRS peers (ASICS, Amer Sports, Anta) before rent -> subjects use EBITDA after lease cost (D-031). Skechers (taken private) excluded; Anta price converted HKD -> CNY at Yahoo HKDCNY.')
    header(ws, 4, ['peer', 'GAAP', 'ccy', 'price', 'mkt cap (m)', 'net debt excl. leases + NCI (m)', 'EV (m)', 'TTM revenue', 'TTM EBITDA', 'TTM net income', 'EV/Sales', 'EV/EBITDA', 'P/E', 'NI CAGR (hist)', 'PEG (P/E / growth%)', 'TTM EBITDA margin', 'multiple basis / BS date'])
    pc = MD['peer_cols']
    r = 5
    for p, mr in MD['peer'].items():
        REL[p] = r
        g = lambda col: f'MarketData!${pc[col]}${mr}'
        put(ws, f'A{r}', p); put(ws, f'B{r}', f'={g("gaap")}'); put(ws, f'C{r}', f'={g("currency")}'); put(ws, f'D{r}', f'={g("price")}', '#,##0.00')
        put(ws, f'E{r}', f'=D{r}*{g("shares_m")}', NUM)
        put(ws, f'F{r}', f'={g("debt_m")}+{g("nci_m")}-{g("cash_m")}', NUM)
        put(ws, f'G{r}', f'=E{r}+F{r}', NUM)
        put(ws, f'H{r}', f'={g("ttm_revenue_m")}', NUM); put(ws, f'I{r}', f'={g("ttm_ebitda_m")}', NUM); put(ws, f'J{r}', f'={g("ttm_net_income_m")}', NUM)
        put(ws, f'K{r}', f'=G{r}/H{r}', '0.00"x"'); put(ws, f'L{r}', f'=G{r}/I{r}', MULT)
        put(ws, f'M{r}', f'=IF(J{r}<=0,"n.m.",E{r}/J{r})', MULT)
        put(ws, f'N{r}', f'=IF({g("ni_first_m")}<=0,"n.m.",({g("ni_last_m")}/{g("ni_first_m")})^(1/{g("ni_cagr_years")})-1)', PCT)
        put(ws, f'O{r}', f'=IF(OR(NOT(ISNUMBER(M{r})),NOT(ISNUMBER(N{r}))),"n.m.",IF(N{r}<={a_all("pe_floor")},"n.m.",M{r}/(N{r}*100)))', '0.00')
        put(ws, f'P{r}', f'=I{r}/H{r}', PCT)
        put(ws, f'Q{r}', f'={g("basis")}&"; BS "&{g("bs_date")}&"; price "&{g("source_id")}&"; fundamentals "&{g("fund_source_id")}&"; FX "&{g("fx_source_id")}')
        r += 1
    first, last = 5, r - 1
    REL['first'], REL['last'] = first, last
    put(ws, f'A{r}', 'Peer median', font=BOLD); REL['median'] = r
    put(ws, f'A{r+1}', 'Peer mean', font=BOLD); REL['mean'] = r + 1
    for col, fmt in [('K', '0.00"x"'), ('L', MULT), ('M', MULT), ('N', PCT), ('O', '0.00'), ('P', PCT)]:
        put(ws, f'{col}{r}', f'=MEDIAN({col}{first}:{col}{last})', fmt); put(ws, f'{col}{r+1}', f'=AVERAGE({col}{first}:{col}{last})', fmt)
    REL['next'] = r + 4

def build_relative_subjects():
    """Subjects: 2026E base DCF metrics at market price, and implied values from peer median multiples."""
    ws = S['Relative']
    r = REL['next']
    put(ws, f'A{r-1}', 'The three companies at 24-Nov-26 (2026E base-case metrics from DCF; EV excl. leases; native currency of financials; On price converted to CHF)', font=BOLD)
    header(ws, r, ['company', 'ccy', 'price (CF ccy)', 'mkt cap (m)', 'net debt excl. leases + pens + NCI (m)', 'EV (m)', '2026E revenue', '2026E EBITDA after leases', '2026E net income', 'EV/Sales', 'EV/EBITDA', 'P/E', 'NI CAGR FY22-25', 'PEG',
                  'Implied price: EV/Sales', 'Implied price: EV/EBITDA', 'Implied price: P/E', 'Implied price: average of EV/EBITDA and P/E (EV/Sales shown for reference only, D-031)', 'low', 'high',
                  '2027E EBITDA after leases', 'Fallback 1 (D-040): implied price, peer EV/EBITDA x 2027E', '2027E EBITDA margin (after leases)', 'Fallback 2 (D-040): implied price, EV/Sales x margin gap, 2027E', 'RELATIVE VALUE USED (cash-flow ccy)', 'Method used'])
    r += 1
    for co in CO:
        REL[co] = r
        b = BLOCK[(co, 'base')]
        put(ws, f'A{r}', NAME[co]); put(ws, f'B{r}', CCY[co])
        put(ws, f'C{r}', f'={MD["price"][co]}*CostOfCapital!${ACOL[co]}${COC["fxlc"]}', '#,##0.00')
        put(ws, f'D{r}', f'=C{r}*{MD["sh"][co]}', NUM)
        put(ws, f'E{r}', f'={rc(co,"nd_ex",LAT)}+{rc(co,"pens",LAT)}+{rc(co,"nci_eq",LAT)}', NUM)
        put(ws, f'F{r}', f'=D{r}+E{r}', NUM)
        put(ws, f'G{r}', f'=DCF!D{b["rev"]}' if False else f'={b["sheet"]}!D{b["rev"]}', NUM)
        put(ws, f'H{r}', f'={b["sheet"]}!D{b["ebitda_al"]}', NUM)
        put(ws, f'I{r}', f'={b["sheet"]}!D{b["ni"]}', NUM)
        put(ws, f'J{r}', f'=F{r}/G{r}', '0.00"x"'); put(ws, f'K{r}', f'=IF(H{r}<=0,"n.m.",F{r}/H{r})', MULT)
        put(ws, f'L{r}', f'=IF(I{r}<=0,"n.m.",D{r}/I{r})', MULT)
        put(ws, f'M{r}', f'=IF({rc(co,"ni","D")}<=0,"n.m.",({rc(co,"ni","G")}/{rc(co,"ni","D")})^(1/3)-1)', PCT)
        put(ws, f'N{r}', f'=IF(AND(ISNUMBER(L{r}),ISNUMBER(M{r})),IF(M{r}>{a_all("pe_floor")},L{r}/(M{r}*100),"n.m."),"n.m.")', '0.00')
        # implied price (CF currency per share), median multiples
        sh = MD['sh'][co]
        put(ws, f'O{r}', f'=($K${REL["median"]}*G{r}-E{r})/{sh}', '#,##0.00')
        put(ws, f'P{r}', f'=IF(H{r}<=0,"n.m.",IF($L${REL["median"]}*H{r}-E{r}<=0,"n.m.",($L${REL["median"]}*H{r}-E{r})/{sh}))', '#,##0.00')
        put(ws, f'Q{r}', f'=IF(I{r}<=0,"n.m.",$M${REL["median"]}*I{r}/{sh})', '#,##0.00')
        put(ws, f'R{r}', f'=IFERROR(AVERAGE(P{r}:Q{r}),"n.m.")', '#,##0.00')
        put(ws, f'S{r}', f'=IFERROR(MIN(P{r}:Q{r}),"n.m.")', '#,##0.00'); put(ws, f'T{r}', f'=IFERROR(MAX(P{r}:Q{r}),"n.m.")', '#,##0.00')
        # D-040 fallback order when the 2026E EV/EBITDA and P/E are not meaningful: (1) 2027E EV/EBITDA, (2) EV/Sales adjusted for the margin gap; never drop the leg silently
        put(ws, f'U{r}', f'={b["sheet"]}!E{b["ebitda_al"]}', NUM)
        put(ws, f'V{r}', f'=IF(U{r}<=0,"n.m.",IF($L${REL["median"]}*U{r}-E{r}<=0,"n.m.",($L${REL["median"]}*U{r}-E{r})/{sh}))', '#,##0.00')
        put(ws, f'W{r}', f'=U{r}/{b["sheet"]}!E{b["rev"]}', PCT)
        put(ws, f'X{r}', f'=IF(W{r}<=0,"n.m.",IF($K${REL["median"]}*{b["sheet"]}!E{b["rev"]}*W{r}/$P${REL["median"]}-E{r}<=0,"n.m.",($K${REL["median"]}*{b["sheet"]}!E{b["rev"]}*W{r}/$P${REL["median"]}-E{r})/{sh}))', '#,##0.00')
        put(ws, f'Y{r}', f'=IF(ISNUMBER(R{r}),R{r},IF(ISNUMBER(V{r}),V{r},IF(ISNUMBER(X{r}),X{r},"n.m.")))', '#,##0.00')
        put(ws, f'Z{r}', f'=IF(ISNUMBER(R{r}),"EV/EBITDA + P/E on 2026E (primary)",IF(ISNUMBER(V{r}),"EV/EBITDA on 2027E (fallback 1)",IF(ISNUMBER(X{r}),"EV/Sales x margin gap, 2027E (fallback 2)","NONE - relative leg missing (FLAG)")))')
        r += 1
    put(ws, f'A{r+1}', 'Implied prices are in cash-flow currency (CHF for On); Summary converts to listing currency. Implied value = peer median multiple x subject metric (EV methods: less net debt, pensions and NCI).')
    put(ws, f'A{r+2}', 'Limitations: peer P&L is trailing (forward consensus NOT FOUND), subjects 2026E / 2027E; Nike/Deckers/Lululemon have non-calendar year ends; PEG for peers is backward-looking (net-income CAGR) and n.m. where earnings fell or started negative; six peers, Yahoo aggregation (not filings); mixed GAAP.')
    put(ws, f'A{r+3}', 'Fallbacks (D-040): when the 2026E EV/EBITDA and P/E are n.m., column Y uses 2027E EV/EBITDA (V), then EV/Sales x (subject 2027E margin / peer median margin) (X). 2027E metrics are not discounted back.')
    ws.column_dimensions['A'].width = 24
    for c in 'BCDEFGHIJKLMNOPQRSTUVWXYZ': ws.column_dimensions[c].width = 15

# ================================================================ 10. DCF engine
BLOCK = {}   # (co,scen) -> dict of row numbers (+ 'sheet')
def dcf_block(ws, r0, co, scen, key=None, adelta=None):
    """Writes one DCF block starting at r0 and returns next free row. Columns: C=FY25A, D..H = 2026E..2030E."""
    sn = ws.title
    cur = CCY[co]
    rows = ['hdr', 'g', 'rev', 'm', 'ebit', 'tax', 'nopat', 'da', 'capex', 'lease', 'dnwc', 'fcff', 'frac', 'fc', 't', 'df', 'pv', 'q', 'ebitda_al', 'netfin', 'ni']
    r = {k: r0 + 1 + i for i, k in enumerate(rows)}
    x = r0 + 1 + len(rows) + 1
    sm = ['wacc', 'gt', 'ronic', 'sumpv', 'tv', 'pvtv', 'ev_g', 'tvpct_g', 'mult', 'ebitda_x', 'lease_x', 'tv_x', 'pvtv_x', 'ev_x', 'tvpct_x', 'impl_mult', 'impl_mult_note',
          'nd', 'leases', 'pens', 'nci', 'commit', 'bridge', 'eq_g', 'eq_x', 'shares', 'fx', 'ps_g', 'ps_x', 'ps_blend', 'price', 'upside', 'ps_x_lo', 'ps_x_hi', 'wchk']
    for i, k in enumerate(sm): r[k] = x + i
    d = r
    put(ws, f'A{r0}', f'{NAME[co]} - {scen.upper()} case DCF ({cur} m unless stated)' + (f' - margin anchor shifted by {adelta} (Assumptions anchor_step)' if adelta else ''), font=Font(bold=True, size=12), fill=SUB)
    for c in range(2, 10): ws.cell(r0, c).fill = SUB
    put(ws, f'A{d["hdr"]}', 'line'); put(ws, f'C{d["hdr"]}', 'FY2025A')
    for c, y in zip(FC, FYR): put(ws, f'{c}{d["hdr"]}', f'{y}E', font=BOLD)
    lab = {'g': 'Revenue growth', 'rev': 'Revenue', 'm': 'Adjusted EBIT margin', 'ebit': 'Adjusted EBIT', 'tax': 'Tax rate', 'nopat': 'NOPAT',
           'da': 'D&A', 'capex': 'Capex', 'lease': 'Lease principal (RoU reinvestment proxy)', 'dnwc': 'Increase in trade working capital', 'fcff': 'FCFF',
           'frac': 'Fraction of year counted (stub = 1-Oct to 31-Dec-26)', 'fc': 'FCFF counted', 't': 'Discount time from 30-Sep-26 (years)', 'df': 'Discount factor', 'pv': 'PV of FCFF',
           'q': 'helper: (NOPAT + D&A - capex - lease) / revenue', 'ebitda_al': 'EBITDA after lease cash cost', 'netfin': 'Net financial cost (FY25 level held)', 'ni': 'Net income proxy ((EBIT - net fin) x (1-t) - NCI FY25)'}
    for k, v in lab.items(): put(ws, f'A{d[k]}', v)
    dsc = scen
    for i, (c, y) in enumerate(zip(FC, FYR)):
        p = 'C' if i == 0 else FC[i - 1]
        later = y >= 2027
        gf = f'={a("g_%d" % y, co)}' + (f'+{a("dg_"+dsc, co)}' if later and dsc != 'base' else '')
        mf = f'={a("m_%d" % y, co)}' + (f'+{a("dm_"+dsc, co)}' if later and dsc != 'base' else '')
        if adelta and y >= 2028: mf += f'+({adelta})*{a_all("glm_%d" % y)}'   # anchor +/- shift, phased in with the glide (D-039)
        put(ws, f'{c}{d["g"]}', gf, PCT); put(ws, f'{c}{d["rev"]}', f'={p}{d["rev"]}*(1+{c}{d["g"]})', NUM1)
        put(ws, f'{c}{d["m"]}', mf, PCT); put(ws, f'{c}{d["ebit"]}', f'={c}{d["rev"]}*{c}{d["m"]}', NUM1)
        put(ws, f'{c}{d["tax"]}', f'={a("tax", co)}', PCT); put(ws, f'{c}{d["nopat"]}', f'={c}{d["ebit"]}*(1-{c}{d["tax"]})', NUM1)
        put(ws, f'{c}{d["da"]}', f'={c}{d["rev"]}*{a("da_pct", co)}', NUM1); put(ws, f'{c}{d["capex"]}', f'={c}{d["rev"]}*{a("capex_pct", co)}', NUM1)
        put(ws, f'{c}{d["lease"]}', f'={c}{d["rev"]}*{a("lease_pct", co)}', NUM1)
        put(ws, f'{c}{d["dnwc"]}', f'={a("nwc_pct", co)}*({c}{d["rev"]}-{p}{d["rev"]})', NUM1)
        put(ws, f'{c}{d["fcff"]}', f'={c}{d["nopat"]}+{c}{d["da"]}-{c}{d["capex"]}-{c}{d["lease"]}-{c}{d["dnwc"]}', NUM1)
        put(ws, f'{c}{d["frac"]}', f'={a("stub", co)}' if i == 0 else f'=1', '0.000')
        put(ws, f'{c}{d["fc"]}', f'={c}{d["fcff"]}*{c}{d["frac"]}', NUM1)
        put(ws, f'{c}{d["t"]}', f'={a("stub", co)}' if i == 0 else f'={p}{d["t"]}+1', '0.000')
        put(ws, f'{c}{d["df"]}', f'=1/(1+$C{d["wacc"]})^{c}{d["t"]}', '0.0000'); put(ws, f'{c}{d["pv"]}', f'={c}{d["fc"]}*{c}{d["df"]}', NUM1)
        put(ws, f'{c}{d["q"]}', f'=({c}{d["nopat"]}+{c}{d["da"]}-{c}{d["capex"]}-{c}{d["lease"]})/{c}{d["rev"]}', '0.0000')
        put(ws, f'{c}{d["ebitda_al"]}', f'={c}{d["ebit"]}+{c}{d["da"]}-{c}{d["rev"]}*{a("lease_cash_pct", co)}', NUM1)
        put(ws, f'{c}{d["netfin"]}', f'={rc(co,"fin_exp","G")}-{rc(co,"fin_inc","G")}', NUM1)
        put(ws, f'{c}{d["ni"]}', f'=({c}{d["ebit"]}-{c}{d["netfin"]})*(1-{c}{d["tax"]})-{rc(co,"nci","G")}', NUM1)
    # FY25A column
    put(ws, f'C{d["rev"]}', f'={rc(co,"rev","G")}', NUM1); put(ws, f'C{d["ebit"]}', f'={rc(co,"ebit_adj","G")}', NUM1)
    put(ws, f'C{d["m"]}', f'=C{d["ebit"]}/C{d["rev"]}', PCT); put(ws, f'C{d["g"]}', f'={rc(co,"rev","G")}/{rc(co,"rev","F")}-1', PCT)
    put(ws, f'C{d["da"]}', f'={rc(co,"da","G")}', NUM1); put(ws, f'C{d["capex"]}', f'={rc(co,"capex","G")}', NUM1); put(ws, f'C{d["lease"]}', f'={rc(co,"lease_pay","G")}', NUM1)
    put(ws, f'C{d["ebitda_al"]}', f'={rc(co,"ebitda_al","G")}', NUM1)
    # summary block
    H = 'H'
    def line(k, label, f, fmt=NUM1, col='C'):
        put(ws, f'A{d[k]}', label); put(ws, f'{col}{d[k]}', f, fmt)
    wd = f'+{a("dw_" + dsc, co)}' if False else ''
    line('wacc', 'WACC (CostOfCapital)', f'=CostOfCapital!${ACOL[co]}${COC["wacc"]}', '0.00%')
    line('gt', 'Terminal growth', f'={a("g_term", co)}+{a("dgt_" + dsc, co)}', '0.00%')
    line('ronic', 'RONIC', f'={a("ronic", co)}', PCT)
    line('sumpv', 'Sum of PV of explicit FCFF (stub + 2027E-30E)', f'=SUM(D{d["pv"]}:H{d["pv"]})')
    line('tv', 'Terminal value, Gordon (value-driver): NOPAT30 x (1+g) x (1 - g/RONIC) / (WACC - g)', f'=H{d["nopat"]}*(1+C{d["gt"]})*(1-C{d["gt"]}/C{d["ronic"]})/(C{d["wacc"]}-C{d["gt"]})')
    line('pvtv', 'PV of terminal value (Gordon)', f'=C{d["tv"]}*H{d["df"]}')
    line('ev_g', 'Enterprise value incl. leases - Gordon', f'=C{d["sumpv"]}+C{d["pvtv"]}')
    line('tvpct_g', 'Terminal value % of EV - Gordon', f'=C{d["pvtv"]}/C{d["ev_g"]}', PCT)
    line('mult', 'Exit multiple EV/EBITDA after leases (peer median x factor)', f'=Relative!$L${REL["median"]}*{a("exit_factor", co)}', MULT)
    line('ebitda_x', 'Exit-year EBITDA after leases (2030E)', f'=H{d["ebitda_al"]}')
    line('lease_x', 'Lease liabilities rolled to 2030E (latest x revenue growth)', f'={rc(co,"leases",LAT)}*H{d["rev"]}/C{d["rev"]}')
    line('tv_x', 'Terminal value, exit multiple (incl. leases basis)', f'=C{d["mult"]}*C{d["ebitda_x"]}+C{d["lease_x"]}')
    line('pvtv_x', 'PV of terminal value (exit)', f'=C{d["tv_x"]}*H{d["df"]}')
    line('ev_x', 'Enterprise value incl. leases - exit multiple', f'=C{d["sumpv"]}+C{d["pvtv_x"]}')
    line('tvpct_x', 'Terminal value % of EV - exit', f'=C{d["pvtv_x"]}/C{d["ev_x"]}', PCT)
    line('impl_mult', 'Cross-check: EV/EBITDA-after-leases implied by Gordon TV', f'=(C{d["tv"]}-C{d["lease_x"]})/C{d["ebitda_x"]}', MULT)
    put(ws, f'A{d["impl_mult_note"]}', 'compare with exit multiple above; large gap = Gordon and market multiples disagree')
    line('nd', 'less: net debt excl. leases (30-Sep-26, D-019)', f'={rc(co,"nd_ex",LAT)}')
    line('leases', 'less: lease liabilities (30-Sep-26)', f'={rc(co,"leases",LAT)}')
    line('pens', 'less: pension obligations', f'={rc(co,"pens",LAT)}')
    line('nci', 'less: non-controlling interests (book)', f'={rc(co,"nci_eq",LAT)}')
    line('commit', 'less: sponsorship commitments x PV factor (only if capitalise switch = 1, D-025)', f'={a("capitalise", co)}*{a("commit_pv", co)}*{rc(co,"commit","G")}')
    line('bridge', 'Total EV-to-equity deductions', f'=SUM(C{d["nd"]}:C{d["commit"]})')
    line('eq_g', 'Equity value - Gordon', f'=C{d["ev_g"]}-C{d["bridge"]}')
    line('eq_x', 'Equity value - exit multiple', f'=C{d["ev_x"]}-C{d["bridge"]}')
    line('shares', 'Shares (m; On economic)', f'={MD["sh"][co]}', '0.000')
    line('fx', 'Listing currency per 1 cash-flow currency (On: USD per CHF)', f'={MD["usdchf"]}' if co == 'on' else '=1', '0.0000')
    line('ps_g', 'Value per share - Gordon (listing ccy)', f'=C{d["eq_g"]}/C{d["shares"]}*C{d["fx"]}', '#,##0.00')
    line('ps_x', 'Value per share - exit multiple (listing ccy)', f'=C{d["eq_x"]}/C{d["shares"]}*C{d["fx"]}', '#,##0.00')
    line('ps_blend', 'Value per share - blended DCF (listing ccy)', f'={a("w_gordon", co)}*C{d["ps_g"]}+(1-{a("w_gordon", co)})*C{d["ps_x"]}', '#,##0.00')
    line('price', 'Market price 24-Nov-26 (listing ccy)', f'={MD["price"][co]}', '#,##0.00')
    line('upside', 'Upside / (downside) vs price', f'=C{d["ps_blend"]}/C{d["price"]}-1', PCT)
    line('ps_x_lo', 'Exit-multiple value per share at multiple x (1 - range)', f'=((C{d["sumpv"]}+(C{d["mult"]}*(1-{a("exit_range", co)})*C{d["ebitda_x"]}+C{d["lease_x"]})*H{d["df"]})-C{d["bridge"]})/C{d["shares"]}*C{d["fx"]}', '#,##0.00')
    line('ps_x_hi', 'Exit-multiple value per share at multiple x (1 + range)', f'=((C{d["sumpv"]}+(C{d["mult"]}*(1+{a("exit_range", co)})*C{d["ebitda_x"]}+C{d["lease_x"]})*H{d["df"]})-C{d["bridge"]})/C{d["shares"]}*C{d["fx"]}', '#,##0.00')
    line('wchk', 'Sanity: WACC - g (must exceed floor)', f'=C{d["wacc"]}-C{d["gt"]}', '0.00%')
    d['sheet'] = sn
    BLOCK[(co, key or scen)] = d
    return x + len(sm) + 2

def build_dcf():
    ws = S['DCF']
    title(ws, 'DCF - Module 7. FCFF, 2026E-2030E explicit, terminal value by Gordon (value-driver) and exit multiple; IFRS 16 leases treated as debt (D-024, D-029).',
          'Valuation anchor 30-Sep-26 (latest balance sheet); stub = Q4-26. Base case here; bear/bull on Scenarios. On: CHF cash flows at a CHF WACC (D-037); value per share converted to USD at the ECB spot. Forecast drivers: Assumptions (D-044).')
    r = 4
    for co in CO: r = dcf_block(ws, r, co, 'base')
    ws.column_dimensions['A'].width = 78
    for c in 'BCDEFGHI': ws.column_dimensions[c].width = 13

# ================================================================ 11. Scenarios, Sensitivity, ReverseDCF
SC = {}
def build_scenarios():
    ws = S['Scenarios']
    title(ws, 'Scenarios - bear / base / bull with probability weights; share of value from terminal value shown per case.',
          'Scenario deltas apply from 2027E (2026E is guidance-anchored). Values per share are the blended DCF (Gordon / exit) in listing currency.')
    top = 4
    header(ws, top, ['company', 'metric', 'bear', 'base', 'bull', 'probability-weighted'])
    r = top + 1
    start = r + len(CO) * 6 + 3
    rr = start
    for co in CO:
        for sc in ['bear', 'base', 'bull']:
            rr = dcf_block(ws, rr, co, sc, key='S_' + sc)
    for co in CO:
        SC[co] = r
        for lab, key, fmt in [('Value per share - blended DCF (listing ccy)', 'ps_blend', '#,##0.00'), ('Value per share - Gordon', 'ps_g', '#,##0.00'), ('Value per share - exit multiple', 'ps_x', '#,##0.00'),
                               ('Terminal value % of EV (Gordon)', 'tvpct_g', PCT), ('Terminal value % of EV (exit)', 'tvpct_x', PCT)]:
            put(ws, f'A{r}', NAME[co]); put(ws, f'B{r}', lab)
            for i, sc in enumerate(['bear', 'base', 'bull']):
                put(ws, f'{CL(3+i)}{r}', f'=C{BLOCK[(co,"S_"+sc)][key]}', fmt)
            put(ws, f'F{r}', f'={a("p_bear",co)}*C{r}+{a("p_base",co)}*D{r}+{a("p_bull",co)}*E{r}', fmt)
            SC[(co, key)] = r
            r += 1
        put(ws, f'A{r}', NAME[co]); put(ws, f'B{r}', 'Probability')
        for i, sc in enumerate(['bear', 'base', 'bull']): put(ws, f'{CL(3+i)}{r}', f'={a("p_"+sc,co)}', '0%')
        put(ws, f'F{r}', f'=SUM(C{r}:E{r})', '0%'); SC[(co, 'prob')] = r
        r += 1
    ws.column_dimensions['A'].width = 78; ws.column_dimensions['B'].width = 44
    for c in 'CDEFGHI': ws.column_dimensions[c].width = 13

def build_anchorsens():
    ws = S['AnchorSens']
    title(ws, 'AnchorSens - DCF base case with the margin anchor shifted by -/+ anchor_step (Assumptions, D-039). 2028E-30E margins move with the glide weights; 2026E-27E unchanged.',
          'Each block is a full DCF (same engine as DCF sheet). Summary reads the value per share and the terminal value share from here.')
    r = 4
    for co in CO:
        r = dcf_block(ws, r, co, 'base', key='A_lo', adelta='-' + a_all('anchor_step'))
        r = dcf_block(ws, r, co, 'base', key='A_hi', adelta=a_all('anchor_step'))
    ws.column_dimensions['A'].width = 78
    for c in 'BCDEFGHI': ws.column_dimensions[c].width = 13

SE = {}
def build_sensitivity():
    ws = S['Sensitivity']
    title(ws, 'Sensitivity - (1) WACC x terminal growth (Gordon, value per share, listing ccy); (2) margin shift x WACC. Centre cells tie to DCF base (Checks).',
          'Grids are live formulas on the DCF base block: PV of explicit FCFF re-discounted at each WACC, TV re-computed at each g.')
    r = 4
    for co in CO:
        d = BLOCK[(co, 'base')]
        put(ws, f'A{r}', f'{NAME[co]} - value per share (Gordon), listing ccy', font=BOLD, fill=SUB)
        for c in range(2, 9): ws.cell(r, c).fill = SUB
        r += 1
        put(ws, f'A{r}', 'WACC (rows) / terminal g (columns)')
        # g header: B..F centre in D
        hg = r
        put(ws, f'D{hg}', f'=DCF!C{d["gt"]}', '0.00%'); put(ws, f'E{hg}', f'=D{hg}+{a_all("step_g")}', '0.00%'); put(ws, f'F{hg}', f'=E{hg}+{a_all("step_g")}', '0.00%')
        put(ws, f'C{hg}', f'=D{hg}-{a_all("step_g")}', '0.00%'); put(ws, f'B{hg}', f'=C{hg}-{a_all("step_g")}', '0.00%')
        wr = {3: r + 1}  # centre row index
        rows = [r + 1, r + 2, r + 3, r + 4, r + 5]   # w -2,-1,0,+1,+2
        put(ws, f'A{rows[2]}', f'=DCF!C{d["wacc"]}', '0.00%')
        put(ws, f'A{rows[3]}', f'=A{rows[2]}+{a_all("step_w")}', '0.00%'); put(ws, f'A{rows[4]}', f'=A{rows[3]}+{a_all("step_w")}', '0.00%')
        put(ws, f'A{rows[1]}', f'=A{rows[2]}-{a_all("step_w")}', '0.00%'); put(ws, f'A{rows[0]}', f'=A{rows[1]}-{a_all("step_w")}', '0.00%')
        fc, tt = f'DCF!$D${d["fc"]}:$H${d["fc"]}', f'DCF!$D${d["t"]}:$H${d["t"]}'
        for rw in rows:
            for col in 'BCDEF':
                w, g = f'$A{rw}', f'{col}${hg}'
                f = (f'=((SUMPRODUCT({fc},(1+{w})^(-{tt}))+DCF!$H${d["nopat"]}*(1+{g})*(1-{g}/DCF!$C${d["ronic"]})/({w}-{g})*(1+{w})^(-DCF!$H${d["t"]}))'
                     f'-DCF!$C${d["bridge"]})/DCF!$C${d["shares"]}*DCF!$C${d["fx"]}')
                put(ws, f'{col}{rw}', f, '#,##0.00')
        SE[(co, 'wg')] = (rows, hg)
        SE[(co, 'centre')] = f'D{rows[2]}'
        r = rows[4] + 2
        put(ws, f'A{r}', f'{NAME[co]} - margin shift (pp, rows; applied to every forecast year and terminal) x WACC (columns): value per share (Gordon)', font=BOLD)
        r += 1
        hm = r
        put(ws, f'A{hm}', 'margin shift / WACC')
        put(ws, f'D{hm}', f'=DCF!C{d["wacc"]}', '0.00%'); put(ws, f'E{hm}', f'=D{hm}+{a_all("step_w")}', '0.00%'); put(ws, f'F{hm}', f'=E{hm}+{a_all("step_w")}', '0.00%')
        put(ws, f'C{hm}', f'=D{hm}-{a_all("step_w")}', '0.00%'); put(ws, f'B{hm}', f'=C{hm}-{a_all("step_w")}', '0.00%')
        mrows = [r + 1, r + 2, r + 3, r + 4, r + 5]
        put(ws, f'A{mrows[2]}', f'=0*{a_all("step_m")}', '0.0%')
        put(ws, f'A{mrows[3]}', f'=A{mrows[2]}+{a_all("step_m")}', '0.0%'); put(ws, f'A{mrows[4]}', f'=A{mrows[3]}+{a_all("step_m")}', '0.0%')
        put(ws, f'A{mrows[1]}', f'=A{mrows[2]}-{a_all("step_m")}', '0.0%'); put(ws, f'A{mrows[0]}', f'=A{mrows[1]}-{a_all("step_m")}', '0.0%')
        rev, fr, tx = f'DCF!$D${d["rev"]}:$H${d["rev"]}', f'DCF!$D${d["frac"]}:$H${d["frac"]}', f'DCF!$D${d["tax"]}:$H${d["tax"]}'
        for rw in mrows:
            for col in 'BCDEF':
                w, dm = f'{col}${hm}', f'$A{rw}'
                base_ev = (f'(SUMPRODUCT({fc},(1+{w})^(-{tt}))+DCF!$H${d["nopat"]}*(1+DCF!$C${d["gt"]})*(1-DCF!$C${d["gt"]}/DCF!$C${d["ronic"]})/({w}-DCF!$C${d["gt"]})*(1+{w})^(-DCF!$H${d["t"]}))')
                shift = (f'{dm}*(SUMPRODUCT({rev}*(1-{tx})*{fr},(1+{w})^(-{tt}))+DCF!$H${d["rev"]}*(1-DCF!$H${d["tax"]})*(1+DCF!$C${d["gt"]})*(1-DCF!$C${d["gt"]}/DCF!$C${d["ronic"]})/({w}-DCF!$C${d["gt"]})*(1+{w})^(-DCF!$H${d["t"]}))')
                put(ws, f'{col}{rw}', f'=(({base_ev}+{shift})-DCF!$C${d["bridge"]})/DCF!$C${d["shares"]}*DCF!$C${d["fx"]}', '#,##0.00')
        SE[(co, 'm')] = (mrows, hm)
        SE[(co, 'm_centre')] = f'D{mrows[2]}'
        r = mrows[4] + 3
    # On USD-basis sensitivity (D-037): same CHF cash flows, discounted at the USD-basis WACC with the old g (Gordon, value per share in USD)
    d = BLOCK[('on', 'base')]
    put(ws, f'A{r}', 'On - USD-basis sensitivity (D-037; the previous basis, disclosed only): CHF cash flows discounted at the USD-basis WACC, old terminal growth', font=BOLD, fill=SUB)
    for c in range(2, 9): ws.cell(r, c).fill = SUB
    r += 1
    w, g = f'$B${r}', f'$B${r+1}'
    put(ws, f'A{r}', 'WACC, USD basis (CostOfCapital memo)'); put(ws, f'B{r}', f'=CostOfCapital!E{COC["usd_wacc"]}', '0.00%')
    put(ws, f'A{r+1}', 'Terminal growth, USD basis (Assumptions g_term_usd)'); put(ws, f'B{r+1}', f'={a("g_term_usd", "on")}', '0.00%')
    fc, tt = f'DCF!$D${d["fc"]}:$H${d["fc"]}', f'DCF!$D${d["t"]}:$H${d["t"]}'
    put(ws, f'A{r+2}', 'Value per share (Gordon, USD)')
    put(ws, f'B{r+2}', f'=((SUMPRODUCT({fc},(1+{w})^(-{tt}))+DCF!$H${d["nopat"]}*(1+{g})*(1-{g}/DCF!$C${d["ronic"]})/({w}-{g})*(1+{w})^(-DCF!$H${d["t"]}))-DCF!$C${d["bridge"]})/DCF!$C${d["shares"]}*DCF!$C${d["fx"]}', '#,##0.00')
    put(ws, f'A{r+3}', 'Base (CHF basis) value per share (Gordon, USD) for comparison'); put(ws, f'B{r+3}', f'=DCF!C{d["ps_g"]}', '#,##0.00')
    SE['on_usd'] = f'Sensitivity!B{r+2}'
    ws.column_dimensions['A'].width = 46
    for c in 'BCDEF': ws.column_dimensions[c].width = 12

RV = {}
def build_reverse():
    ws = S['ReverseDCF']
    title(ws, 'ReverseDCF - what the 24-Nov-26 price implies (Gordon basis, WACC and terminal assumptions held at base).',
          '(1) Margin: exact, because EV is linear in margin. (2) Growth: grid of uniform growth shifts, linear interpolation of EV to find the shift that matches market EV. D-032.')
    r = 4
    for co in CO:
        d = BLOCK[(co, 'base')]
        put(ws, f'A{r}', NAME[co], font=Font(bold=True, size=12), fill=SUB)
        for c in range(2, 20): ws.cell(r, c).fill = SUB
        r += 1
        def L(label, f, fmt=NUM1):
            nonlocal r
            put(ws, f'A{r}', label); put(ws, f'B{r}', f, fmt); r += 1; return f'B{r-1}'
        eqm = L('Market equity value (cash-flow ccy m) = price / fx x shares', f'=DCF!C{d["price"]}/DCF!C{d["fx"]}*DCF!C{d["shares"]}')
        evm = L('Market-implied EV incl. leases = equity + deductions', f'={eqm}+DCF!C{d["bridge"]}')
        evb = L('DCF base EV (Gordon)', f'=DCF!C{d["ev_g"]}')
        rev, fr, tx = f'DCF!$D${d["rev"]}:$H${d["rev"]}', f'DCF!$D${d["frac"]}:$H${d["frac"]}', f'DCF!$D${d["tax"]}:$H${d["tax"]}'
        tt = f'DCF!$D${d["t"]}:$H${d["t"]}'; w = f'DCF!$C${d["wacc"]}'; g = f'DCF!$C${d["gt"]}'; ro = f'DCF!$C${d["ronic"]}'
        slope = L('EV change per +1.00 margin (all years + terminal)', f'=SUMPRODUCT({rev}*(1-{tx})*{fr},(1+{w})^(-{tt}))+DCF!$H${d["rev"]}*(1-DCF!$H${d["tax"]})*(1+{g})*(1-{g}/{ro})/({w}-{g})*(1+{w})^(-DCF!$H${d["t"]})')
        dm = L('(1) Implied margin shift vs base path (pp)', f'=({evm}-{evb})/{slope}', '0.00%')
        RV[(co, 'dm')] = f'ReverseDCF!{dm}'
        mH = L('    -> implied 2030E adjusted EBIT margin', f'=DCF!H{d["m"]}+{dm}', '0.0%'); RV[(co, 'm30')] = f'ReverseDCF!{mH}'
        L('    base 2030E adjusted EBIT margin', f'=DCF!H{d["m"]}', '0.0%')
        # growth grid
        put(ws, f'A{r}', '(2) Growth-shift grid (uniform pp added to 2026E-30E growth)', font=BOLD); r += 1
        hdrs = ['shift', 'rev26', 'rev27', 'rev28', 'rev29', 'rev30', 'FCFF26', 'FCFF27', 'FCFF28', 'FCFF29', 'FCFF30', 'EV Gordon', 'CAGR 25-30']
        header(ws, r, hdrs); r += 1
        g0 = r
        n = 25   # -12 .. +12 steps
        mid = g0 + 12
        for i in range(n):
            rw = g0 + i
            if rw == mid: put(ws, f'A{rw}', f'=0*{a_all("step_rev")}', '0.0%')
            elif rw < mid: put(ws, f'A{rw}', f'=A{rw+1}-{a_all("step_rev")}', '0.0%')
        for rw in range(mid + 1, g0 + n): put(ws, f'A{rw}', f'=A{rw-1}+{a_all("step_rev")}', '0.0%')
        for rw in range(g0, g0 + n):
            for j, c in enumerate('BCDEF'):
                prev = f'DCF!$C${d["rev"]}' if j == 0 else f'{"BCDEF"[j-1]}{rw}'
                put(ws, f'{c}{rw}', f'={prev}*(1+DCF!{FC[j]}${d["g"]}+$A{rw})', NUM1)
            for j, c in enumerate('GHIJK'):
                rv = 'BCDEF'[j]; prev = f'DCF!$C${d["rev"]}' if j == 0 else f'{"BCDEF"[j-1]}{rw}'
                put(ws, f'{c}{rw}', f'=({rv}{rw}*DCF!{FC[j]}${d["q"]}-{a("nwc_pct", co)}*({rv}{rw}-{prev}))*DCF!{FC[j]}${d["frac"]}', NUM1)
            put(ws, f'L{rw}', f'=SUMPRODUCT(G{rw}:K{rw},DCF!$D${d["df"]}:$H${d["df"]})+F{rw}*DCF!$H${d["m"]}*(1-DCF!$H${d["tax"]})*(1+{g})*(1-{g}/{ro})/({w}-{g})*DCF!$H${d["df"]}', NUM1)
            put(ws, f'M{rw}', f'=(F{rw}/DCF!$C${d["rev"]})^(1/5)-1', PCT)
        gl = g0 + n - 1
        r = g0 + n + 1
        idx = L('    grid position (MATCH of market EV in EV column)', f'=IFERROR(MATCH({evm},L{g0}:L{gl},1),"outside grid")', '0')
        ish = L('(2) Implied uniform growth shift (pp)', f'=IFERROR(INDEX(A{g0}:A{gl},{idx})+({evm}-INDEX(L{g0}:L{gl},{idx}))/(INDEX(L{g0}:L{gl},{idx}+1)-INDEX(L{g0}:L{gl},{idx}))*{a_all("step_rev")},"outside grid")', '0.00%')
        icg = L('    -> implied revenue CAGR 2025-30', f'=IFERROR(INDEX(M{g0}:M{gl},{idx})+({evm}-INDEX(L{g0}:L{gl},{idx}))/(INDEX(L{g0}:L{gl},{idx}+1)-INDEX(L{g0}:L{gl},{idx}))*(INDEX(M{g0}:M{gl},{idx}+1)-INDEX(M{g0}:M{gl},{idx})),"outside grid")', '0.0%')
        bcg = L('    base-case revenue CAGR 2025-30', f'=(DCF!H{d["rev"]}/DCF!C{d["rev"]})^(1/5)-1', '0.0%')
        RV[(co, 'shift')] = f'ReverseDCF!{ish}'; RV[(co, 'cagr')] = f'ReverseDCF!{icg}'; RV[(co, 'bcagr')] = f'ReverseDCF!{bcg}'
        RV[(co, 'mid_ev')] = f'ReverseDCF!L{mid}'
        r += 2
    ws.column_dimensions['A'].width = 62
    for c in 'BCDEFGHIJKLM': ws.column_dimensions[c].width = 12

# ================================================================ 12. Summary
SM = {}
def build_summary():
    ws = S['Summary']
    title(ws, 'Summary - valuation at 24-Nov-26 close (valuation date 25-Nov-26). Per-share values in listing currency (adidas, PUMA: EUR; On: USD).',
          'All cells are formulas. Recommendation thresholds on Assumptions (D-033). For the group to read and write up; the model gives no prose.')
    header(ws, 4, ['metric', 'adidas AG', 'PUMA SE', 'On Holding AG', 'note'])
    r = 5
    def row(label, fn, fmt='#,##0.00', note='', key=None):
        nonlocal r
        put(ws, f'A{r}', label)
        for i, co in enumerate(CO): put(ws, f'{CL(2+i)}{r}', fn(co), fmt)
        put(ws, f'E{r}', note)
        if key: SM[key] = r
        r += 1
    row('Share price 24-Nov-26', lambda co: f'={MD["price"][co]}', key='price')
    row('Listing currency', lambda co: LIST_CCY[co], None, key='ccy')
    row('Market cap (EUR m)', lambda co: f'=Compare_EUR!D{CMP[("mcap",co)]}', NUM, 'shares x price; On Class B at 1/10', key='mcap')
    row('WACC', lambda co: f'=CostOfCapital!{ACOL[co]}{COC["wacc"]}', '0.00%', key='wacc')
    row('Beta used', lambda co: f'=CostOfCapital!{ACOL[co]}{COC["beta"]}', '0.00', key='beta')
    row('Target debt weight D/(D+E) (avg FY21-25 year-end market, D-038)', lambda co: f'=CostOfCapital!{ACOL[co]}{COC["wd"]}', PCT, key='wd')
    row('Impairment-test WACC cross-check: model minus company rate (adidas pre-tax proxy, PUMA post-tax)', lambda co: f'=CostOfCapital!{ACOL[co]}{COC["imp_gap"]}', '0.00%', 'On: not disclosed (NOT FOUND)', key='imp_gap')
    row('  flag (|gap| > 1.5 pp)', lambda co: f'=CostOfCapital!{ACOL[co]}{COC["imp_flag"]}', None, 'D-038', key='imp_flag')
    row('DCF (Gordon, base)', lambda co: f'=DCF!C{BLOCK[(co,"base")]["ps_g"]}', key='dcf_g')
    row('DCF (exit multiple, base)', lambda co: f'=DCF!C{BLOCK[(co,"base")]["ps_x"]}', key='dcf_x')
    row('DCF (blended, base)', lambda co: f'=DCF!C{BLOCK[(co,"base")]["ps_blend"]}', key='dcf_b')
    row('DCF scenario-weighted (bear/base/bull)', lambda co: f'=Scenarios!F{SC[(co,"ps_blend")]}', key='dcf_pw')
    row('  bear', lambda co: f'=Scenarios!C{SC[(co,"ps_blend")]}', key='bear')
    row('  bull', lambda co: f'=Scenarios!E{SC[(co,"ps_blend")]}', key='bull')
    row('Terminal value % of EV (Gordon, base)', lambda co: f'=DCF!C{BLOCK[(co,"base")]["tvpct_g"]}', PCT, key='tvpct')
    row('Terminal value % of EV (exit multiple, base)', lambda co: f'=DCF!C{BLOCK[(co,"base")]["tvpct_x"]}', PCT, key='tvpct_x')
    row('Margin anchor 2030E (D-046 source order)', lambda co: f'={a("m_anchor", co)}', PCT, 'Assumptions lists each source and fallback rule', key='m_anchor')
    row('Downside sensitivity: FY21-24 normalised recast margin average', lambda co: f'={a("m_hist", co)}', PCT, 'D-046; historical margin reference, not a separate valuation', key='m_hist')
    row('DCF blended, base, anchor margin -1pp', lambda co: f'=AnchorSens!C{BLOCK[(co,"A_lo")]["ps_blend"]}', note='AnchorSens sheet (D-039)', key='anc_lo')
    row('DCF blended, base, anchor margin +1pp', lambda co: f'=AnchorSens!C{BLOCK[(co,"A_hi")]["ps_blend"]}', note='AnchorSens sheet (D-039)', key='anc_hi')
    row('  terminal value % of EV (Gordon) at anchor -1pp', lambda co: f'=AnchorSens!C{BLOCK[(co,"A_lo")]["tvpct_g"]}', PCT, key='anc_tv_lo')
    row('  terminal value % of EV (Gordon) at anchor +1pp', lambda co: f'=AnchorSens!C{BLOCK[(co,"A_hi")]["tvpct_g"]}', PCT, key='anc_tv_hi')
    row('On only: DCF Gordon on the USD basis (old approach, disclosed sensitivity; base Gordon above is CHF basis)', lambda co: (f'={SE["on_usd"]}' if co == 'on' else 'n/a'), note='D-037: UST rf, old g 2.0%; Sensitivity sheet', key='on_usd')
    row('Relative: implied price, EV/Sales (cash-flow ccy -> listing)', lambda co: f'=Relative!O{REL[co]}*DCF!C{BLOCK[(co,"base")]["fx"]}', key='rel_s')
    row('Relative: implied price, EV/EBITDA', lambda co: f'=IF(ISNUMBER(Relative!P{REL[co]}),Relative!P{REL[co]}*DCF!C{BLOCK[(co,"base")]["fx"]},"n.m.")', key='rel_e')
    row('Relative: implied price, P/E', lambda co: f'=IF(ISNUMBER(Relative!Q{REL[co]}),Relative!Q{REL[co]}*DCF!C{BLOCK[(co,"base")]["fx"]},"n.m.")', key='rel_p')
    row('Relative value used (listing ccy; D-040 fallback order if 2026E multiples are n.m.)', lambda co: f'=IF(ISNUMBER(Relative!Y{REL[co]}),Relative!Y{REL[co]}*DCF!C{BLOCK[(co,"base")]["fx"]},"n.m.")', note='D-040: never silently dropped', key='rel_avg')
    row('  relative method used', lambda co: f'=Relative!Z{REL[co]}', None, key='rel_method')
    row('FINAL VALUE per share = w x scenario DCF + (1-w) x relative', lambda co: f'=IF(ISNUMBER({CL(2+CO.index(co))}{SM["rel_avg"]}),{a_all("w_dcf")}*{CL(2+CO.index(co))}{SM["dcf_pw"]}+(1-{a_all("w_dcf")})*{CL(2+CO.index(co))}{SM["rel_avg"]},"MISSING RELATIVE VALUE")', note='same 70/30 weights for all three (D-040); missing relative leg is an error', key='final')
    row('Upside / (downside) vs price', lambda co: f'={CL(2+CO.index(co))}{SM["final"]}/{CL(2+CO.index(co))}{SM["price"]}-1', PCT, key='up')
    row('SIGNAL (Buy >= +15%, Sell <= -15%, else Hold)', lambda co: f'=IF({CL(2+CO.index(co))}{SM["up"]}>={a_all("buy")},"BUY",IF({CL(2+CO.index(co))}{SM["up"]}<={a_all("sell")},"SELL","HOLD"))', None, key='signal')
    row('Reverse DCF: market-implied revenue CAGR 2025-30', lambda co: f'={RV[(co,"cagr")]}', PCT, key='rv_c')
    row('  base-case revenue CAGR 2025-30', lambda co: f'={RV[(co,"bcagr")]}', PCT, key='rv_bc')
    row('Reverse DCF: market-implied 2030E adj. EBIT margin', lambda co: f'={RV[(co,"m30")]}', PCT, key='rv_m')
    row('  base-case 2030E adj. EBIT margin', lambda co: f'=DCF!H{BLOCK[(co,"base")]["m"]}', PCT, key='rv_bm')
    row('Memo: sponsorship commitments FY25 (cash-flow ccy m, undiscounted, NOT capitalised)', lambda co: f'={rc(co,"commit","G")}', NUM, 'D-025', key='commit')
    r += 1
    put(ws, f'A{r}', 'FOOTBALL FIELD data (listing ccy per share)', font=BOLD); r += 1
    header(ws, r, ['method', 'company', 'low', 'high']); r += 1
    SM['ff'] = {}
    for co in CO:
        d = BLOCK[(co, 'base')]
        fx = f'DCF!C{d["fx"]}'
        rows_, hm = SE[(co, 'wg')]
        inner = f'Sensitivity!C{rows_[1]}:E{rows_[3]}'
        items = [('DCF Gordon (WACC +/-0.5pp, g +/-0.5pp)', f'=MIN({inner})', f'=MAX({inner})'),
                 ('DCF exit multiple (+/-20%)', f'=DCF!C{d["ps_x_lo"]}', f'=DCF!C{d["ps_x_hi"]}'),
                 ('Scenarios (bear - bull)', f'=Scenarios!C{SC[(co,"ps_blend")]}', f'=Scenarios!E{SC[(co,"ps_blend")]}'),
                 ('Relative multiples EV/EBITDA & P/E (min - max)', f'=IFERROR(Relative!S{REL[co]}*{fx},"n.m.")', f'=IFERROR(Relative!T{REL[co]}*{fx},"n.m.")'),
                 ('2y weekly trading range', f'={PR["lohi"][co][0]}', f'={PR["lohi"][co][1]}')]
        for lab, lo, hi in items:
            put(ws, f'A{r}', lab); put(ws, f'B{r}', co); put(ws, f'C{r}', lo, '#,##0.00'); put(ws, f'D{r}', hi, '#,##0.00')
            SM['ff'][(co, lab)] = r; r += 1
    ws.column_dimensions['A'].width = 72
    for c in 'BCD': ws.column_dimensions[c].width = 16
    ws.column_dimensions['E'].width = 50

# ================================================================ 13. Checks
CHK = []
def build_checks():
    ws = S['Checks']
    title(ws, 'Checks - every row must be TRUE (build_model.py asserts this before the run counts as successful).')
    header(ws, 4, ['check', 'company', 'year', 'left', 'right', 'difference', 'tolerance', 'PASS'])
    r = 5
    def chk(label, co, y, lhs, rhs, tol):
        nonlocal r
        put(ws, f'A{r}', label); put(ws, f'B{r}', co); put(ws, f'C{r}', y)
        put(ws, f'D{r}', lhs, '#,##0.00'); put(ws, f'E{r}', rhs, '#,##0.00'); put(ws, f'F{r}', f'=D{r}-E{r}', '#,##0.00'); put(ws, f'G{r}', tol if (isinstance(tol, str) and tol.startswith('=')) else float(tol), '0.000000')
        put(ws, f'H{r}', f'=ABS(F{r})<=G{r}'); CHK.append(r); r += 1
    for co in CO:
        t = '=' + a('tol', co)
        for y in YEARS:
            c = YC[y]; R = lambda k: rc(co, k, c)
            chk('Assets = equity + liabilities', co, y, f'={R("ta")}', f'={R("tle")}', t)
            chk('Assets = current + non-current', co, y, f'={R("ta")}', f'={R("tca")}+{R("tnca")}', t)
            chk('Equity & liabilities = equity + CL + NCL', co, y, f'={R("tle")}', f'={R("te")}+{R("tcl")}+{R("tncl")}', t)
            chk('Gross profit = revenue - COGS', co, y, f'={R("gp")}', f'={R("gp_rep")}', t)
            if co != 'on': chk('NI = NI to shareholders + NCI', co, y, f'={R("ni_attrib")}', f'={R("ni_attrib_rep")}', t)
            if co == 'on':   # On's printed net change in cash excludes the FX effect; FX reconciles to closing cash
                chk('CF: CFO + CFI + CFF = net change in cash (On, ex FX)', co, y, f'={R("cfo")}+{R("cfi")}+{R("cff")}', f'={R("netchg")}', t)
                if y > 2021: chk('On: cash(t-1) + net change + FX = cash(t)', co, y, f'={rc(co,"cash",YC[y-1])}+{R("netchg")}+{R("fxc")}', f'={R("cash")}', t)
            else:
                chk('CF: CFO + CFI + CFF + FX (+ other) = net change in cash', co, y, f'={R("cfo")}+{R("cfi")}+{R("cff")}+{R("fxc")}+{R("cf_other")}', f'={R("netchg")}', t)
            if co != 'puma': chk('Cash per CF statement = balance-sheet cash', co, y, f'={R("cash_end")}', f'={R("cash")}', t)
            elif y > 2021: chk('PUMA: cash(t) - cash(t-1) = net change in cash', co, y, f'={R("cash")}-{rc(co,"cash",YC[y-1])}', f'={R("netchg")}', t)
        # latest BS
        chk('Latest BS (30-Sep-26): assets = equity + liabilities', co, 2026, f'={rc(co,"ta",LAT)}', f'={rc(co,"tle",LAT)}', t)
        chk('D-019 net debt excl. leases FY25 = borrowings - cash - ST fin. assets', co, 2025, f'={rc(co,"nd_ex","G")}', f'={rc(co,"cdebt","G")}+{rc(co,"ncdebt","G")}-{rc(co,"cash","G")}-{rc(co,"stfa","G")}', t)
        keys_ = [CFG[co][k][0][1] for k in ['rev', 'cogs', 'ebit', 'ni', 'cash', 'ta', 'te', 'cfo']]
        chk('Inputs completeness: 8 key FY25 ledger lines present (blank count = 0)', co, 2025, '=' + '+'.join(f'COUNTBLANK({inref(co, k, "G")})' for k in keys_), '=0', 0)
    # model-level
    for co in CO:
        d = BLOCK[(co, 'base')]
        chk('Relative valuation leg is numeric (70/30 weighting required)', co, 2026, f'=IF(ISNUMBER(Summary!{CL(2+CO.index(co))}{SM["rel_avg"]}),1,0)', '=1', '0')
        chk('WACC weights sum to 1', co, 2026, f'=CostOfCapital!{ACOL[co]}{COC["we"]}+CostOfCapital!{ACOL[co]}{COC["wd"]}', '=1', '0.000001')
        chk('Scenario probabilities sum to 100%', co, 2026, f'=Scenarios!F{SC[(co,"prob")]}', '=1', '0.000001')
        chk('WACC - g exceeds floor (diff = shortfall, must be <= 0 => shown as 0)', co, 2026, f'=MAX(0,{a_all("wacc_floor")}-DCF!C{d["wchk"]})', '=0', '0')
        chk('Sensitivity centre cell = DCF Gordon value per share', co, 2026, f'=Sensitivity!{SE[(co,"centre")]}', f'=DCF!C{d["ps_g"]}', '0.0001')
        chk('Margin-grid centre cell = DCF Gordon value per share', co, 2026, f'=Sensitivity!{SE[(co,"m_centre")]}', f'=DCF!C{d["ps_g"]}', '0.0001')
        chk('Reverse-DCF grid at zero shift = DCF EV (Gordon)', co, 2026, f'={RV[(co,"mid_ev")]}', f'=DCF!C{d["ev_g"]}', '0.01')
        chk('Scenarios base case = DCF base (blended value per share)', co, 2026, f'=Scenarios!D{SC[(co,"ps_blend")]}', f'=DCF!C{d["ps_blend"]}', '0.0001')
        chk('Equity bridge: EV - deductions = equity (Gordon)', co, 2026, f'=DCF!C{d["ev_g"]}-DCF!C{d["bridge"]}', f'=DCF!C{d["eq_g"]}', '0.0001')
        chk('Market cap EUR (Compare) = price x shares / FX', co, 2026, f'=Compare_EUR!D{CMP[("mcap",co)]}', f'={MD["price"][co]}*{MD["sh"][co]}/MarketData!$G${MD["fx"][LIST_CCY[co]]}', '0.01')
        for y in [2022, 2025]:
            c = YC[y]
            chk('DuPont 3-step ROE = NI / avg equity', co, y, f'=Ratios!{c}{RR[(co,"roe3")]}', f'=Ratios!{c}{RR[(co,"roe")]}', '0.000001')
            chk('DuPont 5-step ROE = NI / avg equity', co, y, f'=Ratios!{c}{RR[(co,"roe5")]}', f'=Ratios!{c}{RR[(co,"roe")]}', '0.000001')
    chk('Beta regression uses all weekly observations (count = rows)', 'all', 2026, f'=MIN(0,COUNT({PR["rng"]("H")})-{PR["n"]-1})', '=0', '0')
    r += 1
    put(ws, f'A{r}', 'ALL CHECKS PASS', font=BOLD); put(ws, f'H{r}', f'=AND(H{CHK[0]}:H{CHK[-1]})', font=BOLD, fill=GOOD)
    CHK.append(r)
    ws.column_dimensions['A'].width = 80
    for c in 'DEFGH': ws.column_dimensions[c].width = 14

# ================================================================ 14. recalculation + asserts
def recalc(path):
    import formulas
    xl = formulas.ExcelModel().loads(path).finish()
    sol = xl.calculate()
    base = os.path.basename(path).upper()
    vals = {}
    for k, v in sol.items():
        if '!' not in k or ':' in k: continue
        sheet, cell = k.rsplit('!', 1)
        sheet = sheet.split(']')[-1].strip("'")
        try: val = v.value[0][0]
        except Exception: continue
        if isinstance(val, (np.floating, np.integer, np.bool_)): val = val.item()
        if type(val) not in (int, float, str, bool, type(None)): val = None
        vals[(sheet.upper(), cell)] = val
    return vals

def V(vals, sheet, cell):
    return vals.get((sheet.upper(), cell.replace('$', '')))

if __name__ == '__main__':
    layout_inputs(); layout_recast()
    build_marketdata(); build_prices()
    define_ratios()
    # COC rows must exist before Ratios/Assumptions formulas are generated: build CostOfCapital rows first
    define_assumptions()
    # CostOfCapital depends on PR/MD/AS/RC only
    build_coc()
    build_inputs(); build_recast(); build_ratios(); build_compare()
    build_relative_peers()
    # DCF blocks need REL median + COC; Relative subjects need BLOCK -> build DCF/Scenarios first
    build_dcf(); build_scenarios(); build_anchorsens(); build_relative_subjects()
    build_sensitivity(); build_reverse(); build_summary(); build_checks()
    write_assumptions()
    import notes_and_charts  # noqa: E402  (same folder)
    os.makedirs('model/charts', exist_ok=True)
    wb.save(XLSX)
    print('saved', XLSX, '- recalculating with `formulas` ...')
    vals = recalc(XLSX)
    import pickle; pickle.dump(vals, open(os.environ.get('VALS_PKL', 'model/.vals.pkl'), 'wb'))
    ok = True
    for r in CHK:
        v = V(vals, 'Checks', f'H{r}')
        if v is not True and str(v).upper() != 'TRUE':
            ok = False
            print('FAIL row', r, [V(vals, 'Checks', f'{c}{r}') for c in 'ABCDEFGH'])
    if not ok: sys.exit('Checks failed - run counts as failed')
    print('all', len(CHK) - 1, 'checks TRUE')
    notes_and_charts.run(wb, vals, globals())
    import style_workbook  # noqa: E402  presentation only (D-054)
    style_workbook.polish(wb, vals)
    wb.save(XLSX)
    print('cached values embedded:', style_workbook.embed_values(XLSX, vals))
    print('done')
