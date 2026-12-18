#!/usr/bin/env node
// V6 headless CPU capture of the deterministic battle page (Chromium + SwiftShader WebGL).
// Adapted from the owner's covua-clip V3.1 renderer/capture.mjs.
//   node v6/render/capture.mjs frames    --episode ep.json --start 0 --end 239 --out seg.mp4 [--stats seg.jsonl]
//   node v6/render/capture.mjs still     --episode ep.json --t 1.5,3 --out still.jpg
//   node v6/render/capture.mjs probe     --episode ep.json --out probe.json
//   node v6/render/capture.mjs gallery   --out dir/ [--width 1600 --height 900]
//   node v6/render/capture.mjs portraits --out dir/ [--ids rk,bk --clips idle,attack_1 --width 576 --height 928]
import { createRequire } from 'node:module';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawn, execFileSync } from 'node:child_process';
import { once } from 'node:events';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const WEB = path.join(ROOT, 'web');
const args = process.argv.slice(2);
const cmd = args[0];
const opt = {};
for (let i = 1; i < args.length; i++) if (args[i].startsWith('--')) { opt[args[i].slice(2)] = args[i + 1]; i++; }

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json' };
function serve() {
  return new Promise((resolve) => {
    const srv = http.createServer((q, s) => {
      let p = decodeURIComponent(q.url.split('?')[0]);
      if (p.endsWith('/')) p += 'index.html';
      const f = path.join(WEB, path.normalize(p));
      if (!f.startsWith(WEB)) { s.writeHead(403); return s.end(); }
      fs.readFile(f, (e, d) => {
        if (e) { s.writeHead(404); return s.end(); }
        s.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); s.end(d);
      });
    }).listen(0, '127.0.0.1', () => resolve(srv));
  });
}

async function openPage(width, height) {
  const srv = await serve();
  const mesa = process.env.XQ_CPU_RENDERER === 'llvmpipe';
  if (mesa && !process.env.DISPLAY) throw new Error('llvmpipe requires a private Xvfb DISPLAY');
  const browser = await chromium.launch({
    headless: !mesa,
    env: mesa ? { ...process.env, LIBGL_ALWAYS_SOFTWARE: '1', GALLIUM_DRIVER: 'llvmpipe' } : process.env,
    executablePath: process.env.CHROMIUM || undefined,
    args: [...(mesa ? ['--use-gl=angle', '--use-angle=gl', '--enable-gpu', '--ozone-platform=x11']
                    : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader']), '--ignore-gpu-blocklist', '--disable-gpu-vsync', '--enable-webgl',
      '--js-flags=--max-old-space-size=4096'],
  });
  const page = await browser.newPage({ viewport: { width: Math.min(width, 1920), height: Math.min(height, 1920) } });
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') console.error('[page]', m.type(), m.text().slice(0, 400)); });
  page.on('pageerror', (e) => console.error('[pageerror]', e.message));
  await page.goto(`http://127.0.0.1:${srv.address().port}/${opt.page || 'battle'}/index.html`);
  await page.waitForFunction('window.pageReady === true', null, { timeout: 180000 });
  return { srv, browser, page };
}
const jpeg = (url) => Buffer.from(url.slice(url.indexOf(',') + 1), 'base64');

async function main() {
  if (cmd === 'versions') {
    const bin = process.env.CHROMIUM || chromium.executablePath();
    console.log(JSON.stringify({ node: process.version, playwright: require('playwright/package.json').version,
      chromium: execFileSync(bin, ['--version'], { encoding: 'utf8' }).trim(), bin }));
    return;
  }
  const t0 = Date.now();
  if (cmd === 'frames' || cmd === 'still' || cmd === 'probe') {
    const ep = JSON.parse(fs.readFileSync(opt.episode, 'utf8'));
    if (opt.width) ep.width = +opt.width;
    if (opt.height) ep.height = +opt.height;
    const { srv, browser, page } = await openPage(ep.width, ep.height);
    const info = await page.evaluate((e) => window.setup(e), ep);
    const tSetup = (Date.now() - t0) / 1000;
    const expected = process.env.XQ_CPU_RENDERER || 'swiftshader';
    if (!info.backend.toLowerCase().includes(expected) || (ep.antialias !== false && !info.antialias))
      throw new Error('CPU renderer or antialias mismatch: ' + JSON.stringify(info));
    if (opt.js) {
      const r = await page.evaluate((code) => eval(code), opt.js);
      console.log(JSON.stringify(r));
    } else if (cmd === 'probe') {
      const res = await page.evaluate(() => window.syncProbe());
      fs.writeFileSync(opt.out, JSON.stringify(res, null, 1));
      console.log(JSON.stringify({ probe: opt.out, events: res.length, setup_s: tSetup }));
    } else if (cmd === 'still') {
      const ts = (opt.t || '0').split(',').map(Number);
      for (let i = 0; i < ts.length; i++) {
        const url = await page.evaluate((t) => window.renderAt(t, 0.92), ts[i]);
        const out = ts.length > 1 ? opt.out.replace(/(\.jpg)?$/, `_${String(i).padStart(3, '0')}.jpg`) : opt.out;
        fs.writeFileSync(out, jpeg(url));
        console.log(JSON.stringify({ still: out, ...(await page.evaluate(() => window.lastStats)) }));
      }
      console.log(JSON.stringify({ setup_s: tSetup, ...info }));
    } else {
      // One scene, shader set and texture set per worker. FFmpeg closes every segment
      // independently so the Python parent can validate it before the next finishes.
      const tasks = opt.tasks ? JSON.parse(fs.readFileSync(opt.tasks, 'utf8')) : [opt];
      for (const [idx, task] of tasks.entries()) {
        await page.evaluate(() => window.beginSegment());
        const fps = ep.fps || 30;
        const start = parseInt(task.start || '0', 10);
        const end = parseInt(task.end ?? String(Math.round(ep.duration * fps) - 1), 10);
        fs.mkdirSync(path.dirname(path.resolve(task.out)), { recursive: true });
        const tmp = task.out + '.part.mp4';
        const ff = spawn('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
          '-c:v', 'libx264', '-preset', task.preset || 'veryfast', '-crf', task.crf || '14', '-pix_fmt', 'yuv420p',
          '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', tmp], { stdio: ['pipe', 'inherit', 'inherit'] });
        const statsOut = task.stats ? fs.createWriteStream(task.stats) : null;
        let tRender = 0, triangles = 0;
        const closed = once(ff, 'close');
        let failure;
        ff.stdin.on('error', err => { failure = err; });
        for (let f = start; f <= end; f++) {
          const tf = Date.now();
          const { url, stats } = await page.evaluate((t) => ({
            url: window.renderAt(t, 0.94), stats: window.lastStats,
          }), f / fps);
          const ms = Date.now() - tf; tRender += ms;
          triangles = Math.max(triangles, stats.triangles);
          if (failure) throw failure;
          if (!ff.stdin.write(jpeg(url))) await once(ff.stdin, 'drain');
          if (statsOut) statsOut.write(JSON.stringify({ f, ms, ...stats }) + '\n');
          if ((f - start) % 60 === 0) process.stderr.write(`[capture] frame ${f}/${end} ${ms}ms\n`);
        }
        ff.stdin.end();
        const [code] = await closed;
        if (statsOut) await new Promise((resolve) => statsOut.end(resolve));
        if (code !== 0) throw new Error('ffmpeg failed ' + code);
        fs.renameSync(tmp, task.out);
        const n = end - start + 1;
        console.log(JSON.stringify({ out: task.out, frames: n, triangles, setup_s: idx ? 0 : tSetup, render_s: tRender / 1000, s_per_frame: tRender / 1000 / n, ...info }));
      }
    }
    await browser.close(); srv.close();
  } else if (cmd === 'gallery') {
    const W = parseInt(opt.width || '1600', 10), H = parseInt(opt.height || '900', 10);
    const { srv, browser, page } = await openPage(W, H);
    const info = await page.evaluate((o) => window.setupGallery(o), { width: W, height: H });
    fs.mkdirSync(opt.out, { recursive: true });
    const views = [
      ['front_red', [0, 2.1, 9.2], [0, 0.55, 1.5], 34], ['front_black', [0, 2.1, -9.2], [0, 0.55, -1.5], 34],
      ['high', [0, 9.0, 10.0], [0, 0, 0], 40], ['side', [9.5, 1.8, 0], [0, 0.55, 0], 36],
    ];
    for (const c of (opt.clips || 'idle').split(',')) for (const [name, pos, tgt, fov] of views) {
      await page.evaluate(([c]) => window.posePieces(c, c === 'idle' ? 0 : 0.5), [c]);
      const url = await page.evaluate(([p, t, f]) => window.renderCustom(p, t, f), [pos, tgt, fov]);
      const out = path.join(opt.out, `${c}_${name}.jpg`);
      fs.writeFileSync(out, jpeg(url)); console.log(out);
    }
    fs.writeFileSync(path.join(opt.out, 'units.json'), JSON.stringify(await page.evaluate(() => window.unitInfo()), null, 1));
    console.log(JSON.stringify(info));
    await browser.close(); srv.close();
  } else if (cmd === 'portraits') {
    const W = parseInt(opt.width || '576', 10), H = parseInt(opt.height || '928', 10);
    const { srv, browser, page } = await openPage(W, H);
    await page.evaluate((o) => window.setupGallery(o), { width: W, height: H });
    fs.mkdirSync(opt.out, { recursive: true });
    const ids = (opt.ids || 'rk,bk,ra,ba,rb,bb,rn,bn,rr,br,rc,bc,rp,bp').split(',');
    const clips = (opt.clips || 'idle').split(',');
    for (const id of ids) for (const clip of clips) {
      const o = { yaw: parseFloat(opt.yaw || '0.55'), dist: parseFloat(opt.dist || '2.3'), camH: parseFloat(opt.camh || '0.65'), look: parseFloat(opt.look || '0.55'),
        fov: parseFloat(opt.fov || '36'), clip, ct: parseFloat(opt.ct || '0.45') };
      const url = await page.evaluate(([i, o]) => window.renderPortrait(i, o), [id, o]);
      const out = path.join(opt.out, `${id}_${clip}.jpg`);
      fs.writeFileSync(out, jpeg(url)); console.log(out);
    }
    await browser.close(); srv.close();
  } else { console.error('unknown command'); process.exit(2); }
}
main().catch((e) => { console.error(e); process.exit(1); });
