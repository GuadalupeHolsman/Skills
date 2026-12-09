// samples the official Locky outlines (from rig.js / scene.html) into polygons for Blender
const {chromium}=require('playwright');const fs=require('fs');
const src=fs.readFileSync(__dirname+'/../rig.js','utf8');
const D={};for(const k of ['armR','legR','legL','shackle','side','front','armL']){D[k]=src.match(new RegExp(k+": '([^']+)'"))[1];}
D.eyeL='M481.67,501.9c.79,54.21-84.36,54.21-83.56,0-.79-54.21,84.36-54.21,83.56,0Z';
D.eyeR='M693.74,501.9c.79,54.21-84.36,54.21-83.56,0-.79-54.21,84.36-54.21,83.56,0Z';
D.mouth='M570.8,501.4c.47,32.3-50.27,32.3-49.79,0';
(async()=>{const b=await chromium.launch();const p=await b.newPage();
const out=await p.evaluate((D)=>{const NS='http://www.w3.org/2000/svg';const s=document.createElementNS(NS,'svg');document.body.appendChild(s);const o={};
  for(const k in D){const e=document.createElementNS(NS,'path');e.setAttribute('d',D[k]);s.appendChild(e);const L=e.getTotalLength(),n=k==='mouth'?24:Math.max(48,Math.round(L/6));const pts=[];
    for(let i=0;i<(k==='mouth'?n+1:n);i++){const q=e.getPointAtLength(L*i/n);pts.push([+q.x.toFixed(2),+q.y.toFixed(2)]);}o[k]=pts;}return o;},D);
fs.writeFileSync(__dirname+'/locky_polys.json',JSON.stringify(out));console.log(Object.entries(out).map(([k,v])=>k+':'+v.length).join(' '));await b.close();})();
