"""Home page section layouts. Every section on the home page gets its own layout, and every one leads with icons.

Each renderer takes plain data (heading, paragraphs, items) and returns one <section>. build.py calls them while it
generates the home page; tools/patch_home.py calls the same functions on the committed index.html.
"""
import html as H, re

ICON = {
    'server': '<rect x="2" y="3" width="20" height="8" rx="2"/><rect x="2" y="13" width="20" height="8" rx="2"/><path d="M6 7h.01M6 17h.01"/>',
    'users': '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
    'user-plus': '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M19 8v6M22 11h-6"/>',
    'signal': '<path d="M4.9 19.1a10 10 0 0 1 0-14.2M7.8 16.2a6 6 0 0 1 0-8.4M16.2 7.8a6 6 0 0 1 0 8.4M19.1 4.9a10 10 0 0 1 0 14.2"/><circle cx="12" cy="12" r="2"/>',
    'building': '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4M8 6h.01M12 6h.01M16 6h.01M8 10h.01M12 10h.01M16 10h.01M8 14h.01M12 14h.01M16 14h.01"/>',
    'bars': '<path d="M3 3v18h18"/><path d="M7 16v-5M12 16V7M17 16v-8"/>',
    'trending': '<path d="m22 7-8.5 8.5-5-5L2 17"/><path d="M16 7h6v6"/>',
    'file': '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/>',
    'rocket': '<path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/>',
    'activity': '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
    'flag': '<path d="M4 22V4M4 4h13l-2 4 2 4H4"/>',
    'zap': '<path d="M13 2 3 14h9l-1 8 10-12h-9z"/>',
    'clock': '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    'landmark': '<path d="M3 21h18M5 21V10M19 21V10M9 21V10M15 21V10M2 10l10-7 10 7"/>',
    'sliders': '<path d="M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3M1 14h6M9 8h6M17 16h6"/>',
    'layers': '<path d="m12 2 10 5-10 5L2 7z"/><path d="m2 17 10 5 10-5M2 12l10 5 10-5"/>',
    'layout': '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/>',
    'drop': '<path d="M12 2.7S5 10 5 14.5a7 7 0 0 0 14 0C19 10 12 2.7 12 2.7z"/>',
    'card': '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/>',
    'headset': '<path d="M3 14v-2a9 9 0 0 1 18 0v2"/><path d="M21 15a2 2 0 0 1-2 2h-1v-5h1a2 2 0 0 1 2 2zM3 15a2 2 0 0 0 2 2h1v-5H5a2 2 0 0 0-2 2z"/>',
    'monitor': '<rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8M12 17v4"/>',
    'key': '<circle cx="7.5" cy="15.5" r="4.5"/><path d="m10.7 12.3 9.8-9.8M16 7l3 3"/>',
    'briefcase': '<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2"/>',
    'check': '<path d="M20 6 9 17l-5-5"/>',
    'check-circle': '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    'lock': '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    'shield': '<path d="M12 3l8 4v5c0 5-3.5 8-8 9-4.5-1-8-4-8-9V7z"/><path d="M9 12l2 2 4-4"/>',
    'help': '<circle cx="12" cy="12" r="10"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3M12 17h.01"/>',
    'globe': '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15 15 0 0 1 0 20M12 2a15 15 0 0 0 0 20"/>',
    'message': '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    'mail': '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>',
    'arrow': '<path d="M7 17 17 7M9 7h8v8"/>',
    'wallet': '<path d="M20 12V8H6a2 2 0 0 1 0-4h12v4"/><path d="M4 6v12a2 2 0 0 0 2 2h14v-4"/><path d="M18 12a2 2 0 0 0 0 4h4v-4z"/>',
    'repeat': '<path d="m17 2 4 4-4 4"/><path d="M3 11v-1a4 4 0 0 1 4-4h14M7 22l-4-4 4-4"/><path d="M21 13v1a4 4 0 0 1-4 4H3"/>',
    'handshake': '<path d="m11 17 2 2a1 1 0 1 0 3-3"/><path d="m14 14 2.5 2.5a1 1 0 1 0 3-3l-3.88-3.88a3 3 0 0 0-4.24 0l-.88.88a1 1 0 1 1-3-3l2.81-2.81a5.79 5.79 0 0 1 7.06-.87l.47.28a2 2 0 0 0 1.42.25L21 4"/><path d="m21 3 1 11h-2M3 3 2 14l6.5 6.5a1 1 0 1 0 3-3"/><path d="M3 4h8"/>',
    'cog': '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>',
    'megaphone': '<path d="m3 11 18-5v12L3 14v-3z"/><path d="M11.6 16.8a3 3 0 1 1-5.8-1.6"/>',
    'book': '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z"/><path d="M4 19.5V22h16"/>',
    'search': '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    'phone': '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
    'star': '<path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8-6.2-3.3-6.2 3.3L7 14.2 2 9.3l6.9-1z"/>',
}

# first matching keyword decides the icon for a heading or an item
KEYWORDS = [
    ('metatrader|mt4|mt5|platform|terminal|trading room', 'monitor'), ('crm|portal|back office|dashboard', 'layout'),
    ('liquidity|execution|bridge|spread', 'drop'), ('payment|deposit|cashier|merchant|bank', 'card'),
    ('support|phone|help desk|team|people', 'headset'), ('grey label|white label|control|level', 'sliders'),
    ('admin|licen[cs]e|compliance|kyc|regulat', 'landmark'), ('turnkey|brokerage|company|broker', 'briefcase'),
    ('launch|day|start', 'rocket'), ('month|week|timeline|journey', 'clock'), ('who|client|customer|audience|partner', 'users'),
    ('left alone|server|hosting|monitor|infrastructure|uptime', 'server'), ('security|risk|safe', 'shield'),
    ('market|brand|seo|promot', 'megaphone'), ('price|pricing|cost|fee|plan', 'wallet'), ('faq|question|answer', 'help'),
    ('contact|quote|talk|conversation', 'message'), ('tool|plugin|report|analytic', 'bars'), ('why|choose|which|fit', 'check-circle'),
    ('upgrade|growth|grow|scale', 'trending'), ('contract|agreement|terms', 'file'), ('blog|news|article|guide', 'book'),
]
CYCLE = ['layers', 'zap', 'globe', 'key', 'star', 'cog', 'handshake', 'repeat']


def svg(name, cls=''):
    return ('<svg class="hx-i %s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true" focusable="false">%s</svg>') % (cls, ICON[name])


def pick(text, n=0):
    t = (text or '').lower()
    for pat, name in KEYWORDS:
        if re.search(pat, t): return name
    return CYCLE[n % len(CYCLE)]


def eyebrow(name, label=''):
    return '<span class="hx-eb"><span class="hx-eb-ic">%s</span>%s</span>' % (svg(name), ('<span>%s</span>' % label) if label else '')


def head(h2, icon_name, center=False):
    return '<div class="hx-head%s">%s<h2 class="hx-h2">%s</h2></div>' % (' is-center' if center else '', eyebrow(icon_name), h2)


def sentences(html_text):
    text = re.sub(r'\s+', ' ', html_text).strip()
    return [x for x in re.split(r'(?<=[.!?])\s+(?=[A-Z<])', text) if x]


def sec(name, bg, inner, extra='', style=''):
    return ('<section class="gl-sec %s hx-sec hx-s-%s%s"%s><div class="w-layout-blockcontainer container-main w-container">%s</div></section>'
            % ('gl-bg-a' if bg == 0 else 'gl-bg-b', name, (' ' + extra) if extra else '', style, inner))


# 1. bento: one wide photo tile, then icon tiles
def bento(h2, items, photo, bg=0):
    tiles = []
    for i, (t, d) in enumerate(items):
        ic = pick(t, i)
        if i == 0 and photo:
            tiles.append('<li class="hx-tile is-wide is-photo"><img class="hx-tile-photo" src="%s" alt="" width="640" height="800" loading="lazy" decoding="async"/>'
                         '<span class="hx-tile-ic">%s</span><h3 class="hx-h3">%s</h3><p class="hx-p">%s</p></li>' % (photo, svg(ic), t, d))
        else:
            tiles.append('<li class="hx-tile"><span class="hx-tile-ic">%s</span><h3 class="hx-h3">%s</h3><p class="hx-p">%s</p>%s</li>' % (svg(ic), t, d, svg(ic, 'hx-tile-ghost')))
    return sec('bento', bg, head(h2, 'zap') + '<ul class="hx-bento">%s</ul>' % ''.join(tiles))


# 2. ladder: columns that step up with the level of control
def ladder(h2, items, trailing, bg=1):
    items = list(items)
    if items and not trailing:
        s = sentences(items[-1][1])
        if len(s) > 1 and s[-1].startswith('Every option'):
            items[-1] = (items[-1][0], ' '.join(s[:-1])); trailing = s[-1]
    n = len(items)
    cols = []
    for i, (t, d) in enumerate(items):
        dots = ''.join('<i class="%s"></i>' % ('on' if k <= i else '') for k in range(n))
        cols.append('<li class="hx-step" style="--lvl:%d"><span class="hx-step-ic">%s</span><h3 class="hx-h3">%s</h3><p class="hx-p">%s</p>'
                    '<span class="hx-meter" role="img" aria-label="Control level %d of %d">%s</span></li>' % (i, svg(pick(t, i)), t, d, i + 1, n, dots))
    tail = ('<p class="hx-note">%s%s</p>' % (svg('layers'), trailing)) if trailing else ''
    return sec('ladder', bg, head(h2, 'sliders') + '<ol class="hx-ladder" style="--n:%d">%s</ol>%s' % (n, ''.join(cols), tail))


# 3. photo banner with two icon callouts (what is ready / what takes longer)
def banner(h2, paras, photo_bg, bg=0):
    labels = [('zap', 'Ready now'), ('clock', 'Takes longer')]
    cards = ''.join('<div class="hx-call">%s<p class="hx-p">%s</p></div>' % (svg(labels[i][0]), p) for i, p in enumerate(paras[:2]))
    inner = '<div class="hx-banner">%s<div class="hx-calls">%s</div></div>' % (head(h2, 'rocket'), cards)
    return sec('banner', bg, inner, 'gl-photo-bg', ' data-bg="%s"' % photo_bg if photo_bg else '')


# 4. icon rows beside a photo, with the lead paragraph on top
def rows(h2, lead, items, photo, bg=1):
    li = ''.join('<li class="hx-row"><span class="hx-row-ic">%s</span><div><h3 class="hx-h3">%s</h3><p class="hx-p">%s</p></div></li>' % (svg(pick(t, i + 3)), t, d)
                 for i, (t, d) in enumerate(items))
    left = '<figure class="hx-photo"><img src="%s" alt="" width="640" height="800" loading="lazy" decoding="async"/></figure>' % photo if photo else ''
    right = head(h2, 'handshake') + ''.join('<p class="hx-p hx-lead">%s</p>' % p for p in lead) + '<ul class="hx-rows">%s</ul>' % li
    return sec('rows', bg, '<div class="hx-split%s">%s<div>%s</div></div>' % ('' if photo else ' no-photo', left, right))


# 5. chips: who it is for, one icon tile each
def chips(h2, paras, photo_bg, bg=1):
    sents = sentences(paras[0]) if paras else []
    first = re.sub(r'^Introducing\s+', '', sents[0].rstrip('.'), flags=re.I) if sents else ''
    parts = [x.strip() for x in re.split(r',\s+(?:and\s+)?|\s+and\s+(?=investors)', first) if x.strip()]
    icons = ['rocket', 'signal', 'globe', 'building', 'user-plus']
    tiles = ''.join('<li class="hx-chip">%s<span>%s</span></li>' % (svg(icons[i % len(icons)]), p[:1].upper() + p[1:]) for i, p in enumerate(parts))
    close = ('<p class="hx-close">%s<span>%s</span></p>' % (svg('star'), ' '.join(sents[1:]))) if len(sents) > 1 else ''
    inner = '<div class="hx-chips-wrap">%s<ul class="hx-chips">%s</ul>%s</div>' % (head(h2, 'users', True), tiles, close)
    return sec('chips', bg, inner, 'gl-photo-bg', ' data-bg="%s"' % photo_bg if photo_bg else '')


# 6. timeline: a sequence, so numbered stops with icons
def timeline(h2, paras, labels, bg=0):
    sents = sentences(paras[0]) if paras else []
    icons = ['file', 'rocket', 'activity', 'flag']
    stops = ''.join('<li class="hx-stop"><span class="hx-stop-ic">%s</span><strong>%s</strong><p class="hx-p">%s</p></li>' % (
        svg(icons[i % len(icons)]), labels[i] if i < len(labels) else '', s) for i, s in enumerate(sents))
    return sec('timeline', bg, head(h2, 'clock') + '<ol class="hx-timeline" style="--n:%d">%s</ol>' % (len(sents), stops))


# 7. two panels: what we handle, what you handle
def panels(h2, paras, labels, bg=1):
    sents = sentences(paras[0]) if paras else []
    side = [('server', labels[0]), ('trending', labels[1])]
    cards = ''.join('<div class="hx-panel is-%s">%s<strong>%s</strong><p class="hx-p">%s</p></div>' % ('us' if i == 0 else 'you', svg(side[i][0]), side[i][1], s)
                    for i, s in enumerate(sents[:2]))
    close = ('<p class="hx-close">%s<span>%s</span></p>' % (svg('handshake'), ' '.join(sents[2:]))) if len(sents) > 2 else ''
    return sec('panels', bg, head(h2, 'server') + '<div class="hx-panels">%s</div>%s' % (cards, close))


CSS = '''/* home sections: one layout each, icon led */
.hx-sec{overflow:hidden;position:relative;padding:3.25rem 0}.gl-bg-a.hx-sec{background-color:#06100b}.gl-bg-b.hx-sec{background-color:#0b110d}@media (max-width:991px){.hx-sec{padding:2.25rem 0}}
.hx-sec .container-main{width:100%;max-width:var(--container-sizes--container-main);margin-left:auto;margin-right:auto}@media (max-width:767px){.hx-sec .container-main{padding-left:var(--container-sizes--container-pd);padding-right:var(--container-sizes--container-pd)}}
.hx-i{width:1.4rem;height:1.4rem;flex:none}
.hx-head{max-width:44rem;margin-bottom:2.25rem}.hx-head.is-center{margin-left:auto;margin-right:auto;text-align:center}
.hx-eb{display:inline-flex;align-items:center;gap:.6rem;margin-bottom:1rem;color:#9fb1aa;font-size:.9rem}
.hx-eb-ic{width:2.5rem;height:2.5rem;border-radius:.7rem;display:grid;place-items:center;color:#29ffd4;background:rgba(41,255,212,.08);border:1px solid rgba(41,255,212,.3)}
.hx-h2{margin:0;color:#fff;font-family:var(--_typography---font-family--heading-font-family);font-size:var(--_typography---typography--h2);font-weight:400;letter-spacing:var(--_typography---letter-spacing--letter-spacing-large);line-height:var(--_typography---line-height--line-height-small)}
.hx-h3{margin:0;color:#fff;font-size:1.3rem;font-weight:600;line-height:1.25}
.hx-p{margin:0;color:#b9c4bf;font-size:1rem;line-height:1.65}
.hx-lead{font-size:1.1rem;margin-bottom:1.5rem}
.hx-close{margin:2rem auto 0;max-width:46rem;display:flex;gap:.9rem;align-items:flex-start;color:#e6efeb;font-size:1.1rem;line-height:1.6}.hx-close .hx-i{color:#29ffd4;margin-top:.2rem}
/* photo backgrounds: the overlay keeps the text readable */
.hx-sec.gl-photo-bg{isolation:isolate;background-size:cover;background-position:center}
.hx-sec.gl-photo-bg::before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(90deg,rgba(3,12,9,.95),rgba(3,12,9,.82) 55%,rgba(3,12,9,.9))}
.hx-s-chips.gl-photo-bg::before{background:rgba(3,12,9,.84)}
/* bento */
.hx-bento{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1rem}
.hx-tile{position:relative;overflow:hidden;isolation:isolate;padding:1.5rem;border-radius:1.25rem;background:linear-gradient(160deg,rgba(41,255,212,.07),rgba(255,255,255,.02));border:1px solid rgba(255,255,255,.1);display:grid;gap:.75rem;align-content:start;min-height:14rem}
.hx-tile.is-wide{grid-column:span 2;grid-row:span 2;align-content:end;min-height:30rem}
.hx-tile:last-child:not(.is-wide):nth-child(5){grid-column:span 2}
.hx-tile.is-wide .hx-h3{font-size:1.9rem}
.hx-tile-photo{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2}
.is-photo::after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(3,12,9,.15),rgba(3,12,9,.92))}
.hx-tile-ic{width:3rem;height:3rem;border-radius:.85rem;display:grid;place-items:center;color:#29ffd4;background:rgba(3,12,9,.6);border:1px solid rgba(41,255,212,.35)}
.is-wide .hx-tile-ic{position:absolute;top:1.5rem;left:1.5rem}
.hx-tile-ghost{position:absolute;right:-1rem;bottom:-1.25rem;width:7.5rem;height:7.5rem;color:rgba(41,255,212,.07);stroke-width:1.2;z-index:-1}
/* ladder */
.hx-ladder{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(var(--n),minmax(0,1fr));gap:1rem;align-items:end}
.hx-step{display:grid;gap:.75rem;align-content:start;padding:1.5rem;border-radius:1.25rem;border:1px solid rgba(255,255,255,.1);background:linear-gradient(180deg,rgba(41,255,212,calc(.03 + var(--lvl)*.03)),rgba(255,255,255,.015));min-height:calc(15rem + var(--lvl)*3.5rem)}
.hx-step-ic{width:3rem;height:3rem;border-radius:.85rem;display:grid;place-items:center;color:#04110c;background:#29ffd4;opacity:calc(.55 + var(--lvl)*.15)}
.hx-meter{margin-top:auto;display:flex;gap:.35rem}.hx-meter i{height:.4rem;flex:1;border-radius:1rem;background:rgba(255,255,255,.14)}.hx-meter i.on{background:#29ffd4}
.hx-note{margin:1.75rem 0 0;display:flex;gap:.9rem;align-items:flex-start;color:#b9c4bf;max-width:48rem}.hx-note .hx-i{color:#29ffd4;margin-top:.15rem}
/* banner */
.hx-banner{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:3rem;align-items:center}
.hx-banner .hx-head{margin:0}
.hx-calls{display:grid;gap:1rem}
.hx-call{display:flex;gap:1.1rem;align-items:flex-start;padding:1.5rem;border-radius:1.1rem;background:rgba(3,12,9,.62);border:1px solid rgba(41,255,212,.25);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}
.hx-call .hx-i{width:2.25rem;height:2.25rem;color:#29ffd4}
.hx-call:nth-child(2) .hx-i{color:#ffd166}
/* rows beside photo */
.hx-split{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:3rem;align-items:start}.hx-split.no-photo{grid-template-columns:1fr}
.hx-photo{margin:0;position:sticky;top:6.5rem;aspect-ratio:4/5;border-radius:1.25rem;overflow:hidden;border:1px solid rgba(41,255,212,.28)}
.hx-photo img{width:100%;height:100%;object-fit:cover;display:block}
.hx-rows{list-style:none;margin:0;padding:0;border-top:1px solid rgba(255,255,255,.1)}
.hx-row{display:flex;gap:1.25rem;align-items:flex-start;padding:1.35rem 0;border-bottom:1px solid rgba(255,255,255,.1)}
.hx-row-ic{width:3.25rem;height:3.25rem;border-radius:50%;display:grid;place-items:center;flex:none;color:#29ffd4;border:1px solid rgba(41,255,212,.4);background:rgba(41,255,212,.07)}
.hx-row .hx-h3{margin-bottom:.3rem}
/* chips */
.hx-chips-wrap{max-width:60rem;margin:0 auto}
.hx-chips{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;justify-content:center;gap:.75rem}
.hx-chip{display:flex;align-items:center;gap:.7rem;padding:.8rem 1.15rem;border-radius:99rem;background:rgba(3,12,9,.66);border:1px solid rgba(41,255,212,.3);color:#fff;font-size:1rem;-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px)}
.hx-chip .hx-i{color:#29ffd4}
.hx-chips-wrap .hx-close{justify-content:center;text-align:left}
/* timeline */
.hx-timeline{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(var(--n),minmax(0,1fr));gap:1.25rem;position:relative}
.hx-timeline::before{content:"";position:absolute;left:1.5rem;right:1.5rem;top:1.5rem;height:2px;background:linear-gradient(90deg,#29ffd4,rgba(41,255,212,.15))}
.hx-stop{position:relative;display:grid;gap:.6rem;align-content:start}
.hx-stop-ic{width:3rem;height:3rem;border-radius:50%;display:grid;place-items:center;color:#04110c;background:#29ffd4;position:relative;z-index:1}
.hx-stop strong{color:#fff;font-size:1.15rem;margin-top:.4rem}
/* panels */
.hx-panels{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}
.hx-panel{display:grid;gap:.9rem;align-content:start;padding:2rem;border-radius:1.5rem;border:1px solid rgba(255,255,255,.12);min-height:14rem}
.hx-panel .hx-i{width:3.25rem;height:3.25rem;padding:.8rem;box-sizing:content-box;border-radius:1rem;width:1.65rem;height:1.65rem}
.hx-panel strong{color:#fff;font-size:1.6rem;font-weight:600}
.hx-panel .hx-p{font-size:1.15rem;color:#e6efeb}
.hx-panel.is-us{background:linear-gradient(150deg,rgba(255,255,255,.06),rgba(255,255,255,.015))}.hx-panel.is-us .hx-i{background:rgba(255,255,255,.08);color:#fff}
.hx-panel.is-you{background:linear-gradient(150deg,rgba(41,255,212,.16),rgba(41,255,212,.04));border-color:rgba(41,255,212,.45)}.hx-panel.is-you .hx-i{background:#29ffd4;color:#04110c}
.hx-panels+.hx-close{justify-content:center}
@media (max-width:991px){.hx-bento{grid-template-columns:repeat(2,minmax(0,1fr))}.hx-tile.is-wide{grid-column:span 2;grid-row:auto;min-height:22rem}.hx-tile:last-child:not(.is-wide):nth-child(5){grid-column:auto}
.hx-ladder{grid-template-columns:repeat(2,minmax(0,1fr));align-items:stretch}.hx-step{min-height:0}
.hx-banner,.hx-split{grid-template-columns:1fr;gap:1.75rem}.hx-photo{position:relative;top:0;aspect-ratio:16/10}
.hx-timeline{grid-template-columns:1fr;gap:1.5rem}.hx-timeline::before{left:1.5rem;right:auto;top:1.5rem;bottom:1.5rem;width:2px;height:auto;background:linear-gradient(180deg,#29ffd4,rgba(41,255,212,.15))}
.hx-stop{grid-template-columns:3rem 1fr;column-gap:1.1rem}.hx-stop .hx-stop-ic{grid-row:span 2}
.hx-panels{grid-template-columns:1fr}}
@media (max-width:640px){.hx-bento,.hx-ladder{grid-template-columns:1fr}.hx-tile.is-wide,.hx-tile:last-child:not(.is-wide):nth-child(5){grid-column:auto}.hx-chip{width:100%}}
@media (prefers-reduced-motion:reduce){.hx-sec *{transition:none!important;animation:none!important}}
'''


SITE_CSS = '''/* icons across the site */
.section-eyebrow:has(.hx-i) .section-eyebrow-dot{display:none}
.section-eyebrow-text:has(.hx-i){width:2.5rem;height:2.5rem;display:grid;place-items:center;border-radius:.7rem;background:rgba(41,255,212,.08);border:1px solid rgba(41,255,212,.3);opacity:1!important}
.section-eyebrow-text .hx-i{width:1.35rem;height:1.35rem;color:#29ffd4}
.gl-list:not(.gl-sm-list),.gl-prose-body ul,.gl-after ul,.gl-lead ul{list-style:none;padding-left:0}
.gl-list:not(.gl-sm-list)>li,.gl-prose-body ul>li,.gl-after ul>li,.gl-lead ul>li{position:relative;padding-left:2rem}
.gl-list:not(.gl-sm-list)>li::before,.gl-prose-body ul>li::before,.gl-after ul>li::before,.gl-lead ul>li::before{content:"";position:absolute;left:0;top:.32em;width:1.2rem;height:1.2rem;background:#29ffd4;-webkit-mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='10'/%3E%3Cpath d='m9 12 2 2 4-4'/%3E%3C/svg%3E") center/contain no-repeat;mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='10'/%3E%3Cpath d='m9 12 2 2 4-4'/%3E%3C/svg%3E") center/contain no-repeat}
.faq-question{display:flex;align-items:center;gap:.8rem}
.faq-question::before{content:"";flex:none;width:1.5rem;height:1.5rem;background:#29ffd4;-webkit-mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.75' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='10'/%3E%3Cpath d='M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3M12 17h.01'/%3E%3C/svg%3E") center/contain no-repeat;mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.75' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='10'/%3E%3Cpath d='M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3M12 17h.01'/%3E%3C/svg%3E") center/contain no-repeat}
'''


def eyebrow_icons(page_html):
    """swap the numbered eyebrow of each section for an icon chosen from its heading"""
    n = [0]
    def one(m):
        chunk = m.group(0)
        h = re.search(r'<h2[^>]*>(.*?)</h2>', chunk, re.S)
        title = re.sub(r'<[^>]+>', '', h.group(1)) if h else ''
        def swap(e):
            n[0] += 1
            return e.group(1) + svg(pick(title, n[0] + 3)) + e.group(3)
        return re.sub(r'(<div class="section-eyebrow-text[^>]*>)(\d\d)(</div>)', swap, chunk, count=1)
    return re.sub(r'<section\b.*?</section>', one, page_html, flags=re.S)
