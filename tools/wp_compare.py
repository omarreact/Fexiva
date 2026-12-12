#!/usr/bin/env python3
"""Compare every page of a running WordPress (theme active, Theme Setup run) against the HTML site."""
import json, os, re, sys, urllib.request, posixpath
from bs4 import BeautifulSoup
BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8080'
SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site')
pages = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pages.json')))
norm = lambda s: re.sub(r'\s+', ' ', s).strip()
def targets(soup, pagepath, wp):
    out = []
    for a in soup.select('main a[href], header a[href], footer a[href]'):
        h = a['href']
        if h.startswith(('http', '#', 'mailto')) and not h.startswith(BASE): 
            continue
        if wp: h = h.replace(BASE, '')
        else:
            h = posixpath.normpath(posixpath.join(pagepath.strip('/'), h))
            h = '/' + h.replace('index.html', '').strip('./').strip('/') + '/' if h not in ('index.html', '.') else '/'
            h = re.sub(r'/+', '/', h)
        out.append(h if h.startswith('/') else '/' + h)
    return out
bad = 0
for p in pages:
    path = p['path']; d = path.strip('/')
    st = BeautifulSoup(open(os.path.join(SITE, d, 'index.html') if d else os.path.join(SITE, 'index.html'), encoding='utf-8').read(), 'lxml')
    try: wp = BeautifulSoup(urllib.request.urlopen(BASE + path, timeout=60).read().decode('utf-8'), 'lxml')
    except Exception as e: print('FAIL', path, e); bad += 1; continue
    issues = []
    sm, wm = st.find('main'), wp.find('main')
    if not wm: issues.append('no <main>')
    else:
        if norm(sm.get_text(' ')) != norm(wm.get_text(' ')): issues.append('main text differs')
        for sel in ('img', 'svg', 'a[href]', 'h1', 'h2', 'h3', 'section', 'table', 'form', 'input', '.faq-item', '.feature-card'):
            a, b = len(sm.select(sel)), len(wm.select(sel))
            if a != b: issues.append('%s %d!=%d' % (sel, a, b))
    sig = lambda root: sorted((t.name, ' '.join(t.get('class', [])), tuple(sorted(k for k in t.attrs if k not in ('class', 'href', 'src')))) for t in root.find_all(True) if 'wp-block-post-content' not in t.get('class', []))
    if wm and sig(sm) != sig(wm):
        a_, b_ = sig(sm), sig(wm)
        issues.append('element/attribute signature differs (%d vs %d elements)' % (len(a_), len(b_)))
    for part in ('header', 'footer'):
        if norm(st.find(part).get_text(' ')) != norm(wp.find(part).get_text(' ')): issues.append(part + ' text differs')
    if targets(st, d, False) != targets(wp, d, True): issues.append('link targets differ')
    if (st.title.string or '') != (wp.title.string or ''): issues.append('title %r vs %r' % (st.title.string, wp.title.string))
    for m in ('description', 'keywords', 'robots'):
        a = st.find('meta', attrs={'name': m}); b = wp.find('meta', attrs={'name': m})
        if (a and a['content']) != (b and b['content']): issues.append('meta ' + m)
    if len(st.find_all('script', type='application/ld+json')) != len(wp.find_all('script', type='application/ld+json')): issues.append('ld+json count')
    if len(wp.select('link[rel=canonical]')) != 1: issues.append('canonical count %d' % len(wp.select('link[rel=canonical]')))
    if issues: bad += 1; print('DIFF', path, issues)
print('pages compared:', len(pages), '| pages with differences:', bad)
