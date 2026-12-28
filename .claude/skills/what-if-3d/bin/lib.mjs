import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module'; import { execSync } from 'node:child_process';
export const ROOT = path.resolve(import.meta.dirname, '..');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2', '.wav': 'audio/wav', '.webp': 'image/webp', '.svg': 'image/svg+xml' };
// Serves the skill folder at / and the episode folder at /ep/
export function serve(epDir, port = 0) {
  return new Promise(ok => {
    const s = http.createServer((q, r) => {
      const u = decodeURIComponent(q.url.split('?')[0]); const base = u.startsWith('/ep/') ? epDir : ROOT; const f = path.join(base, u.startsWith('/ep/') ? u.slice(4) : u);
      if (!f.startsWith(base) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
      r.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' }); fs.createReadStream(f).pipe(r);
    }).listen(port, '127.0.0.1', () => ok({ port: s.address().port, close: () => s.close() }));
  });
}
export async function browser() {
  let pw; for (const base of [path.join(ROOT, 'package.json'), import.meta.url]) try { pw = createRequire(base)('playwright'); break; } catch {}
  if (!pw) try { pw = createRequire(path.join(execSync('npm root -g').toString().trim(), 'x.js'))('playwright'); } catch {}
  if (!pw) throw new Error('Playwright is missing. Run: npm i playwright && npx playwright install chromium');
  const args = ['--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', ...(process.env.WHATIF_GPU ? ['--use-angle=' + process.env.WHATIF_GPU] : [])];
  return pw.chromium.launch({ args });
}
