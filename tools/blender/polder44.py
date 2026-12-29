"""Holland in April 1945: windmill, bulb shed, glasshouses, farm, lock, bridges and what stands about in the fields. Places in the models: x = east, y = north, turned like that they stand on the map.
Run: FF_SUMMER=1 tools/blender/build.sh polder44.py molen ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hanhai import *
import cangku as ck
from teras import strut, along, heap, pane
from kitcity import rail, papersheap, ybox, inwall, moulding, column
from suzhou import treads, boards
TAN = math.tan(rad(22.5))
def reling(s, id, runs, h=1.0, mat='molenwit', hp=30, step=1.5, w=.08, low=True, boards=False):
    """Wooden railing along lists of points: posts, a broad hand rail, a rail below."""
    b = MB(); B = []
    for pts in runs:
        for p, r in zip(pts, pts[1:]):
            L = math.dist(p, r); n = max(1, round(L / step)); up = lambda k: ((p[0], p[1], p[2] + k), (r[0], r[1], r[2] + k)); strut(b, *up(h), w * 1.3, w * .7, mat); [strut(b, *up(k), .035, .205, mat) for k in (.28, .50, .72)] if boards else strut(b, *up(.62), w * .5, w * .9, mat)
            for i in range(n + 1): c = tuple(p[k] + (r[k] - p[k]) * i / n for k in range(3)); b.box((c[0], c[1], c[2] + h / 2), (w, w, h), mat)
            if boards: B.append(mbox(along(*up(.50)), (L / 2, 0, 0), (L / 2, .03, .33)))
            for k in (h, .62): B.append(mbox(along(*up(k)), (L / 2, 0, 0), (L / 2, .04, .05)))
    s.put(b, id, 'window', 'wood', B, hp=hp)
def octa(b, B, z0, z1, a0, a1, th, holes, out, inn, rev='wood', cell=1.3, zs=()):
    """Eight walls that may lean inward: apothem a0 at z0, a1 at z1. holes[degrees] = [(u0, u1, from, to)] seen from outside, left to right."""
    ap = lambda z: a0 + (a1 - a0) * (z - z0) / (z1 - z0); lean = math.degrees(math.atan2(a0 - a1, z1 - z0))
    for deg in range(0, 360, 45):
        F = T(rz=deg + 90); H = holes.get(deg, []); us = sorted({None, *[v for h in H for v in h[:2]]}, key=lambda v: -99 if v is None else v)[1:]; E = [None, *us, None]; o = lambda u, z, sg: (u if u is not None else sg * ap(z) * TAN, -ap(z), z); n = lambda u, z, sg: (u if u is not None else sg * (ap(z) - th) * TAN, -ap(z) + th, z)
        for a, e in zip(E, E[1:]):
            m = ((a if a is not None else -2) + (e if e is not None else 2)) / 2; zz = sorted({z0, z1, *[z for z in zs if z0 < z < z1], *[v for h in H for v in h[2:] if z0 < v < z1]}); k = [zz[0]]
            for q in zz[1:]: c = max(1, round((q - k[-1]) / cell)); s_ = k[-1]; k += [s_ + (q - s_) * i / c for i in range(1, c + 1)]
            for c, d in zip(k, k[1:]):
                mid = (c + d) / 2
                if any(h[0] < m < h[1] and h[2] < mid < h[3] for h in H): continue
                P = [o(a, c, -1), o(e, c, 1), o(e, d, 1), o(a, d, -1)]; mo = out(mid) if callable(out) else out; mi = inn(mid) if callable(inn) else inn; quad(b, P, mo, F, [(p[2], p[0]) if mo.startswith('riet') else (p[0], p[2]) for p in P], cell=9); P = [n(e, c, 1), n(a, c, -1), n(a, d, -1), n(e, d, 1)]; quad(b, P, mi, F, [(p[0], p[2]) for p in P], cell=9)
            for h0, h1 in _runs(zz, H, m):
                c = h0
                while c < h1 - .01: d = min(h1, c + 2.6); mid = (c + d) / 2; u0, u1 = a if a is not None else -ap(mid) * TAN, e if e is not None else ap(mid) * TAN; B.append(mbox(F @ T((u0 + u1) / 2, -ap(mid) + th / 2, mid) @ T(rx=-lean), (0, 0, 0), ((u1 - u0) / 2, th / 2, (d - c) / 2))); c = d
        for u0, u1, c, d in H:
            c > z0 + .01 and quad(b, [o(u0, c, 0), o(u1, c, 0), n(u1, c, 0), n(u0, c, 0)], rev, F, cell=9); d < z1 - .01 and quad(b, [n(u0, d, 0), n(u1, d, 0), o(u1, d, 0), o(u0, d, 0)], rev, F, cell=9); quad(b, [o(u0, c, 0), n(u0, c, 0), n(u0, d, 0), o(u0, d, 0)], rev, F, cell=9); quad(b, [n(u1, c, 0), o(u1, c, 0), o(u1, d, 0), n(u1, d, 0)], rev, F, cell=9)
def _runs(zz, H, m):
    r = []
    for c, d in zip(zz, zz[1:]):
        if any(h[0] < m < h[1] and h[2] < (c + d) / 2 < h[3] for h in H): continue
        if r and abs(r[-1][1] - c) < .01: r[-1][1] = d
        else: r.append([c, d])
    return r
def ring8(r0, r1, z0, z1): return [[((r1 if k else r0) / math.cos(rad(22.5)) * math.cos(rad(22.5 + 45 * i)), (r1 if k else r0) / math.cos(rad(22.5)) * math.sin(rad(22.5 + 45 * i)), z1 if k else z0) for i in range(8)] for k in (0, 1)]
def octdeck(b, B, ra, z, th, hole, top, under, n=6):
    """Eight-sided floor with one rectangular hole (x0, x1, y0, y1)."""
    from kitcity import clip, area
    xs = sorted({-ra, ra, hole[0], hole[1], *[-ra + 2 * ra * i / n for i in range(1, n)]}); ys = sorted({-ra, ra, hole[2], hole[3], *[-ra + 2 * ra * i / n for i in range(1, n)]})
    for a, e in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            if hole[0] < (a + e) / 2 < hole[1] and hole[2] < (c + d) / 2 < hole[3]: continue
            Q = [(a, c), (e, c), (e, d), (a, d)]
            for k in range(8): an = rad(45 * k); Q = clip(Q, math.cos(an), math.sin(an), ra) if len(Q) > 2 else Q
            if len(Q) < 3 or area(Q) < .01: continue
            N = len(Q); b.add([(x, y, z) for x, y in Q], [tuple(range(N))], [[(y, x) for x, y in Q]], top); b.add([(x, y, z - th) for x, y in Q[::-1]], [tuple(range(N))], [[(y, x) for x, y in Q[::-1]]], under); X = [x for x, _ in Q]; Y = [y for _, y in Q]; B.append(box((min(X) + max(X)) / 2, (min(Y) + max(Y)) / 2, z - th / 2, (max(X) - min(X)) / 2, (max(Y) - min(Y)) / 2, th / 2))
    a, e, c, d = hole
    for p, q in (((e, c), (a, c)), ((e, d), (e, c)), ((a, d), (e, d)), ((a, c), (a, d))): quad(b, [(*p, z - th), (*q, z - th), (*q, z), (*p, z)][::-1], 'wood', cell=9)
def wing(b, B, M, R, cloth, q, cut=None):
    """One sail: M's z runs out along the stock, x to the lattice side, -y to the wind. cut = where a shell took it off."""
    L = cut or R; b.box((0, 0, L / 2), (.30, .26, L), 'molenrood', M=M); B.append(mbox(M, (0, 0, L / 2), (.15, .13, L / 2))); W = 1.95; z0 = 1.9; P = lambda z: T(rz=16 - 12 * z / R)
    if cut:
        for k in range(5): b.box((q.uniform(-.1, .1), q.uniform(-.08, .08), L + q.uniform(.1, .5)), (.05, .05, q.uniform(.5, 1.1)), 'splinter', r=(q.uniform(-9, 9), q.uniform(-9, 9), 0), M=M)
    n = int((min(L - .25, R - .1) - z0) / .42)
    for i in range(n + 1):
        z = z0 + i * .42
        if cut and i > n - 4 and q.random() < .5: continue
        b.box((W / 2 - .2, 0, 0), (W + .4 if not (cut and i > n - 5) else W * q.uniform(.4, .9), .035, .06), 'molenwit', M=M @ T(0, -.02, z) @ P(z))
    for x in (.62, 1.28, W): ze = min(L - .3, z0 + n * .42); [b.box((x, 0, 0), (.05, .045, (ze - z0) / 4 + .03), 'molenwit', M=M @ T(0, -.02, z0 + (ze - z0) * (k + .5) / 4) @ P(z0 + (ze - z0) * (k + .5) / 4)) for k in range(4)]
    m = 5; ze = min(L, R - .1) - .1
    for k in range(m): a = z0 + (ze - z0) * k / m; e = z0 + (ze - z0) * (k + 1) / m; b.box((-.36, -.03, 0), (.40, .025, e - a - .02), 'molengroen', M=M @ T(0, 0, (a + e) / 2) @ P((a + e) / 2)); b.box((-.17, -.09, 0), (.05, .16, e - a), 'molengroen', M=M @ T(0, 0, (a + e) / 2) @ P((a + e) / 2))
    if cloth == 'on':
        for k in range(8):
            a = z0 + .1 + (ze - z0 - .3) * k / 8; e = z0 + .1 + (ze - z0 - .3) * (k + 1) / 8; sag = .05
            for x0, x1 in ((.14, .8), (.8, 1.4), (1.4, W)): pa, pe = M @ T(0, -.05, a) @ P(a), M @ T(0, -.05, e) @ P(e); V4 = [tuple(pa @ V((x0, 0, 0))), tuple(pa @ V((x1, 0, 0))), tuple(pe @ V((x1, 0, 0))), tuple(pe @ V((x0, 0, 0)))]; quad(b, V4, 'zeil', None, [(x0, a), (x1, a), (x1, e), (x0, e)], 9); quad(b, V4[::-1], 'zeil', None, [(x0, e), (x1, e), (x1, a), (x0, a)], 9)
    elif cloth: b.tube([(.26 + .03 * math.sin(k * 2.1), -.16, z0 + (ze - z0) * k / 9) for k in range(10)], [.05] + [.10 + .025 * math.sin(k * 1.7) for k in range(1, 9)] + [.05], 'zeil', 7, M=M); [b.tube([(.26 + .14 * math.cos(t * .9), -.16 + .14 * math.sin(t * .9), z0 + (ze - z0) * k / 6) for t in range(8)], .012, 'hay', 4, caps=False, M=M) for k in range(1, 6)]
def cap8(b, B, R, z, face, h=3.6):
    """Thatched cap like an upturned boat, front towards `face` (degrees)."""
    F = T(0, 0, z, 0, 0, face); rings = []; n = 14
    for i in range(9):
        t = i / 8; x = -R - .35 + (2 * R + .75) * t; w = (R + .12) * (1 - max(0, abs(t - .5) * 2 - .25) ** 2.4 * (.62 if t < .5 else .30)); top = h * (.62 + .30 * t + .16 * math.sin(t * math.pi)); rings.append([(x, w * math.cos(math.pi * k / n) * (1 if k not in (0, n) else 1), .05 + top * math.sin(math.pi * k / n) ** .72) for k in range(n + 1)])
    v = [p for r in rings for p in r]; m = n + 1; b.add(v, [(i * m + k, (i + 1) * m + k, (i + 1) * m + k + 1, i * m + k + 1) for i in range(8) for k in range(n)], [[(k * .32, i * .7), (k * .32, (i + 1) * .7), ((k + 1) * .32, (i + 1) * .7), ((k + 1) * .32, i * .7)] for i in range(8) for k in range(n)], 'riet', True, F)
    for r, o, mat in ((rings[0], 1, 'riet'), (rings[-1], -1, 'molengroen')): q = r[::o]; b.add(q, [tuple(range(m))], [[(p[2], p[1]) for p in q]], mat, False, F)
    f = rings[-1]; x = f[0][0] + .06; W = max(p[1] for p in f); b.add([(x, -W, .02), (x, W, .02), (x, W * .92, .85), (x, 0, 1.25), (x, -W * .92, .85)], [(0, 1, 2, 3, 4)], [[(0, 0), (2 * W, 0), (2 * W, .85), (W, 1.2), (0, .85)]], 'molenwit', False, F); b.box((x + .02, 0, .16), (.06, W * 1.7, .2), 'molenrood', M=F)
    for k in range(n): p, q = f[k], f[k + 1]; strut(b, tuple(F @ V((p[0] + .02, p[1] * 1.02, p[2]))), tuple(F @ V((q[0] + .02, q[1] * 1.02, q[2]))), .12, .16, 'molenwit')
    b.lathe([(R + .08, -.42), (R + .16, -.3), (R + .16, 0), (0, .06)], 'molenwit', 24, F); B.append(mbox(F, (0, 0, h * .42), (R * .95, R * .8, h * .46))); B.append(mbox(F, (0, 0, -.2), (R * .8, R * .8, .22)))
def tail(b, B, face, z, R, foot):
    """The long beams on the back of the cap with which the miller turns it, down to a winch on the stage. foot = (radius, height)."""
    F = T(rz=face + 180); y = foot[1]; r = foot[0]; strut(b, tuple(F @ V((R * .9, 0, z + 1.4))), tuple(F @ V((r, 0, y))), .28, .3, 'molenwit')
    for sg in (-1, 1): strut(b, tuple(F @ V((-R * .2, sg * R * 1.18, z + .35))), tuple(F @ V((r - .1, sg * .1, y + .5))), .15, .17, 'molenwit'); strut(b, tuple(F @ V((R * .62, sg * R * 1.05, z + .3))), tuple(F @ V((r - .3, sg * .1, y + 1.5))), .13, .15, 'molenwit')
    for x in (-R * .2, R * .62): b.box((x, 0, z + .32), (.24, R * (2.5 if x < 0 else 2.2), .26), 'molenwit', M=F)
    b.tube([(r + .05, -.5, y + .15), (r + .05, .5, y + .15)], .13, 'molenrood', 10, M=F); W = F @ T(r + .05, .52, y + .15)
    for k in range(8): a = math.pi * k / 4; b.box((.38 * math.cos(a), 0, .38 * math.sin(a)), (.07, .05, .8) if k % 4 == 2 else (.8, .05, .07) if k % 4 == 0 else (.07, .05, .8), 'molenrood', M=W, r=(0, 0, 0) if k % 2 == 0 else (0, 45 if k % 4 == 1 else -45, 0)) if k < 4 else None
    b.tube([(.72 * math.cos(math.pi * k / 8), 0, .72 * math.sin(math.pi * k / 8)) for k in range(17)], .035, 'molenrood', 6, caps=False, M=W); p, e = F @ V((R * .9, 0, z + 1.4)), F @ V((r, 0, y)); B.append(mbox(along(tuple(p), tuple(e)), (math.dist(p, e) / 2, 0, 0), (math.dist(p, e) / 2, .14, .15)))
def luik(s, id, M, x, w, z0, z1, mats=('molengroen', 'molenwit'), open_=165, y=0):
    """Pair of shutters in two colours, folded back beside an opening."""
    for sg in (-1, 1):
        b = MB(); H = M @ T(x + sg * w / 2, y - .03, 0, 0, 0, sg * open_ if sg > 0 else -open_ + 180 - 180); b.box((-sg * w / 4, 0, (z0 + z1) / 2), (w / 2, .035, z1 - z0), mats[0], M=H, grain=2); [b.box((-sg * w / 4, sg * 0 - .025, z), (w / 2 - .06, .03, .09), mats[1], M=H) for z in (z0 + .16, z1 - .16)]; s.put(b, f'{id}{"ab"[sg > 0]}', 'window', 'wood', [mbox(H, (-sg * w / 4, 0, (z0 + z1) / 2), (w / 4, .025, (z1 - z0) / 2))], ghost=True, hp=18)
def stones(b, B, x, y, z, r=.78):
    """A pair of millstones in its eight-sided wooden casing, with a hopper on top."""
    b.lathe([(r, z), (r, z + .46), (r * .98, z + .52), (.16, z + .54), (.16, z + .45)], 'oldcut', 8, T(x, y), smooth=False); [b.lathe([(r + .012, z + k), (r + .012, z + k + .05)], 'iron', 8, T(x, y), smooth=False) for k in (.08, .38)]
    for a in (45, 135, 225, 315): b.box((x + .5 * math.cos(rad(a)), y + .5 * math.sin(rad(a)), z + .74), (.06, .06, .46), 'wood')
    v = [(x + sx * h, y + sy * h, zz) for h, zz in ((.13, z + .72), (.42, z + 1.12)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; b.add(v, [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)] + [(4 + k, 4 + (k + 1) % 4, (k + 1) % 4, k) for k in range(4)], [[(0, 0), (.4, 0), (.8, .5), (0, .5)]] * 8, 'planks'); B.append(box(x, y, z + .27, r * .92, r * .92, .27)); B.append(box(x, y, z + .8, .4, .4, .32))
def sacks(b, B, x, y, z, seed, n=6):
    q = random.Random(seed); i = 0
    for lay in range(3):
        for k in range(max(0, 3 - lay)):
            if i >= n: break
            i += 1; b.sphere((x + (k - (2 - lay) / 2) * .52, y + q.uniform(-.04, .04), z + .15 + lay * .25), .3, 'sakki', 10, 6, scale=(.92, 1.25, .5))
    B.append(box(x, y, z + .3, .75, .34, .32))
STAGE, UP = 4.4, 7.9
def molen():
    """The big mill on the dike: brick foot, wooden stage round it, thatched body. Doors in the north and south, on the ground and on the stage; a second stair outside in the east."""
    s = Set('molen'); s.sky = .95; q = random.Random(11); GR, ST, TOP = 4.75, 4.35, 2.55; ap = lambda z: ST + (TOP - ST) * (z - STAGE) / (12.6 - STAGE)
    b = MB(); B = []; D = lambda w, z0, h: (-w / 2, w / 2, z0, z0 + h); G = {270: [D(1.7, 0, 2.5)], 90: [D(1.7, 0, 2.5)], 0: [D(1.0, 1.25, 1.3)], 180: [D(1.0, 1.25, 1.3)], 225: [D(.8, 1.35, 1.1)], 315: [D(.8, 1.35, 1.1)]}
    octa(b, B, -1.4, 0, GR + .1, GR + .02, .5, {}, 'geveld', 'geveld'); octa(b, B, 0, STAGE, GR, ST + .06, .42, G, lambda z: 'geveld' if z < .9 else 'gevel', lambda z: 'greenl' if z < 1.4 else 'whitel', 'whitel', zs=(.9, 1.4)); s.put(b, 'foot', 'fixed', 'brick', B)
    b = MB(); B = []; U = {270: [D(1.3, STAGE, 2.15)], 90: [D(1.3, STAGE, 2.15)], 45: [D(.72, 5.5, 1.0)], 225: [D(.72, 5.5, 1.0)], 135: [D(.72, 5.5, 1.0)], 0: [D(.8, 9.0, 1.05)], 180: [D(.8, 9.0, 1.05)], 90.0: 0}; U.pop(90.0, None); U[90] = [D(1.3, STAGE, 2.15), D(.8, 9.0, 1.05)]; U[270] = [D(1.3, STAGE, 2.15), D(.8, 9.0, 1.05)]
    octa(b, B, STAGE, 12.62, ST, TOP, .30, U, 'riet', lambda z: 'whitel' if z < 11.2 else 'planks', 'molenwit', zs=(6.4, 8, 9.6, 11.2))
    for z, h, m in ((STAGE - .02, .34, 'molengroen'), (12.3, .34, 'molenwit')):  # painted boards round the foot and the neck of the body
        for deg in range(0, 360, 45):
            F = T(rz=deg + 90); a0, a1 = ap(z) + .05, ap(z + h) + .05; W = [(-a0 * TAN, a0 * TAN)] if not (z < 5 and deg in (90, 270)) else [(-a0 * TAN, -.65), (.65, a0 * TAN)]
            for u0, u1 in W: quad(b, [(u0, -a0, z), (u1, -a0, z), (u1, -a1, z + h), (u0, -a1, z + h)], m, F, cell=9); quad(b, [(u0, -a1, z + h), (u1, -a1, z + h), (u1, -a1 + .08, z + h), (u0, -a1 + .08, z + h)], m, F, cell=9)
    s.put(b, 'body', 'fixed', 'wood', B)
    # frames, doors standing open, panes
    for deg in (90, 270):
        F = T(rz=deg + 90); b = MB(); [b.box((k * .82, -GR + .10, 1.27), (.12, .22, 2.55), 'molenwit', M=F) for k in (-1, 1)]; b.box((0, -GR + .10, 2.6), (1.9, .24, .16), 'molenwit', M=F); b.box((0, -GR + .02, 2.86), (1.5, .05, .34), 'molengroen', M=F); s.put(b, f'fr{deg}', 'fixed', 'wood', [mbox(F, (0, -GR + .1, 2.6), (.95, .12, .08))])
        for sg in (-1, 1): b = MB(); H = F @ T(sg * .84, -GR + .02, 0, 0, 0, sg * 128); b.box((-sg * .42, 0, 1.26), (.80, .05, 2.4), 'molengroen', M=H, grain=2); [b.box((-sg * .42, -.04 * 1, z), (.74, .03, .11), 'molenwit', M=H) for z in (.4, 2.1)]; s.put(b, f'dr{deg}{sg > 0:d}', 'door', 'wood', [mbox(H, (-sg * .42, 0, 1.26), (.40, .03, 1.2))], hp=70)
        b = MB(); H = F @ T(-.66, -ap(STAGE + 1) - .04, 0, 0, 0, -140); b.box((.32, 0, STAGE + 1.05), (.63, .045, 2.0), 'molengroen', M=H, grain=2); s.put(b, f'dt{deg}', 'door', 'wood', [mbox(H, (.32, 0, STAGE + 1.05), (.31, .03, 1.0))], hp=50); b = MB(); a0 = ap(STAGE + 1.05); lean = math.degrees(math.atan2(ST - TOP, 12.6 - STAGE)); [b.box((k * .68, 0, 0), (.1, .34, 2.2), 'molenwit', M=F @ T(0, -a0 + .13, STAGE + 1.07) @ T(rx=-lean)) for k in (-1, 1)]; b.box((0, 0, 1.12), (1.5, .4, .1), 'molenwit', M=F @ T(0, -a0 + .13, STAGE + 1.07) @ T(rx=-lean)); s.put(b, f'ft{deg}', 'fixed', 'wood', [mbox(F, (0, -ap(STAGE + 2.2) + .12, STAGE + 2.2), (.75, .15, .05))])
    lean = math.degrees(math.atan2(ST - TOP, 12.6 - STAGE)); W8 = [(d, *h, True) for d, hs in U.items() for h in hs if h[2] > STAGE + .5] + [(d, *h, False) for d, hs in G.items() for h in hs if h[2] > .5]
    for i, (d, u0, u1, z0, z1, hi) in enumerate(W8):
        F = T(rz=d + 90); z = (z0 + z1) / 2; a = ap(z) if hi else GR + (ST + .06 - GR) * z / STAGE; M = F @ T(0, -a + .1, z) @ T(rx=-(lean if hi else 4)); b = MB(); w, h = u1 - u0, z1 - z0; [b.box((k * (w / 2 - .03), 0, 0), (.07, .12, h), 'molenwit', M=M) for k in (-1, 1)]; [b.box((0, 0, k * (h / 2 - .03)), (w, .14, .07), 'molenwit', M=M) for k in (-1, 1)]; b.box((0, 0, 0), (.045, .07, h), 'molenwit', M=M); [b.box((0, 0, k * h), (w, .06, .04), 'molenwit', M=M) for k in (-.17, .17)]; s.put(b, f'wf{i}', 'fixed', 'wood', [mbox(M, (0, 0, -h / 2 + .03), (w / 2, .06, .03))])
        if q.random() < .5: b = MB(); quad(b, [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], 'glass', M, cell=9); s.put(b, f'wg{i}', 'window', 'glass', [mbox(M, (0, 0, 0), (w / 2, .02, h / 2))], ghost=True, hp=8)
        if hi: # thatch is cut back round the window: a little wooden hood
            b = MB(); b.box((0, -.16, h / 2 + .10), (w + .36, .44, .06), 'molengroen', M=M, r=(14, 0, 0)); [b.box((k * (w / 2 + .06), -.12, 0), (.05, .3, h + .16), 'molenwit', M=M) for k in (-1, 1)]; s.put(b, f'wh{i}', 'fixed', 'wood', [mbox(M, (0, -.16, h / 2 + .1), (w / 2 + .18, .2, .04))])
    # floors
    b = MB(); B = []; [b.add([(x, y, .06) for x, y, _ in r], [tuple(range(8))], [[(x, y) for x, y, _ in r]], 'gevely') for r in (ring8(4.35, 4.35, 0, 0)[0],)]; B.append(box(0, 0, -.2, 4.0, 4.0, .26)); s.put(b, 'ground', 'fixed', 'brick', B); h1, h2 = (-3.35, -2.25, -1.0, 1.5), (1.2, 2.66, -1.1, 1.95)
    b = MB(); B = []; octdeck(b, B, ST - .22, STAGE, .16, h1, 'floor', 'planks'); octdeck(b, B, ap(UP) - .24, UP, .14, h2, 'floor', 'planks'); octdeck(b, B, ap(11.2) - .24, 11.2, .12, (-.35, .35, -.35, .35), 'planks', 'planks', 2)
    for z, r in ((STAGE - .28, 3.9), (UP - .26, 3.2)): [b.box((x, 0, z), (.22, 2 * min(r, (r * 1.35 - abs(x))), .26), 'oldcut', grain=1) for x in (-1.75, 1.05)]
    s.put(b, 'floors', 'fixed', 'wood', B)
    # stairs: steep, as in every mill, with a rail
    for id, x0, x1, ya, yb, z0, z1, n in (('st1', -3.3, -2.3, -2.75, 1.5, .06, STAGE, 17), ('st2', 1.25, 2.6, 2.4, -1.1, STAGE, UP, 14), ('st3', 7.25, 8.25, -3.5, 1.0, 0, STAGE, 17)):
        b = MB(); B = []; h, r = (z1 - z0) / n, (yb - ya) / n
        for i in range(n): c = ya + (i + .5) * r, z0 + (i + 1) * h; b.box(((x0 + x1) / 2, c[0], c[1] - .025), (x1 - x0 - .08, abs(r) + .05, .05), 'oldcut'); B.append(box((x0 + x1) / 2, c[0], c[1] - .09, (x1 - x0) / 2, abs(r) / 2 + .01, .09))
        [strut(b, (x, ya, z0 + .02), (x, yb, z1 - .14), .06, .28, 'oldcut') for x in (x0 + .02, x1 - .02)]; s.put(b, id, 'fixed', 'wood', B); id != 'st2' and reling(s, id + 'r', [[(x, ya + r, z0 + 2 * h), (x, yb, z1)] for x in ((x1,) if id == 'st1' else () if id == 'st2' else (x0, x1))], .95, 'wood', w=.06, low=False)
    reling(s, 'hole', [[(-2.2, -1.0, STAGE), (-2.2, .9, STAGE)], [(-3.35, -1.05, STAGE), (-2.2, -1.05, STAGE)]], .95, 'wood', w=.06); reling(s, 'hole2', [[(1.15, 1.95, UP), (1.15, -.4, UP)], [(1.15, 2.0, UP), (2.6, 2.0, UP)]], .95, 'wood', w=.06)
    # stage: planks round the body on struts
    b = MB(); B = []; r0, r1 = ST + .02, 7.2
    for deg in range(0, 360, 45):
        F = T(rz=deg + 90); m = 9
        for i in range(m):
            t0, t1 = i / m, (i + 1) / m; zz = STAGE - .06 - .02 * (i % 2 == 0); P = [(-r1 * TAN + 2 * r1 * TAN * t0 + .008, -r1), (-r1 * TAN + 2 * r1 * TAN * t1 - .008, -r1), (-r0 * TAN + 2 * r0 * TAN * t1 - .008, -r0), (-r0 * TAN + 2 * r0 * TAN * t0 + .008, -r0)]; zt = STAGE - .008 * (i % 3); b.add([(x, y, zt) for x, y in P] + [(x, y, zt - .06) for x, y in P], [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3)], [[(p[1], p[0]) for p in P], [(p[1], p[0]) for p in P[::-1]], *[[(0, 0), (.5, 0), (.5, .06), (0, .06)]] * 3], 'oldcut', False, F)
        w = r1 * TAN; B.append(mbox(F, (0, -(r0 + r1) / 2, STAGE - .04), (r0 * TAN, (r1 - r0) / 2, .04))); [B.append(mbox(F @ T(sg * (r0 * TAN), -r0, STAGE - .04, 0, 0, sg * 22.5), (0, -(r1 - r0) / 2, 0), (.62, (r1 - r0) / 2 + .1, .04))) for sg in (-1, 1)]
        for r in (6.95, 5.6): strut(b, tuple(F @ V((-r * TAN, -r, STAGE - .16))), tuple(F @ V((r * TAN, -r, STAGE - .16))), .14, .18, 'molenwit')
        for u in (-1, 1): p = F @ V((u * ST * TAN * .98, -GR + .12, 2.0)); e = F @ V((u * 6.6 * TAN * .98, -6.7, STAGE - .2)); strut(b, tuple(p), tuple(e), .14, .16, 'molenwit') if u > 0 else None; u > 0 and strut(b, tuple(F @ V((u * ST * TAN, -ST, STAGE - .2))), tuple(F @ V((u * 7.1 * TAN, -7.1, STAGE - .2))), .14, .16, 'molenwit')
    b.box((7.72, 1.55, STAGE - .04), (1.12, 1.1, .08), 'oldcut'); B.append(box(7.72, 1.55, STAGE - .04, .58, .56, .04)); [b.box((x, 2.0, STAGE / 2 - .06), (.12, .12, STAGE - .1), 'molenwit') for x in (8.15,)]; s.put(b, 'stage', 'fixed', 'wood', B)
    C = [(7.1 / math.cos(rad(22.5)) * math.cos(rad(22.5 + 45 * k)), 7.1 / math.cos(rad(22.5)) * math.sin(rad(22.5 + 45 * k)), STAGE) for k in range(8)]; reling(s, 'rail', [[C[0], C[1]], [C[1], C[2]], [C[3], C[4]], [C[4], C[5]], [C[5], C[6]], [C[6], C[7]], [(7.1, 2.12, STAGE), C[0]], [C[7], (7.1, .9, STAGE)]], 1.0, 'molenwit'); reling(s, 'rail3', [[(8.25, 1.0, STAGE), (8.25, 2.1, STAGE), (7.15, 2.1, STAGE)]], 1.0, 'molenwit')
    b = MB(); B = []; p, e = C[2], C[3]; g = lambda t: tuple(p[k] + (e[k] - p[k]) * t for k in range(3)); strut(b, (*g(0)[:2], STAGE + 1), (*g(.38)[:2], STAGE + .86), .1, .06, 'splinter'); b.box((*g(0)[:2], STAGE + .5), (.08, .08, 1), 'molenwit'); b.box((*g(1)[:2], STAGE + .5), (.08, .08, 1), 'molenwit'); s.put(b, 'railb', 'window', 'wood', [box(*g(.18)[:2], STAGE + .93, .5, .05, .05)], ghost=True)  # shot away here
    # sandbags on the stage, looking over the fields
    b = MB(); B = []
    for sgn, deg in ((1, 270), (1, 225), (1, 315)):
        F = T(rz=deg + 90)
        for lay in range(3):
            for k in range(4 - lay % 2): x = -1.05 + k * .62 + (lay % 2) * .31; b.sphere((x, -6.72, STAGE + .1 + lay * .19), .34, 'sakki', 9, 6, scale=(1, .62, .36), M=F @ T(rz=0))
        B.append(mbox(F, (0, -6.72, STAGE + .29), (1.3, .22, .3)))
    s.put(b, 'bags', 'fixed', 'earth', B)
    # the works: shaft, wheels with wooden cogs, two pairs of stones, sacks
    b = MB(); B = []; b.lathe([(.26, 4.9), (.26, 14.2)], 'oldcut', 8, smooth=False); [b.lathe([(.28, z), (.28, z + .06)], 'iron', 8) for z in (5.2, 7.0, 9.6)]; B.append(box(0, 0, 8, .24, .24, 3.2)); b.box((0, 0, 4.76), (.8, .8, .3), 'oldcut', ch=.03); B.append(box(0, 0, 4.76, .4, .4, .16))
    def wheel(z, r, n, face='x'): b.lathe([(r - .16, z), (r, z), (r, z + .2), (r - .16, z + .2), (r - .16, z)], 'oldcut', 20, smooth=False); [b.box((0, 0, z + .1), (2 * r - .2, .16, .14), 'oldcut', r=(0, 0, a)) for a in (0, 90)]; [b.box(((r + .05) * math.cos(6.2832 * k / n), (r + .05) * math.sin(6.2832 * k / n), z + .1), (.14, .07, .1), 'cutwood', r=(0, 0, 360 * k / n)) for k in range(n)]
    wheel(7.1, 1.3, 40)
    for x, y in ((-1.0, -2.0), (-.6, 2.15)): stones(b, B, x, y, STAGE, .78); b.tube([(x * .82, y * .82, STAGE + 1.1), (x * .82, y * .82, 7.3)], .05, 'iron', 6); b.lathe([(.3, 7.08), (.3, 7.34)], 'oldcut', 10, T(x * .82, y * .82))
    s.put(b, 'works', 'fixed', 'wood', B, inner=True); b = MB(); B = []; sacks(b, B, 2.6, -2.35, .06, 3); sacks(b, B, 1.7, 3.2, .06, 5, 4); b.box((3.1, 1.2, .5), (1.1, 1.6, .9), 'planks', ch=.02); b.box((3.1, 1.2, .97), (1.2, 1.7, .05), 'oldcut'); B.append(box(3.1, 1.2, .52, .58, .83, .47)); sacks(b, B, -2.0, -1.7, UP, 8, 5); b.box((-1.2, 1.9, UP + .3), (.9, .6, .6), 'planks', ch=.02); B.append(box(-1.2, 1.9, UP + .3, .45, .3, .3)); s.put(b, 'stuff', 'fixed', 'wood', B, inner=True)
    # cap, shaft, sails, tail
    face = 235; b = MB(); B = []; cap8(b, B, TOP + .22, 12.62, face); tail(b, B, face, 12.62, TOP + .22, (6.5, 5.5)); s.put(b, 'cap', 'fixed', 'wood', B)
    b = MB(); B = []; H = T(rz=face) @ T(0, 0, 14.15) @ T(ry=-13); b.tube([(-1.5, 0, 0), (2.9, 0, 0)], .24, 'oldcut', 10, M=H); b.tube([(2.9, 0, 0), (4.15, 0, 0)], [.36, .30], 'iron', 10, M=H); N = H @ T(3.7, 0, 0) @ T(rz=90)  # x across, -y to the wind
    for k, c in enumerate(('furl', 'on', 'furl', None)): wing(b, B, N @ T(ry=45 + 90 * k) @ T(0, .16 * (k % 2) - .08, 0), 9.7, c, q, 5.6 if k == 3 else None)
    s.put(b, 'sails', 'fixed', 'wood', B); s.mark('lamp', 0, -1.6, 3.4); return s
# ------------------------------------------------------------------ walls of small hard bricks
def flank(b, B, M, L, z, rise, th, out, inn, n=8, hatch=None):
    """Triangle of a gable, L wide, on top of a wall of that depth. hatch = (x0, x1, height) stays open from the bottom."""
    top = lambda x: z + rise * (1 - abs(2 * x / L - 1)); xs = sorted({*[L * i / n for i in range(n + 1)], L / 2, *(hatch[:2] if hatch else ())})
    for a, e in zip(xs, xs[1:]):
        z0 = z + hatch[2] if hatch and hatch[0] <= (a + e) / 2 <= hatch[1] else z; P = [(a, z0), (e, z0), (e, top(e)), (a, top(a))]; P = [p for k, p in enumerate(P) if math.dist(p, P[k - 1]) > .01]
        b.add([(x, 0, h) for x, h in P], [tuple(range(len(P)))], [P], out, False, M); b.add([(x, th, h) for x, h in P[::-1]], [tuple(range(len(P)))], [P[::-1]], inn, False, M); m = (top(a) + top(e)) / 2; m > z0 + .05 and B.append(mbox(M, ((a + e) / 2, th / 2, (z0 + m) / 2), ((e - a) / 2, th / 2, (m - z0) / 2)))
    if hatch: a, e, h = hatch; quad(b, [(a, th, z + h), (e, th, z + h), (e, 0, z + h), (a, 0, z + h)], 'oldcut', M, cell=2); quad(b, [(a, 0, z), (a, th, z), (a, th, z + h), (a, 0, z + h)], out, M, cell=2); quad(b, [(e, th, z), (e, 0, z), (e, 0, z + h), (e, th, z + h)], out, M, cell=2)
def lijst(b, M, a, e, z, h=.12, d=.07, mat='molenwit'): b.box(((a + e) / 2, -d / 2, z), (e - a, d, h), mat, M=M)
def raam(s, id, M, x, w, z0, z1, th, q, n=(2, 3), whole=.6, frame='molenwit', sill='trimstone', deep=.12):
    """Window: white frame with bars set back in the wall, a sill of stone, what is left of the panes."""
    b = MB(); c, h = (z0 + z1) / 2, z1 - z0; [b.box((x + k * (w / 2 - .035), deep, c), (.07, .09, h), frame, M=M) for k in (-1, 1)]; [b.box((x, deep, z), (w - .14, .09, .07), frame, M=M) for z in (z0 + .035, z1 - .035)]; [b.box((x - w / 2 + w * i / n[0], deep, c), (.035, .05, h - .14), frame, M=M) for i in range(1, n[0])]; [b.box((x, deep, z0 + h * j / n[1]), (w - .14, .05, .035), frame, M=M) for j in range(1, n[1])]
    if sill: b.box((x, -.02, z0 - .035), (w + .12, .22, .07), sill, M=M)
    s.put(b, id, 'window', 'wood', [mbox(M, (x, deep, c), (w / 2, .03, h / 2))], ghost=True, hp=14); g = MB(); W, H = (w - .14) / n[0], (h - .14) / n[1]
    for i in range(n[0]):
        for j in range(n[1]):
            if q.random() < whole: a, e, c0, d = x - w / 2 + .07 + W * i, x - w / 2 + .07 + W * (i + 1), z0 + .07 + H * j, z0 + .07 + H * (j + 1); quad(g, [(a, deep, c0), (e, deep, c0), (e, deep, d), (a, deep, d)] if q.random() < .8 else [(a, deep, c0), (e, deep, c0), (a + (e - a) * .4, deep, c0 + (d - c0) * .5), (a, deep, d)], 'glass', M, cell=9)
    g.f and s.put(g, id + 'g', 'window', 'glass', [mbox(M, (x, deep, c), (w / 2, .015, h / 2))], ghost=True, hp=8)
def krat(b, x, y, z, rz=0, w=.75, d=.5, h=.24, fill=None, mat='planks', M=None):
    """Flat crate of slats as they use for bulbs, on four corner posts."""
    A = (M or I4) @ T(x, y, z, rz=rz)
    for sy in (-1, 1): b.box((0, sy * d / 2, h * .42), (w, .018, h * .6), mat, M=A); b.box((sy * w / 2, 0, h * .42), (.018, d, h * .6), mat, M=A); [b.box((sx * (w / 2 - .03), sy * (d / 2 - .03), h / 2), (.04, .04, h), 'wood', M=A) for sx in (-1, 1)]
    b.box((0, 0, .03), (w, d, .02), mat, M=A)
    if fill: grid(b, -w / 2 + .02, w / 2 - .02, -d / 2 + .02, d / 2 - .02, lambda X, Y: h * .62 + .03 * nz(X * 9 + x, Y * 9 + y), fill, 4, 3, M=A)
def stapel(b, B, x, y, z, rz, n, q, w=.75, d=.5, fill='bollen', tilt=1):
    M = T(x, y, z, rz=rz)
    for k in range(n):
        if k == n - 1: krat(b, 0, 0, k * .245, q.uniform(-4, 4) * tilt, w, d, fill=fill, M=M); continue
        A = M @ T(q.uniform(-.02, .02) * tilt, q.uniform(-.02, .02) * tilt, k * .245, rz=q.uniform(-3, 3) * tilt); b.box((0, 0, .10), (w, d, .16), 'planks', M=A); [b.box((sx * (w / 2 - .02), 0, .125), (.045, d + .012, .24), 'wood', M=A) for sx in (-1, 1)]
    B.append(mbox(M, (0, 0, n * .1225), (w / 2, d / 2, n * .1225)))
def rek(b, B, x, y, z, L, h, q, rz=90, d=.9, step=.30):
    """Rack for bulbs: posts and rails with trays one above the other."""
    M = T(x, y, z, rz=rz); n = max(1, round(L / 1.5)); m = int((h - .12) / step)
    for i in range(n + 1): [b.box((-L / 2 + L * i / n, sy * d / 2, h / 2), (.07, .07, h), 'oldcut', M=M) for sy in (-1, 1)]
    for j in range(m):
        c = .14 + j * step; [b.box((0, sy * (d / 2 - .01), c), (L, .03, .05), 'oldcut', M=M) for sy in (-1, 1)]
        for i in range(n):
            if q.random() < .10 + .05 * j: continue
            x0 = -L / 2 + L * (i + .5) / n; [b.box((x0, sy * (d / 2 - .04), c + .07), (L / n - .12, .02, .11), 'planks', M=M) for sy in (-1, 1)]; quad(b, [(x0 - L / n / 2 + .07, -d / 2 + .04, c + .1), (x0 + L / n / 2 - .07, -d / 2 + .04, c + .1), (x0 + L / n / 2 - .07, d / 2 - .04, c + .1), (x0 - L / n / 2 + .07, d / 2 - .04, c + .1)], 'bollen', M, cell=1); quad(b, [(x0 - L / n / 2 + .07, d / 2 - .04, c + .02), (x0 + L / n / 2 - .07, d / 2 - .04, c + .02), (x0 + L / n / 2 - .07, -d / 2 + .04, c + .02), (x0 - L / n / 2 + .07, -d / 2 + .04, c + .02)], 'planks', M, cell=1)
    B.append(mbox(M, (0, 0, h / 2), (L / 2 + .03, d / 2 + .02, h / 2)))
def mand(b, x, y, z, r=.3, h=.34, fill='bollen', M=None):
    A = (M or I4) @ T(x, y, z); b.lathe([(r * .74, 0), (r * .92, h * .6), (r, h), (r * .94, h), (r * .86, h * .7)], 'punos', 14, A); b.lathe([(r * .9, h * .8), (r * .5, h * .95), (0, h * 1.0)], fill, 12, A); b.tube([(-r, 0, h), (-r * .8, 0, h + .16), (0, 0, h + .24), (r * .8, 0, h + .16), (r, 0, h)], .016, 'punos', 5, caps=False, M=A)
def flight(s, id, M, w, rise, n, run, rails=(), mat='oldcut', hp=60, boards=False, cut=0):
    """Open wooden stair rising along +y of M; rails = the sides (-1, 1) that have one."""
    b = MB(); B = []; h = rise / n
    for i in range(n): b.box((0, (i + .5) * run, (i + 1) * h - .025), (w - .06, run + .04, .05), mat, M=M); B.append(mbox(M, (0, (i + .5) * run, (i + 1) * h - .1), (w / 2, run / 2 + .01, .1)))
    [strut(b, (x, 0, h * .3), (x, n * run, rise - .12), .06, .27, mat, M) for x in (-w / 2, w / 2)]; s.put(b, id, 'fixed', 'wood', B)
    if rails: reling(s, id + 'r', [[tuple(M @ V((k * w / 2, run, 2 * h))), tuple(M @ V((k * w / 2, (n - cut) * run, rise - cut * h)))] for k in rails], .95, mat, w=.06, low=False, hp=hp, boards=boards)
SW, SD, SF, SU, SE_ = 28.0, 14.0, .12, 4.1, 7.5
def bollenschuur():
    """Shed for flower bulbs, 28 x 14 m, two floors: tall double shutters in every bay, sorting tables below, racks full of trays above. Doors on all sides; a door upstairs in the south from which a plank bridge leads to the old dike."""
    s = Set('bollenschuur'); s.sky = .95; q = random.Random(21); th = .36; HX, HY = SW / 2, SD / 2; S = dict(zip('seno', sides(SW, SD))); BX = [-12.25 + 3.5 * k for k in range(8)]; BY = [-5.25, -1.75, 1.75, 5.25]; U = {'s': lambda p: p + HX, 'n': lambda p: HX - p, 'e': lambda p: p + HY, 'o': lambda p: HY - p}
    DR = {'s': {-1.75: (3.0, 3.1), 8.75: (1.2, 2.3)}, 'n': {-5.25: (3.0, 3.1), 5.25: (3.0, 3.1)}, 'e': {-1.75: (2.4, 3.0)}, 'o': {1.75: (2.4, 3.0)}}; UD = {'s': {1.75: (1.5, 2.2)}, 'n': {1.75: (1.8, 2.3)}}; WG, WU = (1.05, 2.95), (SU + .75, SU + 2.55); G = []
    for d in 'seno':
        M, L, u = S[d], SW if d in 'sn' else SD, U[d]; b = MB(); B = []; bays = BX if d in 'sn' else BY; o0 = {p: DR[d].get(p) for p in bays}; o1 = {p: UD.get(d, {}).get(p) for p in bays}
        h0 = [(u(p) - v[0] / 2, u(p) + v[0] / 2, SF, SF + v[1]) if v else (u(p) - .75, u(p) + .75, *WG) for p, v in o0.items()]; h1 = [(u(p) - v[0] / 2, u(p) + v[0] / 2, SU, SU + v[1]) if v else (u(p) - .75, u(p) + .75, *WU) for p, v in o1.items()]
        ck.wallh(b, B, M, L, -.9, .55, [h for h in h0 if h[2] < .5], 'geveld', None, th, 1.6, 'trimstone'); ck.wallh(b, B, M, L, .55, SU - .04, [(a, e, max(c, .55), f) for a, e, c, f in h0], 'gevel', lambda c, e: [(m, p, r) for m, p, r in (('greenl', c, min(e, 1.5)), ('whitel', max(c, 1.5), e)) if r - p > .01], th, 1.6, 'trimstone'); ck.wallh(b, B, M, L, SU - .04, SE_, h1, 'gevel', 'whitel', th, 1.6, 'trimstone'); ck.wallh(b, [], M, L, 0, .55, [h for h in h0 if h[2] < .5], None, 'greenl', th, 1.6)
        for x in [0, *[(k + 1) * 3.5 for k in range(len(bays) - 1)], L]:  # pilasters between the bays, a band of white stone at the floor
            a, e = max(x - .24, -.09 if d in 'sn' else 0), min(x + .24, L + (.09 if d in 'sn' else 0)); b.box(((a + e) / 2, -.045, (SE_ - .55) / 2 + .02), (e - a, .09, SE_ - .59), 'gevelr', M=M); b.box(((a + e) / 2, -.05, -.18), (e - a + .02, .1, 1.0), 'geveld', M=M) if not any(h[0] < x < h[1] for h in h0) else None
        for k in range(len(bays)): a, e = k * 3.5 + .24, (k + 1) * 3.5 - .24; b.box(((a + e) / 2, -.02, SU - .12), (e - a, .05, .16), 'trimstone', M=M); b.box(((a + e) / 2, -.03, SE_ - .72), (e - a, .06, .14), 'gevelr', M=M)
        b.box((L / 2, -.06, SE_ - .38), (L + (.24 if d in 'sn' else -.02), .13, .24), 'molenwit', M=M); s.put(b, 'w' + d, 'fixed', 'brick', B)
        for k, (p, v) in enumerate([*o0.items(), *[(p, v) for p, v in o1.items()]]):
            up = k >= len(bays); x = u(p); id = f'{d}{k}'; z0, z1 = WU if up else WG
            if v:
                z = SU if up else SF; b = MB(); [b.box((x + sg * (v[0] / 2 - .05), .1, z + v[1] / 2), (.1, .14, v[1]), 'molenwit', M=M) for sg in (-1, 1)]; b.box((x, .1, z + v[1] - .06), (v[0] - .2, .14, .12), 'molenwit', M=M); s.put(b, 'dk' + id, 'fixed', 'wood', [mbox(M, (x, .1, z + v[1] - .06), (v[0] / 2, .07, .06))])
                for sg in ((-1, 1) if v[0] > 1.3 else (1,)):
                    w = v[0] / 2 if v[0] > 1.3 else v[0]; H = M @ T(x + sg * v[0] / 2, -.10, 0, 0, 0, sg * (118 if not up else 160)); b = MB(); b.box((-sg * w / 2, 0, z + v[1] / 2), (w - .04, .05, v[1] - .06), 'molengroen', M=H, grain=2); [b.box((-sg * w / 2, .035, z + h), (w - .1, .03, .13), 'molenwit', M=H) for h in (.35, v[1] - .35)]; strut(b, tuple(H @ V((-sg * .12, .04, z + .42))), tuple(H @ V((-sg * (w - .12), .04, z + v[1] - .42))), .12, .03, 'molenwit') if v[0] > 2 else None; s.put(b, f'dl{id}{sg > 0:d}', 'door', 'wood', [mbox(H, (-sg * w / 2, 0, z + v[1] / 2), (w / 2, .03, v[1] / 2))], hp=70)
                continue
            r = q.random()
            if r < .24: b = MB(); b.box((x, .05, (z0 + z1) / 2), (1.5, .05, z1 - z0), 'molengroen', M=M, grain=2); [b.box((x + sg * .375, .015, z), (.66, .03, .09), 'molenwit', M=M) for sg in (-1, 1) for z in (z0 + .22, (z0 + z1) / 2, z1 - .22)]; b.box((x, .018, (z0 + z1) / 2), (.05, .03, z1 - z0), 'molenwit', M=M); s.put(b, 'sh' + id, 'window', 'wood', [mbox(M, (x, .05, (z0 + z1) / 2), (.75, .03, (z1 - z0) / 2))], hp=34)
            else: raam(s, 'r' + id, M, x, 1.5, z0, z1, th, q, (3, 4), .5); luik(s, 'l' + id, M, x, 1.62, z0, z1, open_=172 if r < .8 else 128, y=-.03)
        b = MB(); [b.box((u(p), -.06, z), (1.8, .16, .1), 'trimstone', M=M) for p in bays for z in ([WG[0] - .05] if not o0[p] else []) + ([WU[0] - .05] if not o1[p] else [])]; b.f and s.put(b, 'sl' + d, 'fixed', 'stone', [mbox(M, (L / 2, -.06, WG[0] - .05), (.05, .04, .04))])
    # gables: a round window drawn in white, the hoist over the northern door
    P = 24; rise = HY * math.tan(rad(P))
    for d in 'eo': b = MB(); B = []; flank(b, B, S[d], SD, SE_ - .02, rise, th, 'gevel', 'whitel', 10); M = S[d]; b.lathe([(.62, -.05), (.75, -.05), (.75, .02), (.62, .02)], 'trimstone', 20, M @ T(HY, 0, SE_ + 1.25), axis='Y'); b.lathe([(0, .0), (.62, .0)][::-1], 'dark', 20, M @ T(HY, -.012, SE_ + 1.25), axis='Y'); [b.box((HY, -.03, SE_ + 1.25), (1.24 if k else .05, .03, .05 if k else 1.24), 'molenwit', M=M) for k in (0, 1)]; s.put(b, 'g' + d, 'fixed', 'brick', B)
    tile_roof(s, SW, SD, SE_, P, .55, .3, 8, 3, 'tiles', 'planks', 'molenwit', hp=90); b = MB(); b.box((1.75, HY + .7, SE_ - .95), (.2, 1.9, .26), 'oldcut'); b.lathe([(.16, -.05), (.18, 0), (.16, .05)], 'iron', 12, T(1.75, HY + 1.35, SE_ - 1.2, ry=90)); b.tube([(1.75, HY + 1.18, SE_ - 1.2), (1.75, HY + 1.18, 3.2)], .015, 'hay', 4); b.tube([(1.75, HY + 1.18, 3.2), (1.75, HY + 1.18, 3.05), (1.83, HY + 1.18, 2.95), (1.75, HY + 1.18, 2.88)], .02, 'iron', 5); s.put(b, 'hijs', 'fixed', 'wood', [box(1.75, HY + .7, SE_ - .95, .1, .95, .13)])
    # trusses, posts, the upper floor
    b = MB(); B = []; t = math.tan(rad(P))
    for x in [-10.5 + 3.5 * k for k in range(7)]:
        for y in (-2.4, 2.4): b.box((x, y, (SF + SU) / 2 - .1), (.2, .2, SU - SF - .2), 'oldcut'); b.box((x, y, (SU + SE_) / 2 + .35), (.17, .17, SE_ - SU + .7), 'oldcut'); B += [box(x, y, SU / 2, .1, .1, SU / 2), box(x, y, (SU + SE_) / 2 + .3, .09, .09, (SE_ - SU) / 2 + .3)]; [strut(b, (x, y, SU - 1.0), (x, y + sg * .75, SU - .3), .1, .12, 'oldcut') for sg in (-1, 1)]
        b.box((x, 0, SU - .24), (.2, SD - .7, .26), 'oldcut'); b.box((x, 0, SE_ - .1), (.16, SD - .7, .22), 'oldcut'); B.append(box(x, 0, SE_ - .1, .08, HY - .35, .11)); [strut(b, (x, sg * (HY - .4), SE_ + .02), (x, sg * .05, SE_ + rise - .28), .14, .18, 'oldcut') for sg in (-1, 1)]; b.box((x, 0, SE_ + rise / 2 - .1), (.12, .12, rise - .3), 'oldcut')
    H1, H2, H3 = (-12.4, -7.3, 5.25, 6.65), (7.3, 12.4, -6.65, -5.25), (-.6, 1.6, -1.1, 1.1); s.put(b, 'balken', 'fixed', 'wood', B); b = MB(); B = []; ck.floor_(b, B, -HX + th - .02, HX - th + .02, -HY + th - .02, HY - th + .02, SU, [H1, H2, H3], 'planks', 'planks', .11, 1.6); s.put(b, 'vloer', 'fixed', 'wood', B); b = MB(); B = []; ck.floor_(b, B, -HX + th - .02, HX - th + .02, -HY + th - .02, HY - th + .02, SF, [], lambda x, y: 'gevely' if abs(y) < 2.4 else 'renderdark', None, .3, 1.6); s.put(b, 'grond', 'fixed', 'brick', B)
    for (x0, x1, y0, y1), sg, id in ((H1, -1, 'ta'), (H2, 1, 'tb')): flight(s, id, T(-7.45 if sg < 0 else 7.45, (y0 + y1) / 2, SF, rz=90 if sg < 0 else -90), 1.15, SU - SF, 16, .30, (1,) if sg < 0 else (1,))
    reling(s, 'h1', [[(-12.2, 5.2, SU), (-7.25, 5.2, SU), (-7.25, 6.6, SU)]][:1], .95, 'oldcut', w=.06); reling(s, 'h2', [[(12.2, -5.2, SU), (7.25, -5.2, SU), (7.25, -6.6, SU)]], .95, 'oldcut', w=.06); reling(s, 'h3', [[(-.65, -1.15, SU), (1.65, -1.15, SU), (1.65, 1.15, SU)], [(-.65, 1.15, SU), (-.65, -1.15, SU)]], .95, 'oldcut', w=.06)
    # downstairs: sorting tables with riddles, stacks of crates, baskets, a rack that hides the stair
    b = MB(); B = []
    for x, y, rz in ((-6.6, 0, 0), (6.4, .4, 0), (-10.9, -1.6, 90)):
        A = T(x, y, SF, rz=rz); b.box((0, 0, .86), (3.6, 1.0, .05), 'planks', M=A); [b.box((0, sy * .5, .95), (3.6, .03, .16), 'planks', M=A) for sy in (-1, 1)]; [b.box((sx * 1.65, sy * .42, .42), (.09, .09, .84), 'oldcut', M=A) for sx in (-1, 0, 1) for sy in (-1, 1)]; quad(b, [(-1.7, -.46, .925), (.5, -.46, .925), (.5, .46, .925), (-1.7, .46, .925)], 'bollen', A, cell=.8); B.append(mbox(A, (0, 0, .52), (1.8, .52, .52))); b.box((1.1, 0, 1.06), (.8, .8, .1), 'cutwood', M=A, r=(5, 0, 4))
    s.put(b, 'tafels', 'fixed', 'wood', B, inner=True); b = MB(); B = []
    for x, y, n, rz in ((-3.6, -5.2, 6, 0), (-4.45, -5.25, 5, 2), (-3.7, -4.5, 3, 8), (3.2, 5.6, 7, 0), (2.35, 5.6, 6, 1), (2.8, 4.95, 4, -5), (11.9, 3.4, 6, 90), (11.9, 4.3, 7, 90), (11.2, 4.2, 4, 80), (-12.6, -4.8, 7, 90), (-12.6, -3.9, 5, 88), (3.0, -5.7, 6, 0), (3.85, -5.7, 4, 0), (-1.2, 5.3, 5, 10), (9.6, -1.6, 5, 0), (9.6, -2.2, 3, 5), (-9.2, 3.2, 5, 90)): stapel(b, B, x, y, SF, rz, n, q)
    for x, y in ((-8.9, 1.6), (-4.2, 1.4), (4.1, -1.0), (8.6, 1.9), (0.6, 5.7)): mand(b, x, y, SF); B.append(box(x, y, SF + .2, .22, .22, .2))
    s.put(b, 'kratten', 'fixed', 'wood', B, inner=True); b = MB(); B = []; rek(b, B, 9.4, 4.9, SF, 3.0, 2.3, q); rek(b, B, -8.9, -4.6, SF, 3.0, 2.3, q); s.put(b, 'rek0', 'fixed', 'wood', B, inner=True)
    # upstairs: racks in rows with aisles between them
    b = MB(); B = []; [rek(b, B, x, y, SU, L, 2.1, q) for x, y, L in ((-10.6, -3.0, 4.5), (-8.0, -3.4, 4.5), (-5.2, -3.0, 4.5), (-5.0, 3.6, 4.5), (-2.4, 4.2, 3.0), (4.6, 3.4, 4.5), (7.2, 3.6, 4.5), (9.9, 3.2, 4.5), (4.9, -3.6, 3.0), (-2.4, -4.9, 3.0))]; s.put(b, 'rek1', 'fixed', 'wood', B, inner=True)
    b = MB(); B = []; [stapel(b, B, x, y, SU, rz, n, q) for x, y, n, rz in ((12.6, 1.4, 5, 90), (12.6, .5, 4, 88), (-12.9, 1.2, 5, 90), (3.5, .2, 3, 20), (-6.8, .6, 4, 0), (7.4, -1.9, 4, 90))]; mand(b, 2.9, -2.0, SU); B.append(box(2.9, -2.0, SU + .2, .22, .22, .2)); sacks(b, B, 11.0, -3.6, SU, 4); s.put(b, 'kratten1', 'fixed', 'wood', B, inner=True)
    b = MB(); [b.box((x, y, SU - .75), (.5, .5, .02), 'enamel') if 0 else b.lathe([(.2, 0), (.06, .12), (.03, .2)], 'enamel', 14, T(x, y, SU - .85)) for x, y in ((-6.6, 0), (6.4, .4), (0, -4.2))]; [b.tube([(x, y, SU - .66), (x, y, SU - .36)], .008, 'iron', 4) for x, y in ((-6.6, 0), (6.4, .4), (0, -4.2))]; s.put(b, 'lampen', 'window', 'tin', [box(-6.6, 0, SU - .8, .2, .2, .08)], ghost=True); [s.mark('lamp', x, y, z) for x, y, z in ((-6.6, 0, SU - .95), (6.4, .4, SU - .95), (0, -4.2, SU - .95), (-8, 1.5, SE_), (6, -1, SE_))]
    # letters over the big door in the south: none, only a painted tulip
    M = S['s']; b = MB(); b.box((U['s'](-1.75), -.12, SF + 3.45), (2.6, .05, .42), 'molenwit', M=M); [b.box((U['s'](-1.75) + dx, -.155, SF + 3.45), (w, .02, h), m, M=M, r=(0, r, 0)) for dx, w, h, m, r in ((0, 2.45, .06, 'molengroen', 0), (-.9, .16, .22, 'molenrood', 45), (0, .16, .22, 'molengeel', 45), (.9, .16, .22, 'molenrood', 45))]; s.put(b, 'bord', 'window', 'wood', [mbox(M, (U['s'](-1.75), -.12, SF + 3.45), (1.3, .03, .2))], ghost=True, hp=20); return s
def loopbrug():
    """Plank bridge from the upper floor of the bulb shed down to the old dike, 15 m, on trestles; wagons run through under it. y = 0 at the shed, runs to the south."""
    s = Set('loopbrug', ground=False); b = MB(); B = []; L, z0, z1, w = 15.0, SU, 2.42, 1.5; q = random.Random(4); M = along((0, 0, z0), (0, -L, z1)); LL = math.hypot(L, z0 - z1); n = 62
    for i in range(n): b.box((LL * (i + .5) / n, q.uniform(-.03, .03), -.03 + q.uniform(-.004, .004)), (LL / n - .012, w + q.uniform(-.04, .06), .05), 'oldcut' if q.random() < .8 else 'cutwood', M=M, grain=1)
    [b.box((LL / 2, k * .55, -.15), (LL, .12, .2), 'oldcut', M=M, grain=0) for k in (-1, 1)]; B.append(mbox(M, (LL / 2, 0, -.05), (LL / 2, w / 2, .05)))
    for y, g in ((-2.4, 0), (-7.4, 0), (-11.6, 0)):
        z = z0 + (z1 - z0) * -y / L - .25; [strut(b, (k * .95, y, g - .5), (k * .5, y, z), .16, .16, 'oldcut') for k in (-1, 1)]; b.box((0, y, z), (1.6, .16, .16), 'oldcut'); strut(b, (-.85, y, .5), (.6, y, z - .3), .1, .08, 'oldcut'); B += [box(k * .72, y, z / 2 - .2, .16, .09, z / 2 + .2) for k in (-1, 1)]
    s.put(b, 'brug', 'fixed', 'wood', B); reling(s, 'rl', [[(k * .72, -.05, z0), (k * .72, -L, z1)] for k in (-1, 1)], 1.0, 'oldcut', step=1.9, w=.07); return s
def tulp(b, x, y, z, q, col, h=.36):
    """One tulip without pictures: two leaves, a stalk, a cup of six petals."""
    a = q.uniform(0, 6.28); h *= q.uniform(.85, 1.12); lx, ly = q.uniform(-.03, .03), q.uniform(-.03, .03)
    for k in (0, 1): c, s_ = math.cos(a + k * 2.7), math.sin(a + k * 2.7); P = [(x - s_ * .022, y + c * .022, z), (x + s_ * .022, y - c * .022, z), (x + c * .11 + s_ * .012, y + s_ * .11 - c * .012, z + h * .62), (x + c * .11 - s_ * .012, y + s_ * .11 + c * .012, z + h * .62)]; b.add(P, [(0, 1, 2, 3), (3, 2, 1, 0)], [[(0, 0), (.04, 0), (.04, .25), (0, .25)]] * 2, 'tulpblad')
    b.tube([(x, y, z), (x + lx, y + ly, z + h)], .006, 'tulpblad', 3, caps=False); b.lathe([(.006, h - .008), (.031, h + .02), (.022, h + .064), (.004, h + .04)], col, 5, T(x + lx, y + ly, z))
def kas_(name, seed, hurt):
    """Glasshouse of four bays, 12.8 x 18 m, on a low brick wall: thin white bars, panes in groups that break, beds and benches inside. hurt = (x, y, radius) where a shell came through."""
    s = Set(name); s.sky = .95; q = random.Random(seed); X, Y, G, R = 6.4, 9.0, 2.5, 3.3; far = lambda x, y: hurt and math.hypot(x - hurt[0], y - hurt[1]) < hurt[2] * q.uniform(.85, 1.1); DN, DE, w = -1.6, 0, .55; DW = .6
    b = MB(); B = []
    for M, L, d in zip(sides(2 * X, 2 * Y), (2 * X, 2 * Y, 2 * X, 2 * Y), 'seno'):
        c = {'s': DN + X, 'n': X - DN, 'e': Y, 'o': Y}[d]
        for a, e in ((0 if d in 'sn' else .22, c - DW), (c + DW, L - (0 if d in 'sn' else .22))): b.box(((a + e) / 2, .11, .1), (e - a, .22, 1.0), 'gevel', M=M); b.box(((a + e) / 2, .11, .62), (e - a + .02, .27, .05), 'trimstone', M=M); B.append(mbox(M, ((a + e) / 2, .11, .15), ((e - a) / 2, .11, .49)))
    s.put(b, 'voet', 'fixed', 'brick', B); b = MB(); B = []; P = [-X + .1, -3.2, 0, 3.2, X - .1]; Ys = [-Y + .1 + (2 * Y - .2) * k / 6 for k in range(7)]
    for i, x in enumerate(P):
        for y in Ys:
            if far(x, y) and 0 < i < 4: b.box((x + .2, y, .55), (.07, .07, 1.1), 'molenwit', r=(q.uniform(-14, 14), q.uniform(8, 20), 0)); B.append(box(x + .2, y, .5, .06, .06, .5)); continue
            b.box((x, y, G / 2), (.08, .08, G), 'molenwit'); B.append(box(x, y, G / 2, .045, .045, G / 2))
        for y0, y1 in zip(Ys, Ys[1:]):
            if far(x, (y0 + y1) / 2) and 0 < i < 4: continue
            b.box((x, (y0 + y1) / 2, G + .02), (.16, y1 - y0, .07), 'molenwit', grain=1); B.append(box(x, (y0 + y1) / 2, G + .02, .08, (y1 - y0) / 2, .04))
    for i in range(4):  # ridges and roof bars, tie rods
        x0, x1 = P[i], P[i + 1]; xm = (x0 + x1) / 2
        for y0, y1 in zip(Ys, Ys[1:]):
            gone = far(xm, (y0 + y1) / 2)
            if not gone: b.box((xm, (y0 + y1) / 2, R), (.05, y1 - y0, .08), 'molenwit', grain=1); B.append(box(xm, (y0 + y1) / 2, R, .03, (y1 - y0) / 2, .04))
            for k in range(3):
                y = y0 + (y1 - y0) * k / 3
                for sg, xe in ((-1, x0), (1, x1)):
                    if gone and q.random() < .8: continue
                    strut(b, (xe, y, G + .05), (xm, y, R), .035, .045, 'molenwit')
            strut(b, (x0, y0, G + .03), (x1, y0, G + .03), .03, .03, 'iron') if not gone else None
        strut(b, (x0, Y - .1, G + .05), (xm, Y - .1, R), .05, .06, 'molenwit'); strut(b, (x1, Y - .1, G + .05), (xm, Y - .1, R), .05, .06, 'molenwit')
    s.put(b, 'bouw', 'fixed', 'steel', B)
    for M, L, d in zip(sides(2 * X, 2 * Y), (2 * X, 2 * Y, 2 * X, 2 * Y), 'seno'):  # bars and panes of the walls
        c = {'s': DN + X, 'n': X - DN, 'e': Y, 'o': Y}[d]; n = round(L / .8); b = MB(); at_ = lambda u: tuple(M @ V((u, .1, 0)))[:2]
        for k in range(n + 1): u = L * k / n; (abs(u - c) > DW - .02) and not far(*at_(u)) and b.box((u, .1, (.64 + G) / 2), (.035, .05, G - .64), 'molenwit', M=M)
        for a, e in ((0, c - DW), (c + DW, L)): b.box(((a + e) / 2, .1, 1.6), (e - a, .035, .035), 'molenwit', M=M)
        [b.box((c + sg * DW, .1, G / 2), (.09, .1, G), 'molenwit', M=M) for sg in (-1, 1)]; b.box((c, .1, 2.16), (2 * DW, .08, .08), 'molenwit', M=M); s.put(b, 'st' + d, 'window', 'wood', [mbox(M, (c, .1, 2.16), (DW, .04, .04))], ghost=True, hp=200)
        for g in range(6):
            b = MB(); a, e = L * g / 6, L * (g + 1) / 6
            for k in range(n):
                u0, u1 = L * k / n, L * (k + 1) / n; m = (u0 + u1) / 2
                if not a <= m < e: continue
                for z0, z1 in ((.66, 1.58), (1.62, G - .02)):
                    if (abs(m - c) < DW and z0 < 2) or q.random() < .40 or far(*at_(m)): continue
                    u2, u3 = max(u0, c + DW) if m > c and abs(m - c) < DW + .4 else u0, min(u1, c - DW) if m < c and abs(m - c) < DW + .4 else u1
                    if u3 - u2 > .1: z2 = z0 if q.random() < .75 else z0; quad(b, [(u2, .1, z2), (u3, .1, z2), (u3, .1, z1), (u2, .1, z1)] if q.random() < .78 else [(u2, .1, z2), (u3, .1, z2), (u2 + (u3 - u2) * .3, .1, z0 + (z1 - z0) * .6), (u2, .1, z1)], 'glass', M, cell=9)
            b.f and s.put(b, f'gl{d}{g}', 'window', 'glass', [mbox(M, ((a + e) / 2, .1, 1.57), ((e - a) / 2, .012, .92))], ghost=True, hp=8)
    for i in range(4):  # panes of the roof
        x0, x1 = P[i], P[i + 1]; xm = (x0 + x1) / 2
        for j in range(3):
            for sg, xe in ((0, x0), (1, x1)):
                b = MB(); y0, y1 = Ys[2 * j], Ys[2 * j + 2]
                for k in range(6):
                    a, e = y0 + (y1 - y0) * k / 6 + .02, y0 + (y1 - y0) * (k + 1) / 6 - .02
                    if q.random() < .48 or far((x0 + x1) / 2, (a + e) / 2): continue
                    v = [(xe, a, G + .08), (xe, e, G + .08), (xm, e, R + .03), (xm, a, R + .03)]; quad(b, v[::-1] if not sg else v, 'glass', cell=9)
                b.f and s.put(b, f'rf{i}{j}{sg}', 'window', 'glass', [mbox(along((xe, (y0 + y1) / 2, G + .08), (xm, (y0 + y1) / 2, R + .03)), (.88, 0, 0), (.88, (y1 - y0) / 2, .012))], ghost=True, hp=8)
    # doors of glass, standing open
    for M, c, id in ((sides(2 * X, 2 * Y)[0], DN + X, 'a'), (sides(2 * X, 2 * Y)[2], X - DN, 'b'), (sides(2 * X, 2 * Y)[1], Y, 'c')): b = MB(); H = M @ T(c - DW + .04, .06, 0, 0, 0, -105); [b.box((x, 0, 1.06), (.07, .04, 2.1), 'molengroen', M=H) for x in (.04, 1.06)]; [b.box((.55, 0, z), (1.0, .04, .09), 'molengroen', M=H) for z in (.06, .9, 2.06)]; b.box((.55, 0, .48), (.98, .025, .8), 'molengroen', M=H); s.put(b, 'dr' + id, 'door', 'wood', [mbox(H, (.55, 0, .5), (.55, .03, .5))], hp=40)
    # beds of brick with forced tulips, benches with trays and pots, the pipes of the heating
    b = MB(); B = []; f = MB(); cols = ['tulprood', 'tulpgeel', 'tulpwit', 'tulproze']
    for k, (x, y, L) in enumerate(((-4.8, -4.7, 6.4), (-4.8, 4.7, 6.4), (1.6, -4.4, 5.6), (1.6, 4.7, 6.4), (4.8, 1.0, 5.6))):
        if hurt and math.hypot(x - hurt[0], y - hurt[1]) < hurt[2] * .6: continue
        [b.box((x + sg * .62, y, .3), (.12, L, .6), 'gevelr') for sg in (-1, 1)]; [b.box((x, y + sg * (L / 2 - .06), .3), (1.12, .12, .6), 'gevelr') for sg in (-1, 1)]; grid(b, x - .56, x + .56, y - L / 2 + .12, y + L / 2 - .12, lambda u, v: .52 + .03 * nz(u * 4, v * 4), 'loam', 4, 12); B.append(box(x, y, .3, .68, L / 2, .3)); col = cols[(k + seed) % 4]
        for i in range(int(L / .24)):
            for j in range(5):
                if q.random() < (.86 if k % 2 == 0 else .5): tulp(f, x - .44 + j * .22 + q.uniform(-.05, .05), y - L / 2 + .2 + i * .24 + q.uniform(-.05, .05), .53, q, col)
    s.put(b, 'bedden', 'fixed', 'earth', B, inner=True); s.put(f, 'tulpen', 'window', 'hay', [box(-4.8, 4.7, .7, .5, 3.0, .15)], ghost=True, hp=30, inner=True); b = MB(); B = []
    for x, y, L in ((4.9, -5.6, 5.0), (-1.4, 5.6, 3.6)):
        if hurt and math.hypot(x - hurt[0], y - hurt[1]) < hurt[2] * .6: continue
        b.box((x, y, .78), (1.1, L, .05), 'planks', grain=1); [b.box((x + sx * .45, y - L / 2 + .2 + (L - .4) * k / 2, .39), (.07, .07, .76), 'oldcut') for sx in (-1, 1) for k in range(3)]; B.append(box(x, y, .42, .55, L / 2, .4)); n = int(L / .55); [krat(b, x + sx * .26, y - L / 2 + .35 + k * (L - .7) / (n - 1), .81, 90, .46, .42, .16, 'loam') for sx in (-1, 1) for k in range(n) if q.random() < .7]
    q.random(); [stapel(b, B, x, y, 0, r_, n, q, fill=None) for x, y, r_, n in ((-6.0, -.9, 0, 4), (5.9, 6.9, 90, 5), (0.0, -7.9, 90, 4))]; [b.lathe([(.07, 0), (.10, .17), (.11, .17), (.11, .2), (.095, .2), (.08, .05), (0, .05)], 'tiles', 9, T(x, y, .81)) for x, y in [(4.6 + .2 * (k % 3), -3.4 + .22 * (k // 3)) for k in range(7)]] if not hurt else None
    for sx in (-1, 1): [b.tube([(sx * (X - .38), -Y + .5, z), (sx * (X - .38), Y - .5, z)], .045, 'rust', 6) for z in (.22, .38)] if not (hurt and sx * hurt[0] > 3) else None
    s.put(b, 'banken', 'fixed', 'wood', B, inner=True)
    if hurt:  # splinters of glass and bent bars lie round the hole
        b = MB(); hx, hy, hr = hurt
        for k in range(26): a = q.uniform(0, 6.28); r = hr * q.uniform(.3, 1.2); p = max(-X + .5, min(X - .5, hx + r * math.cos(a))), max(-Y + .5, min(Y - .5, hy + r * math.sin(a))); b.box((*p, .05 + .03 * (k % 3)), (.04, q.uniform(.6, 2.0), .04), 'molenwit', r=(q.uniform(-4, 4), 0, q.uniform(0, 360)))
        g = MB(); [g.add([(x, y, .03), (x + .3 * math.cos(a), y + .3 * math.sin(a), .035), (x + .25 * math.cos(a + 1.1), y + .25 * math.sin(a + 1.1), .03)], [(0, 1, 2)], [[(0, 0), (.3, 0), (.1, .3)]], 'glass') for x, y, a in [(max(-X + .5, min(X - .6, hx + q.gauss(0, hr * .6))), max(-Y + .5, min(Y - .6, hy + q.gauss(0, hr * .6))), q.uniform(0, 6.28)) for _ in range(40)]]; s.put(b, 'stukken', 'window', 'wood', [box(hx, hy, .06, .5, .5, .05)], ghost=True); s.put(g, 'scherven', 'window', 'glass', [box(hx, hy, .04, .5, .5, .02)], ghost=True)
    return s
def kas_a(): return kas_('kas_a', 3, None)
def kas_b(): return kas_('kas_b', 6, (2.6, 4.2, 4.4))
# ------------------------------------------------------------------ the little town: narrow houses, each with its own gable
def spits(b, M, x0, x1, zt, rise, th, out, inn, trim='trimstone', round_=False, n=6):
    """Fills the upper corners of a square opening so that it ends in a pointed (or round) arch."""
    w = x1 - x0; xm = (x0 + x1) / 2; z0 = zt - rise
    def cur(t):
        if round_: return x0 + w / 2 * (1 - math.cos(t * math.pi / 2)), z0 + rise * math.sin(t * math.pi / 2)
        a = t * math.pi / 3; return x1 - w * math.cos(a), z0 + rise * math.sin(a) / .866
    C = [cur(k / n) for k in range(n + 1)]
    for mir in (0, 1):
        P = [(2 * xm - x, z) for x, z in C] if mir else C
        for (a, za), (e, ze) in zip(P, P[1:]):
            Q = [(a, za), (e, ze), (e, zt), (a, zt)]; Q = [p for k, p in enumerate(Q) if math.dist(p, Q[k - 1]) > .004]
            if len(Q) < 3: continue
            Q = Q[::-1] if mir else Q; b.add([(x, 0, z) for x, z in Q], [tuple(range(len(Q)))], [Q], out, False, M); b.add([(x, th, z) for x, z in Q[::-1]], [tuple(range(len(Q)))], [Q[::-1]], inn, False, M); S_ = [(a, 0, za), (a, th, za), (e, th, ze), (e, 0, ze)]; quad(b, S_[::-1] if mir else S_, trim, M, cell=9)
def dorp_window(b, g, M, x, w, z0, z1, deep, q, n=(2, 4), curtain=True):
    """Window of a house nobody can enter: white frame, dark panes that mirror the sky, a white curtain. Lies in an opening of the wall."""
    c, h = (z0 + z1) / 2, z1 - z0; [b.box((x + k * (w / 2 - .04), deep - .03, c), (.08, .1, h), 'molenwit', M=M) for k in (-1, 1)]; [b.box((x, deep - .03, z), (w - .16, .1, .08), 'molenwit', M=M) for z in (z0 + .04, z1 - .04)]; b.box((x, deep - .04, c + h * .08), (w - .16, .09, .07), 'molenwit', M=M); [b.box((x - w / 2 + w * i / n[0], deep - .015, c), (.03, .04, h - .16), 'molenwit', M=M) for i in range(1, n[0])]; [b.box((x, deep - .015, z0 + h * j / n[1]), (w - .16, .04, .03), 'molenwit', M=M) for j in range(1, n[1]) if j != n[1] // 2 or n[1] < 4]
    quad(b, [(x - w / 2 + .08, deep, z0 + .08), (x + w / 2 - .08, deep, z0 + .08), (x + w / 2 - .08, deep, z1 - .08), (x - w / 2 + .08, deep, z1 - .08)], 'ruit', M, cell=9)
    if curtain and q.random() < .8: [quad(b, [(x + sg * (w / 2 - .09), deep - .004, z0 + .3), (x + sg * w * .2, deep - .004, z0 + .3), (x + sg * w * .06, deep - .004, z1 - .1), (x + sg * (w / 2 - .09), deep - .004, z1 - .1)][::sg], 'linen', M, cell=9) for sg in (-1, 1)]
def gevel_top(kind, w, H):
    """Half outline of a gable from the eave up: [(half width, height)], and which edges carry white stone."""
    h = w / 2
    if kind == 'trap': n = 5; sw, sh = (h - .42) / n, (H + .75) / (n + .6); P = [(h, 0)]; [P.extend([(h - k * sw, .35 + k * sh), (h - (k + 1) * sw, .35 + k * sh)]) for k in range(n)]; P += [(h - n * sw, H + 1.05)]; return P
    if kind == 'klok': return [(h, 0), (h, .35), (h * .86, .55), (h * .70, .95), (h * .60, 1.5), (h * .55, H * .62), (h * .50, H * .82), (h * .38, H + .25), (h * .20, H + .62)]
    if kind == 'hals': return [(h, 0), (h, .3), (h * .90, .36), (h * .80, .6), (h * .60, .95), (h * .50, 1.5), (h * .46, 1.9), (h * .46, H + .2), (h * .56, H + .3), (h * .56, H + .44), (.12, H + .95)]
    if kind == 'tuit': return [(h, 0), (h, .3), (.42, H + .1), (.42, H + .75), (.0, H + .75)]
    return [(h, 0), (h, .62)]
def pand_(name, w, fl, kind, brick, seed, door=1, open_=False, d=10.0, shop=False, shut='molengroen', step_=True, roof='tiles', back='tuit'):
    """House in a row, w wide and d deep, its front to the south (-y), fl = heights of its floors. Closed ones are full inside. door = which bay from the left."""
    s = Set(name); s.sky = .8; q = random.Random(seed); th = .32; HX, HY = w / 2, d / 2; F = .30; Z = [F]; [Z.append(Z[-1] + f) for f in fl]; Ze = Z[-1] + (.0 if kind != 'lijst' else .35); P = 52 if w < 6 else 48; H = HX * math.tan(rad(P)); S = dict(zip('seno', sides(w, d))); n = 3 if w > 5.6 else 2; bw = w / n; X = [bw * (k + .5) for k in range(n)]
    inn = lambda c, e: [('whitel', c, e)]; DW, DH = 1.12, 2.3; dk = min(n - 1, max(0, door)); holes = {'s': [], 'n': []}; win = {'s': [], 'n': []}
    for i, f in enumerate(fl):
        for k in range(n):
            ww, hh, zb = min(1.25, bw - .62), (2.0, 1.75, 1.45)[min(i, 2)], .62 if i == 0 else .5
            if i == 0 and k == dk: holes['s'].append((X[k] - DW / 2, X[k] + DW / 2, F, F + DH + .55)); continue
            if i == 0 and shop: continue
            win['s'].append((X[k], ww, Z[i] + zb, min(Z[i] + zb + hh, Z[i] + f - .35), i))
        for k in range(n):
            if i == 0 and k == n - 1 - dk and open_: holes['n'].append((X[k] - .52, X[k] + .52, F, F + 2.15)); continue
            if i == 0 or k != 1 or n == 2: win['n'].append((X[k], min(1.0, bw - .7), Z[i] + .8, min(Z[i] + .8 + (1.35 if i < 2 else 1.1), Z[i] + f - .4), i))
    if shop: a, e = [(k * bw + .28, (k + 1) * bw - .28) for k in range(n) if k != dk][0][0], [(k * bw + .28, (k + 1) * bw - .28) for k in range(n) if k != dk][-1][1]; (win['s'].append(((a + e) / 2, e - a, F + .75, F + 2.75, 9)) if (dk in (0, n - 1)) else [win['s'].append(((k + .5) * bw, bw - .5, F + .75, F + 2.75, 9)) for k in range(n) if k != dk])
    for v in ('s', 'n'): holes[v] += [(x - ww / 2, x + ww / 2, a, e) for x, ww, a, e, _ in win[v]]
    b = MB(); B = []
    for v in 'sn': ck.wallh(b, B, S[v], w, -1.2, .02, [], 'geveld' if v == 'n' else 'ashlar', None, th, 9); ck.wallh(b, B, S[v], w, .02, F, [], 'ashlar', None, th, 9); ck.wallh(b, B, S[v], w, F, Ze, holes[v], brick, inn if open_ else None, th, 1.8, 'trimstone')
    for v in 'eo': ck.wallh(b, B, S[v] @ T(th, 0), d - 2 * th, -1.2, Ze, [], brick, inn if open_ else None, th, 2.4)
    s.put(b, 'muur', 'fixed', 'brick', B); M = S['s']; b = MB(); g = None
    if not open_: s.pieces['muur']['boxes'].append([round(float(v), 4) for v in box(0, 0, Ze / 2 - .3, HX - th, HY - th, Ze / 2 + .3)])
    # front: sills and lintels of white stone, a door with a light above it, a stoop
    for v in 'sn':
        for j, (x, ww, a, e, i) in enumerate(win[v]):
            b.box((x, -.03, a - .06), (ww + .2, .2, .11), 'trimstone', M=S[v]); [b.box((x + dx, -.012, e + .13), (.17 if dx else .24, .07, .3 if dx else .36), 'trimstone', M=S[v]) for dx in ((-ww * .42, 0, ww * .42) if v == 's' and i < 9 else ())]; v == 's' and i < 9 and b.box((x, -.008, e + .13), (ww + .3, .04, .24), 'gevelr' if brick != 'gevelr' else 'geveld', M=S[v])
            if open_: raam(s, f'r{v}{j}', S[v], x, ww, a, e, th, q, (2, 4) if i < 9 else (4, 2), .55, sill=None)
            else: dorp_window(b, g, S[v], x, ww, a, e, .15, q, (2, 4) if i < 9 else (4, 2), i < 9)
            if v == 's' and i < 2 and shut: # lower halves have shutters
                for sg in (-1, 1): sw = min(ww / 2, (bw - ww) / 2 - .06) if i < 9 else 0; sw > .15 and b.box((x + sg * (ww / 2 + sw / 2 + .04), -.045, a + (e - a) * .29), (sw, .05, (e - a) * .58), shut, M=S[v], grain=2); sw > .15 and [b.box((x + sg * (ww / 2 + sw / 2 + .04), -.08, a + (e - a) * .29 + k * (e - a) * .16), (sw * .72, .03, .2), 'molenwit', M=S[v], r=(0, 45 * 0, 0)) for k in (-1, 1)]
    x = X[dk]; [b.box((x + sg * (DW / 2 + .02), -.03, F + (DH + .55) / 2), (.16, .16, DH + .62), 'molenwit', M=M) for sg in (-1, 1)]; b.box((x, -.06, F + DH + .68), (DW + .42, .26, .16), 'molenwit', M=M); b.box((x, .08, F + DH + .02), (DW - .1, .12, .09), 'molenwit', M=M); quad(b, [(x - DW / 2 + .06, .12, F + DH + .07), (x + DW / 2 - .06, .12, F + DH + .07), (x + DW / 2 - .06, .12, F + DH + .55), (x - DW / 2 + .06, .12, F + DH + .55)], 'ruit', M, cell=9); [b.box((x, .1, F + DH + .31), (.03, .04, .62), 'molenwit', M=M, r=(0, a, 0)) for a in (-48, 0, 48)]
    if not open_: b.box((x, .15, F + DH / 2), (DW - .16, .06, DH), shut or 'molengroen', M=M, grain=2); [b.box((x + sx * .23, .115, F + z), (.34, .02, h), 'molengroen' if shut != 'molengroen' else 'laden', M=M) for sx in (-1, 1) for z, h in ((.55, .6), (1.45, .8))]; b.sphere((x + .4, .09, F + 1.05), .035, 'brass', 8, 5, M=M)
    s.put(b, 'lijstwerk', 'fixed', 'stone', [mbox(M, (x, -.06, F + DH + .68), (DW / 2 + .2, .12, .08))])
    if step_: b = MB(); b.box((x, -.55, F - .16), (DW + .9, 1.1, .32), 'ashlar', M=M); b.box((x, -1.25, F - .30), (DW + .9, .34, .3), 'ashlar', M=M); b.box((x, -.6, -.55), (DW + .8, 1.4, .6), 'ashlar', M=M); s.put(b, 'stoep', 'fixed', 'stone', [mbox(M, (x, -.55, F - .16), (DW / 2 + .45, .55, .16)), mbox(M, (x, -1.25, F - .3), (DW / 2 + .45, .17, .15)), mbox(M, (x, -.6, -.55), (DW / 2 + .4, .7, .3))]); reling(s, 'stang', [[tuple(M @ V((x + sg * (DW / 2 + .38), -.12, F))), tuple(M @ V((x + sg * (DW / 2 + .38), -1.02, F)))] for sg in ((-1, 1) if seed % 2 else (1,))], .9, 'iron', w=.035, step=.9)
    # gables
    b = MB(); B = []; mat = 'trimstone'
    for v, kd in (('s', kind), ('n', back)):
        K = gevel_top(kd, w, H); T4 = S[v] @ T(HX, 0); R_ = [(hx, z + Ze) for hx, z in K]; L_ = [(-hx, z) for hx, z in R_[::-1]]; O = R_ + L_; O = [p for k, p in enumerate(O) if math.dist(p, O[k - 1]) > .01]; O = O if O[0] != O[-1] else O[:-1]
        b.add([(x_, 0, z) for x_, z in O], [tuple(range(len(O)))], [O], brick, False, T4); b.add([(x_, th, z) for x_, z in O[::-1]], [tuple(range(len(O)))], [O[::-1]], brick, False, T4)
        for (xa, za), (xe, ze) in zip(R_ + [(0, R_[-1][1])], (R_ + [(0, R_[-1][1])])[1:]):
            for sg in (1, -1):
                if math.dist((xa, za), (xe, ze)) < .01: continue
                p, e_ = ((sg * xa, th / 2, za), (sg * xe, th / 2, ze)); vert = abs(xa - xe) < .02 and kd == 'trap'
                strut(b, tuple(T4 @ V(p)), tuple(T4 @ V(e_)), th if vert else th + .14, .02 if vert else .09, brick if vert else mat)
        zs = [Ze + (R_[-1][1] - Ze) * k / 7 for k in range(8)]
        for za, ze in zip(zs, zs[1:]):
            m = (za + ze) / 2; hx = 0
            for (x0, z0), (x1, z1) in zip(R_, R_[1:]):
                if min(z0, z1) - .001 <= m <= max(z0, z1) + .001: hx = max(hx, x0 + (x1 - x0) * ((m - z0) / (z1 - z0) if abs(z1 - z0) > .01 else 0))
            hx > .1 and B.append(mbox(T4, (0, th / 2, m), (hx, th / 2, (ze - za) / 2)))
        if kd in ('trap', 'klok', 'hals') and v == 's': top = R_[-1][1]; b.box((0, th / 2, top + .16), (.42, .42, .26), mat, M=T4); b.sphere((0, th / 2, top + .42), .17, mat, 10, 6, M=T4)
        if v == 's' and kd != 'lijst':  # shutters of the loft and the hoist
            zc = Ze + .5; b.box((0, -.02, zc + .8), (1.16, .1, 1.66), 'molenwit', M=T4); [b.box((sg * .25, -.085, zc + .8), (.46, .05, 1.46), shut or 'molengroen', M=T4, grain=2) for sg in (-1, 1)]; b.box((0, -.55, zc + 1.98), (.16, 1.5, .2), 'oldcut', M=T4); b.lathe([(.1, -.03), (.12, 0), (.1, .03)], 'iron', 10, T4 @ T(0, -1.05, zc + 1.8, ry=90)); B.append(mbox(T4, (0, -.6, zc + 1.98), (.08, .7, .1)))
            for sg in (-1, 1): H > 3.4 and w > 5.6 and b.lathe([(0, .0), (.26, .0)][::-1], 'ruit', 14, T4 @ T(sg * (w * .27), -.012, Ze + .85), axis='Y'); H > 3.4 and w > 5.6 and b.lathe([(.26, -.04), (.36, -.04), (.36, .02), (.26, .02)], mat, 14, T4 @ T(sg * (w * .27), 0, Ze + .85), axis='Y')
        if kd == 'lijst' and v == 's': b.box((0, -.10, Ze + .42), (w + .1, .3, .2), 'molenwit', M=T4); b.box((0, -.06, Ze + .24), (w, .16, .16), 'molenwit', M=T4); [b.box((-HX + .3 + k * (w - .6) / 7, -.12, Ze + .28), (.12, .2, .16), 'molenwit', M=T4) for k in range(8)]
    # floor bands of white stone, iron anchors that hold the beams
    for z in Z[1:-1]: b.box((HX, -.02, z - .06), (w - .02, .07, .12), mat, M=M); [strut(b, tuple(M @ V((bw * k, -.05, z + .05))), tuple(M @ V((bw * k, -.05, z + .62))), .06, .04, 'iron') for k in range(1, n)]
    s.put(b, 'top', 'fixed', 'brick', B)
    # roof along the depth, black or red tiles, one chimney
    b = MB(); B = []; X0, X1 = -HY + th - .02, HY - th + .02
    for sg in (-1, 1):
        A = along((sg * HX, 0, Ze), (0, 0, Ze + H)); L = math.hypot(HX, H); e0 = -.32; P4 = [(e0, X0 * 1), (L, X0), (L, X1), (e0, X1)]; m = lambda u, y, z: tuple(A @ V((u, y, z)))
        # the frame of `along` looks from the eave to the ridge: y runs along the house
        ys = (X0, X1) if (A.to_3x3() @ V((0, 1, 0))).y > 0 else (-X0, -X1); nrm = (A.to_3x3() @ V((0, 0, 1))).z > 0
        for k in range(3): y0, y1 = ys[0] + (ys[1] - ys[0]) * k / 3, ys[0] + (ys[1] - ys[0]) * (k + 1) / 3; Q = [(e0, y0), (L, y0), (L, y1), (e0, y1)]; Q = Q if (y1 - y0) > 0 else Q[::-1]; b.add([(u, y, .08) for u, y in Q], [(0, 1, 2, 3)], [[(y, u) for u, y in Q]], roof, False, A); b.add([(u, y, .0) for u, y in Q[::-1]], [(0, 1, 2, 3)], [[(y, u) for u, y in Q[::-1]]], 'planks', False, A)
        b.box((e0 - .02, 0, .02), (.05, X1 - X0, .16), 'molenwit', M=A, grain=1); b.tube([m(e0 - .10, ys[0], .0), m(e0 - .10, ys[1], .0)], .075, 'greypaint', 7); B.append(mbox(A, ((L + e0) / 2, 0, .02), ((L - e0) / 2, (X1 - X0) / 2, .09)))
    b.tube([(0, X0, Ze + H + .09), (0, X1, Ze + H + .09)], .13, roof, 8); cy = 1.4 if seed % 2 else -1.0; b.box((HX * .42 * (1 if seed % 3 else -1), cy, Ze + H * .55 + .9), (.62, .9, H * .9 + .6), 'gevelr' if brick != 'gevelr' else 'gevel'); b.box((HX * .42 * (1 if seed % 3 else -1), cy, Ze + H + 1.12), (.74, 1.02, .12), 'trimstone'); [b.lathe([(.10, 0), (.12, .32), (.09, .32), (.08, 0)], 'tiles', 9, T(HX * .42 * (1 if seed % 3 else -1), cy + k * .24, Ze + H + 1.16)) for k in (-1, 1)]; B.append(box(HX * .42 * (1 if seed % 3 else -1), cy, Ze + H * .6 + .8, .31, .45, H * .45 + .4)); s.put(b, 'dak', 'fixed', 'brick', B)
    if open_:  # rooms
        ix, iy = HX - th, HY - th; b = MB(); B = []; nst = 15; run = .27; sx = -1 if dk >= n / 2 else 1; x0, x1 = (ix - 1.32, ix) if sx > 0 else (-ix, -ix + 1.32); y1 = iy - 1.15; y0 = y1 - nst * run; hole = (min(x0, x1) - .04, max(x0, x1) + .04, y0 + .75, y1)
        ck.floor_(b, B, -ix, ix, -iy, iy, F, [], lambda x_, y: 'checker' if y < 0 else 'floor', None, .28, 1.6); s.put(b, 'v0', 'fixed', 'stone', B); b = MB(); B = []; ck.floor_(b, B, -ix, ix, -iy, iy, Z[1], [hole], 'floor', 'whitel', .2, 1.6); s.put(b, 'v1', 'fixed', 'wood', B); b = MB(); B = []; ck.floor_(b, B, -ix, ix, -iy, iy, Z[2] if len(Z) > 2 else Ze, [], 'planks', 'whitel', .16, 1.8); s.put(b, 'v2', 'fixed', 'wood', B); [strut(b_, (-ix, y, zz - .28), (ix, y, zz - .28), .16, .2, 'oldcut') for b_ in ()for y in () for zz in ()]
        flight(s, 'trap', T((x0 + x1) / 2, y0, F), 1.28, Z[1] - F, nst, run, (-sx,), boards=True, cut=3); reling(s, 'trapgat', [[((x0 if sx > 0 else x1) - sx * .06, y0 + .7, Z[1]), ((x0 if sx > 0 else x1) - sx * .06, y1 - .85, Z[1])], [(x0, y0 + .68, Z[1]), (x1, y0 + .68, Z[1])]], .95, 'oldcut', w=.06)
        b = MB(); H_ = M @ T(X[dk] - DW / 2 + .04, .16, 0, 0, 0, 100); b.box((.5, 0, F + DH / 2), (1.0, .05, DH - .03), shut or 'molengroen', M=H_, grain=2); s.put(b, 'deur', 'door', 'wood', [mbox(H_, (.5, 0, F + DH / 2), (.5, .03, DH / 2))], hp=60); b = MB(); b.lathe([(.2, 0), (.06, .12), (.03, .2)], 'enamel', 14, T(0, -1.6, Z[1] - .75)); b.tube([(0, -1.6, Z[1] - .56), (0, -1.6, Z[1] - .2)], .008, 'iron', 4); s.put(b, 'lamp', 'window', 'tin', [box(0, -1.6, Z[1] - .7, .2, .2, .08)], ghost=True); s.mark('lamp', 0, -1.6, Z[1] - .85); s.mark('lamp', 0, -1.0, (Z[2] if len(Z) > 2 else Ze) - .5)
    s.geo = dict(sx=-1 if dk >= n / 2 else 1, ix=HX - th, iy=HY - th, F=F, Z=Z, Ze=Ze, dk=dk, X=[v - HX for v in X]); return s
def panden():
    """Closed houses for the rows, all in one file."""
    return [pand_('pand_a', 6.2, (3.3, 2.9), 'trap', 'gevelr', 1, 1, shut='molenrood'), pand_('pand_b', 5.2, (3.4, 3.0, 2.6), 'hals', 'geveld', 2, 0, roof='pand'), pand_('pand_c', 6.6, (3.3, 2.9), 'klok', 'gevel', 3, 2), pand_('pand_d', 5.4, (3.1, 2.7), 'tuit', 'gevely', 4, 0, shut='laden', roof='pand'), pand_('pand_e', 7.0, (3.5, 3.1, 2.7), 'lijst', 'gevelr', 5, 1, roof='pand'), pand_('pand_f', 5.6, (3.2, 2.8), 'trap', 'gevely', 6, 0), pand_('pand_g', 6.0, (3.4, 2.9), 'klok', 'geveld', 7, 1, shop=True, shut='molenrood')]
def cafe():
    """House on the market one can enter: a tap room with a bar and a billiard table, a stair to two rooms over it."""
    s = pand_('cafe', 7.4, (3.5, 3.0), 'trap', 'gevel', 11, 0, True, 11.0, shop=True); G = s.geo; ix, iy, F, Z = G['ix'], G['iy'], G['F'], G['Z']; from kitcity import counter, shelves, cafetable
    with s.at(T(-ix + .32, 1.2, F, rz=90)): counter(s, 'bar', I4, 3.2, 1.08, .55) if 0 else None
    b = MB(); B = []; b.box((-ix + 1.45, 2.0, F + .52), (.55, 3.0, 1.04), 'molengroen'); b.box((-ix + 1.45, 2.0, F + 1.07), (.68, 3.15, .06), 'darkwood'); B.append(box(-ix + 1.45, 2.0, F + .55, .33, 1.57, .55)); b.box((-ix + .22, 2.0, F + 1.1), (.4, 3.0, 2.2), 'darkwood'); B.append(box(-ix + .22, 2.0, F + 1.1, .2, 1.5, 1.1)); [b.lathe([(.035, 0), (.035, .16), (.013, .22), (.013, .27)], ('ruit', 'brass', 'enamel')[k % 3], 7, T(-ix + .5, .7 + k * .2, F + z)) for k in range(13) for z in (1.2,)]; b.box((-ix + .48, 2.0, F + 1.18), (.16, 2.8, .03), 'darkwood'); b.box((.9, -2.2, F + .72), (1.35, 2.5, .16), 'greentrim'); [b.box((.9 + sx * .5, -2.2 + sy * 1.0, F + .33), (.13, .13, .66), 'darkwood') for sx in (-1, 1) for sy in (-1, 1)]; B.append(box(.9, -2.2, F + .42, .68, 1.25, .4)); s.put(b, 'bar', 'fixed', 'wood', B, inner=True)
    table(s, 't0', -2.2, -3.9, F, .8, .8, 5); chair(s, 'c0', -2.3, -3.2, F, 10); chair(s, 'c1', -1.4, -4.2, F, 95, 88); table(s, 't1', 1.6, 1.0, F, .8, .8, 30); chair(s, 'c2', .9, 1.1, F, 260); bed(s, 'b0', -ix + .6, 2.6, Z[1], 0); cupboard(s, 'k0', -ix + .35, -1.2, Z[1], 90, 1.1, mat='laden'); table(s, 't2', .6, -iy + .75, Z[1], 1.6, .7, 0); sacks_(s, .6, -iy + .3, Z[1]); s.mark('door', 0, -HYD(11.0), 0); return s
def HYD(d): return d / 2 + 1.8
def sacks_(s, x, y, z): b = MB(); B = []; sacks(b, B, x, y, z + .74, 9, 3); s.put(b, 'zak', 'fixed', 'earth', B, inner=True)
def hoekhuis():
    """House by the western gate, looking over the fields: kitchen and parlour, stair, two rooms with a view."""
    s = pand_('hoekhuis', 7.0, (3.2, 2.9), 'klok', 'gevely', 12, 1, True, 10.0); G = s.geo; ix, iy, F, Z = G['ix'], G['iy'], G['F'], G['Z']; b = MB(); B = []; gat = 0 if G['sx'] > 0 else 1.42; ck.wallh(b, B, T(-ix + gat, .1), 2 * ix - 1.42, F, Z[1] - .2, [(ix - gat - .6, ix - gat + .6, F, F + 2.1)], 'whitel', 'greenl', .14, 1.6, 'molenwit'); s.put(b, 'schot', 'fixed', 'brick', B); table(s, 't0', -1.7, -2.4, F, 1.5, .85, 90); chair(s, 'c0', -2.6, -2.2, F, 100); chair(s, 'c1', -.8, -2.7, F, 250); cupboard(s, 'k0', ix - .35, -2.6, F, -90, 1.2, mat='tealv'); roundstove(s, 'kachel', -2.4, 1.0, F, Z[1] - F - .1, .28, 0); bed(s, 'b0', ix - 1.9, -1.2, Z[1], 90); trunk(s, 'kist', -2.3, 2.9, Z[1], 0); table(s, 't2', 0, -iy + .7, Z[1], 1.4, .7, 0); return s
# ------------------------------------------------------------------ weigh house, church, farm
def zandloper(b, M, x, w, z0, z1, y=-.05):
    """Shutter painted like an hour glass: red with white triangles."""
    b.box((x, y, (z0 + z1) / 2), (w, .05, z1 - z0), 'molenrood', M=M, grain=2); a, e, m, c = x - w / 2 + .03, x + w / 2 - .03, x, (z0 + z1) / 2
    for P in ([(a, z0 + .05), (m, c), (a, z1 - .05)], [(e, z1 - .05), (m, c), (e, z0 + .05)]): b.add([(u, y - .03, v) for u, v in P[::-1]], [(0, 1, 2)], [P[::-1]], 'molenwit', False, M)
def dak4(b, B, hx, hy, z, h, ov, cover, ridge=0.0, under='planks'):
    """Roof of four slopes to a ridge of the given half length along x."""
    t = h / hy; X, Y = hx + ov, hy + ov; z0 = z - ov * t; T_ = [(-ridge, 0, z + h), (ridge, 0, z + h)]; E = [(-X, -Y, z0), (X, -Y, z0), (X, Y, z0), (-X, Y, z0)]; F = [[E[0], E[1], T_[1], T_[0]], [E[1], E[2], T_[1]], [E[2], E[3], T_[0], T_[1]], [E[3], E[0], T_[0]]]
    for k, P in enumerate(F):
        P = [p for j, p in enumerate(P) if math.dist(p, P[j - 1]) > .01]; u = (V(P[1]) - V(P[0])).normalized(); nrm = (V(P[1]) - V(P[0])).cross(V(P[-1]) - V(P[0])).normalized(); v = nrm.cross(u); uv = [((V(p) - V(P[0])).dot(u), (V(p) - V(P[0])).dot(v)) for p in P]
        n = 5; lo = [V(P[0]), V(P[1])]; hi = [V(P[-1]), V(P[2])] if len(P) == 4 else [V(P[2]), V(P[2])]; q = lambda s_, r: (lo[0].lerp(hi[0], r)).lerp(lo[1].lerp(hi[1], r), s_)
        for i in range(n):
            for j in range(4):
                Q = [q(i / n, j / 4), q((i + 1) / n, j / 4), q((i + 1) / n, (j + 1) / 4), q(i / n, (j + 1) / 4)]; Q = [p for g, p in enumerate(Q) if (p - Q[g - 1]).length > .01]; UV = [((p - V(P[0])).dot(u), (p - V(P[0])).dot(v)) for p in Q]; b.add([tuple(p + nrm * .09) for p in Q], [tuple(range(len(Q)))], [[(a_, c_) for a_, c_ in UV] if not cover.startswith('riet') else [(c_, a_) for a_, c_ in UV]], cover); b.add([tuple(p) for p in Q[::-1]], [tuple(range(len(Q)))], [UV[::-1]], under)
        strut(b, tuple(V(P[0]) + nrm * .04), tuple(V(P[1]) + nrm * .04), .06, .16, 'molenwit')
        for j in range(6):  # boxes follow the slope
            a0, a1 = q(0, (j + .5) / 6), q(1, (j + .5) / 6); L = (a1 - a0).length; H_ = (q(.5, (j + 1) / 6) - q(.5, j / 6)).length; L > .1 and B.append(mbox(along(tuple(a0), tuple(a1)) @ T(L / 2, 0, 0) @ T(rx=math.degrees(math.atan(t if k % 2 == 0 else h / max(.01, hx - ridge)))), (0, 0, .03), (L / 2, H_ / 2, .06)))
    c = 'tiles' if cover == 'tiles' else 'pand' if cover == 'pand' else 'greypaint' if cover == 'schiefer' else 'riet'
    for a, e in ((E[0], T_[0]), (E[1], T_[1]), (E[2], T_[1]), (E[3], T_[0])): b.tube([(a[0], a[1], a[2] + .1), (e[0], e[1], e[2] + .1)], .11 if c != 'riet' else .2, c, 7)
    ridge > .1 and b.tube([(-ridge - .1, 0, z + h + .1), (ridge + .1, 0, z + h + .1)], .13 if c != 'riet' else .3, c, 8)
def waag():
    """Weigh house on the market, 10 x 9 m: an open hall with arches on all sides and the great scales in it, above it a room that looks down on every street."""
    s = Set('waag'); s.sky = .95; q = random.Random(31); W, D, F, Z1, Ze, th = 10.0, 9.0, .15, 4.1, 7.3, .42; HX, HY = W / 2, D / 2; S = dict(zip('seno', sides(W, D))); ar = lambda x: (x - 1.15, x + 1.15, F, 3.3)
    H0 = {'s': [ar(2.6), ar(7.4)], 'n': [ar(2.6), ar(7.4)], 'e': [ar(4.5)], 'o': [ar(4.5)]}; H1 = {'s': [2.0, 5.0, 8.0], 'n': [2.0, 5.0, 8.0], 'e': [2.4, 6.6], 'o': [2.4, 6.6]}
    for d in 'seno':
        M, L = S[d], W if d in 'sn' else D; b = MB(); B = []; w1 = [(x - .55, x + .55, Z1 + .8, Z1 + 2.45) for x in H1[d]]; ck.wallh(b, B, M, L, -1.0, F, [], 'ashlar', None, th, 1.8, 'trimstone'); ck.wallh(b, B, M, L, F, Z1, H0[d], lambda c, e: [(m, p, r) for m, p, r in (('ashlar', c, min(e, .95)), ('gevelr', max(c, .95), e)) if r - p > .01], 'whitel', th, 1.5, 'trimstone'); ck.wallh(b, B, M, L, Z1, Ze, w1, 'gevelr', 'whitel', th, 1.5, 'trimstone')
        for x0, x1, _, z in H0[d]: spits(b, M, x0, x1, z, .95, th, 'gevelr', 'whitel', round_=True); xm = (x0 + x1) / 2; [b.box((xm + 1.27 * math.cos(a), -.04, z - .95 + 1.08 * math.sin(a)), (.18, .12, .34), 'trimstone' if k % 2 == 0 else 'gevel', M=M, r=(0, 90 - math.degrees(a), 0)) for k, a in enumerate(np.linspace(0, math.pi, 13))]; [b.box((xm + sg * 1.26, -.05, (F + z - .95) / 2), (.2, .12, z - .95 - F), 'trimstone', M=M) for sg in (-1, 1)]
        for z, h, o in ((Z1 - .06, .22, .10), (Ze - .16, .3, .2)): b.box((L / 2, -o / 2, z), (L + (2 * o if d in 'sn' else 0), o, h), 'trimstone', M=M)
        for k in range(5): [b.box((x, -.02, F + 1.0 + k * .62), (.42 if k % 2 else .28, .06, .24), 'trimstone', M=M) for x in (.2, L - .2)]
        s.put(b, 'w' + d, 'fixed', 'brick', B); b = MB(); bx = []
        for x0, x1, z0, z1 in w1: x = (x0 + x1) / 2; [zandloper(b, M, x + sg * .88, .58, z0, z1) for sg in (-1, 1)]; b.box((x, -.05, z0 - .06), (1.3, .2, .12), 'trimstone', M=M); bx.append(mbox(M, (x, -.04, z0 - .06), (.65, .1, .06)))
        s.put(b, 'l' + d, 'fixed', 'wood', bx); [raam(s, f'r{d}{k}', M, (h[0] + h[1]) / 2, 1.1, h[2], h[3], th, q, (2, 4), .5, sill=None) for k, h in enumerate(w1)]
    b = MB(); B = []; ix, iy = HX - th, HY - th; ck.floor_(b, B, -ix, ix, -iy, iy, F, [], 'gevely', None, .3, 1.5); s.put(b, 'f0', 'fixed', 'brick', B); hole = (-ix, -ix + 1.54, -.55, 2.86); b = MB(); B = []; ck.floor_(b, B, -ix, ix, -iy, iy, Z1, [hole], 'floor', 'planks', .16, 1.5); [b.box((x, 0, Z1 - .28), (.24, D - .7, .26), 'oldcut') for x in (-1.6, 1.6)]; ck.floor_(b, B, -ix, ix, -iy, iy, Ze - .05, [], 'planks', 'whitel', .1, 1.8); s.put(b, 'f1', 'fixed', 'wood', B)
    flight(s, 'trap', T(-ix + .76, -2.6, F), 1.46, Z1 - F, 17, .32, (1,)); reling(s, 'gat', [[(-ix + 1.6, -.6, Z1), (-ix + 1.6, 2.7, Z1)], [(-ix, -.6, Z1), (-ix + 1.6, -.6, Z1)]], .95, 'oldcut', w=.06)
    b = MB(); B = []; dak4(b, B, HX, HY, Ze, 3.4, .45, 'schiefer', 1.6); s.put(b, 'dak', 'fixed', 'brick', B); b = MB(); B = []; z = Ze + 3.2  # little wooden tower with a clock
    b.box((0, 0, z + .5), (2.0, 2.0, 1.6), 'molenwit'); b.box((0, 0, z + 1.4), (2.3, 2.3, .16), 'molenwit'); [b.box((sx * .75, sy * .75, z + 2.2), (.18, .18, 1.5), 'molenwit') for sx in (-1, 1) for sy in (-1, 1)]; b.box((0, 0, z + 3.0), (2.1, 2.1, .18), 'molenwit'); b.lathe([(1.02, z + 3.1), (1.0, z + 3.5), (.55, z + 4.1), (.30, z + 4.5), (.34, z + 4.75), (.10, z + 5.3), (.02, z + 6.2)], 'tingreen', 8, smooth=False); b.lathe([(.32, z + 2.2), (.26, z + 2.42), (.16, z + 2.6), (0, z + 2.66)], 'brass', 12); b.lathe([(.30, z + 2.2), (0, z + 2.3)], 'dark', 12)
    [b.lathe([(.56, 0), (.56, .04), (0, .04)], 'dark', 20, T(rz=a) @ T(0, -1.0, z + .6, rx=90)) or [b.box((.46 * math.sin(k * math.pi / 6), -1.05, z + .6 + .46 * math.cos(k * math.pi / 6)), (.04, .02, .09), 'brass', r=(0, k * 30, 0), M=T(rz=a)) for k in range(12)] or strut(b, *[tuple(T(rz=a) @ V(p)) for p in ((0, -1.06, z + .6), (.26, -1.06, z + .75))], .05, .02, 'brass') or strut(b, *[tuple(T(rz=a) @ V(p)) for p in ((0, -1.06, z + .6), (-.1, -1.06, z + .98))], .04, .02, 'brass') for a in (0, 90, 180, 270)]; B.append(box(0, 0, z + 1.5, 1.0, 1.0, 1.6)); s.put(b, 'torentje', 'fixed', 'wood', B)
    # the scales: an iron beam from the ceiling, two platforms on chains, weights
    b = MB(); B = []; b.tube([(.3, 0, Z1 - .2), (.3, 0, 3.0)], .05, 'iron', 6); b.box((.3, 0, 2.95), (3.4, .09, .2), 'iron', ch=.03)
    for sg, dz in ((-1, .12), (1, -.02)): x = .3 + sg * 1.6; b.box((x, 0, .55 + dz), (1.15, 1.15, .07), 'planks'); [b.tube([(x, 0, 2.86), (x + sx * .5, sy * .5, .58 + dz)], .012, 'iron', 4) for sx in (-1, 1) for sy in (-1, 1)]; B.append(box(x, 0, .55 + dz, .57, .57, .06))
    [b.lathe([(.11, 0), (.11, .2), (.05, .22), (.05, .27), (0, .28)], 'iron', 10, T(1.9 + .25 * (k % 2), -.3 + .27 * (k // 2), .57)) for k in range(5)]; s.put(b, 'schaal', 'fixed', 'steel', B, inner=True); b = MB(); B = []; [stapel(b, B, x, y, F, rz, n, q) for x, y, rz, n in ((3.6, 3.2, 0, 6), (2.8, 3.4, 5, 4), (3.7, -3.0, 90, 5))]; sacks(b, B, -.2, 3.3, F, 6); s.put(b, 'waar', 'fixed', 'wood', B, inner=True)
    table(s, 't0', 1.0, 1.0, Z1, 1.8, .9, 12); chair(s, 'c0', .4, 1.9, Z1, 10); chair(s, 'c1', 2.2, .5, Z1, 100, 88); cupboard(s, 'k0', ix - .35, 0, Z1, -90, 1.2, mat='darkwood'); b = MB(); B = []  # sandbags under two windows
    for x, y, rz in ((0, -iy + .3, 0), (ix - .3, 2.1, 90)): A = T(x, y, Z1, rz=rz); [b.sphere((-.62 + k * .62 + (l % 2) * .3, 0, .1 + l * .18), .34, 'sakki', 9, 6, scale=(1, .62, .36), M=A) for l in range(3) for k in range(3 - l % 2)]; B.append(mbox(A, (0, 0, .28), (.95, .22, .3)))
    s.put(b, 'zakken', 'fixed', 'earth', B); s.mark('lamp', 0, 1.5, 3.6); s.mark('lamp', 1, 0, 6.7); return s
def kerk():
    """Village church: brick tower with bands of white stone, a lantern of wood and a slender spire; a nave with a wooden vault one can walk through. x along the nave, tower in the west."""
    s = Set('kerk'); s.sky = .9; q = random.Random(41); L, D, F, Ze, th = 26.0, 12.0, .15, 7.6, .55; HX, HY = L / 2, D / 2; S = dict(zip('seno', sides(L, D))); bay = 4.33; WX = [bay * (k + .5) for k in range(6)]; tw = 6.4; TX = -HX - tw / 2
    for d in 'sn':
        M = S[d]; b = MB(); B = []; dk = 0 if d == 's' else 5; hs = [(x - .8, x + .8, 2.1, 6.6) for k, x in enumerate(WX) if k != dk] + [(WX[dk] - .75, WX[dk] + .75, F, 3.1)]; ck.wallh(b, B, M, L, -1.0, F, [], 'geveld', None, th, 2); ck.wallh(b, B, M, L, F, Ze, hs, 'gevelr', 'whitel', th, 1.8, 'trimstone')
        for x0, x1, z0, z1 in hs:
            spits(b, M, x0, x1, z1, 1.35, th, 'gevelr', 'whitel')
            if z0 > 1: [b.box(((x0 + x1) / 2 + dx, .25, (z0 + z1 - .5) / 2), (.10, .16, z1 - z0 - .4), 'trimstone', M=M) for dx in (0,)]; [b.tube([((x0 + x1) / 2 + dx, .27, z0), ((x0 + x1) / 2 + dx, .27, z1 - .75)], .018, 'iron', 4, caps=False, M=M) for dx in (-.4, .4)]; [b.box(((x0 + x1) / 2, .27, z0 + .75 * k), (1.6, .03, .03), 'iron', M=M) for k in range(1, 5)]; b.box(((x0 + x1) / 2, -.03, z0 - .07), (1.9, .24, .14), 'trimstone', M=M)
        for k in range(7):
            x = min(max(bay * k, .45), L - .45); b.box((x, -.40, 2.4), (.8, .8, 6.8 + 0), 'gevelr', M=M); b.box((x, -.45, .1), (.92, .95, .9), 'geveld', M=M); b.add([(x - .44, -.86, 5.8), (x + .44, -.86, 5.8), (x + .44, .0, 6.9), (x - .44, .0, 6.9)], [(0, 1, 2, 3)], [[(0, 0), (.9, 0), (.9, 1.4), (0, 1.4)]], 'trimstone', False, M); [b.add([(x + sg * .4, -.8, 5.8), (x + sg * .4, 0, 5.8), (x + sg * .4, 0, 6.86)][::sg], [(0, 1, 2)], [[(0, 0), (.8, 0), (.8, 1.1)][::sg]], 'gevelr', False, M) for sg in (-1, 1)]; B.append(mbox(M, (x, -.40, 2.6), (.42, .42, 3.4)))
        b.box((L / 2, -.10, Ze - .12), (L, .2, .24), 'trimstone', M=M); s.put(b, 'w' + d, 'fixed', 'brick', B)
        g = MB()
        for x0, x1, z0, z1 in hs:
            for j in range(4):
                for u0, u1 in ((x0, (x0 + x1) / 2 - .05), ((x0 + x1) / 2 + .05, x1)):
                    if z0 > 1 and q.random() < .45: quad(g, [(u0, .28, z0 + j * .75), (u1, .28, z0 + j * .75), (u1, .28, z0 + j * .75 + .72), (u0, .28, z0 + j * .75 + .72)], 'glass', M, cell=9)
        s.put(g, 'gl' + d, 'window', 'glass', [mbox(M, (L / 2, .28, 4), (L / 2, .01, 1.5))], ghost=True, hp=8)
        b = MB(); H = M @ T(WX[dk] - .72, .1, 0, 0, 0, 112); b.box((.36, 0, F + 1.25), (.7, .06, 2.4), 'molengroen', M=H, grain=2); H2 = M @ T(WX[dk] + .72, .1, 0, 0, 0, -108); b.box((-.36, 0, F + 1.25), (.7, .06, 2.4), 'molengroen', M=H2, grain=2); s.put(b, 'dr' + d, 'door', 'wood', [mbox(H, (.36, 0, F + 1.25), (.35, .03, 1.2)), mbox(H2, (-.36, 0, F + 1.25), (.35, .03, 1.2))], hp=70)
    P = 50; rise = HY * math.tan(rad(P)); M = S['e']; b = MB(); B = []; ck.wallh(b, B, M @ T(th, 0), D - 2 * th, -1.0, Ze, [(D / 2 - th - 1.3, D / 2 - th + 1.3, 2.6, 7.3)], 'gevelr', 'whitel', th, 1.8, 'trimstone'); spits(b, M @ T(th, 0), D / 2 - th - 1.3, D / 2 - th + 1.3, 7.3, 1.9, th, 'gevelr', 'whitel'); flank(b, B, M, D, Ze, rise, th, 'gevelr', 'planks'); [b.box((D / 2 + dx, .25, 4.6), (.12, .16, 4.0), 'trimstone', M=M) for dx in (-.44, .44)]; [b.box((D / 2, .27, 2.6 + .9 * k), (2.6, .03, .03), 'iron', M=M) for k in range(1, 5)]
    for sg in (-1, 1): strut(b, tuple(M @ V((D / 2 + sg * (HY + .05), th / 2 - .05, Ze + .0))), tuple(M @ V((D / 2, th / 2 - .05, Ze + rise + .15))), th + .2, .2, 'trimstone')
    M = S['o']; ck.wallh(b, B, M @ T(th, 0), D - 2 * th, -1.0, Ze, [(D / 2 - th - 1.0, D / 2 - th + 1.0, F, 3.4)], 'gevelr', 'whitel', th, 1.8, 'trimstone'); flank(b, B, M, D, Ze, rise, th, 'gevelr', 'planks'); s.put(b, 'we', 'fixed', 'brick', B)
    b = MB(); B = []
    for sg in (-1, 1):
        A = along((0, sg * HY, Ze), (0, 0, Ze + rise)); LL = math.hypot(HY, rise); up = (A.to_3x3() @ V((0, 0, 1))).z > 0
        for k in range(7):
            for j in range(3): y0, y1 = -HX + .1 + (L - .2) * k / 7, -HX + .1 + (L - .2) * (k + 1) / 7; u0, u1 = -.45 + (LL + .45) * j / 3, -.45 + (LL + .45) * (j + 1) / 3; Q = [tuple(A @ V((u0, 0, .1)))[1:], tuple(A @ V((u1, 0, .1)))[1:]]; R4 = [(y0, *Q[0]), (y1, *Q[0]), (y1, *Q[1]), (y0, *Q[1])]; R4 = R4 if sg < 0 else R4[::-1]; b.add(R4, [(0, 1, 2, 3)], [[(p[0], u0 if i in ((0, 1) if sg < 0 else (2, 3)) else u1) for i, p in enumerate(R4)]], 'schiefer')
        B.append(mbox(A, (LL / 2 - .2, 0, .02), (LL / 2 + .2, HX - .1, .09)))
        # wooden vault inside
        N_ = 7; C = [((HY - th) * math.cos(a), Ze - .35 + 3.6 * math.sin(a)) for a in np.linspace(0, math.pi / 2, N_)]
        for k in range(6):
            for (y0, z0), (y1, z1) in zip(C, C[1:]): x0, x1 = -HX + th + (L - 2 * th) * k / 6, -HX + th + (L - 2 * th) * (k + 1) / 6; R4 = [(x0, sg * y0, z0), (x1, sg * y0, z0), (x1, sg * y1, z1), (x0, sg * y1, z1)]; R4 = R4[::-1] if sg < 0 else R4; b.add(R4, [(0, 1, 2, 3)], [[(p[0], p[2] - abs(p[1]) * .6) for p in R4]], 'planks')
    b.tube([(-HX + .1, 0, Ze + rise + .1), (HX - .1, 0, Ze + rise + .1)], .14, 'greypaint', 8); [b.tube([(x, sg * y, z) for y, z in C], .09, 'oldcut', 6, caps=False) for x in [-HX + bay * k for k in range(1, 6)] for sg in (-1, 1)]; [b.box((x, 0, Ze - .4), (.2, D - 1.0, .24), 'oldcut') for x in [-HX + bay * k for k in range(1, 6)]]; B += [box(x, 0, Ze - .4, .1, HY - .5, .12) for x in [-HX + bay * k for k in range(1, 6)]]; s.put(b, 'dak', 'fixed', 'brick', B)
    # tower
    b = MB(); B = []; Tz = 17.5; S4 = [T(TX, 0) @ m for m in sides(tw, tw)]; tt = .8
    for k, d in enumerate('seno'):
        M = S4[k]; l = tw if d in 'sn' else tw - 2 * tt; A = M if d in 'sn' else M @ T(tt, 0); hs = [(l / 2 - 1.0, l / 2 + 1.0, F, 3.4)] if d in 'eo' else []; bel = [(l / 2 + dx - .45, l / 2 + dx + .45, 13.6, 16.4) for dx in (-.8, .8)]; mid = [(l / 2 - .35, l / 2 + .35, 8.2, 9.8)] if d != 'e' else []
        ck.wallh(b, B, A, l, -1.0, F, [], 'geveld', None, tt, 3); ck.wallh(b, B, A, l, F, 10.6, hs + mid, 'gevelr', 'whitel', tt, 2.2, 'trimstone'); ck.wallh(b, B, A, l, 10.6, Tz, bel, 'gevelr', 'dark', tt, 2.2, 'trimstone'); [spits(b, A, a, e, z, 1.0 if a > .9 and z < 4 else .6, tt, 'gevelr', 'whitel') for a, e, c, z in hs + bel + mid]
        for z in [1.3 + 1.05 * i for i in range(15)]: (z < 16.9) and [b.box(((a + e) / 2, -.02, z), (e - a, .05, .2), 'trimstone', M=M) for a, e in (((0, tw),) if not any(h[2] - .1 < z < h[3] + .1 for h in hs + bel + mid) else ((0, tw / 2 - 1.35), (tw / 2 + 1.35, tw)))]
        for z in (10.6, Tz): b.box((tw / 2, -.12, z), (tw + .46, .3, .26), 'trimstone', M=M)
        for a, e, c, z in bel: [b.box(((a + e) / 2, .3, c + .2 + .36 * i), (e - a, .3, .05), 'oldcut', M=A, r=(-32, 0, 0)) for i in range(7)]
        for x in (.45, tw - .45): b.box((x, -.28, 2.2), (.9, .56, 6.4), 'gevelr', M=M); b.box((x, -.3, 5.5), (.98, .66, .16), 'trimstone', M=M, r=(24, 0, 0)); B.append(mbox(M, (x, -.28, 2.2), (.45, .28, 3.2)))
        if d != 'e': b.lathe([(.95, 0), (.95, .05), (0, .05)], 'dark', 24, M @ T(tw / 2, -.02, 11.95, rx=90)); [b.box((tw / 2 + .78 * math.sin(i * math.pi / 6), -.09, 11.95 + .78 * math.cos(i * math.pi / 6)), (.05, .02, .16), 'brass', r=(0, i * 30, 0), M=M) for i in range(12)]; strut(b, tuple(M @ V((tw / 2, -.1, 11.95))), tuple(M @ V((tw / 2 + .42, -.1, 12.2))), .08, .02, 'brass'); strut(b, tuple(M @ V((tw / 2, -.1, 11.95))), tuple(M @ V((tw / 2 - .15, -.1, 12.62))), .06, .02, 'brass'); b.lathe([(.95, -.02), (1.06, -.02), (1.06, .1), (.95, .1)], 'trimstone', 24, M @ T(tw / 2, 0, 11.95, rx=90))
    B.append(box(TX, 0, 13.9, 2.4, 2.4, 3.3)); quad(b, [(TX - 2.4, 2.4, 4.6), (TX + 2.4, 2.4, 4.6), (TX + 2.4, -2.4, 4.6), (TX - 2.4, -2.4, 4.6)], 'planks'); B.append(box(TX, 0, 4.7, 2.4, 2.4, .1)); s.put(b, 'toren', 'fixed', 'brick', B); b = MB(); B = []
    O = T(TX, 0); b.box((TX, 0, Tz + .1), (tw + .3, tw + .3, .1), 'greypaint'); reling(s, 'balu', [[(TX - 3.2, -3.2, Tz + .15), (TX + 3.2, -3.2, Tz + .15), (TX + 3.2, 3.2, Tz + .15), (TX - 3.2, 3.2, Tz + .15), (TX - 3.2, -3.2, Tz + .15)]], 1.0, 'molenwit', w=.12, step=.8, hp=400)
    b.lathe([(2.3, Tz + .1), (2.3, Tz + 1.0), (2.15, Tz + 1.1), (2.15, Tz + 1.25)], 'molenwit', 8, O, smooth=False); [b.box((2.0 * math.cos(rad(22.5 + 45 * k)), 2.0 * math.sin(rad(22.5 + 45 * k)), Tz + 2.6), (.34, .34, 2.8), 'molenwit', M=O, r=(0, 0, 22.5 + 45 * k)) for k in range(8)]; b.lathe([(2.35, Tz + 4.0), (2.5, Tz + 4.15), (2.5, Tz + 4.35), (2.1, Tz + 4.5), (1.75, Tz + 5.2), (1.15, Tz + 5.9), (.95, Tz + 6.3), (.95, Tz + 7.4)], 'greypaint', 8, O, smooth=False); b.lathe([(1.25, Tz + 7.4), (1.25, Tz + 7.55), (.95, Tz + 7.7), (1.05, Tz + 8.2), (.72, Tz + 9.0), (.34, Tz + 9.8), (.20, Tz + 11.5), (.05, Tz + 14.6)], 'greypaint', 8, O, smooth=False); b.lathe([(0, 0), (.2, .1), (.2, .3), (0, .4)], 'brass', 10, O @ T(0, 0, Tz + 14.5)); b.tube([(TX, 0, Tz + 14.8), (TX, 0, Tz + 16.0)], .03, 'iron', 5); b.box((TX + .1, 0, Tz + 15.5), (.7, .03, .28), 'brass'); b.lathe([(.7, Tz + 2.0), (.62, Tz + 2.4), (.4, Tz + 2.9), (0, Tz + 3.0)], 'brass', 14, O); b.box((TX, 0, Tz + 3.2), (4.2, .2, .22), 'oldcut'); B += [box(TX, 0, Tz + .6, 2.3, 2.3, .6), box(TX, 0, Tz + 4.6, 1.9, 1.9, .7), box(TX, 0, Tz + 7, .9, .9, 2.0), box(TX, 0, Tz + 11, .3, .3, 3.4)]; s.put(b, 'spits', 'fixed', 'wood', B)
    # inside: grave slabs, pews on both sides of the aisle, pulpit, brass chandeliers
    b = MB(); B = []; ck.floor_(b, B, -HX + .3, HX - .3, -HY + .3, HY - .3, F, [], lambda x, y: 'ashlar' if abs(y) < 1.1 else 'granite', None, .3, 1.6); quad(b, [(TX - 2.4, -2.4, F), (TX + 3.3, -2.4, F), (TX + 3.3, 2.4, F), (TX - 2.4, 2.4, F)], 'ashlar'); B.append(box(TX + .3, 0, F - .15, 3.2, 2.4, .15)); s.put(b, 'vloer', 'fixed', 'stone', B)
    b = MB(); B = []
    for k in range(9):
        for sg in (-1, 1):
            x = -6.6 + k * 1.45 + q.uniform(-.05, .05)
            if (k, sg) in ((3, 1), (6, -1)): continue
            tip = (k, sg) in ((2, -1), (7, 1)); A = T(x, sg * 3.05, F, rz=q.uniform(-2, 2) + (12 if tip else 0)); b.box((0, 0, .45), (.42, 3.3, .05), 'darkwood', M=A); b.box((-.24, 0, .78), (.05, 3.3, .55), 'darkwood', M=A, grain=1); [b.box((-.02, e * 1.62, .5), (.55, .06, 1.0), 'darkwood', M=A, ch=.01) for e in (-1, 1)]; B.append(mbox(A, (-.05, 0, .5), (.27, 1.65, .5)))
    b.lathe([(.18, F), (.18, 1.3), (.62, 1.7), (.72, 1.9), (.72, 2.75), (.78, 2.8), (.70, 2.82), (.70, 1.95), (0, 1.9)], 'darkwood', 6, T(9.0, -3.9), smooth=False); b.lathe([(.98, 4.3), (1.02, 4.45), (.2, 4.9), (0, 5.4)], 'darkwood', 6, T(9.0, -3.9), smooth=False); b.box((9.0, -4.7, 3.4), (.9, .08, 2.2), 'darkwood'); B.append(box(9.0, -3.9, 1.5, .55, .55, 1.4)); [strut(b, (9.75 + .3 * i, -3.9, F + .3 * (6 - i)), (9.75 + .3 * i + .28, -3.9, F + .3 * (6 - i)), .7, .05, 'darkwood') for i in range(6)]; b.box((10.8, 0, F + .5), (1.0, 2.6, 1.0), 'darkwood', ch=.02); b.box((10.8, 0, F + 1.03), (1.15, 2.8, .06), 'linen'); B.append(box(10.8, 0, F + .52, .55, 1.35, .53))
    s.put(b, 'banken', 'fixed', 'wood', B, inner=True); b = MB()
    for x in (-5, 3.6): b.tube([(x, 0, Ze + 2.9), (x, 0, 4.3)], .012, 'iron', 4); b.sphere((x, 0, 4.1), .2, 'brass', 10, 7); [b.tube([(x, 0, 4.0), (x + .4 * math.cos(a), .4 * math.sin(a), 3.85), (x + .7 * math.cos(a), .7 * math.sin(a), 4.1)], .015, 'brass', 5) or b.lathe([(.05, 4.1), (.02, 4.12), (.02, 4.28)], 'linen', 6, T(x + .7 * math.cos(a), .7 * math.sin(a))) for a in [k * math.pi / 4 for k in range(8)]]
    s.put(b, 'kronen', 'window', 'steel', [box(-5, 0, 4.1, .6, .6, .2)], ghost=True, inner=True, hp=30); [s.mark('lamp', x, 0, 6.5) for x in (-8, 0, 8)]; return s
def stolp():
    """Farm of North Holland: everything, people, cows and hay, under one great pyramid of a roof, 17 x 17 m. Living rooms in the north, stable in the east, threshing floor in the west, the hay in the middle between four posts. A loft above the rooms."""
    s = Set('stolp'); s.sky = .9; q = random.Random(51); W, F, Z, P, th = 17.0, .12, 3.0, 47, .34; H = W / 2; S = dict(zip('seno', sides(W, W))); rise = H * math.tan(rad(P)); g = (F + .85, F + 2.1); iy = 3.0  # wall between rooms and barn
    U = lambda d, p: {'s': p + H, 'n': H - p, 'e': p + H, 'o': H - p}[d]
    WN = {'n': [(-6.6, 1.0, *g), (-4.2, 1.0, *g), (2.2, 1.0, *g), (4.6, 1.0, *g), (6.8, 1.0, *g)], 'e': [(5.6, 1.0, *g), (-1.2, .8, F + 1.4, F + 2.1), (-3.6, .8, F + 1.4, F + 2.1), (-6.0, .8, F + 1.4, F + 2.1)], 'o': [(5.6, 1.0, *g), (-1.0, .8, F + 1.4, F + 2.1)], 's': [(-1.5, .8, F + 1.4, F + 2.1), (1.2, .8, F + 1.4, F + 2.1)]}; DR = {'n': [(-1.0, 1.1, F + 2.25)], 's': [(-5.6, 2.7, 2.95), (5.4, 1.2, F + 2.15)], 'e': [(1.4, 1.2, F + 2.15)], 'o': [(-4.4, 1.3, F + 2.2)]}
    for d in 'seno':
        M = S[d]; hs = [(U(d, p) - w / 2, U(d, p) + w / 2, a, e) for p, w, a, e in WN[d]] + [(U(d, p) - w / 2, U(d, p) + w / 2, F, z) for p, w, z in DR[d]]; b = MB(); B = []; e0 = 0 if d in 'sn' else th; A = M if d in 'sn' else M @ T(th, 0); hs2 = [(a - e0, e - e0, c, f) for a, e, c, f in hs]; l = W - 2 * e0; ck.wallh(b, B, A, l, -1.2, .5, [h for h in hs2 if h[2] < .3], 'geveld', None, th, 2.0, 'trimstone'); ck.wallh(b, B, A, l, .5, Z, [(a, e, max(.5, c), f) for a, e, c, f in hs2], 'gevel', 'whitel', th, 1.7, 'trimstone'); ck.wallh(b, [], A, l, F, .5, [h for h in hs2 if h[2] < .3], None, 'whitel', th, 2.0)
        [b.box((U(d, p), -.03, a - .05), (w + .16, .18, .1), 'trimstone', M=M) for p, w, a, e in WN[d]]; s.put(b, 'w' + d, 'fixed', 'brick', B)
        for k, (p, w, a, e) in enumerate(WN[d]): big = w > .9; raam(s, f'r{d}{k}', M, U(d, p), w, a, e, th, q, (2, 4) if big else (3, 1), .5, frame='molenwit' if big else 'molengroen', sill=None); big and luik(s, f'l{d}{k}', M, U(d, p), w + .1, a, e, open_=172)
        for k, (p, w, z) in enumerate(DR[d]):
            b = MB(); [b.box((U(d, p) + sg * (w / 2 - .04), .1, (F + z) / 2), (.09, .16, z - F), 'molenwit', M=M) for sg in (-1, 1)]; b.box((U(d, p), .1, z - .05), (w, .16, .1), 'molenwit', M=M); s.put(b, f'k{d}{k}', 'fixed', 'wood', [mbox(M, (U(d, p), .1, z - .05), (w / 2, .08, .05))])
            for sg in ((-1, 1) if w > 2 else (1,)): lw = w / 2 if w > 2 else w - .1; hx = M @ T(U(d, p) + sg * (w / 2 - .04), -.06, 0, 0, 0, sg * 122); b = MB(); b.box((-sg * lw / 2, 0, (F + z) / 2), (lw - .03, .05, z - F - .08), 'molengroen', M=hx, grain=2); [b.box((-sg * lw / 2, sy * .035, h), (lw - .08, .02, .12), 'molenwit', M=hx) for h in (F + .3, z - .4) for sy in (-1, 1)]; s.put(b, f'd{d}{k}{sg > 0:d}', 'door', 'wood', [mbox(hx, (-sg * lw / 2, 0, (F + z) / 2), (lw / 2, .03, (z - F) / 2))], hp=70)
    # roof: reed, and a mirror of red tiles on the front; a hole where a shell went in
    ov = .5; t = math.tan(rad(P)); X = H + ov; z0 = Z - ov * t; zt = Z + rise; hole = ('e', 3, 3)
    for d in 'seno':
        A = T(rz={'s': 0, 'e': 90, 'n': 180, 'o': 270}[d]); n = 9; b = MB(); B = []; pt = lambda u, r: (u * X * (1 - r), -X * (1 - r), z0 + (zt - z0) * r); LL = math.hypot(X, zt - z0)
        for j in range(n):
            r0, r1 = j / n, (j + 1) / n; m = max(1, n - j)
            for i in range(m):
                u0, u1 = -1 + 2 * i / m, -1 + 2 * (i + 1) / m; c = ((u0 + u1) / 2 * X * (1 - (r0 + r1) / 2)); 
                if d == 'e' and math.hypot(c + 3.0, (r0 + r1) / 2 * LL - 3.4) < 1.5: [b.box((c + dx, 0, 0), (.09, .12, q.uniform(.5, 1.0)), 'oldcut', M=A @ T(0, -X * (1 - r0), z0 + (zt - z0) * r0) @ T(rx=P - 90)) for dx in (-.4, .4)]; continue
                Q = [pt(u0, r0), pt(u1, r0), pt(u1, r1), pt(u0, r1)] if j < n - 1 else [pt(-1, r0), pt(1, r0), (0, 0, zt)]; dz = (0, -.24 * math.sin(rad(P)), .24 * math.cos(rad(P))); tile = d == 'n' and abs(c) < 3.4 * (1.15 - (r0 + r1) / 2) and r0 > .05 and r1 < .85
                th_ = .30 if not tile else .20; O = [(p[0], p[1] - th_ * math.sin(rad(P)), p[2] + th_ * math.cos(rad(P))) for p in Q]; uv = [((p[2] - z0) / math.sin(rad(P)), p[0]) for p in Q]; b.add(O, [tuple(range(len(O)))], [uv if not tile else [(v_, u_) for u_, v_ in uv]], 'tiles' if tile else 'riet', False, A); b.add(Q[::-1], [tuple(range(len(Q)))], [[(p[0], p[2]) for p in Q[::-1]]], 'planks', False, A); w_ = X * (1 - (r0 + r1) / 2) * (u1 - u0) / 2
                B.append(mbox(A @ T(c, -X * (1 - (r0 + r1) / 2), z0 + (zt - z0) * (r0 + r1) / 2) @ T(rx=P), (0, 0, .12), (w_, LL / n / 2, .14)))
                if tile and (r0 < .16): b.add([O[0], O[1], (O[1][0], O[1][1] + .12, O[1][2] - .14), (O[0][0], O[0][1] + .12, O[0][2] - .14)][::-1], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, .2), (0, .2)]], 'molenwit', False, A)
        E0, E1 = pt(-1, 0), pt(1, 0); o = lambda p, k: (p[0], p[1] - k * math.sin(rad(P)), p[2] + k * math.cos(rad(P))); quad(b, [E0, E1, o(E1, .3), o(E0, .3)], 'riet', A, [(0, 0), (0, 3), (.3, 3), (.3, 0)], 9); b.box((0, -X + .06, z0 - .05), (2 * X, .1, .16), 'molenwit', M=A); s.put(b, 'dak' + d, 'fixed', 'wood', B)
    b = MB(); [b.tube([(sx * (X + .12), sy * (X + .12), z0 + .20), (0, 0, zt + .32)], [.24, .3], 'rietoud', 8) for sx in (-1, 1) for sy in (-1, 1)]; b.box((0, .9, zt - .1), (.9, .7, 2.2), 'gevel'); b.box((0, .9, zt + 1.05), (1.05, .85, .14), 'trimstone'); s.put(b, 'nok', 'fixed', 'brick', [box(0, .9, zt - .1, .45, .35, 1.2)])
    # the frame: four great posts, beams, braces
    b = MB(); B = []; K = 3.0; zb = Z + (H - K) * t - .45
    for sx in (-1, 1):
        for sy in (-1, 1): b.box((sx * K, sy * K - .2 * (sy > 0), zb / 2), (.34, .34, zb), 'oldcut', ch=.02); B.append(box(sx * K, sy * K - .2 * (sy > 0), zb / 2, .17, .17, zb / 2)); strut(b, (sx * K, sy * (K - .2), zb - 1.5), (sx * K, sy * (K - 1.5), zb - .1), .16, .2, 'oldcut'); strut(b, (sx * K, sy * (K - .2), zb - 1.5), (sx * (K - 1.4), sy * (K - .2), zb - .1), .16, .2, 'oldcut'); strut(b, (sx * K, sy * (K - .2), Z + .2), (sx * (H - .2), sy * (K - .2), Z - .2), .16, .22, 'oldcut')
    for sg in (-1, 1): b.box((sg * K, -.1, zb), (.26, 2 * K + .6, .3), 'oldcut'); b.box((0, sg * K - .2 * (sg > 0), zb + .02), (2 * K + .6, .26, .3), 'oldcut')
    s.put(b, 'vierkant', 'fixed', 'wood', B); b = MB(); B = []; ck.floor_(b, B, -H + .2, H - .2, -H + .2, H - .2, F, [], lambda x, y: ('checker' if abs(x + 1) < 1.2 else 'floor') if y > iy else 'gevely' if x < -3 or x > 5.4 else 'loam', None, .4, 1.9); s.put(b, 'vloer', 'fixed', 'brick', B)
    # rooms in the north: passage from the front door into the barn, parlour in the west, kitchen in the east; loft above
    b = MB(); B = []; ZL = 2.85; ck.wallh(b, B, T(-H + th, iy - .07), W - 2 * th, F, ZL, [(U('s', -1.0) - th - .55, U('s', -1.0) - th + .55, F, F + 2.15), (U('s', 5.8) - th - .5, U('s', 5.8) - th + .5, F, F + 2.1)], 'planks', 'whitel', .14, 1.8, 'oldcut')
    for x, dy in ((-2.1, 1.2), (.05, 3.3)): ck.wallh(b, B, T(x, iy + .07, rz=90), H - th - iy - .07, F, ZL, [(dy, dy + 1.0, F, F + 2.1)], 'whitel', 'greenl' if x > 0 else 'whitel', .12, 1.8, 'molenwit')
    s.put(b, 'schotten', 'fixed', 'brick', B); b = MB(); B = []; ck.floor_(b, B, -H + .5, H - .5, iy - .2, H - .5, ZL + .14, [], 'planks', 'whitel', .14, 1.7); s.put(b, 'zolder', 'fixed', 'wood', B); flight(s, 'trap', T(4.0, iy - .2 - 4.1, F), 1.05, ZL + .14 - F, 12, .34, (-1, 1)); reling(s, 'zr', [[(-7.6, iy - .15, ZL + .14), (3.4, iy - .15, ZL + .14)], [(4.6, iy - .15, ZL + .14), (7.4, iy - .15, ZL + .14)]], .95, 'oldcut', w=.07)
    # hay between the posts, stalls, a farm cart's wheel, tools
    b = MB(); B = []; [pillow(b, x, x + a, y, y + d_, z, h, seed=k, mat='hay') for k, (x, y, a, d_, z, h) in enumerate(((-2.6, -2.6, 2.7, 2.8, F, 2.0), (.0, -2.4, 2.4, 2.2, F, 1.35), (-2.4, -2.2, 2.2, 2.0, F + 1.8, .8), (-2.5, .2, 1.9, 1.4, F, .8), (-5.8, 4.3, 2.4, 1.6, ZL + .14, .8)))]; B += [box(-1.25, -1.2, F + .95, 1.25, 1.3, .95), box(1.2, -1.3, F + .62, 1.1, 1.0, .62), box(-1.5, .9, F + .35, .8, .6, .35), box(-4.6, 5.1, ZL + .5, 1.0, .7, .36)]; s.put(b, 'hooi', 'fixed', 'hay', B)
    b = MB(); B = []; [b.box((6.9, y, F + .7), (2.4, .06, 1.2), 'planks', grain=0) or b.box((5.75, y, F + .8), (.14, .14, 1.6), 'oldcut') or B.append(box(6.9, y, F + .7, 1.2, .04, .65)) for y in (-6.6, -4.9, -3.2, -1.5)]; b.box((7.9, -4.0, F + .25), (.5, 5.4, .5), 'gevel'); B.append(box(7.9, -4.0, F + .25, .25, 2.7, .25)); [pillow(b, 6.0, 7.5, y, y + 1.3, F, .16, seed=int(y * 3), mat='hay') for y in (-6.3, -4.6, -2.9)]; s.put(b, 'stal', 'fixed', 'wood', B, inner=True)
    b = MB(); B = []; stapel(b, B, -7.6, .4, F, 90, 5, q); stapel(b, B, -7.6, 1.3, F, 88, 3, q); sacks(b, B, -4.3, 2.3, F, 7); s.put(b, 'erf', 'fixed', 'wood', B, inner=True)
    table(s, 't0', 3.6, 5.6, F, 1.9, .95, 90); [chair(s, f'c{k}', x, y, F, r, tp) for k, (x, y, r, tp) in enumerate(((2.7, 5.2, 95, 0), (2.7, 6.2, 80, 0), (4.6, 5.9, 268, 0), (5.2, 4.4, 30, 88)))]; b = MB(); b.box((7.6, 5.0, F + .9), (.9, 2.0, 1.8), 'kaakeli'); b.box((7.75, 5.0, F + 2.2), (.6, 1.4, 1.0), 'whitel'); b.box((7.13, 5.0, F + .45), (.05, .9, .7), 'iron'); s.put(b, 'haard', 'fixed', 'brick', [box(7.6, 5.0, F + .9, .45, 1.0, .9), box(7.75, 5.0, F + 2.2, .3, .7, .5)]); bed(s, 'b0', -7.2, 6.8, F, 0) ; dresser(s, 'dr', -2.55, 6.4, F, -90, 1.2); tallclock(s, 'kl', -7.85, 3.9, F, 90); table(s, 't1', -4.9, 5.6, F, 1.2, 1.2, 8); chair(s, 'c8', -4.0, 5.8, F, 268); chair(s, 'c9', -5.0, 4.7, F, 170); cupboard(s, 'ka', .45, 7.0, F, 90, 1.1, mat='laden')
    [s.mark('lamp', *p) for p in ((3.6, 5.6, 2.4), (-5, 5.6, 2.4), (-4, -4, 3.6), (4, -3, 3.4), (0, 6, ZL + 2))]; return s
# ------------------------------------------------------------------ water: lock, bridges, quays, the gate under the wall
def sluis():
    """Ship lock, 36 m of brick walls with a chamber 8 m wide, two pairs of gates one can walk over, stairs out of the water. z = 0 is the ground beside it; x runs from the canal (west) to the lake (east)."""
    s = Set('sluis', ground=False); s.sky = .95; q = random.Random(61); HL, Y0, Y1, DP = 18.0, 4.0, 5.35, 3.4; b = MB(); B = []
    for sg in (-1, 1):
        M = T(0, 0) if sg > 0 else T(rz=180); n = 12
        for k in range(n):  # wall towards the water, dark and green where it is wet
            x0, x1 = -HL + 2 * HL * k / n, -HL + 2 * HL * (k + 1) / n
            for z0, z1, m in ((-DP, -1.7, 'tar2'), (-1.7, -.9, 'geveld'), (-.9, -.32, 'gevel')): quad(b, [(x0, Y0, z0), (x1, Y0, z0), (x1, Y0, z1), (x0, Y0, z1)][::1], m, M, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 1.5)
            b.box(((x0 + x1) / 2, Y0 + .30, -.15), (x1 - x0 - .02, .72, .34), 'ashlar', M=M, ch=.02); quad(b, [(x0, Y0 + .66, .012), (x1, Y0 + .66, .012), (x1, Y1, .012), (x0, Y1, .012)], 'klinker', M, cell=1.5)
        [b.box((x, Y0 - .06, -1.35), (.24, .16, 2.4), 'oldcut', M=M, grain=2) for x in (-15.5, -13, -6.6, -4, -1.3, 1.3, 13, 15.5)]; quad(b, [(-HL, Y0 - .06, -DP), (-HL, Y1, -DP), (-HL, Y1, 0), (-HL, Y0 - .06, 0)][::-1], 'gevel', M, cell=1.5); quad(b, [(HL, Y0 - .06, -DP), (HL, Y1, -DP), (HL, Y1, 0), (HL, Y0 - .06, 0)], 'gevel', M, cell=1.5); B.append(mbox(M, (0, (Y0 + Y1) / 2, -DP / 2), (HL, (Y1 - Y0) / 2, DP / 2)))
        for x in (-HL, HL):  # wing walls where the canal grows wide
            for z0, z1, m in ((-DP, -.9, 'geveld'), (-.9, -.28, 'gevel')): P = [(x, Y0, z0), (x, 10.5, z0), (x, 10.5, z1), (x, Y0, z1)]; quad(b, P if x > 0 else P[::-1], m, M, cell=1.5)
            b.box((x - math.copysign(.62, x), 7.95, -.15), (1.32, 5.1, .34), 'ashlar', M=M); B.append(mbox(M, (x - math.copysign(.65, x), 7.3, -DP / 2), (.65, 3.2, DP / 2)))
        for x in (-16, -6, 6, 16): b.lathe([(.13, 0), (.13, .34), (.2, .42), (.2, .5), (0, .54)], 'iron', 10, M @ T(x, Y0 + .95)); B.append(mbox(M, (x, Y0 + .95, .26), (.16, .16, .27)))
        # stair out of the chamber
        n = 10; h = 2.9 / n
        for i in range(n): x = 5.6 - i * .42 if sg > 0 else -5.6 + i * .42; X = 5.6 - i * .42; b.box((X, Y0 - .55, -2.9 + (i + 1) * h - 1.0), (.42, 1.1, 2.0), 'ashlar', M=M); B.append(mbox(M, (X, Y0 - .55, -2.9 + (i + 1) * h - 1.0), (.21, .55, 1.0)))
    s.put(b, 'kolk', 'fixed', 'stone', B)
    for g, gx in enumerate((-9.6, 9.6)):  # gates: two leaves that lean on one another against the higher water, a foot bridge on them, long white beams to push
        b = MB(); B = []; a = 9
        for sg in (-1, 1):
            M = T(gx, sg * 4.1, 0, 0, 0, (180 if sg > 0 else 0) + (90 if sg < 0 else 90) + (a if sg < 0 else -a)) if False else along((gx, sg * 4.12, 0), (gx - .66, 0, 0)); L = math.hypot(4.12, .66); [b.box((L * (k + .5) / 9, 0, -1.55), (L / 9 - .015, .16, 3.4), 'teer', M=M, grain=2) for k in range(9)]; [b.box((L / 2, sy * .12, z), (L, .12, .26), 'oldcut', M=M) for z in (-2.9, -1.9, -.9, .02) for sy in (-1, 1)]; [b.box((x, 0, -1.4), (.26, .34, 3.7), 'oldcut', M=M) for x in (.14, L - .12)]
            o = -.27 * (1 if (M.to_3x3() @ V((0, 1, 0))).x > 0 else -1); B.append(mbox(M, (L / 2, 0, -1.55), (L / 2, .17, 1.7))); [b.box((L * (k + .5) / 14 - .02, o, .21), (L / 14 - .015, 1.42, .06), 'oldcut', M=M, grain=1) for k in range(14)]; [b.box((x, o, .11), (.12, 1.3, .13), 'oldcut', M=M) for x in (.3, L / 2, L - .4)]; B.append(mbox(M, (L / 2, o, .19), (L / 2 + .1, .71, .05)))
            pts = [tuple(M @ V((x, 0, .23))) for x in (.1, L)]; pts = [(p[0] + .40, p[1], p[2]) for p in pts]; reling(s, f'gr{g}{sg > 0:d}', [pts], .95, 'molenwit', w=.06, step=1.3)
            b.box((gx + .35, sg * 6.4, .80), (.34, 5.0, .34), 'molenwit', r=(0, 0, sg * 3), grain=1, ch=.03); b.box((gx + .22, sg * 4.25, .45), (.34, .34, 1.1), 'oldcut'); b.box((gx + .48, sg * 8.75, .80), (.40, .5, .42), 'teer'); B.append(box(gx + .35, sg * 6.6, .8, .2, 2.4, .2)); B.append(box(gx + .22, sg * 4.25, .4, .17, .17, .5)); b.box((gx - .10, sg * 2.0, .70), (.12, .12, 1.0), 'iron'); b.tube([(gx - .10, sg * 2.0 - .3, 1.1), (gx - .10, sg * 2.0 + .3, 1.1)], .025, 'iron', 5)
        s.put(b, f'deur{g}', 'fixed', 'wood', B)
    return s
def sluiswachter():
    """The lock keeper's little white house, 7.4 x 6 m, two rooms, a door in the north and one in the south; hip roof with red tiles."""
    s = Set('sluiswachter'); s.sky = .95; q = random.Random(63); W, D, F, Z, th = 7.4, 6.0, .18, 2.95, .3; HX, HY = W / 2, D / 2; S = dict(zip('seno', sides(W, D))); w1 = (F + .8, F + 2.1); WN = {'s': [(5.6, 1.1)], 'n': [(1.7, 1.1), (5.9, .9)], 'e': [(3.0, 1.2)], 'o': [(3.0, 1.2)]}; DR = {'s': [(2.4, 1.1)], 'n': [(3.7, 1.1)]}
    for d in 'seno':
        M, L = S[d], W if d in 'sn' else D; e0 = 0 if d in 'sn' else th; A = M @ T(e0, 0); hs = [(x - w / 2 - e0, x + w / 2 - e0, *w1) for x, w in WN[d]] + [(x - w / 2 - e0, x + w / 2 - e0, F, F + 2.15) for x, w in DR.get(d, [])]; b = MB(); B = []; ck.wallh(b, B, A, L - 2 * e0, -1.0, .45, [h for h in hs if h[2] < .3], 'teer', None, th, 2); ck.wallh(b, B, A, L - 2 * e0, .45, Z, [(a, e, max(.45, c), f) for a, e, c, f in hs], 'whitel', 'greenl', th, 1.6, 'whitel'); ck.wallh(b, [], A, L - 2 * e0, F, .45, [h for h in hs if h[2] < .3], None, 'greenl', th, 2); s.put(b, 'w' + d, 'fixed', 'brick', B)
        for k, (x, w) in enumerate(WN[d]): raam(s, f'r{d}{k}', M, x, w, *w1, th, q, (2, 3), .6); luik(s, f'l{d}{k}', M, x, w + .1, *w1, open_=172)
        for x, w in DR.get(d, []): b = MB(); [b.box((x + sg * (w / 2 - .04), .1, F + 1.08), (.08, .14, 2.16), 'molenwit', M=M) for sg in (-1, 1)]; b.box((x, .1, F + 2.11), (w, .14, .09), 'molenwit', M=M); s.put(b, 'k' + d, 'fixed', 'wood', [mbox(M, (x, .1, F + 2.11), (w / 2, .07, .05))]); b = MB(); H = M @ T(x - w / 2 + .05, -.02, 0, 0, 0, -112); b.box((w / 2 - .05, 0, F + 1.05), (w - .12, .05, 2.05), 'molengroen', M=H, grain=2); s.put(b, 'd' + d, 'door', 'wood', [mbox(H, (w / 2 - .05, 0, F + 1.05), (w / 2 - .06, .03, 1.0))], hp=60)
    b = MB(); B = []; ck.floor_(b, B, -HX + th, HX - th, -HY + th, HY - th, F, [], 'checker', None, .3, 1.6); s.put(b, 'vloer', 'fixed', 'stone', B); b = MB(); B = []; ck.floor_(b, B, -HX + .1, HX - .1, -HY + .1, HY - .1, Z, [], 'planks', 'whitel', .1, 1.8); dak4(b, B, HX, HY, Z, 2.9, .45, 'tiles', .7); b.box((1.1, .3, Z + 2.5), (.6, .6, 1.9), 'gevel'); b.box((1.1, .3, Z + 3.5), (.72, .72, .1), 'trimstone'); B.append(box(1.1, .3, Z + 2.4, .3, .3, 1.0)); s.put(b, 'dak', 'fixed', 'brick', B); b = MB(); B = []; ck.wallh(b, B, T(.9, -HY + th, rz=90), D - 2 * th, F, Z - .1, [(3.0, 4.1, F, F + 2.1)], 'greenl', 'whitel', .12, 1.6, 'molenwit'); s.put(b, 'schot', 'fixed', 'brick', B)
    table(s, 't0', -1.9, .6, F, 1.3, .8, 0); chair(s, 'c0', -1.9, 1.4, F, 4); chair(s, 'c1', -2.9, .4, F, 95); bed(s, 'b0', HX - th - .55, -1.4, F, 0); roundstove(s, 'kachel', .35, -2.1, F, Z - F - .1, .25, 180); b = MB(); b.box((-1.2, -HY - .32, F + .42), (1.7, .4, .06), 'molengroen'); [b.box((-1.2 + k * .7, -HY - .32, F + .1), (.07, .34, .6), 'molengroen') for k in (-1, 1)]; s.put(b, 'bankje', 'fixed', 'wood', [box(-1.2, -HY - .32, F + .2, .85, .2, .28)]) if False else None; s.mark('lamp', -1.5, 0, 2.5); return s
def ophaalbrug():
    """White drawbridge over the canal of the town, 11 m, the road runs along x. A gate of timber in the west carries the balance with its weight; chains hold the deck."""
    s = Set('ophaalbrug', ground=False); b = MB(); B = []; q = random.Random(65); n = 34; L = 11.8
    for i in range(n): b.box((-L / 2 + L * (i + .5) / n, 0, .03 + q.uniform(-.004, .004)), (L / n - .014, 4.2, .07), 'oldcut', grain=1)
    [b.box((0, y, -.16), (L, .2, .28), 'oldcut') for y in (-1.8, -.6, .6, 1.8)]; B.append(box(0, 0, -.02, L / 2, 2.1, .09)); [b.box((0, sg * 2.14, .06), (L, .08, .3), 'molenwit') for sg in (-1, 1)]
    for sg in (-1, 1): b.box((sg * 5.45, 0, -1.15), (.9, 4.9, 2.4), 'gevel'); b.box((sg * 5.45, 0, -.14), (1.0, 5.0, .22), 'ashlar'); B.append(box(sg * 5.45, 0, -1.2, .45, 2.45, 1.15))
    s.put(b, 'dek', 'fixed', 'wood', B); reling(s, 'rl', [[(-4.6, sg * 2.05, .06), (5.6, sg * 2.05, .06)] for sg in (-1, 1)], 1.0, 'molenwit', w=.09, step=1.7); b = MB(); B = []; px = -5.2; top = 5.3
    for sg in (-1, 1): b.box((px, sg * 2.35, top / 2 - .4), (.34, .34, top + .8), 'molenwit', ch=.02); B.append(box(px, sg * 2.35, top / 2 - .4, .17, .17, top / 2 + .4)); strut(b, (px - 2.1, sg * 2.45, .0), (px, sg * 2.4, 3.0), .18, .2, 'molenwit'); strut(b, (px, sg * 2.35, top - 1.1), (px, sg * 1.2, top - .1), .14, .16, 'molenwit')
    b.box((px, 0, top), (.36, 5.7, .4), 'molenwit', ch=.02); B.append(box(px, 0, top, .18, 2.85, .2)); b.box((px, 0, top + .30), (.42, 5.9, .1), 'molengroen')
    for sg in (-1, 1): p, e = (px - 4.2, sg * 1.75, top + .10), (px + 6.6, sg * 1.75, top + .85); strut(b, p, e, .24, .34, 'molenwit'); B.append(mbox(along(p, e), (math.dist(p, e) / 2, 0, 0), (math.dist(p, e) / 2, .12, .17))); [b.tube([(e[0] - .1 + .012 * math.sin(k * 9), e[1], e[2] - .1), (e[0] - .1, sg * 2.0, .1)], .022, 'iron', 5) for k in (0,)]
    b.box((px - 3.6, 0, top + .1), (1.5, 3.7, .62), 'molenwit', ch=.03); b.box((px - 3.6, 0, top + .45), (1.6, 3.8, .08), 'molengroen'); b.box((px + 6.3, 0, top + .8), (.2, 3.7, .24), 'molenwit'); b.box((px + 1.2, 0, top + .42), (.18, 3.5, .2), 'molenwit'); B += [box(px - 3.6, 0, top + .1, .75, 1.85, .31), box(px + 6.3, 0, top + .8, .1, 1.85, .12)]; s.put(b, 'hamei', 'fixed', 'wood', B); return s
def boogbrug():
    """Brick bridge with one flat arch over the canal of the town, 12.8 m long, 5 m wide; one can wade through under it."""
    s = Set('boogbrug', ground=False); HL, HW, C = 6.4, 2.5, 4.75; dz = lambda x: .78 * (1 - (x / HL) ** 2) + .015; soff = lambda x: .42 - 1.62 * (abs(x) / C) ** 2.2; n = 14; b = MB(); B = []; X = [-HL + 2 * HL * k / n for k in range(n + 1)]
    for a, e in zip(X, X[1:]):
        quad(b, [(a, -HW, dz(a)), (e, -HW, dz(e)), (e, HW, dz(e)), (a, HW, dz(a))], 'klinker', cell=1.4); m = (a + e) / 2; B.append(mbox(along((a, 0, dz(a)), (e, 0, dz(e))), (math.dist((a, dz(a)), (e, dz(e))) / 2, 0, -.13), (math.dist((a, dz(a)), (e, dz(e))) / 2 + .01, HW + .3, .13)))
    Xs = sorted({*X, -C, C, *[C * k / 7 for k in range(-7, 8)]}); lo = lambda x: soff(x) if abs(x) < C + .001 else -3.0
    for a, e in zip(Xs, Xs[1:]):
        if e - a < .01: continue
        m = (a + e) / 2; la, le = (soff(a), soff(e)) if abs(m) < C else (-3.0, -3.0)
        for sg in (-1, 1): P = [(a, sg * (HW + .32), la), (e, sg * (HW + .32), le), (e, sg * (HW + .32), dz(e) + .92), (a, sg * (HW + .32), dz(a) + .92)]; b.add(P[::-sg], [(0, 1, 2, 3)], [[(p[0], p[2]) for p in P[::-sg]]], 'gevelr'); P = [(a, sg * HW, dz(a)), (e, sg * HW, dz(e)), (e, sg * HW, dz(e) + .92), (a, sg * HW, dz(a) + .92)]; b.add(P[::sg], [(0, 1, 2, 3)], [[(p[0], p[2]) for p in P[::sg]]], 'gevelr'); strut(b, (a, sg * (HW + .16), dz(a) + .98), (e, sg * (HW + .16), dz(e) + .98), .44, .13, 'trimstone'); B.append(mbox(along((a, sg * (HW + .16), dz(a) + .5), (e, sg * (HW + .16), dz(e) + .5)), (math.hypot(e - a, dz(e) - dz(a)) / 2, 0, 0), (math.hypot(e - a, dz(e) - dz(a)) / 2, .16, .5)))
        if abs(m) < C: quad(b, [(a, HW + .32, la), (e, HW + .32, le), (e, -HW - .32, le), (a, -HW - .32, la)], 'gevel', None, None, 1.6)
        if abs(m) < C and abs(m) > 2.0: B.append(box(m, 0, (max(la, le) + dz(m)) / 2, (e - a) / 2, HW + .3, max(.05, (dz(m) - max(la, le)) / 2)))
    for sg in (-1, 1):
        [b.box((x, sg * (HW + .36), soff(x) + .20), (.34, .12, .42), 'trimstone' if k % 2 == 0 else 'geveld', r=(0, math.degrees(math.atan(1.62 * 2.2 * (abs(x) / C) ** 1.2 / C)) * (1 if x > 0 else -1), 0)) for k, x in enumerate(np.linspace(-C + .15, C - .15, 23))]
        P = [(sg * C, -HW - .32, -3), (sg * C, HW + .32, -3), (sg * C, HW + .32, soff(C)), (sg * C, -HW - .32, soff(C))]; quad(b, P[::1 if sg < 0 else -1], 'geveld', None, None, 1.5); B.append(box(sg * (C + HL) / 2, 0, -1.6, (HL - C) / 2, HW + .3, 1.5))
        for y in (-1, 1): b.box((sg * (HL - .1), y * (HW + .16), .55), (.55, .55, 1.4), 'gevelr'); b.box((sg * (HL - .1), y * (HW + .16), 1.3), (.66, .66, .14), 'trimstone'); b.sphere((sg * (HL - .1), y * (HW + .16), 1.52), .18, 'trimstone', 10, 6); B.append(box(sg * (HL - .1), y * (HW + .16), .55, .28, .28, .8))
    s.put(b, 'brug', 'fixed', 'brick', B); return s
def kaden():
    """Quay wall, 6 m long, water to the south (-y), its edge at y = 0; with steps down into the water; the wall of the town."""
    out = []
    for name in ('kade', 'kadetrap'):
        s = Set(name, ground=False); b = MB(); B = []; D = 2.3; hole = name == 'kadetrap'
        for k in range(4):
            x0, x1 = -3 + 1.5 * k, -1.5 + 1.5 * k
            for z0, z1, m in ((-D, -.75, 'geveld'), (-.75, -.26, 'gevel')): quad(b, [(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], m, None, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 1.6)
            b.box(((x0 + x1) / 2, .20, -.12), (1.49, .52, .30), 'ashlar', ch=.015)
        quad(b, [(-3, .46, .012), (3, .46, .012), (3, 1.6, .012), (-3, 1.6, .012)], 'klinker', cell=1.5); B.append(box(0, .8, -D / 2, 3, .8, D / 2)); [b.tube([(x + .11 * math.cos(a), -.05, -.62 + .11 * math.sin(a)) for a in np.linspace(0, 6.283, 11)], .018, 'iron', 5, caps=False) for x in ((-1.5, 1.5) if not hole else ())]; b.box((0, -.04, -.98), (6, .1, .14), 'oldcut') if not hole else None
        if hole:
            n = 8; h = 2.0 / n
            for i in range(n): b.box((-1.7 + i * .44, -.76, -2.0 + (i + 1) * h - .8), (.44, 1.52, 1.6), 'ashlar'); B.append(box(-1.7 + i * .44, -.76, -2.0 + (i + 1) * h - .8, .22, .76, .8))
        [quad(b, P, 'gevel', None, None, 1.6) for P in ([(-3, 1.6, -D), (-3, 0, -D), (-3, 0, .01), (-3, 1.6, .01)], [(3, 0, -D), (3, 1.6, -D), (3, 1.6, .01), (3, 0, .01)])]; s.put(b, 'muur', 'fixed', 'stone', B); out.append(s)
    for name, gap in (('stadsmuur', 0), ('stadsmuur_b', 1)):
        s = Set(name, ground=False); b = MB(); B = []; top = lambda x: 5.0 if not gap else 5.0 - 1.05 * max(0, 1 - abs(x - .6) / 1.5) ** .5; xs = [-3 + k * .5 for k in range(13)]; th = 1.1
        for a, e in zip(xs, xs[1:]):
            for z0, z1, m in ((-.6, .7, 'geveld'), (.7, 3.75, 'gevel')): quad(b, [(a, 0, z0), (e, 0, z0), (e, 0, z1), (a, 0, z1)], m, None, [(a, z0), (e, z0), (e, z1), (a, z1)], 1.6)
            P = [(a, 0, 3.75), (e, 0, 3.75), (e, 0, top(e)), (a, 0, top(a))]; b.add(P, [(0, 1, 2, 3)], [[(p[0], p[2]) for p in P]], 'gevel'); P = [(a, th, 3.6), (a, th, top(a)), (e, th, top(e)), (e, th, 3.6)]; b.add(P, [(0, 1, 2, 3)], [[(p[0], p[2]) for p in P]], 'gevel'); t0 = min(top(a), top(e)); B.append(box((a + e) / 2, th / 2, (t0 - .6) / 2, .25, th / 2, (t0 + .6) / 2)); strut(b, (a, th / 2, top(a) + .05), (e, th / 2, top(e) + .05), th + .16, .12, 'trimstone') if t0 > 4.98 else quad(b, [(a, 0, top(a)), (e, 0, top(e)), (e, th, top(e)), (a, th, top(a))], 'gevelr', cell=9)
        b.box((0, -.06, 3.75), (6, .14, .2), 'trimstone'); [b.box((x, -.22, 1.75), (.8, .46, 4.6), 'gevel') or b.add([(x - .4, -.45, 4.05), (x + .4, -.45, 4.05), (x + .4, .0, 4.5), (x - .4, .0, 4.5)], [(0, 1, 2, 3)], [[(0, 0), (.8, 0), (.8, .6), (0, .6)]], 'trimstone') or [b.add([(x + sg * .4, -.45, 4.05), (x + sg * .4, 0, 4.05), (x + sg * .4, 0, 4.5)][::sg], [(0, 1, 2)], [[(0, 0), (.4, 0), (.4, .4)][::sg]], 'gevel') for sg in (-1, 1)] or B.append(box(x, -.22, 1.8, .4, .23, 2.4)) for x in (-1.8, 1.8)]; [quad(b, P, 'gevel', None, None, 1.6) for P in ([(-3, th, -.6), (-3, 0, -.6), (-3, 0, 5.0), (-3, th, 5.0)], [(3, 0, -.6), (3, th, -.6), (3, th, 5.0), (3, 0, 5.0)])]; s.put(b, 'muur', 'fixed', 'brick', B); out.append(s)
    return out
def waterpoort():
    """Gate in the wall of the town where the ditch goes under the houses: an arch, a vaulted cellar with pillars and barrels, a stair up into the yard. x runs into the town from the face of the wall, z = 0 is the level of the fields; ground of the town at 3.9."""
    s = Set('waterpoort', ground=False); s.sky = .7; q = random.Random(67); TZ = 3.9; b = MB(); B = []; FL = -1.35; th = .5
    # face of the wall with the arch, 8 m wide
    M = T(0, 4.0, rz=270); hs = [(4 - 1.35, 4 + 1.35, FL, 1.35)]; ck.wallh(b, B, M, 8.0, -1.9, 5.0, [(a, e, -1.9, z) for a, e, _, z in hs], 'gevel', 'gevel', .75, 1.6, 'gevelr'); spits(b, M, 4 - 1.35, 4 + 1.35, 1.35, 1.0, .75, 'gevel', 'gevel', 'gevelr', True); [b.box((4 + 1.52 * math.cos(a), -.04, .35 + 1.18 * math.sin(a)), (.26, .14, .42), 'trimstone', M=M, r=(0, 90 - math.degrees(a), 0)) for a in np.linspace(0, math.pi, 11)]; b.box((4, .38, 5.06), (8.0, .92, .12), 'trimstone', M=M); b.box((4, -.06, 3.75), (8.0, .14, .2), 'trimstone', M=M); [b.tube([(4 - 1.2 + .4 * k, .3, .55 + .55 * math.sin(math.acos(min(1, abs(-1.2 + .4 * k) / 1.35)))), (4 - 1.2 + .4 * k, .3, 1.5)], .03, 'rust', 5, M=M) for k in range(7)]
    s.put(b, 'poort', 'fixed', 'brick', B)
    # passage 0.75..3.5 (3 m wide), cellar 3.5..10 (y -1.5..5.5), stair 10..16.4
    b = MB(); B = []; W_ = lambda M, L, z0, z1, hs=(): ck.wallh(b, B, M, L, z0, z1, list(hs), lambda c, e: [(m, p, r) for m, p, r in (('geveld', c, min(e, -.3)), ('gevel', max(c, -.3), e)) if r - p > .01], None, th, 1.5, 'gevel')
    H = 1.55; W_(T(3.5, -1.5, rz=180), 2.75, -1.9, H + .3); W_(T(.75, 1.5), 2.75, -1.9, H + .3); W_(T(10, -1.5, rz=180), 6.5, -1.9, H + .3); W_(T(3.5, 5.5), 6.5, -1.9, H + .3); W_(T(3.5, 1.5, rz=90), 4.0, -1.9, H + .3); W_(T(10, 5.5, rz=270), 4.6, -1.9, H + .3)
    SX0, SX1, n = 10.0, 16.4, 18; hz = (TZ - FL) / n; run = (SX1 - SX0) / n; W_(T(SX1 + .6, -1.0, rz=180), 7.1, -1.9, TZ + .02); W_(T(10, .9), 7.1, -1.9, TZ + .02); quad(b, [(10, .9, FL), (10, 1.0, FL), (10, 1.0, H), (10, .9, H)], 'gevel', cell=9); W_(T(10.0, -1.5, rz=90) @ T(0, 0), .5, -1.9, H + .3) if False else None; b.box((10.12, -1.25, 0), (.24, .5, 3.6), 'gevel'); B.append(box(10.12, -1.25, 0, .12, .25, 1.8))
    for i in range(n): b.box((SX0 + (i + .5) * run, -.05, FL + (i + 1) * hz - .14), (run + .02, 1.9, .28), 'ashlar'); B.append(box(SX0 + (i + .5) * run, -.05, FL + (i + 1) * hz - .14, run / 2 + .01, .95, .14))
    s.put(b, 'kelder', 'fixed', 'brick', B); b = MB(); B = []
    for x0, x1, y0, y1 in ((.4, 3.6, -1.6, 1.6), (3.4, 10.1, -1.6, 5.6)): nx, ny = max(1, round((x1 - x0) / 1.6)), max(1, round((y1 - y0) / 1.6)); quad(b, [(x0, y0, FL), (x1, y0, FL), (x1, y1, FL), (x0, y1, FL)], 'ashlar', cell=1.6); B.append(box((x0 + x1) / 2, (y0 + y1) / 2, FL - .15, (x1 - x0) / 2, (y1 - y0) / 2, .15))
    s.put(b, 'vloer', 'fixed', 'stone', B); b = MB(); B = []  # vaults: long barrels between beams of brick
    def barrel(x0, x1, y0, y1, z, r, along_x=True):
        m = 8; C = [(-1 + 2 * k / m) for k in range(m + 1)]; zc = lambda u: z + r * math.sqrt(max(0, 1 - u * u))
        for u0, u1 in zip(C, C[1:]):
            if along_x: a, e = (y0 + y1) / 2 + u0 * (y1 - y0) / 2, (y0 + y1) / 2 + u1 * (y1 - y0) / 2; P = [(x0, e, zc(u1)), (x1, e, zc(u1)), (x1, a, zc(u0)), (x0, a, zc(u0))]
            else: a, e = (x0 + x1) / 2 + u0 * (x1 - x0) / 2, (x0 + x1) / 2 + u1 * (x1 - x0) / 2; P = [(a, y0, zc(u0)), (a, y1, zc(u0)), (e, y1, zc(u1)), (e, y0, zc(u1))]
            quad(b, P, 'whitel', cell=1.8)
    barrel(.75, 3.5, -1.5, 1.5, .75, .72); [barrel(3.5 + 3.25 * k, 6.75 + 3.25 * k, -1.5, 5.5, .85, .8, False) for k in range(2)]
    for x, y0, y1, z in ((3.5, -1.5, 1.5, 0.0), (10.0, -1.5, 5.5, 0)): sg = 1 if x < 5 else -1; [b.add([(x + sg * .01, a, .8), (x + sg * .01, e, .8), (x + sg * .01, e, 1.86), (x + sg * .01, a, 1.86)][::sg], [(0, 1, 2, 3)], [[(a, .8), (e, .8), (e, 1.86), (a, 1.86)][::sg]], 'gevel') for a, e in ((y0, y1),)] if x > 5 else None
    b.box((6.75, 2.0, .92), (.6, 7.0, .3), 'gevel'); [b.box((6.75, y, -.25), (.6, .6, 2.3), 'gevel') or b.box((6.75, y, .72), (.76, .76, .14), 'trimstone') or b.box((6.75, y, FL + .12), (.8, .8, .24), 'trimstone') or B.append(box(6.75, y, -.2, .3, .3, 1.2)) for y in (.6, 3.4)]; B += [box(5.2, 2.0, 1.72, 4.9, 3.7, .06), box(6.75, 2.0, .92, .3, 3.5, .15)]
    # the paving of the yard on top
    for x0, x1, y0, y1 in ((.7, 10.0, -4.0, 7.2), (10.0, 17.4, -4.0, -1.0), (10.0, 17.4, .9, 7.2), (16.4, 17.4, -1.0, .9)): quad(b, [(x0, y0, TZ + .015), (x1, y0, TZ + .015), (x1, y1, TZ + .015), (x0, y1, TZ + .015)], 'klinker', cell=1.7); B.append(box((x0 + x1) / 2, (y0 + y1) / 2, TZ - .1, (x1 - x0) / 2, (y1 - y0) / 2, .12))
    quad(b, [(10, -1.0, TZ - .22), (10, .9, TZ - .22), (10, .9, 1.86), (10, -1.0, 1.86)][::-1], 'gevel', cell=1.7); B.append(box(9.94, -.05, 2.77, .06, .95, .91)); # nobody walks through it
    [b.box((13.7, y, TZ + .10), (7.4, .34, .26), 'ashlar') for y in (-1.17, 1.07)]; b.box((9.85, -.05, TZ + .10), (.34, 2.6, .26), 'ashlar'); B += [box(13.7, y, TZ + .1, 3.7, .17, .13) for y in (-1.17, 1.07)] + [box(9.85, -.05, TZ + .1, .17, 1.3, .13)]; s.put(b, 'gewelf', 'fixed', 'brick', B); reling(s, 'hek', [[(17.2, -1.17, TZ + .2), (9.85, -1.17, TZ + .2), (9.85, 1.07, TZ + .2), (17.2, 1.07, TZ + .2)]], .85, 'iron', w=.04)
    b = MB(); B = []
    for x, y, r in ((9.4, 4.8, 0), (9.4, 4.0, 0), (8.6, 4.85, 0), (4.2, 4.7, 0), (4.2, 3.9, 0)): b.lathe([(.27, 0), (.35, .25), (.37, .45), (.35, .65), (.27, .9), (.24, .9), (.24, .86), (0, .86)], 'oldcut', 12, T(x, y, FL)); [b.lathe([(r_, z), (r_, z + .05)], 'iron', 12, T(x, y, FL)) for r_, z in ((.35, .18), (.36, .66))]; B.append(box(x, y, FL + .45, .33, .33, .45))
    stapel(b, B, 5.2, 4.8, FL, 0, 5, q); stapel(b, B, 5.1, -.9, FL, 90, 4, q); s.put(b, 'vaten', 'fixed', 'wood', B, inner=True); s.mark('lamp', 5, 2, .5); s.mark('lamp', 8.4, 2, .5); return s
def heul():
    """Brick bridge that carries the old dike over the main ditch: a vault 2.6 m wide, wing walls that follow the slopes of the dike. x along the ditch, z = 0 at the level of the fields, crest of the dike at 2.4."""
    s = Set('heul', ground=False); b = MB(); B = []; top = lambda x: 2.4 * (1 - max(0, min(1, (abs(x) - 1.9) / 6.1)) ** 1 * (3 * max(0, min(1, (abs(x) - 1.9) / 6.1)) - 2 * max(0, min(1, (abs(x) - 1.9) / 6.1)) ** 2) / max(1e-6, max(0, min(1, (abs(x) - 1.9) / 6.1)) ** 1) * max(0, min(1, (abs(x) - 1.9) / 6.1))) if abs(x) > 1.9 else 2.4; HY, FL, V_ = 1.3, -2.1, 2.3; X = [-8, -6.6, -5.2, -3.8, -V_, V_, 3.8, 5.2, 6.6, 8]
    for sg in (-1, 1):
        for a, e in zip(X, X[1:]):
            za, ze = top(a) + .14, top(e) + .14; mid = abs(a + e) < .1
            for k in range(3 if mid else 1): u0, u1 = a + (e - a) * k / (3 if mid else 1), a + (e - a) * (k + 1) / (3 if mid else 1); P = [(u0, sg * HY, FL), (u1, sg * HY, FL), (u1, sg * HY, .35 if mid else ze), (u0, sg * HY, .35 if mid else za)]; b.add(P[::sg], [(0, 1, 2, 3)], [[(p[0], p[2]) for p in P[::sg]]], 'gevel')
            if not mid: strut(b, (a, sg * (HY + .4), za + .05), (e, sg * (HY + .4), ze + .05), .88, .12, 'trimstone'); quad(b, [(a, sg * (HY + .82), min(za, ze) - .8), (e, sg * (HY + .82), min(za, ze) - .8), (e, sg * (HY + .82), ze), (a, sg * (HY + .82), za)][::-sg], 'gevel', cell=2)
            B.append(box((a + e) / 2, sg * (HY + .4), (FL + min(za, ze)) / 2, (e - a) / 2, .4, (min(za, ze) - FL) / 2))
        P = [(sg * 8, y, z) for y, z in ((HY, FL), (HY + .82, FL), (HY + .82, .16), (HY, .16))]; [quad(b, (lambda R: R if sg * k > 0 else R[::-1])([(p[0], k * p[1], p[2]) for p in P]), 'gevel', cell=2) for k in (-1, 1)]
    m = 8; C = [(HY * math.cos(math.pi * k / m), .35 + 1.15 * math.sin(math.pi * k / m)) for k in range(m + 1)]
    for (y0, z0), (y1, z1) in zip(C, C[1:]): quad(b, [(-V_, y0, z0), (V_, y0, z0), (V_, y1, z1), (-V_, y1, z1)], 'gevel', cell=1.6); [b.add((lambda R: R if sg < 0 else R[::-1])([(sg * V_, y1, z1), (sg * V_, y0, z0), (sg * V_, y0, 2.5), (sg * V_, y1, 2.5)]), [(0, 1, 2, 3)], [[(y1, z1), (y0, z0), (y0, 2.5), (y1, 2.5)]], 'gevel') for sg in (-1, 1)]
    [b.box((sg * (V_ + .05), (HY + .16) * math.cos(a), .35 + 1.31 * math.sin(a)), (.12, .2, .32), 'trimstone' if k % 2 == 0 else 'geveld', r=(90 - math.degrees(a), 0, 0)) for sg in (-1, 1) for k, a in enumerate(np.linspace(0, math.pi, 13))]; b.box((0, 0, 2.38), (2 * V_, 2 * HY + 1.7, .08), 'klinker'); B += [box(0, 0, 1.96, V_, HY + .8, .46), *[box(0, sg * .95, 1.2, V_, .4, .32) for sg in (-1, 1)]]
    for sg in (-1, 1): b.box((sg * (V_ - .17), 0, 2.8), (.34, 2 * HY + 1.4, .8), 'gevel'); b.box((sg * (V_ - .17), 0, 3.25), (.46, 2 * HY + 1.5, .12), 'trimstone'); B.append(box(sg * (V_ - .17), 0, 2.8, .17, HY + .7, .48))
    s.put(b, 'brug', 'fixed', 'brick', B); return s
# ------------------------------------------------------------------ what stands and lies about
def hoop(name, col, seed):
    s = Set(name); q = random.Random(seed); b = MB(); f = lambda x, y: .52 * max(0, 1 - (x / 1.5) ** 2 - (y / 1.05) ** 2) ** .7 + .03 * nz(x * 5, y * 5); grid(b, -1.55, 1.55, -1.1, 1.1, f, col, 12, 9)
    for _ in range(135): r, a = math.sqrt(q.random()) * 1.08, q.uniform(0, 6.283); x, y = 1.5 * r * math.cos(a), 1.05 * r * math.sin(a); M = T(x, y, f(x, y) + .01, q.uniform(-80, 80), q.uniform(-80, 80), q.uniform(0, 360)); b.lathe([(.008, -.03), (.036, -.002), (.026, .048), (.004, .02)], col if q.random() < .93 else 'tulpgeel', 5, M)
    for _ in range(16): x, y = q.uniform(-1.4, 1.4), q.uniform(-1, 1); M = T(x, y, f(x, y) + .03, 0, q.uniform(-20, 20), q.uniform(0, 360)); b.box((0, 0, 0), (.26, .025, .006), 'tulpblad', M=M)
    s.put(b, 'hoop', 'fixed', 'hay', [box(0, 0, .18, 1.0, .65, .18)]); return s
def spul():
    """Small things of the fields and the water: heaps of cut flowers, cart, gate, narrow rails, cold frames, punt, jetty, hay barrack, boiler house, little mill."""
    from yard44 import cartwheel
    out = [hoop('hoop_r', 'tulprood', 1), hoop('hoop_g', 'tulpgeel', 2), hoop('hoop_p', 'tulproze', 3), hoop('hoop_w', 'tulpwit', 4)]; q = random.Random(71)
    s = Set('bloemkar'); b = MB(); B = []; b.box((0, 0, .72), (1.9, 1.05, .06), 'molengroen'); [b.box((0, sg * .52, .84), (1.9, .035, .22), 'molengroen') or b.box((-.2, sg * .4, .64), (3.2, .07, .09), 'oldcut') for sg in (-1, 1)]; [cartwheel(b, .1, sg * .66, .52) for sg in (-1, 1)]; b.tube([(.1, -.66, .52), (.1, .66, .52)], .035, 'iron', 6); b.box((-1.5, .4, .32), (.06, .06, .64), 'oldcut'); b.box((-1.5, -.4, .32), (.06, .06, .64), 'oldcut')
    for k, (x, y, c) in enumerate(((-.6, -.25, 'tulprood'), (-.6, .28, 'tulpgeel'), (0, -.25, 'tulpwit'), (0, .27, 'tulprood'), (.6, -.24, 'tulproze'), (.6, .27, 'tulpgeel'))): b.lathe([(.17, .75), (.22, .95), (.24, 1.02), (.2, 1.0), (0, .98)], 'punos', 10, T(x, y)); [tulp(b, x + q.uniform(-.17, .17), y + q.uniform(-.17, .17), .95, q, c, .34) for _ in range(13)]
    B += [box(0, 0, .75, .95, .55, .2), box(0, 0, 1.12, .85, .45, .16), box(.1, 0, .4, .5, .7, .4)]; s.put(b, 'kar', 'fixed', 'wood', B); out.append(s)
    s = Set('hekje'); b = MB(); B = []; [b.box((x, 0, .17), (.17, .17, 2.5), 'molenwit') or b.box((x, 0, 1.45), (.24, .24, .07), 'molenwit') or b.lathe([(.11, 1.48), (.05, 1.62), (0, 1.68)], 'molenwit', 8, T(x, 0)) or B.append(box(x, 0, .17, .09, .09, 1.27)) for x in (-1.7, 1.7)]; H = T(-1.6, 0, 0, 0, 0, 74); [b.box((1.55, 0, z), (3.1, .05, .1), 'molenwit', M=H) for z in (.3, .55, .8, 1.05, 1.25)]; [b.box((x, 0, .78), (.08, .06, 1.1), 'molenwit', M=H) for x in (.05, 3.05)]; strut(b, tuple(H @ V((.08, .05, .3))), tuple(H @ V((3.0, .05, 1.24))), .04, .09, 'molenwit'); B.append(mbox(H, (1.55, 0, .78), (1.55, .04, .5))); s.put(b, 'hek', 'fixed', 'wood', B); out.append(s)
    for name, load in (('lorrie_a', 1), ('lorrie_b', 0)):  # small flat wagon for the field railway, with crates or empty; it rolls along x
        s = Set(name, ground=False); b = MB(); B = []; q3 = random.Random(77); [b.lathe([(.02, -.05), (.17, -.05), (.17, 0), (.145, .015), (.145, .05), (.02, .05)], 'rust', 12, T(sx * .48, sy * .32, .29, rx=90 * sy)) for sx in (-1, 1) for sy in (-1, 1)]; [b.tube([(sx * .48, -.36, .29), (sx * .48, .36, .29)], .025, 'iron', 6) for sx in (-1, 1)]
        [b.box((0, sg * .42, .42), (1.7, .07, .13), 'iron') for sg in (-1, 1)]; [b.box((sx * .48, sg * .42, .33), (.16, .09, .14), 'rust') for sx in (-1, 1) for sg in (-1, 1)]; [b.box((0, -.52 + (k + .5) * 1.04 / 7, .51 + q3.uniform(-.004, .004)), (1.86, 1.04 / 7 - .012, .05), 'oldcut' if k % 3 else 'cutwood', grain=0) for k in range(7)]; [b.box((sx * .95, 0, .44), (.05, .26, .12), 'iron') for sx in (-1, 1)]; B.append(box(0, 0, .34, .93, .52, .2))
        if load: stapel(b, B, -.45, 0, .535, 90, 3, q3); stapel(b, B, .43, .02, .535, 92, 2, q3)
        s.put(b, 'wagen', 'fixed', 'wood', B); out.append(s)
    s = Set('smalspoor'); b = MB(); [b.box((-2.25 + .75 * k, 0, .02), (.13, 1.05, .06), 'rust') for k in range(7)]; [b.box((0, sg * .3, .09), (5.0, .05, .08), 'steel') or b.box((0, sg * .3, .055), (5.0, .1, .015), 'rust') for sg in (-1, 1)]; s.put(b, 'rails', 'fixed', 'steel', [box(0, 0, .02, 2.5, .5, .04)]); out.append(s)
    s = Set('koudebak'); b = MB(); B = []; [b.box((0, sg * .8, .2 + (.06 if sg > 0 else 0)), (6.0, .06, .4 + (.12 if sg > 0 else 0)), 'teer') for sg in (-1, 1)]; [b.box((sg * 3, 0, .22), (.06, 1.6, .44), 'teer') for sg in (-1, 1)]; quad(b, [(-3, -.8, .12), (3, -.8, .12), (3, .8, .12), (-3, .8, .12)], 'loam', cell=1.2); g = MB()
    for k in range(5):
        x = -2.4 + 1.2 * k; op = k == 3; A = T(x, .82, .56) @ T(rx=5 if not op else -52) @ T(0, -.82, 0); [b.box((sx * .57, 0, 0), (.05, 1.64, .05), 'molenwit', M=A) for sx in (-1, 0, 1)]; [b.box((0, y, 0), (1.18, .05, .05), 'molenwit', M=A) for y in (-.8, -.27, .27, .8)]; q.random() < .75 and quad(g, [(-.55, -.78, .01), (.55, -.78, .01), (.55, .78, .01), (-.55, .78, .01)], 'glass', A, cell=9)
        [tulp(b, x + q.uniform(-.5, .5), q.uniform(-.65, .65), .12, q, 'tulpblad', .2) for _ in range(7)]
    B.append(box(0, 0, .26, 3.0, .83, .27)); s.put(b, 'bak', 'fixed', 'wood', B); s.put(g, 'glas', 'window', 'glass', [box(0, 0, .56, 2.9, .78, .02)], ghost=True, hp=8); out.append(s)
    s = Set('punter', ground=False); b = MB(); L = 2.9; ring = lambda x, w, z, h: [(x, -w * .82, z), (x, w * .82, z), (x, w, z + h), (x, w - .04, z + h), (x, w * .80, z + .05), (x, -w * .80, z + .05), (x, -w + .04, z + h), (x, -w, z + h)]; b.loft([ring(-L, .34, .30, .22), ring(-L * .62, .56, .06, .40), ring(0, .62, 0, .42), ring(L * .62, .56, .06, .40), ring(L, .30, .34, .24)], 'teer', False); [b.box((x, 0, .34), (.24, 1.1, .04), 'oldcut') for x in (-1.2, 1.3)]; b.tube([(-2.4, .3, .5), (2.0, .2, .46)], .03, 'cutwood', 6); s.put(b, 'boot', 'fixed', 'wood', [box(0, 0, .1, 2.2, .52, .1), *[box(0, sg * .56, .24, 2.0, .05, .18) for sg in (-1, 1)]]); out.append(s)
    s = Set('steiger', ground=False); b = MB(); B = []; [b.box((-2.9 + .26 * k, q.uniform(-.03, .03), .0), (.235, 1.6, .05), 'oldcut', grain=1) for k in range(23)]; [b.box((0, sg * .6, -.1), (6, .12, .16), 'oldcut') for sg in (-1, 1)]; [b.tube([(x, sg * .72, -2.0), (x, sg * .72, .5 if x > 0 else .06)], .08, 'oldlog', 7) or B.append(box(x, sg * .72, -.8, .07, .07, .9)) for x in (-2.6, .2, 2.7) for sg in (-1, 1)]; B.append(box(0, 0, -.06, 3.0, .8, .09)); s.put(b, 'dek', 'fixed', 'wood', B); out.append(s)
    # stacks of bulb crates in the open: cover for one or two men
    for name, rows, seed in (('kratten_a', ((-.8, 0, 4, 0), (0, .04, 5, 2), (.8, -.03, 4, -1)), 91), ('kratten_b', ((-.8, .02, 7, 1), (0, 0, 6, -2), (.85, .05, 4, 4)), 92), ('kratten_c', ((0, 0, 4, 0), (.05, .56, 3, 3)), 93)):
        s = Set(name); b = MB(); B = []; q2 = random.Random(seed); [stapel(b, B, x, y, 0, rz, n_, q2, fill='bollen' if i_ % 2 == 0 else None) for i_, (x, y, n_, rz) in enumerate(rows)]; x, y = 1.55 if name != 'kratten_c' else .85, -.35; krat(b, x, y, .02, 24, .75, .5, fill=None); B.append(box(x, y, .13, .38, .27, .12)); s.put(b, 'kist', 'fixed', 'wood', B); out.append(s)
    s = Set('loopplank', ground=False); b = MB(); [b.box((0, y, -.03), (3.4, .27, .06), 'oldcut') for y in (-.29, 0, .29)]; [b.box((x, 0, .02), (.05, .84, .05), 'oldcut') for x in (-1.2, -.6, 0, .6, 1.2)]; s.put(b, 'plank', 'fixed', 'wood', [box(0, 0, -.03, 1.7, .43, .04)]); out.append(s)
    # stall of the market, its striped canvas a little torn; the town's pump with a lantern on top
    s = Set('kraam'); b = MB(); B = []; [b.box((sx * 1.35, sy * .8, 1.15 + .12 * sy), (.07, .07, 2.3 + .24 * sy), 'molenwit') or B.append(box(sx * 1.35, sy * .8, 1.1, .04, .04, 1.1)) for sx in (-1, 1) for sy in (-1, 1)]; b.box((0, -.1, .86), (2.9, 1.3, .05), 'oldcut'); b.box((0, -.74, .62), (2.9, .03, .46), 'oldcut'); b.box((0, .2, .25), (2.5, .9, .04), 'oldcut'); B.append(box(0, -.1, .5, 1.45, .65, .42)); n = 10
    for k in range(n):
        x0, x1 = -1.55 + 3.1 * k / n, -1.55 + 3.1 * (k + 1) / n; m = 'molengroen' if k % 2 else 'linen'; sag = lambda x, v: -.07 * math.sin(math.pi * v) * (1 + .4 * math.sin(x * 5)); V4 = [-1.15, -.5, .2, 1.0]
        for a_, c_ in zip(V4, V4[1:]): z = lambda x, y: 2.12 + .20 * (y + .8) + sag(x, (y + 1.15) / 2.15); P = [(x0, a_, z(x0, a_)), (x1, a_, z(x1, a_)), (x1, c_, z(x1, c_)), (x0, c_, z(x0, c_))]; quad(b, P, m, cell=9); quad(b, [(p[0], p[1] + .012, p[2] - .012) for p in P[::-1]], m, cell=9)
        P = [(x0, -1.15, 1.82 - .05 * (k % 2)), (x1, -1.15, 1.82 - .05 * (k % 2)), (x1, -1.15, z(x1, -1.15)), (x0, -1.15, z(x0, -1.15))]; quad(b, P, m, cell=9); quad(b, [(p[0], p[1] + .012, p[2] - .012) for p in P[::-1]], m, cell=9)
    krat(b, -.9, -.1, .89, 6, .75, .5, fill=None); krat(b, .2, -.05, .89, -4, .75, .5, fill='bollen'); mand(b, 1.0, -.15, .89) if False else None; s.put(b, 'kraam', 'fixed', 'wood', B); out.append(s)
    s = Set('pomp'); b = MB(); b.box((0, 0, .12), (2.2, 2.2, .24), 'ashlar', ch=.03); b.box((0, 0, .34), (1.5, 1.5, .24), 'ashlar', ch=.03); b.box((0, 0, 1.3), (.72, .72, 1.75), 'trimstone', ch=.03); b.box((0, 0, 2.22), (.92, .92, .14), 'trimstone'); b.box((0, 0, 2.36), (.78, .78, .14), 'trimstone'); b.lathe([(.24, 2.42), (.10, 2.6), (.07, 3.3), (.12, 3.36)], 'iron', 10); b.lathe([(.12, 3.36), (.20, 3.8), (.20, 3.82)], 'ruit', 6, smooth=False); b.lathe([(.27, 3.82), (.10, 4.02), (.03, 4.2), (0, 4.22)], 'iron', 6, smooth=False)
    for sg in (-1, 1): b.tube([(0, sg * .36, 1.35), (0, sg * .56, 1.36), (0, sg * .60, 1.2)], .045, 'brass', 7); b.box((0, sg * .80, .52), (.7, .42, .42), 'ashlar', ch=.03); quad(b, [(-.27, sg * .80 - .15, .735), (.27, sg * .80 - .15, .735), (.27, sg * .80 + .15, .735), (-.27, sg * .80 + .15, .735)], 'tar2', cell=9); strut(b, (sg * .38, 0, 1.55), (sg * .62, 0, 1.0), .05, .05, 'iron'); strut(b, (sg * .62, 0, 1.0), (sg * .64, 0, .62), .04, .04, 'iron')
    s.put(b, 'pomp', 'fixed', 'stone', [box(0, 0, .12, 1.1, 1.1, .12), box(0, 0, .34, .75, .75, .12), box(0, 0, 1.35, .38, .38, 1.0), box(0, .8, .5, .35, .21, .22), box(0, -.8, .5, .35, .21, .22), box(0, 0, 3.2, .16, .16, .9)]); out.append(s)
    s = Set('hooiberg'); s.sky = .9; b = MB(); B = []; K = 2.5; [b.box((sx * K, sy * K, 3.6), (.2, .2, 7.6), 'oldcut') or B.append(box(sx * K, sy * K, 3.6, .1, .1, 3.8)) or [b.tube([(sx * K - .13, sy * K, .8 + .55 * k), (sx * K + .13, sy * K, .8 + .55 * k)], .02, 'iron', 4) for k in range(12)] for sx in (-1, 1) for sy in (-1, 1)]; dak4(b, B, K + .35, K + .35, 4.6, 2.5, .35, 'riet', 0.0); [b.box((0, sg * K, 4.55), (5.6, .14, .18), 'oldcut') or b.box((sg * K, 0, 4.55), (.14, 5.6, .18), 'oldcut') for sg in (-1, 1)]; s.put(b, 'kap', 'fixed', 'wood', B); b = MB(); b.box((0, 0, 1.45), (4.3, 4.3, 2.7), 'hay', ch=.25); pillow(b, -2.25, 2.25, -2.25, 2.25, 2.7, .8, seed=5, mat='hay'); pillow(b, .4, 3.0, -2.9, -1.2, 0, .8, seed=7, mat='hay'); s.put(b, 'hooi', 'fixed', 'hay', [box(0, 0, 1.5, 2.15, 2.15, 1.5), box(1.7, -2.3, .3, 1.0, .5, .3)]); out.append(s)
    return out
def ketelhuis():
    """Boiler house of the glasshouses, 7 x 5.5 m, with its tall chimney: doors in the north and the south, a boiler, coal."""
    s = Set('ketelhuis'); s.sky = .95; q = random.Random(73); W, D, F, Z, th = 7.0, 5.6, .06, 3.3, .32; HX, HY = W / 2, D / 2; S = dict(zip('seno', sides(W, D)))
    for d in 'seno':
        M, L = S[d], W if d in 'sn' else D; e0 = 0 if d in 'sn' else th; A = M @ T(e0, 0); hs = {'s': [(1.0, 2.9, F, 2.55), (4.4, 5.8, 1.1, 2.4)], 'n': [(4.2, 5.4, F, 2.35), (1.0, 2.4, 1.1, 2.4)], 'e': [(1.5, 2.9, 1.1, 2.4)], 'o': []}[d]; b = MB(); B = []; ck.wallh(b, B, A, L - 2 * e0, -.9, F, [], 'geveld', None, th, 2); ck.wallh(b, B, A, L - 2 * e0, F, Z, hs, 'gevelr', 'whitel', th, 1.6, 'trimstone'); b.box((L / 2, -.05, Z - .1), (L + (.2 if d in 'sn' else 0), .1, .2), 'trimstone', M=M); s.put(b, 'w' + d, 'fixed', 'brick', B); [raam(s, f'r{d}{k}', A, (h[0] + h[1]) / 2, h[1] - h[0], h[2], h[3], th, q, (4, 3), .4, 'iron') for k, h in enumerate(hs) if h[2] > 1]
    b = MB(); B = []; ck.floor_(b, B, -HX + th, HX - th, -HY + th, HY - th, F, [], 'renderdark', None, .3, 1.6); s.put(b, 'vloer', 'fixed', 'stone', B); b = MB(); B = []; dak4(b, B, HX, HY, Z, 1.9, .35, 'pand', .7); s.put(b, 'dak', 'fixed', 'brick', B); b = MB(); x, y = -HX - .75, 0
    b.box((x, y, .9), (1.6, 1.6, 2.6), 'gevelr'); b.box((x, y, 2.25), (1.75, 1.75, .16), 'trimstone'); b.lathe([(.68, 2.3), (.44, 15.2), (.54, 15.4), (.54, 15.8), (.38, 15.8), (.38, 15.2)], 'gevelr', 14, T(x, y)); [b.lathe([(.70 - .0186 * (z - 2.3) + .0, z), (.70 - .0186 * (z - 2.3), z + .07)], 'iron', 14, T(x, y)) for z in (4.5, 7, 9.5, 12)]; s.put(b, 'pijp', 'fixed', 'brick', [box(x, y, .9, .8, .8, 1.3), box(x, y, 6, .55, .55, 4), box(x, y, 13, .42, .42, 3)])
    b = MB(); B = []; b.lathe([(0, -1.3), (.85, -1.3), (.95, -1.2), (.95, 1.2), (.85, 1.3), (0, 1.3)], 'iron', 18, T(-1.6, .55, 1.15, ry=0), axis='Y'); b.box((-1.6, .55, .3), (1.5, 2.3, .55), 'gevel'); b.tube([(-1.6, .55, 2.0), (-1.6, .55, 2.6), (-HX + .1, 0, 2.6)], .16, 'rust', 8); b.box((-1.6, -.80, 1.0), (.6, .08, .5), 'rust'); B.append(box(-1.6, .55, 1.05, .95, 1.35, 1.05)); s.put(b, 'ketel', 'fixed', 'steel', B); b = MB(); B = []; heap(b, B, 2.2, 1.4, 1.7, 1.6, .7, 3, ('coal',), 14, 'coal', F); s.put(b, 'kolen', 'fixed', 'earth', B, inner=True); s.mark('lamp', 1, -.6, 2.7); return s
def molentje():
    """Small drainage mill nobody can enter: tarred boards on a brick foot, thatched cap, sails at rest."""
    s = Set('molentje'); q = random.Random(77); b = MB(); B = []; octa(b, B, -.8, 1.4, 2.75, 2.65, .3, {}, 'gevel', 'gevel', cell=2.4); octa(b, B, 1.4, 8.0, 2.65, 1.45, .2, {}, 'riet', 'planks', cell=3.4); B.append(box(0, 0, 4, 1.4, 1.4, 4)); F = T(rz=0)
    b.box((0, -2.62, 1.0), (1.0, .16, 2.0), 'molengroen'); b.box((0, -2.6, 2.06), (1.2, .22, .12), 'molenwit'); [b.box((sg * .56, -2.6, 1.0), (.12, .2, 2.1), 'molenwit') for sg in (-1, 1)]; cap8(b, B, 1.62, 8.0, 250, 2.1); tail(b, B, 250, 8.0, 1.62, (4.6, .8)); H = T(rz=250) @ T(0, 0, 8.95) @ T(ry=-11); b.tube([(-1, 0, 0), (2.7, 0, 0)], .17, 'oldcut', 8, M=H); N = H @ T(2.4, 0, 0) @ T(rz=90) @ T(s=.72); [wing(b, B, N @ T(ry=45 + 90 * k) @ T(0, .16 * (k % 2) - .08, 0), 8.9, 'furl', q) for k in range(4)]; s.put(b, 'molen', 'fixed', 'wood', B); return s
def tjalk():
    """Sailing barge, 17 m, moored in the ring canal: black hull with a white line, brown sail furled along its boom, two round leeboards. One can stand on it; the hold is open and half full of crates. z = 0 is the water."""
    s = Set('tjalk', ground=False); q = random.Random(81); b = MB(); B = []; L, W = 8.5, 2.05
    def ring(x):
        u = abs(x) / L; w = W * max(.10, (1 - max(0, (u - .62) / .38) ** 2.2 * .86)); k = .55 * max(0, (u - .55) / .45) ** 2; dk = .62 + k; return [(x, -w * .8, -.75 + .35 * u ** 3), (x, w * .8, -.75 + .35 * u ** 3), (x, w, -.2 + k * .4), (x, w, dk + .22), (x, w - .1, dk + .22), (x, w - .12, dk), (x, -w + .12, dk), (x, -w + .1, dk + .22), (x, -w, dk + .22), (x, -w, -.2 + k * .4)]
    X = [-L, -8.0, -7.0, -5.6, -4.0]; b.loft([ring(x) for x in X], 'teer', True); b.loft([ring(x) for x in (3.4, 5.0, 6.4, 7.5, 8.2, L)], 'teer', True)
    # middle part with the hold
    for sg in (-1, 1):
        w = W; P = [(-4.0, sg * w, .84), (3.4, sg * w, .84), (3.4, sg * w, -.2), (-4.0, sg * w, -.2)]; quad(b, P[::-1] if sg < 0 else P, 'teer', cell=2); P = [(-4.0, sg * w, -.2), (3.4, sg * w, -.2), (3.4, sg * w * .8, -.75), (-4.0, sg * w * .8, -.75)]; quad(b, P[::-1] if sg < 0 else P, 'teer', cell=2); b.box((-.3, sg * (w - .05), .73), (7.4, .1, .22), 'teer'); b.box((-.3, sg * (w - .38), .59), (7.4, .60, .07), 'oldcut', grain=1); b.box((-.3, sg * (w - .70), .62), (7.4, .07, .62), 'molengroen'); quad(b, [(-4.0, sg * (w - .69), -.5), (3.4, sg * (w - .69), -.5), (3.4, sg * (w - .69), .6), (-4.0, sg * (w - .69), .6)][::sg], 'oldcut', cell=2); B += [box(-.3, sg * (w - .36), .1, 3.7, .36, .54), box(-.3, sg * (w - .05), .75, 3.7, .05, .11)]
        [strut(b, (a, sg * (W * f0 + .015), z0), (e, sg * (W * f1 + .015), z1), .03, .09, 'molenwit') for a, e, f0, f1, z0, z1 in ((-4, 3.4, 1, 1, .62, .62),)]; b.lathe([(0, -.05), (.62, -.05), (.62, .05), (0, .05)], 'oldcut', 18, T(1.2, sg * (W + .14), .30, 0, 0, 0) @ T(rx=90)); strut(b, (1.2, sg * (W + .14), .8), (1.9, sg * (W + .10), 1.05), .1, .3, 'oldcut')
    quad(b, [(-4.0, -1.34, -.5), (3.4, -1.34, -.5), (3.4, 1.34, -.5), (-4.0, 1.34, -.5)], 'oldcut', cell=2); b.box((-4.0, 0, .62), (.08, 2.8, .62), 'molengroen'); b.box((3.4, 0, .62), (.08, 2.8, .62), 'molengroen'); [quad(b, P, 'oldcut', cell=2) for P in ([(-3.98, 1.34, -.5), (-3.98, -1.34, -.5), (-3.98, -1.34, .6), (-3.98, 1.34, .6)][::-1], [(3.38, -1.34, -.5), (3.38, 1.34, -.5), (3.38, 1.34, .6), (3.38, -1.34, .6)][::-1])]; B += [box(-.3, 0, -.6, 3.7, 1.4, .1), box(-4.0, 0, .3, .1, 1.4, .6), box(3.4, 0, .3, .1, 1.4, .6)]
    for x0, x1, hw in ((-7.6, -4.05, 1.55), (3.45, 7.6, 1.55)): B.append(box((x0 + x1) / 2, 0, .1, (x1 - x0) / 2, hw, .56))
    # planked cover on one half of the hold, crates in the other
    for k in range(8): b.box((-3.7 + .42 * k, 0, .97), (.40, 2.95, .05), 'zeil' if False else 'oldcut', grain=1)
    B.append(box(-2.2, 0, .92, 1.75, 1.47, .08)); s.put(b, 'romp', 'fixed', 'wood', B); b = MB(); B = []; stapel(b, B, 1.3, .7, -.5, 2, 5, q); stapel(b, B, 2.5, -.6, -.5, 88, 4, q); stapel(b, B, 2.5, .6, -.5, 90, 5, q); stapel(b, B, 1.2, -.7, -.5, -3, 3, q); s.put(b, 'lading', 'fixed', 'wood', B, inner=True)
    # cabin aft, rudder, mast, boom
    b = MB(); B = []; b.box((-5.7, 0, 1.05), (2.2, 2.5, .8), 'molengroen'); b.box((-5.7, 0, 1.49), (2.45, 2.75, .08), 'molenwit'); [b.box((-5.7 + k * .6, sg * 1.255, 1.1), (.36, .03, .26), 'ruit') for k in (-1, 1) for sg in (-1, 1)]; B.append(box(-5.7, 0, 1.1, 1.1, 1.25, .45)); b.box((-8.75, 0, .4), (.7, .1, 2.0), 'oldcut'); strut(b, (-8.6, 0, 1.45), (-6.9, 0, 1.62), .09, .11, 'molenrood')
    b.lathe([(.15, .3), (.14, 6), (.09, 11.6), (.02, 12.2)], 'oldcut', 9, T(3.75, 0)); B.append(box(3.75, 0, 5.5, .13, .13, 5.2)); b.tube([(3.55, 0, 2.05), (-6.0, .1, 2.45)], .085, 'oldcut', 7); P = [(3.5 - 9.0 * k / 12, .02 + .05 * math.sin(k * 2.3), 2.30 + .4 * k / 12 + .03 * math.sin(k * 1.7)) for k in range(13)]; b.tube(P, [.10 + .13 * math.sin(math.pi * (k + 1.5) / 15) + .012 * (k % 2) for k in range(13)], 'zeil', 9); [b.lathe([(.25, -.02), (.25, .02)], 'linen', 9, T(*P[k]) @ T(ry=90)) for k in range(1, 12, 2)]; b.tube([(3.75, 0, 11.4), (-6.0, .1, 2.6)], .012, 'iron', 4); [b.tube([(3.75, 0, 9.6), (3.0, sg * 1.95, .85)], .012, 'iron', 4) for sg in (-1, 1)]; b.tube([(3.75, 0, 11.2), (8.4, 0, 1.4)], .012, 'iron', 4); b.box((3.6, 0, 12.0), (.5, .02, .2), 'molenrood'); B.append(box(-1.2, .05, 2.3, 4.6, .12, .2)); s.put(b, 'tuig', 'fixed', 'wood', B); return s
if __name__ == '__main__': main('polder44', [molen, bollenschuur, loopbrug, kas_a, kas_b, panden, cafe, hoekhuis, waag, kerk, stolp, sluis, sluiswachter, ophaalbrug, boogbrug, kaden, waterpoort, heul, spul, ketelhuis, molentje, tjalk])
