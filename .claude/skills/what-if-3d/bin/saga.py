"""Cinematic sound for the saga preset: fight effects, ambiences, and a score built around one lullaby.
sound.py calls effects(), ambience() and score()."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, sawtooth
SR = 48000; R = np.random.default_rng(7)
T = lambda d: np.arange(int(d * SR)) / SR
E = lambda t, k: np.exp(-t * k)
ns = lambda d: R.standard_normal(int(d * SR))
sw = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR)
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
def F(x, lo=None, hi=None, o=2):
    s = butter(o, [lo, hi], 'band', fs=SR, output='sos') if lo and hi else butter(o, lo or hi, 'high' if lo else 'low', fs=SR, output='sos'); return sosfilt(s, x, axis=0)
def fit(x, n): return np.pad(x, (0, max(0, n - len(x))))[:n]
def sweep(d, f0, f1, shape, q=1.4):
    x = ns(d); o = np.zeros_like(x); H = 512; w = np.hanning(2 * H); fr = np.fft.rfftfreq(2 * H, 1 / SR); m = len(x)
    for i in range(0, m - 2 * H, H): f = f0 * (f1 / f0) ** (i / m); o[i:i + 2 * H] += np.fft.irfft(np.fft.rfft(x[i:i + 2 * H] * w) * np.exp(-(np.log2((fr + 1) / f)) ** 2 * q))
    return o * shape(np.linspace(0, 1, m)) * 2.2

# ---- hits: a sharp crack for the contact, a body thump, crunch in the middle, a tail
def hit(p):
    d = [0, .3, .45, 1.3, 2.4][p]; t = T(d); lo = [0, 92, 72, 50, 40][p]
    crack = F(ns(d), 1800, 9000) * E(t, [0, 120, 95, 60, 45][p]) * [0, .7, .85, 1.1, 1.3][p]
    slap = F(ns(d), 500, 2400) * E(t, [0, 60, 42, 26, 20][p]) * [0, .9, 1.2, 1.5, 1.7][p]
    body = sw(lo + [0, 120, 150, 190, 220][p] * E(t, 42)) * E(t, [0, 26, 15, 5.2, 3.2][p]) * [0, .7, 1.1, 1.6, 1.9][p]
    x = crack + slap + body
    if p >= 3: x += F(ns(d), None, 240) * E(t, 5) * 1.6 + np.sin(2 * np.pi * 2950 * t) * E(t, 5) * .05
    return np.tanh(x * [0, 1, 1.3, 1.7, 2][p]) * [0, .55, .7, .9, 1][p]
def release(): t = T(1.6); return np.tanh((sw(34 + 70 * E(t, 6)) * E(t, 2.3) * 1.3 + F(ns(1.6), None, 700) * E(t, 7) * 1.5 + fit(sweep(.5, 3000, 300, lambda u: (1 - u) ** 1.5), len(t)) * .9) * 1.4) * .8
def crash():
    d = 2.2; t = T(d); x = sw(36 + 80 * E(t, 14)) * E(t, 2.8) * 1.5 + F(ns(d), 200, 3200) * E(t, 6.5) * 1.4 + F(ns(d), None, 200) * E(t, 2.4) * 1.6
    for _ in range(26): a = int(R.uniform(.03, 1.5) ** 1.2 * SR); q = R.uniform(.02, .08); g = F(ns(q), 500, 4200) * E(T(q), 60) * R.uniform(.3, 1.1); x[a:a + len(g)] += g[:len(x) - a]
    return np.tanh(x * 1.3) * .9
def glitch():
    t = T(.55); x = np.sign(np.sin(2 * np.pi * np.repeat(R.uniform(90, 2400, 34), len(t) // 34 + 1)[:len(t)] * t)) * .25 + ns(.55) * .22; g = np.repeat((R.random(26) > .38).astype(float), len(t) // 26 + 1)[:len(t)]; return F(x * g, 200, 7000) * np.linspace(1, .4, len(t)) * .8
def shatter():
    d = 1.7; x = F(ns(d), 2500, 12000) * E(T(d), 22) * 1.3 + sw(60 + 90 * E(T(d), 30)) * E(T(d), 9) * .8
    for _ in range(46): a = int(R.uniform(0, 1.0) ** 1.7 * SR); q = T(.35); f = R.uniform(2300, 8200); g = np.sin(2 * np.pi * f * q) * E(q, R.uniform(14, 40)) * R.uniform(.04, .22); x[a:a + len(g)] += g[:len(x) - a]
    return np.tanh(x) * .85
def beam(): d = 3.; t = T(d); return np.tanh((sawtooth(2 * np.pi * 55 * t) * .5 + sawtooth(2 * np.pi * 82.8 * t) * .35 + sw(620 + 60 * np.sin(t * 60)) * .12 + F(ns(d), 300, 5000) * .7 + F(ns(d), None, 120) * 1.6) * 1.3) * np.minimum(1, t / .08) * np.minimum(1, (d - t) / .25) * .6
def charge(): d = 1.9; t = T(d); u = t / d; return (sw(70 * 2 ** (u * 2.6)) * .4 + sweep(d, 300, 6500, lambda u: u ** 1.6)[:len(t)] * .7 + sw(140 * 2 ** (u * 2.6) + 12 * np.sin(t * 90)) * .2) * u ** 1.3 * .3
def thunder(): d = 3.4; t = T(d); x = F(ns(d), None, 260) * (E(t, 1.2) + .6 * np.exp(-((t - .5) / .25) ** 2)) * 3 + F(ns(d), 600, 7000) * E(t, 16) * 1.1; return np.tanh(x) * .8
def powerup(): t = T(.9); return (sw(200 + 900 * (t / .9) ** 2) * .22 + sw(400 + 1800 * (t / .9) ** 2) * .1) * np.sin(np.pi * t / .9) ** .5
def alarm(): t = T(2.); return np.tanh(np.sin(2 * np.pi * np.where((t * 2.5) % 1 < .5, 640, 480) * t) * 1.6) * .16 * np.minimum(1, (2 - t) * 6)
LULL = [(0, 69, 1), (1, 72, 1), (2, 77, 1.5), (3.5, 76, .5), (4, 74, 1), (5, 72, 2), (8, 70, 1), (9, 74, 1), (10, 79, 1.5), (11.5, 77, .5), (12, 76, 1), (13, 72, 2.6)]  # the family's song (beat, note, length)
def hum(bpm=76):
    b = 60 / bpm; o = np.zeros(int(7.6 * b * SR))
    for s, n, l in LULL[:6]:
        t = T(l * b + .25); v = 1 + .006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / .4); f = hz(n - 12) * v; ph = np.cumsum(f) / SR; x = sum(np.sin(2 * np.pi * ph * k) * g for k, g in ((1, 1), (2, .5), (3, .16), (4, .07))); x = (x + F(ns(l * b + .25), 300, 900)[:len(t)] * .05) * np.minimum(1, t / .11) * np.minimum(1, (t[-1] - t) / .22); i = int(s * b * SR); o[i:i + len(x)] += x[:len(o) - i]
    return F(o, None, 1100) * .16
SFX = dict(hit1=lambda: hit(1), hit2=lambda: hit(2), hit3=lambda: hit(3), hit4=lambda: hit(4), release=release, crash=crash, glitch=glitch, shatter=shatter, beam=beam, charge=charge, thunder=thunder, powerup=powerup, alarm=alarm, hum=hum,
    dash=lambda: np.tanh(sweep(.38, 2600, 420, lambda u: np.minimum(1, u * 14) * (1 - u) ** 1.4) * 1.3 + fit(sw(120 + 200 * E(T(.2), 20)) * E(T(.2), 18) * .4, int(.38 * SR))) * .8, land=lambda: np.tanh((sw(58 + 70 * E(T(.5), 26)) * E(T(.5), 10) + F(ns(.5), 150, 1800) * E(T(.5), 18)) * 1.2) * .75,
    punchwhoosh=lambda: sweep(.17, 900, 3600, lambda u: np.sin(np.pi * u) ** 1.5) * .7, kickwhoosh=lambda: sweep(.26, 420, 2400, lambda u: np.sin(np.pi * u) ** 1.5) * .85, block=lambda: np.tanh((F(ns(.25), 250, 1500) * E(T(.25), 45) * 1.5 + sw(130 + 90 * E(T(.25), 40)) * E(T(.25), 26)) * 1.2) * .7,
    door=lambda: np.tanh((np.sin(2 * np.pi * 86 * T(1.6)) * E(T(1.6), 3) + sum(np.sin(2 * np.pi * f * T(1.6)) * E(T(1.6), k) * .28 for f, k in ((213, 4), (347, 5), (561, 7), (912, 9))) + F(ns(1.6), 300, 3500) * E(T(1.6), 24)) * 1.4) * .85, beep=lambda: np.sin(2 * np.pi * 1480 * T(.09)) * np.hanning(len(T(.09))) * .28, lock=lambda: np.concatenate([np.sin(2 * np.pi * f * T(.07)) * np.hanning(len(T(.07))) * .26 for f in (1100, 1100, 1650)]),
    error=lambda: np.concatenate([np.tanh(np.sin(2 * np.pi * 190 * T(.12)) * 3) * .22 * np.hanning(len(T(.12))) ** .3, np.zeros(2400), np.tanh(np.sin(2 * np.pi * 150 * T(.22)) * 3) * .22 * np.hanning(len(T(.22))) ** .3]), dropout=lambda: sw(220 * E(T(1.8), 1.7) + 24) * E(T(1.8), 1.1) * .7, breath=lambda: sweep(1.0, 700, 1300, lambda u: np.sin(np.pi * u) ** 2) * .3)

def ambience(kind, d):
    n = int(d * SR); t = np.arange(n) / SR; st = lambda f: np.stack([f(), f()], 1); N = lambda: R.standard_normal(n); slow = lambda p, a=.35: (1 - a + a * np.sin(t * p + 1) * np.sin(t * p * .37 + 2))[:, None]
    if kind == 'rain': x = st(lambda: F(N(), 900, 9000) * .055 + F(N(), 150, 700) * .03)
    elif kind == 'wind': x = st(lambda: F(N(), 160, 520, 1) * .16 + F(N(), 700, 1500) * .03) * slow(.9, .5)
    elif kind == 'lab': x = np.stack([np.sin(2 * np.pi * 60 * t) * .035 + np.sin(2 * np.pi * 120.4 * t) * .018 + F(N(), 80, 420) * .03] * 2, 1)
    elif kind == 'fire': x = st(lambda: F(N(), 90, 480) * .06 + F(N() * (R.random(n) > .9993) * 14, 700, 6000) * .12)
    elif kind == 'night': x = st(lambda: F(N(), 200, 600) * .02 + np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 11 * t) > .2) * (np.sin(t * 2.6) > .1) * .006)
    else: return np.zeros((n, 2))
    k = np.minimum(1, np.minimum(t / .25, (d - t) / .25)).clip(0)[:, None]; return x * k * 1.15

# ---- instruments
def strings(n, d, a=.35, r=.5, bright=1600):
    t = T(d + r); x = sum(sawtooth(2 * np.pi * hz(n + c) * t + q) for c, q in ((-.07, 0), (.0, 2), (.08, 4))) / 3; y = sum(sawtooth(2 * np.pi * hz(n + c) * t + q) for c, q in ((-.05, 1), (.03, 3), (.1, 5))) / 3; e = np.minimum(1, t / a) * np.minimum(1, (d + r - t) / r); return F(np.stack([x, y], 1) * e[:, None], None, bright)
def stac(n, d=.2): t = T(d); return F(sum(sawtooth(2 * np.pi * hz(n + c) * t) for c in (-.06, .07)) * .5, None, 2300) * np.minimum(1, t / .006) * E(t, 13)
def brass(n, d): t = T(d + .3); x = sum(sawtooth(2 * np.pi * hz(n + c) * t) for c in (-.05, 0, .06)) / 3; k = np.minimum(1, t / .07) * np.minimum(1, (d + .3 - t) / .3); return (F(x, None, 480) * .7 + F(x, None, 1500) * .6 * (k * E(t, 1.2))) * k
def choir(n, d):
    t = T(d + .7); o = 0
    for c in (-.1, 0, .09): ph = np.cumsum(hz(n + c) * (1 + .005 * np.sin(2 * np.pi * (4.6 + c * 4) * t + c * 30))) / SR; o = o + sum(np.sin(2 * np.pi * ph * k) * g for k, g in ((1, 1), (2, .55), (3, .3), (4, .12), (5, .08)))
    return o / 3 * np.minimum(1, t / .5) * np.minimum(1, (d + .7 - t) / .7)
def piano(n, d=2.4, v=1.): t = T(d); f = hz(n); return sum(np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * t) * E(t, 1.5 + k * .9) * g for k, g in ((1, 1), (2, .5 * v), (3, .26 * v), (4, .13 * v), (5, .07 * v), (6, .04 * v))) * np.minimum(1, t / .004) + F(ns(d), 300, 1800) * E(t, 90) * .06
def box(n, d=1.9): t = T(d); f = hz(n); return (np.sin(2 * np.pi * f * t) * E(t, 3) + .35 * np.sin(2 * np.pi * f * 3.98 * t) * E(t, 9) + .12 * np.sin(2 * np.pi * f * 9.1 * t) * E(t, 22)) * np.minimum(1, t / .002)
def taiko(v=1.): t = T(1.1); return np.tanh((sw(58 + 74 * E(t, 24)) * E(t, 5.5) * 1.3 + F(ns(1.1), 120, 900) * E(t, 26) * .9) * 1.3 * v)
def rim(): t = T(.09); return F(ns(.09), 900, 5200) * E(t, 60) * .7
def section(mood, d, seed=0):
    n = int((d + 2.5) * SR); m = np.zeros((n, 2)); dry = np.zeros((n, 2))
    def put(x, t, g=1., pan=0., buf=m):
        i = int(t * SR); x = x if x.ndim == 2 else np.stack([x * (1 - max(0, pan)), x * (1 + min(0, pan))], 1); k = min(len(x), n - i)
        if i >= 0 and k > 0: buf[i:i + k] += x[:k] * g
    if mood in ('fight', 'final', 'chase'):
        bpm = {'fight': 146, 'final': 152, 'chase': 128}[mood]; b = 60 / bpm; root = {'fight': 38, 'final': 38, 'chase': 40}[mood]; prog = [0, 0, -4, -2] if mood != 'final' else [0, -4, 3, -2, 0, -4, 5, 7]; pat = [0, 0, 7, 0, 12, 0, 7, 10, 0, 0, 7, 0, 12, 10, 7, 3]; bar = 0; t = 0; tk = taiko(); tk2 = taiko(.6); rm = rim()
        while t < d:
            c = prog[bar % len(prog)]; minor = [0, 3, 7] if c in (0, 5, 7) else [0, 4, 7]
            for i in range(16):
                s = t + i * b / 4
                if s >= d: break
                put(stac(root + 24 + c + (pat[i] if pat[i] != 3 or minor[1] == 3 else 4)), s, .2 * (1.25 if i % 4 == 0 else .8), .35)
                if i % 2 == 0: put(stac(root + 12 + c), s, .24, -.35)
                if i in (0, 3, 6, 10, 12) : put(tk, s, .62 if i in (0, 6) else .42)
                if i in (4, 14, 15): put(tk2, s, .4)
                if i % 4 == 2: put(rm, s, .22, .2)
            for q in minor: put(strings(root + 24 + c + q, b * 4, .08, .25, 1900), t, .085)
            put(np.tanh(brass(root + c, b * 3.4) * 1.3), t, .3)
            if bar % 2 == 1: put(brass(root + 24 + c + 7, b * .7), t + 2.5 * b, .22); put(brass(root + 24 + c + 12, b * .9), t + 3 * b, .24)
            if mood == 'final':
                for q in minor: put(choir(root + 36 + c + q, b * 4), t, .07)
            bar += 1; t += 4 * b
    elif mood in ('memory', 'truth', 'cradle'):
        bpm = {'memory': 80, 'truth': 66, 'cradle': 74}[mood]; b = 60 / bpm; ch = [[41, 48, 57], [38, 45, 53], [46, 53, 58], [36, 48, 52]]; t = 0; k = 0
        while t < d:
            for s, note, l in LULL:
                if t + s * b < d:
                    if mood == 'truth': put(piano(note, 2.6, .8), t + s * b, .23, .1); (k and put(strings(note, l * b, .25, .6, 1500), t + s * b, .1))
                    else: put(box(note + 12), t + s * b, .13 if mood == 'memory' else .16, .15)
            for i in range(4):
                s = t + i * 4 * b
                if s >= d: break
                for q in ch[i]: put(strings(q + 12, 4 * b, .7, 1., 900), s, .055 if mood != 'truth' else .085)
                if mood == 'truth': put(piano(ch[i][0], 3.6, .5), s, .2); put(piano(ch[i][1], 3.2, .5), s + 2 * b, .13); (k and [put(choir(q + 24, 4 * b), s, .028) for q in ch[i]])
            t += 16 * b; k += 1
    elif mood == 'hero':
        b = 60 / 96; t = 0; k = 0; prog = [(38, 3), (34, 4), (41, 4), (36, 4)]
        while t < d:
            r, third = prog[k % 4]
            for q in (0, third, 7, 12): put(strings(r + 24 + q, 4 * b, .3, .4, 1500), t, .08)
            put(brass(r + 12, 3.5 * b), t, .24); put(taiko(.8), t, .5); put(taiko(.5), t + 2.5 * b, .35); put(taiko(.5), t + 3 * b, .4)
            for i in range(8): put(stac(r + 24 + [0, 7, 12, 7, third + 12, 7, 12, 7][i]), t + i * b / 2, .15, .3)
            t += 4 * b; k += 1
    elif mood in ('lab', 'dread', 'mystery'):
        r = {'lab': 38, 'dread': 36, 'mystery': 40}[mood]; t = T(d + 1.5); u = 1 + .3 * np.sin(t * .5); dr = F(sawtooth(2 * np.pi * hz(r - 12) * t) * .5 + sawtooth(2 * np.pi * hz(r - 12 + .09) * t) * .5, None, 170) * u; e = np.minimum(1, t / 1.) * np.minimum(1, (d + 1.5 - t) / 1.5); put(np.stack([dr, dr], 1) * e[:, None], 0, .34); b = 60 / 72
        for i in range(int(d / (8 * b)) + 1):
            s = i * 8 * b
            if s < d: [put(strings(r + 12 + q, 8 * b, 1.6, 1.4, 700), s, .06) for q in ([0, 3, 7], [0, 1, 7])[i % 2]]
        if mood == 'lab':
            for i in range(int(d / (b / 2))): put(np.sin(2 * np.pi * hz(r + 36 + [0, 7, 3, 7, 0, 8, 3, 7][i % 8]) * T(.22)) * E(T(.22), 17), i * b / 2, .055, .5 if i % 2 else -.5)
        else:
            for i in range(int(d / (2 * b)) + 1): put(sw(44 + 36 * E(T(.3), 28)) * E(T(.3), 13), i * 2 * b, .42); put(sw(44 + 30 * E(T(.3), 28)) * E(T(.3), 15), i * 2 * b + .23, .3)
            for i, q in enumerate([24, 27, 25, 31]):
                if 2 * b + i * 4 * b < d: put(piano(r + q, 3), 2 * b + i * 4 * b, .1)
    elif mood == 'hollow':
        t = T(d + 1.5); put(F(ns(d + 1.5), 200, 700, 1) * .03, 0); put(np.stack([np.sin(2 * np.pi * hz(50) * t), np.sin(2 * np.pi * hz(50.06) * t)], 1) * (np.minimum(1, t / 2) * np.minimum(1, (d + 1.5 - t) / 1.5))[:, None], 0, .06)
        for i, (s, q, _) in enumerate(LULL[:6]):
            if s * 1.5 + 1 < d: put(piano(q - 12, 3.2, .5), s * 1.5 + 1, .15)
    return m
def score(C, N):
    m = np.zeros((N, 2)); secs = []
    for s in C['shots']:
        md = s['mood'] or (secs[-1][0] if secs else 'none')
        if secs and secs[-1][0] == md: secs[-1][2] = s['start'] + s['dur']
        else: secs.append([md, s['start'], s['start'] + s['dur']])
    for md, a, z in secs:
        if md == 'none': continue
        d = z - a; x = section(md, d); fi = {'fight': .02, 'final': .02, 'chase': .02, 'hero': .05}.get(md, .35); t = np.arange(len(x)) / SR; x *= {'fight': .62, 'final': .66, 'chase': .5, 'memory': 2.1, 'cradle': 2., 'truth': 1.45, 'hero': 1.1, 'hollow': 1.5}.get(md, .8); x *= (np.minimum(1, t / fi) * np.clip(1 - (t - d + .05) / (.5 if md in ('fight', 'final', 'chase') else 1.4), 0, 1))[:, None]; i = int(a * SR); k = min(len(x), N - i); m[i:i + k] += x[:k]
    ir = np.stack([F(ns(2.4), 180, 5200) * E(T(2.4), 2.7) for _ in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); wet = np.stack([fftconvolve(m[:, c], ir[:, c])[:N] for c in (0, 1)], 1); return m * .85 + wet * .32
