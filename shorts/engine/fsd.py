"""Search FSD50K (51,000 real Freesound recordings, released by Freesound's own team, licence listed per clip).
python engine/fsd.py find "words" ["words" ...]     public-domain (CC0) clips whose title, tags or labels hold the words
python engine/fsd.py get ID [ID ...]                download them to .cache/rec/fsd/ID.wav"""
import sys, json, csv, re, os, time, subprocess
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d = root + '/.cache/fsd/'; rec = root + '/.cache/rec/fsd/'
META = {}; LAB = {}
for s in ('dev', 'eval') if os.path.exists(d + 'dev_clips_info_FSD50K.json') else ():
    for k, v in json.load(open(f'{d}{s}_clips_info_FSD50K.json')).items(): META[k] = dict(v, set=s)
    for r in csv.DictReader(open(f'{d}collection_{s}.csv')): LAB[r['fname']] = r['labels']
def get(k):
    f = f'{rec}{k}.wav'; os.makedirs(rec, exist_ok=True)
    if os.path.exists(f): return
    for st in [META[k]['set']] if k in META else ['dev', 'eval']:
        if not os.path.exists(f) and subprocess.run(['curl', '-sSLf', '-m', '60', '--retry', '2', '--retry-all-errors', '-A', 'shorts-maker/1.0', '-o', f'{rec}{k}.part', f'https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{st}/{k}.wav']).returncode == 0: os.replace(f'{rec}{k}.part', f)
    time.sleep(1)
    if not os.path.exists(f): sys.exit(f'could not download {k}')
if __name__ == '__main__':
    if sys.argv[1] == 'find':
        for q in sys.argv[2:]:
            ws = q.lower().split(); hits = []
            for k, m in META.items():
                if 'publicdomain/zero' not in m['license']: continue
                t, g, l = m['title'].lower(), ' '.join(m['tags']).lower(), LAB.get(k, '').lower().replace('_', ' '); n = sum(3 * (w in l) + 2 * (w in t) + (w in g) for w in ws)
                if all(w in t + ' ' + g + ' ' + l for w in ws): hits.append((n - .4 * l.count(',') - .01 * len(t), k, m['title'][:42], LAB.get(k, '')[:50]))
            print('##', q, len(hits)); [print('  ', k, '|', t, '|', l) for n, k, t, l in sorted(hits, reverse=True)[:8]]
    else:
        for k in sys.argv[2:]:
            get(k)
