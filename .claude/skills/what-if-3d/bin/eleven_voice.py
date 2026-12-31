"""Records one cast member with an ElevenLabs voice and keeps the timing of an episode that is already animated.
    .venv/bin/python bin/eleven_voice.py <episode folder> --who teller --voice <voice id> [--model eleven_v3] [--only id ...] [--takes 2] [--mouth]
Every line keeps its start, its length and the start of each beat, so finished pictures stay in time. A take that is too long or too short is stretched
a little (at most 14 %, pitch stays); a take that does not fit is recorded again. Recordings are kept in build/eleven, so nothing is paid for twice.
The key: no key is read from a file. Behind a proxy that adds it nothing is needed; elsewhere set ELEVENLABS_API_KEY."""
import argparse, base64, hashlib, json, os, re, subprocess, sys, time, urllib.error, urllib.request
import numpy as np, soundfile as sf
ap = argparse.ArgumentParser(); ap.add_argument('episode'); ap.add_argument('--who', default='teller'); ap.add_argument('--voice', required=True); ap.add_argument('--model', default='eleven_v3'); ap.add_argument('--only', nargs='*', default=[]); ap.add_argument('--takes', type=int, default=3); ap.add_argument('--first', type=int, default=0, help='start with this take, to hear a line spoken differently'); ap.add_argument('--mouth', action='store_true', help='for people who are seen talking: the mouth follows the new voice'); ap.add_argument('--keep', type=float, default=.18, help='word times stay as they are when no word moves by more than this many seconds')
a = ap.parse_args(); B = a.episode + '/build'; E = B + '/eleven'; SR = 24000; os.makedirs(E, exist_ok=True); L = [l for l in json.load(open(B + '/lines.json'))['lines'] if l['who'] == a.who and (not a.only or l['id'] in a.only)]
first = B + '/timing_first.json'   # the timing the pictures were made with
if not os.path.exists(first):
    T0 = json.load(open(B + '/timing.json'))
    try:   # word starts that were set by hand
        sys.path.insert(0, a.episode); from gaps import WORDS
        for k, at in WORDS.items():
            for x, s, e in zip(T0[k]['words'], at, at[1:] + [at[-1] + .4]): x['s'], x['e'] = s, e
    except ImportError: pass
    json.dump(T0, open(first, 'w'))
if not os.path.isdir(B + '/vo_first'): import shutil; shutil.copytree(B + '/vo', B + '/vo_first')   # and the voice they were made with
OLD = json.load(open(first)); NOW = json.load(open(B + '/timing.json'))
TAG = dict(curious='curious', suspense='hushed, suspenseful', playful='playfully', awe='in awe', hollow='quietly, empty', joy='warmly, smiling', tender='tenderly', doubt='doubtful', weary='tired', mock='dryly', resolve='determined', proud='proudly', ache='sad, voice soft', shock='shocked', horror='horrified, low', fear='scared', cold='coldly', guilt='with regret', epic='with rising power', anger='angry', plead='pleading')
rate = {}
def ask(line, take, speed):   # one recording with the time of every letter
    v3 = 'v3' in a.model; text = ' '.join((f"[{TAG.get(b['emo'], b['emo'])}] " if v3 else '') + b['text'] for b in line['beats'])
    set_ = dict(stability=.5, similarity_boost=.8) if v3 else dict(stability=.38, similarity_boost=.8, style=.35, use_speaker_boost=True, speed=round(min(1.2, max(.7, speed)), 2)); body = dict(text=text, model_id=a.model, voice_settings=set_, seed=1000 + take)
    if not v3: i = [l['id'] for l in ALL].index(line['id']); body |= dict(previous_text=ALL[i - 1]['say'] if i else '', next_text=ALL[i + 1]['say'] if i + 1 < len(ALL) else '')
    f = f"{E}/{line['id']}_{hashlib.sha1((a.voice + json.dumps(body, sort_keys=True)).encode()).hexdigest()[:12]}.json"
    if not os.path.exists(f):
        h = {'Content-Type': 'application/json'} | ({'xi-api-key': os.environ['ELEVENLABS_API_KEY']} if os.environ.get('ELEVENLABS_API_KEY') else {})
        for n in range(4):
            try: r = urllib.request.urlopen(urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{a.voice}/with-timestamps?output_format=pcm_24000', json.dumps(body).encode(), h), timeout=120).read(); break
            except urllib.error.HTTPError as x:
                say = x.read().decode()[:400]
                if x.code in (429, 500, 502, 503) and n < 3: time.sleep(4 * (n + 1)); continue
                sys.exit(f'ElevenLabs answered {x.code}: {say}')
        open(f, 'wb').write(r)
    d = json.load(open(f)); y = np.frombuffer(base64.b64decode(d['audio_base64']), np.int16).astype(np.float32) / 32768; al = d.get('alignment') or d['normalized_alignment']
    words = []; cur = ''; s = e = 0; inside = False
    for c, t0, t1 in zip(al['characters'] + [' '], al['character_start_times_seconds'] + [0], al['character_end_times_seconds'] + [0]):
        if c == '[': inside = True
        if not inside and not c.isspace():
            if not cur: s = t0
            cur += c; e = t1
        elif cur and not inside: words.append((cur, s, e)); cur = ''
        if c == ']': inside = False
    return y, words
def stretch(y, tempo):
    if abs(tempo - 1) < .012: return y
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'{ENG}={tempo:.4f}', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], input=y.astype(np.float32).tobytes(), capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32)
ENG = 'rubberband=tempo' if ' rubberband ' in subprocess.run(['ffmpeg', '-hide_banner', '-filters'], capture_output=True, text=True).stdout else 'atempo'
def edges(y, s, e):   # the real start and end of the sound around these times
    n = SR // 100; lv = np.sqrt(np.convolve(y ** 2, np.ones(n) / n, 'same')); th = max(.012, .035 * lv.max()); i0, i1 = max(0, int((s - .12) * SR)), min(len(y), int((e + .30) * SR)); on = np.where(lv[i0:i1] > th)[0]; return (i0 + on[0], i0 + on[-1] + 1) if len(on) else (i0, i1)
def fit(line, y, words): return min((fit_(line, y, words, s, m) for s in (1, 0) for m in (1, 0)), key=lambda r: r[2])   # cut at every emotion or only at real pauses; wait for every caption or only for the cue words
def fit_(line, y, words, split, wait):   # puts every phrase where the old one was. Returns the sound, the new words, and how far it had to be bent
    was, _ = sf.read(f"{B}/vo_first/{line['id']}.wav"); old = OLD[line['id']]['words']; want = line['say'].split(); norm = lambda w: re.sub(r'\W', '', w).lower()
    if [norm(w) for w, _, _ in words] != [norm(w) for w in want]: return None, None, 9.
    dur = OLD[line['id']]['dur']; out = np.zeros(int((dur + .30) * SR), np.float32); new = []; worst = 0.; bent = []; k = 0; beats = set()
    for b in line['beats']: beats.add(k); k += len(b['text'].split())
    n = SR // 50; lv = np.sqrt(np.convolve(y ** 2, np.ones(n) / n, 'same')); at = [0]; gap = [0]   # phrases: at every beat, and at every comma or full stop where the voice really pauses
    for i in range(1, len(want)):
        if (split and i in beats) or want[i - 1][-1] in '.!?,;:':
            i0, i1 = int((words[i - 1][1] * .4 + words[i - 1][2] * .6) * SR), max(int(words[i][1] * SR + .10 * SR), int(words[i - 1][2] * SR) + 1); q = i0 + int(np.argmin(lv[i0:i1]))
            if i in beats or (lv[q] < .05 * lv.max() and old[i]['s'] - old[i - 1]['e'] > -.01): at.append(i); gap.append(q)
    at.append(len(want)); gap.append(len(y)); starts = []
    for i, j in zip(at, at[1:]): starts.append(edges(was, old[i]['s'], (min(old[j - 1]['e'] + .10, (old[j - 1]['e'] + old[j]['s']) / 2) - .10 if j < len(want) else old[j - 1]['e'])))
    need = {*CUES.get(line['id'], []), *at} | (marks(line) if wait else set()); done = 0.
    for q, (i, j) in enumerate(zip(at, at[1:])):
        on = np.where(lv[gap[q]:gap[q + 1]] > max(.010, .03 * lv.max()))[0]; p, r = gap[q] + on[0], gap[q] + on[-1] + 1; p1, r1 = starts[q]; have = (r - p) / SR; aim = max((r1 - p1) / SR, .2)
        last = (old[j]['s'] - .06 if j < len(want) else dur + .22); first = max(done + .05, p1 / SR if q == 0 else old[i]['s'] - .15); tempo = max(min(1.14, max(.90, have / aim)), have / max(.15, last - first)); worst = max(worst, max(0., np.log(tempo)) / np.log(1.14)); bent.append(have / aim)
        off = [old[m]['s'] - (max(words[m][1], p / SR) - p / SR) / tempo for m in range(i, j) if (m in need or m in beats) and (m or q)] + ([p1 / SR] if q == 0 else []); start = (min(off) + max(off)) / 2   # the picture waits for these words
        start = max(done + .05 if q else 0., min(start, last - have / tempo)); p0 = max(gap[q], p - int(.045 * SR)); r = min(gap[q + 1], r + int(.05 * SR)); done = start + have / tempo; z = stretch(y[p0:r], tempo).copy(); start = max(0., start - (p - p0) / SR / tempo)
        f = int(.006 * SR); z[:f] *= np.linspace(0, 1, f); z[-f:] *= np.linspace(1, 0, f); o = int(start * SR); m = min(len(z), len(out) - o); out[o:o + m] += z[:m]
        new += [dict(w=want[w], s=round(max(0, (max(words[w][1], p / SR) - p0 / SR) / tempo + start), 3), e=round((words[w][2] - p0 / SR) / tempo + start, 3)) for w in range(i, j)]
    rate[line['id']] = float(np.mean(bent)); return out, new, worst + 4 * max(0., marked(line, new) - a.keep)
CUES = json.load(open(B + '/cue_words.json')) if os.path.exists(B + '/cue_words.json') else {}   # words on which something happens in the picture
def marks(line):   # the words that the picture depends on: the first word of every caption, and the cue words
    said = line['say'].split(); first = [0]
    for i in range(1, len(said)):
        if len(' '.join(said[first[-1]:i])) + len(said[i]) > 33 or said[i - 1][-1] in '.!?' or (said[i - 1][-1] == ',' and i - first[-1] > 2): first.append(i)
    return {*first, *CUES.get(line['id'], [])}
def marked(line, new):   # how far they moved
    old = OLD[line['id']]['words']; k = 0; beats = set()
    for b in line['beats']: beats.add(k); k += len(b['text'].split())
    return max(abs(new[i]['s'] - old[i]['s']) for i in (marks(line) | beats) - {0} or {0})
def flow(line, y, words):   # for people who are seen talking: their own rhythm and pauses, only the length of the whole line is kept
    old = OLD[line['id']]; want = line['say'].split(); norm = lambda w: re.sub(r'\W', '', w).lower()
    if [norm(w) for w, _, _ in words] != [norm(w) for w in want]: return None, None, 9.
    p, r = edges(y, words[0][1], words[-1][2] + .15); p, r = max(0, min(p, int(words[0][1] * SR)) - int(.05 * SR)), min(len(y), r + int(.05 * SR)); room = old['dur'] + .24; cut = []; k = 0
    for b in line['beats']: k += len(b['text'].split()); cut.append(k)
    have = (r - p) / SR; long_ = [max(0., words[c][1] - words[c - 1][2] - .45) for c in cut[:-1]]; spare = sum(long_); over = max(0., have - room); drop = min(1., over / spare) if spare > .05 else 0.   # first shorten long pauses, then speak a little faster
    out = []; new = []; at = 0.; tempo = max(.92, min(1.3, (have - drop * spare) / room)); a0 = p; i = 0; extra = min(.45, max(0., (room - .25 - have / tempo)) / max(1, len(cut) - 1))   # a short line gets a longer breath in the middle
    for q, c in enumerate(cut):
        b1 = r if q + 1 == len(cut) else int((words[c - 1][2] + words[c][1]) / 2 * SR); z = stretch(y[a0:b1], tempo).copy(); f = int(.008 * SR); z[:f] *= np.linspace(0, 1, f); z[-f:] *= np.linspace(1, 0, f)
        new += [dict(w=want[w], s=round(max(0, (words[w][1] - a0 / SR) / tempo + at), 3), e=round((words[w][2] - a0 / SR) / tempo + at, 3)) for w in range(i, c)]; i = c; out.append(z); at += len(z) / SR; a0 = b1
        if q + 1 < len(cut):
            less = drop * long_[q] / tempo; more = extra - less
            if more >= 0: out.append(np.zeros(int(more * SR), np.float32))
            else: out[-1] = out[-1][:int(more * SR)]
            at += more
    o = np.concatenate(out); rate[line['id']] = have / old['dur']; return o, new, abs(np.log(tempo)) / np.log(1.14)
ALL = [l for l in json.load(open(B + '/lines.json'))['lines'] if l['who'] == a.who]; report = []; pace = 1.
for line in L:
    best = None
    for take in range(a.first, a.first + a.takes):
        y, w = ask(line, take, pace * (rate.get(line['id'], 1.) if take else 1.)); o, n, bad = (flow if a.mouth else fit)(line, y, w)
        if o is not None and (best is None or bad < best[2]): best = (o, n, bad, take)
        if best and best[2] <= 1.0: break
    if best is None: print('!! words do not match:', line['id'], [x[0] for x in w]); continue
    o, n, bad, take = best; o = o / max(1e-6, np.abs(o).max()) * .85; sf.write(f"{B}/vo/{line['id']}.wav", o, SR); old = OLD[line['id']]; move = max(abs(p['s'] - q['s']) for p, q in zip(n, old['words'])) if a.mouth else marked(line, n); same = move <= a.keep
    NOW[line['id']] = dict(old, words=old['words'] if same and not a.mouth else n, voice=a.voice)
    if a.mouth: h = SR // 24; k = o[:int(old['dur'] * SR)]; amp = [float(np.sqrt(np.mean(k[i:i + h] ** 2))) for i in range(0, len(k), h)]; NOW[line['id']]['amp'] = [round(min(1, x / (max(amp) or 1) * 1.2), 2) for x in amp]
    report.append((bad, line['id'], round(rate[line['id']], 2), take + 1, round(move, 2), same)); json.dump(NOW, open(B + '/timing.json', 'w'))
report.sort(reverse=True); print(len(report), 'lines; bent most (1 = 14 %):', [(i, round(b, 2), r, t) for b, i, r, t, _, _ in report[:12]]); print('new word times:', [(i, m) for _, i, _, _, m, s in report if not s])
