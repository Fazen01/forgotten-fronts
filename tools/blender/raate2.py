"""More things of the winter road map: ice sawn out of the lake, the frozen falls with a way behind them, granite, the trestle bridge over the gorge, and what is left of the column.
Run: tools/blender/build.sh raate2.py <names>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from raate import *
from raate import trunk, tbox, ring_, stripes
from war44 import cannon, gunwheel
import wrecks
# ------------------------------------------------------------------ ice
def iceblock(b, c, d, rz=0, tilt=(0, 0), q=None, snow=.05, M=None):
    """One block as the saw left it: clear sides, corners knocked off, a little snow on top. c = middle of its foot."""
    q = q or random.Random(int(c[0] * 97 + c[1] * 31 + c[2] * 11)); A = (M or I4) @ T(*c, *tilt, rz + q.uniform(-1.5, 1.5)); w, e, h = d; b.box((0, 0, h / 2), (w, e, h), 'sahajaa', ch=.022, M=A, grain=0)
    if snow and not any(tilt): pillow(b, -w / 2 - .015, w / 2 + .015, -e / 2 - .015, e / 2 + .015, h - .004, snow, M=A, seed=int(c[0] * 13 + c[1] * 7))
def icepile(name, L, D, seed, high, loose=5, cloth=False):
    """Blocks put down by tired men, not masons: sizes differ, nothing lies in line, the pile is higher at one end. Sawdust between them against the thaw, and a winter's snow over everything.
    high(x) = how many courses lie there, x from -1 to 1."""
    s = Set(name); q = random.Random(seed); parts = max(1, round(L / 2)); P = [[] for _ in range(parts)]; tops = []; H = .4
    for r in range(3):
        x = -L / 2 + q.uniform(0, .25)
        while x < L / 2 - .3:
            w = q.choice((.62, .8, .8, 1.0, 1.15)) * q.uniform(.94, 1.06); y = -D / 2 + q.uniform(0, .12); c = x + w / 2
            while y < D / 2 - .25:
                d = q.uniform(.5, .66); h = H + q.uniform(-.05, .05); lv = high(c / (L / 2)) - .55 * abs((y + d / 2) / (D / 2)) ** 3
                if r < lv and (r == 0 or q.random() < .9): P[min(parts - 1, max(0, int((c + L / 2) / L * parts)))].append((c + q.uniform(-.06, .06), y + d / 2 + q.uniform(-.05, .05), r * H + (q.uniform(-.01, .015) if r else -.04), w * .97, d * .96, h, q.uniform(-7, 7), r + 1 >= lv))
                y += d + q.uniform(.0, .07)
            x += w + q.uniform(.0, .10)
    f = lambda X, Y: -.1 + (.26 + .1 * nz(X * 1.3 + seed, Y * 1.6)) * max(0, 1 - max(abs(X) / (L / 2 + .75), abs(Y) / (D / 2 + .75)) ** 4) ** .7; b = MB(); grid(b, -L / 2 - .8, L / 2 + .8, -D / 2 - .8, D / 2 + .8, f, 'snowcap', round(L / .3) + 5, round(D / .3) + 5)
    for _ in range(loose): a_ = q.uniform(0, 6.28); x, y = math.cos(a_) * (L / 2 + .45), math.sin(a_) * (D / 2 + .5); k = q.uniform(.12, .34); iceblock(b, (x, y, -.02), (k * 1.6, k, k * .9), q.uniform(0, 180), (q.uniform(-25, 25), q.uniform(-25, 25)), q)
    s.put(b, 'foot', 'fixed', 'ice', [box(0, 0, -.1, L / 2, D / 2, .14)])
    for i, l in enumerate(P):
        if not l: continue
        b = MB(); B = []
        for x, y, z, w, d, h, rz, up in l:
            iceblock(b, (x, y, z), (w, d, h), rz, (0, 0), q, snow=q.uniform(.10, .19) if up else 0); B.append(mbox(T(x, y, z, rz=rz), (0, 0, h / 2), (w / 2, d / 2, h / 2)))
            if not up and q.random() < .8: b.box((x + q.uniform(-.1, .1), y, z + h - .005), (w * .9, d * .95, .03), 'hay', (0, 0, rz), ch=0)
        s.put(b, f'b{i}', 'fixed', 'ice', B)
    return s
def ring2(a, c, st=.5):
    """Outline of a rectangle with rounded corners, for the snow drifted up around something."""
    P = [];
    for (x0, y0, x1, y1, nx, ny) in ((-a, -c, a, -c, 0, -1), (a, -c, a, c, 1, 0), (a, c, -a, c, 0, 1), (-a, c, -a, -c, -1, 0)): m = max(2, round(math.hypot(x1 - x0, y1 - y0) / st)); P += [(x0 + (x1 - x0) * i / m, y0 + (y1 - y0) * i / m, nx, ny) for i in range(m)]
    return P + [P[0]]
def jaapino_a(): return icepile('jaapino_a', 4.6, 1.75, 3, lambda x: 2.6 - 1.5 * max(0, x) - .5 * max(0, -x - .5))
def jaapino_b(): return icepile('jaapino_b', 5.4, .95, 15, lambda x: 1.75 + .55 * math.sin(x * 4 + 1), 7)
def jaapino_c(): return icepile('jaapino_c', 3.1, 1.9, 8, lambda x: 3.0 - .9 * abs(x) ** 2, 4)
def jaakasa():
    """A stack that a shell has knocked over."""
    s = Set('jaakasa'); q = random.Random(4); b = MB(); B = []; grid(b, -2.6, 2.6, -1.9, 1.9, lambda X, Y: -.08 + .5 * max(0, 1 - (X / 2.5) ** 2 - (Y / 1.8) ** 2) * (1 + .4 * nz(X * 2, Y * 2)), 'snowcap', 14, 10)
    for x, y, z, rz, rx, ry in ((-1.3, .2, .05, 12, 0, 0), (-.25, -.25, .1, 70, 0, 0), (.9, .3, .08, -20, 0, 0), (-.8, .1, .48, 35, 8, -14), (.3, .15, .47, -8, -16, 10), (1.75, -.6, .0, 48, 12, 6), (-1.9, -.9, .0, -30, -9, 8), (.2, -1.35, -.04, 15, 14, 0), (-.2, .1, .95, 60, 12, 18)): iceblock(b, (x, y, z), (.96, .6, .43), rz, (rx, ry), q); B.append(mbox(T(x, y, z, rx, ry, rz), (0, 0, .215), (.48, .3, .215)))
    [b.box((q.uniform(-2.2, 2.2), q.uniform(-1.5, 1.5), .12), (q.uniform(.12, .3), q.uniform(.1, .22), q.uniform(.08, .2)), 'sahajaa', (q.uniform(-40, 40), q.uniform(-40, 40), q.uniform(0, 180)), ch=.02) for _ in range(16)]; s.put(b, 'p', 'fixed', 'ice', B); return s
def jaareki():
    """Heavy timber sledge with a load of ice, its shafts on the ground."""
    s = Set('jaareki'); b = MB(); L = 3.0
    for sy in (-1, 1): strut(b, (-L / 2, sy * .55, .12), (L / 2 - .1, sy * .55, .12), .1, .16, 'oldcut'); b.tube([(L / 2 - .15, sy * .55, .13), (L / 2 + .15, sy * .55, .2), (L / 2 + .34, sy * .55, .42)], [.07, .065, .05], 'oldcut', 8); b.box((0, sy * .55, .035), (L + .1, .07, .02), 'iron'); [b.box((x, sy * .55, .3), (.12, .12, .24), 'oldcut') for x in (-1, 0, 1)]; trunk(b, (L / 2 + .3, sy * .5, .32), (L / 2 + 2.3, sy * .42, .1), .035, 'birch', 3, 6)
    [b.box((x, 0, .45), (.14, 1.5, .1), 'oldcut', ch=.01) for x in (-1.15, 0, 1.15)]; [b.box((0, y, .52), (2.7, .2, .04), 'planks', grain=0) for y in (-.6, -.2, .2, .6)]; q = random.Random(2)
    [iceblock(b, (x, y, .545), (.84, .58, .42), 0, q=q, snow=0 if (x, y) != (.88, -.32) else .06) for x in (-.88, 0, .88) for y in (-.32, .32)]; [iceblock(b, (x, 0, .97), (.84, .58, .42), 0, q=q, snow=.08) for x in (-.6, .3)]
    for x in (-.95, .7): b.tube([(x, -.72, .5), (x, -.63, .96), (x, -.3, 1.41), (x, .3, 1.41), (x, .63, .96), (x, .72, .5)], .014, 'burlap', 5)
    drift(b, ring2(1.6, .6), .5, .16, 5); s.put(b, 'p', 'fixed', 'ice', [box(0, 0, .5, 1.45, .66, .48), box(-.15, 0, 1.18, .9, .3, .21)]); return s
def jaaluiska():
    """Slide of planks up which the blocks were pulled out of the water, with the tools of the men still there."""
    s = Set('jaaluiska'); b = MB(); L = 4.2; M = T(-L / 2, 0, .0, ry=-9)
    for y in (-.42, .42): strut(b, (0, y, .05), (L, y, .05), .1, .14, 'oldcut', M)
    [b.box((.14 + k * .29, 0, .14), (.26, 1.1, .04), 'oldcut' if k % 4 else 'lumber', M=M, grain=1) for k in range(15)]; [trunk(b, (L / 2 - .25 - k * 1.3, y, -.3), (L / 2 - .25 - k * 1.3, y, .62 - k * .2), .06, seed=k, seg=6) for k in range(2) for y in (-.5, .5)]; iceblock(b, (2.1, 0, .16), (.95, .6, .43), 3, q=random.Random(1), M=M)
    for x, y, rz in ((L / 2 + .5, -.75, 20), (L / 2 + .7, -.95, 60)): b.tube([(x, y, 0), (x + .1, y + .08, 1.45)], .018, 'oldcut', 6); b.tube([(x + .1, y + .08, 1.45), (x + .11, y + .14, 1.6), (x + .1, y + .02, 1.5)], .012, 'iron', 5)
    A = T(-.2, -.62, .3, -14, 0, 4); b.box((0, 0, .55), (.16, .008, 1.25), 'steel', M=A); b.tube([(-.24, 0, 1.24), (.24, 0, 1.24)], .02, 'oldcut', 6, M=A); s.put(b, 'p', 'fixed', 'wood', [mbox(M, (L / 2, 0, .08), (L / 2, .55, .09)), mbox(M, (2.1, 0, .37), (.48, .3, .21))]); return s
def avanto():
    """New black ice over the place where the blocks were taken: smooth, dark, with a white edge."""
    s = Set('avanto'); b = MB(); X, Y = 7.4, 4.4; quad(b, [(-X, -Y, .02), (X, -Y, .02), (X, Y, .02), (-X, Y, .02)], 'mustajaa', cell=2.2); q = random.Random(3)
    for x, y, r in ((-6.6, 3.2, 20), (6.5, -2.4, -15), (5.9, 3.5, 40), (-2.0, -3.7, 8)): iceblock(b, (x, y, -.12), (.95, .6, .42), r, q=q, snow=.05)
    snowover(b, lambda x, y: .022, lambda x, y: .16 * (max(abs(x) / X, abs(y) / Y) ** 5 - .62 - .16 * nz(x * .5, y * .6)), -X, X, -Y, Y, .5); s.put(b, 'p', 'fixed', 'ice', [box(0, 0, -.1, X, Y, .12)]); return s
def kalamaja():
    """Red fishing hut on runners, pulled out on the ice every winter."""
    s = Set('kalamaja'); W, D, H = 2.4, 1.9, 1.95; b = MB()
    for y in (-.7, .7): strut(b, (-1.5, y, .1), (1.4, y, .1), .12, .2, 'oldcut'); b.tube([(1.35, y, .12), (1.65, y, .2), (1.85, y, .42)], [.07, .06, .045], 'oldcut', 7)
    [b.box((-W / 2 + .1 + k * .2, 0, .23), (.19, D, .04), 'planks', grain=1) for k in range(12)]; drift(b, ring2(1.35, .95), .8, .38, 6); s.put(b, 'base', 'fixed', 'wood', [box(0, 0, .12, 1.4, D / 2, .13)]); S, E, N, O = sides(W, D); kw = dict(th=.06, step=1.2, levels=1, trim='white', corner=(True, True), mat='wood', hp=36, winkw={'panes': (2, 2), 'casing': .06}); wall(s, 's', S, W, .25, .25 + H, [(1.78, .6, 1.05, 1.65)], [(.72, .78, 1.72)], 'red', 'planks', seed=1, **kw); wall(s, 'n', N, W, .25, .25 + H, [(1.2, .6, 1.05, 1.65)], (), 'red', 'planks', seed=2, **kw); wall(s, 'e', E, D, .25, .25 + H, [(.95, .5, 1.05, 1.6)], (), 'red', 'planks', seed=3, **kw); wall(s, 'w', O, D, .25, .25 + H, (), (), 'red', 'planks', seed=4, **kw)
    door(s, 'door', S, .72, .74, 1.7, .06, 'planks', 128, -1, .25, 'white', .05); P = 20; gable(s, 'ge', E, D, .25 + H, P, 'red', 'planks', .06, 2, seed=4); gable(s, 'gw', O, D, .25 + H, P, 'red', 'planks', .06, 2, seed=5); gable_roof(s, W, D, .25 + H, P, .2, .22, 2, 1, snow=.2, eave='white', hp=45); bench(s, 'bn', -.1, .68, .25, 1.7, mat='lumber')
    b = MB(); b.lathe([(.0, 0), (.16, 0), (.17, .05), (.17, .45), (.08, .5)], 'iron', 12, M=T(.9, -.1, .27)); b.tube([(.9, -.1, .75), (.9, -.1, 2.95)], .05, 'iron', 8); b.lathe([(.1, 0), (0, .09)], 'iron', 8, M=T(.9, -.1, 2.97)); s.put(b, 'stove', 'chimney', 'steel', [box(.9, -.1, .5, .17, .17, .25)], hp=80); s.mark('smoke', .9, -.1, 3.05); s.mark('door', -.48, -D / 2 - 1, 0); return s
# ------------------------------------------------------------------ granite and the falls
def snowon(b, W, f, ce, snow, level=.5):
    """Snow on whatever looks up in a mesh: the same points again, lifted by how level the place is, sinking in where it gets steep. ce = a point inside, or None if the faces already look out."""
    N_ = [V((0, 0, 0)) for _ in W]
    for g in f:
        n = (W[g[1]] - W[g[0]]).cross(W[g[3]] - W[g[0]])
        if n.length < 1e-6: n = (W[g[2]] - W[g[1]]).cross(W[g[3]] - W[g[1]])
        for t in g: N_[t] += n
    N_ = [n.normalized() if n.length > 1e-9 else V((0, 0, 1)) for n in N_]; sgn = 1 if ce is None or sum((W[i] - ce).dot(N_[i]) for i in range(len(W))) > 0 else -1; t = [snow * (n.z * sgn - level + .2 * nz(p.x * 1.3, p.y * 1.3 + p.z)) * 2.2 for n, p in zip(N_, W)]; u = [(p + V((0, 0, max(-.05, x)))) for p, x in zip(W, t)]; G = [g for g in f if max(t[i] for i in g) > 0]
    if not G: return
    mp = {i: k_ for k_, i in enumerate(sorted({i for g in G for i in g}))}; uu = [u[i][:] for i in sorted(mp)]; G2 = [tuple(mp[i] for i in g) for g in G]; b.add(uu, G2, [[(uu[i][0], uu[i][1]) for i in g] for g in G2], 'snowcap', True)
def crag(b, c, h, seed, rz=0, rx=0, ry=0, mat='kallio', k=.36, snow=.16, M=None):
    """Big block of granite, broken along flat joints, with snow on its back. c = middle, h = half sizes. Returns its box."""
    q = random.Random(seed); o = [q.uniform(0, 9) for _ in range(3)]; A = (M or I4) @ T(*c, rx, ry, rz); big = max(h); sg = 22 if big > 1.2 else 14; rg = 14 if big > 1.2 else 8; v, f = [], []; sp = lambda a: math.copysign(abs(a) ** k, a); cuts = []
    for i in range(9): a = q.uniform(0, 6.28); n = V((math.cos(a), math.sin(a), q.uniform(-.12, .22) if i < 6 else q.uniform(.5, 1.2))).normalized(); cuts.append((n, (abs(n.x) + abs(n.y) + abs(n.z)) * q.uniform(.68, .86)))
    for j in range(rg + 1):
        th = math.pi * j / rg
        for i in range(sg):
            a = 2 * math.pi * (i + .5) / sg; d = V((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th))); m = max(abs(d.x), abs(d.y), abs(d.z)); e = V([max(-1, min(1, sp(t / m))) for t in d])
            for n, l in cuts:
                g = e.dot(n) - l
                if g > 0: e -= n * g
            p = V((e.x * h[0], e.y * h[1], e.z * h[2])); st = .035 * big * nz(p.x * .8 + o[0], p.y * .8 + p.z * .6 + o[1]) + .018 * big * nz(p.x * 3.1 + o[2], p.z * 3.3 + p.y * 2.4); v.append((p + d * st)[:])
    for j in range(rg):
        for i in range(sg): i2 = (i + 1) % sg; f.append((j * sg + i, (j + 1) * sg + i, (j + 1) * sg + i2, j * sg + i2))
    b.add(v, f, autouv(v, f), mat, False, A)
    if snow: snowon(b, [A @ V(p) for p in v], f, A @ V((0, 0, 0)), snow)
    return mbox(A, (0, 0, 0), [t * .88 for t in h])
def kallio(name, parts, seed, ice_=()):
    s = Set(name); b = MB(); B = [crag(b, c, h, seed + i * 7, rz, rx, ry) for i, (c, h, rz, rx, ry) in enumerate(parts)]
    for x, y, z, L, n, l in ice_:
        q = random.Random(int(x * 9 + z * 5))
        for _ in range(n): a = x + (q.random() - .5) * L; e = l * q.uniform(.4, 1.1); r = .03 + e * .045; b.tube([(a, y + q.uniform(-.08, .08), z + .1), (a, y, z - e * .4), (a + q.uniform(-.03, .03), y, z - e)], [r, r * .7, .004], 'putousjaa', 7, caps=False)
    s.put(b, 'p', 'fixed', 'rock', B); return s
def kallio_a(): return kallio('kallio_a', [((-2.2, .6, 1.4), (2.0, 1.7, 2.1), 8, 4, 0), ((1.6, .4, 1.0), (2.2, 1.6, 1.7), -10, 0, 5), ((-.6, 1.3, 3.9), (2.5, 1.5, 1.35), -4, 6, -3), ((2.6, 1.5, 3.1), (1.4, 1.3, 1.1), 20, 0, 4), ((-3.4, -.9, .1), (.9, .8, .7), 30, 0, 0), ((.7, -1.2, .05), (.8, .7, .5), 12, 0, 6)], 41, ((.6, -1.05, 2.5, 2.2, 13, 1.3), (-2.2, -1.15, 2.7, 2.0, 9, .9)))
def kallio_b(): return kallio('kallio_b', [((-1.3, .5, 1.9), (1.7, 1.6, 2.6), -6, 3, 0), ((1.7, .7, 1.5), (1.6, 1.5, 2.0), 12, 0, -4), ((.2, 1.4, 4.7), (2.1, 1.3, 1.2), 5, 5, 3), ((-2.8, .1, .2), (1.0, 1.0, .8), 20, 0, 0), ((2.9, -.7, 0), (.8, .8, .6), -25, 0, 0)], 63, ((1.4, -.85, 3.3, 1.8, 11, 1.7),))
def kallio_c(): return kallio('kallio_c', [((0, .3, .9), (2.6, 1.5, 1.5), 4, 3, 2), ((-1.2, .9, 2.3), (1.6, 1.1, .8), -14, 0, -4), ((2.4, -.6, .1), (.9, .8, .7), 33, 0, 0), ((-2.6, -.7, 0), (1.0, .8, .6), -18, 0, 0)], 85)
def jaaputous():
    """Frozen falls, 11 m wide and 7 m high. Behind the curtain of ice a ledge leads from one side to the other."""
    s = Set('jaaputous'); b = MB(); B = []; q = random.Random(12)
    # rock behind the way, and the roof it leaves
    for i, (c, h, rz, rx, ry) in enumerate((((-4.2, 1.9, 1.5), (2.4, 1.3, 2.4), 3, 0, 0), ((0, 2.1, 1.5), (2.6, 1.3, 2.4), -4, 0, 0), ((4.2, 1.9, 1.5), (2.4, 1.3, 2.4), 5, 0, 0), ((-3.6, .9, 4.55), (2.7, 2.2, 1.35), -3, 3, 0), ((1.0, .8, 4.7), (2.6, 2.3, 1.4), 4, 3, 0), ((4.4, 1.0, 4.5), (1.7, 2.1, 1.35), -6, 2, 0), ((-2.0, 2.4, 6.3), (3.2, 2.0, .75), 3, 0, 0), ((3.0, 2.5, 6.25), (2.8, 2.0, .75), -4, 0, 0))): B.append(crag(b, c, h, 110 + i * 5, rz, rx, ry))
    s.put(b, 'rock', 'fixed', 'rock', B)
    # the ledge one walks on, ice over stones
    b = MB(); grid(b, -6.2, 6.2, -1.5, .95, lambda X, Y: .14 + .07 * nz(X * .8, Y * 1.2) - .5 * max(0, abs(X) / 6.2 - .8) * 2.2 - .55 * max(0, -Y - 1.05), 'jaa', 26, 6, skirt=-.5); s.put(b, 'ledge', 'fixed', 'ice', [box(0, -.3, -.12, 5.4, 1.25, .25)])
    # the ice: three great bulges beside each other, each made of runs that swell and join. It thins out to nothing at its ragged sides and round two gaps, so nothing looks cut
    runs = []; x = -5.6
    while x < 5.7: w = q.choice((.34, .5, .75, 1.05)) * q.uniform(.85, 1.15); runs.append((x + w / 2, w / 2, q.uniform(.7, 1.1), q.uniform(0, 9), q.uniform(3.2, 5.0))); x += w * .9
    gaps = ((1.72, 1.55, .40, .82), (-2.45, 1.3, .34, .62)); lobe = lambda x, z: 1.25 * math.exp(-((x + .5 + .25 * nz(z * .5, 2)) / 1.35) ** 2) + .75 * math.exp(-((x - 3.25) / 1.0) ** 2) + .6 * math.exp(-((x + 3.7) / .95) ** 2); base = lambda x: -1.25 - .25 * math.cos(x / 5.4 * 1.5)
    def out(x, z):
        """How far the ice stands out at a place."""
        m = 0
        for c, r, d, o, zb in runs: c += .22 * nz(z * .45 + o, o) + .07 * nz(z * 1.6, o); r *= 1.02 + .25 * nz(z * .8, o * 2) + .35 * max(0, 1.2 - z); t_ = 1 - ((x - c) / (r * 1.1)) ** 2; m = max(m, math.sqrt(t_) * r * d * (1 + .4 * math.exp(-((z - zb) / .45) ** 2)) if t_ > 0 else 0)
        step = lambda z0, a: a * max(0, min(1, (z0 - z) / .5)) * (.6 + .4 * nz(x * .6, z0)); grow = max(0, 1 - z / 6.2)
        return .10 + m * .8 + .05 * nz(x * 2.2, z * 1.1) + lobe(x, z) * (.35 + .65 * grow ** .7) + step(4.1 + .5 * nz(x * .5, 1), .22) + step(2.2 + .5 * nz(x * .6, 5), .26) + .8 * max(0, 1 - z / 1.3) ** 2 - .5 * max(0, z - 5.3) ** 1.3
    nx, nz_ = 96, 30; inside = lambda x, z: any(((x - c) / r) ** 2 + ((z - h_) / k) ** 2 < 1 for c, h_, r, k in gaps); P_ = {}
    def at(i, j):
        if (i, j) in P_: return P_[i, j]
        z = -.6 + 6.75 * j / nz_; hw = 4.95 + .42 * nz(z * .9, 3 + (i > nx / 2) * 5) - .35 * max(0, 2.5 - abs(z - 2.6)) * .5; x = hw * (2 * i / nx - 1); t_ = 1
        for c, h_, r, k in gaps:
            rho = math.hypot((x - c) / r, (z - h_) / k)
            if rho < 1.0: rho = max(rho, .2); x, z = c + (x - c) / rho, h_ + (z - h_) / rho; rho = 1.0
            t_ = min(t_, max(0, (rho - 1) * r / .34))
        t_ = min(t_, max(0, (hw - abs(x)) / .5)); t_ = math.sqrt(min(1, t_)); t_ = t_ * (2 - t_); P_[i, j] = (x, base(x) - out(x, z) * t_, base(x) + (.17 + .10 * nz(x * 1.6, z * .8)) * t_, z); return P_[i, j]
    keep = {(i, j) for i in range(nx) for j in range(nz_) if not inside(*(lambda z: ((4.95 - .2) * (2 * (i + .5) / nx - 1), z))(-.6 + 6.75 * (j + .5) / nz_))}
    for k in range(4):
        b = MB(); i0, i1 = k * nx // 4, (k + 1) * nx // 4; m = i1 - i0 + 1
        for back in (0, 1):
            v = [(p[0], p[1 + back], p[3]) for j in range(nz_ + 1) for i in range(i0, i1 + 1) for p in (at(i, j),)]; F_ = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(nz_) for i in range(m - 1) if (i0 + i, j) in keep]; ar = []
            for j in range(nz_ + 1):
                l = 0
                for i in range(m): l += math.dist(v[j * m + i][:2], v[j * m + i - 1][:2]) if i else at(i0, j)[0]; ar.append(l)
            F_ = [f_[::-1] for f_ in F_] if back else F_; b.add(v, F_, [[(ar[t_], v[t_][2]) for t_ in f_] for f_ in F_], 'putousjaa', True); back or snowon(b, [V(p) for p in v], F_, None, .13, .42)
        B = []; st = 4
        for c0 in range(i0, i1, st):
            c1 = min(i1, c0 + st); p = [at(c, j) for c in range(c0, c1 + 1) for j in range(nz_ + 1)]; xa, xb = min(t_[0] for t_ in p), max(t_[0] for t_ in p); xm = (at(c0, 8)[0] + at(c1, 8)[0]) / 2; hw_ = (at(c1, 8)[0] - at(c0, 8)[0]) / 2; hit = [(h_, k_ * math.sqrt(1 - ((xm - c) / r) ** 2)) for c, h_, r, k_ in gaps if abs(xm - c) < r]
            for za, ze in ([(-.4, hit[0][0] - hit[0][1]), (hit[0][0] + hit[0][1], 6.0)] if hit else [(-.4, 1.6), (1.6, 6.0)]):
                if ze - za > .1: d_ = max(.15, sum(out(xm, za + (ze - za) * g) for g in (.2, .5, .8)) / 3); B.append(box(xm, base(xm) + .12 - (d_ + .12) / 2, (za + ze) / 2, hw_, (d_ + .12) / 2, (ze - za) / 2))
        for c, h_, r, k_ in gaps:
            if at(i0, 10)[0] <= c < at(i1, 10)[0]:
                for g in range(6): a_ = c + r * .8 * (g / 2.5 - 1); zt = h_ + k_ * math.sqrt(max(0, 1 - ((a_ - c) / r) ** 2)) + .16; l = q.uniform(.3, .62); y_ = base(a_) - .06; b.tube([(a_, y_, zt), (a_, y_, zt - l * .5), (a_ + q.uniform(-.02, .02), y_, zt - l)], [.055, .035, .004], 'putousjaa', 6, caps=False)
        s.put(b, f'curtain{k}', 'fixed', 'ice', B)
    # thin columns at both sides, fringes that hang from the rock, and domes where the spray froze
    b = MB(); B = []
    for x, y, r, zt in ((-5.25, -1.0, .15, 4.0), (5.3, -1.05, .17, 4.1), (5.62, -.75, .10, 3.9), (-5.6, -.7, .09, 3.8)): b.tube([(x, y, zt), (x + .04, y, zt * .66), (x - .02, y - .02, zt * .33), (x, y, -.4)], [r * 1.5, r * .75, r * .9, r * 2.4], 'putousjaa', 9, caps=False); B.append(box(x, y, zt / 2, r, r, zt / 2))
    for x0, n_ in ((-5.2, 9), (5.0, 9)): [b.tube([(x, -1.25, 4.4), (x, -1.27, 4.1 - l * .5), (x, -1.27, 4.1 - l)], [.075, .045, .004], 'putousjaa', 6, caps=False) for x, l in ((x0 + q.uniform(-.75, .75), q.uniform(.4, 1.5)) for _ in range(n_))]
    for x, y, r, h_ in ((-3.1, -3.0, .75, .6), (.7, -3.7, 1.0, .75), (2.6, -3.0, .6, .5), (-1.5, -3.9, .6, .4), (4.3, -2.7, .55, .7)): rock(b, (x, y, -.1), 1, int(x * 9), (r, r * .85, h_), 'putousjaa', 14, 8, flat=.2); rock(b, (x + .03, y + .08, .02), 1, int(x * 9), (r * .86, r * .7, h_ * .98), 'snowcap', 12, 7, flat=.1); B.append(box(x, y, h_ * .3, r * .7, r * .6, h_ * .4))
    s.put(b, 'domes', 'fixed', 'ice', B)
    # brink, snow and the frozen pool
    b = MB(); grid(b, -5.3, 5.3, -.75, 3.6, lambda X, Y: 6.05 + .28 * nz(X * .6, Y * .7) + .22 * min(1, max(0, Y + .7)) + .9 * max(0, abs(X) - 4) ** 1.5 * .5 - .5 * max(0, -Y - .3), 'jaa', 24, 10); grid(b, -5.4, 5.4, -.5, 3.7, lambda X, Y: 6.12 + .28 * nz(X * .6, Y * .7) + .22 * min(1, max(0, Y + .7)) + .45 * max(0, abs(X) - 4) ** 1.5 + (.16 * nz(X * .9 + 4, Y * 1.1) + .05 - .5 * max(0, -Y)), 'snowcap', 26, 11); s.put(b, 'brink', 'fixed', 'ice', [box(0, 1.6, 6.05, 5.2, 2.0, .3)])
    b = MB(); [crag(b, (x, y, z), (r, r * .85, r * .7), 300 + i, r * 50) for i, (x, y, z, r) in enumerate(((-5.6, -1.9, .1, .9), (5.7, -1.7, .15, 1.0), (-3.7, -3.2, -.1, .55), (3.4, -3.3, -.1, .6), (6.3, -.2, 1.5, 1.2), (-6.4, .1, 1.4, 1.2)))]; s.put(b, 'stones', 'fixed', 'rock', [box(-5.6, -1.9, .1, .75, .65, .5), box(5.7, -1.7, .15, .85, .7, .6)]); return s
# ------------------------------------------------------------------ the bridge over the gorge
def pukkisilta():
    """Trestle bridge of round timber, 22 m long, high over the stream. It carries a tank."""
    s = Set('pukkisilta'); L, W = 22.0, 4.9; n = 5; seg = L / n
    for i in range(n):
        x0 = -L / 2 + i * seg; x1 = x0 + seg; b = MB(); [trunk(b, (x0 - .03, y, -.42), (x1 + .03, y, -.42), .17, 'oldlog', i * 9 + k, 8, ('cut' if i == 0 else 'seam', 'cut' if i == n - 1 else 'seam')) for k, y in enumerate((-1.9, -.65, .65, 1.9))]; m = 22
        for k in range(m): x = x0 + seg * (k + .5) / m; y = R.uniform(-.06, .06); b.box((x, y, -.14), (seg / m - .012, W + .1, .13), 'oldcut' if (k * 7 + i) % 5 else 'planks', ch=.008, grain=1)
        for y in (-1.05, 1.05): b.box(((x0 + x1) / 2, y, -.055), (seg - .02, .85, .05), 'planks', grain=0)
        snowover(b, lambda X, Y: -.028, lambda X, Y: .15 * (abs(Y) / (W / 2)) ** 3 - .05 + .06 * nz(X * .8, Y * 1.1) - (.06 if .6 < abs(Y) < 1.5 else 0), x0, x1, -W / 2, W / 2, .3); s.put(b, f'deck{i}', 'fixed', 'log', [box((x0 + x1) / 2, 0, -.16, seg / 2, W / 2, .14)])
        for sy in (-1, 1):
            b = MB(); y = sy * (W / 2 + .02); [trunk(b, (x0 + .5 + k * 1.7, y + sy * .06, -.55), (x0 + .5 + k * 1.7, y, 1.05), .08, seed=k + i, seg=7) for k in range(3)]; trunk(b, (x0, y, 1.02), (x1, y, 1.02), .075, seed=i + 3, seg=7); trunk(b, (x0, y, .55), (x1, y, .55), .06, seed=i + 5, seg=7); trunk(b, (x0, y - sy * .2, .06), (x1, y - sy * .2, .06), .12, seed=i + 7, seg=8); frost(b, x0, x1, y - .05, y + .05, 1.075, .07, seed=i); frost(b, x0, x1, y - sy * .2 - .08, y - sy * .2 + .08, .15, .06, seed=i + 3); s.put(b, f'rail{i}{sy > 0:d}', 'panel', 'log', [box((x0 + x1) / 2, y, .55, seg / 2, .09, .56)], hp=130)
    for i, (x, dz) in enumerate(((-6.6, 6.4), (-2.2, 9.2), (2.2, 9.2), (6.6, 6.4))):
        b = MB(); B = []; trunk(b, (x, -2.75, -.72), (x, 2.75, -.72), .17, 'oldlog', 70 + i, 9); zb = -dz
        for y, o in ((-1.95, -1.9), (0, 0), (1.95, 1.9)): t = o * dz / 9.2 * .8; trunk(b, (x, y, -.85), (x, y + t, zb), .17, 'oldlog', 60 + i * 5 + int(y), 9); B.append(tbox((x, y, -.85), (x, y + t, zb), .16))
        k = max(1, round(dz / 3.1))
        for j in range(k):
            a, e = -.95 - (dz - 1.6) * j / k, -.95 - (dz - 1.6) * (j + 1) / k; wa, we = 2.0 + 1.52 * (-a / 9.2), 2.0 + 1.52 * (-e / 9.2); strut(b, (x - .2, -wa, a), (x - .2, we, e + .12), .07, .17, 'oldcut'); strut(b, (x + .2, wa, a), (x + .2, -we, e + .12), .07, .17, 'oldcut'); trunk(b, (x + .0, -we - .25, e), (x + .0, we + .25, e), .1, 'oldlog', 80 + j, 7); frost(b, x - .07, x + .07, -we, we, e + .09, .06, seed=i + j)
        s.put(b, f'trestle{i}', 'fixed', 'log', B)
    b = MB()  # long braces from trestle to trestle
    for y in (-2.35, 2.35): [strut(b, (x0, y, a), (x1, y * 1.12, e), .07, .16, 'oldcut') for x0, x1, a, e in ((-6.6, -2.2, -.8, -4.4), (2.2, -2.2, -.8, -4.4), (6.6, 2.2, -.8, -4.4))]
    s.put(b, 'braces', 'fixed', 'log', [box(0, 0, -.45, 2, 1.9, .1)])
    # cribs of logs with stones in them at both ends
    b = MB(); B = []
    for sx in (-1, 1):
        X = sx * (L / 2 - .9)
        for j in range(8):
            z = -.72 - j * .3
            if j % 2: [trunk(b, (X + d, -2.6, z), (X + d, 2.6, z), .15, 'oldlog', j * 3 + int(d), 8) for d in (-.75, .75)]
            else: [trunk(b, (X - 1.1, y, z), (X + 1.1, y, z), .15, 'oldlog', j * 5 + int(y), 8) for y in (-2.35, 0, 2.35)]
        [rock(b, (X + R.uniform(-.3, .3), y, -1.1 - R.uniform(0, 1.2)), .55, int(y * 5) + sx, (1, 1, .8), 'kallio') for y in (-1.7, -.8, .8, 1.7)]; B.append(box(X, 0, -1.75, .95, 2.45, 1.2))
    s.put(b, 'cribs', 'fixed', 'log', B); [icicles(s, f'ic{i}', x, sy * 2.5, -.2, 3.6, 12, i + 5) for i, (x, sy) in enumerate(((-7, -1), (0, -1), (7, 1), (1.5, 1)))]; return s
ICE = [jaapino_a, jaapino_b, jaapino_c, jaakasa, jaareki, jaaluiska, avanto, kalamaja, kallio_a, kallio_b, kallio_c, jaaputous, pukkisilta]
if __name__ == '__main__': main('raate_ice', ICE)
