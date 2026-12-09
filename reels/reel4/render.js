// usage: node render.js <mode: full|clean|text> <outDir> [from] [to] [step]
const {chromium}=require('playwright');
const http=require('http'),fs=require('fs'),path=require('path');
const ROOT=path.resolve(__dirname,'..');
const MIME={'.html':'text/html','.js':'text/javascript','.png':'image/png','.webp':'image/webp','.ttf':'font/ttf'};
(async()=>{
  const [mode='full',out='frames_full',from='0',to,step='1']=process.argv.slice(2);
  fs.mkdirSync(out,{recursive:true});
  const srv=http.createServer((q,r)=>{const p=path.join(ROOT,decodeURIComponent(q.url.split('?')[0]));
    fs.readFile(p,(e,d)=>{if(e){r.statusCode=404;return r.end();}r.setHeader('Content-Type',MIME[path.extname(p)]||'application/octet-stream');r.end(d);});}).listen(0);
  const port=srv.address().port;
  const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
  const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
  p.on('pageerror',e=>console.error('PAGE',e.message));
  await p.goto(`http://localhost:${port}/reel4/${process.env.PAGE||"scene.html"}${process.env.Q?"?"+process.env.Q:""}`);
  await p.waitForFunction('window.ready===true',null,{timeout:60000});
  if(process.env.COVER)await p.evaluate('window.COVER=true');
  const total=await p.evaluate('window.TOTAL');
  const end=to?+to:total;
  const t0=Date.now();
  const list=process.env.FRAMES?process.env.FRAMES.split(',').map(Number):null;
  const seq=list||[...Array(Math.ceil((end-+from)/+step)).keys()].map(i=>+from+i*+step);
  for(const f of seq){
    await p.evaluate(([f,m])=>window.renderFrame(f,m),[f,mode]);
    await p.screenshot({path:`${out}/${String(f).padStart(4,'0')}.png`,omitBackground:mode==='text'});
    if(f%30===0)console.log('frame',f,((Date.now()-t0)/1000).toFixed(1)+'s');
  }
  await b.close();srv.close();
})();
