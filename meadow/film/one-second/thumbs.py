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
