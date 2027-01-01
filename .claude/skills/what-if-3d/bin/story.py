"""Sound for the cutout preset: recorded effects (kit/), living ambiences, and a small orchestra playing one tune.
The same tune returns happy, sneaky, tender and frightened, so the viewer feels the story turn before they can say why.
sound.py calls SFX, ambience() and score(). Beats of music start exactly on the shot that asks for them."""
import json, os
import numpy as np, soundfile as sf
from saga import thunder, SR, T, E, ns, sw, hz, F, fit, sweep
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'); MAN = json.load(open(f'{KIT}/kit.json')); _c = {}
def rec(n):
    if n not in _c: _c[n] = sf.read(f'{KIT}/{n}.ogg')[0]
    return _c[n]
LEAD = {n: m['lead'] for n, m in MAN.items() if 'lead' in m}
BAND = {}
for n, m in MAN.items():
    if m['kind'] == 'note': BAND.setdefault(n.split('-')[0], []).append((m['note'], n))
def note(who, n, d=None, v=1., rel=.12):
    """one note by one player: the nearest recording, moved to pitch, stopped when the note ends"""
    near = sorted(BAND[who], key=lambda q: abs(q[0] - n)); c = [q for q in near if abs(q[0] - n) < abs(near[0][0] - n) + .6]; src = c[int(n * 7 + v * 50) % len(c)]; r = 2 ** ((n - src[0]) / 12); x = rec(src[1]); k = int(len(x) / r); x = np.interp(np.arange(k) * r, np.arange(len(x)), x) * v
    if d: m = min(len(x), int((d + rel) * SR)); x = x[:m] * np.minimum(1, (m - np.arange(m)) / (rel * SR))
    return x
def mixin(*p): n = max(int(t * SR) + len(x) for x, t, _ in p); o = np.zeros(n); [o.__setitem__(slice(int(t * SR), int(t * SR) + len(x)), o[int(t * SR):int(t * SR) + len(x)] + x * g) for x, t, g in p]; return o
# ---- effects made here, on top of the recordings
def slide(a, b, d=.5): t = T(d); u = t / d; f = a * (b / a) ** (u ** 1.2) * (1 + .012 * np.sin(2 * np.pi * 7 * t)); return (sw(f) + .18 * sw(f * 2) + F(ns(d), 1500, 6000) * .05) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .05) * .26
def powerdown(): t = T(2.6); f = 190 * np.exp(-t * 1.5) + 22; return mixin((np.tanh((sw(f) + .5 * sw(f * 2.01) + .25 * sw(f * 3.02)) * 1.4) * E(t, .9), 0, .55), (rec('clunk'), 0, 1.1), (rec('boom2'), .05, .9))
def flicker(): return mixin((rec('buzz')[:int(.12 * SR)], 0, .8), (rec('buzz')[:int(.07 * SR)], .2, .7), (rec('tick'), .0, .7), (rec('tock'), .2, .7))
def stinger(): return mixin((note('roll', 41, .9, 1.), 0, .8), (note('cello', 36, 1.6), 0, .7), (note('cello', 37, 1.6), 0, .5), (note('trem', 84, 1.4), 0, .45), (note('trem', 78, 1.4), 0, .45), (rec('boom'), 0, .9))
def button(): return mixin(*[(note(w, n), 0, g) for w, n, g in (('pizz', 72, .7), ('pizz', 67, .5), ('pizz', 76, .5), ('cpizz', 48, .9), ('tuba', 36, .5), ('glock', 84, .25))])
def subdrop(): t = T(1.9); return np.tanh(sw(30 + 62 * E(t, 1.6)) * E(t, 1.5) * 1.7) * .62
def shimmer(): return mixin(*[(note('glock', n), i * .045, .22 + .05 * i) for i, n in enumerate((79, 84, 88, 91, 96))], (rec('chimes'), .05, .3))
def spook(): d = 1.1; t = T(d); u = t / d; return (sweep(d, 340, 900, lambda u: np.sin(np.pi * u) ** 1.4)[:len(t)] * .5 + sw(180 + 70 * np.sin(np.pi * u)) * np.sin(np.pi * u) ** 2 * .16)  # the sound of something that should not move, moving
def heart(): return mixin(*[(np.tanh(sw(42 + 40 * E(T(.28), 28)) * E(T(.28), 14) * 1.8), a, g) for a, g in ((0, .7), (.21, .5))])
def rise(): d = 2.; t = T(d); u = t / d; return mixin((note('roll', 41, d, 1.)[:len(t)] * u[:len(note('roll', 41, d, 1.)[:len(t)])] ** 1.6, 0, 1.), (sweep(d, 260, 4200, lambda u: u ** 2.4)[:len(t)], 0, .5))
def bonk(): return mixin((note('marim', 55), 0, .9), (rec('thud'), 0, .8))
def crumble(): return mixin((rec('smash'), 0, 1.), (rec('clatter2'), .03, .5), (rec('thud'), 0, .8))
SFX = {n: (lambda n=n: rec(n)) for n, m in MAN.items() if m['kind'] == 'fx'}
SFX.update(slide=lambda: slide(1500, 330), slideup=lambda: slide(420, 1500, .4), powerdown=powerdown, flicker=flicker, stinger=stinger, button=button, subdrop=subdrop, shimmer=shimmer, spook=spook, heart=heart, rise=rise, bonk=bonk, thunder=thunder, potsmash=crumble, plink=lambda: note('pizz', 84, v=.8), plonk=lambda: note('cpizz', 41, v=.9), ding=lambda: note('glock', 88, v=.7), ta=lambda: note('clar', 74, v=.7), wah=lambda: note('bsn', 41, v=.9))
LEAD['rise'] = 2.
# ---- the places
PLACE = dict(town=[('amb_birds', .55), ('amb_crowd', .16)], quiet=[('amb_birds', .4)], crowd=[('amb_crowd', .85), ('amb_birds', .25)], rain=[('amb_rain', .9)], evening=[('amb_crickets', .3), ('amb_wind', .3)], night=[('amb_crickets', .42)], dawn=[('amb_birds', .34), ('amb_wind', .2)], wind=[('amb_wind', .75)], dead=[('amb_wind', .22)])
def ambience(kind, d):
    n = int(d * SR); o = np.zeros((n, 2))
    if kind not in PLACE: raise SystemExit(f'Unknown place "{kind}". Available: {", ".join(PLACE)}')
    for a, g in PLACE[kind]:
        x = rec(a); y = np.tile(x, n // len(x) + 2); s = len(x) // 3; o += np.stack([y[:n], .7 * y[s:s + n] + .3 * y[:n]], 1) * g
    t = np.arange(n) / SR; return o * np.minimum(1, np.minimum(t / .12, (d - t) / .12)).clip(0)[:, None]
# ---- the tune: (beat, note, length), in C. minor() bends it for the dark scenes
TUNE = [(0, 67, 1), (1, 72, .5), (1.5, 74, .5), (2, 76, 1), (3, 72, 1), (4, 69, 1), (5, 74, .5), (5.5, 76, .5), (6, 72, 1.5), (8, 67, 1), (9, 72, .5), (9.5, 74, .5), (10, 76, 1), (11, 79, 1), (12, 77, .5), (12.5, 76, .5), (13, 74, 1), (14, 72, 1.5)]
CH = [(48, 4), (45, 3), (41, 4), (43, 4)]  # C Am F G
minor = lambda n: {4: 3, 9: 8, 11: 10}.get(n % 12, n % 12) + n // 12 * 12
def section(mood, d):
    n = int((d + 3) * SR); m = np.zeros((n, 2)); K = np.random.default_rng(5)
    def put(who, q, t, l=None, v=1., pan=0.):
        if t >= d - .02: return
        x = (rec(who) * v if q is None else note(who, q, l, v)); i = int((t + (K.uniform(0, .008) if q else 0)) * SR); k = min(len(x), n - i); m[i:i + k, 0] += x[:k] * (1 - max(0, pan)); m[i:i + k, 1] += x[:k] * (1 + min(0, pan))
    def swell(who, q, t, l, v=1., pan=0., a=.6):
        if t >= d: return
        l = min(l, d - t + .4); x = note(who, q, None, 1.); hop = max(SR // 2, len(x) - SR); y = np.zeros(int((l + 1) * SR)); i = 0  # long notes: overlap the same recording, so it never runs out
        while i < len(y): z = x[:len(y) - i].copy(); r = min(len(z), SR); w = np.linspace(0, 1, r); (i and z.__setitem__(slice(0, r), z[:r] * np.sqrt(w))); q0 = min(len(z), SR); z[-q0:] *= np.sqrt(np.linspace(1, 0, q0)); y[i:i + len(z)] += z; i += hop
        t0 = np.arange(len(y)) / SR; y *= np.minimum(1, t0 / a) * np.clip((l + .8 - t0) / .8, 0, 1) * v; i = int(t * SR); k = min(len(y), n - i); m[i:i + k, 0] += y[:k] * (1 - max(0, pan)); m[i:i + k, 1] += y[:k] * (1 + min(0, pan))
    if mood in ('town', 'bounce'):
        go = mood == 'bounce'; b = 60 / (138 if go else 116); bar = 0; t = 0.
        while t < d:
            r, th = CH[bar % 4] if bar % 8 < 6 else [(41, 4), (43, 4)][bar % 2]; put('tuba' if go else 'cpizz', r - (12 if go else 0), t, v=.6 if go else .85, pan=-.2); put('cpizz', r + 7 - 12 * (r > 44), t + 2 * b, v=.7, pan=-.2)
            for h in (1, 3): [put('pizz', r + 12 + q, t + h * b, v=.34, pan=.25) for q in (th, 7, 12)]
            if go: [put('marim', r + 24 + [0, 7, th, 7, 12, 7, th, 7][i], t + i * b / 2, v=.34, pan=.4) for i in range(8)]; [put('shaker-0' if i % 2 else 'shaker-1', None, t + i * b / 2, v=.13 if i % 2 else .22, pan=-.4) for i in range(8)]; [put('tamb-0', None, t + h * b, v=.2, pan=.3) for h in (1, 3)]; [put('spic', r + 24 + q, t + h * b, v=.2, pan=-.3) for h in (0, 1.5, 2.5) for q in (0, 7)]
            t += 4 * b; bar += 1
        for lap in range(int(d / (16 * b)) + 1):
            for s, q, l in TUNE: who = ['clar', 'flute', 'oboe'][lap % 3]; put(who, q + (12 if who == 'flute' else 0), (lap * 16 + s) * b, l * b * .9, .62 if who != 'oboe' else .4, .1); (lap % 2 or go) and put('glock', q + 12, (lap * 16 + s) * b, v=.14, pan=.5)
            for s, q in ((3.5, 60), (7, 57), (7.5, 55), (15, 55), (15.5, 59)): put('bsn', q - 12, (lap * 16 + s) * b, v=.5, pan=-.45)
    elif mood in ('sneak', 'puzzle'):
        b = 60 / 98; walk = [45, 48, 52, 51, 50, 48, 47, 44] if mood == 'sneak' else [45, 52, 48, 52, 44, 52, 47, 52]
        for i in range(int(d / b) + 1): put('cpizz', walk[i % 8], i * b, v=.9, pan=-.15); (i % 2) and [put('pizz', q, i * b, v=.3, pan=.3) for q in ((69, 72), (71, 74))[i // 4 % 2]]; put('tick' if i % 2 else 'tock', None, i * b, v=.1, pan=.5)
        for lap in range(int(d / (16 * b)) + 1):
            for k, (s, q, l) in enumerate(((1, 64, .5), (1.5, 69, .5), (2, 71, .5), (2.5, 72, 1), (4.5, 71, .5), (5, 68, 1.2), (9, 64, .5), (9.5, 69, .5), (10, 71, .5), (10.5, 72, .5), (11, 76, 1), (12.5, 75, .5), (13, 76, 1.5))): put('clar' if k < 6 else 'bsn', q - (0 if k < 6 else 12), (lap * 16 + s) * b, l * b, .6, .15 if k < 6 else -.4)
            put('glock', 88, (lap * 16 + 7) * b, v=.2, pan=.5); put('glock', 87, (lap * 16 + 15) * b, v=.2, pan=-.5)
    elif mood == 'wonder':
        b = 60 / 88; bar = 0; t = 0.
        while t < d:
            r, th = [(48, 4), (45, 3), (41, 4), (43, 4)][bar % 4]; [put('harp', r + [0, 7, 12, 12 + th, 19, 24, 19, 12 + th][i], t + i * b / 2, v=.62 - .04 * (i % 4), pan=-.3 + i * .08) for i in range(8)]; [swell('trem', r + 24 + q, t, 4 * b, .2, .4) for q in (th, 7)]; swell('cello', r - 12, t, 4 * b, .5, -.3); bar += 1; t += 4 * b
        for s, q, l in TUNE: put('oboe', q, 2 * s * b, 2 * l * b, .4, .1); put('glock', q + 12, 2 * s * b, v=.14, pan=.5)
    elif mood == 'tender':
        b = 60 / 68; bar = 0; t = 0.
        while t < d:
            r, th = [(45, 3), (41, 4), (48, 4), (43, 4)][bar % 4]; [put('harp', r + [0, 7, 12, 12 + th, 19, 12 + th, 12, 7][i], t + i * b / 2, v=.6, pan=-.2 + .1 * (i % 4)) for i in range(8)]; swell('cello', r - 12 if r > 44 else r, t, 4 * b, .42, -.3); [swell('viola', r + 12 + q, t, 4 * b, .26, .35) for q in (th, 7)]; bar += 1; t += 4 * b
        for s, q, l in TUNE: swell('cello' if q < 70 else 'clarl', q - 12 if q < 70 else q - 12, (2 + 1.5 * s) * b, 1.5 * l * b, .55, .1, .12)
    elif mood == 'dread':
        b = 60 / 72; [swell('ctrem', q, i * 8 * b, 8 * b, .62, p) for i in range(int(d / (8 * b)) + 1) for q, p in ((40, -.3), ((41, 43)[i % 2], .3))]; [swell('trem', q, 2 * b + i * 8 * b, 5 * b, .16, .4, 2.) for i in range(int(d / (8 * b)) + 1) for q in (83, 84)]
        for i in range(int(d / (2 * b)) + 1): put_h = heart() * .8; j = int(i * 2 * b * SR); k = min(len(put_h), n - j); (k > 0) and m[j:j + k].__iadd__(put_h[:k, None])
        for i, (s, q, l) in enumerate(TUNE[:9]): put('bsn', minor(q) - 24, (2 + s * 1.5) * b, l * 1.5 * b, .62, -.2)
        for i in range(1, int(d / (8 * b)) + 1): x = note('roll', 41, 1.8) * np.linspace(0, 1, len(note('roll', 41, 1.8))) ** 1.5; j = int((i * 8 * b - 1.8) * SR); m[j:j + len(x)] += x[:, None] * .5
    elif mood == 'reveal':
        lay = [('ctrem', 40, 0, .6), ('ctrem', 47, .15, .5), ('trem', 71, .3, .3), ('trem', 76, .45, .3), ('trem', 78, .58, .32), ('trem', 83, .7, .34), ('horn', 52, .5, .4), ('horn', 58, .72, .5)]; [swell(w, q, f * d, d * (1 - f) + .1, v, (-1) ** i * .35, 1.2) for i, (w, q, f, v) in enumerate(lay)]; t = np.arange(n) / SR; m *= (.25 + 1.1 * (t / d).clip(0, 1) ** 1.8)[:, None]
        x = note('roll', 41, 3.); k = min(len(x), int(d * SR)); j = int(d * SR) - k; m[j:j + k] += (x[:k] * np.linspace(0, 1, k) ** 2 * .9)[:, None]
    elif mood == 'rush':  # a race against a clock: strings that never stop, the tune in the minor, one more player every eight beats
        b = 60 / 152; n8 = int(d / (b / 2)) + 1; R = [(45, 3), (45, 3), (41, 4), (40, 4)]
        for i in range(n8):
            r, th = R[i // 8 % 4]; g = min(1, .45 + i / 64); put('spic', r + 12 + [0, 0, 12, 0, 7, 0, 12, 7][i % 8], i * b / 2, v=(.5 if i % 4 == 0 else .34) * g, pan=-.3)
            if i >= 16: put('spic', r + 24 + [th, 7, th, 12][i % 4], i * b / 2, v=.2 * g, pan=.35)
            if i % 2 == 0: put('cpizz', r - (12 if r > 44 else 0) + (7 if i % 8 == 6 else 0), i * b / 2, v=.85, pan=-.1); put('tick' if i % 4 else 'tock', None, i * b / 2, v=.16, pan=.5)
            if i >= 32: put('shaker-0' if i % 2 else 'shaker-1', None, i * b / 2, v=.12 if i % 2 else .2, pan=.4); (i % 4 == 2) and put('tamb-0', None, i * b / 2, v=.18, pan=-.4)
        for lap in range(int(d / (16 * b)) + 1):
            for s, q, l in TUNE: (lap or s >= 8) and put('horn' if lap % 2 else 'bsn', minor(q) - (12 if lap % 2 else 24) - 3, (lap * 16 + s) * b, l * b, .5, .15)
    elif mood == 'hope':  # the first tune again, slow and warm; the orchestra comes in one by one
        b = 60 / 76; bar = 0; t = 0.
        while t < d:
            r, th = CH[bar % 4]; [put('harp', r + [0, 7, 12, 12 + th, 19, 24, 19, 12 + th][i], t + i * b / 2, v=.58, pan=-.3 + i * .08) for i in range(8)]; swell('cello', r - 12 if r > 47 else r, t, 4 * b, .5, -.3)
            if bar >= 1: [swell('viola', r + 12 + q, t, 4 * b, .28, .35) for q in (th, 7)]
            if bar >= 3: [swell('trem', r + 24 + q, t, 4 * b, .2, -.4) for q in (0, th, 7)]; put('cpizz', r, t, v=.6)
            if bar >= 5: swell('horn', r + 12, t, 4 * b, .34, .2); put('tamb-0', None, t + 2 * b, v=.12, pan=.4)
            bar += 1; t += 4 * b
        for lap in range(int(d / (16 * b)) + 1):
            for s, q, l in TUNE: put(['clar', 'horn', 'flute'][min(lap, 2)], q + (12 if lap >= 2 else -12 if lap == 1 else 0), (lap * 16 + s) * b, l * b, .58, .1); lap and put('glock', q + 12, (lap * 16 + s) * b, v=.16, pan=.5)
    elif mood in ('void', 'end'):
        swell('cello', 36, 0, d, .4, 0, 2.); mood == 'end' and swell('ctrem', 40, 0, d, .3, .3, 2.); b = 60 / 60
        for i, (s, q, l) in enumerate(TUNE[:5]): put('harp', minor(q), (1 + s * (1.6 if mood == 'end' else 2.2)) * b, v=.55, pan=.2); put('glock', minor(q) + 12, (1 + s * (1.6 if mood == 'end' else 2.2)) * b, v=.1, pan=-.4)
    elif mood != 'none': raise SystemExit(f'Unknown music "{mood}". Available: {", ".join(MOODS)}')
    return m
MOODS = dict(town=1., bounce=1.05, sneak=.95, puzzle=.95, wonder=.9, tender=.85, dread=.95, reveal=1.15, rush=1., hope=1., void=.5, end=.7, none=0)
def score(C, N):
    from scipy.signal import fftconvolve
    m = np.zeros((N, 2)); secs = []
    for s in C['shots']:
        md = s['mood'] or (secs[-1][0] if secs else 'none'); z = s['start'] + s['dur']; (secs[-1].__setitem__(2, z) if secs and secs[-1][0] == md else secs.append([md, s['start'], z]))
    for md, a, z in secs:
        d = z - a; x = section(md, d)
        if md == 'none': continue
        t = np.arange(len(x)) / SR; body = x[:int(d * SR)]; e = np.sqrt((body ** 2).mean(1)); loud = e[e > np.percentile(e, 60)]; x *= .105 * MOODS[md] / max(1e-4, np.sqrt((loud ** 2).mean())); plucked = md in ('town', 'bounce', 'sneak', 'puzzle'); x *= (np.minimum(1, t / .006) * np.clip(1 - (t - d) / (.35 if plucked else .5), 0, 1))[:, None]; i = int(a * SR); k = min(len(x), N - i); m[i:i + k] += x[:k]
    lv = np.ones(N)
    for s in C['shots']: lv[int(s['start'] * SR):int((s['start'] + s['dur']) * SR)] = s.get('music', 1)
    m *= fftconvolve(np.pad(lv, SR // 20, 'edge'), np.ones(SR // 10) / (SR // 10), 'same')[SR // 20:-(SR // 20)][:N, None]; ir = np.stack([F(ns(1.7), 220, 6500) * E(T(1.7), 3.6) for _ in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); return m * .9 + np.stack([fftconvolve(m[:, c], ir[:, c])[:N] for c in (0, 1)], 1) * .26
