"""The steel works by the Volga: a furnace hall made of parts that fit together every 10 m. x runs along the hall, the hall is 28 m wide (y -14..14), the charging floor lies on the back half (y 2..14) at 3.3 m, the crane rails at 9.2 m.
Run: SUMMER=1 tools/blender/build.sh teras.py terashalli"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from myrsky import *
from kit import cutrect, grid, nz as wave, wall, sides
import kit44
from kitcity import ybox
from leiri import tarp
HW, EAVE, RIDGE, DECK, RAIL, BAY = 14.0, 13.0, 17.2, 3.3, 9.2, 10.0; PITCH = math.degrees(math.atan2(RIDGE - EAVE, HW))
def along(p, q):
    """Frame whose x axis runs from p to q; for upright posts y points along the hall."""
    p, q = V(p), V(q)
    if math.hypot(q.x - p.x, q.y - p.y) > 1e-4: return kit44.along(p, q)
    s = 1 if q.z > p.z else -1; return Matrix(((0, 1, 0, p.x), (0, 0, s, p.y), (s, 0, 0, p.z), (0, 0, 0, 1)))
def strut(b, p, q, w=.1, h=.1, mat='wood', M=None): b.box((math.dist(p, q) / 2, 0, 0), (math.dist(p, q), w, h), mat, grain=0, M=(M or I4) @ along(p, q))
def ibeam(b, p, q, h=.4, w=.2, t=.03, mat='girder', M=None):
    """Rolled girder from p to q: web and two flanges."""
    A = (M or I4) @ along(p, q); L = math.dist(p, q); b.box((L / 2, 0, 0), (L, t, h - t), mat, grain=0, M=A); [b.box((L / 2, 0, s * (h / 2 - t / 2)), (L, w, t), mat, grain=0, M=A) for s in (-1, 1)]
def lattice(b, p, q, w, d, n, mat='girder', M=None, bar=.07):
    """Built-up post: two channels, laced crosswise on both sides. w = how far apart, d = depth of the channels."""
    A = (M or I4) @ along(p, q); L = math.dist(p, q); [b.box((L / 2, 0, s * (w / 2 - .05)), (L, d, .1), mat, grain=0, M=A) for s in (-1, 1)]
    for i in range(n):
        a, e = L * i / n, L * (i + 1) / n; s = 1 if i % 2 else -1; [strut(b, (a, y, -s * (w / 2 - .08)), (e, y, s * (w / 2 - .08)), .02, bar, mat, A) for y in (-d / 2 - .012, d / 2 + .012)]
def rivets(b, pts, mat='girder'): [b.box(p, (.05, .05, .05), mat, ch=.015) for p in pts]
# ------------------------------------------------------------------ frames
def post_(s, id, sy):
    b = MB(); y = sy * (HW - .55); lattice(b, (0, y, 0), (0, y, RAIL - .75), .9, .42, 9); b.box((0, y, .12), (.9, 1.25, .24), 'concrete', ch=.03); b.box((0, y - sy * .55, RAIL - .62), (.36, 1.5, .28), 'rust'); strut(b, (0, y - sy * .1, RAIL - 1.7), (0, y - sy * 1.2, RAIL - .8), .3, .12, 'rust')
    lattice(b, (0, sy * (HW - .2), RAIL - .75), (0, sy * (HW - .2), EAVE + .05), .34, .36, 5, bar=.05); s.put(b, id, 'fixed', 'steel', [box(0, y, (RAIL - .6) / 2, .24, .48, (RAIL - .6) / 2), box(0, sy * (HW - .2), (RAIL + EAVE) / 2, .2, .2, (EAVE - RAIL) / 2 + .3)])
def truss(b, y0, y1, bent=None, n=10):
    f = bent or (lambda y: 0); top = lambda y: EAVE + .35 + (RIDGE - EAVE) * (1 - abs(y) / HW); Y = [y0 + (y1 - y0) * i / n for i in range(n + 1)]
    for i in range(n):
        a, e = Y[i], Y[i + 1]; [strut(b, (0, a, EAVE + f(a)), (0, e, EAVE + f(e)), .22, .14, 'rust'), strut(b, (0, a, top(a) + f(a)), (0, e, top(e) + f(e)), .22, .16, 'rust')]
        if top(a) - EAVE > .6: strut(b, (0, a, EAVE + f(a)), (0, a, top(a) + f(a)), .1, .1, 'rust')
        mid = (a + e) / 2; strut(b, (0, a if mid < 0 else e, EAVE + f(a if mid < 0 else e)), (0, e if mid < 0 else a, top(e if mid < 0 else a) + f(e if mid < 0 else a)), .08, .1, 'rust')
def kehys():
    s = Set('teras_kehys'); [post_(s, f'p{i}', sy) for i, sy in enumerate((-1, 1))]; b = MB(); truss(b, -HW, HW, n=12); s.put(b, 't', 'fixed', 'steel', [box(0, 0, EAVE, .12, HW, .1), *[box(0, sy * HW / 2, (EAVE + RIDGE) / 2 + .35, .1, HW / 2 / math.cos(rad(PITCH)), .1, sy * -rad(PITCH)) for sy in (-1, 1)]], ghost=True); return s
def kehys_b():
    """A frame whose roof truss has come down: its front half hangs with its end on the floor."""
    s = Set('teras_kehys_b'); [post_(s, f'p{i}', sy) for i, sy in enumerate((-1, 1))]; b = MB(); truss(b, 0, HW, lambda y: -1.6 * (1 - y / HW) ** 2, 6); s.put(b, 't', 'fixed', 'steel', [box(0, HW / 2, EAVE, .12, HW / 2, .1)], ghost=True)
    b = MB(); p, q = V((0, -.3, EAVE - 1.7)), V((.9, -9.6, .1)); L = (q - p).length; M = along(p, q); bend = lambda x: -.9 * math.sin(math.pi * x / L); X = [L * i / 7 for i in range(8)]
    for a, e in zip(X, X[1:]):
        strut(b, (a, 0, bend(a)), (e, 0, bend(e)), .22, .14, 'rust', M); ha, he = 2.6 * (1 - a / L) + .3, 2.6 * (1 - e / L) + .3; strut(b, (a, 0, bend(a) + ha), (e, 0, bend(e) + he), .22, .16, 'rust', M); strut(b, (a, 0, bend(a)), (e, 0, bend(e) + he), .08, .1, 'rust', M); strut(b, (a, 0, bend(a)), (a, 0, bend(a) + ha), .1, .1, 'rust', M)
    s.put(b, 'f', 'fixed', 'steel', [mbox(M, (L / 2, 0, .1), (L / 2, .16, .55))]); return s
def rata(broken=False, name=None, gaps=((), ())):
    """Ten metres of crane rail on both sides, with a walkway of iron plates behind it. gaps = where the railing is open, front and back: for stairs and for the crane."""
    s = Set(name or ('teras_rata_b' if broken else 'teras_rata')); H = BAY / 2
    for i, sy in enumerate((-1, 1)):
        gone = broken and sy < 0; b = MB(); y = sy * (HW - 1.95); x1 = -1.2 if gone else H; ibeam(b, (-H, y, RAIL - .42), (x1, y, RAIL - .42), .84, .34, .035); b.box(((x1 - H) / 2, y, RAIL + .06), (x1 + H, .08, .12), 'steel', grain=0); s.put(b, f'b{i}', 'fixed', 'steel', [box((x1 - H) / 2, y, RAIL - .36, (x1 + H) / 2, .17, .46)])
        if gone: b = MB(); ibeam(b, (-1.0, y, RAIL - .7), (3.6, y + 1.2, .9), .84, .34, .035); s.put(b, 'fall', 'fixed', 'steel', [mbox(along((-1.0, y, RAIL - .7), (3.6, y + 1.2, .9)), (4.6, 0, 0), (4.6, .17, .42))])
        b = MB(); x1 = -1.6 if gone else H; n = max(1, round((x1 + H) / 1.25)); w = (x1 + H) / n; y0 = sy * (HW - 1.72); y1 = sy * (HW - .42); q = random.Random(i + 5)
        for k in range(n): b.box((-H + (k + .5) * w, (y0 + y1) / 2, RAIL - .02), (w - .02, abs(y1 - y0), .04), q.choice(('rust', 'iron', 'rust')), (0, q.uniform(-.5, .5), 0), grain=0)
        [strut(b, (-H, y, RAIL - .1), (x1, y, RAIL - .1), .06, .12, 'rust') for y in (y0 + sy * .06, y1 - sy * .06)]; s.put(b, f'w{i}', 'fixed', 'steel', [box((x1 - H) / 2, (y0 + y1) / 2, RAIL - .05, (x1 + H) / 2, abs(y1 - y0) / 2, .05)])
        yr = sy * (HW - 1.72); cuts = [-H] + [c for g in gaps[i] for c in g] + [x1]
        for r in range(0, len(cuts), 2):
            a, e = cuts[r], cuts[r + 1]; m = max(1, round((e - a) / 2)); b = MB(); [b.tube([(a + (e - a) * k / m, yr, RAIL), (a + (e - a) * k / m, yr, RAIL + 1.0)], .022, 'rust', 5, caps=False) for k in range(m + 1) if (k + i) % 5 != 3 or len(cuts) > 2]; [b.tube([(a, yr, RAIL + z), ((a + e) / 2, yr, RAIL + z - .03), (e, yr, RAIL + z)], .02, 'rust', 5, caps=False) for z in (.52, 1.0)]; s.put(b, f'r{i}{r or ""}', 'window', 'steel', [box((a + e) / 2, yr, RAIL + 1.0, (e - a) / 2, .025, .03), box((a + e) / 2, yr, RAIL + .52, (e - a) / 2, .025, .03)], hp=60)
    return s
# ------------------------------------------------------------------ roof
def katto(name, gone, seed):
    """One bay of the roof: purlins and sheets of corrugated iron. gone = how much of it is missing."""
    s = Set(name); q = random.Random(seed); H = BAY / 2; L = (HW + .5) / math.cos(rad(PITCH)); b = MB(); zt = lambda y: EAVE + .5 + (RIDGE - EAVE) * (1 - abs(y) / HW)
    for sy in (-1, 1): [ibeam(b, (-H, sy * y, zt(y) + .06), (H, sy * y, zt(y) + .06), .16, .09, .014) for y in (.3, 2.6, 5.1, 7.6, 10.1, 12.4, 13.9)]
    s.put(b, 'purlins', 'fixed', 'steel', [box(0, 0, RIDGE + .4, H, .2, .1)], ghost=True)
    for i, sy in enumerate((-1, 1)):
        M = T(0, sy * (HW + .5), EAVE + .62 - .5 * math.tan(rad(PITCH)), 0, 0, 0 if sy < 0 else 180) @ T(rx=PITCH); miss = set(); nx, nj = 5, 6; c = [(q.uniform(0, nx), q.uniform(0, nj)) for _ in range(3)]
        for a in range(nx):
            for e in range(nj):
                d = min(math.hypot(a + .5 - u, (e + .5 - v) * .9) for u, v in c)
                if d < gone * 3.1 * q.uniform(.75, 1.25) or q.random() < gone * .25: miss.add((a, e))
        tarp(s, f'r{i}', M, [(-H, 0), (H, 0), (H, L), (-H, L)], nx, nj, 'aaltor', .012, seed + i, 34, .012, stuff='tin', miss=miss, m=2)
        b = MB(); hang = [k for k in sorted(miss) if (k[0], k[1] + 1) not in miss and k[1] < nj - 1][:3]
        for a, e in hang: A = M @ T(-H + (a + .5) * BAY / nx, (e + 1) * L / nj, 0) @ T(rx=q.uniform(50, 84), rz=q.uniform(-9, 9)); b.box((0, -.95, 0), (1.85, 1.9, .012), 'aaltor', M=A, grain=1)
        b.f and s.put(b, f'h{i}', 'window', 'tin', [mbox(M @ T(-H + (hang[0][0] + .5) * BAY / nx, (hang[0][1] + 1) * L / nj, -.9), (0, 0, 0), (.9, .1, .9))], ghost=True)
    return s
# ------------------------------------------------------------------ walls: they stand on the front side, with the outside to -y; turned round they close the back
def pane(b, x0, x1, z0, z1, nx, nz, q, whole, M=None, y=0):
    """Iron glazing bars with what is left of the glass."""
    w, h = (x1 - x0) / nx, (z1 - z0) / nz; [b.box((x0 + i * w, y, (z0 + z1) / 2), (.05, .07, z1 - z0), 'iron', M=M) for i in range(nx + 1)]; [b.box(((x0 + x1) / 2, y, z0 + j * h), (x1 - x0, .06, .045), 'iron', M=M) for j in range(nz + 1)]; g = MB()
    for i in range(nx):
        for j in range(nz):
            if q.random() < whole: a, e, c, d = x0 + i * w, x0 + (i + 1) * w, z0 + j * h, z0 + (j + 1) * h; [quad(b, p, 'sootglass', M) for p in ([(a, y, c), (e, y, c), (e, y, d), (a, y, d)], [(e, y + .004, c), (a, y + .004, c), (a, y + .004, d), (e, y + .004, d)])] if q.random() < .72 else [b.add([(a, y, c), (e, y, c), (a, y, d)], [(0, 1, 2)], [[(0, 0), (1, 0), (0, 1)]], 'sootglass', M=M), b.add([(a, y + .004, d), (e, y + .004, c), (a, y + .004, c)], [(0, 1, 2)], [[(0, 0), (1, 0), (0, 1)]], 'sootglass', M=M)]
def masonry(b, M, polys, th, out='palob', inn='kalkki'):
    """Brick wall of any outline: polys = lists of (x, z), counted against the clock seen from outside."""
    for p in polys:
        n = len(p); h = th / 2; f = [(x, -h, z) for x, z in p]; k = [(x, h, z) for x, z in p]; b.add(f, [tuple(range(n))], [[(x / 1.0, z / 1.0) for x, z in p]], out, M=M); b.add(k, [tuple(range(n))[::-1]], [[(-x, z) for x, z in p][::-1]], inn, M=M)
        for i in range(n): j = (i + 1) % n; L = math.dist(p[i], p[j]); b.add([f[i], k[i], k[j], f[j]], [(0, 1, 2, 3)], [[(0, 0), (th, 0), (th, L), (0, L)]], 'brick', M=M)
def ragged(q, p, r, n, rough=.3):
    """Points along the way from p to r, broken like brickwork: short steps up and along."""
    o = []; 
    for i in range(1, n): t = i / n; o.append((p[0] + (r[0] - p[0]) * t + q.uniform(-rough, rough), p[1] + (r[1] - p[1]) * t + q.uniform(-rough, rough)))
    return o
def heap(b, B, x, y, w, d, h, seed, stuff=('brick', 'palob', 'concrete'), n=40, mat='tiilimurska', z=0):
    """Rubble heap, round, that one can walk over."""
    q = random.Random(seed); f = lambda X, Y: h * max(0, 1 - math.hypot((X - x) / (w / 2), (Y - y) / (d / 2)) ** 1.8); grid(b, x - w / 2 - .2, x + w / 2 + .2, y - d / 2 - .2, y + d / 2 + .2, lambda X, Y: z + f(X, Y) - .14 * (f(X, Y) < .02) + .09 * wave(X * 2 + seed, Y * 2) * min(1, f(X, Y) * 4), mat, max(6, int(w / .45)), max(5, int(d / .45)))
    for _ in range(n): a, r = q.uniform(0, 6.28), q.uniform(0, 1.05) ** .6; X, Y = x + math.cos(a) * r * w / 2, y + math.sin(a) * r * d / 2; big = q.random() < .16; b.box((X, Y, z + f(X, Y) + .03), (q.uniform(.4, .9), q.uniform(.3, .5), q.uniform(.12, .22)) if big else (.25, .12, .075), q.choice(stuff), (q.uniform(-28, 28), q.uniform(-28, 28), q.uniform(0, 180)), ch=.02 if big else 0)
    for k, t in ((.92, .2), (.72, .5), (.48, .78)): B.append(box(x, y, z + h * t / 2, w / 2 * k * .82, d / 2 * k * .82, h * t / 2))
def seina(name, kind, seed):
    s = Set(name); q = random.Random(seed); H = BAY / 2; TH = .52; M = T(0, -HW + .02, 0); W = [(-4.2, -.45), (.45, 4.2)]; z0, z1 = 4.3, 11.7; b = MB(); B = []
    def solid(x0, x1, a, e): B.append(box((x0 + x1) / 2, -HW + .02, (a + e) / 2, (x1 - x0) / 2, TH / 2, (e - a) / 2))
    if kind == 'gate': masonry(b, M, [[(-H, 0), (-2.3, 0), (-2.3, z0), (-H, z0)], [(2.3, 0), (H, 0), (H, z0), (2.3, z0)]], TH); solid(-H, -2.3, 0, z0); solid(2.3, H, 0, z0); b.box((0, -HW + .02, z0 + .1), (5.4, .6, .34), 'concrete', ch=.02)
    elif kind == 'hole':  # blown open from the ground up to the windows
        L_ = [(-H, 0), (-2.4, 0), *ragged(q, (-2.4, 0), (-1.5, z0), 7), (-1.7, z0), (-H, z0)]; R_ = [(2.9, 0), (H, 0), (H, z0), (2.0, z0), *ragged(q, (2.0, z0), (2.9, 0), 7)]; masonry(b, M, [L_, R_], TH); solid(-H, -2.2, 0, z0); solid(2.7, H, 0, z0)
    else: masonry(b, M, [[(-H, 0), (H, 0), (H, z0), (-H, z0)]], TH); solid(-H, H, 0, z0)
    if kind == 'down':  # the upper wall has fallen, only a jagged stump beside one window is left
        P = [(-H, z0), (-4.2, z0), (-4.2, 8.6), *ragged(q, (-4.2, 8.6), (-H, 10.6), 4), (-H, 10.4)]; masonry(b, M, [P, [(-.45, z0), (.45, z0), (.45, 6.2), *ragged(q, (.45, 6.2), (-.45, 7.3), 4, .16), (-.45, 7.2)]], TH); solid(-H, -4.2, z0, 9); solid(-.45, .45, z0, 6.6)
    else:
        masonry(b, M, [[(-H, z0), (-4.2, z0), (-4.2, z1), (-H, z1)], [(-.45, z0), (.45, z0), (.45, z1), (-.45, z1)], [(4.2, z0), (H, z0), (H, z1), (4.2, z1)], [(-H, z1), (H, z1), (H, EAVE + .25), (-H, EAVE + .25)]], TH); [solid(*k) for k in ((-H, -4.2, z0, z1), (-.45, .45, z0, z1), (4.2, H, z0, z1), (-H, H, z1, EAVE + .25))]
    [b.box((x, -HW - .33, 6.4), (.7, .22, 12.8), 'palob', M=None) for x in (-H + .36,) if kind != 'down']; b.box((0, -HW - .3, .35), (BAY, .16, .7), 'concrete', ch=.02) if kind in ('plain', 'down') else None; b.box((0, -HW - .28, z0 - .09), (BAY, .2, .16), 'concrete', ch=.02) if kind not in ('hole',) else None
    s.put(b, 'w', 'fixed', 'brick', B)
    for i, (a, e) in enumerate(W):
        if kind == 'down' and i: continue
        b = MB(); zt = 7.4 if kind == 'down' else z1; pane(b, a, e, z0, zt, 5, 6 if kind != 'down' else 3, q, {'plain': .5, 'gate': .4, 'hole': .12, 'down': .05}[kind], y=-HW + .02); s.put(b, f'g{i}', 'window', 'glass', [box((a + e) / 2, -HW + .02, (z0 + zt) / 2, (e - a) / 2, .03, (zt - z0) / 2)], ghost=True, hp=14)
    if kind == 'gate':  # one leaf stands open, the other has come off
        b = MB(); A = T(-2.25, -HW - .28, 0, 0, 0, -104); b.box((1.12, 0, 2.1), (2.2, .07, 4.1), 'tinred', M=A, grain=2); [strut(b, (.05, -.06, z), (2.2, -.06, z), .05, .14, 'rust', A) for z in (.35, 2.1, 3.9)]; s.put(b, 'l', 'panel', 'tin', [mbox(A, (1.12, 0, 2.1), (1.1, .05, 2.05))], hp=160)
    if kind in ('hole', 'down'): b, B = MB(), []; heap(b, B, .3 if kind == 'hole' else 1.8, -HW - 1.7, 6.4, 3.8, .95, seed, ('palob', 'brick', 'concrete'), 34); s.put(b, 'rub', 'fixed', 'brick', B)
    return s
def paaty(name, broken, seed):
    """End of the hall: a brick gable with two gates, one to the floor and one for the ramp up to the charging floor."""
    s = Set(name); q = random.Random(seed); b = MB(); TH = .52; B = []; M = T(rz=0); top = lambda x: EAVE + .3 + (RIDGE - EAVE) * (1 - abs(x) / HW)
    def P(p): masonry(b, M, [p], TH)
    def solid(x0, x1, a, e): B.append(box((x0 + x1) / 2, 0, (a + e) / 2, (x1 - x0) / 2, TH / 2, (e - a) / 2))
    g1, g2 = (-9.6, -4.4), (5.2, 10.4); h1, h2 = 5.4, DECK + 4.6
    for x0, x1, a, e in ((-HW, g1[0], 0, h1), (g1[1], g2[0], 0, h1), (g2[1], HW, 0, h2), (g2[0], g2[1], 0, DECK - .02)): P([(x0, a), (x1, a), (x1, e), (x0, e)]); solid(x0, x1, a, e)
    P([(-HW, h1), (g2[0], h1), (g2[0], h2), (-HW, h2)]); solid(-HW, g2[0], h1, h2)
    wx = [(-10.6, -8.2), (-6.6, -4.2), (-1.2, 1.2), (4.2, 6.6), (8.2, 10.6)]; w0, w1 = 8.7, 12.6; xs = [-HW]; 
    for k, (a, e) in enumerate(wx): P([(xs[-1], h2), (a, h2), (a, w1), (xs[-1], w1)]); solid(xs[-1], a, h2, w1); P([(a, h2), (e, h2), (e, w0), (a, w0)]); xs.append(e)
    P([(xs[-1], h2), (HW, h2), (HW, w1), (xs[-1], w1)]); solid(xs[-1], HW, h2, w1)
    if broken: P([(-HW, w1), (3.0, w1), *ragged(q, (3.0, w1), (-1.4, top(-1.4)), 6, .3), (-1.4, top(-1.4)), (-HW, top(-HW))]); solid(-HW, 1.5, w1, 14.6)
    else: P([(-HW, w1), (HW, w1), (HW, top(HW)), (0, top(0)), (-HW, top(-HW))]); solid(-HW, HW, w1, top(HW)); [solid(sx * (k + .5) * HW / 7 - HW / 14, sx * (k + .5) * HW / 7 + HW / 14, top(HW), top((k + .5) * HW / 7)) for k in range(7) for sx in (-1, 1)]
    [b.box(((a + e) / 2, 0, h + .12), (e - a + .9, .62, .34), 'concrete', ch=.02) for (a, e), h in ((g1, h1), (g2, h2))]; s.put(b, 'w', 'fixed', 'brick', B); b = MB(); [pane(b, a, e, w0, w1, 4, 5, q, .15 if broken else .45) for a, e in wx]; s.put(b, 'g', 'window', 'glass', [box((a + e) / 2, 0, (w0 + w1) / 2, (e - a) / 2, .03, (w1 - w0) / 2) for a, e in wx], ghost=True); return s
# ------------------------------------------------------------------ charging floor with the chambers under it
def lava(name, kind):
    """Ten metres of the charging floor: a slab on girders, and brick chambers under it with arches from one to the next. The floor spans y 2..14."""
    s = Set(name); H = BAY / 2; b = MB(); q = random.Random(len(name)); y0, y1 = 2.0, 13.7; B = []; hole = (-1.9, 1.7, 5.2, 8.4) if kind == 'hole' else None
    def plate(x0, x1, a, e): b.box(((x0 + x1) / 2, (a + e) / 2, DECK - .14), (x1 - x0, e - a, .28), 'concrete'); B.append(box((x0 + x1) / 2, (a + e) / 2, DECK - .14, (x1 - x0) / 2, (e - a) / 2, .14))
    if hole: hx0, hx1, ha, he = hole; plate(-H, hx0, y0, y1); plate(hx1, H, y0, y1); plate(hx0, hx1, y0, ha); plate(hx0, hx1, he, y1); [strut(b, (x, ha - .2, DECK - .16), (x + q.uniform(-.2, .2), ha + q.uniform(.4, 1.1), DECK - q.uniform(.4, 1.0)), .03, .03, 'rust') for x in np.linspace(hx0 + .2, hx1 - .2, 8)]; [strut(b, (x, he + .2, DECK - .16), (x + q.uniform(-.2, .2), he - q.uniform(.3, .9), DECK - q.uniform(.3, .8)), .03, .03, 'rust') for x in np.linspace(hx0 + .2, hx1 - .2, 8)]
    else: plate(-H, H, y0, y1)
    [ibeam(b, (-H, y, DECK - .5), (H, y, DECK - .5), .42, .2, .03) for y in (2.25, 5.9, 9.8, 13.3)]; s.put(b, 'slab', 'fixed', 'concrete', B)
    b = MB(); B = []; top = DECK - .72  # the wall toward the casting side with a wide arch, and a cross wall with a door
    def arch(M, L, x0, x1, spring, rise, th=.5):
        n = 10; cx = (x0 + x1) / 2; r = (x1 - x0) / 2; A = [(cx + r * math.cos(math.pi * i / n), spring + rise * math.sin(math.pi * i / n)) for i in range(n + 1)]
        masonry(b, M, [[(0, 0), (x0, 0), (x0, spring), (0, spring)], [(x1, 0), (L, 0), (L, spring), (x1, spring)]], th, 'brick'); 
        for i in range(n): (a, za), (e, ze) = A[i + 1], A[i]; masonry(b, M, [[(a, za), (e, ze), (e, top), (a, top)]], th, 'brick')
        masonry(b, M, [[(0, spring), (x0, spring), (x0, top), (0, top)], [(x1, spring), (L, spring), (L, top), (x1, top)]], th, 'brick'); B.extend([mbox(M, (x0 / 2, 0, top / 2), (x0 / 2, th / 2, top / 2)), mbox(M, ((x1 + L) / 2, 0, top / 2), ((L - x1) / 2, th / 2, top / 2)), mbox(M, (cx, 0, (spring + rise * .8 + top) / 2), (r, th / 2, max(.04, (top - spring - rise * .8) / 2)))])
    arch(T(-H, y0 + .28, 0), BAY, 2.6, 7.4, 1.55, .85) if kind != 'closed' else (masonry(b, T(-H, y0 + .28, 0), [[(0, 0), (BAY, 0), (BAY, top), (0, top)]], .5, 'brick'), B.append(box(0, y0 + .28, top / 2, H, .25, top / 2)))
    arch(T(-H + .26, y0 + .5, 0, 0, 0, 90), y1 - y0 - .6, 1.4, 4.2, 1.7, .72); arch(T(-H + .26, 13.75, 0, 0, 0, -90), 1.0, .3, .7, 1.2, .2) if False else None
    s.put(b, 'under', 'fixed', 'brick', B); return s
def reuna():
    """Low iron edge and railing along the charging floor, with gaps where the ladles were filled."""
    s = Set('teras_reuna'); b = MB(); H = BAY / 2; y = 2.06; b.box((0, y, DECK + .05), (BAY, .1, .12), 'rust', grain=0); s.put(b, 'e', 'fixed', 'steel', [box(0, y, DECK + .05, H, .05, .06)]); b = MB(); X = [(-H + .1, -1.4), (1.6, H - .1)]; [b.tube([(a, y, DECK + z), (e, y, DECK + z)], .022, 'rust', 5, caps=False) for a, e in X for z in (.5, 1.0)]; [b.tube([(x, y, DECK), (x, y, DECK + 1.0)], .024, 'rust', 5, caps=False) for a, e in X for x in np.linspace(a, e, 3)]; s.put(b, 'r', 'window', 'steel', [box((a + e) / 2, y, DECK + z, (e - a) / 2, .025, .03) for a, e in X for z in (.5, 1.0)], hp=60); return s
def ramppi():
    """Ramp of concrete up to the charging floor, 14 m long, 5 m wide; it climbs toward +x."""
    s = Set('teras_ramppi'); b = MB(); L = 14.0; w = 2.6; ang = math.atan2(DECK, L); v = [(-L, -w, -.1), (-L, w, -.1), (0, w, DECK), (0, -w, DECK), (0, -w, 0), (0, w, 0)]; U = lambda *k: [[(v[i][0] * .7, (v[i][1] + v[i][2]) * .7) for i in k]]
    b.add(v, [(0, 3, 2, 1)], [[(v[i][0] * .7, v[i][1] * .7) for i in (0, 3, 2, 1)]], 'concrete'); b.add(v, [(0, 4, 3)], U(0, 4, 3), 'clinker'); b.add(v, [(1, 2, 5)], U(1, 2, 5), 'clinker'); [strut(b, (-L, sy * (w - .08), .02), (0, sy * (w - .08), DECK + .1), .16, .2, 'concrete') for sy in (-1, 1)]; [strut(b, (-L, y, -.07), (0, y, DECK + .03), .07, .06, 'steel') for y in (-.75, .75)]
    s.put(b, 'r', 'fixed', 'concrete', [mbox(T(0, 0, DECK) @ T(ry=-math.degrees(ang)), (-L / 2 / math.cos(ang) - .02, 0, -.3), (L / 2 / math.cos(ang), w, .3))] + [box(-(i + .5) * 1.2, 0, (DECK * (1 - (i + 1) * 1.2 / L) - .2) / 2, .6, w, (DECK * (1 - (i + 1) * 1.2 / L) - .2) / 2) for i in range(9)]); return s
def uuni():
    """Open-hearth furnace on the charging floor: brick held together by iron, three doors toward the back wall and a spout over the casting side."""
    s = Set('teras_uuni'); b = MB(); X, Y0, Y1, Z = 4.1, 3.1, 7.3, DECK + 3.0; prof = [(Y0, DECK), (Y1, DECK), (Y1, DECK + 2.1), (Y1 - .6, DECK + 2.7), ((Y0 + Y1) / 2, Z + .25), (Y0 + .6, DECK + 2.7), (Y0, DECK + 2.1)]
    n = len(prof); v = [(sx * X, y, z) for sx in (-1, 1) for y, z in prof]; b.add(v, [tuple(range(n))[::-1]], [[(p[0], p[1]) for p in prof][::-1]], 'firebrick'); b.add(v, [tuple(range(n, 2 * n))], [[(p[0], p[1]) for p in prof]], 'firebrick'); l = 0
    for i in range(1, n): j = (i + 1) % n; e = math.dist(prof[i], prof[j]); b.add(v, [(i, j, n + j, n + i)][::1], [[(-X, l), (-X, l + e), (X, l + e), (X, l)]], 'firebrick' if i in (1, 6) else 'firebrick'); l += e
    for x in (-4.0, -2.75, -1.35, 1.35, 2.75, 4.0): [ibeam(b, (x, y, DECK), (x, y, Z + .15), .24, .16, .025) for y in (Y0 - .12, Y1 + .12)]; strut(b, (x, Y0 - .1, Z + .1), (x, Y1 + .1, Z + .1), .05, .05, 'rust')
    for k, x in enumerate((-2.05, 0, 2.05)):
        b.box((x, Y1 + .06, DECK + 1.15), (1.16, .16, 1.2), 'iron', ch=.03); b.box((x, Y1 + .1, DECK + 1.1), (.84, .14, .86), 'char', ch=.01); lift = (.55, 0, .82)[k]; b.box((x, Y1 + .2, DECK + 1.12 + lift), (1.0, .1, .98), 'rust', ch=.03); [strut(b, (x + sx * .3, Y1 + .2, DECK + 1.6 + lift), (x + sx * .3, Y1 + .2, Z + .5), .03, .03, 'iron') for sx in (-1, 1)]
    b.box((0, Y1 + .2, Z + .5), (6.4, .16, .2), 'rust', grain=0); b.box((0, Y0 - .5, DECK + .75), (.62, 1.1, .1), 'iron', (18, 0, 0)); [b.box((sx * .3, Y0 - .5, DECK + .88), (.07, 1.1, .3), 'iron', (18, 0, 0)) for sx in (-1, 1)]; b.box((0, Y0 - .04, DECK + .95), (.5, .1, .4), 'char')
    [b.tube([(sx * 3.4, (Y0 + Y1) / 2, Z - .1), (sx * 3.4, (Y0 + Y1) / 2, Z + .9), (sx * 3.4, Y1 + .9, Z + .9), (sx * 3.4, Y1 + .9, DECK)], .3, 'rust', 10) for sx in (-1, 1)]
    s.put(b, 'f', 'fixed', 'brick', [box(0, (Y0 + Y1) / 2, DECK + 1.25, X + .05, (Y1 - Y0) / 2 + .15, 1.25), box(0, (Y0 + Y1) / 2, DECK + 2.75, X, 1.3, .4), *[box(sx * 3.4, Y1 + .9, DECK + 2.0, .3, .3, 2.0) for sx in (-1, 1)]]); return s
# ------------------------------------------------------------------ the crane and the stairs
def nosturi():
    """The big crane stands still over the casting side. One can walk across the hall on it, from one walkway to the other."""
    s = Set('teras_nosturi'); b = MB(); Y = HW - 1.95; z = RAIL + .75
    for sx in (-1, 1):
        x = sx * 1.25; [b.box((x + d, 0, z), (.03, 2 * Y - .6, .9), 'tinyel', grain=1) for d in (-.17, .17)]; [b.box((x, 0, z + d), (.42, 2 * Y - .6, .035), 'tinyel', grain=1) for d in (-.45, .45)]; [b.box((x + e * .19, y, z), (.02, .05, .88), 'rust') for y in np.linspace(-10, 10, 11) for e in (-1, 1)]
    for sy in (-1, 1):
        b.box((0, sy * Y, RAIL + .48), (4.4, .42, .5), 'rust', ch=.02, grain=0); [b.lathe([(0, -.08), (.33, -.08), (.36, -.1), (.36, -.06), (.33, .06), (0, .06)], 'steel', 14, M=T(x, sy * Y, RAIL + .45) @ T(rx=90)) for x in (-1.6, 1.6)]
    s.put(b, 'g', 'fixed', 'steel', [box(sx * 1.25, 0, z, .21, Y - .2, .46) for sx in (-1, 1)] + [box(0, sy * Y, RAIL + .45, 2.2, .21, .3) for sy in (-1, 1)])
    b = MB(); q = random.Random(3); n = 20; [b.box((0, -Y + (k + .5) * 2 * Y / n, z + .02), (2.1, 2 * Y / n - .03, .04), q.choice(('rust', 'iron')), (q.uniform(-.6, .6), 0, 0)) for k in range(n) if k not in (12,)]; s.put(b, 'w', 'fixed', 'steel', [box(0, 0, z, 1.05, Y, .04)])
    for i, sx in enumerate((-1, 1)):
        b = MB(); x = sx * 1.42; [b.tube([(x, y, z + .46), (x, y, z + 1.42)], .02, 'tinyel', 5, caps=False) for y in np.linspace(-Y + .6, Y - .6, 11)]; [b.tube([(x, -Y + .6, z + h), (x, Y - .6, z + h)], .02, 'tinyel', 5, caps=False) for h in (.95, 1.42)]; s.put(b, f'r{i}', 'window', 'steel', [box(x, 0, z + h, .025, Y - .6, .03) for h in (.95, 1.42)], hp=70)
    b = MB(); [b.box((0, sy * (Y + .42), RAIL + h), (1.5, .42, .06), 'rust') for sy in (-1, 1) for h in (.27, .52)]; s.put(b, 'st', 'fixed', 'steel', [box(0, sy * (Y + .42), RAIL + h, .75, .3 - k * .1, .13) for sy in (-1, 1) for k, h in enumerate((.14, .40))])
    b = MB(); yl = -5.6; [b.tube([(sx * .62, yl, z - .1), (sx * .62, yl, 4.9)], .028, 'iron', 5, caps=False) for sx in (-1, 1)]; b.box((0, yl, 4.75), (1.9, .3, .5), 'rust', ch=.05); [b.tube([(sx * .85, yl, 4.6), (sx * .9, yl, 3.5), (sx * 1.02, yl, 3.05), (sx * 1.2, yl, 3.1)], .07, 'iron', 8) for sx in (-1, 1)]  # hooks and the ladle
    K = T(0, yl, 1.35, 0, 7, 0); b.lathe([(0, 0), (.95, .02), (1.02, .1), (1.18, 1.9), (1.26, 1.92), (1.26, 2.02), (1.08, 2.02), (.98, .3), (0, .24)], 'rust', 22, M=K); [b.lathe([(1.12 + .02 * k, .5 + .55 * k), (1.17 + .02 * k, .5 + .55 * k), (1.17 + .02 * k, .62 + .55 * k), (1.12 + .02 * k, .62 + .55 * k)], 'iron', 22, M=K) for k in range(3)]; [b.tube([(sx * 1.1, 0, 1.55), (sx * 1.42, 0, 1.55)], .11, 'iron', 10, M=K) for sx in (-1, 1)]; s.put(b, 'l', 'fixed', 'steel', [box(0, yl, 2.35, 1.1, 1.1, 1.02), box(0, yl, 4.7, .95, .16, .3)])
    b = MB(); A = T(0, -Y + 1.7, 0); [b.box((x, y, RAIL - 1.05), (w, d, 2.0), 'tinyel', M=A) for x, y, w, d in ((-1.0, 0, .05, 1.7), (1.0, 0, .05, 1.7), (0, -.85, 2.0, .05))]; b.box((0, 0, RAIL - 2.05), (2.05, 1.75, .06), 'rust', M=A); [b.box((x, .85, RAIL - 1.1), (.06, .05, 1.9), 'tinyel', M=A) for x in (-1, 0, 1)]; b.box((0, .85, RAIL - 1.55), (2.0, .05, .9), 'tinyel', M=A); b.box((.4, .5, RAIL - 1.5), (.5, .34, 1.0), 'iron', M=A, ch=.03); s.put(b, 'cab', 'fixed', 'tin', [mbox(A, (0, 0, RAIL - 1.05), (1.02, .88, 1.02))]); return s
def porras():
    """Iron stair from the charging floor up to the walkway of the crane, along the back wall; it climbs toward +x."""
    s = Set('teras_porras'); b = MB(); B = []; rise = RAIL - DECK; n = 26; run = 9.1 / n; h = rise / n; y = 11.18; w = 1.05; x0 = -9.1  # beside the crane rail, not below it: there one would bump one's head
    for i in range(n): b.box((x0 + (i + .5) * run, y, DECK + (i + 1) * h - .02), (run + .02, w, .035), 'rust', grain=1); B.append(box(x0 + (i + .5) * run, y, DECK + (i + 1) * h - .07, run / 2 + .01, w / 2, .07))
    [strut(b, (x0, y + sy * w / 2, DECK - .05), (0, y + sy * w / 2, RAIL - .05), .05, .26, 'rust') for sy in (-1, 1)]; b.box((.65, (y + HW - .45) / 2, RAIL - .03), (1.3, HW - .45 - y + w, .05), 'rust'); B.append(box(.65, (y + HW - .45) / 2, RAIL - .05, .65, (HW - .45 - y + w) / 2, .05)); [ibeam(b, (x, y - w / 2 + .1, DECK), (x, y - w / 2 + .1, RAIL - .1), .16, .12, .02) for x in (.1, 1.2)]; s.put(b, 's', 'fixed', 'steel', B)
    b = MB(); yr = y - w / 2; [b.tube([(x0 + (0 - x0) * k / 6, yr, DECK + rise * k / 6), (x0 + (0 - x0) * k / 6, yr, DECK + rise * k / 6 + 1.0)], .02, 'rust', 5, caps=False) for k in range(7)]; [b.tube([(x0, yr, DECK + z), (0, yr, RAIL + z), (1.3, yr, RAIL + z)], .02, 'rust', 5, caps=False) for z in (.5, 1.0)]; s.put(b, 'r', 'window', 'steel', [mbox(along((x0, yr, DECK + z), (0, yr, RAIL + z)), (math.hypot(9.1, rise) / 2, 0, 0), (math.hypot(9.1, rise) / 2, .025, .03)) for z in (.5, 1.0)], hp=60); return s
def rappu():
    """Iron stair from the casting floor up to the charging floor, along its edge; it climbs toward +x."""
    s = Set('teras_rappu'); b = MB(); B = []; n = 15; L = 4.8; run = L / n; h = DECK / n; w = 1.1; y = 2.0 - w / 2 - .06; x0 = -L; yr = y - w / 2
    for i in range(n): b.box((x0 + (i + .5) * run, y, (i + 1) * h - .02), (run + .02, w, .035), 'rust', grain=1); B.append(box(x0 + (i + .5) * run, y, (i + 1) * h - .07, run / 2 + .01, w / 2, .07))
    [strut(b, (x0, y + sy * w / 2, -.05), (0, y + sy * w / 2, DECK - .05), .05, .24, 'girder') for sy in (-1, 1)]; b.box((.65, y + .03, DECK - .03), (1.3, w + .06, .05), 'rust'); B.append(box(.65, y + .03, DECK - .05, .65, w / 2 + .03, .05)); [ibeam(b, (x, yr + .1, -.05), (x, yr + .1, DECK - .05), .14, .1, .02) for x in (.08, 1.22)]; s.put(b, 's', 'fixed', 'steel', B)
    b = MB(); [b.tube([(x0 - x0 * k / 4, yr, DECK * k / 4), (x0 - x0 * k / 4, yr, DECK * k / 4 + 1.0)], .02, 'rust', 5, caps=False) for k in range(5)]; [b.tube([(x0, yr, z), (0, yr, DECK + z), (1.3, yr, DECK + z), (1.3, yr + w, DECK + z)], .02, 'rust', 5, caps=False) for z in (.5, 1.0)]; [b.tube([(1.3, yr + d, DECK), (1.3, yr + d, DECK + 1.0)], .02, 'rust', 5, caps=False) for d in (0, w)]
    s.put(b, 'r', 'window', 'steel', [mbox(along((x0, yr, z), (0, yr, DECK + z)), (math.hypot(L, DECK) / 2, 0, 0), (math.hypot(L, DECK) / 2, .025, .03)) for z in (.5, 1.0)] + [box(.65, yr, DECK + z, .65, .025, .03) for z in (.5, 1.0)] + [box(1.3, y, DECK + z, .025, w / 2, .03) for z in (.5, 1.0)], hp=60); return s
def terashalli(): return [kehys(), kehys_b(), rata(), rata(True), rata(False, 'teras_rata_p', ((), ((1.3, 2.8),))), rata(False, 'teras_rata_n', (((-2.95, -1.05),), ((-2.95, -1.05),))), katto('teras_katto_a', .22, 3), katto('teras_katto_b', .5, 8), katto('teras_katto_c', .95, 12), seina('teras_seina', 'plain', 1), seina('teras_seina_ovi', 'gate', 2), seina('teras_seina_auk', 'hole', 3), seina('teras_seina_rik', 'down', 4), paaty('teras_paaty', False, 5), paaty('teras_paaty_b', True, 6), lava('teras_lava', 'arch'), lava('teras_lava_b', 'hole'), lava('teras_lava_c', 'closed'), reuna(), ramppi(), uuni(), nosturi(), porras(), rappu()]
TERAS = [terashalli]
if __name__ == '__main__': main('teras', TERAS)
