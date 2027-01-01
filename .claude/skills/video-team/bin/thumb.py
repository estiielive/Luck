#!/usr/bin/env python3
"""Puts a thumbnail together from 3D pictures.   python3 .claude/skills/video-team/bin/thumb.py recipe.json [recipe.json ...]

The pictures come from the film's own scene (see meadow/film/one-second/thumbs.py) with a .depth file next to them, so the hero can be cut out exactly.
A recipe is JSON; paths are relative to it, places go from 0 to 1 (left to right, top to bottom):
  out        thumbnail.jpg        size  [1920, 1080]
  pictures   [{"file": "young.png", "hero": [1.5, 3.4], "crop": [x, y, width], "back": {...}, "front": {...}}]     hero: what lies between these distances (metres) is cut out
             back / front: {"light": 1, "colour": 1, "warm": 0, "blur": 0, "contrast": 1} for what is behind, and for the hero
             back also: "file": another picture of the same place; "fade": {"top": "#2f74ff", "bottom": "#7cc4ff", "share": .8}   one clear field of colour, the place only shines through
             "not": [[x, y, w, h, .2]]   these places are not him: the background goes on there (a fifth number: only what is darker than this). Or the corners of any shape: [[x, y], [x, y], [x, y], ...]
             "fade" also: "right": "#2a1458", "from": .2, "to": .7   another colour towards the right; "light_spots": [{"at": [x, y], "size": .2, "strength": .8, "colour": "#ffd060"}]   a sun behind him
             "middle": {"between": [4.2, 7.5], "light": 1, ...}   what stands between these distances stays sharp and keeps its own colours (a wall); "not": [[x, y, w, h]] as above; "tint": {"left": "#c06a20", "right": "#5a2fa8", "from": .4, "to": .6, "strength": .5}
             "edge": "depth"   the cut-out follows only the distances, not the picture (when the background is sharp, for example grass)
             "patches": [{"box": [x, y, w, h], "soft": .01, "keep_red": true, "light": .7, "colour": .4}]   other colours for a part of the hero (keep_red: not for a red headband or green leaves; "above": .1 only what is brighter than this)
             patches also: {"shape": [[x, y], ...], "from": [-.01, -.01]}   covers a torn place with what lies that far away; "times": [1, .9, 1.1]   red, green and blue one by one (a burnt-out cheek)
             "screens": [{"corners": [[x, y] top left, top right, bottom right, bottom left], "file": "young.png", "hero": [1.5, 3.4], "crop": [x, y, width], "top": "#8fd3ff", "bottom": "#2f74ff", "hide": .2}]   another picture on a phone that he holds (hide: what is darker than this stands in front of it)
  drops      [{"at": [.4, .5], "size": .02, "from": [.4, .45], "clear": .6}]    a tear: water that bends what is behind it, with a wet line from where it came
  split      {"x": .4, "lean": .03, "width": .004, "colour": "#fff3c4"}    two pictures: the second one begins right of this line
  outline    {"width": .0045, "colour": "#fff8ea"}                        a hard light line around the hero, like a sticker
  glow       {"colour": "#ffd27a", "strength": .5, "size": .1}             light around the hero
  shade      [{"at": [.8, .3], "size": [.3, .3], "strength": .4}]          quiet, darker places behind the letters
  letters    [{"text": "1 SECOND", "at": [.78, .2], "height": .13, "colour": "#ffe135", "edge": "#14100c", "turn": -4, "fit": .36, "gap": .05, "behind": false}]   fit: never wider than this; gap: more room between the letters; narrow: .8 makes them slimmer, so they can be taller; behind: the hero stands in front of them
  head       [x, y, width, height]   the hero's face, chin to headband        important  {"finger": [x, y, w, h]}
It writes the picture, and next to it what the scoring needs: .layout.json, .hero.png (cut-out) and .letters.png."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../..')); FONT = ROOT + '/meadow/film/fonts/'
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
def soft(a, r):   # Gauss, along both directions, on numbers with fractions (PIL can only do that with 8 bits)
    n = max(1, int(r * 3)); k = np.exp(-.5 * (np.arange(-n, n + 1) / r) ** 2).astype('float32'); k /= k.sum()
    for ax in (0, 1): p = np.pad(a, [(n, n) if i == ax else (0, 0) for i in range(a.ndim)], 'edge'); a = sum(w * np.take(p, range(i, i + a.shape[ax]), ax) for i, w in enumerate(k))
    return a
def blur(a, r):   # soft, for pictures from 0 to 1 with any number of layers; large ones are made small first
    a = np.asarray(a, 'float32'); k = max(1, int(r / 2.5)); h, w = a.shape[:2]
    if r < .3: return a
    if k == 1: return soft(a, r)
    size = lambda x, s, how: np.asarray(Image.fromarray(np.ascontiguousarray(x), 'F').resize(s, how)) if x.ndim == 2 else np.stack([size(x[..., i], s, how) for i in range(x.shape[2])], -1); return size(soft(size(a, (max(w // k, 2), max(h // k, 2)), Image.BOX), r / k), (w, h), Image.BICUBIC)
def box(a, r): c = np.pad(np.cumsum(np.cumsum(np.pad(a, r + 1, 'edge')[..., :], 0, dtype='float64'), 1), 0); n = 2 * r + 1; return ((c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n]) / n / n)[:a.shape[0], :a.shape[1]]
def follow(guide, m, r=6, e=2e-4):   # makes a rough cut-out follow the edges of the picture
    g, m = guide.astype('float64'), m.astype('float64'); mg, mm = box(g, r), box(m, r); a = (box(g * m, r) - mg * mm) / (box(g * g, r) - mg * mg + e); b = mm - a * mg; return np.clip(box(a, r) * g + box(b, r), 0, 1)
def pictures(q, here, size, cut=True):
    W, H = size; im = Image.open(os.path.join(here, q['file'])).convert('RGB'); w, h = im.size; x, y, k = q.get('crop', [0, 0, 1]); part = (x * w, y * h, (x + k) * w, y * h + k * w * H / W); a = np.asarray(im.resize((W, H), Image.LANCZOS, box=part), 'float32') / 255; d = os.path.splitext(os.path.join(here, q['file']))[0] + '.depth'; m = np.zeros((H, W), 'float32')
    if cut and 'hero' in q and os.path.exists(d):
        z = np.fromfile(d, '<f4'); n = int(round((len(z) * 16 / 9) ** .5)); z = z.reshape(-1, n); near, far = q['hero']; k_ = n / w; m = np.asarray(Image.fromarray(((z > near) & (z < far)).astype('float32'), 'F').resize((W, H), Image.BILINEAR, box=[v * k_ for v in part]))
        gone = np.zeros_like(m)
        for shape in [n_ for n_ in q.get('not', []) if isinstance(n_[0], list)]: im_ = Image.new('L', (W, H), 0); ImageDraw.Draw(im_).polygon([(x_ * W, y_ * H) for x_, y_ in shape], fill=1); gone = np.maximum(gone, np.asarray(im_, 'float32'))
        for x_, y_, w_, h_, *dark in [n_ for n_ in q.get('not', []) if not isinstance(n_[0], list)]: p = np.s_[int(y_ * H):int((y_ + h_) * H), int(x_ * W):int((x_ + w_) * W)]; gone[p] = 1 if not dark else a[p] @ np.array([.2, .7, .1], 'float32') < dark[0]
        g = a @ [.3, .6, .1]; edge = follow(g, m, max(2, W // 640)); m = np.where(blur(m, 2) > .995, 1, np.where(blur(m, 2) < .005, 0, np.clip((edge - .08) / .84, 0, 1))).astype('float32')
        if q.get('edge') == 'depth': m0 = np.asarray(Image.fromarray(((z > near) & (z < far)).astype('float32'), 'F').resize((W, H), Image.BILINEAR, box=[v * k_ for v in part])); m = np.clip((blur(m0, 1.1) - .50) * 2.2, 0, 1).astype('float32')   # exactly the shape, half a pixel inside: for a sharp background, where the picture's own edges mislead
        return a, m * (1 - np.clip(blur(gone, 1.6) * 2.6, 0, 1)), m
    return a, m, m
def between(q, here, size, him):   # the cut-out of what lies between two distances, with the same crop
    W, H = size; w, h = Image.open(os.path.join(here, q['file'])).size; x, y, k = q.get('crop', [0, 0, 1]); z = np.fromfile(os.path.splitext(os.path.join(here, q['file']))[0] + '.depth', '<f4'); n = int(round((len(z) * 16 / 9) ** .5)); z = z.reshape(-1, n); near, far = q['middle']['between']; k_ = n / w
    m = np.asarray(Image.fromarray(np.asarray(Image.fromarray(((z > near) & (z < far)).astype('uint8') * 255).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2)), 'float32') / 255, 'F').resize((W, H), Image.BILINEAR, box=[v * k_ for v in (x * w, y * h, (x + k) * w, y * h + k * w * H / W)])).copy()
    for x_, y_, w_, h_ in q['middle'].get('not', []): m[int(y_ * H):int((y_ + h_) * H), int(x_ * W):int((x_ + w_) * W)] = 0
    free = 1 - np.clip(blur(him, 2.) * 6, 0, 1); near = blur(m * free, 7.) / np.maximum(blur(free, 7.), .01); return np.where(free > .99, m, np.maximum(m * free, np.clip((near - .35) * 3, 0, 1)))
def tone(a, o):
    if not o: return a
    a = a * np.array(o.get('times', [1, 1, 1]), 'float32')
    g = (a @ np.array([.2126, .7152, .0722], 'float32'))[..., None]; a = g + (a - g) * o.get('colour', 1); w = o.get('warm', 0); a = a * np.array([1 + .16 * w, 1 + .02 * w, 1 - .20 * w], 'float32') * o.get('light', 1); c = o.get('contrast', 1); a = np.clip(a, 0, 1.2); a = .42 + (a - .42) * c; return np.clip(a, 0, 1)
def gaps(m, k=8.):   # the small holes inside a cut-out (between arm and hair): an outline would fill them with one white blot. k: its width
    h, w = m.shape; im = Image.fromarray((m < .5).astype('uint8') * 255).resize((w // 4, h // 4), Image.BOX).point(lambda v: 255 if v > 90 else 0); big = Image.new('L', (im.width + 2, im.height + 2), 255); big.paste(im, (1, 1)); ImageDraw.floodfill(big, (0, 0), 128); hole = np.asarray(big)[1:-1, 1:-1] == 255; n = 2 * max(1, round(k / 4 * .9)) + 1; im = Image.fromarray(hole.astype('uint8') * 255); core = np.asarray(im.filter(ImageFilter.MinFilter(n))) > 0
    while True:   # a hole with room in it keeps its line, as a whole: the room spreads through it until nothing changes
        more = (np.asarray(Image.fromarray(core.astype('uint8') * 255).filter(ImageFilter.MaxFilter(3))) > 0) & hole
        if (more == core).all(): break
        core = more
    hole = hole & ~core
    near = Image.fromarray(hole.astype('uint8') * 255).filter(ImageFilter.MaxFilter(3)).resize((w, h), Image.BILINEAR); return np.asarray(near, 'float32') / 255
def patch(a, q, X, Y):
    if 'shape' in q:   # a small torn place is covered with what lies next to it
        H, W = a.shape[:2]; im_ = Image.new('L', (W, H), 0); ImageDraw.Draw(im_).polygon([(x * W, y * H) for x, y in q['shape']], fill=1); f = np.clip(blur(np.asarray(im_, 'float32'), q.get('soft', .0008) * W) * 1.6 - .3, 0, 1)[..., None]; return a * (1 - f) + np.roll(a, (-int(round(q['from'][1] * H)), -int(round(q['from'][0] * W))), (0, 1)) * q.get('light', 1) * f
    x, y, w, h = q['box']; e = q.get('soft', .01); f = np.clip(np.minimum(np.minimum(X - x, x + w - X), np.minimum(Y - y, y + h - Y)) / e, 0, 1)
    if q.get('keep_red'): f = f * np.clip((a[..., 1] / np.maximum(a[..., 0], .02) - .24) / .10 + (a[..., 0] < .10), 0, 1) * np.clip((1.02 - a[..., 1] / np.maximum(a[..., 0], .02)) / .12 + (a[..., 0] < .10), 0, 1)
    if 'above' in q: f = f * np.clip((a @ np.array([.2126, .7152, .0722], 'float32') - q['above']) / .05, 0, 1)
    return a * (1 - f[..., None]) + tone(blur(a, q.get('blur', 0) * a.shape[1]), q) * f[..., None]
def drop(im, q, W, H):   # looks through the water: upside down and wider; bright below, dark at the rim, one sharp glint
    r = q['size'] * W; cx, cy = q['at'][0] * W, q['at'][1] * H; Yp, Xp = np.mgrid[0:H, 0:W].astype('float32'); dry = im; im = im.copy()
    if 'from' in q: fx, fy = q['from'][0] * W, q['from'][1] * H; k = np.clip((Yp - fy) / (cy - fy), 0, 1); mid = fx + (cx - fx) * k; wide = r * (.20 + .30 * k); d = np.clip(1 - np.abs(Xp - mid) / wide, 0, 1) * ((Yp > fy) & (Yp < cy)); side_ = (Xp - mid) / wide; im = im * (1 + .30 * d[..., None]) + (np.clip(1 - np.abs(side_ + .35) / .28, 0, 1) * (d > 0) * .38)[..., None]
    u, v = (Xp - cx) / r, (Yp - cy) / r; top = np.clip(-v, 0, 2.1) / 2.1; wide = np.where(v < 0, (1 - top) ** 1.15 * (1 + .55 * top), np.sqrt(np.clip(1 - v * v, 0, 1))); wide = np.where(v < 0, wide, 1.); d = np.where(v < 0, np.abs(u) / np.maximum(wide, 1e-3), np.hypot(u, v)); a = np.clip((1 - d) * r * np.clip(wide, .15, 1) * .8 + .5, 0, 1) * (v > -2.1) * (v < 1.02)
    box_ = np.s_[max(int(cy - 2.3 * r), 0):int(cy + 1.6 * r), max(int(cx - 1.4 * r), 0):int(cx + 1.4 * r)]; U, Vv, A, dd = u[box_], v[box_], a[box_], np.clip(d[box_], 0, 1); bend = .55 + .75 * dd * dd   # water turns the picture behind it upside down, and more so at the rim
    see = blur(dry, r * .10)[np.clip(cy - (Vv + .35) * r * .55 * bend, 0, H - 1).astype(int), np.clip(cx - U * r * bend, 0, W - 1).astype(int)]; clear = q.get('clear', .60); see = see * clear * 1.15 + np.array([.50, .84, 1.08]) * (1 - clear) * (1.02 + .25 * np.clip(Vv, -1, 1))[..., None]
    see = see * (1 - .42 * np.clip(dd - .72, 0, 1) / .28 * np.clip(.75 - .5 * Vv - .3 * U, 0, 1))[..., None] + (np.exp(-(((U + .36) / .17) ** 2 + ((Vv + .22) / .30) ** 2) * 1.4) * 1.25)[..., None] + (np.exp(-(((U - .26) / .42) ** 2 + ((Vv - .58) / .20) ** 2) * 1.2) * .60)[..., None]
    low = blur(np.roll(a, int(r * .20), 0), r * .22)[box_]; o = im[box_] * (1 - .30 * (low * (1 - A))[..., None]); im[box_] = o * (1 - A[..., None]) + np.clip(see, 0, 1.1) * A[..., None]; return im
def screen(f, q, here, W, H):   # another picture of ours on a phone, a door, a poster: turned into its four corners; what is darker than `hide` stands in front of it
    c = np.array(q['corners'], float) * [W, H]; w = int(max(np.hypot(*(c[1] - c[0])), np.hypot(*(c[2] - c[3])))) * 2; h = int(max(np.hypot(*(c[3] - c[0])), np.hypot(*(c[2] - c[1])))) * 2; W0, H0 = Image.open(os.path.join(here, q['file'])).size; x0, y0, k0 = q['crop']; h0 = min(h, int((1 - y0) * H0 / (k0 * W0) * w)); a, m, _ = pictures(q, here, [w, h0]); a, m = np.pad(a, ((h - h0, 0), (0, 0), (0, 0))), np.pad(m, ((h - h0, 0), (0, 0)))   # a screen taller than the picture: more sky above him
    down = ((np.arange(h) + .5) / h)[:, None, None]; b = np.broadcast_to(rgb(q['top']) * (1 - down) + rgb(q['bottom']) * down, a.shape).astype('float32'); ring = np.clip(blur(m, w * .022) * 5, 0, 1)[..., None]; b = b * (1 - ring) + ring; a = b * (1 - m[..., None]) + tone(a, q.get('front', {})) * m[..., None]
    goal = np.array([(0, 0), (w, 0), (w, h), (0, h)], float); A = np.array([v for (x, y), (u, t) in zip(c * 2, goal) for v in ((x, y, 1, 0, 0, 0, -u * x, -u * y), (0, 0, 0, x, y, 1, -t * x, -t * y))]); k = np.linalg.solve(A, goal.ravel()); ask = lambda im: im.transform((2 * W, 2 * H), Image.PERSPECTIVE, tuple(k), Image.BICUBIC).resize((W, H), Image.BOX)
    on = np.asarray(ask(Image.new('L', (w, h), 255)), 'float32') / 255; full = np.maximum(on, .02)[..., None]; on = on * np.clip((blur(f, 1.) @ np.array([.2126, .7152, .0722], 'float32') - q.get('hide', 0)) / .06, 0, 1) if q.get('hide') else on
    return f * (1 - on[..., None]) + np.asarray(ask(Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8'))), 'float32') / 255 / full * on[..., None]
def letters(t, size):   # one line of letters: its fill, its edge, its place
    W, H = size; gap = t.get('gap', 0); wide = lambda h: (lambda b: b[2] - b[0])(ImageFont.truetype(FONT + t.get('font', 'Dela.ttf'), int(h * H / .70)).getbbox(t['text'])) + gap * h * H * (len(t['text']) - 1); slim = t.get('narrow', 1); t['height'] *= min(1, t.get('fit', 9) * W / (wide(t['height']) * slim)); big = int(t['height'] * H / .70); f = ImageFont.truetype(FONT + t.get('font', 'Dela.ttf'), big); x0, y0, x1, y1 = f.getbbox(t['text']); edge = int(t.get('stroke', .085) * t['height'] * H); pad = edge * 2 + 12; more = gap * t['height'] * H
    def one(st):   # letter after letter, so that no edge bites into its neighbour
        im = Image.new('L', (int(x1 - x0 + 2 * pad + more * (len(t['text']) - 1)), y1 - y0 + 2 * pad), 0); pen = ImageDraw.Draw(im)
        for i, c in enumerate(t['text']): pen.text((pad - x0 + f.getlength(t['text'][:i + 1]) - f.getlength(c) + more * i, pad - y0), c, font=f, fill=255, stroke_width=st, stroke_fill=255)
        return im if slim == 1 else im.resize((max(1, int(im.width * slim)), im.height), Image.LANCZOS)
    fill, line = one(0), one(edge); turn = lambda im: im.transform(im.size, Image.AFFINE, (1, t.get('slant', .0), -t.get('slant', .0) * im.height / 2, 0, 1, 0), Image.BICUBIC).rotate(t.get('turn', 0), Image.BICUBIC, expand=True); fill, line = turn(fill), turn(line); x, y = int(t['at'][0] * W - fill.width / 2), int(t['at'][1] * H - fill.height / 2); out = []
    for im in (fill, line): a = Image.new('L', (W, H), 0); a.paste(im, (x, y)); out.append(np.asarray(a, 'float32') / 255)
    b = Image.fromarray((out[0] > .5).astype('uint8') * 255).getbbox() or (0, 0, 1, 1); return out[0], out[1], [b[0] / W, b[1] / H, (b[2] - b[0]) / W, (b[3] - b[1]) / H]
def make(file):
    r = json.load(open(file)); here = os.path.dirname(os.path.abspath(file)); W, H = size = r.get('size', [1920, 1080]); P = [pictures(q, here, size) for q in r['pictures']]; X, Y = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H); backs, fronts, masks = [], [], []
    for (a, m, all_), q in zip(P, r['pictures']):   # the background is blurred without the hero, so that he leaves no halo in it
        o = q.get('back', {}); k = o.get('blur', 0) * W; own = a; a = pictures(dict(q, file=o['file'], hero=q['hero']), here, size, False)[0] if 'file' in o else a; mid = between(q, here, size, all_) if 'middle' in q else None; all_ = all_ if mid is None else np.maximum(all_, mid); b = a   # the background may come from another light: same place, same pose
        if m.any() and k > 0: keep = 1 - np.clip(blur(all_, W / 480) * 3, 0, 1); near = blur(keep, k); sure = np.clip(near / .25, 0, 1)[..., None]; wide = blur(keep, W / 50); b = blur(a * keep[..., None], k) / np.maximum(near, .02)[..., None] * sure + blur(a * keep[..., None], W / 50) / np.maximum(wide, .002)[..., None] * (1 - sure)   # where nothing is known, the colours from further away
        elif k > 0: b = blur(a, k)
        b = tone(b, o)
        if 'fade' in o: q_ = o['fade']; k_ = q_.get('share', .8); down = np.clip(Y[..., None], 0, 1).astype('float32'); b = b * (1 - k_) + (rgb(q_['top']) * (1 - down) + rgb(q_['bottom']) * down) * k_ if 'right' not in q_ else b * (1 - k_) + ((rgb(q_['top']) * (1 - down) + rgb(q_['bottom']) * down) * (1 - (across := np.clip((X[..., None] - q_.get('from', .2)) / (q_.get('to', .7) - q_.get('from', .2)), 0, 1).astype('float32'))) + rgb(q_['right']) * across) * k_
        for g_ in o.get('light_spots', []): b = 1 - (1 - b) * (1 - (np.exp(-(((X - g_['at'][0]) / g_['size']) ** 2 + ((Y - g_['at'][1]) * H / W / g_['size']) ** 2)) * g_['strength'])[..., None].astype('float32') * rgb(g_['colour']))
        if mid is not None: wall = tone(own, q['middle']); u_ = q['middle'].get('tint'); wall = wall if not u_ else wall * (1 - u_['strength']) + (wall @ np.array([.2126, .7152, .0722], 'float32'))[..., None] * (rgb(u_['left']) + (rgb(u_['right']) - rgb(u_['left'])) * np.clip((X[..., None] - u_.get('from', .4)) / (u_.get('to', .6) - u_.get('from', .4)), 0, 1)) * 1.7 * u_['strength']; b = b * (1 - mid[..., None]) + wall * mid[..., None]
        backs.append(b); f = tone(own, q.get('front', {}))
        for u in q.get('patches', []): f = patch(f, u, X, Y)
        for u in q.get('screens', []): f = screen(f, u, here, W, H).astype('float32')
        fronts.append(f); masks.append(m)
    side = None
    if 'split' in r: s = r['split']; line = s['x'] + s.get('lean', 0) * (.5 - Y) + s.get('jag', 0) * (np.abs((Y * s.get('teeth', 7)) % 1 - .5) * 2 - .5); side = np.clip((X - line) * W + .5, 0, 1)[..., None].astype('float32'); back, front, m = (x[0] * (1 - side) + x[1] * side for x in (backs, fronts, [q[..., None] for q in masks]))
    else: back, front, m = backs[0], fronts[0], masks[0][..., None]
    for q in r.get('shade', []): (x, y), (w, h) = q['at'], q['size']; back = back * (1 - q['strength'] * np.exp(-(((X - x) / w) ** 2 + ((Y - y) / h) ** 2) * 1.6))[..., None]
    if 'rays' in r: q = r['rays']; an = np.arctan2((Y - q['at'][1]) * H, (X - q['at'][0]) * W); far = np.hypot((X - q['at'][0]) * W, (Y - q['at'][1]) * H) / W; back = back + ((np.sin(an * q.get('count', 14)) > 0) * q['strength'] * np.clip(1 - far / q.get('size', .7), 0, 1))[..., None] * rgb(q.get('colour', '#ffffff'))
    if 'glow' in r: g = r['glow']; k = g.get('size', .06) * W; around = np.clip(blur(m[..., 0], k) * 1.5, 0, 1) * .6 + np.clip(blur(m[..., 0], k * .22) * 1.3, 0, 1) * .4; back = 1 - (1 - back) * (1 - around[..., None] * g.get('strength', .5) * rgb(g['colour']))
    if 'outline' in r: q = r['outline']; k = q.get('width', .0045) * W; ring = np.clip((blur(np.clip(m[..., 0], 0, 1), k * .62) - q.get('from', .055)) * k * .9, 0, 1)[..., None] * (1 - gaps(m[..., 0], k))[..., None]; back = back * (1 - ring) + rgb(q.get('colour', '#fff8ea')) * ring
    T = [letters(t, size) for t in r.get('letters', [])]; ink = np.zeros((H, W), 'float32')
    def write(im, behind):
        nonlocal ink
        for t, (fill, line, _) in zip(r.get('letters', []), T):
            if bool(t.get('behind')) != behind: continue
            drop = t.get('shadow', .06) * t['height'] * H; down = np.zeros_like(line); down[int(drop):] = line[:len(line) - int(drop)]; sh = blur(down, drop * .8 + 1); im = im * (1 - .62 * sh[..., None]); im = im * (1 - line[..., None]) + rgb(t.get('edge', '#14100c')) * line[..., None]; c = rgb(t.get('colour', '#ffffff')); y0, y1 = t['at'][1] - t['height'] / 2, t['at'][1] + t['height'] / 2; shade = np.clip((Y - y0) / (y1 - y0), 0, 1)[..., None]; c = c * (1.04 - .16 * shade); im = im * (1 - fill[..., None]) + np.clip(c, 0, 1) * fill[..., None]; ink = np.maximum(ink * (1 - line), fill) if not behind else np.maximum(ink, fill * (1 - m[..., 0]))
        return im
    im = write(back, True); im = im * (1 - m) + front * m
    for q in r.get('drops', []): im = drop(im, q, W, H)
    if 'split' in r: s = r['split']; d = np.abs(X - line) * W; core = np.clip(s.get('width', .003) * W - d + 1, 0, 1); near = np.exp(-(d / (s.get('spread', .012) * W)) ** 1.1) * s.get('light', .75); c = rgb(s.get('colour', '#fff3c4')); im = 1 - (1 - np.clip(im, 0, 1)) * (1 - near[..., None] * c); im = im * (1 - core[..., None]) + (c * .3 + .7) * core[..., None]
    im = write(im, False); im = np.clip(im, 0, 1); im = im + (im - blur(im, W / 1100)) * r.get('sharpen', .45); im = Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype('uint8')); out = os.path.join(here, r['out']); base = os.path.splitext(out)[0]
    for q in (95, 93, 90, 86, 82, 78):
        im.save(out, quality=q, subsampling=0, optimize=True)
        if os.path.getsize(out) < 1.95e6: break
    Image.fromarray((m[..., 0] * 255).astype('uint8')).resize((960, 540)).save(base + '.hero.png', optimize=True); Image.fromarray((ink * 255).astype('uint8')).save(base + '.letters.png', optimize=True)
    json.dump(dict(head=r['head'], letters=[dict(text=t['text'], box=[round(v, 4) for v in b]) for t, (_, _, b) in zip(r.get('letters', []), T)], important=r.get('important', {})), open(base + '.layout.json', 'w'), indent=1); print(out, f'{os.path.getsize(out) / 1e6:.2f} MB')
if __name__ == '__main__':
    if len(sys.argv) < 2: print(__doc__); sys.exit(0)
    for f in sys.argv[1:]: make(f)
