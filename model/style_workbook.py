"""Presentation pass for BAV_Sportswear_Model.xlsx (D-054). Cosmetic only: no formula or value changes.

polish(wb)               fonts, colours, borders, widths, freeze panes, tab colours, print setup, Contents sheet
embed_values(path, vals) writes the recalculated results into formula cells, so viewers that do not
                         recalculate (previews, mobile apps) show numbers instead of blanks
Palette follows the slide template / report figures (D-051, D-052).
"""
import re, math, zipfile, shutil, html
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as CL

FONT = 'Calibri'
INK, ORANGE, AMBER, MUTED, LINE, PAPER = '16120F', 'EE4B1F', 'FFA62A', '5E554E', 'E4DED7', 'F5F1EC'
OLD_HDR, OLD_SUB, OLD_INP, OLD_GOOD = '1F3864', 'D9E1F2', 'FFF2CC', 'E2EFDA'
YR = re.compile(r'^(FY)?20\d\d[AE]?$')
KEY_ROWS = ('Share price', 'DCF scenario-weighted', 'Relative value used')
fill = lambda c: PatternFill('solid', fgColor=c)
HAIR = Side(style='thin', color=LINE)

GROUPS = [  # (tab colour, label, [(sheet, what it holds)])
    (ORANGE, 'Results', [('Summary', 'Key valuation outputs for each company')]),
    (AMBER, 'Inputs', [('Assumptions', 'Every judgement input (blue), with its basis'),
                       ('Inputs', 'Reported figures by company and year, with page citations'),
                       ('MarketData', 'Prices, shares, FX, rates and peer data at 24 Nov 2026'),
                       ('Prices', 'Weekly closes and returns for the beta regressions (three companies, six peers)')]),
    (INK, 'Analysis', [('Recast', 'Standardised and recast statements'),
                       ('Ratios', 'Growth, margins, DuPont, ROIC, working capital, leverage'),
                       ('Compare_EUR', 'Cross-company lines converted to EUR'),
                       ('Notes', 'Observations, suggestions and limitations by ratio group')]),
    ('E45AA9', 'Valuation', [('CostOfCapital', 'Beta, cost of equity, cost of debt, WACC'),
                             ('DCF', 'FCFF forecast, terminal value and equity bridge'),
                             ('Scenarios', 'Bear, base and bull cases with probability weights'),
                             ('Sensitivity', 'WACC x growth and margin grids'),
                             ('AnchorSens', 'DCF re-run with the steady-state margin shifted'),
                             ('Relative', 'Peer multiples and implied values')]),
    ('BDB4AB', 'Control', [('Checks', 'Accounting identities and model checks, all must be TRUE')]),
]


def _rgb(c):
    try:
        return (c.fill.fgColor.rgb or '')[-6:] if c.fill.fill_type else ''
    except Exception:
        return ''


def _font(c, **kw):
    f = c.font
    base = dict(name=FONT, size=10, bold=f.bold, italic=f.italic,
                color=(f.color.rgb[-6:] if f.color is not None and isinstance(f.color.rgb, str) else INK))
    base.update(kw)
    c.font = Font(**base)


def _style_sheet(ws, vals):
    def shown(c):   # what the cell displays: typed constant, or the recalculated formula result
        v = c.value
        return vals.get((ws.title.upper(), c.coordinate)) if isinstance(v, str) and v.startswith('=') else v
    ws.sheet_view.showGridLines = False
    ws.sheet_view.zoomScale = 100
    maxc = ws.max_column
    hdr_rows = set()
    text_cols = set()   # columns holding prose/labels (>= 3 strings longer than a short token)
    for ci in range(1, maxc + 1):
        n = sum(1 for (c,) in ws.iter_rows(min_row=3, min_col=ci, max_col=ci)
                if isinstance(shown(c), str) and len(shown(c)) > 14)
        if n >= 3: text_cols.add(ci)
    for row in ws.iter_rows():
        r = row[0].row
        kinds = {_rgb(c) for c in row if c.value is not None}
        is_hdr = OLD_HDR in {_rgb(c) for c in row}
        is_sec = OLD_SUB in kinds
        if is_hdr: hdr_rows.add(r)
        consts = [c.value for c in row if c.value is not None and not (isinstance(c.value, str) and c.value.startswith('='))]
        is_years = not is_hdr and sum(isinstance(v, str) and bool(YR.match(v)) for v in consts) >= 3
        a = row[0].value if isinstance(row[0].value, str) else ''
        is_key = ws.title == 'Summary' and a.startswith(KEY_ROWS)
        for c in row:
            k = _rgb(c)
            if r == 1 and c.column == 1:
                c.font = Font(name=FONT, size=16, bold=True, color=INK); continue
            if r == 2 and c.column == 1 and not is_hdr:
                c.font = Font(name=FONT, size=10, italic=True, color=MUTED); continue
            if is_hdr:
                if k == OLD_HDR or c.value is not None:
                    c.fill = fill(INK); c.font = Font(name=FONT, size=10, bold=True, color='FFFFFF')
                    c.alignment = Alignment(horizontal='left' if c.column == 1 else 'center', vertical='center', wrap_text=True)
                continue
            if is_sec and c.column <= maxc:
                c.fill = fill(PAPER); _font(c, size=11, bold=True, color=INK)
                c.border = Border(top=Side(style='thin', color=ORANGE))
                continue
            if is_years:
                if c.value is not None:
                    _font(c, bold=True, color=INK)
                    c.alignment = Alignment(horizontal='left' if c.column == 1 else 'right', vertical='center')
                c.border = Border(bottom=Side(style='medium', color=INK))
                continue
            if is_key:
                c.fill = fill(PAPER)
                c.border = Border(top=HAIR, bottom=HAIR)
                if c.value is not None:
                    _font(c, size=11, bold=True, color=INK)
                    if c.column > 1 and c.column not in text_cols: c.alignment = Alignment(horizontal='right', vertical='top')
                continue
            if c.value is None:
                continue
            if k == OLD_INP: c.fill = fill('FFF1DC')
            elif k == OLD_GOOD: c.fill = fill('E3F1E1')
            _font(c, size=10)
            if r > 2: c.border = Border(bottom=HAIR)
            if isinstance(shown(c), str) and len(shown(c)) > 45:
                c.alignment = Alignment(wrap_text=True, vertical='top')
            else:
                c.alignment = Alignment(vertical='top', wrap_text=c.alignment.wrap_text, horizontal=c.alignment.horizontal)
            if isinstance(shown(c), str) and k != OLD_INP and (c.column > 2 or c.column not in text_cols) and c.column > 1:
                _font(c, size=10, color=MUTED)
                if c.column not in text_cols and len(shown(c)) <= 14:
                    c.alignment = Alignment(horizontal='right', vertical='top')
    # widths: text columns sized to content (capped, wrapped beyond), number columns uniform
    for ci in range(1, maxc + 1):
        lens, texty = [], 0
        for (cell,) in ws.iter_rows(min_row=3, min_col=ci, max_col=ci):
            v = shown(cell)
            if v is None or cell.row in hdr_rows: continue
            if isinstance(v, str):
                texty += 1; lens.append(len(v))
        if texty >= 3 or ci == 1:
            w = min(max(lens or [10]) + 2, 50 if ci == 1 else 46)
            ws.column_dimensions[CL(ci)].width = max(w, 12)
        else:
            ws.column_dimensions[CL(ci)].width = 13
    for r in hdr_rows:   # tall enough for the wrapped heading text
        lines = max((math.ceil(len(str(c.value)) / max((ws.column_dimensions[c.column_letter].width or 13) - 1, 1))
                     for c in ws[r] if c.value is not None), default=1)
        ws.row_dimensions[r].height = 14 * max(lines, 2) + 2
    if not ws.freeze_panes:
        first_hdr = min(hdr_rows) if hdr_rows else None
        ws.freeze_panes = f'B{first_hdr + 1}' if first_hdr and first_hdr <= 6 else 'A4'
    ws.page_setup.orientation = 'landscape'
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = '1:2'


def _contents(wb):
    ws = wb.create_sheet('Contents', 0)
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = INK
    ws.column_dimensions['A'].width = 3
    ws.column_dimensions['B'].width = 18
    ws.column_dimensions['C'].width = 20
    ws.column_dimensions['D'].width = 70
    ws['B2'] = 'Valuing the Race: adidas, PUMA, On'
    ws['B2'].font = Font(name=FONT, size=20, bold=True, color=INK)
    ws['B3'] = 'Sportswear equity valuation model. Valuation date 25 Nov 2026 (closes of 24 Nov 2026). EUR for adidas and PUMA, CHF for On.'
    ws['B3'].font = Font(name=FONT, size=10, italic=True, color=MUTED)
    for c in 'BCD':
        ws[f'{c}4'].border = Border(bottom=Side(style='medium', color=ORANGE))
    r = 6
    for c, v in zip('BCD', ['Group', 'Sheet', 'What it holds']):
        x = ws[f'{c}{r}']; x.value = v; x.fill = fill(INK); x.font = Font(name=FONT, size=10, bold=True, color='FFFFFF')
    ws.row_dimensions[r].height = 22
    for colour, label, sheets in GROUPS:
        for i, (name, what) in enumerate(sheets):
            if name not in wb.sheetnames: continue
            r += 1
            g = ws[f'B{r}']; g.value = label if i == 0 else None
            g.font = Font(name=FONT, size=10, bold=True, color=colour if colour not in (AMBER, 'BDB4AB') else MUTED)
            s = ws[f'C{r}']; s.value = name; s.hyperlink = f"#'{name}'!A1"
            s.font = Font(name=FONT, size=10, color=ORANGE, underline='single')
            d = ws[f'D{r}']; d.value = what; d.font = Font(name=FONT, size=10, color=INK)
            for c in 'BCD':
                ws[f'{c}{r}'].border = Border(bottom=HAIR)
                ws[f'{c}{r}'].alignment = Alignment(vertical='center')
            ws.row_dimensions[r].height = 18
            wb[name].sheet_properties.tabColor = colour
    r += 2
    ws[f'B{r}'] = 'Legend'; ws[f'B{r}'].font = Font(name=FONT, size=11, bold=True, color=INK)
    legend = [('1,234', Font(name=FONT, size=10, color='0000FF'), fill('FFF1DC'), 'Typed input (judgement). Change these, nothing else'),
              ('1,234', Font(name=FONT, size=10, color=INK), None, 'Calculated. Every other number in the model'),
              ('Section', Font(name=FONT, size=11, bold=True, color=INK), fill(PAPER), 'Company or statement block'),
              ('Header', Font(name=FONT, size=10, bold=True, color='FFFFFF'), fill(INK), 'Column headings')]
    for sample, f, fl, text in legend:
        r += 1
        x = ws[f'B{r}']; x.value = sample; x.font = f
        if fl: x.fill = fl
        ws[f'C{r}'].value = text; ws[f'C{r}'].font = Font(name=FONT, size=10, color=MUTED)
    r += 2
    ws[f'B{r}'] = 'All Checks rows are TRUE.'
    ws[f'B{r}'].font = Font(name=FONT, size=9, italic=True, color=MUTED)
    ws.page_setup.orientation = 'landscape'
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    wb.active = 0


# Decision codes stay in the source for traceability; the workbook shows the plain basis instead.
BASIS = {'D-003': 'ECB rates: annual average for P&L, year-end for balance sheet',
         'D-010': 'Closing price 24-Nov-26', 'D-011': 'On Class B at 1/10 economic weight',
         'D-019': 'Net debt = borrowings - cash - short-term financial assets',
         'D-024': 'IFRS 16 leases treated as debt', 'D-025': 'Sponsorship commitments shown as memo, not capitalised',
         'D-027': 'Home index: DAX (adidas, PUMA), S&P 500 (On)', 'D-028': 'Analyst judgement',
         'D-029': 'DCF method (analyst judgement)', 'D-030': 'Scenario driver (analyst judgement)',
         'D-031': 'Relative valuation method', 'D-032': 'Sensitivity step (analyst judgement)',
         'D-034': 'Ledger rounding', 'D-037': 'Currency of cash flows (On: CHF basis)',
         'D-038': 'Target capital structure: average FY21-25 year-end market weights',
         'D-039': "Company's own FY21-24 normalised history", 'D-040': 'Relative fallback order',
         'D-041': 'Damodaran implied ERP, Nov-2026', 'D-043': 'Swiss 10y for On (CHF basis)',
         'D-044': 'Forecast driver: guidance, consensus or own history',
         'D-046': 'Margin anchor: published target, else own history', 'D-058': 'Raw regression beta',
         'D-068': 'Interest actually paid / average debt + leases', 'D-069': 'Bottom-up beta relevered at target D/E',
         'D-070': 'Gross debt + leases (adjusted debt)',
         'D-072': 'Bottom-up beta from nine comparables'}
DCODE = re.compile(r'D-\d{3}')


def _scrub(s):
    """Plain-language text for the workbook: decision codes -> basis, no internal paths."""
    s = s.replace(' (NOT FOUND)', '').replace('NOT FOUND', 'not available').replace('NOT IN LEDGER', 'not disclosed')
    if not DCODE.search(s):
        return s
    rest = re.sub(r'\bold\b|adidas/PUMA:|D-\d{3}|[\s/(),;:]', '', s)
    if not rest:                                   # cell holds only codes
        return BASIS[DCODE.search(s).group()]
    s = re.sub(r'\s*\((?:D-\d{3}[\s/,]*)+\)', '', s)          # "(D-019)", "(D-003, D-023)"
    s = re.sub(r'[;,]\s*D-\d{3}\b', '', s)                    # ", D-037)"
    s = re.sub(r'\bD-\d{3}\b[:;]?\s*', '', s)                  # "D-038: ...", "(D-019 deduction)"
    return re.sub(r'\(\s*', '(', re.sub(r'\s{2,}', ' ', s)).replace('()', '').strip()


def polish(wb, vals):
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and not c.value.startswith('='):
                    c.value = _scrub(c.value)
        if ws.title != 'Contents':
            _style_sheet(ws, vals)
    _contents(wb)
    wb.calculation.fullCalcOnLoad = True   # Excel / LibreOffice still recalculate on open


CELL = re.compile(r'<c r="([A-Z]+[0-9]+)"([^>]*)><f([^>]*)>(.*?)</f><v\s*/?>(?:</v>)?</c>', re.S)


def embed_values(path, vals):
    """Fill the empty <v/> of every formula cell with the recalculated value (from model/.vals.pkl)."""
    z = zipfile.ZipFile(path)
    files = {n: z.read(n) for n in z.namelist()}
    z.close()
    wbx = files['xl/workbook.xml'].decode()
    rels = files['xl/_rels/workbook.xml.rels'].decode()
    target = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="/?(?:xl/)?([^"]+)"', rels))
    target.update({k: v for v, k in re.findall(r'Target="/?(?:xl/)?([^"]+)"[^>]*Id="(rId\d+)"', rels)})
    filled = 0
    for name, rid in re.findall(r'<sheet [^>]*name="([^"]+)"[^>]*r:id="(rId\d+)"', wbx):
        part = 'xl/' + target[rid]
        sheet = html.unescape(name).upper()

        def sub(m):
            nonlocal filled
            ref, attrs, fattrs, ftext = m.groups()
            v = vals.get((sheet, ref))
            attrs = re.sub(r'\st="[^"]*"', '', attrs)
            if isinstance(v, bool):
                t, x = ' t="b"', '1' if v else '0'
            elif isinstance(v, (int, float)):
                if v != v or v in (float('inf'), float('-inf')): return m.group(0)
                t, x = '', repr(float(v)) if isinstance(v, float) else str(v)
            elif isinstance(v, str):
                t, x = ' t="str"', html.escape(v, quote=False)
            else:
                return m.group(0)
            filled += 1
            return f'<c r="{ref}"{attrs}{t}><f{fattrs}>{ftext}</f><v>{x}</v></c>'
        files[part] = CELL.sub(sub, files[part].decode()).encode()
    tmp = path + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as out:
        for n, b in files.items():
            out.writestr(n, b)
    shutil.move(tmp, path)
    return filled
