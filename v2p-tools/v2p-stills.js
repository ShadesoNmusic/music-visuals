// Frame-stepped stills for visual.VER.js (VER env, default v2d). Usage: VER=v2c node v2p-stills.js [outdir]
const { chromium } = require('playwright'); const fs=require('fs'); const http=require('http'); const path=require('path');
const VER=process.env.VER||'v2p'; const APP='/workspace/music-visuals/app'; const OUT=process.argv[2]||'/workspace/mv-'+VER+'-stills';
const STILLS={ '01-idle':30, '02-b1+0':60,'03-b1+1':61,'04-b1+2':62,'05-b1+3':63,'06-b1-decay+20':80,
  '07-b2+0':90,'08-b2+1':91,'09-b2+2':92,'10-b2+3':93,'11-flash-white':570,'12-flash-black':571 };
(async()=>{
  const srv=http.createServer((q,r)=>{const f=path.join(APP,decodeURIComponent(q.url.split('?')[0]));
    fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end();} r.writeHead(200,{'Content-Type':f.endsWith('.js')?'application/javascript':'text/html'}); r.end(d);});}).listen(0);
  const port=srv.address().port;
  const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',headless:true,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p=await (await b.newContext({viewport:{width:540,height:960}})).newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
  await p.goto(`http://127.0.0.1:${port}/${VER}.html`); await p.waitForFunction(()=>window.__ready,null,{timeout:20000}).catch(e=>{console.error('PAGE ERRORS',errs);throw e;});
  fs.mkdirSync(OUT,{recursive:true}); fs.mkdirSync(OUT+'/seq',{recursive:true});
  const grab=async(fr,file)=>{const u=await p.evaluate(f=>{window.__frame(f);return document.getElementById('c').toDataURL('image/png');},fr);
    fs.writeFileSync(file,Buffer.from(u.split(',')[1],'base64'));};
  for(const [n,fr] of Object.entries(STILLS)) await grab(fr,`${OUT}/${n}.png`);
  for(let fr=58;fr<=91;fr++) await grab(fr,`${OUT}/seq/f${String(fr).padStart(3,'0')}.png`);   // one full beat + edges
  fs.mkdirSync(OUT+'/vid',{recursive:true}); for(const fr of [...Array(36).keys()].map(i=>56+i).concat([...Array(36).keys()].map(i=>564+i))) await grab(fr,`${OUT}/vid/f${String(fr).padStart(3,'0')}.png`); // mid beats + restart-end flash
  // ref-aligned frames: ref punch3 frame n (30 fps, kick f431) <-> v2d time TK + (n-431)/30, TK = 4.3 s
  if(!process.env.NOSBS){ fs.mkdirSync(OUT+'/sbs',{recursive:true}); for(let n=360;n<=540;n++) await grab(Math.round((4.3+(n-431)/30)*60),`${OUT}/sbs/v${String(n).padStart(4,'0')}.png`); }
  console.log('ok',errs); await b.close(); srv.close();
})().catch(e=>{console.error(e);process.exit(1);});
