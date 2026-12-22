"""Bring covers and animations into the site. Run after convert.py; safe when either is missing or partial.

python tools/books/media.py [--books D:/.../books] [--animations D:/.../animations]
Writes content/media/index.json: {covers:{vol:path}, clips:[{id,t,e,v,ch,sec,src,poster,s,x,cap}]}.
A clip whose file or poster is absent is skipped; one whose section title cannot be matched is shown at its chapter.
"""
import argparse, json, re, shutil, sys, difflib
from pathlib import Path
import fitz
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'content' / 'media'
a = argparse.ArgumentParser(); base = ROOT.parents[1]
a.add_argument('--books', type=Path, default=base / 'books'); a.add_argument('--animations', type=Path, default=base / 'animations'); a = a.parse_args()
OUT.mkdir(parents=True, exist_ok=True); ix = json.loads((ROOT / 'content/index.json').read_text('utf8'))
covers = {}
for v in range(1, 6):
    f = a.books / f'covers/vol{v}/front.png'
    if not f.exists(): print('no cover yet for volume', v); continue
    p = fitz.Pixmap(str(f)); p = fitz.Pixmap(fitz.csRGB, p) if p.alpha or p.colorspace.n != 3 else p
    k = 640 / p.height; q = fitz.Pixmap(p, round(p.width * k), 640, None)
    n = OUT / f'cover-{v}.jpg'; q.save(str(n), jpg_quality=86); covers[v] = f'content/media/{n.name}?{f.stat().st_mtime_ns // 10**9}'
norm = lambda s: re.sub(r'[^\u0980-\u09ffa-z0-9]', '', re.sub(r'\(.*?\)', '', str(s).lower()))
vols = {v['v']: [c for p in v['parts'] for c in p['ch']] for v in ix['vols']}
def best(want, items, name):
    r = sorted(((difflib.SequenceMatcher(None, norm(want), norm(name(i))).ratio(), n) for n, i in enumerate(items)), reverse=True)
    return items[r[0][1]] if r and r[0][0] > .72 else None
clips, m = [], a.animations / 'manifest.json'
for c in json.loads(m.read_text('utf8')) if m.exists() else []:
    src, post = a.animations / c['file'], a.animations / c['poster']
    if not src.exists() or not post.exists(): print('skipped, file missing:', c['id']); continue
    chs = vols.get(int(re.sub(r'\D', '', str(c['volume'])) or 0), [])
    key = str(c['chapter']); ch = next((x for x in chs if x['id'].split('/')[1] == Path(key).stem or key == x['id']), None) or best(key, chs, lambda x: x['t'])
    if not ch: print('NO CHAPTER for', c['id'], key); continue
    s = best(c['section'], ch['sec'], lambda x: x['t'])
    if not s: print('no section for', c['id'], c['section'])
    for f in (src, post):
        t = OUT / f.name
        if not t.exists() or t.stat().st_mtime < f.stat().st_mtime: shutil.copy2(f, t)
    clips.append(dict(id=c['id'], t=c['title_bn'], e=c['title_en'], ch=ch['id'], sec=s['id'] if s else '', src=f'content/media/{src.name}', poster=f'content/media/{post.name}', s=c['seconds'], x=c['exam_tag'], cap=c['caption_text']))
(OUT / 'index.json').write_text(json.dumps(dict(covers=covers, clips=clips), ensure_ascii=False, separators=(',', ':')), 'utf8')
print(len(covers), 'covers,', len(clips), 'clips,', round(sum(f.stat().st_size for f in OUT.iterdir()) / 1e6, 1), 'MB')
