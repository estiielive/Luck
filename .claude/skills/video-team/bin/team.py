#!/usr/bin/env python3
"""The video team's desk.   python3 .claude/skills/video-team/bin/team.py <command>

  new NAME "TITLE"            start a production in productions/NAME
  ideas FILE.json             score a list of ideas ([{title, minutes, why, scores: {picture: 0-10, ...}}])
  check NAME [thumbnail|video]  measure the finished files, draw the sheets the reviewers look at
  form NAME KIND REVIEWER     an empty review, tied to exactly these files
  score NAME thumbnail|video  only a look at one of the two scores; lets nothing through
  gate NAME                   may it be posted? Counts everything again and says why not
  status                      all productions at a glance
Posting is in post.py, which asks this gate itself, every time.

A film is let through only if video AND thumbnail reach 95 of 100. The points are added up here, not by the reviewers:
measured points come from the files, judged points from at least two independent reviews, of which the LOWER counts for every question."""
import hashlib, inspect, json, os, re, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); TEAM = os.path.dirname(HERE); ROOT = os.path.abspath(os.path.join(TEAM, '../../..')); PLACE = os.environ.get('TEAM_PRODUCTIONS', os.path.join(ROOT, 'productions'))
FLOOR = 95.0        # the rubrics can ask for more, never for less
REVIEWERS = 2; KINDS = ('video', 'thumbnail'); MAKERS = ('animator', 'script-writer', 'video-editor', 'render-tech', 'thumbnail-maker', 'publisher', 'idea-scout', 'channel-analyst')
load = lambda f, d=None: json.load(open(f, encoding='utf-8')) if os.path.exists(f) else d
def save(f, o): os.makedirs(os.path.dirname(f), exist_ok=True); json.dump(o, open(f, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
def rubric(kind): return load(f'{TEAM}/rubrics/{kind}.json')
def run(*a): return subprocess.run(a, capture_output=True, text=True, errors='replace')
class Stop(Exception): pass


class Production:
    def __init__(s, name):
        if not re.fullmatch(r'[\w-]+', name): raise Stop('A production name has only letters, numbers and dashes')
        s.name, s.dir = name, os.path.join(PLACE, name); s.about = load(s.dir + '/production.json')
        if s.about is None: raise Stop(f'There is no production "{name}". Start one with: team.py new {name} "What If ...?"')
    def file(s, kind): f = s.about.get(kind) or ''; return f if os.path.isabs(f) else os.path.normpath(os.path.join(s.dir, f))
    def mark(s, kind):
        """The fingerprint a review is tied to: the file, byte by byte, and the title it was judged with. Change one of them and the review no longer counts."""
        f = s.file(kind)
        if not os.path.isfile(f): return None
        seen = s.dir + '/.marks.json'; st = os.stat(f); key = f'{f}|{st.st_size}|{st.st_mtime_ns}'; cache = load(seen, {})
        if key not in cache:
            h = hashlib.sha256()
            with open(f, 'rb') as x:
                while b := x.read(1 << 22): h.update(b)
            cache = {k: v for k, v in cache.items() if not k.startswith(f + '|')} | {key: h.hexdigest()}; save(seen, cache)
        return hashlib.sha256((cache[key] + '\n' + s.about['title']).encode()).hexdigest()[:24]
    def reviews(s, kind):
        d = s.dir + '/reviews'; return [load(f'{d}/{f}') | {'file': f} for f in sorted(os.listdir(d) if os.path.isdir(d) else []) if f.startswith(kind + '-') and f.endswith('.json')]


# ------------------------------------------------------------ measuring
def scale(x, good, bad):   # 1 at `good`, 0 at `bad`, straight in between
    return max(0., min(1., (x - bad) / (good - bad)))

def measure_video(p):
    f = p.file('video'); pr = json.loads(run('ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,avg_frame_rate:format=duration', '-of', 'json', f).stdout or '{}'); v = next((x for x in pr.get('streams', []) if x['codec_type'] == 'video'), None)
    if not v: raise Stop('There is no picture in ' + f)
    a, b = map(float, v['avg_frame_rate'].split('/')); fps, dur = a / (b or 1), float(pr['format']['duration']); parts = 4; one = dur / parts
    def picture(i):   # tiny grey pictures, 12 a second: enough for cuts and black
        import numpy as np
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', f'{i * one:.3f}', '-t', f'{one:.3f}', '-i', f, '-an', '-vf', 'fps=12,scale=64:36:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout; return np.frombuffer(raw, np.uint8).reshape(-1, 36, 64, 3).astype('float32') / 255
    def sound(_): return run('ffmpeg', '-v', 'info', '-nostats', '-i', f, '-vn', '-af', 'silencedetect=noise=-50dB:d=6,ebur128=peak=true:framelog=quiet', '-f', 'null', '-').stderr
    def first(_): return run('ffmpeg', '-v', 'info', '-nostats', '-t', '20', '-i', f, '-vn', '-af', 'silencedetect=noise=-38dB:d=0.1', '-f', 'null', '-').stderr
    import numpy as np
    with ThreadPoolExecutor(3) as ex: s, st = ex.submit(sound, 0), ex.submit(first, 0); im = np.concatenate(list(ex.map(picture, range(parts)))); s, st = s.result(), st.result()
    d = np.abs(np.diff(im, axis=0)).mean((1, 2, 3)); near = np.array([np.median(d[max(0, i - 6):i + 7]) for i in range(len(d))]); cut = [0.]
    for i in np.nonzero((d > .035) & (d > 3.2 * near + .012))[0]:
        t = (i + 1) / 12
        if t - cut[-1] > .3 and d[i] >= d[max(0, i - 2):i + 3].max(): cut.append(float(t))
    shots = np.diff(cut + [dur]); dark = im.mean((1, 2, 3)) < .02; end = int((dur - 8) * 12); longest = best = 0
    for k in dark[:max(end, 0)]: longest = longest + 1 if k else 0; best = max(best, longest)
    num = lambda r, t, w=0: float(m[-1]) if (m := re.findall(r, t)) else w; loud = num(r'I:\s+(-?[\d.]+) LUFS', s, -70); peak = num(r'Peak:\s+(-?[\d.]+) dBFS', s, 9); hush = [(float(x), float(y)) for x, y in re.findall(r'silence_start: (-?[\d.]+)[\s\S]*?silence_end: ([\d.]+)', s) if float(y) < dur - 8]
    m = re.search(r'silence_start: (-?[\d.]+)[\s\S]*?silence_end: ([\d.]+)', st); voice = float(m[2]) if m and float(m[1]) < .1 else 0.; ch = [sum(int(x) * 60 ** k for k, x in enumerate(reversed(c[0].split(':')))) for c in p.about.get('chapters', [])]; gap = np.diff(ch + [dur]) if ch else [1e9]
    sub = p.file('captions') if p.about.get('captions') else ''; ends = [int(h) * 3600 + int(q) * 60 + int(x) for h, q, x in re.findall(r'--> (\d+):(\d+):(\d+)', open(sub, encoding='utf-8').read())] if os.path.isfile(sub) else []; mean = float(shots.mean()); mins = dur / 60; W, H = v['width'], v['height']; early = sum(c < 30 for c in cut)
    return dict(
        file=(1. if (W, H) == (3840, 2160) and round(fps) == 60 else .5 if H >= 1080 else 0., f'{W} x {H}, {fps:.2f} pictures per second'), length=(1. if 13 <= mins <= 25 else .75 if 10 <= mins <= 30 else 0., f'{int(dur // 60)}:{dur % 60:04.1f}'),
        loudness=(1. if abs(loud + 14) <= 1 else scale(abs(loud + 14), 1, 4), f'{loud:.1f} LUFS'), peak=(1. if peak <= -1 else scale(peak, -1, 0), f'{peak:.1f} dBTP'),
        cuts=(min(1. if 2 <= mean <= 5 else scale(mean, 5, 9) if mean > 5 else scale(mean, 2, 1), 1. if shots.max() <= 12 else scale(shots.max(), 12, 25)), f'{len(shots)} shots, {mean:.1f} s on average, longest {shots.max():.1f} s (at {cut[int(shots.argmax())]:.0f} s)'),
        start=((voice <= 1.5) * .5 + .5 * min(early, 5) / 5, f'sound after {voice:.1f} s, {early} shots in the first 30 seconds'), black=(1. if best / 12 <= 2.5 else 0., f'longest black picture {best / 12:.1f} s'), quiet=(1. if not hush else 0., 'no long silence' if not hush else 'silence from ' + ', '.join(f'{x:.0f} to {y:.0f} s' for x, y in hush)),
        chapters=((sum(20 <= g <= 100 for g in gap) / len(gap) if ch and ch[0] == 0 and len(ch) >= 3 else 0.), f'{len(ch)} chapters' + (f', {np.median(gap):.0f} s each' if ch else '')), captions=(1. if ends and ends[-1] > dur - 60 and len(ends) / mins > 5 else 0., f'{len(ends)} captions' if ends else 'no caption file'))

def lum(c): import numpy as np; c = np.asarray(c, float) / 255; c = np.where(c <= .03928, c / 12.92, ((c + .055) / 1.055) ** 2.4); return c @ [.2126, .7152, .0722]
def lab(c):
    import numpy as np
    c = np.asarray(c, float) / 255; c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); x = c @ np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]]).T / [.9505, 1, 1.089]; f = np.where(x > .008856, np.cbrt(x), 7.787 * x + 16 / 116); return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
STOP = set('what if you were the a an of to in for and with every your is was had has it on at from by only could who'.split())
def measure_thumbnail(p):
    import numpy as np; from PIL import Image, ImageFilter
    f = p.file('thumbnail'); im = Image.open(f).convert('RGB'); W, H = im.size; L = load(os.path.splitext(f)[0] + '.layout.json')
    if L is None: raise Stop('The thumbnail has no .layout.json next to it (thumb.py writes it): where head, letters and important things are, from 0 to 1')
    size = os.path.getsize(f); words = [w for t in L['letters'] for w in re.findall(r"[\w'’$,.%]*\w", t['text'])]; title = {w for w in re.findall(r"[a-z']+|\d[\d,]*", p.about['title'].lower())} - STOP; key = [w.lower() for w in words if w.lower() not in STOP]; again = [w for w in key if w in title]; main = max(L['letters'], key=lambda t: t['box'][2] * t['box'][3], default=None); main = [w.lower() for w in re.findall(r"[\w'’$,.%]*\w", main['text']) if w.lower() not in STOP] if main else []   # the line with the largest letters
    px = np.asarray(im); part = lambda b: px[int(b[1] * H):max(int((b[1] + b[3]) * H), 1), int(b[0] * W):max(int((b[0] + b[2]) * W), 1)]; ratio = []; ink = os.path.splitext(f)[0] + '.letters.png'
    if L['letters'] and os.path.exists(ink):   # the letters alone: compare them with what surrounds them
        for t in L['letters']:
            x0, y0, x1, y1 = [int(q) for q in (t['box'][0] * W, t['box'][1] * H, (t['box'][0] + t['box'][2]) * W, (t['box'][1] + t['box'][3]) * H)]; pad = int(.012 * W); bx = (max(x0 - pad, 0), max(y0 - pad, 0), min(x1 + pad, W), min(y1 + pad, H)); a = Image.open(ink).convert('L').resize((W, H)).crop(bx); near = max(3, int(W / 320)) | 1; grown = a.filter(ImageFilter.MaxFilter(near)).filter(ImageFilter.MaxFilter(near)); a, g, c = np.asarray(a), np.asarray(grown), np.asarray(im.crop(bx)); inn, out = lum(c[a > 200]), lum(c[(g > 128) & (a < 40)])
            if len(inn) and len(out): hi, lo = sorted((float(np.median(inn)), float(np.median(out))), reverse=True); ratio.append((hi + .05) / (lo + .05))
    high = [t['box'][3] / max(t.get('lines', 1), 1) for t in L['letters']]; head = L['head'][3]; stamp = (.86, .86, .14, .14); hit = lambda a, b: max(0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])) * max(0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])); under = [n for n, b in [(t['text'], t['box']) for t in L['letters']] + [('the head', L['head'])] + list(L.get('important', {}).items()) if hit(b, stamp) > .12 * b[2] * b[3] or hit(b, stamp) > .25 * stamp[2] * stamp[3]]
    cut = os.path.splitext(f)[0] + '.hero.png'; apart = None
    if os.path.exists(cut):   # colours just inside the hero's edge against those just outside, piece by piece
        s = (640, 360); m = Image.open(cut).convert('L').resize(s); q = lab(np.asarray(im.resize(s, Image.LANCZOS))); wide = np.asarray(m.filter(ImageFilter.MaxFilter(15))) > 128; mid = np.asarray(m) > 128; thin = np.asarray(m.filter(ImageFilter.MinFilter(15))) > 128; inn, out = mid & ~thin, wide & ~mid; d = []
        for y in range(0, 360, 40):
            for x in range(0, 640, 40):
                a, b = inn[y:y + 40, x:x + 40], out[y:y + 40, x:x + 40]
                if a.sum() > 40 and b.sum() > 40: d.append(np.linalg.norm(q[y:y + 40, x:x + 40][a].mean(0) - q[y:y + 40, x:x + 40][b].mean(0)))
        apart = float(np.median(d)) if d else 0.
    tiny = lab(np.asarray(im.resize((168, 94), Image.LANCZOS)))[..., 0].std() / 100; n = len(words); low = min(high) if high else 1.; con = min(ratio) if ratio else (99. if not L['letters'] else 0.)
    return dict(format=(1. if W >= 1280 and H >= 720 and abs(W / H - 16 / 9) < .01 and size < 2e6 else 0., f'{W} x {H}, {size / 1e6:.2f} MB'), words=((1. if n <= 4 else scale(n, 4, 7)) * (.4 if main and all(w in title for w in main) else 1.), f'{n} words' + (f', also in the title: {", ".join(again)}' if again else '')),
        letters=(.5 * (1. if low >= .09 else scale(low, .09, .045)) + .5 * (1. if con >= 4.5 else scale(con, 4.5, 1.5)), 'no letters' if not L['letters'] else f'{low * 100:.0f}% of the height, contrast {con:.1f}'), head=(1. if .28 <= head <= .62 else scale(head, .28, .14) if head < .28 else scale(head, .62, .9), f'{head * 100:.0f}% of the height'),
        corner=(0. if under else 1., 'under the time stamp: ' + ', '.join(under) if under else 'free'), cutout=(0. if apart is None else scale(apart, 28, 8), 'no .hero.png' if apart is None else f'difference {apart:.0f}'), small=(scale(tiny, .20, .10), f'contrast {tiny:.2f} at 168 pixels'))

def source(f):   # a new way of measuring makes the old numbers worthless
    try: return inspect.getsource(f)
    except (OSError, TypeError): return ''
def points(kind, m): return {x['id']: round(x['points'] * float(m[x['id']][0]), 3) for x in rubric(kind)['measured']}
def measured(p, kind, fresh=False):
    mark = p.mark(kind)
    if not mark: raise Stop(f'{kind}: the file is missing ({p.about.get(kind) or "not set in production.json"})')
    f = f'{p.dir}/measured-{kind}.json'; old = load(f); how = {'video': measure_video, 'thumbnail': measure_thumbnail}[kind]; sub = p.file('captions'); tool = hashlib.sha256((source(how) + json.dumps([rubric(kind), p.about.get('chapters'), open(sub, encoding='utf-8').read() if p.about.get('captions') and os.path.isfile(sub) else ''])).encode()).hexdigest()[:12]
    if old and old['mark'] == mark and old['tool'] == tool and not fresh: return old
    m = how(p); o = dict(mark=mark, tool=tool, points=points(kind, m), found={k: v[1] for k, v in m.items()}); save(f, o); return o


# ------------------------------------------------------------ judging
def faults(kind, r):
    """What is wrong with a review itself? A number without a reason is not a review."""
    bad = []; R = rubric(kind)
    if r.get('reviewer', '').split('#')[0] in MAKERS or not r.get('reviewer'): bad.append('a maker cannot review')
    for q in R['judged']:
        a = r.get('scores', {}).get(q['id'], {}); s = a.get('score')
        if not isinstance(s, (int, float)) or isinstance(s, bool) or not 0 <= s <= 10: bad.append(f'{q["id"]}: no score from 0 to 10'); continue
        if len(str(a.get('seen', '')).strip()) < 25: bad.append(f'{q["id"]}: does not say what was seen')
        if s < 10 and len(str(a.get('fix', '')).strip()) < 10: bad.append(f'{q["id"]}: under 10, but no way to fix it')
    for v in R['veto']:
        if not isinstance(r.get('veto', {}).get(v['id'], {}).get('found'), bool): bad.append(f'veto "{v["id"]}" not answered')
    return bad

def score(p, kind, fresh=False):
    R = rubric(kind); need = max(FLOOR, float(R['need'])); o = dict(kind=kind, need=need, total=0., stop=[], fix=[]); mark = p.mark(kind)
    if not mark: o['stop'].append(f'the {kind} is missing'); return o
    try: m = measured(p, kind, fresh)
    except Stop as e: o['stop'].append(str(e)); return o
    o['measured'] = sum(m['points'].values()); o['fix'] += [f"{x['id']}: {m['found'][x['id']]} ({m['points'][x['id']]:g} of {x['points']})" for x in R['measured'] if m['points'][x['id']] < x['points']]; good = []
    for r in p.reviews(kind):
        if r.get('mark') != mark: o['old'] = o.get('old', 0) + 1; continue
        bad = faults(kind, r)
        if bad: o['stop'].append(f"review {r['file']} does not count: " + '; '.join(bad[:3])); continue
        good.append(r)
    who = {r['reviewer'] for r in good}; o['reviewers'] = sorted(who)
    if len(who) < REVIEWERS: o['stop'].append(f'{len(who)} of {REVIEWERS} independent reviews of exactly this file' + (f' ({o["old"]} are about an earlier version)' if o.get('old') else ''));
    o['judged'] = 0.; o['lines'] = {}
    if good:
        for q in R['judged']: a = min((r['scores'][q['id']] for r in good), key=lambda x: x['score']); all_ = [r['scores'][q['id']]['score'] for r in good]; o['lines'][q['id']] = all_; o['judged'] += q['points'] * a['score'] / 10; o['fix'] += [f"{q['id']} {a['score']:g}/10: {a['fix']}"] if a['score'] < 10 else []
        for r in good: o['stop'] += [f"veto by {r['reviewer']}, {k}: {v.get('why', '')}" for k, v in r['veto'].items() if v['found']]
    o['total'] = o['measured'] + o['judged']
    if o['total'] < need - 1e-9: o['stop'].append(f"{int(o['total'] * 10 + 1e-6) / 10:.1f} points, {need:g} are needed")
    return o

def rights(p):
    r = load(p.dir + '/rights.json');
    if not r or not r.get('used'): return ['rights.json does not say where voices, sounds, music and pictures come from']
    money = p.about.get('earns_money', True); bad = []
    for x in r['used']:
        if not x.get('licence') or not x.get('what'): bad.append(f"no licence given for: {x.get('what', '?')}")
        elif x.get('may_earn_money') is not True and money: bad.append(f"{x['what']}: the licence ({x['licence']}) is not cleared for a channel that earns money")
        where = x.get('credit_in', 'description')
        if x.get('credit') and x['credit'] not in p.about.get(where, ''): bad.append(f"the {where} must name: {x['credit']}")
    return bad

def gate(name, fresh=False, write=True):
    p = Production(name); parts = [score(p, k, fresh) for k in KINDS]; stop = [f"{o['kind']}: {s}" for o in parts for s in o['stop']] + ['rights: ' + s for s in rights(p)]; a = p.about
    if not re.match(r'(what if|what happens)\b.+', a['title'], re.I) or len(a['title']) > 100: stop.append('title: it must be a "What If ...?" of at most 100 letters')
    if len(a.get('description', '')) < 80: stop.append('description: missing or too short')
    boss = load(p.dir + '/reviews/supervisor.json', {}); marks = {k: p.mark(k) for k in KINDS}
    if boss.get('decision') != 'go' or boss.get('marks') != marks: stop.append('supervisor: ' + ('no "go" for exactly these files' if boss.get('decision') != 'stop' else 'stopped it: ' + '; '.join(boss.get('why', []))[:300]))
    v = dict(name=name, title=a['title'], pass_=not stop, scores={o['kind']: int(o['total'] * 10 + 1e-6) / 10 for o in parts}, parts=parts, stop=stop, marks=marks, when=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()))
    if write: save(p.dir + '/verdict.json', v)
    return v


# ------------------------------------------------------------ ideas
KINDS_OF_IDEA = [('secret training', r'secretly train|secretly.*train|trained? (in|for|on|under|with)|weights|gravity|simulated'), ('born with', r'born (with|half|as|\d+x)|genetics'), ("family secret", r'raised by|your (dad|mom|grandma|brother|sister|whole family|family)\b'), ('gods, dragons, magic', r'\bgods?\b|dragon|magic|curse'), ('endless IQ, luck, aura', r'infinite|charisma|aura|\biq\b|luck'), ('money', r'money|billionaire|\$|lottery|rich'), ('romance', r'crush|marry|dated|girlfriend|bride'), ('everyone but you', r'everyone|except you|but you|only (human|man|one)')]
def data_points(title):
    import csv, difflib, statistics as st
    rows = list(csv.DictReader(open(TEAM + '/research/videos.csv', encoding='utf-8'))); t = title.lower(); why = []; near = [(k, st.median(g)) for k, r in KINDS_OF_IDEA if re.search(r, t) and len(g := [float(x['times_neighbours']) for x in rows if x['times_neighbours'] and re.search(r, x['title'].lower())]) >= 4]
    if near: k, v = max(near, key=lambda x: x[1]); a = 10 if v >= 2 else 8 if v >= 1.4 else 6 if v >= 1 else 4 if v >= .7 else 2; why.append(f'{k}: {v:.1f}x')
    else: a = 5; why.append('a kind of its own: no figures')
    b = 5 if re.search(r'\d|\bone\b|\bten\b|hundred|thousand|million', t) else 0; c = 3 if len(title) <= 70 else 1 if len(title) <= 90 else 0; words = lambda s: set(re.findall(r'[a-z]+', s.lower())) - STOP - {'years', 'days'}; w = words(title); like = max(rows, key=lambda x: (len(w & words(x['title'])) / max(len(w | words(x['title'])), 1), difflib.SequenceMatcher(None, t, x['title'].lower()).ratio())); same = len(w & words(like['title'])) / max(len(w | words(like['title'])), 1); d = 2 if same < .5 else 0
    why += ['no number in the title'] * (not b) + [f'{len(title)} letters'] * (c < 3) + [f"nearest: \"{like['title']}\" ({int(like['views']):,} views)"]; return a + b + c + d, why
def ideas(f):
    R = rubric('idea'); L = load(f); out = []
    for x in L:
        d, why = data_points(x['title']); s = x.get('scores', {}); miss = [q['id'] for q in R['judged'] if q['id'] not in s]
        if miss: raise Stop(f"{x['title']}: not judged yet: {', '.join(miss)}")
        x['data'], x['data_why'] = d, why; x['total'] = round(d + sum(q['points'] * min(max(s[q['id']], 0), 10) / 10 for q in R['judged']), 1); x['make_it'] = x['total'] >= R['need']; out.append(x)
    out.sort(key=lambda x: -x['total']); save(f, out); return out


# ------------------------------------------------------------ sheets for the reviewers
def sheet_thumbnail(p, m):
    from PIL import Image, ImageDraw
    import random, urllib.request
    f = p.file('thumbnail'); im = Image.open(f).convert('RGB'); L = load(os.path.splitext(f)[0] + '.layout.json'); big = im.resize((1280, 720), Image.LANCZOS); o = Image.new('RGB', (1280 + 360, 720), (15, 15, 15)); o.paste(big, (0, 0)); o.paste(im.resize((336, 189), Image.LANCZOS), (1292, 12)); o.paste(im.resize((168, 94), Image.LANCZOS), (1292, 220)); b = big.resize((336, 189)); d = ImageDraw.Draw(b)
    for n, q, c in [('head', L['head'], (255, 80, 80))] + [(t['text'], t['box'], (80, 220, 255)) for t in L['letters']] + [(n, q, (120, 255, 120)) for n, q in L.get('important', {}).items()] + [('time stamp', (.86, .86, .14, .14), (255, 255, 0))]: d.rectangle([q[0] * 336, q[1] * 189, (q[0] + q[2]) * 336, (q[1] + q[3]) * 189], outline=c)
    o.paste(b, (1292, 336)); d = ImageDraw.Draw(o); [d.text((1292, 540 + 15 * i), f'{k}: {v}'[:60], fill=(210, 210, 210)) for i, (k, v) in enumerate(m['found'].items())]; o.save(p.dir + '/sheet-thumbnail.jpg', quality=93)
    import csv; rows = sorted((x for x in csv.DictReader(open(TEAM + '/research/videos.csv', encoding='utf-8')) if x['times_neighbours']), key=lambda x: -float(x['times_neighbours']))[:40]; r = random.Random(m['mark']); pick = r.sample(rows, 11); cache = os.path.join(tempfile.gettempdir(), 'video-team-row'); os.makedirs(cache, exist_ok=True); own = r.randrange(12); row = Image.new('RGB', (4 * 348 + 12, 3 * 240 + 12), (15, 15, 15)); d = ImageDraw.Draw(row); got = 0
    for i in range(12):   # the strongest pictures of the other channels, ours among them. They stay in the temporary folder
        x, y = 12 + (i % 4) * 348, 12 + (i // 4) * 240
        if i == own: a, t = im, p.about['title']
        else:
            v = pick[i - (i > own)]; g = f"{cache}/{v['id']}.jpg"; t = v['title']
            try:
                if not os.path.exists(g): open(g + '.new', 'wb').write(urllib.request.urlopen(f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg", timeout=10).read()); os.replace(g + '.new', g)
                a = Image.open(g).convert('RGB'); a = a.crop((0, a.height // 8, a.width, a.height * 7 // 8)); got += 1
            except OSError: a = Image.new('RGB', (336, 189), (60, 60, 60))
        row.paste(a.resize((336, 189), Image.LANCZOS), (x, y)); d.text((x, y + 194), t[:54], fill=(235, 235, 235)); d.text((x, y + 208), t[54:108], fill=(235, 235, 235))
    row.save(p.dir + '/sheet-row.jpg', quality=92); return ['sheet-thumbnail.jpg', 'sheet-row.jpg' + ('' if got else ' (without the others: no network)')]
def sheet_video(p, m):   # one picture every 3 seconds, with the time at which exactly this picture is shown
    f = p.file("video"); dur = float(run('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f).stdout); d = p.dir + '/sheets'; os.makedirs(d, exist_ok=True); [os.remove(f'{d}/{x}') for x in os.listdir(d) if re.fullmatch(r'sheet\d+\.jpg', x)]; step, per = 3., 40; n = int(dur / step); jobs = [(i, i * per * step) for i in range((n + per - 1) // per)]
    def one(j): i, t = j; run('ffmpeg', '-v', 'error', '-y', '-threads', '1', '-ss', f'{t}', '-t', f'{per * step}', '-i', f, '-an', '-vf', f"select=gte(t+.001\\,selected_n*{step:g}),scale=384:216:flags=area,drawtext=text='%{{pts\\:gmtime\\:{int(t)}\\:%M\\\\\\:%S}}':x=6:y=6:fontsize=20:fontcolor=white:box=1:boxcolor=black@.6,tile=5x8", '-frames:v', '1', '-q:v', '3', f'{d}/sheet{i:02d}.jpg')
    with ThreadPoolExecutor(3) as ex: list(ex.map(one, jobs))
    return [f'sheets/{x}' for x in sorted(os.listdir(d)) if x.startswith('sheet')]


# ------------------------------------------------------------ commands
def show(v):
    for o in v['parts']:
        print(f"\n{o['kind'].upper():10s} {int(o['total'] * 10 + 1e-6) / 10:.1f} of 100   (measured {o.get('measured', 0):.1f}, judged {o.get('judged', 0):.1f}; needed {o['need']:g}; reviewers: {', '.join(o.get('reviewers', [])) or 'none'})"); [print('  to fix  ', x) for x in o['fix'][:14]]
    print('\n' + ('PASSED. It may be posted.' if v['pass_'] else 'STOPPED. It will not be posted:')); [print('  -', s) for s in v['stop']]
def main(a):
    if not a or a[0] in ('-h', '--help', 'help'): print(__doc__); return 0
    c, a = a[0], a[1:]
    if c == 'new':
        name, title = a; d = os.path.join(PLACE, name)
        if not re.fullmatch(r'[\w-]+', name) or os.path.exists(d): raise Stop('That name is taken, or has other signs than letters, numbers and dashes')
        save(d + '/production.json', dict(title=title, video='film.mp4', thumbnail='thumbnail.jpg', captions='captions.srt', description='', tags=[], chapters=[['0:00', '']], film='', earns_money=True, made_for_kids=False, looks_real=False)); save(d + '/rights.json', dict(used=[])); save(d + '/reviews/.keep', {}); print(d)
    elif c == 'ideas':
        for x in ideas(a[0]): print(f"{x['total']:5.1f}  {'MAKE' if x['make_it'] else '    '}  {x['title']}\n             data {x['data']}/20: {'; '.join(x['data_why'])}")
    elif c == 'check':
        p = Production(a[0])
        for k in a[1:] or KINDS:
            m = measured(p, k, True); R = rubric(k); seen = {'video': sheet_video, 'thumbnail': sheet_thumbnail}[k](p, m); save(f'{p.dir}/.sheets-{k}.json', m['mark']); print(f"\n{k}: {sum(m['points'].values()):.1f} of {sum(x['points'] for x in R['measured'])} measured points"); [print(f"  {m['points'][x['id']]:4.1f} / {x['points']}  {x['id']:9s} {m['found'][x['id']]}") for x in R['measured']]; print('  look at:', ', '.join(seen), 'in', p.dir)
    elif c == 'form':
        p = Production(a[0]); k, who = a[1], a[2]; R = rubric(k); f = f'{p.dir}/reviews/{k}-{re.sub(r"[^a-z0-9-]", "-", who.lower())}.json'; mark = p.mark(k)
        if not mark: raise Stop(f'the {k} is missing')
        if load(f'{p.dir}/.sheets-{k}.json') != mark: raise Stop(f'The sheets show an earlier version. First: team.py check {p.name} {k}')
        save(f, dict(kind=k, reviewer=who, mark=mark, title=p.about['title'], scores={q['id']: dict(question=q['ask'], score=None, seen='', fix='') for q in R['judged']}, veto={v['id']: dict(question=v['ask'], found=None, why='') for v in R['veto']})); print(f)
    elif c == 'gate': v = gate(a[0], '--fresh' in a); show(v); return 0 if v['pass_'] else 1
    elif c == 'score':   # only a look at one of the two: it writes nothing and lets nothing through
        o = score(Production(a[0]), a[1]); print(f"{a[1]}: {int(o['total'] * 10 + 1e-6) / 10:.1f} of 100   (measured {o.get('measured', 0):.1f}, judged {o.get('judged', 0):.1f}; needed {o['need']:g}; reviewers: {', '.join(o.get('reviewers', [])) or 'none'})"); [print(f'  {k:12s}', *v) for k, v in o.get('lines', {}).items()]; [print('  to fix  ', x) for x in o['fix']]; [print('  -', x) for x in o['stop']]; print('This is no permission to post. Only the gate gives that.'); return 1
    elif c == 'marks': p = Production(a[0]); print(json.dumps({k: p.mark(k) for k in KINDS}))
    elif c == 'status':
        for n in sorted(os.listdir(PLACE) if os.path.isdir(PLACE) else []):
            if os.path.exists(f'{PLACE}/{n}/production.json'): v = load(f'{PLACE}/{n}/verdict.json'); done = load(f'{PLACE}/{n}/posted.json'); print(f"{n:24s} {'posted ' + done['link'] if done else 'not judged yet' if not v else ('PASSED ' if v['pass_'] else 'stopped') + '  ' + '  '.join(f'{k} {x}' for k, x in v['scores'].items())}")
    else: print(__doc__); return 2
    return 0
if __name__ == '__main__':
    try: sys.exit(main(sys.argv[1:]))
    except Stop as e: print('Stopped:', e, file=sys.stderr); sys.exit(1)
