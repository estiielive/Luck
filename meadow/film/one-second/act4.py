"""The price, the running away, and the seven years of holding a hand."""
from place import *
from act2 import chalked, on_path, chalk, write, strokes, draw_leaf, draw_bread, draw_duck, draw_girl, abel_still, hold_duck
from act3 import later, lie, SUM
KNEEL_WRITE = pose(P['kneel'], cp=22, np=10, Ro=-.05, Ru=.20, Rf=.42, Re=.3, Rfo=-.2, Rfu=-.8, Rff=.6, Rpo=-1, Rpu=0, Rpf=0, Rc=.85, Ri=.7, Rt=.7)
def bill(s, duck, name, scale=1., rot=None, off=(0, .0, .03)):   # something in the duck's bill
    o = Thing(s, name)
    def put(): duck.done(); m = times(duck.m[:, 1], matrix(V(0, .217, .172) + V(*off), np.eye(3)[None] if rot is None else rot, scale)); o.m[:, 0] = m; o.seen = duck.seen
    s.late.append(put); return o
LEAFROT = euler(np.r_[0.], np.r_[0.], np.r_[90.])

# ---- the price
def sum7(): im = chalk(1500, 620); write(im, '7 YEARS', 110, 170, 235, 0, 1); return chalked(im)
@shot('price1', mood='puzzle', amb='wind')
def again(s):
    t = s.t; y = later(s, SUM + V(-.10, 0, -.86), 6, worn=.65, tan=.8).on(); y.poses((0, KNEEL_WRITE)); y.add(Ro=.10 * np.sin(5.2 * t), Rf=.03 * np.cos(23 * t)); in_hand(s, y, 'stick', 'R', .06, .02, rot=euler(np.r_[35.], np.r_[10.], np.r_[0.])); y.feel((0, 'resolve')); y.look((0, SUM)); frozen(s, 3, ('mila', 'kite', 'stones')); s.camera((0, V(-.95, 1.02, 6.35), V(-1.30, 1.30, 3.2)), (s.dur, V(-1.05, 1.0, 6.05), V(-1.28, 1.32, 3.2)), fov=36, focus=y); light(s, 1.1, blur=.7); [s.fx('scratch' if i % 2 else 'scratch2', .2 + i * .5, .5) for i in range(4)]
@shot('price1', 1)
def lands(s):   # he turns round: there she hangs, over his shoulder
    y = later(s, SUM + V(-.10, 0, -.86), 178, worn=.65, tan=.8).on(); y.poses((0, pose(P['kneel'], cp=4, np=-6))); frozen(s, 3, ('mila', 'kite', 'stones')); y.look((0, mila_at(3))); s.camera((0, V(-1.05, 1.28, 5.1), V(.25, 1.95, -8)), (s.dur, V(-1.0, 1.34, 4.9), V(.45, 2.10, -8)), fov=30, focus=[(0, y), (.8, V(*mila_at(3)))]); light(s, .6, blur=.6); s.fx('heart', .3, .6); s.fx('heart', 1.3, .7)
def table():   # leaf, bread, duck, girl
    im = chalk(1500, 1040); strokes(im, draw_leaf(150, 150, .9), 0, .1); write(im, '= 1 MIN', 340, 80, 118, .1, .2); strokes(im, draw_duck(150, 440, .95), .3, .45); write(im, '= 1 WEEK', 340, 360, 118, .45, .55); strokes(im, draw_girl(150, 800, 1.15), .6, .85); write(im, '= ?', 340, 690, 200, .86, 1.); return chalked(im)
TAB = V(-1.50, 0, 4.35)
@shot('price2', mood='sneak')
def a_leaf(s):
    t = s.t; b = s.word('price2', 'duck'); s.sign(table(), on_path(TAB + V(.14, 0, 0), 1.75, 1.21), 1, track(t, [(0, .2), (b, .25), (b + .8, .56)], 'lin')); y = later(s, TAB + V(-.45, 0, -1.02), 20, worn=.65, tan=.8).on(); y.poses((0, KNEEL_WRITE)); y.add(Ro=.10 * np.sin(5.6 * t), Rf=.03 * np.cos(23 * t)); in_hand(s, y, 'stick', 'R', .06, .02, rot=euler(np.r_[35.], np.r_[10.], np.r_[0.])); y.look((0, TAB)); y.feel((0, 'resolve')); s.camera((0, V(-1.28, 2.45, 6.05), V(-1.36, .66, 4.12)), (s.dur, V(-1.30, 2.35, 5.92), V(-1.36, .66, 4.10)), fov=40, focus=TAB + V(0, .1, 0)); light(s, .9, blur=.35); s.fx('scratch', .1, .5); s.fx('scratch2', b, .6)
@shot('price2', 1)
def a_girl(s):
    t = s.t; s.sign(table(), on_path(TAB + V(.14, 0, 0), 1.75, 1.21), 1, track(t, [(0, .60), (.9, .85), (1.15, .86), (1.5, 1.)], 'lin')); s.camera((0, V(-1.32, 1.95, 5.75), TAB + V(-.05, .58, .28)), (s.dur, V(-1.32, 1.72, 5.45), TAB + V(-.05, .58, .28)), fov=33, focus=TAB + V(0, .6, .2)); s.near = (TAB + V(0, .6, 0), 1.2); light(s, .2, blur=.4); s.fx('scratch', .1, .7); s.fx('scratch2', .6, .6); s.fx('scratch', 1.2, .7); s.fx('heart', 1.7, .7)
@shot('price3', mood='dread')
def twice(s):   # counts on his fingers, tears at his hair
    t = s.t; k = s.word('price3', 'twice') - .4; y = later(s, SUM + V(-.10, 0, -.86), 6, worn=.65, tan=.8).on(); y.poses((0, KNEEL_WRITE), (k - .5, KNEEL_WRITE), (k, pose(P['kneel'], _o=.14, _u=1.04, _f=.13, _e=1, _fo=-.4, _fu=.9, _ff=-.1, _po=-1, _pu=0, _pf=-.2, _c=.3, cp=14, np=8))); y.add(Ro=.08 * np.sin(5.2 * t) * (t < k - .4)); y.feel((0, 'hollow'), (k, 'fear')); y.look((0, SUM + V(.1, 0, .1))); s.sign(sum7(), on_path(SUM + V(.02, 0, .02), 1.5, .62), 1, track(t, [(0, 0.), (1.4, 1.)], 'lin')); s.camera((0, V(-.92, 1.12, 5.75), V(-1.46, 1.15, 3.25)), (s.dur, V(-1.0, 1.10, 5.45), V(-1.48, 1.16, 3.25)), fov=34, focus=y); light(s, 1.15, blur=.8); s.fx('scratch', .1, .6); s.fx('scratch2', .7, .6)
@shot('price3', 1)
def seven(s): y = later(s, SUM + V(-.10, 0, -.86), 6, worn=.65, tan=.8).on(); y.poses((0, pose(P['kneel'], cp=16, np=10))); y.look((0, SUM)); s.sign(sum7(), on_path(SUM + V(.02, 0, .02), 1.5, .62)); s.camera((0, V(-1.32, 2.9, 5.0), V(-1.38, .6, 3.85)), (s.dur, V(-1.32, 4.3, 5.35), V(-1.38, .6, 3.75)), fov=38, focus=SUM + V(0, .6, 0)); light(s, .3, blur=.15); s.fx('boom', .15, .8)
@shot('price4', mood='tender', amb='wind')
def her_hand(s):   # an open hand against the sky
    r = frozen(s, 3, ('mila',)); h = V(*(mila_at(3) + ALONG * .30 + V(0, .52, 0) - OUT * .05)); s.camera((0, h + V(*(ALONG * 1.05 + OUT * 1.19)) + V(0, .12, 0), h + V(*ALONG) * .02 + V(0, .24, 0)), (s.dur, h + V(*(ALONG * .90 + OUT * 1.05)) + V(0, .10, 0), h + V(*ALONG) * .02 + V(0, .23, 0)), fov=34, focus=h); s.near = (h, .6); light(s, .9, blur=1.0); s.fx('chimes', .2, .4)
@shot('price4', 1)
def all_the_time(s):   # he almost takes it, then he pulls his own hand back
    t = s.t; k = s.dur - 1.7; y = later(s, B(.95, 1.24, CAP), yaw(OUT) - 32, worn=.65, tan=.8); r = frozen(s, 3, ('mila', 'stones')); a = side(pose(P['easy'], cp=10), 'R', o=.16, u=.86, f=.30, e=.4, fo=.4, fu=.4, ff=.7, po=-.5, pu=.2, pf=-.6, c=.1, i=.05, t=0); y.poses((0, a), (k, a), (k + .45, pose(P['heart'], cp=-8, hz=-.03))); y.feel((0, 'ache'), (k + .1, 'fear')); y.look((0, r['mila'])); s.camera((0, V(*B(1.75, 4.1, 3.0)), V(*B(.62, 1.4, 3.0))), (s.dur, V(*B(1.65, 3.7, 3.02)), V(*B(.62, 1.4, 3.02))), fov=34, focus=y); light(s, 1.1, blur=.6); s.fx('heart', .4, .6); s.fx('heart', 1.4, .7); s.fx('heart', 2.2, .8); s.fx('gasp', k + .15, .4)

# ---- running away
@shot('run1', mood='rush', amb='wind')
def runs(s):
    s.floor = floor_; y = later(s, V(0, 0, 0), worn=.7, tan=.8); y.walk([(-2.2, -5.2), (-1.65, -1), (-1.5, 4), (-1.6, 9)], start=-2, speed=2.7, run=True); y.feel((0, 'fear')); y.look((0, V(-1.4, 1.5, 12)), w=.4); frozen(s, 3, ('mila', 'kite', 'air')); r = y.root; s.camera((0, V(0, 0, 0), V(0, 0, 1)), fov=38, focus=y, shake=.16); s.m['eye'] = r + V(.35, 1.02, 2.7) - np.outer(s.t, V(0, 0, .12)); s.m['target'] = r + V(.12, 1.0, 0); light(s, 1.1, blur=.7); [s.fx('step2', x, .7) for x in np.arange(.1, s.dur, .34)]
@shot('run1', word='Of', off=-.12)
def of_course(s):   # past Abel, past the dog, without a look
    s.floor = floor_; y = later(s, V(0, 0, 0), worn=.7, tan=.8); y.walk([(-1.6, -1), (-1.5, 3), (-1.8, 9), (-2.4, 14)], start=-.9, speed=2.6, run=True); y.feel((0, 'guilt')); y.look((0, V(-1.4, 1.2, 14)), w=.4); frozen(s, 3, ('dog', 'ball', 'air')); s.camera((0, V(-.55, 1.12, 7.4), V(-1.5, 1.1, 1.0)), fov=40, focus=y, shake=.08); r = y.root; s.m['eye'] = s.m['eye'] + np.outer(np.clip(r[:, 2] - 4.2, 0, None) * .82, V(-.12, 0, 1)); s.m['target'] = r + V(.18, 1.05, 0); light(s, 1., blur=.4); [s.fx('step2', x, .7) for x in np.arange(.1, s.dur, .34)]
@shot('run1', word='You', nth=2)
def scared(s):   # out of breath, hands on his knees
    t = s.t; y = later(s, V(-2.9, 0, 17.0), 24, worn=.7, tan=.8).on(); y.poses((0, pose(P['crouch'], hy=-.05, cp=32, np=-8, _o=.10, _u=.36, _f=.24, _e=.6, _fo=-.1, _fu=-1, _ff=.3, _c=.4))); y.add(cp=3.5 * np.sin(9 * t), hy=.008 * np.sin(9 * t)); y.f['gape'][:] = .018 + .008 * np.sin(9 * t); y.feel((0, 'guilt'), (.9, 'fear')); y.look((0, V(-1.6, .8, 20)), (1.1, V(-1.9, 1.4, 21))); s.camera((0, V(-1.95, 1.10, 19.9), V(-2.82, 1.14, 17.1)), (s.dur, V(-2.05, 1.12, 19.5), V(-2.82, 1.22, 17.1)), fov=37, focus=y); light(s, 1.15, blur=.8); s.fx('gasp2', .1, .5); s.fx('heart', .8, .7); s.fx('heart', 1.7, .7)
@shot('you8', mood='void', amb='dead')
def why_me(s):   # he shouts at the sky
    t = s.t; y = later(s, V(-1.45, 0, 1.2), 14, worn=.7, tan=.8).on(); frozen(s, 3, ('mila', 'kite', 'air')); y.poses((0, pose(P['open'], np=-14, cp=-6)), (.2, pose(P['armsup'], _u=.95, _o=.42, np=-18, cp=-10))); y.say('you8', s.at('you8'), hands=False, k=1.2); y.look((0, V(-.2, 5.5, 7))); s.camera((0, V(-.55, .82, 3.95), V(-1.42, 1.32, 1.2)), (s.dur, V(-.62, .85, 3.75), V(-1.42, 1.34, 1.2)), fov=36, focus=y, shake=.05); light(s, 1.1, blur=.6)
@shot('you8', 1)
def somebody_else(s):   # on his knees in front of an old man who cannot hear him
    t = s.t; a = abel_still(s, slice_=False); a.look((0, V(1.6, .3, -2.3)), w=.8); y = later(s, V(.66, 0, -2.42), -88, worn=.7, tan=.8); y.root[:, 1] = floor_(.66, -2.42) + .06; y.poses((0, pose(P['kneel'], _o=.10, _u=.66, _f=.34, _e=.5, _fo=-.3, _fu=.3, _ff=.8, _po=-.2, _pu=-.8, _pf=0, _c=.45, cp=10, np=-8))); y.say('you8', s.at('you8'), hands=False); y.add(hz=.02 * np.sin(7 * t) * smooth(.5, .8, t)); y.look((0, a), (s.word('you8', 'Anybody') - .1, V(1.5, 1.2, 0))); s.camera((0, V(.75, 1.32, .55), V(.26, 1.10, -2.45)), (s.dur, V(.70, 1.28, .25), V(.28, 1.08, -2.45)), fov=37, focus=y); light(s, 1.15, blur=.7)
def foggy(s, **k): s.set(fog=22., fogFrom=2.5, sunColor=V(2.6, 1.9, 1.25), colour=.88); light(s, k.pop('front', .8), **k)
G = lambda x, z: floor_.__closure__ and place_ground(x, z)
def place_ground(x, z): return floor_(x, z)
@shot('run2', mood='dread', amb='wind')
def cannot_see(s):   # into the white
    s.floor = s.film.ground; y = later(s, V(0, 0, 0), worn=.7, tan=.8); y.walk([(7.4, -56), (8.6, -60), (9.6, -70)], start=-2, speed=1.7, run=True); y.look((0, V(9, 1.4, -80)), w=.3); y.feel((0, 'ache')); g = float(s.film.ground(8, -57)); s.camera((0, V(6.9, g + .95, -52.2), V(8.2, g + 1.0, -58)), (s.dur, V(6.9, g + 1.0, -52.6), V(8.8, g + 1.0, -62)), fov=40, focus=y, shake=.05); foggy(s, front=.4, blur=.3); [s.fx('step', x, .5 * (1 - x / s.dur * .7)) for x in np.arange(.1, s.dur, .4)]
def in_fog(s, **k):   # where he sat for nine days
    g = s.film.ground; y = later(s, V(FOG[0], 0, FOG[2]), 14, **{'worn': .75, 'tan': .8, **k}).on(g); y.poses((0, pose(P['floor'], cp=16, np=12))); return y, float(y.root[0, 1])
@shot('run2', 1)
def nine_days(s):
    y, g = in_fog(s); y.feel((0, 'hollow')); y.look((0, V(9.2, g, -59))); s.camera((0, V(9.9, g + .75, -58.5), V(9.1, g + .72, -62)), (s.dur, V(10.1, g + .95, -57.4), V(9.1, g + .85, -62)), fov=36, focus=y); foggy(s, blur=.35); tag(s, 'NINE DAYS', 1.0, y=165, size=78); s.fx('wind', .1, .4)
@shot('run3', mood='tender')
def second_sits(s):   # soft steps, and then a duck leans against him
    t = s.t; y, g = in_fog(s); y.feel((0, 'hollow'), (1.6, 'tender')); d = Duck(s, (0, 0, 0)); s.floor = s.film.ground; d.walk([(10.9, -61.4), (9.32, -61.62)], start=-.2, speed=.75); a = 1.75; d.set(roll=d.a['roll'] + track(t, [(0, 0.), (a, 0.), (a + .4, 14.)])); d.turn = d.turn + track(t, [(0, 0.), (a - .3, 0.), (a + .2, 1.9)]); y.look((0, V(9.2, g, -59)), (a + .1, V(9.36, g + .2, -61.6))); s.camera((0, V(9.75, g + .62, -58.9), V(9.18, g + .52, -61.9)), (s.dur, V(9.70, g + .62, -59.2), V(9.18, g + .52, -61.9)), fov=34, focus=y); foggy(s, blur=.6); s.fx('duck', a + .5, .4); [s.fx('step', x, .2) for x in np.arange(.1, a, .28)]
@shot('run3', 1)
def no_advice(s):   # a duck, thinking
    t = s.t; y, g = in_fog(s); y.feel((0, 'tender')); d = Duck(s, V(9.32, g, -61.62), turn=16); d.set(roll=10, headp=track(t, [(0, -6.), (1.1, -6.), (1.25, 8.), (1.9, 8.), (2.05, -6.)]), headr=track(t, [(0, 0.), (.5, 0.), (.7, 22.), (1.6, 22.), (1.8, -10.)])); y.look((0, d.pos + V(0, .25, 0))); s.camera((0, V(9.62, g + .36, -60.25), V(9.27, g + .30, -61.7)), (s.dur, V(9.60, g + .35, -60.35), V(9.27, g + .30, -61.7)), fov=30, focus=V(9.32, g + .25, -61.6)); foggy(s, blur=1.); s.fx('duck', s.word('run3', 'advice') + .7, .6)
@shot('run4', mood='void', amb='dead')
def keep_seeing(s):
    y, g = in_fog(s); y.feel((0, 'ache')); y.look((0, V(9.4, g + 1.1, -58))); s.camera((0, V(9.55, g + .92, -59.5), V(9.05, g + .84, -61.9)), (s.dur, V(9.45, g + .90, -60.05), V(9.05, g + .85, -61.9)), fov=33, focus=y); foggy(s, front=1.1, blur=1.); s.fx('heart', .5, .6); s.fx('heart', 1.5, .7)
@shot('run4', word='She', off=-.1, amb='evening', frozen=False)
def never_waving(s):   # the picture from the evening, once more
    from act1 import mila_wall
    m = mila_wall(s, wave=-1); m.look((0, V(-1.35, 1.7, 2.3))); s.camera((0, V(*B(-.45, 3.15, 2.98)), V(*B(.42, 1.22, 3.0))), (s.dur, V(*B(-.40, 3.05, 2.99)), V(*B(.42, 1.22, 3.0))), fov=33, focus=m); light(s, 1.1, blur=.8, warmth=.6, vignette=.45)
@shot('run4', word='reaching', off=-.42, amb='dead')
def reaching(s):   # ... and the same picture a blink later
    r = frozen(s, 3, ('mila', 'stones')); r['mila'].feel((0, 'shock')); r['mila'].f['gape'][:] = .034; h = mila_at(3) + ALONG * .30 + V(0, .50, 0); s.camera((0, V(*B(-.45, 3.45, 3.30)), V(*B(.42, 1.52, 3.18))), (s.dur, V(*B(.05, 3.15, 3.30)), V(*B(.52, 1.50, 3.22))), fov=33, focus=r['mila']); light(s, 1.1, blur=.7); s.set(white=.5 * np.exp(-s.t * 9)); s.fx('subdrop', .05, 1.); s.fx('gasp', .35, .5)
@shot('run5', mood='rush', amb='wind')
def go_back(s):
    s.floor = floor_; y = later(s, V(0, 0, 0), worn=.75, tan=.8); y.walk([(-1.5, 3), (-1.7, -2), (-2.6, -6.5), (-3.3, -10)], start=-2, speed=2.9, run=True); y.feel((0, 'resolve')); y.look((0, V(0, 2.4, -13)), w=.7); frozen(s, 3, ('mila', 'kite', 'stones', 'birds')); d = Duck(s, (0, 0, 0)); d.fly(); d.set(pitch=-14, wings=1.3 + .85 * np.sin(2 * np.pi * 5 * s.t)); d.pos = y.root + V(1.05, .98, -1.1) + np.stack([0 * s.t, .05 * np.sin(6 * s.t), 0 * s.t], -1); d.turn = y.turn.copy(); r = y.root; s.camera((0, V(0, 0, 0), V(0, 0, 1)), fov=42, focus=y, shake=.10); s.m['eye'] = r + V(.55, 1.45, 2.6); s.m['target'] = r + V(.55, 1.25, -2.5); light(s, .5, blur=.4); [s.fx('step2', x, .7) for x in np.arange(.1, s.dur, .32)]; s.fx('flock', .2, .3)

# ---- seven years. `w` runs from 3 to 10
def by_wall(s, w, who='later', cp=14, cr=-6, only=('mila', 'stones'), **k):   # he stands on the wall and holds her hand
    r = frozen(s, w, only); y = later(s, B(.86, 1.24, CAP), yaw(OUT) - 20, **{'worn': .78, 'tan': .85, **k}) if who == 'later' else s.person(who, B(.86, 1.24, CAP), turn=yaw(OUT) - 20, **{'worn': 1., 'tan': .9, **k}); y.poses((0, pose(P['easy'], cp=cp, cr=cr))); y.look((0, r['mila'])); clasp(s, y, r['mila'], w); return y, r['mila'], r
def by_seat(s, w, only=('mila', 'stones'), **k):   # later he sits on the wall
    r = frozen(s, w, only); y = s.person('old', B(.84, 1.40), turn=yaw(OUT) - 14, **{'worn': 1., 'tan': .9, **k}); y.root[:, 1] = CAP - .43; y.poses((0, pose(P['sit'], lp=12, rp=16, cp=6))); y.look((0, r['mila'])); clasp(s, y, r['mila'], w); return y, r['mila'], r
def by_hill(s, w, k=1., only=('mila', 'stones'), **kw):   # and in the end he stands on the leaves
    r = frozen(s, w, only); mound(s, k); y = s.person('old', B(1.08, 1.70, hill_top(k) - .12), turn=yaw(-ALONG) + 55, **{'worn': 1., 'tan': .9, **kw}); y.poses((0, pose(P['easy'], cp=6))); y.look((0, r['mila'])); clasp(s, y, r['mila'], w, 'R', open_=True); s.set(bare=.92); return y, r['mila'], r
def fades(s, line, a=.2): return s
@shot('run5', 1, mood='wonder')
def takes_it(s):   # two hands
    t = s.t; k = s.word('run5', 'take') + .1; y, m, r = by_wall(s, 3); w0 = y.pins['R']; far = V(*(ALONG * .22 - V(0, .16, 0))); y.pins['R'] = (1., w0[1] + (1 - smooth(k - .45, k, t))[:, None] * far, w0[2], w0[3]); y.add(Rc=.1); y.ch['Rc'] = track(t, [(0, .05), (k, .05), (k + .3, .75)]); h = V(*(mila_at(3) + ALONG * .335 + V(0, .50, 0) - OUT * .13)); s.camera((0, h + V(*(ALONG * .30 + OUT * 1.15)) + V(0, .10, 0), h + V(*ALONG) * .06), (s.dur, h + V(*(ALONG * .22 + OUT * .98)) + V(0, .08, 0), h + V(*ALONG) * .03), fov=34, focus=h); s.near = (h, .7); light(s, 1., blur=.9); s.set(white=.35 * np.exp(-np.clip(t - k, 0, 9) * 5) * (t > k)); s.fx('heart', k - .8, .7); s.fx('chimes', k, .9); s.fx('subdrop', k, .6)
@shot('hold1', mood='tender', amb='wind')
def hi_mila(s): y, m, r = by_wall(s, 3); y.say('hold1', s.at('hold1'), hands=False); y.look((0, m)); s.camera((0, V(*B(1.55, 4.0, 3.0)), V(*B(.60, 1.35, 3.05))), (s.dur, V(*B(1.50, 3.75, 3.02)), V(*B(.60, 1.35, 3.06))), fov=33, focus=y); light(s, 1.15, blur=.7)
@shot('hold1', 1)
def a_while(s):   # wide: two small people on a wall, seven years ahead of them
    y, m, r = by_wall(s, 3, only=('mila', 'stones', 'kite', 'birds')); y.say('hold1', s.at('hold1'), hands=False); y.look((0, m), (.8, V(3, 2.4, 0))); s.camera((0, V(*B(1.5, 6.5, 1.3)), V(*B(.55, 1.2, 2.45))), (s.dur, V(*B(1.8, 8.6, 1.5)), V(*B(.55, 1.2, 2.45))), fov=38, focus=y); light(s, .8, blur=.2); s.fx('wind', .3, .4)
@shot('hold2', mood='town', amb='wind')
def stories(s):   # with his free hand
    t = s.t; tag(s, 'YEAR 1 OF 7', .2, x=1500, y=130, size=70); y, m, r = by_wall(s, 3.2, cp=6, only=('mila', 'stones', 'air')); a = side(P['easy'], 'L', o=.34, u=.92, f=.14, e=.6, fo=.6, fu=.8, ff=.3, po=-.2, pu=.3, pf=.9, c=.05, i=0, t=0); b = side(P['easy'], 'L', o=.16, u=.70, f=.30, e=.3, fo=-.2, fu=.4, ff=1, po=-.6, pu=.6, pf=0, c=.2); c = side(P['easy'], 'L', o=.24, u=1.10, f=.10, e=.7, fo=.1, fu=1, ff=.2, po=-1, pu=0, pf=0, c=.1); q = [a, b, c, b, a, c]; base = {k: v[0] for k, v in y.ch.items()}; y.poses(*[(i * .55, {**base, **{k: v for k, v in q[i % 6].items() if k[0] == 'L'}}) for i in range(8)]); y.feel((0, 'joy')); y.f['gape'] = .022 * np.abs(np.sin(10 * t)) * (np.sin(2.1 * t) > -.6); y.look((0, m)); s.camera((0, V(*B(2.3, 3.4, 3.1)), V(*B(.70, 1.3, 3.0))), (s.dur, V(*B(2.2, 3.2, 3.1)), V(*B(.70, 1.3, 3.0))), fov=37, focus=y); light(s, 1.1, blur=.6)
@shot('hold2', 1)
def made_up(s):   # now with a monster
    t = s.t; tag(s, 'YEAR 2 OF 7', .15, x=1500, y=130, size=70); y, m, r = by_wall(s, 4.2, cp=-2, worn=.85, only=('mila', 'stones', 'air')); a = side(P['easy'], 'L', o=.26, u=1.14, f=.14, e=.9, fo=.0, fu=.6, ff=.8, po=0, pu=-.6, pf=.8, c=.55, i=.55, t=.4); b = side(P['easy'], 'L', o=.22, u=1.02, f=.26, e=.9, fo=.0, fu=.2, ff=1, po=0, pu=-1, pf=.2, c=.65, i=.65, t=.5); base = {k: v[0] for k, v in y.ch.items()}; y.poses(*[(i * .5, {**base, **{k: v for k, v in (a, b)[i % 2].items() if k[0] == 'L'}, 'nr': (-10, 8)[i % 2], 'cr': (-8, 0)[i % 2]}) for i in range(9)]); y.feel((0, 'playful')); y.f['gape'] = .030 * np.abs(np.sin(6.5 * t)); y.f['open'][:] = 1.12; y.look((0, m)); s.camera((0, V(*B(-.45, 3.6, 2.85)), V(*B(.72, 1.35, 3.1))), (s.dur, V(*B(-.35, 3.4, 2.85)), V(*B(.72, 1.35, 3.1))), fov=35, focus=y); light(s, 1.1, blur=.7); s.fx('slideup', .3, .3)
@shot('hold3', mood='dread')
def arm_hurts(s):
    t = s.t; y, m, r = by_wall(s, 4.4, cp=20, cr=-12, worn=.85); y.feel((0, 'pain'), (s.word('hold3', 'stops') - .1, 'weary')); y.add(cp=2.5 * np.sin(8 * t) * (t < 1.4)); y.look((0, V(*(mila_at(4.4) + ALONG * .335 + V(0, .50, 0))))); s.camera((0, V(*B(2.10, 3.65, 3.05)), V(*B(.74, 1.35, 3.12))), (s.dur, V(*B(1.95, 3.42, 3.05)), V(*B(.72, 1.35, 3.13))), fov=33, focus=y); light(s, 1.15, blur=.9)
@shot('hold3', 1)
def not_let_go(s): y, m, r = by_wall(s, 4.5, worn=.85, only=('mila', 'stones', 'kite')); s.camera((0, V(4.2, .42, -7.2), V(1.75, 1.95, -14.2)), (s.dur, V(4.35, .55, -6.6), V(1.75, 2.0, -14.2)), fov=36, focus=y); light(s, .5, blur=.15, calm=.98); s.fx('subdrop', .3, .5)
@shot('hold3b', mood='bounce')
def dragon(s):   # his hand is the dragon
    t = s.t; y, m, r = by_wall(s, 4.6, cp=4, worn=.88); base = {k: v[0] for k, v in y.ch.items()}; h = {**base, **{k: v for k, v in side(P['easy'], 'L', o=.20, u=.97, f=.30, e=.8, fo=-.9, fu=.15, ff=.3, po=0, pu=-1, pf=0, c=.5, i=.5, t=.2).items() if k[0] == 'L'}}; y.poses((0, h)); y.say('hold3b', s.at('hold3b'), hands=False); y.add(Lo=.03 * np.sin(5 * t), Lu=.025 * np.sin(7 * t)); y.ch['Lc'] = .30 + .45 * np.clip(np.sin(9 * t), 0, 1); y.look((0, y.root + ap(ry(y.turn), V(.24, .98, .4))), (1.3, m)); s.camera((0, V(*B(1.25, 3.5, 3.05)), V(*B(.80, 1.35, 3.05))), (s.dur, V(*B(1.22, 3.3, 3.05)), V(*B(.80, 1.35, 3.05))), fov=34, focus=y); light(s, 1.15, blur=.8)
@shot('hold3b', 1)
def sandwich(s):   # her face has been the same for a year
    y, m, r = by_wall(s, 4.6, cp=4, worn=.88); y.say('hold3b', s.at('hold3b'), hands=False); y.poses((0, {k: v[0] for k, v in y.ch.items()})); s.camera((0, V(*B(-.55, 3.1, 3.15)), V(*B(.42, 1.55, 3.18))), (s.dur, V(*B(-.50, 2.95, 3.15)), V(*B(.44, 1.55, 3.18))), fov=34, focus=[(0, m), (1.0, y)]); light(s, 1.1, blur=.7); s.fx('plonk', s.dur - .55, .6)
@shot('hold4', mood='tender', amb='wind')
def cannot_leave(s): y, m, r = by_wall(s, 4.8, worn=.9, only=('mila', 'stones', 'birds')); y.feel((0, 'ache')); y.look((0, V(-1.5, 1.2, 3)), (1.4, m)); d = Duck(s, B(1.45, 1.2, CAP), turn=yaw(OUT) + 10); d.set(headr=6); s.camera((0, V(*B(1.35, -2.2, 3.25)), V(*B(.85, 1.6, 2.75))), (s.dur, V(*B(1.25, -2.0, 3.25)), V(*B(.85, 1.6, 2.75))), fov=40, focus=y); light(s, .6, blur=.4)
@shot('hold4', 1)
def second_can(s):   # the duck looks up at him, then at the trees
    t = s.t; k = s.dur - 1.1; y, m, r = by_wall(s, 4.8, worn=.9); d = Duck(s, B(1.42, 1.24, CAP), turn=yaw(OUT) - 50); d.set(headp=track(t, [(0, -26.), (k, -26.), (k + .15, -4.)]), heady=track(t, [(0, -10.), (k, -10.), (k + .2, 42.)]), headr=track(t, [(0, 0.), (.3, 14.), (k, 14.), (k + .2, 0.)])); y.look((0, d.pos + V(0, .2, 0))); s.camera((0, V(*B(2.15, 2.85, 2.55)), V(*B(1.28, 1.24, 2.50))), (s.dur, V(*B(2.05, 2.7, 2.53)), V(*B(1.30, 1.24, 2.48))), fov=32, focus=V(*B(1.42, 1.24, CAP + .2))); light(s, 1., blur=1.); s.fx('duck', .3, .5); s.fx('pop2', k, .5)
@shot('hold5', mood='town')
def brings(s):   # he lands on the wall with a leaf in his bill
    t = s.t; k = 1.15; y, m, r = by_wall(s, 5.0, worn=.92, only=('mila', 'stones', 'air')); d = Duck(s, (0, 0, 0)); a, b = V(*B(4.2, 4.6, 4.2)), V(*B(1.48, 1.24, CAP)); q = EASE['out'](np.clip(t / k, 0, 1)); d.pos = a + (b - a) * q[:, None] + np.outer(np.sin(np.pi * q), V(0, .35, 0)); d.turn[:] = np.radians(yaw(b - a)); f = t < k; d.set(pitch=np.where(f, -26, 0) + 0., headp=np.where(f, 18, -14), wings=np.where(f, 1.25 + .65 * np.sin(44 * t), .05), lf=np.where(f, 40, 0), rf=np.where(f, 40, 0)); d.turn = d.turn + track(t, [(0, 0.), (k, 0.), (k + .3, .6)]); bill(s, d, 'leaf', .16, LEAFROT); y.look((0, d.pos + V(0, .2, 0))); y.feel((0, 'curious')); s.camera((0, V(*B(2.35, 3.7, 2.95)), V(*B(1.05, 1.3, 2.75))), (s.dur, V(*B(2.2, 3.4, 2.92)), V(*B(1.08, 1.3, 2.72))), fov=37, focus=y); light(s, 1.1, blur=.6); s.fx('flock', .1, .5); s.fx('duck', k + .35, .6)
@shot('hold5', 1)
def another(s):   # he drops it over the edge, holds up one finger: one more
    t = s.t; k = .5; y, m, r = by_wall(s, 5.0, worn=.92); base = {q: v[0] for q, v in y.ch.items()}; g = {**base, **{q: v for q, v in side(P['easy'], 'L', o=.24, u=.96, f=.24, e=.6, fo=.1, fu=1, ff=.1, po=-.1, pu=0, pf=1, c=1., i=0, t=.85).items() if q[0] == 'L'}}; y.poses((0, base), (k, base), (k + .35, g)); d = Duck(s, B(1.48, 1.24, CAP), turn=yaw(OUT) - 60); d.set(headp=track(t, [(0, -20.), (1.4, -20.), (1.6, 12.), (1.9, -20.)]), headr=track(t, [(0, 0.), (1.0, 18.), (1.5, 18.), (1.7, 0.)])); y.look((0, d.pos + V(0, .2, 0))); y.feel((0, 'playful')); s.camera((0, V(*B(1.95, 3.5, 2.85)), V(*B(1.05, 1.3, 2.70))), (s.dur, V(*B(1.85, 3.35, 2.85)), V(*B(1.05, 1.3, 2.70))), fov=37, focus=y); light(s, 1.15, blur=.7); s.fx('ding', k + .3, .5); s.fx('duck', 1.6, .6)
@shot('hold6', mood='wonder', amb='wind')
def leaf_by_leaf(s):   # over the valley and back, over and over
    t = s.t; n = 3; c = s.dur / n; frozen(s, 6, ('mila', 'stones')); y = later(s, B(.86, 1.24, CAP), yaw(OUT) - 20, worn=1.); y.poses((0, pose(P['easy'], cp=8))); clasp(s, y, s.people[0], 6)
    for i in range(n):
        d = Duck(s, (0, 0, 0)); u = (t - i * c * .62) / 2.0; a, b = V(-2.6 + .5 * i, 2.3 + .15 * i, 1.0), V(*B(1.2, 2.6, 2.1 + .2 * i)); d.fly(); d.pos = a + (b - a) * np.clip(u, -.1, 1.1)[:, None] + np.stack([0 * t, .10 * np.sin(5 * t + i), 0 * t], -1); d.turn[:] = np.radians(yaw(b - a)); d.seen = ((u > 0) & (u < 1)) * 1.; bill(s, d, 'leaf', .16, LEAFROT); s.fx('flock', max(0, i * c * .62), .25)
    s.camera((0, V(-1.9, 1.75, 3.6), V(.2, 2.2, -8)), (s.dur, V(-1.9, 1.95, 2.9), V(.4, 2.2, -8)), fov=42, focus=V(-.8, 2.2, -5)); light(s, .5, blur=.25, bare=track(t, [(0, .35), (s.dur, .55)]))
@shot('hold6', 1)
def the_hill(s):   # one picture, two years: the hill grows
    t = s.t; n = 6; c = s.dur / n; f = mila_at(6.4); m = mila(s, 6.4); y = later(s, B(.86, 1.24, CAP), yaw(OUT) - 20, worn=1.); y.poses((0, pose(P['easy'], cp=10))); clasp(s, y, m, 6.4); stones(s, 6.4)
    for i in range(n):
        a, b = len(s.things), len(s.leaves); k = .06 + .50 * i / (n - 1); mound(s, k); on = ((t >= i * c - 1e-6) & (t < (i + 1) * c - 1e-6)) if i < n - 1 else (t >= i * c - 1e-6)
        for o in s.things[a:]: o.seen = on * 1.
        L = s.leaves[b:]; del s.leaves[b:]
        for p, z, d, nn, h in L: s.leaves.append((p, on[:, None] * np.broadcast_to(z, (s.T, p.shape[-2])), d, nn, h)) if False else s.fly(np.broadcast_to(p, (s.T, *p.shape[-2:])) + np.where(on, 0, -30)[:, None, None] * V(0, 1, 0), z, np.broadcast_to(d, (s.T, *d.shape[-2:])), np.broadcast_to(nn, (s.T, *nn.shape[-2:])), h)
        s.fx('swoosh', i * c, .3)
    d = Duck(s, (0, 0, 0)); j = np.minimum((t / c).astype(int), n - 1); u = (t % c) / c; d.fly(); d.pos = np.stack([V(*B(1.6 - .5 * (i % 2) * 1.6, 3.4, 1.9)) for i in j]) + np.stack([0 * t, -.5 * u, 0 * t], -1); d.turn[:] = np.radians(yaw(-OUT)); bill(s, d, 'leaf', .16, LEAFROT); s.camera((0, V(*B(2.2, 6.6, 1.75)), V(*B(.50, 1.5, 1.42))), (s.dur, V(*B(2.0, 6.2, 1.80)), V(*B(.50, 1.5, 1.42))), fov=41, focus=m); light(s, .8, blur=.25, bare=track(t, [(0, .5), (s.dur, .8)]))
@shot('hold6b', mood='bounce')
def bread_too(s):   # a slice that is larger than the duck's head
    t = s.t; y, m, r = by_seat(s, 7.0); d = Duck(s, B(1.42, 1.24, CAP), turn=yaw(OUT) - 62); d.set(headp=-8 + 3 * np.sin(5 * t)); bill(s, d, 'slice', .95, off=(0, -.02, .05)); y.look((0, d.pos + V(0, .2, .0))); y.feel((0, 'joy')); s.camera((0, V(*B(1.9, 3.3, 2.75)), V(*B(1.05, 1.3, 2.50))), (s.dur, V(*B(1.85, 3.1, 2.73)), V(*B(1.08, 1.3, 2.50))), fov=35, focus=y); light(s, 1.15, blur=.7); s.fx('duck', .2, .5)
@shot('hold6b', 1)
def most_of_it(s):   # crumbs. A very innocent duck
    t = s.t; k = 1.35; y, m, r = by_seat(s, 7.0); d = Duck(s, B(1.42, 1.24, CAP), turn=yaw(OUT) - 20); peck = np.clip(np.sin(16 * t), 0, 1) * (t < k); d.set(headp=track(t, [(0, 40.), (k, 40.), (k + .15, -8.)]) + 18 * peck, headr=track(t, [(k + .3, 0.), (k + .5, -16.)]), heady=track(t, [(k + .3, 0.), (k + .5, 34.)])); o = s.thing('slice', V(*B(1.44, 1.36, CAP + .012)), euler(np.r_[90.], np.r_[yaw(OUT)], np.r_[0.]), 1.); o.m[:, 0, :, :3] *= np.interp(t, [0, k], [.9, .30])[:, None, None]; g = np.random.default_rng(8); [s.thing('slice', V(*B(1.44 + g.normal() * .12, 1.33 + g.normal() * .05, CAP + .01)), euler(np.r_[90.], np.r_[g.uniform(0, 360)], np.r_[0.]), .14) for _ in range(9)]; y.look((0, d.pos + V(0, .1, 0))); y.feel((0, 'joy'), (k, 'mock')); s.camera((0, V(*B(1.95, 2.95, 2.62)), V(*B(1.27, 1.24, 2.42))), (s.dur, V(*B(1.90, 2.8, 2.60)), V(*B(1.27, 1.24, 2.42))), fov=31, focus=V(*B(1.42, 1.28, CAP + .15))); light(s, 1.1, blur=.9); [s.fx('bite', x, .4) for x in (.1, .5, .9)]; s.fx('duck', k + .5, .7)
@shot('hold7', mood='tender', amb='wind')
def beard(s):
    t = s.t; tag(s, 'YEAR 5 OF 7', .2, x=1500, y=130, size=70); y, m, r = by_seat(s, 7.8, only=('mila', 'stones', 'birds')); y.feel((0, 'weary'), (1.6, 'tender')); y.look((0, V(3.5, 2.0, 1))  , (1.5, m)); s.set(bare=.85); s.camera((0, V(*B(1.55, 2.75, 2.70)), V(*B(.82, 1.3, 2.62))), (s.dur, V(*B(1.35, 3.3, 2.72)), V(*B(.70, 1.3, 2.62))), fov=34, focus=y); light(s, 1.15, blur=.8); s.fx('wah', .6, .4)
@shot('hold7', 1)
def told_her(s):
    t = s.t; y, m, r = by_seat(s, 8.0, only=('mila', 'stones', 'birds')); y.feel((0, 'tender')); y.f['gape'] = .014 * np.abs(np.sin(8 * t)) * (np.sin(1.7 * t) > -.5); y.look((0, m)); mound(s, .75); s.set(bare=.88); s.camera((0, V(*B(-1.6, 5.0, 1.95)), V(*B(.60, 1.4, 2.25))), (s.dur, V(*B(-1.2, 4.8, 1.95)), V(*B(.60, 1.4, 2.25))), fov=35, focus=y); light(s, .9, blur=.4)
@shot('hold7', word='dinner', off=-.35)
def the_dinner(s): y, m, r = by_seat(s, 8.0, only=('mila', 'stones', 'birds')); y.feel((0, 'playful'), (1.2, 'ache')); y.f['gape'] = .012 * np.abs(np.sin(8 * s.t)) * (np.sin(2.4 * s.t) > 0); y.look((0, m), (1.2, V(2.6, 1.0, -9))); s.set(bare=.88); s.camera((0, V(*B(1.45, 3.15, 2.72)), V(*B(.74, 1.3, 2.62))), (s.dur, V(*B(1.35, 2.95, 2.72)), V(*B(.74, 1.3, 2.62))), fov=33, focus=y); light(s, 1.15, blur=.9)
@shot('you4')
def told_to_wait(s): y, m, r = by_seat(s, 8.2); y.say('you4', s.at('you4'), hands=False); y.look((0, m)); s.set(bare=.88); s.camera((0, V(*B(.70, 3.10, 2.65)), V(*B(.80, 1.3, 2.60))), (s.dur, V(*B(.72, 2.95, 2.65)), V(*B(.80, 1.3, 2.60))), fov=32, focus=y); light(s, 1.2, blur=1.)
@shot('you4', 1)
def who_says(s): y, m, r = by_seat(s, 8.2); y.say('you4', s.at('you4'), hands=False); y.look((0, V(2.6, .8, -9)), (1.6, m)); s.set(bare=.88); s.camera((0, V(*B(1.05, 2.72, 2.60)), V(*B(.84, 1.3, 2.60))), (s.dur, V(*B(1.02, 2.58, 2.60)), V(*B(.84, 1.3, 2.60))), fov=32, focus=y); light(s, 1.2, blur=1.1)
@shot('hold8', mood='wonder')
def one_grain(s):   # her boot and the first leaf, a hand's breadth apart
    r = frozen(s, 9, ('mila', 'stones')); mound(s, 1.); f = mila_at(9); s.set(bare=.9); s.camera((0, V(*B(-.75, 3.2, 1.45)), f + V(0, -.08, 0)), (s.dur, V(*B(-.55, 3.0, 1.40)), f + V(0, -.12, 0)), fov=32, focus=f); s.near = (f + V(0, .1, 0), .9); light(s, .8, blur=.8); [s.fx('tick', x, .5) for x in np.arange(.3, s.dur, .8)]
@shot('hold8', word='You', off=-.1)
def every_grain(s): y, m, r = by_seat(s, 8.6); y.feel((0, 'tender')); y.look((0, m)); y.life = .5; s.eyeOf = y; s.set(bare=.9); e = V(*B(.80, 1.58, 2.62)); s.camera((0, V(*B(.52, 2.75, 2.68)), e + V(0, .0, 0)), (s.dur, V(*B(.55, 2.50, 2.68)), e + V(0, .01, 0)), fov=27, focus=y); light(s, 1.2, blur=1.2)
@shot('hold8', 1)
def watched(s): y, m, r = by_seat(s, 8.6, only=('mila', 'stones', 'kite', 'birds')); y.feel((0, 'tender')); mound(s, .9); s.set(bare=.9); s.camera((0, V(4.6, .5, -7.0), V(1.75, 1.75, -14.0)), (s.dur, V(4.3, .75, -7.6), V(1.75, 1.75, -14.0)), fov=34, focus=y); light(s, .7, blur=.2, calm=.98); s.fx('chimes', .4, .4)
@shot('hold9', mood='dread', amb='wind')
def touches(s):
    t = s.t; tag(s, 'YEAR 7 OF 7', .2, y=165, size=74); r = frozen(s, 10, ('mila',)); mound(s, 1.); f = mila_at(10); star(s, 3, .17, at=f + V(.01, -.035, .03)); s.set(bare=.92); s.camera((0, V(*B(-.45, 3.05, 1.30)), f + V(0, .04, 0)), (s.dur, V(*B(-.30, 2.80, 1.26)), f + V(0, .02, 0)), fov=30, focus=f); s.near = (f + V(0, .1, 0), .9); light(s, .8, blur=.8); s.fx('plink', s.word('hold9', 'touches') + .15, .8)
@shot('hold9', 1)
def remembers(s):
    y, m, r = by_hill(s, 10); y.feel((0, 'tender'), (.7, 'fear')); y.look((0, m), (.6, V(3, 1.4, -8))); s.camera((0, V(*B(1.35, 3.95, 1.80)), V(*B(.80, 1.75, 1.78))), (s.dur, V(*B(1.30, 3.60, 1.82)), V(*B(.88, 1.75, 1.82))), fov=33, focus=y); light(s, 1.2, blur=.9); s.fx('subdrop', .7, .8); s.fx('heart', 1.3, .7)
@shot('hold10', mood='void', amb='dead')
def fog_again(s): y, g = in_fog(s); y.feel((0, 'hollow')); d = Duck(s, V(9.32, g, -61.62), turn=16); d.set(roll=10); y.look((0, V(9.2, g, -59))); s.camera((0, V(9.8, g + .95, -57.6), V(9.1, g + .8, -62)), (s.dur, V(9.75, g + .95, -58.0), V(9.1, g + .8, -62)), fov=36, focus=y); foggy(s, blur=.35, warmth=-.2, vignette=.6)
@shot('hold10', 1)
def nine_short(s):   # between her boots and the rocks there is not enough hill
    y, m, r = by_hill(s, 10, only=('mila', 'stones', 'kite')); y.feel((0, 'hollow')); y.look((0, V(*B(-.3, 1.6, .4)))); s.camera((0, V(*B(-2.3, 5.4, 2.55)), V(*B(.55, 1.8, 1.10))), (s.dur, V(*B(-2.0, 5.9, 2.9)), V(*B(.55, 1.8, 1.05))), fov=37, focus=m); light(s, .8, blur=.25); s.fx('boom', .1, .5); s.fx('heart', 1.0, .8); s.fx('heart', 1.9, .8)
@shot('hold11', mood='tender', amb='dead')
def cold_hand(s):
    y, m, r = by_hill(s, 10); h = V(*(mila_at(10) + ALONG * .335 + V(0, .50, 0) - OUT * .13)); s.camera((0, h + V(*(ALONG * .05 + OUT * 1.0)) + V(0, .16, 0), h), (s.dur, h + V(*(ALONG * .03 + OUT * .85)) + V(0, .14, 0), h), fov=34, focus=h); s.near = (h, .7); light(s, .9, blur=1.); s.fx('heart', .6, .7); s.fx('heart', 1.6, .7)
@shot('hold11', 1)
def only_thing(s):
    t = s.t; y, m, r = by_hill(s, 10); y.feel((0, 'doubt'), (1.0, 'resolve')); y.look((0, m), (.3, V(*B(.0, 2.1, .3))), (1.3, m)); s.camera((0, V(*B(1.00, 3.55, 1.88)), V(*B(.92, 1.75, 1.86))), (s.dur, V(*B(1.0, 3.15, 1.90)), V(*B(.96, 1.75, 1.90))), fov=32, focus=y); light(s, 1.2, blur=1.)
def embrace(s, w=10, k=1., tilt=0., back=0.):   # his back to the rocks, she in his arms
    r = frozen(s, w, ('mila',)); m = r['mila']; mound(s, k); f = mila_at(w); y = s.person('old', B(.62, 1.50, f[1] - .22), turn=yaw(OUT) - 38, worn=1., tan=.9); y.poses((0, pose(P['easy'], _o=.05, _u=.76, _f=.32, _e=.8, _fo=-1, _fu=.10, _ff=.20, _po=0, _pu=0, _pf=-1, _c=.25, _i=.2, cp=6, cr=5, nr=9, Ro=.20, Ru=.74, Rf=.24))); s.set(bare=.92); return y, m
@shot('hold12', mood='wonder', amb='dead', music=1.5)
def arms_around(s):
    t = s.t; y, m = embrace(s); y.feel((0, 'tender')); p = np.array([.85, 0]); k = smooth(0, 1.6, t); y.root = y.root + (1 - k)[:, None] * (ALONG * .30 - OUT * .05); y.look((0, m)); y.add(_o=.18 * (1 - smooth(.5, 1.8, t))); s.camera((0, V(*B(2.2, 3.35, 2.0)), V(*B(.35, 1.62, 1.72))), (s.dur, V(*B(1.7, 3.5, 1.95)), V(*B(.32, 1.62, 1.72))), fov=34, focus=m); light(s, 1.1, blur=.7); s.fx('cloth', .8, .5)
@shot('hold12', 1, music=1.7)
def back_to_rocks(s):   # a slow half circle, and under them the rocks
    y, m = embrace(s); y.feel((0, 'resolve')); y.f['open'][:] = .35; y.look((0, V(*B(1.6, 3.2, 1.9))), w=.8); m.look((0, y), w=.8); stones(s, 10); q = np.linspace(0, 1, 6); s.camera(*[(float(u * s.dur), V(*B(.30 + 3.0 * np.sin(.7 - 1.7 * u), 1.6 + 3.0 * np.cos(.7 - 1.7 * u), 1.55 + .35 * u)), V(*B(.30, 1.60, 1.62))) for u in q], fov=36, focus=m, ease='lin'); light(s, 1., blur=.5); s.fx('subdrop', .2, .6)
@shot('hold13', mood='tender', amb='dead', music=1.9)
def in_the_dark(s):
    t = s.t; y, m = embrace(s); y.feel((0, 'tender')); y.f['open'][:] = track(t, [(0, .5), (.8, .06)]); y.blink = False; y.look((0, V(*B(1.25, 3.6, 1.95)))); m.look((0, y), w=.8); s.camera((0, V(*B(1.42, 3.45, 2.04)), V(*B(.62, 1.60, 1.94))), (s.dur, V(*B(1.30, 3.10, 2.04)), V(*B(.62, 1.60, 1.95))), fov=32, focus=y); light(s, 1.1, blur=1.1); s.set(exposure=track(t, [(0, 1.05), (s.dur, .62)]), vignette=.55)
@shot('hold13', word='You', nth=1, music=2.2)
def waking_her(s):   # the evening of the first touch
    y, m, r = by_wall(s, 3); y.feel((0, 'tender')); s.camera((0, V(*B(1.5, 3.5, 3.0)), V(*B(.58, 1.4, 3.1))), (s.dur, V(*B(1.4, 3.25, 3.0)), V(*B(.58, 1.4, 3.1))), fov=32, focus=m); light(s, 1.1, blur=.7); s.set(exposure=.95, vignette=.6, warmth=.6)
@shot('hold13', 2, music=2.5)
def waking_you(s):   # her fingers close around his
    t = s.t; k = s.word('hold13', 'waking', 1) - .1; y, m, r = by_hill(s, 10); m.ch['Lc'] = track(t, [(0, .08), (k, .08), (k + .5, .80)]); m.ch['Li'] = track(t, [(0, .02), (k, .02), (k + .6, .75)]); m.ch['Lt'] = track(t, [(0, 0.), (k, 0.), (k + .5, .7)]); h = V(*(mila_at(10) + ALONG * .335 + V(0, .50, 0) - OUT * .13)); s.camera((0, h + V(*(ALONG * .05 + OUT * .85)) + V(0, .14, 0), h), (s.dur, h + V(*(ALONG * .03 + OUT * .68)) + V(0, .12, 0), h), fov=32, focus=h); s.near = (h, .7); light(s, 1., blur=1.); s.set(exposure=.85, vignette=.55, warmth=.4); s.fx('heart', .3, .7); s.fx('heart', 1.2, .8); s.fx('chimes', k + .1, .8)
