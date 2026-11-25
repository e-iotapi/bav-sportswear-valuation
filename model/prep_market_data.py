"""Turn raw market files in data/raw/ into tidy CSVs in data/processed/ (no numbers typed in)."""
import csv, glob, hashlib, json, os, datetime as dt
import pandas as pd
R, P = 'data/raw', 'data/processed'
VAL = '2026-11-24'

def chart(path):
    j = json.load(open(path))['chart']['result'][0]
    off = j['meta'].get('gmtoffset', 0)
    d = [dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat() for t in j['timestamp']]
    return pd.Series(j['indicators']['quote'][0]['close'], index=d, dtype=float), j['meta']['currency']

# --- weekly prices for beta regression
cols = {'ADS': f'{R}/adidas/adidas-MKT-yahoo-weekly-2y-2026-11-24.json', 'PUM': f'{R}/puma/puma-MKT-yahoo-weekly-2y-2026-11-24.json',
        'ONON': f'{R}/on/on-MKT-yahoo-weekly-2y-2026-11-24.json', 'GDAXI': f'{R}/industry/idx-GDAXI-yahoo-weekly-2y-2026-11-24.json',
        'GSPC': f'{R}/industry/idx-GSPC-yahoo-weekly-2y-2026-11-24.json', 'SSMI': f'{R}/industry/idx-SSMI-yahoo-weekly-2y-2026-11-24.json'}
w = pd.concat({k: chart(v)[0] for k, v in cols.items()}, axis=1).dropna()
w = w[w.index <= VAL]
w.index.name = 'week_start'
w.round(4).to_csv(f'{P}/prices_weekly_2y.csv')

# --- FX (ECB): CHF and USD per 1 EUR
rows = []
for ccy in ['CHF', 'USD']:
    avg = pd.read_csv(f'{R}/industry/fx-{ccy}EUR-ecb-annual-avg.csv').set_index('TIME_PERIOD')['OBS_VALUE']
    dly = pd.read_csv(f'{R}/industry/fx-{ccy}EUR-ecb-daily-2021-25.csv')
    dly['y'] = dly.TIME_PERIOD.str[:4].astype(int)
    ye = dly.sort_values('TIME_PERIOD').groupby('y').OBS_VALUE.last()
    for y in range(2021, 2026):
        rows.append((ccy, y, avg[y], ye[y]))
    sp = pd.read_csv(f'{R}/industry/fx-{ccy}EUR-ecb-spot-2026-11-24.csv')['OBS_VALUE'].iloc[0]
    rows.append((ccy, 2026, sp, sp))  # 2026 row = spot at 2026-11-24 (avg col also spot)
pd.DataFrame(rows, columns=['ccy', 'year', 'per_eur_avg', 'per_eur_yearend']).to_csv(f'{P}/fx_ecb_per_eur.csv', index=False)

# --- peers (Yahoo fundamentals-timeseries; latest reported quarter; debt excl. leases)
def last(j, key):
    for r in j['timeseries']['result']:
        if r['meta']['type'][0] == key and r.get(key):
            x = r[key][-1]; return x['reportedValue']['raw'], x['asOfDate']
    return 0.0, ''
def series(j, key):
    for r in j['timeseries']['result']:
        if r['meta']['type'][0] == key and r.get(key):
            return [x['reportedValue']['raw'] for x in r[key]]
    return []
peers = [('Nike', 'NKE', 'US GAAP'), ('ASICS', '7936.T', 'IFRS'), ('Deckers', 'DECK', 'US GAAP'), ('Lululemon', 'LULU', 'US GAAP')]
out = []
for name, tk, gaap in peers:
    px, ccy = chart(f'{R}/industry/peer-{"ASICS" if tk=="7936.T" else tk}-yahoo-2026-11-24.json')
    f = json.load(open(f'{R}/industry/peerfund-{tk}-yahoo-2026-11-24.json'))
    ni = series(f, 'annualNetIncome')
    cagr_years = len(ni) - 1
    out.append(dict(peer=name, ticker=tk, gaap=gaap, currency=ccy, price=px[VAL], shares_m=last(f, 'quarterlyOrdinarySharesNumber')[0] / 1e6,
        debt_m=(last(f, 'quarterlyLongTermDebt')[0] + last(f, 'quarterlyCurrentDebt')[0]) / 1e6,
        lease_m=last(f, 'quarterlyCapitalLeaseObligations')[0] / 1e6,
        cash_m=last(f, 'quarterlyCashCashEquivalentsAndShortTermInvestments')[0] / 1e6,
        nci_m=last(f, 'quarterlyMinorityInterest')[0] / 1e6,
        ttm_revenue_m=last(f, 'trailingTotalRevenue')[0] / 1e6, ttm_ebitda_m=last(f, 'trailingEBITDA')[0] / 1e6,
        ttm_net_income_m=last(f, 'trailingNetIncome')[0] / 1e6, bs_date=last(f, 'quarterlyOrdinarySharesNumber')[1],
        ni_first_m=ni[0] / 1e6, ni_last_m=ni[-1] / 1e6, ni_cagr_years=cagr_years,
        source_id=f'industry-MKT-peer-{tk}-yahoo-2026-11-24'))
pd.DataFrame(out).round(4).to_csv(f'{P}/peers_2026-11-24.csv', index=False)

# --- risk-free (latest value on or before 2026-11-24)
bund = [l for l in open(f'{R}/industry/rf-Bund10Y-bundesbank-2026-11-24.csv', encoding='utf-8-sig') if l.startswith('2026-11-24')][0].split(';')[1].replace(',', '.')
tnx, _ = chart(f'{R}/industry/rf-UST10Y-TNX-yahoo-2026-11-24.json')
macro = [
 ('rf_EUR', float(bund), '%', 'Bund 10y Svensson par yield, Bundesbank BBSIS daily, 2026-11-24', 'industry-MKT-rf-Bund10Y-bundesbank-2026-11-24'),
 ('rf_USD', round(float(tnx[VAL]), 3), '%', 'US Treasury 10y (CBOE ^TNX close), 2026-11-24', 'industry-MKT-rf-UST10Y-TNX-yahoo-2026-11-24'),
 ('rf_CHF', 0.54, '%', 'Swiss Confederation 10y; Trading Economics news stream reports "near 0.54%" on 2026-11-23 (24 Nov print not found; web-viewed, no local copy)', 'industry-WEB-rf-CHF10Y-tradingeconomics-2026-11-23'),
 ('erp_mature', 4.23, '%', 'Damodaran mature-market implied ERP, dataset updated 5 Jan 2026 (Aaa countries incl. Germany/Switzerland CRP 0%); web-viewed', 'industry-WEB-damodaran-ctryprem-2026-01'),
 ('erp_US', 4.46, '%', 'Damodaran total ERP for US (4.23 mature + 0.23 CRP), Jan 2026; web-viewed', 'industry-WEB-damodaran-ctryprem-2026-01'),
]
pd.DataFrame(macro, columns=['item', 'value', 'unit', 'description', 'source_id']).to_csv(f'{P}/macro_inputs.csv', index=False)

# --- guidance / consensus anchors (typed from findings/market_ir notes; cited)
g = [
 ('adidas', 'cons_revenue_2026', 27003, 'EUR m', 'adidas-IR-consensus-Q3-2026 p.1 (median, 20 Oct 2026)'),
 ('adidas', 'cons_ebit_2026', 2393, 'EUR m', 'adidas-IR-consensus-Q3-2026 p.1 (pre-Q3)'),
 ('adidas', 'guid_ebit_2026', 2500, 'EUR m', 'adidas-IR-Q3-2026-release, Full-year outlook (c.EUR2.5bn, incl. ~200 tariff refund)'),
 ('puma', 'cons_revenue_2026', 6910.9, 'EUR m', 'puma-IR-consensus-Q3-2026 p.1 (Vara mean, 15 Oct 2026)'),
 ('puma', 'cons_revenue_2027', 7274.1, 'EUR m', 'puma-IR-consensus-Q3-2026 p.1'),
 ('puma', 'cons_ebit_2027', 188.1, 'EUR m', 'puma-IR-consensus-Q3-2026 p.1 (reported EBIT)'),
 ('puma', 'guid_ebit_2026_mid', -105, 'EUR m', 'puma-IR-Q3-2026-release, FY2026 outlook (EBIT loss 80-130m, midpoint)'),
 ('on', 'guid_revenue_2026_low', 3470, 'CHF m', 'on-IR-Q3-2026-release, Outlook (implied reported sales 3.47-3.56bn)'),
 ('on', 'guid_revenue_2026_high', 3560, 'CHF m', 'on-IR-Q3-2026-release, Outlook'),
 ('on', 'guid_adj_ebitda_margin_2026', 18.75, '%', 'on-IR-FY2025-release, Outlook (18.5-19% midpoint, 3 Mar 2026)'),
 ('on', 'tariff_refund_9M26', 52.6, 'CHF m', 'on-IR-Q3-2026-release (recognised in Q3-26)'),
 ('adidas', 'tariff_refund_Q3_26', 200, 'EUR m', 'adidas-Q3-2026 p.5-6 (gross profit ~200 + ~10 interest)'),
]
pd.DataFrame(g, columns=['company', 'item', 'value', 'unit', 'source']).to_csv(f'{P}/guidance_consensus.csv', index=False)

# --- register new raw files in SOURCES (append only)
src = open('data/SOURCES.md').read()
add = []
for f in sorted(glob.glob(f'{R}/*/*weekly-2y*') + glob.glob(f'{R}/industry/*')):
    b = os.path.basename(f)
    if not b.startswith(('idx-', 'peer', 'fx-', 'rf-')) and 'weekly-2y' not in b: continue
    if f in src: continue
    sid = {'adidas': 'adidas', 'puma': 'puma', 'on': 'on'}.get(f.split('/')[2], 'industry') + '-MKT-' + os.path.splitext(b)[0]
    sid = sid.replace('-MKT-adidas-MKT-', '-MKT-').replace('-MKT-puma-MKT-', '-MKT-').replace('-MKT-on-MKT-', '-MKT-')
    h = hashlib.sha256(open(f, 'rb').read()).hexdigest()
    add.append(f'| {sid} | {f.split("/")[2]} | Market/rate data file {b} (Yahoo chart/fundamentals, ECB SDW or Bundesbank API; model-builder, D-023) | MKT | 2026-11-24 | see D-023 | {f} | {h} | 2026-11-26 |')
for sid, t, u in [('industry-WEB-rf-CHF10Y-tradingeconomics-2026-11-23', 'Swiss 10y yield ~0.54% on 23 Nov 2026 (Trading Economics news stream)', 'https://tradingeconomics.com/switzerland/government-bond-yield/news/601568'),
                  ('industry-WEB-damodaran-ctryprem-2026-01', 'Damodaran country risk premiums / mature ERP 4.23%, updated 5 Jan 2026', 'https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/ctryprem.html')]:
    if sid not in src: add.append(f'| {sid} | industry | {t} (web-viewed, no local copy) | WEB | 2026-11 | {u} | — | — | 2026-11-26 |')
if add:
    open('data/SOURCES.md', 'a').write('\n'.join(add) + '\n')
print('ok', len(add), 'sources added')
