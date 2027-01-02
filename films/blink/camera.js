// The camera: a real lens in the 3D world that also carries the flat cast, and the book of moves (measured on a fast-cut reference: short set-ups, a constant creep in, arcs that settle, whips, crash zooms, low hero angles).
import { clamp, lerp, seg, ss, eio, eo } from '/core/lib.js';
export const FLOOR = 930; const TAN = Math.tan;
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
// cam: { x, y, z (zoom), r (roll), z0 (zoom the lens was chosen for), px (pivot), yaw, pitch (> 0 looks down), sx (image shift, px) }
export function lens(c, W, H, B) { const s = c.z * B, fv = (c.fov ?? lerp(50, 33, clamp(Math.log((c.z0 ?? c.z) / .84) / Math.log(2.6 / .84)))) * Math.PI / 180, f = H / 2 / TAN(fv / 2), d = f / s, yaw = c.yaw ?? 0, ya = Math.min(FLOOR, c.y + .62 * 540 / c.z), Yc = ya - c.y, hA = FLOOR - ya; let p = c.pitch ?? 0; const height = q => hA + Math.cos(q) * Yc + Math.sin(q) * d; if (height(p) < 46) { let a = p, b = .9; for (let i = 0; i < 14; i++) { const m = (a + b) / 2; if (height(m) < 46) a = m; else b = m; } p = b; }
  const F = [Math.sin(yaw) * Math.cos(p), -Math.sin(p), -Math.cos(yaw) * Math.cos(p)], R = [Math.cos(yaw), 0, Math.sin(yaw)], U = [R[1] * F[2] - R[2] * F[1], R[2] * F[0] - R[0] * F[2], R[0] * F[1] - R[1] * F[0]], px = c.px ?? 2000, A = [px + R[0] * (c.x - px), hA, R[2] * (c.x - px)], eye = A.map((v, i) => v + U[i] * Yc - F[i] * d); return { eye, right: R, up: U, fw: F, f, d, roll: c.r || 0, cx: c.x, sx: c.sx ?? 0, x: c.x, y: c.y, s }; }
// the height on screen (film units) of a floor spot where things appear k times their size on the stage line
export const floorY = (L, k) => L.y + (L.eye[1] * k + L.fw[1] * L.d) / L.up[1];
// where on the floor is the film point (x, y)?  → [x, 0, z, k] or null above the horizon
export function floorAt(L, x, y) { const u = x - L.x, v = L.y - y, D = [0, 1, 2].map(i => L.fw[i] * L.d + L.right[i] * u + L.up[i] * v); if (D[1] > -1) return null; const t = -L.eye[1] / D[1]; return [L.eye[0] + D[0] * t, 0, L.eye[2] + D[2] * t, 1 / t]; }
// a 3D point in film units (to put a 2D glow on it)
export function toFilm(L, p) { const d = [p[0] - L.eye[0], p[1] - L.eye[1], p[2] - L.eye[2]], z = dot(d, L.fw); return [L.x + dot(d, L.right) * L.d / z, L.y - dot(d, L.up) * L.d / z, L.d / z]; }
// ---------- moves. q: { t0, t1, m, dir, yaw, pitch, roll, k (size), dx, dy (film units), push (per second) }
const out = (t, d) => 1 - eo(clamp(t / d));   // 1 → 0, quick first, then settling
export const MOVES = {
  hold: () => ({}),
  push: (t, D, s) => ({ yaw: s * .034 * (t - D * .4) }),
  truck: (t, D, s) => ({ px: s * (t / D - .5) * .055 * Math.min(D, 3.2), yaw: s * (t / D - .5) * .15 * Math.min(D, 3.2) }),
  arc: (t, D, s) => { const e = out(t, Math.min(1.5, D * .8)); return { yaw: s * (.5 * e - .012 * t), zoom: 1 - .17 * e, px: -s * .05 * e }; },
  orbit: (t, D, s) => ({ yaw: s * (t / D - .5) * .42 * Math.min(1.4, D / 2), zoom: 1 }),
  pull: (t, D) => { const e = out(t, Math.min(1.3, D * .85)); return { zoom: 1 + .5 * e, pitch: -.05 * e, creep: -.018 }; },
  crane: (t, D, s) => { const e = 1 - ss(clamp(t / Math.min(1.7, D * .9))); return { pitch: .3 * e, zoom: 1 - .12 * e, yaw: s * .2 * e, dy: -60 * e }; },
  rise: (t, D, s) => { const e = out(t, Math.min(1.1, D * .6)); return { py: .36 * e, zoom: 1 + .12 * e, yaw: s * .1 * e }; },
  drop: (t, D, s) => { const e = 1 - ss(clamp(t / Math.min(1.4, D * .9))); return { py: -.42 * e, pitch: -.1 * e, yaw: s * .1 * e }; },
  swoop: (t, D, s) => { const e = Math.pow(1 - clamp(t / Math.min(2.1, D * .92)), 2.4); return { yaw: s * (.85 * e - .01 * t), pitch: .2 * e, zoom: 1 - .3 * e, dy: -70 * e, px: -s * .06 * e }; },   // down and round into the scene
  whip: (t, D, s) => { const e = out(t, .34); return { sx: s * 1.05 * e, yaw: -s * .12 * e }; },
  crash: (t, D, s) => { const q = clamp(t / .42), b = 1 + 1.9 * Math.pow(q - 1, 3) + .9 * Math.pow(q - 1, 2); return { zoom: lerp(.58, 1, b), roll: s * .035 * (1 - b), creep: .03 }; },
  hero: (t, D, s) => ({ pitch: -.13, roll: s * .055, yaw: s * .02 * t, creep: .05 }),
  high: (t, D, s) => ({ pitch: .27, yaw: s * (.1 - .05 * t), roll: -s * .03 }),
  spin: (t, D, s) => ({ roll: s * .14 * (1 - t / D), zoom: 1, yaw: s * .12 * (t / D - .5), creep: .09 }) };
export function move(c, q, t, VW) { if (!q) return c; const D = Math.max(.2, q.t1 - q.t0), tt = clamp(t - q.t0, 0, D + .2), s = q.dir ?? 1, g = MOVES[q.m] ?? MOVES.push, v = g(tt, D, s), a = q.a ?? 1, r = v.creep ?? q.push ?? .04, creep = Math.exp(clamp(r * (tt - .35 * D), -.1, .2)), z = c.z * (q.k ?? 1) * (1 + ((v.zoom ?? 1) - 1) * a) * creep;
  const o = { ...c, z, z0: c.z * (q.k ?? 1), px: q.px ?? c.px, x: c.x + (q.dx ?? 0) + (v.px ?? 0) * a * VW / z, y: c.y + (q.dy ?? 0) + (v.dy ?? 0) * a + (v.py ?? 0) * a * 1080 / z, r: (c.r || 0) + (q.roll ?? 0) + (v.roll ?? 0) * a, yaw: (c.yaw ?? 0) + (q.yaw ?? 0) + (v.yaw ?? 0) * a, pitch: (c.pitch ?? 0) + (q.pitch ?? 0) + (v.pitch ?? 0) * a, sx: (v.sx ?? 0) * a, mb: 0 }; if (v.sx) { const p = g(Math.max(0, tt - 1 / 24), D, s); o.mb = ((p.sx ?? 0) - v.sx) * .8; if (tt < 1 / 24) o.mb = ((g(1 / 24, D, s).sx ?? 0) - v.sx) * .8; } return o; }
