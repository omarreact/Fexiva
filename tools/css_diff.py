#!/usr/bin/env python3
"""Compare computed styles + geometry of two builds of the site (A = reference, B = candidate), element by element.
   python tools/css_diff.py http://localhost:8110 http://localhost:8112 [paths...]"""
import sys, json, collections
from playwright.sync_api import sync_playwright
A, B = sys.argv[1], sys.argv[2]
PATHS = sys.argv[3:] or ['/', '/forex-crm/kyc/', '/sitemap/', '/pricing/', '/contact/', '/faq/', '/blog/', '/forex-liquidity/', '/trading-platforms/', '/get-quote/']
WIDTHS = [1920, 1280, 1100, 991, 767, 479, 375]
JS = """() => { const out=[]; const els=document.querySelectorAll('body *');
 for(const e of els){ const cs=getComputedStyle(e); const r=e.getBoundingClientRect(); const o={t:e.tagName+'.'+(typeof e.className==='string'?e.className.split(' ')[0]:''),g:[Math.round(r.x*10)/10,Math.round(r.y*10)/10,Math.round(r.width*10)/10,Math.round(r.height*10)/10]};
  const s={}; for(let i=0;i<cs.length;i++){const p=cs[i]; s[p]=cs.getPropertyValue(p);} o.s=s; out.push(o);} return out; }"""
JSA = """() => Array.from(document.querySelectorAll('body *')).map(e=>{const cs=getComputedStyle(e);const o={};for(const p of ['animation-name','animation-duration','animation-timing-function','animation-iteration-count','animation-direction','animation-fill-mode','transition-property','transition-duration','transition-timing-function','transition-delay']) o['A:'+p]=cs.getPropertyValue(p); o['A:animation-delay']=cs.getPropertyValue('animation-delay'); return o;})"""
SKIP = {'perspective', 'offset-distance', 'stroke-dashoffset', 'transform', 'opacity', 'translate', 'rotate', 'scale', 'perspective-origin', 'transform-origin', 'will-change', 'visibility', 'filter'}  # set live by GSAP/IX
def norm(k, v):
    if k.startswith('--'): v = v.replace('"', "'").replace(' ', '')
    return v.replace('0px, rgb', '0%, rgb') if k == 'background-image' else v
def grab(pw_page, base, path, w):
    pw_page.set_viewport_size({'width': w, 'height': 900})
    pw_page.goto(base + path, wait_until='load'); pw_page.wait_for_timeout(1200)
    h = pw_page.evaluate('document.documentElement.scrollHeight')
    for y in range(0, h, 700): pw_page.evaluate('window.scrollTo(0,%d)' % y); pw_page.wait_for_timeout(60)
    pw_page.evaluate('window.scrollTo(0,0)'); pw_page.wait_for_timeout(1800)
    anim = pw_page.evaluate(JSA)
    pw_page.add_style_tag(content='*,*::before,*::after{animation-play-state:paused!important;animation-delay:0s!important;transition:none!important}')
    pw_page.wait_for_timeout(400)
    res = pw_page.evaluate(JS)
    for r, a in zip(res, anim): r['s'].update(a)
    return res
tot = collections.Counter(); ex = {}
with sync_playwright() as p:
    b = p.chromium.launch(); pa = b.new_page(); pb = b.new_page()
    for path in PATHS:
        for w in WIDTHS:
            ra, rb = grab(pa, A, path, w), grab(pb, B, path, w)
            if len(ra) != len(rb): print('COUNT', path, w, len(ra), len(rb)); continue
            nd = 0
            for i, (x, y) in enumerate(zip(ra, rb)):
                d = [k for k in x['s'] if k not in SKIP and norm(k, x['s'][k].replace(A,'')) != norm(k, y['s'].get(k, '').replace(B,''))]
                if any(abs(p - q) > 1.5 for p, q in zip(x['g'], y['g'])): d.append('GEOM')
                if d:
                    nd += 1
                    for k in d: tot[k] += 1; ex.setdefault(k, (path, w, x['t'], x['s'].get(k), y['s'].get(k) if k != 'GEOM' else (x['g'], y['g'])))
            print(path, w, 'elements', len(ra), 'differing', nd, flush=True)
print('PROPS', dict(tot.most_common(25)))
for k, v in list(ex.items())[:25]: print(k, v)
