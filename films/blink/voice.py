"""Voices for the film. Needs an ElevenLabs account; RAW = folder for the recordings as they come back.
  RAW=… python voice.py plan            what would be sent, and its cost
  RAW=… python voice.py make [k …]      record (everything, or chunk numbers); existing takes are kept, `k:b` records take b
  RAW=… python voice.py cut             recordings -> voice/line/<id>.flac + voice/units.json
  python voice.py time                  voice/units.json + script.txt -> timeline.json"""
import json, re, os, sys, base64, subprocess, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RAW = os.environ.get('RAW', ''); FF = os.environ.get('FFMPEG', 'ffmpeg'); SR = 44100
VOICE = dict(N='zfc8CJQpe8Kqyl0vvCzo', BIX='TX3LPaxmHKxFdv7VOQHJ', KADE='SOYHLrjzK2X1ezoPC6cr', POPS='pqHfZKP75CvOlQylNhV4', SAND='N2lVS1w4EtoT3dr4eOWO', DAD='iP95p4xoKVk53GoZ742B')
def parse():
    S = []; ch = 0; title = ''
    for l in open(f'{H}/script.txt'):
        m = re.match(r'^## (\d+) (.*)$', l)
        if m: ch, title = int(m[1]), m[2]; continue
        m = re.match(r'^(\w+) \| (.*)$', l)
        if not m: continue
        P = []; 
        for i, p in enumerate(m[2].split(' / ')):
            b = re.match(r'^\[([\d.]+)\]$', p)
            if b: P.append(dict(beat=float(b[1]))); continue
            w = re.match(r'^([A-Z]+): (.*)$', p); who, raw = (w[1], w[2]) if w else ('N', p)
            P.append(dict(id=f'{m[1]}_{i}', who=who, raw=raw, text=re.sub(r'\([^)]*\) ?', '', raw).strip()))
        S.append(dict(id=m[1], ch=ch, P=P))
    return S
def chunks():
    C = []; cur = []; n = 0; key = None; S = parse()
    for s in S:
        for p in s['P']:
            if 'beat' in p or p['who'] != 'N': continue
            k = s['ch']
            if cur and (k != key or n + len(p['raw']) > 800): C.append(('N', cur)); cur = []; n = 0
            key = k; cur.append((s['id'], p)); n += len(p['raw']) + 2
    C.append(('N', cur))
    for w in VOICE:
        if w != 'N': C.append((w, [(s['id'], p) for s in S for p in s['P'] if p.get('who') == w]))
    return C
tags = lambda x: re.sub(r'\(([^)]*)\)', r'[\1]', x)
def text(c): # lines of one shot stay in one paragraph
    o = ''; last = None
    for sid, p in c: o += ('' if last is None else ' ' if sid == last else '\n\n') + tags(p['raw']); last = sid
    return o
def make(k, take='a'):
    who, c = chunks()[k]; f = f'{RAW}/{k:02d}{take}'
    if os.path.exists(f + '.json'): return f'{k}{take} already there'
    body = dict(text=text(c), model_id='eleven_v4', voice_settings=dict(stability=.5 if take in 'ac' else .35))
    q = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICE[who]}/with-timestamps?output_format=mp3_44100_128', json.dumps(body).encode(), {'content-type': 'application/json'})
    try: r = urllib.request.urlopen(q, timeout=170)
    except urllib.error.HTTPError as e: return f'{k} {e.code} {e.read()[:300]}'
    d = json.load(r); open(f + '.mp3', 'wb').write(base64.b64decode(d.pop('audio_base64'))); d['sent'] = body['text']; json.dump(d, open(f + '.json', 'w')); return f"{k}{take} {who} {len(body['text'])} chars, cost {r.headers.get('character-cost')}"
def load(f): return np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
def cut():
    import soundfile as sf
    os.makedirs(f'{H}/voice/line', exist_ok=True); T = json.load(open(f'{RAW}/takes.json')) if os.path.exists(f'{RAW}/takes.json') else {}; fix = json.load(open(f'{RAW}/fix.json')) if os.path.exists(f'{RAW}/fix.json') else {}; U = {}; VI = {}; n = SR // 200
    for k, (who, c) in enumerate(chunks()):
        f = f'{RAW}/{k:02d}{T.get(str(k), "a")}'; d = json.load(open(f + '.json')); a = d['alignment']; ch, t0, t1 = a['characters'], a['character_start_times_seconds'], a['character_end_times_seconds']; x = load(f + '.mp3'); e = np.array([np.sqrt((x[j:j + n] ** 2).mean()) for j in range(0, len(x) - n, n)]); e = np.convolve(e, np.ones(3) / 3, 'same'); top = np.percentile(e, 95)
        keep = []; dep = 0
        for j, q in enumerate(ch):
            if q == '[': dep += 1
            if not dep and q != '\n': keep.append(j)
            if q == ']': dep -= 1
        txt = ''.join(ch[j] for j in keep); pos = 0; row = []
        for sid, p in c:
            st = [0] + [m.end() for m in re.finditer(r'(?:\.\.\.|[.?!])\s+', p['text'])]; st = [v for v in st if v < len(p['text'])]
            for v, w in zip(st, st[1:] + [len(p['text'])]):
                s = p['text'][v:w].strip(); z = txt.index(s, pos); assert z - pos < 8, (p['id'], s, txt[pos:pos + 30]); pos = z + len(s); row.append([p['id'], v, s, float(t0[keep[z]]), float(t1[keep[pos - 1]])])
        cuts = [max(0, row[0][3] - .12)]
        for u, v in zip(row, row[1:]):
            lo, hi = max(u[4] - .12, u[3] + .1), 0; hi = max(v[3] + .06, lo + .05); A, B = int(lo * 200), max(int(hi * 200), int(lo * 200) + 2); g = e[A:B]; m = np.where(g <= max(g.min() * 1.6, 1e-4))[0]; cuts.append((A + m[len(m) // 2]) / 200)
        cuts.append(len(x) / SR); r0 = []
        for u, a0, a1 in zip(row, cuts, cuts[1:]):
            if u[0] + f':{u[1]}' in fix: a0, a1 = fix[u[0] + f':{u[1]}']
            g = e[int(a0 * 200):int(a1 * 200)]; on = np.where(g > max(.004, .014 * top))[0]
            if not len(on): print('QUIET', k, u, round(a0, 2), round(a1, 2)); on = np.array([0, max(1, len(g) - 1)])
            r0.append([u[0], u[1], u[2], a0 + max(0, on[0] / 200 - .04), min(a1, a0 + on[-1] / 200 + .1)])
        allr = np.sqrt((x[abs(x) > .02] ** 2).mean())
        for id_ in dict.fromkeys(r[0] for r in r0):
            us = [r for r in r0 if r[0] == id_]; A, B = us[0][3], us[-1][4]; y = x[int(A * SR):int(B * SR)].copy(); y[:260] *= np.linspace(0, 1, 260); y[-1100:] *= np.linspace(1, 0, 1100); sf.write(f'{H}/voice/line/{id_}.flac', y, SR); m = abs(y) > .02; rr = float(np.sqrt((y[m] ** 2).mean())) if m.any() else .05
            U[id_] = dict(k=k, a=round(A, 3), d=round(B - A, 3), g=round(float(np.clip((rr / allr) ** .45, .72, 1.25)), 2), s=[round(r[3] - A, 3) for r in us], e=[round(r[4] - A, 3) for r in us])
        if who != 'N':   # mouth shapes for the cast, from the letter times
            M = {**{q: 'A' for q in 'a'}, **{q: 'E' for q in 'e'}, **{q: 'I' for q in 'iy'}, **{q: 'O' for q in 'o'}, **{q: 'U' for q in 'uw'}, **{q: 'M' for q in 'mbp'}, **{q: 'F' for q in 'fv'}, **{q: 'C' for q in 'cdghjklnqrstxz'}}
            for id_ in dict.fromkeys(r[0] for r in r0):
                A, B = U[id_]['a'], U[id_]['a'] + U[id_]['d']; V = []
                for j in keep:
                    if A - .02 <= t0[j] < B and ch[j].lower() in M: V.append([round(t0[j] - A, 3), M[ch[j].lower()], round(min(.2, t1[j] - t0[j]), 3)])
                VI[id_] = V
    json.dump(VI, open(f'{H}/voice/vis.json', 'w'), separators=(',', ':')); json.dump(U, open(f'{H}/voice/units.json', 'w'), separators=(',', ':')); print(len(U), 'lines', round(sum(u['d'] for u in U.values())), 's')
def time():
    U = json.load(open(f'{H}/voice/units.json')); S = parse(); pace = json.load(open(f'{H}/pace.json')) if os.path.exists(f'{H}/pace.json') else {}; out = []; t = .35; prev = None; fr = lambda v: round(v * 24) / 24; E = []; rows = []
    for s in S:
        for p in s['P']:
            extra = pace.get(p.get('id', ''), 0)
            if 'beat' in p:
                E.append((s, dict(beat=p['beat']), t, p['beat'])); t += p['beat']; prev = None; continue
            u = U[p['id']]
            if prev is not None:
                q = U[prev['id']]; same = prev['who'] == p['who'] and q['k'] == u['k']; gap = min(.5, max(.14, u['a'] - q['a'] - q['d'])) if same else .3
                if prev['text'].endswith('...'): gap = max(gap, .38)
                t += gap
            t += extra; E.append((s, p, t, u['d'])); t += u['d']; prev = p
    for s in S:
        ev = [e for e in E if e[0] is s]; rows.append((s, ev))
    st = [0.]
    for (s0, a), (s1, b) in zip(rows, rows[1:]): end = a[-1][2] + a[-1][3]; beg = b[0][2]; st.append(fr(max(min(beg - .07, beg), end) if beg - end < .07 else beg - .07))
    dur = fr(E[-1][2] + E[-1][3])
    for i, (s, ev) in enumerate(rows):
        a, b = st[i], st[i + 1] if i + 1 < len(st) else dur; L = []; B = []
        for _, p, x, d in ev:
            if 'beat' in p: L.append(dict(t=round(x - a, 3), d=d)); B.append(round(x - a, 3)); continue
            u = U[p['id']]; L.append(dict(t=round(x - a, 3), d=d, id=p['id'], who=p['who'], text=p['text'])); B += [round(x - a + q, 3) for q in u['s']]
        out.append(dict(id=s['id'], ch=s['ch'], t=round(a, 4), d=round(b - a, 4), L=L, B=B))
    json.dump(dict(dur=dur, shots=out), open(f'{H}/timeline.json', 'w'), separators=(',', ':')); ch = {}
    for s in out: ch[s['ch']] = ch.get(s['ch'], 0) + s['d']
    print('total', f'{dur // 60:.0f}:{dur % 60:04.1f}', len(out), 'shots', {k: round(v) for k, v in ch.items()})
def envs():
    import soundfile as sf
    E = {}
    for s in parse():
        for p in s['P']:
            if 'text' in p: x, sr = sf.read(f"{H}/voice/line/{p['id']}.flac", dtype='float32'); n = sr // 12; r = [float(np.sqrt((x[i:i + n] ** 2).mean())) for i in range(0, len(x), n)]; m = max(np.percentile(r, 92), 1e-4); E[p['id']] = ''.join(str(int(min(9, 9.5 * max(0, v / m - .12)))) for v in r)
    json.dump(E, open(f'{H}/voice/env.json', 'w')); print(len(E), 'envelopes')
if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'plan':
        for k, (w, q) in enumerate(chunks()): print(k, w, q[0][0], q[-1][0], len(text(q)))
        print(sum(len(text(q)) for _, q in chunks()) * .4, 'credits')
    if c == 'make':
        J = [(int(a.split(':')[0]), (a.split(':') + ['a'])[1]) for a in sys.argv[2:]] or [(k, 'a') for k in range(len(chunks()))]
        with ThreadPoolExecutor(3) as ex: [print(r, flush=True) for r in ex.map(lambda j: make(*j), J)]
    if c == 'cut': cut()
    if c == 'time': time(); envs()
