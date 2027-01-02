"""Subtitles from the timeline: python srt.py film.srt            (whole film)
                            python srt.py teaser.srt l19 l32   (one stretch, starting at 0)"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(f'{H}/timeline.json')); SH = {s['id']: s for s in T['shots']}; W = {'BIX': 'BIX', 'KADE': 'KADE', 'MIRA': 'MIRA', 'GOR': 'GOR', 'PELL': 'PELL', 'PELL2': 'PELL', 'HEAD': 'HEADMASTER', 'WREN': 'WREN'}
WH = {'c13': '[Wren whistles five notes]', 'c16': '[You whistle. Nobody answers.]', 'm19': '[a whistle, five notes]', 'o18': '[the Hollow whistles]', 'o22': '[you whistle back]', 'o27': '[a burst of gold]'}
a, b = (SH[sys.argv[2]]['t'], SH[sys.argv[3]]['t'] + SH[sys.argv[3]]['d']) if len(sys.argv) > 3 else (0, T['dur']); out = []
NARR = json.load(open(f'{H}/voice/narrator.json')) if os.path.isdir(f'{H}/voice/narrator') else {}
def wrap(x):
    if len(x) <= 42: return x
    w = x.split(); k = min(range(1, len(w)), key=lambda i: abs(len(' '.join(w[:i])) - len(' '.join(w[i:]))) - (6 if w[i - 1][-1] in '.,?!' else 0)); return ' '.join(w[:k]) + '\n' + ' '.join(w[k:])
for s in T['shots']:
    if s['id'] in WH: out.append([s['t'] + .1, s['t'] + min(s['d'], 3.5), WH[s['id']]])
    for l in s['L']:
        if 'text' not in l: continue
        n_ = NARR.get(l['id']); l = {**l, 't': n_['t'], 'd': n_['d']} if n_ else l; x, t, d = l['text'], s['t'] + l['t'], l['d']; parts = [x] if len(x) <= 80 else re.split(r'(?<=[.?!])\s+', x); n = sum(map(len, parts)); u = t
        c = [t + c_ for c_, k in n_['cues'] if k in [x.find(p) for p in parts]] if n_ else []
        for i, p in enumerate(parts): u = c[i] if len(c) == len(parts) else u; e = (c[i + 1] if i + 1 < len(c) else t + d) if len(c) == len(parts) else u + d * len(p) / n; out.append([u, e + .25, wrap((W[l['who']] + ': ' if l['who'] in W and i == 0 else '') + p)]); u = e
out = [[max(0, t0 - a), min(b, t1) - a, x] for t0, t1, x in out if a <= t0 < b]; out.sort()
for k in range(len(out) - 1): out[k][1] = min(out[k][1], out[k + 1][0])
f = lambda s: (lambda m: f'{m // 3600000:02d}:{m // 60000 % 60:02d}:{m // 1000 % 60:02d},{m % 1000:03d}')(int(round(s * 1000))); open(sys.argv[1], 'w').write('\n'.join(f'{k + 1}\n{f(x[0])} --> {f(x[1])}\n{x[2]}\n' for k, x in enumerate(out))); print(len(out), 'cues; shortest', round(min(x[1] - x[0] for x in out), 2), 's; longest line', max(len(q) for x in out for q in x[2].split('\n')))
