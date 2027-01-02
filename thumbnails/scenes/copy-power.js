// "What If You Could COPY Any Superpower... But It Has To HIT You First?"   One idea: he WANTS the punch.
import { W, H, layer, stamp, frame, words, bolt, burst, speed, rocks, drops, spark, glow, finish, smooth, tube, pen, INK } from '../kit.js';
import { head, scarf, scarfTail, sleeve, openHand, fist, cloth, orb } from '../bolt.js'; import { arena } from '../places.js';
export default function (g) { const hit = [850, 640]; arena(g, { focus: hit }); speed(g, ...hit, 46, 430, 1500, 'rgba(255,248,214,.5)', 5);
  burst(g, ...hit, 520, { seed: 4, n: 13 });
  const C = layer(), M = frame(1135, 585, 292, .12), B = frame(1150, 985, 300, .05);
  // body: scarf tail, the arm that holds the copied power, the hoodie, the head
  scarfTail(C, M, [[.5, 1.0], [.95, .92], [1.3, .62], [1.72, .7]], .34);
  sleeve(C, [[1330, 1010], [1530, 1075], [1640, 960], [1650, 800]], [220, 225, 205, 165], B, { from: [.2, -.6], to: [1.9, .5], cap: 0, folds: [[1, -1, .5], [2, -1, .6], [2, 1, .4]] });
  cloth(C, tube([[1652, 838], [1653, 790]], [196, 190], .12), frame(1650, 810, 110), { lw: 14 });
  cloth(C, smooth([[-.72, -.3], [-.3, -.46], [.3, -.44], [.74, -.24], [.92, .2], [.95, .9], [-.98, .9], [-.95, .2]].map(p => B(...p)), true, .5), B, { deco: g => { pen(g, [B(-.62, .0), B(-.42, .12), B(-.36, .3)], 13); pen(g, [B(.7, -.02), B(.5, .12), B(.46, .3)], 13); } });
  scarf(C, M);
  head(C, M, { dent: [[Math.PI + .02, .34, .36]], lean: .2, face: { ox: .27, sx: .95, blush: .6, eyes: [{ kind: 'wince', dir: 1, dx: .03, s: 1.12 }, { kind: 'brand', dx: -.03, s: 1.16, lid: -.2, tilt: -.05 }], brows: [{ p: [[-.46, -.3], [-.3, -.33], [-.14, -.27], [.0, -.15]], w: .12 }, { p: [[.14, -.33], [.26, -.48], [.4, -.56], [.56, -.53]], w: .13 }], mouth: 'grin' } });
  for (const q of [[[-.5, -.36], [-.42, -.28], [-.38, -.16]], [[-.54, .46], [-.45, .4], [-.4, .3]]]) pen(C, q.map(p => M(...p)), 13);
  stamp(g, C, { glow: [['rgba(95,228,255,.95)', 22, 2]] });
  // the punch
  const A = layer(), K = frame(665, 652, 410, -.02), RED = { col: ['#FF7A62', '#F0303F', '#9A1038'], dark: 'rgba(80,0,50,.6)', light: { soft: 'rgba(255,220,196,.6)', warm: '#FFD36A', cool: '#FF9A7A' } };
  sleeve(A, [[-160, 712], [190, 694], [440, 668]], [520, 460, 372], frame(190, 690, 300), { ...RED, from: [-.6, -.8], to: [.4, .8], lw: 15, cap: 0, folds: [[1, 1, .7], [1, -1, .6]] }); cloth(A, smooth([[418, 462], [466, 448], [500, 462], [512, 664], [500, 868], [466, 884], [418, 872], [404, 668]], true, .5), frame(460, 668, 220), { ...RED, lw: 15 }); fist(A, K); stamp(g, A, { glow: [['rgba(255,170,40,.55)', 14, 1]] });
  // the same power, now his
  const P = layer(); openHand(P, frame(1655, 660, 205, .06), { fingers: [[[-.34, -.1], [-.72, -.48], [-.92, -.98], .36, .4], [[.0, -.2], [-.05, -.52], [-.08, -.8], .4, .46], [[.3, -.14], [.58, -.56], [.72, -1.06], .36, .4], [[.3, .2], [.84, .1], [1.14, -.3], .38, .42]] }); const ob = [1650, 372];
  stamp(g, P, { glow: [['rgba(95,228,255,1)', 24, 2]] }); orb(g, ...ob, 116); bolt(g, [1570, 320], [1392, 215], { w: 24, seed: 9, forks: 1 }); bolt(g, [1735, 320], [1905, 250], { w: 24, seed: 6, forks: 1 }); bolt(g, [1552, 430], [1440, 500], { w: 18, seed: 2, forks: 1 });
  drops(g, [[905, 330, 24, -.6], [838, 395, 18, -1], [990, 262, 16, -.3]]); rocks(g, [[120, 1000, 58], [300, 1020, 34], [60, 440, 26], [560, 960, 40]]); spark(g, 1268, 300, 34, '#fff', .2);
  words(g, 'HIT ME!', 46, 300, 272, { col: ['#FFF7B0', '#FFE02E', '#FFB81A'], rot: -.055 });
  words(g, '+1 POWER', 1318, 158, 128, { col: ['#E9FFB0', '#6CFF4A', '#19C93A'], rot: -.03, drop: .09 });
  finish(g); }
