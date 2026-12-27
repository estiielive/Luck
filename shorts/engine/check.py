"""Checks a finished episode: stream lengths, loudness, frozen/black frames, and whether the narration is still intelligible in the final mix."""
import sys, json, subprocess as sp, re, difflib, numpy as np, sherpa_onnx as so
ep = sys.argv[1].rstrip('/'); f = f"{ep}/{ep.split('/')[-1]}.mp4"; C = __file__.rsplit('/', 2)[0] + '/.cache/'
print(sp.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,width,height,nb_frames,duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.replace('\n', ' | '))
pic = sp.Popen(['ffmpeg', '-hide_banner', '-i', f, '-vf', 'scale=270:-1,blackdetect=d=0.1:pix_th=0.06,freezedetect=n=0.0005:d=0.4', '-af', 'ebur128=peak=true', '-f', 'null', '-'], stderr=sp.PIPE, text=True) # runs while the speech check below does its work
x = np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, 'float32')
z = C + 'sherpa-onnx-zipformer-small-en-2023-06-26/'; r = so.OfflineRecognizer.from_transducer(encoder=z+'encoder-epoch-99-avg-1.onnx', decoder=z+'decoder-epoch-99-avg-1.onnx', joiner=z+'joiner-epoch-99-avg-1.onnx', tokens=z+'tokens.txt', num_threads=2)
n = lambda s: re.sub(r"[^a-z0-9 ]", '', s.lower()).split(); ok = tot = 0
for L in json.load(open(ep + '/build/timing.json'))['lines']:
    s = r.create_stream(); s.accept_waveform(16000, x[max(0, int(L['start']*16000)-3200): int(L['end']*16000)+3200]); r.decode_stream(s); a = n(' '.join(w[0] for w in L['words'])); b = n(s.result.text)
    k = sum(m.size for m in difflib.SequenceMatcher(None, a, b, False).get_matching_blocks()); ok += k; tot += len(a)
    if k < .7*len(a): print('  unclear:', ' '.join(a), '->', ' '.join(b))
print(f'words recognised through the music: {ok}/{tot}')
e = pic.communicate()[1]
print('loudness', re.findall(r'I:\s+(-?[\d.]+ LUFS)', e)[-1], 'peak', re.findall(r'Peak:\s+(-?[\d.]+)', e)[-1], '| black:', re.findall(r'black_start:\S+ black_end:\S+', e) or 'none', '| freeze:', re.findall(r'freeze_start: \S+', e) or 'none')
