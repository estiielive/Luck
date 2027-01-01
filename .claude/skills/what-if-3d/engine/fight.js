// Fight choreography. Everything is counted in FRAMES so the rules of the style can be enforced:
//   strike = 1-3 frames from wind-up to contact - hit reaction snaps in 1 frame - big hits freeze the whole world.
// const f = new Fight({ a:{x:-1.4}, b:{x:1.4} }); f.hit('a','cross',{ to:'head', power:2 }); f.launch(...); ... f.play(s, t)
import * as THREE from 'three';
import { clamp, lerp, ease, rng, ss } from './toon.js';
import { REST, POSES, FACES, blend } from './poses.js';
import { spark, trail, aura, streaks } from './fxsaga.js';
import { dust, debris, rim, crack, shockwave } from './props.js';

export const RULES = { fps: 24, strike: [1, 3], freeze: { 1: 1, 2: 4, 3: 12, 4: 20 }, impact: { 1: [], 2: [1], 3: [1, 2, 3], 4: [1, 2, 3, 1] }, minGapBig: 24 };

const G = { lcurl: 1, rcurl: 1, ley: -1, rey: -1, lex: .35, rex: .35, lez: -.1, rez: -.1, toe: .12 };
const K = o => ({ ...REST, ...G, ...o });
export const FP = {
  guard: t => K({ hipY: .74 + Math.sin(t * 9) * .012, lean: .17, twist: -.3, headYaw: .22, headPitch: -.08, lhx: -.05, lhy: .04 + Math.sin(t * 9 + 1) * .012, lhz: .38, rhx: -.1, rhy: .02, rhz: .25, lfz: .24, rfz: -.27, rfx: .16, rfp: .25, rfy: .02 }),
  dash: t => K({ hipY: .66, lean: .95, headPitch: -.75, lhx: .16, lhy: -.2, lhz: -.45, rhx: .16, rhy: -.2, rhz: -.45, lfz: .3, lfy: .2, rfz: -.62, rfy: .22, rfp: 1.1, y: .03 }),
  land: t => K({ hipY: .5, lean: .62, headPitch: -.55, handW: .0, lhx: -.02, lhy: -.52, lhz: .2, lcurl: .1, rhx: .3, rhy: .1, rhz: -.35, lfz: .34, lfx: .24, rfz: -.45, rfx: .26, rfp: .8, rfy: .03 }),
  // wind-ups
  wind_jab: K({ hipY: .72, lean: .12, twist: .15, lhx: -.02, lhy: .02, lhz: .2, rhx: -.08, rhy: .05, rhz: .26, lfz: .22, rfz: -.28, rfp: .25 }),
  wind_cross: K({ hipY: .68, hipZ: -.08, lean: .1, twist: -.95, headYaw: .75, lhx: -.05, lhy: .1, lhz: .42, rhx: .16, rhy: -.02, rhz: -.22, rey: -.3, rez: -1, lfz: .3, rfz: -.32, rfp: .4 }),
  wind_hook: K({ hipY: .66, lean: .16, twist: -1.15, side: -.15, headYaw: .85, lhx: -.04, lhy: .08, lhz: .36, rhx: .4, rhy: .02, rhz: -.12, rex: 1, rey: .1, rez: -.6, lfz: .28, rfz: -.3, rfp: .3 }),
  wind_upper: K({ hipY: .5, hipZ: -.06, lean: .55, twist: -.85, headYaw: .6, headPitch: -.4, lhx: -.04, lhy: .1, lhz: .34, rhx: .14, rhy: -.5, rhz: -.1, lfz: .26, rfz: -.3, rfx: .2, rfp: .5 }),
  wind_kick: K({ hipY: .74, lean: -.05, twist: -.5, headYaw: .4, lhx: .05, lhy: .1, lhz: .34, rhx: .12, rhy: -.05, rhz: .1, lfz: .12, rfz: -.08, rfy: .5, rfx: .12, rfp: .9, hipZ: -.02 }),
  wind_slam: K({ hipY: .84, y: .6, lean: -.35, headPitch: .05, lhx: -.1, lhy: .5, lhz: -.12, rhx: -.1, rhy: .5, rhz: -.12, ley: .2, rey: .2, lex: 1, rex: 1, lfz: -.12, lfy: .3, lfp: 1, rfz: -.25, rfy: .4, rfp: 1.2 }),
  wind_drop: K({ hipY: .7, y: .5, lean: .3, lfy: .5, lfz: .2, rfy: .5, rfz: .2, lhx: .3, lhy: .1, lhz: -.2, rhx: .3, rhy: .1, rhz: -.2, pitch: -.4 }),
  // contact poses (fists get `aim` so they land exactly on the target)
  jab: K({ hipY: .72, hipZ: .1, lean: .24, twist: -.8, headYaw: .6, lhx: -.05, lhy: .06, lhz: .6, rhx: -.08, rhy: .06, rhz: .22, lfz: .42, rfz: -.36, rfp: .5, aimL: 1, fistL: 1.35 }),
  cross: K({ hipY: .7, hipZ: .2, lean: .36, twist: .95, headYaw: -.6, headPitch: -.2, rhx: -.05, rhy: .06, rhz: .6, lhx: .1, lhy: -.12, lhz: .02, lez: -1, lfz: .46, rfz: -.46, rfp: .75, rfy: .04, aimR: 1, fistR: 1.5 }),
  hook: K({ hipY: .68, hipZ: .14, lean: .26, twist: 1.25, side: .12, headYaw: -.7, rhx: -.25, rhy: .06, rhz: .45, rex: 1, rey: .15, rez: 0, lhx: .05, lhy: -.05, lhz: .1, lfz: .4, rfz: -.4, rfp: .7, aimR: 1, fistR: 1.5 }),
  upper: K({ hipY: .9, y: .16, hipZ: .12, lean: -.22, twist: .8, headPitch: -.35, headYaw: -.3, rhx: -.08, rhy: .5, rhz: .3, lhx: .14, lhy: -.3, lhz: -.1, lfz: .16, lfp: .6, rfz: -.24, rfy: .06, rfp: 1, aimR: 1, fistR: 1.55 }),
  kick: K({ hipY: .82, hipZ: -.02, lean: -.42, hipPitch: -.3, side: .3, twist: -.5, headYaw: .4, headPitch: .25, lhx: .16, lhy: -.1, lhz: .3, rhx: .3, rhy: -.2, rhz: -.3, lfz: 0, lfp: .3, rfx: 0, rfy: .8, rfz: .74, rfp: -.6, aimRF: 1, footR: 1.35 }),
  slam: K({ hipY: .6, y: .1, hipZ: .1, lean: .95, headPitch: -.5, lhx: -.14, lhy: -.2, lhz: .54, rhx: -.14, rhy: -.2, rhz: .54, lfz: .2, rfz: -.42, rfp: .8, aimL: 1, aimR: 1, fistR: 1.4, fistL: 1.4 }),
  drop: K({ hipY: .8, y: .45, pitch: -1.05, lean: -.1, lfz: .16, lfy: .03, rfz: .1, rfy: 0, lfp: -.5, rfp: -.5, lhx: .4, lhy: .25, lhz: -.05, rhx: .4, rhy: .25, rhz: -.05, aimRF: 1, aimLF: 1, footR: 1.3 }),
  // reactions
  r_head: K({ hipY: .74, hipZ: -.12, lean: -.45, twist: .55, headPitch: -.55, headYaw: .55, headRoll: -.3, lhx: .28, lhy: -.05, lhz: .18, rhx: .32, rhy: -.18, rhz: .05, lcurl: .4, rcurl: .4, lfz: .3, lfy: .06, lfp: -.4, rfz: -.3 }),
  r_gut: K({ hipY: .72, hipZ: -.34, lean: 1.0, headPitch: .25, lhx: .1, lhy: -.12, lhz: .52, rhx: .1, rhy: -.16, rhz: .5, lcurl: .3, rcurl: .3, lfz: .22, rfz: .1, lfp: .5, rfp: .5, lfy: .06, rfy: .06 }),
  r_up: K({ hipY: .86, lean: -.5, headPitch: -.75, lhx: .34, lhy: .1, lhz: .1, rhx: .34, rhy: 0, rhz: .12, lcurl: .3, rcurl: .3, lfz: .1, lfp: .9, rfz: .16, rfy: .06, rfp: .9 }),
  fly: K({ hipY: .8, pitch: -.95, lean: .5, headPitch: .2, lhx: .12, lhy: .05, lhz: .56, rhx: .16, rhy: -.02, rhz: .55, lcurl: .25, rcurl: .25, lfz: .4, lfy: .2, rfz: .5, rfy: .1, lfp: .5, rfp: .5 }),
  block: K({ hipY: .66, hipZ: -.08, lean: .14, headPitch: .12, lhx: -.2, lhy: .16, lhz: .3, rhx: -.2, rhy: .08, rhz: .33, lfz: .28, rfz: -.34, rfp: .2 }),
  r_block: K({ hipY: .62, hipZ: -.22, lean: .2, headPitch: .2, lhx: -.2, lhy: .14, lhz: .22, rhx: -.2, rhy: .06, rhz: .24, lfz: .34, rfz: -.42, rfp: .3 }),
  duck: K({ hipY: .44, hipZ: -.05, lean: .75, side: .3, headPitch: -.5, lhx: -.05, lhy: .1, lhz: .3, rhx: -.08, rhy: .08, rhz: .25, lfz: .28, lfx: .2, rfz: -.3, rfx: .22, rfp: .5 }),
  sway: K({ hipY: .7, hipZ: -.18, lean: -.55, twist: -.3, headPitch: .3, lhx: .05, lhy: 0, lhz: .3, rhx: 0, rhy: 0, rhz: .22, lfz: .34, rfz: -.22 }),
  open: K({ hipY: .8, lean: .02, lhx: .32, lhy: -.36, lhz: .22, rhx: .32, rhy: -.36, rhz: .22, lcurl: .05, rcurl: .05, lroll: 1, rroll: 1 }),
  charge: t => K({ hipY: .64 + Math.sin(t * 60) * .004, lean: .1, lhx: .22, lhy: -.34, lhz: -.02, rhx: .22, rhy: -.34, rhz: -.02, lex: 1, rex: 1, lfx: .26, rfx: .26, headPitch: -.12 }),
  beam: t => K({ hipY: .62 + Math.sin(t * 50) * .005, lean: .3, hipZ: .05, headPitch: -.22, lhx: -.17, lhy: -.02, lhz: .55, rhx: -.17, rhy: -.06, rhz: .55, lcurl: .05, rcurl: .05, lfz: .4, rfz: -.5, rfp: .5, lex: 1, rex: 1 }),
};
Object.assign(POSES, Object.fromEntries(Object.entries(FP).map(([k, v]) => [k, typeof v === 'function' ? v : () => v])));
Object.assign(REST, { aimL: 0, aimR: 0, aimLF: 0, aimRF: 0, fistL: 1, fistR: 1, footL: 1, footR: 1, glow: 0 });
for (const p of Object.values(FP)) if (typeof p !== 'function') for (const k in REST) if (!(k in p)) p[k] = REST[k];

const MOVE = { // limb, reach in body heights, default reaction, wind-up frames, strike frames
  jab: { w: 'wind_jab', l: 'L', reach: .6, r: 'r_head', wind: 3, strike: 1 }, cross: { w: 'wind_cross', l: 'R', reach: .66, r: 'r_head', wind: 5, strike: 2 }, hook: { w: 'wind_hook', l: 'R', reach: .5, r: 'r_head', wind: 5, strike: 2 },
  upper: { w: 'wind_upper', l: 'R', reach: .42, r: 'r_up', wind: 6, strike: 2 }, kick: { w: 'wind_kick', l: 'RF', reach: .78, r: 'r_head', wind: 5, strike: 2 }, spin: { p: 'kick', w: 'wind_kick', l: 'RF', reach: .78, r: 'r_head', wind: 8, strike: 2, spin: 1 },
  slam: { w: 'wind_slam', l: 'R', reach: .46, r: 'r_gut', wind: 8, strike: 2 }, drop: { w: 'wind_drop', l: 'RF', reach: .8, r: 'r_gut', wind: 6, strike: 2 },
};
const E = { strike: u => u * u, snap: u => 1 - (1 - u) ** 4, io: ease.io, out: ease.out, lin: u => u, in: ease.in, soft: u => u * u * (3 - 2 * u) };
const FPS = RULES.fps;

export class Fight {
  constructor({ a = {}, b = {}, face = {}, ground = 'dust', colorA = '#6fd8ff', colorB = '#ff3b4a', heightA = 1, heightB = 1, seed = 1, trails = true } = {}) {
    this.H = { a: heightA, b: heightB }; this.col = { a: colorA, b: colorB }; this.tr = { a: [], b: [] }; this.ev = []; this.f = 0; this.seed = seed; this.face = { a: 'angry', b: 'angry', ...face }; this.trails = trails; this.marks = {};
    this.key('a', 0, 'guard', { x: -1.4, z: 0, ...a }); this.key('b', 0, 'guard', { x: 1.4, z: 0, ...b }); this.expr = { a: [], b: [] };
  }
  other(w) { return w === 'a' ? 'b' : 'a'; }
  key(w, f, pose, o = {}, e = 'io') { const T = this.tr[w], last = T[T.length - 1], q = last?.o || {}; T.push({ f, pose, o: { x: q.x ?? 0, z: q.z ?? 0, y: 0, yaw: q.yaw, spin: q.spin || 0, ...o }, e }); return this; }
  // state of a fighter at frame f
  eval(w, f) { const T = this.tr[w]; let i = 0; while (i < T.length - 1 && T[i + 1].f <= f) i++; const val = k => { const t = f / FPS, p = typeof k.pose === 'string' ? POSES[k.pose](t) : k.pose, o = { ...k.o }; o.auto = o.yaw === undefined ? 1 : 0; o.yaw = o.yaw || 0; o.y = (o.y || 0) + (typeof k.pose === 'string' ? p.y || 0 : 0); return { ...p, ...o }; }; const A = T[i], B = T[i + 1]; if (!B) return val(A); return blend(val(A), val(B), E[B.e](clamp((f - A.f) / Math.max(1e-6, B.f - A.f)))); }
  cut(w, f) { const s = this.eval(w, f), T = this.tr[w]; while (T.length > 1 && T[T.length - 1].f >= f) T.pop(); const { x, y, z, yaw: yw, auto, spin, ...p } = s, yaw = auto > .5 ? undefined : yw; T.push({ f, pose: { ...p, y: 0 }, o: { x, y, z, yaw, spin }, e: T.length ? 'io' : 'io' }); return s; }
  dir(w, f = this.f) { const A = this.eval(w, f), B = this.eval(this.other(w), f), d = new THREE.Vector2(B.x - A.x, B.z - A.z); return d.lengthSq() < 1e-6 ? d.set(1, 0) : d.normalize(); }
  wait(n) { this.f += n; return this; }
  mark(n) { this.marks[n] = this.f; return this; }
  look(w, face, at = this.f) { this.expr[w].push([at, face]); return this; }
  // move someone: f.go('a', { x:-1 }, 8, 'dash')
  go(w, to, n = 8, pose = 'dash', end = 'guard', e = 'io') { this.cut(w, this.f); const k = Math.max(2, Math.round(n * .55)), s = this.eval(w, this.f), m = { x: lerp(s.x, to.x ?? s.x, .6), z: lerp(s.z, to.z ?? s.z, .6), y: (to.arc || 0), spin: s.spin }; this.key(w, this.f + k, pose, m, 'soft'); this.key(w, this.f + n, end, { x: to.x ?? s.x, z: to.z ?? s.z, y: 0, spin: s.spin + (to.spin || 0) }, 'out'); if (n <= 10) this.ev.push({ t: 'dash', w, f: this.f }); this.f += n; return this; }
  pose(w, pose, n = 6, o = {}, e = 'io') { this.cut(w, this.f); this.key(w, this.f + n, pose, o, e); return this; }
  // The core: wind-up -> 1-3 frame strike -> contact (freeze) -> follow through, straight into whatever is next
  hit(w, move, o = {}) {
    const M = MOVE[move], v = this.other(w), power = o.power ?? 1, wind = o.wind ?? M.wind, strike = o.strike ?? M.strike, T0 = this.f, Tc = T0 + wind + strike; if (strike < 1 || strike > 3) throw new Error(`Strike must take 1-3 frames (got ${strike})`);
    const to = o.to || (move === 'slam' ? 'head' : M.r === 'r_gut' ? 'gut' : 'head'), outcome = o.outcome || 'hit'; this.cut(w, T0); const D = this.dir(w, T0), V = this.eval(v, Tc), S = this.eval(w, T0), Ha = this.H[w], Hb = this.H[v], rad = (to === 'head' ? .2 : .1) * Hb, reach = M.reach * Ha + rad + (o.gap || 0);
    const vy = (V.y || 0) + (to === 'head' ? 1.58 : 1.12) * Hb, sh = (M.l.length > 1 ? .95 : 1.28) * Ha, up = Math.max(0, vy - sh - .22 * Ha) + (o.air || 0), cx = V.x - D.x * reach, cz = V.z - D.y * reach, back = o.back ?? .22;
    const spin = S.spin + (M.spin || o.spin ? Math.PI * 2 : 0);
    this.key(w, T0 + wind, M.w, { x: lerp(S.x, cx, .55) - D.x * back * .5, z: lerp(S.z, cz, .55) - D.y * back * .5, y: up * .75, spin: lerp(S.spin, spin, .72) }, 'soft');
    this.key(w, Tc, M.p || move, { x: cx, z: cz, y: up, spin }, 'strike');
    const e = { t: 'hit', w, v, move, f: Tc, from: T0 + wind, power, to, limb: M.l, outcome, D: [D.x, D.y], strike, freeze: outcome === 'miss' ? 0 : o.freeze ?? RULES.freeze[power], impact: outcome === 'miss' ? [] : o.impact ?? RULES.impact[power], big: power >= 3 }; this.ev.push(e);
    const fol = { ...POSES[M.p || move](0) }; fol.lean += .12; fol.twist *= 1.12; fol.aimL = fol.aimR = fol.aimLF = fol.aimRF = 0; fol.fistR = fol.fistL = fol.footR = 1; this.key(w, Tc + 3, fol, { x: cx + D.x * .16, z: cz + D.y * .16, y: up * .85, spin }, 'out');
    const rec = o.recover ?? 9; this.key(w, Tc + 3 + rec, 'guard', { x: cx - D.x * .1, z: cz - D.y * .1, y: 0, spin }, 'io');
    // the other fighter
    if (outcome === 'miss') { this.cut(v, Tc - strike - 2); this.key(v, Tc - 1, o.dodge || 'sway', { x: V.x + D.x * .2, z: V.z + D.y * .2 }, 'snap'); this.key(v, Tc + 9, 'guard', { x: V.x + D.x * .2, z: V.z + D.y * .2 }, 'io'); }
    else if (outcome === 'block') { this.cut(v, Tc - 4); this.key(v, Tc - 1, 'block', { x: V.x, z: V.z }, 'snap'); this.key(v, Tc, 'block', { x: V.x, z: V.z }, 'lin'); const p = o.push ?? .18 * power; this.key(v, Tc + 1, 'r_block', { x: V.x + D.x * p * .5, z: V.z + D.y * p * .5 }, 'lin'); this.key(v, Tc + 6, 'r_block', { x: V.x + D.x * p, z: V.z + D.y * p }, 'out'); this.key(v, Tc + 14, 'guard', { x: V.x + D.x * p, z: V.z + D.y * p }, 'io'); }
    else {
      this.cut(v, Tc); const p = o.push ?? [0, .16, .4, .8, 1][power], R = o.react || (to === 'gut' ? 'r_gut' : M.r); const tw = (this.ev.length % 2 ? 1 : -1); const rp = { ...POSES[R](0) }; if (R === 'r_head') { rp.twist *= tw; rp.headYaw *= tw; rp.headRoll *= tw; }
      this.key(v, Tc + 1, rp, { x: V.x + D.x * p * .3, z: V.z + D.y * p * .3, y: V.y || 0 }, 'lin');
      if (o.launch) { const L = { d: 3, h: .9, n: 14, end: 'land', slide: .6, ...o.launch }, n = L.n; this.key(v, Tc + 3, 'fly', { x: V.x + D.x * L.d * .22, z: V.z + D.y * L.d * .22, y: L.h * .55 }, 'lin'); this.key(v, Tc + Math.round(n * .5), { ...FP.fly, pitch: FP.fly.pitch - (L.flip ? 2.2 : .25) }, { x: V.x + D.x * L.d * .58, z: V.z + D.y * L.d * .58, y: L.h }, 'out'); const X = { x: V.x + D.x * L.d, z: V.z + D.y * L.d }; this.key(v, Tc + n, L.end === 'land' ? 'land' : { ...POSES.lie(0), y: 0, ...(L.flip ? {} : {}) }, { ...X, y: 0 }, 'in'); this.key(v, Tc + n + 9, L.end === 'land' ? 'land' : { ...POSES.lie(0), y: 0 }, { x: X.x + D.x * L.slide, z: X.z + D.y * L.slide }, 'out'); this.ev.push({ t: 'land', w: v, f: Tc + n, power: L.crater ? 3 : 2, crater: L.crater, D: [D.x, D.y], down: L.end !== 'land' }); if (L.end === 'land') this.key(v, Tc + n + 17, 'guard', { x: X.x + D.x * L.slide, z: X.z + D.y * L.slide }, 'io'); e.end = Tc + n + 9; }
      else { this.key(v, Tc + 4, rp, { x: V.x + D.x * p, z: V.z + D.y * p, y: 0 }, 'out'); this.key(v, Tc + 13, 'guard', { x: V.x + D.x * p, z: V.z + D.y * p, y: 0 }, 'io'); }
    }
    this.f = Tc + (o.then ?? (power >= 3 ? 10 : 3)); if (o.name) this.marks[o.name] = Tc; return this;
  }
  // many small blows, each landing in one frame
  flurry(w, n, o = {}) { for (let i = 0; i < n; i++) this.hit(w, i % 2 ? 'cross' : 'jab', { wind: 2, strike: 1, power: 1, to: i % 3 === 1 ? 'gut' : 'head', push: .1, back: .05, then: 0, freeze: 1, ...o }); return this; }
  // ---- playback. Real time -> action time: the freezes stop everything, camera and effects included
  get stops() { return this._st ||= this.ev.filter(e => e.freeze).sort((a, b) => a.f - b.f); }
  time(t) { const F = Math.round(t * FPS * 1000) / 1000; let off = 0; for (const e of this.stops) { const c = e.f + off; if (F < c) break; if (F < c + e.freeze) return { f: e.f, frozen: e, k: F - c }; off += e.freeze; } return { f: F - off, frozen: null, k: 0 }; }
  real(f) { let r = f; for (const e of this.stops) if (e.f < f) r += e.freeze; return r / FPS; } // seconds in the shot for an action frame
  at(mark, d = 0) { return this.real(this.marks[mark] + d); }
  dur(tail = 10) { return (this.real(this.f) * FPS + tail) / FPS; }
  sfx() { // sound for every event, already at the right moment
    const o = []; for (const e of this.ev) { const r = this.real(e.f); if (e.t === 'dash') o.push([r, 'dash', .55]); else if (e.t === 'land') o.push([r, e.crater ? 'crash' : 'land', e.crater ? 1.1 : .7], [r + .03, 'debris', e.crater ? .7 : .25]); else { o.push([Math.max(0, this.real(e.from) - .02), e.limb.length > 1 ? 'kickwhoosh' : 'punchwhoosh', .4 + e.power * .12]); if (e.outcome === 'block') o.push([r, 'block', .5 + e.power * .15]); else if (e.outcome === 'hit') { o.push([r, ['', 'hit1', 'hit2', 'hit3', 'hit4'][e.power], [0, .6, .85, 1, 1.1][e.power]]); if (e.big) o.push([r + (e.freeze - 1) / FPS, 'release', .9 + (e.power - 3) * .2]); } } } return o; }
  check() { const bad = [], big = this.stops.filter(e => e.big); for (const e of this.ev) if (e.t === 'hit' && (e.strike < 1 || e.strike > 3)) bad.push('strike length'); for (const e of big) if (e.freeze < 8) bad.push(`big hit at ${e.f} freezes only ${e.freeze} frames`); for (let i = 1; i < big.length; i++) if (this.real(big[i].f) - this.real(big[i - 1].f) < 1) bad.push(`big hits at ${big[i - 1].f} and ${big[i].f} are under 1s apart (flash safety)`); return bad; }

  setup(s, A, B) {
    const L = this.ev.filter(e => e.crater); L.forEach((e, i) => e.slot = i + 1);
    this.s = s; this.R = { a: A, b: B }; this.H = { a: A.cfg.height, b: B.cfg.height }; let i = 0; this.fx = []; const add = o => { s.actors.add(o); return o; }; this.sp = { a: this.col.a, b: this.col.b };
    for (const e of this.ev) { i++; const sd = this.seed * 31 + i; if (e.t === 'hit' && e.outcome !== 'miss') { const c = e.outcome === 'block' ? '#ffffff' : this.col[e.w]; e.spark = add(spark({ r: [0, .27, .46, .85, 1.1][e.power], color: c, seed: sd, spikes: 7 + e.power * 2 })); if (e.power >= 3) { e.deb = add(debris({ n: 10, speed: 4.5, size: .07, seed: sd, h: 1 })); e.wave = add(shockwave({ r: 5 + e.power, life: .5 })); } } if (e.t === 'land') { e.dust = add(dust({ n: e.crater ? 16 : 10, r: e.crater ? 2.4 : 1.2, size: e.crater ? .34 : .2, up: .25, seed: sd })); if (e.crater) { e.deb = add(debris({ n: 20, speed: 5.5, size: .13, seed: sd })); e.rim = add(rim({ r: 1.25, n: 20, seed: sd })); e.crack = add(crack({ r: 3.2, inner: 1.3, arms: 9, seed: sd })); e.wave = add(shockwave({ r: 6 })); } } if (e.t === 'dash') e.dust = add(dust({ n: 7, r: .7, size: .14, life: .7, up: .15, seed: sd })); }
    if (this.trails) this.tl = { a: add(trail(this.col.a)), b: add(trail(this.col.b)) }; return this;
  }
  place(w, f, lite) { // pose one rig at an action frame
    const R = this.R[w], p = this.eval(w, f), D = this.dir(w, f), T = this.expr[w].filter(e => e[0] <= f).pop(), face = FACES[T ? T[1] : this.face[w]] || {}; p.yaw = (p.auto > .5 ? Math.atan2(D.x, D.y) : p.yaw) + (p.spin || 0); const ev = this.ev.find(e => e.t === 'hit' && e.w === w && f >= e.from && f <= e.f + 3); if (ev?.point) R.aim = ev.point; else p.aimL = p.aimR = p.aimLF = p.aimRF = 0;
    const hurt = this.ev.find(e => e.t === 'hit' && e.v === w && e.outcome === 'hit' && f >= e.f + .5 && f < e.f + (e.end ? e.end - e.f : 9)); const { x, y, z, ...q } = p; R.lite = lite; R.pose({ ...q, ...face, ...(hurt ? { open: .1, browT: -.5, mouth: .75, teeth: 1, wide: .7, smile: -.3, sweat: 0 } : ev && f >= ev.from ? { teeth: 1, mouth: .5, wide: .8, browT: 1, open: 1 } : {}), x, y, z, glow: face.glow ?? this.glow?.[w] ?? 0 }, f / FPS); R.lite = false; return R;
  }
  play(s, t) {
    const q = this.time(t), f = q.f; this.now = q; s.ft = f / FPS;
    for (const e of this.ev) if (e.t === 'hit' && !e.point) { // where does the blow land? measured on the real body
      const R = this.place(e.v, e.f, true), H = this.H[e.v]; R.group.updateMatrixWorld(true); const c = e.to === 'head' ? R.head.localToWorld(new THREE.Vector3(0, R.R * .8, 0)) : R.chest.localToWorld(new THREE.Vector3(0, .22, 0)); const r = e.outcome === 'miss' ? -.1 : (e.to === 'head' ? R.R * .92 : .12) * H + .06; e.point = c.add(new THREE.Vector3(-e.D[0] * r, 0, -e.D[1] * r)); }
    for (const w of ['a', 'b']) { // motion trails sampled from the actual path of the fist or foot
      if (!this.tl) break; const e = this.ev.find(e => e.t === 'hit' && e.w === w && f >= e.from - 1 && f <= e.f + 2.5); if (e) { const pts = []; for (let k = 0; k < 9; k++) { const g = f - k * .42; if (g < e.from - 3) break; const R = this.place(w, g, true); R.group.updateMatrixWorld(true); pts.push((e.limb === 'L' ? R.hands[0] : e.limb === 'R' ? R.hands[1] : R.feet[1]).getWorldPosition(new THREE.Vector3())); } this.tl[w].set(pts, (e.limb.length > 1 ? .15 : .11) * this.H[w] * (1 + e.power * .12), clamp((e.f + 2.5 - f) / 2.5) * (q.frozen === e ? clamp(1 - (q.k - 2) / 8) : 1)); } else this.tl[w].set([]); }
    this.place('a', f); this.place('b', f);
    for (const e of this.ev) { const d = (f - e.f) / FPS, D = d + (q.frozen === e ? .02 : 0); if (e.spark) { e.spark.position.copy(e.point); e.spark.at(q.frozen === e ? .035 : d <= 0 ? -1 : d + .035, q.frozen === e && e.big ? lerp(.8, .2, ease.out(clamp((q.k - 2) / 5))) : 1); } const base = e.t === 'hit' ? new THREE.Vector3(e.point.x, 0, e.point.z) : e.t === 'land' || e.t === 'dash' ? (e.base ||= (k => new THREE.Vector3(k.x, 0, k.z))(this.eval(e.w, e.f))) : null; for (const k of ['deb', 'wave', 'dust', 'rim', 'crack']) if (e[k]) { e[k].position.copy(base); e[k].at(d > 0 ? d : -1); } if (e.crater) { const k = ease.out(clamp(d / .12)); if (d > 0) s.world.dent(base.x, base.z, 1.3, .34 * k, e.slot ??= this._sl = (this._sl || 0) + 1); }
      if (d > 0 && d < .7) { const P = e.t === 'hit' ? (e.outcome === 'miss' ? 0 : [0, .12, .4, 1.2, 1.7][e.power]) : e.t === 'land' ? (e.crater ? 1.1 : .35) : .05; s.shake += P * .16 * Math.exp(-d * 7); if (e.big && d < .2) { s.fx.zoom = Math.max(s.fx.zoom || 0, .1 * (1 - d / .2)); s.fx.ctrP = e.point; } if (P > .3) s.fx.ca = Math.max(s.fx.ca || 0, .006 * P * Math.exp(-d * 9)); } }
    if (q.frozen) { const e = q.frozen, m = e.impact[Math.floor(q.k) - (e.big ? 1 : 0)]; if (m && !(e.big && q.k < 1)) s.impact(m, e.point); else if (e.big && q.k >= 1) { s.ov.burst = { p: e.point, k: 1, seed: e.f, color: this.col[e.w] }; s.fx.ca = .004; } s.frozen = true; }
    return q;
  }
  // ---- cameras read the action clock, so a freeze stops them too
  mid(f = this.now.f, k = 6) { const v = new THREE.Vector3(); let n = 0; for (let i = -k; i <= k; i += 3) { const A = this.eval('a', Math.max(0, f + i)), B = this.eval('b', Math.max(0, f + i)); v.x += (A.x + B.x) / 2; v.z += (A.z + B.z) / 2; v.y += (A.y + B.y) / 2; n++; } return v.divideScalar(n); }
  sep(f = this.now.f) { let m = 0; for (let i = -6; i <= 6; i += 3) { const A = this.eval('a', Math.max(0, f + i)), B = this.eval('b', Math.max(0, f + i)); m += Math.hypot(A.x - B.x, A.z - B.z) / 5; } return m; }
  pos(w, f = this.now.f, k = 4) { const v = new THREE.Vector3(); let n = 0; for (let i = -k; i <= k; i += 2) { const A = this.eval(w, Math.max(0, f + i)); v.add(new THREE.Vector3(A.x, A.y, A.z)); n++; } return v.divideScalar(n); }
}
// Fight cameras: cuts(f, [[0,'side',{}], ['mark'|frame, 'low', {...}], ...])
export const FCAM = {
  side: (f, o) => { const m = f.mid(), d = (o.d || 3.6) + Math.max(0, f.sep() - 1.4) * .75, a = (o.ax || 0) + (o.a || 0) + (o.da || 0) * o.u; return { pos: [m.x + Math.sin(a) * d, (o.h || 1.05) + m.y * .5, m.z + Math.cos(a) * d], look: [m.x, (o.ly || 1.0) + m.y * .75, m.z], fov: o.fov || 40, roll: o.roll || 0 }; },
  low: (f, o) => { const m = f.mid(), d = (o.d || 3) + Math.max(0, f.sep() - 1.4) * .7, a = (o.ax || 0) + (o.a ?? .5) + (o.da || 0) * o.u; return { pos: [m.x + Math.sin(a) * d, o.h || .28, m.z + Math.cos(a) * d], look: [m.x, (o.ly || 1.12) + m.y * .85, m.z], fov: o.fov || 50, roll: o.roll ?? .06 }; },
  over: (f, o) => { const w = o.w || 'a', A = f.pos(w), B = f.pos(f.other(w)), d = B.clone().sub(A).setY(0).normalize(), s = new THREE.Vector3(-d.z, 0, d.x).multiplyScalar((o.s ?? .95) * Math.max(1, f.H[w] * 1.15)), p = A.clone().addScaledVector(d, -(o.d || 1.7)).add(s); return { pos: [p.x, (o.h || 1.45) * f.H[w] + A.y * .6, p.z], look: [B.x, (o.ly || 1.15) * f.H[f.other(w)] + B.y * .7, B.z], fov: o.fov || 42, roll: o.roll || 0 }; },
  face: (f, o) => { const w = o.w || 'a', A = f.pos(w), B = f.pos(f.other(w)), d = B.clone().sub(A).setY(0).normalize(), a = o.a ?? .5, q = new THREE.Vector3(d.x * Math.cos(a) - d.z * Math.sin(a), 0, d.x * Math.sin(a) + d.z * Math.cos(a)), H = f.H[w], p = A.clone().addScaledVector(q, (o.d || 1.35) * H - (o.push || 0) * o.u); return { pos: [p.x, (o.h || 1.4) * H + A.y, p.z], look: [A.x, (o.ly || 1.5) * H + A.y, A.z], fov: o.fov || 38, roll: o.roll || 0 }; },
  top: (f, o) => { const m = f.mid(); return { pos: [m.x + (o.x || .4), o.h || 5, m.z + (o.z || 1.6)], look: [m.x, .4, m.z], fov: o.fov || 42, roll: o.roll || 0, focus: [m.x, 0, m.z] }; },
  track: (f, o) => { const w = o.w || 'b', A = f.pos(w, undefined, 3), a = (o.a || 0) + (o.da || 0) * o.u; return { pos: [A.x + Math.sin(a) * (o.d || 3), o.h || .8 + A.y * .4, A.z + Math.cos(a) * (o.d || 3)], look: [A.x, .7 * f.H[w] + A.y * .9, A.z], fov: o.fov || 42, roll: o.roll || 0 }; },
};
export const cuts = (get, list) => (t, p, s) => { const f = typeof get === 'function' ? get(s) : get, T = list.map(([a]) => typeof a === 'string' ? f.at(a.split('+')[0], +(a.split('+')[1] || 0)) : f.real(a)); let i = 0; while (i < list.length - 1 && t >= T[i + 1] - 1e-4) i++; const end = T[i + 1] ?? s.dur, a0 = f.time(T[i]).f, a1 = f.time(end - .01).f, u = clamp((f.now.f - a0) / Math.max(1, a1 - a0)), [, k, o = {}] = list[i]; const am = clamp((a0 + a1) / 2, a0, a0 + 14), dA = f.eval('a', am), dB = f.eval('b', am); let nx = -(dB.z - dA.z), nz = dB.x - dA.x; if (nz < 0 || (Math.abs(nz) < .15 && nx < 0)) { nx = -nx; nz = -nz; } o.ax = clamp(Math.atan2(nx, nz), -1.1, 1.1); const c = typeof k === 'function' ? k(f, { ...o, u }) : FCAM[k](f, { ...o, u, ...(o.fz && f.now.frozen ? { a: (o.a || 0) + o.fz * f.now.k, d: (o.d || 3) - (o.fd || 0) * f.now.k } : {}) }); return { drift: .008, ...c }; };
