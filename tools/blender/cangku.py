"""The great warehouse on the Suzhou Creek. It stands with its feet in the water: the front (-y) is the creek, the back (+y) the road where the carts stopped. 48 x 24 m, bays of 6 m.
Heights above the street: cellar -2.8, loading hall 1.0, first storey 5.8, second storey 9.8, roof 13.8. No stair goes all the way up; they lie at opposite ends, so every floor has to be crossed.
Run: SUMMER=1 tools/blender/build.sh cangku.py cangku"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from teras import *
from palotalot import knots, wallx, slab_, line, raggededge, band
from kitcity import bulb
W, D, TH = 48.0, 24.0, .5; HX, HY = W / 2, D / 2; ZC, ZH, Z1, Z2, ZR, ZW = -2.8, 1.0, 5.8, 9.8, 13.8, -3.6; SL = .3
COLS = [(x, y) for x in range(-18, 19, 6) for y in (-6, 0, 6)]
WELL = (-5.7, 5.7, .3, 5.7)
# holes in the floors, x0 x1 y0 y1: light well, stairs, hoist, broken places
HOLES = {ZH: [(20.4, 22.6, -1.4, 2.4), (-9.6, -8.4, 8.5, 9.7), (-5.2, -.8, -11.4, -9.4)], Z1: [WELL, (-23.5, -21.3, -1.2, 3.6), (-9.6, -8.4, 8.5, 9.7), (4.4, 11.8, -10.9, -7.1)], Z2: [WELL, (21.3, 23.5, -2.7, 1.6), (-9.6, -8.4, 8.5, 9.7)], ZR: [WELL, (-23.5, -21.3, -2.7, 1.6), (-9.6, -8.4, 8.5, 9.7)]}
def cutup(x0, x1, y0, y1, holes):
    """The rectangle without its holes, as few rectangles as a plain cut gives."""
    ys = sorted({y0, y1, *[min(y1, max(y0, v)) for h in holes for v in h[2:]]}); o = []
    for a, e in zip(ys, ys[1:]):
        if e - a < .01: continue
        m = (a + e) / 2; x = x0
        for h in sorted([h for h in holes if h[2] < m < h[3]]):
            if h[0] > x + .01: o.append((x, h[0], a, e))
            x = max(x, h[1])
        if x < x1 - .01: o.append((x, x1, a, e))
    return o
def floor_(b, B, x0, x1, y0, y1, z, holes, top, under='concrete', th=SL, cell=1.25, box_=True):
    for a, e, c, d in cutup(x0, x1, y0, y1, holes):
        m = top((a + e) / 2, (c + d) / 2) if callable(top) else top; m and quad(b, [(a, c, z), (e, c, z), (e, d, z), (a, d, z)], m, None, [(c, a), (c, e), (d, e), (d, a)] if m in ('floor', 'planks') else [(a, c), (e, c), (e, d), (a, d)], cell); under and quad(b, [(a, d, z - th), (e, d, z - th), (e, c, z - th), (a, c, z - th)], under, None, None, cell); box_ and B.append(box((a + e) / 2, (c + d) / 2, z - th / 2, (e - a) / 2, (d - c) / 2, th / 2))
    for a, e, c, d in holes:
        if a > x1 or e < x0 or c > y1 or d < y0: continue
        for p in ([(a, c), (e, c)], [(e, c), (e, d)], [(e, d), (a, d)], [(a, d), (a, c)]): (p0, p1) = p; quad(b, [(*p1, z - th), (*p0, z - th), (*p0, z), (*p1, z)], 'concrete', cell=3)
def wallh(b, B, M, L, z0, z1, holes, out, inn, th=TH, cell=1.5, rev='concrete', arch=None):
    """Straight wall from x = 0 to L, outer face at y = 0, with square openings (x0, x1, z0, z1). out / inn: a surface or a function of the height."""
    xs = sorted({0, L, *[v for h in holes for v in h[:2]]})
    def face(a, e, c, d, y, mat, sg):
        for m, p, r in (mat(c, d) if callable(mat) else [(mat, c, d)]): P = [(a, y, p), (e, y, p), (e, y, r), (a, y, r)]; quad(b, P if sg < 0 else P[::-1], m, M, [(a, p), (e, p), (e, r), (a, r)] if sg < 0 else [(a, r), (e, r), (e, p), (a, p)], cell)
    runs = []
    for a, e in zip(xs, xs[1:]):
        m = (a + e) / 2; z = z0; r = []
        for h in sorted([h for h in holes if h[0] < m < h[1]], key=lambda h: h[2]):
            if h[2] > z + .01: r.append((z, h[2]))
            z = h[3]
        if z < z1 - .01: r.append((z, z1))
        if runs and runs[-1][2] == r: runs[-1][1] = e
        else: runs.append([a, e, r])
    for a, e, r in runs:
        for c, d in r: out and face(a, e, c, d, 0, out, -1); inn and face(a, e, c, d, th, inn, 1); B.append(mbox(M, ((a + e) / 2, th / 2, (c + d) / 2), ((e - a) / 2, th / 2, (d - c) / 2)))
    for a, e, c, d in holes:
        c = max(c, z0); d = min(d, z1); quad(b, [(a, 0, c), (e, 0, c), (e, th, c), (a, th, c)], rev, M, cell=2) if c > z0 + .01 else None; quad(b, [(a, th, d), (e, th, d), (e, 0, d), (a, 0, d)], rev, M, cell=2) if d < z1 - .01 else None
        a > .01 and quad(b, [(a, 0, c), (a, th, c), (a, th, d), (a, 0, d)], rev, M, cell=2); e < L - .01 and quad(b, [(e, th, c), (e, 0, c), (e, 0, d), (e, th, d)], rev, M, cell=2)
def two(low, high, z): return lambda c, d: [(m, p, r) for m, p, r in ((low, c, min(d, z)), (high, max(c, z), d)) if r - p > .01]
def mushroom(b, B, x, y, z0, z1, paint='greenl', white='whitel', r=.36):
    """Round concrete column that opens like a mushroom under the slab above it."""
    M = T(x, y); c = z0 + 1.35; b.lathe([(r + .015, z0), (r + .015, c)], paint, 12, M=M); b.lathe([(r + .015, c), (r, c + .01), (r, z1 - .95), (r * 1.25, z1 - .72), (1.02, z1 - .16)], white, 12, M=M); b.box((x, y, z1 - .08), (2.3, 2.3, .16), white, off=None); B += [box(x, y, (z0 + z1) / 2, r * .94, r * .94, (z1 - z0) / 2), mbox(T(x, y, (z0 + z1) / 2, rz=45), (0, 0, 0), (r * .94, r * .94, (z1 - z0) / 2)), box(x, y, z1 - .3, .72, .72, .24)]
def steps(b, B, x0, x1, ya, yb, z0, z1, n, mat='concrete', under='concrete'):
    """Straight concrete flight from (ya, z0) up to (yb, z1), closed below, with a clean underside."""
    h, r = (z1 - z0) / n, (yb - ya) / n; sg = 1 if r > 0 else -1; low = lambda y: max(z0, z0 + (y - ya) / (yb - ya) * (z1 - z0) - .22)
    for i in range(n):
        a, e, z = ya + i * r, ya + (i + 1) * r, z0 + (i + 1) * h; P = [(x0, a), (x1, a), (x1, e), (x0, e)]; P = P if sg > 0 else P[::-1]; quad(b, [(*p, z) for p in P], mat, cell=1); F = [(x0, a, z - h), (x1, a, z - h), (x1, a, z), (x0, a, z)]; quad(b, F if sg > 0 else F[::-1], mat, cell=1); B.append(box((x0 + x1) / 2, (a + e) / 2, z - .1, (x1 - x0) / 2, abs(r) / 2 + .005, .1))
        for x, s in ((x0, -1), (x1, 1)): v = [(x, a, low(a)), (x, e, low(e)), (x, e, z), (x, a, z)]; v = v if s * sg > 0 else v[::-1]; b.add(v, [(0, 1, 2, 3)], [[(p[1], p[2]) for p in v]], under)
    y0 = ya + (yb - ya) * .22 / (z1 - z0); P = [(x0, yb, low(yb)), (x1, yb, low(yb)), (x1, y0, z0), (x0, y0, z0)]; quad(b, P if sg > 0 else P[::-1], under, cell=1.2)
def railing(s, id, runs, h=1.0, mat='iron', hp=60):
    """Pipe railing: each run a list of points (x, y, z); two rails, posts every 1.6 m."""
    b = MB(); B = []
    for pts in runs:
        for k in (h, h * .52): b.tube([(x, y, z + k) for x, y, z in pts], .022, mat, 5, caps=False)
        for p, r in zip(pts, pts[1:]):
            L = math.dist(p, r); n = max(1, round(L / 1.6)); [b.tube([tuple(p[k] + (r[k] - p[k]) * i / n for k in range(3)), (p[0] + (r[0] - p[0]) * i / n, p[1] + (r[1] - p[1]) * i / n, p[2] + (r[2] - p[2]) * i / n + h)], .02, mat, 5, caps=False) for i in range(n + 1)]; [B.append(mbox(along((p[0], p[1], p[2] + k), (r[0], r[1], r[2] + k)), (L / 2, 0, 0), (L / 2, .025, .03))) for k in (h, h * .52)]
    s.put(b, id, 'window', 'steel', B, hp=hp)
def ladder_(s, id, x, y, z0, z1, face=-1, w=.46):
    """Iron ladder on a wall; face = which way its climber's back looks along y."""
    b = MB(); [b.tube([(x + k * w / 2, y, z0), (x + k * w / 2, y, z1 + 1.0)], .022, 'iron', 5) for k in (-1, 1)]; n = int((z1 + .9 - z0) / .3); [b.tube([(x - w / 2, y, z0 + .3 * (i + 1)), (x + w / 2, y, z0 + .3 * (i + 1))], .014, 'iron', 5, caps=False) for i in range(n)]; s.put(b, id + 'ladder', 'fixed', 'steel', [box(x, y, (z0 + z1 + 1.0) / 2, w / 2, .04, (z1 + 1.0 - z0) / 2)])
WINS = [-21, -15, -9, -3, 3, 9, 15, 21]
def cangku():
    s = Set('cangku', ground=False); s.sky = .72; q = random.Random(37); Mw = dict(zip('seno', sides(W, D))); Mw['e'] = Mw['e'] @ T(TH, 0); Mw['o'] = Mw['o'] @ T(TH, 0); LEN = {'s': W, 'n': W, 'e': D - 2 * TH, 'o': D - 2 * TH}
    U = {'s': lambda p: p + HX, 'n': lambda p: HX - p, 'e': lambda p: p + HY - TH, 'o': lambda p: HY - TH - p}
    out = lambda d: lambda c, e: [('brick', c, e)]
    # ---- floors
    b = MB(); B = []
    floor_(b, B, -HX + .4, HX - .4, -HY + .4, HY - .4, ZC, [(-5.4, -.6, -HY + .3, -1.5)], 'renderdark', None, .3, 1.25)
    for x, y, w, d in ((-5.55, -6.6, .3, 10.8), (-.45, -6.6, .3, 10.8), (-3.0, -1.35, 5.4, .3)): b.box((x, y, -4.15), (w, d, 2.1), 'ashlar', ch=0); B.append(box(x, y, -4.15, w / 2, d / 2, 1.05))  # walls of the boat basin down to its bed
    floor_(b, B, -HX + .4, HX - .4, -HY + .4, HY - .4, ZH, HOLES[ZH], lambda x, y: 'concrete', 'whitel'); floor_(b, B, -HX + .4, HX - .4, -HY + .4, HY - .4, Z1, HOLES[Z1], 'floor', 'whitel'); s.put(b, 'f', 'fixed', 'concrete', B)
    b = MB(); B = []; floor_(b, B, -HX + .4, HX - .4, -HY + .4, HY - .4, Z2, HOLES[Z2], 'concrete', 'greyl'); s.put(b, 'f2', 'fixed', 'concrete', B)
    # roof: whole up to x = 9, broken away in the north-east corner
    b = MB(); B = []; floor_(b, B, -HX + .4, 9.0, -HY + .4, HY - .4, ZR, HOLES[ZR], 'renderdark', 'soot'); edge0 = raggededge(4.4, 1.15, 5, 6.2); edge = lambda x: min(edge0(x), 3.55 + max(0, abs(x - 15.2) - 1.9) * 2.2); edge.broken = True;  # it hangs from the slab where the slope begins
    slab_(b, B, 9.0, HX - .4, line(-HY + .4), edge, ZR, q, 'renderdark', 1.0, False, SL)
    for k in range(26): x = 9.3 + k * .54; y = edge(x); l = q.uniform(.3, 1.3); b.tube([(x, y - .1, ZR - .16), (x + q.uniform(-.08, .08), y + l * .5, ZR - .18 - l * .1), (x + q.uniform(-.2, .2), y + l, ZR - .2 - l * q.uniform(.25, .8))], .012, 'rust', 4, caps=False)
    v = [(9.0, edge(9.0), ZR - SL), (9.0, HY - .4, ZR - SL), (9.0, HY - .4, ZR), (9.0, edge(9.0), ZR)]; b.add(v, [(0, 1, 2, 3)], [[(p[1], p[2]) for p in v]], 'concrete'); s.put(b, 'f3', 'fixed', 'concrete', B)
    # ---- the piece of roof that hangs down into the second storey: a slope of 32 degrees, and the slab that fell from the first storey into the hall
    b = MB(); B = []; y0, y1 = 3.5, 10.2; an = math.degrees(math.atan2(ZR - Z2, y1 - y0)); L = math.hypot(ZR - Z2, y1 - y0) + .25; A = T(15.2, y0, ZR - .02) @ T(rx=-an); b.box((0, L / 2, -.13), (3.6, L, .26), 'concrete', M=A, ch=.03); B.append(mbox(A, (0, L / 2, -.13), (1.8, L / 2, .13))); [b.tube([(x, L - .1, -.12), (x + q.uniform(-.1, .1), L + .35, -.08 + q.uniform(-.1, .2))], .012, 'rust', 4, M=A) for x in np.linspace(-1.6, 1.6, 9)]
    x0, x1 = 4.5, 11.9; an = math.degrees(math.atan2(Z1 - ZH, x1 - x0)); L = math.hypot(Z1 - ZH, x1 - x0) + .2; A = T(x1, -9.0, Z1 - .02) @ T(rz=180) @ T(ry=an); b.box((L / 2, 0, -.13), (L, 3.6, .26), 'concrete', M=A, ch=.03); B.append(mbox(A, (L / 2, 0, -.13), (L / 2, 1.8, .13))); [b.tube([(.1, y, -.12), (-.35, y + q.uniform(-.1, .1), -.16)], .012, 'rust', 4, M=A) for y in np.linspace(-1.6, 1.6, 9)]
    s.put(b, 'slope', 'fixed', 'concrete', B); b = MB(); B = []; heap(b, B, 15.2, 10.4, 6.5, 2.6, .55, 5, ('brick', 'concrete', 'concrete'), 26, 'sora', Z2); heap(b, B, 21.2, 8.6, 4.4, 5.2, .7, 6, ('brick', 'brick', 'concrete'), 30, 'sora', Z2); heap(b, B, 4.0, -9.0, 2.8, 4.6, .45, 7, ('concrete', 'brick'), 18, 'sora', ZH); s.put(b, 'rub', 'fixed', 'brick', B)
    # ---- columns
    b = MB(); B = []; [mushroom(b, B, x, y, ZC, ZH - SL, 'renderdark', 'whitel') for x, y in COLS if (x, y) not in ()]; [mushroom(b, B, x, y, ZH, Z1 - SL) for x, y in COLS]; s.put(b, 'c0', 'fixed', 'concrete', B); b = MB(); B = []; [mushroom(b, B, x, y, Z1, Z2 - SL, 'papers', 'whitel') for x, y in COLS]; [mushroom(b, B, x, y, Z2, ZR - SL, 'paloc', 'palow') for x, y in COLS if not (x >= 12 and y == 6)]; s.put(b, 'c1', 'fixed', 'concrete', B)
    b = MB(); B = []  # two columns under the broken corner: stumps
    for x, h in ((12, 1.5), (18, 2.4)): b.lathe([(.375, Z2), (.375, Z2 + 1.3), (.36, Z2 + h * .9), (.2, Z2 + h), (0, Z2 + h - .1)], 'paloc', 12, M=T(x, 6)); B.append(box(x, 6, Z2 + h / 2, .34, .34, h / 2)); [b.tube([(x + .2 * math.cos(a), 6 + .2 * math.sin(a), Z2 + h - .1), (x + .25 * math.cos(a), 6 + .25 * math.sin(a), Z2 + h + .4), (x + q.uniform(.3, .7) * math.cos(a), 6 + .5 * math.sin(a), Z2 + h + q.uniform(.5, .8))], .013, 'rust', 4, caps=False) for a in np.linspace(0, 5.4, 7)]
    s.put(b, 'c2', 'fixed', 'concrete', B)
    # ---- outer walls, storey by storey
    HALLW, WS = (2.35, 4.25), (1.0, 3.05); D_N, D_S = (-15, -3, 9), (-9, 15)
    for d in 'seno':
        M, L, u = Mw[d], LEN[d], U[d]; b = MB(); B = []; G = []
        # the cellar walls stand in the water
        if d == 's': hs = [(u(-5.2), u(-.8), ZW - 2, -.35), (u(8), u(10), ZC, ZC + 2.25), *[(u(x) - .8, u(x) + .8, -.5, .25) for x in (-15, 3, 15)]]
        elif d == 'o': hs = [(u(7) - .8, u(7) + .8, ZC, ZC + 2.2)]
        else: hs = []
        wallh(b, B, M, L, ZW - 1.6, ZH - .02, hs, lambda c, e: [(m, p, r) for m, p, r in (('ashlar', c, min(e, -.1)), ('concrete', max(c, -.1), e)) if r - p > .01], two('tar2', 'renderdark', ZC + .9), rev='ashlar')
        for x0, x1, a, e in [h for h in hs if h[3] == .25]: [b.tube([(x0 + (x1 - x0) * k / 7, TH / 2, a), (x0 + (x1 - x0) * k / 7, TH / 2, e)], .016, 'iron', 5, caps=False, M=M) for k in range(1, 7)]
        # the loading hall
        H0 = []
        if d == 'n': H0 = [(u(x) - 1.7, u(x) + 1.7, ZH, ZH + 3.3) for x in D_N]; G = [(u(x) - 1.8, u(x) + 1.8, *HALLW) for x in WINS if x not in D_N]
        if d == 's': H0 = [(u(x) - 1.5, u(x) + 1.5, ZH, ZH + 3.0) for x in D_S]; G = [(u(x) - 1.8, u(x) + 1.8, *HALLW) for x in WINS if x not in D_S]
        if d == 'e': H0 = [(u(8.6) - 1.2, u(8.6) + 1.2, ZH, ZH + 2.8)]; G = [(u(x) - 1.6, u(x) + 1.6, *HALLW) for x in (-8.6,)]
        if d == 'o': H0 = [(u(-8) - 1.2, u(-8) + 1.2, ZH, ZH + 2.8)]; G = [(u(x) - 1.6, u(x) + 1.6, *HALLW) for x in (8.4,)]
        wallh(b, B, M, L, ZH - .02, Z1 - .02, H0 + G, out(d), two('greenl', 'whitel', ZH + 1.35))
        # first storey
        G1 = [(u(x) - 1.8, u(x) + 1.8, Z1 + WS[0], Z1 + WS[1]) for x in WINS] if d in 'sn' else [(u(x) - 1.6, u(x) + 1.6, Z1 + WS[0], Z1 + WS[1]) for x in ((8.4,) if d == 'e' else (-8.4, -3.2))]; O1 = [(u(-5.8) - .75, u(-5.8) + .75, Z1, Z1 + 2.2)] if d == 'e' else [(u(7.5) - 1.1, u(7.5) + 1.1, Z1, Z1 + 2.5)] if d == 'o' else []
        wallh(b, B, M, L, Z1 - .02, Z2 - .02, G1 + O1, out(d), two('papers', 'whitel', Z1 + 1.35)); s.put(b, 'w' + d, 'fixed', 'brick', B); G = G + G1
        # second storey: burnt out; its north-east corner is gone
        b = MB(); B = []; h2 = [(u(x) - 1.8, u(x) + 1.8, Z2 + WS[0], Z2 + WS[1]) for x in WINS] if d in 'sn' else [(u(x) - 1.6, u(x) + 1.6, Z2 + WS[0], Z2 + WS[1]) for x in ((-8.4,) if d == 'e' else (-8.4, 7.8))]; o2 = [(u(2.9) - .75, u(2.9) + .75, Z2, Z2 + 2.2)] if d == 'e' else [(u(-4.125) - .75, u(-4.125) + .75, Z2, Z2 + 2.2)] if d == 'o' else []; full = ZR + 1.05
        K = {'n': [(0, Z2 + .7), (2.5, Z2 + .5), (6.5, Z2 + 1.1), (9.5, Z2 + .8), (12.5, Z2 + 2.6), (14.6, full), (L, full)], 'e': [(0, full), (L - 9.5, full), (L - 8.6, ZR - .3), (L - 7, Z2 + 2.9), (L - 4, Z2 + 1.2), (L, Z2 + .7)]}.get(d, [(0, full), (L, full)]); top = knots(K, .3, 3)
        face = lambda sg, mats: (lambda b_, a, e, z, ua, ue: [P and b_.add([(X, sg * TH / 2, Z) for X, Z in (P if sg < 0 else P[::-1])], [tuple(range(len(P)))], [[(X, Z) for X, Z in (P if sg < 0 else P[::-1])]], m, M=M @ T(0, TH / 2)) for m, c0, c1 in mats for P in [band(a, e, z, ua, ue, c0, c1)]])
        wallx(b, B, M @ T(0, TH / 2), 0, L, Z2 - .02, top, h2 + o2, TH, face(-1, [('palob', 0, 99)]), face(1, [('palod', 0, Z2 + 1.35), ('palow', Z2 + 1.35, ZR), ('greyl', ZR, 99)]), cuts=[k * 1.5 for k in range(1, int(L / 1.5))], sill='concrete'); s.put(b, 'v' + d, 'fixed', 'brick', B)
        # concrete skeleton on the outside: posts at every bay, bands at every floor; coping of the parapet
        b = MB(); B = []; X = [0, *range(6, int(W), 6), W] if d in 'sn' else [5.5, 11.5, 17.5]; O = .09
        for x in X:
            t = min(top(min(L, max(0, x - .3))), top(max(0, min(L, x + .3)))); t = full - .02 if t > full - .1 else t - .25; a, e = (x - .3, x + .3) if 0 < x < L else ((-.0, .5) if x == 0 else (L - .5, L)); z = .0
            while z < t: n = min(t, z + 2.4); quad(b, [(a, -O, z), (e, -O, z), (e, -O, n), (a, -O, n)], 'greyl', M, cell=1.3); quad(b, [(a, .02, z), (a, -O, z), (a, -O, n), (a, .02, n)], 'greyl', M, cell=3); quad(b, [(e, -O, z), (e, .02, z), (e, .02, n), (e, -O, n)], 'greyl', M, cell=3); z = n
        for z in (Z1, Z2, ZR):
            runs = [(0, L)]
            if z == ZR: runs = {'n': [(15.0, L)], 'e': [(0, L - 9.7)]}.get(d, runs)
            for a, e in runs: b.box(((a + e) / 2, -.04, z - .17), (e - a + (.0 if d in 'eo' else .16 if e - a > 47 else 0), .18, .42), 'greyl', M=M, off=None)
        for a, e in {'n': [(14.9, L)], 'e': [(0, L - 9.6)]}.get(d, [(0, L)]): b.box(((a + e) / 2, TH / 2, full + .06), (e - a, TH + .16, .13), 'greyl', M=M)
        s.put(b, 'w' + d, 'fixed', 'concrete')
        # windows: iron bars, what is left of the panes
        for i, g in enumerate(G + h2):
            burnt_ = g[2] > Z2; m = (g[0] + g[1]) / 2
            if burnt_ and top(m) < g[3] + .1: continue
            b = MB(); pane(b, *g, 5, 3, q, .06 if burnt_ else .42, M, TH * .55); s.put(b, f'g{d}{i}', 'window', 'glass', [mbox(M, (m, TH * .55, (g[2] + g[3]) / 2), ((g[1] - g[0]) / 2, .03, (g[3] - g[2]) / 2))], ghost=True, hp=14)
        # sliding iron doors of the hall, pushed open
        for i, (a, e, c, t) in enumerate(H0): w = e - a; x = a - w / 2 - .02 if i % 2 == 0 else e + w / 2 + .02; b = MB(); b.box((x, TH + .1, c + (t - c) / 2 + .04), (w, .06, t - c + .1), 'tingreen', M=M, grain=2); [b.box((x, TH + .15, c + k * (t - c)), (w, .05, .12), 'rust', M=M) for k in (.08, .5, .93)]; b.box(((a + e) / 2 + (x - (a + e) / 2) / 2, TH + .1, t + .16), (w * 2.1, .08, .1), 'rust', M=M); s.put(b, f'd{d}{i}', 'panel', 'tin', [mbox(M, (x, TH + .1, (c + t) / 2), (w / 2, .05, (t - c) / 2))], hp=260)
    # ---- stairs
    b = MB(); B = []; steps(b, B, -23.45, -21.5, -3.2, 3.61, ZH, Z1, 24); steps(b, B, 21.5, 23.45, 3.0, -2.71, Z1, Z2, 20); steps(b, B, -23.45, -21.5, 3.0, -2.71, Z2, ZR, 20); steps(b, B, 20.55, 22.5, -3.0, 2.41, ZC, ZH, 19); s.put(b, 'st', 'fixed', 'concrete', B)
    r = 1.0; railing(s, 'r1', [[(-21.45, -2.9, ZH + .2), (-21.45, 3.4, Z1)], [(-21.25, 3.5, Z1), (-21.25, -1.25, Z1), (-23.4, -1.25, Z1)], [(21.45, 2.7, Z1 + .2), (21.45, -2.5, Z2)], [(21.25, -2.6, Z2), (21.25, 1.65, Z2), (23.4, 1.65, Z2)], [(-21.45, 2.7, Z2 + .2), (-21.45, -2.5, ZR)], [(22.65, -1.45, ZH), (20.35, -1.45, ZH), (20.35, 2.3, ZH)], [(20.5, -2.7, ZC + .2), (20.5, 2.2, ZH)]])
    w = WELL; ring = lambda z: [(w[0] - .1, w[2] - .1, z), (w[1] + .1, w[2] - .1, z), (w[1] + .1, w[3] + .1, z), (w[0] - .1, w[3] + .1, z), (w[0] - .1, w[2] - .1, z)]; railing(s, 'r2', [ring(Z1)]); railing(s, 'r3', [ring(Z2)[2:5], [(w[0] - .1, w[2] - .1, Z2), (1.0, w[2] - .1, Z2)]]); railing(s, 'r4', [[(4.3, -11.0, Z1), (4.3, -7.0, Z1), (11.6, -7.0, Z1)]]); railing(s, 'r5', [[(-1.7, -1.4, ZC), (-.5, -1.4, ZC), (-.5, -5.0, ZC)], [(-4.3, -1.4, ZC), (-5.5, -1.4, ZC), (-5.5, -9.0, ZC)]])
    # ---- hoist: hatches one above the other, a ladder through all of them
    [ladder_(s, f'l{i}', -9.0, 9.62, a, e) for i, (a, e) in enumerate(((ZC, ZH), (ZH, Z1), (Z1, Z2), (Z2, ZR)))]
    # ---- house over the stair on the roof, hut of the hoist
    b = MB(); B = []; f = lambda M, L, holes, z=ZR + 2.5: wallh(b, B, M, L, ZR, z, holes, 'greyl', 'whitel', .2, 1.3, 'greyl'); f(T(-23.6, -5.3), 3.2, []); f(T(-20.4, -5.1, rz=90), 6.9, [(.55, 1.95, ZR, ZR + 2.1)]); f(T(-20.4, 2.0, rz=180), 3.2, [(1.1, 2.0, ZR + 1.1, ZR + 1.9)]); f(T(-23.6, 1.8, rz=270), 6.9, []); b.box((-22.0, -1.65, ZR + 2.58), (3.5, 7.7, .16), 'renderdark'); B.append(box(-22.0, -1.65, ZR + 2.58, 1.75, 3.85, .08))
    f(T(-10.4, 8.0), 2.8, [(.6, 2.2, ZR, ZR + 2.1)]); f(T(-7.6, 8.2, rz=90), 2.4, []); f(T(-7.6, 10.8, rz=180), 2.8, []); f(T(-10.4, 10.6, rz=270), 2.4, []); b.box((-9.0, 9.4, ZR + 2.58), (3.1, 3.1, .16), 'renderdark'); B.append(box(-9, 9.4, ZR + 2.58, 1.55, 1.55, .08)); s.put(b, 'hut', 'fixed', 'concrete', B)
    # ---- skylight over the well: a kerb and an iron roof with most of its panes gone
    b = MB(); B = []; a, e, c, d = w[0] - .35, w[1] + .35, w[2] - .35, w[3] + .35
    for x0, x1, y0, y1 in ((a, e, c, w[2]), (a, e, w[3], d), (a, w[0], w[2], w[3]), (w[1], e, w[2], w[3])): ybox(b, x0, x1, y0, y1, ZR, ZR + .62, 'greyl'); B.append(box((x0 + x1) / 2, (y0 + y1) / 2, ZR + .31, (x1 - x0) / 2, (y1 - y0) / 2, .31))
    m, zt = (c + d) / 2, ZR + 2.0; n = 9
    for i in range(n + 1):
        x = a + .15 + (e - a - .3) * i / n; ends = i in (0, n)
        for y in (c + .15, d - .15): (q.random() < .86 or ends) and strut(b, (x, y, ZR + .62), (x, m, zt), .05, .09, 'rust')
    strut(b, (a + .15, m, zt), (e - .15, m, zt), .08, .14, 'rust'); [strut(b, (a + .15, c + .15 + (m - c - .15) * k, ZR + .62 + (zt - ZR - .62) * k), (e - .15, c + .15 + (m - c - .15) * k, ZR + .62 + (zt - ZR - .62) * k), .04, .05, 'rust') for k in (.33, .67)]; [strut(b, (a + .15, d - .15 - (d - .15 - m) * k, ZR + .62 + (zt - ZR - .62) * k), (e - .15, d - .15 - (d - .15 - m) * k, ZR + .62 + (zt - ZR - .62) * k), .04, .05, 'rust') for k in (.33, .67)]
    for i in range(n):
        for k in range(3):
            for y0, y1 in ((c + .15, m), (d - .15, m)):
                if q.random() > .26: continue
                P = [(a + .15 + (e - a - .3) * (i + u) / n, y0 + (y1 - y0) * (k + v) / 3, ZR + .64 + (zt - ZR - .62) * (k + v) / 3) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]; quad(b, P, 'sootglass', cell=9); quad(b, [(x, y, z - .005) for x, y, z in P[::-1]], 'sootglass', cell=9)
    s.put(b, 'sky', 'fixed', 'steel', B)
    # ---- walls inside the cellar
    b = MB(); B = []
    for x in (-12, 12): wallh(b, B, T(x + .15, -HY + TH, rz=90), D - 2 * TH, ZC, ZH - SL, [(2.0, 4.4, ZC, ZC + 2.3), (14.6, 17.0, ZC, ZC + 2.3)], two('renderdark', 'whitel', ZC + 1.1), two('renderdark', 'whitel', ZC + 1.1), .3, 1.4, 'brick')
    s.put(b, 'kw', 'fixed', 'brick', B)
    # ---- light
    [bulb(s, x, y, z + 2.95, f'lamp{i}') for i, (x, y, z) in enumerate(((-15, 3, ZH), (-15, -9, ZH), (-13.5, 9, ZH), (15, 9, ZH), (3, -4, ZH), (15, -3, ZH), (-3, 9, ZH), (3, 9, ZH), (-9, -3, ZH), (21, 3.5, ZH), (-3, -9, ZH), (9, 3, ZH)))]; [bulb(s, x, y, Z1 + 2.55, f'lampy{i}') for i, (x, y) in enumerate(((-19, 9), (-9, -3), (10, 8), (19, -4), (-15, -9), (-3, 9), (9, 3), (3, -4), (15, -9), (19, 5)))]; [bulb(s, x, y, ZC + 2.55, f'lampk{i}') for i, (x, y) in enumerate(((-20, 7), (-17, -3), (-7.5, 3), (3.5, -4), (9, -9), (18.5, 3), (17, -8)))]; [bulb(s, x, y, Z2 + 2.5, f'lampz{i}') for i, (x, y) in enumerate(((-19.6, 1), (-9, -9), (3, 9), (9, -3), (-15, 8.5)))]
    s.smoke = soot; return s
def soot(p, n):
    """How black the burnt storey is there: worst near the broken corner, over the windows and under the ceiling."""
    if p.z < Z2 - .4: return .12
    d = math.hypot(p.x - 16, p.y - 8); k = max(0, 1 - d / 34); return min(.95, .16 + .62 * k + .22 * max(0, (p.z - Z2 - 1.6) / 2.4) + .12 * nz(p.x * .8, p.y * .8 + p.z))
CANGKU = [cangku]
if __name__ == '__main__': main('cangku', CANGKU)
