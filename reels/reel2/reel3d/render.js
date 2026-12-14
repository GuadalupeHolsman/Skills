const { chromium } = require('playwright');
const fs = require('fs');
// node render.js OUT stills t1,t2 | range a,b [fps=60] [clean]
(async () => {
  const [,, outDir, mode, list] = process.argv;
  const clean = process.argv.includes('clean');
  const fpsArg = process.argv.find(a => a.startsWith('fps='));
  const FPS = fpsArg ? +fpsArg.slice(4) : 60;
  fs.mkdirSync(outDir, { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.log('ERR', e.message));
  p.on('console', m => { if (m.type() === 'error') console.log('CONSOLE', m.text()); });
  await p.goto('file://' + __dirname + '/index.html' + (clean ? '?clean' : ''));
  await p.waitForFunction(() => window.READY === true, null, { timeout: 120000 });
  await p.evaluate(async () => { await document.fonts.ready; });
  const N = Math.round(await p.evaluate(() => TIMING.DUR) * FPS);
  let idx = [...Array(N).keys()];
  if (mode === 'range') { const [a, c] = list.split(',').map(Number); idx = idx.slice(a, c); }
  const ts = mode === 'stills' ? list.split(',').map(Number) : idx.map(k => k / FPS);
  for (let i = 0; i < ts.length; i++) {
    await p.evaluate(t => setTime(t), ts[i]);
    const name = mode === 'stills' ? `s_${ts[i].toFixed(2)}.png` : `f_${String(idx[i]).padStart(5, '0')}.png`;
    await p.screenshot({ path: `${outDir}/${name}` });
  }
  await b.close();
})();
