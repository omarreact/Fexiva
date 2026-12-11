"""Post-build optimisation of site/: WOFF2 fonts, minified CSS and JS. Runs after slim.py (called from build.py)."""
import os, re, subprocess, glob
from fontTools.ttLib import TTFont
SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site')
BIN = os.environ.get('MIN_DIR', '/tmp/lh') + '/node_modules/.bin/'

def fonts():
    d = os.path.join(SITE, 'assets/fonts'); css = os.path.join(SITE, 'assets/css/style.css')
    for f in glob.glob(d + '/*.otf'):
        t = TTFont(f); t.flavor = 'woff2'; t.save(f[:-4] + '.woff2'); os.remove(f)
    s = open(css, encoding='utf-8').read()
    s = re.sub(r'url\("(\.\./fonts/switzer-[a-z]+)\.otf"\) format\("opentype"\)', r'url("\1.woff2") format("woff2")', s)
    open(css, 'w', encoding='utf-8').write(s)

def minify():
    for f in ('assets/css/style.css', 'assets/css/content.css'):
        p = os.path.join(SITE, f)
        subprocess.run([BIN + 'cleancss', '-O1', '-o', p, p], check=True)
    p = os.path.join(SITE, 'assets/js/content.js')
    subprocess.run([BIN + 'terser', p, '-c', '-m', '-o', p], check=True)

BOOT = ("gsap.registerPlugin(ScrollTrigger,SplitText);"
        "var lenis=new Lenis({smoothWheel:true,lerp:.1,wheelMultiplier:1,infinite:false});"
        "function raf(t){lenis.raf(t);requestAnimationFrame(raf)}requestAnimationFrame(raf);")
INL_GSAP = re.compile(r'<script type="text/javascript">gsap\.registerPlugin\(ScrollTrigger,SplitText\);</script>')
INL_LENIS = re.compile(r'<script>\s*const lenis = new Lenis\(\{.*?requestAnimationFrame\(raf\);\s*</script>', re.S)

def scripts():
    """scripts load deferred (in the same order) so they never block parsing; the two inline start-up scripts become assets/js/boot.js"""
    open(os.path.join(SITE, 'assets/js/boot.js'), 'w').write(BOOT)
    n = 0
    for f in glob.glob(SITE + '/**/*.html', recursive=True):
        h = open(f, encoding='utf-8').read()
        i = h.rfind('</main>')
        if i < 0: continue
        head, tail = h[:i], h[i:]
        m = re.search(r'src="((?:\.\./)*)assets/js/content\.js"', tail)
        if not m or not INL_GSAP.search(tail): continue
        pre = m.group(1)
        tail = INL_GSAP.sub('', tail); tail = INL_LENIS.sub('', tail)
        tail = re.sub(r'<script src="([^"]+)"( type="text/javascript")?></script>', lambda x: '<script src="%s" defer></script>' % x.group(1), tail)
        tail = tail.replace('<script src="%sassets/js/content.js" defer></script>' % pre, '<script src="%sassets/js/boot.js" defer></script><script src="%sassets/js/content.js" defer></script>' % (pre, pre))
        open(f, 'w', encoding='utf-8').write(head + tail); n += 1
    print('optimize: deferred scripts on %d pages' % n)

def main():
    before = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(os.path.join(SITE, 'assets')) for f in fs if f.endswith(('.css', '.js', '.otf', '.woff2')))
    fonts(); minify(); scripts()
    after = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(os.path.join(SITE, 'assets')) for f in fs if f.endswith(('.css', '.js', '.otf', '.woff2')))
    print('optimize: css/js/fonts %d KB -> %d KB' % (before // 1024, after // 1024))

if __name__ == '__main__': main()
