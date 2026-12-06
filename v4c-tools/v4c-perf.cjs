const { chromium } = require('playwright'); const fs=require('fs'); const http=require('http'); const path=require('path');
const APP='/workspace/music-visuals/app';
(async()=>{
  const srv=http.createServer((q,r)=>{const f=path.join(APP,decodeURIComponent(q.url.split('?')[0])); fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end();} r.writeHead(200,{'Content-Type':f.endsWith('.js')?'application/javascript':'text/html'}); r.end(d);});}).listen(0);
  const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',headless:true,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  for (const v of ['v2t','v4c']){
    const p=await (await b.newContext({viewport:{width:540,height:960}})).newPage();
    await p.goto(`http://127.0.0.1:${srv.address().port}/${v}.html`); await p.waitForFunction(()=>window.__ready);
    const ms=await p.evaluate(()=>{const t0=performance.now(); for(let n=0;n<20;n++) window.__frame(200+n*2); return (performance.now()-t0)/20;});
    console.log(v,'build frame ms (swiftshader, 540x960):',ms.toFixed(1));
  }
  await b.close(); srv.close();
})();
