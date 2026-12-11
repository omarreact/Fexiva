"""Parse the pandoc HTML export of greylabelforex.net.docx into a page model."""
import re, sys
from bs4 import BeautifulSoup

def inner(el):
    return ''.join(str(c) for c in el.contents).strip()

def clean_head(el, prefix):
    t = inner(el)
    return re.sub(r'^\s*%s:\s*' % prefix, '', t)

def load(path=None):
    import os
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'content', 'content.html')
    soup = BeautifulSoup(open(path, encoding='utf-8').read(), 'lxml')
    els = [e for e in soup.body.children if getattr(e, 'name', None)]
    pages, cur = [], None
    for e in els:
        txt = e.get_text(' ', strip=True)
        if e.name == 'p' and re.match(r'PAGE \d+ \|', txt):
            m = re.match(r'PAGE (\d+) \| (Main|Sub) \| (.*) \| (https?://\S+)$', txt)
            url = m.group(4)
            path_ = re.sub(r'^https?://[^/]+', '', url)
            cur = dict(num=int(m.group(1)), kind=m.group(2), name=m.group(3).strip(),
                       path=path_ or '/', keywords='', h1='', intro=[], sections=[])
            pages.append(cur)
            continue
        if cur is None:
            continue
        if e.name == 'p' and txt.startswith('Target keywords:'):
            cur['keywords'] = txt.split(':', 1)[1].strip()
        elif e.name == 'h1':
            cur['h1'] = clean_head(e, 'H1')
        elif e.name == 'h2':
            cur['sections'].append(dict(h2=clean_head(e, 'H2'), blocks=[]))
        elif e.name == 'h3':
            if not cur['sections']:
                cur['sections'].append(dict(h2='', blocks=[]))
            cur['sections'][-1]['blocks'].append(dict(t='h3', text=clean_head(e, 'H3'), body=[]))
        elif e.name in ('p', 'ul', 'ol', 'table'):
            item = dict(t=e.name, html=inner(e) if e.name in ('p',) else str(e))
            if e.name == 'p':
                item['text'] = txt
            if not cur['sections']:
                cur['intro'].append(item)
            else:
                blocks = cur['sections'][-1]['blocks']
                if blocks and blocks[-1]['t'] == 'h3':
                    blocks[-1]['body'].append(item)
                else:
                    blocks.append(item)
        else:
            print('unhandled', e.name, file=sys.stderr)
    return pages

if __name__ == '__main__':
    pages = load()
    print(len(pages), 'pages')
    for p in pages:
        if p['num'] in [int(x) for x in sys.argv[1:]]:
            print('\n##', p['num'], p['name'], p['path'], '|', p['h1'])
            print('intro', [i['t'] for i in p['intro']])
            for s in p['sections']:
                print(' -', s['h2'], [ (b['t'] if b['t']!='h3' else 'h3:'+b['text'][:40]) for b in s['blocks']][:8])
