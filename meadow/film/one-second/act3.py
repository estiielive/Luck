"""Three years in one evening, and the finger that proves that the evening still moves."""
from place import *
from act2 import chalked, you, hold_duck, on_bench, abel_still, chalk, strokes, write, circ, on_path, water, draw_girl
def lie(p, turn=0., back=78.):   # the whole body lies down
    p.turn[:] = np.radians(turn); R = ry(np.radians(np.r_[turn])) @ euler(np.r_[-back], np.r_[0.], np.r_[0.]) @ ry(-np.radians(np.r_[turn])); p.tilt = (R, p.root.copy()); return p
def later(s, at, turn=0., **k): k = {'worn': .35, 'tan': .6, **k}; return s.person('later', at, turn=turn, **k)

# ---- YEAR 1
@shot('years1', mood='wonder', amb='wind')
def summer(s):   # on his back on the river, a duck on his belly
    t = s.t; tag(s, 'YEAR 1', .25, x=1520, y=165, size=84); y = s.person('you', V(3.75, .13, .2), worn=.1, tan=.3); lie(y, 25); y.poses((0, pose(P['stand'], _o=.26, _u=1.02, _f=-.10, _e=1, _fo=-1, _fu=.35, _ff=-.2, _po=0, _pu=0, _pf=1, _c=.2, np=16, lf=.10, lu=.16, lo=.05, lp=-25, rf=.16, ru=.24, rp=0))); y.feel((0, 'joy', .8)); y.look((0, V(4.6, 3.2, 4)), w=.6); d = Duck(s, (0, 0, 0), turn=-40); d.set(headp=6 * np.sin(1.6 * t), heady=track(t, [(0, 20.), (1.2, 20.), (1.5, -35.)])); s.later(lambda: d.pos.__setitem__(slice(None), y.spot(CHEST, V(0, .58, .115)) - V(0, .015, 0)))
    s.camera((0, V(5.7, 1.35, .75), V(3.68, .30, -.42)), (s.dur, V(5.5, 1.25, 1.05), V(3.68, .30, -.42)), fov=33, focus=y); light(s, .9, blur=.7, calm=.98); s.fx('chimes', .3, .6)
@shot('years1', 1)
def one_evening(s):   # one picture, five of you, one sun
    t = s.t; n = 5; c = s.dur / n; frozen(s, .3, ('dog', 'ball', 'air', 'birds', 'mila', 'kite')); b = lambda i: ((t >= i * c - 1e-6) & (t < (i + 1) * c - 1e-6)) * 1. if i < n - 1 else (t >= i * c - 1e-6) * 1.
    a = s.person('you', V(-1.4, 0, 1.5), turn=20).on(); a.poses((0, P['armsup'])); a.look((0, V(-1, 1.6, 9))); k = s.person('you', V(-1.75, 0, 3.0), turn=20).on(); k.poses((0, pose(P['floor']))); k.look((0, V(-.3, 1.5, 9))); m = s.person('you', V(.9, .0, 4.6), turn=-20).on(); m.poses((0, P['think'])); m.look((0, DOG + V(0, .8, 0))); q = s.person('you', V(-.9, 0, 6.0), turn=10).on(); q.poses((0, P['crouch'])); q.look((0, V(-.95, 1.7, 9.6))); e = s.person('you', V(-1.7, 0, -1.0), turn=20).on(); lie(e, 200, 84); e.root[:, 1] += .13; e.tilt = (e.tilt[0], e.root.copy()); e.poses((0, P['liedown'])); e.look((0, V(-1, 5, 0)))
    for i, p in enumerate((a, k, m, q, e)): p.seen = b(i); p.feel((0, ('joy', 'weary', 'curious', 'playful', 'weary')[i])); s.fx('tock', i * c, .8)
    s.camera((0, V(-.95, 1.62, 9.6), V(-.15, 1.75, -4)), (s.dur, V(-.95, 1.62, 9.45), V(-.15, 1.75, -4)), fov=40, focus=V(-1.3, 1.2, 3.5), breathe=.3); light(s, .7, blur=.2)
@shot('years2', mood='town')
def juggle(s):
    t = s.t; y = later(s, V(-1.45, 0, 2.2), 8, worn=.15, tan=.4).on(); per = .96; hands = [V(-.17, .72, .27), V(.17, .72, .27)]
    w = 2 * np.pi * t / (per / 1.5); q = lambda ph: np.sin(w + ph); base = dict(_o=.14, _u=.66, _f=.27, _e=.3, _fo=-.1, _fu=.15, _ff=1, _po=0, _pu=1, _pf=-.1, _c=.3, _i=.25); y.poses((0, pose(P['easy'], **base))); y.add(Lu=.05 * q(0), Ru=.05 * q(np.pi), Lo=.025 * q(1.5), Ro=.025 * q(1.5 + np.pi), hy=-.006 + .006 * q(0) * q(0), nr=2 * q(.6)); y.feel((0, 'proud'))
    pts = []
    for i in range(3):
        u = (t / per + i / 3) % 1; up = u < .5; k = np.where(up, u * 2, u * 2 - 1); d = np.where(up, 1, -1); x = d * (-.17 + .34 * k); h = .80 + .62 * 4 * k * (1 - k); p = y.root + ap(ry(y.turn), np.stack([x, h, .30 + 0 * t], -1)); s.thing('slice', p, euler(500 * t + i * 90, 300 * t, 40 * i + 0 * t), 1.3); pts.append(p)
    y.look((0, y.root + V(.02, 1.62, .9) + np.stack([.12 * q(0), 0 * t, 0 * t], -1))); s.camera((0, V(-.75, 1.48, 4.70), V(-1.42, 1.42, 2.3)), (s.dur, V(-.85, 1.48, 4.45), V(-1.42, 1.44, 2.3)), fov=35, focus=y); light(s, 1.1, blur=.8); [s.fx('pop2', x, .35) for x in np.arange(.2, s.dur, .32)]
def groove(y, t, bpm=122, side_=1.):   # a small dance: hips, knees, elbows, head
    b = 2 * np.pi * t * bpm / 60; a = np.sin(b / 2); d = np.abs(np.sin(b / 2)); y.add(hy=-.020 - .022 * d, hr=5 * a, cr=-7 * a, nr=6 * a, cw=12 * a, np=5 * d, hx=.03 * a, Lu=.10 * a, Ru=-.10 * a, Lo=.02 * d, Ro=.02 * d, lu=.045 * np.maximum(a, 0), ru=.045 * np.maximum(-a, 0)); return y
@shot('years2', word='You', nth=1)
def dance(s):
    t = s.t; y = later(s, V(3.7, 0, .9), 12, worn=.15, tan=.4); y.poses((0, pose(P['easy'], _o=.23, _u=.70, _f=.18, _e=.5, _fo=-.3, _fu=.8, _ff=.3, _po=-.6, _pu=0, _pf=0, _c=.8, _i=.75, _t=.6))); groove(y, t); y.feel((0, 'joy')); y.look((0, V(4.4, 1.3, 8))); d = Duck(s, V(4.45, -.01, 1.25), turn=5, size=1.05); b = 2 * np.pi * t * 122 / 60; d.set(roll=12 * np.sin(b / 2), headp=-12 + 16 * np.abs(np.sin(b / 2)), wings=.35 + .3 * np.sin(b), lf=16 * np.sin(b / 2), rf=-16 * np.sin(b / 2)); d.pos[:, 1] += .03 * np.abs(np.sin(b / 2)); frozen(s, .6, ('air', 'birds')); s.camera((0, V(4.55, .62, 4.75), V(3.98, .72, .9)), (s.dur, V(4.35, .55, 4.35), V(3.98, .72, .9)), fov=36, focus=y); light(s, 1.1, blur=.5, calm=.98); [s.fx('tamb-0', x, .35) for x in np.arange(.1, s.dur, 60 / 122)]
@shot('years2', 1)
def tan(s):   # one half of the face is brown
    t = s.t; k = s.word('years2', 'exactly') - .1; y = later(s, V(-1.45, 0, 2.2), 0, worn=.2, tan=1.).on(); y.turn[:] = np.radians(track(t, [(0, 62.), (k, 62.), (k + .5, 2.)])); y.poses((0, P['easy'])); y.feel((0, 'proud'), (k + .5, 'mock')); y.look((0, V(4, 1.6, 6)), (k, V(-1.2, 1.7, 6))); s.camera((0, V(-1.35, 1.76, 4.10), V(-1.44, 1.70, 2.2)), (s.dur, V(-1.38, 1.75, 3.75), V(-1.44, 1.70, 2.2)), fov=31, focus=y); light(s, 1.2, blur=1.); s.fx('swish', k + .1, .4); s.fx('plonk', k + .5, .7)

@shot('years3', mood='dread', amb='wind')
def month(s):   # two dots and a long way
    y = later(s, V(0, 0, 0)); y.walk([(-3.15, 12.5), (-3.6, 18), (-4.4, 30)], start=-3, speed=.60); y.look((0, V(-6, 4, 40)), w=.5); y.feel((0, 'resolve')); d = Duck(s, (0, 0, 0)); d.walk([(-2.55, 11.9), (-3.0, 18), (-3.9, 30)], start=-3, speed=.60); s.camera((0, V(-1.5, 1.05, 6.6), V(-3.7, 1.65, 18)), (s.dur, V(-1.5, 1.9, 6.4), V(-3.7, 2.35, 18)), fov=40, focus=y); light(s, .2, blur=.3); [s.fx('step', x, .4) for x in np.arange(.2, s.dur, .55)]
@shot('years3', 1)
def there_too(s):
    y = later(s, V(0, 0, 0)); s.floor = s.film.ground; y.walk([(9.0, -49), (10.2, -56), (11.5, -70)], start=-3, speed=.60); y.look((0, V(12, 9, -120)), w=.7); y.feel((0, 'awe')); d = Duck(s, (0, 0, 0)); d.walk([(9.7, -48.4), (10.9, -56), (12.2, -70)], start=-3, speed=.60); s.camera((0, V(8.6, 1.3, -44.0), V(10.4, 2.1, -56)), (s.dur, V(8.3, 2.1, -43.0), V(10.4, 2.9, -56)), fov=42, focus=y); light(s, .3, blur=.25, fog=.75); s.fx('wind', .1, .5)
@shot('years4', mood='tender', amb='wind')
def it_has(s):   # birds that hang in the air over the mountains
    y = later(s, V(10.4, 0, -56), 170).on(s.film.ground); y.poses((0, pose(P['easy'], np=-14)), (1.2, pose(P['easy'], np=-14, _u=.42))); y.look((0, V(12, 9, -90)), w=.8); y.feel((0, 'hollow')); g = s.film.ground(10.4, -56); birds(s, at=V(11.5, g + 4.2, -63), n=9); s.camera((0, V(9.7, g + .85, -52.2), V(10.9, g + 2.0, -60)), (s.dur, V(9.6, g + .80, -51.9), V(10.9, g + 2.2, -60)), fov=42, focus=y); light(s, .3, blur=.3, fog=.8); s.fx('subdrop', .2, .6)
@shot('years4', 1)
def nobody(s):   # a very small person in a very large evening
    t = s.t; g = s.film.ground(10.4, -56); y = later(s, V(10.4, 0, -56), 18).on(s.film.ground); y.poses((0, P['easy']), (.9, pose(P['floor'], cp=14, np=16), 'into')); y.feel((0, 'hollow'), (.6, 'ache')); y.look((0, V(9, g + .4, -50))); d = Duck(s, V(11.05, s.film.ground(11.05, -55.6), -55.6), turn=-60); s.camera((0, V(9.2, g + 1.25, -50.6), V(10.7, g + .95, -56)), (s.dur, V(8.7, g + 2.3, -48.6), V(10.7, g + 1.5, -56)), fov=40, focus=y); light(s, .9, blur=.3, fog=.8); s.fx('bodyfall', .85, .3)
@shot('mirror1', mood='puzzle')
def in_the_river(s):   # he looks over the edge, and somebody looks back
    t = s.t; k = s.word('mirror1', 'moves') - .5; y = later(s, V(3.75, 0, 1.35), 8, worn=.25); y.poses((0, pose(P['stand'], hy=-.03, cp=16, np=6)), (k, pose(P['stand'], hy=-.03, cp=16, np=6)), (k + .4, side(pose(P['stand'], hy=-.03, cp=16, np=6), 'L', o=.33, u=.90, f=.18, e=.7, fo=.3, fu=1, ff=.2, po=0, pu=0, pf=1, c=.06, i=.03, t=0))); y.add(Lfo=.5 * np.sin(13 * (t - k)) * smooth(k + .3, k + .6, t)); y.feel((0, 'curious'), (k, 'playful')); y.look((0, V(3.80, .0, 2.05))); s.camera((0, V(4.10, .78, 6.75), V(3.76, .42, 1.35)), (s.dur, V(4.05, .72, 6.25), V(3.76, .46, 1.35)), fov=36, focus=y); light(s, 1.1, blur=.4, calm=1.); s.fx('plink', k + .4, .5)
@shot('mirror1', 1)
def waves_back(s):   # only the reflection
    t = s.t; k = s.word('mirror1', 'waves') - .2; b = pose(P['stand'], hy=-.03, cp=16, np=6); wv = side(b, 'L', o=.33, u=.90, f=.18, e=.7, fo=.3, fu=1, ff=.2, po=0, pu=0, pf=1, c=.06, i=.03, t=0); y = later(s, V(3.75, 0, 1.35), 8, worn=.25); y.poses((0, b), (k, b), (k + .4, wv)); y.add(Lfo=.5 * np.sin(13 * (t - k)) * smooth(k + .3, k + .6, t)); y.feel((0, 'tender'), (k + .6, 'joy')); y.look((0, V(3.80, .0, 2.05))); s.camera((0, V(4.05, .46, 6.6), V(3.72, -.56, 1.35)), (s.dur, V(4.02, .44, 6.1), V(3.72, -.58, 1.35)), fov=21, focus=5.2, roll=180); light(s, 1.1, blur=.25, calm=1.); s.fx('ta', k + .5, .5)

# ---- YEAR 2: Abel, a birthday
@shot('years5', mood='bounce')
def tells_abel(s):   # a long story with both hands; Abel does not move
    t = s.t; a = abel_still(s, slice_=False); y = on_bench(s, 'later', dz=-.50, worn=.45, tan=.7); big = pose(P['sit'], _o=.36, _u=.86, _f=.18, Ro=.20, Ru=.80, Rf=.30, _e=.6, _fo=.7, _fu=.6, _ff=.4, _po=-.2, _pu=.4, _pf=.8, _c=.05, cp=-4, np=-6); small = pose(P['sit'], _o=.06, _u=.66, _f=.30, _e=.3, _fo=-.2, _fu=.5, _ff=1, _po=-.8, _pu=0, _pf=-.2, _c=.3, cp=10); y.poses((0, big), (.7, small), (1.35, pose(big, cr=6)), (1.9, P['think'] if False else small), (2.5, big)); y.feel((0, 'playful')); y.look((0, a)); y.f['gape'] = np.maximum(y.f['gape'], .020 * np.abs(np.sin(11 * t)) * (np.sin(2.3 * t) > -.5)); s.camera((0, V(2.35, 1.30, -2.45), V(-.02, 1.20, -2.66)), (s.dur, V(2.15, 1.28, -2.50), V(-.02, 1.20, -2.66)), fov=39, focus=y); light(s, 1.1, blur=.6); s.fx('murmur', .1, .3)
@shot('years5', 1)
def listener(s):   # the pause in which Abel ought to answer
    t = s.t; a = abel_still(s, slice_=False); y = on_bench(s, 'later', dz=-.50, worn=.45, tan=.7); k = s.word('years5', 'good') + .3; q = side(pose(P['sit'], cp=6), 'L', o=.10, u=.86, f=.32, e=.3, fo=.4, fu=.3, ff=.5, po=0, pu=1, pf=0, c=.2, i=.1, t=0); y.poses((0, q), (k, q), (k + .4, pose(P['sit'], cr=4, nr=5, cp=-2))); y.add(np=7 * np.exp(-((t - k) / .14) ** 2) + 7 * np.exp(-((t - k - .32) / .14) ** 2)); y.feel((0, 'curious'), (k, 'tender')); y.look((0, a), (k + .5, V(3, .9, -2.0))); s.camera((0, V(1.72, 1.38, -2.45), V(-.04, 1.33, -2.70)), (s.dur, V(1.64, 1.37, -2.50), V(-.04, 1.33, -2.70)), fov=38, focus=y); light(s, 1.1, blur=.8); s.fx('tick', .4, .4); s.fx('tick', 1.0, .4); s.fx('tick', 1.6, .4)
@shot('you2', mood='tender')
def birthday(s):   # a slice of bread with a poppy for a candle
    t = s.t; a = abel_still(s, slice_=False); y = on_bench(s, 'later', dz=-.36, worn=.5, tan=.7); p = pose(P['sit'], _o=.07, _u=.62, _f=.30, _e=.4, _fo=-.75, _fu=.05, _ff=.6, _po=0, _pu=1, _pf=0, _c=.25, _i=.2, cp=8); y.poses((0, p)); y.say('you2', s.at('you2'), hands=False); cake(s, y); y.look((0, BENCH + V(.40, .75, -.36)), (.9, a), (1.9, BENCH + V(.40, .75, -.36))); s.camera((0, V(1.90, 1.36, -2.75), V(-.02, 1.28, -2.74)), (s.dur, V(1.78, 1.34, -2.78), V(-.02, 1.28, -2.74)), fov=37, focus=y); light(s, 1.1, blur=.8)
def cake(s, y, gone=None):
    o = Thing(s, 'slice'); f = Thing(s, 'poppy'); r0 = euler(np.r_[90.], np.r_[0.], np.r_[0.])
    def put(): c = (y.hold('L', .05, .03)[0] + y.hold('R', .05, .03)[0]) / 2 + V(0, .030, 0); o.at(c, ry(y.turn) @ r0, 1.1); f.at(c + V(0, .074, 0), ry(y.turn), .68)
    s.later(put)
@shot('you2', 1)
def eighteen(s):
    t = s.t; k = s.end('you2') - .1; y = on_bench(s, 'later', dz=-.36, worn=.5, tan=.7); p = pose(P['sit'], _o=.07, _u=.66, _f=.30, _e=.4, _fo=-.75, _fu=.05, _ff=.6, _po=0, _pu=1, _pf=0, _c=.25, _i=.2, cp=8); y.poses((0, p), (k, p), (k + .4, pose(p, cp=18, np=6))); y.say('you2', s.at('you2'), hands=False); cake(s, y); y.look((0, BENCH + V(.40, .80, -.36)), (k - .8, V(2.6, 1.0, -2.0)), (k, BENCH + V(.40, .85, -.36))); y.f['gape'] = np.maximum(y.f['gape'], .012 * ((t > k + .3) & (t < k + .7))); s.camera((0, V(1.45, 1.40, -2.55), V(-.02, 1.33, -2.94)), (s.dur, V(1.32, 1.39, -2.62), V(-.02, 1.33, -2.94)), fov=36, focus=y); light(s, 1.15, blur=1.1); s.fx('whoosh', k + .3, .25)
@shot('years6', mood='tender')
def sorry(s):   # the phone has sunk to his knees by now
    y = later(s, PHONE + V(-.40, 0, -.42), 42, worn=.5, tan=.7).on(); phone(s, 2.3); y.poses((0, pose(P['kneel'], _u=.52, _f=.16, cp=12))); y.feel((0, 'tender')); y.look((0, PHONE + V(0, phone_y(2.3), 0))); air(s, 2.3); s.camera((0, V(-1.15, 1.04, 5.0), V(-1.32, 1.08, 2.55)), (s.dur, V(-1.20, 1.04, 4.7), V(-1.32, 1.08, 2.55)), fov=33, focus=y); light(s, 1.1, blur=.8)
@shot('years6', 1)
def every_day(s):   # the same place, day after day: standing, sitting, asleep beside it
    t = s.t; n = 4; c = s.dur / n; at = PHONE + V(-.40, 0, -.42); ps = [pose(P['crouch'], np=6), pose(P['floor'], cp=10), pose(P['kneel'], cp=16, np=6, _o=.06, _u=.50, _f=.24), None]; phone(s, 2.3); air(s, 2.3)
    for i in range(n):
        y = later(s, at, 42, worn=.4 + .05 * i, tan=.7).on(); y.seen = ((t >= i * c - 1e-6) & (t < (i + 1) * c - 1e-6)) * 1. if i < n - 1 else (t >= i * c - 1e-6) * 1.; y.feel((0, ('tender', 'weary', 'guilt', 'weary')[i]))
        if ps[i] is None: y.root[:] = PHONE + V(-.62, .14, -.15); lie(y, 215, 86); y.poses((0, pose(P['liedown'], _o=.12, _u=.72, _f=.20, _c=.3, nr=24, np=10))); y.f['open'][:] = .04; y.blink = False
        else: y.poses((0, ps[i])); y.look((0, PHONE + V(0, phone_y(2.3), 0)))
        s.fx('tock', i * c, .6)
    s.camera((0, V(-1.10, 1.14, 5.2), V(-1.35, .94, 2.55)), (s.dur, V(-1.10, 1.14, 5.1), V(-1.35, .94, 2.55)), fov=36, focus=PHONE + V(-.3, .6, -.2), breathe=.3); light(s, 1.1, blur=.6)
@shot('you3', music=.7)
def not_busy(s):
    y = later(s, PHONE + V(-.40, 0, -.42), 42, worn=.5, tan=.7).on(); phone(s, 2.4); y.poses((0, pose(P['kneel'], _u=.52, _f=.16, cp=16))); y.say('you3', s.at('you3'), hands=False); y.look((0, PHONE + V(0, phone_y(2.4), 0))); s.camera((0, V(-1.38, 1.08, 4.35), V(-1.38, 1.15, 2.35)), (s.dur, V(-1.42, 1.09, 4.1), V(-1.38, 1.16, 2.35)), fov=33, focus=y); light(s, 1.2, blur=1.1)
@shot('you3', 1)
def anymore(s):   # from behind the phone: her side of the call
    y = later(s, PHONE + V(-.40, 0, -.42), 42, worn=.5, tan=.7).on(); phone(s, 2.4); y.poses((0, pose(P['kneel'], _u=.52, _f=.16, cp=16))); y.say('you3', s.at('you3'), hands=False); y.look((0, PHONE + V(0, phone_y(2.4), 0))); s.camera((0, V(-1.66, 1.02, 3.95), V(-1.36, 1.15, 2.4)), (s.dur, V(-1.66, 1.03, 3.80), V(-1.38, 1.15, 2.4)), fov=36, focus=[(0, y)]); light(s, 1.2, blur=1.2)
@shot('bridge1', mood='tender', amb='evening', frozen=False)
def she_waited(s):   # years ago: the same bridge
    t = s.t; at = B(-.5, .15); m = s.person('mum', at, turn=yaw(-ALONG) + 8).on(); y = s.person('you', V(0, 0, 0), scale=.66); s.floor = lambda x, z: floor_(x, z); a, b = B(-3.1, .1), B(-1.02, .13); y.poses((0, P['stand'])); y.walk([(a[0], a[2]), (b[0], b[2])], start=-.2, speed=1.9, run=True); hug = pose(P['crouch'], _o=.06, _u=.60, _f=.32, _e=.6, _fo=-.8, _fu=.05, _ff=.4, _po=0, _pu=0, _pf=-1, _c=.2); m.poses((0, pose(P['reach'])), (1.0, hug)); y.feel((0, 'joy')); m.feel((0, 'joy')); m.look((0, y)); y.look((0, m)); s.camera((0, V(*B(-1.7, 4.3, 2.35)), V(*B(-1.05, .3, 2.25))), (s.dur, V(*B(-1.4, 3.7, 2.35)), V(*B(-.85, .2, 2.2))), fov=36, focus=m); light(s, .9, blur=.6, warmth=.9, vignette=.5, sunColor=V(5.0, 2.9, 1.25)); s.fx('chimes', .1, .5)
@shot('bridge1', 1, amb='evening')
def had_a_second(s):
    t = s.t; m = s.person('mum', B(-.5, .15), turn=yaw(-ALONG) + 8).on(); y = s.person('you', B(-1.08, .15), turn=yaw(ALONG) + 8, scale=.66).on(); m.poses((0, pose(P['kneel'], hy=-.285, _o=.115, _u=.49, _f=.30, _e=.5, _fo=-.25, _fu=.35, _ff=1, _po=-1, _pu=-.1, _pf=0, _c=.25, cp=9, np=9, cr=2))); y.poses((0, pose(P['stand'], _o=.10, _u=.80, _f=.30, _e=.4, _fo=-.1, _fu=.3, _ff=1, _po=-1, _pu=-.2, _pf=0, _c=.25, cp=4, np=-6)));   # forehead to forehead, both faces to be seen
    y.feel((0, 'joy')); m.feel((0, 'tender')); m.f['open'][:] = .10; y.f['open'][:] = .08; m.blink = y.blink = False; m.add(cr=1.5 * np.sin(1.7 * t)); y.add(cr=1.5 * np.sin(1.7 * t)); s.camera((0, V(*B(-.98, 2.75, 2.66)), V(*B(-.80, .15, 2.40))), (s.dur, V(*B(-.80, 2.55, 2.62)), V(*B(-.80, .15, 2.40))), fov=33, focus=m); light(s, .9, blur=1., warmth=.9, vignette=.5, sunColor=V(5.0, 2.9, 1.25))

# ---- YEAR 3
def sit_wall(s, who, u, **k): p = s.person(who, B(u, 1.42), turn=yaw(OUT), **k); p.root[:, 1] = CAP - .43; p.poses((0, pose(P['sit'], lp=12, rp=16, lo=.07, ro=.07))); return p
@shot('years7', mood='dread', amb='wind')
def sunset(s):
    t = s.t; tag(s, 'YEAR 3', .3, y=165, size=84); y = sit_wall(s, 'later', -1.15, worn=.6, tan=.8); y.root[:, 1] = CAP - .43; frozen(s, 3, ('mila', 'stones', 'kite')); y.feel((0, 'hollow')); y.look((0, V(4, 1.6, 0))); y.add(lf=.02 * np.sin(1.3 * t), rf=-.02 * np.sin(1.3 * t)); d = Duck(s, B(-1.72, 1.2, CAP), turn=yaw(OUT) + 20); d.set(headp=8); s.camera((0, V(*B(-.55, 6.0, 1.25)), V(*B(-1.0, 1.2, 2.75))), (s.dur, V(*B(-.55, 6.6, 1.35)), V(*B(-1.0, 1.2, 2.85))), fov=38, focus=y); light(s, .7, blur=.35)
def tally(n=61, last=None):
    im = chalk(1700, 900); r = np.random.default_rng(5); L = []
    for i in range(n): c, q = i % 5, i // 5; x, y = 90 + (q % 7) * 235 + c * 38, 110 + (q // 7) * 260; L.append(np.array([[x, y - 70], [x + r.normal() * 5, y + 70]]) if c < 4 else np.array([[x - 175, y + 40], [x - 10, y - 45]]))
    return chalked(strokes(im, L, 0, 1, 15))
@shot('years7', word='You')
def stops_counting(s):   # one more stroke; then he lets the stick hang in the air
    t = s.t; k = s.at('years7', 1) + 1.15; c = V(-1.52, 0, 4.0); s.sign(tally(), on_path(c + V(.16, 0, .02), 1.95, 1.03), 1, track(t, [(0, .975), (.4, .975), (.8, 1.)])); y = later(s, c + V(-.30, 0, -.98), 14, worn=.6, tan=.8).on(); w = pose(P['kneel'], cp=20, np=8, Ro=-.04, Ru=.22, Rf=.42, Re=.3, Rfo=-.2, Rfu=-.8, Rff=.6, Rpo=-1, Rpu=0, Rpf=0, Rc=.85, Ri=.7, Rt=.7); y.poses((0, w), (k, w), (k + .7, pose(P['kneel'], cp=6, np=-6))); y.add(Rf=.09 * np.interp(t, [0, .4, .8, 1], [0, -.3, 1, .4])); st = Thing(s, 'stick'); kk = int(min(s.T - 1, k * FPS))
    def put(): p, r = y.hold('R', .06, .02); r = r @ euler(np.r_[35.], np.r_[10.], np.r_[0.]); p, r = p.copy(), r.copy(); p[kk:], r[kk:] = p[kk], r[kk]; st.at(p, r)
    s.later(put); y.feel((0, 'weary'), (k, 'hollow')); y.look((0, c + V(.1, 0, 0)), (k, V(-1.4, 1.5, 8))); s.camera((0, V(-1.22, 2.0, 6.35), V(-1.42, .95, 3.75)), (s.dur, V(-1.22, 2.15, 6.6), V(-1.42, .95, 3.75)), fov=38, focus=c + V(0, .3, -.3)); light(s, .9, blur=.4); s.fx('scratch', .45, .7); s.fx('tock', k, .4)

# ---- the finger. In these pictures the sun stands so that the tip of the lamp's shadow falls on the path
LAMP = V(-3.35, 3.07, -1.0); TIP = V(-1.30, .60, 1.72); SUNF = norm(LAMP - TIP)
def lampday(s):   # the shadow of the lamp, painted: a real one is so soft after four metres that nobody would see its tip
    from PIL import ImageFilter; s.set(sun=SUNF); W, L, k = .62, 2.3, 520; im = Image.new('L', (int(W * k), int(L * k)), 0); d = ImageDraw.Draw(im); px = lambda x, y: (int((W / 2 + x) * k), int((L - y) * k)); d.polygon([px(-.085, .0), px(.085, .0), px(.175, .150), px(.175, .20), px(.105, .20), px(.080, .50), px(.105, .53), px(.030, .56), px(.030, L), px(-.030, L), px(-.030, .56), px(-.105, .53), px(-.080, .50), px(-.105, .20), px(-.175, .20), px(-.175, .150)], fill=255)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(3.5)), float) * .75 + np.asarray(im.filter(ImageFilter.GaussianBlur(12)), float) * .25; a *= .92 * np.clip(np.linspace(-.1, 1.6, a.shape[0]), 0, 1)[:, None]; o = np.zeros((*a.shape, 4), 'uint8'); o[..., 3] = a
    f = norm(V(LAMP[0] - TIP[0], 0, LAMP[2] - TIP[2])); r = np.cross(V(0, 1, 0), -f); e = V(0, .004, 0); s.sign(Image.fromarray(o, 'RGBA'), [TIP + f * L - r * W / 2 + e, TIP + f * L + r * W / 2 + e, TIP - r * W / 2 + e, TIP + r * W / 2 + e], 1, 1)
def mark(s, off=.078, **k):   # the scratch of the very first day; the shadow has crept past it
    im = chalk(760, 300); strokes(im, [np.array([[60, 150], [700, 148]]), np.array([[62, 80], [58, 222]]), np.array([[700, 78], [698, 220]])], 0, 1, 22); d = norm(V(LAMP[0] - TIP[0], 0, LAMP[2] - TIP[2])); c = TIP + d * off; r = np.cross(V(0, 1, 0), -d); cs = [c + r * x * .24 - (-d) * 0 + d * -z * .095 for x, z in ((-1, -1), (1, -1), (-1, 1), (1, 1))]; return s.sign(chalked(im), cs, k.get('alpha', 1), k.get('reveal', 1))
def scratching(s, a, b):   # the very first day. He kneels beside the shadow and draws a line across its tip, towards himself
    t = s.t; lampday(s); k = np.clip((t - a) / (b - a), 0, 1); mark(s, 0., reveal=k); d = norm(V(LAMP[0] - TIP[0], 0, LAMP[2] - TIP[2])); r = np.cross(V(0, 1, 0), -d); r = r if r[0] > 0 else -r; y = s.person('you', TIP + r * .56 + d * .06, turn=yaw(-r)).on(); w = side(pose(P['kneel'], cp=26, np=-4), 'R', c=.85, i=.7, t=.7); y.poses((0, w)); u = np.clip(k / .82, 0, 1); at = TIP + r * (-.24 + .46 * u)[:, None] + V(0, .075, 0) + d * (.012 * np.sin(31 * t) * (k < 1))[:, None]; y.pin('R', at + r * .03, norm(-r + V(0, -.75, 0)), V(0, -1, 0) - r * .3); in_hand(s, y, 'stick', 'R', .05, .02, rot=euler(np.r_[62.], np.r_[0.], np.r_[0.])); y.feel((0, 'curious')); y.look((0, TIP + r * .1)); return TIP, d, r, y
@shot('line1', mood='sneak', amb='dead')
def trip(s):
    t = s.t; k = s.word('line1', 'trip') + .1; lampday(s); mark(s); y = later(s, V(0, 0, 0), worn=.6, tan=.8); y.poses((0, P['easy'])); y.walk([(-1.62, -.6), (-1.40, 1.35), (-1.38, 2.35)], start=-1, speed=.85); y.look((0, V(-1.5, 2.6, 8)), (k, V(-1.3, .6, 4.5))); y.feel((0, 'hollow'), (k, 'shock')); f = smooth(k, k + .16, t) * (1 - smooth(k + .7, k + 1.3, t)); y.add(cp=34 * f, hp=16 * f, np=-26 * f, _u=.42 * f, _f=.26 * f, _o=.10 * f, hz=.05 * f); s.camera((0, V(-.35, 1.05, 4.95), V(-1.40, 1.05, 1.5)), (s.dur, V(-.45, 1.0, 4.85), V(-1.38, 1.0, 2.0)), fov=36, focus=y, shake=.15 * np.exp(-np.clip(t - k, 0, 9) * 6) * (t > k)); light(s, 1., blur=.6); s.fx('scratch', k - .05, .8); s.fx('clunk', k, .6); [s.fx('step', x, .6) for x in (.2, .7)]
@shot('line1', 1)
def a_line(s):
    lampday(s); mark(s); s.camera((0, V(-1.05, 1.25, 2.75), TIP + V(0, 0, -.02)), (s.dur, V(-1.12, 1.05, 2.50), TIP + V(0, 0, -.02)), fov=34, focus=TIP); s.near = (TIP, .8); light(s, .2, blur=.7); s.fx('plonk', .15, .6)
@shot('line2', mood='puzzle')
def first_day(s):   # three years ago
    c, d, r, y = scratching(s, .3, 1.7); s.camera((0, c - r * 1.45 - d * 1.55 + V(0, 1.30, 0), c + r * .22 + V(0, .50, 0)), (s.dur, c - r * 1.15 - d * 1.25 + V(0, 1.10, 0), c + r * .22 + V(0, .46, 0)), fov=36, focus=y); light(s, 1., blur=.5, warmth=.8, vignette=.5); s.fx('scratch', .5, .7); s.fx('scratch2', 1.2, .6)

@shot('line2', 1)
def lamp_tip(s):   # along the shadow, from the lamp down to its tip
    t = s.t; lampday(s); mark(s, 0.); s.camera((0, V(-1.0, 1.9, 4.1), V(-3.2, 2.3, -1.2)), (.35, V(-1.0, 1.9, 4.1), V(-3.2, 2.2, -1.2)), (s.dur, V(-.95, 1.55, 3.35), TIP + V(-.1, 0, -.2)), fov=40, focus=[(0, LAMP), (1.0, TIP)]); s.near = (TIP, .9); light(s, .2, blur=.4, warmth=.4, vignette=.4); s.fx('swish', .5, .3)
@shot('line3', mood='dread')
def not_on_it(s):
    t = s.t; lampday(s); mark(s); y = later(s, TIP + V(-.35, 0, -.62), 30, worn=.6, tan=.8).on(); q = pose(P['kneel'], cp=26, np=10); y.poses((0, q)); y.feel((0, 'doubt'), (.7, 'shock')); y.look((0, TIP)); s.camera((0, V(-.62, 1.02, 3.55), V(-1.45, 1.02, 1.35)), (s.dur, V(-.75, 1.0, 3.20), V(-1.48, 1.04, 1.35)), fov=34, focus=y); light(s, 1.2, blur=.9); s.fx('heart', .5, .7); s.fx('heart', 1.4, .8)
@shot('line3', 1)
def one_finger(s):   # from above: first only the gap, then his finger fits exactly into it. He kneels where he throws no shadow on it, and his hand stays outside
    t = s.t; k = s.word('line3', 'one') - .25; lampday(s); mark(s); d = norm(V(LAMP[0] - TIP[0], 0, LAMP[2] - TIP[2])); r = np.cross(V(0, 1, 0), -d); r = r if r[0] > 0 else -r; y = later(s, TIP + r * .62 - d * .10, yaw(-r), worn=.6, tan=.8).on(); y.root[:, 1] -= .33; q = side(pose(P['kneel'], cp=4, hp=0, np=-20), 'R', c=1., i=-.02, t=.8); y.poses((0, q)); at = TIP + d * .036 + r * .205 + V(0, .030, 0); y.pin('R', at + (1 - smooth(k, k + .35, t))[:, None] * (r * .34 + V(0, .12, 0)), norm(-r + V(0, -.10, 0)), V(0, -1, 0)); y.look((0, TIP)); c = TIP + d * .03
    s.camera((0, c - d * .74 - r * .12 + V(0, .74, 0), c + d * .05), (s.dur, c - d * .60 - r * .08 + V(0, .62, 0), c + d * .04), fov=32, focus=TIP); s.near = (TIP, .6); light(s, .5, blur=.8); s.fx('tick', k + .35, .9)

@shot('line4')
def sun_does(s):
    t = s.t; lampday(s); k = s.at('line4', 1) - .5; y = later(s, TIP + V(-.35, 0, -.62), 30, worn=.6, tan=.8).on(); y.turn[:] = np.radians(track(t, [(0, 30.), (k, 30.), (k + 1.2, 205.)])); y.poses((0, pose(P['kneel'], cp=20, np=8)), (k, pose(P['kneel'], cp=20, np=8)), (k + 1.1, pose(P['easy'], np=-12, cp=-4))); y.feel((0, 'doubt'), (k + .4, 'awe')); y.look((0, TIP), (k, y.root + 6 * SUNF + V(0, 1, 0))); s.camera((0, V(-.85, .92, 4.15), V(-1.50, 1.15, 1.2)), (k, V(-.85, .92, 4.05), V(-1.50, 1.15, 1.2)), (s.dur, V(-.80, .88, 4.25), V(-1.62, 1.95, .6)), fov=38, focus=y); light(s, .8, blur=.4); s.fx('shimmer', k + .9, .6)
@shot('line5', mood='reveal')
def never(s):
    t = s.t; y = later(s, H + V(0, 0, .2), 6, worn=.6, tan=.8).on(); y.poses((0, P['easy'])); y.life = .4; y.feel((0, 'awe'), (.75, 'horror', .75)); y.look((0, V(-2.0, 2.0, 5))); s.camera((0, V(-1.12, 1.76, 4.15), V(-1.36, 1.72, 2.4)), (s.dur, V(-1.16, 1.75, 3.55), V(-1.36, 1.73, 2.4)), fov=31, focus=y); light(s, 1.2, blur=1.2); s.fx('subdrop', .5, .8)
@shot('line5', 1)
def too_fast(s):   # his own quick hand, and behind it a leaf that takes ten seconds for a hair's breadth
    t = s.t; y = later(s, V(-2.42, 0, 2.75), 12, worn=.6, tan=.8).on(); y.poses((0, pose(P['easy'], np=-6))); y.feel((0, 'horror', .8)); y.look((0, LEAF)); o = star(s, 3); o.m[:, 0, 1, 3] -= .012 * t; s.camera((0, V(-2.10, 1.74, 4.55), V(-2.20, 1.74, 3.1)), (s.dur, V(-2.12, 1.75, 4.30), V(-2.20, 1.74, 3.1)), fov=32, focus=[(0, y), (.7, LEAF)]); light(s, 1.1, blur=1.6); s.fx('tock', .4, .9); s.fx('tock', 1.4, .9)
SUM = V(-1.45, 0, 4.1)
def sums(): im = chalk(1300, 620); write(im, '10 YEARS', 60, 60, 190, 0, .45); write(im, '= 1 SECOND', 60, 340, 175, .52, 1.); return chalked(im)
@shot('line6', mood='puzzle')
def the_sum(s):
    t = s.t; a, b = s.at('line6') + .3, s.at('line6', 1); rev = track(t, [(a, 0.), (b - .15, .30), (b, .30), (b + .9, .50), (b + 1.9, 1.)], 'lin'); s.sign(sums(), on_path(SUM + V(.08, 0, .04), 1.46, .70), 1, rev); y = later(s, SUM + V(-.28, 0, -.86), 14, worn=.6, tan=.8).on(); w = pose(P['kneel'], cp=22, np=10, Ro=-.05, Ru=.20, Rf=.42, Re=.3, Rfo=-.2, Rfu=-.8, Rff=.6, Rpo=-1, Rpu=0, Rpf=0, Rc=.85, Ri=.7, Rt=.7); y.poses((0, w)); y.add(Ro=-.14 * np.interp(rev, [0, .45, .5, 1], [1, -1, 1, -1]) + .02 * np.sin(27 * t), Rf=.03 * np.cos(23 * t)); in_hand(s, y, 'stick', 'R', .06, .02, rot=euler(np.r_[35.], np.r_[10.], np.r_[0.])); y.feel((0, 'resolve')); y.look((0, SUM)); s.camera((0, V(-.75, 1.75, 6.25), V(-1.42, .92, 3.75)), (s.dur, V(-.85, 1.65, 5.95), V(-1.42, .90, 3.75)), fov=36, focus=y); light(s, 1., blur=.4); [s.fx('scratch' if i % 2 else 'scratch2', a + i * .55, .55) for i in range(int((s.dur - a) / .55))]
@shot('line6', 1, off=1.0)
def ten_years(s):
    s.sign(sums(), on_path(SUM + V(.08, 0, .04), 1.46, .70), 1, track(s.t, [(0, .52), (.9, 1.)], 'lin')); s.camera((0, V(-1.32, 1.95, 5.05), SUM + V(.08, .6, .02)), (s.dur, V(-1.34, 1.80, 4.90), SUM + V(.08, .6, .02)), fov=36, focus=SUM + V(0, .6, 0)); s.near = (SUM + V(0, .6, 0), 1.2); light(s, .2, blur=.3); s.fx('scratch', .1, .7); s.fx('thud', .95, .8)
@shot('line7', mood='dread', amb='dead')
def you_got_one(s):   # the phone, the same words on his lips
    t = s.t; y = later(s, H + V(0, 0, .2), 6, worn=.6, tan=.8).on(); k = s.at('line7', 1) - .2; y.poses((0, P['easy']), (k - 1.2, P['easy']), (k - .7, side(pose(P['easy']), 'L', o=.20, u=.95, f=.24, e=.5, fo=0, fu=1, ff=.10, po=-.1, pu=0, pf=1, c=1, i=0, t=.85)), (k + .4, side(pose(P['easy']), 'L', o=.20, u=.95, f=.24, e=.5, fo=0, fu=1, ff=.10, po=-.1, pu=0, pf=1, c=1, i=0, t=.85)), (k + 1.3, P['easy'])); y.feel((0, 'hollow'), (k + .2, 'guilt')); y.look((0, V(-1.2, 1.7, 6)), (k - .6, H + V(.20, 1.02, .55)), (k + .9, V(-.8, 1.2, 5))); s.camera((0, V(-1.0, 1.74, 4.45), V(-1.34, 1.68, 2.4)), (s.dur, V(-1.05, 1.74, 4.05), V(-1.34, 1.68, 2.4)), fov=33, focus=y); light(s, 1.15, blur=1.); s.fx('heart', .6, .5); s.fx('heart', 1.8, .6)
@shot('line8', mood='rush', amb='dead')
def everything(s):   # he turns on the spot; the whole frozen evening turns with him
    t = s.t; y = later(s, H + V(0, 0, .2), 6, worn=.6, tan=.8).on(); y.turn[:] = np.radians(track(t, [(0, 20.), (s.dur, -70.)])); y.poses((0, pose(P['easy'], _u=.46))); y.feel((0, 'fear')); y.look((0, V(1, 2.2, 6)), (1.2, V(-3.5, 1.8, 4))); air(s, 3); frozen(s, 3, ('birds',)); a = np.linspace(.35, -.55, 6); s.camera(*[(float(i / 5 * s.dur), V(-1.35 + 2.0 * np.sin(q), 1.45, 2.5 + 2.0 * np.cos(q)), V(-1.35, 1.62, 2.5)) for i, q in enumerate(a)], fov=42, focus=y, ease='lin'); light(s, 1.1, blur=.6); s.fx('heart', .4, .7); s.fx('heart', 1.3, .8)
@shot('line8', word='leaf', off=-.2)
def leaf_moves(s): star(s, 3); air(s, 3); s.camera((0, V(-1.62, 1.72, 4.02), LEAF + V(.03, -.02, 0)), (s.dur, V(-1.72, 1.74, 3.90), LEAF + V(.01, -.02, 0)), fov=30, focus=LEAF, breathe=.5); light(s, .5, blur=2.); s.fx('tock', .5, .9)
@shot('line8', word='dog', off=-.25)
def dog_moves(s): frozen(s, 3, ('dog', 'ball', 'air')); s.camera((0, V(-1.30, .95, 6.55), V(.02, 1.18, 4.75)), (s.dur, V(-1.20, .94, 6.4), V(.02, 1.18, 4.75)), fov=30, focus=V(-.2, 1.1, 4.8)); light(s, .8, blur=.9); s.fx('tock', .2, .9)
@shot('line8', 1)
def and_mila(s):   # the slowest zoom of the film
    frozen(s, 3, ('mila', 'kite', 'stones', 'birds')); y = later(s, V(-1.55, 0, -4.2), 178, worn=.6).on(); y.poses((0, P['easy'])); y.look((0, mila_at(3) + V(0, .8, 0))); s.camera((0, V(-1.05, 1.35, -1.2), V(1.0, 2.55, -13.6)), (s.dur, V(-1.05, 1.40, -1.5), V(1.3, 2.75, -13.6), 26), fov=40, focus=V(*mila_at(3)), ease='io'); light(s, .5, blur=.3); s.fx('subdrop', .1, .9); s.fx('heart', .8, .8); s.fx('heart', 1.7, .9)
@shot('fall1', mood='void', amb='wind')
def jumping(s): r = frozen(s, 3, ('mila', 'kite', 'stones')); s.camera((0, V(*B(1.75, 4.6, 2.05)), V(*B(.42, 1.6, 3.10))), (s.dur, V(*B(1.35, 4.2, 2.2)), V(*B(.42, 1.6, 3.10))), fov=34, focus=r['mila']); light(s, 1., blur=.6)
@shot('fall1', 1)
def for_kite(s): kite(s, 3); frozen(s, 3, ('air',)); s.camera((0, V(*B(.4, 1.9, 3.6)), V(*(KITE + V(0, -.2, 0)))), (s.dur, V(*B(.3, 1.8, 3.3)), V(*(KITE + V(.1, .1, 0)))), fov=42, focus=V(*KITE)); light(s, .8, blur=.3); s.fx('cloth', .3, .4)
@shot('fall2', mood='dread', amb='wind')
def walks_up(s):
    s.floor = floor_; y = later(s, V(0, 0, 0), worn=.65, tan=.8); a, b, c = B(-3.9, .15), B(-2.0, .30), B(-.35, .55); y.poses((0, P['easy'])); y.walk([(a[0], a[2]), (b[0], b[2]), (c[0], c[2])], start=-.8, speed=.62); r = frozen(s, 3, ('mila', 'stones')); y.look((0, r['mila'])); y.feel((0, 'doubt'), (1.3, 'fear')); s.camera((0, V(*B(1.75, -.35, 2.95)), V(*B(-1.3, .5, 2.55))), (s.dur, V(*B(1.55, -.35, 2.95)), V(*B(-.9, .7, 2.55))), fov=40, focus=y); light(s, .9, blur=.4); [s.fx('step', x, .7) for x in np.arange(.2, s.dur, .72)]
@shot('fall2', 1)
def on_nothing(s): r = frozen(s, 3, ('mila', 'stones')); f = mila_at(3); s.camera((0, V(*B(1.05, 3.1, 2.95)), f + V(0, .62, 0)), (s.dur * .75, V(*B(.95, 2.75, 2.62)), f + V(0, .02, 0)), (s.dur + .5, V(*B(.93, 2.70, 2.60)), f + V(0, -.02, 0)), fov=34, focus=f + V(0, .1, 0)); light(s, .8, blur=.8); s.fx('subdrop', 1.0, .9)
@shot('fall3', mood='void', amb='dead')
def stone_broke(s): frozen(s, 3, ('mila', 'stones')); s.camera((0, V(*B(1.25, 3.3, 1.55)), V(*B(.24, 1.38, 1.72))), (s.dur, V(*B(1.05, 3.0, 1.60)), V(*B(.24, 1.38, 1.74))), fov=33, focus=V(*B(.24, 1.38, 1.75))); s.near = (B(.28, 1.4, 1.8), 1.2); light(s, .5, blur=.8); s.fx('crack', .1, .6)
@shot('fall3', word='string', off=-.2)
def string_snapped(s): r = frozen(s, 3, ('mila',)); s.camera((0, V(*B(-.62, 3.40, 3.55)), V(*B(.18, 1.62, 3.58))), (s.dur, V(*B(-.52, 3.15, 3.58)), V(*B(.17, 1.62, 3.60))), fov=31, focus=V(*B(.12, 1.62, 3.75))); light(s, .8, blur=.9); s.fx('snap', .15, .8)
@shot('fall3', 1)
def is_falling(s):   # around her; her face does not know it yet
    r = frozen(s, 3, ('mila', 'stones')); k = np.linspace(0, 1, 6); keys = [(float(q * s.dur), V(*B(.29 + 2.7 * np.sin(-.55 + 1.05 * q), 1.55 + 2.7 * np.cos(-.55 + 1.05 * q), 3.25 - .25 * q)), V(*B(.29, 1.55, 3.18))) for q in k]; s.camera(*keys, fov=33, focus=r['mila'], ease='lin'); light(s, 1.1, blur=.8); s.fx('subdrop', s.at('fall3', 1) + 1.4, .9)
@shot('you7', mood='none', amb='dead')
def nonono(s):
    t = s.t; y = later(s, B(.05, .55), yaw(OUT) + 10, worn=.65, tan=.8).on(); m = mila(s, 3); y.poses((0, pose(P['headhands'], _o=.40, _u=1.0, _f=.16)), (.4, pose(P['headhands'], _o=.325, _u=1.10, _f=.12))); y.say('you7', s.at('you7'), hands=False); y.f['smile'] = np.minimum(y.f['smile'], -.7); y.f['wide'] = np.minimum(y.f['wide'], -.7); y.look((0, m)); s.camera((0, V(*B(.95, 2.75, 3.15)), V(*B(.03, .60, 2.72))), (s.dur, V(*B(.80, 2.45, 3.05)), V(*B(.03, .60, 2.72))), fov=33, focus=y, shake=.05); light(s, 1.2, blur=.8); s.fx('gasp', .1, .6)
@shot('you7', 1)
def screams(s):   # he reaches over the gap; she is just out of reach
    t = s.t; y = later(s, B(.24, 1.02), yaw(OUT) + 8, worn=.65, tan=.8).on(); r = frozen(s, 3, ('mila', 'stones')); y.poses((0, pose(P['push'], cp=22)), (.3, pose(P['reach'], cp=16))); y.say('you7', s.at('you7'), hands=False, k=1.2); y.look((0, r['mila'])); s.camera((0, V(*B(3.0, 2.6, 3.05)), V(*B(.35, 1.30, 2.75))), (s.dur, V(*B(2.7, 2.4, 3.0)), V(*B(.35, 1.30, 2.75))), fov=36, focus=y, shake=.08); light(s, 1., blur=.5)
@shot('fall4', mood='dread', amb='wind')
def two_metres(s):   # past her, straight down
    r = frozen(s, 3, ('mila', 'stones')); f = mila_at(3); s.camera((0, V(*(B(-.25, 1.50, 5.05))), V(*B(.29, 1.75, 3.0))), (s.dur, V(*(B(-.15, 1.40, 4.55))), V(*B(.36, 1.95, 1.4))), fov=46, focus=[(0, r['mila']), (1.2, V(*B(.3, 2.0, .3)))], roll=track(s.t, [(0, 0.), (s.dur, 7.)])); light(s, .7, blur=.4); s.fx('whoosh', .3, .5)
@shot('fall4', 1)
def rocks(s): frozen(s, 3, ('stones',)); s.camera((0, V(*B(.35, 4.35, .60)), V(*B(.42, 1.9, .27))), (s.dur, V(*B(.35, 3.8, .66)), V(*B(.42, 1.9, .32))), fov=38, focus=V(*B(.42, 1.9, .2))); s.near = (B(.4, 1.9, .3), 1.4); light(s, .3, blur=.6); s.fx('impact' if False else 'boom', .35, .7)
@shot('fall5', mood='tender', amb='wind')
def walked_past(s):   # year one, again: happy, on the river, and above him, small, she
    s.floor = water; y = s.person('you', worn=.1); y.walk([(2.6, -6.4), (2.2, -9.5), (1.6, -13)], start=-2, speed=.60); y.feel((0, 'joy')); y.look((0, y.root + V(1.2, 1.0, -3))); d = Duck(s, (0, 0, 0)); d.walk([(3.25, -6.0), (2.9, -9.5), (2.2, -13)], start=-2, speed=.60); r = frozen(s, 1, ('mila', 'kite', 'stones')); s.camera((0, V(3.7, .55, -4.2), V(1.95, 1.45, -12)), (s.dur, V(3.75, .62, -4.6), V(1.9, 1.75, -13)), fov=44, focus=[(0, y), (1.8, V(*mila_at(1)))]); light(s, .4, blur=.4, calm=.97)
@shot('fall5', 1)
def whole_time(s): y = later(s, V(1.95, 0, -12.6), 190, worn=.65, tan=.8); y.root[:, 1] = 0.; y.poses((0, pose(P['easy'], np=-24, cp=-6))); r = frozen(s, 3, ('mila', 'stones')); y.look((0, r['mila'])); y.feel((0, 'ache')); s.camera((0, V(3.5, .38, -10.2), V(1.65, 1.75, -13.8)), (s.dur, V(3.4, .34, -10.0), V(1.65, 1.95, -13.8)), fov=46, focus=y); light(s, .6, blur=.3, calm=.98); s.fx('heart', .5, .6); s.fx('heart', 1.6, .6)
