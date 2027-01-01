"""The places and the frozen second: who hangs where. `w` = years since the world stopped (10 years of yours = 1 second of the world)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from director import *
MID, ALONG, OUT = V(1.36, 0, -15.2), V(.97143, 0, -.23733), V(.23733, 0, .97143)   # the bridge: its middle, its direction, away from its front wall
CAP = 2.19; BROKE = .29   # height of the wall's top; where the stone broke out
def B(s, out=0., y=0.): s, out, y = (np.asarray(v, float)[..., None] for v in (s, out, y)); return MID + ALONG * s + OUT * out + V(0, 1, 0) * y
def deck(s): return .64 + 1.02 * np.maximum(0, np.cos(np.clip(np.asarray(s, float) / 4.7, -1, 1) * np.pi / 2)) ** 1.3
def yaw(v): return np.degrees(np.arctan2(v[..., 0], v[..., 2]))
H = V(-1.35, .60, 2.3); PHONE = V(-1.12, .60, 2.72); BENCH = V(-.15, .60, -2.6); DOG = V(-.30, .60, 4.75); BALL = V(.34, .60, 4.95); FOG = V(9.0, 0, -62.); LEAF = V(-1.98, 1.78, 3.35)
RED, WHITE = (255, 90, 70, 255), (255, 255, 255, 255)
def floor(ground):   # the ground, and the bridge where there is one
    def f(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); g = ground(x, z); dx, dz = x - MID[0], z - MID[2]; s, o = dx * ALONG[0] + dz * ALONG[2], dx * OUT[0] + dz * OUT[2]; return np.where((np.abs(o) < 1.3) & (np.abs(s) < 4.7), np.maximum(g, deck(s)), g)
    return f
def water(x, z): return 0 * np.asarray(x, float) + .0

P['fall'] = pose(hp=16, cp=-6, np=-20, Ro=.36, Ru=1.12, Rf=.12, Re=1, Rfo=.10, Rfu=1, Rff=.35, Rpo=0, Rpu=-.3, Rpf=1, Rc=.18, Ri=.05, Rt=0, Lo=.40, Lu=.86, Lf=.02, Le=.5, Lfo=.95, Lfu=.42, Lff=.05, Lpo=0, Lpu=-.3, Lpf=-1, Lc=.08, Li=.02, Lt=0, lo=.10, lf=.17, lu=.12, lp=18, ro=.09, rf=-.20, ru=.05, rp=52)
P['throw'] = pose(P['sit'], Ro=.20, Ru=.74, Rf=.30, Re=.4, Rfo=.05, Rfu=.25, Rff=1, Rpo=-.2, Rpu=1, Rpf=.1, Rc=.2, Lo=.09, Lu=.56, Lf=.20, Le=.4, Lfo=-.45, Lfu=.10, Lff=1, Lpo=-.5, Lpu=.9, Lpf=0, Lc=.30, Li=.25, cp=6)
P['hug'] = pose(_o=.050, _u=.72, _f=.285, _e=.75, _fo=-1, _fu=.05, _ff=.10, _po=0, _pu=0, _pf=-1, _c=.25, _i=.2, _t=.2, cp=5)   # arms around something in front
P['cradle'] = pose(_o=.040, _u=.625, _f=.215, _e=.55, _fo=-1, _fu=-.05, _ff=.25, _po=0, _pu=.8, _pf=-.7, _c=.35, _i=.3)   # carrying a duck
P['phone'] = pose(P['phone'], Ro=.325, Rf=.15, Ru=.98, Rfo=0, Rff=-.1, Rpo=-.9, Rpf=-.45, Rc=.4, Ri=.35); PHK = 1.25; P['ear'] = pose(P['phone'])   # the phone stands clear of the hair
P['show'] = side(pose(P['easy']), 'R', o=.10, u=.80, f=.36, e=.15, fo=-.10, fu=1, ff=.30, po=-.35, pu=.3, pf=-1, c=.55, i=.5, t=.3)   # holding the phone in front of the face
P['wait'] = side(pose(P['phone']), 'L', o=.455, u=1.05, f=.20, e=.5, fo=0, fu=1, ff=.10, po=-.1, pu=0, pf=1, c=1, i=0, t=.85)   # one finger up: one second!
P['tug'] = pose(P['push'], cp=-16, hp=-12, hz=-.20, hy=-.08, _f=.33, _u=.66, _o=.055, _fo=-.15, _fu=.1, _ff=1, _pu=-.4, _po=-1, _pf=0, _c=.8, _i=.8, lf=.18, rf=.02, rp=0, lp=-12, np=10)
P['liedown'] = pose(P['stand'], _o=.30, _u=.62, _f=-.02, _c=.2)

def mila_feet(w):   # height of her soles. She leaves the wall going up, then falls. From year 3 on you hold her hand
    w = np.asarray(w, float); return np.interp(w, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10], [2.23, 2.46, 2.60, 2.64, 2.62, 2.54, 2.40, 2.18, 1.88, 1.50, 1.06])
def mila_at(w): return B(np.full(np.shape(w), BROKE), np.interp(w, [0, 3, 10], [1.30, 1.60, 1.76]), mila_feet(w))
MILA = [(0, ('joy', .55), .016), (3.1, ('curious', 1.), .020), (4.6, ('shock', .75), .030), (6.2, ('fear', .8), .030), (8.4, ('fear', .55), .022), (9.5, ('plead', .8), .018)]   # what she feels in which year
def mila(s, w=0., face=None, **kw):
    now = [q for q in MILA if q[0] <= w][-1]; face = face or now[1]
    m = s.person('mila', np.broadcast_to(mila_at(w), (s.T, 3)), turn=yaw(OUT) + 0); m.poses((0, P['fall'])); m.feel((-1, face[0], face[1])); m.life = 0; m.blink = False; m.tilt = (euler(np.full(s.T, 10.), np.zeros(s.T), np.full(s.T, -4.)), m.root + V(0, .5, 0)); m.f['gape'][:] = now[2]
    for k, v in kw.items(): m.f[k][:] = v
    return m
KITE = B(.9, 6.2, 6.4)
def kite(s, w=0., string=True, hand=None):   # hand: whose hand holds the string, before it snaps
    at = KITE + V(.5, .35, .3) * w * .10; r = ry(np.radians(np.r_[200.])) @ euler(np.r_[-34.], np.r_[0.], np.r_[-16.]); k = s.thing('kite', at, r); tail = at + ap(r, V(0, -.48, 0))[0]; n = 40; u = np.linspace(0, 1, n)[:, None]; pts = tail + V(-.5, -1.9, -1.5) * u + V(.18, .10, .12) * np.sin(u * 9) * u; s.rope(pts, .006, (.75, .72, .62))
    for i in range(5): s.thing('bow', pts[int((i + .6) * 5)], euler(np.r_[20. * i], np.r_[60. * i], np.r_[30.]), 1.25)
    if string:   # the long string, torn: one end flies with the kite, a short one is still in her hand
        nose = at + ap(r, V(0, .02, .02))[0]; end = V(*B(.32, 2.9, 4.15)); u = np.linspace(0, 1, 60)[:, None]
        if hand is not None:
            s.later(lambda: s.rope(nose + (hand.hold('R')[0][:, None] - nose) * u + V(0, -.45, 0) * np.sin(np.pi * u), .0032, (.8, .78, .7))); return k
        s.rope(nose + (end - nose) * u + V(0, -.30, 0) * np.sin(np.pi * u) + V(.10, .06, 0) * np.sin(u * 21) * u ** 3, .0032, (.8, .78, .7))
    return k
def torn(s, m, w=0.): s.later(lambda: torn_now(s, m, w))   # what is left of the string in her hand
def torn_now(s, m, w):
    p, r = m.hold('R', .07, .02); n = 26; u = np.linspace(0, 1, n)[:, None]; a = p[0]; s.rope(a + V(.10, .42, .22) * u + V(.055 * 1, 0, .05) * np.stack([np.sin(u[:, 0] * 11), 0 * u[:, 0], np.cos(u[:, 0] * 11)], -1) * u + V(0, -.10, 0) * u ** 2, .0032, (.8, .78, .7))
def stones(s, w=0., whole=False):   # the piece of the wall that broke
    if whole: r = ry(np.radians(np.r_[yaw(ALONG) - 90.])); s.thing('wallbit', B(BROKE, 1.22, 1.97), r); s.thing('capstone', B(BROKE, 1.22, 2.135), r); return
    d = np.interp(w, [0, 3, 6, 10], [0, .28, .85, 1.72]); g = np.random.default_rng(4); s.thing('capbroken', B(BROKE - .06, 1.40 + .02 * w, max(2.02 - d, .42)), euler(np.r_[38. + 5 * w], np.r_[yaw(OUT) + 12], np.r_[14. + 3 * w]))
    for k in range(9): u = g.random(5); s.thing(f'chunk{k % 4}', B(BROKE + (u[0] - .5) * .85, 1.33 + u[1] * .42 + .02 * w, max(2.12 - u[2] * .42 - d * (.8 + .3 * u[3]), .42 + .1 * u[4])), euler(np.r_[u[3] * 360], np.r_[u[4] * 360], np.r_[u[0] * 90 + 4. * w]), .35 + .75 * u[1])
def dog(s, w=0.):
    y = np.interp(w, [0, 1, 3, 5, 10], [.52, .47, .33, .12, 0]); d = Dog(s, DOG + V(.10, y, .02) + V(.03, 0, 0) * w, turn=76).leap(); d.set(headp=-14, headr=10); return d
def ball(s, w=0.): return s.thing('ball', BALL + V(0, .86 if w <= 0 else .06, 0), euler(np.r_[30.], np.r_[20.], np.r_[40.]), 1.3)   # on the first day he wakes it, and it falls: from then on it lies there
def bench(s): return s.thing('bench', BENCH + V(-.03, .02, 0), ry(np.radians(np.r_[90.])))
def abel(s, at=BENCH, pose_='throw', feel=('joy', .7), alive=False, slice_=True, loaf=True, **kw):
    a = s.person('abel', at + V(0, .035, .16), turn=88); a.poses((0, P[pose_])); a.feel((-1, *feel))
    if not alive: a.life, a.blink = 0, False; a.look((0, V(1.6, .3, -2.3)), w=.8)
    if loaf: s.thing('bread', at + V(.04, .455, -.42), ry(np.radians(np.r_[62.])), 1.15)
    s.thing('cane', at + V(.10, .03, .60), euler(np.r_[-4.], np.r_[0.], np.r_[12.])); a.glasses = True; return a
def wear(s, a):   # Abel's glasses follow his head
    g = Thing(s, 'glasses')
    def put(): a.done(); g.m[:, 0] = a.bones[:, HEAD]
    s.later(put); return g
def in_hand(s, a, name, hand, u=.082, w=.030, z=0., rot=None, scale=1.):
    o = Thing(s, name)
    def put(): p, r = a.hold(hand, u, w, z); o.at(p, r if rot is None else r @ rot, scale)
    s.later(put); return o
SLICE = np.stack([V(0, 0, 1), V(1, 0, 0), V(0, 1, 0)], -1)[None]   # a slice of bread lying in the palm
def crumbs(s, w=0.):
    g = np.random.default_rng(9)
    for k in range(11): u = g.random(4); s.thing('slice', BENCH + V(.55 + .95 * u[0], .95 - .55 * u[0] * u[0] + .18 * u[1] - .02 * w, .10 + (u[2] - .5) * .55), euler(np.r_[u[3] * 360], np.r_[u[0] * 360], np.r_[u[1] * 360]), .16 + .16 * u[2])
SECOND = V(1.02, .98, -2.45)   # the duck that takes off
def ducks(s, w=0., second=True):
    a = Duck(s, (1.62, -.05, -1.85), turn=-140).set(headp=26, headr=8); b = Duck(s, (2.15, -.05, -3.2), turn=-70).set(headp=-14, heady=12); c = Duck(s, (.62, floor_(.62, -1.75), -1.75), turn=-120).set(headp=52, lf=8); o = [a, b, c]
    if second: d = Duck(s, SECOND + V(0, .02 * w, 0), turn=-80).set(pitch=-32, headp=20, wings=1.05, lf=50, rf=62); o.append(d)
    return o
def drops(s, w=0.):   # water that the ducks kicked up
    g = np.random.default_rng(12)
    for k in range(22): u = g.random(4); a = u[0] * 6.28; s.thing('drop', V(1.45, 0, -2.42) + V(np.cos(a) * (.05 + .30 * u[1]), .04 + .42 * u[2] * (1 - .5 * u[1]), np.sin(a) * (.05 + .30 * u[1])), None, .30 + .75 * u[3] ** 2)
def birds(s, at=V(-1, 7.5, -26), n=9, t=None):
    for k in range(n):
        r = (k + 1) // 2; sd = 1 if k % 2 else -1; b = Thing(s, 'bird', 3); a = (np.sin(np.asarray(k * 1.7 + (0 if t is None else t * 9.))) * 32 + 8) * np.ones(s.T); m = matrix(np.broadcast_to(at + V(-r * .9 + .1 * k, .12 * np.sin(k * 5), sd * r * .8) + (0 if t is None else np.outer(t, V(2.2, .1, 0))), (s.T, 3)), ry(np.full(s.T, np.pi / 2)), 1.5); b.m[:, 0] = m
        for i, d in ((1, 1), (2, -1)): b.m[:, i] = times(m, about(rz(np.radians(a) * d), V(d * .01, 0, 0)))
_g = np.random.default_rng(21); AIR = np.concatenate([_g.uniform((-4.2, 1.0, -3.5), (1.4, 3.4, 6.5), (46, 3)), _g.uniform((-1.8, 1.5, -14), (4.5, 5.5, -6), (26, 3))]); AIRT = _g.normal(size=(2, 72, 3)); AIRH = _g.uniform(.15, .95, 72); AIRS = _g.uniform(.07, .115, 72)
def ortho(d, n): d = norm(d); return d, norm(n - (n * d).sum(-1, keepdims=True) * d)
def air(s, w=0., moving=False, less=0.):   # the leaves that were falling at that moment
    keep = np.linalg.norm(AIR - H - V(0, 1, 0), axis=1) > .75; p, h, z = AIR[keep], AIRH[keep], AIRS[keep]; d, n = ortho(AIRT[0][keep], AIRT[1][keep])
    if moving:   # before the world stops they sail down
        t = (s.start + s.t - s.film.reel.stop)[:, None, None]; f = np.arange(len(p))[None, :, None] * 1.7; q = p[None] + np.concatenate([.18 * np.sin(1.9 * t + f) - .35 * t, -.42 * t + 0 * f, .15 * np.cos(1.6 * t + f)], -1); q[..., 1] = .9 + np.mod(q[..., 1] - .9, 2.7); a = (2.2 * t + f)[..., 0]; R = turn_about(V(.3, .9, .2), a); dd = np.einsum('tnij,nj->tni', R, d); nn = np.einsum('tnij,nj->tni', R, n); return s.fly(q, z, dd, nn, h)
    p = p - V(0, .055, 0) * w; return s.fly(p, z, d, n, h)
def star(s, w=3., size=.15, at=None):   # the one leaf the film opens with
    y, z = ortho(V(-.45, .62, -.30)[None], V(.35, .55, .80)[None]); return s.thing('leaf', (LEAF if at is None else at) - V(0, .06, 0) * (w - 3), np.stack([np.cross(y, z), y, z], -1), size)
def phone_y(w): return .04 + 1.02 * max(0., 1 - (w / 5.) ** 1.25)
PHROT = euler(np.r_[-14.], np.r_[-28.], np.r_[7.])
def phone(s, w=0., on=1.):
    p = PHONE + V(0, phone_y(w), 0); flat = min(1., max(0., (w - 4.2) / .8)); o = s.thing('phone', p, PHROT if flat == 0 else euler(np.r_[-14. - 76 * flat], np.r_[-28.], np.r_[7. * (1 - flat)]), PHK); o.param[:, 2] = on; return o
def held_phone(s, who, hand='R', on=.25, until=None, last=None, far=(.085, .030)):   # its back in the palm, the glass towards the ear. until: second in which it is let go
    o = Thing(s, 'phone'); o.param[:, 2] = on
    def put():
        p, r = who.hold(hand, *far); f, q = r[:, :, 0], r[:, :, 1]; rot = np.stack([np.cross(f, q), f, q], -1)
        if until is not None: k = min(s.T - 1, int(until * FPS)); p, rot = p.copy(), rot.copy(); p[k:], rot[k:] = p[k], rot[k]
        o.m[:, 0] = matrix(p, rot, PHK)
    s.later(put); return o
def frozen(s, w=0., only=None, second=None):
    """Everything that hangs in the frozen second. only: names of what is needed in this picture (drawing the rest costs time)."""
    want = only or ('dog', 'ball', 'abel', 'ducks', 'mila', 'kite', 'stones', 'air', 'birds', 'phone'); r = {}; second = (w < .02) if second is None else second
    if 'dog' in want: r['dog'] = dog(s, w)
    if 'ball' in want: r['ball'] = ball(s, w)
    if 'abel' in want: bench(s); r['abel'] = a = abel(s); wear(s, a); crumbs(s, w); r['slice'] = in_hand(s, a, 'slice', 'L', rot=SLICE) if w < .01 else None
    if 'ducks' in want: r['ducks'] = ducks(s, w, second); drops(s, w)
    if 'mila' in want: r['mila'] = m = mila(s, w); torn(s, m, w)
    if 'kite' in want: r['kite'] = kite(s, w)
    if 'stones' in want: stones(s, w)
    if 'air' in want: air(s, w)
    if 'birds' in want: birds(s)
    if 'phone' in want: r['phone'] = phone(s, w)
    return r
def light(s, front=0., **kw):   # faces against the sun need a little help
    s.set(exposure=1 + .10 * front, spare=.62 * front, skyTint=V(1, .98, .95) * (1 + .12 * front)); return s.set(**kw)
def tag(s, text, t0=.25, t1=None, x=960, y=150, size=64, fill=WHITE, font=1):   # a title in the picture: YEAR 1
    t = s.t; t1 = s.dur - .2 if t1 is None else t1; im = letters(text, size, fill, 0, font=FONT[font], shadow=9, space=5); a = np.clip((t - t0) / .22, 0, 1) * np.clip((t1 - t) / .25, 0, 1); return s.card(im, x, y, 1 + .12 * (1 - EASE['back'](np.clip((t - t0) / .3, 0, 1))), a)
def mound(s, k, at=None):   # the hill of leaves under her. k: 0..1
    c = B(.42, 1.98, -.30) if at is None else at; r = V(1.75 * k ** .45, 1.24 * k + .06, 1.55 * k ** .45); m = s.thing('mound', c, ry(np.radians(np.r_[yaw(OUT)])), r[None]); g = np.random.default_rng(31); n = int(900 + 6500 * k); u = g.random((n, 2)); a = u[:, 0] * 6.283; e = np.arccos(1 - u[:, 1]); d = np.stack([np.cos(a) * np.sin(e), np.cos(e), np.sin(a) * np.sin(e)], -1); R = ry(np.radians(yaw(OUT))); p = c + (d * r * g.uniform(.985, 1.05, (n, 1))) @ R.T; nn = norm(d / r) @ R.T + g.normal(size=(n, 3)) * .30; ok = p[:, 1] > .0; t, nn = ortho(g.normal(size=(n, 3)), nn); return s.fly(p[ok], g.uniform(.085, .135, n)[ok], t[ok], nn[ok], np.clip(g.normal(1.24, .20, n), .5, 1.49)[ok])
def hill_top(k): return -.30 + 1.24 * k + .06
def clasp(s, you, m, w, hand='R', his=None, open_=False):   # his hand holds hers. open_: hers lies in his, where everybody can see it
    at = np.broadcast_to(np.broadcast_to(mila_at(w), (s.T, 3)) + ALONG * .335 + V(0, .50, 0) - OUT * .13, (s.T, 3)); f1 = norm(ALONG * .85 + V(0, .10, 0) - OUT * .50); f2 = norm(-ALONG * .55 + V(0, -.15, 0) + OUT * .75) if his is None else norm(np.asarray(his, float)); 
    if open_: m.ch['Le'][:] = .1; f1 = norm(ALONG * .92 + V(0, -.16, 0) + OUT * .12); f2 = norm(-ALONG * .80 + V(0, .04, 0) + OUT * .42); m.pin('L', at + V(0, .024, 0) - f1 * .060, f1, V(0, -1, 0) + OUT * .25); you.pin(hand, at - V(0, .022, 0) - f2 * .040, f2, V(0, 1, 0) + OUT * .15); return at
    m.pin('L', at - V(0, .020, 0) - f1 * .052, f1, V(0, 1, 0) - OUT * .2); you.pin(hand, at + V(0, .020, 0) - f2 * .052, f2, V(0, -1, 0) - ALONG * .1); return at
floor_ = None
def start(folder, kit):
    global floor_
    f = Film(folder, kit); f.floor = floor_ = floor(f.ground)
    from gaps import WORDS
    for k, at in WORDS.items():
        if 'voice' in f.timing[k]: continue   # recorded again with exact times
        w = f.timing[k]['words']; assert len(w) == len(at), k
        for x, a, b in zip(w, at, at[1:] + [at[-1] + .4]): x['s'], x['e'] = a, b
    return f
