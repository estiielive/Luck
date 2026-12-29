// The host. buildCharacter(config) -> { group, pose(p, t), cfg }. All of it is procedural, so every option is just data.
import * as THREE from 'three';
import { toon, mesh, clamp, lerp, ss, rng } from './toon.js';
import { REST } from './poses.js'; import { live, feel, lips } from './acting.js';

export const OPTIONS = {
  head: ['ball', 'human'],
  build: ['slim', 'athletic', 'buff', 'heavy'],
  hair: ['none', 'topknot', 'buzz', 'fade', 'afro', 'curls', 'locs', 'spiky', 'swept', 'long', 'ponytail', 'mohawk'],
  facialHair: ['none', 'stubble', 'mustache', 'goatee', 'beard'],
  eyes: ['dot', 'toon', 'cool'],
  top: ['tank', 'tee', 'longsleeve', 'hoodie', 'jacket', 'suit', 'shirtless'],
  bottom: ['pants', 'joggers', 'shorts'],
  extras: ['sash', 'belt', 'weights', 'chain', 'earrings', 'headband', 'cap', 'beanie', 'glasses', 'shades', 'headphones', 'cape', 'backpack'],
};
export const DEFAULT = {
  name: 'Host', head: 'ball', build: 'athletic', height: 1, headSize: 1,
  skin: '#f7f5ef', hair: 'none', hairColor: '#17131a', facialHair: 'none', eyes: 'dot', eyeColor: '#4a2c1a',
  top: 'tee', topColor: '#ff5a36', underColor: '#f4f1ea', bottom: 'pants', bottomColor: '#24304f', shoeColor: '#f4f1ea', soleColor: '#c9c3b8',
  extras: [], extraColor: '#8c1f3a', chestText: '', glowColor: '', rimColor: '',
};
export const PRESETS = {
  classic: { name: 'Classic', topColor: '#ff5a36' },
  street: { name: 'Street', head: 'human', skin: '#b9763f', hair: 'curls', facialHair: 'goatee', eyes: 'toon', top: 'hoodie', topColor: '#2f6bff', bottom: 'joggers', bottomColor: '#1c1f2a', extras: ['earrings', 'chain'], extraColor: '#e8c14a' },
  fighter: { name: 'Fighter', build: 'buff', hair: 'spiky', hairColor: '#1a1420', eyes: 'cool', top: 'tank', topColor: '#f2c230', bottomColor: '#6b1f2e', extras: ['headband', 'weights', 'sash'], extraColor: '#c8322f' },
  explorer: { name: 'Explorer', head: 'human', skin: '#e9b48c', hair: 'swept', hairColor: '#6b3f22', facialHair: 'beard', eyes: 'toon', eyeColor: '#2f6f4f', top: 'jacket', topColor: '#7a8b3f', bottomColor: '#5b4632', extras: ['backpack', 'belt'], extraColor: '#c06a2b' },
  suit: { name: 'Suit', build: 'slim', eyes: 'dot', top: 'suit', topColor: '#1f2430', bottomColor: '#1f2430', shoeColor: '#17131a', extras: ['shades'], extraColor: '#c8322f' },
};

const BUILD = {
  //        shoulder half-width, torso widths (hip,waist,chest,top), depths, arm radii (shoulder,bicep,elbow,forearm,wrist), leg radii (thigh top,thigh,knee,calf,ankle)
  slim: { sh: .165, w: [.115, .1, .135, .12], d: [.085, .075, .095, .075], a: [.05, .05, .042, .044, .034], l: [.08, .078, .056, .056, .042] },
  athletic: { sh: .195, w: [.13, .118, .172, .15], d: [.095, .085, .115, .085], a: [.056, .062, .048, .054, .038], l: [.095, .096, .064, .068, .046] },
  buff: { sh: .265, w: [.145, .135, .23, .2], d: [.105, .098, .15, .11], a: [.1, .108, .066, .084, .05], l: [.115, .12, .076, .086, .052] },
  heavy: { sh: .225, w: [.19, .215, .2, .15], d: [.17, .2, .155, .1], a: [.082, .084, .062, .066, .046], l: [.115, .114, .08, .08, .055] },
};
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const Q = () => new THREE.Quaternion();
const shade = (c, k) => { const q = new THREE.Color(c), h = {}; q.getHSL(h); return '#' + q.setHSL(h.h, h.s, clamp(h.l * k)).getHexString(); };

// Smooth curve through values
const prof = (vals, s) => { const n = vals.length - 1, f = clamp(s) * n, i = Math.min(n - 1, f | 0), t = f - i; return lerp(vals[i], vals[i + 1], t * t * (3 - 2 * t)); };

class Tube { // sweeps an elliptical ring along a centre line, rebuilt every frame
  constructor(rings, mat, seg = 18, opt = {}) {
    this.R = rings; this.S = seg;
    const n = (rings + 2) * (seg + 1), g = this.geo = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    const ix = [];
    for (let r = 0; r < rings + 1; r++) for (let s = 0; s < seg; s++) { const a = r * (seg + 1) + s, b = a + seg + 1; ix.push(a, a + 1, b, a + 1, b + 1, b); }
    g.setIndex(ix);
    this.mesh = mesh(g, mat, opt); this.mesh.frustumCulled = false; this.mesh.children.forEach(c => c.frustumCulled = false);
  }
  // f(i/(rings-1), out) fills out.p, out.x, out.z (ring axes), out.rx, out.rz
  update(f) {
    const { R, S } = this, P = this.geo.attributes.position, N = this.geo.attributes.normal;
    const o = this.o ||= Array.from({ length: R }, () => ({ p: V(), x: V(), z: V(), rx: 0, rz: 0 }));
    for (let i = 0; i < R; i++) f(i / (R - 1), o[i]);
    const T = V();
    for (let r = -1; r <= R; r++) {
      const i = clamp(r, 0, R - 1), q = o[i], cap = r < 0 || r === R;
      T.copy(o[Math.min(R - 1, i + 1)].p).sub(o[Math.max(0, i - 1)].p); const len = T.length() || 1; T.divideScalar(len);
      const slope = (o[Math.min(R - 1, i + 1)].rx - o[Math.max(0, i - 1)].rx) / len;
      for (let s = 0; s <= S; s++) {
        const a = (s % S) / S * Math.PI * 2, c = Math.cos(a), d = Math.sin(a), k = (r + 1) * (S + 1) + s, m = cap ? 0 : 1;
        P.setXYZ(k, q.p.x + (q.x.x * c * q.rx + q.z.x * d * q.rz) * m, q.p.y + (q.x.y * c * q.rx + q.z.y * d * q.rz) * m, q.p.z + (q.x.z * c * q.rx + q.z.z * d * q.rz) * m);
        if (cap) { const g = r < 0 ? -1 : 1; N.setXYZ(k, T.x * g, T.y * g, T.z * g); }
        else {
          let nx = q.x.x * c / q.rx + q.z.x * d / q.rz, ny = q.x.y * c / q.rx + q.z.y * d / q.rz, nz = q.x.z * c / q.rx + q.z.z * d / q.rz;
          const l = Math.hypot(nx, ny, nz) || 1; N.setXYZ(k, nx / l - T.x * slope, ny / l - T.y * slope, nz / l - T.z * slope);
        }
      }
    }
    P.needsUpdate = N.needsUpdate = true;
  }
}

function ik(a, b, l1, l2, pole, out) { // returns the end point actually reached, writes the joint to out
  const d = b.clone().sub(a); let L = d.length() || 1e-4; const max = (l1 + l2) * .999; const dir = d.divideScalar(L);
  L = clamp(L, Math.abs(l1 - l2) + .02, max);
  const end = a.clone().addScaledVector(dir, L), x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - x * x));
  const p = pole.clone().addScaledVector(dir, -pole.dot(dir)); if (p.lengthSq() < 1e-6) p.set(0, 0, 1); p.normalize();
  out.copy(a).addScaledVector(dir, x).addScaledVector(p, h);
  return end;
}
const limbPoint = (a, e, b, s, out) => { // soft bend at the joint
  const k = .34, t1 = V().lerpVectors(a, e, 1 - k), t2 = V().lerpVectors(e, b, k), c = (1 - k) / 2;
  if (s < c) return out.lerpVectors(a, t1, s / c);
  if (s > 1 - c) return out.lerpVectors(t2, b, (s - 1 + c) / c);
  const t = (s - c) / (1 - 2 * c), u = 1 - t;
  return out.set(0, 0, 0).addScaledVector(t1, u * u).addScaledVector(e, 2 * u * t).addScaledVector(t2, t * t);
};

function limb(parent, parts) {
  const tubes = parts.map(p => { const t = new Tube(p.rings || 20, p.mat, p.seg || 16, p.opt); parent.add(t.mesh); return { t, ...p }; });
  const p1 = V(), p2 = V();
  return (a, e, b, fwd) => {
    for (const { t, from, to, r } of tubes) t.update((u, o) => {
      const s = lerp(from, to, u); limbPoint(a, e, b, s, o.p); limbPoint(a, e, b, Math.min(1, s + .02), p1); limbPoint(a, e, b, Math.max(0, s - .02), p2);
      const T = p1.clone().sub(p2).normalize(); const f = Math.abs(T.dot(fwd)) > .92 ? V(0, 1, 0) : fwd;
      o.x.crossVectors(T, f).normalize(); o.z.crossVectors(o.x, T).normalize(); o.x.negate();
      o.rx = o.rz = Math.max(.002, r(s, u));
    });
  };
}

function buildHand(mat, scale) {
  const g = new THREE.Group(), fingers = [], cap = (r, l) => { const c = new THREE.CapsuleGeometry(r, l, 4, 10); c.translate(0, -l / 2, 0); return c; };
  const palm = mesh(new THREE.SphereGeometry(1, 18, 14), mat, { ink: 2.6 }); palm.scale.set(.03, .052, .046); palm.position.y = -.045; g.add(palm);
  for (let i = 0; i < 4; i++) {
    const a = new THREE.Group(), b = new THREE.Group(), l = [.03, .034, .032, .024][i];
    a.position.set(0, -.082 + Math.abs(i - 1.4) * .006, .034 - i * .0225); a.add(mesh(cap(.0135, l), mat, { ink: 2 })); b.position.y = -l; b.add(mesh(cap(.0125, l * .9), mat, { ink: 2 })); a.add(b); g.add(a); fingers.push([a, b, i]);
  }
  const th = new THREE.Group(), tb = new THREE.Group(); th.position.set(-.008, -.025, .036); th.add(mesh(cap(.0155, .03), mat, { ink: 2 })); tb.position.y = -.03; tb.add(mesh(cap(.014, .02), mat, { ink: 2 })); th.add(tb); g.add(th);
  g.scale.setScalar(scale);
  g.curl = (c, point) => {
    for (const [a, b, i] of fingers) { const k = i === 0 ? lerp(c, 0, point) : lerp(c, 1, point); a.rotation.set((1.5 - i) * -.13 * (1 - k), 0, -k * 1.55 - .08); b.rotation.z = -k * 1.75 - .1; }
    const k = Math.max(c, point); th.rotation.set(-lerp(.95, .35, k), 0, -k * .8); tb.rotation.set(.25, 0, -k * .9);
  };
  return g;
}

function headGeo(cfg) {
  const g = new THREE.SphereGeometry(1, 56, 40), p = g.attributes.position;
  if (cfg.head === 'human') for (let i = 0; i < p.count; i++) {
    let x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const j = ss(.1, -1, y); // jaw
    x *= .9 * (1 - j * .24); z = z * .95 * (1 - j * .1) + j * .07; if (z > .5) z = lerp(z, .5 + (z - .5) * .8, .6);
    p.setXYZ(i, x, y < 0 ? y * 1.06 : y, z);
  } else for (let i = 0; i < p.count; i++) p.setY(i, p.getY(i) * .97);
  g.computeVertexNormals(); fixSeam(g); return g;
}
function fixSeam(g) { // merge normals across the sphere's seam
  const n = g.attributes.normal, W = g.parameters.widthSegments + 1, H = g.parameters.heightSegments + 1;
  for (let r = 0; r < H; r++) { const a = r * W, b = a + W - 1, v = V(n.getX(a) + n.getX(b), n.getY(a) + n.getY(b), n.getZ(a) + n.getZ(b)).normalize(); n.setXYZ(a, v.x, v.y, v.z); n.setXYZ(b, v.x, v.y, v.z); }
}
function faceShell(src) {
  const g = src.clone(), p = g.attributes.position, ix = [], uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) { uv[i * 2] = p.getX(i) * .5 + .5; uv[i * 2 + 1] = p.getY(i) * .46 + .5; }
  const id = g.index; for (let i = 0; i < id.count; i += 3) { const a = id.getX(i), b = id.getX(i + 1), c = id.getX(i + 2); if (Math.min(p.getZ(a), p.getZ(b), p.getZ(c)) > .12) ix.push(a, b, c); }
  g.setIndex(ix); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); return g;
}

// Hair cap: head-shaped shell whose vertices duck under the skin outside the hairline
function hairCap(hg, { front = .42, side = -.1, back = -.45, thick = .07, top = 0, bump } = {}) {
  const g = hg.clone(), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const v = V(p.getX(i), p.getY(i), p.getZ(i)), n = v.clone().normalize();
    const line = n.z > .12 ? lerp(side, front, ss(.98, .72, Math.abs(n.x))) : lerp(side, back, ss(.12, -.4, n.z));
    const k = ss(line - .035, line + .035, n.y); let r = lerp(.9, 1 + thick * (.6 + .4 * k), k); r += k * top * ss(.2, 1, n.y); if (bump) r += k * bump(n);
    v.multiplyScalar(r); p.setXYZ(i, v.x, v.y, v.z);
  }
  g.computeVertexNormals(); g.parameters = hg.parameters; fixSeam(g); return g;
}
const tuft = (r, l) => { const c = new THREE.ConeGeometry(r, l, 12, 5); c.translate(0, l / 2, 0); const p = c.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, p.getZ(i) - (p.getY(i) / l) ** 2 * l * .28); c.computeVertexNormals(); return c; };

function buildHair(cfg, hg) {
  const G = new THREE.Group(), m = toon(cfg.hairColor, { rim: .35, ...(cfg.rimColor ? { rimC: cfg.rimColor } : {}) }), add = (geo, x = 0, y = 0, z = 0, o) => { const q = mesh(geo, m, { ink: 2.8, ...o }); q.position.set(x, y, z); G.add(q); return q; };
  const S = (r, d = 18) => new THREE.SphereGeometry(r, d, d), R = rng(7), H = cfg.hair;
  const scatter = (n, r, size, ok) => { // even points over the sphere
    for (let i = 0; i < n; i++) { const y = 1 - (i + .5) / n * 2, a = i * 2.39996, q = Math.sqrt(1 - y * y), v = V(Math.cos(a) * q, y, Math.sin(a) * q); if (!ok(v)) continue; const s = size * (.85 + R() * .35); add(S(s, 12), v.x * r * .92, v.y * r, v.z * r); }
  };
  const inHair = (v, f, s = -.05, b = -.5) => v.y > (v.z > .15 ? lerp(s, f, ss(.95, .7, Math.abs(v.x))) : lerp(s, b, ss(.15, -.4, v.z)));
  if (H === 'topknot') { const t = tuft(.075, .3); const q = add(t, 0, .93, -.05); q.scale.set(1, 1, 1.1); add(new THREE.TorusGeometry(.06, .025, 8, 18), 0, .99, -.05).rotation.x = Math.PI / 2; }
  if (H === 'buzz') add(hairCap(hg, { thick: .035 }));
  if (H === 'fade') add(hairCap(hg, { thick: .05, top: .17, side: .22, back: -.05, front: .46 }));
  if (H === 'afro') { add(hairCap(hg, { thick: .3, front: .4, side: .05 })); scatter(150, 1.2, .2, v => inHair(v, .52, .05, -.4)); }
  if (H === 'curls') { add(hairCap(hg, { thick: .16, front: .44 })); scatter(130, 1.1, .15, v => inHair(v, .5, .0, -.35)); }
  if (H === 'locs') { add(hairCap(hg, { thick: .08 })); for (let i = 0; i < 26; i++) { const a = lerp(.28, 1.72, i / 25) * Math.PI + Math.PI / 2, l = .55 + R() * .35, c = new THREE.CapsuleGeometry(.075, l, 5, 10); c.translate(0, -l / 2, 0); const q = add(c, Math.cos(a) * .9 * -1, .3 + R() * .25, Math.sin(a) * -.9 * -1 * 1); q.position.set(Math.sin(a - Math.PI / 2) * .9, .28 + R() * .2, Math.cos(a - Math.PI / 2) * .85); q.rotation.set(-q.position.z * .22, 0, q.position.x * .25); } }
  if (H === 'spiky') { add(hairCap(hg, { thick: .07, front: .4 })); for (let i = 0; i < 24; i++) { const y = 1 - (i + .5) / 24 * 1.25, a = i * 2.39996, q = Math.sqrt(1 - y * y), v = V(Math.cos(a) * q, y, Math.sin(a) * q); if (!inHair(v, .45, .1, -.35)) continue; const k = add(tuft(.3, .62 + .3 * Math.max(0, v.y)), v.x * .86, v.y * .86, v.z * .86); k.quaternion.setFromUnitVectors(V(0, 1, 0), v.clone().add(V(0, .55, -.35)).normalize()); k.userData.sway = .9 + .5 * v.y; } }
  if (H === 'swept') { add(hairCap(hg, { thick: .1, front: .46, top: .1 })); for (let i = 0; i < 7; i++) { const x = lerp(-.55, .6, i / 6), k = add(tuft(.2, .75), x, .62 - Math.abs(x) * .22, .62 - Math.abs(x) * .3); k.quaternion.setFromUnitVectors(V(0, 1, 0), V(.55, .75, -.5).normalize()); k.userData.sway = .8; } }
  if (H === 'long' || H === 'ponytail') {
    add(hairCap(hg, { thick: .09, front: .5, back: H === 'long' ? -.9 : -.45 }));
    if (H === 'long') { const c = new THREE.CapsuleGeometry(.72, .75, 10, 24); const q = add(c, 0, -.55, -.42); q.scale.set(1.18, 1, .55); q.userData.sway = .9; for (const s of [-1, 1]) { const k = add(new THREE.CapsuleGeometry(.13, .75, 6, 12), s * .87, -.42, .14); k.rotation.z = s * .06; k.userData.sway = 1.1; } }
    else { add(new THREE.TorusGeometry(.14, .05, 8, 18), 0, .45, -.98); const q = add(S(.3), 0, .02, -1.25); q.scale.set(.75, 1.7, .75); q.rotation.x = .25; q.userData.sway = 2; }
  }
  if (H === 'mohawk') { add(hairCap(hg, { thick: .02 })); for (let i = 0; i < 9; i++) { const a = lerp(-.75, 2.1, i / 8), k = add(tuft(.17, .62 - Math.abs(i - 3.5) * .04), 0, Math.cos(a) * .9, -Math.sin(a) * .9); k.rotation.x = -a; } }
  return G;
}

const TAU = Math.PI * 2;
export function drawFace(c, cfg, p) {
  const W = c.canvas.width, U = W / 2, human = cfg.head === 'human', ink = '#17131a', hc = cfg.hairColor;
  c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, W, W); c.setTransform(U, 0, 0, U, U, U); c.lineCap = c.lineJoin = 'round';
  const el = (x, y, a, b, f, r = 0) => { c.beginPath(); c.ellipse(x, y, Math.max(.001, a), Math.max(.001, b), r, 0, TAU); c.fillStyle = f; c.fill(); };
  const eyeY = human ? -.02 : .0, ex = human ? .33 : .31, my = human ? .5 : .4;
  // facial hair first, mouth goes on top
  const fh = cfg.facialHair, mw = (.13 + p.wide * .13) * (1 + p.smile * .15);
  const fuzz = (pts, a = 1) => { c.globalAlpha = a; c.fillStyle = hc; c.beginPath(); pts.forEach(([x, y], i) => i ? c.quadraticCurveTo(pts[i - 1][2] ?? (pts[i - 1][0] + x) / 2, pts[i - 1][3] ?? (pts[i - 1][1] + y) / 2, x, y) : c.moveTo(x, y)); c.closePath(); c.fill(); c.globalAlpha = 1; };
  if (fh === 'beard' || fh === 'stubble') {
    const al = fh === 'beard' ? 1 : .22; c.globalAlpha = al; c.fillStyle = hc; c.beginPath();
    c.moveTo(-1, -.12); c.bezierCurveTo(-.8, .1, -.72, .32, -.42, .3); c.bezierCurveTo(-.2, .24, .2, .24, .42, .3); c.bezierCurveTo(.72, .32, .8, .1, 1, -.12); c.lineTo(1, 1); c.lineTo(-1, 1); c.closePath(); c.fill(); c.globalAlpha = 1;
  }
  if (fh === 'mustache' || fh === 'goatee') {
    const y = my - .12, w = fh === 'mustache' ? .3 : .26;
    c.fillStyle = hc; c.beginPath(); c.moveTo(0, y - .035); c.bezierCurveTo(.1, y - .1, .2, y - .05, w, y + .07); c.bezierCurveTo(.18, y + .04, .08, y + .045, 0, y + .035); c.bezierCurveTo(-.08, y + .045, -.18, y + .04, -w, y + .07); c.bezierCurveTo(-.2, y - .05, -.1, y - .1, 0, y - .035); c.fill();
  }
  if (fh === 'goatee') { const y = my + .13 + p.mouth * .22; c.fillStyle = hc; c.beginPath(); c.moveTo(-.06, y); c.quadraticCurveTo(0, y - .035, .06, y); c.bezierCurveTo(.1, y + .08, .24, y + .1, .27, y + .16); c.bezierCurveTo(.24, y + .42, -.24, y + .42, -.27, y + .16); c.bezierCurveTo(-.24, y + .1, -.1, y + .08, -.06, y); c.fill(); }
  if (p.blush > .1) { c.strokeStyle = `rgba(214,72,60,${.6 * p.blush})`; c.lineWidth = .022; for (const s of [-1, 1]) for (let i = -1; i < 3; i++) { c.beginPath(); c.moveTo(s * .52 + i * .055, .26); c.lineTo(s * .52 + i * .055 - .04, .34); c.stroke(); } }
  // eyes
  for (const s of [-1, 1]) {
    const x = s * ex, lx = p.lookX * .055, ly = -p.lookY * .06;
    if (p.dead > .5) { c.strokeStyle = ink; c.lineWidth = .055; for (const k of [-1, 1]) { c.beginPath(); c.moveTo(x - .09, eyeY - .09 * k); c.lineTo(x + .09, eyeY + .09 * k); c.stroke(); } }
    else if (p.dizzy > .5) { c.strokeStyle = ink; c.lineWidth = .03; c.beginPath(); for (let i = 0; i < 40; i++) { const a = i * .42 + p.dizzy * 6 * s, r = i / 40 * .15; c.lineTo(x + Math.cos(a) * r, eyeY + Math.sin(a) * r); } c.stroke(); }
    else {
      const o = p.open, shut = o < .12;
      if (shut) { c.strokeStyle = ink; c.lineWidth = .04; c.beginPath(); c.moveTo(x - .11, eyeY + .03); c.quadraticCurveTo(x, eyeY + .07, x + .11, eyeY + .03); c.stroke(); }
      else if (cfg.eyes === 'dot' && o < 1.15) { el(x + lx * 1.6, eyeY + ly * 1.4, .058, .115 * o, ink); el(x + lx * 1.6 - .018, eyeY + ly * 1.4 - .05 * o, .018, .026 * o, '#fff'); }
      else {
        const rx = cfg.eyes === 'cool' ? .155 : .15, ry = (cfg.eyes === 'cool' ? .105 : .155) * Math.min(o, 1.4), dot = cfg.eyes === 'dot';
        c.save(); c.beginPath();
        if (cfg.eyes === 'cool') { c.moveTo(x - rx, eyeY - ry * .5 + (s > 0 ? .05 : 0)); c.quadraticCurveTo(x, eyeY - ry * 1.5, x + rx, eyeY - ry * .5 + (s < 0 ? .05 : 0)); c.quadraticCurveTo(x + rx * .7, eyeY + ry * 1.1, x, eyeY + ry); c.quadraticCurveTo(x - rx * .7, eyeY + ry * 1.1, x - rx, eyeY - ry * .5 + (s > 0 ? .05 : 0)); }
        else c.ellipse(x, eyeY, rx, ry, 0, 0, TAU);
        if (p.lid > .03) { const yl = eyeY + ry * (1.02 - p.lid * .85); c.clip(); c.beginPath(); c.moveTo(x - .4, eyeY - .6); c.lineTo(x - .4, yl + .05); c.quadraticCurveTo(x, yl - .06, x + .4, yl + .05); c.lineTo(x + .4, eyeY - .6); c.closePath(); }
        c.fillStyle = '#fff'; c.fill(); c.clip();
        const pu = p.pupil || 1, ir = (dot ? .045 : .082) * (o > 1.15 ? lerp(.72, 1, clamp(pu - .5)) : 1) * lerp(1, pu, .35); if (!dot) { const g = c.createRadialGradient(x + lx, eyeY + ly + ir * .5, ir * .1, x + lx, eyeY + ly, ir); g.addColorStop(0, shade(cfg.eyeColor, 2.6)); g.addColorStop(.8, cfg.eyeColor); g.addColorStop(1, ink); el(x + lx, eyeY + ly, ir, ir, g); } el(x + lx, eyeY + ly, ir * (dot ? 1 : .52 * pu), ir * (dot ? 1 : .52 * pu), ink); el(x + lx - ir * .35, eyeY + ly - ir * .4, ir * .3, ir * .3, '#fff'); if (!dot) el(x + lx + ir * .36, eyeY + ly + ir * .34, ir * .15, ir * .15, 'rgba(255,255,255,.85)'); if (p.wet > .1) { const w = Math.sin((p._t || 0) * 7 + s) * .006; c.globalAlpha = p.wet * .75; el(x, eyeY + ry * (.92 - p.lid * .8) + w, rx * .8, ry * .2, '#bfeaff'); el(x + lx + ir * .1 + w, eyeY + ly + ir * .62, ir * .4, ir * .16, '#fff'); c.globalAlpha = 1; }
        c.restore(); c.strokeStyle = ink; c.lineWidth = .022; c.beginPath(); if (cfg.eyes !== 'cool') { c.ellipse(x, eyeY, rx, ry, 0, 0, TAU); c.stroke(); }
        c.lineWidth = .045; c.beginPath(); if (cfg.eyes === 'cool') { c.moveTo(x - rx, eyeY - ry * .5 + (s > 0 ? .05 : 0)); c.quadraticCurveTo(x, eyeY - ry * 1.5, x + rx, eyeY - ry * .5 + (s < 0 ? .05 : 0)); } else c.ellipse(x, eyeY, rx, ry, 0, Math.PI * 1.08, Math.PI * 1.92); c.stroke(); if (p.lid > .15) { const yl = eyeY + ry * (1.02 - p.lid * .85); c.lineWidth = .02; c.beginPath(); c.moveTo(x - rx * .8, yl + .012); c.quadraticCurveTo(x, yl - .012, x + rx * .8, yl + .012); c.stroke(); } if (o > .5 && !dot) { c.lineWidth = .014; c.globalAlpha = .55; c.beginPath(); c.moveTo(x - rx * .75, eyeY - ry * 1.12 - .02); c.quadraticCurveTo(x, eyeY - ry * 1.42 - .035, x + rx * .75, eyeY - ry * 1.12 - .02); c.stroke(); c.globalAlpha = 1; }
      }
    }
    // brow: browT>0 pulls the inner end down (anger), <0 lifts it (worry)
    const by = eyeY - (human ? .27 : .25) - p.browY * .1 - (Math.max(.3, p.open) - 1) * .06 + s * (p.browA || 0) * .055, t = p.browT * .09;
    c.strokeStyle = cfg.hair === 'none' && cfg.head === 'ball' ? ink : hc; c.lineWidth = human ? .062 : .042; c.beginPath(); c.moveTo(x - s * .12, by + t); c.quadraticCurveTo(x + s * .03, by - .045 - Math.abs(t) * .2, x + s * .14, by + .02 - t * .8); c.stroke(); c.lineWidth *= 1.35; c.beginPath(); c.moveTo(x - s * .11, by + t * .96); c.quadraticCurveTo(x - s * .03, by - .03 + t * .4, x + s * .04, by - .032 - Math.abs(t) * .1); c.stroke(); if (p.browT > .7) { c.globalAlpha = clamp((p.browT - .7) * 3) * .7; c.lineWidth = .018; c.beginPath(); c.moveTo(s * .045, by + t * .5 - .05); c.quadraticCurveTo(s * .025, by + t, s * .05, by + t + .06); c.stroke(); c.globalAlpha = 1; } if (p.browT < -.7 && p.browY > .1) { c.globalAlpha = .4; c.lineWidth = .014; c.beginPath(); c.moveTo(0, by - .12); c.quadraticCurveTo(s * .1, by - .15, s * .2, by - .11); c.stroke(); c.globalAlpha = 1; }
  }
  if (p.glow > .05) { const gc = cfg.glowColor || '#ff2a3a'; for (const s of [-1, 1]) { const x = s * ex; c.save(); c.globalAlpha = p.glow; const g = c.createRadialGradient(x, eyeY, .02, x, eyeY, .34); g.addColorStop(0, gc); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(x - .36, eyeY - .36, .72, .72); c.beginPath(); c.moveTo(x - s * .15, eyeY + .05); c.quadraticCurveTo(x, eyeY - .11 * Math.max(.3, p.open), x + s * .17, eyeY - .1 * Math.max(.3, p.open)); c.quadraticCurveTo(x + s * .06, eyeY + .11, x - s * .15, eyeY + .05); c.fillStyle = gc; c.fill(); c.beginPath(); c.ellipse(x, eyeY - .005, .06, .035, 0, 0, TAU); c.fillStyle = '#fff'; c.fill(); c.restore(); } }
  if (p.tear > .02) for (const s of [-1, 1]) { c.save(); c.globalAlpha = Math.min(1, p.tear * 1.2); c.strokeStyle = '#8fdcff'; c.lineWidth = .05; c.beginPath(); c.moveTo(s * (ex + .05), eyeY + .11); c.quadraticCurveTo(s * (ex + .1), eyeY + .28, s * (ex + .07), eyeY + .12 + .42 * p.tear); c.stroke(); c.fillStyle = '#dff6ff'; c.beginPath(); c.arc(s * (ex + .07), eyeY + .14 + .42 * p.tear, .042, 0, TAU); c.fill(); if (p._t !== undefined) { const u = (p._t * .8 + s * .27 + 1) % 1; c.beginPath(); c.arc(s * (ex + .05 + .05 * Math.sin(u * 3)), eyeY + .14 + u * .6 * p.tear, .03 * Math.sin(Math.PI * Math.min(1, u + .15)), 0, TAU); c.fill(); } c.restore(); }
  // mouth
  const h = p.mouth * .23, sm = p.smile * .11, sk = (p.skew || 0) * .055, qv = (p.quiver || 0) * Math.sin((p._t || 0) * 41) * .011, L = -mw, yl = my - sm + sk * .4 + qv, yr = my - sm - sk + qv * .6;
  c.lineWidth = .036; c.strokeStyle = ink;
  const shape = () => { c.beginPath(); c.moveTo(L, yl); c.quadraticCurveTo(0, my + sm * 1.1 - h * .7 - qv, mw, yr); c.quadraticCurveTo(mw * .85, my + h * 1.5 + sm, 0, my + h * 1.55 + sm * 1.1); c.quadraticCurveTo(-mw * .85, my + h * 1.5 + sm, L, yl); c.closePath(); };
  if (h > .035) {
    shape(); c.save(); c.fillStyle = '#5a1420'; c.fill(); c.clip(); el(0, my + h * 1.5 + sm, mw * .6, h * .55, '#e2646a');
    if (p.teeth > .5) { c.fillStyle = '#fff'; c.fillRect(-1, my - 1, 2, 1 + h * .18 + sm * .4); c.fillRect(-1, my + h * .95 + sm, 2, 1); c.lineWidth = .014; for (let i = -3; i < 4; i++) { c.beginPath(); c.moveTo(i * mw / 3.2, my - .3); c.lineTo(i * mw / 3.2, my + .5); c.stroke(); } }
    else if (p.mouth > .25) { c.fillStyle = '#fff'; c.fillRect(-mw * .72, my - .3, mw * 1.44, .3 + sm * .35 - h * .02); }
    c.restore(); c.lineWidth = .036; shape(); c.stroke();
  } else { c.beginPath(); c.moveTo(L * .9, yl); c.quadraticCurveTo(0, my + sm * 1.2 - qv, mw * .9, yr); c.stroke(); if (Math.abs(p.smile) > .55) { c.lineWidth = .02; for (const [q, y] of [[-1, yl], [1, yr]]) { c.beginPath(); c.moveTo(q * mw * .9 - q * .02, y - .03); c.quadraticCurveTo(q * mw * .9 + q * .02, y, q * mw * .9 - q * .015, y + .03); c.stroke(); } } }
  if (p.sweat > .1) for (const [x, y, r] of [[.68, -.36, .07], [-.72, -.1, .055], [.76, .06, .045]]) { c.beginPath(); c.moveTo(x, y - r * 2); c.bezierCurveTo(x + r * 1.5, y, x + r, y + r * 1.1, x, y + r * 1.1); c.bezierCurveTo(x - r, y + r * 1.1, x - r * 1.5, y, x, y - r * 2); c.globalAlpha = p.sweat; c.fillStyle = '#9fdcff'; c.fill(); c.strokeStyle = ink; c.lineWidth = .02; c.stroke(); c.globalAlpha = 1; }
}

export function buildCharacter(config = {}) {
  const cfg = { ...DEFAULT, ...config }; cfg.extras = cfg.extras || [];
  const has = x => cfg.extras.includes(x), B = BUILD[cfg.build] || BUILD.athletic;
  const group = new THREE.Group(), body = new THREE.Group(); group.add(body); group.scale.setScalar(cfg.height);
  const RC = cfg.rimColor ? { rimC: cfg.rimColor } : {}, skin = toon(cfg.skin, RC), top = toon(cfg.topColor, RC), bot = toon(cfg.bottomColor, RC), under = toon(cfg.underColor, RC), xm = toon(cfg.extraColor), shoe = toon(cfg.shoeColor, RC), sole = toon(cfg.soleColor), dark = toon('#23222b');
  const TL = .46, R = (cfg.head === 'human' ? .235 : .27) * cfg.headSize;
  const bare = cfg.top === 'shirtless', tank = cfg.top === 'tank', long = ['longsleeve', 'hoodie', 'jacket', 'suit'].includes(cfg.top), bulky = ['hoodie', 'jacket'].includes(cfg.top) ? 1.13 : cfg.top === 'suit' ? 1.07 : 1.03;

  // torso
  const wd = [B.w[0] * .82, B.w[0], B.w[1], lerp(B.w[1], B.w[2], .7), B.w[2], B.w[3], .052], dp = [B.d[0] * .85, B.d[0], B.d[1], lerp(B.d[1], B.d[2], .75), B.d[2], B.d[3], .05];
  const torsoSkin = new Tube(26, bare || tank ? skin : cfg.top === 'jacket' || cfg.top === 'suit' ? under : top, 28), hips = new Tube(12, bot, 28); body.add(torsoSkin.mesh, hips.mesh);
  const shirt = bare ? null : new Tube(24, top, 28); if (shirt) body.add(shirt.mesh);
  const sash = has('sash') || has('belt') ? new Tube(8, has('sash') ? xm : toon('#4b3020'), 28) : null; if (sash) body.add(sash.mesh);

  // limbs
  const round = s => Math.sqrt(1 - clamp(1 - s / .07) ** 2 * .75);
  const armR = s => prof(B.a, s) * round(s), legR = s => prof(B.l, s);
  const arms = [1, -1].map(() => {
    const parts = [{ mat: skin, from: long ? .8 : cfg.top === 'tee' ? .28 : 0, to: 1, r: armR, rings: 26 }];
    if (long) parts.push({ mat: top, from: 0, to: .95, rings: 26, r: (s, u) => armR(s) * bulky + .009 + (cfg.top === 'hoodie' || cfg.top === 'jacket' ? .012 * ss(.55, .85, s) * (1 - ss(.9, .96, s) * .9) : 0) });
    else if (cfg.top === 'tee') parts.push({ mat: top, from: 0, to: .32, rings: 12, r: s => armR(s) * 1.05 + .008 + s * .07 });
    if (has('weights')) parts.push({ mat: dark, from: .8, to: .96, rings: 6, r: (s, u) => .072 + .008 * Math.sin(u * Math.PI) });
    return limb(body, parts);
  });
  const legs = [1, -1].map(() => {
    const cut = cfg.bottom === 'shorts' ? .5 : .94, parts = [{ mat: skin, from: cut - .08, to: 1, r: legR, rings: 24 }, { mat: bot, from: 0, to: cut, rings: 24, r: (s, u) => legR(s) + .008 + (cfg.bottom === 'shorts' ? s * .05 : cfg.bottom === 'joggers' ? .014 * ss(.3, .8, s) * (1 - ss(.84, .94, s) * 1.4) : .012 * s) }];
    if (has('weights')) parts.push({ mat: dark, from: .8, to: .93, rings: 6, r: (s, u) => .088 + .008 * Math.sin(u * Math.PI) });
    return limb(body, parts);
  });
  const neck = new Tube(6, skin, 16); body.add(neck.mesh);
  const handScale = { slim: 1.12, athletic: 1.22, buff: 1.45, heavy: 1.25 }[cfg.build] || 1.2;
  const hands = [1, -1].map(s => { const h = buildHand(skin, handScale); h.scale.x *= s; body.add(h); return h; });
  const feet = [1, -1].map(s => {
    const f = new THREE.Group(), g = new THREE.SphereGeometry(1, 22, 16), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const z = p.getZ(i), y = p.getY(i); p.setY(i, y < -.35 ? -.35 : y * lerp(1, .62, ss(-.2, .8, z))); } g.computeVertexNormals();
    const u = mesh(g, shoe, { ink: 3 }); u.scale.set(.068, .085, .145); u.position.set(0, -.032, .05); const b = mesh(new THREE.CapsuleGeometry(.071, .15, 6, 16), sole, { ink: 3 }); b.rotation.x = Math.PI / 2; b.scale.set(1, 1, .28); b.position.set(0, -.069, .05); f.add(u, b); body.add(f); return f;
  });

  // chest-mounted things
  const chest = new THREE.Group(); body.add(chest);
  const chD = B.d[2], chW = B.w[2];
  if (tank) for (const s of [-1, 1]) { const t = mesh(new THREE.TorusGeometry(B.d[3] + .016, .026, 10, 20, Math.PI), top, { ink: 2.4 }); t.rotation.y = Math.PI / 2; t.scale.set(1.06, .62, 1.3); t.position.set(s * B.w[3] * .62, TL * .8, 0); chest.add(t); }
  if (cfg.top === 'tee' || cfg.top === 'longsleeve') { const t = mesh(new THREE.TorusGeometry(.064, .014, 8, 24), toon(shade(cfg.topColor, .8)), { ink: 2 }); t.rotation.x = Math.PI / 2 + .12; t.position.set(0, TL + .035, .004); chest.add(t); }
  if (cfg.top === 'hoodie') { const t = mesh(new THREE.TorusGeometry(.1, .045, 12, 28), top); t.rotation.x = Math.PI / 2 + .32; t.scale.set(1.15, 1.1, 1); t.position.set(0, TL + .02, -.03); chest.add(t); const h = mesh(new THREE.SphereGeometry(.125, 20, 16), top); h.scale.set(1, .85, .6); h.position.set(0, TL - .04, -B.d[3] - .045); chest.add(h); for (const s of [-1, 1]) { const c = mesh(new THREE.CapsuleGeometry(.006, .11, 4, 6), under, { ink: 1.6 }); c.position.set(s * .038, TL * .72, chD + .024); chest.add(c); } }
  if (cfg.top === 'jacket' || cfg.top === 'suit') { for (const s of [-1, 1]) { const sh = new THREE.Shape(); sh.moveTo(0, .02); sh.lineTo(s * .085, .02); sh.lineTo(s * .1, -.05); sh.lineTo(s * .012, -.2); const l = mesh(new THREE.ExtrudeGeometry(sh, { depth: .012, bevelEnabled: false }), toon(shade(cfg.topColor, 1.25), { side: THREE.DoubleSide }), { ink: 0 }); l.position.set(s * .012, TL * .92, chD * .8 + .012); l.rotation.x = -.12; chest.add(l); }
    const tie = mesh(new THREE.ConeGeometry(.032, .2, 4), cfg.top === 'suit' ? xm : under, { ink: 2 }); tie.scale.z = .3; tie.rotation.x = -.1; tie.position.set(0, TL * .78, chD + .012); if (cfg.top === 'suit') chest.add(tie); }
  if (has('chain')) { const t = mesh(new THREE.TorusGeometry(.105, .0095, 8, 40), toon('#f0c84a', { rim: .6 }), { ink: 1.8 }); t.scale.set(1, 1.35, 1); t.rotation.x = -.42; t.position.set(0, TL * .86, chD * .72 + .02); chest.add(t); }
  if (has('backpack')) { const b = mesh(new THREE.CapsuleGeometry(.13, .16, 8, 20), xm); b.scale.set(1.15, 1, .75); b.position.set(0, TL * .55, -chD - .08); chest.add(b); for (const s of [-1, 1]) { const t = mesh(new THREE.TorusGeometry(chD + .035, .018, 8, 22, Math.PI), xm, { ink: 2 }); t.rotation.set(0, Math.PI / 2, 0); t.scale.y = .8; t.position.set(s * chW * .62, TL * .82, 0); chest.add(t); } }
  let cape; if (has('cape')) { const g = new THREE.PlaneGeometry(.56, .95, 12, 14); cape = mesh(g, toon(cfg.extraColor, { side: THREE.DoubleSide }), { ink: 0 }); cape.position.set(0, TL * .97, -B.d[3] - .035); chest.add(cape); }
  if (cfg.chestText) { const c = document.createElement('canvas'); c.width = 512; c.height = 256; const x = c.getContext('2d'); x.fillStyle = cfg.underColor; x.textAlign = 'center'; x.textBaseline = 'middle'; let f = 200; do x.font = `900 ${f -= 8}px Rubik, sans-serif`; while (x.measureText(cfg.chestText).width > 480); x.fillText(cfg.chestText, 256, 136); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; const rr = chW * 1.35, g = new THREE.CylinderGeometry(rr, rr, .13, 16, 1, true, -.55, 1.1); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: t, transparent: true })); m.position.set(0, TL * .66, (chD + .02) * bulky - rr + .008); chest.add(m); }

  // head
  const head = new THREE.Group(), skull = new THREE.Group(); body.add(head); head.add(skull); skull.scale.setScalar(R);
  const hg = headGeo(cfg); skull.add(mesh(hg, skin, { ink: 3.6 }));
  const cv = document.createElement('canvas'); cv.width = cv.height = cfg.faceRes || 512; const fctx = cv.getContext('2d'), tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  const face = new THREE.Mesh(faceShell(hg), new THREE.MeshBasicMaterial({ map: tex, transparent: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); face.scale.setScalar(1.006); skull.add(face);
  if (cfg.head === 'human') {
    for (const s of [-1, 1]) { const e = mesh(new THREE.SphereGeometry(.2, 16, 14), skin, { ink: 2.6 }); e.scale.set(.5, 1, .72); e.position.set(s * .9, -.06, -.04); skull.add(e); }
    const n = mesh(new THREE.SphereGeometry(.11, 16, 12), skin, { ink: 0 }); n.scale.set(1.05, .85, .9); n.position.set(0, -.2, .86); skull.add(n); const br = mesh(new THREE.CapsuleGeometry(.05, .16, 6, 10), skin, { ink: 0 }); br.position.set(0, -.06, .84); br.rotation.x = -.22; skull.add(br);
  }
  const hatty = has('cap') || has('beanie');
  if (cfg.hair !== 'none' && !(hatty && ['afro', 'curls', 'spiky', 'mohawk', 'topknot', 'swept', 'fade'].includes(cfg.hair))) skull.add(buildHair(cfg, hg)); else if (cfg.hair !== 'none') skull.add(buildHair({ ...cfg, hair: 'buzz' }, hg));
  const wideX = cfg.head === 'human' ? .9 : 1;
  if (has('headband')) { const t = mesh(new THREE.CylinderGeometry(1.0, 1.04, .2, 40, 1, true), toon(cfg.extraColor, { side: THREE.DoubleSide }), { ink: 2.6 }); t.position.set(0, .42, 0); t.scale.set(wideX * .955, 1, .955); t.rotation.x = -.1; skull.add(t); if (cfg.alive) { const k = mesh(new THREE.SphereGeometry(.12, 12, 10), xm, { ink: 2.2 }); k.scale.z = .6; k.position.set(0, .34, -1.0); skull.add(k); } else for (const s of [-1, 1]) { const k = mesh(new THREE.CapsuleGeometry(.055, .42, 4, 8), xm, { ink: 2.2 }); k.scale.z = .35; k.position.set(s * .1, .2, -1.02); k.rotation.z = s * .4; skull.add(k); } }
  if (hatty) {
    const g = new THREE.SphereGeometry(1.1, 36, 18, 0, TAU, 0, Math.PI * .46), d = mesh(g, toon(cfg.extraColor, { side: THREE.DoubleSide })); d.scale.set(wideX, 1, .98); d.position.y = .16; d.rotation.x = -.12; skull.add(d);
    if (has('cap')) { const sh = new THREE.Shape(); sh.absellipse(0, 0, .8, .85, 0, Math.PI); const v = mesh(new THREE.ExtrudeGeometry(sh, { depth: .05, bevelEnabled: true, bevelSize: .03, bevelThickness: .03, bevelSegments: 2 }), xm); v.rotation.x = Math.PI / 2 + .1; v.position.set(0, .34, .78); skull.add(v); }
    else { const c = mesh(new THREE.TorusGeometry(1.03, .13, 12, 40), toon(shade(cfg.extraColor, .85))); c.rotation.x = Math.PI / 2 - .12; c.scale.set(wideX, 1, 1); c.position.y = .3; skull.add(c); const p = mesh(new THREE.SphereGeometry(.2, 14, 12), under); p.position.y = 1.3; skull.add(p); }
  }
  if (has('glasses') || has('shades')) { const y = cfg.head === 'human' ? .02 : 0, ex = cfg.head === 'human' ? .33 : .31, z = cfg.head === 'human' ? .86 : .93; for (const s of [-1, 1]) { const r = mesh(new THREE.TorusGeometry(.235, .03, 10, 28), dark, { ink: 0 }); r.position.set(s * ex, y, z); r.rotation.y = s * .3; r.scale.y = has('shades') ? .8 : .95; skull.add(r); if (has('shades')) { const l = mesh(new THREE.SphereGeometry(.23, 20, 12), toon('#14141c', { rim: 1.5 }), { ink: 0 }); l.scale.set(1, .8, .16); l.position.copy(r.position); l.rotation.copy(r.rotation); skull.add(l); } const a = mesh(new THREE.CapsuleGeometry(.025, .85, 4, 8), dark, { ink: 0 }); a.rotation.x = Math.PI / 2; a.rotation.z = s * .12; a.position.set(s * wideX * .93, y + .04, .3); skull.add(a); } const b = mesh(new THREE.CapsuleGeometry(.025, .14, 4, 8), dark, { ink: 0 }); b.rotation.z = Math.PI / 2; b.position.set(0, y + .02, z + .06); skull.add(b); }
  if (has('earrings')) for (const s of [-1, 1]) { const e = mesh(new THREE.OctahedronGeometry(.07), toon('#eaf6ff', { rim: 1 }), { ink: 1.8, hard: true }); e.position.set(s * (cfg.head === 'human' ? .99 : 1), -.24, .02); skull.add(e); }
  if (has('headphones')) { const b = mesh(new THREE.TorusGeometry(1.1, .06, 10, 40, Math.PI), xm); b.position.y = .05; b.scale.x = wideX * .98; skull.add(b); for (const s of [-1, 1]) { const c = mesh(new THREE.CylinderGeometry(.27, .3, .2, 24), xm); c.rotation.z = Math.PI / 2; c.position.set(s * wideX * 1.06, 0, 0); skull.add(c); } }

  let lens = null; if (has('lens')) { // the facility's eyepiece, over the left eye
    lens = new THREE.Group(); lens.add(mesh(new THREE.TorusGeometry(.25, .05, 10, 32), '#39424f', { ink: 2.2 })); const g = new THREE.Mesh(new THREE.CircleGeometry(.235, 32), new THREE.MeshBasicMaterial({ color: new THREE.Color('#38d6ff').multiplyScalar(1.5) })); g.position.z = .01; lens.add(g); const d = new THREE.Mesh(new THREE.RingGeometry(.09, .125, 24), new THREE.MeshBasicMaterial({ color: new THREE.Color('#eaffff').multiplyScalar(2.2) })); d.position.z = .02; lens.add(d); const a = mesh(new THREE.BoxGeometry(.5, .1, .06), '#39424f', { hard: true, ink: 2 }); a.position.set(.42, .02, -.2); a.rotation.y = .75; lens.add(a); lens.position.set(.31, .0, .99); lens.rotation.y = .3; lens.glass = g; skull.add(lens); }
  // ---- posing
  const qP = Q(), qC = Q(), qH = Q(), e = new THREE.Euler(), A = V(), J = V(), I = Q(), DOWN = V(0, -1, 0);
  const rig = { group, body, head, chest, hands, feet, cfg, R, last: null, lens, skull, alive: !!cfg.alive }, seed = [...cfg.name].reduce((a, c) => a + c.charCodeAt(0), 0) % 97 * .37 + cfg.height;
  // ---- things that hang and lag: headband tails (rope simulation), hair, hood
  const HB = has('headband') && cfg.alive ? [-1, 1].map(s => { const N = 9, g = new THREE.BufferGeometry(), ix = []; g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 6), 3)); for (let i = 0; i < N - 1; i++) { const a = i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } g.setIndex(ix); const mk = (m, o) => { const q = new THREE.Mesh(g, m); q.frustumCulled = false; q.renderOrder = o; group.add(q); return q; }, m = mk(toon(cfg.extraColor, { side: THREE.DoubleSide, rim: 0 }), 0); m.castShadow = true; const og = new THREE.BufferGeometry(); og.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 6), 3)); og.setIndex(ix); const o = new THREE.Mesh(og, new THREE.MeshBasicMaterial({ color: '#15131c', side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 3, polygonOffsetUnits: 6 })); o.frustumCulled = false; group.add(o); return { s, N, g, og, P: Array.from({ length: N }, () => V()), O: Array.from({ length: N }, () => V()), L: (cfg.tail || .085) * (s > 0 ? 1 : .86) }; }) : [];
  let lastT = null, hv = V(), hx = V(), hp = null; const tufts = []; if (cfg.alive) skull.traverse(o => { if (o.userData.sway) tufts.push([o, o.quaternion.clone(), o.userData.sway]); });
  const sway = (p, t) => { if (!cfg.alive) return; const jump = lastT === null || t < lastT - 1e-4 || t - lastT > .25, dt = jump ? 1 / 24 : t - lastT; lastT = t; if (dt < 1e-5 && hp) return; group.updateWorldMatrix(true, true);
    const H = skull.localToWorld(V(0, .6, 0)), W = rig.wind || [0, 0, 0], q = Q(); skull.getWorldQuaternion(q).invert(); const n = jump ? 1 : Math.max(1, Math.round(dt * 72)), h = dt / n; if (jump || !hp) { hp = H.clone(); hv.set(0, 0, 0); hx.set(0, 0, 0); }
    const vel = H.clone().sub(hp).divideScalar(Math.max(dt, 1e-3)); hp.copy(H); const aim = vel.clone().multiplyScalar(-.06).add(V(W[0] * .02, 0, W[2] * .02)); aim.clampLength(0, .45); for (let i = 0; i < n; i++) { hv.add(aim.clone().sub(hx).multiplyScalar(170 * h)).multiplyScalar(Math.exp(-9 * h)); hx.addScaledVector(hv, h); }
    const L = hx.clone().applyQuaternion(q), flut = Math.sin(t * 9 + seed) * .012 * (1 + V(...W).length()); for (const [o, q0, k] of tufts) { I.setFromEuler(e.set((L.z + flut * Math.sin(o.position.x * 9)) * k, 0, -(L.x + flut) * k)); o.quaternion.copy(I).multiply(q0); }
    for (const b of HB) { const A = skull.localToWorld(V(b.s * .1, .3, -1.0)), dn = V(0, 0, -1).transformDirection(skull.matrixWorld), inv = group.matrixWorld.clone().invert(), l = b.L * cfg.height; if (jump) b.P.forEach((v, i) => { v.copy(A).addScaledVector(dn, i * l * .55).add(V(b.s * .01 * i, -i * l * .8, 0)); b.O[i].copy(v); });
      const steps = jump ? 40 : n; for (let k = 0; k < steps; k++) { const hh = jump ? 1 / 72 : h, tt = t + (k - steps) * hh; b.P.forEach((v, i) => { if (!i) return; const o = v.clone(), g = Math.sin(tt * 7.3 + i * .9 + b.s + seed) + .5 * Math.sin(tt * 12.1 + i * 1.7); v.add(v.clone().sub(b.O[i]).multiplyScalar(.955)).add(V((W[0] + g * (.5 + .3 * Math.hypot(...W))) * hh * hh * 1.0, (-7.5 + g * .6) * hh * hh, (W[2] + g * .6) * hh * hh)); b.O[i].copy(o); }); b.P[0].copy(A); for (let r = 0; r < 6; r++) for (let i = 1; i < b.N; i++) { const d = b.P[i].clone().sub(b.P[i - 1]), m = d.length() || 1e-4; if (i === 1) b.P[1].copy(b.P[0]).addScaledVector(d, l / m); else { const c = (m - l) / m / 2; b.P[i].addScaledVector(d, -c); b.P[i - 1].addScaledVector(d, c); if (i - 1 === 0) b.P[0].copy(A); } if (b.P[i].y < .03) b.P[i].y = .03; } }
      const a = b.g.attributes.position, c = b.og.attributes.position, sd = V(1, 0, 0).transformDirection(skull.matrixWorld); for (let i = 0; i < b.N; i++) { const d = b.P[Math.min(b.N - 1, i + 1)].clone().sub(b.P[Math.max(0, i - 1)]).normalize(), up = d.clone().cross(sd); if (up.lengthSq() < .01) up.set(0, 1, 0); up.normalize(); const x = up.clone().multiplyScalar(.75).addScaledVector(sd, .66 + .2 * Math.sin(t * 5 + i)).normalize(), w = .032 * cfg.height * cfg.headSize * (1 + i * .05), v1 = b.P[i].clone().addScaledVector(x, w).applyMatrix4(inv), v2 = b.P[i].clone().addScaledVector(x, -w).applyMatrix4(inv); a.setXYZ(i * 2, v1.x, v1.y, v1.z); a.setXYZ(i * 2 + 1, v2.x, v2.y, v2.z); const ww = w + .008; v1.copy(b.P[i]).addScaledVector(x, ww); v2.copy(b.P[i]).addScaledVector(x, -ww); if (i === b.N - 1) { v1.addScaledVector(d, .008); v2.addScaledVector(d, .008); } v1.applyMatrix4(inv); v2.applyMatrix4(inv); c.setXYZ(i * 2, v1.x, v1.y, v1.z); c.setXYZ(i * 2 + 1, v2.x, v2.y, v2.z); } a.needsUpdate = c.needsUpdate = true; b.g.computeVertexNormals(); }
  };
  rig.pose = (p, t = 0) => {
    p = { ...REST, ...p }; const lite = rig.lite; if (rig.alive && !lite) { const lt = rig.clock ?? t; if (rig.moods) p = feel(p, rig.moods, lt, rig.speak || 0, rig.gestures !== false); if (rig.voice) { const v = rig.voice, a = v.amp; const sh = a > .04 && lips(v.words, lt); if (sh) { p.mouth = Math.max(p.mouth * .3, a * (.25 + .85 * sh[0])); p.wide = lerp(p.wide, sh[1], .6); } else p.mouth = Math.max(p.mouth * .4, a * .6); p.headPitch -= v.beat * .09; p.browY += v.beat * .22; p.lean += v.beat * .03; } if (!(p.dead > .5)) p = live(p, lt, seed, p.energy ?? .5, rig.quiet || 0); p._t = lt; } if (!lite) rig.last = p;
    group.position.set(p.x, p.y, p.z); body.position.set(0, p.by, p.bz); group.rotation.set(0, p.yaw, 0); body.rotation.set(p.pitch, 0, p.roll, 'XYZ'); body.scale.set(p.sx, p.sy, p.sx); const aimAt = () => { body.updateWorldMatrix(true, false); return body.worldToLocal(rig.aim.clone()); };
    const P0 = V(p.hipX, p.hipY, p.hipZ); qP.setFromEuler(e.set(p.hipPitch + p.lean * .35, p.twist * .3, p.side * .3, 'YXZ')); qC.setFromEuler(e.set(p.lean, p.twist, p.side, 'YXZ'));
    const mid = V(0, TL * .5, 0).applyQuaternion(qP).add(P0), C = V(0, TL * .5, 0).applyQuaternion(qC).add(mid);
    const spine = (s, o) => { // s from -.2 (crotch) to 1.12 (neck)
      I.slerpQuaternions(qP, qC, ss(.1, .75, s)); o.x.set(1, 0, 0).applyQuaternion(I); o.z.set(0, 0, -1).applyQuaternion(I);
      if (s < 0) o.p.set(0, s * TL, 0).applyQuaternion(qP).add(P0); else if (s > 1) o.p.set(0, (s - 1) * TL, 0).applyQuaternion(qC).add(C); else { const u = 1 - s; o.p.set(0, 0, 0).addScaledVector(P0, u * u).addScaledVector(mid, 2 * u * s).addScaledVector(C, s * s); }
      const k = (s + .2) / 1.32, bw = 1 + (p.br || 0) * ss(.35, .7, k) * (1 - ss(.86, .97, k)); o.rx = prof(wd, k) * bw; o.rz = prof(dp, k) * (1 + (bw - 1) * 2.2);
    };
    if (!lite) torsoSkin.update((u, o) => { spine(lerp(.05, 1.12, u), o); });
    if (!lite) hips.update((u, o) => { const s = lerp(-.2, .2, u); spine(s, o); const k = u < .2 ? Math.sqrt(1 - (1 - u / .2) ** 2 * .7) : 1; o.rx = (o.rx + .016) * k; o.rz = (o.rz + .014) * k; });
    if (!lite) shirt?.update((u, o) => { const s = lerp(.1, tank ? .86 : 1.09, u); spine(s, o); o.rx = o.rx * bulky + .014; o.rz = o.rz * bulky + .014; });
    if (!lite) sash?.update((u, o) => { spine(lerp(.09, has('sash') ? .23 : .17, u), o); const k = .026 + .008 * Math.sin(u * Math.PI); o.rx = o.rx * bulky + k; o.rz = o.rz * bulky + k; });
    chest.quaternion.copy(qC); chest.position.copy(V(0, -TL, 0).applyQuaternion(qC).add(C));
    if (cape && !lite) { const g = cape.geometry.attributes.position; for (let i = 0; i < g.count; i++) { const v = (.475 - g.getY(i)); if (cape.geometry.userData.b === undefined) cape.geometry.userData.b = Array.from({ length: g.count }, (_, j) => [g.getX(j), g.getY(j) - .475]); const [bx, by] = cape.geometry.userData.b[i], d = -by; g.setXYZ(i, bx * (1 + d * .5), by * (1 - .05 * d), -d * .16 - Math.sin(d * 6 - t * 5 + bx * 6) * .05 * d - Math.abs(p.lean) * d * .3); } g.needsUpdate = true; cape.geometry.computeVertexNormals(); }
    // arms
    const fwd = V(0, 0, 1).applyQuaternion(qC);
    [1, -1].forEach((s, i) => {
      const k = i ? 'r' : 'l', S = V(s * B.sh, TL * .37, 0).applyQuaternion(qC).add(mid);
      const T1 = V(s * p[k + 'hx'], p[k + 'hy'], p[k + 'hz']).applyQuaternion(qC).add(S), T2 = V(s * p[k + 'hx'], p[k + 'hy'], p[k + 'hz']), T = T1.lerp(T2, p.handW); const am = i ? p.aimR : p.aimL; if (am > 0 && rig.aim) T.lerp(aimAt(), am);
      const pole = V(s * p[k + 'ex'], p[k + 'ey'], p[k + 'ez']).applyQuaternion(qC), E = ik(S, T, .3, .29, pole, J); if (!lite) arms[i](S, J, E, fwd);
      const d = E.clone().sub(J).normalize().applyQuaternion(qC.clone().invert()), h = hands[i]; h.quaternion.copy(qC).multiply(I.setFromUnitVectors(DOWN, d)); h.quaternion.multiply(I.setFromAxisAngle(V(0, 1, 0), -s * p[k + 'roll'])); h.position.copy(E); if (!lite) { h.curl(p[k + 'curl'], p[k + 'point']); const fs = (i ? p.fistR : p.fistL) || 1; h.scale.set(handScale * s * fs, handScale * fs, handScale * fs); }
    });
    // legs
    [1, -1].forEach((s, i) => {
      const k = i ? 'r' : 'l', S = V(s * B.w[0] * .55, -.03, 0).applyQuaternion(qP).add(P0), T = V(s * p[k + 'fx'], .09 + p[k + 'fy'], p[k + 'fz']); const am = i ? p.aimRF : p.aimLF; if (am > 0 && rig.aim) T.lerp(aimAt(), am);
      const E = ik(S, T, .41, .37, V(s * p.knee, .1, 1), A); if (!lite) legs[i](S, A, E, V(0, 0, 1)); feet[i].position.copy(E); feet[i].scale.setScalar((i ? p.footR : p.footL) || 1); feet[i].rotation.set(p[k + 'fp'], s * p.toe, 0, 'YXZ');
    });
    // head
    const N = V(0, TL * .5 + .015, 0).applyQuaternion(qC).add(mid); qH.copy(qC).slerp(I.identity(), .35).multiply(I.setFromEuler(e.set(p.headPitch, p.headYaw, p.headRoll, 'YXZ')));
    head.quaternion.copy(qH); head.position.copy(N).add(V(0, .055 + p.headUp, 0).applyQuaternion(qC)); skull.position.set(0, R * .86, .012);
    const hb = V(0, R * .2, 0).applyQuaternion(qH).add(head.position); if (lite) return; neck.update((u, o) => { o.p.lerpVectors(N, hb, u); o.x.set(1, 0, 0).applyQuaternion(qC); o.z.set(0, 0, -1).applyQuaternion(qC); o.rx = o.rz = cfg.build === 'buff' ? .078 : .056; });
    sway(p, rig.clock ?? t); const bl = rig.alive ? 1 : (t + (cfg.name.length % 3)) % 3.4; drawFace(fctx, cfg, bl < .13 && p.open < 1.2 && p.open > .3 ? { ...p, open: .05 } : p); tex.needsUpdate = true;
  };
  rig.pose(REST);
  return rig;
}
