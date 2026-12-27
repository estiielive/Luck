import { THREE, mat, mesh, box, cyl, planks, canvasTex, lights, seg, back, drop, lerp, clamp, rnd } from '../../engine/engine.js';
import { Brush, Evaluator, SUBTRACTION, INTERSECTION, ADDITION } from 'three-bvh-csg';

// ---- lock dimensions (x = key direction, y = up, cut face at z = 0) ----
const R = .8, PX = [-.84, -.42, 0, .42, .84], REST = -.2, DRV = .6, TOP = 2.6, SH = 1.4, KL = 2.62;
const RIGHT = [.25, -.05, .15, -.1, .08], WRONG = [-.08, .22, .34, .12, -.1], LEN = RIGHT.map(h => R - h);
const keyTop = (H, u) => u > KL ? -9 : Math.min(.42, -.35 + (KL - u) * 1.4, ...H.map((h, i) => h + Math.max(0, Math.abs(u - PX[i] - SH) - .07) * 1.4));
const ride = (H, i, s) => { let m = REST; for (let d = -.05; d <= .051; d += .025) m = Math.max(m, keyTop(H, PX[i] + SH + s + d)); return m; };
const C = { steel: 0x5d83a6, steelCut: 0xa9c4d8, gold: 0xd39b3a, goldCut: 0xf2cd74, pin: 0xd9574a, drv: 0x3f9384, spring: 0xc9ced6, dark: 0x3a3440 };

const rot = (g, x, y, z) => (g.rotateX(x), g.rotateY(y), g.rotateZ(z), g);
function pinGeo(len, r = .14) { return new THREE.LatheGeometry([[0, 0], [r * .45, 0], [r, .1], [r, len - .015], [r - .015, len], [0, len]].map(p => new THREE.Vector2(...p)), 28); }
function springGeo() {
  const p = []; for (let i = 0; i <= 160; i++) { const a = i / 160; p.push(new THREE.Vector3(Math.cos(a * Math.PI * 12) * .1, a, Math.sin(a * Math.PI * 12) * .1)); }
  return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p), 220, .022, 6);
}
function makeKey(H, color) {
  const g = new THREE.Group(), s = new THREE.Shape(); s.moveTo(-.4, -.5); s.lineTo(KL - .12, -.5); s.lineTo(KL, -.36);
  for (let u = KL; u >= 0; u -= .02) s.lineTo(u, keyTop(H, u)); s.lineTo(-.4, .42);
  const metal = mat(0xd5dade, { blot: .25 });
  mesh(new THREE.ExtrudeGeometry(s, { depth: .2, bevelEnabled: false }).translate(0, 0, -.1), metal, 0, 0, 0, g);
  const b = new THREE.Shape(); b.absarc(0, 0, .72, 0, Math.PI * 2); const h = new THREE.Path(); h.absarc(-.38, 0, .16, 0, Math.PI * 2, true); b.holes.push(h);
  mesh(new THREE.ExtrudeGeometry(b, { depth: .22, bevelSize: .06, bevelThickness: .06, bevelSegments: 4, curveSegments: 40 }).translate(0, 0, -.11), mat(color), -1, -.04, 0, g);
  return g;
}

function makeLock() {
  const ev = new Evaluator(); ev.useGroups = true; ev.attributes = ['position', 'normal', 'uv'];
  const steel = mat(C.steel), steelCut = mat(C.steelCut, { blot: .18 }), gold = mat(C.gold), goldCut = mat(C.goldCut, { blot: .18 }), dark = mat(C.dark, { blot: .2 }), dark2 = mat(0x8a5f22, { blot: .2 });
  const br = (geo, m, x = 0, y = 0, z = 0) => { const b = new Brush(geo, m); b.position.set(x, y, z); b.updateMatrixWorld(); return b; };
  const sub = (a, b) => { const r = ev.evaluate(a, b, SUBTRACTION); r.updateMatrixWorld(); return r; };
  const xc = (r, l) => rot(cyl(r, l, r, 64), 0, 0, Math.PI / 2);
  let hou = br(box(2.5, 3.9, 2), steel, 0, .8, 0), plug = br(xc(R - .012, 2.6), gold, -.05, 0, 0);
  const fl = ev.evaluate(plug, br(xc(.98, .14), gold, -1.35, 0, 0), ADDITION); fl.updateMatrixWorld(); plug = fl;
  hou = sub(hou, br(xc(R, 4), dark));
  for (const x of PX) { hou = sub(hou, br(cyl(.165, TOP), dark, x, TOP / 2, 0)); plug = sub(plug, br(cyl(.165, 1.2), dark2, x, REST + .6, 0)); }
  plug = sub(plug, br(box(4, .98, .24), dark2, 0, -.05, 0));
  const half = (b, s, m) => { const o = sub(b, br(box(8, 8, 4), m, 0, 0, 2 * s)); o.castShadow = o.receiveShadow = true; return o; };
  const g = new THREE.Group(), spin = new THREE.Group(), front = new THREE.Group(); g.add(spin, front);
  g.add(half(hou, 1, steelCut)); spin.add(half(plug, 1, goldCut)); front.add(half(hou, -1, steelCut), half(plug, -1, goldCut));
  mesh(box(.5, .22, .5), mat(0x9aa3ad), 1.5, 0, 0, spin);
  const pins = PX.map((x, i) => ({
    low: mesh(pinGeo(LEN[i]), mat(C.pin), x, 0, 0, spin), up: mesh(pinGeo(DRV), mat(C.drv), x, 0, 0, g), spr: mesh(springGeo(), mat(C.spring), x, 0, 0, g),
    ring: mesh(rot(new THREE.TorusGeometry(.185, .035, 10, 36), Math.PI / 2, 0, 0), mat(0xffffff, { flat: true, blot: 0 }), x, 0, 0, g) }));
  const good = makeKey(RIGHT, 0x4f9d5d), bad = makeKey(WRONG, 0xc64a43); spin.add(good, bad);
  const line = mesh(box(2.5, .04, .04), mat(0xffffff, { flat: true, blot: 0 }), 0, R, .2, g); line.castShadow = false; pins.forEach(p => p.ring.castShadow = false);
  return { g, spin, front, pins, good, bad, line };
}

function pot(parent, x, y, z, s = 1) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(s); parent.add(g);
  mesh(cyl(.38, .75, .52), mat(0xc06a45), 0, .38, 0, g); mesh(cyl(.57, .16), mat(0xcf7a52), 0, .78, 0, g);
  const leaf = mat(0x5c8f4a, { blot: .45 }), leaf2 = mat(0x74a558, { blot: .45 });
  for (let i = 0; i < 9; i++) { const a = i * 2.4, r = .18 + .3 * rnd(), m = mesh(new THREE.SphereGeometry(.3 + rnd() * .16, 24, 16), i % 2 ? leaf : leaf2, Math.cos(a) * r, 1.1 + i * .1, Math.sin(a) * r, g); m.scale.y = 1.15; }
}

function bench() {
  const s = new THREE.Scene(); lights(s, -5, 9, 9, 8);
  mesh(box(18, .5, 14), mat(0xffffff, { map: planks('#b98352', '#4a2c18', 5, 1.4, 1.75), blot: .3 }), 0, -1.72, 3.5, s);
  mesh(box(26, 16, .3), mat(0xffffff, { map: planks('#8fa9a3', '#3c4f4e', 9, 1, 1), blot: .22 }), 0, 4, -4.6, s);
  // window with a street view
  mesh(box(3.7, 3.9, .2), mat(0xf0e6d2), -.6, 5.2, -4.4, s);
  mesh(box(3.2, 3.4, .1), mat(0xffffff, { flat: true, blot: .15, scale: .8, map: canvasTex(512, 544, (g, w, h) => {
    const k = g.createLinearGradient(0, 0, 0, h); k.addColorStop(0, '#a9cbd6'); k.addColorStop(1, '#f1e6c8'); g.fillStyle = k; g.fillRect(0, 0, w, h);
    g.lineWidth = 3; g.strokeStyle = '#2a2228'; const sh = (c, p) => { g.fillStyle = c; g.beginPath(); p.forEach(q => g.lineTo(...q)); g.closePath(); g.fill(); g.stroke(); };
    g.fillStyle = '#7fa35c'; g.fillRect(0, 430, w, 120); sh('#d8b58a', [[60, 440], [60, 290], [240, 290], [240, 440]]); sh('#8c4a43', [[40, 295], [150, 190], [260, 295]]);
    sh('#7fa0bd', [[300, 440], [300, 250], [470, 250], [470, 440]]); sh('#4f5a70', [[280, 255], [385, 150], [490, 255]]);
    [[90, 320], [180, 320], [330, 290], [410, 290]].forEach(([x, y]) => sh('#f5cd5b', [[x, y], [x + 34, y], [x + 34, y + 42], [x, y + 42]]));
  }) }), -.6, 5.2, -4.27, s).castShadow = false;
  mesh(box(.12, 3.4, .2), mat(0xf0e6d2), -.6, 5.2, -4.2, s); mesh(box(3.2, .12, .2), mat(0xf0e6d2), -.6, 5.2, -4.2, s); mesh(box(4.1, .2, .7), mat(0xe2d5bb), -.6, 3.2, -4.1, s);
  // clutter
  mesh(box(5, .18, 1.1), mat(0x9a6a40), 4.6, 4.4, -4, s);
  [[3.0, 0xd9a441, .7], [3.75, 0x4d8b83, .55], [4.4, 0xc65a4b, .85]].forEach(([x, c, h]) => { mesh(cyl(.28, h), mat(c), x, 4.5 + h / 2, -3.9, s); mesh(cyl(.3, .08), mat(0xd8dade), x, 4.53 + h, -3.9, s); });
  pot(s, -3.3, -1.47, -2.6, 1.25);
  mesh(cyl(.42, 1), mat(0xe0a83c), 2.7, -.97, -2.3, s); [[0xc64a43, -.14, .1], [0x3f7f9a, .05, -.12], [0x4a4450, .16, .2]].forEach(([c, x, a]) => { mesh(cyl(.07, 1.7), mat(c), 2.7 + x, -.2, -2.3, s).rotation.z = a; });
  [-.8, .8].forEach(x => mesh(box(.5, .32, 2.3), mat(0xc79a63), x, -1.31, 0, s)); // stand
  return s;
}

function burglar() {
  const g = new THREE.Group(), skin = mat(0xe3b48d), blk = mat(0x35313d), wht = mat(0xffffff, { flat: true, blot: 0 });
  const str = canvasTex(64, 256, (c, w, h) => { for (let i = 0; i < 8; i++) { c.fillStyle = i % 2 ? '#38343f' : '#ece6d8'; c.fillRect(0, i * h / 8, w, h / 8); } });
  mesh(new THREE.CapsuleGeometry(.62, 1.0, 12, 32), mat(0xffffff, { map: str }), 0, 1.75, 0, g);
  mesh(new THREE.SphereGeometry(.56, 36, 24), skin, 0, 3.15, 0, g);
  mesh(new THREE.SphereGeometry(.6, 36, 16, 0, 7, 0, 1.25), blk, 0, 3.22, 0, g); mesh(rot(new THREE.TorusGeometry(.56, .1, 12, 40), Math.PI / 2, 0, 0), blk, 0, 3.4, 0, g);
  const band = mesh(new THREE.SphereGeometry(.585, 36, 16, 0, 7, 1.32, .42), blk, 0, 3.15, 0, g);
  const eyes = new THREE.Group(); g.add(eyes); [-.2, .2].forEach(x => { mesh(new THREE.SphereGeometry(.13, 20, 14), wht, x, 3.17, .5, eyes); mesh(new THREE.SphereGeometry(.055, 14, 10), blk, x, 3.17, .62, eyes); });
  mesh(new THREE.SphereGeometry(.1, 16, 12), skin, 0, 2.97, .57, g);
  [-.27, .27].forEach(x => { mesh(cyl(.2, 1), blk, x, .6, 0, g); mesh(new THREE.CapsuleGeometry(.18, .25, 8, 16).rotateX(1.57), blk, x, .16, .12, g); });
  const arm = (x) => { const a = new THREE.Group(); a.position.set(x, 2.2, .1); mesh(cyl(.16, 1.1), mat(0x4a4552), 0, -.5, 0, a); mesh(new THREE.SphereGeometry(.2, 18, 12), blk, 0, -1.1, 0, a); g.add(a); return a; };
  const l = arm(-.62), r = arm(.62); return { g, l, r, eyes };
}

function house() {
  const s = new THREE.Scene(); lights(s, -6, 10, 13, 10);
  const wall = (w, h, x, y) => mesh(box(w, h, .4), mat(0xffffff, { map: planks('#e3cfa6', '#5b4a38', 8, w / 4, h / 4), blot: .18 }), x, y, -.1, s);
  wall(6, 14, -4.55, 2); wall(6, 14, 4.8, 2); wall(3.4, 6, .12, 6.0);
  const trim = mat(0xf6efe0); mesh(box(.3, 6.1, .7), trim, -1.5, .05, 0, s); mesh(box(.4, 6.1, .7), trim, 1.68, .05, 0, s); mesh(box(3.9, .4, .8), trim, .11, 3.15, 0, s);
  mesh(box(30, .4, 8), mat(0xb9b2a4, { blot: .35, scale: .7 }), 0, -3.05, 3.8, s); mesh(box(2.7, .08, 1.3), mat(0xa8583f, { blot: .4, scale: 5 }), 0, -2.8, 1.6, s);
  pot(s, 2.9, -2.85, 1.1, 1.2); pot(s, -2.75, -2.85, .9, .95);
  mesh(cyl(.28, .7, .38, 6), mat(0xf8d468, { flat: true }), 2.75, 2.35, .55, s); mesh(cyl(.42, .22, .12, 6), mat(0x3d3a44), 2.75, 2.8, .55, s); mesh(box(.2, .5, .5), mat(0x3d3a44), 2.75, 2.75, .25, s);
  // inside
  mesh(box(9, 9, .2), mat(0xe9a86a, { blot: .15 }), .5, 1, -7, s); mesh(box(9, .3, 7), mat(0xffffff, { map: planks('#c58d58', '#54321c', 5, 1, 1) }), .5, -2.98, -3.7, s);
  [-3.6, 4.6].forEach(x => mesh(box(.2, 9, 7), mat(0xdf9a5e), x, 1, -3.7, s));
  const co = mat(0x4d8b83), cu = mat(0x66a69b); mesh(box(3, .7, 1.3), co, .3, -2.4, -5.4, s); mesh(box(3, 1.5, .45), co, .3, -1.6, -6.1, s);
  [-1.35, 1.95].forEach(x => mesh(box(.4, 1.15, 1.4), co, x, -2.15, -5.4, s)); [-.42, 1.02].forEach(x => mesh(box(1.38, .3, 1.2), cu, x, -1.92, -5.3, s));
  mesh(box(1.6, 1.1, .1), mat(0xf2e4c2), .3, .7, -6.85, s); mesh(new THREE.SphereGeometry(.3, 24, 16), mat(0xd9574a), .3, .7, -6.8, s).scale.z = .1;
  const glow = new THREE.PointLight(0xffd9a0, 28, 14); glow.position.set(.4, 2.2, -3.4); s.add(glow);
  // door, hinged on the left
  const hinge = new THREE.Group(); hinge.position.set(-1.3, 0, 0); s.add(hinge); const red = mat(0xb8463d), in2 = mat(0xa53c35);
  mesh(box(2.62, 5.7, .24), red, 1.31, 0, 0, hinge);
  [[.7, 1.75], [1.92, 1.75], [.7, -1.5], [1.92, -1.5]].forEach(([x, y]) => { mesh(box(.9, 1.7, .08), in2, x, y, .13, hinge); mesh(box(.66, 1.44, .08), red, x, y, .17, hinge); });
  const lock = new THREE.Group(); lock.position.set(2.2, .42, .12); hinge.add(lock); const brass = mat(0xd8a544);
  mesh(rot(cyl(.3, .1), Math.PI / 2, 0, 0), mat(0xb98630), 0, 0, .05, lock); const face = new THREE.Group(); face.position.z = .12; lock.add(face);
  mesh(rot(cyl(.2, .1), Math.PI / 2, 0, 0), brass, 0, 0, 0, face); mesh(box(.045, .2, .02), mat(0x2b2530), 0, 0, .055, face);
  const k = makeKey(RIGHT, 0x4f9d5d); k.scale.set(.2, .26, .26); mesh(rot(cyl(.24, .2), Math.PI / 2, 0, 0), brass, 2.2, .42, -.2, hinge); k.rotation.y = Math.PI / 2; face.add(k);
  mesh(rot(cyl(.2, .1), Math.PI / 2, 0, 0), brass, 2.2, -.5, .17, hinge); const knob = mesh(new THREE.SphereGeometry(.25, 32, 20), brass, 2.2, -.5, .42, hinge);
  const bolt = mesh(box(.7, .2, .16), mat(0xd5dade), 2.55, .42, .03, hinge);
  const pop = PX.map((_, i) => { const g = new THREE.Group(); s.add(g); const l = mesh(pinGeo(LEN[i]), mat(C.pin), 0, -LEN[i], 0, g); mesh(pinGeo(DRV), mat(C.drv), 0, .01, 0, g); return g; });
  const b = burglar(); s.add(b.g); return { s, hinge, face, key: k, bolt, knob, pop, b };
}

export default function (timing) {
  const L = Object.fromEntries(timing.lines.map(l => [l.id, l]));
  const w = (id, word, n = 0) => L[id].words.filter(x => x[0].toLowerCase().replace(/[^a-z']/g, '') === word)[n][1];
  const lock = makeLock(), B = bench(), Hs = house(); B.add(lock.g);
  const T = { slice: L.slice.start, jam: L.jam.start, trick: L.trick.start, wrong: L.wrong.start, right: L.right.start, line: L.line.start, open: L.open.start, bolt: w('open', 'the') - .05, inn: w('open', 'and') - .1, loop: L.loop.start, end: timing.duration };
  const drops = PX.map((_, i) => w('jam', 'springs') + i * .17), shut = w('jam', 'jam');
  const turn = w('line', 'nothing');
  const white = new THREE.Color(0xffffff), red = new THREE.Color(0xff4a3d), green = new THREE.Color(0x58d468);
  const view = (cam, p, q, k, t) => { const v = p.map((a, i) => lerp(a, q[i], k)); cam.position.set(v[0] + Math.sin(t * .9) * .05, v[1] + Math.cos(t * .7) * .04, v[2]); cam.lookAt(v[3], v[4], v[5]); cam.fov = 36; };

  function doorShot(t, cam) {
    const h = Hs, hook = t < T.slice, loop = t >= T.loop, close = [.9, .75, 5.3, .9, .4, 0], wide = [-.5, .9, 17, .1, -.5, 0];
    h.s.background = new THREE.Color(0xdfe5dc);
    h.hinge.rotation.y = h.face.rotation.z = 0; h.bolt.position.x = 2.55; h.key.visible = false; h.b.g.visible = false; h.pop.forEach(p => p.visible = false);
    if (hook) {
      h.pop.forEach((p, i) => {
        const a = .02 + i * .13, k = back(t, a - .1, a + .3), out = 0; p.visible = t > a - .1;
        p.position.set(lerp(lerp(.9, .34 + i * .28, k), .9, out), lerp(lerp(.42, 1.36 + .06 * Math.sin(t * 5 + i), k), .42, out), lerp(lerp(.2, .75, k), .2, out));
        p.scale.setScalar(.5 * Math.max(.02, k * (1 - out))); p.rotation.z = (1 - k) * 4 + Math.sin(t * 4 + i) * .08; });
      view(cam, close, wide, seg(t, w('hook', 'guarding') - .15, w('hook', 'house') + .2) * .8, t);
    } else if (loop) {
      const b = h.b; b.g.visible = true; const inn = back(t, T.loop, T.loop + .5); b.g.position.set(lerp(-5, -.82, inn), -2.8 + Math.abs(Math.sin(t * 9)) * .12 * (1 - inn), 1.35); b.g.rotation.y = .45;
      const try_ = t > T.loop + .6 ? 1 : 0, sh = Math.sin(t * 38) * .035 * try_ * (Math.sin(t * 5) > -.3 ? 1 : 0);
      b.r.rotation.set(-1.25 + sh * 3, 0, 1.12); b.l.rotation.set(-.3, 0, -.35); b.eyes.position.x = Math.sin(t * 3) * .05; h.hinge.rotation.y = sh * .12; b.g.rotation.z = sh * .6;
      const duck = seg(t, T.end - .75, T.end - .2); b.g.position.y -= duck * 5; b.g.position.x -= duck * 1.5;
      view(cam, [-.3, .7, 14, .1, -.5, 0], close, seg(t, T.end - .95, T.end - .03), t);
    } else {
      h.key.visible = true; h.key.position.z = .09; h.face.rotation.z = -1.35 * seg(t, T.bolt - .1, T.bolt + .4);
      h.bolt.position.x = 2.55 - .42 * seg(t, T.bolt + .2, T.bolt + .65); h.hinge.rotation.y = 1.75 * seg(t, T.inn, T.inn + .75);
      view(cam, [-.1, 1.0, 4.5, 1.05, .2, 0], [.1, .3, 11.5, .15, -.55, -2], seg(t, T.inn - .05, T.inn + .7), t);
    }
    return h.s;
  }

  function benchShot(t, cam) {
    const { spin, front, pins, good, bad, line } = lock; B.background = new THREE.Color(0xdfe5dc);
    // front half slides off
    const cut = seg(t, T.slice + .35, T.slice + 1.15); front.visible = cut < .995; front.position.set(cut * -1.2, -cut * 4.5 * cut, cut * 5.5); front.rotation.x = cut * .5;
    // keys: s = how far each still has to travel
    const wi = w('wrong', 'push'), wo = T.right - .25, ri = T.right + .35;
    const sb = t < wo ? lerp(4.4, 0, seg(t, wi, wi + 1.05)) : lerp(0, 5, seg(t, wo, wo + .4)), sg = lerp(4.4, 0, seg(t, ri, w('right', 'exactly') - .1));
    bad.visible = t > T.wrong - .05 && t < wo + .4; good.visible = t > ri - .1; bad.position.x = -SH - sb; good.position.x = -SH - sg;
    const H = good.visible ? RIGHT : WRONG, s = good.visible ? sg : bad.visible ? sb : 9;
    // pins
    const pull = seg(t, w('trick', 'every') - .15, w('trick', 'pin') + .25) * (1 - seg(t, T.wrong - .45, T.wrong - .08)), split = back(t, w('trick', 'cut') - .05, w('trick', 'cut') + .3) * pull;
    const inW = t > wi + 1.05 && t < wo, inR = t > w('right', 'exactly') - .1, showCut = t > w('trick', 'each') - .1 && t < T.wrong - .4;
    pins.forEach((p, i) => {
      const upY = TOP - .22 - DRV - LEN[i], d = drop(t, drops[i], .42); let y = lerp(upY, Math.max(REST, ride(H, i, s)), d);
      const cutY = y + LEN[i], g = split * .42; p.low.position.set(PX[i] * (1 + pull * .12), y - pull * .1, pull * 1.5); p.up.position.set(PX[i] * (1 + pull * .12), cutY + .008 + g, pull * 1.5);
      const b = cutY + DRV + .008; p.spr.position.y = b; p.spr.scale.y = TOP - b;
      p.ring.visible = showCut || inW || inR; p.ring.position.set(p.low.position.x, (showCut ? cutY - pull * .1 + g / 2 + .04 : cutY), p.low.position.z);
      p.ring.material.color.copy(showCut ? white : inR ? green : red); p.ring.scale.setScalar(showCut ? back(t, w('trick', 'each') - .1 + i * .13, w('trick', 'each') + .15 + i * .13) + .001 : inR ? 1 + .25 * (1 - seg(t, T.line - .1 + i * .1, T.line + .2 + i * .1)) * (t > T.line - .1 ? 1 : 0) : 1);
      if (spin.rotation.x && t > turn) p.ring.visible = false;
    });
    // plug motion: free wiggle, then jammed jitter, then a real turn
    const free = Math.sin((t - T.slice - 1.2) * 5.5) * .55 * seg(t, T.slice + 1.2, T.slice + 1.5) * (1 - seg(t, T.jam - .15, T.jam + .1));
    const jit = (a, b) => t > a && t < b ? Math.sin(t * 55) * .018 : 0;
    const go = seg(t, turn, turn + 1.1);
    if (t < T.jam + .1) pins.forEach(p => { p.low.position.applyAxisAngle(new THREE.Vector3(1, 0, 0), -free); p.low.rotation.x = -free; }); else pins.forEach(p => { p.low.rotation.x = 0; }); // lifted pins stay put
    spin.rotation.x = free + jit(shut, shut + .75) + jit(w('wrong', 'it'), wo) - go * 1.45;
    if (go > 0) pins.forEach(p => p.ring.visible = false);
    line.visible = (t > wi + .9 && t < wo) || t > ri; line.material.color.copy(t > T.line ? green : white); line.scale.y = 1 + 1.6 * (t > T.line ? 1 - seg(t, T.line, T.line + .5) : 0);
    // camera
    const A = [-3.6, 2.6, 12.5, -.05, .15, 0], Z = [-1.2, 1.9, 10.2, 0, .1, 0], K = [-4.4, 2.4, 15, -.95, -.1, 0], G = [-1.0, 1.5, 9.6, 0, .25, 0];
    if (t < T.jam) view(cam, A, Z, seg(t, T.slice + .3, T.jam), t);
    else if (t < T.trick) view(cam, Z, [.9, 1.7, 9.7, 0, .3, 0], seg(t, T.jam, T.trick), t);
    else if (t < T.wrong - .1) view(cam, [.9, 1.7, 9.7, 0, .3, 0], [-1.3, 1.9, 9.6, 0, .1, .8], seg(t, T.trick, T.trick + 1.2), t);
    else if (t < wi + 1.1) view(cam, [-1.3, 1.9, 9.6, 0, .1, .8], K, seg(t, T.wrong - .1, T.wrong + .45), t);
    else if (t < T.right - .2) view(cam, K, G, seg(t, wi + 1.1, wi + 1.7), t);
    else if (t < T.line - .3) view(cam, G, K, seg(t, T.right - .2, T.right + .35), t);
    else if (t < turn - .1) view(cam, K, G, seg(t, T.line - .3, T.line + .4), t);
    else view(cam, G, [-3.9, 2.9, 12.4, -.6, .0, 0], seg(t, turn - .1, turn + .8), t);
    return B;
  }
  const wi = w('wrong', 'push'), ri = T.right + .35, re = w('right', 'exactly') - .1;
  const sfx = [...PX.map((_, i) => ['pop', .02 + i * .13, .5 + i * .06]), ['whoosh', w('hook', 'guarding') - .15, .5], ['slice', T.slice + .3, .7],
    ...drops.map((d, i) => ['clack', d + .25, .7]), ['thunk', shut, .8], ['whoosh', w('trick', 'every') - .15, .4], ['snap', w('trick', 'cut'), .8], ...PX.map((_, i) => ['pop', w('trick', 'each') - .05 + i * .13, .45 + i * .06]),
    ...PX.map((_, i) => ['tick', wi + .35 + i * .13, .6]), ['thunk', w('wrong', 'it'), .7], ['buzz', w('wrong', 'budge'), .6], ['whoosh', T.right - .25, .4],
    ...PX.map((_, i) => ['tick', lerp(ri, re, .42 + i * .11), .6]), ...PX.map((_, i) => ['note' + i, T.line + i * .1, .5]), ['slide', turn, .7], ['clack', turn + 1, .8],
    ['clack', T.bolt, .7], ['thunk', T.bolt + .55, 1], ['whoosh', T.inn, .6], ['ding', T.inn + .45, .6], ['whoosh', T.loop, .4], ['rattle', T.loop + .7, .7], ['rattle', T.loop + 1.5, .7], ['whoosh', T.end - .95, .55]];
  return { sfx, update: (t, cam) => t < T.slice || t >= T.bolt - .15 ? doorShot(t, cam) : benchShot(t, cam) };
}
