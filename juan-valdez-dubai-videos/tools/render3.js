// usage: node render2.js <page.html> <out.mp4|sheet.png> [comma times for a preview sheet]
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');const {execFileSync}=require('child_process');
(async()=>{
 const [page,out,times]=process.argv.slice(2);
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()==='error')console.log('CONSOLE',m.text())});await p.goto(page,{waitUntil:'networkidle'});await p.waitForFunction(()=>window.__ready);await p.waitForFunction(()=>!window.__ok||window.__ok(),null,{timeout:60000});
 await p.evaluate(()=>document.fonts.ready);await p.evaluate(()=>window.__render(0));await p.waitForTimeout(2500);
 const st=await p.$('#stage');const fd=fs.mkdtempSync(path.join(path.dirname(path.resolve(out)),'fr-'));
 if(times){const ts=times.split(',').map(Number);
  for(let i=0;i<ts.length;i++){await p.evaluate(t=>window.__render(t),ts[i]);await st.screenshot({path:path.join(fd,i+'.png')});}
  await b.close();
  const ins=[];ts.forEach((_,i)=>ins.push('-i',path.join(fd,i+'.png')));
  execFileSync('ffmpeg',['-y','-loglevel','error',...ins,'-filter_complex',ts.map((_,i)=>`[${i}]scale=360:640[v${i}]`).join(';')+';'+ts.map((_,i)=>`[v${i}]`).join('')+`hstack=${ts.length}`,out]);
 } else {
  const total=await p.evaluate(()=>window.__total());const F0=Number(process.env.FROM||0);const N=Number(process.env.TO||Math.round(total*30));
  for(let f=F0;f<N;f++){await p.evaluate(([t,f])=>window.__render(t,f),[f/30,f]);await st.screenshot({path:path.join(fd,String(f-F0).padStart(5,'0')+'.jpg'),type:'jpeg',quality:93});}
  await b.close();
  execFileSync('ffmpeg',['-y','-loglevel','error','-framerate','30','-i',path.join(fd,'%05d.jpg'),'-c:v','libx264','-pix_fmt','yuv420p','-crf','17',out]);
 }
 fs.rmSync(fd,{recursive:true});console.log('ok',out);
})();
