"""TikZ figures -> SVG. Only figures whose source changed are compiled; lualatex runs hold the same lock as books/common/build.py."""
import os, re, shutil, subprocess, sys, tempfile, time


def size(p):
    try: m = re.search(r'<svg[^>]*?width="([\d.]+)(?:pt)?"[^>]*?height="([\d.]+)(?:pt)?"', open(p, encoding='utf8').read(3000))
    except FileNotFoundError: return None
    return (round(float(m.group(1)) * 4 / 3), round(float(m.group(2)) * 4 / 3)) if m else None


def locked(books, fn):
    import msvcrt
    f = open(os.path.join(books, 'common', '.build.lock'), 'a+')
    while True:
        try: f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); break
        except OSError: time.sleep(1)
    try: return fn()
    finally: f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1); f.close()


def build(figs, snap, books, out, skip=False):
    os.makedirs(out, exist_ok=True); todo = {k: f for k, f in figs.items() if not os.path.exists(f'{out}/{k}.svg')}
    if skip or not todo: return sorted(todo)
    for v in sorted({f['vol'] for f in todo.values()}):
        ids = [k for k, f in todo.items() if f['vol'] == v]; cwd = os.path.join(snap, f'vol{v}')
        pre = open(os.path.join(cwd, 'main.tex'), encoding='utf8').read().split('\\begin{document}')[0]; pre = re.sub(r'\\ifdefined\\JPonly[^\n]*', '', pre)
        body = ''.join('\\begingroup\n' + figs[k]['defs'] + '\\setbox\\figbox\\hbox{' + figs[k]['src'] + '}\\pagewidth=\\dimexpr\\wd\\figbox+6pt\\relax\\pageheight=\\dimexpr\\ht\\figbox+\\dp\\figbox+6pt\\relax\n'
                       '\\hoffset=-1in\\voffset=-1in\\shipout\\vbox{\\kern3pt\\hbox{\\kern3pt\\box\\figbox}}\n\\endgroup\n' for k in ids)
        open(os.path.join(cwd, 'figs.tex'), 'w', encoding='utf8').write(pre + '\\begin{document}\\newbox\\figbox\\color{JPink}\n' + body + '\\end{document}\n')
        t = time.time(); locked(books, lambda: subprocess.run(['lualatex', '-interaction=nonstopmode', 'figs.tex'], cwd=cwd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL))
        log = open(os.path.join(cwd, 'figs.log'), encoding='utf8', errors='replace').read(); err = re.findall(r'^!.*(?:\n.*){2}', log, re.M); m = re.search(r'\((\d+) pages?', log[log.rfind('Output written'):])
        print(f'figures vol{v}: {len(ids)} to build, {m.group(1) if m else 0} pages, {len(err)} errors, missing chars {log.count("Missing character")}, {time.time() - t:.0f}s')
        if err: print('\n'.join(err[:4]))
        if err or not m or int(m.group(1)) != len(ids): continue      # page numbers would not match the ids: leave them missing, the caller reports it
        for a in range(0, len(ids), 6):
            jobs = [subprocess.Popen(['pdftocairo', '-svg', '-f', str(a + n + 1), '-l', str(a + n + 1), 'figs.pdf', f'{k}.svg'], cwd=cwd) for n, k in enumerate(ids[a:a + 6])]
            for j in jobs: j.wait()
        for k in ids:
            s = open(os.path.join(cwd, k + '.svg'), encoding='utf8').read(); s = re.sub(r'(\d+\.\d{3})\d+', r'\1', s)
            open(f'{out}/{k}.svg', 'w', encoding='utf8', newline='\n').write(s)
    return [k for k in todo if not os.path.exists(f'{out}/{k}.svg')]
