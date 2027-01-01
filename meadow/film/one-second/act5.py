"""The second ends. The world goes on, and somebody is still talking on the phone."""
from place import *
from act4 import embrace, by_hill
SPOT = B(.10, 2.55, .0)   # where they land, below the bridge
def burst(s, n=900, at=None, start=0., up=3.4, seed=3, spread=1., hill=0.):   # leaves thrown up that rain down again. hill: they come off the top of the hill, the middle ones highest
    t = np.clip(s.t - start, 0, None)[:, None]; g = np.random.default_rng(seed); c = B(.35, 1.9, .55) if at is None else at; a = g.uniform(0, 6.283, n); r = g.uniform(.1, 1., n) ** .5; v = np.stack([np.cos(a) * r * 2.0 * spread, g.uniform(.35, 1., n) * up, np.sin(a) * r * 2.0 * spread], -1); p0 = c + np.stack([np.cos(a) * r * .8, g.uniform(-.5, .5, n), np.sin(a) * r * .8], -1); drag = 1.7
    if hill: r = g.uniform(0, 1., n) ** .5; p0 = c + np.stack([np.cos(a) * r * 1.35, .10 * g.random(n) - hill * r * r, np.sin(a) * r * 1.35], -1); v = np.stack([np.cos(a) * r * 2.6 * spread, up * (1.15 - .75 * r) * g.uniform(.25, 1., n), np.sin(a) * r * 2.6 * spread], -1)
    q = (1 - np.exp(-drag * t)) / drag; fall = .95 * (t - q); p = p0[None] + v[None] * q[..., None] - fall[..., None] * V(0, 1, 0) + np.stack([.12 * np.sin(2.4 * t + a), 0 * t + 0 * a, .12 * np.cos(2.1 * t + a * 2)], -1) * np.minimum(t, 1)[..., None]; p[..., 1] = np.maximum(p[..., 1], .02 + .10 * g.random(n)); w = 5.5 * t + a * 3
    d = np.stack([np.cos(w), np.sin(w * .8), np.sin(w)], -1); nn = np.stack([np.sin(w * .7), np.cos(w), np.cos(w * .9)], -1); d = norm(d); nn = norm(nn - (nn * d).sum(-1, keepdims=True) * d + 1e-4); return s.fly(p, g.uniform(.085, .135, n), d, nn, np.clip(g.normal(1.24, .2, n), .5, 1.49))
def litter(s, n=2600, at=None, r=1.9, seed=6):   # the hill, thrown apart
    g = np.random.default_rng(seed); a, q = g.uniform(0, 6.283, n), g.random(n) ** .6 * r; c = B(.35, 2.3) if at is None else at; x, z = c[0] + np.cos(a) * q * 1.1, c[2] + np.sin(a) * q; y = np.maximum(s.film.ground(x, z), .0) + .03 + .22 * np.maximum(0, 1 - q / r) * g.random(n); d, nn = ortho(g.normal(size=(n, 3)) * V(1, .3, 1), V(0, 1, 0) + g.normal(size=(n, 3)) * .4); return s.fly(np.stack([x, y, z], -1), g.uniform(.085, .135, n), d, nn, np.clip(g.normal(1.24, .2, n), .5, 1.49))
def old(s, at, turn=0., **k): return s.person('old', at, turn=turn, **{'worn': 1., 'tan': .9, **k})
def bare(s): s.set(bare=.94, wind=1.)

@shot('end1', mood='none', amb='dead')
def eyes_closed(s):
    t = s.t; y, m = embrace(s); y.feel((0, 'tender')); y.f['open'][:] = track(t, [(0, .45), (.7, .05)]); y.blink = False; y.look((0, V(*B(1.25, 3.6, 1.95)))); m.look((0, y), w=.8); s.camera((0, V(*B(1.26, 2.98, 2.04)), V(*B(.62, 1.60, 1.96))), (s.dur, V(*B(1.18, 2.74, 2.04)), V(*B(.63, 1.60, 1.97))), fov=30, focus=y); light(s, 1.1, blur=1.1); s.set(exposure=track(t, [(0, .75), (s.dur, .30)]), vignette=.6); s.fx('heart', .4, .8); s.fx('heart', 1.4, .9)
@shot('end1', 1)
def and_then(s): s.set(black=1.); s.camera((0, V(*B(.6, 5, 2)), V(*B(.3, 1.5, 1.5))), fov=36, focus=3.); s.fx('heart', .1, 1.)
@shot('mila2', off=-3.6, mood='rush', amb='evening', tag='_burst')
def boom(s):   # ten years of silence end in one second
    t = s.t; hit = .34; y, m = embrace(s); down = np.where(t < .10, 0, 7.5 * np.clip(t - .10, 0, .50) ** 2); y.root = y.root - down[:, None] * V(0, 1, 0); m.root = m.root - down[:, None] * V(0, 1, 0); m.tilt = None; m.feel((0, 'shock')); m.f['gape'][:] = .04; y.f['open'][:] = .06; y.blink = False; y.look((0, V(*B(1.25, 3.6, 1.5)))); y.seen[:] = m.seen[:] = t < hit + .16; bare(s); burst(s, 3200, at=B(.42, 1.98, 1.0), up=6.4, start=hit, spread=1.2, hill=.75); stones(s, 10); kite(s, 10, string=False); air(s, 10); s.camera((0, V(*B(.9, 6.8, 1.55)), V(*B(.35, 1.6, 1.55))), (s.dur, V(*B(.9, 7.4, 1.70)), V(*B(.35, 1.6, 1.75))), fov=40, focus=V(*B(.3, 1.8, 1.2)), shake=.55 * np.exp(-np.clip(t - hit, 0, 9) * 3.2) * (t > hit)); light(s, .8, blur=.2); s.set(white=.85 * np.exp(-np.clip(t - hit, 0, 9) * 7) * (t > hit)); s.fx('swoosh', .0, 1.); s.fx('boom', hit, 1.); s.fx('smash', hit + .03, .8); s.fx('splash', hit + .2, .8); s.fx('flock', hit + .15, .8); s.fx('wind', 0, .8)
@shot('mila2', off=-1.7, tag='_rain')
def leaf_rain(s): bare(s); burst(s, 700, at=B(.3, 2.2, .3), start=-1.1, up=4.2); litter(s); s.camera((0, V(*B(.95, 5.0, .75)), V(*B(.25, 2.3, .65))), (s.dur, V(*B(.85, 4.6, .72)), V(*B(.25, 2.3, .55))), fov=36, focus=V(*B(.2, 2.4, .4)), shake=.05); light(s, .9, blur=.4); s.fx('water', 0, .5); s.fx('thud', .15, .5)
def pair(s, my=(-1, 'shock'), top=None):   # the two of them sitting in leaves
    a, b = SPOT + V(*(ALONG * .42)), SPOT - V(*(ALONG * .38)); g = max(float(s.film.ground(a[0], a[2])), .02) + .10; y = old(s, V(a[0], g, a[2]), yaw(OUT) - 26); m = s.person('mila', V(b[0], g + .06, b[2]), turn=yaw(OUT) + 26); y.poses((0, P['floor'])); m.poses((0, P['floor'])); y.look((0, m), w=.62); m.look((0, y), w=.62); litter(s); bare(s); g = np.random.default_rng(2); h = [(y, V(.06, 1.30, .05)), (y, V(-.12, 1.27, .10)), (m, V(.05, 1.34, .02)), (m, V(-.10, 1.30, .08))]
    for i, (p, q) in enumerate(h): o = Thing(s, 'leaf'); s.later(lambda o=o, p=p, q=q, i=i: o.at(p.spot(HEAD, q * V(1, .99, 1)), euler(np.r_[70. + 9 * i], np.r_[80. * i], np.r_[0.]), .13))
    return y, m
@shot('mila2', off=-.15)
def whoa(s):   # out of the leaves, like a jack-in-the-box
    t = s.t; y, m = pair(s); m.feel((-1, 'shock'), (1.0, 'curious')); m.say('mila2', s.at('mila2'), hands=False); m.root[:, 1] -= .75 * (1 - EASE['back'](np.clip(t / .32, 0, 1))); m.poses((0, pose(P['floor'], _o=.34, _u=.95, _f=.14, _e=.5, _fo=.4, _fu=1, _ff=.1, _c=.05)), (.7, pose(P['floor'], _o=.34, _u=.95, _f=.14, _e=.5, _fo=.4, _fu=1, _ff=.1, _c=.05)), (1.1, P['floor'])); y.seen[:] = 0; burst(s, 160, at=V(*(m.root[-1] + V(0, .2, 0))), up=2.2, spread=.7); m.look((0, V(*B(.2, 6, 1.2))), (.9, y), w=.7); e = m.root[-1]; s.camera((0, e + V(*(OUT * 2.1 + ALONG * .45)) + V(0, .85, 0), e + V(0, .70, 0)), (s.dur, e + V(*(OUT * 1.85 + ALONG * .45)) + V(0, .82, 0), e + V(0, .70, 0)), fov=35, focus=m); light(s, 1.15, blur=.7); s.fx('pop', 0, .9); s.fx('swoosh', .02, .6)
@shot('mila2', 1)
def who_are_you(s):
    y, m = pair(s); m.feel((0, 'curious')); m.say('mila2', s.at('mila2'), hands=False); y.feel((0, 'awe')); c = SPOT; g = y.root[0, 1]; s.camera((0, V(c[0], g + .88, c[2]) + V(*(OUT * 2.8)), V(c[0], g + .74, c[2])), (s.dur, V(c[0], g + .88, c[2]) + V(*(OUT * 2.6)), V(c[0], g + .74, c[2])), fov=36, focus=y); light(s, 1.15, blur=.6); s.fx('cloth', .3, .4)
@shot('end2', mood='hope', amb='evening')
def the_river(s): y, m = pair(s); y.feel((0, 'awe')); y.look((0, V(4, 1.2, -9))); m.look((0, V(4, 1.0, -9))); s.set(calm=.1); s.camera((0, V(3.6, .34, -8.4), V(2.7, .16, -11)), (s.dur, V(3.65, .36, -7.6), V(2.8, .16, -10.6)), fov=40, focus=2.4); s.near = (V(3.2, .1, -9.8), 1.2); air(s, 10, moving=True); light(s, .2, blur=.5); s.fx('water', 0, 1.); s.fx('splash', .3, .4)
@shot('end2', 1)
def had_a_sound(s):   # he listens with his eyes closed
    t = s.t; y, m = pair(s); m.seen[:] = 0; y.feel((0, 'awe'), (.8, 'joy')); y.f['open'] = track(t, [(0, .9), (.5, .06), (1.7, .06), (2.0, .9)]); y.blink = False; y.f['wet'][:] = 1.; y.look((0, V(4, 1.2, -9))); e = y.root[-1]; s.camera((0, e + V(*(OUT * 1.75 + ALONG * .35)) + V(0, .92, 0), e + V(0, .78, 0)), (s.dur, e + V(*(OUT * 1.5 + ALONG * .32)) + V(0, .90, 0), e + V(0, .79, 0)), fov=34, focus=y); light(s, 1.2, blur=1.); s.fx('water', -.75, 1.); s.fx('water', 1.6, .55)
@shot('end3', mood='bounce', amb='evening')
def dog_lands(s):   # after ten years
    t = s.t; k = .42; u = np.clip(t / k, 0, 1); p = np.stack([-.05 + .75 * np.minimum(t, .9), 0 * t, 4.77 + 0 * t], -1); d = Dog(s, p, turn=76); g = floor_(p[:, 0], p[:, 2]); d.pos[:, 1] = g + .42 * (1 - u * u) + .10 * np.abs(np.sin(9 * np.clip(t - k, 0, None))) * np.exp(-2.5 * np.clip(t - k, 0, None)); d.set(pitch=track(t, [(0, -14.), (k, 14.), (k + .25, 0.)]), headp=track(t, [(0, -14.), (k, 10.), (k + .3, -6.)]), fl=track(t, [(0, -50.), (k, -8.), (k + .2, 0.)]), fr=track(t, [(0, -42.), (k, 0.)]), bl=track(t, [(0, 50.), (k, 26.), (k + .2, 0.)]), br=track(t, [(0, 42.), (k, 20.), (k + .2, 0.)]), tail=34 * np.sin(24 * t), ear=-40 * (1 - u)); q = t; b = np.stack([.52 + .6 * q, .66 + .30 * np.abs(np.cos(6 * q)) * np.exp(-1.6 * q), 4.95 + .25 * q], -1); s.thing('ball', b, euler(400 * q, 90 * q, 0 * q), 1.3); bare(s); air(s, 10, moving=True); s.camera((0, V(-.35, 1.10, 7.1), V(.15, .92, 4.8)), (s.dur, V(.0, 1.05, 6.9), V(.45, .84, 4.8)), fov=35, focus=V(.1, .9, 4.8), shake=.10 * np.exp(-np.clip(t - k, 0, 9) * 7) * (t > k)); light(s, .9, blur=.6); s.fx('thud', k, .7); s.fx('dog', k + .25, .9)
@shot('end3', word='ducks', off=-.2)
def ducks_scream(s):
    t = s.t; bare(s); g = np.random.default_rng(4)
    for i in range(3): a = i * 2.1 + .3; o = V(np.cos(a), 0, np.sin(a)) * V(1.3, 0, 1.2); d = Duck(s, (0, 0, 0)); d.fly(); d.pos = V(1.9, .15, -2.6) + o * .3 + np.outer(t, o * .55) + np.stack([0 * t, .72 * t + .05 * np.sin(20 * t + i), 0 * t], -1); d.turn[:] = np.arctan2(o[0], o[2]); d.set(headp=-10 + 16 * np.sin(30 * t + i))
    for k in range(30): u = g.random(4); a = u[0] * 6.28; v = V(np.cos(a) * (.4 + u[1]), 1.6 + 1.6 * u[2], np.sin(a) * (.4 + u[1])); s.thing('drop', V(1.8, .02, -2.5) + np.outer(t, v) - np.outer(4.9 * t * t, V(0, 1, 0)), None, .5 + .8 * u[3])
    s.camera((0, V(4.0, .85, -.3), V(1.75, .85, -2.7)), (s.dur, V(4.1, .85, -.2), V(1.75, 1.15, -2.7)), fov=42, focus=V(1.8, .8, -2.6), shake=.12); light(s, .9, blur=.4); s.fx('duck', 0, .9); s.fx('duck', .3, .8); s.fx('flock', .05, .9); s.fx('splash', .05, .6)
@shot('end3', 1)
def all_bare(s): bare(s); s.camera((0, V(-.9, 1.7, 9.2), V(-.3, 2.05, -4)), (s.dur, V(-.9, 2.4, 9.6), V(-.3, 2.35, -4)), fov=46, focus=8.); s.near = (V(-1, 1, 4), 2.); light(s, .2, blur=.12); s.fx('wind', .2, .6); s.fx('sadtrombone', 1.0, .35)
@shot('end3', 2)
def innocent(s):   # one leaf still sticks to his bill
    from act4 import bill, LEAFROT
    t = s.t; k = s.dur - .9; bare(s); d = Duck(s, V(*B(-.9, 1.24, CAP)), turn=yaw(OUT)); d.set(headp=track(t, [(0, -4.), (k, -4.), (k + .12, 26.), (k + .3, -10.)]), heady=track(t, [(0, 0.), (.5, 0.), (.65, 34.), (1.3, 34.), (1.5, -34.), (k, -34.), (k + .15, 0.)])); bill(s, d, 'leaf', .13, LEAFROT); s.camera((0, V(*B(-.65, 2.55, 2.50)), V(*B(-.88, 1.24, 2.42))), (s.dur, V(*B(-.68, 2.35, 2.48)), V(*B(-.88, 1.24, 2.42))), fov=29, focus=V(*B(-.9, 1.3, CAP + .2))); s.near = (B(-.9, 1.24, CAP + .1), .7); light(s, .9, blur=1.); s.fx('duck', k + .15, .8)
def abel_end(s): bench(s); a = s.person('abel', BENCH + V(0, .035, .16), turn=88); wear(s, a); s.thing('cane', BENCH + V(.10, .03, .60), euler(np.r_[-4.], np.r_[0.], np.r_[12.])); s.thing('bread', BENCH + V(.04, .455, -.42), ry(np.radians(np.r_[62.])), 1.15).seen[:] = 0; bare(s); return a
@shot('abel2')
def who(s):   # looks at his empty hand
    t = s.t; a = abel_end(s); g = side(P['sit'], 'L', o=.05, u=.62, f=.30, e=.4, fo=-.35, fu=.15, ff=1, po=-.2, pu=1, pf=0, c=.15, i=.1); a.poses((0, g)); a.say('abel2', s.at('abel2'), hands=False); a.poses((0, g)); a.look((0, BENCH + V(.40, .66, .10)), (s.at('abel2', 1) - .3, V(1.4, 1.25, -1.2))); s.camera((0, V(1.60, 1.40, -1.80), V(-.05, 1.34, -2.48)), (s.dur, V(1.48, 1.40, -1.86), V(-.05, 1.35, -2.48)), fov=35, focus=a); light(s, 1.15, blur=.8)
@shot('abel2', 1)
def ate_my_bread(s):   # a duck, with crumbs, behind him
    t = s.t; a = abel_end(s); a.poses((0, pose(P['sit'], Ro=.20, Ru=.92, Rf=.22, Re=.7, Rfo=.1, Rfu=1, Rff=0, Rpf=.6, Rc=1., Ri=.9, Rt=.8))); a.say('abel2', s.at('abel2'), hands=False); a.add(Rf=.04 * np.sin(14 * t)); a.look((0, V(2.2, 1.3, -1.2))); d = Duck(s, BENCH + V(.02, .425, -.46), turn=60, size=1.05); d.set(heady=track(t, [(0, -30.), (.9, -30.), (1.1, 30.)]), headp=-6); s.camera((0, V(1.90, 1.32, -2.15), V(-.08, 1.27, -2.66)), (s.dur, V(1.80, 1.32, -2.20), V(-.08, 1.27, -2.66)), fov=37, focus=a); light(s, 1.15, blur=.6); s.fx('duck', s.dur - .4, .6)
@shot('mila3', mood='tender', amb='evening')
def boy_from_path(s): y, m = pair(s); m.feel((0, 'curious')); m.say('mila3', s.at('mila3'), hands=False); m.add(nr=9); y.seen[:] = 0; e = m.root[0]; s.camera((0, e + V(*(OUT * 1.40 + ALONG * .95)) + V(0, .68, 0), e + V(0, .56, 0)), (s.dur, e + V(*(OUT * 1.22 + ALONG * .85)) + V(0, .67, 0), e + V(0, .57, 0)), fov=33, focus=m); light(s, 1.15, blur=.9)
@shot('mila3', 1)
def but_old(s):   # she points at his beard, from where she sits; he feels it himself
    t = s.t; y, m = pair(s); m.say('mila3', s.at('mila3'), hands=False); m.feel((0, 'playful')); m.poses((0, side(P['floor'], 'L', o=.30, u=.66, f=.24, e=.4, fo=.75, fu=.35, ff=.45, po=-.3, pu=-1, pf=0, c=1., i=-.03, t=.8))); m.add(Lu=.02 * np.sin(12 * t) * (t < .8)); m.look((0, y)); q = side(P['floor'], 'L', o=.10, u=.80, f=.26, e=.5, fo=-.45, fu=.75, ff=-.10, po=-.3, pu=0, pf=-1, c=.45, i=.35, t=.3); y.poses((0, P['floor']), (.35, P['floor']), (.75, q)); y.feel((0, 'curious'), (.6, 'doubt')); y.look((0, m), w=.55); y.add(np=8 * smooth(.5, .9, t))
    c = SPOT; g = y.root[0, 1]; s.camera((0, V(c[0], g + .92, c[2]) + V(*(OUT * 2.75)), V(c[0], g + .66, c[2])), (s.dur, V(c[0], g + .92, c[2]) + V(*(OUT * 2.60)), V(c[0], g + .67, c[2])), fov=36, focus=y); light(s, 1.15, blur=.6); s.fx('plink', .4, .6)
@shot('you5')
def on_the_phone(s): y, m = pair(s); m.seen[:] = 0; y.say('you5', s.at('you5'), hands=False); e = y.root[0]; s.camera((0, e + V(*(OUT * 1.55 - ALONG * .95)) + V(0, .90, 0), e + V(0, .78, 0)), (s.dur, e + V(*(OUT * 1.35 - ALONG * .85)) + V(0, .88, 0), e + V(0, .79, 0)), fov=33, focus=y); light(s, 1.2, blur=.9)
@shot('you5', 1)
def for_a_second(s): y, m = pair(s); y.say('you5', s.at('you5'), hands=False); m.feel((0, 'curious'), (.9, 'joy')); c = SPOT; g = y.root[0, 1]; s.camera((0, V(c[0], g + 1.05, c[2]) + V(*(OUT * 3.0)), V(c[0], g + .80, c[2])), (s.dur, V(c[0], g + 1.25, c[2]) + V(*(OUT * 3.5)), V(c[0], g + .85, c[2])), fov=38, focus=y); light(s, 1.1, blur=.4)
# ---- the phone
@shot('end4', mood='rush', amb='evening')
def the_phone(s):   # he remembers
    t = s.t; k = .15; y, m = pair(s); m.seen[:] = 0; y.feel((0, 'tender'), (k, 'shock')); y.look((0, m), (k, V(-1, 1.2, 2))); y.poses((0, P['floor']), (k + .55, P['floor']), (k + 1.1, pose(P['crouch'], cp=16))); e = y.root[0]; s.camera((0, e + V(*(OUT * 1.85)) + V(0, .94, 0), e + V(0, .80, 0)), (s.dur, e + V(*(OUT * 1.75)) + V(0, .98, 0), e + V(0, .92, 0)), fov=37, focus=y, shake=.06); light(s, 1.2, blur=.7); s.fx('gasp', k, .6)
@shot('end4', word='landed', off=-.75)
def five_years_ago(s): bare(s); phone(s, 5.2, on=1.); c = PHONE + V(0, .05, 0); r = np.random.default_rng(4); n = 26; p = PHONE + r.normal(size=(n, 3)) * V(.42, 0, .42) + V(0, .03, 0); d, nn = ortho(r.normal(size=(n, 3)) * V(1, .1, 1), V(0, 1, 0) + r.normal(size=(n, 3)) * .2); s.fly(p, r.uniform(.08, .12, n), d, nn, np.full(n, 1.3)); s.camera((0, c + V(.55, .62, 1.05), c), (s.dur, c + V(.42, .50, .82), c), fov=36, focus=c); s.near = (c, .8); light(s, .3, blur=1.)
@shot('end4', 1)
def still_talking(s):   # he runs, with leaves in his beard
    s.floor = floor_; y = old(s, V(0, 0, 0)); y.walk([(-2.3, -5.4), (-1.7, -1.5), (-1.40, 2.1)], start=-.6, speed=2.6, run=True); y.feel((0, 'fear')); y.look((0, PHONE + V(0, .2, 0)), w=.5); bare(s); air(s, 10, moving=True); phone(s, 5.2); s.camera((0, V(-.95, .82, 3.9), V(-1.55, 1.12, 0)), (s.dur, V(-.95, .80, 4.0), V(-1.38, 1.10, 1.4)), fov=38, focus=y, shake=.06); light(s, 1., blur=.5); [s.fx('step2', x, .8) for x in np.arange(.1, s.dur, .31)]
@shot('end4', word='talking', off=.25)
def hand_on_phone(s):   # his hand comes into the picture
    t = s.t; bare(s); phone(s, 5.2, on=1.); c = PHONE + V(0, .05, 0); y = old(s, PHONE + V(-.12, 0, -.50), 6).on(); y.poses((0, pose(P['kneel'], cp=20))); y.root[:, 2] -= 1.0 * (1 - smooth(0, .35, t)); y.pin('R', c + V(-.03, .06, -.05) + (1 - smooth(.3, .75, t))[:, None] * V(-.05, .45, -.35), norm(V(.25, -.35, 1)), V(0, -1, 0)); y.look((0, c)); s.camera((0, c + V(.30, .40, 1.0), c + V(-.02, .10, -.10)), (s.dur, c + V(.26, .36, .92), c + V(-.02, .12, -.10)), fov=38, focus=c); s.near = (c + V(0, .2, -.2), 1.); light(s, .7, blur=.9); s.fx('step2', .1, .7); s.fx('cloth', .4, .5)
def pick_up(s, y, on=1.): return held_phone(s, y, on=on)
@shot('mum3', mood='tender', amb='evening')
def are_you_there(s):   # the phone in two hands
    t = s.t; y = old(s, PHONE + V(-.22, 0, -.52), 14).on(); q = pose(P['kneel'], _o=.05, _u=.62, _f=.36, _e=.3, _fo=-.1, _fu=.8, _ff=.5, _po=-.4, _pu=.4, _pf=-.8, _c=.4, cp=14, np=8); y.poses((0, q)); o = held_phone(s, y, on=1.); y.feel((0, 'fear'), (.9, 'ache')); y.look((0, PHONE + V(-.10, .86, -.05))); bare(s); s.camera((0, V(-.55, 1.12, 4.35), V(-1.33, 1.08, 2.3)), (s.dur, V(-.65, 1.12, 4.0), V(-1.33, 1.10, 2.3)), fov=34, focus=y); light(s, 1.2, blur=.9)
def ear(s, turn=6., cam=(V(-.72, 1.74, 4.35), V(-.80, 1.74, 4.0)), who='old', fov=33, look=V(-.9, 1.7, 6), **k):
    y = old(s, H + V(0, 0, .1), turn).on(); y.poses((0, P['phone'])); held_phone(s, y); y.look((0, look)); bare(s); s.camera((0, cam[0], V(-1.36, 1.68, 2.4)), (s.dur, cam[1], V(-1.36, 1.69, 2.4)), fov=fov, focus=y); light(s, 1.2, blur=1.); return y
@shot('mum3', 1)
def quiet_second(s): y = ear(s); y.feel((0, 'ache')); y.f['tear'][:] = track(s.t, [(0, 0.), (s.dur, .8)]); y.f['wet'][:] = 1.
@shot('you6')
def i_am_here(s): y = ear(s, cam=(V(-1.02, 1.74, 4.05), V(-1.06, 1.74, 3.85))); y.say('you6', s.at('you6'), hands=False); y.f['wet'][:] = 1.
@shot('you6', 1)
def i_am_listening(s): y = ear(s, turn=-4, cam=(V(-1.72, 1.72, 4.0), V(-1.66, 1.73, 3.72)), look=V(-1.6, 1.75, 6)); y.say('you6', s.at('you6'), hands=False); y.f['wet'][:] = 1.; y.f['tear'][:] = .8; s.fx('chimes', .5, .4)
@shot('mum4', mood='hope')
def that_is_new(s): y = ear(s, cam=(V(-.85, 1.76, 4.1), V(-.90, 1.76, 3.95))); y.feel((0, 'joy')); y.f['wet'][:] = 1.; y.f['tear'][:] = .9; y.add(cp=2 * np.sin(9 * s.t) * np.exp(-s.t))
def mum_bridge(s, s0=1.6, turn=None, walking=True):
    m = s.person('mum', B(s0, .0), turn=yaw(-ALONG)); s.floor = floor_
    if walking: a, b = B(s0 + 1.4, .1), B(s0 - 3.0, .1); m.poses((0, P['phone'])); m.walk([(a[0], a[2]), (b[0], b[2])], start=-3, speed=.75, arms=dict(R=0)); held_phone(s, m)
    m.on(floor_); return m
@shot('mum4', 1)
def on_the_bridge(s):   # he turns: there she comes
    t = s.t; k = .5; y = old(s, H + V(0, 0, .1), 6).on(); y.turn[:] = np.radians(track(t, [(0, 6.), (k, 6.), (k + .8, 172.)])); y.poses((0, P['phone']), (k + .9, P['phone']), (k + 1.6, P['easy'])); held_phone(s, y); m = mum_bridge(s, 1.8); m.feel((0, 'joy')); y.look((0, V(-.9, 1.7, 6)), (k, m)); bare(s); birds(s, V(-2, 7.5, -24), t=t); s.camera((0, V(-.98, 1.52, 5.6), V(-.35, 1.95, -6)), (s.dur, V(-.95, 1.60, 5.0), V(-.05, 2.15, -8)), fov=30, focus=[(0, y), (k + .9, V(*B(1.6, 0, 2.4)))]); light(s, .5, blur=.55); s.fx('swish', k + .1, .3)
@shot('end5', mood='wonder', amb='evening')
def ten_years(s):   # he runs up the bridge. She sees a beard, holes, leaves, and then him
    t = s.t; s.floor = floor_; y = old(s, V(0, 0, 0)); a, b, c = B(-4.2, .0), B(-2.2, .05), B(-.62, .05); y.poses((0, P['stand'])); y.walk([(a[0], a[2]), (b[0], b[2]), (c[0], c[2])], start=-.6, speed=2.0, run=True); y.feel((0, 'joy')); m = s.person('mum', B(.05, .05), turn=yaw(-ALONG)); m.on(floor_); m.poses((0, pose(P['easy'])), (.9, pose(P['headhands'], _u=.86))); m.feel((0, 'curious'), (.9, 'shock'), (1.6, 'tender')); m.look((0, y)); y.look((0, m)); bare(s); s.camera((0, V(*B(-.9, 4.6, 2.75)), V(*B(-.95, .1, 2.35))), (s.dur, V(*B(-.6, 3.9, 2.75)), V(*B(-.5, .1, 2.35))), fov=36, focus=m); light(s, .9, blur=.5); [s.fx('step2', x, .7) for x in np.arange(.1, 1.3, .34)]
@shot('end5', word='nobody', off=.05, music=1.3)
def she_sees(s):   # her face, when she finds her boy behind the beard
    t = s.t; s.floor = floor_; m = s.person('mum', B(.05, .05), turn=yaw(-ALONG)).on(floor_); y = old(s, B(-.70, .05), yaw(ALONG)).on(floor_); y.poses((0, P['easy'])); y.look((0, m)); y.feel((0, 'tender')); m.poses((0, pose(P['headhands'], _u=.86)), (.9, pose(P['headhands'], _u=.86)), (1.5, P['open'])); m.feel((0, 'shock'), (.7, 'awe'), (1.3, 'tender')); m.f['wet'][:] = smooth(.8, 1.6, t); m.look((0, y)); bare(s)
    s.camera((0, V(*B(-1.12, .98, 2.80)), V(*B(.02, .06, 2.66))), (s.dur, V(*B(-1.00, .92, 2.80)), V(*B(.03, .06, 2.68))), fov=34, focus=m); light(s, 1.15, blur=1.1); s.fx('gasp', .05, .4)
def big_hug(s):   # she holds him: both her hands on his back, his arms around her, cheek to cheek
    y = old(s, B(-.17, .00), yaw(ALONG)).on(floor_); m = s.person('mum', B(.17, .15), turn=yaw(-ALONG)).on(floor_); h = pose(P['easy'], cp=7, _c=.2, _i=.15); y.poses((0, pose(h, cr=-6, nr=-15, np=8))); m.poses((0, pose(h, cr=-6, nr=-15, np=5)))
    for p, q, up, deep in ((m, y, .74, .125), (y, m, .64, .100)):
        f = norm(q.root[0] - p.root[0]); left = V(f[2], 0, -f[0]); [p.pin(n, q.root + V(0, up + .05 * (d > 0), 0) + f * deep + left * (d * .075), norm(-left * (d * .85) + f * .15 + V(0, .28, 0)), -f) for n, d in (('L', 1), ('R', -1))]
    y.f['open'][:] = .06; m.f['open'][:] = .08; y.blink = m.blink = False; w = 2.0 * np.sin(1.5 * s.t); sink = smooth(.5, 1.3, s.t); sigh = smooth(2.1, 2.7, s.t) * (1 - smooth(2.7, 3.7, s.t)); y.add(hr=.5 * w, cr=.5 * w, hy=-.022 * sink, cp=3 * sink - 3 * sigh, nr=-4 * sink); m.add(hr=-.5 * w, cr=-.5 * w, hy=-.018 * sink, cp=2 * sink - 2.5 * sigh, nr=-3.5 * smooth(2.5, 3.4, s.t)); bare(s); return y, m

@shot('end5', 1, music=2.4)
def one_second(s): y, m = big_hug(s); y.feel((0, 'tender')); m.feel((0, 'tender')); y.f['open'][:] = .06; m.f['open'][:] = .08; y.f['wet'][:] = 1.; m.f['wet'][:] = 1.; s.camera((0, V(*B(-1.72, .78, 2.78)), V(*B(.03, .09, 2.58))), (s.dur, V(*B(-1.54, .64, 2.80)), V(*B(.05, .09, 2.62))), fov=33, focus=m); light(s, 1.1, blur=.8); s.fx('heart', .8, .4); s.fx('chimes', .4, .5)
@shot('end6', mood='hope', amb='evening', music=1.2)
def dinner(s):   # home: Mum, you, a duck, a dog
    t = s.t; s.floor = floor_; m = s.person('mum'); y = old(s, V(0, 0, 0)); d = Duck(s, (0, 0, 0)); P0 = lambda dx: [(-3.0 + dx, -8.5), (-1.85 + dx, -3), (-1.5 + dx, 1), (-1.45 + dx, 8)]; m.poses((0, P['easy'])); y.poses((0, P['easy'])); m.walk(P0(.30), start=-5, speed=.62); y.walk(P0(-.32), start=-5, speed=.62, phase=.2); d.walk(P0(.82), start=-5, speed=.62); m.look((0, y)); y.look((0, m)); m.feel((0, 'joy')); y.feel((0, 'joy')); g = Dog(s, (0, 0, 0)); a = 3.2 * t; g.pos = V(-1.75, 0, 1.4) + np.stack([.2 * np.sin(a * .5), 0 * t, .9 * t], -1); g.pos[:, 1] = floor_(g.pos[:, 0], g.pos[:, 2]) + .07 * np.abs(np.sin(9 * t)); g.turn[:] = np.radians(12); r = np.sin(18 * t); g.set(fl=r * 36, fr=r * 32, bl=-r * 36, br=-r * 32, tail=30 * np.sin(20 * t)); bare(s); birds(s, V(-3, 8, -26), t=t); s.camera((0, V(-.85, 1.35, 5.6), V(-1.55, 1.25, -.5)), (s.dur, V(-.85, 1.85, 7.0), V(-1.5, 1.35, -.5)), fov=40, focus=m); light(s, .7, blur=.35); s.fx('dog', .4, .5)
@shot('end6', 1)
def early(s):   # from behind, into the last sun
    t = s.t; s.floor = floor_; m = s.person('mum'); y = old(s, V(0, 0, 0)); d = Duck(s, (0, 0, 0)); Q = lambda dx: [(-1.55 + dx, 2.2), (-1.7 + dx, -2), (-2.8 + dx, -7)]; m.poses((0, P['easy'])); y.poses((0, P['easy'])); m.walk(Q(.34), start=-3, speed=.58); y.walk(Q(-.28), start=-3, speed=.58, phase=.2); d.walk(Q(.80), start=-3, speed=.58); m.look((0, y), w=.8); y.look((0, m), w=.8); s.later(lambda: None); bare(s); birds(s, V(-3, 8, -26), t=t); s.camera((0, V(-1.0, 1.15, 5.0), V(-1.6, 1.55, -4)), (s.dur, V(-1.0, 1.35, 5.3), V(-1.6, 1.75, -4)), fov=40, focus=y); light(s, .3, blur=.25); s.fx('townbell', .3, .5)
@shot('mum5', mood='town')
def calls_mila(s):
    t = s.t; m = s.person('mum', V(-1.15, 0, 1.0), turn=150).on(); y = old(s, V(-1.75, 0, 1.15), 165).on(); w = side(P['easy'], 'L', o=.36, u=1.08, f=.16, e=.9, fo=.3, fu=1, ff=.1, po=0, pu=0, pf=1, c=.05, i=.03, t=0); m.turn[:] = np.radians(40); y.turn[:] = np.radians(25); m.poses((0, w)); m.say('mum5', s.at('mum5'), hands=False); m.poses((0, w)); m.add(Lfo=.5 * np.sin(12 * t)); m.look((0, V(3.0, 2.2, 6))); y.look((0, V(3.0, 2.0, 6))); y.feel((0, 'joy')); bare(s); s.camera((0, V(-.35, 1.62, 3.55), V(-1.38, 1.60, 1.1)), (s.dur, V(-.42, 1.62, 3.35), V(-1.38, 1.61, 1.1)), fov=36, focus=m); light(s, 1.15, blur=.7)
@shot('mum5', 1)
def before_cold(s):   # Mila on the grass, winding up her kite
    t = s.t; m = s.person('mila', V(.75, 0, 1.9), turn=-30).on(); m.poses((0, pose(P['kneel'], _u=.50, _f=.26, _c=.5, cp=8))); m.feel((0, 'joy')); m.look((0, V(-1.2, 1.5, 1.1))); s.thing('kite', V(1.12, floor_(1.12, 2.15) + .22, 2.15), euler(np.r_[-62.], np.r_[30.], np.r_[10.]), .9); y = old(s, V(-1.75, 0, 1.15), 80).on(); u = s.person('mum', V(-1.15, 0, .85), turn=70).on(); u.poses((0, P['easy'])); y.poses((0, P['easy'])); y.look((0, m)); u.look((0, m)); u.feel((0, 'joy')); y.feel((0, 'joy')); bare(s); s.camera((0, V(2.35, 1.15, 3.9), V(.45, .92, 1.7)), (s.dur, V(2.25, 1.15, 3.7), V(.42, .94, 1.7)), fov=36, focus=m); light(s, 1.05, blur=.6)
def mila_end(s):
    m = s.person('mila', V(-1.05, 0, 2.5), turn=10).on(); return m
def kite_down(s): s.thing('kite', V(-.42, floor_(-.42, 2.55) + .24, 2.55), euler(np.r_[-58.], np.r_[-20.], np.r_[12.]), .9)
@shot('mila4', mood='town')
def coming(s): m = mila_end(s); m.poses((0, P['easy'])); m.say('mila4', s.at('mila4'), hands=False); kite_down(s); m.look((0, V(-1.6, 1.5, 7))); m.add(hy=.03 * np.abs(np.sin(8 * s.t))); bare(s); air(s, 10, moving=True); s.camera((0, V(-.75, 1.28, 4.6), V(-1.02, 1.28, 2.5)), (s.dur, V(-.80, 1.28, 4.45), V(-1.02, 1.29, 2.5)), fov=34, focus=m); light(s, 1.15, blur=.8)
@shot('mila4', 1)
def just_one_second(s):   # one finger up. Exactly like you, seven minutes ago
    t = s.t; k = s.word('mila4', 'one') - .10; m = mila_end(s); m.poses((0, P['easy'])); m.say('mila4', s.at('mila4'), hands=False); q = side(pose(P['easy']), 'L', o=.455, u=1.05, f=.20, e=.5, fo=0, fu=1, ff=.10, po=-.1, pu=0, pf=1, c=1, i=0, t=.85); m.poses((0, P['easy']), (k - .1, P['easy']), (k + .18, q, 'back')); kite_down(s); m.look((0, V(-1.0, 1.35, 7))); bare(s); air(s, 10, moving=True); s.camera((0, V(-.95, 1.36, 4.4), V(-1.04, 1.34, 2.5)), (k, V(-.95, 1.36, 4.3), V(-1.04, 1.34, 2.5)), (k + .3, V(-1.02, 1.38, 3.62), V(-1.04, 1.37, 2.5), 35, 'out'), (s.dur, V(-1.02, 1.38, 3.56), V(-1.04, 1.37, 2.5))
        , fov=33, focus=m, shake=.10 * np.exp(-np.clip(t - k, 0, 9) * 5) * (t > k)); light(s, 1.2, blur=1.); s.fx('whip', k, .7); s.fx('snap', k + .12, .7); s.fx('crack', s.dur - .3, .3)
@shot('mila5', off=-2.6, mood='none', amb='dead', frozen=True, hush=[])
def oh_no(s):   # the sound falls out of the world. Again
    t = s.t; m = mila_end(s); q = side(pose(P['easy']), 'L', o=.455, u=1.05, f=.20, e=.5, fo=0, fu=1, ff=.10, po=-.1, pu=0, pf=1, c=1, i=0, t=.85); m.poses((0, q), (1.0, q), (1.6, P['easy'])); m.say('mila5', s.at('mila5'), hands=False); m.feel((0, 'joy'), (.9, 'doubt'), (2.6, 'fear')); m.look((0, V(-1.0, 1.35, 7)), (.9, V(-2.6, 1.6, 5)), (1.9, V(.4, 1.5, 5))); kite_down(s); bare(s); air(s, 10); s.camera((0, V(-1.02, 1.38, 3.56), V(-1.04, 1.37, 2.5), 35), (.8, V(-1.02, 1.38, 3.58), V(-1.04, 1.37, 2.5), 35), (s.dur, V(-.92, 1.40, 4.3), V(-1.04, 1.34, 2.5), 34), focus=m); light(s, 1.2, blur=1.); s.set(colour=1 - .30 * smooth(0, .5, t)); s.fx('powerdown', 0, .9); s.fx('subdrop', .05, .9)
@shot('mila5', 1, frozen=True, amb='dead')
def hello(s):   # everybody stands still, in the middle of a laugh
    t = s.t; k = s.end('mila5') + .55; m = mila_end(s); m.poses((0, P['easy'])); m.say('mila5', s.at('mila5'), hands=False); m.look((0, V(-1.6, 1.4, 4.8))); u = s.person('mum', V(-1.62, 0, 3.75), turn=150).on(); u.poses((0, side(P['easy'], 'L', o=.36, u=1.08, f=.16, e=.9, fo=.3, fu=1, ff=.1, po=0, pu=0, pf=1, c=.05, i=.03, t=0))); y = old(s, V(-2.25, 0, 4.55), 140).on(); y.poses((0, P['easy'])); y.feel((0, 'joy')); u.feel((0, 'joy')); u.f['gape'][:] = .02
    for p in (u, y): p.life = 0; p.blink = False; p.look((0, m))
    d = Duck(s, V(-.62, floor_(-.62, 3.55), 3.55), turn=150); d.set(heady=track(t, [(0, 0.), (k, 0.), (k + .22, -118., 'back')]), headp=track(t, [(0, 10.), (k, 10.), (k + .22, -10.)]), headr=track(t, [(k + .6, 0.), (k + .8, 14.)])); g = Dog(s, V(.15, floor_(.15, 3.2) + .34, 3.2), turn=-75).leap(); bare(s); air(s, 10); kite_down(s); s.camera((0, V(-.55, 1.45, 7.6), V(-1.05, 1.18, 3.4)), (k - .1, V(-.55, 1.42, 7.2), V(-1.05, 1.16, 3.4)), (k + .55, V(-.48, .96, 4.95), V(-.63, .86, 3.5), 30, 'io'), (s.dur, V(-.49, .95, 4.8), V(-.63, .86, 3.5), 30), fov=38, focus=[(0, m), (k, V(-.62, .85, 3.55))]); light(s, 1., blur=.6); s.set(colour=.75, black=(t > k + 1.55) * 1.); s.fx('duck', k + 1.0, 1.); s.fx('swish', k + .02, .5); s.fx('thud', k + 1.55, .9)
    im = letters('ONE SECOND', 150, (255, 246, 226, 255), 0, font=FONT[1], shadow=0, space=8); s.card(im, 960, 520, 1, smooth(k + 2.3, k + 2.7, t) * (1 - smooth(s.dur - .6, s.dur - .1, t)))
