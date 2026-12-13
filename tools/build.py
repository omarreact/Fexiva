#!/usr/bin/env python3
"""Build the greylabelforex.net HTML site from the content docx, using the Fexiva Webflow export (raw export: Webflow CSS, runtime, GSAP, Lenis).

    python tools/build.py            # writes ./site/

Inputs : tools/content/content.html   (pandoc export of greylabelforex.net.docx: pandoc x.docx -t html --wrap=none -o content.html)
         the pristine Fexiva template (assets/, index.html hero)
Output : site/  - 58 pages at the URLs from the content file (dir/index.html, relative links, works from file://)
The site is generated, never hand-edited: change the content file or this script and rebuild.
Styling is Tailwind CSS v4: tailwind.py turns the stylesheets into utility classes on the elements (needs: pip install tinycss2; npm i tailwindcss @tailwindcss/cli).
"""
import html as H, json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sections_home as HX
import photomap, diagrams
from bs4 import BeautifulSoup
from content_model import load

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.environ.get('FEXIVA_TEMPLATE', os.path.join(ROOT, 'tools', 'template'))
OUT = os.path.join(ROOT, 'site')
BRAND = 'GreyLabelForexNet'
SHORT = 'GreyLabelForexNet'
DOMAIN = 'https://www.greylabelforex.net'

ICONS = [
    '<path d="M3 17l6-6 4 4 8-8"/><path d="M14 7h7v7"/>',
    '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>',
    '<path d="M12 3l8 4v5c0 5-3.5 8-8 9-4.5-1-8-4-8-9V7z"/><path d="M9 12l2 2 4-4"/>',
    '<circle cx="9" cy="8" r="3"/><circle cx="17" cy="10" r="2.5"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6M15 20c0-2.2 1.3-4 3.5-4.5"/>',
    '<path d="M4 7h16M4 12h16M4 17h10"/>',
    '<path d="M12 3v18M7 8c0-1.7 2.2-3 5-3s5 1.3 5 3-2.2 3-5 3-5 1.3-5 3 2.2 3 5 3 5-1.3 5-3"/>',
    '<path d="M4 20V10M10 20V4M16 20v-8M22 20H2"/>',
    '<path d="M12 8v4l3 2"/><circle cx="12" cy="12" r="9"/>',
]

NAV = [  # (label, path or None, [children paths])
    ('About', '/about-us/', ['/about-us/why-choose-us/', '/about-us/testimonials/']),
    ('Solutions', None, ['/forex-white-label/', '/forex-grey-label/', '/mt-admin-license/', '/forex-broker-turnkey/']),
    ('Technology', None, ['/forex-liquidity/', '/forex-crm/', '/trading-platforms/', '/tools-for-brokers/']),
    ('Launch', None, ['/forex-company-license/', '/branding-marketing/']),
    ('Pricing', '/pricing/', []),
    ('Blog', '/blog/', []),
    ('Contact', '/contact/', []),
]

# ---------------------------------------------------------------- helpers
def esc(s): return H.escape(s, quote=True)
def plain(s): return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', '', s))).strip()

def dir_of(path):          # '/about-us/' -> 'about-us', '/' -> ''
    return path.strip('/')

def depth(path): return len([x for x in dir_of(path).split('/') if x])

def href(frm, to):
    pre = '../' * depth(frm)
    d = dir_of(to)
    return pre + (d + '/' if d else '') or './'

ASSET_V = '20261214b'   # bump when content.css or content.js change: the host caches them for a day
def asset(frm, p): return '../' * depth(frm) + 'assets/' + p + ('?v=' + ASSET_V if p in ('css/content.css', 'js/content.js') else '')

def icon(i):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
            'stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">%s</svg>' % ICONS[i % len(ICONS)])

def _tpl(name): return open(os.path.join(TEMPLATE, name), encoding='utf-8').read()

def _chunks():
    """Pull the Webflow head extras and the script tails out of the pristine export pages."""
    pr = _tpl('pricing.html'); ix = _tpl('index.html')
    style = re.search(r'<style>.*?</style>', pr, re.S).group(0)
    k = pr.find('</style>') + len('</style>')
    head_tail = re.sub(r'<link href="assets/favicon/[^>]*>', '', pr[k:pr.find('</head>')])
    head_tail = re.sub(r'<link href="https://fonts\.g[^>]*>', '', head_tail)                       # Google Fonts preconnects
    head_tail = re.sub(r'<script src="assets/vendor/webfont/webfont\.js"[^>]*></script>', '', head_tail)
    head_tail = re.sub(r'<script type="text/javascript">WebFont\.load\(.*?</script>', '', head_tail, flags=re.S)
    tail = lambda h: re.sub(r'^\s*</div>', '', h[h.rfind('</footer>') + len('</footer>'):h.rfind('</body>')])   # page-wrapper is closed by build_page
    return style, head_tail, tail(pr), tail(ix)
WF_STYLE, WF_HEAD_TAIL, TAIL_INNER, TAIL_HOME = _chunks()

def prefix(chunk, frm):
    """Re-root assets/ references for a page at depth N."""
    return re.sub(r'((?:href|src)=")assets/', lambda m: m.group(1) + '../' * depth(frm) + 'assets/', chunk)

# ---------------------------------------------------------------- shared chrome
def preloads(path):
    """preload the two body fonts and the above-the-fold photo"""
    out = ''.join('<link rel="preload" href="%s" as="font" type="font/woff2" crossorigin/>' % asset(path, 'fonts/switzer-%s.woff2' % w) for w in ('regular', 'medium'))
    hero = 12955791 if path == '/' else (photomap.PAGES.get(path) or (None, None))[0]
    if hero: out += '<link rel="preload" href="%s" as="image" type="image/webp" fetchpriority="high" imagesrcset="%s 768w, %s 1000w" imagesizes="(max-width:991px) 92vw, 520px"/>' % (asset(path, 'images/photos/p%d-hero.webp' % hero), asset(path, 'images/photos/p%d-hero-sm.webp' % hero), asset(path, 'images/photos/p%d-hero.webp' % hero))
    return out

def head(page, pages_by_path, extra_ld=''):
    p = page
    title = plain(p['h1'])
    full = '%s | %s' % (title, SHORT)
    if len(full) > 78: full = title
    desc = ''
    for it in p['intro']:
        if it['t'] == 'p':
            desc = it['text']; break
    if len(desc) > 158:
        cut = desc[:158]
        desc = (cut.rsplit('. ', 1)[0] + '.') if '. ' in cut[80:] else cut.rsplit(' ', 1)[0] + '…'
    canon = DOMAIN + p['path']
    css = asset(p['path'], 'css/style.css'); css2 = asset(p['path'], 'css/content.css')
    ld = [{'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'url': canon, 'description': desc,
           'isPartOf': {'@type': 'WebSite', 'name': BRAND, 'url': DOMAIN + '/'}}]
    if p['path'] == '/':
        ld.append({'@context': 'https://schema.org', '@type': 'Organization', 'name': BRAND, 'url': DOMAIN + '/',
                   'logo': DOMAIN + '/assets/brand/icon-512.webp',
                   'description': 'Grey label and white label forex technology provider: MT4 and MT5, CRM, liquidity, payments and brokerage launch support.'})
    crumbs = breadcrumbs(p, pages_by_path)
    if len(crumbs) > 1:
        ld.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': c['name'], 'item': DOMAIN + c['path']} for i, c in enumerate(crumbs)]})
    robots = 'noindex' if p['path'] == '/sitemap/' else 'index,follow'
    s = ['<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"/>',
         '<title>%s</title>' % esc(full),
         '<meta content="%s" name="description"/>' % esc(desc),
         '<meta content="%s" name="keywords"/>' % esc(p['keywords']),
         '<meta content="%s" name="robots"/>' % robots,
         '<link href="%s" rel="canonical"/>' % canon,
         '<meta content="%s" property="og:title"/><meta content="%s" property="og:description"/>' % (esc(full), esc(desc)),
         '<meta content="website" property="og:type"/><meta content="%s" property="og:url"/><meta content="%s" property="og:site_name"/>' % (canon, esc(BRAND)),
         '<meta content="summary_large_image" name="twitter:card"/><meta content="%s" name="twitter:title"/><meta content="%s" name="twitter:description"/>' % (esc(full), esc(desc)),
         '<meta content="width=device-width, initial-scale=1" name="viewport"/>',
         preloads(p['path']),
         '<link href="%s" rel="stylesheet" type="text/css"/><link href="%s" rel="stylesheet" type="text/css"/>' % (css, css2),
         '<link href="%s" rel="icon" sizes="any"/><link href="%s" rel="icon" type="image/webp" sizes="192x192"/><link href="%s" rel="apple-touch-icon" sizes="192x192"/>' % (
             asset(p['path'], 'brand/favicon.ico'), asset(p['path'], 'brand/icon-192.webp'), asset(p['path'], 'brand/icon-192.webp')),
         '<meta content="#030a06" name="theme-color"/><meta content="%s/assets/brand/og-image.webp" property="og:image"/><meta content="%s/assets/brand/og-image.webp" name="twitter:image"/>' % (DOMAIN, DOMAIN),
         WF_STYLE, prefix(WF_HEAD_TAIL, p['path'])]
    for l in ld + extra_ld_list(extra_ld):
        s.append('<script type="application/ld+json">%s</script>' % json.dumps(l, ensure_ascii=False))
    s.append('</head>')
    return ''.join(s)

def extra_ld_list(x):
    return x if isinstance(x, list) else []

def breadcrumbs(p, by):
    out = [dict(name='Home', path='/')]
    parts = [x for x in dir_of(p['path']).split('/') if x]
    for i in range(1, len(parts)):
        pp = '/' + '/'.join(parts[:i]) + '/'
        if pp in by: out.append(dict(name=by[pp]['name'], path=pp))
    if p['path'] != '/': out.append(dict(name=p['name'], path=p['path']))
    return out

def brand_block(frm):
    return ('<a class="brand-logo-block w-nav-brand gl-brand" href="%s" aria-label="%s home">'
            '<img class="gl-brand-logo" src="%s" width="274" height="38" alt="%s"/></a>' % (href(frm, '/'), esc(BRAND), asset(frm, 'brand/logo.webp'), esc(BRAND)))

def header(frm, by):
    items = []
    for label, path, kids in NAV:
        if kids:
            sub = ''.join('<a class="gl-drop-link" href="%s">%s</a>' % (href(frm, k), esc(by[k]['name'])) for k in kids)
            if path: items.append('<div class="gl-dropdown"><a class="nav-link-item w-nav-link" href="%s">%s</a><button class="gl-drop-toggle" type="button" aria-label="%s menu" aria-expanded="false"></button><div class="gl-drop-menu">%s</div></div>' % (href(frm, path), label, label, sub))
            else: items.append('<div class="gl-dropdown"><span class="nav-link-item w-nav-link gl-drop-label" tabindex="0">%s</span><button class="gl-drop-toggle" type="button" aria-label="%s menu" aria-expanded="false"></button><div class="gl-drop-menu">%s</div></div>' % (label, label, sub))
        else:
            items.append('<a class="nav-link-item w-nav-link" href="%s">%s</a>' % (href(frm, path), label))
    quote = href(frm, '/get-quote/')
    return ('<header class="section_header"><div class="navbar w-nav" data-animation="over-right" data-collapse="medium" data-duration="400" role="banner">'
            '<div class="nav-inner-block"><div class="container-main w-container"><div class="nav-content-block">' + brand_block(frm) +
            '<nav class="nav-menu-content w-nav-menu" role="navigation" aria-label="Main"><div class="nav-link-block"><div class="nav-menu-top">' + brand_block(frm) +
            '<div class="menu-button-block"><div class="menu-close-button w-nav-button"><div class="menu-button-icon w-icon-nav-menu"></div></div></div></div>' +
            ''.join(items) +
            '<div class="general-button-block is-1"><a class="primary-button" href="%s">Get a quote</a></div></div></nav>' % quote +
            '<div class="nav-button-block"><div class="general-button-block is-2"><a class="primary-button" href="%s">Get a quote</a></div>' % quote +
            '<div class="menu-button-block"><div class="menu-open-button w-nav-button"><div class="menu-button-icon w-icon-nav-menu"></div></div></div></div>'
            '</div></div></div></div></header>')

def footer(frm, by):
    def col(title, paths):
        return '<div class="footer-link-column"><div class="footer-column-title">%s</div><div class="footer-link-list">%s</div></div>' % (
            title, ''.join('<a class="footer-link" href="%s">%s</a>' % (href(frm, q), esc(by[q]['name'])) for q in paths))
    cols = (col('Solutions', ['/forex-white-label/', '/forex-grey-label/', '/mt-admin-license/', '/forex-broker-turnkey/', '/pricing/']) +
            col('Technology', ['/forex-liquidity/', '/forex-crm/', '/trading-platforms/', '/tools-for-brokers/']) +
            col('Launch &amp; Grow', ['/forex-company-license/', '/branding-marketing/', '/about-us/', '/about-us/testimonials/', '/blog/']) +
            col('Help &amp; Legal', ['/faq/', '/contact/', '/get-quote/', '/privacy-policy/', '/terms-and-conditions/', '/risk-disclosure/', '/sitemap/']))
    return ('<footer class="section_footer"><div class="footer-glow"></div><div class="w-layout-blockcontainer container-main w-container"><div class="footer-main">'
            '<div class="footer-top"><div class="footer-link-columns gl-footer-cols">' + cols + '</div><div class="footer-divider"></div>'
            '<div class="footer-newsletter"><div class="footer-newsletter-title">Get new broker guides by email</div>'
            '<div class="footer-form"><form action="#" class="footer-form" data-name="Newsletter Form" data-static-form="" method="post" novalidate>'
            '<input aria-label="Email address" class="footer-input w-input" data-name="Email" maxlength="256" name="Email" placeholder="Enter your email address" required="" type="email"/>'
            '<input class="primary-button w-button" data-static-submit="" type="submit" value="Subscribe"/></form>'
            '</div></div></div>'
            '<div class="footer-bottom"><div class="gl-risk">Trading leveraged products such as forex and CFDs carries a high level of risk and may not be suitable for every investor. '
            'GreyLabelForexNet provides technology and services to brokers and does not itself offer trading accounts to the public. See the <a class="footer-inline-link" href="%s">Risk Disclosure</a>.</div>'
            '<div class="footer-brand-block"><a class="gl-footer-logo" href="%s" aria-label="GreyLabelForexNet home"><img src="%s" width="450" height="71" alt="GreyLabelForexNet" loading="lazy" decoding="async"/></a><div class="footer-copyright-bar"><div class="footer-copyright-text">© 2026 %s. All rights reserved.</div>'
            '<div class="footer-copyright-text"><a class="footer-inline-link" href="%s">Privacy</a> · <a class="footer-inline-link" href="%s">Terms</a> · <a class="footer-inline-link" href="%s">Sitemap</a></div></div></div></div>'
            '</div></div></footer>') % (href(frm, '/risk-disclosure/'), href(frm, '/'), asset(frm, 'brand/logo-full.webp'), esc(BRAND), href(frm, '/privacy-policy/'), href(frm, '/terms-and-conditions/'), href(frm, '/sitemap/'))

# ---------------------------------------------------------------- content renderers
def reveal(n): return 'reveal-anim-%d=""' % (1 + n % 5)

def prose_html(blocks):
    out = []
    for b in blocks:
        if b['t'] == 'p': out.append('<p class="text-size-regular">%s</p>' % b['html'])
        elif b['t'] in ('ul', 'ol'):
            out.append(re.sub(r'^<(ul|ol)[^>]*>', r'<\1 class="gl-list">', b['html'], count=1))
        elif b['t'] == 'table':
            t = re.sub(r'<colgroup>.*?</colgroup>', '', b['html'], flags=re.S)
            out.append('<div class="gl-table-wrap"><table class="gl-table">%s</table></div>' % re.sub(r'^<table[^>]*>|</table>$', '', t.strip()))
        elif b['t'] == 'h3':
            out.append('<h3 class="heading-style-5 gl-h3">%s</h3>' % b['text'])
            out.append(prose_html(b['body']))
    return ''.join(out)

def is_question(t): return plain(t).rstrip().endswith('?')

def classify(sec):
    h3s = [b for b in sec['blocks'] if b['t'] == 'h3']
    others = [b for b in sec['blocks'] if b['t'] != 'h3']
    if len(h3s) >= 2 and sum(is_question(b['text']) for b in h3s) >= max(2, len(h3s) // 2 + 1): return 'faq'
    if len(h3s) >= 2:
        short = all(all(x['t'] == 'p' for x in b['body']) and sum(len(x['text']) for x in b['body']) <= 360 for b in h3s)
        if short: return 'cards'
    return 'prose'

def section_head(h2, n, center=False):
    if not h2: return ''
    return ('<div class="section-header%s"><div class="section-eyebrow" %s><div class="section-eyebrow-dot"></div><div class="section-eyebrow-text">%s</div></div>'
            '<h2 class="heading-style-2" section-title="">%s</h2></div>') % (' is-center' if center else '', reveal(0), HX.svg(HX.pick(re.sub(r'<[^>]+>', '', h2), n + 3)), h2)


MARQUEE = ['MT4', 'MT5', 'Admin license', 'Fx CRM', 'TradeRoom', 'IB portal', 'KYC', 'Payments', 'Liquidity bridge', 'A-book and B-book', 'Prime of prime', 'Company licence', 'Brand identity', 'Website design']

def ph(frm, pid, kind): return asset(frm, 'images/photos/p%d-%s.webp' % (pid, kind))

class Vis:
    """hands out photos and diagrams for the side column of a page's sections"""
    def __init__(self, path):
        self.path = path; self.n = 0; self.uid = 0
        hero = (photomap.PAGES.get(path) or (None, None))[0]
        pool = photomap.prefix_get(photomap.POOLS, path, [])
        self.photos = [x for x in pool if x != hero] or [x for x in pool]
        # rotate by a per-page offset so sibling pages differ
        off = (sum(ord(c) for c in path)) % max(1, len(self.photos)) if self.photos else 0
        self.photos = self.photos[off:] + self.photos[:off]
        self.dias = photomap.prefix_get(photomap.DIAGRAMS, path, [])
        self.pi = 0; self.di = 0
    def next(self):
        """-> (html, side) for the next section, or (None, None)"""
        if not self.photos and not self.dias: return None, None
        use_dia = self.dias and (self.n % 2 == 1 or not self.photos)
        side = ['l', 'r', 'r', 'l'][self.n % 4]
        self.n += 1; self.uid += 1
        if use_dia:
            kind = self.dias[self.di % len(self.dias)]; self.di += 1
            return '<figure class="gl-vis gl-vis-dia" aria-hidden="false">%s</figure>' % diagrams.make(kind, 'u%d' % self.uid), side
        pid = self.photos[self.pi % len(self.photos)]; self.pi += 1
        return ('<figure class="gl-vis gl-vis-photo"><img src="%s" srcset="%s 400w, %s 640w" sizes="(max-width:991px) 92vw, 440px" width="640" height="800" alt="%s" loading="lazy" decoding="async"/>'
                '<span class="gl-badge"><img src="%s" width="20" height="22" alt="" loading="lazy"/>GreyLabelForexNet</span></figure>') % (
                    ph(self.path, pid, 'side'), ph(self.path, pid, 'side-sm'), ph(self.path, pid, 'side'), esc(photomap.ALT[pid]), asset(self.path, 'brand/logo-mark.webp')), side
    def bg(self):
        if not self.photos: return None
        pid = self.photos[(self.pi + 1) % len(self.photos)]; self.pi += 1
        return pid

def marquee():
    items = ''.join('<span>%s</span>' % esc(t) for t in MARQUEE)
    return '<div class="gl-marquee" aria-hidden="true"><div class="gl-marquee-track">%s%s</div></div>' % (items, items)

def chips(path):
    cs = photomap.prefix_get(photomap.CHIPS, path, [])
    return ''.join('<span class="gl-hchip c%d">%s</span>' % (i + 1, esc(c)) for i, c in enumerate(cs[:3]))

def home_section(sec, bg, vis, bgpid, frm):
    """the home page gives every section its own layout (see sections_home.py); None means use the normal layout"""
    h2 = sec['h2']
    photo = (re.findall(r'src="([^"]+)"', vis or '') or [None])[0]
    bgsrc = ph(frm, bgpid, 'bg') if bgpid else None
    h3s = [b for b in sec['blocks'] if b['t'] == 'h3']
    items = [(b['text'], ' '.join(x['html'] for x in b['body'])) for b in h3s]
    paras = [b['html'] for b in sec['blocks'] if b['t'] == 'p' and 'html' in b]
    by_title = {
        'What You Get on Day One': lambda: HX.bento(h2, items, photo, bg),
        'Choose the Level of Control You Need': lambda: HX.ladder(h2, items, ' '.join(paras), bg),
        'How You Launch Forex Brokerage in 2 Days': lambda: HX.banner(h2, paras, bgsrc, bg),
        'A Forex Technology Provider That Thinks Like a Broker': lambda: HX.rows(h2, paras, items, photo, bg),
        'Who Already Works With Us': lambda: HX.chips(h2, paras, bgsrc, bg),
        'A Realistic First Month': lambda: HX.timeline(h2, paras, ['Week 1', 'Week 2', 'Weeks 3 and 4', 'End of month'], bg),
        'Built to Be Left Alone': lambda: HX.panels(h2, paras, ['We handle', 'You handle'], bg),
    }
    fn = by_title.get(h2)
    return fn() if fn else None

def render_section(sec, idx, bg, vis=None, vside='l', bgpid=None, frm='/'):
    if frm == '/':
        special = home_section(sec, bg, vis, bgpid, frm)
        if special: return special
    kind = classify(sec)
    h3s = [b for b in sec['blocks'] if b['t'] == 'h3']
    lead = [b for b in sec['blocks'] if b['t'] != 'h3' and sec['blocks'].index(b) < (sec['blocks'].index(h3s[0]) if h3s else 0)]
    rest = [b for b in sec['blocks'] if b not in lead and b['t'] != 'h3']
    cls = 'gl-sec ' + ('gl-bg-a' if bg == 0 else 'gl-bg-b')
    short = kind == 'prose' and sum(len(x.get('text', '')) for x in sec['blocks']) < 520 and all(x['t'] == 'p' for x in sec['blocks'])
    if short: cls += ' gl-short'
    sty = ''
    if short and bgpid:
        cls += ' gl-photo-bg'; sty = ' data-bg="%s"' % ph(frm, bgpid, 'bg'); vis = None
    split = ('<div class="gl-split is-%s">%%s<div class="gl-split-main">%%s</div></div>' % vside) if vis else None
    if kind == 'cards':
        cards = ''.join(
            '<div class="feature-card" %s><div class="feature-card-icon">%s</div><div class="feature-card-text"><h3 class="feature-card-title">%s</h3>'
            '<p class="feature-card-desc">%s</p></div><div class="feature-card-overlay"></div></div>' % (
                reveal(i), icon(idx + i), b['text'], ' '.join(x['html'] for x in b['body'])) for i, b in enumerate(h3s))
        cols = {2: 'is-2', 4: 'is-4'}.get(len(h3s), '')
        trailing = prose_html(rest)
        grid = '<div class="feature-card-grid gl-card-grid %s">%s</div>' % ('is-split' if vis else cols, cards)
        head = section_head(sec['h2'], idx + 1, not vis) + (('<div class="gl-lead">%s</div>' % prose_html(lead)) if lead else '')
        after = ('<div class="gl-after">%s</div>' % trailing) if trailing else ''
        if vis: return '<section class="%s"%s><div class="w-layout-blockcontainer container-main w-container">%s</div></section>' % (cls, sty, split % (vis, head + grid + after))
        return '<section class="%s"%s><div class="w-layout-blockcontainer container-main w-container">%s%s</div></section>' % (cls, sty, head, grid + after)
    if kind == 'faq':
        items = ''.join(
            '<div class="faq-item" data-wf-variant-state="base" %s><div class="faq-content"><div class="faq-question">%s</div><div class="faq-answer"><div class="faq-answer-text">%s</div></div></div>'
            '<div class="faq-icon"><div class="faq-plus"><div class="faq-plus-bar"></div><div class="faq-plus-bar is-vertical"></div></div></div></div>' % (
                reveal(i), b['text'], ''.join('<p>%s</p>' % x['html'] if x['t'] == 'p' else x.get('html', '') for x in b['body'])) for i, b in enumerate(h3s))
        head = section_head(sec['h2'], idx + 1) + (('<div class="gl-lead">%s</div>' % prose_html(lead)) if lead else '')
        body = '<div class="faq-list gl-faq-list">%s</div>%s' % (items, ('<div class="gl-after">%s</div>' % prose_html(rest)) if rest else '')
        inner = split % (vis, head + body) if vis else head + body
        return '<section class="%s gl-faq"%s><div class="w-layout-blockcontainer container-main w-container">%s</div></section>' % (cls, sty, inner)
    # prose (two columns: heading left, body right)
    body = prose_html(sec['blocks'])
    if vis:
        return ('<section class="%s"%s><div class="w-layout-blockcontainer container-main w-container">%s</div></section>' % (
            cls, sty, split % (vis, section_head(sec['h2'], idx + 1) + '<div class="gl-prose-body" %s>%s</div>' % (reveal(1), body))))
    return ('<section class="%s"%s><div class="w-layout-blockcontainer container-main w-container"><div class="gl-prose-grid">'
            '<div class="gl-prose-head">%s</div><div class="gl-prose-body" %s>%s</div></div></div></section>' % (
                cls, sty, section_head(sec['h2'], idx + 1), reveal(1), body))

def cta(frm, title, text, label='Get a free quote', to='/get-quote/', alt=True, pid=None):
    pic = ('<div class="gl-cta-photo" data-bg="%s"></div>' % ph(frm, pid, 'bg')) if pid else ''
    return ('<section class="section_cta"><div class="section-gap bottom-gap"><div class="w-layout-blockcontainer container-main w-container"><div class="cta-card gl-cta-card">' + pic + '<div class="cta-content">'
            '<div class="cta-text-block"><div class="cta-ttitle-block"><h2 class="heading-style-2" section-title="">%s</h2></div>'
            '<div class="cta-summary-block"><p class="text-size-regular text-color-white" reveal-anim-2="">%s</p></div></div>'
            '<div class="cta-button-block gl-cta-buttons" reveal-anim-2=""><a class="primary-button" href="%s">%s</a>%s</div></div></div></div></div></section>') % (
        title, text, href(frm, to), label,
        ('<a class="secondary-button" href="%s">Talk to our team</a>' % href(frm, '/contact/')) if alt else '')

def thumb(frm, q):
    hid = (photomap.PAGES.get(q) or (None, None))[0]
    if not hid: return ''
    return '<div class="gl-link-thumb"><img src="%s" width="480" height="292" alt="" loading="lazy" decoding="async"/></div>' % ph(frm, hid, 'card')

def link_cards(frm, title, eyebrow, paths, by, desc_of):
    cards = ''.join(
        '<a class="feature-card gl-link-card" href="%s" %s>%s<div class="feature-card-icon">%s</div><div class="feature-card-text"><h3 class="feature-card-title">%s</h3>'
        '<p class="feature-card-desc">%s</p></div><div class="feature-card-overlay"></div></a>' % (
            href(frm, q), reveal(i), thumb(frm, q), icon(i + 2), esc(by[q]['name']), esc(desc_of(by[q]))) for i, q in enumerate(paths))
    return ('<section class="gl-sec gl-bg-b gl-related"><div class="w-layout-blockcontainer container-main w-container"><div class="section-header is-center">'
            '<div class="section-eyebrow" reveal-anim-1=""><div class="section-eyebrow-dot"></div><div class="section-eyebrow-text">%s</div></div>'
            '<h2 class="heading-style-2" section-title="">%s</h2></div><div class="feature-card-grid gl-card-grid">%s</div></div></section>') % (eyebrow, title, cards)

def services_index(frm, title, eyebrow, paths, by, desc_of):
    """home page services: photo cards, the first one wide"""
    first = next((photomap.PAGES.get(q)[0] for q in paths if photomap.PAGES.get(q) and photomap.PAGES.get(q)[0]), None)
    arrow = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17 17 7M9 7h8v8"/></svg>')
    cards = []
    for i, q in enumerate(paths):
        hid = (photomap.PAGES.get(q) or (None, None))[0] or first
        wide = i == 0
        cards.append('<li%s><a class="gl-svc-card" href="%s"><img class="gl-svc-photo" src="%s" width="%d" height="%d" alt="" %sdecoding="async"/>'
                     '<span class="gl-svc-top"><span class="gl-svc-ic">%s</span><span class="gl-svc-go" aria-hidden="true">%s</span></span>'
                     '<span class="gl-svc-txt"><strong>%s</strong><span>%s</span></span></a></li>'
                     % (' class="is-feature"' if wide else '', href(frm, q), ph(frm, hid, 'bg' if wide else 'side'), 1440 if wide else 640, 504 if wide else 800,
                        '' if wide else 'loading="lazy" ', icon(i + 2), arrow, esc(by[q]['name']), esc(desc_of(by[q]))))
    return ('<section class="gl-sec gl-bg-b gl-related gl-svc"><div class="w-layout-blockcontainer container-main w-container">'
            '<div class="gl-svc-head"><div class="section-eyebrow" reveal-anim-1=""><div class="section-eyebrow-dot"></div><div class="section-eyebrow-text">%s</div></div>'
            '<h2 class="heading-style-2" section-title="">%s</h2></div><ul class="gl-svc-grid">%s</ul></div></section>') % (eyebrow, title, ''.join(cards))

def short_desc(p):
    for it in p['intro']:
        if it['t'] == 'p':
            t = it['text']
            if len(t) > 150: t = t[:150].rsplit(' ', 1)[0] + '…'
            return t
    return ''

def form_html(kind):
    interest = ['Grey label', 'White label', 'MT4 / MT5 admin license', 'Turnkey brokerage', 'Liquidity', 'CRM and TradeRoom', 'Other']
    title = 'Request your quote' if kind == 'quote' else 'Send us a message'
    return ('<section class="gl-sec gl-bg-b gl-formsec"><div class="w-layout-blockcontainer container-main w-container"><div class="gl-form-card" reveal-anim-2="">'
            '<h2 class="heading-style-3">%s</h2><p class="text-size-regular">Tell us your markets, timeline and budget. We reply within one working day.</p>'
            '<form class="gl-form" action="#" data-name="%s" data-static-form="" method="post" novalidate>'
            '<div class="gl-form-row"><label>Full name<input name="Name" required type="text" autocomplete="name"/></label>'
            '<label>Email<input name="Email" required type="email" autocomplete="email"/></label></div>'
            '<div class="gl-form-row"><label>Phone or messaging app<input name="Phone" type="text" autocomplete="tel"/></label>'
            '<label>Company or brand<input name="Company" type="text" autocomplete="organization"/></label></div>'
            '<label>Interested in<select name="Interest">%s</select></label>'
            '<label>Target markets and timeline<textarea name="Message" rows="5"></textarea></label>'
            '<div class="gl-form-actions"><input class="primary-button w-button" type="submit" value="%s"/></div>'
            '</form></div></div></section>') % (
        title, kind, ''.join('<option>%s</option>' % o for o in interest), 'Send request' if kind == 'quote' else 'Send message')

SM_ALIAS = {'back office and admin panel': '/forex-crm/back-office/', 'kyc and compliance module': '/forex-crm/kyc/', 'trading platforms': '/trading-platforms/',
            'fx company and license': '/forex-company-license/', 'bank and merchant account support': '/forex-company-license/bank-merchant-account/',
            'branding and marketing': '/branding-marketing/', 'logo and brand identity': '/branding-marketing/brand-identity/',
            'forex seo and marketing': '/branding-marketing/forex-marketing/', 'ib and affiliate marketing': '/branding-marketing/ib-marketing/',
            'reports and analytics': '/tools-for-brokers/reports/', 'blogs and news': '/blog/', 'terms and conditions': '/terms-and-conditions/', 'sitemap': '/sitemap/',
            'home': '/'}

def sitemap_tree(frm, pages, by, secs):
    """the writer's own groups and link labels, each linked to its page, as indexed technical cards"""
    nm = lambda t: re.sub(r'[^a-z0-9]+', ' ', t.lower()).strip()
    inv = {nm(q['name']): q['path'] for q in pages}
    out = []; k = 0
    for sec in secs:
        if not (sec['blocks'] and sec['blocks'][0]['t'] == 'ul'): continue
        k += 1; lis = []
        for li in BeautifulSoup(sec['blocks'][0]['html'], 'html.parser').find_all('li'):
            label = ' '.join(li.get_text(' ').split()); path = SM_ALIAS.get(nm(label)) or inv.get(nm(label))
            if not path: raise SystemExit('sitemap label without page: %r' % label)
            lis.append('<li><a href="%s"><span class="gl-sm-label">%s</span><code>%s</code></a></li>' % (href(frm, path), esc(label), esc(path)))
        out.append('<div class="gl-sm-col" %s><div class="gl-sm-head"><span class="gl-sm-idx">%02d</span><span class="gl-sm-count">%d pages</span></div>'
                   '<h2 class="heading-style-5 gl-h3">%s</h2><ul class="gl-list gl-sm-list">%s</ul></div>' % (reveal(k % 4 + 1), k, len(lis), esc(sec['h2']), ''.join(lis)))
    tools = ('<div class="gl-sm-tools"><label class="gl-sm-search"><span class="gl-sm-prompt" aria-hidden="true">&gt;_</span>'
             '<input type="search" placeholder="Filter pages, e.g. kyc, mt5, pricing" aria-label="Filter pages" data-sm-filter autocomplete="off"/></label>'
             '<span class="gl-sm-status" data-sm-status role="status" aria-live="polite"></span></div>')
    return ('<section class="gl-sec gl-bg-a gl-sm-sec"><div class="w-layout-blockcontainer container-main w-container">%s<div class="gl-sm-grid">%s</div>'
            '<p class="gl-sm-empty" data-sm-empty hidden>No page matches that filter.</p></div></section>') % (tools, ''.join(out))

def hero_sitemap(p, by, pages):
    crumbs = breadcrumbs(p, by)
    bc = ''.join(('<a href="%s">%s</a><span>/</span>' % (href(p['path'], c['path']), esc(c['name']))) for c in crumbs[:-1])
    lede = next((i['text'] for i in p['intro'] if i['t'] == 'p'), '')
    groups = sum(1 for s in p['sections'] if s['blocks'] and s['blocks'][0]['t'] == 'ul')
    dl = ('<div class="gl-dl" data-wp-strip>'
          '<a class="gl-dl-btn is-primary" href="%s" download><span class="gl-dl-ico" aria-hidden="true">'
          '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 3v12m0 0l-4.5-4.5M12 15l4.5-4.5M4 20h16"/></svg></span>'
          '<span class="gl-dl-txt"><b>Download WordPress theme</b><small>.zip &middot; @@SZ_THEME@@ &middot; %d pages included</small></span></a>'
          '<a class="gl-dl-btn" href="%s" download><span class="gl-dl-ico" aria-hidden="true">'
          '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 3v12m0 0l-4.5-4.5M12 15l4.5-4.5M4 20h16"/></svg></span>'
          '<span class="gl-dl-txt"><b>Download HTML website</b><small>.zip &middot; @@SZ_HTML@@ &middot; upload to any host</small></span></a></div>'
          '<p class="gl-dl-note" data-wp-strip><code>$ unzip</code> the HTML site, or upload the theme in Appearance &rsaquo; Themes &rsaquo; Add New.</p>') % (
              asset(p['path'], '../downloads/greylabelforexnet-wordpress-theme.zip').replace('assets/../', ''), len(pages),
              asset(p['path'], '../downloads/greylabelforexnet-html-website.zip').replace('assets/../', ''))
    return ('<section class="section_utility-hero gl-sm-hero"><div class="hero-glow"></div><div class="gl-sm-gridbg" aria-hidden="true"></div>'
            '<div class="w-layout-blockcontainer container-main w-container"><div class="gl-hero-grid has-photo"><div class="gl-hero-inner">'
            '<nav class="gl-crumbs" aria-label="Breadcrumb">%s<span aria-current="page">%s</span></nav>'
            '<span class="gl-hh-eyebrow gl-sm-eyebrow"><i></i>site.index &middot; v1</span>'
            '<h1 class="heading-style-1 is-page-hero">%s</h1><p class="text-size-large text-color-white is-hero-text">%s</p>%s'
            '<ul class="gl-sm-stats"><li><b>%d</b><span>pages</span></li><li><b>%d</b><span>sections</span></li><li><b>2</b><span>download formats</span></li></ul>'
            '</div><figure class="gl-hero-photo gl-sm-diagram">%s</figure></div></div></section>') % (
                bc, esc(p['name']), p['h1'], esc(lede), dl, len(pages), groups, diagrams.make('sitemap', 'smh').replace('<svg ', '<svg aria-hidden="true" ', 1))

# ---------------------------------------------------------------- hero
def first_sentences(t, cap=190):
    """short banner line: the opening sentence(s) of the writer's paragraph; the full text sits in the Overview section below"""
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z])', t.strip())
    out = parts[0]
    if len(out) < 70 and len(parts) > 1: out += ' ' + parts[1]
    if len(out) > cap:
        cut = out[:cap].rsplit(' ', 1)[0].rstrip(',;:')
        out = cut + '\u2026'
    return out

def hero_page(p, by):
    crumbs = breadcrumbs(p, by)
    bc = ''.join(('<a href="%s">%s</a><span>/</span>' % (href(p['path'], c['path']), esc(c['name']))) for c in crumbs[:-1])
    lede = ''
    for it in p['intro']:
        if it['t'] == 'p': lede = esc(first_sentences(it['text'])); break
    hero_id = (photomap.PAGES.get(path_of(p)) or (None, None))[0]
    photo = ''
    if hero_id:
        photo = ('<figure class="gl-hero-photo"><img src="%s" width="1000" height="750" alt="%s" fetchpriority="high" decoding="async"/></figure>'
                 % (asset(p['path'], 'images/photos/p%d-hero.webp' % hero_id), esc(photomap.ALT[hero_id])))
    return ('<section class="section_utility-hero"><div class="hero-glow"></div><div class="w-layout-blockcontainer container-main w-container"><div class="gl-hero-grid%s"><div class="gl-hero-inner">'
            '<nav class="gl-crumbs" aria-label="Breadcrumb" page-load-1="">%s<span aria-current="page">%s</span></nav>'
            '<h1 class="heading-style-1 is-page-hero" hero-title="">%s</h1><p class="text-size-large text-color-white is-hero-text" page-load-2="">%s</p>'
            '<div class="gl-hero-buttons" page-load-3=""><a class="primary-button" href="%s">Get a free quote</a><a class="secondary-button" href="%s">Talk to our team</a></div>'
            '</div>%s</div></div></section>') % (' has-photo' if photo else '', bc, esc(p['name']), p['h1'], lede, href(p['path'], '/get-quote/'), href(p['path'], '/contact/'), photo)

def path_of(p): return p['path']

def short_lede(t):
    """one short sentence for the banner, taken from the writer's paragraph; the full paragraph sits in the section below"""
    m = re.search(r'You get (.*?), so your brokerage', t)
    return ('Get ' + m.group(1) + '.') if m else t.split('. ')[0] + '.'

def hero_home(p):
    lede = next((i['text'] for i in p['intro'] if i['t'] == 'p'), '')
    path = p['path']
    pts = '0,58 14,50 28,54 42,38 56,44 70,26 84,32 100,10'
    return (
        '<section class="gl-home-hero"><div class="gl-hh-bg" aria-hidden="true"><span class="gl-hh-orb o1"></span><span class="gl-hh-orb o2"></span><span class="gl-hh-grid-bg"></span></div>'
        '<div class="w-layout-blockcontainer container-main w-container"><div class="gl-hh-grid">'
        '<div class="gl-hh-copy"><span class="gl-hh-eyebrow"><i></i>Grey label &middot; White label &middot; Turnkey</span>'
        '<h1 class="heading-style-1 gl-hh-title">Grey Label Forex Solution <span class="gl-hh-grad">for Brokers</span></h1>'
        '<p class="gl-hh-lede">%s</p>'
        '<div class="gl-hh-cta"><a href="%s" class="primary-button">Get a free quote</a><a href="%s" class="gl-hh-link">See how launch works <span aria-hidden="true">&rarr;</span></a></div>'
        '<ul class="gl-hh-stats"><li><b>2 days</b><span>Typical launch</span></li><li><b>MT4 + MT5</b><span>Branded platforms</span></li><li><b>A-book + B-book</b><span>Liquidity routing</span></li></ul></div>'
        '<div class="gl-hh-visual"><span class="gl-hh-ring" aria-hidden="true"></span>'
        '<figure class="gl-hh-photo"><img src="%s" srcset="%s 768w, %s 1000w" sizes="(max-width:991px) 92vw, 520px" width="1000" height="750" alt="%s" fetchpriority="high" decoding="async"/></figure>'
        '<div class="gl-hh-card c-market"><div class="gl-hh-row"><span>EUR / USD</span><em>Live</em></div><strong>1.0842</strong>'
        '<svg viewBox="0 0 100 64" preserveAspectRatio="none" aria-hidden="true"><polyline class="gl-hh-spark" points="%s"/></svg><small>Illustrative</small></div>'
        '<div class="gl-hh-card c-launch"><span>Typical launch time</span><strong>2 days</strong><div class="gl-hh-bar"><i></i></div></div>'
        '<div class="gl-hh-card c-chips"><span>MT4</span><span>MT5</span><span>CRM</span><span>Liquidity</span></div>'
        '</div></div></div></section>') % (
            esc(short_lede(lede)), href(path, '/get-quote/'), href(path, '/forex-broker-turnkey/how-it-works/'),
            asset(path, 'images/photos/p12955791-hero.webp'), asset(path, 'images/photos/p12955791-hero-sm.webp'), asset(path, 'images/photos/p12955791-hero.webp'), esc(photomap.ALT[12955791]), pts)

# ---------------------------------------------------------------- page assembly
def build_page(p, pages, by):
    path = p['path']
    parts = []
    parts.append(hero_home(p) if (path == '/' and not p.get('nf')) else (hero_sitemap(p, by, pages) if path == '/sitemap/' else hero_page(p, by)))
    extra = []
    if path in ('/get-quote/', '/contact/'):
        parts.append(form_html('quote' if path == '/get-quote/' else 'contact'))
    secs = list(p['sections'])
    # leftover intro paragraphs
    intro_rest = [i for i in p['intro'] if i['t'] == 'p'][1:]
    if intro_rest or path == '/':
        pass
    final_cta = None
    legal = path in ('/privacy-policy/', '/terms-and-conditions/', '/risk-disclosure/', '/sitemap/')
    if secs and not legal:
        last = secs[-1]
        if all(b['t'] == 'p' for b in last['blocks']) and len(last['blocks']) <= 3 and last['blocks']:
            final_cta = secs.pop()
    if path == '/' and not p.get('nf'):
        full = next((i['text'] for i in p['intro'] if i['t'] == 'p'), '')
        if full: parts.append('<section class="gl-sec gl-bg-a gl-intro gl-overview"><div class="w-layout-blockcontainer container-main w-container"><div class="gl-overview-grid"><span class="gl-overview-tag">Overview</span><div class="gl-intro-body"><p>%s</p></div></div></div></section>' % esc(full))
    if path != '/' and any(i['t'] == 'p' and len(i['text']) > 190 for i in p['intro']) and not p.get('nf'):
        parts.append('<section class="gl-sec gl-bg-a gl-intro gl-overview"><div class="w-layout-blockcontainer container-main w-container"><div class="gl-overview-grid"><span class="gl-overview-tag">Overview</span><div class="gl-intro-body">%s</div></div></div></section>' % prose_html(p['intro']))
    elif intro_rest and path != '/':
        parts.append('<section class="gl-sec gl-bg-a gl-intro"><div class="w-layout-blockcontainer container-main w-container"><div class="gl-intro-body">%s</div></div></section>' % prose_html(intro_rest))
    faq_ld = []
    n = 0
    vis = Vis(path)
    for i, sec in enumerate(secs):
        if path == '/sitemap/' and any(b['t'] == 'ul' for b in sec['blocks']):
            continue
        if path == '/sitemap/' and not any(b['t'] == 'ul' for b in sec['blocks']) and sec['h2'].startswith("Can't"):
            parts.append(sitemap_tree(path, pages, by, p['sections']))
        kind = classify(sec)
        vtml = vside = bgpid = None
        if not p.get('nf') and not legal and path not in ('/sitemap/', '/get-quote/', '/contact/'):
            short = kind == 'prose' and sum(len(x.get('text', '')) for x in sec['blocks']) < 520 and all(x['t'] == 'p' for x in sec['blocks'])
            if short:
                if n % 3 == 2: bgpid = vis.bg()
            elif n % 2 == 0 or kind != 'cards' or True:
                vtml, vside = vis.next()
        parts.append(render_section(sec, n, n % 2, vtml, vside or 'l', bgpid, path))
        n += 1
        if n in (2, 5) and path == '/' : parts.append(marquee())
        elif n == 2 and p['kind'] == 'Main' and path != '/': parts.append(marquee())
        if classify(sec) == 'faq':
            for b in [x for x in sec['blocks'] if x['t'] == 'h3']:
                faq_ld.append({'@type': 'Question', 'name': plain(b['text']),
                               'acceptedAnswer': {'@type': 'Answer', 'text': ' '.join(x.get('text', plain(x.get('html', ''))) for x in b['body'])}})
    # related pages
    if path == '/':
        mains = [q['path'] for q in pages if q['kind'] == 'Main' and q['path'] not in ('/', '/blog/', '/faq/', '/contact/', '/get-quote/', '/pricing/', '/sitemap/', '/privacy-policy/', '/terms-and-conditions/', '/risk-disclosure/')]
        parts.append(services_index(path, 'Explore every part of your brokerage', 'Services', mains, by, short_desc))
    elif p['kind'] == 'Main':
        kids = [q['path'] for q in pages if q['kind'] == 'Sub' and q['path'].startswith(path) and q['path'] != path]
        if kids: parts.append(link_cards(path, 'More in %s' % esc(p['name']), 'Explore', kids, by, short_desc))
    else:
        top = '/' + dir_of(path).split('/')[0] + '/'
        sibs = [q['path'] for q in pages if q['path'].startswith(top) and q['path'] != path and q['kind'] == 'Sub']
        if top in by: sibs = [top] + sibs
        if sibs: parts.append(link_cards(path, 'Keep exploring', 'Related pages', sibs[:6], by, short_desc))
    if not legal:
        if final_cta:
            parts.append(cta(path, final_cta['h2'], ' '.join(b['html'] for b in final_cta['blocks']), pid=vis.bg()))
        else:
            parts.append(cta(path, 'Ready to launch your brokerage?', 'Tell us your markets, timeline and budget and we will show you the setup that fits.', pid=vis.bg()))
    if faq_ld:
        extra.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': faq_ld[:40]})
    tail = TAIL_HOME if path == '/' else TAIL_INNER
    doc = (head(p, by, extra) + '<body><div class="page-wrapper"><a class="gl-skip" href="#main">Skip to content</a>' + header(path, by) +
           '<main class="main-wrapper" id="main">' + ''.join(parts) + '</main>' + footer(path, by) + '</div>' +
           prefix(tail, path) + '<script src="%s"></script></body></html>' % asset(path, 'js/content.js'))
    return doc

def prune_assets():
    """Drop template files nothing in the built site refers to (Fexiva-only photos, avatars, CMS images)."""
    text = ''
    for root, _, fs in os.walk(OUT):
        for f in fs:
            if f.endswith(('.html', '.css', '.js', '.xml')) and 'vendor' not in root:
                text += open(os.path.join(root, f), encoding='utf-8', errors='ignore').read()
    n = 0
    for sub in ('images', 'icons', 'fonts', 'favicon'):
        for root, _, fs in os.walk(os.path.join(OUT, 'assets', sub)):
            for f in fs:
                if f not in text:
                    os.remove(os.path.join(root, f)); n += 1
    for root, dirs, _ in os.walk(os.path.join(OUT, 'assets'), topdown=False):
        for d in dirs:
            dp = os.path.join(root, d)
            if not os.listdir(dp): os.rmdir(dp)
    print('pruned', n, 'unused template files')

def main():
    pages = load()
    by = {p['path']: p for p in pages}
    assert len(pages) == 58, len(pages)
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(TEMPLATE, 'assets'), os.path.join(OUT, 'assets'))
    shutil.rmtree(os.path.join(OUT, 'assets', 'lottie'), ignore_errors=True)
    shutil.rmtree(os.path.join(OUT, 'assets', 'vendor', 'webfont'), ignore_errors=True)
    for sub in ('css', 'js', 'images', 'fonts'):
        for f in os.listdir(os.path.join(ROOT, 'tools', 'assets', sub)):
            if os.path.isfile(os.path.join(ROOT, 'tools', 'assets', sub, f)): shutil.copy(os.path.join(ROOT, 'tools', 'assets', sub, f), os.path.join(OUT, 'assets', sub, f))
    shutil.copytree(os.path.join(ROOT, 'tools', 'assets', 'brand'), os.path.join(OUT, 'assets', 'brand'))
    shutil.copytree(os.path.join(ROOT, 'tools', 'assets', 'images', 'photos'), os.path.join(OUT, 'assets', 'images', 'photos'))
    for f in os.listdir(os.path.join(OUT, 'assets', 'favicon')):          # template-branded favicons are not used
        if f.endswith('.png'): os.remove(os.path.join(OUT, 'assets', 'favicon', f))
    for p in pages:
        d = os.path.join(OUT, dir_of(p['path']))
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(build_page(p, pages, by))
    nf = dict(nf=True, num=0, kind='Main', name='Page not found', path='/', keywords='', h1='Page not found', sections=[],
              intro=[dict(t='p', html='The page you are looking for does not exist or has moved. Use the menu above, or go back to the home page or the sitemap.', text='The page you are looking for does not exist or has moved. Use the menu above, or go back to the home page or the sitemap.')])
    doc = build_page(nf, pages, by).replace('content="index,follow"', 'content="noindex"').replace('<link href="https://www.greylabelforex.net/" rel="canonical"/>', '').replace('<head>', '<head><base href="/"/>', 1)
    open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(doc)
    # sitemap.xml + robots.txt
    urls = ''.join('<url><loc>%s%s</loc></url>' % (DOMAIN, p['path']) for p in pages if p['path'] != '/sitemap/')
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>' % urls)
    open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n' % DOMAIN)
    json.dump([dict(num=p['num'], name=p['name'], path=p['path'], kind=p['kind']) for p in pages],
              open(os.path.join(ROOT, 'tools', 'pages.json'), 'w'), indent=1)
    prune_assets()
    import slim
    slim.SITE = OUT
    print('slimming: unused CSS rules, head rules and files')
    slim.css_purge(); slim.head_rules(); slim.counters(); slim.files()
    import tailwind; tailwind.main(OUT)   # CSS -> Tailwind utility classes (same rendering), before the minifier
    import optimize; optimize.main()
    shutil.copy(os.path.join(ROOT, 'tools', 'vercel.json'), os.path.join(OUT, 'vercel.json'))
    print('built', len(pages), 'pages ->', OUT)

if __name__ == '__main__':
    main()
