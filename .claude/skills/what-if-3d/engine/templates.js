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
import { Fight, cuts, RULES } from './fight.js';
import { aura, embers } from './fxsaga.js';
// How the lens shows a person: same body and hair, drained to shadow, burning eyes, headband hidden.
export const dark = (c, o = {}) => ({ ...c, skin: '#5e4668', hairColor: '#1a1424', facialHair: c.facialHair, eyeColor: '#120e18', topColor: '#2c2340', underColor: '#2c2340', bottomColor: '#221b32', shoeColor: '#352b48', soleColor: '#17131f', extras: [...(c.extras || []).filter(e => e !== 'headband'), ...(o.add || [])], extraColor: '#8c1022', glowColor: '#ff2a3a', rimColor: '#c81e3c', chestText: '' });
// A complete fight as one shot. Everything obeys RULES in fight.js: 1-3 frame strikes, frozen big hits, impact frames.
//  fight(f)  the choreography            cams  [[frame|'mark+n', 'side|low|over|face|top|track', {...}], ...]
//  during(s, t)  extra action            colors [yours, theirs]   glow {b:1}   auras [k, k]
export function fightShot({ foe, you, start = {}, colors = ['#4fd8ff', '#ff2f45'], face, fight, cams, glow = { b: 1 }, auras = [.75, .75], during, prepare, tail = 8, seed = 3, talkUntil, ...rest }) {
  const mk = (ha = 1, hb = 1) => { const f = new Fight({ a: start.a, b: start.b, face, colorA: colors[0], colorB: colors[1], heightA: ha, heightB: hb, seed }); fight(f); const bad = f.check(); if (bad.length) throw new Error(`${rest.id}: ${bad.join('; ')}`); return f; }, proto = mk();
  return { captions: true, mood: 'fight', dur: proto.dur(tail), host: { rimColor: colors[0], ...you }, sfx: s => [...s.f.sfx(), ...(rest.moreSfx?.(s.f) || [])], ...rest, fight, cams, start, proto,
    setup(s) { s.foe = s.cast(foe); s.f = mk(s.host.cfg.height, s.foe.cfg.height).setup(s, s.host, s.foe); s.f.glow = glow; s.au = s.add(aura(colors[0])); s.bu = s.add(aura(colors[1])); prepare?.(s); },
    play(s, t) { const q = s.f.play(s, t), a = typeof auras === 'function' ? auras(q.f, s) : auras; const up = r => clamp(1 - Math.abs(r.last.pitch) * 1.6); s.au.on(s.host, a[0] * up(s.host), s.ft); s.bu.on(s.foe, a[1] * up(s.foe), s.ft); during?.(s, t, q.f); },
    cam: cuts(s => s.f, cams) };
}
