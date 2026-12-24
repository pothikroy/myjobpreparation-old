"""Bring covers into the site. Run after convert.py; safe when some are missing.

python tools/books/media.py [--books D:/.../books]
Writes content/media/index.json: {covers:{vol:path}, clips:[]}.
It never copies video files: they are kept in animations/ on the user's computer, not on GitHub.
"""
import argparse, json
from pathlib import Path
import fitz
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'content' / 'media'
a = argparse.ArgumentParser(); base = ROOT.parents[1]
a.add_argument('--books', type=Path, default=base / 'books'); a = a.parse_args()
OUT.mkdir(parents=True, exist_ok=True)
covers = {}
for v in range(1, 6):
    f = a.books / f'covers/vol{v}/front.png'
    if not f.exists(): print('no cover yet for volume', v); continue
    p = fitz.Pixmap(str(f)); p = fitz.Pixmap(fitz.csRGB, p) if p.alpha or p.colorspace.n != 3 else p
    k = 640 / p.height; q = fitz.Pixmap(p, round(p.width * k), 640, None)
    n = OUT / f'cover-{v}.jpg'; q.save(str(n), jpg_quality=86); covers[v] = f'content/media/{n.name}?{f.stat().st_mtime_ns // 10**9}'
clips = []  # explainer videos stay off GitHub; they return here as YouTube links (animations/video-tracker.csv)
(OUT / 'index.json').write_text(json.dumps(dict(covers=covers, clips=clips), ensure_ascii=False, separators=(',', ':')), 'utf8')
print(len(covers), 'covers,', len(clips), 'clips,', round(sum(f.stat().st_size for f in OUT.iterdir()) / 1e6, 1), 'MB')
