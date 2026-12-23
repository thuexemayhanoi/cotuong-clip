// Chụp phần 3D của mở màn (giây 0–9) thành JPEG: node capture.mjs <thư mục> <rộng> <cao> <khung đầu> <khung cuối> <bước> [ống kính dọc.json]
import { createRequire } from 'node:module'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const require = createRequire((process.env.NODE_PATH || '') + '/'); const { chromium } = require('playwright');
const WEB = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../v6/web'), T = { '.html': 'text/html', '.js': 'text/javascript' };
const srv = http.createServer((q, s) => { const f = path.join(WEB, path.normalize(decodeURIComponent(q.url.split('?')[0]))); if (!f.startsWith(WEB) || !fs.existsSync(f)) { s.writeHead(404); return s.end(); } s.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); s.end(fs.readFileSync(f)); }).listen(0, '127.0.0.1');
await new Promise(r => srv.once('listening', r));
const mesa = process.env.XQ_CPU_RENDERER === 'llvmpipe';
const b = await chromium.launch({ headless: !mesa, executablePath: process.env.CHROMIUM || undefined, env: mesa ? { ...process.env, LIBGL_ALWAYS_SOFTWARE: '1', GALLIUM_DRIVER: 'llvmpipe' } : process.env,
  args: ['--no-sandbox', '--ignore-gpu-blocklist', '--enable-webgl', ...(mesa ? ['--use-gl=angle', '--use-angle=gl', '--enable-gpu', '--ozone-platform=x11'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])] });
const [, , dir, w, h, a, z, step, lens] = process.argv, p = await b.newPage(); p.on('pageerror', e => { console.error('LỖI', e.message); process.exit(1); });
await p.goto(`http://127.0.0.1:${srv.address().port}/battle/intro.html`); await p.waitForFunction('window.pageReady===true');
await p.evaluate(e => window.setup(e), { width: +w, height: +h, ...(lens ? { doc: JSON.parse(fs.readFileSync(lens, 'utf8')) } : {}) }); const t0 = Date.now(); let n = 0;
for (let f = +a; f <= +z; f += +step) {
  const out = path.join(dir, String(f).padStart(4, '0') + '.jpg'); if (fs.existsSync(out)) continue;
  const u = await p.evaluate(t => window.renderAt(t, .93), f / 30); fs.writeFileSync(out + '.tam', Buffer.from(u.slice(u.indexOf(',') + 1), 'base64')); fs.renameSync(out + '.tam', out); n++;
}
console.log(JSON.stringify({ khung: n, giay_moi_khung: +((Date.now() - t0) / 1000 / Math.max(1, n)).toFixed(2) })); await b.close(); srv.close();
