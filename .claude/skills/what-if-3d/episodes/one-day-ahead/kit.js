// Things the shots of this film share: places, the calendar, falling bread, the shadow.
export const W = -1.14, HALF = Math.PI / 2;                            // the bakery wall, and the wall at home: where shadows live
const P = (kind, time) => ({ kind, time });
export const day = 'square', dusk = P('square', 'dusk'), night = P('square', 'night'), dawn = P('square', 'dawn'), wall = 'wall', wallDusk = P('wall', 'dusk'), wallDawn = P('wall', 'dawn'), wallNight = P('wall', 'night'), wallMatch = P('wall', 'match'), home = 'home', homeN = P('home', 'night'), homeM = P('home', 'moon'), homeD = P('home', 'dawn'), shop = 'bakery', shopN = P('bakery', 'night'), shopM = P('bakery', 'match'), tower = 'tower', towerDusk = P('tower', 'dusk'), hill = 'hill', hillDusk = P('hill', 'dusk'), hillNight = P('hill', 'night'), dawnTower = P('tower', 'dawn'), dark = P('wall', 'dark'), darkSq = P('square', 'dark');
export const card = { kind: 'empty', sky: ['#ffcf7a', '#f59a6b'] };
export const none = { sun: null };                                     // after 7:14 nobody in town has a shadow. Nobody notices for a day. Every shot from there on uses this light.
export const at = (r, x, z, yaw = 0) => (r.x = x, r.z = z, r.yaw = yaw, r), add = (s, n, x, z, yaw = 0, who) => (s[n] = at(s.cast(n, who), x, z, yaw));
export const shadow = (s, dx = 1.1, o = {}) => (s.g = s.ghost(s.host, { wall: W, dx, ...o }));
// the calendar: a page is torn off, and we are in the next day
export const CAL = [50, 1.12, 0, 1.24], calendar = (s, name, n) => s.put((pen, c) => { const k = Math.min(1, Math.max(0, s.t / .34)); s.calendar(name, n, k < 1 ? Math.max(.02, k) : 1)(pen, c); }, { x: 50, y: .8, r: 1 }), calCam = [0, 'insert', CAL, { push: .12, roll: -.05, el: 0, hand: .6 }];
export const throwBread = (s, n = 6) => s.bread = Array.from({ length: n }, (_, i) => s.put(s.loaf(.85), { r: .4, alpha: 0 }));
export const flyBread = (s, when, x, y, z) => s.bread.forEach((q, i) => { const a = s.since(when), v = 2.7 + (i * 37 % 10) * .13, vx = .35 + i * .34, T = (v + Math.sqrt(v * v + 2 * 7 * y)) / 7, u = Math.min(a, T), b = Math.max(0, a - T); q.alpha = a > 0 ? 1 : 0; q.x = x + vx * u + vx * .3 * Math.min(b, .4); q.y = Math.max(0, y + v * u - 3.5 * u * u) + (b > 0 && b < .3 ? Math.sin(b / .3 * Math.PI) * .12 : 0); q.z = z + .1 + (i % 3) * .24 * Math.min(1, a * 2); q.rot = a * (3 + i) * (i % 2 ? 1 : -1) * (b ? 0 : 1) + (b ? i * .3 - .6 : 0); });
export const trip = (a, dur = .55) => t => { const u = Math.min(1, Math.max(0, (t - a) / dur)), k = u * u; return u <= 0 ? null : { pitch: k * 1.45, y: Math.sin(u * Math.PI) * .22 + k * .12, x: u * .5, lhx: .2, lhy: .5, lhz: .4, rhx: .2, rhy: .55, rhz: .4, open: 1, mouth: 1, wide: .8, lfx: .1, lfy: .2 * (1 - k), lfz: -.3, rfx: .14, rfz: .1 }; };
// something that sits on a head and goes where the head goes; on a shadow it is part of the shadow
export const wear = (s, r, spr, o = {}) => { spr.x = r.x + r.last.x + (o.x || 0); spr.y = r.headY() + r.headR() * (o.k ?? 1.02) + (o.y || 0); spr.z = r.z + (o.z ?? .06); return spr; };
export const shadowWears = (g, draw, k = 1, o = {}) => g.extra = (c, pen) => { const h = g.joints.head.c; c.save(); c.translate(h[0] + (o.x || 0), h[1] - g.headR() * (o.k ?? 1.02)); c.scale(k, k); draw(pen, c); c.restore(); };
// in bed: only what sticks out above the blanket is seen
export const inBed = (s, r, up = 1) => { r.x = -3.86; r.z = -.8; r.yaw = .25; r.y = s.lerp(.1, .62, up); };
export const pockets = { lhx: -.06, lhy: -.38, lhz: .17, rhx: -.06, rhy: -.38, rhz: .17, lhand: 'none', rhand: 'none', lex: 1, rex: 1, lcurl: 1, rcurl: 1 };
export const carry = { lhx: .16, lhy: -.5 };                           // a basket on the left arm
// frames of a jump cut: which one are we in?
export const step = (s, ...w) => w.reduce((n, a) => s.t >= s.at(a) ? n + 1 : n, 0);
// the three signs. The shadow makes them in act 3, and you make them in act 5: same poses, same order, same wall
export const SKY = { rhx: .12, rhy: .95, rpoint: 1, rcurl: 1 }, HOUSES = { rhx: .1, rhy: -.5, lhx: .64, lhy: .12, lhz: .05, lpoint: 1, lcurl: 1, headYaw: .7 }, YOU = { rhx: .66, rhy: .1, rhz: .05, rpoint: 1, headYaw: -.7 };
export const DUSK = '#2f1f5c';                                         // the colour of a shadow at dusk, for shots whose light has none
// one flame in the dark: everything outside r is black
export const flame = (s, r = .8, who = s.host, hand = 'r') => { s.light.spot = { hand: [who, hand], r: r * (1 + .03 * Math.sin(s.t * 17)), color: '#ffdcae' }; };
export const holdCandle = { rhx: .1, rhy: -.16, rhz: .36, rcurl: .8 };
export const holdLight = { rhx: .14, rhy: .12, rhz: .4, rcurl: .8 };
// everybody with a candle in front of the wall, and everybody's shadow on it. who: [[name, x, z], ...]
export const TOWN = [['tom', -5.4, .1], ['ada', -4.6, .3], ['gus', -3.7, .05], ['olive', -2.85, .25], ['pip', -1.15, .4], ['wen', -.4, .1], ['finch', .45, .2]], ME = -1.95, NINTH = 1.95; // ME: where you stand in that row
export const townsfolk = (s, list = TOWN, { k = 1.5, dx = .35, a = .8 } = {}) => { s.all = list.map(([n, x, z, yaw]) => { const r = add(s, n, x, z, yaw || 0); r.hx = x; s.hold(r, 'r', (p, c) => s.candle(1, s.t + r.seed, .2)(p, c), { at: [0, .02] }); r.gl = s.put(s.glow(.62, '#ffb45a', .34), { r: .7, tint: null, blur: 0, dz: -.3 }); r.g = s.ghost(r, { name: n + 'shadow', wall: W, dx, k, a, color: '#0a0610', link: 0 }); return r; }); };
export const glows = s => { for (const r of s.all) { r.gl.x = r.x + r.last.x - .2; r.gl.y = r.cfg.height * 1.22; r.gl.z = r.z + .3; r.gl.visible = r.visible; } };
