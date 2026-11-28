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

# --- peer weekly prices for the bottom-up beta (D-072): same 97 week-starts as ours; the last week is pinned
#     to the 24-Nov daily close, as our own series are (the weekly bar fetched later runs past the valuation date)
pw = {'NKE': 'peer-NKE', 'ASICS': 'peer-7936.T', 'DECK': 'peer-DECK', 'LULU': 'peer-LULU', 'AS': 'peer-AS', 'ANTA': 'peer-2020.HK',
      'N225': 'idx-N225', 'HSI': 'idx-HSI'}
# match on ISO week: Yahoo stamps weeks with a fixed UTC offset, so a DST shift can move the label to the Sunday before
isowk = lambda d: (dt.date.fromisoformat(d) + dt.timedelta(days=1)).isocalendar()[:2]
def by_week(s): s = s.copy(); s.index = [isowk(d) for d in s.index]; return s[~s.index.duplicated(keep='last')]
p = pd.concat({k: by_week(chart(f'{R}/industry/{v}-yahoo-weekly-2y-2026-11-24.json')[0]) for k, v in pw.items()}, axis=1)
p = p.reindex([isowk(d) for d in w.index]); p.index = w.index
last = {k: chart(f'{R}/industry/peer-{t}-yahoo-2026-11-24.json')[0][VAL] for k, t in
        [('NKE', 'NKE'), ('ASICS', 'ASICS'), ('DECK', 'DECK'), ('LULU', 'LULU'), ('AS', 'AS'), ('ANTA', '2020.HK')]}
last.update({k: chart(f'{R}/industry/idx-{k}-yahoo-daily-2026-11.json')[0][VAL] for k in ['N225', 'HSI']})
p.iloc[-1] = pd.Series(last)
assert p.notna().all().all(), 'peer weekly series has gaps on our week grid'
p.round(4).to_csv(f'{P}/prices_weekly_2y_peers.csv')
tx = json.load(open(f'{R}/industry/peertax-yahoo-annualTaxRateForCalcs-2026-11-28.json'))
pd.DataFrame([(t, tx[t][-1][0], tx[t][-1][2]) for t in ['NKE', '7936.T', 'DECK', 'LULU', 'AS', '2020.HK']],
             columns=['ticker', 'fy_end', 'tax_rate']).to_csv(f'{P}/peer_tax_rates.csv', index=False)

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
# D-040: 6 peers. Amer Sports reports IFRS in USD (20-F; prospectus language). Anta: HKD price x HKDCNY (Yahoo, 24-Nov) vs CNY financials.
# Forward (NTM/2026E) multiples: Yahoo consensus needs an authenticated crumb, so they are NOT FOUND -> trailing for every peer (D-040 fallback).
peers = [('Nike', 'NKE', 'US GAAP'), ('ASICS', '7936.T', 'IFRS'), ('Deckers', 'DECK', 'US GAAP'), ('Lululemon', 'LULU', 'US GAAP'),
         ('Amer Sports', 'AS', 'IFRS'), ('Anta Sports', '2020.HK', 'HKFRS (IFRS-equivalent)')]
hk, _ = chart(f'{R}/industry/fx-HKDCNY-yahoo-2026-11-24.json')
out = []
for name, tk, gaap in peers:
    px, ccy = chart(f'{R}/industry/peer-{"ASICS" if tk=="7936.T" else tk}-yahoo-2026-11-24.json')
    f = json.load(open(f'{R}/industry/peerfund-{tk}-yahoo-2026-11-24.json'))
    fxp = float(hk[VAL]) if tk == '2020.HK' else 1.0   # price converted to the financial-statement currency
    if tk == '2020.HK': ccy = 'CNY'
    ni = series(f, 'annualNetIncome')
    cagr_years = len(ni) - 1
    out.append(dict(peer=name, ticker=tk, gaap=gaap, currency=ccy, price=float(px[VAL]) * fxp, shares_m=last(f, 'quarterlyOrdinarySharesNumber')[0] / 1e6,
        debt_m=(last(f, 'quarterlyLongTermDebt')[0] + last(f, 'quarterlyCurrentDebt')[0]) / 1e6,
        lease_m=last(f, 'quarterlyCapitalLeaseObligations')[0] / 1e6,
        cash_m=last(f, 'quarterlyCashCashEquivalentsAndShortTermInvestments')[0] / 1e6,
        nci_m=last(f, 'quarterlyMinorityInterest')[0] / 1e6,
        ttm_revenue_m=last(f, 'trailingTotalRevenue')[0] / 1e6, ttm_ebitda_m=last(f, 'trailingEBITDA')[0] / 1e6,
        ttm_net_income_m=last(f, 'trailingNetIncome')[0] / 1e6, bs_date=last(f, 'quarterlyOrdinarySharesNumber')[1],
        ni_first_m=ni[0] / 1e6, ni_last_m=ni[-1] / 1e6, ni_cagr_years=cagr_years,
        source_id=f'industry-MKT-peer-{"ASICS" if tk == "7936.T" else tk}-yahoo-2026-11-24',
        fund_source_id=f'industry-MKT-peerfund-{tk}-yahoo-2026-11-24',
        fx_source_id='industry-MKT-fx-HKDCNY-yahoo-2026-11-24' if tk == '2020.HK' else 'n/a',
        basis='trailing TTM (forward NOT FOUND: consensus needs authenticated feed)'))
pd.DataFrame(out).round(4).to_csv(f'{P}/peers_2026-11-24.csv', index=False)

# --- risk-free, ERP, CHF inflation (all parsed from the local raw copies; D-037, D-041)
import re, openpyxl, warnings
warnings.filterwarnings('ignore')
bund = [l for l in open(f'{R}/industry/rf-Bund10Y-bundesbank-2026-11-24.csv', encoding='utf-8-sig') if l.startswith('2026-11-24')][0].split(';')[1].replace(',', '.')
tnx, _ = chart(f'{R}/industry/rf-UST10Y-TNX-yahoo-2026-11-24.json')
te = open(f'{R}/industry/rf-CHF10Y-tradingeconomics-2026-11-25.html', errors='ignore').read()
chf = float(re.search(r'Switzerland 10Y Bond Yield held steady at ([\d.]+)% on November 25, 2026', te).group(1))
snb = [l.split(';') for l in open(f'{R}/industry/rf-CHF10Y-snb-rendeiduebd-2026.csv', encoding='utf-8-sig')
       if len(l.split(';')) == 4 and l.split(';')[1:3] == ['"CHF"', '"10J"'] and l.split(';')[3].strip().strip('"')]
snb_d, snb_v = snb[-1][0].strip('"'), float(snb[-1][3].strip().strip('"'))
fred = pd.read_csv(f'{R}/industry/rf-CHF10Y-oecd-fred-IRLTLT01CHM156N-monthly.csv').dropna()
cpi = pd.read_csv(f'{R}/industry/macro-CH-fred-CPALTT01CHA659N.csv').dropna()
ws_ = openpyxl.load_workbook(f'{R}/industry/erp-damodaran-ERPbymonth-2026-11.xlsx', data_only=True)['Historical ERP']
erp_rows = [r for r in ws_.iter_rows(values_only=True) if isinstance(r[0], dt.datetime) and r[0].date().isoformat() <= VAL and r[9] is not None]
erp_d, erp_v = erp_rows[-1][0].date().isoformat(), float(erp_rows[-1][9]) * 100
macro = [
 ('rf_EUR', float(bund), '%', 'Bund 10y Svensson par yield, Bundesbank BBSIS daily, 2026-11-24', 'industry-MKT-rf-Bund10Y-bundesbank-2026-11-24'),
 ('rf_USD', round(float(tnx[VAL]), 3), '%', 'US Treasury 10y (CBOE ^TNX close), 2026-11-24 (memo: used only for the On USD-basis sensitivity, D-037)', 'industry-MKT-rf-UST10Y-TNX-yahoo-2026-11-24'),
 ('rf_CHF', chf, '%', 'Swiss Confederation 10y, Trading Economics page saved 2026-11-25: "held steady at X% on November 25, 2026" (24-Nov print = same level). SNB cube has no print after 2025-07-31 (see rf_CHF_snb_last)', 'industry-MKT-rf-CHF10Y-tradingeconomics-2026-11-25'),
 ('rf_CHF_snb_last', snb_v, '%', f'SNB data portal cube rendeiduebd, 10y Confederation spot rate, last available print {snb_d} (month-end, not valuation date; D-043)', 'industry-MKT-rf-CHF10Y-snb-rendeiduebd-2026'),
 ('rf_CHF_oecd_oct26', float(fred.iloc[-1, 1]), '%', f'OECD long-term rate Switzerland (FRED IRLTLT01CHM156N), monthly {fred.iloc[-1, 0]}; cross-check', 'industry-MKT-rf-CHF10Y-oecd-fred-IRLTLT01CHM156N-monthly'),
 ('erp_mature', erp_v, '%', f'Damodaran implied ERP (T12m cash yield, S&P 500), start-of-month {erp_d} = latest published at the valuation date (D-041)', 'industry-MKT-erp-damodaran-ERPbymonth-2026-11'),
 ('cpi_CHF_avg10y', round(float(cpi.iloc[-10:, 1].mean()), 4), '%', f'Swiss CPI inflation, simple mean of last 10 annual prints to {cpi.iloc[-1, 0][:4]} (FRED CPALTT01CHA659N)', 'industry-MKT-macro-CH-fred-CPALTT01CHA659N'),
 ('cpi_CHF_avg5y', round(float(cpi.iloc[-5:, 1].mean()), 4), '%', f'Swiss CPI inflation, simple mean of last 5 annual prints to {cpi.iloc[-1, 0][:4]}', 'industry-MKT-macro-CH-fred-CPALTT01CHA659N'),
]
pd.DataFrame(macro, columns=['item', 'value', 'unit', 'description', 'source_id']).to_csv(f'{P}/macro_inputs.csv', index=False)

# --- year-end closes FY2021-25 (target WACC weights, D-038); last trading day of each calendar year in the daily files
ye = []
for co, path, tk in [('adidas', f'{R}/adidas/adidas-MKT-yahoo-daily-2021-2026-11-24.json', 'ADS.DE'), ('puma', f'{R}/puma/puma-MKT-yahoo-daily-2021-2026-11-24.json', 'PUM.DE'),
                     ('on', f'{R}/on/on-MKT-yahoo-daily-2021-2026-11-24.json', 'ONON')]:
    s_, ccy_ = chart(path); s_ = s_.dropna(); s_.index = pd.to_datetime(s_.index)
    for y in range(2021, 2026):
        x = s_[s_.index.year == y]
        ye.append((co, y, x.index[-1].date().isoformat(), float(x.iloc[-1]), ccy_, tk, os.path.basename(path).replace('.json', '')))
pd.DataFrame(ye, columns=['company', 'year', 'date', 'close', 'currency', 'ticker', 'file']).round(4).to_csv(f'{P}/prices_yearend_2021_2025.csv', index=False)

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
URLS = {'rf-CHF10Y-tradingeconomics': 'https://tradingeconomics.com/switzerland/government-bond-yield',
        'rf-CHF10Y-snb-rendeiduebd': 'https://data.snb.ch/api/cube/rendeiduebd/data/csv/en?fromDate=2026-01-01',
        'rf-CHF10Y-oecd-fred': 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=IRLTLT01CHM156N',
        'macro-CH-fred-CPALTT01': 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPALTT01CHA659N',
        'erp-damodaran': 'https://pages.stern.nyu.edu/~adamodar/pc/implprem/ERPbymonth.xlsx',
        'fx-HKDCNY-yahoo': 'https://query1.finance.yahoo.com/v8/finance/chart/HKDCNY=X',
        'peer-AS-yahoo': 'https://query1.finance.yahoo.com/v8/finance/chart/AS', 'peerfund-AS-yahoo': 'https://query1.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/AS',
        'idx-N225': 'https://query1.finance.yahoo.com/v8/finance/chart/%5EN225', 'idx-HSI': 'https://query1.finance.yahoo.com/v8/finance/chart/%5EHSI',
        'peertax-yahoo': 'https://query1.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/<ticker>?type=annualTaxRateForCalcs'}
src = open('data/SOURCES.md').read()
add = []
for f in sorted(set(glob.glob(f'{R}/*/*weekly-2y*') + glob.glob(f'{R}/*/*daily-2021*') + glob.glob(f'{R}/industry/*'))):
    b = os.path.basename(f)
    if not b.startswith(('idx-', 'peer', 'fx-', 'rf-', 'macro-', 'erp-')) and 'weekly-2y' not in b and 'daily-2021' not in b: continue
    if f in src: continue
    sid = {'adidas': 'adidas', 'puma': 'puma', 'on': 'on'}.get(f.split('/')[2], 'industry') + '-MKT-' + os.path.splitext(b)[0]
    sid = sid.replace('-MKT-adidas-MKT-', '-MKT-').replace('-MKT-puma-MKT-', '-MKT-').replace('-MKT-on-MKT-', '-MKT-')
    h = hashlib.sha256(open(f, 'rb').read()).hexdigest()
    url = next((u for k_, u in URLS.items() if b.startswith(k_)), 'see D-023')
    if 'yahoo-daily-2021' in b:
        ticker = {'adidas': 'ADS.DE', 'puma': 'PUM.DE', 'on': 'ONON'}[f.split('/')[2]]
        url = f'https://query1.finance.yahoo.com/v8/finance/chart/{ticker}'
    elif b.startswith('peer-') or b.startswith('peerfund-'):
        ticker = b.split('-')[1]
        ticker = '7936.T' if ticker == 'ASICS' else ticker
        endpoint = 'fundamentals-timeseries/v1/finance/timeseries' if b.startswith('peerfund-') else 'v8/finance/chart'
        url = f'https://query1.finance.yahoo.com/{"ws/" if b.startswith("peerfund-") else ""}{endpoint}/{ticker}'
    add.append(f'| {sid} | {f.split("/")[2]} | Market/rate data file {b} (Yahoo chart/fundamentals, ECB SDW, Bundesbank, SNB, FRED, Trading Economics or Damodaran; model-builder, D-023/D-042) | MKT | 2026-11-26 | {url} | {f} | {h} | 2026-11-26 |')
for sid, t, u in [('industry-WEB-rf-CHF10Y-tradingeconomics-2026-11-23', 'Swiss 10y yield ~0.54% on 23 Nov 2026 (Trading Economics news stream)', 'https://tradingeconomics.com/switzerland/government-bond-yield/news/601568'),
                  ('industry-WEB-damodaran-ctryprem-2026-01', 'Damodaran country risk premiums / mature ERP 4.23%, updated 5 Jan 2026', 'https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/ctryprem.html')]:
    if sid not in src: add.append(f'| {sid} | industry | {t} (web-viewed, no local copy) | WEB | 2026-11 | {u} | — | — | 2026-11-26 |')
if add:
    open('data/SOURCES.md', 'a').write('\n'.join(add) + '\n')
print('ok', len(add), 'sources added')
