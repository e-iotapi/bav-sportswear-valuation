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
    def span(key, f, years=YEARS):
        return '; '.join(f"{LAB[co]} {f(ratio(co, key, years[0]))} -> {f(ratio(co, key, years[-1]))}" for co in CO)
    notes = []
    notes.append(('Growth', f"Revenue growth FY22 -> FY25: " + '; '.join(f"{LAB[co]} " + '/'.join(pct(ratio(co, 'rev_g', y)) for y in YEARS[1:]) for co in CO) +
                  f". CAGR FY21-25: " + '; '.join(f"{LAB[co]} {pct(num(V('Ratios', 'H%d' % RR[(co,'rev_g')])))}" for co in CO),
                  'Read growth with the base effects: adidas FY22-23 (Yeezy/Russia wind-down), PUMA FY25 (-13.1% reported, restated FY24 base 8,398 = continuing ops), On (currency-neutral growth 35.6% in FY25 per its release, non-IFRS).',
                  'IS revenue only (never segment sums). FY21 revenue for adidas is continuing operations; currency-neutral growth is a non-IFRS company metric present in the ledger for PUMA only.'))
    notes.append(('Margins', span('gm', pct) + '. Adj. EBIT margin: ' + span('ebit_adj_m', pct),
                  'Compare gross-margin structure (On 60%+, adidas ~51%, PUMA ~45% falling) with opex discipline: marketing % sales is the swing line for adidas (~12%).',
                  'Adjusted EBIT strips only items quantified in the ledger (adidas one-offs/Yeezy, PUMA FY25 one-time effects, On IPO costs); other restructuring is not separable. Tariff refunds appear only in 2026 (outside FY21-25).'))
    notes.append(('DuPont (3- and 5-step)', 'FY25 ROE (3-step = 5-step): ' + '; '.join(f"{LAB[co]} {pct(ratio(co,'roe3',2025))} = margin {pct(ratio(co,'npm',2025))} x turnover {xf(ratio(co,'at',2025))} x leverage {xf(ratio(co,'em',2025))}" for co in CO),
                  'adidas ROE is margin-recovery driven with ~3.4x leverage; On earns ROE on high margin and growth with low leverage; PUMA ROE turned negative in FY25 as margin collapsed on a 3x equity multiplier.',
                  'Net income includes discontinued operations in some years (adidas FY21-23, PUMA FY24-25), so the tax burden can exceed 1.0; averages use only two points; equity is book value after buybacks.'))
    notes.append(('ROIC / ROCE', 'ROIC FY25: ' + '; '.join(f"{LAB[co]} {pct(ratio(co,'roic',2025))}" for co in CO) + '. ROCE FY25: ' + '; '.join(f"{LAB[co]} {pct(ratio(co,'roce',2025))}" for co in CO),
                  'Compare ROIC with WACC on CostOfCapital: adidas and On earn above WACC, PUMA below in FY25; the terminal RONIC assumptions (Assumptions sheet) are set below FY25 ROIC for adidas and On, i.e. a fade.',
                  'Invested capital = equity + net debt incl. leases + pensions (financing side); NOPAT uses a normalised tax rate (Assumptions), not the reported rate.'))
    notes.append(('Turnover and working capital (DIO, DSO, DPO, CCC)', 'FY25 CCC: ' + '; '.join(f"{LAB[co]} {dd(ratio(co,'ccc',2025))} (DIO {dd(ratio(co,'dio',2025))}, DSO {dd(ratio(co,'dso',2025))}, DPO {dd(ratio(co,'dpo',2025))})" for co in CO),
                  'Inventory days are the key sportswear KPI: adidas peaked at ~184 days in FY22 (channel overstock, see FY22 CFO) and has not returned to the FY21 level of ~140; On has ~137 days of inventory but only ~50 days of payables, so its CCC is not structurally low.',
                  'Year-end balances (not averages), so seasonal and FX-translation effects distort; supplier finance / factoring (PUMA, adidas) flatters payables and receivables but is not stripped here.'))
    notes.append(('Leverage and coverage', 'Net debt incl. leases / adj. EBITDA FY25: ' + '; '.join(f"{LAB[co]} {xf(ratio(co,'ndl_ebitda',2025))}" for co in CO) + '. Interest cover FY25: ' + '; '.join(f"{LAB[co]} {xf(ratio(co,'cov',2025))}" for co in CO),
                  'PUMA is the stretched balance sheet (current borrowings rose from 132 to 929 in FY25 while EBITDA fell); adidas is moderately geared; On is in net cash even after counting leases.',
                  'IFRS 16 leases are treated as debt for all three; sponsorship commitments (adidas 7.9bn, PUMA 2.7bn undiscounted) are off-balance-sheet and NOT in net debt (D-025).'))
    notes.append(('Cash-flow ratios', 'FY25 CFO / net income: ' + '; '.join(f"{LAB[co]} {xf(ratio(co,'cfo_ni',2025))}" for co in CO) + '. FCF after leases / revenue FY25: ' + '; '.join(f"{LAB[co]} {pct(ratio(co,'fcf_rev',2025))}" for co in CO),
                  'Cash conversion lags earnings in inventory-build years (adidas FY22 and FY25, On FY22); capex / D&A is well below 1x for adidas because the CF D&A line includes right-of-use depreciation and impairment.',
                  'FCF is after lease principal (IFRS 16 moves it to financing); D&A on the CF face includes impairment for adidas/PUMA (D-036).'))
    notes.append(('EVA and CVA', 'EVA FY25 (native m): ' + '; '.join(f"{LAB[co]} {num(V('Ratios', 'G%d' % RR[(co,'eva')])):,.0f}" for co in CO) + '. CVA FY25: ' + '; '.join(f"{LAB[co]} {num(V('Ratios', 'G%d' % RR[(co,'cva')])):,.0f}" for co in CO),
                  'EVA is positive where ROIC > WACC (adidas FY25, On); CVA is more volatile because it uses actual cash flow, which swings with working capital.',
                  'One constant WACC per company is applied to all years (no historical WACC); CVA is a simplified cash surplus over capital charge (D-029), not the Ottosson gross-investment definition.'))
    notes.append(('Sportswear KPIs', 'DTC share FY25: ' + '; '.join(f"{LAB[co]} {pct(ratio(co,'dtc_share',2025))}" for co in CO) + '. Footwear share FY25: ' + '; '.join(f"{LAB[co]} {pct(ratio(co,'fw_share',2025))}" for co in CO),
                  'On is footwear-led and DTC-heavy (~42%); adidas DTC ~40%; PUMA DTC ~32% and wholesale-led.',
                  'Footwear / DTC are taken from product and channel tables that carry reconciling items (D-021); marketing spend is not available for PUMA in the ledger.'))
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
    ax.set_xticks(range(5)); ax.set_xticklabels(labs); ax.set_ylabel('%'); ax.set_title('WACC build-up (own cash-flow currency; On on USD basis, D-028)'); ax.legend(); ax.grid(alpha=.3, axis='y')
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
        ax.set_yticks(range(len(used))); ax.set_yticklabels([u.split(' (')[0] for u in used]); ax.invert_yaxis(); ax.legend(loc='lower right', fontsize=8)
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
