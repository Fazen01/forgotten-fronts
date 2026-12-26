"""Houses of the forest map: half-timbered farmhouses, a barn, the forester's house, mill and sawmill, two ruins of the same shape. Run: FF_SUMMER=1 tools/blender/build.sh eifel.py haus_a haus_b ..."""
import sys, os; from functools import partial; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from holm import *
from houses44 import guard
EK = {'voss': (0, 0, 512, 160), 'komm': (512, 0, 1024, 160), 'trail': (0, 160, 512, 240), 'komm_': (512, 160, 1024, 240), 'voss_us': (0, 240, 512, 320), 'voss_': (512, 240, 1024, 320), 'mines': (0, 320, 512, 448), 'minen': (512, 320, 1024, 448), 'burst': (0, 448, 512, 576), 'saege': (512, 448, 1024, 576), 'muehle': (0, 576, 512, 704), 'forst': (512, 576, 1024, 704), 'nr': (0, 704, 256, 832), 'rauch': (256, 704, 512, 832), 'ration': (512, 704, 1024, 832), 'stollen': (0, 832, 512, 928), 'kirch': (512, 832, 1024, 928), 'cob': (0, 928, 256, 1024), 'cal': (256, 928, 512, 1024), 'tape': (512, 928, 1024, 1024)}
def ek(b, k, c, w, h, M=None): sign(b, EK[k], c, w, h, M, 'eifelk')
def sub(R4, h):
    """What is left of a rectangle (x0, x1, z0, z1) when a hole is cut out of it."""
    x0, x1, z0, z1 = R4; a, e, c, d = h
    if a >= x1 - .005 or e <= x0 + .005 or c >= z1 - .005 or d <= z0 + .005: return [R4]
    return [r for r in ((x0, a, z0, z1), (e, x1, z0, z1), (max(x0, a), min(x1, e), z0, c), (max(x0, a), min(x1, e), d, z1)) if r[1] - r[0] > .04 and r[3] - r[2] > .04]
def batten(b, M, r, y, t=.024, mat='balken', k=0):
    """Timber lying on a wall: only the faces one can see."""
    a, e, c, d = r; up = d - c > e - a; U = (lambda x, z: (z + k * .37, x + k * .21)) if up else (lambda x, z: (x + k * .37, z + k * .21)); f = y - t; quad(b, [(a, f, c), (e, f, c), (e, f, d), (a, f, d)], mat, M, [U(a, c), U(e, c), U(e, d), U(a, d)], 2.0)
    for p in ([(a, y, c), (a, f, c), (a, f, d), (a, y, d)], [(e, f, c), (e, y, c), (e, y, d), (e, f, d)], [(a, f, d), (e, f, d), (e, y, d), (a, y, d)], [(a, y, c), (e, y, c), (e, f, c), (a, f, c)]): quad(b, p, mat, M, [(0, 0), (.3, 0), (.3, .02), (0, .02)], 9)
def slant(b, M, p, q, w, y, t=.022, mat='balken'):
    """Slanting brace in the wall from p to q (x, z)."""
    L = math.dist(p, q); nx_, nz_ = -(q[1] - p[1]) / L * w / 2, (q[0] - p[0]) / L * w / 2; P = [(p[0] - nx_, p[1] - nz_), (q[0] - nx_, q[1] - nz_), (q[0] + nx_, q[1] + nz_), (p[0] + nx_, p[1] + nz_)]
    if P[1][0] < P[0][0]: P = P[::-1]
    b.add([(x, y - t, z) for x, z in P], [(0, 1, 2, 3)], [[(0, 0), (L, 0), (L, w), (0, w)]], mat, False, M)
    for i in (0, 2): (a, c), (e, d) = P[i], P[(i + 1) % 4]; quad(b, [(a, y, c), (e, y, d), (e, y - t, d), (a, y - t, c)], mat, M, [(0, 0), (L, 0), (L, .02), (0, .02)], 9)
def fach(s, id, M, x0, x1, z0, top, holes, out, inn, th=.3, ends=(False, False), seed=0, hp=None, mat='brick', core='brick', wood='balken', mid=.98, **k):
    """Section of a half-timbered wall: oak posts and rails with plaster between them. When it is shot through, the plaster goes and the oak stays."""
    mpanel(s, id, M, x0, x1, z0, top, holes, out, inn, th, ends=ends, seed=seed, hp=hp, mat=mat, core=core); f = top if callable(top) else (lambda x: top); y = -th / 2; z1 = min(f(x0), f(x1)); hs = [(a, e, max(c, z0), min(d, z1)) for a, e, c, d in holes if a < x1 and e > x0 and c < z1 and d > z0]; b = MB(); w = .15
    R_ = [(x0, x0 + w, z0, z1), (x0, x1, z1 - .17, z1), (x0, x1, z0, z0 + .16), (x0, x1, z0 + mid, z0 + mid + .12)] + ([(x1 - w, x1, z0, z1)] if ends[1] else [])
    for a, e, c, d in hs: R_ += [(max(x0, a - .12), a, z0, z1), (e, min(x1, e + .12), z0, z1), (max(x0, a), min(x1, e), d, d + .11)] + ([(max(x0, a), min(x1, e), c - .11, c)] if c > z0 + .2 else [])
    for i, r in enumerate(R_):
        L = [r] if r[1] - r[0] > .03 else []
        for h in hs: L = [q for p in L for q in sub(p, h)]
        for q in L: batten(b, M, q, y, .024 + .002 * (i % 3), wood, seed + i)
    if not hs and x1 - x0 > .8:
        a, e = x0 + w, x1 - (w if ends[1] else 0); c, d = z0 + .16, z1 - .17; u = seed % 4
        if ends[0] or ends[1]: slant(b, M, *(((a, c), (e, d)) if ends[1] else ((e, c), (a, d))), .14, y - .004, mat=wood)
        elif u == 0: slant(b, M, (a, c), (e, z0 + mid), .12, y - .004, mat=wood); slant(b, M, (e, c), (a, z0 + mid), .12, y - .006, mat=wood)
        elif u == 1: slant(b, M, (a, z0 + mid + .12), (e, d), .12, y - .004, mat=wood)
    s.put(b, id, 'wall', mat, [mbox(M, ((x0 + x1) / 2, 0, (z0 + z1) / 2), ((x1 - x0) / 2, th / 2, (z1 - z0) / 2))], hp=hp)
def shutters(s, id, M, th, wins, mat='laden', shut=(), q=None):
    """Green window boards, hooked back or closed or hanging by one hinge."""
    q = q or random.Random(len(id) * 7 + len(wins)); y = -th / 2
    for i, (c, w, a, e) in enumerate(wins):
        b = MB(); W = w / 2
        for sg in (-1, 1):
            r = q.random(); tilt = 0
            if i in shut: x = c + sg * W / 2
            else:
                if r < .10: continue
                x = c + sg * (w + .04); tilt = sg * -7 if r > .88 else 0
            K = M @ T(x, y - .045, (a + e) / 2) @ T(ry=tilt); b.box((0, 0, 0), (W - .01, .03, e - a), mat, ch=0, grain=2, M=K); [b.box((0, -.02, z), (W - .06, .014, .08), mat, ch=0, grain=0, M=K) for z in ((a - e) * .32, (e - a) * .32)]
        b.f and s.put(b, f'{id}{i}', 'window', 'wood', [mbox(M, (c, y - .05, (a + e) / 2), (w, .04, (e - a) / 2))], ghost=True, hp=24)
WIN = dict(style='none', sill=None, rev='balken', frame='white', deep=.12)
def slategable(s, id, M, D, z0, pitch, th, wins=(), seed=0, inn='planks', out='schiefer'): gable2(s, id, M, D, z0, pitch, out, inn, th, 4, wins, seed=seed, make=mpanel, mat='brick', core='wood', trim=None)
def at(o, d, L): return [(o.u(d, w[0]), *w[1:4]) for w in L]
def roof_(s, W, D, Z, P, nx=4, nj=2, ov=.45, ovx=.4, **k): return tile_roof(s, W, D, Z, P, ov, ovx, nx, nj, 'schiefer', 'planks', 'balken', **k)
def collar(s, id, W, D, z, P, n, h=1.9):
    """Beams across under the roof."""
    t = math.tan(rad(P)); w = D / 2 - h / t; b = MB()
    for i in range(n): x = -W / 2 + W * (i + 1) / (n + 1); b.box((x, 0, z + h), (.13, 2 * w + .3, .16), 'balken', ch=0, grain=1); b.box((x, 0, z + .02), (.16, D - .5, .2), 'balken', ch=0, grain=1)
    s.put(b, id, 'beam', 'wood', [box(-W / 2 + W * (i + 1) / (n + 1), 0, z + h, .07, w, .08) for i in range(n)], hp=140)
# ------------------------------------------------------------------ farmhouse, two storeys
def haus_a():
    """Ground floor of quarry stone, half-timbered storey above it, slate on roof and gables. Front and back door, a stair along the west wall."""
    s = town('haus_a'); W, D, F, U, Z, P = 10.4, 7.4, .42, 3.12, 5.72, 43; o = Shell(s, W, D, .36, 1.5); x0, x1, y0, y1 = inner(o); g = (F + .85, F + 2.05); u = (U + .82, U + 1.98)
    w0 = {'s': [(-3.7, 1.0, *g, WIN), (2.2, 1.0, *g, WIN), (4.0, 1.0, *g, WIN)], 'n': [(3.2, .9, *g, WIN), (-2.6, .9, *g, WIN)], 'e': [(-1.4, .95, *g, WIN), (1.6, .95, *g, WIN)], 'o': [(-2.2, .8, *g, WIN)]}; d0 = {'s': [(-.6, 1.12, 2.1)], 'n': [(.2, 1.08, 2.08)]}
    w1 = {'s': [(p, .9, *u, WIN) for p in (-3.7, -1.2, 1.4, 3.9)], 'n': [(p, .85, *u, WIN) for p in (-1.6, 1.2, 3.8)], 'e': [(-1.5, .9, *u, WIN), (1.5, .9, *u, WIN)], 'o': [(0, .9, *u, WIN)]}
    ii = lambda d, p: 'twigs' if p > 1.5 or d == 'e' else 'whitel'; i1 = lambda d, p: 'roses' if d == 'e' or p > .6 else 'whitel'
    o.storey(0, F, U - .1, 'bruchstone', ii, w0, d0, 1, core='bruchstone'); o.storey(1, U - .1, Z, 'gefach', 'whitel', w1, {}, 2, make=fach, core='brick')
    for d in 'seno': shutters(s, f'l0{d}', o.F[d], o.th, at(o, d, w0[d]), shut=(1,) if d == 'n' else ()); shutters(s, f'l1{d}', o.F[d], o.th, at(o, d, w1[d]), shut=(2,) if d == 's' else ())
    for d, m in (('e', 5), ('o', 6)): slategable(s, 'g' + d, sides(W, D)['seno'.index(d)], D, Z, P, .24, [(D / 2, .8, Z + .9, Z + 1.95)], m)
    door(s, 'df', o.F['s'], o.u('s', -.6), 1.08, 2.06, o.th, 'ladenr', 100, -1, F, 'balken'); door(s, 'db', o.F['n'], o.u('n', .2), 1.04, 2.04, o.th, 'ladenr', 97, 1, F, 'balken')
    inwall(s, 'i0', T(1.5, y0, rz=90), y1 - y0, F, U - .14, [(2.0, 1.1, 2.1)], 'whitel', 'twigs', .16, 7, trim='balken'); inwall(s, 'i1', T(.6, y0, rz=90), y1 - y0, U, Z, [(2.5, 1.1, 2.05)], 'whitel', 'roses', .14, 8, trim='balken')
    simpledeck(s, 'fl', o, F, lambda x, y: 'floor' if x > 1.5 else 'granite', 3, 2, kind='fixed', cx=(1.5,)); ys = -2.0; hole = (x0 - .1, x0 + 1.12, ys, ys + 3.6); simpledeck(s, 'up', o, U, 'planks', 5, 3, hole=hole, ceiling='whitel', hp=90, th=.14); stairs(s, 'st', T(x0 + .55, ys, F), 1.0, U - F, 14, .255, 1, 'balken'); guard(s, 'gd', [(x0 + 1.16, ys + 3.6), (x0 + 1.16, ys - .04), (x0 + .04, ys - .04)], U)
    collar(s, 'co', W, D, Z, P, 4); roof_(s, W, D, Z, P); stack(s, 'ka', 1.5, 1.2, U - .1, Z + 4.3, .62, .5, 'brick', 1)
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'bruchstone')] + steps(b, sides(W, D)[0], o.u('s', -.6), 1.9, F, 2, 'granite', run=.36) + steps(b, sides(W, D)[2], o.u('n', .2), 1.7, F, 2, 'granite', run=.36); s.put(b, 'base', 'fixed', 'rock', B); b = MB(); ek(b, 'kirch', (o.u('s', -2.1), -.2, F + 2.25), .72, .135, o.F['s']); s.put(b, 'schild', 'window', 'tin', [mbox(o.F['s'], (o.u('s', -2.1), -.2, F + 2.25), (.36, .02, .07))], ghost=True, hp=8)
    roundstove(s, 'of', .85, 1.2, F, U - F - .1, .3, 270); table(s, 't0', 3.5, -.9, F, 1.8, .85, 4, cloth='cloth', on=()); chair(s, 'c0', 3.1, -1.75, F, 172); chair(s, 'c1', 4.2, -.1, F, 20, 88); sofa(s, 'so', 3.2, y1 - .55, F, 180, 1.8); cupboard(s, 'sc', 2.0, -2.9 + .1, F, 90, 1.0) if False else dresser(s, 'dr', x1 - .32, -2.7 + .1, F, -90, 1.0)
    table(s, 't1', -1.3, 2.2, F, 1.4, .75, 90, on=()); goods(s, 'g0', [('sack', -4.5, 2.6, F, 1), ('sack', -4.1, 2.9, F, 3), ('box', -3.4, 2.9, F, 2)]); bench(s, 'be', -2.9, -2.95, F, 1.6); bed(s, 'b0', x1 - .65, 2.0, U, 180); bed(s, 'b1', 2.2, 2.3, U, 90) if False else trunk(s, 'tr', .96, -2.7, U, 90); trunk(s, 'tr2', -2.4, 2.8, U, 0); table(s, 't2', 4.1, -2.4, U, 1.0, .6, 90); chair(s, 'c2', 3.3, -2.2, U, 80); sacks(s, 'sa', -1.2, y0 + .32, U, 3, 1, 3, 0, 4)
    bulb(s, 3.5, -.9, F + 2.15, 'lamp'); bulb(s, -1.4, -.4, F + 2.2, 'lamp2'); bulb(s, -1.04, 0, Z + 1.2, 'lamp3'); bulb(s, 3.12, 0, Z + 1.2, 'lamp4'); s.mark('door', 0, -D / 2 - 1.6, 0); return s
# ------------------------------------------------------------------ small farmhouse with the stable under the same roof
def haus_b():
    """One storey, home on the left and stable on the right, hayloft above with an opening in the gable."""
    s = town('haus_b'); W, D, F, Z, P = 11.6, 6.8, .3, 3.0, 47; o = Shell(s, W, D, .32, 1.45); x0, x1, y0, y1 = inner(o); g = (F + .85, F + 2.0); mx = 1.3
    w0 = {'s': [(-4.3, .95, *g, WIN), (-2.6, .95, *g, WIN), (.3, .8, *g, WIN)], 'n': [(-3.8, .9, *g, WIN), (-.4, .9, *g, WIN), (4.4, .7, F + 1.3, F + 1.95, WIN)], 'e': [(1.8, .7, F + 1.3, F + 1.95, WIN)], 'o': [(-1.3, .95, *g, WIN), (1.4, .95, *g, WIN)]}; d0 = {'s': [(-1.1, 1.1, 2.1), (3.7, 2.1, 2.3)], 'n': [(2.4, 1.1, 2.1)]}
    o.storey(0, F, Z, lambda d, p: 'bruchstone' if d == 'e' or (d in 'sn' and p > mx) else 'gefach', lambda d, p: 'palow' if d == 'e' or (d in 'sn' and p > mx) else 'whitel', w0, d0, 11, make=lambda s_, id, M, a, e, z, top, h, out, inn, *r, **k: (fach if out == 'gefach' else mpanel)(s_, id, M, a, e, z, top, h, out, inn, *r, **{**k, 'core': 'bruchstone' if out == 'bruchstone' else 'brick'}))
    for d in 'sno': shutters(s, f'l{d}', o.F[d], o.th, at(o, d, [w for w in w0[d] if w[1] > .75]), 'ladenr', shut=(0,) if d == 'n' else ())
    slategable(s, 'go', sides(W, D)[3], D, Z, P, .24, [(D / 2, .85, Z + .8, Z + 1.9)], 12); gable2(s, 'ge', sides(W, D)[1], D, Z, P, 'barn', 'planks', .2, 4, (), [(D / 2, 1.3, Z, Z + 2.0)], seed=13, trim=None); door(s, 'df', o.F['s'], o.u('s', -1.1), 1.06, 2.06, o.th, 'laden', 95, 1, F, 'balken'); doubledoor(s, 'ds', o.F['s'], o.u('s', 3.7), 2.06, 2.26, o.th, 'barn', 110, F, 'balken'); door(s, 'dn', o.F['n'], o.u('n', 2.4), 1.06, 2.06, o.th, 'barn', 96, -1, F, 'balken')
    inwall(s, 'i0', T(mx, y0, rz=90), y1 - y0, F, Z - .12, [(3.9, 1.1, 2.05)], 'whitel', 'palow', .2, 14, trim='balken'); hole = (x1 - 1.15, x1 + .1, -2.2, 1.3); simpledeck(s, 'fl', o, F, lambda x, y: 'granite' if x > mx else 'floor', 3, 1, kind='fixed', cx=(mx,)); simpledeck(s, 'up', o, Z, 'planks', 5, 3, hole=hole, ceiling='planks', hp=80, th=.14); stairs(s, 'st', T(x1 - .56, 1.3, F, rz=180), .95, Z - F, 13, .265, 1, 'balken'); guard(s, 'gd', [(x1 - 1.2, 1.3), (x1 - 1.2, -2.26), (x1 - .05, -2.26)], Z)
    collar(s, 'co', W, D, Z, P, 5, 2.1); roof_(s, W, D, Z, P); stack(s, 'ka', -1.9, 1.4, Z - .1, Z + 4.4, .6, .5, 'brick', 1); b = MB(); s.put((lambda b_: (b_.box((W / 2 + .7, 0, Z + 2.5), (1.5, .14, .16), 'balken', grain=0), b_)[1])(b), 'kran', 'beam', 'wood', [box(W / 2 + .7, 0, Z + 2.5, .75, .07, .08)], hp=60)
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'bruchstone')] + steps(b, sides(W, D)[0], o.u('s', -1.1), 1.8, F, 1, 'granite', run=.38) + steps(b, sides(W, D)[0], o.u('s', 3.7), 2.8, F, 1, 'granite', run=.5) + steps(b, sides(W, D)[2], o.u('n', 2.4), 1.7, F, 1, 'granite', run=.38); s.put(b, 'base', 'fixed', 'rock', B)
    oven_ = MB(); oven_.box((-1.9, 1.4, F + .45), (1.5, .8, .9), 'tilesv' if False else 'bruchstone', ch=.03); oven_.box((-1.9, 1.4, F + 1.75), (.75, .55, 1.75), 'whitel', ch=.02); oven_.box((-1.9, .985, F + .5), (.5, .03, .4), 'iron', ch=0); s.put(oven_, 'herd', 'fixed', 'brick', [box(-1.9, 1.4, F + .45, .75, .4, .45), box(-1.9, 1.4, F + 1.75, .37, .27, .88)])
    table(s, 't0', -4.0, -.6, F, 1.7, .85, 90); bench(s, 'b0', -4.85, -.6, F, 1.6, 90); chair(s, 'c0', -3.2, -.9, F, 260); chair(s, 'c1', -3.0, .6, F, 130, 88); bed(s, 'bd', -4.6, 2.3, F, 0) ; cupboard(s, 'cu', .85, -2.0, F, -90, 1.1, mat='laden')
    b = MB(); [b.box((x, y1 - .4, F + .65), (.08, .78, 1.3), 'barn', ch=0, grain=1) for x in (3.9,)]; b.box((4.6, y1 - .45, F + .55), (1.5, .5, .12), 'planks', ch=0, grain=0); b.box((4.6, y1 - .68, F + .7), (1.5, .05, .34), 'planks', ch=0, grain=0); s.put(b, 'stall', 'panel', 'wood', [box(3.9, y1 - .4, F + .65, .05, .39, .65), box(4.6, y1 - .45, F + .6, .75, .25, .25)], inner=True, hp=50); goods(s, 'gs', [('can', 1.9, 1.0, F, 1), ('can', 2.0, -.6 + 2.0, F, 2), ('box', 1.9, -2.7, F, 3)])
    b = MB(); q = random.Random(5); [pillow(b, x, x + 1.5, y, y + 1.4, Z, h, seed=k, mat='hay') for k, (x, y, h) in enumerate(((-4.9, -1.3, .8), (-3.4, -1.0, .6), (-4.7, .2, .7), (.4, .5, .7)))]; s.put(b, 'heu', 'panel', 'hay', [box(-4.0, -.2, Z + .3, 1.4, 1.0, .3)], inner=True, hp=60); bulb(s, -3.6, -.5, F + 2.0, 'lamp'); bulb(s, 3.4, 0, F + 2.15, 'lamp2'); s.mark('door', 0, -D / 2 - 1.6, 0); return s
# ------------------------------------------------------------------ barn
def scheune():
    """Timber barn one can walk straight through, with a hayloft on one side."""
    s = town('scheune'); W, D, F, Z, P, th = 11.0, 7.0, .12, 3.9, 42, .16; S, E, N, O = sides(W, D); X = lambda x: x + W / 2; k = dict(th=th, step=1.6, out='greyv', inn='planks', trim='balken', mat='wood', levels=2); gate = 3.0
    wall(s, 's', S, W, F, Z, [(X(-4.2), .8, F + 1.5, F + 2.2)], [(X(.6), gate, 3.0)], seed=1, frames=False, **k); wall(s, 'n', N, W, F, Z, [(W / 2 + 4.2, .8, F + 1.5, F + 2.2)], [(W / 2 - .6, gate, 3.0)], seed=2, frames=False, **k); wall(s, 'e', E, D, F, Z, (), [(1.7, 1.15, 2.1)], seed=3, **k); wall(s, 'w', O, D, F, Z, [(D / 2, .9, F + 1.4, F + 2.2)], (), seed=4, frames=False, **k)
    gable2(s, 'ge', E, D, Z, P, 'greyv', 'planks', th, 4, [(D / 2, 1.0, Z + .6, Z + 1.6)], seed=5, trim=None, winkw={'panes': (1, 1)}); gable2(s, 'gw', O, D, Z, P, 'greyv', 'planks', th, 4, (), [(D / 2, 1.2, F + 2.75, F + 4.65)], seed=6, trim=None)
    b = MB()
    for M, L in ((S, W), (N, W), (E, D), (O, D)): [batten(b, M, r, -th / 2, .05, 'balken', i) for i, r in enumerate([(0, L, Z - .2, Z), (0, L, F, F + .18)] if L == D else [(0, L, Z - .2, Z)])]
    s.put(b, 'rahmen', 'window', 'wood', [box(0, -D / 2, Z - .1, W / 2, .1, .1)], ghost=True, hp=120)
    b = MB()  # one leaf stands open, one lies in the grass
    for M, x, op, id in ((S, X(.6) - gate / 2, 118, 'a'), (N, W / 2 - .6 + gate / 2, -112, 'b')):
        K = M @ T(x, -th / 2 - .03, 0) @ T(rz=op if op < 0 else -op) @ T(rz=0 if op > 0 else 180); L_ = MB(); L_.box((gate / 4, 0, F + 1.48), (gate / 2, .05, 2.9), 'ladenr', ch=0, grain=2, M=K); [L_.box((gate / 4, -.045, z), (gate / 2 - .1, .04, .16), 'balken', ch=0, grain=0, M=K) for z in (F + .5, F + 2.5)]; s.put(L_, 'tor' + id, 'panel', 'wood', [mbox(K, (gate / 4, 0, F + 1.48), (gate / 4, .03, 1.45))], hp=60)
    lx = -1.4; b = MB(); [b.box((x, y, F + 1.35), (.2, .2, 2.5), 'balken', ch=0, grain=2) for x in (lx,) for y in (-2.0, 1.2)]; b.box((lx, 0, F + 2.55), (.2, D - .4, .2), 'balken', ch=0, grain=1); [strut(b, (lx, y, F + 1.8), (lx, y + sg * .7, F + 2.5), .1, .12, 'balken') for y, sg in ((-2.0, 1), (1.2, -1))]; s.put(b, 'staender', 'beam', 'log', [box(lx, y, F + 1.3, .1, .1, 1.3) for y in (-2.0, 1.2)], hp=200); hl = (lx - 1.15, lx + .15, 1.5, 3.42) if False else (-2.75, -1.35, 1.35, 3.45)
    floor(s, 'bo', -W / 2 + .1, lx + .1, -D / 2 + .1, D / 2 - .1, F + 2.75, 3, 3, th=.12, mat='planks', kind='beam', hole=(-W / 2 + .1, -W / 2 + 1.15, -3.2, .2), hp=80); stairs(s, 'st', T(-W / 2 + .65, -3.2, F), .95, 2.75, 13, .26, 1, 'balken'); guard(s, 'gd', [(-W / 2 + 1.2, -3.2), (-W / 2 + 1.2, .22)], F + 2.75); guard(s, 'gd2', [(lx + .05, -3.3), (lx + .05, -.9)], F + 2.75)
    collar(s, 'co', W, D, Z, P, 4, 1.9); roof_(s, W, D, Z, P, 4, 2)
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'bruchstone', .1, .8, .3)]; quad(b, [(-W / 2 + .1, -D / 2 + .1, F), (W / 2 - .1, -D / 2 + .1, F), (W / 2 - .1, D / 2 - .1, F), (-W / 2 + .1, D / 2 - .1, F)], 'earth', None, None, 1.0); s.put(b, 'base', 'fixed', 'dirt', B); b = MB(); z2 = F + 2.75
    [pillow(b, x, x + 1.6, y, y + 1.4, z, h, seed=k_, mat='hay') for k_, (x, y, z, h) in enumerate(((-3.9, 1.5, z2, .9), (-2.9, 1.7, z2, .7), (-3.8, -1.0, z2, .6), (-5.2, 1.6, F, .9), (-3.9, 1.9, F, .8), (3.6, 1.9, F, 1.0), (3.4, .9, F, .6)))]; s.put(b, 'heu', 'panel', 'hay', [box(-3.0, 2.4, z2 + .35, 1.0, .7, .35), box(-4.3, 2.4, F + .35, 1.1, .7, .35), box(4.3, 2.4, F + .4, .8, .8, .4)], inner=True, hp=70); goods(s, 'g', [('box', 4.7, -2.6, F, 1), ('sack', 4.6, -1.9, F, 2), ('sack', 4.7, -1.4, F, 4), ('tub', 3.0, -3.0, F, 3)]); sacks(s, 'sa', -4.0, -3.0, z2, 3, 1, 3, 0, 6) if False else None
    s.mark('door', 0, -D / 2 - 1.6, 0); return s
# ------------------------------------------------------------------ the forester's house, a dressing station of both sides
def forsthaus():
    """Clad in slate from top to bottom, white windows, green shutters, antlers over the door. Inside: stretchers, a table with bandages."""
    s = town('forsthaus'); W, D, F, Z, P = 8.4, 6.2, .42, 3.05, 44; o = Shell(s, W, D, .28, 1.45); x0, x1, y0, y1 = inner(o); g = (F + .85, F + 2.0); wk = dict(style='none', sill=None, rev='white', frame='white', deep=.1); w0 = {'s': [(-2.7, .95, *g, wk), (2.7, .95, *g, wk)], 'n': [(-2.4, .9, *g, wk), (.6, .9, *g, wk)], 'e': [(-.9, .95, *g, wk)], 'o': [(-1.2, .95, *g, wk), (1.3, .95, *g, wk)]}; d0 = {'s': [(0, 1.14, 2.1)], 'n': [(2.9, 1.08, 2.08)]}
    o.storey(0, F, Z, 'schiefer', lambda d, p: 'planks' if d == 'o' or p < -.4 else 'whitel', w0, d0, 21, core='wood', mat='wood'); [shutters(s, f'l{d}', o.F[d], o.th, at(o, d, w0[d])) for d in 'seno']; [slategable(s, 'g' + d, sides(W, D)['seno'.index(d)], D, Z, P, .2, [(D / 2, .8, Z + .75, Z + 1.75)], m) for d, m in (('e', 22), ('o', 23))]; door(s, 'df', o.F['s'], o.u('s', 0), 1.1, 2.06, o.th, 'laden', 100, 1, F, 'white'); door(s, 'dn', o.F['n'], o.u('n', 2.9), 1.04, 2.04, o.th, 'laden', 95, -1, F, 'white')
    b = MB(); [batten(b, sides(W, D)[k], (0, L, Z - .16, Z), -.0, .03, 'white', k) for k, L in enumerate((W, D, W, D))]; M = o.F['s']; u = o.u('s', 0); ek(b, 'forst', (u, -.17, F + 2.36), 1.5, .375, M)
    for sg in (-1, 1): b.tube([(u + sg * .05, -.2, F + 2.68), (u + sg * .3, -.34, F + 2.86), (u + sg * .42, -.4, F + 3.2), (u + sg * .3, -.42, F + 3.5)], [.024, .02, .016, .004], 'gefach', 5, M=M); [b.tube([p, q], [.014, .003], 'gefach', 4, M=M) for p, q in (((u + sg * .3, -.34, F + 2.86), (u + sg * .24, -.52, F + 3.04)), ((u + sg * .4, -.39, F + 3.08), (u + sg * .58, -.46, F + 3.26)))]
    b.box((u, -.17, F + 2.68), (.18, .05, .22), 'balken', M=M); s.put(b, 'zier', 'window', 'wood', [mbox(M, (u, -.2, F + 2.7), (.7, .08, .4))], ghost=True, hp=20); inwall(s, 'i0', T(-.7, y0, rz=90), y1 - y0, F, Z - .1, [(3.8, 1.12, 2.08)], 'planks', 'whitel', .14, 24, trim='white'); simpledeck(s, 'fl', o, F, 'floor', 2, 1, kind='fixed'); collar(s, 'co', W, D, Z, P, 3); roof_(s, W, D, Z, P, 3, 2); stack(s, 'ka', -.7, .1 - .9, F + 2.2, Z + 4.0, .55, .5, 'brick', 1)
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'bruchstone')] + steps(b, sides(W, D)[0], u, 1.9, F, 2, 'granite', run=.36) + steps(b, sides(W, D)[2], o.u('n', 2.9), 1.6, F, 2, 'granite', run=.36); s.put(b, 'base', 'fixed', 'rock', B)
    def stretcher(id, x, y, rz, bl='blanket'):
        b = MB(); M = T(x, y, F, rz=rz); [b.tube([(-1.12, sy * .27, .2), (1.12, sy * .27, .2)], .022, 'balken', 5, M=M) for sy in (-1, 1)]; [b.box((sx * .7, sy * .27, .09), (.04, .04, .18), 'iron', ch=0, M=M) for sx in (-1, 1) for sy in (-1, 1)]; pillow(b, -.92, .92, -.26, .26, .19, .03, M, mat='canvas'); pillow(b, -.9, .35, -.29, .29, .21, .07, M, seed=int(x * 3), mat=bl); pillow(b, .5, .88, -.2, .2, .21, .09, M, mat='linen'); s.put(b, id, 'panel', 'canvas', [mbox(M, (0, 0, .13), (1.05, .28, .12))], inner=True, hp=22)
    stretcher('tr0', 1.2, 1.9, 0); stretcher('tr1', 3.4, -1.2, 90); stretcher('tr2', -2.9, 2.0, 0, 'cloth'); table(s, 't0', -2.5, -.6, F, 1.7, .75, 90, cloth='linen'); chair(s, 'c0', -1.5, -2.3, F, 200); cupboard(s, 'cu', -3.6, -.2 + .1, F, 90, 1.0, mat='whitev') if False else dresser(s, 'cu', x0 + .3, -1.6 + 1.5, F, 90, 1.0); roundstove(s, 'of', -.2, -.8, F, Z - F + .2, .28, 90); goods(s, 'g', [('box', 1.6, -2.5, F, 1), ('tub', .9, -2.5, F, 2)]); trunk(s, 'tk', 2.6, -2.55, F, 0); bulb(s, 1.6, .2, F + 2.2, 'lamp'); bulb(s, -2.4, -.2, F + 2.2, 'lamp2'); s.mark('door', 0, -D / 2 - 1.6, 0); return s
if __name__ == '__main__': main('eifel', [haus_a, haus_b, scheune, forsthaus])
