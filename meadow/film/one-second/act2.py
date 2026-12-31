"""The stopped world and its rule: touching wakes things up, and costs time."""
from place import *
HERE_ = H + V(0, 0, -.15)
def you(s, who='you', at=HERE_, turn=6., **k): return s.person(who, at, turn=turn, **k).on()

@shot('mum2', amb='dead', mood='none')
def mum_q(s):
    t = s.t; a, b = s.at('mum2'), s.at('mum2', 1); frozen(s, 0, ('air',)); y = you(s); y.poses((0, P['phone'])); y.say('mum2', a, hands=False); y.poses((0, P['phone']), (b - .75, P['phone']), (b - .30, P['show']), (b + 1.0, P['show']), (b + 1.5, P['phone'])); o = held_phone(s, y); o.param[:, 2] = .3 + .7 * smooth(b - .7, b - .3, t); y.look((0, V(-.9, 1.7, 6)), (.5, V(.6, 1.9, 5)), (b - .5, V(-1.40, 1.62, 2.6)), (b + .9, V(-3.5, 1.8, 5)))
    s.camera((0, V(-1.02, 1.74, 4.05), V(-1.36, 1.68, 2.2)), (s.dur, V(-1.05, 1.74, 3.85), V(-1.36, 1.68, 2.2)), fov=33, focus=y); light(s, 1.15, blur=1.); s.fx('heart', .3, .5); s.fx('heart', 1.4, .5)
@shot('mum2', 1, off=.95)
def looks_round(s):   # nothing answers
    frozen(s, 0, ('dog', 'ball', 'air', 'birds', 'mila', 'kite')); t = s.t; y = you(s); y.turn[:] = np.radians(track(t, [(0, 6.), (.2, 6.), (1.0, 150.), (1.9, 60.)])); y.poses((0, P['phone']), (.6, pose(P['phone'], hy=-.03, cp=4, Ro=.24, Ru=.80, Rf=.18, Re=.3))); y.feel((0, 'fear')); y.look((0, V(-.9, 1.7, 6)), (.2, V(1, 2.4, -15)), (1.2, V(3, 1.4, 4))); held_phone(s, y)
    s.camera((0, V(-3.4, 2.1, 6.4), V(-.7, 1.35, 1.6)), (s.dur, V(-3.9, 2.35, 6.0), V(-.6, 1.35, 1.4)), fov=40, focus=y); light(s, .8, blur=.4); s.fx('wind', .1, .15)
@shot('still1')
def no_wind(s):
    frozen(s, 0, ('ducks', 'abel')); s.camera((0, V(3.05, .62, -.70), V(1.10, .80, -2.42)), (s.dur, V(2.85, .60, -.90), V(1.10, .82, -2.42)), fov=42, focus=V(1.3, .5, -2.4)); light(s, .9, blur=1.0); s.fx('powerdown', .1, .5)
@shot('still1', 1)
def no_voice(s):   # he presses the phone to his ear and closes the other one with his hand
    t = s.t; y = you(s); q = side(P['phone'], 'L', o=.33, u=.99, f=.06, e=1, fo=-.05, fu=1, ff=-.15, po=-1, pu=0, pf=0, c=.12, i=.05, t=.2); y.poses((0, P['phone']), (.35, q)); y.feel((0, 'doubt'), (1.2, 'fear')); y.look((0, V(-2.3, 1.9, 5)), (.9, V(-.5, 1.9, 5)), (1.9, V(-1.2, 1.6, 6))); held_phone(s, y); air(s, 0); s.camera((0, V(-1.30, 1.74, 4.10), V(-1.36, 1.70, 2.2)), (s.dur, V(-1.32, 1.74, 3.80), V(-1.36, 1.70, 2.2)), fov=33, focus=y); light(s, 1.15, blur=1.); s.fx('buzz', .3, .25)
@shot('still2', mood='puzzle', music=.7)
def let_go(s):
    t = s.t; k = s.word('still2', 'go') + .05; at = V(-1.12, 0, 2.18); y = you(s, at=V(-1.36, .6, 2.18), turn=8); hold = side(pose(P['easy']), 'R', o=.07, u=.77, f=.38, e=.2, fo=-.12, fu=.95, ff=.25, po=-.2, pu=.25, pf=-1, c=.55, i=.5, t=.35); off = side(pose(P['easy'], cp=-4), 'R', o=.34, u=.70, f=.20, e=.3, fo=.2, fu=.7, ff=.6, po=-.6, pu=-.2, pf=.6, c=.05, i=0, t=0); y.poses((0, hold), (k - .1, hold), (k + .05, pose(hold, Rc=.05, Ri=0, Rt=0)), (k + .45, off, 'out')); held_phone(s, y, on=1., until=k - .05); y.feel((0, 'doubt'), (k + .3, 'curious')); y.look((0, V(-1.38, 1.46, 2.62))); air(s, 0)
    s.camera((0, V(-.75, 1.58, 4.15), V(-1.36, 1.50, 2.25)), (s.dur, V(-.80, 1.56, 3.85), V(-1.36, 1.50, 2.25)), fov=33, focus=V(-1.40, 1.5, 2.45)); light(s, 1.1, blur=.9); s.fx('plink', k + .35, .6)
@shot('still2', 1)
def hangs(s):   # he walks round it, waves a hand under it, looks at it from below
    t = s.t; phone(s, 0); air(s, 0); y = you(s, at=PHONE + V(-.50, 0, -.42), turn=50); under = side(pose(P['crouch'], np=-26), 'R', o=.02, u=.56, f=.42, e=.3, fo=-.2, fu=.1, ff=1, po=0, pu=-1, pf=0, c=.05, i=0); y.poses((0, P['easy']), (.5, pose(P['crouch'], np=-24))); y.poses((0, P['easy']), (.45, P['crouch']), (.9, under)); sw = .16 * np.sin(2 * np.pi * 1.7 * (t - 1)) * smooth(.9, 1.2, t) * smooth(2.4, 2.1, t); y.add(Ro=sw); y.feel((0, 'curious'), (1.1, 'shock')); y.look((0, PHONE + V(0, 1.06, 0)))
    s.camera((0, V(.05, 1.02, 4.55), V(-1.32, 1.36, 2.6)), (s.dur, V(-.20, .95, 4.65), V(-1.32, 1.42, 2.6)), fov=36, focus=PHONE + V(0, 1.06, 0)); light(s, 1.1, blur=.8); s.fx('swish', 1.15, .4); s.fx('swish', 1.75, .4); s.fx('wah', s.dur - .7, .5)
def shove(s, y, k=0): t = s.t; y.add(hz=.010 * np.sin(34 * t), cr=1.3 * np.sin(29 * t)); slip = np.mod(t * 1.5 + k, 1); y.add(rf=-.16 * smooth(0, .75, slip) * (slip < .78) + .0, ru=.05 * np.sin(np.pi * np.clip((slip - .75) / .25, 0, 1)))
@shot('still3', mood='bounce')
def push_ball(s):
    frozen(s, 0, ('dog', 'air')); ball(s, 0); y = you(s, at=BALL + V(.39, 0, .02), turn=-90); y.root[:, 1] = BALL[1] + .10; y.poses((0, pose(P['push'], _u=.70, _f=.33))); shove(s, y); c = BALL + V(0, .86, 0); [y.pin(q, c + V(.076, -.052, z), V(-.10, 1, -z * 2), V(-1, -.1, 0)) for q, z in (('L', -.046), ('R', .046))]; y.feel((0, 'resolve'), (.8, 'pain')); y.look((0, BALL + V(0, .88, 0)))
    s.camera((0, V(-.45, 1.30, 7.35), V(.38, 1.15, 4.85)), (s.dur, V(-.30, 1.28, 7.1), V(.40, 1.15, 4.85)), fov=33, focus=y); light(s, 1.1, blur=.6); s.fx('squeak', .4, .5); s.fx('squeak', 1.1, .5); s.fx('step', .8, .5)
@shot('still3', 1)
def like_a_house(s):   # with his back, then he slides down
    frozen(s, 0, ('dog', 'air')); ball(s, 0); k = s.word('still3', 'house') + .15; y = you(s, at=BALL + V(.34, 0, .02), turn=90); y.root[:, 1] = BALL[1] + .10; back = pose(P['push'], _o=.23, _u=.50, _f=.02, _fu=-1, _ff=0, _fo=.1, hp=-14, cp=-10, hz=-.02, np=14, lf=.30, rf=.17, rp=0, lp=-8, _pf=-.2, _po=-1); y.poses((0, back), (k, back), (k + .5, pose(P['floor'], hz=.02), 'into')); y.feel((0, 'pain'), (k + .3, 'weary')); y.add(hz=.008 * np.sin(33 * s.t) * (s.t < k)); y.look((0, V(1.2, 1.2, 7)))
    s.camera((0, V(-.10, 1.22, 7.35), V(.48, 1.22, 4.85)), (k, V(-.08, 1.20, 7.25), V(.50, 1.20, 4.85)), (s.dur, V(-.05, 1.10, 7.05), V(.50, 1.02, 4.85)), fov=36, focus=y); light(s, 1.1, blur=.6); s.fx('squeak', .3, .5); s.fx('slide', k, .5); s.fx('thud', k + .45, .7)

# ---- the river
@shot('river1', mood='sneak')
def foot(s):
    t = s.t; k = s.dur - .30; y = s.person('you', V(1.36, .02, .65), turn=90); y.root[:, 1] = .10; up = pose(P['easy'], lu=.16, lf=.20, lp=-10, hx=-.03); y.poses((0, pose(up, lu=.20, lf=.06)), (.9, up), (k, pose(up, lu=.0, lf=.22, lp=0))); y.add(lu=.012 * np.sin(20 * t) * (t < k)); s.camera((0, V(2.55, .30, 1.35), V(1.50, .22, .66)), (s.dur, V(2.45, .26, 1.25), V(1.52, .16, .66)), fov=34, focus=V(1.5, .2, .7)); light(s, .8, blur=1.1); s.fx('heart', .4, .5); s.fx('heart', 1.3, .6)
@shot('river1', 1)
def on_river(s):
    t = s.t; y = s.person('you', V(1.75, .0, .65), turn=90); y.root[:, 1] = -.0; y.poses((0, pose(P['balance'], hy=-.05, lf=.16, rf=-.10, rp=20)), (1.0, P['balance'])); y.add(cr=5 * np.sin(5 * t) * np.exp(-t), _u=.03 * np.sin(6 * t)); y.feel((0, 'fear'), (1.1, 'awe')); y.look((0, V(2.1, 0, .8)), (1.2, V(5, 1.4, 2.5))); s.camera((0, V(4.15, .60, 2.35), V(1.95, .72, .60)), (s.dur, V(4.0, .75, 2.20), V(1.92, .80, .60)), fov=36, focus=y); light(s, 1., blur=.6, calm=.93); s.fx('ding', .15, .6); s.fx('shimmer', .3, .6)
@shot('river2', mood='wonder', amb='wind')
def holds_you(s):
    t = s.t; y = s.person('you', V(3.6, 0, 1.6), turn=track(t, [(0, 120.), (s.dur, 200.)])); y.poses((0, P['balance']), (1.2, pose(P['open'], _u=.70, cp=-6))); y.feel((0, 'awe')); y.look((0, V(3.7, -.6, 2.3)), (1.4, V(4.5, 2.4, 8))); frozen(s, 0, ('air', 'birds', 'kite', 'mila'), ); s.camera((0, V(3.9, .30, 5.6), V(3.55, .62, 1.6)), (s.dur, V(4.5, .42, 5.5), V(3.55, .66, 1.6)), fov=36, focus=y); light(s, .9, blur=.35, calm=.97)
@shot('river2', 1)
def sky(s):   # from above: he stands in the middle of the sky
    t = s.t; y = s.person('you', V(3.65, 0, -.3), turn=track(t, [(0, 0.), (s.dur, 60.)])); y.poses((0, P['armsup'])); y.feel((0, 'joy')); y.look((0, V(4.4, 3.6, 5))); s.camera((0, V(4.3, 1.25, 4.6), V(3.65, .18, -.3)), (s.dur, V(3.9, 1.05, 5.0), V(3.65, .30, -.3)), fov=33, focus=y); light(s, .8, blur=.2, calm=1.); s.fx('chimes', .2, .6)
@shot('river3', mood='rush', amb='wind')
def run(s):
    s.floor = water; y = s.person('you'); y.poses((0, P['stand'])); y.walk([(4.3, 9), (3.9, 4), (3.75, 0), (3.6, -5), (3.0, -10)], start=-1.5, speed=2.5, run=True); y.feel((0, 'joy')); y.look((0, V(2, 1.6, -14)), w=.4); r = y.root; frozen(s, 0, ('air', 'birds')); s.camera((0, V(0, 0, 0), V(0, 0, 1)), fov=40, focus=y, shake=.06); s.m['eye'] = r + V(1.45, .55, 2.35); s.m['target'] = r + V(-.25, .72, -.6); light(s, .8, blur=.5, calm=.97)
    for i in range(1, s.T):
        for off in (0, .5):
            if int(y.step[i] + off) != int(y.step[i - 1] + off): s.fx('step2', i / FPS, .7)
@shot('river3', 1)
def anybody(s):   # and slides on his shoes, arms up
    t = s.t; go = 2.6 * t - .32 * t * t; y = s.person('you', np.stack([3.75 - .02 * go, 0 * t, 3.4 - go], -1), turn=track(t, [(0, 200.), (.4, 235.), (2.2, 262.)])); slide_ = pose(P['armsup'], hy=-.10, hp=-8, cp=-8, lf=.16, lo=.10, rf=-.16, ro=.09, hx=.02); y.poses((0, pose(P['balance'], hy=-.06)), (.45, slide_)); y.feel((0, 'joy')); y.f['gape'][:] = .034; y.look((0, y.root + V(2, 1.7, 2))); s.camera((0, V(4.6, .62, 6.2), V(3.7, .8, 2)), fov=38, focus=y); s.m['target'] = y.root + V(.05, .72, 0); s.m['eye'] = np.stack([4.9 + 0 * t, .62 + 0 * t, 6.4 - .75 * go], -1); frozen(s, 0, ('air', 'birds', 'kite')); light(s, 1., blur=.4, calm=.98); s.fx('whoosh', .3, .8); s.fx('slideup', .5, .4)

# ---- bread: the rule
def on_bench(s, who='you', dz=-.34, **k): p = s.person(who, BENCH + V(0, .035, dz), turn=88, **k); p.poses((0, P['sit'])); return p
GIVEN = BENCH + V(.36, .60, .06)   # where the slice hangs while he pulls
def abel_still(s, slice_=True, offer=False):   # offer: the slice is held out as far as his arm goes, for two people to pull at
    bench(s); a = s.person('abel', BENCH + V(0, .035, .16), turn=88); a.poses((0, P['throw'])); a.feel((-1, 'joy', .7)); a.life, a.blink = 0, False; a.look((0, V(1.6, .3, -2.3)), w=.8); wear(s, a); s.thing('cane', BENCH + V(.10, .03, .60), euler(np.r_[-4.], np.r_[0.], np.r_[12.])); crumbs(s, 0)
    if offer: a.pin('L', GIVEN + V(-.080, -.040, 0), V(1, .15, 0), V(0, 1, 0))
    if slice_ and offer: s.thing('slice', GIVEN, ry(np.radians(np.r_[88.])) @ SLICE)
    elif slice_: in_hand(s, a, 'slice', 'L', rot=SLICE)
    return a
@shot('bread1', mood='bounce')
def hungry(s):
    t = s.t; a = abel_still(s); y = on_bench(s); k = s.word('bread1', 'Abel'); y.poses((0, pose(P['sit'], Ro=.03, Ru=.60, Rf=.15, Re=.5, Rfo=-1, Rfu=0, Rff=.1, Rpo=0, Rpu=0, Rpf=-1, Rc=.2)), (k, P['sit'])); y.feel((0, 'weary'), (k + .1, 'curious')); y.look((0, V(2, .9, -2.9)), (k - .1, BENCH + V(.35, .60, .02))); s.camera((0, V(2.35, 1.22, -2.0), V(.0, 1.08, -2.72)), (s.dur, V(2.15, 1.20, -2.05), V(.0, 1.08, -2.72)), fov=36, focus=y); light(s, 1.1, blur=.7); s.fx('wah', .3, .5); s.fx('ding', k + .3, .5)
def grip(y, w=1.):   # both hands on the slice, one from each side
    for q, z in (('L', -1), ('R', 1)): y.pin(q, GIVEN + V(.066, -.012, .030 * z), V(-1, .06, -.10 * z), V(0, .05, -z), w)
@shot('bread1', 1)
def tug(s):
    t = s.t; a = abel_still(s, offer=True); y = s.person('you', V(.33, floor_(.33, -2.56), -2.56), turn=-88); y.root[:, 1] += .03; y.poses((0, pose(P['tug'], _u=.60, _f=.36, cp=2, np=-8))); w = np.sin(2 * np.pi * 2.3 * t); y.add(hz=-.022 * np.maximum(w, 0), cp=-5 * w, np=5 * w); y.feel((0, 'resolve'), (.7, 'pain')); y.look((0, BENCH + V(.36, .62, .06))); grip(y); s.camera((0, V(1.10, 1.20, -.42), V(.26, 1.06, -2.56)), (s.dur, V(1.02, 1.18, -.52), V(.27, 1.06, -2.56)), fov=36, focus=y, shake=.05); light(s, 1.1, blur=.6)
    for i in range(3): s.fx('squeak', .3 + i * .43, .45)
@shot('bread2', mood='sneak')
def waits(s):   # the same picture, later and later
    t = s.t; a = abel_still(s, offer=True); y = on_bench(s, dz=-.36); g = side(P['sit'], 'L', o=-.12, u=.60, f=.30, e=.3, fo=-.8, fu=.05, ff=.55, po=0, pu=-1, pf=.2, c=.5, i=.5, t=.5); n = 3; cut = s.dur / n; ps = [g, pose(g, cp=22, np=8, Ro=.05, Ru=.80, Rf=.18, Re=.35, Rfo=-.4, Rfu=.9, Rff=.1, Rpo=-.2, Rpu=0, Rpf=-1, Rc=.8), pose(g, hp=-9, cp=-4, np=2, nr=12, Ro=.26, Ru=.42, Rf=.10, **{'.f': .36})]; y.poses(*[q for i in range(n) for q in ((i * cut, ps[i]), ((i + 1) * cut - .05, ps[i], 'hold'))], soft=False); y.feel((0, 'resolve')); f = [('resolve'), ('weary'), ('weary')]; y.look((0, BENCH + V(.36, .62, .06)), (cut, V(2.6, 1.0, -2.0)), (2 * cut, V(2.6, 1.35, -2.2))); y.f['open'] = np.where(t < cut, .85, np.where(t < 2 * cut, .55, .12))
    s.camera((0, V(2.25, 1.20, -2.05), V(.02, 1.06, -2.74)), (s.dur, V(2.05, 1.18, -2.10), V(.02, 1.06, -2.74)), fov=36, focus=y, breathe=.3); light(s, 1.1, blur=.7); [s.fx('tick', x, .6) for x in np.arange(.1, s.dur, .32)]; [s.fx('tock', x + .16, .5) for x in np.arange(.1, s.dur, .32)]
@shot('bread2', 1)
def lets_go(s):
    t = s.t; k = s.word('bread2', 'lets') - .05; a = abel_still(s, slice_=False, offer=True); y = s.person('you', V(.33, floor_(.33, -2.56) + .03, -2.56), turn=-88); grip(y, 1 - smooth(k - .02, k + .10, t)); q = pose(P['tug'], _u=.60, _f=.36); fall = pose(P['legsout'], hp=-20, cp=-6, np=6, Ro=.10, Ru=.55, Rf=.20, Re=.4, Rfo=-.1, Rfu=.8, Rff=.6, Rpo=-1, Rpu=0, Rpf=0, Rc=.5, Ri=.4, Rt=.4); y.poses((0, q), (k, q), (k + .38, fall, 'into'), (k + .9, fall), (k + 1.5, side(fall, 'R', o=.03, u=.86, f=.22, e=.5, fo=-.5, fu=.8, ff=0, po=-.5, pu=0, pf=-1, c=.5, i=.4, t=.4))); y.root[:, 0] += .30 * smooth(k, k + .4, t); y.root[:, 1] = np.maximum(floor_(y.root[:, 0], y.root[:, 2]) + .02, .12); y.feel((0, 'weary'), (k + .1, 'shock'), (k + .9, 'joy')); y.look((0, BENCH + V(.36, .62, .06)), (k + .6, V(.8, .95, -2.2)), (k + 1.2, V(1.0, 1.2, -.4)))
    p0 = GIVEN; o = Thing(s, 'slice'); g = lambda: y.hold('R', .085, .03)
    def put(): p, r = g(); m = matrix(p, r @ SLICE); m0 = matrix(np.broadcast_to(p0, (s.T, 3)), ry(np.radians(np.r_[88.])) @ SLICE); o.m[:, 0] = np.where((t < k)[:, None, None], m0, m)
    s.later(put); s.camera((0, V(1.05, 1.22, -.35), V(.42, 1.05, -2.6)), (k, V(1.05, 1.20, -.40), V(.42, 1.05, -2.6)), (k + .5, V(1.10, 1.08, -.45), V(.66, .82, -2.6)), (s.dur, V(1.05, 1.05, -.60), V(.72, .80, -2.6)), fov=38, focus=y); light(s, 1.1, blur=.6); s.fx('pop', k, .9); s.fx('bodyfall', k + .36, .7); s.fx('bite', k + 1.7, .8)
@shot('rule1', mood='wonder')
def the_rule(s):
    t = s.t; y = you(s, at=V(-1.95, .6, 2.55), turn=30); star(s, 0); air(s, 0); hold = side(pose(P['easy']), 'L', o=.14, u=.62, f=.16, e=.3, fo=-.2, fu=.9, ff=.5, po=-1, pu=0, pf=0, c=.5, i=.4, t=.4); y.poses((0, hold)); in_hand(s, y, 'slice', 'L', rot=SLICE); y.feel((0, 'curious'), (.9, 'awe')); y.look((0, V(-1.9, 1.3, 2.8)), (.6, LEAF)); y.f['wide'] = .25 * np.sin(18 * t) * (t < .7); s.camera((0, V(-1.05, 1.72, 4.75), V(-1.96, 1.62, 2.8)), (s.dur, V(-1.10, 1.74, 4.5), V(-1.96, 1.66, 2.8)), fov=32, focus=[(0, y), (1.0, LEAF)]); light(s, 1.1, blur=1.1)
def fingertip(s, y, at, w): y.pin('R', at, V(.45, .22, .86), V(-.3, -1, .1), w); return y
@shot('rule1', 1)
def wake_leaf(s):   # a fingertip on the leaf; the green comes back into it, and it goes on falling
    t = s.t; k = s.word('rule1', 'pay') + .2; at = LEAF + V(-.075, -.055, -.10); y = you(s, at=V(-2.30, .6, 2.72), turn=14); y.poses((0, P['reach1'])); q = side(pose(P['easy'], cp=6), 'R', c=1., i=-.04, t=.8); y.poses((0, pose(q, Ro=.12, Ru=.80, Rf=.22)), (.5, q)); y.pin('R', at + V(-.03, .0, -.055), V(.42, .12, .90), V(.3, -1, .1), smooth(0, .5, t) * (1 - smooth(k + .7, k + 1.2, t))); y.feel((0, 'curious'), (k + .2, 'joy')); y.look((0, LEAF), (k + .5, LEAF - V(0, .5, 0))); f = np.clip(t - k, 0, None); o = star(s, 0); p = LEAF + np.stack([.13 * np.sin(3.2 * f), -.34 * f * f / (.25 + .55 * f), .05 * np.sin(2.3 * f)], -1); r = o.m[0, 0, :, :3] / .15; o.at(p, turn_about(V(.3, 1, .4), .9 * np.sin(3.0 * f)) @ r, .15); o.param[:, 0] = .55 * np.exp(-((t - k) / .35) ** 2); air(s, 0)
    s.camera((0, V(-2.20, 1.74, 4.55), V(-2.16, 1.71, 3.15)), (k, V(-2.20, 1.74, 4.40), V(-2.16, 1.71, 3.15)), (s.dur, V(-2.20, 1.68, 4.40), V(-2.16, 1.56, 3.1)), fov=32, focus=LEAF); light(s, 1.1, blur=1.4); s.fx('chimes', k - .1, .8); s.fx('shimmer', k, .6)

# ---- prices, scratched into the path
def chalk(w=1100, h=760): return Image.new('RGBA', (w * SHARP, h * SHARP), (255, 0, 0, 0))
def strokes(im, lines, a, b, width=15, tone=255):   # drawn in order from time a to b (0..1): red = brightness, green = when
    d = ImageDraw.Draw(im); L = [np.asarray(l, float) for l in lines]; ln = [np.linalg.norm(np.diff(l, axis=0), axis=1).sum() for l in L]; tot, done = sum(ln), 0; r = np.random.default_rng(3)
    for l, n in zip(L, ln):
        for p, q in zip(l[:-1], l[1:]):
            k = np.linalg.norm(q - p); m = max(1, int(k / 5))
            for i in range(m): x, y = p + (q - p) * (i + r.random() * .4) / m + r.normal(size=2) * 1.1; g = int(254 * (a + (b - a) * (done + k * i / m) / tot)); z = width / 2 * r.uniform(.75, 1.1); d.ellipse(((x - z) * SHARP, (y - z) * SHARP, (x + z) * SHARP, (y + z) * SHARP), fill=(tone, g, 0, 255))
            done += k
    return im
def write(im, text, x, y, size, a, b, tone=255, font=1):   # letters that appear one after the other
    x, y, size = x * SHARP, y * SHARP, size * SHARP; f = ImageFont.truetype(FONT[font], size); d = ImageDraw.Draw(im); tot = f.getlength(text)
    for i, c in enumerate(text): d.text((x + f.getlength(text[:i]), y), c, font=f, fill=(tone, int(254 * (a + (b - a) * f.getlength(text[:i]) / tot)), 0, 255))
    return im
def circ(x, y, r, a0=0, a1=6.4, n=26, ry_=None): a = np.linspace(a0, a1, n); return np.stack([x + r * np.cos(a), y + (ry_ or r) * np.sin(a)], -1)
def draw_leaf(x, y, k=1.): a = np.linspace(0, 1, 14); w = 42 * np.sin(np.pi * a) ** .8; return [np.stack([x + w * k, y + (a - .5) * 150 * k], -1), np.stack([x - w * k, y + (a - .5) * 150 * k], -1), np.array([[x, y - 60 * k], [x, y + 105 * k]])]
def draw_bread(x, y, k=1.): return [np.array([[x - 55, y + 60], [x - 55, y - 20], [x - 72, y - 45], [x - 50, y - 72], [x + 50, y - 72], [x + 72, y - 45], [x + 55, y - 20], [x + 55, y + 60], [x - 55, y + 60]]) * 1.]
def draw_duck(x, y, k=1.): return [circ(x - 10 * k, y + 25 * k, 70 * k, ry_=42 * k), circ(x + 55 * k, y - 45 * k, 28 * k), np.array([[x + 82 * k, y - 48 * k], [x + 112 * k, y - 38 * k], [x + 82 * k, y - 32 * k]]), circ(x + 62 * k, y - 50 * k, 4 * k), np.array([[x - 78 * k, y + 15 * k], [x - 105 * k, y - 15 * k], [x - 70 * k, y - 2 * k]])]
def draw_girl(x, y, k=1.): return [circ(x, y - 85 * k, 42 * k), np.array([[x - 40 * k, y + 50 * k], [x, y - 42 * k], [x + 40 * k, y + 50 * k], [x - 40 * k, y + 50 * k]]), np.array([[x - 16 * k, y + 50 * k], [x - 16 * k, y + 100 * k]]), np.array([[x + 16 * k, y + 50 * k], [x + 16 * k, y + 100 * k]]), np.array([[x - 14 * k, y - 10 * k], [x - 70 * k, y - 60 * k]]), np.array([[x + 14 * k, y - 10 * k], [x + 72 * k, y - 48 * k]]), np.array([[x - 40 * k, y - 90 * k], [x - 72 * k, y - 60 * k]]), np.array([[x + 40 * k, y - 90 * k], [x + 72 * k, y - 60 * k]])]
def chalked(im):   # a dark, damp edge around the chalk, so that it reads on sunlit stone too
    from PIL import ImageFilter
    a = np.asarray(im).astype(float); one = im if SHARP == 1 else im.resize((im.width // SHARP, im.height // SHARP), Image.BOX); wide = one.getchannel('A').filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(5)).resize(im.size, Image.BICUBIC); g = np.asarray(im.resize(one.size, Image.NEAREST).getchannel('G').filter(ImageFilter.MaxFilter(21)).resize(im.size, Image.NEAREST)).astype(float); k = a[..., 3:] / 255; h = np.asarray(wide).astype(float)[..., None] / 255 * .72; al = k + h * (1 - k); tone = a[..., :1] * k / np.maximum(al, 1e-3); gr = np.where(k > .5, a[..., 1:2], g[..., None]); return Image.fromarray(np.concatenate([tone, gr, 0 * tone, al * 255], -1).clip(0, 255).astype(np.uint8), 'RGBA')
LIST = V(-1.55, 0, 3.45)   # where the price list is scratched
def price_list(t=(0, .25, .30, .45, .5, .7, .75, 1.), duck=None):
    im = chalk(1150, 900); strokes(im, draw_leaf(130, 130), t[0], t[1]); write(im, '= 1 MIN', 300, 62, 110, t[2], t[3]); strokes(im, draw_bread(130, 385), t[4], t[5]); write(im, '= 1 HOUR', 300, 312, 110, t[6], t[7])
    if duck: strokes(im, [circ(130, 610, 58)], *duck[:2]); write(im, '= 1 DAY', 300, 545, 110, *duck[:2]); strokes(im, draw_duck(130, 800, .82), *duck[2:]); write(im, '= 1 WEEK', 300, 742, 110, *duck[2:])
    return im
def on_path(c, wide, high, turn=0.):   # corners of a picture on the ground, readable from +z
    r = ry(np.radians(turn)); return [c + r @ V(x * wide / 2, 0, z * high / 2) for x, z in ((-1, -1), (1, -1), (-1, 1), (1, 1))]
@shot('rule2', mood='puzzle')
def prices(s):
    t = s.t; a, b = s.at('rule2'), s.word('rule2', 'slice'); rev = track(t, [(a, 0.), (a + .95, .45), (b, .47), (b + 1.25, 1.)], 'lin'); s.sign(chalked(price_list()), on_path(LIST + V(.12, 0, .02), 1.35, 1.06), 1, rev); y = you(s, at=LIST + V(-.40, 0, -.86), turn=20); w = pose(P['kneel'], cp=20, np=8, Ro=-.05, Ru=.20, Rf=.42, Re=.3, Rfo=-.2, Rfu=-.8, Rff=.6, Rpo=-1, Rpu=0, Rpf=0, Rc=.85, Ri=.7, Rt=.7); y.poses((0, w)); y.add(Ro=-.12 * np.interp(rev, [0, .25, .3, .45, .5, .7, .75, 1], [1, .9, .3, -1, 1, .9, .3, -1.1]) + .02 * np.sin(24 * t), Rf=.03 * np.cos(21 * t)); in_hand(s, y, 'stick', 'R', .06, .02, rot=euler(np.r_[35.], np.r_[10.], np.r_[0.])); y.feel((0, 'curious')); y.look((0, LIST + V(.1, .1, 0)))
    s.camera((0, V(-1.32, 2.20, 5.00), V(-1.42, .66, 3.26)), (s.dur, V(-1.34, 2.10, 4.88), V(-1.42, .66, 3.24)), fov=39, focus=LIST + V(0, .1, .1)); light(s, .8, blur=.5); s.fx('scratch', a + .1, .7); s.fx('scratch2', a + .6, .6); s.fx('scratch', b + .1, .7); s.fx('scratch2', b + .7, .6)
@shot('rule2', 1)
def ball_day(s):   # a whole day with a ball, in three pictures
    t = s.t; k = s.dur - .62; frozen(s, 0, ('dog', 'air')); at = BALL + V(0, .86, 0); o = s.thing('ball', at, euler(np.r_[30.], np.r_[20.], np.r_[40.]), 1.3); f = np.clip(t - k, 0, None); g = BALL[1] + .06; yy = np.maximum(at[1] - 4.9 * f * f, g + .30 * np.abs(np.sin(7.5 * (f - .40))) * np.exp(-3 * (f - .4)) * (f > .4)); o.m[:, 0, 1, 3] = yy; y = you(s, at=BALL + V(.36, 0, .0), turn=-88); y.root[:, 1] = BALL[1] + .10; hug = pose(P['easy'], _o=.03, _u=.78, _f=.30, _e=.7, _fo=-.9, _fu=0, _ff=.5, _po=-.3, _pu=0, _pf=-1, _c=.35, cp=6); asleep = pose(hug, cp=16, np=18, nr=14, hy=-.04); c1, c2 = k * .36, k * .68; y.poses((0, hug), (c1 - .04, hug), (c1, asleep, 'hold'), (c2 - .04, asleep), (c2, pose(hug, lf=.12, rf=-.12, cp=-4, np=-12), 'hold'), (k + .05, pose(hug, cp=-4)), (k + .30, pose(P['open'], np=16))); y.feel((0, 'proud'), (c1, 'weary'), (c2, 'mock'), (k + .1, 'shock')); y.f['open'] = np.where((t > c1) & (t < c2), .1, y.f['open']); y.look((0, V(.0, 1.7, 7)), (c2, V(.5, 2.4, 7)), (k + .1, at - V(0, .8, 0)))
    s.camera((0, V(-.35, 1.46, 7.25), V(.45, 1.42, 4.9)), (s.dur, V(-.32, 1.42, 7.05), V(.45, 1.36, 4.9)), fov=36, focus=y, breathe=.4); light(s, 1.1, blur=.6); [s.fx('tick', x, .5) for x in np.arange(.1, k, .3)]; s.fx('pop', k, .7); s.fx('clunk', k + .42, .5)

# ---- Second
@shot('duck1', mood='bounce')
def a_duck(s):
    frozen(s, 0, ('ducks',)); y = s.person('you', SECOND + V(.42, 0, .52), turn=-150); y.root[:, 1] = .0; y.poses((0, P['think'])); y.feel((0, 'doubt')); y.look((0, SECOND + V(0, .12, 0))); s.camera((0, V(3.0, 1.02, -3.55), V(1.18, 1.08, -2.30)), (s.dur, V(2.85, 1.02, -3.45), V(1.18, 1.08, -2.30)), fov=33, focus=SECOND + V(0, .1, 0)); light(s, 1., blur=.8); s.fx('plonk', .3, .6)
def hold_duck(s, y, pit=0., hd=None, size=1.):   # a duck in his arms
    k = Duck(s, (0, 0, 0)); k.size = size
    if hd: k.set(**hd)
    def put(): y.done(); p = y.spot(CHEST, V(0, .665, .245)); k.pos = p - ap(ry(y.turn), V(0, .085, 0)); k.turn = y.turn + np.radians(66); s.things.remove(k); s.things.append(k)
    s.later(put); return k
@shot('duck1', 1)
def one_week(s):
    t = s.t; y = you(s, at=V(-1.30, .6, -2.15), turn=60); y.poses((0, P['cradle'])); hold_duck(s, y, hd=dict(headp=14, wings=.55, lf=40, rf=55, headr=6)); y.feel((0, 'proud'), (.9, 'weary')); y.look((0, V(.5, 1.6, 1)), (1.0, V(-.1, 1.65, -.2))); s.camera((0, V(-.05, 1.46, -.42), V(-1.28, 1.40, -2.1)), (s.dur, V(-.12, 1.46, -.52), V(-1.28, 1.40, -2.1)), fov=35, focus=y); light(s, .8, blur=.9); s.fx('wah', 1.0, .7)
@shot('duck2', mood='sneak')
def week(s):   # monday, tuesday ... : one picture, seven poses
    t = s.t; n = 5; e = s.at('duck2') + s.film.timing['duck2']['words'][-1]['e'] * 0 + s.dur; cut = e / n; y = you(s, at=V(-1.30, .6, -2.15), turn=60); c = P['cradle']; ps = [c, pose(c, hr=-5, cr=6, nr=14, np=6), pose(P['floor'], **{k: c[k] for k in c if k[0] in 'LR'}), pose(c, hy=-.03, cp=16, np=22), pose(c, cp=-10, np=-30)]; y.poses(*[q for i in range(n) for q in ((i * cut, ps[i], 'hold'), ((i + 1) * cut - .05, ps[i], 'hold'))], soft=False); y.look((0, V(-.1, 1.65, -.2)), (cut, V(-2.5, 2, 1)), (2 * cut, V(.2, 1.0, -.3)), (3 * cut, V(-.5, .5, -1.4)), (4 * cut, V(-.2, 4, -.5)), w=.55); y.feel((0, 'weary')); y.f['open'] = np.select([t < cut, t < 2 * cut, t < 3 * cut, t < 4 * cut], [.8, .55, .7, .08], .9); hold_duck(s, y, hd=dict(headp=14, wings=.50, lf=40, rf=55, headr=6)); s.camera((0, V(.05, 1.42, -.30), V(-1.28, 1.36, -2.1)), (s.dur, V(.01, 1.42, -.35), V(-1.28, 1.36, -2.1)), fov=39, focus=y, breathe=.2); light(s, .8, blur=.8)
    for i, d in enumerate(('MONDAY', 'TUESDAY', 'THURSDAY', 'SATURDAY', 'SUNDAY')): s.card(letters(d, 58, WHITE, 0, font=FONT[1], shadow=9, space=5), 960, 112, 1, ((t >= i * cut) & (t < (i + 1) * cut)) * 1.); s.fx('tock', i * cut, .8)
@shot('duck2', 1)
def looks_at_you(s):
    t = s.t; k = s.word('duck2', 'looks') - .15; y = you(s, at=V(-1.30, .6, -2.15), turn=60); y.poses((0, pose(P['cradle'], np=6))); hold_duck(s, y, hd=dict(headp=track(t, [(0, 14.), (k, 14.), (k + .16, -12.)]), heady=track(t, [(0, 0.), (k, 0.), (k + .22, -52., 'back')]), headr=track(t, [(0, 6.), (k + .5, 6.), (k + .8, -14.)]), wings=track(t, [(0, .5), (k, .5), (k + .25, .06)]), lf=track(t, [(0, 40.), (k, 40.), (k + .3, 10.)]), rf=track(t, [(0, 55.), (k, 55.), (k + .3, 10.)]))); y.feel((0, 'weary'), (k + .25, 'shock'), (k + 1.2, 'joy')); y.look((0, V(-.2, 1.5, -.4)), (k + .2, V(-1.05, 1.42, -1.95))); s.camera((0, V(-.32, 1.54, -.72), V(-1.21, 1.50, -2.05)), (s.dur, V(-.42, 1.52, -.90), V(-1.21, 1.50, -2.05)), fov=35, focus=V(-1.1, 1.4, -1.95)); light(s, 1., blur=1.1); s.fx('duck', k + .3, .8); s.fx('pop2', k, .5)
@shot('duck3', mood='town')
def second(s):
    t = s.t; y = s.person('you'); y.poses((0, P['easy'])); y.walk([(-1.75, -4.5), (-1.55, -1), (-1.45, 4)], start=-1, speed=.62); d = Duck(s, (0, 0, 0)); d.walk([(-1.25, -5.7), (-1.35, -2), (-1.3, 4)], start=-1, speed=.62); y.feel((0, 'joy')); y.look((0, V(-1.2, 1.6, 6)), (.9, V(-1.2, .8, -1.5))); d.a['headp'] = d.a['headp'] - 12; s.camera((0, V(-.65, .92, 1.7), V(-1.42, 1.05, -2.6)), (s.dur, V(-.60, .92, 2.2), V(-1.40, 1.0, -1.6)), fov=38, focus=y); light(s, 1., blur=.6); s.fx('duck', s.word('duck3', 'Second') + .5, .8); [s.fx('step', x, .5) for x in np.arange(.2, s.dur, .62)]
@shot('duck3', 1)
def two_of_you(s):
    s.floor = water; y = s.person('you'); y.poses((0, P['easy'])); y.walk([(3.9, 3.6), (3.7, 0), (3.3, -8)], start=-2, speed=.55); d = Duck(s, (0, 0, 0)); d.walk([(4.55, 3.4), (4.3, 0), (3.9, -8)], start=-2, speed=.55); d.pos[:, 1] = -.01; y.look((0, d.pos + V(0, .3, 0)), (1.3, V(3, 1.8, -12))); frozen(s, .1, ('mila', 'kite', 'air', 'birds')); s.camera((0, V(4.35, .62, 6.7), V(3.75, .75, 0)), (s.dur, V(4.40, .95, 6.9), V(3.70, .85, 0)), fov=36, focus=y); light(s, .5, blur=.3, calm=.97); s.fx('chimes', .4, .5)
