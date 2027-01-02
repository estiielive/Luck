import { shot, place, register, T, a, w, e, use, F, G, cam, prop3, setFx, on3, still, footY, lerp, VW } from '../stage.js';
import { act, punch, flurry, kick, take, hop, arcY, squash, val } from '../motion.js';
import { sandman, stop, rain, bigEye, lids, meter } from '../cast.js';
register({
  k24: T => { const t = T.t, n = Math.floor(t); shot(2000, [.9, 1.15, 1.2, 1.5, 1][n], { own: 1, yaw: [0, .45, -.5, .25, 0][n] }); place('street', 'rain'); prop3('bus', { x: 2000, z: -1420 }); if (n) { stop(n === 4 ? t - 4 : 1, [.5, .5], 1); if (n === 1) setFx({ cold: 0 }); } rain(1, n ? { hold: 1 } : {}); if (n !== 3) sandman({ x: 2700, y: footY(.42), floor: footY(.42), S: 700 * .42, f: -1, on: 'w' }); else sandman({ x: 2250, f: -1, pose: 'reach' }); act('bix', { x: 1830, y: 905, on: 'w', rot: -1.5, pose: 'lie', face: 'asleep', hold: 1 }); act('hero', { x: 2010, pose: 'tug', f: 1, face: 'strain' }); meter(14 + t); },
  m7: T => { const t = T.t; bigEye({ open: [1, 1, .55, .12][Math.floor(t)], red: [0, 1, .8, .5][Math.floor(t)], wet: [0, .8, .5, 0][Math.floor(t)], clock: 1, shake: 8 }); if (t > 3.5) { shot(2000, 1); place('street', 'day'); lids(.5); } },
});
