// Browser checks using only local files and the release's own source series.
const {chromium}=require('playwright')
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict')
const base=path.resolve(__dirname,'public')
const read=file=>fs.readFileSync(path.join(base,file),'utf8').trim().split(/\r?\n/).slice(1)
;(async()=>{
 const browser=await chromium.launch(process.env.BROWSER_BIN?{executablePath:process.env.BROWSER_BIN}:{})
 try{
  for(const width of [320,375,390,600,650,760,980,1280]){
   const page=await browser.newPage({viewport:{width,height:1024}})
   const errs=[]
   page.on('pageerror',e=>errs.push(e.message))
   page.on('request',r=>{if(!r.url().startsWith('file:'))errs.push(r.url())})
   await page.goto('file://'+path.join(base,'index.html'))
   const txt=id=>page.locator('#'+id).textContent()
   const fit=async()=>assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width)
   assert.deepEqual(errs,[])
   const click=id=>page.locator('#'+id).click()
   await fit()
   assert.deepEqual(await Promise.all([15,16,17,18].map(i=>txt('count'+i))),['97','86','31','4'])
   assert.equal(await txt('denom16'),'of 226')
   assert.equal(await txt('point'),'2025-06-23 · 06:00 CEST')
   assert.match(await txt('readout'),/22.1°C.*14.3°C.*\+7.8°C/)
   assert.equal(await txt('built0'),'62.7% built-up')
   assert.equal(await txt('built1'),'9.7% built-up')
   assert.equal(await page.locator('#date option').count(),226)
   if(process.env.SNAPSHOT && [320,1280].includes(width)){
     for(const selector of ['header','#lab','#land'])await page.locator(selector).screenshot({path:path.join(process.env.SNAPSHOT,selector.replace('#','')+width+'.png')})
   }
   await click('time18')
   assert.equal(await txt('point'),'2025-06-23 · 08:00 CEST')
   assert.match(await txt('readout'),/21.3°C.*19.5°C/)
   await click('time16')
   await click('low')
   assert.equal(await txt('point'),'2019-06-11 · 06:00 CEST')
   assert.match(await txt('readout'),/13.7°C.*15.7°C/)
   await click('all')
   assert.equal(await page.locator('#date option').count(),1012)
   await page.selectOption('#date','1011')
   assert.equal(await txt('point'),'2025-09-01 · 06:00 CEST')
   await page.selectOption('#date',String(920+41))
   assert.match(await txt('caption'),/Incomplete/)
   assert.match(await txt('readout'),/missing/)
   await fit()
   await click('reset')
   for(const [i,row] of read('landcover.csv').map(l=>l.split(',')).entries()){
     await page.click('#radius button[data-radius="'+row[5]+'"]')
     assert.equal(await txt('built'+(i>>2)),Number(row[14]).toFixed(1)+'% built-up')
     assert.equal(await txt('n'+(i>>2)),Number(row[13]).toLocaleString('en-US')+' of '+Number(row[6]).toLocaleString('en-US')+' cells')
   }
   await fit()
   if(width===1280){
    const rows=read('../docs/sensitivity.csv').map(line=>line.split(',').slice(0,7).map(Number))
    assert.equal(rows.length,720)
    const failures=await page.evaluate(rows=>{
      const by=id=>document.getElementById(id)
      const mismatches=[]
      for(const [a,b,c,h,d,n,f] of rows){
        for(const [id,value] of [['start',a],['minimum',10*b],['margin',10*c],['threshold',10*d]])by(id).value=String(value)
        by('threshold').dispatchEvent(new Event('change'))
        if(by('count'+(h+10)).textContent!==String(f)||by('denom'+(h+10)).textContent!=='of '+n.toLocaleString('en-US'))mismatches.push([a,b,c,h,d,n,f])
      }
      return mismatches
    },rows)
    assert.deepEqual(failures,[])
   }
   assert.deepEqual(errs,[])
   await page.close()
   console.log('Passed at '+width+' px')
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
