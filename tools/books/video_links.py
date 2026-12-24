"""Link every clip that is really online on our own video sites; write content/media/links.json.

python tools/books/video_links.py [--write] [--all] [--only A0324,A0465] [--base https://pothikroy.github.io] [--animations D:/.../animations] [--videos D:/.../website/videos]
Asks <base>/mjp-videos-<volume>/<clip id>.mp4 for each clip in the tracker: linked only if it answers and has the size of
<videos>/mjp-videos-<volume>/<clip id>.mp4, the published clip with its music (the clips in animations have none and are smaller).
Clips already linked are asked again only with --all; one that is gone then loses its link ("coming soon"). Drive and YouTube links are never changed.
It asks slowly and waits when the server says "too many requests": no answer is never taken as "missing".
"""
import argparse, collections, csv, http.client, json, time
from pathlib import Path
from urllib.parse import urlsplit
ROOT = Path(__file__).resolve().parents[2]; L = ROOT / 'content/media/links.json'
a = argparse.ArgumentParser(); a.add_argument('--write', action='store_true'); a.add_argument('--all', action='store_true'); a.add_argument('--only', default='', help='ask only for these codes'); a.add_argument('--base', default='https://pothikroy.github.io')
a.add_argument('--animations', type=Path, default=Path('D:/Book Generation/animations')); a.add_argument('--videos', type=Path, default=Path('D:/Book Generation/website/videos')); a = a.parse_args()
if not all((a.videos / f'mjp-videos-{v}').is_dir() for v in range(1, 6)): raise SystemExit(f'no video folders in {a.videos}; nothing was written')
u = urlsplit(a.base); Con = http.client.HTTPSConnection if u.scheme == 'https' else http.client.HTTPConnection; con = Con(u.netloc, timeout=30)
def ask(path):
    global con
    for t in range(8):
        try:
            con.request('HEAD', u.path.rstrip('/') + path); r = con.getresponse(); r.read()
            if r.status in (200, 404): return r.status, int(r.headers.get('Content-Length') or 0)
            wait = 60 if r.status == 429 else 5
        except (OSError, http.client.HTTPException): wait = 5
        con.close(); con = Con(u.netloc, timeout=30); print('waiting', wait, 's', flush=True); time.sleep(wait)
    raise SystemExit('the server does not answer; nothing was written. Run again later: ' + path)
old = json.loads(L.read_text('utf8')) if L.exists() else {}; new = dict(old); n = collections.Counter(); bad, missing, gone = [], [], []
for r in csv.DictReader(open(a.animations / 'video-tracker.csv', encoding='utf-8-sig', newline='')):
    k, want = r['code'], f"g:{r['volume']}/{r['id']}"; had = old.get(k)
    if a.only and k not in a.only.split(','): continue
    if had and had[:2] != 'g:': n['from Drive or YouTube, left alone'] += 1; continue
    if had == want and not a.all: n['linked before'] += 1; continue
    status, size = ask(f"/mjp-videos-{r['volume']}/{r['id']}.mp4"); time.sleep(.15 if u.scheme == 'https' else 0)
    f = a.videos / f"mjp-videos-{r['volume']}" / f"{r['id']}.mp4"
    if status == 200 and f.exists() and size == f.stat().st_size: new[k] = want; n['online'] += 1; continue
    (bad if status == 200 else missing).append(r['id'])
    if had: gone.append(r['id']); new.pop(k)
print(dict(n), '| links', len(old), '->', len(new))
for t, x in (('not online yet', missing), ('online but not the same size as the local file (older or cut off), not linked', bad), ('was linked, now removed', gone)): print(f'{t}: {len(x)}', *x[:15], '...' if len(x) > 15 else '')
if a.write: L.write_text(json.dumps(dict(sorted(new.items())), indent=0) + '\n', 'utf8', newline='\n'); print('written:', L.name, '- now run media.py and the tests')
