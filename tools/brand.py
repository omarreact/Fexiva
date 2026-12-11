#!/usr/bin/env python3
"""Generate the GreyLabelForexNet brand kit into tools/assets/brand/ (SVG logos, favicon, WebP icon and social image).
Text in the logos is converted to outlines from the Switzer font, so the SVG files need no font."""
import os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'assets', 'brand')
FONT = os.path.join(HERE, 'template', 'assets', 'fonts')
TEAL, TEAL2, INK = '#08d4af', '#29ffd4', '#03110d'

MARK_BODY = ('<defs><linearGradient id="gm" x1="6" y1="4" x2="58" y2="60" gradientUnits="userSpaceOnUse">'
             '<stop offset="0" stop-color="#29ffd4"/><stop offset="1" stop-color="#08d4af"/></linearGradient></defs>'
             '<rect width="64" height="64" rx="16" fill="url(#gm)"/>'
             '<path d="M43.5 22.4A15.5 15.5 0 1 0 47.5 32H33.5" fill="none" stroke="%s" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>' % INK)

def text_paths(txt, fontfile, size, x0, baseline, fill):
    f = TTFont(os.path.join(FONT, fontfile)); gs = f.getGlyphSet(); cmap = f.getBestCmap(); upm = f['head'].unitsPerEm
    s = size / upm; x = x0; d = []
    for ch in txt:
        g = cmap[ord(ch)]; pen = SVGPathPen(gs)
        gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x, baseline)))
        d.append(pen.getCommands()); x += gs[g].width * s
    return '<path d="%s" fill="%s"/>' % (' '.join(d), fill), x

def logo(text_fill, w_pad=0):
    a, x = text_paths('GreyLabelForex', 'switzer-semibold.otf', 30, 78, 41, text_fill)
    b, x = text_paths('Net', 'switzer-semibold.otf', 30, x, 41, TEAL2 if text_fill == '#ffffff' else TEAL)
    W = int(x + 2)
    return W, ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d 64" width="%d" height="64" role="img" aria-label="GreyLabelForexNet">'
               '<title>GreyLabelForexNet</title><g>%s</g>%s%s</svg>') % (W, W, MARK_BODY, a, b)

def main():
    os.makedirs(OUT, exist_ok=True)
    W, svg = logo('#ffffff'); open(os.path.join(OUT, 'logo.svg'), 'w').write(svg)
    _, svgl = logo('#06201b'); open(os.path.join(OUT, 'logo-light.svg'), 'w').write(svgl)
    mark = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64" role="img" aria-label="GreyLabelForexNet"><title>GreyLabelForexNet</title>%s</svg>' % MARK_BODY
    open(os.path.join(OUT, 'logo-mark.svg'), 'w').write(mark)
    open(os.path.join(OUT, 'favicon.svg'), 'w').write(mark)
    print('logo width', W)
    from playwright.sync_api import sync_playwright
    from PIL import Image
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1200, 'height': 630})
        # social image 1200x630
        open('/tmp/og.html','w').write('<body style="margin:0;width:1200px;height:630px;background:radial-gradient(900px 500px at 70% -10%,rgba(41,255,212,.28),transparent 60%),#030a06;display:flex;flex-direction:column;justify-content:center;padding:0 90px;box-sizing:border-box;font-family:Arial,sans-serif;color:#fff">'
                       '<img src="file://@@LOGO@@" style="height:96px;align-self:flex-start;margin-bottom:46px">'
                       '<div style="font-size:60px;line-height:1.08;font-weight:600;letter-spacing:-1px;max-width:900px">Launch your forex brokerage with grey label, white label or turnkey technology</div>'
                       '<div style="margin-top:34px;font-size:28px;color:#9fe9d9">MT4 and MT5 &nbsp;·&nbsp; CRM &nbsp;·&nbsp; Liquidity &nbsp;·&nbsp; Live in days</div></body>'.replace('@@LOGO@@', os.path.join(OUT, 'logo.svg')))
        pg.goto('file:///tmp/og.html'); pg.wait_for_timeout(400); pg.screenshot(path='/tmp/og.png')
        for size in (192, 512):
            pg2 = b.new_page(viewport={'width': size, 'height': size}); open('/tmp/ic.html','w').write('<body style="margin:0;background:transparent"><img src="file://%s" style="width:%dpx;height:%dpx;display:block"></body>' % (os.path.join(OUT, 'logo-mark.svg'), size, size)); pg2.goto('file:///tmp/ic.html')
            pg2.wait_for_timeout(300); pg2.screenshot(path='/tmp/ic%d.png' % size, omit_background=True); pg2.close()
        b.close()
    Image.open('/tmp/og.png').convert('RGB').save(os.path.join(OUT, 'og-image.webp'), quality=88, method=6)
    for size in (192, 512): Image.open('/tmp/ic%d.png' % size).convert('RGBA').save(os.path.join(OUT, 'icon-%d.webp' % size), quality=92, method=6)
    print(sorted(os.listdir(OUT)))
main()
