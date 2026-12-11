"""Interlocking hexagon monogram (mint ribbons + silver bars) as an SVG fragment in a 64x64 box."""
import math
C = 32.0
def P(r, deg): a = math.radians(deg); return (C + r * math.cos(a), C + r * math.sin(a))
def lerp(a, b, t): return (a[0] + (b[0]-a[0])*t, a[1] + (b[1]-a[1])*t)
def pts(ps): return ' '.join('%.2f,%.2f' % p for p in ps)

def chevron(rot, R=30.5, T=8.0, t0=0.10, t1=0.84):
    """mint ribbon around one vertex of the hexagon: runs along two edges"""
    Ri = R - T / math.cos(math.radians(30))          # inner hex circumradius for band thickness T
    V = lambda r, k: P(r, -90 + 60 * k + rot)
    out = [lerp(V(R, 0), V(R, 1), t0), V(R, 1), lerp(V(R, 1), V(R, 2), t1)]
    inn = [lerp(V(Ri, 1), V(Ri, 2), t1), V(Ri, 1), lerp(V(Ri, 0), V(Ri, 1), t0)]
    return out + inn

def bar(rot, L=35.0, W=6.0, off=(-14.0, -14.0)):
    """silver bar pinwheeling in the middle"""
    x0, y0 = off
    ps = [(x0, y0), (x0 + L, y0), (x0 + L, y0 + W), (x0, y0 + W)]
    a = math.radians(rot); ca, sa = math.cos(a), math.sin(a)
    return [(C + x*ca - y*sa, C + x*sa + y*ca) for x, y in ps]

def mark(ink='#03110d', uid='m'):
    g = ['<defs>'
         '<linearGradient id="%sg" x1="8" y1="4" x2="56" y2="60" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#3dffdc"/><stop offset="1" stop-color="#05b58f"/></linearGradient>'
         '<linearGradient id="%ss" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#8f9f9d"/></linearGradient></defs>' % (uid, uid)]
    for k in range(3):
        g.append('<polygon points="%s" fill="url(#%sg)"/>' % (pts(chevron(120 * k)), uid))
    for k in range(3):
        g.append('<polygon points="%s" fill="url(#%ss)" stroke="%s" stroke-width="1.6" stroke-linejoin="round" paint-order="stroke"/>' % (pts(bar(120 * k + 0)), uid, ink))
    return ''.join(g)

if __name__ == '__main__':
    open('/tmp/mark_test.svg', 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="512" height="512"><rect width="64" height="64" fill="#03110d"/>%s</svg>' % mark())
