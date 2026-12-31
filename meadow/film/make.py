"""Makes a film from its script and shots:  python3 film/make.py film/one-second [steps ...] [--only name name*] [--procs 4] [--minutes 100]
Steps: shots (write what everybody does), render (draw what has changed), sound (mix), join (one file). Without steps: all of them.
--fine: 4K at 60 pictures per second, with larger letters; its files go to build60, next to those of the 24 picture version.
Drawing can be stopped at any time; the next run goes on where this one ended. Only shots that changed are drawn again."""
import argparse, glob, hashlib, json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); KIT = os.path.join(os.path.dirname(ROOT), '.claude/skills/what-if-3d')
ap = argparse.ArgumentParser(); ap.add_argument('film'); ap.add_argument('steps', nargs='*'); ap.add_argument('--only', nargs='*', default=[]); ap.add_argument('--procs', type=int, default=4); ap.add_argument('--minutes', type=float, default=1e9); ap.add_argument('--crf', default='16'); ap.add_argument('--fine', action='store_true'); a = ap.parse_args()
if a.fine: os.environ.update(FILM_FPS='60', FILM_SHARP='2', FILM_BUILD='build60')
FPS = int(os.environ.get('FILM_FPS', 24))
steps = a.steps or ['shots', 'render', 'sound', 'join']; film = os.path.abspath(a.film); first = film + '/build'; B = film + '/' + os.environ.get('FILM_BUILD', 'build'); os.makedirs(B + '/clips', exist_ok=True); os.makedirs(first, exist_ok=True); PY = KIT + '/.venv/bin/python'
if os.path.isdir(film + '/voices') and not os.path.exists(first + '/timing.json'):   # a fresh copy of the project: unpack the recorded voices
    import shutil; os.makedirs(first + '/vo', exist_ok=True); [shutil.copy(film + f'/voices/{n}.json', first) for n in ('timing', 'lines')]
    for f in glob.glob(film + '/voices/*.flac'): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, f"{first}/vo/{os.path.basename(f)[:-5]}.wav"], check=True)
for n in ('vo', 'timing.json', 'lines.json', 'ground.bin'):   # what all versions of a film share
    if B != first and not os.path.lexists(f'{B}/{n}'): os.symlink(f'../build/{n}', f'{B}/{n}')
wanted = lambda n: not a.only or any(n == w or (w.endswith('*') and n.startswith(w[:-1])) for w in a.only)
if 'shots' in steps: subprocess.run([sys.executable, film + '/shots.py', KIT, *a.only], check=True)
cut = json.load(open(B + '/cut.json')); sha = lambda f: hashlib.sha1(open(f, 'rb').read()).hexdigest(); key = lambda n: B + f'/clips/{n}.key'
def todo(): return [c for c in cut if not (os.path.exists(B + f"/clips/{c['name']}.mp4") and os.path.exists(key(c['name'])) and open(key(c['name'])).read() == sha(B + f"/shots/{c['name']}.bin"))]
if 'render' in steps:
    left = [c for c in todo() if wanted(c['name'])]; frames = sum(round(c['dur'] * FPS) for c in left); print(f'{len(left)} of {len(cut)} shots to draw, {frames} frames', flush=True); start = time.time()
    # every process takes the next shot from its own queue; the queues are filled so that they end together
    q = [[] for _ in range(a.procs)]; load = [0] * a.procs
    for c in sorted(left, key=lambda c: -c['dur']): i = load.index(min(load)); q[i].append(c); load[i] += c['dur']
    order = {c['name']: i for i, c in enumerate(cut)}; run = []
    for i, l in enumerate(q):
        if not l: continue
        l.sort(key=lambda c: order[c['name']]); f = B + f'/jobs{i}.txt'; open(f, 'w').write(''.join(f"--movie {B}/clips/{c['name']}.mp4 {B}/shots/{c['name']}.bin\n" for c in l))
        for c in l:
            if os.path.exists(key(c['name'])): os.remove(key(c['name']))
        run.append((subprocess.Popen(['xvfb-run', '-a', 'build/meadow_film', *(['--fine'] if a.fine else []), '--crf', a.crf, '--jobs', f], cwd=ROOT, env={**os.environ, 'LP_NUM_THREADS': '1'}, stdout=open(B + f'/render{i}.log', 'w'), stderr=subprocess.STDOUT, start_new_session=True), l)); time.sleep(2)
    done = set()
    while True:
        busy = any(p.poll() is None for p, _ in run)
        for _, l in run:
            for k, c in enumerate(l):   # the program renames a clip when it is complete
                n = c['name']; f = B + f'/clips/{n}.mp4'
                if n not in done and os.path.exists(f) and os.path.getmtime(f) > start: open(key(n), 'w').write(sha(B + f'/shots/{n}.bin')); done.add(n)
        got = sum(round(c['dur'] * FPS) for c in left if c['name'] in done); spent = time.time() - start; open(B + '/progress.txt', 'w').write(f'{len(done)}/{len(left)} shots, {got}/{frames} frames, {spent / 60:.1f} min, {got / max(spent, 1):.2f} frames/s\n')
        if not busy: break
        if spent > a.minutes * 60:
            import signal; [os.killpg(p.pid, signal.SIGTERM) for p, _ in run if p.poll() is None]; print('time is up, the next run goes on from here'); break
        time.sleep(3)
    print(open(B + '/progress.txt').read(), [p.poll() for p, _ in run]); missing = [c['name'] for c in left if c['name'] not in done]
    if missing: print('missing:', *missing); sys.exit(1)
if 'sound' in steps: subprocess.run([PY, KIT + '/bin/sound.py', film], check=True)
if 'join' in steps:
    miss = todo(); assert not miss, ('not drawn yet:', [c['name'] for c in miss]); open(B + '/clips.txt', 'w').write(''.join(f"file 'clips/{c['name']}.mp4'\n" for c in cut)); out = B + f'/{os.path.basename(film)}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', B + '/clips.txt', '-i', B + '/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True)
    print(out, subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,size', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout)
