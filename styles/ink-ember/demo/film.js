// "Three Seconds": the demo film of Ink & Ember. 38.5 s, 24 fps. Characters and magic move on twos, camera and light on ones.
// ?short=1 (with --size 1080x1920) renders the vertical teaser: the same shots, re-framed, cut before the reveal.
import { clamp, lerp, seg, ss, eio, eo, ei, back, hash, vnoise, track, TAU } from '/core/lib.js';
import { PAL, HERO, MAGE, LIGHT, drawHero, drawMage, heroParts, mageParts, maskPath, maskFace, walk, poly, curve, circle, line, cel, add, rotv, drawParts } from './rig.js';
import { buildSets, clockHands, TOWER, TOWER_B, HOR, P3 } from './sets.js';
import { makePost } from './post.js';
import * as F from './fx.js';
const Q = new URLSearchParams(location.search), SHORT = Q.has('short');
const W = innerWidth, H = innerHeight, B = H / 1080, VW = W / B, V = W < H;          // VW: visible width in 1080-units
const cv = document.getElementById('c'); cv.width = W; cv.height = H;
const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c.getContext('2d'); };
const w = mk(W, H), a = mk(W, H), b = mk(W >> 2, H >> 2), e = mk(W >> 1, H >> 1);     // painted world · what is alive · blurred world · glow
const S = buildSets(), post = makePost(cv); const tmp = mk(W, H); let cam = { x: 960, y: 540, z: 1 }, fx = {};
const T2 = t => Math.floor(t * 12 + 1e-6) / 12;                                        // on twos
const shake = (t, k) => [(vnoise(t * 17) - .5) * 2 * k, (vnoise(t * 19 + 40) - .5) * 2 * k];
// one world → screen function: f is the layer's depth factor (1 = where the characters stand)
function tr(f, c = cam) { const z = 1 + (c.z - 1) * f; return [z * B, W / 2 - (960 + (c.x - 960) * f) * z * B, H / 2 - (540 + (c.y - 540) * f) * z * B]; }
export const project = (x, y, f = 1) => { const [s, tx, ty] = tr(f); return [x * s + tx, y * s + ty]; };
function use(g, f = 1) { const [s, tx, ty] = tr(f), k = g === e ? .5 : 1, r = cam.r || 0; g.setTransform(k, 0, 0, k, 0, 0); if (r) { g.translate(W / 2, H / 2); g.rotate(r); g.translate(-W / 2, -H / 2); } g.transform(s, 0, 0, s, tx, ty); return g; }
function screen(g) { const k = g === e ? .5 : 1; g.setTransform(B * k, 0, 0, B * k, W / 2 * k, 0); return g; }   // x: 0 = centre, y: 0…1080
function put(g, L, f) { use(g, f); g.drawImage(L.c, L.ox, L.oy, L.w, L.h); }
function ground(soft) { const L = soft ? S.groundB : S.ground, st = 6; for (let y = 0; y < 552; y += st) { const f = lerp(.6, 1.25, Math.pow(y / 420, .75)), f2 = lerp(.6, 1.25, Math.pow((y + st) / 420, .75)), [s, tx, ty] = tr(f), [s2, , ty2] = tr(f2), y0 = (HOR + y) * s + ty, y1 = (HOR + y + st) * s2 + ty2; if (y1 < 0 || y0 > H) continue; const sx = (0 - tx) / s - L.ox, sw = W / s; w.setTransform(1, 0, 0, 1, 0, 0); w.drawImage(L.c, sx * L.k, y * L.k, sw * L.k, st * L.k, 0, y0, W, y1 - y0 + 1); } }
let clockT = 0;
function bg(dof = 0) { put(w, dof ? S.skyB : S.sky, .08); put(w, dof ? S.farB : S.far, .25); use(w, .25); if (!dof) clockHands(w, TOWER, clockT); put(w, dof > 1 ? S.midBB : dof ? S.midB : S.mid, .6); ground(dof > 0); }
function fgLamp(x, L = S.lamp) { use(w, 1.5); w.drawImage(L.c, x - 210, 1150 - 980, L.w, L.h); use(a, 1.5); a.globalCompositeOperation = 'destination-out'; a.drawImage(L.c, x - 210, 1150 - 980, L.w, L.h); a.globalCompositeOperation = 'source-over'; }
function shadow(g, x, y, r, al = .4) { use(g); const q = g.createRadialGradient(x, y, 2, x, y, r); q.addColorStop(0, `rgba(28,16,52,${al})`); q.addColorStop(.6, `rgba(28,16,52,${al * .7})`); q.addColorStop(1, 'rgba(28,16,52,0)'); g.save(); g.translate(0, y); g.scale(1, .16); g.translate(0, -y); g.fillStyle = q; g.fillRect(x - r, y - r, 2 * r, 2 * r); g.restore(); }
const DUSK = { x: -.62, y: -.5, k: 1, rim: '#FFC08A', rx: -.9, ry: -.35, rk: .22, ra: .85 };
const lit = (dx, dy, k, col = PAL.magic, base = DUSK) => ({ ...base, rim: k > .02 ? col : base.rim, rx: k > .02 ? dx : base.rx, ry: k > .02 ? dy : base.ry, rk: k > .02 ? .15 + .55 * k : base.rk });
const FLAT = { ...DUSK, rim: null, rk: 0 };
const H_ = o => Object.assign(HERO(), o), M_ = o => Object.assign(MAGE(), o), G = 930, HX = 2500, MX = 1250, BOLT = [2250, 566];
const kf = (t, ...k) => track(k)(t);                                                    // kf(t, [time,[values]], …)
const blink = (t, ...at) => Math.max(0, ...at.map(x => 1 - Math.abs(t - x) / .07));
// things caught in the air when time stops
function air(t, frozen) { use(w); const tt = frozen ?? t; for (let i = 0; i < 26; i++) { const x = 900 + hash(i) * 2000 - (tt % 9) * 30, y = 260 + hash(i + 50) * 560 + Math.sin(tt * 2 + i) * 14; F.leaf(w, x, y, 11 + hash(i + 9) * 11, hash(i + 3) * 6 + tt * (1 + hash(i)), ['#E0703F', '#F2A93B', '#B8405A'][i % 3], ['#8E3550', '#B8602F', '#6B2A58'][i % 3]); } }
function dust(t, n = 30) { use(e, 1.2); for (let i = 0; i < n; i++) { const x = cam.x + (hash(i) - .5) * 2000, y = 200 + ((hash(i + 7) * 900 - t * 26 * (.4 + hash(i + 2))) % 900 + 900) % 900; F.glow(e, x, y, 5 + 9 * hash(i + 4), '#FFD08A', .55 * (.5 + .5 * Math.sin(t * 2 + i * 2))); } }
const TXT = []; const say = (id, text, x0, y0, x1, y1, o) => TXT.push({ id, text, x0: W / 2 + x0 * B, y0: y0 * B, x1: W / 2 + x1 * B, y1: y1 * B, ...o });

// ================= shots =================
const tuftOn = t => ({ tuftC: Math.floor(t * 12) % 2 ? '#FFF6C9' : '#FFE27A' });
function tuftGlow(r, k = 1) { use(e); const c = add(r.head, [0, -r.R * 1.3]); F.glow(e, c[0], c[1], r.R * 1.7, '#FFD24A', .75 * k); }
// S1 · 0–2.5 · over your shoulder, the bolt is already coming
function s1(t) {
  const q = ei(seg(t, .3, 2.5)), iz = lerp(1 / 10, 1.02, Math.pow(seg(t, .3, 2.5), 2.3)), Z = 1 / iz, k = seg(iz, .1, .9), sk = shake(t, 3 + 15 * k); cam = { x: 960 + sk[0] + (V ? 10 : 0), y: 540 + sk[1] + (V ? 30 : 0), z: 1.04 + .1 * ss(t / 2.5), r: (vnoise(t * 9) - .5) * .02 * k };
  use(w); w.drawImage(S.street.c, S.street.ox, S.street.oy); clockHands(w, TOWER_B, t);
  const tt = T2(t), cast = back(seg(t, .12, .34), 2), mp = P3(0, 0, 9.5), mg = M_({ x: mp[0], y: mp[1], S: 300, yaw: .1, wt: tt, wind: .5 + .3 * k, ra: [lerp(.04, .17, cast), lerp(.1, -.17, cast)], la: [-.13, .22], rhand: 'open', lean: .05 });
  shadow(w, mp[0], mp[1] + 4, 130); use(w); drawMage(w, mg, { ...DUSK, k: .8, rim: '#FFB57E', rk: .2 });
  for (let i = 0; i < 16; i++) { const z = 2.5 + hash(i) * 7, p = P3((hash(i + 4) - .5) * 7 + Math.sin(t + i) * .2, 2.6 - ((t * .5 + hash(i + 8) * 2.6) % 2.6), z); F.leaf(w, p[0], p[1], 90 / z, t * 2 + i, i % 2 ? '#E0703F' : '#F2A93B', '#8E3550'); }
  const by = lerp(1.95, 1.42, seg(t, .3, 2.2)), bp = P3(lerp(.25, .02, k), by, Z), r = .36 / Z * 1050, tb = T2(t);
  if (t > .28) { use(e); const gp = P3(0, 0, Z); e.save(); e.translate(gp[0], gp[1]); e.scale(1, .2); F.glow(e, 0, 0, 2600 / Z, PAL.magic, .8); e.restore(); use(a); for (let i = 0; i < 3; i++) { const pz = Math.min(9.5, Z + 1.2 + i * 1.5), pp = P3(.1, by + .1, pz); F.glow(use(e), pp[0], pp[1], 500 / pz, PAL.magic, .35); } use(a); F.bolt(a, use(e), bp[0], bp[1], r, .5 + t * .3, tb, { tail: .55, g: 1 }); screen(a); F.streaks(a, 0, 560, 26, t, lerp(700, 330, k), 1300, '#FFD3F2', .8 * k); }
  use(a); a.filter = V ? 'none' : `blur(${3 * B}px)`; const hr = H_({ x: V ? 1150 : 1510, y: V ? 1890 : 2130, S: V ? 1400 : 1950, yaw: -1.2, hyaw: 3.1, face: 1, wind: -.9 * k - .2, wt: t, lean: -.03 * k, lh: [-.06, -.2], rh: [.08, -.18] }); drawHero(a, hr, lit(-.8, -.25, .35 + .65 * k)); a.filter = 'none';
  fx = { ca: .0015 + .008 * k, T: t, vig: 1, dark: .85 };
}
// S2 · 2.5–4.5 · your face; the snap; the world drains
function s2(t) {
  const tt = T2(t), k = seg(t, 2.5, 3.9), sk = shake(t, t < 4 ? 2 + 5 * k : 0), snap = t >= 4; cam = { x: HX - (V ? 10 + 66 * ss(seg(t, 3, 3.6)) : 90) + sk[0], y: 540 + sk[1] - (V ? 20 : 0), z: lerp(2.15, 2.5, ss(seg(t, 2.5, 4))) * (V ? .76 : 1) - .1 * ss(seg(t, 4, 4.5)) }; clockT = 2.5;
  bg(2); const calm = ss(seg(tt, 2.95, 3.2)), up = ss(seg(tt, 3.15, 3.55)), sq = snap ? back(seg(t, 4, 4.14), 3) : 0;
  const p = H_({ x: HX, y: G, face: -1, yaw: .5, wt: t, wind: -.75 * (snap ? .4 : 1) - .15, eye: lerp(1.35, 1, calm), lid: .46 * calm, mouth: calm > .5 ? 'smirk' : 'flat', open: .55 * (1 - calm), brow: lerp(1, -.1, calm), browA: .15 * calm, lean: lerp(-.12, 0, calm), lh: [lerp(-.05, -.165, up), lerp(-.2, .1, up) + .02 * sq], lhand: snap ? 'point' : up > .6 ? 'snap' : 'fist', lb: 1, rh: [.06, -.2], ...(snap ? tuftOn(t) : {}) });
  p.y += Math.sin(t * 40) * (t < 2.95 ? 2 : 0); use(a); const r = drawHero(a, p, snap ? FLAT : lit(-.95, -.05, k)); const hd = project(2500 - .165 * 560 - 28, G - .36 * 560 - .245 * 560 - .13 * 560);
  if (!snap) { use(e); F.glow(e, HX - 560, 560, 760, PAL.magic, .35 + .65 * k); F.glow(e, HX - 560, 560, 320, '#FFE0F6', .7 * k); screen(a); a.globalCompositeOperation = 'destination-over'; F.wind(a, -VW / 2, VW / 2, 60, 1020, 16, t, '#FFC9EE', .7 * k); a.globalCompositeOperation = 'source-over'; }
  else { tuftGlow(r); use(a); a.globalCompositeOperation = 'destination-over'; const c = [HX - .165 * 560 - 34, G - .36 * 560 - .245 * 560 - .17 * 560], u = seg(t, 4, 4.3); a.strokeStyle = PAL.ink; a.lineCap = 'round'; for (let i = 0; i < 9; i++) { const an = -Math.PI * .5 + (i - 4) * .5, r0 = 26 + 46 * eo(u), r1 = r0 + 34 * (1 - u); a.lineWidth = 6 * (1 - u) + .5; if (u < 1) a.stroke(poly([[c[0] + Math.cos(an) * r0, c[1] + Math.sin(an) * r0], [c[0] + Math.cos(an) * r1, c[1] + Math.sin(an) * r1]], false)); } a.globalCompositeOperation = 'source-over'; }
  fx = { T: t, dark: snap ? .2 : lerp(.45, .9, k), ca: snap ? 0 : .002 + .005 * k, c: [hd[0] / W, hd[1] / H], drain: snap ? .001 + 2.4 * ss(seg(t, 4, 4.5)) * (V ? 1 : 1) : 0, flash: snap ? .5 * (1 - seg(t, 4, 4.1)) : 0 };
}
const stopped = (t, o = {}) => { fx = { T: Math.floor(t * 8) / 8, drain: 9, ...o }; };
const pocket = { lh: [-.0, -.19], rh: [-.085, -.19], lhand: 'pocket', rhand: 'pocket', lb: -1, rb: -1 };   // for face: -1
// S3 · 4.5–10 · the rule
function s3(t) {
  const tt = T2(t); cam = V ? { x: 2420, y: 430 - 6 * seg(t, 4.5, 10), z: 1.12 } : { x: lerp(2185, 2215, ss(seg(t, 4.5, 10))), y: 560, z: lerp(1.3, 1.4, ss(seg(t, 4.5, 10))) }; clockT = 4; bg(0); air(0, 4);
  shadow(w, HX, G + 8, 130, .35); const peek = ss(seg(tt, 5.1, 5.5)) - ss(seg(tt, 8.3, 8.7)), sm = tt > 5.9, poke = ss(seg(tt, 8.6, 8.9)) - ss(seg(tt, 9.5, 9.8));
  use(a); F.bolt(a, use(e), ...BOLT, 74, 0, 4, { g: .8 });
  const p = H_({ x: HX - 30 * peek, y: G, face: -1, yaw: .72 - .2 * (1 - peek), wt: .6 + tt * .1, wind: -.25, lean: .2 * peek + .12 * poke, lid: sm ? .44 : .2, mouth: sm ? 'smirk' : 'flat', brow: sm ? .2 : .8, browA: -.1, pupil: [-.3, -.1], hpitch: -.1 * ss(seg(tt, 6.2, 6.5)) * (1 - ss(seg(tt, 8, 8.3))), blink: blink(t, 5.05, 7.5), ...pocket, ...(poke > .05 ? { lh: [lerp(-.05, -.2, poke), lerp(-.19, -.0, poke)], lhand: 'point', lb: 1 } : {}), ...tuftOn(t) });
  const r = drawHero(use(a), p, lit(-1, .1, .3)); tuftGlow(r, .8); screen(a);
  const x = V ? 0 : -VW / 2 + 110, al = V ? 'c' : 'l', o = { align: al, out: 9.82, edge: PAL.paper, ew: 22 }, sz = V ? 104 : 132, y = V ? 150 : 235, lh = sz * .93;
  const L = ['WHAT IF', 'YOU COULD', 'STOP TIME']; L.forEach((s, i) => F.lettering(a, s, x, y + i * lh, sz, t, 4.65 + [0, .26, .62][i], o)); const th = V ? 92 : 112; F.lettering(a, 'for 3 seconds?', x, y + 3 * lh + 4, th, t, 6.45, { ...o, col: '#E5601F' });
  if (t > 6.9 && t < 9.9) { const wd = V ? 480 : 560, x0 = V ? -wd / 2 : x; F.pen(a, [...Array(12)].map((_, i) => [x0 + wd * i / 11, y + 3 * lh + 30 + Math.sin(i * 1.3) * 5]), seg(t, 6.95, 7.25), 9, '#E5601F', t, 2); }
  if (t > 4.6 && t < 9.9) { say('title', 'WHAT IF YOU COULD STOP TIME', V ? -290 : x, y - sz, V ? 290 : x + 560, y + 2 * lh + 10); } if (t > 6.4 && t < 9.9) say('title2', 'for 3 seconds?', V ? -290 : x, y + 2 * lh + 20, V ? 290 : x + 600, y + 3 * lh + 30);
  stopped(t);
}
// S4 · 10–13.5 · you can't move the bolt
function s4(t) {
  const tt = T2(t), push = seg(tt, 10.15, 10.5) * (1 - seg(tt, 11.65, 11.9)), str = push > .9 ? Math.sin(tt * 47) * 2.5 : 0, me = ss(seg(tt, 12.0, 12.3)); cam = { x: V ? 2400 : 2375, y: 600 - (V ? 40 : 0), z: (V ? 1.25 : 1.72) + .06 * seg(t, 10, 13.5) }; clockT = 4; bg(1); air(0, 4); shadow(w, HX - 20, G + 8, 130, .35);
  use(a); F.bolt(a, use(e), ...BOLT, 74, 0, 4, { g: .8 }); const sl = push > .9 ? ((tt * 2.6) % 1) : 0;
  const p = H_({ x: lerp(HX + 10, HX - 50, ss(push)) + str, y: G, face: -1, yaw: lerp(.45, .8, push), lean: .5 * ss(push), drop: .03 * push, wt: .6 + tt * .2, wind: -.25, eye: 1, lid: lerp(.4, 0, push), blink: push > .9 && Math.floor(tt * 3) % 3 === 0 ? .9 : 0, browA: push * .9, brow: me ? .5 : 0, mouth: push > .5 ? 'grit' : me > .5 ? 'smile' : 'flat', htilt: me * -.08,
    lh: push > .05 ? [lerp(-.06, -.155, ss(push)), lerp(-.2, .1, ss(push))] : [lerp(-.05, -.16, me), lerp(-.21, -.05, me)], rh: push > .05 ? [lerp(.06, -.2, ss(push)), lerp(-.2, .05, ss(push))] : [lerp(.05, -.01, me), lerp(-.21, -.075, me)], lhand: push > .3 || me > .4 ? 'open' : 'fist', rhand: push > .3 ? 'open' : me > .4 ? 'point' : 'fist', lb: 1, rb: push > .05 ? 1 : 1,
    lf: push > .3 ? [-.03 + .09 * sl, 0] : [-.075, 0], rf: push > .3 ? [.2 + .07 * ((sl + .5) % 1), 0, .2] : [.075, 0], ...tuftOn(t) });
  const r = drawHero(use(a), p, lit(-1, .1, .3)); tuftGlow(r, .8);
  use(a); if (push > .9) for (let i = 0; i < 3; i++) { const u = (tt * 1.6 + i / 3) % 1; F.pen(a, [[r.head[0] + 60 + 60 * u, r.head[1] - 70 - 30 * u], [r.head[0] + 76 + 76 * u, r.head[1] - 84 - 38 * u]], 1, 6 * (1 - u) + 1, PAL.ink, t, i); }
  const xx = [BOLT[0] - 70, BOLT[1] - 178]; if (t > 11.0 && t < 13.3) { const u = seg(t, 11, 11.14), v = seg(t, 11.14, 11.28), s = 56; for (const [A, C, q] of [[[-s, -s], [s, s], u], [[s, -s], [-s, s], v]]) F.pen(a, [[xx[0] + A[0], xx[1] + A[1]], [xx[0], xx[1]], [xx[0] + C[0], xx[1] + C[1]]], q, 24, '#D8313F', t, 4, { edge: PAL.paper }); }
  if (t > 12.35) { const u = seg(t, 12.35, 12.75), h = r.head; F.pen(a, F.ring(h[0], h[1] - 6, 138, -2.2, 4.3, 30, 132), u, 12, '#E5601F', t, 7, { edge: PAL.paper }); }
  stopped(t);
}
// S5 · 13.5–17.5 · the trick, drawn
function s5(t) {
  const tt = T2(t), tn = ss(seg(tt, 16.0, 16.35)), cx = V ? -20 : -400, cy = V ? 236 : 500, k = V ? .68 : 1.42, kx = V ? .62 : 1; cam = V ? { x: HX, y: 540, z: 1 } : { x: HX - 290, y: 545, z: 1.75 }; if (V) cam = { x: HX - 10, y: 455, z: 1.08 }; clockT = 4; bg(2); shadow(w, HX, G + 8, 130, .35);
  const D = (x, y) => [cx + x * k * kx, cy + y * k], path = u => { const a0 = -.5 + u * TAU * 1.25; return D(Math.cos(a0) * 270, Math.sin(a0) * 150 + 20); };
  const p = H_({ x: HX + (V ? 0 : 20), y: G, face: -1, yaw: .55, wt: .5 + tt * .1, wind: -.2, lid: lerp(.2, .48, tn), mouth: tn > .5 ? 'smirk' : 'flat', brow: lerp(.5, .1, tn), pupil: [-.5 + Math.sin(t * 3) * .4, -.3], hpitch: -.08, blink: blink(t, 15.1, 16.1), ...pocket, lh: [-.13, .06], lhand: 'point', lb: 1, htilt: .1 * tn, ...tuftOn(t) }); if (tn > .1) Object.assign(p, pocket);
  const r = drawHero(use(a), p, FLAT); tuftGlow(r, .7); screen(a);
  a.save(); a.globalAlpha = .9; a.restore(); const u0 = seg(tt, 13.75, 15.5), run = u0 * .95, sp = path(run);
  if (tt < 15.55) { const tail = []; for (let i = 0; i <= 26; i++) { const u = run - .1 - i * .018; if (u > -.12) tail.push(path(u)); } tail.reverse(); if (tail.length > 2) { F.pen(a, tail, 1, 17 * k + 2, PAL.magic, t, 3, { edge: PAL.ink }); const n = tail[tail.length - 1], m = tail[tail.length - 3], an = Math.atan2(n[1] - m[1], n[0] - m[0]), q = (x, y) => add(n, rotv([x * k, y * k], an)); a.fillStyle = PAL.magic; a.strokeStyle = PAL.ink; a.lineWidth = 9 * k; const hp = poly([q(46, 0), q(-12, -32), q(-12, 32)]); a.stroke(hp); a.fill(hp); } F.stick(a, sp[0], sp[1] + 60 * k, 170 * k, tt * 2.6, t, PAL.ink, Math.cos(-.5 + run * TAU * 1.25 + Math.PI / 2) > 0 ? -1 : 1); }
  else { const m = D(40, 120), ap = seg(t, 15.5, 15.75), hit = seg(t, 16.55, 16.7); F.pen(a, [D(-20, 120), D(40, -150), D(100, 120), D(-20, 120)], ap, 13 * k, PAL.ink, t, 1, { sharp: 1, edge: PAL.paper }); if (ap > .6) { F.pen(a, [D(40, -95), D(40, -40)], 1, 12 * k, '#C22A86', t, 5); F.pen(a, [D(-60, 20), D(-8, 0)], 1, 11 * k, PAL.ink, t, 2); F.pen(a, [D(88, 0), D(150, -30)], 1, 11 * k, PAL.ink, t, 2); }
    const sx = lerp(300, -190, ss(seg(tt, 15.6, 16.35))), walkk = tt < 16.35; F.stick(a, ...D(sx, 130), 190 * k, tt * 2.2, t, PAL.ink, walkk ? 1 : .15); const ar = []; for (let i = 0; i <= 20; i++) { const v = i / 20; ar.push(D(lerp(lerp(360, 560, v), lerp(560, 100, v), v) - (v > .5 ? 0 : 0), lerp(lerp(40, -330, v), lerp(-330, -40, v), v))); }
    const au = ss(seg(t, 16.0, 16.55)); if (au > 0) { const q = F.pen(a, ar, au, 17 * k + 2, PAL.magic, t, 3, { edge: PAL.ink }), n = q[q.length - 1], m2 = q[Math.max(0, q.length - 3)], an = Math.atan2(n[1] - m2[1], n[0] - m2[0]), h = (x, y) => add(n, rotv([x * k, y * k], an)), hp = poly([h(46, 0), h(-12, -32), h(-12, 32)]); a.fillStyle = PAL.magic; a.strokeStyle = PAL.ink; a.lineWidth = 9 * k; a.stroke(hp); a.fill(hp); }
    if (hit > 0) { for (let i = 0; i < 11; i++) { const an = i / 11 * TAU + .2, r0 = 90, r1 = r0 + 90 * eo(hit) * (i % 2 ? .7 : 1); F.pen(a, [D(40 + Math.cos(an) * r0, -20 + Math.sin(an) * r0 * 1.2), D(40 + Math.cos(an) * r1, -20 + Math.sin(an) * r1 * 1.2)], 1, 13 * k, '#E5601F', t, i, { edge: PAL.paper }); } } }
  stopped(t);
}
// S6 · 17.5–22 · the walk
const heroX = t => lerp(2410, 1085, seg(t, 17.5, 22.0)); const NUM = [['3', 1850, 18.0], ['2', 1500, 20.0]];
function frozenMage(extra = {}) { return M_({ x: MX, y: G, S: 690, face: 1, yaw: .55, wt: 4, wind: .6, ra: [.27, -.03], la: [-.1, .25], rhand: 'open', lean: .08, ...extra }); }
function s6(t) {
  const tt = T2(t), x = heroX(tt); cam = { x: heroX(t) - (V ? 10 : 150) + (V ? 0 : 0), y: 560, z: lerp(1.28, 1.18, ss(seg(t, 17.5, 22))) * (V ? .92 : 1) }; clockT = 4; bg(0);
  air(0, 4); use(w); F.pigeon(w, 2085, 335, 64, 1); shadow(w, MX, G + 8, 190, .35); use(w); drawMage(w, frozenMage(), FLAT);
  for (const [s, nx, t0] of NUM) { use(a, 1); F.lettering(a, s, nx, 590, 560, t, t0 - .04, { align: 'c', col: '#F7B03C', edge: PAL.ink, ew: 30, out: t0 + 1.75 }); if (t > t0 && t < t0 + 1.7) say('n' + s, s, -50, 300, 50, 600, { pass: true }); }
  use(a); F.bolt(a, use(e), ...BOLT, 74, 0, 4, { g: .8 }); shadow(w, x, G + 8, 120, .35);
  const u = (2410 - x) / (4 * .14 * 560) + .25, wk = walk(u, .14, .055, -1), look = ss(seg(tt, 20.9, 21.3)), pg = Math.max(0, 1 - Math.abs(x - 2085) / 190);
  const p = H_({ x, y: G - wk.bob * 560, face: -1, yaw: .85, lean: .03, wt: tt, wind: -.5, lf: [wk.lf[0], wk.lf[1] + wk.bob, wk.lf[2]], rf: [wk.rf[0], wk.rf[1] + wk.bob, wk.rf[2]], lid: .45, mouth: 'smirk', hpitch: -.3 * pg - .22 * look, hyaw: .75, htilt: .04 * Math.sin(u * TAU * 2), brow: .1 + .6 * pg, tuft: .12 * Math.sin(u * TAU * 2), blink: blink(t, 19), ...pocket, ...tuftOn(t) });
  const r = drawHero(use(a), p, FLAT); tuftGlow(r, .8); fgLamp(2203); stopped(t, { bleed: .36 * ss(seg(t, 19.9, 22)) });
}
// S7 · 22–24 · behind him
function s7(t) {
  const tt = T2(t); cam = { x: (V ? MX - 112 : MX - 130) - 8 * seg(t, 22, 24), y: V ? 470 : 448, z: lerp(2.0, 2.16, ss(seg(t, 22, 24))) * (V ? .62 : 1) }; clockT = 4; bg(2); const up = back(seg(tt, 22.05, 22.4), 1.6), hs = ss(seg(tt, 23.1, 23.45)), sn = seg(tt, 23.92, 24);
  drawMage(use(w), frozenMage({ hyaw: .5 }), FLAT);
  const p = H_({ x: MX - 232, y: G + 46 * (1 - up) - 14, face: 1, yaw: .42, lean: .05, lid: .46, mouth: 'smirk', brow: .35, browA: -.1, htilt: .09 * up, wt: 1 + tt * .1, wind: .2, blink: blink(t, 22.8), pupil: [.3, 0], lh: [lerp(-.05, -.15, hs), lerp(-.2, .09, hs)], lhand: sn > 0 ? 'point' : hs > .6 ? 'snap' : 'fist', lb: 1, rh: [.17, .035], rhand: 'fist', rb: -1, ...tuftOn(t) }); const r = drawHero(use(a), p, FLAT); tuftGlow(r, .8);
  screen(a); F.lettering(a, '1', V ? -190 : -720, V ? 330 : 690, V ? 330 : 560, t, 22.2, { align: 'c', col: '#F7B03C', edge: PAL.ink, ew: 30 }); say('n1', '1', -720, 200, -500, 600, { pass: true });
  stopped(t, { bleed: .36 + .1 * seg(t, 22, 24) });
}
// S8 · 24–28.5 · time again
const BP = [[2250, 566], [2760, 570], [3010, 420], [2760, 215], [2350, 250], [1900, 360], [1420, 440]];
const bez = u => { const n = BP.length - 1, s = clamp(u) * n, i = Math.min(n - 1, Math.floor(s)), f = s - i, g_ = k => BP[clamp(k, 0, n)], A = g_(i - 1), B_ = g_(i), C = g_(i + 1), D = g_(i + 2), h = j => .5 * (2 * B_[j] + (C[j] - A[j]) * f + (2 * A[j] - 5 * B_[j] + 4 * C[j] - D[j]) * f * f + (3 * B_[j] - A[j] - 3 * C[j] + D[j]) * f * f * f); return [h(0), h(1)]; };
function s8(t) {
  const tt = T2(t);
  if (t < 25.5) { const u = seg(t, 24, 25.5), U = Math.pow(u, 1.25) * .97, pos = bez(U), sk = shake(t, 10 * (1 - u) + 4); cam = V ? { x: lerp(pos[0] - 60, pos[0] - 190, ss(u)), y: lerp(540, 520, u), z: 1.0 } : { x: lerp(1940, 1730, ss(u)), y: 540, z: .86 }; cam.x += sk[0]; cam.y += sk[1]; clockT = 4 + (t - 24); bg(0); air(t - 20); use(w); F.pigeon(w, 2085 - 420 * u, 335 - 180 * u, 64, 1, .5 * Math.sin(tt * 30));
    const turn = ss(seg(tt, 24.3, 24.7)), back_ = ss(seg(tt, 25.0, 25.3)); shadow(w, MX, G + 8, 190); shadow(w, MX - 262, G + 8, 120); use(w); const hp = H_({ x: MX - 262, y: G, face: 1, yaw: .5, lid: .4, mouth: 'smile', wt: tt, wind: .8, lh: [-.15, .1], lhand: 'open', lb: 1, rh: [.05, -.2], brow: .6, lid: .3, htilt: .05 * Math.sin(tt * 20) }); hp.lh[0] += .025 * Math.sin(tt * 22); drawMage(use(a), frozenMage({ wt: tt, wind: .7, hyaw: lerp(.55, -.9, turn) + 1.5 * back_, ra: [lerp(.27, .2, turn), lerp(-.03, .2, turn)], htilt: .1 * turn - .1 * back_ }), lit(.9, -.3, back_ * .9)); drawHero(use(a), hp, DUSK);
    const tail = []; for (let i = 0; i <= 30; i++) { const v = U - .3 * (1 - i / 30); if (v > 0) tail.push(bez(v)); } use(a); F.ribbon(a, tail, 62, PAL.magicLo, PAL.magic); use(e); for (let i = 4; i < tail.length; i += 5) F.glow(e, ...tail[i], 200, PAL.magic, .4 * i / 30); const n = bez(U + .01), an = Math.atan2(n[1] - pos[1], n[0] - pos[0]); F.bolt(use(a), use(e), ...pos, 78, an, tt, { tail: 2.8 });
    fx = { T: t, drain: t < 24.25 ? 9 : 0, bleed: t < 24.25 ? .82 + 1.3 * seg(t, 24, 24.22) : 0, flash: .65 * (1 - seg(t, 24, 24.14)), ca: .003, dark: .5 }; return; }
  if (t < 26.5) { const u = seg(t, 25.5, 26.5), sk = shake(t, 3 + 12 * u); cam = { x: MX + (V ? -128 : -70) + sk[0], y: (V ? 500 : 440) + sk[1], z: lerp(1.85, 2.3, ei(u) * .6 + u * .4) * (V ? .66 : 1) }; bg(2); const duck = ss(seg(tt, 25.7, 26.0));
    drawHero(use(a), H_({ x: MX - 300, y: G + 60 * duck, face: 1, yaw: .5, eye: lerp(1, 1.3, duck * (1 - seg(tt, 26.1, 26.2))), blink: tt > 26.15 ? 1 : 0, mouth: 'wobble', brow: 1, lh: [-.1, .11 * duck - .05], rh: [.1, .11 * duck - .05], lhand: 'open', rhand: 'open', lb: 1, rb: -1, wind: .8, wt: tt, lid: .4 * (1 - duck) }), lit(.95, -.1, u));
    const mg = frozenMage({ wt: tt, wind: .9, lean: -.08 * u, hyaw: .6, ra: [.18, lerp(.1, -.17, ss(seg(tt, 25.8, 26.05)))], rhand: 'open', slit: 1, htilt: -.06 * u }); drawMage(use(a), mg, lit(.97, -.1, .3 + .7 * u, '#FF9AD8')); use(e); F.glow(e, MX + 420 - 260 * u, 420, 560 + 400 * u, PAL.magic, .5 + .5 * u); F.glow(e, MX + 420 - 260 * u, 420, 300, '#FFE8FA', u); screen(a); a.globalCompositeOperation = 'destination-over'; F.wind(a, -VW / 2, VW / 2, 60, 1020, 20, t, '#FFD9F4', .8 * u); a.globalCompositeOperation = 'source-over'; fx = { T: t, dark: .9, ca: .002 + .008 * u, flash: .9 * seg(t, 26.38, 26.5), flashC: [1, .93, .98] }; return; }
  const k = t - 26.5, fr = Math.round(k * 24), sk = shake(t, 34 * Math.exp(-k * 3)); cam = { x: MX + (V ? -120 : 60) + sk[0], y: 560 + sk[1], z: (V ? .98 : 1.2) - .1 * ss(k / 2) }; clockT = 7; bg(0);
  const slide = eo(seg(k, .1, 1)), hx = MX - 290 - 110 * slide; shadow(w, hx, G + 8, 120); const kneel = ss(seg(T2(k), .25, .8));
  drawHero(use(a), H_({ x: hx, y: G, face: 1, yaw: .6, lean: -.25 * (1 - seg(k, 1, 1.6)) + .05, drop: .06 * (1 - seg(k, .9, 1.5)), eye: k < .9 ? 1 : 1.15, blink: k < .8 ? .9 : 0, mouth: k < .9 ? 'grit' : 'flat', brow: .6, lh: [-.02, .06 - .25 * seg(k, .9, 1.4)], rh: [.1, .1 - .3 * seg(k, .9, 1.4)], lhand: 'open', rhand: 'open', lb: 1, rb: 1, wind: 1.1 * Math.exp(-k * .8) + .2, wt: tt * 1.4, lf: [-.1, 0], rf: [.14, 0, -.2 * (1 - slide)] }), lit(.95, -.2, Math.exp(-k * 1.5)));
  const mg = frozenMage({ wt: tt * 1.3, wind: .9 * Math.exp(-k) + .3, lean: lerp(-.3, .22, kneel), drop: .2 * kneel, hyaw: .45, hpitch: 0, htilt: .25 * kneel, ra: [.16, .2], la: [-.06, .25], rhand: 'fist', slit: k < .6 ? 1 : .5 + .5 * Math.sin(tt * 30), shards: 0 }); drawMage(use(a), mg, lit(.9, -.3, .8 * Math.exp(-k * 1.2)));
  use(a); if (fr < 6) { const c = [MX + 60, 440]; a.fillStyle = '#fff'; const st = []; for (let i = 0; i < 28; i++) { const an = i / 28 * TAU + fr * .3, r = (i % 2 ? 130 : 420 + 380 * hash(i + fr)); st.push([c[0] + Math.cos(an) * r, c[1] + Math.sin(an) * r]); } a.fill(poly(st)); }
  else { const q = k - .25, sh = eo(q / .7); a.globalAlpha = 1 - seg(q, .3, .7); a.strokeStyle = '#FFF2DC'; a.lineWidth = 26 * (1 - sh) + 2; a.stroke(circle([MX + 50, 470], 120 + 760 * sh, 60 + 420 * sh)); a.globalAlpha = 1; smoke(q); F.shards(a, MX + 60, 620, 20, q, 900, 8);  use(e); F.glow(e, MX + 60, 480, 900, PAL.magic, .95 * Math.exp(-q * 2.2)); F.glow(e, MX + 60, 480, 420, '#FFF0D8', Math.exp(-q * 3)); }
  embers(t, MX, 1); fx = { T: t, inv: fr < 2 ? 1 : fr < 4 ? 2 : fr < 6 ? 3 : 0, dark: .7, ca: .01 * Math.exp(-k * 2), flash: fr < 6 ? 0 : .8 * Math.exp(-(k - .25) * 9), flashC: [1, .92, .96] };
}
function smoke(q) {                                                                     // one thick cloud of overlapping balls plus a rolling dust ring; the whole group thins out together
  const al = 1 - ss(seg(q, .75, 1.5)); if (al <= 0) return; tmp.setTransform(1, 0, 0, 1, 0, 0); tmp.clearRect(0, 0, W, H); tmp.setTransform(...a.getTransform().toFloat64Array().filter((_, i) => [0, 1, 4, 5, 12, 13].includes(i)));
  const g = eo(q / .5), L = [], R = []; for (let i = 0; i < 6; i++) { const an = -Math.PI * (.02 + .96 * i / 5), d = 150 * g + 60 * q, r = (96 + 40 * hash(i + 2)) * (.45 + .6 * g) * (1 - .25 * q), c = [MX + 50 + Math.cos(an) * d * 1.35, 560 + Math.sin(an) * d * 1.15 - 90 * q]; for (let k = 0; k < 5; k++) { const b_ = hash(i * 7 + k) * TAU; L.push([c[0] + Math.cos(b_) * r * .78, c[1] + Math.sin(b_) * r * .7, r * (.34 + .26 * hash(i + k * 3))]); } L.push([...c, r]); }
  L.push([MX + 50, 540 - 110 * q, 150 * (.5 + .5 * g)]); for (let i = 0; i < 26; i++) { const u = (i + hash(i) * .9) / 26 * 2 - 1, big = hash(i * 5 + 1); R.push([MX + 40 + u * (190 + 430 * g), 908 - 34 * big * (1 - Math.abs(u)) + 16 * hash(i + 4), (24 + 62 * big * big) * (1.1 - .55 * Math.abs(u)) * (.55 + .55 * g)]); } R.sort((p, q) => p[1] - p[2] * .2 - q[1] + q[2] * .2);
  F.puffs(tmp, L, ['#D7A5C4', '#8A5C98']); F.puffs(tmp, R, ['#E3BAB6', '#94688E']); const m = a.getTransform(); a.setTransform(1, 0, 0, 1, 0, 0); a.globalAlpha = al; a.drawImage(tmp.canvas, 0, 0); a.globalAlpha = 1; a.setTransform(m);
}
function embers(t, x0, k = 1, n = 34) { use(e); for (let i = 0; i < n; i++) { const u = (t * (.25 + .3 * hash(i)) + hash(i + 3)) % 1, x = x0 + (hash(i + 6) - .5) * 900 + Math.sin(t * 2 + i) * 30, y = 960 - u * 760, c = i % 3 ? '#FF9A4A' : PAL.magic; F.glow(e, x, y, 16, c, k * (1 - u)); } use(a); for (let i = 0; i < n; i += 2) { const u = (t * (.25 + .3 * hash(i)) + hash(i + 3)) % 1, x = x0 + (hash(i + 6) - .5) * 900 + Math.sin(t * 2 + i) * 30, y = 960 - u * 760; a.globalAlpha = k * (1 - u); a.fillStyle = i % 4 ? '#FFD9A0' : '#FFC1EC'; a.fill(circle([x, y], 2.6)); } a.globalAlpha = 1; }
// S9 · 28.5–33 · the mask
const OLD = (o = {}) => H_({ kit: 'old', crack: 1, x: MX + 10, y: G + 20, S: 600, face: 1, yaw: .42, drop: .17, lf: [-.13, 0], rf: [.15, 0], lh: [-.1, -.2], rh: [.11, -.17], lhand: 'fist', rhand: 'fist', wt: 1, wind: .25, lid: .42, mouth: 'flat', ...o });
function s9(t) {
  const tt = T2(t), fall = t - 30.5, oh = heroParts(OLD({ hpitch: .3 })), hd = oh.head, lift = ss(seg(tt, 31.15, 31.75)); cam = { x: hd[0] - (V ? 0 : 0) + 6 * Math.sin(t * .8), y: hd[1] + 30 + (V ? 20 : 0), z: lerp(2.7, 3.05, ss(seg(t, 28.5, 33))) * (V ? .8 : 1) }; clockT = 9; bg(2);
  const op = OLD({ hpitch: lerp(.42, 0, lift), lid: lerp(.5, .36, lift), blink: lift < .5 ? 1 : blink(t, 32.5), htilt: lerp(.12, 0, lift), wt: tt, browA: .35 * lift, mouth: 'flat', wind: .3 });
  const hk = { ...DUSK, rim: '#FF9AD8', rx: .9, ry: -.2, rk: .25 };
  // hood behind, body, face
  const k = { R: hd ? oh.R : 80 }, HH = (x, y) => add(hd, rotv([x * k.R, y * k.R], .06)); use(a);
  const hood = curve([HH(-1.05, 1.15), HH(-1.34, .2), HH(-1.15, -.95), HH(-.35, -1.62), HH(.72, -1.15), HH(1.28, .1), HH(1.05, 1.15)]); const mant = { p: poly([HH(-.5, .7), HH(-1.9, 1.35), HH(-2.35, 2.5), HH(-1.5, 2.1), HH(-.9, 2.85), HH(0, 2.2), HH(.9, 2.85), HH(1.5, 2.1), HH(2.35, 2.5), HH(1.9, 1.35), HH(.5, .7)]), c: PAL.mantle, s: PAL.mantleS, k: 26, deco: g => { g.strokeStyle = PAL.trim; g.lineWidth = 8; g.stroke(poly([HH(-2.35, 2.5), HH(-1.5, 2.1), HH(-.9, 2.85), HH(0, 2.2), HH(.9, 2.85), HH(1.5, 2.1), HH(2.35, 2.5)], false)); } }; const hoodDown = ss(seg(fall, .1, .5));
  if (fall >= 0 && hoodDown < 1) { a.save(); a.translate(-60 * hoodDown, 230 * hoodDown); drawParts(a, [mant, { p: hood, c: PAL.mantle, s: PAL.mantleS, k: 24 }], 7.5, 3.5, hk); a.restore(); }
  const r = drawHero(a, op, hk);
  const my = .3, cr = ss(seg(t, 28.85, 30.2)), hc = { mask: 1, slit: fall < 0 ? (Math.sin(tt * 40) > -.3 - cr ? 1 - .5 * cr : .15) : 0, crackT: cr }, jit = fall < 0 && cr > .3 ? Math.sin(tt * 60) * 2.5 * cr : 0;
  if (fall < 0) { a.save(); a.translate(jit, 0); drawParts(a, [mant, { p: hood, c: PAL.mantle, s: PAL.mantleS, k: 24 }, { p: curve([HH(-1.1, .2), HH(-.9, -.85), HH(0, -1.2), HH(.9, -.85), HH(1.1, .2), HH(.7, 1.1), HH(-.7, 1.1)]), c: '#150F2A', s: '#150F2A', k: 0 }, { p: maskPath(HH, my), c: PAL.mask, s: PAL.maskS, k: k.R * .26, clip: false, deco: g => maskFace(g, HH, my, k.R, hc) }], 7.5, 3.5, hk); a.restore(); use(e); const c = HH(my * .42, 0); F.glow(e, ...c, 150, PAL.magic, .55 * hc.slit); }
  else if (fall < 1.1) for (const s of [-1, 1]) { const vy = -60 * fall + 620 * fall * fall, piv = HH(s * .35, .1); a.save(); a.translate(piv[0] + s * 90 * fall, piv[1] + vy); a.rotate(s * 1.5 * fall); a.translate(-piv[0], -piv[1]); const cl = new Path2D(), ed = [[.1, -1.2], [-.06, -.55], [.13, -.3], [-.1, -.02], [.12, .25], [-.04, .5], [.08, .8], [0, 1.5]].map(q => HH(my * .42 + q[0], q[1])); cl.addPath(poly([...ed, HH(s * 2, 1.6), HH(s * 2, -1.5)])); a.lineWidth = 9; a.strokeStyle = PAL.ink; a.save(); a.clip(cl); drawParts(a, [{ p: maskPath(HH, my), c: PAL.mask, s: PAL.maskS, k: k.R * .26, clip: false, deco: g => maskFace(g, HH, my, k.R, { slit: 0, crackT: 0 }) }], 7.5, 3.5, hk); a.stroke(poly(ed, false)); a.restore(); a.restore(); }
  if (fall > -.02 && fall < .5) { use(a); F.shards(a, hd[0], hd[1], 9, .1 + Math.max(0, fall), 520, 4, [PAL.mask, PAL.maskS], 2); }
  const sm = []; for (let i = 0; i < 9; i++) { const u = (t * .16 + hash(i)) % 1; sm.push([hd[0] + (hash(i + 2) - .5) * 760, hd[1] + 320 - u * 60, 60 + 50 * hash(i + 5)]); } use(a); F.puffs(a, sm, ['#C79AB8', '#7E5690'], 3); embers(t, MX, .9); dust(t, 20);
  fx = { T: t, flash: fall > 0 ? .55 * (1 - seg(fall, 0, .12)) : 0, ca: fall > 0 ? .006 * (1 - seg(fall, 0, .3)) : 0 };
}
// S10 · 33–38 · ten
function s10(t) {
  const tt = T2(t), hx = MX - 400;
  if (t < 34.25) { const u = seg(t, 33, 34.25); cam = { x: hx + (V ? 0 : 60), y: 512, z: lerp(2.3, 2.75, eo(u)) * (V ? .85 : 1) }; clockT = 10; bg(2); const r = drawHero(use(a), H_({ x: hx, y: G, face: 1, yaw: .4, eye: 1.3, brow: 1, open: .35 * seg(tt, 33.3, 33.6), mouth: 'wobble', lean: -.06 * u, wt: tt, wind: .35, lh: [-.05, -.2], rh: [.05, -.2], pupil: [.3, 0] }), { ...DUSK, rim: '#FF9AD8', rx: .9, rk: .3 }); embers(t, hx, .7); dust(t, 16); fx = { T: t }; return; }
  const sn = 34.75, stop = t >= sn, up = ss(seg(tt, 34.25, 34.5)), st = ss(seg(tt, 35.1, 35.6)), wk = seg(tt, 35.6, 37.05), ox = lerp(MX + 10, MX - 190, ss(wk)); const end = t >= 38;
  cam = t < 35.1 ? { x: MX - 40 + (V ? 60 : 0), y: 640, z: 1.9 * (V ? .8 : 1) } : { x: V ? MX - 250 : MX - 190, y: 560 - 10 * seg(t, 35.1, 38), z: lerp(1.35, 1.52, ss(seg(t, 35.1, 38))) * (V ? .78 : 1) }; clockT = 11.5; bg(t < 35.1 ? 1 : 0); air(0, 7);
  const hp = H_({ x: hx, y: G, face: 1, yaw: .45, eye: 1.3, brow: 1, open: .35, lean: -.12, wt: 3.2, wind: .5, lh: [-.1, .02], rh: [.13, .05], lhand: 'open', rhand: 'open', lb: 1, rb: -1, lf: [-.13, 0], rf: [.1, -.05, -.3] }); shadow(w, hx, G + 8, 120); if (stop) drawHero(use(w), hp, FLAT); else drawHero(use(a), hp, { ...DUSK, rim: '#FF9AD8', rx: .9, rk: .3 });
  const u = (MX + 10 - ox) / (4 * .1 * 600) + .2, W_ = wk > 0 && wk < 1 ? walk(u, .1, .05, -1) : null; shadow(w, ox, G + 20, 130);
  const face = -1, pat = ss(seg(tt, 36.85, 37.15)), p = OLD({ x: ox, face, yaw: .45, drop: .17 * (1 - st), lf: W_ ? W_.lf : st > .5 ? [-.07, 0] : [-.13, 0], rf: W_ ? W_.rf : st > .5 ? [.07, 0] : [.15, 0], lh: tt > 36.85 ? [lerp(-.05, -.2, pat), lerp(-.2, .035, pat)] : [lerp(-.1, -.17, up * (1 - st)), lerp(-.2, .1, up * (1 - st))], lhand: tt > 36.95 ? 'open' : stop ? (st > .3 ? 'fist' : 'point') : up > .5 ? 'snap' : 'fist', lb: 1, rh: [.07, -.2], lid: .4, browA: .3, mouth: tt > 37 ? 'smirk' : 'flat', wt: tt, wind: stop ? -.2 : .3, htilt: -.1 * ss(seg(tt, 36.9, 37.2)), blink: blink(t, 35.5), ...(stop ? { tuftC: Math.floor(t * 12) % 2 ? '#F3D9FF' : '#E08BFF' } : {}) });
  const r = drawHero(use(a), p, stop ? FLAT : { ...DUSK, rim: '#FF9AD8', rx: .9, rk: .25 }); if (stop) { use(e); const c = add(r.head, [0, -r.R * 1.3]); F.glow(e, ...c, r.R * 1.8, '#D46BFF', .8); } else embers(t, MX, .7);
  if (t > 36.2 && !end) { screen(a); const X = V ? 0 : 560, Y = V ? 330 : 520, sz = V ? 400 : 560; F.lettering(a, '10', X, Y, sz, t, 36.2, { align: 'c', col: '#B04BE8', edge: PAL.ink, ew: 32, dt: .07 }); say('ten', '10', X - 200, Y - 400, X + 200, Y + 20); }
  const sp = project(r.head[0] - 130, r.head[1] + 20); fx = { T: stop ? Math.floor(t * 8) / 8 : t, c: [sp[0] / W, sp[1] / H], drain: stop ? .001 + 2.6 * ss(seg(t, sn, sn + .35)) : 0, flash: stop ? .4 * (1 - seg(t, sn, sn + .1)) : 0 }; if (t >= 35.1) fx.drain = 9; if (end) { fx.flash = 1; fx.flashC = [.06, .045, .11]; }
}
const SHOTS = [[0, s1], [2.5, s2], [4.5, s3], [10, s4], [13.5, s5], [17.5, s6], [22, s7], [24, s8], [28.5, s9], [33, s10]];
export const FULL = 38.5;
// the teaser: [from, to] pieces of the film, then a card
export const CUT = [[0, 4.5], [13.5, 30.58]], CARD = 2.6, CUTLEN = CUT.reduce((s, c) => s + c[1] - c[0], 0);
const CAPS = window.__caps = [];                                                         // [{t0,t1,text}] in film time, loaded from voice/captions.json
function captions(t) {                                                                     // one phrase at a time, clear of the Shorts buttons and title; the glow layer is cut away under the letters
  const c = CAPS.find(c => t >= c.t0 && t < c.t1); if (!c) return; const str = c.text.toUpperCase(), o = { align: 'c', font: 'Cap', dt: 0, col: c.hot ? '#FFC23D' : '#FFFDF6', edge: PAL.ink, ew: 24, track: .05 }, sz = str.length > 11 ? 74 : 90;
  F.lettering(screen(a), str, 0, 800, sz, t, c.t0, o); screen(e).globalCompositeOperation = 'destination-out'; F.lettering(e, str, 0, 800, sz, t, c.t0, o); e.globalCompositeOperation = 'lighter'; say('cap', str, -260, 720, 260, 820);
}
function card(t) { cam = { x: MX, y: 560, z: .95 }; clockT = 9; bg(2); embers(t + 30, MX, .9); const sm = maskCard(t); fx = { T: t, vig: 1 }; screen(a); F.lettering(a, "WHO'S UNDER", 0, 250, 108, t, .05, { align: 'c', col: '#FFFDF6', edge: PAL.ink, ew: 26 }); F.lettering(a, 'THE MASK?', 0, 352, 124, t, .3, { align: 'c', col: '#FFC23D', edge: PAL.ink, ew: 28 }); F.lettering(a, 'FULL STORY ON THE CHANNEL', 0, 812, 50, t, .6, { align: 'c', font: 'Cap', dt: .012, col: '#FFFDF6', edge: PAL.ink, ew: 18, track: .05 }); }
function maskCard(t) { const R = 128, c = [0, 590], HH = (x, y) => add(c, rotv([x * R, y * R], .05 * Math.sin(t * 1.4))); screen(a); drawParts(a, [{ p: maskPath(HH, .1), c: PAL.mask, s: PAL.maskS, k: R * .26, clip: false, deco: g => maskFace(g, HH, .1, R, { slit: 1, crackT: 1 }) }], 11, 5, DUSK); screen(e); F.glow(e, c[0], c[1], 360, PAL.magic, .5 + .15 * Math.sin(t * 9)); }
function clear() { for (const g of [w, a, e]) { g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.filter = 'none'; g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, W, H); } e.globalCompositeOperation = 'lighter'; TXT.length = 0; fx = {}; }
function film(t) { t = clamp(t, 0, FULL - 1e-4) + 1e-5; let s = SHOTS[0]; for (const q of SHOTS) if (t >= q[0]) s = q; s[1](t); }
window.render = t => { clear();
  if (SHORT) { let u = t, done = false; for (const [x, y] of CUT) { if (u < y - x) { film(x + u); captions(x + u); done = true; break; } u -= y - x; } if (!done) card(u); } else film(t);
  b.setTransform(1, 0, 0, 1, 0, 0); b.filter = `blur(${2.2 * B}px)`; b.drawImage(w.canvas, 0, 0, b.canvas.width, b.canvas.height); b.filter = 'none'; post([w.canvas, a.canvas, b.canvas, e.canvas], fx); };
window.TEXTS = t => { window.render(t); return TXT.map(x => ({ ...x })); };
window.DUR = SHORT ? CUTLEN + CARD : FULL;
window.EV = [{ t: .3, type: 'cast' }, { t: 2.5, type: 'whoosh' }, { t: 4, type: 'snap' }, { t: 11, type: 'x' }, { t: 15.5, type: 'pen' }, { t: 16.6, type: 'doodlehit' }, { t: 18, type: 'num' }, { t: 19.5, type: 'num' }, { t: 22.2, type: 'num' }, { t: 24, type: 'resume' }, { t: 26.5, type: 'impact' }, { t: 30.5, type: 'mask' }, { t: 34.75, type: 'snap2' }, { t: 36.2, type: 'num' }, { t: 38, type: 'end' }];
Promise.all([document.fonts.load('40px Brush'), document.fonts.load('40px Cap'), fetch('voice/captions.json').then(r => r.ok ? r.json() : []).then(c => CAPS.push(...c)).catch(() => 0)]).then(() => { window.READY = true; });
