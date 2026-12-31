"""The director: a shot is a function that says who does what and where the camera is; this file turns it into a shot file for meadow_film.
Used by film/<name>/shots.py. Everything is in metres and seconds; the ground, the light and the 12 steps come from the renderer."""
import json, os, sys, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *
import rig
FRAME = dict(eye=3, target=3, roll=1, fov=1, focus=1, blur=1, time=1, calm=1, bare=1, fog=1, fogFrom=1, exposure=1, colour=1, warmth=1, vignette=1, black=1, white=1, grain=1, near=3, nearSize=1, sun=3, sunColor=3, skyTint=3, lamp=1, river=1, wind=1, contrast=1, focusWide=1, spare=1)   # the order of `Moment` in film/stage.h
SUN = norm(V(-.66, .345, -.67)); LIGHT = dict(roll=0, fov=36, focus=3, blur=.5, time=0, calm=0, bare=0, fog=1, fogFrom=16, exposure=1, colour=1, warmth=0, vignette=.22, black=0, white=0, grain=.022, sun=SUN, sunColor=V(4.30, 2.80, 1.50), skyTint=V(1, 1, 1), lamp=1, wind=1, contrast=.12, focusWide=.12, spare=0)
WHO = dict(you=dict(id=1, eye=1), later=dict(id=2, eye=1), old=dict(id=3, eye=1), mila=dict(id=4, eye=1.06, lashes=1, scale=.78), abel=dict(id=5, eye=.92, freckles=0, scale=.98), mum=dict(id=6, eye=.98, lashes=1, freckles=.3, scale=1.04))

class Ground:
    def __init__(s, file): b = open(file, 'rb').read(); s.x, s.z, s.step, _ = np.frombuffer(b, '<f4', 4); s.nx, s.nz = np.frombuffer(b, '<i4', 2, 16); s.h = np.frombuffer(b, '<f4', offset=24).reshape(s.nz, s.nx)
    def __call__(s, x, z):
        u, v = np.clip((np.asarray(x, float) - s.x) / s.step, 0, s.nx - 1.001), np.clip((np.asarray(z, float) - s.z) / s.step, 0, s.nz - 1.001); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; h = s.h
        return (h[j, i] * (1 - a) + h[j, i + 1] * a) * (1 - b) + (h[j + 1, i] * (1 - a) + h[j + 1, i + 1] * a) * b
def matrix(at, rot=None, scale=1):   # (T, 3, 4)
    at = np.atleast_2d(np.asarray(at, float)); T = len(at); rot = np.broadcast_to(np.eye(3) if rot is None else rot, (T, 3, 3)); s = np.asarray(scale, float); s = s[:, None] if s.ndim == 2 else s.reshape(-1, 1, 1) if s.ndim == 1 else s
    return np.concatenate([rot * s, at[:, :, None]], -1)
def times(m, k):   # one matrix after the other
    return np.concatenate([m[..., :3] @ k[..., :3], (m[..., :3] @ k[..., 3:]) + m[..., 3:]], -1)
def about(rot, p): p = np.asarray(p, float); return np.concatenate([rot, (p - ap(rot, p))[..., None]], -1)

class Person:
    def __init__(s, shot, who, at=(0, 0, 0), turn=0, scale=None, **look):
        s.shot, s.name = shot, who; w = WHO[who]; s.id = w['id']; s.look_ = {**w, **look}; T = shot.T; s.scale = (scale or w.get('scale', 1)) * np.ones(T); s.root = np.broadcast_to(np.asarray(at, float), (T, 3)).copy(); s.turn = np.radians(np.broadcast_to(np.asarray(turn, float), T)).copy(); s.ch = {k: np.full(T, float(v)) for k, v in STAND.items()}
        s.f = {k: np.full(T, float(v)) for k, v in FACE.items()}; s.eyesTo = None; s.pins = {}; s.seen = np.ones(T); s.life = 1.; s.seed = zlib.crc32(who.encode()) % 1000; s.blink = True; s.bones = None; s.tilt = None; s.talk = np.zeros(T); shot.people.append(s)
    def on(s, ground=None):   # stand on the ground (or on a function of x and z)
        s.root[:, 1] = (ground or s.shot.ground)(s.root[:, 0], s.root[:, 2]); return s
    def poses(s, *keys, soft=True):   # (time, pose[, ease]) ...
        names = list(STAND); rows = track(s.shot.t, [(k[0], [k[1][n] for n in names]) + tuple(k[2:]) for k in keys])
        for i, n in enumerate(names):
            x = rows[:, i]
            if soft and np.ptp(x) > 1e-6: x = spring(x, 2.9 if n[0] in 'LR' else 3.6, .60 if n[0] in 'LR' else .8) if n[0] not in 'lr' or n in ('nr', 'np', 'nw') else x
            s.ch[n] = x.copy()
        return s
    def add(s, **kw):
        for k, v in kw.items():
            for q in ([k] if k in s.ch else ['L' + k[1:], 'R' + k[1:]] if k[0] == '_' else ['l' + k[1:], 'r' + k[1:]]): s.ch[q] = s.ch[q] + v
        return s
    def look(s, *keys, w=1):   # (time, point) or (time, person): where head and eyes go
        s.eyesTo = (w, keys); return s
    def walk(s, path, start=0, speed=.62, run=False, stride=None, arms=1, phase=0, face=True, bounce=1):
        """path: points (x, z). The feet stay where they touch the ground. After the path ends the person stands."""
        t = s.shot.t; p = np.asarray(path, float); seg = np.linalg.norm(np.diff(p, axis=0), axis=1); far = np.r_[0, np.cumsum(seg)]; L = far[-1]; n = max(int(L / .02), 2); u = np.linspace(0, L, n); xs = np.stack([np.interp(u, far, p[:, k]) for k in (0, 1)], -1)
        for _ in range(3): k = max(3, int(.35 / .02) | 1); pad = np.r_[np.repeat(xs[:1], k // 2, 0), xs, np.repeat(xs[-1:], k // 2, 0)]; xs = np.stack([np.convolve(pad[:, q], np.ones(k) / k, 'valid') for q in (0, 1)], -1) if L > 1 else xs   # corners become curves
        sp = np.asarray(speed, float); v = np.broadcast_to(sp, len(t)) * smooth(start - .05, start + .35, t); d = np.cumsum(v) / FPS; left = np.clip(L - d, 0, None); brake = .28 if not run else .5; d = np.where(left < brake, L - brake * np.exp(-(np.maximum(d - (L - brake), 0)) / brake), d); d = np.minimum(d, L); now = np.r_[np.diff(d), 0][:len(d)] * FPS; now[-1] = now[-2] if len(now) > 1 else 0
        at = lambda q: np.stack([np.interp(np.clip(q, 0, L), u, xs[:, k]) for k in (0, 1)], -1); ahead = at(d + .10) - at(d - .10); yaw = np.unwrap(np.arctan2(ahead[:, 0], ahead[:, 1])); g = s.shot.ground if s.shot.floor is None else s.shot.floor; q = at(d); s.root[:, 0], s.root[:, 2] = q[:, 0], q[:, 1]
        if face: s.turn[:] = yaw
        st = (stride or (.46 if not run else .92)) * s.scale[0]; size = np.clip(now / np.maximum(sp if sp.ndim == 0 else sp.max(), .05), 0, 1); size = smooth(0, .75, size); ph = d / (2 * st) + phase; s.step = ph; share = .60 if not run else .36; feet = {}; ground = lambda a: g(a[:, 0], a[:, 1]); s.root[:, 1] = ground(q); base = s.root[:, 1].copy()
        for sg, name, off in ((1, 'l', 0.), (-1, 'r', .5)):
            c = (ph + off) % 1; down = c < share; k = np.where(down, 0, (c - share) / (1 - share)); reach = st * 2 * share / 2; z = np.where(down, reach - c / share * reach * 2, -reach + (k * k * (3 - 2 * k)) * reach * 2); lift = np.sin(np.pi * np.clip(k, 0, 1)) ** 1.2 * (.075 if not run else .20); pitch = np.where(down, 38 * smooth(.62, 1, c / share) - 14 * smooth(.16, 0, c / share), 40 * (1 - smooth(0, .45, k)) + (38 if run else 14) * np.sin(np.pi * k) - 14 * smooth(.65, 1, k))
            foot = q + np.stack([np.sin(yaw) * z * size, np.cos(yaw) * z * size], -1); s.ch[name + 'f'] = z * size / s.scale; s.ch[name + 'u'] = (lift * size + ground(foot) - base) / s.scale; s.ch[name + 'p'] = pitch * size; s.ch[name + 'o'] = np.full(len(t), .062)
        up = np.cos(4 * np.pi * (ph - .06)) if not run else np.cos(4 * np.pi * (ph - share / 2 - .02)); s.ch['hy'] = s.ch['hy'] + size * bounce * (-.022 + .014 * -up if not run else -.050 - .040 * up); sw = np.sin(2 * np.pi * (ph + .06)); s.ch['hx'] = s.ch['hx'] + .016 * size * -np.cos(2 * np.pi * (ph - .05)) * bounce; s.ch['hw'] = s.ch['hw'] - 9 * sw * size * (1.4 if run else 1) * -1; s.ch['cw'] = s.ch['cw'] - 17 * sw * size * (1.35 if run else 1); s.ch['cp'] = s.ch['cp'] + (13 if run else 3) * size; s.ch['cr'] = s.ch['cr'] + 2 * size * np.cos(2 * np.pi * ph); s.ch['np'] = s.ch['np'] - (9 if run else 1) * size + 2 * size * up
        for sg, name in ((1, 'L'), (-1, 'R')):
            k = arms * size if not isinstance(arms, dict) else arms.get(name, 1) * size; w = -sg * sw * -1 * k
            if run: tgt = dict(o=.215 - .05 * np.maximum(-w, 0), u=.60 + .16 * np.maximum(-w, 0) + .02 * w, f=.13 - .20 * w, fo=-.15, fu=.55, ff=.9, po=-1, pu=0, pf=0, c=.85, i=.8, t=.6, e=.25)
            else: tgt = dict(o=.205 - .02 * np.maximum(-w, 0), u=.455 + .035 * np.abs(w) + .02 * np.maximum(-w, 0), f=.05 - .15 * w, ff=.12 - .5 * w)
            for q_, val in tgt.items(): s.ch[name + q_] = mix(s.ch[name + q_], val, k)
        return s
    def feel(s, *keys):   # (time, emotion[, strength]) ...: face and posture; the change is acted (eyes close, then open past the new look)
        E = s.shot.film.emotions; t = s.shot.t; ks = [(k[0], E[k[1]], k[2] if len(k) > 2 else 1.) for k in keys]
        for n in ('open', 'browT', 'browY', 'browA', 'smile', 'lid', 'wide', 'pupil', 'skew', 'wet', 'tear', 'blush', 'sweat', 'lookX', 'lookY'):
            rest = FACE[n] if n not in ('smile', 'lookX', 'lookY') else (.25 if n == 'smile' else 0); s.f[n] = track(t, [((a if i == 0 else a), rest + (e['f'].get(n, rest) - rest) * k) if i == 0 else (a + .30, rest + (e['f'].get(n, rest) - rest) * k) for i, (a, e, k) in enumerate(ks)] + [(a, rest + (ks[i][1]['f'].get(n, rest) - rest) * ks[i][2]) for i, (a, _, _) in enumerate(ks[1:])]) if len(ks) > 1 else np.full(len(t), rest + (ks[0][1]['f'].get(n, rest) - rest) * ks[0][2])
        for a, e, k in ks[1:]: c = (t - a) / .34; s.f['open'] = s.f['open'] * np.where((c > 0) & (c < 1), 1 - .75 * np.exp(-((c - .3) / .16) ** 2), np.where((c >= 1) & (c < 2.4), 1 + .07 * np.exp(-(c - 1) * 3), 1))
        deg = lambda n: track(t, [(ks[0][0], np.degrees(ks[0][1]['b'].get(n, 0)) * ks[0][2])] + [q for i in range(1, len(ks)) for q in ((ks[i][0], np.degrees(ks[i - 1][1]['b'].get(n, 0)) * ks[i - 1][2]), (ks[i][0] + .4, np.degrees(ks[i][1]['b'].get(n, 0)) * ks[i][2]))])
        s.add(nr=deg('headRoll') * .8, np=deg('headPitch') * .9, nw=deg('headYaw') * .6, cp=deg('lean') * .8, hy=track(t, [(k[0], k[1]['b'].get('headUp', 0) * k[2] * .6) for k in ks])); s.energy = np.interp(t, [k[0] for k in ks], [k[1]['e'] for k in ks]); return s
    def say(s, line, at, feel=True, hands=True, k=1.):   # speaks a recorded line from second `at`: mouth, face, nods and gestures follow the voice
        F = s.shot.film; tm = F.timing.get(line); L = F.lines[line]; t = s.shot.t; amp = np.array(tm['amp']); u = t - at; a = np.interp(u, np.arange(len(amp)) / 24, amp, 0, 0); s.talk = np.maximum(s.talk, (u > 0) & (u < tm['dur'])); words = tm['words']; big = max(np.percentile(amp, 92), .05); a = np.clip(a / big, 0, 1.15); wide = np.zeros(len(t)); shut = np.zeros(len(t)); s.beats = beat_times(L, tm)
        for w in words:   # letters shape the mouth: o and u round, e and i wide, m b p closed
            n = max(len(w['w']), 1)
            for i, ch in enumerate(w['w'].lower()): c = w['s'] + (i + .5) / n * (w['e'] - w['s']); g = np.exp(-((u - c) / .055) ** 2); wide += g * (-.85 if ch in 'ouw' else .5 if ch in 'eiy' else .15 if ch == 'a' else 0); shut += g * (ch in 'mbpfv')
        gape = a ** .8 * (1 - .85 * np.clip(shut, 0, 1)) * .050 * k; s.f['gape'] = np.maximum(s.f['gape'], spring(gape, 7, .8)); talk = (a > .03) * 1.; s.f['wide'] = s.f['wide'] * (1 - .6 * talk) + np.clip(wide, -1, 1) * talk * .9; nod = np.zeros(len(t))
        for w in words: j = int(w['s'] * 24); loud = amp[j:max(j + 1, int(w['e'] * 24))].max() if j < len(amp) else 0; nod += np.exp(-((u - w['s'] - .10) / .10) ** 2) * (loud > big * .72)
        e = np.interp(u, [b[0] for b in s.beats], [F.emotions[b[1]]['e'] for b in s.beats]); s.add(np=3.2 * nod * (.5 + .5 * e) * k, nw=2.2 * wobble(t, .8, s.seed + 5) * talk * e, cp=1.3 * nod * e); s.f['browY'] = s.f['browY'] + .16 * nod * k
        if feel: s.feel(*[(at + b[0] - .12, b[1]) for b in s.beats])
        if hands:
            G = dict(open='open', heart='heart', reach='reach', fist='fists', neck='neck', low='low', point='point', guard='fists', gut='heart'); keys = [(0, s.now(0))]
            for b, nx in zip(s.beats, s.beats[1:] + [(tm['dur'], '')]):
                p = G.get(F.emotions[b[1]]['g'])
                if p: keys += [(at + b[0] - .05, keys[-1][1]), (at + b[0] + .42, P[p])]
            keys += [(at + tm['dur'] - .1, keys[-1][1]), (at + tm['dur'] + .5, keys[0][1])]; keep = {c: v.copy() for c, v in s.ch.items() if c[0] not in 'LR'}; s.poses(*sorted(keys, key=lambda q: q[0])); s.ch.update(keep); s.add(_u=.012 * nod)
        return s
    def now(s, i): return {k: float(v[i]) for k, v in s.ch.items()}
    def pin(s, hand, at, fingers, palm, w=1): s.pins[hand] = (w, at, norm(np.asarray(fingers, float)), np.asarray(palm, float)); return s   # hold a hand at a place in the world
    def done(s):
        if s.bones is not None: return s.bones
        T, t = s.shot.T, s.shot.t; b = np.sin(2 * np.pi * t / 3.4 + s.seed) * s.life; s.add(cp=-.9 * b, shrug=.0035 * b, _u=.004 * b, cr=.9 * wobble(t, .11, s.seed) * s.life, hx=.004 * wobble(t, .09, s.seed + 1) * s.life, nr=1.1 * wobble(t, .16, s.seed + 2) * s.life, nw=1.6 * wobble(t, .13, s.seed + 3) * s.life, np=.9 * wobble(t, .19, s.seed + 4) * s.life); lk = None
        if s.eyesTo:
            w, ks = s.eyesTo; pts = []
            for k in ks: v = k[1]; v = v.eyes() if isinstance(v, Person) else np.broadcast_to(np.asarray(v, float), (T, 3)); pts.append((k[0], v))
            at = pts[0][1].copy()
            for k, v in pts[1:]: at = mix(at, v, EASE['io'](np.clip((t - k) / .45, 0, 1))[:, None])
            lk = (np.broadcast_to(np.asarray(w, float), T), at)
        if s.tilt is not None:   # the whole body turned about a point: (turn, point)
            R, c = np.broadcast_to(s.tilt[0], (T, 3, 3)), np.broadcast_to(np.asarray(s.tilt[1], float), (T, 3)); Ri = np.swapaxes(R, 1, 2); back = lambda q: ap(Ri, np.broadcast_to(q, (T, 3)) - c) + c; lk = lk and (lk[0], back(lk[1])); s.pins = {k: (w, back(a), ap(Ri, np.broadcast_to(f_, (T, 3))), ap(Ri, np.broadcast_to(q, (T, 3)))) for k, (w, a, f_, q) in s.pins.items()}
        s.bones, eyes, s.hand = solve(s.root, s.turn, s.scale, s.ch, lk, s.pins)
        if s.tilt is not None: X = matrix(c - ap(R, c), R); s.bones = times(np.repeat(X[:, None], BONES, 1).reshape(-1, 3, 4), s.bones.reshape(-1, 3, 4)).reshape(T, BONES, 3, 4)
        f = dict(s.f)
        if s.blink: b = blinks(T, s.seed); f['open'] = f['open'] * b
        s.rows = face_rows(f, T, s.look_); small = np.stack([wobble(np.floor(t * 1.7) / 1.7, .9, s.seed + 7), wobble(np.floor(t * 1.3) / 1.3, .9, s.seed + 8)], -1) * [.0012, .0008] * s.life; s.rows[:, 0:2] = np.clip((s.rows[:, 0:2] * (.4 if s.eyesTo else 1) + eyes + small), [-.0175, -.014], [.0175, .014]); return s.bones
    def eyes(s): return where(s.done(), HEAD, V(0, 1.10, .24)) if s.eyesTo is None or s.bones is not None else s.root + V(0, 1.12, 0) * s.scale[:, None]
    def spot(s, bone, p): return where(s.done(), bone, p)
    def hold(s, side_, u=.062, w=.030, z=0.):   # where a thing in the hand is, and how the hand is turned: columns = fingers, towards the palm, thumb side (as seen by the left hand)
        s.done(); m = V(1, 1, 1) if side_ == 'L' else MIR; b = HANDL if side_ == 'L' else HANDR; p = where(s.bones, b, WR * m + A * m * u + PALM * m * w + V(0, 0, z)); r = s.bones[:, b, :, :3]; r = r / np.linalg.norm(r[:, :, :1], axis=1, keepdims=True); return p, np.stack([ap(r, A * m), ap(r, PALM * m), ap(r, V(0, 0, 1))], -1)
def beat_times(line, tm):   # when each acted part of a line starts
    out, i, W = [], 0, tm['words']
    for b in line['beats']: out.append((W[min(i, len(W) - 1)]['s'] if W else 0, b['emo'])); i += len(b['text'].split())
    return out

class Thing:
    def __init__(s, shot, name, bones=1): s.shot, s.name, s.n = shot, name, bones; T = shot.T; s.m = np.zeros((T, bones, 3, 4)); s.m[..., :3] = np.eye(3); s.seen = np.ones(T); s.tint = np.zeros((T, 4)); s.param = np.zeros((T, 4)); shot.things.append(s)
    def at(s, pos, rot=None, scale=1): T = s.shot.T; m = matrix(np.broadcast_to(np.asarray(pos, float), (T, 3)), rot, scale); s.m[:] = m[:, None]; return s
class Dog(Thing):   # joints: neck, legs at the hips, tail, ears
    def __init__(s, shot, at, turn=0): super().__init__(shot, 'dog', 9); T = shot.T; s.pos = np.broadcast_to(np.asarray(at, float), (T, 3)).copy(); s.turn = np.radians(np.broadcast_to(np.asarray(turn, float), T)).copy(); s.a = {k: np.zeros(T) for k in ('pitch', 'roll', 'headp', 'heady', 'headr', 'fl', 'fr', 'bl', 'br', 'tail', 'tailup', 'ear', 'sit')}
    def set(s, **k):
        for q, v in k.items(): s.a[q] = s.a[q] * 0 + v
        return s
    def leap(s): return s.set(pitch=-24, headp=-6, headr=8, fl=-62, fr=-50, bl=58, br=48, tail=16, tailup=-20, ear=-75)
    def done(s):
        a = s.a; body = matrix(s.pos, ry(s.turn) @ rz(np.radians(a['roll']))); mid = about(rx(np.radians(a['pitch'] + 32 * -a['sit'])), V(0, .20, -.10)); body = times(body, mid); body[:, :, 3] += np.stack([0 * a['sit'], -.105 * a['sit'], 0 * a['sit']], -1); s.m[:, 0] = body; r = lambda p, y=0, z=0: euler(p + 0 * a['sit'], y + 0 * a['sit'], z + 0 * a['sit'])
        head = times(body, about(r(a['headp'] + 24 * a['sit'], a['heady'], a['headr']), V(0, .31, .14))); s.m[:, 1] = head
        for i, k, p, q in ((2, 'fl', V(.056, .20, .115), 30), (3, 'fr', V(-.056, .20, .115), 30), (4, 'bl', V(.056, .20, -.150), -46), (5, 'br', V(-.056, .20, -.150), -46)): s.m[:, i] = times(body, about(r(a[k] + q * a['sit'] * (1 if i < 4 else 1)), p))
        s.m[:, 6] = times(body, about(r(a['tailup'], a['tail']), V(0, .285, -.205)))
        for i, d in ((7, 1), (8, -1)): s.m[:, i] = times(head, about(r(0, 0, a['ear'] * -d * .9), V(d * .058, .478, .180)))
class Duck(Thing):
    def __init__(s, shot, at, turn=0, size=1.): super().__init__(shot, 'duck', 6); T = shot.T; s.pos = np.broadcast_to(np.asarray(at, float), (T, 3)).copy(); s.turn = np.radians(np.broadcast_to(np.asarray(turn, float), T)).copy(); s.size = size; s.a = {k: np.zeros(T) for k in ('pitch', 'roll', 'headp', 'heady', 'headr', 'heado', 'wings', 'lf', 'rf')}; s.rot = None
    set = Dog.set
    def walk(s, path, start=0, speed=.35):
        k = Person.__new__(Person); k.shot = s.shot; T = s.shot.T; k.scale = np.ones(T); k.root = np.zeros((T, 3)); k.turn = np.zeros(T); k.ch = {q: np.zeros(T) for q in STAND}; k.walk(path, start, speed, stride=.10); s.pos = k.root; s.turn = k.turn; p = 2 * np.pi * k.step; go = np.clip(np.abs(k.ch['lf']) + np.abs(k.ch['rf']) + .02, 0, .08) / .08; s.set(roll=9 * np.sin(p) * go, lf=30 * np.sin(p) * go, rf=-30 * np.sin(p) * go, headp=-7 * np.cos(2 * p) * go); return s
    def fly(s): return s.set(pitch=-30, headp=22, wings=1.25 + .65 * np.sin(2 * np.pi * 7 * s.shot.t), lf=55, rf=55)
    def done(s):
        a = s.a; z = 0 * a['pitch']; body = matrix(s.pos, (ry(s.turn) if s.rot is None else s.rot) @ euler(a['pitch'], z, a['roll']), s.size); s.m[:, 0] = body; s.m[:, 1] = times(body, about(euler(a['headp'], a['heady'], a['headr']), V(0, .125, .075)))
        for i, d in ((2, 1), (3, -1)): s.m[:, i] = times(body, about(rz(d * a['wings']), V(d * .052, .140, .02)))
        for i, d, k in ((4, 1, 'lf'), (5, -1, 'rf')): s.m[:, i] = times(body, about(rx(np.radians(a[k])), V(d * .026, .060, 0)))

HERE = os.path.dirname(os.path.abspath(__file__)); FONT = [HERE + '/fonts/Rubik-Bold.ttf', HERE + '/fonts/Dela.ttf', HERE + '/fonts/Rubik-Medium.ttf']
def letters(text, size, fill=(255, 255, 255, 255), edge=0, edgefill=(18, 12, 10, 255), font=None, shadow=0, space=0):   # a picture of a line of text
    size, edge, shadow, space = size * SHARP, edge * SHARP, shadow * SHARP, space * SHARP; f = ImageFont.truetype(font or FONT[0], size); w = sum(f.getlength(c) + space for c in text) if space else f.getlength(text); pad = edge + shadow * 3 + 8 * SHARP; im = Image.new('RGBA', (int(w) + pad * 2, int(size * 1.35) + pad * 2), (*edgefill[:3], 0)); d = ImageDraw.Draw(im)
    def put(dr, x, y, fl, st):
        if space:
            for c in text: dr.text((x, y), c, font=f, fill=fl, stroke_width=st, stroke_fill=edgefill); x += f.getlength(c) + space
        else: dr.text((x, y), text, font=f, fill=fl, stroke_width=st, stroke_fill=edgefill)
    if shadow:
        from PIL import ImageFilter; sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); put(ImageDraw.Draw(sh), pad, pad + shadow // 2, (0, 0, 0, 215), edge); im = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(shadow)), im); d = ImageDraw.Draw(im)
    put(d, pad, pad, fill, edge); im.sharp = SHARP; return im
def width(im): return im.width / getattr(im, 'sharp', 1)   # in pixels of a 1920 x 1080 frame

class Shot:
    floor = None
    def __init__(s, film, dur, **light): s.film, s.ground, s.dur = film, film.floor, dur; s.T = max(1, int(round(dur * FPS))); s.t = np.arange(s.T) / FPS; s.people, s.things, s.ropes, s.leaves, s.signs, s.cards = [], [], [], [], [], []; s.m = {k: np.broadcast_to(np.asarray(v, float), (s.T,) + (() if np.ndim(v) == 0 else np.shape(v))).copy() for k, v in LIGHT.items()}; s.set(time=film.clock + s.t); s.set(**light); s.sound = []; s.eyeOf = None; s.near = None; s.late = []; s.start = 0.
    def at(s, line, beat=0): return s.film.reel.when(line, beat) - s.start   # when a line (or its second emotion) starts, in seconds of this shot
    def end(s, line): return s.at(line) + s.film.timing[line]['dur']
    def word(s, line, w, nth=0): return s.film.reel.word(line, w, nth) - s.start
    def later(s, fn): s.late.append(fn); return s   # for things that depend on where hands and heads end up
    def fx(s, name, t=0., gain=1.): s.sound.append((t, name, gain)); return s
    def set(s, **k):
        for q, v in k.items():
            v = np.asarray(v, float); need = () if FRAME[q] == 1 else (FRAME[q],); s.m[q] = np.broadcast_to(v if v.ndim > len(need) else v, (s.T,) + need).copy()
        return s
    def person(s, who, *a, **k): return Person(s, who, *a, **k)
    def thing(s, name, pos=None, rot=None, scale=1): o = Thing(s, name); return o.at(pos, rot, scale) if pos is not None else o
    def camera(s, *keys, fov=None, focus=None, shake=.0, roll=0, ease='io', breathe=1.):
        """keys: (time, eye, target[, angle[, ease]]). focus: a point, a person or metres. A hand holds this camera: it is never quite still."""
        full = [(k[0], (*k[1], *k[2], k[3] if len(k) > 3 and k[3] else fov or 36)) + ((k[4],) if len(k) > 4 else (ease,)) for k in keys]; r = track(s.t, full); w = wobble(s.t, .16, int(abs(r[0, 0] * 91 + r[0, 2] * 37)) % 997, 6) * breathe; far = np.linalg.norm(r[:, 3:6] - r[:, :3], axis=1)[:, None]; q = wobble(s.t, 5.5, 5, 6) * np.broadcast_to(np.asarray(shake, float), s.T)[:, None]
        s.m['eye'] = r[:, :3] + w[:, :3] * .0035 * far + q[:, :3] * .02 * far; s.m['target'] = r[:, 3:6] + w[:, 3:] * .0045 * far + q[:, 3:] * .035 * far; s.m['fov'] = r[:, 6]; s.m['roll'] = np.radians(np.broadcast_to(np.asarray(roll, float), s.T)) + q[:, 0] * .012; s.focus_ = focus; return s
    def rope(s, pts, radius=.0022, color=(.55, .5, .42)): p = np.asarray(pts, float); s.ropes.append((p, radius, color)); return s
    def fly(s, pos, size, dirs, normals, hue, phase=None): s.leaves.append((np.asarray(pos, float), np.asarray(size, float), np.asarray(dirs, float), np.asarray(normals, float), np.asarray(hue, float))); return s   # (T or 1, n, 3) ...
    def sign(s, im, corners, alpha=1, reveal=1, ground=True): s.signs.append((im.convert('RGBA'), np.asarray(corners, float).reshape(12), np.broadcast_to(np.asarray(alpha, float), s.T), np.broadcast_to(np.asarray(reveal, float), s.T), ground)); return s
    def card(s, im, x=960, y=540, scale=1, alpha=1): scale = np.asarray(scale, float) / getattr(im, 'sharp', 1); s.cards.append((im.convert('RGBA'), *[np.broadcast_to(np.asarray(v, float), s.T) for v in (x, y, scale, alpha)])); return s
    def write(s, file):
        T = s.T; [fn() for fn in s.late]; [p.done() for p in s.people]; [o.done() for o in s.things if hasattr(o, 'done')]; m = s.m; f = s.focus_
        if s.eyeOf is not None: s.people.insert(0, s.people.pop(s.people.index(s.eyeOf)))   # the eyes of the first person mirror the world
        if f is None: d = np.linalg.norm(m['target'] - m['eye'], axis=1)
        elif isinstance(f, Person): d = np.linalg.norm(f.eyes() - m['eye'], axis=1)
        elif isinstance(f, (list, tuple)) and isinstance(f[0], (list, tuple)): d = track(s.t, [(k[0], float(np.linalg.norm((k[1].eyes() if isinstance(k[1], Person) else np.asarray(k[1], float)) - m['eye'], axis=-1)[min(T - 1, int(k[0] * FPS))]) if not np.isscalar(k[1]) else k[1]) for k in f])
        elif np.ndim(f) == 0: d = np.full(T, float(f))
        else: d = np.linalg.norm(np.asarray(f, float) - m['eye'], axis=1)
        m['focus'] = np.maximum(d, .05); pts = [p.bones[:, HEAD, :, 3] + 0 * p.root + (p.spot(CHEST, V(0, .8, 0)) - p.bones[:, HEAD, :, 3]) for p in s.people if np.linalg.norm((p.root - m['eye'])[T // 2]) < 14 and p.seen.any()] + [o.m[:, 0, :, 3] for o in s.things if not s.people and np.linalg.norm((o.m[:, 0, :, 3] - m['eye'])[T // 2]) < 8]
        if s.near is not None: c, r = np.broadcast_to(np.asarray(s.near[0], float), (T, 3)), s.near[1]
        elif pts:
            q = np.stack(pts, 1); lo, hi = q.min((0, 1)), q.max((0, 1)); r = np.linalg.norm(hi - lo) / 2 + .95; c = np.broadcast_to((lo + hi) / 2, (T, 3))
            if r > 2.6: c = q[:, 0]; r = 1.5
        else: c, r = m['target'], .9
        m['near'], m['nearSize'] = c, np.full(T, r); m['river'] = np.full(T, float(s.sees_water())); rows = [np.concatenate([np.asarray(m[k], float).reshape(T, n) for k, n in FRAME.items()], 1)]
        head = [f"SHOT {T} {sum(FRAME.values())}"]; still = b''
        for p in s.people: head.append(f'person {p.id}'); rows += [p.seen[:, None], p.bones.reshape(T, -1), p.rows]
        for o in s.things: head.append(f'thing {o.name} {o.n}'); rows += [o.seen[:, None], o.m.reshape(T, -1), o.tint, o.param]
        late = []
        for p, r, c in s.ropes:
            mv = p.ndim == 3; head.append(f'rope {p.shape[-2]} {r} {c[0]} {c[1]} {c[2]} {int(mv)}')
            if mv: rows.append(p.reshape(T, -1))
            else: still += p.astype('<f4').tobytes()
        for p, sz, d, n, h in s.leaves:
            mv = p.ndim == 3; k = p.shape[-2]; T1 = T if mv else 1; b = lambda x, w: np.broadcast_to(x if x.ndim == 3 else x.reshape((1, -1, w)) if w > 1 else x.reshape(-1, k, 1) if x.ndim == 2 else np.broadcast_to(x, k).reshape(1, k, 1), (T1, k, w)); a = np.concatenate([b(p, 3), b(sz, 1), b(d, 3), b(h, 1), b(n, 3), b(np.random.default_rng(1).random(k), 1)], -1); head.append(f'leaves {k} {int(mv)}')
            if mv: rows.append(a.reshape(T, -1))
            else: still += a.astype('<f4').tobytes()
        for im, c, a, r, g in s.signs: head.append(f'sign {im.width} {im.height} {int(g)} ' + ' '.join(f'{v:.5f}' for v in c)); still += im.tobytes(); rows += [np.stack([a, r], 1)]
        for im, x, y, k, a in s.cards: head.append(f'card {im.width} {im.height}'); still += im.tobytes(); rows += [np.stack([x, y, k, a], 1)]
        data = np.concatenate([np.asarray(r, '<f4').reshape(T, -1) for r in rows], 1); assert np.isfinite(data).all(), (file, 'has a broken number'); os.makedirs(os.path.dirname(file), exist_ok=True); open(file + '.new', 'wb').write(('\n'.join(head) + '\nDATA\n').encode() + still + data.astype('<f4').tobytes()); os.replace(file + '.new', file); return s
    def project(s, p, i):   # a point in the world -> x, y in the 1920 x 1080 frame and its distance
        e, g = s.m['eye'][i], s.m['target'][i]; f = norm(g - e); r = norm(np.cross(f, V(0, 1, 0))); u = np.cross(r, f); d = np.asarray(p, float) - e; z = d @ f; k = 540 / np.tan(np.radians(s.m['fov'][i]) / 2); return np.stack([960 + d @ r / np.maximum(z, 1e-3) * k, 540 - d @ u / np.maximum(z, 1e-3) * k], -1), z
    def sees_water(s):
        g = s.film.water;  ok = False
        for i in range(0, s.T, max(1, s.T // 8)): q, z = s.project(g, i); near = np.linalg.norm(g - s.m['eye'][i], axis=1); ok |= bool(((z > .1) & (q[:, 0] > -60) & (q[:, 0] < 1980) & (q[:, 1] > -60) & (q[:, 1] < 1140) & (near < 45)).sum() > 2)
        return ok

class Film:
    def __init__(s, folder, kit):
        s.folder, s.build = folder, folder + '/' + os.environ.get('FILM_BUILD', 'build'); s.ground = Ground(s.build + '/ground.bin'); s.emotions = emotions(kit); s.clock = 0.; j = json.load(open(s.build + '/lines.json')); s.lines = {l['id']: l for l in j['lines']}; f = s.build + '/timing.json'; s.timing = json.load(open(f)) if os.path.exists(f) else {}
        s.floor = s.ground
        j, i = np.nonzero(s.ground.h[::3, ::3] < -.03); s.water = np.stack([s.ground.x + i * .3, 0 * i, s.ground.z + j * .3], -1)
        for k, l in s.lines.items():   # until a line is recorded: guess its length
            if k not in s.timing: w = l['say'].split(); s.timing[k] = dict(dur=len(w) * .36 + .3, words=[dict(w=x, s=i * .36, e=i * .36 + .3) for i, x in enumerate(w)], amp=[.2 + .15 * np.sin(i) for i in range(int((len(w) * .36 + .3) * 24))])

def phrases(said, most=5, wide=30):
    """Cuts a spoken line into captions of 2 to 5 words, where a speaker would breathe: at a full stop always, at a comma gladly, before a small word rather than after it."""
    q = lambda t: set(t.split()); hang = q('a an the to of for with that who which in on at as than because until when if under over into from and or but not your her his my its their this is are was were be you she he it they we no by one other every each last first just too very has have had will can cannot does do did only still and so then there what how old really')
    lead = q('to of for with that who which in on at as than because until when if under over into from and or but by like exactly every'); cling = q('her him it them me us go too yet now has')
    clean = lambda w: w.lower().strip('.,!?:;"')
    n = len(said); best = [(0., None)] + [(1e9, None)] * n
    for j in range(1, n + 1):
        for i in range(max(0, j - most), j):
            w = said[i:j]
            if any(x[-1] in '.!?' for x in w[:-1]) or (j - i > 1 and len(' '.join(w)) > wide): continue
            whole = (i == 0 or said[i - 1][-1] in '.!?') and (j == n or w[-1][-1] in '.!?'); cost = 1. + (0 if whole else [0, 5., 1.2, .2, 0, .3][j - i]) + 1.2 * sum(x[-1] == ',' for x in w[:-1]) + (0 if j == n or w[-1][-1] in '.!?,' else 2.3 * (clean(w[-1]) in hang) + 1.1 * (clean(said[j]) in cling) + .5 - .4 * (clean(said[j]) in lead))
            if best[i][0] + cost < best[j][0]: best[j] = (best[i][0] + cost, i)
    o, j = [], n
    while j: i = best[j][1]; o.append(list(range(i, j))); j = i
    return o[::-1]

# ---- the cut: which picture is on screen when
CUT = []
def shot(line, beat=None, word=None, off=None, nth=0, **opts):
    """@shot('hook1') starts with that line, @shot('hook1', 1) with its second emotion, @shot('hook1', word='leaf') on that word. off: seconds earlier (-) or later (+)."""
    def keep(fn): CUT.append(dict(line=line, beat=beat, word=word, nth=nth, off=off, fn=fn, name=line + (f'_{beat}' if beat else '') + (f'_{word}{nth or ""}' if word else '') + (opts.pop('tag', '')), **{'mood': None, 'amb': None, 'frozen': None, **opts})); return fn
    return keep
class Reel:
    def __init__(s, film, gaps, gap=.5, tail=2., stop=None, go=None, air='evening', gain={}):
        """gaps: seconds of silence before a line. Between the lines `stop` and `go` the clock of the world stands still.
        air: what is heard in the living world where a shot says nothing else. gain: louder or softer lines."""
        s.air, s.gain = air, gain
        s.film, film.reel = film, s; t = 0; s.start = {}; clean = lambda w: ''.join(c for c in w.lower() if c.isalnum()); s.clean = clean
        for k, l in film.lines.items(): t += gaps.get(k, gap); s.start[k] = t; t += film.timing[k]['dur']
        s.dur = t + tail; s.cuts = []
        for c in CUT:
            a = s.word(c['line'], c['word'], c['nth']) if c['word'] else s.when(c['line'], c['beat'] or 0); o = c['off'] if c['off'] is not None else (-.08 if c['word'] or c['beat'] else -min(max(.30, gaps.get(c['line'], gap) * .55), gaps.get(c['line'], gap) * .6))
            s.cuts.append({**c, 'start': max(0, round((a + o) * FPS) / FPS)})
        s.cuts.sort(key=lambda c: c['start']); s.cuts[0]['start'] = 0.; names = [c['name'] for c in s.cuts]; assert len(set(names)) == len(names), [n for n in names if names.count(n) > 1]
        for a, b in zip(s.cuts, s.cuts[1:] + [dict(start=round(s.dur * FPS) / FPS)]): a['dur'] = b['start'] - a['start']; assert a['dur'] > .2, (a['name'], 'is too short', a['dur'])
        s.stop, s.go = (s.when(*stop) if stop else 1e9), (s.when(*go) if go else 1e9)
    def when(s, line, beat=0): b = beat_times(s.film.lines[line], s.film.timing[line]); return s.start[line] + (b[beat][0] if beat else 0)
    def word(s, line, w, nth=0): q = [x for x in s.film.timing[line]['words'] if s.clean(x['w']) == s.clean(w)]; assert len(q) > nth, (line, w, [x['w'] for x in s.film.timing[line]['words']]); return s.start[line] + q[nth]['s']
    def clock(s, t): return np.where(t < s.stop, t, np.where(t < s.go, s.stop, s.stop + t - s.go))   # the time of the world
    def captions(s):   # what is written in the picture: (begin, end, words, line, who)
        for k, a in s.start.items():
            tm, l = s.film.timing[k], s.film.lines[k]; said, W = l['say'].split(), tm['words']; n = len(said); idx = [min(int(i * len(W) / n), len(W) - 1) for i in range(n)]; parts = phrases(said)
            for q, p in enumerate(parts):
                b, e = a + W[idx[p[0]]]['s'] - .06, a + (W[idx[parts[q + 1][0]]]['s'] - .06 if q + 1 < len(parts) else W[idx[p[-1]]]['e'] + .40); yield b, min(e, a + W[idx[p[-1]]]['e'] + .9), ' '.join(said[j] for j in p), k, l['who']
    def subtitles(s, sh, colour):
        t = sh.t + sh.start
        for b, e, txt, k, who in s.captions():
            if k in getattr(sh, 'mute', ()) or e < sh.start or b > sh.start + sh.dur: continue
            al = np.clip((t - b) / .09, 0, 1) * np.clip((e - t) / .10, 0, 1) * (t < e); sh.card(letters(txt, 52, colour.get(who, (255, 255, 255, 255)), 3, (24, 14, 10, 255), shadow=7), 960, 968 + 12 * (1 - EASE['out'](np.clip((t - b) / .2, 0, 1))), 1, al)
    def make(s, c, colour):   # one shot, ready to be written
        sh = Shot(s.film, c['dur']); sh.start = c['start']; t = sh.start + sh.t; sh.set(time=s.clock(t) + 20.); sh.frozen = s.stop <= sh.start + .05 < s.go if c['frozen'] is None else c['frozen']; sh.set(calm=.80 if sh.frozen else .30); c['fn'](sh); s.subtitles(sh, colour); return sh
    def cues(s, shots, fx={}):   # for the sound mixer of the kit
        out = [dict(id='-', start=c['start'], dur=c['dur'], pre=0, fx=None, mood=c['mood'], amb=c['amb'] or ('dead' if (s.stop <= c['start'] + .05 < s.go if c['frozen'] is None else c['frozen']) else s.air), hush=c.get('hush', []), music=c.get('music', 1)) for c in s.cuts]; mood = None
        for o in out: mood = o['mood'] = o['mood'] or mood or 'none'
        out += [dict(id=k, start=a, dur=.001, pre=0, fx=fx.get(k), gain=s.gain.get(k, 1.), mood=out[-1]['mood'], amb=None, hush=[], music=1) for k, a in s.start.items()]
        return dict(dur=s.dur, score='cutout', shots=out, cues=sorted([c['start'] + t, n, g] for c, l in zip(s.cuts, shots) for t, n, g in l))
