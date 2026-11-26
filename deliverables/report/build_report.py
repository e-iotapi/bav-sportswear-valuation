"""Builds deliverables/BAV_Sportswear_Valuation_Report.docx.

Text: written for the group from findings/SYNTHESIS.md (every number traces there, to
model/.vals.pkl or to data/facts.csv). Figures: deliverables/report/figures (make_figures.py).
Format: academic-writing skill spec (Times New Roman, single spacing, A4, 1-inch margins,
built-in Heading styles, APA 7 reference list, native Word equations).

Run: .venv/bin/python deliverables/report/build_report.py
"""
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
from docx.shared import Pt, Inches, RGBColor

ROOT = Path(__file__).resolve().parents[2]
FIG = ROOT / 'deliverables' / 'report' / 'figures'
OUT = ROOT / 'deliverables' / 'BAV_Sportswear_Valuation_Report.docx'
FONT = 'Times New Roman'

doc = Document()
sec = doc.sections[0]
sec.page_height, sec.page_width = Inches(11.69), Inches(8.27)
for side in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'):
    setattr(sec, side, Inches(1))


def set_font(style, size, bold=False, italic=False):
    style.font.name = FONT
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = italic
    style.font.color.rgb = RGBColor(0, 0, 0)
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rfonts.set(qn(a), FONT)
    for a in ('w:asciiTheme', 'w:hAnsiTheme', 'w:cstheme', 'w:eastAsiaTheme'):
        if rfonts.get(qn(a)) is not None:
            del rfonts.attrib[qn(a)]


normal = doc.styles['Normal']
set_font(normal, 12)
normal.paragraph_format.line_spacing = 1.0
normal.paragraph_format.space_after = Pt(4)
for name, size, bold, italic in (('Heading 1', 14, True, False), ('Heading 2', 14, False, True), ('Title', 15, True, False)):
    st = doc.styles[name]
    set_font(st, size, bold=bold, italic=italic)
    st.paragraph_format.space_before = Pt(10 if name == 'Heading 1' else 6)
    st.paragraph_format.space_after = Pt(4)
    st.paragraph_format.keep_with_next = True
cap = doc.styles['Caption']
set_font(cap, 12, italic=False)
cap.paragraph_format.space_after = Pt(8)

# footer page number
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
for tag, text in (('begin', None), (None, 'PAGE'), ('end', None)):
    r = fp.add_run()
    if tag:
        el = OxmlElement('w:fldChar')
        el.set(qn('w:fldCharType'), tag)
    else:
        el = OxmlElement('w:instrText')
        el.set(qn('xml:space'), 'preserve')
        el.text = text
    r._r.append(el)
    r.font.name = FONT
    r.font.size = Pt(10)


FIGS = ['revenue', 'porter', 'margins', 'dupont', 'roic', 'eva', 'wc', 'fcf', 'wacc', 'scenarios', 'sens', 'peers', 'football']
TABS = ['summary', 'pestle', 'swot', 'space', 'guidance', 'acct', 'quality', 'mix', 'ratios', 'coc', 'forecast', 'sens', 'reverse']


def smart(t):
    """Curly apostrophes; {F:label}/{T:label} become figure/table numbers (order in FIGS/TABS)."""
    t = re.sub(r'\{([FT]):(\w+)\}', lambda m: str((FIGS if m[1] == 'F' else TABS).index(m[2]) + 1), t)
    return t.replace("'", '’')


def para(text, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=None, bold=False, italic=False, after=None):
    p = doc.add_paragraph()
    p.alignment = align
    if indent:
        p.paragraph_format.first_line_indent = Inches(0.5)
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    r = p.add_run(smart(text))
    r.bold, r.italic = bold, italic
    if size:
        r.font.size = Pt(size)
    return p


def h1(t):
    doc.add_heading(smart(t), level=1)


def h2(t):
    doc.add_heading(smart(t), level=2)


fig_no = [0]
tab_no = [0]


def figure(fname, label, caption, width=6.2):
    fig_no[0] += 1
    assert FIGS.index(label) + 1 == fig_no[0], (label, fig_no[0])
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(FIG / fname), width=Inches(width))
    c = doc.add_paragraph(style='Caption')
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.add_run(f'Figure {fig_no[0]}. ').italic = True
    c.add_run(smart(caption))


def shade(cell, hexcolor):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{hexcolor}"/>'))


def table(label, caption, header, rows, widths=None, size=9.5, note=None):
    tab_no[0] += 1
    assert TABS.index(label) + 1 == tab_no[0], (label, tab_no[0])
    c = doc.add_paragraph(style='Caption')
    c.alignment = WD_ALIGN_PARAGRAPH.LEFT
    c.paragraph_format.keep_with_next = True
    c.paragraph_format.space_after = Pt(2)
    c.add_run(f'Table {tab_no[0]}. ').italic = True
    c.add_run(smart(caption))
    t = doc.add_table(rows=1 + len(rows), cols=len(header))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate([header] + rows):
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.text = ''
            pp = cell.paragraphs[0]
            pp.paragraph_format.space_after = Pt(0)
            pp.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
            r = pp.add_run(smart(str(val)))
            r.font.size = Pt(size)
            if i == 0:
                shade(cell, 'E7E6E6')
            if widths:
                cell.width = Inches(widths[j])
    if note:
        n = doc.add_paragraph()
        n.paragraph_format.space_after = Pt(8)
        r = n.add_run(smart(note))
        r.font.size = Pt(9)
        r.italic = True
    else:
        doc.add_paragraph().paragraph_format.space_after = Pt(2)


M = 'http://schemas.openxmlformats.org/officeDocument/2006/math'


def mr(t, plain=False):
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if plain else ''
    return f'<m:r>{sty}<m:t xml:space="preserve">{t}</m:t></m:r>'


def mf(num, den):
    return f'<m:f><m:num>{num}</m:num><m:den>{den}</m:den></m:f>'


def msub(base, sub):
    return f'<m:sSub><m:e>{base}</m:e><m:sub>{sub}</m:sub></m:sSub>'


def equation(inner, number):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.tab_stops.add_tab_stop(Inches(6.27), alignment=2)
    omath = parse_xml(f'<m:oMathPara xmlns:m="{M}"><m:oMath>{inner}</m:oMath></m:oMathPara>')
    p._p.append(omath)
    r = p.add_run(f'\t({number})')
    return p


# ------------------------------------------------------------------ title page
for _ in range(5):
    doc.add_paragraph()
t = doc.add_paragraph(style='Title')
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
t.add_run('Valuing Three Sportswear Brands: adidas AG, PUMA SE and On Holding AG')
para('Business Analysis and Valuation: Group Project Report', indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, after=18)
para('Course instructor: Dr. Mohit Kumar', indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
para('Group: [group number and member names]', indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
para('Valuation date: 25 November 2026 (closing prices of 24 November 2026)', indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, after=24)
para('Data: annual reports FY2021 to FY2025 and 2026 interim results of each company, market prices and '
     'peer filings. All figures are in the reporting currency of each company (EUR for adidas and PUMA, '
     'CHF for On) unless stated. Per-share values are in the listing currency (EUR for adidas and PUMA, USD for On).',
     indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# ------------------------------------------------------------------ executive summary
h1('Executive Summary')
para("We value three listed sportswear companies that report under IFRS with a calendar year: the two German "
     "incumbents adidas and PUMA, and the Swiss challenger On. Their paths since 2021 could hardly differ more. "
     "On has grown revenue by 42.8% a year from CHF 724.6m to CHF 3,014.0m. adidas grew 4.0% a year and recovered "
     "from the end of its Yeezy partnership. PUMA grew 1.8% a year before a reset in 2025. That year revenue "
     "dropped 13.1% and the company reported an adjusted EBIT loss of EUR 165.6m (adidas AG, 2026a; On Holding AG, "
     "2026a; PUMA SE, 2026a).")
para("Our verdicts combine a free-cash-flow-to-firm (FCFF) model, weighted 70%, with a peer-multiple cross-check, "
     "weighted 30%. On screens as a Buy with 23.5% upside. adidas is a Hold: its value of EUR 144.63 sits 14.0% "
     "below the market price, just inside our 15% band. PUMA is a Sell at 17.0% below the price, and its value "
     "depends heavily on a margin recovery that has not happened yet. Table {T:summary} gives the numbers and Figure {F:revenue} shows "
     "how far revenue has moved apart since 2021.")
table('summary', 'Valuation summary at the 24 November 2026 close',
      ['', 'adidas (EUR)', 'PUMA (EUR)', 'On (USD)'],
      [['Share price', '168.15', '23.05', '31.48'],
       ['Scenario-weighted DCF value', '149.38', '22.31', '45.99'],
       ['Relative value (peer multiples)', '133.53', '11.74', '22.24'],
       ['Final value (70% DCF, 30% relative)', '144.63', '19.14', '38.86'],
       ['Upside or downside', '−14.0%', '−17.0%', '+23.5%'],
       ['WACC', '7.33%', '7.73%', '5.31% (CHF)'],
       ['Signal (Buy ≥ +15%, Sell ≤ −15%)', 'Hold', 'Sell', 'Buy']],
      widths=[2.6, 1.2, 1.2, 1.2],
      note='Source: group valuation model (Summary sheet), built from the company filings cited in the text.')
figure('fig01_indexed_revenue.png', 'revenue', 'Revenue in EUR, indexed with FY2021 set to 100. On revenue is translated at ECB annual average rates. '
       'PUMA FY2024 to FY2025 exclude the discontinued PUMA United business, so its series breaks in FY2024.')

# ------------------------------------------------------------------ 1 introduction
h1('1. Introduction and Approach')
para("The three firms share an industry, an accounting framework and a December year end, so their statements line "
     "up period by period. Nike was left out for this reason, since its year ends in May, although we still use its "
     "filing as a peer (Nike, Inc., 2026). Our window covers FY2021 to FY2025, plus the 2026 half-year and third-quarter "
     "results. On listed in September 2021, so this is the longest common history available.")
para("We follow the four-step framework of the course. Strategy analysis comes first, then accounting analysis, "
     "then financial analysis, and finally prospective analysis and valuation. Every number in the model is linked to "
     "a page in a company document, and the model reproduces each balance sheet and cash-flow statement as a check. "
     "We value adidas and PUMA in euro. We value On in Swiss francs, the currency of its cash flows, and convert the "
     "result into US dollars at the spot rate for comparison with its New York share price.")

# ------------------------------------------------------------------ 2 strategy
h1('2. Industry and Strategy Analysis')
h2('2.1 Five forces and generic strategy')
para("The five forces describe the branded athletic footwear and apparel industry as a whole, so we give one "
     "score per force rather than one per company. Rivalry is the strongest force, and we score it 5 out of 5. Nike "
     "still dominates, with 61% of its brand revenue sold through wholesale (Nike, Inc., 2026), while ASICS, HOKA, "
     "ANTA and New Balance compete for the same running and lifestyle shelf space. Buyer power is moderate (3). Large "
     "retailers can refuse stock and push for discounts, but brands are building their own direct channels. Supplier "
     "power is also moderate (3) because production is outsourced to many Asian manufacturers. The threat of entry "
     "scores 3. Brand building and athlete deals are costly, yet On and HOKA show that a focused running brand can "
     "still reach scale. Substitutes score 3, since spending can move to casual fashion but performance products "
     "keep a functional edge. Figure {F:porter} sets out the scores.")
para("The three firms face the same forces but are exposed to them differently. PUMA is the most open to buyer "
     "power, because wholesale partners took most of its sales and it had to leave weaker retailers during 2025 "
     "(PUMA SE, 2026a). On, being smaller, depends more on a few sourcing partners.")
figure('fig12_porter_space.png', 'porter', 'Industry five-forces scores (left) and company SPACE matrix positions (right). '
       'Scores are the group\'s judgement based on the filings, where 1 means weak pressure and 5 strong pressure.', width=6.0)
para("All three firms pursue differentiation rather than cost leadership. They charge a premium for brand, design "
     "and athlete credibility, and they invest heavily in demand creation: marketing was 12.4% of sales at adidas "
     "and 12.5% at On in FY2025. In value-chain terms, the margin is earned in design, marketing and distribution, "
     "since manufacturing is bought in. That is why channel choices matter so much. Direct-to-consumer sales gave "
     "41.8% of On's revenue in FY2025, against 40.0% at adidas and 32.4% at PUMA.")

h2('2.2 PESTLE analysis')
para("The PESTLE scan in Table {T:pestle} sets each external factor against the three firms separately, because the same "
     "factor does not hit them with the same force. The last column states what we did with the factor in the model, "
     "so that the scan feeds the valuation rather than standing beside it.")
table('pestle', 'PESTLE analysis by company and its use in the valuation',
      ['Factor', 'adidas', 'PUMA', 'On', 'Use in the valuation'],
      [['Political',
        'US import tariffs raised 2025 costs. Refunds of about EUR 200m followed in 2026',
        'Tariff refunds of EUR 45.2m in 2026 (H1 and Q3 combined)',
        'Refund of CHF 52.6m in Q3 2026 lifted gross margin to 72.6%, or 66.9% without it',
        'Refunds removed from run-rate margins for all three'],
       ['Economic',
        'Currency-neutral sales +11% in 9M 2026, but Europe only +2%',
        'Currency-adjusted sales −8.1% in FY2025. A further low to mid-single-digit decline guided for 2026',
        'CHF per EUR fell from 1.081 (2021) to 0.937 (2025). Functional currency of the parent moved to USD from 2026. FX loss of CHF 173.2m in FY2025',
        'Demand cycle sets near-term growth. On valued in CHF, then converted to USD at spot'],
       ['Social',
        'Second favourite teen footwear brand at 14%, far behind Nike at 46%',
        'Not in the top three of the teen survey. Brand desirability named as a problem by management',
        'Rides running participation and premium lifestyle demand. DTC reached 41.8% of sales',
        'Brand heat can turn quickly, so growth fades towards the terminal rate'],
       ['Technological',
        'Performance running and football franchises drive 2026 growth',
        'Football and NITRO running are the main product bets',
        'Proprietary technology and the LightSpray process support premium prices',
        'Launch and imitation risk sits in the scenario range'],
       ['Legal',
        'German customs provision EUR 228m. South African customs claim of ZAR 1,871m (about EUR 96m) with no provision',
        'No material quantified case in the filings',
        'Dual-class shares give founders 56.1% of votes. Files a 20-F with the US SEC',
        'adidas claims treated as a contingent risk. Governance noted for On'],
       ['Environmental',
        'Sustainability targets disclosed. Cost not quantified',
        'Sustainability targets disclosed. Cost not quantified',
        'Sustainability targets disclosed. Cost not quantified',
        'No separate adjustment made']],
      widths=[0.85, 1.45, 1.35, 1.5, 1.1], size=8.5,
      note='Sources: adidas AG (2026a, 2026b), PUMA SE (2026a, 2026b), On Holding AG (2026a, 2026c) and Piper Sandler (2025).')
para("Three points come out of the scan. First, the political factor is the most direct. All three firms booked US "
     "tariff refunds in 2026, and if left in place they would push this year's margins above a level that can be "
     "repeated. We strip them from every forecast. On's third-quarter gross margin shows the size of the effect, "
     "since it falls by almost six points once the refund is removed (On Holding AG, 2026c).")
para("Second, the economic factor works through different channels. For adidas and PUMA it is mainly demand, and the "
     "two are moving in opposite directions. For On it is mainly currency. A weaker euro against the franc flatters "
     "On's growth when measured in euro, while its own results took a CHF 173.2m foreign-exchange loss in FY2025 "
     "(On Holding AG, 2026a). This is why we value On in its own currency and convert only the final value.")
para("Third, the legal and social factors carry more risk for the incumbents. adidas holds a customs provision of "
     "EUR 228m and an unprovided South African claim (adidas AG, 2026a). PUMA's social problem is weak brand demand, "
     "which also explains its wholesale clean-up. The environmental row is thin for all three because none of the "
     "filings puts a cost on it, and we did not invent one.")

h2('2.3 SWOT analysis')
para("Table {T:swot} gives the full SWOT for each company. Internal items (strengths and weaknesses) are drawn from the "
     "financial statements wherever possible, and external items (opportunities and threats) from guidance and the "
     "industry scan above.")
table('swot', 'SWOT analysis by company',
      ['', 'adidas', 'PUMA', 'On'],
      [['Strengths',
        '• Football, Originals and lifestyle franchises\n• Currency-neutral sales +11% and operating profit EUR 2,287m in 9M 2026\n• ROIC of 16.0% against a WACC of 7.33%\n• Beat its initial guidance in FY2023 to FY2025',
        '• Football and performance heritage\n• ANTA holds 29.06% since October 2026, an anchor shareholder\n• Gross margin still 45.0% in FY2025',
        '• Premium, full-price brand with the highest gross margin (62.8%)\n• Revenue growth of 42.8% a year since FY2021\n• ROIC of 30.7% and net cash\n• Beat its opening sales guidance in every year FY2022 to FY2025'],
       ['Weaknesses',
        '• Footwear +1% and Europe +2% in 9M 2026, behind the group\n• Operating cash flow EUR 751m against net income EUR 1,385m in FY2025\n• 177 inventory days and an equity multiplier of 3.41',
        '• Revenue −13.1% and adjusted EBIT −EUR 165.6m in FY2025\n• Net debt 7.4 times adjusted EBITDA\n• Supplier finance about 27% of payables\n• Missed FY2025 EBIT guidance of EUR 520 to 600m',
        '• Footwear is 93.0% of revenue\n• CHF 173.2m currency loss in FY2025\n• Founders hold 56.1% of votes through dual-class shares'],
       ['Opportunities',
        '• Running and full-price DTC, now 40.0% of sales\n• Management mentions a low double-digit margin for 2028\n• EUR 1bn share buyback completed in 9M 2026',
        '• Channel reset away from low-quality wholesale\n• ANTA know-how in China, not yet proven\n• Capex cut to below EUR 150m in 2026',
        '• Apparel sales up from CHF 101.0m to CHF 169.9m in FY2025\n• DTC sales up from CHF 942.8m to CHF 1,260.5m\n• Targets for 2029: sales above CHF 5.6bn and EBITDA margin above 22%'],
       ['Threats',
        '• Promotional market and US tariffs\n• No more Yeezy profit (about EUR 300m in FY2023 and EUR 200m in FY2024)\n• EUR 7,897m of sponsorship commitments\n• Customs cases in Germany and South Africa',
        '• Rival innovation in running and football\n• EBIT loss of EUR 80 to 130m guided for 2026\n• Goodwill test rate of 8.9% to 9.6% leaves thin headroom\n• Deferred tax write-down of EUR 216.2m',
        '• HOKA, ASICS and Nike compete for the same runner\n• Tariff refund of CHF 52.6m flatters 2026\n• Smaller scale makes it more dependent on a few suppliers'],
       ],
      widths=[1.0, 1.75, 1.75, 1.75], size=8.5,
      note='Sources: adidas AG (2024, 2026a, 2026b), PUMA SE (2026a, 2026b), On Holding AG (2026a, 2026b, 2026c) and the group valuation model (Ratios sheet).')
para("Read across the rows, the SWOT shows three different situations. adidas has the strengths of a large brand that "
     "has recovered. Its weaknesses, though, sit in cash conversion and in its core footwear business. These are "
     "the very areas a buyer of the shares would want to see improve. The removal of Yeezy profit and the sponsorship commitments are "
     "threats that the reported income statement does not show (adidas AG, 2024, 2026a).")
para("PUMA's table is weighted towards the bottom half. Its strengths are real but mostly about heritage and "
     "ownership. Its weaknesses are measured in the accounts: falling sales, an operating loss and debt that "
     "has risen fast (PUMA SE, 2026a). Its opportunities depend on the reset working, and the 2026 loss guidance "
     "suggests that this will take time (PUMA SE, 2026b).")
para("On has the strongest internal position but the narrowest one. Nearly all its revenue comes from shoes, and its "
     "opportunities in apparel and own stores are still small in absolute terms. Apparel grew by about two thirds in "
     "FY2025, yet it remains below 6% of sales (On Holding AG, 2026a). We therefore treat its 2029 targets as "
     "management ambition and let the forecast reach them only in part.")

h2('2.4 SPACE matrix')
para("For the SPACE matrix we score four dimensions from the evidence above and average them on each axis, as the "
     "course prescribes:")
equation(mr('X') + mr('=') + mr('CA', True) + mr('+') + mr('IS', True) + mr(',   ') + mr('Y') + mr('=') + mr('ES', True) + mr('+') + mr('FS', True), 1)
para("Here CA is competitive advantage, IS industry strength, ES environmental stability and FS financial strength. "
     "Each dimension is scored on a scale of 1 to 5, and CA and ES take a negative sign. Table {T:space} sets out each score with the evidence "
     "behind it.")
table('space', 'SPACE matrix scores and evidence',
      ['Dimension', 'adidas', 'PUMA', 'On'],
      [['Financial strength (FS)',
        '+4. Net debt 1.2 times adjusted EBITDA, interest cover 6.6x, but free cash flow −EUR 369m in FY2025',
        '+1. Net debt 7.4 times adjusted EBITDA, interest cover −0.7x, free cash flow −EUR 773.4m',
        '+4. Net cash, interest cover 12.7x, free cash flow CHF 211.0m'],
       ['Competitive advantage (CA)',
        '−2. Strong franchises and gross margin of 51.6%, held back by soft footwear',
        '−4. Gross margin of 45.0% and falling, weak brand desirability',
        '−2. Gross margin of 62.8%, but a narrow product range'],
       ['Environmental stability (ES)',
        '−3. Tariffs, currency swings and promotions',
        '−3. Same industry pressures',
        '−3. Same industry pressures'],
       ['Industry strength (IS)',
        '+4. Branded sportswear still grows and earns premium returns',
        '+4. Same industry',
        '+4. Same industry'],
       ['Position (X, Y)', '(2, 1)', '(0, −2)', '(2, 1)'],
       ['Posture', 'Aggressive', 'Defensive', 'Aggressive'],
       ['Strategic implication', 'Invest in performance and profitable channels', 'Repair brand and cash generation before expanding', 'Scale innovation and distribution while keeping margin discipline']],
      widths=[1.4, 1.65, 1.6, 1.6], size=8.5,
      note='Scores are the group\'s judgement. Evidence from the group valuation model (Ratios sheet) and the filings cited in the text.')
para("ES and IS take the same score for all three firms because they describe the industry, which is consistent with "
     "our single five-forces score. The difference between the firms therefore comes from CA and FS. adidas and On "
     "land at (2, 1), an aggressive posture backed by strong brands and sound balance sheets. Their routes are "
     "different, though. adidas earns its position through scale and leverage, while On earns it through margin and "
     "cash. PUMA lands at (0, −2) because its financial strength collapsed in 2025. A defensive posture means "
     "cutting costs and repairing the balance sheet first, which is exactly what its capex cut and wholesale clean-up "
     "do (PUMA SE, 2026b).")
para("A BCG portfolio plot was not possible, since none of the firms discloses relative market share by category. We "
     "therefore describe the portfolio in words: On's shoes earned CHF 2,804.4m in FY2025 against CHF 169.9m from "
     "apparel, so apparel is still a small question mark next to a core star.")

h2('2.5 Management credibility and market view')
para("Table {T:guidance} sets each company's earlier guidance against its latest update and the outcome, using only "
     "figures printed in the reports and releases we cite. adidas guides cautiously and then beats. In February 2023 it "
     "expected an operating loss of EUR 700m. It later cut the expected loss to EUR 450m and then EUR 100m, and it "
     "finished with a profit of EUR 268m (adidas AG, 2024). For FY2025 it first guided to EUR 1.7 to 1.8bn and reported EUR 2,056m "
     "(adidas AG, 2026a). The October 2026 raise to about EUR 2.5bn includes a tariff refund of about EUR 200m. Not all "
     "of the latest beat is therefore operating (adidas AG, 2026b).")
table('guidance', 'Guidance against outcome',
      ['Company and year', 'Earlier guidance', 'Latest update', 'Outcome'],
      [['adidas FY2023', 'Operating loss of EUR 700m (9 Feb 2023)', 'Loss of EUR 450m, then EUR 100m', 'Operating profit EUR 268m'],
       ['adidas FY2024', 'Operating profit of about EUR 500m', 'Not used', 'Operating profit EUR 1,337m'],
       ['adidas FY2025', 'EUR 1.7 to 1.8bn (5 Mar 2025)', 'About EUR 2.0bn (21 Oct 2025)', 'Operating profit EUR 2,056m'],
       ['adidas FY2026', 'About EUR 2.3bn', 'About EUR 2.5bn, incl. about EUR 200m tariff refund', 'Nine months: EUR 2,287m'],
       ['PUMA FY2025', 'Adjusted EBIT EUR 520 to 600m, sales up low to mid single digits', 'EBIT loss, sales down low double digits (Q2)', 'Adjusted EBIT −EUR 165.6m, reported −EUR 357.2m, sales −8.1% currency-adjusted'],
       ['PUMA FY2026', 'EBIT loss of EUR 50 to 150m, capex about EUR 200m', 'EBIT loss of EUR 80 to 130m, capex below EUR 150m', 'Pending'],
       ['On FY2026', 'Gross margin at least 65%', 'About 66%, adjusted EBITDA margin 19.5% to 20.0% kept', 'Pending']],
      widths=[1.2, 1.8, 1.8, 1.5], size=9,
      note='Sources: adidas AG (2024, 2026a, 2026b), PUMA SE (2026a, 2026b) and On Holding AG (2026c). On figures exclude the CHF 52.6m tariff refund.')
para("PUMA's record runs the other way. It guided an adjusted EBIT of EUR 520 to 600m for FY2025 and replaced the "
     "guide at the half year. It then reported an adjusted loss of EUR 165.6m (PUMA SE, 2026a). It has since narrowed its 2026 "
     "EBIT loss range to EUR 80 to 130m (PUMA SE, 2026b). On raised its 2026 gross margin outlook to about 66% from at "
     "least 65% on a comparable basis (On Holding AG, 2026c). We take two lessons from this record. adidas's habit of "
     "guiding low makes its 2026 guide a fair base for our first forecast year. PUMA's miss is one reason to demand a "
     "wider margin of safety on its recovery.")
para("Brand evidence fits the financial story but should be treated as colour only. In the autumn 2025 US teen survey "
     "of 10,969 students, adidas was the favourite footwear brand of 14% against Nike's 46% (Piper Sandler, 2025). "
     "Neither PUMA nor On reached the top three. On's newest targets are ambitious: sales above CHF 5.6bn by 2029, a "
     "gross margin above 65% and an adjusted EBITDA margin above 22% (On Holding AG, 2026b).")

# ------------------------------------------------------------------ 3 accounting
h1('3. Accounting Analysis')
para("We worked through the six-step checklist of the course for each company. We read the auditor's report, the key "
     "audit matters, the policy notes, the provisions and the off-balance-sheet commitments. We then looked for the red "
     "flags the course lists, such as receivables or inventory growing faster than sales, or profit that does not turn "
     "into cash. Table {T:acct} collects the items that matter most for valuation.")
table('acct', 'Accounting items that matter for valuation',
      ['Company', 'Item', 'Amount', 'Why it matters'],
      [['adidas', 'Yeezy sell-off (revenue FY22 to FY24)', 'about EUR 1,200m, 750m, 650m', 'Non-recurring profit of about EUR 300m (FY23) and 200m (FY24)'],
       ['adidas', 'Cash flow from operations vs net income, FY25', 'EUR 751m vs EUR 1,385m', 'Inventory +17% and receivables +9% against sales +5%'],
       ['adidas', 'Sponsorship commitments (off balance sheet)', 'EUR 7,897m', '2.5 times adjusted EBITDA, a quasi-debt'],
       ['adidas', 'German customs provision', 'EUR 228m (FY25)', 'Key audit matter since FY24'],
       ['PUMA', 'Supplier finance', 'EUR 311.5m (FY25)', 'About 27% of payables, inflates payable days'],
       ['PUMA', 'Factoring of receivables', 'EUR 269.7m (FY24) to 59.7m (FY25)', 'Flattered FY24 operating cash, reversed in FY25'],
       ['PUMA', 'Impairment-test discount rate', '8.9% to 9.6% after tax', 'Above our 7.73% WACC, thin headroom'],
       ['PUMA', 'Deferred tax asset write-down', 'EUR 216.2m (FY25)', 'Not a key audit matter despite its size'],
       ['On', 'Share-based compensation', 'CHF 198.5m (FY21) to 62.6m (FY25)', 'Added back in company adjusted EBITDA'],
       ['On', 'Foreign-exchange loss below EBIT', 'CHF 173.2m (FY25)', 'Net income fell while EBIT rose 78%'],
       ['On', 'Dual-class shares', 'Founders hold 56.1% of votes', 'Governance discount for minority holders']],
      widths=[0.7, 2.0, 1.6, 1.9], size=9,
      note='Sources: adidas AG (2024, 2026a), PUMA SE (2026a) and On Holding AG (2026a).')
para("adidas shows the clearest earnings-quality issue of the three. In FY2025 it reported net income of EUR 1,385m but "
     "generated only EUR 751m of operating cash, because inventory grew 17% and receivables 9% while sales rose 5% "
     "(adidas AG, 2026a). The pattern continued in the first half of 2026. Earlier years carry their own noise. The "
     "Yeezy inventory was sold off between 2023 and 2024 and added profit that will not repeat (adidas AG, 2024), and "
     "the auditor changed from KPMG to PwC in FY2023. We do not treat these as signs of manipulation, but they show "
     "why a single year's profit is a poor base for a forecast.")
para("PUMA's main issue is working capital that looks better than it is. Supplier finance made up about 27% of its "
     "payables in FY2025, and factoring lifted operating cash by roughly EUR 128m in FY2024 before unwinding by about "
     "EUR 210m in FY2025 (PUMA SE, 2026a). The goodwill test used a discount rate of 8.9% to 9.6%, and its headroom "
     "shrank, while the deferred tax write-down of EUR 216.2m was not flagged as a key audit matter. On's accounts are "
     "cleaner, with an unmodified opinion from PwC in every year and no borrowings. Its adjusted EBITDA of CHF 567.0m, "
     "though, adds back share-based pay and the foreign-exchange loss (On Holding AG, 2026a).")
para("Following the recasting approach of Module 4, we adjusted operating profit for one-off items before using it in "
     "ratios or forecasts. For adidas we added back the restructuring costs of FY2022 and FY2023 and removed the Yeezy "
     "profit of FY2023 and FY2024. For PUMA we added back EUR 191.6m of one-time costs in FY2025. For all three we "
     "stripped the 2026 tariff refunds. Leases stay on the balance sheet under IFRS 16 and are treated as debt in every "
     "model, which keeps the three firms comparable. Sponsorship commitments are shown as a risk but are not capitalised, "
     "because they are executory contracts. The recast adjusted EBIT for FY2025 is EUR 2,056.0m for adidas, minus EUR "
     "165.6m for PUMA and CHF 377.0m for On.")
para("Accruals give a second test of earnings quality. We measure them as net income minus operating cash flow, "
     "divided by average total assets, so a positive figure means profit ran ahead of cash (Table {T:quality}). The "
     "worst readings line up with the inventory build of FY2022, when adidas held 184 days of stock and On 269. adidas "
     "posted accruals of 5.3% of assets that year and On 21.7%. Both reversed as the stock was sold, which pushed cash "
     "above profit in FY2023 and FY2024. adidas turned positive again in FY2025 at 3.1%, the year its inventory rose "
     "17%. PUMA's accruals were negative in each of the last three years, but its cash was helped by factoring and "
     "supplier finance, so the cash figure itself needs care. On's cash has exceeded its profit in every year since "
     "FY2023.")
table('quality', 'Accruals and cash conversion, FY2022 to FY2025',
      ['Measure', 'FY2022', 'FY2023', 'FY2024', 'FY2025'],
      [['adidas: accruals / average assets', '5.3%', '−13.4%', '−10.7%', '3.1%'],
       ['PUMA: accruals / average assets', '0.1%', '−4.4%', '−5.1%', '−4.4%'],
       ['On: accruals / average assets', '21.7%', '−10.3%', '−13.5%', '−6.0%'],
       ['adidas: operating cash flow / net income', '−0.75x', 'n.m.', '3.50x', '0.54x'],
       ['PUMA: operating cash flow / net income', '0.99x', '1.81x', '2.03x', 'n.m.'],
       ['On: operating cash flow / net income', '−3.93x', '2.92x', '2.11x', '1.76x']],
      widths=[2.9, 0.85, 0.85, 0.85, 0.85], size=9,
      note='Accruals = net income − operating cash flow. n.m. = net income negative. Source: group valuation model (Recast and Ratios sheets).')

# ------------------------------------------------------------------ 4 financial analysis
h1('4. Financial Analysis')
h2('4.1 Growth and margins')
para("On is the only steady grower in the group. Its revenue rose 68.7%, 46.6%, 29.4% and 30.0% in FY2022 to FY2025. "
     "adidas dipped by 4.8% in FY2023 and then recovered, while PUMA fell 13.1% in FY2025. Margins tell the same story "
     "(Figure {F:margins}). The gross margin ladder is On at 62.8%, adidas at 51.6% and PUMA at 45.0% in FY2025, and PUMA is the "
     "only one moving down. adidas rebuilt its adjusted EBIT margin from 1.4% in FY2023 to 8.3% in FY2025. On reached "
     "12.5%, while PUMA's turned negative at −2.3%.")
figure('fig02_margins.png', 'margins', 'Gross margin and recast adjusted EBIT margin, FY2021 to FY2025.')

h2('4.2 Revenue mix by region, channel and product')
para("Revenue mix explains part of the margin gap (Table {T:mix}). adidas is the most balanced. Europe is its largest "
     "market at 32.8% of revenue, and Greater China, at 14.6% of revenue, earned the highest segment margin at 22.1%. "
     "North America is the weak region at 10.7%. The segments earned EUR 4,669m before EUR 2,613m of central costs and "
     "marketing, which leaves the group operating profit of EUR 2,056m (adidas AG, 2026a). PUMA's regions earn far less. "
     "Its best margin is 13.7% in Middle East, Africa and India, while North America made 3.1% on EUR 1,315.2m of sales. "
     "Segment EBIT of EUR 656.1m, less EUR 305.7m of central costs and EUR 516.0m of central marketing, gives exactly the "
     "adjusted loss of EUR 165.6m. PUMA's loss is therefore a cost-base problem as much as a regional one (PUMA SE, 2026a).")
table('mix', 'Revenue mix in FY2025 (share of revenue)',
      ['', 'adidas', 'PUMA', 'On'],
      [['Regions', 'Europe 32.8%\nNorth America 20.5%\nGreater China 14.6%\nEmerging Markets 14.1%\nLatin America 11.8%\nJapan and South Korea 5.7%',
        'Europe 30.2%\nNorth America 18.0%\nLatin America 16.1%\nMEA and India 12.0%\nRest of Asia-Pacific 10.3%\nGreater China 6.7%\nstichd 6.4%',
        'Americas 57.7% (US 51.4%)\nEMEA 25.3%\nAsia-Pacific 17.0%'],
       ['Channel', 'Wholesale 59.8%\nDTC 40.0%', 'Wholesale 67.6%\nDTC 32.4%', 'Wholesale 58.2%\nDTC 41.8%'],
       ['Product', 'Footwear 57.4%\nApparel 35.3%\nAccessories 7.3%', 'Footwear 56.4%\nApparel 31.9%\nAccessories 11.7%', 'Shoes 93.0%\nApparel 5.6%\nAccessories 1.3%'],
       ['Segment margin range', 'Greater China 22.1% to North America 10.7%', 'MEA and India 13.7% to North America 3.1%', 'Not reported by region'],
       ['Central costs below segments', 'EUR 2,613m', 'EUR 821.7m', 'Not reported']],
      widths=[1.4, 1.75, 1.75, 1.5], size=9,
      note='Sources: adidas AG (2026a), PUMA SE (2026a) and On Holding AG (2026a). DTC = own retail and e-commerce.')
para("On depends on one market and one product. The Americas bring 57.7% of its revenue and the US alone 51.4%, shoes "
     "make up 93.0%, and its largest customer accounts for 11% of sales (On Holding AG, 2026a). All three still sell "
     "mainly through wholesale. Own retail and e-commerce make up 41.8% at On, 40.0% at adidas and 32.4% at PUMA. "
     "Direct sales usually carry a higher gross margin but bring store and lease costs, and PUMA's lower share fits "
     "its lower gross margin.")

h2('4.3 DuPont analysis of return on equity')
para("We split return on equity into its drivers with the three-step DuPont identity, and then into five steps to "
     "separate the tax and interest effects:")
equation(mr('ROE') + mr('=') + mf(mr('NI', True), mr('Sales', True)) + mr('×') + mf(mr('Sales', True), mr('Assets', True)) + mr('×') + mf(mr('Assets', True), mr('Equity', True)), 2)
equation(mr('ROE') + mr('=') + mf(mr('NI', True), mr('PBT', True)) + mr('×') + mf(mr('PBT', True), mr('EBIT', True)) + mr('×') + mf(mr('EBIT', True), mr('Sales', True)) + mr('×') + mf(mr('Sales', True), mr('Assets', True)) + mr('×') + mf(mr('Assets', True), mr('Equity', True)), 3)
para("Average assets and equity are used in the denominators. adidas earned the highest return on equity in FY2025 "
     "at 23.1%, but much of it came from leverage. Its equity multiplier was 3.41 against 1.72 at On, while net margin "
     "was 5.6% and asset turnover 1.21. On's 13.5% return on equity rests on margin and turnover instead, and the "
     "five-step split explains why it is not higher. Its interest burden of 0.54 reflects the CHF 173.2m currency loss "
     "below EBIT rather than any debt. PUMA's return on equity fell to −26.8%, and its tax and interest burdens above "
     "one are artefacts of a pre-tax loss rather than signs of strength (Figure {F:dupont}).")
figure('fig03_dupont.png', 'dupont', 'Return on equity FY2022 to FY2025 (left) and the three DuPont drivers in FY2025 (right). '
       'Net margin is multiplied by ten to share the axis.')
para("Return on invested capital gives a cleaner test of value creation, because it ignores financing. The course "
     "states the rule simply: value is created when the return on investment beats the cost of capital. Figure {F:roic} "
     "shows that adidas (16.0%) and On (30.7%) cleared their cost of capital in FY2025, while PUMA (−2.9%) destroyed "
     "value.")
figure('fig04_roic_wacc.png', 'roic', 'Return on invested capital against each company\'s WACC (dotted lines).')

h2('4.4 Economic value added')
para("Economic value added turns the gap between return and cost of capital into money. We compute it as NOPAT minus "
     "WACC times opening invested capital, holding each firm's current WACC constant across the years (Figure {F:eva}). "
     "On created value in every year, and the amount grew from CHF 47.8m in FY2022 to CHF 257.9m in FY2025. adidas "
     "destroyed EUR 585.0m in FY2023, its weakest year, and then created EUR 871.6m in FY2025 as its margin recovered. "
     "PUMA moved the other way. Its EVA fell from EUR 239.3m in FY2022 to minus EUR 445.8m in FY2025, so one bad year "
     "erased almost all it had built.")
figure('fig13_eva.png', 'eva', 'Economic value added, FY2022 to FY2025: NOPAT less WACC times opening invested capital (grey bars are negative).')
para("Over the four years adidas and On created similar totals of EUR 527.5m and CHF 535.4m. On did it on a revenue "
     "base about one eighth the size of adidas's. PUMA's four-year total was EUR 67.4m. This pattern shapes the terminal "
     "assumptions in Section 6, where the return on new capital equals each firm's average ROIC over the same years.")

h2('4.5 Liquidity, activity and leverage')
para("Working capital is where the incumbents struggle (Figure {F:wc}). adidas held 177 days of inventory at the end of "
     "FY2025, and its cash conversion cycle widened to 128 days. PUMA's cycle jumped to 117 days. On, by contrast, cut "
     "its cycle in each of the last three years, from 246 days in FY2022 to 123 days. PUMA's payable days need care, "
     "since supplier finance props them up. Leverage confirms the split in Table {T:ratios}. PUMA's net debt including leases "
     "reached 7.4 times adjusted EBITDA, as current borrowings rose from EUR 131.6m to EUR 929.3m, while On holds net "
     "cash even after its lease liabilities.")
figure('fig05_wc_leverage.png', 'wc', 'Cash conversion cycle in days (left) and net debt including leases over adjusted EBITDA (right).')
table('ratios', 'Key ratios for FY2025',
      ['Ratio', 'adidas', 'PUMA', 'On'],
      [['Current ratio', '1.32', '1.18', '2.71'],
       ['Quick ratio', '0.68', '0.54', '2.13'],
       ['Inventory days (DIO)', '177', '187', '137'],
       ['Cash conversion cycle (days)', '128', '117', '123'],
       ['Net debt incl. leases / adj. EBITDA', '1.23x', '7.41x', '−0.99x (net cash)'],
       ['Interest cover (adj. EBIT / finance cost)', '6.6x', '−0.7x', '12.7x'],
       ['Equity ratio', '30.2%', '27.3%', '57.6%'],
       ['Operating cash flow / net income', '0.54x', 'n.m.', '1.77x']],
      widths=[2.9, 1.1, 1.1, 1.3], note='Source: group valuation model (Ratios sheet). Year-end balances.')

h2('4.6 Cash-flow analysis')
para("Free cash flow after lease payments separates the three firms most clearly (Figure {F:fcf}). On has produced positive "
     "free cash flow since FY2023, reaching CHF 211.0m in FY2025. adidas swings with its inventory. It produced EUR 1,953m "
     "in FY2021 but minus EUR 1,805m in FY2022, the year it also paid EUR 2,500m for share buybacks and EUR 610m in "
     "dividends, and minus EUR 369m in FY2025. PUMA burned EUR 773.4m in FY2025, and its earlier figures were helped by "
     "factoring. We read the incumbents' cash flows as the main check on their reported recoveries.")
figure('fig06_fcf.png', 'fcf', 'Free cash flow after lease payments, FY2021 to FY2025 (grey bars are negative).')

# ------------------------------------------------------------------ 5 cost of capital
h1('5. Cost of Capital')
para("We estimate the cost of equity with the capital asset pricing model and combine it with the after-tax cost of "
     "debt at target weights. The slides set these as exercises rather than printing the equations, so we state the "
     "standard forms used:")
equation(msub(mr('k'), mr('e')) + mr('=') + msub(mr('r'), mr('f')) + mr('+') + mr('β') + mr('×') + mr('ERP', True), 4)
equation(mr('WACC', True) + mr('=') + mf(mr('E'), mr('D+E')) + msub(mr('k'), mr('e')) + mr('+') + mf(mr('D'), mr('D+E')) + msub(mr('k'), mr('d')) + mr('(1−t)'), 5)
para("Beta comes from a regression of 96 weekly returns on the DAX for adidas and PUMA and on the S&P 500 for On. We "
     "then pulled the raw betas of 1.27, 1.57 and 1.39 one third of the way towards 1, an adjustment beyond the course "
     "slides that we disclose here. The equity risk premium of 3.79% is the implied premium for November 2026 "
     "(Damodaran, 2026), one of the three estimation methods the course discusses. The risk-free rate is the ten-year "
     "government yield in the currency of the cash flows, 3.33% for the euro and 0.53% for the Swiss franc. Debt "
     "weights use the average market-value capital structure at the FY2021 to FY2025 year ends, which avoids letting "
     "PUMA's depressed share price inflate its debt weight (Table {T:coc} and Figure {F:wacc}).")
table('coc', 'Cost of capital inputs',
      ['Input', 'adidas', 'PUMA', 'On'],
      [['Raw beta (R²)', '1.27 (0.39)', '1.57 (0.24)', '1.39 (0.24)'],
       ['Adjusted beta used', '1.18', '1.38', '1.26'],
       ['Risk-free rate / ERP', '3.33% / 3.79%', '3.33% / 3.79%', '0.53% / 3.79%'],
       ['Cost of equity', '7.81%', '8.58%', '5.31%'],
       ['Pre-tax cost of debt / tax rate', '4.33% / 25%', '5.08% / 27%', '2.03% / 20%'],
       ['Target debt weight', '10.49%', '17.51%', '0%'],
       ['WACC', '7.33%', '7.73%', '5.31%']],
      widths=[2.4, 1.3, 1.3, 1.3], note='Source: group valuation model (CostOfCapital sheet) and Damodaran (2026).')
figure('fig07_wacc.png', 'wacc', 'Build-up of the cost of equity (left bar of each pair) and the resulting WACC (right bar).')
para("PUMA's WACC of 7.73% sits 1.5 percentage points below the 8.9% to 9.6% it uses in its own impairment test (PUMA "
     "SE, 2026a). We keep the market-based estimate but treat the gap as a reason for caution. On's low WACC reflects "
     "low Swiss interest rates, and it is matched by a low terminal growth rate of 1.0% in Swiss francs.")

# ------------------------------------------------------------------ 6 DCF
h1('6. Discounted Cash Flow Valuation')
h2('6.1 Forecast and free cash flow')
para("We forecast from the balance sheet of 30 September 2026, with a fourth-quarter stub and explicit years from "
     "2027 to 2030. Free cash flow to the firm follows the definition taught in the course:")
equation(mr('FCFF', True) + mr('=') + mr('EBIT', True) + mr('(1−T)') + mr('−') + mr('(Capex−Depreciation)', True) + mr('−') + mr('ΔNoncash WC', True), 6)
para("Lease payments are also deducted, since leases count as debt. The 2026 figures come from company guidance and "
     "published consensus. adidas guides to an operating profit of about EUR 2.5bn, from which we remove the tariff "
     "refund (adidas AG, 2026b). PUMA's 2026 and 2027 figures follow its published analyst consensus, and On's 2026 "
     "sales of CHF 3,515m are the midpoint of its guidance (On Holding AG, 2026c). After 2027, growth fades towards the "
     "terminal rate and margins glide to a steady-state level (Table {T:forecast}). For adidas this is its FY2025 margin of 8.29%. "
     "For PUMA it is its pre-reset FY2021 to FY2024 average of 7.38%. For On it is the 22% adjusted EBITDA target "
     "from its Investor Day less its depreciation ratio, which gives 17.77% (On Holding AG, 2026b).")
table('forecast', 'Forecast drivers (base case)',
      ['Driver', 'FY25A', '2026E', '2027E', '2028E', '2029E', '2030E'],
      [['adidas revenue growth', '4.8%', '8.8%', '7.0%', '5.8%', '4.5%', '3.3%'],
       ['adidas adj. EBIT margin', '8.3%', '8.5%', '9.2%', '9.0%', '8.6%', '8.3%'],
       ['PUMA revenue growth', '−13.1%', '−5.3%', '5.3%', '4.4%', '3.6%', '2.8%'],
       ['PUMA adj. EBIT margin', '−2.3%', '−1.4%', '2.6%', '4.2%', '5.8%', '7.4%'],
       ['On revenue growth', '30.0%', '16.6%', '14.0%', '10.8%', '7.5%', '4.3%'],
       ['On adj. EBIT margin', '12.5%', '14.5%', '15.0%', '15.9%', '16.8%', '17.8%']],
      widths=[1.9, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7], size=9, note='Source: group valuation model (DCF sheet).')
para("Growth in the terminal period must be paid for by reinvestment. The course links the two through the identity")
equation(mr('g') + mr('=') + mr('Reinvestment rate', True) + mr('×') + mr('Return on capital', True), 7)
para("We set the return on new capital equal to each firm's average return on invested capital for FY2022 to FY2025: "
     "8.73% for adidas, 8.31% for PUMA and 20.40% for On. With terminal growth of 2.0%, 2.0% and 1.0%, the implied "
     "reinvestment rates are about 23%, 24% and 5% of after-tax operating profit. The terminal value blends a Gordon "
     "growth value and an exit EV/EBITDA multiple in equal parts.")

h2('6.2 Results, scenarios and sensitivity')
para("The base-case value per share is EUR 148.05 for adidas, EUR 21.97 for PUMA and USD 45.60 for On. The terminal "
     "value carries a large share of enterprise value: 78.5% for adidas, 87.5% for On and 90.7% for PUMA, whose near-term "
     "cash flows are weak. Because of this dependence, we ran downside, base and upside scenarios with weights of 25%, "
     "50% and 25%, and Figure {F:scenarios} shows the results. On's downside value of USD 36.25 is still above its price. adidas "
     "reaches the price only in the upside case, and PUMA's range runs from EUR 10.01 to EUR 35.30.")
figure('fig08_scenarios.png', 'scenarios', 'Blended DCF value per share in the downside, base and upside scenarios, against the share price '
       'and the probability-weighted value.')
para("Figure {F:sens} varies the two inputs that move value most. Across WACC of plus or minus one point and terminal growth "
     "of 1% to 3%, the adidas Gordon value ranges from EUR 110 to EUR 194. A one-point change in the steady-state margin moves its blended value "
     "between EUR 131.52 and EUR 164.59. For PUMA the same margin test gives EUR 17.54 to 26.40, which spans the price. "
     "That is the single assumption we would ask a reader to question first.")
figure('fig09_sensitivity.png', 'sens', 'Gordon-growth value per share for each WACC and terminal growth pair (the centre cell is the base case).', width=6.3)
para("Table {T:sens} widens the test to the operating margin, shifted in every forecast year and in the terminal year, "
     "next to a one-point change in WACC. Each point of margin is worth about EUR 20.40 per share for adidas, roughly 15% "
     "of its Gordon value. For PUMA it is worth EUR 5.29, close to a third of its value, which is why the margin path "
     "decides the PUMA case. On behaves differently. A point of margin moves its value by only about USD 3.00, while a "
     "one-point fall in WACC lifts it from USD 53.73 to USD 69.99.")
table('sens', 'Gordon value per share when the margin or the WACC moves',
      ['Company', 'Margin −2 pp', 'Margin −1 pp', 'Base', 'Margin +1 pp', 'Margin +2 pp', 'WACC −1 pp', 'WACC +1 pp'],
      [['adidas (EUR)', '96.71', '117.11', '137.50', '157.90', '178.29', '174.81', '111.94'],
       ['PUMA (EUR)', '6.09', '11.38', '16.67', '21.96', '27.24', '24.38', '11.27'],
       ['On (USD)', '47.70', '50.72', '53.73', '56.75', '59.76', '69.99', '43.62']],
      widths=[1.1, 0.75, 0.75, 0.7, 0.75, 0.75, 0.75, 0.75], size=9,
      note='Margin shifts apply to every forecast year and the terminal year at the base WACC. Source: group valuation model (Sensitivity sheet).')
para("The discount rate is therefore the input that matters most for On. An earlier version of our model discounted its "
     "Swiss-franc cash flows at a US-dollar WACC with 2.0% growth. On that basis the Gordon value is USD 28.29, below "
     "the share price. We dropped that version because it mixes currencies, but a reader should know that the On "
     "result leans on the low Swiss rate.")

h2('6.3 Reverse DCF: what the price assumes')
para("A reverse DCF asks what the share price already assumes. We hold WACC and terminal growth at the base case. We "
     "then solve for the single change in margin, or in revenue growth, that makes our Gordon enterprise value equal "
     "the market's (Table {T:reverse}). For adidas, the market value needs either a 2030 margin of 9.8% against our 8.3%, or "
     "revenue growth of 10.6% a year to 2030 against our 5.9%. The margin route is the more plausible, since it sits "
     "close to the low double-digit margin management mentions for 2028, and this is why we hold rather than sell.")
table('reverse', 'Reverse DCF: what the market price implies',
      ['Company', 'Market EV (m)', 'Base DCF EV, Gordon (m)', 'Implied 2030 margin (base)', 'Implied revenue growth a year, 2025 to 2030 (base)'],
      [['adidas', 'EUR 33,797', 'EUR 28,513', '9.8% (8.3%)', '10.6% (5.9%)'],
       ['PUMA', 'EUR 5,677', 'EUR 4,737', '8.6% (7.4%)', '7.1% (2.1%)'],
       ['On', 'CHF 8,224', 'CHF 14,459', '10.4% (17.8%)', 'Below 4.5% (10.5%)']],
      widths=[0.9, 1.1, 1.3, 1.4, 1.6], size=9,
      note='One input moves at a time. Market EV is market equity plus net debt including leases. Source: group valuation model (ReverseDCF sheet).')
para("PUMA's price needs an 8.6% margin in 2030, above its best year in the last five (8.2% in FY2021). The "
     "alternative is growth of 7.1% a year from a business that shrank 13.1% in FY2025. Both look demanding. On is the opposite case. Its price "
     "implies a 2030 margin of 10.4%, below the 12.5% it earned in FY2025, or growth below 4.5% a year, the bottom of our "
     "grid. The market is pricing On as if its margin falls or its growth fades soon, and our Buy rests on expecting "
     "neither.")

# ------------------------------------------------------------------ 7 relative
h1('7. Relative Valuation')
para("We cross-check the DCF against six listed peers: Nike, ASICS, Deckers, Lululemon, Amer Sports and ANTA (Nike, "
     "Inc., 2026). We follow the four tests the course sets for multiples. Enterprise-value multiples are used for "
     "firm values and price multiples for equity, leases are excluded from both sides, and the median limits the pull "
     "of outliers. Forward consensus for the peers is not freely available, so peer multiples are trailing while our "
     "subjects use 2026 estimates. That mismatch, and mixed US GAAP and IFRS bases, weaken the test.")
figure('fig10_peers.png', 'peers', 'Peer EV/EBITDA and P/E multiples against adidas and On on 2026 estimates (the dotted line marks the peer median).')
para("The peer median is 9.2 times EV/EBITDA and 14.5 times earnings. adidas trades above both at 10.9 and 19.3 times, "
     "and On at 13.3 and 21.6 times, so the relative values fall below the market prices: EUR 133.53 for adidas and "
     "USD 22.24 for On. On's PEG ratio of 0.41 suggests its premium is earned by growth, although the course warns that "
     "PEG does not fully control for growth. PUMA's 2026 EBITDA is too small for a meaningful multiple, so we apply the "
     "peer median to its 2027 estimate, which gives EUR 11.74. The two methods disagree for On. The DCF credits its "
     "growth and cash generation, while peers that grow far more slowly anchor the multiples, and the relative "
     "valuation assumes the market prices those peers correctly.")

# ------------------------------------------------------------------ 8 recommendation
h1('8. Recommendation and Risks')
para("Figure {F:football} brings the methods together. Each bar shows the value range from one approach, and the final value "
     "weights the scenario DCF at 70% and the relative value at 30%.")
figure('fig11_football.png', 'football', 'Value per share by method against the share price and the final value.', width=6.4)
para("On is a Buy, with a final value of USD 38.86 against a price of USD 31.48. It is the only firm whose returns "
     "comfortably exceed its cost of capital, and it carries no debt. The case rests on its margin targets, however, "
     "and footwear is still 93.0% of revenue. The third-quarter tariff refund of CHF 52.6m also flatters 2026 (On "
     "Holding AG, 2026c), and founders control the votes.")
para("adidas is a Hold at EUR 144.63, 14.0% below the price. The turnaround is real, and revenue grew 9.9% in the "
     "first nine months of 2026 (adidas AG, 2026b). The market price, though, already assumes margins above the FY2025 "
     "level of 8.3%, while cash conversion lags profit and EUR 7,897m of sponsorship commitments sit off the balance "
     "sheet. If management reaches the low double-digit margin it mentions for 2028, the value would rise towards the "
     "price, so we stop short of a Sell.")
para("PUMA is a Sell at EUR 19.14, 17.0% below the price. Its leverage, its loss-making 2026 guidance and its "
     "dependence on a margin recovery that its own plan places only slightly above mid-single digits all point the "
     "same way (PUMA SE, 2026a). ANTA's 29.06% stake gives a strategic floor, and the scenario range is wide, so the "
     "signal is fragile. We would revisit it once PUMA shows two quarters of margin repair.")

# ------------------------------------------------------------------ 9 limitations
h1('9. Limitations')
para("Several limits apply. The steady-state margins and terminal growth rates are judgements, and terminal value "
     "makes up between 78% and 91% of enterprise value. Our beta adjustment and the 70/30 weighting are choices beyond "
     "the course slides. Peer multiples are trailing and drawn from different accounting regimes. The 2026 consensus "
     "figures for adidas and PUMA predate their third-quarter results, and neither company published third-quarter "
     "cash flows. The Swiss risk-free rate comes from a market quote of 25 November 2026, since the central bank series "
     "has no observation for the valuation date. Brand survey data is colour, not evidence of value. Finally, PUMA's "
     "revenue series breaks in FY2024 because of the discontinued PUMA United business, so its five-year growth rate "
     "mixes two bases.")

# ------------------------------------------------------------------ references
h1('References')
refs = [
    ('adidas AG. (2024). ', 'Annual report 2023', '. https://res.cloudinary.com/confirmed-web/image/upload/v1714487129/adidas-group/investors/financial-publications/2023/2023_annual_report_adidas_EN_final_cctsob.pdf'),
    ('adidas AG. (2026a). ', 'Annual report 2025', '. https://res.cloudinary.com/confirmed-web/image/upload/v1790580010/adidas-group/investors/financial-publications/2025/FY/2025_annual_report_adidas_EN_kpmxtm.pdf'),
    ('adidas AG. (2026b, October 29). ', 'adidas achieves record results in the third quarter of 2026', ' [Press release]. https://res.cloudinary.com/confirmed-web/image/upload/v1793254983/adidas-group/investors/financial-publications/2026/Q3/EN/adidas_AG_Q3_2026_Results_EN_Final_g9q4fz.pdf'),
    ('Damodaran, A. (2026). ', 'Implied equity risk premiums by month', ' [Data set]. NYU Stern School of Business. https://pages.stern.nyu.edu/~adamodar/pc/implprem/ERPbymonth.xlsx'),
    ('Nike, Inc. (2026). ', 'Form 10-K for the fiscal year ended May 31, 2026', '. U.S. Securities and Exchange Commission. https://investors.nike.com/sec-filings/all-sec-filings/content/0000320187-26-000088/nke-20260531.htm'),
    ('On Holding AG. (2026a). ', 'Annual report 2025', ' (Exhibit 99.3). https://investors.on-running.com/files/doc_financials/2025/ar/Ex-99-3_Annual-Report_FY2025-1.pdf'),
    ('On Holding AG. (2026b, September 22). ', 'Investor Day 2026', ' [Slide presentation]. https://s21.q4cdn.com/241001792/files/doc_events/2026/Sep/25/On-Investor-Day-2026.pdf'),
    ('On Holding AG. (2026c, November 10). ', 'On reports results for the third quarter and nine-month period ended September 30, 2026', ' [Press release]. https://investors.on-running.com/news/news-details/2026/On-Reports-Results-for-the-Third-Quarter-and-Nine-Month-Period-Ended-September-30-2026/default.aspx'),
    ('Piper Sandler. (2025). ', 'Taking stock with teens: Fall 2025', ' [Infographic]. https://www.pipersandler.com/sites/default/files/document/TS_Fall25_Infographic.pdf'),
    ('PUMA SE. (2026a). ', 'Annual report 2025', '. https://about.puma.com/sites/default/files/financial-report/2025/puma-annual-report-2025-en_1.pdf'),
    ('PUMA SE. (2026b, October 30). ', 'PUMA Q3 2026 sales performance improves sequentially – FY 2026 outlook updated', ' [Press release]. https://about.puma.com/sites/default/files/financial-report/2026/puma-q3-2026-release-eng-final.pdf'),
]
for a, title, rest in refs:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Inches(0.5)
    p.paragraph_format.first_line_indent = Inches(-0.5)
    p.paragraph_format.space_after = Pt(4)
    p.add_run(smart(a))
    p.add_run(smart(title)).italic = True
    p.add_run(smart(rest))

doc.core_properties.author = ''
doc.core_properties.title = 'Valuing Three Sportswear Brands'
doc.save(OUT)
print('saved', OUT, 'figures', fig_no[0], 'tables', tab_no[0], 'references', len(refs))
