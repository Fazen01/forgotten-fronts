"""Tea garden in Shanghai: tea house on posts in the pond, bridge with bends, white garden walls, guest hall, covered walk. Run: pk.sh shteetarha shteetarha"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shkit import *
import hanhai as H
from hanhai import pillar, pan, wing, hn, crest, scroll, qiang, fang, jar
def swung(s, id, r0, r1, z0, z1, lift=.42, m=6, n=8, hp=110, slabs=3, cut=1):
    """Roof on four sides from the square r1 up to the square r0, the corners swing up. cut: pieces per side."""
    zf = lambda x, r: z1 - (z1 - z0) * ((r - r0) / (r1 - r0)) ** .82 + lift * (abs(x) / max(1e-6, r)) ** 4 * ((r - r0) / (r1 - r0)) ** 3
    for k in range(4):
        M = T(rz=90 * k)
        for c in range(cut):
            b = MB(); v = []; uv = []; N = n // cut
            for j in range(m + 1):
                r = r0 + (r1 - r0) * j / m
                for i in range(N + 1): x = r * (-1 + 2 * (c * N + i) / n); v.append((x, -r, zf(x, r))); uv.append((x, -r * 1.22))
            f = [(j * (N + 1) + i, (j + 1) * (N + 1) + i, (j + 1) * (N + 1) + i + 1, j * (N + 1) + i + 1) for j in range(m) for i in range(N)]; b.add(v, f, [[uv[q] for q in g] for g in f], 'tongwa', True, M); b.add([(x, y, z - .07) for x, y, z in v], [g[::-1] for g in f], [[uv[q] for q in g[::-1]] for g in f], 'planks', True, M); e = v[-(N + 1):]
            for i in range(N): p, q = e[i], e[i + 1]; quad(b, [(p[0], p[1], p[2] - .09), (q[0], q[1], q[2] - .09), (q[0], q[1], q[2] + .04), (p[0], p[1], p[2] + .04)], 'tongwa', M, [(p[0], 0), (q[0], 0), (q[0], .1), (p[0], .1)], 9)
            if c == 0: b.tube([(-(r + (.1 if j == m else 0)), -r - (.1 if j == m else 0), zf(r, r) + .06 + (.08 if j == m else 0)) for j in range(m + 1) for r in [r0 + (r1 - r0) * j / m]], .085, 'tongwa', 7, caps=True, M=M)
            bx = []
            for j in range(slabs): a, e_ = r0 + (r1 - r0) * j / slabs, r0 + (r1 - r0) * (j + 1) / slabs; w = (a + e_) / 2; bx.append(mbox(M, (w * (-1 + (2 * c + 1) / cut), -w, (zf(0, a) + zf(0, e_)) / 2 - .02), (w / cut, (e_ - a) / 2, .06 + (zf(0, a) - zf(0, e_)) / 2)))
            s.put(b, f'{id}{k}{c}', 'roof', 'brick', bx, hp=hp)
    return zf
def sh_teetupa():
    """Tea house of two floors. Height 0 = the water; the floor lies .55 above it."""
    s = town('sh_teetupa'); F, U, Z = .55, 4.0, 6.95; A, R_, G = 3.6, 2.9, 5.1; b = MB(); B = []; q = random.Random(4)
    ybox(b, -G, G, -G, G, F - .22, F - .02, 'granite', ch=.02); quad(b, [(-G + .02, -G + .02, F), (G - .02, -G + .02, F), (G - .02, G - .02, F), (-G + .02, G - .02, F)], 'floor', cell=1); B.append(box(0, 0, F - .11, G, G, .11)); [(b.lathe([(.26, -1.9), (.24, F - .2)], 'granite', 9, M=T(x, y), smooth=False), B.append(box(x, y, -.7, .2, .2, 1.0))) for x in (-4.6, 0, 4.6) for y in (-4.6, 0, 4.6)]; s.put(b, 'laatta', 'fixed', 'wood', B)
    # posts of the gallery and of the room
    for i, (x, y) in enumerate([(x, y) for x in (-4.85, -1.7, 1.7, 4.85) for y in (-4.85, 4.85)] + [(x, y) for x in (-4.85, 4.85) for y in (-1.7, 1.7)]): b = MB(); pillar(b, x, y, F, 3.35, .11); s.put(b, f'pg{i}', 'beam', 'wood', [box(x, y, (F + 3.3) / 2, .1, .1, (3.3 - F) / 2)], hp=260)
    b = MB(); P = [(x, y) for x in (-A, -1.2, 1.2, A) for y in (-A, A)] + [(x, y) for x in (-A, A) for y in (-1.2, 1.2)]; [pillar(b, x, y, F, U - .1, .13) for x, y in P]; s.put(b, 'ph', 'fixed', 'wood', [box(x, y, (F + U) / 2, .12, .12, (U - F) / 2) for x, y in P])
    b = MB(); B = []
    for k in range(4):
        M = T(rz=90 * k); ybox(b, -A, A, -A - .09, -A + .09, U - .62, U - .16, 'lack', M); [hn(b, 'beam', (x, -A - .096, U - .39), 2.3, .4, M) for x in (-2.4, 0, 2.4)]; B.append(mbox(M, (0, -A, U - .39), (A, .09, .23))); ybox(b, -4.85, 4.85, -4.93, -4.77, 3.12, 3.36, 'lack', M); [hn(b, 'beam2', (x, -4.936, 3.24), 3.1, .2, M) for x in (-3.27, 0, 3.27)]; B.append(mbox(M, (0, -4.85, 3.24), (4.85, .08, .12)))
    s.put(b, 'palkit', 'fixed', 'wood', B)
    for k in range(4):
        M = T(rz=90 * k) @ T(0, -A)
        for i, xm in enumerate((-2.4, 2.4)):
            mpanel(s, f'al{k}{i}', M, xm - 1.08, xm + 1.08, F, F + .85, [], 'shwhite', 'whitel', .2, seed=k * 3 + i, mat='brick', hp=150, core='wallbrick'); b = MB(); ybox(b, xm - 1.08, xm + 1.08, -.15, .15, F + .85, F + .91, 'lack', M); s.put(b, f'll{k}{i}', 'window', 'wood', [mbox(M, (xm, 0, F + .88), (1.08, .15, .03))], hp=30)
            [pan(s, f'pa{k}{i}{j}', M, xm + (j - .5) * 1.08, 1.05, F + .91, U - .64, 'win' if (k + i + j) % 5 else 'torn') for j in range(2)]
        [wing(s, f'ov{k}{g + 1}', M, g * .55, 1.06, U - .66 - F, F, g, 100, .02) for g in (-1, 1)]
        for i, (a, e) in enumerate(((-4.85, -1.7), (1.7, 4.85))): railing(s, f'ka{k}{i}', T(rz=90 * k), a + .11, e - .11, -4.85, F, .85, posts=1.5)
    # stairs and upper floor
    deck(s, 'ul', -A - .1, A + .1, -A - .1, A + .1, U, 'floor', 2, 2, hole=(1.55, 2.75, -2.3, 2.1), ceiling='planks', hp=400, cx=[1.0], cy=[0]); flight(s, 'st', T(2.15, -2.35, F), 1.1, U - F, 17, .265, 1, 'floor', 'lack'); rail(s, 'rl', [(1.5, 2.1), (1.5, -2.36), (2.8, -2.36)], U, mat='lack')
    b = MB(); P = [(x, y) for x in (-R_, -1.0, 1.0, R_) for y in (-R_, R_)] + [(x, y) for x in (-R_, R_) for y in (-1.0, 1.0)]; [pillar(b, x, y, U, Z - .1, .1, stone=False) for x, y in P]; B = [box(x, y, (U + Z) / 2, .1, .1, (Z - U) / 2) for x, y in P]
    for k in range(4): M = T(rz=90 * k); ybox(b, -R_, R_, -R_ - .08, -R_ + .08, Z - .42, Z - .1, 'lack', M); [hn(b, 'beam', (x, -R_ - .086, Z - .26), 2.8, .29, M) for x in (-1.45, 1.45)]; B.append(mbox(M, (0, -R_, Z - .26), (R_, .08, .16)))
    s.put(b, 'py', 'fixed', 'wood', B)
    for k in range(4):
        M = T(rz=90 * k) @ T(0, -R_)
        for i, xm in enumerate((-1.95, 0, 1.95)): w = 1.7 if i != 1 else 1.8; b = MB(); ybox(b, xm - w / 2, xm + w / 2, -.05, .05, U, U + .85, 'lack', M); ybox(b, xm - w / 2, xm + w / 2, -.12, .12, U + .85, U + .91, 'lack', M); s.put(b, f'ub{k}{i}', 'panel', 'wood', [mbox(M, (xm, 0, U + .45), (w / 2, .06, .46))], hp=90); (i != 1 or k == 1) and pan(s, f'up{k}{i}', M, xm, w - .02, U + .91, Z - .44, 'win')
    swung(s, 'k0', R_ + .1, 5.95, 3.42, 4.78, .5, 5, 10, cut=2); zf = swung(s, 'k1', .14, 4.2, Z - .12, Z + 2.65, .62, 7, 10, cut=2); b = MB(); b.lathe([(0, -.1), (.26, -.08), (.28, .04), (.13, .1), (.24, .28), (.26, .4), (.16, .54), (.06, .62), (.035, .84), (0, .87)], 'goldp', 12, M=T(0, 0, Z + 2.65)); s.put(b, 'nuppi', 'beam', 'brick', [box(0, 0, Z + 2.9, .2, .2, .45)], hp=60)
    b = MB(); quad(b, [(-R_, R_, Z - .08), (R_, R_, Z - .08), (R_, -R_, Z - .08), (-R_, -R_, Z - .08)], 'planks', cell=1); s.put(b, 'uk', 'fixed', 'wood', [box(0, 0, Z - .04, R_, R_, .04)])
    roundtable(s, 'rt0', -1.7, -1.6, F, .62, None, 4, 1); roundtable(s, 'rt1', -1.6, 1.9, F, .62, 'velvet', 4, 2); counter(s, 'tiski', T(.4, 2.6, F, rz=180), 2.0, 1.0, .55, 'lack', 'lack'); roundtable(s, 'rt2', -1.2, .2, U, .6, None, 4, 3); lanterns(s, 'ly', I4, [(x, y, 2.62, .2) for x in (-3.3, 0, 3.3) for y in (-4.85, 4.85)] + [(x, y, 2.62, .2) for x in (-4.85, 4.85) for y in (-3.3, 0, 3.3)])
    [bulb(s, x, y, z, id=f'lamp{i}', shade='home') for i, (x, y, z) in enumerate(((-1.2, 0, F + 2.5), (-.8, .4, U + 2.1)))]; return s
def sh_mutka():
    """Bridge with bends over the pond, along x, 14 m. Height 0 = the water; the walkway lies .55 above it."""
    s = town('sh_mutka'); F, w = .55, 1.05; P = [(-7, 0), (-5.0, 1.5), (-2.6, -1.5), (-.0, 1.5), (2.6, -1.5), (5.0, 1.5), (7, 0)]; P = [(-7.6, 0)] + P[:1] and [(-7.0, 0.0), (-5.4, 0.0), (-3.4, 1.9), (-1.2, -1.9), (1.2, 1.9), (3.4, -1.9), (5.4, 0.0), (7.0, 0.0)]; n = len(P)
    def off(i, g):
        d = lambda a, e: V((e[0] - a[0], e[1] - a[1], 0)).normalized(); p = V((*P[i], 0)); a = d(P[i - 1], P[i]) if i else d(P[0], P[1]); e = d(P[i], P[i + 1]) if i < n - 1 else a; m = (a + e).normalized(); nn = V((-m.y, m.x, 0)); c = max(.45, V((-a.y, a.x, 0)).dot(nn)); return p + nn * (g * w / c)
    L, R = [off(i, 1) for i in range(n)], [off(i, -1) for i in range(n)]; b = MB(); B = []
    for i in range(n - 1):
        a, e, c, d = L[i], L[i + 1], R[i], R[i + 1]; up = lambda v, z: (v[0], v[1], z); quad(b, [up(c, F), up(d, F), up(e, F), up(a, F)], 'granite', cell=1.1); quad(b, [up(a, F - .24), up(e, F - .24), up(d, F - .24), up(c, F - .24)], 'granite', cell=9); quad(b, [up(c, F - .24), up(d, F - .24), up(d, F), up(c, F)], 'granite', cell=1.1); quad(b, [up(e, F - .24), up(a, F - .24), up(a, F), up(e, F)], 'granite', cell=1.1)
        K = along((*P[i], F - .12), (*P[i + 1], F - .12)); l = math.dist(P[i], P[i + 1]); B.append(mbox(K, (l / 2, 0, 0), (l / 2 + .25, w, .12)))
    for i in range(1, n - 1): [(ybox(b, x - .13, x + .13, y - .13, y + .13, -1.8, F - .2, 'granite'), B.append(box(x, y, -.6, .13, .13, 1.0))) for x, y in ((P[i][0], P[i][1]),)]
    s.put(b, 'kansi', 'fixed', 'rock', B)
    for g, E in ((1, L), (-1, R)):
        for i in range(n - 1):
            a, e = V(E[i]), V(E[i + 1]); K = along((a[0], a[1], F), (e[0], e[1], F)); l = (e - a).length; b = MB(); y = -g * .12; m = max(1, round(l / 1.5)); c0, c1 = .1, l - .1; ybox(b, c0, c1, y - .05, y + .05, .42, .52, 'granite', K); ybox(b, c0, c1, y - .035, y + .035, .1, .16, 'granite', K); [ybox(b, c0 + (c1 - c0) * k / m - .06, c0 + (c1 - c0) * k / m + .06, y - .06, y + .06, 0, .64, 'granite', K, ch=.01) for k in range(m + (1 if i == n - 2 else 0))]; [ybox(b, c0 + (c1 - c0) * (k + .3) / m, c0 + (c1 - c0) * (k + .7) / m, y - .03, y + .03, .16, .42, 'granite', K) for k in range(m)]; s.put(b, f'kaide{g + 1}{i}', 'panel', 'rock', [mbox(K, (l / 2, y, .28), (l / 2 - .1, .05, .28))], hp=150)
    return s
def white(name, L, **k): return qiang(name, L, 2.9, 'shwhite', **k)
def sq_a(): return white('sq_a', 4.0)
def sq_b(): return white('sq_b', 2.0, seed=3)
def sq_c(): return white('sq_c', 4.0, low=(2.5, .8), seed=6)
def sq_kuu(): return qiang('sq_kuu', 4.0, 3.2, 'shwhite', moon=True)
def sq_ikkuna():
    """Garden wall with a window of tiles set as flowers: one can look and shoot through."""
    s = Set('sq_ikkuna'); L, h, th = 4.0, 2.9, .34; M = T(-L / 2, 0); hs = [(1.25, 2.75, 1.05, 2.25)]; [mpanel(s, f'f{i}', M, a, e, -.4, .5, [], 'wallbrick', 'wallbrick', th + .06, seed=i, mat='brick', hp=200, ends=(i == 0, i == 1), core='wallbrick') for i, (a, e) in enumerate(((0, 2), (2, 4)))]; mpanel(s, 'w', M, 0, L, .5, h, hs, 'shwhite', 'shwhite', th, seed=5, mat='brick', hp=160, ends=(True, True), core='wallbrick')
    b = MB(); [ybox(b, x0, x1, -th / 2 - .04, th / 2 + .04, z0, z1, 'wallstone', M) for x0, x1, z0, z1 in ((1.17, 1.29, .97, 2.33), (2.71, 2.83, .97, 2.33), (1.29, 2.71, .97, 1.09), (1.29, 2.71, 2.21, 2.33))]; s.put(b, 'kehys', 'fixed', 'brick', [mbox(M, (1.23, 0, 1.65), (.06, th / 2, .68)), mbox(M, (2.77, 0, 1.65), (.06, th / 2, .68))]); b = MB()
    for i in range(5):
        for j in range(4): cx, cz = 1.29 + .284 * (i + .5), 1.09 + .28 * (j + .5); [b.tube([(cx + sx * .142, 0, cz + sz * .14), (cx + sx * .05, 0, cz + sz * .02), (cx + sx * .0, 0, cz + sz * .06)][:2], .016, 'wallbrick', 4, M=M, caps=False) for sx in (-1, 1) for sz in (-1, 1)]; b.tube([(cx - .05, 0, cz), (cx, 0, cz + .06), (cx + .05, 0, cz), (cx, 0, cz - .06), (cx - .05, 0, cz)], .014, 'wallbrick', 4, M=M, caps=False)
    s.put(b, 'kukat', 'window', 'brick', [mbox(M, (2, 0, 1.65), (.7, .03, .56))], hp=9); b = MB(); H.cope(b, 0, L, h, M, th); s.put(b, 'c', 'roof', 'brick', [mbox(M, (L / 2, 0, h + .07), (L / 2, th / 2, .1))], hp=60); return s
def sh_sali():
    """Guest hall of the garden: five bays, red pillars, open to the south and to the north."""
    s, o, X = fang('sh_sali', 15.0, 8.4, .45, 4.3, 31, 'shwhite', 'wdwdw', [(-3.0, 1.5, 2.4), (3.0, 1.5, 2.4)], (-6.0, 0, 6.0)); F = .45; x0, x1, y0, y1 = inner(o)
    for i, (x, y) in enumerate(((-3.0, .4), (3.0, .4))): b = MB(); pillar(b, x, y, F, 4.3, .15); s.put(b, f'pk{i}', 'fixed', 'wood', [box(x, y, F + 1.9, .14, .14, 1.9)])
    roundtable(s, 'rt0', -5.2, -1.0, F, .66, None, 5, 1); roundtable(s, 'rt1', .0, -1.2, F, .66, 'velvet', 5, 2); roundtable(s, 'rt2', 5.2, .6, F, .66, None, 5, 3); H.table8(s, 'hy', 0, y1 - .7, F); b = MB(); M = T(x0, y1, rz=0) ; [scroll(s, f'kr{i}', T(x, y1 - .02), 0, F + 2.2, k) for i, (x, k) in enumerate(((-.5, 'fu'), (.5, 'shou')))]
    lanterns(s, 'ly', I4, [(x, 0.2, F + 2.7, .26, 'lanternw', 1.2) for x in (-5.2, 0, 5.2)] + [(x, -4.6, F + 2.6, .2, 'lanternr', .8) for x in (-6, -3, 0, 3, 6)]); b = MB(); [jar(b, x, y, F, .3, .66, mat='glazeb') for x, y in ((x0 + .5, y1 - .6), (x1 - .5, y1 - .6))]; s.put(b, 'ruukut', 'window', 'glass', [box(x, y1 - .6, F + .3, .25, .25, .3) for x in (x0 + .5, x1 - .5)], inner=True, hp=8); [bulb(s, x, 2.0, F + 2.8, id=f'lamp{i}', shade='home') for i, x in enumerate((-5, 0, 5))]; return s
def sh_kaytava():
    """Four metres of covered walk: red posts, painted beams, bench rails, tiles."""
    s = town('sh_kaytava'); L, W, F, Z = 4.0, 2.4, .25, 2.75; b = MB(); ybox(b, -L / 2, L / 2, -W / 2 - .2, W / 2 + .2, -.3, F, 'granite'); s.put(b, 'lattia', 'fixed', 'rock', [box(0, 0, F / 2 - .15, L / 2, W / 2 + .2, F / 2 + .15)]); B = []; b = MB()
    for g in (-1, 1): pillar(b, -L / 2 + .01 + .0, g * W / 2, F, Z, .1); ybox(b, -L / 2, L / 2, g * W / 2 - .06, g * W / 2 + .06, Z - .26, Z, 'lack'); hn(b, 'beam', (0, -W / 2 - .066, Z - .13), L - .2, .24, T(rz=0 if g < 0 else 180)); B += [box(-L / 2, g * W / 2, (F + Z) / 2, .09, .09, (Z - F) / 2), box(0, g * W / 2, Z - .13, L / 2, .06, .13)]
    ybox(b, -L / 2 - .05, -L / 2 + .05, -W / 2, W / 2, Z - .2, Z - .04, 'lack'); s.put(b, 'runko', 'beam', 'wood', B, hp=260); railing(s, 'kaide', I4, -L / 2 + .1, L / 2 + .0 - .0, -W / 2, F, .5, posts=2); b = MB(); P_ = math.radians(29); o = W / 2 + .5; zt = Z + o * math.tan(P_) - .2; ze = Z - .2
    for g in (-1, 1): f = [(-L / 2, g * o, ze), (L / 2, g * o, ze), (L / 2, 0, zt), (-L / 2, 0, zt)]; quad(b, f if g < 0 else f[::-1], 'tongwa', None, [(-L / 2, 0), (L / 2, 0), (L / 2, 2), (-L / 2, 2)][:: 1 if g < 0 else -1], 1.4); u = [(x, y, z - .07) for x, y, z in f]; quad(b, u[::-1] if g < 0 else u, 'planks', cell=1.4); e = [(-L / 2, g * o, ze - .07), (L / 2, g * o, ze - .07), (L / 2, g * o, ze), (-L / 2, g * o, ze)]; quad(b, e if g < 0 else e[::-1], 'tongwa', cell=9)
    b.tube([(-L / 2, 0, zt + .04), (L / 2, 0, zt + .04)], .11, 'tongwa', 7); s.put(b, 'katto', 'roof', 'brick', [box(0, g * o / 2, (ze + zt) / 2, L / 2, o / 2, .28) for g in (-1, 1)], hp=140); lanterns(s, 'ly', I4, [(0, 0, 2.35, .19, 'lanternr', .9)]); return s
def sh_lootus():
    """Leaves and flowers of the lotus on the water, 5 m across."""
    s = town('sh_lootus'); q = random.Random(9); b = MB(); P = []
    while len(P) < 26:
        a, r = q.uniform(0, 6.28), 2.5 * q.random() ** .6; x, y, R_ = r * math.cos(a), r * math.sin(a), q.uniform(.2, .38)
        if all(math.dist((x, y), p[:2]) > (R_ + p[2]) * .85 for p in P): P.append((x, y, R_))
    for i, (x, y, r) in enumerate(P): t = q.uniform(0, 6); up = q.random() < .3; z = q.uniform(.18, .42) if up else .012; n = 9; c = [(x + r * math.cos(t + k * 5.9 / (n - 1)), y + r * math.sin(t + k * 5.9 / (n - 1)), z + (.05 if up else .006)) for k in range(n)]; f = [(0, k + 1, k + 2) for k in range(n - 1)]; v = [(x, y, z)] + c; [b.add([(a_, b_, c_ - .004 * j) for a_, b_, c_ in v], [g if j == 0 else g[::-1] for g in f], [[(v[k][0], v[k][1]) for k in (g if j == 0 else g[::-1])] for g in f], 'greentrim', True) for j in (0, 1)]; up and b.tube([(x, y, -.3), (x, y, z)], .012, 'greentrim', 4, caps=False)
    for x, y in ((-.9, .6), (1.2, -.4), (.3, 1.6)): [b.add([(x, y, .3), (x + .10 * math.cos(a - .5), y + .10 * math.sin(a - .5), .4), (x + .17 * math.cos(a), y + .17 * math.sin(a), .5), (x + .10 * math.cos(a + .5), y + .10 * math.sin(a + .5), .4)], [(0, 1, 2, 3), (3, 2, 1, 0)], [[(0, 0), (.1, .1), (0, .2), (-.1, .1)]] * 2, 'shrose', False) for a in np.arange(0, 6.2, .9)]; b.tube([(x, y, -.3), (x, y, .32)], .012, 'greentrim', 4, caps=False)
    s.put(b, 'lehdet', 'window', 'wood', [box(0, 0, .02, 1.5, 1.5, .02)], ghost=True, hp=30); return s
if __name__ == '__main__': main('shteetarha', [sh_teetupa, sh_mutka, sq_a, sq_b, sq_c, sq_kuu, sq_ikkuna, sh_sali, sh_kaytava, sh_lootus])
