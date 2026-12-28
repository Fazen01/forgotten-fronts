"""The village in the lake: houses of bamboo and teak on posts, plank walks, the long teak bridge, boats, looms, baskets, floating beds. Height 0 is the water; the bed lies about 0.85 m lower.
Run: FF_SUMMER=1 tools/blender/build.sh burmakyla.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from burmaluostari import *
DK, DEEP, F0 = 'kansi', -1.7, 1.7
def pboards(b, x0, x1, y0, y1, z, along_='x', mat=DK, th=.07, M=None, under=True):
    """Floor of boards. along_: which way the boards lie."""
    uv = lambda p: (p[0], p[1]) if along_ == 'x' else (p[1], p[0]); P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; quad(b, [(*p, z) for p in P], mat, M, [uv(p) for p in P], 1.4)
    if under: quad(b, [(*p, z - th) for p in P[::-1]], mat, M, [uv(p) for p in P[::-1]], 1.4)
    for i in range(4): p, q = P[i], P[(i + 1) % 4]; l = math.dist(p, q); quad(b, [(*p, z - th), (*q, z - th), (*q, z), (*p, z)], GWD, M, [(0, 0), (l, 0), (l, th), (0, th)], 3)
def stilts(s, id, XY, z1, r=.10, z0=DEEP, mat=GWD, seed=0, kind='fixed', hp=None):
    b = MB(); B = []; q = random.Random(seed)
    for x, y in XY: dx, dy = q.uniform(-.05, .05), q.uniform(-.05, .05); b.tube([(x + dx, y + dy, z0), (x + dx * .4, y + dy * .4, 0), (x, y, z1)], [r * 1.1, r, r * .92], mat, 7); B.append(box(x, y, (z0 + z1) / 2, r, r, (z1 - z0) / 2))
    s.put(b, id, kind, 'wood', B, hp=hp)
def thatch(s, id, X, D, z, rise, ov=.75, ovx=.55, n=4, mat='olkih', cy=0, th=.22, hp=70, cx=0):
    """Straw roof with a ridge along x; X, D = half length, half depth of the house; z = top of the walls. Ragged lower edge, bamboo below."""
    L = math.hypot(D, rise); t = rise / D; ze = z - ov * t; run = D + ov; sl = math.hypot(run, run * t); q = random.Random(int(X * 10 + D))
    for sg in (-1, 1):
        M = T(cx, cy, 0, rz=0 if sg < 0 else 180)
        for i in range(n):
            a, e = -X - ovx + 2 * (X + ovx) * i / n, -X - ovx + 2 * (X + ovx) * (i + 1) / n; b = MB(); f = lambda y: ze + (y + run) * t; sag = lambda x, y: -.05 * math.sin((x * 1.3 + y) * 1.1) - .03; m = 3; k = 3; P = [(a + (e - a) * u / k, -run + run * w / m) for w in range(m + 1) for u in range(k + 1)]; F = [(w * (k + 1) + u, w * (k + 1) + u + 1, (w + 1) * (k + 1) + u + 1, (w + 1) * (k + 1) + u) for w in range(m) for u in range(k)]; v = [(x, y, f(y) + th + (sag(x, y) if 0 < j // (k + 1) < m else 0)) for j, (x, y) in enumerate(P)]; b.add(v, F, [[(P[c][0], (P[c][1] + run) / run * sl) for c in g] for g in F], mat, True, M)
            lo = [(x, y, f(y)) for x, y in P]; b.add(lo, [g[::-1] for g in F], [[(P[c][0], (P[c][1] + run) / run * sl) for c in g[::-1]] for g in F], BD, True, M); c = 7
            for w in range(c):  # ragged edge of straw
                x0, x1 = a + (e - a) * w / c, a + (e - a) * (w + 1) / c; dz = q.uniform(.06, .20); g = [(x0, -run - .01, ze + th), (x1, -run - .01, ze + th), (x0 + (x1 - x0) * q.uniform(.55, .8), -run - .05, ze - dz), (x0 + (x1 - x0) * q.uniform(.1, .4), -run - .05, ze - dz * q.uniform(.6, 1))]; uv = [(x0, 0), (x1, 0), (x1 - .05, .4), (x0 + .05, .4)]; b.add(g, [(3, 2, 1, 0)], [uv[::-1]], mat, False, M); b.add([(x, y + .03, z_) for x, y, z_ in g], [(0, 1, 2, 3)], [uv], mat, False, M)
            for j, x in ((0, a), (1, e)):
                if (i == 0 and j == 0) or (i == n - 1 and j == 1): g = [(x, -run, ze), (x, 0, f(0)), (x, 0, f(0) + th), (x, -run, ze + th)]; quad(b, g[::-1] if j == 0 else g[::1], mat, M, None, 1.2) if False else b.add(g, [(0, 1, 2, 3) if j == 1 else (3, 2, 1, 0)], [[(0, 0), (sl, 0), (sl, th), (0, th)] if j == 1 else [(0, th), (sl, th), (sl, 0), (0, 0)]], mat, False, M)
            for x in (a + (e - a) * .25, a + (e - a) * .75): b.tube([(x, -run + .1, ze - .05 + .1 * t), (x, 0, f(0) - .05)], .035, BP, 5, caps=False, M=M)
            BX = [mbox(M @ T((a + e) / 2, -run / 2, f(-run / 2) + th / 2, rx=math.degrees(math.atan(t))), (0, 0, 0), ((e - a) / 2, sl / 2, th / 2))]; s.put(b, f'{id}{"ab"[sg > 0]}{i}', 'roof', 'wood', BX, hp=hp)
    b = MB(); b.tube([(cx - X - ovx - .1, cy, z + rise + th - .02), (cx, cy, z + rise + th - .05), (cx + X + ovx + .1, cy, z + rise + th - .02)], .13, mat, 7)
    for i in range(round((X + ovx) * 1.4)): x = cx - X - ovx + .3 + i / 1.4 * (2 * (X + ovx) - .6) / (2 * (X + ovx) - .6) * 1.0; [b.tube([(x, cy - sg * .30, z + rise + th + .16), (x + .05, cy + sg * .42, z + rise + th - .30)], .022, BP, 5) for sg in (-1, 1)] if x < cx + X + ovx - .2 else None
    s.put(b, id + 'k', 'roof', 'wood', [box(cx, cy, z + rise + th - .02, X + ovx, .14, .14)], hp=60)
def gablem(s, id, X, D, z, rise, mat=BW, cx=0, cy=0):
    """Woven triangle under the ends of the roof."""
    for i, sg in enumerate((-1, 1)): b = MB(); x = cx + sg * X; P = [(x, cy - D, z), (x, cy + D, z), (x, cy, z + rise)]; uv = [(-D, 0), (D, 0), (0, rise)]; b.add(P, [(0, 1, 2) if sg > 0 else (2, 1, 0)], [uv if sg > 0 else uv[::-1]], mat, False); b.add([(x - sg * .06, y, q) for _, y, q in P], [(2, 1, 0) if sg > 0 else (0, 1, 2)], [uv[::-1] if sg > 0 else uv], mat, False); [strut(b, (x + sg * .03, cy + k * D, z), (x + sg * .03, cy, z + rise), .05, .07, BP) for k in (-1, 1)]; b.tube([(x + sg * .03, cy - D, z + .03), (x + sg * .03, cy + D, z + .03)], .04, BP, 5); s.put(b, f'{id}{i}', 'wall', 'wood', [box(x, cy, z + rise * .3, .05, D * .66, rise * .3)], hp=45)
def frame_w(s, id, o, XY, z0, z1, r=.075): b = MB(); B = []; [b.tube(rise_(x, y, z0, z1), r, GWD, 7) or B.append(box(x, y, (z0 + z1) / 2, r, r, (z1 - z0) / 2)) for x, y in XY]; s.put(b, id, 'beam', 'wood', B, hp=300)
def bwalls(s, o, z0, z1, wins, doors, seed, out=BW, inn=BW, key=0, flaps=True):
    """Woven walls with propped shutters and door frames."""
    wood(o, key, z0, z1, wins, doors, seed, out, inn, hp=48)
    for d, L in wins.items(): [flap(s, f'v{key}{d}{i}', o.F[d], o.u(d, q[0]), *q[1:4], .08, out) for i, q in enumerate(L)]
    for d, L in doors.items():
        for i, q in enumerate(L): b = MB(); M = o.F[d]; u = o.u(d, q[0]); [ybox(b, u + sg * (q[1] / 2 + .03) - .045, u + sg * (q[1] / 2 + .03) + .045, -.07, .07, z0, z0 + q[2] + .06, GWD, M, ch=0, grain=2) for sg in (-1, 1)]; ybox(b, u - q[1] / 2 - .12, u + q[1] / 2 + .12, -.07, .07, z0 + q[2], z0 + q[2] + .09, GWD, M, ch=0, grain=0); s.put(b, f'f{key}{d}{i}', 'window', 'wood', [mbox(M, (u, 0, z0 + q[2] + .05), (q[1] / 2, .06, .04))], ghost=True, hp=20)
def hearth(s, id, x, y, F):
    b = MB(); ybox(b, x - .55, x + .55, y - .45, y + .45, F, F + .14, GWD, ch=.01); quad(b, [(x - .47, y - .37, F + .145), (x + .47, y - .37, F + .145), (x + .47, y + .37, F + .145), (x - .47, y + .37, F + .145)], 'ash_' if False else 'husk'); [b.lathe([(.06, F + .14), (.05, F + .26), (0, F + .27)], 'terrab', 6, T(x - .2 + .17 * math.cos(a), y + .17 * math.sin(a), 0)) for a in (.5, 2.6, 4.7)]; b.lathe([(0, F + .26), (.13, F + .27), (.20, F + .36), (.17, F + .46), (.19, F + .48), (.15, F + .48), (.13, F + .40), (0, F + .40)], 'black_b', 11, T(x - .2, y, 0)); [b.tube([(x + .25, y - .2 + .13 * i, F + .18), (x - .12, y - .05 + .04 * i, F + .19)], .025, 'char', 5) for i in range(3)]; s.put(b, id, 'panel', 'wood', [box(x, y, F + .16, .55, .45, .16)], inner=True, hp=40)
def baskets(s, id, L, F): b = MB(); B = []; [kori(b, x, y, F, r, h, k, None, .06) or B.append(box(x, y, F + h / 2, r * .9, r * .9, h / 2)) for x, y, r, h, k in L]; s.put(b, id, 'panel', 'wood', B, inner=True, hp=10)
def talo_a():
    """House of a fisherman, 8 x 5.4 m, with a veranda towards the south."""
    s = Set('b_talo_a', ground=False); HX, HY, F, H = 4.0, 2.7, F0, 2.35; s.sky = lambda p: .82 if abs(p[0]) < HX and abs(p[1]) < HY and p[2] > F - .1 else .6; stilts(s, 'po', [(x, y) for x in (-3.9, -1.3, 1.3, 3.9) for y in (-4.5, -2.6, 0, 2.6)], F - .08, seed=1); b = MB(); [ybox(b, -4.2, 4.2, y - .06, y + .06, F - .22, F - .07, GWD, ch=0, grain=0) for y in (-4.5, -2.6, 0, 2.6)]; pboards(b, -4.25, 4.25, -4.75, -2.66, F, 'x'); pboards(b, -4.25, 4.25, -2.66, 2.85, F, 'y', TF); s.put(b, 'fl', 'fixed', 'wood', [box(0, -.95, F - .05, 4.25, 3.8, .05)])
    o = Shell(s, 2 * HX, 2 * HY, .08, 2.0); bwalls(s, o, F, F + H, {'s': [(-2.7, 1.2, F + .8, F + 1.75), (2.6, 1.3, F + .8, F + 1.75)], 'n': [(-2.2, 1.3, F + .8, F + 1.75), (2.4, 1.2, F + .8, F + 1.75)], 'e': [(.3, 1.2, F + .8, F + 1.75)]}, {'s': [(0, 1.15, 2.0)], 'o': [(-.9, 1.05, 2.0)]}, 21); frame_w(s, 'fr', o, [(x, y) for x in (-3.95, -1.35, 1.35, 3.95) for y in (-2.65, 2.65)] + [(x, -4.5) for x in (-3.95, -1.35, 1.35, 3.95)], F, F + H - .02)
    wall(s, 'iw', T(1.35, -HY + .08, 0, rz=90), 2 * HY - .16, F, F + 2.1, (), [(3.7, 1.05, 1.95)], BD, BD, .06, 2.0, 1, None, (0, 0), None, 5, 40, 'log', {}, False, panel, 'wood'); thatch(s, 'r', HX, HY, F + H, 2.25, .75, .6); b = MB(); BX = []
    for i in range(3): a, e = -4.6 + 9.2 * i / 3, -4.6 + 9.2 * (i + 1) / 3; quad(b, [(a, -5.2, F + 1.98), (e, -5.2, F + 1.98), (e, -3.2, F + 2.42), (a, -3.2, F + 2.42)], 'olkih', None, None, 1.2); quad(b, [(a, -3.2, F + 2.34), (e, -3.2, F + 2.34), (e, -5.2, F + 1.90), (a, -5.2, F + 1.90)], BD, None, None, 1.2)
    quad(b, [(-4.6, -5.2, F + 1.86), (4.6, -5.2, F + 1.86), (4.6, -5.2, F + 1.98), (-4.6, -5.2, F + 1.98)], 'olkih'); [quad(b, g, 'olkih') for g in ([(-4.6, -3.2, F + 2.34), (-4.6, -5.2, F + 1.9), (-4.6, -5.2, F + 1.98), (-4.6, -3.2, F + 2.42)], [(4.6, -5.2, F + 1.9), (4.6, -3.2, F + 2.34), (4.6, -3.2, F + 2.42), (4.6, -5.2, F + 1.98)])]; b.tube([(-4.4, -4.5, F + 2.06), (4.4, -4.5, F + 2.06)], .05, BP, 6); s.put(b, 'vr', 'roof', 'wood', [box(0, -4.2, F + 2.15, 4.6, 1.02, .08, .216)], hp=80); gablem(s, 'ga', HX, HY, F + H, 2.25)
    hearth(s, 'he', -2.7, 1.5, F); mat_(s, 'm0', 2.4, 1.3, F, 0); mat_(s, 'm1', 3.35, 1.3, F, 3); jars(s, 'ja', [(-3.5, 2.2, .24, .5, 'terrab'), (-3.0, 2.35, .19, .4, 'terrab'), (-1.7, 2.3, .22, .46, 'quarry')], F); baskets(s, 'ko', [(-3.4, -4.1, .30, .34, None), (3.3, -4.2, .28, .3, 'orangef'), (3.6, -3.5, .26, .3, None), (.6, 2.2, .3, .36, None)], F); lampion(s, -1.0, .2, F + 1.9, F + 2.9); railing_(s, 'ra', [(-4.15, -4.65), (-.9, -4.65)], F); railing_(s, 'rb', [(.9, -4.65), (4.15, -4.65)], F); return s
def railing_(s, id, P, z, h=.85, mat=BP):
    """Bamboo rail between two points."""
    b = MB(); (x0, y0), (x1, y1) = P; L = math.dist(*P); n = max(1, round(L / 1.6)); at = lambda t: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t); [b.tube([(*at(i / n), z - .15), (*at(i / n), z + h + .06)], .035, mat, 6) for i in range(n + 1)]; [b.tube([(*at(-.02), z + q), (*at(1.02), z + q + .01)], .028, mat, 6) for q in (h, h * .5)]; m = V((x1 - x0, y1 - y0, 0)); s.put(b, id, 'panel', 'wood', [mbox(T((x0 + x1) / 2, (y0 + y1) / 2, z + h / 2, rz=math.degrees(math.atan2(m.y, m.x))), (0, 0, 0), (L / 2, .035, h / 2))], hp=16)
def talo_b():
    """Small house, 5.4 x 4.6 m."""
    s = Set('b_talo_b', ground=False); HX, HY, F, H = 2.7, 2.3, F0, 2.2; s.sky = lambda p: .82 if abs(p[0]) < HX and abs(p[1]) < HY and p[2] > F - .1 else .6; stilts(s, 'po', [(x, y) for x in (-2.6, 0, 2.6) for y in (-3.5, -2.2, 0, 2.2)], F - .08, seed=4); b = MB(); [ybox(b, -2.9, 2.9, y - .06, y + .06, F - .22, F - .07, GWD, ch=0, grain=0) for y in (-3.5, -2.2, 0, 2.2)]; pboards(b, -2.95, 2.95, -3.75, -2.26, F, 'x'); pboards(b, -2.95, 2.95, -2.26, 2.45, F, 'y', TF); s.put(b, 'fl', 'fixed', 'wood', [box(0, -.65, F - .05, 2.95, 3.1, .05)]); o = Shell(s, 2 * HX, 2 * HY, .08, 1.9)
    bwalls(s, o, F, F + H, {'s': [(1.5, 1.1, F + .8, F + 1.7)], 'e': [(0, 1.1, F + .8, F + 1.7)], 'o': [(.4, 1.1, F + .8, F + 1.7)]}, {'s': [(-.9, 1.1, 1.95)], 'n': [(.9, 1.05, 1.95)]}, 33, BD, BW); frame_w(s, 'fr', o, [(x, y) for x in (-2.65, 0, 2.65) for y in (-2.25, 2.25)], F, F + H - .02); thatch(s, 'r', HX, HY, F + H, 2.05, .8, .5, 3); gablem(s, 'ga', HX, HY, F + H, 2.05, BD); hearth(s, 'he', 1.7, 1.4, F); mat_(s, 'm0', -1.9, .8, F, 0); jars(s, 'ja', [(2.3, .3, .2, .42, 'terrab'), (-.4, 1.9, .24, .5, 'terrab')], F); baskets(s, 'ko', [(2.4, -3.2, .3, .34, None), (1.7, -3.3, .24, .28, None)], F); lampion(s, 0, 0, F + 1.85, F + 2.7); return s
def loom(s, id, x, y, F, cloth_, rz=0):
    """Weaving loom with a red and golden cloth on it."""
    b = MB(); M = T(x, y, F, rz=rz); [ybox(b, sx * .8 - .05, sx * .8 + .05, sy * .95 - .05, sy * .95 + .05, 0, 1.75 if sy > 0 else 1.05, TK, M, ch=0, grain=2) for sx in (-1, 1) for sy in (-1, 1)]; [ybox(b, -.85, .85, y_ - .04, y_ + .04, z - .04, z + .04, TK, M, ch=0, grain=0) for y_, z in ((-.95, .95), (.95, 1.0), (.95, 1.70), (.2, 1.70), (-.95, .25))]; [ybox(b, sx * .8 - .04, sx * .8 + .04, -.95, .95, z - .04, z + .04, TK, M, ch=0, grain=1) for sx in (-1, 1) for z in (.25, 1.0)]; P = [(-.55, -.95, .99), (.55, -.95, .99), (.55, .95, 1.03), (-.55, .95, 1.03)]; quad(b, P, cloth_, M, None, 1); quad(b, [(p[0], p[1], p[2] - .01) for p in P[::-1]], cloth_, M, None, 1); [ybox(b, -.6, .6, y_ - .015, y_ + .015, 1.05, 1.55, BP, M, ch=0) for y_ in (.05, .2)]; ybox(b, -.65, .65, -1.55, -1.25, .42, .47, TK, M, ch=.01, grain=0); [ybox(b, sx * .5 - .03, sx * .5 + .03, -1.5, -1.3, 0, .42, TK, M, ch=0) for sx in (-1, 1)]; s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .55), (.85, 1.0, .55)), mbox(M, (0, -1.4, .24), (.65, .15, .24))], inner=True, hp=45)
def talo_c():
    """Weaving house, 9 x 5.6 m: open towards the south, looms inside, silk hung up to dry."""
    s = Set('b_talo_c', ground=False); HX, HY, F, H = 4.6, 2.8, F0, 2.5; s.sky = .74; stilts(s, 'po', [(x, y) for x in (-4.5, -1.5, 1.5, 4.5) for y in (-3.6, -.9, 2.7)], F - .08, seed=7); b = MB(); [ybox(b, -4.8, 4.8, y - .06, y + .06, F - .22, F - .07, GWD, ch=0, grain=0) for y in (-3.6, -.9, 2.7)]; pboards(b, -4.85, 4.85, -3.85, 2.95, F, 'x', TF); s.put(b, 'fl', 'fixed', 'wood', [box(0, -.45, F - .05, 4.85, 3.4, .05)]); o = Shell(s, 2 * HX, 2 * HY, .08, 2.1)
    bwalls(s, o, F, F + H, {'n': [(-3.0, 1.6, F + .8, F + 1.9), (3.0, 1.6, F + .8, F + 1.9)], 'e': [(.6, 1.2, F + .8, F + 1.9)]}, {'n': [(0, 1.2, 2.05)], 'o': [(0, 1.2, 2.05)]}, 44) if False else None; wood(o, 0, F, F + H, {'n': [(-3.0, 1.6, F + .8, F + 1.9), (3.0, 1.6, F + .8, F + 1.9)], 'e': [(.6, 1.2, F + .8, F + 1.9)]}, {'n': [(0, 1.2, 2.05)], 'o': [(0, 1.2, 2.05)]}, 44, BW, BW, skip='s', hp=48); [flap(s, f'v{d}{i}', o.F[d], o.u(d, x), 1.6 if d == 'n' else 1.2, F + .8, F + 1.9, .08) for d, L in (('n', (-3.0, 3.0)), ('e', (.6,))) for i, x in enumerate(L)]; frame_w(s, 'fr', o, [(x, y) for x in (-4.55, -1.5, 1.5, 4.55) for y in (-2.75, 2.75)] + [(x, 0) for x in (-4.55, 4.55)], F, F + H - .02, .09); b = MB(); ybox(b, -4.7, 4.7, -2.82, -2.68, F + H - .18, F + H - .02, GWD, ch=0, grain=0); s.put(b, 'be', 'beam', 'wood', [box(0, -2.75, F + H - .1, 4.7, .07, .08)], hp=200); thatch(s, 'r', HX, HY, F + H, 2.3, .8, .55); gablem(s, 'ga', HX, HY, F + H, 2.3)
    loom(s, 'l0', -2.9, .6, F, 'silkr'); loom(s, 'l1', -.6, .8, F, 'silkg', 6); loom(s, 'l2', 2.6, .5, F, 'silkb', -5); baskets(s, 'ko', [(3.9, 2.2, .3, .34, None), (1.0, 2.3, .26, .3, None), (-4.0, 2.3, .28, .32, None)], F); silks(s, 'si', T(0, -3.45, 0), 4.2, F + 2.0, 5); return s
def silks(s, id, M, X, z, n, h=1.55, seed=0):
    """Long cloths of dyed silk on a pole."""
    b = MB(); q = random.Random(seed); b.tube([(-X, 0, z + .03), (X, 0, z + .03)], .035, BP, 6, M=M); [b.tube([(sg * X * .97, 0, z - 2.05), (sg * X * .97, 0, z + .12)], .04, BP, 6, M=M) for sg in (-1, 1)]; s.put(b, id + 'p', 'panel', 'wood', [mbox(M, (0, 0, z), (X, .04, .04)), *[mbox(M, (sg * X * .97, 0, z - 1), (.04, .04, 1.05)) for sg in (-1, 1)]], hp=14); w = 2 * X * .92 / n
    for i in range(n):
        b = MB(); x0 = -X * .92 + w * i + .06; ww = w * q.uniform(.62, .9); hh = h * q.uniform(.75, 1.05); m = 5; nx = 6; v = [(x0 + ww * a / nx, .05 * math.sin(a * 1.9 + i * 2) * c / m - .04, z + .06 - hh * c / m) for c in range(m + 1) for a in range(nx + 1)]; F_ = [(c * (nx + 1) + a, (c + 1) * (nx + 1) + a, (c + 1) * (nx + 1) + a + 1, c * (nx + 1) + a + 1) for c in range(m) for a in range(nx)]; mt = ('silkr', 'silkg', 'silkb', 'clothw', 'silkp')[(i + seed) % 5]; [b.add(v, [g[::o] for g in F_], [[(v[k][0], v[k][2]) for k in g[::o]] for g in F_], mt, True, M) for o in (1, -1)]; s.put(b, f'{id}{i}', 'window', 'canvas', [mbox(M, (x0 + ww / 2, -.02, z - hh / 2), (ww / 2, .03, hh / 2))], ghost=True, hp=5)
def b_silkit(): s = Set('b_silkit', ground=False); silks(s, 'a', I4, 2.3, 2.0, 4, 1.6, 2); return s
def talo_d():
    """Teak house of the headman, two floors, balcony on the lake, iron roof."""
    s = Set('b_talo_d', ground=False); HX, HY, F, H = 4.6, 3.3, F0, 2.6; U = F + H + .18; HU = 2.4; s.sky = lambda p: .84 if abs(p[0]) < HX and abs(p[1]) < HY and p[2] > F - .1 and p[2] < U + HU else .6; stilts(s, 'po', [(x, y) for x in (-4.5, -1.5, 1.5, 4.5) for y in (-5.2, -3.2, 0, 3.2)], F - .08, .14, mat=TK, seed=9); b = MB(); [ybox(b, -4.9, 4.9, y - .08, y + .08, F - .26, F - .07, TK, ch=0, grain=0) for y in (-5.2, -3.2, 0, 3.2)]; pboards(b, -4.95, 4.95, -5.45, -3.24, F, 'x'); pboards(b, -4.95, 4.95, -3.24, 3.5, F, 'x', TF); s.put(b, 'fl', 'fixed', 'wood', [box(0, -.97, F - .05, 4.95, 4.48, .05)]); o = Shell(s, 2 * HX, 2 * HY, .12, 2.3)
    WN = {'s': [(-3.0, 1.2, F + .8, F + 1.95), (3.0, 1.2, F + .8, F + 1.95)], 'n': [(-2.8, 1.2, F + .8, F + 1.95), (.4, 1.2, F + .8, F + 1.95)], 'e': [(1.6, 1.1, F + .8, F + 1.95), (-1.6, 1.1, F + .8, F + 1.95)], 'o': [(1.7, 1.1, F + .8, F + 1.95)]}; D = {'s': [(0, 1.5, 2.15)], 'n': [(3.2, 1.2, 2.1)], 'o': [(-1.4, 1.2, 2.1)]}; wood(o, 0, F, F + H + .04, WN, D, 51); [lattice(s, f'v0{d}{i}', o.F[d], o.u(d, q[0]), *q[1:4], .12, TC, 4) for d, L in WN.items() for i, q in enumerate(L)]; cdoor(s, 'ds', o.F['s'], o.u('s', 0), 1.5, 2.15, F, .12, top=False)
    hole = (-3.9, -.15, 1.75, 3.05); deck(s, 'uf', -HX + .1, HX - .1, -HY + .1, HY - .1, U, TF, 4, 3, 'beam', hole, TI, 240, .12); stairs(s, 'st', T(-3.75, 2.4, F, rz=-90), 1.15, U - F, 14, .262, 0, TK, hp=320); W1 = {'s': [(-2.9, 1.3, U + .75, U + 1.85), (2.9, 1.3, U + .75, U + 1.85)], 'n': [(-3.0, 1.2, U + .75, U + 1.85), (2.6, 1.3, U + .75, U + 1.85)], 'e': [(0, 1.4, U + .75, U + 1.85)], 'o': [(-1.0, 1.3, U + .75, U + 1.85)]}; D1 = {'s': [(0, 1.3, 2.05)]}; wood(o, 1, U - .14, U + HU, {d: [(q[0], q[1], q[2], q[3]) for q in L] for d, L in W1.items()}, {'s': [(0, 1.3, 2.19)]}, 57, BW, BW); [flap(s, f'v1{d}{i}', o.F[d], o.u(d, q[0]), *q[1:4], .12) for d, L in W1.items() for i, q in enumerate(L)]
    frame_w(s, 'fr', o, [(x, y) for x in (-4.62, -1.5, 1.5, 4.62) for y in (-3.32, 3.32)] + [(x, -5.2) for x in (-4.6, -1.5, 1.5, 4.6)], F, U + HU - .5, .11); b = MB(); ybox(b, -4.8, 4.8, -5.3, -5.1, U - .24, U - .08, TK, ch=0, grain=0); s.put(b, 'bb', 'beam', 'wood', [box(0, -5.2, U - .16, 4.8, .1, .08)], hp=360); b = MB(); pboards(b, -4.85, 4.85, -5.45, -3.32, U, 'x', DK); s.put(b, 'ba', 'beam', 'wood', [box(0, -4.38, U - .05, 4.85, 1.07, .05)], hp=420); [balustrade(s, f'bl{i}', M, a, e, U, .82) for i, (M, a, e) in enumerate(((T(0, -5.3, 0), -4.7, 0), (T(0, -5.3, 0), 0, 4.7), (T(-4.75, -4.35, 0, rz=-90), -.95, .95), (T(4.75, -4.35, 0, rz=90), -.95, .95)))]
    z = tier(s, 'r0', HX + .05, HY + .05, U + HU - .55, 1.75, 1.25, HX - 1.2, .95, ZN, up=.16, neck=.42, hp=110, n=8, under=TI, edge=TC, horn=.5); tier(s, 'r1', HX - 1.2, .95, z - .1, .8, .6, HX - 1.9, .05, ZN, up=.12, neck=0, hp=100, n=6, m=2, under=TI, edge=TC, horn=.42); roofridge(s, 'rr', HX - 1.9, z + .72); b = MB(); ybox(b, -4.75, 4.75, -5.3, -5.12, U + HU - .72, U + HU - .56, TK, ch=0, grain=0); quad(b, [(-4.95, -5.75, U + HU - .78), (4.95, -5.75, U + HU - .78), (4.95, -3.9, U + HU - .02), (-4.95, -3.9, U + HU - .02)], ZN, None, None, 1.4); quad(b, [(-4.95, -3.9, U + HU - .08), (4.95, -3.9, U + HU - .08), (4.95, -5.75, U + HU - .84), (-4.95, -5.75, U + HU - .84)], TI, None, None, 1.4); fringe(b, I4, -4.95, 4.95, U + HU - .77, .26, TC, -5.76, True, w=.42); s.put(b, 'vr', 'roof', 'wood', [box(0, -4.82, U + HU - .42, 4.95, 1.0, .06, .39)], hp=90)
    chest_(s, 'k0', 3.9, -2.4, F, 90); chest_(s, 'k1', 3.6, 2.7, U, 0); mat_(s, 'm0', 3.2, 1.0, U, 0); mat_(s, 'm1', 1.9, 1.1, U, 4); hearth(s, 'he', 2.8, 2.3, F); jars(s, 'ja', [(4.1, 1.2, .24, .5, 'terrab'), (1.6, 2.8, .2, .42, 'terrab')], F); lampion(s, 1.0, -.6, F + 2.0, F + H + .05); lampion(s, 1.0, -.6, U + 1.9, U + 2.9, 'lamp2'); return s
# ------------------------------------------------------------------ walks and bridge
TOPW = 1.6
def lankku(name, rail=0, L=4.0, seed=0):
    """4 m of plank walk on posts, 1.6 m above the water."""
    s = Set(name, ground=False); s.sky = .7; h = L / 2; b = MB(); pboards(b, -h, h, -.85, .85, TOPW, 'y'); [ybox(b, -h, h, y - .06, y + .06, TOPW - .20, TOPW - .06, GWD, ch=0, grain=0) for y in (-.6, .6)]; s.put(b, 'a', 'fixed', 'wood', [box(0, 0, TOPW - .05, h, .85, .05)]); stilts(s, 'po', [(x, y) for x in (-h + .35, h - 1.65) for y in (-.72, .72)], TOPW - .06, .08, seed=seed)
    if rail: railing_(s, 'ra', [(-h + .05, rail * .80), (h - .05, rail * .80)], TOPW)
    return s
def b_lankku_a(): return lankku('b_lankku_a', 0, seed=1)
def b_lankku_b(): return lankku('b_lankku_b', 1, seed=2)
def b_lankku_s(): return lankku('b_lankku_s', 0, 2.0, seed=3)
def b_tasku():
    """Platform of planks, 4 x 4 m."""
    s = Set('b_tasku', ground=False); s.sky = .7; b = MB(); pboards(b, -2, 2, -2, 2, TOPW, 'y'); [ybox(b, -2, 2, y - .06, y + .06, TOPW - .20, TOPW - .06, GWD, ch=0, grain=0) for y in (-1.7, 0, 1.7)]; s.put(b, 'a', 'fixed', 'wood', [box(0, 0, TOPW - .05, 2, 2, .05)]); stilts(s, 'po', [(x, y) for x in (-1.7, 1.7) for y in (-1.7, 0, 1.7)], TOPW - .06, .09, seed=5); return s
def b_vesiportaat():
    """Steps from the planks down to the bed of the lake, or to the shore; y = 0 at the top edge, they go down towards -y."""
    s = Set('b_vesiportaat', ground=False); s.sky = .7; b = MB(); n = 13; h = 2.45 / n; run = .27; B = []
    for i in range(n): z = TOPW - (i + 1) * h; y = -(i + .5) * run; b.box((0, y, z - .03), (1.5, run + .04, .06), DK, ch=.006, grain=0); B.append(box(0, y, z - .07, .75, run / 2 + .01, .07))
    a = math.degrees(math.atan2(2.45, n * run)); L = math.hypot(2.45, n * run); [b.box((sx * .76, -n * run / 2, TOPW - 1.22 - .12), (.07, L, .24), GWD, (a, 0, 0), ch=0, grain=1) for sx in (-1, 1)]; s.put(b, 'a', 'fixed', 'wood', B); return s
def silta(name, rail=0, seed=0, hut=False):
    """6 m of the long teak bridge; the walk lies at height 0, the posts reach far down."""
    s = Set(name, ground=False); s.sky = .7; q = random.Random(seed); b = MB(); hw = 1.15; n = 15
    for i in range(n): b.box((-3 + (i + .5) * 6 / n, q.uniform(-.03, .03), -.035 + q.uniform(-.008, .008)), (6 / n - .015, 2 * hw + q.uniform(-.06, .10), .07), DK if q.random() < .7 else GWD, (0, 0, q.uniform(-.6, .6)), ch=0, grain=1)
    [ybox(b, -3, 3, y - .08, y + .08, -.28, -.07, TK, ch=0, grain=0) for y in (-.85, 0, .85)]; s.put(b, 'a', 'fixed', 'wood', [box(0, 0, -.05, 3, hw, .05)]); b = MB(); B = []
    for x in (-1.5, 1.5):
        for sg in (-1, 1): t = (.35 if q.random() < .5 else 1.15); b.tube([(x + q.uniform(-.06, .06), sg * 1.32, -4.6), (x, sg * 1.24, -1.5), (x, sg * 1.22, t)], [.17, .15, .13], TK, 8); B.append(box(x, sg * 1.24, (t - 4.6) / 2, .14, .14, (t + 4.6) / 2))
        ybox(b, x - .07, x + .07, -1.35, 1.35, -.48, -.28, TK, ch=0, grain=1); ybox(b, x - .05, x + .05, -1.3, 1.3, -1.9, -1.76, TK, ch=0, grain=1)
    s.put(b, 'po', 'fixed', 'wood', B)
    if rail: s.put((lambda b: (ybox(b, -3, 3, rail * 1.12 - .04, rail * 1.12 + .04, .80, .90, TK, ch=0, grain=0), [ybox(b, x - .04, x + .04, rail * 1.12 - .05, rail * 1.12 + .05, 0, .82, TK, ch=0, grain=2) for x in (-2.6, 0, 2.6)], b)[-1])(MB()), 'ra', 'panel', 'wood', [box(0, rail * 1.12, .45, 3, .05, .45)], hp=40)
    return s
def b_silta_a(): return silta('b_silta_a', 0, 1)
def b_silta_b(): return silta('b_silta_b', 1, 2)
def b_silta_c(): return silta('b_silta_c', -1, 3)
def b_siltatupa():
    """Resting place in the middle of the bridge: wider floor, benches, a roof on red posts."""
    s = Set('b_siltatupa', ground=False); s.sky = .66; b = MB(); X, Y = 3.0, 2.7; pboards(b, -X, X, -Y, Y, 0, 'y'); [ybox(b, -X, X, y - .09, y + .09, -.30, -.07, TK, ch=0, grain=0) for y in (-2.4, -.8, .8, 2.4)]; s.put(b, 'a', 'fixed', 'wood', [box(0, 0, -.05, X, Y, .05)]); stilts(s, 'po', [(x, y) for x in (-2.4, 0, 2.4) for y in (-2.4, 0, 2.4)], -.1, .16, -4.6, TK, 3); [column(s, f'c{i}', x, y, 0, 2.9, .13, base=False, hp=260) for i, (x, y) in enumerate(((-2.6, -2.35), (2.6, -2.35), (2.6, 2.35), (-2.6, 2.35)))]; b = MB(); B = []
    for k in range(4): M = T(rz=90 * k); a, d = (2.7, 2.35) if k % 2 == 0 else (2.45, 2.6); ybox(b, -a, a, -d - .08, -d + .08, 2.86, 3.08, RD, M, ch=0, grain=0); frieze(b, M, -a, a, 2.87, .2, 'scroll', GC, -d - .09); fringe(b, M, -a + .2, a - .2, 2.87, .32, GC, -d, True, True, w=.7); B.append(mbox(M, (0, -d, 2.97), (a, .08, .11)))
    s.put(b, 'l', 'beam', 'wood', B, hp=300); pyat(s, 'r', 2.6, 2.35, 3.02, 2, .60, .9, .75, RG, sp=2.0, neck=.45); [balustrade(s, f'b{i}', T(0, sg * 2.45, 0, rz=0 if sg < 0 else 180), -2.4, 2.4, 0, .85) for i, sg in enumerate((-1, 1))]; [bench(s, f'p{i}', 0, sg * 2.0, 0, 4.2, 0, TK, .45, .42) for i, sg in enumerate((-1, 1))]; return s
def b_siltaportaat(): return askelmat('b_siltaportaat', 1.9, 11)
def b_siltaaskel(): return askelmat('b_siltaaskel', .9, 5)
def askelmat(name, H, n):
    """End of the bridge: solid wooden steps, from height 0 down towards -y."""
    s = Set(name, ground=False); s.sky = .7; b = MB(); B = []; h = H / n; run = .30
    for i in range(n): z = -(i + 1) * h; y = -(i + .5) * run; b.box((0, y, z - .035), (2.2, run + .04, .07), DK, ch=.006, grain=0); b.box((0, y + run / 2, z + h / 2 - .02), (2.2, .03, h), GWD, ch=0, grain=0); B.append(box(0, y, z - .09, 1.1, run / 2 + .01, .09))
    a = math.degrees(math.atan2(H, n * run)); L = math.hypot(H, n * run); [b.box((sx * 1.12, -n * run / 2, -H / 2 - .10), (.09, L, .30), TK, (a, 0, 0), ch=0, grain=1) for sx in (-1, 1)]; [b.tube([(sx * 1.2, y, -3.6), (sx * 1.2, y, z)], .13, TK, 8) for sx in (-1, 1) for y, z in ((-.2, 1.1), (-n * run + .3, 1.0 - H))]; s.put(b, 'a', 'fixed', 'wood', B + [box(sx * 1.2, y, (z - 3) / 2, .12, .12, (z + 3) / 2) for sx in (-1, 1) for y, z in ((-.2, 1.1), (-n * run + .3, 1.0 - H))]); return s
# ------------------------------------------------------------------ boats and things in the water
def longhull(b, L, W_, H, rise, mat, inn, M=None, n=14):
    """Slender hull with ends drawn up out of the water."""
    m = 8; v = []; hw = lambda t: max(.05, W_ / 2 * (1 - abs(t) ** 3.2) ** .8) if abs(t) < 1 else .05; up = lambda t: rise * max(0, (abs(t) - .35) / .65) ** 2.2
    for i in range(n + 1):
        t = i / n * 2 - 1; w = hw(t); u = up(t); d = H * (1 - .45 * abs(t) ** 3)
        for j in range(m + 1): a = math.pi * j / m; v.append((t * L / 2, -math.cos(a) * w, u + H - math.sin(a) ** .7 * d))
    f = [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)]; uv = lambda g: [(v[k][0], (k % (m + 1)) * W_ / m * 1.1) for k in g]; b.add(v, f, [uv(g) for g in f], inn, True, M); g_ = [g[::-1] for g in f]; v2 = [(p[0] * 1.008, p[1] * 1.07 + (.012 if p[1] > 0 else -.012), p[2] - .02) for p in v]; b.add(v2, g_, [uv(g) for g in g_], mat, True, M)
    for sg in (-1, 1): b.tube([(t * L / 2, sg * hw(t) * 1.04, up(t) + H + .005) for t in np.linspace(-1, 1, n + 1)], .035, mat, 5, M=M)
    [b.lathe([(0, -.06), (.07, -.05), (.07, .05), (0, .06)], mat, 7, (M or I4) @ T(sg * L / 2, 0, rise + H * .75, ry=90)) for sg in (-1, 1)]
    return up, hw
def venes(name, L, W_, H, rise, cover=False, load=True, seed=0):
    s = Set(name, ground=False); s.sky = .68; b = MB(); M = T(0, 0, -.18); up, hw = longhull(b, L, W_, H, rise, TK, TI, M); quad(b, [(-L * .33, -hw(.6) * .72, -.02), (L * .33, -hw(.6) * .72, -.02), (L * .33, hw(.6) * .72, -.02), (-L * .33, hw(.6) * .72, -.02)], DK, None, None, 1.2); [b.box((x, 0, H - .20), (.18, 2 * hw(2 * x / L) * .97, .03), GWD, ch=0, grain=1) for x in (-L * .36, L * .05, L * .34)]; s.put(b, 'a', 'fixed', 'wood', [box(0, 0, (H - .30) / 2, L * .36, W_ / 2, H / 2 + .02), *[box(sg * L * .42, 0, H * .6, L * .07, W_ * .3, H * .5) for sg in (-1, 1)]]); q = random.Random(seed)
    if load: b = MB(); B = []; [kori(b, x, y, -.02, .24, .30, k) or B.append(box(x, y, .14, .22, .22, .16)) for x, y, k in ((-L * .14, .06, 'orangef'), (-L * .14 + .56, -.05, None), (L * .16, .04, None), (L * .16 + .52, -.02, 'orangef'))]; s.put(b, 'k', 'panel', 'wood', B, hp=12)
    b = MB(); b.tube([(-L * .25, hw(.5) * .5, H - .15), (L * .22, hw(.5) * .7, H - .10)], .022, GWD, 5); b.box((L * .25, hw(.5) * .71, H - .10), (.55, .16, .025), GWD, ch=.005); s.put(b, 'o', 'window', 'wood', [box(0, hw(.5) * .6, H - .12, L * .24, .05, .03)], ghost=True, hp=6)
    if cover:
        b = MB(); n = 9; R = W_ / 2 + .04; hh = 1.15; P = [(R * math.cos(math.pi * i / n), H - .2 + hh * math.sin(math.pi * i / n) ** .8) for i in range(n + 1)]; x0, x1 = -L * .20, L * .10; v = [(x, y, z) for x in (x0, (x0 + x1) / 2, x1) for y, z in P]; F = [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(2) for j in range(n)]; uv = [[(v[k][0], (k % (n + 1)) * .32) for k in g] for g in F]; b.add(v, F, uv, BW, True); b.add([(x, y * .98, z - .03) for x, y, z in v], [g[::-1] for g in F], [u[::-1] for u in uv], BD, True); [b.tube([(x, y, z + .015) for y, z in P], .022, BP, 5) for x in (x0, x1)]; s.put(b, 'c', 'panel', 'canvas', [box((x0 + x1) / 2, 0, H + .75, (x1 - x0) / 2, R * .7, .12), *[box((x0 + x1) / 2, sg * R * .9, H + .3, (x1 - x0) / 2, .06, .42) for sg in (-1, 1)]], hp=22)
    return s
def b_vene_a(): return venes('b_vene_a', 8.6, 1.15, .50, .62)
def b_vene_b(): return venes('b_vene_b', 5.6, .92, .42, .36, load=False, seed=1)
def b_vene_c(): return venes('b_vene_c', 9.2, 1.35, .56, .70, True, seed=2)
def b_merrat():
    """Tall fish baskets of bamboo, standing in the shallow water or drying on planks."""
    s = Set('b_merrat', ground=False); b = MB(); B = []
    for x, y, h, a in ((0, 0, 1.75, 4), (.95, .35, 1.6, -5), (.35, -.85, 1.5, 7)): M = T(x, y, 0, a, a * .6); n = 9; [b.tube([(.50 * math.cos(k), .50 * math.sin(k), 0), (.40 * math.cos(k), .40 * math.sin(k), h * .5), (.09 * math.cos(k), .09 * math.sin(k), h)], .014, BP, 4, caps=False, M=M) for k in np.linspace(0, 2 * math.pi, n, endpoint=False)]; [b.tube([(r * math.cos(k), r * math.sin(k), z) for k in np.linspace(0, 2 * math.pi, 13)], .015, BP, 4, caps=False, M=M) for r, z in ((.50, .02), (.46, h * .28), (.395, h * .52), (.26, h * .76), (.09, h))]; B.append(box(x, y, h * .4, .3, .3, h * .4))
    s.put(b, 'a', 'window', 'wood', B, ghost=True, hp=8); return s
def b_verkot():
    """Fishing net hung between poles in the lake."""
    s = Set('b_verkot', ground=False); b = MB(); P = [(-3.2, 0), (0, .3), (3.2, -.1)]; [b.tube([(x + .06, y, -1.7), (x, y, 2.1)], .045, BP, 6) for x, y in P]; s.put(b, 'p', 'panel', 'wood', [box(x, y, .2, .05, .05, 1.9) for x, y in P], hp=18); b = MB()
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        n, m = 8, 4; v = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n + .08 * math.sin(i * 1.4) * j / m, 1.95 - .30 * math.sin(math.pi * i / n) * (1 - j / m * .3) - 1.25 * j / m) for j in range(m + 1) for i in range(n + 1)]; F = [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(m) for i in range(n)]; [b.add(v, [g[::o] for g in F], [[(v[q][0], v[q][2]) for q in g[::o]] for g in F], 'verkkob', True) for o in (1, -1)]
    s.put(b, 'n', 'window', 'canvas', [box(0, .1, 1.3, 3.1, .06, .6)], ghost=True, hp=5); return s
def b_kelluva():
    """Floating garden: a bed of weed and mud held by bamboo poles. 8 x 1.5 m."""
    s = Set('b_kelluva', ground=False); s.sky = .75; b = MB(); grid(b, -4, 4, -.75, .75, lambda x, y: .02 + .20 * min(1, (4 - abs(x)) * 2.4, (.75 - abs(y)) * 4.2) + .03 * nz(x * 2, y * 3), 'gsoilb', 14, 5, skirt=-.35); [b.tube([(x, y, -1.8), (x + .05, y, .95 + .1 * (i % 2))], .03, BP, 5) for i, (x, y) in enumerate(((-3.6, -.82), (-1.2, .82), (1.3, -.82), (3.7, .82)))]; s.put(b, 'a', 'fixed', 'mud', [box(0, 0, -.06, 3.9, .7, .22)]); return s
def b_saareke():
    """Round island of old brick for a small pagoda."""
    s = Set('b_saareke', ground=False); b = MB(); b.lathe([(4.2, -1.5), (3.9, -.2), (3.85, .55), (3.95, .58), (3.95, .78), (3.6, .80)], BR, 26, smooth=False); b.lathe([(3.62, .795), (0, .80)], CT, 26); s.put(b, 'a', 'fixed', 'rock', [box(0, 0, -.3, 3.75, 1.7, 1.1), box(0, 0, -.3, 1.7, 3.75, 1.1), box(0, 0, -.3, 2.85, 2.85, 1.1)]); return s
def b_paalut(): s = Set('b_paalut', ground=False); stilts(s, 'a', [(0, 0), (.5, .2), (.15, .55)], .9, .10, seed=3, kind='wall', hp=300); return s
ALL = [talo_a, talo_b, talo_c, talo_d, b_silkit, b_lankku_a, b_lankku_b, b_lankku_s, b_tasku, b_vesiportaat, b_silta_a, b_silta_b, b_silta_c, b_siltatupa, b_siltaportaat, b_siltaaskel, b_vene_a, b_vene_b, b_vene_c, b_merrat, b_verkot, b_kelluva, b_saareke, b_paalut]
if __name__ == '__main__': main('burmakyla', ALL)
