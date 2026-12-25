"""Things that stand in the streets of the town, all in one file. Run: FF_SUMMER=1 tools/blender/build.sh katu.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitcity import *
def lyhty():
    s = town('lyhty'); b = MB(); b.lathe([(.2, 0), (.2, .12), (.15, .2), (.13, .7), (.17, .76), (.1, .86), (.065, 1.1), (.05, 3.4), (.09, 3.46), (.05, 3.52), (.05, 3.7)], 'iron', 12); strut(b, (-.32, 0, 3.3), (.32, 0, 3.3), .03, .03, 'iron'); s.put(b, 'post', 'fixed', 'steel', [box(0, 0, 1.75, .07, .07, 1.75), box(0, 0, .4, .16, .16, .4)]); b = MB(); z = 3.7
    b.loft([[(q * sx, q * sy, z + h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, h in ((.24, .5), (.27, .54), (.12, .74), (.05, .78), (.05, .9), (.01, .95))], 'iron', False, True); [strut(b, (sx * .12, sy * .12, z), (sx * .22, sy * .22, z + .5), .022, .022, 'iron') for sx in (-1, 1) for sy in (-1, 1)]; ybox(b, -.13, .13, -.13, .13, z - .02, z + .02, 'iron'); b.lathe([(0, .05), (.03, .06), (.05, .2), (.03, .32), (0, .34)], 'enamel', 8, M=T(0, 0, z)); s.put(b, 'top', 'panel', 'steel', [box(0, 0, z + .4, .2, .2, .42)], hp=25)
    for k in range(4): glasspanes(s, f'g{k}', T(rz=90 * k) @ T(0, -.12, z) @ T(rx=-11), 0, [(-.15, .15, .03, .48)])
    return s
def mainos():
    s = town('mainos'); b = MB(); n = 8; R = .62; b.lathe([(R + .1, 0), (R + .1, .28), (R + .02, .34)], 'granite', 16); b.loft([[(R * math.cos(rad(22.5 + k * 45)), R * math.sin(rad(22.5 + k * 45)), z) for k in range(n)] for z in (.3, 2.7)], 'greentrim', False, False); b.lathe([(R + .04, 2.62), (R + .16, 2.7), (R + .16, 2.8), (R * .8, 2.95), (.3, 3.2), (.1, 3.35), (.06, 3.7), (0, 3.72)], 'greentrim', 16); q = random.Random(4); a = R * math.cos(rad(22.5))
    for k in range(n):
        for j in range(3): sign3(b, ('p0', 'p1', 'p2', 'filmi', 'lehti', 'p2', 'p0')[(k * 3 + j * 2) % 7], (q.uniform(-.02, .02), -a - .004 - j * .001, .74 + j * .7 + q.uniform(-.03, .03)), .43, .64, T(rz=k * 45))
    s.put(b, 'col', 'fixed', 'concrete', [box(0, 0, 1.4, .58, .3, 1.4), box(0, 0, 1.4, .3, .58, 1.4), box(0, 0, 1.4, .46, .46, 1.4), box(0, 0, 3.0, .3, .3, .25)]); return s
def penkki2():
    s = town('penkki2'); b = MB()
    for sg in (-1, 1): x = sg * .7; b.tube([(x, -.26, 0), (x, -.2, .4), (x, .2, .42), (x, .3, .9)], .022, 'iron', 6); b.tube([(x, .26, 0), (x, .14, .42)], .022, 'iron', 6); b.tube([(x, -.22, .4), (x, -.24, .64), (x, .22, .66)], .016, 'iron', 5)
    [ybox(b, -.9, .9, -.24 + k * .11, -.15 + k * .11, .43, .465, 'greentrim') for k in range(4)]; [b.box((0, .215 + k * .03, .56 + k * .13), (1.8, .03, .1), 'greentrim', (-14, 0, 0)) for k in range(3)]; s.put(b, 'b', 'panel', 'wood', [box(0, 0, .23, .9, .25, .23), box(0, .25, .65, .9, .04, .24)], hp=35); return s
def pollari():
    """Granite posts with a chain, as along quays and squares."""
    s = town('pollari'); b = MB(); n = 4; g = 2.0; [b.lathe([(.17, -.2), (.16, .6), (.19, .64), (.18, .74), (.1, .82), (0, .84)], 'granite', 10, M=T(-3 + k * g, 0)) for k in range(n)]
    for k in range(n - 1): b.tube([(-3 + k * g + .15 + t * (g - .3), 0, .66 - .26 * (1 - (2 * t - 1) ** 2)) for t in np.linspace(0, 1, 9)], .022, 'iron', 5, caps=False)
    s.put(b, 'b', 'fixed', 'rock', [box(-3 + k * g, 0, .4, .16, .16, .42) for k in range(n)]); return s
def kioski():
    s = town('kioski'); o = Poly(s, 8, 1.5, .1); b = MB(); L = o.L; o.band(b, 0, .24, .06, 'granite')
    for k, M in enumerate(o.out):
        fr = k in (o.side(270), o.side(225), o.side(315)); quad(b, [(0, 0, .2), (L, 0, .2), (L, 0, 1.0), (0, 0, 1.0)], 'mint', M, cell=9); quad(b, [(0, 0, 2.2), (L, 0, 2.2), (L, 0, 2.6), (0, 0, 2.6)], 'mint', M, cell=9); ybox(b, -.05, .06, -.03, .05, .2, 2.6, 'white', M); ybox(b, 0, L, -.05, .02, 1.0, 1.07, 'white', M); ybox(b, 0, L, -.04, .02, 2.16, 2.24, 'white', M)
        if fr: quad(b, [(.06, .06, 1.07), (L, .06, 1.07), (L, .06, 2.16), (.06, .06, 2.16)], 'dark', M, cell=9); ybox(b, .05, L, -.28, .02, 1.05, 1.09, 'planks', M); sign3(b, ('lehti', 'p1', 'lehti')[k % 3], (L * .3, .05, 1.6), .32, .46, M); sign3(b, 'lehti', (L * .72, .05, 1.58), .32, .46, M)
        else: quad(b, [(.06, 0, 1.07), (L, 0, 1.07), (L, 0, 2.16), (.06, 0, 2.16)], 'mint', M, cell=9)
    sign3(b, 'kirjasin', (L / 2, -.06, 2.4), 1.0, .3, o.out[o.side(270)]); b.loft([[(q * math.cos(rad(22.5 + k * 45)), q * math.sin(rad(22.5 + k * 45)), z) for k in range(8)] for q, z in ((1.5, 2.56), (1.9, 2.6), (1.92, 2.68), (1.3, 3.0), (.5, 3.35), (.2, 3.8), (.03, 4.1))], 'tingreen', False, False); s.put(b, 'k', 'panel', 'wood', [box(0, 0, 1.5, 1.35, .56, 1.5), box(0, 0, 1.5, .56, 1.35, 1.5), box(0, 0, 1.5, .98, .98, 1.5)], hp=260); return s
def ratikka():
    """Tram left on its rails: one can walk through it and shoot out of its windows. 9 m long, along x."""
    s = town('ratikka'); L, W, F, H = 9.0, 2.3, .82, 3.05; X, Y = L / 2, W / 2; dx = 3.55; b = MB(); B = [box(0, 0, F - .09, X, Y, .09)]; ybox(b, -X, X, -Y, Y, F - .14, F, 'planks'); ybox(b, -X + .1, X - .1, -Y + .1, Y - .1, F - .34, F - .14, 'iron')
    for wx in (-1.05, 1.05):
        for sg in (-1, 1): b.lathe([(0, -.05), (.36, -.05), (.39, -.02), (.39, .03), (.33, .06), (.1, .05), (.1, .1), (0, .1)], 'steel', 18, M=T(wx, sg * .74, .39, rx=-90 * sg)); ybox(b, wx - .22, wx + .22, sg * .86 - .05, sg * .86 + .05, .3, .52, 'iron')
        b.tube([(wx, -.74, .39), (wx, .74, .39)], .05, 'iron', 8)
    ybox(b, -1.6, 1.6, -.9, -.8, .42, .52, 'iron'); ybox(b, -1.6, 1.6, .8, .9, .42, .52, 'iron')
    for sx in (-1, 1): ybox(b, sx * X, sx * (X + .22), -.5, .5, .5, .62, 'iron'); [(ybox(b, sx * dx - .5, sx * dx + .5, sg * Y, sg * (Y + .3), .4, .45, 'planks'), B.append(box(sx * dx, sg * (Y + .15), .41, .5, .15, .04))) for sg in (-1, 1)]
    [ybox(b, -30 * 0 - X - 1, X + 1, sg * .74 - .035, sg * .74 + .035, -.04, .015, 'steel') for sg in (-1, 1)]; B.append(box(0, 0, .3, 1.5, .85, .28)); s.put(b, 'under', 'fixed', 'steel', B)
    for sg in (-1, 1):  # long sides: panels below, windows above
        M = T(0, 0, 0, rz=0 if sg < 0 else 180); n = 5; a0, a1 = -dx + .52, dx - .52; w = (a1 - a0) / n
        for i in range(n):
            a, e = a0 + i * w, a0 + (i + 1) * w; b = MB(); ybox(b, a, e, -Y, -Y + .05, F - .12, F + .82, 'greentrim', M); ybox(b, a, e, -Y - .015, -Y + .06, F + .8, F + .88, 'creamv', M); ybox(b, a, e, -Y - .012, -Y, F + .2, F + .24, 'brass', M); ybox(b, a, e, -Y, -Y + .06, F + 1.82, H, 'creamv', M); [ybox(b, x - .05, x + .05, -Y - .005, -Y + .065, F + .86, F + 1.84, 'creamv', M) for x in (a + .05, e - .05)]
            if i == 2: sign3(b, 'n8', ((a + e) / 2, -Y - .012, F + .52), .4, .4, M)
            s.put(b, f'side{"ab"[sg > 0]}{i}', 'wall', 'steel', [mbox(M, ((a + e) / 2, -Y + .03, F + .38), (w / 2, .04, .5)), mbox(M, ((a + e) / 2, -Y + .03, F + 2.03), (w / 2, .04, .21))], hp=160); glasspanes(s, f'gl{"ab"[sg > 0]}{i}', M, -Y + .03, [(a + .1, e - .1, F + .88, F + 1.82)])
        b = MB(); [ybox(b, x - .05, x + .05, -Y, -Y + .07, F - .1, H, 'creamv', M) for x in (-dx - .52, -dx + .5, dx - .5, dx + .52)]; [ybox(b, x - .5, x + .5, -Y, -Y + .06, F + 1.95, H, 'creamv', M) for x in (-dx, dx)]; [b.tube([(x, -Y - .03, F + .5), (x, -Y - .03, F + 1.4)], .014, 'brass', 6, M=M) for x in (-dx - .47, dx + .47)]; s.put(b, 'frame' + 'ab'[sg > 0], 'fixed', 'steel', [mbox(M, (x, -Y + .03, (F + H) / 2), (.05, .04, (H - F) / 2)) for x in (-dx - .52, -dx + .5, dx - .5, dx + .52)])
    for sx in (-1, 1):  # rounded ends
        M = T(rz=90 if sx > 0 else -90); P = [(-Y, -(dx + .52)), (-Y * .8, -X + .12), (-Y * .36, -X), (Y * .36, -X), (Y * .8, -X + .12), (Y, -(dx + .52))]; b = MB(); B = []
        for i, (p, q) in enumerate(zip(P, P[1:])):
            K = M @ along((*p, 0), (*q, 0)); l = math.dist(p, q); ybox(b, 0, l, 0, .05, F - .14, F + .95, 'greentrim', K); ybox(b, 0, l, -.015, .06, F + .93, F + 1.0, 'creamv', K); ybox(b, 0, l, 0, .06, F + 1.86, H, 'creamv', K); [ybox(b, x - .035, x + .035, -.005, .06, F + .98, F + 1.88, 'creamv', K) for x in (.035, l - .035)]; B += [mbox(K, (l / 2, .03, F + .42), (l / 2, .04, .55)), mbox(K, (l / 2, .03, F + 2.0), (l / 2, .04, .2))]; glasspanes(s, f'ge{"ab"[sx > 0]}{i}', K, .03, [(.07, l - .07, F + 1.0, F + 1.86)] if l > .3 else [(.05, l - .05, F + 1.0, F + 1.86)])
        b.lathe([(0, 0), (.13, 0), (.15, .05), (.13, .1), (0, .1)], 'brass', 14, M=M @ T(0, -X + .02, F + .6, rx=90)); s.put(b, 'end' + 'ab'[sx > 0], 'wall', 'steel', B, hp=200); b = MB(); ybox(b, -.14, .14, -X + .22, -X + .5, F, F + 1.0, 'darkwood', M); b.tube([(0, -X + .36, F + 1.0), (0, -X + .36, F + 1.06), (.16, -X + .36, F + 1.08)], .014, 'brass', 6, M=M); s.put(b, 'ctrl' + 'ab'[sx > 0], 'panel', 'wood', [mbox(M, (0, -X + .36, F + .5), (.14, .14, .5))], inner=True, hp=40)
    for i in range(3):  # curved roof
        a, e = -X + i * L / 3, -X + (i + 1) * L / 3; b = MB(); N = 7; Q = [(-Y - .06 + (W + .12) * k / N, H + .26 * math.sin(math.pi * k / N) ** .8) for k in range(N + 1)]; V = [(x, y, z + t) for t in (.05, 0) for x in (a, e) for y, z in Q]; m = N + 1; b.add(V[:2 * m], [(k, m + k, m + k + 1, k + 1) for k in range(N)], [[(a, k * .35), (e, k * .35), (e, k * .35 + .35), (a, k * .35 + .35)] for k in range(N)], 'tinblack', True); b.add(V[2 * m:], [(k + 1, m + k + 1, m + k, k) for k in range(N)], [[(a, k * .35 + .35), (e, k * .35 + .35), (e, k * .35), (a, k * .35)] for k in range(N)], 'planks', True); [ybox(b, a, e, sg * (Y + .06) - .02, sg * (Y + .06) + .02, H - .03, H + .07, 'tinblack') for sg in (-1, 1)]
        if i != 1: x = a if i == 0 else e; b.add([(x, y, z + .03) for y, z in Q], [tuple(range(m))[::1 if i else -1]], [[(y, z) for y, z in (Q if i else Q[::-1])]], 'tinblack', False)
        else: b.tube([(0, 0, H + .3), (.2, 0, H + .5), (3.4, .1, H + 1.5)], .025, 'iron', 6); ybox(b, -.4, .4, -.3, .3, H + .24, H + .34, 'iron')
        s.put(b, f'roof{i}', 'roof', 'steel', [box((a + e) / 2, 0, H + .12, L / 6, Y, .13)], hp=160)
    for sg in (-1, 1):
        for i, (a, e) in enumerate(((-2.75, -.1), (.1, 2.75))):
            if (sg, i) == (1, 1): continue
            b = MB(); [ybox(b, a, e, sg * (Y - .12 - k * .11) - .045, sg * (Y - .12 - k * .11) + .045, F + .43, F + .46, 'wood') for k in range(4)]; ybox(b, a, e, sg * (Y - .09) - .02, sg * (Y - .09) + .02, F + .5, F + .82, 'wood'); [ybox(b, x - .03, x + .03, sg * (Y - .5), sg * (Y - .08), F, F + .43, 'iron') for x in (a + .15, (a + e) / 2, e - .15)]; s.put(b, f'seat{"ab"[sg > 0]}{i}', 'panel', 'wood', [box((a + e) / 2, sg * (Y - .28), F + .24, (e - a) / 2, .2, .24)], inner=True, hp=45)
    b = MB(); [b.tube([(-2.8, sg * .5, H - .2), (2.8, sg * .5, H - .2)], .014, 'brass', 6) for sg in (-1, 1)]; [(b.tube([(x, sg * .5, H - .2), (x, sg * .5, H - .42)], .009, 'leather', 4), b.tube([(x + math.sin(q) * .06, sg * .5, H - .48 + math.cos(q) * .06) for q in np.linspace(0, 6.283, 9)], .009, 'leather', 4)) for sg in (-1, 1) for x in np.linspace(-2.5, 2.5, 7)]; [b.tube([(x, sg * .5, H - .2), (x, sg * .5, H + .2)], .012, 'brass', 5) for sg in (-1, 1) for x in (-2.7, 0, 2.7)]; s.put(b, 'straps', 'window', 'steel', [box(0, 0, H - .2, 2.6, .6, .1)], inner=True, ghost=True, hp=20); return s
def barrikadi():
    """Street blocked with torn-up stones, a cart, a sofa, barrels and planks: cover to kneel behind. 6 m along x."""
    s = town('barrikadi'); q = random.Random(12); b = MB(); B = []; top = lambda x: .72 + .22 * math.sin(x * 1.7 + 1) + .1 * math.sin(x * 4)
    grid(b, -3.1, 3.1, -1.0, 1.0, lambda x, y: max(-.1, top(x) * (1 - (abs(y) / 1.02) ** 1.7) * min(1, (3.1 - abs(x)) * 1.6) - .04), 'cobble', 20, 9)
    for i in range(70): x, y = q.uniform(-3.0, 3.0), q.uniform(-.95, .95); z = top(x) * (1 - (abs(y) / 1.02) ** 1.7) * min(1, (3.1 - abs(x)) * 1.6); rock(b, (x, y, max(.03, z)), q.uniform(.08, .16), i, (1.2, 1, .8), 'granite', 6, 4)
    for i in range(6): x = -2.5 + i; h = top(x) * .8; B.append(box(x, 0, h / 2 - .1, .52, .42, h / 2 + .1)); B.append(box(x, 0, h * .25 - .1, .52, .8, h * .25 + .1))
    s.put(b, 'stones', 'fixed', 'rock', B); b = MB(); M = T(-1.6, .1, .78, rz=8) @ T(rx=24); ybox(b, -1.1, 1.1, -.5, .5, 0, .07, 'planks', M); [ybox(b, -1.1, 1.1, y - .03, y + .03, .07, .42, 'oldcut', M) for y in (-.5, .5)]; [b.tube([(x, -.72, .0), (x, .72, .0)], .04, 'iron', 6, M=M) for x in (.1,)]
    for sg in (-1, 1): K = M @ T(.1, sg * .72, 0, rx=90); b.tube([(math.cos(a) * .48, math.sin(a) * .48, 0) for a in np.linspace(0, 6.283, 21)], .035, 'oldcut', 6, M=K); [b.tube([(0, 0, 0), (math.cos(a) * .47, math.sin(a) * .47, 0)], .02, 'oldcut', 5, M=K) for a in np.linspace(0, 6.283, 9)[:-1]]
    s.put(b, 'cart', 'panel', 'wood', [mbox(M, (0, 0, .2), (1.1, .52, .24))], hp=90); goods(s, 'bar', [('barrel', 1.2, -.35, .5, 1), ('barrel', 1.95, -.1, .48, 2)], False); sofa(s, 'sofa', 2.3, .55, .22, 14, 1.6); b = MB(); [strut(b, p, r_, .22, .04, 'planks') for p, r_ in (((-.4, -.9, .1), (1.5, .3, 1.25)), ((.2, .9, .1), (.7, -.7, 1.3)), ((2.9, -.9, .05), (1.2, .1, 1.1)))]; s.put(b, 'boards', 'panel', 'wood', [box(.6, 0, .9, .8, .3, .2)], hp=25); return s
def chunk(b, c, d, mat, r, q, jag=.22):
    """A broken piece: a block whose corners have been knocked about. Twelve triangles."""
    L = T(*c) @ Euler([rad(a) for a in r]).to_matrix().to_4x4(); P = [[(sx * (1 - q.random() * jag * (2.2 if q.random() < .3 else 1))) * d[0] / 2, (sy * (1 - q.random() * jag)) * d[1] / 2, (sz * (1 - q.random() * jag * .8)) * d[2] / 2] for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]; o = q.random(), q.random()
    F = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]; ax = [(0, 1), (0, 1), (0, 2), (0, 2), (1, 2), (1, 2)]; b.add([(L @ V(p))[:] for p in P], F, [[(P[k][a] + o[0], P[k][e] + o[1]) for k in f] for f, (a, e) in zip(F, ax)], mat, False)
def kasa(name, seed, R, n):
    """Heap of what fell off a house: uneven, thinning out into the street, the big lumps at the bottom, most pieces half buried."""
    s = town(name); q = random.Random(seed); b = MB(); edge = lambda a: 1 + .13 * math.sin(a * 2 + seed) + .09 * math.sin(a * 3 + seed * 1.7) + .06 * math.sin(a * 5 + seed)
    def f(x, y): d = math.hypot(x / R, y / (R * .72)) / edge(math.atan2(y / .72, x)); return R * .44 * max(0, 1 - d) ** 1.15 * (1 + .22 * nz(x * 1.7 + seed, y * 1.7)) + (.035 + .05 * nz(x * 4, y * 4 + seed)) * max(0, min(1, (1.12 - d) * 5)) - .06 * max(0, min(1, (d - 1.0) * 8))
    N, K = 26, 8; V_ = [(0, 0, f(0, 0))] + [(math.cos(a) * r_ * edge(a) * R, math.sin(a) * r_ * edge(a) * R * .72, 0) for r_ in (.16, .32, .48, .64, .79, .92, 1.03, 1.13) for a in [k * 6.28318 / N + r_ * .4 for k in range(N)]]; V_ = [(x, y, f(x, y)) for x, y, _ in V_]
    F = [(0, 1 + k, 1 + (k + 1) % N) for k in range(N)] + [(1 + i * N + k, 1 + (i + 1) * N + k, 1 + (i + 1) * N + (k + 1) % N, 1 + i * N + (k + 1) % N) for i in range(K - 1) for k in range(N)]; b.add(V_, F, [[(V_[k][0], V_[k][1]) for k in t] for t in F], 'sora', True)
    kinds = ['brick'] * 5 + ['clinker'] * 2 + ['renderdark', 'renderdark', 'soot', 'greyl', 'granite']
    for i in range(n):
        a = q.uniform(0, 6.283); r_ = math.sqrt(q.random()) * 1.02 if i % 6 else q.uniform(1.0, 1.32); x, y = math.cos(a) * r_ * edge(a) * R, math.sin(a) * r_ * edge(a) * R * .72; m = q.choice(kinds); z = f(x, y) if r_ < 1.05 else 0
        if m in ('brick', 'clinker'): d = (.25 * q.choice([1, 1, .55, .4]), .12, .07)
        else: k = q.uniform(.1, .2) + (.16 * q.random() if .55 < r_ < 1.05 else 0); d = (k * q.uniform(1, 1.6), k, k * q.uniform(.45, .8))
        chunk(b, (x, y, z + d[2] * (q.uniform(-.1, .28) if r_ < 1.05 else .42)), d, m, (q.uniform(-28, 28), q.uniform(-28, 28), q.uniform(0, 360)) if r_ < 1.05 else (q.uniform(-5, 5), q.uniform(-5, 5), q.uniform(0, 360)), q)
    for i in range(1 if R < 2 else 3):  # lumps of wall, still in one piece, plaster on one side
        a = seed + 2.2 * i; x, y = math.cos(a) * R * .55, math.sin(a) * R * .4; M = T(x, y, f(x, y) + .06, rz=math.degrees(a) + 80 + 20 * i) @ T(rx=[-24, 32, 18][i], ry=[8, -12, 15][i]); w, h = [(.95, .6), (.75, .55), (1.1, .5)][i]
        for k in range(4): u = -w / 2 + w * (k + .5) / 4; hh = h * q.uniform(.7, 1.1); b.box((u, 0, q.uniform(-.05, .05)), (w / 4 + .004, .26, hh), 'brick', M=M); b.box((u, -.145, q.uniform(-.03, .05)), (w / 4 + .004, .03, hh * q.uniform(.6, .95)), ('ochrel', 'rosel', 'greyl')[(i + seed) % 3], M=M)
    a = seed * 1.3; x, y = math.cos(a) * R * .5, math.sin(a) * R * .34; M = T(x, y, f(x, y) + .1, rz=math.degrees(a)) @ T(ry=14); grid(b, -.62, .62, -.4, .4, lambda u, v: .16 * math.sin(u * 2.6) + .05 * math.sin(v * 5 + u), 'rust', 6, 3, M=M); grid(b, -.62, .62, -.4, .4, lambda u, v: .16 * math.sin(u * 2.6) + .05 * math.sin(v * 5 + u) - .006, 'rust', 6, 3, True, M=M)  # bent roof plate
    for i in range(2 if R < 2 else 4): a = seed + i * 1.9; p = (math.cos(a) * R * .92, math.sin(a) * R * .62); t = (-math.cos(a) * R * .1, -math.sin(a) * R * .12); strut(b, (*p, f(*p) + .02), (*t, f(*t) + .1 + .16 * (i % 2)), q.uniform(.09, .16), q.uniform(.1, .18), ('oldcut', 'char', 'planks', 'char')[i])
    s.put(b, 'heap', 'fixed', 'rock', [box(0, 0, R * .08 - .05, R * .8, R * .5, R * .09), box(0, 0, R * .2 - .05, R * .55, R * .35, R * .13), box(0, 0, R * .3 - .02, R * .3, R * .18, R * .1)]); return s
def kasa1(): return kasa('kasa1', 3, 1.8, 62)
def kasa2(): return kasa('kasa2', 8, 2.9, 120)
def suihkukaivo():
    """Fountain of the market square: an eight-sided granite basin with a pillar in the middle."""
    s = town('suihkukaivo'); b = MB(); P = lambda r, z: [(r * math.cos(rad(22.5 + k * 45)), r * math.sin(rad(22.5 + k * 45)), z) for k in range(8)]; b.loft([P(3.1, -.2), P(3.1, .2), P(2.75, .2), P(2.7, .82), P(2.85, .86), P(2.85, 1.0), P(2.4, 1.0), P(2.4, .25)], 'granite', False, False); V = P(2.4, .25); b.add(V, [tuple(range(8))], [[(p[0], p[1]) for p in V]], 'stone', False); b.lathe([(.6, .2), (.6, .5), (.42, .6), (.36, 1.5), (.5, 1.6), (1.15, 1.75), (1.25, 1.88), (1.1, 1.9), (.4, 1.8), (.3, 1.85), (.24, 2.6), (.4, 2.7), (.3, 2.85), (.12, 3.2), (.16, 3.32), (0, 3.45)], 'granite', 20)
    o = []; [o.append(mbox(T(rz=45 * k), (0, -2.45, .4), (1.12, .22, .6))) for k in range(8)]; s.put(b, 'f', 'fixed', 'rock', [*o, box(0, 0, 1.4, .45, .45, 1.6), box(0, 0, 0, 2.3, 2.3, .24)]); return s
def pyora():
    s = town('pyora'); b = MB(); M = T(0, 0, 0, rx=-10); ring = lambda x: b.tube([(x + math.cos(a) * .33, 0, .35 + math.sin(a) * .33) for a in np.linspace(0, 6.283, 21)], .017, 'rubber', 6, M=M)
    for x in (-.52, .52): ring(x); [b.tube([(x, 0, .35), (x + math.cos(a) * .33, 0, .35 + math.sin(a) * .33)], .003, 'steel', 3, caps=False, M=M) for a in np.linspace(0, 6.283, 13)[:-1]]
    [b.tube([(p[0], 0, p[1]), (q[0], 0, q[1])], .015, 'iron', 6, M=M) for p, q in (((-.52, .35), (-.14, .86)), ((-.52, .35), (-.06, .33)), ((-.06, .33), (-.18, .92)), ((-.06, .33), (.36, .78)), ((-.14, .8), (.36, .84)), ((.52, .35), (.33, .98)))]; b.box((-.19, 0, .96), (.25, .15, .06), 'leather', ch=.02, M=M); b.tube([(.2, -.26, .98), (.31, -.2, 1.03), (.33, 0, 1.0), (.31, .2, 1.03), (.2, .26, .98)], .012, 'steel', 6, M=M); b.lathe([(0, -.02), (.09, -.02), (.09, .02), (0, .02)], 'steel', 12, M=M @ T(-.06, 0, .33, rx=90)); s.put(b, 'b', 'panel', 'steel', [mbox(M, (0, 0, .5), (.8, .08, .5))], ghost=True, hp=10); return s
MAKERS = [lyhty, mainos, penkki2, pollari, kioski, ratikka, barrikadi, kasa1, kasa2, suihkukaivo, pyora]
if __name__ == '__main__': main('katu', MAKERS)
