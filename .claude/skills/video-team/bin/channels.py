#!/usr/bin/env python3
"""Reads what-if channels from their public YouTube pages.   python3 .claude/skills/video-team/bin/channels.py @handle [@handle ...]
Titles, views, lengths and ages of the newest and the most watched videos go to research/videos.csv; channels that are not named keep their rows.
Slowly, one page after the other. If YouTube answers with its bot check, it stops: that is a no, and it is respected."""
import csv, json, os, re, statistics as st, sys, time, urllib.error, urllib.request
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'research', 'videos.csv'); HEAD = 'channel,id,title,views,minutes,age_days,times_neighbours,likes'.split(','); NUM = {None: 1, 'K': 1e3, 'M': 1e6, 'B': 1e9, 'thousand': 1e3, 'million': 1e6, 'billion': 1e9}
class No(Exception): pass
def page(url, data=None):
    r = urllib.request.Request(url, data, {'Accept-Language': 'en-US,en;q=0.9', **({'Content-Type': 'application/json'} if data else {})})
    try:
        with urllib.request.urlopen(r, timeout=30) as x: s = x.read().decode('utf-8', 'replace'); at = x.geturl()
    except (urllib.error.URLError, OSError) as e: raise No(f'YouTube does not answer: {e}')
    if 'google.com/sorry' in at or 'consent.youtube.com' in at: raise No('YouTube shows its bot check')
    time.sleep(1.5); return s
def walk(o, k):
    for a, b in (o.items() if isinstance(o, dict) else enumerate(o) if isinstance(o, list) else ()):
        if a == k: yield b
        yield from walk(b, k)
def number(t): m = re.search(r'([\d.,]+)\s*(K|M|B|thousand|million|billion)?', t or ''); return int(float(m[1].replace(',', '')) * NUM[m[2]]) if m else 0
def days(a): m = re.match(r'(?:Streamed )?(\d+) (minute|hour|day|week|month|year)', a or ''); return int(m[1]) * dict(minute=1 / 1440, hour=1 / 24, day=1, week=7, month=30, year=365)[m[2]] if m else 0
def rows(d):
    for v in walk(d, 'lockupViewModel'):
        m = v.get('metadata', {}).get('lockupMetadataViewModel', {}); part = [p.get('accessibilityLabel') or p.get('text', {}).get('content') or '' for r in m.get('metadata', {}).get('contentMetadataViewModel', {}).get('metadataRows', []) for p in r.get('metadataParts', [])]; L = next((b.get('text') for b in walk(v, 'thumbnailBadgeViewModel') if re.fullmatch(r'[\d:]+', b.get('text') or '')), ''); t = m.get('title', {}).get('content')
        if v.get('contentId') and t and L: yield dict(id=v['contentId'], title=t, views=number(next((p for p in part if 'view' in p), '')), minutes=round(sum(int(x) * 60 ** k for k, x in enumerate(reversed(L.split(':')))) / 60, 1), age_days=round(days(next((p for p in part if 'ago' in p), '')), 1))
def channel(h):
    s = page(f'https://www.youtube.com/@{h}/videos'); m = re.search(r'var ytInitialData = (\{.*?\});</script>', s)
    if not m: raise No('the page has no list of videos (wrong handle, or the bot check)')
    d = json.loads(m[1]); key, ver = (re.search(rf'"{k}":"([^"]+)"', s)[1] for k in ('INNERTUBE_API_KEY', 'INNERTUBE_CLIENT_VERSION')); got, new = {}, []
    ask = lambda t: json.loads(page(f'https://www.youtube.com/youtubei/v1/browse?key={key}', json.dumps(dict(context=dict(client=dict(clientName='WEB', clientVersion=ver, hl='en', gl='US')), continuation=t)).encode())); more = lambda o: next((x['continuationEndpoint']['continuationCommand']['token'] for x in walk(o, 'continuationItemRenderer') if 'continuationCommand' in x.get('continuationEndpoint', {})), None)
    for o in [d]: [got.setdefault(r['id'], r) for r in rows(o)]
    t, n = more(d), 0
    while t and n < 4:
        o = ask(t); before = len(got); [got.setdefault(r['id'], r) for r in rows(o)]; t, n = more(o), n + 1
        if len(got) == before: break
    new = list(got)
    for c in walk(d, 'chipViewModel'):
        if c.get('text') == 'Popular': [got.setdefault(r['id'], r) for r in rows(ask(next(walk(c, 'continuationCommand'))['token']))]
    line = [got[i] for i in new if got[i]['views']]
    for i, r in enumerate(line):   # against the 8 uploads before and after. The first day and a half says little
        near = [x['views'] for x in line[max(0, i - 8):i] + line[i + 1:i + 9]]; r['times_neighbours'] = round(r['views'] / st.median(near), 2) if near and r['age_days'] >= 1.5 else ''
    return [dict(channel=h, likes='', **{'times_neighbours': '', **r}) for r in got.values() if r['views']]
def main(names):
    old = list(csv.DictReader(open(OUT, encoding='utf-8'))) if os.path.exists(OUT) else []; likes = {r['id']: r['likes'] for r in old}; done = {}
    for h in names:
        h = h.rstrip('/').split('/')[-1].lstrip('@')
        try: done[h] = channel(h)
        except No as e: print(f'@{h}: {e}. Stopping here; what was read so far is kept.'); break
        v = done[h]; print(f"@{h}: {len(v)} videos, middle {st.median(x['views'] for x in v):,.0f} views, best {max(v, key=lambda x: x['views'])['title']}")
    keep = [r for r in old if r['channel'] not in done]; new = [{k: (r.get(k) or likes.get(r['id'], '') if k == 'likes' else r.get(k, '')) for k in HEAD} for v in done.values() for r in sorted(v, key=lambda x: -x['views'])]
    if done:
        with open(OUT, 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, HEAD); w.writeheader(); w.writerows(sorted(keep + new, key=lambda r: r['channel']))
        print(len(keep) + len(new), 'videos in', OUT)
if __name__ == '__main__':
    if len(sys.argv) < 2: print(__doc__)
    else: main(sys.argv[1:])
