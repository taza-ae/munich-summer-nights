"""Validate the shipped files independently of analysis.py, without network access."""
import base64
import csv
import gzip
import hashlib
import itertools
import json
import re
import struct
import zlib
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from statistics import median
from xml.etree import ElementTree

import numpy as np
from pyproj import Geod

ROOT = Path(__file__).resolve().parent
SRC, PUB = ROOT/'src', ROOT/'public'
MANIFEST = json.loads((SRC/'sources.json').read_text())
SITES = ('stadt', 'airport')
STAMP = {'stadt': ('03379', '515.37', '48.1632', '11.5429', '19970708'),
         'airport': ('01262', '445.50', '48.3477', '11.8134', '20110921')}
CLASSES = (10, 30, 40, 50, 60, 80)
FIELDS = ('tree_cover', 'grassland', 'cropland', 'built_up', 'bare_sparse', 'permanent_water')
HOURS = tuple((i+14)%24 for i in range(19))
PAYLOAD = json.loads(re.search(r'const \{air,images,land,dates,frames\}=(.+)', (PUB/'index.html').read_text()).group(1))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def table(path):
    with (ROOT/path).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def tenth(s):
    n = Decimal(s)*10
    assert n == int(n)
    return int(n)


def read_air(site):
    code, elevation, lat, lon, moved = STAMP[site]
    geo = (SRC/f'Metadaten_Geographie_{code}.txt').read_text().splitlines()
    assert any([x.strip() for x in s.split(';')[1:6]] == [elevation, lat, lon, moved, ''] for s in geo)
    equipment = (SRC/f'Metadaten_Geraete_Lufttemperatur_{code}.txt').read_text().splitlines()
    assert any(r[5:9] == ['2',moved,'20260419','PT 100 (Luft)'] for r in (s.split(';') for s in equipment))
    fields = (SRC/f'Metadaten_Parameter_tu_stunde_{code}.txt').read_text().splitlines()
    assert any(';TT_TU;Lufttemperatur;°C;' in s and ';Stundenwerte in UTC;' in s and ';20010401;2026' in s for s in fields)
    raw = gzip.decompress((SRC/f'{site}.txt.gz').read_bytes())
    assert sha(raw) == MANIFEST['dwd'][site]['uncompressed_sha256']
    records = {}
    for r in csv.DictReader(raw.decode().splitlines(),delimiter=';'):
        # Here the conversion runs in the other direction, using the fixed
        # CEST offset for summer rather than the time zone lookup in extract.py.
        dt = datetime.strptime(r['MESS_DATUM'],'%Y%m%d%H') + timedelta(hours=2)
        assert dt not in records and int(r['STATIONS_ID']) == int(code) and int(r['QN_9']) == 3
        records[dt] = None if Decimal(r['TT_TU']) == -999 else tenth(r['TT_TU'])
    assert len(records)==19228
    return records


def matches(row, h=16, warm=250, tol=10):
    if None in row.values():
        return False
    a,b = (row[k,h] for k in SITES)
    return min(a,b)>=warm and abs(a-b)<=tol


def gap(row, h):
    a,b = (row[k,h] for k in SITES)
    return a-b if None not in (a,b) else None


def weather():
    decoded = {k:read_air(k) for k in SITES}
    rows = table('public/nights.csv')
    assert len(rows)==1012 and len(rows[0])==50
    dates, pairs, html_air = [], {}, []
    partial = []
    for r in rows:
        d = date.fromisoformat(r['afternoon'])
        m = d + timedelta(days=1)
        assert r['morning']==str(m) and d not in pairs and 'DWD' in r['source']
        dates.append([str(d),str(m)])
        pairs[d] = row = {}
        for k in SITES:
            for h in HOURS:
                dt = datetime.combine(m if h<14 else d,datetime.min.time()).replace(hour=h)
                v = row[k,h] = decoded[k].pop(dt)
                html_air.append(-9999 if v is None else v)
                assert r[f'{k}_{h:02}_c'] == ('' if v is None else str(v/10))
            assert int(r[k+'_missing']) == sum(row[k,h] is None for h in HOURS)
        for h in (16,5,6,7,8):
            v = gap(row,h)
            assert r[f'stadt_minus_airport_{h:02}_c'] == ('' if v is None else str(v/10))
        full = None not in row.values()
        assert int(r['complete']) == full and r['matched'] == (str(int(matches(row))) if full else '')
        if not full:
            partial.append(d)
    assert not any(decoded.values()) and PAYLOAD['dates']==dates
    assert list(pairs)==[date(y,mo,d) for y in range(2015,2026) for mo,l in [(6,30),(7,31),(8,31)] for d in range(1,l+1)]
    assert partial==[date(2025,7,i) for i in range(12,17)]
    assert sum(r['stadt_missing']!='0' for r in rows)==0 and sum(int(r['airport_missing']) for r in rows)==89
    assert base64.b64decode(PAYLOAD['air'])==struct.pack('<38456h',*html_air)
    return pairs


def sensitivity(pairs):
    tests = table('docs/sensitivity.csv')
    yearly = table('docs/annual.csv')
    assert len(tests)==720 and [int(r['year']) for r in yearly]==list(range(2015,2026))
    grid = set(itertools.product((15,16,17),(200,250,280,300),(5,10,20),(5,6,7,8),(10,20,30,40,50)))
    for t in tests+yearly:
        args = (int(t['start_hour_cest']), tenth(t['min_both_c']), tenth(t['maximum_start_gap_c']),
                int(t['next_hour_cest']), tenth(t['threshold_c']))
        if 'year' in t:
            assert args==(16,250,10,6,30)
            source = [x for d,x in pairs.items() if d.year==int(t['year'])]
        else:
            grid.remove(args)
            source = pairs.values()
        h,warm,tol,end,threshold = args
        s = [gap(row,end) for row in source if matches(row,h,warm,tol)]
        assert int(t['matched'])==len(s)
        assert int(t['stadt_at_least_threshold'])==sum(v>=threshold for v in s)
        assert int(t['airport_at_least_threshold'])==sum(v<=-threshold for v in s)
        assert int(t['stadt_warmer'])==sum(v>0 for v in s)
        assert int(t['airport_warmer'])==sum(v<0 for v in s)
        assert int(t['same'])==s.count(0)
        assert float(t['median_stadt_minus_airport_c'])==median(s)/10
    assert not grid


def findings(pairs):
    selected = {d:r for d,r in pairs.items() if matches(r)}
    assert len(selected)==226
    def qualified(h):
        return {d for d,r in selected.items() if gap(r,h)>=30}
    five,six,seven,eight = (qualified(h) for h in range(5,9))
    assert [len(x) for x in (five,six,seven,eight)]==[97,86,31,4]
    assert eight < six and len(eight&seven)==2 and len(seven-six-eight)==5
    assert sum(abs(gap(selected[d],8))<=10 for d in six)==30
    assert sum(gap(r,6)-gap(r,16)>=30 for r in selected.values())==67
    g = [gap(row,6) for row in selected.values()]
    assert (median(g),g.count(0),sum(x>0 for x in g),sum(x<0 for x in g))==(24,4,201,21)
    assert median(gap(r,8) for r in selected.values())==7
    assert sum(gap(r,16)==10 or gap(r,16)==-10 for r in selected.values())==21
    assert sum(min(r[k,16] for k in SITES)==250 for r in selected.values())==6
    assert g.count(30)==5
    all_gaps = [gap(x,6) for x in pairs.values() if None not in x.values()]
    assert max(all_gaps)==78 and min(all_gaps)==-20
    assert [selected[date(2025,6,22)][k,h] for h in (16,6,8) for k in SITES]==[308,301,221,143,213,195]
    assert [selected[date(2019,6,10)][k,6] for k in SITES]==[137,157]
    for tol, n, count in [(5,123,40),(20,378,148)]:
        group = [r for r in pairs.values() if matches(r,tol=tol)]
        assert len(group)==n and sum(gap(r,6)>=30 for r in group)==count


def image(data):
    png = base64.b64decode(data)
    assert struct.unpack('>II',png[16:24])==(720,480)
    i = png.index(b'IDAT')
    block = zlib.decompress(png[i+4:i+4+int.from_bytes(png[i-4:i],'big')])
    assert len(block)==721*480 and not any(block[::721])
    indexes = b''.join(block[i+1:i+721] for i in range(0,len(block),721))
    return bytes(CLASSES[z] for z in indexes)


def decode(site):
    data = iter((SRC/(site+'.rle')).read_bytes())
    counts = bytearray()
    for first in data:
        run = [first]
        while run[-1]&128:
            run.append(next(data))
        n = sum((x%128)*128**i for i,x in enumerate(run))
        count,code = divmod(n,8)
        counts.extend(bytes([CLASSES[code]])*count)
    assert len(counts)==720*480
    return bytes(counts)


def cover():
    geo = Geod(ellps='WGS84')
    rows = table('public/landcover.csv')
    assert len(rows)==len(PAYLOAD['land'])==8
    assert [dict((k,str(v)) for k,v in r.items()) for r in PAYLOAD['land']]==rows
    base = []
    for i,site in enumerate(SITES):
        station,_,latitude,longitude,_ = STAMP[site]
        lon,lat = float(longitude),float(latitude)
        base.extend([lon,lat])
        window = MANIFEST['worldcover']['windows'][site]
        raw = decode(site)
        assert sha(raw)==window['sha256'] and image(PAYLOAD['images'][i])==raw
        cells = np.frombuffer(raw,dtype='u1')
        line,offset = np.divmod(np.arange(cells.size),720)
        x = 9 + (offset + window['column'] + .5)/12000
        y = 51 - (line + window['row'] + .5)/12000
        _,_,d = geo.inv(x,y,np.full(x.shape,lon),np.full(y.shape,lat))
        assert d.min()<7 and d.reshape(480,720)[[0,-1]].min()>2000
        assert d.reshape(480,720)[:,[0,-1]].min()>2000
        for j,rad in enumerate((250,500,1000,2000)):
            r = rows[4*i+j]
            assert r['site']==site and r['station']==station and r['map_year']=='2021'
            assert r['longitude']==longitude and r['latitude']==latitude
            assert int(r['radius_m'])==rad
            counts = np.bincount(cells[d<=rad],minlength=81)
            n = int(counts.sum())
            assert int(r['cells'])==n and sum(counts[k] for k in CLASSES)==n
            for field,code in zip(FIELDS,CLASSES):
                assert int(r[field+'_cells'])==counts[code]
                assert abs(float(r[field+'_pct'])-100*counts[code]/n)<.000000501
    assert abs(geo.inv(*base)[2]-28711.4)<.001


def supplements(pairs):
    hours = table('docs/hours.csv')
    patterns = table('docs/patterns.csv')
    assert len(hours)==38 and len(patterns)==16
    for label in ('matched','all_complete'):
        values = [r for r in pairs.values() if None not in r.values() and (matches(r) or label=='all_complete')]
        for h in HOURS:
            [record] = [r for r in hours if r['sample']==label and int(r['hour_cest'])==h]
            x = [gap(row,h) for row in values]
            assert int(record['day_offset'])==(h<14)
            assert int(record['n'])==len(x)
            assert int(record['stadt_at_least_3c_warmer'])==sum(i>=30 for i in x)
            assert int(record['airport_at_least_3c_warmer'])==sum(i<=-30 for i in x)
            assert int(record['within_1c'])==sum(-10<=i<=10 for i in x)
            assert int(record['stadt_warmer'])==sum(i>0 for i in x)
            assert int(record['same'])==x.count(0)
            assert int(record['airport_warmer'])==sum(i<0 for i in x)
            assert float(record['median_stadt_minus_airport_c'])==median(x)/10
        for test in itertools.product((0,1),repeat=3):
            [record] = [r for r in patterns if r['sample']==label and
                        tuple(int(r[k]) for k in ('test_06','test_07','test_08'))==test]
            assert int(record['n'])==len(values)
            assert int(record['mornings'])==sum(tuple(gap(row,h)>=30 for h in (6,7,8))==test for row in values)
    assert [gap(pairs[date(2018,7,31)],h) for h in (6,7,8)]==[32,25,32]
    assert [gap(pairs[date(2019,8,31)],h) for h in (6,7,8)]==[37,24,40]


def graphics():
    for folder,lang in [(PUB,'en'),(ROOT/'docs/de','de')]:
        for name in ('main','stations','hours'):
            if name=='hours' and lang=='en':
                folder = ROOT/'docs'
            png = (folder/(name+'.png')).read_bytes()
            assert png[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',png[16:24])==(2400,2400)
            svg = ElementTree.parse(folder/(name+'.svg')).getroot()
            assert svg.get('lang')==lang
            images = svg.findall('.//{http://www.w3.org/2000/svg}image')
            if name=='stations':
                assert len(images)==2
                for site,im in zip(SITES,images):
                    assert image(im.get('href').split(',')[1])==decode(site)
            else:
                assert not images
    assert (ROOT/'story.json').read_bytes()==(PUB/'story.json').read_bytes()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Checks require Python assertions')
    for line in (ROOT/'INPUTS.sha256').read_text().splitlines():
        expected,path = line.split('  ')
        assert sha((ROOT/path).read_bytes())==expected
    from calendar_check import check as calendar_check
    calendar_check()
    pairs = weather()
    findings(pairs)
    sensitivity(pairs)
    supplements(pairs)
    print('DWD verified, 38,456 hourly entries, 1,012 nights, 11 years and 720 settings')
    cover()
    graphics()
    print('WorldCover verified, 691,200 cells, eight circles, six figures and page input')
