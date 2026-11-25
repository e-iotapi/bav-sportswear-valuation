"""Ratio notes (Notes sheet + findings/model/ratio_notes.md) and PNG charts, all drawn from the recalculated workbook values."""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from openpyxl.styles import Font, Alignment

COL = {'adidas': '#1f77b4', 'puma': '#d62728', 'on': '#2ca02c'}
LAB = {'adidas': 'adidas', 'puma': 'PUMA', 'on': 'On'}
OUT = 'model/charts'


def run(wb, vals, g):
    V = lambda sh, cell: vals.get((sh.upper(), cell.replace('$', '')))
    CO, YEARS, YC, RR, RC, CMP, SM, COC, BLOCK, SC, SE, REL = (g[k] for k in ['CO', 'YEARS', 'YC', 'RR', 'RC', 'CMP', 'SM', 'COC', 'BLOCK', 'SC', 'SE', 'REL'])
    ACOL = g['ACOL']
    num = lambda x: x if isinstance(x, (int, float)) and not isinstance(x, bool) else np.nan
    def ratio(co, key, y): return num(V('Ratios', f'{YC[y]}{RR[(co, key)]}'))
    def series(co, key, years=YEARS): return [ratio(co, key, y) for y in years]
    pct = lambda x: 'n/a' if np.isnan(x) else f'{x*100:.1f}%'
    xf = lambda x: 'n/a' if np.isnan(x) else f'{x:.2f}x'
    dd = lambda x: 'n/a' if np.isnan(x) else f'{x:.0f}d'
    os.makedirs(OUT, exist_ok=True)

    # ------------------------------------------------------------ notes (observation / suggestion / limitation)
    def cite(co, key, col='G'):
        return f'[model: Ratios!{col}{RR[(co, key)]}]'
    wacc_ref = f'[model: CostOfCapital!D{COC["wacc"]}]'
    def listed(key, fmt, col='G'):
        return '; '.join(f'{LAB[co]} {fmt(num(V("Ratios", f"{col}{RR[(co, key)]}")))} {cite(co, key, col)}' for co in CO)
    notes = [
        ('Growth', 'FY25 revenue growth: ' + listed('rev_g', pct),
         'Compare FY25 growth with FY24 revenue before interpreting the change. ' + cite('puma', 'rev_g'),
         'Growth uses reported income-statement revenue; it does not measure currency-neutral sales. ' + cite('puma', 'rev_g')),
        ('Margins', 'FY25 adjusted EBIT margin: ' + listed('ebit_adj_m', pct),
         'Compare the margin with gross margin and marketing intensity. ' + cite('adidas', 'ebit_adj_m') + ' ' + cite('adidas', 'gm'),
         'Adjusted EBIT strips the quantified one-offs in Recast; other unquantified costs remain. [model: Recast!G12]'),
        ('DuPont (3- and 5-step)', 'FY25 three-step ROE: ' + listed('roe3', pct) + '; five-step ROE: ' + listed('roe5', pct),
         'Compare profit margin, asset turnover and equity multiplier for each company. ' + cite('puma', 'npm') + ' ' + cite('puma', 'at') + ' ' + cite('puma', 'em'),
         'Book-equity averaging and reported net income affect ROE. ' + cite('puma', 'roe3')),
        ('ROIC / ROCE', 'FY25 ROIC: ' + listed('roic', pct) + '; ROCE: ' + listed('roce', pct),
         'Compare ROIC with each company WACC. ' + cite('puma', 'roic') + ' ' + wacc_ref,
         'NOPAT uses the Assumptions tax rate; invested capital includes net debt and pensions. ' + cite('puma', 'roic')),
        ('Turnover and working capital', 'FY25 cash-conversion cycle: ' + listed('ccc', dd) + '; inventory days: ' + listed('dio', dd),
         'Compare inventory, receivable and payable days before drawing a working-capital conclusion. ' + cite('on', 'dio') + ' ' + cite('on', 'dso') + ' ' + cite('on', 'dpo'),
         'Days use year-end balances, so seasonality and translation can affect comparisons. ' + cite('on', 'ccc')),
        ('Leverage and coverage', 'FY25 net debt including leases / EBITDA: ' + listed('ndl_ebitda', xf) + '; interest cover: ' + listed('cov', xf),
         'Compare borrowings and EBITDA when assessing coverage. ' + cite('puma', 'ndl_ebitda') + ' ' + cite('puma', 'cov'),
         'Lease liabilities are included in net debt under D-024. ' + cite('puma', 'ndl_ebitda')),
        ('Cash-flow ratios', 'FY25 CFO / net income: ' + listed('cfo_ni', xf) + '; FCF after leases / revenue: ' + listed('fcf_rev', pct),
         'Compare cash conversion with inventory and capex. ' + cite('adidas', 'cfo_ni') + ' ' + cite('adidas', 'fcf_rev'),
         'FCF deducts lease principal; the CF D&A line can include impairment. ' + cite('adidas', 'fcf_rev')),
        ('EVA and CVA', 'FY25 EVA (native m): ' + listed('eva', lambda x: f'{x:,.0f}') + '; CVA: ' + listed('cva', lambda x: f'{x:,.0f}'),
         'Compare EVA and CVA with ROIC and free cash flow. ' + cite('puma', 'eva') + ' ' + cite('puma', 'cva'),
         'A single current WACC is applied to all years; CVA is a simplified cash surplus. ' + cite('puma', 'cva') + ' ' + wacc_ref),
        ('Sportswear KPIs', 'FY25 DTC share: ' + listed('dtc_share', pct) + '; footwear share: ' + listed('fw_share', pct),
         'Compare channel and product mix across companies. ' + cite('on', 'dtc_share') + ' ' + cite('on', 'fw_share'),
         'Product and channel shares use the reported segment denominators. ' + cite('on', 'dtc_share')),
    ]
    ws = g['S']['Notes']
    ws['A1'] = 'Notes - observation / suggestion / limitation per ratio group (auto-generated at build time from model values; note form)'; ws['A1'].font = Font(bold=True, size=13)
    for i, h in enumerate(['ratio group', 'observation (numbers from the Ratios sheet)', 'suggestion', 'limitation']):
        c = ws.cell(3, 1 + i, h); c.font = Font(bold=True)
    for i, (grp, obs, sug, lim) in enumerate(notes):
        for j, t in enumerate([grp, obs, sug, lim]):
            c = ws.cell(4 + i, 1 + j, t); c.alignment = Alignment(wrap_text=True, vertical='top')
    for c, w in zip('ABCD', [28, 90, 70, 70]): ws.column_dimensions[c].width = w
    os.makedirs('findings/model', exist_ok=True)
    with open('findings/model/ratio_notes.md', 'w') as f:
        f.write('# Ratio notes (generated by model/build_model.py from the recalculated workbook; note form, not report prose)\n\n')
        f.write('Source: `model/BAV_Sportswear_Model.xlsx` sheet `Ratios` (native currency; ratios unit-free). Inputs trace to `data/facts.csv`.\n\n')
        for grp, obs, sug, lim in notes:
            f.write(f'## {grp}\n- **Observation:** {obs}\n- **Suggestion:** {sug}\n- **Limitation:** {lim}\n\n')

    # ------------------------------------------------------------ charts
    yl = [f'FY{y}' for y in YEARS]
    # 1 indexed revenue
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for co in CO:
        ax[0].plot(yl, [num(V('Compare_EUR', f'{c}{CMP[("idx_eur",co)]}')) for c in 'CDEFG'], marker='o', label=LAB[co], color=COL[co])
        ax[1].plot(yl, [num(V('Compare_EUR', f'{c}{CMP[("idx_nat",co)]}')) for c in 'CDEFG'], marker='o', label=LAB[co], color=COL[co])
    ax[0].set_title('Revenue index in EUR (2021 = 100)'); ax[1].set_title('Revenue index in native currency (2021 = 100)')
    for a_ in ax: a_.legend(); a_.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(f'{OUT}/01_indexed_revenue.png', dpi=160); plt.close(fig)
    # 2 margins
    fig, ax = plt.subplots(1, 3, figsize=(14, 4))
    for k, (key, t) in enumerate([('gm', 'Gross margin'), ('ebit_adj_m', 'Adjusted EBIT margin'), ('ebitda_m', 'Adjusted EBITDA margin (IFRS 16)')]):
        for co in CO: ax[k].plot(yl, [v * 100 for v in series(co, key)], marker='o', label=LAB[co], color=COL[co])
        ax[k].set_title(t + ' (%)'); ax[k].grid(alpha=.3); ax[k].legend()
    fig.tight_layout(); fig.savefig(f'{OUT}/02_margin_trends.png', dpi=160); plt.close(fig)
    # 3 DuPont
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
    for co in CO: ax[0].plot(yl[1:], [v * 100 for v in series(co, 'roe3', YEARS[1:])], marker='o', label=LAB[co], color=COL[co])
    ax[0].set_title('ROE (%) = margin x turnover x leverage'); ax[0].axhline(0, color='k', lw=.6); ax[0].legend(); ax[0].grid(alpha=.3)
    xs = np.arange(3); w = .25
    comps = [('npm', 'net margin (%)', 100), ('at', 'asset turnover (x)', 1), ('em', 'equity multiplier (x)', 1)]
    for i, (key, lab, mult) in enumerate(comps):
        ax[1].bar(xs + (i - 1) * w, [ratio(co, key, 2025) * mult for co in CO], w, label=lab)
    ax[1].set_xticks(xs); ax[1].set_xticklabels([LAB[c] for c in CO]); ax[1].set_title('DuPont 3-step components, FY2025'); ax[1].legend(); ax[1].grid(alpha=.3, axis='y')
    fig.tight_layout(); fig.savefig(f'{OUT}/03_dupont.png', dpi=160); plt.close(fig)
    # 4 CCC
    fig, ax = plt.subplots(figsize=(8, 4)); w = .25
    for i, co in enumerate(CO): ax.bar(np.arange(5) + (i - 1) * w, series(co, 'ccc'), w, label=LAB[co], color=COL[co])
    ax.set_xticks(range(5)); ax.set_xticklabels(yl); ax.set_title('Cash conversion cycle (days) = DIO + DSO - DPO'); ax.legend(); ax.grid(alpha=.3, axis='y')
    fig.tight_layout(); fig.savefig(f'{OUT}/04_ccc.png', dpi=160); plt.close(fig)
    # 5 WACC build-up
    fig, ax = plt.subplots(figsize=(9, 4.2)); labs = ['risk-free', 'beta x ERP', 'cost of equity', 'after-tax Kd', 'WACC']; w = .25
    for i, co in enumerate(CO):
        c = ACOL[co]; rf = num(V('CostOfCapital', f'{c}{COC["rf"]}')); beta = num(V('CostOfCapital', f'{c}{COC["beta"]}')); erp = num(V('CostOfCapital', f'{c}{COC["erp"]}'))
        ys = [rf, beta * erp, num(V('CostOfCapital', f'{c}{COC["ke"]}')), num(V('CostOfCapital', f'{c}{COC["kd_at"]}')), num(V('CostOfCapital', f'{c}{COC["wacc"]}'))]
        ax.bar(np.arange(5) + (i - 1) * w, [y * 100 for y in ys], w, label=LAB[co], color=COL[co])
    ax.set_xticks(range(5)); ax.set_xticklabels(labs); ax.set_ylabel('%'); ax.set_title('WACC build-up (own cash-flow currency; On on CHF basis, D-037)'); ax.legend(); ax.grid(alpha=.3, axis='y')
    fig.tight_layout(); fig.savefig(f'{OUT}/05_wacc_buildup.png', dpi=160); plt.close(fig)
    # 6 football field
    for co in CO:
        meths = ['DCF Gordon (WACC +/-0.5pp, g +/-0.5pp)', 'DCF exit multiple (+/-20%)', 'Scenarios (bear - bull)', 'Relative multiples EV/EBITDA & P/E (min - max)', '2y weekly trading range']
        fig, ax = plt.subplots(figsize=(9, 3.8)); used = []
        for k, m in enumerate(meths):
            r = SM['ff'].get((co, m)) or SM['ff'].get((co, m.replace('Relative multiples EV/EBITDA & P/E (min - max)', 'Relative multiples EV/EBITDA & P/E (min - max)')))
            lo, hi = num(V('Summary', f'C{r}')), num(V('Summary', f'D{r}'))
            if np.isnan(lo) or np.isnan(hi): continue
            ax.barh(len(used), hi - lo, left=lo, color=COL[co], alpha=.75); ax.text(hi, len(used), f' {lo:,.0f}-{hi:,.0f}', va='center', fontsize=8); used.append(m)
        price = num(V('Summary', f'{"BCD"[CO.index(co)]}{SM["price"]}')); fin = num(V('Summary', f'{"BCD"[CO.index(co)]}{SM["final"]}'))
        ax.axvline(price, color='k', ls='--', lw=1, label=f'price {price:,.2f}'); ax.axvline(fin, color='orange', lw=1.5, label=f'final value {fin:,.2f}')
        ax.set_yticks(range(len(used))); ax.set_yticklabels([u.split(' (')[0] for u in used]); ax.invert_yaxis(); ax.legend(loc='upper right', fontsize=8)
        ax.set_title(f'{LAB[co]} - valuation football field ({"USD" if co == "on" else "EUR"} per share)'); ax.grid(alpha=.3, axis='x')
        fig.tight_layout(); fig.savefig(f'{OUT}/06_football_{co}.png', dpi=160); plt.close(fig)
    # 7 sensitivity heatmaps
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
    for k, co in enumerate(CO):
        rows, hg = SE[(co, 'wg')]
        m = np.array([[num(V('Sensitivity', f'{c}{r}')) for c in 'BCDEF'] for r in rows])
        wl = [num(V('Sensitivity', f'A{r}')) for r in rows]; gl = [num(V('Sensitivity', f'{c}{hg}')) for c in 'BCDEF']
        im = ax[k].imshow(m, cmap='RdYlGn', aspect='auto')
        ax[k].set_xticks(range(5)); ax[k].set_xticklabels([f'{x*100:.1f}%' for x in gl]); ax[k].set_yticks(range(5)); ax[k].set_yticklabels([f'{x*100:.1f}%' for x in wl])
        for i in range(5):
            for j in range(5): ax[k].text(j, i, f'{m[i, j]:,.1f}', ha='center', va='center', fontsize=8)
        ax[k].set_xlabel('terminal growth'); ax[k].set_ylabel('WACC'); ax[k].set_title(f'{LAB[co]}: value/share (Gordon)')
    fig.tight_layout(); fig.savefig(f'{OUT}/07_sensitivity_heatmap.png', dpi=160); plt.close(fig)
    # 8 multiples vs peers
    names = [p for p in g['MD']['peer']]; first, last = REL['first'], REL['last']
    fig, ax = plt.subplots(1, 3, figsize=(15, 4))
    for k, (col, scol, t) in enumerate([('K', 'J', 'EV / Sales'), ('L', 'K', 'EV / EBITDA (after leases for the three)'), ('M', 'L', 'P / E')]):
        vals_ = [num(V('Relative', f'{col}{REL[p]}')) for p in names] + [num(V('Relative', f'{scol}{REL[co]}')) for co in CO]
        labs_ = names + [LAB[co] + ' 26E' for co in CO]; cols_ = ['#7f7f7f'] * len(names) + [COL[co] for co in CO]
        shown = [0 if (np.isnan(v) or v > 50) else v for v in vals_]
        ax[k].bar(range(len(vals_)), shown, color=cols_)
        for i_, v in enumerate(vals_):
            if np.isnan(v) or v > 50: ax[k].text(i_, 0, 'n.m.', ha='center', va='bottom', fontsize=8)
        ax[k].set_xticks(range(len(vals_))); ax[k].set_xticklabels(labs_, rotation=45, ha='right', fontsize=8); ax[k].set_title(t); ax[k].grid(alpha=.3, axis='y')
        med = num(V('Relative', f'{col}{REL["median"]}')); ax[k].axhline(med, color='k', ls='--', lw=1, label=f'peer median {med:.1f}x'); ax[k].legend(fontsize=8)
    fig.tight_layout(); fig.savefig(f'{OUT}/08_multiples_vs_peers.png', dpi=160); plt.close(fig)
    # 9 scenarios
    fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
    for k, co in enumerate(CO):
        r = SC[(co, 'ps_blend')]; v_ = [num(V('Scenarios', f'{c}{r}')) for c in 'CDE']; pw = num(V('Scenarios', f'F{r}'))
        ax[k].bar(['bear', 'base', 'bull'], v_, color=[COL[co]] * 3, alpha=.8)
        price = num(V('Summary', f'{"BCD"[k]}{SM["price"]}')); ax[k].axhline(price, color='k', ls='--', label=f'price {price:,.2f}'); ax[k].axhline(pw, color='orange', label=f'prob-weighted {pw:,.2f}')
        for i, v in enumerate(v_): ax[k].text(i, v, f'{v:,.1f}', ha='center', va='bottom')
        ax[k].set_title(f'{LAB[co]} ({"USD" if co == "on" else "EUR"}/share)'); ax[k].legend(fontsize=8); ax[k].grid(alpha=.3, axis='y')
    fig.tight_layout(); fig.savefig(f'{OUT}/09_scenario_values.png', dpi=160); plt.close(fig)
    print('charts + notes written')
