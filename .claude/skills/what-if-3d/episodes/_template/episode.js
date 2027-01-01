// WHAT IF ...?
import { move, orbit, ease, lerp, clamp, ss, levelCard } from 'what-if';

export default {
  title: 'What if ...?', fps: 24, size: [1920, 1080], world: 'meadow', accent: '#ff5a36',
  voice: { name: 'am_michael', speed: 1.1 },
  // The host comes from character.json next to this file.
  shots: [
    { id: 'normal', mood: 'light', say: 'This is a completely normal day.',
      play(s, t) { s.act(s.host, [[0, 'walk', 'happy'], ['normal', 'wave', 'happy']], { x: Math.min(0, -1.2 + t * .8), yaw: t < s.at('normal') ? 1.2 : 0 }); },
      cam: move({ from: [0, 1.2, 5.6], to: [0, 1.3, 4.6] }) },
    { id: 'whatif', say: 'But what if everything changed?', sfx: [['but', 'riser', .8], ['changed', 'boom', .8]],
      play(s, t) { s.act(s.host, [[0, 'idle', 'think'], ['changed', 'scared', 'shocked', {}, .08]]); s.hit('changed'); },
      cam: move({ from: [.2, 1.5, 4.2], to: [.1, 1.6, 2.2], look: [0, 1.5, 0], ease: 'in' }) },
    levelCard({ id: 'title', lines: ['WHAT IF', 'EVERYTHING CHANGED?'], bg: '#ff5a36', dur: 2.3, cut: 'cut' }),
  ],
};
