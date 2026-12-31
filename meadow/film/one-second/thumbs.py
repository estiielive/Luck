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

CALL = pose(P['easy'], Ro=.335, Ru=.955, Rf=.10, Re=.50, Rfo=.06, Rfu=1, Rff=.06, Rpo=-.62, Rpu=0, Rpf=.78, Rc=.10, Ri=.08, Rt=.30, Lo=.365, Lu=.930, Lf=.11, Le=.50, Lfo=.10, Lfu=1, Lff=.04, Lpo=-.15, Lpu=0, Lpf=1, Lc=1, Li=0, Lt=.85)   # both hands stand straight on their arms: no skin through the cuffs
def bust(s, who, feel, face, **look):   # exactly the same place, pose and camera for the young and the old one: they become one face. On the phone, one finger up: one second!
    y = still(s.person(who, H + V(0, 0, -.15), turn=-3, **look).on()); y.poses((0, CALL)); body = {k: v.copy() for k, v in y.ch.items()}; y.feel((-1, *feel)); y.ch.update(body); y.add(nr=5 - y.ch['nr'][0], cr=-y.ch['cr'][0])   # the feeling only in the face: head and hands must fit together
    for k, v in face.items(): y.f[k][:] = v
    held_phone(s, y, on=1., far=(.118, .046)); frozen(s, 0, only=('kite', 'air', 'birds')); s.camera((0, V(-1.16, 1.50, 4.60), V(-1.12, 1.70, 2.2)), fov=26, focus=y, breathe=0); y.look((0, V(-1.16, 1.52, 6.))); clean(s); return y
def lying(s, y, bone, at, up, size, hue, turn=0):   # a leaf that lies on him. at, up: on the body as it was built
    o = Thing(s, 'leaf')
    def put(): m = y.done()[:, bone, :, :3]; n = norm(ap(m, V(*up))); f = np.cross(n, ap(m, V(np.cos(turn), 0, np.sin(turn)))); f = norm(f); o.m[:, 0] = matrix(y.spot(bone, V(*at)), np.stack([np.cross(f, n), f, n], -1), size); o.param[:, 0] = hue
    s.later(put)
@scene
def split_young(s): y = bust(s, 'you', ('anger', .8), dict(gape=.046, wide=.5, browT=1.1, browY=-.25)); s.eyeOf = None; s.set(sun=norm(V(-.80, .62, .55)), sunColor=V(2.9, 2.35, 1.65), spare=.85)   # evening gold from the front left: no glow through the hair, so black stays black
@scene
def split_old(s):   # another light: cool and from the front right, so that the beard is brown and not black. The tear is set by bin/thumb.py
    y = bust(s, 'old', ('horror', 1.), dict(gape=.046, teeth=1., open=1.35, pupil=.55, browY=.30, browT=-1.3, tear=0, lids=0, smile=-.6), tan=.8, worn=.9); s.eyeOf = None; s.set(sun=norm(V(.80, .62, .55)), sunColor=V(1.95, 1.90, 1.90), skyTint=V(.92, 1.06, 1.30), spare=.80, bare=.94)
@scene
def fall(s):   # ten years older, one second later: he reaches for her, she still hangs in the air
    y = still(s.person('old', V(*B(-.62, 1.62, 1.55)), turn=80)); y.root[:, 1] = deck(-.62); y.poses((0, pose(P['reach1'], Ro=.10, Ru=.98, Rf=.36, cp=10, np=-8))); frozen(s, 5, only=('mila', 'kite', 'stones', 'air')); m = mila_at(5.)
    y.look((0, m + V(0, .8, 0))); y.feel((-1, 'plead')); s.camera((0, V(*B(-.15, 5.6, 2.55)), V(*B(-.10, 1.5, 2.75))), fov=34, focus=y, breathe=0); clean(s)
@scene
def dog_air(s):   # calm hero, impossible thing: the dog that never lands
    y = still(s.person('later', V(-1.42, .6, 4.35), turn=10, worn=.2, tan=.4).on()); y.poses((0, P['hips'])); y.feel((-1, 'mock')); d = Dog(s, V(-.58, 1.28, 4.55), turn=76).leap(); d.set(headp=-14, headr=10); y.look((0, V(-1.0, 1.7, 9))); frozen(s, 0, only=('kite',)); s.camera((0, V(-.95, 1.42, 6.75), V(-.92, 1.52, 4.3)), fov=33, focus=y, breathe=0); clean(s)

if __name__ == '__main__':
    out, want = sys.argv[1], sys.argv[2:]; kit = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../.claude/skills/what-if-3d'); f, r = reel(os.path.abspath(kit)); os.makedirs(out, exist_ok=True)
    for n, fn in SCENES.items():
        if want and n not in want: continue
        s = Shot(f, .3); s.start = 0; s.set(time=40. + s.t * 0, calm=.8); s.frozen = True; fn(s); s.write(f'{out}/{n}.bin'); print(n)
