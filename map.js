// Ground readings and land cover are independent inputs. No remote requests.
;(()=>{
'use strict'
const {air,images,land,dates,frames}=@@payload@@
const $=id=>document.getElementById(id)
const txt=(id,v)=>{$(id).textContent=v}
const fmt=n=>n.toLocaleString('en-US')
const clock=i=>String((14+i)%24).padStart(2,'0')+':00'
const delta=v=>v===0?'0°C':(v>0?'+':'−')+Number((Math.abs(v)/10).toFixed(2))+'°C'
const temp=v=>v===-9999?'missing':(v/10).toFixed(1)+'°C'
const buffer=Uint8Array.from(atob(air),s=>s.charCodeAt(0))
const source=new DataView(buffer.buffer)
const days=dates.map(([d,m],index)=>{
 const [city,airport]=[0,1].map(j=>Array.from({length:19},(_,i)=>source.getInt16(2*(index*38+j*19+i),true)))
 const complete=![...city,...airport].includes(-9999)
 return {index,d,m,city,airport,complete,gap:i=>city[i]-airport[i]}
})
if(days.length!==1012||days.filter(x=>x.complete).length!==1007)throw Error('Series length')
const median=ordered=>(ordered[Math.floor(ordered.length/2)]+ordered[Math.floor((ordered.length-1)/2)])/2
let choice=16,listedAll=false,sample=[],selected,mid=0
function draw(){
 if(!selected)return
 const canvas=$('chart'),ctx=canvas.getContext('2d')
 const W=canvas.clientWidth,H=canvas.clientHeight
 if(!W)return
 canvas.width=2*W;canvas.height=2*H
 ctx.scale(2,2)
 const click=+$('hour').value
 const all=[...selected.city,...selected.airport].filter(t=>t!==-9999)
 const lo=Math.floor((Math.min(...all)-1)/40)*40
 const hi=Math.ceil((Math.max(...all)+1)/40)*40
 const step=hi-lo>200?50:40
 const X=i=>43+(W-69)*i/18
 const Y=t=>H-32-(t-lo)*(H-51)/(hi-lo)
 const shade='#edf4f2',muted='#45626c',ink='#0e2a33'
 ctx.fillStyle=shade;ctx.fillRect(X(click)-8,7,16,H-33)
 function line(x1,y1,x2,y2,col,weight){
  ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);ctx.strokeStyle=col;ctx.lineWidth=weight;ctx.stroke()
 }
 ctx.font='500 13px Arial';ctx.textAlign='right';ctx.textBaseline='middle'
 for(let t=lo;t<=hi;t+=step){
  ctx.fillStyle=muted;ctx.fillText(t/10+'°',33,Y(t))
  line(39,Y(t),W-12,Y(t),'#d2e0dc',1)
 }
 ctx.textAlign='center'
 for(let i=0;i<19;i+=W>540?2:6){
  ctx.fillStyle=muted;ctx.fillText(clock(i),X(i),H-10)
 }
 const midnight=10
 line(X(midnight),8,X(midnight),H-30,'#b4c6cc',1)
 line(X(click),8,X(click),H-30,ink,1)
 for(const [data,col] of [[selected.city,'#c64517'],[selected.airport,'#00776f']]){
  for(let i=1;i<data.length;i++){
   if(data[i]!==-9999&&data[i-1]!==-9999)line(X(i-1),Y(data[i-1]),X(i),Y(data[i]),col,W>620?3.1:2.1)
  }
  for(let i=0;i<data.length;i++){
   if(data[i]===-9999)continue
   ctx.beginPath();ctx.arc(X(i),Y(data[i]),i===click?5.4:W>620?3.3:2.6,0,Math.PI*2)
   ctx.fillStyle=col;ctx.fill();ctx.strokeStyle='white';ctx.lineWidth=i===click?2:1;ctx.stroke()
  }
 }
 const c=selected.city[click],a=selected.airport[click]
 const stamp=(click>=10?selected.m:selected.d)+' · '+clock(click)+' CEST'
 txt('point',stamp)
 $('hour').setAttribute('aria-valuetext',stamp)
 const gap=(c===-9999||a===-9999)?'No paired reading.':'City minus airport '+delta(c-a)+'.'
 const info='München-Stadt '+temp(c)+' · München-Flughafen '+temp(a)+'. '+gap
 txt('readout',info)
 canvas.setAttribute('aria-label','Hourly air temperature at two ground stations. '+stamp+'. '+info)
}
function show(index){
 selected=days[index]
 $('date').value=index
 const member=sample.includes(selected)
 txt('caption',!selected.complete?'Incomplete airport record. Excluded from all counts.':member?'This night meets the current afternoon rule.':'This night falls outside the current afternoon rule.')
 draw()
}
function pick(item){
 if(!item)return
 if(listedAll&&!sample.includes(item))return
 $('hour').value=choice
 show(item.index)
}
function order(){
 const chosen=sample.slice().sort((a,b)=>a.gap(choice)-b.gap(choice)||a.index-b.index)
 return chosen
}
function list(item){
 const group=listedAll?days:sample
 const options=document.createDocumentFragment()
 for(const o of group)options.append(new Option(o.d+' → '+o.m+(o.complete?'':' · partial'),o.index))
 $('date').replaceChildren(options)
 $('all').setAttribute('aria-pressed',String(listedAll))
 txt('all',listedAll?'Matched dates':'All dates')
 pick(group.includes(item)?item:group[0])
}
function refresh(retain=false){
 const h=+$('start').value-14,minimum=+$('minimum').value,tol=+$('margin').value,g=+$('threshold').value
 sample=days.filter(o=>o.complete&&o.city[h]>=minimum&&o.airport[h]>=minimum&&Math.abs(o.gap(h))<=tol)
 if(!sample.length)throw Error('Empty selection')
 txt('total',fmt(sample.length)+' matched afternoons · City station at least '+g/10+'°C warmer next morning')
 for(let i=15;i<=18;i++){
  const count=sample.filter(o=>o.gap(i)>=g).length
  txt('count'+i,count)
  txt('denom'+i,'of '+fmt(sample.length))
  $('bar'+i).style.width=100*count/sample.length+'%'
  $('time'+i).setAttribute('aria-pressed',String(i===choice))
 }
 const sorted=order(),values=sorted.map(o=>o.gap(choice))
 mid=median(values)
 const warmer=values.filter(t=>t>0).length,other=values.filter(t=>t<0).length
 const ties=values.length-warmer-other,reverse=values.filter(t=>t<=-g).length
 txt('explain','At '+clock(choice)+' the city station was warmer on '+warmer+' dates. The airport was warmer on '+other+'. Equal readings on '+ties+'.')
 txt('stats','Median city minus airport '+delta(mid)+'. Airport warmer by at least '+g/10+'°C on '+reverse+' dates.')
 $('low').disabled=other===0
 listedAll=false
 list(retain&&sample.includes(selected)?selected:sorted[sorted.length-1])
}
for(const id of ['start','minimum','margin','threshold'])$(id).onchange=()=>refresh()
$('reset').onclick=()=>{
 for(const id of ['start','minimum','margin','threshold'])$(id).value=$(id).dataset.initial
 choice=16;refresh()
}
for(let i=15;i<=18;i++)$('time'+i).onclick=()=>{choice=i;refresh(true)}
$('date').onchange=()=>{$('hour').value=choice;show(+$('date').value)}
$('all').onclick=()=>{listedAll=!listedAll;list(selected)}
$('low').onclick=()=>pick(order()[0])
$('high').onclick=()=>pick(order().pop())
$('near').onclick=()=>pick(sample.reduce((a,b)=>Math.abs(a.gap(choice)-mid)<=Math.abs(b.gap(choice)-mid)?a:b))
$('hour').oninput=draw
$('chart').onclick=ev=>{
 const rect=ev.target.getBoundingClientRect()
 $('hour').value=Math.max(0,Math.min(18,Math.round((ev.clientX-rect.left-43)*18/(rect.width-69))))
 draw()
}
window.addEventListener('resize',draw)
$('lab').hidden=false
refresh()
let radius=500
const rasters=images.map(s=>{
 const image=new Image()
 image.src='data:image/png;base64,'+s
 image.onload=paint
 return image
})
function paint(){
 if(rasters.some(im=>!im.naturalWidth))return
 $('cover').hidden=false
 let names=['München-Stadt','München-Flughafen']
 for(let i=0;i<2;i++){
  const c=$('map'+i),ctx=c.getContext('2d'),[x,y,h]=frames[i]
  ctx.imageSmoothingEnabled=false
  ctx.drawImage(rasters[i],0,0,900,900)
  const cx=x/720*900,cy=y/480*900,r=radius*900/h
  for(const [size,col]of [[11,'white'],[5,'#0e2a33']]){
   ctx.strokeStyle=col;ctx.lineWidth=size
   ctx.beginPath();ctx.arc(cx,cy,r,0,2*Math.PI);ctx.stroke()
  }
  ctx.beginPath();ctx.arc(cx,cy,13,0,2*Math.PI);ctx.fillStyle='#0e2a33';ctx.fill()
  ctx.lineWidth=5;ctx.strokeStyle='white';ctx.stroke()
  const row=land[i*4+[250,500,1000,2000].indexOf(radius)]
  const per=row.built_up_pct.toFixed(1)+'% built-up'
  const meta=fmt(row.built_up_cells)+' of '+fmt(row.cells)+' cells'
  txt('built'+i,per)
  txt('n'+i,meta)
  txt('grass'+i,'Grassland '+row.grassland_pct.toFixed(1)+'% · Tree cover '+row.tree_cover_pct.toFixed(1)+'%')
  c.setAttribute('aria-label',names[i]+' at '+radius+' m. '+per+'. '+meta+'.')
 }
 txt('mapNote','At '+fmt(radius)+' metres, '+$('built0').textContent+' around München-Stadt and '+$('built1').textContent+' around München-Flughafen.')
 document.querySelectorAll('#radius button').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.radius===radius)))
}
document.querySelectorAll('#radius button').forEach(b=>b.onclick=()=>{radius=Number(b.dataset.radius);paint()})
paint()
})()
