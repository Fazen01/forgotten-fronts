"""The bunker and the mine gallery (same plan), the dugout, the stone bridge, mill and sawmill (same plan). Run: FF_SUMMER=1 tools/blender/build.sh eifel2.py regelbau stollen unterstand kallbruecke muehle saegewerk"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eifel import *
from works44 import cog
def carve(b, solids, voids, adds, mat, cell=.7, disp=None, skip=None, smooth=False):
    """Everything that is solid minus everything that is hollow, as one closed skin without gaps. mat(c, n) = surface of a face, disp(p) = how far a point is pushed. Returns the plain boxes to stand on."""
    def lines(k, fine):
        c = sorted({round(v, 3) for B in (*solids, *voids, *adds) for v in B[k]}); o = [c[0]]
        for e in c[1:]:
            a = o[-1]; n = max(1, math.ceil((e - a) / cell)) if fine else 1; o += [a + (e - a) * (i + 1) / n for i in range(n)]
        return np.array(o)
    def fill(X, Y, Z):
        cx, cy, cz = [(L[1:] + L[:-1]) / 2 for L in (X, Y, Z)]; G = np.zeros((len(cx), len(cy), len(cz)), bool)
        for L, v in ((solids, True), (voids, False), (adds, True)):
            for (a, e), (c, d), (f, g) in L: G[np.ix_((cx > a) & (cx < e), (cy > c) & (cy < d), (cz > f) & (cz < g))] = v
        return G
    X, Y, Z = lines(0, 1), lines(1, 1), lines(2, 1); G = fill(X, Y, Z); P = (X, Y, Z); groups = {}
    for ax in range(3):
        a1, a2 = [k for k in range(3) if k != ax]; H = np.pad(G, [(1, 1) if k == ax else (0, 0) for k in range(3)])
        for sg in (-1, 1):
            A = np.take(H, range(1, H.shape[ax] - 1), ax); B = np.take(H, range(0, H.shape[ax] - 2) if sg < 0 else range(2, H.shape[ax]), ax)
            for I in np.argwhere(A & ~B):
                k = I[ax] + (sg > 0); i, j = I[a1], I[a2]; mk = lambda p, q: tuple({ax: k, a1: p, a2: q}[t] for t in range(3)); c = [0, 0, 0]; c[ax] = P[ax][k]; c[a1] = (P[a1][i] + P[a1][i + 1]) / 2; c[a2] = (P[a2][j] + P[a2][j + 1]) / 2; n = [0, 0, 0]; n[ax] = sg
                if skip and skip(c, n): continue
                f = [mk(i, j), mk(i + 1, j), mk(i + 1, j + 1), mk(i, j + 1)]
                if (sg < 0) != (ax == 1): f = f[::-1]
                groups.setdefault(mat(c, n), []).append((f, a1, a2))
    for m, fs in groups.items():
        ix, v, F, U = {}, [], [], []
        for f, a1, a2 in fs:
            g = []
            for t in f:
                if t not in ix: p = [P[q][t[q]] for q in range(3)]; d = disp(p) if disp else (0, 0, 0); ix[t] = len(v); v.append(tuple(p[q] + d[q] for q in range(3)))
                g.append(ix[t])
            F.append(tuple(g)); U.append([(P[a1][t[a1]], P[a2][t[a2]]) for t in f])
        b.add(v, F, U, m, smooth)
    X, Y, Z = lines(0, 0), lines(1, 0), lines(2, 0); G = fill(X, Y, Z); B = []
    for i, j, k in np.ndindex(*G.shape):
        if not G[i, j, k]: continue
        a, e, c = i + 1, j + 1, k + 1
        while a < G.shape[0] and G[a, j, k]: a += 1
        while e < G.shape[1] and G[i:a, e, k].all(): e += 1
        while c < G.shape[2] and G[i:a, j:e, c].all(): c += 1
        G[i:a, j:e, k:c] = False; B.append(box((X[i] + X[a]) / 2, (Y[j] + Y[e]) / 2, (Z[k] + Z[c]) / 2, (X[a] - X[i]) / 2, (Y[e] - Y[j]) / 2, (Z[c] - Z[k]) / 2))
    return B
# ------------------------------------------------------------------ bunker and gallery
SX, SW, RUN = 3.4, 1.1, .56  # the stair at the back: middle, half width, how steep. Must match src/maps/huertgen.ts
def feste(name, rock_, free=False):
    """One room of 11.6 by 7.8 metres in the hillside. A wide mouth to the front (-y), a slit on each side of it, a door on the left, a stair at the back that comes out on the roof. rock_ = old slate mine, else concrete. free = it stands in the open: closed walls all round, and beside the stair a way of concrete back to the roof."""
    s = town(name); s.sky = .74; b = MB(); q = random.Random(9); H, T_ = 3.2, 3.7
    solids = [((-6.6, 6.6), (-4.7, 4.7), (-.5, T_)), ((-6.9, 8.4), (-5.0, 6.3), (3.25, T_)), ((-8.4, -6.6), (.85, 6.3), (3.25, T_)), ((6.6, 8.4), (-4.7, -4.2), (-.3, T_)), ((-9.6, -6.6), (.85, 1.35), (-.3, T_)), ((-9.6, -6.6), (.85, 2.7), (3.4, T_)), ((-10.7, -9.6), (.85, 1.35), (-.3, 2.7)), ((-11.7, -10.7), (.85, 1.35), (-.3, 1.5))]
    for sg in (-1, 1): a = SX + sg * SW; solids += [(tuple(sorted((a, a + sg * .5))), (4.7, 10.6), (-.2, T_)), (tuple(sorted((a, a + sg * 2.2))), (6.3, 10.6), (3.4, T_))]
    if free: solids = [((-6.6, 6.6), (-4.7, 4.7), (-.5, T_)), ((-6.9, 6.9), (-5.0, 5.0), (3.25, T_)), ((SX - SW - 2.0, SX - SW), (4.7, 11.2), (-.5, T_)), ((SX + SW, SX + SW + .5), (4.7, 11.2), (-.5, T_)), ((SX - SW, SX + SW), (10.1, 11.2), (-.5, 3.4))]
    voids = [((-5.8, 5.8), (-3.9, 3.9), (.04, H)), ((-1.6, 1.6), (-5.1, -3.8), (.04, 2.75)), ((-6.7, -5.7), (-2.8, -.4), (.04, 2.4)), ((SX - SW, SX + SW), (3.8, 4.75), (.04, 2.6)), ((SX - SW, SX + SW), (4.7, 6.4), (.04, 4.0))]
    for sg in (-1, 1): voids += [(tuple(sorted((sg * 2.2, sg * 5.4))), (-4.8, -4.3), (1.0, 1.95)), (tuple(sorted((sg * 2.6, sg * 5.0))), (-4.4, -3.8), (1.12, 1.85))]
    inside = lambda c: abs(c[0]) < 5.81 and abs(c[1]) < 3.91 and 0 < c[2] < H + .01
    def mat(c, n):
        if rock_: return 'earth' if n[2] > 0 and c[2] < .1 else 'moos' if n[2] > 0 and c[2] > 3.6 else 'fels'
        if inside(c): return 'estrich' if n[2] > 0 else 'whitel' if n[2] < 0 or c[2] > 1.15 else 'greyl'
        return 'concrete' if n[2] > 0 and c[2] < .1 else 'moosbeton'
    hid = lambda c, n: (n[2] < 0 and c[2] < 0) or (c[2] < 3.38 and n[2] <= 0 and c[1] > -4.15 and (c[0] > 6.59 or (c[0] < -6.59 and c[1] > 1.3) or (c[1] > 4.69 and not (abs(c[0] - SX) < SW + .02)))) or (abs(c[0] - SX) < SW + .02 and 4.7 < c[1] < 10.5 and c[2] < (c[1] - 4.9) * RUN - .4)
    if free: hid = lambda c, n: (n[2] < 0 and c[2] < 0) or (abs(c[0] - SX) < SW + .02 and 4.7 < c[1] < 10.2 and c[2] < (c[1] - 4.9) * RUN - .4)
    def disp(p):
        x, y, z = p; k = .17 if z > .05 else .0; d = (nz(y * 1.1 + z * .9, z * 1.3 - y * .3 + 3), nz(x * 1.0 + z * .8 + 5, z * 1.2 + x * .2), nz(x * .9 + 9, y * .9 + z)); e = .09
        return (d[0] * k + e * nz(y * 3, z * 3 + x) * (k > 0), d[1] * k + e * nz(x * 3, z * 3 + y) * (k > 0), d[2] * k * (.6 if z < 3.3 else 1.0) + (.12 if z > 3.6 and rock_ else 0))
    B = carve(b, solids, voids, [], mat, .62 if rock_ else 1.1, disp if rock_ else None, hid); B += [box(sg * 2.4, 0, H / 2, .3, .3, H / 2) for sg in (-1, 1)]
    for k in range(17):  # the stair
        y, z = 4.0 + .36 * k, .2 * (k + 1)
        if rock_: b.box((SX, y + .19, z - .05), (2 * SW - .04, .4, .08), 'earth', ch=0); b.tube([(SX - SW + .02, y + .03, z - .08), (SX + SW - .02, y + .03, z - .07)], .085, 'rinde', 7, endmat='cutwood')
        else: quad(b, [(SX - SW, y, z), (SX + SW, y, z), (SX + SW, y + .36, z), (SX - SW, y + .36, z)], 'concrete', cell=1.2); quad(b, [(SX - SW, y, z - .2), (SX + SW, y, z - .2), (SX + SW, y, z), (SX - SW, y, z)], 'concrete', cell=1.2)
    L = math.hypot(6.3, 3.5); B.append(mbox(T(SX, 7.0, 1.76, rx=math.degrees(math.atan2(3.5, 6.3))), (0, 0, -.14), (SW, L / 2, .14))); [B.append(box(SX, 4.0 + .36 * k + .18, .1 * (k + 1), SW, .18, .1 * (k + 1))) for k in (0, 1)]
    if rock_:
        for sg in (-1, 1):  # props of four trunks each
            [log(b, 'x', 0, H - .02, (0, 0), .13, 7 + i + sg, mat='rinde', seg=8, M=T(sg * 2.4 + dx, dy, .02, ry=-90)) for i, (dx, dy) in enumerate(((-.14, -.14), (.14, -.13), (-.13, .14), (.14, .14)))]; [b.tube([(sg * 2.4 - .34, y_, z_), (sg * 2.4 + .34, y_, z_)], .012, 'rust', 4) for y_ in (-.3, .3) for z_ in ()]
        for y in (-3.3, -1.1, 1.1, 3.2):  # caps under the rock with a post at each end
            b.tube([(-5.72, y, H - .13), (0, y, H - .17), (5.72, y, H - .13)], .125, 'rinde', 8, endmat='cutwood')
            for x in (-5.6, 5.6):
                if x < 0 and -3 < y < -.3: continue
                log(b, 'x', 0, H - .2, (0, 0), .12, int(x + y * 5) + 60, mat='rinde', seg=7, M=T(x, y, 0, ry=-90))
        for x in (-1.72, 1.72): log(b, 'x', 0, 2.75, (0, 0), .15, int(x * 3) + 9, mat='rinde', seg=8, M=T(x, -4.78, 0, 0, -90))
        log(b, 'x', -2.15, 2.15, (4.82, 2.86), .17, 5, mat='rinde', seg=9); ek(b, 'stollen', (0, -5.06, 2.86), 1.7, .32); [log(b, 'x', 0, 2.42, (0, 0), .12, 70 + i, mat='rinde', seg=7, M=T(-6.72, y, 0, 0, -90)) for i, y in enumerate((-2.9, -.3))]; b.tube([(-6.74, -3.15, 2.5), (-6.74, -.05, 2.5)], .13, 'rinde', 8, endmat='cutwood')
        for sg in (-1, 1):
            x = sg * 3.8; [b.box((x, -4.76, z), (3.5, .2, .16), 'balken', grain=0) for z in (.93, 2.02)]; [b.box((x + d * 1.7, -4.76, 1.47), (.16, .2, .95), 'balken', grain=2) for d in (-1, 1)]
        for y in np.arange(-7.6, 3.6, .75): b.box((0, y, .05), (1.25, .17, .08), 'balken', (0, 0, q.uniform(-4, 4)), grain=0)
        for sg in (-1, 1): b.box((sg * .31, -2.1, .12), (.05, 11.4, .09), 'rust', grain=1)
    else:
        for sg in (-1, 1):  # pillars, and iron over the slits
            ybox(b, sg * 2.4 - .3, sg * 2.4 + .3, -.3, .3, .04, H, 'greyl', ch=.02); [b.tube([(sg * x_, -4.86, 3.7), (sg * x_, -4.86, 3.95), (sg * (x_ + .35), -4.9, 3.98)], .014, 'rust', 5) for x_ in (3.0, 4.4)]
        ek(b, 'nr', (4.0, -4.712, 2.6), 1.0, .5); ek(b, 'rauch', (-2.0, 3.892, 1.9), 1.0, .5); [b.box((sg * 1.63, -4.55, 1.38), (.07, .32, 2.74), 'rust', grain=2) for sg in (-1, 1)]
        K = T(-6.66, -.42, 0, rz=22); b.box((0, .58, 1.2), (.09, 1.16, 2.3), 'rust', ch=.01, M=K); [b.box((-.07, .58, z), (.05, 1.0, .1), 'iron', M=K) for z in (.4, 1.2, 2.0)]; b.tube([(-.1, 1.0, 1.05), (-.16, 1.0, 1.05), (-.16, 1.0, 1.3)], .016, 'iron', 5, M=K); B.append(mbox(K, (0, .58, 1.2), (.06, .58, 1.16)))
        b.tube([(-5.0, 3.4, 2.9), (-5.0, 3.4, 4.35)], .11, 'rust', 9); b.lathe([(.2, 0), (.2, .05), (0, .16)], 'rust', 9, M=T(-5.0, 3.4, 4.38)); b.tube([(-5.75, 2.9, 2.86), (0, 2.95, 2.88), (5.75, 2.9, 2.86)], .07, 'rust', 8); [b.box((0, y, H - .06), (11.6, .16, .12), 'rust', grain=0) for y in (-2.4, -.8, .8, 2.4)]
    s.put(b, 'bau', 'fixed', 'rock' if rock_ else 'concrete', B)
    e = MB(); fade = lambda x, y: min(1, max(0, min(x + 6.75, 8.3 - x, y + 4.5, 6.2 - y)) / .8) if y < .9 else min(1, max(0, min(x + 8.3, 8.3 - x, 6.2 - y)) / .8); ht = lambda x, y: T_ - .05 + (.24 + .12 * nz(x * .8 + 2, y * .8)) * fade(x, y) + .04 * nz(x * 3, y * 3) * fade(x, y); m = lambda x, y: 'laub' if nz(x * .5 + 3, y * .5) > .1 else 'moos'
    if free: fade = lambda x, y: min(1, max(0, min(x + 6.6, 6.6 - x, y + 4.7, 4.7 - y)) / .8)
    for a, c, d, f in ((-6.6, 6.6, -4.7, 4.7),) if free else ((-6.75, 8.3, -4.5, .9), (-8.3, 8.3, .9, 4.6), (-8.3, SX - SW - .06, 4.6, 6.2), (SX + SW + .06, 8.3, 4.6, 6.2)):
        nx, ny = max(2, round((c - a) / 1.1)), max(1, round((f - d) / 1.0))
        for i in range(nx):
            for j in range(ny): x, X, y, Y = a + (c - a) * i / nx, a + (c - a) * (i + 1) / nx, d + (f - d) * j / ny, d + (f - d) * (j + 1) / ny; grid(e, x, X, y, Y, ht, m((x + X) / 2, (y + Y) / 2), 2, 2)
    for x, y, r in ((5.6, -4.1, .3), (-4.4, -4.0, .22), (5.2, 1.0, .34) if free else (7.2, 1.0, .4), (-6.0, 3.2, .3), (0.4, 3.6 if free else 5.4, .3)): rock(e, (x, y, T_ + .05), r, int(x * 7) + 20, (1.3, 1, .7), 'fels', 7, 5)
    for k in range(9): x, y = q.uniform(-6, 5.4 if free else 7.6), q.uniform(-3.9, 3.6); a = q.uniform(0, 6.28); l = q.uniform(.5, 1.4); e.tube([(x, y, ht(x, y) + .02), (x + math.cos(a) * l * .5, y + math.sin(a) * l * .5, ht(x, y) + .09), (x + math.cos(a) * l, y + math.sin(a) * l, ht(x, y) + .03)], [.03, .024, .008], 'rinde', 5)
    s.put(e, 'moos', 'fixed', 'dirt', [box(0, 0, T_ - .06, .2, .2, .05)])
    # inside: the same places to kneel behind in both
    b = MB()
    if rock_:  # tipping wagon that nobody will push any more
        [b.lathe([(0, -.03), (.2, -.03), (.2, .02), (.235, .02), (.235, .05), (0, .05)], 'rust', 14, M=T(sx * .31, 1.0 + sy * .45, .38, ry=90 * sx)) for sx in (-1, 1) for sy in (-1, 1)]; b.box((0, 1.0, .5), (.5, 1.5, .1), 'rust', ch=.01); v = [(sx * w_, 1.0 + sy * l, z) for z, w_, l in ((.55, .3, .62), (1.22, .52, .8)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; b.add(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 1, 0)[:4]], [[(0, 0), (1, 0), (1, .7), (0, .7)]] * 5, 'rust', False)
        grid(b, -.5, .5, .22, 1.78, lambda x, y: 1.12 + .16 * nz(x * 3, y * 3) - .3 * (x * x + (y - 1) ** 2 * .4), 'fels', 5, 7); [rock(b, (x, y, 1.2), .15, i + 3, (1.2, 1, .8), 'fels', 7, 5) for i, (x, y) in enumerate(((-.2, .7), (.2, 1.1), (-.1, 1.4)))]; [b.box((0, 1.0 + sy * .8, 1.0), (.1, .06, .5), 'rust') for sy in (-1, 1)]
    else:
        for i, (x, y, z, r) in enumerate(((-.27, .6, .04, 0), (.27, .62, .04, 3), (-.26, 1.42, .04, -2), (.27, 1.4, .04, 0), (0, .62, .64, 4), (.05, 1.42, .64, -5))): M = T(x, y, z, rz=r + 90); b.box((0, 0, .29), (.76, .5, .58), 'olive', ch=.012, M=M, grain=0); [b.box((sx * .3, 0, .29), (.05, .53, .6), 'balken', M=M) for sx in (-1, 1)]
    s.put(b, 'deckung', 'fixed', 'steel' if rock_ else 'wood', [box(0, 1.0, .62, .5, .8, .6)]); bunk(s, 'b0', 5.2, -2.35, .04, 90, 1); bunk(s, 'b1', 5.2, -.35, .04, 90, 2); goods(s, 'g0', [('box', -4.9, 3.2, .04, 1), ('box', -4.1, 3.25, .04, 2), ('barrel', 5.1, 3.2, .04, 3)] if not rock_ else [('box', -4.9, 3.2, .04, 4), ('box', -4.1, 3.25, .04, 5), ('barrel', 5.1, 3.2, .04, 6)])
    table(s, 'ta', -2.1, 3.0, .04, 1.3, .7, 0, mat='balken'); b = MB(); radio(b, T(-2.3, 3.05, .8)); b.box((-1.75, 3.0, .86), (.2, .14, .12), 'olive', ch=.01); s.put(b, 'funk', 'panel', 'wood', [box(-2.1, 3.03, .95, .4, .15, .15)], inner=True, hp=12)
    for i, (x, y) in enumerate(((-2.4, -.33), (2.4, -.33))): b = MB(); b.lathe([(0, 0), (.07, 0), (.075, .05), (.05, .07), (.055, .2), (.03, .24), (0, .25)], 'iron', 8, M=T(x, y - .1, 1.85)); b.lathe([(.05, .07), (.056, .13), (.05, .2)], 'fire', 8, M=T(x, y - .1, 1.85)); s.put(b, f'lampe{i}', 'window', 'tin', [box(x, y - .1, 1.97, .07, .07, .13)], ghost=True, hp=4, inner=True); s.mark('lamp', x, y - .35, 1.95)
    s.mark('door', 0, -7, 0); return s
def regelbau(): return feste('regelbau', False)
def stollen(): return feste('stollen', True)
# ------------------------------------------------------------------ dugout
def unterstand():
    """Half in the ground, logs with spruce bark, earth and leaves over it. In through the front, out at the side: a roof over the head when shells burst in the trees."""
    s = Set('unterstand'); s.sky = .8; q = random.Random(4); IX, IY, H = 2.0, 1.5, 2.1; r = .12; b = MB(); B = []; A0, A1 = .98, 1.5
    def logs(M, x0, x1, z0, z1, k):
        n = max(1, round((z1 - z0) / .235)); d = (z1 - z0) / n; [b.tube([(x0 - q.uniform(0, .06), 0, z0 + (i + .5) * d), (x1 + q.uniform(0, .06), 0, z0 + (i + .5) * d)], d * .55, 'rinde', 7, M=M, endmat='cutwood') for i in range(n)]; B.append(mbox(M, ((x0 + x1) / 2, 0, (z0 + z1) / 2), ((x1 - x0) / 2, r, (z1 - z0) / 2)))
    fr, ba, le, ri = T(0, -IY - r), T(0, IY + r), T(-IX - r, 0, rz=90), T(IX + r, 0, rz=90); logs(fr, -IX - .25, -1.75, 0, H, 0); logs(fr, -1.75, .2, 0, A0, 1); logs(fr, -1.75, .2, A1, H, 2); logs(fr, .02, .2, A0, A1, 3); logs(fr, 1.65, IX + .25, 0, H, 4); logs(ba, -IX - .25, IX + .25, 0, H, 5); logs(ri, -IY, IY, 0, H, 6); logs(le, -IY, .05, 0, H, 7); logs(le, 1.3, IY, 0, H, 8)
    for x, y in ((.24, -IY - .02), (1.62, -IY - .02), (-IX, .08), (-IX, 1.27), (IX - .08, IY - .08), (IX - .08, -IY + .1)): b.tube([(x, y, 0), (x, y, H)], .09, 'rinde', 8)
    n = 17; [b.tube([(-IX - .4 + (k + .5) * (2 * IX + .8) / n, -IY - .75 + q.uniform(-.1, .06), H + .13), (-IX - .4 + (k + .5) * (2 * IX + .8) / n, IY + .45, H + .13)], .14, 'rinde', 7, endmat='cutwood') for k in range(n)]; b.tube([(-IX - .1, 0, H - .07), (IX + .1, 0, H - .07)], .1, 'rinde', 8); B.append(box(0, -.15, H + .2, IX + .4, IY + .62, .2)); grid(b, -IX - .1, IX + .1, -IY - .9, IY + .1, lambda x, y: .03 + .02 * nz(x * 2, y * 2), 'earth', 5, 5); grid(b, -IX - 1.6, -IX - .1, .1, 1.25, lambda x, y: .03, 'earth', 2, 2); s.put(b, 'holz', 'fixed', 'log', B)
    e = MB(); X, Y = IX + .3, IY + .3; Zr = H + .3; per = []; m = 10
    for a, c, sd, k in (((-X, -Y), (X, -Y), 0, 11), ((X, -Y), (X, Y), 1, 7), ((X, Y), (-X, Y), 2, 9), ((-X, Y), (-X, -Y), 3, 9)): per += [(a[0] + (c[0] - a[0]) * i / k, a[1] + (c[1] - a[1]) * i / k, sd) for i in range(k)]
    N_ = len(per); inn, ot = [], []
    for x, y, sd in per:
        slit = sd == 0 and x < .25; d = 1.15 if sd == 0 else 1.75; nx_, ny_ = ((0, -1), (1, 0), (0, 1), (-1, 0))[sd]
        if min(abs(x) / X, abs(y) / Y) > .85: nx_, ny_ = math.copysign(.75, x), math.copysign(.75, y)
        d *= 1 + .22 * nz(x * .9 + 4, y * .9); inn.append((x, y, A0 - .08 if slit else Zr - .16)); ot.append((x + nx_ * d, y + ny_ * d, -.3))
    PR = [(0, 1.0), (.18, .97), (.42, .76), (.7, .38), (1.05, -.03)]; run = 0
    for k in range(N_):
        k2 = (k + 1) % N_; (x, y, sd), (x2, y2, _) = per[k], per[k2]
        if (sd == 0 and x2 > .15 and x < 1.75) or (sd == 3 and y > -.05 and y2 < 1.4): continue
        P = lambda c, t, z: (inn[c][0] + (ot[c][0] - inn[c][0]) * t, inn[c][1] + (ot[c][1] - inn[c][1]) * t, ot[c][2] + (inn[c][2] - ot[c][2]) * z + .12 * nz(inn[c][0] * 1.1 + t * 2, inn[c][1] * 1.1 + t) * (0 < t < 1)); s0, run = run, run + math.dist(per[k][:2], per[k2][:2])
        for i, ((t0, z0), (t1, z1)) in enumerate(zip(PR, PR[1:])): e.add([P(k, t0, z0), P(k, t1, z1), P(k2, t1, z1), P(k2, t0, z0)], [(0, 1, 2, 3)], [[(s0, i * .6), (s0, i * .6 + .6), (run, i * .6 + .6), (run, i * .6)]], 'earth' if i == 0 else 'moos' if (k * 7 + i * 5) % 11 < 3 else 'laub', True)
    for x0, y0, dx, dy in ((.12, -Y, -.08, -1.0), (1.76, -Y, .08, -1.0), (-X, -.08, -1.15, -.08), (-X, 1.44, -1.15, .1)): [e.tube([(x0, y0, z), (x0 + dx, y0 + dy * (1 - z * .3) if dy < -.5 else y0 + dy, z)] if dy < -.5 else [(x0, y0, z), (x0 + dx * (1 - z * .3), y0 + dy, z)], .11, 'rinde', 7, endmat='cutwood') for z in np.arange(.1, H, .22)]
    grid(e, -X - .1, X + .1, -Y - .35, Y + .1, lambda x, y: Zr + .3 + .07 * nz(x * 1.3, y * 1.3) - .5 * max(abs(x) / X, abs(y + .1) / Y) ** 2.5, 'laub', 8, 7, skirt=H + .2); [rock(e, (x, y, Zr + .1), r_, k + 40, (1.4, 1, .5), 'moos', 7, 5) for k, (x, y, r_) in enumerate(((-1.2, .5, .4), (1.1, -.6, .5), (.3, 1.0, .35)))]
    for k in range(7): x, y = q.uniform(-1.8, 1.8), q.uniform(-1.7, 1.4); a = q.uniform(0, 6.28); l = q.uniform(.6, 1.5); e.tube([(x, y, Zr + .15), (x + math.cos(a) * l * .5, y + math.sin(a) * l * .5, Zr + .24), (x + math.cos(a) * l, y + math.sin(a) * l, Zr + .12)], [.03, .022, .007], 'rinde', 5)
    Q = []
    for M, a, c, h, d in ((T(0, -Y), -X, .1, A0, 1.0), (T(X, 0, rz=90), -Y, Y, Zr, 1.35), (T(0, Y, rz=180), -X, X, Zr, 1.35), (T(-X, 0, rz=270), .1, Y, Zr, 1.35)): g = math.degrees(math.atan2(h, d)); Q.append(mbox(M @ T((a + c) / 2, -d / 2, h / 2) @ T(rx=g), (0, 0, -.2), ((c - a) / 2, math.hypot(h, d) / 2, .18)))
    Q += [box(.1, -Y - .4, .6, .12, .4, .6), box(1.78, -Y - .4, .6, .12, .4, .6), box(-X - .5, -.1, .6, .5, .12, .6), box(-X - .5, 1.46, .6, .5, .12, .6), box(0, -.1, Zr + .02, X, Y, .1)]; s.put(e, 'erde', 'fixed', 'dirt', Q)
    b = MB(); b.box((1.55, .7, .38), (.62, 1.5, .06), 'planks', ch=0, grain=1); [b.box((1.55, y, .18), (.56, .08, .36), 'balken', ch=0) for y in (.1, 1.3)]; pillow(b, 1.28, 1.82, .0, 1.4, .41, .06, mat='blanket'); s.put(b, 'bank', 'panel', 'wood', [box(1.55, .7, .22, .31, .75, .22)], inner=True, hp=40); goods(s, 'g', [('box', -.9, 1.15, .03, 1)]); s.mark('lamp', -.3, .8, 1.5); s.mark('door', .9, -4, 0); return s
# ------------------------------------------------------------------ the bridge
def kallbruecke():
    """One arch of quarry stone, four metres wide, a little humped. One can wade under it. Part of a parapet is shot away. y = 0 is the way over the banks."""
    s = Set('kallbruecke', ground=False); s.sky = .9; L, W, A, HA, cr = 17.0, 4.4, 3.3, 2.0, .3; pt_ = .4; b = MB(); q = random.Random(2); hump = lambda x: .75 * max(0, 1 - (x / (L / 2)) ** 2) ** 1.2; arch = lambda x: cr - HA + HA * math.sqrt(max(0, 1 - (x / A) ** 2)) if abs(x) < A else -3.2
    xs = [-L / 2, -7.4, -6.3, -5.2, -4.2, -A] + [-A * math.cos(a) for a in np.linspace(0, math.pi, 19)][1:-1] + [A, 4.2, 5.2, 6.3, 7.4, L / 2]; gap = lambda x, sy: sy > 0 and 1.0 < x < 3.4; par = lambda x, sy: hump(x) + (.12 + .1 * nz(x * 4, 1) if gap(x, sy) else .86 + .03 * nz(x * 2, sy))
    for sy in (-1, 1):
        o = (lambda c: c) if sy < 0 else (lambda c: c[::-1]); y, yi = sy * W / 2, sy * (W / 2 - pt_)
        for a, e in zip(xs, xs[1:]): m_ = (a + e) / 2; za, ze = (arch(a), arch(e)) if abs(m_) < A else (-3.2, -3.2); quad(b, o([(a, y, za), (e, y, ze), (e, y, par(m_, sy) - .02), (a, y, par(m_, sy) - .02)]), 'bruchstone', cell=1.1); quad(b, o([(e, yi, hump(e) - .1), (a, yi, hump(a) - .1), (a, yi, par(m_, sy) - .02), (e, yi, par(m_, sy) - .02)]), 'bruchstone', cell=1.1)
        nb = 22
        for k in range(nb):
            x0, x1 = -L / 2 + L * k / nb, -L / 2 + L * (k + 1) / nb; m_ = (x0 + x1) / 2; a_ = math.degrees(math.atan2(hump(x0) - hump(x1), L / nb))
            if gap(m_, sy): b.box((m_, sy * (W / 2 - pt_ / 2), par(m_, sy) - .06), (L / nb, pt_ - .02, .2), 'bruchstone', (0, a_ + q.uniform(-9, 9), 0), ch=.02); continue
            b.box((m_, sy * (W / 2 - pt_ / 2), par(m_, sy) + .06), (L / nb - .015, pt_ + .12, .16), 'moos' if k % 5 == 2 else 'granite', (0, a_, q.uniform(-1.5, 1.5)), ch=.03)
        for k in range(17): g = math.pi * (k + .5) / 17; b.box((-math.cos(g) * (A + .2), sy * (W / 2 + .02), cr - HA + math.sin(g) * (HA + .2)), (.5, .1, .42 if k != 8 else .56), 'granite', (0, math.degrees(g), 0), ch=.02)
    ar = [(-A * math.cos(a), cr - HA + HA * math.sin(a)) for a in np.linspace(0, math.pi, 19)]; [quad(b, [(p[0], W / 2, p[1]), (g[0], W / 2, g[1]), (g[0], -W / 2, g[1]), (p[0], -W / 2, p[1])], 'bruchstone', None, [(k * .33, 0), (k * .33 + .33, 0), (k * .33 + .33, W), (k * .33, W)], cell=1.4) for k, (p, g) in enumerate(zip(ar, ar[1:]))]; [quad(b, [(sx * A, sx * -W / 2, -3.2), (sx * A, sx * W / 2, -3.2), (sx * A, sx * W / 2, cr - HA), (sx * A, sx * -W / 2, cr - HA)][::-1], 'bruchstone', cell=1.4) for sx in (-1, 1)]
    grid(b, -L / 2 - .8, L / 2 + .8, -W / 2 + pt_ - .02, W / 2 - pt_ + .02, lambda x, y: hump(x) - .05 * (abs(abs(y) - .8) < .25) + .02 * nz(x * 2, y * 2) - max(0, abs(x) - L / 2) * .35, 'earth', 30, 10); [quad(b, [(sx * L / 2, sy * W / 2 - (0 if sy > 0 else 0), -2), (sx * L / 2, sy * (W / 2 - pt_), -2), (sx * L / 2, sy * (W / 2 - pt_), par(sx * L / 2, sy)), (sx * L / 2, sy * W / 2, par(sx * L / 2, sy))][::(1 if sx * sy < 0 else -1)], 'bruchstone') for sx in (-1, 1) for sy in (-1, 1)]
    for sx in (-1, 1): [b.box((sx * (L / 2 - .05), sy * (W / 2 - .15), .45), (.55, .6, 1.5), 'granite', ch=.05) for sy in (-1, 1)]
    for k in range(9): rock(b, (q.uniform(.6, 3.8), W / 2 + q.uniform(.3, 1.5), -1.9 + q.uniform(-.1, .15)), q.uniform(.16, .36), k + 5, (1.3, 1, .8), 'bruchstone', 7, 5)
    for x, y in ((-1.4, -W / 2 - .05), (.8, -W / 2 - .05), (-2.6, W / 2 + .05)): b.box((x, y, hump(x) - .1), (.7, .06, .25), 'moos', ch=.02)
    B = []; n = 10
    for k in range(n): a, e = -L / 2 + k * L / n, -L / 2 + (k + 1) * L / n; m_ = (a + e) / 2; B.append(mbox(T(m_, 0, (hump(a) + hump(e)) / 2 - .16, ry=math.degrees(math.atan2(hump(a) - hump(e), L / n))), (0, 0, 0), (L / n / 2 + .02, W / 2 - .05, .15))); [B.append(box(m_, sy * (W / 2 - pt_ / 2), hump(m_) + .32, L / n / 2, pt_ / 2, .6)) for sy in (-1, 1) if not gap(m_, sy)]
    for sx in (-1, 1): B += [box(sx * (A + (L / 2 - A) / 2), 0, -1.7, (L / 2 - A) / 2, W / 2, 1.55), box(sx * (A - .2), 0, -1.4, .22, W / 2, 1.0), box(sx * (A - .75), 0, -.35, .4, W / 2, .35)]
    s.put(b, 'a', 'fixed', 'rock', B); s.mark('ends', -L / 2 - .6, 0, 0); s.mark('ends', L / 2 + .6, 0, 0); return s
# ------------------------------------------------------------------ mill and sawmill
def werk(name, mill):
    """Two floors beside the bridge. Ways in: the wide front door, the back door, the side door and an outside stair straight to the upper floor. The two buildings differ in what one sees, never in where one can stand or shoot."""
    s = town(name); W, D, F, U, Z, P = 12.0, 7.8, .3, 3.3, 5.95, 42; o = Shell(s, W, D, .34, 1.5); x0, x1, y0, y1 = inner(o); g = (F + .85, F + 2.05); u = (U + .8, U + 1.95); wk = {**WIN, 'frame': 'white' if mill else 'balken'}
    w0 = {'s': [(-4.3, 1.0, *g, wk), (-1.6, 1.0, *g, wk), (4.4, 1.0, *g, wk)], 'n': [(3.6, .95, *g, wk), (.6, .95, *g, wk)], 'e': [(-2.2, .95, *g, wk)], 'o': [(2.2, .95, *g, wk)]}; d0 = {'s': [(1.7, 2.1, 2.3)], 'n': [(-3.6, 1.12, 2.1)], 'o': [(-1.6, 1.12, 2.1)]}
    w1 = {'s': [(p, .95, *u, wk) for p in (-4.3, -1.6, 1.7, 4.4)], 'n': [(p, .9, *u, wk) for p in (-3.6, .2)], 'e': [(-1.7, .95, *u, wk), (1.7, .95, *u, wk)], 'o': [(0, .95, *u, wk)]}; d1 = {'n': [(4.2, 1.1, 2.05)]}
    o.storey(0, F, U - .1, 'bruchstone', 'palow', w0, d0, 31, core='bruchstone'); o.storey(1, U - .1, Z, 'gefach' if mill else 'greyv', 'whitel' if mill else 'planks', w1, {}, 32, core='brick' if mill else 'wood', **({'make': fach} if mill else {})) if False else None
    zz = [U - .1, Z]
    for i, d in enumerate('seno'):  # upper floor: its doors start at the floor, not at the foot of the wall
        L = o.L[d] if isinstance(o.L, dict) else (W if d in 'sn' else D); wins = [(o.u(d, p), w, a, e) for p, w, a, e, _ in w1[d]] + [(o.u(d, p), w, U, U + h) for p, w, h in d1.get(d, ())]; dw = [(p, w, h) for p, w, h in d1.get(d, ())]
        wall(s, f'u{d}', o.F[d], L, U - .1, Z, wins, (), 'gefach' if mill else 'greyv', 'whitel' if mill else 'planks', th=o.th, step=1.5, zs=zz, corner=(0, 0) if d in 'sn' else (o.th, o.th), trim=None, frames=False, make=fach if mill else mpanel, mat='brick', core='brick' if mill else 'wood', seed=40 + i * 5)
        for k, (p, w, a, e, kw) in enumerate(w1[d]): b = MB(); M = o.F[d]; x = o.u(d, p); [ybox(b, x - w / 2, x + w / 2, -.02, .05, z, z + .06, wk['frame'], M) for z in (a, e - .06, (a + e) / 2)]; [ybox(b, x + t - .03, x + t + .03, -.02, .05, a, e, wk['frame'], M) for t in (-w / 2 + .03, 0, w / 2 - .03)]; s.put(b, f'uf{d}{k}', 'window', 'wood', [mbox(M, (x, 0, (a + e) / 2), (w / 2, .05, (e - a) / 2))], ghost=True, hp=14)
        for p, w, h in dw: opening(s, f'ut{d}', o.F[d], o.u(d, p), w, U, U + h, o.th, 'balken')
    for d in 'seno': shutters(s, f'l0{d}', o.F[d], o.th, at(o, d, w0[d]), 'laden' if mill else 'ladenr', shut=(0,) if d == 'n' else ())
    for d, m in (('e', 45), ('o', 46)): slategable(s, 'g' + d, sides(W, D)['seno'.index(d)], D, Z, P, .24, [(D / 2, .9, Z + .8, Z + 1.95)], m, out='schiefer' if mill else 'greyv')
    doubledoor(s, 'ds', o.F['s'], o.u('s', 1.7), 2.06, 2.26, o.th, 'laden' if mill else 'ladenr', 112, F, 'balken'); door(s, 'dn', o.F['n'], o.u('n', -3.6), 1.08, 2.06, o.th, 'barn', 98, 1, F, 'balken'); door(s, 'do', o.F['o'], o.u('o', -1.6), 1.08, 2.06, o.th, 'barn', 100, -1, F, 'balken')
    simpledeck(s, 'fl', o, F, lambda x, y: 'granite' if x > .2 else 'planks', 4, 2, kind='fixed', cx=(.2,)); ys = -1.2; hole = (x0 - .1, x0 + 1.12, ys, ys + 3.7); simpledeck(s, 'up', o, U, 'planks', 6, 3, hole=hole, ceiling='planks', hp=95, th=.16); stairs(s, 'st', T(x0 + .55, ys, F), 1.0, U - F, 14, .262, 1, 'balken'); guard(s, 'gd', [(x0 + 1.16, ys + 3.7), (x0 + 1.16, ys - .04), (x0 + .04, ys - .04)], U)
    b = MB(); [b.box((x, 0, F + 1.4), (.22, .22, 2.8), 'balken', ch=.015, grain=2) for x in (-1.4, 2.9)]; b.box((0, 0, U - .28), (W - .6, .24, .24), 'balken', ch=.015, grain=0); s.put(b, 'staender', 'beam', 'log', [box(x, 0, F + 1.4, .11, .11, 1.4) for x in (-1.4, 2.9)], hp=320); collar(s, 'co', W, D, Z, P, 5, 2.0); roof_(s, W, D, Z, P, 5, 2); stack(s, 'ka', -3.4, .9, U - .1, Z + 4.4, .6, .5, 'brick', 1)
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'bruchstone')] + steps(b, sides(W, D)[0], o.u('s', 1.7), 2.9, F, 1, 'granite', run=.5) + steps(b, sides(W, D)[2], o.u('n', -3.6), 1.7, F, 1, 'granite', run=.4) + steps(b, sides(W, D)[3], o.u('o', -1.6), 1.7, F, 1, 'granite', run=.4); s.put(b, 'base', 'fixed', 'rock', B)
    # stair outside at the back
    yo = D / 2 + .68; stairs(s, 'aus', T(-.75, yo, 0, rz=-90), 1.15, U, 16, .27, 1, 'planks', skirt=False); b = MB(); lx0, lx1 = 3.57, 5.0; ybox(b, lx0, lx1, D / 2, D / 2 + 1.3, U - .1, U, 'planks'); [b.box((x, D / 2 + 1.2, (U - .1) / 2 - .1), (.15, .15, U + .1), 'balken', ch=0, grain=2) for x in (lx0 + .1, lx1 - .1)]; strut(b, (lx0 + .1, D / 2 + 1.2, U - .9), (lx1 - .1, D / 2 + 1.2, U - .2), .1, .1, 'balken'); s.put(b, 'podest', 'beam', 'wood', [box((lx0 + lx1) / 2, D / 2 + .65, U - .05, (lx1 - lx0) / 2, .65, .06)], hp=170); guard(s, 'gp', [(lx0 - .02, D / 2 + 1.28), (lx1, D / 2 + 1.28), (lx1, D / 2 + .06)], U)
    # signs, and what the house is for
    b = MB(); M = o.F['s']; ek(b, 'muehle' if mill else 'saege', (o.u('s', -1.6 + 1.65), -.215, F + 2.6 + .04), 1.5, .375, M) if False else ek(b, 'muehle' if mill else 'saege', (o.u('s', 1.7), -.215, F + 2.58), 1.7, .425, M); s.put(b, 'schild', 'window', 'wood', [mbox(M, (o.u('s', 1.7), -.2, F + 2.58), (.85, .03, .21))], ghost=True, hp=12); X = W / 2 + .78; Bm = [box(X, 0, 1.0, .46, 1.95, 1.0)]; b = MB(); m2 = MB(); q = random.Random(6)
    if mill:
        R0, w, M = 1.95, .86, T(X, 0, 2.0, ry=90); n = 16
        for sx in (-1, 1): K = M @ T(0, 0, sx * w / 2); b.lathe([(R0 - .3, -.035), (R0, -.035), (R0, .035), (R0 - .3, .035), (R0 - .3, -.035)], 'oldlog', 28, M=K); [b.box((math.cos(a) * R0 * .46, math.sin(a) * R0 * .46, 0), (R0 * .84, .12, .08), 'oldlog', (0, 0, math.degrees(a)), grain=0, M=K) for a in np.linspace(0, 6.2832, 9)[:-1]]
        [b.box((math.cos(a) * (R0 - .11), math.sin(a) * (R0 - .11), 0), (.42, .03, w), 'moos' if i % 5 == 1 else 'planks', (0, 0, math.degrees(a) + 14), grain=2, M=M) for i, a in enumerate(np.linspace(0, 6.2832, n + 1)[:-1])]; b.tube([(4.4, 0, 2.0), (X + .7, 0, 2.0)], .17, 'oldlog', 12, endmat='cutwood'); b.box((X + .72, 0, .95), (.3, .5, 1.9), 'bruchstone', ch=.03)
        [ybox(m2, X + a, X + e, -.3, 6.2, c, d, 'planks', grain=1) for a, e, c, d in ((-.4, .4, 4.08, 4.13), (-.44, -.4, 4.08, 4.45), (.4, .44, 4.08, 4.45))]; [strut(m2, (X + sg * .75, y, -.2), (X + sg * .3, y, 4.05), .12, .12, 'balken') for y in (3.0, 5.9) for sg in (-1, 1)]; [m2.box((X, y, z), (1.1 if z < 3 else .9, .1, .12), 'balken', grain=0) for y in (3.0, 5.9) for z in (1.9, 4.0)]
        c = MB(); cog(c, T(4.0, 0, F + 1.75, ry=90), .72, .14, 24); c.tube([(3.3, 0, F + .1), (3.3, 0, U + .9)], .1, 'balken', 10); cog(c, T(3.3, 0, F + 2.3), .4, .12, 14, spokes=4); [c.box((x, .6, F + .62), (.2, .9, 1.24), 'balken', ch=.01) for x in (2.6, 4.7)]; c.box((3.65, .6, F + 1.2), (2.3, .9, .12), 'planks', ch=0, grain=0); [sack(c, 2.9 + k * .42, .55 + .1 * (k % 2), F, k + 3) for k in range(4)]
    else:
        for row in range(5): [log(b, 'x', -1.95 + q.uniform(-.1, .05), 1.95 + q.uniform(-.05, .15), (0, 0), .2, row * 5 + k + 11, mat='rinde', seg=9, M=T(X + (k - .5) * .42 + q.uniform(-.02, .02), 0, .2 + row * .385, rz=90)) for k in range(2)]
        [b.box((X + sg * .5, y, 1.05), (.12, .12, 2.5), 'balken', ch=0, grain=2) for sg in (-1, 1) for y in (-1.5, 1.5)]; [strut(m2, (X, y, -.2), (X, y, 4.1), .16, .16, 'balken') for y in (3.0, 5.9)]; strut(m2, (X, -1.2, 4.2), (X, 6.2, 4.2), .18, .2, 'balken'); [strut(m2, (X, y, 3.2), (X, y + d, 4.1), .1, .1, 'balken') for y, d in ((3.0, -1.0), (5.9, -1.0))]; m2.tube([(X, -.8, 4.1), (X, -.8, 2.6)], .014, 'iron', 5); m2.box((X, -.8, 2.5), (.1, .06, .22), 'iron')
        c = MB(); [c.box((x, y, F + 1.35), (.16, .16, 2.7), 'balken', ch=.01, grain=2) for x in (2.75,) for y in (.05, 1.15)]; [c.box((2.75, .6, z), (.14, 1.2, .16), 'balken', ch=.01, grain=1) for z in (F + .5, F + 1.25, F + 2.6)]; [c.box((2.75, .6 + d, F + 1.3), (.1, .012, 1.5), 'iron') for d in (-.2, -.07, .07, .2)]; [c.box((3.65, .6 + d, F + .35), (2.4, .1, .16), 'balken', ch=0, grain=0) for d in (-.4, .4)]; log(c, 'x', 2.45, 4.85, (-.6, F + .78), .3, 91, mat='rinde', seg=12); [c.box((4.9, .6 + d * .34, F + .9 + .06 * k), (.0 + 1.0, .3, .04), 'cutwood', (0, 0, 2 * k), grain=0) for k in range(6) for d in (-1, 0)]
    s.put(b, 'rad', 'panel', 'log', Bm, hp=420); s.put(m2, 'rinne', 'window', 'wood', [box(X, 2.9, 4.1, .4, 3.2, .2)], ghost=True, hp=90); s.put(c, 'maschine', 'panel', 'log', [box(3.65, .6, F + .65, 1.2, .5, .65)], inner=True, hp=260)
    for i, x in enumerate((2.0, 4.1)):
        b = MB(); M = T(x, .1, U)
        if mill: b.lathe([(0, 0), (.7, 0), (.7, .62), (.62, .7), (.2, .7)], 'planks', 18, M=M); [b.lathe([(.71, z), (.725, z + .02), (.71, z + .05)], 'iron', 18, M=M) for z in (.1, .5)]; v = [(sx * w_, sy * w_, z) for z, w_ in ((.86, .14), (1.35, .42)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; b.add(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)], [[(0, 0), (.8, 0), (.8, .5), (0, .5)]] * 8, 'planks', False, M); [b.box((sx * .4, sy * .4, 1.0), (.07, .07, .7), 'balken', M=M) for sx in (-1, 1) for sy in (-1, 1)]
        else: [b.box((q.uniform(-.03, .03), (k - 1.5) * .31, .05 + .115 * j), (1.36, .29, .05), 'cutwood' if (j + k) % 3 else 'planks', (0, 0, q.uniform(-1, 1)), ch=0, grain=0, M=M) for j in range(6) for k in range(4)]; [b.box((sx * .5, 0, .1 + .115 * j), (.05, 1.2, .05), 'balken', M=M) for j in range(6) for sx in (-1, 1)]
        s.put(b, f'oben{i}', 'panel', 'wood', [box(x, .1, U + .36, .68, .64, .36)], inner=True, hp=150)
    sacks(s, 'sa', -1.5, y0 + .34, U, 3, 1, 3, 0, 4); goods(s, 'g0', [('sack', -4.6, -2.8, F, 1), ('sack', -4.1, -3.0, F, 2), ('box', -2.4, 2.9, F, 3), ('barrel', 5.1, 2.9, F, 5)] if mill else [('box', -4.6, -2.8, F, 1), ('box', -3.9, -2.9, F, 2), ('box', -2.4, 2.9, F, 3), ('barrel', 5.1, 2.9, F, 5)]); bench(s, 'be', -3.9, .4 + .6, F, 1.5, 90) if False else None; bulb(s, 0, -1.6, F + 2.2, 'lamp'); bulb(s, 1.9, 1.7, F + 2.2, 'lamp2'); bulb(s, 0, 0, Z + 1.1, 'lamp3'); s.mark('door', 0, -D / 2 - 1.6, 0); return s
def muehle(): return werk('muehle', True)
def saegewerk(): return werk('saegewerk', False)
if __name__ == '__main__': main('eifel2', [regelbau, stollen, unterstand, kallbruecke, muehle, saegewerk])
