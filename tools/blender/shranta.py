"""The creek of Shanghai: boats, crane, landing stage, steel bridge, and the lit city on the other bank. Run: pk.sh shranta shranta"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shkit import *
from palatsikit import sacks
def hull(b, L, W, H, sheer=.5, mat='junk', bow=.25, stern=.6, draft=.35, n=10, inner_=True):
    """Boat along x, bow towards +x; height 0 = the water. Returns widths and heights along it."""
    sec = []; I = []
    for i in range(n + 1):
        t = i / n; x = -L / 2 + L * t; w = W / 2 * (stern + (1 - stern) * min(1, t / .35) ** .7 if t < .35 else 1 if t < .6 else bow + (1 - bow) * (1 - ((t - .6) / .4) ** 2)); z = H + sheer * (abs(t - .45) / .55) ** 2.4; k = -draft + (.55 * sheer + draft * .7) * max(0, (abs(t - .5) - .32) / .18) ** 1.5
        sec.append([(x, -w, z), (x, -w * .93, (z + k) / 2), (x, -w * .62, k), (x, 0, k - .05), (x, w * .62, k), (x, w * .93, (z + k) / 2), (x, w, z)]); I.append([(x, w - .07, z), (x, w * .9 - .07, (z + k) / 2 + .02), (x, w * .55, k + .1), (x, 0, k + .06), (x, -w * .55, k + .1), (x, -w * .9 + .07, (z + k) / 2 + .02), (x, -w + .07, z)])
    b.loft(sec[::-1], mat, True, False, closed=False); inner_ and b.loft(I[::-1], mat, True, False, closed=False)
    for i in range(n):
        for g in (0, 1): p, q = sec[i], sec[i + 1]; u, v = I[i], I[i + 1]; f = [p[0], q[0], v[6], u[6]] if g == 0 else [p[6], u[0], v[0], q[6]]; quad(b, f, mat, cell=9); a, e = (p[0], q[0]) if g == 0 else (p[6], q[6]); strut(b, a, e, .07, .09, 'planks')
    for k, r in ((0, 1), (n, -1)): c = sec[k]; f = [c[j] for j in range(7)]; b.add(f, [tuple(range(7))[::-r]], [[(p[1], p[2]) for p in f[::-r]]], mat, False); g = [(p[0] + (.07 if k == 0 else -.07), p[1] * .97, p[2]) for p in f]; b.add(g, [tuple(range(7))[::r]], [[(p[1], p[2]) for p in g[::r]]], mat, False)
    return sec
def sampan(name, roof_=True, seed=0):
    s = town(name); b = MB(); L, W = 6.4, 1.7; hull(b, L, W, .42, .42, 'junk'); [ybox(b, x - .16, x + .16, -W * .42, W * .42, .30, .35, 'planks') for x in (-1.9, 1.7)]; ybox(b, -1.6, 1.4, -W * .36, W * .36, .04, .08, 'planks'); b.tube([(-3.4, .1, .8), (-1.0, .5, 1.0), (1.4, 1.1, -.2)] if not roof_ else [(-3.1, .1, .95), (-4.7, .5, -.25)], .035, 'planks', 6)
    s.put(b, 'runko', 'fixed', 'wood', [box(0, 0, .02, L / 2 - .5, W / 2 - .1, .3), box(0, W / 2 - .1, .35, L / 2 - .9, .07, .2), box(0, -W / 2 + .1, .35, L / 2 - .9, .07, .2)])
    if roof_:
        b = MB(); n = 9; A = [(-W * .47 * math.cos(math.pi * i / n), .42 + 1.0 * math.sin(math.pi * i / n)) for i in range(n + 1)]
        for (y0, z0), (y1, z1) in zip(A, A[1:]): quad(b, [(-1.7, y0, z0), (-1.7, y1, z1), (1.3, y1, z1), (1.3, y0, z0)][::-1], 'punos', None, [(0, 0), (0, .3), (3, .3), (3, 0)][::-1], 9); quad(b, [(-1.7, y0 * .96, z0 - .03), (-1.7, y1 * .96, z1 - .03), (1.3, y1 * .96, z1 - .03), (1.3, y0 * .96, z0 - .03)], 'punos', None, [(0, 0), (0, .3), (3, .3), (3, 0)], 9)
        [b.tube([(x, y * 1.01, z + .01) for y, z in A], .022, 'bambu', 5) for x in (-1.7, -.2, 1.3)]; s.put(b, 'katto', 'panel', 'wood', [box(-.2, 0, 1.2, 1.5, .6, .14), box(-.2, .72, .8, 1.5, .06, .3), box(-.2, -.72, .8, 1.5, .06, .3)], hp=60); lanterns(s, 'ly', I4, [(1.55, 0, 1.25, .14, 'lanternr', .12)])
    return s
def sh_sampan(): return sampan('sh_sampan')
def sh_sampan2(): return sampan('sh_sampan2', False, 3)
def sh_dzonkki():
    """Cargo junk lying at the quay, two masts, one sail half up. One can walk over its deck."""
    s = town('sh_dzonkki'); L, W, H = 21.0, 5.4, 1.15; b = MB(); sec = hull(b, L, W, H, 1.5, 'junk', .42, .72, .7, 14, False); DZ = .95; hw = lambda x: next((abs(p[0][1]) + (abs(q[0][1]) - abs(p[0][1])) * (x - p[0][0]) / (q[0][0] - p[0][0])) for p, q in zip(sec, sec[1:]) if p[0][0] <= x <= q[0][0] + 1e-6)
    xs = np.linspace(-L / 2 + .3, L / 2 - .3, 15)
    for a, e in zip(xs, xs[1:]): quad(b, [(a, -hw(a) + .02, DZ), (e, -hw(e) + .02, DZ), (e, hw(e) - .02, DZ), (a, hw(a) - .02, DZ)], 'planks', cell=1)
    for p, q in zip(sec, sec[1:]):
        for j in (0, 6): g = -1 if j == 0 else 1; f = [(p[j][0], p[j][1] - g * .09, DZ), (q[j][0], q[j][1] - g * .09, DZ), (q[j][0], q[j][1] - g * .09, q[j][2]), (p[j][0], p[j][1] - g * .09, p[j][2])]; quad(b, f[::-1] if g < 0 else f, 'junk', cell=1) if min(p[j][2], q[j][2]) > DZ + .03 else None
    B = [box(0, 0, DZ / 2 - .1, L / 2 - 1.6, W / 2 - .3, DZ / 2 + .1), box(L / 2 - 1.2, 0, DZ / 2, 1.0, W * .3, DZ / 2), box(-L / 2 + 1.1, 0, DZ / 2, 1.0, W * .36, DZ / 2)] + [box((p[3][0] + q[3][0]) / 2, g * (abs(p[0][1]) + abs(q[0][1])) / 2, (DZ + (p[0][2] + q[0][2]) / 2) / 2, L / 28 + .02, .08, max(.08, ((p[0][2] + q[0][2]) / 2 - DZ) / 2)) for p, q in zip(sec, sec[1:]) for g in (-1, 1)]; s.put(b, 'runko', 'fixed', 'wood', B)
    # house at the stern, hatch, masts, sails
    X0, X1, Y0 = -8.4, -4.4, 1.55; M = {'s': T(X0, -Y0), 'e': T(X1, -Y0, rz=90), 'n': T(X1, Y0, rz=180), 'o': T(X0, Y0, rz=-90)}
    for d, L_ in (('s', X1 - X0), ('e', 2 * Y0), ('n', X1 - X0), ('o', 2 * Y0)): inwall(s, 'hu' + d, M[d], L_, DZ, DZ + 2.0, [(L_ / 2, .9, 1.75)] if d in 'eo' else [(L_ / 2, .1, .1)] if False else [], 'junk', 'junk', .08, 3, wins=[(L_ * .3, .6, .9, 1.4), (L_ * .7, .6, .9, 1.4)] if d in 'sn' else ()) if True else None
    b = MB(); n = 8; A = [(-(Y0 + .25) * math.cos(math.pi * i / n), DZ + 1.98 + .55 * math.sin(math.pi * i / n)) for i in range(n + 1)]; [(quad(b, [(X0 - .3, p[0], p[1]), (X0 - .3, q[0], q[1]), (X1 + .5, q[0], q[1]), (X1 + .5, p[0], p[1])][::-1], 'punos', cell=1), quad(b, [(X0 - .3, p[0], p[1] - .06), (X0 - .3, q[0], q[1] - .06), (X1 + .5, q[0], q[1] - .06), (X1 + .5, p[0], p[1] - .06)], 'planks', cell=1)) for p, q in zip(A, A[1:])]; s.put(b, 'hk', 'roof', 'wood', [box((X0 + X1) / 2, 0, DZ + 2.3, (X1 - X0) / 2 + .4, Y0, .22)], hp=120); b = MB(); ybox(b, 1.4, 4.4, -1.1, 1.1, DZ, DZ + .5, 'planks', ch=.02); s.put(b, 'luukku', 'fixed', 'wood', [box(2.9, 0, DZ + .25, 1.5, 1.1, .25)]); sacks(s, 'sk0', -1.8, -1.2, DZ, 3, 3, 0, 1); sacks(s, 'sk1', 6.2, .6, DZ, 2, 3, 80, 2)
    for i, (x, h, r) in enumerate(((.2, 14.5, 4), (6.9, 9.5, 9))): b = MB(); b.tube([(x, 0, DZ), (x + h * math.sin(rad(r)), 0, DZ + h)], [.16, .07], 'planks', 8); s.put(b, f'masto{i}', 'fixed', 'wood', [box(x + h * .5 * math.sin(rad(r)), 0, DZ + h / 2, .1 + h * .4 * math.sin(rad(r)), .1, h / 2)])
    def sail(id, x, z0, h, w, tilt, k):
        b = MB(); m = 6; T_ = [(x - w * .3 + (w * .3) * (j / m) ** 1.6, x + w * .7 - w * .22 * (j / m) ** 1.4, z0 + h * j / m) for j in range(m + 1)]
        for (a, e, z), (a2, e2, z2) in zip(T_, T_[1:]):
            N = 4
            for j in range(N): P = lambda u, l, r_, zz, top: (l + (r_ - l) * u, .22 + .28 * math.sin(u * 3.14) * (0.4 if top else 1), zz + tilt * u); f = [P(j / N, a, e, z, 0), P((j + 1) / N, a, e, z, 0), P((j + 1) / N, a2, e2, z2, 1), P(j / N, a2, e2, z2, 1)]; uv = [(p[0] / 3, p[2] / 3) for p in f]; quad(b, f, 'sail', None, uv, 9); quad(b, [(p[0], p[1] + .02, p[2]) for p in f][::-1], 'sail', None, uv[::-1], 9)
        for a, e, z in T_: b.tube([(a - .1, .2, z), ((a + e) / 2, .34, z + tilt / 2), (e + .1, .2, z + tilt)], .03, 'bambu', 5)
        s.put(b, id, 'panel', 'cloth', [box(x + w * .2, .35, z0 + h / 2 + tilt / 2, w * .46, .12, h / 2)], hp=40)
    sail('purje0', .4, DZ + 2.9, 7.6, 5.6, .8, 0); sail('purje1', 7.3, DZ + 2.7, 1.5, 3.4, .3, 1); lanterns(s, 'ly', I4, [(-4.0, 0, DZ + 1.75, .18, 'lanternr', .3), (9.6, 0, 3.0, .18, 'lanternr', .2)]); return s
def sh_nosturi():
    """Hand crane of iron on the quay."""
    s = town('sh_nosturi'); b = MB(); b.lathe([(0, 0), (1.1, 0), (1.1, .5), (.9, .6), (0, .6)], 'granite', 16); b.lathe([(.5, .6), (.45, 1.0), (.3, 1.2), (.26, 4.2), (.16, 4.4), (0, 4.4)], 'greypaint', 14); s.put(b, 'jalka', 'fixed', 'steel', [box(0, 0, .3, .95, .95, .3), box(0, 0, 2.4, .28, .28, 2.0)]); b = MB(); E = (0, -5.2, 6.4)
    for g in (-1, 1):
        strut(b, (g * .3, .1, 1.5), (g * .1, E[1], E[2]), .12, .2, 'greypaint'); strut(b, (g * .25, 0, 4.2), (g * .1, E[1], E[2]), .07, .07, 'greypaint'); strut(b, (g * .25, 0, 4.2), (g * .3, 1.5, 1.4), .07, .07, 'greypaint')
        for k in range(1, 6): t = k / 6; p = [a + (e - a) * t for a, e in zip((g * .3, .1, 1.5), (g * .1, *E[1:]))]; q = [a + (e - a) * t for a, e in zip((g * .25, 0, 4.2), (g * .1, *E[1:]))]; strut(b, p, q, .05, .05, 'greypaint')
    b.lathe([(0, -.32), (.42, -.32), (.42, -.26), (.2, -.24), (.2, .24), (.42, .26), (.42, .32), (0, .32)], 'iron', 14, M=T(0, .9, 1.7, ry=90)); ybox(b, -.5, .5, 1.2, 1.9, 1.1, 1.7, 'iron', ch=.03); b.tube([(E[0], E[1] - .1, E[2] - .1), (E[0], E[1] - .1, 2.6)], .025, 'iron', 5); b.tube([(0, E[1] - .1, 2.6), (.1, E[1] - .1, 2.45), (.06, E[1] - .1, 2.3), (-.08, E[1] - .1, 2.34)], .035, 'iron', 6); s.put(b, 'puomi', 'fixed', 'steel', [box(0, 1.2, 1.6, .5, .7, .5), box(0, -1.3, 2.9, .2, 1.3, .3), box(0, -3.8, 5.2, .15, 1.3, .5)]); return s
def sh_ponttoni():
    """Landing stage: a flat iron barge with a hut, gangway up to the quay (towards +y, 2 m higher)."""
    s = town('sh_ponttoni'); b = MB(); ybox(b, -8, 8, -2.6, 2.6, -.6, .5, 'rust', ch=.04); quad(b, [(-7.95, -2.55, .505), (7.95, -2.55, .505), (7.95, 2.55, .505), (-7.95, 2.55, .505)], 'planks', cell=1.2); [ybox(b, x - .1, x + .1, g * 2.72 - .12, g * 2.72 + .12, -.3, .55, 'planks') for x in (-7, -4.2, -1.4, 1.4, 4.2, 7) for g in (-1, 1)]; B = [box(0, 0, -.05, 8, 2.6, .555)]; GL = 6.4
    ybox(b, -1.1, 1.1, 0, .1, 0, .01, 'iron') if False else None; K = Matrix.Translation((0, 2.5, .52)) @ Matrix.Rotation(math.atan2(1.55, GL), 4, 'X'); l = math.hypot(GL, 1.55); ybox(b, -1.0, 1.0, 0, l, -.1, .0, 'planks', K); [ybox(b, -1.0, 1.0, i * .55, i * .55 + .05, 0, .025, 'planks', K) for i in range(1, 11)]; B.append(mbox(K, (0, l / 2, -.05), (1.0, l / 2, .06)))
    for g in (-1, 1): [strut(b, (g * 1.0, .1, z), (g * 1.0, l - .1, z), .05, .05, 'iron', K) for z in (.5, 1.0)]; [strut(b, (g * 1.0, .1 + (l - .2) * i / 5, -.05), (g * 1.0, .1 + (l - .2) * i / 5, 1.0), .05, .05, 'iron', K) for i in range(6)]; B.append(mbox(K, (g * 1.0, l / 2, .5), (.03, l / 2, .5)))
    s.put(b, 'proomu', 'fixed', 'steel', B); M4 = {'s': T(-6.6, -1.4), 'e': T(-3.4, -1.4, rz=90), 'n': T(-3.4, 1.4, rz=180), 'o': T(-6.6, 1.4, rz=-90)}
    for d, L_ in (('s', 3.2), ('e', 2.8), ('n', 3.2), ('o', 2.8)): inwall(s, 'hu' + d, M4[d], L_, .5, 2.9, [(L_ / 2, 1.0, 2.0)] if d == 'e' else [], 'shjade', 'shcream', .1, 3, wins=[(1.0, .8, 1.0, 1.8), (2.2, .8, 1.0, 1.8)] if d in 'sn' else ())
    b = MB(); ybox(b, -7.0, -3.0, -1.8, 1.8, 2.9, 3.0, 'tin', ch=.01); s.put(b, 'hk', 'roof', 'steel', [box(-5, 0, 2.95, 2.0, 1.8, .06)], hp=150); bulb(s, -5, 0, 2.5, id='lamp0', shade='enamel'); [sacks(s, f'sk{i}', x, y, .5, 3, 3, r, i) for i, (x, y, r) in enumerate(((3.4, -1.6, 0), (6.4, .6, 90)))]; return s
def sh_silta():
    """Bridge of steel lattice, 48 m, along y. Height 0 = the roadway."""
    s = town('sh_silta'); L, W, H = 48.0, 7.6, 5.4; n = 8; p = L / n; Y = L / 2; b = MB(); ybox(b, -W / 2, W / 2, -Y, Y, -.35, 0, 'concrete'); [ybox(b, g * W / 2 - .3, g * W / 2 + .3, -Y, Y, -.9, .14, 'greypaint') for g in (-1, 1)]; [ybox(b, -W / 2, W / 2, -Y + p * i - .15, -Y + p * i + .15, -.9, -.35, 'greypaint') for i in range(n + 1)]; s.put(b, 'kansi', 'fixed', 'concrete', [box(0, 0, -.3, W / 2 + .3, Y, .3), *[box(g * W / 2, 0, 0, .3, Y, .14) for g in (-1, 1)]])
    for g in (-1, 1):
        b = MB(); X = g * W / 2; B = []; zt = lambda i: H if 0 < i < n else 0
        for i in range(1, n - 1): strut(b, (X, -Y + p * i, H), (X, -Y + p * (i + 1), H), .3, .3, 'greypaint'); B.append(box(X, -Y + p * (i + .5), H, .15, p / 2, .15))
        for i, z0, z1 in ((0, .1, H), (n - 1, H, .1)): strut(b, (X, -Y + p * i, z0), (X, -Y + p * (i + 1), z1), .3, .3, 'greypaint'); B += [box(X, -Y + p * (i + (k + .5) / 6), z0 + (z1 - z0) * (k + .5) / 6, .15, p / 12, H / 12 + .1) for k in range(6)]
        for i in range(1, n): strut(b, (X, -Y + p * i, 0), (X, -Y + p * i, H), .22, .22, 'greypaint'); B.append(box(X, -Y + p * i, H / 2, .12, .12, H / 2))
        for i in range(1, n - 1):
            for g_, w_ in ((-1, .07), (1, .05)) if i < n / 2 else ((1, .07), (-1, .05)): B.append(box(X, -Y + p * (i + .5), H / 2, w_, math.hypot(p, H) / 2, w_, rx=g_ * math.atan2(H, p)))
        for i in range(1, n - 1): a, e = ((0, H) if i < n / 2 else (H, 0)); strut(b, (X, -Y + p * i, H if a == 0 else 0), (X, -Y + p * (i + 1), 0 if a == 0 else H), .14, .14, 'greypaint'); strut(b, (X, -Y + p * i, 0 if a == 0 else H), (X, -Y + p * (i + 1), H if a == 0 else 0), .09, .09, 'greypaint')
        [strut(b, (X - g * .3, -Y, z), (X - g * .3, Y, z), .05, .05, 'iron') for z in (.55, 1.05)]; B += [box(X - g * .3, 0, z, .04, Y, .04) for z in (.55, 1.05)]; s.put(b, f'ristikko{g + 1}', 'fixed', 'steel', B)
    b = MB(); [strut(b, (-W / 2, -Y + p * i, H), (W / 2, -Y + p * i, H), .2, .24, 'greypaint') for i in range(1, n)]; [strut(b, (g * W / 2, -Y + p * i, H + g * .05), (-g * W / 2, -Y + p * (i + 1), H + g * .05), .08, .08, 'greypaint') for i in range(1, n - 1) for g in (-1, 1)]; s.put(b, 'yla', 'fixed', 'steel', [box(0, -Y + p * i, H, W / 2, .1, .12) for i in range(1, n)]); return s
def sh_pollarit(): s = town('sh_pollarit'); b = MB(); [b.lathe([(.26, 0), (.2, .12), (.18, .5), (.28, .58), (.28, .68), (0, .74)], 'iron', 12, M=T(x, 0)) for x in (-3, 3)]; b.tube([(-3, 0, .34), (-1.5, -.1, .03), (1.6, .1, .03), (3, 0, .34)], .05, 'punos', 6); s.put(b, 'p', 'fixed', 'steel', [box(x, 0, .35, .2, .2, .35) for x in (-3, 3)]); return s
# ------------------------------------------------------------------ the other bank: fronts towards +y (north), simple bodies with a picture of windows
def far_(name, L, extra=None):
    """Row of great houses on the far bank. L: (middle, width, depth back, height, surface, windows wide, colour of the edge, top)."""
    s = town(name); b = MB(); bx = []; fl = 3.6
    for i, (x, w, y, h, m, orn, top_) in enumerate(L):
        d = 14; x0, x1, y1, y0 = x - w / 2, x + w / 2, y, y - d; nv = round(h / fl) / 8; nu = round(w / 3.4) / (8 if m == 'shfar' else 12); u0 = (i * 3 % 8) / 8; v0 = (i * 5 % 8) / 8; ns = round(d / 3.4) / 8
        f = [(x1, y1, 0), (x0, y1, 0), (x0, y1, h), (x1, y1, h)]; b.add(f, [(0, 1, 2, 3)], [[(u0, v0), (u0 + nu, v0), (u0 + nu, v0 + nv), (u0, v0 + nv)]], m, False)
        for sx, g in ((x0, -1), (x1, 1)): f = [(sx, y1, 0), (sx, y0, 0), (sx, y0, h), (sx, y1, h)]; b.add(f, [(0, 1, 2, 3) if g < 0 else (3, 2, 1, 0)], [[(u0 + .3 + k * ns, v0 + .3 + z * nv) for k, z in (((0, 0), (1, 0), (1, 1), (0, 1)) if g < 0 else ((0, 1), (1, 1), (1, 0), (0, 0)))]], m, False)
        quad(b, [(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], 'ballast', cell=9); [ybox(b, x0 - o, x1 + o, y1 - .3, y1 + o, z, z + t, orn) for z, t, o in ((h - 1.0, 1.0, .5), (4.4, .5, .3))]; bx.append(box(x, y - d / 2, h / 2, w / 2, d / 2, h / 2)); top_ and top_(b, x, y - d / 2, h, w, orn)
    b2 = MB(); extra and extra(b2); s.put(b, 'talot', 'fixed', 'concrete', bx); extra and s.put(b2, 'valot', 'window', 'glass', [box(0, 0, 10, 1, 1, 1)], ghost=True, hp=9000); return s
def clock_(b, x, y, h, w, orn):
    ybox(b, x - 3.2, x + 3.2, y - 3.2, y + 3.2, h, h + 13, orn); ybox(b, x - 3.7, x + 3.7, y - 3.7, y + 3.7, h + 12.4, h + 13.2, 'trimstone'); b.lathe([(3.0, 0), (2.8, 3.0), (3.2, 3.2), (2.2, 5.6), (.9, 7.4), (.2, 8.0), (.08, 11), (0, 11)], 'shjade', 12, M=T(x, y, h + 13.2)); [b.lathe([(2.0, 0), (2.0, .1), (0, .1)], 'tubewhite', 20, M=T(x, y, rz=r) @ T(0, 3.2, h + 9.4, rx=-90)) for r in (0, 90, -90)]
    for r in (0, 90, -90): [b.tube([(0, 3.36, h + 9.4), (1.5 * math.sin(a), 3.36, h + 9.4 + 1.5 * math.cos(a))], .1, 'iron', 4, M=T(x, y, rz=r)) for a in (.6, 3.6)]
def pyramid(b, x, y, h, w, orn): z = [(w / 2 * .7, h, h + 4), (w / 2 * .5, h + 4, h + 7.5)]; [ybox(b, x - r, x + r, y - r * .8, y + r * .8, a, e, orn) for r, a, e in z]; r = w / 2 * .5; P = [(x - r, y - r * .8, h + 7.5), (x + r, y - r * .8, h + 7.5), (x + r, y + r * .8, h + 7.5), (x - r, y + r * .8, h + 7.5)]; t = (x, y, h + 7.5 + r * 2.0); [b.add([p, q, t], [(0, 1, 2)], [[(0, 0), (1, 0), (.5, 1)]], 'shjade', False) for p, q in zip(P, P[1:] + P[:1])]; b.tube([t, (x, y, t[2] + 5)], [.12, .04], 'iron', 5); b.sphere((x, y, t[2] + 5), .35, 'tubered', 8, 5)
def steps_(b, x, y, h, w, orn): [ybox(b, x - w * k / 2, x + w * k / 2, y - 6 * k, y + 6 * k, h + 3.4 * i - .1, h + 3.4 * (i + 1), orn) for i, k in enumerate((.72, .5, .3))]; [tubes(b, [(x + g * w * .15, y + 1.9, h + 10.2), (x + g * w * .15, y + 1.9, h + 17)], 'tubeblue', .12) for g in (-1, 1)]; ybox(b, x - .5, x + .5, y - .5, y + .5, h + 10, h + 17, orn)
def dome(b, x, y, h, w, orn): b.lathe([(4.2, 0), (4.2, 3.6), (4.6, 3.8), (4.1, 4.2), (3.7, 6.2), (2.6, 8.0), (1.2, 9.0), (1.0, 11), (.2, 11.6), (.08, 14), (0, 14)], orn, 16, M=T(x, y, h)); [b.box((x + 4.22 * math.cos(a), y + 4.22 * math.sin(a), h + 1.9), (.06, .9, 2.2), 'shpane', (0, 0, math.degrees(a)), ch=0) for a in np.arange(.4, 3, .5)]
def ne_(b, k, x, y, z, w, h): neon(b, k, (0, 0, 0), w, h, T(x, y + .35, z, rz=180)); ybox(b, x - w / 2, x + w / 2, y, y + .25, z - h / 2, z + h / 2, 'iron')
def ne2(b, k, x, y, z, w, h): ne_(b, k, x, y, z, w, h); [strut(b, (x + g * w * .4, y, z - h), (x + g * w * .4, y, z), .16, .16, 'iron') for g in (-1, 1)]
G_, C_, R_ = 'shgrey', 'shcream', 'shred'
def sh_ranta1(): return far_('sh_ranta1', [(-22, 14, 0, 25, 'shfar', G_, steps_), (-8, 13, -1, 18, 'shfar2', C_, None), (6, 14, 0, 29, 'shfar', G_, pyramid), (22, 16, -1, 21.6, 'shfar2', R_, None)], lambda b: (ne2(b, 'cafe', -8, -3, 20.6, 12, 3.0), ne_(b, 'kello', 13.6, 0, 15, 2.6, 7.8), ne2(b, 'sekatavara', 22, -4, 24.4, 13, 3.2)))
def sh_ranta2(): return far_('sh_ranta2', [(-23, 13, -1, 21.6, 'shfar2', C_, None), (-7, 18, 1, 28.8, 'shfar2', C_, clock_), (10, 14, 0, 18, 'shfar', G_, None), (24, 13, -1, 25, 'shfar2', C_, dome)], lambda b: (ne2(b, 'hotel', 10, -3, 21, 13, 3.2), ne_(b, 'viini', -16.6, 1, 13, 2.8, 8.4), ne_(b, 'leivos', -23, -1, 11, 9, 2.2)))
def sh_ranta3(): return far_('sh_ranta3', [(-24, 12, 0, 14.4, 'shfar', R_, None), (-9, 16, -1, 21.6, 'shfar', G_, None), (7, 14, 1, 36, 'shfar', G_, steps_), (23, 15, 0, 18, 'shfar2', C_, None)], lambda b: (ne2(b, 'teatteri', -9, -3, 24.6, 15, 3.7), ne_(b, 'silkki', 14.6, 1, 17, 3.0, 9.0), ne_(b, 'laake', -24, 0, 9, 2.6, 7.8)))
if __name__ == '__main__': main('shranta', [sh_sampan, sh_sampan2, sh_dzonkki, sh_nosturi, sh_ponttoni, sh_silta, sh_pollarit, sh_ranta1, sh_ranta2, sh_ranta3])
