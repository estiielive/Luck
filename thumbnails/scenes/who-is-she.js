// Second design for the same episode: the sad half of the story. He is the strongest person alive, and he can't remember her.
import { layer, stamp, frame, words, glow, finish, smooth, pen, poly, oval, form, grad, spark } from '../kit.js';
import { head, scarf, scarfTail, sleeve, openHand, cloth, BROW } from '../bolt.js'; import { night } from '../places.js';
export default function (g) { night(g, { moon: [1180, 330] });
  const C = layer(), M = frame(560, 560, 330, -.06), B = frame(560, 1010, 330, 0);
  scarfTail(C, M, [[-.4, 1.0], [-.95, .9], [-1.35, 1.05], [-1.8, .86]], .34);
  cloth(C, smooth([[-.72, -.3], [-.3, -.46], [.3, -.44], [.74, -.24], [.92, .2], [.95, .9], [-.98, .9], [-.95, .2]].map(p => B(...p)), true, .5), B, { deco: g => pen(g, [B(-.62, 0), B(-.42, .12), B(-.36, .3)], 13) });
  sleeve(C, [[830, 1020], [1010, 1080], [1130, 930]], [230, 225, 185], B, { from: [0, -.4], to: [1.7, .3], cap: 0, folds: [[1, -1, .5]] });
  scarf(C, M); head(C, M, { lean: .05, face: { ox: .24, blush: .75, eyes: [{ kind: 'wide', s: 1.1, look: [1, .2], pupil: .085 }, { kind: 'wide', s: 1.1, look: [1, .2], pupil: .085 }], brows: BROW.sad, mouth: 'sob', tears: [[-.36, .24, 1.3], [.4, .22, 1.1]] } });
  stamp(g, C, { glow: [['rgba(140,200,255,.95)', 22, 2]] });
  // the photo, with one face missing
  const P = layer(), Q = frame(1350, 660, 290, .1); openHand(P, frame(1130, 850, 185, .5)); form(P, poly([[-1, -1.05], [1, -1.05], [1, 1.35], [-1, 1.35]].map(p => Q(...p))), { base: '#FFFDF4', lw: 15, sh: [[-26, -30, 22, 'rgba(120,90,200,.5)']] });
  form(P, poly([[-.84, -.88], [.84, -.88], [.84, .82], [-.84, .82]].map(p => Q(...p))), { base: grad(P, ...Q(0, -.9), ...Q(0, .8), ['#3A2AA8', '#B04AC8', '#FF9A7A']), lw: 5, deco: g => { glow(g, ...Q(.45, -.5), 170, '#FFE9A0', .9);
    cloth(g, smooth([[-.78, 1], [-.72, .42], [-.4, .24], [-.08, .42], [-.02, 1]].map(p => Q(...p))), Q, { col: ['#FFC46B', '#F08A2E', '#B8501E'], lw: 9 }); head(g, frame(...Q(-.4, .02), 84, .1), { face: { ox: .1, eyes: [{ kind: 'shut' }, { kind: 'shut' }], mouth: 'smirk' } });
    g.fillStyle = '#12081E'; g.fill(smooth([[.0, 1], [.06, .44], [.34, .24], [.7, .44], [.8, 1]].map(p => Q(...p)))); g.fill(oval(...Q(.37, -.06), 108)); } });
  words(P, '?', ...Q(.19, .2), 230, { col: ['#FFFFFF', '#FFE02E', '#FFB81A'], rot: .08, slant: 0 }); stamp(g, P, { glow: [['rgba(255,214,120,.95)', 26, 2]] });
  words(g, 'WHO IS SHE?', 812, 236, 236, { fit: 1060, col: ['#FFFFFF', '#FFF3C0', '#FFD23A'], rot: -.035 }); spark(g, 250, 300, 30); finish(g, { vig: .5 }); }
