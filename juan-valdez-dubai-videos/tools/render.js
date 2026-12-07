// usage: node render.js <reelsDir> <outMp4> <reelIndex|end|notif> [clean] [clipsJson]
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');const {execFileSync}=require('child_process');
(async()=>{
 const [dir,out,which,clean,clipsArg]=process.argv.slice(2);
 const reels=JSON.parse(fs.readFileSync(path.join(dir,'reels.json')));
 let reel;
 if(which==='end')reel={shots:[{...reels[0].shots[5],d:Number(process.env.D||2)}]};
 else if(which==='notif')reel={shots:[reels[2].shots[0]]};
 else reel=reels[Number(which)];
 const clips=clipsArg?JSON.parse(clipsArg):null;
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('file://'+path.join(dir,'compositor.html'),{waitUntil:'networkidle'});
 await p.evaluate(()=>document.fonts.ready);
 await p.evaluate(([r,c,cl])=>window.__setup(r,c,cl),[reel,clips,clean==='clean']);
 await p.waitForTimeout(500);
 const total=await p.evaluate(()=>window.__total());const fps=30,N=Math.round(total*fps);
 const fd=fs.mkdtempSync(path.join(dir,'frames-'));
 const stage=await p.$('#stage');
 for(let f=0;f<N;f++){await p.evaluate(t=>window.__render(t),f/fps);
  await stage.screenshot({path:path.join(fd,String(f).padStart(5,'0')+'.jpg'),type:'jpeg',quality:92});}
 await b.close();
 execFileSync('ffmpeg',['-y','-loglevel','error','-framerate',String(fps),'-i',path.join(fd,'%05d.jpg'),'-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-shortest','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-c:a','aac','-movflags','+faststart',out]);
 fs.rmSync(fd,{recursive:true});console.log('ok',out,total+'s',N+' frames');
})();
