"""Hook, title, an ordinary evening, and the second in which it stops."""
from place import *
CATCH = dict(_o=.13, _u=.60, _f=.36, _e=.4, _fo=.05, _fu=.25, _ff=1, _po=-.3, _pu=1, _pf=0, _c=.15, _i=.1)   # arms out, ready to catch

# ---- the hook: three impossible things
@shot('hook1', mood='none', amb='dead', frozen=True)
def leaf(s):
    star(s, 3); air(s, 3); s.camera((0, V(-1.62, 1.72, 4.02), LEAF + V(.03, -.02, 0)), (s.dur, V(-1.75, 1.76, 3.86), LEAF + V(.01, 0, 0)), fov=30, focus=LEAF, breathe=.5); light(s, .5, blur=2.2); s.fx('shimmer', .3, .5)
@shot('hook1', 1, frozen=True)
def leaf_face(s):
    star(s, 3); y = s.person('later', (-2.42, 0, 2.62), turn=26, worn=.45, tan=.7).on(); y.poses((0, pose(P['low'], cp=2, np=2, hx=.10)), (.9, pose(P['crouch'], hy=-.07, hz=-.02, cp=18, np=-14, _f=.10, _u=.40))); y.look((0, V(-1.5, 1.9, 6)), (.5, LEAF)); y.feel((0, 'curious'), (1.5, 'awe'))
    s.camera((0, V(-1.42, 1.72, 4.25), V(-2.08, 1.74, 3.1)), (s.dur, V(-2.02, 1.74, 4.30), V(-2.16, 1.73, 3.1)), fov=31, focus=[(0, LEAF), (.8, V(-2.3, 1.75, 2.75))]); light(s, 1.1, blur=1.6); s.fx('cloth', .3, .6); s.fx('plink', 1.4, .5)
@shot('hook2', frozen=True)
def dog_air(s):
    frozen(s, 3, ('dog', 'ball', 'air', 'birds')); s.camera((0, V(-1.55, 1.02, 7.0), V(.02, 1.22, 4.75)), (s.dur, V(-1.15, .92, 7.05), V(.02, 1.24, 4.75)), fov=30, focus=V(-.2, 1.1, 4.8)); light(s, .8, blur=.9); s.fx('plonk', .1, .5)
@shot('hook2', 1, frozen=True)
def dog_you(s):
    frozen(s, 3, ('dog', 'ball', 'air')); y = s.person('later', DOG + V(.86, 0, -.22), turn=-62, worn=.45, tan=.7).on(); y.poses((0, pose(P['crouch'], **CATCH)), (1.5, pose(P['crouch'], **CATCH)), (2.1, P['floor']), (9, P['floor'])); y.add(hy=-.075 * smooth(1.6, 2.1, s.t)); y.look((0, DOG + V(.2, .9, .1)), (1.7, V(-.2, 1.2, 7))); y.feel((0, 'weary'), (1.0, 'playful'))
    s.camera((0, V(-.75, 1.22, 7.2), V(.16, 1.05, 4.7)), (s.dur, V(-.70, 1.18, 6.9), V(.18, 1.02, 4.7)), fov=33, focus=y); light(s, 1.1, blur=.7); s.fx('wah', 1.7, .5)
@shot('hook3', frozen=True)
def abel_still(s):
    frozen(s, 3, ('abel', 'ducks', 'air')); s.camera((0, V(3.0, .62, -.7), V(.70, .95, -2.45)), (s.dur, V(2.75, .66, -.95), V(.66, .97, -2.45)), fov=36, focus=V(.9, 1., -2.4)); light(s, 1., blur=.8); s.fx('tick', .2, .4)
@shot('hook3', word='Nothing', nth=1, frozen=True)
def no_breath(s):   # close: an eye that does not blink, a crumb that does not land
    frozen(s, 3, ('abel', 'air')); s.camera((0, V(1.52, 1.40, -1.72), V(.16, 1.42, -2.50)), (s.dur, V(1.32, 1.41, -1.84), V(.16, 1.43, -2.50)), fov=32, focus=V(.30, 1.42, -2.44)); light(s, 1.1, blur=1.); s.fx('tick', .25, .5); s.fx('heart', .9, .5)
@shot('hook3', 1, frozen=True)
def except_you(s):
    frozen(s, 3, ('mila', 'kite', 'air', 'birds')); y = s.person('later', worn=.45, tan=.7); s.floor = water; y.walk([(4.2, 5.2), (3.8, 1.5), (3.6, -2.5), (3.2, -7)], start=-5.2, speed=.62); y.look((0, V(1.4, 3.2, -14)), w=.6); y.feel((0, 'ache'))
    s.camera((0, V(4.9, .55, 6.6), V(3.2, 1.3, -4)), (s.dur, V(4.6, .95, 6.2), V(3.0, 1.35, -4)), fov=40, focus=y); light(s, .3, blur=.35, calm=.95); s.fx('subdrop', .2, .9)
def title_words(s):
    s.mute = ('title',)
    for row, y, size in (((('what', 'WHAT'), ('if', 'IF')), 190, 120), ((('time', 'TIME'), ('stopped', 'STOPPED')), 375, 168)):
      ims = [letters(txt, size, (255, 246, 226, 255) if txt != 'STOPPED' else (255, 92, 66, 255), 0, font=FONT[1], shadow=16) for _, txt in row]; gap = -10; x0 = 960 - (sum(width(i) for i in ims) + gap) / 2
      for (w, txt), im in zip(row, ims):
        a = s.word('title', w) - .03; x = x0 + width(im) / 2; x0 += width(im) + gap; s.card(im, x, y, 1 + .35 * (1 - EASE['out'](np.clip((s.t - a) / .16, 0, 1))), (s.t >= a) * 1.); s.fx('boom' if w == 'stopped' else 'thud', a + .03, .9 if w == 'stopped' else .5)
@shot('title', mood='none', amb='dead', frozen=True, off=-.35)
def title(s):
    frozen(s, 3, ('dog', 'ball', 'abel', 'mila', 'kite', 'air', 'birds')); y = s.person('later', H + V(.1, 0, .6), turn=180, worn=.45).on(); y.poses((0, P['easy'])); s.camera((0, V(-.95, 1.55, 9.6), V(-.15, 2.25, -4)), (s.dur, V(-.95, 1.60, 8.9), V(-.15, 2.25, -4)), fov=42, focus=y); light(s, .3, blur=.15); title_words(s); s.fx('chimes', .2, .6)
@shot('title', 1, frozen=True)
def title_you(s):
    frozen(s, 3, ('dog', 'ball', 'air', 'birds')); y = s.person('later', H + V(.1, 0, .6), turn=np.r_[180.], worn=.45, tan=.7).on(); t = s.t; tt = s.word('title', 'except') - .05; y.turn[:] = np.radians(track(t, [(tt, 180.), (tt + .55, 22.)])); y.poses((0, P['easy']), (tt + .1, pose(P['easy'], hy=-.02)), (tt + .7, P['shrug']), (tt + 1.5, P['easy'])); y.look((0, V(-1.2, 1.7, -6)), (tt, V(-1.05, 1.72, 6.6))); y.feel((-1, 'doubt'), (tt + .3, 'playful'))
    s.camera((0, V(-1.02, 1.62, 5.9), V(-1.22, 1.62, 2.9)), (s.dur, V(-1.02, 1.64, 5.35), V(-1.24, 1.60, 2.9)), fov=33, focus=y); light(s, 1.1, blur=.9); s.fx('swish', tt + .1, .5); s.fx('snap', tt + .5, .6)
    s.set(black=smooth(s.dur - .22, s.dur - .02, t))

# ---- one ordinary evening
def abel_lives(s, **k): bench(s); a = abel(s, alive=True, **k); wear(s, a); return a
@shot('even1', mood='town', amb='evening')
def walk_home(s):
    t = s.t; tag(s, '7:42 PM · TUESDAY', .7, x=960, y=150, size=58); y = s.person('you'); y.walk([(-3.2, -9), (-2.7, -6), (-1.9, -2.5), (-1.55, 1), (-1.45, 6)], start=-6, speed=.70); y.look((0, V(-1, 1.6, 9)), w=.5); y.feel((0, 'weary', .5)); air(s, 0, moving=True); birds(s, t=t + 1); mila_wall(s); kite(s, 0)
    s.camera((0, V(-.7, 2.5, 7.4), V(-1.2, 1.45, -3)), (s.dur, V(-.8, 1.7, 5.9), V(-1.4, 1.40, -3)), fov=40, focus=y); light(s, .5, blur=.35, black=1 - smooth(0, .5, t)); s.fx('townbell', .1, .5)
def mila_wall(s, feel=('joy', 1.), wave=0, **kw):   # Mila on the wall while the world still moves
    m = s.person('mila', B(BROKE, 1.22, CAP), turn=yaw(OUT) - 6, **kw); t = s.t; sway = wobble(t, .5, 3); up = pose(P['easy'], Ro=.36, Ru=1.12, Rf=.12, Re=1, Rfo=.1, Rfu=1, Rff=.3, Rpo=0, Rpu=-.3, Rpf=1, Rc=.9, Ri=.9, Rt=.7, np=-8); m.poses((0, up)); m.feel((0, *feel)); m.add(hr=2.5 * sway, Lu=.03 * sway, Lo=.05 + .02 * sway); stones(s, whole=True)
    if wave: m.poses((0, up), (wave, up), (wave + .3, side(up, 'L', o=.47, u=1.00, f=.20, e=.8, fo=.15, fu=1, ff=0, po=0, pu=0, pf=1, c=.05, i=.03, t=0))); m.add(Lfo=.55 * np.sin(2 * np.pi * 2.2 * (t - wave)) * smooth(wave + .2, wave + .5, t), Lo=.05 * np.sin(2 * np.pi * 2.2 * (t - wave) - .5) * smooth(wave + .2, wave + .5, t))
    return m
@shot('even1', 1)
def feet(s):
    y = s.person('you'); y.walk([(-1.75, -3), (-1.5, 1), (-1.4, 6)], start=-4, speed=.72); y.poses((0, P['stand'])); y.walk([(-1.75, -3), (-1.5, 1), (-1.4, 6)], start=-4, speed=.72); r = y.root.copy(); e = r + V(.80, .22, 1.05); s.camera((0, e[0], r[0] + V(0, .16, .1)), fov=36); s.m['eye'], s.m['target'] = e, r + V(.05, .20, .10); light(s, .7, blur=1.0)
    k = y.step
    for i in range(1, s.T):
        for off in (0, .5):
            if int(k[i] + off) != int(k[i - 1] + off): s.fx('step', i / FPS, .8)
@shot('even2')
def abel_wide(s):
    t = s.t; a = abel_lives(s, feel=('tender', 1)); k = s.at('even2') + .6; up = P['throw']; dn = side(P['throw'], 'R', o=.12, u=.60, f=.10, fu=-.2, ff=.6); a.poses((0, dn), (k, dn), (k + .35, up, 'out'), (k + 1.2, up), (k + 1.8, dn)); a.look((0, V(1.7, .1, -2.2))); d = ducks_live(s); in_hand(s, a, 'slice', 'L', rot=SLICE)
    g = np.random.default_rng(3)
    for i in range(7): u = g.random(3); q = np.clip(t - k - .25, 0, None); p = BENCH + V(.42, .85, .2) + np.stack([q * (1.5 + .5 * u[0]), 1.2 * q - 3.6 * q * q, q * (u[1] - .6) * .8], -1); p[:, 1] = np.maximum(p[:, 1], -.02); s.thing('slice', p, euler(400 * q, 200 * q + 0 * q, 90 * u[2] + 0 * q), .22).seen[:] = t > k + .25
    y = s.person('you'); y.walk([(-3.1, -7), (-2.2, -4.2), (-1.75, -1.5), (-1.55, 2)], start=-1.5, speed=.72, arms=dict(R=0)); y.feel((0, 'weary', .5)); y.look((0, V(-1, 1.3, 5)), w=.6)
    s.camera((0, V(3.3, 1.25, -.6), V(.10, .98, -2.7)), (s.dur, V(2.9, 1.15, -.9), V(.05, 1.0, -2.7)), fov=38, focus=a); light(s, 1., blur=.6); s.fx('duck', .6, .5); s.fx('water', k + .8, .3)
def ducks_live(s):
    t = s.t; o = []
    for i, (p, a) in enumerate((((1.62, -.05, -1.85), -140), ((2.15, -.05, -3.2), -70), ((1.35, -.05, -2.75), -100), ((2.6, -.05, -1.2), 160))):
        d = Duck(s, np.stack([p[0] + .10 * np.sin(.6 * t + i), p[1] + .008 * np.sin(4 * t + i * 2), p[2] + .10 * np.cos(.5 * t + i)], -1), turn=a + 14 * np.sin(.7 * t + i)); d.set(headp=8 * np.sin(2.1 * t + i * 2) - 4, heady=22 * np.sin(1.1 * t + i * 3), roll=3 * np.sin(3 * t + i)); o.append(d)
    return o
@shot('even2', 1)
def abel_names(s):
    t = s.t; a = abel_lives(s, slice_=False, loaf=False, feel=('playful', 1)); lean = pose(P['sit'], hp=3, cp=9, np=2, cr=9, nr=6, Ro=.02, Ru=.86, Rf=.36, Re=.5, Rfo=-.9, Rfu=.5, Rff=.1, Rpo=0, Rpu=0, Rpf=1, Rc=.1); a.poses((0, P['sit']), (.8, lean)); k = Duck(s, BENCH + V(.10, .425, -.40), turn=12, size=1.1); k.set(headp=track(t, [(0, 10.), (.9, -22.), (2.2, -22.), (2.4, -6.)]), headr=track(t, [(1.2, 0.), (1.6, 16.)])); a.look((0, BENCH + V(.14, .70, -.40)), (2.3, V(2.2, 1.3, -1.0)), (3.2, BENCH + V(.14, .70, -.40))); a.f['gape'] = .012 * (np.sin(t * 22) > 0) * (t > .7) * (t < 2.2)
    s.camera((0, V(1.72, 1.38, -2.20), V(-.10, 1.27, -2.70)), (s.dur, V(1.55, 1.36, -2.28), V(-.10, 1.27, -2.70)), fov=36, focus=a); light(s, 1.1, blur=.9); s.fx('duck', 2.35, .7); s.fx('plink', 1.2, .4)
@shot('abel1')
def abel_hello(s):
    a = abel_lives(s, slice_=False); a.poses((0, P['sit'])); a.say('abel1', s.at('abel1'), hands=False); a.poses((0, P['sit']), (.25, P['sit']), (.6, side(P['sit'], 'L', o=.34, u=1.02, f=.16, e=.8, fo=.2, fu=1, ff=.1, po=0, pu=0, pf=1, c=.08, i=.04, t=0))); a.look((0, V(-1.6, 1.6, .6)))
    s.camera((0, V(1.02, 1.32, -.72), V(-.02, 1.30, -2.55)), (s.dur, V(.95, 1.32, -.85), V(-.02, 1.31, -2.55)), fov=34, focus=a); light(s, 1.1, blur=1.)
@shot('abel1', 1)
def late_again(s):
    a = abel_lives(s, slice_=False); a.poses((0, P['sit'])); a.say('abel1', s.at('abel1'), hands=False); a.look((0, V(-1.6, 1.6, 2))); y = s.person('you'); y.poses((0, P['phone']), (.6, side(P['phone'], 'L', o=.34, u=.92, f=.02, e=.8, fo=.2, fu=1, ff=-.2, pf=-1, po=0, pu=0, c=.1)), (1.5, P['phone'])); y.walk([(-1.95, -2.6), (-1.6, 0), (-1.5, 5)], start=-2, speed=.72, arms=dict(R=0, L=0)); y.feel((0, 'weary')); held_phone(s, y)
    s.camera((0, V(-1.95, 1.48, 2.7), V(-1.15, 1.35, -1.4)), (s.dur, V(-1.95, 1.48, 2.9), V(-1.05, 1.35, -1.2)), fov=34, focus=y); light(s, .9, blur=.7)
@shot('even3')
def biscuit(s):
    t = s.t; k = s.word('even3', 'chase'); p = track(t, [(0, (-.75, 0, 5.1)), (k, (-.75, 0, 5.1)), (k + 1.1, (.62, 0, 4.5), 'into')]); d = Dog(s, p, turn=track(t, [(0, 60.), (k, 75.), (k + .3, 100.)])); hop = np.abs(np.sin(9 * t)) * .05 * (t < k) + np.abs(np.sin(11 * (t - k))) * .13 * (t >= k); d.pos[:, 1] = floor_(p[:, 0], p[:, 2]) + hop; run = np.sin(22 * (t - k)) * smooth(k, k + .15, t); d.set(tail=38 * np.sin(24 * t), fl=run * 38 - 10 * hop * 5, fr=run * 34, bl=-run * 38, br=-run * 34, pitch=-60 * hop * (t >= k) + 6 * np.sin(18 * t) * (t < k), ear=-120 * hop, headp=-14 * (t < k), headr=8 * np.sin(3 * t))
    q = np.maximum(t - k + .25, -1.5); x, z = -.2 + np.where(q > 0, 1.35, 2.3) * q, 5.0 - .45 * q - .95 * (1 - np.exp(4 * np.minimum(q, 0)))   # it bounces in from the left, behind him: before time stops nothing may hang in the air
    b = np.stack([x, .65 + floor_(x, z) - floor_(-.2, 5.0) + np.abs(np.cos(q * 5.2)) * .62 * np.exp(-q * .9), z], -1); s.thing('ball', b, euler(500 * q, 100 * q, 0 * q), 1.3); air(s, 0, moving=True)
    s.camera((0, V(.55, 1.22, 7.3), V(-.45, .98, 4.95)), (s.dur, V(.75, 1.18, 7.1), V(-.10, .92, 4.8)), fov=36, focus=V(-.3, .9, 4.9)); light(s, .8, blur=.7); s.fx('dog', .5, .8); s.fx('jump', k, .5)
@shot('even3', 1)
def biscuit_keeps(s):
    t = s.t; k = s.word('even3', 'back') - .15; d = Dog(s, V(-.55, floor_(-.55, 4.5), 4.5), turn=track(t, [(0, 25.), (k, 25.), (k + .35, 172.)])); d.set(sit=track(t, [(0, 1.), (k, 1.), (k + .15, 0.)]), heady=track(t, [(0, -20.), (.7, -20.), (1.0, 14.), (1.9, 14.), (2.2, -4.)]), headr=track(t, [(1., 0.), (1.4, 15.)]), tail=30 * np.sin(20 * t)); go = np.clip(t - k - .25, 0, None); d.pos = d.pos + np.stack([.35 * go, np.abs(np.sin(go * 12)) * .14, -2.6 * go], -1); r = np.sin(24 * go) * (go > 0); d.set(fl=r * 40, fr=r * 36, bl=-r * 40, br=-r * 36); b = s.thing('ball', (0, 0, 0), None, 1.25); s.later(lambda: (d.done(), b.at(times(d.m[:, 1], matrix(V(0, .372, .318)))[:, :, 3], None, 1.25)))
    y = s.person('you'); y.poses((0, P['phone'])); y.walk([(-1.9, 1.5), (-1.5, 4), (-1.5, 9)], start=-1, speed=.7, arms=dict(R=0)); held_phone(s, y); y.feel((0, 'weary'))
    s.camera((0, V(.35, .98, 6.5), V(-.62, .98, 4.4)), (s.dur, V(.25, .98, 6.4), V(-.64, 1.0, 4.4)), fov=37, focus=V(-.5, 1., 4.6)); light(s, 1., blur=.8); s.fx('dog', k + .1, .6); s.fx('swish', k, .5)
UP = V(*B(.27, 2.9, 3.3)) * .55 + KITE * .45 - V(0, .9, 0)   # a bit under the kite: she looks up, and her hair stays in the picture
@shot('even4')
def bridge_crane(s):
    t = s.t; m = mila_wall(s); kite(s, 0, hand=m); air(s, 0, moving=True); birds(s, V(-3, 8, -30), t=t); m.look((0, KITE)); c = B(2.4, 6.2, .45); e = B(1.6, 4.2, 3.0); s.camera((0, V(*c), V(*B(.4, 1.0, 2.2))), (s.dur, V(*e), V(*B(.55, 1.8, 3.35))), fov=44, focus=m); light(s, .8, blur=.3); s.fx('wind', .2, .6); s.fx('whoosh', .5, .3)
@shot('even4', word='Seven')
def mila_seven(s):
    t = s.t; m = mila_wall(s); m.look((0, UP), (1.3, V(-1.2, 1.7, 0))); s.camera((0, V(*B(1.35, 2.75, 2.75)), V(*B(.30, 1.22, 2.95))), (s.dur, V(*B(1.15, 2.60, 2.85)), V(*B(.30, 1.22, 3.0))), fov=36, focus=m); light(s, 1.1, blur=.8)
def red_kite_view(s, w=None): pass
@shot('even4', word='kite', off=-.2)
def the_kite(s):
    kite(s, 0, hand=mila_wall(s)); air(s, 0, moving=True); s.camera((0, V(*B(.6, 2.2, 4.0)), V(*(KITE + V(0, -.1, 0)))), (s.dur, V(*B(.9, 2.5, 4.3)), V(*(KITE + V(.1, 0, 0)))), fov=40, focus=V(*KITE)); light(s, .8, blur=.4); s.fx('cloth', .1, .7)
@shot('even4', 1)
def she_waves(s):   # the same picture comes back after eight minutes, and means something else
    m = mila_wall(s, wave=.25); m.look((0, V(-1.35, 1.7, 2.3))); s.camera((0, V(*B(-.55, 3.35, 2.95)), V(*B(.42, 1.22, 2.98))), (s.dur, V(*B(-.45, 3.15, 2.98)), V(*B(.42, 1.22, 3.0))), fov=33, focus=m); light(s, 1.1, blur=.8); s.fx('ta', .5, .4)
@shot('mila1')
def mila_look(s):
    m = mila_wall(s); m.say('mila1', s.at('mila1'), hands=False); m.look((0, UP), (1.0, V(-1.35, 1.7, 2.3)), (1.6, UP)); m.add(hy=.018 * np.abs(np.sin(9 * s.t))); s.camera((0, V(*B(.95, 2.35, 3.02)), V(*B(.27, 1.22, 3.04))), (s.dur, V(*B(.85, 2.2, 3.04)), V(*B(.27, 1.22, 3.06))), fov=36, focus=m); light(s, 1.2, blur=1.)
@shot('mila1', 1)
def not_looking(s):   # over her shoulder: you walk away
    m = mila_wall(s, wave=.05); m.say('mila1', s.at('mila1'), hands=False); m.look((0, V(-1.35, 1.7, 2.3))); y = s.person('you'); y.poses((0, P['phone'])); y.walk([(-1.6, -1.2), (-1.5, 1.5), (-1.45, 6)], start=-2, speed=.72, arms=dict(R=0)); held_phone(s, y); s.camera((0, V(*B(1.75, .02, 3.55)), V(-.55, 1.42, -3)), (s.dur, V(*B(1.70, .08, 3.52)), V(-.65, 1.40, -3)), fov=30, focus=[(0, m), (1.0, V(-1.5, 1.4, 1.5))]); light(s, .4, blur=.5)
@shot('even5', mood='sneak')
def you_phone(s):
    y = s.person('you'); y.poses((0, P['phone'])); y.walk([(-1.62, -.8), (-1.5, 2), (-1.45, 7)], start=-2, speed=.62, arms=dict(R=0)); held_phone(s, y); y.feel((0, 'weary')); y.look((0, y.root + V(.2, 1.35, 3))); r = y.root; s.camera((0, r[0] + V(.55, 1.32, 2.5), r[0] + V(0, 1.15, 0)), fov=33, focus=y); s.m['eye'] = s.m['eye'] - s.m['eye'][0] + r[0] + V(.55, 1.28, 2.5) + (r - r[0]) * .85; s.m['target'] = r + V(.02, 1.13, 0); light(s, 1.1, blur=1.)
@shot('even5', 1)
def the_phone(s):
    y = s.person('you'); y.poses((0, P['phone'])); y.walk([(-1.6, 0), (-1.5, 2), (-1.45, 7)], start=-2, speed=.62, arms=dict(R=0)); held_phone(s, y, on=1.); y.feel((0, 'weary')); r = y.root; s.camera((0, V(0, 0, 0), V(0, 0, 1)), fov=30, focus=y); s.m['eye'] = r + V(-1.30, 1.22, .95); s.m['target'] = r + V(-.10, 1.08, .06); light(s, 1.1, blur=1.2); s.fx('buzz', .1, .3)
def on_phone(s, line, cam, look, fov=33, z0=.6, **k):
    y = s.person('you'); y.poses((0, P['phone'])); y.walk([(-1.6, z0), (-1.5, 2.4), (-1.45, 7)], start=-2, speed=.50, arms=dict(R=0)); held_phone(s, y); r = y.root; s.camera((0, V(0, 0, 0), V(0, 0, 1)), fov=fov, focus=y); s.m['eye'], s.m['target'] = r + cam, r + look; light(s, 1.1, blur=1.); return y
@shot('mum1')
def mum_talks(s):
    y = on_phone(s, 'mum1', V(1.25, 1.18, 1.75), V(-.02, 1.08, 0)); b = s.at('mum1', 1); y.feel((0, 'weary'), (1.1, 'mock', .7)); y.look((0, y.root + V(.6, .9, 3)), (1.0, y.root + V(-.5, 2.6, 2)), (1.9, y.root + V(.6, 1.1, 3))); air(s, 0, moving=True)
@shot('mum1', 1)
def mum_listening(s):
    y = on_phone(s, 'mum1', V(.10, 1.20, 1.75), V(0, 1.10, 0), fov=32, z0=1.0); y.feel((0, 'weary'), (.5, 'anger', .6)); y.look((0, y.root + V(0, 1.1, 3))); y.poses((0, P['phone']), (.5, side(P['phone'], 'L', o=.30, u=.62, f=.18, e=.3, fo=.4, fu=.2, ff=1, po=.1, pu=1, pf=0, c=.15, i=.1))); y.walk([(-1.6, 1.0), (-1.5, 2.4), (-1.45, 7)], start=-2, speed=.50, arms=0)
@shot('you1', mood='none')
def busy(s):
    y = s.person('you', H + V(0, 0, -.15), turn=6).on(); y.poses((0, P['phone'])); y.say('you1', s.at('you1'), hands=False); y.poses((0, P['phone']), (.4, side(P['phone'], 'L', o=.32, u=.66, f=.18, e=.3, fo=.4, fu=.3, ff=1, po=.1, pu=1, pf=0, c=.12, i=.08))); held_phone(s, y); y.look((0, V(-.6, 1.5, 6))); s.camera((0, V(-.80, 1.78, 4.55), V(-1.37, 1.70, 2.2)), (s.dur, V(-.85, 1.76, 4.35), V(-1.37, 1.70, 2.2)), fov=33, focus=y); light(s, 1.15, blur=1.); air(s, 0, moving=True)
@shot('you1', 1)
def one_second(s):
    t = s.t; k = s.word('you1', 'one') - .10; y = s.person('you', H + V(0, 0, -.15), turn=6).on(); y.poses((0, P['phone'])); y.say('you1', s.at('you1'), hands=False); y.poses((0, P['phone']), (k - .1, P['phone']), (k + .18, P['wait'], 'back')); y.look((0, V(-1.0, 1.7, 6))); held_phone(s, y); air(s, 0, moving=True); s.camera((0, V(-1.0, 1.72, 4.25), V(-1.35, 1.72, 2.2)), (k, V(-1.0, 1.72, 4.1), V(-1.35, 1.72, 2.2)), (k + .30, V(-1.18, 1.74, 3.42), V(-1.36, 1.74, 2.2), 36, 'out'), (s.dur, V(-1.19, 1.74, 3.36), V(-1.36, 1.74, 2.2)), fov=33, focus=y, shake=.10 * np.exp(-np.clip(t - k, 0, 9) * 5) * (t > k)); light(s, 1.2, blur=1.1); s.fx('whip', k, .7); s.fx('snap', k + .12, .7); s.fx('crack', s.dur - .35, .28)
@shot('stop1', mood='none', amb='dead', off=-1.35)
def stopped(s):
    t = s.t; w = 0; y = s.person('you', H + V(0, 0, -.15), turn=6).on(); y.poses((0, P['wait'])); y.life = 0; y.blink = False; y.feel((-1, 'anger')); y.look((0, V(-1.0, 1.7, 6))); held_phone(s, y); air(s, 0); birds(s); s.camera((0, V(-1.19, 1.74, 3.36), V(-1.36, 1.74, 2.2), 36), (1.0, V(-1.19, 1.74, 3.40), V(-1.36, 1.74, 2.2), 36), (s.dur, V(-1.05, 1.80, 4.6), V(-1.36, 1.72, 2.2), 34, 'io'), focus=y, breathe=0); light(s, 1.2, blur=1.1); s.set(colour=1 - .30 * smooth(0, .5, t), warmth=.25 * smooth(0, .5, t)); s.fx('powerdown', .0, .9); s.fx('subdrop', .05, .9)
@shot('stop1', 1)
def whole_world(s):
    frozen(s, 0, second=True); y = s.person('you', H + V(0, 0, -.15), turn=6).on(); y.poses((0, P['wait'])); y.life = 0; y.blink = False; y.feel((-1, 'anger')); y.look((0, V(-1.0, 1.7, 6))); held_phone(s, y); s.people.remove(y); s.people.insert(0, y); s.things = [o for o in s.things if not (o.name == 'phone' and o.param[0, 2] == 1)]
    s.camera((0, V(-.6, 2.2, 6.6), V(-.75, 1.40, 1.5)), (s.dur, V(-.9, 3.6, 9.6), V(-.15, 1.25, -1.0)), fov=42, focus=V(-1.2, 1.4, 3)); light(s, .6, blur=.1); s.set(colour=.92, warmth=.1); s.fx('shimmer', .3, .7)
