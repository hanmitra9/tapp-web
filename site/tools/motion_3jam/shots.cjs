const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.goto('file://' + __dirname + '/out.html'); await p.evaluate(() => document.fonts.ready);
  const T = process.argv.slice(2).map(Number);
  for (const t of T) { await p.evaluate((t) => render(t), t); await p.screenshot({ path: `shot-${t}.jpg`, quality: 70, type: 'jpeg' }); }
  console.log(errs.join('\n') || 'ok'); await b.close();
})();
