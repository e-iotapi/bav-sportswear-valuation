#!/usr/bin/env python3
"""Build the presentation deck (Slides artifact files) from the valuation model.

Chart slides use slide_charts.py (the template's chart style); every plotted number is
read from model/.vals.pkl with the same cell references as deliverables/report/make_figures.py,
so slides and report figures always agree. Text figures repeat the verified report numbers.

Run: .venv/bin/python deliverables/slides/build_deck.py   -> writes deliverables/slides/deck/project/
"""
import json
import pickle
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import slide_charts as sc  # noqa: E402

V = pickle.load(open(ROOT / 'model' / '.vals.pkl', 'rb'))
OUT = HERE / 'deck' / 'project'
TPL = HERE / 'template' / 'project'
CO = ['adidas', 'PUMA', 'On']
OFF = {'adidas': 0, 'PUMA': 51, 'On': 102}
YRS = ['FY21', 'FY22', 'FY23', 'FY24', 'FY25']
FOOT = 'adidas · PUMA · On — Equity valuation'
MODEL = 'Source: group valuation model'


def v(sheet, cell):
    x = V[(sheet, cell)]
    assert isinstance(x, (int, float)), (sheet, cell, x)
    return x


def ratio(co, r, cols='CDEFG'):
    return [v('RATIOS', f'{c}{r + OFF[co]}') for c in cols]


e = sc.esc
WACC = {co: v('COSTOFCAPITAL', f'{c}27') for co, c in zip(CO, 'CDE')}
PRICE = {co: v('SUMMARY', f'{c}5') for co, c in zip(CO, 'BCD')}
FINAL = {co: v('SUMMARY', f'{c}33') for co, c in zip(CO, 'BCD')}
UP = {co: FINAL[co] / PRICE[co] - 1 for co in CO}
CUR = {'adidas': '€', 'PUMA': '€', 'On': '$'}


def text_slide(sid, eyebrow, title, inner, source, notes):
    return (f'<section id="{sid}">\n{sc.corner(sid)}\n<p class="eyebrow rise">{e(eyebrow)}</p>\n'
            f'<h2 class="title rise" style="--i:1">{e(title)}</h2>\n{inner}\n'
            f'<div class="foot"><p class="ft">{e(source)}</p><p class="pg"></p></div>\n'
            f'<aside>{e(notes)}</aside>\n</section>\n')


def cards(items, lede=None):
    out = f'<p class="lede rise" style="--i:2">{e(lede)}</p>\n' if lede else ''
    out += '<div class="cards">\n' + ''.join(
        f'<div class="card rise" style="--i:{i + 3}"><p class="tag">{e(t)}</p><h3>{e(h)}</h3>'
        f'<p class="body">{e(b)}</p></div>\n' for i, (t, h, b) in enumerate(items)) + '</div>'
    return out


def table(head, rows, widths, median=None):
    al = lambda j: '' if j == 0 else ';text-align:right'
    th = ''.join(f'<th style="width:{w}%{al(j)}">{e(h)}</th>' for j, (h, w) in enumerate(zip(head, widths)))
    body = ''.join('<tr>' + ''.join(f'<td style="{al(j)[1:]}">{e(c)}</td>' if j else f'<td>{e(c)}</td>'
                                    for j, c in enumerate(r)) + '</tr>' for r in rows)
    if median:
        body += '<tr class="median">' + ''.join(f'<td style="{al(j)[1:]}">{e(c)}</td>' if j else f'<td>{e(c)}</td>'
                                                for j, c in enumerate(median)) + '</tr>'
    return f'<table class="peer rise" style="--i:2">\n<tr class="head">{th}</tr>\n{body}\n</table>'


def tpl(name, subs):
    s = (TPL / 'slides' / f'{name}.html').read_text()
    for a, b in subs:
        assert a in s, (name, a)
        s = s.replace(a, b)
    return s


pct1 = lambda x: sc.pct(x, 1)
slides = {}

# 1 cover, 2 agenda (template slides with real text)
slides['cover'] = tpl('cover', [
    ('<p class="ft">Business Analysis &amp; Valuation · [Group name]</p>',
     '<p class="ft">Business Analysis &amp; Valuation · Dr. Mohit Kumar · [Group name]</p>'),
    ('<p class="ft">[Presentation date]</p>', '<p class="ft">Valuation date 25 November 2026</p>'),
    ('<aside>Cover. Replace the group name and date in the footer. The title can change, but keep it to two short lines in capitals so the dot type stays bold.</aside>',
     '<aside>Introduce the group and the three companies: two German incumbents and one Swiss challenger, all on IFRS with a December year end. Prices are the 24 November 2026 closes. Fill in the group name in the footer.</aside>'),
])
slides['agenda'] = tpl('agenda', [
    ('<h3>Forecasting</h3><p class="desc">Revenue, margins, reinvestment</p>',
     '<h3>Cost of capital</h3><p class="desc">CAPM, beta, target weights</p>'),
    ('<h3>Valuation</h3><p class="desc">WACC, DCF, multiples</p>',
     '<h3>Valuation</h3><p class="desc">FCFF DCF, scenarios, peers</p>'),
    ('<aside>Agenda. The grid fills left column first by reading order in pairs; keep six items or drop a row of two.</aside>',
     '<aside>We follow the course framework: strategy, accounting, financial analysis, then prospective analysis and valuation.</aside>'),
])

# 3 verdict up front
kp = ''.join(
    f'<div class="kpi rise" style="--i:{i + 2}"><p class="big">{"+" if UP[co] > 0 else ""}{sc.pct(UP[co] * 100, 1)}</p>'
    f'<p class="label">{e(co)}: {sig}</p><p class="note">Value {CUR[co]}{FINAL[co]:.2f} vs price {CUR[co]}{PRICE[co]:.2f}</p></div>\n'
    for i, (co, sig) in enumerate(zip(['On', 'adidas', 'PUMA'], ['Buy', 'Hold', 'Sell'])))
slides['verdict'] = text_slide(
    'verdict', 'The answer first', 'On is a Buy, adidas a Hold, PUMA a Sell',
    f'<div class="kpis">\n{kp}</div>', f'{MODEL} (Summary sheet); 70% DCF, 30% peer multiples; Buy ≥ +15%, Sell ≤ −15%',
    'Final value weights the scenario DCF at 70% and the peer-multiple value at 30%. adidas sits 14% below the price, just inside the 15% band, so Hold rather than Sell.')

# 4 industry
slides['industry'] = text_slide(
    'industry', '01 · Industry & strategy', 'A crowded industry where brands, not factories, earn the margin',
    cards([('Rivalry 5/5', 'The strongest force', 'Nike, ASICS, HOKA, ANTA and New Balance fight for the same running and lifestyle shelf.'),
           ('Other forces 3/5', 'Buyers, suppliers, entry, substitutes', 'Retailers push back, production is outsourced, and On and HOKA show new brands can still scale.'),
           ('Differentiation', 'Channel is the lever', 'DTC share FY25: On 41.8%, adidas 40.0%, PUMA 32.4%. Marketing is about 12% of sales.')],
          'Five forces scored once for the branded sportswear industry. All three firms compete on differentiation.'),
    'Source: company annual reports FY2025; Nike 10-K FY2026; group scores (1 low, 5 high)',
    'Five forces is an industry framework, so one score per force. Company exposure differs: PUMA leans most on wholesale buyers, On on a few suppliers. SPACE puts adidas and On in the aggressive quadrant and PUMA at (0, −2).')

# 5 revenue
rev = {co: [v('COMPARE_EUR', f'{c}{r}') for c in 'CDEFG'] for co, r in zip(CO, (37, 38, 39))}
slides['revenue'] = sc.line(
    'revenue', '03 · Financial analysis', 'On has quadrupled revenue while the incumbents stood still', YRS, rev,
    [0, 100, 200, 300, 400, 500], lambda x: f'{x:.0f}', area='On',
    points=['On grew 42.8% a year, CHF 725m to 3,014m', 'adidas grew 4.0% a year after the Yeezy exit',
            'PUMA fell 13.1% in FY25 during its reset'],
    source=f'{MODEL} (Compare_EUR); EUR, FY21 = 100; PUMA FY24–25 exclude PUMA United',
    notes='Indexed in euro so the three are comparable. Part of On’s lead is the stronger Swiss franc.')

# 6 margins
mg = {co: [x * 100 for x in ratio(co, 13)] for co in CO}
slides['margins'] = sc.bars(
    'margins', '03 · Financial analysis', 'Margins split: On and adidas up, PUMA below zero', YRS, mg,
    [-20, -10, 0, 10, 20], lambda x: sc.pct(x),
    points=['On recast adjusted EBIT margin 12.5% in FY25', 'adidas rebuilt from 1.4% (FY23) to 8.3%',
            'PUMA turned negative at −2.3% in FY25'],
    source=f'{MODEL} (Ratios); recast adjusted EBIT / revenue',
    notes='Recast margins strip restructuring, the Yeezy profit and the 2026 tariff refunds. On’s FY21 −18.5% reflects CHF 198.5m of IPO-year share-based pay.')

# 7 accounting
slides['accounting'] = text_slide(
    'accounting', '02 · Accounting analysis', 'Each firm’s profit needs one adjustment before we trust it',
    cards([('adidas', 'Profit ahead of cash', 'FY25 net income €1,385m vs operating cash €751m; inventory +17% on sales +5%.'),
           ('PUMA', 'Working capital flattered', 'Supplier finance ~27% of payables; factoring added ~€128m to FY24 cash, then reversed.'),
           ('On', 'Clean, but adjusted', 'Unmodified PwC opinions, no borrowings. Adj. EBITDA adds back share pay and the FX loss.')],
          'Six-step course checklist on each set of accounts, then a recast of operating profit.'),
    'Source: adidas AR 2025; PUMA AR 2025; On AR 2025',
    'Recast FY25 adjusted EBIT: adidas €2,056m, PUMA −€165.6m, On CHF 377m. Leases are debt in every model.')

# 8 ROIC vs WACC
ro = {co: [x * 100 for x in ratio(co, 30, 'DEFG')] for co in CO}
slides['roic'] = sc.bars(
    'roic', '03 · Financial analysis', 'Only On earns well above its cost of capital', YRS[1:], ro,
    [-5, 0, 10, 20, 30, 35], lambda x: sc.pct(x),
    points=[f'FY25 ROIC: On {ro["On"][-1]:.1f}%, adidas {ro["adidas"][-1]:.1f}%, PUMA {ro["PUMA"][-1]:.1f}%',
            f'WACC: On {WACC["On"] * 100:.2f}%, adidas {WACC["adidas"] * 100:.2f}%, PUMA {WACC["PUMA"] * 100:.2f}%',
            'PUMA destroyed value in FY25'],
    source=f'{MODEL} (Ratios, CostOfCapital)',
    notes='Value is created when return on investment beats the cost of capital. adidas clears its WACC again from FY24.')

# 9 DuPont
du = [[co, pct1(ratio(co, 22, 'G')[0] * 100), pct1(ratio(co, 19, 'G')[0] * 100), f'{ratio(co, 20, 'G')[0]:.2f}x',
       f'{ratio(co, 21, 'G')[0]:.2f}x'] for co in CO]
slides['dupont'] = text_slide(
    'dupont', '03 · Financial analysis', 'adidas’s high ROE is borrowed; On’s is earned',
    table(['FY2025', 'ROE', 'Net margin', 'Asset turnover', 'Equity multiplier'], du, [28, 18, 18, 18, 18]),
    f'{MODEL} (Ratios); ROE = net margin × asset turnover × equity multiplier, average balances',
    'adidas ROE of 23.1% leans on a 3.41x equity multiplier. On reaches 13.5% with little leverage; its interest burden reflects a CHF 173m FX loss, not debt. PUMA’s −26.8% comes from the loss.')

# 10 cost of capital
cc = lambda r: [v('COSTOFCAPITAL', f'{c}{r}') for c in 'CDE']
beta, rf, ke = cc(10), cc(11), cc(13)
assert abs(beta[0] - 1.18) < 0.01, beta  # adjusted beta row
wrows = [['Adjusted beta'] + [f'{b:.2f}' for b in beta],
         ['Risk-free rate'] + [sc.pct(x * 100, 2) for x in rf],
         ['Cost of equity'] + [sc.pct(x * 100, 2) for x in ke]]
slides['wacc'] = text_slide(
    'wacc', '04 · Cost of capital', 'Low Swiss rates give On the lowest hurdle',
    table(['Input', 'adidas (EUR)', 'PUMA (EUR)', 'On (CHF)'], wrows, [34, 22, 22, 22],
          median=['WACC'] + [sc.pct(WACC[co] * 100, 2) for co in CO]),
    'Source: group model (CostOfCapital); 96 weekly returns; ERP 3.79% (Damodaran, Nov 2026)',
    'CAPM with raw betas pulled a third of the way to 1. Target debt weights are FY21–25 market-value averages: 10.5%, 17.5% and 0%. PUMA’s 7.73% is below the 8.9–9.6% in its own impairment test.')

# 11 sensitivity (adidas)
gs = [v('SENSITIVITY', f'{c}5') * 100 for c in 'BCDEF']
ws = [v('SENSITIVITY', f'A{5 + i}') * 100 for i in range(1, 6)]
m = [[v('SENSITIVITY', f'{c}{5 + i}') for c in 'BCDEF'] for i in range(1, 6)]
slides['sens'] = sc.heatmap(
    'sens', '05 · Valuation', 'adidas only reaches its price at a low WACC', 'WACC', 'g', ws, gs, m, (2, 2),
    lambda x: f'€{x:.0f}', lambda x: f'{x:.2f}%', lambda x: f'g {x:.1f}%',
    points=[f'Base Gordon value €{m[2][2]:.0f} vs price €{PRICE["adidas"]:.2f}',
            'Terminal value is 78.5% of EV', '±1pt margin moves value €131.52–164.59'],
    source=f'{MODEL} (Sensitivity); Gordon-growth value per share',
    notes='WACC ±1 point and terminal growth 1–3%. The steady-state margin is the assumption to challenge first.')

# 12 summary table
sm = [[co, f'{CUR[co]}{PRICE[co]:.2f}', f'{CUR[co]}{v("SUMMARY", f"{c}33"):.2f}',
       (('+' if UP[co] > 0 else '') + pct1(UP[co] * 100)), s]
      for co, c, s in zip(CO, 'BCD', ['Hold', 'Sell', 'Buy'])]
slides['summary'] = text_slide(
    'summary', '05 · Valuation', 'Only On is worth more than its share price',
    table(['Company', 'Price', 'Final value', 'Upside', 'Signal'], sm, [28, 18, 20, 18, 16]),
    f'{MODEL} (Summary); DCF 70% (25/50/25 scenarios), peer multiples 30%; On in USD',
    'Scenario-weighted DCF: €149.38, €22.31, $45.99. Peer values: €133.53, €11.74 (2027E fallback), $22.24. On’s peers grow far more slowly, which is why its two methods disagree.')

# 13 peers EV/EBITDA
peers = [(V[('RELATIVE', f'A{r}')], v('RELATIVE', f'L{r}')) for r in range(5, 11)]
peers += [('adidas (2026E)', v('RELATIVE', 'K16')), ('On (2026E)', v('RELATIVE', 'K18'))]
peers.sort(key=lambda t: -t[1])
slides['peers'] = sc.hbar(
    'peers', '05 · Relative valuation', 'adidas and On trade above the peer median', peers,
    lambda x: f'{x:.1f}x', ref=('Median', v('RELATIVE', 'L11')), highlight={'adidas (2026E)', 'On (2026E)'},
    points=['Peer median 9.2x EV/EBITDA, 14.5x P/E', 'On PEG 0.41: growth explains its premium',
            'PUMA 2026 EBITDA too small: 2027E used'],
    source=f'{MODEL} (Relative); peers trailing, subjects 2026E; EV excludes leases',
    notes='Six peers: Nike, ASICS, Deckers, Lululemon, Amer Sports, ANTA. Trailing peer multiples against forward subject multiples is a limitation.')

# 14 quote, 15 closing
slides['quote'] = tpl('quote', [
    ('“[Pull quote from management or an analyst, under 25 words, that sets up the next part of the story.]”',
     '“PUMA’s value rests on a margin recovery that has not happened yet.”'),
    ('— [Name, role, source, year]', '— Our main risk call: we revisit the Sell after two quarters of margin repair'),
    ('<aside>Accent statement slide. Use once or twice: a management quote, or the single sentence the audience should remember.</aside>',
     '<aside>PUMA guides an EBIT loss of €80–130m for 2026. A one-point margin change moves value €17.54–26.40, which spans the price. ANTA’s 29.06% stake is a floor.</aside>'),
])
slides['closing'] = tpl('closing', [
    ('<p class="ft">Business Analysis &amp; Valuation · [Group name]</p>',
     '<p class="ft">Business Analysis &amp; Valuation · Dr. Mohit Kumar</p>'),
])

ORDER = ['cover', 'agenda', 'verdict', 'industry', 'accounting', 'revenue', 'margins', 'roic', 'dupont',
         'wacc', 'sens', 'peers', 'summary', 'quote', 'closing']
assert set(ORDER) == set(slides)

if __name__ == '__main__':
    (OUT / 'slides').mkdir(parents=True, exist_ok=True)
    shutil.copy(TPL / 'deck.css', OUT / 'deck.css')
    idx = json.loads((TPL / 'deck.json').read_text())
    idx.update(title='Valuing the Race: adidas, PUMA, On', cover='cover', order=ORDER,
               createdOnFiles={'v': 1, 'at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')},
               sections={'s1': {'description': 'Cover, agenda and the verdict.', 'start': 'cover'},
                         's2': {'description': 'Strategy, accounting and financial analysis.', 'start': 'industry'},
                         's3': {'description': 'Cost of capital, DCF and peers.', 'start': 'wacc'},
                         's4': {'description': 'Key risk and Q&A.', 'start': 'quote'}})
    (OUT / 'deck.json').write_text(json.dumps(idx, ensure_ascii=False))
    for sid in ORDER:
        (OUT / 'slides' / f'{sid}.html').write_text(slides[sid])
        print(sid, len(slides[sid].encode()))
