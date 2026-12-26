"""What the forest itself gives as shelter: outcrops of old slate rock with moss on them, and a spruce that the shells have thrown over, roots and all. Run: FF_SUMMER=1 "$BLENDER" -b --factory-startup -P tools/blender/eifel6.py -- && python tools/blender/apart.py eifel6_s"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eifel import *
def bed(b, seed, c, r, h, M, n=11, moss=True):
    """One bed of rock: a slab with a broken outline, steep sides that are cut back below, and a worn upper edge. c = middle of its underside, r = half length and half width."""
    q = random.Random(seed); A = [(i + q.uniform(-.3, .3)) * 2 * math.pi / n for i in range(n)]; O = [q.uniform(.84, 1.1) for _ in range(n)]; v = []
    def ring(z, k, wob): return [(c[0] + r[0] * k * O[i] * sp(math.cos(A[i])) + wob * nz(A[i] * 2.3 + seed, z * 3), c[1] + r[1] * k * O[i] * sp(math.sin(A[i])) + wob * nz(z * 3 + seed, A[i] * 2.1), c[2] + z + .05 * nz(A[i] * 1.7 + seed * .7, z)) for i in range(n)]
    sp = lambda t: math.copysign(abs(t) ** .72, t); zs = ((-.04, .97, .05), (h * .4, 1.0, .09), (h * .8, .985, .08), (h * .96, .94, .05)); [v.extend(ring(*z)) for z in zs]; f = [(j * n + a, j * n + (a + 1) % n, (j + 1) * n + (a + 1) % n, (j + 1) * n + a) for j in range(len(zs) - 1) for a in range(n)]; b.add(v, f, autouv(v, f), 'fels', False, M)
    e = v[-n:]; g = [(c[0] + (x - c[0]) * .55, c[1] + (y - c[1]) * .55, c[2] + h * 1.02 + .05 * nz(x * 2, y * 2)) for x, y, _ in e]; w = e + g + [(c[0], c[1], c[2] + h * 1.04)]; f = [(a, (a + 1) % n, n + (a + 1) % n, n + a) for a in range(n)] + [(n + a, n + (a + 1) % n, 2 * n) for a in range(n)]; b.add(w, f, autouv(w, f), 'moos' if moss else 'fels', True, M)
def stones(b, seed, spots):
    q = random.Random(seed); [rock(b, (x, y, r * .25), r, seed + i, (1.35, 1, .62), 'moos' if q.random() < .35 else 'fels', 7, 5) for i, (x, y, r) in enumerate(spots)]
def crag(name, seed, dip, beds, spots, sink):
    """Beds of slate that slant into the ground: broken edges on the high side, one mossy slope on the other. beds = (shift along, half length, half width, thickness), from below."""
    s = Set(name); b = MB(); q = random.Random(seed); M = T(0, 0, -sink, rx=dip, rz=q.uniform(-4, 4)); z = 0; B = []
    for i, (x, l, w, h) in enumerate(beds): y = q.uniform(-.1, .1) - .06 * i; bed(b, seed + i, (x, y, z), (l, w), h + .05, M, 14 if l > 1.5 else 10, i >= len(beds) - 2 or q.random() < .5); B.append(mbox(M, (x, y, z + h / 2), (l * .9, w * .9, h / 2))); z += h
    stones(b, seed + 30, spots); s.put(b, 'f', 'fixed', 'rock', B); return s
def felsen_a():
    """A man can stand behind its high end and kneel behind its low one. 5.2 m long."""
    return crag('felsen_a', 3, -31, ((.1, 2.5, 1.45, .62), (-.15, 2.35, 1.4, .5), (-.5, 1.95, 1.3, .55), (-.85, 1.4, 1.12, .46)), ((2.6, -1.3, .42), (1.5, -1.7, .28), (-2.4, -1.4, .36), (.2, -1.75, .2), (2.7, .9, .3)), .42)
def felsen_b():
    """Knee to chest high: something to kneel behind and shoot over. 3.6 m long."""
    return crag('felsen_b', 21, -24, ((0, 1.85, 1.2, .5), (.2, 1.6, 1.12, .42), (.5, 1.05, .95, .36)), ((-1.9, -.9, .36), (1.95, -.8, .3), (-.6, -1.4, .22), (1.0, 1.5, .24)), .3)
def windwurf():
    """A big spruce lying on its side. Its roots never went deep: they came up as one plate with the soil still in them. Trunk along +x, the plate at x = 0."""
    s = Set('windwurf'); b = MB(); q = random.Random(9); R = 1.42; n = 15; O = [q.uniform(.8, 1.12) for _ in range(n)]; K = T(0, 0, .98, ry=-7)
    # the plate: soil on the side that lay in the ground, roots and moss on the other
    P = lambda k, i, x: (x, math.cos(i * 6.283 / n) * R * k * O[i % n], max(-1.15, math.sin(i * 6.283 / n) * R * k * O[i % n])); rows = [(.16, .0, 0), (.24, .5, 1), (.12, .86, 1), (-.06, 1, 1), (-.27, .84, 1), (-.4, .46, 1), (-.44, 0, 0)]
    v, f, M_ = [], [], []; [v.extend([P(k, i, x + .06 * nz(i * 1.9, k * 5 + 3)) for i in range(n)]) for x, k, _ in rows]
    for j in range(len(rows) - 1):
        for i in range(n): i2 = (i + 1) % n; f.append((j * n + i, (j + 1) * n + i, (j + 1) * n + i2, j * n + i2)); M_.append('moos' if j < 2 and (i * 5 + j) % 4 else 'earth')
    for m in ('moos', 'earth'): g = [t for t, k in zip(f, M_) if k == m]; b.add(v, g, autouv(v, g), m, True, K)
    for i in range(13):
        a = i * 6.283 / 13 + q.uniform(-.15, .15); L = q.uniform(1.25, 1.95) * (.78 if math.sin(a) < -.3 else 1); c, d = math.cos(a), math.sin(a); r0 = q.uniform(.075, .13); w = q.uniform(-.25, .25); pts = [(.32, c * .22, d * .22), (.1 + q.uniform(-.05, .08), c * .75, d * .75), (-.08 + q.uniform(-.12, .1), c * 1.2 - d * w * .4, d * 1.2 + c * w * .4), (-.2 + q.uniform(-.3, .2), c * L - d * w, d * L + c * w)]
        for (p, e, ra, rb) in zip(pts, pts[1:], (r0, r0 * .8, r0 * .55), (r0 * .8, r0 * .55, r0 * .16)): taper(b, p, e, ra, rb, 'rinde', K, 5)
    # the trunk, down to where the shell broke it, and the stumps of its boughs
    ax = lambda x: (x, .05 * nz(x, 1), .98 - .062 * x); rad_ = lambda x: .37 - .021 * x + .16 * math.exp(-x * 2.4); X = [.05, .5, 1.2, 2.4, 3.8, 5.3, 6.9, 7.8]
    for x0, x1 in zip(X, X[1:]): taper(b, ax(x0), ax(x1), rad_(x0), rad_(x1), 'rinde', None, 10)
    for k in range(9): a = k * .7 + q.uniform(-.2, .2); r = rad_(7.8) * .72; o = (7.8, ax(7.8)[1] + math.cos(a) * r, ax(7.8)[2] + math.sin(a) * r); taper(b, o, (7.8 + q.uniform(.15, .75), o[1] + q.uniform(-.05, .05), o[2] + q.uniform(-.06, .08)), .075, .008, 'frisch', None, 4)
    cap = [ax(7.8)]; v = cap + [(7.79, cap[0][1] + math.cos(t * .628) * rad_(7.8), cap[0][2] + math.sin(t * .628) * rad_(7.8)) for t in range(10)]; f = [(0, 1 + t, 1 + (t + 1) % 10) for t in range(10)]; b.add(v, f, autouv(v, f), 'frisch', False)
    for k in range(17):
        x = 2.0 + k * .33 + q.uniform(-.1, .1); a = q.uniform(-.5, 3.64); o = ax(x); r = rad_(x) * .9; d = (.25, math.cos(a), math.sin(a)); L = q.uniform(.12, .75) if math.sin(a) > -.1 else .15; taper(b, (o[0], o[1] + d[1] * r, o[2] + d[2] * r), (o[0] + d[0] * L, o[1] + d[1] * (r + L), o[2] + d[2] * (r + L)), .034, .014, 'rinde', None, 4)
    # the hole it left, with loose earth round it
    pillow(b, -2.0, -.35, -1.5, 1.5, -.06, .2, mat='earth', seed=3); [rock(b, (x, y, .05), r, i + 70, (1.2, 1, .7), m, 6, 5) for i, (x, y, r, m) in enumerate(((-1.0, .9, .2, 'fels'), (-.7, -1.1, .16, 'fels'), (-1.6, -.4, .14, 'earth'), (-1.3, .2, .17, 'earth')))]
    B = [mbox(K, (-.12, 0, .1), (.26, 1.12, 1.1)), mbox(K, (-.12, 0, .2), (.24, 1.36, .62))]
    for x0, x1 in ((.2, 2.7), (2.7, 5.2), (5.2, 7.8)): m = (x0 + x1) / 2; B.append(mbox(T(m, 0, ax(m)[2], ry=3.55), (0, 0, 0), ((x1 - x0) / 2, rad_(m) * .88, rad_(m) * .9)))
    s.put(b, 'w', 'fixed', 'log', B); return s
def taper(b, p, e, r0, r1, mat, M=None, seg=6):
    """A round piece from p to e that gets thinner."""
    p, e = V(p), V(e); d = (e - p); L = d.length or 1e-6; d = d / L; u = d.cross(V((0, 0, 1)) if abs(d.z) < .9 else V((1, 0, 0))).normalized(); w = d.cross(u); v = [tuple(o + (u * math.cos(k * 6.283 / seg) + w * math.sin(k * 6.283 / seg)) * r) for o, r in ((p, r0), (e, r1)) for k in range(seg)]
    f = [(k, seg + k, seg + (k + 1) % seg, (k + 1) % seg) for k in range(seg)]; a = 6.283 * max(r0, r1) / seg; h = (p.x + p.y * 1.3 + p.z * .7); uv = [[(h, k * a), (h + L, k * a), (h + L, (k + 1) * a), (h, (k + 1) * a)] for k in range(seg)]; b.add(v, f, uv, mat, True, M)
if __name__ == '__main__': main('eifel6', [felsen_a, felsen_b, windwurf])
