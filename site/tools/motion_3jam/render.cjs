// node render.cjs WORKER NWORKERS -> part-WORKER.mp4 (frames split evenly, 30fps)
const { chromium } = require('playwright'); const { spawn } = require('child_process');
(async () => {
  const [w, n] = process.argv.slice(2).map(Number), FPS = 30;
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + __dirname + '/out.html'); await p.evaluate(() => document.fonts.ready);
  const total = Math.round(await p.evaluate(() => DUR) * FPS), per = Math.ceil(total / n), a = w * per, e = Math.min(total, a + per);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', `part-${w}.mp4`], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = a; f < e; f++) {
    await p.evaluate((t) => render(t), f / FPS);
    const buf = await p.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await new Promise((r) => ff.on('close', r)); await b.close(); console.log('part', w, a, e);
})();
