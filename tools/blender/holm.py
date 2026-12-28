"""The two big ruins of the storm map: the brick prison and the church. Run: tools/blender/build.sh holm.py vankila kirkko"""
import sys, os; from functools import partial; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from myrsky import *
from sisustus import *
from viipuri import inner
from kit import outline
G_ = lambda x, c, w: math.exp(-((x - c) / w) ** 2)
def edge(s, id, M, L, z, height, out, inn, th, secs, seed, hp, core='brick'):
    """Like torn(), broken off brick by brick: steps of one brick, some higher ones left standing."""
    q = random.Random(seed); n = round(L / .25); w = L / n; j = 0; H = []
    for k in range(n): j = j * .55 + q.uniform(-.16, .16) + (q.uniform(.1, .3) if q.random() < .1 else 0); h = height((k + .5) * w); H.append(max(0, round((h + j * min(1, h * 1.5)) / .08) * .08))
    for i in range(secs):
        ks = [k for k in range(n) if int(k * secs / n) == i]; b = MB(); top = max(H[k] for k in ks)
        if top <= 0: continue
        a0 = 0
        for k in ks:
            h = H[k]; a, e = k * w, (k + 1) * w
            if h <= 0: continue
            for y, mat, back in ((0, out, False), (th, inn, True)):
                p = max(0, h - (.08 if mat == 'palob' else q.choice([.08, .16, .24, .4, .56]))); f = lambda z0, z1: [(a, y, z + z0), (e, y, z + z0), (e, y, z + z1), (a, y, z + z1)]
                if mat == 'palob': p = h
                if p > .02: quad(b, f(0, p)[::-1] if back else f(0, p), mat, M, cell=1.2)
                if h - p > .02: quad(b, f(p, h)[::-1] if back else f(p, h), core, M, cell=9)
            quad(b, [(a, 0, z + h), (e, 0, z + h), (e, th, z + h), (a, th, z + h)], core, M, cell=9)
            for x, o, sg in ((a, k - 1, -1), (e, k + 1, 1)):
                lo = H[o] if o in ks else 0
                if h > lo: c = [(x, 0, z + lo), (x, th, z + lo), (x, th, z + h), (x, 0, z + h)]; quad(b, c if sg > 0 else c[::-1], core, M, cell=9)
        m = sum(H[k] for k in ks) / len(ks); s.put(b, f'{id}{i}', 'wall', 'brick', [mbox(M, ((ks[0] + ks[-1] + 1) / 2 * w, th / 2, z + max(.08, m) / 2), (len(ks) / 2 * w, th / 2, max(.08, m) / 2))], hp=hp)
    return H
class Ruin(Shell):
    """Walls that need not go all the way round: every run is a part of one side, from place a to place e."""
    reveal = None; core = 'brick'
    def run(o, id, d, a, e, z0, z1, out, inn, wins=(), doors=(), seed=0, zs=None, step=None, hp=None):
        u0, u1 = sorted((o.u(d, a), o.u(d, e))); M = o.F[d] @ T(u0, 0, 0); wall(o.s, id, M, u1 - u0, z0, z1, [(o.u(d, w[0]) - u0, *w[1:4]) for w in wins], [(o.u(d, q[0]) - u0, *q[1:3]) for q in doors], out, inn, th=o.th, step=step or o.step, zs=zs or [z0, z1], corner=(0, 0), trim=None, frames=False, make=partial(mpanel, reveal=o.reveal), mat='brick', core=o.core, seed=seed, hp=hp); return M
    def top(o, id, d, a, e, z, height, out, inn, secs, seed, hp=200):
        """Broken upper edge with snow on it. height(place) above z."""
        u0, u1 = sorted((o.u(d, a), o.u(d, e))); M = o.F[d] @ T(u0, -o.th / 2, 0); L = u1 - u0; H_ = lambda x: height(o.p(d, x + u0)); n = round(L / .25); w = L / n; H = edge(o.s, id, M, L, z, H_, out, inn, o.th, secs, seed, hp, o.core)
        for i in range(secs):
            ks = [k for k in range(n) if int(k * secs / n) == i and H[k] > 0]; b = MB(); j = 0
            while j < len(ks):  # one cap over every stretch of the same height
                e_ = j
                while e_ + 1 < len(ks) and ks[e_ + 1] == ks[e_] + 1 and abs(H[ks[e_ + 1]] - H[ks[j]]) < .01: e_ += 1
                frost(b, ks[j] * w, (ks[e_] + 1) * w, .02, o.th - .02, z + H[ks[j]], .13, M, ks[j] + seed); j = e_ + 1
            b.f and o.s.put(b, f'{id}{i}', 'wall', 'brick', [], hp=hp)
def bars(s, id, M, x, w, z0, z1, th, seed=0, sill='trimstone', bent=False):
    """Iron bars, a stone sill with snow and a lintel. No glass left."""
    q = random.Random(seed); b = MB(); n = max(3, round(w / .19)); [b.tube([(x - w / 2 + w * (k + 1) / (n + 1), .02, z0), (x - w / 2 + w * (k + 1) / (n + 1) + (q.uniform(-.14, .14) if bent else 0), .02 - (q.uniform(0, .25) if bent else 0), (z0 + z1) / 2), (x - w / 2 + w * (k + 1) / (n + 1), .02, z1)], .013, 'iron', 5, caps=False, M=M) for k in range(n) if not (bent and k == 1)]; bent or [b.box((x, .02, z0 + (z1 - z0) * t), (w, .012, .045), 'iron', M=M) for t in (.33, .67)]
    ybox(b, x - w / 2 - .12, x + w / 2 + .12, -th / 2 - .09, -.02, z0 - .13, z0 + .004, sill, M); frost(b, x - w / 2 - .1, x + w / 2 + .1, -th / 2 - .09, -.05, z0, .09, M, x); ybox(b, x - w / 2 - .16, x + w / 2 + .16, -th / 2 - .035, -th / 2 + .02, z1 - .002, z1 + .24, sill, M); icicles(s, '', x, -th / 2 - .07, z0 - .11, w, 4, seed, M, b); s.put(b, id, 'window', 'steel', [mbox(M, (x, 0, (z0 + z1) / 2), (w / 2, th / 2, (z1 - z0) / 2))], ghost=True, hp=30)
def bunk(s, id, x, y, z, rz=0, seed=0):
    """Iron prison bed with a straw sack."""
    b = MB(); M = T(x, y, z, rz=rz); [b.tube([(sx * .92, sy * .34, 0), (sx * .92, sy * .34, .62 if sx < 0 else .8)], .02, 'iron', 5, M=M) for sx in (-1, 1) for sy in (-1, 1)]; [b.tube([(sx * .92, -.34, h), (sx * .92, .34, h)], .016, 'iron', 5, caps=False, M=M) for sx, h in ((-1, .6), (1, .78), (-1, .36), (1, .36))]; [b.tube([(-.92, sy * .34, .36), (.92, sy * .34, .36)], .02, 'iron', 5, caps=False, M=M) for sy in (-1, 1)]; pillow(b, -.88, .88, -.32, .32, .36, .13, M, seed=seed, mat='burlap'); seed % 2 and pillow(b, -.9, .2, -.36, .36, .47, .07, M, seed=seed + 1, mat='blanket'); s.put(b, id, 'panel', 'steel', [mbox(M, (0, 0, .28), (.9, .34, .28))], inner=True, hp=60)
def fallen(s, id, x, y, z, rz, L, H, th, seed, lean=14, mat='palob', inn='palow', core='brick'):
    """Piece of wall that came down whole: cover to stand behind."""
    b = MB(); q = random.Random(seed); M = T(x, y, z - .2, rz=rz) @ T(rx=lean); n = round(L / .25); w = L / n; H_ = [max(.3, H * (1 - .75 * abs((k + .5) / n * 2 - 1) ** 2.4) + q.uniform(-.13, .13)) for k in range(n)]
    for k in range(n):
        a, e, h = -L / 2 + k * w, -L / 2 + (k + 1) * w, H_[k]; quad(b, [(a, 0, 0), (e, 0, 0), (e, 0, h), (a, 0, h)], mat, M, cell=.7); quad(b, [(e, th, 0), (a, th, 0), (a, th, h), (e, th, h)], inn, M, cell=.7); quad(b, [(a, 0, h), (e, 0, h), (e, th, h), (a, th, h)], core, M, cell=9); frost(b, a, e, .02, th - .02, h, .1, M, k)
        for xx, o, sg in ((a, k - 1, -1), (e, k + 1, 1)):
            lo = H_[o] if 0 <= o < n else 0
            if h > lo: c = [(xx, 0, lo), (xx, th, lo), (xx, th, h), (xx, 0, h)]; quad(b, c if sg > 0 else c[::-1], core, M, cell=9)
    [rock(b, (x + q.uniform(-L / 2, L / 2), y + q.uniform(-.9, .9), z + .04), q.uniform(.1, .24), k, (1.3, 1, .7), 'brick', 6, 4) for k in range(8)]; s.put(b, id, 'fixed', 'brick', [mbox(M, (0, th / 2, H * .42), (L / 2 - .15, th / 2, H * .42))])
def slope(b, x0, x1, hw, h0, h1, fall, seed, z=0):
    """Rubble one can climb: height along x from h0 to h1, hw = half its width on top, fall = how far the sides reach. Returns the boxes to stand on."""
    H = lambda X: h0 + (h1 - h0) * min(1, max(0, (X - x0) / (x1 - x0))); sm = lambda t: t * t * (3 - 2 * t); f = lambda X, Y: H(X) * sm(min(1, max(0, 1 - (abs(Y) - hw) / fall))) if abs(Y) > hw else H(X); lo, hi = min(x0, x1), max(x0, x1); nx, ny = round((hi - lo) / .42), round(2 * (hw + fall) / .42); wob = lambda X, Y: .07 * nz(X * 2.4 + seed, Y * 2.4) + .045 * nz(X * 7, Y * 7 + seed)
    grid(b, lo, hi, -hw - fall, hw + fall, lambda X, Y: z + f(X, Y) + wob(X, Y) * min(1, f(X, Y) * 2 + .1) - .02, 'sora', nx, ny); snowover(b, lambda X, Y: z + f(X, Y) + wob(X, Y) * min(1, f(X, Y) * 2 + .1) - .02, lambda X, Y: .02 + .13 * nz(X * .9 + seed, Y * 1.1) + .05 * (abs(Y) > hw) - .05 * nz(X * 3, Y * 3), lo, hi, -hw - fall, hw + fall, .34)
    n = max(2, round(abs(h1 - h0) / .24)); B = []
    for k in range(n): a, e = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n; h = H((a + e) / 2) - .02; B += [box((a + e) / 2, 0, z + h / 2, abs(e - a) / 2 + .01, hw + .15, h / 2)] + ([box((a + e) / 2, sy * (hw + .15 + fall * .22), z + h * .36, abs(e - a) / 2 + .01, fall * .22, h * .36) for sy in (-1, 1)] if h > .5 else [])
    return B, f
def talus(b, x0, x1, hw, h1, fall, seed, over=2.0):
    """Rubble one can climb up to a floor, and on over its broken edge: one skin from the street to the boards, so that no gap shows where they meet. Snow sinks into it and comes out of it again instead of ending in a cut edge. Returns the boxes to stand on and how high it lies."""
    sm = lambda t: (lambda c: c * c * (3 - 2 * c))(min(1, max(0, t))); H = lambda X: h1 * min(1, max(0, (X - x0) / (x1 - x0))) + .13 * G_(X, x1 - .1, .8); wob = lambda X, Y: .08 * nz(X * 2.4 + seed, Y * 2.4) + .05 * nz(X * 7, Y * 7 + seed)
    def f(X, Y):
        a = abs(Y); w = hw + .35 * nz(X * .8, Y * .2 + seed)
        if X <= x1 - .05: k = sm(1 - (a - w) / fall); h = H(X) * k; return h + wob(X, Y) * min(1, h * 2 + .1) - .02
        t = (X - x1) / over; return max(h1 - .15, H(X) - .07 * sm((a - w) / .5) - .16 * sm(t) + wob(X, Y) * .45 * (1 - t) - .06 * sm((a - w) / .9))
    xe = x1 + over; nx, ny = round((x1 - x0) / .4), round(2 * (hw + fall) / .4); grid(b, x0, x1 - .05, -hw - fall, hw + fall, f, 'sora', nx, ny); grid(b, x1 - .05, xe, -hw - 1.2, hw + 1.2, f, 'sora', 6, 16)
    t = lambda X, Y: .035 + .13 * nz(X * .9 + seed, Y * 1.1) + .05 * sm((abs(Y) - hw) / .8) - .035 * nz(X * 3, Y * 3) + .03 * G_(X, x1, .9); step = .38; nx, ny = round((xe - x0) / step), round(2 * (hw + fall) / step); X = [x0 + (xe - x0) * i / nx for i in range(nx + 1)]; Y = [-hw - fall + 2 * (hw + fall) * j / ny for j in range(ny + 1)]; at, v, F_ = {}, [], []
    def vert(i, j):
        if (i, j) not in at: at[i, j] = len(v); v.append((X[i], Y[j], f(X[i], Y[j]) + max(-.10, t(X[i], Y[j]))))
        return at[i, j]
    for i in range(nx):
        for j in range(ny):
            c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if max(t(X[a], Y[e]) for a, e in c) > .004 and (X[i] < x1 - .1 or abs(Y[j]) < hw + 1.0): F_.append(tuple(vert(*q) for q in c))
    b.add(v, F_, [[(v[k][0], v[k][1]) for k in q] for q in F_], 'snowcap', True); n = max(2, round(h1 / .24)); B = []
    for k in range(n): a, e = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n; h = h1 * (k + .5) / n - .02; B += [box((a + e) / 2, 0, h / 2, abs(e - a) / 2 + .01, hw + .15, h / 2)] + ([box((a + e) / 2, sy * (hw + .15 + fall * .22), h * .36, abs(e - a) / 2 + .01, fall * .22, h * .36) for sy in (-1, 1)] if h > .5 else [])
    return B, f
def lip(b, x, y0, y1, z, seed, th=.2):
    """What is left of a floor along the edge where it broke off: stumps of concrete and brick with snow on them, instead of a clean cut."""
    q = random.Random(seed); n = round((y1 - y0) / .42); v = []
    for j in range(n + 1): y = y0 + (y1 - y0) * j / n; a, c, d = q.uniform(-.16, .16), q.uniform(0, 1), q.uniform(-.05, .05); v += [(x + .16 + a * .5, y, z - th - .10), (x - .05 + a, y + d, z - th - .07 + .09 * c), (x - .16 + a, y - d, z - .02 + .05 * c), (x + .06 + a * .7, y + d, z + .05 + .09 * c), (x + .34 + a, y, z + .06 + .05 * c), (x + .75 + a, y, z - .03)]
    F_ = [(j * 6 + k, j * 6 + k + 1, (j + 1) * 6 + k + 1, (j + 1) * 6 + k) for j in range(n) for k in range(5)]; F_ = [f[::-1] for f in F_]; b.add(v, F_, [[(v[k][1], v[k][0] + v[k][2]) for k in f] for f in F_], 'sora', True)
def litter(b, pts, seed, z, mats=('brick', 'brick', 'palow', 'soot')):
    """Broken masonry lying about, a good part of it sunk into what lies under it. pts: x, y and the height of the ground there."""
    q = random.Random(seed)
    for i, (x, y, h) in enumerate(pts):
        if q.random() < .55: r = q.uniform(.09, .24); rock(b, (x, y, z + h + r * .12), r, seed + i, (q.uniform(1.1, 1.6), 1, .72), q.choice(mats), 6, 4)
        else: d = [q.uniform(.2, .48), q.uniform(.14, .34), q.uniform(.1, .2)]; b.box((x, y, z + h + d[2] * .16), d, q.choice(mats), (q.uniform(-14, 14), q.uniform(-14, 14), q.uniform(0, 180)), ch=.015)
# ------------------------------------------------------------------ the prison
def vankila():
    """Three floors of brick, hit by bombs. East wing (+x): cells, two flights of stairs, an open top floor to look out from. Middle: the hall, open to the sky, where the flag stands, a gate in front and a breach behind. West wing (-x): its end wall has slid out, one climbs over the rubble to the first floor and crosses the hall on a gangway."""
    s = town('vankila'); s.sky = .84; W, D, F, U, Z = 27.0, 13.0, .5, 4.2, 7.9; o = Ruin(s, W, D, .6, 2.3); x0, x1, y0, y1 = inner(o); out = 'palob'; two = ['palod', 'palow']; hx = 4.6; q = random.Random(77)
    WI = [(d, p, .95, F + 1.3, F + 2.65) for d in 'sn' for p in (-11.0, -8.8, -6.5, 6.5, 8.8, 11.0) if not (d == 'n' and p == 6.5)] + [(d, p, 1.05, U + 1.0, U + 2.6) for d in 'sn' for p in (-8.4, -6.2, 6.5, 8.8, 11.0) if not (d == 'n' and p == 6.5)] + [('e', p, .95, F + 1.3, F + 2.65) for p in (-3.6, 3.6)] + [('e', p, 1.05, U + 1.0, U + 2.6) for p in (-3.6, 0, 3.6)] + [('n', 6.1, .9, U - .75, U + .6), ('n', 6.1, .9, Z - .75, Z + .6)]
    def smoke(p, N):
        x, y, z = p; d = 's' if y < -D / 2 + .12 and N.y < -.3 else 'n' if y > D / 2 - .12 and N.y > .3 else 'e' if x > W / 2 - .12 and N.x > .3 else None; burnt = 1 if x < hx else .55
        if d is None: h = (z - F) % 3.7; return (.22 + .42 * min(1, max(0, h - .6) / 2.4)) * burnt + (.12 if x < -hx else 0)
        u = x if d in 'sn' else y; m = .05 + .10 * max(0, min(1, (z - Z + .6) / 1.2))
        for f, c, w, a, e in WI:
            if f != d: continue
            du, dz = abs(u - c) - w / 2, z - e
            if dz > -.3: m = max(m, max(0, .98 - max(0, dz) / 1.9) * burnt * math.exp(-(max(0, du - .04 - .13 * max(0, dz)) / .32) ** 2))
        if abs(x) < hx + .6 and d in 'sn': m = max(m, .5 * math.exp(-((abs(x) - 3.4) / 1.5) ** 2) * min(1, z / 4))
        return min(1, m)
    s.smoke = smoke; g = lambda d, a, e, z: [(p, w, lo, hi) for f, p, w, lo, hi in WI if f == d and a < p < e and z - .1 < lo < z + 3]; gz = [F, F + 1.42, U]; uz = [U, U + 1.42, Z]
    # outer walls, floor by floor
    for d, sd in (('s', 1), ('n', 2)):
        o.run(f'{d}0w', d, -W / 2, -hx, F, U, out, two, g(d, -W / 2, -hx, F), (), sd, gz); o.run(f'{d}0e', d, hx, W / 2, F, U, out, two, [w for w in g(d, hx, W / 2, F) if w[2] < U - 1], (), sd + 10, gz)
        o.run(f'{d}1w', d, -9.7, -hx, U, Z, out, two, [w for w in g(d, -9.7, -hx, U) if w[2] > U + .5], (), sd + 20, uz); o.run(f'{d}1e', d, hx, W / 2, U, Z, out, two, [w for w in g(d, hx, W / 2, U) if w[2] > U + .5], (), sd + 30, uz)
    o.run('s0m', 's', -hx, hx, F, U, out, ['palow', 'palow'], (), [(0, 3.0, 3.1)], 41, [F, U], 1.55)
    o.run('e0', 'e', -D / 2 + .6, D / 2 - .6, F, U, out, two, [w for w in g('e', -9, 9, F) if w[2] < U], [(0, 1.35, 2.35)], 51, gz); o.run('e1', 'e', -D / 2 + .6, D / 2 - .6, U, Z, out, two, [w for w in g('e', -9, 9, U)], (), 53, uz)
    for i, (d, p, w, a, e) in enumerate(WI):
        if a in (U - .75, Z - .75): continue
        M = o.F[d]; bars(s, f'b{i}', M, o.u(d, p), w, a, e, .6, i, bent=(p < -7 or i % 5 == 3))
    # broken edges: front of the hall, the breach behind it, the burnt wing, what is left of the second floor
    o.top('ts', 's', -hx, hx, U, lambda x: .35 + 2.6 * G_(x, -4.6, 1.5) + 3.1 * G_(x, 4.6, 1.7) + .5 * G_(x, .8, .9), out, 'palow', 6, 3); o.top('tn', 'n', -hx, hx, F, lambda x: 6.6 * G_(x, -5.2, 1.35) + 7.0 * G_(x, 5.4, 1.75) + .1, out, 'palow', 8, 5)
    o.top('tsw', 's', -W / 2, -9.7, U, lambda x: 3.4 * G_(x, -9.0, 1.7) + .5 * G_(x, -13.2, .8), out, 'palow', 3, 7); o.top('tnw', 'n', -W / 2, -9.7, U, lambda x: 3.6 * G_(x, -9.2, 1.3) + .9 * G_(x, -12.6, 1.0), out, 'palow', 3, 9); o.top('tsw2', 's', -9.7, -hx, Z, lambda x: .2 + 1.3 * G_(x, -6.4, 1.3) + .5 * G_(x, -9, .8), out, 'palow', 4, 11); o.top('tnw2', 'n', -9.7, -hx, Z, lambda x: .3 + .8 * G_(x, -5, 1.2), out, 'palow', 4, 13)
    o.top('tse', 's', hx, W / 2, Z, lambda x: 1.0 + 1.9 * G_(x, 12.9, 1.4) + 1.1 * G_(x, 5.0, 1.0) - .28 * G_(x, 9.0, 1.2), out, 'palow', 8, 15); o.top('tne', 'n', hx, W / 2, Z, lambda x: .9 + 2.2 * G_(x, 13.2, 1.8) + .7 * G_(x, 8.2, 1.2), out, 'palow', 8, 17); o.top('te', 'e', -D / 2 + .6, D / 2 - .6, Z, lambda y: .95 + 1.9 * G_(y, -5.6, 1.3) + 1.7 * G_(y, 5.8, 1.6) + .5 * G_(y, .4, .8), out, 'palow', 8, 19); o.top('to', 'o', -D / 2 + .6, D / 2 - .6, F, lambda y: 4.6 * G_(y, -6.2, .9) + 4.2 * G_(y, 6.3, 1.0) + 1.0, out, 'palow', 7, 21)
    # corners, bands
    b = MB(); [moulding(b, o, z - .16, [(0, .12, .05), (.12, .26, .11)], 'trimstone', 'e') for z in (U, Z)]
    for d in 'sn':
        M = sides(W, D)['seno'.index(d)]
        for z in (U, Z):
            for a, e in ((-W / 2, -hx + .1) if z == U else (-9.7, -hx + .1), (hx - .1, W / 2)): u0, u1 = sorted((o.u(d, a), o.u(d, e))); ybox(b, u0, u1, -.05, .03, z - .16, z - .04, 'trimstone', M); ybox(b, u0, u1, -.11, .03, z - .04, z + .10, 'trimstone', M)
        for p in (-hx, hx, W / 2 - .45): u = o.u(d, p); [ybox(b, u - .42, u + .42, -.12, .02, a, e, 'palob', M) for a, e in ((F, U - .16), (U + .1, Z - .16)) if not (d == 'n' and p == -hx and a > F)]
    u = o.u('s', 0); M = sides(W, D)[0]; [ybox(b, u + sg * 1.5 - (.36 if sg < 0 else 0), u + sg * 1.5 + (.36 if sg > 0 else 0), -.09, .02, F, F + 3.1, 'trimstone', M) for sg in (-1, 1)]; ybox(b, u - 1.95, u + 1.95, -.11, .02, F + 3.1, F + 3.5, 'trimstone', M); hoops(s, b, 'band', 'brick')
    # inner walls
    kw = dict(step=2.1, trim='brown'); iw = lambda id, M, L, z, zz, dr=(), a=two, c=two, th=.24, sd=0: inwall(s, id, M, L, z, zz, dr, a, c, th=th, seed=sd, zs=[z, z + 1.42, zz], **kw); X = lambda x: T(x, y0, rz=90); L = y1 - y0; ly = lambda y: y - y0
    iw('pe0', X(hx), L, F, U - .16, [(ly(0), 1.5, 2.4)], th=.4, sd=61); iw('pe1', X(hx), L, U, Z - .16, [(ly(0), 1.3, 2.25)], th=.4, sd=62); iw('pw0', X(-hx), L, F, U - .16, [(ly(-3.4), 1.4, 2.3), (ly(1.6), 1.4, 2.3)], th=.4, sd=63); iw('pw1', X(-hx), L, U, Z - .3, [(ly(3.25), 1.4, 2.3), (ly(-3.0), 1.2, 2.2)], th=.4, sd=64)
    cx = hx + .2; Lx = x1 - cx; lx = lambda x: x - cx
    iw('cs0', T(cx, -1.2), Lx, F, U - .16, [(lx(p), 1.05, 2.1) for p in (6.15, 8.85, 11.55)], sd=65); iw('cn0', T(7.6, 1.2), x1 - 7.6, F, U - .16, [(1.7, 1.1, 2.1)], sd=66); iw('cs1', T(cx, -1.2), Lx, U, Z - .16, [(lx(6.6), 1.1, 2.15), (lx(10.6), 1.1, 2.15)], sd=67); iw('cn1', T(7.6, 1.2), x1 - 7.6, U, Z - .16, [(3.6, 1.1, 2.15)], sd=68)
    for i, x in enumerate((7.5, 10.2)): iw(f'cc{i}', X(x), ly(-1.32), F, U - .16, th=.2, sd=70 + i)
    iw('cd1', X(8.6), ly(-1.32), U, Z - .16, th=.2, sd=73); iw('st0', T(7.6, 1.2, rz=90), y1 - 1.2, F, U - .16, th=.24, sd=74); iw('st1', T(7.6, 1.2, rz=90), y1 - 1.2, U, Z - .16, th=.24, sd=75); iw('pw2', X(-8.9), ly(1.0), F, U - .16, [(ly(-3.6), 1.5, 2.4)], th=.3, sd=76)
    for i, (x, op, hg) in enumerate(((6.15, 100, 1), (8.85, 88, -1), (11.55, 96, -1))): door(s, f'cdo{i}', T(cx, -1.2), lx(x), 1.02, 2.06, .24, 'tealv', op, hg, F, 'brown')
    # floors and stairs
    xc = 6.15; run, land = .27, 1.15; ys = y1 - 11 * run - land; hole = (cx - .1, xc + 1.3, ys, y1 + .1); simpledeck(s, 'fl', o, F, 'concrete', 6, 3, kind='fixed')
    deck(s, 'ue', hx - .1, x1 + .1, y0 - .1, y1 + .1, U, 'concrete', 4, 3, hole=hole, ceiling='palow', hp=190, th=.18); deck(s, 'ze', hx - .1, x1 + .1, y0 - .1, y1 + .1, Z, 'soot', 4, 3, hole=hole, ceiling='palow', hp=190, th=.18); deck(s, 'uw', x0 + .2, -hx + .1, y0 - .1, y1 + .1, U, 'soot', 4, 3, ceiling='palow', hp=190, th=.2)
    for i, (a, e) in enumerate(((F, U), (U, Z))): dogleg(s, f'st{i}', T(xc, ys, a), 1.14, e - a, 22, run, land, .1, 'concrete', 1, 'palow'); rail(s, f'rl{i}', [(xc + 1.22, y1), (xc + 1.22, ys - .04)], e)
    rail(s, 'rz', [(cx, ys - .05), (xc - .04, ys - .05)], Z)
    # hall: gallery along the east side, gangway of planks across
    b = MB(); gx = 3.3; quad(b, [(gx, y0, U), (hx - .1, y0, U), (hx - .1, y1, U), (gx, y1, U)], 'concrete', None, None, .7); quad(b, [(gx, y1, U - .16), (hx - .1, y1, U - .16), (hx - .1, y0, U - .16), (gx, y0, U - .16)], 'palow', None, None, .7); quad(b, [(gx, y1, U - .16), (gx, y0, U - .16), (gx, y0, U), (gx, y1, U)][::1], 'concrete', None, None, 9); [strut(b, (hx - .2, y, U - 1.1), (gx + .15, y, U - .2), .09, .12, 'iron') for y in (-4.8, -2.4, 0, 2.2, 4.6)]; s.put(b, 'gal', 'beam', 'concrete', [box((gx + hx) / 2, 0, U - .08, (hx - gx) / 2, y1, .08)], hp=520); rail(s, 'rg0', [(gx + .05, y0 + .1), (gx + .05, 2.5)], U); rail(s, 'rg1', [(gx + .05, 4.0), (gx + .05, y1 - .1)], U)
    b = MB(); [strut(b, (-hx - .1, y, U - .16), (gx + .2, y, U - .16), .16, .2, 'oldcut') for y in (2.75, 3.75)]; n = 27
    for k in range(n): k in (9,) or b.box((-hx + .02 + (k + .5) * (gx + hx) / n, 3.25 + q.uniform(-.05, .05), U - .025), ((gx + hx) / n - .02, 1.5 + q.uniform(-.1, .12), .05), 'planks' if k % 3 else 'oldcut', (0, 0, q.uniform(-1.5, 1.5)), grain=1)
    pillow(b, -3.9, -.8, 2.7, 3.7, U, .07, seed=1); pillow(b, .3, 2.6, 2.8, 3.8, U, .06, seed=4); s.put(b, 'silta', 'beam', 'wood', [box((gx - hx) / 2, 3.25, U - .05, (gx + hx) / 2, .75, .06)], hp=170); b = MB(); [b.box((x, 2.55, U + .5), (.08, .08, 1.0), 'oldcut', grain=2) for x in (-4.2, -1.8, .7, 3.0)]; b.box((-.6, 2.5, U + .95), (7.6, .04, .1), 'oldcut', grain=0); s.put(b, 'kaide', 'panel', 'wood', [box(-.6, 2.53, U + .5, 3.7, .03, .5)], hp=40)
    # what fell into the hall: heaps along the walls, pieces of wall, beams, snow in the middle
    b = MB(); hb = lambda X, Y: F - .03 + max(0, .62 * G_(X, -4.6, 1.3) * (1 - .8 * G_(Y, -3.4, .9) - .8 * G_(Y, 1.6, .9)) + .5 * G_(X, 4.4, .9) * (1 - G_(Y, 0, 1.2)) + .34 * G_(Y, 6.4, 1.2) + .05 * nz(X * 3, Y * 3)); grid(b, -4.35, 4.35, -5.85, 6.6, hb, 'sora', 20, 28); snowover(b, hb, lambda X, Y: -.055 + .17 * G_(X, .3, 2.7) * G_(Y, .6, 4.6) + .07 * nz(X * 1.1, Y * 1.2) + .03 * nz(X * 3.1, Y * 2.9) + .08 * G_(Y, 6.6, 1.0), -4.3, 4.3, -5.8, 6.6, .3)
    litter(b, [(x, y, hb(x, y) if y < 6.6 else .02) for x, y in [(sg * q.uniform(2.9, 4.2), y) for sg in (-1, 1) for y in (-5.4, -4.9, -1.9, -1.2, -.6, 3.1, 3.9, 4.6, 5.3)] + [(q.uniform(-2.6, 2.6), q.uniform(5.2, 7.6)) for _ in range(26)]], 4, 0); s.put(b, 'heaps', 'fixed', 'rock', [box(-4.1, -.9, F + .12, .3, 1.3, .22), box(-4.1, 4.2, F + .12, .3, 1.5, .22)])
    fallen(s, 'k0', -1.9, -2.7, F, 24, 2.7, 1.25, .5, 3, 16); fallen(s, 'k1', 2.1, 1.7, F, -62, 2.3, 1.1, .5, 6, -14); fallen(s, 'k2', -1.6, 8.6, 0, 12, 3.2, 1.3, .55, 8, 20); b = MB(); [strut(b, p, e, .2, .24, 'char') for p, e in (((-3.9, 4.9, U + 1.6), (-1.0, 1.3, F + .1)), ((2.9, -5.2, F + .1), (4.2, -3.2, U - .3)), ((-3.6, -5.5, F + .2), (-2.2, -4.0, U + 1.4)))]; s.put(b, 'palkit', 'fixed', 'log', [mbox(along(p, e), (math.dist(p, e) / 2, 0, 0), (math.dist(p, e) / 2, .1, .12)) for p, e in (((2.9, -5.2, F + .1), (4.2, -3.2, U - .3)), ((-3.6, -5.5, F + .2), (-2.2, -4.0, U + 1.4)))])
    # the slide outside the west wing
    b = MB(); B, f = talus(b, -20.6, -12.7, 2.3, U, 2.7, 3); lip(b, -12.7, y0 - .05, y1 + .05, U, 4); litter(b, [(x, y, f(x, y)) for x, y in ((q.uniform(-20, -12.9), q.uniform(-4.4, 4.4)) for _ in range(70)) if abs(y) > 1.0 or q.random() < .25], 9, 0); [strut(b, (x, y, f(x, y) - .3), (x + dx, y + dy, f(x, y) + dz), .2, .22, 'char') for x, y, dx, dy, dz in ((-14.2, -3.3, 1.2, -.8, 2.1), (-16.4, 3.4, -1.6, .6, 1.2), (-13.4, 3.9, -.4, .5, 1.7))]; s.put(b, 'vyory', 'fixed', 'rock', B); fallen(s, 'k3', -17.8, -4.6, 0, 8, 3.0, 1.5, .55, 12, 24); fallen(s, 'k4', -16.6, 5.2, 0, 175, 2.6, 1.2, .55, 14, 22)
    b = MB(); grid(b, x0 + .02, -9.1, -5.6, 5.6, lambda X, Y: F - .03 + max(0, 2.3 * G_(X, -13.2, 1.6) * G_(Y, 0, 3.4) + .1 * nz(X * 2, Y * 2)), 'sora', 10, 24); s.put(b, 'sisalla', 'fixed', 'rock', [box(-12.4, 0, F + .7, .6, 2.6, .8), box(-11.4, 0, F + .3, .5, 2.3, .4)])
    # rooms
    bunk(s, 'b0', 6.9, -4.95, F, 0, 1); bunk(s, 'b1', 9.6, -4.95, F, 0, 2); bunk(s, 'b2', 11.2, -4.95, F, 180, 3); bunk(s, 'b3', 5.6, -5.3, U, 0, 5); bunk(s, 'b4', 7.6, -5.3, U, 180, 4); b = MB(); hk(b, 'days', (0, -.13, F + 1.75), .9, .45, T(8.85, y0 + .13 - .0, rz=180) if False else T(7.6, -3.6, rz=90)); s.put(b, 'paivat', 'window', 'brick', [box(7.6, -3.6, F + 1.7, .04, .4, .3)], ghost=True, inner=True, hp=30); b = MB(); [(b.lathe([(0, 0), (.13, 0), (.15, .28), (.14, .28), (.12, .02), (0, .02)], 'tin', 10, M=T(x, y, F))) for x, y in ((5.2, -1.8), (7.95, -5.5), (12.5, -1.8))]; s.put(b, 'sangot', 'panel', 'tin', [box(5.2, -1.8, F + .14, .13, .13, .14)], inner=True, hp=10)
    table(s, 'tb', 10.9, 3.9, F, 1.9, .95, 0, mat='darkwood', on=(('lamp', .7, .2),)); b = MB(); quad(b, [(10.3, 3.55, F + .775), (11.1, 3.55, F + .775), (11.1, 4.3, F + .775), (10.3, 4.3, F + .775)], 'holmk', None, [(.75, 0), (1, 0), (1, .25), (.75, .25)]); s.put(b, 'kartta', 'window', 'wood', [box(10.7, 3.9, F + .78, .4, .4, .02)], ghost=True, inner=True, hp=8); chair(s, 'c0', 10.6, 2.95, F, 175, 0, 'darkwood'); chair(s, 'c1', 9.6, 4.0, F, 95, 0, 'darkwood'); roundstove(s, 'uuni', 12.3, 5.2, F, 1.9, .34, 200); goods(s, 'gd', [('box', 8.2, 5.3, F, 1), ('box', 8.3, 4.6, F, 2)])
    sacks(s, 'sk0', 8.8, y0 + .3, U, 3, 1, 5, 0, 3); sacks(s, 'sk1', 11.0, y0 + .3, U, 3, 1, 5, 0, 5); sacks(s, 'sk2', x1 - .3, 0, U, 3, 1, 5, 90, 6); table(s, 'tb1', 10.4, 3.4, U, 1.6, .8, 8, mat='oldcut'); crates(s, 'cr0', [(12.2, 4.9, U, 4, 0, .8), (12.15, 4.85, U + .43, -12, 1, .7), (11.9, -2.2, U, 85, 0, .8)]); sacks(s, 'sk3', 8.6, y0 + .55, Z, 3, 1, 3, 4, 7); sacks(s, 'sk4', x1 - .5, -1.8, Z, 3, 1, 3, 92, 8); crates(s, 'cr1', [(11.6, 4.3, Z, 24, 0, .8)]); sacks(s, 'sk5', -9.6, -4.8, U, 4, 1, 3, 12, 9); sacks(s, 'sk6', -10.6, 4.3, U, 4, 1, 3, -16, 10)
    b = MB(); snowover(b, lambda X, Y: Z, lambda X, Y: -1 if (X < xc + 1.5 and Y > ys - .3) else .03 + .09 * nz(X * .9, Y * .9) + .14 * max(0, abs(Y) - 4.4) + .02 * nz(X * 3, Y * 3.3), cx, x1, y0, y1, .36); s.put(b, 'lumiz', 'fixed', 'snow', [box(9, 0, Z, .1, .1, .02)], ghost=True); b = MB(); snowover(b, lambda X, Y: U, lambda X, Y: -.01 + .10 * nz(X * .9 + 3, Y * .8) + .08 * max(0, -9.5 - X) ** .7 + .14 * max(0, abs(Y) - 4.6) + .025 * nz(X * 3.2, Y * 3), x0 + .3, -hx - .2, y0, y1, .36); s.put(b, 'lumiu', 'fixed', 'snow', [box(-9, 0, U, .1, .1, .02)], ghost=True); b = MB(); litter(b, [(q.uniform(-12.4, -5.2), q.uniform(-5.4, 5.4), .06) for _ in range(34)], 21, U); s.put(b, 'muru', 'beam', 'brick', [box(-9, 0, U, .1, .1, .02)], ghost=True)
    lamp_ = lambda i, x, y, z: bulb(s, x, y, z, id=f'lamp{i}'); lamp_(0, 9.0, 0, F + 2.7); lamp_(1, 10.6, 3.6, F + 2.5)
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'granite', .08, ledge=.62)]; B += steps(b, sides(W, D)[0], W / 2, 4.4, F, 2, 'granite', run=.42) + steps(b, sides(W, D)[1], D / 2, 2.2, F, 2, 'granite', run=.4) + steps(b, sides(W, D)[2], W / 2, 6.6, F, 2, 'sora', run=.6); s.put(b, 'base', 'fixed', 'rock', B)
    b = MB(); O = [p for r_ in outline(W + .1, D + .1, .8, ()) for p in r_]; drift(b, [p for p in O if p[1] > D / 2 - .2 and p[0] > 4.9], 1.5, .8, 3); drift(b, [p for p in O if p[1] > D / 2 - .2 and p[0] < -4.9], 1.5, .8, 5); drift(b, [p for p in O if p[1] < -D / 2 + .2 and p[0] > 2.6], 1.2, .55, 7); drift(b, [p for p in O if p[1] < -D / 2 + .2 and p[0] < -2.6], 1.2, .55, 9); s.put(b, 'kinos', 'fixed', 'snow', [box(0, 0, .02, .1, .1, .02)], ghost=True)
    b = MB(); ybox(b, -2.0, 2.0, -D / 2 - .14, -D / 2 - .10, F + 3.12, F + 3.48, 'dark'); s.put(b, 'kyltti', 'window', 'brick', [box(0, -D / 2 - .1, F + 3.3, 2, .04, .2)], ghost=True, hp=40) if False else None; return s
# ------------------------------------------------------------------ the church
def onion_(b, x, y, z, r, mat='tingreen', snow=True, cross_=True, M=None, seg=16):
    b.lathe([(r * .56, -.3), (r * .52, .0), (r * .64, .08), (r * .95, r * .55), (r, r * .95), (r * .82, r * 1.45), (r * .42, r * 1.95), (r * .15, r * 2.4), (0, r * 2.62)], mat, seg, M=(M or I4) @ T(x, y, z))
    if cross_: Zc = z + r * 2.5; c = max(.035, r * .10); [b.box((x, y, Zc + r * h), (c * sx if sx > 1 else c, c, c if sx > 1 else r * 2.0), 'brass', (0, ry, 0), M=M) for h, sx, ry in ((.95, 1, 0), (1.35, r * 1.1 / c, 0), (1.66, r * .55 / c, 0), (.72, r * .7 / c, 20))]
def grille(s, id, M, x, w, z0, z1, th, rise, seed=0):
    """Arched church window: iron grille, stone sill, white surround. The glass is gone."""
    b = MB(); [b.tube([(x + w * k, .04, z0), (x + w * k, .04, z1 - rise * (abs(k) * 2) ** 2 * .9)], .012, 'iron', 4, caps=False, M=M) for k in (-.3, -.1, .1, .3)]; [b.tube([(x - w / 2, .04, z), (x + w / 2, .04, z)], .012, 'iron', 4, caps=False, M=M) for z in np.arange(z0 + .5, z1 - rise, .62)]; ybox(b, x - w / 2 - .16, x + w / 2 + .16, -th / 2 - .11, -.05, z0 - .14, z0 + .004, 'whitel', M); frost(b, x - w / 2 - .14, x + w / 2 + .14, -th / 2 - .1, -.06, z0, .1, M, x); [ybox(b, x + sg * (w / 2 + .12) - .12, x + sg * (w / 2 + .12) + .12, -th / 2 - .06, -th / 2 + .02, z0, z1 - rise, 'whitel', M) for sg in (-1, 1)]; icicles(s, '', x, -th / 2 - .09, z0 - .13, w, 4, seed, M, b); s.put(b, id, 'window', 'steel', [mbox(M, (x, 0, (z0 + z1) / 2), (w / 2, th / 2, (z1 - z0) / 2))], ghost=True, hp=26)
def kirkko():
    """Stone church that was a grain store before the war. The dome has fallen in: the flag stands under the open sky in the nave. Bell tower with stairs over the entrance; from its first floor one gets over the loft of the refectory to the choir above the nave."""
    s = town('kirkko'); s.sky = .84; F, N, Z, th = .6, 11.6, 8.4, .75; out, inn = 'paloc', ['palod2', 'palow']; o = Ruin(s, N, N, th, 2.2); o.reveal = 'palow'; x0, x1, y0, y1 = inner(o); q = random.Random(31); zw = [F, F + 1.6, 4.6, Z]; tri = ['palod2', 'palow', 'palow']; cr = [(0, .16, .1), (.16, .34, .22), (.34, .46, .32)]
    def smoke(p, N_): x, y, z = p; return min(1, .05 + .30 * max(0, min(1, (z - 6.2) / 2.2)) * (1 if abs(x) < 6.2 and y > -6 else .2) + (.5 * math.exp(-((x - 4.5) ** 2 + (z - 6) ** 2) / 5) if y > 4 else 0) + .28 * max(0, 1 - z / 1.0) * (1 if max(abs(x), abs(y)) > 5.7 else .3))
    s.smoke = smoke
    # nave
    wz = (F + 1.25, F + 4.1); ew = [(p, 1.15, *wz) for p in (-3.5, 3.5)]
    for d, sd in (('e', 1), ('o', 2)): o.run(d + '0', d, y0, y1, F, Z, out, tri, ew, [(0, 1.6, 2.75)], sd, zw)
    o.run('s0', 's', -N / 2, N / 2, F, Z, out, tri, [(0, 1.5, 4.62, 6.75)], [(0, 2.5, 3.1)], 3, zw); o.run('n0', 'n', -N / 2, N / 2, F, Z, out, tri, [(-4.35, 1.0, F + 1.25, F + 3.4)], [(0, 4.6, 4.2)], 4, zw)
    for d in 'eo':
        M = o.F[d]; u0 = 0
        for i, (p, w, a, e) in enumerate(ew): grille(s, f'{d}g{i}', M, o.u(d, p), w, a, e, th, .5, i); archtop(s, f'{d}a{i}', M, o.u(d, p), w - .02, e, .5, th, out, 'palow', 'whitel')
        archtop(s, d + 'ad', M, o.u(d, 0), 1.58, F + 2.75, .5, th, out, 'palow', 'whitel'); b = MB(); u = o.u(d, 0); [ybox(b, u + sg * 1.02 - .2, u + sg * 1.02 + .2, -th / 2 - .14, -th / 2 + .02, F, F + 2.9, 'whitel', M) for sg in (-1, 1)]; b.prism([(-1.5, 0), (1.5, 0), (0, .95)], .24, 'whitel', M @ T(u, -th / 2 - .08, F + 3.0, rz=90), ch=.01) if False else None; ybox(b, u - 1.4, u + 1.4, -th / 2 - .22, -th / 2 + .02, F + 2.9, F + 3.12, 'whitel', M); frost(b, u - 1.4, u + 1.4, -th / 2 - .2, -th / 2, F + 3.12, .14, M, 3); s.put(b, d + 'portal', 'window', 'brick', [mbox(M, (u, -th / 2 - .1, F + 1.5), (1.2, .12, 1.5))], ghost=True, hp=80)
    M = o.F['s']; archtop(s, 'sa', M, o.u('s', 0), 2.48, F + 3.1, .7, th, out, 'palow', 'whitel'); M = o.F['n']; archtop(s, 'na', M, o.u('n', 0), 4.58, F + 4.2, 1.3, th, 'palow', 'palow', None); grille(s, 'ng', M, o.u('n', -4.35), 1.0, F + 1.25, F + 3.4, th, .4, 7); archtop(s, 'naa', M, o.u('n', -4.35), .98, F + 3.4, .4, th, out, 'palow', 'whitel')
    b = MB(); moulding(b, o, Z - .46, cr, 'whitel', 'seno'); moulding(b, o, 5.4, [(0, .14, .07)], 'whitel', 'eno'); [ybox(b, u_ - .34, u_ + .34, -.1, .02, F, Z - .46, 'whitel', M_) for d, M_ in zip('seno', sides(N, N)) for u_ in ((.36, N - .36) if d in 'sn' else (.36, 3.95, N - 3.95, N - .36))]; hoops(s, b, 'band', 'brick')
    # roof round the hole, and what is left of the drum and the dome
    P, ov, R = 25, .42, 3.25; Lr = (N / 2 + ov - R) / math.cos(rad(P)); zt = Z + (N / 2 - R) * math.tan(rad(P))
    for i, d in enumerate('seno'): pslope(s, 'r' + d, slopeN('w' if d == 'o' else d, N, N, Z, P, ov), [(-N / 2 - ov, 0), (N / 2 + ov, 0), (R, Lr), (-R, Lr)], 5, 2, 'tingreen', 'planks', (0,), 'whitel', 90)
    [ridgecap(s, f'h{i}', (sx * (N / 2 + ov), sy * (N / 2 + ov), Z - ov * math.tan(rad(P)) + .06), (sx * R, sy * R, zt + .06), 'tingreen') for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1)))]
    Hd = [.5, .2, 1.9, 3.0, 3.05, 3.0, 2.8, 1.4]; Ro = 3.35; pt = lambda k, r: (math.cos(rad(22.5 + 45 * k)) * r, math.sin(rad(22.5 + 45 * k)) * r)
    for k in range(8):
        p, e = pt(k, Ro), pt(k + 1, Ro); Lk = math.dist(p, e); M = T(p[0], p[1], 0, rz=math.degrees(math.atan2(e[1] - p[1], e[0] - p[0]))); h0, h1 = Hd[k], Hd[(k + 1) % 8]; edge(s, f'dr{k}', M, Lk, zt - .45, lambda x, h0=h0, h1=h1: .5 + h0 + (h1 - h0) * x / Lk, 'whitel', 'palow', .42, 2, 60 + k, 170)
    b = MB(); m = 32; ring = []  # sheet round the foot of the drum closes the hole in the roof
    for r_, z_ in ((3.0, zt + .30), (3.5, zt + .16), (3.95, 0)):
        for i in range(m): c, d = math.cos(2 * math.pi * i / m), math.sin(2 * math.pi * i / m); k = 1 if z_ else 1 / max(abs(c), abs(d)); x_, y_ = c * r_ * k, d * r_ * k; ring.append((x_, y_, z_ or zt + .07 - (max(abs(x_), abs(y_)) - R) * math.tan(rad(P))))
    F_ = [(j * m + i, (j + 1) * m + i, (j + 1) * m + (i + 1) % m, j * m + (i + 1) % m) for j in range(2) for i in range(m)]; b.add(ring, F_, [[(ring[g][0], ring[g][1]) for g in f] for f in F_], 'tingreen', True); s.put(b, 'helma', 'roof', 'steel', [box(sx * 3.55, sy * 3.55, zt - .02, .3 if sx else 3.6, .3 if sy else 3.6, .1) for sx, sy in ((-1, 0), (1, 0), (0, -1), (0, 1))], hp=260)
    b = MB(); pr = lambda t: (Ro + .12 - .0 * t) * (1.0 + .16 * math.sin(min(1, t * 1.6) * math.pi) - .78 * max(0, t - .35) ** 1.35); zr = lambda t: zt + 2.95 + 4.6 * t; seg = 24
    for k in range(seg):  # ribs of the dome, sheet left on the sheltered side
        a = 360 * k / seg; lean = max(0, math.cos(rad(a - 205))); top = .95 if lean > .75 else .62 if lean > .45 else .3 if lean > .15 else 0
        if top and k % 2 == 0: b.tube([(math.cos(rad(a)) * pr(t), math.sin(rad(a)) * pr(t), zr(t)) for t in np.linspace(0, top, 8)], .045, 'iron', 5)
        cov = (.5 if lean > .8 else .34 if lean > .5 else .16 if lean > .3 else 0) * q.uniform(.75, 1.15); n = 5
        if cov: v = [(math.cos(rad(a + d * 360 / seg)) * (pr(t) + .03), math.sin(rad(a + d * 360 / seg)) * (pr(t) + .03), zr(t) + (q.uniform(-.12, .12) if t == cov else 0)) for t in [cov * i / n for i in range(n)] + [cov] for d in (0, 1)]; F_ = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]; b.add(v, F_, [[(v[g][2], g % 2 * .8) for g in f] for f in F_], 'tingreen', True); b.add(v, [f[::-1] for f in F_], [[(v[g][2], g % 2 * .8) for g in f[::-1]] for f in F_], 'planks', True)
    [b.tube([(math.cos(rad(a)) * pr(t), math.sin(rad(a)) * pr(t), zr(t)) for a in np.linspace(130, 280, 11)], .03, 'iron', 4, caps=False) for t in (.02, .3)]; b.tube([(math.cos(rad(a)) * pr(.6), math.sin(rad(a)) * pr(.6), zr(.6)) for a in np.linspace(165, 245, 7)], .03, 'iron', 4, caps=False); b.tube([(math.cos(rad(a)) * (Ro - .02), math.sin(rad(a)) * (Ro - .02), zt + 2.93) for a in np.linspace(126, 284, 15)], .15, 'whitel', 6, caps=True); s.put(b, 'kupoli', 'roof', 'steel', [box(-2.6, -1.4, zt + 3.8, .5, 1.4, .8)], hp=260)
    # vault: pale blue plaster rising from the walls to the hole
    sq = []; m = 24
    for r_, z, k in ((x1, 6.7, 1.0), (4.65, 7.55, .85), (3.85, 8.1, .45), (3.05, 8.5, 0)): sq.append([(c * r_ * ((1 / max(abs(c), abs(d))) * k + (1 - k)), d * r_ * ((1 / max(abs(c), abs(d))) * k + (1 - k)), z) for c, d in ((math.cos(2 * math.pi * (i + .5) / m), math.sin(2 * math.pi * (i + .5) / m)) for i in range(m))])
    for part in range(4):
        b = MB(); v = [p for R_ in sq for p in R_]; F_ = [(j * m + i, (j + 1) * m + i, (j + 1) * m + (i + 1) % m, j * m + (i + 1) % m) for j in range(3) for i in range(part * 6, part * 6 + 6)]; b.add(v, F_, [[(v[g][0] + v[g][2], v[g][1] + v[g][2] * .6) for g in f] for f in F_], 'palov', True); a = rad(part * 90 + 45); s.put(b, f'holvi{part}', 'beam', 'brick', [box(math.cos(a) * 5.6, math.sin(a) * 5.6, 7.9, .9, .9, .3)], hp=280)
    # little domes on the corners: one is missing, it lies in the snow outside
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1))): b = MB(); c = (sx * 4.55, sy * 4.55); zc = Z + (N / 2 - 4.55) * math.tan(rad(P)); b.lathe([(.78, -.4), (.78, .12), (.68, .16), (.68, 1.55), (.82, 1.6), (.82, 1.74), (.5, 1.8)], 'whitel', 12, M=T(*c, zc)); onion_(b, *c, zc + 1.95, .86); [ybox(b, -.12, .12, -.70, -.66, .45, 1.3, 'dark', T(*c, zc, rz=a)) for a in range(0, 360, 90)]; s.put(b, f'torni{i}', 'roof', 'steel', [box(*c, zc + .8, .6, .6, .9), box(*c, zc + 2.8, .6, .6, .9)], hp=150)
    b = MB(); K = T(8.6, 6.4, .3, rz=40) @ T(rx=74); onion_(b, 0, 0, -.6, .86, M=K); drift(b, [(8.6 + 1.1 * math.cos(a), 6.4 + 1.0 * math.sin(a), math.cos(a), math.sin(a)) for a in np.linspace(0, 6.283, 13)], 1.1, .5, 3); s.put(b, 'pudonnut', 'fixed', 'steel', [box(8.7, 6.3, .5, .7, .8, .55)])
    # apse, breached on the west side
    ra, ta = 3.55, .6; A_ = [(math.cos(rad(36 * k)) * ra, N / 2 - .1 + math.sin(rad(36 * k)) * ra) for k in range(6)]
    for k, (p, e) in enumerate(zip(A_, A_[1:])):
        Lk = math.dist(p, e); M = T(p[0], p[1], 0, rz=math.degrees(math.atan2(e[1] - p[1], e[0] - p[0]))) @ T(0, ta / 2)
        if k == 3: edge(s, 'apr', M @ T(0, -ta / 2), Lk, F, lambda x: .05 + 4.4 * G_(x, 0, .36) + .10 * G_(x, Lk, .5), out, 'palow', ta, 4, 71, 200); continue
        w_ = [(Lk / 2, .85, F + 1.3, F + 3.3)] if k in (1, 4) else []; wall(s, f'ap{k}', M, Lk, F, 5.2, w_, (), out, ['palod2', 'palow'], th=ta, step=2.5, zs=[F, F + 1.6, 5.2], corner=(0, 0), trim=None, frames=False, make=partial(mpanel, reveal='palow'), mat='brick', core='brick', seed=80 + k)
        for w in w_: grille(s, f'apg{k}', M, w[0], w[1], w[2], w[3], ta, .4, k); archtop(s, f'apa{k}', M, w[0], w[1] - .02, w[3], .4, ta, out, 'palow', 'whitel')
    b = MB(); top = (0, N / 2 + .0, 7.3)
    for k in range(5):
        if k == 3: continue
        p, e = [(math.cos(rad(36 * j)) * (ra + .35), N / 2 - .1 + math.sin(rad(36 * j)) * (ra + .35), 5.12) for j in (k, k + 1)]; quad(b, [p, e, top, top], 'tingreen', None, [(0, 0), (2, 0), (1, 4), (1, 4)]) if False else b.add([p, e, top], [(0, 1, 2), (2, 1, 0)], [[(0, 0), (0, 2.2), (4, 1.1)], [(4, 1.1), (0, 2.2), (0, 0)]], 'tingreen'); mid = lambda t, u: tuple((p[i] * (1 - u) + e[i] * u) * (1 - t) + top[i] * t for i in range(3)); v = [(*mid(t, u)[:2], mid(t, u)[2] + (.02 if t in (.03, .8) or u in (.04, .96) else .13)) for t in (.03, .2, .5, .8) for u in (.04, .3, .7, .96)]; F_ = [(j * 4 + i, j * 4 + i + 1, (j + 1) * 4 + i + 1, (j + 1) * 4 + i) for j in range(3) for i in range(3)]; b.add(v, F_, [[(v[g][0], v[g][1]) for g in f] for f in F_], 'snowcap', True); [b.tube([(*A_[j], 5.1), (A_[j][0] * .1, N / 2 + (A_[j][1] - N / 2) * .1, 7.1)], .05, 'oldcut', 4, caps=False) for j in (k, k + 1)]
    s.put(b, 'apk', 'roof', 'wood', [box(0, N / 2 + 1.4, 5.9, 2.2, 1.2, .35)], hp=110); b = MB(); n = 10; f = [(math.cos(math.pi * i / n) * ra, N / 2 + math.sin(math.pi * i / n) * ra, F) for i in range(n + 1)]; b.add(f, [tuple(range(n + 1))], [[(p[0], p[1]) for p in f]], 'stone', False); f2 = [(p[0] * 1.04, N / 2 + (p[1] - N / 2) * 1.04, z) for z in (-.9, F) for p in f]; F_ = [(i, i + 1, i + n + 2, i + n + 1) for i in range(n)]; b.add(f2, F_, [[(i * .9, f2[g][2]) for i, g in zip((k, k + 1, k + 1, k), f_)] for k, f_ in enumerate(F_)], 'granite', False); s.put(b, 'apl', 'fixed', 'rock', [box(0, N / 2 + 1.0, F / 2 - .3, 2.9, 1.2, F / 2 + .3), box(0, N / 2 + 2.5, F / 2 - .3, 1.8, .7, F / 2 + .3)])
    # tower: entrance and stairs below, bells above
    q0 = -N / 2 - 5.6 - 3.3; tw, tt, L1, L2, ZT = 6.6, .75, 4.5, 8.3, 12.2
    with s.at(T(0, q0), 't'):
        t = Ruin(s, tw, tw, tt, 2.4); t.reveal = 'palow'; a0, a1, b0, b1 = inner(t); H = tw / 2
        t.run('s0', 's', -H, H, F, L1, out, inn, (), [(1.0, 1.55, 2.7)], 91, [F, F + 1.6, L1]); t.run('n0', 'n', -H, H, F, L1, 'palow', inn, (), [(1.0, 1.55, 2.5)], 92, [F, F + 1.6, L1])
        for d, i in (('e', 0), ('o', 1)): ws = [(-.9 if i == 0 else -1.75, .7, F + 1.35, F + 2.8)]; t.run(d + '0', d, b0, b1, F, L1, out, inn, ws, (), 93 + i, [F, F + 1.6, L1]); [(grille(s, f'{d}g{k}', t.F[d], t.u(d, w[0]), w[1], w[2], w[3], tt, .3, k), archtop(s, f'{d}a{k}', t.F[d], t.u(d, w[0]), w[1] - .02, w[3], .3, tt, out, 'palow', 'whitel')) for k, w in enumerate(ws)]
        w1 = {'s': [(.6, .95, L1 + 1.05, L1 + 2.75)], 'e': [(-.4, .95, L1 + 1.05, L1 + 2.75)], 'o': [(-1.75, .8, L1 + 1.05, L1 + 2.6)], 'n': []}
        for i, d in enumerate('seno'): t.run(d + '1', d, *((-H, H) if d in 'sn' else (b0, b1)), L1, L2, out, 'palow', w1[d], [(.62, 1.15, 2.08)] if d == 'n' else (), 95 + i); [(grille(s, f'{d}h{k}', t.F[d], t.u(d, w[0]), w[1], w[2], w[3], tt, .4, k + 5), archtop(s, f'{d}b{k}', t.F[d], t.u(d, w[0]), w[1] - .02, w[3], .4, tt, out, 'palow', 'whitel')) for k, w in enumerate(w1[d])]
        for i, d in enumerate('seno'): t.run(d + '2', d, *((-H, H) if d in 'sn' else (b0, b1)), L2, ZT, 'whitel', 'palow', [(0, 2.1, L2 + .95, L2 + 3.35)], (), 99 + i); archtop(s, d + 'c', t.F[d], t.u(d, 0), 2.08, L2 + 3.35, .95, tt, 'whitel', 'palow', 'trimstone')
        archtop(s, 'sa', t.F['s'], t.u('s', 1.0), 1.53, F + 2.7, .5, tt, out, 'palow', 'whitel')
        b = MB(); [moulding(b, t, z - .2, [(0, .12, .08), (.12, .3, .18)], 'whitel', 'seo') for z in (L1, L2)]; moulding(b, t, ZT - .42, cr, 'whitel', 'seno'); [ybox(b, u_ - .3, u_ + .3, -.1, .02, a, e, 'whitel', M_) for d, M_ in zip('seo', [sides(tw, tw)[k] for k in (0, 1, 3)]) for u_ in (.32, tw - .32) for a, e in ((F, L1 - .2), (L1 + .1, L2 - .2))]; [ybox(b, tw / 2 - 1.2, tw / 2 + 1.2, -.12, .02, L2 + .84, L2 + .97, 'trimstone', M_) for M_ in sides(tw, tw)]; hoops(s, b, 'band', 'brick'); [(lambda b: (frost(b, tw / 2 - 1.05, tw / 2 + 1.05, .02, .7, L2 + .97, .12, M_, i), s.put(b, f'sn{i}', 'window', 'snow', [mbox(M_, (tw / 2, .35, L2 + 1), (1, .3, .05))], ghost=True, hp=20)))(MB()) for i, M_ in enumerate(sides(tw, tw))]
        simpledeck(s, 'fl', t, F, 'stone', 2, 2, kind='fixed'); xc, run, land = a0 + 1.12, .262, 1.1; ys = b1 - 10 * run - land; hole = (a0 - .1, xc + 1.1, ys, b1 + .1)
        for i, (za, ze) in enumerate(((F, L1), (L1, L2))): simpledeck(s, f'u{i}', t, ze, 'planks', 2, 2, hole=hole, th=.16, ceiling='planks'); dogleg(s, f'st{i}', T(xc, ys, za), 1.05, ze - za, 20, run, land, .1, 'floor', 1, 'planks'); rail(s, f'rl{i}', [(xc + 1.12, b1), (xc + 1.12, ys - .02)], ze, mat='darkwood')
        rail(s, 'rz', [(a0, ys - .03), (xc - .04, ys - .03)], L2, mat='darkwood'); b = MB(); [strut(b, (x, b0 - .1, ZT - .5), (x, b1 + .1, ZT - .5), .2, .24, 'oldcut') for x in (.3, 1.7)]; bell(b, 1.0, -.3, ZT - 1.05, .56); strut(b, (.1, -.3, ZT - .72), (1.9, -.3, ZT - .72), .16, .2, 'oldcut'); s.put(b, 'kello', 'beam', 'steel', [box(1.0, -.3, ZT - 1.4, .45, .45, .5)] + [box(x, 0, ZT - .5, .1, b1, .12) for x in (.3, 1.7)], hp=600); b = MB(); [bell(b, x, 1.6, ZT - .95, r_) for x, r_ in ((.4, .24), (1.0, .2), (1.55, .17))]; strut(b, (.1, 1.6, ZT - .72), (1.9, 1.6, ZT - .72), .12, .14, 'oldcut'); s.put(b, 'kellot', 'beam', 'steel', [box(1.0, 1.6, ZT - 1.0, .8, .2, .25)], hp=300)
        r2 = 3.95; spire(s, 'sk', (0, 0), [(r2 * 1.08, ZT + .02), (r2 * 1.06, ZT + .14), (r2 * .8, ZT + 1.1), (r2 * .42, ZT + 3.9), (.55, ZT + 6.2), (.5, ZT + 6.9)], 'tingreen', 8, 22.5, 320, False); b = MB()
        for k in range(8):
            A2 = T(rz=22.5 + 45 * k); v = [(math.cos(rad(a)) * (r_ + .05), math.sin(rad(a)) * (r_ + .05), z) for r_, z in ((r2 * 1.02, ZT + .2), (r2 * .90, ZT + .75 + .1 * (k % 3)), (r2 * .76, ZT + 1.32 + .3 * ((k * 5) % 3))) for a in (3, 15, 30, 42)]; v = [(x, y, z + (.09 if 0 < i % 4 < 3 and i > 3 else 0)) for i, (x, y, z) in enumerate(v)]; F_ = [(j * 4 + i, j * 4 + i + 1, (j + 1) * 4 + i + 1, (j + 1) * 4 + i) for j in range(2) for i in range(3)]; b.add(v, F_, [[(v[g][0], v[g][1]) for g in f] for f in F_], 'snowcap', True, A2)
        onion_(b, 0, 0, ZT + 7.0, .95); s.put(b, 'huippu', 'roof', 'steel', [box(0, 0, ZT + 8.2, .7, .7, 1.2)], hp=240); [bulb(s, 1.2, -.4, F + 2.9, id='lamp0'), bulb(s, 1.2, .2, L1 + 2.6, id='lamp1')]; sacks(s, 'sk0', .9, b0 + .3, L2, 3, 1, 3, 0, 11); crates(s, 'cr', [(2.0, 1.9, L2, 10, 0, .7)]); goods(s, 'gd', [('box', 2.0, -1.9, L1, 1), ('barrel', 2.1, 1.7, L1, 2)])
        b = MB(); B = [foot(b, -H, H, -H, H, F, 'granite', .08, ledge=.76)]; B += steps(b, sides(tw, tw)[0], t.u('s', 1.0), 2.9, F, 3, 'granite', run=.36); s.put(b, 'base', 'fixed', 'rock', B)
        b = MB(); hk(b, 'zerno', (0, 0, 0), 2.7, .45, T(1.0, -H - .16, F + 3.32)); ybox(b, -.38, 2.38, -H - .15, -H - .1, F + 3.07, F + 3.57, 'oldcut'); frost(b, -.4, 2.4, -H - .17, -H - .06, F + 3.57, .09); s.put(b, 'kyltti', 'panel', 'wood', [box(1.0, -H - .1, F + 3.32, 1.4, .06, .25)], hp=24)
    # refectory: low hall between tower and nave, with a loft one can walk through
    c0 = -N / 2 - 2.8; rw, rd, rt, Pr = 8.0, 5.6, .6, 43
    with s.at(T(0, c0), 'v'):
        v_ = Ruin(s, rw, rd, rt, 2.0); v_.reveal = 'palow'; wr = [(p, 1.0, F + 1.25, F + 3.0) for p in (-1.35, 1.35)]
        for i, d in enumerate('eo'): v_.run(d + '0', d, -rd / 2 + rt, rd / 2 - rt, F, L1, out, inn, wr, (), 111 + i, [F, F + 1.6, L1]); [(grille(s, f'{d}g{k}', v_.F[d], v_.u(d, w[0]), w[1], w[2], w[3], rt, .4, k + 3), archtop(s, f'{d}a{k}', v_.F[d], v_.u(d, w[0]), w[1] - .02, w[3], .4, rt, out, 'palow', 'whitel')) for k, w in enumerate(wr)]
        b = MB(); B = []
        for sx in (-1, 1):
            for sy in (-1, 1): a, e = sorted((sx * 3.2, sx * 4.0)); c, d = sorted((sy * (rd / 2), sy * (rd / 2 - rt))); ybox(b, a, e, c, d, F, L1, 'paloc'); B.append(box((a + e) / 2, (c + d) / 2, (F + L1) / 2, .4, rt / 2, (L1 - F) / 2))
        s.put(b, 'kulmat', 'wall', 'brick', B, hp=600); b = MB(); [moulding(b, v_, L1 - .3, [(0, .12, .08), (.12, .3, .18)], 'whitel', d) for d in 'eo']; hoops(s, b, 'band', 'brick')
        deck(s, 'fl', -rw / 2 + rt, rw / 2 - rt, -rd / 2, rd / 2, F, 'stone', 3, 2, 'fixed'); deck(s, 'u', -rw / 2 + .3, rw / 2 - .3, -rd / 2, rd / 2, L1, 'planks', 4, 3, th=.18, ceiling='palow', hp=150); z_ = L1 + .02
        for i, sx in enumerate((-1, 1)): pslope(s, f'r{i}', slopeN('e' if sx > 0 else 'w', rw, rd, L1, Pr, .45), [(-rd / 2, 0), (rd / 2, 0), (rd / 2, (rw / 2 + .45) / math.cos(rad(Pr))), (-rd / 2, (rw / 2 + .45) / math.cos(rad(Pr)))], 4, 2, 'tingreen', 'planks', (0,), 'whitel', 80)
        ridgecap(s, 'hj', (0, -rd / 2, L1 + rw / 2 * math.tan(rad(Pr)) + .1), (0, rd / 2, L1 + rw / 2 * math.tan(rad(Pr)) + .1), 'tingreen'); b = MB(); [(strut(b, (0, y, L1 + rw / 2 * math.tan(rad(Pr)) - .15), (sx * rw / 2 * .97, y, L1 + .02), .14, .16, 'oldcut')) for y in (-1.6, 0, 1.6) for sx in (-1, 1)]; s.put(b, 'parrut', 'beam', 'wood', [box(sx * 2.0, 0, L1 + 1.75, 1.0, 2.2, .1) for sx in (-1, 1)], ghost=True, hp=200); goods(s, 'gd', [('box', 2.3, -1.6, L1, 4), ('box', -2.3, 1.4, L1, 5)])
        for k, (x, y) in enumerate(((-2.75, -1.7), (-2.75, .3))): b = MB(); [ybox(b, x - .55, x + .55, y + a, y + a + .05, F, F + 1.05, 'oldcut') for a in (-.85, .8)]; [ybox(b, x + a, x + a + .05, y - .85, y + .85, F, F + 1.05, 'oldcut') for a in (-.55, .5)]; grid(b, x - .5, x + .5, y - .8, y + .8, lambda X, Y: F + .72 + .16 * nz(X * 2 + k, Y * 2) + .1 * (X - x), 'olki2', 5, 7); s.put(b, f'laari{k}', 'panel', 'wood', [box(x, y, F + .52, .55, .85, .52)], inner=True, hp=130)
        b = MB(); [sack(b, 2.9 - (k % 2) * .5, -1.9 + (k // 2) * .55, F, k, rz=20 * k) for k in range(8)]; [sack(b, 2.6 + (k % 2) * .2, -1.7 + k * .42, F + .62, 20 + k, lie=True, rz=88) for k in range(4)]; s.put(b, 'sakit', 'panel', 'sandbag', [box(2.65, -1.05, F + .4, .5, 1.2, .4)], inner=True, hp=170); bulb(s, 0, 0, F + 2.8, id='lamp0')
        b = MB(); s.put((lambda b: (foot(b, -rw / 2, rw / 2, -rd / 2, rd / 2, F, 'granite', .08, ledge=.62), b)[1])(b), 'base', 'fixed', 'rock', [box(0, 0, F / 2 - .45, rw / 2 + .08, rd / 2, F / 2 + .445)])
    # choir over the entrance to the nave
    zc = L1 + .0; b = MB(); yc = y0 + 1.9; ybox(b, -3.4, 3.4, y0 - .05, yc, zc - .16, zc, 'planks'); [ybox(b, -3.4, 3.4, y, y + .16, zc - .36, zc - .16, 'oldcut') for y in (y0 + .1, yc - .2)]; s.put(b, 'parvi', 'beam', 'wood', [box(0, (y0 + yc) / 2, zc - .09, 3.4, (yc - y0) / 2 + .04, .09)], hp=260); b = MB(); [b.lathe([(.12, 0), (.12, .1), (.08, .16), (.08, zc - F - .55), (.13, zc - F - .42), (.13, zc - F - .36)], 'whitel', 10, M=T(x, yc - .12, F)) for x in (-3.2, 3.2)]; s.put(b, 'parvip', 'panel', 'wood', [box(x, yc - .12, (F + zc) / 2 - .1, .09, .09, (zc - F) / 2 - .1) for x in (-3.2, 3.2)], hp=190); b = MB(); ybox(b, -3.4, 3.4, yc - .07, yc, zc + .82, zc + .92, 'white'); [ybox(b, -3.4 + k * .4, -3.4 + k * .4 + .3, yc - .05, yc - .02, zc, zc + .84, 'whitev') for k in range(17) if k not in (11, 12)]; s.put(b, 'parvik', 'panel', 'wood', [box(0, yc - .03, zc + .46, 3.4, .04, .46)], hp=46)
    b = MB(); [ybox(b, sx * 3.4 - .03, sx * 3.4 + .03, y0, yc, zc + (.82 if k else 0), zc + (.92 if k else .82), 'white' if k else 'whitev') for sx in (-1, 1) for k in (0, 1)]; s.put(b, 'parvis', 'panel', 'wood', [box(sx * 3.4, (y0 + yc) / 2, zc + .46, .04, (yc - y0) / 2, .46) for sx in (-1, 1)], hp=40)
    # nave inside: screen before the altar, the fallen dome, snow
    simpledeck(s, 'fl', o, F, 'stone', 3, 3, kind='fixed'); ysc = 4.15
    for sx in (-1, 1):
        b = MB(); a, e = sx * 1.0, sx * 4.9; m_ = (a + e) / 2; hh = 3.7 if sx < 0 else 2.6; ybox(b, min(a, e), max(a, e), ysc, ysc + .12, F, F + hh, 'bluetrim'); [ybox(b, min(a, e) - .05, max(a, e) + .05, ysc - .07, ysc + .16, F + z, F + z + .13, 'brass') for z in (.75, 2.35) + ((3.6,) if sx < 0 else ())]
        for k in range(3):
            x = a + sx * (.65 + k * 1.3); ybox(b, x - .46, x + .46, ysc - .05, ysc + .01, F + .98, F + 2.2, 'brass'); ybox(b, x - .37, x + .37, ysc - .06, ysc, F + 1.07, F + 2.11, 'darkwood'); (sx < 0) and (ybox(b, x - .4, x + .4, ysc - .05, ysc + .01, F + 2.62, F + 3.42, 'brass'), ybox(b, x - .32, x + .32, ysc - .06, ysc, F + 2.7, F + 3.34, 'darkwood')); ybox(b, x - .5, x + .5, ysc - .03, ysc, F + .1, F + .62, 'tealv')
        s.put(b, 'seula' + 'ba'[sx < 0], 'panel', 'wood', [box(m_, ysc + .06, F + hh / 2, 1.95, .08, hh / 2)], inner=True, hp=90)
    b = MB(); ybox(b, -1.05, 1.05, ysc - .02, ysc + .14, F + 2.5, F + 3.7, 'bluetrim'); ybox(b, -1.15, 1.15, ysc - .08, ysc + .18, F + 3.68, F + 3.82, 'brass'); ybox(b, -.42, .42, ysc - .05, ysc, F + 2.72, F + 3.5, 'brass'); ybox(b, -.34, .34, ysc - .06, ysc, F + 2.8, F + 3.42, 'darkwood'); s.put(b, 'seulac', 'panel', 'wood', [box(0, ysc + .06, F + 3.1, 1.05, .08, .6)], inner=True, hp=60); b = MB(); ybox(b, -.75, .75, 6.6, 7.4, F, F + 1.0, 'linen'); ybox(b, -.82, .82, 6.54, 7.46, F + .98, F + 1.06, 'oldcut'); s.put(b, 'alttari', 'panel', 'wood', [box(0, 7.0, F + .53, .8, .45, .53)], inner=True, hp=70)
    hb = lambda X, Y: F - .03 + max(0, .75 * G_(math.hypot(X * .9 - .2, Y + .2), 3.3, .75) * (1 - G_(X, -5, 1.6) * G_(Y, 0, 1.3)) * (1 - G_(X, 5, 1.6) * G_(Y, 0, 1.3)) * (1 - G_(Y, -4, 1.4) * G_(X, 0, 1.6)) * (1 - G_(Y, 3.6, 1.2) * G_(X, 0, 1.4)) * (.6 + .5 * nz(X * .8, Y * .8)) + .04 * nz(X * 3, Y * 3)); b = MB(); grid(b, -4.95, 4.95, -4.4, 4.1, hb, 'sora', 24, 20); snowover(b, hb, lambda X, Y: -.05 + .24 * G_(math.hypot(X + .4, Y - .1), 0, 3.0) + .06 * nz(X * 1.2, Y * 1.2) + .03 * nz(X * 3.3, Y * 3), -4.6, 4.6, -4.2, 4.0, .32)
    litter(b, [(math.cos(a) * r_, math.sin(a) * r_, hb(math.cos(a) * r_, math.sin(a) * r_) - F + .04) for a, r_ in ((q.uniform(0, 6.28), q.uniform(2.2, 4.3)) for _ in range(46)) if not (abs(math.sin(a) * r_) < 1.0 and abs(math.cos(a) * r_) > 2.6)], 8, F, ('brick', 'whitel', 'palow', 'palov')); R0 = 1.15; C = T(2.0, 2.45, F + .42) @ T(rx=24, ry=-14)
    b.tube([(C @ V((R0 * math.cos(a), R0 * math.sin(a), 0)))[:] for a in np.linspace(0, 6.283, 21)], .035, 'brass', 6, caps=False); b.tube([(C @ V((R0 * .55 * math.cos(a), R0 * .55 * math.sin(a), .4)))[:] for a in np.linspace(0, 6.283, 17)], .028, 'brass', 6, caps=False); [b.tube([(C @ V((R0 * math.cos(a), R0 * math.sin(a), 0)))[:], (C @ V((R0 * .55 * math.cos(a), R0 * .55 * math.sin(a), .4)))[:], (C @ V((0, 0, .9)))[:]], .016, 'brass', 5, caps=False) for a in np.linspace(0, 6.283, 9)[:-1]]; s.put(b, 'raunio', 'fixed', 'rock', [box(math.cos(a) * 3.2, math.sin(a) * 3.2, F + .16, .45, .45, .2) for a in (.75, 2.3, 3.9, 5.5)])
    fallen(s, 'k0', -2.5, 2.2, F, 128, 2.2, 1.15, .42, 41, 16, 'whitel', 'palow', 'palow'); fallen(s, 'k1', 2.6, -2.3, F, -48, 2.4, 1.2, .42, 43, 18, 'whitel', 'palow', 'palow'); fallen(s, 'k2', -2.6, -2.6, F, 40, 1.7, .95, .42, 45, -20, 'whitel', 'palow', 'palow'); sacks(s, 'sk1', 4.55, -3.5, F, 2, 1, 4, 90, 13); sacks(s, 'sk2', -4.55, 3.4, F, 2, 1, 4, 90, 14)
    b = MB(); [strut(b, p, e, .2, .22, 'char') for p, e in (((3.9, 3.6, F + .2), (1.5, .9, F + .5)), ((-4.6, -3.2, F + 2.9), (-3.0, -1.4, F + .1)))]; s.put(b, 'palkit', 'fixed', 'log', [mbox(along(p, e), (math.dist(p, e) / 2, 0, 0), (math.dist(p, e) / 2, .1, .11)) for p, e in (((-4.6, -3.2, F + 2.9), (-3.0, -1.4, F + .1)),)]); b = MB(); [b.lathe([(0, 0), (.17, 0), (.17, .03), (.03, .07), (.025, 1.0), (.2, 1.04), (.2, 1.08), (0, 1.08)], 'brass', 12, M=T(x, 3.6, F)) for x in (-1.6, 1.6)]; s.put(b, 'jalat', 'panel', 'brass', [box(x, 3.6, F + .54, .13, .13, .54) for x in (-1.6, 1.6)], inner=True, hp=14); s.mark('lamp', -1.6, 3.4, F + 1.25)
    b = MB(); B = [foot(b, -N / 2, N / 2, -N / 2, N / 2, F, 'granite', .08, ledge=.76)]; [B.extend(steps(b, sides(N, N)[k], N / 2, 2.8, F, 3, 'granite', run=.36)) for k in (1, 3)]; s.put(b, 'base', 'fixed', 'rock', B); p, e = A_[3], A_[4]; mx, my = (p[0] + e[0]) / 2, (p[1] + e[1]) / 2; an = math.degrees(math.atan2(my - N / 2 + .1, mx)); b = MB(); Bs = MB(); SB, f = slope(b, 1.9, -.3, .8, 0, F + .05, .9, 6); litter(b, [(x, y, f(x, y)) for x, y in ((q.uniform(0, 2.2), q.uniform(-1.5, 1.5)) for _ in range(22))], 17, 0); MR = T(mx, my, 0, rz=an); b.v = [(MR @ V(p_))[:] for p_ in b.v]; s.put(b, 'rauniot', 'fixed', 'rock', [mbox(MR, (k[0], -k[2], k[1]), (k[3], k[5], k[4])) for k in SB])
    b = MB(); O = [p_ for r_ in outline(N + .1, N + .1, .8, ()) for p_ in r_]; drift(b, [p_ for p_ in O if p_[0] > N / 2 - .3 and p_[1] > 1.6], 1.4, .8, 3); drift(b, [p_ for p_ in O if p_[0] > N / 2 - .3 and p_[1] < -1.6], 1.4, .7, 4); drift(b, [p_ for p_ in O if p_[0] < -N / 2 + .3 and p_[1] > 1.6], 1.2, .5, 5); drift(b, [p_ for p_ in O if p_[0] < -N / 2 + .3 and p_[1] < -1.6], 1.2, .5, 6)
    for sx in (-1, 1): L_ = [(sx * 4.05, c0 + sx * (-2.6 + .75 * i), sx, 0) for i in range(8)]; drift(b, L_, 1.2, .7, 8 + sx); L_ = [(sx * 3.35, q0 + sx * (-3.2 + .75 * i), sx, 0) for i in range(9)]; drift(b, L_, 1.1, .55, 11 + sx)
    s.put(b, 'kinos', 'fixed', 'snow', [box(0, 0, .02, .1, .1, .02)], ghost=True); return s
if __name__ == '__main__': main('holm', [vankila, kirkko])
