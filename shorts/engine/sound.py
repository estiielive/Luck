"""Sound for a Short: python engine/sound.py episodes/<name>
Reads episodes/<name>/sound.txt and writes build/mix.wav (+ build/sound.json, the list of what was placed where).
  bed SOUND FROM TO DB            a quiet background, looped and faded, ducked under the voice
  music DB | music FILE DB        the bed of music (FILE: a name in engine/recordings.json; none: the built-in one)
  AT SOUND DB [*N] [~SECS] [@]    one effect. *N: a row of N; ~SECS: cut to that length (3 if not given); @: its loudest point sits on AT
AT, FROM, TO: a line id (its start), line/word, line/word#1 (the second one), each with +.2 or -.15 seconds, or `end`.
DB is measured against the voice: 0 is as loud as the voice, -8 is a clear effect, -14 is a detail, -24 is a background.
SOUND is an earshot design (`earshot sounds`), or a real recording listed under that name in engine/recordings.json."""
import sys, json, re, os, subprocess, hashlib, zlib, numpy as np, soundfile as sf
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import resample_poly, butter, sosfilt
ep = sys.argv[1].rstrip('/'); b = ep + '/build/'; SR = 48000; root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ear = root + '/.cache/ear/bin/earshot'
D = json.load(open(b + 'timing.json')); LN = {l['id']: l for l in D['lines']}; DUR = D['duration']; N = int(DUR * SR); norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
RP = root + '/engine/recordings.json'; REC = json.load(open(RP)) if os.path.exists(RP) else {}
def at(s):
    m = re.fullmatch(r"([a-z0-9]+)(?:/([a-z0-9']+)(?:#(\d+))?)?([+-][\d.]+)?", s); assert m, 'bad time ' + s
    l, w, n, o = m.groups(); o = float(o or 0)
    if l == 'end' and 'end' not in LN or l == 'finish': return DUR + o
    if not w: return LN[l]['start'] + o
    h = [q[1] for q in LN[l]['words'] if norm(q[0]) == w]; assert len(h) > int(n or 0), f'no word {w} in {l}'; return h[int(n or 0)] + o
def load(f):
    x, r = sf.read(f, always_2d=True); g = np.gcd(r, SR); x = resample_poly(x, SR // g, r // g, axis=0) if r != SR else x; return np.repeat(x, 2, 1) if x.shape[1] == 1 else x[:, :2]
def loud(x, win=.2):  # loudest stretch, in dB, on what the ear hears most
    y = sosfilt(butter(2, [150, 9000], 'band', fs=SR, output='sos'), x.mean(1)); k = max(1, min(len(y), int(win * SR))); c = np.cumsum(np.r_[0, y * y]); return 10 * np.log10(max(1e-12, (c[k:] - c[:-k]).max() / k))
cues, beds, music = [], [], [None, -13.]
for i, ln in enumerate(open(ep + '/sound.txt')):
    p = ln.split('#!')[0].split()
    if not p: continue
    if p[0] == 'bed': beds.append(dict(s=p[1], a=at(p[2]), b=at(p[3]), db=float(p[4])))
    elif p[0] == 'music': music = [p[1] if len(p) > 2 else None, float(p[-1])]
    else: c = dict(t=at(p[0]), s=p[1], db=float(p[2]), at=p[0]); [c.update(n=int(q[1:])) if q[0] == '*' else c.update(cut=float(q[1:])) if q[0] == '~' else c.update(peak=1) for q in p[3:]]; cues.append(c)
# make what is not a recording; a new take each time a sound comes back
seen, spec = {}, []
for c in cues + beds:
    k = seen[c['s']] = seen.get(c['s'], -1) + 1; r = REC.get(c['s'])
    if r: fs = r['takes'] if 'takes' in r else [r]; q = fs[k % len(fs)]; c['f'] = f"{root}/.cache/rec/{q['file']}"; os.path.exists(c['f']) or subprocess.run([sys.executable, root + '/engine/fsd.py', 'get', q['file'][4:-4]], check=True); c['trim'] = q.get('trim'); c['src'] = q['file']; continue
    o = dict(name=f"{c['s'].replace('/', '_')}_{k}_{c.get('n', 0)}", want=c['s'].replace('/', ' ').replace('_', ' '), sound=c['s'], seed=zlib.crc32(ep.encode()) % 900 + k)
    if c.get('n'): o['events'] = c['n']
    if 'a' in c: o['dur'] = min(30, max(4, round(c['b'] - c['a'] + 1, 1)))
    c['name'] = o['name']; spec.append(o)
if spec:
    j = json.dumps({'sounds': spec}); d = f"{root}/.cache/snd/{os.path.basename(ep)}-{hashlib.md5(j.encode()).hexdigest()[:8]}"
    if not os.path.exists(d + '/manifest.json'):
        os.makedirs(d, exist_ok=True); open(d + '.json', 'w').write(j); r = subprocess.run([ear, 'make', '--spec', d + '.json', '-o', d], capture_output=True, text=True); out = r.stdout + r.stderr
        if r.returncode: sys.exit(out[-1500:])
        [print('  note', l) for l in out.splitlines() if 'makes no' in l or 'not clean' in l]
    for c in cues + beds:
        if 'name' in c: c['f'] = f"{d}/{c['name']}.wav"
v, sr = sf.read(b + 'voice.wav'); v = resample_poly(v, SR // sr, 1); v = np.pad(v, (0, max(0, N - len(v))))[:N]; v = v / np.abs(v).max() * .8
fr = np.sqrt(np.convolve((v[:len(v) // 480 * 480].reshape(-1, 480) ** 2).mean(1), np.ones(20) / 20, 'same')); VL = 20 * np.log10(np.percentile(fr[fr > .02], 70))
sp = np.interp(np.arange(N), np.arange(len(fr)) * 480 + 240, np.convolve(np.clip(fr / .05, 0, 1), np.ones(25) / 25, 'same'))
fx = np.zeros((N + SR * 12, 2)); bg = np.zeros((N, 2)); fade = lambda x, a, z: x * np.minimum(1, np.minimum(np.arange(len(x)) / max(1, a * SR), (len(x) - np.arange(len(x))) / max(1, z * SR)))[:, None]
for c in cues:
    x = load(c['f']); 
    if c.get('trim'): x = x[int(c['trim'][0] * SR):int(c['trim'][1] * SR)]
    e = np.sqrt(np.maximum(0, uniform_filter1d(x.mean(1) ** 2, 240))); on = int(np.argmax(e > e.max() * .06)); x = x[max(0, on - 96):]; e = e[max(0, on - 96):]; pk = int(np.argmax(e)) if c.get('peak') else 0
    k = int(c.get('cut', 3) * SR) + pk; x = fade(x[:k], .002, min(.9 if len(x) > k else .25, min(len(x), k) / SR * .3))
    if 'src' in c and c.get('n', 1) > 1 and len(x) < .6 * SR:  # one recorded hit, wanted as a row
        g = int(.3 * SR); y = np.zeros((g * (c['n'] - 1) + len(x), 2)); [y.__setitem__(slice(g * i, g * i + len(x)), y[g * i:g * i + len(x)] + x * (1, .8, .95, .7)[i % 4]) for i in range(c['n'])]; x = y
    x = x * 10 ** ((VL + c['db'] - loud(x)) / 20); hot = np.abs(x).max(); x = np.tanh(x / .5) * .5 if hot > .35 else x; i = int(c['t'] * SR) - pk
    if i < 0: x = fade(x[-i:], .01, .05); i = 0
    i = min(i, N); x = x[:len(fx) - i]; fx[i:i + len(x)] += x; c['x'] = (i, x); c['len'] = round(len(x) / SR, 2); c['peakdb'] = round(20 * np.log10(hot + 1e-9), 1)
for c in beds:
    x = load(c['f']); a = max(0, int((c['a'] - .15) * SR)); n = min(N, int((c['b'] + .15) * SR)) - a
    if c.get('trim'): x = x[int(c['trim'][0] * SR):int(c['trim'][1] * SR)]
    if len(x) < n:  # loop with a soft seam
        s = int(min(.8 * SR, len(x) // 4)); y = np.zeros((n + len(x), 2)); i = 0; z = x.copy(); r = np.linspace(0, 1, s)[:, None] ** .5; z[:s] *= r; z[-s:] *= r[::-1]
        while i < n: y[i:i + len(z)] += z[:len(y) - i]; i += len(x) - s
        x = y
    x = fade(x[:n], .35, .35); x *= 10 ** ((VL + c['db'] - loud(x, 1.)) / 20); bg[a:a + len(x)] += x
if music[0]:
    q = REC[music[0]]; x = load(f"{root}/.cache/rec/{q['file']}"); t0 = int(q.get('start', 0) * SR); x = x[t0:]
    if len(x) < N:
        bar = q.get('loop'); L_ = int(bar * SR) if bar else len(x) - SR; s = min(SR // 20, L_ // 8); y = np.zeros((N + len(x), 2)); z = fade(x[:L_ + s], s / SR, s / SR); i = 0
        while i < N: y[i:i + len(z)] += z; i += L_
        x = y
    m = fade(x[:N], .02, 1.2)
else: subprocess.run([sys.executable, root + '/engine/mix.py', ep, 'music'], check=True); m = load(b + 'music.wav')[:N]
m = np.pad(m, ((0, N - len(m)), (0, 0))); m = m * 10 ** ((VL + music[1] - loud(m, 3.)) / 20)
low = np.stack([sosfilt(butter(1, 45, 'high', fs=SR, output='sos'), q) for q in (fx[:N] + bg).T], 1); hit = np.sqrt(np.maximum(0, uniform_filter1d((fx[:N].mean(1)) ** 2, 4800)))
mix = v[:, None] + (low - bg) * (1 - .22 * sp)[:, None] + bg * (1 - .4 * sp)[:, None] + m * (1 - .42 * sp)[:, None] * (1 - .35 * np.clip(hit / .1, 0, 1))[:, None]
def limit(x, top=.63): q = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)[:len(x) * 4].reshape(-1, 4).max(1); g = np.minimum(1, top / np.maximum(1e-9, q)); g = uniform_filter1d(minimum_filter1d(g, 481), 481); return x * g[:, None]
def lufs(x): sf.write(b + 'mix.wav', x, SR, subtype='FLOAT'); return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-hide_banner', '-i', b + 'mix.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
for c in cues:  # can it be heard? its loudest 0.1 s against everything else there, in three bands
    i, x = c.pop('x'); n = min(len(x), N - i); c['over'] = -99.
    if n < 480: continue
    for lo, hi in ((90, 500), (500, 2500), (2500, 9000)):
        q = butter(2, [lo, hi], 'band', fs=SR, output='sos'); own = sosfilt(q, x[:n].mean(1)) ** 2; al = sosfilt(q, mix[i:i + n].mean(1) - x[:n].mean(1)) ** 2; w = min(n, 4800); f = lambda v: uniform_filter1d(v, w)[w // 2:len(v) - w // 2 + 1:240] if len(v) > w else np.array([v.mean()]); o_, a_ = f(own), f(al)
        c['over'] = max(c['over'], round(float((10 * np.log10((o_ + 1e-10) / (a_ + 1e-7))).max()), 1))
    up = min(8, max(0, 3 - c['over']))  # lift a buried one, by 8 dB at most
    if up: y = np.tanh(x[:n] * 10 ** (up / 20) / .5) * .5; mix[i:i + n] += y - x[:n]; c['over'] = round(c['over'] + up, 1); c['db'] = round(c['db'] + up, 1)
pk = np.abs(mix).max(); gain = 0
for _ in range(3): L_ = lufs(limit(mix * 10 ** (gain / 20))); gain += -14 - L_
out = limit(mix * 10 ** (gain / 20)); L_ = lufs(out)
json.dump([dict(at=round(c['t'], 2), cue=c['at'], sound=c['s'], db=c['db'], over=c['over'], len=c['len'], made='recording' if 'src' in c else 'earshot', file=c.get('src')) for c in sorted(cues, key=lambda c: c['t'])], open(b + 'sound.json', 'w'), indent=0)
T = sorted(c['t'] for c in cues); busy = max(sum(1 for q in T if t <= q < t + 10) for t in T); clip = [c['at'] for c in cues if c['peakdb'] > 0]
print(f"{os.path.basename(ep)}: {len(cues)} effects ({sum('src' in c for c in cues)} recordings), {len(beds)} beds, most in 10 s: {busy}, voice {VL:.1f} dB, peak before limiting {pk:.2f}, gain {gain:.1f} dB, {L_:.1f} LUFS" + (', hot: ' + ' '.join(clip) if clip else '') + ''.join(f"\n  hard to hear: {c['at']} {c['s']} ({c['over']} dB)" for c in cues if c['over'] < 0) + ''.join(f"\n  maybe too loud: {c['at']} {c['s']} ({c['over']} dB)" for c in cues if c['over'] > 60))
