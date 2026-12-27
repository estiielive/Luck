import { THREE, mat, mesh, box, cyl, planks, lights, lamp, seg, back, drop, lerp, clamp, rot, person, runPose, idle, stripes, room, windowSet, plant, burst, clock, shoot } from '../../engine/kit.js';
import { R, PX, REST, DRV, TOP, SH, RIGHT, WRONG, LEN, C, ride, pinGeo, makeKey, makeLock } from './lock.js';

function bench() {
  const s = room({ fy: -4.8, wall: 0x3c4f9a, lx: -5, ly: 9, lz: 9 });
  mesh(box(18, .5, 9), mat(0xffffff, { map: planks('#b8703c', '#431d0e', 5, 1.4, 1) }), 0, -1.72, 1.5, s); mesh(box(18, 3, .2), mat(0x5e3018), 0, -3.4, 5.9, s);
  windowSet(s, -1.6, 5.4, -4.3, true, 3, 3.4); mesh(box(5, .18, 1.1), mat(0xa85f2e), 4.2, 4.3, -3.9, s);
  [[3, 0xffb52e, .7], [3.75, 0x18b39b, .55], [4.4, 0xff5340, .85]].forEach(([x, c, h]) => mesh(cyl(.28, h), mat(c, { gloss: 1 }), x, 4.4 + h / 2, -3.8, s));
  plant(s, -3.4, -1.47, -2.4, 1.2); mesh(cyl(.42, 1), mat(0xff8f2b), 2.7, -.97, -2.3, s); [[0xff4438, -.14, .1], [0x2f8fff, .05, -.12], [0xffffff, .16, .2]].forEach(([c, x, a]) => { mesh(cyl(.07, 1.7), mat(c), 2.7 + x, -.2, -2.3, s).rotation.z = a; });
  [-.8, .8].forEach(x => mesh(box(.5, .32, 2.3), mat(0xd08a48), x, -1.31, 0, s)); lamp(s, 3, 5, 3, 0xff9a4a, 30); return s;
}
function house() {
  const s = new THREE.Scene(); s.background = new THREE.Color(0x0c1238); lights(s, -7, 11, 12, { key: 0xc4d2ff, ki: 2.3, sky: 0x93a5ee, ground: 0x4a3a6a, fi: 1.2 });
  const wall = (w, h, x, y) => mesh(box(w, h, .4), mat(0xffffff, { map: planks('#5f7fc4', '#1a2350', 8, w / 4, h / 4) }), x, y, -.1, s); wall(6, 14, -4.55, 2); wall(6, 14, 4.8, 2); wall(3.4, 6, .12, 6);
  const tr = mat(0xfff3dd); mesh(box(.3, 6.1, .7), tr, -1.5, .05, 0, s); mesh(box(.4, 6.1, .7), tr, 1.68, .05, 0, s); mesh(box(3.9, .4, .8), tr, .11, 3.15, 0, s);
  mesh(box(30, .4, 10), mat(0x6d6a8c, { scale: .7 }), 0, -3.05, 4.8, s); mesh(box(2.7, .08, 1.3), mat(0xd2542f, { blot: .4, scale: 5 }), 0, -2.8, 1.6, s); plant(s, 2.95, -2.85, 1.1, 1.2); plant(s, -3.1, -2.85, .8, .95);
  mesh(cyl(.28, .7, .38, 6), mat(0xffd35a, { glow: 2.4 }), 2.6, 2.35, .6, s).castShadow = false; mesh(cyl(.42, .22, .12, 6), mat(0x2a2438), 2.6, 2.8, .6, s); mesh(box(.2, .5, .5), mat(0x2a2438), 2.6, 2.75, .25, s); lamp(s, 2.3, 2.1, 2.2, 0xffa63d, 38, 12);
  mesh(box(9, 9, .2), mat(0xffa24d), .5, 1, -7, s); mesh(box(9, .3, 7), mat(0xffffff, { map: planks('#c9803f', '#54240c', 5) }), .5, -2.98, -3.7, s); [-3.6, 4.6].forEach(x => mesh(box(.2, 9, 7), mat(0xf08a3c), x, 1, -3.7, s));
  const co = mat(0x159e8c), cu = mat(0x2cc4ae); mesh(box(3, .7, 1.3), co, .3, -2.4, -5.4, s); mesh(box(3, 1.5, .45), co, .3, -1.6, -6.1, s); [-1.35, 1.95].forEach(x => mesh(box(.4, 1.15, 1.4), co, x, -2.15, -5.4, s)); [-.42, 1.02].forEach(x => mesh(box(1.38, .3, 1.2), cu, x, -1.92, -5.3, s)); lamp(s, .4, 2.2, -3.4, 0xffd9a0, 40);
  const hinge = new THREE.Group(); hinge.position.set(-1.3, 0, 0); s.add(hinge); const red = mat(0xc8402f), in2 = mat(0xa32c22); mesh(box(2.62, 5.7, .24), red, 1.31, 0, 0, hinge);
  [[.7, 1.75], [1.92, 1.75], [.7, -1.5], [1.92, -1.5]].forEach(([x, y]) => { mesh(box(.9, 1.7, .08), in2, x, y, .13, hinge); mesh(box(.66, 1.44, .08), red, x, y, .17, hinge); });
  const lock = new THREE.Group(), brass = mat(0xffb52e, { metal: .7 }), face = new THREE.Group(); lock.position.set(2.2, .42, .12); hinge.add(lock); mesh(rot(cyl(.3, .1), Math.PI / 2, 0, 0), mat(0xc97a14, { metal: .5 }), 0, 0, .05, lock); face.position.z = .12; lock.add(face);
  mesh(rot(cyl(.2, .1), Math.PI / 2, 0, 0), brass, 0, 0, 0, face); mesh(box(.045, .2, .02), mat(0x120e1c), 0, 0, .055, face); const keys = [0xff3b3b, 0x3ee06a].map((c, i) => { const k = makeKey(i ? RIGHT : WRONG, c); k.scale.set(.2, .26, .26); k.rotation.y = Math.PI / 2; face.add(k); return k; }); mesh(rot(cyl(.24, .2), Math.PI / 2, 0, 0), brass, 2.2, .42, -.2, hinge);
  mesh(rot(cyl(.2, .1), Math.PI / 2, 0, 0), brass, 2.2, -.5, .17, hinge); mesh(new THREE.SphereGeometry(.25, 32, 20), brass, 2.2, -.5, .42, hinge); const bolt = mesh(box(.7, .2, .16), mat(0xe6edf5, { metal: .5 }), 2.55, .42, .03, hinge);
  const pop = PX.map((_, i) => { const g = new THREE.Group(); s.add(g); mesh(pinGeo(LEN[i]), mat(C.pin, { gloss: 1 }), 0, -LEN[i], 0, g); mesh(pinGeo(DRV), mat(C.drv, { gloss: 1 }), 0, .01, 0, g); return g; });
  const thief = person({ hair: 'beanie', hairColor: 0x24202e, mask: true, shirt: 0x24202e, shirtMap: stripes('#1f1b2a', '#f3eee0', 10), pants: 0x2b2740, shoes: 0x14111c, hood: false, group: 1, skin: 0xf2c9a0 }), hero = person({ group: 2 }); s.add(thief.root, hero.root);
  return { s, hinge, face, keys, bolt, pop, thief, hero, bits: burst(s, 26, [0xffd23c, 0xff4438, 0xffffff], { v: 4, up: 5 }) };
}

export default function (timing) {
  const { s: S, w, end } = clock(timing), lock = makeLock(), B = bench(), H = house(); B.add(lock.g);
  const T = { try: S('try'), cyl: S('cyl'), cut: S('cut'), wrong: S('wrong'), right: S('right'), spin: S('spin'), loop: S('loop') };
  const hit = w('hook', 'destroyed'), jam = w('try', 'jams'), no = w('try', 'nothing'), slam = w('cyl', 'slamming'), spin2 = w('spin', 'spins'), bolt = w('spin', 'bolt'), door = w('spin', 'door'), pops = w('spin', 'pops'), chop = w('cut', 'chopped'), boom = w('right', 'boom'), hits = w('right', 'hits'), still = w('wrong', 'still');
  const drops = PX.map((_, i) => slam + i * .1), F = -2.85;

  function houseShot(t, cam) {
    const { thief, hero } = H, hook = t < T.try, loop = t >= T.loop, open = t >= bolt - .1 && !loop;
    H.hinge.rotation.y = 0; H.face.rotation.z = 0; H.bolt.position.x = 2.55; H.keys.forEach(k => k.visible = false); H.pop.forEach(p => p.visible = false); hero.root.visible = false; thief.root.visible = true; H.bits.G.position.set(.9, .5, .8); H.bits.at(t, hook ? hit : -9);
    let shots, sh = [], ui;
    if (hook) { // pins fly out of the lock and boot him backwards
      const k = clamp((t - hit) / .55), fly = t > hit; thief.set({ x: lerp(-.15, .2, k), y: F + Math.sin(k * Math.PI) * .9, z: lerp(1.6, 2.4, k), ry: fly ? .5 : .75, rz: fly ? k * .9 : 0, mood: fly ? 'shock' : 'angry', lh: fly ? [-1.2, 2.9, .4] : [-.2, 2.5, 1.0], rh: fly ? [1.2, 2.9, .4] : [.55, 2.55 + Math.sin(t * 40) * .06, 1.1], lf: fly ? [-.7, .5, .6] : [-.3, 0, 0], rf: fly ? [.7, .7, .7] : [.3, 0, 0], look: [.6, 0], lean: fly ? 0 : Math.sin(t * 40) * .03 });
      H.pop.forEach((p, i) => { const q = back(t, hit - .08 + i * .03, hit + .2 + i * .03); p.visible = t > hit - .08 + i * .03; p.position.set(lerp(.9, -.35 + i * .52, q), lerp(.42, 1.75 + Math.sin(t * 7 + i) * .07, q), lerp(.2, 2.6, q)); p.scale.setScalar(.95 * Math.max(.02, q)); p.rotation.z = (1 - q) * 7 + Math.sin(t * 6 + i) * .1; });
      const five = w('hook', 'five'); shots = [[0, [2.9, .9, 10, .25, .1, .8], [2.2, .7, 8.8, .35, .2, .8], .8], [hit - .03, [.8, .9, 10.6, 0, -.1, 1], [.3, .8, 12, 0, 0, 1], .3], [five, [.7, 1.4, 11, .68, .9, 2.4], [.7, 1.4, 9.6, .68, .95, 2.4], .3]]; sh = [[hit, .35], [five, .1]];
      ui = u => { u.impact(...u.P([.7, .5, .4]), hit - .02, 300); u.speed(hit, hit + .5); u.flash(hit); u.stamp('5 PINS', 540, 1130, five, T.try, { color: '#ff4b3e', size: 170 }); };
    } else if (!loop && !open) { // finds key, jams it in
      const ins = seg(t, jam - .1, jam + .12), near = t > jam - .2, wig = t > jam + .15 && t < no ? Math.sin(t * 45) : 0; H.keys[0].visible = near; H.keys[0].position.z = lerp(1.0, .09, ins); H.face.rotation.z = wig * .06;
      thief.set({ x: near ? -.35 : -.2, y: F, z: near ? 1.5 : 2.2, ry: near ? .8 : .1, mood: t > no ? 'shock' : near ? 'teeth' && 'angry' : 'grin', rh: near ? [.75, 1.9, 1.0] : [.6, 3.5, .9], lh: near ? [-.6, 1.6, .7] : [-.9, 1.4, .3], lean: wig * .05, look: near ? [.6, .2] : [.5, .6], ...(near ? {} : idle(t)) });
      if (!near) { H.keys[0].visible = true; H.face.rotation.z = 0; const p = [.55, 1.0, 3.35]; const q = H.hinge.worldToLocal(new THREE.Vector3(...p)); H.keys[0].position.set((q.x - 2.2), q.y - .42, q.z - .24); H.keys[0].rotation.y = -2.2 + Math.sin(t * 5) * .3; H.keys[0].scale.setScalar(.34); } else { H.keys[0].position.x = H.keys[0].position.y = 0; H.keys[0].rotation.y = Math.PI / 2; H.keys[0].scale.set(.2, .26, .26); }
      shots = [[T.try, [.1, .8, 11.5, .1, .3, 2.2], [.15, .8, 9.6, .2, .4, 2.2], .35], [jam - .15, [-.2, .9, 4.6, 1.0, .2, 0], [.2, .8, 3.9, 1.0, .25, 0], .3], [no - .02, [3.2, .8, 8.6, -.1, .45, 1.6], [2.8, .75, 7, -.1, .5, 1.6], .3]]; sh = [[jam + .1, .16]]; if (t >= jam - .15 && t < no) thief.root.visible = false;
      ui = u => { u.mark(false, 800, 560, no + .02, T.cyl); u.stamp('jam!', 330, 620, jam + .1, no, { size: 130, color: '#ff8f2b' }); };
    } else if (open) { // bolt slides, door pops, owner is home
      const pk = back(t, pops - .06, pops + .3); H.keys[1].visible = true; H.keys[1].position.set(0, 0, .09); H.keys[1].rotation.y = Math.PI / 2; H.keys[1].scale.set(.2, .26, .26); H.face.rotation.z = -1.35 * seg(t, bolt - .1, bolt + .1); H.bolt.position.x = 2.55 - .42 * seg(t, w('spin', 'flies') - .05, w('spin', 'flies') + .12); H.hinge.rotation.y = 1.85 * pk;
      thief.root.visible = false; hero.root.visible = t > door - .1; hero.set({ x: .15, y: F + Math.abs(Math.sin(t * 9)) * .12, z: -1.4 + 1.6 * seg(t, pops, pops + .3), mood: 'grin', rh: [1.0, 3.9 + Math.sin(t * 18) * .15, .5], lh: [-1.0, 3.9 + Math.cos(t * 18) * .15, .5], ...idle(t) });
      shots = [[bolt - .1, [-.4, 1.0, 5.0, 1.05, .25, 0], [.3, .8, 3.9, 1.2, .35, 0], .4], [door - .05, [.3, .5, 13, .1, -.2, 0], [.2, .4, 9.4, .15, -.2, 0], .7]]; sh = [[bolt + .3, .1], [pops, .25]]; H.bits.G.position.set(.1, 3.2, .6); H.bits.at(t, pops);
      ui = u => { u.stamp('CLACK', 380, 560, w('spin', 'flies') + .05, door - .05, { color: '#3ee06a', size: 140 }); u.flash(pops, .12); u.speed(pops, pops + .35); };
    } else { // locked out again; ends on the opening frame
      const why = w('loop', 'which'), r = Math.sin(t * 40); thief.set({ x: -.15, y: F, z: 1.6, ry: .75, mood: t < why ? 'sad' : 'angry', lh: [-.2, 2.5, 1], rh: [.55, 2.55 + r * .06, 1.1], look: [.6, 0], lean: r * .03 });
      if (t < why) thief.set({ x: 0, y: F, z: 2.4, ry: 0, mood: 'sad', lh: [-1.05, 2.1, .6], rh: [1.05, 2.1, .6], look: [0, .1], ...idle(t), tilt: .16 });
      shots = [[T.loop, [.1, .5, 12, 0, 0, 2.2], [.1, .5, 9.8, 0, .1, 2.2], .35], [why - .02, [3.4, 1.1, 11.2, .2, 0, .8], [2.92, .9, 10.05, .25, .1, .8], .9]]; ui = u => { u.tag('KEYS: 0', 540, 330, w('loop', "doesn't"), why, { color: '#ff4b3e', size: 76 }); };
    }
    shoot(cam, t, shots, sh); return { scene: H.s, ui };
  }

  function benchShot(t, cam) {
    const { spin, front, pins, good, bad, line } = lock, wi = T.wrong - .05, ri = T.right - .02;
    const cut = seg(t, T.cyl + .3, T.cyl + .7); front.visible = cut < .995; front.position.set(cut * 1.5, -cut * cut * 5, cut * 6); front.rotation.set(cut * 1.2, 0, cut * .8);
    const wo = T.right - .22, sb = t < wo ? lerp(4.4, 0, seg(t, wi, wi + .5)) : lerp(0, 6, seg(t, wo, wo + .2)), sg = lerp(4.6, 0, seg(t, ri, boom + .04)); bad.visible = t > wi && t < wo + .2; good.visible = t > ri; bad.position.x = -SH - sb; good.position.x = -SH - sg;
    const K = good.visible ? RIGHT : WRONG, s = good.visible ? sg : bad.visible ? sb : 9, pull = seg(t, T.cut + .05, T.cut + .4) * (1 - seg(t, T.wrong - .22, T.wrong - .02)), split = back(t, chop, chop + .16) * pull;
    const inW = t > wi + .5 && t < wo, inR = t > boom && t < spin2;
    pins.forEach((p, i) => {
      const d = drop(t, drops[i], .26), y = lerp(TOP - .22 - DRV - LEN[i], Math.max(REST, ride(K, i, s)), d), cy = y + LEN[i], g = split * .55, px = PX[i] * (1 + pull * .15);
      p.low.position.set(px, y - pull * .1 - g * .25, pull * 1.6); p.low.rotation.x = 0; p.up.position.set(px, cy + .008 + g * .75, pull * 1.6); p.spr.position.y = cy + DRV; p.spr.scale.y = TOP - cy - DRV;
      p.ring.visible = inW || inR; p.ring.position.set(px, cy, 0); p.ring.material.color.set(inR ? 0x3ee06a : 0xff2a22).multiplyScalar(1.8); p.ring.scale.setScalar(1.05 + .1 * Math.sin(t * 18)); });
    const free = Math.sin((t - T.cyl) * 9) * .6 * seg(t, T.cyl + .6, T.cyl + .8) * (1 - seg(t, slam - .1, slam)), jit = (a, b) => t > a && t < b ? Math.sin(t * 60) * .03 : 0, go = seg(t, spin2 - .05, spin2 + .5);
    if (t < slam + .02) pins.forEach(p => { p.low.position.applyAxisAngle(new THREE.Vector3(1, 0, 0), -free); p.low.rotation.x = -free; });
    spin.rotation.x = free + jit(slam + .7, T.cut - .1) + jit(still, wo) - go * (1.45 + Math.PI * 2);
    line.visible = inW || inR || (t > ri && t < spin2); line.material.color.set(inR ? 0x3ee06a : 0xffffff).multiplyScalar(1.7); line.scale.y = 1 + 2 * (inR ? 1 - seg(t, boom, boom + .4) : 0);
    const A = [-3.9, 2.8, 12.4, -.05, .3, 0], G = [-1, 1.5, 8.9, 0, .3, 0], K2 = [-4.6, 2.2, 13.2, -.95, .1, 0], hi = w('wrong', 'high'), lo = w('wrong', 'low');
    shoot(cam, t, [[T.cyl, A, [-1.2, 1.9, 9.8, 0, .25, 0], .7], [slam - .03, [1.6, 3.2, 8.4, 0, .5, 0], [.8, 2.2, 8.8, 0, .4, 0], .5], [T.cut, [0, 1.6, 9.8, 0, .4, 0], [-.6, 1.8, 9.2, 0, .3, .8], .4], [chop, [2, 1.5, 9.4, .1, .4, 1.2], [1.3, 1.4, 8.7, .1, .4, 1.2], .3], [T.wrong - .05, K2, [-4, 2, 12.2, -.8, .1, 0], .6], [w('wrong', 'some') - .03, [-.4, 1.3, 9, 0, .5, 0], [0, 1.2, 7.4, 0, .75, 0], .35], [still - .02, G, [-1.4, 1.5, 9.6, -.1, .2, 0], .3], [T.right - .05, K2, [-3.8, 1.9, 11.6, -.8, .1, 0], .3], [hits - .05, [-.6, 1, 8.6, 0, .6, 0], [0, .95, 6.9, 0, .7, 0], .35], [T.spin, G, [-3.4, 2.8, 11.6, -.5, .1, 0], .5]],
      [...drops.map(d => [d + .16, .09]), [chop, .2], [wi + .45, .15], [still, .12], [boom, .3], [spin2, .1]]);
    return { scene: B, ui: u => {
      u.stamp('SLAM', 300, 520, slam + .1, slam + .75, { color: '#ff4b3e', size: 150 }); u.speed(chop, chop + .3); u.flash(chop, .1); u.stamp('chop!', 540, 330, chop + .02, T.wrong - .08, { size: 160 });
      u.tag('TOO HIGH', 760, 420, hi - .3, still, { color: '#ff6a5e', to: [PX[2], R + .19, .18] }); u.tag('TOO LOW', 270, 800, lo - .25, still, { color: '#ff6a5e', to: [PX[0], R - .33, .18] }); u.mark(false, 540, 430, still, wo, 1.2);
      u.flash(boom, .14, '120,255,150', .6); u.speed(boom, boom + .35, 'rgba(120,255,150,.8)'); u.stamp('BOOM', 540, 430, boom, hits - .05, { color: '#3ee06a', size: 210 }); u.mark(true, 540, 360, hits + .25, T.spin, 1.1); } };
  }
  const five = w('hook', 'five'), wi = T.wrong - .05, ri = T.right - .02;
  const sfx = [['rattle', 0, .6], ['boom', hit, 1], ...PX.map((_, i) => ['pop', five - .02 + i * .07, .5]), ['pop', T.try, .5], ['clack', jam + .05, .9], ['rattle', jam + .12, .6], ['womp', no, .5], ['slice', T.cyl + .25, .7], ...drops.map(d => ['thunk', d + .14, .8]), ['whoosh', T.cut, .5], ['snap', chop, 1], ['slice', chop, .6], ['tick', wi + .2, .6], ['tick', wi + .3, .6], ['thunk', wi + .45, .8], ['buzz', w('wrong', 'high') - .3, .4], ['buzz', w('wrong', 'low') - .25, .4], ['buzz', still, .7], ['whoosh', ri, .6], ['boom', boom, .9], ...[0, 1, 2, 3, 4].map(i => ['note' + i, boom + .05 + i * .07, .5]), ['slide', spin2 - .05, .7], ['thunk', w('spin', 'flies') + .05, 1], ['whoosh', door, .6], ['boom', pops, .7], ['ding', pops + .1, .6], ['womp', w('loop', "doesn't"), .5], ['whoosh', w('loop', 'which'), .6], ['rattle', end - .5, .6]];
  return { sfx, update: (t, cam) => t < T.cyl || t >= bolt - .1 ? houseShot(t, cam) : benchShot(t, cam) };
}
