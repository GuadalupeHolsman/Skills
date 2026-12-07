const { chromium } = require('playwright'); const fs = require('fs');
const P = JSON.parse(fs.readFileSync(process.argv[2] || 'icon_paths.json','utf8'));
const IG = "linear-gradient(45deg,#FEDA75 0%,#FA7E1E 25%,#D62976 50%,#962FBF 75%,#4F5BD5 100%)";
const icons = [
  ["youtube", "#FFFFFF", "#FF0000", ""],
  ["instagram", IG, "#FFFFFF", ""],
  ["tiktok", "#000000", "#FFFFFF", "filter:drop-shadow(-14px -9px 0 #25F4EE) drop-shadow(14px 9px 0 #FE2C55)"],
];
(async () => {
  const b = await chromium.launch(); const p = await b.newPage(); await p.setViewportSize({width:1024,height:1024});
  for (const [n, bg, fg, flt] of icons) {
    await p.setContent(`<html><body style="margin:0;background:transparent"><div id=t style="width:1024px;height:1024px;border-radius:230px;background:${bg};display:flex;align-items:center;justify-content:center">
      <svg viewBox="0 0 24 24" style="width:${n==='youtube'?700:580}px;height:${n==='youtube'?700:580}px;${flt}"><path fill="${fg}" d="${P[n][0]}"/></svg></div></body></html>`);
    await (await p.$('#t')).screenshot({ path: `assets/icon_${n}.png`, omitBackground: true });
  }
  await b.close();
})();
