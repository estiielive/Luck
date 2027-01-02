// Short ways to stage this film's shots.
import { shot, at3, on3, T, lerp, clamp, ss, vnoise, hash, seg, eo, a, w, e, use, screen, F, G, VW, V, cam, setFx, circle, poly, PAL, TAU } from '../stage.js';
import { val, EZ } from '../motion.js';
import { sandman, stop } from '../cast.js';
import { HILL } from '../places2.js';
export * from '../stage.js'; export * from '../motion.js'; export * from '../cast.js'; export { HILL };
// a camera that flies through keys: [[t, { x, y, z, yaw, pitch, r }, ease], …]; hand: how much it breathes
export function fly(K, o = {}) { const t = o.t ?? T.t, full = K.map(k => ({ x: 2000, y: 560, z: 1, yaw: 0, pitch: 0, r: 0, ...k[1] })), g = n => val(K.map((k, i) => [k[0], n === 'z' ? Math.log(full[i].z) : full[i][n], k[2]]), t), h = o.hand ?? 1, z = Math.exp(g('z')), q = (s, k) => (vnoise(T.abs * s + k) - .5) * h; return shot(g('x') + q(.7, 3) * 14 / z, z, { own: 1, y: g('y') + q(.8, 17) * 12 / z, yaw: g('yaw') + q(.5, 31) * .012, pitch: g('pitch') + q(.6, 47) * .008, r: g('r') + q(.45, 61) * .006, z0: o.z0, shake: o.shake, vz: o.vz }); }
// the Sandman somewhere in the 3D world: lurk(x, z). He belongs to the world layer, but keeps his colour when time stops if `own`
// behind: the bus (or any box) that hides him
export function lurk(X, Z, o = {}) { const Y = HILL(Z) + (o.up ?? 0), [x, y, k] = at3([X, Y, Z]); if (o.behind) { use(w); w.save(); const P = []; for (const i of [-400, 400]) for (const j of [60, 830]) for (const z of [-1150, 1160]) P.push(on3(o.behind, [i, j, z])); const q = new Path2D(); q.rect(-2e4, -2e4, 6e4, 6e4); q.addPath(poly(hull(P))); w.clip(q, 'evenodd'); } { use(w); w.save(); w.fillStyle = 'rgba(28,20,62,.42)'; const Sh = (o.S0 ?? 720) * k; w.filter = `blur(${(Sh * .012).toFixed(1)}px)`; w.fill(circle([x + Sh * .05, y + Sh * .008], Sh * .32, Sh * .045)); w.restore(); } const r = sandman({ x, y, floor: y, S: (o.S0 ?? 720) * k, on: 'w', noshadow: 1, ...o }); if (o.behind) w.restore(); return r; }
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
