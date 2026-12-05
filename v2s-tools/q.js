const { chromium } = require('playwright'); const fs=require('fs'); const http=require('http'); const path=require('path');
const APP='/workspace/music-visuals/app';
(async()=>{
  const srv=http.createServer((q,r)=>{const f=path.join(APP,decodeURIComponent(q.url.split('?')[0])); fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end();} r.writeHead(200,{'Content-Type':f.endsWith('.js')?'application/javascript':'text/html'}); r.end(d);});}).listen(0);
  const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',headless:true,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p=await (await b.newContext({viewport:{width:540,height:960}})).newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
  await p.goto(`http://127.0.0.1:${srv.address().port}/v2s.html`); await p.waitForFunction(()=>window.__ready,null,{timeout:15000}).catch(()=>{console.log(errs);process.exit(1)});
  for(const n of [370,380,390,400,406,410,412,414,416,418,419,420,421,422,423,424,425,426,427,428,429,430,431,432]){ const fr=Math.round((4.3+(n-431)/30)*60); const u=await p.evaluate(f=>{window.__frame(f);return document.getElementById('c').toDataURL('image/png');},fr); fs.writeFileSync(`/workspace/mv-v2s-work/o${n}.png`,Buffer.from(u.split(',')[1],'base64')); }
  for(const [n,fr] of [['idle',30],['mid',75],['dark',Math.round(7.4*60)]]){ const u=await p.evaluate(f=>{window.__frame(f);return document.getElementById('c').toDataURL('image/png');},fr); fs.writeFileSync(`/workspace/mv-v2s-work/o${n}.png`,Buffer.from(u.split(',')[1],'base64')); }
  console.log('ok',errs); await b.close(); srv.close();
})();
