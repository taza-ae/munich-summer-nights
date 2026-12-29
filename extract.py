"""Read DWD historical archives and two windows from the ESA land cover map."""
from datetime import date,datetime,timedelta,timezone
from zoneinfo import ZoneInfo
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import argparse
import csv
import gzip
import hashlib
import json
import struct
import urllib.request

ROOT=Path(__file__).resolve().parent
SRC=ROOT/'src'
WEATHER='https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/air_temperature/historical/'
ARCHIVE='https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N48E009_Map.tif'
DWD={
    'stadt':('03379','19970701','c1386fc0637eb4db10455a7b1daf8b84132f23910c0fe922cf1a2127d9029377'),
    'airport':('01262','19920517','56d09edceb3c118087a1176860cfa0a4b5cb8cb207b0ad6cd969b53aea5a4eb9')}
COORDS={'stadt':(11.5429,48.1632),'airport':(11.8134,48.3477)}
CELLS={'stadt':(30155,33802,'b4b022bdbea2437b7a031adba9152af9ad8f07bfecb10fb4355ae24e9b504ebe'),
       'airport':(33401,31588,'f207ad7e44cbda318edd8324fb8dec224ef2a9c10281df6f1feb3a174e1dc361')}
CLASSES=(10,30,40,50,60,80)
TIMES=tuple(range(14,24))+tuple(range(9))
TZ=ZoneInfo('Europe/Berlin')


def dates():
    for year in range(2015,2026):
        for i in range(92):
            yield date(year,6,1)+timedelta(days=i)


def stamps(d):
    base=datetime(d.year,d.month,d.day,14,tzinfo=TZ)
    for h in range(19):
        at=base+timedelta(hours=h)
        assert at.utcoffset()==timedelta(hours=2) and at.hour==TIMES[h]
        yield at.astimezone(timezone.utc).strftime('%Y%m%d%H')


def source_url(key):
    code,start,_=DWD[key]
    return WEATHER+'stundenwerte_TU_'+code+'_'+start+'_20251231_hist.zip'


def station(key,raw,dest):
    code,_,checksum=DWD[key]
    if hashlib.sha256(raw).hexdigest()!=checksum:
        raise ValueError('DWD archive has changed. Check the source edition.')
    requested={t for d in dates() for t in stamps(d)}
    assert len(requested)==19228
    with ZipFile(BytesIO(raw)) as z:
        name=next(n for n in z.namelist() if n.startswith('produkt_tu_stunde'))
        lines=z.read(name).decode('cp1252').splitlines()
        data=[lines[0]]+[x for x in lines[1:] if x.split(';')[1] in requested]
        text=('\n'.join(data)+'\n').encode('utf-8')
        with (dest/(key+'.txt.gz')).open('wb') as stream:
            with gzip.GzipFile(filename='',fileobj=stream,mode='wb',mtime=0) as out:
                out.write(text)
        for name in z.namelist():
            if name.endswith('.txt') and name.startswith('Metadaten_') and any(
                    k in name for k in ['Stationsname','Parameter_tu','Geographie','Geraete_Lufttemperatur','Fehldaten']):
                (dest/name).write_text(z.read(name).decode('cp1252').replace('\r\n','\n'),encoding='utf-8')
    return {'station':code,'url':source_url(key),'zip_sha256':checksum,
            'selected_rows':len(data)-1,'uncompressed_sha256':hashlib.sha256(text).hexdigest()}


def remote_part(lo,hi):
    req=urllib.request.Request(ARCHIVE,headers={'Range':f'bytes={lo}-{hi}'})
    with urllib.request.urlopen(req,timeout=45) as resp:
        assert resp.status==206 and resp.headers['Content-Range'].startswith(f'bytes {lo}-{hi}/')
        return resp.read()


def window(key,folder):
    """Read only the blocks that cover this window. Local full-file input also works."""
    import rasterio
    from rasterio.io import MemoryFile
    from rasterio.windows import Window
    c,r,_=CELLS[key]
    def read(tile):
        assert tile.shape==(36000,36000) and tile.crs.to_epsg()==4326
        assert tuple(tile.bounds)==(9.,48.,12.,51.)
        return tile.read(1,window=Window(c,r,720,480))
    if folder:
        with rasterio.open(folder/ARCHIVE.split('/')[-1]) as tile:
            return read(tile)
    head=remote_part(0,65535)
    assert head[:4]==b'II*\x00'
    unpack=lambda fmt,i:struct.unpack_from('<'+fmt,head,i)
    base=unpack('I',4)[0]
    tags={code:(kind,n,p) for code,kind,n,p in (unpack('HHII',base+2+12*i) for i in range(unpack('H',base)[0]))}
    assert tags[322][2]==tags[323][2]==1024
    seq=lambda tag:unpack(str(tags[tag][1])+{4:'I',3:'H'}[tags[tag][0]],tags[tag][2])
    offsets,counts=seq(324),seq(325)
    blocks=[i*36+j for i in range(r//1024,(r+479)//1024+1) for j in range(c//1024,(c+719)//1024+1)]
    with MemoryFile() as mem:
        mem.write(head)
        for b in blocks:
            start,end=offsets[b]-4,offsets[b]+counts[b]+3
            assert 65536<=start<end<100000000
            mem.seek(start)
            mem.write(remote_part(start,end))
        with mem.open() as tile:
            return read(tile)


def compress(a):
    """Run lengths with three low bits reserved for the class index."""
    from itertools import groupby
    data=bytearray()
    for label,run in groupby(a.tobytes()):
        n=sum(1 for _ in run)*8+CLASSES.index(label)
        while n>=128:
            data.append((n&127)|128)
            n>>=7
        data.append(n)
    return bytes(data)


def extract(dest,folder):
    dest.mkdir(exist_ok=True,parents=True)
    manifest={'dwd':{},'worldcover':{'url':ARCHIVE,'windows':{}}}
    for key in COORDS:
        url=source_url(key)
        data=(folder/url.split('/')[-1]).read_bytes() if folder else urllib.request.urlopen(url,timeout=60).read()
        manifest['dwd'][key]=station(key,data,dest)
        print(key,'DWD archive verified')
        arr=window(key,folder)
        c,r,expected=CELLS[key]
        assert hashlib.sha256(arr.tobytes()).hexdigest()==expected
        (dest/(key+'.rle')).write_bytes(compress(arr))
        manifest['worldcover']['windows'][key]=dict(column=c,row=r,width=720,height=480,sha256=expected)
        print(key,'WorldCover window verified')
    (dest/'sources.json').write_text(json.dumps(manifest,indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--web',action='store_true')
    mode.add_argument('--local',type=Path)
    p.add_argument('destination',type=Path)
    args=p.parse_args()
    extract(args.destination,args.local)
