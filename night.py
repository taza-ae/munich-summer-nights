"""Inspect a Munich station pair or count qualifying dates with standard Python."""
import argparse
import csv
from decimal import Decimal
from pathlib import Path

FILE = Path(__file__).resolve().parent/'public/nights.csv'
HOURS = list(range(14,24))+list(range(9))


def value(v):
    return Decimal(v) if v else None


def readings(row,h):
    a,b = (value(row[f'{site}_{h:02}_c']) for site in ['stadt','airport'])
    return (a,b,None if None in (a,b) else a-b)


def inspect(row):
    print('Afternoon',row['afternoon'],'to',row['morning'],'CEST (UTC+02:00)')
    print('Complete',row['complete'],'| Default match',row['matched'] or 'excluded')
    print('Time   Stadt  Airport  City minus airport (°C)')
    for h in HOURS:
        a,b,gap = readings(row,h)
        print(f'{h:02}:00  '+str(a).rjust(5)+'  '+str(b).rjust(7)+'  '+('missing' if gap is None else f'{gap:+.1f}'))
    print('Source: DWD, stations 03379 and 01262.')


def report(args,rows):
    selected = []
    for r in rows:
        if r['complete']!='1':
            continue
        a,b,d = readings(r,args.start)
        if args.unfiltered or (min(a,b)>=args.minimum and abs(d)<=args.within):
            selected.append(r)
    qualified = [r for r in selected if readings(r,args.hour)[2]>=args.gap]
    print(f'München-Stadt at least {args.gap}°C warmer than München-Flughafen')
    print(f'{len(qualified)} of {len(selected)} at {args.hour:02}:00 CEST')
    if args.list:
        for r in qualified:
            print(r['afternoon'],r['morning'],*readings(r,args.hour))
    print('Source: DWD, stations 03379 and 01262.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('afternoon',nargs='?',help='YYYY-MM-DD. Print all 19 local observations for one date.')
    p.add_argument('--start',type=int,choices=(15,16,17),default=16)
    p.add_argument('--minimum',type=Decimal,default=Decimal('25'),help='Minimum afternoon reading at both sites, °C.')
    p.add_argument('--within',type=Decimal,default=Decimal('1'),help='Maximum afternoon gap, °C.')
    p.add_argument('--hour',type=int,choices=range(9),default=6,help='Next day hour, CEST.')
    p.add_argument('--gap',type=Decimal,default=Decimal('3'),help='Minimum positive difference, °C.')
    p.add_argument('--unfiltered',action='store_true',help='Use all complete pairs, ignoring afternoon rules.')
    p.add_argument('--list',action='store_true',help='List afternoon, morning, Stadt, airport, difference for qualifying nights.')
    a = p.parse_args()
    if not all(x.is_finite() for x in (a.minimum,a.within,a.gap)) or a.gap<=0 or a.within<0:
        p.error('Use finite values with positive --gap and nonnegative --within.')
    with FILE.open(encoding='utf-8',newline='') as f:
        rows = list(csv.DictReader(f))
    if a.afternoon:
        record = next((r for r in rows if r['afternoon']==a.afternoon),None)
        if record is None:
            p.error('Give an afternoon in June, July or August of 2015 to 2025.')
        inspect(record)
    else:
        report(a,rows)


if __name__=='__main__':
    main()
