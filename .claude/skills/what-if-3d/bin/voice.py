"""Voice each shot's line and time every word.
Your own recording wins: put it at <episode>/vo/<shot id>.wav (or .mp3/.m4a). Otherwise a free local AI voice reads the line."""
import sys, os, json, re, subprocess, hashlib, difflib, urllib.request
import numpy as np, soundfile as sf
os.environ.setdefault('HF_HUB_DISABLE_XET', '1')  # plain HTTPS download works behind more firewalls
ep = sys.argv[1]; arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
B = f'{ep}/build'; os.makedirs(f'{B}/vo', exist_ok=True); D = json.load(open(f'{B}/lines.json')); SR = 24000
voice = arg('--voice', D['voice'].get('name', 'am_michael')); speed = float(arg('--speed', D['voice'].get('speed', 1.08)))
C = os.environ.get('WHATIF_MODELS', os.path.expanduser('~/.cache/what-if-3d')); os.makedirs(C, exist_ok=True)
kok = wh = None
def tts(text, voice, speed):
    global kok
    if kok is None:
        from kokoro_onnx import Kokoro
        for f in ('kokoro-v1.0.onnx', 'voices-v1.0.bin'):
            if not os.path.exists(f'{C}/{f}'):
                print('Downloading', f); urllib.request.urlretrieve(f'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/{f}', f'{C}/{f}.part'); os.rename(f'{C}/{f}.part', f'{C}/{f}')
        kok = Kokoro(f'{C}/kokoro-v1.0.onnx', f'{C}/voices-v1.0.bin')
    a, sr = kok.create(text, voice=voice, speed=speed, lang='en-us'); assert sr == SR; return a
def trim(a):
    e = np.abs(a); on = np.where(e > .012 * max(1e-6, e.max()) + .002)[0]
    return a[max(0, on[0] - 600):on[-1] + 1800] if len(on) else a
norm = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
def guess(words, dur):
    L = [len(w) + 2 + (4 if re.search(r'[.,!?]$', w) else 0) for w in words]; T = sum(L); t = 0; o = []
    for w, l in zip(words, L): o.append([t, t + l / T * dur]); t += l / T * dur
    return o
def align(a, words, dur):
    """Match the script's words to what the recogniser heard; fill gaps by interpolation."""
    global wh
    try:
        if wh is None:
            from faster_whisper import WhisperModel
            wh = WhisperModel('base.en', device='cpu', compute_type='int8', download_root=C)
        import scipy.signal as ss
        seg, _ = wh.transcribe(ss.resample_poly(a, 2, 3).astype(np.float32), word_timestamps=True, language='en', initial_prompt=' '.join(words)); heard = [(norm(w.word), w.start, w.end) for s in seg for w in s.words]
    except Exception as e:
        print('  word timing fell back to an estimate:', str(e)[:90]); return guess(words, dur)
    out = [None] * len(words); m = difflib.SequenceMatcher(None, [norm(w) for w in words], [h[0] for h in heard], autojunk=False)
    for b in m.get_matching_blocks():
        for i in range(b.size): out[b.a + i] = [float(heard[b.b + i][1]), float(heard[b.b + i][2])]
    i = 0
    while i < len(out):
        if out[i] is None:
            j = i
            while j < len(out) and out[j] is None: j += 1
            s = out[i - 1][1] if i else 0; e = out[j][0] if j < len(out) else dur
            for k, (x, y) in enumerate(guess(words[i:j], max(.05, e - s))): out[i + k] = [s + x, s + y]
            i = j
        else: i += 1
    return out
T = {}
for l in D['lines']:
    id, spoken, say = l['id'], l['spoken'] if 'spoken' in l else l['say'], l['say']; vn = l.get('voice') or voice; vs = float(l.get('speed') or speed); acted = f'{B}/acted/{id}.wav' if l.get('beats') and os.path.exists(f'{B}/acted/{id}.wav') else None
    own = next((f'{ep}/vo/{id}.{x}' for x in ('wav', 'mp3', 'm4a') if os.path.exists(f'{ep}/vo/{id}.{x}')), None) or acted; w = f'{B}/vo/{id}.wav'
    key = hashlib.md5((hashlib.md5(open(own, 'rb').read()).hexdigest() if own else f'{spoken}{vn}{vs}').encode() + say.encode()).hexdigest(); j = f'{B}/vo/{id}.json'
    if os.path.exists(j) and os.path.exists(w) and json.load(open(j))['key'] == key: T[id] = json.load(open(j)); continue
    if own: a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', own, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
    else: a = tts(spoken, vn, vs)
    a = trim(np.array(a)); a = a / max(1e-6, np.abs(a).max()) * .85; sf.write(w, a, SR); dur = len(a) / SR; words = say.split(); al = align(a, words, dur)
    n = SR // 24; amp = [float(np.sqrt(np.mean(a[i:i + n] ** 2))) for i in range(0, len(a), n)]; mx = max(amp) or 1
    T[id] = dict(key=key, dur=dur, words=[dict(w=x, s=round(s, 3), e=round(e, 3)) for x, (s, e) in zip(words, al)], amp=[round(min(1, x / mx * 1.2), 2) for x in amp]); json.dump(T[id], open(j, 'w'))
    print(f'{id:14s} {dur:5.2f}s  {"acted" if own and own == acted else "your recording" if own else vn}')
json.dump(T, open(f'{B}/timing.json', 'w')); print(f'Voice total {sum(x["dur"] for x in T.values()):.1f}s')
