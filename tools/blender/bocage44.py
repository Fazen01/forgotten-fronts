"""Hedge country, July 1944: a cargo glider that broke its back on the last hedge, its torn-off wing, and the tail that stayed behind. Places in the models: x = east, y = north, turned like that they stand on the map.
Run: FF_SUMMER=1 python3 tools/blender/bocage44.py -- waco waco_wing waco_tail"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from koneet import *
from teras import strut
V_, I_ = 'wacocloth', 'wacoin'
def star(b, f, c, r, M=None):
    """The white star of the American machines. f(u, v) = place on the skin."""
    P = [f(c[0], c[1], .014)] + [f(c[0] + math.sin(math.pi * k / 5) * r * (1 if k % 2 == 0 else .40), c[1] + math.cos(math.pi * k / 5) * r * (1 if k % 2 == 0 else .40), .014) for k in range(10)]
    F_ = [(0, 1 + (k + 1) % 10, 1 + k) for k in range(10)]; b.add(P, F_, [[(P[i][0], P[i][1]) for i in g] for g in F_], 'wacostar', False, M)
def panel(s, id, x0, x1, sy, z0, z1, W, y1=None, hp=26, torn=0):
    """A stretch of the side: cloth outside and in, steel tubes behind it. torn: only the lower part of the cloth is left."""
    b = MB(); zt = z1 - torn; A = [(x0, sy * W, z0), (x1, sy * W, z0), (x1, sy * W, zt - .18 * (torn > 0)), ((x0 + x1) / 2, sy * W, zt + .22 * (torn > 0)), (x0, sy * W, zt)]
    if not torn: A = [A[0], A[1], (x1, sy * W, z1), (x0, sy * W, z1)]
    n = len(A); o = A if sy < 0 else A[::-1]; inn = [(x, y - sy * .045, z) for x, y, z in A]; inn = inn[::-1] if sy < 0 else inn; b.add(o, [tuple(range(n))], [[(p[0] * .8, p[2] * .8) for p in o]], V_, False); b.add(inn, [tuple(range(n))], [[(p[0] * .8, p[2] * .8) for p in inn]], I_, False)
    for p, q in (((x0, z0), (x0, z1)), ((x0, z0), (x1, z1)), ((x1, z0), (x1, z1)), ((x0, (z0 + z1) / 2), (x1, (z0 + z1) / 2)), ((x0, z1), (x1, z1))): b.tube([(p[0], sy * (W - .07), p[1]), (q[0], sy * (W - .07), q[1])], .022, 'primer', 5, caps=False)
    s.put(b, id, 'panel', 'canvas', [box((x0 + x1) / 2, sy * W, (z0 + zt) / 2, (x1 - x0) / 2, .05, (zt - z0) / 2)], hp=hp)
def waco():
    """The body, open at both ends: the nose with the pilots' seats is swung up as it was to let a gun out, the back is torn off behind the doors. One runs through it, or lies on its floor behind the crates. One wing hangs on, down to the ground."""
    s = Set('waco'); s.sky = .85; W, Z, H = 1.05, .30, 2.15; X = [-3.4, -1.9, -.4, 1.1, 2.7]; top = Z + H
    for i in range(4):
        for sy in (-1, 1):
            if (i, sy) in ((1, -1), (2, 1)): continue  # the two side doors
            panel(s, f's{i}{"o" if sy > 0 else "u"}', X[i], X[i + 1], sy, Z, top, W, torn=.9 if (i, sy) == (0, 1) else .55 if (i, sy) == (3, -1) else 0)
    b = MB(); R_ = [(X[0], -W), (X[-1], -W), (X[-1], W), (X[0], W)]; quad(b, [(x, y, top) for x, y in R_], V_, None, None, 1.2); quad(b, [(x, y, top - .05) for x, y in R_[::-1]], I_, None, None, 1.2); [b.tube([(x, -W + .04, top - .08), (x, W - .04, top - .08)], .022, 'primer', 5, caps=False) for x in X]; s.put(b, 'dach', 'roof', 'canvas', [box((X[0] + X[-1]) / 2, 0, top, (X[-1] - X[0]) / 2, W, .05)], hp=70)
    b = MB(); b.box((-.35, 0, Z - .06), (6.1, 2 * W, .12), 'planks', grain=0); [b.tube([(3.0, sy * .62, .0), (-3.3, sy * .62, .02)], .075, 'oldcut', 6) for sy in (-1, 1)]; [quad(b, g, V_, None, None, 1.2) for g in ([(X[0], -W, .02), (X[-1], -W, .02), (X[-1], -W, Z), (X[0], -W, Z)], [(X[-1], W, .02), (X[0], W, .02), (X[0], W, Z), (X[-1], W, Z)])]
    [b.box((x, 0, Z * .42), (.95, 1.5, .05), 'planks', (0, a, 0), grain=0) for x, a in ((-3.8, -15), (3.15, 15))]; s.put(b, 'boden', 'fixed', 'wood', [box(-.35, 0, Z / 2, 3.05, W, Z / 2), box(-3.75, 0, .07, .5, .75, .08), box(3.1, 0, .07, .5, .75, .08)])
    # the nose, hinged at the roof and swung up
    b = MB(); K = T(X[-1], 0, top) @ T(ry=-62); S_ = [(0, W, 0, -H), (1.0, W * .96, -.10, -H + .05), (1.75, W * .74, -.55, -H + .25), (2.2, W * .42, -1.05, -H + .62)]; ring_ = lambda q: [(q[0], -q[1], q[3]), (q[0], q[1], q[3]), (q[0], q[1], q[2]), (q[0], -q[1], q[2])]; G = [ring_(q) for q in S_]
    for a, e in zip(G, G[1:]):
        for i in range(4): f = [a[i], e[i], e[(i + 1) % 4], a[(i + 1) % 4]]; gl = i == 2 and a is not G[0]; quad(b, f[::-1], 'dark' if gl else V_, K, None, 1.2); quad(b, f, I_, K, None, 1.2)
    quad(b, G[-1][::-1], V_, K, None, 1.2); quad(b, G[-1], I_, K, None, 1.2); [b.tube([(K @ V((1.75, y, -.55)))[:], (K @ V((1.0, y * 1.2, -.1)))[:]], .02, 'primer', 5, caps=False) for y in (-.6, 0, .6)]; s.put(b, 'nase', 'fixed', 'canvas', [mbox(K, (1.0, 0, -H / 2), (1.0, W * .8, H * .42))])
    b = MB(); [strut(b, (2.65, sy * .85, Z + .1), (3.35, sy * .85, top + .55), .05, .05, 'primer') for sy in (-1, 1)]; s.put(b, 'stuetze', 'fixed', 'tin', [box(2.95, sy * .85, 1.6, .06, .05, 1.2) for sy in (-1, 1)], ghost=True)
    # the wing that hangs on: root on the roof, tip in the grass
    Q = T(0, 0, 0, rz=-90); b = MB(); P = wing(b, 1, 1.25, top + .16, -.4, 9.2, 2.9, 1.9, (.15, .11), -13.2, .1, .08, V_, V_, Q, n=7); star(b, lambda u, v_, o: (u, v_, onwing(P, 1, u, v_) + o), (6.2, .05), .78, Q); strut(b, (.5, -W, Z + .3), (.4, -4.4, 1.72), .05, .12, 'primer')
    MW = Q @ T(-.4, 0, top + .16) @ T(ry=13.2); s.put(b, 'fluegel', 'fixed', 'canvas', [mbox(MW, (x, -.1, 0), (1.22, c, .13)) for x, c in ((1.25, 1.35), (3.7, 1.25), (6.1, 1.1), (8.5, .95))])
    b = MB(); q = random.Random(5); [b.tube([(.5 + i * .5, W * .9, top + .1), (.4 + i * .55, W + .5 + q.random() * .5, top + .05 + q.uniform(-.2, .3))], .025, 'primer', 5) for i in range(4)]; s.put(b, 'stummel', 'fixed', 'tin', [box(1.2, W + .3, top, .8, .2, .1)], ghost=True)
    for i, (x, y, z, rz, w, d, h) in enumerate(((-2.7, -.62, Z, 4, .9, .55, .5), (-2.65, -.6, Z + .5, -9, .8, .5, .42), (.4, -.66, Z, 6, 1.0, .5, .55))): b = MB(); M = T(x, y, z, rz=rz); b.box((0, 0, h / 2), (w, d, h), 'crate' if 'crate' in globals() else 'planks', ch=.012, grain=0, M=M); [b.box((sx * w * .36, 0, h / 2), (.07, d + .03, h + .02), 'planks', grain=2, M=M) for sx in (-1, 1)]; s.put(b, f'kiste{i}', 'panel', 'wood', [mbox(M, (0, 0, h / 2), (w / 2, d / 2, h / 2))], inner=True, hp=70)
    return s
def waco_wing():
    """The other wing, torn off and lying upside up in the grass on one edge: a slanted wall to creep behind."""
    s = Set('waco_wing'); s.sky = .9; b = MB(); M = T(0, 0, .42, rx=24); P = wing(b, 1, .4, 0, -4.6, 4.2, 2.8, 1.9, (.15, .11), 1.2, .1, .08, V_, V_, M, n=7, to=1.0, frm=0.0, torn=0); star(b, lambda u, v_, o: (u, v_, onwing(P, 1, u, v_) + o), (1.7, -.75), .78, M)
    q = random.Random(9); [b.tube([(M @ V((-4.55, -.1 - i * .5, .03)))[:], (M @ V((-5.1 - q.random() * .6, -.1 - i * .5 + q.uniform(-.2, .2), q.uniform(-.1, .25))))[:]], .03, 'primer', 5) for i in range(5)]
    s.put(b, 'fluegel', 'fixed', 'canvas', [mbox(M, (x, -.92 + .1 * (x < 0), .05), (2.2, w, .14)) for x, w in ((-2.4, 1.28), (2.0, 1.05))] + [mbox(M, (x, -1.95 + (.2 if x > 0 else 0), -.30), (2.2, .22, .32)) for x in (-2.4, 2.0)]); return s
def waco_tail():
    """The tail with its fin: standing on its broken end like a leaning hut, seen from every side of the field."""
    s = Set('waco_tail'); s.sky = .9; b = MB(); K = T(0, 0, .75, ry=-16); G = [[(x, -w, z0), (x, w, z0), (x, w, z1), (x, -w, z1)] for x, w, z0, z1 in ((-2.4, 1.0, -.9, 1.15), (0, .62, -.45, .95), (2.6, .16, .20, .62))]
    for a, e in zip(G, G[1:]):
        for i in range(4): f = [a[i], e[i], e[(i + 1) % 4], a[(i + 1) % 4]]; quad(b, f[::-1], V_, K, None, 1.2); quad(b, f, I_, K, None, 1.2)
    [b.tube([(K @ V(G[0][i]))[:], (K @ V(G[0][(i + 1) % 4]))[:]], .03, 'primer', 5) for i in range(4)]; fin(b, 0, [(1.1, .55), (2.0, 2.55), (2.8, 2.7), (3.2, 2.2), (3.25, .3), (2.6, .2)], .1, V_, K @ T(rz=-90) @ Matrix.Scale(-1, 4, (0, 1, 0)) if False else K @ T(rz=-90))
    b.box((2.35, 0, .72), (1.05, 4.7, .09), V_, ch=.04, M=K); s.put(b, 'heck', 'fixed', 'canvas', [mbox(K, (-1.2, 0, .1), (1.2, .8, .85)), mbox(K, (1.3, 0, .35), (1.3, .4, .45)), mbox(K, (2.35, 0, .72), (.52, 2.35, .06)), mbox(K, (2.4, 0, 1.7), (.55, .06, .8))]); return s
NK = {'ferme': (0, 0, 512, 88), 'moulin': (512, 0, 1024, 88), 'eglise': (0, 88, 512, 176), 'pressoir': (512, 88, 1024, 176), 'carrefour': (0, 176, 512, 264), 'clos': (512, 176, 1024, 264), 'prairie': (0, 264, 512, 352), 'route': (512, 264, 1024, 352), 'cafe': (0, 352, 1024, 480), 'cidre': (0, 480, 512, 608), 'minen': (512, 480, 1024, 608), 'cleared': (0, 608, 512, 704)}
def nk(b, k, c, w, h, M=None): sign(b, NK[k], c, w, h, M, 'normank')
def pfahl(name, rows):
    """A signpost where lanes meet: boards that point the way, readable from both sides. rows: board, height, way it points (degrees from east, against the clock)."""
    s = Set(name); b = MB(); b.tube([(0, 0, -.2), (0, 0, 2.5)], .06, 'balken', 7)
    for k, z, rz in rows:
        M = T(0, 0, z, rz=rz); b.box((.72, 0, 0), (1.3, .03, .235), 'balken', ch=.004, grain=0, M=M); nk(b, k, (.72, -.021, 0), 1.28, .22, M); nk(b, k, (0, 0, 0), 1.28, .22, M @ T(.72, .021, 0, rz=180))
        P = [(1.37, y, z_) for y in (-.015, .015) for z_ in (-.117, .117)] + [(1.55, -.015, 0), (1.55, .015, 0)]; b.add(P, [(0, 4, 1), (2, 3, 5), (0, 2, 5, 4), (1, 4, 5, 3)], [[(0, 0)] * n for n in (3, 3, 4, 4)], 'balken', False, M)
    s.put(b, 'p', 'panel', 'wood', [box(0, 0, 1.2, .07, .07, 1.3)], hp=24); return s
PLACES = {'ferme': (-108, -46), 'moulin': (-90, 93), 'eglise': (108, -71), 'pressoir': (98, 80), 'carrefour': (2, 10), 'clos': (11, 98), 'prairie': (-4, -104)}
def post(k, x, z, *to):
    """Where it stands on the map (x east, z south) and the places it names, the nearest on top."""
    L = [(n, math.degrees(math.atan2(-(PLACES[n][1] - z), PLACES[n][0] - x))) for n in sorted(to, key=lambda n: math.dist(PLACES[n], (x, z)))]; f = lambda: pfahl(f'pfahl_{k}', [(n, 2.32 - .28 * i, a) for i, (n, a) in enumerate(L)]); f.__name__ = f'pfahl_{k}'; return f
POSTS = [post('a', -70.5, 6.5, 'ferme', 'moulin', 'carrefour'), post('b', -24, -57, 'prairie', 'ferme', 'carrefour', 'eglise'), post('c', 4.5, 2.5, 'ferme', 'moulin', 'clos', 'eglise', 'pressoir'), post('d', 92, 4, 'eglise', 'pressoir', 'carrefour'), post('e', -79, 73, 'moulin', 'carrefour', 'clos', 'ferme'), post('f', 14, 69, 'clos', 'carrefour', 'pressoir'), post('g', 101, -39, 'eglise', 'prairie', 'carrefour', 'pressoir')]
def cafeschild():
    """The board of the inn, on two posts in front of its terrace."""
    s = Set('cafeschild'); b = MB(); [b.box((x, 0, 1.5), (.1, .1, 3.0), 'balken', grain=2) for x in (-1.7, 1.7)]; b.box((0, 0, 2.6), (3.7, .05, .56), 'balken', grain=0); [nk(b, 'cafe', (0, 0, 0), 3.6, .46, T(0, sy * -.031, 2.6, rz=0 if sy > 0 else 180)) for sy in (1, -1)]; s.put(b, 'p', 'panel', 'wood', [box(x, 0, 1.5, .06, .06, 1.5) for x in (-1.7, 1.7)] + [box(0, 0, 2.6, 1.85, .04, .28)], hp=40); return s
MODELS = [waco, waco_wing, waco_tail, *POSTS, cafeschild]
if __name__ == '__main__': main('bocage44', MODELS)
