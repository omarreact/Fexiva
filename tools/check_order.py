"""Strict content audit: every page's headings appear in the docx order, every docx text item appears verbatim (no loose matching),
and every word of the source document text is present somewhere in the built site."""
import os, re, html as H, collections
from bs4 import BeautifulSoup
from content_model import load
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SITE = os.path.join(ROOT, 'site')
norm = lambda s: re.sub(r'\s+', ' ', H.unescape(s)).strip()
def fix(t): return re.sub(r' ([,.;:!?)])', r'\1', t).replace('( ', '(')
bad = 0; pages = load(); allwords = collections.Counter()
for p in pages:
    f = os.path.join(SITE, p['path'].strip('/'), 'index.html')
    soup = BeautifulSoup(open(f, encoding='utf-8').read(), 'html.parser')
    main = soup.find('main'); full = fix(norm(main.get_text(' ')))
    # 1. heading order
    want = ([] if p['path'] == '/' else [p['h1']]) + [s['h2'] for s in p['sections']]
    got = [norm(h.get_text(' ')) for h in main.find_all(['h1', 'h2'])]
    gi = 0; missing = []
    for w in want:
        w = norm(BeautifulSoup(w, 'html.parser').get_text(' '))
        while gi < len(got) and fix(got[gi]) != fix(w) and w not in fix(got[gi]): gi += 1
        if gi >= len(got): missing.append(w); gi = 0
        else: gi += 1
    if missing: bad += 1; print('ORDER', p['path'], missing[:3])
    # 2. strict verbatim items
    items = [i.get('text', '') for i in p['intro']]
    def walk(bl):
        for b in bl:
            items.append(b.get('text') or '')
            if b['t'] == 'h3': walk(b['body'])
    for s in p['sections']: items.append(s['h2']); walk(s['blocks'])
    for t in items:
        t = fix(norm(BeautifulSoup(t, 'html.parser').get_text(' ')))
        if len(t) > 2 and t not in full: bad += 1; print('TEXT', p['path'], t[:80])
    for w in re.findall(r"[A-Za-z0-9'$%/+-]+", full): allwords[w.lower()] += 1
# 3. source document words
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'content', 'content.html'), encoding='utf-8').read()
stext = BeautifulSoup(src, 'html.parser').get_text(' ')
sw = collections.Counter(w.lower() for w in re.findall(r"[A-Za-z0-9'$%/+-]+", stext))
gone = {w: c for w, c in sw.items() if allwords[w] == 0}
print('source words never on site:', len(gone), list(gone)[:40])
print('pages', len(pages), 'problems', bad)
