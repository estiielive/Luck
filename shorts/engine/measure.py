"""Measures the look of finished videos: python engine/measure.py out.json a.mp4 b.mp4 ...
Shots, camera motion, colour, lighting and dark outlines. Sizes are given for a 1080 px wide frame."""
import sys, json, os, subprocess as sp, numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1); W = 270

def probe(f):
    s = json.loads(sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,avg_frame_rate:format=duration', '-of', 'json', f], capture_output=True, text=True).stdout)
    v = s['streams'][0]; a, b = v['avg_frame_rate'].split('/'); return v['width'], v['height'], float(a) / float(b), float(s['format']['duration'])

def small(f, h):
    p = sp.Popen(['ffmpeg', '-v', 'error', '-threads', '1', '-i', f, '-vf', f'scale={W}:{h}', '-pix_fmt', 'bgr24', '-f', 'rawvideo', '-'], stdout=sp.PIPE)
    while len(b := p.stdout.read(W * h * 3)) == W * h * 3: yield np.frombuffer(b, np.uint8).reshape(h, W, 3)

def motion(a, b):
    """scale, rotation and shift that carry frame a onto frame b (None if they do not match)"""
    p = cv2.goodFeaturesToTrack(a, 250, .01, 7)
    if p is None or len(p) < 12: return None
    q, ok, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(21, 21), maxLevel=3); ok = ok.ravel() == 1
    if ok.sum() < 12: return None
    c = np.float32([a.shape[1] / 2, a.shape[0] / 2]); M, inl = cv2.estimateAffinePartial2D(p[ok] - c, q[ok] - c, ransacReprojThreshold=1.0)
    if M is None or inl.mean() < .35: return None
    return float(np.hypot(M[0, 0], M[1, 0])), float(np.degrees(np.arctan2(M[1, 0], M[0, 0]))), float(M[0, 2]), float(M[1, 2])

def outlines(im):
    """dark strokes: thin dark shapes with lighter pixels on both sides"""
    k = 1080 / im.shape[1]; L = cv2.cvtColor(im, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32) / 2.55
    dark = (L < 28).astype(np.uint8); r = int(round(34 / k)) | 1; wide = cv2.morphologyEx(dark, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r)))
    thin = dark & (1 - cv2.dilate(wide, np.ones((3, 3), np.uint8))); n, lab, st, _ = cv2.connectedComponentsWithStats(thin, connectivity=8)
    keep = np.zeros(n, bool); keep[1:] = np.maximum(st[1:, 2], st[1:, 3]) * k > 40; m = keep[lab].astype(np.uint8)
    if m.sum() < 200: return None
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5); ridge = (d >= cv2.dilate(d, np.ones((3, 3), np.uint8)) - 1e-6) & (m > 0)
    v = np.sort(2 * d[ridge] - 1) * k; v = v[v >= 2.5]; # below that it is texture, not a drawn line
    if not len(v): return None
    v = np.repeat(v, np.maximum(1, v.astype(int))) # count by inked area, so specks do not outvote real strokes
    return dict(width=v, cover=float(m.mean()), ink=np.median(im[m > 0], axis=0)[::-1].tolist(), bold=float(wide.mean()))

def measure(f):
    w, h0, fps, dur = probe(f); h = int(round(h0 * W / w / 2)) * 2; prev = pg = ph = None; diff, mv = [], []
    for im in small(f, h):
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); hist = cv2.calcHist([cv2.cvtColor(im, cv2.COLOR_BGR2HSV)], [0, 1, 2], None, [12, 6, 6], [0, 180, 0, 256, 0, 256]); hist /= hist.sum()
        if prev is not None:
            m = motion(pg, g); err = float(np.abs(im.astype(np.int16) - prev).mean()) / 255; res = err
            if m: # what is left once the camera move is taken out
                s, rot, x, y = m; c, sn = s * np.cos(np.radians(rot)), s * np.sin(np.radians(rot)); A = np.float32([[c, -sn, x + W / 2 - c * W / 2 + sn * h / 2], [sn, c, y + h / 2 - sn * W / 2 - c * h / 2]])
                res = float(np.abs(cv2.warpAffine(prev, A, (W, h), borderMode=cv2.BORDER_REPLICATE).astype(np.int16) - im).mean()) / 255
            diff.append((min(err, res), .5 * float(np.abs(hist - ph).sum()), m is None)); mv.append(m)
        prev, pg, ph = im, g, hist
    # a cut: a jump that stands out from the frames around it
    D = np.array([a + .35 * b + (.03 if c else 0) for a, b, c in diff]); cuts = []
    for i in range(len(D)):
        near = np.r_[D[max(0, i - 6):i], D[i + 1:i + 7]]
        if D[i] > .13 and D[i] > 2.2 * np.median(near) + .03 and D[i] == D[max(0, i - 4):i + 5].max(): cuts.append(i + 1)
    n = len(D) + 1; edge = [0, *cuts, n]; shots = np.diff(edge) / fps
    # camera: per shot, ignoring the frames right at a cut
    per = []
    for a, b in zip(edge, edge[1:]):
        q = [x for x in mv[a:b - 1] if x]
        if len(q) < 4: continue
        q = np.array(q); per.append([100 * np.median(np.log(q[:, 0])) * fps, np.median(q[:, 2]) * fps / W * 100, np.median(q[:, 3]) * fps / W * 100, np.median(np.abs(q[:, 1])) * fps, float(np.abs(np.diff(q[:, 2:4], axis=0)).mean()) / W * 1080])
    P = np.array(per); pan = np.hypot(P[:, 1], P[:, 2]); z = P[:, 0]; still = (np.abs(z) < 1) & (pan < 1.5)
    # stills, evenly spread
    cols, lum, outs, grid, N = [], [], [], [], 24
    for i in range(N):
        r = sp.run(['ffmpeg', '-v', 'error', '-ss', f'{dur * (i + .5) / N:.3f}', '-i', f, '-frames:v', '1', '-pix_fmt', 'bgr24', '-f', 'rawvideo', '-'], capture_output=True).stdout
        if len(r) != w * h0 * 3: continue
        im = np.frombuffer(r, np.uint8).reshape(h0, w, 3); o = outlines(im); o and outs.append(o); s = cv2.resize(im, (W, h), interpolation=cv2.INTER_AREA); cols.append(s[::3, ::3].reshape(-1, 3)); lab = cv2.cvtColor(s, cv2.COLOR_BGR2LAB).astype(np.float32); lum.append(lab.reshape(-1, 3)); grid.append(cv2.resize(lab[..., 0] / 2.55, (3, 3), interpolation=cv2.INTER_AREA))
    C = np.concatenate(cols); hsv = cv2.cvtColor(C[None], cv2.COLOR_BGR2HSV)[0]; LAB = np.concatenate(lum); L = LAB[:, 0] / 2.55; ch = np.hypot(LAB[:, 1] - 128, LAB[:, 2] - 128)
    _, lb, ce = cv2.kmeans(np.float32(cv2.cvtColor(C[None], cv2.COLOR_BGR2LAB)[0]), 8, None, (3, 40, .5), 3, cv2.KMEANS_PP_CENTERS) if cv2.setRNGSeed(1) is None else 0
    sh = np.bincount(lb.ravel(), minlength=8) / len(lb); rgb = cv2.cvtColor(np.uint8(ce)[None], cv2.COLOR_LAB2RGB)[0]; od = np.argsort(-sh)
    lo, hi = np.percentile(L, [20, 80]); G = np.mean(grid, axis=0); wd = np.concatenate([o['width'] for o in outs]) if outs else np.array([0.]); r1 = lambda x, k=1: round(float(x), k)
    return dict(file=os.path.basename(f), seconds=r1(dur), fps=r1(fps), size=f'{w}x{h0}',
        shots=dict(count=len(shots), mean=r1(shots.mean(), 2), median=r1(np.median(shots), 2), shortest=r1(shots.min(), 2), longest=r1(shots.max(), 2), under_1s=r1(100 * (shots < 1).mean()), over_3s=r1(100 * (shots > 3).mean()), first=r1(shots[0], 2), cuts_per_min=r1(len(cuts) / dur * 60), cuts=[r1(c / fps, 2) for c in cuts]),
        camera=dict(still_shots=r1(100 * still.mean()), push_in=r1(100 * (z >= 1).mean()), pull_out=r1(100 * (z <= -1).mean()), zoom_per_s=r1(np.median(np.abs(z)), 2), pan_per_s=r1(np.median(pan), 2), roll_deg_per_s=r1(np.median(P[:, 3]), 2), shake_px=r1(np.median(P[:, 4]), 2), tracked=r1(100 * np.mean([m is not None for m in mv]))),
        colour=dict(palette=[['#%02x%02x%02x' % tuple(rgb[i]), r1(100 * sh[i])] for i in od], saturation=r1(hsv[:, 1].mean() / 2.55), vivid=r1(100 * ((hsv[:, 1] > 150) & (hsv[:, 2] > 100)).mean()), grey=r1(100 * (ch < 8).mean()), warm=r1(100 * (LAB[:, 2] > 136).mean()), cool=r1(100 * (LAB[:, 2] < 120).mean())),
        light=dict(brightness=r1(L.mean()), contrast=r1(L.std()), darkest5=r1(np.percentile(L, 5)), brightest5=r1(np.percentile(L, 95)), dark_area=r1(100 * (L < 20).mean()), bright_area=r1(100 * (L > 85).mean()), top_minus_bottom=r1(G[0].mean() - G[2].mean()), left_minus_right=r1(G[:, 0].mean() - G[:, 2].mean()), centre_minus_corners=r1(G[1, 1] - G[[0, 0, 2, 2], [0, 2, 0, 2]].mean()), highlight_warmth=r1(LAB[L > hi, 2].mean() - 128), shadow_warmth=r1(LAB[L < lo, 2].mean() - 128)),
        outline=dict(width_px=r1(np.median(wd)), width_mid_half=[r1(x) for x in np.percentile(wd, [25, 75])], thick10=r1(np.percentile(wd, 90)), cover=r1(100 * np.mean([o['cover'] for o in outs] or [0])), colour='#%02x%02x%02x' % tuple(int(x) for x in np.median([o['ink'] for o in outs], axis=0)) if outs else None, frames_with=r1(100 * len(outs) / N)))

if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(measure, sys.argv[2:]))
    json.dump(R, open(sys.argv[1], 'w'), indent=1)
    for r in R: print(r['file'], json.dumps({k: {a: b for a, b in v.items() if a != 'cuts'} for k, v in r.items() if isinstance(v, dict)}))
