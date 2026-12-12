"""Builds the two downloads linked from the sitemap banner into site/downloads/:
   greylabelforexnet-wordpress-theme.zip (the generated theme) and greylabelforexnet-html-website.zip (this site)."""
import os, re, shutil, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site'); DL = os.path.join(SITE, 'downloads')
THEME_ZIP = os.path.join(ROOT, 'wordpress-theme', 'greylabelforex.zip')
SM = os.path.join(SITE, 'sitemap', 'index.html')
size = lambda p: '%.1f MB' % (os.path.getsize(p) / 1e6)

def zip_site(dest):
    top = 'greylabelforexnet-website'
    if os.path.exists(dest): os.remove(dest)
    with zipfile.ZipFile(dest, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for r, ds, fs in os.walk(SITE):
            ds[:] = sorted(d for d in ds if not (r == SITE and d == 'downloads'))
            for f in sorted(fs):
                full = os.path.join(r, f); rel = os.path.relpath(full, SITE)
                if rel == 'vercel.json': continue
                z.write(full, os.path.join(top, rel))

def main():
    os.makedirs(DL, exist_ok=True)
    t = os.path.join(DL, 'greylabelforexnet-wordpress-theme.zip'); h = os.path.join(DL, 'greylabelforexnet-html-website.zip')
    shutil.copy(THEME_ZIP, t)
    page = open(SM, encoding='utf-8').read()
    # pass 1 with a placeholder-width size, pass 2 with the real one (the zip contains this page, so its size depends on the text)
    open(SM, 'w', encoding='utf-8').write(page.replace('@@SZ_THEME@@', size(t)).replace('@@SZ_HTML@@', '0.0 MB'))
    zip_site(h)
    open(SM, 'w', encoding='utf-8').write(page.replace('@@SZ_THEME@@', size(t)).replace('@@SZ_HTML@@', size(h)))
    zip_site(h)
    print('downloads: theme %s, html %s' % (size(t), size(h)))

if __name__ == '__main__': main()
