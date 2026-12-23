"""Books (LaTeX) -> website content.  Re-run any time the books change:
    python tools/books/convert.py --books "D:/Book Generation/books"
Options: --partial      keep the previous version of a chapter that fails to convert (exit code is still 1)
         --no-figures   skip compiling new TikZ figures (missing ones are listed)
Reads a private snapshot, so chapters being edited meanwhile cannot mix. Writes content/. Never writes to the books folder.
Question, section and flashcard ids survive small text edits: they are matched against the previous content/."""
import argparse, collections, difflib, glob, hashlib, html, json, os, re, shutil, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.stdout.reconfigure(encoding='utf8')
from texconv import *
import figures

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, 'content')
VOLS = {1: ('বাংলা ভাষা ও সাহিত্য', 'Bangla', '#0F766E'), 2: ('English', 'Language & Literature', '#1D4ED8'),
        3: ('গণিত ও মানসিক দক্ষতা', 'Math, Mental Ability & Analytical', '#7C3AED'),
        4: ('সাধারণ জ্ঞান, বিজ্ঞান ও আইসিটি', 'GK, Science, ICT, Ethics & Banking', '#B45309'), 5: ('পরীক্ষাভিত্তিক প্লেবুক', 'Exam Playbooks & Model Tests', '#BE123C')}
EXAMS = [('BCS', r'বিসিএস|BCS|\d+\s*বি(?![\u0980-\u09ff])'), ('BB', r'বাব্যাং|বাংলাদেশ ব্যাংক|Bangladesh Bank|\bBB\b|বিবি'), ('NSI', r'এনএসআই|NSI'),
         ('PETRO', r'পেট্রো|Petro|গ্যাস|Gas|বিসিআইসি|BCIC'), ('SR', r'সাব-?\s?রে|Sub-?Regis|\bSR\b'), ('IBA', r'আইবিএ|IBA'), ('BANK', r'ব্যাংক|Bank|সোনালী|জনতা|অগ্রণী|রূপালী|Combined|সমন্বিত|সম্মিলিত')]


def exams(t):
    t = plain(t).translate(EN); r = []
    for k, p in EXAMS:
        u = re.sub(r'বাংলাদেশ ব্যাংক|Bangladesh Bank|বাব্যাং', '', t) if k == 'BANK' else t
        if re.search(p, u): r.append(k)
    return r


def snapshot(books):
    d = tempfile.mkdtemp(prefix='jpbooks_')
    for v in VOLS:
        os.makedirs(f'{d}/vol{v}')
        for x in ('chapters', 'figures'):
            if os.path.isdir(f'{books}/vol{v}/{x}'): shutil.copytree(f'{books}/vol{v}/{x}', f'{d}/vol{v}/{x}', ignore=shutil.ignore_patterns('*.aux'))
        for f in glob.glob(f'{books}/vol{v}/*.sty') + [f'{books}/vol{v}/main.tex']: shutil.copy(f, f'{d}/vol{v}/')
    shutil.copytree(f'{books}/common', f'{d}/common', ignore=shutil.ignore_patterns('.build.lock', 'fonts', '__pycache__'))
    return d


def expand(read, s):
    s = strip_comments(s)
    return re.sub(r'\\input\{([^}]+)\}', lambda m: ''.join('\\PIC{' + x + '}' for x in picmacros(read(m.group(1)))) if m.group(1).startswith('figures/') and picmacros(read(m.group(1))) else '\\FIG ' if 'maplib' in m.group(1) or m.group(1).startswith('figures/') else expand(read, read(m.group(1))), s)


SYM = {'to': '→', 'rightarrow': '→', 'Rightarrow': '⇒', 'leftrightarrow': '↔', 'leftarrow': '←', 'iff': '⇔', 'times': '×', 'cdot': '·', 'div': '÷', 'pm': '±', 'circ': '°', 'approx': '≈', 'le': '≤', 'leq': '≤', 'ge': '≥', 'geq': '≥',
       'ne': '≠', 'neq': '≠', 'equiv': '≡', 'angle': '∠', 'triangle': '△', 'infty': '∞', 'cup': '∪', 'cap': '∩', 'dots': '…', 'ldots': '…', 'cdots': '…', 'sum': 'Σ', 'pi': 'π', 'theta': 'θ', 'alpha': 'α', 'beta': 'β', 'gamma': 'γ',
       'sigma': 'σ', 'omega': 'ω', 'Omega': 'Ω', 'Delta': 'Δ', 'phi': 'φ', 'lambda': 'λ', 'mu': 'μ', 'mid': '|', 'diamond': '◇', 'therefore': '∴', 'checkmark': '✓', 'perp': '⊥', 'parallel': '∥', 'in': '∈'}
WORDS = {'sin', 'cos', 'tan', 'cot', 'sec', 'log', 'ln', 'lim', 'max', 'min', 'cosec', 'gcd'}


TESTEXAM = {'bcs': 'BCS', 'bbad': 'BB', 'so': 'BANK', 'nsi': 'NSI', 'iba': 'IBA', 'sr': 'SR', 'petro': 'PETRO', 'bcic': 'BCIC'}


def readable(t):
    """formulas as plain symbols, for search results"""
    for _ in range(4):
        t = re.sub(r'\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}', r'\1/\2', t); t = re.sub(r'\\[dt]?frac\s*(\w)\s*(\w)', r'\1/\2', t); t = re.sub(r'\\sqrt\s*\{([^{}]*)\}', r'√(\1)', t)
        t = re.sub(r'\\(?:text|mathrm|textbf|mathbf|mathbb|bar|dot|overline|operatorname|textsf|vec|hat)\s*\{([^{}]*)\}', r'\1', t); t = re.sub(r'\\(?:begin|end|tag)\{[^{}]*\}(?:\{[^{}]*\})?', ' ', t); t = re.sub(r'([\^_])\{([^{}]*)\}', r'\1\2', t)
    t = t.replace('^\\circ', '°'); t = re.sub(r'\\([A-Za-z]+) ?', lambda m: SYM.get(m.group(1)) or (m.group(1) + ' ' if m.group(1) in WORDS else ' '), t)
    return re.sub(r'\s+', ' ', re.sub(r'\\[,;:! \\]', ' ', t).replace('\\%', '%').replace('\\', '').replace('{', '').replace('}', '')).strip()


def rawcounts(src, pics=()):
    """counts straight from the LaTeX text, independent of the converter's own bookkeeping"""
    src = re.sub(r'\\(?:re|provide)?newcommand\*?\{?\\\w+\}?[^\n]*', '', src); c = lambda p: len(re.findall(p, src))
    figs = 0; rest = src
    pics = [*pics, *re.findall(r'\\PIC\{(\w+)\}', src)]
    for p, k in ((r'\\resizebox', 3), (r'\\qfig(?![A-Za-z])', 1)):
        while True:
            m = re.search(p, rest)
            if not m: break
            i = m.end()
            for _ in range(k): i = rest.index('{', i); i = matchbrace(rest, i) + 1
            figs += 1; rest = rest[:m.start()] + rest[i:]
    figs += len(re.findall(r'\\begin\{(?:tikzpicture|dirfig)\}|\\FIG |\\csname jpfig|\\(?:' + '|'.join([*FIGCMD, *pics]) + r')(?![A-Za-z])', rest))
    return {'mcq': c(r'\\mcq(?![A-Za-z])'), 'pq': c(r'\\pq(?![A-Za-z])'), 'mt': c(r'\\mt[ev]?(?![A-Za-z])'), 'kr': c(r'\\kr(?![A-Za-z])'), 'section': c(r'\\section\*?(?=[{\[])'),
            'written': c(r'\\writtenhead(?![A-Za-z])'), 'table': len(re.findall(r'\\begin\{(?:tabularx|xltabular|longtable|tabular)\}|\\numgrid(?![A-Za-z])', rest)), 'figure': figs, 'mindmap': c(r'\\jpmindmap(?![A-Za-z])'), 'hitschart': c(r'\\hitschart(?![A-Za-z])'), 'vq': c(r'\\vq(?![A-Za-z])'), 'drill': c(r'\\drill(?![A-Za-z])')}


def jload(p, d=None):
    try: return json.load(open(p, encoding='utf8'))
    except FileNotFoundError: return d


def keep_ids(new, old, key, prefix=''):
    """give items the ids they had last time: exact text first, then the closest text in the same chapter"""
    byhash = collections.defaultdict(list); used = set(); left = []
    for o in old: byhash[key(o)].append(o['id'])   # twins with the same text keep their order, so their ids never swap
    for q in new:
        same = byhash.get(key(q))
        if same: q['id'] = same.pop(0); used.add(q['id'])
        else: left.append(q)
    free = [o for o in old if o['id'] not in used]; moved = 0
    for q in left:
        k = key(q); best = max(((difflib.SequenceMatcher(None, k, key(o), autojunk=False).ratio(), n) for n, o in enumerate(free) if abs(len(key(o)) - len(k)) < .4 * max(len(k), 12)), default=(0, 0))
        if best[0] >= .82: q['id'] = free.pop(best[1])['id']; used.add(q['id']); moved += 1
        else:
            b = q['id']; n = 2
            while q['id'] in used: q['id'] = f'{b}-{n}'; n += 1
            used.add(q['id'])
    return moved, [o['id'] for o in free]


# reworded so much that the text match fails, but still the same question: old id -> new id
MOVED = {'828bf2cc2': '455d5243f'}          # vol 3 ch 12, 44th BCS, daughter-in-law


def reordered(q, old):
    """an option that was printed before now stands in another place (saved tests remember the place, not the words)"""
    a, b = [norm(x) or x for x in old['o']], [norm(x) or x for x in q['o']]
    return any(x in b and b.index(x) != i for i, x in enumerate(a) if a.count(x) == 1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--books', default='D:/Book Generation/books'); ap.add_argument('--partial', action='store_true'); ap.add_argument('--no-figures', action='store_true'); ap.add_argument('--out', default=OUT); ap.add_argument('--vols', default='12345', help='volumes to convert, e.g. 12; the others keep their present content')
    a = ap.parse_args(); t0 = time.time(); out = a.out; snap = snapshot(a.books); errors = []; warns = []; figs = {}; chapters = []; total = collections.Counter(); gone = []; allids = set(); kept = {}
    for v in VOLS:                     # volumes left out: their files stay as they are and their ids stay taken
        if str(v) in a.vols: continue
        old = [f'{out}/v{v}/{c["id"].split("/")[1]}' for z in jload(f'{out}/index.json')['vols'] if z['v'] == v for p in z['parts'] for c in p['ch']]
        kept[v] = [(jload(f + '.json'), jload(f + '.cards.json', [])) for f in old]
        allids |= {q['id'] for c, _ in kept[v] for q in c['q']}
    for v in VOLS:
        if v in kept: chapters += kept[v]; continue
        read = lambda n, v=v: open(os.path.join(snap, f'vol{v}', n + ('' if n.endswith(('.tex', '.sty')) else '.tex')), encoding='utf8').read()
        base = Converter(v, read); mt = strip_comments(read('main'))
        picfiles = [read(x) for x in re.findall(r'\\input\{(figures/[^}]+)\}', mt)]; base.pics |= {x for t in picfiles for x in picmacros(t)}
        for t in [mt] + [strip_comments(t) for t in picfiles] + [strip_comments(open(f, encoding='utf8').read()) for f in glob.glob(f'{snap}/vol{v}/*.sty')]:
            for m in re.finditer(r'\\(?:re)?newcommand(?=[*{\\])', t): base.define(t, m.end())
        part = 0; pt = ''
        for m in re.finditer(r'\\(part|include)\{([^}]+)\}', mt[mt.index('\\mainmatter'):]):
            if m.group(1) == 'part': part += 1; pt = m.group(2); continue
            f = os.path.basename(m.group(2)); cid = f'{v}/{f}'; src = read(m.group(2)); c = Converter(v, read, base.user, base.pics)
            try:
                c.run(src); raw = rawcounts(expand(read, src), base.pics); bad = {k: (n, c.n.get(k, 0)) for k, n in raw.items() if n != c.n.get(k, 0)}
                if bad: raise ConvertError('counts differ (source, converted): ' + str(bad))
                for t in c.tests:
                    if any('a' not in q for q in t['q']): raise ConvertError('test without a full answer key: ' + t['t'])
                ch = build(c, v, f, cid, part, pt, os.path.join(out, f'v{v}'), gone, allids)
                total.update(raw); figs.update(c.figs); warns += [f'{cid}: {w}' for w in c.warn]
            except ConvertError as e:
                errors.append(f'{cid} {getattr(e, "file", "") or ""}: {e}\n      near: {getattr(e, "ctx", "")}')
                old = jload(os.path.join(out, f'v{v}', f + '.json')); cards = jload(os.path.join(out, f'v{v}', f + '.cards.json'), [])
                if not (a.partial and old): continue
                ch = (old, cards)
            chapters.append(ch)
    for e in errors: print('ERROR', e)
    if errors and not a.partial: print(f'\n{len(errors)} chapters failed; nothing written. Use --partial to keep their previous version.'); return 1
    link(chapters, warns)
    missing = figures.build(figs, snap, a.books, os.path.join(out, 'fig'), a.no_figures)
    write(chapters, out, figs, errors, gone)
    shutil.rmtree(snap, ignore_errors=True)
    for w in warns: print('WARN', w)
    if missing: print('MISSING FIGURES', len(missing), missing[:5])
    if gone: print('RETIRED IDS (item removed from the books):', len(gone))
    print('counts match the LaTeX source:', dict(total)); print(f'{len(chapters)} chapters in {time.time() - t0:.0f}s')
    return 1 if errors or missing else 0


def build(c, v, f, cid, part, pt, outdir, gone, allids):
    m = re.match(r'(\d+)([a-z]?)', f); num = str(int(m.group(1))) + {'a': 'ক', 'b': 'খ', '': ''}[m.group(2)]; num = num if v == 2 else num.translate(BN)
    old = jload(os.path.join(outdir, f + '.json'), {}); oldc = jload(os.path.join(outdir, f + '.cards.json'), [])
    secs = []; k = 0
    for s in c.sections:
        if not s['star']: k += 1
        n = f'{num}.{k if v == 2 else str(k).translate(BN)}' if not s['star'] else ''
        x = {'id': 's' + hashlib.sha1(norm(s['t']).encode()).hexdigest()[:6], 'n': n, 't': s['t'], 'html': s['html']}
        for a, b in (('x', 'x'), ('h', 'h'), ('w', 'w')):
            if s.get(a): x[b] = s[a]
        secs.append(x)
    keep_ids(secs, old.get('sec', []), lambda s: norm(s['t']))
    qs = c.questions; qk = lambda q: norm(q['s']) + '|' + '|'.join(sorted(norm(x) or x for x in q['o']))
    own = [q['id'] for q in qs]; before = {q['id']: q for q in old.get('q', [])}
    _, g = keep_ids(qs, list(before.values()), qk); gone += g
    for q, h in zip(qs, own):          # options in a new order: a new id, and the old one points to it
        if q['id'] in before and reordered(q, before[q['id']]):
            o = q['id']; q['id'] = h if h not in before else o + '-r'; MOVED[o] = q['id']; gone.append(o)
    for q in qs:                       # the same question printed in two chapters gets two ids
        b = q['id']; n = 2
        while q['id'] in allids: q['id'] = f'{b}-{f[:2]}{n}'; n += 1
        allids.add(q['id'])
    ex5 = {'01-bcs': 'BCS', '02-bb-ad': 'BB', '03-bank-so': 'BANK', '04-nsi': 'NSI', '05-petrobangla-bcic': 'PETRO', '06-sub-registrar': 'SR', '07-iba-mba': 'IBA'}
    for q in qs:
        q['sec'] = secs[q['sec'] - 1]['id'] if q['sec'] else ''
        e = exams(q.get('e', '')); e = e or ([ex5[f]] if f in ex5 else [])
        if e: q['x'] = e
    tests = []
    for t in c.tests:
        t = {**t, 'q': [q['id'] for q in t['q']]}; src = os.path.basename(t.pop('src') or f); t['id'] = src
        z = (t['m'] + ' ' + t['d']).translate(EN); m1 = re.search(r'(\d+)\s*মিনিট', z); m2 = re.search(r'(\d+)\s*ঘণ্টা', z); neg = re.search(r'প্রতি ভুলে\s*[−-]\s*([\d.]+)', z)
        t['min'] = int(m1.group(1)) if m1 else int(m2.group(1)) * 60; t['neg'] = float(neg.group(1)) if neg else 0
        t['x'] = TESTEXAM.get(re.match('[a-z]+', src).group(0))
        if not t['x']: raise ConvertError('model test file with an unknown exam: ' + src)
        tests.append(t)
        for q in qs:
            if q['id'] in t['q']: q['x'] = [t['x']]
    for q in c.cards: q['sec'] = secs[q['sec'] - 1]['id'] if q['sec'] else ''
    keep_ids(c.cards, oldc, lambda q: norm(q['f']) + '|' + norm(q['g']))
    ids = [q['id'] for q in qs]
    fix = lambda h: re.sub(r'<div class="q" data-i="(\d+)"></div>', lambda m: f'<div class="q" data-q="{ids[int(m.group(1))]}"></div>', h)
    intro = fix(c.intro); intro = re.sub(r'data-test="(\d+)"', lambda m: f'data-test="{tests[int(m.group(1))]["id"]}"', intro)
    for s in secs: s['html'] = re.sub(r'data-test="(\d+)"', lambda m: f'data-test="{tests[int(m.group(1))]["id"]}"', fix(s['html']))
    for q in qs:
        if 'test' in q: q['test'] = tests[q['test']]['id']
    ch = {'id': cid, 'v': v, 'n': num, 't': c.chapter or 'পরিশিষ্ট', 'part': part, 'pt': pt, 'intro': intro, 'sec': secs, 'q': qs, 'tests': tests, 'labels': c.labels}
    if ch['t'].startswith('পরিশিষ্ট'): ch['n'] = ''
    return ch, c.cards


def link(chapters, warns):
    """resolve cross-references between volumes and chapters"""
    byn = {(c['v'], c['n'].translate(EN)): c for c, _ in chapters}; lab = {}
    for c, _ in chapters:
        for k, i in c.pop('labels', {}).items(): lab[(c['v'], k)] = (c, c['sec'][i - 1] if i else None)
    for c, _ in chapters:
        def xv(m):
            v, _, r = html.unescape(m.group(1)).partition(':'); r = re.sub(r'^(ch|Chapter|অধ্যায়)\s*', '', r); a, _, b = r.partition('.'); t = byn.get((int(v), a))
            if not t: warns.append(f'{c["id"]}: cross-reference not found: vol {v} §{r}'); return ''
            s = next((s for s in t['sec'] if b and s['n'].translate(EN) == r), None); return f'href="#/{t["id"]}' + (f'/{s["id"]}' if s else '') + '"'
        def xr(m):
            t = lab.get((c['v'], html.unescape(m.group(1))))
            if not t: warns.append(f'{c["id"]}: \\ref not found: {m.group(1)}'); return '<a class="xr">?</a>'
            return f'<a class="xr" href="#/{t[0]["id"]}' + (f'/{t[1]["id"]}">{t[1]["n"] or t[1]["t"]}' if t[1] else f'">{t[0]["n"]}') + '</a>'
        def auto(m):
            t = byn.get((int(m.group(2).translate(EN)), m.group(3).translate(EN))); return f'<a class="xv" href="#/{t["id"]}">{m.group(1)}</a>' if t else m.group(0)
        fix = lambda h: re.sub(r'(?<![>\w])(খণ্ড ([১-৫])(?:,|-এর|:)? অধ্যায় ([০-৯]+ক?))(?![\u0980-\u09ff]*</a>)', auto, re.sub(r'<a class="xr" data-xr="([^"]*)">§</a>', xr, re.sub(r'data-xv="([^"]*)"', xv, h)))
        c['intro'] = fix(c['intro'])
        for s in c['sec']: s['html'] = fix(s['html'])
        for q in c['q']:
            for k in ('s', 'w', 't'):
                if k in q: q[k] = fix(q[k])


def dump(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True); s = json.dumps(d, ensure_ascii=False, separators=(',', ':'))
    s = re.sub(r'(?:<code>)?[\w/\\]*(?:_kb/[\w/.-]+|topic_priority[\w.]*)(?:</code>)?', 'প্রশ্ন-বিশ্লেষণের তথ্য', s)      # our working files are not for readers
    if os.path.exists(p) and open(p, encoding='utf8').read() == s: return
    open(p, 'w', encoding='utf8', newline='\n').write(s)


def write(chapters, out, figs, errors, gone):
    vols = []
    for v, (t, en, col) in VOLS.items():
        parts = []; search = []
        for c, cards in chapters:
            if c['v'] != v: continue
            f = c['id'].split('/')[1]
            for s in [{'html': c['intro']}] + c['sec']:   # real figure sizes, so the page does not jump while loading
                def img(m):
                    z = figures.size(os.path.join(out, 'fig', m.group(1) + '.svg')); return f'src="content/fig/{m.group(1)}.svg"' + (f' width="{z[0]}" height="{z[1]}"' if z else '')
                s['html'] = re.sub(r'data-fig="(f[0-9a-f]+)"', img, s['html'])
                if 'id' not in s: c['intro'] = s['html']
            def pics(x): return re.sub(r'data-fig="(f[0-9a-f]+)"', img, x) if isinstance(x, str) else [pics(y) for y in x] if isinstance(x, list) else {k: pics(y) for k, y in x.items()} if isinstance(x, dict) else x
            c['q'] = pics(c['q']); cards = pics(cards)
            dump(f'{out}/v{v}/{f}.json', c); dump(f'{out}/v{v}/{f}.cards.json', cards)
            if not parts or parts[-1]['p'] != c['part']: parts.append({'p': c['part'], 't': c['pt'], 'ch': []})
            parts[-1]['ch'].append({'id': c['id'], 'n': c['n'], 't': c['t'], 'nq': sum(q['k'] != 'mt' or 'test' not in q for q in c['q']), 'nc': len(cards), 'nw': sum(len(s.get('w', [])) for s in c['sec']),
                'sec': [{k: s[k] for k in ('id', 'n', 't', 'x', 'h', 'w') if k in s} for s in c['sec']], 'tests': [{k: t[k] for k in ('id', 't', 'm', 'd', 'min', 'neg', 'x')} | {'n': len(t['q'])} for t in c['tests']]})
            search += [[c['id'], s['id'], plain(s['t']), readable(plain(re.sub(r'<h5>.*?</h5>', ' ', s['html'])))] for s in c['sec']]
        dump(f'{out}/search/v{v}.json', search); vols.append({'v': v, 't': t, 'en': en, 'c': col, 'parts': parts})
    # ids that left the site: '' when the question was dropped, or the id that now stands for it (build_bank.cjs adds those)
    live = {q['id'] for c, _ in chapters for q in c['q']}; moved = {**jload(f'{out}/index.json', {}).get('moved', {}), **{i: '' for i in gone}, **MOVED}
    dump(f'{out}/index.json', {'built': time.strftime('%Y-%m-%d'), 'vols': vols, 'stale': [e.split(' ')[0] for e in errors], 'moved': {i: t for i, t in moved.items() if i not in live}})
    keep = {f'{c["id"].split("/")[1]}' for c, _ in chapters}
    for f in glob.glob(f'{out}/v[1-5]/*.json'):
        if os.path.basename(f).split('.')[0] not in keep: os.remove(f); print('removed old', f)
    used = set(re.findall(r'fig/(f[0-9a-f]+)\.svg', ' '.join(s['html'] for c, _ in chapters for s in c['sec']) + ' '.join(c['intro'] for c, _ in chapters) + ' '.join(q['s'] + ' '.join(q['o']) + q.get('w', '') for c, _ in chapters for q in c['q'])))
    for f in glob.glob(f'{out}/fig/f*.svg'):
        if os.path.basename(f)[:-4] not in used and not errors: os.remove(f)


if __name__ == '__main__': sys.exit(main())
