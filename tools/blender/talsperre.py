"""What people built at the dam and in front of it: the teeth of the Westwall and their road gate, a small post of concrete, the inn above the lake, the house of the dam keeper, the towers over the valves, a boat that lies on dry land. Run: FF_SUMMER=1 tools/blender/build.sh talsperre.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eifel import *
from village import hull
C_ = 'moosbeton'
def frustum(b, x, y, z0, z1, a0, a1, mat=C_, seed=0, lean=(0, 0)):
    """Blunt pyramid of concrete, poured into boards; its edges are chipped."""
    q = random.Random(seed); v = []
    for z, a in ((z0, a0), (z1 - .05, a1 + .02), (z1, a1 - .04)):
        k = (z - z0) / (z1 - z0); v += [(x + sx * a + lean[0] * k + q.uniform(-.012, .012), y + sy * a + lean[1] * k + q.uniform(-.012, .012), z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f, u = [], []; off = q.random() * 2
    for r in range(2):
        for i in range(4): j = (i + 1) % 4; f.append((r * 4 + i, r * 4 + j, r * 4 + 4 + j, r * 4 + 4 + i)); u.append([(off - a0, v[r * 4][2]), (off + a0, v[r * 4][2]), (off + a1, v[r * 4 + 4][2]), (off - a1, v[r * 4 + 4][2])])
    f.append((8, 9, 10, 11)); u.append([(off, 0), (off + 2 * a1, 0), (off + 2 * a1, 2 * a1), (off, 2 * a1)]); b.add(v, f, u, mat, False)
def teeth(name, h, broken=False, seed=1):
    """Two teeth on the beam that joins them under the grass, 4.2 m."""
    s = Set(name); q = random.Random(seed); b = MB(); B = []; w = .30 + .17 * h
    b.box((0, 0, -.16), (4.2, .5, .5), C_, ch=.03, grain=0); B.append(box(0, 0, -.16, 2.1, .25, .25))
    for i, x in enumerate((-1.05, 1.05)):
        k = h * q.uniform(.95, 1.05)
        if broken and i == 0:  # shot to pieces: a stump with its irons bare, and what flew off
            k = h * .42; frustum(b, x, 0, -.3, k, w + .06, w * .86, C_, seed + i, (.05, -.04)); rock(b, (x - .1, .02, k), w * .62, seed + 4, (1.1, 1, .5), C_, 7, 5); [b.tube([(x + dx, dy, k - .1), (x + dx * 1.1, dy * 1.1, k + .16), (x + dx * q.uniform(1.5, 2.6), dy * q.uniform(1.4, 2.4), k + q.uniform(.24, .42))], .011, 'rust', 5) for dx, dy in ((-.16, -.14), (.17, -.1), (.12, .17), (-.15, .15))]
            [rock(b, (x + math.cos(a) * d, math.sin(a) * d, .06), r, seed + 9 + n, (1.2, 1, .8), C_, 6, 4) for n, (a, d, r) in enumerate(((2.4, .95, .2), (3.6, 1.15, .14), (4.4, .85, .17), (1.2, .9, .11)))]
        else: frustum(b, x, 0, -.3, k, w + .06 + .04 * h, .20 + .03 * h, C_, seed + i, (q.uniform(-.02, .02), q.uniform(-.02, .02)))
        B.append(box(x, 0, k / 2 - .1, w * .82, w * .82, k / 2 + .1)); B.append(box(x, 0, k * .75, .27, .27, k * .25)) if k > .8 else None
    s.put(b, 'z', 'fixed', 'concrete', [e for e in B if e]); return s
def hoecker_1(): return teeth('hoecker_1', .80, seed=3)
def hoecker_2(): return teeth('hoecker_2', 1.02, seed=11)
def hoecker_3(): return teeth('hoecker_3', 1.26, seed=19)
def hoecker_b(): return teeth('hoecker_b', 1.1, True, seed=27)
def ibeam(b, p, q, h=.26, w=.2, roll=0, mat='rust'):
    """Steel beam from p to q."""
    p, q = V(p), V(q); L = (q - p).length; x = (q - p).normalized(); z = V((0, 0, 1)); y = z.cross(x).normalized(); z = x.cross(y); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = (p + q) / 2; M = M @ T(rx=roll)
    for dz in (-1, 1): b.box((0, 0, dz * h / 2), (L, w, .022), mat, ch=0, grain=0, M=M)
    b.box((0, 0, 0), (L, .016, h), mat, ch=0, grain=0, M=M); return mbox(M, (0, 0, 0), (L / 2, w / 2, h / 2))
def torsperre():
    """The gate for the road: two blocks with slots, into which steel beams were laid when nobody was to pass. Two beams still lie in the slots on one side, the others are thrown down. 3.4 m wide in between, the road runs along y."""
    s = Set('torsperre'); b = MB(); B = []; g = 1.7
    for sg in (-1, 1):
        for y in (-.62, .62): b.box((sg * (g + .55), y, .55), (1.1, .82, 2.1), C_, ch=.05, grain=0); B.append(box(sg * (g + .55), y, .55, .55, .41, 1.05))
        b.box((sg * (g + .82), 0, .55), (.56, .5, 2.1), C_, ch=.02, grain=0); b.box((sg * (g + .62), 0, -.2), (1.7, 2.6, .5), C_, ch=.04, grain=0); B.append(box(sg * (g + .62), 0, -.2, .85, 1.3, .25)); B.append(box(sg * (g + .82), 0, .55, .28, .25, 1.05))
    s.put(b, 'block', 'fixed', 'concrete', B); b = MB(); B = []
    B.append(ibeam(b, (-g - .35, 0, 1.44), (-.1, -.55, .16))); B.append(ibeam(b, (-1.5, 1.7, .12), (2.2, 2.15, .13), roll=88)); B.append(ibeam(b, (-1.9, -2.3, .13), (1.5, -1.75, .14), roll=4)); B.append(ibeam(b, (.2, 2.55, .13), (3.4, 1.9, .36), roll=86))
    [b.tube([(sg * (g + .3), y, 1.6), (sg * (g + .3), y, 1.72), (sg * (g + .72), y, 1.72), (sg * (g + .72), y, 1.6)], .016, 'rust', 5) for sg in (-1, 1) for y in (-.62, .62)]; s.put(b, 'traeger', 'fixed', 'steel', B); return s
def mgstand():
    """Concrete post for one machine gun, sunk into the ground to its slit: in at the back, out over the field in front. Floor half a metre under the ground outside."""
    s = Set('mgstand'); s.sky = .8; b = MB(); B = []; X, Y, H, t = 1.55, 1.35, 2.08, .5; F = .03
    def blk(x0, x1, y0, y1, z0, z1, ch=.03): b.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), C_, ch=ch, grain=0); B.append(box((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2))
    blk(-X - t, X + t, -Y - t, -Y, -.4, 1.22); blk(-X - t, -1.15, -Y - t, -Y, 1.2, H); blk(1.15, X + t, -Y - t, -Y, 1.2, H); blk(-1.17, 1.17, -Y - t, -Y, 1.66, H)
    for sg in (-1, 1): blk(*((-X - t, -X) if sg < 0 else (X, X + t)), -Y, Y + t, -.4, H) if sg < 0 else (blk(X, X + t, -Y, -.55, -.4, H), blk(X, X + t, -.55, .15, -.4, 1.25), blk(X, X + t, -.55, .15, 1.62, H), blk(X, X + t, .15, Y + t, -.4, H))
    blk(-X, .15, Y, Y + t, -.4, H); blk(1.15, X, Y, Y + t, -.4, H); b.box((0, 0, F - .08), (2 * X + .1, 2 * Y + .1, .16), 'concrete', ch=0); B.append(box(0, 0, F - .08, X + .05, Y + .05, .08))
    R = [[(sx * (X + t + o), sy * (Y + t + o), z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for o, z in ((.18, H - .02), (.18, H + .26), (-.14, H + .50))]; v = [p for r in R for p in r]; f = [(k * 4 + i, k * 4 + (i + 1) % 4, k * 4 + 4 + (i + 1) % 4, k * 4 + 4 + i) for k in range(2) for i in range(4)] + [(3, 2, 1, 0)]; b.add(v, f, [[(v[j][0] + v[j][1], v[j][2] * 1.2) for j in g] for g in f[:-1]] + [[(v[j][0], v[j][1]) for j in f[-1]]], C_, False)
    B.append(box(0, 0, H + .22, X + t + .15, Y + t + .15, .25)); s.put(b, 'bau', 'fixed', 'concrete', B)
    e = MB(); fade = lambda x, y: min(1, max(0, min(X + t - .1 - abs(x), Y + t - .1 - abs(y))) / .5); grid(e, -X - t + .1, X + t - .1, -Y - t + .1, Y + t - .1, lambda x, y: H + .49 + (.10 + .07 * nz(x * 1.7, y * 1.7)) * fade(x, y), 'moos', 7, 6); q = random.Random(4); [e.tube([(x, y, H + .6), (x + q.uniform(-.5, .5), y + q.uniform(-.5, .5), H + .68), (x + q.uniform(-1, 1), y + q.uniform(-1, 1), H + .62)], [.02, .015, .006], 'rinde', 5) for x, y in ((-.9, -.4), (.7, .6), (.2, -1.0))]; s.put(e, 'moos', 'fixed', 'dirt', [box(0, 0, H + .5, .1, .1, .02)])
    b = MB(); b.box((-.55, -Y + .28, 1.02), (1.5, .5, .06), 'balken', ch=.005, grain=0); [b.box((x, -Y + .3, .52), (.09, .4, .96), 'balken', ch=0, grain=2) for x in (-1.2, .1)]; b.box((-1.2, .9, .28), (.7, .34, .5), 'olive', ch=.012, grain=0); s.put(b, 'bank', 'panel', 'wood', [box(-.55, -Y + .28, .52, .75, .25, .53), box(-1.2, .9, .28, .35, .17, .25)], inner=True, hp=70); return s
def schieberturm():
    """Little house over the valve of the dam, square, of quarry stone under a steep slate roof. In from the road on the crest, three windows over the lake. Floor at 0."""
    s = town('schieberturm'); H, A, th = 2.85, 1.72, .30; S, E, N, O = [T(rz=a) @ T(-A, -A + th / 2) for a in (0, 90, 180, -90)]; L = 2 * A; w = [(.62, L - .62, 1.0, 2.02)]
    k = dict(mat='rock', core='bruchstone', hp=900); mpanel(s, 's', S, 0, L, 0, H, [(L / 2 - .5, L / 2 + .5, 0, 2.08)], 'bruchstone', 'whitel', th, ends=(True, True), seed=1, **k)
    for i, (n, M) in enumerate((('e', E), ('n', N), ('w', O))): mpanel(s, n, M, th, L - th if n != 'n' else L - th, 0, H, w, 'bruchstone', 'whitel', th, ends=(True, True), seed=2 + i, **k)
    b = MB(); [b.box((sx * (A - .12), sy * (A - .12), H / 2), (.36, .36, H), 'granite', ch=.02, grain=2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; b.box((0, 0, H + .08), (L + .36, L + .36, .18), 'granite', ch=.03, grain=0); b.box((0, 0, -.05), (L - .1, L - .1, .1), 'granite', ch=0)
    for M in (E, N, O): b.box((L / 2, -th / 2 - .03, .96), (L - 1.02, .16, .1), 'granite', ch=.015, grain=0, M=M); b.box((L / 2, -.0, 1.5), (.07, .12, 1.04), 'granite', ch=0, grain=2, M=M)
    b.box((L / 2, -th / 2 - .04, 2.2), (1.4, .14, .24), 'granite', ch=.02, grain=0, M=S); s.put(b, 'stein', 'fixed', 'rock', [box(0, 0, H + .08, A + .18, A + .18, .09)] + [box(sx * (A - .12), sy * (A - .12), H / 2, .18, .18, H / 2) for sx in (-1, 1) for sy in (-1, 1)])
    b = MB(); e, z0, z1 = A + .38, H + .12, H + 2.55; lay = [(e, z0), (e * .62, z0 + 1.05), (.05, z1)]
    for (a0, h0), (a1, h1) in zip(lay, lay[1:]):
        for i in range(4): K = T(rz=90 * i); n = math.hypot(a0 - a1, h1 - h0); v0 = 0 if a0 == e else 1.4; b.add([(-a0, -a0, h0), (a0, -a0, h0), (a1, -a1, h1), (-a1, -a1, h1)], [(0, 1, 2, 3)], [[(-a0, v0), (a0, v0), (a1, v0 + n), (-a1, v0 + n)]], 'schiefer', False, K)
    b.box((0, 0, z0 + .02), (2 * e - .02, 2 * e - .02, .05), 'planks', ch=0); b.lathe([(.05, 0), (.09, .1), (.05, .2), (.02, .5), (0, .52)], 'rust', 8, M=T(0, 0, z1 - .05)); s.put(b, 'dach', 'roof', 'tin', [box(0, 0, z0 + .5, e * .8, e * .8, .5), box(0, 0, z0 + 1.6, e * .35, e * .35, .6)], hp=300)
    b = MB(); b.tube([(0, .55, 0), (0, .55, 1.05)], .09, 'iron', 10); b.lathe([(.2, 0), (.2, .06), (.1, .1), (.1, .3)], 'iron', 12, M=T(0, .55, 0)); b.tube([(math.cos(a) * .42, .55 + math.sin(a) * .42, 1.1) for a in np.linspace(0, 6.283, 21)], .028, 'rust', 6); [b.tube([(0, .55, 1.08), (math.cos(a) * .41, .55 + math.sin(a) * .41, 1.1)], .018, 'rust', 5) for a in (0, 1.57, 3.14, 4.71)]; b.tube([(0, .55, 1.0), (0, .55, 1.32)], .03, 'iron', 8); s.put(b, 'spindel', 'fixed', 'steel', [box(0, .55, .55, .22, .22, .55)]); bulb(s, -.6, -.4, 2.35, 'lamp'); s.mark('door', 0, -A - 1, 0); return s
def gasthaus():
    """The inn above the lake: ground floor of quarry stone with a long taproom, half-timbered storey over it, and a terrace with tables from which one looked at the boats. Front = the lake."""
    s = town('gasthaus'); W, D, F, U, Z, P = 13.2, 8.0, .60, 3.45, 6.05, 44; o = Shell(s, W, D, .38, 1.5); x0, x1, y0, y1 = inner(o); g = (F + .80, F + 2.15); u = (U + .82, U + 1.98); mx = 2.3
    w0 = {'s': [(-5.1, 1.25, *g, WIN), (-1.6, 1.25, *g, WIN), (.4, 1.25, *g, WIN), (4.3, 1.1, *g, WIN)], 'n': [(-4.6, 1.0, *g, WIN), (4.8, .9, *g, WIN)], 'e': [(-1.6, 1.0, *g, WIN), (1.7, 1.0, *g, WIN)], 'o': [(-1.8, 1.1, *g, WIN), (1.5, 1.1, *g, WIN)]}; d0 = {'s': [(-3.3, 1.3, 2.2)], 'n': [(-1.4, 1.1, 2.1), (2.95, 1.05, 2.08)]}
    w1 = {'s': [(p, .95, *u, WIN) for p in (-5.2, -2.6, 0, 2.6, 5.2)], 'n': [(p, .9, *u, WIN) for p in (-4.6, -1.4, 1.6, 4.8)], 'e': [(-1.8, .9, *u, WIN), (1.8, .9, *u, WIN)], 'o': [(-1.6, .9, *u, WIN), (1.6, .9, *u, WIN)]}
    o.storey(0, F, U - .1, 'bruchstone', lambda d, p: 'planks' if p < mx and d != 'e' else 'whitel', w0, d0, 31, core='bruchstone'); o.storey(1, U - .1, Z, 'gefach', lambda d, p: 'roses' if p > 0 else 'whitel', w1, {}, 32, make=fach, core='brick')
    for d in 'seno': shutters(s, f'l0{d}', o.F[d], o.th, at(o, d, w0[d]), 'ladenr', shut=(1,) if d == 'n' else ()); shutters(s, f'l1{d}', o.F[d], o.th, at(o, d, w1[d]), 'ladenr', shut=(3,) if d == 's' else (0,) if d == 'e' else ())
    for d, m in (('e', 35), ('o', 36)): slategable(s, 'g' + d, sides(W, D)['seno'.index(d)], D, Z, P, .24, [(D / 2 - .9, .8, Z + .9, Z + 1.95), (D / 2 + .9, .8, Z + .9, Z + 1.95)], m)
    door(s, 'df', o.F['s'], o.u('s', -3.3), 1.26, 2.16, o.th, 'laden', 100, -1, F, 'balken'); door(s, 'db', o.F['n'], o.u('n', -1.4), 1.06, 2.04, o.th, 'laden', 97, 1, F, 'balken'); door(s, 'dk', o.F['n'], o.u('n', 2.95), 1.0, 2.04, o.th, 'laden', 80, -1, F, 'balken')
    inwall(s, 'i0', T(mx, y0, rz=90), y1 - y0, F, U - .14, [(2.2, 1.15, 2.1), (5.4, 1.05, 2.1)], 'whitel', 'planks', .16, 37, trim='balken'); inwall(s, 'i1', T(-1.5, y0, rz=90), y1 - y0, U, Z, [(3.4, 1.1, 2.05)], 'whitel', 'whitel', .14, 38, trim='balken'); inwall(s, 'i2', T(2.6, y0, rz=90), y1 - y0, U, Z, [(4.4, 1.1, 2.05)], 'whitel', 'roses', .14, 39, trim='balken')
    simpledeck(s, 'fl', o, F, lambda x, y: 'floor' if x < mx else 'granite', 4, 2, kind='fixed', cx=(mx,)); ys = -.6; hole = (x1 - 1.075, x1 + .1, ys - 3.0, ys + .72); simpledeck(s, 'up', o, U, 'planks', 6, 3, hole=hole, ceiling='planks', hp=90, th=.14); stairs(s, 'st', T(x1 - .56, ys + .7, F, rz=180), 1.02, U - F, 14, .26, 1, 'balken'); guard(s, 'gd', [(x1 - 1.18, ys - 1.6), (x1 - 1.18, ys + .74), (x1 - .04, ys + .74)], U) # open where the stair comes up
    collar(s, 'co', W, D, Z, P, 5); roof_(s, W, D, Z, P, 5, 2); stack(s, 'ka', 2.3, 1.9, U - .1, Z + 4.6, .7, .55, 'brick', 1); stack(s, 'kb', -4.6, 1.6, Z + 1.5, Z + 4.5, .55, .5, 'brick', 1)
    # the terrace: a level of flagstones with a low wall, steps at both ends and in the middle
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'bruchstone')]; ya, yb = -D / 2 - 5.0, -D / 2 - .07; X = W / 2 + .4
    B.append(foot(b, -X, X, ya, yb, F - .06, 'bruchstone', .0, .9, .0)); quad(b, [(-X, ya, F - .055), (X, ya, F - .055), (X, yb, F - .055), (-X, yb, F - .055)], 'granite', cell=1.6)
    for a, e in ((-X, -4.4), (-2.2, 2.0), (3.8, X)): b.box(((a + e) / 2, ya + .16, F + .30), (e - a, .32, .80), 'bruchstone', ch=.02, grain=0); b.box(((a + e) / 2, ya + .16, F + .74), (e - a + .1, .42, .09), 'granite', ch=.02, grain=0); B.append(box((a + e) / 2, ya + .16, F + .36, (e - a) / 2, .17, .43))
    for sg in (-1, 1): b.box((sg * (X - .16), (ya - 3.0) / 2 - 1.6, F + .30), (.32, 2.6, .80), 'bruchstone', ch=.02, grain=1); b.box((sg * (X - .16), (ya - 3.0) / 2 - 1.6, F + .74), (.42, 2.7, .09), 'granite', ch=.02, grain=1); B.append(box(sg * (X - .16), (ya - 3.0) / 2 - 1.6, F + .36, .17, 1.3, .43))
    for x, wd in ((-3.3, 2.0), (2.9, 1.6)): B += steps(b, T(0, ya), x, wd, F - .06, 3, 'granite', run=.36)
    for sg in (-1, 1): B += steps(b, T(sg * X, 0, rz=90 * sg), (yb - .95) * sg, 1.7, F - .06, 3, 'granite', run=.36)
    B += steps(b, sides(W, D)[2], o.u('n', -1.4), 1.8, F, 3, 'granite', run=.34) + steps(b, sides(W, D)[2], o.u('n', 2.95), 1.7, F, 3, 'granite', run=.34); s.put(b, 'base', 'fixed', 'rock', B)
    [bench(s, f'tb{i}', x, y, F - .05, 1.7, r) for i, (x, y, r) in enumerate(((5.4, -6.0, 0), (5.4, -7.5, 180), (-5.6, -7.6, 180)))]; table(s, 'tt0', 5.4, -6.75, F - .05, 1.8, .75, 0, mat='greyv'); table(s, 'tt1', .1, -6.4, F - .05, 1.8, .75, 78, mat='greyv'); chair(s, 'tc0', -.9, -6.0, F - .05, 250); chair(s, 'tc1', 1.2, -7.0, F - .05, 88, 88)
    b = MB(); [b.box((x, -D / 2 - .1, F + 2.62), (.09, .2, .09), 'iron', ch=0) for x in ()]; b.box((-3.3, -D / 2 - .05, F + 2.62), (2.4, .05, .42), 'balken', ch=.01, grain=0); s.put(b, 'schild', 'window', 'wood', [box(-3.3, -D / 2 - .05, F + 2.62, 1.2, .04, .2)], ghost=True, hp=20)
    # taproom
    b = MB(); b.box((-.2, 2.35, F + .53), (3.1, .55, 1.02), 'balken', ch=.012, grain=2); b.box((-.2, 2.33, F + 1.07), (3.3, .7, .06), 'planks', ch=.012, grain=0); b.box((-.2, y1 - .16, F + 1.35), (3.0, .3, 1.7), 'balken', ch=0, grain=0); [b.box((-.2, y1 - .2, F + z), (2.8, .34, .05), 'planks', ch=0, grain=0) for z in (.9, 1.35, 1.8)]; q = random.Random(8); [b.lathe([(0, 0), (.036, 0), (.036, .16), (.014, .21), (.014, .28), (0, .28)], 'glass' if False else 'iron', 7, M=T(-1.4 + i * .21 + q.uniform(-.03, .03), y1 - .24, F + .93 + .45 * (i % 3))) for i in range(12) if q.random() < .8]
    [b.lathe([(0, 0), (.055, 0), (.06, .13), (.05, .13), (.05, .02), (0, .02)], 'enamel', 8, M=T(x, 2.3, F + 1.1)) for x in (-1.1, -.8, .7)]; s.put(b, 'theke', 'panel', 'wood', [box(-.2, 2.35, F + .55, 1.6, .33, .55), box(-.2, y1 - .16, F + 1.35, 1.5, .15, .85)], inner=True, hp=170)
    for i, (x, y, r) in enumerate(((-5.2, -2.0, 90), (-4.7, 1.9, 0), (.6, -2.3, 0))): table(s, f't{i}', x, y, F, 1.5, .85, r, on=() if i else None) if i else table(s, 't0', x, y, F, 1.5, .85, r); bench(s, f'b{i}', x + (0 if r == 0 else -.75), y + (.75 if r == 0 else 0), F, 1.4, r); chair(s, f'c{i}', x + (.3 if r == 0 else .85), y - (.8 if r == 0 else .2), F, 180 if r == 0 else 265, 88 if i == 1 else 0)
    roundstove(s, 'of', 1.75, .3, F, U - F - .1, .3, 270); dresser(s, 'dr', 4.7, y1 - .32, F, 0, 1.2); table(s, 'tk', 4.2, .6, F, 1.5, .8, 0, on=()); goods(s, 'g0', [('sack', 2.8, 3.1, F, 1), ('box', 3.3, 2.9, F, 2), ('barrel', 5.6, 2.8, F, 3), ('box', 3.0, -3.0, F, 4)])
    bed(s, 'b_0', -5.3, 2.4, U, 0); bed(s, 'b_1', -3.2, -2.6, U, 90); cupboard(s, 'cu', -1.9, 2.6, U, -90, 1.0); bed(s, 'b_2', .1, 2.6, U, 90); table(s, 't5', .6, -2.7, U, 1.0, .6, 0); chair(s, 'c5', .6, -1.9, U, 170); trunk(s, 'tr', 3.6, 3.0, U, 0); [bulb(s, x, y, z, f'l{i}') for i, (x, y, z) in enumerate(((-3.3, -.6, F + 2.2), (.4, -.6, F + 2.2), (4.2, .4, F + 2.2), (-4.4, 0, Z + 1.2), (0, 0, Z + 1.2), (4.4, 0, Z + 1.2)))]
    s.mark('door', 0, ya - 1.6, 0); return s
def waerterhaus():
    """House of the dam keeper: quarry stone from the ground to the eaves, slate over it, a bay with a wide window towards the water. Front = the lake."""
    s = town('waerterhaus'); W, D, F, U, Z, P = 10.6, 7.6, .5, 3.2, 5.6, 42; o = Shell(s, W, D, .42, 1.5); x0, x1, y0, y1 = inner(o); g = (F + .85, F + 2.05); u = (U + .8, U + 1.9); mx = -.4
    w0 = {'s': [(-3.7, 1.1, *g, WIN), (3.6, 1.1, *g, WIN), (-1.7, .9, *g, WIN)], 'n': [(3.4, 1.0, *g, WIN), (.8, .9, *g, WIN)], 'e': [(-1.5, 1.0, *g, WIN), (1.5, 1.0, *g, WIN)], 'o': [(0, 1.0, *g, WIN)]}; d0 = {'s': [(1.2, 1.2, 2.15)], 'n': [(-2.6, 1.08, 2.08)]}
    w1 = {'s': [(p, .95, *u, WIN) for p in (-3.7, -1.3, 1.2, 3.6)], 'n': [(p, .9, *u, WIN) for p in (-2.6, .4, 3.4)], 'e': [(0, 1.0, *u, WIN)], 'o': [(-1.4, .9, *u, WIN), (1.4, .9, *u, WIN)]}
    o.storey(0, F, U - .1, 'bruchstone', lambda d, p: 'palow' if p < mx else 'twigs', w0, d0, 41, core='bruchstone'); o.storey(1, U - .1, Z, 'bruchstone', 'whitel', w1, {}, 42, core='bruchstone')
    for d in 'seno': shutters(s, f'l0{d}', o.F[d], o.th, at(o, d, w0[d]), 'laden', shut=(0,) if d == 'o' else ()); shutters(s, f'l1{d}', o.F[d], o.th, at(o, d, w1[d]), 'laden', shut=(1,) if d == 'n' else ())
    for d, m in (('e', 45), ('o', 46)): slategable(s, 'g' + d, sides(W, D)['seno'.index(d)], D, Z, P, .24, [(D / 2, .9, Z + .8, Z + 1.9)], m)
    door(s, 'df', o.F['s'], o.u('s', 1.2), 1.16, 2.1, o.th, 'laden', 100, 1, F, 'balken'); door(s, 'db', o.F['n'], o.u('n', -2.6), 1.04, 2.04, o.th, 'laden', 97, -1, F, 'balken')
    inwall(s, 'i0', T(mx, y0, rz=90), y1 - y0, F, U - .14, [(2.0, 1.15, 2.1), (5.2, 1.05, 2.1)], 'twigs', 'palow', .16, 47, trim='balken'); inwall(s, 'i1', T(.2, y0, rz=90), y1 - y0, U, Z, [(4.0, 1.1, 2.05)], 'whitel', 'roses', .14, 48, trim='balken')
    simpledeck(s, 'fl', o, F, lambda x, y: 'floor' if x > mx else 'granite', 3, 2, kind='fixed', cx=(mx,)); ys = -1.9; hole = (x0 - .1, x0 + 1.12, ys, ys + 3.6); simpledeck(s, 'up', o, U, 'planks', 5, 3, hole=hole, ceiling='whitel', hp=90, th=.14); stairs(s, 'st', T(x0 + .55, ys, F), 1.0, U - F, 14, .255, 1, 'balken'); guard(s, 'gd', [(x0 + 1.16, ys + 3.6), (x0 + 1.16, ys - .04), (x0 + .04, ys - .04)], U)
    collar(s, 'co', W, D, Z, P, 4); roof_(s, W, D, Z, P); stack(s, 'ka', -.4, 1.4, U - .1, Z + 4.3, .62, .5, 'brick', 1)
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'bruchstone')] + steps(b, sides(W, D)[0], o.u('s', 1.2), 2.0, F, 2, 'granite', run=.36) + steps(b, sides(W, D)[2], o.u('n', -2.6), 1.7, F, 2, 'granite', run=.36); [b.box((sx * (W / 2 + .02), sy * (D / 2 + .02), (F + Z) / 2), (.5, .5, Z - F - .05), 'granite', ch=.03, grain=2) for sx in (-1, 1) for sy in (-1, 1)]; s.put(b, 'base', 'fixed', 'rock', B)
    # the office: a desk with the plans of the dam, gauges on the wall
    table(s, 't0', 3.2, -2.2, F, 1.7, .85, 0); chair(s, 'c0', 3.2, -1.3, F, 10); dresser(s, 'dr', x1 - .32, 1.9, F, -90, 1.2); roundstove(s, 'of', .3, .8, F, U - F - .1, .3, 90); sofa(s, 'so', 2.6, y1 - .55, F, 0, 1.7); b = MB(); [b.lathe([(0, 0), (.13, 0), (.13, .05), (.11, .06), (0, .06)], 'iron', 14, M=T(x1 - .02, y, F + 1.6, ry=-90)) for y in (-.5, -.15, .2)]; s.put(b, 'uhren', 'window', 'tin', [box(x1 - .05, -.15, F + 1.6, .04, .5, .15)], ghost=True, inner=True, hp=8)
    table(s, 't1', -2.2, -2.2, F, 1.4, .8, 0, on=()); chair(s, 'c1', -1.4, -1.4, F, 200, 88); goods(s, 'g', [('box', -1.2, 2.9, F, 1), ('sack', -3.6, 2.9, F, 2), ('tub', -.95, 2.2, F, 3)]); bed(s, 'b0', 3.9, 2.2, U, 180); trunk(s, 'tr', 2.2, -2.7, U, 180); bed(s, 'b1', -1.4, 2.4, U, 90); table(s, 't2', 4.2, -2.4, U, 1.0, .6, 90); chair(s, 'c2', 3.4, -2.3, U, 80)
    [bulb(s, x, y, z, f'l{i}') for i, (x, y, z) in enumerate(((2.6, -.4, F + 2.1), (-2.2, .2, F + 2.1), (3.18, 0, Z + 1.2), (-3.18, 0, Z + 1.2)))]; s.mark('door', 0, -D / 2 - 1.6, 0); return s
def ausflugsboot():
    """The boat that took people round the lake on Sundays, ten metres, white with a green rim, a roof on posts over its benches. Since the water left it leans on its side in the mud."""
    s = town('ausflugsboot'); s.ground = False; b = MB(); L, W_ = 10.2, 2.7; M = T(.0, .0, .08, rx=11, ry=2.5); hull(b, L, W_, 1.3, 'white', 'greyv', M); Q = lambda t: W_ / 2 * .97 * (1 - abs(t) ** 2.6) ** .75; dz = .42; ts = np.linspace(-.92, .92, 15)
    V_ = [(t * L / 2, sg * Q(t) * .96, dz + .06 * t * t) for sg in (-1, 1) for t in ts]; n = len(ts); b.add(V_, [(i, i + 1, i + n + 1, i + n) for i in range(n - 1)], [[(V_[k][0], V_[k][1]) for k in (i, i + 1, i + n + 1, i + n)] for i in range(n - 1)], 'planks', False, M)
    for sg in (-1, 1): R = np.linspace(-.985, .985, 21); b.tube([(t * L / 2, sg * (Q(t) * 1.04 + .01), 1.27 + .16 * abs(t) ** 2.5) for t in R], .05, 'greentrim' if False else 'laden', 6, M=M); b.tube([(t * L / 2, sg * (Q(t) * 1.02), .92 + .2 * abs(t) ** 2.5) for t in R], .028, 'laden', 5, M=M)
    b.box((-.1, 0, -.12), (L * .82, .12, .26), 'balken', ch=.01, grain=0, M=M); B = [mbox(M, (0, 0, .2), (3.9, 1.0, .24)), mbox(M, (0, -1.22, .85), (3.4, .07, .45)), mbox(M, (0, 1.22, .85), (3.4, .07, .45)), mbox(M, (4.2, 0, .75), (.55, .6, .55)), mbox(M, (-4.2, 0, .75), (.55, .6, .55))]
    for x in (-2.4, -1.3, -.2, .9, 2.0): b.box((x, 0, dz + .4), (.34, 1.9, .05), 'planks', ch=0, grain=1, M=M); [b.box((x, y, dz + .2), (.05, .06, .4), 'white', ch=0, grain=2, M=M) for y in (-.7, .7)]
    P = [(x, sg * 1.16) for x in (-3.0, -1.0, 1.0, 2.8) for sg in (-1, 1)]; [b.tube([(x, y, 1.2), (x, y * .94, 2.45)], .03, 'white', 6, M=M) for i, (x, y) in enumerate(P) if i != 6]; s.put(b, 'rumpf', 'fixed', 'wood', B)
    b = MB(); m = 9; X0, X1 = -3.35, 3.1; v = [(x, y, 2.5 + .16 * (1 - (y / 1.3) ** 2) + dz_) for x in (X0, X1) for dz_ in (0,) for y in np.linspace(-1.3, 1.3, m)]
    for flip, lift in ((False, .03), (True, 0)): f = [(k, k + m, k + m + 1, k + 1) for k in range(m - 1)]; b.add([(p[0], p[1], p[2] + lift) for p in v], [g if not flip else g[::-1] for g in f], [[(v[j][0], v[j][1] + v[j][2]) for j in (g if not flip else g[::-1])] for g in f], 'greyv' if flip else 'white', False, M)
    [b.tube([(X0, sg * 1.3, 2.5), (X1, sg * 1.3, 2.5)], .03, 'laden', 5, M=M) for sg in (-1, 1)]; [b.tube([(x, y, 2.5 + .16 * (1 - (y / 1.3) ** 2)) for y in np.linspace(-1.3, 1.3, m)], .03, 'laden', 5, M=M) for x in (X0, X1)]; s.put(b, 'dach', 'panel', 'wood', [mbox(M, (-.1, 0, 2.58), (3.2, 1.25, .08))], hp=120)
    b = MB(); b.tube([(-3.6, 0, dz), (-3.6, 0, 1.45)], .035, 'iron', 6, M=M); b.tube([(-3.62, math.cos(a) * .3, 1.45 + math.sin(a) * .3) for a in np.linspace(0, 6.283, 17)], .022, 'balken', 6, M=M); b.box((-2.95, 0, dz + .42), (.6, .7, .8), 'greyv', ch=.02, grain=2, M=M); [b.tube([(x, sg * 1.36 + math.cos(a) * .05, .95 + math.sin(a) * .28) if False else (x + math.cos(a) * .27, sg * 1.42, .92 + math.sin(a) * .27) for a in np.linspace(0, 6.283, 15)], .06, 'white', 6, M=M) for x, sg in ((1.6, -1), (-1.2, 1))]; s.put(b, 'motor', 'panel', 'wood', [mbox(M, (-2.95, 0, dz + .42), (.3, .35, .4))], hp=80); return s
def bootssteg():
    """Landing stage that stands dry on its long posts, eight metres out from the old shore (towards -y) and three above the mud at its end."""
    s = town('bootssteg'); s.ground = False; b = MB(); q = random.Random(12); L = 8.4; W_ = 1.7; Z = .1
    for k in range(29):
        if k in (17, 18, 24): continue
        y = -.15 - k * .29; b.box((q.uniform(-.03, .03), y, Z), (W_ + q.uniform(-.05, .08), .24, .05), 'greyv', (0, q.uniform(-1, 1), q.uniform(-1.2, 1.2)), ch=0, grain=0)
    [b.box((x, -L / 2, Z - .12), (.12, L, .18), 'balken', ch=0, grain=1) for x in (-.62, .62)]; [log(b, 'x', 0, 5.2 + (.5 if y < -4 and x < 0 else 0), (0, 0), .095, int(y * 3 + x) + 40, mat='rinde', seg=7, M=T(x, y, -5.0, 0, -90)) for y in (-.7, -3.2, -5.7, -8.2) for x in (-.8, .8)]; [strut(b, (-.8, y, -.5), (.8, y, -1.6), .1, .05, 'balken') for y in (-3.2, -5.7, -8.2)]
    s.put(b, 'steg', 'fixed', 'wood', [box(0, -L / 2, Z - .06, W_ / 2, L / 2, .09)] + [box(x, y, -2.4, .1, .1, 2.6) for y in (-.7, -3.2, -5.7, -8.2) for x in (-.8, .8)]); return s
if __name__ == '__main__': main('talsperre', [hoecker_1, hoecker_2, hoecker_3, hoecker_b, torsperre, mgstand, schieberturm, gasthaus, waerterhaus, ausflugsboot, bootssteg])
