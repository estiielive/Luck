// node engine/render.mjs <episode> [--at 1.2,3.4]  -> build/video.mp4, or build/still-*.jpg
import { createRequire } from 'module'; import { build } from 'esbuild'; import fs from 'fs'; import path from 'path';
import { spawn, execSync } from 'child_process';
let pw; const req = createRequire(import.meta.url);
try { pw = req('playwright'); } catch { pw = req(execSync('npm root -g').toString().trim() + '/playwright'); }
const ep = path.resolve(process.argv[2]), out = ep + '/build', here = import.meta.dirname, FPS = 30, N = 4;
const at = process.argv[3] === '--at' ? process.argv[4].split(',').map(Number) : null;
const timing = fs.readFileSync(out + '/timing.json', 'utf8');
const font = fs.readFileSync(here + '/../node_modules/@fontsource/archivo-black/files/archivo-black-latin-400-normal.woff2', 'base64');
const js = (await build({ bundle: true, write: false, format: 'iife', stdin: { resolveDir: here, contents:
  `import {start} from './engine.js'; import ep from ${JSON.stringify(ep + '/scene.js')}; start(ep, ${timing}, "${font}").catch(e=>{window.err=e.stack});` } })).outputFiles[0].text;
const bs = [], launch = async () => { const b = await pw.chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); bs.push(b); return b; }; // one browser per worker: each has its own GPU process, so all CPUs are used
async function open() {
  const p = await (await launch()).newPage(); p.on('pageerror', e => console.error('PAGE', e.message));
  p.on('console', m => m.type() === 'error' && console.error(m.text().slice(0, 1500)));
  await p.setContent('<body></body>'); await p.addScriptTag({ content: js });
  await p.waitForFunction('window.ready||window.err', null, { timeout: 120000 });
  const e = await p.evaluate('window.err'); if (e) throw new Error(e); return p;
}
const jpg = async (p, t) => Buffer.from(await p.evaluate(t => draw(t), t), 'base64');
if (process.argv[3] === '--prof') { const p = await open(); for (const t of process.argv[4].split(',')) console.log(await p.evaluate(t => prof(t), +t)); }
else if (at) {
  const p = await open(); const t0 = Date.now();
  for (const [i, t] of at.entries()) fs.writeFileSync(`${out}/still-${String(i).padStart(2, '0')}.jpg`, await jpg(p, t));
  console.log('ms/frame', (Date.now() - t0) / at.length);
} else {
  const total = Math.round(JSON.parse(timing).duration * FPS);
  await Promise.all([...Array(N).keys()].map(async w => {
    const p = await open(); if (!w) fs.writeFileSync(out + '/sfx.json', JSON.stringify(await p.evaluate('window.sfx')));
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', FPS, '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-threads', '1', '-pix_fmt', 'yuv420p', `${out}/part${w}.mp4`], { stdio: ['pipe', 'inherit', 'inherit'] });
    const a = Math.floor(total * w / N), b = Math.floor(total * (w + 1) / N);
    for (let f = a; f < b; f++) { if (!ff.stdin.write(await jpg(p, f / FPS))) await new Promise(r => ff.stdin.once('drain', r)); if ((f - a) % 60 === 0) console.log(`worker ${w}: ${f - a}/${b - a}`); }
    ff.stdin.end(); await new Promise((ok, no) => ff.on('close', c => c ? no(new Error('ffmpeg ' + c)) : ok()));
  }));
  fs.writeFileSync(out + '/parts.txt', [...Array(N).keys()].map(w => `file part${w}.mp4`).join('\n'));
  execSync(`ffmpeg -y -loglevel error -f concat -i ${out}/parts.txt -c copy ${out}/video.mp4`);
}
await Promise.all(bs.map(b => b.close()));
