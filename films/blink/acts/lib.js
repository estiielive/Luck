// Short ways to stage this film's shots.
import { act } from '../motion.js'; import { footY, setNow, curve, line, drawParts, FLAT, shot, at3, on3, T, lerp, clamp, ss, vnoise, hash, seg, eo, a, w, e, use, screen, F, G, VW, V, cam, setFx, circle, poly, PAL, TAU } from '../stage.js';
import { val, EZ } from '../motion.js';
import { sandman, stop } from '../cast.js';
import { HILL } from '../places2.js';
export * from '../stage.js'; export * from '../motion.js'; export * from '../cast.js'; export * from '../props.js'; export { HILL };
// look closer at a replayed shot, the way a video is enlarged: zoomTo({ P: [X, Y, Z], m: how many times, u: 0 … 1 }, draw)
let OV = null; export const zoomTo = (o, f) => { OV = o; f(); OV = null; if (setNow() && (o.u ?? 1) > .05) setNow().dof = 0; };
function magnify(c, o) { const u = o.u ?? 1, m = Math.exp(Math.log(o.m) * u); if (m < 1.001) return; const f0 = c.fov ?? lerp(50, 33, clamp(Math.log((c.z0 ?? c.z) / .84) / Math.log(2.6 / .84))), x0 = c.x, y0 = c.y, k = Math.min(1, (1 - 1 / m) / (1 - 1 / o.m)); c.fov = 2 * Math.atan(Math.tan(f0 * Math.PI / 360) / m) * 180 / Math.PI; c.z *= m; c.mb = 0; for (let i = 0; i < 4; i++) { const [x, y, s] = at3(o.P); c.x += (x - c.x) / s; c.y += (y - c.y) / s; c.px = c.x; } c.x = lerp(x0, c.x, k); c.y = lerp(y0, c.y, k); c.px = c.x; }
// a camera that flies through keys: [[t, { x, y, z, yaw, pitch, r }, ease], …]; hand: how much it breathes
export function fly(K, o = {}) { const t = o.t ?? T.t, full = K.map(k => ({ x: 2000, y: 560, z: 1, yaw: 0, pitch: 0, r: 0, fov: 0, ...k[1] })), g = (n, u = t) => val(K.map((k, i) => [k[0], n === 'z' ? Math.log(full[i].z) : full[i][n], k[2]]), u), h = o.hand ?? 1, z = Math.exp(g('z')), q = (s, k) => (vnoise(T.abs * s + k) - .5) * h;
  // fast moves smear: the blur is worked out from how far the picture slides in half a frame
  const d = 1 / 30, v = Math.abs((g('x') - g('x', t - d)) * z / VW) + .55 * Math.abs(g('yaw') - g('yaw', t - d)), mb = o.mb ?? (t > K[0][0] + d && v > .014 ? Math.min(.16, (v - .008) * .8) : 0);
  const c = shot(g('x') + q(.7, 3) * 14 / z, z, { own: 1, y: g('y') + q(.8, 17) * 12 / z, yaw: g('yaw') + q(.5, 31) * .012, pitch: g('pitch') + q(.6, 47) * .008, r: g('r') + q(.45, 61) * .006, z0: o.z0, shake: o.shake, vz: o.vz, mb, px: o.px, fov: full[0].fov ? g('fov') : undefined }); if (OV) magnify(c, OV); return c; }
// several takes in one shot, each with its own clock: cuts(T, [t1, t2], [f0, f1, f2])
export function cuts(T, at, fns) { let i = 0; while (i < at.length && T.t >= at[i]) i++; const s = i ? at[i - 1] : 0, d = (at[i] ?? T.d) - s, sv = { ...T }; T.t = sv.t - s; T.tt = Math.floor(T.t * 12) / 12; T.d = d; T.u = clamp(T.t / d); T.sub = s; T.L = sv.L.map(l => ({ ...l, t: l.t - s })); fns[i](T, T.t, d); Object.assign(T, sv); return i; }
// a clock that stands still for a few frames at the moment of a hit: warp(t, [[when, how long], …])
export const warp = (t, P) => { let o = t; for (const [a0, d] of P) o -= clamp(t - a0, 0, d); return o; };
// deeper in the room: size and floor line for a figure k times as tall as the front row
export const deep = (k, S = 560) => ({ S: S * k, y: footY(k), floor: footY(k) });
// the whip that leaves a shot and the whip that enters the next (add to x or yaw keys)
export const whipIn = (x, dir = 1, by = 900, d = .2) => [[0, { ...x, x: (x.x ?? 2000) - dir * by / (x.z ?? 1) }], [d, x, 'out']];
// wipe the last frames to a colour, or open from one
export const flash = (t, k = .8, c) => { if (t >= 0 && t < .5) setFx({ flash: k * Math.exp(-t * 11), ...(c ? { flashC: c } : {}) }); };
// the Sandman somewhere in the 3D world: lurk(x, z). He belongs to the world layer, but keeps his colour when time stops if `own`
// behind: the bus (or any box) that hides him
export function lurk(X, Z, o = {}) { const Y = (setNow()?.name === 'street' ? HILL(Z) : 0) + (o.up ?? 0), [x, y, k] = at3([X, Y, Z]); if (o.over) { use(w); w.save(); const [oz, oh] = o.over, p = at3([X - 1500, oh, oz]), q = at3([X + 1500, oh, oz]); w.beginPath(); w.moveTo(p[0], p[1]); w.lineTo(q[0], q[1]); w.lineTo(q[0], q[1] - 9000); w.lineTo(p[0], p[1] - 9000); w.clip(); } if (o.behind) { use(w); w.save(); const P = []; for (const i of [-400, 400]) for (const j of [60, 830]) for (const z of [-1150, 1160]) P.push(on3(o.behind, [i, j, z])); const q = new Path2D(); q.rect(-2e4, -2e4, 6e4, 6e4); q.addPath(poly(hull(P))); w.clip(q, 'evenodd'); } { use(w); w.save(); w.fillStyle = 'rgba(28,20,62,.42)'; const Sh = (o.S0 ?? 720) * k; w.filter = `blur(${(Sh * .012).toFixed(1)}px)`; w.fill(circle([x + Sh * .05, y + Sh * .008], Sh * .32, Sh * .045)); w.restore(); } const r = sandman({ x, y, floor: y, S: (o.S0 ?? 720) * k, on: 'w', noshadow: 1, ...o }); if (o.behind) w.restore(); if (o.over) w.restore(); return r; }
function hull(P) { const s = [...P].sort((p, q) => p[0] - q[0] || p[1] - q[1]), c = (o, p, q) => (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0]), h = L => { const r = []; for (const p of L) { while (r.length > 1 && c(r.at(-2), r.at(-1), p) <= 0) r.pop(); r.push(p); } r.pop(); return r; }; return [...h(s), ...h([...s].reverse())]; }
// pulling something heavy: a heave, a step, a heave. Returns x(t) and pose(t)
export function heave(x0, step = 30, per = .62) { const u = t => { const n = Math.floor(t / per), q = t / per - n; return [n, q]; }; return { x: t => { const [n, q] = u(Math.max(0, t)); return x0 + step * (n + ss(clamp(q / .45))); }, pose: t => { const [, q] = u(Math.max(0, t)); return q < .45 ? mixP('dragB', 'drag', EZ.out(q / .45)) : mixP('drag', 'dragB', ss((q - .45) / .55)); } }; }
import { mixPose, poseAt } from '../motion.js'; const mixP = (A, C, u) => mixPose(poseAt(A, 0), poseAt(C, 0), u);
// headlights and other lights fixed to a moving thing
export function lamps(q, pts, r, col, k) { use(e); for (const p of pts) { const [x, y, s] = on3(q, p); F.glow(e, x, y, r * s, col, k); } }
export const busLamps = (q, k = .8, r = 420) => lamps(q, [[-292, 220, 1160], [292, 220, 1160]], r, '#FFE9B0', k);
export const busAt = z => ({ x: 2000, y: HILL(z), z, rx: HILL(z) > 0 ? .149 : 0 });
// the other time: play a moment of another shot (used for rewinds and for Bix's videos)
export const clip = (fn, t) => { const s = { ...T }; Object.assign(T, { t, tt: Math.floor(t * 12) / 12 }); fn(T); Object.assign(T, s); };
export function tape(k = 1, o = {}) { const g = screen(a), f = Math.floor(T.t * 24); g.save(); g.globalAlpha = .5 * k; g.fillStyle = '#FFFFFF'; for (let i = 0; i < 4; i++) { const y = (hash(i * 3 + f) * 1180) - 50, h = 6 + 46 * hash(i + f * 1.7); g.globalAlpha = .2 * k; g.fillRect(-VW / 2, y, VW, h); g.globalAlpha = .5 * k; g.fillRect(-VW / 2, y + h, VW, 3); } g.globalAlpha = .13 * k; g.fillStyle = '#1B1630'; for (let y = 0; y < 1080; y += 9) g.fillRect(-VW / 2, y, VW, 3); g.restore(); }

// a small burst of dust: u 0 … 1
export function puff(x, y, u, r = 90, sd = 0, col = '#F0DCC8', g = a) { if (u <= 0 || u >= 1) return; use(g); g.save(); g.globalAlpha = .75 * (1 - u); g.fillStyle = col; for (let i = 0; i < 7; i++) { const s = i % 2 ? 1 : -1, v = hash(i + sd * 3.1), d = r * (.4 + 1.5 * v) * (1 - (1 - u) ** 3); g.fill(circle([x + s * d, y - r * .25 * v - r * .5 * u * v], r * (.28 + .24 * hash(i + 5)) * (.55 + .6 * u))); } g.restore(); }
// lying in the attic bed, under the blanket; up: 0 flat … 1 sitting
export function abed(id, o = {}) { const g = o.on === 'w' ? w : a, D = o.side ?? 1, [x, y, k] = at3(o.at ?? [2850, 258, -300]), S = (o.S ?? 560) * k, up = o.up ?? 0, fz = o.still !== undefined ? { hold: o.still } : {}, r = act(id, { pose: { as: 'lie', lh: [.02, -.1], rh: [.06, -.08], ...(up ? { lean: .2 * up, drop: 0 } : {}) }, noshadow: 1, ...o, ...fz, x: x + D * .1 * S * up, y: y + .36 * S, S, f: D, rot: D * lerp(1.5, .28, up), pivot: 'hip' }); use(g); const q = (u, v) => [x + D * u * S, y + v * S], br = .012 * Math.sin(T.abs * 2.1 + (o.seed ?? 0)); if (o.blanket !== 0) drawParts(g, [{ p: curve([q(-.52, .12), q(-.53, -.09), q(-.38, -.15), q(-.1, -.125 - br), q(.1, -.15 - br), q(lerp(.19, .1, up), -.12), q(lerp(.2, .12, up), .12)], true, .14), c: o.col ?? '#4AA8A6', s: o.colS ?? '#2E6E80', k: .05 * S, deco: d => { d.fillStyle = '#F4ECF8'; d.fill(poly([q(.09, -.3), q(.3, -.3), q(.3, .3), q(.1, .3)])); d.lineWidth = .006 * S; for (const u of [-.35, -.2, -.05]) line(d, [q(u, -.2), q(u - .03, .2)]); } }], .013 * S, .006 * S, FLAT); return r; }
// the back of a sign, a clock that is standing on something, a phone that shakes: see props.js
