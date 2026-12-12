"""Animated SVG diagrams (CSS-animated, no scripts) shown in the side column of content sections. viewBox 480x600."""
import math

def _wrap(uid, title, body, defs=''):
    return ('<svg class="gl-dia" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 600" role="img" aria-label="%s"><title>%s</title>'
            '<defs><linearGradient id="%sg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7dffe0"/><stop offset="1" stop-color="#0fd391"/></linearGradient>'
            '<linearGradient id="%sd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0f2a22"/><stop offset="1" stop-color="#07130f"/></linearGradient>%s</defs>%s</svg>') % (title, title, uid, uid, defs, body)

def _pill(x, y, w, label, uid, delay=0, tone='mint'):
    fill = 'url(#%sd)' % uid
    return ('<g class="gl-node" style="animation-delay:%.1fs"><rect x="%d" y="%d" width="%d" height="38" rx="19" fill="%s" stroke="#29ffd4" stroke-opacity=".55"/>'
            '<text x="%d" y="%d" text-anchor="middle" class="gl-dt">%s</text></g>') % (delay, x - w // 2, y - 19, w, fill, x, y + 5, label)

def hub(uid, labels=None):
    labels = labels or ['MT4 / MT5', 'CRM', 'Liquidity', 'Payments', 'KYC', 'Reports']
    pos = [(240, 70), (392, 185), (392, 415), (240, 530), (88, 415), (88, 185)]
    lines = ''.join('<path d="M240 300 L%d %d" class="gl-flow" style="animation-delay:%.1fs"/>' % (x, y, i * .35) for i, (x, y) in enumerate(pos))
    nodes = ''.join(_pill(x, y, 124, l, uid, i * .4) for i, ((x, y), l) in enumerate(zip(pos, labels)))
    hexp = ' '.join('%.1f,%.1f' % (240 + 58 * math.cos(math.radians(-90 + 60 * k)), 300 + 58 * math.sin(math.radians(-90 + 60 * k))) for k in range(6))
    body = ('<circle cx="240" cy="300" r="118" class="gl-ring gl-r1"/><circle cx="240" cy="300" r="165" class="gl-ring gl-r2"/>'
            '<circle cx="240" cy="300" r="215" class="gl-orbit"/>' + lines + nodes +
            '<g class="gl-core"><polygon points="%s" fill="url(#%sg)" stroke="#fff" stroke-opacity=".5" stroke-width="2"/>'
            '<text x="240" y="296" text-anchor="middle" class="gl-ct">Your</text><text x="240" y="315" text-anchor="middle" class="gl-ct">brokerage</text></g>') % (hexp, uid)
    return _wrap(uid, 'Your brokerage connected to platforms, CRM, liquidity, payments, KYC and reports', body)

def flow(uid, steps=None):
    steps = steps or ['Brand and website', 'Platform setup', 'Liquidity connected', 'CRM and payments', 'Go live']
    ys = [70, 195, 320, 445, 550]; xs = [120, 360, 120, 360, 240]
    d = 'M%d %d' % (xs[0], ys[0])
    for i in range(1, 5):
        d += ' C%d %d, %d %d, %d %d' % (xs[i-1], (ys[i-1] + ys[i]) // 2 + 20, xs[i], (ys[i-1] + ys[i]) // 2 - 20, xs[i], ys[i])
    nodes = ''
    for i, (x, y, t) in enumerate(zip(xs, ys, steps)):
        side = 'start' if x < 240 else 'end'
        tx = x + (34 if x < 240 else -34) if i < 4 else x
        ty = y + 5 if i < 4 else y + 46
        anchor = side if i < 4 else 'middle'
        nodes += ('<g class="gl-node" style="animation-delay:%.1fs"><circle cx="%d" cy="%d" r="22" fill="url(#%sd)" stroke="#29ffd4" stroke-width="2"/>'
                  '<text x="%d" y="%d" text-anchor="middle" class="gl-num">%d</text></g><text x="%d" y="%d" text-anchor="%s" class="gl-dt gl-dt-l">%s</text>') % (i * .45, x, y, uid, x, y + 6, i + 1, tx, ty, anchor, t)
    body = ('<path d="%s" class="gl-track"/><path d="%s" class="gl-flow gl-flow-fast"/>' % (d, d) + nodes +
            '<circle r="7" class="gl-dot" style="offset-path:path(\'%s\')"/>' % d)
    return _wrap(uid, 'Launch steps: brand, platform, liquidity, CRM and payments, go live', body)

def liquidity(uid):
    body = (_pill(240, 55, 150, 'Your clients', uid, 0) + _pill(240, 195, 190, 'Your brokerage', uid, .4) +
            '<path d="M240 74 L240 176" class="gl-flow"/><path d="M240 214 C240 260 130 270 130 330" class="gl-flow" style="animation-delay:.3s"/><path d="M240 214 C240 260 350 270 350 330" class="gl-flow" style="animation-delay:.6s"/>' +
            _pill(130, 350, 150, 'A-book', uid, .8) + _pill(350, 350, 150, 'B-book', uid, 1.1) +
            '<path d="M130 369 L130 455" class="gl-flow" style="animation-delay:.9s"/><path d="M350 369 L350 455" class="gl-flow" style="animation-delay:1.2s"/>' +
            _pill(130, 475, 170, 'Liquidity providers', uid, 1.3) + _pill(350, 475, 170, 'Internal risk', uid, 1.6) +
            '<path d="M130 494 C130 535 240 535 240 560" class="gl-flow" style="animation-delay:1.5s"/><text x="240" y="585" text-anchor="middle" class="gl-dt gl-dt-l">Bridge and routing rules</text>'
            '<circle r="6" class="gl-dot" style="offset-path:path(\'M240 74 L240 176 C240 260 130 270 130 330 L130 455\')"/>'
            '<circle r="6" class="gl-dot" style="offset-path:path(\'M240 74 L240 176 C240 260 350 270 350 330 L350 455\');animation-delay:1.4s"/>')
    return _wrap(uid, 'Client orders routed through your brokerage to A-book liquidity providers or B-book internal risk', body)

def candles(uid):
    import random
    rnd = random.Random(7); body = ['<g class="gl-grid">' + ''.join('<line x1="30" y1="%d" x2="450" y2="%d"/>' % (y, y) for y in range(110, 520, 70)) + '</g>']
    price = 470; pts = []
    for i in range(14):
        x = 52 + i * 30; o = price; c = price - rnd.randint(-16, 42); hi = min(o, c) - rnd.randint(8, 30); lo = max(o, c) + rnd.randint(8, 26)
        price = c; up = c < o; col = '#29ffd4' if up else '#ff6b7a'
        pts.append((x, (o + c) / 2))
        body.append('<g class="gl-candle" style="animation-delay:%.2fs;transform-origin:%dpx 520px"><line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2"/><rect x="%d" y="%d" width="14" height="%d" rx="2" fill="%s"/></g>' % (
            i * .12, x, x, hi, x, lo, col, x - 7, min(o, c), max(8, abs(c - o)), col))
    d = 'M' + ' L'.join('%d %d' % (x, y) for x, y in pts)
    body.append('<path d="%s" class="gl-line"/>' % d)
    body.append('<text x="30" y="70" class="gl-dt gl-dt-l">Illustrative price chart</text><text x="30" y="92" class="gl-dt gl-dt-s">Not live data</text>')
    return _wrap(uid, 'Illustrative animated candlestick chart', ''.join(body))

def stack(uid, labels=None):
    labels = labels or ['Brand', 'Platform', 'Liquidity', 'CRM', 'Payments']
    out = []
    for i, l in enumerate(labels):
        y = 120 + i * 88; cx = 200
        out.append('<g class="gl-slab" style="animation-delay:%.1fs"><polygon points="%d,%d %d,%d %d,%d %d,%d" fill="url(#%sg)" opacity="%.2f"/>'
                   '<polygon points="%d,%d %d,%d %d,%d %d,%d" fill="#0a7a58"/><polygon points="%d,%d %d,%d %d,%d %d,%d" fill="#05543d"/>'
                   '<text x="%d" y="%d" text-anchor="middle" class="gl-st">%s</text><path d="M%d %d L%d %d" class="gl-flow"/></g>' % (
                       -i * .5, cx, y - 38, cx + 130, y, cx, y + 38, cx - 130, y, uid, .95 - i * .06,
                       cx - 130, y, cx, y + 38, cx, y + 58, cx - 130, y + 20,
                       cx, y + 38, cx + 130, y, cx + 130, y + 20, cx, y + 58,
                       cx, y + 6, l, cx + 134, y + 10, 452, y + 10))
    return _wrap(uid, 'Stack of brand, platform, liquidity, CRM and payments layers', ''.join(out))

def sitemap(uid, n_pages=58, n_groups=13):
    import math
    nodes = ''; lines = ''
    for i in range(12):
        a = math.radians(-90 + i * 30); x = 240 + 190 * math.cos(a); y = 300 + 190 * math.sin(a)
        x2 = 240 + 118 * math.cos(a); y2 = 300 + 118 * math.sin(a)
        lx = 240 + 222 * math.cos(a); ly = 300 + 222 * math.sin(a)
        lines += '<path d="M%.1f %.1f L%.1f %.1f" class="gl-flow" style="animation-delay:%.2fs"/>' % (x2, y2, x, y, i * .15)
        nodes += ('<g class="gl-node" style="animation-delay:%.2fs"><circle cx="%.1f" cy="%.1f" r="15" fill="url(#%sd)" stroke="#29ffd4" stroke-width="1.5"/>'
                  '<text x="%.1f" y="%.1f" text-anchor="middle" class="gl-mono">%02d</text></g>') % (i * .3, x, y, uid, x, y + 4, i + 1)
    ticks = ''.join('<line x1="%d" y1="%d" x2="%d" y2="%d" class="gl-tick"/>' % (30 + k * 42, 18, 30 + k * 42, 26 if k % 2 else 34) for k in range(11))
    ticks += ''.join('<line x1="18" y1="%d" x2="%d" y2="%d" class="gl-tick"/>' % (60 + k * 46, 26 if k % 2 else 34, 60 + k * 46) for k in range(12))
    hexp = ' '.join('%.1f,%.1f' % (240 + 62 * math.cos(math.radians(-90 + 60 * k)), 300 + 62 * math.sin(math.radians(-90 + 60 * k))) for k in range(6))
    body = (ticks + '<circle cx="240" cy="300" r="118" class="gl-ring gl-r1"/><circle cx="240" cy="300" r="190" class="gl-orbit"/>'
            '<line x1="240" y1="40" x2="240" y2="560" class="gl-cross"/><line x1="20" y1="300" x2="460" y2="300" class="gl-cross"/>' + lines + nodes +
            '<g class="gl-core"><polygon points="%s" fill="url(#%sg)" stroke="#fff" stroke-opacity=".5" stroke-width="2"/>'
            '<text x="240" y="298" text-anchor="middle" class="gl-ct" style="font-size:22px">%d</text><text x="240" y="316" text-anchor="middle" class="gl-ct">pages</text></g>'
            '<text x="30" y="585" class="gl-mono gl-mono-s">site.index / %d sections</text>') % (hexp, uid, n_pages, n_groups)
    return _wrap(uid, 'Map of the website: home page with 12 section branches', body)

BUILD = {'sitemap': sitemap, 'hub': hub, 'flow': flow, 'liquidity': liquidity, 'candles': candles, 'stack': stack}
def make(kind, uid): return BUILD[kind](uid)
