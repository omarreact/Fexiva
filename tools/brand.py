#!/usr/bin/env python3
"""Generate the GreyLabelForexNet brand kit into tools/assets/brand/ from the Gemini concept (3D hexagon monogram).
SVG logos (text is outlined from the Switzer font, so no font is needed), favicon, WebP icons and the social image."""
import os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import markgen as M

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'assets', 'brand')
FONT = os.path.join(HERE, 'template', 'assets', 'fonts')
_fonts = {}

def glyphs(txt, fontfile, size, x0, baseline, track=0.0):
    f = _fonts.setdefault(fontfile, TTFont(os.path.join(FONT, fontfile))); gs = f.getGlyphSet(); cmap = f.getBestCmap(); upm = f['head'].unitsPerEm
    s = size / upm; x = x0; d = []
    for ch in txt:
        g = cmap[ord(ch)]; pen = SVGPathPen(gs)
        gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x, baseline)))
        d.append(pen.getCommands()); x += gs[g].width * s + track
    return ' '.join(d), x - track

TEXT_DARK = dict(a=('#ffffff', '#c9d3d8'), b=('#8dffe0', '#10d79c'), edge='#02110c', tag='#9fb0b6')
TEXT_LIGHT = dict(a=('#26343a', '#0e1a1f'), b=('#12b88b', '#057a5b'), edge='#cfd8dc', tag='#4c5b62')

def lockup(pal, mark_pal, tagline, uid):
    """mark 56 high at the left, wordmark (and tagline) to the right; viewBox height 64."""
    sc = 56 / (M.BBOX[3] - M.BBOX[1])
    mark = '<g transform="translate(%.3f %.3f) scale(%.5f)">%s</g>' % (4 - M.BBOX[0] * sc, 3 - M.BBOX[1] * sc, sc, M.mark(mark_pal, uid))
    base = 35 if tagline else 41
    pa, x = glyphs('GreyLabel', 'switzer-semibold.otf', 30, 74, base)
    pb, x2 = glyphs('ForexNet', 'switzer-semibold.otf', 30, x, base)
    W = int(x2 + 4)
    defs = ('<defs><linearGradient id="%sta" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'
            '<linearGradient id="%stb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>') % (uid, pal['a'][0], pal['a'][1], uid, pal['b'][0], pal['b'][1])
    shade = '<g transform="translate(0 .9)" fill="%s" opacity=".55"><path d="%s"/><path d="%s"/></g>' % (pal['edge'], pa, pb)
    txt = '<path d="%s" fill="url(#%sta)"/><path d="%s" fill="url(#%stb)"/>' % (pa, uid, pb, uid)
    shine = '<g opacity=".28"><path d="%s" fill="none" stroke="#fff" stroke-width=".35"/></g>' % pa if pal is TEXT_DARK else ''
    tag = ''
    if tagline:
        want = x2 - 74
        t0, w0 = glyphs('INSTITUTIONAL BROKERAGE TECHNOLOGY', 'switzer-medium.otf', 9.6, 74, 54, 0)
        n = len('INSTITUTIONAL BROKERAGE TECHNOLOGY') - 1
        t1, w1 = glyphs('INSTITUTIONAL BROKERAGE TECHNOLOGY', 'switzer-medium.otf', 9.6, 74, 54, (want - (w0 - 74)) / n)
        tag = '<path d="%s" fill="%s"/>' % (t1, pal['tag'])
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d 64" width="%d" height="64" role="img" aria-label="GreyLabelForexNet"><title>GreyLabelForexNet</title>%s%s%s%s%s%s</svg>'
           % (W, W, defs, mark, shade, txt, shine, tag))
    return W, svg

def mark_svg(pal, uid, glow=False, bg=False):
    pad = 70
    x0, y0 = M.BBOX[0] - pad, M.BBOX[1] - pad; w = M.BBOX[2] - M.BBOX[0] + 2 * pad + 20; h = M.BBOX[3] - M.BBOX[1] + 2 * pad + 40
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%d %d %d %d" role="img" aria-label="GreyLabelForexNet"><title>GreyLabelForexNet</title>%s</svg>'
            % (x0, y0, w, h, M.mark(pal, uid, glow)))

def favicon_svg():
    sc = 46 / (M.BBOX[3] - M.BBOX[1]); w = (M.BBOX[2] - M.BBOX[0]) * sc
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="GreyLabelForexNet"><title>GreyLabelForexNet</title>'
            '<defs><linearGradient id="fbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1f1a"/><stop offset="1" stop-color="#030a08"/></linearGradient></defs>'
            '<rect width="64" height="64" rx="14" fill="url(#fbg)"/><rect x=".5" y=".5" width="63" height="63" rx="13.5" fill="none" stroke="#29ffd4" stroke-opacity=".28"/>'
            '<g transform="translate(%.2f %.2f) scale(%.5f)">%s</g></svg>') % (32 - (M.BBOX[0] + (M.BBOX[2] - M.BBOX[0]) / 2) * sc, 7.5 - M.BBOX[1] * sc, sc, M.mark(M.DARK_BG, 'f'))

def main():
    os.makedirs(OUT, exist_ok=True)
    W, svg = lockup(TEXT_DARK, M.DARK_BG, False, 'a'); open(os.path.join(OUT, 'logo.svg'), 'w').write(svg)
    _, s = lockup(TEXT_LIGHT, M.LIGHT_BG, False, 'b'); open(os.path.join(OUT, 'logo-light.svg'), 'w').write(s)
    _, s = lockup(TEXT_DARK, M.DARK_BG, True, 'c'); open(os.path.join(OUT, 'logo-full.svg'), 'w').write(s)
    _, s = lockup(TEXT_LIGHT, M.LIGHT_BG, True, 'd'); open(os.path.join(OUT, 'logo-full-light.svg'), 'w').write(s)
    open(os.path.join(OUT, 'logo-mark.svg'), 'w').write(mark_svg(M.DARK_BG, 'e'))
    open(os.path.join(OUT, 'favicon.svg'), 'w').write(favicon_svg())
    print('logo width', W)
    from playwright.sync_api import sync_playwright
    from PIL import Image
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1200, 'height': 630})
        open('/tmp/og.html', 'w').write('<body style="margin:0;width:1200px;height:630px;background:radial-gradient(900px 520px at 78% 8%,rgba(41,255,212,.30),transparent 62%),radial-gradient(700px 400px at 0% 100%,rgba(16,215,156,.12),transparent 70%),#030a06;display:flex;flex-direction:column;justify-content:center;padding:0 80px;box-sizing:border-box;font-family:Arial,sans-serif;color:#fff">'
                       '<img src="file://@@LOGO@@" style="height:130px;align-self:flex-start;margin-bottom:52px">'
                       '<div style="font-size:58px;line-height:1.08;font-weight:600;letter-spacing:-1px;max-width:930px">Launch your forex brokerage with grey label, white label or turnkey technology</div>'
                       '<div style="margin-top:32px;font-size:27px;color:#9fe9d9">MT4 and MT5 &nbsp;·&nbsp; CRM &nbsp;·&nbsp; Liquidity &nbsp;·&nbsp; Live in days</div></body>'.replace('@@LOGO@@', os.path.join(OUT, 'logo-full.svg')))
        pg.goto('file:///tmp/og.html'); pg.wait_for_timeout(500); pg.screenshot(path='/tmp/og.png')
        for size in (192, 512):
            pg2 = b.new_page(viewport={'width': size, 'height': size}); open('/tmp/ic.html', 'w').write('<body style="margin:0;background:transparent"><img src="file://%s" style="width:%dpx;height:%dpx;display:block"></body>' % (os.path.join(OUT, 'favicon.svg'), size, size)); pg2.goto('file:///tmp/ic.html')
            pg2.wait_for_timeout(400); pg2.screenshot(path='/tmp/ic%d.png' % size, omit_background=True); pg2.close()
        b.close()
    Image.open('/tmp/og.png').convert('RGB').save(os.path.join(OUT, 'og-image.webp'), quality=88, method=6)
    for size in (192, 512): Image.open('/tmp/ic%d.png' % size).convert('RGBA').save(os.path.join(OUT, 'icon-%d.webp' % size), quality=92, method=6)
    print(sorted(os.listdir(OUT)))

main()
