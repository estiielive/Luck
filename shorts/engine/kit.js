// Reusable cast, sets and camera work for story-style episodes.
import { THREE, mat, mesh, box, cyl, planks, canvasTex, lights, lamp, seg, back, lerp, clamp, rnd, STYLE } from './engine.js';
const V = (a) => new THREE.Vector3(...a), UP = new THREE.Vector3(0, 1, 0);
export const rot = (g, x, y, z) => (g.rotateX(x), g.rotateY(y), g.rotateZ(z), g);

// ---------- people. Local units: feet y=0, head centre y=3.2, faces +z ----------
export function person({ skin = 0xffe2c4, hair = 'tuft', hairColor = 0x5a2f1c, shirt = 0xf2b51d, pants = 0x2f4f8f, shoes = 0xf4f1ea, group = 1, hood = true, mask = false, shirtMap = null, sleeves = shirt } = {}) {
  if (STYLE.person) return STYLE.person(arguments[0] || {});
  const M = (c, o = {}) => mat(c, { group, blot: .1, ...o }), blk = M(0x0d0b12, { flat: true, blot: 0 }), wht = M(0xffffff, { glow: .94, blot: 0 });
  const root = new THREE.Group(), body = new THREE.Group(), head = new THREE.Group(), face = new THREE.Group(), R = .84; root.add(body); body.add(head); head.add(face);
  const sk = M(skin), hr = M(hairColor, { blot: .3 }), sh = M(shirtMap ? 0xffffff : shirt, { map: shirtMap }), sl = M(sleeves), pt = M(pants), so = M(shoes);
  mesh(new THREE.SphereGeometry(R, 48, 36), sk, 0, 0, 0, head);
  const on = (x, y, o = .0) => [x, y, Math.sqrt(Math.max(0, R * R - x * x - y * y)) + o];
  // torso
  const prof = [[0, 0], [.38, 0], [.5, .06], [.54, .2], [.46, .75], [.36, 1.08], [.24, 1.2], [0, 1.22]].map(p => new THREE.Vector2(...p));
  mesh(new THREE.LatheGeometry(new THREE.SplineCurve(prof).getPoints(40), 36), sh, 0, 0, 0, body).scale.z = .78;
  if (hood) { const h = mesh(rot(new THREE.TorusGeometry(.33, .13, 12, 32), Math.PI / 2 - .2, 0, 0), sh, 0, 1.12, 0, body); [-.12, .12].forEach(x => mesh(cyl(.025, .3), wht, x, .88, .39, body)); mesh(box(.5, .26, .1), sh, 0, .3, .4, body); }
  // hair
  if (hair === 'tuft') { mesh(new THREE.SphereGeometry(R * 1.05, 40, 20, 0, 7, 0, 1.12), hr, 0, .04, -.07, head); [[-.45, .72, .3, .7], [-.12, .9, .35, .25], [.22, .9, .3, -.25], [.5, .68, .28, -.8]].forEach(([x, y, z, a]) => { const c = mesh(new THREE.ConeGeometry(.24, .62, 16), hr, x, y, z, head); c.rotation.z = a; c.rotation.x = .35; }); }
  if (hair === 'curly') { for (let i = 0; i < 26; i++) { const a = i * 2.4, q = Math.sqrt(i / 26) * 1.25; mesh(new THREE.SphereGeometry(.27, 18, 14), hr, Math.sin(q) * Math.cos(a) * R, Math.cos(q) * R + .04, Math.sin(q) * Math.sin(a) * R - .12, head); } }
  if (hair === 'long') { mesh(new THREE.SphereGeometry(R * 1.07, 40, 24, 0, 7, 0, 1.15), hr, 0, .03, -.08, head); [-1, 1].forEach(s => { const c = mesh(new THREE.CapsuleGeometry(.2, .9, 8, 18), hr, s * .8, -.35, -.12, head); c.rotation.z = s * .12; }); mesh(new THREE.SphereGeometry(.3, 20, 16), hr, 0, .95, -.2, head); }
  if (hair === 'beanie') { mesh(new THREE.SphereGeometry(R * 1.08, 40, 20, 0, 7, 0, 1.2), hr, 0, .06, 0, head); mesh(rot(new THREE.TorusGeometry(R * .97, .13, 14, 44), Math.PI / 2, 0, 0), hr, 0, .38, 0, head); }
  if (hair === 'top') { mesh(new THREE.SphereGeometry(R * 1.04, 40, 20, 0, 7, 0, 1.05), hr, 0, .03, -.08, head); mesh(cyl(.82, .1), blk, 0, .72, 0, head); mesh(cyl(.52, .85), blk, 0, 1.18, 0, head); mesh(cyl(.535, .16), M(0xa52f2f), 0, .86, 0, head); }
  [-1, 1].forEach(s => mesh(new THREE.SphereGeometry(.17, 18, 14), sk, s * R * .98, -.05, 0, head).scale.x = .6);
  if (mask) { const b = mesh(new THREE.SphereGeometry(R * 1.03, 40, 16, 0, 7, 1.2, .52), M(0x24202e), 0, 0, 0, head); }
  // face
  const eyes = [-1, 1].map(s => { const g = new THREE.Group(); g.position.set(...on(s * .29, .1, .02)); face.add(g); const w = mesh(new THREE.SphereGeometry(1, 28, 20), wht, 0, 0, 0, g); w.scale.set(.25, .27, .08); const p = mesh(new THREE.SphereGeometry(1, 20, 14), blk, 0, 0, .09, g); p.scale.set(.1, .11, .03); return { g, w, p, s }; });
  const brows = [-1, 1].map(s => { const b = mesh(new THREE.CapsuleGeometry(.05, .3, 6, 12).rotateZ(Math.PI / 2), blk, 0, 0, 0, face); return { b, s }; });
  mesh(new THREE.SphereGeometry(.1, 18, 14), M(new THREE.Color(skin).multiplyScalar(.86)), ...on(0, -.1, .05), face);
  const mz = on(0, -.42, .02), mo = {}, arc = (f) => { const m = mesh(new THREE.TorusGeometry(.2, .045, 10, 24, Math.PI), blk, mz[0], mz[1] + (f ? .1 : -.1), mz[2], face); m.rotation.z = f ? Math.PI : 0; return m; };
  mo.smile = arc(true); mo.frown = arc(false); mo.flat = mesh(new THREE.CapsuleGeometry(.045, .28, 6, 12).rotateZ(Math.PI / 2), blk, ...mz, face);
  mo.o = mesh(new THREE.SphereGeometry(1, 28, 20), blk, ...mz, face); mo.o.scale.set(.15, .2, .05);
  mo.grin = new THREE.Group(); mo.grin.position.set(...mz); face.add(mo.grin); { const s = new THREE.Shape(); s.moveTo(-.34, .12); s.lineTo(.34, .12); s.absarc(0, .12, .34, 0, -Math.PI, true); mesh(new THREE.ExtrudeGeometry(s, { depth: .02, bevelEnabled: false }), blk, 0, 0, 0, mo.grin); mesh(box(.54, .1, .03), wht, 0, .055, .02, mo.grin); }
  mo.teeth = new THREE.Group(); mo.teeth.position.set(...mz); face.add(mo.teeth); mesh(box(.56, .26, .04), blk, 0, 0, 0, mo.teeth); for (let i = 0; i < 4; i++) for (const y of [-.055, .055]) mesh(box(.115, .09, .04), wht, -.19 + i * .127, y, .02, mo.teeth);
  Object.values(mo).forEach(m => m.traverse(o => o.castShadow = false));
  // limbs
  const cylU = cyl(1, 1, 1, 18), limb = (a, b, r) => ({ u: mesh(cylU, a, 0, 0, 0, root), l: mesh(cylU, b, 0, 0, 0, root), j: mesh(new THREE.SphereGeometry(r, 16, 12), a, 0, 0, 0, root), r });
  const arms = [limb(sl, sk, .125), limb(sl, sk, .125)], legs = [limb(pt, pt, .15), limb(pt, pt, .15)];
  const hands = [0, 1].map(() => mesh(new THREE.SphereGeometry(.19, 20, 16), sk, 0, 0, 0, root)), feet = [0, 1].map(() => mesh(new THREE.CapsuleGeometry(.17, .26, 8, 16).rotateX(Math.PI / 2), so, 0, 0, 0, root));
  const bar = (m, a, b, r) => { m.position.copy(a).add(b).multiplyScalar(.5); m.scale.set(r, a.distanceTo(b), r); m.quaternion.setFromUnitVectors(UP, b.clone().sub(a).normalize()); };
  const ik = (L, a, b, len, pole) => { const d = b.clone().sub(a), D = Math.max(.01, d.length()), l = Math.max(len, D / 2), h = Math.sqrt(Math.max(0, l * l - D * D / 4)), n = d.normalize(), p = V(pole); p.addScaledVector(n, -p.dot(n)).normalize(); const m = a.clone().add(b).multiplyScalar(.5).addScaledVector(p, h); bar(L.u, a, m, L.r); bar(L.l, m, b, L.r * .82); L.j.position.copy(m); };
  const MOOD = { // brow tilt, brow height, eye size, pupil size, mouth
    calm: [0, .5, .8, 1, 'flat'], happy: [-.12, .56, .95, 1.1, 'smile'], grin: [-.15, .58, 1, 1.1, 'grin'], smug: [.28, .46, .72, 1, 'smile'], angry: [.5, .42, .85, .9, 'teeth'], mad: [.5, .42, .85, .9, 'frown'], shock: [-.25, .72, 1.3, .6, 'o'], sad: [-.4, .52, 1, 1.1, 'frown'], scared: [-.4, .66, 1.25, .55, 'teeth'], think: [.2, .5, .85, 1, 'flat'] };
  const api = { root, head, body, hands, feet,
    // hand/foot targets are local; whand/world targets via api.local()
    local: (x, y, z) => { root.updateMatrixWorld(); return root.worldToLocal(new THREE.Vector3(x, y, z)).toArray(); },
    set(o = {}) {
      const { x = 0, y = 0, z = 0, ry = 0, s = 1, rz = 0, rx = 0, lh = [-.78, 1.5, .3], rh = [.78, 1.5, .3], lf = [-.3, 0, 0], rf = [.3, 0, 0], hip = 1.25, lean = 0, pitch = 0, tilt = 0, nod = 0, turn = 0, mood = 'calm', look = [0, 0], squash = 0, blink = 0, elbow = [0, -.4, -1] } = o;
      root.position.set(x, y, z); root.rotation.set(rx, ry, rz); root.scale.setScalar(s); body.position.set(0, hip, 0); body.rotation.set(pitch, 0, lean); body.scale.set(1 + squash * .5, 1 - squash, 1 + squash * .5);
      head.position.set(0, 1.95, .02); head.rotation.set(nod - pitch * .6, turn, tilt - lean * .5);
      const [bt, bh, es, ps, mt] = MOOD[mood]; for (const k in mo) mo[k].visible = k === mt;
      eyes.forEach(e => { e.w.scale.set(.25 * es, .27 * es * (1 - blink * .9), .08); e.p.scale.set(.1 * ps, .11 * ps * (1 - blink * .8), .03); e.p.position.set(look[0] * .12, look[1] * .12, .085); });
      brows.forEach(({ b, s }) => { b.position.set(...on(s * .3, bh, .06)); b.rotation.z = s * bt; });
      body.updateMatrix(); const S = [-1, 1].map(s => V([s * .36, 1.0, 0]).applyMatrix4(body.matrix)), Hp = [-1, 1].map(s => V([s * .22, hip + .08, 0]));
      [lh, rh].forEach((h, i) => { const b = V(h); ik(arms[i], S[i], b, .72, [elbow[0] + (i ? .5 : -.5), elbow[1], elbow[2]]); hands[i].position.copy(b); });
      [lf, rf].forEach((f, i) => { const b = V([f[0], f[1] + .26, f[2]]); ik(legs[i], Hp[i], b, .56, [0, 0, 1]); feet[i].position.set(f[0], f[1] + .17, f[2] + .12); });
      return api;
    } };
  return api.set();
}
export const runPose = (t, r = 9, a = .75) => { const s = Math.sin(t * r), c = Math.cos(t * r); return { lf: [-.24, Math.max(0, c) * .5, s * a], rf: [.24, Math.max(0, -c) * .5, -s * a], lh: [-.62, 1.8 - s * .2, -s * .8 + .1], rh: [.62, 1.8 + s * .2, s * .8 + .1], hip: 1.18 + Math.abs(c) * .14, pitch: .2 }; };
export const idle = (t, k = 1) => ({ hip: 1.25 + Math.sin(t * 4) * .025 * k, tilt: Math.sin(t * 2.3) * .04 * k });
export const stripes = (a, b, n = 8) => canvasTex(64, 256, (c, w, h) => { for (let i = 0; i < n; i++) { c.fillStyle = i % 2 ? a : b; c.fillRect(0, i * h / n, w, h / n); } });

// ---------- sets ----------
export function room(o = {}) {
  if (STYLE.room) return STYLE.room(o);
  const { wall = 0x4b6a9b, floor = ['#a9653a', '#43210f'], key = 0xffe0b0, z = -4.5, w = 16, sky = 0xb9c6ff, ground = 0x55406a, fi = 1.2, ki = 2.8, wallMap = null, lx = -5, ly = 9, lz = 8, fy = 0 } = o, s = new THREE.Scene();
  lights(s, lx, ly, lz, { key, ki, sky, ground, fi }); s.background = new THREE.Color(0x120e1c);
  mesh(box(w, .4, 16), Array.isArray(floor) ? mat(0xffffff, { map: planks(floor[0], floor[1], 6, 2, 2) }) : mat(floor), 0, fy - .2, 2, s); mesh(box(w, 14, .3), mat(wallMap ? 0xffffff : wall, { map: wallMap, scale: .7 }), 0, 6.8, z, s);
  mesh(box(w, .45, .2), mat(0xe8dfd0), 0, fy + .22, z + .2, s); return s;
}
export function windowSet(s, x, y, z, night = true, w = 2.6, h = 3) {
  mesh(box(w + .4, h + .4, .2), mat(0xf2e8d6), x, y, z, s);
  mesh(box(w, h, .1), mat(0xffffff, { glow: night ? 1 : 1.25, map: canvasTex(256, 300, (g, W, H) => { const k = g.createLinearGradient(0, 0, 0, H); (night ? ['#0d1440', '#5a3d8c'] : ['#5fb4ee', '#ffe9b8']).forEach((c, i) => k.addColorStop(i, c)); g.fillStyle = k; g.fillRect(0, 0, W, H); if (night) { g.fillStyle = '#fff6cf'; g.beginPath(); g.arc(185, 70, 28, 0, 7); g.fill(); for (let i = 0; i < 24; i++) g.fillRect(rnd() * W, rnd() * 180, 3, 3); } for (let i = 0; i < 6; i++) { g.fillStyle = night ? '#191538' : '#7c9ac4'; const hh = 60 + rnd() * 90; g.fillRect(i * 46, H - hh, 42, hh); g.fillStyle = '#ffd25e'; for (let j = 0; j < 5; j++) g.fillRect(i * 46 + 6 + rnd() * 26, H - hh + 8 + rnd() * (hh - 20), 6, 8); } }) }), x, y, z + .1, s).castShadow = false;
  mesh(box(.1, h, .16), mat(0xf2e8d6), x, y, z + .14, s); mesh(box(w, .1, .16), mat(0xf2e8d6), x, y, z + .14, s);
}
export function plant(parent, x, y, z, s = 1) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(s); parent.add(g); mesh(cyl(.38, .75, .52), mat(0xe0653a), 0, .38, 0, g);
  for (let i = 0; i < 9; i++) { const a = i * 2.4, r = .18 + .3 * rnd(); mesh(new THREE.SphereGeometry(.3 + rnd() * .16, 22, 16), mat(i % 2 ? 0x2f9a4a : 0x55bd4f), Math.cos(a) * r, 1.05 + i * .1, Math.sin(a) * r, g); }
}
// deterministic burst of little pieces: call .at(t, startTime)
export function burst(parent, n, colors, { size = .12, v = 5, up = 5, g = 14, flat = false, round = false } = {}) {
  const G = new THREE.Group(); parent.add(G); const ps = [...Array(n)].map((_, i) => ({ m: mesh(i % 2 && !round ? box(size, size * 1.5, size * .3) : new THREE.SphereGeometry(size * .7, 10, 8), mat(colors[i % colors.length], flat ? { glow: 1.4 } : {}), 0, 0, 0, G), d: [(rnd() - .5) * 2 * v, rnd() * up + up * .3, (rnd() - .5) * 2 * v], r: rnd() * 9 }));
  return { G, at(t, a, life = 1.6) { const q = t - a; G.visible = q > 0 && q < life; if (G.visible) ps.forEach(p => { p.m.position.set(p.d[0] * q, p.d[1] * q - g * q * q / 2, p.d[2] * q); p.m.rotation.set(p.r * q, p.r * q * 1.3, 0); p.m.scale.setScalar(Math.max(.01, 1 - (q / life) ** 3)); }); } };
}
// a pipe/hose through points
export const tube = (pts, r, m, parent, seg_ = 80) => mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p))), seg_, r, 14), m, 0, 0, 0, parent);

// ---------- timing + camera ----------
export function clock(timing) {
  const L = Object.fromEntries(timing.lines.map(l => [l.id, l]));
  return { L, end: timing.duration, s: id => L[id].start, e: id => L[id].end, w: (id, word, n = 0) => { const h = L[id].words.filter(x => x[0].toLowerCase().replace(/[^a-z0-9']/g, '') === word)[n]; if (!h) throw new Error(`no word "${word}" #${n} in line ${id}`); return h[1]; } };
}
// shots: [time, from[x,y,z,tx,ty,tz], to?, secondsToReach?, fov?]. Cuts between shots; snaps fast from->to, then keeps creeping in.
export function shoot(cam, t, shots, shakes = []) {
  shots = [...shots].sort((a, b) => a[0] - b[0]);
  let i = shots.findLastIndex(s => t >= s[0]); if (i < 0) i = 0; const [a, p, q = p, d = 0, fov = 36] = shots[i], end = shots[i + 1]?.[0] ?? a + 3;
  const k = d ? 1 - Math.pow(1 - clamp((t - a) / d), 3) : 1, v = p.map((n, j) => lerp(n, q[j], k)), creep = 1 - .05 * clamp((t - a) / Math.max(1, end - a)); let sx = 0, sy = 0;
  for (const [st, amp] of shakes) if (t >= st && t < st + .5) { const f = amp * Math.exp(-(t - st) * 9); sx += Math.sin(t * 97) * f; sy += Math.cos(t * 83) * f; }
  cam.position.set(v[3] + (v[0] - v[3]) * creep + sx + Math.sin(t * 1.3) * .03, v[4] + (v[1] - v[4]) * creep + sy + Math.cos(t * 1.1) * .03, v[5] + (v[2] - v[5]) * creep);
  cam.lookAt(v[3] + sx * .6, v[4] + sy * .6, v[5]); cam.fov = fov * (1 + .07 * Math.exp(-(t - a) * 14)); return i;
}
export { THREE, mat, mesh, box, cyl, planks, canvasTex, lights, lamp, seg, back, lerp, clamp, rnd };
export { drop } from './engine.js';
// closed 2D outline -> Shape
export const poly = pts => { const s = new THREE.Shape(); pts.forEach((p, i) => i ? s.lineTo(...p) : s.moveTo(...p)); return s; };
export const slab = (pts, depth, bevel = 0) => new THREE.ExtrudeGeometry(poly(pts), bevel ? { depth, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 3 } : { depth, bevelEnabled: false });
// two-tone sunburst backdrop for close-ups
export const sunburst = (parent, x, y, z, c1, c2, size = 16, glow = .8) => { if (STYLE.on) return null; const m = mesh(box(size, size, .1), mat(0xffffff, { glow, blot: .1, map: canvasTex(1024, 1024, g => { g.fillStyle = c1; g.fillRect(0, 0, 1024, 1024); g.fillStyle = c2; for (let i = 0; i < 24; i += 2) { g.beginPath(); g.moveTo(512, 512); g.arc(512, 512, 900, i / 24 * 6.2832, (i + 1) / 24 * 6.2832); g.fill(); } }) }), x, y, z, parent); m.castShadow = false; return m; };
