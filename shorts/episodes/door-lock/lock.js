import { THREE, mat, mesh, box, cyl, rot } from '../../engine/kit.js';
import { Brush, Evaluator, SUBTRACTION, ADDITION } from 'three-bvh-csg';

// ---- lock dimensions (x = key direction, y = up, cut face at z = 0) ----
export const R = .8, PX = [-.84, -.42, 0, .42, .84], REST = -.2, DRV = .6, TOP = 2.6, SH = 1.4, KL = 2.62;
export const RIGHT = [.25, -.05, .15, -.1, .08], WRONG = [-.08, .22, .34, .12, -.1], LEN = RIGHT.map(h => R - h);
export const keyTop = (H, u) => u > KL ? -9 : Math.min(.42, -.35 + (KL - u) * 1.4, ...H.map((h, i) => h + Math.max(0, Math.abs(u - PX[i] - SH) - .07) * 1.4));
export const ride = (H, i, s) => { let m = REST; for (let d = -.05; d <= .051; d += .025) m = Math.max(m, keyTop(H, PX[i] + SH + s + d)); return m; };
export const C = { steel: 0x2f5fc4, steelCut: 0x7fb0ff, gold: 0xf0a51e, goldCut: 0xffd257, pin: 0xff4438, drv: 0x17b89a, spring: 0xe6ecf5, dark: 0x1c1730 };

export function pinGeo(len, r = .14) { return new THREE.LatheGeometry([[0, 0], [r * .45, 0], [r, .1], [r, len - .015], [r - .015, len], [0, len]].map(p => new THREE.Vector2(...p)), 28); }
function springGeo() {
  const p = []; for (let i = 0; i <= 160; i++) { const a = i / 160; p.push(new THREE.Vector3(Math.cos(a * Math.PI * 12) * .1, a, Math.sin(a * Math.PI * 12) * .1)); }
  return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p), 220, .022, 6);
}
export function makeKey(H, color) {
  const g = new THREE.Group(), s = new THREE.Shape(); s.moveTo(-.4, -.5); s.lineTo(KL - .12, -.5); s.lineTo(KL, -.36);
  for (let u = KL; u >= 0; u -= .02) s.lineTo(u, keyTop(H, u)); s.lineTo(-.4, .42);
  const metal = mat(0xdfe6ee, { metal: .35 });
  mesh(new THREE.ExtrudeGeometry(s, { depth: .2, bevelEnabled: false }).translate(0, 0, -.1), metal, 0, 0, 0, g);
  const b = new THREE.Shape(); b.absarc(0, 0, .72, 0, Math.PI * 2); const h = new THREE.Path(); h.absarc(-.38, 0, .16, 0, Math.PI * 2, true); b.holes.push(h);
  mesh(new THREE.ExtrudeGeometry(b, { depth: .22, bevelSize: .06, bevelThickness: .06, bevelSegments: 4, curveSegments: 40 }).translate(0, 0, -.11), mat(color, { gloss: .8 }), -1, -.04, 0, g);
  return g;
}

export function makeLock() {
  const ev = new Evaluator(); ev.useGroups = true; ev.attributes = ['position', 'normal', 'uv'];
  const steel = mat(C.steel), steelCut = mat(C.steelCut, { blot: .18 }), gold = mat(C.gold, { metal: .5 }), goldCut = mat(C.goldCut, { blot: .18 }), dark = mat(C.dark, { blot: .2 }), dark2 = mat(0x7a3d10, { blot: .2 });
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
    low: mesh(pinGeo(LEN[i]), mat(C.pin, { gloss: 1 }), x, 0, 0, spin), up: mesh(pinGeo(DRV), mat(C.drv, { gloss: 1 }), x, 0, 0, g), spr: mesh(springGeo(), mat(C.spring), x, 0, 0, g),
    ring: mesh(rot(new THREE.TorusGeometry(.185, .035, 10, 36), Math.PI / 2, 0, 0), mat(0xffffff, { glow: 1.6, blot: 0 }), x, 0, 0, g) }));
  const good = makeKey(RIGHT, 0x4f9d5d), bad = makeKey(WRONG, 0xc64a43); spin.add(good, bad);
  const line = mesh(box(2.5, .04, .04), mat(0xffffff, { glow: 1.6, blot: 0 }), 0, R, .2, g); line.castShadow = false; pins.forEach(p => p.ring.castShadow = false);
  return { g, spin, front, pins, good, bad, line };
}

