#!/usr/bin/env python3
"""Generate the WordPress block theme from the built HTML site in site/.

    python tools/wp_theme.py              # theme folder + zip
    python tools/wp_theme.py --no-zip     # theme folder only

Run it after `python tools/build.py`. The theme is generated, never hand-edited, so a rebuild always matches the HTML.

How it works
  * Every element of every page becomes one block, `greylabel/el` (kinds: box, text, void, raw), so each
    heading, paragraph, link, button and image is its own selectable, editable block.
  * Header/footer are template parts. Per-page <head> data (title, meta, Open Graph, JSON-LD) is in inc/seo.json.
  * URLs in the markup are placeholders (@@HOME@@/, @@THEME@@) that become real URLs when the page renders.
"""
import json, os, posixpath, re, shutil, sys, zipfile
from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')
SRC = os.path.join(ROOT, 'tools', 'wp-theme-src')
SLUG = 'greylabelforex'
OUT = os.path.join(ROOT, 'wordpress-theme', SLUG)

INLINE = {'a', 'strong', 'b', 'em', 'i', 'br', 'span', 'code', 'small', 'sup', 'sub', 'mark', 'u'}
VOID = {'img', 'input', 'hr', 'br', 'source'}
RAW = {'svg', 'table', 'select', 'textarea'}
SKIP = {'script', 'style', 'noscript'}
SPECIAL_NS = {'http://www.w3.org/2000/svg'}

def enc(attrs):
    s = json.dumps(attrs, ensure_ascii=False, separators=(',', ':'))
    return (s.replace('--', '\\u002d\\u002d').replace('<', '\\u003c').replace('>', '\\u003e')
             .replace('&', '\\u0026').replace('\\"', '\\u0022'))

def fix_url(u, page_dir):
    if re.match(r'^(https?:|mailto:|tel:|#|data:|javascript:|//)', u) or not u:
        return u
    base, _, frag = u.partition('#')
    p = posixpath.normpath(posixpath.join(page_dir, base))
    last = p.rsplit('/', 1)[-1]
    if p.endswith('index.html') or (not p.startswith(('assets/', 'downloads/')) and '.' not in last.replace('..', '') or p == '.'):
        d = posixpath.dirname(p) if p.endswith('index.html') else p
        out = '@@HOME@@/' + ('' if d in ('', '.') else d + '/')
    elif p.startswith('assets/'):
        out = '@@THEME@@/' + p
    else:
        return u
    return out + ('#' + frag if frag else '')

def fix_srcset(v, page_dir):
    out = []
    for part in v.split(','):
        bits = part.strip().split()
        if bits:
            bits[0] = fix_url(bits[0], page_dir)
            out.append(' '.join(bits))
    return ', '.join(out)

def fix_html(s, page_dir):
    s = re.sub(r'(\b(?:srcset|imagesrcset)=")([^"]*)(")', lambda m: m.group(1) + fix_srcset(m.group(2), page_dir) + m.group(3), s)
    s = re.sub(r'(\bdata-bg=")([^"]*)(")', lambda m: m.group(1) + fix_url(m.group(2), page_dir) + m.group(3), s)
    return re.sub(r'(\b(?:href|src)=")([^"]*)(")', lambda m: m.group(1) + fix_url(m.group(2), page_dir) + m.group(3), s)

def attrs_of(el, page_dir):
    a = {}
    for k, v in el.attrs.items():
        if k == 'class': continue
        if isinstance(v, list): v = ' '.join(v)
        if k in ('href', 'src', 'action', 'data-bg'): v = fix_url(v, page_dir)
        elif k in ('srcset', 'imagesrcset'): v = fix_srcset(v, page_dir)
        a[k] = v
    return a

def block(tag, kind, el, page_dir, **extra):
    a = {'tag': tag}
    if kind != 'box': a['kind'] = kind
    cls = ' '.join(el.get('class', [])) if el is not None else ''
    if cls: a['cls'] = cls
    at = attrs_of(el, page_dir) if el is not None else {}
    if at and kind != 'raw': a['attrs'] = at
    a.update(extra)
    return a

def convert(el, page_dir):
    """Return block markup (str) for a Tag."""
    name = el.name
    if name in SKIP: return ''
    if name in RAW:
        return '<!-- wp:greylabel/el %s /-->' % enc({'tag': name, 'kind': 'raw', 'html': fix_html(str(el), page_dir)})
    if name in VOID:
        return '<!-- wp:greylabel/el %s /-->' % enc(block(name, 'void', el, page_dir))
    kids = [c for c in el.children if not (isinstance(c, NavigableString) and not c.strip()) and not (isinstance(c, str) and type(c).__name__ == 'Comment')]
    kids = [c for c in kids if type(c).__name__ != 'Comment']
    if not kids and name not in ('a', 'button', 'li', 'p', 'td', 'th') and not el.get_text(strip=True):
        # empty decorative element: keep as a raw snippet so the editor shows no empty text placeholder
        return '<!-- wp:greylabel/el %s /-->' % enc({'tag': name, 'kind': 'raw', 'html': fix_html(str(el), page_dir)})
    inline_only = all(isinstance(c, NavigableString) or (isinstance(c, Tag) and c.name in INLINE and _inline_ok(c)) for c in kids)
    if inline_only:
        inner = fix_html(el.decode_contents(), page_dir).strip()
        return '<!-- wp:greylabel/el %s /-->' % enc(block(name, 'text', el, page_dir, content=inner))
    inner = []
    for c in kids:
        if isinstance(c, NavigableString):
            t = str(c).strip()
            if t: inner.append('<!-- wp:greylabel/el %s /-->' % enc({'tag': 'span', 'kind': 'raw', 'html': t}))
        else:
            r = convert(c, page_dir)
            if r: inner.append(r)
    a = block(name, 'box', el, page_dir)
    return '<!-- wp:greylabel/el %s -->\n%s\n<!-- /wp:greylabel/el -->' % (enc(a), '\n'.join(inner))

def _inline_ok(tag):
    """An inline tag only counts as inline text if everything inside it is inline too."""
    for c in tag.descendants:
        if isinstance(c, Tag) and c.name not in INLINE: return False
    return True

def load(path):
    return BeautifulSoup(open(path, encoding='utf-8').read(), 'lxml')

README = '''=== GreyLabelForexNet ===
Contributors: greylabelforexnet
Requires at least: 6.4
Tested up to: 6.7
Requires PHP: 7.4
Stable tag: 1.1.0
License: GPLv2 or later
License URI: https://www.gnu.org/licenses/gpl-2.0.html

Dark fintech block theme for a forex technology provider. %d pages, every element an editable block.

== Description ==
GreyLabelForexNet is a full-site block theme. It ships the complete website: home page, services, platforms, CRM, liquidity, licensing,
pricing, quote and contact pages, FAQ, legal pages and sitemap. Everything is built from blocks, so headings, cards, buttons, images
and forms can be edited in the WordPress editor. Page titles, descriptions, canonical URLs and schema are added from the theme
(and switched off automatically when Yoast SEO, Rank Math or All in One SEO is active).

== Installation ==
1. Appearance > Themes > Add New > Upload Theme, choose the zip, Install Now, then Activate.
2. On activation the theme creates the %d pages at the same URLs as the HTML version, sets Home as the front page and
   switches permalinks to Post name. Pages that already exist are never overwritten.
3. Open Appearance > Theme Setup to see the status of every page, create missing ones or restore the originals.
4. With WP-CLI: `wp theme activate greylabelforex` then `wp greylabel setup` (add `--replace` to overwrite existing pages).

== Notes ==
* The quote and contact forms show a "not connected" notice. Replace the form block with your form plugin.
* Header and footer live in Appearance > Editor > Patterns > Template parts.
* Images are WebP stock photos from Pexels (free licence); see IMAGES.md in the HTML site package.

== Changelog ==
= 1.1.0 =
* Automatic setup on activation, status dashboard, WP-CLI command, full template set, SEO plugin detection.
= 1.0.0 =
* First release.
'''

def write_extras(n):
    """readme.txt and screenshot.png (theme preview in Appearance > Themes)"""
    from PIL import Image
    open(os.path.join(OUT, 'readme.txt'), 'w', encoding='utf-8').write(README % (n, n))
    og = Image.open(os.path.join(SITE, 'assets', 'brand', 'og-image.webp')).convert('RGB')
    w, h = 1200, 900
    bg = Image.new('RGB', (w, h), (3, 10, 6))
    og2 = og.resize((w, int(og.height * w / og.width)))
    bg.paste(og2, (0, (h - og2.height) // 2))
    bg.save(os.path.join(OUT, 'screenshot.png'), optimize=False)

def main():
    zipit = '--no-zip' not in sys.argv
    pages = json.load(open(os.path.join(ROOT, 'tools', 'pages.json')))
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'content', 'pages'))
    for item in ('style.css', 'theme.json', 'functions.php', 'blocks', 'inc', 'templates'):
        s = os.path.join(SRC, item); d = os.path.join(OUT, item)
        (shutil.copytree if os.path.isdir(s) else shutil.copy)(s, d)
    os.makedirs(os.path.join(OUT, 'parts'), exist_ok=True)
    # complete block-theme template set: every content type uses the same page frame as the index template
    for name in ('page', 'single', 'archive', 'search', 'home'):
        shutil.copy(os.path.join(OUT, 'templates', 'index.html'), os.path.join(OUT, 'templates', name + '.html'))
    shutil.copytree(os.path.join(SITE, 'assets'), os.path.join(OUT, 'assets'))

    # header / footer template parts from the home page
    home = load(os.path.join(SITE, 'index.html'))
    wrapper = home.find('div', class_='page-wrapper')
    skip = wrapper.find('a', class_='gl-skip')
    header = wrapper.find('header'); footer = wrapper.find('footer')
    open(os.path.join(OUT, 'parts', 'header.html'), 'w', encoding='utf-8').write(convert(skip, '') + '\n' + convert(header, ''))
    open(os.path.join(OUT, 'parts', 'footer.html'), 'w', encoding='utf-8').write(convert(footer, ''))

    # Webflow runtime pieces that live outside <main>: head rules + script tails (home and inner variants)
    def theme_urls(x): return re.sub(r'(?:\.\./)*assets/', '@@THEME@@/assets/', x)
    def tail_of(path):
        h = open(path, encoding='utf-8').read()
        t = h[h.rfind('</footer>') + len('</footer>'):h.rfind('</body>')]
        return theme_urls(re.sub(r'^\s*</div>', '', t))
    hh = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()
    head_bits = re.search(r'<style>.*?</style>', hh, re.S).group(0) + re.search(r'<script type="text/javascript">!function\(o,c\).*?</script>', hh, re.S).group(0)
    os.makedirs(os.path.join(OUT, 'inc'), exist_ok=True)
    open(os.path.join(OUT, 'inc', 'wf-head.html'), 'w', encoding='utf-8').write(head_bits)
    open(os.path.join(OUT, 'inc', 'wf-tail-home.html'), 'w', encoding='utf-8').write(tail_of(os.path.join(SITE, 'index.html')))
    open(os.path.join(OUT, 'inc', 'wf-tail-inner.html'), 'w', encoding='utf-8').write(tail_of(os.path.join(SITE, 'pricing', 'index.html')))

    seo, plist, nblocks = {}, [], 0
    for i, p in enumerate(pages):
        path = p['path']; d = path.strip('/')
        f = os.path.join(SITE, d, 'index.html') if d else os.path.join(SITE, 'index.html')
        soup = load(f)
        main_ = soup.find('main')
        for el in main_.select('[data-wp-strip]'): el.decompose()   # download buttons belong to the static site only
        parts = [x for x in (convert(c, d) for c in main_.children if isinstance(c, Tag)) if x]
        body = '\n\n'.join(parts)
        nblocks += body.count('<!-- wp:greylabel/el')
        fn = '%02d-%s.html' % (p['num'], (d.replace('/', '-') or 'home'))
        open(os.path.join(OUT, 'content', 'pages', fn), 'w', encoding='utf-8').write(body)
        parent = ('/' + '/'.join(d.split('/')[:-1]) + '/') if '/' in d else ''
        plist.append(dict(num=p['num'], path=path, title=p['name'], slug=(d.split('/')[-1] if d else 'home'), parent=parent, file=fn, order=p['num']))
        # SEO data from the built <head>
        h = soup.head
        g = lambda sel, attr: (h.select_one(sel) or {}).get(attr, '') if h.select_one(sel) else ''
        seo[path] = dict(title=h.title.string, description=g('meta[name=description]', 'content'), keywords=g('meta[name=keywords]', 'content'),
                         robots=g('meta[name=robots]', 'content') or 'index,follow',
                         ld=[json.loads(s.string) for s in h.find_all('script', type='application/ld+json')])
    write_extras(len(pages))
    json.dump(plist, open(os.path.join(OUT, 'content', 'pages.json'), 'w'), indent=1)
    json.dump(seo, open(os.path.join(OUT, 'inc', 'seo.json'), 'w'), ensure_ascii=False, indent=1)
    print('theme folder:', OUT, '| pages:', len(pages), '| blocks:', nblocks)
    if zipit:
        zp = os.path.join(ROOT, 'wordpress-theme', SLUG + '.zip')
        if os.path.exists(zp): os.remove(zp)
        with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
            for r, _, fs in os.walk(OUT):
                for fn in fs:
                    full = os.path.join(r, fn)
                    z.write(full, os.path.join(SLUG, os.path.relpath(full, OUT)))
        print('zip:', zp, round(os.path.getsize(zp) / 1e6, 1), 'MB')

if __name__ == '__main__':
    main()
