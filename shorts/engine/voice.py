"""script.json -> build/voice.wav + build/timing.json (line starts and per-word times)."""
import json, sys, re, difflib, os
import numpy as np, sherpa_onnx as so, soundfile as sf
from scipy.signal import resample_poly
ep = sys.argv[1]; root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = root + '/.cache/'; out = ep + '/build'; os.makedirs(out, exist_ok=True)
S = json.load(open(ep + '/script.json'))
k = C + 'kokoro-multi-lang-v1_0/'
tts = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(
    kokoro=so.OfflineTtsKokoroModelConfig(model=k+'model.onnx', voices=k+'voices.bin',
        tokens=k+'tokens.txt', data_dir=k+'espeak-ng-data', lexicon=k+'lexicon-us-en.txt'), num_threads=4)))
z = C + 'sherpa-onnx-zipformer-small-en-2023-06-26/'
asr = so.OfflineRecognizer.from_transducer(encoder=z+'encoder-epoch-99-avg-1.onnx',
    decoder=z+'decoder-epoch-99-avg-1.onnx', joiner=z+'joiner-epoch-99-avg-1.onnx',
    tokens=z+'tokens.txt', num_threads=4)
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
audio, lines, t, sr = [], [], 0.0, 24000
for L in S['lines']:
    a = tts.generate(L.get('say', L['text']), sid=S['voice'], speed=S['speed'])
    x, sr = np.array(a.samples), a.sample_rate
    nz = np.where(np.abs(x) > 0.01)[0]; x = x[max(0, nz[0]-1700): nz[-1]+1200]
    st = asr.create_stream(); st.accept_waveform(16000, resample_poly(np.concatenate([np.zeros(9600), x, np.zeros(4800)]), 2, 3).astype('float32'))
    asr.decode_stream(st); heard = []
    for tok, ts in zip(st.result.tokens, st.result.timestamps):
        if tok.startswith((' ', '▁')) or not heard: heard.append([tok.strip(' ▁'), ts])
        else: heard[-1][0] += tok
    words = L['text'].split(); d = len(x)/sr; ts = [None]*len(words)
    m = difflib.SequenceMatcher(None, [norm(w) for w in words], [norm(h[0]) for h in heard], False)
    for b in m.get_matching_blocks():
        for i in range(b.size): ts[b.a+i] = max(0, heard[b.b+i][1]-0.44)
    ts[0] = 0.0; known = [i for i, v in enumerate(ts) if v is not None]
    for i in range(len(words)):
        if ts[i] is None:   # interpolate by position between known neighbours
            p = max(j for j in known if j < i); n = next((j for j in known if j > i), None)
            a0, b0, ni = ts[p], (ts[n] if n else d), (n if n else len(words))
            ts[i] = a0 + (b0-a0)*(i-p)/(ni-p)
    lines.append(dict(id=L['id'], start=t, end=t+d, words=[[w, round(t+v, 3)] for w, v in zip(words, ts)]))
    print(f"{t:6.2f} {d:5.2f} heard: {' '.join(h[0] for h in heard)}  matched {len(known)}/{len(words)}")
    g = L.get('gap', S['gap']); audio += [x, np.zeros(int(g*sr))]; t += len(x)/sr + int(g*sr)/sr
json.dump(dict(duration=round(t, 3), lines=lines), open(out+'/timing.json', 'w'), indent=1)
sf.write(out+'/voice.wav', np.concatenate(audio), sr); print('total', t)
