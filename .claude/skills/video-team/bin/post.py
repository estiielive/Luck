#!/usr/bin/env python3
"""Posts a finished production, and only one that the gate lets through.   python3 .claude/skills/video-team/bin/post.py <command>

  pack NAME                  everything for uploading by hand, in productions/NAME/pack (no login needed)
  login client_secret.json   once, on YOUR OWN computer: opens the browser, you say yes at Google
  send NAME [--public | --at 2027-01-05T17:00:00Z]     upload film, thumbnail and captions. Without a flag the film stays private

Both `pack` and `send` count the score again first. Under 95 for the video or for the thumbnail, nothing leaves this computer.
The login is kept in ~/.config/video-team/youtube.json on your computer, readable only by you. It never goes into the repository or a chat."""
import http.server, json, mimetypes, os, re, secrets, shutil, sys, threading, time, urllib.error, urllib.parse, urllib.request, webbrowser
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import team
LOGIN = os.path.join(os.environ.get('XDG_CONFIG_HOME', os.path.expanduser('~/.config')), 'video-team', 'youtube.json'); API = 'https://www.googleapis.com'; TOKEN = 'https://oauth2.googleapis.com/token'
SCOPES = 'https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.force-ssl'

def passed(name):   # the one door. Everything that leaves goes through here
    v = team.gate(name, fresh=True); team.show(v)
    if not v['pass_']: raise team.Stop(f'"{name}" stays here.')
    return team.Production(name), v

def details(p):
    a = p.about; text = a['description'].strip()
    if a.get('chapters'): text += '\n\n' + '\n'.join(f'{t} {n}' for t, n in a['chapters'])
    if len(text.encode()) > 5000 or '<' in text or '>' in text: raise team.Stop('The description is too long, or has < or > in it, which YouTube refuses')
    return dict(title=a['title'], description=text, tags=a.get('tags', []))

def pack(name):
    p, v = passed(name); d = p.dir + '/pack'; os.makedirs(d, exist_ok=True); t = details(p); film = p.file('video'); to = d + '/film' + os.path.splitext(film)[1]
    if os.path.lexists(to): os.remove(to)
    try: os.link(os.path.realpath(film), to)
    except OSError: shutil.copy(film, to)
    shutil.copy(p.file('thumbnail'), d + '/thumbnail' + os.path.splitext(p.file('thumbnail'))[1]); cap = p.file('captions')
    if p.about.get('captions') and os.path.isfile(cap): shutil.copy(cap, d)
    open(d + '/title.txt', 'w', encoding='utf-8').write(t['title'] + '\n'); open(d + '/description.txt', 'w', encoding='utf-8').write(t['description'] + '\n'); open(d + '/tags.txt', 'w', encoding='utf-8').write(', '.join(t['tags']) + '\n'); print('Ready to upload by hand:', d)

# ---- login, on the owner's computer
def ask(url, data=None, headers={}, method=None):
    r = urllib.request.Request(url, data, headers, method=method)
    try:
        with urllib.request.urlopen(r, timeout=300) as x: return x.status, dict(x.headers), x.read()
    except urllib.error.HTTPError as e: return e.code, dict(e.headers), e.read()

def login(file):
    c = json.load(open(file)); c = c.get('installed') or c.get('web')
    if not c: raise team.Stop('That is not a client_secret.json of the type "Desktop app"')
    got, state, proof = {}, secrets.token_urlsafe(24), secrets.token_urlsafe(48)
    class Page(http.server.BaseHTTPRequestHandler):
        def do_GET(s): q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(s.path).query)); ok = q.get('state') == state and 'code' in q; got.update(q if ok else {}); s.send_response(200 if ok else 400); s.send_header('Content-Type', 'text/plain; charset=utf-8'); s.end_headers(); s.wfile.write(b'Done. You can close this window.' if ok else b'That did not work.')
        def log_message(s, *a): pass
    srv = http.server.HTTPServer(('127.0.0.1', 0), Page); back = f'http://127.0.0.1:{srv.server_port}'; threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = 'https://accounts.google.com/o/oauth2/v2/auth?' + urllib.parse.urlencode(dict(client_id=c['client_id'], redirect_uri=back, response_type='code', scope=SCOPES, access_type='offline', prompt='consent', state=state, code_challenge=proof, code_challenge_method='plain')); print('Say yes in the browser. If it does not open, go to:\n' + url); webbrowser.open(url); end = time.time() + 300
    while 'code' not in got and time.time() < end: time.sleep(.3)
    srv.shutdown()
    if 'code' not in got: raise team.Stop('No answer from the browser within 5 minutes')
    s, _, b = ask(TOKEN, urllib.parse.urlencode(dict(client_id=c['client_id'], client_secret=c['client_secret'], code=got['code'], code_verifier=proof, grant_type='authorization_code', redirect_uri=back)).encode()); t = json.loads(b)
    if s != 200 or 'refresh_token' not in t: raise team.Stop('Google said no: ' + str(t.get('error_description') or t.get('error') or s))
    os.makedirs(os.path.dirname(LOGIN), mode=0o700, exist_ok=True); fd = os.open(LOGIN, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600); os.write(fd, json.dumps(dict(client_id=c['client_id'], client_secret=c['client_secret'], refresh_token=t['refresh_token'])).encode()); os.close(fd); print('Logged in. Kept in', LOGIN)

def key():
    l = team.load(LOGIN)
    if not l: raise team.Stop('No YouTube login on this computer. Use `post.py login client_secret.json` on your own computer, or `post.py pack NAME` and upload by hand')
    s, _, b = ask(TOKEN, urllib.parse.urlencode(dict(l, grant_type='refresh_token')).encode()); t = json.loads(b)
    if s != 200: raise team.Stop('The login has run out. Log in again: ' + str(t.get('error_description') or t.get('error')))
    return {'Authorization': 'Bearer ' + t['access_token']}

def body(p, how, at):
    st = dict(privacyStatus='public' if how == 'public' else 'private', selfDeclaredMadeForKids=bool(p.about.get('made_for_kids')), containsSyntheticMedia=bool(p.about.get('looks_real')))
    if at: st['publishAt'] = at
    return dict(snippet=dict(details(p), categoryId=str(p.about.get('category', 1)), defaultLanguage='en', defaultAudioLanguage='en'), status=st)   # 1 = Film & Animation

def upload(f, url, meta, auth):   # in pieces, and it goes on where it stopped
    size = os.path.getsize(f); kind = mimetypes.guess_type(f)[0] or 'application/octet-stream'; s, h, b = ask(url, json.dumps(meta).encode(), {**auth, 'Content-Type': 'application/json; charset=UTF-8', 'X-Upload-Content-Length': str(size), 'X-Upload-Content-Type': kind}, 'POST'); place = {k.lower(): v for k, v in h.items()}.get('location')
    if s != 200 or not place: raise team.Stop(f'YouTube refused the upload ({s}): ' + b.decode(errors='replace')[:400])
    at, piece, tries = 0, 32 << 20, 0
    with open(f, 'rb') as x:
        while at < size:
            x.seek(at); d = x.read(piece)
            try: s, h, b = ask(place, d, {'Content-Range': f'bytes {at}-{at + len(d) - 1}/{size}'}, 'PUT')
            except OSError: s, h, b = 0, {}, b''
            if s in (200, 201): return json.loads(b)
            if s == 308: at, tries = int({k.lower(): v for k, v in h.items()}.get('range', 'bytes=0--1').split('-')[-1]) + 1, 0; print(f'{at / size * 100:5.1f}%', flush=True); continue
            tries += 1
            if tries > 6 or s in (400, 401, 403, 404): raise team.Stop(f'The upload stopped ({s}): ' + b.decode(errors='replace')[:400])
            time.sleep(2 ** tries); s, h, b = ask(place, b'', {'Content-Range': f'bytes */{size}'}, 'PUT')
            if s in (200, 201): return json.loads(b)
            if s == 308: at = int({k.lower(): v for k, v in h.items()}.get('range', 'bytes=0--1').split('-')[-1]) + 1
    raise team.Stop('The upload ended without an answer from YouTube')

def send(name, how='private', at=None):
    p, v = passed(name)
    if at and not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ', at): raise team.Stop('The time looks like this: 2027-01-05T17:00:00Z')
    if done := team.load(p.dir + '/posted.json'): raise team.Stop('This production has been posted already: ' + done['link'])
    auth = key(); r = upload(p.file('video'), API + '/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status', body(p, how, at), auth); link = 'https://youtu.be/' + r['id']; o = dict(id=r['id'], link=link, asked=dict(how=how, at=at), scores=v['scores'], marks=v['marks'], when=v['when'], notes=[]); team.save(p.dir + '/posted.json', o)
    f = p.file('thumbnail'); s, _, b = ask(f"{API}/upload/youtube/v3/thumbnails/set?videoId={r['id']}&uploadType=media", open(f, 'rb').read(), {**auth, 'Content-Type': mimetypes.guess_type(f)[0]}, 'POST')
    if s != 200: o['notes'].append(f'THUMBNAIL NOT SET ({s}). Own thumbnails need a channel with a verified phone number'); ask(f"{API}/youtube/v3/videos?part=status", json.dumps(dict(id=r['id'], status=dict(body(p, 'private', None)['status']))).encode(), {**auth, 'Content-Type': 'application/json'}, 'PUT')   # never public without its thumbnail
    s, _, b = ask(f"{API}/youtube/v3/videos?part=status&id={r['id']}", headers=auth); now = (json.loads(b).get('items') or [{}])[0].get('status', {}) if s == 200 else {}; o['now'] = now; team.save(p.dir + '/posted.json', o)
    print('\n' + link, '-', now.get('privacyStatus', 'state unknown'), *([f"goes public at {now['publishAt']}"] if now.get('publishAt') else []), *o['notes'], sep='\n')
    if how == 'public' and now.get('privacyStatus') != 'public': print('You asked for public, YouTube says otherwise. Look at it in YouTube Studio.')

if __name__ == '__main__':
    a = sys.argv[1:]
    try:
        if len(a) == 2 and a[0] == 'pack': pack(a[1])
        elif len(a) == 2 and a[0] == 'login': login(a[1])
        elif len(a) >= 2 and a[0] == 'send' and set(a[2:]) <= {'--public'}: send(a[1], 'public' if '--public' in a else 'private')
        elif len(a) == 4 and a[0] == 'send' and a[2] == '--at': send(a[1], at=a[3])
        else: print(__doc__); sys.exit(2 if a else 0)
    except team.Stop as e: print('Stopped:', e, file=sys.stderr); sys.exit(1)
