# The camera book: gives every set-up of every shot one of the reference's moves.   python moves.py scout.json moves.json [short]
# scout.json comes from `window.SC` (each shot's staged framing and cast, 24 times a second); camera.js performs the moves; fixes live in moves_fix.json.
import json, math, random, re, sys, os
H = os.path.dirname(os.path.abspath(__file__)); SC = json.load(open(sys.argv[1])); [f.setdefault('set', None) for v in SC.values() for f in v]; TL = json.load(open(H + '/timeline.json'))['shots']; FIX = json.load(open(H + '/moves_fix.json')) if os.path.exists(H + '/moves_fix.json') else {}; SHORT = len(sys.argv) > 3
src = ''.join(open(f'{H}/acts/{c}.js').read() for c in 'abcd'); CUES = {}; BODY = {}
for m in re.finditer(r'^  (\w+): T => (.*?)(?:// ~ (.*))?$', src, re.M): BODY[m[1]] = m[2]; CUES[m[1]] = (m[3] or '').split()
LOUD = {'bigboom', 'boom', 'gong', 'thunder', 'hit', 'punch', 'slam', 'crack', 'crash', 'smash', 'impact'}; WIND = {'whoosh', 'zip', 'rush', 'flips', 'swish', 'wind'}
def cue_times(s):
    out = []
    for c in CUES.get(s['id'], []):
        m = re.match(r'(\w+)@(?:l(\d+))?([+-]?[\d.]+)?', c)
        if m: out.append((m[1], (s['L'][int(m[2])]['t'] if m[2] and int(m[2]) < len(s['L']) else 0) + float(m[3] or 0)))
    return out
# the quiet scenes breathe: longer set-ups, no whips, no crash zooms
def calm(i): m = re.match(r'([a-q])(\d+)', i); return m[1] + '%02d' % int(m[2]) and any(a <= (m[1], int(m[2])) <= b for a, b in [(('c', 11), ('c', 17)), (('k', 3), ('k', 8)), (('l', 26), ('l', 29)), (('m', 5), ('m', 14)), (('m', 24), ('m', 24)), (('n', 10), ('n', 20)), (('o', 13), ('o', 15)), (('o', 18), ('o', 22)), (('p', 7), ('p', 17)), (('q', 17), ('q', 19))])
def setups(s):   # where the staged picture itself cuts, then extra cuts at sentence beats
    F = SC[s['id']]; d = s['d']; cuts = [0.0]; LIM, AIM = (4.4, 3.4) if calm(s['id']) else (3.3, 2.5)
    for p, q in zip(F, F[1:]):
        z = max(p['c'][2], q['c'][2]); jump = abs(math.log(q['c'][2] / p['c'][2])) > .05 or max(abs(q['c'][0] - p['c'][0]), abs(q['c'][1] - p['c'][1])) * z > 95 or p['set'] != q['set']
        if jump and q['t'] - cuts[-1] > .3: cuts.append(q['t'])
    hard = set(cuts); beats = [l['t'] - .06 for l in s['L'][1:]]; out = []
    for a, b in zip(cuts, cuts[1:] + [d]):
        seg = [a]
        while b - seg[-1] > LIM:
            left = b - seg[-1]; want = left / (2 if left < 2.24 * AIM else max(2, round(left / AIM))); c = [t for t in beats if seg[-1] + 1.15 < t < b - 1.15]; t = min(c, key=lambda t: abs(t - seg[-1] - want)) if c else None
            if t is None or abs(t - seg[-1] - want) > 1.3: t = seg[-1] + want
            seg.append(round(t, 3))
        out += seg
    if 'cuts' in FIX.get(s['id'], {}): out = FIX[s['id']]['cuts']
    return [(a, b, a in hard) for a, b in zip(out, out[1:] + [d])]
def pick(r, w): k = list(w); return r.choices(k, [w[i] for i in k])[0]
res = {}; side = 1; last = ['', '']; since = {}; n = 0; stat = {}
for s in TL:
    F = SC[s['id']]; r = random.Random(s['id'] + 'b'); cues = cue_times(s); S = setups(s); L = []; prev = None; body = BODY.get(s['id'], '')
    for i, (a, b, hard) in enumerate(S):
        D = b - a; fr = [f for f in F if a - .001 <= f['t'] < b - .001] or [F[-1]]; f0, f1, fm = fr[0], fr[-1], fr[len(fr) // 2]; z = fm['c'][2] * (1 if not SHORT else 1.1); plan = bool(fm['set'] and fm['set'][0] == 'plan'); flat = fm['set'] is None; VW = 1920 if not SHORT else 607.5
        vis = {}   # cast in the frame, with how much each moves
        for f in fr:
            for A in f['a']:
                hx, hy = A[1], A[2] - .775 * A[3]
                if abs(hx - f['c'][0]) < VW / 2 / f['c'][2] * 1.02 and abs(hy - f['c'][1]) < 540 / f['c'][2] * 1.1: vis.setdefault((A[0], len([1 for B in f['a'][:f['a'].index(A)] if B[0] == A[0]])), []).append(A)
        who = [(k, v[len(v) // 2], max(q[1] for q in v) - min(q[1] for q in v)) for k, v in vis.items() if len(v) > .8 * len(fr)]
        ownz = abs(math.log(f1['c'][2] / f0['c'][2])) > .1; ownp = math.hypot(f1['c'][0] - f0['c'][0], f1['c'][1] - f0['c'][1]) * z / 1080 > .12; travel = abs(f1['c'][0] - f0['c'][0]) > 380; near = [c for c, t in cues if abs(t - a) < .16]; q = dict(t0=round(a, 3), t1=round(b, 3)); tilted = 'pitch:' in body
        big = z > 2.3; wide = z < 1.15; side = -side
        if not hard and i and not plan and not flat:   # an extra set-up inside one staged picture: another size, another side
            talk = next((l.get('who') for l in s['L'] if l['t'] <= a + .3 < l['t'] + l.get('d', 0)), None); cand = [w for w in who if w[2] < 90 and w[1][3] > 250]; pk = [w for w in cand if w[0][0].upper() == talk] or cand; k0 = prev.get('k', 1) if prev else 1
            if pk and z < 2.9 and len(who) <= 3 and k0 <= 1 and not ownp:
                w = r.choice(pk); A = w[1]; nz = min(3.5, max(z * 1.42, 2.0)) if z < 2 else min(3.6, z * 1.34); nz /= (A[3] / 560) ** .9; q['k'] = round(max(1.12, nz / z), 3); nz = z * q['k']; fx = A[4] * 70 / nz; q['dx'] = round(A[1] + fx - fm['c'][0]); q['dy'] = round(A[2] - (.7 if nz > 1.9 else .6) * A[3] - fm['c'][1]); q['px'] = A[1]; big = nz > 2.3; z = nz; wide = False
                if re.search(r'\b(card|slip|ic|mask)\(', body): q['k'] = min(q['k'], 1.14); q['dx'] = round(q['dx'] * .3); q['dy'] = round(q['dy'] * .3)   # keep the picture he is talking about in frame
            elif k0 < 1: q['k'] = 1
            else: q['k'] = .8 if z > 1 else .9; wide = z * .8 < 1.15
        elif not hard and i: q['k'] = [.9, 1.12][i % 2] if prev.get('k', 1) == 1 else 1
        W = dict(push=30, arc=17, truck=9, pull=7, hero=8, crash=5, whip=4, hold=5, orbit=7, rise=2, drop=1, high=2, crane=2)
        if set(near) & WIND: W.update(whip=26, arc=26, drop=3)
        if set(near) & LOUD: W.update(crash=45, pull=18, whip=3)
        if big: W.update(hero=5, rise=0, drop=0, high=0, crane=0, pull=6, crash=8, orbit=10)
        if wide: W.update(crane=10, high=7, rise=5, drop=5, truck=14, crash=3)
        if D < 1.15: W.update(push=40, arc=8, truck=3, orbit=0, pull=6, crane=0, rise=0, drop=0, high=2, hold=10)
        if D > 2.4: W.update(hold=1)
        if plan: W = dict(push=40, truck=18, orbit=14, pull=12, arc=8, whip=3 if i == 0 else 0)
        if flat: W = dict(push=50, truck=14, pull=12, hold=8, crash=8 if set(near) & LOUD else 1, whip=4)
        if tilted: W = dict(push=50, pull=12, orbit=10)
        if ownz or ownp: W = dict(hold=50, orbit=20 if not travel else 0)
        if calm(s['id']):
            W = {k: v for k, v in W.items() if k not in ('whip', 'crash', 'high')} or dict(push=1)
        for k, gap in dict(whip=5, crash=4, hero=3, high=6, crane=5, rise=6, drop=7, spin=9, pull=3, arc=2, hold=3).items():
            if k in W and n - since.get(k, -99) < gap and len(W) > 2: W[k] = 0
        if sum(W.values()) == 0: W = dict(push=1)
        m = pick(r, W); n += 1; since[m] = n - 1; q['m'] = m; q['dir'] = side
        rate = min(.13, max(.012, math.exp(r.gauss(math.log(.043), .75)))) if not calm(s['id']) else r.uniform(.016, .036); q['push'] = round(0 if ownz else rate if not plan else min(rate, .05), 4)
        y = {'hero': .28, 'orbit': .06, 'arc': .1, 'whip': .12, 'high': .2}.get(m, .22); y = side * y * r.uniform(.6, 1.5) * (1 if z < 2 else 1.25)
        if len(who) > 1: y *= .75
        if travel: y = max(-.1, min(.1, y))
        if tilted: y *= .35
        if plan: y = side * r.uniform(.05, .16)
        q['yaw'] = 0 if flat else round(y, 3)
        q['pitch'] = 0 if flat or tilted or m in ('hero', 'high', 'crane', 'rise', 'drop') else round(r.choice([-.09, -.05, 0, 0, .05, .1]) if not wide else r.choice([-.05, 0, .07, .13, .18]) if not plan else r.choice([.08, .14, .2]), 3)
        q['roll'] = 0 if m in ('hero', 'high') or r.random() < .62 or plan else round(r.choice([-1, 1]) * r.uniform(.012, .035), 3)
        if fm['set'] and fm['set'][1] in ('fire', 'doom') and m == 'push' and r.random() < .5: q['roll'] = round(r.choice([-1, 1]) * r.uniform(.03, .07), 3)
        fx = FIX.get(s['id'], {}).get('short' if SHORT and 'short' in FIX.get(s['id'], {}) else 'q', [])
        if i < len(fx) and fx[i]: q.update(fx[i])
        L.append({k: v for k, v in q.items() if v != 0 or k in ('t0',)}); prev = q; stat[q['m']] = stat.get(q['m'], 0) + 1
    res[s['id']] = L
json.dump(res, open(sys.argv[2], 'w'), separators=(',', ':')); D = [q['t1'] - q.get('t0', 0) for v in res.values() for q in v]
print(len(D), 'set-ups, mean', round(sum(D) / len(D), 2), 's, longest', round(max(D), 2), stat)
