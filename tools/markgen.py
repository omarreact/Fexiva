"""GreyLabelForexNet monogram: interlocking mint ribbons and silver bars in a hexagon (from the Gemini concept),
rebuilt as clean vector shapes with a polished 3D finish (extrusion, bevelled two-tone faces, gloss, shadow).
Coordinates are in the concept's own 1560x1700 box; mark() scales them to a target height."""
import math
CEN = (775.0, 850.0)
BBOX = (95.0, 85.0, 1455.0, 1615.0)          # x0, y0, x1, y1 of the monogram
W = 150.0                                      # ribbon width (two strips of 75)

def _unit(a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy); return (dx/l, dy/l)
def _isect(p, u, q, v):
    det = u[0]*(-v[1]) - u[1]*(-v[0])
    t = ((q[0]-p[0])*(-v[1]) - (q[1]-p[1])*(-v[0])) / det
    return (p[0]+u[0]*t, p[1]+u[1]*t)

def offset_path(pts, d, cut0, cut1):
    """pts: outer polyline, offset by d towards the centre; cut0/cut1 = (point, dir) lines closing the ends (None = square)."""
    segs = []
    for a, b in zip(pts, pts[1:]):
        u = _unit(a, b); n = (-u[1], u[0]); m = ((a[0]+b[0])/2, (a[1]+b[1])/2)
        if n[0]*(CEN[0]-m[0]) + n[1]*(CEN[1]-m[1]) < 0: n = (-n[0], -n[1])
        segs.append(((a[0]+n[0]*d, a[1]+n[1]*d), u, n))
    out = []
    p0, u0, n0 = segs[0]
    c = cut0 or (pts[0], n0)
    out.append(_isect(p0, u0, c[0], c[1]))
    for (p, u, n), (q, v, m) in zip(segs, segs[1:]): out.append(_isect(p, u, q, v))
    pl, ul, nl = segs[-1]
    c = cut1 or (pts[-1], nl)
    out.append(_isect(pl, ul, c[0], c[1]))
    return out

def strip(pts, d0, d1, cut0=None, cut1=None):
    a = offset_path(pts, d0, cut0, cut1); b = offset_path(pts, d1, cut0, cut1)
    return a + b[::-1]

V = (0, 1)
S = 0.5774
# (outer polyline, start cut, end cut)  cut = (point, direction)
MINT = {
 'A': ([(340, 335), (97, 470), (97, 905), (585, 1187)], ((340, 0), V), None),
 'B': ([(97, 960), (97, 1210), (500, 1447), (985, 1167)], ((97, 960), (1, 0.6)), ((985, 0), V)),
 'C': ([(780, 775), (1075, 588), (1452, 805), (1452, 1215), (1215, 1352)], ((780, 0), V), ((1215, 0), V)),
 'D': ([(572, 195), (775, 85), (985, 205)], ((572, 0), V), None),
 'E': ([(545, 1475), (775, 1608), (985, 1485)], None, ((985, 0), V)),
}
SILVER = {
 'S2': ([(575, 515), (1055, 242), (1452, 465), (1452, 742)], ((575, 0), V), ((1310, 660), (1, 0.58))),
}
def build():
    P = {}
    for k, (pts, c0, c1) in MINT.items():
        P[k] = dict(kind='mint', light=strip(pts, 0, W/2, c0, c1), dark=strip(pts, W/2, W, c0, c1))
    for k, (pts, c0, c1) in SILVER.items():
        P[k] = dict(kind='silver', light=strip(pts, 0, W/2, c0, c1), dark=strip(pts, W/2, W, c0, c1))
    # vertical silver bars (S1 dark left / light right, S3 light left / dark right)
    P['S1'] = dict(kind='silver', dark=[(388, 300), (458, 262), (458, 897), (388, 860)], light=[(458, 262), (522, 225), (522, 935), (458, 897)])
    P['S3'] = dict(kind='silver', light=[(1030, 800), (1098, 838), (1098, 1428), (1030, 1465)], dark=[(1098, 838), (1165, 860), (1165, 1390), (1098, 1428)])
    P['F'] = dict(kind='mint', dark=[(830, 578), (952, 507), (1085, 583), (1000, 630), (945, 652)], light=[])
    return P

def pts(ps): return ' '.join('%.1f,%.1f' % p for p in ps)

DARK_BG = dict(
    mint_l=('#b6ffe9', '#3df2b8', '#0fd391'), mint_d=('#19c796', '#0a9a73', '#056348'), mint_x='#04372a',
    sil_l=('#ffffff', '#e4ebee', '#aeb9bf'), sil_d=('#c3ccd1', '#8d9aa2', '#5f6c74'), sil_x='#3d474d', shadow='#000', gloss=.5)
LIGHT_BG = dict(
    mint_l=('#7cf5cf', '#1fd9a3', '#07b585'), mint_d=('#0fae85', '#07896a', '#035a44'), mint_x='#03402f',
    sil_l=('#a9b6bd', '#74838b', '#4d5a62'), sil_d=('#6c7a82', '#4a565d', '#2e383e'), sil_x='#1c2327', shadow='#06201b', gloss=.35)

def mark(pal=DARK_BG, uid='m', glow=False):
    """SVG fragment in the concept's 1560x1700 box."""
    P = build()
    def grad(name, c):
        return ('<linearGradient id="%s%s" gradientUnits="userSpaceOnUse" x1="150" y1="90" x2="1400" y2="1600"><stop offset="0" stop-color="%s"/><stop offset=".5" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>' % (uid, name, c[0], c[1], c[2]))
    d = ['<defs>', grad('ml', pal['mint_l']), grad('md', pal['mint_d']), grad('sl', pal['sil_l']), grad('sd', pal['sil_d']),
         '<linearGradient id="%sgl" gradientUnits="userSpaceOnUse" x1="200" y1="1500" x2="1300" y2="150"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".42" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity="%.2f"/><stop offset=".58" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>' % (uid, pal['gloss']),
         '<radialGradient id="%ssp" gradientUnits="userSpaceOnUse" cx="420" cy="330" r="620"><stop offset="0" stop-color="#fff" stop-opacity=".38"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>' % uid,
         '<radialGradient id="%sgw" gradientUnits="userSpaceOnUse" cx="775" cy="850" r="900"><stop offset="0" stop-color="#29ffd4" stop-opacity=".42"/><stop offset="1" stop-color="#29ffd4" stop-opacity="0"/></radialGradient>' % uid,
         '<filter id="%sbl" x="-20%%" y="-20%%" width="140%%" height="140%%"><feGaussianBlur stdDeviation="26"/></filter>' % uid,
         '<clipPath id="%scp">%s</clipPath>' % (uid, ''.join('<polygon points="%s"/>' % pts(p[f]) for p in P.values() for f in ('dark', 'light') if p[f])),
         '</defs>']
    g = []
    if glow: g.append('<circle cx="775" cy="850" r="900" fill="url(#%sgw)"/>' % uid)
    sil = ''.join('<polygon points="%s"/>' % pts(p[f]) for p in P.values() for f in ('dark', 'light') if p[f])
    g.append('<g filter="url(#%sbl)" opacity=".55" transform="translate(14 64)" fill="%s">%s</g>' % (uid, pal['shadow'], sil))
    # extrusion: stacked copies sliding down and right
    steps = 14
    for k in range(steps, 0, -1):
        dx, dy = k * 0.8, k * 2.1
        for key, p in P.items():
            col = pal['mint_x'] if p['kind'] == 'mint' else pal['sil_x']
            for f in ('dark', 'light'):
                if p[f]: g.append('<polygon points="%s" fill="%s" transform="translate(%.1f %.1f)"/>' % (pts(p[f]), col, dx, dy))
    for key, p in P.items():
        pre = 'm' if p['kind'] == 'mint' else 's'
        for f, fc in (('dark', 'd'), ('light', 'l')):
            if p[f]: g.append('<polygon points="%s" fill="url(#%s%s%s)" stroke="%s" stroke-opacity=".55" stroke-width="3" stroke-linejoin="miter"/>' % (pts(p[f]), uid, pre, fc, '#ffffff' if f == 'light' else '#000000'))
    g.append('<g clip-path="url(#%scp)"><rect x="0" y="0" width="1560" height="1700" fill="url(#%ssp)"/><rect x="0" y="0" width="1560" height="1700" fill="url(#%sgl)"/></g>' % (uid, uid, uid))
    return ''.join(d + g)

if __name__ == '__main__':
    open('/tmp/mark_test.svg', 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1560 1700" width="780" height="850"><rect width="1560" height="1700" fill="#050c0a"/>%s</svg>' % mark(glow=True))
