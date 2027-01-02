// Ink & Ember: inked cel drawing tools and the two character rigs (the round-headed hero, the masked mage).
// Every body part is a closed Path2D. A character is drawn in two passes: all parts stroked fat in ink (one merged outer contour),
// then each part inked thin and filled with a two-tone cel. Light is a direction: the lit tone is the part's own shape shifted toward it.
import { clamp, lerp, seg, ss, mulberry, hash, vnoise, TAU } from '/core/lib.js';

export const PAL = {
  ink: '#1B1630', paper: '#F3E8D3',
  skin: '#FFF6E6', skinS: '#BFB2D6', jacket: '#2F8583', jacketS: '#1C4F63', hem: '#24686B', hemS: '#173F52',
  scarf: '#F7B03C', scarfS: '#C8692B', trou: '#3A3556', trouS: '#241F3D', boot: '#6A4638', bootS: '#40283A', sole: '#E9D9C3',
  coat: '#4A3A6B', coatS: '#271F45', mantle: '#352A56', mantleS: '#1D1738', trim: '#E4C98E', trimS: '#9A7468', mask: '#F2E6D0', maskS: '#A894B4',
  magic: '#FF4FB4', magicHi: '#FFC1EC', magicLo: '#A11C86', amber: '#FFC46B',
};
const A2 = (x, y) => [x, y];
export const add = (a, b) => [a[0] + b[0], a[1] + b[1]], sub = (a, b) => [a[0] - b[0], a[1] - b[1]], mul = (a, k) => [a[0] * k, a[1] * k];
export const len = a => Math.hypot(a[0], a[1]), mix2 = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t)];
export const rotv = (v, a) => [v[0] * Math.cos(a) - v[1] * Math.sin(a), v[0] * Math.sin(a) + v[1] * Math.cos(a)];

// ---------- paths ----------
export function poly(pts, close = true) { const p = new Path2D(); pts.forEach((q, i) => i ? p.lineTo(q[0], q[1]) : p.moveTo(q[0], q[1])); if (close) p.closePath(); return p; }
// Catmull-Rom through points
export function curve(pts, close = true, k = 1 / 6) {
  const p = new Path2D(), n = pts.length, at = i => close ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)];
  p.moveTo(pts[0][0], pts[0][1]);
  for (let i = 0; i < (close ? n : n - 1); i++) { const a = at(i - 1), b = at(i), c = at(i + 1), d = at(i + 2);
    p.bezierCurveTo(b[0] + (c[0] - a[0]) * k, b[1] + (c[1] - a[1]) * k, c[0] - (d[0] - b[0]) * k, c[1] - (d[1] - b[1]) * k, c[0], c[1]); }
  if (close) p.closePath(); return p;
}
export function circle(c, r, ry = r, rot = 0) { const p = new Path2D(); p.ellipse(c[0], c[1], r, ry, rot, 0, TAU); return p; }
export function bend(a, j, b, n = 14, k = .55) {            // limb centre line: a quadratic pulled toward the joint
  const m = mix2(a, b, .5), q = add(j, mul(sub(j, m), k)), o = [];
  for (let i = 0; i <= n; i++) { const t = i / n, s = 1 - t; o.push([s * s * a[0] + 2 * s * t * q[0] + t * t * b[0], s * s * a[1] + 2 * s * t * q[1] + t * t * b[1]]); }
  return o;
}
export function tube(c, r, cap0 = true, cap1 = true) {       // r: (u) => radius, or [r0, r1]
  const f = typeof r === 'function' ? r : u => lerp(r[0], r[1], u), n = c.length, L = [], R = [];
  let tx = [0, 1];
  for (let i = 0; i < n; i++) { const d = sub(c[Math.min(n - 1, i + 1)], c[Math.max(0, i - 1)]), l = len(d); if (l > 1e-4) tx = mul(d, 1 / l);
    const q = f(i / (n - 1)), nx = [-tx[1] * q, tx[0] * q]; L.push(add(c[i], nx)); R.push(sub(c[i], nx)); }
  const arc = (o, from, r) => { const a0 = Math.atan2(from[1] - o[1], from[0] - o[0]), s = []; for (let i = 1; i < 7; i++) { const a = a0 - Math.PI * i / 7; s.push([o[0] + Math.cos(a) * r, o[1] + Math.sin(a) * r]); } return s; };
  const pts = [...L]; if (cap1) pts.push(...arc(c[n - 1], L[n - 1], f(1))); pts.push(...R.reverse()); if (cap0) pts.push(...arc(c[0], R[R.length - 1], f(0)));
  return poly(pts);
}
export function ik(h, f, l1, l2, side) {
  let d = sub(f, h), D = len(d); const m = (l1 + l2) * .998; if (D > m) { f = add(h, mul(d, m / D)); d = sub(f, h); D = m; } D = Math.max(D, 1e-3);
  const a = (l1 * l1 - l2 * l2 + D * D) / (2 * D), q = Math.sqrt(Math.max(0, l1 * l1 - a * a));
  return [[h[0] + d[0] * a / D - d[1] / D * q * side, h[1] + d[1] * a / D + d[0] / D * q * side], f];
}
// ---------- cel ----------
export const LIGHT = { x: -.62, y: -.5, k: 1, rim: null, rx: 1, ry: 0, rk: 0 };   // x,y: toward the key light; rim: colour of a second light, rx,ry: toward it
export function cel(g, p, base, shade, k, L = LIGHT) {
  g.save(); g.clip(p); g.fillStyle = shade; g.fill(p); g.translate(L.x * k * L.k, L.y * k * L.k); g.fillStyle = base; g.fill(p);
  g.translate(-L.x * k * L.k, -L.y * k * L.k);
  if (L.rim && L.rk > 0) { const q = new Path2D(); q.rect(-9e4, -9e4, 18e4, 18e4); q.addPath(p, new DOMMatrix().translate(-L.rx * k * L.rk, -L.ry * k * L.rk)); g.globalAlpha = L.ra ?? .9; g.fillStyle = L.rim; g.fill(q, 'evenodd'); g.globalAlpha = 1; }
  g.restore();
}
// parts: [{p, c, s, k, w, deco}] back to front; W = outer contour, w = inner contour
export function drawParts(g, parts, W, w, L = LIGHT, ink = PAL.ink) {
  g.lineJoin = g.lineCap = 'round'; g.strokeStyle = ink;
  g.lineWidth = W * 2; for (const q of parts) if (q.p && !q.noOut) g.stroke(q.p);
  for (const q of parts) {
    if (q.p) { g.strokeStyle = ink; g.lineWidth = (q.w ?? w) * 2; if (g.lineWidth && (q.w ?? w) > 0) g.stroke(q.p); cel(g, q.p, q.c, q.s ?? q.c, q.k ?? 10, L); }
    if (q.deco) { g.save(); if (q.p && q.clip !== false) g.clip(q.p); g.strokeStyle = ink; g.lineWidth = w; q.deco(g); g.restore(); }
  }
}
export const line = (g, pts, lw, col) => { if (col) g.strokeStyle = col; if (lw) g.lineWidth = lw; g.stroke(curve(pts, false)); };

// ---------- hero ----------
// Pose, in units of body height S. Angles in radians; +x is screen right; `face` flips left/right.
export const HERO = () => ({ x: 0, y: 0, S: 560, face: 1, yaw: .45, lean: 0, drop: 0, hx: 0, twist: 0,
  hyaw: null, hpitch: 0, htilt: 0, lh: [-.05, -.215], rh: [.05, -.215], lb: -1, rb: 1, lf: [-.075, 0], rf: [.075, 0], lk: null, rk: null,
  lhand: 'fist', rhand: 'fist', eye: 1, pupil: [0, 0], brow: 0, browA: 0, mouth: 'flat', open: 0, blink: 0, wind: 0, wt: 0, tuft: 0, lid: 0,
  kit: 'hero', crack: 0, arms: 'front' });

export function hand(c, dir, r, kind, out, col, sh, flip = 1) {                     // dir: angle of the forearm
  const P = (x, y) => add(c, rotv([x * r, y * r * flip], dir));
  const part = (p, k = .35, w) => out.push({ p, c: col, s: sh, k: r * k, w });
  if (kind === 'hide') return;
  if (kind === 'point') { part(tube([P(.5, -.45), P(1.3, -.5), P(2.05, -.5)], [r * .3, r * .24])); part(curve([P(-.3, -.75), P(.6, -.85), P(1.05, -.3), P(1, .5), P(.35, .85), P(-.35, .7)])); part(tube([P(.1, .2), P(.75, .1)], [r * .28, r * .24])); return; }
  if (kind === 'open') {
    for (const [a, l] of [[-.5, 1.75], [-.17, 2], [.16, 1.95], [.48, 1.7]]) part(tube([P(.35 * Math.cos(a), .9 * Math.sin(a)), P(l * .65 * Math.cos(a * .8), l * .72 * Math.sin(a * .95)), P(l * Math.cos(a * .78), l * .8 * Math.sin(a))], [r * .29, r * .22]));
    part(curve([P(-.35, -.65), P(.5, -.8), P(.95, -.2), P(.95, .45), P(.45, .8), P(-.35, .65)]), .35); part(tube([P(0, .5), P(.45, 1.15), P(.85, 1.35)], [r * .32, r * .24])); return; }
  if (kind === 'snap') { part(tube([P(.3, -.5), P(.95, -.95), P(1.1, -1.5)], [r * .29, r * .23])); part(tube([P(.5, -.3), P(1.25, -.55), P(1.35, .1)], [r * .29, r * .24])); part(curve([P(-.35, -.7), P(.55, -.75), P(.95, -.1), P(.8, .6), P(.2, .85), P(-.35, .65)])); part(tube([P(0, .6), P(.75, .75), P(1.3, .25)], [r * .32, r * .25])); return; }
  part(curve([P(-.35, -.78), P(.55, -.88), P(1.12, -.35), P(1.1, .4), P(.5, .85), P(-.35, .75)]));   // fist
  part(tube([P(.15, .35), P(.75, .42), P(.98, -.05)], [r * .3, r * .25]), .3);
}

export function face(g, c, R, p, w) {                                            // features slide over the sphere with yaw and pitch
  if (p.faceFn) return p.faceFn(g, c, R, p);
  const yaw = (p.hyaw ?? p.yaw) * p.face * 1.05, pit = p.hpitch, rot = p.htilt;
  const on = (u, v) => { const a = yaw + u, b = v + pit, x = Math.sin(a) * Math.cos(b), y = Math.sin(b), z = Math.cos(a) * Math.cos(b); const q = rotv([x * R * .97, y * R * .97], rot); return { p: add(c, q), z, sx: Math.max(.18, Math.cos(a)), a }; };
  if (p.F2) return face2(g, on, R, p, w, rot);
  g.save(); g.lineCap = g.lineJoin = 'round';
  const ink = PAL.ink;
  for (const s of [-1, 1]) {
    const e = on(s * .36, .04); if (e.z < .05) continue;
    const ew = R * .105 * lerp(.5, 1, e.sx) * (p.eye > 1 ? 1 : 1), eh = R * .165 * clamp(p.eye, .05, 1.5) * (1 - p.blink);
    const q = add(e.p, [p.pupil[0] * R * .1, p.pupil[1] * R * .1]);
    if (p.eye > 1.05) {                                                           // wide: white sclera ring, small pupil
      g.fillStyle = '#fff'; g.strokeStyle = ink; g.lineWidth = w * .8; const q2 = circle(e.p, ew * 1.75, R * .22 * (p.eye - .2), rot); g.fill(q2); g.stroke(q2);
      g.fillStyle = ink; g.fill(circle(q, ew * .62, R * .085, rot));
    } else if (eh < R * .03) { g.strokeStyle = ink; g.lineWidth = w * 1.1; const d = rotv([ew * 1.35, 0], rot), dn = rotv([0, R * .035], rot); line(g, [sub(q, d), add(q, dn), add(q, d)]); }
    else {
      g.save(); g.fillStyle = ink; const E = circle(q, ew, eh, rot); 
      if (p.lid > 0) { const k = eh * (2 * p.lid - 1), cl = new Path2D(); const o = (x, y) => add(q, rotv([x, y], rot)); cl.addPath(poly([o(-R, k), o(R, k), o(R, R), o(-R, R)])); g.clip(cl); }
      g.fill(E); g.fillStyle = '#fff'; g.fill(circle(add(q, rotv([-ew * .25, -eh * .42], rot)), ew * .34, eh * .24)); g.restore();
      if (p.lid > 0) { const k = eh * (2 * p.lid - 1), o = (x, y) => add(q, rotv([x, y], rot)); g.strokeStyle = ink; g.lineWidth = w * 1.15; line(g, [o(-ew * 1.45, k + R * .01), o(0, k - R * .012), o(ew * 1.45, k + R * .01)]); }
    }
    const b0 = on(s * .2, -.3 - p.brow * .16 - s * 0 + p.browA * .13 * 1), b1 = on(s * .54, -.33 - p.brow * .16 - p.browA * .13);
    if (Math.min(b0.z, b1.z) > .02) { const m = on(s * .37, -.365 - p.brow * .17); g.strokeStyle = ink; g.lineWidth = w * 1.75; line(g, [b0.p, m.p, b1.p]); }
    if (p.blush) { const k = on(s * .58, .24); if (k.z > .1) { g.globalAlpha = .5; g.fillStyle = '#F29A8E'; g.fill(circle(k.p, R * .1 * k.sx, R * .05, rot)); g.globalAlpha = 1; } }
  }
  if (p.glasses) for (const s of [-1, 1]) { const e = on(s * .38, .04); if (e.z < .12) continue; const q = circle(e.p, R * .27 * lerp(.55, 1, e.sx), R * .27, rot); g.globalAlpha = .28; g.fillStyle = '#fff'; g.fill(q); g.globalAlpha = 1; g.strokeStyle = ink; g.lineWidth = w * .95; g.stroke(q); if (s > 0) { const l = on(-.1, .03), r2 = on(.1, .03); if (Math.min(l.z, r2.z) > .1) line(g, [l.p, r2.p]); } }
  if (p.tears) for (const s of [-1, 1]) { const e = on(s * .38, .24), e2 = on(s * .42, .62); if (e.z < .1) continue; const k = (p.wt * 1.3 + (s > 0 ? .4 : 0)) % 1; g.fillStyle = '#9FE0FF'; g.strokeStyle = ink; g.lineWidth = w * .5; const q = mix2(e.p, e2.p, k), d = circle(q, R * .055, R * .085, rot); g.fill(d); g.stroke(d); }
  if (p.stache) { const c0 = on(0, .27), l = on(-.34, .36), r2 = on(.34, .36), m = on(0, .4); if (c0.z > .05) { const q = curve([c0.p, r2.p, m.p, l.p]); g.fillStyle = '#F4F1FA'; g.strokeStyle = ink; g.lineWidth = w * .8; g.fill(q); g.stroke(q); } }
  const M = (u, v) => on(u, .42 + v + (p.stache ? .1 : 0)).p; g.strokeStyle = ink; g.lineWidth = w * 1.25;
  if (on(0, .42).z > .05) {
    if (p.open > .05) { const o = p.open, q = curve([M(-.17, -.02 * o), M(0, -.05 * o), M(.17, -.02 * o), M(.13, .2 * o), M(0, .27 * o), M(-.13, .2 * o)]); g.fillStyle = '#5A1F3A'; g.fill(q); g.save(); g.clip(q); g.fillStyle = '#E8736B'; g.fill(circle(M(0, .27 * o), R * .13, R * .09)); g.restore(); g.stroke(q); }
    else if (p.mouth === 'smirk') line(g, [M(-.15, .045), M(.02, .07), M(.16, -.01), M(.2, -.06)]);
    else if (p.mouth === 'smile') line(g, [M(-.2, -.03), M(-.09, .055), M(.09, .055), M(.2, -.03)]);
    else if (p.mouth === 'frown') line(g, [M(-.15, .06), M(0, .005), M(.15, .06)]);
    else if (p.mouth === 'wobble') line(g, [M(-.19, .02), M(-.1, -.03), M(0, .03), M(.1, -.03), M(.19, .02)]);
    else if (p.mouth === 'grin') { const q = curve([M(-.27, -.1), M(-.1, -.03), M(.1, -.05), M(.33, -.2), M(.3, .0), M(.15, .15), M(-.03, .18), M(-.2, .09)], true, .14); g.fillStyle = '#fff'; g.fill(q); g.save(); g.clip(q); g.fillStyle = 'rgba(160,140,200,.35)'; g.fill(curve([M(-.3, .06), M(0, .12), M(.3, .0), M(.3, .3), M(-.3, .3)])); g.lineWidth = w * .5; for (let i = -3; i <= 4; i++) line(g, [M(i * .078 + .01, -.24), M(i * .07 + .0, .24)]); g.restore(); g.lineWidth = w * 1.2; g.stroke(q); line(g, [M(.31, -.24), M(.36, -.19), M(.37, -.13)]); line(g, [M(-.3, -.13), M(-.29, -.07)]); }
    else if (p.mouth === 'grit') { const q = curve([M(-.2, -.05), M(0, -.07), M(.2, -.05), M(.19, .09), M(0, .11), M(-.19, .09)]); g.fillStyle = '#fff'; g.fill(q); g.save(); g.clip(q); g.lineWidth = w * .6; for (let i = -2; i <= 2; i++) line(g, [M(i * .075, -.1), M(i * .075, .14)]); line(g, [M(-.25, .02), M(.25, .02)]); g.restore(); g.lineWidth = w * 1.1; g.stroke(q); }
    else line(g, [M(-.1, .01), M(.1, .005)]);
  }
  if (p.crack) { g.strokeStyle = ink; g.lineWidth = w * .9; const s = on(.62, -.28), t = on(.42, -.02), u = on(.66, .12), v = on(.5, .36); g.stroke(poly([s.p, t.p, u.p, v.p], false)); }
  g.restore();
}

// The acting face: real eyes (white, iris, two lids), a mouth made of a few numbers, so every expression can melt into the next.
// open: eye size; lt, lb: upper / lower lid 0…1; px, py: gaze; ps: pupil; brow, ba: height and angle; bd: one brow up; mw, mo, mc, mr: mouth width, opening, corners, roundness; teeth, grit, red (tired eyes), wet
export const FACE0 = { open: 1, lt: .1, lb: 0, px: 0, py: 0, ps: 1, brow: 0, ba: 0, bd: 0, mw: 1, mo: 0, mc: .2, mr: 0, mx: 0, teeth: 0, grit: 0, red: 0, wet: 0, joy: 0, sweat: 0, blush: 0, gog: 0, glow: 0 };
function face2(g, on, R, p, w, rot) {
  const ink = PAL.ink, q = { ...FACE0, ...p.F2 }, K = KITS[p.kit], skin = K.skin, skS = K.skinS; g.save(); g.lineCap = g.lineJoin = 'round';
  const r2 = (c, x, y) => add(c, rotv([x, y], rot));
  for (const s of [-1, 1]) { const e = on(s * .37, .02); if (e.z < .06) continue; const sx = lerp(.5, 1, e.sx), ew = R * .24 * sx * lerp(.94, 1.06, q.open / 1.3), eh = R * .295 * clamp(q.open, .3, 1.5), lt = clamp(q.lt + (q.wink && s === q.wink ? 1 : 0)), lb = clamp(q.lb), shut = lt + lb > .93;
    if (shut) { const u = q.joy ? -1 : 1; g.strokeStyle = ink; g.lineWidth = w * 1.45; line(g, [r2(e.p, -ew * 1.08, u * -eh * .0), r2(e.p, 0, u * eh * (q.joy ? .42 : .3)), r2(e.p, ew * 1.08, 0)]); if (!q.joy) { g.lineWidth = w; for (const k of [-.55, .55]) line(g, [r2(e.p, ew * k, eh * .26), r2(e.p, ew * k * 1.35, eh * .48)]); } }
    else {
      const E = circle(e.p, ew, eh, rot); g.fillStyle = '#FFFFFF'; g.fill(E); g.save(); g.clip(E); g.fillStyle = 'rgba(150,140,205,.30)'; g.fill(circle(r2(e.p, 0, -eh * .95), ew * 1.3, eh * .72, rot));
      if (q.red > 0) { g.globalAlpha = .28 * q.red; g.fillStyle = '#FF6A6A'; g.fill(E); g.globalAlpha = clamp(q.red * 1.2); g.strokeStyle = '#D8344E'; g.lineWidth = w * .42; for (let i = 0; i < 7; i++) { const a = i / 7 * TAU + s, d = (u, v) => r2(e.p, Math.cos(a + v) * ew * u, Math.sin(a + v) * eh * u); line(g, [d(1, 0), d(.82, .12), d(.7, -.05), d(lerp(.66, .48, q.red), .1)]); } g.globalAlpha = 1; }
      const pr = R * .118 * q.ps, gl_ = Math.max(1, Math.hypot(q.px, q.py)), c = r2(e.p, q.px / gl_ * (ew - pr * .7) * .86, q.py / gl_ * (eh - pr * .7) * .86); if (q.glow > 0) { g.fillStyle = '#FFC23D'; g.globalAlpha = q.glow; g.fill(circle(c, pr * 1.5 * sx, pr * 1.5)); g.globalAlpha = 1; g.strokeStyle = ink; g.lineWidth = w * .5; g.stroke(circle(c, pr * 1.5 * sx, pr * 1.5)); }
      g.fillStyle = ink; g.fill(circle(c, pr * lerp(.82, 1, sx), pr)); g.fillStyle = '#fff'; g.fill(circle(r2(c, -pr * .3, -pr * .36), pr * .34)); if (q.wet > 0) { g.fill(circle(r2(c, pr * .34, pr * .4), pr * .2)); g.globalAlpha = .75 * q.wet; g.fillStyle = '#9FE0FF'; g.fill(circle(r2(e.p, 0, eh * (1.12 - .16 * q.wet)), ew * 1.1, eh * .3, rot)); g.globalAlpha = 1; }
      const tl = clamp(q.ba * s * .0 + q.ba * .22, -.3, .3), lid = (lev, top) => { const y = top ? lerp(-eh * 1.05, eh * 1.02, lev) : lerp(eh * 1.05, -eh * .6, lev), sl = top ? tl * eh * -s : 0, far = top ? -eh * 2.4 : eh * 2.4, bow = (top ? -.1 : .12) * eh; return [[-ew * 1.5, y + sl * -1.2], [0, y + bow], [ew * 1.5, y + sl * 1.2], far]; };
      for (const [lev, top] of [[lt, 1], [lb, 0]]) if (lev > .01) { const [a, b, c2, far] = lid(lev, top), pa = [r2(e.p, ...a), r2(e.p, ...b), r2(e.p, ...c2)], pt = curve([...pa, r2(e.p, ew * 1.5, far), r2(e.p, -ew * 1.5, far)], true, .08); g.fillStyle = top ? skS : skin; g.globalAlpha = 1; g.fill(pt); if (top) { g.globalAlpha = .45; g.fillStyle = skin; g.fill(pt); g.globalAlpha = 1; } g.strokeStyle = ink; g.lineWidth = w * (top ? 1.15 : .7); line(g, pa); }
      g.restore(); g.strokeStyle = ink; g.lineWidth = w * 1.02; g.stroke(E); }
    if (q.bag > 0) { g.globalAlpha = .6 * q.bag; g.strokeStyle = '#8C6AA8'; g.lineWidth = w * .9; line(g, [r2(e.p, -ew * .8, eh * 1.15), r2(e.p, 0, eh * 1.32), r2(e.p, ew * .8, eh * 1.15)]); g.globalAlpha = 1; }
    const hi = q.brow * .17 + (q.bd && s * p.face === -1 ? q.bd * .16 : 0), yb = -.36 * clamp(q.open, .8, 1.35) - hi, b0 = on(s * .17, yb + q.ba * .14), m = on(s * .36, yb - .05), b1 = on(s * .58, yb + .01 - q.ba * .12); if (Math.min(b0.z, b1.z) > .02) { g.strokeStyle = ink; g.lineWidth = w * 2.05; line(g, [b0.p, m.p, b1.p]); }
    if (q.blush) { const k = on(s * .62, .26); if (k.z > .1) { g.globalAlpha = .55 * q.blush; g.fillStyle = '#F2858A'; g.fill(circle(k.p, R * .12 * k.sx, R * .06, rot)); g.globalAlpha = 1; } }
    if (q.tear > 0) { const e1 = on(s * .44, .25), e2 = on(s * .5, .72), kk = (p.wt * .9 + (s > 0 ? .5 : 0)) % 1; g.strokeStyle = '#9FE0FF'; g.lineWidth = R * .05; g.globalAlpha = .8 * q.tear; if (e1.z > .1) { g.stroke(curve([e1.p, mix2(e1.p, e2.p, .6), e2.p], false)); g.globalAlpha = q.tear; g.fillStyle = '#C9F0FF'; g.fill(circle(mix2(e1.p, e2.p, kk), R * .06, R * .085, rot)); } g.globalAlpha = 1; }
  }
  if (p.glasses) for (const s of [-1, 1]) { const e = on(s * .38, .02); if (e.z < .1) continue; const c = circle(e.p, R * .325 * lerp(.55, 1, e.sx), R * .325, rot); g.globalAlpha = .16; g.fillStyle = '#fff'; g.fill(c); g.globalAlpha = 1; g.strokeStyle = ink; g.lineWidth = w * 1.25; g.stroke(c); if (s > 0) { const l = on(-.08, .0), r = on(.08, .0); if (Math.min(l.z, r.z) > .1) line(g, [l.p, r.p]); } }
  if (q.gog > 0) { g.globalAlpha = clamp(q.gog * 3); for (const s of [-1, 1]) { const e = on(s * .38, .02); if (e.z < .06) continue; const sx = lerp(.55, 1, e.sx), c = circle(e.p, R * .37 * sx, R * .37, rot), c2 = circle(e.p, R * .29 * sx, R * .29, rot); const rg = new Path2D(); rg.addPath(c); rg.addPath(c2); g.fillStyle = '#C98A3E'; g.fill(rg, 'evenodd'); g.strokeStyle = ink; g.lineWidth = w * 1.1; g.stroke(c); g.lineWidth = w * .8; g.stroke(c2); g.fillStyle = 'rgba(190,235,255,.18)'; g.fill(c2); for (const u of [-1, 1]) { g.strokeStyle = ink; g.lineWidth = w * 1.9; line(g, [r2(e.p, 0, u * R * .3), r2(e.p, 0, u * R * .2)]); g.strokeStyle = '#E8D6A8'; g.lineWidth = w * .9; line(g, [r2(e.p, 0, u * R * .3), r2(e.p, 0, u * R * .2)]); } if (q.gcrack && s === 1) { g.strokeStyle = '#fff'; g.lineWidth = w * .7; for (let i = 0; i < 5; i++) { const a = i * 1.26 + .4; line(g, [r2(e.p, R * .04, 0), r2(e.p, Math.cos(a) * R * .14 * q.gcrack, Math.sin(a) * R * .17 * q.gcrack), r2(e.p, Math.cos(a + .25) * R * .27 * q.gcrack * sx, Math.sin(a + .25) * R * .27 * q.gcrack)]); } } const st = on(s * .8, 0), st2 = on(s * 1.25, -.02); if (st.z > 0) { g.strokeStyle = ink; g.lineWidth = w * 3.4; line(g, [st.p, st2.p]); g.strokeStyle = '#7A4A3E'; g.lineWidth = w * 1.8; line(g, [st.p, st2.p]); } } const l = on(-.08, 0), r = on(.08, 0); if (Math.min(l.z, r.z) > .05) { g.strokeStyle = ink; g.lineWidth = w * 2.6; line(g, [l.p, r.p]); g.strokeStyle = '#C98A3E'; g.lineWidth = w * 1.2; line(g, [l.p, r.p]); } g.globalAlpha = 1; }
  if (p.stache) { const c0 = on(0, .27), l = on(-.34, .36), r = on(.34, .36), m = on(0, .4); if (c0.z > .05) { const k = curve([c0.p, r.p, m.p, l.p]); g.fillStyle = '#F4F1FA'; g.strokeStyle = ink; g.lineWidth = w * .8; g.fill(k); g.stroke(k); } }
  const yy = .53 + (p.stache ? .09 : 0) + Math.max(0, q.open - 1) * .16, M = (u, v) => on(u + q.mx * .1, yy + v).p, o = clamp(q.mo, 0, 1.4), W = .265 * q.mw * lerp(1, .5, q.mr), c = q.mc; if (on(0, .45).z > .04) {
    g.strokeStyle = ink; g.lineWidth = w * 1.3; const cy = -c * .09;
    if (q.grit > .5) { const k = curve([M(-W * 1.5, -.02 + cy * .6), M(0, -.035), M(W * 1.5, -.02 + cy * .6), M(W * 1.34, .21), M(0, .27), M(-W * 1.34, .21)], true, .14); g.fillStyle = '#fff'; g.fill(k); g.save(); g.clip(k); g.fillStyle = 'rgba(150,140,205,.35)'; g.fill(curve([M(-W * 1.6, -.08), M(W * 1.6, -.08), M(W * 1.5, .03), M(0, .02), M(-W * 1.5, .03)])); g.lineWidth = w * .42; for (let i = -2; i <= 2; i++) line(g, [M(i * W * .56, -.08), M(i * W * .5, .3)]); g.lineWidth = w * .6; line(g, [M(-W * 1.6, .1), M(0, .118), M(W * 1.6, .1)]); g.restore(); g.lineWidth = w * 1.1; g.stroke(k); }
    else if (o < .06) { const sm = q.smirk ?? 0; line(g, [M(-W * .95, cy + sm * .05), M(-W * .4, c * .035 + sm * .04), M(W * .4, c * .035), M(W * .95, cy - sm * .09)]); if (Math.abs(c) > .7) { for (const s of [-1, 1]) { g.lineWidth = w * .9; line(g, [M(s * W * 1.02, cy - .035), M(s * W * 1.1, cy + .02)]); } } }
    else { const h = .13 + .34 * o, k = curve([M(-W, cy), M(-W * .5, cy * .45 - .03 * (1 + o) * (1 - Math.max(0, c) * .6)), M(0, -.035 * (1 + o) + (c > 0 ? .012 : -.01)), M(W * .5, cy * .45 - .03 * (1 + o) * (1 - Math.max(0, c) * .6)), M(W, cy), M(W * lerp(.78, .92, q.mr), h * .66 + cy * .3), M(0, h), M(-W * lerp(.78, .92, q.mr), h * .66 + cy * .3)]); g.fillStyle = '#4A1733'; g.fill(k); g.save(); g.clip(k); g.fillStyle = '#E8636B'; g.fill(circle(M(0, h * 1.02), R * .2 * q.mw, R * .36 * h)); if (q.teeth > .2 || (o > .1 && q.mr < .4)) { g.fillStyle = '#fff'; g.fill(curve([M(-W * 1.3, cy - .1), M(W * 1.3, cy - .1), M(W * .9, cy * .5 + .07), M(0, .07 + .03 * o), M(-W * .9, cy * .5 + .07)])); } g.restore(); g.stroke(k); }
  }
  if (q.sweat > 0) for (const [u, v, d] of [[.72, -.42, 0], [-.8, -.3, .5]]) { const k = (p.wt * 1.1 + d) % 1, e = on(u, v + k * .3); if (e.z < .05) continue; g.globalAlpha = q.sweat * (1 - k * .6); g.fillStyle = '#BFEFFF'; g.strokeStyle = ink; g.lineWidth = w * .5; const dr = curve([r2(e.p, 0, -R * .1), r2(e.p, R * .05, R * .01), r2(e.p, 0, R * .06), r2(e.p, -R * .05, R * .01)]); g.fill(dr); g.stroke(dr); g.globalAlpha = 1; }
  g.restore();
}

const kit = (top, topS, hem, hemS, skin, skinS, hair, hairS, o = {}) => ({ top, topS, hem, hemS, scarf: o.scarf ?? hem, scarfS: o.scarfS ?? hemS, skin, skinS, tuft: hair, tuftS: hairS, ...o });
export const KITS = {
  hero: kit(PAL.jacket, PAL.jacketS, PAL.hem, PAL.hemS, PAL.skin, PAL.skinS, '#FFC23D', '#D9782B', { scarf: PAL.scarf, scarfS: PAL.scarfS, tails: 1 }),
  kid: kit('#E8A04A', '#A85F3C', '#C97A35', '#84472F', PAL.skin, PAL.skinS, '#FFC23D', '#D9782B'),
  kade: kit('#34498C', '#1E2A5E', '#26356E', '#17204A', '#FFE3CF', '#C9A0B6', '#F4F1FF', '#A9A4D6', { hair: 'spikes', scarf: '#58C8FF', scarfS: '#2F7FC0' }),
  mira: kit('#DCE6F6', '#8E9CCB', '#9DB6E0', '#6378B4', '#F7EFF7', '#BDAFD6', '#7FB6E8', '#4870B6', { hair: 'bob' }),
  bix: kit('#8DA04A', '#4C6236', '#6F7F38', '#3C4C2C', '#CF9566', '#8C5B50', '#4A2E2A', '#2A1822', { hair: 'curls', glasses: 1 }),
  gor: kit('#B5483F', '#6B2838', '#8C3436', '#54202E', '#EBBB92', '#AD786E', '#5A3A2E', '#35202A', { hair: 'flat', head: .74, wide: 1.28 }),
  pell: kit('#9A8FD0', '#5A508C', '#766BB0', '#463C74', '#96634A', '#5C3A3E', '#2B2238', '#191226', { hair: 'pony' }),
  headm: kit('#2E2746', '#17122B', '#3E3560', '#221B3C', '#F3DCCB', '#B99AAE', '#E9E6F2', '#A8A2C4', { hair: 'hat', coat: 1, glove: '#FFFFFF', gloveS: '#BDB8D8', scarf: '#F4F0FA', scarfS: '#B4AED0', stache: 1 }),
  wren: kit(PAL.coat, PAL.coatS, PAL.mantle, PAL.mantleS, PAL.skin, PAL.skinS, '#FFC23D', '#D9782B', { hair: 'long', coat: 1 }),
  wrenY: kit('#E2604F', '#8E3148', '#B8463F', '#6E2439', PAL.skin, PAL.skinS, '#FFC23D', '#D9782B', { hair: 'long' }),
  mom: kit('#C98A5A', '#84503F', '#A86B45', '#6B3E35', PAL.skin, PAL.skinS, '#9A6240', '#5E3832', { hair: 'bun' }),
  e0: kit('#C7623A', '#7C3434', '#9C4A32', '#5E2830', '#FFE3CF', '#C9A0B6', '#6B4030', '#3E242A', { hair: 'flat' }),
  e1: kit('#5B7FA6', '#34496F', '#45658A', '#283A5C', '#96634A', '#5C3A3E', '#2B2238', '#191226', { hair: 'curls' }),
  e2: kit('#7B8C5A', '#465439', '#5F6E44', '#36412E', '#F7EFE0', '#BDA9C0', '#C9783A', '#7C4230', { hair: 'bob' }),
  e3: kit('#A65A86', '#5F3160', '#84456C', '#47254C', '#EBBB92', '#AD786E', '#3A2A4A', '#221830', { hair: 'spikes' }),
};
Object.assign(KITS, {
  pops: kit('#8A5A48', '#54344E', '#6E4440', '#40283C', '#F2D2B8', '#B98F92', '#F4F1FF', '#B4AED0', { hair: 'pops', glasses: 1, stache: 1 }),
  dad: kit('#5A6EA8', '#364478', '#465890', '#2A3462', PAL.skin, PAL.skinS, '#FFC23D', '#D9782B', { coat: 1 }),
  teach: kit('#B4566E', '#74324E', '#8E4058', '#5A2640', '#F4D6BE', '#BD929A', '#7A4A3A', '#4C2A30', { hair: 'bun', glasses: 1 }),
  mail: kit('#4A7FC0', '#2C4F88', '#3A659C', '#223E6E', '#B97A56', '#7C4A48', '#2B2238', '#191226', { hair: 'flat' }),
  keeper: kit('#F0A030', '#B06A28', '#C97F28', '#8A4E28', '#F4D0B0', '#B98A84', '#6B4030', '#3E242A', { hair: 'spikes', glove: '#7FD08A', gloveS: '#4A9A6A' }),
  girl: kit('#F0708A', '#A8405E', '#D0506E', '#862E4E', '#F8DCC4', '#C29A9E', '#C9583A', '#7C3430', { hair: 'pony' }),
  driver: kit('#3E5E78', '#263A52', '#2E4A62', '#1C2C42', '#E8B890', '#A87A6E', '#4A3A3A', '#2A2028', { hair: 'flat', stache: 0 }),
  lady: kit('#D8A04A', '#96643A', '#B88038', '#7C4E34', '#96634A', '#5C3A3E', '#2B2238', '#191226', { hair: 'bun' }),
  bixpj: kit('#8FC0E8', '#5A86BC', '#74A6D4', '#46709E', '#CF9566', '#8C5B50', '#4A2E2A', '#2A1822', { hair: 'curls', glasses: 1 }),
});
KITS.pell2 = KITS.pell; KITS.kid2 = { ...KITS.kid, scarf: PAL.scarf, scarfS: PAL.scarfS, tails: 1 }; KITS.old = { ...KITS.wren, hair: null };
// hair, in head units: +x is the way the face looks, y down. `back` goes behind the head, `front` on top of it
const HAIR = {
  spikes: { front: [[[-1.0, .2], [-1.34, -.3], [-1.02, -.42], [-1.3, -.95], [-.78, -.86], [-.78, -1.45], [-.28, -1.06], [.02, -1.6], [.36, -1.04], [.84, -1.36], [.8, -.8], [1.04, -.5], [.6, -.6], [.36, -.4], [.1, -.66], [-.2, -.42], [-.46, -.68], [-.72, -.2]]], sharp: 1 },
  bob: { back: [[[-1.02, .95], [-1.3, .2], [-1.18, -.6], [-.7, -1.14], [.1, -1.24], [.8, -1.0], [1.08, -.4], [.6, .2], [-.3, .98]]], front: [[[-.98, .42], [-1.06, -.35], [-.68, -1.0], [0, -1.17], [.7, -.99], [1.03, -.36], [.8, -.34], [.72, -.56], [.55, -.3], [.4, -.56], [.2, -.34], [.02, -.62], [-.26, -.3], [-.5, -.46], [-.62, .05], [-.68, .62]]], sharpF: 1 },
  flat: { front: [[[-.72, -.66], [-.66, -1.12], [-.3, -1.2], [.3, -1.2], [.66, -1.12], [.72, -.66], [.3, -.84], [-.3, -.84]]] },
  pops: { back: [[[-.9, .55], [-1.32, .3], [-1.3, -.35], [-.95, -.55], [-.7, .0]]], front: [[[-.95, .3], [-1.16, -.02], [-1.02, -.42], [-.74, -.4], [-.66, .1]], [[.84, .1], [.94, -.34], [1.1, -.22], [1.06, .16]]] },
  pony: { back: [[[-.7, -.9], [-1.35, -1.05], [-1.95, -.6], [-2.0, .25], [-1.72, -.1], [-1.6, .2], [-1.4, -.35], [-.8, -.3]]], front: [[[-1.0, .1], [-1.03, -.45], [-.55, -1.03], [.1, -1.13], [.72, -.9], [.98, -.4], [.5, -.62], [-.1, -.7], [-.58, -.36], [-.84, .12]]] },
  long: { back: [[[.1, -1.08], [-.8, -1.0], [-1.28, -.3], [-1.36, .6], [-1.75, 1.45], [-1.28, 1.3], [-1.2, 1.9], [-.8, 1.35], [-.5, 1.6], [-.2, .7]]], front: [[[-.98, .3], [-1.05, -.4], [-.6, -1.02], [.1, -1.13], [.76, -.88], [.99, -.36], [.5, -.62], [-.1, -.56], [-.56, -.24], [-.78, .3]]] },
  bun: { back: [[[-.55, -.9], [-1.0, -1.5], [-.55, -1.95], [-.02, -1.6], [-.1, -1.0]], [[-1.0, .5], [-1.14, -.3], [-.6, -1.1], [.1, -1.1], [-.3, .5]]], front: [[[-.98, .32], [-1.05, -.4], [-.6, -1.02], [.1, -1.13], [.76, -.88], [1.0, -.3], [.66, -.5], [.3, -.74], [-.3, -.5], [-.66, -.1], [-.78, .3]]] },
};
export function heroParts(p) {
  const S = p.S, f = p.face, K = KITS[p.kit], y = clamp(p.yaw, -1, 1), V = (x, yy) => [x * S, yy * S], o = [];
  const LEG = .36, hip = [p.x + p.hx * S, p.y - (LEG - p.drop) * S], up = [Math.sin(p.lean * f), -Math.cos(p.lean * f)], rt = [-up[1], up[0]];
  const loc = (u, v) => add(hip, add(mul(rt, u * S), mul(up, v * S)));            // torso frame: u right, v up
  const wd = lerp(1, .8, Math.abs(y)) * (K.wide ?? 1), sh = .245, sw = .088 * wd, cs = Math.cos(y * 1.1);
  const nearR = f > 0 ? -1 : 1;                                                    // the arm on the viewer's side when turned
  const neck = loc(f * y * .012, .275), R = .148 * S * (K.head ?? 1);
  const ht = p.lean * f * .5 + p.htilt, hd = add(neck, rotv([0, -R * .93], ht)); hd[0] += f * y * R * .1;
  const shoulder = s => loc(s * sw, sh), hipJ = s => loc(s * .043 * lerp(1, .55, Math.abs(y)), .01);
  const ft = s => { const q = s < 0 ? p.lf : p.rf; return [p.x + q[0] * S, p.y + q[1] * S]; };
  // ---- legs
  const leg = s => { const a = hipJ(s), b = sub(ft(s), [0, .045 * S]), bn = (s < 0 ? p.lk : p.rk) ?? (Math.abs(y) > .3 ? -f : -s), lk2 = clamp(len(sub(b, a)) / (.339 * S), 1, p.legK ?? 1.06), [k, b2] = ik(a, b, .175 * S * lk2, .165 * S * lk2, bn);
    o.push({ p: tube(bend(a, k, b2), [.047 * S, .036 * S]), c: PAL.trou, s: PAL.trouS, k: .022 * S });
    const q = s < 0 ? p.lf : p.rf, tilt = (q[2] || 0) * f, dir = Math.abs(y) > .2 ? f : s, B = (x, yy) => add(b2, rotv([x * dir * S, yy * S], tilt));
    o.push({ p: curve([B(-.042, -.035), B(.032, -.04), B(.05, -.005), B(.095, .012), B(.108, .043), B(-.045, .045), B(-.052, .01)]), c: PAL.boot, s: PAL.bootS, k: .018 * S,
      deco: g => { g.fillStyle = PAL.sole; const q2 = poly([B(-.07, .032), B(.12, .032), B(.12, .06), B(-.07, .06)]); g.fill(q2); g.lineWidth = .006 * S; g.stroke(poly([B(-.07, .032), B(.12, .032)], false)); } }); };
  // ---- arms
  const arm = s => { const a = shoulder(s), t = s < 0 ? p.lh : p.rh, bn = s < 0 ? p.lb : p.rb, kind = s < 0 ? p.lhand : p.rhand;
    const tgt = add(a, add(mul(rt, t[0] * S), mul(up, t[1] * S - 0))), sk = clamp(len(sub(tgt, a)) / (.244 * S), 1, 1.6); const [e, h] = ik(a, tgt, .125 * S * sk, .12 * S * sk, bn), c = bend(a, e, h, 14, .35), d = sub(c[14], c[11]), ang = Math.atan2(d[1], d[0]);
    if (kind !== 'hide' && kind !== 'pocket') hand(add(h, mul([Math.cos(ang), Math.sin(ang)], .036 * S * (t[3] ?? 1))), ang, .041 * S * (t[3] ?? 1), kind, o, K.glove ?? K.skin, K.gloveS ?? K.skinS, (t[2] ?? 1) * (d[0] >= 0 ? 1 : -1));
    o.push({ p: tube(kind === 'pocket' ? c : c.slice(0, 14), u => S * lerp(.05, .042, u) * (K.wide ?? 1), true, kind === 'pocket'), c: K.top, s: K.topS, k: .02 * S, deco: g => { g.lineWidth = .005 * S; const m = c[7]; line(g, [add(m, [-.02 * S, -.012 * S]), add(m, [.006 * S, .004 * S])]); } });
    if (kind === 'pocket') { if (s === order[1] || Math.abs(y) <= .3) { const m = f * y * .055, k = s < 0 ? -1 : 1, e0 = Math.abs(y) > .3 ? m + k * .005 : k * .005, P = (u, v) => loc(u, v); o.push({ p: curve([P(e0, .088), P(e0 + k * .05, .088), P(e0 + k * .082, .02), P(e0 + k * .08, -.005), P(e0, -.005)], true, .09), c: K.top, s: K.topS, k: .006 * S }); } return; }
    o.push({ p: tube([c[12], c[13], c[14]], [.045 * S, .045 * S], false, false), c: K.hem, s: K.hemS, k: .014 * S }); };
  // ---- scarf tails (behind)
  const tails = () => { if (p.tailPts) { p.tailPts.forEach((pts, i) => o.push({ p: tube(pts, u => S * lerp(.02, .036, ss(u)), false, false), c: K.scarf, s: K.scarfS, k: .014 * S, deco: g => { g.lineWidth = .005 * S; const n = pts.length; for (const u of [n - 3, n - 2]) { const a = pts[u], d = sub(pts[u + 1], pts[u - 1]), m = mul([-d[1], d[0]], .06 * S / Math.max(1, len(d))); line(g, [add(a, m), sub(a, m)]); } } })); return; } for (const i of [0, 1]) { const n0 = loc(-f * (.035 + .02 * i), .262), pts = [], L = .3 - .07 * i, wv = p.wind;
      for (let j = 0; j <= 9; j++) { const u = j / 9, a = lerp(1.45, .12, clamp(Math.abs(wv))) + i * .12, w = Math.sin(p.wt * 7 - u * 5 + i * 1.3) * .045 * u * (0.35 + Math.abs(wv)); pts.push([n0[0] - f * Math.sign(wv || 1) * (Math.cos(a) * u * L + .012 * u) * S, n0[1] + (Math.sin(a) * u * L + w) * S]); }
      o.push({ p: tube(pts, u => S * lerp(.02, .034, ss(u)), false, false), c: K.scarf, s: K.scarfS, k: .014 * S, deco: g => { g.lineWidth = .005 * S; for (const u of [7, 8]) { const a = pts[u], d = sub(pts[u + 1], pts[u - 1]), n = mul([-d[1], d[0]], .06 * S / len(d)); line(g, [add(a, n), sub(a, n)]); } } }); } };
  const far = y * f > 0 ? 1 : -1, back = Math.abs(y) > .15 ? far : -1;              // limb order: the far side first
  const order = Math.abs(y) > .15 ? [f > 0 ? 1 : -1, f > 0 ? -1 : 1] : [-1, 1];
  if (K.tails) tails();
  if (p.arms !== 'front') arm(order[0]);
  leg(order[0]); leg(order[1]);
  if (p.arms === 'front' && Math.abs(y) > .3) arm(order[0]);
  // hood behind the neck
  o.push({ p: curve([loc(-.1 * wd, .235), loc(-.105 * wd - f * y * .03, .3), loc(-f * y * .03, .335), loc(.105 * wd - f * y * .03, .3), loc(.1 * wd, .235), loc(0, .2)]), c: K.hem, s: K.hemS, k: .02 * S });
  // torso
  const coat = !!K.coat, hw = coat ? .15 : .1, hv = coat ? -.19 : -.035, sway = coat ? p.wind * .05 * -f : 0;
  const T = curve([loc(-.075 * wd, .272), loc(-.112 * wd, .215), loc(-.113 * wd, .1), loc(-.104 * wd, .03), loc(-hw * wd + sway, hv), loc(sway, hv - .012), loc(hw * wd + sway, hv), loc(.104 * wd, .03), loc(.113 * wd, .1), loc(.112 * wd, .215), loc(.075 * wd, .272), loc(0, .285)]);
  o.push({ p: T, c: K.top, s: K.topS, k: .035 * S, deco: g => {
    const m = f * y * .055; g.lineWidth = .0065 * S;
    if (coat) { g.strokeStyle = PAL.trim; g.lineWidth = .012 * S; line(g, [loc(m, .27), loc(m * 1.1, .1), loc(m + sway, hv)]); g.strokeStyle = PAL.ink; g.lineWidth = .005 * S; line(g, [loc(m - .009, .27), loc(m * 1.1 - .009, .1), loc(m - .009 + sway, hv)]); return; }
    line(g, [loc(m, .25), loc(m * 1.15, .12), loc(m, -.04)]);                       // zip
    line(g, [loc(m - .078 * cs, .02), loc(m - .05 * cs, .085), loc(m + .05 * cs, .085), loc(m + .078 * cs, .02)]);   // pouch
    line(g, [loc(-.11 * wd, .16), loc(-.075 * wd, .145)]); line(g, [loc(.11 * wd, .14), loc(.08 * wd, .125)]);
  } });
  if (!coat) o.push({ p: curve([loc(-.108 * wd, .01), loc(0, -.002), loc(.108 * wd, .01), loc(.104 * wd, -.036), loc(0, -.05), loc(-.104 * wd, -.036)]), c: K.hem, s: K.hemS, k: .014 * S });
  if (p.arms === 'front' && Math.abs(y) <= .3) arm(order[0]);
  arm(order[1]);
  // neck + scarf wrap
  o.push({ p: curve([loc(-.06, .235), loc(-.078, .268), loc(-.05, .3), loc(.05, .3), loc(.078, .268), loc(.06, .235), loc(0, .222)]), c: K.scarf, s: K.scarfS, k: .02 * S, deco: g => { g.lineWidth = .005 * S; line(g, [loc(-.07, .262), loc(0, .245), loc(.07, .268)]); } });
  const Hq = (x, yy) => add(hd, rotv([f * (x - .0) * R, yy * R], ht)), hr = HAIR[K.hair], tc = p.tuftC ?? K.tuft, ts = p.tuftC ?? K.tuftS, hsw = q => q.map(([x, yy]) => Hq(x + (yy > .3 ? Math.sin(p.wt * 2.4 + yy * 2) * .05 * yy - p.wind * .12 * yy : 0), yy));
  const hp = (q, sharp) => o.push({ p: sharp ? poly(hsw(q)) : curve(hsw(q)), c: tc, s: ts, k: R * .16, w: .0062 * S });
  if (hr?.back) hr.back.forEach(q => hp(q));
  // tuft: a small zigzag bolt of hair
  const top = rotv([-f * (p.hyaw ?? y) * R * .12, -R * .96], ht), tz = p.tuft, Z = (x, yy) => add(hd, add(top, rotv([f * x * R, yy * R], ht + tz * f)));
  const bolt = () => o.push({ p: poly([Z(-.16, .12), Z(-.3, -.3), Z(-.04, -.25), Z(-.16, -.74), Z(.4, -.2), Z(.12, -.2), Z(.2, .12)]), c: tc, s: ts, k: R * .09, w: .006 * S });
  if (!K.hair || K.hair === 'long') bolt();
  o.push({ p: circle(hd, R), c: K.skin, s: K.skinS, k: R * .34, head: 1, clip: false, deco: g => face(g, hd, R, p.glasses === undefined ? { ...p, glasses: K.glasses, stache: K.stache } : p, .0105 * S * (K.head ?? 1)) });
  if (hr?.front && !p.nohair) hr.front.forEach(q => hp(q, hr.sharp)); if (K.hair === 'bob') o.at(-1).deco = g => { g.strokeStyle = ts; g.lineWidth = .009 * S; for (const q of [[[-.1, -1.05], [-.5, -.8], [-.75, -.3]], [[.1, -1.05], [.1, -.8], [.02, -.66]], [[.3, -1.0], [.5, -.75], [.56, -.5]]]) g.stroke(curve(q.map(v => Hq(...v)), false)); g.strokeStyle = 'rgba(255,255,255,.75)'; g.lineWidth = .014 * S; g.stroke(curve([[-.62, -.72], [-.3, -.9], [.1, -.95]].map(v => Hq(...v)), false)); };
  if (K.hair === 'curls') { const cs2 = [...Array(9)].map((_, i) => { const a = -Math.PI * (.13 + .85 * i / 8), q = Hq(Math.cos(a) * .92, Math.sin(a) * .9 - .12); return circle(q, R * (.3 + .06 * (i % 2))); }); cs2.forEach(c => o.push({ p: c, c: tc, s: ts, k: R * .12, w: .0045 * S })); o.push({ p: curve([Hq(-.8, -.5), Hq(-.5, -1.0), Hq(.5, -1.0), Hq(.8, -.5), Hq(.3, -.66), Hq(-.3, -.66)]), c: tc, s: ts, k: R * .05, w: 0, noOut: 1 }); }
  if (K.hair === 'hat') { o.push({ p: curve([Hq(-1.02, .35), Hq(-1.16, -.2), Hq(-.85, -.7), Hq(-.6, -.5), Hq(-.74, .3)]), c: tc, s: ts, k: R * .1 }); o.push({ p: poly([Hq(-.7, -.72), Hq(-.78, -2.05), Hq(0, -2.16), Hq(.78, -2.05), Hq(.7, -.72)]), c: '#2A2342', s: '#130E26', k: R * .3 }); o.push({ p: poly([Hq(-.71, -.78), Hq(-.735, -1.12), Hq(0, -1.06), Hq(.735, -1.12), Hq(.71, -.78), Hq(0, -.7)]), c: PAL.trim, s: PAL.trimS, k: R * .1, w: .004 * S }); o.push({ p: curve([Hq(-1.3, -.78), Hq(-.6, -.6), Hq(0, -.55), Hq(.6, -.6), Hq(1.3, -.78), Hq(.6, -.82), Hq(0, -.78), Hq(-.6, -.82)]), c: '#2A2342', s: '#130E26', k: R * .06 }); }
  return { parts: o, head: hd, R, neck, hip, hands: null };
}
export function drawHero(g, p, L = LIGHT) { const r = heroParts(p); drawParts(g, r.parts, .0125 * p.S, .0062 * p.S, L); return r; }

// ---------- mage ----------
export const MAGE = () => ({ x: 0, y: 0, S: 720, face: 1, lean: 0, drop: 0, yaw: .5, hyaw: null, htilt: 0, hpitch: 0, la: [-.1, .27], ra: [.2, .03], lb: 1, rb: -1, lhand: 'fist', rhand: 'open', wind: .3, wt: 0, glow: 1, mask: 1, crackT: 0, shards: 1, slit: 1 });
export function mageParts(p) {
  const S = p.S, f = p.face, y = p.yaw, o = [], base = [p.x, p.y], hipY = .46 - p.drop, up = [Math.sin(p.lean * f), -Math.cos(p.lean * f)], rt = [-up[1], up[0]];
  const hip = [p.x, p.y - hipY * S], loc = (u, v) => add(hip, add(mul(rt, u * S), mul(up, v * S)));
  const n1 = i => (vnoise(p.wt * 1.7 + i * 3.1) - .5) * 2, wv = p.wind, gy = (u, v) => [p.x + u * S, p.y - v * S];
  const R = .108 * S, neck = loc(0, .335), hd = add(neck, rotv([f * y * .02 * S, -R * .85], p.lean * f * .5 + p.htilt));
  // cloak behind: blown by the wind
  const ck = []; for (let i = 0; i <= 8; i++) { const u = i / 8, x = lerp(-.25, .22, u) - f * wv * .2 * (1 - Math.abs(u - .35)); ck.push(gy(x + n1(i) * .012, (i % 2 ? .0 : .05) + .01 + Math.abs(n1(i + 9)) * .02)); }
  o.push({ p: poly([loc(-.13, .3), loc(-.19, .12), ...ck, loc(.19, .12), loc(.13, .3)]), c: PAL.mantle, s: PAL.mantleS, k: .03 * S });
  const arm = s => { const a = loc(s * .125, .27), t = s < 0 ? p.la : p.ra, tgt = add(a, [t[0] * S, t[1] * S]), [e, h] = ik(a, tgt, .165 * S, .16 * S, s < 0 ? p.lb : p.rb), c = bend(a, e, h, 14, .3), d = sub(c[14], c[11]), ang = Math.atan2(d[1], d[0]);
    hand(add(h, mul([Math.cos(ang), Math.sin(ang)], .02 * S)), ang, .034 * S, s < 0 ? p.lhand : p.rhand, o, '#3B3358', '#211A3C', d[0] >= 0 ? 1 : -1);
    o.push({ p: tube(c, u => S * lerp(.055, .068, ss(u)), true, false), c: PAL.coat, s: PAL.coatS, k: .025 * S });
    o.push({ p: tube([c[12], c[13], c[14]], [.07 * S, .072 * S], false, false), c: PAL.trim, s: PAL.trimS, k: .014 * S }); return h; };
  const order = y * f > 0 ? [1, -1] : [-1, 1], hands = {};
  hands[order[0]] = arm(order[0]);
  // coat
  const hm = []; for (let i = 0; i <= 8; i++) { const u = i / 8; hm.push(gy(lerp(-.19, .19, u) - f * wv * .05 + n1(i + 20) * .008, (i % 2 ? .012 : .035))); }
  o.push({ p: poly([loc(-.1, .33), loc(-.145, .24), loc(-.105, .04), ...hm, loc(.105, .04), loc(.145, .24), loc(.1, .33)]), c: PAL.coat, s: PAL.coatS, k: .05 * S, deco: g => {
    const m = f * y * .05; g.strokeStyle = PAL.trim; g.lineWidth = .012 * S; line(g, [loc(m, .3), loc(m, .05), gy(m - f * wv * .05, -.01)]); g.strokeStyle = PAL.ink; g.lineWidth = .0045 * S;
    line(g, [loc(m - .009, .3), loc(m - .009, .05), gy(m - .009 - f * wv * .05, -.01)]); for (const k of [-.09, .07, .12]) line(g, [loc(k * .8, .0), gy(k * 1.3 - f * wv * .04, .03)]); } });
  o.push({ p: curve([loc(-.112, .065), loc(0, .05), loc(.112, .065), loc(.108, .025), loc(0, .008), loc(-.108, .025)]), c: PAL.trim, s: PAL.trimS, k: .012 * S });
  // hood back, mantle with points
  if (p.mask > .5) o.push({ p: curve([loc(-.085, .3), add(hd, rotv([-R * 1.18, R * .2], p.htilt)), add(hd, rotv([-R * .85 - f * R * .25, -R * .95], p.htilt)), add(hd, rotv([-f * R * .55, -R * 1.5], p.htilt)), add(hd, rotv([R * .85 - f * R * .25, -R * .95], p.htilt)), add(hd, rotv([R * 1.18, R * .2], p.htilt)), loc(.085, .3)]), c: PAL.mantle, s: PAL.mantleS, k: .035 * S });
  o.push({ p: poly([loc(-.05, .36), loc(-.2, .305), loc(-.235, .2), loc(-.15, .235), loc(-.09, .165), loc(0, .225), loc(.09, .165), loc(.15, .235), loc(.235, .2), loc(.2, .305), loc(.05, .36)]), c: PAL.mantle, s: PAL.mantleS, k: .035 * S,
    deco: g => { g.strokeStyle = PAL.trim; g.lineWidth = .011 * S; g.stroke(poly([loc(-.235, .2), loc(-.15, .235), loc(-.09, .165), loc(0, .225), loc(.09, .165), loc(.15, .235), loc(.235, .2)], false)); } });
  hands[order[1]] = arm(order[1]);
  const Hh = (x, yy) => add(hd, rotv([x * R, yy * R], p.htilt + p.lean * f * .5)), my = (p.hyaw ?? y) * f;
  if (p.mask > .5) {
    o.push({ p: curve([Hh(-.98, .15), Hh(-.75, -.72), Hh(0, -1.08), Hh(.75, -.72), Hh(.98, .15), Hh(.6, .95), Hh(-.6, .95)]), c: '#150F2A', s: '#150F2A', k: 0 });
    o.push({ p: maskPath(Hh, my), c: PAL.mask, s: PAL.maskS, k: R * .26, clip: false, deco: g => maskFace(g, Hh, my, R, p) });
  }
  return { parts: o, head: hd, R, hip, neck, hands, Hh, my };
}
export const maskPath = (H, my) => { const m = my * .22; return curve([H(-.72 + m, -.5), H(0 + m, -.8), H(.72 + m, -.5), H(.74 + m, .1), H(.42 + m, .72), H(m * 1.25, 1.2), H(-.42 + m, .72), H(-.74 + m, .1)], true, .155); };
export function maskFace(g, H, my, R, p) {
  const m = my * .42; g.save(); g.lineCap = g.lineJoin = 'round';
  const sl = curve([H(m, -.52), H(m + .1, -.05), H(m, .5), H(m - .1, -.05)]); g.fillStyle = '#2A1038'; g.strokeStyle = PAL.ink; g.lineWidth = R * .07; g.stroke(sl); g.fill(sl);
  if (p.slit > 0) { g.globalAlpha = clamp(p.slit); g.fillStyle = PAL.magic; g.fill(curve([H(m, -.44), H(m + .07, -.05), H(m, .42), H(m - .07, -.05)])); g.fillStyle = '#fff'; g.fill(curve([H(m, -.26), H(m + .025, -.04), H(m, .2), H(m - .025, -.04)])); g.globalAlpha = 1; }
  g.strokeStyle = PAL.ink; g.lineWidth = R * .045; for (const s of [-1, 1]) { line(g, [H(m + s * .24, -.2), H(m + s * .46, -.27), H(m + s * .6, -.16)]); line(g, [H(m + s * .24, .12), H(m + s * .4, .22)]); }
  if (p.crackT > 0) { const pts = [[.1, -.82], [-.06, -.55], [.13, -.3], [-.1, -.02], [.12, .25], [-.04, .5], [.08, .8], [0, 1.18]], n = p.crackT * (pts.length - 1), q = []; for (let i = 0; i < pts.length; i++) if (i <= n) q.push(H(m + pts[i][0], pts[i][1])); g.lineWidth = R * .06; if (q.length > 1) g.stroke(poly(q, false));
    if (p.crackT > .5) { g.lineWidth = R * .04; g.stroke(poly([H(m + .13, -.3), H(m + .34, -.42), H(m + .5, -.36)], false)); g.stroke(poly([H(m - .1, -.02), H(m - .36, .1), H(m - .5, .02)], false)); } }
  g.restore();
}
export function drawMage(g, p, L = LIGHT) {
  const r = mageParts(p); 
  if (p.shards > 0) for (let i = 0; i < 5; i++) { const a = -Math.PI / 2 + (i - 2) * .5 + p.htilt, d = r.R * (2.05 + .1 * Math.sin(p.wt * 2 + i * 1.7)) * lerp(.9, 1, p.shards), c = add(r.head, [Math.cos(a) * d, Math.sin(a) * d]), h = r.R * (.62 - Math.abs(i - 2) * .1), q = (x, y2) => add(c, rotv([x * h, y2 * h], a + Math.PI / 2));
    drawParts(g, [{ p: poly([q(0, -1), q(.26, .1), q(0, .55), q(-.26, .1)]), c: PAL.trim, s: PAL.trimS, k: h * .25 }], .007 * p.S, .004 * p.S, L); }
  drawParts(g, r.parts, .0115 * p.S, .0055 * p.S, L); return r;
}
// ---------- walk ----------
// u: cycles. Returns feet, bob. Body speed = 4·A·S per cycle, so planted feet do not slide.
export function walk(u, A = .1, B = .05, dir = 1) {
  const foot = v => { v -= Math.floor(v); if (v < .5) return [dir * (A - 4 * A * v), 0, v < .08 ? -.3 * (1 - v / .08) : 0]; const w = (v - .5) * 2; return [dir * (-A + 2 * A * ss(w)), -Math.sin(Math.PI * w) * B, lerp(.55, -.3, w)]; };
  return { lf: foot(u), rf: foot(u + .5), bob: (1 - Math.cos(u * 2 * TAU)) * .5 * .018 };
}
