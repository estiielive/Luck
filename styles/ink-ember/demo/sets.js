// Ink & Ember: painted sets. Everything is painted once at load into canvases (flat cel shapes, dry-brush strokes clipped inside them, thin broken ink lines),
// then moved as parallax layers. Coordinates: 1080-unit-high frame, horizon at y = HOR.
import { clamp, lerp, seg, ss, mulberry, hash, vnoise, TAU } from '/core/lib.js';
import { poly, curve, circle, line, PAL } from './rig.js';
export const HOR = 690;
const INK = 'rgba(38,24,58,';
function canvas(w, h, ox = 0, oy = 0, k = 1) { const c = document.createElement('canvas'); c.width = w * k; c.height = h * k; const g = c.getContext('2d'); g.scale(k, k); g.translate(-ox, -oy); g.lineCap = g.lineJoin = 'round'; return { c, g, w, h, ox, oy, k }; }
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
export const mixc = (a, b, t) => { const A = hex(a), B = hex(b); return '#' + A.map((v, i) => Math.round(lerp(v, B[i], clamp(t))).toString(16).padStart(2, '0')).join(''); };
// dry brush: translucent strokes of nearby hues, clipped to the shape
export function brush(g, p, box, base, o = {}) {
  const r = mulberry(o.seed ?? 1), n = o.n ?? 40, [x0, y0, x1, y1] = box, ang = o.ang ?? -.3, hi = o.hi ?? mixc(base, '#FFD9A0', .35), lo = o.lo ?? mixc(base, '#1B1238', .4);
  g.save(); g.fillStyle = base; g.fill(p); g.clip(p);
  for (let i = 0; i < n; i++) { const x = lerp(x0, x1, r()), y = lerp(y0, y1, r()), l = (o.len ?? 90) * (.5 + r()), w = (o.w ?? 16) * (.4 + r()), a = ang + (r() - .5) * .5; g.globalAlpha = (o.a ?? .16) * (.4 + r() * .8); g.strokeStyle = r() < .5 ? hi : lo;
    for (let b = 0; b < 3; b++) { const q = (b - 1) * w * .5; g.lineWidth = w * (.25 + r() * .3); g.beginPath(); g.moveTo(x - Math.cos(a) * l / 2 - Math.sin(a) * q, y - Math.sin(a) * l / 2 + Math.cos(a) * q); g.lineTo(x + Math.cos(a) * l / 2 * (.7 + r() * .4) - Math.sin(a) * q, y + Math.sin(a) * l / 2 + Math.cos(a) * q); g.stroke(); } }
  g.restore();
}
export function ink(g, pts, w = 2, a = .75, seed = 1) {                               // a slightly shaky, sometimes broken line
  const r = mulberry(seed * 7 + 3); g.strokeStyle = INK + a + ')';
  for (let i = 0; i < pts.length - 1; i++) { const [x0, y0] = pts[i], [x1, y1] = pts[i + 1], L = Math.hypot(x1 - x0, y1 - y0), n = Math.max(1, Math.round(L / 70)); let px = x0, py = y0;
    for (let k = 1; k <= n; k++) { const t = k / n, jx = k < n ? (r() - .5) * 2.4 : 0, jy = k < n ? (r() - .5) * 2.4 : 0, nx = lerp(x0, x1, t) + jx, ny = lerp(y0, y1, t) + jy; if (r() > .06) { g.lineWidth = w * (.7 + r() * .6); g.beginPath(); g.moveTo(px, py); g.lineTo(nx, ny); g.stroke(); } px = nx; py = ny; } }
}
const rectP = (x, y, w, h) => poly([[x, y], [x + w, y], [x + w, y + h], [x, y + h]]);
const archPts = (x, y, w, h) => { const o = [[x, y + h], [x, y + w / 2]]; for (let i = 0; i <= 12; i++) { const a = Math.PI + Math.PI * i / 12; o.push([x + w / 2 + Math.cos(a) * w / 2, y + w / 2 + Math.sin(a) * w / 2]); } o.push([x + w, y + h]); return o; };

// ---- sky
function sky(W, H, ox, oy, sunX, sunY, seed = 1) {
  const L = canvas(W, H, ox, oy), g = L.g, r = mulberry(seed), gr = g.createLinearGradient(0, oy, 0, HOR + 40);
  [[0, '#262452'], [.28, '#4A3672'], [.5, '#8A4B80'], [.68, '#D9697A'], [.83, '#F79A68'], [1, '#FFD08A']].forEach(s => gr.addColorStop(...s)); g.fillStyle = gr; g.fillRect(ox, oy, W, H);
  const sg = g.createRadialGradient(sunX, sunY, 10, sunX, sunY, 620); sg.addColorStop(0, 'rgba(255,240,190,.95)'); sg.addColorStop(.12, 'rgba(255,214,140,.7)'); sg.addColorStop(.5, 'rgba(255,150,110,.25)'); sg.addColorStop(1, 'rgba(255,120,120,0)'); g.fillStyle = sg; g.fillRect(ox, oy, W, H);
  g.fillStyle = '#FFF3CF'; g.fill(circle([sunX, sunY], 74));
  for (let i = 0; i < 46; i++) {                                                    // flat cel clouds lit from below
    const u = Math.pow(r(), .8), y = lerp(oy + 40, HOR - 90, u), x = ox + r() * W, w = lerp(420, 150, u) * (.6 + r()), h = lerp(44, 13, u) * (.6 + r() * .8), pts = [];
    for (let k = 0; k <= 9; k++) pts.push([x + (k / 9 - .5) * w, y - Math.sin(Math.PI * k / 9) * h * (.6 + r() * .9)]); for (let k = 9; k >= 0; k -= 2) pts.push([x + (k / 9 - .5) * w, y + h * .22 * r()]);
    const c = mixc(mixc('#5A3F7C', '#D0667F', ss(u * 1.25)), '#F99B70', ss(u * 1.5 - .6)), p = curve(pts); g.globalAlpha = .75; g.fillStyle = c; g.fill(p); g.save(); g.clip(p); g.translate(0, h * .5); g.globalAlpha = .7; g.fillStyle = mixc(c, '#FFD39A', .55); g.fill(p); g.restore(); g.globalAlpha = 1; }
  for (let i = 0; i < 90; i++) { const y = oy + Math.pow(r(), 2) * 330; g.globalAlpha = .5 * r(); g.fillStyle = '#FFF3E0'; g.fill(circle([ox + r() * W, y], .8 + r() * 1.6)); } g.globalAlpha = 1;
  return L;
}
// ---- the clock tower (its hands are drawn live, they stop with time)
export const TOWER = { x: 1180, top: 96, w: 190, dial: [1180, 262], r: 66 };
function tower(g, T, col = '#5B3F74', lit = '#D97C78') {
  const { x, top, w } = T, h = HOR + 60 - top, body = rectP(x - w / 2, top + 70, w, h);
  brush(g, body, [x - w / 2, top, x + w / 2, HOR + 60], col, { n: 60, ang: 1.5, len: 120, w: 20 });
  brush(g, rectP(x + w * .2, top + 70, w * .3, h), [x + w * .2, top, x + w / 2, HOR], lit, { n: 20, ang: 1.5, a: .2 });
  const roof = poly([[x - w * .62, top + 74], [x, top - 130], [x + w * .62, top + 74]]); brush(g, roof, [x - w * .6, top - 130, x + w * .6, top + 74], '#3B2C5C', { n: 30, ang: 1.2, seed: 4 }); brush(g, poly([[x + w * .1, top + 74], [x, top - 130], [x + w * .62, top + 74]]), [x, top - 130, x + w * .6, top + 74], '#A8567A', { n: 14, ang: 1, seed: 5 });
  ink(g, [[x - w * .62, top + 74], [x, top - 130], [x + w * .62, top + 74], [x - w * .62, top + 74]], 3, .8, 3); ink(g, [[x, top - 130], [x, top - 185]], 4, .9);
  for (const yy of [top + 74, top + 92, top + 250, top + 268]) { g.fillStyle = mixc(col, '#FFC58F', .18); g.fillRect(x - w * .55, yy, w * 1.1, 14); ink(g, [[x - w * .55, yy], [x + w * .55, yy]], 2, .6, yy); }
  for (let i = 0; i < 9; i++) ink(g, [[x - w / 2, top + 300 + i * 46], [x + w / 2, top + 300 + i * 46]], 1.3, .28, i); ink(g, [[x - w / 2, top + 74], [x - w / 2, HOR + 40]], 3, .7, 8); ink(g, [[x + w / 2, top + 74], [x + w / 2, HOR + 40]], 3, .7, 9);
  for (const k of [-1, 1]) { const a = archPts(x + k * 42 - 15, top + 320, 30, 84); g.fillStyle = '#FFC976'; g.fill(poly(a)); ink(g, a, 2.4, .8, 11 + k); }
  g.fillStyle = '#3A2857'; g.fill(circle(T.dial, T.r + 12)); g.fillStyle = '#FFE7B0'; g.fill(circle(T.dial, T.r)); g.strokeStyle = INK + '.85)'; g.lineWidth = 3; g.stroke(circle(T.dial, T.r + 12)); g.stroke(circle(T.dial, T.r));
  for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; g.lineWidth = i % 3 ? 2.5 : 5; g.beginPath(); g.moveTo(T.dial[0] + Math.sin(a) * T.r * .78, T.dial[1] - Math.cos(a) * T.r * .78); g.lineTo(T.dial[0] + Math.sin(a) * T.r * .92, T.dial[1] - Math.cos(a) * T.r * .92); g.stroke(); }
}
export function clockHands(g, T, t) { g.strokeStyle = PAL.ink; g.lineCap = 'round'; for (const [a, l, w] of [[t / 10 * TAU * .1 + 5.35, .5, 7], [t * .9, .78, 4.5]]) { g.lineWidth = w * T.r / 66; g.beginPath(); g.moveTo(...T.dial); g.lineTo(T.dial[0] + Math.sin(a) * T.r * l, T.dial[1] - Math.cos(a) * T.r * l); g.stroke(); } g.fillStyle = PAL.ink; g.fill(circle(T.dial, 7 * T.r / 66)); }

function skyline(W, ox) {                                                          // far rooftops
  const L = canvas(W, 1000, ox, -200), g = L.g, r = mulberry(21);
  for (const [lay, col, y0] of [[0, '#B5637F', 560], [1, '#8A4E7C', 600]]) for (let x = ox; x < ox + W;) { const w = 60 + r() * 120, h = 40 + r() * (lay ? 130 : 190), y = y0 - h, gable = r() < .55; const pts = gable ? [[x, HOR + 60], [x, y], [x + w / 2, y - w * .42], [x + w, y], [x + w, HOR + 60]] : [[x, HOR + 60], [x, y], [x + w, y], [x + w, HOR + 60]];
      brush(g, poly(pts), [x, y - 50, x + w, HOR], col, { n: 12, ang: 1.5, seed: x | 0, a: .14 }); ink(g, pts.slice(1, -1), 1.8, .45, x | 0); for (let k = 0; k < 4; k++) if (r() < .5) { g.fillStyle = r() < .6 ? '#FFD08A' : '#5A3A70'; g.fillRect(x + 12 + (k % 2) * w * .42, y + 18 + (k > 1) * 40, 10, 17); } x += w * .9; }
  tower(g, TOWER); return L;
}
function bay(g, x, w, top, r, k) {                                                  // one arcade bay of the plaza's houses
  const H0 = HOR + 26, mid = lerp(top, H0, .5), wall = mixc('#6B4B7A', '#8A5577', r()), lit = '#F0A079';
  brush(g, rectP(x, top, w + 1, H0 - top), [x, top, x + w, H0], wall, { n: 60, ang: r() < .5 ? .1 : 1.45, seed: k * 13, len: 100, w: 22, a: .15 });
  brush(g, poly([[x, top], [x + w, top], [x + w, top + 60], [x, top + 110]]), [x, top, x + w, top + 110], mixc(wall, lit, .5), { n: 14, ang: .2, seed: k, a: .2 });
  for (let i = 0; i < 22; i++) { const bx = x + 8 + r() * (w - 46), by = top + 24 + Math.floor(r() * 18) * 24; ink(g, [[bx, by], [bx + 30, by]], 1.3, .3, i + k * 30); if (r() < .6) ink(g, [[bx, by], [bx, by + 11]], 1.2, .25, i); }
  const nW = w > 250 ? 2 : 1; for (let q = 0; q < nW; q++) for (let f = 0; f < 2; f++) { const ww = 58, wh = 92, wx = x + w * (q + .5) / nW - ww / 2, wy = top + 52 + f * 142; if (wy + wh > mid + 20) continue; const on = r() < .55, a = archPts(wx, wy, ww, wh);
      if (on) { g.save(); g.globalCompositeOperation = 'screen'; const gl = g.createRadialGradient(wx + 29, wy + 46, 6, wx + 29, wy + 46, 120); gl.addColorStop(0, 'rgba(255,180,90,.5)'); gl.addColorStop(1, 'rgba(255,150,80,0)'); g.fillStyle = gl; g.fillRect(wx - 100, wy - 80, 260, 260); g.restore(); }
      brush(g, poly(a), [wx, wy, wx + ww, wy + wh], on ? '#FFCB78' : '#3C2D5E', { n: 10, ang: 1, seed: k + f, a: .22 }); ink(g, a, 3, .8, k * 5 + f); ink(g, [[wx + ww / 2, wy], [wx + ww / 2, wy + wh]], 2.2, .7, 2); ink(g, [[wx, wy + wh * .55], [wx + ww, wy + wh * .55]], 2.2, .7, 3);
      for (const s of [-1, 1]) { const sx = s < 0 ? wx - 27 : wx + ww + 3; brush(g, rectP(sx, wy + 14, 24, wh - 12), [sx, wy, sx + 24, wy + wh], mixc('#2F6A78', '#7A4A74', k % 3 / 3), { n: 6, ang: 1.5, seed: k }); ink(g, [[sx, wy + 14], [sx + 24, wy + 14], [sx + 24, wy + wh + 2], [sx, wy + wh + 2], [sx, wy + 14]], 2, .7, k); for (let j = 1; j < 7; j++) ink(g, [[sx + 3, wy + 14 + j * 11], [sx + 21, wy + 14 + j * 11]], 1.1, .4, j); }
      g.fillStyle = mixc(wall, '#FFD3A0', .4); g.fillRect(wx - 8, wy + wh, ww + 16, 9); ink(g, [[wx - 8, wy + wh + 9], [wx + ww + 8, wy + wh + 9]], 2, .7, 5); }
  // arch at street level, dark inside with a warm far light
  const aw = w * .66, ax = x + (w - aw) / 2, ay = mid + 34, ah = H0 - ay, a = archPts(ax, ay, aw, ah), o = archPts(ax - 20, ay - 20, aw + 40, ah + 20);
  brush(g, poly(o), [ax - 20, ay - 20, ax + aw + 20, H0], mixc(wall, '#FFC79A', .28), { n: 16, ang: .8, seed: k + 3 }); ink(g, o, 2.6, .75, k); g.save(); g.clip(poly(a)); const dg = g.createLinearGradient(0, ay, 0, H0); dg.addColorStop(0, '#21183F'); dg.addColorStop(1, k % 2 ? '#5A3560' : '#3A2856'); g.fillStyle = dg; g.fillRect(ax, ay, aw, ah);
  if (k % 2) { g.fillStyle = '#FFBE6E'; g.globalAlpha = .9; g.fill(poly(archPts(ax + aw * .52, ay + ah * .42, aw * .26, ah * .6))); g.globalAlpha = 1; } g.restore(); ink(g, a, 3.4, .9, k + 1);
  for (let i = 0; i < 9; i++) { const t = Math.PI + Math.PI * (i + .5) / 9; ink(g, [[ax + aw / 2 + Math.cos(t) * aw / 2, ay + aw / 2 + Math.sin(t) * aw / 2], [ax + aw / 2 + Math.cos(t) * (aw / 2 + 19), ay + aw / 2 + Math.sin(t) * (aw / 2 + 19)]], 1.8, .55, i); }
  // cornice + roof
  g.fillStyle = mixc(wall, '#FFD3A0', .45); g.fillRect(x - 6, top - 14, w + 12, 18); ink(g, [[x - 6, top + 4], [x + w + 6, top + 4]], 2.6, .8, k); const rf = poly([[x - 14, top - 12], [x + 24, top - 66], [x + w - 24, top - 66], [x + w + 14, top - 12]]); brush(g, rf, [x, top - 66, x + w, top - 12], '#8C4560', { n: 26, ang: 1.3, seed: k, w: 12, len: 50, a: .25 }); ink(g, [[x - 14, top - 12], [x + 24, top - 66], [x + w - 24, top - 66], [x + w + 14, top - 12], [x - 14, top - 12]], 2.8, .8, k);
  ink(g, [[x, top], [x, H0]], 2.6, .7, k + 2); brush(g, rectP(x - 9, top + 6, 18, H0 - top), [x - 9, top, x + 9, H0], mixc(wall, '#FFC79A', .2), { n: 10, ang: 1.5 }); ink(g, [[x - 9, top + 6], [x - 9, H0]], 2, .6, k); ink(g, [[x + 9, top + 6], [x + 9, H0]], 2, .6, k + 4);
}
function houses(W, ox) { const L = canvas(W, 1000, ox, -160), g = L.g, r = mulberry(5); let x = ox + 10, k = 0;
  while (x < ox + W - 330) { const w = 250 + Math.round(r() * 90), top = 150 + Math.round(r() * 4) * 38; if (k % 4 === 2) { x += 330; k++; continue; } bay(g, x, w, top, r, k); x += w; k++; } return L; }
function ground(W, ox) {                                                            // cobbles: rows grow toward the camera; drawn live in strips so each row has its own parallax
  const L = canvas(W, 560, ox, HOR), g = L.g, r = mulberry(9), gr = g.createLinearGradient(0, HOR, 0, HOR + 420); gr.addColorStop(0, '#C77F7C'); gr.addColorStop(.25, '#8E5F7E'); gr.addColorStop(1, '#57426E'); g.fillStyle = gr; g.fillRect(ox, HOR, W, 560);
  let y = HOR, h = 7, row = 0; while (y < HOR + 560) { const w = h * 3.2; for (let x = ox - r() * w; x < ox + W; x += w) { const ww = w * (.86 + r() * .08), c = r(), d = (y - HOR) / 420, p = curve([[x + 2, y + h * .2], [x + ww * .5, y + 1], [x + ww, y + h * .2], [x + ww, y + h * .85], [x + ww * .5, y + h * .97], [x + 2, y + h * .85]]);
      g.globalAlpha = .5; g.fillStyle = c < .3 ? mixc('#E8A083', '#7A5A84', clamp(d * 1.5)) : c < .6 ? mixc('#9A6480', '#4A3A64', d) : mixc('#B5727E', '#64507A', d); g.fill(p); g.globalAlpha = .5; if (h > 10) { g.strokeStyle = INK + '.55)'; g.lineWidth = Math.min(2.4, h * .09); g.stroke(p); if (r() < .5) { g.strokeStyle = 'rgba(255,214,170,.5)'; g.lineWidth = Math.min(3, h * .08); g.beginPath(); g.moveTo(x + ww * .2, y + h * .22); g.lineTo(x + ww * .7, y + h * .16); g.stroke(); } } }
    g.globalAlpha = 1; y += h; h *= 1.17; row++; }
  for (let i = 0; i < 70; i++) { const yy = HOR + Math.pow(r(), 1.5) * 430, x = ox + r() * W, l = 120 + r() * 320, th = lerp(4, 22, (yy - HOR) / 420); g.globalAlpha = .13; g.fillStyle = r() < .65 ? '#FFC592' : '#2A1D48'; g.fill(circle([x, yy], l / 2, th / 2)); } g.globalAlpha = 1; return L;
}
function lamp(H = 980) { const L = canvas(420, H + 60, -210, -H), g = L.g, c = '#2B2047'; const post = poly([[-13, 0], [-9, -H * .8], [9, -H * .8], [13, 0]]); g.fillStyle = c; g.fill(post); g.fill(poly([[-34, 30], [-24, -70], [24, -70], [34, 30]])); g.fillRect(-20, -H * .5, 40, 12); g.fillRect(-26, -H * .8, 52, 12); g.fill(poly([[-46, -H * .97], [0, -H * 1.03], [46, -H * .97], [34, -H * .95], [-34, -H * .95]]));
  g.fillStyle = '#FFD691'; g.fill(poly([[-32, -H * .95], [32, -H * .95], [22, -H * .8], [-22, -H * .8]])); g.strokeStyle = c; g.lineWidth = 7; g.stroke(poly([[-32, -H * .95], [32, -H * .95], [22, -H * .8], [-22, -H * .8]])); g.lineWidth = 5; g.stroke(poly([[0, -H * .95], [0, -H * .8]], false)); return L; }

// ---- front view down the street (one-point perspective)
export const VIEW = { f: 1050, cx: 960, cy: 600, eye: 1.55 };
export const P3 = (X, Y, Z) => [VIEW.cx + X / Z * VIEW.f, VIEW.cy - (Y - VIEW.eye) / Z * VIEW.f];
export const TOWER_B = { x: 960, top: 150, w: 150, dial: [960, 282], r: 54 };
function street() {
  const L = canvas(2600, 1500, -340, -210), g = L.g, r = mulberry(31); g.drawImage(sky(2600, 1500, -340, -210, 1110, 520, 8).c, -340, -210);
  for (let i = 0; i < 26; i++) { const x = 640 + r() * 640, w = 30 + r() * 60, h = 40 + r() * 120; brush(g, poly([[x, 660], [x, 600 - h], [x + w / 2, 575 - h], [x + w, 600 - h], [x + w, 660]]), [x, 500 - h, x + w, 660], mixc('#A85C7E', '#7B4878', r()), { n: 6, ang: 1.5, seed: i, a: .12 }); }
  tower(g, TOWER_B, '#63427A', '#E58A7C');
  const gr = g.createLinearGradient(0, 600, 0, 1290); gr.addColorStop(0, '#E8987C'); gr.addColorStop(.15, '#A8697F'); gr.addColorStop(1, '#4C3A66'); g.fillStyle = gr; g.fillRect(-340, VIEW.cy, 2600, 800);
  for (let Z = 30; Z > 1.15; Z *= .965) { const Z2 = Z * .965, n = 22; for (let i = -n; i < n; i++) { const o = (Math.round(Math.log(Z) / .0356) % 2) * .16, X0 = i * .32 + o, X1 = X0 + .3, a = P3(X0, 0, Z), b = P3(X1, 0, Z), c = P3(X1, 0, Z2 * 1.006), d = P3(X0, 0, Z2 * 1.006); if (b[0] < -340 || a[0] > 2260) continue; const q = r(); g.globalAlpha = .42; g.fillStyle = q < .33 ? mixc('#FFB58C', '#7C5B86', clamp(1.4 - Z * .07)) : q < .66 ? '#5A4272' : '#8A5C80'; const p = poly([a, b, c, d]); g.fill(p); if (Z < 11) { g.globalAlpha = clamp((11 - Z) / 8) * .6; g.strokeStyle = INK + '.7)'; g.lineWidth = clamp(5 / Z, .6, 2.6); g.stroke(p); } } } g.globalAlpha = 1;
  for (const s of [-1, 1]) for (let b = 7; b >= 0; b--) { const Z0 = 2.2 + b * 2.9, Z1 = Z0 + 2.9, X = s * 4.3, hgt = 7.6 + (hash(b * 3 + s) * 2.6), wall = mixc('#5E4274', '#8E5878', hash(b + s * 9)), q = (z, y) => P3(X, y, z), at = (u, y) => q(1 / lerp(1 / Z0, 1 / Z1, ((lerp(Z0, Z1, u) - Z0) * Z1) / ((Z1 - Z0) * lerp(Z0, Z1, u)) ), y);
      const c = [q(Z0, 0), q(Z0, hgt), q(Z1, hgt), q(Z1, 0)], bx = [Math.min(c[0][0], c[2][0]), Math.min(c[1][1], c[2][1]), Math.max(c[0][0], c[2][0]), Math.max(c[0][1], c[3][1])]; brush(g, poly(c), bx, s > 0 ? wall : mixc(wall, '#F2A07C', .3), { n: 60, ang: 1.5, seed: b * 7 + s, a: .15, len: 130, w: 26 }); ink(g, c, clamp(9 / Z0, 1.2, 4), .7, b);
      for (let y = .6; y < hgt; y += .42) if (Z0 < 12) ink(g, [q(Z0 + hash(y) * 1.5, y), q(Z0 + hash(y) * 1.5 + .8, y)], 1.4, .28, b + y * 10);
      const A = (u0, u1, y0, y1) => { const o = [at(u0, y0)], rr = (y1 - y0) * .3; for (let i = 0; i <= 10; i++) { const t = Math.PI - Math.PI * i / 10; o.push(at(lerp(u0, u1, .5 + Math.cos(t) * .5), y1 - rr + Math.sin(t) * rr)); } o.push(at(u1, y0)); return o; };
      const o = A(.14, .86, 0, 3.5), i2 = A(.22, .78, 0, 3.2); g.fillStyle = mixc(wall, '#FFC79A', .3); g.fill(poly(o)); ink(g, o, clamp(7 / Z0, 1, 3), .7, b); g.fillStyle = b % 2 ? '#2A1D48' : '#4A2E58'; g.fill(poly(i2)); ink(g, i2, clamp(8 / Z0, 1, 3.4), .85, b + 2);
      for (const u of [.18, .58]) { const wn = A(u, u + .24, 4.4, 6.1), on = hash(b * 5 + u * 10 + s) < .6; g.fillStyle = on ? '#FFCF80' : '#3A2B5C'; g.fill(poly(wn)); ink(g, [...wn, wn[0]], clamp(7 / Z0, 1, 3), .8, b); if (on) { g.save(); g.globalCompositeOperation = 'screen'; const m = at(u + .12, 5.2), R0 = 700 / Z0, gl = g.createRadialGradient(...m, 4, ...m, R0); gl.addColorStop(0, 'rgba(255,170,90,.42)'); gl.addColorStop(1, 'rgba(255,150,80,0)'); g.fillStyle = gl; g.fillRect(m[0] - R0, m[1] - R0, R0 * 2, R0 * 2); g.restore(); } }
      const cr = [q(Z0, hgt), q(Z0, hgt + .25), q(Z1, hgt + .25), q(Z1, hgt)]; g.fillStyle = mixc(wall, '#FFD3A0', .5); g.fill(poly(cr)); ink(g, [...cr, cr[0]], clamp(7 / Z0, 1, 3), .8, b); const rr = [q(Z0, hgt + .25), P3(X + s * 1.6, hgt + 1.9, Z0), P3(X + s * 1.6, hgt + 1.9, Z1), q(Z1, hgt + .25)]; brush(g, poly(rr), [Math.min(...rr.map(v => v[0])), Math.min(...rr.map(v => v[1])), Math.max(...rr.map(v => v[0])), Math.max(...rr.map(v => v[1]))], '#85405E', { n: 14, seed: b, ang: 1 }); ink(g, [...rr, rr[0]], clamp(7 / Z0, 1, 3), .8, b); }
  const hz = g.createRadialGradient(1060, 570, 20, 1060, 570, 760); hz.addColorStop(0, 'rgba(255,214,150,.55)'); hz.addColorStop(1, 'rgba(255,160,120,0)'); g.globalCompositeOperation = 'screen'; g.fillStyle = hz; g.fillRect(-340, -210, 2600, 1500); g.globalCompositeOperation = 'source-over'; return L;
}
const blurred = (L, px) => { const c = document.createElement('canvas'); const k = .5; c.width = L.c.width * k; c.height = L.c.height * k; const g = c.getContext('2d'); g.filter = `blur(${px * k}px)`; g.drawImage(L.c, 0, 0, c.width, c.height); return { ...L, c, k: L.k * k }; };
export function buildSets() {
  const S = {}; S.sky = sky(3000, 1400, -500, -420, 1560, 560, 2); S.far = skyline(3600, -600); S.mid = houses(5200, -1100); S.ground = ground(6400, -1500); S.lamp = lamp(); S.street = street();
  S.farB = blurred(S.far, 7); S.midB = blurred(S.mid, 11); S.midBB = blurred(S.mid, 26); S.skyB = blurred(S.sky, 12); S.streetB = blurred(S.street, 16); S.lampB = blurred(S.lamp, 14); S.groundB = blurred(S.ground, 12); return S;
}
