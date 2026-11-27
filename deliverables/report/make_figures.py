"""Report figures for the BAV sportswear report.

Every plotted number is read from model/.vals.pkl (the verified recalculation of
model/BAV_Sportswear_Model.xlsx). The only exceptions are the Porter and SPACE
scores, which are analyst judgements copied from findings/market_ir/industry.md (D-012).

Run: .venv/bin/python deliverables/report/make_figures.py
"""
import pickle
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'deliverables' / 'report' / 'figures'
OUT.mkdir(parents=True, exist_ok=True)
V = pickle.load(open(ROOT / 'model' / '.vals.pkl', 'rb'))

CO = ['adidas', 'PUMA', 'On']
# Palette shared with the slide template (deliverables/slides/slide_charts.py)
INK, ORANGE, AMBER, PINK = '#16120F', '#E0301E', '#C28A00', '#E45AA9'
MUTED, LINE, GREY = '#5E554E', '#E4DED7', '#BDB4AB'
COL = {'adidas': INK, 'PUMA': ORANGE, 'On': AMBER}
YRS = ['FY21', 'FY22', 'FY23', 'FY24', 'FY25']
OFF = {'adidas': 0, 'PUMA': 51, 'On': 102}          # Ratios sheet block offsets
ROFF = {'adidas': 0, 'PUMA': 73, 'On': 146}         # Recast sheet block offsets

plt.rcParams.update({
    'font.family': 'serif', 'font.serif': ['Liberation Serif', 'Times New Roman', 'DejaVu Serif'],
    'font.size': 9, 'axes.titlesize': 10, 'axes.labelsize': 9, 'legend.fontsize': 8,
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True,
    'grid.color': LINE, 'grid.linestyle': (0, (0.1, 3)), 'grid.linewidth': 1.6, 'lines.dash_capstyle': 'round', 'axes.axisbelow': True, 'savefig.dpi': 220,
    'axes.edgecolor': MUTED, 'xtick.color': MUTED, 'ytick.color': MUTED, 'text.color': INK, 'axes.labelcolor': INK,
})


def v(sheet, cell):
    x = V.get((sheet, cell))
    return x if isinstance(x, (int, float)) else np.nan


def ratio_row(co, r, cols='CDEFG'):
    return [v('RATIOS', f'{c}{r + OFF[co]}') for c in cols]


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, bbox_inches='tight')
    plt.close(fig)


# 1. Indexed revenue (EUR, 2021 = 100)
fig, ax = plt.subplots(figsize=(6.3, 2.6))
for co, r in zip(CO, (37, 38, 39)):
    ys = [v('COMPARE_EUR', f'{c}{r}') for c in 'CDEFG']
    ax.plot(YRS, ys, marker='o', color=COL[co], lw=1.8, label=co)
    ax.annotate(f'{ys[-1]:.0f}', (4, ys[-1]), textcoords='offset points', xytext=(6, -3), color=COL[co], fontsize=8)
ax.set_ylabel('Index (FY21 = 100, EUR)')
ax.legend(frameon=False, loc='upper left')
save(fig, 'fig01_indexed_revenue.png')

# 2. Gross margin and adjusted EBIT margin
fig, axs = plt.subplots(1, 2, figsize=(6.3, 2.5))
for co in CO:
    axs[0].plot(YRS, [x * 100 for x in ratio_row(co, 10)], marker='o', color=COL[co], label=co)
    axs[1].plot(YRS, [x * 100 for x in ratio_row(co, 13)], marker='o', color=COL[co], label=co)
axs[0].set_title('Gross margin (%)')
axs[1].set_title('Adjusted EBIT margin, recast (%)')
axs[1].axhline(0, color=MUTED, lw=0.8)
axs[0].legend(frameon=False)
save(fig, 'fig02_margins.png')

# 3. DuPont: ROE trend and FY25 three-step drivers (user-requested, D-049)
fig, axs = plt.subplots(1, 2, figsize=(6.3, 2.5), gridspec_kw={'width_ratios': [1, 1.15]})
for co in CO:
    axs[0].plot(YRS[1:], [x * 100 for x in ratio_row(co, 22, 'DEFG')], marker='o', color=COL[co], label=co)
axs[0].axhline(0, color=MUTED, lw=0.8)
axs[0].set_title('Return on equity (%)')
axs[0].legend(frameon=False, fontsize=7)
labels = ['Net margin\n(x10)', 'Asset\nturnover', 'Equity\nmultiplier']
x = np.arange(3)
for i, co in enumerate(CO):
    vals = [v('RATIOS', f'G{19 + OFF[co]}') * 10, v('RATIOS', f'G{20 + OFF[co]}'), v('RATIOS', f'G{21 + OFF[co]}')]
    axs[1].bar(x + (i - 1) * 0.26, vals, 0.26, color=COL[co], label=co)
axs[1].set_xticks(x, labels)
axs[1].axhline(0, color=MUTED, lw=0.8)
axs[1].set_title('FY25 DuPont drivers (3-step)')
save(fig, 'fig03_dupont.png')

# 4. ROIC against WACC
fig, ax = plt.subplots(figsize=(6.3, 2.4))
for co, wc in zip(CO, 'CDE'):
    ax.plot(YRS[1:], [x * 100 for x in ratio_row(co, 30, 'DEFG')], marker='o', color=COL[co], label=f'{co} ROIC')
    ax.axhline(v('COSTOFCAPITAL', f'{wc}26') * 100, color=COL[co], ls=(0, (1, 2)), lw=1.2)
ax.axhline(0, color=MUTED, lw=0.8)
ax.set_ylabel('%')
ax.text(3.05, v('COSTOFCAPITAL', 'C26') * 100 + 0.6, 'dotted lines = WACC', fontsize=7, color=MUTED, ha='right')
ax.legend(frameon=False, ncol=3, loc='upper left')
save(fig, 'fig04_roic_wacc.png')

# 4b. Economic value added (native currency), Ratios EVA row
fig, axs = plt.subplots(1, 3, figsize=(6.3, 2.3))
for ax, co in zip(axs, CO):
    ys = ratio_row(co, 53, 'DEFG')
    ax.bar(YRS[1:], ys, color=[COL[co] if y >= 0 else GREY for y in ys])
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.set_title(f"{co} ({'CHF' if co == 'On' else 'EUR'} m)")
    ax.tick_params(axis='x', labelsize=7)
save(fig, 'fig13_eva.png')

# 5. Working capital and leverage
fig, axs = plt.subplots(1, 2, figsize=(6.3, 2.5))
for co in CO:
    axs[0].plot(YRS, ratio_row(co, 39), marker='o', color=COL[co], label=co)
    axs[1].plot(YRS, ratio_row(co, 41), marker='o', color=COL[co], label=co)
axs[0].set_title('Cash conversion cycle (days)')
axs[1].set_title('Net debt incl. leases / adj. EBITDA (x)')
axs[1].axhline(0, color=MUTED, lw=0.8)
axs[0].legend(frameon=False, fontsize=7)
save(fig, 'fig05_wc_leverage.png')

# 6. Free cash flow after leases (native currency)
fig, axs = plt.subplots(1, 3, figsize=(6.3, 2.3))
for ax, co in zip(axs, CO):
    ys = [v('RECAST', f'{c}{70 + ROFF[co]}') for c in 'CDEFG']
    ax.bar(YRS, ys, color=[COL[co] if y >= 0 else GREY for y in ys])
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.set_title(f"{co} ({'CHF' if co == 'On' else 'EUR'} m)")
    ax.tick_params(axis='x', labelsize=7)
save(fig, 'fig06_fcf.png')

# 7. WACC build-up
fig, ax = plt.subplots(figsize=(6.3, 2.4))
x = np.arange(3)
rf = [v('COSTOFCAPITAL', f'{c}10') * 100 for c in 'CDE']
eqp = [v('COSTOFCAPITAL', f'{c}9') * v('COSTOFCAPITAL', f'{c}11') * 100 for c in 'CDE']
ke = [v('COSTOFCAPITAL', f'{c}12') * 100 for c in 'CDE']
wacc = [v('COSTOFCAPITAL', f'{c}26') * 100 for c in 'CDE']
ax.bar(x - 0.18, rf, 0.34, color=LINE, label='Risk-free rate')
ax.bar(x - 0.18, eqp, 0.34, bottom=rf, color=GREY, label='Beta x ERP')
ax.bar(x + 0.18, wacc, 0.34, color=[COL[c] for c in CO], label='WACC')
for i in range(3):
    ax.text(i - 0.18, ke[i] + 0.15, f'Ke {ke[i]:.2f}%', ha='center', fontsize=7)
    ax.text(i + 0.18, wacc[i] + 0.15, f'{wacc[i]:.2f}%', ha='center', fontsize=7)
ax.set_xticks(x, ['adidas (EUR)', 'PUMA (EUR)', 'On (CHF)'])
ax.set_ylabel('%')
ax.legend(frameon=False, ncol=3, loc='upper right', fontsize=7)
ax.set_ylim(0, max(ke) + 1.6)
save(fig, 'fig07_wacc.png')

# 8. Scenario values against price
fig, axs = plt.subplots(1, 3, figsize=(6.3, 2.4))
for ax, co, r, pc in zip(axs, CO, (5, 11, 17), 'BCD'):
    ys = [v('SCENARIOS', f'{c}{r}') for c in 'CDE']
    ax.bar(['Downside', 'Base', 'Upside'], ys, color=COL[co], alpha=0.85)
    price = v('SUMMARY', f'{pc}5')
    ax.axhline(price, color=INK, ls=(0, (1, 2)), lw=1.4, label=f'Price {price:.2f}')
    ax.axhline(v('SCENARIOS', f'F{r}'), color=PINK, lw=1.4, label=f"Weighted {v('SCENARIOS', f'F{r}'):.2f}")
    ax.set_title(f"{co} ({'USD' if co == 'On' else 'EUR'}/share)")
    ax.legend(frameon=False, fontsize=6.5, loc='upper left')
    ax.tick_params(axis='x', labelsize=7)
    ax.set_ylim(0, max(ys) * 1.32)
save(fig, 'fig08_scenarios.png')


# 9. Sensitivity heatmaps (Gordon value per share: WACC x g)
def grid(top):
    gs = [v('SENSITIVITY', f'{c}{top}') for c in 'BCDEF']
    ws = [v('SENSITIVITY', f'A{top + i}') for i in range(1, 6)]
    m = np.array([[v('SENSITIVITY', f'{c}{top + i}') for c in 'BCDEF'] for i in range(1, 6)])
    return gs, ws, m


fig, axs = plt.subplots(1, 3, figsize=(6.6, 2.5))
for ax, co, top in zip(axs, CO, (5, 22, 39)):
    gs, ws, m = grid(top)
    ax.imshow(m, cmap='RdYlGn', aspect='auto')
    ax.set_xticks(range(5), [f'{g * 100:.1f}' for g in gs], fontsize=6.5)
    ax.set_yticks(range(5), [f'{w * 100:.2f}' for w in ws], fontsize=6.5)
    ax.set_xlabel('Terminal growth (%)', fontsize=7)
    ax.set_ylabel('WACC (%)', fontsize=7)
    ax.grid(False)
    for i in range(5):
        for j in range(5):
            ax.text(j, i, f'{m[i, j]:.0f}', ha='center', va='center', fontsize=6.5)
    ax.set_title(f"{co} ({'USD' if co == 'On' else 'EUR'})", fontsize=9)
save(fig, 'fig09_sensitivity.png')

# 10. Peer multiples
fig, axs = plt.subplots(1, 2, figsize=(6.3, 2.6))
peers = [V[('RELATIVE', f'A{r}')] for r in range(5, 11)]
for ax, col, scol, title in zip(axs, ('L', 'M'), ('K', 'L'), ('EV/EBITDA (x)', 'P/E (x)')):  # subject rows sit one column left
    names = peers + ['adidas*', 'On*']
    ys = [v('RELATIVE', f'{col}{r}') for r in range(5, 11)] + [v('RELATIVE', f'{scol}16'), v('RELATIVE', f'{scol}18')]
    colors = [GREY] * 6 + [COL['adidas'], COL['On']]
    ax.barh(names, ys, color=colors)
    med = v('RELATIVE', f'{col}11')
    ax.axvline(med, color=INK, ls=(0, (1, 2)), lw=1.4)
    ax.text(med, -0.9, f' median {med:.1f}', fontsize=7)
    ax.set_title(title, pad=14)
    ax.invert_yaxis()
    ax.tick_params(axis='y', labelsize=7)
save(fig, 'fig10_peers.png')

# 11. Value range by method (Module 6.1: report ranges, not points)
fig, axs = plt.subplots(3, 1, figsize=(6.6, 5.0))
methods = ['DCF Gordon (WACC, g ±0.5pp)', 'DCF exit multiple (±20%)', 'Scenarios (downside to upside)',
           'Relative multiples', '2-year trading range']
assert all(str(V.get(('SUMMARY', f'A{r}'))).startswith('DCF Gordon') for r in (37, 42, 47))  # rows moved once; check labels
assert str(V.get(('SUMMARY', 'A31'))).startswith('Relative value used') and str(V.get(('COSTOFCAPITAL', 'A26'))).startswith('WACC')
for ax, co, start, pc in zip(axs, CO, (37, 42, 47), 'BCD'):
    for i in range(5):
        lo, hi = v('SUMMARY', f'C{start + i}'), v('SUMMARY', f'D{start + i}')
        if co == 'PUMA' and i == 3:          # EV/EBITDA and P/E n.m.; show the 2027E fallback point (D-040)
            lo = hi = v('SUMMARY', 'C31')
            ax.plot([lo], [i], 'o', color=COL[co])
            ax.text(lo + 0.6, i, f'{lo:.2f} (2027E EV/EBITDA fallback)', va='center', fontsize=7)
            continue
        ax.barh(i, hi - lo, left=lo, color=COL[co], alpha=0.75, height=0.6)
        ax.text(hi, i, f' {lo:.0f}–{hi:.0f}', va='center', fontsize=7,
                bbox=dict(facecolor='white', edgecolor='none', pad=0.5, alpha=0.8))
    price = v('SUMMARY', f'{pc}5')
    ax.axvline(price, color=INK, ls=(0, (1, 2)), lw=1.4, label=f'Price {price:.2f}')
    ax.set_yticks(range(5), methods, fontsize=7)
    ax.invert_yaxis()
    ax.set_title(f"{co} ({'USD' if co == 'On' else 'EUR'} per share)", fontsize=9)
    ax.legend(frameon=False, fontsize=7, loc='lower left', bbox_to_anchor=(1.0, 0.0))
    ax.set_xlim(right=ax.get_xlim()[1] * 1.08)
save(fig, 'fig11_football.png')

# 12. Industry five forces and SPACE matrix (analyst scores, findings/market_ir/industry.md, D-012)
# Industry-level scores (D-050): one score per force for branded athletic footwear and apparel
forces = ['Rivalry', 'Buyer power', 'Supplier power', 'Threat of entry', 'Substitutes']
industry = [5, 3, 3, 3, 3]
space = {'adidas': (2, 1), 'PUMA': (0, -2), 'On': (2, 1)}
fig, ax1 = plt.subplots(figsize=(4.6, 2.2))
y = np.arange(len(forces))[::-1]
ax1.barh(y, industry, color=MUTED, height=0.55)
for yi, v in zip(y, industry):
    ax1.text(v + 0.1, yi, str(v), va='center', fontsize=7)
ax1.set_yticks(y, forces, fontsize=7)
ax1.set_xlim(0, 5.6)
ax1.set_xticks([1, 2, 3, 4, 5])
ax1.tick_params(axis='x', labelsize=7)
ax1.set_title('Industry five forces (1 low, 5 high)', fontsize=9)
save(fig, 'fig12a_five_forces.png')
fig, ax2 = plt.subplots(figsize=(3.6, 3.2))
ax2.axhline(0, color=MUTED, lw=0.8)
ax2.axvline(0, color=MUTED, lw=0.8)
for co in CO:
    x0, y0 = space[co]
    ax2.scatter(x0, y0, s=60, color=COL[co], zorder=3)
ax2.text(2.25, 1.25, 'adidas and On (2, 1)', fontsize=7.5)
ax2.text(0.25, -1.75, 'PUMA (0, −2)', fontsize=7.5, color=COL['PUMA'])
ax2.set_xlim(-4, 4)
ax2.set_ylim(-4, 4)
for (x0, y0, t) in ((2, 3, 'Aggressive'), (-2, 3, 'Conservative'), (-2, -3, 'Defensive'), (2, -3, 'Competitive')):
    ax2.text(x0, y0, t, ha='center', fontsize=7, color=MUTED)
ax2.set_xlabel('Industry strength + competitive advantage', fontsize=7)
ax2.set_ylabel('Financial strength + environmental stability', fontsize=7)
ax2.set_title('SPACE matrix position', fontsize=9)
save(fig, 'fig12b_space.png')

print('figures written:', sorted(p.name for p in OUT.glob('*.png')))
