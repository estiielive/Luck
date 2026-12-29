// Acting. One emotion name drives the voice, the face, the body and the hands together.
//   say: '{tender} Look at you. {horror} Look what they have done to you.'
// RULE of the saga preset: every line moves through at least TWO different emotions (checked when the episode loads).
import { clamp, lerp, ease, ss } from './toon.js';

// f: face   b: body (added to any pose)   g: what the hands do while speaking   e: energy (breathing, gesture size)   v: direction for the voice
export const EMOTIONS = {
  tender: { v: 'very tender and loving, soft and warm', f: { open: .8, browT: -.45, browY: .15, smile: .5, lid: .3 }, b: { headRoll: .1, headPitch: .06, lean: .04 }, g: 'heart', e: .5 },
  joy: { v: 'bursting with joy, smiling and almost laughing', f: { open: .95, browY: .35, smile: 1, wide: .75, lid: .55, blush: .4 }, b: { headPitch: -.08, headUp: .012 }, g: 'open', e: 1 },
  hope: { v: 'full of fragile hope, voice lifting', f: { open: 1.12, browT: -.5, browY: .4, smile: .35, wet: .6 }, b: { headPitch: -.1, lean: .06 }, g: 'open', e: .7 },
  grief: { v: 'breaking down in grief, crying, voice cracking', f: { open: .6, browT: -1, browY: .2, smile: -.85, tear: .85, wet: 1, quiver: 1, wide: .6 }, b: { headPitch: .16, lean: .08, headUp: -.02 }, g: 'heart', e: .9 },
  sad: { v: 'quiet and deeply sad', f: { open: .7, browT: -.85, browY: .12, smile: -.6, lookY: -.35, wet: .6 }, b: { headPitch: .18, headUp: -.015 }, g: 'low', e: .4 },
  fear: { v: 'frightened, breathing fast, voice shaking', f: { open: 1.3, browT: -.85, browY: .6, smile: -.45, pupil: .6, quiver: .6, sweat: .7 }, b: { lean: -.1, headUp: -.025, headPitch: -.04 }, g: 'guard', e: 1.3 },
  horror: { v: 'horrified, choking on the words', f: { open: 1.4, browT: -.95, browY: .7, smile: -.6, pupil: .5, wet: 1, tear: .5, quiver: .8 }, b: { lean: -.06, headPitch: -.05 }, g: 'reach', e: 1.2 },
  shock: { v: 'stunned, barely able to speak', f: { open: 1.42, browY: .85, smile: -.1, pupil: .55, wide: .35 }, b: { lean: -.12, headPitch: -.06 }, g: 'none', e: .9 },
  anger: { v: 'angry, speaking through clenched teeth', f: { open: .82, browT: .95, browY: -.25, smile: -.6, lid: .35 }, b: { headPitch: .1, lean: .09 }, g: 'fist', e: 1.1 },
  rage: { v: 'exploding with rage, shouting', f: { open: 1, browT: 1.1, browY: -.2, smile: -.4, wide: .9, teeth: 1, pupil: .75 }, b: { headPitch: .06, lean: .16 }, g: 'fist', e: 1.6 },
  cold: { v: 'cold and emotionless, flat', f: { open: .58, browT: .45, browY: -.12, smile: -.3, wide: .4 }, b: { headPitch: .04 }, g: 'none', e: .2 },
  menace: { v: 'low and menacing, a quiet threat', f: { open: .5, browT: .75, browY: -.1, smile: .4, lid: .35, browA: .3 }, b: { headPitch: .17, lean: .1 }, g: 'point', e: .5 },
  silky: { v: 'silky, soothing and fatherly, a little too sweet', f: { open: .7, browY: .2, browA: .35, smile: .6, lid: .35 }, b: { headRoll: .09, headPitch: .05 }, g: 'open', e: .4 },
  proud: { v: 'swelling with pride', f: { open: .72, browY: .2, smile: .75, lid: .4 }, b: { headPitch: -.13, headUp: .02, lean: -.04 }, g: 'open', e: .7 },
  command: { v: 'commanding, sharp and hard, an order', f: { open: .92, browT: .8, browY: -.1, smile: -.3, wide: .7 }, b: { headPitch: -.04, lean: .1 }, g: 'point', e: 1 },
  doubt: { v: 'hesitant and unsure, trailing off', f: { open: .9, browT: -.35, browY: .1, browA: .7, smile: -.35, skew: .5, lookX: .45, lookY: -.2 }, b: { headRoll: -.1, headYaw: .14 }, g: 'neck', e: .5 },
  curious: { v: 'curious and wondering, voice rising', f: { open: 1.15, browY: .35, browA: .5, smile: .2, pupil: 1.15 }, b: { headRoll: .16, lean: .08 }, g: 'open', e: .7 },
  awe: { v: 'breathless with wonder, almost a whisper', f: { open: 1.3, browT: -.25, browY: .6, smile: .3, wet: .8, pupil: 1.3 }, b: { headPitch: -.2, headUp: .015 }, g: 'none', e: .6 },
  pain: { v: 'in physical pain, straining to get the words out', f: { open: .35, browT: -.5, browY: -.05, smile: -.3, wide: .8, teeth: 1, sweat: .8, lid: .6 }, b: { lean: .16, headPitch: .12, headRoll: -.08 }, g: 'gut', e: 1.4 },
  weary: { v: 'exhausted and weary, a heavy sigh', f: { open: .48, browT: -.4, smile: -.25, lookY: -.2 }, b: { headPitch: .15, headUp: -.025, lean: .06 }, g: 'low', e: .5 },
  resolve: { v: 'determined, steady and strong', f: { open: .85, browT: .6, browY: -.08, smile: -.12, lid: .2 }, b: { headPitch: .03, lean: .05 }, g: 'fist', e: .8 },
  plead: { v: 'pleading desperately, begging', f: { open: 1.15, browT: -1, browY: .45, smile: -.35, wet: 1, wide: .65, quiver: .5 }, b: { lean: .15, headPitch: -.08 }, g: 'reach', e: 1.1 },
  playful: { v: 'playful and teasing, with a grin', f: { open: .85, browY: .25, browA: .7, smile: .85, skew: .6, wide: .65, lid: .35 }, b: { headRoll: .14, headPitch: -.04 }, g: 'open', e: .9 },
  mock: { v: 'mocking and amused, sneering', f: { open: .6, browA: .9, browT: .2, smile: .6, skew: .9, lid: .3 }, b: { headRoll: -.12, headPitch: -.1 }, g: 'open', e: .7 },
  guilt: { v: 'ashamed and guilty, voice small', f: { open: .6, browT: -.8, browY: .1, smile: -.5, lookY: -.6, lookX: -.3, wet: .7 }, b: { headPitch: .26, headYaw: -.14, headUp: -.02 }, g: 'neck', e: .5 },
  relief: { v: 'flooded with relief, breathing out', f: { open: .5, browT: -.55, browY: .15, smile: .65, wet: .8, tear: .4, lid: .4 }, b: { headPitch: -.05, headUp: -.012 }, g: 'heart', e: .7 },
  hollow: { v: 'empty and numb, in shock, barely audible', f: { open: 1.2, browT: -.6, browY: .3, smile: -.35, wide: .35, pupil: .8, wet: .5 }, b: { headPitch: .08, headUp: -.02 }, g: 'none', e: .25 },
  suspense: { v: 'hushed and suspenseful, close and slow', f: { open: .8, browT: .25, browY: .05, smile: -.2, lookX: .3 }, b: { lean: .06 }, g: 'none', e: .6 },
  epic: { v: 'powerful, epic and intense', f: { open: .95, browT: .7, smile: -.2 }, b: { lean: .06 }, g: 'fist', e: 1.1 },
  ache: { v: 'aching with longing, bittersweet', f: { open: .75, browT: -.7, browY: .2, smile: .12, wet: .9, lookY: -.1 }, b: { headPitch: .07, headRoll: .08 }, g: 'heart', e: .5 },
};
export const parse = say => { // '{a} words {b} words' -> plain text plus beats [{ emo, from: first word, to: after last word, text }]
  if (!say || !say.includes('{')) return { say, beats: null }; const beats = []; let n = 0; const re = /\{(\w+)\}([^{]*)/g; let m; while ((m = re.exec(say))) { const text = m[2].trim().replace(/\s+/g, ' '), k = text ? text.split(' ').length : 0; if (!EMOTIONS[m[1]]) throw new Error(`Unknown emotion "${m[1]}". Available: ${Object.keys(EMOTIONS).join(', ')}`); beats.push({ emo: m[1], from: n, to: n + k, text }); n += k; } return { say: beats.map(b => b.text).join(' '), beats };
};
export const checkLine = (id, beats) => { if (!beats || new Set(beats.map(b => b.emo)).size < 2) throw new Error(`Shot "${id}": every line needs at least two different emotions, like '{hope} There you are. {grief} You grew up.'`); };

// Where the hands go while someone talks (same space as poses). Two frames each: the hand arrives, then keeps living.
const HANDS = {
  none: null, low: { rhx: .16, rhy: -.46, rhz: .22, rcurl: .2, rroll: .6 }, open: { rhx: .2, rhy: -.2, rhz: .42, rcurl: .05, rroll: 1.2, rey: -1, lhx: .18, lhy: -.32, lhz: .32, lcurl: .1, lroll: 1.1, ley: -1 },
  heart: { rhx: -.2, rhy: -.13, rhz: .2, rcurl: .12, rex: .9, rey: -.7, rez: .1 }, fist: { rhx: .06, rhy: -.08, rhz: .36, rcurl: 1, rey: -1, lcurl: 1 }, point: { rhx: .06, rhy: -.02, rhz: .52, rcurl: 1, rpoint: 1, rey: -1 },
  reach: { rhx: .02, rhy: 0, rhz: .56, rcurl: .05, rroll: 1, rey: -1, lhx: .1, lhy: -.28, lhz: .36, lcurl: .1, lroll: 1, ley: -1 }, guard: { rhx: -.06, rhy: -.02, rhz: .3, rcurl: .4, rey: -1, lhx: -.08, lhy: -.08, lhz: .32, lcurl: .4, ley: -1 },
  neck: { rhx: -.06, rhy: .2, rhz: -.02, rcurl: .3, rex: 1, rey: 0, rez: -.2 }, gut: { rhx: -.26, rhy: -.4, rhz: .2, rcurl: .35, rex: 1, rey: 0, rez: 0 },
};
const NOT = new Set(['mouth', 'glow', 'dead', 'dizzy']);
// Lay an emotion timeline over a pose: moods = [[time, emotion, strength], ...]
export function feel(p, moods, t, talking = 0, hands = true) {
  let i = -1; while (i < moods.length - 1 && moods[i + 1][0] <= t + 1e-4) i++; if (i < 0) return p;
  const M = j => { const [a, n, k = 1] = moods[j], E = EMOTIONS[n]; if (!E) throw new Error(`Unknown emotion "${n}"`); return { a, E, k }; };
  const A = i > 0 ? M(i - 1) : null, B = M(i), u = A ? ease.io(clamp((t - B.a) / .34)) : 1, q = { ...p }, val = (S, k, d) => S ? lerp(d, S.E.f[k] ?? d0(k, p), S.k) : d;
  const keys = new Set([...Object.keys(B.E.f), ...(A ? Object.keys(A.E.f) : []), 'open', 'browT', 'browY', 'smile', 'lookX', 'lookY', 'wide', 'lid', 'browA', 'skew', 'teeth']); for (const k of keys) if (!NOT.has(k)) q[k] = lerp(val(A || B, k, p[k] ?? 0), val(B, k, p[k] ?? 0), u);
  // the change itself is acted: eyes close for a moment, then open past the new expression
  if (A) { const c = (t - B.a) / .34; if (c > 0 && c < 1) { q.open *= 1 - .75 * Math.exp(-(((c - .3) / .16) ** 2)); } else if (c < 2.2) q.open *= 1 + .07 * Math.exp(-(c - 1) * 3); }
  for (const k of ['headRoll', 'headPitch', 'headYaw', 'lean', 'headUp']) q[k] = (p[k] || 0) + lerp((A || B).E.b[k] || 0, B.E.b[k] || 0, u) * B.k;
  if (hands && p.handW < .5) { const idle = s => p[s + 'hy'] < -.44 && Math.abs(p[s + 'hz']) < .2, G = S => S && HANDS[S.E.g]; const w = ss(0, .45, talking); for (const s of ['r', 'l']) if (idle(s)) for (const e of ['hx', 'hy', 'hz', 'curl', 'point', 'roll', 'ex', 'ey', 'ez']) { const k = s + e, b = p[k], x = G(A || B)?.[k] ?? b, y = G(B)?.[k] ?? b, v = lerp(x, y, ease.back(clamp((t - B.a) / .42)) * (A ? 1 : 1)); q[k] = lerp(b, v, w); } }
  q.energy = lerp((A || B).E.e, B.E.e, u); return q;
}
const D = { open: 1, wide: .5, pupil: 1 }, d0 = (k) => D[k] ?? 0;

// Mouth shapes from spelling: rough, but the lips now match the words
const SHAPE = { a: [1, .55], e: [.7, .8], i: [.55, .85], o: [.95, .12], u: [.6, .02], y: [.5, .7], w: [.35, 0], m: [0, .4], b: [0, .45], p: [0, .45], f: [.18, .55], v: [.18, .55], l: [.5, .5], r: [.42, .25], s: [.22, .75], t: [.3, .65], d: [.35, .6], n: [.3, .6], h: [.6, .5], g: [.5, .5], k: [.45, .55], c: [.4, .5] };
export function lips(words, t) { for (const w of words) if (t >= w.s && t < w.e) { const L = w.w.toLowerCase().replace(/[^a-z]/g, ''); if (!L) return null; const u = (t - w.s) / Math.max(.06, w.e - w.s) * L.length, i = Math.min(L.length - 1, u | 0), a = SHAPE[L[i]] || [.4, .5], b = SHAPE[L[i + 1]] || [.2, .5], k = ss(.35, 1, u - i); return [lerp(a[0], b[0], k), lerp(a[1], b[1], k)]; } return null; }

// Life that never stops: breathing, weight shifts, blinks and eye darts. Different for every character, the same on every render.
const h1 = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export function blinkAt(t, seed) { let T = -h1(seed) * 3, i = 0; while (T < t + .3 && i < 500) { const d = t - T, two = h1(seed + i * 3.7) > .78; for (const o of two ? [0, .24] : [0]) { const q = d - o; if (q >= 0 && q < .19) return q < .05 ? 1 - q / .05 : q < .09 ? 0 : (q - .09) / .1; } T += 1.5 + h1(seed + i * 1.3) * 3.1; i++; } return 1; }
export function live(p, t, seed, energy = .5, quiet = 0) {
  const k = 1 - quiet, r = .24 + energy * .34, br = Math.sin(t * r * 6.283 + seed), q = { ...p }; q.br = (q.br || 0) + (.02 + .018 * energy) * br * k; q.headUp = (p.headUp || 0) + .004 * br * energy * k; if (p.handW < .5) { q.lhy += .007 * br * k; q.rhy += .007 * br * k; }
  const still = Math.abs(p.pitch) < .2 && p.hipY > .7 && p.y < .02 ? k : 0, s1 = Math.sin(t * .62 + seed * 2) + .4 * Math.sin(t * 1.33 + seed); q.hipX += .013 * s1 * still; q.side -= .016 * s1 * still; q.twist += .02 * Math.sin(t * .47 + seed * 3) * still; q.hipY -= .003 * Math.abs(s1) * still;
  q.headYaw += (.035 * Math.sin(t * .9 + seed) + .02 * Math.sin(t * 2.1 + seed * 5)) * k; q.headPitch += .018 * Math.sin(t * 1.2 + seed * 4) * k; q.headRoll += .02 * Math.sin(t * .7 + seed * 7) * k;
  if (p.open > .14) { const n = Math.floor(t * 1.15 + h1(seed) * 5), a = h1(n + seed * 9), b = h1(n + 1 + seed * 9), f = ss(.0, .09, (t * 1.15 + h1(seed) * 5) % 1), amp = .16 + energy * .1; q.lookX += lerp(h1(n - 1 + seed * 9) - .5, a - .5, f) * 2 * amp * k; q.lookY += (lerp(h1(n + 40 + seed), h1(n + 41 + seed), f) - .5) * amp * k; const bl = blinkAt(t, seed); if (p.open < 1.35) q.open = Math.max(.05, p.open * bl); }
  return q;
}
