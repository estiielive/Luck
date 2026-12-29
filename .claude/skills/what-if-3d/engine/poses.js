// Poses are flat number objects, so any two can be blended.
// Hands are relative to the shoulder in chest space (x+ = outward from the body, y+ = up, z+ = forward).
// Set handW:1 to give hands in body space instead (hands on the floor, on a bar, ...).
import { clamp, lerp, wob } from './toon.js';

export const REST = {
  x: 0, y: 0, z: 0, by: 0, bz: 0, yaw: 0, pitch: 0, roll: 0, sx: 1, sy: 1,
  hipX: 0, hipY: .84, hipZ: 0, hipPitch: 0, lean: 0, side: 0, twist: 0,
  headYaw: 0, headPitch: 0, headRoll: 0, headUp: 0,
  lhx: .1, lhy: -.6, lhz: .06, rhx: .1, rhy: -.6, rhz: .06, handW: 0,
  lex: .5, ley: -.2, lez: -1, rex: .5, rey: -.2, rez: -1,
  lcurl: .35, rcurl: .35, lpoint: 0, rpoint: 0, lroll: 0, rroll: 0,
  lfx: .13, lfy: 0, lfz: 0, lfp: 0, rfx: .13, rfy: 0, rfz: 0, rfp: 0, toe: .22,
  knee: .15,
  // face
  open: 1, lookX: 0, lookY: 0, browT: 0, browY: 0, mouth: .12, wide: .5, smile: .25, teeth: 0, sweat: 0, blush: 0, dizzy: 0, dead: 0, tear: 0, glow: 0,
  aimL: 0, aimR: 0, aimLF: 0, aimRF: 0, fistL: 1, fistR: 1, footL: 1, footR: 1,
  lid: 0, browA: 0, skew: 0, pupil: 1, wet: 0, quiver: 0, br: 0, energy: .5,
};
const P = o => ({ ...REST, ...o });

export const FACES = {
  neutral: {}, happy: { smile: .9, wide: .75, browY: .2, mouth: .3 }, smug: { open: .6, smile: .7, browT: .25, lookX: .5 },
  worried: { browT: -.7, browY: .25, smile: -.6, mouth: .12, sweat: 1 },
  shocked: { open: 1.35, browY: .7, mouth: .95, wide: .4, smile: 0 },
  scream: { open: 1.4, browT: -.6, browY: .5, mouth: 1, wide: .8, teeth: 1, smile: -.1, sweat: 1 },
  strain: { open: .55, browT: .9, browY: -.2, mouth: .45, wide: .9, teeth: 1, smile: -.3, sweat: 1, blush: 1 },
  angry: { open: .8, browT: 1, browY: -.2, mouth: .1, smile: -.7 }, tired: { open: .4, browT: -.35, smile: -.4 },
  think: { lookX: .5, lookY: .6, browT: .2, browY: .2, smile: -.2, wide: .3 }, out: { dead: 1, mouth: .4, smile: -.2 }, sad: { browT: -.9, browY: .15, open: .75, smile: -.8, mouth: .08, lookY: -.3 }, cry: { browT: -1, browY: .2, open: .6, smile: -.8, mouth: .3, wide: .7, tear: 1 }, gentle: { browT: -.45, browY: .15, open: .8, smile: .5, mouth: .12, tear: .6 }, cold: { open: .55, browT: .55, browY: -.15, smile: -.35, mouth: .06, wide: .4 }, rage: { open: 1, browT: 1, browY: -.2, mouth: .85, wide: .9, teeth: 1, smile: -.3 }, hollow: { open: 1.25, browT: -.6, browY: .35, smile: -.35, mouth: .22, wide: .35 },
  dizzy: { dizzy: 1, mouth: .4, wide: .6, smile: -.4 },
};

export const POSES = {
  idle: t => P({ hipY: .84 + wob(t * .9) * .006, lhy: -.6 + wob(t) * .01, rhy: -.6 + wob(t, 2) * .01, headYaw: wob(t * .4, 3) * .08, lean: .02 }),
  arms_crossed: t => P({ lhx: -.3, lhy: -.22, lhz: .3, rhx: -.3, rhy: -.27, rhz: .27, lez: -.1, rez: -.1, lex: 1, rex: 1, lcurl: .7, rcurl: .7, lfx: .19, rfx: .19, headPitch: -.05 }),
  hips: t => P({ lhx: .1, lhy: -.4, lhz: .03, rhx: .1, rhy: -.4, rhz: .03, lex: 1, rex: 1, lez: -.4, rez: -.4, lcurl: .8, rcurl: .8, lfx: .2, rfx: .2, lean: -.05 }),
  shrug: t => P({ lhx: .38, lhy: -.12, lhz: .3, rhx: .38, rhy: -.12, rhz: .3, ley: -1, rey: -1, lcurl: 0, rcurl: 0, lroll: 1.4, rroll: 1.4, headRoll: .16, headUp: -.02 }),
  point: t => P({ rhx: .15, rhy: .02, rhz: .62, rpoint: 1, rcurl: 1, lhx: .1, lhy: -.4, lhz: .03, lex: 1, twist: -.15, lfz: .1 }),
  point_up: t => P({ rhx: .12, rhy: .5, rhz: .22, rpoint: 1, rcurl: 1, lhx: .1, lhy: -.4, lhz: .03, lex: 1, headPitch: -.25 }),
  explain: t => P({ rhx: .16 + wob(t * 1.6) * .1, rhy: -.18 + wob(t * 2.2, 1) * .1, rhz: .4, rroll: .8, rcurl: .1, lhx: .12 + wob(t * 1.3, 4) * .07, lhy: -.3 + wob(t * 1.8, 5) * .08, lhz: .36, lroll: .8, lcurl: .1, ley: -1, rey: -1, headYaw: wob(t * .8, 2) * .15, headPitch: wob(t * 1.4) * .05, twist: wob(t * .7) * .08 }),
  wave: t => P({ rhx: .28 + Math.sin(t * 11) * .11, rhy: .42, rhz: .1, rex: 1, rey: -.5, rez: 0, rcurl: 0, headRoll: .08 }),
  cheer: t => P({ lhx: .2, lhy: .55, lhz: .06, rhx: .2, rhy: .55, rhz: .06, lcurl: 1, rcurl: 1, lex: 1, rex: 1, y: Math.abs(Math.sin(t * 6)) * .16, headPitch: -.15 }),
  flex: t => P({ lhx: .26, lhy: .26, lhz: .08, rhx: .26, rhy: .26, rhz: .08, lcurl: 1, rcurl: 1, lex: 1, ley: .1, lez: 0, rex: 1, rey: .1, rez: 0, lfx: .24, rfx: .24, hipY: .82, headPitch: -.06 }),
  think: t => P({ rhx: -.18, rhy: .02, rhz: .34, rcurl: .9, rex: .4, rey: -1, rez: .1, lhx: -.24, lhy: -.26, lhz: .28, lex: 1, lez: 0, headRoll: .1, headPitch: -.05 }),
  facepalm: t => P({ rhx: -.18, rhy: .26, rhz: .36, rcurl: .1, rex: .6, rey: -1, rez: .2, headPitch: .3, lean: .08 }),
  scared: t => P({ lhx: -.02, lhy: .16, lhz: .3, rhx: -.02, rhy: .16, rhz: .3, lcurl: .15, rcurl: .15, ley: -1, rey: -1, lex: .5, rex: .5, hipY: .76, hipZ: -.1, lean: -.1, lfx: .1, rfx: .1, x: Math.sin(t * 40) * .008 }),
  walk: (t, k = 1) => {
    const a = t * 6.2 * k, s = Math.sin(a), c = Math.cos(a), lift = v => Math.max(0, v);
    return P({ lfz: s * .3, lfy: lift(c) * .14, lfp: lift(c) * .5 - lift(s) * .3, rfz: -s * .3, rfy: lift(-c) * .14, rfp: lift(-c) * .5 - lift(-s) * .3, hipY: .81 + Math.abs(c) * .03,
      lhz: -s * .34 + .06, rhz: s * .34 + .06, lhy: -.54, rhy: -.54, lhx: .08, rhx: .08, twist: -s * .13, lean: .07, headYaw: s * .04, side: c * .025, toe: .08 });
  },
  run: (t, k = 1) => {
    const a = t * 11 * k, s = Math.sin(a), c = Math.cos(a), lift = v => Math.max(0, v);
    return P({ lfz: s * .48, lfy: .06 + lift(c) * .42, lfp: lift(c) * 1.1, rfz: -s * .48, rfy: .06 + lift(-c) * .42, rfp: lift(-c) * 1.1, hipY: .78 + Math.abs(s) * .07,
      lhz: -s * .36 + .14, lhy: -.3 - s * .16, rhz: s * .36 + .14, rhy: -.3 + s * .16, lcurl: 1, rcurl: 1, twist: -s * .26, lean: .3, headPitch: -.22, toe: 0 });
  },
  trudge: (t, k = 1) => { // walking under a heavy load
    const a = t * 2.6 * k, s = Math.sin(a), c = Math.cos(a), lift = v => Math.max(0, v);
    return P({ lfz: s * .22, lfy: lift(c) * .05, rfz: -s * .22, rfy: lift(-c) * .05, hipY: .62 + Math.abs(c) * .03, hipZ: -.1, lean: .55, headPitch: -.1 + s * .05, lhx: .06, lhy: -.6, lhz: .02 + s * .08, rhx: .06, rhy: -.6, rhz: .02 - s * .08, side: c * .07, lfx: .19, rfx: .19, x: Math.sin(t * 34) * .004 });
  },
  crouch: t => P({ hipY: .48, hipZ: -.16, lean: .6, headPitch: -.4, lhx: .15, lhy: -.36, lhz: -.3, rhx: .15, rhy: -.36, rhz: -.3, lfx: .18, rfx: .18 }),
  jump: t => P({ hipY: .86, lfy: -.02, lfz: -.05, lfp: .8, rfy: .14, rfz: .12, rfp: .4, lhx: .26, lhy: .42, rhx: .26, rhy: .42, lcurl: .1, rcurl: .1, lex: 1, rex: 1, headPitch: -.2, lean: -.05 }),
  fall: t => P({ hipY: .8, lfx: .3, rfx: .26, lfy: .18, rfy: .28, lfz: .1 + Math.sin(t * 13) * .14, rfz: .1 - Math.sin(t * 13) * .14, lhx: .42, lhy: .3 + Math.sin(t * 15) * .14, rhx: .42, rhy: .3 - Math.sin(t * 15) * .14, lcurl: 0, rcurl: 0, lex: 1, rex: 1, lean: -.15 }),
  strain: t => P({ hipY: .58 + Math.sin(t * 37) * .004, hipZ: -.12, lean: .42, headPitch: .02, lhx: .16, lhy: -.52, lhz: .16, rhx: .16, rhy: -.52, rhz: .16, lcurl: 1, rcurl: 1, lfx: .24, rfx: .24, x: Math.sin(t * 41) * .006 }),
  hold_up: t => P({ hipY: .68 + Math.sin(t * 33) * .005, lhx: .06, lhy: .5, lhz: .04, rhx: .06, rhy: .5, rhz: .04, lcurl: .1, rcurl: .1, lex: 1, rex: 1, lez: .2, rez: .2, lfx: .24, rfx: .24, headPitch: -.12 }),
  kneel: t => P({ hipY: .46, hipZ: -.04, lean: .35, lfz: .28, lfx: .16, rfz: -.36, rfy: .05, rfp: 1.1, rfx: .14, lhx: .02, lhy: -.36, lhz: .3, rhx: .1, rhy: -.6, rhz: .2, headPitch: .15 }),
  hands_knees: t => P({ hipY: .43, hipZ: -.3, lean: 1.32, handW: 1, lhx: .24, lhy: .06, lhz: .32, rhx: .24, rhy: .06, rhz: .32, lcurl: .1, rcurl: .1, lex: 1, ley: .1, lez: -.2, rex: 1, rey: .1, rez: -.2, lfz: -.72, rfz: -.72, lfy: .06, rfy: .06, lfp: 1.3, rfp: 1.3, headPitch: -.75 + Math.sin(t * 3) * .05 }),
  sit: t => P({ hipY: .5, hipZ: 0, lfz: .42, rfz: .42, lhx: -.02, lhy: -.38, lhz: .36, rhx: -.02, rhy: -.38, rhz: .36, lean: .06, lfx: .15, rfx: .15 }),
  sit_ground: t => P({ hipY: .14, lean: .12, lfz: .66, rfz: .66, lfx: .24, rfx: .2, lfp: -.9, rfp: -.9, lhx: .12, lhy: -.42, lhz: -.16, rhx: .12, rhy: -.42, rhz: -.16, lcurl: .1, rcurl: .1 }),
  // flat on the back, head toward -z
  lie: t => P({ pitch: -Math.PI / 2, by: .16, bz: .8, hipY: .84, lhx: .34, lhy: -.38, lhz: -.05, rhx: .34, rhy: -.38, rhz: -.05, lex: 1, rex: 1, lez: -.1, rez: -.1, lfx: .24, rfx: .24, lfp: .7, rfp: .7, lcurl: .1, rcurl: .1 }),
  lie_front: t => P({ pitch: Math.PI / 2, by: .16, bz: -.8, hipY: .84, lhx: .3, lhy: .22, lhz: .02, rhx: .3, rhy: .22, rhz: .02, lex: 1, rex: 1, lez: -.1, rez: -.1, lfx: .22, rfx: .22, lfp: .9, rfp: .9, headPitch: -.35, lcurl: .1, rcurl: .1 }),
  hold_baby: t => P({ lhx: -.16, lhy: -.22, lhz: .34, rhx: -.12, rhy: -.3, rhz: .34, ley: -1, rey: -1, lex: .7, rex: .7, lcurl: .1, rcurl: .1, headPitch: .38, lean: .06, side: Math.sin(t * 1.4) * .04 }),
  slump: t => P({ hipY: .43, hipZ: -.02, lean: .5 + Math.sin(t * 2.4) * .02, headPitch: .35, lfz: -.12, lfx: .16, lfp: 1.3, lfy: .05, rfz: -.12, rfx: .16, rfp: 1.3, rfy: .05, lhx: .06, lhy: -.6, lhz: .12, rhx: .06, rhy: -.6, rhz: .12, lcurl: .15, rcurl: .15 }),
  reach: t => P({ rhx: .02, rhy: .06, rhz: .62, rcurl: .05, rroll: 1.2, rey: -1, lhx: .1, lhy: -.5, lhz: .1, lean: .16, lfz: .16, rfz: -.14 }),
  hands: t => P({ lhx: -.06, lhy: -.12, lhz: .38, rhx: -.06, rhy: -.12, rhz: .38, ley: -1, rey: -1, lcurl: .15, rcurl: .15, lroll: 1.5, rroll: 1.5, headPitch: .45, lean: .08 }),
  stand: t => P({ lfx: .2, rfx: .2, lhx: .16, lhy: -.55, lhz: .04, rhx: .16, rhy: -.55, rhz: .04, lcurl: 1, rcurl: 1, lex: 1, rex: 1, lean: .02 + Math.sin(t * 2) * .008, headPitch: .06 }),
  // front crawl, seen from the side when the body faces +x
  swim: (t, k = 1) => { const a = t * 5.2 * k, A = a + Math.PI; return P({ pitch: 1.42 + Math.sin(a) * .04, by: .5, bz: -.8, hipY: .84, roll: Math.sin(a) * .1, lhx: .12, lhy: .12 + Math.cos(a) * .52, lhz: .08 + Math.sin(a) * .44, rhx: .12, rhy: .12 + Math.cos(A) * .52, rhz: .08 + Math.sin(A) * .44, lcurl: .1, rcurl: .1, lfz: Math.sin(t * 15) * .17, rfz: -Math.sin(t * 15) * .17, lfy: .04, rfy: .04, lfp: 1, rfp: 1, headPitch: -1.25, headYaw: -.45 }); },
  skip: (t, k = 1) => { const a = t * 6.4 * k, s = Math.sin(a), up = v => Math.max(0, v); return P({ y: Math.abs(Math.cos(a)) * .2, lfz: s * .3, lfy: up(Math.cos(a)) * .3, rfz: -s * .3, rfy: up(-Math.cos(a)) * .3, lfp: up(Math.cos(a)) * .7, rfp: up(-Math.cos(a)) * .7, hipY: .84, lhx: .2, lhy: -.25 + s * .1, lhz: -s * .46, rhx: .2, rhy: -.25 - s * .1, rhz: s * .46, twist: s * .2, headRoll: s * .12, headPitch: -.12, lean: .04, toe: 0 }); },
  // eight counts at 120 beats a minute: side to side, disco arm, both arms up, turn. dance(t + .5) is somebody half a second behind
  dance: t => { const b = t * 2, n = (Math.floor(b / 4) % 4 + 4) % 4, s = Math.sin(b * Math.PI), c = Math.abs(Math.cos(b * Math.PI)), base = { hipY: .8 + c * .05, side: s * .12, headRoll: -s * .14, lfx: .2, rfx: .2, lfy: Math.max(0, s) * .1, rfy: Math.max(0, -s) * .1, lcurl: .5, rcurl: .5, lex: 1, rex: 1 }; return P({ ...base, ...[{ lhx: .12 + s * .14, lhy: -.2, lhz: .3, rhx: .12 - s * .14, rhy: -.2, rhz: .3 }, s > 0 ? { rhx: .3, rhy: .52, rhz: .1, rpoint: 1, lhx: .1, lhy: -.4, lhz: .03 } : { rhx: -.2, rhy: -.4, rhz: .3, rpoint: 1, lhx: .1, lhy: -.4, lhz: .03 }, { lhx: .2, lhy: .5 + c * .08, rhx: .2, rhy: .5 + c * .08, lcurl: 0, rcurl: 0, y: c * .08 }, { lhx: .42, lhy: -.04 + s * .16, rhx: .42, rhy: -.04 - s * .16, lcurl: 0, rcurl: 0 }][n] }); },
  slap: t => { const k = clamp(t / .16), e = k * k * (3 - 2 * k); return P({ rhx: lerp(.44, -.34, e), rhy: lerp(.22, .16, e), rhz: lerp(-.16, .5, e), rcurl: 0, twist: lerp(-.6, .55, e), lean: .06, lhx: .2, lhy: -.4, lhz: -.1, rfz: -.16, lfz: .14, headYaw: lerp(.3, -.2, e) }); },
  dig: (t, k = 1) => { const a = (t * .9 * k) % 1, d = a < .4 ? a / .4 : 1 - (a - .4) / .6; return P({ hipY: .74 - d * .08, lean: .3 + d * .3, lhx: .02, lhy: -.34 - d * .14, lhz: .42, rhx: .08, rhy: -.12 - d * .12, rhz: .34, lcurl: 1, rcurl: 1, lfx: .2, rfx: .2, rfz: -.18, lfz: .14 }); },
  float: t => P({ pitch: wob(t * .5) * .5, roll: wob(t * .4, 3) * .5, hipY: .8, lfz: .16, lfy: .12, rfz: -.1, rfy: .06, lfp: .7, rfp: .7, lhx: .46, lhy: .1 + wob(t, 1) * .12, lhz: .1, rhx: .46, rhy: -.02 + wob(t, 7) * .12, rhz: .12, lcurl: .1, rcurl: .1, lex: 1, rex: 1 }),
};

export function blend(a, b, t) {
  t = clamp(t); if (t <= 0) return a; if (t >= 1) return b;
  const o = {}; for (const k in a) o[k] = lerp(a[k], b[k] ?? a[k], t); return o;
}
export function mix(pose, over) { return over ? { ...pose, ...over } : pose; }
