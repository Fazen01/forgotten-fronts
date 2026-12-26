"""The island kit: palm-leaf roofs, plaited walls, poles, and the huts of the village. Run: FF_SUMMER=1 tools/blender/build.sh saari.py maja_a maja_b ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from laiva import *
from yard44 import pole, ONE
from kit44 import clip, across, area
SK = {'star': (0, 0, 256, 256), 'red': (256, 0, 512, 256), 'star2': (512, 0, 640, 128), 'dash': (640, 0, 1024, 128), 'radio_us': (512, 128, 768, 256), 'radio_jp': (768, 128, 1024, 256), 'us0': (0, 256, 256, 384), 'us1': (256, 256, 512, 384), 'us2': (512, 256, 768, 384), 'us3': (768, 256, 1024, 384), 'henderson': (0, 384, 512, 480), 'water': (512, 384, 768, 432), 'mess': (768, 384, 1024, 432), 'cp': (512, 432, 768, 480), 'beach': (768, 432, 1024, 480), 'keepout': (512, 480, 768, 528), 'nofire': (768, 480, 1024, 528), 'arm0': (0, 480, 256, 528), 'arm1': (256, 480, 512, 528), 'arm2': (0, 528, 256, 576), 'arm3': (256, 528, 512, 576), 'j0': (512, 528, 640, 784), 'j1': (640, 528, 768, 784), 'j2': (768, 528, 896, 784), 'j3': (896, 528, 1024, 784), 'map': (0, 576, 384, 832), 'orders': (384, 576, 512, 832), 'lid': (0, 832, 128, 960), 'cards': (128, 832, 256, 960), 'cot': (256, 832, 512, 960), 'dash2': (512, 784, 768, 912), 'net': (768, 784, 1024, 912)}
def sk(b, k, c, w, h, M=None): sign(b, SK[k], c, w, h, M, 'saarikyltit')
def disc(b, k, r, M, seg=24, inset=0.0, dome=None):
    """Round picture lying flat, facing +z of M. dome(x, y) = how far it stands off, to follow a curved skin."""
    x0, y0, x1, y1 = SK[k]; f = dome or (lambda x, y: 0); P = [(r * q * math.cos(a), r * q * math.sin(a)) for q in (1, .5) for a in np.arange(seg) * 2 * math.pi / seg] + [(0, 0)]; uv = lambda p: (((x0 + x1) / 2 + p[0] / r * ((x1 - x0) / 2 - 1)) / 1024, 1 - ((y0 + y1) / 2 - p[1] / r * ((y1 - y0) / 2 - 1)) / 1024); F = [(k_, (k_ + 1) % seg, seg + (k_ + 1) % seg, seg + k_) for k_ in range(seg)] + [(seg + k_, seg + (k_ + 1) % seg, 2 * seg) for k_ in range(seg)]; b.add([(x, y, f(x, y)) for x, y in P], F, [[uv(P[i]) for i in q] for q in F], 'saarikyltit', False, M)
# ------------------------------------------------------------------ thatch
def bil(c, u, v): return tuple((c[0][k] * (1 - u) + c[1][k] * u) * (1 - v) + (c[3][k] * (1 - u) + c[2][k] * u) * v for k in range(2))
def fringe(b, M, p, q, th, down, seed, mat='olki', step=.12, long=(.10, .30), zt=None):
    """Ragged ends of leaves hanging from the lower edge p-q of a roof."""
    r = random.Random(seed); L = math.dist(p, q); n = max(2, round(L / step)); X = [k / n for k in range(n + 1)]
    for k in range(n):
        a, e = X[k], X[k + 1]; P = lambda t, z: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z); l = r.uniform(*long) * (1.5 if r.random() < .12 else 1); m = a + (e - a) * r.uniform(.2, .8); tip = V(P(m, th * .45)) + down * l; v = [P(a, th), P(e, th), P(a, 0), P(e, 0), tip[:]]; u0 = p[0] + (q[0] - p[0]) * a + seed * .13; w = (e - a) * L
        b.add(v, [(1, 0, 4), (2, 3, 4), (0, 2, 4), (3, 1, 4)], [[(u0 + w, 0), (u0, 0), (u0 + w / 2, -l)], [(u0, 0), (u0 + w, 0), (u0 + w / 2, -l)], [(u0, 0), (u0 + .03, 0), (u0, -l)], [(u0, 0), (u0 + .03, 0), (u0, -l)]], mat, False, M)
def thatch(s, id, M, poly, nx=3, nj=2, th=.17, seed=0, hp=46, rafter=.72, edges=True, long=(.10, .30), mat='olki', hangs=True):
    """One slope of a palm-leaf roof. poly: four corners seen from above, starting bottom left, bottom edge first. M: x along the eave, y up the slope, z out of the roof."""
    NX, NY = max(2, round(max(math.dist(poly[0], poly[1]), math.dist(poly[2], poly[3])) / nx / .5)), max(2, round(max(math.dist(poly[1], poly[2]), math.dist(poly[0], poly[3])) / nj / .42))  # the same steps in every part, so that their edges meet
    down = (M.to_3x3().inverted() @ V((0, 0, -1))); q = random.Random(seed); bump = lambda x, y: .035 * nz(x * 1.3 + seed, y * 1.9 + seed * .7) + .018 * nz(x * 4.1, y * 3.3 + seed)
    for i in range(nx):
        for j in range(nj):
            c = [bil(poly, i / nx, j / nj), bil(poly, (i + 1) / nx, j / nj), bil(poly, (i + 1) / nx, (j + 1) / nj), bil(poly, i / nx, (j + 1) / nj)]; Lx = max(math.dist(c[0], c[1]), math.dist(c[2], c[3])); Ly = max(math.dist(c[1], c[2]), math.dist(c[0], c[3])); mx, my = NX, NY; ok, hurt, both = MB(), MB(), MB(); uvf = lambda p: (p[0], p[1])
            top = [[bil(c, a / mx, d / my) for a in range(mx + 1)] for d in range(my + 1)]; ed = lambda d, a: (j == 0 and d == 0)
            v = [(*p, th + bump(*p) - (.05 if ed(d, a) else 0)) for d, r_ in enumerate(top) for a, p in enumerate(r_)]; f = [(d * (mx + 1) + a, d * (mx + 1) + a + 1, (d + 1) * (mx + 1) + a + 1, (d + 1) * (mx + 1) + a) for d in range(my) for a in range(mx)]; f = [g for g in f if math.dist(v[g[2]], v[g[3]]) + math.dist(v[g[0]], v[g[1]]) > .05]; ok.add(v, f, [[(v[k][0], v[k][1]) for k in g] for g in f], mat, True, M)
            quad(ok, [(*c[3], 0), (*c[2], 0), (*c[1], 0), (*c[0], 0)], 'olkiv', M, [c[3], c[2], c[1], c[0]], 1.2)
            # broken: a ragged hole right through
            cx, cy = bil(c, q.uniform(.42, .58), q.uniform(.42, .58)); R_ = min(Lx, Ly) * .34; n = 14; A = sorted({(k + .5) * 2 * math.pi / n for k in range(n)} | {math.atan2(p[1] - cy, p[0] - cx) % (2 * math.pi) for p in c}); ring, rim = [], []
            for a in A:
                dx, dy = math.cos(a), math.sin(a); t = 1e9
                for k in range(4):
                    p, e = c[k], c[(k + 1) % 4]; ex, ey = e[0] - p[0], e[1] - p[1]; den = dx * ey - dy * ex
                    if abs(den) < 1e-9: continue
                    w = ((p[0] - cx) * ey - (p[1] - cy) * ex) / den; g = ((p[0] - cx) * dy - (p[1] - cy) * dx) / den
                    if w > 0 and -1e-6 < g < 1 + 1e-6: t = min(t, w)
                r = min(R_ * q.uniform(.55, 1.25), t * .8); rim.append((cx + dx * t, cy + dy * t)); ring.append((cx + dx * r, cy + dy * r))
            m = len(A)
            for k in range(m):
                k2 = (k + 1) % m; P = [rim[k], rim[k2], ring[k2], ring[k]]; hurt.add([(*p, th + bump(*p)) for p in P], [(0, 1, 2, 3)], [P], mat, True, M); hurt.add([(*p, 0) for p in P], [(3, 2, 1, 0)], [P[::-1]], 'olkiv', False, M); a, e = ring[k], ring[k2]; tip = ((a[0] + e[0]) / 2 * .8 + cx * .2 + q.uniform(-.1, .1), (a[1] + e[1]) / 2 * .8 + cy * .2); hurt.add([(*a, th), (*e, th), (*e, 0), (*a, 0), (*tip, th * .3)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [[(0, 0), (.2, 0), (.1, .25)]] * 4, mat, False, M)
            # sides that meet the air
            for k, on in ((0, j == 0), (1, i == nx - 1 and edges), (2, j == nj - 1), (3, i == 0 and edges)):
                p, e = c[k], c[(k + 1) % 4]
                if math.dist(p, e) < .06: continue
                l = math.dist(p, e); w = NX if k in (0, 2) else NY; Pt = lambda a: (p[0] + (e[0] - p[0]) * a, p[1] + (e[1] - p[1]) * a); hi = lambda a: th + bump(*Pt(a)) - (.05 if j == 0 and (k == 0 or (k == 1 and a == 0) or (k == 3 and a == 1)) else 0); [both.add([(*Pt(a), z) for a, z in ((g / w, 0), ((g + 1) / w, 0), ((g + 1) / w, hi((g + 1) / w)), (g / w, hi(g / w)))], [(0, 1, 2, 3)], [[(0, 0), (.14, 0), (.14, .4), (0, .4)]], 'olkiv', False, M) for g in range(w)]
                if k == 0 and j == 0: fringe(both, M, p, e, th - .05, down, seed * 7 + i, mat, long=long)
                elif on and k in (1, 3) and hangs: fringe(both, M, p, e, th, down, seed * 11 + j + k, mat, .2, (.05, .16))
            # bamboo below: rafters up the slope, laths across
            for k in range(max(1, round(Lx / rafter))):
                t = (k + .5) / max(1, round(Lx / rafter)); a, e = bil(c, t, 0), bil(c, t, 1); both.tube([(*a, -.035), (*e, -.035)], .034, 'bambu', 5, caps=j == 0, M=M)
            for k in range(max(1, round(Ly / .8))): t = (k + .4) / max(1, round(Ly / .8)); a, e = bil(c, 0, t), bil(c, 1, t); (math.dist(a, e) > .3) and both.tube([(*a, -.085), (*e, -.085)], .022, 'bambu', 4, caps=False, M=M)
            h = 1 if abs(c[0][0] - c[3][0]) + abs(c[1][0] - c[2][0]) < .12 else 3; bx = []
            for k in range(h): y = (k + .5) / h; a, e = bil(c, 0, y), bil(c, 1, y); d = math.dist(bil(c, .5, 0), bil(c, .5, 1)) / h; (e[0] - a[0] > .08) and bx.append(mbox(M, ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2, th * .5), ((e[0] - a[0]) / 2, d / 2, th * .5)))
            for b, st in ((ok, 'ok'), (hurt, 'hurt'), (both, 'both')): s.put(b, f'{id}{i}{j}', 'roof', 'hay', bx, st, hp=hp)
def ridge(s, id, p, q, seed=0, w=.52, th=.16, part=2.2, pitch=42, ties=True):
    """Leaves folded over the ridge, held by crossed sticks."""
    M = along(p, q); L = math.dist(p, q); n = max(1, round(L / part)); c, t = math.cos(rad(pitch)), math.sin(rad(pitch)); r = random.Random(seed)
    for i in range(n):
        a, e = L * i / n, L * (i + 1) / n; m = max(2, round((e - a) / .45)); b = MB(); prof = [(-w * c, -w * t), (-w * c * .5, -w * t * .46), (0, .04), (w * c * .5, -w * t * .46), (w * c, -w * t)]; X = [a + (e - a) * k / m for k in range(m + 1)]; v = [(x, y, z + th + .02 * nz(x * 2.3 + seed, y * 3)) for x in X for y, z in prof]; f = [(k * 5 + g, (k + 1) * 5 + g, (k + 1) * 5 + g + 1, k * 5 + g + 1) for k in range(m) for g in range(4)]; U = [(v[k][0], (k % 5 - 2) * -w * .5) for k in range(len(v))]; b.add(v, f, [[(U[k][0], -abs(U[k][1])) for k in g] for g in f], 'olki', True, M)
        for sg in (-1, 1): D_ = V((0, sg * c, -t)); fringe(b, M @ Matrix(((-sg, 0, 0, 0), (0, sg * c, sg * t, 0), (0, -t, c, 0), (0, 0, 0, 1))) if False else M, (e if sg < 0 else a, sg * w * c), (a if sg < 0 else e, sg * w * c), 0, V((0, sg * c * .7, -t)), seed + i * 3 + sg, 'olki', .14, (.08, .22)) if False else None
        for sg in (-1, 1):
            for k in range(m * 3):
                x0, x1 = a + (e - a) * k / (m * 3), a + (e - a) * (k + 1) / (m * 3); l = r.uniform(.08, .24); y0, z0 = sg * w * c, -w * t + th; tip = ((x0 + x1) / 2 + r.uniform(-.04, .04), y0 + sg * l * c, z0 - l * t - .02); g = [(x0, y0, z0 + .012), (x1, y0, z0 + .012), tip, (x0, y0, z0 - .05), (x1, y0, z0 - .05)]; F_ = [(0, 1, 2), (4, 3, 2)] if sg < 0 else [(1, 0, 2), (3, 4, 2)]; b.add(g, F_, [[(x0, 0), (x1, 0), (x0, -l)]] * 2, 'olki', False, M)
        if ties:
            for x in np.arange(a + .4, e, .95): [b.tube([(x + sg * .02, sg * w * c * 1.12, -w * t * 1.12 + th + .05), (x + sg * .02, 0, th + .07), (x + sg * .02, -sg * .22, th + .30)], [.02, .022, .014], 'bambu', 5, M=M) for sg in (-1, 1)]
        b.tube([(a, 0, -.07), (e, 0, -.07)], .055, 'bambu', 6, caps=i in (0, n - 1), M=M); s.put(b, f'{id}{i}', 'beam', 'hay', [mbox(M, ((a + e) / 2, 0, .02), ((e - a) / 2, .16, .12))], hp=60)
def leafroof(s, W, D, top, pitch, ov=.6, ovx=.5, out=.35, nx=4, nj=2, seed=0, id='r', th=.17, x0=None, x1=None):
    """Gable roof along x whose ridge reaches out further than the eaves."""
    c, t = math.cos(rad(pitch)), math.tan(rad(pitch)); X0, X1 = (x0 if x0 is not None else -W / 2 - ovx), (x1 if x1 is not None else W / 2 + ovx); L = (D / 2 + ov) / c; zr = top + D / 2 * t + .06
    for k, d in enumerate('sn'):
        a, e = (X0, X1) if d == 's' else (-X1, -X0); thatch(s, id + d, slopeN(d, W, D, top, pitch, ov), [(a, 0), (e, 0), (e + out, L), (a - out, L)], nx, nj, th, seed + k * 5)
    ridge(s, id + 'top', (X0 - out - .05, 0, zr + .02), (X1 + out + .05, 0, zr + .02), seed, pitch=pitch); return zr
def leafhip(s, W, D, top, pitch, ov=.6, nx=4, nj=2, seed=0, id='r', cut=.62):
    """Hipped roof with small open gables at the ends of the ridge."""
    c, t = math.cos(rad(pitch)), math.tan(rad(pitch)); X, Y = W / 2 + ov, D / 2 + ov; L = Y / c; zr = top + D / 2 * t + .06; k = cut
    for i, d in enumerate('sn'): thatch(s, id + d, slopeN(d, W, D, top, pitch, ov), [(-X, 0), (X, 0), (X - Y * k, L), (Y * k - X, L)], nx, nj, seed=seed + i * 5, edges=False)
    for i, d in enumerate('ew'): thatch(s, id + d, slopeN(d, W, D, top, pitch, ov), [(-Y, 0), (Y, 0), (Y * (1 - k), L * k), (-Y * (1 - k), L * k)], 2, 1, seed=seed + 11 + i, edges=False)
    for i, sx in enumerate((-1, 1)):  # plaited triangle under the end of the ridge
        x = sx * (X - Y * k - .12); z0 = top - ov * t + Y * k * t + .02; h = Y * (1 - k); b = MB(); P = [(x, -h, z0), (x, h, z0), (x, 0, zr)]; P = P if sx > 0 else P[::-1]; b.add(P, [(0, 1, 2)], [[(p[1], p[2]) for p in P]], 'punos'); P = [(p[0] - sx * .04, p[1], p[2]) for p in P[::-1]]; b.add(P, [(0, 1, 2)], [[(p[1], p[2]) for p in P]], 'punos'); s.put(b, f'{id}tri{i}', 'panel', 'wood', [box(x, 0, z0 + (zr - z0) * .35, .03, h * .6, (zr - z0) * .35)], hp=14)
    ridge(s, id + 'top', (Y * k - X - .1, 0, zr + .02), (X - Y * k + .1, 0, zr + .02), seed, pitch=pitch)
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        z0 = top - ov * t + .06; p, q = V((sx * X, sy * Y, z0)), V((sx * (X - Y * k), sy * Y * (1 - k), z0 + Y * k * t)); ridge(s, f'{id}hip{i}', p[:], q[:], seed + i, .34, .15, 1.6, pitch * .78, False)
    return zr
# ------------------------------------------------------------------ plaited walls
def wpanel(s, id, M, x0, x1, z0, top, holes, out, inn, th=.05, kind='wall', mat='wood', hp=None, ends=(False, False), seed=0, **_):
    """Piece of a plaited wall in a frame of poles. Broken: the mat has torn open and its ends stick out."""
    q = random.Random(seed); f = top if callable(top) else (lambda x: top); h = th / 2; ok, hurt, both = MB(), MB(), MB(); hs = [g for g in holes if g[1] > x0 and g[0] < x1]; bx = []
    for a, e, za, ze, ta, te in cutrect(x0, x1, z0, f, hs):
        quad(ok, [(a, -h, za), (e, -h, ze), (e, -h, te), (a, -h, ta)], out, M, cell=.8); quad(ok, [(e, h, ze), (a, h, za), (a, h, ta), (e, h, te)], inn, M, cell=.5); t = (ta + te) / 2; bx.append(mbox(M, ((a + e) / 2, 0, (za + t) / 2), ((e - a) / 2, max(h, .03), max(.03, (t - za) / 2))))
        # broken
        w, hh = e - a, t - za
        if w < .5 or hh < .5: quad(hurt, [(a, -h, za), (e, -h, ze), (e, -h, te), (a, -h, ta)], out, M, cell=2); quad(hurt, [(e, h, ze), (a, h, za), (a, h, ta), (e, h, te)], inn, M, cell=2); continue
        cx, cz = a + w * q.uniform(.4, .6), za + hh * q.uniform(.42, .6); C4 = [(a, za), (e, ze), (e, te), (a, ta)]; A = sorted({(k + q.uniform(.2, .8)) * 2 * math.pi / 12 for k in range(12)} | {math.atan2(p[1] - cz, p[0] - cx) % (2 * math.pi) for p in C4}); rim, ring = [], []
        for g in A:
            dx, dz = math.cos(g), math.sin(g); tt = min((((e if dx > 0 else a) - cx) / dx) if abs(dx) > 1e-6 else 1e9, (((t if dz > 0 else za) - cz) / dz) if abs(dz) > 1e-6 else 1e9); r = min(w, hh) * .38 * q.uniform(.6, 1.2); rim.append((cx + dx * tt, cz + dz * tt)); ring.append((cx + dx * min(r, tt * .85), cz + dz * min(r, tt * .85)))
        for k in range(len(A)):
            k2 = (k + 1) % len(A); P = [rim[k], rim[k2], ring[k2], ring[k]]; hurt.add([(p[0], -h, p[1]) for p in P], [(0, 1, 2, 3)], [P], out, False, M); hurt.add([(p[0], h, p[1]) for p in P], [(3, 2, 1, 0)], [P[::-1]], inn, False, M); m = ((ring[k][0] + ring[k2][0]) / 2, (ring[k][1] + ring[k2][1]) / 2); u = q.uniform(.1, .4); tip = (m[0] + (cx - m[0]) * u, q.uniform(-.14, .14), m[1] + (cz - m[1]) * u); hurt.add([(ring[k][0], -h, ring[k][1]), (ring[k2][0], -h, ring[k2][1]), tip], [(0, 1, 2), (2, 1, 0)], [[ring[k], ring[k2], m], [m, ring[k2], ring[k]]], out, False, M)
    zt = min(f(x0 + .02), f(x1 - .02)); cuts = sorted([(max(x0, g[0]), min(x1, g[1]), g[2], g[3]) for g in hs])
    for z, r in ((z0 + .06, .03), (z0 + (zt - z0) * .5, .022), (zt - .05, .03)):  # poles across, on both sides
        x = x0
        for a, e, c, d in cuts + [(x1, x1, -9, 99)]:
            if c < z < d:
                if a - x > .1: both.tube([(x, -h - r * .8, z), (a, -h - r * .8, z)], r, 'bambu', 5, caps=False, M=M); both.tube([(x, h + r * .8, z), (a, h + r * .8, z)], r * .8, 'bambu', 4, caps=False, M=M)
                x = e
    for a, e, c, d in cuts:  # frame of an opening
        for x in (a, e):
            if x0 < x < x1: both.tube([(x, 0, max(z0, c)), (x, 0, min(f(x), d))], .036, 'bambu', 5, M=M)
        for z in (c, d):
            if z0 < z < zt: both.tube([(a - .05, 0, z), (e + .05, 0, z)], .034, 'bambu', 5, M=M)
    for b, st in ((ok, 'ok'), (hurt, 'hurt'), (both, 'both')): s.put(b, id, kind, mat, bx, st, hp=hp or 22)
def wwall(s, id, M, L, z0, z1, wins=(), doors=(), seed=0, step=1.5, top=None, zs=None, out='punos', inn='punos', levels=2, hp=22): return wall(s, id, M, L, z0, z1, wins, doors, out=out, inn=inn, th=.05, step=step, levels=levels, top=top, trim=None, frames=False, make=wpanel, seed=seed, mat='wood', hp=hp, zs=zs)
def wgable(s, id, M, D, z0, pitch, seed=0, wins=()):
    """Plaited triangle above an end wall."""
    t = math.tan(rad(pitch)); wall(s, id, M, D, z0, z0 + D / 2 * t, wins, (), out='punos', inn='punos', th=.05, step=1.6, levels=1, top=lambda x: z0 + .03 + min(x, D - x) * t, trim=None, frames=False, make=wpanel, seed=seed, mat='wood', hp=18)
def flap(s, id, M, x, w, z0, z1, open_=58, mat='punos'):
    """Shutter of leaves hinged at the top, propped open with a stick."""
    b = MB(); H = z1 - z0 + .08; F = M @ T(x, -.05, z1 + .03, rx=-open_); quad(b, [(-w / 2 - .06, 0, -H), (w / 2 + .06, 0, -H), (w / 2 + .06, 0, 0), (-w / 2 - .06, 0, 0)], mat, F, cell=2); quad(b, [(w / 2 + .06, .02, -H), (-w / 2 - .06, .02, -H), (-w / 2 - .06, .02, 0), (w / 2 + .06, .02, 0)], mat, F, cell=2); [b.tube([(sx * (w / 2 + .04), .01, -H), (sx * (w / 2 + .04), .01, .02)], .018, 'bambu', 4, M=F) for sx in (-1, 1)]; [b.tube([(-w / 2 - .08, .01, z), (w / 2 + .08, .01, z)], .018, 'bambu', 4, M=F) for z in (-H, 0)]
    e = F @ V((w * .2, .01, -H + .05)); a = M @ V((x + w * .2, -.04, z0 + .04)); b.tube([a[:], e[:]], .014, 'bambu', 4); c = F @ V((0, 0, -H / 2)); s.put(b, id, 'window', 'wood', [mbox(F, (0, .01, -H / 2), (w / 2, .02, H / 2))], hp=8)
def posts(s, id, P, z0, z1, r=.085, mat='palmu', hp=170, each=True):
    """Upright palm trunks, each its own piece so the roof keeps standing on the others."""
    for i, p in enumerate(P):
        x, y = p[:2]; t = p[2] if len(p) > 2 else z1; q = random.Random(int(x * 31 + y * 17)); b = MB(); b.tube([(x, y, z0 - .3), (x + q.uniform(-.02, .02), y + q.uniform(-.02, .02), (z0 + t) / 2), (x, y, t)], [r * 1.1, r, r * .92], mat, 8, endmat='cutwood'); [b.tube([(x + math.cos(a) * r * 1.02, y + math.sin(a) * r * 1.02, t - .16 + .02 * math.sin(a * 3)) for a in np.linspace(0, 2 * math.pi, 9)], .012, 'burlap', 3, caps=False) for _ in (0,)]; s.put(b, f'{id}{i}', 'beam', 'log', [box(x, y, (z0 + t) / 2, r * .85, r * .85, (t - z0) / 2)], hp=hp)
def poles_(s, id, runs, r=.06, mat='bambu', kind='beam', hp=60, bullet='log'):
    """Straight poles from p to q, each a piece of its own."""
    for i, (p, q) in enumerate(runs): b = MB(); b.tube([p, tuple((a + e) / 2 for a, e in zip(p, q)), q], [r, r * .95, r * .88], mat, 7, endmat='cutwood'); M = along(p, q); L = math.dist(p, q); s.put(b, f'{id}{i}', kind, bullet, [mbox(M, (L / 2, 0, 0), (L / 2, r * .8, r * .8))], hp=hp)
# ------------------------------------------------------------------ what stands about in a village
def basket(b, x, y, z, r=.2, h=.26, M=None, full=None, seed=0):
    b.lathe([(r * .7, 0), (r * .98, h * .5), (r, h), (r * .92, h), (r * .88, h * .5), (r * .6, .03), (0, .03)], 'punos', 12, M=(M or I4) @ T(x, y, z)); b.lathe([(r * 1.0, h - .015), (r * 1.06, h), (r * 1.0, h + .015), (r * .9, h)], 'bambu', 12, M=(M or I4) @ T(x, y, z))
    if full: q = random.Random(seed); [b.sphere((x + q.uniform(-.5, .5) * r, y + q.uniform(-.5, .5) * r, z + h * .86 + q.uniform(0, .05)), r * q.uniform(.26, .36), full, 7, 5, M) for _ in range(6)]
def pot(b, x, y, z, r=.17, M=None, mat='quarry'): b.lathe([(0, 0), (r * .5, .01), (r * .95, r * .55), (r, r * .95), (r * .8, r * 1.4), (r * .62, r * 1.55), (r * .74, r * 1.72), (r * .62, r * 1.7), (r * .5, r * 1.5), (r * .5, r * .9), (0, r * .8)], mat, 12, M=(M or I4) @ T(x, y, z))
def kookos(b, x, y, z, r=.13, seed=0, M=None, mat='coir'): q = random.Random(seed); b.sphere((0, 0, 0), r, mat, 8, 6, (M or I4) @ T(x, y, z, q.uniform(0, 90), q.uniform(0, 90), q.uniform(0, 360)), (1, .86, .92))
def bedframe(s, id, x, y, z, L=1.95, W=.9, rz=0, h=.42, blanket=None):
    """Sleeping place of split bamboo."""
    M = T(x, y, z, rz=rz); b = MB(); [b.tube([(sx * (L / 2 - .12), sy * (W / 2 - .06), 0), (sx * (L / 2 - .12), sy * (W / 2 - .06), h)], .032, 'bambu', 5, M=M) for sx in (-1, 0, 1) for sy in (-1, 1)]; [b.tube([(-L / 2, sy * (W / 2 - .06), h), (L / 2, sy * (W / 2 - .06), h)], .028, 'bambu', 5, M=M) for sy in (-1, 1)]; n = round(L / .11); [b.box((-L / 2 + (k + .5) * L / n, 0, h + .035), (L / n * .82, W, .016), 'bambu', grain=1, M=M) for k in range(n)]
    ybox(b, -L / 2 + .04, L / 2 - .04, -W / 2 + .05, W / 2 - .05, h + .044, h + .058, 'punos', M)
    if blanket: b.tube([(L / 2 - .3, -W / 2 + .1, h + .15), (L / 2 - .3, W / 2 - .1, h + .15)], .1, blanket, 9, M=M); [b.lathe([(.104, -.02), (.112, 0), (.104, .02)], 'leather', 9, M=M @ T(L / 2 - .3, sy * W * .22, h + .15, rx=90)) for sy in (-1, 1)]
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, h / 2 + .03), (L / 2, W / 2, h / 2 + .03))], inner=True, hp=26)
def hearth(s, id, x, y, z, inner=True, pot_=True):
    b = MB(); q = random.Random(int(x * 10 + y)); [rock(b, (x + math.cos(a) * .36, y + math.sin(a) * .36, z + .03), q.uniform(.09, .13), int(a * 50), (1, 1, .8), 'rock', 6, 4) for a in np.arange(9) * 2 * math.pi / 9]; b.lathe([(0, .035), (.2, .03), (.32, .0)], 'ash', 12, M=T(x, y, z)); [pole(b, (x + math.cos(a) * .3, y + math.sin(a) * .3, z + .05), (x + math.cos(a) * .02, y + math.sin(a) * .02, z + .1), .025, 'char', 5) for a in (.4, 1.9, 3.3, 5.0)]
    if pot_: [b.tube([(x + math.cos(a) * .42, y + math.sin(a) * .42, z), (x, y, z + .95)], .018, 'bambu', 5) for a in (.9, 3.0, 5.1)]; b.tube([(x, y, z + .93), (x, y, z + .5)], .006, 'iron', 4); b.lathe([(0, 0), (.13, .015), (.17, .1), (.16, .2), (.175, .21), (.15, .2), (.14, .05), (0, .04)], 'iron', 12, M=T(x, y, z + .3)); b.tube([(x - .16, y, z + .5), (x, y, z + .62), (x + .16, y, z + .5)], .006, 'iron', 4, caps=False)
    s.put(b, id, 'window', 'rock', [box(x, y, z + .06, .36, .36, .06)], inner=inner, ghost=True)
def strawheap(s, id, x, y, w, d, h=.55, seed=0, z=0):
    """What is left of a hut: a heap of leaves, mats and broken poles."""
    q = random.Random(seed + 5); b = MB(); grid(b, x - w / 2, x + w / 2, y - d / 2, y + d / 2, lambda X, Y: z + max(0, 1 - ((X - x) / w * 2) ** 2) * max(0, 1 - ((Y - y) / d * 2) ** 2) * h * (.8 + .45 * nz(X * 2.1 + seed, Y * 2.1) + .2 * nz(X * 7 + seed, Y * 7)) - .02, 'olki', max(6, int(w / .32)), max(6, int(d / .32)))
    for k in range(9): p, r = q.uniform(-.4, .4), q.uniform(-.4, .4); a = q.uniform(0, 3.14); l = q.uniform(.5, 1.3); zz = z + h * (1 - (2 * p) ** 2) * (1 - (2 * r) ** 2) * .9; X, Y = x + p * w, y + r * d; b.tube([(X - math.cos(a) * l, Y - math.sin(a) * l, max(z + .02, zz - q.uniform(0, .25))), (X + math.cos(a) * l, Y + math.sin(a) * l, zz + q.uniform(.05, .35))], q.uniform(.02, .05), 'bambu', 5, endmat='splinter')
    for k in range(5): p, r = q.uniform(-.36, .36), q.uniform(-.36, .36); tornboard(b, (x + p * w, y + r * d, z + h * (1 - (2 * p) ** 2) * (1 - (2 * r) ** 2) + .05), (q.uniform(.6, 1.2), q.uniform(.4, .7), .02), 'punos', (q.uniform(-24, 24), q.uniform(-24, 24), q.uniform(0, 180)), q)
    s.put(b, id, 'rubble', 'hay', [box(x, y, z + h * .2, w * .42, d * .42, h * .26)])
def ground(s, W, D, z=.06, mat='maalattia', id='base'):
    b = MB(); grid(b, -W / 2 - .15, W / 2 + .15, -D / 2 - .15, D / 2 + .15, lambda x, y: z - (.10 if max(abs(x) - W / 2, abs(y) - D / 2) > .02 else 0) + .012 * nz(x * 1.6, y * 1.6), mat, max(5, int(W / .6)), max(5, int(D / .6)), skirt=-.3); s.put(b, id, 'fixed', 'dirt', [box(0, 0, z / 2 - .15, W / 2 + .05, D / 2 + .05, z / 2 + .15)])
def mat_(b, x, y, z, w, d, rz=0, mat='punos'): M = T(x, y, z, rz=rz); quad(b, [(-w / 2, -d / 2, .012), (w / 2, -d / 2, .012), (w / 2, d / 2, .012), (-w / 2, d / 2, .012)], mat, M, cell=2)
def maja_a():
    """Family hut on the ground: door in each gable end, windows with leaf shutters."""
    s = Set('maja_a'); s.sky = .92; W, D, F, Z, P = 6.4, 4.8, .12, 2.6, 43; S, E, N, O = sides(W, D); wn = [(1.55, .95, F + .95, F + 1.75), (4.75, .95, F + .95, F + 1.75)]; dr = [(D / 2 + .25, 1.15, 2.08)]
    wwall(s, 's', S, W, F - .02, Z, wn, seed=1); wwall(s, 'n', N, W, F - .02, Z, [wn[0]], seed=2); wwall(s, 'e', E, D, F - .02, Z, (), dr, seed=3); wwall(s, 'w', O, D, F - .02, Z, (), dr, seed=4); wgable(s, 'ge', E, D, Z, P, 5); wgable(s, 'gw', O, D, Z, P, 6)
    [flap(s, f'fs{i}', S, *w[:2], *w[2:], 55 + i * 9) for i, w in enumerate(wn)]; flap(s, 'fn', N, *wn[0][:2], *wn[0][2:], 40); posts(s, 'po', [(sx * W / 2, sy * D / 2) for sx in (-1, 0, 1) for sy in (-1, 1)] + [(sx * W / 2, 0, Z + D / 2 * math.tan(rad(P)) - .05) for sx in (-1, 1)] if False else [(sx * W / 2, sy * D / 2) for sx in (-1, 0, 1) for sy in (-1, 1)], 0, Z + .02); poles_(s, 'pl', [((-W / 2 - .3, sy * D / 2, Z + .02), (W / 2 + .3, sy * D / 2, Z + .02)) for sy in (-1, 1)] + [((x, -D / 2 - .15, Z + .1), (x, D / 2 + .15, Z + .1)) for x in (-1.6, 1.6)], .06); leafroof(s, W, D, Z, P, .6, .5, .4, 4, 2, 1); ground(s, W, D, F)
    bedframe(s, 'b1', -1.1, D / 2 - .62, F, rz=0, blanket='jblanket'); bedframe(s, 'b2', 1.5, D / 2 - .62, F, rz=0); hearth(s, 'fire', .9, -.35, F); b = MB(); mat_(b, -1.3, -.3, F, 1.7, 1.2, 8); mat_(b, 2.3, -.9, F, 1.1, .8, 80); s.put(b, 'mats', 'window', 'cloth', [box(-1.3, -.3, F + .01, .8, .5, .01)], inner=True, ghost=True)
    b = MB(); basket(b, -2.6, -1.9, F, .24, .3, full='coir', seed=2); basket(b, -2.05, -2.0, F, .19, .22); pot(b, 2.7, -1.95, F, .2); pot(b, 2.3, -2.05, F, .14); b.tube([(-2.85, -2.15, F), (-2.95, -1.8, 2.1)], .016, 'bambu', 5); s.put(b, 'things', 'window', 'wood', [box(-2.4, -1.95, F + .15, .5, .2, .15), box(2.5, -2.0, F + .15, .4, .2, .15)], inner=True, hp=10, ghost=True); strawheap(s, 'heap0', -1.6, 0, 3.4, 4.6, .6, 1); strawheap(s, 'heap1', 1.6, 0, 3.4, 4.6, .6, 2); s.mark('door', W / 2 + 1.6, 0, 0); return s
def maja_b():
    """Hut on short stilts with a veranda and steps of logs."""
    s = Set('maja_b'); s.sky = .92; W, D, F, Z, P = 5.4, 4.6, .74, 3.12, 41; V_ = 1.5; S, E, N, O = sides(W, D); wn = [(1.2, .9, F + .85, F + 1.65), (4.3, .9, F + .85, F + 1.65)]
    wwall(s, 's', S, W, F - .02, Z, wn[:1], [(3.55, 1.15, 2.08)], seed=11); wwall(s, 'n', N, W, F - .02, Z, wn, seed=12); wwall(s, 'e', E, D, F - .02, Z, [(D / 2, 1.0, F + .85, F + 1.65)], seed=13); wwall(s, 'w', O, D, F - .02, Z, (), [(1.3, 1.1, 2.08)], seed=14); wgable(s, 'ge', E, D, Z, P, 15); wgable(s, 'gw', O, D, Z, P, 16); [flap(s, f'fn{i}', N, *w[:2], *w[2:], 48 + i * 12) for i, w in enumerate(wn)]; flap(s, 'fe', E, D / 2, 1.0, F + .85, F + 1.65, 56)
    posts(s, 'po', [(sx * W / 2, sy * D / 2) for sx in (-1, 0, 1) for sy in (-1, 1)], -.1, Z + .02); vz = Z - (V_ - .1) * math.tan(rad(11.5)); posts(s, 'pv', [(x, -D / 2 - V_ + .1, vz - .02) for x in (-W / 2, .1, W / 2)], -.1, vz, .07); poles_(s, 'pl', [((-W / 2 - .3, sy * D / 2, Z + .02), (W / 2 + .3, sy * D / 2, Z + .02)) for sy in (-1, 1)] + [((-W / 2 - .2, -D / 2 - V_ + .1, vz), (W / 2 + .2, -D / 2 - V_ + .1, vz))] + [((0, -D / 2 - .1, Z + .1), (0, D / 2 + .1, Z + .1))], .06)
    leafroof(s, W, D, Z, P, .25, .5, .35, 3, 2, 21); M = Matrix.Translation((0, -D / 2 - V_ - .3, Z - (V_ + .3) * math.tan(rad(11.5)) + .05)) @ Matrix.Rotation(rad(11.5), 4, 'X'); thatch(s, 'rv', M, [(-W / 2 - .45, 0), (W / 2 + .45, 0), (W / 2 + .45, (V_ + .25) / math.cos(rad(11.5))), (-W / 2 - .45, (V_ + .25) / math.cos(rad(11.5)))], 3, 1, .13, 25)
    # floor of split bamboo on logs, a skirt of stakes round the space below
    y0 = -D / 2 - V_; b = MB(); n = 46; [b.box((-W / 2 + (k + .5) * W / n, (y0 + D / 2) / 2, F - .02 + .006 * math.sin(k * 2.7)), (W / n * .9, D / 2 - y0, .035), 'bambu', grain=1) for k in range(n)]; [b.tube([(-W / 2 - .15, y, F - .11), (W / 2 + .15, y, F - .11)], .07, 'palmu', 7, endmat='cutwood') for y in (y0 + .1, -D / 2, 0, D / 2)]; b.box((0, (y0 + D / 2) / 2, .28), (W - .2, D / 2 - y0 - .2, .56), 'dark')
    q = random.Random(8); stake = lambda x, y: b.tube([(x + q.uniform(-.02, .02), y, -.15), (x + q.uniform(-.03, .03), y, F - .14)], q.uniform(.022, .034), 'bambu', 4, caps=False)
    [stake(x, y) for y in (y0 + .04, D / 2) for x in np.arange(-W / 2 + .1, W / 2, .16) if not (y < 0 and .1 < x < 1.6)]; [stake(x, y) for x in (-W / 2, W / 2) for y in np.arange(y0 + .1, D / 2, .16)]; s.put(b, 'base', 'fixed', 'wood', [box(0, (y0 + D / 2) / 2, F / 2 - .1, W / 2, (D / 2 - y0) / 2, F / 2 + .1)])
    b = MB(); [log(b, 'x', .15, 1.55, (y0 - .16 - (1 - k) * .3, .10 + k * .25), .125, 60 + k, mat='palmu') for k in range(2)]; [b.box((.85, y0 - .16 - (1 - k) * .3, .1 + k * .25 - .3), (1.3, .26, .5), 'palmu', grain=0) for k in range(2)]; s.put(b, 'steps', 'fixed', 'log', [box(.85, y0 - .16 - (1 - k) * .3, .02 + k * .25 - .1, .68, .15 if k else .16, .2) for k in range(2)]); b = MB(); [log(b, 'y', 1.3 - .62, 1.3 + .62, (0, 0), .125, 70 + k, mat='palmu', M=T(-W / 2 - .18 - (1 - k) * .3, D / 2 - 2.6, .10 + k * .25)) for k in range(2)] if False else None; O1 = O; [b.tube([(tuple((O1 @ V((1.3 + sx * .62, -.18 - (1 - k) * .3, .10 + k * .25)))[:])) for sx in (-1, 1)], .125, 'palmu', 8, endmat='cutwood') for k in range(2)]; s.put(b, 'steps2', 'fixed', 'log', [mbox(O1, (1.3, -.18 - (1 - k) * .3, .02 + k * .25 - .1), (.6, .15, .2)) for k in range(2)])
    poles_(s, 'ra', [((-W / 2, y0 + .08, F + .85), (.05, y0 + .08, F + .85)), ((-W / 2, y0 + .08, F + .45), (.05, y0 + .08, F + .45)), ((1.65, y0 + .08, F + .85), (W / 2, y0 + .08, F + .85)), ((1.65, y0 + .08, F + .45), (W / 2, y0 + .08, F + .45)), ((-W / 2, y0 + .08, F + .85), (-W / 2, -D / 2, F + .85)), ((W / 2, y0 + .08, F + .85), (W / 2, -D / 2, F + .85))], .028, kind='panel', hp=12, bullet='wood'); poles_(s, 'rp', [((1.65, y0 + .08, F - .1), (1.65, y0 + .08, F + .9))], .035, kind='panel', hp=14, bullet='wood')
    bedframe(s, 'b1', 1.6, D / 2 - .6, F); b = MB(); mat_(b, -.6, .2, F, 1.6, 1.1, -6); s.put(b, 'mats', 'window', 'cloth', [box(-.6, .2, F + .01, .7, .5, .01)], inner=True, ghost=True); b = MB(); basket(b, 2.2, -1.8, F, .24, .28, full='coir', seed=4); pot(b, -2.2, 1.8, F, .2); pot(b, -1.8, 1.95, F, .13); basket(b, -2.3, -D / 2 - .5, F, .22, .26); [b.sphere((-.9 + .11 * k, D / 2 - .2, F + 1.9 - .05 * (k % 3)), .055, 'banaani', 6, 5) for k in range(0)]; s.put(b, 'things', 'window', 'wood', [box(2.2, -1.8, F + .15, .2, .2, .15), box(-2.0, 1.9, F + .15, .4, .2, .15)], inner=True, ghost=True); crates(s, 'cr', [(-1.6, 1.75, F, 4, 0, .72)], inner=True); strawheap(s, 'heap0', -1.35, 0, 2.9, 4.4, .55, 3, F - .04); strawheap(s, 'heap1', 1.35, 0, 2.9, 4.4, .55, 4, F - .04); s.mark('door', .85, y0 - 1.6, 0); return s
def maja_c():
    """Meeting house of the village: big hipped roof on posts, low walls one can fire over."""
    s = Set('maja_c'); s.sky = .92; W, D, F, Z, P = 9.4, 6.2, .13, 2.65, 40; S, E, N, O = sides(W, D); lo = F + .92; wwall(s, 's', S, W, F - .02, lo, (), [(W / 2, 1.9, 3)], seed=31, levels=1, step=1.6, hp=26); wwall(s, 'n', N, W, F - .02, lo, (), [(2.1, 1.5, 3), (W - 2.1, 1.5, 3)], seed=32, levels=1, step=1.6, hp=26); wwall(s, 'e', E, D, F - .02, lo, (), [(D / 2, 1.7, 3)], seed=33, levels=1, step=1.6, hp=26); wwall(s, 'w', O, D, F - .02, Z, [(1.5, 1.0, F + .95, F + 1.75), (4.7, 1.0, F + .95, F + 1.75)], seed=34)
    PX = np.linspace(-W / 2, W / 2, 5); posts(s, 'po', [(x, sy * D / 2) for x in PX for sy in (-1, 1)] + [(sx * W / 2, 0) for sx in (-1, 1)] + [(sx * 1.9, 0, Z + 1.9) for sx in (-1, 1)], 0, Z + .02, .1); poles_(s, 'pl', [((-W / 2 - .3, sy * D / 2, Z + .02), (0, sy * D / 2, Z + .02)) for sy in (-1, 1)] + [((0, sy * D / 2, Z + .02), (W / 2 + .3, sy * D / 2, Z + .02)) for sy in (-1, 1)] + [((sx * W / 2, -D / 2 - .2, Z + .08), (sx * W / 2, D / 2 + .2, Z + .08)) for sx in (-1, 1)] + [((x, -D / 2 - .1, Z + .12), (x, D / 2 + .1, Z + .12)) for x in (PX[1], PX[3])], .07); leafhip(s, W, D, Z, P, .6, 4, 2, 41); ground(s, W, D, F)
    hearth(s, 'fire', 0, .1, F); b = MB(); [(log(b, 'x', -1.0, 1.0, (0, .16), .16, 80 + i, mat='palmu', M=T(x, y, F, rz=a))) for i, (x, y, a) in enumerate(((-.0, 1.75, 0), (1.3, .1, 84)))]; s.put(b, 'seats', 'panel', 'log', [box(0, 1.75, F + .16, .95, .14, .16), mbox(T(1.3, .1, F, rz=84), (0, 0, .16), (.95, .14, .16))], hp=150, inner=True); crates(s, 'cr', [(-4.1, 2.35, F, 6, 0, .8), (-4.12, 2.38, F + .56, -6, 1, .72), (-4.15, 1.6, F, 82, 2, .74)], inner=True); sacks(s, 'sk', 4.15, 1.85, F, 2, 2, 3, 90, 7, inner=True)
    b = MB(); basket(b, -3.9, -2.3, F, .26, .3, full='coir', seed=6); basket(b, -3.3, -2.5, F, .22, .24, full='coir', seed=8); pot(b, 3.9, -2.3, F, .22); pot(b, 3.4, -2.45, F, .15); mat_(b, -3.1, -.95, F, 1.7, 1.2, 14); mat_(b, 2.9, -1.0, F, 1.4, 1.0, -20); s.put(b, 'things', 'window', 'wood', [box(-3.6, -2.4, F + .15, .5, .25, .15), box(3.65, -2.4, F + .15, .4, .25, .15)], inner=True, ghost=True); [strawheap(s, f'heap{i}', x, 0, 4.8, 5.6, .7, 5 + i) for i, x in enumerate((-2.3, 2.3))]; s.mark('door', 0, -D / 2 - 1.8, 0); return s
if __name__ == '__main__': main('saari', [maja_a, maja_b, maja_c])
