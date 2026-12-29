"""The glasshouse of the palace: a high palm hall and two long wings of white iron and glass, the boiler house that kept it warm, the gardener's cottage.
Run: FF_SUMMER=1 tools/blender/build.sh lasitalo.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palatsikit import *
IR, POT, CP = 'irow', 'potp', 'trimstone'
def small(name, sky=.8): s = Set(name); s.sky = sky; return s
def frame4(p):
    """Frame of a flat pane with the corners lower left, lower right, upper right, upper left, seen from outside; its -y looks out."""
    p = [Vector(q) for q in p]; c = sum(p, Vector()) / 4; x = ((p[1] - p[0]) + (p[2] - p[3])).normalized(); u = ((p[3] + p[2]) - (p[0] + p[1])); y = u.cross(x).normalized(); z = x.cross(y).normalized(); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = c; return M, ((p[1] - p[0]).length + (p[2] - p[3]).length) / 4, abs(u.dot(z)) / 4
def panes(s, id, quads):
    """Glass between the bars; every pane cracks by itself."""
    if not quads: return
    g = MB(); bx = []
    for p in quads: M, hw, hh = frame4(p); n = (M.to_3x3() @ Vector((0, -1, 0))) * .005; bx.append(mbox(M, (0, 0, 0), (hw, .012, hh))); a = [Vector(q) + n for q in p]; b = [Vector(q) - n for q in p]; quad(g, [tuple(q) for q in a], 'glass', cell=9); quad(g, [tuple(q) for q in b[::-1]], 'glass', cell=9)
    s.put(g, id, 'glass', 'glass', bx)
def washed(s, id, quads):
    """Panes painted white against the summer sun."""
    if not quads: return
    b = MB(); bx = []
    for p in quads: M, hw, hh = frame4(p); n = (M.to_3x3() @ Vector((0, -1, 0))) * .006; bx.append(mbox(M, (0, 0, 0), (hw, .014, hh))); quad(b, [tuple(Vector(q) + n) for q in p], 'gwash', cell=1.4); quad(b, [tuple(Vector(q) - n) for q in p[::-1]], 'gwash', cell=1.4)
    s.put(b, id, 'window', 'glass', bx, hp=6)
def bars(b, p, n, w=.028):
    """Thin glazing bars that divide a field into n strips, seen from both sides."""
    p = [Vector(q) for q in p]; M, _, _ = frame4(p); o = (M.to_3x3() @ Vector((0, -1, 0))) * .02; e = (M.to_3x3() @ Vector((1, 0, 0))) * w / 2
    for i in range(1, n): a, c = p[0].lerp(p[1], i / n), p[3].lerp(p[2], i / n); quad(b, [tuple(v) for v in (a - e + o, a + e + o, c + e + o, c - e + o)], IR, cell=9); quad(b, [tuple(v) for v in (a + e - o, a - e - o, c - e - o, c + e - o)], IR, cell=9)
def sort_(q, fields, gone=.36, wash=.2):
    """Share out: missing, whitewashed, clear."""
    g, w = [], []
    for f in fields: r = q.random(); (w.append(f) if r < wash else g.append(f)) if r > gone * 0 and q.random() > gone else None
    return g, w
def low(s, id, a, e, h=.78, th=.34):
    """Brick foot between two points, with a cap of stone. Outside is on the right hand when walking from a to e."""
    M = along((*a, 0), (*e, 0)); L = math.dist(a, e); n = max(1, round(L / 2.4))
    for i in range(n):
        x0, x1 = L * i / n, L * (i + 1) / n; b, k = MB(), MB(); hb = h - .08; S_ = lambda b, za, zb, t, m: [quad(b, [(x0, -t, za), (x1, -t, za), (x1, -t, zb), (x0, -t, zb)], m, M), quad(b, [(x1, t, za), (x0, t, za), (x0, t, zb), (x1, t, zb)], m, M), quad(b, [(x0, -t, zb), (x1, -t, zb), (x1, t, zb), (x0, t, zb)], m, M), *([quad(b, [(x1, -t, za), (x1, t, za), (x1, t, zb), (x1, -t, zb)], m, M)] if i == n - 1 else []), *([quad(b, [(x0, t, za), (x0, -t, za), (x0, -t, zb), (x0, t, zb)], m, M)] if i == 0 else [])]
        S_(b, -.5, hb, th / 2, 'brick'); S_(b, hb, h, th / 2 + .05, CP); quad(b, [(x1, -th / 2 - .05, hb), (x0, -th / 2 - .05, hb), (x0, th / 2 + .05, hb), (x1, th / 2 + .05, hb)], CP, M); s.put(b, f'{id}{i}', 'wall', 'brick', [mbox(M, ((x0 + x1) / 2, 0, h / 2 - .25), ((x1 - x0) / 2, th / 2, h / 2 + .25))], hp=340)
def pot(b, x, y, z, r=.13, h=.24, lie=None):
    M = T(x, y, z) if lie is None else T(x, y, z + r * .9) @ T(rz=lie) @ T(rx=84); b.lathe([(r * .68, .0), (r * .95, h * .80), (r * 1.08, h * .80), (r * 1.08, h), (r * .90, h), (0, h * .84)], POT, 7, M)
def staging(s, id, x0, x1, y0, y1, seed=0, full=.6):
    """Iron table for pots along the glass."""
    q = random.Random(seed); n = max(1, round((x1 - x0) / 2.4))
    for i in range(n):
        a, e = x0 + (x1 - x0) * i / n + .02, x0 + (x1 - x0) * (i + 1) / n - .02; b = MB(); [ybox(b, a, e, y0 + (y1 - y0) * k / 5 + .015, y0 + (y1 - y0) * (k + 1) / 5 - .015, .80, .83, 'greyv', ch=0) for k in range(5)]; [ybox(b, a, e, y - .02, y + .02, .76, .80, 'iron', ch=0) for y in (y0 + .05, y1 - .05)]; [b.tube([(x, y, 0), (x, y, .78)], .02, 'iron', 5, caps=False) for x in (a + .1, e - .1) for y in (y0 + .06, y1 - .06)]; s.put(b, f'{id}{i}', 'panel', 'wood', [box((a + e) / 2, (y0 + y1) / 2, .80, (e - a) / 2, (y1 - y0) / 2, .035)], hp=26)
        b = MB(); m = 0
        for k in range(int((e - a) / .3)):
            for j in range(2):
                if q.random() < full: pot(b, a + .17 + k * .3, y0 + .22 + j * .42 + q.uniform(-.04, .04), .83, q.uniform(.10, .14), q.uniform(.18, .26), q.uniform(0, 360) if q.random() < .16 else None); m += 1
        if m: s.put(b, f'{id}p{i}', 'panel', 'glass', [box((a + e) / 2, (y0 + y1) / 2, .95, (e - a) / 2, (y1 - y0) / 2 - .05, .11)], hp=5, inner=True)
def bed(s, id, x0, x1, y0, y1, h=.5, seed=0):
    """Raised bed with a rim of bricks; what grows in it comes from the plants of the map."""
    b = MB(); t = .16
    for u0, u1, v0, v1 in ((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1), (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t)): ybox(b, u0, u1, v0, v1, -.2, h, 'brick', ch=0)
    q = random.Random(seed); grid(b, x0 + t, x1 - t, y0 + t, y1 - t, lambda x, y: h - .10 + .05 * math.sin(x * 2.1 + seed) * math.sin(y * 2.7), 'earth', max(2, round((x1 - x0) / .9)), 3); s.put(b, id, 'fixed', 'rock', [box((x0 + x1) / 2, (y0 + y1) / 2, h / 2 - .14, (x1 - x0) / 2, (y1 - y0) / 2, h / 2 + .06)])
def leafdoor(s, id, M, x, w, h, open_, hinge=1):
    """Glazed door that stands open."""
    b = MB(); D = M @ T(x, 0, .06) @ T(rz=open_) @ T(hinge * w / 2, 0, 0); W = w / 2; [ybox(b, sg * W - .035, sg * W + .035, -.022, .022, 0, h, IR, D, ch=0) for sg in (-1, 1)]; [ybox(b, -W, W, -.02, .02, z, z + dz, IR, D, ch=0) for z, dz in ((0, .1), (.82, .07), (h - .07, .07), ((h + .85) / 2, .03))]; [ybox(b, -W, W, -.012, .012, .1, .82, IR, D, ch=0)]; s.put(b, id, 'door', 'steel', [mbox(D, (0, 0, .45), (W, .03, .45))], hp=40)
# ---------------------------------------------------------------- long wing: 22 m, both long sides alike; its right end stands against the palm hall
SEC = [(-4.5, 3.0), (-3.75, 4.15), (-2.25, 5.0), (0, 5.45)]; WL, NB = 22.0, 9
def lt_siipi():
    s = small('lt_siipi', .92); BW = WL / NB; xs = [-WL / 2 + BW * i for i in range(NB + 1)]; q = random.Random(41); rib = MB(); rb = []; bar = MB()
    ZG = .80
    for sg in (1, -1):
        R = T(rz=0 if sg > 0 else 180); P = lambda x, k: tuple(R @ Vector((x, SEC[k][0], SEC[k][1]))); mid = NB // 2
        low(s, f'pl{sg > 0:d}a', tuple((R @ Vector((xs[0], -4.5, 0)))[:2]), tuple((R @ Vector((xs[mid] + .12, -4.5, 0)))[:2])); low(s, f'pl{sg > 0:d}b', tuple((R @ Vector((xs[mid + 1] - .12, -4.5, 0)))[:2]), tuple((R @ Vector((xs[NB], -4.5, 0)))[:2]))
        for i, x in enumerate(xs):  # posts and ribs
            rib.tube([tuple(R @ Vector((x, -4.5, ZG - .1 if i not in (mid, mid + 1) else 0))), *[P(x, k) for k in range(4)]], .042, IR, 6, caps=False); rb.append(mbox(R, (x, -4.5, 1.5), (.05, .05, 1.5)))
            for k in range(3): M, _, hh = frame4([tuple(R @ Vector((x - .04, *SEC[k]))), tuple(R @ Vector((x + .04, *SEC[k]))), tuple(R @ Vector((x + .04, *SEC[k + 1]))), tuple(R @ Vector((x - .04, *SEC[k + 1])))]); rb.append(mbox(M, (0, 0, 0), (.045, .045, hh)))
        for k, r in ((0, .055), (1, .03), (2, .03)): rib.tube([P(xs[0], k), P(xs[-1], k)], r, IR, 6, caps=False)
        rib.tube([tuple(R @ Vector((xs[0], -4.5, 1.92))), tuple(R @ Vector((xs[-1], -4.5, 1.92)))], .022, IR, 5, caps=False)
        for i in range(NB):
            a, e = xs[i] + .04, xs[i + 1] - .04; F = []
            for z0, z1 in ((ZG, 1.90), (1.94, 2.96)):
                if i == mid and z0 < 1.93: continue
                za = 2.36 if i == mid else z0; n = 1 if i == mid else 2; [F.append([tuple(R @ Vector(v)) for v in ((a + (e - a) * m / n, -4.5, za), (a + (e - a) * (m + 1) / n, -4.5, za), (a + (e - a) * (m + 1) / n, -4.5, z1), (a + (e - a) * m / n, -4.5, z1))]) for m in range(n)]; bars(bar, [tuple(R @ Vector(v)) for v in ((a, -4.5, za), (e, -4.5, za), (e, -4.5, z1), (a, -4.5, z1))], 4)
            g, w = sort_(q, F, .34, .10); panes(s, f'g{sg > 0:d}{i}', g); washed(s, f'v{sg > 0:d}{i}', w); G, W_ = [], []
            for k in range(3):
                f = [(a, *SEC[k]), (e, *SEC[k]), (e, *SEC[k + 1]), (a, *SEC[k + 1])]; bars(bar, [tuple(R @ Vector(v)) for v in f], 4); h = [[tuple(R @ Vector(v)) for v in ((a + (e - a) * m / 2, *SEC[k]), (a + (e - a) * (m + 1) / 2, *SEC[k]), (a + (e - a) * (m + 1) / 2, *SEC[k + 1]), (a + (e - a) * m / 2, *SEC[k + 1]))] for m in range(2)]; g, w = sort_(q, h, .44, .42); G += g; W_ += w
            panes(s, f'r{sg > 0:d}{i}', G); washed(s, f'u{sg > 0:d}{i}', W_)
        x = (xs[mid] + xs[mid + 1]) / 2; [ybox(rib, x + d * 1.0 - .05, x + d * 1.0 + .05, -4.55, -4.45, 0, 2.36, IR, R, ch=0) for d in (-1, 1)]; ybox(rib, xs[mid], xs[mid + 1], -4.56, -4.44, 2.28, 2.36, IR, R, ch=0); leafdoor(s, f'ov{sg > 0:d}', R @ T(0, -4.5, 0), x - .95, .93, 2.2, -112 if sg > 0 else -98)
        if sg > 0: leafdoor(s, 'ovb', R @ T(0, -4.5, 0), x + .95, .93, 2.2, 104, -1)
    rib.tube([(xs[0], 0, SEC[3][1]), (xs[-1], 0, SEC[3][1])], .05, IR, 6); n = int(WL / .3); [rib.tube([(xs[0] + .1 + i * .3, 0, SEC[3][1] + .03), (xs[0] + .1 + i * .3, 0, SEC[3][1] + .30)], .012, IR, 4, caps=False) for i in range(n)]; rib.tube([(xs[0], 0, SEC[3][1] + .20), (xs[-1], 0, SEC[3][1] + .20)], .012, IR, 4, caps=False)
    # far end with a door in the middle
    X = xs[0]; C = [-4.5, -2.7, -.95, .95, 2.7, 4.5]; zc = lambda y: next(z0 + (z1 - z0) * (abs(y) + y0) / (y0 - y1) * -1 if False else z0 + (z1 - z0) * (-abs(y) - y0) / (y1 - y0) for (y0, z0), (y1, z1) in zip(SEC, SEC[1:]) if -abs(y) <= y1 + 1e-6); G, W_ = [], []
    low(s, 'pe0', (X, 4.5), (X, 1.0)); low(s, 'pe1', (X, -1.0), (X, -4.5))
    for y in C[1:-1]: rib.tube([(X, y, .7 if abs(y) > 1 else 0), (X, y, zc(y))], .04, IR, 6, caps=False); rb.append(box(X, y, 1.7, .045, .045, 1.7))
    for y0, y1 in zip(C, C[1:]):
        door = abs(y0 + y1) < .1; zs = [2.36, 3.0] if door else [ZG, 1.92, 3.0]; zs.append(min(zc(y0), zc(y1)))
        for z0, z1 in zip(zs, zs[1:]):
            if z1 - z0 < .2: continue
            f = [(X, y1 - .04, z0 + .02), (X, y0 + .04, z0 + .02), (X, y0 + .04, z1 - .02), (X, y1 - .04, z1 - .02)]; bars(bar, f, 3); r = q.random(); (W_ if r < .25 else G).append(f) if q.random() > .35 else None
        a, b_ = zc(y0), zc(y1)
        if abs(a - b_) > .1: t = [(X, y1, zs[-1]), (X, y0, zs[-1]), (X, y0 if a > b_ else y1, max(a, b_))]; bar.add([(X - .004, *v[1:]) for v in t], [(0, 1, 2)], [[(0, 0), (1, 0), (.5, 1)]], 'gwash', False); bar.add([(X + .004, *v[1:]) for v in t], [(2, 1, 0)], [[(0, 0), (1, 0), (.5, 1)]], 'gwash', False)
    for z in (1.92, 3.0): [rib.tube([(X, a, z), (X, e, z)], .022, IR, 5, caps=False) for a, e in ((-4.5, -.95), (.95, 4.5))]
    ybox(rib, X - .06, X + .06, -.95, .95, 2.28, 2.36, IR, ch=0); ybox(rib, X - .05, X + .05, -.95, .95, 2.98, 3.03, IR, ch=0); panes(s, 'ge', G); washed(s, 've', W_); leafdoor(s, 'ove', T(X, 0, 0, rz=90), -.93, .92, 2.2, 100)
    s.put(rib, 'runko', 'fixed', 'steel', rb); s.put(bar, 'saleet', 'fixed', 'steel', [box(0, 0, 5.45, WL / 2, .05, .05)], ghost=True)
    # floor of clinkers, beds, tables, warm pipes
    b = MB(); quad(b, [(-WL / 2, -4.4, .06), (WL / 2, -4.4, .06), (WL / 2, 4.4, .06), (-WL / 2, 4.4, .06)], 'clinker', cell=1.2); s.put(b, 'lattia', 'fixed', 'rock', [box(0, 0, -.22, WL / 2, 4.5, .28)])
    bed(s, 'p0', -9.6, -1.7, -1.35, 1.35, .52, 1); bed(s, 'p1', 1.7, 9.6, -1.35, 1.35, .52, 2)
    for sg, k in ((-1, 0), (1, 1)):
        y0, y1 = sorted((sg * 4.22, sg * 3.32)); staging(s, f't{k}a', -10.7, -1.5, y0, y1, 5 + k, .62 - .2 * k); staging(s, f't{k}b', 1.5, 10.7, y0, y1, 8 + k, .4 + .2 * k); b = MB(); [b.tube([(-10.8, sg * 4.18, z), (-1.4, sg * 4.18, z)], .05, 'rust', 6) for z in (.22, .42)]; [b.tube([(1.4, sg * 4.18, z), (10.9, sg * 4.18, z)], .05, 'rust', 6) for z in (.22, .42)]; s.put(b, f'putki{k}', 'panel', 'steel', [box(sx * 6.1, sg * 4.18, .32, 4.7, .05, .14) for sx in (-1, 1)], hp=60, inner=True)
    b = MB(); [pot(b, x, y, .06, .16, .28, l) for x, y, l in ((-.8, 2.0, 40), (.4, 2.5, None), (.75, -2.4, 200), (-1.2, -2.0, None), (-.95, -2.35, None))]; b.lathe([(.12, 0), (.15, .02), (.17, .32), (.155, .32), (.14, .03), (0, .03)], 'tin', 10, T(1.0, 2.1, .06)); s.put(b, 'maassa', 'window', 'glass', [box(0, 0, .2, 1, 2.6, .1)], ghost=True, inner=True, hp=4)
    crate(s, 'k0', -.2, -.55, .06, 1.0, .7, .62, 24); crate(s, 'k1', .35, .5, .06, .9, .62, .55, -14, open_=True); return s
# ---------------------------------------------------------------- palm hall in the middle: 16 x 14 m, dome of glass, gallery of iron
def lt_keski():
    s = small('lt_keski', .92); W, D, Z0, Z1 = 16.0, 14.0, .80, 6.2; q = random.Random(77); rib, bar, rb = MB(), MB(), []; IN = [(0, Z1), (.75, 7.7), (2.3, 9.0), (4.4, 9.8)]
    for d, (wide, deep, n, rz) in enumerate(((W, D, 7, 0), (D, W, 5, 90), (W, D, 7, 180), (D, W, 5, 270))):
        R = T(rz=rz) @ T(0, -deep / 2, 0); V = lambda x, y, z, R=R: tuple(R @ Vector((x, y, z))); xs = [-wide / 2 + wide * i / n for i in range(n + 1)]; mid = n // 2; p2 = lambda x: V(x, 0, 0)[:2]
        low(s, f'pl{d}a', p2(xs[0]), p2(xs[mid] + .1)); low(s, f'pl{d}b', p2(xs[mid + 1] - .1), p2(xs[-1])); hd = 3.0
        for i, x in enumerate(xs):
            if i < n: rib.tube([V(x, 0, .7 if i not in (mid, mid + 1) else 0), V(x, 0, Z1)], .055, IR, 6, caps=False); rb.append(mbox(R, (x, 0, Z1 / 2), (.06, .06, Z1 / 2)))
            for k in range(3):
                f = lambda k: V(x * (1 - 2 * IN[k][0] / wide), IN[k][0], IN[k][1])
                if i < n: rib.tube([f(k), f(k + 1)], .05 if i == 0 else .035, IR, 5, caps=False); a, e = Vector(f(k)), Vector(f(k + 1)); M = along(a, e); rb.append(mbox(M, ((e - a).length / 2, 0, 0), ((e - a).length / 2, .045, .045)))
        for z, r in ((Z1, .085), (2.6, .025), (4.4, .025)):
            if z == 2.6: [rib.tube([V(a, 0, z), V(e, 0, z)], r, IR, 5, caps=False) for a, e in ((xs[0], xs[mid]), (xs[mid + 1], xs[-1]))]
            else: rib.tube([V(xs[0], 0, z), V(xs[-1], 0, z)], r, IR, 6)
        for k in (1, 2, 3): c = 1 - 2 * IN[k][0] / wide; rib.tube([V(xs[0] * c, IN[k][0], IN[k][1]), V(xs[-1] * c, IN[k][0], IN[k][1])], .035 if k < 3 else .07, IR, 5, caps=False)
        for i in range(int(wide / .4)): x = -wide / 2 + .2 + i * .4; rib.tube([V(x, -.02, Z1 + .06), V(x, -.05, Z1 + .24), V(x, -.02, Z1 + .36)], [.02, .055, .004], IR, 4, caps=False)
        for i in range(n):
            a, e = xs[i] + .05, xs[i + 1] - .05; F = []
            for z0, z1 in ((Z0, 2.58), (2.62, 4.38), (4.42, Z1 - .06)):
                if i == mid: 
                    if z0 < 2.6: continue
                    z0 = max(z0, hd + .05)
                bars(bar, [V(a, 0, z0), V(e, 0, z0), V(e, 0, z1), V(a, 0, z1)], 4); [F.append([V(a + (e - a) * m / 2, 0, z0), V(a + (e - a) * (m + 1) / 2, 0, z0), V(a + (e - a) * (m + 1) / 2, 0, z1), V(a + (e - a) * m / 2, 0, z1)]) for m in (0, 1)]
            g, w = sort_(q, F, .32, .06); panes(s, f'g{d}{i}', g); washed(s, f'v{d}{i}', w); G, W_ = [], []
            for k in range(3):
                c0, c1 = 1 - 2 * IN[k][0] / wide, 1 - 2 * IN[k + 1][0] / wide; f = lambda u, j: V((xs[i] + .04 + (xs[i + 1] - xs[i] - .08) * u) * (c0, c1)[j], IN[k + j][0], IN[k + j][1]); bars(bar, [f(0, 0), f(1, 0), f(1, 1), f(0, 1)], 4); g, w = sort_(q, [[f(m / 2, 0), f(m / 2 + .5, 0), f(m / 2 + .5, 1), f(m / 2, 1)] for m in (0, 1)], .42, .36); G += g; W_ += w
            panes(s, f'r{d}{i}', G); washed(s, f'u{d}{i}', W_)
        x0, x1 = xs[mid], xs[mid + 1]; ybox(rib, x0, x1, -.07, .07, hd - .04, hd + .05, IR, R, ch=0)
        if d in (0, 2): w = (x1 - x0) / 2; leafdoor(s, f'o{d}a', R, x0 + .06, w - .07, 2.7, -100 if d == 0 else 104); leafdoor(s, f'o{d}b', R, x1 - .06, w - .07, 2.7, 118 if d == 0 else -96, -1)
    # lantern on top
    w, d, z = W / 2 - 4.4, D / 2 - 4.4, 9.8; b = MB(); b.box((0, 0, z + .06), (2 * w + .3, 2 * d + .3, .14), IR, ch=.02, M=None); [b.tube([(sx * (w - .1) * u, sy * (d - .1) * v, z + .1), (sx * (w - .1) * u, sy * (d - .1) * v, z + 1.0)], .035, IR, 5, caps=False) for sx in (-1, 1) for sy in (-1, 1) for u, v in ((1, 1), (.34, 1), (1, .3))]; b.box((0, 0, z + 1.05), (2 * w + .3, 2 * d + .3, .1), IR, ch=.02); P = [(-w - .2, -d - .2), (w + .2, -d - .2), (w + .2, d + .2), (-w - .2, d + .2)]; zt = z + 2.0
    for i in range(4): p, r = P[i], P[(i + 1) % 4]; T0 = [(p[0] * .3, p[1] * .1), (r[0] * .3, r[1] * .1)]; quad(b, [(*p, z + 1.1), (*r, z + 1.1), (*T0[1], zt), (*T0[0], zt)], 'copperp', cell=1.2); quad(b, [(*r, z + 1.09), (*p, z + 1.09), (*T0[0], zt - .02), (*T0[1], zt - .02)], IR, cell=1.2)
    quad(b, [(-w * .34, -d * .13, zt), (w * .34, -d * .13, zt), (w * .34, d * .13, zt), (-w * .34, d * .13, zt)], 'copperp'); b.lathe([(.16, zt), (.12, zt + .2), (.05, zt + .35), (.15, zt + .5), (.10, zt + .64), (.02, zt + 1.2)], 'giltpl', 8); s.put(b, 'lyhty', 'fixed', 'steel', [box(0, 0, z + 1.4, w + .2, d + .2, .4)])
    s.put(rib, 'runko', 'fixed', 'steel', rb); s.put(bar, 'saleet', 'fixed', 'steel', [box(0, 0, 9.8, 2, 2, .05)], ghost=True)
    b = MB(); quad(b, [(-W / 2 + .1, -D / 2 + .1, .06), (W / 2 - .1, -D / 2 + .1, .06), (W / 2 - .1, D / 2 - .1, .06), (-W / 2 + .1, D / 2 - .1, .06)], CK, cell=1.6); s.put(b, 'lattia', 'fixed', 'rock', [box(0, 0, -.22, W / 2, D / 2, .28)])
    # round bed with the great palms
    b = MB(); n = 12; R0, R1, h = 3.1, 2.85, .56; A = [2 * math.pi * i / n for i in range(n + 1)]
    for a, e in zip(A, A[1:]): c = lambda r, t, z: (r * math.cos(t), r * math.sin(t), z); quad(b, [c(R0, a, -.1), c(R0, e, -.1), c(R0, e, h), c(R0, a, h)], 'brick'); quad(b, [c(R0 + .05, a, h - .09), c(R0 + .05, e, h - .09), c(R0 + .05, e, h), c(R0 + .05, a, h)], CP); quad(b, [c(R0 + .05, a, h), c(R0 + .05, e, h), c(R1, e, h), c(R1, a, h)], CP); quad(b, [c(R1, e, h - .2), c(R1, a, h - .2), c(R1, a, h), c(R1, e, h)], 'brick'); quad(b, [c(R1, a, h - .1), c(R1, e, h - .1), c(.8, e, h + .1), c(.8, a, h + .1)], 'earth'); b.add([c(.8, a, h + .1), c(.8, e, h + .1), (0, 0, h + .14)], [(0, 1, 2)], [[(0, 0), (1, 0), (.5, 1)]], 'earth', True)
    s.put(b, 'allas', 'fixed', 'rock', [mbox(T(0, 0, 0, rz=30 * k), (0, 0, h / 2 - .06), (R0 * .966, R0 * .259, h / 2 + .06)) for k in range(6)])
    # gallery along three sides, stair along the back
    zg = 4.0; b = MB(); bx = []; GW = 1.45
    for x0, x1, y0, y1 in ((-W / 2 + .12, W / 2 - .12, -D / 2 + .12, -D / 2 + .12 + GW), (-W / 2 + .12, -W / 2 + .12 + GW, -D / 2 + .12 + GW, D / 2 - .12), (W / 2 - .12 - GW, W / 2 - .12, -D / 2 + .12 + GW, D / 2 - .12)): ybox(b, x0, x1, y0, y1, zg - .05, zg, 'greypaint', ch=0); bx.append(box((x0 + x1) / 2, (y0 + y1) / 2, zg - .06, (x1 - x0) / 2, (y1 - y0) / 2, .06))
    for x, y, r in [(x, -D / 2 + .1, 90) for x in (-6.9, -4.5, -2.29, 0, 2.29, 4.5, 6.9)] + [(sx * (W / 2 - .1), y, 180 if sx > 0 else 0) for sx in (-1, 1) for y in (-4.2, -1.4, 1.4, 4.2, 6.6)]: M = T(x, y, 0, rz=r); b.tube([(0, 0, zg - .95), (.5, 0, zg - .75), (.95, 0, zg - .40), (1.25, 0, zg - .06)], .022, IR, 5, caps=False, M=M); b.tube([(0, 0, zg - .1), (GW, 0, zg - .1)], .026, IR, 5, caps=False, M=M)
    s.put(b, 'parvi', 'fixed', 'steel', bx); xi, yi = W / 2 - .12 - GW, D / 2 - .12; f0 = -D / 2 + .12 + GW
    rail(s, 'ra', [(-xi, f0), (-xi / 3, f0)], zg, .98, IR); rail(s, 'rb', [(-xi / 3, f0), (xi / 3, f0)], zg, .98, IR); rail(s, 'rc', [(xi / 3, f0), (xi, f0)], zg, .98, IR); rail(s, 'rd', [(-xi, f0), (-xi, 0)], zg, .98, IR); rail(s, 're', [(-xi, 0), (-xi, yi)], zg, .98, IR); rail(s, 'rf', [(xi, f0), (xi, 0)], zg, .98, IR); rail(s, 'rg', [(xi, 0), (xi, 5.45)], zg, .98, IR); rail(s, 'rh', [(-xi, yi), (-W / 2 + .12, yi)], zg, .98, IR); rail(s, 'ri', [(xi, yi), (W / 2 - .12, yi)], zg, .98, IR)
    n, run, w = 20, .27, 1.15; M = T(xi - n * run, 6.2, .06, rz=-90); b = MB(); bx = []; h = (zg - .06) / n
    for i in range(n): b.box((0, (i + .5) * run, (i + 1) * h - .02), (w, run + .02, .04), 'greypaint', ch=0, M=M); bx.append(mbox(M, (0, (i + .5) * run, (i + 1) * h - .07), (w / 2, run / 2 + .01, .07)))
    a = math.atan2(zg - .06, n * run); L = math.hypot(zg - .06, n * run)
    for sx in (-1, 1):
        b.box((sx * (w / 2 + .01), n * run / 2, (zg - .06) / 2 - .04), (.03, L, .24), IR, (math.degrees(a), 0, 0), ch=0, M=M)
    for i in range(0, n + 1, 2): b.tube([(w / 2, min(i, n - .3) * run, min(i, n - .3) * h), (w / 2, min(i, n - .3) * run, min(i, n - .3) * h + .92)], .016, IR, 5, caps=False, M=M)
    b.box((w / 2, n * run / 2, (zg - .06) / 2 + .92), (.05, L, .04), 'darkwood', (math.degrees(a), 0, 0), ch=0, M=M); s.put(b, 'portaat', 'fixed', 'steel', bx)
    b = MB(); [pot(b, x, y, .06, r, r * 1.7, l) for x, y, r, l in ((-3.6, -2.2, .3, None), (3.5, 2.3, .3, None), (-5.8, 5.6, .34, None), (-5.0, 5.9, .24, None), (5.7, -5.2, .34, None), (4.8, -5.7, .22, 70), (-5.6, -5.4, .28, None), (-2.1, 5.7, .2, 20))]; s.put(b, 'ruukut', 'panel', 'glass', [box(x, y, .32, r, r, .26) for x, y, r in ((-3.6, -2.2, .3), (3.5, 2.3, .3), (-5.8, 5.6, .34), (5.7, -5.2, .34), (-5.6, -5.4, .28))], hp=16)
    for i, (x, y, rz) in enumerate(((-4.9, 3.4, 60), (5.0, -3.0, 240))):
        b = MB(); M = T(x, y, .06, rz=rz); [ybox(b, -.8, .8, -.22 + .15 * k, -.10 + .15 * k, .42, .455, 'whitev', M, ch=0) for k in range(3)]; [ybox(b, -.8, .8, .20, .235, z, z + .11, 'whitev', M, ch=0) for z in (.58, .75)]; [b.tube([(sx * .68, -.2, 0), (sx * .68, -.16, .42), (sx * .68, .2, .42), (sx * .68, .25, .9)], .022, 'iron', 5, M=M) for sx in (-1, 1)]; [b.tube([(sx * .68, .16, .42), (sx * .68, .26, 0)], .022, 'iron', 5, M=M) for sx in (-1, 1)]; s.put(b, f'penkki{i}', 'panel', 'wood', [mbox(M, (0, 0, .43), (.8, .22, .04)), mbox(M, (0, .22, .72), (.8, .03, .16))], hp=30)
    sacks(s, 'sk0', -1.9, -5.55, .06, 3, 3, 0, 4); sacks(s, 'sk1', 2.9, -5.55, .06, 3, 3, 0, 5); return s
# ---------------------------------------------------------------- boiler house with its tall chimney
def lt_kattila():
    s = small('lt_kattila', .8); W, D, H = 8.0, 6.0, 3.3; wins = {'s': [(-2.6, 1.0, 1.1, 2.3), (2.6, 1.0, 1.1, 2.3)], 'e': [(0, 1.4, 1.1, 2.3)]}; doors = {'s': [(0, 2.0, 2.4)], 'o': [(0, 1.2, 2.2)]}; sh = Shell(s, W, D, .38, 2.0); sh.storey(0, 0, H, 'clinker', 'limein', wins, doors, 12, win={'style': 'none', 'frame': 'greentrim', 'rev': 'clinker'})
    for d, w in (('s', 2.0), ('o', 1.2)): h = 2.4 if d == 's' else 2.2; opening(s, f'k{d}', sh.F[d], sh.u(d, 0), w, 0, h, .38, 'greyv')

    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, .08, 'fieldstone', .05, .6)]; quad(b, [(-W / 2 + .3, -D / 2 + .3, .085), (W / 2 - .3, -D / 2 + .3, .085), (W / 2 - .3, D / 2 - .3, .085), (-W / 2 + .3, D / 2 - .3, .085)], 'clinker', cell=1.2); s.put(b, 'base', 'fixed', 'rock', B)
    for d in 'eo': gable2(s, f'g{d}', sides(W, D)['seno'.index(d)] @ T(0, .19), D, H, 38, 'clinker', 'clinker', th=.3, cols=3, mat='brick', core='brick', make=mpanel)
    tile_roof(s, W, D, H, 38, .4, .35, 4, 2, hp=80)
    # the chimney stands at the back
    b = MB(); [b.lathe([(.95, -.4), (.95, 1.4), (.86, 1.5), (.62, 12.6), (.74, 12.8), (.76, 13.3), (.60, 13.35), (.45, 13.35), (.42, 12.4)], 'clinker', 12, T(1.9, D / 2 + 1.05, 0))]; [b.lathe([(r, z), (r + .03, z), (r + .03, z + .07), (r, z + .07)], 'iron', 12, T(1.9, D / 2 + 1.05, 0)) for z, r in ((4, .81), (7, .75), (10, .685))]; s.put(b, 'piippu', 'fixed', 'rock', [box(1.9, D / 2 + 1.05, 6.5, .62, .62, 6.8)])
    b = MB(); x, y = 1.9, 1.05; b.box((x, y, .45), (1.7, 2.6, .74), 'brick', ch=.02); b.lathe([(0, -1.35), (.62, -1.33), (.72, -1.2), (.72, 1.2), (.62, 1.33), (0, 1.35)], 'rust', 16, T(x, y, 1.42, rx=90)); [b.lathe([(.725, z), (.75, z), (.75, z + .08), (.725, z + .08)], 'iron', 16, T(x, y, 1.42, rx=90)) for z in (-1.1, -.04, 1.0)]; b.lathe([(0, 0), (.26, 0), (.26, .05), (0, .06)], 'iron', 12, T(x, y - 1.36, 1.35, rx=90)); b.box((x, y - 1.33, .5), (.62, .06, .46), 'iron', ch=.01); b.tube([(x + .3, y + .2, 2.1), (x + .3, y + .2, 2.7), (x - 2.6, y + .2, 2.7), (x - 5.6, y + .2, 2.7)], .07, 'rust', 7); b.tube([(x - .2, y - .5, 2.1), (x - .2, y - .5, 2.5), (x - 2.6, y - .5, 2.5), (x - 5.6, y - .5, 2.5)], .07, 'rust', 7); s.put(b, 'kattila', 'fixed', 'steel', [box(x, y, 1.1, .85, 1.34, 1.05)])
    b = MB(); q = random.Random(3); grid(b, -3.55, -.6, .4, 2.6, lambda x, y: .05 + 1.15 * max(0, min(1, (y - .3) / 1.7)) * max(0, min(1, (-.5 - x) / 1.2)) * (.86 + .14 * nz(x * 2, y * 2)), 'coal', 9, 7); [rock(b, (q.uniform(-3, -.4), q.uniform(-.6, .8), .12), q.uniform(.06, .13), k, (1, 1, .8), 'coal', 6, 4) for k in range(12)]; s.put(b, 'hiilet', 'fixed', 'rock', [box(-2.4, 1.9, .5, 1.1, .65, .5)])
    b = MB(); b.tube([(-.2, -1.0, .1), (-.55, -1.6, 1.35)], .018, 'wood', 5); b.box((-.12, -.86, .16), (.28, .36, .03), 'iron', (18, 0, 12)); b.lathe([(.2, 0), (.27, .34), (.25, .34), (.18, .02), (0, .02)], 'tin', 10, T(.7, -1.6, .09)); s.put(b, 'lapio', 'window', 'wood', [box(-.3, -1.2, .6, .2, .4, .5)], ghost=True, inner=True, hp=6); crate(s, 'kk', 3.2, -1.9, .09, .9, .6, .6, 6); return s
# ---------------------------------------------------------------- the gardener's cottage
def lt_puutarhuri():
    s = small('lt_puutarhuri', .8); W, D, H, F0 = 10.4, 6.6, 3.2, .42; wins = {'s': [(-3.7, 1.1, F0 + .75, F0 + 2.15), (-1.6, 1.1, F0 + .75, F0 + 2.15), (3.4, 1.1, F0 + .75, F0 + 2.15)], 'e': [(0, 1.1, F0 + .75, F0 + 2.15)], 'o': [(-1.0, 1.1, F0 + .75, F0 + 2.15)], 'n': [(-3.0, 1.1, F0 + .75, F0 + 2.15)]}; doors = {'s': [(1.0, 1.15, F0 + 2.1)], 'n': [(2.4, 1.1, F0 + 2.1)]}
    sh = Shell(s, W, D, .4, 2.1); sh.storey(0, F0, H, 'greenl', 'limein', wins, {k: [(a, w, h - F0) for a, w, h in v] for k, v in doors.items()}, 31, win={'style': 'band', 'orn': 'whitel', 'frame': 'white'})
    for d, v in doors.items():
        for a, w, h in v: opening(s, f'k{d}', sh.F[d], sh.u(d, a), w, F0, h, .4, 'white'); leaf(s, f'ov{d}', sh.F[d], sh.u(d, a), w, h - F0, .4, 'door', 102, -1, F0, 1)
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F0, 'fieldstone', .08, .8)]; B += steps(b, T(0, -D / 2, 0), 1.0, 1.7, F0, 2, 'trimstone'); B += steps(b, T(0, D / 2, 0, rz=180), -2.4, 1.6, F0, 2, 'trimstone'); s.put(b, 'base', 'fixed', 'rock', B); floor(s, 'fl', -W / 2 + .4, W / 2 - .4, -D / 2 + .4, D / 2 - .4, F0 + .02, 3, 2, inner=True)
    inwall(s, 'iw', T(-.2, -D / 2 + .4, 0, rz=90), D - .8, F0, H, [(4.4, 1.05, 2.05)], 'limein', 'limein', .16, 3)
    for d in 'eo': gable2(s, f'g{d}', sides(W, D)['seno'.index(d)] @ T(0, .2), D, H, 44, 'greenl', 'greenl', th=.32, cols=3, wins=[(D / 2, .8, H + .7, H + 1.6)], mat='brick', core='brick', make=mpanel)
    deck(s, 'vk', -W / 2 + .3, W / 2 - .3, -D / 2 + .3, D / 2 - .3, H + .02, 'planks', 4, 2, ceiling='whitel', hp=60); tile_roof(s, W, D, H, 44, .5, .45, 5, 2, hp=70); stack(s, 'pii', .28, .1, H, 7.6, .55, .8)
    tilestove(s, 'uuni', .28, .1, F0, 2.3, 90, .9, .7, 'ceramic'); table(s, 'pt', -2.7, -.5, F0, 1.5, .8, 5); chair(s, 't0', -2.8, .5, F0, 175); chair(s, 't1', -1.6, -.6, F0, 82)
    dresser(s, 'lip', -4.5, 1.9, F0, 90, 1.1); cupboard(s, 'kaap', 4.4, 1.6, F0, -90, 1.1, 2.0, 'greentrim'); shelves(s, 'hyl', sh.F['n'] @ T(sh.u('n', 0) - .55, .21, F0), 1.9, 2.1, .32, 5, 'purkit', 'darkwood'); staging(s, 'siem', 1.9, 4.6, -2.75, -2.0, 6, .5); crate(s, 'om0', 3.9, -.4, F0 + .02, .8, .55, .4, 10); crate(s, 'om1', 3.0, 1.9, F0 + .02, .8, .55, .4, -20); return s
if __name__ == '__main__': main('lasitalo', [lt_siipi, lt_keski, lt_kattila, lt_puutarhuri])
