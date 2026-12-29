"""Four standalone charts in English and German. All source values are in the release."""
from html import escape
from math import cos,radians
from base64 import b64encode
import struct
import zlib
import numpy as np

from analysis import NAMES, COVER_CREDIT, ROOT, OUT, DOC, DAYS, SITES, TIMES, CLASSES, COORDS, CELLS, run, stats

INK,MUTED,TEAL,RUST = '#0E2A33','#46616B','#00776F','#C64517'
PALE,LINE,SKY,BLUE = '#EDF4F2','#CADBD9','#E7F2FC','#1D5FA3'
COLORS=('#276650','#ABC968','#F0C465','#CC6C50','#D7D3BE','#447FAF')


def indexed(a):
    """Create a lossless six-colour PNG directly from the WorldCover class grid."""
    def chunk(tag,body):
        return struct.pack('>I',len(body))+tag+body+struct.pack('>I',zlib.crc32(tag+body)&0xffffffff)
    pixels=np.searchsorted(CLASSES,a).astype('u1')
    assert np.array_equal(np.asarray(CLASSES)[pixels],a)
    stream=b''.join(b'\0'+line.tobytes() for line in pixels)
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',720,480,8,3,0,0,0))+
            chunk(b'PLTE',bytes.fromhex(''.join(c[1:] for c in COLORS)))+
            chunk(b'IDAT',zlib.compress(stream,9))+chunk(b'IEND',b''))


def mast(lang,kind):
    detail={('en','air'):'Munich  ·  Two weather stations  ·  2015–2025',
            ('de','air'):'München  ·  Zwei Wetterstationen  ·  2015–2025',
            ('en','map'):'Munich  ·  ESA WorldCover  ·  2021',
            ('de','map'):'München  ·  ESA WorldCover  ·  2021'}[lang,kind]
    tag={('en','air'):'CLIMATE',('de','air'):'KLIMA',('en','map'):'LAND COVER',('de','map'):'BODENBEDECKUNG'}[lang,kind]
    return (ROOT/'art/mast.svg').read_text().replace('Munich  ·  Two weather stations  ·  2015–2025',detail).replace('CLIMATE',tag).replace('lang="en"',f'lang="{lang}"')


class Graphic:
    def __init__(self,lang,kind,title,alt):
        self.lang=lang
        self.doc = [f'<svg xmlns="http://www.w3.org/2000/svg" lang="{lang}" width="1200" height="1200" viewBox="0 0 1200 1200" role="img" aria-labelledby="t desc" font-family="Helvetica Neue,Arial,sans-serif">',
                    '<title id="t">'+escape(self.word(*title))+'</title><desc id="desc">'+escape(self.word(*alt))+'</desc>',
                    '<rect width="1200" height="1200" fill="white"/>',mast(lang,kind)]

    def word(self,en,de):
        return en if self.lang=='en' else de

    def dec(self,v):
        t=f'{v:.1f}'
        return self.word(t,t.replace('.',','))

    def text(self,x,y,s,size=21,weight=550,fill=INK,anchor='start',spacing=0):
        self.doc.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" letter-spacing="{spacing}">{escape(str(s))}</text>')

    def box(self,x,y,w,h,fill,radius=0):
        self.doc.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" rx="{radius}"/>')

    def dot(self,x,y,r,fill,stroke='none',width=0):
        self.doc.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')

    def line(self,x,y,x2,y2,color,width):
        self.doc.append(f'<path d="M{x} {y}L{x2} {y2}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>')

    def save(self,name):
        w=self.word
        self.box(48,1070,1104,1,LINE)
        self.text(49,1104,'Taza Research  ·  taza.ae/research/satellite/munich-summer-nights/  ·  CC BY 4.0',21,650)
        if name in ('main','hours'):
            self.text(49,1139,w('Source','Quelle')+' · Deutscher Wetterdienst (DWD), Climate Data Center, 2015–2025. München-Stadt 03379, München-Flughafen 01262.',17,550,MUTED)
            self.text(49,1171,w('Air temperature at 2 m above ground. All times CEST (UTC+2). These observations come from ground stations.',
                                  'Lufttemperatur in 2 m Höhe. Alle Zeiten in MESZ (UTC+2). Die Messwerte stammen von Bodenstationen.'),19,500,MUTED)
        else:
            self.text(49,1139,COVER_CREDIT,18,550,MUTED)
            self.text(49,1171,w('Station coordinates','Stationskoordinaten')+' · Deutscher Wetterdienst (DWD), 2015–2025. '+w('Map','Karte')+' · Zanaga et al. (2022), doi:10.5281/zenodo.7254221.',18,520,MUTED)
        self.doc.append('</svg>')
        out=(DOC if name=='hours' else OUT) if self.lang=='en' else DOC/'de'
        out.mkdir(exist_ok=True,parents=True)
        (out/(name+'.svg')).write_text('\n'.join(self.doc)+'\n')


def temperature(matrix,lang):
    title=['Similar heat at 16:00, different mornings','Zwei Wetterstationen, zwei Temperaturkurven']
    f=Graphic(lang,'air',title,['On 86 of 226 selected mornings the city station was at least 3°C warmer at 06:00. By 08:00 only four met this threshold.',
                               'An 86 von 226 ausgewählten Morgen war es an der Stadtstation um 6 Uhr mindestens 3 °C wärmer. Um 8 Uhr waren es nur vier.'])
    w=f.word
    f.text(48,145,w(*title),w(50,46),750,spacing=-1.45)
    f.text(49,187,w('On 226 summer afternoons, both stations reached at least 25°C at 16:00 and were within 1°C.',
                    'An 226 Sommertagen zeigten beide Stationen um 16 Uhr mindestens 25 °C und lagen höchstens 1 °C auseinander.'),w(24,20),510,MUTED)
    f.box(48,219,1104,184,PALE,16)
    f.text(72,261,w('How often was München-Stadt at least 3°C warmer the next morning?',
                    'Wie oft war es am nächsten Morgen in München-Stadt mindestens 3 °C wärmer?'),26,710,INK,spacing=-.5)
    for j,h in enumerate([6,7,8]):
        x=72+j*366
        n=stats(matrix,end=h)['stadt_at_least_threshold']
        f.text(x,337,'0'+str(h)+':00',26,620,MUTED)
        f.text(x+286,340,str(n)+w(' of 226',' von 226'),35,710,RUST,'end',-1)
        f.box(x,362,286,12,'#D5E4E1',6)
        f.box(x,362,286*n/226,12,RUST,3)
        if j<2:
            f.box(x+324,294,1,88,LINE)
    day=next(i for i,d in enumerate(DAYS) if d.isoformat()=='2025-06-22')
    pair=matrix[day,:,2:]/10
    f.text(49,462,w('Largest gap at 06:00','Größter Abstand um 6 Uhr'),32,710,spacing=-.8)
    f.text(1151,462,w('22 to 23 June 2025','22. bis 23. Juni 2025'),26,600,MUTED,'end')
    for x,site,color in [(145,NAMES[0],RUST),(497,NAMES[1],TEAL)]:
        f.dot(x,504,9,color)
        f.text(x+20,512,site,24,680,color)
    f.text(1150,512,w('Air temperature, °C','Lufttemperatur in °C'),20,520,MUTED,'end')
    x=lambda j:136+j*61
    y=lambda t:896-(t-12)*16
    f.box(x(14)-28,y(33),56,y(12)-y(33),'#F6ECE4',6)
    for t in range(12,33,4):
        f.text(105,y(t)+7,str(t),20,540,MUTED,'end')
        f.box(126,y(t),1010,1,LINE)
    for i,t in enumerate(TIMES[2:]):
        if i%2==0:
            f.text(x(i),935,f'{t:02}:00',19,660 if i==14 else 490,INK if i==14 else MUTED,'middle')
    for curve,color in zip(pair,[RUST,TEAL]):
        path='M'+'L'.join(f'{x(i)} {y(v):.2f}' for i,v in enumerate(curve))
        f.doc.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="5" stroke-linejoin="round"/>')
        for i,v in enumerate(curve):
            f.dot(x(i),y(v),8 if i==14 else 4,color,'white',1.5)
    f.line(x(14),y(22.1)+13,x(14),y(14.3)-13,INK,2)
    f.box(x(14)-55,y(18.2)-21,110,42,'white',6)
    f.text(x(14),y(18.2)+8,w('7.8°C','7,8 °C'),24,700,INK,'middle')
    f.text(49,990,w('At 06:00 the airport was warmer on 21 of the 226 mornings, by up to 2°C. Four mornings were tied.',
                    'Um 6 Uhr war es an 21 der 226 Morgen am Flughafen wärmer, um bis zu 2 °C. Viermal gab es Gleichstand.'),w(22,20),580)
    f.text(49,1031,w('The 3°C cutoff is a choice for this comparison. The stations are 28.7 km apart. The data do not establish a cause.',
                     'Die Grenze von 3 °C dient dem Vergleich. Die Stationen liegen 28,7 km auseinander. Die Ursache bleibt offen.'),19,500,MUTED)
    f.save('main')


def context(maps,summary,lang):
    title=['What surrounds each weather station?','Was liegt rund um die Wetterstationen?']
    f=Graphic(lang,'map',title,['In a 500 m radius, ESA WorldCover classified 62.7% of cells as built up near the city station and 9.7% near the airport sensor.',
                               'Im Umkreis von 500 m entfielen laut ESA WorldCover 62,7 % der Zellen an der Stadtstation und 9,7 % am Flughafen auf bebaute Flächen.'])
    w=f.word
    f.text(48,147,w(*title),51,750,spacing=-1.4)
    f.text(49,190,w('The circle marks 500 m around the DWD sensor. The colours show land cover in 2021.',
                    'Der Kreis markiert 500 m rund um den DWD-Sensor. Die Farben zeigen die Bodenbedeckung 2021.'),w(25,23),530,MUTED)
    for j,key in enumerate(SITES):
        x,y=48+j*565,268
        f.text(x,245,NAMES[j],29,700,spacing=-.6)
        c,r,_=CELLS[key];lon,lat=COORDS[key]
        X=(lon-9)*12000-c
        Y=(51-lat)*12000-r
        src=b64encode(indexed(maps[key])).decode('ascii')
        width=538;height=538*480/(720*cos(radians(lat)))
        f.doc.append(f'<image href="data:image/png;base64,{src}" x="{x}" y="{y}" width="{width}" height="{height:.3f}" preserveAspectRatio="none" style="image-rendering:pixelated"/>')
        cx=x+X/720*width
        cy=y+Y/480*height
        radius=500*12000/111195*height/480
        f.dot(cx,cy,radius,'none','white',7)
        f.dot(cx,cy,radius,'none',INK,3)
        f.dot(cx,cy,8,INK,'white',4)
        f.box(x+12,y+12,43,61,'white',8)
        f.text(x+33,y+35,'N',16,700,INK,'middle')
        f.doc.append(f'<path d="M{x+33} {y+39}l-7 24 7-5 7 5Z" fill="{INK}"/>')
        f.box(x+12,y+height-66,2*radius+32,54,'white',8)
        f.text(x+28+radius,y+height-44,'1 km',16,660,INK,'middle')
        f.box(x+28,y+height-30,2*radius,2,INK)
        for x0 in [x+28,x+26+2*radius]:
            f.box(x0,y+height-36,2,8,INK)
        share=next(row['built_up_pct'] for row in summary if row['site']==key and row['radius_m']==500)
        f.text(x,856,w('Built-up cells within 500 m','Bebaute Zellen im 500-m-Kreis'),w(24,22),630)
        f.text(x+538,856,f.dec(share)+w('%',' %'),33,750,RUST,'end',-.8)
    names=w(['Built-up','Tree cover','Grassland','Cropland','Bare or sparse','Water'],
            ['Bebaut','Bäume','Grasland','Ackerland','Kahl oder karg','Wasser'])
    for x,k,name in zip((49,213,398,568,735,1010),(3,0,1,2,4,5),names):
        f.box(x,893,20,20,COLORS[k],4)
        f.text(x+29,911,name,20,600)
    f.box(48,941,1104,103,PALE,12)
    f.text(70,982,w('These satellite maps show two different settings. The air readings come from ground sensors.',
                    'Die Satellitenkarten zeigen das Umfeld. Die Lufttemperatur stammt von den Messstationen.'),22,650)
    f.text(70,1019,w('The maps cover one year. They cannot tell us why the readings differed on a particular night.',
                     'Die Karten zeigen ein einziges Jahr. Sie erklären keine Temperaturunterschiede in einzelnen Nächten.'),20,510,MUTED)
    f.save('stations')


def hours(matrix,lang):
    from supplement import trajectories, patterns
    title=['Munich summer nights, hour by hour','Münchner Sommernächte, Stunde für Stunde']
    f=Graphic(lang,'air',title,['In two of four cases with a lead of at least 3°C at 08:00, the lead was below the threshold at 07:00.',
                               'In zwei der vier Fälle mit mindestens 3 °C Abstand um 8 Uhr lag der Wert um 7 Uhr unter dieser Schwelle.'])
    w=f.word
    f.text(48,143,w(*title),w(48,45),750,spacing=-1.35)
    f.text(49,183,w('226 summer afternoons with at least 25°C at both stations and at most 1°C between them at 16:00.',
                    'An 226 Sommertagen zeigten beide Stationen um 16 Uhr mindestens 25 °C und lagen höchstens 1 °C auseinander.'),w(23,20),500,MUTED)
    f.text(48,248,w('How often was München-Stadt at least 3°C warmer than the airport?',
                    'Wie oft war es in München-Stadt mindestens 3 °C wärmer als am Flughafen?'),28,700,spacing=-.55)
    pos=lambda i:83+i*57.4
    f.box(pos(10)-27,278,520,269,PALE,10)
    f.text(58,310,w('Afternoon and evening','Nachmittag und Abend'),20,620,MUTED)
    f.text(pos(10),310,w('Next day','Folgetag'),20,620,MUTED)
    for j,r in enumerate(trajectories(matrix)[:19]):
        v=r['stadt_at_least_3c_warmer']
        col=RUST if j>=16 else TEAL
        level=507-v*1.64
        x=pos(j)
        f.box(x-18,level,36,507-level,col,1.5)
        f.text(x,level-9,str(v),20,700,col,'middle')
        f.text(x,533,f"{r['hour_cest']:02}",19,620,col,'middle')
    f.box(56,507,1093,1,LINE)
    f.text(48,603,w('Four mornings at 08:00. What happened at 07:00?',
                     'Viermal um 6 und um 8 Uhr, aber was war um 7 Uhr?'),31,710,spacing=-.6)
    display=[r for r in patterns(matrix)[:8] if r['mornings']]
    display.sort(key=lambda r:-r['mornings'])
    for j,h in enumerate(('06:00','07:00','08:00')):
        f.text(103+j*120,658,h,21,650,MUTED,'middle')
    f.text(447,658,w('Mornings','Morgen'),21,650,MUTED)
    for i,r in enumerate(display):
        y=692+47*i
        n=r['mornings']
        if r['test_08']:
            f.box(50,y-21,551,42,'#F9EEE9',8)
        for j,t in enumerate(('test_06','test_07','test_08')):
            ok=r[t]
            f.dot(103+j*120,y,11,RUST if ok else 'white',RUST if ok else '#90A9A7',2)
        f.text(500,y+9,str(n),25,700,INK,'middle')
    f.box(635,630,514,319,PALE,13)
    for i,label in enumerate([w('City at least 3°C warmer','Stadt mindestens 3 °C wärmer'),w('Threshold missed','Schwelle nicht erreicht')]):
        f.dot(667,670+i*45,11,RUST if i==0 else 'white',RUST if i==0 else '#90A9A7',2)
        f.text(696,678+i*45,label,21,600,INK)
    f.box(664,748,454,1,LINE)
    for j,t in enumerate(w(['All four dates also qualified at 06:00.','Two fell below the cutoff at 07:00.','On 1 August 2018, the gaps were','3.2°C, then 2.5°C, then 3.2°C.'],
                           ['Alle vier Fälle erfüllten das Kriterium','auch um 6 Uhr. Um 7 Uhr waren es','nur zwei. Am 1. August 2018 betrug der','Abstand 3,2 °C, dann 2,5 °C, dann 3,2 °C.'])):
        f.text(664,794+35*j,t,22,610,INK,spacing=-.25)
    f.text(49,995,w('The six rows include all 226 mornings. The airport was warmer at 06:00 on 21 mornings.',
                    'Die sechs Zeilen zeigen alle 226 Morgen. An 21 davon war es um 6 Uhr am Flughafen wärmer.'),22,600)
    f.text(49,1032,w('We chose the 3°C threshold for this comparison. The hourly records cannot establish what happened between readings.',
                     'Die Schwelle von 3 °C dient dem Vergleich. Was zwischen den Messungen geschah, bleibt offen.'),19,500,MUTED)
    f.save('hours')


def make(matrix,maps,summary):
    from supplement import tables
    tables(matrix)
    for lang in ('en','de'):
        hours(matrix,lang)
        temperature(matrix,lang)
        context(maps,summary,lang)


if __name__=='__main__':
    matrix,_,maps,summary=run()
    make(matrix,maps,summary)
