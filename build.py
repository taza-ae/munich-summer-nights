"""Build the standalone page and six vector graphics."""
from html import escape
from datetime import timedelta
import base64
import json

from analysis import ROOT, OUT, DAYS, NAMES, COORDS, CELLS, COVER_CREDIT, run, stats
import figure


def compact(data):
    return json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')


def payload(arr,maps,summary):
    frames=[]
    for key,(lon,lat) in COORDS.items():
        c,r,_=CELLS[key]
        frames.append([(lon-9)*12000-c,(51-lat)*12000-r,480*111195/12000])
    return {'air':base64.b64encode(arr.astype('<i2').tobytes()).decode(),
            'images':[base64.b64encode(figure.indexed(a)).decode() for a in maps.values()],
            'dates':[[d.isoformat(),(d+timedelta(days=1)).isoformat()] for d in DAYS],
            'land':summary,'frames':frames}


def form():
    filters=[]
    for key,name,seq,initial in [
            ('start','Afternoon hour',[(i,f'{i}:00') for i in (15,16,17)],16),
            ('minimum','Both at least',[(n,str(n//10)+'°C') for n in (200,250,280,300)],250),
            ('margin','Within',[(5,'0.5°C'),(10,'1°C'),(20,'2°C')],10),
            ('threshold','Morning gap',[(n,str(n//10)+'°C') for n in (10,20,30,40,50)],30)]:
        options=''.join('<option value="'+str(n)+'"'+(' selected' if n==initial else '')+'>'+label+'</option>' for n,label in seq)
        filters.append(f'<label>{name}<select id="{key}" data-initial="{initial}">{options}</select></label>')
    return ''.join(filters)


def stations():
    return ''.join(f"""<section><h3>{name}</h3><canvas id="map{i}" role="img" aria-label="{name}" width="900" height="900"></canvas>
<strong id="built{i}"></strong><p id="n{i}" class="note"></p><p id="grass{i}" class="note"></p></section>""" for i,name in enumerate(NAMES))


def build():
    matrix,_,maps,summary=run()
    figure.make(matrix,maps,summary)
    story=json.loads((ROOT/'story.json').read_text())
    url='https://taza.ae/research/satellite/'+story['id']+'/'
    schema={'@context':'https://schema.org','@type':'Dataset','name':story['title'],
            'description':story['dek'],'url':url,'image':[url+'main.png',url+'stations.png'],
            'creator':{'@type':'Organization','name':'Taza Research','url':'https://taza.ae/research/'},
            'license':'https://creativecommons.org/licenses/by/4.0/','creditText':story['credit'],
            'usageInfo':url+'#reuse','isBasedOn':[t['url'] for t in story['sources'][:2]],
            'temporalCoverage':'2015-06-01/2025-09-01','spatialCoverage':{'@type':'Place','name':'Munich, Bavaria, Germany'},
            'distribution':[{'@type':'DataDownload','name':title,'contentUrl':url+file,'encodingFormat':'text/csv'}
                            for file,title in [('nights.csv','Hourly near-surface air temperatures'),('landcover.csv','Satellite land cover classes')]]}
    script=(ROOT/'map.js').read_text().replace('@@payload@@',compact(payload(matrix,maps,summary)))
    section=''.join('<h2>'+escape(s['title'])+'</h2>'+''.join('<p>'+escape(p)+'</p>' for p in s['paragraphs']) for s in story['sections'])
    buttons,table=[],[]
    for h in range(5,9):
        i=h+10
        buttons.append(f'<button type="button" id="time{i}"><span class="hr">0{h}:00</span><b id="count{i}"></b><span id="denom{i}"></span><span class="bar"><i id="bar{i}"></i></span></button>')
        info=stats(matrix,end=h)
        table.append(f'<tr><th scope="row">0{h}:00</th><td>{info["stadt_at_least_threshold"]}</td><td>{info["airport_at_least_threshold"]}</td><td>+{info["median_stadt_minus_airport_c"]}°C</td></tr>')
    labels=('Tree cover','Grassland','Cropland','Built-up','Bare or sparse','Water')
    legend=''.join(f'<span><i style="background:{figure.COLORS[k]}"></i>{labels[k]}</span>' for k in (3,0,1,2,4,5))
    fields=dict(url=url,mast=figure.mast('en','air'),script=script,schema=compact(schema),
                filters=form(),table=''.join(table),hours=''.join(buttons),maps=stations(),legend=legend,
                sections=section,esa=COVER_CREDIT,
                sources=''.join('<li><a href="'+escape(s['url'])+'">'+escape(s['name'])+'</a></li>' for s in story['sources']))
    fields.update({k:escape(v) for k,v in story.items() if isinstance(v,str)})
    page=(ROOT/'page.html').read_text()
    for k,v in fields.items():
        page=page.replace('@@'+k+'@@',v)
    assert '@@' not in page
    (OUT/'index.html').write_text(page)
    (OUT/'story.json').write_bytes((ROOT/'story.json').read_bytes())


if __name__=='__main__':
    build()
