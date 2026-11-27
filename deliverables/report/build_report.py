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
from docx.shared import Pt, Inches, RGBColor, Cm

ROOT = Path(__file__).resolve().parents[2]
FIG = ROOT / 'deliverables' / 'charts' / 'png'
OUT = ROOT / 'deliverables' / 'BAV_Sportswear_Valuation_Report.docx'
FONT = 'Times New Roman'
BODY_PT = 9.5  # table body text size

import sys
sys.path.insert(0, str(ROOT / 'deliverables' / 'docs'))
import make_doc_template as T  # noqa: E402  design template (D-056): fonts, colours, section openers, tables

doc = T.new_doc()
T.header_footer(doc, 'adidas · PUMA · On', 'Equity valuation')

FIGS = ['revenue', 'porter', 'space', 'margins', 'dupont_eq', 'dupont_trend', 'roic', 'eva', 'ccc', 'leverage', 'fcf', 'wacc', 'scenarios', 'sens', 'peers', 'football']
TABS = ['summary', 'pestle', 'swot', 'space', 'guidance', 'acct', 'quality', 'mix', 'ratios', 'coc', 'forecast', 'sens']


def smart(t):
    """Curly apostrophes; {F:label}/{T:label} become figure/table numbers (order in FIGS/TABS)."""
    t = re.sub(r'\{([FT]):(\w+)\}', lambda m: str((FIGS if m[1] == 'F' else TABS).index(m[2]) + 1), t)
    return t.replace("'", '’')


def para(text, **_):
    p = T.spacing(T.body(doc, smart(text)), 0, 4, 1.15)  # template body, slightly tighter for the 20-page cap
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p


def h1(t):
    m = re.match(r'(\d+)\.\s+(.*)', t)
    num, title = (m[1], m[2]) if m else (None, t)
    if num:
        h = T.h1(doc, num, smart(title))
        doc.paragraphs[-2].paragraph_format.space_before = Pt(10)  # tighter than the template's 18 pt (20-page cap)
        return h
    lab = doc.add_paragraph()  # unnumbered openers (summary, references): same rule and label, no number
    lab.paragraph_format.keep_with_next = True
    T.pborder(lab, 'top', T.INK, 6, space=10)
    T.run(lab, 'OVERVIEW' if t.startswith('Exec') else 'SOURCES', face=T.HEAD, size=7.5, bold=True, color=T.ORANGE)
    T.spacing(lab, 10, 4, 1.0)
    h = doc.add_paragraph(style='Heading 1')
    h.paragraph_format.keep_with_next = True
    T.run(h, smart(t).upper(), face=T.DOT, size=22, bold=True)
    return T.spacing(h, 0, 10, 1.05)


def h2(t):
    return T.h2(doc, smart(t))


fig_no = [0]
tab_no = [0]


def figure(fname, label, caption, width=6.2):
    fig_no[0] += 1
    assert FIGS.index(label) + 1 == fig_no[0], (label, fig_no[0])
    T.figure(doc, FIG / fname, f'Figure {fig_no[0]}', smart(caption), width_cm=min(T.TEXT_W, width * 2.54 * 0.72))
    doc.paragraphs[-2].paragraph_format.keep_with_next = True
    doc.paragraphs[-2].alignment = WD_ALIGN_PARAGRAPH.CENTER


def table(label, caption, header, rows, widths=None, size=9.5, note=None):
    tab_no[0] += 1
    assert TABS.index(label) + 1 == tab_no[0], (label, tab_no[0])
    cm = None
    if widths:
        k = T.TEXT_W / sum(widths)
        cm = [w * k for w in widths]
    wordy = any(len(str(c)) > 24 for r in rows for c in r[1:])  # text tables stay left-aligned
    T.table(doc, f'Table {tab_no[0]}', smart(caption), [smart(h) for h in header],
            [[smart(str(c)) for c in r] for r in rows], widths=cm,
            numeric_from=len(header) if wordy else 1, source=smart(note) if note else None)
    t = doc.tables[-1]
    if label != 'summary':  # body cells up from the template's 9 pt for readability; Table 1 keeps its look
        for r in t.rows[1:]:
            for c in r.cells:
                for cp in c.paragraphs:
                    for rn in cp.runs:
                        rn.font.size = Pt(BODY_PT)
    t._tbl.getprevious().get_or_add_pPr()  # caption paragraph sits right before the table
    from docx.text.paragraph import Paragraph
    Paragraph(t._tbl.getprevious(), doc._body).paragraph_format.keep_with_next = True
    if len(rows) <= 12:  # short tables stay on one page: every row but the last keeps with the next
        for r in t.rows[:-1]:
            for c in r.cells:
                for cp in c.paragraphs:
                    cp.paragraph_format.keep_with_next = True
    if not note:
        T.spacing(doc.add_paragraph(), 0, 6, 1.0)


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
    p.paragraph_format.tab_stops.add_tab_stop(Cm(T.TEXT_W), alignment=2)
    omath = parse_xml(f'<m:oMathPara xmlns:m="{M}"><m:oMath>{inner}</m:oMath></m:oMathPara>')
    p._p.append(omath)
    T.run(p, f'\t({number})')
    return p


# ------------------------------------------------------------------ cover
T.cover(doc, 'Equity valuation · Sportswear', '29 November 2026', ['Valuing', 'the race'],
        'Valuing three sportswear brands: adidas AG, PUMA SE and On Holding AG',
        [('Course', 'Business Analysis & Valuation'), ('Instructor', 'Dr. Mohit Kumar'),
         ('Valuation date', '25 Nov 2026 (24 Nov closes)'), ('Group', '[group number and names]')])
note = T.body(doc, 'Data: annual reports FY2021 to FY2025 and 2026 interim results of each company, market prices and '
              'peer filings. Figures are in each company\'s reporting currency (EUR for adidas and PUMA, CHF for On) '
              'unless stated. Per-share values are in the listing currency (EUR for adidas and PUMA, USD for On).')
for r in note.runs:
    r.font.size = T.Pt(8.5)
    r.font.color.rgb = T.RGBColor.from_string(T.MUTED)
T.spacing(note, 14, 0, 1.25)

# ------------------------------------------------------------------ executive summary
h1('Executive Summary')
doc.paragraphs[-2].paragraph_format.page_break_before = True
para("We value three listed sportswear companies that report under IFRS with a calendar year: the two German "
     "incumbents adidas and PUMA, and the Swiss challenger On. Their paths since 2021 could hardly differ more. "
     "On has grown revenue by 42.8% a year from CHF 724.6m to CHF 3,014.0m. adidas grew 4.0% a year and recovered "
     "from the end of its Yeezy partnership. PUMA grew 1.8% a year before a reset in 2025. That year revenue "
     "dropped 13.1% and the company reported an adjusted EBIT loss of EUR 165.6m (adidas AG, 2026a; On Holding AG, "
     "2026a; PUMA SE, 2026a).")
para("We value each company in two ways: a free-cash-flow-to-firm (FCFF) model weighted across three scenarios, "
     "and a peer-multiple cross-check. Table {T:summary} sets both values beside the share price. The DCF puts On at "
     "USD 42.84, 36.1% above its price. adidas comes out at EUR 143.86, 14.4% below the price, and PUMA at EUR 20.07, "
     "12.9% below. The peer multiples give lower values for all three. PUMA's value depends heavily on a margin "
     "recovery that has not happened yet. Figure {F:revenue} shows how far revenue has moved apart since 2021.")
table('summary', 'Valuation summary at the 24 November 2026 close',
      ['', 'adidas (EUR)', 'PUMA (EUR)', 'On (USD)'],
      [['Share price', '168.15', '23.05', '31.48'],
       ['Scenario-weighted DCF value', '143.86', '20.07', '42.84'],
       ['Relative value (peer multiples)', '133.53', '11.74', '22.24'],
       ['DCF value against price', '−14.4%', '−12.9%', '+36.1%'],
       ['Relative value against price', '−20.6%', '−49.1%', '−29.3%'],
       ['WACC', '7.64%', '8.32%', '5.80% (CHF)']],
      widths=[2.6, 1.2, 1.2, 1.2],
      note='Source: group valuation model (BAV_Sportswear_Model.xlsx), Summary sheet, built from the company filings cited in the text.')
figure('fig01.png', 'revenue', 'Revenue in EUR, FY2021 to FY2025, indexed with FY2021 set to 100. On revenue is translated at ECB annual average rates, '
       'and the end labels give each FY2025 index and the average growth a year. PUMA FY2024 and FY2025 exclude the discontinued '
       'PUMA United business, so they are not fully comparable with earlier years.', width=4.6)

# ------------------------------------------------------------------ 1 introduction
h1('1. Introduction and Approach')
para("The three firms share an industry, an accounting framework and a December year end, so their statements line "
     "up period by period. Nike was left out for this reason, since its year ends in May, although we still use its "
     "filing as a peer (Nike, Inc., 2026). Our window covers FY2021 to FY2025, plus the 2026 half-year and third-quarter "
     "results. On listed in September 2021, so this is the longest common history available.")
para("The analysis follows the four-step framework of Palepu et al. (2022). Strategy analysis comes first, then "
     "accounting analysis, then financial analysis, and finally prospective analysis and valuation. Every number in the model is linked to "
     "a page in a company document, and the model reproduces each balance sheet and cash-flow statement as a check. "
     "We value adidas and PUMA in euro. We value On in Swiss francs, the currency of its cash flows, and convert the "
     "result into US dollars at the spot rate for comparison with its New York share price.")

# ------------------------------------------------------------------ 2 strategy
h1('2. Industry and Strategy Analysis')
h2('2.1 Five forces and generic strategy')
para("The five forces describe the branded athletic footwear and apparel industry as a whole, in which all three "
     "firms compete. We score each force from 1 (weak pressure) to 5 (strong pressure) and set out the evidence "
     "force by force (Palepu et al., 2022). The scores show how much of the value a brand creates it can keep, and "
     "Figure {F:porter} sums them up.")
para("Rivalry is the strongest force and scores 5. Nike is still the largest brand and sells 61% of its brand revenue "
     "through wholesale (Nike, Inc., 2026). ASICS, HOKA, ANTA and New Balance compete for the same running and "
     "lifestyle shelf space. A brand that falls out of favour must discount to clear its stock. PUMA shows the cost. Its "
     "sales fell 13.1% in FY2025, and management named weak brand desirability and excess stock in its sales channels "
     "as the causes (PUMA SE, 2026a). Rivals also fight through marketing and athlete contracts, which raises the "
     "fixed cost of staying in the race for every player.")
para("Buyer power is moderate and scores 3. Large sports retailers can refuse stock, cancel orders and push for "
     "markdowns. Wholesale still made up 59.8% of revenue at adidas, 67.6% at PUMA and 58.2% at On in FY2025, so "
     "retailers remain the main route to the customer. Two things hold their power down. Retailers need the brands "
     "that consumers ask for, and all three firms are growing their own stores and websites. PUMA is the most "
     "exposed. It sells the largest share through wholesale and left weaker retail partners during 2025 (PUMA SE, "
     "2026a). On deals with fewer accounts, and its largest customer took 11% of its sales (On Holding AG, 2026a).")
para("Supplier power also scores 3. None of the firms owns its factories. Independent manufacturers, mostly in Asia, "
     "make the shoes and clothing, and materials and freight are bought in. There are many such factories, so a brand "
     "can move orders between them, which limits their power. The limit is weaker for On. Its smaller scale and "
     "its own technology tie it more closely to a few partners (On Holding AG, 2026a).")
para("The threat of new entrants scores 3. A global brand needs years of athlete deals, marketing and retail access. "
     "adidas alone had EUR 7,897m of sponsorship commitments at the end of FY2025 (adidas AG, 2026a). The barriers "
     "are not closed, though. On grew from CHF 724.6m of revenue in FY2021 to CHF 3,014.0m in FY2025 (On Holding AG, "
     "2026a), and HOKA followed a similar path. Production is outsourced, so a focused running brand with one strong "
     "product needs little capital to reach scale.")
para("Substitutes score 3. Consumers can spend on casual fashion shoes and clothing, or on other leisure goods, "
     "instead of sportswear. Athleisure has blurred the line between the two, so a change in fashion can move demand "
     "quickly. Performance products, such as running shoes and football boots, keep a functional edge that fashion "
     "goods do not offer, and this caps the threat.")
para("Taken together, the forces explain why returns differ so much inside one industry. Rivalry and buyer power fall "
     "hardest on a brand that has lost consumer pull, because it must discount and accept retailer terms. That was "
     "PUMA's position in 2025. On faces the same rivals but sells at full price, so the forces cost it less today. "
     "Its exposure lies in a narrow supplier base and in the chance that a new running brand repeats its own rise.")
figure('fig12a.png', 'porter', 'Industry five-forces scores, one row per force, where filled dots give the score from 1 (weak pressure) '
       'to 5 (strong pressure). Rivalry, the only force at 5, is highlighted, and substitutes score 3. Scores rest on the evidence '
       'from the filings set out in the text.', width=3.6)
para("All three firms pursue differentiation rather than cost leadership. They charge a premium for brand, design "
     "and athlete credibility, and they invest heavily in demand creation: marketing was 12.4% of sales at adidas "
     "and 12.5% at On in FY2025. PUMA does not report marketing separately: its marketing and own-retail costs "
     "together came to 22.0% of sales (PUMA SE, 2026a). Gross margins point the same way, since a firm that "
     "differentiates must earn well above its production cost: 62.8% at On, 51.6% at adidas and 45.0% at PUMA. "
     "In value-chain terms, the margin is earned in design, marketing and distribution, "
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
     "(On Holding AG, 2026a). This is why we value On in its own currency and convert only the value per share.")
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
        '• Football, Originals and lifestyle franchises\n• Currency-neutral sales +11% and operating profit EUR 2,287m in 9M 2026\n• ROIC of 16.0% against a WACC of 7.64%\n• Beat its initial guidance in FY2023 to FY2025',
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
      note='Sources: adidas AG (2024, 2026a, 2026b), PUMA SE (2026a, 2026b), On Holding AG (2026a, 2026b, 2026c) and the group valuation model (BAV_Sportswear_Model.xlsx), Ratios sheet.')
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
para("The SPACE matrix turns this evidence into a strategic posture for each firm. It suits these three because it "
     "joins the factors they share, industry strength and environmental stability, with financial strength and "
     "competitive advantage, where they differ most. We score the four dimensions and combine them on two axes:")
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
      note='Scores from 1 to 5 based on the evidence shown. Sources: group valuation model (BAV_Sportswear_Model.xlsx), Ratios sheet, and the filings cited in the text.')
para("ES and IS take the same score for all three firms because they describe the industry, which is consistent with "
     "our single five-forces score. The difference between the firms therefore comes from CA and FS. adidas and On "
     "land at (2, 1), an aggressive posture backed by strong brands and sound balance sheets. Their routes are "
     "different, though. adidas earns its position through scale and leverage, while On earns it through margin and "
     "cash. PUMA lands at (0, −2) because its financial strength collapsed in 2025. A defensive posture means "
     "cutting costs and repairing the balance sheet first, which is exactly what its capex cut and wholesale clean-up "
     "do (PUMA SE, 2026b).")
figure('fig12b.png', 'space', 'SPACE matrix position of each company. The x-axis adds industry strength and '
       'competitive advantage, and the y-axis adds financial strength and environmental stability. adidas and On share the '
       'point (2, 1), shown as one split marker.', width=2.4)
para("None of the firms discloses market share by product category, so a BCG plot would rest on guesses. The "
     "revenue split still shows the shape of the portfolio. On's shoes earned CHF 2,804.4m in FY2025 against CHF 169.9m from "
     "apparel, so apparel is still a small question mark next to a core star.")

h2('2.5 Management credibility and market view')
para("Table {T:guidance} sets each company's earlier guidance against its latest update and the outcome. Guidance "
     "matters here because the first forecast year starts from it. adidas guides cautiously and then beats. In February 2023 it "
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
     "least 65% on a comparable basis (On Holding AG, 2026c). This record shapes the forecasts. adidas's habit of "
     "guiding low makes its 2026 guide a fair base for our first forecast year. PUMA's miss is one reason to demand a "
     "wider margin of safety on its recovery.")
para("Brand survey evidence fits the financial story, although it covers only US teenagers. In the autumn 2025 US teen survey "
     "of 10,969 students, adidas was the favourite footwear brand of 14% against Nike's 46% (Piper Sandler, 2025). "
     "Neither PUMA nor On reached the top three. On's newest targets are ambitious: sales above CHF 5.6bn by 2029, a "
     "gross margin above 65% and an adjusted EBITDA margin above 22% (On Holding AG, 2026b).")

# ------------------------------------------------------------------ 3 accounting
h1('3. Accounting Analysis')
para("Accounting analysis follows six steps: identify the key accounting policies, judge how much room management "
     "has to choose, assess how it uses that room, rate the quality of disclosure, look for red flags and undo any "
     "distortion (Palepu et al., 2022). For each company we read the auditor's report, the key audit matters, the "
     "policy notes, the provisions and the off-balance-sheet commitments. We then looked for red flags, such as receivables or inventory growing faster than sales, or profit that does not turn "
     "into cash. Table {T:acct} collects the items that matter most for valuation.")
table('acct', 'Accounting items that matter for valuation',
      ['Company', 'Item', 'Amount', 'Why it matters'],
      [['adidas', 'Yeezy sell-off (revenue FY22 to FY24)', 'about EUR 1,200m, 750m, 650m', 'Non-recurring profit of about EUR 300m (FY23) and 200m (FY24)'],
       ['adidas', 'Cash flow from operations vs net income, FY25', 'EUR 751m vs EUR 1,385m', 'Inventory +17% and receivables +9% against sales +5%'],
       ['adidas', 'Sponsorship commitments (off balance sheet)', 'EUR 7,897m', '2.5 times adjusted EBITDA, a quasi-debt'],
       ['adidas', 'German customs provision', 'EUR 228m (FY25)', 'Key audit matter since FY24'],
       ['PUMA', 'Supplier finance', 'EUR 311.5m (FY25)', 'About 27% of payables, inflates payable days'],
       ['PUMA', 'Factoring of receivables', 'EUR 269.7m (FY24) to 59.7m (FY25)', 'Flattered FY24 operating cash, reversed in FY25'],
       ['PUMA', 'Impairment-test discount rate', '8.9% to 9.6% after tax', 'Above our 8.32% WACC, thin headroom'],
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
para("Before computing ratios or forecasts, we recast operating profit to remove items that will not recur. For adidas we added back EUR 350m of one-off costs in FY2022: "
     "the wind-down of the Russian business, a legal settlement, customs provisions, hyperinflation effects and "
     "restructuring. In FY2023 we added back EUR 340m, mainly about EUR 200m for the strategic review and more than "
     "EUR 140m of donations and related accruals. In the same year we removed about EUR 300m of profit from selling "
     "the remaining Yeezy stock, and in FY2024 a further EUR 200m (adidas AG, 2024). These sales ended once the stock "
     "was gone, so the profit cannot recur. The FY2022 Yeezy profit is not disclosed, so that year is left as it is. "
     "The net effect is plus EUR 350m in FY2022, plus EUR 40m in FY2023 and minus EUR 200m in FY2024.")
para("For PUMA we added back EUR 191.6m of one-time costs in FY2025. Of this, EUR 150.2m relates to its "
     "cost-efficiency programme, including EUR 101.6m of personnel costs, and EUR 41.4m to a goodwill impairment "
     "(PUMA SE, 2026a). Both belong to the 2025 reset rather than to normal trading. A further EUR 35.5m of one-time "
     "costs in the first nine months of 2026 is added back on the same basis. For On we added back CHF 7.2m of costs "
     "expensed for its 2021 stock market listing, a single event. Finally, the US import duties paid in 2025 were "
     "refunded once in the third quarter of 2026 and booked as a reduction in cost of sales. We removed about EUR 200m "
     "at adidas, EUR 29.8m at PUMA and CHF 52.6m at On, since none of it will recur (adidas AG, 2026b; PUMA SE, "
     "2026b; On Holding AG, 2026c).")
para("Two items stay as reported. Leases remain on the balance sheet under IFRS 16, and we treat the lease liability "
     "as debt in every model. At the end of FY2025 it was EUR 2,913m at adidas, EUR 1,228.8m at PUMA and CHF 521.5m "
     "at On. Treating it the same way keeps the firms comparable, whatever their mix of owned and rented stores. "
     "Sponsorship commitments are shown as a risk but not capitalised: EUR 7,897m at adidas, EUR 2,731.6m at PUMA "
     "and CHF 112.7m at On. They are executory contracts. The athlete or club must still perform, and most payments "
     "fall due in later years. The recast adjusted EBIT for FY2025 is EUR 2,056.0m for adidas, minus EUR 165.6m for "
     "PUMA and CHF 377.0m for On.")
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
      note='Accruals = net income − operating cash flow. n.m. = net income negative. Source: group valuation model (BAV_Sportswear_Model.xlsx), Recast and Ratios sheets.')

# ------------------------------------------------------------------ 4 financial analysis
h1('4. Financial Analysis')
h2('4.1 Growth and margins')
para("On is the only steady grower in the group. Its revenue rose 68.7%, 46.6%, 29.4% and 30.0% in FY2022 to FY2025. "
     "adidas dipped by 4.8% in FY2023 and then recovered, while PUMA fell 13.1% in FY2025. Margins tell the same story "
     "(Figure {F:margins}). The gross margin ladder is On at 62.8%, adidas at 51.6% and PUMA at 45.0% in FY2025, and PUMA is the "
     "only one moving down. adidas rebuilt its adjusted EBIT margin from 1.4% in FY2023 to 8.3% in FY2025. On reached "
     "12.5%, while PUMA's turned negative at −2.3%.")
figure('fig02.png', 'margins', 'Gross margin (solid line) and recast adjusted EBIT margin (dashed line), FY2021 to FY2025, one panel '
       'per company. The shaded gap between them is operating costs as a share of revenue.', width=5.8)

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
     "one are artefacts of a pre-tax loss rather than signs of strength (Figures {F:dupont_eq} and {F:dupont_trend}).")
figure('fig03_a.png', 'dupont_eq', 'Three-step DuPont split of return on equity in FY2025: net profit margin times asset turnover '
       'times equity multiplier. Grey bars mark negative values.', width=5.6)
figure('fig03_b.png', 'dupont_trend', 'Net profit margin, asset turnover, equity multiplier and return on equity, FY2022 to FY2025, '
       'one panel per measure.', width=5.6)
para("Return on invested capital gives a cleaner test of value creation, because it ignores financing. Value is "
     "created only when the return on investment beats the cost of capital. Figure {F:roic} "
     "shows that adidas (16.0%) and On (30.7%) cleared their cost of capital in FY2025, while PUMA (−2.9%) destroyed "
     "value.")
figure('fig04.png', 'roic', 'Return on invested capital by year, FY2022 to FY2025, against each company\'s WACC (dashed line). '
       'The pale part of a bar covers the WACC, the dark part is the excess, a dashed outline marks a shortfall, and the '
       'spread over WACC in percentage points is printed under each year.', width=5.8)

h2('4.4 Economic value added')
para("Economic value added turns the gap between return and cost of capital into money. We compute it as NOPAT minus "
     "WACC times opening invested capital, holding each firm's current WACC constant across the years (Figure {F:eva}). "
     "On created value in every year, and the amount grew from CHF 45.9m in FY2022 to CHF 253.9m in FY2025. adidas "
     "destroyed EUR 618.9m in FY2023, its weakest year, and then created EUR 843.8m in FY2025 as its margin recovered. "
     "PUMA moved the other way. Its EVA fell from EUR 221.8m in FY2022 to minus EUR 470.8m in FY2025, so one bad year "
     "more than erased what it had built.")
figure('fig04b.png', 'eva', 'Economic value added in EUR m, FY2022 to FY2025, with a four-year total for each company. On is converted '
       'from CHF at the annual average CHF/EUR rate, so its bars differ from the CHF figures in the text.', width=4.6)
para("Over the four years adidas created EUR 408.6m and On CHF 521.9m. On did it on a revenue base about one eighth "
     "the size of adidas's. PUMA's four-year total was minus EUR 19.5m. This pattern shapes the terminal "
     "assumptions in Section 6, where the return on new capital equals each firm's average ROIC over the same years.")

h2('4.5 Liquidity, activity and leverage')
para("Working capital is where the incumbents struggle (Figure {F:ccc}). adidas held 177 days of inventory at the end of "
     "FY2025, and its cash conversion cycle widened to 128 days. PUMA's cycle jumped to 117 days. On, by contrast, cut "
     "its cycle in each of the last three years, from 246 days in FY2022 to 123 days. PUMA's payable days need care, "
     "since supplier finance props them up. Leverage confirms the split in Table {T:ratios} and Figure {F:leverage}. PUMA's net debt including leases "
     "reached 7.4 times adjusted EBITDA, as current borrowings rose from EUR 131.6m to EUR 929.3m, while On holds net "
     "cash even after its lease liabilities.")
figure('fig05_a.png', 'ccc', 'Cash conversion cycle in days, FY2021 to FY2025: inventory days plus receivable days less payable days. '
       'Hatched segments are payable days, and the components and the resulting cycle are listed at the right of each row.', width=5.2)
figure('fig05_b.png', 'leverage', 'Net debt including leases over adjusted EBITDA, FY2021 to FY2025. Values below zero, in the shaded '
       'band, mean net cash. On has no FY2021 value.', width=4.2)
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
      widths=[2.9, 1.1, 1.1, 1.3], note='Source: group valuation model (BAV_Sportswear_Model.xlsx), Ratios sheet. Year-end balances.')

h2('4.6 Cash-flow analysis')
para("Free cash flow after lease payments separates the three firms most clearly (Figure {F:fcf}). On has produced positive "
     "free cash flow since FY2023, reaching CHF 211.0m in FY2025. adidas swings with its inventory. It produced EUR 1,953m "
     "in FY2021 but minus EUR 1,805m in FY2022, the year it also paid EUR 2,500m for share buybacks and EUR 610m in "
     "dividends, and minus EUR 369m in FY2025. PUMA burned EUR 773.4m in FY2025, and its earlier figures were helped by "
     "factoring. We read the incumbents' cash flows as the main check on their reported recoveries.")
figure('fig06.png', 'fcf', 'Free cash flow after lease payments in EUR m, FY2021 to FY2025, with a five-year total for each company. '
       'On is converted from CHF at the annual average CHF/EUR rate, so its bars differ from the CHF figures in the text.', width=4.6)

# ------------------------------------------------------------------ 5 cost of capital
h1('5. Cost of Capital')
para("The cost of capital is the return investors require, so it is both the hurdle for each firm's investments and "
     "the discount rate for its forecast cash flows. We estimate the cost of equity with the capital asset pricing "
     "model (CAPM) and combine it with the after-tax cost of debt at target weights:")
equation(msub(mr('k'), mr('e')) + mr('=') + msub(mr('r'), mr('f')) + mr('+') + mr('β') + mr('×') + mr('ERP', True), 4)
equation(mr('WACC', True) + mr('=') + mf(mr('E'), mr('D+E')) + msub(mr('k'), mr('e')) + mr('+') + mf(mr('D'), mr('D+E')) + msub(mr('k'), mr('d')) + mr('(1−t)'), 5)
para("Risk-free rate. Each firm is valued in the currency of its cash flows, so the risk-free rate is set in the same "
     "currency. For adidas and PUMA we use the ten-year German government bond (Bund) yield of 3.33%, the benchmark "
     "euro bond with the lowest default risk. For On we use the ten-year Swiss government yield of 0.53%, because "
     "its cash flows are modelled in Swiss francs.")
para("Equity risk premium. We use 3.79%, the implied premium for November 2026 (Damodaran, 2026). An implied premium "
     "is backed out of current share prices and expected cash returns, so it looks forward. A historical average "
     "depends heavily on the period chosen. The same premium applies to all three firms, since all three are listed "
     "in developed markets and sell worldwide.")
para("Beta. Each stock's weekly returns are regressed on a broad market index over two years, which gives 96 weekly "
     "returns up to 24 November 2026. adidas and PUMA are measured against the DAX, their home index. On is measured "
     "against the S&P 500, because its shares trade in New York. Weekly returns avoid the noise of daily prices, and "
     "two years describe the firms as they are now, after the large changes of 2023 to 2025. The betas are 1.27 for "
     "adidas, 1.57 for PUMA and 1.39 for On, used as estimated. R² is 0.39, 0.24 and 0.24, so the index explains "
     "between a quarter and two fifths of each stock's weekly moves. That is normal for single stocks, but it leaves "
     "each beta with a wide error band. Against the Swiss SMI, On's beta is a similar 1.34.")
para("Cost of debt and tax. The pre-tax cost of debt is the risk-free rate plus a credit spread of 1.00% for adidas, "
     "1.75% for PUMA and 1.50% for On. adidas is a large borrower with modest leverage. PUMA's spread is wider "
     "because its net debt reached 7.4 times adjusted EBITDA in FY2025. On has no bank borrowings, so its spread "
     "reflects lease financing. This gives 4.33%, 5.08% and 2.03%. As a check, interest paid in FY2025 divided by "
     "average debt and leases comes to 3.95% at adidas and 5.57% at PUMA, close to our rates. The tax rates are 25% "
     "for adidas, near its FY2025 effective rate of 24.3%, and 27% for PUMA, near the German statutory rate of 27.2%. "
     "For On we use 20%, between Swiss rates and the US federal rate of 21%.")
para("Capital structure. The weights are targets rather than the mix on the valuation date. For each firm we take "
     "the market value of equity and net debt including leases at each year end from FY2021 to FY2025 and average "
     "the five debt weights. This gives 10.49% for adidas, 17.51% for PUMA and 0% for On, which held net cash in every "
     "year. Spot weights on 24 November 2026, using gross debt and leases, would be 17.1%, 43.5% and 7.7%. PUMA's spot "
     "weight is high only because its share price has fallen, and a depressed price should not set the long-run "
     "financing mix. Table {T:coc} and Figure {F:wacc} show the result.")
table('coc', 'Cost of capital inputs',
      ['Input', 'adidas', 'PUMA', 'On'],
      [['Beta (R²), 96 weekly returns', '1.27 (0.39)', '1.57 (0.24)', '1.39 (0.24)'],
       ['Risk-free rate / ERP', '3.33% / 3.79%', '3.33% / 3.79%', '0.53% / 3.79%'],
       ['Cost of equity', '8.15%', '9.30%', '5.80%'],
       ['Pre-tax cost of debt / tax rate', '4.33% / 25%', '5.08% / 27%', '2.03% / 20%'],
       ['Target debt weight', '10.49%', '17.51%', '0%'],
       ['WACC', '7.64%', '8.32%', '5.80%']],
      widths=[2.4, 1.3, 1.3, 1.3], note='Source: group valuation model (BAV_Sportswear_Model.xlsx), CostOfCapital sheet, and Damodaran (2026).')
figure('fig07.png', 'wacc', 'Build-up of the cost of equity and the WACC. The grey segment is the risk-free rate, the coloured segment '
       'is beta times the equity risk premium, the bar end is the cost of equity and the black tick is the WACC. adidas and PUMA '
       'are in EUR and On in CHF.', width=4.8)
para("PUMA's WACC of 8.32% sits 0.6 to 1.3 percentage points below the 8.9% to 9.6% it uses in its own impairment test (PUMA "
     "SE, 2026a). We keep the market-based estimate but treat the gap as a reason for caution. On's low WACC reflects "
     "low Swiss interest rates, and it is matched by a low terminal growth rate of 1.0% in Swiss francs.")

# ------------------------------------------------------------------ 6 DCF
h1('6. Discounted Cash Flow Valuation')
h2('6.1 Forecast and free cash flow')
para("We forecast from the balance sheet of 30 September 2026, with a fourth-quarter stub and explicit years from "
     "2027 to 2030. Free cash flow to the firm is defined as:")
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
      widths=[1.9, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7], size=9, note='Source: group valuation model (BAV_Sportswear_Model.xlsx), DCF sheet.')
para("Growth in the terminal period must be paid for by reinvestment. The two are linked through the identity")
equation(mr('g') + mr('=') + mr('Reinvestment rate', True) + mr('×') + mr('Return on capital', True), 7)
para("We set the return on new capital equal to each firm's average return on invested capital for FY2022 to FY2025: "
     "8.73% for adidas, 8.31% for PUMA and 20.40% for On. With terminal growth of 2.0%, 2.0% and 1.0%, the implied "
     "reinvestment rates are about 23%, 24% and 5% of after-tax operating profit. The terminal value blends a Gordon "
     "growth value and an exit EV/EBITDA multiple in equal parts.")

h2('6.2 Results, scenarios and sensitivity')
para("The base-case value per share is EUR 142.65 for adidas, EUR 19.78 for PUMA and USD 42.55 for On. The terminal "
     "value carries a large share of enterprise value: 77.4% for adidas, 86.2% for On and 89.8% for PUMA, whose near-term "
     "cash flows are weak. Because of this dependence, we ran downside, base and upside scenarios with weights of 25%, "
     "50% and 25%, and Figure {F:scenarios} shows the results. On's downside value of USD 34.12 is still above its price. adidas "
     "reaches the price only in the upside case, and PUMA's range runs from EUR 8.60 to EUR 32.13.")
figure('fig08.png', 'scenarios', 'DCF value per share as a percentage above or below the current share price (dotted line). Each bar '
       'runs from the downside to the upside case, the dot is the base case and the diamond is the probability-weighted value at '
       'weights of 25%, 50% and 25%. On per-share values are in USD.', width=5.4)
para("Figure {F:sens} varies the two inputs that move value most. Across WACC of plus or minus one point and terminal growth "
     "of 1% to 3%, the adidas Gordon value ranges from EUR 105 to EUR 177. A one-point change in the steady-state margin moves its blended value "
     "between EUR 126.73 and EUR 158.58. For PUMA the same margin test gives EUR 15.63 to 23.93, which spans the price. "
     "The PUMA value rests on the margin assumption more than on any other input.")
figure('fig09.png', 'sens', 'Gordon-growth value per share for each WACC and terminal growth pair, one grid per company. The outlined '
       'cell is the base WACC and growth, and the header gives the share price and that base value.', width=6.0)
para("Table {T:sens} widens the test to the operating margin, shifted in every forecast year and in the terminal year, "
     "next to a one-point change in WACC. Each point of margin is worth about EUR 19.34 per share for adidas, roughly 15% "
     "of its Gordon value. For PUMA it is worth EUR 4.82, more than a third of its value, which is why the margin path "
     "decides the PUMA case. On behaves differently. A point of margin moves its value by only about USD 2.70, while a "
     "one-point fall in WACC lifts it from USD 48.28 to USD 61.00.")
table('sens', 'Gordon value per share when the margin or the WACC moves',
      ['Company', 'Margin −2 pp', 'Margin −1 pp', 'Base', 'Margin +1 pp', 'Margin +2 pp', 'WACC −1 pp', 'WACC +1 pp'],
      [['adidas (EUR)', '90.09', '109.42', '128.76', '148.10', '167.44', '161.75', '105.68'],
       ['PUMA (EUR)', '3.63', '8.44', '13.26', '18.08', '22.89', '19.46', '8.77'],
       ['On (USD)', '42.86', '45.57', '48.28', '50.98', '53.69', '61.00', '39.96']],
      widths=[1.1, 0.75, 0.75, 0.7, 0.75, 0.75, 0.75, 0.75], size=9,
      note='Margin shifts apply to every forecast year and the terminal year at the base WACC. Source: group valuation model (BAV_Sportswear_Model.xlsx), Sensitivity sheet.')
para("The discount rate is therefore the input that matters most for On. Its value rests on discounting Swiss-franc "
     "cash flows at a Swiss-franc rate. Discounted instead at a US-dollar WACC of 10.17%, built on the 4.90% US "
     "Treasury yield, with 2.0% growth, the same cash flows give a Gordon value of USD 26.65, below the share price. "
     "A dollar rate does not match franc cash flows, so the franc basis stays the base case.")

# ------------------------------------------------------------------ 7 relative
h1('7. Relative Valuation')
para("We cross-check the DCF against six listed peers: Nike, ASICS, Deckers, Lululemon, Amer Sports and ANTA (Nike, "
     "Inc., 2026). Four tests guide the choice of multiples. Enterprise-value multiples are used for "
     "firm values and price multiples for equity, leases are excluded from both sides, and the median limits the pull "
     "of outliers. Forward consensus for the peers is not freely available, so peer multiples are trailing while our "
     "subjects use 2026 estimates. That mismatch, and mixed US GAAP and IFRS bases, weaken the test.")
figure('fig10.png', 'peers', 'EV/EBITDA and P/E for six peers on trailing figures, with adidas and On highlighted on 2026 estimates. '
       'The dotted line in each panel marks the peer median.', width=4.6)
para("The peer median is 9.2 times EV/EBITDA and 14.5 times earnings. adidas trades above both at 10.9 and 19.3 times, "
     "and On at 13.3 and 21.6 times, so the relative values fall below the market prices: EUR 133.53 for adidas and "
     "USD 22.24 for On. On's PEG ratio of 0.41 suggests its premium is earned by growth, although PEG "
     "does not fully control for growth. PUMA's 2026 EBITDA is too small for a meaningful multiple, so we apply the "
     "peer median to its 2027 estimate, which gives EUR 11.74. The two methods disagree for On. The DCF credits its "
     "growth and cash generation, while peers that grow far more slowly anchor the multiples, and the relative "
     "valuation assumes the market prices those peers correctly.")

# ------------------------------------------------------------------ 8 recommendation
h1('8. Valuation Results and Risks')
para("Figure {F:football} brings the methods together. Each bar shows the value range from one approach against the "
     "share price, except PUMA's relative value, which is a single point, and Table {T:summary} sets the scenario-weighted DCF value beside the relative value.")
figure('fig11.png', 'football', 'Value per share by method against the share price (dotted line), in EUR for adidas and PUMA and USD '
       'for On. PUMA\'s relative value is a single point: it made a loss, so only its 2027 EV/EBITDA estimate is used.', width=6.0)
para("For On, the DCF value of USD 42.84 is 36.1% above the price of USD 31.48, while the relative value of USD 22.24 "
     "is 29.3% below it. On is the only firm whose returns comfortably exceed its cost of capital, and it carries no "
     "debt. The DCF case rests on its margin targets, however, and footwear is still 93.0% of revenue. The "
     "third-quarter tariff refund of CHF 52.6m also flatters 2026 (On Holding AG, 2026c), and founders control the votes.")
para("For adidas, the DCF value of EUR 143.86 is 14.4% below the price and the relative value of EUR 133.53 is 20.6% "
     "below it. The turnaround is real, and revenue grew 9.9% in the first nine months of 2026 (adidas AG, 2026b). "
     "Even so, only a steady-state margin about two points above the FY2025 level of 8.3% brings the Gordon value "
     "close to the price (Table {T:sens}). Cash conversion also lags profit, and EUR 7,897m of sponsorship commitments "
     "sit off the balance sheet. If management reaches the low double-digit margin it mentions for 2028, the value "
     "would rise towards the price.")
para("For PUMA, the DCF value of EUR 20.07 is 12.9% below the price and the relative value of EUR 11.74 is 49.1% below "
     "it. Its leverage, its loss-making 2026 guidance and its dependence on a margin recovery that its own plan places "
     "only slightly above mid-single digits all weigh on value (PUMA SE, 2026a). ANTA's 29.06% stake gives a "
     "strategic floor, and the scenario range of EUR 8.60 to EUR 32.13 is wide. Two quarters of margin repair would "
     "be the first sign that the recovery has started.")

# ------------------------------------------------------------------ 9 limitations
h1('9. Limitations')
para("Several limits apply. The steady-state margins and terminal growth rates are judgements, and terminal value "
     "makes up between 77% and 90% of enterprise value. The betas rest on two years of weekly data, with R² between "
     "0.24 and 0.39. Peer multiples are trailing and drawn from different accounting regimes. The 2026 consensus "
     "figures for adidas and PUMA predate their third-quarter results, and neither company published third-quarter "
     "cash flows. The Swiss risk-free rate comes from a market quote of 25 November 2026, since the central bank series "
     "has no observation for the valuation date. The brand survey covers US teenagers only. Finally, PUMA's "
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
    ('Palepu, K. G., Healy, P. M., & Peek, E. (2022). ', 'Business analysis and valuation: IFRS edition', ' (6th ed.). Cengage Learning EMEA.'),
    ('Piper Sandler. (2025). ', 'Taking stock with teens: Fall 2025', ' [Infographic]. https://www.pipersandler.com/sites/default/files/document/TS_Fall25_Infographic.pdf'),
    ('PUMA SE. (2026a). ', 'Annual report 2025', '. https://about.puma.com/sites/default/files/financial-report/2025/puma-annual-report-2025-en_1.pdf'),
    ('PUMA SE. (2026b, October 30). ', 'PUMA Q3 2026 sales performance improves sequentially – FY 2026 outlook updated', ' [Press release]. https://about.puma.com/sites/default/files/financial-report/2026/puma-q3-2026-release-eng-final.pdf'),
]
for a, title, rest in refs:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Cm(1), Cm(-1)
    T.run(p, smart(a), size=9)
    T.run(p, smart(title), size=9, italic=True)
    T.run(p, smart(rest), size=9)
    T.spacing(p, 0, 3, 1.1)

doc.core_properties.author = ''
doc.core_properties.title = 'Valuing Three Sportswear Brands'
doc.save(OUT)
print('saved', OUT, 'figures', fig_no[0], 'tables', tab_no[0], 'references', len(refs))
