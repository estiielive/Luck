"""Scenes for the thumbnail:  FILM_BUILD=build60 FILM_FPS=60 python3 film/one-second/thumbs.py OUTDIR [name ...]
Writes one short shot per picture; bin/thumb.py of the video team draws them, cuts the hero out and sets the letters."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
import place
from shots import reel
SCENES = {}
def scene(fn): SCENES[fn.__name__] = fn; return fn
def still(y): y.life = 0; y.blink = False; return y
def clean(s, front=1.2, **k): light(s, front, blur=.9); s.set(grain=0, vignette=0, colour=1.12, **k)

CALL = pose(P['easy'], Ro=.335, Ru=.955, Rf=.10, Re=.50, Rfo=.06, Rfu=1, Rff=.06, Rpo=-.62, Rpu=0, Rpf=.78, Rc=.62, Ri=.55, Rt=.95, Lo=.415, Lu=.915, Lf=.11, Le=.50, Lfo=.10, Lfu=1, Lff=.04, Lpo=-.15, Lpu=0, Lpf=1, Lc=1, Li=0, Lt=.85)   # both hands stand straight on their arms: no skin through the cuffs
def bust(s, who, feel, face, **look):   # exactly the same place, pose and camera for the young and the old one: they become one face. On the phone, one finger up: one second!
    y = still(s.person(who, H + V(0, 0, -.15), turn=-3, **look).on()); y.poses((0, CALL)); body = {k: v.copy() for k, v in y.ch.items()}; y.feel((-1, *feel)); y.ch.update(body); y.add(nr=5 - y.ch['nr'][0], cr=-y.ch['cr'][0])   # the feeling only in the face: head and hands must fit together
    for k, v in face.items(): y.f[k][:] = v
    held_phone(s, y, on=1., far=(.160, .030)); frozen(s, 0, only=('kite', 'air', 'birds')); s.camera((0, V(-1.16, 1.50, 4.60), V(-1.12, 1.70, 2.2)), fov=26, focus=y, breathe=0); y.look((0, V(-1.16, 1.52, 6.))); clean(s); return y
def lying(s, y, bone, at, up, size, hue, turn=0):   # a leaf that lies on him. at, up: on the body as it was built
    o = Thing(s, 'leaf')
    def put(): m = y.done()[:, bone, :, :3]; n = norm(ap(m, V(*up))); f = np.cross(n, ap(m, V(np.cos(turn), 0, np.sin(turn)))); f = norm(f); o.m[:, 0] = matrix(y.spot(bone, V(*at)), np.stack([np.cross(f, n), f, n], -1), size); o.param[:, 0] = hue
    s.later(put)
def lit(s, side, bare=0.):   # each half has the sun on its own side, a little behind him: brown skin, a rim of light, and a beard that is brown and not black
    s.eyeOf = None; s.set(sun=norm(V(.80 * side, .50, .46)), sunColor=V(2.5, 1.95, 1.40), skyTint=V(1.02, 1.02, 1.04), spare=.62, bare=bare)
@scene
def split_young(s): bust(s, 'you', ('anger', .8), dict(gape=0, wide=.5, smile=-1., browT=1.1, browY=-.25)); lit(s, -1)   # annoyed, lips together: 'One second!'
@scene
def split_old(s):   # the tear is set by bin/thumb.py
    bust(s, 'old', ('horror', 1.), dict(gape=.046, teeth=1., open=1.35, pupil=.55, browY=.06, browT=-1.5, tear=0, lids=0, smile=-.6), tan=.8); lit(s, 1, .94)
@scene
def fall(s):   # ten years older, one second later: he reaches for her, she still hangs in the air
    y = still(s.person('old', V(*B(-.62, 1.62, 1.55)), turn=80)); y.root[:, 1] = deck(-.62); y.poses((0, pose(P['reach1'], Ro=.10, Ru=.98, Rf=.36, cp=10, np=-8))); frozen(s, 5, only=('mila', 'kite', 'stones', 'air')); m = mila_at(5.)
    y.look((0, m + V(0, .8, 0))); y.feel((-1, 'plead')); s.camera((0, V(*B(-.15, 5.6, 2.55)), V(*B(-.10, 1.5, 2.75))), fov=34, focus=y, breathe=0); clean(s)
def falling(s, at, size=1., turn=0., tilt=(58., 0., 16.), feel=('horror', 1.), gape=.046):   # the girl, in the middle of her fall: arms wide, feet in the air, face to us
    m = still(s.person('mila', V(*at), turn=turn)); m.poses((0, pose(P['fall'], _o=.40, _u=.98, _f=.10))); m.feel((-1, *feel)); m.tilt = (euler(np.full(s.T, tilt[0]), np.full(s.T, tilt[1]), np.full(s.T, tilt[2])), m.root + V(0, .9, 0)); m.f['gape'][:] = gape; m.f['open'][:] = 1.3; m.f['smile'][:] = -.6; return m
def air_back(s): frozen(s, 0, only=('kite', 'air', 'birds')); s.eyeOf = None
def phone_man(s, feel, dx=-.44, turn=3, **look):   # he still holds the phone, as on the first day
    y = still(s.person('old', H + V(dx, 0, -.15), turn=turn, tan=.8).on()); y.poses((0, side(pose(CALL), 'L', o=.34, u=.52, f=.10, e=.2, fo=0, fu=-1, ff=.1, po=-1, pu=0, pf=0, c=.3, i=.2, t=.2))); y.feel((-1, *feel)); held_phone(s, y, on=1., far=(.160, .030)); y.look((0, V(-1.3, 1.6, 7.)))
    for k, v in look.items(): y.f[k][:] = v
    return y
@scene
def still_falling(s):   # ten years later he is still on the phone, and she is still falling
    y = phone_man(s, ('weary', .7)); m = falling(s, H + V(.33, .50, .40), tilt=(64., 0., 20.)); m.look((0, V(-1.0, 1.5, 7.)))
    air_back(s); s.camera((0, V(-1.16, 1.28, 5.05), V(-1.17, 1.66, 2.2)), fov=23, focus=y, breathe=0); clean(s); lit(s, 1, 0.)
@scene
def still_side_eye(s):   # the same, he looks at her: still there?
    y = phone_man(s, ('doubt', 1.), dx=-.43, turn=8, lid=.25); y.look((0, H + V(.6, 1.45, 1.2))); m = falling(s, H + V(.43, .25, .32), tilt=(62., 6., 52.)); m.look((0, H + V(-.2, .9, 3.)), w=.35); m.ch['np'][:] = -14; m.f['tear'][:] = 0; m.f['wet'][:] = 0
    air_back(s); s.camera((0, V(-1.16, 1.28, 5.05), V(-1.15, 1.64, 2.2)), fov=24, focus=y, breathe=0); clean(s); lit(s, 1, 0.)
def at_gap(s, tilt=(8., 0., -44.), girl=(.34, 1.30, 2.10), turn=0., cam=(-.39, 5.5, 2.64), hero=(-.90, 2.6, 1.55), face=4., eye=(.9, 4.3, 2.75), fov=24, up=.10, sun=1, front=.95, big=1.6, look=.5, nod=-4., hand={}, far=(.170, .030), seen=None):
    """The film in one picture: he is near, still on the phone. Behind him the broken wall, the stones in the air and her, one second later."""
    import place
    frozen(s, 0, only=('stones', 'air', 'birds')); s.eyeOf = None; C = V(*B(*cam))
    for k, (a, b, c, q) in enumerate([(.95, 1.5, 2.34, .8), (.74, 1.7, 2.22, .5), (-.12, 1.70, 2.38, .62), (1.12, 1.65, 2.62, .42)]): s.thing(f'chunk{k}', B(a, b, c), euler(np.r_[40. * k], np.r_[70. * k + 20], np.r_[25. * k]), q)
    y = still(s.person('old', V(*B(*hero)), turn=yaw(OUT) + face, tan=.55)); y.poses((0, pose(side(pose(CALL), 'L', o=.34, u=.52, f=.10, e=.2, fo=0, fu=-1, ff=.1, po=-1, pu=0, pf=0, c=.3, i=.2, t=.2), **hand))); y.feel((-1, 'doubt', 1.)); y.f['lid'][:] = .25
    old, place.PHK = place.PHK, big; held_phone(s, y, on=1., far=far); s.later(lambda: setattr(place, 'PHK', old))
    m = still(s.person('mila', V(*B(*girl)), turn=yaw(OUT) + turn)); m.poses((0, pose(P['fall'], _o=.40, _u=.98, _f=.12))); m.feel((-1, 'horror', 1.)); m.f['gape'][:] = .046; m.f['open'][:] = 1.3; m.f['smile'][:] = -.6; m.f['tear'][:] = 0; m.f['wet'][:] = 0; m.tilt = (euler(*(np.full(s.T, q) for q in tilt)), m.root + V(0, .7, 0)); m.ch['np'][:] = nod
    y.look((0, V(*B(*eye)))); m.look((0, C if seen is None else V(*B(*seen))), w=look); s.camera((0, C, V(*B(cam[0], 1.3, cam[2] + up))), fov=fov, focus=y, breathe=0); clean(s, front); lit(s, sun, 0.); return y, m
@scene
def still_wall(s): at_gap(s, tilt=(10., 0., -56.), girl=(.43, 1.75, 1.85), eye=(1.1, 4.3, 2.72), sun=-1, front=1.05, hand=dict(Rc=.15, Ri=.1, Rt=.95), seen=(-1.6, 4.5, 2.64), look=.8)   # the fingers stay behind the phone; she looks over to him
def big_hand(s, who, side_, k):   # a hand drawn larger, from the wrist on: what must be read at the size of a stamp
    from rig import HANDL, HANDR, WR, MIR
    def put():
        b = who.done(); i = HANDL if side_ == 'L' else HANDR; w = ap(b[:, i, :, :3], WR * (1 if side_ == 'L' else MIR)) + b[:, i, :, 3]; b[:, i:i + 4, :, :3] *= k; b[:, i:i + 4, :, 3] = w[:, None] + k * (b[:, i:i + 4, :, 3] - w[:, None])
    s.later(put)
def thumb_in(s, who, deg):   # his left thumb laid along the fingers (turned within the palm): folding it far tears the skin at its root
    from rig import HANDL, THUL, WR, A, PALM, turn_about
    def put():
        b = who.done(); h = b[:, HANDL]; root = ap(b[:, THUL, :, :3], WR + A * .016 + PALM * .004 + V(0, 0, .022)) + b[:, THUL, :, 3]; n = norm(ap(h[:, :, :3], PALM)); R = turn_about(n, np.full(len(b), np.radians(deg))); b[:, THUL, :, 3] = root + ap(R, b[:, THUL, :, 3] - root); b[:, THUL, :, :3] = R @ b[:, THUL, :, :3]
    s.later(put)
def hold_on(s, floats=None, opened=.8, legs={}, wide=.8, move=0., thumb=0, at=(-.33, 2.27, 2.53), girl=(.05, 2.10, 1.80), tilt=(8., 0., -54.), size=.74, hero=(-.80, 2.50, 1.55), cam=(-.39, 5.5, 2.64), up=.03, fov=22.6, grip=(.85, .5), out=.14, big=2.1, slide=(.066, .075, .046), curl=.5, mood=('plead', .6), lid=.0, nod=-12., seen=(-1.2, 4.6, 2.5), eye=(1.0, 4.1, 2.45), front=1.05, mouth=(.014, -.2, .2), curlL=(.74, .70, .55), hers=.0, behind=.030, hand=1.3, hand2=1.25, f2_=(.45, .85, 0), p2_=(0, 0, 1), p1_=(0, -1, .3)):
    """One hand on the phone, the other one holds her: for ten years. Behind them the wall she fell from, its stones still in the air."""
    at, girl, hero, cam, eye, seen = [(q[0] + move, *q[1:]) if q is not None and len(q) == 3 else q for q in (at, girl, hero, cam, eye, seen)]   # everybody along the bridge: where the gap is in the picture
    frozen(s, 0, only=('air', 'birds')); s.eyeOf = None; C = V(*B(*cam)); g = lambda k: euler(np.r_[40. * k], np.r_[70. * k + 20], np.r_[25. * k])
    for k, (a, b, c, q) in enumerate([(.02, 1.42, 2.02, .55), (.62, 1.40, 2.06, .80), (.84, 1.38, 2.70, 1.35), (1.03, 1.36, 2.46, .8), (.60, 1.42, 1.70, .6), (.95, 1.42, 1.86, .9), (.40, 1.40, 2.22, .35)]): s.thing(f'chunk{k % 4}', B(a + move, b, c), g(k), q)
    y = still(s.person('old', V(*B(*hero)), turn=yaw(OUT) + 4, tan=.55)); y.poses((0, pose(CALL, **{**dict(Ro=.335 + out, Ru=.93, Rf=.24, Rfo=grip[0], Rfu=grip[1], Rc=curl, Ri=curl, Rt=.6, np=-5, Lc=curlL[0], Li=curlL[1], Lt=curlL[2]), **(dict(Ru=floats[5], Rc=.12, Ri=.05, Rt=.1, Rfo=.55, Rfu=.45, Rff=.7, Rpo=0, Rpu=1, Rpf=.25) if floats else {})}))); y.feel((-1, *mood)); y.f['lid'][:] = lid; y.f['gape'][:] = mouth[0]; y.f['smile'][:] += mouth[1]; y.f['wide'][:] += mouth[2]; y.f['browT'][:] = -1.2; y.f['open'][:] = opened; y.f['lookX'][:] = 1.; y.f['lookY'][:] = -1.; y.f['tear'][:] = 0; y.f['wet'][:] = .6
    o = Thing(s, 'phone'); o.param[:, 2] = 1.
    def put():   # the phone stands upright, the fingers go around its back and its outer edge
        if floats: o.m[:, 0] = matrix(np.broadcast_to(V(*B(floats[0] + move, *floats[1:3])), (s.T, 3)), np.broadcast_to(np.stack([ALONG, V(0, 1, 0), OUT], -1) @ euler(np.r_[0.], np.r_[floats[4]], np.r_[floats[3]])[0], (s.T, 3, 3)), big); return   # it hangs in the air beside his open hand
        p, r = y.hold('R', .05, slide[2]); q = norm(r[:, :, 1]); u = norm(V(0, 1, 0) + V(.06, 0, 0) - q * (V(.06, 1, 0) * q).sum(-1, keepdims=True)); x = np.cross(u, q); o.m[:, 0] = matrix(p + x * slide[0] + u * slide[1], np.stack([x, u, q], -1), big)
    s.later(put)
    m = still(s.person('mila', V(*B(*girl)), turn=yaw(OUT), scale=size)); m.poses((0, pose(P['fall'], _o=.40, _u=.98, _f=.12, Rc=.15, Ri=.1, Rt=.3, Lu=.84, **legs))); m.feel((-1, 'horror', 1.)); m.f['gape'][:] = .046; m.f['open'][:] = 1.3; m.f['smile'][:] = -.6; m.f['tear'][:] = 0; m.f['wet'][:] = 0; m.tilt = (euler(*(np.full(s.T, q) for q in tilt)), m.root + V(0, .7 * size / .78, 0)); m.ch['np'][:] = nod
    w3 = lambda q: ALONG * q[0] + V(0, q[1], 0) + OUT * q[2]; A_ = V(*B(*at)); f1 = norm(-ALONG * .95 + V(0, .10, 0)); f2 = norm(w3(f2_)); m.pin('R', A_ - f1 * hers, f1, w3(p1_)); y.pin('L', A_ - f2 * .055 * hand - w3(p2_) * behind, f2, w3(p2_)); thumb and thumb_in(s, y, thumb); big_hand(s, y, 'L', hand); big_hand(s, m, 'R', hand2)   # his hand comes from behind: the fingers close around her wrist, towards us
    y.look((0, V(*B(*eye)))); m.look((0, V(*B(*seen))), w=.8); s.camera((0, C, V(*B(cam[0], 1.3, cam[2] + up))), fov=fov, focus=y, breathe=0); clean(s, front); s.set(blur=0.); lit(s, -1, 0.); return y, m
G_ = dict(move=.42, tilt=(8., 0., -47.), hers=-.085, behind=.046, p1_=(0, -.3, 1), curlL=(.62, .58, .9), thumb=-65, out=.19, mouth=(.034, -.35, .35), up=-.02)   # the grip: his fist around her wrist, her own hand seen behind it
N_ = {**G_, **dict(legs=dict(lf=-.02, lu=.03), floats=(-1.30, 2.62, 2.53, 8., 6., .62), f2_=(.5, .8, 0), behind=.056, size=.66, girl=(.01, 2.12, 1.88), mouth=(.058, -.20, .8), opened=1.15, big=3.0, p2_=(0, 0, -1), cam=(-.46, 5.5, 2.64))}   # as in the film the phone hangs in the air beside his open hand; all of her legs under the coat
@scene
def still_hold(s): hold_on(s, **N_)
@scene
def still_reach(s):   # he reaches for her and cannot pull her out of the air
    y = still(s.person('old', H + V(-.50, 0, -.15), turn=28, tan=.8).on()); y.poses((0, side(pose(P['easy'], cp=4), 'L', o=.22, u=1.02, f=.34, e=.3, fo=.6, fu=.5, ff=.5, po=0, pu=.3, pf=-1, c=.1, i=.05, t=0))); y.feel((-1, 'plead', 1.)); y.f['gape'][:] = .03; m = falling(s, H + V(.55, .66, -.02), tilt=(40., -30., 30.)); y.look((0, H + V(.5, 1.7, .5))); m.look((0, H + V(-.5, 1.2, 1.2)))
    air_back(s); s.camera((0, V(-1.16, 1.20, 5.05), V(-1.16, 1.66, 2.2)), fov=27, focus=y, breathe=0); clean(s); lit(s, 1, 0.)
@scene
def dog_air(s):   # calm hero, impossible thing: the dog that never lands
    y = still(s.person('later', V(-1.42, .6, 4.35), turn=10, worn=.2, tan=.4).on()); y.poses((0, P['hips'])); y.feel((-1, 'mock')); d = Dog(s, V(-.58, 1.28, 4.55), turn=76).leap(); d.set(headp=-14, headr=10); y.look((0, V(-1.0, 1.7, 9))); frozen(s, 0, only=('kite',)); s.camera((0, V(-.95, 1.42, 6.75), V(-.92, 1.52, 4.3)), fov=33, focus=y, breathe=0); clean(s)

if __name__ == '__main__':
    out, want = sys.argv[1], sys.argv[2:]; kit = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../.claude/skills/what-if-3d'); f, r = reel(os.path.abspath(kit)); os.makedirs(out, exist_ok=True)
    for n, fn in SCENES.items():
        if want and n not in want: continue
        s = Shot(f, .3); s.start = 0; s.set(time=40. + s.t * 0, calm=.8); s.frozen = True; fn(s); s.write(f'{out}/{n}.bin'); print(n)
