"""Find free recordings on Openverse: python engine/openverse.py OUT.json "words" ["words" ...]  (add :music for whole tracks)
Only licences a monetised video may use: CC0, public domain, CC BY (credit needed). Polite: one request every 3 s."""
import sys, json, time, os, urllib.request, urllib.parse
out = sys.argv[1]; R = json.load(open(out)) if os.path.exists(out) else {}
for q in sys.argv[2:]:
    if q in R: continue
    w, m = q.replace(':music', ''), q.endswith(':music'); u = 'https://api.openverse.org/v1/audio/?' + urllib.parse.urlencode({'q': w, 'license': 'cc0,by,pdm', 'page_size': 20, 'filter_dead': 'false', **({'category': 'music'} if m else {'source': 'freesound'})})
    try: d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'shorts-maker/1.0'}), timeout=30))
    except Exception as e: print(q, 'failed', getattr(e, 'code', ''), e, (e.read()[:200] if hasattr(e, 'read') else '')); time.sleep(5); continue
    R[q] = [dict(id=r['foreign_identifier'] if 'foreign_identifier' in r else r['id'], title=r['title'], by=r['creator'], lic=r['license'], ver=r['license_version'], s=round((r['duration'] or 0) / 1000, 1), url=r['url'], page=r['foreign_landing_url'], src=r['source'], tags=[t['name'] for t in (r['tags'] or [])][:8]) for r in d['results']]
    json.dump(R, open(out, 'w'), indent=0); time.sleep(3)
