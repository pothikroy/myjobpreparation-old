"""LaTeX -> HTML for the five exam books. Strict: any macro or environment it does not know raises ConvertError
with the file and line, so nothing is ever dropped silently. Driver: convert.py"""
import hashlib, html, re

BN = str.maketrans('0123456789', '০১২৩৪৫৬৭৮৯')
EN = str.maketrans('০১২৩৪৫৬৭৮৯', '0123456789')
LETTERS = {'ক': 0, 'খ': 1, 'গ': 2, 'ঘ': 3, 'ঙ': 4, 'a': 0, 'b': 1, 'c': 2, 'd': 3, 'e': 4}
BOXES = {'concept': 'মূল ধারণা · Concept', 'rulebox': 'নিয়ম ও শর্টকাট · Rule', 'mnemonic': 'মনে রাখার কৌশল · Mnemonic',
         'trap': 'ফাঁদ · Trap', 'pyq': 'বিগত প্রশ্ন · Past questions', 'nowbox': 'তখন → এখন · Now', 'practice': 'অনুশীলন · Practice'}
TABLES = {'tabularx': 1, 'xltabular': 1, 'longtable': 0, 'tabular': 0}
MATHENV = {'align*', 'align', 'gather*', 'equation*', 'alignat*'}
FIGENV = {'tikzpicture', 'dirfig'}
# figure macros -> number of arguments
FIGCMD = {'clockfig': 2, 'venntwo': 6, 'vennthree': 10, 'cubegrid': 1, 'dicenet': 6, 'trianglefig': 6, 'seatcircle': 2,
          'mirrorfig': 1, 'numline': 3}
# no visible output; value = signature: m = {arg}, o = [optional], k = swallow a TeX length assignment
IGNORE = {'zebra': '', 'small': '', 'footnotesize': '', 'scriptsize': '', 'normalsize': '', 'large': '', 'Large': '', 'tiny': '',
          'huge': '', 'noindent': '', 'centering': '', 'raggedright': '', 'raggedleft': '', 'RaggedRight': '', 'raggedcolumns': '',
          'needspace': 'm', 'Needspace': 'm', 'gapneed': 'm', 'gapfill': '', 'revend': '', 'setlength': 'mm', 'addtolength': 'mm', 'arraybackslash': '', 'nopagebreak': 'o', 'pagebreak': 'o', 'sffamily': '',
          'normalfont': '', 'rmfamily': '', 'addcontentsline': 'mmm', 'markboth': 'mm', 'clearpage': '', 'newpage': '',
          'begingroup': '', 'endgroup': '', 'hfill': '', 'allowbreak': '', 'newcounter': 'm', 'setcounter': 'mm',
          'addtocounter': 'mm', 'stepcounter': 'm', 'phantom': 'm', 'vspace': 'm', 'tablestart': '', 'tableend': '', 'JPshowansfalse': '',
          'JPshowanstrue': '', 'printanswerkey': '', 'relax': '', 'columnbreak': '', 'sloppy': '', 'samepage': '', 'strut': '',
          'enlargethispage': 'm', 'interlinepenalty': 'k', 'hyphenpenalty': 'k', 'exhyphenpenalty': 'k', 'hangindent': 'k', 'hangafter': 'k',
          'parskip': 'k', 'parindent': 'k', 'looseness': 'k', 'emergencystretch': 'k', 'tolerance': 'k', 'selectfont': '', 'leavevmode': '', 'urlstyle': 'm', 'jplatin': '', 'videoqr': 'm',
          'upshape': '', 'FloatBarrier': '', 'nobreak': '', 'vskip': 'k', 'kern': 'k', 'tcbbreak': '', 'protect': '', 'global': '', 'goodbreak': '', 'filbreak': '', 'JPenglishtrue': '', 'JPoptlabels': ''}
SYMB = {'dots': '…', 'ldots': '…', 'textbar': '|', 'textasciitilde': '~', 'textbackslash': '\\', '%': '%', '#': '#', '$': '$', '&': '&amp;',
        '_': '_', '{': '{', '}': '}', ' ': ' ', '\n': ' ', ',': '\u202f', ';': ' ', ':': ' ', '!': '', '/': '', '-': '', '@': '', '*': '',
        'quad': '\u2003', 'qquad': '\u2003', 'tk': 'Tk\u202f', 'pc': '%', 'jpstar': '<i class="st" title="৩+ পরীক্ষায় এসেছে">★</i>', 'S': '§',
        'textbullet': '•', 'textperiodcentered': '·', 'textemdash': '—', 'textendash': '–', 'TeX': 'TeX', 'copyright': '©',
        'textdegree': '°', 'textrightarrow': '→', 'slash': '/', 'par': None, 'medskip': None, 'smallskip': None, 'bigskip': None}
WRAP = {'textbf': 'b', 'emph': 'em', 'textit': 'i', 'underline': 'u', 'textsubscript': 'sub', 'textsuperscript': 'sup', 'texttt': 'code'}
SPANS = {'textsc': 'sc', 'mirW': 'mir', 'watW': 'wat', 'rotW': 'rot', 'flipL': 'mir', 'vflipL': 'wat', 'optW': 'opt-w', 'fbox': 'fbox',
         'reflectbox': 'mir', 'asof': 'asof'}
PASS = {'jplat', 'jpsym', 'mbox', 'textsf', 'textrm', 'textnormal', 'hbox', 'text'}
NATIVE = {'drill', 'bhab', 'bpart', 'sar', 'spk', 'rchead', 'tr', 'uda', 'sol', 'ans', 'vq', 'tk', 'pc', 'mirW', 'watW', 'rotW', 'flipL', 'vflipL', 'flipEach',
          'optW', 'jpstar', 'banknote', 'jplat', 'evtl', 'pq', 'pqr', 'pqE', 'mt', 'mte', 'mtv', 'mtsec', 'kr', 'testhead', 'pqflag', 'tablestart', 'tableend', 'pyqline', 'revlabel', 'revhead', 'revend', 'qfig', 'pqF', 'rr', 'unithead'}
PQFLAG = ['', 'উৎসের কী সংশোধিত', 'সঠিক উত্তর বিকল্পে নেই', 'বিতর্কিত', 'চিত্রনির্ভর']


class ConvertError(Exception):
    pass


def strip_comments(s):
    # a comment eats its line end and the indentation of the next line, as TeX does; a whole-line comment leaves nothing
    s = re.sub(r'(?m)^[ \t]*%[^\n]*\n', '', s)
    return re.sub(r'(?<!\\)((?:\\\\)*)%[^\n]*\n[ \t]*', r'\1', s)


def picmacros(s):
    return [m.group(1) for m in re.finditer(r'(?m)^\\newcommand\{\\(\w+)\}', s) if m.group(1) not in ('qfig', 'hatched')] if re.search(r'(?m)^\\newcommand\{\\qfig\}', s) else []


def plain(h):
    """visible text of an HTML fragment (TeX formulas stay as TeX)"""
    h = re.sub(r'<(br|/p|/li|/tr|/div|/h\d|/td|/th)\b[^>]*>', ' ', h)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h))).strip()


def norm(h):
    return re.sub(r'[\W_]+', '', plain(h).lower().translate(EN).replace('য়', 'য়').replace('ড়', 'ড়').replace('ঢ়', 'ঢ়'))


def matchbrace(s, i, a='{', b='}'):
    d = 0; n = len(s); j = i
    while j < n:
        c = s[j]
        if c == '\\': j += 2; continue
        if c == a: d += 1
        elif c == b:
            d -= 1
            if d == 0: return j
        elif a == '[' and c == '{': j = matchbrace(s, j)
        j += 1
    raise ConvertError('unbalanced ' + a + ' near: ' + s[i:i + 60])


def split_top(s, seps):
    """split at top level on the given separators ('&' or '\\\\'), skipping groups, math and nested environments"""
    out = []; cur = 0; i = 0; n = len(s); math = False; env = 0
    while i < n:
        c = s[i]
        if c == '\\':
            if s.startswith('\\begin{', i): env += 1; i += 7; continue
            if s.startswith('\\end{', i): env -= 1; i += 5; continue
            if s.startswith('\\\\', i):
                if '\\\\' in seps and not math and not env:
                    out.append(s[cur:i]); i += 2
                    if s[i:i + 1] == '*': i += 1
                    m = re.match(r'\s*\[[-+.\d]+\s*(?:pt|em|ex|mm|cm)\]', s[i:])
                    if m: i += m.end()
                    cur = i; continue
                i += 2; continue
            i += 2; continue
        if c == '{': i = matchbrace(s, i) + 1; continue
        if c == '$': math = not math
        elif c in seps and not math and not env: out.append(s[cur:i]); cur = i + 1
        i += 1
    out.append(s[cur:]); return out


class Builder:
    """collects blocks; text goes to an open paragraph whose style tags survive paragraph breaks"""
    def __init__(self): self.out = []; self.par = []; self.tags = []
    def add(self, h): self.par.append(h)
    def open(self, o, c): self.tags.append((o, c)); self.par.append(o)
    def close_to(self, n):
        while len(self.tags) > n: self.par.append(self.tags.pop()[1])
    def flush(self):
        h = ''.join(self.par + [c for _, c in reversed(self.tags)])
        self.par = [o for o, _ in self.tags]
        h = re.sub(r'<(b|i|em|u|span)( [^>]*)?>\s*</\1>', '', re.sub(r'[ \t\n]+', ' ', h)).strip()
        h = re.sub(r'^(<br>\s*)+|(\s*<br>)+$', '', h).strip()
        if h: self.out.append('<p>' + h + '</p>')
    def block(self, h):
        self.flush()
        if h: self.out.append(h)
        elif self.out and re.match(r'<h[345]', self.out[-1]): self.out.pop()   # an empty table takes its heading with it
    def html(self): self.flush(); return '\n'.join(self.out)


class Converter:
    def __init__(self, vol, read, macros=None, pics=()):
        self.vol = vol; self.read = read            # read(name) -> text of an \input file
        self.pics = set(pics); self.pqfig = ''; self.user = dict(macros or {})              # macros defined in main.tex / *.sty / the chapter
        self.figs = {}; self.figdefs = ''; self.warn = []; self.n = {}; self.intro = ''
        self.reset()

    def reset(self):
        self.sections = []; self.cur = None; self.questions = []; self.cards = []; self.tests = []; self.test = None; self.labels = {}
        self.pqwhy = ''; self.pqfive = ''; self.pqsec = ''; self.udn = 0; self.trn = 0; self.infile = []; self.bank = None; self.subh = ''; self.chapter = None
        self.wopen = False; self.nsub = 0; self.quiet = 0

    def count(self, k):
        if not self.quiet: self.n[k] = self.n.get(k, 0) + 1

    # ---------- macro definitions ----------
    def define(self, s, i):
        """\\newcommand{\\x}[n][default]{body} starting after the command word; returns the new position"""
        s0 = i; m = re.match(r'\*?\s*(?:\{\s*\\([A-Za-z@]+)\s*\}|\\([A-Za-z@]+))\s*(?:\[(\d)\])?\s*(\[)?', s[i:])
        if not m: raise ConvertError('unreadable definition: ' + s[i:i + 60])
        name = m.group(1) or m.group(2); n = int(m.group(3) or 0); i += m.end(); opt = None
        if m.group(4): e = matchbrace(s, i - 1, '[', ']'); opt = s[i:e]; i = e + 1
        i += len(s[i:]) - len(s[i:].lstrip())
        if s[i] != '{': raise ConvertError('unreadable definition of \\' + name)
        e = matchbrace(s, i)
        if name not in NATIVE and name not in SYMB: self.user[name] = (n, opt, s[i + 1:e])
        return e + 1, name, s[s0:e + 1]

    # ---------- argument reading ----------
    def ws(self, s, i):
        while i < len(s) and s[i] in ' \t\n': i += 1
        return i

    def arg(self, s, i):
        i = self.ws(s, i)
        if i >= len(s): raise ConvertError('missing argument at end of text')
        if s[i] == '{': e = matchbrace(s, i); return s[i + 1:e], e + 1
        if s[i] == '\\': m = re.match(r'\\([A-Za-z@]+|.)', s[i:], re.S); return m.group(0), i + m.end()
        return s[i], i + 1

    def args(self, s, i, n):
        r = []
        for _ in range(n): a, i = self.arg(s, i); r.append(a)
        return r, i

    def opt(self, s, i):
        j = self.ws(s, i)
        if j < len(s) and s[j] == '[': e = matchbrace(s, j, '[', ']'); return s[j + 1:e], e + 1
        return None, i

    # ---------- main walk ----------
    def inline(self, s):
        h = self.conv(s)
        m = re.fullmatch(r'<p>((?:(?!</?p>).)*)</p>', h, re.S)
        return m.group(1) if m else h

    def conv(self, s):
        b = Builder(); self.walk(s, b); return b.html()

    def walk(self, s, b):
        i = 0; n = len(s); depth = len(b.tags)
        while i < n:
            c = s[i]
            if c == '\\':
                m = re.match(r'\\([A-Za-z@]+|.)', s[i:], re.S)
                if not m: raise ConvertError('stray backslash')
                name = m.group(1); j = i + m.end()
                try: i = self.command(name, s, j, b, i)
                except ConvertError as e:
                    if not getattr(e, 'ctx', None): e.ctx = s[max(0, i - 30):i + 110].replace('\n', ' ')
                    raise
                if name.isalpha() and i == j:
                    while i < n and s[i] in ' \t': i += 1
                    if i < n and s[i] == '\n' and s[i + 1:i + 2].strip(): i += 1
                continue
            if c == '{':
                e = matchbrace(s, i); d = len(b.tags); self.walk(s[i + 1:e], b); b.close_to(d); i = e + 1; continue
            if c == '$':
                if s[i + 1:i + 2] == '$': e = s.index('$$', i + 2); b.block(self.math(s[i + 2:e], True)); i = e + 2; continue
                e = i + 1
                while e < n and s[e] != '$': e += 2 if s[e] == '\\' else 1
                if e >= n: raise ConvertError('unclosed $ near: ' + s[i:i + 60])
                b.add(self.math(s[i + 1:e])); i = e + 1; continue
            if c == '\n':
                m = re.match(r'\n[ \t]*\n\s*', s[i:])
                if m: b.flush(); i += m.end(); continue
                b.add(' '); i += 1; continue
            if c == '~': b.add('\u00a0'); i += 1; continue
            if c == '&': raise ConvertError('stray & outside a table: ' + s[max(0, i - 40):i + 40])
            if c == '}': raise ConvertError('stray } near: ' + s[max(0, i - 60):i + 20])
            m = re.match(r"[^\\{}$\n~&%]+", s[i:])
            if m: b.add(self.text(m.group(0), s[i - 1:i])); i += m.end(); continue
            b.add(html.escape(c, False)); i += 1
        b.close_to(depth)

    def text(self, t, before=''):
        t = html.escape(t, False).replace('``', '“').replace("''", '”').replace('---', '—').replace('--', '–').replace('`', '‘')
        t = re.sub(r"(^|[\s(\[“/–—=:])'(?=\S)", lambda m: m.group(1) + ('’' if m.group(1) == '' and before not in ('', ' ', '\n', '{', '(', '}') else '‘'), t)
        return t.replace("'", '’')

    def math(self, t, display=False):
        t = t.strip()
        for k in ('tk',): t = re.sub(r'\\' + k + r'(?![A-Za-z])\s*', r'\\text{Tk}\\,', t)
        t = re.sub(r'\\pc(?![A-Za-z])', r'\\%', t); t = re.sub(r'\\allowbreak(?![A-Za-z])', '', t)
        for name, (na, _, body) in self.user.items():
            if na == 0 and re.search(r'\\' + name + r'(?![A-Za-z])', t): t = re.sub(r'\\' + name + r'(?![A-Za-z])', lambda m: '{' + body + '}', t)
        self.count('math')
        h = html.escape(t, False)
        return f'<div class="M">{h}</div>' if display else f'<span class="m">{h}</span>'

    def color(self, c):
        base = c.split('!')[0]
        if base in ('cTrap', 'red'): return 'c-trap'
        if base == 'cRule': return 'c-rule'
        if base == 'cNow': return 'c-now'
        if base in ('JPgrey', 'black', 'gray', 'JPrule'): return 'c-dim'
        if base in ('accent', 'cConcept', 'cMnem', 'cPrac', 'cPYQ'): return 'c-acc'
        if base in ('JPink', 'white'): return ''
        raise ConvertError('unknown colour ' + c)

    def command(self, name, s, i, b, start):
        if name == '\\':
            if s[i:i + 1] == '*': i += 1
            m = re.match(r'\s*\[[-+.\d]+\s*(?:pt|em|ex|mm|cm)\]', s[i:]); i += m.end() if m else 0
            b.add('<br>'); return i
        if name in ('(', '['):
            e = s.index('\\)' if name == '(' else '\\]', i); h = self.math(s[i:e], name == '[')
            b.block(h) if name == '[' else b.add(h); return e + 2
        if name in ('par', 'medskip', 'smallskip', 'bigskip'): b.flush(); return i
        if name in ('newline', 'linebreak'): b.add('<br>'); return i
        if name in SYMB: b.add(SYMB[name]); return i
        if name in "'^\"~`=" or name in ('c', 'v', 'u', 'H'):   # accents
            import unicodedata
            a, i = self.arg(s, i); comb = {"'": '\u0301', '^': '\u0302', '"': '\u0308', '~': '\u0303', '`': '\u0300', '=': '\u0304', 'c': '\u0327', 'v': '\u030c', 'u': '\u0306', 'H': '\u030b'}[name]
            b.add(html.escape(unicodedata.normalize('NFC', a.replace('\\i', 'i') + comb), False)); return i
        if name in IGNORE:
            for k in IGNORE[name]:
                if k == 'm': _, i = self.arg(s, i)
                elif k == 'o': _, i = self.opt(s, i)
                else:
                    m = re.match(r'\s*=?\s*-?[.\d]*\s*(?:\\[A-Za-z]+|pt|em|ex|mm|cm)?\s?', s[i:]); i += m.end()
            return i
        if name in ('bfseries', 'itshape', 'em', 'ttfamily'):
            t = {'bfseries': 'b', 'ttfamily': 'code'}.get(name, 'i'); b.open(f'<{t}>', f'</{t}>'); return i
        if name in ('nolinkurl', 'url'):     # a web address, printed as it stands; it is not a link in the books either
            a, i = self.arg(s, i); b.add('<span class="url">' + html.escape(re.sub(r'\\([_%#&])', r'\1', a)).replace('.', '.<wbr>') + '</span>'); return i
        if name == 'mdseries': b.open('<span class="nb">', '</span>'); return i     # ordinary weight inside a bold heading
        if name == 'color':
            a, i = self.arg(s, i); k = self.color(a)
            if k: b.open(f'<span class="{k}">', '</span>')
            return i
        if name in WRAP or name in SPANS or name in PASS or name == 'textcolor':
            cls = None
            if name == 'textcolor': c, i = self.arg(s, i); cls = self.color(c)
            a, i = self.arg(s, i)
            o, c = (f'<{WRAP[name]}>', f'</{WRAP[name]}>') if name in WRAP else (f'<span class="{SPANS.get(name) or cls}">', '</span>') if (name in SPANS or cls) else ('', '')
            if name == 'asof': b.add(o + 'হালনাগাদ: ' + self.inline(a) + c); return i
            d = len(b.tags); b.open(o, c) if o else None; self.walk(a, b); b.close_to(d); return i
        if name == 'flipEach': a, i = self.arg(s, i); b.add('<span class="fe">' + ''.join(f'<span class="mir">{html.escape(x)}</span>' for x in a) + '</span>'); return i
        if name == 'hspace':
            if s[i:i + 1] == '*': i += 1
            _, i = self.arg(s, i); b.add('\u2003'); return i
        if name == 'rule':
            _, i = self.opt(s, i); (w, h), i = self.args(s, i, 2)
            if 'linewidth' in w: b.block('<hr>')
            elif re.match(r'0\s*pt|[\d.]+\s*ex$', w.strip()): pass     # a strut or a small square, not a gap to fill
            else: b.add('<span class="blank">____</span>')
            return i
        if name == 'hrule': i += re.match(r'\s*(?:(?:height|width|depth)\s*-?[.\d]+\s*(?:pt|em|ex|mm|cm)\s*)*', s[i:]).end(); return i
        if name == 'raisebox': _, i = self.arg(s, i); a, i = self.arg(s, i); b.add(self.inline(a)); return i
        if name == 'makebox': _, i = self.opt(s, i); _, i = self.opt(s, i); a, i = self.arg(s, i); b.add(self.inline(a) + ' '); return i
        if name == 'scalebox': _, i = self.arg(s, i); _, i = self.opt(s, i); a, i = self.arg(s, i); b.add(self.inline(a)); return i
        if name == 'centerline': a, i = self.arg(s, i); b.block('<p class="ctr">' + self.inline(a) + '</p>'); return i
        if name in ('newcommand', 'renewcommand', 'providecommand'):
            i, nm, src = self.define(s, i)
            if nm not in ('arraystretch',): self.figdefs += ('\\providecommand' if name != 'renewcommand' else '\\renewcommand') + src + '\n'
            return i
        if name == 'def':
            m = re.match(r'\\([A-Za-z@]+)((?:#\d)*)', s[i:]); e = matchbrace(s, i + m.end()); src = s[i:e + 1]
            self.user[m.group(1)] = (len(m.group(2)) // 2, None, s[i + m.end() + 1:e]); self.figdefs += '\\def' + src + '\n'; return e + 1
        if name == 'newenvironment':
            (nm,), i = self.args(s, i, 1); _, i = self.opt(s, i); _, i = self.args(s, i, 2)
            if nm not in ('kobita', 'jptable', 'drills'): raise ConvertError('new environment needs support in texconv.py: ' + nm)
            return i
        if name == 'newtcolorbox':
            nm, i = self.arg(s, i); _, i = self.opt(s, i); _, i = self.opt(s, i); _, i = self.arg(s, i)
            if nm not in ('tbox', 'jpletter'): raise ConvertError('new box needs support in texconv.py: ' + nm)
            return i
        if name == 'tikzset':     # "every picture" squeezes one block to fit its page; spread over the chapter it would flatten squares and circles
            a, i = self.arg(s, i)
            if 'every picture' not in a: self.figdefs += '\\tikzset{' + a + '}\n'
            return i
        if name == 'begin': return self.environment(s, i, b, start)
        if name == 'item': raise ConvertError('\\item outside a list')
        if name == 'input':
            a, i = self.arg(s, i)
            if a.startswith('figures/') and picmacros(self.read(a)):       # a file of picture commands: each use of one is a picture
                d = strip_comments(self.read(a)); self.pics |= set(picmacros(d)); self.walk(d, b); return i
            if 'maplib' in a or a.startswith('figures/'): self.figure(s[start:i], b); return i
            self.infile.append(a); old = self.bank; self.bank = a if '/banks/' in a else None
            try: self.walk(strip_comments(self.read(a)), b)
            except ConvertError as e: e.file = getattr(e, 'file', None) or a; raise
            self.infile.pop(); self.bank = old; return i
        if name == 'resizebox':
            if s[i:i + 1] == '*': i += 1
            (_, _, body), i = self.args(s, i, 3); self.figure(s[start:i], b); return i
        if name == 'csname':          # figures of the solved papers are called by name
            e = s.index('\\endcsname', i); nm = s[i:e].strip(); i = e + len('\\endcsname')
            if not nm.startswith('jpfig'): raise ConvertError('unknown \\csname ' + nm)
            self.figure(s[start:i], b); return i
        if name == 'pqF': self.pqfig, i = self.arg(s, i); return i
        if name == 'qfig': a, i = self.arg(s, i); self.figure(s[start:i], b); return i
        if name in self.pics: _, i = self.args(s, i, self.user[name][0]); self.figure(s[start:i], b); return i
        if name in FIGCMD: _, i = self.args(s, i, FIGCMD[name]); self.figure(s[start:i], b); return i
        return self.book_command(name, s, i, b)

    # ---------- book-level macros ----------
    def book_command(self, name, s, i, b):
        if name == 'chapter':
            if s[i:i + 1] == '*': i += 1
            _, i = self.opt(s, i); a, i = self.arg(s, i); self.chapter = plain(self.inline(a)); return i
        if name == 'section':
            star = s[i:i + 1] == '*'; i += star; _, i = self.opt(s, i); a, i = self.arg(s, i)
            self.endsection(b); self.cur = {'t': self.inline(a), 'star': star}; self.count('section'); self.subh = ''; return i
        if name in ('subsection', 'subsubsection'):
            if s[i:i + 1] == '*': i += 1
            _, i = self.opt(s, i); a, i = self.arg(s, i); h = self.inline(a); self.subh = plain(h); self.nsub += 1
            lv = 3 if name == 'subsection' else 4; b.block(f'<h{lv} id="h{self.nsub}">{h}</h{lv}>'); self.count('subsection'); return i
        if name == 'writtenhead':
            a, i = self.arg(s, i); b.flush(); h = self.inline(a); self.nsub += 1
            if self.wopen: b.out.append('</div>')
            b.out.append(f'<div class="written"><h3 class="wr" id="h{self.nsub}"><span>✍ {"Written" if self.vol == 2 else "লিখিত"}</span> {h}</h3>')
            self.wopen = True; self.count('written'); self.subh = plain(h)
            if self.cur is not None: self.cur.setdefault('w', []).append([plain(h), f'h{self.nsub}'])
            return i
        if name == 'unithead':
            (t, h), i = self.args(s, i, 2); tags = {}
            for x in t.split(','):
                k, _, v = x.strip().partition('/'); tags[k.strip()] = int(v)
            if self.cur is None: raise ConvertError('\\unithead before the first \\section')
            if 'x' in self.cur: b.block('<p class="tags">' + ' · '.join(f'<b>{k}</b> {"★" * v}' for k, v in tags.items()) + '</p>')
            for k, v in tags.items(): self.cur.setdefault('x', {}); self.cur['x'][k] = max(v, self.cur['x'].get(k, 0))
            m = re.match(r'[\d০-৯,]+', h.strip())
            if m: self.cur['h'] = self.cur.get('h', 0) + int(m.group(0).replace(',', '').translate(EN))
            return i
        if name == 'jpmindmap':
            (c, body), i = self.args(s, i, 2); self.count('mindmap')
            b.block('<div class="mm"><div class="mm-c">' + self.inline(c) + '</div><ul>' + ''.join(
                f'<li><b>{self.inline(k)}</b><span>{self.inline(v)}</span></li>' for k, v in self.pairs(body)) + '</ul></div>'); return i
        if name == 'hitschart':
            (mx, body), i = self.args(s, i, 2); self.count('hitschart'); mx = float(mx.translate(EN))
            b.block('<div class="hc" role="img" aria-label="' + html.escape(', '.join(plain(self.inline(k)) + ' ' + v.strip() for k, v in self.pairs(body))) + '">' + ''.join(
                f'<div><span>{self.inline(k)}</span><i style="--w:{100 * float(v.strip("{} ").translate(EN)) / mx:.1f}%"></i><b>{v.strip("{} ")}</b></div>' for k, v in self.pairs(body)) + '</div>'); return i
        if name == 'evtl':
            a, i = self.arg(s, i); self.count('timeline')
            b.block('<ol class="tl">' + ''.join(f'<li><b>{self.inline(k)}</b><span>{self.inline(v)}</span></li>' for k, v in self.pairs(a)) + '</ol>'); return i
        if name == 'banknote': b.block(f'<p class="banknote" data-bn="{self.vol}"></p>'); return i
        if name == 'sidenote': a, i = self.arg(s, i); b.block('<p class="side">' + self.inline(a) + '</p>'); return i
        if name == 'seevol':
            (v, x), i = self.args(s, i, 2); b.add(f'<a class="xv" data-xv="{plain(self.inline(v)).translate(EN)}:{html.escape(plain(self.inline(x)).translate(EN))}">খণ্ড {self.inline(v)}, §{self.inline(x)}</a>'); self.count('seevol'); return i
        if name == 'label':
            a, i = self.arg(s, i); self.labels[a] = len(self.sections) + (1 if self.cur is not None else 0); return i
        if name == 'ref': a, i = self.arg(s, i); b.add(f'<a class="xr" data-xr="{html.escape(a)}">§</a>'); return i
        if name == 'mcq':
            a, i = self.args(s, i, 8); self.question('mcq', a[0], a[1:5], a[5], a[6], a[7], b); return i
        if name == 'pqr': self.pqwhy, i = self.arg(s, i); return i
        if name == 'pqE': self.pqfive, i = self.arg(s, i); return i
        if name == 'pq':
            a, i = self.args(s, i, 9); opts = a[3:7] + ([self.pqfive] if self.pqfive.strip() else [])
            self.question('pq', a[2] + ('\\par ' + self.pqfig if self.pqfig.strip() else ''), opts, a[7], self.pqwhy, '', b, num=a[0], sub=a[1], flag=int(a[8].translate(EN) or 0)); return i
        if name == 'pqflag': a, i = self.arg(s, i); f = PQFLAG[int(a)]; b.add(f' <span class="flag">{f}</span>' if f else ''); return i
        if name in ('mt', 'mte', 'mtv'):
            a, i = self.args(s, i, 7 if name == 'mtv' else 6)
            if self.test is None:   # worked examples printed in test format, with their key right after
                self.test = {'t': '', 'm': '', 'd': '', 'q': [], 'inline': 1}
            self.question('mt', a[1], a[2:], None, '', '', b, num=a[0], sub=self.pqsec); return i
        if name == 'mtsec':
            (t, m), i = self.args(s, i, 2); self.pqsec = plain(self.inline(t)); b.block(f'<h4 class="mtsec">{self.inline(t)} <small>{self.inline(m)}</small></h4>'); return i
        if name == 'testhead':
            a, i = self.args(s, i, 3); t = [plain(self.inline(x)) for x in a]; self.test = {'t': t[0], 'm': t[1], 'd': t[2], 'q': [], 'src': self.infile[-1] if self.infile else ''}
            self.tests.append(self.test); self.pqsec = ''; b.block(f'<div class="testhead" data-test="{len(self.tests) - 1}"><h3>{t[0]}</h3><p>{t[1]}</p><p>{t[2]}</p></div>'); self.count('test'); return i
        if name == 'kr':
            (num, a, w), i = self.args(s, i, 3); k = num.translate(EN).strip(); self.count('kr')
            q = [x for x in self.test['q'] if str(x['n']) == k]
            if len(q) != 1: raise ConvertError(f'answer key {num} has {len(q)} questions in {self.test["t"]}')
            if 'a' in q[0]: raise ConvertError(f'answer key {num} given twice in {self.test["t"]}')
            self.setans(q[0], a); w = self.inline(w)
            if w: q[0]['w'] = w
            return i
        # vol 1 / 3 / 5 local helpers
        if name == 'bhab': a, i = self.arg(s, i); self.nsub += 1; b.block(f'<h3 id="h{self.nsub}">{self.inline(a)}</h3>'); self.subh = plain(a); return i
        if name == 'bpart': a, i = self.arg(s, i); b.flush(); b.add(f'<b class="c-acc">{self.inline(a)}:</b> '); return i
        if name == 'sar': b.flush(); b.add('<b class="c-acc">সারমর্ম:</b> '); return i
        if name == 'spk': a, i = self.arg(s, i); b.flush(); b.add(f'<b class="c-acc spk">{self.inline(a)}:</b> '); return i
        if name in ('pyqline', 'revlabel'): a, i = self.arg(s, i); b.block(f'<h5 class="lab">{"বিগত প্রশ্ন · Past questions · " if name == "pyqline" else ""}{self.inline(a)}</h5>'); return i
        if name == 'revhead': a, i = self.arg(s, i); b.block(f'<h5 class="lab">নিয়ম ও শর্টকাট · Rule · {self.inline(a)}</h5>'); return i
        if name == 'rchead': a, i = self.arg(s, i); b.block(f'<h4>{self.inline(a)}</h4>'); return i
        if name == 'tr':
            (x, y), i = self.args(s, i, 2); self.trn += 1
            b.block(f'<div class="tbox"><p><b>{str(self.trn).translate(BN)}.</b> {self.inline(x)}</p><details><summary>অনুবাদ দেখুন</summary><p>{self.inline(y)}</p></details></div>'); return i
        if name == 'uda':
            o, i = self.opt(s, i); self.udn += 1; b.flush(); self.count('example')
            b.add(f'<b class="uda">উদাহরণ {str(self.udn).translate(BN)}' + (f' <small>[{self.inline(o)}]</small>' if o else '') + '.</b> '); return i
        if name == 'sol': b.flush(); b.add('<b class="sol">সমাধান:</b> '); return i
        if name == 'ans': a, i = self.arg(s, i); b.block(f'<p class="ans">উত্তর: {self.inline(a)}</p>'); return i
        if name == 'vq':
            (q, a), i = self.args(s, i, 2); self.count('vq'); qh = self.inline(q); ah = self.inline(a)
            b.block(f'<details class="vq"><summary>{qh}</summary><div>{ah}</div></details>')
            self.card(qh, ah, ''); return i
        if name in self.user:
            n, opt, body = self.user[name]; vals = []
            if opt is not None: o, i = self.opt(s, i); vals.append(o if o is not None else opt)
            while len(vals) < n: a, i = self.arg(s, i); vals.append(a)
            for k, v in enumerate(vals): body = body.replace('#' + str(k + 1), v)
            self.depth = getattr(self, 'depth', 0) + 1
            if self.depth > 20: raise ConvertError('macro recursion in \\' + name)
            d = len(b.tags); self.walk(body, b); b.close_to(d) if not re.search(r'\\(color|bfseries|itshape)\b[^{]*$', body) else None; self.depth -= 1; return i
        raise ConvertError('unknown macro \\' + name)

    def pairs(self, body):
        r = []
        for x in split_top(body, ','):
            x = x.strip()
            if not x: continue
            p = split_top(x, '/')
            if len(p) < 2: raise ConvertError('expected label/value: ' + x[:60])
            un = lambda z: z.strip()[1:-1] if z.strip().startswith('{') and matchbrace(z.strip(), 0) == len(z.strip()) - 1 else z.strip()
            r.append((un('/'.join(p[:-1])), un(p[-1])))
        return r

    # ---------- questions ----------
    def setans(self, q, a):
        t = plain(self.inline(a)).strip(' ()।.')
        ks = [LETTERS.get(x.strip(' ()')) for x in re.split(r'[/,]| ও | বা | or | and ', t)]
        if t and all(k is not None and k < len(q['o']) for k in ks) and q['o']: q['a'] = ks[0] if len(ks) == 1 else ks
        elif not q['o']: q['t'] = self.inline(a)          # short-answer question
        elif q.get('f') in (2, 3, 4) or not t or re.match(r'কোনোটিই নয়|কোনোটিই নয়|বিকল্পে নেই|None of', t): q['t'] = self.inline(a) or '—'; q['a'] = -1  # no correct option / disputed
        else: raise ConvertError('answer key not readable: ' + (t or '(empty)') + ' for ' + plain(q['s'])[:60])

    def question(self, kind, stem, opts, ans, why, src, b, num=None, sub='', flag=0):
        self.count(kind); o = [self.inline(x) for x in opts]
        if not any(plain(x) or '<' in x for x in o): o = []
        q = {'k': kind, 's': self.inline(stem), 'o': o}
        if flag: q['f'] = flag
        if ans is not None: self.setans(q, ans)
        w = self.inline(why) if why.strip() else ''
        if w: q['w'] = w
        e = self.inline(src) if src.strip() else ''
        if e: q['e'] = html.unescape(e)     # the page escapes it
        if sub: q['sub'] = plain(self.inline(sub))
        if num is not None: q['n'] = int(num.translate(EN))
        if self.subh and kind == 'mcq': q['h'] = self.subh
        key = norm(q['s']) + '|' + '|'.join(sorted(norm(x) or x for x in o)); q['id'] = hashlib.sha1(key.encode()).hexdigest()[:9]; q['sec'] = len(self.sections) + (1 if self.cur is not None else 0)
        self.questions.append(q)
        if kind == 'mt':
            self.test['q'].append(q)
            if self.test.get('inline'): b.block(f'<div class="q" data-i="{len(self.questions) - 1}"></div>')
            else: q['test'] = len(self.tests) - 1
        else: b.block(f'<div class="q" data-i="{len(self.questions) - 1}"></div>')

    def card(self, f, bk, e):
        if not plain(f) or not plain(bk): return
        self.cards.append({'id': 'c' + hashlib.sha1((norm(f) + '|' + self.subh).encode()).hexdigest()[:8], 'f': f, 'b': bk, 'e': e, 'g': self.subh, 'sec': len(self.sections) + (1 if self.cur is not None else 0)})

    # ---------- environments ----------
    def envbody(self, s, i, env):
        d = 1; pat = re.compile(r'\\(begin|end)\{' + re.escape(env) + r'\}')
        for m in pat.finditer(s, i):
            d += 1 if m.group(1) == 'begin' else -1
            if d == 0: return s[i:m.start()], m.end()
        raise ConvertError('\\begin{' + env + '} is never closed (mid-edit file?)')

    def environment(self, s, i, b, start):
        env, i = self.arg(s, i)
        if env in FIGENV: body, e = self.envbody(s, i, env); self.figure(s[start:e], b); return e
        if env in MATHENV:
            body, e = self.envbody(s, i, env); self.count('align'); b.block(self.math('\\begin{' + env + '}' + body + '\\end{' + env + '}', True)); return e
        if env in TABLES:
            pos, i = self.opt(s, i)
            if TABLES[env]: _, i = self.arg(s, i)
            pos, i = self.opt(s, i) if pos is None else (pos, i)
            spec, i = self.arg(s, i); body, e = self.envbody(s, i, env); b.block(self.table(spec, body)); return e
        if env == 'figure': _, i = self.opt(s, i); env = 'center'; body, e = self.envbody(s, i, 'figure'); b.block('<div class="ctr">' + self.conv(body) + '</div>'); return e
        body, e = self.envbody(s, i, env)
        if env in BOXES:
            o, k = self.opt(body, 0); self.count(env)
            lab = BOXES[env] + (' · ' + self.inline(o) if o else ''); b.block(f'<section class="box {env}"><h5>{lab}</h5>{self.conv(body[k:])}</section>'); return e
        if env in ('itemize', 'enumerate'):
            _, k = self.opt(body, 0); self.count('list'); t = 'ul' if env == 'itemize' else 'ol'; items = self.items(body[k:]); b.block(f'<{t}>' + ''.join(
                '<li>' + (f'<b>{self.inline(o)}</b> ' if o else '') + self.inline(x) + '</li>' for o, x in items) + f'</{t}>'); return e
        if env in ('center', 'multicols', 'small', 'footnotesize', 'flushleft', 'flushright', 'samepage', 'scriptsize', 'raggedright'):
            k = 0
            if env == 'multicols': _, k = self.arg(body, 0); _, k = self.opt(body, k)
            h = self.conv(body[k:]); b.block(f'<div class="ctr">{h}</div>' if env == 'center' and '<table' not in h and h else h); return e
        if env == 'minipage':
            _, k = self.opt(body, 0); _, k = self.arg(body, k); b.block('<div class="tbox">' + self.conv(body[k:]) + '</div>'); return e
        if env in ('tbox', 'jpletter'): b.block('<div class="tbox">' + self.conv(body) + '</div>'); return e
        if env == 'jptable': _, k = self.opt(body, 0); b.block(self.conv(body[k:])); return e     # [9] = lines to keep together in print
        if env == 'rulerows':
            self.count('rulerows'); rows = []; k = 0
            while True:
                m = re.compile(r'\s*\\rr(?![A-Za-z])').match(body, k)
                if not m: break
                (x, y), k = self.args(body, m.end(), 2); rows.append(f'<tr><td>{self.inline(x)}</td><td>{self.inline(y)}</td></tr>')
            if body[k:].strip(): raise ConvertError('text outside \\rr rows: ' + body[k:k + 60])
            b.block('<div class="tw"><table class="n2 rr"><tbody>' + ''.join(rows) + '</tbody></table></div>'); return e
        if env == 'drills':          # quick question -> answer rows; the answer opens on tap and becomes a flashcard
            rows = []; k = 0
            while True:
                m = re.compile(r'\s*\\drill(?![A-Za-z])').match(body, k)
                if not m: break
                (x, y), k = self.args(body, m.end(), 2); x = self.inline(x); y = self.inline(y); self.count('drill'); self.card(x, y, '')
                rows.append(f'<details class="vq"><summary>{x}</summary><div>{y}</div></details>')
            if body[k:].strip(): raise ConvertError('text outside \\drill rows: ' + body[k:k + 60])
            b.block('<div class="drills">' + ''.join(rows) + '</div>'); return e
        if env == 'kobita': b.block('<blockquote class="kobita">' + self.conv(body) + '</blockquote>'); return e
        if env in ('quote', 'quotation'): b.block('<blockquote>' + self.conv(body) + '</blockquote>'); return e
        if env == 'jptimeline':
            self.count('timeline'); _, k = self.args(body, 0, 2); rows = []
            for m in re.finditer(r'\\tlevent', body): (y, t), _ = self.args(body, m.end(), 2); rows.append(f'<li><b>{self.inline(y)}</b><span>{self.inline(t)}</span></li>')
            b.block('<ol class="tl">' + ''.join(rows) + '</ol>'); return e
        raise ConvertError('unknown environment ' + env)

    def items(self, body):
        marks = []; d = 0
        for m in re.finditer(r'\\begin\{(?:itemize|enumerate)\}|\\end\{(?:itemize|enumerate)\}|\\item(?![A-Za-z])', body):
            if m.group(0).startswith('\\begin'): d += 1
            elif m.group(0).startswith('\\end'): d -= 1
            elif d == 0: marks.append((m.start(), m.end()))
        head = body[:marks[0][0]] if marks else body
        if re.sub(r'\\(setlength|itemsep|small|footnotesize)[^\n]*|\s', '', head): raise ConvertError('text before the first \\item: ' + head[:60])
        r = []
        for k, (a, z) in enumerate(marks):
            t = body[z:marks[k + 1][0] if k + 1 < len(marks) else len(body)]; o, j = self.opt(t, 0) if t.lstrip(' ').startswith('[') else (None, 0); r.append((o, t[j:]))
        return r

    def figdeps(self, src):
        """text of the shared files a picture is drawn from, so a corrected map or clock is drawn again"""
        t = ''.join(self.read(m) for m in re.findall(r'\\input\{([^}]+)\}', src))
        lib = self.read('../common/jpfigures.sty'); own = re.findall(r'\\(?:newcommand|NewDocumentCommand|newenvironment|tikzset|def)\*?\s*\{?\\?([A-Za-z]{4,})', lib)
        return t + (lib if any(re.search(r'[\\{]' + n + r'(?![A-Za-z])', src + self.figdefs) for n in own) else '')

    def figure(self, src, b):
        self.count('figure'); fid = 'f' + hashlib.sha1((src + self.figdefs + self.figdeps(src)).encode()).hexdigest()[:11]
        where = self.subh or (plain(self.cur['t']) if self.cur else self.chapter or '')
        self.figs[fid] = {'src': src, 'defs': self.figdefs, 'vol': self.vol, 'alt': where}
        b.block(f'<figure class="fig"><img data-fig="{fid}" alt="চিত্র: {html.escape(where)}" loading="lazy"></figure>')

    # ---------- tables ----------
    def colspec(self, spec):
        cols = []; i = 0
        while i < len(spec):
            c = spec[i]
            if c in ' \n|': i += 1; continue
            if c in '@!<>': e = matchbrace(spec, self.ws(spec, i + 1)); i = e + 1; continue
            if c == '*':
                (k, sub), i = self.args(spec, i + 1, 2); cols += self.colspec(sub) * int(k); continue
            if c in 'pmb': _, i = self.arg(spec, i + 1); cols.append('l'); continue
            if c in 'lLXcrC': cols.append({'c': 'c', 'C': 'c', 'r': 'r'}.get(c, 'l')); i += 1; continue
            raise ConvertError('unknown column type ' + c + ' in ' + spec)
        return cols

    def table(self, spec, body):
        self.count('table'); cols = self.colspec(spec); foot = ''
        # long tables: first head, repeated head, feet, then the rows
        cuts = [(m.start(), m.end(), m.group(1)) for m in re.finditer(r'\\(endfirsthead|endhead|endfoot|endlastfoot)(?![A-Za-z])', body)]
        head = None; p = 0
        for a, z, k in cuts:
            part = body[p:a]; p = z
            if k == 'endfirsthead' or (k == 'endhead' and head is None): head = part
            elif k in ('endfoot', 'endlastfoot') and re.sub(r'\\(bottomrule|midrule|hline)|\s', '', part) and 'multicolumn' not in part: raise ConvertError('table foot with content: ' + part[:60])
        body = (head + '\\midrule ' if head is not None else '') + body[p:]
        rows = []; heads = 0; seen = False; rule = r'\\(toprule|midrule|bottomrule|hline|zebra|small|footnotesize|cmidrule(?:\([a-z]*\))?\{[^}]*\}|cline\{[^}]*\}|addlinespace(?:\[[^\]]*\])?|specialrule\{[^}]*\}\{[^}]*\}\{[^}]*\}|rowcolor(?:\[[^\]]*\])?\{[^}]*\}|noalign\{[^}]*\}|nopagebreak|pagebreak|RaggedRight|raggedright)(?![A-Za-z])'
        for r in split_top(body, ['\\\\']):
            while True:
                r = r.lstrip(); m = re.match(rule, r)
                if not m: break
                if m.group(1) == 'midrule' and rows and not seen: heads = len(rows); seen = True
                r = r[m.end():]
            if not r.strip(): continue
            cells = []
            for c in split_top(r, ['&']):
                c = c.strip(); m = re.match(r'\\multicolumn(?![A-Za-z])', c); span = 1; al = None
                if m: (k, sp, txt), z = self.args(c, m.end(), 3); span = int(k); al = (self.colspec(sp) or ['l'])[0]; c = txt + c[z:]
                at = sum(x[1] for x in cells); cells.append((self.inline(c), span, al or (cols[at] if at < len(cols) else 'l')))
            if sum(x[1] for x in cells) > len(cols): raise ConvertError(f'row has {sum(x[1] for x in cells)} cells for {len(cols)} columns: ' + r[:80])
            rows.append(cells)
        if heads > 2: heads = 0
        if len(rows) <= heads:
            self.warn.append('empty table (header only) under "' + self.subh + '"' + (' in ' + self.bank if self.bank else '')); return ''
        self.lastrows = rows
        if self.bank and heads: self.bankcards(rows, heads)
        td = lambda c, t: f'<{t}' + (f' colspan="{c[1]}"' if c[1] > 1 else '') + (f' class="{c[2]}"' if c[2] != 'l' else '') + f'>{c[0]}</{t}>'
        num = ' num' if heads and re.sub(r'<[^>]+>', '', rows[0][0][0]).strip() in ('#', 'ক্রম', 'নং') else ''
        out = f'<div class="tw"><table class="n{len(cols)}{num}">'
        if heads: out += '<thead>' + ''.join('<tr>' + ''.join(td(c, 'th') for c in r) + '</tr>' for r in rows[:heads]) + '</thead>'
        out += '<tbody>' + ''.join('<tr' + (' class="grp"' if len(r) == 1 and r[0][1] > 1 else '') + '>' + ''.join(td(c, 'td') for c in r) + '</tr>' for r in rows[heads:]) + '</tbody></table></div>'
        return out

    def bankcards(self, rows, heads):
        hd = [plain(c[0]) for c in rows[0]]
        ex = [k for k, h in enumerate(hd) if re.search(r'পরীক্ষা|Asked|asked|Exam|exam|Paper', h)]
        if len(hd) != len(rows[heads]) or not hd: return
        use = [k for k, h in enumerate(hd) if k not in ex and h not in ('#', 'ক্রম', 'No.', 'No')]
        if len(use) < 2: return
        for r in rows[heads:]:
            if len(r) != len(hd): continue
            back = [r[k][0] for k in use[1:]]
            bk = back[0] if len(back) == 1 else '<br>'.join(f'<small>{html.escape(hd[k])}:</small> {r[k][0]}' for k in use[1:] if plain(r[k][0]))
            self.card(r[use[0]][0], bk, plain(r[ex[-1]][0]) if ex else '')

    # ---------- chapter ----------
    def endsection(self, b):
        h = b.html() + ('</div>' if self.wopen else ''); self.wopen = False; b.out = []
        if self.cur is None: self.intro = h
        else: self.cur['html'] = h; self.sections.append(self.cur); self.cur = None

    def run(self, src):
        self.reset(); self.intro = ''; b = Builder(); src = strip_comments(src); self.walk(src, b); self.endsection(b); return self
