const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [,, outDir, mode, list] = process.argv;
  const clean = process.argv.includes('clean');
  fs.mkdirSync(outDir, { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('file://' + __dirname + '/index.html' + (clean ? '?clean' : ''));
  await p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode().catch(()=>{}))); });
  const ts = mode === 'stills' ? list.split(',').map(Number) : [...Array(495).keys()].map(k => k / 30);
  for (let i = 0; i < ts.length; i++) {
    await p.evaluate(t => setTime(t), ts[i]);
    const name = mode === 'stills' ? `s_${ts[i].toFixed(2)}.png` : `f_${String(i).padStart(4, '0')}.png`;
    await p.screenshot({ path: `${outDir}/${name}` });
  }
  await b.close();
})();
