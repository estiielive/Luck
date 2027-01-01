// Small drawing kit for the cutout style: smooth paths, tapered limbs, one hard shadow per shape, ink lines.
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export const TAU = Math.PI * 2, INK = '#1b1a2b';
export const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const noise = (t, k = 0) => (Math.sin(t * 1.7 + k * 5.1) + Math.sin(t * 2.9 + k * 2.3) * .6 + Math.sin(t * 4.3 + k * 7.7) * .3) / 1.9;

// ---- colour
const hex = c => { if (c[0] !== '#') { const m = c.match(/[\d.]+/g).map(Number); return m.slice(0, 3); } if (c.length === 4) c = '#' + [...c.slice(1)].map(x => x + x).join(''); const n = parseInt(c.slice(1, 7), 16); return [n >> 16, n >> 8 & 255, n & 255]; };
const out = v => '#' + v.map(x => Math.round(clamp(x, 0, 255)).toString(16).padStart(2, '0')).join('');
export const mix = (a, b, t) => { a = hex(a); b = hex(b); return out(a.map((x, i) => lerp(x, b[i], t))); }, mul = (a, b) => { a = hex(a); b = hex(b); return out(a.map((x, i) => x * b[i] / 255)); }, rgba = (c, a) => `rgba(${hex(c).join(',')},${a})`, lum = c => { const [r, g, b] = hex(c); return (r * .3 + g * .59 + b * .11) / 255; };
// The shadow tone: darker, a little cooler and more saturated, never grey
const memo = new Map(); export const shadeOf = (c, k = 1) => { const id = c + k; if (!memo.has(id)) { const [r, g, b] = hex(c), warm = r > b * 1.18 && r > g && lum(c) > .22; memo.set(id, mix(c, mix(mul(c, warm ? '#bd8790' : '#8f86c4'), mul(c, c), .18), .8 * k)); } return memo.get(id); };

// ---- paths. Points are [x, y]; y grows downwards.
export const poly = (pts, close = true) => { const p = new Path2D(); pts.forEach(([x, y], i) => i ? p.lineTo(x, y) : p.moveTo(x, y)); if (close) p.closePath(); return p; };
export function smooth(pts, close = true, k = .5, p = new Path2D(), start = true) { // Catmull-Rom. A point [x, y, 1] is a hard corner.
  const n = pts.length, g = i => close ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)], m = close ? n : n - 1; start ? p.moveTo(pts[0][0], pts[0][1]) : p.lineTo(pts[0][0], pts[0][1]);
  for (let i = 0; i < m; i++) { const a = g(i - 1), b = g(i), c = g(i + 1), d = g(i + 2), q = k / 3; const t1 = b[2] ? [0, 0] : [(c[0] - a[0]) * q, (c[1] - a[1]) * q], t2 = c[2] ? [0, 0] : [(d[0] - b[0]) * q, (d[1] - b[1]) * q]; p.bezierCurveTo(b[0] + t1[0], b[1] + t1[1], c[0] - t2[0], c[1] - t2[1], c[0], c[1]); }
  if (close) p.closePath(); return p;
}
export const line = (...pts) => smooth(pts, false, 1);
export const oval = (x, y, a, b, r = 0) => { const p = new Path2D(); p.ellipse(x, y, Math.max(1e-4, a), Math.max(1e-4, b), r, 0, TAU); return p; };
export const box = (x, y, w, h, r = 0) => { const p = new Path2D(); p.roundRect(x, y, w, h, r); return p; };
// A bent, tapered limb through joints a-b-c. rad: radii along it. Returns the outline and the centre line.
export function limb(a, b, c, rad, { bend = .3, cap0 = true, cap1 = true, from = 0, to = 1, n = 18 } = {}) {
  const L1 = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1e-4, L2 = Math.hypot(c[0] - b[0], c[1] - b[1]) || 1e-4, T = L1 + L2, m = L1 / T, w = Math.min(bend * .5, m * .9, (1 - m) * .9), P = [];
  const at = u => { if (u < m - w) { const k = u / m; return [lerp(a[0], b[0], k), lerp(a[1], b[1], k)]; } if (u > m + w) { const k = (u - m) / (1 - m); return [lerp(b[0], c[0], k), lerp(b[1], c[1], k)]; } const s = (u - m + w) / (2 * w || 1), k0 = (m - w) / m, k1 = w / (1 - m), p0 = [lerp(a[0], b[0], k0), lerp(a[1], b[1], k0)], p1 = [lerp(b[0], c[0], k1), lerp(b[1], c[1], k1)]; return [0, 1].map(i => (1 - s) ** 2 * p0[i] + 2 * s * (1 - s) * b[i] + s * s * p1[i]); };
  const R = u => { const x = clamp(u) * (rad.length - 1), i = Math.min(rad.length - 2, x | 0); return lerp(rad[i], rad[i + 1], x - i); }; for (let i = 0; i <= n; i++) { const u = lerp(from, to, i / n), [x, y] = at(u); P.push([x, y, R(u)]); }
  const N = P.map((q, i) => { const e = P[Math.min(n, i + 1)], s = P[Math.max(0, i - 1)], d = Math.hypot(e[0] - s[0], e[1] - s[1]) || 1e-5; return [-(e[1] - s[1]) / d, (e[0] - s[0]) / d]; }), l = P.map((q, i) => [q[0] + N[i][0] * q[2], q[1] + N[i][1] * q[2]]), r = P.map((q, i) => [q[0] - N[i][0] * q[2], q[1] - N[i][1] * q[2]]).reverse();
  if (((b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1])) / (L1 * L2) < .25 || Math.min(L1, L2) < rad[0] * .9) return { path: beads(P), P, N, at, end: P[n], l, r };
  const p = new Path2D(); l.forEach((q, i) => i ? p.lineTo(...q) : p.moveTo(...q)); const cap = (q, m) => { const A = Math.atan2(m[1], m[0]); p.arc(q[0], q[1], q[2], A, A - Math.PI, true); }; if (cap1) cap(P[n], N[n]); r.forEach(q => p.lineTo(...q)); if (cap0) cap(P[0], [-N[0][0], -N[0][1]]); p.closePath(); return { path: p, P, N, at, end: P[n], l, r };
}

// a limb folded over itself: a chain of discs and quads that reads as one shape (Pen inks it from behind)
function beads(P) { const p = new Path2D(); p.union = true; P.forEach(([x, y, r], i) => { p.moveTo(x + r, y); p.arc(x, y, r, 0, TAU); const q = P[i + 1]; if (!q) return; const dx = q[0] - x, dy = q[1] - y, d = Math.hypot(dx, dy); if (d < 1e-5) return; const nx = -dy / d, ny = dx / d; p.moveTo(x - nx * r, y - ny * r); p.lineTo(q[0] - nx * q[2], q[1] - ny * q[2]); p.lineTo(q[0] + nx * q[2], q[1] + ny * q[2]); p.lineTo(x + nx * r, y + ny * r); p.closePath(); }); return p; }

// ---- pen: fills a shape with its base colour, one hard shadow and an ink line. `flat` draws a plain silhouette instead.
export class Pen {
  constructor(c, { lw = .01, light = [-.6, -.8], ink = INK, flat = null, shade = 1 } = {}) { Object.assign(this, { c, lw, light, ink, flat, k: shade }); c.lineCap = c.lineJoin = 'round'; }
  shape(p, col, d = .02, { lw = 1, ink = this.ink, sh, clip } = {}) {
    const c = this.c; if (this.flat) { c.fillStyle = c.strokeStyle = this.flat; c.fill(p); if (lw) { c.lineWidth = this.lw * lw; c.stroke(p); } return; } if (p.union && lw) { c.strokeStyle = ink; c.lineWidth = this.lw * lw * 1.5; c.stroke(p); lw = 0; }
    if (d) { c.fillStyle = sh || shadeOf(col, this.k); c.fill(p); c.save(); c.clip(p); c.translate(this.light[0] * d, this.light[1] * d); c.fillStyle = col; c.fill(p); c.restore(); } else { c.fillStyle = col; c.fill(p); }
    if (clip) { c.save(); c.clip(p); clip(c); c.restore(); } if (lw) { c.strokeStyle = ink; c.lineWidth = this.lw * lw; c.stroke(p); }
  }
  fill(p, col, a = 1) { if (this.flat) return; const c = this.c; c.globalAlpha = a; c.fillStyle = col; c.fill(p); c.globalAlpha = 1; }
  stroke(p, lw = .7, col = this.ink, a = 1) { if (this.flat) return; const c = this.c; c.globalAlpha = a; c.strokeStyle = col; c.lineWidth = this.lw * lw; c.stroke(p); c.globalAlpha = 1; }
}

// ---- tiny 3x3 rotation maths, same convention as the 3D engine (order Y X Z)
export const euler = (x, y, z) => { const a = Math.cos(x), b = Math.sin(x), c = Math.cos(y), d = Math.sin(y), e = Math.cos(z), f = Math.sin(z); return [c * e + d * b * f, d * b * e - c * f, d * a, a * f, a * e, -b, c * b * f - d * e, d * f + c * b * e, a * c]; };
export const mm = (A, B) => { const o = []; for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) o.push(A[r * 3] * B[c] + A[r * 3 + 1] * B[3 + c] + A[r * 3 + 2] * B[6 + c]); return o; };
export const mv = (A, v) => [A[0] * v[0] + A[1] * v[1] + A[2] * v[2], A[3] * v[0] + A[4] * v[1] + A[5] * v[2], A[6] * v[0] + A[7] * v[1] + A[8] * v[2]];
export const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = a => Math.hypot(...a), mix3 = (a, b, k) => a.map((x, i) => lerp(x, b[i], k));
// two-bone reach: returns [joint, end]
export function reach(S, T, l1, l2, pole) { let d = sub(T, S), D = len(d) || 1e-5; const n = d.map(x => x / D); D = Math.min(D, (l1 + l2) * .999); const a = clamp((l1 * l1 + D * D - l2 * l2) / (2 * l1 * D), -1, 1), h = Math.sqrt(1 - a * a) * l1; let p = add(pole, n, -dot(pole, n)); const pl = len(p) || 1; p = p.map(x => x / pl); return [add(add(S, n, a * l1), p, h), add(S, n, D)]; }
export const easing = { lin: x => x, in: x => x * x * x, out: x => 1 - (1 - x) ** 3, io: x => x < .5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2, back: x => 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2, soft: x => x * x * (3 - 2 * x), snap: x => { const k = 1 - (1 - clamp(x / .72)) ** 4; return x < .72 ? k * 1.05 : lerp(1.05, 1, ss(.72, 1, x)); } };
