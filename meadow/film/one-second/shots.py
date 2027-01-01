"""python3 shots.py <kit folder> [names ...]  writes the shot files (all, or the named ones) and the list for the sound mixer."""
import json, os, sys, hashlib
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import place
from place import *
GAPS = {}
COLOUR = dict(teller=(255, 255, 255, 255), you=(255, 214, 120, 255), mum=(255, 178, 160, 255), mila=(140, 212, 255, 255), abel=(200, 235, 150, 255))
def reel(kit):
    f = place.start(os.path.dirname(os.path.abspath(__file__)), kit)
    for a in ('act1', 'act2', 'act3', 'act4', 'act5'):
        if os.path.exists(f'{f.folder}/{a}.py'): __import__(a)
    from gaps import GAPS
    return f, Reel(f, GAPS, gap=.42, tail=5., stop=('stop1', 0), go=('end1', 1), gain=dict(mum1=1.4, mum3=1.6, mum4=1.3))
def one(job):
    kit, name = job; global R
    if 'R' not in globals(): R = reel(kit)[1]
    c = next(c for c in R.cuts if c['name'] == name); file = R.film.build + f'/shots/{name}.bin'
    try: s = R.make(c, COLOUR); s.write(file)
    except Exception as e: import traceback; return name, None, traceback.format_exc(limit=-3)
    return name, s.sound, None
if __name__ == '__main__':
    kit = sys.argv[1]; want = sys.argv[2:]; f, r = reel(kit); names = [c['name'] for c in r.cuts]; pick = [n for n in names if not want or any(n == w or (w.endswith('*') and n.startswith(w[:-1])) for w in want)]
    with ProcessPoolExecutor(3) as ex: res = list(ex.map(one, [(kit, n) for n in pick]))
    bad = [(n, e) for n, s, e in res if e]; [print('FAILED', n, e) for n, e in bad]; sf = f.build + '/sounds.json'; snd = json.load(open(sf)) if os.path.exists(sf) else {}; snd.update({n: s for n, s, e in res if not e}); json.dump(snd, open(sf, 'w'))
    json.dump([dict(name=c['name'], start=c['start'], dur=c['dur']) for c in r.cuts], open(f.build + '/cut.json', 'w'), indent=0)
    json.dump(r.cues([snd.get(n, []) for n in names], dict(mum1='radio', mum3='radio', mum4='radio')), open(f.build + '/cues.json', 'w')); d = [c['dur'] for c in r.cuts]; print(f'{len(names)} pictures, {len(pick)} written, {r.dur / 60:.2f} minutes, longest {max(d):.1f} s ({names[int(np.argmax(d))]})')
    if bad: sys.exit(1)
