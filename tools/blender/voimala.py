"""The power house of the steel works: a tall hall of pale concrete with two turbines, a gallery round two sides of it and a block with the switch room below and the control room above. x along the building, the front (-y) has the tall windows.
Run: FF_SUMMER=1 tools/blender/build.sh voimala.py voimala"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palotalot import *
XW, YD, F, G, TOP, T5 = 20.0, 9.0, .3, 4.9, 12.2, .5
def two(lo, hi, z): return lambda k: lo if k < z else hi
def skin(h, M, mats, sg=1, k=1.0):
    """One face of a wall in level bands: mats = [(up to which height, surface)...]."""
    def f(b, a, e, z, ua, ue):
        z0 = z
        for top, mt in mats:
            if top <= z0 + .01: continue
            P = band(a, e, z, ua, ue, z0, top)
            if P: P = P[::-1] if sg > 0 else P; b.add([(X, sg * h, Z) for X, Z in P], [tuple(range(len(P)))], [[(X * k, Z * k) for X, Z in P]], mt, M=M)
            z0 = max(z0, top)
            if z0 >= max(ua, ue): break
    return f
def turbine(s, id, x, y):
    """Turbine and generator on one shaft, standing on a block of concrete."""
    b = MB(); K = T(x, y, 0); b.box((0, 0, F + .5), (9.4, 3.2, 1.0), 'concrete', ch=.05, M=K); b.box((0, 0, F + 1.04), (9.0, 2.8, .1), 'iron', ch=.02, M=K); A = K @ T(0, 0, F + 1.95) @ T(ry=90)
    b.lathe([(0, -4.1), (.5, -4.1), (.62, -4.0), (.62, -3.4), (.95, -3.3), (1.05, -2.9), (1.18, -2.0), (1.28, -1.2), (1.28, -.7), (.7, -.55), (.32, -.45), (.32, 0.1)], 'turbiini', 24, M=A); [b.lathe([(r, z - .06), (r + .1, z - .06), (r + .1, z + .06), (r, z + .06)], 'turbiini', 24, M=A) for r, z in ((.98, -3.1), (1.15, -2.1), (1.27, -1.0))]; b.lathe([(.32, .1), (.9, .2), (1.22, .3), (1.22, 3.0), (.9, 3.1), (.4, 3.2), (.4, 4.0), (.3, 4.1), (0, 4.1)], 'turbiinib', 24, M=A); [b.lathe([(1.22, z - .05), (1.3, z - .05), (1.3, z + .05), (1.22, z + .05)], 'iron', 24, M=A) for z in (.5, 1.2, 1.9, 2.6)]
    b.box((-2.2, 0, F + 1.95), (3.2, 2.66, .16), 'iron', ch=.02, M=K); [b.box((-3.6 + i * .42, sy * 1.36, F + 1.95), (.09, .09, .3), 'steel', M=K) for i in range(8) for sy in (-1, 1)]; b.box((1.6, 0, F + 1.35), (3.0, 2.3, .55), 'turbiinib', ch=.04, M=K); [b.tube([(-3.0, sy * .9, F + 1.0), (-3.0, sy * 1.25, F + 1.5), (-3.0, sy * 1.0, F + 2.4), (-3.0, 0, F + 3.2)], .2, 'greypaint', 9, M=K) for sy in (-1, 1)]; b.tube([(-3.0, 0, F + 3.0), (-3.0, 0, F + 3.55), (-3.0, 1.3, F + 3.7), (-3.0, 6.0, F + 3.7)], .3, 'greypaint', 11, M=K); [b.lathe([(.3, -.05), (.42, -.05), (.42, .05), (.3, .05)], 'greypaint', 12, M=K @ T(-3.0, yy, F + 3.7) @ T(rx=90)) for yy in (1.8, 4.0)]; b.lathe([(.36, -.03), (.42, -.03), (.42, .03), (.36, .03), (.36, -.03)], 'villar', 16, M=K @ T(-3.0, 2.6, F + 4.35)); b.tube([(-3.0, 2.6, F + 3.9), (-3.0, 2.6, F + 4.36)], .035, 'iron', 6, M=K)
    s.put(b, id, 'fixed', 'steel', [mbox(K, (0, 0, F + .5), (4.7, 1.6, .55)), mbox(K, (-2.2, 0, F + 1.95), (1.9, 1.05, .95)), mbox(K, (1.6, 0, F + 1.9), (1.5, 1.0, .95)), mbox(K, (3.7, 0, F + 1.9), (.5, .4, .4)), mbox(K, (-3.0, 3.6, F + 3.7), (.3, 2.4, .3))])
def voimala():
    s = Set('voimala'); s.sky = .95; q = random.Random(4); X0, X1, Y0, Y1 = -XW, XW, -YD, YD; W, D = 2 * XW, 2 * YD; SX = 9.6  # the switch block begins here
    S, E, N, O = T(X0, Y0 + T5 / 2, 0), T(X1 - T5 / 2, Y0 + T5, 0, 0, 0, 90), T(X1, Y1 - T5 / 2, 0, 0, 0, 180), T(X0 + T5 / 2, Y1 - T5, 0, 0, 0, -90); Li = D - 2 * T5
    out = lambda M: skin(T5 / 2, M, [(F + .9, 'concrete'), (99, 'voimab')], -1); inn = lambda M: skin(T5 / 2, M, [(F + 1.8, 'palog'), (99, 'palow')])
    full = knots([(0, TOP), (W, TOP)], 0, 1); tall = [(x - 1.5, x + 1.5, 1.7, 10.4) for x in (13.2, 18.0, 22.8, 27.4)]; hs = [(3.6, 8.2, 0, 5.0), (4.2, 7.6, 7.0, 10.4), *tall, (34.2, 35.6, 0, 2.7), *[(x, x + 1.5, 1.4, 3.4) for x in (30.8, 37.4)], *[(x, x + 1.5, 6.2, 8.6) for x in (30.8, 34.1, 37.4)]]
    b = MB(); B = []; wallx(b, B, S, 0, W, -.3, full, hs, T5, out(S), inn(S), end=(True, True), sill='concrete'); [b.box((x, -T5 / 2 - .16, 5.9), (.62, .32, 11.4), 'voimab', M=S, grain=2) for x in (.5, 10.9, 15.6, 20.4, 25.1, 29.6, 39.5)]; b.box((5.9, -T5 / 2 - .7, 5.35), (6.4, 1.5, .22), 'concrete', M=S, ch=.02); b.box((W / 2, -T5 / 2 - .22, TOP - .35), (W, .5, .5), 'voimab', M=S, grain=0); s.put(b, 's', 'fixed', 'concrete', B)
    tn = knots([(0, TOP), (22, TOP), (25, 9.4), (28, 8.2), (30.5, 10.6), (32, TOP), (W, TOP)], .3, 9); hn = [(1.2, 2.7, 6.2, 8.6), (4.6, 6.1, 6.2, 8.6), (7.9, 9.3, 0, 2.6), *[(x - 1.5, x + 1.5, G + 1.4, 10.4) for x in (13.2, 18.0, 22.8, 34.6)], (17.4, 18.8, 0, 2.7)]; b = MB(); B = []; wallx(b, B, N, 0, W, -.3, tn, hn, T5, out(N), inn(N), sill='concrete'); [b.box((x, -T5 / 2 - .16, 5.9 if x < 23 or x > 32 else 3.6), (.62, .32, 11.4 if x < 23 or x > 32 else 7.0), 'voimab', M=N, grain=2) for x in (.5, 10.9, 15.6, 20.4, 29.6, 37, 39.5)]; s.put(b, 'n', 'fixed', 'concrete', B)
    fl = knots([(0, TOP), (Li, TOP)], 0, 1); b = MB(); B = []; wallx(b, B, E, 0, Li, -.3, fl, [(x, x + 1.5, z, z + 2.3) for x in (2.0, 7.4, 12.8) for z in (1.3, 6.2)], T5, out(E), inn(E), end=(False, False), sill='concrete'); s.put(b, 'e', 'fixed', 'concrete', B)
    b = MB(); B = []; to = knots([(0, TOP), (Li, TOP)], 0, 1); wallx(b, B, O, 0, Li, -.3, to, [(5.4, 6.2, 0, .9), (6.2, 8.6, 0, 3.1), (8.6, 9.5, 0, 2.2), (6.7, 8.2, 3.1, 3.7), (3.2, 5.6, 6.3, 10.0), (11.4, 13.8, 6.3, 10.0)], T5, out(O), inn(O), end=(False, False), sill='brick'); s.put(b, 'w', 'fixed', 'concrete', B)
    b = MB(); [pane(b, a, e, z, t, 4, round((t - z) / .85), q, .42, S) for a, e, z, t in hs if z > .5]; [pane(b, a, e, z, t, 4 if e - a > 2 else 2, max(2, round((t - z) / .85)), q, .3, N) for a, e, z, t in hn if z > .5 and not 23 < a < 31]; [pane(b, x, x + 1.5, z, z + 2.3, 2, 3, q, .45, E) for x in (2.0, 7.4, 12.8) for z in (1.3, 6.2)]; [pane(b, a, e, 6.3, 10.0, 3, 5, q, .3, O) for a, e in ((3.2, 5.6), (11.4, 13.8))]; s.put(b, 'g', 'window', 'glass', [mbox(S, ((a + e) / 2, 0, (z + t) / 2), ((e - a) / 2, .03, (t - z) / 2)) for a, e, z, t in hs if z > .5], ghost=True)
    # floor and the wall of the switch block
    b = MB(); i0 = T5; b.add([(X0 + i0, Y0 + i0, F), (SX, Y0 + i0, F), (SX, Y1 - i0, F), (X0 + i0, Y1 - i0, F)], [(0, 1, 2, 3)], [[(X0, Y0), (SX, Y0), (SX, Y1), (X0, Y1)]], 'checker'); b.add([(SX, Y0 + i0, F), (X1 - i0, Y0 + i0, F), (X1 - i0, Y1 - i0, F), (SX, Y1 - i0, F)], [(0, 1, 2, 3)], [[(SX, Y0), (X1, Y0), (X1, Y1), (SX, Y1)]], 'marble'); B = [box(0, 0, F / 2 - .3, XW - .05, YD - .05, F / 2 + .3)]
    for M, a, e in ((S, 3.6, 8.2), (S, 34.2, 35.6), (N, 7.9, 9.3), (N, 17.4, 18.8), (O, 5.4, 9.5)): b.add([(a, -T5 / 2, F), (e, -T5 / 2, F), (e, T5 / 2, F), (a, T5 / 2, F)], [(0, 1, 2, 3)], [[(a, 0), (e, 0), (e, .5), (a, .5)]], 'concrete', M=M); b.box(((a + e) / 2, -T5 / 2 - .3, F / 2 - .12), (e - a + .5, .6, F - .06), 'concrete', M=M, ch=.03); B.append(mbox(M, ((a + e) / 2, -T5 / 2 - .3, F / 2 - .17), ((e - a) / 2 + .25, .3, F / 2 - .05)))
    s.put(b, 'fl', 'fixed', 'concrete', B); P = T(SX + .15, Y0 + T5, 0, 0, 0, 90); b = MB(); B = []; hp_ = [(3.0, 4.4, 0, 2.6), (12.4, 13.8, 0, 2.6), (14.4, 15.8, G, G + 2.4), *[(x, x + 2.6, G + 1.0, G + 2.6) for x in (1.2, 5.0, 8.8)]]; wallx(b, B, P, 0, Li, F, fl, hp_, .3, skin(.15, P, [(F + 1.8, 'palog'), (99, 'palow')], -1), skin(.15, P, [(G, 'palow'), (G + 1.4, 'palov'), (99, 'palow')]), end=(False, False), sill='concrete'); s.put(b, 'p', 'fixed', 'concrete', B)
    # upper floor of the block, the gallery, its railing
    b = MB(); B = []; slab_(b, B, SX + .3, X1 - T5, line(Y0 + T5), line(4.9), G, q, 'parquet', 3, False); slab_(b, B, SX + .3, 12.0, line(4.9), line(Y1 - T5), G, q, 'parquet', 3, False); slab_(b, B, 16.9, X1 - T5, line(4.9), line(Y1 - T5), G, q, 'parquet', 3, False); s.put(b, 'uf', 'fixed', 'concrete', B)
    b = MB(); B = []; slab_(b, B, X0 + T5, SX, line(6.3), line(Y1 - T5), G, q, 'concrete', 3.4, False, .2); slab_(b, B, X0 + T5, X0 + T5 + 2.2, line(-3.6), line(6.3), G, q, 'concrete', 2.2, False, .2); [strut(b, (x, 6.4, F), (x, 6.4, G - .2), .3, .3, 'concrete') for x in (-15.4, -10.0, -4.6, .8, 6.2)]; [strut(b, (X0 + T5 + 2.05, y, F), (X0 + T5 + 2.05, y, G - .2), .3, .3, 'concrete') for y in (-3.4, 1.6)]; B += [box(x, 6.4, G / 2, .15, .15, G / 2 - .1) for x in (-15.4, -10.0, -4.6, .8, 6.2)] + [box(X0 + T5 + 2.05, y, G / 2, .15, .15, G / 2 - .1) for y in (-3.4, 1.6)]; s.put(b, 'ga', 'fixed', 'concrete', B)
    gx = X0 + T5 + 2.2; runs = [((SX, 6.33), (1.8, 6.33)), ((-.4, 6.33), (gx, 6.33)), ((gx, 6.33), (gx, -3.6))]; b = MB(); B = []
    for p, r in runs:
        L = math.dist(p, r); m = max(2, round(L / 1.4)); [b.tube([(*p, G + z), (*r, G + z)], .024, 'iron', 5, caps=False) for z in (.35, .7, 1.05)]; [b.tube([(p[0] + (r[0] - p[0]) * i / m, p[1] + (r[1] - p[1]) * i / m, G), (p[0] + (r[0] - p[0]) * i / m, p[1] + (r[1] - p[1]) * i / m, G + 1.05)], .026, 'iron', 5, caps=False) for i in range(m + 1)]; A = along((*p, G + 1.03), (*r, G + 1.03)); B += [mbox(A, (L / 2, 0, 0), (L / 2, .025, .04)), mbox(A, (L / 2, 0, -.42), (L / 2, .02, .03))]
    s.put(b, 'gr', 'fixed', 'steel', B)
    # iron stair from the hall floor to the west end of the gallery; concrete stair in the block
    n = 26; h = (G - F) / n; run = .29; xa = X0 + T5 + 1.1; ya = -3.6 - n * run + 0; ya = max(Y0 + T5 + .35, ya); run = (-3.6 - ya) / n; b = MB(); B = []
    if run < .24:  # the hall is too short for one straight flight: it comes in from the side
        run = .27; x2 = gx + n * run; [b.box((x2 - (i + .5) * run, -4.3 + .1, F + (i + 1) * h - .02), (run + .02, 1.2, .035), 'rust', grain=1) for i in range(n)]; B = [box(x2 - (i + .5) * run, -4.2, F + (i + 1) * h - .07, run / 2 + .01, .6, .07) for i in range(n)]; [strut(b, (x2, y, F - .02), (gx, y, G - .06), .05, .26, 'iron') for y in (-4.8, -3.6)]; [b.tube([(x2 - n * run * t, y, F + (G - F) * t), (x2 - n * run * t, y, F + (G - F) * t + 1.0)], .022, 'iron', 5, caps=False) for y in (-4.8, -3.6) for t in (0, .25, .5, .75, 1)]; [b.tube([(x2, y, F + z), (gx, y, G + z)], .022, 'iron', 5, caps=False) for y in (-4.8, -3.6) for z in (.5, 1.0)]; slab_(b, B, X0 + T5, gx, line(-4.8), line(-3.6), G, q, 'concrete', 3, False, .2)
        [strut(b, (gx - .1, y, F), (gx - .1, y, G - .2), .16, .16, 'iron') for y in (-4.7,)]
        [b.tube([(X0 + T5, -4.78, G + z), (gx, -4.78, G + z)], .024, 'iron', 5, caps=False) for z in (.5, 1.05)]; B.append(box((X0 + T5 + gx) / 2, -4.78, G + 1.0, (gx - X0 - T5) / 2, .03, .05)); B += [mbox(along((x2, y, F + 1.0), (gx, y, G + 1.0)), (math.hypot(n * run, G - F) / 2, 0, 0), (math.hypot(n * run, G - F) / 2, .025, .03)) for y in (-4.8, -3.6)]
    s.put(b, 'st', 'fixed', 'steel', B)
    b = MB(); B = []; n = 28; h = (G - F) / n; m = n // 2; run = .27; xs = 12.2 + .6
    for lane, (y0, y1), sg, zz in ((0, (5.0, 6.65), 1, F), (1, (6.8, 8.45), -1, F + (G - F) / 2)):
        x0 = xs if sg > 0 else xs + (m - 1) * run
        for t in range(m - 1): x = x0 + sg * (t + .5) * run; ybox(b, x - run / 2 - .015, x + run / 2 + .015, y0, y1, zz + (t + 1) * h - .16, zz + (t + 1) * h, 'concrete'); B.append(box(x, (y0 + y1) / 2, zz + (t + 1) * h - .08, run / 2 + .012, (y1 - y0) / 2, .08))
    xl = xs + (m - 1) * run; zl = F + (G - F) / 2; ybox(b, xl, 16.9, 4.95, 8.49, zl - .2, zl, 'concrete'); B.append(box((xl + 16.9) / 2, 6.72, zl - .1, (16.9 - xl) / 2, 1.77, .1)); ybox(b, 11.98, xs + .02, 6.7, 8.49, G - .24, G, 'concrete'); B.append(box((12.0 + xs) / 2, 7.6, G - .12, (xs - 12.0) / 2, .89, .12)); ybox(b, 12.0, xl, 6.68, 6.77, F, G + .95, 'palow'); B.append(box((12.0 + xl) / 2, 6.72, (F + G + .95) / 2, (xl - 12.0) / 2, .05, (G + .95 - F) / 2)); s.put(b, 'bt', 'fixed', 'concrete', B); b = MB(); [b.tube([(12.0, 4.92, G + z), (16.9, 4.92, G + z), (16.9, 8.4, G + z)], .024, 'iron', 5, caps=False) for z in (.5, 1.0)]; [b.tube([(x, 4.92, G), (x, 4.92, G + 1.0)], .024, 'iron', 5, caps=False) for x in (12.0, 13.6, 15.2, 16.9)]; s.put(b, 'br', 'fixed', 'steel', [box(14.45, 4.92, G + 1.0, 2.45, .03, .04), box(16.9, 6.7, G + 1.0, .03, 1.75, .04)])
    # roof: beams and slabs, a great hole over the second turbine
    hole = lambda x, y: math.hypot((x - 1.5) / 6.6, (y - 2.6) / 5.6) + .12 * math.sin(x * 2.1 + y) + .1 * math.sin(y * 2.7 - x); b = MB(); B = []
    for x in np.arange(-15, 20, 5.0):
        seg = [(Y0 + T5, Y1 - T5)] if hole(x, 2.6) > 1 else [(Y0 + T5, 2.6 - 5.4 * math.sqrt(max(0, 1 - ((x - 1.5) / 6.6) ** 2)) + .6)]; [b.box((x, (u + v) / 2, TOP - .55), (.34, v - u, .7), 'concrete', grain=1) for u, v in seg]; B += [box(x, (u + v) / 2, TOP - .55, .17, (v - u) / 2, .35) for u, v in seg]
    xa, xb, m = X0 + T5, X1 - T5, 20; Y = [Y0 + T5 + (2 * YD - 2 * T5) * j / m for j in range(m + 1)]; scan = np.linspace(xa, xb, 1600)
    def lip(y):  # where the hole begins and ends on this line across the roof
        i = [x for x in scan if hole(x, y) < 1]; return (i[0], i[-1]) if i else None
    for y0, y1 in zip(Y, Y[1:]):
        g0, g1 = lip(y0), lip(y1); mid = lambda g: ((g[0] + g[1]) / 2,) * 2
        if not g0 and not g1: parts = [(xa, xb, xa, xb)]
        else: g0, g1 = g0 or mid(g1), g1 or mid(g0); parts = [(xa, g0[0], xa, g1[0]), (g0[1], xb, g1[1], xb)]
        for k, (u0, v0, u1, v1) in enumerate(parts):
            b.add([(u0, y0, TOP), (v0, y0, TOP), (v1, y1, TOP), (u1, y1, TOP)], [(0, 1, 2, 3)], [[(u0, y0), (v0, y0), (v1, y1), (u1, y1)]], 'tar'); b.add([(v0, y0, TOP - .2), (u0, y0, TOP - .2), (u1, y1, TOP - .2), (v1, y1, TOP - .2)], [(0, 1, 2, 3)], [[(v0, y0), (u0, y0), (u1, y1), (v1, y1)]], 'palow'); lo, hi = (u0 + u1) / 2, (v0 + v1) / 2; B.append(box((lo + hi) / 2, (y0 + y1) / 2, TOP - .1, (hi - lo) / 2, (y1 - y0) / 2, .1))
            if len(parts) > 1:
                p, r, sg = ((v0, y0), (v1, y1), 1) if k == 0 else ((u1, y1), (u0, y0), -1); L = math.dist(p, r); b.add([(*p, TOP - .2), (*r, TOP - .2), (*r, TOP), (*p, TOP)], [(0, 1, 2, 3)], [[(0, 0), (L, 0), (L, .2), (0, .2)]], 'concrete')
                for o in (.25, .75): X, Yy = p[0] + (r[0] - p[0]) * o, p[1] + (r[1] - p[1]) * o; b.tube([(X - sg * .05, Yy, TOP - .1), (X + sg * .4, Yy + q.uniform(-.1, .1), TOP - .18), (X + sg * q.uniform(.5, .9), Yy + q.uniform(-.2, .2), TOP - q.uniform(.4, 1.1))], .012, 'rust', 4, caps=False)
    s.put(b, 'r', 'fixed', 'concrete', B)
    turbine(s, 't0', -8.6, -2.6); turbine(s, 't1', 2.6, -2.6); b = MB(); B = []; heap(b, B, 3.0, 3.2, 6.4, 4.4, 1.15, 7, ('concrete', 'concrete', 'brick'), 40, 'murska', F)
    for (x, y, z), (w, d, t), r in (((3.4, 1.6, 1.5), (4.2, 2.6, .2), (24, 8, 16)), ((.6, 4.2, .95), (2.4, 2.0, .2), (-10, -26, 40)), ((5.4, 4.4, .8), (2.2, 1.6, .2), (12, 22, -20))): b.box((x, y, z), (w, d, t), 'concrete', r, ch=.01); B.append(mbox(T(x, y, z, *r), (0, 0, 0), (w / 2, d / 2, t / 2)))
    s.put(b, 'h', 'fixed', 'concrete', B)
    # switch room: panels of marble with dials and levers; control desk upstairs
    b = MB(); B = []
    for i in range(6):
        for x, rz in ((13.2, 90), (17.0, 90)):
            y = -7.2 + i * 1.62
            if (i, x) in ((2, 13.2), (3, 17.0)): continue
            M = T(x, y, F, 0, 0, rz); b.box((0, 0, 1.15), (1.5, .08, 2.2), 'marble', M=M, ch=.01); [b.box((sx * .72, .12, 1.15), (.05, .2, 2.3), 'iron', M=M) for sx in (-1, 1)]; [disc_(b, M, dx, 1.85, .13) for dx in (-.42, 0, .42)]; [b.box((dx, -.1, 1.25), (.05, .12, .36), 'brass', (q.choice((-28, 28)), 0, 0), M=M) for dx in (-.5, -.2, .1, .42)]; b.box((0, -.06, .72), (1.1, .05, .22), 'iron', M=M); B.append(mbox(M, (0, .05, 1.15), (.75, .1, 1.15)))
    s.put(b, 'sw', 'fixed', 'stone', B); b = MB(); K = T(12.6, -1.6, G, 0, 0, 90); b.box((0, 0, .42), (7.6, .8, .84), 'greentrim', ch=.02, M=K); b.box((0, -.1, 1.0), (7.6, .55, .08), 'marble', (28, 0, 0), M=K); [b.lathe([(0, .02), (.09, .02), (.1, 0)], 'white', 12, M=K @ T(-3.5 + .5 * i, -.12, 1.05, 28)) for i in range(15)]; s.put(b, 'cd', 'fixed', 'wood', [mbox(K, (0, 0, .5), (3.8, .42, .55))])
    s.mark('door', -14, Y0 - 2, 0); return s
def disc_(b, M, x, z, r): b.lathe([(r, 0), (r + .02, .03), (r - .01, .05), (0, .05)], 'iron', 14, M=M @ T(x, -.04, z) @ T(rx=90)); b.lathe([(r - .015, .055), (0, .056)], 'white', 14, M=M @ T(x, -.04, z) @ T(rx=90)); b.box((x + .02, -.105, z + .03), (.012, .012, .12), 'iron', (0, 35, 0), M=M)
VOIMALA = [voimala]
if __name__ == '__main__': main('voimala', VOIMALA)
