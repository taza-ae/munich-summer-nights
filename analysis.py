"""Daily temperature pairs and independent land cover context for two Munich stations."""
from datetime import timedelta
from decimal import Decimal
from itertools import product
from pathlib import Path
import csv
import gzip
import hashlib

import numpy as np
from pyproj import Geod

from extract import CELLS,CLASSES,COORDS,DWD,ROOT,SRC,TIMES,dates,stamps

OUT,DOC=ROOT/'public',ROOT/'docs'
SITES=tuple(COORDS)
NAMES=('München-Stadt','München-Flughafen')
RADII=(250,500,1000,2000)
LABELS=('tree_cover','grassland','cropland','built_up','bare_sparse','permanent_water')
NULL=-9999
DAYS=list(dates())
COVER_CREDIT='© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium'
SOURCE='Deutscher Wetterdienst (DWD) · 03379 and 01262 · 2015–2025 · CC BY 4.0'


def write(path,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def verify():
    for line in (ROOT/'INPUTS.sha256').read_text().splitlines():
        h,p=line.split('  ')
        assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p


def data():
    values=[]
    for key in SITES:
        lookup={}
        with gzip.open(SRC/(key+'.txt.gz'),'rt',encoding='utf-8') as f:
            for r in csv.DictReader(f,delimiter=';'):
                stamp=r['MESS_DATUM']
                assert int(r['STATIONS_ID'])==int(DWD[key][0])
                assert stamp not in lookup and int(r['QN_9'])==3
                t=Decimal(r['TT_TU'])*10
                assert t==int(t)
                lookup[stamp]=NULL if t==-9990 else int(t)
        assert len(lookup)==19228
        values.append([[lookup[s] for s in stamps(d)] for d in DAYS])
    # Preserve tenths of a degree as integers through all threshold decisions.
    return np.asarray(values,dtype=np.int16).transpose(1,0,2)


def complete(arr):
    return (arr!=NULL).all(axis=(1,2))


def select(arr,start=16,minimum=250,margin=10):
    temperatures=arr[:,:,TIMES.index(start)]
    return complete(arr)&(temperatures.min(axis=1)>=minimum)&(
        np.abs(temperatures[:,0]-temperatures[:,1])<=margin)


def stats(arr,start=16,minimum=250,margin=10,end=6,gap=30):
    idx=select(arr,start,minimum,margin)
    s=arr[idx,:,TIMES.index(end)]
    d=s[:,0]-s[:,1]
    return dict(start_hour_cest=start,min_both_c=minimum/10,maximum_start_gap_c=margin/10,
                next_hour_cest=end,threshold_c=gap/10,matched=int(idx.sum()),
                stadt_at_least_threshold=int((d>=gap).sum()),airport_at_least_threshold=int((d<=-gap).sum()),
                stadt_warmer=int((d>0).sum()),same=int((d==0).sum()),airport_warmer=int((d<0).sum()),
                median_stadt_minus_airport_c=round(float(np.median(d))/10,2) if len(d) else '',
                source=SOURCE)


def nights(arr):
    ok=complete(arr)
    matched=select(arr)
    out=[]
    for i,day in enumerate(DAYS):
        row=dict(afternoon=day.isoformat(),morning=(day+timedelta(days=1)).isoformat(),
                 complete=int(ok[i]),matched=int(matched[i]) if ok[i] else '',
                 stadt_missing=int((arr[i,0]==NULL).sum()),airport_missing=int((arr[i,1]==NULL).sum()))
        for h in (16,5,6,7,8):
            x,y=arr[i,:,TIMES.index(h)]
            row[f'stadt_minus_airport_{h:02}_c']=int(x-y)/10 if NULL not in (x,y) else ''
        for j,site in enumerate(SITES):
            for h,v in zip(TIMES,arr[i,j]):
                row[f'{site}_{h:02}_c']=int(v)/10 if v!=NULL else ''
        row['source']=SOURCE
        out.append(row)
    return out


def decode(key):
    codes=[]
    n=bit=0
    for b in (SRC/(key+'.rle')).read_bytes():
        n|=(b&127)<<bit
        if b>=128:
            bit+=7
        else:
            assert n>=8
            codes.append(n)
            n=bit=0
    assert not bit
    runs=np.asarray(codes)
    a=np.repeat(np.array(CLASSES,dtype=np.uint8)[runs%8],runs//8).reshape(480,720)
    assert hashlib.sha256(a.tobytes()).hexdigest()==CELLS[key][2]
    return a


def cover():
    geo=Geod(ellps='WGS84')
    maps,rows={},[]
    for key in SITES:
        lon,lat=COORDS[key]
        c,r,_=CELLS[key]
        arr=decode(key)
        yy,xx=np.indices(arr.shape)
        x=9+(c+xx+.5)/12000
        y=51-(r+yy+.5)/12000
        distances=geo.inv(np.full_like(x,lon),np.full_like(y,lat),x,y)[2]
        maps[key]=arr
        for radius in RADII:
            parts=arr[distances<=radius]
            row=dict(site=key,station=DWD[key][0],longitude=lon,latitude=lat,
                     map_year=2021,radius_m=radius,cells=len(parts))
            for k,field in zip(CLASSES,LABELS):
                count=int((parts==k).sum())
                row[field+'_cells']=count
                row[field+'_pct']=round(count*100/len(parts),6)
            row['source']=COVER_CREDIT
            rows.append(row)
    return maps,rows


def run():
    verify()
    arr=data()
    rows=nights(arr)
    maps,summary=cover()
    sensitivity=[stats(arr,*args) for args in product((15,16,17),(200,250,280,300),(5,10,20),(5,6,7,8),(10,20,30,40,50))]
    assert len(sensitivity)==720
    annual=[dict(year=y,**stats(arr[[d.year==y for d in DAYS]])) for y in range(2015,2026)]
    OUT.mkdir(exist_ok=True)
    DOC.mkdir(exist_ok=True)
    write(OUT/'nights.csv',rows)
    write(OUT/'landcover.csv',summary)
    write(DOC/'sensitivity.csv',sensitivity)
    write(DOC/'annual.csv',annual)
    return arr,rows,maps,summary


if __name__=='__main__':
    matrix,*_=run()
    print(stats(matrix))
