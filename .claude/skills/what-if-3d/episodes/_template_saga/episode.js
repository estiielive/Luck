// WHAT IF ...?   (saga preset: story + fights + acted voices)     The words and emotions are in script.js
// Fights follow the rules in engine/fight.js automatically. A choreography that breaks them refuses to load.
import { move, ease, clamp, fightShot, dark } from 'what-if';
import lines from './script.js';

const RIVAL = { name: 'Rival', build: 'athletic', height: .9, skin: '#e0a680', hair: 'swept', eyes: 'cool', top: 'jacket', topColor: '#7a2f5a', bottomColor: '#2b2f45', extras: [] };

export default {
  preset: 'saga', title: 'What if ...?', world: 'canyon', grade: 'dusk', lines,
  // cast: { rival: { voice: 'am_puck', color: '#ffd45c', role: 'a proud young man', design: 'A young man ...what he sounds like...', line: 'Two calm sentences he would say.' } },   // a new speaking part
  shots: [
    { id: 'hook', mood: 'mystery', amb: 'wind', pad: .6, feel: [[0, 'suspense'], ['change', 'awe']],   // what the silent host feels while the narrator talks
      play(s, t) { s.host.pose({ ...s.POSE.stand(t), yaw: .1 }, t); },
      cam: move({ from: [.6, .7, 3], to: [.3, 1.1, 2], look: [0, 1.1, 0], fov: 40 }) },
    { id: 'rival', mood: 'mystery', amb: 'wind', noHost: true, fx: 'monster', pre: .4, pad: .4, sfx: [[.1, 'lock', .9]],
      setup(s) { s.r = s.cast(dark(RIVAL), 'kai'); s.au = s.add(s.aura('#ff2f45')); },   // second value = whose voice moves the lips
      play(s, t) { s.r.pose({ ...s.POSE.stand(t), glow: 1, yaw: .1 }, t); s.au.on(s.r, .8, t); },
      cam: move({ from: [.5, 1, 3.1], to: [.25, 1.2, 2.3], look: [0, 1.3, 0], fov: 38 }) },
    { id: 'answer', mood: 'mystery', amb: 'wind', pre: .3, pad: .3,   // the host says 'you' and 'kid' lines by himself
      setup(s) { s.au = s.add(s.aura('#4fd8ff')); },
      play(s, t) { const k = ease.io(clamp((t - s.at('sure')) / .3)); s.host.pose(s.blend({ ...s.POSE.stand(t), yaw: -.15 }, { ...s.POSE.guard(t), yaw: -.15, headYaw: 0 }, k), t); s.au.on(s.host, .3 + k * .7, t); },
      cam: move({ from: [-.6, 1, 2.6], to: [-.3, 1.15, 1.6], look: [0, 1.1, 0], fov: 38 }) },
    fightShot({ id: 'fight', amb: 'wind', foe: dark(RIVAL), start: { a: { x: -2.4 }, b: { x: 1.2 } },
      fight(f) {
        f.wait(8).go('a', { x: .2 }, 7).hit('a', 'cross', { outcome: 'block', power: 2 }).hit('a', 'hook', { outcome: 'miss', dodge: 'duck' }).hit('b', 'cross', { power: 2, name: 'hurt' }).wait(6)
          .hit('a', 'kick', { power: 2 }).flurry('a', 5).hit('a', 'spin', { power: 4, name: 'big', launch: { d: 4.5, h: .9, n: 15, end: 'down', crater: true, slide: .8 } }).wait(20); },
      cams: [[0, 'low', { a: -.4, d: 3.1 }], ['hurt+-6', 'side', { a: .25, d: 3.1 }], ['big+-10', 'low', { a: .3, d: 2.7 }], ['big+3', 'track', { w: 'b', d: 4, a: -.3, h: 1.1 }]] }),
  ],
};
