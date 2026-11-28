"""Export every report-chart series to chart_data.json for the charts artifact.

Cell references are the same as deliverables/report/make_figures.py, so the artifact shows
exactly the numbers in the report. Values come from model/.vals.pkl; the five-forces and SPACE
scores are analyst judgements (findings/market_ir/industry.md, D-012, D-050).
Run: .venv/bin/python deliverables/charts/export_chart_data.py
"""
import json
import math
import pickle
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
V = pickle.load(open(ROOT / 'model' / '.vals.pkl', 'rb'))
CO = ['adidas', 'PUMA', 'On']
OFF = {'adidas': 0, 'PUMA': 51, 'On': 102}
ROFF = {'adidas': 0, 'PUMA': 73, 'On': 146}


def v(sheet, cell):
    x = V.get((sheet, cell))
    return round(x, 6) if isinstance(x, (int, float)) and not math.isnan(x) else None


def ratio_row(co, r, cols='CDEFG'):
    return [v('RATIOS', f'{c}{r + OFF[co]}') for c in cols]


def pct(xs):
    return [None if x is None else round(x * 100, 6) for x in xs]  # 6 dp: charts round to 2 dp (3 dp double-rounded 7.8947 to 7.90)


D = {'years': ['FY21', 'FY22', 'FY23', 'FY24', 'FY25']}
D['revenue_index'] = {co: [v('COMPARE_EUR', f'{c}{r}') for c in 'CDEFG'] for co, r in zip(CO, (37, 38, 39))}
D['gross_margin'] = {co: pct(ratio_row(co, 10)) for co in CO}
D['ebit_margin'] = {co: pct(ratio_row(co, 13)) for co in CO}
D['roe'] = {co: pct(ratio_row(co, 22, 'DEFG')) for co in CO}
D['dupont_fy25'] = {co: {'net_margin': pct([v('RATIOS', f'G{19 + OFF[co]}')])[0],
                         'asset_turnover': v('RATIOS', f'G{20 + OFF[co]}'),
                         'equity_multiplier': v('RATIOS', f'G{21 + OFF[co]}'),
                         'roe': pct([v('RATIOS', f'G{22 + OFF[co]}')])[0]} for co in CO}
D['roic'] = {co: pct(ratio_row(co, 30, 'DEFG')) for co in CO}
D['wacc'] = {co: pct([v('COSTOFCAPITAL', f'{c}26')])[0] for co, c in zip(CO, 'CDE')}
D['eva'] = {co: ratio_row(co, 53, 'DEFG') for co in CO}
D['ccc'] = {co: ratio_row(co, 39) for co in CO}
D['leverage'] = {co: ratio_row(co, 41) for co in CO}
D['fcf'] = {co: [v('RECAST', f'{c}{70 + ROFF[co]}') for c in 'CDEFG'] for co in CO}
D['wacc_build'] = {co: {'rf': pct([v('COSTOFCAPITAL', f'{c}10')])[0],
                        'beta': v('COSTOFCAPITAL', f'{c}9'), 'erp': pct([v('COSTOFCAPITAL', f'{c}11')])[0],
                        'ke': pct([v('COSTOFCAPITAL', f'{c}12')])[0],
                        'wacc': pct([v('COSTOFCAPITAL', f'{c}26')])[0]} for co, c in zip(CO, 'CDE')}
D['price'] = {co: v('SUMMARY', f'{pc}5') for co, pc in zip(CO, 'BCD')}
D['scenarios'] = {co: {'down': v('SCENARIOS', f'C{r}'), 'base': v('SCENARIOS', f'D{r}'), 'up': v('SCENARIOS', f'E{r}'),
                       'weighted': v('SCENARIOS', f'F{r}')} for co, r in zip(CO, (5, 11, 17))}


def grid(top):
    return {'g': pct([v('SENSITIVITY', f'{c}{top}') for c in 'BCDEF']),
            'wacc': pct([v('SENSITIVITY', f'A{top + i}') for i in range(1, 6)]),
            'value': [[v('SENSITIVITY', f'{c}{top + i}') for c in 'BCDEF'] for i in range(1, 6)]}


D['sensitivity'] = {co: grid(top) for co, top in zip(CO, (5, 22, 39))}
D['peers'] = {'names': [V[('RELATIVE', f'A{r}')] for r in range(5, 11)],
              'ev_ebitda': [v('RELATIVE', f'L{r}') for r in range(5, 11)],
              'pe': [v('RELATIVE', f'M{r}') for r in range(5, 11)],
              'median_ev_ebitda': v('RELATIVE', 'L11'), 'median_pe': v('RELATIVE', 'M11'),
              'adidas_ev_ebitda': v('RELATIVE', 'K16'), 'adidas_pe': v('RELATIVE', 'L16'),
              'on_ev_ebitda': v('RELATIVE', 'K18'), 'on_pe': v('RELATIVE', 'L18')}
methods = ['DCF Gordon (WACC, g ±0.5pp)', 'DCF exit multiple (±20%)', 'Scenarios (downside to upside)',
           'Relative multiples', '2-year trading range']
assert all(str(V.get(('SUMMARY', f'A{r}'))).startswith('DCF Gordon') for r in (37, 42, 47))
D['football'] = {}
for co, start in zip(CO, (37, 42, 47)):
    rows = []
    for i, m in enumerate(methods):
        lo, hi = v('SUMMARY', f'C{start + i}'), v('SUMMARY', f'D{start + i}')
        if co == 'PUMA' and i == 3:  # EV/EBITDA and P/E n.m.; 2027E EV/EBITDA fallback point (D-040)
            lo = hi = v('SUMMARY', 'C31')
            m += ' (2027E fallback point)'
        rows.append({'method': m, 'lo': lo, 'hi': hi})
    D['football'][co] = rows
D['dupont'] = {co: {'net_margin': pct(ratio_row(co, 19, 'DEFG')), 'asset_turnover': ratio_row(co, 20, 'DEFG'),
                    'equity_multiplier': ratio_row(co, 21, 'DEFG'), 'roe': pct(ratio_row(co, 22, 'DEFG'))} for co in CO}
D['ccc_parts'] = {co: {'dio': ratio_row(co, 36), 'dso': ratio_row(co, 37), 'dpo': ratio_row(co, 38)} for co in CO}
D['fcf_eur'] = {co: [v('COMPARE_EUR', f'{c}{r}') for c in 'CDEFG'] for co, r in zip(CO, (25, 26, 27))}
# On's P&L/CF items in EUR use the model's annual-average CHF rate (COMPARE_EUR, D-003/D-035); read it back
# as EUR FCF / CHF FCF and apply it to On's EVA (a flow over the same year). adidas and PUMA already report in EUR.
fx_on = [e / n for e, n in zip(D['fcf_eur']['On'], D['fcf']['On'])]
D['fx_on_eur_per_chf'] = [round(x, 6) for x in fx_on]
D['eva_eur'] = {co: (D['eva'][co] if co != 'On' else [round(x * r, 6) for x, r in zip(D['eva'][co], fx_on[1:])]) for co in CO}
D['five_forces'] = dict(zip(['Rivalry', 'Buyer power', 'Supplier power', 'Threat of entry', 'Substitutes'], [5, 3, 3, 3, 3]))
D['space'] = {'adidas': [2, 1], 'PUMA': [0, -2], 'On': [2, 1]}
D['currency'] = {'adidas': 'EUR', 'PUMA': 'EUR', 'On': 'CHF', 'On_per_share': 'USD'}

out = Path(__file__).with_name('chart_data.json')
out.write_text(json.dumps(D, indent=1, ensure_ascii=False))
print(out)

src = Path(__file__).with_name('chart_book.src.html')
if src.exists():  # inline the data so the published page draws without a fetch
    page = src.read_text().replace('/*DATA*/null', json.dumps(D, ensure_ascii=False))
    Path(__file__).with_name('chart_book.html').write_text(page)
    print(Path(__file__).with_name('chart_book.html'))
