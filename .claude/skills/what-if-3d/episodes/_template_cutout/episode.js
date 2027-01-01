// WHAT IF ...?   (cutout preset: flat inked puppets in a painted world, filmed by a real camera)
// Words and emotions: script.js. People: people.js. Rules of the style: docs/cutout.md. A finished example: ../one-day-ahead
import lines from './script.js'; import people from './people.js';
const at = (r, x, z, yaw = 0) => (r.x = x, r.z = z, r.yaw = yaw, r);

export default {
  preset: 'cutout', title: 'What if ...?', people, lines,
  shots: [
    // HOOK: something impossible in the first two seconds. No music, so the sounds can be heard.
    { id: 'hook', set: 'square', amb: 'quiet', mood: 'none', pre: .3, pad: .7,
      setup: s => { for (const [n, x, z] of [['gus', 1.5, -1.3], ['olive', -1.7, -1.5], ['pip', .85, -.9]]) s[n] = at(s.cast(n), x, z); },
      cam: [[0, 'cow', 'host', { fx: -.1, az: .1, push: .14 }], ['why', 'ws', [0, .95, -.6, .4], { az: -.2, move: 'whip', push: .06 }], ['you#2+.3', 'cu', 'host', { az: .25, move: 'snap' }]],   // [when, size, who, { moves }]; you#2 = the second 'you' in the line
      play: s => { s.act(s.host, [[0, 'idle', 'neutral'], ['why', 'idle', 'worried', { lookX: .8, headYaw: .3 }], ['you#2+.25', 'idle', 'shocked', {}, .14]]);   // [when, pose, face, overrides, blend seconds]
        for (const n of ['gus', 'olive', 'pip']) s.act(s[n], [[0, 'idle', 'neutral'], ['why-.1', 'arms_crossed', 'angry', { lookX: s[n].x > 0 ? -.7 : .7 }, .14]]); },
      sfx: [['quiet', 'plonk', .5], ['why', 'pop', .7], ['you#2+.3', 'ta', .6]] },          // [when, sound, loudness]
    // THE QUESTION
    { id: 'title', set: { kind: 'wall', time: 'dawn' }, amb: 'quiet', mood: 'sneak', pad: .5,
      cam: [[0, 'fs', 'host', { fx: -.12, az: -.2, truck: .12, push: .08 }], ['stopped-.1', 'cu', 'host', { az: .2, move: 'snap', push: .06 }]],
      play: s => s.act(s.host, [[0, 'think', 'think'], ['stopped', 'idle', 'worried', { lookY: .5 }]]), sfx: [['stopped', 'ding', .5]] },
    // THE WORLD: bright, busy, one joke per picture
    { id: 'town', set: 'square', cut: 'whip', amb: 'town', mood: 'town', pad: .35,
      setup: s => { s.gus = at(s.cast('gus'), 2.4, -3, -.4); s.leaf = s.put(s.branch(5, 34), { x: -3.6, y: 4.3, z: 2.6, r: 1.8 }); s.kitty = s.put((p, c) => s.cat(s.t)(p, c), { x: 1.5, z: .35, r: .7 }); },   // leaves in front of the lens give depth
      cam: [[0, 'ews', [0, 1.7, -3.5, .42], { el: .2, az: -.3, push: .3 }], ['happens', 'fs', 'host', { follow: 1, az: .28, truck: .1 }]],
      play: s => { s.walk(s.host, [[0, -4.5, -.4], [s.dur, .4, 0]], { face: 'happy' }); s.act(s.gus, [[0, 'wave', 'happy']]); }, sfx: [['happens', 'step', .3], ['happens+.45', 'step2', .3], ['best', 'meow', .5]] },
    { id: 'friend', set: 'square', amb: 'town', pad: .35, setup: s => { at(s.host, -.62, .2, .7); s.olive = at(s.cast('olive', 'granny'), .62, -.1, -.6); },   // 'granny' = whose voice moves the lips
      cam: [[0, 'mcu', 'olive', { fx: .16, az: -.3, push: .07 }], ['ghost', 'mcu', 'host', { fx: -.14, az: .3, move: 'whip', push: .06 }]],
      play: s => { s.act(s.olive, [[0, 'wave', 'happy'], ['you', 'explain', 'happy']]); s.act(s.host, [[0, 'idle', 'happy'], ['ghost', 'idle', 'worried', { lookX: .6 }]]); }, sfx: [[0, 'bell', .4], ['ghost+.1', 'button', .8]] },
    // THE TURN: the music stops, the camera slows down
    { id: 'turn', set: [[0, { kind: 'square', time: 'dusk' }], ['out', { kind: 'square', time: 'night' }]], amb: 'evening', mood: 'dread', pad: .9, hush: [['out', 1]],   // two sets inside one shot; hush = everything goes silent
      cam: [[0, 'ws', 'host', { az: .15, el: .08, push: .1 }], ['all', 'ms', 'host', { push: .12 }]],
      play: s => s.act(s.host, [[0, 'idle', 'neutral'], ['out+.1', 'scared', 'shocked', {}, .16]]), sfx: [['out', 'powerdown', .9]] },
    // THE LAST PICTURE asks a new question
    { id: 'end', set: { kind: 'square', time: 'night' }, amb: 'night', mood: 'end', pre: .4, pad: 1.6,
      cam: [[0, 'ms', 'host', { push: .08 }], ['sky-.1', 'ews', [0, 1.2, -1, .4], { el: .75, move: 'ease', time: 1, push: -.1 }]],
      play: s => s.act(s.host, [[0, 'idle', 'worried'], ['sky-.3', 'idle', 'shocked', { headPitch: -.5, lookY: 1 }, .4]]), sfx: [['sky', 'boom2', .7]] },
  ],
};
