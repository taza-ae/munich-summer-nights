"""Reconcile selecting by morning date versus afternoon date. Optional raw ZIP check."""
import argparse
import csv
from decimal import Decimal
from pathlib import Path
from hashlib import sha256
from io import BytesIO, TextIOWrapper
from zipfile import ZipFile
import json
import urllib.request

ROOT = Path(__file__).resolve().parent
PATH = ROOT/'docs/boundaries.csv'
CREDIT = 'Deutscher Wetterdienst (DWD) · 03379 and 01262 · 2015–2025 · CC BY 4.0'


def eligible(value):
    return value!='' and Decimal(value)>=3


def check():
    with PATH.open(encoding='utf-8') as f:
        edges = list(csv.DictReader(f))
    with (ROOT/'public/nights.csv').open(encoding='utf-8') as f:
        nights = list(csv.DictReader(f))
    assert [r['morning'] for r in edges]==[f'{y}-{mo}-01' for y in range(2015,2026) for mo in ('06','09')]
    dates = {r['morning']:r['stadt_minus_airport_06_c'] for r in nights}
    assert len(dates)==1012 and sum(x!='' for x in dates.values())==1007
    assert sum(eligible(v) for v in dates.values())==311
    for e in edges:
        d = e['morning']
        a,b = Decimal(e['stadt_06_c']),Decimal(e['airport_06_c'])
        assert a!=-999 and b!=-999 and Decimal(e['stadt_minus_airport_06_c'])==a-b
        assert int(e['city_at_least_3c_warmer'])==int(a-b>=3)
        if d.endswith('09-01'):
            assert dates.pop(d)==e['stadt_minus_airport_06_c']
        else:
            assert d not in dates
            dates[d]=e['stadt_minus_airport_06_c']
    assert len(dates)==1012 and sum(x!='' for x in dates.values())==1007
    assert sum(eligible(v) for v in dates.values())==310
    print('06:00 CEST with a city lead of at least 3°C, afternoon calendar 311/1007, morning calendar 310/1007')


def download():
    series = []
    src = json.loads((ROOT/'src/sources.json').read_text())['dwd']
    for key in ('stadt','airport'):
        s = src[key]
        raw = urllib.request.urlopen(s['url'],timeout=45).read()
        assert sha256(raw).hexdigest()==s['zip_sha256']
        values = {}
        with ZipFile(BytesIO(raw)) as z:
            name = next(n for n in z.namelist() if n.startswith('produkt_tu_stunde'))
            with z.open(name) as f:
                for r in csv.DictReader(TextIOWrapper(f,encoding='cp1252'),delimiter=';'):
                    t = r['MESS_DATUM']
                    if t[4:] in ('060104','090104') and 2015<=int(t[:4])<=2025:
                        assert int(r['QN_9'])==3 and t not in values
                        values[t] = Decimal(r['TT_TU'])
        assert len(values)==22
        series.append(values)
    city,airport = series
    rows = []
    for t in sorted(city):
        a,b = city[t],airport[t]
        assert min(a,b)>-999
        rows.append(dict(morning=t[:4]+'-'+t[4:6]+'-01',stadt_06_c=str(a),airport_06_c=str(b),
                         stadt_minus_airport_06_c=str(a-b),city_at_least_3c_warmer=str(int(a-b>=3)),source=CREDIT))
    return rows


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--web',action='store_true',help='Compare all 22 rows against both DWD archives.')
    p.add_argument('--export',type=Path,help='Write a new extract from the two DWD archives.')
    args = p.parse_args()
    if args.export:
        rows = download()
        with args.export.open('x',encoding='utf-8',newline='') as f:
            w = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    if args.web:
        with PATH.open(encoding='utf-8') as f:
            assert list(csv.DictReader(f))==download()
    check()
