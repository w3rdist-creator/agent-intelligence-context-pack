#!/usr/bin/env python3
"""Refresh public Yahoo Finance annual-history CSVs used by the context pack.

This writes derived annual CSVs under vault/Market Research/Data. Yahoo chart
API is unofficial/public and should be revalidated for serious use.
"""
import csv, datetime, json, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'vault' / 'Market Research' / 'Data'
OUT.mkdir(parents=True, exist_ok=True)
SYMBOLS = {
    'SP500': '%5EGSPC',
    'NASDAQ100': '%5ENDX',
    'DOW': '%5EDJI',
    'SPY': 'SPY',
    'QQQ': 'QQQ',
    'GLD': 'GLD',
    'TLT': 'TLT',
    'BTC-USD': 'BTC-USD',
}

def fetch(sym):
    url = f'https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1=-1325583000&period2={int(time.time())}&interval=1d&events=history&includeAdjustedClose=true'
    req = urllib.request.Request(url, headers={'User-Agent': 'agent-intelligence-context-pack/0.1'})
    res = json.loads(urllib.request.urlopen(req, timeout=45).read().decode('utf-8'))['chart']['result'][0]
    q = res['indicators']['quote'][0]
    rows = []
    for i, ts in enumerate(res['timestamp']):
        close = q['close'][i]
        if close is None:
            continue
        high = q['high'][i] or close
        low = q['low'][i] or close
        date = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).date().isoformat()
        rows.append({'date': date, 'year': date[:4], 'close': float(close), 'high': float(high), 'low': float(low)})
    return rows

def annualize(rows, source):
    by = {}
    for row in rows:
        by.setdefault(row['year'], []).append(row)
    out = []
    prev = None
    for year in sorted(by):
        rs = by[year]
        start, end = rs[0]['close'], rs[-1]['close']
        ret = '' if prev is None else end / prev - 1
        running_high = -1
        max_dd = 0
        for r in rs:
            running_high = max(running_high, r['high'])
            max_dd = min(max_dd, r['low'] / running_high - 1)
        out.append({
            'year': year,
            'start_date': rs[0]['date'],
            'end_date': rs[-1]['date'],
            'start_close': f'{start:.4f}',
            'end_close': f'{end:.4f}',
            'annual_return': '' if ret == '' else f'{ret:.6f}',
            'max_drawdown_from_year_high': f'{max_dd:.6f}',
            'year_high': f'{max(r["high"] for r in rs):.4f}',
            'year_low': f'{min(r["low"] for r in rs):.4f}',
            'trading_days': len(rs),
            'source': source,
        })
        prev = end
    return out

summary = []
for name, sym in SYMBOLS.items():
    rows = fetch(sym)
    annual = annualize(rows, f'Yahoo Finance chart API {urllib.parse.unquote(sym)}')
    path = OUT / f'{name.lower().replace("-", "_")}_annual_history.csv'
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(annual[0].keys()), lineterminator='
')
        writer.writeheader(); writer.writerows(annual)
    valid = [float(r['annual_return']) for r in annual if r['annual_return']]
    summary.append({
        'asset': name,
        'first_year': annual[0]['year'],
        'last_year': annual[-1]['year'],
        'years': len(annual),
        'best_year_return': f'{max(valid):.6f}' if valid else '',
        'worst_year_return': f'{min(valid):.6f}' if valid else '',
        'source': f'Yahoo Finance chart API {urllib.parse.unquote(sym)}',
    })
with (OUT / 'market_data_inventory.csv').open('w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=list(summary[0].keys()), lineterminator='
')
    writer.writeheader(); writer.writerows(summary)
print(OUT)
