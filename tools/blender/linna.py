"""The castle on its island: keep, gate, walls. Run: FF_SUMMER=1 tools/blender/build.sh linna.py linnantorni linnanportti ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitcity import *
from sisustus import *
from viipuri import inner, base
H = 5.6  # how high the walkway on the castle wall lies
LOW = -1.6  # how deep the walls go down, so that they can stand on a slope
def block(b, B, x0, x1, y0, y1, z0, z1, mat='boulder', M=None, cell=2.6, top=None):
    """Solid stone block with evenly laid faces, and its collision box."""
    for q, m in (([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], mat), ([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], mat), ([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], mat), ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], mat), ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top or mat)): quad(b, q, m, M, cell=cell)
    B.append(mbox(M or I4, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)))
def linnantorni():
    s = town('linnantorni'); W, th, L = 13.4, 1.5, [.5, 4.9, 9.1, 13.3]; sh = Shell(s, W, W, th, 2.7); x0, x1, y0, y1 = inner(sh); st = dict(kind='T', style='rough', rev='boulder', orn='granite', sill='granite', frame='brown', inn='whitel'); k = dict(core='boulder', mat='stone', hp=900)
    slit = lambda p, z: (p, .75, z + 1.2, z + 2.6, dict(kind='1')); win = lambda p, z: (p, 1.15, z + 1.0, z + 2.8)
    sh.storey(0, L[0], L[1], 'boulder', 'whitel', {'s': [slit(3.0, L[0])], 'e': [slit(-2.4, L[0])], 'n': [slit(2.4, L[0])], 'o': [slit(-3.2, L[0])]}, {'s': [(-1.0, 1.8, 2.8)], 'e': [(2.4, 1.4, 2.4)]}, 151, st, **k)
    for i in (1, 2): sh.storey(i, L[i], L[i + 1], 'boulder', 'whitel', {'s': [win(-2.6, L[i]), win(2.6, L[i])], 'e': [win(-2.2, L[i]), win(2.2, L[i])], 'n': [win(2.4, L[i])], 'o': [win(-3.0, L[i])]}, {}, 152 + i * 2, st, **k)
    cdoor(s, 'd', sh.F['s'], sh.u('s', -1.0), 1.8, 2.8, th, L[0], 'brown', double=True, rev='boulder'); cdoor(s, 'de', sh.F['e'], sh.u('e', 2.4), 1.4, 2.4, th, L[0], 'brown', rev='boulder'); b = MB(); moulding(b, sh, L[1] - .1, [(0, .2, .08)], 'granite'); moulding(b, sh, L[3] - .55, [(0, .2, .12), (.2, .4, .22), (.4, .55, .3)], 'granite'); quoins(b, sh, L[0], L[3] - .6, 'granite', ('se', 'so', 'ne', 'no'), .5, .05); hoops(s, b, 'band', 'stone')
    simpledeck(s, 'fl', sh, L[0], 'stone', 3, 3, kind='fixed'); xc, ys = x0 + 1.34, y1 - 12 * .27 - 1.3; h1 = (x0 - .1, xc + 1.27, ys, y1 + .1); h3 = (-1.3, 1.2, -.7, 3.3)
    for i in (1, 2): simpledeck(s, f'u{i}', sh, L[i], 'planks', 4, 4, hole=h1, th=.2, ceiling='planks', hp=160); dogleg(s, f'st{i}', T(xc, ys, L[i - 1]), 1.18, L[i] - L[i - 1], 24, .27, 1.3, .1); rail(s, f'rl{i}', [(xc + 1.3, y1), (xc + 1.3, ys - .02)], L[i])
    rail(s, 'rl2b', [(x0, ys - .03), (xc - .03, ys - .03)], L[2]); simpledeck(s, 'u3', sh, L[3], 'stone', 4, 4, hole=h3, th=.24, ceiling='planks', hp=260); dogleg(s, 'st3', T(-.05, -.7, L[2]), 1.1, L[3] - L[2], 24, .24, 1.1, .1); rail(s, 'rl3', [(1.24, 3.3), (1.24, -.72)], L[3]); rail(s, 'rl4', [(-1.34, 3.3), (-1.34, -.73), (-.08, -.73)], L[3])
    b = MB(); B = []; Q = W / 2 - .5; [block(b, B, *c, L[3] - .3, L[3] + .025, 'granite', top='stone') for c in ((-W / 2, W / 2, -W / 2, -x1 + .02), (-W / 2, W / 2, x1 - .02, W / 2), (-W / 2, -x1 + .02, -x1, x1), (x1 - .02, W / 2, -x1, x1))]; s.put(b, 'walk', 'fixed', 'rock', B); [merlons(s, f'mer{d}', M, W, L[3], 0, .5, .8, 1.75, 1.15, .85) for d, M in zip('seno', sides(W, W))]
    # eight-sided top one can fight from, above it a closed drum and the dome
    o = Poly(s, 8, 4.75, .55); z, zz = L[3], 17.5; o.storey(4, z, zz, 'whitel', 'whitel', {a: (1.1, z + 1.0, z + 2.8) for a in (45, 90, 135, 180, 225, 315)}, {270: (1.3, 2.4), 0: (1.3, 2.4)}, 158, dict(kind='T', style='band', rev='whitel', orn='granite', sill='granite', frame='brown', arch=.0), hp=420)
    for i, a in enumerate((270, 0)): cdoor(s, f'dt{i}', o.F[o.side(a)], o.L / 2, 1.3, 2.4, .55, z, 'brown', rev='whitel', hinge=(-1, 1)[i])
    b = MB(); o.band(b, z, .3, .08, 'granite'); o.band(b, zz - .35, .35, .2, 'trimstone'); hoops(s, b, 'oband', 'stone'); o.deck('oc', zz, 'planks', 2, r=o.ap - .3); dg = [22.5 + 45 * k_ for k_ in range(9)]; oriel(s, 'drum', (0, 0), 4.05, dg, [zz, 20.3], 'whitel', win=(.8, .7, 2.0), mat='thick', hp=None, orn='trimstone', base=0, frame='brown'); spire(s, 'skirt', (0, 0), [(5.05, zz - .02), (5.05, zz + .08), (4.0, zz + .75)], 'tinblack', 8, 22.5, 900, False)
    spire(s, 'dome', (0, 0), [(4.4, 20.2), (4.45, 20.4), (4.2, 21.3), (3.5, 22.3), (2.3, 23.1), (1.5, 23.5), (1.42, 23.9), (1.42, 25.2), (1.75, 25.35), (1.25, 26.1), (.45, 26.9), (.12, 27.5), (.05, 29.2)], 'tinblack', 8, 22.5, 900)
    for i, r_ in ((0, .42), (1, .3)): column(s, f'co{i}', 1.4, -.6, L[i], L[i + 1] - .2, r_, 'granite', 'granite', 900)
    for i in (1, 2, 3): b = MB(); [strut(b, (y0 - .2, y, L[i] - .34 + .0), (x1 + .2, y, L[i] - .34), .26, .28, 'oldcut') for y in ((-3.2, -.6) if i < 3 else (-3.2, -.95))]; s.put(b, f'bm{i}', 'beam', 'wood', [box(0, y, L[i] - .34, x1, .13, .14) for y in ((-3.2, -.6) if i < 3 else (-3.2, -.95))], hp=420)
    goods(s, 'g0', [('barrel', 4.5, -4.5, L[0], 1), ('barrel', 3.7, -4.6, L[0], 2), ('barrel', 4.6, -3.7, L[0], 3), ('box', -4.4, -4.4, L[0], 4), ('box', -4.5, -3.5, L[0], 5), ('sack', .8, 4.6, L[0], 6), ('sack', 1.4, 4.7, L[0], 7)]); table(s, 'tb', 3.4, .4, L[1], 2.4, 1.0, 90, mat='darkwood'); bench(s, 'b1', 4.3, .4, L[1], 2.0, 90, 'darkwood'); bench(s, 'b2', 2.5, .6, L[1], 2.0, 90, 'darkwood'); trunk(s, 'tr', -3.0, -4.6, L[1], 180, 1.2, 'oldcut'); roundstove(s, 'os', 4.4, 4.4, L[1], 3.8, .4)
    table(s, 'tm', 3.2, 0, L[2], 2.0, 1.2, 90, mat='darkwood'); chair(s, 'c1', 4.2, .2, L[2], -90, 0, 'darkwood'); chair(s, 'c2', 3.0, -1.6, L[2], 180, 0, 'darkwood'); b = MB(); papersheap(b, 3.2, -.1, L[2] + .77, 21, n=5, r=.35); s.put(b, 'map', 'window', 'cloth', [box(3.2, 0, L[2] + .79, .4, .7, .03)], inner=True, ghost=True, hp=6); goods(s, 'g2', [('box', -4.4, -4.4, L[2], 1), ('box', -3.5, -4.5, L[2], 2), ('box', 4.5, 4.4, L[2], 3)]); goods(s, 'g3', [('box', 2.6, -1.2, L[3], 4), ('box', -2.6, -1.6, L[3], 5)])
    for i, q in enumerate(((1.4, -3.0, L[0] + 2.8), (-1.6, 1.4, L[0] + 2.8), (2.6, -2.2, L[1] + 2.6), (2.4, -2.4, L[2] + 2.6), (-2.4, -2.6, L[2] + 2.6))): bulb(s, *q, id=f'lamp{i}', shade='brass')
    base(s, sh, L[0], (('s', -1.0, 1.9), ('e', 2.4, 1.5)), 'granite'); rubbles(s, ((0, 0, 9, 9),), L[0], ('boulder', 'planks', 'oldcut')); return s
def linnanportti():
    """Gate through the wall: 9.6 m wide, 2.2 + 3 m deep, two round towers in front. The walkway goes on over it."""
    s = town('linnanportti'); W, D, P = 9.6, 5.2, 1.75; y0, y1 = -2.6, 2.6; b = MB(); B = []
    for sg in (-1, 1): a, e = sorted((sg * P, sg * W / 2)); block(b, B, a, e, y0, y1, LOW, H, top='stone')
    n = len(B); Bt = []; quad(b, [(-P, y0, 4.3), (P, y0, 4.3), (P, y0, H), (-P, y0, H)], 'boulder', None, cell=2); quad(b, [(P, y1, 4.3), (-P, y1, 4.3), (-P, y1, H), (P, y1, H)], 'boulder', None, cell=2); quad(b, [(-P, y0, H), (P, y0, H), (P, y1, H), (-P, y1, H)], 'stone', None, cell=2); B.append(box(0, 0, (4.3 + H) / 2, P, D / 2, (H - 4.3) / 2)); s.put(b, 'body', 'fixed', 'rock', B)
    archtop(s, 'arch', I4, 0, 2 * P, 4.3, 1.5, D, 'boulder', 'boulder', 'granite', kind='fixed'); b = MB(); quad(b, [(-P, y0, .02), (P, y0, .02), (P, y1, .02), (-P, y1, .02)], 'cobble', None, cell=1); s.put(b, 'road', 'fixed', 'rock', [box(0, 0, -.1, P, D / 2, .12)])
    for i, sg in enumerate((-1, 1)):
        c = (sg * 3.7, y0 - .2); b = MB(); R = lambda r, z: [(c[0] + r * math.cos(rad(22.5 + k * 45)), c[1] + r * math.sin(rad(22.5 + k * 45)), z) for k in range(8)]; b.loft([R(r, z) for r, z in ((1.95, LOW), (1.75, 1.2), (1.7, 6.6), (1.95, 6.9), (1.95, 8.6))], 'boulder', False, False); [ybox(b, -.09, .09, -1.62, -1.55, 3.0, 4.1, 'dark', T(*c, rz=a)) for a in (-45, 0, 45)]; [ybox(b, -.4, .4, -1.85, -1.78, 7.4, 8.0, 'dark', T(*c, rz=a)) for a in (-90, -45, 0, 45, 90)]
        s.put(b, f'tur{i}', 'fixed', 'rock', [box(*c, 4, 1.6, .7, 4.6), box(*c, 4, .7, 1.6, 4.6), box(*c, 4, 1.25, 1.25, 4.6)]); spire(s, f'cone{i}', c, [(2.25, 8.45), (2.28, 8.6), (1.5, 9.9), (.6, 11.6), (.06, 12.8)], 'tiles', 8, 22.5, 400)
    merlons(s, 'mf', T(-1.95, y0), 3.9, H, 0, .5, .8, 1.65, 1.0, .8); merlons(s, 'mb', T(-W / 2, y1 - .4), W, H, 0, .4, .55, .55, W, 0)
    for i, sg in enumerate((-1, 1)):
        b = MB(); x = sg * (P - .1); a, e = .55, 2.35; [ybox(b, x - .055, x + .055, a + k * (e - a) / 7 + .004, a + (k + 1) * (e - a) / 7 - .004, .06, 3.0 - .05 * (k % 2), 'oldcut') for k in range(7)]; [ybox(b, x - sg * .08, x - sg * .05, a, e, z, z + .11, 'iron') for z in (.5, 1.5, 2.5)]; s.put(b, f'gate{i}', 'door', 'wood', [box(x, (a + e) / 2, 1.5, .06, .9, 1.45)], hp=300)
    b = MB(); [ybox(b, x - .035, x + .035, -1.4, -1.33, 2.95, 4.25, 'iron') for x in np.linspace(-1.45, 1.45, 11)]; [ybox(b, -1.5, 1.5, -1.41, -1.32, z, z + .06, 'iron') for z in (3.15, 3.6)]; s.put(b, 'portc', 'fixed', 'steel', [box(0, -1.36, 3.6, 1.5, .05, .64)]); return s
def muuri(name='muuri', L=10.0, th=2.2):
    """Ten metres of castle wall with a walkway behind the battlements. Outside is the front."""
    s = town(name); b = MB(); B = []; block(b, B, -L / 2, L / 2, -th / 2, th / 2, LOW, H, top='stone'); quad(b, [(-L / 2, -th / 2 - .35, LOW), (L / 2, -th / 2 - .35, LOW), (L / 2, -th / 2, 1.8), (-L / 2, -th / 2, 1.8)], 'boulder', None, cell=2.6); B.append(mbox(Matrix.Translation((0, -th / 2 - .175, .6)) @ Matrix.Rotation(-math.atan2(.35, 2.4), 4, 'X'), (0, .1, 0), (L / 2, .1, math.hypot(.35, 2.4) / 2))); ybox(b, -L / 2, L / 2, -th / 2 - .1, -th / 2 + .05, H - .3, H - .1, 'granite'); ybox(b, -L / 2, L / 2, th / 2 - .05, th / 2 + .12, H - .16, H + .02, 'granite'); s.put(b, 'body', 'fixed', 'rock', B); merlons(s, 'm', T(-L / 2, -th / 2), L, H, 0, .5, .8, 1.65, 1.15, .9, ends=.45); return s
def muuriaukko():
    """The same wall shot through: a gap with a heap of stones to climb."""
    s = town('muuriaukko'); L, th = 10.0, 2.2; b = MB(); B = []; hs = [H, H, 4.7, 3.1, 1.5, .5, .4, .9, 2.4, 3.9, 5.0, H, H]; n = len(hs); w = L / n; q = random.Random(5)
    for i, h in enumerate(hs):
        a = -L / 2 + i * w; k = 3 if h < H else 1
        for j in range(k): ya, ye = -th / 2 + j * th / k, -th / 2 + (j + 1) * th / k; block(b, B, a, a + w, ya, ye, LOW, h + (q.uniform(-.35, .35) if k > 1 else 0), top='boulder' if k > 1 else 'stone')
    s.put(b, 'body', 'fixed', 'rock', B); [merlons(s, f'm{i}', T(x, -th / 2), 1.5, H, 0, .5, .8, 1.65, 1.0, .5) for i, x in enumerate((-L / 2, L / 2 - 1.5))]; b = MB(); B = []
    top = lambda x, y: min(.92, 1.0 - max(0, abs(y) - .95) * .43, 1.0 - max(0, abs(x + .2) - 1.7) * .95) + .13 * nz(x * 1.7, y * 1.7) + .06 * nz(x * 4.3, y * 4.3 + 7)  # the heap itself: earth and mortar, stones on stones
    grid(b, -3.4, 3.0, -3.7, 3.7, lambda x, y: max(-.2, top(x, y) - .06), 'boulder', 22, 26)
    for i in range(210):
        big = i < 34; x = q.uniform(-2.7, 2.3) if not big else q.gauss(-.2, 1.5); y = q.uniform(-3.3, 3.3) if not big else (1 if i % 2 else -1) * (.4 + abs(q.gauss(0, 1.1))); r = q.uniform(.2, .46) if big else q.uniform(.06, .17); z = top(x, y)
        if abs(x + .2) > 3.1 or z < -.12: continue
        rock(b, (x, y, z - r * .35), r, 40 + i, (1.2, 1, .75), ('granite', 'rock', 'granite', 'trimstone')[i % 4], 7 if big else 6, 5 if big else 4)
    for i in range(5): h = .85 - i * .17; [B.append(box(-.2, sg * (1.1 + i * .42), h / 2 - .1, 2.4, .24, h / 2 + .1)) for sg in (-1, 1)]
    s.put(b, 'heap', 'fixed', 'rock', B); return s
def muurikulma():
    """Round bastion where two walls meet; they join it on the left and at the back."""
    s = town('muurikulma'); n, R = 14, 3.7; b = MB(); P = lambda r, z: [(r * math.cos(rad(360 * k / n)), r * math.sin(rad(360 * k / n)), z) for k in range(n)]; b.loft([P(R + .4, LOW), P(R, 1.8), P(R - .05, H - .3), P(R + .08, H - .29), P(R + .08, H - .1), P(R, H - .09), P(R, H)], 'boulder', False, False); V = P(R, H); b.add(V, [tuple(range(n))], [[(p[0], p[1]) for p in V]], 'stone', False); s.put(b, 'body', 'fixed', 'rock', [box(0, 0, H / 2 - .3, R * .92, R * .4, H / 2 + .3), box(0, 0, H / 2 - .3, R * .4, R * .92, H / 2 + .3), box(0, 0, H / 2 - .3, R * .7, R * .7, H / 2 + .3)])
    for k in range(n):
        a = 360 * (k + .5) / n
        if 62 < a < 118 or 152 < a < 208: continue
        p, q = (R * math.cos(rad(360 * k / n)), R * math.sin(rad(360 * k / n))), (R * math.cos(rad(360 * (k + 1) / n)), R * math.sin(rad(360 * (k + 1) / n))); merlons(s, f'm{k:02d}', along((*p, 0), (*q, 0)), math.dist(p, q), H, 0, .5, .8, 1.65, .95, 9)
    return s
def muuri2(): return muuri('muuri2', 9.95)
def muuriporras():
    """Stone stairs up to the walkway; stands against the inner side of a wall, which is in front of it."""
    s = town('muuriporras'); n, run, w = 30, .3, 1.7; L = n * run; b = MB(); B = []
    for i in range(n):
        z = (i + 1) * H / n; a = -L / 2 + i * run; quad(b, [(a, 0, z - H / n), (a, w, z - H / n), (a, w, z), (a, 0, z)][::-1], 'granite', None, cell=2); quad(b, [(a, 0, z), (a + run, 0, z), (a + run, w, z), (a, w, z)], 'granite', None, cell=2); quad(b, [(a + run, w, -.6), (a, w, -.6), (a, w, z), (a + run, w, z)], 'boulder', None, cell=2.6); B.append(box(a + run / 2, w / 2, z / 2 - .3, run / 2, w / 2, z / 2 + .3))
    block(b, B, L / 2, L / 2 + 1.6, 0, w, -.6, H, top='stone'); s.put(b, 'st', 'fixed', 'rock', B); rail(s, 'r', [(L / 2, w - .06), (L / 2 + 1.55, w - .06), (L / 2 + 1.55, .02)], H); return s
MAKERS = [linnantorni, linnanportti, muuri, muuri2, muuriaukko, muurikulma, muuriporras]
if __name__ == '__main__': main('linna', MAKERS)
