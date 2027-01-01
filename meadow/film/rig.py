"""Bodies for the film. A pose is a row of named numbers; a movement is poses at certain times. From them come the 21 bones per frame.
Person space: metres, feet at y = 0, looking along +z, the person's left is +x. Hands: (outwards, up, forward) so one pose works for both sides."""
import os
import numpy as np
FPS = int(os.environ.get('FILM_FPS', 24))         # pictures per second
SHARP = int(os.environ.get('FILM_SHARP', 1))      # letters and chalk are drawn this many times larger (2 for a 4K film)
def V(*a): return np.array(a, float)
def norm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def smooth(a, b, x): x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def mix(a, b, k): return a + (b - a) * k
EASE = dict(io=lambda x: x * x * x * (x * (6 * x - 15) + 10), lin=lambda x: x, out=lambda x: 1 - (1 - x) ** 3, into=lambda x: x ** 3, snap=lambda x: 1 - (1 - x) ** 5,
            back=lambda x: 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2, sine=lambda x: .5 - .5 * np.cos(np.pi * x), hold=lambda x: (x >= 1) * 1.)   # back: a little too far, then settles
def track(t, keys, ease='io'):
    """keys: [(time, value[, ease into this key])]; values are numbers or tuples. Returns one row per moment."""
    t = np.asarray(t, float); keys = sorted(keys, key=lambda k: k[0]); vals = [np.atleast_1d(np.asarray(k[1], float)) for k in keys]; out = np.repeat(vals[0][None], len(t), 0)
    for a, b, va, vb in zip(keys, keys[1:], vals, vals[1:]):
        k = (t >= a[0]); u = np.clip((t - a[0]) / max(b[0] - a[0], 1e-6), 0, 1); e = EASE[b[2] if len(b) > 2 else ease](u)[:, None]; out = np.where(k[:, None], va + (vb - va) * e, out)
    return out if np.ndim(keys[0][1]) else out[:, 0]
def spring(x, hz=2.6, damp=.62):   # follow-through: what hangs on something arrives later and swings a little
    x = np.asarray(x, float); one = x.ndim == 1; x = x[:, None] if one else x; y = x.copy(); v = np.zeros(x.shape[1]); p = x[0].copy(); w = 2 * np.pi * hz; n = 4; h = 1 / FPS / n
    for i in range(1, len(x)):
        for q in range(n): goal = x[i - 1] + (x[i] - x[i - 1]) * (q + 1) / n; v += (w * w * (goal - p) - 2 * damp * w * v) * h; p = p + v * h
        y[i] = p
    return y[:, 0] if one else y
def wobble(t, hz=.5, seed=0, n=1):   # slow, aimless movement between -1 and 1
    r = np.random.default_rng(seed); out = 0
    for k in range(4): out = out + np.sin(np.outer(t, 2 * np.pi * hz * r.uniform(.5, 1.6, n)) + r.uniform(0, 7, n)) * r.uniform(.4, 1, n)
    return out / 2.8 if n > 1 else out[:, 0] / 2.8
# ---- rotations, one per frame: (T, 3, 3)
def rx(a): a = np.asarray(a, float); c, s, o, i = np.cos(a), np.sin(a), np.zeros_like(a), np.ones_like(a); return np.stack([i, o, o, o, c, -s, o, s, c], -1).reshape(a.shape + (3, 3))
def ry(a): a = np.asarray(a, float); c, s, o, i = np.cos(a), np.sin(a), np.zeros_like(a), np.ones_like(a); return np.stack([c, o, s, o, i, o, -s, o, c], -1).reshape(a.shape + (3, 3))
def rz(a): a = np.asarray(a, float); c, s, o, i = np.cos(a), np.sin(a), np.zeros_like(a), np.ones_like(a); return np.stack([c, -s, o, s, c, o, o, o, i], -1).reshape(a.shape + (3, 3))
def euler(pitch, yaw, roll): return ry(np.radians(yaw)) @ rx(np.radians(pitch)) @ rz(np.radians(roll))   # pitch + = forward/down, yaw + = to the person's left, roll + = the top goes to the person's right
def frame(x, near):   # an axis cross: first axis along x, third as close as possible to `near`
    x = norm(x); z = near - (near * x).sum(-1, keepdims=True) * x; z = norm(z); return np.stack([x, np.cross(z, x), z], -1)
def turn_about(axis, a):
    axis = norm(np.broadcast_to(axis, np.shape(a) + (3,))); c, s = np.cos(a)[..., None, None], np.sin(a)[..., None, None]; x, y, z = axis[..., 0], axis[..., 1], axis[..., 2]; o = np.zeros_like(x); k = np.stack([o, -z, y, z, o, -x, -y, x, o], -1).reshape(axis.shape[:-1] + (3, 3)); return np.eye(3) + s * k + (1 - c) * (k @ k)
def ap(m, v): return (m @ np.broadcast_to(v, m.shape[:-2] + (3,))[..., None])[..., 0]

HIPS, CHEST, HEAD, ARML, FOREL, HANDL, FINGL, INDL, THUL, ARMR, FORER, HANDR, FINGR, INDR, THUR, LEGL, SHINL, FOOTL, LEGR, SHINR, FOOTR = range(21); BONES = 21
A = V(.6428, -.7660, 0) / np.hypot(.6428, .7660); PALM = V(A[1], -A[0], 0); SH = V(.150, .785, 0); UP, LOW = .175, .165; EL = SH + A * UP; WR = EL + A * LOW   # must match `ready` in src/hero.cpp
TWIST = {}   # the last turn of each hand against its arm: above 2 it looks wrung, then give the elbow (Le, Re) another place
HIPJ, KNEE, ANK = V(.074, .50, 0), V(.080, .30, .004), V(.086, .085, 0); PIV = dict(hips=V(0, .50, 0), chest=V(0, .60, 0), head=V(0, .86, 0))
MIR = V(-1, 1, 1)

# every number of a pose with its value when standing. L.. and R..: hand place (out, up, forward), e = elbow (0 hangs, 1 out to the side, -1 tucked in), f.. = where the fingers point, p.. = where the palm looks, c/i/t = how much fingers/index/thumb are curled
SIDE = dict(o=.205, u=.455, f=.045, e=.15, fo=.12, fu=-1, ff=.12, po=-1, pu=-.10, pf=-.15, c=.42, i=.34, t=.25)
FOOT = dict(o=.086, u=0, f=0, w=0, p=0)   # w: turned outwards, p: + heel up, - toes up (degrees)
STAND = dict(hx=0, hy=0, hz=0, hp=0, hw=0, hr=0, cp=0, cw=0, cr=0, np=0, nw=0, nr=0, shrug=0, sq=0, **{s + k: v for s in 'LR' for k, v in SIDE.items()}, **{s + k: v for s in ('l', 'r') for k, v in FOOT.items()})
NAMES = list(STAND); AT = {n: i for i, n in enumerate(NAMES)}
def pose(base=None, **ch):
    """A pose built on another one. A key without side ('u', 'f' ...) after '_' counts for both: _u=.6 raises both hands."""
    p = dict(base or STAND)
    for k, v in ch.items():
        ks = [k] if k in p else ['L' + k[1:], 'R' + k[1:]] if k[0] == '_' and 'L' + k[1:] in p else ['l' + k[1:], 'r' + k[1:]] if k[0] == '.' else None; assert ks, k
        for q in ks: p[q] = v
    return p
def side(p, s, **kw): return pose(p, **{s + k: v for k, v in kw.items()})   # change one arm (s = 'L' or 'R')
def flip(p): return {(({'L': 'R', 'R': 'L', 'l': 'r', 'r': 'l'}[k[0]] + k[1:]) if k[0] in 'LRlr' else k): (-v if k in ('hx', 'hw', 'hr', 'cw', 'cr', 'nw', 'nr') else v) for k, v in p.items()}
def blendpose(a, b, k): return {n: a[n] + (b[n] - a[n]) * k for n in a}

P = {}
P['stand'] = pose()
P['easy'] = pose(hx=.014, hr=-2.5, cr=2, Lo=.200, lo=.10, rf=.03, rw=14)
P['phone'] = pose(P['easy'], Ro=.27, Ru=1.055, Rf=.075, Re=.55, Rfo=-.10, Rfu=.95, Rff=.10, Rpo=-1, Rpu=.0, Rpf=.05, Rc=.55, Ri=.50, Rt=.3, nr=-5)
P['hips'] = pose(_o=.185, _u=.545, _f=.02, _e=1, _fo=-.75, _fu=-.65, _ff=.35, _po=-.6, _pu=.1, _pf=-.75, _c=.5, cp=-3)
P['open'] = pose(_o=.30, _u=.62, _f=.20, _e=.25, _fo=.35, _fu=.12, _ff=1, _po=.12, _pu=1, _pf=.1, _c=.15, _i=.08, _t=.05, cp=-2)
P['shrug'] = pose(P['open'], _o=.32, _u=.68, _f=.17, shrug=.030, np=6)
P['heart'] = pose(Ro=.045, Ru=.735, Rf=.150, Re=.35, Rfo=-.95, Rfu=.25, Rff=.05, Rpo=.0, Rpu=-.1, Rpf=-1, Rc=.12, Ri=.1)
P['reach'] = pose(_o=.14, _u=.80, _f=.34, _e=.15, _fo=-.05, _fu=.10, _ff=1, _po=-.75, _pu=-.65, _pf=.1, _c=.12, _i=.04, _t=.05, cp=6)
P['reach1'] = side(pose(P['easy'], cp=5, cw=12), 'R', o=.10, u=.82, f=.36, e=.1, fo=-.05, fu=.15, ff=1, po=-.2, pu=-1, pf=.1, c=.25, i=-.04, t=.1)
P['point'] = side(pose(P['easy']), 'R', o=.12, u=.80, f=.34, e=.15, fo=0, fu=.05, ff=1, po=-.4, pu=-.9, pf=0, c=.95, i=0, t=.75)
P['neck'] = pose(P['easy'], Ro=.105, Ru=.905, Rf=-.115, Re=.9, Rfo=-.75, Rfu=.45, Rff=-.35, Rpo=-.3, Rpu=.2, Rpf=1, Rc=.4, np=8, nr=6)
P['think'] = pose(P['easy'], Ro=.050, Ru=.875, Rf=.245, Re=.05, Rfo=-.45, Rfu=.85, Rff=.05, Rpo=-.35, Rpu=.0, Rpf=-1, Rc=.75, Ri=.35, Rt=.25, Lo=.030, Lu=.665, Lf=.185, Le=.1, Lfo=-1, Lfu=.1, Lff=.1, Lpo=0, Lpu=-.3, Lpf=-1, Lc=.45, np=4)
P['fists'] = pose(_o=.215, _u=.60, _f=.15, _e=.2, _fo=-.1, _fu=.2, _ff=1, _po=-1, _pu=0, _pf=0, _c=1, _i=1, _t=.8, cp=5)
P['low'] = pose(_o=.19, _u=.445, _f=.06, cp=9, np=14, shrug=-.012)
P['headhands'] = pose(_o=.255, _u=1.145, _f=.080, _e=.95, _fo=-.25, _fu=.9, _ff=-.15, _po=-1, _pu=0, _pf=-.1, _c=.2, _i=.15, cp=8, np=14, shrug=.02)
P['eyeshand'] = side(pose(P['easy']), 'R', o=.115, u=1.215, f=.285, e=.7, fo=-.95, fu=.1, ff=.1, po=0, pu=-1, pf=.05, c=.05, i=.05)
P['wave'] = side(pose(P['easy'], cr=-3), 'R', o=.36, u=1.08, f=.12, e=.8, fo=.10, fu=1, ff=.0, po=0, pu=0, pf=1, c=.05, i=.03, t=0)
P['armsup'] = pose(_o=.27, _u=1.10, _f=.08, _e=.6, _fo=.25, _fu=1, _ff=0, _po=-.2, _pu=.1, _pf=1, _c=.1, _i=.05, _t=0, cp=-8, np=-10)
P['balance'] = pose(_o=.47, _u=.80, _f=.03, _e=.6, _fo=1, _fu=.12, _ff=.05, _po=0, _pu=-1, _pf=.1, _c=.10, _i=.05, _t=0)
P['push'] = pose(_o=.10, _u=.66, _f=.30, _e=.45, _fo=-.05, _fu=.95, _ff=.25, _po=-.05, _pu=-.1, _pf=1, _c=.10, _i=.05, _t=.1, hp=8, cp=16, hz=-.10, hy=-.045, lf=.16, rf=-.26, rp=26, np=-8)
P['crouch'] = pose(hy=-.215, hz=-.055, hp=14, cp=16, np=-12, lf=.13, lo=.115, rf=-.10, ro=.11, rp=34, _o=.16, _u=.34, _f=.24, _e=.3, _fo=-.1, _fu=-.15, _ff=1, _po=-.5, _pu=-.7)
P['kneel'] = pose(hy=-.265, hz=-.02, hp=4, cp=8, lo=.10, lf=.20, ro=.085, rf=-.22, rp=62, _o=.15, _u=.36, _f=.20, _ff=.8, _fu=-.5)
P['sit'] = pose(hy=-.082, hz=-.03, hp=-4, cp=8, _o=.115, _u=.475, _f=.235, _e=.45, _fo=-.25, _fu=-.25, _ff=1, _po=-.2, _pu=-1, _pf=0, _c=.25, **{'.f': .27, '.o': .095})   # on a bench 0.41 m high
P['floor'] = pose(hy=-.415, hz=0, hp=-6, cp=20, np=4, lo=.105, lf=.31, ro=.105, rf=.29, _o=.10, _u=.255, _f=.30, _e=.6, _fo=-.7, _fu=-.2, _ff=.6, _po=-.3, _pu=-.4, _pf=-.9, _c=.4)   # knees drawn up
P['legsout'] = pose(P['floor'], cp=-8, hp=-14, lf=.41, rf=.40, lp=-55, rp=-52, _o=.21, _u=.085, _f=-.20, _fu=-.3, _ff=-1, _fo=.2, _pu=-1, _pf=0, _po=0, _e=.4, _c=.05)

def solve(root, turn, scale, ch, look=None, pins=None):
    """root (T,3), turn in radians, scale; ch: dict of channels (T,). look = (weight, world points): head and eyes follow. pins = {'L': (weight, wrist place, finger direction, palm direction) in the world}. Returns bones (T,21,3,4), eyes (T,2), hands."""
    T = len(root); one = np.ones(T); c = {k: np.broadcast_to(np.asarray(v, float), T) for k, v in ch.items()}; R = np.zeros((T, BONES, 3, 3)); O = np.zeros((T, BONES, 3))   # O: where the bone's rest pivot goes; vectors in person space
    yaw = ry(np.broadcast_to(turn, T).astype(float)); scale = np.broadcast_to(np.asarray(scale, float), T); pin = lambda q: ap(np.swapaxes(yaw, 1, 2), q - root) / scale[:, None]; pind = lambda q: ap(np.swapaxes(yaw, 1, 2), q); piv = {}
    def put(b, rot, at, rest): R[:, b] = rot; O[:, b] = at - ap(rot, rest); piv[b] = at
    hips = euler(c['hp'], c['hw'], c['hr']); hat = np.stack([c['hx'], .50 + c['hy'], c['hz']], -1); put(HIPS, hips, hat, PIV['hips'])
    chest = hips @ euler(c['cp'], c['cw'], c['cr']); cat = hat + ap(hips, PIV['chest'] - PIV['hips']); put(CHEST, chest, cat, PIV['chest']); nat = cat + ap(chest, PIV['head'] - PIV['chest'] + V(0, 0, 0)) + c['sq'][:, None] * V(0, 1, 0)
    ny, npt, eyes = c['nw'], c['np'], np.zeros((T, 2))
    if look is not None:
        w, at = look; eye = nat + ap(chest, V(0, .24, .05)); d = ap(np.swapaxes(chest, 1, 2), pin(np.broadcast_to(at, (T, 3))) - eye); wy = np.degrees(np.arctan2(d[:, 0], d[:, 2])); wy = np.where(wy < -150, 150 * np.sign(np.median(wy) + 1e-9), wy); wp = -np.degrees(np.arctan2(d[:, 1], np.hypot(d[:, 0], d[:, 2])))
        ty, tp = np.clip(wy, -78, 78), np.clip(wp, -48, 42); part = .84; ny = ny + w * ty * part; npt = npt + w * tp * part; low = .85 * np.clip(c['hp'] + c['cp'] + npt - 21, 0, None); npt = npt - low; eyes = np.stack([np.clip((wy - ty * part) * .00075, -.0145, .0145), np.clip(-(wp - tp * part + low) * .0010, -.013, .012)], -1) * w[:, None]   # with this much hair a bowed head has no face: the eyes do the rest
    head = chest @ euler(npt, ny, c['nr']); put(HEAD, head, nat, PIV['head']); hands = {}
    for s, m, b in (('L', V(1, 1, 1), ARML), ('R', MIR, ARMR)):
        g = {k: c[s + k] for k in SIDE}; a, w0 = A * m, PALM * m; sh = cat + ap(chest, SH * m - PIV['chest'] + V(0, 0, 0)) + c['shrug'][:, None] * V(0, 1, 0)
        goal = np.stack([g['o'] * m[0], g['u'], g['f']], -1); fing = norm(np.stack([g['fo'] * m[0], g['fu'], g['ff']], -1)); palm = np.stack([g['po'] * m[0], g['pu'], g['pf']], -1); body = ry(np.radians(c['hw'] + .75 * c['cw']))   # the hands go along when the body turns
        goal = ap(body, goal) + np.stack([c['hx'], c['hy'] * .9, c['hz'] * .7], -1) + ap(chest, V(0, .18, 0)) - V(0, .18, 0); fing, palm = ap(body, fing), ap(body, palm); pw = 0 * one
        if pins and s in pins: pw, wa, wf, wp_ = pins[s]; pw = np.broadcast_to(np.asarray(pw, float), T); q = pw[:, None]; goal = mix(goal, pin(np.broadcast_to(wa, (T, 3))), q); fing = norm(mix(fing, pind(np.broadcast_to(wf, (T, 3))), q)); palm = mix(palm, pind(np.broadcast_to(wp_, (T, 3))), q)
        d = goal - sh; r = np.linalg.norm(d, axis=-1); lim = (UP + LOW) * .9985; far = np.clip(r / lim, 1, None)[:, None]; d = d / far; r = np.clip(np.linalg.norm(d, axis=-1), .06, lim); u = norm(d); wrist = sh + d
        e = g['e'][:, None]; pole = norm(ap(chest, norm(V(.35, -.75, -.75) * m) * (1 - np.abs(e)) + np.where(e > 0, V(1, -.12, -.25) * m, V(-.25, -.9, -.3) * m) * np.abs(e))); pole = pole - (pole * u).sum(-1, keepdims=True) * u; pole = norm(pole)
        k = (UP * UP + r * r - LOW * LOW) / (2 * r); hh = np.sqrt(np.maximum(UP * UP - k * k, 1e-8)); elbow = sh + u * k[:, None] + pole * hh[:, None]; f1, f2 = norm(elbow - sh), norm(wrist - elbow); rest = frame(a[None], V(0, 0, 1)[None])[0]; inv = rest.T
        hr = np.stack([norm(fing), np.cross(norm(np.cross(fing, palm) * m[0]), norm(fing)) * m[0], norm(np.cross(fing, palm) * m[0])], -1); h0 = np.stack([a, np.cross(np.cross(a, w0) * m[0], a) * m[0], np.cross(a, w0) * m[0]], -1)   # axes of the hand: fingers, palm, thumb side
        hand = hr @ h0.T; fore = frame(f2, -pole); thumbway = ap(hand, V(0, 0, 1)); flat = norm(thumbway - (thumbway * f2).sum(-1, keepdims=True) * f2); twist = np.arctan2((np.cross(-pole, flat) * f2).sum(-1), (-pole * flat).sum(-1)); twist = np.unwrap(twist); twist = np.clip(twist - 2 * np.pi * np.round(np.median(twist) / (2 * np.pi)), -3.4, 3.4)   # a turned hand turns the whole arm: a little in the shoulder, half of the rest in the elbow, half in the wrist
        lift = np.clip(twist * .3, -.36, .36); half = turn_about(f2, lift + (twist - lift) * .5) @ frame(f2, -pole); upper = turn_about(f1, lift) @ frame(f1, -pole); TWIST[s] = twist
        put(b, upper @ inv, sh, SH * m); put(b + 1, half @ inv, elbow, EL * m); put(b + 2, hand, wrist, WR * m); hx = np.cross(a, w0)   # turning about hx takes the fingers towards the palm
        for q, ang, u0, w1, z0 in ((3, g['c'] * 1.95, .058, .004, 0), (4, g['i'] * 1.85, .058, .004, .018), (5, g['t'] * -1.0, .016, .004, .022)):
            p0 = WR * m + a * u0 + w0 * w1 + V(0, 0, z0); rot = hand @ (turn_about(hx, ang) if q < 5 else turn_about(a, ang * m[0]) @ turn_about(hx, -ang * .5)); put(b + q, rot, wrist + ap(hand, p0 - WR * m), p0)
        hands[s] = (wrist, hand, a, w0)
    for s, m, b in (('l', V(1, 1, 1), LEGL), ('r', MIR, LEGR)):
        g = {k: c[s + k] for k in FOOT}; hip = hat + ap(hips, HIPJ * m - PIV['hips']); fy = ry(np.radians(g['w']) * m[0]); pit = np.radians(g['p']); ball = np.where((pit > 0)[:, None], V(0, 0, .070), V(0, 0, -.050)); fr = fy @ rx(pit); base = np.stack([g['o'] * m[0], g['u'], g['f']], -1); ank = base + ap(fy, ball) + ap(fr, V(0, .085, 0) - ball)
        l1, l2 = np.linalg.norm(KNEE - HIPJ), np.linalg.norm(ANK - KNEE); d = ank - hip; r = np.linalg.norm(d, axis=-1); lim = (l1 + l2) * .9995; d = d / np.clip(r / lim, 1, None)[:, None]; r = np.clip(np.linalg.norm(d, axis=-1), .05, lim); u = norm(d); foot = hip + d; pole = norm(ap(fy, V(.10, 0, 1) * m) * .7 + ap(hips, V(.10, 0, 1) * m) * .6 + V(0, .02, 0)); pole = norm(pole - (pole * u).sum(-1, keepdims=True) * u)
        k = (l1 * l1 + r * r - l2 * l2) / (2 * r); hh = np.sqrt(np.maximum(l1 * l1 - k * k, 1e-9)); knee = hip + u * k[:, None] + pole * hh[:, None]; a1, a2 = norm((KNEE - HIPJ) * m), norm((ANK - KNEE) * m)
        put(b, frame(norm(knee - hip), pole) @ frame(a1[None], V(0, 0, 1)[None])[0].T, hip, HIPJ * m); put(b + 1, frame(norm(foot - knee), pole) @ frame(a2[None], V(0, 0, 1)[None])[0].T, knee, KNEE * m); put(b + 2, fr, foot, ANK * m)
    M = np.zeros((T, BONES, 3, 4)); M[..., :3] = np.einsum('tij,tbjk,t->tbik', yaw, R, scale); M[..., 3] = np.einsum('tij,tbj,t->tbi', yaw, O, scale) + root[:, None]
    return M, eyes, hands
def where(M, bone, rest): return np.einsum('tij,j->ti', M[:, bone, :, :3], np.asarray(rest, float)) + M[:, bone, :, 3]   # where a spot of the body (given as built) is now

# ---- faces. Names as in engine/acting.js; the numbers for the shader are in src/person.h
FACE = dict(open=.80, browT=0, browY=0, browA=0, smile=.5, lid=0, wide=0, gape=0, teeth=1, pupil=1, lookX=.2, lookY=-.1, skew=0, wet=0, tear=0, blush=0, sweat=0, lids=0)
def emotions(kit):
    import re; out = {}
    for m in re.finditer(r"^  (\w+): \{ v: '[^']+', f: \{([^}]*)\}, b: \{([^}]*)\}, g: '(\w+)', e: ([\d.]+)", open(kit + '/engine/acting.js').read(), re.M):
        num = lambda s: {k: float(v) for k, v in re.findall(r'(\w+): (-?[\d.]+)', s)}; out[m[1]] = dict(f=num(m[2]), b=num(m[3]), g=m[4], e=float(m[5]))
    return out
def face_rows(f, T, who=None):   # named face values (T,) -> the 24 numbers of the shader
    g = {k: np.broadcast_to(np.asarray(f.get(k, v), float), T) for k, v in FACE.items()}; o = np.zeros((T, 24)); who = who or {}; op = np.clip(g['open'], 0, 1.5)
    lid = np.where(op < .8, mix(-.036, .026, op / .8), .026 + (op - .8) * .052); o[:, 0] = g['lookX'] * .02 if np.ndim(f.get('eyes')) == 0 else 0; o[:, 0] = np.clip(g['lookX'], -1, 1) * .0135; o[:, 1] = np.clip(g['lookY'], -1, 1) * .012; o[:, 2] = lid; o[:, 3] = -.060 + g['lid'] * .030
    o[:, 4] = g['browY'] * .030; o[:, 5] = .10 + g['browT'] * .42; o[:, 6] = g['browA'] * .020; o[:, 7] = 5.0 - g['browT'] * 1.5; sm = g['smile']; o[:, 8] = np.where(sm > 0, .5 + sm * 9.4, .5 + sm * 9.5); o[:, 9] = g['gape']; o[:, 10] = .052 + g['wide'] * .012 + np.maximum(sm, 0) * .004 - .002; o[:, 11] = .10 * np.sign(.2) * (1 if who.get('crooked', True) else .2) + g['skew'] * .22
    o[:, 12] = g['pupil']; o[:, 13] = .28 + g['blush'] * .5; o[:, 14] = g['tear']; o[:, 15] = g['teeth']; big = who.get('eye', 1); o[:, 16] = .046 * big * (1 + .04 * np.clip(op - 1, 0, 1)); o[:, 17] = .052 * big * (1 + .10 * np.clip(op - 1, 0, 1)); o[:, 18] = who.get('iris', 1); o[:, 19] = who.get('lashes', 0)
    o[:, 20] = who.get('worn', 0); o[:, 21] = who.get('tan', 0); o[:, 22] = who.get('freckles', 1); o[:, 23] = g['sweat']; return o
def blinks(T, seed=0, every=3.2):   # 1 = open, 0 = shut. The shape is made for 24 pictures per second and followed at any other speed
    r = np.random.default_rng(seed); n = T if FPS == 24 else int(np.ceil(T * 24 / FPS)) + 2; o = np.ones(n); t = r.uniform(.8, every)
    while t * 24 < n:
        for k, v in enumerate((.55, .02, .12, .55, .88)):
            i = int(t * 24) + k
            if i < n: o[i] = min(o[i], v)
        t += r.uniform(.55, 1.45) * every if r.random() > .16 else .32
    return o if FPS == 24 else np.interp(np.arange(T) / FPS, np.arange(n) / 24, o)
