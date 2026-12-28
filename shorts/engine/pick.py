"""Choose real recordings: python engine/pick.py [name ...]   (run in .cache/ear, reads engine/recordings.txt)
For each name: search FSD50K (public domain only), download the candidates, trim to the event, let earshot listen and rank them,
keep up to 3 good takes in engine/recordings.json. A name with no good match stays an earshot-made sound."""
import sys, os, json, re, time, numpy as np, soundfile as sf
from concurrent.futures import ThreadPoolExecutor
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, root + '/engine'); import fsd
os.environ.setdefault('HF_HUB_DISABLE_XET', '1'); from earshot import api
RP = root + '/engine/recordings.json'; REC = json.load(open(RP)) if os.path.exists(RP) else {}; tmp = root + '/.cache/rec/trim/'; os.makedirs(tmp, exist_ok=True); os.makedirs(fsd.rec, exist_ok=True)
rows = [[q.strip() for q in l.split('|')] for l in open(root + '/engine/recordings.txt') if l.strip() and l[0] != '#']; rows = [r for r in rows if (r[0] in sys.argv[1:] if len(sys.argv) > 1 else r[0] not in REC)]
def cand(q):
    if re.fullmatch(r'[\d ]+', q): return q.split()
    ws = q.split(); h = []
    for k, m in fsd.META.items():
        if 'publicdomain/zero' not in m['license']: continue
        t, g, l = m['title'].lower(), ' '.join(m['tags']).lower(), fsd.LAB.get(k, '').lower().replace('_', ' ')
        if all(w in t + ' ' + g + ' ' + l for w in ws): h.append((sum(3 * (w in l) + 2 * (w in t) + (w in g) for w in ws) - .5 * l.count(',') - .02 * len(t) - 6 * any(z in t + g for z in ('synth', '8bit', '8-bit', 'game', 'reverb', 'distort')), k))
    return [k for n, k in sorted(h, reverse=True)[:9]]
def trim(k, secs):
    x, r = sf.read(f'{fsd.rec}{k}.wav', always_2d=True); m = x.mean(1); h = r // 100; e = 20 * np.log10(np.sqrt((m[:len(m) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-6); top = np.percentile(e, 99.5)
    if secs == 'b':
        w = min(len(e), 1400)
        if w < 500: return None
        a = min(range(0, len(e) - w + 1, 50), key=lambda i: e[i:i + w].std() - .1 * e[i:i + w].mean()); return a / 100, (a + w) / 100
    s = float(secs); w = int(s * 100); on = [i for i in range(len(e)) if e[i] > top - 12 and (i < 6 or e[max(0, i - 8):max(1, i - 2)].mean() < e[i] - 9)]; a = max(0, (on[0] if on else int(np.argmax(e > top - 18))) - 2)
    while a > 0 and e[a - 1] > top - 34 and e[a - 1] < e[a] + 1 and a > on[0] - 25 if on else False: a -= 1
    z = a + w; quiet = [i for i in range(a + 15, min(len(e) - 25, a + w)) if (e[i:i + 25] < top - 32).all()]; z = min(z, len(e), quiet[0] + 5 if quiet else z)
    if e[:].min() > top - 14 and secs != 'b': return None  # nothing but noise around it
    return a / 100, max(z / 100, a / 100 + .12)
def one(row):
    n, secs, q, d = row; ks = cand(q); ok = []
    for k in ks:
        try:
            fsd_get = f'{fsd.rec}{k}.wav'
            fsd.get(k)
            t = trim(k, secs)
            if not t: continue
            x, r = sf.read(fsd_get, always_2d=True); x = x[int(t[0] * r):int(t[1] * r)]; clip = (np.abs(x) > .995).mean(); 
            if clip > .004: continue
            f = f"{tmp}{n.replace('/', '_')}__{k}.wav"; sf.write(f, x, r); ok.append((f, k, t))
        except (Exception, SystemExit) as err: print('  skip', n, k, str(err)[:80])
    return row, ok
if __name__ == '__main__':
    with ThreadPoolExecutor(1) as ex:
        for (n, secs, q, d), ok in ex.map(one, rows):
            if not ok: print(f'{n}: nothing usable'); continue
            R = api.rank([f for f, _, _ in ok], d); L = R.get('ranked') or R.get('results') or R.get('files') or R; by = {os.path.basename(f): (k, t) for f, k, t in ok}; good = []
            for r in L:
                z = r.get('z', 0); b = os.path.basename(r.get('path') or r.get('file') or r.get('name'))
                if z >= 2.6 and (not good or z > good[0][0] - 1.6): good.append((z, b))
            good = good[:1 if secs == 'b' else 3]
            print(f"{n}: " + (', '.join(f'{by[b][0]} z{z:.1f} {by[b][1][1] - by[b][1][0]:.1f}s' for z, b in good) or f"no good match (best z {max(r.get('z', 0) for r in L):.1f})"), flush=True)
            if good: REC[n] = {'takes': [dict(file=f'fsd/{by[b][0]}.wav', trim=by[b][1], title=fsd.META[by[b][0]]['title'], by=fsd.META[by[b][0]]['uploader'], licence='CC0 1.0', page=f'https://freesound.org/s/{by[b][0]}/', match=round(z, 1)) for z, b in good]}; json.dump(REC, open(RP, 'w'), indent=1)
