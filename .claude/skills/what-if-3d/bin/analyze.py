#!/usr/bin/env python3
"""Measures how a finished video is made: cuts, camera, voice, sound, colour.   whatif analyze <video | transcript.txt> [--out folder] [--fast]
Looks at every frame; --fast only makes the speech part quicker. Writes report.md, style.json (pacing targets the checker understands), shots.csv, transcript.srt and contact sheets.
Give it a pasted transcript (lines such as "0:03 text") when there is no video file: it then measures the storytelling only."""
import csv, json, math, os, re, subprocess, sys
import numpy as np

W, H = 480, 270
pct = lambda a, *q: [float(np.percentile(a, x)) for x in q] if len(a) else [0.0] * len(q)
tc = lambda t: f'{int(t // 60)}:{t % 60:04.1f}'


def probe(f):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,r_frame_rate:format=duration', '-of', 'json', f], capture_output=True, text=True, check=True).stdout)
    v = next((s for s in j['streams'] if s['codec_type'] == 'video'), None)
    if not v: raise SystemExit('No picture in ' + f)
    a, b = map(float, v['r_frame_rate'].split('/')); return a / (b or 1), float(j['format']['duration']), any(s['codec_type'] == 'audio' for s in j['streams']), (v['width'], v['height'])


def frames(f, fps):  # every frame, small
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'fps={fps:.6f},scale={W}:{H}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=W * H * 30)
    while len(b := p.stdout.read(W * H * 3)) == W * H * 3: yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.wait()


# ---------------------------------------------------------------- picture
def small(im):
    import cv2; h = cv2.calcHist([cv2.cvtColor(im, cv2.COLOR_BGR2HSV)], [0, 1, 2], None, [12, 4, 6], [0, 180, 0, 256, 0, 256]); cv2.normalize(h, h, 1, 0, cv2.NORM_L1)
    return cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.resize(im, (64, 36), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, h, cv2.resize(im, (32, 18), interpolation=cv2.INTER_AREA)


def compare(A, B):  # one frame against the one before it
    import cv2; pg, pt, ph, _ = A.result() if A else (None,) * 4; g, t, h, _ = B.result(); r = dict(diff=0., hist=0., fit=1., dx=0., dy=0., zoom=0., roll=0., act=0., sharp=float(cv2.Laplacian(g, cv2.CV_32F).var()), light=float(t.mean()))
    if pg is None: return r
    r['diff'] = float(np.abs(t - pt).mean()); r['hist'] = float(cv2.compareHist(h, ph, cv2.HISTCMP_BHATTACHARYYA))
    if r['diff'] < .0006 or (p0 := cv2.goodFeaturesToTrack(pg, 220, .01, 9)) is None or len(p0) < 13: return r
    p1, st, _ = cv2.calcOpticalFlowPyrLK(pg, g, p0, None, winSize=(21, 21), maxLevel=3); ok = st[:, 0] == 1; M, inl = cv2.estimateAffinePartial2D(p0[ok], p1[ok], ransacReprojThreshold=1.2) if ok.sum() > 10 else (None, None)
    if M is None: r['fit'] = 0.; return r
    c = M @ np.array([W / 2, H / 2, 1.]); r.update(fit=float(inl.sum() / len(p0)), dx=float(c[0] - W / 2) / W, dy=float(c[1] - H / 2) / W, zoom=math.log(max(1e-3, math.hypot(M[0, 0], M[1, 0]))), roll=math.degrees(math.atan2(M[1, 0], M[0, 0])))
    r['act'] = float(np.abs(cv2.warpAffine(pg, M, (W, H), borderMode=cv2.BORDER_REPLICATE).astype(np.int16) - g).mean()) / 255; return r


def picture(f, fps):
    import cv2; from concurrent.futures import ThreadPoolExecutor; from collections import deque
    cv2.setNumThreads(1); n = max(2, os.cpu_count() or 2); rows, tiny, Q, last = [], [], deque(), None
    def take(): j, r = Q.popleft(); rows.append(r.result()); tiny.append(j.result()[3])
    with ThreadPoolExecutor(n) as A, ThreadPoolExecutor(n) as B:  # two pools, so that a comparison never waits for its own queue
        for im in frames(f, fps):
            j = A.submit(small, im); Q.append((j, B.submit(compare, last, j))); last = j
            if len(Q) > 6 * n: take()
            if len(rows) and len(rows) % 3000 == 0: print(f'  {tc(len(rows) / fps)}', flush=True)
        while Q: take()
    return {**{k: np.array([r[k] for r in rows]) for k in rows[0]}, 'tiny': np.array(tiny)}


def find_cuts(v, fps):  # a cut is a jump in the picture that no camera move explains
    n = len(v['diff']); score = v['diff'] + .35 * v['hist']; out, flash = [], []; T = v['tiny'].astype(np.int16)
    for i in range(1, n):
        a, b = max(1, i - 10), min(n, i + 11); near = np.concatenate([score[a:max(a, i - 1)], score[i + 2:b]]); base = np.median(near) if len(near) else 0
        if score[i] < max(.07, 2.6 * base + .03) or score[i] < score[max(1, i - 3):i + 4].max(): continue
        if v['fit'][i] > .5 and v['hist'][i] < .3: continue
        back = min((np.abs(T[k] - T[i - 1]).mean() / 255 for k in range(i + 3, min(n, i + 13))), default=1)
        if back < .055 and back < .45 * v['diff'][i]: flash.append(i); continue  # the same picture comes back: a flash, not a cut
        if out and i - out[-1] < .3 * fps:
            if score[i] > score[out[-1]]: out[-1] = i
            continue
        out.append(i)
    return out, [f for f in flash if all(abs(f - c) > 2 for c in out)]


def describe(v, a, b, fps):  # what the camera does between two cuts
    s = slice(a + 1, b); d = max(1e-3, (b - a) / fps); ok = v['fit'][s] > .3; get = lambda k: np.where(ok, v[k][s], 0)
    dx, dy, zm, rl = get('dx'), get('dy'), get('zoom'), get('roll'); k = max(3, int(fps * .4)); ker = np.ones(k) / k; low = lambda x: np.convolve(x, ker, 'same') if len(x) >= k else np.full(len(x), x.mean() if len(x) else 0)
    q = dict(push=float(np.expm1(zm.sum())) * 100, pan=float(-dx.sum()) * 100, tilt=float(dy.sum()) * 100, roll=float(rl.sum()), shake=float(np.sqrt(np.mean((dx - low(dx)) ** 2 + (dy - low(dy)) ** 2))) * 1000 if len(dx) else 0, act=float(np.median(v['act'][s])) * 100 if len(dx) else 0)
    w = max(2, int(fps * .25)); fast = np.convolve(zm, np.ones(w), 'same') if len(zm) > w else np.zeros(1); swing = np.convolve(np.hypot(dx, dy), np.ones(w), 'same') if len(dx) > w else np.zeros(1)
    m = []
    if np.abs(fast).max() > .14: m.append('snap zoom')
    if swing.max() > .28: m.append('swing')
    if abs(q['push']) / d > .7: m.append('push in' if q['push'] > 0 else 'pull out')
    if abs(q['pan']) / d > 1.6: m.append('pan right' if q['pan'] > 0 else 'pan left')
    if abs(q['tilt']) / d > 1.6: m.append('tilt down' if q['tilt'] < 0 else 'tilt up')
    if q['shake'] > 1.6: m.append('shake')
    q['moves'] = m or ['still']; still = v['diff'][s] < .0008; run = best = 0
    for x in still: run = run + 1 if x else 0; best = max(best, run)
    q['held'] = best / fps; return q


# ---------------------------------------------------------------- sound
def loud(f):
    t = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr[-900:]
    g = lambda p: float(m.group(1)) if (m := re.search(p, t)) else None; return dict(lufs=g(r'I:\s+(-?[\d.]+) LUFS'), range=g(r'LRA:\s+(-?[\d.]+) LU'), peak=g(r'Peak:\s+(-?[\d.]+) dBFS'))


def words_of(f, a, fast):
    from faster_whisper import WhisperModel
    kw = dict(device='cpu', compute_type='int8', download_root=os.path.expanduser('~/.cache/what-if-3d'))
    try: m = WhisperModel('base.en', local_files_only=True, **kw)
    except Exception:
        try: m = WhisperModel('base.en', **kw)
        except Exception as e: print('No speech model here, so the words are skipped:', str(e).splitlines()[0][:120]); return [], []
    segs, W_ = [], []
    for s in m.transcribe(a, language='en', word_timestamps=True, vad_filter=True, condition_on_previous_text=False, beam_size=1 if fast else 5)[0]:
        segs.append((s.start, s.end, s.text.strip())); W_ += [(w.start, w.end, w.word.strip()) for w in s.words]
    return segs, W_


def listen(f, fast):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout; return raw, loud(f), words_of(f, np.frombuffer(raw, np.float32), fast)


def sound(heard, dur, cuts):
    sr = 16000; raw, r, (segs, wd) = heard; x = np.frombuffer(raw, np.float32)
    hop = 160; n = len(x) // hop - 3; win = np.hanning(512); F = np.stack([np.abs(np.fft.rfft(x[i * hop:i * hop + 512] * win)) for i in range(n)]) if n > 10 else np.zeros((1, 257)); L = np.log1p(F * 30); flux = np.maximum(0, np.diff(L, axis=0, prepend=L[:1])).mean(1)
    lvl = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(1600) / 1600, 'same'))[::hop][:n] + 1e-6); T = np.arange(n) * hop / sr; talk = np.zeros(n, bool)
    for a, b, _ in wd: talk[int(max(0, a - .08) * 100):int((b + .12) * 100)] = True
    voice = float(np.median(lvl[talk])) if talk.any() else 0; gap = lvl[~talk]; bed = float(np.median(gap)) if len(gap) > 50 else -60
    r.update(voice=voice, bed_under_voice=voice - bed)
    pk = [i for i in range(2, n - 2) if flux[i] > float(np.percentile(flux, 97)) and flux[i] == flux[max(0, i - 12):i + 13].max() and not talk[i]]; r['effects_per_minute'] = len(pk) / dur * 60
    hush, i = [], 0; quiet = lvl < max(-52, min(bed, voice - 12) - 9)
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]: j += 1
            if j - i > 30: hush.append((i / 100, j / 100))
            i = j
        i += 1
    r['hush'] = hush; e = flux - np.convolve(flux, np.ones(100) / 100, 'same'); e[talk] *= .3; ac = np.correlate(e, e, 'full')[n - 1:] if n < 200000 else np.ones(300); lag = np.arange(33, 101); s = ac[lag] + .5 * ac[lag * 2]; k = int(lag[np.argmax(s)]); r['bpm'] = round(6000 / k); r['bpm_sure'] = float(s.max() / (ac[0] + 1e-9)); return r, segs, wd


# ---------------------------------------------------------------- story
def read_transcript(f):  # "0:03 text", "0:03" + text on the next line, "[0:03] text", or .srt
    t = open(f, encoding='utf-8').read(); out = []
    if '-->' in t:
        s = lambda q: sum(float(a) * b for a, b in zip(q.replace(',', '.').split(':'), (3600, 60, 1))); return [(s(a), s(b), ' '.join(c.split())) for a, b, c in re.findall(r'(\d+:\d+:[\d,.]+) --> (\d+:\d+:[\d,.]+)[^\n]*\n(.*?)(?:\n\s*\n|\Z)', t, re.S)]
    for m in re.finditer(r'(?:^|\n)\s*[\[(]?((?:\d+:)?\d{1,2}:\d{2})[\])]?\s*(.*?)(?=\n\s*[\[(]?(?:\d+:)?\d{1,2}:\d{2}|\Z)', t, re.S):
        a = 0
        for q in m[1].split(':'): a = a * 60 + int(q)
        out.append([a, a, ' '.join(re.sub(r'^\d+ (?:seconds?|minutes?)(?:, \d+ seconds?)?', '', m[2].strip()).split())])
    if not out: return [(0, len(t.split()) / 2.6, ' '.join(t.split()))]
    for i, o in enumerate(out): o[1] = out[i + 1][0] if i + 1 < len(out) else o[0] + len(o[2].split()) / 2.6
    return [tuple(o) for o in out if o[2]]


def story(segs):
    tx = ' '.join(s[2] for s in segs); S = [s for s in re.split(r'(?<=[.!?…])\s+', tx) if s.split()]; n = [len(s.split()) for s in S]; w = tx.lower().split(); q = sum(s.endswith('?') for s in S)
    return dict(words=len(w), sentences=len(S), words_per_sentence=[round(x) for x in pct(n, 25, 50, 75)], short_sentences=round(sum(x <= 5 for x in n) / max(1, len(n)) * 100), questions=q, you=round(sum(re.sub(r"\W.*", '', x) in ('you', 'your', 'yours', 'yourself') for x in w) / max(1, len(w)) * 100, 1), opening=' '.join(S[:4]), ending=' '.join(S[-3:]))


def words_from(segs):  # spreads the words of a transcript line over its time
    out = []
    for a, b, t in segs:
        q = t.split(); d = min((b - a) / max(1, len(q)), .5); out += [(a + i * d, a + (i + 1) * d, w) for i, w in enumerate(q)]
    return out


def map_rows(dur, wd, cuts=None, v=None, fps=0, lvl=None):  # the pacing map: ten equal parts
    k = 10 if dur > 60 else 5; R = []
    for i in range(k):
        a, b = dur * i / k, dur * (i + 1) / k; w = [q[2] for q in wd if a <= q[0] < b]; row = [f'{tc(a)}-{tc(b)}', round(len(w) / (b - a) * 60)]
        if cuts is not None: s = slice(int(a * fps), int(b * fps)); row += [round(sum(a <= c < b for c in cuts) / (b - a) * 60, 1), round(float(np.mean(v['act'][s])) * 100, 2)]
        R.append(row + [' '.join(w[:14]) + ('...' if len(w) > 14 else '')])
    return R


def palette(f, times, k=6):
    import cv2; P = []
    for t in times:
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', f, '-frames:v', '1', '-vf', 'scale=48:27:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(b) == 48 * 27 * 3: P.append(np.frombuffer(b, np.uint8).reshape(-1, 3))
    if not P: return []
    X = np.concatenate(P).astype(np.float32); cv2.setRNGSeed(3); _, lab, C = cv2.kmeans(X, k, None, (3, 30, .5), 3, cv2.KMEANS_PP_CENTERS); n = np.bincount(lab[:, 0], minlength=k); return [('#%02x%02x%02x' % tuple(int(x) for x in C[i]), round(n[i] / n.sum() * 100)) for i in np.argsort(-n)]


def sheets(f, shots, out, fps, cols=6, per=48):  # one picture of every shot, with time, length and camera
    import cv2; cap = cv2.VideoCapture(f); real = cap.get(cv2.CAP_PROP_FPS) or fps; w, h = 320, 180; names = []
    for p in range(0, len(shots), per):
        part = shots[p:p + per]; im = np.full((math.ceil(len(part) / cols) * (h + 24), cols * (w + 4), 3), 20, np.uint8)
        for i, s in enumerate(part):
            cap.set(cv2.CAP_PROP_POS_FRAMES, int((s['start'] + s['length'] * .6) * real)); ok, fr = cap.read()
            if not ok: continue
            y, x = i // cols * (h + 24), i % cols * (w + 4); im[y:y + h, x:x + w] = cv2.resize(fr, (w, h), interpolation=cv2.INTER_AREA); cv2.putText(im, f"{p + i + 1}  {tc(s['start'])}  {s['length']:.1f}s  {', '.join(s['moves'])}"[:46], (x + 3, y + h + 16), cv2.FONT_HERSHEY_SIMPLEX, .42, (235, 235, 235), 1, cv2.LINE_AA)
        n = f'sheet_{p // per + 1:02d}.jpg'; cv2.imwrite(os.path.join(out, n), im, [cv2.IMWRITE_JPEG_QUALITY, 88]); names.append(n)
    return names


def main():
    args = sys.argv[1:]; f = args[0]; opt = lambda k: args[args.index(k) + 1] if k in args else None; fast = '--fast' in args; text = f.lower().endswith(('.txt', '.srt', '.vtt', '.md')); out = opt('--out') or os.path.splitext(f)[0] + '.analysis'; os.makedirs(out, exist_ok=True); R = [f'# How "{os.path.basename(f)}" is made', '']; style = dict(source=os.path.basename(f))
    if text: segs = read_transcript(f); wd = words_from(segs); dur = max(s[1] for s in segs)
    else:
        fps0, dur, has, size = probe(f); fps = fps0 / math.ceil(fps0 / 30.5); print(f'{tc(dur)} at {fps0:.4g} frames a second, looking at every {"" if fps == fps0 else "other "}frame', flush=True)
        from concurrent.futures import ProcessPoolExecutor; import multiprocessing as mp; ears = ProcessPoolExecutor(1, mp_context=mp.get_context('spawn')).submit(listen, f, fast) if has else None
        v = picture(f, fps); C, flashes = find_cuts(v, fps); cuts = [c / fps for c in C]; E = [0, *C, len(v['diff'])]; shots = []
        for i, (a, b) in enumerate(zip(E, E[1:])):
            k = int(fps * .17); blur = i and v['sharp'][max(0, a - k):a + k].min() < .4 * np.median(v['sharp'][a:b]); moving = i and max(np.hypot(v['dx'], v['dy'])[max(0, a - k):a].max(initial=0), np.hypot(v['dx'], v['dy'])[a + 1:a + k].max(initial=0)) > .03
            shots.append(dict(start=a / fps, length=(b - a) / fps, cut='whip' if blur and moving else 'cut', **describe(v, a, b, fps)))
        snd, segs, wd = sound(ears.result(), dur, cuts) if has else ({}, [], [])
    talk = sum(b - a for a, b, _ in wd); gaps = [q[0] - p[1] for p, q in zip(wd, wd[1:]) if q[0] - p[1] > .25]; span = sum(q[0] - p[1] for p, q in zip(wd, wd[1:]) if 0 < q[0] - p[1] < .6) + talk; wpm = len(wd) / max(.1, span) * 60; st = story(segs) if segs else {}
    if not text:
        ln = [s['length'] for s in shots]; mv = lambda n: round(sum(any(m.startswith(n) for m in s['moves']) for s in shots) / len(shots) * 100); p10, med, p90 = pct(ln, 10, 50, 90); avg = float(np.mean(ln)); one = sum(c < 60 for c in cuts); beg = [s['length'] for s in shots if s['start'] < 15]
        pushes = [abs(s['push']) / s['length'] for s in shots if any(m in ('push in', 'pull out') for m in s['moves']) and s['length'] > .6]; cut2 = [min(abs(c - w[0]) for w in wd) for c in cuts] if wd else []
        R += ['## Cutting', f'- {len(shots)} pictures in {tc(dur)}: one every **{avg:.1f} s** (middle {med:.1f} s, most between {p10:.1f} and {p90:.1f} s)', f'- first minute: **{one} cuts**; first 15 seconds: one picture every {np.mean(beg):.1f} s', f"- {sum(s['cut'] == 'whip' for s in shots)} of the cuts are hidden in a fast swing (whip)", f'- {len(flashes)} flashes or impact frames (a very strong one can be counted as a cut)', f'- longest pictures: ' + ', '.join(f"{tc(s['start'])} ({s['length']:.1f} s)" for s in sorted(shots, key=lambda s: -s['length'])[:4])]
        if cut2: R += [f'- {np.mean(np.array(cut2) < .15) * 100:.0f}% of the cuts fall within 0.15 s of the start of a word']
        R += ['', '## Camera', f"- still {mv('still')}%, push in {mv('push in')}%, pull out {mv('pull out')}%, pan {mv('pan')}%, tilt {mv('tilt')}%, snap zoom {mv('snap')}%, shake {mv('shake')}% (a picture can have several)", f'- slow pushes move about {np.median(pushes) if pushes else 0:.1f}% a second', f"- held still for a beat (0.3 s or more, a freeze): {sum(s['held'] >= .3 for s in shots)} pictures"]
        if has: R += ['', '## Sound', f"- loudness {snd['lufs']} LUFS, range {snd['range']} LU, peak {snd['peak']} dB", f"- music and room sit about {snd['bed_under_voice']:.0f} dB under the voice", f"- about {snd['effects_per_minute']:.0f} clear effects a minute between the words", f"- music around {snd['bpm']} beats a minute" + ('' if snd['bpm_sure'] > .25 else ' (not certain)'), '- sudden silences: ' + (', '.join(f'{tc(a)} ({b - a:.1f} s)' for a, b in snd['hush'][:12]) or 'none')]
        pal = palette(f, [s['start'] + s['length'] / 2 for s in shots[::max(1, len(shots) // 60)]]); R += ['', '## Colour', '- ' + ', '.join(f'{c} {n}%' for c, n in pal)]
        style.update(pacing=dict(overall=[round(len(wd) / dur * 54), round(len(wd) / dur * 66)] if wd else None, shot=[round(max(.4, p10), 1), round(p90 * 1.1, 1)], average=[round(avg * .8, 1), round(avg * 1.25, 1)], firstMinute=one), camera={k: mv(n) for k, n in dict(still='still', pushIn='push in', pullOut='pull out', pan='pan', tilt='tilt', snap='snap', shake='shake').items()}, pushSpeed=round(float(np.median(pushes)), 2) if pushes else 0, whips=sum(s['cut'] == 'whip' for s in shots), sound={k: x for k, x in snd.items() if k != 'hush'}, hushes=len(snd.get('hush', [])), palette=[c for c, _ in pal])
    else: style['pacing'] = dict(overall=[round(len(wd) / dur * 54), round(len(wd) / dur * 66)])
    if wd: R += ['', '## Voice and story', f'- **{wpm:.0f} words a minute** while talking, {len(wd) / dur * 60:.0f} over the whole video' + (f'; talking {min(100, span / dur * 100):.0f}% of the time' if not text else ''), *([f'- {sum(g > .7 for g in gaps)} pauses longer than 0.7 s; the longest is {max(gaps, default=0):.1f} s'] if not text else []), f"- {st['sentences']} sentences, usually {st['words_per_sentence'][0]}-{st['words_per_sentence'][2]} words; {st['short_sentences']}% are five words or fewer; {st['questions']} questions; \"you\" is {st['you']}% of the words", f"- opens with: \"{st['opening']}\"", f"- ends with: \"{st['ending']}\""]; style['story'] = {k: x for k, x in st.items() if k not in ('opening', 'ending')}
    M = map_rows(dur, wd, *([cuts, v, fps] if not text else [])); head = ['part', 'words/min'] + (['cuts/min', 'movement'] if not text else []) + ['what is said']; R += ['', '## Pacing map', '| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(x) for x in r) + ' |' for r in M]
    if not text:
        names = sheets(f, shots, out, fps); R += ['', 'One picture of every shot: ' + ', '.join(names)]
        with open(os.path.join(out, 'shots.csv'), 'w', newline='') as q: w = csv.writer(q); w.writerow(['nr', 'start', 'length', 'cut', 'camera', 'push%', 'pan%', 'tilt%', 'roll', 'shake', 'movement', 'held', 'words']); [w.writerow([i + 1, round(s['start'], 2), round(s['length'], 2), s['cut'], ' + '.join(s['moves']), *(round(s[k], 2) for k in ('push', 'pan', 'tilt', 'roll', 'shake', 'act', 'held')), ' '.join(x[2] for x in wd if s['start'] <= x[0] < s['start'] + s['length'])]) for i, s in enumerate(shots)]
        sr = lambda t: f'{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(t % 1 * 1000):03d}'; open(os.path.join(out, 'transcript.srt'), 'w').write('\n'.join(f'{i + 1}\n{sr(a)} --> {sr(b)}\n{t}\n' for i, (a, b, t) in enumerate(segs)))
    open(os.path.join(out, 'report.md'), 'w').write('\n'.join(R) + '\n'); json.dump(style, open(os.path.join(out, 'style.json'), 'w'), indent=1, default=float); print('\n'.join(R)); print('\nSaved in', out)


if __name__ == '__main__': main()
