"""The gardens of the palace: hedges of the maze, tunnel of hornbeam, low box round the flower beds, white pavilion, arched bridges, tubs, cold frames, what gardeners leave behind.
Run: FF_SUMMER=1 tools/blender/build.sh puisto.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palatsikit import *
class Green(Set):
    def bake(s, sky=None):
        """The plain core of a hedge is all that is left of it from far away: it must not be black."""
        super().bake(sky)
        for r in s.recs:
            leaf = np.isin(r['mi'], [k for k, m in enumerate(r['mat']) if m in ('yew', 'boxh', 'hornb')]); r['surf'][leaf, 0] = np.maximum(r['surf'][leaf, 0], .56)
def small(name): s = Green(name); s.sky = .7; return s
def bump(x, y, z, k=1.0): return k * (.5 * math.sin(x * 3.1 + 1.7 * math.sin(z * 2.3)) + .3 * math.sin(z * 5.2 + x * 1.9 + y * 4) + .2 * math.sin(x * 8.7 - z * 6.1))
def hedge(b, x0, x1, W, H, mat, amp=.03, step=.42, M=None, top=None, ends=(1, 1), seed=0, z0=-.15):
    """A clipped hedge along x: straight as gardeners can, but not quite. top(x) = its height, where something has bitten into it."""
    n = max(1, round((x1 - x0) / step)); e = .07; N = [];
    def ring(x):
        h = top(x) if top else H; h = max(.12, h); P = [(-W / 2, z0)] + [(-W / 2, z0 + (h - e - z0) * k / 4) for k in (1, 2, 3, 4)] + [(-W / 2 + e, h), (0, h), (W / 2 - e, h)] + [(W / 2, z0 + (h - e - z0) * k / 4) for k in (4, 3, 2, 1, 0)]; r = []
        for y, z in P: d = amp * bump(x + seed, y * 2, z); r.append((x, y + math.copysign(d, y) if abs(y) > .05 else y, z + (d * .8 if z > h - .02 else 0)))
        return r
    R_ = [ring(x0 + (x1 - x0) * i / n) for i in range(n + 1)]; m = len(R_[0]); u = [0]
    for p, q in zip(R_[0], R_[0][1:]): u.append(u[-1] + math.dist(p, q))
    v = [p for r in R_ for p in r]; f = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n) for j in range(m - 1)]; uv = [[(R_[i][0][0] / 1.6, u[j] / 1.6), (R_[i][0][0] / 1.6, u[j + 1] / 1.6), (R_[i + 1][0][0] / 1.6, u[j + 1] / 1.6), (R_[i + 1][0][0] / 1.6, u[j] / 1.6)] for i in range(n) for j in range(m - 1)]; b.add(v, f, uv, mat, True, M)
    if not top and H > .4: g = min(.06, W * .12); [quad(b, q, mat, M, cell=.6) for q in ([(x0 + g, -W / 2 + g, H - g), (x1 - g, -W / 2 + g, H - g), (x1 - g, W / 2 - g, H - g), (x0 + g, W / 2 - g, H - g)], [(x0 + g, -W / 2 + g, 0), (x1 - g, -W / 2 + g, 0), (x1 - g, -W / 2 + g, H - g), (x0 + g, -W / 2 + g, H - g)], [(x1 - g, W / 2 - g, 0), (x0 + g, W / 2 - g, 0), (x0 + g, W / 2 - g, H - g), (x1 - g, W / 2 - g, H - g)])]  # a plain core: from far away only this is left of the hedge
    for on, r, sg in ((ends[0], R_[0], -1), (ends[1], R_[-1], 1)):
        if not on: continue
        for k in range(5): p = [r[k], r[m - 1 - k], r[m - 2 - k], r[k + 1]]; p = p if sg > 0 else p[::-1]; b.add(p, [(0, 1, 2, 3)], [[(q[1] / 1.6, q[2] / 1.6) for q in p]], mat, True, M)
        p = [r[5], r[7], r[6]]; p = p if sg > 0 else p[::-1]; b.add(p, [(0, 1, 2)], [[(q[1] / 1.6, q[2] / 1.6) for q in p]], mat, True, M)
CELL, HW, HH = 3.8, .9, 2.35  # maze: from corner to corner, width and height of a hedge
def pu_aita(): s = small('pu_aita'); b = MB(); L = CELL - 1.0; hedge(b, -L / 2 - .03, L / 2 + .03, HW, HH, 'yew', .03, ends=(0, 0)); s.put(b, 'aita', 'fixed', 'hedge', [box(0, 0, HH / 2 - .08, L / 2 + .02, HW / 2 - .02, HH / 2 + .06)]); return s
def pu_solmu(): s = small('pu_solmu'); b = MB(); hedge(b, -.5, .5, 1.0, HH + .10, 'yew', .025, .5, seed=3); s.put(b, 'solmu', 'fixed', 'hedge', [box(0, 0, HH / 2 - .03, .49, .49, HH / 2 + .11)]); return s
def pu_aitaR():
    """Hedge with a hole torn by a shell: broken twigs, one steps over what is left."""
    s = small('pu_aitaR'); L = CELL - 1.0; q = random.Random(2); f = lambda x: HH * min(1, max(.08, (abs(x + .05) - .62) * 1.9)) if abs(x + .05) < 1.15 else HH
    for sg in (-1, 1): b = MB(); hedge(b, *sorted((sg * .60, sg * (L / 2 + .03))), HW, HH, 'yew', .05, .14, top=f, ends=(sg > 0, sg < 0)); [b.tube([(sg * q.uniform(.85, 1.2), q.uniform(-.25, .25), q.uniform(.3, 1.9)), (sg * q.uniform(.35, .8), q.uniform(-.4, .4), q.uniform(.4, 2.2))], [.02, .004], 'wood', 4) for _ in range(9)]; s.put(b, f'p{sg > 0:d}', 'fixed', 'hedge', [box(sg * 1.18, 0, 1.0, .24, HW / 2 - .02, 1.08)])
    b = MB(); [b.tube([(q.uniform(-.6, .6), q.uniform(-.9, .9), .03), (q.uniform(-.9, .9), q.uniform(-1.1, 1.1), .06)], [.018, .006], 'wood', 4) for _ in range(12)]; [b.tube([(x, y, -.1), (x + .04, y, .22)], [.05, .035], 'wood', 5) for x, y in ((-.3, .05), (.1, -.08), (.42, .1))]; s.put(b, 'oksat', 'window', 'wood', [box(0, 0, .05, .6, .8, .05)], ghost=True, hp=9000); return s
def low(name, L): s = small(name); b = MB(); hedge(b, -L / 2, L / 2, .46, .52, 'boxh', .022, .5); s.put(b, 'puksi', 'fixed', 'hedge', [box(0, 0, .22, L / 2, .2, .26)]); return s
def pu_puksi(): return low('pu_puksi', 4.0)
def pu_puksiS(): return low('pu_puksiS', 2.0)
def tunnel(name, end=False, torn_=False):
    """Four metres of the tunnel of hornbeam: arch of leaves on laths, a window in both sides."""
    s = small(name); L, r0, r1, h0, h1 = 4.0, 1.55, 2.05, 2.95, 3.5; n = 16; wx, z0, z1 = .78, .85, 1.95; q = random.Random(5)
    def arc(r, h, k): t = k / n; k2 = 1.1; a = -1 + 2 * t; x = math.sin(a * math.pi / 2); return (r * math.copysign(abs(x) ** .62, x), h * max(0, math.cos(a * math.pi / 2)) ** .62)
    prof = lambda r, h: [(-r, -.15)] + [(-r, z) for z in (z0, z1)] + [(r * math.sin(a), z1 + .05 + (h - z1 - .05) * math.cos(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 11)] + [(r, z) for z in (z1, z0)] + [(r, -.15)]
    xs = [-L / 2, -1.35, -wx, 0, wx, 1.35, L / 2]; I, O = prof(r0, h0), prof(r1, h1); m = len(I); b = MB(); hole = lambda i, j: xs[i] >= -wx - .01 and xs[i + 1] <= wx + .01 and j in (1, m - 3)
    for P, sg in ((I, 1), (O, -1)):
        g = [[(x, p[0] + math.copysign(.035, p[0]) * bump(x * 1.3, p[0], p[1]), p[1] + (.03 * bump(x, p[1], p[0]) if p[1] > 2 else 0)) for p in P] for x in xs]; u = [0]
        for a, c in zip(P, P[1:]): u.append(u[-1] + math.dist(a, c))
        for i in range(len(xs) - 1):
            for j in range(m - 1):
                if hole(i, j) or (torn_ and 5 <= j <= 9 and i in (2, 3, 4) and (i + j) % 5): continue
                p = [g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j]]; w = [(xs[i] / 1.6, u[j] / 1.6), (xs[i] / 1.6, u[j + 1] / 1.6), (xs[i + 1] / 1.6, u[j + 1] / 1.6), (xs[i + 1] / 1.6, u[j] / 1.6)]; b.add(p if sg < 0 else p[::-1], [(0, 1, 2, 3)], [w if sg < 0 else w[::-1]], 'hornb', True)
    for sy in (-1, 1):
        a, e = sy * r0, sy * r1; J_ = [((-wx, z0), (wx, z0), (0, 0, 1)), ((wx, z1), (-wx, z1), (0, 0, -1)), ((-wx, z1), (-wx, z0), 0), ((wx, z0), (wx, z1), 0)]
        for (xa, za), (xb, zb), _ in J_: p = [(xa, a, za), (xb, a, zb), (xb, e, zb), (xa, e, za)]; p = p if sy > 0 else p[::-1]; quad(b, p[::-1], 'hornb', None, None, 1.6); 
    for x, on in ((-L / 2, 1), (L / 2, 1)):
        if end: [quad(b, [(x, *I[j]), (x, *I[j + 1]), (x, *O[j + 1]), (x, *O[j])][::1 if x > 0 else -1], 'hornb', None, None, 1.6) for j in range(m - 1)]
    [b.tube([(x, p[0] * .985, p[1] - .02) for p in I], .022, 'wood', 4, caps=False) for x in (-1.0, 1.0)]; [ybox(b, -L / 2, L / 2, sy * (r0 - .035) - .012, sy * (r0 - .035) + .012, z - .02, z + .02, 'wood') for sy in (-1, 1) for z in (.72, 2.08)]
    B = [];
    for sy in (-1, 1): B += [box(0, sy * (r0 + r1) / 2, z0 / 2 - .07, L / 2, (r1 - r0) / 2, z0 / 2 + .07), *[box(sx * (wx + L / 2) / 2, sy * (r0 + r1) / 2, (z0 + z1) / 2, (L / 2 - wx) / 2, (r1 - r0) / 2, (z1 - z0) / 2) for sx in (-1, 1)], mbox(T(0, sy * 1.42, 2.55) @ T(rx=-sy * 48), (0, 0, 0), (L / 2, .5, .22))]
    if not torn_: B.append(box(0, 0, (h0 + h1) / 2 + .02, L / 2, 1.0, .2))
    s.put(b, 'tunneli', 'fixed', 'hedge', B); return s
def pu_tunneli(): return tunnel('pu_tunneli')
def pu_tunneliE(): return tunnel('pu_tunneliE', True)
def pu_tunneliR(): return tunnel('pu_tunneliR', False, True)
def pu_huvimaja():
    """White pavilion in the heart of the maze: eight columns, a green copper dome with a golden ball."""
    s = Set('pu_huvimaja'); s.sky = .8; n = 24; b = MB(); B = []
    for i, (r, z) in enumerate(((3.75, .16), (3.40, .32), (3.05, .48))): b.lathe([(r, -.35 if i == 0 else z - .17), (r, z), (r - .37 if i < 2 else 0, z)], 'trimstone' if i < 2 else CK, n); B += [mbox(T(rz=a), (0, 0, (z - .35) / 2), (r * .975, r * .41, (z + .35) / 2)) for a in (0, 45, 90, 135)]
    s.put(b, 'porras', 'fixed', 'rock', B); [marble_column(s, f'p{i}', 2.55 * math.cos(a), 2.55 * math.sin(a), .48, 3.45, .17, WH, True, 420, 10) for i, a in enumerate(math.pi / 8 + k * math.pi / 4 for k in range(8))]
    b = MB(); b.lathe([(2.30, 3.45), (2.80, 3.45), (2.80, 3.72), (2.92, 3.76), (2.92, 3.86), (3.02, 3.90), (3.02, 3.98), (2.75, 4.0)], WH, n); b.lathe([(2.30, 3.75), (2.30, 3.45)], WH, n); b.lathe([(0, 4.95), (1.0, 4.82), (1.8, 4.35), (2.30, 3.75)], 'palceil', n); [b.box((math.cos(a) * 2.86, math.sin(a) * 2.86, 3.66), (.09, .12, .10), WH, (0, 0, math.degrees(a)), ch=0) for a in np.linspace(0, 2 * math.pi, 41)[:-1]]
    b.lathe([(2.85, 3.98), (2.80, 4.10), (2.55, 4.62), (2.02, 5.12), (1.25, 5.48), (.55, 5.66), (.42, 5.78), (.50, 5.86), (.20, 6.02)], 'tingreen', n); [b.tube([(math.cos(a) * r, math.sin(a) * r, z + .02) for r, z in ((2.82, 4.06), (2.57, 4.62), (2.04, 5.13), (1.26, 5.50), (.52, 5.68))], .025, 'tingreen', 4, caps=False) for a in np.linspace(0, 2 * math.pi, 17)[:-1]]; b.lathe([(.10, 6.0), (.07, 6.2), (.20, 6.32), (.24, 6.5), (.16, 6.68), (.03, 6.78), (.015, 7.2), (0, 7.2)], 'giltpl', 12)
    s.put(b, 'kupoli', 'roof', 'steel', [box(0, 0, 3.72, 2.0, 2.75, .27), box(0, 0, 3.72, 2.75, 2.0, .27), box(0, 0, 4.9, 1.7, 1.7, .6)], hp=520); return s
def pu_silta():
    """White arched bridge of wood, 15 m, for the pond. Origin in the middle at the height of the banks."""
    s = small('pu_silta'); L, n, rise = 15.0, 12, .95; zf = lambda x: rise * (1 - (2 * x / L) ** 2); b = MB(); B = []
    for i in range(n):
        x0, x1 = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n; a = math.degrees(math.atan2(zf(x1) - zf(x0), x1 - x0)); l = math.hypot(x1 - x0, zf(x1) - zf(x0)); M = T((x0 + x1) / 2, 0, (zf(x0) + zf(x1)) / 2) @ T(ry=-a); [ybox(b, -l / 2 + l * k / 6 + .008, -l / 2 + l * (k + 1) / 6 - .008, -1.05, 1.05, -.055, 0, 'planks', M) for k in range(6)]; [ybox(b, -l / 2 - .01, l / 2 + .01, sy * .95 - .07, sy * .95 + .07, -.36, -.05, 'white', M) for sy in (-1, 1)]; B.append(mbox(M, (0, 0, -.11), (l / 2 + .03, 1.05, .11)))
    [b.tube([(x, sy * .8, zf(x) - .3), (x, sy * .8, -2.6)], .09, 'wood', 7) for x in (-3.6, 3.6) for sy in (-1, 1)]; [ybox(b, x - .06, x + .06, -1.0, 1.0, zf(x) - .5, zf(x) - .34, 'wood') for x in (-3.6, 3.6)]; s.put(b, 'kansi', 'fixed', 'wood', B)
    for sy in (-1, 1):
        for k in range(4):
            i0, i1 = k * 3, k * 3 + 3; b = MB(); X = [-L / 2 + .15 + (L - .3) * i / n for i in range(i0, i1 + 1)]; [b.tube([(x, sy * .98, zf(x) + z) for x in X], r, 'white', 5, caps=(k in (0, 3))) for z, r in ((.98, .042), (.42, .026))]; [ybox(b, x - .045, x + .045, sy * .98 - .045, sy * .98 + .045, zf(x) - .2, zf(x) + 1.06, 'white') for x in X[: None if k == 3 else -1]]
            for x, u in zip(X, X[1:]): [b.tube([(x + .04, sy * .98, zf(x) + a), (u - .04, sy * .98, zf(u) + c)], .018, 'white', 4, caps=False) for a, c in ((.44, .96), (.96, .44))]
            xm = (X[0] + X[-1]) / 2; an = math.degrees(math.atan2(zf(X[-1]) - zf(X[0]), X[-1] - X[0])); s.put(b, f'kaide{sy > 0:d}{k}', 'panel', 'wood', [mbox(T(xm, sy * .98, zf(xm) + .5) @ T(ry=-an), (0, 0, 0), ((X[-1] - X[0]) / 2, .04, .5))], hp=60)
    return s
def pu_keski():
    """Hedge as high as a man's chest: one can shoot over it and hide behind it."""
    s = small('pu_keski'); b = MB(); hedge(b, -1.9, 1.9, .74, 1.24, 'hornb', .034, .4, seed=9); s.put(b, 'aita', 'fixed', 'hedge', [box(0, 0, .56, 1.88, .35, .68)]); return s
def pu_keskiR():
    """The same, run over by something heavy: two stumps and what is left between them."""
    s = small('pu_keskiR'); q = random.Random(5); f = lambda x: 1.24 * min(1, max(.1, (abs(x - .1) - .5) * 2.1)) if abs(x - .1) < 1.0 else 1.24
    for sg in (-1, 1): b = MB(); hedge(b, *sorted((.1 + sg * .52, sg * 1.9)), .74, 1.24, 'hornb', .05, .15, top=f, ends=(sg > 0, sg < 0), seed=4 + sg); [b.tube([(.1 + sg * q.uniform(.7, 1.0), q.uniform(-.2, .2), q.uniform(.2, .8)), (.1 + sg * q.uniform(.25, .6), q.uniform(-.3, .3), q.uniform(.3, 1.1))], [.018, .004], 'wood', 4) for _ in range(7)]; s.put(b, f'p{sg > 0:d}', 'fixed', 'hedge', [box(.1 + sg * 1.36, 0, .52, .40, .33, .62)])
    b = MB(); [b.tube([(q.uniform(-.5, .7), q.uniform(-.8, .8), .03), (q.uniform(-.8, 1), q.uniform(-1, 1), .06)], [.016, .005], 'wood', 4) for _ in range(9)]; [b.tube([(x, y, -.1), (x + .04, y, .2)], [.04, .03], 'wood', 5) for x, y in ((-.2, .05), (.2, -.06), (.5, .08))]; s.put(b, 'oksat', 'window', 'wood', [box(.1, 0, .05, .5, .7, .05)], ghost=True, hp=9000); return s
def pu_tynnyri():
    """White box for an orange tree."""
    s = small('pu_tynnyri'); b = MB(); w = .42; [ybox(b, sx * w - .05, sx * w + .05, sy * w - .05, sy * w + .05, 0, .92, 'white') for sx in (-1, 1) for sy in (-1, 1)]; [b.sphere((sx * w, sy * w, .97), .06, 'giltpl', 8, 6) for sx in (-1, 1) for sy in (-1, 1)]
    for r in range(4): M = T(rz=90 * r); quad(b, [(-w + .05, -w, .10), (w - .05, -w, .10), (w - .05, -w, .84), (-w + .05, -w, .84)], 'white', M, cell=.8); frame_(b, M, -w + .09, w - .09, .17, .77, -w - .002, -1, .035, 'tealv')
    quad(b, [(-w, -w, .78), (w, -w, .78), (w, w, .78), (-w, w, .78)], 'earth'); s.put(b, 'laatikko', 'panel', 'wood', [box(0, 0, .46, w + .04, w + .04, .46)], hp=70); return s
def pu_lava():
    """Cold frame: low brick walls, sloping windows, some of them propped open."""
    s = small('pu_lava'); L, W = 5.4, 1.5; b = MB(); [ybox(b, *q, -.3, h, 'brick') for q, h in (((-L / 2, L / 2, -W / 2, -W / 2 + .12), .32), ((-L / 2, L / 2, W / 2 - .12, W / 2), .58))]
    for x in (-L / 2 + .06, L / 2 - .06): v = [(x, -W / 2 + .12, -.3), (x, W / 2 - .12, -.3), (x, W / 2 - .12, .58), (x, -W / 2 + .12, .32)]; [quad(b, [(p[0] + sg * .06, p[1], p[2]) for p in (v if sg > 0 else v[::-1])], 'brick') for sg in (-1, 1)]; quad(b, [(x - .06, -W / 2 + .12, .32), (x + .06, -W / 2 + .12, .32), (x + .06, W / 2 - .12, .58), (x - .06, W / 2 - .12, .58)], 'brick')
    quad(b, [(-L / 2 + .1, -W / 2 + .1, .14), (L / 2 - .1, -W / 2 + .1, .14), (L / 2 - .1, W / 2 - .1, .14), (-L / 2 + .1, W / 2 - .1, .14)], 'earth'); s.put(b, 'muuri', 'fixed', 'brick', [box(0, -W / 2 + .06, 0, L / 2, .06, .32), box(0, W / 2 - .06, .14, L / 2, .06, .44), *[box(x, 0, .05, .06, W / 2, .36) for x in (-L / 2 + .06, L / 2 - .06)]]); a = math.atan2(.26, W)
    for i in range(4):
        x0, x1 = -L / 2 + L * i / 4 + .02, -L / 2 + L * (i + 1) / 4 - .02; op = (0, 34, 0, 16)[i]; M = T((x0 + x1) / 2, W / 2 - .02, .62) @ T(rx=math.degrees(a) - op); w = (x1 - x0) / 2; b = MB(); [ybox(b, *q, -.02, .02, 'white', M) for q in ((-w, w, -W - .06, -W + .02), (-w, w, -.07, 0), (-w, -w + .06, -W, 0), (w - .06, w, -W, 0), (-.018, .018, -W, 0))]; s.put(b, f'ik{i}', 'panel', 'wood', [mbox(M, (0, -W / 2, 0), (w, W / 2, .02))], hp=16); b = MB(); quad(b, [(-w + .05, -W, .0), (w - .05, -W, .0), (w - .05, -.05, .0), (-w + .05, -.05, .0)], 'glass', M); s.put(b, f'la{i}', 'glass', 'glass', [mbox(M, (0, -W / 2, 0), (w, W / 2, .012))], hp=1, ghost=True)
    return s
def pu_karry():
    """Wheelbarrow full of leaves."""
    s = small('pu_karry'); b = MB(); v = [(-.30, -.45, .36), (.30, -.45, .36), (.30, .40, .36), (-.30, .40, .36), (-.44, -.62, .72), (.44, -.62, .72), (.44, .50, .72), (-.44, .50, .72)]
    for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): p = [v[i] for i in f]; quad(b, p, 'planks', cell=.5); quad(b, [(x * .95, y * .95, z + .01) for x, y, z in p[::-1]], 'planks', cell=.5)
    quad(b, [v[3], v[2], v[1], v[0]], 'planks'); grid(b, -.40, .40, -.56, .45, lambda x, y: .68 + .22 * max(0, 1 - (x / .42) ** 2 - (y / .55) ** 2), 'leavesp', 5, 6); [b.tube([(sx * .26, .95, .22), (sx * .30, .4, .34), (sx * .33, -.5, .44), (sx * .30, -1.25, .60)], .028, 'wood', 6) for sx in (-1, 1)]; [b.tube([(sx * .30, -.35, .4), (sx * .32, -.42, 0)], .024, 'wood', 5) for sx in (-1, 1)]; N = 14; b.tube([(0, .95 + math.cos(i * 6.2832 / N) * .20, .22 + math.sin(i * 6.2832 / N) * .20) for i in range(N + 1)], .028, 'iron', 6, caps=False); [b.tube([(0, .95, .22), (0, .95 + math.cos(k * 1.047) * .19, .22 + math.sin(k * 1.047) * .19)], .012, 'wood', 4) for k in range(6)]; b.tube([(-.27, .95, .22), (.27, .95, .22)], .015, 'iron', 5)
    s.put(b, 'karry', 'panel', 'wood', [box(0, .1, .38, .40, .60, .36)], hp=40); return s
def pu_lehtikasa():
    """Heap of raked leaves."""
    s = small('pu_lehtikasa'); b = MB(); grid(b, -1.3, 1.3, -1.05, 1.05, lambda x, y: -.05 + .62 * max(0, 1 - (x / 1.25) ** 2 - (y / 1.0) ** 2) ** .8 * (1 + .12 * math.sin(x * 7 + y * 5)), 'leavesp', 9, 8); b.tube([(-.9, -.4, .5), (.9, .7, .72)], .016, 'wood', 5); s.put(b, 'kasa', 'fixed', 'hay', [box(0, 0, .12, .8, .6, .18)], ghost=True); return s
def pu_omenat():
    """Crates of apples under the trees, and a ladder that leans on nothing any more."""
    s = small('pu_omenat'); q = random.Random(6)
    for i, (x, y, z, r) in enumerate(((0, 0, 0, 5), (.72, .08, 0, -8), (.32, .05, .34, 14))):
        b = MB(); M = T(x, y, z, rz=r); [ybox(b, *p, 'planks', M) for p in ((-.32, .32, -.22, -.205, .02, .12), (-.32, .32, -.22, -.205, .16, .30), (-.32, .32, .205, .22, .02, .12), (-.32, .32, .205, .22, .16, .30), (-.32, -.305, -.2, .2, .02, .30), (.305, .32, -.2, .2, .02, .30), (-.32, .32, -.22, .22, 0, .02))]; [b.sphere((q.uniform(-.25, .25), q.uniform(-.16, .16), .24 + q.uniform(0, .05)), .046, q.choice(('applep', 'applep', 'appley')), 6, 3, M) for _ in range(11)]; quad(b, [(-.3, -.2, .22), (.3, -.2, .22), (.3, .2, .22), (-.3, .2, .22)], 'applep', M); s.put(b, f'l{i}', 'panel', 'wood', [mbox(M, (0, 0, .16), (.32, .22, .16))], hp=16)
    b = MB(); [b.sphere((q.gauss(.4, .7), q.gauss(-.6, .4), .035), .042, 'applep', 5, 3) for _ in range(10)]; s.put(b, 'maassa', 'window', 'wood', [box(.4, -.6, .04, .6, .4, .04)], ghost=True, hp=900); return s
def pu_tikas():
    """Three-legged ladder of the apple pickers."""
    s = small('pu_tikas'); b = MB(); [b.tube([(sx * .42, -.62, 0), (sx * .16, 0, 2.6)], .028, 'wood', 6) for sx in (-1, 1)]; b.tube([(0, .85, 0), (0, 0, 2.62)], .028, 'wood', 6); [b.tube([(-(.42 - .26 * k / 9), -.62 + .62 * k / 9, 2.6 * k / 9), (.42 - .26 * k / 9, -.62 + .62 * k / 9, 2.6 * k / 9)], .019, 'wood', 5) for k in range(1, 9)]; s.put(b, 'tikas', 'panel', 'wood', [mbox(T(0, -.31, 1.3) @ T(rx=-13.4), (0, 0, 0), (.30, .03, 1.3))], hp=24, ghost=True); return s
if __name__ == '__main__': main('puisto', [pu_aita, pu_solmu, pu_aitaR, pu_puksi, pu_puksiS, pu_tunneli, pu_tunneliE, pu_tunneliR, pu_huvimaja, pu_silta, pu_tynnyri, pu_lava, pu_karry, pu_lehtikasa, pu_omenat, pu_tikas, pu_keski, pu_keskiR])
