// WHAT IF GRAVITY KEPT GOING UP? - the reference episode. Every trick in the style appears here once.
// Sources: walking limit ~4.6 G for a strongman, Poljak et al., arXiv 1808.07417. Blackout at 4-6 G untrained, head to foot: Air & Space Forces Magazine.
// CHECK BEFORE PUBLISHING: "ten Gs lying flat for about a minute" is from general knowledge, no source confirmed yet.
import { move, orbit, ease, lerp, clamp, ss, wob, levelCard } from 'what-if';

// The sky gets worse as the hours climb
const H5 = 'sunset', H9 = { kind: 'dead', trees: 1, leaf: '#74803a' };

const G = (s, from, to = from, a = 0, b = .6) => s.meter('GRAVITY', lerp(from, to, ease.io(clamp((s.t - s.at(a)) / b))), 10, { unit: 'G' });

export default {
  title: 'What if gravity kept going up?',
  fps: 24, size: [1920, 1080], world: 'meadow', host: 'classic', accent: '#ff5a36',
  voice: { name: 'am_michael', speed: 1.1 },

  shots: [
    { id: 'normal', mood: 'light', say: 'Right now, gravity is pulling on you with exactly one G.', spoken: 'Right now, gravity is pulling on you with exactly one gee.',
      sfx: s => [[.35, 'jump', .6], [1.0, 'thud', .35], ['pulling', 'jump', .6], [s.at('pulling') + .65, 'thud', .35], ['one', 'ding', .7]],
      play(s, t) {
        const hop = a => { const d = (t - a) / .65; return d > 0 && d < 1 ? 4 * d * (1 - d) * .6 : 0; }, j = s.at('pulling'), y = hop(.35) + hop(j);
        s.act(s.host, [[0, 'crouch', 'happy'], [.33, 'jump', 'happy', {}, .1], [.95, 'crouch', 'happy', {}, .1], [j - .02, 'jump', 'happy', {}, .1], [j + .6, 'crouch', 'happy', {}, .1], [j + .8, 'hips', 'smug']], { y, yaw: .15 });
        if (t > s.at('one') - .1) s.meter('GRAVITY', 1, 10, { unit: 'G', k: (t - s.at('one') + .1) / .25 });
      }, cam: move({ from: [-1.6, .75, 5.4], to: [-.9, 1.0, 4.7], look: [0, 1.25, 0], fov: 36, fit: 1 }) },

    { id: 'whatif', say: 'But what if it went up by one more G, every single hour?', spoken: 'But what if it went up by one more gee, every single hour?', cut: 'cut',
      sfx: s => [['but', 'riser', .8], ['every', 'tick'], ['single', 'tick'], ['hour', 'boom', .7]],
      play(s, t) { s.act(s.host, [[0, 'hips', 'smug'], ['went', 'idle', 'think', { lookY: .7, lookX: .4 }], ['every', 'idle', 'worried'], ['hour', 'scared', 'shocked', {}, .08]], { yaw: .1 }); G(s, 1); s.hit('hour', .7); if (t > s.at('hour')) s.ov.speed = 1 - ss(0, .7, t - s.at('hour')); },
      cam: (t, p, s) => { const k = ease.in(clamp(t / s.at('hour'))); return { pos: [.25, 1.55, lerp(4.2, 1.9, k)], look: [0, lerp(1.35, 1.62, k), 0], fov: 34, fit: 1 }; } },

    levelCard({ id: 'title', mood: 'light', lines: ['WHAT IF GRAVITY', 'KEPT GOING UP?'], bg: '#ff5a36', dur: 2.3, cut: 'cut' }),

    { id: 'h1', mood: 'tense', cut: 'wipe', say: 'Hour one. Two Gs. If you weigh one-eighty, you now weigh three-sixty.', spoken: 'Hour one. Two gees. If you weigh one eighty, you now weigh three sixty.',
      sfx: s => [['two', 'thud'], ['three', 'creak', .8], [s.at('three') + .15, 'thud', .9]],
      setup(s) { s.sc = s.add(s.scale('180'), 0, 0, 0); },
      play(s, t) { const k = ss(0, .5, t - s.at('two')); s.sc.set(String(Math.round(lerp(180, 360, ss(0, .7, t - s.at('now')))))); G(s, 1, 2, 'two');
        s.act(s.host, [[0, 'idle', 'neutral'], ['two', 'trudge', 'strain', { x: 0, lfz: 0, rfz: 0, lfy: 0, rfy: 0, hipY: .72, lean: .3 }, .3], ['now', 'idle', 'shocked', { hipY: .74, lean: .3, headPitch: .35, headYaw: .5, lookY: -.6 }, .3]], { y: .09, yaw: 0, sy: 1 - .03 * k }); s.label('+180 LB', [-.2, 1.5 * s.H + .1, 0], 'three', { dx: -360, dy: -90, color: '#ffe14d' }); },
      cam: move({ from: [1.5, 1.25, 4.6], to: [1.25, 1.3, 3.7], look: [.35, 1.05, 0], fov: 36, fit: .4 }) },

    { id: 'jump2', say: 'You try to jump. You barely leave the ground.',
      sfx: s => [['jump', 'jump', .7], [s.at('barely') + .1, 'thud', 1.2], [s.at('barely') + .1, 'debris', .3]],
      setup(s) { s.d = s.add(s.dust({ n: 10, r: 1.0, size: .16 })); },
      play(s, t) { const a = s.at('jump') + .15, b = s.at('barely') + .1, u = clamp((t - a) / (b - a)); s.act(s.host, [[0, 'crouch', 'strain'], [a, 'jump', 'scream', {}, .08], [b, 'crouch', 'strain', { sy: .92, sx: 1.05 }, .05], [b + .25, 'kneel', 'tired', {}, .35]], { y: 4 * u * (1 - u) * .13, yaw: -.35 }); s.d.at(t - b); G(s, 2); s.hit(b, .5, false); },
      cam: move({ from: [-.6, .28, 3.1], to: [-.3, .3, 3.0], look: [0, .72, 0], fov: 46, fit: 1 }) },

    levelCard({ id: 'card3', lines: ['HOUR 3', '4 G'], dur: 1.6, meter: ['GRAVITY', 4, 10, { unit: 'G' }] }),

    { id: 'birds', cut: 'cut', say: "Birds can't hold themselves up anymore. They just drop.",
      sfx: s => [[s.at('drop') - .5, 'drop'], ['drop', 'thud'], [s.at('drop') + .22, 'thud', .8], [s.at('drop') + .4, 'thud', .8], [s.at('drop') + .75, 'boom', .6]],
      setup(s) { s.b = [[-1.5, -.3, 0], [1.2, .5, .22], [-.4, -1.4, .4], [2.3, -1.2, .1], [.75, .9, .75]].map(([x, z, d], i) => { const b = s.add(s.bird(['#f4f1ea', '#6fb7e8', '#ffb347'][i % 3]), x, 5, z); b.scale.setScalar(i === 4 ? 1.9 : 1.6); return { b, x, z, d, u: s.add(s.dust({ n: 8, r: .8, size: .15, seed: i + 2 }), x, 0, z), q: s.add(s.debris({ n: 7, speed: 3, size: .06, seed: i }), x, 0, z) }; }); },
      play(s, t) { const a = s.at('drop'); s.b.forEach((o, i) => { const g = a + o.d, d = t - g, fall = clamp((t - g + .55) / .55), h0 = 2.7 + (i % 3) * .5 + Math.sin(t * 9 + i) * .08 - .5 * ss(0, a, t); o.b.position.set(o.x, lerp(h0, .06, fall * fall), o.z); o.b.flap(d < -.5 ? Math.sin(t * (24 + i) + i) * .9 : .9); o.b.rotation.set(d < -.5 ? .1 : 1.35 * fall, .5 + i, 0); o.u.at(d); o.q.at(d); });
        s.act(s.host, [[0, 'idle', 'worried', { headPitch: -.35, lookY: .7, hipY: .72, lean: .2 }], ['drop', 'scared', 'shocked', {}, .1], [a + .75, 'scared', 'scream', { headPitch: .1, lookY: -.8, hipY: .66 }, .1]], { x: -.35, z: -.4 }); s.hit(a, .25, false); s.hit(a + .75, .6); s.meter('GRAVITY', 4, 10, { unit: 'G' }); },
      cam: (t, p, s) => { const k = ease.io(clamp((t - s.at('drop') + .6) / .5)); return { pos: [.3, .7, 5.6], look: [.2, lerp(2.25, 1.0, k), 0], fov: 42 }; } },

    { id: 'walk4', cut: 'wipe', say: 'Half a G more, and even one of the strongest men alive could barely take a step.', spoken: 'Half a gee more, and even one of the strongest men alive could barely take a step.',
      sfx: s => [[.7, 'thud', .8], [1.9, 'thud', .9], [3.1, 'thud', 1], ['step', 'crack', .8]],
      setup(s) { s.buff = s.cast({ name: 'Strongman', build: 'buff', skin: '#d99a6c', head: 'human', hair: 'buzz', hairColor: '#8a3b1c', facialHair: 'beard', eyes: 'cool', top: 'tank', topColor: '#2f6bff', bottom: 'shorts', bottomColor: '#23222b', extras: ['belt'], height: 1.22, headSize: .85 }); s.c = s.add(s.crack({ r: 1.4, arms: 6 }), .2, 0, .5); },
      play(s, t) { const z = -.6 + t * .2; s.act(s.buff, [[0, 'trudge', 'strain']], { z, x: .2, yaw: .35 }); s.act(s.host, [[0, 'hands_knees', 'strain']], { x: -1.45, z: .1, yaw: .5 }); s.c.position.z = z + .3; s.c.at(t - s.at('step')); for (const a of [.7, 1.9, 3.1]) s.hit(a, .22, false); G(s, 4, 4.5, 'half'); },
      cam: move({ from: [1.9, .5, 4.4], to: [1.2, .55, 3.7], look: [-.1, 1.15, 0], lookTo: [-.15, 1.1, .2], fov: 42, ease: 'linear' }) },

    levelCard({ id: 'card5', world: H5, mood: 'dread', lines: ['HOUR 5', '6 G'], bg: '#ff8a1f', dur: 1.6, meter: ['GRAVITY', 6, 10, { unit: 'G' }] }),

    { id: 'blood', world: H5, cut: 'cut', mood: 'dread', captions: true, say: "Your heart can't push blood up to your brain. Everything goes grey. Then black.",
      sfx: [[.1, 'heart', 1.2], [1.0, 'heart', 1.2], [2.0, 'heart', 1.1], [3.1, 'heart', 1], [4.3, 'heart', .9], ['black', 'sting', .7]],
      play(s, t) { const g = s.at('grey'), k = ss(-1, .6, t - g); s.act(s.host, [[0, 'kneel', 'strain'], ['brain', 'kneel', 'dizzy', { headRoll: .2 }, .3], ['grey', 'kneel', 'tired', { headPitch: .5, headRoll: .25, open: .2 }, .6]], { yaw: .2 }); G(s, 6); s.ov.tint = `rgba(120,118,128,${.6 * k})`; s.ov.tunnel = .25 + .3 * ss(0, g, t) + .45 * ss(.1, .55, t - s.at('then')); },
      cam: (t, p) => ({ pos: [.35, 1.15, 2.7 - p * .7], look: [.05, 1.12, .25], fov: 34, fit: 1, roll: Math.sin(t * 1.5) * .05 * (1 + p * 2) }) },

    levelCard({ id: 'card9', world: H9, cut: 'flash', lines: ['HOUR 9', '10 G'], bg: '#ff4b33', fg: '#fff', dur: 1.7, meter: ['GRAVITY', 10, 10, { unit: 'G' }], react: false }),

    { id: 'trees', world: H9, cut: 'cut', say: 'Whole trees snap in half.', pad: .55,
      sfx: s => [['snap', 'crack', .55], [s.at('snap') + .5, 'boom', 1], [s.at('snap') + .5, 'debris', .6]],
      setup(s) { s.tr = s.add(s.makeTree('#74803a', 1, 1.05), .95, 0, -1.3); s.t2 = s.add(s.makeTree('#66733a', 3, 1), -3.3, 0, -3.2); s.top = new s.THREE.Group(); s.tr.add(s.top); s.top.position.y = .85; s.top.add(s.tr.userData.crown); s.tr.userData.crown.position.y = -.85; s.stump = s.tr.userData.trunk; s.stump.scale.y = .52; const l = s.mesh(new s.THREE.CylinderGeometry(.13, .19, .85, 10), '#7a4a2c', { ink: 2.4 }); l.position.y = .42; s.top.add(l); s.sp = s.add(s.debris({ n: 14, speed: 4, size: .07, color: '#c98a52', h: 1 }), .95, 0, -1.3); s.d = s.add(s.dust({ n: 14, r: 1.9, size: .34, color: '#cdbd98' }), -1.1, 0, -1.2); },
      play(s, t) { const a = s.at('snap'), k = clamp((t - a) / .5), q = k * k, pre = ss(0, a, t); s.top.rotation.z = .06 * Math.sin(t * 40) * pre * (1 - k) + q * 1.55; s.top.position.y = .85 - q * .25; s.tr.userData.crown.scale.set((1 + .1 * pre) * (1 - .5 * q), 1 - .2 * pre + .25 * q, 1 + .1 * pre); s.t2.userData.crown.scale.y = .8; s.sp.at(t - a); s.d.at(t - a - .5); s.act(s.host, [[0, 'lie', 'worried', { headPitch: .35 }], [a, 'lie', 'scream', { headPitch: .35 }, .06]], { x: 2.45, z: .75, yaw: -1.25 }); s.hit(a + .5, 1.1); s.meter('GRAVITY', 10, 10, { unit: 'G' }); },
      cam: move({ from: [.3, .8, 6.2], to: [.2, .75, 5.7], look: [.1, 1.45, 0], fov: 44 }) },

    { id: 'flat', world: H9, cut: 'wipe', say: 'Lying flat, people have handled ten Gs in a centrifuge. For about a minute.', spoken: 'Lying flat, people have handled ten gees in a centrifuge. For about a minute.', pad: .2,
      sfx: s => [[.05, 'boom', .8], ['minute', 'ding', .6]],
      setup(s) { s.r = s.add(s.rim({ r: 1.35, n: 22 })); s.d = s.add(s.dust({ n: 16, r: 2.2, size: .3 })); s.k = s.add(s.crack({ r: 3.4, inner: 1.45, arms: 10 })); },
      play(s, t) { const k = ease.out(clamp(t / .15)); s.world.dent(0, 0, 1.4, .42 * k, 0); s.r.at(t + .05); s.d.at(t); s.k.at(t); s.act(s.host, [[0, 'lie', 'strain'], ['for', 'lie', 'smug', { headRoll: .1 }, .3]], { y: .11 - .32 * k, yaw: .5 }); s.host.body.scale.z = .84; s.hit(0, .8, false); s.meter('GRAVITY', 10, 10, { unit: 'G' }); },
      cam: (t, p) => { const a = .2 + p * .5; return { pos: [Math.sin(a) * 2.6, 3.4 - p * .3, Math.cos(a) * 2.6], look: [0, 0, .05], fov: 40, fit: .5, focus: [0, 0, 0] }; } },

    { id: 'hour', world: H9, cut: 'cut', say: "You've got a whole hour.", pad: .7, captions: false,
      sfx: s => [['whole', 'boom', .8], [s.at('hour') + .35, 'sting', .7]],
      play(s, t) { s.world.dent(0, 0, 1.4, .42, 0); s.act(s.host, [[0, 'lie', 'smug'], ['whole', 'lie', 'shocked', {}, .1], [s.at('hour') + .3, 'lie', 'scream', {}, .1]], { y: -.21 }); s.hit('whole', .5, false); s.pop('A WHOLE HOUR.', 'whole', { life: 1.8, y: .95, size: 112, rot: -.02 }); s.meter('GRAVITY', 10, 10, { unit: 'G' }); },
      cam: (t, p, s) => ({ pos: [0, 2.1 - ease.out(clamp((t - s.at('whole')) / .15)) * .75, -.78], look: [0, 0, -.88], fov: 36, fit: 1, focus: [0, 0, 0] }) },

    { id: 'tease', mood: 'awe', cut: 'iris', say: 'So what happens if it switches off instead?', pad: 1.5,
      sfx: s => [['switches', 'pop', 1], ['off', 'wind', 1], [s.at('off') + .5, 'riser', .5]],
      setup(s) { s.rk = Array.from({ length: 12 }, (_, i) => { const a = i * 2.4, r = 1.3 + (i % 5) * .5, x = Math.cos(a) * r, z = Math.abs(x) < 1.1 ? -Math.abs(Math.sin(a) * r) : Math.sin(a) * r; /* never in front of his face */ return { o: s.add(s.makeRock(.09 + (i % 4) * .05, '#8d8178', i), x, 0, z), x, z, v: .35 + (i % 4) * .14 }; }); },
      play(s, t) { const a = s.at('off'), d = Math.max(0, t - a), y = d * d * .55; s.rk.forEach((r, i) => { r.o.position.set(r.x, .05 + d * d * r.v * 1.2, r.z); r.o.rotation.set(d * (i % 3), d, 0); }); s.act(s.host, [[0, 'idle', 'tired', { hipY: .74, lean: .2 }], ['switches', 'idle', 'think'], ['off', 'float', 'shocked', {}, .5], [a + 1.4, 'float', 'scream', {}, .2]], { y, yaw: .2 + d * .25 }); s.meter('GRAVITY', t > a ? 0 : 1, 10, { unit: 'G' }); },
      cam: (t, p, s) => { const d = Math.max(0, t - s.at('off')), y = d * d * .55; return { pos: [.8, .5, 4.6 + d * .35], look: [0, 1.15 + y * .8, 0], fov: 40, fit: .6 }; } },
  ],
};
