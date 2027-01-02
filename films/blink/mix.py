"""Copy Power: sound. Every cue is written beside its shot in acts/*.js (`// ~ name@time*gain`); the score is built on the five whistled notes A D C E F.
  LIB=… python mix.py                 -> out/mix.wav      (all 17 chapters, 3 at a time)
  LIB=… python mix.py teaser l19 l32  -> out/mix_teaser.wav (the same mix, cut from shot to shot, plus the end card)"""
import sys, os, json, re, subprocess
LIB = os.environ.get('LIB') or sys.exit('set LIB to the Lemo-Opuscar library'); sys.path.insert(0, LIB)
import numpy as np, soundfile as sf, soxr
from functools import lru_cache
from scipy.ndimage import uniform_filter1d
from core.audio import sampler as S
from core.audio.pluck import pluck
from core.audio.sfx import *
HERE = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(f'{HERE}/timeline.json')); SH = {s['id']: s for s in TL['shots']}; BT = {k: s.get('B') or [l['t'] for l in s['L']] for k, s in SH.items()}; rng = np.random.default_rng(3); S.seed(4); TAIL = 5.
# a recorded narrator: voice/narrator/<line>.flac, placed by voice/narrator.json (start, length, loudness of each line); without the recordings the built-in voice speaks
NARR = json.load(open(f'{HERE}/voice/narrator.json')) if os.path.isdir(f'{HERE}/voice/narrator') else {}
mid = lambda p: S.midi(p) if isinstance(p, str) else p
hz = lambda p: 440 * 2 ** ((mid(p) - 69) / 12)
tone = lambda f, d, ph=0: np.sin(2 * np.pi * f * t_(d) + ph)
def sweep(f0, f1, d, c=1.): return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** ((t_(d) / d) ** c)) / SR)
def fade(x, a=.01, b=.05): n = len(x); return x * np.minimum(1, np.arange(n) / (a * SR)) * np.minimum(1, np.arange(n)[::-1] / (b * SR))
def put(b, x, t, g=1.): i = int(t * SR); x = x[:max(0, len(b) - i)]; b[i:i + len(x)] += x * g
def seq(d, *ev):
    b = np.zeros(int(round(d * SR))); [put(b, x, t, g) for t, x, g in ev]; return b
many = lambda d, n, f, sh=1.: norm(seq(d, *[(rng.random() ** sh * (d - .12), f(i), .4 + .6 * rng.random()) for i in range(n)]))
# ---------- magic ----------
def plasma(d, f0=70, f1=130, grow=True):
    tt = t_(d); f = np.cumsum(f0 * (f1 / f0) ** (tt / d)) / SR; saw = sum(np.sin(2 * np.pi * f * k + k) / k for k in range(1, 9)); wob = 1 + .5 * np.sin(2 * np.pi * (13 + 9 * tt / d) * tt); cr = hp(noise(d), 2500) * (rng.random(len(tt)) > .9965); cr = bp(np.convolve(cr, np.exp(-np.arange(900) / 130), 'same'), 1500, 9000)
    return norm(np.tanh(saw * wob * .9) * .5 + norm(cr) * .5 + bp(noise(d), 300, 1600) * .12) * ((tt / d) ** 1.7 if grow else 1)
def snap(): d = .09; return norm(bp(noise(d), 1400, 5200) * env_exp(d, .007) + tone(1750, d) * env_exp(d, .01) * .5)
def boom(big=1.):
    d = 1.4 + 1.8 * big; tt = t_(d); sub = np.sin(2 * np.pi * np.cumsum(28 + 70 * np.exp(-tt * 9)) / SR) * env_exp(d, .25 + .5 * big); return norm(np.tanh(sub * 1.6) + lp(noise(d), 900) * env_exp(d, .14 + .1 * big) * .9 + hp(noise(d), 2500) * env_exp(d, .05) * .6 + lp(brown(d), 260) * env_exp(d, .4 + .5 * big) * .5)
def bell(f, d=2.2): return norm(sum(a * tone(f * r, d) * np.exp(-t_(d) / u) for r, a, u in [(1, 1, .8), (2.76, .45, .4), (5.4, .22, .18), (8.9, .1, .09)]))
def crackle(d, n): return many(d, n, lambda i: clack(1.5 + rng.random(), 1), .7)
def zap(d=.55): e = plasma(d, 210, 90, False) * env_exp(d, .16); return norm(seq(d, (0, snap(), 1.), (0, e, .9), (.02, norm(hp(noise(.3), 2200)) * env_exp(.3, .07), .5), (.12, crackle(.4, 9), .35)))
def thunder(): d = 3.; r = lp(brown(d), 190) * (.5 + .5 * np.abs(np.sin(2 * np.pi * 1.7 * t_(d) + 1) * np.sin(2 * np.pi * 4.3 * t_(d)))) * env_exp(d, 1.); return norm(seq(d, (0, norm(hp(noise(.25), 900)) * env_exp(.25, .035), .8), (.03, norm(r), 1.), (0, boom(.3), .5)))
def ice(): d = 1.2; return norm(seq(d, (0, many(1., 34, lambda i: fade(tone(2600 + 4200 * rng.random(), .1) * env_exp(.1, .018), .001, .01), 1.6), .8), (0, norm(hp(noise(.5), 4200)) * env_exp(.5, .11), .5), (.05, bell(hz('E7'), .9), .25)))
def burn(d): d = max(d, .6); x = lp(noise(d), 700) * (.6 + .4 * lp(noise(d), 9) / (np.abs(lp(noise(d), 9)).max() + 1e-9)); return fade(norm(norm(x) * .6 + many(d, int(d * 26), lambda i: clack(1.2 + 2 * rng.random(), 1)) * .5), .08, .3)
def fireball(): d = 1.3; tt = t_(d); return norm(bp(noise(d), 120, 1500) * np.minimum(1, tt / .09) * env_exp(d, .38) + lp(noise(d), 300) * env_exp(d, .3) * 1.2)
def windy(d): d = max(d, .8); tt = t_(d); m = .55 + .45 * np.sin(2 * np.pi * .31 * tt + rng.random() * 6) * np.sin(2 * np.pi * .13 * tt + 1); x = bp(noise(d), 180, 760) * m + bp(noise(d), 620, 1100) * m ** 3 * .6; return fade(norm(x), .25, .5)
def gold(): d = 1.9; return norm(seq(d, *[(i * .055, bell(hz(p), 1.5), .5 + .05 * i) for i, p in enumerate(['F5', 'A5', 'C6', 'E6', 'F6', 'A6'])], (0, norm(bp(noise(.9), 3000, 9000)) * np.sin(np.pi * t_(.9) / .9) ** 2, .25)))
def shine(): d = 1.4; return norm(seq(d, (0, bell(hz('A6'), 1.2), .8), (.07, bell(hz('E7'), 1.2), .6), (.14, bell(hz('A7'), 1.), .4)))
def home(): d = 2.2; return norm(seq(d, (0, sweep(300, 1150, .3, 1.4) * np.sin(np.pi * t_(.3) / .3), .25), *[(.28 + i * .05, bell(hz(p), 1.7), .6) for i, p in enumerate(['F5', 'C6', 'F6'])], (.28, norm(lp(noise(.12), 500)) * env_exp(.12, .03), .5)))
def drain(): d = 1.3; return norm(sweep(900, 60, d, .6) * .6 * np.exp(-t_(d) * .8) + bp(noise(d), 400, 3000) * (t_(d) / d) ** 2 * .5 + sweep(1350, 88, d, .6) * .3) * np.minimum(1, (d - t_(d)) / .08)
def rush(d=2.): d = 2.; tt = t_(d); return fade(norm(bp(noise(d), 250, 5200) * np.sin(np.pi * np.minimum(1, tt / d)) ** 1.5 + many(d, 30, lambda i: bell(1500 + 2500 * rng.random(), .3)) * .25), .1, .4)
def blue(): d = 2.4; return norm(seq(d, (0, sweep(420, 34, 1.1, .55) * env_exp(1.1, .4), 1.), (0, norm(lp(noise(.5), 160)) * env_exp(.5, .2), .5), (.06, bell(hz('D5'), 2.2), .22), (.1, bell(hz('A5'), 2.2), .16), (.1, norm(bp(noise(.9), 1500, 6000)) * np.exp(-((t_(.9) - .25) / .16) ** 2), .22)))
def stoptime(): d = 1.1; x = sweep(420, 34, d, .55) * env_exp(d, .4); y = norm(bp(noise(d), 500, 5000)) * np.exp(-((t_(d) - .22) / .16) ** 2); return norm(x + y * .45)
def swell(d=1.4): tt = t_(d); return fade(norm(hp(noise(d), 1800) * (tt / d) ** 3.2 * .8 + sweep(70, 260, d, 2) * (tt / d) ** 2 * .7), .01, .03)
def shim(d, lo=True): d = max(d, 1.); tt = t_(d); f = 55 if lo else 220; x = sum(np.sin(2 * np.pi * f * r * tt + 3 * np.sin(2 * np.pi * (.13 + .05 * i) * tt)) / (1 + i * .6) for i, r in enumerate([1, 1.5, 2.02, 3.01, 4.24])); return fade(norm(x + lp(noise(d), 200) * 1.5), .4, .6)
def hollow(): d = 2.8; tt = t_(d); b = norm(bp(noise(d), 260, 900)) * np.sin(np.pi * np.minimum(1, tt / 1.6)) ** 2; return fade(norm(shim(d) * .9 + b * .6 + sum(tone(f, d) for f in (311, 329.6, 466)) * .07 * np.sin(np.pi * tt / d)), .1, .5)
def scream(d=1.5, g=1.): tt = t_(d); f = 900 * np.exp(-tt * .9) * (1 + .09 * np.sin(2 * np.pi * 31 * tt)) + 180; x = np.sin(2 * np.pi * np.cumsum(f) / SR + 3.5 * np.sin(2 * np.pi * np.cumsum(f * 1.414) / SR)) + .7 * np.sin(2 * np.pi * np.cumsum(f * 1.06) / SR); return fade(norm(bp(x, 300, 5200) + bp(noise(d), 1200, 5000) * .35 + sweep(140, 40, d) * .6) * np.exp(-tt * .7), .02, .35)
def choir(d=3.5, ch=('F4', 'A4', 'C5', 'F5')):
    tt = t_(d); o = np.zeros(len(tt))
    for p in ch:
        for k in range(3): f = hz(p) * (1 + .004 * (k - 1)); ph = 2 * np.pi * f * tt + 2.2 * np.sin(2 * np.pi * (4.7 + .4 * k) * tt + k) * .25; o += sum(np.sin(ph * h) / h ** 1.25 for h in range(1, 10))
    return fade(norm(bp(o, 350, 900) + bp(o, 900, 1500) * .6 + bp(o, 2300, 3100) * .2), .7, 1.)
# ---------- little voices: a buzz through two vowel filters ----------
def vox(f0, d, form=(750, 1200), breath=.12):
    tt = t_(d); f = f0(tt / d) if callable(f0) else np.full(len(tt), f0); ph = np.cumsum(f) / SR; x = 2 * (ph % 1) - 1; return norm(bp(x, form[0] * .75, form[0] * 1.3) + .7 * bp(x, form[1] * .8, form[1] * 1.2) + .2 * bp(x, 2300, 3200) + breath * bp(noise(d), 800, 4000))
def ha(f, d=.13, form=(800, 1250)): return fade(vox(lambda u: f * (1.12 - .25 * u), d, form, .3), .015, .05)
def laugh(f=190, n=6, sp=.16): return norm(seq(n * sp + .25, *[(i * sp * (1 + .03 * i), ha(f * (1.1 - .04 * i)), 1 - .09 * i) for i in range(n)]))
def crowdlaugh(): return norm(seq(1.9, *[(rng.random() * .45, laugh(150 + 190 * rng.random(), 6, .14 + .05 * rng.random()), .6) for _ in range(9)]))
def crowd(d, v=.5): d = max(d, .5); tt = t_(d); x = bp(noise(d), 260, 1100) * (.7 + .3 * np.sin(2 * np.pi * .23 * tt)) + bp(noise(d), 1100, 2600) * .35; return fade(norm(x), .3, .5)
def cheer(d=2.6): tt = t_(d); e = np.minimum(1, tt / .22) * np.exp(-np.maximum(0, tt - .9) * 1.15); v = seq(d, *[(rng.random() * .35, fade(vox(lambda u, f=170 + 260 * rng.random(): f * (1 + .25 * np.sin(np.pi * u)), 1.2 + .7 * rng.random(), (780, 1250), .2), .1, .6), .5) for _ in range(16)]); c = many(d, 90, lambda i: norm(bp(noise(.03), 900, 3200)) * env_exp(.03, .006)); return fade(norm(norm(bp(noise(d), 400, 3000)) * .6 + norm(v) * .8 + c * .4) * e, .02, .3)
def yell(): return fade(vox(lambda u: 330 * (1 + .25 * np.sin(np.pi * u * .9) - .25 * u) * (1 + .03 * np.sin(2 * np.pi * 7 * u)), .8, (820, 1350), .15), .03, .2)
def gasp(): d = .55; return fade(norm(bp(noise(d), 700, 3400) * np.sin(np.pi * t_(d) / d) ** .7), .05, .12)
def sob(): return norm(seq(1.5, *[(i * .42, fade(vox(lambda u: 210 * (1.25 - .35 * u) * (1 + .05 * np.sin(2 * np.pi * 9 * u)), .3, (620, 1050), .3), .03, .12), 1 - .15 * i) for i in range(3)]))
def yip(): return norm(seq(.34, *[(i * .17, fade(vox(lambda u: 620 * (1 + .5 * np.sin(np.pi * u)), .1, (1100, 2100), .15), .006, .04), 1.) for i in range(2)]))
def pant(): return norm(seq(1.4, *[(i * .17, fade(norm(bp(noise(.1), 900, 2800)), .02, .05), .8 if i % 2 else 1.) for i in range(8)]))
def mumble(f=130, n=5): return norm(lp(seq(n * .17 + .3, *[(i * .17, fade(vox(lambda u, k=i: f * (1.15 - .2 * u + .08 * (k % 3)), .15, ((420, 900), (620, 1100), (330, 1500))[i % 3], .05), .02, .05), 1.) for i in range(n)]), 900))
growl = lambda: norm(seq(1.1, *[(rng.random() * .2, fade(vox(lambda u, f=80 + 90 * rng.random(): f * (1 - .2 * u), .8, (400, 850), .1), .1, .3), .6) for _ in range(9)]))
# ---------- foley ----------
def shoe(v=1.): d = .11; return norm(lp(noise(d), 1500) * env_exp(d, .008) + tone(145, d) * env_exp(d, .018) * .8 + hp(noise(d), 3500) * env_exp(d, .004) * .25) * v
def tick(hi=1.): d = .12; return norm(tone(2350 * hi, d) * env_exp(d, .009) + tone(910 * hi, d) * env_exp(d, .02) * .7 + hp(noise(d), 4000) * env_exp(d, .002))
def scratch(d): x = bp(noise(d), 1800, 6500) * (.55 + .45 * np.sin(2 * np.pi * 9 * t_(d))); return norm(fade(x, .02, .05))
def punch(big=0.): d = .5; return norm(np.sin(2 * np.pi * np.cumsum(55 + 120 * np.exp(-t_(d) * 30)) / SR) * env_exp(d, .07 + .06 * big) * 1.2 + lp(noise(d), 1900) * env_exp(d, .02) + bp(noise(d), 900, 3000) * env_exp(d, .007) * .8)
def poof(): d = .45; return norm(bp(noise(d), 250, 2400) * np.minimum(1, t_(d) / .012) * env_exp(d, .085) + sweep(260, 90, d) * env_exp(d, .06) * .6)
def page(): d = .32; return norm(bp(noise(d), 1600, 8000) * (np.exp(-((t_(d) - .07) / .035) ** 2) + .8 * np.exp(-((t_(d) - .2) / .03) ** 2)))
def card(): return norm(seq(1.5, (0, page(), .5), (0, sweep(1250, 620, .5, .7) * env_exp(.5, .2), .32), *[(.05 + i * .09, bell(hz(p), 1.1), .32) for i, p in enumerate(['E6', 'C6', 'A5'])]))
def squeak(): d = .3; u = t_(d) / d; return fade(norm(np.sin(2 * np.pi * np.cumsum(820 + 560 * np.sin(np.pi * u) + 40 * np.sin(2 * np.pi * 26 * u)) / SR) + .3 * bp(noise(d), 1500, 3500)), .02, .08)
def slide(): d = .9; return fade(norm(bp(noise(d), 900, 5200) * (1 - t_(d) / d) ** .6 + lp(noise(d), 300) * .5), .03, .25)
def crumble(): return norm(seq(1.9, (0, norm(lp(brown(1.9), 420)) * env_exp(1.9, .6), .9), (0, many(1.8, 46, lambda i: clack(.35 + .7 * rng.random(), 1), 1.6), .7)))
def flipsnd(): return norm(seq(.16, (0, tick(.6), .7), (.055, clack(.8), .8)))
def flips(): return many(1.9, 42, lambda i: flipsnd(), .9)
def runs(d): d = min(max(d, .6), 2.4); return norm(seq(d, *[(i * .135, shoe(), .8 + .2 * (i % 2)) for i in range(int(d / .135) - 1)]))
def steps(d): d = min(max(d, .6), 2.6); return norm(seq(d, *[(i * .36, shoe(), .8 + .2 * (i % 2)) for i in range(max(1, int((d - .1) / .36)))]))
def stampede(d): d = min(max(d, .8), 2.6); return fade(many(d, int(d * 48), lambda i: shoe() * 1. + 0), .05, .3)
def clockt(d): d = max(d, .6); return seq(d, *[(i * .5, tick(1. if i % 2 else .84), .8) for i in range(int((d - .1) / .5) + 1)])
def heart(): return heartbeat()
def bigstep(): return norm(seq(1.6, (0, thump(1, 46), 1.), (0, shoe(), .5), (0, boom(.1), .6)))
def crickets(d): d = max(d, .8); tt = t_(d); x = sum(tone(f, d) * (np.sin(2 * np.pi * r * tt + p) > .2) * (np.sin(2 * np.pi * .9 * tt + q) > -.1) for f, r, p, q in ((4150, 31, 0, 0), (4420, 27, 1, 2.2), (3900, 33, 2, 4))); return fade(norm(lp(x, 7000)), .2, .4)
def birds(d): d = max(d, .8); return many(d, int(d * 3.2), lambda i: fade(sweep(2600 + 1500 * rng.random(), 3300 + 1400 * rng.random(), .07 + .06 * rng.random()), .01, .03))
def rain(d): d = max(d, .8); return fade(norm(bp(noise(d), 1400, 9000) + .6 * many(d, int(d * 60), lambda i: tick(1.5 + rng.random()))), .2, .4)
beep = lambda f=990, d=.13: fade(tone(f, d) + .3 * tone(2 * f, d), .004, .02)
def honk(): d = .4; return fade(norm(np.sign(tone(392, d)) + np.sign(tone(494, d))) * .7, .01, .06)
def deflate(): d = 1.; u = t_(d) / d; return fade(norm(np.sin(2 * np.pi * np.cumsum(620 - 420 * u + 50 * np.sin(2 * np.pi * 18 * u)) / SR) + .5 * bp(noise(d), 700, 3000)), .02, .25)
def harp(ps, dt, d=1.6): return norm(seq(dt * len(ps) + d, *[(i * dt, HP(p, d), .8) for i, p in enumerate(ps)]))
@lru_cache(None)
def HP(p, d): return pluck('harp', p, d, .7)
@lru_cache(None)
def MB(p, d): return pluck('music_box', p, d, .7)
@lru_cache(None)
def note(inst, p, d, v, att): return S.note(inst, p, d, vel=v, attack=att)
brassy = lambda inst, ps, d, v=.8: sum_(*[note(inst, p, d, v, 0.) for p in ps])
def sum_(*xs): n = max(map(len, xs)); o = np.zeros(n); [o.__setitem__(slice(0, len(x)), o[:len(x)] + x) for x in xs]; return o
def tada(): return norm(seq(2., (0, brassy('trumpet_stac', ('F4', 'A4', 'C5'), .14), .8), (.17, brassy('trumpet', ('F4', 'A4', 'C5', 'F5'), .8), 1.), (.17, brassy('horn', ('F3', 'C4'), .8), .7), (.17, S.hit('tambourine', None, .7), .3)))
def sadbeep(): return norm(seq(1.1, *[(i * .2, note('trumpet_mute', p, .18 if i < 3 else .6, .6, 0.), 1.) for i, p in enumerate(['E4', 'Eb4', 'D4', 'C#4'])]))
def guitar(): return norm(np.tanh(6 * norm(seq(1.9, *[(t, sum_(*[pluck('acoustic_guitar', p, .5 if k < 3 else 1.4, .9) for p in ps]), 1.) for k, (t, ps) in enumerate([(0, ('D2', 'A2', 'D3')), (.22, ('F2', 'C3', 'F3')), (.44, ('G2', 'D3', 'G3')), (.8, ('D2', 'A2', 'D3'))])]))))
def drums(): return norm(seq(2.4, *[(i * .2, S.hit('bass_drum', None, .55 + .05 * (i % 4)), .9) for i in (0, 2, 3, 4, 6, 7)], *[(1.6 + i * .05, S.hit('snare', 'on', .25 + .05 * i), .5) for i in range(12)]))
def waltz(): return norm(seq(3.2, *[(i * .36, S.hit('snare', 'off', .1), .0) for i in range(1)], *[(i * .34, x, 1.) for i, x in enumerate([note('contrabass_pizz', 'F2', .4, .7, 0.)] + [brassy('violas_pizz', ('A3', 'C4'), .3, .5)] * 2 + [note('contrabass_pizz', 'C3', .4, .7, 0.)] + [brassy('violas_pizz', ('Bb3', 'E4'), .3, .5)] * 2)], *[(t, note('violins', p, d, .6, 0.), .55) for t, p, d in ((0, 'A4', .3), (.34, 'C5', .3), (.68, 'F5', .9), (1.7, 'E5', .3))]))
def funeral(): return norm(seq(3.6, *[(t, sum_(note('organ_soft', p, d, .7, 0.), note('organ_soft', mid(p) - 12, d, .7, 0.), note('tuba', mid(p) - 12, d, .5, 0.)), 1.) for t, p, d in ((0, 'D4', .55), (.62, 'D4', .38), (1.04, 'D4', .16), (1.24, 'D4', .6), (1.9, 'F4', .4), (2.34, 'E4', .3), (2.7, 'D4', .7))]))
def comedy(): return norm(seq(2.6, *[(i * .18, note('bassoon_stac', p, .14, .7, 0.), 1.) for i, p in enumerate(['D3', 'F3', 'A3', 'D4', 'C#4', 'A3', 'F3', 'D3', 'Bb2', 'D3', 'F3', 'Bb3', 'A3'])], *[(i * .36, note('tuba_stac', p, .2, .6, 0.), .7) for i, p in enumerate(['D2', 'A2', 'D2', 'A2', 'Bb1', 'F2', 'A1'])]))
def gong(v=.6, d=6.): return fade(S.hit('gong', None, v)[:int(d * SR)], .001, d * .6)
# ---------- the whistle ----------
W5 = ['A5', 'D6', 'C6', 'E6', 'F6']
def whistle(tr=0, n=5, gap=.42, last=.95, soft=1., bad=False, hold=None):
    d = gap * 4 + last + .3; f = np.zeros(int(d * SR)); a = np.zeros(len(f)); ps = [mid(p) + tr for p in W5][:n]
    if bad: ps[4] = mid('D#6') + tr
    for i, p in enumerate(ps):
        s, e = int(i * gap * SR), int((i * gap + (last if i == 4 else gap * .93)) * SR); tt = np.arange(e - s) / SR; g = hz(p) * (1 - .055 * np.exp(-tt / .028)) * (1 + .006 * np.sin(2 * np.pi * 5.6 * tt) * np.minimum(1, tt / .25)); g = g * (1 - .10 * np.minimum(1, tt / .5)) * (1 + .02 * np.sin(2 * np.pi * 11 * tt)) if bad and i == 4 else g
        f[s:e] = g; a[s:e] = np.minimum(1, tt / .035) * np.minimum(1, (len(tt) / SR - tt) / .07) * (1 if i == 4 else .85)
    f[f == 0] = 900; x = np.sin(2 * np.pi * np.cumsum(f) / SR); x = x + .05 * np.sin(4 * np.pi * np.cumsum(f) / SR); br = bp(noise(d), 900, 2600) * .10 + hp(noise(d), 3500) * .012; return lp((x + br) * a, 5200) * soft
def musicbox(d): d = max(d, .8); sp = .46; L = [(0, 'A4'), (1, 'D5'), (2, 'C5'), (3, 'E5'), (4, 'F5')]; ev = [(i * sp, MB(p, 2.), .9) for i, p in L if i * sp < d - .2]; lo = [(0, 'D3'), (2, 'F3'), (4, 'Bb3'), (5.5, 'A3')]; return fade(norm(seq(d + 1.2, *ev, *[(i * sp, MB(p, 2.), .5) for i, p in lo if i * sp < d - .2]), .9), .002, .9)
L = lambda f: (lambda d: f())                                # most sounds do not care how long the shot is
SND = dict(musicbox=(musicbox, .22), pluck=(L(lambda: norm(note('violas_pizz', ('D4', 'F4', 'A3', 'C4')[rng.integers(4)], .3, .7, 0.))), .34), heartbeat=(L(heart), .75), gong=(L(lambda: norm(gong())), .34), wind=(windy, .11), clocktick=(clockt, .13), card=(L(card), .30), scribble=(L(lambda: scratch(.34)), .22), pen=(L(lambda: scratch(.5) * np.linspace(1, .5, 24000)), .10), tick=(L(tick), .22), zap=(L(zap), .55), swell=(L(swell), .36), bigboom=(L(boom), .85), whoosh=(L(lambda: whoosh(.45)), .42), swish=(L(lambda: whoosh(.2)), .36), step=(L(shoe), .34), fire=(L(fireball), .42), hit=(L(punch), .55), fizz=(lambda d: fade(crackle(min(max(d, .4), 1.6), int(14 * min(max(d, .4), 1.6))), .01, .2), .22), ice=(L(ice), .36), paper=(L(page), .3), ding=(L(lambda: bell(hz('A6'), 1.1)), .17), poof=(L(poof), .36), gold=(L(gold), .24), crickets=(crickets, .035), drone=(shim, .26), bigstep=(L(bigstep), .62), blue=(L(blue), .46), pop=(L(pop), .36), steps=(steps, .26), stomp=(L(lambda: thump(1, 55)), .62), flip=(L(flipsnd), .36), cheer=(L(cheer), .36), yip=(L(yip), .22), thunder=(L(thunder), .78), thud=(L(lambda: thump(.9, 80)), .5), page=(L(page), .32), tada=(L(tada), .36), bite=(L(lambda: norm(seq(.3, (0, norm(bp(noise(.06), 700, 3800)) * env_exp(.06, .016), 1.), (.07, norm(bp(noise(.05), 900, 2600)) * env_exp(.05, .014), .6)))), .36), bighit=(L(lambda: punch(1.)), .85), charge=(lambda d: plasma(min(max(d, .9), 2.2), 62, 210), .42), boom=(L(lambda: boom(.35)), .6), squeak=(L(squeak), .14), creak=(L(creak), .36), shine=(L(shine), .17), drain=(L(drain), .25), stampede=(stampede, .32), slide=(L(slide), .3), rattle=(L(lambda: many(1.1, 24, lambda i: clack(1.1 + .5 * rng.random(), 1))), .26), yell=(L(yell), .17), poofs=(L(lambda: many(1.2, 12, lambda i: poof(), 1.)), .4), rush=(L(rush), .36), chatter=(crowd, .07), buzzer=(L(lambda: fade(norm(np.sign(tone(116, .55)) + np.sign(tone(123, .55))), .01, .04)), .16), flips=(L(flips), .32), crash=(L(crash), .55), crumble=(L(crumble), .5), drums=(L(drums), .62), drums2=(L(drums), .5), stoptime=(L(stoptime), .44), hollow=(L(hollow), .5), lightoff=(L(lambda: norm(seq(.9, (0, thump(1, 50), 1.), (0, snap(), .4), (.02, sweep(240, 60, .7) * env_exp(.7, .25), .35)))), .6), home=(L(home), .27), birds=(birds, .07), beep=(L(beep), .13), sadbeep=(L(sadbeep), .2), guitar=(L(guitar), .2), honk=(L(honk), .15), taps=(L(lambda: seq(1.3, *[(i * .1, tick(.8), 1.) for i in range(11)])), .18), debris=(L(lambda: many(1.1, 22, lambda i: clack(.4 + .8 * rng.random(), 1), 1.7)), .4), stamp=(L(lambda: norm(seq(.4, (0, thump(1, 75), 1.), (0, clack(.5), .5)))), .55), bonk=(L(lambda: norm(seq(.5, (0, S.hit('log_drum', None, .8), 1.), (0, thump(1, 110), .5)))), .46), runs=(runs, .32), patter=(L(lambda: seq(1., *[(i * .075, shoe(), .7) for i in range(12)])), .2), pant=(L(pant), .12), stompslow=(lambda d: seq(max(d, 1.), *[(i * .8, bigstep()[:int(.9 * SR)], 1.) for i in range(max(1, int((max(d, 1.) - .6) / .8) + 1))]), .5), choir=(lambda d: choir(min(max(d, 2.), 5.)), .2), storm=(lambda d: fade(norm(rain(max(d, 1.)) * .25 + norm(lp(brown(max(d, 1.)), 260))), .05, .6), .2), bell=(L(lambda: bell(hz('D4'), 3.)), .2), sizzle=(lambda d: fade(norm(hp(noise(min(max(d, .6), 1.6)), 3000)) * np.linspace(1, .2, int(round(min(max(d, .6), 1.6) * SR))), .02, .3), .09), laughs=(L(crowdlaugh), .26), cough=(L(lambda: norm(seq(.5, *[(t, fade(norm(bp(noise(.09), 500, 2400)) + .5 * vox(150, .09), .004, .04), 1.) for t in (0, .2)]))), .16), cane=(L(lambda: norm(seq(1.2, (0, tick(.5), 1.), (.55, tick(.5), 1.), (0, thump(.5, 120), .4), (.55, thump(.5, 120), .4)))), .4), dingbell=(L(lambda: norm(seq(1.7, *[(i * .16, bell(1560, 1.2), 1.) for i in range(3)]))), .22), comedy=(L(comedy), .32), clap=(L(lambda: norm(bp(noise(.06), 900, 3200)) * env_exp(.06, .01)), .34), clatter=(L(lambda: many(.9, 12, lambda i: clack(.9 + .8 * rng.random(), 1), 1.5)), .4), catch=(L(lambda: norm(seq(.3, (0, norm(bp(noise(.08), 500, 2600)) * env_exp(.08, .014), 1.), (0, thump(1, 95), .6)))), .52), laughW=(L(lambda: laugh(345, 7, .15)), .17), laughK=(L(lambda: laugh(440, 6, .14)), .14), maskhurt=(L(lambda: scream(1.2)), .22), reveal=(L(lambda: norm(seq(3.5, (0, swell(.5), .35), (.45, gong(.7, 3.), .7), (.45, boom(.6), .7), (.45, brassy('cellos', ('D2', 'A2', 'D3'), 1.8, .8), .7)))), .55), pat=(L(lambda: norm(seq(.9, (0, norm(lp(noise(.06), 1100)) * env_exp(.06, .012), 1.), (.02, bell(hz('F5'), .8), .12)))), .36), muffle=(L(mumble), .24), maskwake=(L(lambda: norm(seq(2., (0, many(.7, 11, lambda i: clack(1.3, 1)), .5), (.1, sweep(110, 420, 1.3, 1.5) * np.sin(np.pi * t_(1.3) / 1.3), .5), (.2, shim(1.7, False), .5)))), .32), rewind=(L(lambda: fade(norm(seq(1.1, *[(i * .09, sweep(700 + 130 * i, 1500 + 160 * i, .08), .7) for i in range(11)]) + .3 * hp(noise(1.1), 2500)), .01, .1)), .15), alarm=(L(lambda: seq(.9, *[(i * .15, beep(1500 if i % 2 else 1150, .14), 1.) for i in range(6)])), .07), crunch=(L(lambda: norm(seq(.7, (0, crash(), .7), (.05, many(.5, 18, lambda i: clack(.6 + rng.random(), 1)), .8)))), .42), flicker=(L(lambda: crackle(.9, 9)), .2), buzzlamp=(lambda d: fade(norm(np.sign(tone(100, min(max(d, .6), 2.))) * .3 + tone(200, min(max(d, .6), 2.))), .05, .2), .025), twang=(L(lambda: norm(seq(.9, *[(i * .07, tone(210 - 8 * i, .09) * env_exp(.09, .04), 1 - .08 * i) for i in range(10)]))), .24), doorslam=(L(lambda: norm(seq(1.4, (0, thump(1, 62), 1.), (0, clack(.35), .8), (.02, norm(lp(noise(.8), 500)) * env_exp(.8, .2), .5)))), .72), schoolbell=(L(lambda: fade(norm(seq(1.1, *[(i * .05, bell(1250, .3), 1.) for i in range(20)])), .01, .2)), .09), angel=(L(lambda: choir(2.1, ('F4', 'A4', 'C5', 'F5', 'A5'))), .2), laugh=(L(lambda: laugh(175, 6, .17)), .2), clink=(L(lambda: bell(2900, .4)), .1), growl=(L(growl), .22), murmur=(L(lambda: norm(seq(1.4, *[(rng.random() * .5, mumble(110 + 60 * rng.random(), 5), .5) for _ in range(7)]))), .2), scratch=(L(lambda: seq(.9, *[(i * .13, scratch(.09), 1.) for i in range(7)])), .09), rolls=(L(lambda: flips()), .2), rewinds=(L(lambda: seq(1.8, *[(i * .28, fade(sweep(600, 1500, .16), .01, .03), 1.) for i in range(6)])), .09), thuds=(L(lambda: many(1.6, 16, lambda i: thump(.8, 85), .8)), .5), crack=(L(lambda: many(.7, 9, lambda i: clack(1.7, 1), 2.)), .36), tweet=(L(lambda: birds(1.5)), .12), waltz=(L(waltz), .4), clockfast=(lambda d: seq(max(d, .8), *[(i * .11, tick(1. if i % 2 else .84), .8) for i in range(int(max(d, .8) / .11) - 1)]), .15), icecube=(L(lambda: norm(seq(.5, *[(t, fade(tone(f, .14) * env_exp(.14, .02), .001, .01), 1.) for t, f in ((0, 3300), (.09, 3900), (.16, 3500))]))), .14), funeral=(L(funeral), .32), giggle=(L(lambda: laugh(330, 6, .11)), .15), flick=(L(snap), .4), gasp=(L(gasp), .22), sob=(L(sob), .15), doorclose=(L(lambda: norm(seq(.5, (0, clack(.5), .8), (.01, thump(1, 85), .7)))), .36), deflate=(L(deflate), .17), rain=(lambda d: rain(max(d, 1.2)), .13), tear=(L(lambda: fade(norm(bp(noise(.8), 1500, 8000) * (rng.random(int(.8 * SR)) > .6)), .02, .2)), .24), lastcard=(L(lambda: norm(seq(3.2, (0, card(), .7), (.3, MB('F4', 2.5), .4), (.8, MB('D4', 2.5), .4)))), .36), drop=(L(lambda: norm(seq(2., (0, fade(sweep(900, 1700, .07), .002, .02), .8), (.02, bell(hz('D6'), 1.7), .2)))), .2), splash=(L(lambda: norm(bp(noise(.8), 500, 5000)) * np.minimum(1, t_(.8) / .02) * env_exp(.8, .18)), .36), fizzle=(L(lambda: plasma(1.3, 160, 50, False) * np.linspace(1, 0, int(1.3 * SR)) ** 1.5), .3), scream=(L(lambda: scream(1.7)), .36), carhum=(lambda d: fade(norm(lp(np.sign(tone(58, max(d, 1.))) + np.sign(tone(87, max(d, 1.))), 300)), .2, .3), .09), humming=(L(lambda: norm(seq(3., *[(i * .42, fade(vox(hz(p) * np.ones(1) if False else (lambda u, f=hz(p): f * (1 + .012 * np.sin(2 * np.pi * 2.4 * u))), .42 if i < 4 else 1., (420, 900), .04), .05, .12), 1.) for i, p in enumerate(['A3', 'D4', 'C4', 'E4', 'F4'])]))), .17), hugthump=(L(lambda: norm(seq(.5, (0, norm(lp(noise(.25), 700)) * env_exp(.25, .05), 1.), (0, thump(.6, 70), .6)))), .36),
    whistleW=(L(lambda: whistle()), .15), whistleH=(L(lambda: whistle(-5, soft=.95)), .15), whistleM=(L(lambda: whistle(-3, gap=.44)), .15), whistleBad=(L(lambda: whistle(4, bad=True, gap=.34)), .13), whistleGone=(L(lambda: whistle(0, 4)), .15))
# ---------- the score ----------
CH = {k: (mid(r), [mid(x) for x in t.split()]) for k, r, t in (('Dm', 'D2', 'D3 F3 A3'), ('Bb', 'Bb1', 'D3 F3 Bb3'), ('F', 'F2', 'C3 F3 A3'), ('C', 'C2', 'C3 E3 G3'), ('Gm', 'G1', 'D3 G3 Bb3'), ('A', 'A1', 'C#3 E3 A3'), ('Eb', 'Eb2', 'Eb3 G3 Bb3'))}
MAJ, MIN = ['F', 'Bb', 'F', 'C', 'Dm', 'Dm', 'Bb', 'C'], ['Dm', 'Bb', 'F', 'C', 'Dm', 'Dm', 'Gm', 'A']; TH = ['A4', 'D5', 'C5', 'E5', 'F5']
class Sec:
    def __init__(s, d, v): s.d, s.v, s.b = d, v, np.zeros((int((d + 3) * SR), 2), np.float32)
    def lv(s, t): a, b = s.v; return a + (b - a) * min(1, t / s.d)
    def n(s, t, inst, p, d, v=.6, pan=0., g=1., att=0.):
        if 0 <= t < s.d - .05: k = round(min(1, v * s.lv(t)) * 12) / 12; add(s.b, note(inst, mid(p), round(min(d, s.d - t + .3), 2), max(.15, k), att), t, g * (.35 + .65 * s.lv(t)), pan)
    def h(s, t, inst, var=None, v=.6, g=1., pan=0.):
        if 0 <= t < s.d - .05: add(s.b, S.hit(inst, var, v), t, g * (.35 + .65 * s.lv(t)), pan)
    def x(s, t, y, g=1., pan=0.):
        if 0 <= t < s.d - .05: add(s.b, y, t, g * (.35 + .65 * s.lv(t)), pan)
def bars(d, l): return range(int(np.ceil(d / l)))
def theme(s, t, b, inst, v=.55, o=0, pan=0., g=1., step=2., att=0., hold=4): [s.n(t + i * step * b, inst, mid(p) + o, (hold if i == 4 else step) * b * .97, v, pan, g, att) for i, p in enumerate(TH)]
def quirky(s, bpm=116):
    b = 60 / bpm; P = ['Dm', 'Bb', 'F', 'A']; M_ = [[(0, 'A4'), (1, 'D5'), (1.5, 'C5'), (2.5, 'E5'), (3, 'F5')], [(0, 'D5'), (.5, 'F5'), (1, 'D5'), (2, 'Bb4')], [(0, 'C5'), (1, 'A4'), (1.5, 'C5'), (2, 'F5'), (3, 'E5')], [(0, 'C#5'), (1, 'E5'), (2, 'A4'), (3, 'A4')]]
    for k in bars(s.d, 4 * b):
        r, tr = CH[P[k % 4]]; t = k * 4 * b
        for i in (0, 2): s.n(t + i * b, 'contrabass_pizz', r + (12 if i == 0 else 19), .4, .75, 0, .9)
        for i in (1, 3): [s.n(t + i * b, 'violas_pizz', p + 12, .25, .5, .3, .5) for p in tr[:2]]
        if k % 4 == 3: s.h(t + 3 * b, 'claves', None, .4, .2, -.3)
        inst, o, pan = [('clarinet_stac', 0, -.25), ('bassoon_stac', -12, .25), ('flute_stac', 12, -.1), ('clarinet_stac', 0, -.25)][(k // 2) % 4]; [s.n(t + q * b, inst, mid(p) + o, .2, .6, pan, .55) for q, p in M_[k % 4]]
        if k % 2: s.n(t + 3.5 * b, 'tuba_stac', r + 12, .2, .5, 0, .4)
def sneak(s, bpm=92):
    b = 60 / bpm; P = ['Dm', 'Dm', 'Eb', 'A']
    for k in bars(s.d, 4 * b):
        r, tr = CH[P[k % 4]]; t = k * 4 * b; [s.n(t + i * b, 'cellos_pizz', r + 12 + q, .4, .65, -.1, .9) for i, q in ((0, 0), (1.5, 7), (2, 6), (3, 3))]
        if k % 2: [s.n(t + (i * .5) * b, 'bassoon_stac', p, .16, .55, .3, .5) for i, p in enumerate(['D3', 'F3', 'E3', 'Eb3', 'D3'])]
        else: [s.n(t + (2 + i * .5) * b, 'violins_pizz', p, .2, .4, .3, .45) for i, p in enumerate(['A4', 'D5', 'C5', 'E5'])]
        [s.h(t + (i + .5) * b, 'claves', None, .2, .07, .4) for i in range(4)]
def fight(s, bpm=146, big=0):
    b = 60 / bpm; P = ['Dm', 'Dm', 'Bb', 'C', 'Dm', 'F', 'Gm', 'A']; O = [0, 12, 0, 15, 12, 0, 10, 12]
    for k in bars(s.d, 4 * b):
        r, tr = CH[P[k % 8]]; t = k * 4 * b
        for i in range(8): s.n(t + i * b / 2, 'cellos_spic', r + 12 + (O[i] if P[k % 8] == 'Dm' else (0, 12, 0, 7, 12, 0, 7, 12)[i]), .2, .7 if i % 4 == 0 else .55, -.25, .8); s.n(t + i * b / 2, 'violins_spic', tr[(i * 2) % 3] + 24, .2, .5, .3, .5)
        for i in (0, 1.5, 3): s.h(t + i * b, 'bass_drum', None, .75, .7)
        for i in (1, 3): s.h(t + i * b, 'snare', 'on', .5, .35)
        [s.n(t, 'horn', p, 1.4 * b, .8, -.2, .6) for p in (tr[0], tr[2])]; s.n(t, 'trombone', r + 12, 1.2 * b, .8, .2, .6)
        if k % 2: [s.n(t + (2.5 + .5 * i) * b, 'trombone_stac', r + 12, .2, .8, .2, .6) for i in range(3)]
        if big: s.h(t, 'timpani', 1, .9, .7); [s.n(t + i * b, 'trumpet_stac', mid(TH[(i + k * 4) % 5]), .25, .8, .1, .55) for i in range(4)]
        if k % 4 == 0: s.h(t, 'crash', None, .5, .28)
def chase(s, bpm=172):
    b = 60 / bpm; P = ['Dm', 'A', 'Dm', 'Gm', 'Dm', 'Bb', 'A', 'A']; R = ['D5', 'E5', 'F5', 'D5', 'A4', 'D5', 'F5', 'A5', 'G5', 'F5', 'E5', 'C#5', 'A4', 'C#5', 'E5', 'G5']
    for k in bars(s.d, 2 * b):
        r, tr = CH[P[(k // 2) % 8]]; t = k * 2 * b; s.n(t, 'tuba_stac', r + 12, .2, .7, 0, .8); s.n(t, 'contrabass_pizz', r + 12, .3, .7, 0, .8); [s.n(t + b, 'violas_pizz', p + 12, .2, .6, .3, .6) for p in tr[:2]]; s.h(t + b, 'snare', 'on', .25, .18)
        for i in range(4): s.n(t + i * b / 2, 'violins_pizz', R[(k * 4 + i) % 16], .15, .6, -.3, .6); s.n(t + i * b / 2, 'flute_stac', mid(R[(k * 4 + i) % 16]) + 12, .12, .45, -.1, .3) if (k // 4) % 2 else None
        if k % 4 == 3: s.h(t + b, 'claves', None, .6, .25)
def threat(s, bpm=58):
    b = 60 / bpm
    for k in bars(s.d, 8 * b):
        t = k * 8 * b; lo = ['D2', 'C#2', 'D2', 'Eb2'][k % 4]
        for i, (inst, p, v, pan) in enumerate((('contrabass', lo, .6, 0), ('cellos', lo, .55, -.2), ('cellos', mid(lo) + 7 if k % 2 == 0 else mid(lo) + 6, .4, .2), ('violins_trem', ['A4', 'Bb4', 'G#4', 'Bb4'][k % 4], .32, .35), ('violins_trem', ['F5', 'E5', 'F5', 'Eb5'][k % 4], .25, .4))): s.n(t, inst, p, 8 * b, v, pan, .75, .9)
        for i in range(8): s.h(t + i * b, 'timpani', 1, .32, .5); s.h(t + (i + .28) * b, 'timpani', 1, .2, .4)
        s.n(t + 5 * b, 'trombone', mid(lo) + 12, 2.6 * b, .45, .2, .5, .7); s.n(t + 2 * b, 'clarinet', 'A3', 1.5 * b, .3, -.3, .3, .3)
def mystery(s, bpm=76):
    b = 60 / bpm; P = ['Dm', 'Bb', 'Gm', 'A']
    for k in bars(s.d, 4 * b):
        r, tr = CH[P[k % 4]]; t = k * 4 * b; [s.x(t + i * b / 2, HP(p, 1.4), .5, -.3) for i, p in enumerate([tr[0], tr[1], tr[2], tr[0] + 12, tr[1] + 12, tr[0] + 12, tr[2], tr[1]])]; [s.n(t, 'violas', p + 12, 4 * b, .32, .2, .5, .6) for p in tr[:2]]; s.n(t, 'contrabass_pizz', r + 12, .6, .5, 0, .8)
        if k % 2: s.x(t + 2 * b, MB(mid(TH[(k // 2 * 2) % 5]) + 12, 1.5), .35, .35); s.x(t + 3 * b, MB(mid(TH[(k // 2 * 2 + 1) % 5]) + 12, 1.5), .3, .35)
def sad(s, bpm=64, solo='violin', P=MIN):
    b = 60 / bpm
    for k in bars(s.d, 2 * b):
        r, tr = CH[P[k % 8]]; t = k * 2 * b; s.n(t, 'upright', r + 12, 1.9 * b, .45, -.1, 1.); [s.n(t + (i + 1) * b / 2, 'upright', p + 12, 1.2 * b, .34, .1, .8) for i, p in enumerate(tr)]
        [s.n(t, 'cellos', p, 2 * b, .34, -.2, .55, .5) for p in (r + 12, tr[2])]
    for k in bars(s.d, 16 * b): theme(s, k * 16 * b + (0 if s.d < 14 else 0), b, solo if k % 2 == 0 else 'oboe', .5, 0, .2, .5, 2., .12)
def warm(s, bpm=84): wren(s, bpm, 'flute')
def wren(s, bpm=76, solo='clarinet', P=MAJ):
    b = 60 / bpm
    for k in bars(s.d, 2 * b):
        r, tr = CH[P[k % 8]]; t = k * 2 * b; [s.x(t + i * b / 2, HP(p + 12, 1.4), .42, -.3) for i, p in enumerate([tr[0], tr[1], tr[2], tr[1]])]; [s.n(t, 'violas' if i else 'cellos', p, 2 * b, .36, .2 * (i - 1), .55, .45) for i, p in enumerate([r + 12, tr[0] + 12, tr[2] + 12])]
    for k in bars(s.d, 16 * b): [s.x(k * 16 * b + i * 2 * b, MB(mid(p) + 12, 2.2), .5, .3) for i, p in enumerate(TH)]; theme(s, k * 16 * b, b, solo, .45, 0, .1, .5, 2., .1)
def resolve(s, bpm=104):
    b = 60 / bpm; P = ['Dm', 'Bb', 'F', 'C']
    for k in bars(s.d, 4 * b):
        r, tr = CH[P[k % 4]]; t = k * 4 * b; [s.n(t + i * b / 2, 'cellos_spic', (r + 12, tr[2], tr[0] + 12, tr[2])[i % 4], .2, .5 + .1 * (i % 4 == 0), -.2, .8) for i in range(8)]; [s.n(t, 'violas', p + 12, 4 * b, .4, .2, .5, .4) for p in tr[1:]]; s.h(t, 'timpani', 1, .5, .5); s.n(t, 'contrabass', r + 12, 4 * b, .5, 0, .6, .2)
    for k in bars(s.d, 16 * b): theme(s, k * 16 * b, b, 'horn', .65, -12, -.2, .8, 2.); theme(s, k * 16 * b, b, 'violins', .5, 0, .3, .45, 2., .1)
def hero(s, bpm=126):
    b = 60 / bpm
    for k in bars(s.d, 2 * b):
        r, tr = CH[MAJ[k % 8]]; t = k * 2 * b; [s.n(t + i * b / 2, 'violins_spic', tr[i % 3] + 24, .2, .55, .3, .5) for i in range(4)]; [s.n(t + i * b / 2, 'cellos_spic', r + 12 + (0, 12)[i % 2], .2, .65, -.25, .8) for i in range(4)]; [s.n(t, 'horn', p, 1.9 * b, .7, -.2, .5) for p in tr[:2]]; s.h(t, 'bass_drum', None, .7, .6); s.h(t + b, 'snare', 'on', .5, .3); s.n(t, 'tuba', r + 12, 1.6 * b, .6, 0, .6)
    for k in bars(s.d, 16 * b): theme(s, k * 16 * b, b, 'trumpet', .8, 0, .1, .7, 2.); theme(s, k * 16 * b, b, 'trombone', .75, -12, .2, .6, 2.); s.h(k * 16 * b, 'crash', None, .6, .35)
def walk(s, bpm=84):                                     # one layer joins every few bars
    b = 60 / bpm; P = ['Dm', 'Bb', 'F', 'C', 'Dm', 'Bb', 'Gm', 'A']
    for k in bars(s.d, 4 * b):
        r, tr = CH[P[k % 8]]; t = k * 4 * b; u = t / s.d; [s.h(t + i * b, 'bass_drum', None, .7 if i % 2 == 0 else .45, .75) for i in range(4)]; [s.n(t + i * b / 2, 'cellos_spic', r + 12 + (0, 0, 12, 0, 7, 0, 12, 7)[i], .25, .6, -.2, .8) for i in range(8)]; s.n(t, 'contrabass', r + 12, 4 * b, .6, 0, .7, .2)
        if u > .18: [s.n(t, 'violas', p + 12, 4 * b, .5, .15, .6, .3) for p in tr]
        if u > .36: [s.n(t + i * b / 2, 'violins_spic', tr[(i * 2) % 3] + 24, .2, .5, .35, .5) for i in range(8)]; s.h(t, 'timpani', 1, .8, .7)
        if u > .55: [s.n(t, 'horn', p, 3.8 * b, .75, -.25, .6) for p in tr[:2]]; s.n(t, 'trombone', r + 12, 3.8 * b, .75, .2, .6)
    for k in bars(s.d, 16 * b): theme(s, k * 16 * b, b, 'horn' if k else 'clarinet', .65, -12 if k else 0, 0, .8, 2.); theme(s, k * 16 * b, b, 'violins', .7, 12, .3, .6, 2., .1) if k > 1 else None
def homes(s, bpm=92):
    b = 60 / bpm
    for k in bars(s.d, 2 * b):
        r, tr = CH[MAJ[k % 8]]; t = k * 2 * b; [s.x(t + i * b / 4, HP([tr[0], tr[1], tr[2], tr[0] + 12, tr[1] + 12, tr[2] + 12, tr[1] + 12, tr[0] + 12][i] + 12, 1.2), .4, -.35) for i in range(8)]; [s.n(t, i_, p, 2 * b, .6, pn, .6, .2) for i_, p, pn in (('contrabass', r + 12, 0), ('cellos', r + 24, -.2), ('violas', tr[1] + 12, .1), ('violins', tr[2] + 12, .3), ('horn', tr[0], -.2), ('horn', tr[2], -.25))]; s.h(t, 'timpani', 1, .55, .5) if k % 2 == 0 else None
    for k in bars(s.d, 16 * b): theme(s, k * 16 * b, b, 'violins', .8, 12, .25, .7, 2., .06); theme(s, k * 16 * b, b, 'horn', .75, 0, -.2, .7, 2.); [s.x(k * 16 * b + i * 2 * b, bell(hz(mid(p) + 24), 1.8), .12, .4) for i, p in enumerate(TH)]; s.h(k * 16 * b, 'crash', None, .5, .3)
def plea(s, bpm=62):
    b = 60 / bpm; P = ['Dm', 'Bb', 'Gm', 'A']
    for k in bars(s.d, 2 * b): r, tr = CH[P[k % 4]]; t = k * 2 * b; [s.n(t, i_, p, 2 * b, .6, pn, .7, .2) for i_, p, pn in (('contrabass', r + 12, 0), ('cellos', r + 24, -.2), ('violas', tr[1] + 12, .1), ('violins_trem', tr[2] + 24, .3), ('violins_trem', tr[0] + 24, .35))]; [s.h(t + i * b / 4, 'timpani', 1, .2 + .3 * t / s.d, .5) for i in range(8)]
    for k in bars(s.d, 10 * b): theme(s, k * 10 * b, b, 'violin', .85, 12, 0, .8, 1., .05, 4)
def dark(s, bpm=70):
    b = 60 / bpm
    for k in bars(s.d, 4 * b): r, tr = CH[['Dm', 'Eb'][k % 2]]; t = k * 4 * b; [s.n(t, i_, p, 4 * b, .7, pn, .7, .3) for i_, p, pn in (('trombone', r + 12, .2), ('tuba', r + 12, 0), ('cellos', r + 12, -.2), ('horn', tr[1], -.2), ('violins_trem', tr[2] + 24, .3))]; s.h(t, 'bass_drum', None, .9, .8); s.h(t, 'gong', None, .4, .3)
def pad(s, P=('F', 'Dm', 'Bb', 'C')):
    for k in bars(s.d, 3.): r, tr = CH[P[k % len(P)]]; [s.n(k * 3., i_, p, 3.1, .35, pn, .6, .8) for i_, p, pn in (('cellos', r + 12, -.2), ('violas', tr[1] + 12, .1), ('violins', tr[2] + 12, .25))]
# start shot[+s], end shot[+s] (not included), mood, loudness from-to, g, how it ends (x = dead stop)
SCORE = [l.split() for l in """a1 a3+.42 threat .7 1 1 x|a5 a7 fight .7 1 .9|a7 b1 mystery .7 .6 .9|b2 b10 quirky .7 .8 1|b10 b11 sneak .7 .6 1 x|b12 c1 quirky .6 .8 .95|c1 c5 wren .5 .85 1|c5 c8 mystery .6 .7 1|c8 c12 threat .4 .6 .8|c15 c17 sad .4 .5 .8
d1 d4 quirky .7 .8 1|d4 d5+.15 threat .7 1 1 x|d9+l1 d11 chase .7 .8 .95 x|d15 d17 mystery .5 .6 .9|d17 d21 threat .6 .8 1|d21 e1 resolve .5 .95 1|e1 e8 sneak .7 .8 1 x|e9 e12 quirky .6 .7 .9 x|e13 f1 sneak .6 .6 .9
f1 f4 fight .6 .8 .8|f4+.6 f7 fight .8 .9 .9|f8 f9 chase .8 1 1 x|f14 f15 hero .8 1 1 x|f17 f18 hero 1 .9 .9|f18 f19 sneak .7 .7 1|f19 f22 warm .6 .7 .9 x|f23 f25 sad .5 .6 .9|f26 g1 mystery .5 .5 .9|g2 g10 threat .6 1 1.1|h1 h3 fight .6 .8 .8|h4 h7 sneak .7 .7 .95|h7 h9 fight .8 .9 .9 x|h10 h12 sneak .7 .8 .95|h12 h13+.12 chase .9 1 1 x|h19 h21 sneak .7 .8 .95 x|h23 h24 hero 1 .9 .9|h24 h25 quirky .6 .7 .9|h25 h26 mystery .5 .5 .9 x|h28 h29 mystery .6 .6 .9 x|h30 i1 mystery .5 .7 .95
i1 i4 mystery .6 .7 .95 x|i5 i10 sad .5 .7 1|i10 j1 resolve .5 .95 1|j1 j2 fight .6 .8 .8|j2 j5 sneak .7 .7 .9|j6 j9 chase .8 .95 1|j9 j11 sneak .7 .5 .9|j13 j14 chase .9 1 1 x|j16 j17 sneak .7 .8 .95|j17 j20 hero .6 1 .95|j20 j21 hero 1 .9 .95 x|j22 k1 sad .45 .6 .9|k1 k5 sad .4 .5 .85|k5 l1 wren .45 .6 .9
l1 l2 fight .7 .9 .85|l3 l8 sad .45 .6 .9|l9+1.9 l19 threat .6 1 1.15|l20 l23+.16 fight .9 1 1.05 x|l25 l29 plea .5 1 1.1 x|l30 l32 dark .7 1 1.1 x
m1+1 m4 threat .5 .5 .9|m4 m11 sad .4 .55 .9 x|m13 m16 wren .35 .5 .85|m16 m18 mystery .5 .7 .95 x|m21 m24+.4 threat .6 1 1 x|n1 n4 resolve .5 .9 1|n4 n9 quirky .6 .75 .95|n9 n12 warm .4 .5 .85 x|n15+1 n18 pad .5 .5 .9|n21 o1 resolve .5 .9 .95|o1 o2 threat .5 .6 .9|o3 o9 walk .6 .95 1.1|o11 o13 walk .9 1 1.15 x|o14 o16 wren .5 .6 .95|o19 o21 pad .3 .4 .8|o22+.9 o23 wren .5 .8 .95 x|o24 o26 dark .8 1 1.1 x
o27+.12 p6 homes .9 1 1.2|p6 p12 homes .6 .75 1|p13 p15 pad .35 .45 .9|p15 p16 pad .4 .4 .9|p17 q1 homes .6 .7 1|q1 q5+l1 quirky .7 .8 1|q6 q11+l1 threat .5 1 1.1 x|q12 q18+1.9 threat .7 1 1.15 x|q19+.3 q19+18 wren .6 .5 1""".replace('\n', '|').split('|')]
MOOD = dict(quirky=quirky, sneak=sneak, fight=fight, chase=chase, threat=threat, mystery=mystery, sad=sad, warm=warm, wren=wren, resolve=resolve, hero=hero, walk=walk, homes=homes, plea=plea, dark=dark, pad=pad)
def at_(a):
    p = a.split('+'); s = SH[p[0]]; return s['t'] + sum(BT[p[0]][int(x[1:])] if x[0] == 'l' else float(x) for x in p[1:])
def cues():
    out = []
    for f in 'abcd':
        key = None
        for l in open(f'{HERE}/acts/{f}.js'):
            m = re.match(r'  (\w+): T =>', l); key = m[1] if m else key
            if '// ~' not in l or not key: continue
            s = SH[key]
            for c in l.split('// ~')[1].split(): n, r = c.split('@'); q, g = (r.split('*') + ['1'])[:2]; t = sum(BT[key][int(x[1:])] if x[0] == 'l' else float(x) for x in q.split('+')); out.append((s['t'] + t, n, float(g), s['t'] + s['d'], key))
            key = None
    return sorted(out)
CROWD = [('f1', 'f9', 1.), ('f14', 'f15', .9), ('f16', 'f18', 1.), ('h1', 'h14', .8), ('h19', 'h24', .9), ('j1', 'j11', 1.), ('j17', 'j18', .8), ('j19', 'j21', 1.), ('l1', 'l8', .8)]
def level(x, target): m = np.abs(x).max(1) > .012; return x * (target / (np.sqrt(np.mean(x[m] ** 2)) + 1e-9)) if m.any() else x
def chapter(c):
    global rng; rng = np.random.default_rng(100 + c); starts = [at_(x[0]) for x in SCORE]; ss = [s for s in TL['shots'] if s['ch'] == c]; T0, T1 = ss[0]['t'], ss[-1]['t'] + ss[-1]['d']; N = int(round((T1 - T0 + TAIL) * SR)); fx, mus, vo = (np.zeros((N, 2), np.float32) for _ in range(3)); dead = np.ones(N, np.float32); missing = []
    for t, n, g, e, key in cues():
        if not T0 <= t < T1: continue
        i = int((t - T0) * SR); j = int((min([e] + [q for q in starts if t + .05 < q < e]) - T0) * SR)   # a stop lasts to the end of its shot, or until the next piece of music
        if n in ('hush', 'stoptime', 'blue', 'cut'):
            k = int((.25 if n == 'hush' else .03) * SR); w_ = dead[i:j].copy(); r = np.minimum(1, np.arange(len(w_)) / k); dead[i:j] = np.minimum(w_, 1 - r)
            q = int(.03 * SR if n in ('cut', 'blue') else .3 * SR); z = fx[i:]; z[:q] *= np.linspace(1, 0 if n in ('cut', 'blue') else .35, min(q, len(z)))[:, None]; z[q:] *= 0 if n in ('cut', 'blue') else .35
        if n in ('hush', 'cut'): continue
        if n not in SND: missing.append(n); continue
        f, g0 = SND[n]; x = np.asarray(f(round(e - t, 3)), np.float32); bed = n in ('musicbox', 'wind', 'crickets', 'drone', 'chatter', 'birds', 'storm', 'clocktick', 'rain', 'carhum'); add(fx, x, t - T0, g * g0, 0. if bed or n in ('bigboom', 'bighit', 'blue') else float(rng.uniform(-.22, .22)))
    for a, b, v in CROWD:
        x0, x1 = at_(a), at_(b)
        if T0 <= x0 < T1: y = crowd(x1 - x0); add(fx, y, x0 - T0, .05 * v, -.3); add(fx, np.roll(y, 9000), x0 - T0, .05 * v, .3)
    for a, b, mood, v0, v1, g, *x in SCORE:
        t0, t1 = at_(a), min(at_(b) if b != 'q19+18' else TL['dur'] - .6, TL['dur'])
        if not T0 - 1e-6 <= t0 < T1: continue
        s = Sec(t1 - t0, (float(v0), float(v1))); MOOD[mood](s); k = int((t1 - t0) * SR); b_ = level(s.b, .1 * float(g)); q = int((.03 if x else 1.3) * SR); b_[k:k + q] *= np.linspace(1, 0, len(b_[k:k + q]))[:, None]; b_[k + q:] = 0; i = int((t0 - T0) * SR); b_ = b_[:N - i]; mus[i:i + len(b_)] += b_ * np.minimum(1, np.arange(len(b_)) / 240)[:, None] * (.45 + .55 * np.linspace(float(v0), float(v1), max(k, 1))[np.minimum(np.arange(len(b_)), max(k, 1) - 1)])[:, None].astype(np.float32)
    mus *= dead[:, None]; mus = S.room(mus, size=.5, mix=.18)[:N]; fx = S.room(fx, size=.5, mix=.13)[:N]
    for s in ss:
        for l in s['L']:
            if 'id' not in l: continue
            n_ = NARR.get(l['id']); l = {**l, 't': n_['t'], 'd': n_['d']} if n_ else l; p = f"{HERE}/voice/narrator/{l['id']}.flac" if n_ else f"{HERE}/voice/{l['id']}.wav"; x, sr = sf.read(p if os.path.exists(p) else f"{HERE}/voice/flac/{l['id']}.flac", dtype='float32'); x = soxr.resample(x, sr, SR); x = hp(x, 85); x = compress(norm(x, .9), .16, 3.); x = x + bp(x, 2500, 6500) * .22; m = np.abs(x) > .03; x = x * (.14 / (np.sqrt(np.mean(x[m] ** 2)) + 1e-9)) * (n_['g'] if n_ else 1); y = np.stack([x, x], 1).astype(np.float32); w = {'HEAD': .30, 'N': .05}.get(l['who'], .10)
            y = np.pad(y, ((0, int(.8 * SR)), (0, 0))); y = y + S.room(y, size=.35 if l['who'] == 'HEAD' else .16, mix=1.)[:len(y)] * w; pan = {'KADE': .18, 'MIRA': .15, 'BIX': .15, 'GOR': .15, 'PELL': .25, 'PELL2': -.25}.get(l['who'], 0); y *= np.array([1 - max(0, pan), 1 + min(0, pan)], np.float32); i = int((s['t'] + l['t'] - T0) * SR); y = y[:N - i]; vo[i:i + len(y)] += y
    duck = uniform_filter1d(uniform_filter1d((np.abs(vo[:, 0]) + np.abs(vo[:, 1]) > .03).astype(np.float32), int(.3 * SR)).clip(0, .35) / .35, int(.16 * SR))[:, None]; env = np.sqrt(uniform_filter1d((mus ** 2).mean(1), int(.5 * SR)) + 1e-9)[:, None]; low = np.minimum(.5, .14 * 10 ** (-12 / 20) / env); np.save(f'{HERE}/out/_c{c}.npy', np.stack([vo, fx * (1 - .42 * duck), mus * (1 - duck + duck * low)]).astype(np.float32)); return c, T0, T1, sorted(set(missing))
def lufs(x, f='/dev/shm/_l.wav'):
    sf.write(f, x, SR, subtype='FLOAT'); r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary:')[1]; os.remove(f); return float(re.search(r'I:\s+(-?[\d.]+)', r)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', r)[1]), float(re.search(r'LRA:\s+(-?[\d.]+)', r)[1])
def master(x, f):
    c = .8
    for _ in range(5):
        i, p, r = lufs(x); x = x * 10 ** ((-14 - i) / 20)
        up = [soxr.resample(x[:, k], SR, 2 * SR) for k in (0, 1)]; x = np.stack([soxr.resample(limit(u, c), 2 * SR, SR) for u in up], 1).astype(np.float32); i, p, r = lufs(x)
        if p <= -1 and abs(i + 14) < .25: break
        if p > -1: c *= 10 ** ((-1.15 - p) / 20)
    sf.write(f, x, SR, subtype='PCM_16'); print(os.path.basename(f), f'{len(x) / SR:.2f} s  {i} LUFS  peak {p} dB  range {r}')
if __name__ == '__main__':
    os.makedirs(f'{HERE}/out', exist_ok=True); a = sys.argv[1:]
    if a and a[0] == 'chapter': print(*chapter(int(a[1]))); sys.exit()
    if a and a[0] == 'teaser':
        mix = np.load(f'{HERE}/out/_mix.npy', mmap_mode='r'); t0, t1 = SH[a[1]]['t'], SH[a[2]]['t'] + SH[a[2]]['d']; p = np.array(mix[int(t0 * SR):int(t1 * SR)]); CARD = 2.6; c = np.zeros((int(CARD * SR), 2), np.float32); add(c, boom(), 0, .35); add(c, norm(gong()), 0, .16); add(c, whistle(), .25, .07); c *= np.minimum(1, np.arange(len(c))[::-1] / (.5 * SR))[:, None]; n = 480; p[:n] *= np.linspace(0, 1, n)[:, None]; p[-n:] *= np.linspace(1, 0, n)[:, None]; master(np.concatenate([p, c]).astype(np.float32), f'{HERE}/out/mix_teaser.wav'); sys.exit()
    N = int(round(TL['dur'] * SR)); out = np.zeros((3, N + int(TAIL * SR) + 10, 2), np.float32)
    for c in range(1, 18): x = np.load(f'{HERE}/out/_c{c}.npy'); i = int(round(next(s['t'] for s in TL['shots'] if s['ch'] == c) * SR)); out[:, i:i + x.shape[1]] += x
    out = out[:, :N]; on = np.abs(out[0][:, 0]) > .02; rms = lambda x, m: np.sqrt(np.mean(x[m] ** 2)); q = ~uniform_filter1d(on.astype(np.float32), SR).astype(bool)
    db = lambda a, b: round(20 * np.log10(a / b), 1); print('while speaking: voice over music', db(rms(out[0][:, 0], on), rms(out[2][:, 0], on)), 'dB, voice over effects', db(rms(out[0][:, 0], on), rms(out[1][:, 0], on)), 'dB')
    mix = out.sum(0); np.save(f'{HERE}/out/_mix.npy', mix); master(mix, f'{HERE}/out/mix.wav')
