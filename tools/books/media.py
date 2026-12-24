"""Bring covers and linked explainer clips into the site. Run after convert.py, or after content/media/links.json changes.

python tools/books/media.py [--books D:/.../books] [--animations D:/.../animations]
content/media/links.json is the only place that says where a clip plays: {"A0453":"g:1/<clip id>"} for our own
video sites (https://pothikroy.github.io/mjp-videos-1/<clip id>.mp4), "d:<Google Drive file id>" or "y:<YouTube id>".
Change a value there and run this again: the clip's page address (#/clip/A0453) stays the same.
Writes content/media/index.json {covers, clips:[{k,id,t,ch,sec,s,x,y}]}, small posters in content/media/p, captions in content/media/cap.
Writes v/q/Q001.json ... for the QR codes printed in the books, from books/common/qr-topics.csv. It stops if a code already on the site is missing there.
A clip without a link is left out. Video files are never copied: they stay on the user's computer, in Drive and on YouTube.
"""
import argparse, csv, json, re
from pathlib import Path
import fitz
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'content' / 'media'
a = argparse.ArgumentParser(); base = Path('D:/Book Generation')
a.add_argument('--books', type=Path, default=base / 'books'); a.add_argument('--animations', type=Path, default=base / 'animations'); a = a.parse_args()
dump = lambda p, x: p.write_text(json.dumps(x, ensure_ascii=False, separators=(',', ':')), 'utf8', newline='\n')
for d in ('p', 'cap'): (OUT / d).mkdir(parents=True, exist_ok=True)
covers = {}
for v in range(1, 6):
    f = a.books / f'covers/vol{v}/front.png'
    if not f.exists(): print('no cover yet for volume', v); continue
    p = fitz.Pixmap(str(f)); p = fitz.Pixmap(fitz.csRGB, p) if p.alpha or p.colorspace.n != 3 else p
    k = 640 / p.height; q = fitz.Pixmap(p, round(p.width * k), 640, None)
    n = OUT / f'cover-{v}.jpg'; q.save(str(n), jpg_quality=86); covers[v] = f'content/media/{n.name}?{f.stat().st_mtime_ns // 10**9}'
L = OUT / 'links.json'; links = json.loads(L.read_text('utf8')) if L.exists() else {}
clips, caps, left = [], {}, dict(links)
if links:
    known = {c['id']: {s['id'] for s in c['sec']} for v in json.loads((ROOT / 'content/index.json').read_text('utf8'))['vols'] for p in v['parts'] for c in p['ch']}
    M = json.loads((a.animations / 'manifest.json').read_text('utf8')); text, tags = ({c['id']: c[k] for c in M} for k in ('caption_text', 'exam_tag'))
    for r in csv.DictReader(open(a.animations / 'video-tracker.csv', encoding='utf-8-sig', newline='')):
        k, ch, sec = r['code'], r['chapter_id'], r['website_section_id']; y = left.pop(k, None)
        if not y: continue
        if not re.fullmatch(r'd:[\w-]{20,}|y:[\w-]{11}', y) and y != f"g:{r['volume']}/{r['id']}": raise SystemExit(f'{k}: not one of our videos, nor a Drive or YouTube id: {y}')
        if ch not in known: raise SystemExit(f'{k}: no chapter {ch}')
        if sec not in known[ch]: print(k, 'section not on the site, shown on the clips page only:', r['section']); sec = ''
        post, to = a.animations / r['poster'], OUT / 'p' / f'{k}.webp'
        if not to.exists() or to.stat().st_mtime < post.stat().st_mtime: im = Image.open(post); im.draft('RGB', (640, 360)); im.convert('RGB').resize((640, 360), Image.LANCZOS).save(to, 'WEBP', quality=68, method=4)
        clips.append(dict(k=k, id=r['id'], t=r['title_bn'], ch=ch, sec=sec, s=round(float(r['seconds'])), x=tags[r['id']], y=y))
        if text.get(r['id']): caps.setdefault(ch, {})[k] = text[r['id']]
if left: print('links for codes that are not in the tracker, ignored:', *left)
keep = {f'{c["k"]}.webp' for c in clips} | {ch.replace('/', '-') + '.json' for ch in caps}
for f in [*(OUT / 'p').iterdir(), *(OUT / 'cap').iterdir()]:
    if f.name not in keep: f.unlink()                                     # made here from the originals, so nothing is lost
for ch, c in caps.items(): dump(OUT / 'cap' / (ch.replace('/', '-') + '.json'), c)
for d in ('p', 'cap'):
    if not any((OUT / d).iterdir()): (OUT / d).rmdir()
dump(OUT / 'index.json', dict(covers=covers, clips=clips))
reg = a.books / 'common/qr-topics.csv'; Q = ROOT / 'v/q'
if reg.exists():
    rows = list(csv.DictReader(open(reg, encoding='utf-8-sig', newline=''))); codes = [r['code'] for r in rows]
    if len(set(codes)) != len(codes) or not all(re.fullmatch(r'Q\d{3,4}', c) for c in codes): raise SystemExit('qr-topics.csv: a code is repeated or malformed')
    gone = sorted({f.stem for f in Q.glob('Q*.json')} - set(codes))
    if gone: raise SystemExit('QR codes already on the site are missing from qr-topics.csv (books may be printed with them): ' + ' '.join(gone))
    T = {r['id']: r for r in csv.DictReader(open(a.animations / 'video-tracker.csv', encoding='utf-8-sig', newline=''))}
    CH = {c['id']: c for v in json.loads((ROOT / 'content/index.json').read_text('utf8'))['vols'] for p in v['parts'] for c in p['ch']}; Q.mkdir(parents=True, exist_ok=True); out = {}
    for r in rows:
        ch, sec = r['chapter_id'], r['website_section_id']
        if ch not in CH: raise SystemExit(f"{r['code']}: no chapter {ch}")
        if sec not in {s['id'] for s in CH[ch]['sec']}: print(r['code'], 'section not on the site, linked to the chapter:', r['heading']); sec = ''
        ids = r['clip_ids'].split(); lost = [i for i in ids if i not in T]
        if lost or not ids: raise SystemExit(f"{r['code']}: clips not in the tracker: {lost}")
        new = dict(v=int(r['volume']), n=CH[ch]['t'], t=r['heading'], h=f'{ch}/{sec}'.rstrip('/'), c=[dict(k=T[i]['code'], t=T[i]['title_bn'], s=round(float(T[i]['seconds'])), **({'y': links[T[i]['code']]} if T[i]['code'] in links else {})) for i in ids])
        f = Q / f"{r['code']}.json"
        if f.exists() and (o := json.loads(f.read_text('utf8')))['h'] != new['h'] and o['t'] != new['t']: print('CHECK', r['code'], 'now opens another topic:', o['t'], '=>', new['t'])
        out[f] = new
    for f, x in out.items(): dump(f, x)
    print(len(out), 'QR pages')
print(len(covers), 'covers,', len(clips), 'clips,', round(sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file()) / 1e6, 1), 'MB')
