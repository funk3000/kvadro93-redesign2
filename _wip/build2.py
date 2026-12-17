#!/usr/bin/env python3
"""Сборка kvadro93-redesign2 из копии rd1 (HTML живого kvadro93.ru) + новый слой k93.css/k93.js в стиле магазина."""
import os, re, sys, shutil
SRC = '/workspace/work/rd1'
DST = '/workspace/work/rd2'
OLD = '/kvadro93-redesign/'
NEW = '/kvadro93-redesign2/'
VER = sys.argv[1] if len(sys.argv) > 1 else 'k1'
SKIP_FILES = {'README.md', 'css/redesign.css', 'js/redesign.js', 'css/theme-v2.css', 'css/theme-v3.css'}
LAYER = 'build2'  # исходники слоя
SHOP = 'https://kvadro93.ru/magazin-k93-v3/russo/'

HEAD = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&amp;family=Russo+One&amp;family=Tektur:wdth,wght@75..100,400..900&amp;display=swap">\n'
        '<link rel="stylesheet" href="https://kvadro93.ru/css/kvadro93.woff2.css">\n'
        '<meta name="theme-color" content="#121212">\n'
        '<link rel="stylesheet" href="%scss/k93.css?v=%s">\n') % (NEW, VER)

def transform(html):
    html = html.replace(OLD, NEW)
    html = html.replace('href="/kvadro93-redesign"', 'href="/kvadro93-redesign2/"')
    # старый слой редизайна 1 убираем
    html = re.sub(r'<link[^>]+/css/(redesign|theme-v[23])\.css[^>]*>\s*', '', html)
    html = re.sub(r'<script[^>]+/js/redesign\.js[^>]*></script>\s*', '', html)
    # «Кафе» -> «Запчасти» в шапке и мобильном меню (подвал оставляем как в оригинале)
    def menu(block):
        return re.sub(r'<a href="%skafe/" class="menu__link">Кафе</a>' % re.escape(NEW),
                      '<a href="%s" class="menu__link">Запчасти</a>' % SHOP, block)
    for tag in (r'<header class="site-header[\s\S]*?</header>', r'<div class="site-aside" id="aside">[\s\S]*?<ul class="menu menu--sidebar">[\s\S]*?</ul>\s*</div>'):
        html = re.sub(tag, lambda m: menu(m.group(0)), html, count=1)
    # noindex на копии (оригинальную логику canonical не трогаем)
    if 'content="noindex' not in html:
        html = html.replace('<head>', '<head>\n<meta name="robots" content="noindex,nofollow">', 1)
    html = html.replace('</head>', HEAD + '</head>', 1)
    html = re.sub(r'<body([^>]*)>', lambda m: '<body'+(m.group(1).replace('class="','class="k93 ') if 'class="' in m.group(1) else m.group(1)+' class="k93"')+'>', html, count=1)
    js = '<script src="%sjs/k93.js?v=%s"></script>\n' % (NEW, VER)
    html = html.replace('</body>', js + '</body>', 1)
    return html

def main():
    # чистим всё, кроме .git, затем зеркалим rd1
    for n in os.listdir(DST):
        if n == '.git': continue
        p = os.path.join(DST, n)
        shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)
    cnt = 0
    for root, dirs, files in os.walk(SRC):
        dirs[:] = [d for d in dirs if d != '.git']
        for f in files:
            rel = os.path.relpath(os.path.join(root, f), SRC)
            if rel in SKIP_FILES: continue
            dst = os.path.join(DST, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if f.endswith('.html'):
                open(dst, 'w').write(transform(open(os.path.join(root, f), encoding='utf-8', errors='ignore').read())); cnt += 1
            elif f.endswith(('.css', '.js', '.json', '.webmanifest', '.txt')) and not f.endswith('.LICENSE.txt'):
                t = open(os.path.join(root, f), encoding='utf-8', errors='ignore').read().replace(OLD, NEW)
                open(dst, 'w').write(t)
            else:
                shutil.copy2(os.path.join(root, f), dst)
    # слой
    for f in ('k93.css',):
        shutil.copy2(os.path.join('/workspace/work', LAYER, f), os.path.join(DST, 'css', f))
    shutil.copy2(os.path.join('/workspace/work', LAYER, 'k93.js'), os.path.join(DST, 'js', 'k93.js'))
    open(os.path.join(DST, 'robots.txt'), 'w').write('User-agent: *\nDisallow: /\n')
    open(os.path.join(DST, '.nojekyll'), 'w').write('')
    open(os.path.join(DST, 'README.md'), 'w').write('# Квадро93 — редизайн 2 (превью)\n\nКопия kvadro93.ru в стиле магазина запчастей. Не индексируется.\n')
    print('html', cnt)

if __name__ == '__main__':
    main()
