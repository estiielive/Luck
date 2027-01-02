"""Mouth shapes: loudness of every voice line at 12 steps a second -> voice/env.json {id: '0349…'}"""
import json, numpy as np, soundfile as sf, os
H = os.path.dirname(os.path.abspath(__file__)); out = {}
for l in json.load(open(H + '/voice/lines.json')):
    x, sr = sf.read(f"{H}/voice/{l['id']}.wav", dtype='float32'); n = sr // 12; r = [float(np.sqrt((x[i:i + n] ** 2).mean())) for i in range(0, len(x), n)]; m = max(np.percentile(r, 92), 1e-4); out[l['id']] = ''.join(str(int(min(9, 9.5 * max(0, v / m - .12)))) for v in r)
json.dump(out, open(H + '/voice/env.json', 'w')); print(len(out))
