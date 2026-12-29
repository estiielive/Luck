"""Acted voices. Every line is recorded as emotional beats: same person, different feeling, several takes, best one kept.
  voices/<name>.flac is the reference that fixes who is speaking (made once from cast.<name>.design, reused by every episode).
  python act_voice.py <episode> [--takes 2]      reads build/lines.json, writes build/acted/<shot>.wav + .json"""
import os, sys, subprocess, json, glob, hashlib, time, re, difflib, warnings; warnings.filterwarnings('ignore')
C = os.environ.get('WHATIF_MODELS', os.path.expanduser('~/.cache/what-if-3d')); os.environ.setdefault('HF_HOME', C + '/hf'); os.environ.setdefault('HF_HUB_DISABLE_XET', '1')
import numpy as np, torch, soundfile as sf, librosa
ep = sys.argv[1]; arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
B = f'{ep}/build'; A = f'{B}/acted'; os.makedirs(A + '/beats', exist_ok=True); ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VD = ROOT + '/voices'; os.makedirs(VD, exist_ok=True)
D = json.load(open(f'{B}/lines.json')); SR = 24000; TAKES = int(arg('--takes', 2)); torch.set_num_threads(os.cpu_count() or 4)
def model(n):
    from huggingface_hub import snapshot_download; from qwen_tts import Qwen3TTSModel
    return Qwen3TTSModel.from_pretrained(snapshot_download(f'Qwen/Qwen3-TTS-12Hz-1.7B-{n}'), device_map='cpu', dtype=torch.bfloat16)
cast = D['cast']; missing = [k for k, v in cast.items() if v.get('design') and not os.path.exists(f'{VD}/{k}.flac')]
def f0(y):
    p, v, _ = librosa.pyin(y.astype(np.float32), fmin=50, fmax=520, sr=SR, frame_length=2048, hop_length=512); p = p[~np.isnan(p)]; return float(np.median(p)) if len(p) > 3 else 0.
if missing:
    m = model('VoiceDesign'); print('Designing voices:', ', '.join(missing), flush=True); torch.manual_seed(11)
    w, sr = m.generate_voice_design(text=[cast[k]['line'] for k in missing], instruct=[cast[k]['design'] for k in missing], language=['English'] * len(missing)); [sf.write(f'{VD}/{k}.flac', x, sr) for k, x in zip(missing, w)]; del m
need = [k for k in cast if os.path.exists(f'{VD}/{k}.flac') and not os.path.exists(f'{VD}/{k}.pt')]
if need:
    m = model('Base'); [torch.save(m.model.extract_speaker_embedding(sf.read(f'{VD}/{k}.flac')[0].astype(np.float32), SR), f'{VD}/{k}.pt') for k in need]; del m
emb = {k: torch.load(f'{VD}/{k}.pt') for k in cast if os.path.exists(f'{VD}/{k}.pt')}; ref = {k: f0(sf.read(f'{VD}/{k}.flac')[0]) for k in emb}
# ---- jobs: one per beat
J = []
for l in D['lines']:
    for i, b in enumerate(l['beats']): J.append(dict(id=l['id'], i=i, who=l['who'], text=b.get('spoken') or b['text'], how=b['how'], key=hashlib.md5(json.dumps([l['who'], b['text'], b.get('spoken'), b['how'], open(f'{VD}/{l["who"]}.flac', 'rb').read()[:4000].hex()]).encode()).hexdigest()[:14]))
norm = lambda s: re.sub(r'[^a-z0-9 ]', '', s.lower().replace('-', ' ')).split(); NUM = dict(zip('0 1 2 3 4 5 6 7 8 9 10 12 15 18 3am'.split(), 'zero one two three four five six seven eight nine ten twelve fifteen eighteen three am'.split()))
sv = wh = tts = None
def heard(y):
    global wh
    if wh is None:
        from faster_whisper import WhisperModel; wh = WhisperModel('base.en', device='cpu', compute_type='int8', download_root=C)
    return ' '.join(s.text for s in wh.transcribe(librosa.resample(y.astype(np.float32), orig_sr=SR, target_sr=16000), language='en', beam_size=1, condition_on_previous_text=False)[0])
def ident(y):
    global sv
    from transformers import AutoFeatureExtractor, WavLMForXVector
    if sv is None: sv = (AutoFeatureExtractor.from_pretrained('microsoft/wavlm-base-plus-sv'), WavLMForXVector.from_pretrained('microsoft/wavlm-base-plus-sv').eval())
    with torch.no_grad(): return torch.nn.functional.normalize(sv[1](**sv[0](librosa.resample(y.astype(np.float32), orig_sr=SR, target_sr=16000), sampling_rate=16000, return_tensors='pt')).embeddings[0], dim=0)
def trim(y):
    e = np.convolve(np.abs(y), np.ones(480) / 480, 'same'); on = np.where(e > .035 * e.max() + .0015)[0]; return y[max(0, on[0] - 700):on[-1] + 2200] if len(on) else y
idref = {}
def score(j, y):
    if j['who'] not in idref: idref[j['who']] = ident(sf.read(f'{VD}/{j["who"]}.flac')[0])
    a, b = [NUM.get(w, w) for w in norm(j['text'])], [NUM.get(w, w) for w in norm(heard(y))]; w = difflib.SequenceMatcher(None, ' '.join(a), ' '.join(b)).ratio(); s = float(ident(y) @ idref[j['who']]) if len(y) > SR * .5 else .8; p = f0(y) / max(ref[j['who']], 1); pit = max(0, abs(np.log2(p)) - .35) if p > 0 else .2; rate = len(y) / SR / max(1, len(j['text'])); slow = max(0, rate - .16) * 4
    return w * 1.6 + s - pit * .8 - slow, dict(words=round(w, 2), same=round(s, 2), pitch=round(p, 2), say=' '.join(b))
def gen(js, seed):
    global tts
    if tts is None: tts = model('CustomVoice')
    torch.manual_seed(seed); m = tts; n = len(js); ids = m._tokenize_texts([m._build_assistant_text(j['text']) for j in js]); ins = [m._tokenize_texts([m._build_instruct_text(j['how'])])[0] for j in js]
    codes, _ = m.model.generate(input_ids=ids, instruct_ids=ins, languages=['English'] * n, speakers=[None] * n, voice_clone_prompt=dict(ref_spk_embedding=[emb[j['who']] for j in js], x_vector_only_mode=[True] * n, icl_mode=[False] * n, ref_code=[None] * n), non_streaming_mode=True, **{**m._merge_generate_kwargs(), 'max_new_tokens': int(max(len(j['text']) for j in js) * 1.6 + 40)})
    return m.model.speech_tokenizer.decode([{'audio_codes': c} for c in codes])[0]
P = lambda j: f'{A}/beats/{j["key"]}'; seen = {}; todo = [seen.setdefault(j['key'], j) for j in J if j['key'] not in seen and not os.path.exists(P(j) + '.json')]; todo.sort(key=lambda j: len(j['text'])); t0 = time.time(); print(f'{len(J)} beats, {len(todo)} to record', flush=True); best = {}
for r in range(TAKES + 2):  # everyone gets TAKES takes; only weak ones get more
    act = [j for j in todo if r < TAKES or best[j['key']][0] < 2.3]
    for a in range(0, len(act), 10):
        js = act[a:a + 10]
        for j, y in zip(js, gen(js, 100 * r + a + 1)):
            y = trim(np.asarray(y, np.float32)); s, info = score(j, y)
            if j['key'] not in best or s > best[j['key']][0]: best[j['key']] = (s, info); sf.write(P(j) + '.wav', y, SR)
        print(f'take {r + 1}: {min(a + 10, len(act))}/{len(act)}  {time.time() - t0:.0f}s', flush=True)
    for j in act:
        if r >= TAKES - 1 and (best[j['key']][0] >= 2.3 or r == TAKES + 1): json.dump(dict(text=j['text'], who=j['who'], score=round(best[j['key']][0], 2), **best[j['key']][1]), open(P(j) + '.json', 'w'))
def brisk(y, n, want=2.7, most=1.15):  # a slow reading gets up to 15% quicker, same pitch
    k = float(np.clip(want / max(.1, n / (len(y) / SR)), 1, most)); return y if k < 1.02 or n < 3 else np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={k:.3f}', '-f', 'f32le', '-'], input=y.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32).astype(np.float64).copy()
# ---- assemble the beats of each line, keeping some of the loudness difference between them
for l in D['lines']:
    js = [j for j in J if j['id'] == l['id']]; out = []; marks = []; t = 0
    for k, j in enumerate(js):
        y = sf.read(P(j) + '.wav')[0]; e = np.abs(y); loud = y[e > .02 * e.max() + .003]; r = np.sqrt((loud ** 2).mean()) if len(loud) else .05; y = y * (.1 / max(r, 1e-3)) ** .72; y = brisk(y, len(j['text'].split())); y[:120] *= np.linspace(0, 1, 120); y[-600:] *= np.linspace(1, 0, 600)
        if k: g = l['beats'][k].get('gap', .16 if re.search(r'[.!?]$', js[k - 1]['text']) else .05); out.append(np.zeros(int(g * SR))); t += g
        marks.append(round(t, 3)); out.append(y); t += len(y) / SR
    y = np.concatenate(out); y = y / max(1e-6, np.abs(y).max()) * .85; sf.write(f'{A}/{l["id"]}.wav', y, SR); json.dump(dict(marks=marks), open(f'{A}/{l["id"]}.json', 'w'))
Q = [json.load(open(P(j) + '.json')) | dict(id=j['id']) for j in J]; bad = [q for q in Q if q['words'] < .85 or q['same'] < .8]; print(f'Recorded. Average: words {np.mean([q["words"] for q in Q]):.2f}, same voice {np.mean([q["same"] for q in Q]):.2f}. {len(bad)} beats to check:'); [print('  ', q['id'], q) for q in bad]
