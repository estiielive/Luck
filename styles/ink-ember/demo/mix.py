"""Ink & Ember demo: score (orchestral samples), synthesized magic and foley, voice. 120 bpm, every hit read from the film's own times.
  python mix.py            -> out/mix.wav (38.5 s)      python mix.py short -> out/mix_short.wav (the teaser: the same mix, cut like the picture)"""
import sys, os, json
LIB = os.environ.get('LIB') or sys.exit('set LIB to the Lemo-Opuscar library'); sys.path.insert(0, LIB)
import numpy as np, soundfile as sf, soxr
from scipy.ndimage import uniform_filter1d
from core.audio import sampler as S
from core.audio.sfx import *
HERE = os.path.dirname(os.path.abspath(__file__)); DUR = 38.5; N = int(DUR * SR); rng = np.random.default_rng(3); S.seed(4)
new = lambda: np.zeros((N, 2), np.float32); mus, fx, amb = new(), new(), new()
def M(t, inst, p, d, v=.6, pan=0., g=1., **k): add(mus, (S.hit(inst, p, v) if p is None or (isinstance(p, str) and inst in ('snare',)) else S.note(inst, p, d, vel=v, **k)), t, g, pan)
H = lambda t, inst, var=None, v=.7, g=1., pan=0.: add(mus, S.hit(inst, var, v), t, g, pan)
sweep = lambda f0, f1, d, c=1.: np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t_(d) / d) ** c) / SR) if False else np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** ((t_(d) / d) ** c)) / SR)
fade = lambda x, a=.01, b=.05: x * np.minimum(1, np.arange(len(x)) / (a * SR)) * np.minimum(1, np.arange(len(x))[::-1] / (b * SR))

# ---------- magic ----------
def plasma(d, f0=70, f1=130, grow=True):
    tt = t_(d); f = np.cumsum(f0 * (f1 / f0) ** (tt / d)) / SR; saw = sum(np.sin(2 * np.pi * f * k + k) / k for k in range(1, 9)); wob = 1 + .5 * np.sin(2 * np.pi * (13 + 9 * tt / d) * tt)
    cr = hp(noise(d), 2500) * (rng.random(len(tt)) > .9965); cr = bp(np.convolve(cr, np.exp(-np.arange(900) / 130), 'same'), 1500, 9000)
    x = np.tanh(saw * wob * .9) * .5 + norm(cr) * .5 + bp(noise(d), 300, 1600) * .12; return norm(x) * ((tt / d) ** 1.7 if grow else 1)
def snap(): d = .09; return norm(bp(noise(d), 1400, 5200) * env_exp(d, .007) + np.sin(2 * np.pi * 1750 * t_(d)) * env_exp(d, .01) * .5)
def stop_time(deep=1.):                                  # the world is pulled to a halt: a falling tone, a reversed breath, paper
    d = 1.1; x = sweep(420 * deep, 34, d, .55) * env_exp(d, .4); y = bp(noise(d), 500, 5000) * np.exp(-((t_(d) - .22) / .16) ** 2); return norm(x + norm(y) * .45 + lp(noise(d), 160) * env_exp(d, .3) * .6)
def resume(): d = .5; tt = t_(d); return norm(sweep(60, 900, d, 2.) * (tt / d) ** 2 * .6 + bp(noise(d), 400, 7000) * (tt / d) ** 3)
def boom():
    d = 3.2; tt = t_(d); sub = np.sin(2 * np.pi * np.cumsum(28 + 70 * np.exp(-tt * 9)) / SR) * env_exp(d, .75); return norm(np.tanh(sub * 1.6) + lp(noise(d), 900) * env_exp(d, .24) * .9 + hp(noise(d), 2500) * env_exp(d, .05) * .6 + lp(brown(d), 260) * env_exp(d, .9) * .5)
def shoe(v=1., stone=1.): d = .11; return norm(lp(noise(d), 1500) * env_exp(d, .008) + np.sin(2 * np.pi * 145 * t_(d)) * env_exp(d, .018) * .8 + hp(noise(d), 3500) * env_exp(d, .004) * .25) * v
def tick(hi=1., v=1.): d = .12; return norm(np.sin(2 * np.pi * 2350 * hi * t_(d)) * env_exp(d, .009) + np.sin(2 * np.pi * 910 * hi * t_(d)) * env_exp(d, .02) * .7 + hp(noise(d), 4000) * env_exp(d, .002)) * v
def scratch(d): x = bp(noise(d), 1800, 6500) * (.55 + .45 * np.sin(2 * np.pi * 9 * t_(d))); return norm(fade(x, .02, .05))
def crackle(d, n): x = np.zeros(int(d * SR)); [x.__setitem__(slice(s, s + len(c)), x[s:s + len(c)] + c[:len(x) - s]) for s, c in ((int(rng.random() ** .6 * (d - .1) * SR), clack(1.5 + rng.random(), .3 + .7 * rng.random())) for _ in range(n))]; return norm(x)
def bell(f, d=2.2): tt = t_(d); return norm(sum(a * np.sin(2 * np.pi * f * r * tt) * np.exp(-tt / (tau)) for r, a, tau in [(1, 1, .8), (2.76, .45, .4), (5.4, .22, .18), (8.9, .1, .09)]))
mf = lambda p: S.hz(p)

# ---------- ambience ----------
wind = bp(noise(DUR), 180, 900) * (.6 + .4 * np.sin(2 * np.pi * .13 * t_(DUR))); wind = norm(wind); town = np.ones(N); tt = t_(DUR)
frozen = ((tt > 4) & (tt < 23.95)) | (tt > 34.75); world = uniform_filter1d((~frozen).astype(float), int(.03 * SR)); room = norm(lp(noise(DUR), 240)); hum = (np.sin(2 * np.pi * 110 * tt) + .6 * np.sin(2 * np.pi * 165.3 * tt)) * (.5 + .5 * np.sin(2 * np.pi * .21 * tt))
for ch, ph in ((0, 0), (1, 900)): amb[:, ch] += np.roll(wind, ph) * .05 * world + np.roll(room, ph) * .018 * (1 - world) + hum * .006 * (1 - world)

# ---------- picture sounds ----------
A = lambda x, t, g=1., pan=0.: add(fx, x, t, g, pan)
A(whoosh(.3), .1, .35, -.1); A(plasma(3.72, 62, 190), .28, .62); A(bell(mf('D6'), .8), .3, .1); A(whoosh(.5), 2.3, .35)
A(snap(), 4.0, .9, -.1); A(stop_time(), 4.02, .75); A(bell(mf('A5'), 3), 4.06, .12, .2)
for i, c in enumerate('WHATIFYOUCOULDSTOPTIME'): A(scratch(.07), 4.66 + i * .052, .10, -.4 + .01 * i)
A(scratch(.3), 6.95, .2, -.3); A(tick(1.3), 8.95, .18, -.2); A(bell(mf('D7'), .5), 8.95, .05, -.2)          # a poke at the bolt
for i in range(3): A(creak(), 10.45 + i * .38, .30, -.1)
for i in range(6): A(shoe(.5), 10.5 + i * .2, .3, .15); A(scratch(.1), 10.52 + i * .2, .10, .15)
A(scratch(.13), 11.0, .28, -.3); A(scratch(.13), 11.14, .30, -.25); A(pop(), 12.35, .25, .1); A(scratch(.35), 12.35, .16, .1)
for i in range(8): A(tick(.7, .6), 13.8 + i * .2, .14, -.5 + .1 * i)
A(scratch(1.7), 13.75, .07, -.4); A(scratch(.25), 15.5, .2, -.4); A(whoosh(.5), 16.05, .22, -.3); A(pop(), 16.57, .35, -.4); A(crackle(.3, 8), 16.57, .2, -.4)
def xh(t): return 2410 + (1085 - 2410) * np.clip((t - 17.5) / 4.5, 0, 1)
prev = None
for k in np.arange(17.5, 22.0, 1 / 480):                 # a footstep each time a foot lands (the walk cycle of rig.js)
    u = (2410 - xh(k)) / (4 * .14 * 560) + .25; n = int(np.floor(u * 2))
    if prev is not None and n != prev: A(shoe(.9), k, .55, .1 if n % 2 else -.1)
    prev = n
for t0, p in ((18.0, 'D5'), (20.0, 'F5'), (22.2, 'A5')): A(bell(mf(p), 2.6), t0, .2); A(thump(1, 60), t0, .32)
for i, k in enumerate(list(np.arange(4.5, 17.5, 1.0)) + list(np.arange(17.5, 21, .5)) + list(np.arange(21, 23.3, .25))): A(tick(1. if i % 2 else .84), k, .07 + (.10 if k > 17.4 else 0) + (.05 if k > 21 else 0), .25 if i % 2 else -.25)
A(snap(), 23.95, .95, -.2); A(resume(), 23.5, .5); pz = plasma(2.4, 120, 210, False); d = len(pz) / SR
g = np.interp(t_(d), [0, .15, .9, 1.5, 2.4], [.15, .5, .28, .5, 1.]); pan = np.interp(t_(d), [0, .5, 1., 1.6, 2.4], [-.1, .7, .8, .3, 0.]); s = int(24.05 * SR); fx[s:s + len(pz), 0] += pz * g * np.cos((pan + 1) * np.pi / 4) * .75; fx[s:s + len(pz), 1] += pz * g * np.sin((pan + 1) * np.pi / 4) * .75
for i in range(7): A(bp(noise(.07), 500, 2500) * env_exp(.07, .02), 24.05 + i * .11, .25, .3 + .05 * i)        # the pigeon's wings
A(boom(), 26.5, 1.15); A(S.hit('crash', None, .9), 26.52, .5); A(crash(), 26.75, .35, .2); A(roar(2.2), 26.7, .25)
for i in range(9): A(clack(.5 + .1 * i, .5), 27.1 + i * .13 + rng.random() * .06, .14, -.6 + .14 * i)
A(crackle(1.35, 22), 28.9, .42); A(S.hit('claves', None, .9), 30.5, .25); A(crash(), 30.5, .6); A(bell(mf('D5') * 1.01, 3), 30.5, .18); A(clack(.5), 31.05, .4, -.3); A(clack(.55), 31.2, .35, .35); A(whoosh(.5), 30.6, .2)
A(heartbeat(), 33.05, .5); A(heartbeat(), 33.75, .6); A(heartbeat(), 34.3, .7); A(snap(), 34.75, .8, .1); A(stop_time(.6), 34.77, .6)
for k in (35.75, 36.25, 36.75): A(shoe(1.), k, .6, .15); A(thump(.6, 48), k, .25, .1)
A(bell(mf('D3'), 3), 36.2, .34); A(thump(1, 45), 36.2, .5); A(bp(noise(.16), 500, 2600) * env_exp(.16, .05), 37.0, .3, -.1); A(snap(), 37.99, .8)

# ---------- score: D minor, 120 bpm ----------
# 0–4  the charge: spiccato strings climb, timpani roll, a low brass swell, cut dead by the snap
for i in range(15): k = i * .25 + .1; M(k, 'cellos_spic', ['D2', 'D3', 'D2', 'F3', 'D2', 'D3', 'E2', 'G3'][i % 8], .2, .5 + .03 * i, -.2, .8); M(k, 'violins_spic', ['D4', 'F4', 'A4', 'F4', 'D4', 'F4', 'Bb4', 'A4'][i % 8], .2, .35 + .035 * i, .25, .6)
M(.1, 'trombone', 'D2', 2.2, .5, .2, .5, attack=.3); M(2.1, 'trombone', 'Eb2', 1.85, .75, .2, .6, attack=.3); M(2.1, 'horn', 'Bb3', 1.85, .6, -.2, .5, attack=.5); M(2.5, 'violins_trem', 'Eb5', 1.45, .6, .3, .5, attack=.4)
for i in range(18): H(2.6 + i * .075, 'timpani', 1, .2 + .035 * i, .5, .1)
cut = int(4.0 * SR); mus[cut:cut + 1200] *= np.linspace(1, 0, 1200)[:, None]; mus[cut + 1200:] = 0
# 4.5–17.5  time out: a sly pizzicato, bassoon and glass
def sly(t0, bars, v=.5):
    for b in range(bars):
        t = t0 + b * 2; r = ['D2', 'Bb1', 'G1', 'A1'][b % 4]; up = {'D2': ['F3', 'A3'], 'Bb1': ['F3', 'Bb3'], 'G1': ['Bb3', 'D4'], 'A1': ['E3', 'C#4']}[r]
        M(t, 'contrabass_pizz', S.midi(r) + 12, .5, v + .1, 0, .8); M(t + 1, 'contrabass_pizz', S.midi(r) + 19, .5, v, 0, .7)
        for k in (.5, 1.5): [M(t + k, 'violas_pizz', p, .3, v * .8, .3, .55) for p in up]
for t, p in ((4.75, 'A5'), (5.25, 'D6'), (5.75, 'F6')): add(mus, bell(mf(p), 1.8), t, .075, .2)
sly(6.5, 2); [M(t, 'bassoon_stac', p, .2, .55, -.3, .6) for t, p in ((8.5, 'D3'), (8.75, 'F3'), (9., 'E3'), (9.25, 'Bb2'), (9.5, 'A2'))]
for i in range(5): M(10.2 + i * .25, 'violas_pizz', S.midi('D4') + i, .2, .4 + .07 * i, .2, .5)
M(11.0, 'tuba_stac', 'Ab1', .3, .8, .2, .7); M(11.0, 'trombone_stac', 'D2', .3, .7, .1, .6); M(12.5, 'clarinet_stac', 'A4', .15, .5, .3, .5); M(12.75, 'clarinet_stac', 'D5', .2, .55, .3, .5)
sly(13.5, 1); sly(15.5, 1); [M(13.75 + i * .125, 'violins_pizz', ['D5', 'E5', 'F5', 'G5', 'A5', 'G5', 'F5', 'E5'][i % 8], .12, .35, -.35, .4) for i in range(13)]; M(16.5, 'trumpet_mute', 'D4', .4, .5, -.3, .4); H(16.57, 'snare', 'on', .4, .35, -.3)
# 17.5–22  the walk: bass on every step, the tune on clarinet
WALK = ['D2', 'F2', 'A2', 'C3', 'Bb2', 'A2', 'G2', 'E2', 'A2']
for i, p in enumerate(WALK): M(17.5 + i * .5, 'contrabass_pizz', S.midi(p) + 12, .45, .68, 0, .95); M(17.5 + i * .5, 'cellos_pizz', S.midi(p) + 12, .4, .4, -.2, .5)
TUNE = [(0, 'A4', .4), (.75, 'Bb4', .2), (1, 'A4', .4), (1.5, 'F4', .4), (2.25, 'D4', .2), (2.5, 'F4', .4), (3, 'E4', .7), (3.75, 'C#4', .2), (4, 'D4', .4)]
for k, p, d in TUNE: M(17.5 + k, 'clarinet', p, d, .55, .3, .55); M(17.5 + k, 'bassoon', S.midi(p) - 12, d, .4, -.3, .35)
for i in range(8): add(mus, snap(), 17.75 + i * .5 + .25, .10, .4)
# 22–23.95 nothing but the clock.  24–26.5 it comes back: everything at once, rising
for i in range(20): k = 24 + i * .125; M(k, 'violins_spic', ['D5', 'A4', 'Bb4', 'F4', 'E5', 'C#5'][i % 6], .12, .5 + .02 * i, .3, .6); M(k, 'cellos_spic', ['D2', 'D3', 'D2', 'Eb3'][i % 4], .12, .6 + .018 * i, -.25, .8)
for t, p in ((24, ('D2', 'D3', 'A3')), (25, ('Bb1', 'D3', 'Bb3')), (25.75, ('A1', 'E3', 'C#4'))): M(t, 'trombone', S.midi(p[0]) + 12, .74, .8, .2, .6); M(t, 'horn', p[1], .74, .8, -.2, .6); M(t, 'horn', p[2], .74, .75, -.3, .55); H(t, 'timpani', 1, .9, .8); H(t, 'bass_drum', None, .8, .7)
M(24.5, 'violins_trem', 'A5', 1.95, .75, .3, .5, attack=.8); [H(25.5 + i * .0625, 'snare', 'on', .3 + .035 * i, .5) for i in range(16)]
# 26.5 the hit
for p in ('D2', 'D3', 'A3'): M(26.52, 'trombone', p, .9, .95, .2, .5)
M(26.52, 'tuba', 'D2', 1.3, .9, 0, .7); H(26.52, 'gong', None, .6, .5); H(26.52, 'timpani', 1, 1., .9)
# 27.5–31.3 what is left: a low string bed; then the walking tune again, slow, on glass and one violin
for p, v in (('D2', .4), ('A2', .32)): M(27.6, 'cellos', p, 3.4, v, -.15, .55, attack=1.)
M(28.9, 'violins_trem', 'C#5', 1.6, .3, .3, .35, attack=.9)
for k, p in ((31.0, 'A5'), (31.6, 'Bb5'), (31.9, 'A5'), (32.4, 'F5')): add(mus, bell(mf(p), 2.4), k, .10, .15)
for p, v in (('D2', .45), ('F3', .35), ('C#4', .32), ('G#4', .25)): M(31.25, 'violas' if p in ('F3', 'C#4') else 'cellos' if p == 'D2' else 'violins', p, 2.0, v, 0, .5, attack=.25)
for p, v in (('D5', .55), ('Eb5', .5), ('G#4', .5)): M(33.0, 'violins_trem', p, 1.74, v, .2, .45, attack=.9)
[H(33.6 + i * .08, 'timpani', 1, .15 + .05 * i, .5) for i in range(14)]
c2 = int(34.75 * SR); mus[c2:c2 + 1200] *= np.linspace(1, 0, 1200)[:, None]; mus[c2 + 1200:] = 0
for i, p in enumerate(['D2', 'F2', 'A2', 'C3', 'Bb2']): M(35.5 + i * .5, 'contrabass_pizz', p, .5, .75, 0, 1.); M(35.5 + i * .5, 'tuba_stac', S.midi(p), .2, .35, .1, .4)
M(36.2, 'organ_pedal', 'D2', 1.75, .5, 0, .35); M(36.2, 'violins_trem', 'Eb5', 1.8, .35, .3, .4, attack=1.2)

# ---------- mix ----------
mus = S.room(mus, size=.45, mix=.16)[:N]; wet = S.room(fx, size=.55, mix=.14)[:N]; end = int(38.0 * SR)
AT = json.load(open(f'{HERE}/voice/at.json')); vo = np.zeros(N, np.float32)
for k, t in AT.items():
    x, sr = sf.read(f'{HERE}/voice/{k}.wav', dtype='float32'); x = soxr.resample(x, sr, SR); x = hp(x, 85); x = compress(norm(x, .9), .16, 3.2); x = norm(x, .8); x = x + bp(x, 2500, 6500) * .22; s = int(t * SR); vo[s:s + len(x)] += x[:N - s]
on = np.abs(vo) > .02; rms = lambda x, m: np.sqrt(np.mean(x[m] ** 2)); duck = uniform_filter1d(uniform_filter1d(on.astype(float), int(.22 * SR)).clip(0, .35) / .35, int(.12 * SR))
voi = np.stack([vo, vo], 1); voi = voi + S.room(voi, size=.18, mix=1.)[:N] * .05; vg = .14 / rms(voi[:, 0], on)
def level(x, target): m = np.abs(x).max(1) > .01; return x * (target / (np.sqrt(np.mean(x[m] ** 2)) + 1e-9))
mus = level(mus, .062) * (1 - .52 * duck)[:, None]; wet = level(wet, .085) * (1 - .38 * duck)[:, None]; mix = mus + wet + amb * 1.1 + voi * vg
mix[end:] *= np.exp(-np.arange(N - end) / (.09 * SR))[:, None]; mix[:, 0] = limit(mix[:, 0], .92); mix[:, 1] = limit(mix[:, 1], .92)
lo = sum(rms(lp(mix[:, c], 120), slice(None)) for c in (0, 1)); al = sum(rms(mix[:, c], slice(None)) for c in (0, 1)); print('below 120 Hz:', round(20 * np.log10(lo / al), 1), 'dB re full; voice/music while speaking:', round(20 * np.log10(rms(voi[:, 0] * vg, on) / rms(mus[:, 0], on)), 1), 'dB')
OUT = os.environ.get('OUT') or f'{HERE}/out'; os.makedirs(OUT, exist_ok=True)
if 'short' in sys.argv:
    CUT, CARD = [(0, 4.5), (13.5, 30.58)], 2.6; parts = []
    for a, b in CUT: p = mix[int(a * SR):int(b * SR)].copy(); n = 240; p[:n] *= np.linspace(0, 1, n)[:, None]; p[-n:] *= np.linspace(1, 0, n)[:, None]; parts.append(p)
    c = np.zeros((int(CARD * SR), 2), np.float32); add(c, boom(), 0, .5); add(c, bell(mf('D5'), 2.4), .02, .2); add(c, bell(mf('A5'), 2.4), .3, .16); add(c, bell(mf('G#5'), 2.), .6, .12); parts.append(c * np.linspace(1, .6, len(c))[:, None]); mix = np.concatenate(parts); sf.write(f'{OUT}/mix_short.wav', mix, SR); print('mix_short', len(mix) / SR)
else: sf.write(f'{OUT}/mix.wav', mix, SR); print('mix', len(mix) / SR)
