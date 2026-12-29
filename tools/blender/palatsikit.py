"""Building kit for the palace in Courland: silk on the walls, white panels with golden frames, tall windows with small panes, mansard roofs of red sheet iron.
Yaw 0: the garden side looks south (-y)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sisustus import *
from viipuri import inner, base
from holm import grid
YEL, WH, STU, GILT, PQ, CK, ROOF, SK = 'palyel', 'palwhite', 'stuccop', 'giltp', 'parqp', 'checker', 'palroof', 'sheetp'
AC, SC, EG, BD, LA = (0, 160), (160, 288), (288, 352), (352, 384), (384, 448); LEAF, PAN, CART, BASK = (0, 448, 384, 1024), (384, 448, 704, 1024), (704, 448, 1024, 736), (704, 736, 1024, 1024); LEAFLOW, LEAFTOP = (24, 790, 356, 1010), (24, 460, 356, 706)
REP = {AC: 1024, SC: 1024, EG: 1024, BD: 1024, LA: 1024}
def strip(b, M, x0, x1, z, h, reg, mat, y=0, sg=-1, k=None):
    """Band of relief along a wall: sg = -1 looks to -y, 1 to +y. The picture keeps its proportions."""
    a, e = reg; u0, u1 = x0 / h * (e - a) / 1024, x1 / h * (e - a) / 1024; v0, v1 = 1 - (e - 1) / 1024, 1 - (a + 1) / 1024
    if k: u0, u1 = u0 * k, u1 * k
    p = [(x0, y, z), (x1, y, z), (x1, y, z + h), (x0, y, z + h)]; u = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    if sg > 0: p = [p[1], p[0], p[3], p[2]]; u = [u[1], u[0], u[3], u[2]]
    quad(b, p, mat, M, u, 1.4)
def face(b, M, x0, x1, z0, z1, mat, y=0, sg=-1, reg=None, cell=1.2):
    """Upright face; reg = picture spread over it."""
    p = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]; u = None
    if reg: r = reg; u = [(r[0] / 1024, 1 - r[3] / 1024), (r[2] / 1024, 1 - r[3] / 1024), (r[2] / 1024, 1 - r[1] / 1024), (r[0] / 1024, 1 - r[1] / 1024)]
    if sg > 0: p = [p[1], p[0], p[3], p[2]]; u = u and ([u[0], u[1], u[2], u[3]])
    quad(b, p, mat, M, u, cell)
def ledge(b, M, x0, x1, z0, z1, d, mat, y=0, sg=-1, ends=False, under=True):
    """Moulding in front of a wall: front, top, bottom."""
    Y = y + sg * d; face(b, M, x0, x1, z0, z1, mat, Y, sg, cell=1.8); a, c = (Y, y) if sg < 0 else (y, Y)
    quad(b, [(x0, a, z1), (x1, a, z1), (x1, c, z1), (x0, c, z1)], mat, M, cell=1.8)
    if under: quad(b, [(x0, c, z0), (x1, c, z0), (x1, a, z0), (x0, a, z0)], mat, M, cell=1.8)
    if ends: quad(b, [(x1, a, z0), (x1, c, z0), (x1, c, z1), (x1, a, z1)], mat, M, cell=9); quad(b, [(x0, c, z0), (x0, a, z0), (x0, a, z1), (x0, c, z1)], mat, M, cell=9)
def frame_(b, M, x0, x1, z0, z1, y, sg, t=.05, mat=GILT):
    """Golden frame: four strips of beads."""
    v0, v1 = 1 - 383 / 1024, 1 - 353 / 1024; k = 32 / 1024 / t
    for p, q, r, o in (((x0, z0), (x1, z0), (x1 - t, z0 + t), (x0 + t, z0 + t)), ((x1, z0), (x1, z1), (x1 - t, z1 - t), (x1 - t, z0 + t)), ((x1, z1), (x0, z1), (x0 + t, z1 - t), (x1 - t, z1 - t)), ((x0, z1), (x0, z0), (x0 + t, z0 + t), (x0 + t, z1 - t))):
        L = math.dist(p, q) * k; P = [(c[0], y, c[1]) for c in (p, q, r, o)]; u = [(0, v0), (L, v0), (L - t * k, v1), (t * k, v1)]
        if sg > 0: P, u = P[::-1], u[::-1]
        b.add(P, [(0, 1, 2, 3)], [u], mat, False, M)
SILK = {'silkrose', 'silkgreen', 'silkblue', 'silkgold', 'silkplum'}; GALA = {'palin'}; PLAIN = {'palwall', 'palcream'}
CEIL = .12
def free(x0, x1, holes, za, ze):
    """Stretches of a wall section without a door or window between two heights."""
    out, x = [], x0
    for a, e in sorted((max(x0, g[0]), min(x1, g[1])) for g in holes if g[0] < x1 and g[1] > x0 and g[2] < ze and g[3] > za):
        if a - x > .02: out.append((x, a))
        x = max(x, e)
    if x1 - x > .02: out.append((x, x1))
    return out
def deco(s, id, M, x0, x1, z0, top, holes, h, sg, m):
    """What makes a wall a wall of a palace: skirting, dado with carved panels, golden frame round the silk, frieze and cornice under the ceiling."""
    b, k = MB(), MB(); y = sg * h; t = min(top(x0), top(x1)) - CEIL; f = lambda d: y + sg * d; tall = t - z0 > 6
    for a, e in free(x0, x1, holes, z0, z0 + .16): ledge(b, M, a, e, z0, z0 + .16, .03, WH, y, sg, under=False)
    if m not in PLAIN:
        for a, e in free(x0, x1, holes, z0 + .16, z0 + .92):
            if e - a > .5:
                n = max(1, round((e - a - .1) / 1.15)); w = (e - a - .1) / n; face(b, M, a, e, z0 + .16, z0 + .92, WH, f(.012), sg); [face(b, M, a + .05 + w * i + .05, a + .05 + w * (i + 1) - .05, z0 + .24, z0 + .86, STU, f(.026), sg, LEAFLOW, 9) for i in range(n)]
            else: face(b, M, a, e, z0 + .16, z0 + .92, WH, f(.012), sg)
            ledge(b, M, a, e, z0 + .92, z0 + .99, .045, WH, y, sg)
        for a, e in free(x0, x1, holes, z0 + 1.1, t - .75):
            if e - a > .42: frame_(k, M, a + .1, e - .1, z0 + 1.12, t - .78, f(.014), sg); m in GALA and e - a > .8 and (lambda c, w: face(k, M, c - w, c + w, z0 + 1.35, min(t - 1.0, z0 + 1.35 + w * 3.6), STU, f(.02), sg, PAN, 9))((a + e) / 2, min(.62, (e - a) / 2 - .24))
    if m not in PLAIN: strip(b, M, x0, x1, t - .62, .34, AC, GILT if m in GALA else STU, f(.03), sg); face(b, M, x0, x1, t - .67, t - .62, GILT, f(.05), sg, (10, 356, 1000, 380), 9)
    ledge(b, M, x0, x1, t - .28, t - .16, .10, WH, y, sg); ledge(b, M, x0, x1, t - .16, t + .01, .20, WH, y, sg)
    p = s.pieces[s.pre + id]; s.put(b, id, state='both', inner=True, hp=p.get('hp')); k.f and s.put(k, id, state='ok', inner=True, hp=p.get('hp'))
def fpanel(s, id, M, x0, x1, z0, top, holes, out, inn, th=.4, **k):
    k.pop('reveal', 0); k.pop('fine', 0); mpanel(s, id, M, x0, x1, z0, top, holes, out, inn, th=th, reveal=WH, fine=1.0, **k); f = top if callable(top) else (lambda x: top)
    for sg, m in ((-1, out), (1, inn)):
        if m in SILK or m in GALA or m in PLAIN: deco(s, id, M, x0, x1, z0, f, holes, th / 2, sg, m)
def iw(s, id, M, L, z0, z1, doors=(), a=WH, c=WH, th=.34, seed=0, step=3.3, hp=330):
    """Wall between two rooms."""
    wall(s, id, M, L, z0, z1, (), doors, a, c, th=th, step=step, zs=[z0, z1], corner=(0, 0), trim=None, frames=False, make=fpanel, mat='brick', core='brick', hp=hp, seed=seed)
def pwin(s, id, M, x, w, z0, z1, th, arch=0, style='key', board=0, out=YEL, nx=2, nz_=None, light=.70, sill=True, inn=WH, gone=0):
    """Tall palace window: two casements with small panes and a light above, deep in the wall. gone = share of panes that are missing."""
    f = MB(); h = th / 2; H = z1 - z0; Y = -h + .24; W = w / 2; q = random.Random(int(x * 131) + int(z0 * 17) + len(id))
    for sg in (-1, 1): quad(f, ([(x + sg * (W - .006), -h, z0), (x + sg * (W - .006), h, z0), (x + sg * (W - .006), h, z1), (x + sg * (W - .006), -h, z1)][::1 if sg < 0 else -1]), WH, M, cell=2)
    quad(f, [(x - W, h, z1 - .006), (x + W, h, z1 - .006), (x + W, -h, z1 - .006), (x - W, -h, z1 - .006)], WH, M, cell=2)
    if sill: ybox(f, x - W - .1, x + W + .1, -h - .09, Y, z0 - .07, z0 + .012, 'trimstone', M); ybox(f, x - W - .06, x + W + .06, Y, h + .06, z0 - .05, z0 + .015, WH, M)
    else: ybox(f, x - W, x + W, -h, h, z0 - .05, z0 + .012, 'trimstone', M)
    p, o = .055, .03
    for sg in (-1, 1): ybox(f, x + sg * W, x + sg * (W - p), Y - o, Y + o, z0, z1, 'white', M)
    zt = z0 + H * light; fr = [(z0 + .01, z0 + .10), (zt - .045, zt + .045), (z1 - p, z1)]; [ybox(f, x - W, x + W, Y - o - .006, Y + o, a, e, 'white', M) for a, e in fr]; ybox(f, x - .04, x + .04, Y - o - .01, Y + o, z0, z1, 'white', M); nz_ = nz_ or max(2, round((zt - z0) / .62)); cells = []; A = [x - W + p, x - .04, x + .04, x + W - p]
    for l, r in ((A[0], A[1]), (A[2], A[3])):
        c = (l + r) / 2; [quad(f, [(c - sg * .014, Y - .016 * sg, z0 + .1), (c + sg * .014, Y - .016 * sg, z0 + .1), (c + sg * .014, Y - .016 * sg, z1 - p), (c - sg * .014, Y - .016 * sg, z1 - p)], 'white', M, cell=9) for sg in (1, -1)]
        L = [z0 + .1 + (zt - .045 - z0 - .1) * j / nz_ for j in range(1, nz_)] + ([(zt + z1) / 2] if z1 - zt > .8 else []); [quad(f, [(l if sg > 0 else r, Y - .015 * sg, z - .014), (r if sg > 0 else l, Y - .015 * sg, z - .014), (r if sg > 0 else l, Y - .015 * sg, z + .014), (l if sg > 0 else r, Y - .015 * sg, z + .014)], 'white', M, cell=9) for z in L for sg in (1, -1)]
        m = max(1, nz_ // 2); cells += [(l, r, z0 + .1 + (zt - .045 - z0 - .1) * j / m, z0 + .1 + (zt - .045 - z0 - .1) * (j + 1) / m) for j in range(m)] + [(l, r, zt + .045, z1 - p)]
    front_(f, M, x, w, z0, z1, h, style); s.put(f, id + 'f', 'window', 'wood', [mbox(M, (x, 0, (z0 + z1) / 2), (W, h, H / 2))], ghost=True, hp=30)
    cells = [c for c in cells if q.random() >= gone]; cells and glasspanes(s, id + 'g', M, Y, cells)
    if board: planked(s, id + 'b', M, x, w, z0, z0 + H * board, -h + .03, q)
def planked(s, id, M, x, w, z0, z1, y, q):
    b = MB(); z = z0 + .02
    while z < z1 - .1: hh = q.uniform(.17, .24); b.box((x + q.uniform(-.03, .03), y, z + hh / 2), (w - .04, .035, hh), q.choice(['planks', 'wood', 'greyv']), (0, q.uniform(-1.4, 1.4), 0), grain=0, M=M); z += hh + (q.uniform(.005, .03) if q.random() < .8 else q.uniform(.05, .10))
    s.put(b, id, 'window', 'wood', [mbox(M, (x, y, (z0 + z1) / 2), (w / 2, .04, (z1 - z0) / 2))], hp=26)
def front_(f, M, x, w, z0, z1, h, style):
    """White stucco round a window on the outside."""
    y = -h; W = w / 2; t = .17
    if style == 'none': return
    for sg in (-1, 1): a, e = sorted((x + sg * W, x + sg * (W + t))); ledge(f, M, a, e, z0, z1 + t, .045, WH, y, -1, True)
    ledge(f, M, x - W, x + W, z1, z1 + t, .045, WH, y, -1)
    if style == 'ears': [ledge(f, M, *sorted((x + sg * (W + t), x + sg * (W + t + .12))), z1 - .24, z1 + t, .045, WH, y, -1, True) for sg in (-1, 1)]
    if style in ('key', 'ears', 'shell'): v = [(x - .10, y - .11, z1 - .06), (x + .10, y - .11, z1 - .06), (x + .17, y - .11, z1 + t + .16), (x - .17, y - .11, z1 + t + .16), (x - .10, y, z1 - .06), (x + .10, y, z1 - .06), (x + .17, y, z1 + t + .16), (x - .17, y, z1 + t + .16)]; f.add(v, [(0, 1, 2, 3), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7), (4, 5, 1, 0)], [[(0, 0), (.2, 0), (.2, .2), (0, .2)]] * 5, WH, False, M)
    if style in ('ped', 'hood'):
        ledge(f, M, x - W - .28, x + W + .28, z1 + t + .10, z1 + t + .20, .20, WH, y, -1, True); H = .62 if style == 'ped' else .5; n = 1 if style == 'ped' else 5; P = [((W + .28) * (2 * i / (2 * n) - 1), H * (1 - abs(i / n - 1) if style == 'ped' else math.sqrt(max(0, 1 - (i / n - 1) ** 2)) * .9)) for i in range(2 * n + 1)]
        v = [(x + a, y - .05, z1 + t + .2) for a, _ in P] + [(x + a, y - .05, z1 + t + .2 + c) for a, c in P]; m = len(P); f.add(v, [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)], [[(v[j][0], v[j][2]) for j in (i, i + 1, m + i + 1, m + i)] for i in range(m - 1)], WH, False, M)
        for (a, c), (e, g) in zip(P, P[1:]): L = math.dist((a, c), (e, g)); f.box((x + (a + e) / 2, y - .10, z1 + t + .23 + (c + g) / 2), (L + .05, .22, .09), WH, (0, -math.degrees(math.atan2(g - c, e - a)), 0), ch=0, grain=0, M=M)
        face(f, M, x - .34, x + .34, z1 + t + .2, z1 + t + .2 + H * .92, STU, y - .062, -1, CART, 9)
    if style == 'shell': face(f, M, x - .75, x + .75, z1 + t + .02, z1 + t + 1.0, STU, y - .03, -1, CART, 9)
def pilaster(s, id, M, x, z0, z1, h, w=.72, d=.12, base_=True, cap_=True, mat=WH, hp=200):
    """Flat white pillar on the front of the house; h = half the wall."""
    b = MB(); y = -h; a = z0 + (.34 if base_ else 0); e = z1 - (.62 if cap_ else 0); ledge(b, M, x - w / 2, x + w / 2, a, e, d, mat, y, -1, True)
    if w > .5: [ledge(b, M, x + sg * w * .33 - .03, x + sg * w * .33 + .03, a + .25, e - .2, d + .02, mat, y, -1, True) for sg in (-1, 1)]
    if base_: ledge(b, M, x - w / 2 - .08, x + w / 2 + .08, z0, z0 + .2, d + .09, mat, y, -1, True); ledge(b, M, x - w / 2 - .04, x + w / 2 + .04, z0 + .2, z0 + .34, d + .05, mat, y, -1, True)
    if cap_: face(b, M, x - w / 2 - .06, x + w / 2 + .06, e, z1 - .12, STU, y - d - .05, -1, (256, 0, 512, 160), 9); [quad(b, [(x + sg * (w / 2 + .06), y - d - .05, e), (x + sg * (w / 2 + .06), y, e), (x + sg * (w / 2 + .06), y, z1 - .12), (x + sg * (w / 2 + .06), y - d - .05, z1 - .12)][::sg], WH, M, cell=9) for sg in (-1, 1)]; quad(b, [(x - w / 2 - .06, y, e), (x + w / 2 + .06, y, e), (x + w / 2 + .06, y - d - .05, e), (x - w / 2 - .06, y - d - .05, e)], WH, M, cell=9); ledge(b, M, x - w / 2 - .12, x + w / 2 + .12, z1 - .12, z1, d + .12, mat, y, -1, True)
    s.put(b, id, 'window', 'brick', [mbox(M, (x, y - d / 2, (z0 + z1) / 2), (w / 2, d / 2, (z1 - z0) / 2))], ghost=True, hp=hp)
def bands(s, id, M, L, z, prof, h, mat=WH, step=3.34, ends=(0, 0), hp=200, rel=None, gaps=()):
    """Moulding along a front in sections that fall with the wall. prof = (bottom, top, how far out)."""
    n = max(1, round(L / step))
    for i in range(n):
        a, e = L * i / n - (ends[0] if i == 0 else 0), L * (i + 1) / n + (ends[1] if i == n - 1 else 0); b = MB()
        for g0, g1 in free(a, e, [(p, q, -1, 1) for p, q in gaps], 0, .5):
            for lo, hi, o in prof: ledge(b, M, g0 - (o if i == 0 and g0 == a and ends[0] else 0) * 0, g1, z + lo, z + hi, o, mat, -h, -1, True)
            if rel: strip(b, M, g0, g1, z + rel[0], rel[1], rel[2], STU, -h - rel[3], -1)
        s.put(b, f'{id}{i}', 'window', 'brick', [mbox(M, ((a + e) / 2, -h + .06, z + (prof[0][0] + prof[-1][1]) / 2), ((e - a) / 2, .08, .2))], ghost=True, hp=hp)
def pdoor(s, id, M, x, w, h, th, z0, open_=(94, 101), k=1, over=True, pic_=0, leaves=2, mat=STU, both=True, light=0):
    """Double door of a hall: white and gold, standing open, with a painting above it."""
    f = MB(); W = w / 2; hh = th / 2
    for sg in (-1, 1): quad(f, [(x + sg * (W - .006), -hh, z0), (x + sg * (W - .006), hh, z0), (x + sg * (W - .006), hh, z0 + h), (x + sg * (W - .006), -hh, z0 + h)][::1 if sg < 0 else -1], WH, M, cell=2)
    quad(f, [(x - W, hh, z0 + h - .006), (x + W, hh, z0 + h - .006), (x + W, -hh, z0 + h - .006), (x - W, -hh, z0 + h - .006)], WH, M, cell=2)
    for sg in ((-1, 1) if both else (1,)):
        for q in (-1, 1): a, e = sorted((x + q * W, x + q * (W + .16))); ledge(f, M, a, e, z0, z0 + h + .16, .06, WH, sg * hh, sg, True); face(f, M, a + .05, e - .05, z0 + .2, z0 + h + .05, GILT, sg * (hh + .068), sg, (20, 356, 60, 380), 9)
        ledge(f, M, x - W, x + W, z0 + h, z0 + h + .16, .06, WH, sg * hh, sg); ledge(f, M, x - W - .24, x + W + .24, z0 + h + .16, z0 + h + .26, .13, WH, sg * hh, sg, True)
        if over: r = ((pic_ + (sg > 0)) % 6); u, v = (r % 2) * 256, (r // 2) * 341; H = .92; face(f, M, x - W + .1, x + W - .1, z0 + h + .30, z0 + h + .30 + H, SK, sg * (hh + .03), sg, (u + 4, v + 40, u + 252, v + 300), 9); frame_(f, M, x - W + .04, x + W - .04, z0 + h + .26, z0 + h + .34 + H, sg * (hh + .04), sg, .08)
    s.put(f, id + 'fr', 'window', 'wood', [mbox(M, (x, 0, z0 + h / 2), (W, hh, h / 2))], ghost=True, inner=True, hp=40)
    for i, q in enumerate((-1, 1)[:leaves]):
        if open_[i] is None: continue
        lw = (w - .03) / leaves; d = MB(); L = M @ T(x + q * W, k * (hh - .02), z0 + .012) @ T(rz=-q * open_[i] * k) @ T(-q * lw / 2, 0, 0); H = h - light - .03; ybox(d, -lw / 2, lw / 2, -.024, .024, 0, H, 'white', L)
        for sg in (-1, 1): face(d, L, -lw / 2 + .03, lw / 2 - .03, .03, H - .03, mat, sg * .026, sg, LEAF, 9); d.box((-q * (lw / 2 - .07), sg * .055, 1.04), (.05, .05, .14), 'brass', ch=.012, M=L)
        s.put(d, f'{id}{i}', 'door', 'wood', [mbox(L, (0, 0, H / 2), (lw / 2 - .01, .034, H / 2))], hp=38)
def rpanel(s, id, P, cover=ROOF, under='planks', t=.14, hp=230, hole=None, M=None, extra=None):
    """One piece of roof between four corners (lower left, lower right, upper right, upper left, seen from outside)."""
    M = M or I4; b = MB(); Q = [V(p) for p in P]; ex = (Q[1] - Q[0]).normalized(); up_ = (Q[3] + Q[2] - Q[0] - Q[1]) / 2; n = ex.cross(up_).normalized(); ey = n.cross(ex); L = up_.dot(ey); U = [((p - Q[0]).dot(ex) + Q[0].dot(ex), (p - Q[0]).dot(ey)) for p in Q]; quad(b, P, cover, M, U, 1.7); I = [tuple(p - n * t) for p in Q]; quad(b, I[::-1], under, M, U[::-1], 2.4)
    for i in range(4): j = (i + 1) % 4; quad(b, [I[i], I[j], P[j], P[i]], 'wood', M, [(0, 0), (1, 0), (1, .1), (0, .1)], 9)
    extra and extra(b); c = (Q[0] + Q[1] + Q[2] + Q[3]) / 4 - n * t / 2; w = ((Q[1] - Q[0]).length + (Q[2] - Q[3]).length) / 4; R4 = Matrix(((ex.x, ey.x, n.x, c.x), (ex.y, ey.y, n.y, c.y), (ex.z, ey.z, n.z, c.z), (0, 0, 0, 1))); s.put(b, id, 'roof', 'wood', [mbox(M @ R4, (0, 0, 0), (w, abs(L) / 2, t / 2))], hp=hp)
def mansard(s, W, D, E, ov=.42, run=1.5, rise=2.7, top=2.4, step=3.33, skip=(), ends='eo', hip=5.0, dormers=(), sweep=.25):
    """Two-stage roof of red sheet iron. skip: names of pieces that are missing. Returns the height of the ridge."""
    X, Y = W / 2, D / 2; xa, xe = -X - (ov if 'o' in ends else 0), X + (ov if 'e' in ends else 0); n = max(1, round(W / step)); zb = E + rise; zr = zb + top; ya, yb = Y + ov, Y - run; ia, ie = (xa + ov + run if 'o' in ends else xa), (xe - ov - run if 'e' in ends else xe); ra, re = (ia + hip if 'o' in ends else xa), (ie - hip if 'e' in ends else xe); lin = lambda a, e, i: a + (e - a) * i / n
    for sg, d in ((-1, 's'), (1, 'n')):
        for i in range(n):
            u, v = (i, i + 1) if sg < 0 else (i + 1, i); q = lambda x, y, z: (x, sg * y, z); nm = f'r{d}{i}'
            if nm + 'a' not in skip: rpanel(s, nm + 'a', [q(lin(xa, xe, u), ya, E), q(lin(xa, xe, v), ya, E), q(lin(ia, ie, v), yb, zb), q(lin(ia, ie, u), yb, zb)])
            if nm + 'b' not in skip: rpanel(s, nm + 'b', [q(lin(ia, ie, u), yb + .10, zb - .02), q(lin(ia, ie, v), yb + .10, zb - .02), q(lin(ra, re, v), 0, zr), q(lin(ra, re, u), 0, zr)])
    for d, sg in (('e', 1), ('o', -1)):
        if d not in ends: continue
        m = max(1, round(D / step)); L = lambda a, i: -a + 2 * a * i / m; xo, xi, xr = (xe, ie, re) if sg > 0 else (xa, ia, ra)
        for i in range(m):
            u, v = (i, i + 1) if sg > 0 else (i + 1, i); nm = f'r{d}{i}'
            if nm + 'a' not in skip: rpanel(s, nm + 'a', [(xo, L(ya, u), E), (xo, L(ya, v), E), (xi, L(yb, v), zb), (xi, L(yb, u), zb)])
        for k, (ya_, ye_) in enumerate(((-yb, 0), (0, yb))):  # 0 = southern half
            if f'r{d}b{k}' in skip: continue
            A, B_ = ((xi + sg * .1, ya_, zb - .02), (xi + sg * .1, ye_, zb - .02))[::sg]; rpanel(s, f'r{d}b{k}', [A, B_, (xr, .01 * sg, zr), (xr, -.01 * sg, zr)])
    b = MB(); B = []
    if 'ridge' not in skip: strut(b, (ra, 0, zr + .05), (re, 0, zr + .05), .22, .12, ROOF); B.append(box((ra + re) / 2, 0, zr, (re - ra) / 2, .1, .08)); s.put(b, 'ridge', 'roof', 'wood', B, hp=200)
    for k, (d, u) in enumerate(dormers): dormer_(s, f'dm{k}', T(rz={'s': 0, 'n': 180, 'e': 90, 'o': -90}[d]) @ T(u, -(ya if d in 'sn' else X + ov), E), run + ov, rise)
    return zr
def dormer_(s, id, M, run, rise, r=.52):
    """Round window in a stone frame on the steep part of the roof."""
    b = MB(); y = run * .30; z = rise * .52; C = M @ T(0, y, z); N = 20; ring = lambda R_, Y_: [(math.cos(i * 6.2832 / N) * R_, Y_, math.sin(i * 6.2832 / N) * R_ * 1.12) for i in range(N)]
    def loop(A, B_, mat, sm=True): v = A + B_; b.add(v, [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)], [[(i / N * 3, 0), ((i + 1) / N * 3, 0), ((i + 1) / N * 3, .3), (i / N * 3, .3)] for i in range(N)], mat, sm, C)
    loop(ring(r, -.02), ring(r + .22, -.02), WH, False); loop(ring(r - .02, .12), ring(r, -.02), WH); loop(ring(r + .22, -.02), ring(r + .26, 1.1), ROOF); v = ring(r, .10); b.add(v, [tuple(range(N))], [[(p[0], p[2]) for p in v]], 'dark', False, C); ybox(b, -.03, .03, .03, .08, -r * 1.1, r * 1.1, 'white', C); ybox(b, -r, r, .03, .08, -.03, .03, 'white', C); face(b, C, -.5, .5, r * 1.05, r * 1.05 + .72, STU, -.06, -1, CART, 9); ybox(b, -.62, .62, -.10, .5, -r * 1.12 - .34, -r * 1.12 - .16, WH, C)
    s.put(b, id, 'roof', 'wood', [mbox(C, (0, .45, 0), (r + .2, .5, r + .25))], hp=120)
def chimney_(s, id, x, y, z0, z1, w=1.5, d=.75):
    b = MB(); ybox(b, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z0, z1, YEL); ybox(b, x - w / 2 - .1, x + w / 2 + .1, y - d / 2 - .1, y + d / 2 + .1, z1 - .3, z1 - .12, WH); ybox(b, x - w / 2 - .06, x + w / 2 + .06, y - d / 2 - .06, y + d / 2 + .06, z1, z1 + .10, WH); [ybox(b, x + (k - 1) * .42 - .13, x + (k - 1) * .42 + .13, y - .13, y + .13, z1 + .1, z1 + .34, 'quarry') for k in range(3)]; s.put(b, id, 'chimney', 'brick', [box(x, y, (z0 + z1) / 2, w / 2, d / 2, (z1 - z0) / 2)], hp=420)
def marble_column(s, id, x, y, z0, z1, r=.24, mat=WH, gold=True, hp=420, seg=14):
    b = MB(); ybox(b, x - r * 1.45, x + r * 1.45, y - r * 1.45, y + r * 1.45, z0, z0 + .14, WH); b.lathe([(r * 1.3, z0 + .14), (r * 1.34, z0 + .2), (r * 1.08, z0 + .27), (r * 1.12, z0 + .31), (r, z0 + .36)], WH, seg, T(x, y, 0)); n = 4; b.lathe([(r * (1 - .12 * i / n), z0 + .36 + (z1 - .56 - z0 - .36) * i / n) for i in range(n + 1)], mat, seg, T(x, y, 0))
    a = z1 - .56; b.lathe([(r * .88, a), (r * 1.02, a + .02), (r * 1.02, a + .07), (r * .9, a + .09), (r * 1.0, a + .2), (r * 1.35, a + .4), (r * 1.2, a + .43)], GILT if gold else WH, seg, T(x, y, 0)); ybox(b, x - r * 1.4, x + r * 1.4, y - r * 1.4, y + r * 1.4, z1 - .14, z1, WH); s.put(b, id, 'wall', 'stone', [box(x, y, (z0 + z1) / 2, r * 1.05, r * 1.05, (z1 - z0) / 2)], hp=hp)
def balus(b, M, x0, x1, z, h=.92, mat=WH, gap=.24, d=.16):
    """Row of stone balusters with rail and foot."""
    ybox(b, x0, x1, -d / 2 - .02, d / 2 + .02, z, z + .12, mat, M); ybox(b, x0, x1, -d / 2 - .03, d / 2 + .03, z + h - .12, z + h, mat, M); n = max(1, round((x1 - x0) / gap))
    for i in range(n): x = x0 + (x1 - x0) * (i + .5) / n; b.tube([(x, 0, z + .11), (x, 0, z + .2), (x, 0, z + .36), (x, 0, z + .6), (x, 0, z + h - .11)], [.055, .035, .078, .036, .055], mat, 6, caps=False, M=M)
def goldrail(s, id, M, x0, x1, z, h=.96, step=2.4, hp=90, both=True):
    """Balustrade of the ballroom gallery: white rail, golden scrolls cut into a parapet."""
    n = max(1, round((x1 - x0) / step))
    for i in range(n):
        a, e = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; b = MB(); ybox(b, a, e, -.05, .05, z, z + h - .09, WH, M); ybox(b, a, e, -.09, .09, z + h - .09, z + h, 'giltpl', M); [strip(b, M, a + .06, e - .06, z + .24, .42, SC, GILT, sg * .056, sg) for sg in (-1, 1)]; [ledge(b, M, a, e, z, z + .12, .03, WH, sg * .05, sg) for sg in (-1, 1)]; s.put(b, f'{id}{i}', 'panel', 'wood', [mbox(M, ((a + e) / 2, 0, z + h / 2), ((e - a) / 2, .06, h / 2))], hp=hp)
def carpetr(s, id, M, w, L, z=0, mat='runnerp', cell=1.2): b = MB(); quad(b, [(-w / 2, 0, z + .012), (w / 2, 0, z + .012), (w / 2, L, z + .012), (-w / 2, L, z + .012)], mat, M, cell=cell); s.put(b, id, 'panel', 'canvas', [mbox(M, (0, L / 2, z), (w / 2, L / 2, .01))], inner=True, ghost=True, hp=30)
def chandelier(s, id, x, y, z, r=.8, arms=8, fallen=False, M=None):
    """Lustre of brass and glass drops. Fallen: lying tilted on the floor."""
    b = MB(); C = M or T(x, y, z); b.lathe([(0, -.42), (.05, -.40), (.09, -.30), (.04, -.2), (.10, -.08), (.05, .06), (.04, .3), (.08, .42), (.03, .5), (.02, .75), (0, .76)], 'brass', 10, C); [b.tube([(math.cos(a) * r * t, math.sin(a) * r * t, zz) for t, zz in ((.05, -.02), (.4, -.24), (.8, -.16), (1.0, .02), (1.0, .08))], .014, 'brass', 4, caps=False, M=C) for a in np.linspace(0, 6.283, arms + 1)[:-1]]
    for a in np.linspace(0, 6.283, arms + 1)[:-1]: q = C @ T(math.cos(a) * r, math.sin(a) * r, .08); b.lathe([(0, 0), (.06, .02), (.05, .03), (.016, .04), (.015, .17), (0, .17)], 'white', 6, q)
    N = arms * 2; ring = lambda R_, zz: [(math.cos(i * 6.2832 / N) * R_, math.sin(i * 6.2832 / N) * R_, zz + (-.06 if i % 2 else 0)) for i in range(N)]
    for A, B_ in ((ring(.10, .62), ring(r * .62, .16)), (ring(r * .60, .12), ring(r * .34, -.34))): v = A + B_; f = [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(0, N, 2)]; u = [[(0, 0), (.1, 0), (.1, .5), (0, .5)]] * len(f); b.add(v, [q[::-1] for q in f], u, 'crystalp', False, C); b.add(v, f, u, 'crystalp', False, C)
    if not fallen: b.tube([(x, y, z + .74), (x, y, z + 1.7)], .012, 'brass', 5, caps=False)
    s.put(b, id, 'window' if not fallen else 'panel', 'steel', [mbox(C, (0, 0, .05), (r * .6, r * .6, .4))], inner=True, ghost=not fallen, hp=14 if not fallen else 40)
def dusted(s, id, x, y, z, w, d, h, rz=0, seed=0, hump=.25, mat='dustsheet', hp=20):
    """Something large under a white sheet: soft on top, folds hang down to the floor and open there."""
    q = random.Random(seed); b = MB(); M = T(x, y, z, rz=rz); n = max(28, round((w + d) * 2 / .105)); a_ = [q.uniform(0, 6.28) for _ in range(4)]; nf = max(7, round((w + d) * 2 / .36))
    rim = []
    for k in range(n): t = 2 * math.pi * k / n; c, s_ = math.cos(t), math.sin(t); rim.append((math.copysign(abs(c) ** .34, c) * w / 2, math.copysign(abs(s_) ** .34, s_) * d / 2, t))
    top = lambda X, Y: h * (1 - hump * (.5 + .5 * math.sin(X * 2.6 + seed)) * min(1, abs(Y) / d * 2) ** 2) + .018 * math.sin(X * 7 + Y * 5 + a_[0])
    fold = lambda t: .6 * math.sin(nf * t + a_[1]) + .4 * math.sin((nf * 2 - 3) * t + a_[2]); v, f, uv, R = [], [], [], []
    def ring(fn): R.append(len(v)); v.extend(fn(*p) for p in rim)
    for g in (.3, .62, .86): ring(lambda X, Y, t, g=g: (X * g, Y * g, top(X * g, Y * g)))
    ring(lambda X, Y, t: (X * .975, Y * .975, top(X, Y) - .012)); ring(lambda X, Y, t: (X * 1.0, Y * 1.0, top(X, Y) - .06))
    for g, o, A in ((.72, .025, .014), (.42, .055, .032), (.16, .085, .050), (0, .125, .062)):
        def low(X, Y, t, g=g, o=o, A=A): l = math.hypot(X, Y); u = o + A * fold(t); return (X + X / l * u, Y + Y / l * u, max(.004, top(X, Y) * g + (.012 * abs(fold(t)) if g == 0 else 0)))
        ring(low)
    c0 = len(v); v.append((0, 0, top(0, 0))); L = [0.]
    for k in range(n): p, e = rim[k], rim[(k + 1) % n]; L.append(L[-1] + math.hypot(p[0] - e[0], p[1] - e[1]))
    for k in range(n): m = (k + 1) % n; f.append((c0, R[0] + k, R[0] + m)); uv.append([(v[i][0], v[i][1]) for i in f[-1]])
    for r, (o0, o1) in enumerate(zip(R, R[1:])):
        for k in range(n):
            m = (k + 1) % n; f.append((o0 + k, o1 + k, o1 + m, o0 + m)); uv.append([(v[i][0], v[i][1]) for i in f[-1]] if r < 3 else [(L[k], v[o0 + k][2]), (L[k], v[o1 + k][2]), (L[k + 1], v[o1 + m][2]), (L[k + 1], v[o0 + m][2])])
    b.add(v, f, uv, mat, True, M); s.put(b, id, 'panel', 'canvas', [mbox(M, (0, 0, h / 2), (w / 2, d / 2, h / 2))], inner=True, hp=hp, sharp=85)
def sacks(s, id, x, y, z, rows=3, n=4, rz=0, seed=0, hp=150, mat='burlap'):
    """Wall of grain sacks: good to lie behind."""
    b = MB(); q = random.Random(seed); M = T(x, y, z, rz=rz); w = .78
    for r in range(rows):
        m = n - r % 2
        for i in range(m): X = (i - (m - 1) / 2) * w + q.uniform(-.03, .03); pillow(b, X - .41, X + .41, -.27, .27, r * .25 - .02, .32, M=M, n=4, seed=seed + r * 7 + i, mat=mat)
    s.put(b, id, 'panel', 'sandbag', [mbox(M, (0, 0, rows * .25 / 2 + .03), (n * w / 2, .27, rows * .25 / 2 + .03))], inner=True, hp=hp)
def crate(s, id, x, y, z, w=1.1, d=.75, h=.7, rz=0, straw=False, open_=False, hp=34, statue=0):
    """Crate in which the treasures of the palace were packed."""
    b = MB(); M = T(x, y, z, rz=rz); [quad(b, [(*p, 0), (*q_, 0), (*q_, h), (*p, h)], 'planks', M, cell=.3) for p, q_ in (((-w / 2, -d / 2), (w / 2, -d / 2)), ((w / 2, -d / 2), (w / 2, d / 2)), ((w / 2, d / 2), (-w / 2, d / 2)), ((-w / 2, d / 2), (-w / 2, -d / 2)))]
    for sg in (-1, 1): [ybox(b, *sorted((sg * w / 2, sg * (w / 2 - .09))), sy * d / 2 - .02 * sy, sy * (d / 2 + .02), 0, h, 'planks', M) for sy in (-1, 1)]
    ybox(b, -w / 2 - .02, w / 2 + .02, -d / 2 - .02, d / 2 + .02, h - .0, h + .03, 'planks', M)
    if open_ or straw: pillow(b, -w / 2 + .05, w / 2 - .05, -d / 2 + .05, d / 2 - .05, h + .0, .16, M=M, n=5, seed=int(x * 9), mat='pstraw')
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, h / 2), (w / 2, d / 2, h / 2))], inner=True, hp=hp)
def straw(s, id, x, y, z, w=1.9, d=.9, rz=0, seed=0): b = MB(); pillow(b, -w / 2, w / 2, -d / 2, d / 2, 0, .16, M=T(x, y, z, rz=rz), n=5, seed=seed, mat='pstraw'); s.put(b, id, 'panel', 'hay', [mbox(T(x, y, z, rz=rz), (0, 0, .06), (w / 2, d / 2, .06))], inner=True, ghost=True, hp=30)
def pic2(s, id, M, x, z, w, h, n):
    """Large landscape in a golden frame."""
    b = MB(); u, v = (n % 2) * 256, (n // 2 % 3) * 341; ybox(b, x - w / 2, x + w / 2, -.05, 0, z - h / 2, z + h / 2, 'dark', M); face(b, M, x - w / 2 + .06, x + w / 2 - .06, z - h / 2 + .06, z + h / 2 - .06, SK, -.056, -1, (u + 3, v + 30, u + 253, v + 320), 9); frame_(b, M, x - w / 2 - .02, x + w / 2 + .02, z - h / 2 - .02, z + h / 2 + .02, -.066, -1, .11); s.put(b, id, 'window', 'wood', [mbox(M, (x, -.03, z), (w / 2, .04, h / 2))], inner=True, ghost=True, hp=8)
def delft(s, id, x, y, z, h=3.6, w=1.15, d=.8, rz=0):
    """Tall stove of blue and white tiles on lion feet, with a golden crown."""
    b = MB(); M = T(x, y, z, rz=rz); tile = lambda X0, X1, Y0, Y1, Z0, Z1: [face(b, M @ T((X0 + X1) / 2 if k % 2 == 0 else (X1 if k == 1 else X0), (Y0 if k == 0 else Y1) if k % 2 == 0 else (Y0 + Y1) / 2, 0, rz=90 * k), -(X1 - X0 if k % 2 == 0 else Y1 - Y0) / 2, (X1 - X0 if k % 2 == 0 else Y1 - Y0) / 2, Z0, Z1, SK, 0, -1, (514, 2, 514 + min(508, round((X1 - X0 if k % 2 == 0 else Y1 - Y0) / .13) * 64), 2 + min(508, round((Z1 - Z0) / .13) * 64)), 9) for k in range(4)]
    ybox(b, -w / 2 - .06, w / 2 + .06, -d / 2 - .06, d / 2 + .06, .12, .24, WH, M); [b.lathe([(.05, 0), (.09, .03), (.05, .07), (.08, .12)], 'brass', 8, M @ T(sx * w * .4, sy * d * .4)) for sx in (-1, 1) for sy in (-1, 1)]; z1 = h * .42; tile(-w / 2, w / 2, -d / 2, d / 2, .24, z1); ybox(b, -w / 2 - .06, w / 2 + .06, -d / 2 - .06, d / 2 + .06, z1, z1 + .1, WH, M); tile(-w * .41, w * .41, -d * .41, d * .41, z1 + .1, h - .3); ybox(b, -w * .41 - .08, w * .41 + .08, -d * .41 - .08, d * .41 + .08, h - .3, h - .16, WH, M); ybox(b, -w * .3, w * .3, -d * .3, d * .3, h - .16, h - .04, WH, M); face(b, M, -.36, .36, h - .10, h + .5, STU, -d * .2, -1, CART, 9); face(b, M, -.36, .36, h - .10, h + .5, STU, -d * .2 + .01, 1, CART, 9)
    ybox(b, -.2, .2, -d / 2 - .03, -d / 2, .42, .82, 'brass', M); s.put(b, id, 'chimney', 'brick', [mbox(M, (0, 0, h / 2), (w / 2, d / 2, h / 2))], hp=420)
def rose(s, id, x, y, z, r=1.0, mat=STU, rz=0):
    """Ornament on a ceiling."""
    b = MB(); r_ = CART; u = [(r_[0] / 1024, 1 - r_[3] / 1024), (r_[2] / 1024, 1 - r_[3] / 1024), (r_[2] / 1024, 1 - r_[1] / 1024), (r_[0] / 1024, 1 - r_[1] / 1024)]; M = T(x, y, z, rz=rz)
    for q in (0, 180): quad(b, [(-r, r * 1.1, 0), (r, r * 1.1, 0), (r, 0, 0), (-r, 0, 0)], mat, M @ T(rz=q), [u[3], u[2], u[1], u[0]], 9)
    s.put(b, id, 'window', 'brick', [box(x, y, z, r, r, .02)], ghost=True, inner=True, hp=30)
def bookwall(s, id, M, x0, x1, z0, z1, d=.42, bay=1.25, seed=0, gaps=0, hp=90):
    """Bookcase up to the ceiling, with a row of low cupboards at the foot."""
    q = random.Random(seed); n = max(1, round((x1 - x0) / bay))
    for i in range(n):
        a, e = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; b = MB(); ybox(b, a, e, -d, 0, z0, z0 + .82, 'palbrown', M); face(b, M, a + .06, e - .06, z0 + .08, z0 + .76, 'palbrownr', -d - .006, -1, LEAFLOW, 9); [ybox(b, *sorted((c, c + g * .05)), -d * .85, 0, z0 + .82, z1 - .2, 'palbrown', M) for c, g in ((a, 1), (e, -1))]; ybox(b, a, e, -d * .95, 0, z1 - .24, z1, 'palbrown', M); quad(b, [(a, -.03, z0 + .82), (e, -.03, z0 + .82), (e, -.03, z1 - .2), (a, -.03, z1 - .2)], 'dark', M, cell=9); m = max(2, round((z1 - z0 - 1.1) / .42)); H = (z1 - .24 - z0 - .82) / m
        for j in range(m):
            z = z0 + .82 + H * j; ybox(b, a + .05, e - .05, -d * .8, 0, z - .015, z + .015, 'palbrown', M)
            if q.random() < gaps: continue
            w = (e - a - .12) * (1 if q.random() < .8 else q.uniform(.4, .8)); y0 = 516 if q.random() < .5 else 772; u0 = q.uniform(0, 512 - min(500, w * 330)); face(b, M, a + .06, a + .06 + w, z + .015, z + H * .86, SK, -d * .62, -1, (512 + u0, y0, 512 + u0 + min(500, w * 330), y0 + 226), 9)
            if w < e - a - .2: quad(b, [(a + .06 + w, -d * .62, z), (a + .06 + w, 0, z), (a + .06 + w, 0, z + H * .84), (a + .06 + w, -d * .62, z + H * .84)], 'leather', M, cell=9)
        s.put(b, f'{id}{i}', 'panel', 'wood', [mbox(M, ((a + e) / 2, -d / 2, (z0 + z1) / 2), ((e - a) / 2, d / 2, (z1 - z0) / 2))], inner=True, hp=hp)
def booksheap(s, id, x, y, z, n=14, r=.8, seed=0):
    b = MB(); q = random.Random(seed)
    for i in range(n): a, t = q.uniform(0, 6.28), r * q.random() ** .7; ybox(b, -.11, .11, -.08, .08, 0, .045, ('leather', 'redpaint', 'pbooks')[0], T(x + math.cos(a) * t, y + math.sin(a) * t, z + .045 * (i % 3) * (t < r * .5), rz=q.uniform(0, 180)))
    s.put(b, id, 'panel', 'wood', [box(x, y, z + .06, r * .7, r * .7, .06)], inner=True, ghost=True, hp=8)
def piano(s, id, x, y, z, rz=0):
    """Grand piano with its lid open."""
    b = MB(); M = T(x, y, z, rz=rz); P = [(-.76, 0), (.76, 0), (.76, .5), (.70, 1.0), (.42, 1.45), (.30, 1.75), (.0, 2.05), (-.45, 2.12), (-.76, 1.95)]; n = len(P); v = [(a, c, .62) for a, c in P] + [(a, c, .96) for a, c in P]; b.add(v, [tuple(range(n))[::-1], *[(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]], [[(P[i][0], P[i][1]) for i in range(n)][::-1]] + [[(0, .6), (.4, .6), (.4, .96), (0, .96)]] * n, 'blackp', False, M); b.add([(a * .97, c * .985 + .02, .92) for a, c in P], [tuple(range(n))], [[(a, c) for a, c in P]], 'giltpl', False, M)
    ybox(b, -.76, .76, -.30, .02, .60, .70, 'blackp', M); [ybox(b, *sorted((g * .76, g * .68)), -.30, .02, .70, .84, 'blackp', M) for g in (-1, 1)]; ybox(b, -.67, .67, -.27, -.05, .70, .735, 'palwhite', M); [ybox(b, -.63 + i * .092, -.60 + i * .092, -.17, -.05, .735, .755, 'blackp', M) for i in range(14) if i % 7 not in (2, 6)]; ybox(b, -.68, .68, -.02, .05, .70, .98, 'blackp', M)
    L = M @ T(-.76, 0, .97) @ T(ry=-38); q = [(0, .10, 0), (1.50, .10, 0), (1.50, .5, 0), (1.44, 1.0, 0), (1.16, 1.45, 0), (1.04, 1.75, 0), (.74, 2.05, 0), (.30, 2.12, 0), (0, 1.95, 0)]; m = len(q); U = [(a, c) for a, c, _ in q]; b.add(q, [tuple(range(m))], [U], 'blackp', False, L); b.add([(a, c, -.03) for a, c, _ in q], [tuple(range(m))[::-1]], [U[::-1]], 'blackp', False, L); b.tube([V((.70, .62, .94)), V((.40, .62, 1.85))], .012, 'giltpl', 5, M=M)
    for a, c in ((-.62, .12), (.62, .12), (-.2, 1.75)): b.lathe([(.05, 0), (.045, .06), (.03, .1), (.05, .3), (.075, .62)], 'blackp', 8, M @ T(a, c, 0))
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, .9, .5), (.76, 1.1, .47))], inner=True, hp=90)
def canopybed(s, id, x, y, z, rz=0, silk='silkrose'):
    b = MB(); M = T(x, y, z, rz=rz); W, L = 1.0, 2.15; ybox(b, -W, W, 0, L, .18, .48, 'palbrown', M); pillow(b, -W + .04, W - .04, .04, L - .04, .48, .26, M=M, n=5, seed=4, mat='dustsheet'); [b.tube([(sx * W, sy, 0), (sx * W, sy, 1.0), (sx * W, sy, 2.7)], [.06, .045, .035], 'giltpl', 7, M=M) for sx in (-1, 1) for sy in (0, L)]; ybox(b, -W - .06, W + .06, -.06, L + .06, 2.7, 2.84, 'giltpl', M); quad(b, [(-W, L, 2.7), (W, L, 2.7), (W, 0, 2.7), (-W, 0, 2.7)], silk, M); face(b, M, -W, W, .4, 2.7, silk, L - .03, -1); face(b, M, -W, W, .4, 2.7, silk, L - .02, 1)
    for sx in (-1, 1):
        for y0 in (L - .55, .02):
            n = 5; v = [(sx * (W - .01 - .05 * (i % 2)), y0 + .5 * i / n, zz) for zz in (.1, 2.7) for i in range(n + 1)]; f = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]; u = [[(v[t][1], v[t][2]) for t in g] for g in f]; b.add(v, f, u, silk, True, M); b.add(v, [g[::-1] for g in f], [w[::-1] for w in u], silk, True, M)
    [strip(b, M, -W - .06, W + .06, 2.5, .22, LA, GILT, -.07, sg) for sg in (-1,)]; s.put(b, id, 'panel', 'wood', [mbox(M, (0, L / 2, .37), (W, L / 2, .37))], inner=True, hp=60)
def goldchair(s, id, x, y, z, rz=0, silk='silkrose', tip=0):
    """Chair with a golden frame and silk; chairs all have the same measures, so that people can push them over."""
    b = MB(); M = T(x, y, z + (.19 if tip else 0), rz=rz) @ T(rx=tip); [b.tube([(sx * .20, sy * .19, 0), (sx * .17, sy * .16, .22), (sx * .19, sy * .18, .42)], [.018, .022, .026], 'giltpl', 5, caps=False, M=M) for sx in (-1, 1) for sy in (-1, 1)]; pillow(b, -.22, .22, -.21, .21, .41, .09, M=M, n=4, seed=2, mat=silk); ybox(b, -.22, .22, -.21, .21, .37, .43, 'giltpl', M); C = M @ T(0, .20, .66) @ T(rx=-8); N = 12; o = [(math.cos(i * 6.2832 / N) * .20, 0, math.sin(i * 6.2832 / N) * .25) for i in range(N)]; b.tube([(*p,) for p in o + o[:1]], .02, 'giltpl', 5, caps=False, M=C)
    for sg in (-1, 1): w = [(p[0] * .95, sg * .012, p[2] * .95) for p in o]; b.add(w, [tuple(range(N)) if sg < 0 else tuple(range(N))[::-1]], [[(p[0], p[2]) for p in (w if sg < 0 else w[::-1])]], silk, False, C)
    [b.tube([(sx * .17, .19, .42), (sx * .13, .20, .50)], .016, 'giltpl', 5, caps=False, M=M) for sx in (-1, 1)]; s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .25), (.19, .19, .25))], inner=True, hp=6)
def longtable(s, id, x, y, z, L=5.4, w=1.3, rz=0, cloth_=True):
    b = MB(); M = T(x, y, z, rz=rz); ybox(b, -L / 2, L / 2, -w / 2, w / 2, .70, .77, 'palbrown', M); [b.lathe([(.05, 0), (.05, .08), (.035, .14), (.08, .34), (.05, .58), (.07, .70)], 'palbrown', 8, M @ T(a, c)) for a in (-L / 2 + .2, 0, L / 2 - .2) for c in (-w / 2 + .14, w / 2 - .14)]
    if cloth_: X, Y = L / 2 + .02, w / 2 + .02; n = 12; quad(b, [(-X, -Y, .778), (X, -Y, .778), (X, Y, .778), (-X, Y, .778)], 'dustsheet', M); [quad(b, [(-X + 2 * X * i / n, sg * (Y + .05 * (i % 2)), .42 + .05 * (i % 2)), (-X + 2 * X * (i + 1) / n, sg * (Y + .05 * ((i + 1) % 2)), .42 + .05 * ((i + 1) % 2)), (-X + 2 * X * (i + 1) / n, sg * Y, .778), (-X + 2 * X * i / n, sg * Y, .778)][::-sg], 'dustsheet', M, cell=9) for i in range(n) for sg in (-1, 1)]
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .385), (L / 2, w / 2, .385))], inner=True, hp=90)
