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
    # every shot gets a process of its own: the shaders it needed go with it, and if one dies (no memory left), only its shot is drawn again
    def limit():   # what this shell may use, in MB: a container often allows less than the machine has
        for f in ('/sys/fs/cgroup/memory.max', *(f'/sys/fs/cgroup/memory{l.split(":")[2].strip()}/memory.limit_in_bytes' for l in open('/proc/self/cgroup') if ':memory:' in l)):
            try: return min(int(open(f).read()) >> 20, 1 << 24)
            except (OSError, ValueError): pass
        return 1 << 24
    def spare():   # free memory in MB, counting what the running ones will still take
        m = {l.split(':')[0]: int(l.split()[1]) // 1024 for l in open('/proc/meminfo')}['MemAvailable']; used = {p.pid: rss(p.pid) for p, _, _ in run}; now = time.time()
        return min(m, cap - sum(used.values()) - 600) - sum(max(0, need - used[p.pid]) for p, c, t in run if now - t < 60)
    def rss(pid):   # the whole family: xvfb-run, X server, renderer, ffmpeg
        try: kids = open(f'/proc/{pid}/task/{pid}/children').read().split(); return int(open(f'/proc/{pid}/statm').read().split()[1]) * 4 // 1024 + sum(rss(k) for k in kids)
        except OSError: return 0
    import signal
    need = 2900 if a.fine else 1500; cap = limit(); wait = list(left); run = []; done = set(); tries = {}; got = 0; last = 0
    while wait or run:
        for r in list(run):
            p, c, t = r; n = c['name']
            if p.poll() is None: continue
            run.remove(r)   # the program renames a clip when it is complete
            f = B + f'/clips/{n}.mp4'
            if p.returncode == 0 and os.path.exists(f) and os.path.getmtime(f) > t: open(key(n), 'w').write(sha(B + f'/shots/{n}.bin')); done.add(n); got += round(c['dur'] * FPS); print(f"{n} {time.time() - t:.0f} s", flush=True)
            else:
                tries[n] = tries.get(n, 0) + 1; print(f"{n} stopped ({p.returncode}), try {tries[n]}: {open(B + f'/logs/{n}.txt').read()[-200:].strip()}", flush=True)
                if tries[n] < 3: wait.insert(0, c)
        spent = time.time() - start; open(B + '/progress.txt', 'w').write(f'{len(done)}/{len(left)} shots, {got}/{frames} frames, {spent / 60:.1f} min, {got / max(spent, 1):.2f} frames/s\n')
        if spent > a.minutes * 60: [os.killpg(p.pid, signal.SIGTERM) for p, _, _ in run]; print('time is up, the next run goes on from here'); break
        if wait and len(run) < a.procs and time.time() - last > 2 and (not run or spare() > need):
            c = wait.pop(0); n = c['name']; os.makedirs(B + '/logs', exist_ok=True); last = time.time()
            if os.path.exists(key(n)): os.remove(key(n))
            run.append((subprocess.Popen(['xvfb-run', '-a', 'build/meadow_film', *(['--fine'] if a.fine else []), '--crf', a.crf, '--movie', B + f'/clips/{n}.mp4', B + f'/shots/{n}.bin'], cwd=ROOT, env={**os.environ, 'LP_NUM_THREADS': '1'}, stdout=open(B + f'/logs/{n}.txt', 'w'), stderr=subprocess.STDOUT, start_new_session=True), c, last))
        time.sleep(1)
    print(open(B + '/progress.txt').read()); missing = [c['name'] for c in left if c['name'] not in done]
    if missing: print('missing:', *missing); sys.exit(1)
if 'sound' in steps: subprocess.run([PY, KIT + '/bin/sound.py', film], check=True)
if 'join' in steps:
    miss = todo(); assert not miss, ('not drawn yet:', [c['name'] for c in miss]); open(B + '/clips.txt', 'w').write(''.join(f"file 'clips/{c['name']}.mp4'\n" for c in cut)); out = B + f'/{os.path.basename(film)}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', B + '/clips.txt', '-i', B + '/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True)
    print(out, subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,size', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout)
