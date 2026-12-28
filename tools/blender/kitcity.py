"""Building kit for the town: thick plastered brick walls with deep windows, cornices, balconies, stairs, shop fronts and town furniture."""
from kit44 import *
from houses import table, bench, chair, bed, shelf
S3 = {'apteekki': (0, 0, 512, 96), 'kahvila': (512, 0, 1024, 96), 'leipomo': (0, 96, 512, 176), 'kino': (512, 96, 1024, 176), 'pankki': (0, 176, 1024, 256), 'kirjapaino': (0, 256, 512, 336), 'halli': (512, 256, 1024, 336), 'tulli': (0, 336, 512, 400), 'torni': (512, 336, 1024, 400), 'k0': (0, 400, 256, 464), 'k1': (256, 400, 512, 464), 'k2': (512, 400, 768, 464), 'k3': (768, 400, 1024, 464), 'p0': (0, 464, 192, 752), 'p1': (192, 464, 384, 752), 'p2': (384, 464, 576, 752), 'lehti': (576, 464, 768, 752), 'lista': (768, 464, 1024, 752), 'kello': (0, 754, 256, 1010), 'purkit': (256, 752, 640, 880), 'leivat': (640, 752, 1024, 880), 'kirjasin': (256, 880, 512, 1024), 'filmi': (512, 880, 768, 1024), 'kassa': (768, 880, 1024, 952), 'wc': (768, 952, 896, 1024), 'n8': (896, 952, 1024, 1024), 'K': (631, 108, 667, 168), 'I': (664, 108, 684, 168), 'N': (683, 108, 716, 168), 'O': (716, 108, 752, 168)}
def sign3(b, r, c, w, h, M=None): sign(b, S3[r], c, w, h, M, 'signs3')
def sign2side(b, r, M, w, h, t=.02):
    """Sign that can be read from both sides; M = its middle."""
    for k in (0, 180): sign3(b, r, (0, -t, 0), w, h, M @ T(rz=k))
def ybox(b, x0, x1, y0, y1, z0, z1, mat, M=None, **k): b.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), mat, M=M, **k)
# ------------------------------------------------------------------ windows
def glasspanes(s, id, M, y, cells):
    """One glass piece; every cell (x0, x1, z0, z1) cracks by itself."""
    g = MB(); bx = []
    for a, e, k, t in cells: bx.append(mbox(M, ((a + e) / 2, y, (k + t) / 2), ((e - a) / 2, .012, (t - k) / 2))); quad(g, [(a, y - .005, k), (e, y - .005, k), (e, y - .005, t), (a, y - .005, t)], 'glass', M, cell=9); quad(g, [(e, y + .005, k), (a, y + .005, k), (a, y + .005, t), (e, y + .005, t)], 'glass', M, cell=9)
    s.put(g, id, 'glass', 'glass', bx)
def surround(b, M, x, w, z0, z1, h, style, mat):
    """What frames a window on the outside of the house. h = half the wall."""
    y = -h; W = w / 2
    if style == 'none': return
    p = .035
    if style in ('band', 'head', 'ped', 'key'):
        for sg in (-1, 1): ybox(b, x + sg * W, x + sg * (W + .15), y - p, y + .01, z0, z1 + .15, mat, M)
        ybox(b, x - W, x + W, y - p, y + .01, z1, z1 + .15, mat, M)
    if style in ('head', 'ped'): ybox(b, x - W - .2, x + W + .2, y - .13, y + .01, z1 + .22, z1 + .3, mat, M, ch=.015); ybox(b, x - W - .15, x + W + .15, y - .07, y + .01, z1 + .15, z1 + .22, mat, M)
    if style == 'ped':
        t = .34; b.add([(x - W - .2, y - .1, z1 + .3), (x + W + .2, y - .1, z1 + .3), (x, y - .1, z1 + .3 + t)], [(0, 1, 2)], [[(0, 0), (w, 0), (w / 2, t)]], mat, False, M); L = math.hypot(W + .2, t); an = math.degrees(math.atan2(t, W + .2))
        for sg in (-1, 1): b.box((x + sg * (W + .2) / 2, y - .06, z1 + .31 + t / 2), (L + .06, .16, .07), mat, (0, sg * an, 0), M=M)
    if style == 'key': b.add([(x - .09, y - .08, z1 - .04), (x + .09, y - .08, z1 - .04), (x + .15, y - .08, z1 + .24), (x - .15, y - .08, z1 + .24), (x - .09, y, z1 - .04), (x + .09, y, z1 - .04), (x + .15, y, z1 + .24), (x - .15, y, z1 + .24)], [(0, 1, 2, 3), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7), (4, 5, 1, 0)], [[(0, 0), (.2, 0), (.2, .2), (0, .2)]] * 5, mat, False, M)
    if style == 'rough':  # blocks of cut stone up the sides, wide and narrow in turn
        n = max(3, round((z1 - z0) / .34)); d = (z1 - z0) / n
        for k in range(n + 1):
            for sg in (-1, 1): q = .3 if k % 2 else .18; ybox(b, x + sg * W, x + sg * (W + q), y - .05, y + .01, z0 + k * d + .012, z0 + (k + 1) * d - .012, mat, M, ch=.012)
        for k in range(5): a, e = x - W - .06 + (w + .12) * k / 5, x - W - .06 + (w + .12) * (k + 1) / 5; ybox(b, a + .008, e - .008, y - (.09 if k == 2 else .05), y + .01, z1, z1 + (.42 if k == 2 else .32), mat, M, ch=.012)
def cwin(s, id, M, x, w, z0, z1, th, rev='whitel', frame='white', kind='T', style='band', orn='whitel', sill='trimstone', deep=.17, inside=True, board=False, inn='whitel'):
    """Window of a stone house: the frame sits deep in the wall. kind: T = two casements and a light above, X = shop pane with lights above, G = many small panes (workshops), 1 = one pane (far houses)."""
    f = MB(); h = th / 2; H = z1 - z0; Y = -h + deep; W = w / 2
    for sg in (-1, 1): ybox(f, x + sg * (W - .012), x + sg * (W + .012), -h - .001, h + .001, z0, z1, rev, M)
    ybox(f, x - W, x + W, -h - .001, h + .001, z1 - .012, z1 + .012, rev, M); ybox(f, x - W, x + W, Y - .02, h + .02, z0 - .014, z0 + .02, 'white' if inside else rev, M)
    if sill: f.box((x, -h + deep / 2 - .055, z0 + .01), (w + .16, deep + .13, .06), sill, (5, 0, 0), ch=.01, M=M)
    surround(f, M, x, w, z0, z1, h, style, orn); q = .055; e = .012
    for sg in (-1, 1): ybox(f, x + sg * (W - e), x + sg * (W - e - q), Y - .035, Y + .035, z0, z1, frame, M)
    for z in (z0 + q / 2 + .015, z1 - q / 2 - e): ybox(f, x - W, x + W, Y - .034, Y + .034, z - q / 2, z + q / 2, frame, M)
    A, E, K, T_ = x - W + q, x + W - q, z0 + q + .01, z1 - q; cells = []
    if kind == 'T' or kind == 'X':
        n = 2 if kind == 'T' else max(2, round(w / 1.1)); zt = z0 + H * (.68 if kind == 'T' else .76); ybox(f, x - W, x + W, Y - .045, Y + .035, zt - .035, zt + .035, frame, M); m = n if kind == 'T' else 1
        for i in range(1, n): xx = x - W + w * i / n; ybox(f, xx - .032, xx + .032, Y - .035, Y + .034, zt if kind == 'X' else z0, z1, frame, M)
        for i in range(m): cells.append((A + (E - A) * i / m, A + (E - A) * (i + 1) / m, K, zt))
        for i in range(n): cells.append((A + (E - A) * i / n, A + (E - A) * (i + 1) / n, zt, T_))
    elif kind == 'G':
        nx, nz_ = max(2, round(w / .5)), max(2, round(H / .55))
        for i in range(1, nx): xx = A + (E - A) * i / nx; ybox(f, xx - .015, xx + .015, Y - .02, Y + .02, z0, z1, frame, M)
        for j in range(1, nz_): zz = K + (T_ - K) * j / nz_; ybox(f, x - W, x + W, Y - .018, Y + .018, zz - .015, zz + .015, frame, M)
        cells = [(A + (E - A) * i / nx, A + (E - A) * (i + 1) / nx, K + (T_ - K) * j / nz_, K + (T_ - K) * (j + 1) / nz_) for i in range(nx) for j in range(nz_)]
    else:
        zt = z0 + H * .7; ybox(f, x - W, x + W, Y - .045, Y + .03, zt - .03, zt + .03, frame, M); ybox(f, x - .03, x + .03, Y - .035, Y + .03, z0, zt, frame, M); cells = [(A, E, K, T_)]
    if inside:
        for sg in (-1, 1): ybox(f, x + sg * W, x + sg * (W + .09), h - .005, h + .022, z0 - .05, z1 + .09, 'white', M)
        ybox(f, x - W, x + W, h - .005, h + .022, z1, z1 + .09, 'white', M); ybox(f, x - W - .1, x + W + .1, h - .005, h + .07, z0 - .03, z0 + .012, 'white', M)
    if board:  # nailed up from outside
        q_ = random.Random(int(x * 77) + int(z0 * 31)); z = z0 + .04
        while z < z1 - .1: hh = q_.uniform(.15, .21); f.box((x + q_.uniform(-.03, .03), -h - .05 if style != 'none' else -h - .02, z + hh / 2), (w + q_.uniform(.1, .3), .028, hh), q_.choice(['planks', 'wood', 'planks']), (0, q_.uniform(-1.6, 1.6), 0), grain=0, M=M); z += hh + (q_.uniform(.0, .03) if q_.random() < .8 else q_.uniform(.06, .16))
    s.put(f, id + 'f', 'window', 'wood', [mbox(M, (x, 0, (z0 + z1) / 2), (w / 2, h, H / 2))], ghost=True); glasspanes(s, id + 'g', M, Y, cells)
def archtop(s, id, M, x, w, z1, rise, th, out, inn, style=None, hp=60, kind='window'):
    """Fills the two upper corners of a square opening so that it ends in a round arch. z1 = top of the opening."""
    b = MB(); h = th / 2 + .004; W = w / 2; n = 8; R_ = (W * W + rise * rise) / (2 * rise); cz = z1 - R_; a0 = math.asin(min(1, W / R_)); P = [(x + math.sin(t) * R_, cz + math.cos(t) * R_) for t in np.linspace(-a0, a0, n * 2 + 1)]
    for y, m, fl in ((-h, out, False), (h, inn, True)):
        for i in range(2 * n): (a, za), (e, ze) = P[i], P[i + 1]; q = [(a, y, za), (e, y, ze), (e, y, z1), (a, y, z1)]; b.add(q, [(3, 2, 1, 0) if fl else (0, 1, 2, 3)], [[(p[0], p[2]) for p in (q[::-1] if fl else q)]], m, False, M)
    b.add([(a, y, z) for a, z in P for y in (-h, h)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(2 * n)], [[(0, i * .1), (th, i * .1), (th, i * .1 + .1), (0, i * .1 + .1)] for i in range(2 * n)], out, True, M)
    if style:  # wedge stones round the arch
        for i in range(2 * n):
            t = (i + .5) / n - 1; an = t * a0; r = R_ + .16; b.box((x + math.sin(an) * r, -h - .03, cz + math.cos(an) * r), (2 * a0 * r / (2 * n) - .014, .09, .32 + (.1 if i in (n - 1, n) else 0)), style, (0, math.degrees(an), 0), ch=.012, M=M)
    s.put(b, id, kind, 'brick', [mbox(M, (x, 0, z1 - rise / 2), (W, th / 2, rise / 2))] if kind == 'window' else [mbox(M, (x + sg * W * .8, 0, z1 - rise * .4), (W * .2, th / 2, rise * .4)) for sg in (-1, 1)] + [mbox(M, (x, 0, z1 - .04), (W, th / 2, .05))], ghost=kind == 'window', hp=hp if kind == 'window' else None)
# ------------------------------------------------------------------ whole storeys
class Shell:
    """The four outer walls of a W x D house. Places are given in the coordinates of the house: x along south and north, y along east and west."""
    def __init__(o, s, W, D, th=.42, step=2.1): o.s, o.W, o.D, o.th, o.step = s, W, D, th, step; o.F = {d: M @ T(0, th / 2) for d, M in zip('seno', sides(W, D))}; o.F['e'] = o.F['e'] @ T(th, 0); o.F['o'] = o.F['o'] @ T(th, 0); o.L = {'s': W, 'n': W, 'e': D - 2 * th, 'o': D - 2 * th}
    def u(o, d, p): return {'s': p + o.W / 2, 'n': o.W / 2 - p, 'e': p + o.D / 2 - o.th, 'o': o.D / 2 - o.th - p}[d]
    def p(o, d, u): return {'s': u - o.W / 2, 'n': o.W / 2 - u, 'e': u - o.D / 2 + o.th, 'o': o.D / 2 - o.th - u}[d]
    def storey(o, k, z0, z1, out, inn, wins={}, doors={}, seed=0, win={}, cuts={}, core='brick', mat='brick', hp=None, zs=None, skip='', step=None, make=None):
        """wins[side] = [(place, width, bottom, top[, extra window options])], doors[side] = [(place, width, height)]. out and inn: a surface, or a function of (side, place)."""
        for d in 'seno':
            if d in skip: continue
            M = o.F[d]; ws = [(o.u(d, w[0]), *w[1:4]) for w in wins.get(d, ())]; ds = [(o.u(d, q[0]), *q[1:3]) for q in doors.get(d, ())]; at = lambda m, d=d: (lambda x: m(d, o.p(d, x))) if callable(m) else m
            wall(o.s, f'{d}{k}', M, o.L[d], z0, z1, ws, ds, at(out), at(inn), th=o.th, step=step or o.step, zs=zs or [z0, z1], corner=(0, 0), trim=None, frames=False, make=make or mpanel, mat=mat, core=core, seed=seed + 'seno'.index(d) * 5 + k * 23, hp=hp, cuts=[o.u(d, c) for c in cuts.get(d, ())])
            for i, w in enumerate(wins.get(d, ())): kw = {**win, **(w[4] if len(w) > 4 else {})}; ar = kw.pop('arch', 0); wg = kw.pop('wedge', None); free = kw.pop('open', False); free or cwin(o.s, f'{d}{k}w{i}', M, ws[i][0], w[1], w[2], w[3], o.th, **kw); ar and archtop(o.s, f'{d}{k}a{i}', M @ T(0, 0), ws[i][0], w[1] - .02, w[3], ar, o.th, kw.get('rev', 'whitel'), kw.get('inn', 'whitel'), wg)
def moulding(b, sh, z, prof, mat, on='seno', gaps=None):
    """Bands running round the house. prof: boxes (bottom, top, how far out). Corners meet when both sides carry the band."""
    ring = {'s': 'oe', 'e': 'sn', 'n': 'eo', 'o': 'ns'}
    for d, M in zip('seno', sides(sh.W, sh.D)):
        if d not in on: continue
        L = sh.W if d in 'sn' else sh.D
        cuts = sorted(gaps.get(d, [])) if gaps else [] # doorways the band stops at
        for a, e, o in prof:
            ends = [-(o if ring[d][0] in on else 0), *[v for g0 in cuts for v in g0], L + (o if ring[d][1] in on else 0)]
            for x0, x1 in zip(ends[::2], ends[1::2]): quad(b, [(x0, -o, z + a), (x1, -o, z + a), (x1, -o, z + e), (x0, -o, z + e)], mat, M, cell=2.2); quad(b, [(x0, -o, z + e), (x1, -o, z + e), (x1, .04, z + e), (x0, .04, z + e)], mat, M, cell=2.2); quad(b, [(x0, .04, z + a), (x1, .04, z + a), (x1, -o, z + a), (x0, -o, z + a)], mat, M, cell=2.2); [quad(b, [(x, (.04, -o)[g < 0], z + a), (x, (-o, .04)[g < 0], z + a), (x, (-o, .04)[g < 0], z + e), (x, (.04, -o)[g < 0], z + e)], mat, M, cell=9) for x, g in ((x0, 1), (x1, -1))]
def dentils(b, sh, z, mat, on='s', size=.13, gap=.3, out=.12, h=.14):
    for d, M in zip('seno', sides(sh.W, sh.D)):
        if d not in on: continue
        L = sh.W if d in 'sn' else sh.D; n = int(L / gap); [ybox(b, L * (i + .5) / n - size / 2, L * (i + .5) / n + size / 2, -out, .02, z, z + h, mat, M) for i in range(n)]
CORNICE = [(0, .1, .06), (.1, .24, .16), (.24, .34, .3), (.34, .42, .36)]
def quoins(b, sh, z0, z1, mat, on=('se', 'so'), h=.36, d=.035):
    """Cut stones at the corners, long and short in turn."""
    n = max(1, round((z1 - z0) / h)); W, D = sh.W / 2, sh.D / 2
    for c in on:
        sx, sy = 1 if 'e' in c else -1, -1 if 's' in c else 1
        for k in range(n): a, e = z0 + (z1 - z0) * k / n + .012, z0 + (z1 - z0) * (k + 1) / n - .012; l, m = (.62, .36) if k % 2 else (.36, .62); x, y = sx * W, sy * D; ybox(b, x + sx * d, x - sx * l, y + sy * d, y - sy * .02, a, e, mat, ch=.012); ybox(b, x + sx * d, x - sx * .02, y + sy * d, y - sy * m, a, e, mat, ch=.012)
def pipe(s, id, x, y, z0, z1, ny=-1, nx=0, mat='greypaint', r=.055):
    """Rain pipe with a funnel at the top, brackets and a bent foot. n = away from the wall."""
    n = max(1, round((z1 - z0) / 3.4)); P = lambda o, z: (x + nx * o, y + ny * o, z)
    for i in range(n):
        a, e = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n; b = MB(); b.tube([P(.1, a + (.3 if i == 0 else 0)), P(.1, e - (.4 if i == n - 1 else 0))], r, mat, 8, caps=False); [b.tube([P(.1, z - .02), P(.1, z + .02)], r + .018, 'iron', 8) for z in (a + .5, e - .6)]; [b.tube([P(-.01, z), P(.09, z)], .014, 'iron', 5) for z in (a + .5, e - .6)]
        if i == 0: b.tube([P(.1, a + .32), P(.12, a + .16), P(.3, a + .06)], r + .004, mat, 8, caps=False); b.tube([P(.3, a + .06), P(.12, a + .16), P(.1, a + .32)], r - .006, 'dark', 8, caps=False)
        if i == n - 1: b.tube([P(.1, e - .42), P(.06, e - .2), P(.12, e)], [r, r, r * 1.9], mat, 8)
        s.put(b, f'{id}{i}', 'window', 'steel', [box(x, y, (a + e) / 2, .08 + abs(nx) * .06, .08 + abs(ny) * .06, (e - a) / 2)], ghost=True, hp=30)
def balcony(s, id, M, x, z, w=2.4, d=1.05, mat='trimstone', h=.95, belly=True):
    """Stone slab on brackets with a wrought iron railing. M: frame of the outer wall face, outside is -y."""
    b = MB(); ybox(b, x - w / 2, x + w / 2, -d, .05, z - .14, z, mat, M, ch=.02); ybox(b, x - w / 2 + .06, x + w / 2 - .06, -d + .06, .05, z - .22, z - .14, mat, M)
    for sg in (-1, 1): X = x + sg * (w / 2 - .32); b.prism([(0, -.75), (-.14, -.7), (-.2, -.46), (-.5, -.3), (-.72, -.22), (0, -.22)], .18, mat, (M or I4) @ T(X, 0, z), ch=.015)
    s.put(b, id + 's', 'beam', 'stone', [mbox(M, (x, -d / 2 + .02, z - .1), (w / 2, d / 2, .1))], hp=240); r = MB(); X0, X1, Yo = x - w / 2 + .05, x + w / 2 - .05, -d + .05; path = [(X0, 0), (X0, Yo), (X1, Yo), (X1, 0)]
    for (ax, ay), (ex, ey) in zip(path, path[1:]):
        L = math.dist((ax, ay), (ex, ey)); [strut(r, (ax, ay, z + k), (ex, ey, z + k), .045 if k > .5 else .025, .02, 'iron', M) for k in (h, h - .13, .09)]; n = max(2, round(L / .155))
        for i in range(n + (1 if ex == X1 and ey == 0 else 0)):
            t = i / n; px, py = ax + (ex - ax) * t, ay + (ey - ay) * t; nx, ny = (0, -1) if ay == ey else ((-1, 0) if ax < x else (1, 0)); g = .13 if belly else 0
            r.tube([(px, py, z), (px + nx * g, py + ny * g, z + .2), (px + nx * g * .8, py + ny * g * .8, z + .38), (px, py, z + .62), (px, py, z + h)] if belly and i % 2 else [(px, py, z), (px, py, z + h)], .0085, 'iron', 4, caps=False, M=M)
    s.put(r, id + 'r', 'panel', 'steel', [mbox(M, (x, Yo, z + h / 2), (w / 2 - .03, .03, h / 2)), mbox(M, (X0, Yo / 2, z + h / 2), (.03, -Yo / 2, h / 2)), mbox(M, (X1, Yo / 2, z + h / 2), (.03, -Yo / 2, h / 2))], hp=60)
def cdoor(s, id, M, x, w, h, th, z0=0, mat='door', open_=96, hinge=-1, double=False, light=0, rev='whitel', out=1, casing=True):
    """Town door with panels: opens inwards and stands open. light = height of a window above it, inside the same opening."""
    H = h - light - (.06 if light else 0); W = w / 2; f = MB(); hh = th / 2
    for sg in (-1, 1): ybox(f, x + sg * (W - .012), x + sg * (W + .012), -hh - .001, hh + .001, z0, z0 + h, rev, M); ybox(f, x + sg * (W - .01), x + sg * (W - .07), hh - .14, hh - .04, z0, z0 + h, mat, M)
    ybox(f, x - W, x + W, -hh - .001, hh + .001, z0 + h - .012, z0 + h + .012, rev, M); ybox(f, x - W, x + W, hh - .14, hh - .04, z0 + h - .07, z0 + h - .01, mat, M)
    if light: ybox(f, x - W, x + W, hh - .15, hh - .03, z0 + H, z0 + H + .07, mat, M); glasspanes(s, id + 'l', M, hh - .09, [(x - W + .07, x + W - .07, z0 + H + .07, z0 + h - .07)])
    if casing: [ybox(f, x + sg * W, x + sg * (W + .1), hh - .005, hh + .024, z0, z0 + h + .1, 'white', M) for sg in (-1, 1)]; ybox(f, x - W, x + W, hh - .005, hh + .024, z0 + h, z0 + h + .1, 'white', M)
    s.put(f, id + 'fr', 'window', 'wood', [mbox(M, (x, 0, z0 + h / 2), (W, hh, h / 2))], ghost=True)
    for i, q in enumerate((-1, 1) if double else (hinge,)):
        lw = (w - .14) / (2 if double else 1); d = MB(); L = M @ T(x + q * (W - .07), hh - .04 if out > 0 else -hh + .04, z0) @ T(rz=-q * open_ * out) @ T(-q * lw / 2, 0, H / 2); d.box((0, 0, 0), (lw - .01, .055, H - .02), mat, ch=.006, grain=2, M=L)
        for sy in (-1, 1): [d.box((0, sy * .03, zc * H), (lw - .24, .018, hz * H), mat, ch=.008, grain=2, M=L) for zc, hz in ((-.33, .2), (-.02, .3), (.33, .22))]; d.box((-q * (lw / 2 - .07), sy * .05, -.05), (.03, .05, .15), 'brass', ch=.006, M=L)
        s.put(d, f'{id}{i}', 'door', 'wood', [mbox(L, (0, 0, 0), (lw / 2 - .01, .032, H / 2 - .01))])
def inwall(s, id, M, L, z0, z1, doors=(), a='whitel', c='whitel', th=.16, seed=0, step=2.0, trim='white', zs=None, wins=()):
    """Brick wall between rooms with framed doorways (centre, width, height)."""
    wall(s, id, M, L, z0, z1, wins, doors, a, c, th=th, step=step, zs=zs or [z0, z1], corner=(0, 0), trim=None, frames=False, make=mpanel, mat='brick', core='brick', hp=170, seed=seed)
    for j, (x, w, h) in enumerate(doors): doorframe(s, f'{id}f{j}', M, x, w, h, th, z0, trim, .1)
def deck(s, id, x0, x1, y0, y1, z, mat='floor', nx=4, ny=2, kind='beam', hole=None, ceiling='render', hp=95, th=.12, long=False, cx=(), cy=(), cell=.62):
    """Floor of a town house: one flat face per section, boards, tiles or parquet, and a plastered ceiling below. Far fewer triangles than single boards."""
    def nodes(a, e, n, at):  # even sections, but with a joint exactly where the floor changes
        N = [a + (e - a) * i / n for i in range(n + 1)]
        for c in at: k = min(range(1, max(2, n)), key=lambda i: abs(N[i] - c)) if n > 1 else None; N = sorted(N + [c]) if k is None else [*N[:k], c, *N[k + 1:]]
        return N
    X_, Y_ = nodes(x0, x1, nx, cx), nodes(y0, y1, ny, cy)
    for i in range(len(X_) - 1):
        for j in range(len(Y_) - 1):
            a, e, c, d = X_[i], X_[i + 1], Y_[j], Y_[j + 1]; R4 = [(a, e, c, d)]; b = MB(); bx = []
            if hole and hole[0] < e - .01 and hole[1] > a + .01 and hole[2] < d - .01 and hole[3] > c + .01: h = (max(a, hole[0]), min(e, hole[1]), max(c, hole[2]), min(d, hole[3])); R4 = [r for r in ((a, h[0], c, d), (h[1], e, c, d), (h[0], h[1], c, h[2]), (h[0], h[1], h[3], d)) if r[1] - r[0] > .03 and r[3] - r[2] > .03]
            m = mat((a + e) / 2, (c + d) / 2) if callable(mat) else mat
            for p, q, u, w in R4:
                uv = [(u, p), (u, q), (w, q), (w, p)] if m == 'floor' or (m == 'planks') else [(p, u), (q, u), (q, w), (p, w)]; quad(b, [(p, u, z), (q, u, z), (q, w, z), (p, w, z)], m, None, uv, cell); bx.append(box((p + q) / 2, (u + w) / 2, z - th / 2, (q - p) / 2, (w - u) / 2, th / 2))
                if kind == 'beam': quad(b, [(p, w, z - th), (q, w, z - th), (q, u, z - th), (p, u, z - th)], ceiling, None, [(p, w), (q, w), (q, u), (p, u)], .8); [quad(b, k, 'wood', None, [(0, 0), (1, 0), (1, th), (0, th)], 9) for k in ([(p, u, z - th), (q, u, z - th), (q, u, z), (p, u, z)], [(q, u, z - th), (q, w, z - th), (q, w, z), (q, u, z)], [(q, w, z - th), (p, w, z - th), (p, w, z), (q, w, z)], [(p, w, z - th), (p, u, z - th), (p, u, z), (p, w, z)])]
            if bx: s.put(b, f'{id}{i}{j}', kind, 'wood' if kind == 'beam' else 'concrete', bx, hp=hp if kind == 'beam' else None)
def rail(s, id, pts, z, h=.95, mat='iron', hp=30, gap=.14, base=0):
    """Landing railing along points (x, y)."""
    b = MB(); bx = []
    for p, q in zip(pts, pts[1:]):
        L = math.dist(p, q); n = max(1, round(L / gap)); strut(b, (*p, z + h), (*q, z + h), .06, .04, 'darkwood'); strut(b, (*p, z + .1), (*q, z + .1), .03, .02, mat); [b.tube([(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, z), (p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, z + h)], .009 if i % n else .022, mat, 5, caps=False) for i in range(n + 1)]; M = along((*p, z + h / 2), (*q, z + h / 2)); bx.append(mbox(M, (L / 2, 0, 0), (L / 2, .03, h / 2)))
    s.put(b, id, 'panel', 'steel', bx, hp=hp)
def flight(s, id, M, w, rise, n, run=.27, rail_=0, mat='granite', under='whitel', solid=False):
    """Stone flight climbing along +y with a plastered underside and an iron railing (rail_: -1, 1, 2 = both)."""
    b = MB(); bx = []; h = rise / n; L = n * run; an = math.atan2(rise, L)
    for i in range(n): y0, y1, z = i * run, (i + 1) * run, (i + 1) * h; quad(b, [(-w / 2, y0 - .02, z), (w / 2, y0 - .02, z), (w / 2, y1, z), (-w / 2, y1, z)], mat, M, cell=.7); quad(b, [(-w / 2, y0 - .02, z - h), (w / 2, y0 - .02, z - h), (w / 2, y0 - .02, z), (-w / 2, y0 - .02, z)], mat, M, cell=.7); bx.append(mbox(M, (0, (y0 + y1) / 2, z - .07), (w / 2, run / 2 + .01, .07)))
    t = .16 / math.cos(an); low = lambda y: max(0, y / L * rise - t)
    for sx in (-1, 1):
        v = [(sx * w / 2, 0, 0)]
        for i in range(n): v += [(sx * w / 2, i * run - .02, i * h), (sx * w / 2, i * run - .02, (i + 1) * h)]
        v += [(sx * w / 2, L, rise), (sx * w / 2, L, low(L)), (sx * w / 2, L * t / rise, 0)]
        for i in range(n): y0, y1 = i * run - .02, (i + 1) * run; q = [(sx * w / 2, y0, low(max(0, y0))), (sx * w / 2, y1, low(y1)), (sx * w / 2, y1, (i + 1) * h), (sx * w / 2, y0, (i + 1) * h)]; b.add(q, [(0, 1, 2, 3) if sx > 0 else (3, 2, 1, 0)], [[(p[1], p[2]) for p in (q if sx > 0 else q[::-1])]], under, False, M)
    y0 = L * t / rise; quad(b, [(-w / 2, L, low(L)), (w / 2, L, low(L)), (w / 2, y0, 0), (-w / 2, y0, 0)], under, M, cell=.8); quad(b, [(w / 2, L, low(L)), (-w / 2, L, low(L)), (-w / 2, L, rise), (w / 2, L, rise)], under, M, cell=9)
    for sx in ((-1, 1) if rail_ == 2 else (rail_,) if rail_ else ()):
        x = sx * (w / 2 - .05); strut(b, (x, .1, h + .92), (x, L - .05, rise + .9), .06, .045, 'darkwood', M); [b.tube([(x, (i + .5) * run, (i + 1) * h), (x, (i + .5) * run, (i + 1) * h + .93 - h * .35)], .009 if i % 6 else .02, 'iron', 5, caps=False, M=M) for i in range(n)]; bx.append([*mbox(M @ T(x, L / 2, rise / 2 + .5) @ T(rx=math.degrees(an)), (0, 0, 0), (.03, L / 2 / math.cos(an) - .1, .42))])
    s.put(b, id, 'panel', 'stone', bx, hp=420)
def bulb(s, x, y, z, id='lamp', shade='enamel'):
    """Electric lamp on a cord from the ceiling, with a wide enamel or glass shade."""
    v, f = [], []
    for r in s.recs:
        if r['state'] == 'hurt' or r['kind'] in ('rubble', 'glass', 'door'): continue
        n = len(v); v += [V(p) for p in r['co']]; f += [tuple(int(q) + n for q in t) for t in r['tri']]
    top = BVHTree.FromPolygons(v, f, all_triangles=True).ray_cast(s.G @ V((x, y, z + .2)), V((0, 0, 1)))[0]; assert top, f'{s.name}: nothing above {id}'; hang = top.z - (s.G @ V((x, y, z))).z; assert hang < 3.6, f'{s.name} {id}: cord {hang:.1f} m'; b = MB(); C = T(x, y, z); b.lathe([(0, hang - .05), (.05, hang - .045), (.055, hang + .01)], 'brass', 10, M=C); b.tube([(x, y, z + hang), (x, y, z + .17)], .006, 'iron', 5, caps=False); b.lathe([(.2, .02), (.17, .07), (.06, .13), (.035, .19), (0, .2)], shade, 16, M=C); b.lathe([(.055, .125), (.165, .062), (.193, .02), (.2, .02)], 'tinwhite', 16, M=C); b.lathe([(0, -.05), (.035, -.035), (.045, 0), (.035, .045), (.022, .09), (0, .1)], 'flame', 10, M=C); s.put(b, id, 'window', 'steel', [box(x, y, z + .1, .1, .1, .2)], inner=True, ghost=True, hp=8); s.mark('lamp', x, y, z + .02)
# ------------------------------------------------------------------ things in rooms
def counter(s, id, M, L, h=1.05, d=.6, mat='darkwood', top='marble', panels=True, hp=90):
    b = MB(); ybox(b, -L / 2, L / 2, -d / 2 + .04, d / 2 - .04, .08, h - .04, mat, M); ybox(b, -L / 2 + .04, L / 2 - .04, -d / 2 + .08, d / 2 - .08, 0, .08, 'dark', M); ybox(b, -L / 2 - .04, L / 2 + .04, -d / 2 - .02, d / 2 + .02, h - .045, h, top, M, ch=.01)
    if panels: n = max(1, round(L / .7)); [b.box((-L / 2 + L * (i + .5) / n, -d / 2 + .035, h * .5), (L / n - .14, .03, h - .34), mat, ch=.012, grain=2, M=M) for i in range(n)]
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, h / 2), (L / 2, d / 2, h / 2))], inner=True, hp=hp)
def shelves(s, id, M, L, h=2.2, d=.34, rows=5, pic='purkit', mat='darkwood', kh=.72, base=.0, hp=40, ppm=300):
    """Wall shelves full of goods drawn on the sign sheet."""
    b = MB(); n = max(1, round(L / 1.1)); ybox(b, -L / 2, L / 2, d / 2 - .03, d / 2, 0, h, mat, M); [ybox(b, -L / 2 + L * i / n - .02, -L / 2 + L * i / n + .02, -d / 2, d / 2 - .02, 0, h, mat, M) for i in range(n + 1)]; z0 = base or .08; R_ = S3[pic]
    if base: ybox(b, -L / 2, L / 2, -d / 2 - .06, d / 2, 0, base, mat, M); [ybox(b, -L / 2 + L * (i + .5) / n - .2 / 1, -L / 2 + L * (i + .5) / n + .2, -d / 2 - .075, -d / 2 - .05, .12, base - .12, mat, M, ch=.008) for i in range(n)]
    for r in range(rows + 1): z = z0 + (h - z0 - .03) * r / rows; ybox(b, -L / 2, L / 2, -d / 2, d / 2 - .02, z - .014, z + .014, mat, M)
    ybox(b, -L / 2 - .04, L / 2 + .04, -d / 2 - .04, d / 2, h, h + .07, mat, M, ch=.012); rh = (h - z0 - .03) / rows
    for r in range(rows):
        for i in range(n): w = L / n - .06; full = R_[2] - R_[0]; k = min(full, w * ppm); u = (r * 97 + i * 151 + int(M[0][3] * 40)) % max(1, int(full - k + 1)); sign(b, (R_[0] + u, R_[1], R_[0] + u + k, R_[3]), (-L / 2 + L * (i + .5) / n, -d / 2 + .1, z0 + rh * r + .016 + rh * kh / 2), w, rh * kh, M, 'signs3')
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, h / 2), (L / 2, d / 2, h / 2))], inner=True, hp=hp)
def tilestove(s, id, x, y, z, h, rz=0, w=.95, d=.66, mat='kaakeli', to=None):
    """Tall tiled stove with brass doors, as in every better flat."""
    b = MB(); M = T(x, y, z, rz=rz); ybox(b, -w / 2 - .05, w / 2 + .05, -d / 2 - .05, d / 2, 0, .22, mat, M, ch=.02); ybox(b, -w / 2, w / 2, -d / 2, d / 2, .22, h - .28, mat, M, ch=.02); ybox(b, -w / 2 - .06, w / 2 + .06, -d / 2 - .06, d / 2, h - .3, h - .12, mat, M, ch=.03); ybox(b, -w / 2 + .05, w / 2 - .05, -d / 2 + .05, d / 2, h - .12, h - .0, mat, M, ch=.02); ybox(b, -w / 2 - .02, w / 2 + .02, -d / 2 - .02, d / 2, 1.12, 1.2, mat, M, ch=.015)
    for sg in (-1, 1): b.box((sg * .13, -d / 2 - .012, .68), (.235, .03, .42), 'brass', ch=.01, M=M); b.sphere((sg * .035, -d / 2 - .04, .68), .018, 'brass', 8, 6, M=M)
    b.box((0, -d / 2 - .012, .36), (.3, .025, .1), 'iron', ch=.006, M=M); s.put(b, id, 'chimney', 'brick', [mbox(M, (0, 0, h / 2), (w / 2, d / 2, h / 2))], hp=420)
def cafetable(s, id, x, y, z, r=.36, top='marble', cups=True):
    b = MB(); M = T(x, y, z); b.lathe([(0, .7), (r, .7), (r, .73), (0, .73)], top, 18, smooth=False, M=M); b.lathe([(.2, 0), (.2, .02), (.05, .06), (.03, .1), (.03, .7)], 'iron', 10, M=M); [b.tube([(0, 0, .09), (math.cos(a) * .24, math.sin(a) * .24, .015)], .018, 'iron', 5, M=M) for a in (.4, 2.5, 4.6)]
    if cups: b.lathe([(0, .73), (.03, .73), (.042, .795), (.038, .795), (.028, .74), (0, .738)], 'enamel', 10, M=M @ T(.12, .08)); b.lathe([(0, .73), (.06, .735), (.075, .745), (0, .74)], 'enamel', 12, M=M @ T(.12, .08))
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .36), (r * .75, r * .75, .36))], inner=True, hp=18)
def painting(b, M, x, z, w, h, pic=None): b.box((x, -.02, z), (w + .09, .035, h + .09), 'brass', ch=.012, M=M); sign3(b, pic or 'p2', (x, -.042, z), w, h, M)
def papersheap(b, x, y, z, seed, M=None, n=9, r=.7):
    """Papers lying about on the floor."""
    q = random.Random(seed)
    for k in range(n): a = q.uniform(0, 6.28); X, Y, w, t = x + math.cos(a) * q.uniform(0, r), y + math.sin(a) * q.uniform(0, r), q.uniform(.1, .15), q.uniform(0, 6.28); c, s_ = math.cos(t), math.sin(t); P = [(X + p * c - o * s_, Y + p * s_ + o * c, z + .006 + k * .0012 + (.012 if (p > 0) == (o > 0) else 0)) for p, o in ((-w, -w * 1.4), (w, -w * 1.4), (w, w * 1.4), (-w, w * 1.4))]; b.add(P, [(0, 1, 2, 3)], [[(.6 + p * .1, .3 + o * .2) for p, o in ((0, 0), (1, 0), (1, 1), (0, 1))]], 'linen' if k % 3 else 'signs3', False, M)
def flag_awning(s, id, M, x, w, z, d=1.0, drop=.55, mats=('cloth', 'linen')):
    """Striped cloth awning over a shop window."""
    b = MB(); n = max(4, round(w / .3))
    for i in range(n):
        a, e = x - w / 2 + w * i / n, x - w / 2 + w * (i + 1) / n; m = mats[i % 2]; P = [(a, 0, z), (e, 0, z), (e, -d, z - drop), (a, -d, z - drop)]; b.add(P, [(3, 2, 1, 0)], [[(p[0], p[1]) for p in P[::-1]]], m, False, M); b.add([(p[0], p[1], p[2] - .012) for p in P], [(0, 1, 2, 3)], [[(p[0], p[1]) for p in P]], m, False, M); Q = [(a, -d, z - drop), (e, -d, z - drop), (e, -d, z - drop - .14), ((a + e) / 2, -d, z - drop - .2), (a, -d, z - drop - .14)]
        b.add(Q, [(4, 3, 2, 1, 0)], [[(p[0], p[2]) for p in Q[::-1]]], m, False, M); b.add([(p[0], p[1] + .01, p[2]) for p in Q], [(0, 1, 2, 3, 4)], [[(p[0], p[2]) for p in Q]], m, False, M)
    for sg in (-1, 1): b.tube([(x + sg * w / 2, 0, z - drop), (x + sg * w / 2, -d, z - drop)], .012, 'iron', 5, M=M)
    b.tube([(x - w / 2, -d, z - drop), (x + w / 2, -d, z - drop)], .014, 'iron', 6, M=M); s.put(b, id, 'window', 'canvas', [mbox(M, (x, -d / 2, z - drop / 2), (w / 2, d / 2, drop / 2))], ghost=True, hp=9)
def rubbles(s, cells, z=.1, mats=('ochrel', 'planks', 'wood'), n=12, h=.6):
    for i, (x, y, w, d) in enumerate(cells): rubble(s, f'rub{i}', x, y, w, d, h, mats, z, n, i * 7 + 3)
# ------------------------------------------------------------------ houses one cannot enter
ROOMNO = [0]
def mock(s, id, M, L, z0, z1, wins, out, secs=1, rev=None, frame='white', style='band', orn='whitel', sill='trimstone', core='brick', seed=0, hp=170, kind='1', scar=True, depth=.5, mat='thick'):
    """Outside of a thick wall: windows sit deep in it, and behind the glass is one flat face that looks like a room (surface 'rooms'). M: y = 0 is the outer face, outside is -y.
    wins: (centre, width, bottom, top[, options]); options: board, dark (nothing behind it), shut (closed shutters), style, frame."""
    ws = sorted([(w + ({},))[:5] for w in wins], key=lambda w: w[0]); rev = rev or out; xs = [0.]; q = random.Random(seed * 13 + 5)
    if ws and secs > 1:
        cs = sorted({round(w[0], 2) for w in ws}); per = max(1, math.ceil(len(cs) / secs)); xs += [(cs[i - 1] + cs[i]) / 2 for i in range(per, len(cs), per)]
    elif secs > 1: xs += [L * i / secs for i in range(1, secs)]
    xs.append(L); Y, back = .17, .3
    for i in range(len(xs) - 1):
        x0, x1 = xs[i], xs[i + 1]; mine = [w for w in ws if x0 < w[0] < x1]; holes = [(w[0] - w[1] / 2, w[0] + w[1] / 2, w[2], w[3]) for w in mine]; ok, hurt, bo = MB(), MB(), MB(); bx = []; cells = []
        for a, e, za, ze, ta, te in cutrect(x0, x1, z0, lambda x: z1, holes): quad(ok, [(a, 0, za), (e, 0, ze), (e, 0, te), (a, 0, ta)], out, M, cell=1.5)
        if holes:  # collision: bands above and below, piers between, one back wall
            lo, hi = min(h[2] for h in holes), max(h[3] for h in holes); bx += [mbox(M, ((x0 + x1) / 2, depth / 2, (z0 + lo) / 2), ((x1 - x0) / 2, depth / 2, (lo - z0) / 2)), mbox(M, ((x0 + x1) / 2, depth / 2, (hi + z1) / 2), ((x1 - x0) / 2, depth / 2, (z1 - hi) / 2)), mbox(M, ((x0 + x1) / 2, (back + depth) / 2, (lo + hi) / 2), ((x1 - x0) / 2, (depth - back) / 2, (hi - lo) / 2))]; c = x0
            for a, e, *_ in sorted(set((h[0], h[1]) for h in holes)) + [(x1, x1)]:
                if a - c > .03: bx.append(mbox(M, ((c + a) / 2, depth / 2, (lo + hi) / 2), ((a - c) / 2, depth / 2, (hi - lo) / 2)))
                c = max(c, e)
        else: bx.append(mbox(M, ((x0 + x1) / 2, depth / 2, (z0 + z1) / 2), ((x1 - x0) / 2, depth / 2, (z1 - z0) / 2)))
        if scar:
            cw, ch = .25, .16; X = x0 + (x1 - x0) * q.uniform(.3, .7); Zc = z0 + (z1 - z0) * q.uniform(.35, .6); rx, rz = min(1.5, (x1 - x0) * .42), min(1.2, (z1 - z0) * .42); wob = [q.uniform(.6, 1.2) for _ in range(9)]; nz_ = round((z1 - z0) / ch); keep = sorted({x0, x1, *[h[k] for h in holes for k in (0, 1)]})
            for j in range(nz_):  # rows of bricks; where the plaster is off, the row shows brick
                za, ze = z0 + (z1 - z0) * j / nz_, z0 + (z1 - z0) * (j + 1) / nz_; zm = (za + ze) / 2; a_ = (zm - Zc) / rz; half = rx * math.sqrt(max(0, 1 - a_ * a_)) * wob[int((a_ + 1) * 4) % 9]; l, h_ = [round((X + sg * half * q.uniform(.8, 1.12)) / cw) * cw for sg in (-1, 1)]; row = [(x0, max(x0, min(x1, l)), out), (max(x0, min(x1, l)), max(x0, min(x1, h_)), core), (max(x0, min(x1, h_)), x1, out)]
                for a, e, m in row:
                    for h in [*sorted((h for h in holes if h[2] - .001 < zm < h[3] + .001), key=lambda h: h[0]), (x1 + 9, x1 + 9)]:
                        t = min(e, h[0])
                        if t - a > .01: hurt.add([(a, 0, za), (t, 0, za), (t, 0, ze), (a, 0, ze)], [(0, 1, 2, 3)], [[(a, za), (t, za), (t, ze), (a, ze)]], m, False, M)
                        a = max(a, h[1])
                        if a >= e: break
        for x, w, a, e, o in mine:
            W = w / 2; st = o.get('style', style); fr = o.get('frame', frame); surround(bo, M @ T(0, 0), x, w, a, e, 0, st, o.get('orn', orn))
            for sg in (-1, 1): c = [(x + sg * W, 0, a), (x + sg * W, back, a), (x + sg * W, back, e), (x + sg * W, 0, e)]; quad(bo, c[::-1] if sg > 0 else c, rev, M, cell=9)
            quad(bo, [(x - W, back, e), (x + W, back, e), (x + W, 0, e), (x - W, 0, e)], rev, M, cell=9)
            if sill: bo.box((x, .02, a + .005), (w + .14, .32, .055), sill, (5, 0, 0), M=M)
            if o.get('shut'):  # shutters of thick boards
                for sg in (-1, 1): bo.box((x + sg * w / 4, .06, (a + e) / 2), (w / 2 - .015, .05, e - a - .02), o['shut'], grain=2, M=M); [bo.box((x + sg * w / 4, .025, a + (e - a) * k), (w / 2 - .08, .03, .1), o['shut'], M=M) for k in (.16, .84)]
                quad(bo, [(x - W, .1, a), (x + W, .1, a), (x + W, .1, e), (x - W, .1, e)], 'dark', M, cell=9)  # no daylight through the crack
                continue
            if o.get('board'):  # bricked up behind the boards: whoever blows them off sees at once that this is no way in
                quad(bo, [(x - W, back, a), (x + W, back, a), (x + W, back, e), (x - W, back, e)], core, M, cell=9); bb = MB(); z = a + .02; look = random.Random(seed * 37 + i * 11 + round(x * 10)).random()
                if look > .72:  # closed shutters: two leaves of boards in a frame
                    paint = random.Random(seed + round(x * 7)).choice(['greentrim', 'brown', 'tealv', 'greyv'])
                    for sg in (-1, 1): c_ = x + sg * W / 2; bb.box((c_, .07, (a + e) / 2), (W - .02, .035, e - a - .03), paint, grain=2, M=M); [bb.box((c_, .04, a + (e - a) * k), (W - .1, .03, .09), paint, M=M) for k in (.1, .5, .9)]; bb.box((c_ + sg * (W / 2 - .06), .03, (a + e) / 2), (.03, .02, e - a - .1), 'iron', M=M)
                    bb.box((x, .015, a + (e - a) * .5), (w * .86, .02, .05), 'iron', M=M); z = e
                elif look > .48:  # sheets of board nailed up in haste, with a plank across
                    k = a + (e - a) * q.uniform(.45, .62); [bb.box((x + q.uniform(-.04, .04), -.045, (u + v) / 2), (w + q.uniform(.12, .22), .02, v - u - .015), m_, (0, q.uniform(-1.2, 1.2), 0), grain=2, M=M) for u, v, m_ in ((a - .02, k, 'oldcut'), (k, e + .04, 'greyv'))]; bb.box((x, -.075, (a + e) / 2), (math.hypot(w, e - a) * .92, .03, .15), 'planks', (0, math.degrees(math.atan2(e - a, w)) * q.choice([-1, 1]), 0), grain=0, M=M); z = e
                while z < e - .1: hh = q.uniform(.16, .22); bb.box((x + q.uniform(-.03, .03), -.05, z + hh / 2), (w + q.uniform(.16, .36), .03, hh), q.choice(['planks', 'wood', 'planks']), (0, q.uniform(-1.8, 1.8), 0), grain=0, M=M); z += hh + (q.uniform(0, .025) if q.random() < .8 else q.uniform(.05, .14))
                s.put(bb, f'{id}{i}b{round(x * 10)}', 'window', 'wood', [mbox(M, (x, -.02, (a + e) / 2), (W + .08, .06, (e - a) / 2))], hp=10); continue
            m = 'dark' if o.get('dark') else 'rooms'; ROOMNO[0] += 1; k = ROOMNO[0]; u, v = k % 29 - 14, (k * 7) % 23 - 11; g = .004; lit = o.get('lit')  # lit: number of a picture on 'shpane', a room with the lamp on
            if lit is not None: i4, j4 = lit % 4, lit // 4 % 4; quad(bo, [(x - W, back, a), (x + W, back, a), (x + W, back, e), (x - W, back, e)], 'shpane', M, [(i4 / 4 + g, 1 - (j4 + 1) / 4 + g), ((i4 + 1) / 4 - g, 1 - (j4 + 1) / 4 + g), ((i4 + 1) / 4 - g, 1 - j4 / 4 - g), (i4 / 4 + g, 1 - j4 / 4 - g)], 9)
            else: quad(bo, [(x - W, back, a), (x + W, back, a), (x + W, back, e), (x - W, back, e)], m, M, [(u + g, v + g), (u + 1 - g, v + g), (u + 1 - g, v + 1 - g), (u + g, v + 1 - g)] if m == 'rooms' else None, 9)
            t = .06
            for sg in (-1, 1): ybox(bo, x + sg * W, x + sg * (W - t), Y - .03, Y + .03, a, e, fr, M)
            for z in (a + .045, e - t / 2): ybox(bo, x - W, x + W, Y - .029, Y + .03, z - t / 2, z + t / 2, fr, M)
            if o.get('panes'): [ybox(bo, x - W, x + W, Y - .025, Y + .025, a + (e - a) * j / o['panes'][1] - .016, a + (e - a) * j / o['panes'][1] + .016, fr, M) for j in range(1, o['panes'][1])]; [ybox(bo, x - W + w * j / o['panes'][0] - .016, x - W + w * j / o['panes'][0] + .016, Y - .025, Y + .025, a, e, fr, M) for j in range(1, o['panes'][0])]
            else: zt = a + (e - a) * .69; ybox(bo, x - W, x + W, Y - .04, Y + .03, zt - .032, zt + .032, fr, M); ybox(bo, x - .032, x + .032, Y - .034, Y + .03, a, zt, fr, M)
            if not o.get('open') and lit is None: cells.append((x - W + t, x + W - t, a + .08, e - t))
        s.put(ok, f'{id}{i}', 'wall', mat, bx, 'ok' if scar else 'both', hp=hp); scar and s.put(hurt, f'{id}{i}', 'wall', mat, bx, 'hurt', hp=hp); s.put(bo, f'{id}{i}', 'wall', mat, bx, 'both', hp=hp)
        if cells: glasspanes(s, f'{id}g{i}', M, Y, cells)
def fixedroof(s, id, W, D, z, pitch, ov=.35, cover='tinred', eave='trimstone', hip=True, x=0, y=0, hatch=()):
    """Whole roof as one thing that never breaks, for houses one cannot enter. Closed below, with a gutter."""
    b = MB(); t = math.tan(rad(pitch)); X, Y = W / 2 + ov, D / 2 + ov; zr = z + (D / 2 + ov) * t; e = min(Y, X - .3) if hip else 0; C = T(x, y); co = math.cos(rad(pitch)); quad(b, [(-X, Y, z - .02), (X, Y, z - .02), (X, -Y, z - .02), (-X, -Y, z - .02)], eave, C, cell=9); L = Y / co
    for sg in (-1, 1):
        A = [(-X, 0), (X, 0), (X - e, L), (e - X, L)]; M = C @ T(rz=0 if sg < 0 else 180); P = [(px, -Y + q * co, z + .05 + q * math.sin(rad(pitch))) for px, q in A]; b.add(P, [(0, 1, 2, 3)], [A], cover, False, M); quad(b, [(-X, -Y, z - .02), (X, -Y, z - .02), (X, -Y, z + .05), (-X, -Y, z + .05)], eave, M, cell=9); b.tube([(-X, -Y - .05, z + .03), (X, -Y - .05, z + .03)], .07, cover, 6, M=M)
        if hip: l = math.hypot(e, zr - z); P = [(X, -Y, z + .05), (X, Y, z + .05), (X - e, 0, zr + .05)]; b.add(P, [(0, 1, 2)], [[(-Y, 0), (Y, 0), (0, l)]], cover, False, M); quad(b, [(X, -Y, z - .02), (X, Y, z - .02), (X, Y, z + .05), (X, -Y, z + .05)], eave, M, cell=9); [strut(b, (X, sy * Y, z + .06), (X - e, 0, zr + .06), .12, .07, cover, M) for sy in (-1, 1)]
        else: P = [(X, -Y, z + .05), (X, Y, z + .05), (X, 0, zr + .05)]; b.add(P, [(0, 1, 2)], [[(-Y, 0), (Y, 0), (0, zr - z)]], eave, False, M)
    strut(b, (e - X, 0, zr + .07), (X - e, 0, zr + .07), .16, .08, cover, C); bx = []
    for sg in (-1, 1): M = C @ T(rz=0 if sg < 0 else 180) @ Matrix.Translation((0, -Y, z)) @ Matrix.Rotation(rad(pitch), 4, 'X'); bx.append(mbox(M, (0, L / 2, 0), (X - e * .5, L / 2, .05)))
    if hip: h2 = math.hypot(e, zr - z); an = math.atan2(zr - z, e); bx += [mbox(C @ T(rz=0 if sg > 0 else 180) @ Matrix.Translation((X, 0, z)) @ Matrix.Rotation(an, 4, 'Y'), (-h2 * .3, 0, 0), (h2 * .3, Y * .62, .05)) for sg in (-1, 1)]
    for hx, sg, k in hatch: hz = z + k * (Y / co) * math.sin(rad(pitch)) + .05; hy = sg * (Y - k * L * co); M = C @ T(hx, hy, hz) @ T(rx=pitch * -sg); b.box((0, 0, .08), (.8, .6, .16), cover, M=M); quad(b, [(-.32, -.22, .165), (.32, -.22, .165), (.32, .22, .165), (-.32, .22, .165)], 'dark', M, cell=9)
    s.put(b, id, 'fixed', 'concrete', bx); return zr
def stacks(s, id, L, mat='brick', pots=2):
    """Chimneys that never fall: (x, y, bottom, top, width, depth)."""
    b = MB(); bx = []
    for x, y, z0, z1, w, d in L: ybox(b, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z0, z1, mat); ybox(b, x - w / 2 - .06, x + w / 2 + .06, y - d / 2 - .06, y + d / 2 + .06, z1 - .26, z1 - .14, mat); ybox(b, x - w / 2 - .09, x + w / 2 + .09, y - d / 2 - .09, y + d / 2 + .09, z1, z1 + .07, 'trimstone'); [b.lathe([(.11, 0), (.1, .32), (.13, .36), (.13, .4), (.09, .4), (.08, .05)], 'quarry', 10, M=T(x - w / 2 + w * (k + .5) / pots, y, z1 + .06)) for k in range(pots)]; bx.append(box(x, y, (z0 + z1) / 2, w / 2, d / 2, (z1 - z0) / 2))
    s.put(b, id, 'fixed', 'brick', bx)
def oriel(s, id, c, r, degs, floors, out, win=(.74, .85, 2.7), mat='brick', hp=230, orn='trimstone', frame='white', style='none', base=1.3, skip=()):
    """Round bay hanging on a corner or a wall: flat sides between the angles (counter-clockwise), one window in each, painted rooms behind. floors: heights of the storeys."""
    P = [(c[0] + r * math.cos(rad(a)), c[1] + r * math.sin(rad(a))) for a in degs]
    for k, (z0, z1) in enumerate(zip(floors, floors[1:])):
        for i, (p, q) in enumerate(zip(P, P[1:])):
            L = math.dist(p, q); mock(s, f'{id}{k}{i}', along((*p, 0), (*q, 0)), L, z0, z1, [] if i in skip or not win else [(L / 2, win[0], z0 + win[1], z0 + win[2], {})], out, style=style, orn=orn, depth=.36, mat=mat, hp=hp, scar=False, seed=k * 9 + i, frame=frame)
        b = MB(); [b.loft([[(c[0] + (r + o) * math.cos(rad(a)), c[1] + (r + o) * math.sin(rad(a)), z) for a in degs] for o, z in pr], orn, False, False, closed=False) for pr in [[(0, z0 - .02), (.1, z0 + .02), (.1, z0 + .16), (0, z0 + .2)]]]; s.put(b, f'{id}b{k}', 'window', 'brick', [box(c[0], c[1], z0 + .1, r, r, .1)], ghost=True, hp=200)
    if base: b = MB(); z = floors[0]; b.loft([[(c[0] + q * math.cos(rad(a)), c[1] + q * math.sin(rad(a)), z - base + h) for a in degs] for q, h in ((.05, 0), (.3, .05), (.42, .2), (r * .5, base * .45), (r * .8, base * .72), (r * .96, base * .86), (r + .02, base))], out, False, False, closed=False); s.put(b, id + 'base', 'beam', 'brick', [box(c[0], c[1], z - .2, r * .8, r * .8, .2)], hp=300)
def spire(s, id, c, prof, mat='tingreen', seg=8, turn=0, hp=200, ball=True):
    """Pointed roof over a tower: prof = (radius, height)."""
    b = MB(); b.loft([[(c[0] + q * math.cos(rad(turn + k * 360 / seg)), c[1] + q * math.sin(rad(turn + k * 360 / seg)), z) for k in range(seg)] for q, z in prof], mat, False, False); q, z = prof[0]; b.add([(c[0] + q * math.cos(rad(turn + k * 360 / seg)), c[1] + q * math.sin(rad(turn + k * 360 / seg)), z) for k in range(seg)], [tuple(range(seg))[::-1]], [[(math.cos(k), math.sin(k)) for k in range(seg)][::-1]], 'planks', False); zt = prof[-1][1]
    if ball: b.tube([(*c, zt - .1), (*c, zt + .9)], .03, 'iron', 6); b.sphere((*c, zt + .25), .13, 'brass', 10, 8)
    h = zt - prof[0][1]; s.put(b, id, 'roof', 'wood', [box(*c, prof[0][1] + h * .15, q * .7, q * .7, h * .15), box(*c, prof[0][1] + h * .5, q * .4, q * .4, h * .22)], hp=hp)
def stack(s, id, x, y, z0, z1, w=.9, d=.55, mat='brick', pots=2):
    b = MB(); ybox(b, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z0, z1, mat); ybox(b, x - w / 2 - .06, x + w / 2 + .06, y - d / 2 - .06, y + d / 2 + .06, z1 - .26, z1 - .14, mat); ybox(b, x - w / 2 - .09, x + w / 2 + .09, y - d / 2 - .09, y + d / 2 + .09, z1, z1 + .07, 'trimstone'); [b.lathe([(.11, 0), (.1, .32), (.13, .36), (.13, .4), (.09, .4), (.08, .05)], 'quarry', 10, M=T(x - w / 2 + w * (k + .5) / pots, y, z1 + .06)) for k in range(pots)]; s.put(b, id, 'chimney', 'brick', [box(x, y, (z0 + z1) / 2, w / 2, d / 2, (z1 - z0) / 2)], hp=260)
def showgable(s, id, x, y, z, prof, th, out, orn, roof='tinred', pitch=30, back=0, eye=True):
    """Curved show gable standing on the front wall: prof = right half of its outline (x, height) from the bottom up. A small roof runs back from it into the big one."""
    P = [(-a, h) for a, h in prof] + [(a, h) for a, h in prof[::-1]]; P = [p for i, p in enumerate(P) if i == 0 or math.dist(p, P[i - 1]) > .01]; n = len(P); b = MB(); V0 = [(x + a, y, z + h) for a, h in P]; V1 = [(x + a, y + th, z + h) for a, h in P]; 
    for p, q in zip(P, P[1:]):  # in upright strips, so the light on it is even
        if q[0] - p[0] < .01: continue
        A, E = x + p[0], x + q[0]; quad(b, [(A, y, z), (E, y, z), (E, y, z + q[1]), (A, y, z + p[1])], out, None, cell=.6); quad(b, [(E, y + th, z), (A, y + th, z), (A, y + th, z + p[1]), (E, y + th, z + q[1])], out, None, cell=1.2)
   
    for i in range(1, n):
        p, q = P[i - 1], P[i]
        if p[1] == q[1] == 0: continue
        L = math.dist(p, q); an = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])); b.box((x + (p[0] + q[0]) / 2, y + th / 2, z + (p[1] + q[1]) / 2 + .02), (L + .05, th + .14, .09), orn, (0, -an, 0))
    if eye: zc = z + prof[-1][1] * .55; M = T(x, y, zc, rx=90); b.lathe([(.3, 0), (.32, .06), (.46, .07), (.48, 0)], orn, 20, M=M); b.lathe([(0, .012), (.31, .012)], 'dark', 20, M=M, smooth=False); [ybox(b, x - .02 if k else x - .3, x + .02 if k else x + .3, y - .04, y, zc - .3 if k else zc - .02, zc + .3 if k else zc + .02, 'white') for k in (0, 1)]
    W = max(a for a, h in prof); H = prof[-1][1]; s.put(b, id, 'wall', 'brick', [box(x, y + th / 2, z + H * .25, W, th / 2, H * .25), box(x, y + th / 2, z + H * .7, W * .55, th / 2, H * .22)], hp=260)
    r = MB(); t = math.tan(rad(pitch)); w, e, h = W * .84, H * .26, H * .8; y0 = y + th - .02
    for sg in (-1, 1): q = [(x + sg * w, y0, z + e), (x, y0, z + h), (x, y + h / t, z + h), (x + sg * w, y + e / t, z + e)]; l = math.hypot(w, h - e); r.add(q, [(0, 1, 2, 3) if sg < 0 else (3, 2, 1, 0)], [[(0, 0), (0, l), (h / t, l), (e / t, 0)] if sg < 0 else [(e / t, 0), (h / t, l), (0, l), (0, 0)]], roof, False)
    s.put(r, id + 'r', 'roof', 'wood', [box(x, y0 + 1, z + H * .5, w * .5, .9, .1)], hp=70)
def town(name): s = Set(name); s.sky = .66; return s
def dormer(s, id, x, y, z, w=1.3, h=1.35, pitch=40, cover='tinred', wall_='whitel', side=-1, roofpitch=35):
    """Window house on a roof slope (side -1 = south). x, y, z = middle of the foot of its front wall."""
    M = T(x, y, z, rz=0 if side < 0 else 180); b = MB(); d = (h + .5) / math.tan(rad(pitch)); W = w / 2; quad(b, [(-W, 0, 0), (W, 0, 0), (W, 0, h), (-W, 0, h)], wall_, M, cell=9); ybox(b, -W * .62, W * .62, -.03, .02, .22, h - .1, 'dark', M)
    for sg in (-1, 1): ybox(b, sg * W * .62, sg * W * .76, -.06, .02, .16, h - .04, 'white', M); q = [(sg * W, 0, 0), (sg * W, h / math.tan(rad(pitch)), h), (sg * W, 0, h)]; b.add(q, [(0, 1, 2) if sg > 0 else (2, 1, 0)], [[(p[1], p[2]) for p in (q if sg > 0 else q[::-1])]], wall_, False, M)
    ybox(b, -W * .7, W * .7, -.06, .02, h - .1, h - .02, 'white', M); ybox(b, -W * .7, W * .7, -.09, .02, .14, .22, 'white', M); ybox(b, -.025, .025, -.05, .02, .2, h - .1, 'white', M); ybox(b, -W * .62, W * .62, -.05, .02, h * .62, h * .62 + .045, 'white', M); r = W * math.tan(rad(roofpitch)) + .0; b.add([(-W, 0, h), (W, 0, h), (0, 0, h + r)], [(0, 1, 2)], [[(0, 0), (w, 0), (W, r)]], wall_, False, M)
    for sg in (-1, 1): o = W + .14; e = h - .14 * math.tan(rad(roofpitch)); q = [(sg * o, -.18, e + .04), (0, -.18, h + r + .04), (0, (h + r) / math.tan(rad(pitch)) + .1, h + r + .04), (sg * o, e / math.tan(rad(pitch)) + .1, e + .04)]; l = math.hypot(o, r); uv = [(0, 0), (0, l), (d, l), (d, 0)]; b.add(q, [(0, 1, 2, 3) if sg < 0 else (3, 2, 1, 0)], [uv if sg < 0 else uv[::-1]], cover, False, M); b.add([(p[0], p[1], p[2] - .07) for p in q], [(3, 2, 1, 0) if sg < 0 else (0, 1, 2, 3)], [uv], 'planks', False, M); strut(b, (sg * o, -.19, e), (0, -.19, h + r), .04, .1, 'white', M)
    s.put(b, id, 'roof', 'wood', [mbox(M, (0, .5, h * .5), (W, .5, h * .5))], hp=80)
def dogleg(s, id, M, w, rise, n, run=.27, land=1.2, gap=.12, mat='granite', turn=1, under='whitel'):
    """Two flights beside each other with a landing between them. M: x = middle of the stairwell, y = up the first flight. turn = 1: the first flight is on the left. Returns the depth."""
    m = n // 2; h = rise / n; x = turn * (w + gap) / 2; flight(s, id + 'a', M @ T(-x, 0, 0), w, m * h, m, run, turn, mat, under); L = m * run; b = MB(); W = w + gap / 2; z = m * h; quad(b, [(-W, L, z), (W, L, z), (W, L + land, z), (-W, L + land, z)], mat, M, cell=.8); quad(b, [(-W, L + land, z - .18), (W, L + land, z - .18), (W, L, z - .18), (-W, L, z - .18)], under, M, cell=.8); quad(b, [(-W, L, z - .18), (W, L, z - .18), (W, L, z), (-W, L, z)], under, M, cell=.8); s.put(b, id + 'l', 'beam', 'stone', [mbox(M, (0, L + land / 2, z - .09), (W, land / 2, .09))], hp=420); flight(s, id + 'b', M @ T(x, L, z) @ T(rz=180), w, rise - z, n - m, L / (n - m) if (n - m) * run > L + .3 else run, turn, mat, under); return L + land
def column(s, id, x, y, z0, z1, r=.24, mat='granite', cap_='trimstone', hp=500):
    b = MB(); ybox(b, x - r * 1.4, x + r * 1.4, y - r * 1.4, y + r * 1.4, z0, z0 + .12, cap_, ch=.01); b.lathe([(r * 1.25, z0 + .12), (r * 1.28, z0 + .2), (r * 1.02, z0 + .26), (r, z0 + .3), (r * .9, z1 - .42), (r * .95, z1 - .36), (r * 1.3, z1 - .16)], mat, 18, M=T(x, y)); ybox(b, x - r * 1.45, x + r * 1.45, y - r * 1.45, y + r * 1.45, z1 - .16, z1, cap_, ch=.01); s.put(b, id, 'wall', 'stone', [box(x, y, (z0 + z1) / 2, r, r, (z1 - z0) / 2)], hp=hp)
def ironpost(s, id, x, y, z0, z1, r=.075, mat='iron', hp=300, arms=''):
    b = MB(); b.lathe([(r * 2.2, z0), (r * 2.2, z0 + .05), (r * 1.4, z0 + .12), (r, z0 + .3), (r * .85, z1 - .3), (r * 1.7, z1 - .08), (r * 1.7, z1)], mat, 12, M=T(x, y))
    for d in arms: dx, dy = {'e': (1, 0), 'o': (-1, 0), 'n': (0, 1), 's': (0, -1)}[d]; strut(b, (x, y, z1 - .7), (x + dx * .6, y + dy * .6, z1 - .05), .05, .05, mat)
    s.put(b, id, 'wall', 'steel', [box(x, y, (z0 + z1) / 2, r, r, (z1 - z0) / 2)], hp=hp)
def seats(s, id, M, n, mat='cloth'):
    """Row of folding cinema seats, facing -y."""
    b = MB(); w = .54
    for i in range(n + 1): ybox(b, i * w - .03, i * w + .03, -.42, .12, .0, .62, 'darkwood', M)
    for i in range(n): b.box(((i + .5) * w, .06, .68), (w - .08, .09, .56), mat, (-12, 0, 0), ch=.02, M=M); up = (i * 7 + int(M[1][3] * 3)) % 3; b.box(((i + .5) * w, -.02 if up else -.2, .55 if up else .42), (w - .08, .4, .09), mat, (-78, 0, 0) if up else (4, 0, 0), M=M)
    s.put(b, id, 'panel', 'wood', [mbox(M, (n * w / 2, .02, .45), (n * w / 2, .16, .45))], inner=True, hp=22)
def press(s, id, x, y, z, rz=0):
    """Printing press: a big cylinder between two iron sides, feed board, delivery table and a flywheel."""
    M = T(x, y, z, rz=rz); b = MB()
    for sg in (-1, 1): b.prism([(-1.15, 0), (1.15, 0), (1.15, .5), (.75, .62), (.55, 1.25), (-.3, 1.3), (-.5, .95), (-1.15, .8)], .07, 'iron', M @ T(sg * .72, 0, 0, rz=90), ch=.01)
    cyl = lambda y, z, r, m, L=1.36: b.lathe([(0, -L / 2), (r, -L / 2), (r, L / 2), (0, L / 2)], m, 22, M=M @ T(0, y, z, ry=90)); cyl(.12, .82, .4, 'steel'); cyl(-.42, .62, .16, 'dark'); cyl(.62, .72, .13, 'dark'); cyl(.28, 1.3, .07, 'dark')
    ybox(b, -.68, .68, -1.75, -.3, .86, .9, 'wood', M); ybox(b, -.6, .6, -1.7, -1.0, .9, 1.02, 'linen', M); b.box((0, .75, 1.35), (1.3, 1.0, .03), 'wood', (-22, 0, 0), M=M); b.box((0, .85, 1.42), (1.0, .7, .05), 'linen', (-22, 0, 0), M=M); [ybox(b, sg * .6 - .03, sg * .6 + .03, -1.68, -1.62, 0, .86, 'iron', M) for sg in (-1, 1)]; ybox(b, -.68, .68, -.9, .9, .1, .22, 'iron', M)
    W = M @ T(.86, .1, .72, ry=90); b.tube([(math.cos(a) * .56, math.sin(a) * .56, 0) for a in np.linspace(0, 6.283, 25)], .035, 'iron', 6, M=W); [b.tube([(0, 0, 0), (math.cos(a) * .55, math.sin(a) * .55, 0)], .02, 'iron', 5, M=W) for a in np.linspace(0, 6.283, 7)[:-1]]; b.tube([(0, 0, -.2), (0, 0, .06)], .05, 'brass', 8, M=W)
    s.put(b, id, 'panel', 'steel', [mbox(M, (0, .1, .6), (.78, .95, .6)), mbox(M, (0, -1.25, .5), (.68, .45, .5))], inner=True, hp=500)
def typecase(s, id, x, y, z, rz=0, w=1.6):
    """Slanting type cases on a cabinet of flat drawers."""
    M = T(x, y, z, rz=rz); b = MB(); ybox(b, -w / 2, w / 2, -.28, .28, 0, .95, 'darkwood', M, ch=.01); [ybox(b, -w / 2 + .05 + c * w / 2, -.05 + c * w / 2, -.295, -.27, .08 + k * .12, .17 + k * .12, 'wood', M) for c in (0, 1) for k in range(7)]
    C = M @ T(0, 0, 1.16, rx=28); ybox(b, -w / 2, w / 2, -.34, .34, -.03, .02, 'wood', C); n = 9; [ybox(b, -w / 2 + i * w / n - .008, -w / 2 + i * w / n + .008, -.34, .34, .02, .06, 'wood', C) for i in range(n + 1)]; [ybox(b, -w / 2, w / 2, -.34 + j * .17 - .008, -.34 + j * .17 + .008, .02, .055, 'wood', C) for j in range(5)]; [ybox(b, -w / 2 + (i + .15) * w / n, -w / 2 + (i + .85) * w / n, -.32 + j * .17, -.2 + j * .17, .02, .035, 'steel', C) for i in range(n) for j in range(4) if (i * 5 + j * 3) % 4]; ybox(b, -w / 2, w / 2, .2, .28, .95, 1.3, 'darkwood', M)
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .62), (w / 2, .28, .62))], inner=True, hp=60)
def parapet(s, id, M, L, z, steps_, out, th=.42, cap_='trimstone', hp=230):
    """Wall standing up above the roof edge. steps_: (from, to, height)."""
    for i, (a, e, h) in enumerate(steps_):
        b = MB(); quad(b, [(a, 0, z), (e, 0, z), (e, 0, z + h), (a, 0, z + h)], out, M, cell=1.4); quad(b, [(e, th, z), (a, th, z), (a, th, z + h), (e, th, z + h)], out, M, cell=1.4); quad(b, [(a, th, z), (a, 0, z), (a, 0, z + h), (a, th, z + h)], out, M, cell=9); quad(b, [(e, 0, z), (e, th, z), (e, th, z + h), (e, 0, z + h)], out, M, cell=9); quad(b, [(a, th, z), (e, th, z), (e, 0, z), (a, 0, z)], 'brick', M, cell=9)
        ybox(b, a - .05, e + .05, -.07, th + .07, z + h, z + h + .1, cap_, M, ch=.012); s.put(b, f'{id}{i}', 'wall', 'brick', [mbox(M, ((a + e) / 2, th / 2, z + h / 2), ((e - a) / 2, th / 2, h / 2))], hp=hp)
def torn(s, id, M, L, z, height, out, inn, th=.5, secs=9, seed=0, step=.34, hp=230):
    """What is left of the top of a wall: broken off along the bricks, with the plaster gone a little further down. height(x) above z."""
    q = random.Random(seed); n = round(L / step); w = L / n; H = [max(0, round(height((k + .5) * w) / .16 + q.uniform(-.8, .8)) * .16) for k in range(n)]
    for i in range(secs):
        ks = [k for k in range(n) if int(k * secs / n) == i]; b = MB(); top = max(H[k] for k in ks)
        if top <= 0: continue
        for k in ks:
            h = H[k]; a, e = k * w, (k + 1) * w
            if h <= 0: continue
            for y, mat, back in ((0, out, False), (th, inn, True)):
                p = max(0, h - q.choice([.08, .16, .16, .32, .48])); f = lambda z0, z1: [(a, y, z + z0), (e, y, z + z0), (e, y, z + z1), (a, y, z + z1)]
                if p > .02: quad(b, f(0, p)[::-1] if back else f(0, p), mat, M, cell=1.2)
                quad(b, f(p, h)[::-1] if back else f(p, h), 'brick', M, cell=9)
            quad(b, [(a, 0, z + h), (e, 0, z + h), (e, th, z + h), (a, th, z + h)], 'brick', M, cell=9)
            for x, o, sg in ((a, k - 1, -1), (e, k + 1, 1)):
                lo = H[o] if o in ks else 0
                if h > lo: c = [(x, 0, z + lo), (x, th, z + lo), (x, th, z + h), (x, 0, z + h)]; quad(b, c if sg > 0 else c[::-1], 'brick', M, cell=9)
        # the body follows the broken edge: a new box wherever it jumps
        G = [[ks[0]]]
        for k in ks[1:]: g = G[-1]; G.append([k]) if abs(H[k] - sum(H[o] for o in g) / len(g)) > .42 else g.append(k)
        B = [(g, sum(H[o] for o in g) / len(g)) for g in G]; B = [(g, m) for g, m in B if m > .06] or [(ks, .08)]; s.put(b, f'{id}{i}', 'wall', 'brick', [mbox(M, ((g[0] + g[-1] + 1) / 2 * w, th / 2, z + m / 2), (len(g) / 2 * w, th / 2, m / 2)) for g, m in B], hp=hp)
def simpledeck(s, id, sh, z, m, nx, ny, **k): x0, x1, y0, y1 = -sh.W / 2 + sh.th, sh.W / 2 - sh.th, -sh.D / 2 + sh.th, sh.D / 2 - sh.th; g = 0 if k.get('kind') == 'fixed' else .1; deck(s, id, x0 - g, x1 + g, y0 - g, y1 + g, z, m, nx, ny, **k)
def clocks(s, id, W, D, z, r, on='seno', orn='trimstone'):
    """Clock faces on the walls of a tower."""
    for d, M in zip('seno', sides(W, D)):
        if d not in on: continue
        L = W if d in 'sn' else D; b = MB(); C = M @ T(L / 2, -.05, z); b.lathe([(r * 1.16, 0), (r * 1.16, .1), (r * 1.03, .14), (r * .98, .06)], orn, 28, M=C @ T(0, .06, 0, rx=90)); sign3(b, 'kello', (0, -.012, 0), r * 2, r * 2, C); s.put(b, id + d, 'window', 'brick', [mbox(C, (0, 0, 0), (r, .1, r))], ghost=True, hp=200)
def bell(b, x, y, z, r, mat='brass'):
    """z = where it hangs from."""
    h = r * 1.9; b.lathe([(0, 0), (r * .3, -.02), (r * .52, -h * .12), (r * .6, -h * .45), (r * .72, -h * .75), (r, -h * .97), (r * .98, -h), (r * .86, -h * .97), (r * .5, -h * .4), (0, -h * .2)], mat, 22, M=T(x, y, z)); b.tube([(x, y, z - h * .25), (x, y, z - h * .98)], .03, 'iron', 6); b.sphere((x, y, z - h * 1.0), .075, 'iron', 8, 6); b.tube([(x, y, z - .02), (x, y, z + .22)], .05, 'iron', 8)
def stall(s, id, x, y, z, rz=0, w=2.4, kind=0):
    """Market stall: a table with goods, four posts and a striped cloth roof."""
    M = T(x, y, z, rz=rz); b = MB(); ybox(b, -w / 2, w / 2, -.45, .45, .78, .84, 'planks', M); ybox(b, -w / 2, w / 2, -.44, -.4, .1, .8, ('tealv', 'sagev', 'palev')[kind % 3], M); [ybox(b, sx * (w / 2 - .05) - .035, sx * (w / 2 - .05) + .035, sy * .4 - .035, sy * .4 + .035, 0, 2.35, 'wood', M) for sx in (-1, 1) for sy in (-1, 1)]; ybox(b, -w / 2, w / 2, .1, .42, .3, .34, 'planks', M); s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .42), (w / 2, .45, .42))], inner=True, hp=60)
    q = random.Random(kind * 7 + int(x * 3)); b = MB()
    for i in range(3):
        cx = -w / 3 + i * w / 3; ybox(b, cx - .34, cx + .34, -.34, .3, .84, .98, 'wood', M); m = ('quarry', 'sagev', 'brass', 'enamel', 'rust')[(kind + i) % 5]; [b.sphere((cx - .24 + .16 * (k % 4), -.22 + .15 * (k // 4), 1.0 + q.uniform(0, .02)), q.uniform(.065, .08), m, 6, 4, M=M) for k in range(12) if k != i * 3 + 1]
    s.put(b, id + 'g', 'window', 'wood', [mbox(M, (0, 0, .95), (w / 2 - .1, .32, .1))], inner=True, ghost=True, hp=8); flag_awning(s, id + 'a', M @ T(0, .5, 0), 0, w + .1, 2.42, 1.15, .28, (('cloth', 'linen'), ('greentrim', 'linen'), ('bluetrim', 'linen'))[kind % 3])
class Poly:
    """Walls round an even polygon (round tower, eight-sided tower). Side k looks in the direction 360/n * (k + 1), 0 = east, 90 = back, 270 = front."""
    def __init__(o, s, n, R, th): a = 180 / n; o.s, o.n, o.R, o.th = s, n, R, th; o.P = [(R * math.cos(rad(a + 2 * a * k)), R * math.sin(rad(a + 2 * a * k))) for k in range(n + 1)]; o.L = math.dist(o.P[0], o.P[1]); o.out = [along((*o.P[k], 0), (*o.P[k + 1], 0)) for k in range(n)]; o.F = [M @ T(0, th / 2) for M in o.out]; o.ap = R * math.cos(rad(a))
    def side(o, deg): return round(deg % 360 / (360 / o.n) - 1) % o.n
    def storey(o, i, z0, z1, out, inn, wins={}, doors={}, seed=0, win={}, core='brick', mat='brick', hp=None):
        """wins[degrees] = (width, bottom, top[, options]), doors[degrees] = (width, height)."""
        W = {o.side(d): w for d, w in wins.items()}; D = {o.side(d): w for d, w in doors.items()}
        for k in range(o.n):
            w, d = W.get(k), D.get(k); wall(o.s, f'w{i}{k:02d}', o.F[k], o.L, z0, z1, [(o.L / 2, *w[:3])] if w else (), [(o.L / 2, *d)] if d else (), out, inn, th=o.th, step=9, zs=[z0, z1], corner=(0, 0), trim=None, frames=False, make=mpanel, mat=mat, core=core, seed=seed + k * 3, hp=hp)
            if w: kw = {**win, **(w[3] if len(w) > 3 else {})}; ar = kw.pop('arch', 0); free = kw.pop('open', False); free or cwin(o.s, f'w{i}{k:02d}g', o.F[k], o.L / 2, w[0], w[1], w[2], o.th, **kw); ar and archtop(o.s, f'w{i}{k:02d}a', o.F[k], o.L / 2, w[0] - .02, w[2], ar, o.th, kw.get('rev', 'whitel'), kw.get('inn', 'whitel'), 'granite')
    def band(o, b, z, h, d, mat): e = d / math.cos(rad(180 / o.n)); [(quad(b, [(-g, -d, z), (o.L + g, -d, z), (o.L + g, -d, z + h), (-g, -d, z + h)], mat, M, cell=3), quad(b, [(-g, -d, z + h), (o.L + g, -d, z + h), (o.L, .04, z + h), (0, .04, z + h)], mat, M, cell=3), quad(b, [(0, .04, z), (o.L, .04, z), (o.L + g, -d, z), (-g, -d, z)], mat, M, cell=3)) for g in (d * math.tan(rad(180 / o.n)),) for M in o.out]
    def deck(o, id, z, mat='planks', n=4, kind='beam', hole=None, ceiling='planks', th=.16, hp=110, r=None):
        ra = r or o.ap - o.th + .1; C = [-ra + 2 * ra * i / n for i in range(n + 1)]
        for i in range(n):
            for j in range(n):
                a, e, c, d = C[i], C[i + 1], C[j], C[j + 1]; R4 = [(a, e, c, d)]; b = MB(); bx = []
                if hole and hole[0] < e - .01 and hole[1] > a + .01 and hole[2] < d - .01 and hole[3] > c + .01: h = (max(a, hole[0]), min(e, hole[1]), max(c, hole[2]), min(d, hole[3])); R4 = [q for q in ((a, h[0], c, d), (h[1], e, c, d), (h[0], h[1], c, h[2]), (h[0], h[1], h[3], d)) if q[1] - q[0] > .03 and q[3] - q[2] > .03]
                m = mat((a + e) / 2, (c + d) / 2) if callable(mat) else mat
                for p, q, u, w in R4:
                    Q = [(p, u), (q, u), (q, w), (p, w)]
                    for k in range(o.n): an = rad(360 / o.n * (k + 1)); Q = clip(Q, math.cos(an), math.sin(an), ra) if len(Q) > 2 else Q
                    if len(Q) < 3 or area(Q) < .03: continue
                    N = len(Q); b.add([(x, y, z) for x, y in Q], [tuple(range(N))], [[(y, x) if m in ('floor', 'planks') else (x, y) for x, y in Q]], m, False); xs, ys = [x for x, _ in Q], [y for _, y in Q]; bx.append(box((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, z - th / 2, (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2, th / 2))
                    if kind == 'beam': b.add([(x, y, z - th) for x, y in Q[::-1]], [tuple(range(N))], [[(y, x) for x, y in Q[::-1]]], ceiling, False); [quad(b, [(*Q[k], z - th), (*Q[(k + 1) % N], z - th), (*Q[(k + 1) % N], z), (*Q[k], z)], 'wood', None, [(0, 0), (1, 0), (1, th), (0, th)], 9) for k in range(N)]
                if bx: o.s.put(b, f'{id}{i}{j}', kind, 'wood' if kind == 'beam' else 'concrete', bx, hp=hp if kind == 'beam' else None)
    def cone(o, id, z, pitch, ov=.5, rings=2, cover='tingreen', under='planks', hp=80):
        """Pointed roof of flat slopes with rafters below; returns the height of the point."""
        t = math.tan(rad(pitch)); r0 = o.ap + ov; zt = z + o.ap * t; rr = [r0 * (1 - i / rings) for i in range(rings + 1)]; tn = math.tan(rad(180 / o.n))
        for k in range(o.n):
            F = T(rz=360 / o.n * (k + 1) + 90)
            for i in range(rings):
                a, e = rr[i], rr[i + 1]; za, ze = zt - a * t, zt - e * t; b = MB(); P = [(-a * tn, -a, za), (a * tn, -a, za)] + ([(e * tn, -e, ze), (-e * tn, -e, ze)] if e > .01 else [(0, 0, ze)]); uv = [(p[0], (r0 + p[1]) / math.cos(rad(pitch))) for p in P]; b.add([(x, y, h + .1) for x, y, h in P], [tuple(range(len(P)))], [uv], cover, False, F); b.add(P[::-1], [tuple(range(len(P)))], [uv[::-1]], under, False, F); strut(b, (a * tn, -a, za + .12), (e * tn, -e, ze + .12), .09, .07, cover, F); strut(b, (a * tn, -a, za - .07), (e * tn, -e, ze - .07), .13, .15, 'oldcut', F)
                if i == 0: quad(b, [(-a * tn, -a, za - .05), (a * tn, -a, za - .05), (a * tn, -a, za + .12), (-a * tn, -a, za + .12)], 'oldcut', F, cell=9)
                M = F @ T(0, -a, za) @ T(rx=pitch); o.s.put(b, f'{id}{k:02d}{i}', 'roof', 'wood', [mbox(M, (0, (a - e) / 2 / math.cos(rad(pitch)), .04), ((a + e) / 2 * tn, (a - e) / 2 / math.cos(rad(pitch)), .08))], hp=hp)
        return zt
def merlons(s, id, M, L, z, y=0, th=.5, low=.75, high=1.6, w=1.15, gap=.95, mat='boulder', cap_='granite', hp=None, ends=0):
    """Battlements along x from 0 to L: a low wall with teeth on it. y = outer face."""
    n = max(1, round((L + gap - 2 * ends) / (w + gap))); g = (L - 2 * ends - n * w) / max(1, n - 1) if n > 1 else 0; b = MB(); B = [mbox(M, (L / 2, y + th / 2, z + low / 2), (L / 2, th / 2, low / 2))]; f = lambda a, e, z0, z1: ([quad(b, q, mat, M, cell=2.5) for q in ([(a, y, z0), (e, y, z0), (e, y, z1), (a, y, z1)], [(e, y + th, z0), (a, y + th, z0), (a, y + th, z1), (e, y + th, z1)], [(a, y + th, z0), (a, y, z0), (a, y, z1), (a, y + th, z1)], [(e, y, z0), (e, y + th, z0), (e, y + th, z1), (e, y, z1)])], ybox(b, a - .04, e + .04, y - .05, y + th + .05, z1, z1 + .09, cap_, M)); f(0, L, z, z + low)
    for i in range(n): a = ends + i * (w + g) if n > 1 else (L - w) / 2; f(a, a + w, z + low, z + high); B.append(mbox(M, (a + w / 2, y + th / 2, z + (low + high) / 2), (w / 2, th / 2, (high - low) / 2)))
    s.put(b, id, 'fixed' if hp is None else 'wall', 'rock' if hp is None else 'stone', B, hp=hp)
