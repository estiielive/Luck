"""The sound library: real recordings, all CC0 (public domain, no credit needed, fine for monetised videos).
They come from the FSD50K dataset, a published selection of Freesound clips.
  sfx.py find door creak              search the 15,000 free clips by title
  sfx.py add creak 390124 .2 1.1      save clip 390124, from .2 s, 1.1 s long, as the effect `creak`
  sfx.py build <list>                 rebuild many at once (one `add` per line)
  sfx.py list                         what is in the kit"""
import sys, os, re, json, subprocess
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'); TMP = os.environ.get('SFX_CACHE') or os.path.expanduser('~/.cache/whatif-sfx'); SR = 48000
URL = 'https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/'; MAN = f'{KIT}/kit.json'
def fetch(remote, local):
    if not os.path.exists(local): os.makedirs(os.path.dirname(local), exist_ok=True); subprocess.run(['curl', '-s', '-L', '-f', '-m', '120', '-o', local, URL + remote], check=True)
    return local
def info(): return {k: v for k, v in json.load(open(fetch('metadata/dev_clips_info_FSD50K.json', f'{TMP}/info.json'))).items() if 'publicdomain/zero' in v['license']}
def clip(i): x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', fetch(f'clips/dev/{i}.wav', f'{TMP}/{i}.wav'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float); return x
def env(x, ms=10): h = SR * ms // 1000; n = max(1, len(x) // h); return np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) if len(x) >= h else np.array([np.abs(x).max()])
def pitch(x):  # the note really played, whatever the title says
    e = env(x); a = int(e.argmax() * .01 * SR) + SR // 40; y = x[a:a + SR // 4]; y = y - y.mean(); w = y * np.hanning(len(y)); f = np.abs(np.fft.rfft(w, 1 << 18)); fr = np.fft.rfftfreq(1 << 18, 1 / SR); best = (0, 60)
    for m in np.arange(26, 100, .1):
        f0 = 440 * 2 ** ((m - 69) / 12); s = 0
        for k in range(1, 7):
            i = int(round(f0 * k / fr[1]));
            if i + 3 < len(f): s += np.log(1 + f[max(0, i - 3):i + 4].max() / f.max() * 60) / k ** .5; j = int(round(f0 * (k - .5) / fr[1])); s -= .75 * np.log(1 + f[max(0, j - 3):j + 4].max() / f.max() * 60) / k ** .5
        if s > best[0]: best = (s, m)
    return round(float(best[1]), 1)
def cook(name, i, start=None, dur=None, **o):
    x = clip(i); kind = o.get('kind') or ('loop' if name.startswith('amb_') else 'note' if '-' in name else 'fx')
    if o.get('rate'): n = int(len(x) / float(o['rate'])); x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
    if start is not None: x = x[int(float(start) * SR):]
    if dur: x = x[:int(float(dur) * SR)]
    lo = o.get('lo') or (25 if kind == 'note' else 60); x = sosfiltfilt(butter(2, float(lo), 'high', fs=SR, output='sos'), x)
    if o.get('hi'): x = sosfiltfilt(butter(2, float(o['hi']), 'low', fs=SR, output='sos'), x)
    e = env(x)
    if kind != 'loop':  # start exactly on the sound, so a cue lands on its frame
        k = int(np.argmax(e > e.max() * (.06 if kind == 'note' else .12))); a = max(0, k * SR // 100 - SR // 250); x = x[a:]; e = env(x); q = np.nonzero(e > e.max() * .004)[0]; x = x[:int((q[-1] + 2) * SR // 100)]
    m = {'kind': kind, 'id': int(i)}
    if kind == 'loop': x = x * .05 / np.sqrt((x ** 2).mean()); f = min(SR, len(x) // 4); r = np.sqrt(np.linspace(0, 1, f)); y = x[:-f].copy(); y[:f] = y[:f] * r + x[-f:] * r[::-1]; x = y; x *= min(1, .8 / np.abs(x).max())
    else:
        if kind == 'note': m['note'] = pitch(x); x = x[:int(float(o.get('max', 3.2)) * SR)]
        big = env(x, 40).max(); x = x * min(.24 / big, .92 / np.abs(x).max()); n = min(len(x), int((.25 if kind == 'note' else .05) * SR)); x[-n:] *= np.linspace(1, 0, n); x[:SR // 1000] *= np.linspace(0, 1, SR // 1000)
        if o.get('lead') or re.match(r'(whip|swoosh|swish|whoosh|riser)', name): m['lead'] = round(float(env(x).argmax() * .01), 3)
    sf.write(f'{KIT}/{name}.ogg', np.concatenate([x, np.zeros(200)]), SR, format='OGG', subtype='VORBIS'); return name, m
def main():
    c, a = (sys.argv[1:2] or ['help'])[0], sys.argv[2:]; os.makedirs(KIT, exist_ok=True); man = json.load(open(MAN)) if os.path.exists(MAN) else {}
    if c == 'find':
        r = []
        for k, v in info().items(): t = re.sub(r'[_-]', ' ', v['title'].lower()); g = str(v['tags']).lower(); s = sum((w.lower() in t) * 3 + (w.lower() in g) for w in a); (s >= len(a)) and r.append((-s, len(t), k, v['title'], re.sub(r'\s+', ' ', v['description'])[:80]))
        for _, _, k, t, d in sorted(r)[:20]: print(f'{k:>7}  {t[:48]:48s} {d}')
    elif c in ('add', 'build'):
        from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
        jobs = [l.split() for l in open(a[0]) if l.strip() and l[0] != '#'] if c == 'build' else [a]; J = [([w for w in j if '=' not in w], dict(w.split('=') for w in j if '=' in w)) for j in jobs]; I = info(); bad = [p[1] for p, _ in J if p[1] not in I]
        if bad: sys.exit(f'Not a free (CC0) clip: {bad}')
        with ThreadPoolExecutor(6) as ex: list(ex.map(lambda q: fetch(f'clips/dev/{q[0][1]}.wav', f'{TMP}/{q[0][1]}.wav'), J))
        with ProcessPoolExecutor(3) as ex:
            for n, m in [f.result() for f in [ex.submit(cook, *p, **o) for p, o in J]]: m.update(title=I[str(m['id'])]['title'], by=I[str(m['id'])]['uploader']); man[n] = m
        json.dump(dict(sorted(man.items())), open(MAN, 'w'), indent=0, ensure_ascii=False)
        with open(f'{KIT}/CREDITS.md', 'w') as f:
            f.write('# Sound kit\n\nEvery recording here is CC0 (public domain): free to use, also in paid and monetised videos, without credit. Listed so you can find the originals (freesound.org/s/<number>).\n\n| sound | original | by | number |\n|---|---|---|---|\n'); [f.write(f"| {n} | {m['title'].replace('|', '/')} | {m['by']} | {m['id']} |\n") for n, m in sorted(man.items())]
        print(len(J), 'saved in', os.path.normpath(KIT))
    elif c == 'list': print('effects   ', ' '.join(n for n, m in man.items() if m['kind'] == 'fx')); print('ambiences ', ' '.join(n[4:] for n, m in man.items() if m['kind'] == 'loop')); print('players   ', ' '.join(sorted({n.split('-')[0] for n, m in man.items() if m['kind'] == 'note'})))
    else: print(__doc__)
if __name__ == '__main__': main()
