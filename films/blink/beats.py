"""Shots that cut inside a voice line ("Lightning. Ice."): find where each sentence starts in the recording and store it in timeline.json as `B` (the times T.l / T.at / T.cut and the sound cues count by).
  python beats.py      (after tools.mjs time)"""
import json, re, os, numpy as np, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(f'{H}/timeline.json')); SH = {s['id']: s for s in TL['shots']}; need = {}
for f in 'abcd':
    src = open(f'{H}/acts/{f}.js').read(); reg = src[src.index('register({'):]
    for m in re.finditer(r'^  (\w+): T => (.*?)(?=^  \w+: T => |^\}\);)', reg, re.M | re.S):
        if m[1] not in SH: continue
        b = m[2]; ids = [int(x) for c in re.findall(r'T\.cut\(([\d, ]+)\)', b) for x in c.split(',')] + [int(x) for x in re.findall(r'T\.(?:l|at)\((\d)\)', b)] + [int(x) for c in b.split('// ~')[1:] for x in re.findall(r'\bl(\d)\b', c)]
        need[m[1]] = max(ids + [0])
def split(text, comma): return [x for x in re.split(r'(?<=[.!?,])\s+' if comma else r'(?<=[.!?])\s+', text) if x]
def starts(l, comma):
    parts = split(l['text'], comma)
    if len(parts) < 2: return [0.]
    p = f"{H}/voice/{l['id']}.wav"; x, sr = sf.read(p if os.path.exists(p) else f"{H}/voice/flac/{l['id']}.flac"); n = sr // 100; e = np.array([np.sqrt((x[i:i + n] ** 2).mean()) for i in range(0, len(x) - n, n)]); e = np.convolve(e, np.ones(3) / 3, 'same'); q = e < .09 * np.percentile(e, 95); runs, i = [], 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if i > 3 and j < len(q) - 3 and j - i >= 3: runs.append((i / 100, j / 100))
            i = j
        else: i += 1
    w = np.cumsum([len(s) + 6 for s in parts]); want = [l['d'] * v / w[-1] for v in w[:-1]]; out = [0.]; used = set()
    from itertools import combinations
    k = len(want)
    if len(runs) < k: print('  few pauses in', l['id'], len(runs), 'for', k); return [0.] + [round(float(v), 3) for v in want]
    ok = [c for c in combinations(range(len(runs)), k) if all(runs[b][1] - runs[a][1] >= .3 for a, b in zip(c, c[1:])) and runs[c[0]][1] >= .25 and l['d'] - runs[c[-1]][1] >= .25]
    if not ok: return [0.] + [round(float(v), 3) for v in want]
    best = min(ok, key=lambda c: sum(abs(runs[i][1] - v) for i, v in zip(c, want)) - 1.6 * sum(runs[i][1] - runs[i][0] for i in c)); return [0.] + [round(runs[i][1], 3) for i in best]
HAND = {'a6': [.1, .42], 'm14': [.1, 1.85, 2.5, 3.15], 'o1': [.5, 2.57, 3.37, 4.19]}   # checked with speech recognition on every piece
n = 0
for k, s in SH.items():
    s.pop('B', None)
    if need.get(k, 0) < len(s['L']): continue
    for comma in (False, True):
        B = [round(l['t'] + v, 3) for l in s['L'] for v in (starts(l, comma) if 'text' in l else [0.])]
        if len(B) > need[k]: break
    B = HAND.get(k, B); s['B'] = B; n += 1; print(k, 'needs', need[k], 'has', len(B) - 1, [round(b, 2) for b in B], '' if len(B) > need[k] else 'XXXX', '' if len(B) == need[k] + 1 else '<', ' '.join(l.get('text', '[]') for l in s['L']))
json.dump(TL, open(f'{H}/timeline.json', 'w')); print(n, 'shots')
