// WHAT IF ...?   (saga preset: story + fights)
// Fights follow the rules in engine/fight.js automatically. A choreography that breaks them refuses to load.
import { move, orbit, ease, lerp, clamp, ss, fightShot, dark } from 'what-if';

const RIVAL = { name: 'Rival', build: 'athletic', height: .9, skin: '#e0a680', hair: 'swept', eyes: 'cool', top: 'jacket', topColor: '#7a2f5a', bottomColor: '#2b2f45', extras: [] };

export default {
  preset: 'saga', title: 'What if ...?', world: 'canyon', grade: 'dusk',
  // Speaking parts: shot.voice picks one. No voice = the narrator.
  cast: { rival: { voice: 'am_puck', speed: 1, color: '#ffd45c' } },
  shots: [
    { id: 'hook', mood: 'mystery', amb: 'wind', say: 'What if one punch could change everything?', pad: .6,
      play(s, t) { s.host.pose({ ...s.POSE.stand(t), ...s.FACE.cold, yaw: .1 }, t); },
      cam: move({ from: [.6, .7, 3], to: [.3, 1.1, 2], look: [0, 1.1, 0], fov: 40 }) },
    { id: 'rival', mood: 'mystery', amb: 'wind', noHost: true, voice: 'rival', fx: 'monster', say: 'You should not have come here.', pre: .4, pad: .4, sfx: [[.1, 'lock', .9]],
      setup(s) { s.r = s.cast(dark(RIVAL)); s.r.talking = true; s.au = s.add(s.aura('#ff2f45')); },
      play(s, t) { s.act(s.r, [[0, 'stand', 'cold', { glow: 1 }]], { yaw: .1 }); s.au.on(s.r, .8, t); },
      cam: move({ from: [.5, 1, 3.1], to: [.25, 1.2, 2.3], look: [0, 1.3, 0], fov: 38 }) },
    fightShot({ id: 'fight', amb: 'wind', foe: dark(RIVAL), start: { a: { x: -2.4 }, b: { x: 1.2 } },
      fight(f) {
        f.wait(8).go('a', { x: .2 }, 7).hit('a', 'cross', { outcome: 'block', power: 2 }).hit('a', 'hook', { outcome: 'miss', dodge: 'duck' }).hit('b', 'cross', { power: 2, name: 'hurt' }).wait(6)
          .hit('a', 'kick', { power: 2 }).flurry('a', 5).hit('a', 'spin', { power: 4, name: 'big', launch: { d: 4.5, h: .9, n: 15, end: 'down', crater: true, slide: .8 } }).wait(20); },
      cams: [[0, 'low', { a: -.4, d: 3.1 }], ['hurt+-6', 'side', { a: .25, d: 3.1 }], ['big+-10', 'low', { a: .3, d: 2.7 }], ['big+3', 'track', { w: 'b', d: 4, a: -.3, h: 1.1 }]] }),
  ],
};
