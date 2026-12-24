"""Match a list of uploaded files to the clips and write content/media/links.json.

python tools/books/drive_links.py LIST [--write] [--check N] [--animations D:/.../animations]
LIST is the table from tools/books/drive-list.gs saved as CSV (name, id, size), or a saved copy of a public
folder page (https://drive.google.com/embeddedfolderview?id=<folder id>). Files are matched by name only.
Without --write it only reports. --check N opens N of the files as a stranger would, with no sign-in, to see that they are shared. A clip that already plays from YouTube or from our own video sites is never changed here.
"""
import argparse, collections, csv, html, json, re, time, urllib.error, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; L = ROOT / 'content/media/links.json'
a = argparse.ArgumentParser(); a.add_argument('list', type=Path); a.add_argument('--write', action='store_true'); a.add_argument('--check', type=int, default=0)
a.add_argument('--animations', type=Path, default=Path('D:/Book Generation/animations')); a = a.parse_args()
raw = a.list.read_text('utf-8-sig')
if '<' in raw[:200]:
    rows = [dict(id=i, name=html.unescape(n)) for i, n in re.findall(r'id="entry-([\w-]+)".*?class="flip-entry-title">([^<]*)<', raw, re.S)]
else: rows = [{k.strip().lower(): (v or '').strip() for k, v in r.items() if k} for r in csv.DictReader(raw.splitlines())]
if not rows or not {'name', 'id'} <= rows[0].keys(): raise SystemExit('no files found in the list; it needs the columns name and id')
clips = {r['id'].lower(): r for r in csv.DictReader(open(a.animations / 'video-tracker.csv', encoding='utf-8-sig', newline=''))}
key = lambda n: re.sub(r'(\s*\(\d+\))$', '', re.sub(r'^copy of\s+', '', re.sub(r'\.mp4$', '', n.strip(), flags=re.I), flags=re.I)).lower()
found, unknown, size = collections.defaultdict(list), [], []
for r in rows:
    c = clips.get(key(r['name']))
    if not c: unknown.append(r['name']); continue
    found[c['code']].append(r['id'])
    f = a.animations / c['file']
    if r.get('size', '').isdigit() and f.exists() and int(r['size']) != f.stat().st_size: size.append(r['name'])
old = json.loads(L.read_text('utf8')) if L.exists() else {}; new = dict(old); same = changed = 0
for k, ids in found.items():
    if old.get(k, 'd:')[:2] != 'd:': continue
    pick = old[k][2:] if old.get(k, '')[2:] in ids else ids[0]            # with two copies, the one already in use stays
    if new.get(k) == 'd:' + pick: same += 1
    else: changed += k in new; new[k] = 'd:' + pick
def show(t, x): print(f'{t}: {len(x)}' + (' | ' + ', '.join(x[:15]) + (' ...' if len(x) > 15 else '') if x else ''))
print(len(rows), 'files in the list;', len(found), 'of', len(clips), 'clips found;', len(new) - len(old), 'new links,', changed, 'changed,', same, 'as before')
show('uploaded twice', [next(c['id'] for c in clips.values() if c['code'] == k) + f' x{len(i)}' for k, i in found.items() if len(i) > 1])
show('not uploaded yet', [c['id'] for c in clips.values() if c['code'] not in found and not new.get(c['code'])])
show('names that match no clip', unknown); show('size differs from the local file (cut-off or older upload)', size)
def public(i):
    try:
        with urllib.request.urlopen(f'https://drive.google.com/file/d/{i}/view', timeout=20) as r: return 'accounts.google.com' not in r.url
    except urllib.error.HTTPError: return False
if a.check:
    ks = sorted(found)[::max(1, len(found) // a.check)][:a.check]; shut = []
    for k in ks:
        if not public(new[k][2:]): shut.append(k)
        time.sleep(.3)
    show(f'opened {len(ks)} files without signing in; could not be opened', shut)
if a.write: L.write_text(json.dumps(dict(sorted(new.items())), indent=0) + '\n', 'utf8', newline='\n'); print('written:', L.name, '- now run media.py, inventory.cjs and the tests')
