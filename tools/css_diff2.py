#!/usr/bin/env python3
"""Pseudo-element (::before/::after) and :hover checks between two builds.  python tools/css_diff2.py URL_A URL_B [paths]"""
import sys, re, glob, collections
from playwright.sync_api import sync_playwright
A, B = sys.argv[1], sys.argv[2]
PATHS = sys.argv[3:] or ['/', '/forex-crm/kyc/', '/sitemap/', '/pricing/']
PROPS = ['content','display','position','width','height','top','left','right','bottom','background-image','background-color','color','opacity','transform','border-top-color','border-top-width','box-shadow','margin-top','margin-left','padding-left','z-index','inset','font-size','text-decoration-line','list-style-type','mask-image','filter']
JSP = """(props) => Array.from(document.querySelectorAll('body *')).map(e=>{const o={};for(const ps of ['::before','::after','::marker']){const cs=getComputedStyle(e,ps);for(const p of props)o[ps+p]=cs.getPropertyValue(p)}return o})"""
JSH = """(props) => { const out=[]; const els=Array.from(document.querySelectorAll('a,button,li,.feature-card,.gl-link-card,.primary-button,.faq-item,.gl-sm-col,.gl-drop-link,.gl-dl-btn,.nav-link-item,.footer-link')).slice(0,70);
 return els.map((e,i)=>{ e.setAttribute('data-h',i); return i }) }"""
def load(pg, base, path, w):
    pg.set_viewport_size({'width': w, 'height': 900}); pg.goto(base + path, wait_until='load'); pg.wait_for_timeout(1500)
    pg.add_style_tag(content='*,*::before,*::after{animation-play-state:paused!important;animation-delay:0s!important;transition:none!important}'); pg.wait_for_timeout(300)
bad = collections.Counter(); ex = []
with sync_playwright() as p:
    b = p.chromium.launch(); pa = b.new_page(); pb = b.new_page()
    for path in PATHS:
        for w in (1280, 800, 375):
            load(pa, A, path, w); load(pb, B, path, w)
            ra, rb = pa.evaluate(JSP, PROPS), pb.evaluate(JSP, PROPS)
            n = 0
            for i, (x, y) in enumerate(zip(ra, rb)):
                for k in x:
                    if x[k].replace(A, '') != y[k].replace(B, ''):
                        n += 1; bad[k] += 1; ex.append((path, w, i, k, x[k], y[k]))
            # hover
            pa.evaluate(JSH, PROPS); pb.evaluate(JSH, PROPS)
            nh = 0
            if w == 1280:
                for i in range(70):
                    sa = pa.query_selector('[data-h="%d"]' % i); sb = pb.query_selector('[data-h="%d"]' % i)
                    if not sa or not sb: break
                    if not sa.is_visible(): continue
                    try: sa.hover(timeout=1200); sb.hover(timeout=1200)
                    except Exception: continue
                    pa.wait_for_timeout(30)
                    ca = pa.evaluate("e=>{const c=getComputedStyle(document.querySelector('[data-h=\"%d\"]'));return ['color','background-color','background-image','transform','border-top-color','box-shadow','opacity','text-decoration-line','padding-left'].map(p=>c.getPropertyValue(p)).join('|')}" % i, None)
                    cb = pb.evaluate("e=>{const c=getComputedStyle(document.querySelector('[data-h=\"%d\"]'));return ['color','background-color','background-image','transform','border-top-color','box-shadow','opacity','text-decoration-line','padding-left'].map(p=>c.getPropertyValue(p)).join('|')}" % i, None)
                    if ca.replace(A, '') != cb.replace(B, ''): nh += 1; ex.append((path, w, 'hover', i, ca[:120], cb[:120]))
            print(path, w, 'pseudo diffs', n, 'hover diffs', nh, flush=True)
print(dict(bad.most_common(10)))
for e in ex[:12]: print(e)
