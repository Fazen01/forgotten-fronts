"""Small things for the open land round the golden hill: stacks and sheaves of straw, field huts, woven fences, stumps of old brick walls, silk of supply parachutes, lean-tos, footbridges, ladders at the toddy palms.
Run: FF_SUMMER=1 tools/blender/build.sh burmaleiri.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from burmamylly import *
from cases import boxes_uk, boxes_jp
ST = 'olkih'
def b_olki():
    """Stack of rice straw round a pole."""
    s = Set('b_olki'); b = MB(); q = random.Random(3); P = [(1.25, -.1), (1.42, .35), (1.62, 1.0), (1.66, 1.5), (1.45, 2.0), (1.02, 2.55), (.52, 3.0), (.12, 3.25)]; n = 18; rings = []
    for k, (r, z) in enumerate(P): rings.append([(r * (1 + .05 * nz(math.cos(a) * 2 + k * .4, math.sin(a) * 2)) * math.cos(a), r * (1 + .05 * nz(math.cos(a) * 2 + k * .4, math.sin(a) * 2)) * math.sin(a), z + .04 * nz(math.sin(a) * 3, k)) for a in [2 * math.pi * i / n for i in range(n)]])
    v = [p for r in rings for p in r]; F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(P) - 1) for i in range(n)]; L = [0]; [L.append(L[-1] + math.dist(P[k], P[k + 1])) for k in range(len(P) - 1)]; uv = lambda c: (c % n / n * 9, L[c // n]); b.add(v, F, [[(uv(c)[0] + (9 if (f[1] % n == 0 and c % n == 0) else 0), uv(c)[1]) for c in f] for f in F], ST, True)
    for i in range(26): a = 2 * math.pi * i / 26 + q.uniform(-.1, .1); r = 1.66; z = 1.42 + q.uniform(-.1, .1); w = .16; g = [((r + d) * math.cos(a + o), (r + d) * math.sin(a + o), z - e) for o, d, e in ((-w, .0, 0), (w, .0, 0), (w * .7, .10, .42), (-w * .8, .10, .34))]; b.add(g, [(3, 2, 1, 0)], [[(.1, .4), (.4, .4), (.5, 0), (0, 0)]], ST, False)
    b.tube([(0, 0, 3.1), (.03, 0, 3.9)], .045, BP, 6); s.put(b, 'a', 'wall', 'hay', [box(0, 0, .9, 1.42, .9, .95), box(0, 0, .9, .9, 1.42, .95), box(0, 0, 2.3, .75, .75, .5)], hp=600); return s
def b_lyhteet():
    """Sheaves of rice, stood together to dry."""
    s = Set('b_lyhteet'); b = MB(); q = random.Random(5)
    for x, y, rx, ry in ((-.62, -.22, 8, 12), (-.55, .30, -10, 9), (0, -.28, 11, 0), (.05, .27, -11, -3), (.62, -.2, 9, -12), (.58, .28, -9, -10)):
        M = T(x, y, 0, rx=-rx, ry=ry); h = q.uniform(.98, 1.14); b.lathe([(.27, -.03), (.22, .28), (.13, .62), (.14, .66), (.21, .82), (.28, h)], ST, 9, M); b.lathe([(.28, h), (.12, h - .10), (0, h - .12)], 'husk', 9, M); b.lathe([(.142, .60), (.15, .64), (.142, .68)], BW, 9, M)
    s.put(b, 'a', 'panel', 'hay', [box(0, 0, .5, .85, .48, .5)], hp=70); return s
def b_koju():
    """Hut in the fields where the watchman sits: a low floor of bamboo under a roof of straw, one woven wall."""
    s = Set('b_koju'); s.sky = lambda p: .8 if p[2] > .3 and abs(p[0]) < 1.6 and abs(p[1]) < 1.3 else .6; F = .42; HX, HY, H = 1.5, 1.2, 2.05; b = MB(); B = [box(0, 0, F - .05, HX + .1, HY + .1, .05)]; [ybox(b, -HX - .1, HX + .1, y - .05, y + .05, F - .18, F - .07, GWD, ch=0, grain=0) for y in (-1.1, 0, 1.1)]; pboards(b, -HX - .1, HX + .1, -HY - .1, HY + .1, F, 'y', BD); s.put(b, 'fl', 'fixed', 'wood', B)
    b = MB(); B = []; [(b.tube(rise_(x, y, -.4, H + .3), .06, BP, 7), B.append(box(x, y, H / 2, .07, .07, H / 2))) for x in (-HX, HX) for y in (-HY, HY)]; s.put(b, 'po', 'beam', 'wood', B, hp=240); thatch(s, 'r', HX, HY, H + .28, 1.1, .6, .5, 2)
    b = MB(); quad(b, [(-HX, HY + .02, F), (HX, HY + .02, F), (HX, HY + .02, F + 1.15), (-HX, HY + .02, F + 1.15)], BW); quad(b, [(HX, HY - .02, F), (-HX, HY - .02, F), (-HX, HY - .02, F + 1.15), (HX, HY - .02, F + 1.15)], BW); b.tube([(-HX, HY, F + 1.16), (HX, HY, F + 1.16)], .035, BP, 6); s.put(b, 'w', 'wall', 'wood', [box(0, HY, F + .58, HX, .03, .58)], hp=40); jars(s, 'ja', [(1.1, .8, .20, .42, 'terrab')], F); mat_(s, 'm', -.6, -.1, F, 88); return s
def fencew(name, tops, seed):
    """Three metres of woven bamboo between poles."""
    s = Set(name); b = MB(); q = random.Random(seed); n = len(tops) - 1; X = [-1.5 + 3 * i / n for i in range(n + 1)]
    for i in range(n): a, e = X[i], X[i + 1]; g = [(a, -.02, -.1), (e, -.02, -.1), (e, -.02, tops[i + 1]), (a, -.02, tops[i])]; uv = [(p[0], p[2]) for p in g]; b.add(g, [(0, 1, 2, 3)], [uv], BW, False); g = [(x, .02, z) for x, _, z in g]; b.add(g, [(3, 2, 1, 0)], [uv[::-1]], BW, False); b.tube([(a, 0, tops[i]), (e, 0, tops[i + 1])], .028, BP, 5)
    [b.tube([(x, .05, -.35), (x + q.uniform(-.03, .03), .05, t + q.uniform(.06, .22))], .038, BP, 6) for x, t in zip(X[::2] if n > 3 else X, tops[::2] if n > 3 else tops)]; b.tube([(-1.5, -.045, .45), (1.5, -.045, .47)], .025, BP, 5); m = sum(tops) / len(tops); s.put(b, 'a', 'panel', 'wood', [box(0, 0, m / 2, 1.5, .04, m / 2)], hp=34); return s
def b_aidake_a(): return fencew('b_aidake_a', (1.22, 1.26, 1.2, 1.24, 1.21), 1)
def b_aidake_b(): return fencew('b_aidake_b', (1.24, 1.18, .82, .60, 1.05), 2)
def ruin(b, M, L, H, th=.46, seed=0, c=.27):
    """Stump of a brick wall along x: its top is broken in steps of whole bricks. H(t): height along it."""
    q = random.Random(seed); n = max(3, round(L / c)); X = [L * i / n for i in range(n + 1)]; Z = [max(.16, round((H((i + .5) / n) + q.uniform(-.10, .10)) / .085) * .085) for i in range(n)]; t = th / 2; lo = -.35; BX = []
    for i in range(n):
        a, e, z = X[i], X[i + 1], Z[i]
        for sg in (-1, 1): g = [(a, sg * t, lo), (e, sg * t, lo), (e, sg * t, z), (a, sg * t, z)]; quad(b, g if sg < 0 else g[::-1], BR, M, [(p[0], p[2]) for p in (g if sg < 0 else g[::-1])], .45)
        g = [(a, -t, z), (e, -t, z), (e, t, z), (a, t, z)]; quad(b, g, BR, M, [(p[0], p[1]) for p in g], 1)
    for i in range(n + 1):
        l, r = (Z[i - 1] if i else lo), (Z[i] if i < n else lo); x = X[i]
        if abs(l - r) < .01: continue
        lo_, hi = min(l, r), max(l, r); g = [(x, -t, lo_), (x, t, lo_), (x, t, hi), (x, -t, hi)]; g = g if l > r else g[::-1]; quad(b, g, BR, M, [(p[1], p[2]) for p in g], .45)
    k = max(1, round(L / .9))
    for i in range(k): j0, j1 = round(n * i / k), round(n * (i + 1) / k); z = sum(Z[j0:j1]) / max(1, j1 - j0); BX.append(mbox(M, ((X[j0] + X[j1]) / 2, 0, z / 2), ((X[j1] - X[j0]) / 2, t, z / 2)))
    return BX
def bricks(b, L, seed=0):
    q = random.Random(seed); [b.box((x, y, z), (.27, .14, .075), BR, (q.uniform(-16, 16), q.uniform(-14, 14), q.uniform(0, 180)), ch=.008, grain=0) for x, y, z in L]
def b_raunio_a():
    """Corner of a shrine of which only the foot is left."""
    s = Set('b_raunio_a'); b = MB(); B = ruin(b, T(-1.6, -1.2), 3.4, lambda t: 1.55 - 1.05 * t + .12 * math.sin(t * 9), seed=4); B += ruin(b, T(-1.37, -1.43, 0, rz=90), 2.9, lambda t: 1.50 - .55 * t - .5 * max(0, t - .6), seed=6); bricks(b, [(.9, -.55, .04), (1.3, -.7, .05), (1.1, -.62, .12), (-.7, .3, .04), (-.55, .75, .05), (1.75, -1.75, .04), (-1.95, 1.2, .04)], 3); s.put(b, 'a', 'fixed', 'rock', B); return s
def b_raunio_b():
    """Four metres of an old wall, broken low in the middle."""
    s = Set('b_raunio_b'); b = MB(); B = ruin(b, T(-2.0, 0), 4.0, lambda t: .62 + .62 * abs(2 * t - 1.1) ** 1.6 + .08 * math.sin(t * 17), seed=9, th=.5); bricks(b, [(.1, -.5, .04), (.35, -.62, .05), (-.3, .52, .04), (.2, -.55, .12), (1.2, .55, .04)], 5); s.put(b, 'a', 'fixed', 'rock', B); return s
def b_raunio_c():
    """Square foot of a small pagoda that has gone, with its steps."""
    s = Set('b_raunio_c'); b = MB(); B = []
    for h, r in ((.32, 1.55), (.62, 1.22), (.95, .9)):
        z0 = h - .32 if h > .32 else -.3
        for k in range(4): M = T(rz=90 * k); g = [(-r, -r, z0), (r, -r, z0), (r, -r, h), (-r, -r, h)]; quad(b, g, BR, M, [(p[0], p[2]) for p in g], .6)
        quad(b, [(-r, -r, h), (r, -r, h), (r, r, h), (-r, r, h)], BR, None, None, .8); B.append(box(0, 0, h / 2, r, r, h / 2))
    M = T(-.62, -.35, .95, rz=8); B2 = ruin(b, M, 1.2, lambda t: .75 - .6 * t, .62, 11); void = B2; bricks(b, [(.35, -.4, .99), (.45, .3, .99), (1.35, -.9, .66), (1.9, .4, .04), (1.8, 1.1, .05), (-1.9, -1.0, .04)], 7); b.lathe([(.42, .94), (.44, 1.05), (.36, 1.2), (.30, 1.45), (.16, 1.62), (0, 1.66)], BR, 11, T(.2, .15, 0, ry=6)); B.append(box(-.05, -.1, 1.2, .55, .5, .28)); s.put(b, 'a', 'fixed', 'rock', B); return s
def b_raunio_d():
    """Pile of fallen brick."""
    s = Set('b_raunio_d'); b = MB(); q = random.Random(12); grid(b, -1.5, 1.5, -1.1, 1.1, lambda x, y: -.08 + .62 * max(0, 1 - math.hypot(x / 1.45, y / 1.05)) ** .8 + .05 * nz(x * 3, y * 3), BR, 14, 10); bricks(b, [(q.uniform(-1.1, 1.1), y, .52 * max(0, 1 - math.hypot(0, y / 1.05)) * .8 + .02) for y in [q.uniform(-.8, .8) for _ in range(20)]], 13); s.put(b, 'a', 'fixed', 'rock', [box(0, 0, .15, 1.1, .8, .2), box(0, 0, .38, .55, .4, .12)]); return s
def canopy(name, mats, seed):
    """Silk of a supply parachute stretched over bamboo: twelve strips, hollow between the lines. One walks below it."""
    s = Set(name); s.sky = .75; b = MB(); q = random.Random(seed); n = 12; R0 = 3.3; top, edge = 3.35, 2.15; m = 4; h = lambda r, a: edge + (top - edge) * (1 - r) ** 1.35
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; v, uv = [], []
        for j in range(m + 1):
            r = max(.02, j / m)
            for k in range(4): t = k / 3; a = a0 + (a1 - a0) * t; dip = .20 * r * math.sin(math.pi * t); rr = R0 * r * (1 - .05 * math.sin(math.pi * t) * (j == m)); v.append((rr * math.cos(a), rr * math.sin(a), h(r, a) - dip + (.10 * math.sin(math.pi * t) if j == m else 0))); uv.append((t * 1.4 * r + i * 1.7, r * 3))
        F = [(j * 4 + k, j * 4 + k + 1, (j + 1) * 4 + k + 1, (j + 1) * 4 + k) for j in range(m) for k in range(3)]; mt = mats[i % len(mats)]; b.add(v, [f[::-1] for f in F], [[uv[c] for c in f[::-1]] for f in F], mt, True); b.add([(x, y, z - .02) for x, y, z in v], F, [[uv[c] for c in f] for f in F], mt, True)
    s.put(b, 'k', 'roof', 'wood', [box(0, 0, 2.95, 1.6, 1.6, .05)], ghost=True, hp=30); b = MB(); B = [box(0, 0, top / 2, .06, .06, top / 2)]; b.tube(rise_(0, 0, -.3, top + .12), .055, BP, 7)
    for i in range(6): a = 2 * math.pi * (2 * i) / n; x, y = R0 * math.cos(a), R0 * math.sin(a); b.tube(rise_(x, y, -.3, edge + .10), .042, BP, 6); B.append(box(x, y, edge / 2, .05, .05, edge / 2)); b.tube([(x, y, edge), (x * 1.32, y * 1.32, -.05)], .012, 'clothw', 4, caps=False)
    s.put(b, 'po', 'beam', 'wood', B, hp=160); return s
def b_varjokatos_a(): return canopy('b_varjokatos_a', ('clothw',), 1)
def b_varjokatos_b(): return canopy('b_varjokatos_b', ('orangef', 'orangef', 'clothw'), 2)
def b_varjomaa():
    """Parachute that lies in folds on the ground, its lines and the basket it brought."""
    s = Set('b_varjomaa'); b = MB(); f = lambda x, y: max(-.06, (.10 + .20 * abs(math.sin(x * 2.3 + 1.4 * math.sin(y * 1.7))) * (.6 + .4 * nz(x * 1.3, y * 1.3)) + .14 * nz(x * 2.6, y * 2.1)) * min(1, (1 - math.hypot(x / 2.6, y / 1.9)) * 4) - .02); n, m = 26, 20; X = [-2.6 + 5.2 * i / n for i in range(n + 1)]; Y = [-1.9 + 3.8 * j / m for j in range(m + 1)]; v = [(x, y, f(x, y)) for y in Y for x in X]
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n) if math.hypot((X[i] + .1) / 2.6, (Y[j] + .1) / 1.9) < 1.02]; b.add(v, F, [[(v[c][0] * .8, v[c][1] * .8) for c in g] for g in F], 'clothw', True); [b.tube([(1.8, -.9 + .3 * i, .08), (2.7, -.3 + .1 * i, .06), (3.5, .05 * i, .22)], .010, 'clothw', 4, caps=False) for i in range(7)]; s.put(b, 'a', 'fixed', 'wood', [box(0, 0, -.1, 1.2, .8, .06)], ghost=True)
    b = MB(); kori(b, 3.75, .1, 0, .42, .75, None, None, .06); b.tube([(3.75, .1, .77), (3.75, .1, .80)], .40, BD, 12); [b.tube([(3.75 + .43 * math.cos(a), .1 + .43 * math.sin(a), 0), (3.75, .1, .84)], .014, 'clothw', 4) for a in (0, 1.57, 3.14, 4.71)]; s.put(b, 'k', 'panel', 'wood', [box(3.75, .1, .4, .4, .4, .4)], hp=40); return s
def b_pudotus():
    """What fell from the sky: long steel containers and baskets, one open."""
    s = Set('b_pudotus'); b = MB(); B = []
    for x, y, z, rz in ((-.35, -.32, .24, 4), (-.3, .26, .24, -3), (-.32, -.03, .66, 1)):
        M = T(x, y, z, rz=rz) @ T(ry=90); b.lathe([(0, -.95), (.20, -.95), (.24, -.90), (.24, -.35), (.255, -.34), (.255, -.30), (.24, -.29), (.24, .29), (.255, .30), (.255, .34), (.24, .35), (.24, .90), (.20, .95), (0, .95)], GR_, 14, M); B.append(mbox(T(x, y, z, rz=rz), (0, 0, 0), (.95, .22, .22)))
    kori(b, 1.35, -.2, 0, .36, .62, None, None, .06); kori(b, 1.25, .55, 0, .33, .5, 'husk', None, .06); B += [box(1.35, -.2, .31, .32, .32, .31), box(1.25, .55, .25, .30, .30, .25)]; s.put(b, 'a', 'panel', 'steel', B, hp=220); return s
def b_katos():
    """Lean-to of the soldiers: a slope of palm straw on bamboo, a low bed of poles below it."""
    s = Set('b_katos'); s.sky = .8; X, D = 1.9, 2.3; zf, zb = 2.2, .55; b = MB(); B = []; [(b.tube(rise_(x, 0, -.35, zf + .05), .055, BP, 7), B.append(box(x, 0, zf / 2, .06, .06, zf / 2))) for x in (-X, 0, X)]; [(b.tube(rise_(x, D, -.35, zb + .05), .05, BP, 7), B.append(box(x, D, zb / 2, .06, .06, zb / 2))) for x in (-X, X)]; b.tube([(-X - .3, 0, zf), (X + .3, 0, zf)], .05, BP, 6); b.tube([(-X - .3, D, zb), (X + .3, D, zb)], .05, BP, 6); s.put(b, 'po', 'beam', 'wood', B, hp=180); q = random.Random(4)
    for i in range(2):
        b = MB(); a, e = -X - .35 + (X + .35) * i, -X - .35 + (X + .35) * (i + 1); y0, y1 = -.55, D + .35; f = lambda y: zf + (zb - zf) * y / D + .06; sl = math.hypot(y1 - y0, f(y0) - f(y1)); g = [(a, y0, f(y0) + .12), (e, y0, f(y0) + .12), (e, y1, f(y1) + .12), (a, y1, f(y1) + .12)]; quad(b, g, ST, None, [(a, sl), (e, sl), (e, 0), (a, 0)], .9); quad(b, [(x, y, z - .12) for x, y, z in g[::-1]], BD, None, [(a, 0), (e, 0), (e, sl), (a, sl)], .9); quad(b, [(a, y0, f(y0)), (e, y0, f(y0)), (e, y0, f(y0) + .12), (a, y0, f(y0) + .12)], ST); quad(b, [(e, y1, f(y1)), (a, y1, f(y1)), (a, y1, f(y1) + .12), (e, y1, f(y1) + .12)], ST)
        for x, sg in ((a, -1), (e, 1)): h_ = [(x, y0, f(y0)), (x, y0, f(y0) + .12), (x, y1, f(y1) + .12), (x, y1, f(y1))]; quad(b, h_ if sg < 0 else h_[::-1], ST) if (i == 0) == (sg < 0) else None
        for k in range(6): x0 = a + (e - a) * k / 6; x1 = a + (e - a) * (k + 1) / 6; d = q.uniform(.08, .22); g = [(x0, y0 - .01, f(y0) + .1), (x1, y0 - .01, f(y0) + .1), (x1 - .06, y0 - .04, f(y0) - d), (x0 + .08, y0 - .04, f(y0) - d * .7)]; b.add(g, [(3, 2, 1, 0)], [[(x0, 0), (x1, 0), (x1, .3), (x0, .3)]], ST, False); b.add([(x, y + .02, z) for x, y, z in g], [(0, 1, 2, 3)], [[(x0, .3), (x1, .3), (x1, 0), (x0, 0)]], ST, False)
        s.put(b, f'r{i}', 'roof', 'wood', [mbox(T((a + e) / 2, (y0 + y1) / 2, (f(y0) + f(y1)) / 2 + .06, rx=math.degrees(math.atan2(f(y1) - f(y0), y1 - y0))), (0, 0, 0), ((e - a) / 2, sl / 2, .06))], hp=50)
    b = MB(); [b.tube([(-X + .1, .75 + .11 * i, .34 + .012 * (i % 2)), (X - .1, .75 + .11 * i, .34 + .012 * (i % 3))], .045, BP, 5) for i in range(12)]; [b.tube([(x, .72, .28), (x, 2.0, .28)], .05, GWD, 5) for x in (-1.5, 0, 1.5)]; s.put(b, 'bed', 'panel', 'wood', [box(0, 1.35, .22, X - .1, .66, .17)], hp=80); mat_(s, 'm0', -.9, 1.35, .39, 90); return s
def b_porras_p():
    """Five planks over a ditch, with a rail of bamboo on one side."""
    s = Set('b_porras_p', ground=False); b = MB(); L = 3.0; [b.tube([(-L - .3, y, -.10), (0, y, -.06), (L + .3, y, -.10)], .10, GWD, 7) for y in (-.5, .5)]; q = random.Random(2); n = 26
    for i in range(n): x = -L + 2 * L * (i + .5) / n; ybox(b, x - .108, x + .108, -.78 - q.uniform(0, .08), .78 + q.uniform(0, .08), .03, .08, DK, ch=0, grain=1)
    s.put(b, 'a', 'fixed', 'wood', [box(0, 0, .02, L, .8, .06)]); b = MB(); [b.tube([(x, .74, -.5), (x, .76, 1.0)], .035, BP, 6) for x in (-2.6, 0, 2.6)]; b.tube([(-2.8, .75, .92), (2.8, .75, .94)], .03, BP, 6); s.put(b, 'r', 'panel', 'wood', [box(0, .75, .5, 2.8, .035, .45)], hp=18); return s
def b_tikkaat():
    """Ladder of one long bamboo that leans on a toddy palm, and the pots of the man who climbs it for the juice. The palm stands at 0, 0."""
    s = Set('b_tikkaat'); b = MB(); H = 9.2; [b.tube([(-.95 + sg * .02, sg * .24, -.2), (-.62, sg * .20, H * .5), (-.30, sg * .15, H)], [.045, .04, .03], BP, 6) for sg in (-1, 1)]; at = lambda z: -.95 + .65 * z / H; [b.tube([(at(z), -.27, z), (at(z), .27, z)], .022, BP, 5) for z in [.35 + .42 * i for i in range(21)]]; s.put(b, 'a', 'wall', 'wood', [mbox(T(-.62, 0, H / 2, ry=math.degrees(math.atan2(.65, H))), (0, 0, 0), (.04, .25, H / 2))], hp=60)
    b = MB(); [b.lathe([(0, 0), (.13, .02), (.19, .14), (.17, .26), (.09, .32), (.11, .36), (.09, .36), (.07, .32)], 'black_b', 10, T(x, y, z)) for x, y, z in ((-1.2, .7, 0), (-.9, .95, 0), (-1.4, 1.05, 0), (-1.05, 1.3, 0))]; b.tube([(-1.6, .6, .5), (-.6, 1.5, .52)], .03, BP, 5); s.put(b, 'k', 'panel', 'wood', [box(-1.15, 1.0, .18, .36, .4, .18)], hp=12); return s
def b_laatikot_uk(): return boxes_uk('b_laatikot_uk')
def b_laatikot_jp(): return boxes_jp('b_laatikot_jp')
ALL = [b_laatikot_uk, b_laatikot_jp, b_olki, b_lyhteet, b_koju, b_aidake_a, b_aidake_b, b_raunio_a, b_raunio_b, b_raunio_c, b_raunio_d, b_varjokatos_a, b_varjokatos_b, b_varjomaa, b_pudotus, b_katos, b_porras_p, b_tikkaat]
if __name__ == '__main__': main('burmaleiri', ALL)
