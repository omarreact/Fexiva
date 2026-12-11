#!/usr/bin/env python3
"""Download the free Pexels photos named in photomap.py and save them as WebP into assets/images/photos/.
    hero  1000x750 (4:3)      band  1800x700 (wide)
Photos are free to use under the Pexels licence (no attribution needed; credits listed in IMAGES.md)."""
import io, os, subprocess, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import photomap as M
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'images', 'photos')
SRC = '/tmp/stock'

def fetch(i):
    p = os.path.join(SRC, '%d.jpg' % i)
    if not os.path.exists(p) or os.path.getsize(p) < 20000:
        os.makedirs(SRC, exist_ok=True)
        subprocess.run(['curl', '-s', '-m', '60', '-o', p, 'https://images.pexels.com/photos/%d/pexels-photo-%d.jpeg?auto=compress&cs=tinysrgb&w=2000' % (i, i)], check=True)
    return Image.open(p).convert('RGB')

def crop(im, w, h, fy=0.45):
    r = w / h; iw, ih = im.size
    if iw / ih > r: nw = int(ih * r); x = (iw - nw) // 2; box = (x, 0, x + nw, ih)
    else: nh = int(iw / r); y = int((ih - nh) * fy); box = (0, y, iw, y + nh)
    return im.crop(box).resize((w, h), Image.LANCZOS)

PEOPLE = {7433869, 1181396, 3184356, 8062306, 3182786, 1181406, 3184319, 8190832, 3183145}

def main():
    os.makedirs(OUT, exist_ok=True)
    need = set()
    for h, b in M.PAGES.values():
        need.add((h, 'hero'))
        if b: need.add((b, 'band'))
    for b in M.HOME_BANDS: need.add((b, 'band'))
    for i, kind in sorted(need):
        im = fetch(i)
        o = crop(im, 1000, 750, 0.3 if i in PEOPLE else 0.45) if kind == 'hero' else crop(im, 1800, 700, 0.12 if i in PEOPLE else 0.4)
        o.save(os.path.join(OUT, 'p%d-%s.webp' % (i, kind)), quality=78 if kind == 'hero' else 74, method=6)
    tot = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
    print(len(os.listdir(OUT)), 'webp files,', tot // 1024, 'KB')
    with open(os.path.join(os.path.dirname(OUT), '..', '..', '..', 'IMAGES.md'), 'w') as f:
        f.write('# Photo credits\n\nStock photos are from Pexels (https://www.pexels.com), free to use under the Pexels licence, converted to WebP by `tools/photos.py`.\n'
                'Each file is named `p<Pexels photo id>-hero|band.webp`; the photo page is https://www.pexels.com/photo/<id>/.\n\n')
        for i in sorted({i for i, _ in need}): f.write('- %d: %s\n' % (i, M.ALT[i]))

if __name__ == '__main__': main()
