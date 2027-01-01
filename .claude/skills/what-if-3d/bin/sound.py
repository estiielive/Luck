"""Mix voice + sound effects + music. Every sound is synthesised here, so nothing needs a licence.
Your own files win: <episode>/sfx/<name>.wav replaces an effect, <episode>/music.mp3 (or .wav) replaces the score."""
import sys, os, json, subprocess
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
ep = sys.argv[1]; B = f"{ep}/{os.environ.get('FILM_BUILD', 'build')}"; SR = 48000; C = json.load(open(f'{B}/cues.json')); N = int((C['dur'] + .5) * SR); R = np.random.default_rng(3)
T = lambda d: np.arange(int(d * SR)) / SR
def bp(x, lo, hi, o=2):
    if lo and hi: s = butter(o, [lo, hi], 'band', fs=SR, output='sos')
    else: s = butter(o, lo or hi, 'high' if lo else 'low', fs=SR, output='sos')
    return sosfilt(s, x)
ns = lambda d: R.standard_normal(int(d * SR)); E = lambda t, k: np.exp(-t * k); sw = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR)
def sweepnoise(d, f0, f1, shape):
    x = ns(d); out = np.zeros_like(x); H = 1024; w = np.hanning(2 * H); fr = np.fft.rfftfreq(2 * H, 1 / SR); m = len(x)
    for i in range(0, m - 2 * H, H): f = f0 * (f1 / f0) ** (i / m); out[i:i + 2 * H] += np.fft.irfft(np.fft.rfft(x[i:i + 2 * H] * w) * np.exp(-(np.log2((fr + 1) / f)) ** 2 * 1.4))
    return out * shape(np.linspace(0, 1, m)) * 2.2
def boom():
    t = T(1.8); return np.tanh((sw(38 + 95 * E(t, 16)) * E(t, 3.4) * 1.5 + bp(ns(1.8), None, 900) * E(t, 14) * 1.6 + bp(ns(1.8), 1500, 7000) * E(t, 45) * .7 + bp(ns(1.8), None, 180) * E(t, 3) * 1.3) * 1.5) * .85
def thud(): t = T(.5); return np.tanh((sw(55 + 90 * E(t, 30)) * E(t, 11) + bp(ns(.5), 200, 1500) * E(t, 40) * .7) * 1.4) * .7
def debris():
    o = np.zeros(int(1.6 * SR))
    for _ in range(34): a = int(R.uniform(.05, 1.3) ** 1.2 * SR); d = R.uniform(.02, .06); x = bp(ns(d), 700, R.uniform(1800, 5000)) * E(T(d), 70) * R.uniform(.2, 1); o[a:a + len(x)] += x[:len(o) - a]
    return o * .5
def crack():
    o = np.zeros(int(.8 * SR))
    for a in np.cumsum(R.exponential(.045, 11)): 
        i = int(a * SR); x = bp(ns(.09), 900, 6500) * E(T(.09), 60); n = min(len(x), len(o) - i)
        if n > 0: o[i:i + n] += x[:n]
    return o * .9
def heart():
    o = np.zeros(int(.7 * SR))
    for a, g in ((0, 1), (.2, .75)): t = T(.25); x = sw(42 + 38 * E(t, 30)) * E(t, 16) * g; i = int(a * SR); o[i:i + len(x)] += x
    return np.tanh(o * 1.8) * .8
SFX = dict(boom=boom, thud=thud, debris=debris, crack=crack, heart=heart,
    whoosh=lambda: sweepnoise(.45, 500, 2600, lambda u: np.sin(np.pi * u) ** 1.6) * .8, swish=lambda: sweepnoise(.22, 1500, 5000, lambda u: np.sin(np.pi * u) ** 2) * .5,
    fall=lambda: sw(1500 * (300 / 1500) ** (T(.36) / .36)) * np.linspace(.15, .4, len(T(.36))) + sweepnoise(.36, 3000, 700, lambda u: u ** 1.5)[:len(T(.36))] * .4,
    drop=lambda: sw(1300 * (240 / 1300) ** (T(.55) / .55)) * .3 * np.minimum(1, (1 - T(.55) / .55) * 12), pop=lambda: sw(420 + 900 * T(.09) / .09) * E(T(.09), 26) * .6,
    riser=lambda: (sweepnoise(1.6, 300, 5000, lambda u: u ** 2.2)[:len(T(1.6))] * .8 + sw(110 * 2 ** (T(1.6) / 1.6 * 2)) * (T(1.6) / 1.6) ** 2 * .25), rumble=lambda: bp(ns(2.6), None, 110, 4) * np.sin(np.pi * np.linspace(0, 1, int(2.6 * SR))) ** .6 * 5,
    ding=lambda: sum(np.sin(2 * np.pi * f * T(1.1)) * E(T(1.1), k) * g for f, k, g in ((1318, 4, .3), (2637, 6, .15), (3951, 9, .08))), jump=lambda: sw(260 + 460 * T(.22) / .22) * .35 * (1 - T(.22) / .22), step=lambda: bp(ns(.12), 120, 900) * E(T(.12), 42) * .8,
    creak=lambda: np.tanh(sw(95 + 40 * np.sin(T(.9) * 7) + 18 * np.sin(T(.9) * 61)) * 3) * bp(ns(.9), None, 60) * 1.4, wind=lambda: sweepnoise(2.4, 350, 700, lambda u: np.sin(np.pi * u)) * .5, knock=lambda: np.concatenate([(sw(np.full(len(T(.2)), 118.)) * E(T(.2), 34) * 1.1 + bp(ns(.2), 300, 1500) * E(T(.2), 70) * .8) * a for a in (.8, 1.)]),
    clap=lambda: sum(np.pad(bp(ns(.16), 700, 5200) * E(T(.16), 42), (d, 900 - d)) for d in (0, 330, 700)) * .7, clang=lambda: np.tanh(sum(sw(np.full(len(T(1.5)), f)) * E(T(1.5), k) for f, k in ((212, 3), (347, 4), (561, 5.5), (893, 7), (1410, 9))) * .4 + bp(ns(1.5), 1500, 7000) * E(T(1.5), 45)) * .8,
    tick=lambda: bp(ns(.03), 2500, 7000) * E(T(.03), 160) * .9, sting=lambda: np.tanh(sum(sw(np.full(len(T(1.6)), f)) for f in (55, 82.4, 110, 116.5)) * E(T(1.6), 1.8) * .5) * .7)
SAGA = C.get('score') in ('saga', 'cutout'); LEAD = {}  # SAGA: film-style mixing
if C.get('score') == 'saga': import saga; SFX.update(saga.SFX)
elif SAGA: import story as saga; SFX.update(saga.SFX); LEAD = saga.LEAD  # cue time = the loudest moment of a whoosh, not its start
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; return np.frombuffer(r, np.float32).reshape(-1, 2).copy()
ir = np.stack([bp(ns(.9), 250, 6000) * E(T(.9), 6.5) for _ in range(2)], 1); ir /= np.sqrt((ir ** 2).sum(0))
def level(x):  # even out a voice clip: slow compressor, then a fixed loudness
    m = np.abs(x).max(1); h = SR // 100; e = np.repeat([m[i:i + h].max() for i in range(0, len(m), h)], h)[:len(m)]; e = fftconvolve(e, np.hanning(SR // 12) / (SR / 24), 'same').clip(1e-3)
    x = bp(x.T, 85, None).T * (np.minimum(1, (.16 / e)) ** .4)[:, None]; loud = m > .05; r = np.sqrt((x[loud] ** 2).mean()) if loud.any() else 1
    return np.tanh(x * .2 * (max(r, 1e-4) / .1) ** .3 / max(r, 1e-4))
def voicefx(x, kind):
    if kind == 'monster':  # how the lens makes people sound: lower, doubled, dirty. Same length as the real line
        f = lambda k: (lambda r: np.frombuffer(r, np.float32).reshape(-1, 2))(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', f'asetrate={int(SR * k)},aresample={SR},atempo={1 / k:.4f}', '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout); a, b = f(.76), f(.6); n = min(len(a), len(b), len(x)); t = np.arange(n) / SR; y = a[:n] * .55 + b[:n] * .3 + x[:n] * .5; y = np.tanh(y * (1 + .12 * np.sin(2 * np.pi * 43 * t))[:, None] * 1.7) * .72; return bp(y.T, None, 8000).T
    if kind == 'radio': y = np.tanh(bp(x.T, 380, 3300).T * 2.2) * .62; return y + np.stack([bp(ns(len(x) / SR + .01), 1500, 4000)[:len(x)]] * 2, 1) * .012
    if kind == 'wall': return bp(x.T, 180, 2300).T * 1.25  # through a wall
    if kind == 'far': d = np.zeros_like(x); [d.__setitem__(slice(k, None), d[k:] + x[:-k] * g) for k, g in ((4200, .5), (9100, .33), (15800, .2))]; return bp(x.T, None, 2600).T * .8 + d * .8
    return x
vo = np.zeros((N, 2)); fx = np.zeros((N, 2)); cache = {}
def put(buf, x, t, g=1.):
    i = int(t * SR); x = x if x.ndim == 2 else np.stack([x, x], 1); n = min(len(x), N - i)
    if i >= 0 and n > 0: buf[i:i + n] += x[:n] * g
for s in C['shots']:
    p = f'{B}/vo/{s["id"]}.wav'
    if os.path.exists(p) and s['id'] in json.load(open(f'{B}/timing.json')): put(vo, voicefx(level(load(p)), s.get('fx')), s['start'] + s['pre'], s.get('gain') or 1.)
for t, name, g in C['cues']:
    if name not in cache:
        own = next((f'{ep}/sfx/{name}.{e}' for e in ('wav', 'mp3') if os.path.exists(f'{ep}/sfx/{name}.{e}')), None)
        if not own and name not in SFX: sys.exit(f'Unknown sound "{name}". Available: {", ".join(sorted(SFX))}')
        cache[name] = load(own) if own else SFX[name]()
    put(fx, cache[name], max(0, t - LEAD.get(name, 0)), g * .62)
fx += np.stack([fftconvolve(fx[:, c], ir[:, c])[:N] for c in (0, 1)], 1) * .16
# score: pulse bass, plucks, soft pad; each shot's `mood` picks the chords and drive
MOOD = dict(light=([[0, 4, 7, 11], [9, 12, 16, 19], [5, 9, 12, 16], [7, 11, 14, 17]], 1., 45), tense=([[0, 3, 7, 12], [0, 3, 8, 12], [-2, 2, 5, 10], [-1, 2, 7, 11]], 1., 45), dread=([[0, 3, 6, 12], [0, 1, 7, 12], [0, 3, 6, 11], [-1, 3, 6, 11]], .55, 41), awe=([[0, 7, 12, 16], [5, 12, 16, 21], [9, 12, 16, 23], [7, 14, 17, 21]], .5, 45), none=([[0]], 0, 45))
def score():
    m = np.zeros((N, 2)); bpm = 104; beat = 60 / bpm; hz = lambda n: 440 * 2 ** ((n - 69) / 12); cur = 'light'; sh = C['shots']; k = 0; t = 0; i = 0
    def pluck(f, d=.5): x = T(d); return (np.sin(2 * np.pi * f * x) + .4 * np.sin(4 * np.pi * f * x) * E(x, 9) + .15 * np.sin(6 * np.pi * f * x) * E(x, 16)) * E(x, 8)
    hat = bp(ns(.05), 7000, None) * E(T(.05), 90); kick = sw(46 + 95 * E(T(.3), 38)) * E(T(.3), 12)
    while t < C['dur']:
        while k < len(sh) and sh[k]['start'] <= t + .01: cur = sh[k]['mood'] or cur; k += 1
        ch, dr, root = MOOD.get(cur, MOOD['light']); bar = i // 16; c = ch[bar % len(ch)]; e = i % 16
        if dr:
            if e == 0: d = 4 * beat; x = T(d + .6); env = np.minimum(1, x / .5) * np.minimum(1, (d + .6 - x) / .6); [put(m, np.stack([np.sin(2 * np.pi * hz(root + 12 + n) * x + q * 1.1) + .3 * np.sin(2 * np.pi * hz(root + 24 + n) * 1.003 * x) for q in (0, 1)], 1) * env[:, None], t, .045) for n in c]
            if e % 4 == 0 and dr > .7: put(m, kick, t, .3)
            if e % 2 == 0 and dr > .7: put(m, hat, t, .05 if e % 4 else .025)
            if e in (0, 3, 6, 8, 11, 14) or dr < .7 and e % 8 == 0: x = T(beat * .8); put(m, np.tanh(np.sin(2 * np.pi * hz(root - 12 + c[0]) * x) * 1.6) * E(x, 4) * np.minimum(1, x / .006), t, .17)
            if dr > .7 and e in (0, 2, 3, 6, 8, 10, 11, 14): put(m, pluck(hz(root + 24 + c[(i * 3 + bar) % len(c)])), t, .085)
        i += 1; t = i * beat / 4
    return m
own = next((f'{ep}/music.{e}' for e in ('mp3', 'wav', 'm4a') if os.path.exists(f'{ep}/music.{e}')), None)
if own: x = load(own); mus = np.concatenate([x] * int(np.ceil(N / len(x))))[:N] * .32
elif SAGA: mus = saga.score(C, N) * .62
else: mus = score()
mus *= np.minimum(1, (C['dur'] - np.arange(N) / SR) / 1.5).clip(0)[:, None]
# duck music under the voice, and under big hits
a = np.abs(vo).max(1); h = SR // 50; e = np.repeat([a[i:i + h].max() for i in range(0, N, h)], h)[:N]; duck = 1 - .62 * np.clip(fftconvolve(e, np.hanning(SR // 3) / (SR / 6), 'same') * 3, 0, 1)
amb = np.zeros((N, 2))
if SAGA:
    i = 0; S = C['shots']
    while i < len(S):  # neighbouring shots with the same ambience share one take
        j = i
        while j + 1 < len(S) and S[j + 1].get('amb') == S[i].get('amb'): j += 1
        if S[i].get('amb'): put(amb, saga.ambience(S[i]['amb'], S[j]['start'] + S[j]['dur'] - S[i]['start']), S[i]['start'])
        i = j + 1
    hush = np.ones(N); r = int(.03 * SR)  # the world goes silent while a big hit is frozen
    for s in S:
        for a, d in s.get('hush', []): i, j = int((a + .06) * SR), int((a + d) * SR); hush[i:j] = np.minimum(hush[i:j], .1)
    hush = fftconvolve(hush, np.ones(r) / r, 'same'); mus *= hush[:, None]; amb *= hush[:, None]
    tail = np.ones(N)  # and the hit's own tail drops away, so the release lands harder
    for s in S:
        for a, d in s.get('hush', []): i, j = int((a + .16) * SR), int((a + d - 1 / 24) * SR); tail[i:j] = np.minimum(tail[i:j], .2)
    fx *= fftconvolve(tail, np.ones(r) / r, 'same')[:, None]
    mus *= (1 - .55 * np.clip(fftconvolve(e, np.hanning(SR // 3) / (SR / 6), 'same') * 3, 0, 1))[:, None]; fx *= (1 - .5 * np.clip(e * 3, 0, 1))[:, None]; vo *= 1.12
fx += amb
mix = vo * .95 + fx * (1 - .25 * np.clip(e * 2, 0, 1))[:, None] + mus * .62 * duck[:, None]; mix = np.tanh(mix * 1.15) ; mix *= (np.minimum(1, (C['dur'] - np.arange(N) / SR) / .5).clip(0))[:, None]; mix *= .89 / np.abs(mix).max()
sf.write(f'{B}/mix_raw.wav', mix, SR); LIM = 'aresample=192000,alimiter=limit=0.8:level=false,aresample=48000'
if SAGA:  # one fixed gain keeps the quiet scenes quiet and the hits big
    import re; g = 0
    for _ in range(3): g += -14 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{B}/mix_raw.wav', '-af', f'volume={g}dB,{LIM},ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
    AF = f'volume={g:.2f}dB,{LIM}'
else: AF = 'loudnorm=I=-14:TP=-1.5:LRA=11'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{B}/mix_raw.wav', '-af', AF, '-ar', str(SR), f'{B}/mix.wav'], check=True); os.remove(f'{B}/mix_raw.wav'); print('Mixed', f'{B}/mix.wav')
