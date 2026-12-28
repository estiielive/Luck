// Ready-made shots.
import { ease, clamp, lerp } from './toon.js';
// A lettered block falls out of the sky and slams into the ground. The chapter marker of the style.
export function levelCard({ id, lines, say, bg = '#ffd23f', accent, world, dur, cut = 'wipe', tilt = -.06, react = true, meter, ...rest }) {
  return { id, say, world, dur: dur ?? (say ? undefined : 1.7), pre: .5, pad: .45, cut, sfx: [[.02, 'fall', .5], [.34, 'boom', 1]], captions: false, ...rest,
    setup(s) { s.blk = s.add(s.block(lines, { w: 3.3, h: 1.65, d: .8, bg, accent }), -.55, 0, 0, .16); s.d = s.add(s.dust({ n: 20, r: 3.1, size: .3, up: .12, life: .8 }), -.55, 0, .1); s.b = s.add(s.debris({ n: 16, speed: 4.4, size: .1, spread: 1.7 }), -.55, 0, .55); s.k = s.add(s.crack({ r: 3.2 }), -.55, 0, .3); s.w = s.add(s.shockwave({ r: 6 }), -.55, 0, 0); },
    play(s, t) { const a = .34, k = clamp(t / a), d = t - a; s.blk.position.y = lerp(9, -.02, k * k); s.blk.rotation.z = d < 0 ? .25 * (1 - k) : tilt * ease.back(clamp(d / .2)); for (const f of [s.d, s.b, s.k, s.w]) f.at(d); s.hit(a, 1.5);
      if (s.host) { s.host.group.visible = react; if (react) s.act(s.host, [[0, 'idle', 'neutral', { lookY: .6, headPitch: -.3 }], [a, 'scared', 'shocked', { y: d > 0 ? Math.max(0, d * 3.2 - d * d * 9.8) : 0 }, .06], [a + .85, 'idle', 'worried', {}, .3]], { x: 1.95, z: .35, yaw: -.55 }); }
      if (meter) s.meter(...meter); },
    cam: (t, p, s) => s.portrait ? { pos: [.4, 1, 11 - p * .5], look: [-.1, 1.5, 0], fov: 44 } : { pos: [.7, .9, 6.4 - p * .5], look: [.1, 1.15, 0], fov: 38 } };
}
