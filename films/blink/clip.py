"""Sound for the opening 30 seconds: Mike, effects, music.  LIB=… python clip.py  -> out/clip.wav"""
import mix as M; from mix import *
DUR = 30.; N = int(DUR * SR); T = lambda i, x=0: SH[i]['t'] + x; B = lambda i, k: SH[i]['t'] + BT[i][k]
fx, mus, vo = (np.zeros((N + SR * 3, 2), np.float32) for _ in range(3))
def F(x, t, g=1., pan=0.): add(fx, np.asarray(x, np.float32), t, g, pan)
# ---------- effects of this film ----------
def whoosh(d=.5, f0=300, f1=3200, pk=.6): tt = t_(d); e = np.exp(-((tt / d - pk) / .2) ** 2); return fade(norm(bp(noise(d), f0, f1) * e), .02, .05)
def creak(d=.9): tt = t_(d); f = 90 + 60 * np.sin(2 * np.pi * 1.1 * tt) + 30 * tt / d; x = np.sin(2 * np.pi * np.cumsum(f) / SR); return fade(norm(bp(np.sign(x) * (rng.random(len(tt)) > .2), 350, 1700)), .1, .2)
def engine(d): tt = t_(d); f = 46 + 34 * (tt / d) ** 1.4; ph = 2 * np.pi * np.cumsum(f) / SR; return norm(sum(np.sin(ph * k + k) / k for k in range(1, 12)) + lp(noise(d), 260) * .7) * (.12 + .88 * (tt / d) ** 2)
def horn(d): tt = t_(d); v = 1 - .05 * tt / d; return fade(norm(sum(np.tanh(2.5 * np.sin(2 * np.pi * f * v * tt)) for f in (233, 294, 370))), .02, .04) * (.35 + .65 * tt / d)
def ting(p): return norm(seq(1.2, (0, bell(hz(p), 1.1), 1.), (0, tick(1.7), .25)))
def eyelid(): d = .3; return norm(seq(d, (0, norm(lp(noise(.2), 420)) * env_exp(.2, .05), 1.), (.02, norm(bp(noise(.16), 900, 2600)) * env_exp(.16, .03), .28), (0, tone(70, .25) * env_exp(.25, .07), .9)))
def rewind(d): tt = t_(d); f = 900 + 2600 * (tt / d) ** 1.5 + 260 * np.sin(2 * np.pi * 17 * tt); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 23 * tt))); return fade(norm(x * .6 + bp(noise(d), 1800, 7000) * .5), .04, .06)
def bonk(): d = .5; return norm(seq(d, (0, punch(.3), .8), (0, sweep(520, 210, .22, .6) * env_exp(.22, .07), .8), (.0, norm(bp(noise(.06), 700, 2600)) * env_exp(.06, .012), .6)))
def dropf(): d = .16; return norm(sweep(900, 2100, d, .7) * env_exp(d, .035))
def still(d): d_ = max(d, 1.); return shim(d_, False) * .5 + shim(d_) * .6
# 1 the eye
F(boom(.7), .02, .5); F(eyelid(), .0, .4); F(whoosh(.35, 500, 5000), 0, .2); F(still(1.5), 0, .18)
# 2 the stopped street: a held breath, his heart, his shoes dragging
F(still(3.8), T('a2'), .2); F(whoosh(.5, 120, 1400), T('a2') - .18, .28)
for k in range(5): F(scratch(.3), T('a2', .05 + .7 * k - .0), .1, .2); F(shoe(), T('a2', .32 + .7 * k), .12, .2)
for k in range(5): F(heart(), T('a2', .25 + .72 * k), .34 + .06 * k)
F(creak(.8), T('a2', 2.3), .08, .1)
# 3 how he got here: everything at once, and then nothing at all
d3 = 1.1; t3 = T('a3'); F(rain(d3 + .05), t3, .34); F(engine(d3), t3, .55); F(horn(.72), t3 + .36, .24); F(many(.84, 9, lambda i: shoe(), 1.) * 0, t3); [F(shoe(), t3 + .02 + .115 * k, .34, -.3 + .06 * k) for k in range(7)]; F(slide()[:int(.3 * SR)] * np.linspace(1, 0, int(.3 * SR)), t3 + .8, .4); F(swell(.9), t3 + .2, .35)
i, j = int((t3 + d3) * SR), int((t3 + d3 + .02) * SR); fx[i:j] *= np.linspace(1, 0, j - i)[:, None]; fx[j:] = 0
F(stoptime(), t3 + d3 - .02, .85); F(boom(.5), t3 + d3, .45); F(still(6.5), t3 + d3 + .2, .17)
# 4 a walk through it
t4 = T('a4'); [F(shoe(), t4 + .17 + .33 * k, .17, -.1) for k in range(5)]; [F(dropf(), t4 + .12 + .2 * k, .09, .1) for k in range(7)]; [F(ting(p), t4 + .16 + .2 * k, .028, .25) for k, p in enumerate(['D6', 'F6', 'A6', 'C7', 'A6', 'D7'])]
F(whoosh(.7, 200, 2400), B('a4', 1) - .2, .24); F(whoosh(.25, 900, 5000), B('a4', 2) - .1, .16); F(ting('A6'), B('a4', 2) + .14, .22, .2); F(dropf(), B('a4', 2) + .16, .3, .2); F(many(.5, 7, lambda i: dropf()), B('a4', 2) + .4, .12, .4)
F(whoosh(.3, 300, 2600), B('a4', 3) - .12, .2); F(squeak(), B('a4', 3) + .2, .13, .3); F(creak(.5), B('a4', 3) + .22, .09, .4)
F(whoosh(.25, 900, 5000), B('a4', 4) - .1, .13); F(squeak(), B('a4', 4) + .3, .24, .3); F(whoosh(.32, 600, 4200, .4), B('a4', 4) + .32, .24, .35)
# 5 the catch; 6 his eyes
F(card(), T('a5', .12), .06); F(creak(.9), T('a5', 2.2), .11); F(boom(.25), B('a5', 1) - .1, .35); F(swell(.55), B('a5', 1) + .9, .2); F(still(4.4), T('a6') - .5, .2)
for k, x in enumerate([1.85, 2.5, 3.1, 3.66, 4.2, 4.72, 5.22, 5.7, 6.16, 6.6, 7.02]): F(heart(), T('a5', x), .36 + .03 * k)
F(creak(1.1), B('a6', 1) + .2, .13); F(dropf(), T('a6', 2.9), .22); F(boom(.25), B('a6', 1) - .1, .34)
# 7 the man; 8 the blinks
F(still(5.3), T('a7'), .22); F(whoosh(.5, 150, 2600), B('a7', 1) - .28, .46); F(boom(.6), B('a7', 1) + .16, .5); F(hollow(), B('a7', 1) + .2, .3)
F(eyelid(), T('a8', .36), .7); F(boom(.5), T('a8', .52), .6); F(eyelid(), T('a8', 1.28), .8); F(boom(1.), T('a8', 1.46), .8); F(hollow(), T('a8', 1.46), .42); F(gasp(), T('a8', 1.62), .2, -.2); [F(many(1.4, 40, lambda i: clack(3., 1) * .5, 1.), T('a8', 1.6), .05, .3)]
i = int((T('a9') - .03) * SR); j = int(T('a9') * SR); fx[i:j] *= np.linspace(1, 0, j - i)[:, None]; fx[j:] = 0
# 9 back; 10 Bolt
q9 = T('a9') + .55; d9 = SH['b1']['t'] - T('a9') - .55; F(norm(seq(.34, (0, scratch(.16), 1.), (.14, scratch(.18)[::-1], .8))), T('a9', .0), .34); F(rewind(d9), q9, .17); F(whoosh(.3, 400, 5000), T('b1') - .2, .3)
t10 = T('b1'); F(birds(2.6), t10, .05, -.4); [F(shoe(), t10 + .08 + .3 * k, .2, -.2 + .05 * k) for k in range(4)]; F(ting('F6'), t10 + 1.48, .16, .3); F(punch(), t10 + 1.45, .12); F(whoosh(.35, 500, 4000, .8), t10 + 1.84, .3, -.4); F(bonk(), t10 + 2.15, .75)
# ---------- music ----------
def tick_tock(s, bpm=116, rise=1):
    b = 60 / bpm; lo = ['D2', 'D2', 'Eb2', 'C#2']
    for k in bars(s.d, b / 2):
        t = k * b / 2; s.h(t, 'claves', None, .34 if k % 2 == 0 else .2, .16, .25 if k % 2 else -.25); s.n(t, 'cellos_spic', mid(lo[(k // 8) % 4]) + (12 if k % 4 in (0, 3) else 0), .16, .68 if k % 4 == 0 else .5, -.2, .85)
        if k % 8 == 0: s.h(t, 'bass_drum', None, .7, .6); [s.n(t, 'violins_trem', p, 4 * b, .34, .3, .5, .4) for p in (['A4', 'D5'], ['Bb4', 'Eb5'], ['B4', 'F5'], ['C#5', 'G5'])[(k // 8) % 4]]; s.n(t, 'contrabass', lo[(k // 8) % 4], 4 * b, .6, 0, .8, .2)
def stroll(s, bpm=122):
    b = 60 / bpm; M_ = [(0, 'A4'), (.5, 'D5'), (1, 'F5'), (1.5, 'E5'), (2.5, 'C5'), (3, 'D5'), (4, 'F5'), (4.5, 'A5'), (5, 'G5'), (5.5, 'E5'), (6.5, 'C#5'), (7, 'A4')]
    for k in bars(s.d, 8 * b):
        t = k * 8 * b
        for q, r, tr in ((0, 'D3', ('A3', 'F4')), (2, 'A2', ('A3', 'F4')), (4, 'G2', ('Bb3', 'D4')), (6, 'A2', ('C#4', 'G4'))): s.n(t + q * b, 'contrabass_pizz', r, .4, .75, 0, 1.); [s.n(t + (q + 1) * b, 'violas_pizz', p, .25, .5, .3, .55) for p in tr]
        for q, p in M_: s.n(t + q * b, 'clarinet_stac', p, .2, .6, -.2, .6); s.x(t + q * b, MB(mid(p) + 12, .8), .25, .3)
        [s.h(t + (i + .5) * b, 'claves', None, .16, .06, .4) for i in range(8)]
def stab(ps, d=1.6, v=.9): return norm(sum_(*[note(i, p, d, v, 0.) for i, p in ps]))
def dread(s, bpm=60):
    b = 60 / bpm; [s.n(0, i, p, s.d, v, pan, .8, .5) for i, p, v, pan in (('contrabass', 'D2', .6, 0), ('cellos', 'Ab2', .45, -.2), ('violins_trem', 'Eb5', .3, .35), ('violins_trem', 'D5', .3, -.3))]; [s.x(t, MB(p, 1.8), .42, .25) for t, p in ((.1, 'A5'), (.75, 'D6'), (1.4, 'C6'), (2.05, 'E6'), (2.9, 'F6'))]
def bright(s, bpm=124): quirky(s, bpm)
for t0, t1, f, v0, v1, g, tail in ((T('a1', .0), t3, tick_tock, .5, 1., .9, .05), (t3, t3 + d3, lambda s: tick_tock(s, 168), 1., 1.1, 1.3, .015), (t4 + .05, B('a5', 1) - .1, stroll, .75, .85, .95, .03), (B('a5', 1) + .1, T('a7', .0), lambda s: tick_tock(s, 132), .5, 1.05, 1., .1), (T('a7', .5), T('a8', 1.44), dread, .7, 1., .9, .05), (T('b1', -.02), DUR, bright, .9, .9, 1.05, .05)):
    s = Sec(t1 - t0, (v0, v1)); f(s); k = int((t1 - t0) * SR); b = level(s.b, .1 * g); q = int(tail * SR); b[k:k + q] *= np.linspace(1, 0, len(b[k:k + q]))[:, None]; b[k + q:] = 0; i = int(t0 * SR); b = b[:len(mus) - i]; mus[i:i + len(b)] += b * np.minimum(1, np.arange(len(b)) / 240)[:, None]
add(mus, stab([('violins_spic', 'Eb5'), ('violins_spic', 'D6'), ('violas', 'Ab4'), ('trombone_stac', 'D3')], .5), T('a8', .52), .3, .1); add(mus, stab([('violins_trem', 'Eb5'), ('violins_trem', 'A5'), ('violins_trem', 'D6'), ('trombone', 'D2'), ('horn', 'Ab3'), ('contrabass', 'D2')], 1.5), T('a8', 1.44), .42, 0.); i, j = int((T('a9') - .05) * SR), int(T('a9') * SR); mus[i:j] *= np.linspace(1, 0, j - i)[:, None]; mus[j:int((T('b1') - .03) * SR)] = 0
x0 = int((t10 + 2.15) * SR); mus[x0:x0 + int(.02 * SR)] *= np.linspace(1, 0, int(.02 * SR))[:, None]; mus[x0 + int(.02 * SR):] = 0   # the ball stops the band
mus, fx = S.room(mus, size=.5, mix=.18)[:N], S.room(fx, size=.5, mix=.13)[:N]; vo = vo[:N]
# ---------- Mike ----------
U = json.load(open(f'{HERE}/voice/units.json'))
for s in TL['shots']:
    for l in s['L']:
        t = s['t'] + l['t']
        if t + .5 > DUR or l.get('who') != 'N': continue
        x, sr = sf.read(f"{HERE}/voice/line/{l['id']}.flac", dtype='float32'); x = x if x.ndim == 1 else x.mean(1); x = hp(soxr.resample(x, sr, SR), 85); x = compress(norm(x, .9), .16, 3.); x = x + bp(x, 2500, 6500) * .2; m = np.abs(x) > .03; x *= .14 / (np.sqrt(np.mean(x[m] ** 2)) + 1e-9); y = np.stack([x, x], 1).astype(np.float32); y = np.pad(y, ((0, int(.5 * SR)), (0, 0))); y += S.room(y, size=.16, mix=1.)[:len(y)] * .05; i = int(t * SR); y = y[:N - i]; vo[i:i + len(y)] += y; print(f"{t:6.2f} {l['d']:5.2f} {l['text']}")
duck = uniform_filter1d(uniform_filter1d((np.abs(vo[:, 0]) > .03).astype(np.float32), int(.3 * SR)).clip(0, .35) / .35, int(.16 * SR))[:, None]; env = np.sqrt(uniform_filter1d((mus ** 2).mean(1), int(.5 * SR)) + 1e-9)[:, None]; low = np.minimum(.6, .14 * 10 ** (-11 / 20) / env); fx *= 1 - .4 * duck; mus *= 1 - duck + duck * low
on = np.abs(vo[:, 0]) > .02; rms = lambda x: np.sqrt(np.mean(x[on] ** 2)); db = lambda a, b: round(20 * np.log10(a / b), 1); print('voice over music', db(rms(vo), rms(mus)), 'dB, over effects', db(rms(vo), rms(fx)), 'dB')
x = vo + fx + mus; x[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))[:, None]; master(x.astype(np.float32), f'{HERE}/out/clip.wav')
