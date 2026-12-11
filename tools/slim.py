#!/usr/bin/env python3
"""Strip code the built site never uses, with no change on screen.

    python tools/slim.py [site_dir]      (build.py runs this as its last step)

  * style.css / content.css : PurgeCSS removes rules for classes, ids and attributes that appear in no page and in no
    shipped script (classes the Webflow runtime or our scripts add at run time are kept because their names are in the JS),
    plus unused @keyframes, @font-face and custom properties.
  * <head> visibility rules from the Webflow export: kept only for the page-load / reveal attributes some page uses.
  * Files in assets/ that no page, stylesheet or script refers to are deleted (unused chunks, fonts, icons, images).
  * Inline counter script is dropped from pages that have no counter element.
Needs Node: run `npm i purgecss@6` once in any folder and set PURGECSS_DIR to that folder (default /tmp/purge).
"""
import json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'site')
PURGE_DIR = os.environ.get('PURGECSS_DIR', '/tmp/purge')

def walk(ext):
    for r, _, fs in os.walk(SITE):
        for f in fs:
            if f.endswith(ext): yield os.path.join(r, f)

def read(p): return open(p, encoding='utf-8', errors='ignore').read()

def kb(n): return '%.0f KB' % (n / 1024)

def css_purge():
    htmls = list(walk('.html'))
    scripts = [p for p in walk('.js')]
    jstext = ''.join(read(p) for p in scripts)
    inline = ''.join(re.findall(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', ''.join(read(p) for p in htmls), re.S))
    jswords = sorted(set(re.findall(r'[A-Za-z0-9_-]+', jstext + inline)))
    varnames = sorted(set(re.findall(r'--[A-Za-z0-9_-]+', jstext + inline + ''.join(read(p) for p in htmls))))
    out_total = 0
    for css in ('style.css', 'content.css'):
        p = os.path.join(SITE, 'assets', 'css', css)
        before = os.path.getsize(p)
        std = ['/^w-/', '/^w--/'] + [w for w in jswords if re.match(r'^[A-Za-z_-]', w)]   # every word in the shipped JS counts as used
        tmp = tempfile.mkdtemp(); cf = os.path.join(tmp, 'p.config.cjs')
        js = ("const {PurgeCSS}=require(%s);\n(async()=>{const std=%s.map(s=>s.startsWith('/')?new RegExp(s.slice(1,-1)):s);\n"
              "const r=await new PurgeCSS().purge({content:%s,css:[%s],keyframes:true,fontFace:false,variables:true,safelist:{standard:std,variables:%s}});\n"
              "require('fs').writeFileSync(%s,r[0].css);})();") % (
            json.dumps(os.path.join(PURGE_DIR, 'node_modules', 'purgecss')),
            json.dumps(std), json.dumps(htmls + scripts), json.dumps(p), json.dumps(varnames), json.dumps(p + '.out'))
        open(cf, 'w').write(js)
        subprocess.run(['node', cf], check=True)
        os.replace(p + '.out', p)
        after = os.path.getsize(p); out_total += before - after
        print('  %s: %s -> %s' % (css, kb(before), kb(after)))
    return out_total

def head_rules():
    pages = list(walk('.html'))
    allhtml = ''.join(read(p) for p in pages)
    m = re.search(r'<style>(html\.w-mod-js.*?)</style>', allhtml, re.S)
    if not m: return 0
    used_attr = lambda a: re.search(r'(?<![\w-])%s(?==|\s|>)' % re.escape(a), re.sub(r'<style>.*?</style>', '', allhtml, flags=re.S), re.I)
    rules = re.findall(r'html\.w-mod-js:not\(\.w-mod-ix3\):is\(\[([^\]]+)\]\)(?: \*)? ?\{[^}]*\}', m.group(1))
    keep = {a for a in set(rules) if used_attr(a)}
    def rebuild(style):
        body = ''.join('html.w-mod-js:not(.w-mod-ix3):is([%s]) {visibility: hidden !important;}html.w-mod-js:not(.w-mod-ix3):is([%s]) * {visibility: hidden !important;}' % (a, a) for a in sorted(keep, key=lambda a: [x for x in rules if True].index(a)))
        return '<style>' + body + '</style>'
    n = 0
    for p in pages:
        t = read(p); t2 = re.sub(r'<style>html\.w-mod-js.*?</style>', lambda _m: rebuild(_m.group(0)), t, count=1, flags=re.S)
        if t2 != t: open(p, 'w', encoding='utf-8').write(t2); n += len(t) - len(t2)
    print('  head visibility rules: kept %d of %d attributes' % (len(keep), len(set(rules))))
    return n

def counters():
    n = 0
    for p in walk('.html'):
        t = read(p)
        if 'data-counter' in re.sub(r'<script.*?</script>', '', t, flags=re.S): continue
        t2 = re.sub(r'<script>\s*window\.Webflow \|\|= \[\];\s*window\.Webflow\.push\(\(\) => \{\s*document\.querySelectorAll\("\[data-counter\]"\).*?</script>', '', t, count=1, flags=re.S)
        if t2 != t: open(p, 'w', encoding='utf-8').write(t2); n += len(t) - len(t2)
    return n

def files():
    refs = ''.join(read(p) for p in list(walk('.html')) + list(walk('.css')) + list(walk('.js')) + list(walk('.xml')))
    gone = []
    for sub in ('js', 'vendor', 'fonts', 'icons', 'images', 'favicon', 'css'):
        d = os.path.join(SITE, 'assets', sub)
        for r, _, fs in os.walk(d):
            for f in fs:
                if f not in refs:
                    full = os.path.join(r, f); gone.append((full, os.path.getsize(full))); os.remove(full)
    for r, ds, _ in os.walk(os.path.join(SITE, 'assets'), topdown=False):
        for d in ds:
            dp = os.path.join(r, d)
            if not os.listdir(dp): os.rmdir(dp)
    print('  unused files deleted: %d (%s)' % (len(gone), kb(sum(s for _, s in gone))))
    return gone

if __name__ == '__main__':
    print('slimming', SITE)
    css_purge(); head_rules(); counters(); files()
