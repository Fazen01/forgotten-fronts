"""The camp and the ridge of the island map: tents, bunker, footbridges, a lookout in a tree. Run: FF_SUMMER=1 tools/blender/build.sh leiri.py teltta_us ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from saari import *
from forts import bag as sandbag, baglines
# ------------------------------------------------------------------ canvas
def tarp(s, id, M, poly, nx, nj, mat, sag=.07, seed=0, hp=11, th=.014, kind='roof', m=4, uv=1.0, belly=1, stuff='canvas', miss=()):
    lining = mat + 'v' if mat in ('ustelt', 'jptelt') else mat
    """Stretched canvas with four corners (counter-clockwise from outside), sagging between them. Broken: torn open, the rags hang down."""
    q = random.Random(seed + 3); F3 = lambda u, v: V((*bil(poly, u, v), 0)); down = M.to_3x3().inverted() @ V((0, 0, -1))
    def S(u, v): p = F3(u, v); return V((p.x, p.y, -sag * max(0, math.sin(math.pi * u)) ** .8 * max(0, math.sin(math.pi * v)) * belly + .012 * nz(p.x * 2.2 + seed, p.y * 2.2)))
    def quads(b, G, back=True):
        for P in G:
            U = [(p[0] * uv, p[1] * uv) for p in P]; v = [tuple(p) for p in P]; b.add(v, [tuple(range(len(v)))], [U], mat, True, M)
            if back: b.add([(p[0], p[1], p[2] - th) for p in v], [tuple(range(len(v)))[::-1]], [U[::-1]], lining, True, M)
    for i in range(nx):
        for j in range(nj):
            if (i, j) in miss: continue
            u0, u1, v0, v1 = i / nx, (i + 1) / nx, j / nj, (j + 1) / nj; L = lambda a, c: S(u0 + (u1 - u0) * a, v0 + (v1 - v0) * c); ok, hurt = MB(), MB(); g = [[L(a / m, c / m) for a in range(m + 1)] for c in range(m + 1)]
            v = [p[:] for r in g for p in r]; f = [(c * (m + 1) + a, c * (m + 1) + a + 1, (c + 1) * (m + 1) + a + 1, (c + 1) * (m + 1) + a) for c in range(m) for a in range(m)]; f = [k for k in f if (V(v[k[2]]) - V(v[k[3]])).length + (V(v[k[1]]) - V(v[k[0]])).length > .04]; U = [[(v[k][0] * uv, v[k][1] * uv) for k in h] for h in f]; ok.add(v, f, U, mat, True, M); ok.add([(p[0], p[1], p[2] - th) for p in v], [h[::-1] for h in f], [h[::-1] for h in U], lining, True, M)
            n = 12; cu, cv = q.uniform(.4, .6), q.uniform(.4, .6); A = sorted({(k + q.uniform(.2, .8)) * 2 * math.pi / n for k in range(n)} | {math.atan2(y - cv, x - cu) % (2 * math.pi) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))}); rim, ring = [], []
            for a in A: dx, dy = math.cos(a), math.sin(a); t = min(((1 if dx > 0 else 0) - cu) / dx if abs(dx) > 1e-6 else 9, ((1 if dy > 0 else 0) - cv) / dy if abs(dy) > 1e-6 else 9); r = min(.34 * q.uniform(.5, 1.25), t * .84); rim.append(L(cu + dx * t, cv + dy * t)); ring.append(L(cu + dx * r, cv + dy * r))
            for k in range(len(A)):
                e = (k + 1) % len(A); quads(hurt, [[rim[k], rim[e], ring[e], ring[k]]]); a, c = ring[k], ring[e]; mid = (a + c) / 2 + down * q.uniform(.08, .36) + (L(cu, cv) - (a + c) / 2) * q.uniform(0, .5); hurt.add([a[:], c[:], mid[:]], [(0, 1, 2), (2, 1, 0)], [[(0, 0), (.3, 0), (.15, .3)]] * 2, mat, False, M)
            c = [L(0, 0), L(1, 0), L(1, 1), L(0, 1)]; h = 1 if abs(c[0].x - c[3].x) + abs(c[1].x - c[2].x) < .15 else 3; bx = []
            for k in range(h): y = (k + .5) / h; a, e = L(0, y), L(1, y); d = (L(.5, 1) - L(.5, 0)).length / h; (e.x - a.x > .1) and bx.append(mbox(M, ((a.x + e.x) / 2, (a.y + e.y) / 2, -sag * .4), ((e.x - a.x) / 2, d / 2, .03)))
            s.put(ok, f'{id}{i}{j}', kind, stuff, bx, 'ok', hp=hp); s.put(hurt, f'{id}{i}{j}', kind, stuff, bx, 'hurt', hp=hp)
def rope(b, p, q, r=.009): b.tube([p, q], r, 'burlap', 3, caps=False)
def guy(b, p, q):
    """Tent rope from p to a peg at q."""
    rope(b, p, q); x, y = q[:2]; b.tube([(x, y, -.1), (x + (x - p[0]) * .03, y + (y - p[1]) * .03, .16)], .018, 'wood', 5)
def cot(s, id, x, y, z, rz=0, blanket=None):
    """American folding cot."""
    M = T(x, y, z, rz=rz); b = MB(); L, W, h = 1.95, .7, .43; n = 7; P = [(-L / 2 + L * i / n, W / 2 * k, h - .05 * math.cos(k * math.pi / 2) * (1 if 0 < i < n else .5)) for i in range(n + 1) for k in (-1, -.5, 0, .5, 1)]; f = [(i * 5 + k, (i + 1) * 5 + k, (i + 1) * 5 + k + 1, i * 5 + k + 1) for i in range(n) for k in range(4)]; U = [[(P[k][0], P[k][1]) for k in g] for g in f]; b.add(P, f, U, 'ustelt', True, M); b.add([(p[0], p[1], p[2] - .012) for p in P], [g[::-1] for g in f], [g[::-1] for g in U], 'ustelt', True, M)
    [b.tube([(-L / 2 - .03, sy * W / 2, h), (L / 2 + .03, sy * W / 2, h)], .02, 'wood', 6, M=M) for sy in (-1, 1)]; [b.tube([(sx * L * .42 + d * .0, sy * W / 2 * .98, h - .01), (sx * L * .42, -sy * W / 2 * .9, 0)], .016, 'wood', 5, M=M) for sx in (-1, 0, 1) for sy in (-1, 1) for d in (0,)]
    if blanket: b.tube([(L / 2 - .22, -W / 2 + .06, h + .1), (L / 2 - .22, W / 2 - .06, h + .1)], .1, blanket, 9, M=M); ybox(b, -L / 2 + .05, L / 2 - .5, -W / 2 + .04, W / 2 - .04, h - .02, h + .012, blanket, M)
    s.put(b, id, 'panel', 'canvas', [mbox(M, (0, 0, h / 2), (L / 2, W / 2, h / 2))], inner=True, hp=22)
def uscrates(s, id, items, inner=False, M=None):
    """Wooden boxes with American stencils: (x, y, z, turned, which, width)."""
    for i, (x, y, z, rz, k, w) in enumerate(items):
        b = MB(); F = (M or I4) @ T(x, y, z, rz=rz); d, h = w * .58, w * .5; b.box((0, 0, h / 2), (w, d, h), 'lumber', ch=.008, M=F, grain=0); [b.box((0, sy * (d / 2 + .009), h * q), (w, .02, .07), 'lumber', M=F, grain=0) for sy in (-1, 1) for q in (.1, .9)]; [b.box((sx * (w / 2 + .01), 0, h * .62), (.022, d * .5, .07), 'wood', M=F) for sx in (-1, 1)]; [b.box((sx * w * .32, 0, h / 2), (.03, d + .012, h + .012), 'iron', M=F) for sx in (-1, 1)]
        for sg in (0, 180): sk(b, f'us{k}', (0, -d / 2 - .0105, h / 2), min(w * .6, h * 1.5), h * .72, F @ T(rz=sg))
        s.put(b, f'{id}{i}', 'panel', 'wood', [mbox(F, (0, 0, h / 2), (w / 2, d / 2, h / 2))], inner=inner, hp=26)
def bagwall(s, id, pts, rows, seed, hp=190, z0=0): baglines(s, id, pts, rows, seed, hp, z0, snow=False)
# ------------------------------------------------------------------ tents
def teltta_us():
    """American pyramid tent: two sides rolled up against the heat, four cots."""
    s = Set('teltta_us'); s.sky = .9; W, E_, P = 5.0, 2.06, 3.7; h = W / 2; L = math.hypot(h - .16, P - E_); an = math.degrees(math.atan2(P - E_, h - .16)); b = MB(); r = random.Random(5)
    for i, a in enumerate((0, 90, 180, 270)):
        M = T(rz=a) @ T(0, -h, E_) @ T(rx=an); tarp(s, f'r{i}', M, [(-h, 0), (h, 0), (.16, L), (-.16, L)], 2, 2, 'ustelt', .10, i); R_ = T(rz=a); v = MB()  # short skirt along the eave
        n = 12; X = [-h + W * k / n for k in range(n + 1)]; pts = [(x, -h - .015 - .012 * (k % 2), E_ - .24 - .03 * (k % 2)) for k, x in enumerate(X)]; [v.add([(X[k], -h, E_), (X[k + 1], -h, E_), pts[k + 1], pts[k]], [(0, 3, 2, 1), (1, 2, 3, 0)], [[(X[k], 0), (X[k], .24), (X[k + 1], .24), (X[k + 1], 0)], [(X[k + 1], 0), (X[k + 1], .24), (X[k], .24), (X[k], 0)]], 'ustelt', True, R_) for k in range(n)]
        if a in (90, 180): tarp(s, f'w{i}', R_ @ T(0, -h + .02, .02) @ T(rx=86), [(-h, 0), (h, 0), (h, E_ + .02), (-h, E_ + .02)], 3, 1, 'ustelt', .05, 9 + i, kind='wall')
        else: v.tube([(x, -h + .05, E_ - .12 - .03 * math.sin((x + h) / W * math.pi * 3) ** 2) for x in np.linspace(-h + .1, h - .1, 13)], .075, 'ustelt', 7, M=R_); [v.tube([(x + .0 + math.cos(t) * .0, -h + .05 + math.cos(t) * .085, E_ - .13 + math.sin(t) * .09) for t in np.linspace(0, 6.283, 8)], .012, 'burlap', 3, caps=False, M=R_) for x in (-1.25, 0, 1.25)]
        s.put(v, f'v{i}', 'window', 'canvas', [mbox(R_, (0, -h, E_ - .12), (h, .03, .1))], ghost=True, hp=9)
        for x in ((-h, 0) if True else ()): p = R_ @ V((x, -h, E_)); q = R_ @ V((x * 1.26 if x else 0, -h - 1.35, 0)); g = R_ @ V((x * 1.0, -h - 1.3, 0)) if x else None; guy(b, p[:], q[:]); g and guy(b, p[:], g[:])
    [b.tube([(sx * h, sy * h, 0), (sx * h, sy * h, E_ + .05)], .028, 'wood', 6) for sx in (-1, 1) for sy in (-1, 1)]; s.put(b, 'ropes', 'window', 'wood', [box(0, 0, 1, h + 1.3, h + 1.3, 1)], ghost=True, hp=30); b = MB(); b.tube([(0, 0, 0), (0, 0, P + .12)], .05, 'wood', 7); b.lathe([(.50, P - .30), (.36, P - .13), (.2, P + .03), (.07, P + .1), (0, P + .11)], 'ustelt', 12); b.lathe([(.15, P - .02), (.16, P - .05), (.15, P - .08)], 'iron', 10); s.put(b, 'pole', 'beam', 'wood', [box(0, 0, P / 2, .05, .05, P / 2)], hp=60)
    Fz = .12; ground(s, W - .2, W - .2, Fz); cot(s, 'c0', 1.95, 1.0, Fz, 90, 'ustelt'); cot(s, 'c1', .45, 1.95, Fz, 0); cot(s, 'c2', -1.62, 1.95, Fz, 0, 'jblanket'); cot(s, 'c3', 1.95, -1.25, Fz, 90); uscrates(s, 'cr', [(-1.9, -1.8, Fz, 12, 1, .8), (-1.92, -1.78, Fz + .4, 4, 0, .72), (.62, -.62, Fz, -20, 2, .7)], inner=True)
    b = MB(); [b.tube([(x, y, .12), (x * 1.0 + .0, y, .76)], .02, 'wood', 5) for x in (-2.1, -1.3) for y in (-.45, .15)]; ybox(b, -2.2, -1.2, -.55, .25, .76, .79, 'lumber'); sk(b, 'map', (-1.7, -.15, .7915), .62, .42, T(-1.7, -.15, .7915) @ T(rx=-90) @ T(1.7, .15, -.7915)); b.lathe([(0, 0), (.05, .0), (.055, .08), (.05, .08), (.045, .01)], 'tin', 10, M=T(-1.35, .1, .79)); b.lathe([(.05, 0), (.06, .02), (.05, .05), (.035, .06), (.04, .14), (.03, .17), (0, .18)], 'glow' if False else 'tin', 10, M=T(-2.08, .12, .79)); s.put(b, 'table', 'panel', 'wood', [box(-1.7, -.15, .42, .5, .4, .37)], inner=True, hp=22); s.mark('door', -1, -h - 1.6, 0); return s
def teltta_jp():
    """Japanese shelter: bamboo frame, palm leaves on top, canvas at the back, one long sleeping bench."""
    s = Set('teltta_jp'); s.sky = .94; W, D = 5.6, 3.3; hf, hb = 2.38, 1.42; an = math.degrees(math.atan2(hf - hb, D)); L = math.hypot(D, hf - hb)
    posts(s, 'pf', [(x, -D / 2) for x in (-W / 2, 0, W / 2)], 0, hf - .02, .06, 'bambu', 60); posts(s, 'pb', [(x, D / 2) for x in (-W / 2, 0, W / 2)], 0, hb - .02, .055, 'bambu', 60); poles_(s, 'pl', [((-W / 2 - .3, -D / 2, hf), (W / 2 + .3, -D / 2, hf)), ((-W / 2 - .3, D / 2, hb), (W / 2 + .3, D / 2, hb))], .05)
    M = T(0, D / 2 + .35, hb + .10 - .35 * math.tan(rad(an))) @ T(rz=180) @ T(rx=an); thatch(s, 'r', M, [(-W / 2 - .45, 0), (W / 2 + .45, 0), (W / 2 + .4, L + .95), (-W / 2 - .4, L + .95)], 3, 2, .12, 51); b = MB(); [pole(b, *(tuple((M @ V(p))[:]) for p in ((x, .15, .17), (x + .3, L + .8, .19))), .025, 'bambu', 5) for x in (-2.1, .2, 2.0)]; [pole(b, *(tuple((M @ V(p))[:]) for p in ((-W / 2 - .3, y, .21), (W / 2 + .3, y + .1, .2))), .022, 'bambu', 5) for y in (.8, 2.7)]; s.put(b, 'weights', 'window', 'wood', [mbox(M, (0, L / 2, .2), (W / 2, L / 2, .02))], ghost=True, hp=12)
    tarp(s, 'wb', T(0, D / 2 + .02, .06) @ T(rz=180) @ T(rx=88), [(-W / 2, 0), (W / 2, 0), (W / 2, hb - .1), (-W / 2, hb - .1)], 3, 1, 'jptelt', .05, 60, kind='wall'); E1 = T(W / 2 + .02, 0, .0) @ T(rz=90) @ T(rx=90); tarp(s, 'we', E1, [(-.1, .1), (D / 2, .08), (D / 2, hb - .05), (-.1, hb + .47)], 1, 1, 'jptelt', .05, 63, kind='wall')
    b = MB(); y0, y1, z = .0, D / 2 - .12, .42; [b.tube([(x, y, 0), (x, y, z)], .035, 'bambu', 5) for x in np.linspace(-W / 2 + .25, W / 2 - .25, 5) for y in (y0 + .05, y1)]; [b.tube([(-W / 2 + .1, y, z), (W / 2 - .1, y, z)], .035, 'bambu', 6) for y in (y0 + .05, (y0 + y1) / 2, y1)]; n = 44; [b.box((-W / 2 + .15 + (k + .5) * (W - .3) / n, (y0 + y1) / 2, z + .045), ((W - .3) / n * .86, y1 - y0, .016), 'bambu', grain=1) for k in range(n)]
    for k, x in enumerate((-1.9, -.65, .6, 1.85)): ybox(b, x - .4, x + .4, y0 + .08, y1 - .08, z + .053, z + .066, 'punos'); (k != 2) and b.tube([(x - .32, y1 - .22, z + .16), (x + .32, y1 - .22, z + .16)], .095, 'jblanket', 9)
    s.put(b, 'bench', 'panel', 'wood', [box(0, (y0 + y1) / 2, z / 2 + .03, W / 2 - .1, (y1 - y0) / 2, z / 2 + .03)], hp=45, inner=True)
    b = MB(); [pole(b, (x, -.95, 0), (x, -.95, .95), .025, 'bambu', 5) for x in (1.5, 2.5)]; pole(b, (1.4, -.95, .92), (2.6, -.95, .92), .025, 'bambu', 5); [mess(b, x, -1.25 + .1 * k, 0) for k, x in enumerate((-2.2, -1.9))]; s.put(b, 'rack', 'window', 'wood', [box(2, -.95, .5, .5, .04, .45)], ghost=True, inner=True, hp=10); crates(s, 'cr', [(-2.35, -.75, 0, 6, 1, .74), (-2.3, -.72, .52, -9, 2, .7)], inner=True); s.mark('door', 0, -D / 2 - 1.4, 0); return s
def mess(b, x, y, z, M=None): b.lathe([(0, 0), (.075, 0), (.08, .01), (.08, .1), (.085, .105), (.08, .12), (.06, .14), (0, .145)], 'olive', 10, M=(M or I4) @ T(x, y, z) @ T(s=1) @ Matrix.Diagonal((1.15, .72, 1, 1))); b.tube([(x - .09, y, z + .09), (x - .05, y, z + .2), (x + .05, y, z + .2), (x + .09, y, z + .09)], .004, 'iron', 3, caps=False, M=M)
# ------------------------------------------------------------------ bunker of coconut logs
def bunkkeri():
    """Low bunker of coconut logs with earth over it: a long slit to the front, one in each side, the way in at the back round a corner of sandbags."""
    s = Set('bunkkeri'); s.sky = .9; IX, IY, F, H = 2.35, 1.65, .12, 2.12; r = .15; A0, A1 = F + 1.33, F + 1.80; b = MB(); bx = []; q = random.Random(3); TOP = F + H
    def logs(M, x0, x1, zz, k): n = max(1, round((zz[1] - zz[0]) / .27)); d = (zz[1] - zz[0]) / n; [b.tube([(x0 - q.uniform(0, .05), q.uniform(-.015, .015), zz[0] + (i + .5) * d), ((x0 + x1) / 2, q.uniform(-.015, .015), zz[0] + (i + .5) * d + .01), (x1 + q.uniform(0, .05), q.uniform(-.015, .015), zz[0] + (i + .5) * d)], [d * .56 * q.uniform(.95, 1.05)] * 3, 'palmu', 9, M=M, endmat='cutwood') for i in range(n)]; bx.append(mbox(M, ((x0 + x1) / 2, 0, (zz[0] + zz[1]) / 2), ((x1 - x0) / 2, r, (zz[1] - zz[0]) / 2)))
    fr, ba = T(0, -IY - r, 0), T(0, IY + r, 0); logs(fr, -IX - .3, IX + .3, (F - .05, A0), 0); logs(fr, -IX - .3, IX + .3, (A1, TOP), 1); logs(fr, -IX - .3, -1.55, (A0, A1), 2); logs(fr, 1.55, IX + .3, (A0, A1), 3)
    for sx in (-1, 1): w = T(sx * (IX + r), 0, 0, rz=90); logs(w, -IY - .02, IY + .02, (F - .05, A0), 4); logs(w, -IY - .02, IY + .02, (A1, TOP), 5); logs(w, -IY - .02, -.75, (A0, A1), 6); logs(w, .75, IY + .02, (A0, A1), 7)
    DX0, DX1 = .9, 2.1; logs(ba, -IX - .3, DX0, (F - .05, TOP), 8); logs(ba, DX1, IX + .3, (F - .05, TOP), 9)
    for x, y in ((-IX + .1, -IY + .1), (IX - .1, -IY + .1), (-IX + .1, IY - .1), (DX0 - .02, IY - .06), (DX1 + .1, IY - .1), (-1.5, -IY + .08), (1.5, -IY + .08), (0, -IY + .04)): b.tube([(x, y, F), (x, y, TOP)], .085 if x else .06, 'palmu', 8)
    n = 19; [b.tube([(-IX - .45 + (k + .5) * (2 * IX + .9) / n, -IY - .62, TOP + .13 + q.uniform(-.01, .01)), (-IX - .45 + (k + .5) * (2 * IX + .9) / n, IY + .5, TOP + .13)], .150, 'palmu', 8, endmat='cutwood') for k in range(n)]; bx.append(box(0, -.06, TOP + .22, IX + .5, IY + .56, .22)); [b.tube([(-IX - .1, y, TOP - .06), (IX + .1, y, TOP - .06)], .09, 'palmu', 8) for y in (-.05,)]; s.put(b, 'body', 'fixed', 'log', bx)
    # earth banked up against it and over the roof
    X, Y = IX + .34, IY + .34; Zr = TOP + .3; e = MB(); per = []; m = 15; ny = 11
    for k in range(m): per.append((-X + 2 * X * k / m, -Y, 0))
    for k in range(ny): per.append((X, -Y + 2 * Y * k / ny, 1))
    for k in range(m): per.append((X - 2 * X * k / m, Y, 2))
    for k in range(ny): per.append((-X, Y - 2 * Y * k / ny, 3))
    N_ = len(per); inn, out_ = [], []
    for k, (x, y, sd) in enumerate(per):
        slit = (sd == 0 and abs(x) < 1.95) or (sd in (1, 3) and abs(y) < 1.1); h = A0 - .06 if slit else Zr - .1; d = 1.25 if sd == 0 else 1.5 if sd in (1, 3) else 1.9; a = math.atan2(y / Y, x / X); cx, cy = abs(x) / X, abs(y) / Y; nx_, ny_ = (0, -1) if sd == 0 else (1, 0) if sd == 1 else (0, 1) if sd == 2 else (-1, 0)
        if min(cx, cy) > .82: t = math.hypot(x, y); nx_, ny_ = (math.copysign(.72, x), math.copysign(.72, y))
        inn.append((x, y, h + .05 * nz(x * 1.7, y * 1.7))); d *= 1 + .25 * nz(x * .9 + 4, y * .9); out_.append((x + nx_ * d * (1 if h > 1.6 else .85), y + ny_ * d * (1 if h > 1.6 else .85), -.25))
    PR = [(0, 1.0), (.14, .97), (.32, .82), (.52, .58), (.72, .34), (.88, .13), (1.06, -.04)]; run = 0; tq = random.Random(17)
    for k in range(N_):
        k2 = (k + 1) % N_; (x, y, sd), (x2, y2, _) = per[k], per[k2]
        if sd == 2 and x > DX0 - .32 and x2 < DX1 + .32: continue
        P = lambda c, t, z: (inn[c][0] + (out_[c][0] - inn[c][0]) * t, inn[c][1] + (out_[c][1] - inn[c][1]) * t, out_[c][2] + (inn[c][2] - out_[c][2]) * z + (.13 * nz(inn[c][0] * 1.1 + t * 2.2, inn[c][1] * 1.1 + t) + .05 * nz(inn[c][0] * 3 + t * 5, inn[c][1] * 3)) * (1 if 0 < t < 1 else 0)); w_ = math.dist(per[k][:2], per[k2][:2]); s0, run = run, run + w_
        for (t0, z0), (t1, z1) in zip(PR, PR[1:]): v = [P(k, t0, z0), P(k, t1, z1), P(k2, t1, z1), P(k2, t0, z0)]; e.add(v, [(0, 1, 2, 3)], [[(s0, t0 * 2.6), (s0, t1 * 2.6), (run, t1 * 2.6), (run, t0 * 2.6)]], 'earth' if t0 < .1 else 'ruoho', True)
    for x0 in (DX0 - .34, DX1 + .34):  # logs that hold the earth back beside the way in
        sg = 1 if x0 > 1.5 else -1; [e.tube([(x0, Y - .1, z), (x0 + sg * .05, Y + 1.75 - z * .62, z)], .13, 'palmu', 8, endmat='cutwood') for z in np.arange(.1, 2.2, .25)]
    grid(e, -X - .06, X + .06, -Y - .22, Y + .12, lambda x, y: Zr + .16 + .05 * nz(x * 1.3, y * 1.3) - .2 * max(0, max(abs(x) / X, abs(y + .05) / Y) - .8) / .2, 'ruoho', 12, 9, skirt=TOP + .16); Q = []
    for a, c, sd in ((-X, X, 0), (-X, DX0 - .3, 2), (DX1 + .3, X, 2)): L = c - a; sg = -1 if sd == 0 else 1; h = A0 if sd == 0 else Zr; d = 1.2 if sd == 0 else 1.9; g = math.degrees(math.atan2(h, d)); Q.append(mbox(T((a + c) / 2, sg * (Y + d / 2), h / 2) @ T(rx=-sg * g), (0, 0, -.22), (L / 2, math.hypot(h, d) / 2, .2)))
    for sx in (-1, 1): g = math.degrees(math.atan2(A0, 1.3)); Q.append(mbox(T(sx * (X + .65), 0, A0 / 2) @ T(ry=sx * g), (0, 0, -.22), (math.hypot(A0, 1.3) / 2, Y, .2)))
    [Q.append(box(x, Y + .75, .6, .12, .75, .6)) for x in (DX0 - .34, DX1 + .34)]; s.put(e, 'earth', 'fixed', 'dirt', Q + [box(0, -.05, Zr + .04, X, Y, .1)]); g = MB(); grid(g, -IX - .1, IX + .1, -IY - .1, IY + 1.9, lambda x, y: F + .02 * nz(x * 2, y * 2), 'maalattia', 9, 9); s.put(g, 'floor', 'fixed', 'dirt', [box(0, .9, F - .2, IX, IY + .9, .2)])
    bagwall(s, 'blast', [(.3, Y + 3.1), (2.7, Y + 3.1)], 6, 71); bagwall(s, 'lip', [(-1.5, -IY - .62), (1.5, -IY - .62)], 1, 72, z0=A0 - .16); uscrates(s, 'cr', [(-1.75, 1.2, F, 0, 3, .8), (-1.75, 1.2, F + .4, 8, 2, .74)], inner=True); b = MB(); [b.box((-.6 + .34 * k, 1.42, F + .1), (.3, .18, .19), 'olive', ch=.01) for k in range(3)]; q = random.Random(8); [b.tube([(q.uniform(-1.3, 1.3), q.uniform(-1.4, -.8), F + .02), (q.uniform(-1.3, 1.3), q.uniform(-1.4, -.8), F + .02)], .006, 'brass', 5) for _ in range(0)]; s.put(b, 'ammo', 'panel', 'metal', [box(-.26, 1.42, F + .1, .5, .1, .1)], inner=True, hp=30); s.mark('door', 1.5, Y + 4, 0); return s
# ------------------------------------------------------------------ ways across the river
def silta_a():
    """Fallen giant of the forest: one walks across on its trunk."""
    s = Set('silta_a'); L = 21.0; b = MB(); q = random.Random(12); R_ = lambda t: 1.0 - .24 * t; TOPZ = lambda t: .24 + .10 * math.sin(t * 5 + 1) - .30 * max(0, (abs(t - .5) - .46) / .04) ** 2; nseg = 30; m = 16; rings = []
    for i in range(nseg + 1):
        t = i / nseg; r = R_(t); zc = TOPZ(t) - r * .72; x = -L / 2 + L * t; yo = .28 * math.sin(t * 3.1 + .5); ring = []
        for k in range(m): a = 2 * math.pi * k / m; rr = r * (1 + .07 * nz(math.cos(a) * 2 + t * 6, math.sin(a) * 2 + 7) + .05 * math.sin(a * 5 + t * 2)); z = min(rr * math.sin(a), r * .72 + .02 * nz(t * 40, a)); ring.append((x, yo + rr * math.cos(a) * 1.04, zc + z))
        rings.append(ring)
    v = [p for g in rings for p in g]; f = [(i * m + k, (i + 1) * m + k, (i + 1) * m + (k + 1) % m, i * m + (k + 1) % m) for i in range(nseg) for k in range(m)]; f = [g[::-1] for g in f]; arc = lambda n_: (n_ % m) / m * 5.4
    U = [[(v[g[0]][0] * 1.0, arc(h % m) if False else (h % m) / m * 5.6), (v[g[1]][0], ((h % m) + 1) / m * 5.6), (v[g[2]][0], ((h % m) + 1) / m * 5.6), (v[g[3]][0], (h % m) / m * 5.6)] for h, g in enumerate(f)]; U = []
    for h, g in enumerate(f): k = h % m; w = {k: k / m * 5.6, (k + 1) % m: (k + 1) / m * 5.6}; U.append([(w[j % m], v[j][0]) for j in g])
    b.add(v, f, U, 'kaarna', True); [b.add(rings[e], [tuple(range(m)) if e else tuple(range(m))[::-1]], [[(p[1] * 1.2, p[2] * 1.2) for p in (rings[e] if e else rings[e][::-1])]], 'cutwood', False) for e in (0, -1)]
    for e, sg in ((0, -1), (-1, 1)):  # long splinters where it broke
        for k in range(12): p = V(rings[e][q.randrange(m)]) * 1; c = V((rings[e][0][0], (rings[e][0][1] + rings[e][m // 2][1]) / 2, TOPZ(0 if e == 0 else 1) - .6)); p = c + (p - c) * q.uniform(.4, .9); p.z = min(p.z, c.z + .3); b.tube([p[:], (p.x + sg * q.uniform(.2, .7), p.y + q.uniform(-.06, .06), p.z + q.uniform(-.05, .08))], [q.uniform(.04, .09), .008], 'splinter', 4)
    for t, sd, l, up in ((.16, 1, 1.5, .5), (.38, -1, 1.1, .3), (.63, 1, 2.2, .75), (.78, -1, 2.9, 1.0), (.9, 1, 2.4, 1.3)):  # stumps of branches
        r = R_(t); x = -L / 2 + L * t; yo = .28 * math.sin(t * 3.1 + .5); a = (x, yo + sd * r * .7, TOPZ(t) - r * .55); e = (x + l * .45, yo + sd * (r * .8 + l), TOPZ(t) - r * .3 + up); c = tuple((p + g) / 2 + d for p, g, d in zip(a, e, (0, 0, .14))); n_ = V(e) - V(c); n_.normalize(); b.tube([a, c, e, V(e) + n_ * .05, V(e) + n_ * .22], [r * .32, r * .22, r * .15, r * .11, r * .015], 'kaarna', 8, caps=False)
    for k in range(26):  # moss and shelf mushrooms
        t = q.uniform(.03, .97); r = R_(t); sd = q.choice((-1, 1)); a = q.uniform(-.1, .75); x = -L / 2 + L * t; yo = .28 * math.sin(t * 3.1 + .5); zc = TOPZ(t) - r * .72; M = T(x, yo + sd * r * 1.05 * math.cos(a), zc + r * math.sin(a)) @ T(rz=0 if sd > 0 else 180) @ T(rx=-90 + math.degrees(a))
        if k < 9: b.lathe([(0, .0), (.14, .0), (.15, .03), (0, .06)], 'fungus', 10, M=T(x, yo + sd * r * 1.02 * math.cos(a), zc + r * math.sin(a)))
    bx = []; n = 8
    for i in range(n): t = (i + .5) / n; r = R_(t); yo = .28 * math.sin(t * 3.1 + .5); bx.append(box(-L / 2 + L * t, yo, TOPZ(t) - .7, L / n / 2 + .03, r * .72, .7))
    s.put(b, 'trunk', 'fixed', 'log', bx); s.mark('ends', -L / 2 - .6, 0, 0); s.mark('ends', L / 2 + .6, 0, 0); return s
def silta_b():
    """Footbridge on palm trunks: a deck of split logs and a rail of bamboo."""
    s = Set('silta_b'); L, W, Z = 17.4, 1.9, .14; b = MB(); q = random.Random(4); n = 66
    for k in range(n): x = -L / 2 + (k + .5) * L / n; gap = k in (19, 44); w = W + q.uniform(-.1, .14); (not gap) and b.tube([(x, -w / 2, Z - .085 + q.uniform(-.008, .008)), (x, w / 2, Z - .085)], L / n * .52, 'palmu' if q.random() < .45 else 'bambu' if False else 'driftw', 6, endmat='cutwood')
    [b.tube([(-L / 2 - .2, y, Z - .3), (0, y, Z - .32), (L / 2 + .2, y, Z - .3)], .14, 'palmu', 9, endmat='cutwood') for y in (-.66, .66)]
    for x in (-5.4, 0, 5.4):
        for sy in (-1, 1): b.tube([(x + q.uniform(-.05, .05), sy * 1.18, -4.2), (x, sy * .86, Z - .42)], [.15, .13], 'palmu', 9, endmat='cutwood')
        b.tube([(x, -1.25, Z - .52), (x, 1.25, Z - .52)], .12, 'palmu', 8, endmat='cutwood'); strut(b, (x + .16, -1.12, -2.6), (x + .16, 1.0, Z - .8), .09, .09, 'driftw'); strut(b, (x - .16, 1.12, -2.6), (x - .16, -1.0, Z - .8), .09, .09, 'driftw'); [b.tube([(x + math.cos(a) * .19, sy * .9 + math.sin(a) * .19, Z - .5 + .02 * math.sin(3 * a)) for a in np.linspace(0, 6.283, 9)], .02, 'burlap', 4, caps=False) for sy in (-1, 1)]
    s.put(b, 'deck', 'fixed', 'log', [box(0, 0, Z - .16, L / 2, W / 2, .15)] + [box(x, sy * 1.0, -2, .13, .13, 1.7) for x in (-5.4, 0, 5.4) for sy in (-1, 1)])
    for i, (x0, x1) in enumerate(((-7.2, -3.6), (-3.6, 0), (0, 3.6), (3.6, 7.2))): b = MB(); y = W / 2 + .04; [b.tube([(x, y, Z - .4), (x, y + .03, Z + .98)], .035, 'bambu', 6) for x in ((x0, x1) if i == 3 else (x0,))]; b.tube([(x0 - .1, y + .03, Z + .92), ((x0 + x1) / 2, y + .05, Z + .9), (x1 + .1, y + .03, Z + .92)], .03, 'bambu', 6); b.tube([(x0, y + .02, Z + .48), (x1, y + .02, Z + .5)], .024, 'bambu', 5); s.put(b, f'rail{i}', 'panel', 'wood', [box((x0 + x1) / 2, y + .02, Z + .7, (x1 - x0) / 2, .03, .26)], hp=12)
    s.mark('ends', -L / 2 - .5, 0, 0); s.mark('ends', L / 2 + .5, 0, 0); return s
def lava():
    """Lookout in a tree: four trunks, a floor of bamboo five metres up, a roof of leaves and a ladder. The giant tree stands in the notch at the back."""
    s = Set('lava'); s.sky = .96; W, D, F = 3.0, 2.7, 5.1; R_ = 2.42; b = MB(); q = random.Random(6)
    for sx in (-1, 1):
        for sy in (-1, 1): b.tube([(sx * (W / 2 + .28), sy * (D / 2 + .22), -.3), (sx * W / 2, sy * D / 2, F - .1)], [.13, .105], 'palmu', 9)
    for sy in (-1, 1): strut(b, (-W / 2 - .15, sy * (D / 2 + .14), 1.7), (W / 2 + .02, sy * (D / 2 + .04), F - .5), .07, .07, 'driftw')
    for sx in (-1, 1): strut(b, (sx * (W / 2 + .15), -D / 2 - .1, F - .6), (sx * (W / 2 + .2), D / 2 + .15, 2.0), .07, .07, 'driftw')
    [b.tube([(-W / 2 - .35, y, F - .12), (W / 2 + .35, y, F - .12)], .085, 'palmu', 8, endmat='cutwood') for y in (-D / 2, 0, D / 2)]; n = 28; [b.box((-W / 2 - .1 + (k + .5) * (W + .2) / n, 0, F - .02 + q.uniform(-.004, .004)), ((W + .2) / n * .9, D + .3, .035), 'bambu', grain=1) for k in range(n)]; [b.tube([(sx * W / 2 + math.cos(a) * .15, sy * D / 2 + math.sin(a) * .15, F - .14 + .02 * math.sin(3 * a)) for a in np.linspace(0, 6.283, 9)], .02, 'burlap', 4, caps=False) for sx in (-1, 1) for sy in (-1, 1)]
    s.put(b, 'frame', 'fixed', 'log', [box(0, 0, F - .1, W / 2 + .1, D / 2 + .15, .1)] + [box(sx * (W / 2 + .14), sy * (D / 2 + .11), F / 2 - .1, .12, .12, F / 2) for sx in (-1, 1) for sy in (-1, 1)])
    posts(s, 'po', [(sx * (W / 2 - .02), sy * (D / 2 - .02)) for sx in (-1, 1) for sy in (-1, 1)], F, F + 2.1, .05, 'bambu', 40); M = T(0, -D / 2 - .4, F + 2.0) @ T(rx=9); thatch(s, 'r', M, [(-W / 2 - .45, 0), (W / 2 + .45, 0), (W / 2 + .45, D + .75), (-W / 2 - .45, D + .75)], 2, 1, .11, 81, long=(.12, .34))
    for i, (p, e) in enumerate((((-W / 2, -D / 2), (W / 2, -D / 2)), ((-W / 2, D / 2), (-W / 2, -D / 2)), ((W / 2, -D / 2), (W / 2, .15)))):
        M = T(*p, F, rz=math.degrees(math.atan2(e[1] - p[1], e[0] - p[0]))); l = math.dist(p, e); wpanel(s, f'g{i}', M, .04, l - .04, .04, .92, (), 'punos', 'punos', seed=90 + i, hp=20)
    x, y = W / 2 + .14, .82; b = MB(); [b.tube([(x + .03, y + sg * .24, 0), (x + .03, y + sg * .24, F + .95)], .032, 'bambu', 6) for sg in (-1, 1)]; k = round((F + .5) / .3); [b.tube([(x + .03, y - .3, (g + .6) * .3), (x + .03, y + .3, (g + .6) * .3)], .02, 'bambu', 5) for g in range(k)]; s.put(b, 'ladder', 'fixed', 'wood', [box(x + .03, y, (F + .3) / 2, .02, .24, (F + .3) / 2)], ghost=True); crates(s, 'cr', [(-1.05, .95, F, 0, 0, .6)]); s.mark('door', W / 2 + 1.4, .8, 0); return s
MAKERS = [teltta_us, teltta_jp, bunkkeri, silta_a, silta_b, lava]
if __name__ == '__main__': main('leiri', MAKERS)
