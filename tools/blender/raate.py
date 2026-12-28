"""Things of the winter road map (Raate): the fire tower, the loggers' bunkhouse, the border post, ice from the lake, the frozen falls, the stuck column.
Run: tools/blender/build.sh raate.py <names>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from myrsky import *
from kit import stairs, floor, lamp, window, door, chimney, gable_roof, wall, gable, trims, rubble
from houses import pots, oven, table, bench, shelf
from kit44 import goods, along, strut, cupboard, trunk as chest
from houses44 import guard
from houses import bed, chair, crossrail
def ring_(x, y, r, n=9): return [(x + r * math.cos(a), y + r * math.sin(a), math.cos(a), math.sin(a)) for a in np.linspace(0, 6.283, n)]
def trunk(b, p, q, r, mat='oldlog', seed=0, seg=8, ends=('cut', 'cut')):
    """Round timber from p to q."""
    log(b, 'x', 0, math.dist(p, q), (0, 0), r, seed, *ends, mat=mat, seg=seg, M=along(p, q))
def tbox(p, q, r): M = along(p, q); L = math.dist(p, q); return mbox(M, (L / 2, 0, 0), (L / 2, r, r))
def hipsnow(s, id, X, zr, pitch, th=.24, z=0, seed=0):
    """Thick round cap of snow on a roof with four equal slopes: X = half width with the eaves, zr = its top."""
    t = math.tan(rad(pitch)); X += .05; f = lambda x, y: zr - t * (abs(x) ** 7 + abs(y) ** 7) ** (1 / 7) + th * (1.08 - .3 * (max(abs(x), abs(y)) / X) ** 9) + .035 * nz(x * 1.5 + seed, y * 1.5) - .05 * math.exp(-(x * x + y * y) / .3); b = MB(); grid(b, -X, X, -X, X, f, 'snowcap', 18, 18, skirt=zr - t * X - .05); s.put(b, id, 'window', 'wood', [box(0, 0, zr - X * t * .4, X * .5, X * .5, .1)], ghost=True, hp=60)
# ------------------------------------------------------------------ lookout towers
def tower(name, H, tiers, w0, w1, over=.45, cabin=True, seed=1):
    """Four leaning legs with braces between them. A ladder leads from floor to floor, each through a hatch on the other side. tiers: heights of the floors, the last one is the lookout."""
    s = Set(name); q = random.Random(seed); hw = lambda z: w0 + (w1 - w0) * z / H; zt = tiers[-1]; at = lambda sx, sy, z: (sx * hw(z), sy * hw(z), z)
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        b = MB(); trunk(b, at(sx, sy, -.6), at(sx, sy, zt + .05), .14, 'oldlog', seed * 9 + i, 9); drift(b, ring_(sx * w0, sy * w0, .1), .6, .3, i); rock(b, (sx * w0, sy * w0, .02), .34, i, (1.2, 1, .7)); s.put(b, f'leg{i}', 'fixed', 'log', [tbox(at(sx, sy, -.1), at(sx, sy, zt), .13)])
    z0 = 0
    for k, z in enumerate(tiers):
        lo = z0 + (.35 if k else .5); hi = z - .32; b = MB(); B = []
        for i, (u, v) in enumerate((((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))):
            out = .12; o = lambda p: (p[0] * (1 + out / hw(p[2])), p[1] * (1 + out / hw(p[2])), p[2]); trunk(b, o(at(*u, z - .2)), o(at(*v, z - .2)), .085, 'oldlog', k * 7 + i, 7); B.append(tbox(at(*u, z - .2), at(*v, z - .2), .08))
            if k == 0 and i in (0, 2): continue  # two sides of the lowest storey stay open: one walks through underneath
            for a, e, d in ((u, v, .0), (v, u, .09)):
                p, r_ = o(at(*a, lo)), o(at(*e, hi)); dx = .075 * (1 if d == 0 else -1); n = V((p[0] + r_[0], p[1] + r_[1], 0)).normalized() * dx; p, r_ = [(c[0] + n.x, c[1] + n.y, c[2]) for c in (p, r_)]; strut(b, p, r_, .06, .15, 'oldcut'); d == 0 and frost(b, 0, math.dist(p, r_), -.03, .03, .07, .035, along(p, r_), k + i)
                if k == 0: B.append(tbox(p, r_, .05))
        s.put(b, f'br{k}', 'fixed', 'log', B); z0 = z
        # floor with its hatch
        sg = -1 if k % 2 == 0 else 1; top = z == zt; W = hw(z) + (over if top else -.08); hx, hy = sg * .95 if not top else -.75 * -sg, sg * min(1.02, hw(z) - .66); hole = (hx - .48, hx + .48, hy - .56, hy + .5); b = MB(); B = []; n = max(4, round(2 * W / .19)); bw = 2 * W / n
        for j in range(n):
            y = -W + (j + .5) * bw; sp = [(-W, W)] if y < hole[2] - .02 or y > hole[3] + .02 else [(-W, hole[0]), (hole[1], W)]
            for a, e in sp: b.box(((a + e) / 2, y, z - .02), (e - a - .01, bw - .012, .045), 'oldcut' if j % 3 else 'planks', ch=0, grain=0)
        for x in (-W + .25, 0, W - .25): b.box((x, 0, z - .1), (.09, 2 * W - .1, .11), 'oldcut', grain=1) if not (hole[0] - .05 < x < hole[1] + .05) else [b.box((x, (a + e) / 2, z - .1), (.09, e - a, .11), 'oldcut', grain=1) for a, e in ((-W + .05, hole[2]), (hole[3], W - .05)) if e - a > .1]
        # snow blown in: banked up against the boards, thin towards the middle, none round the hatch
        def lie(X, Y, W=W, h_=hole, k=k, c=cabin and top): near = W - max(abs(X), abs(Y)); out = max(h_[0] - .1 - X, X - h_[1] - .1, h_[2] - .1 - Y, Y - h_[3] - .1); return min((.17 if c else .2) * (1 - near / ((.62 if c else .95) + .3 * nz(X * 1.1 + k * 3, Y * 1.2 + k))), out * .45)
        snowover(b, lambda X, Y, Z=z: Z + .003, lie, -W, W, -W, W, .11 if top else .15)
        for a0, a1, b0, b1 in ((-W, W, -W, hole[2]), (-W, W, hole[3], W), (-W, hole[0], hole[2], hole[3]), (hole[1], W, hole[2], hole[3])):
            if a1 - a0 > .05 and b1 - b0 > .05: B.append(box((a0 + a1) / 2, (b0 + b1) / 2, z - .05, (a1 - a0) / 2, (b1 - b0) / 2, .06))
        s.put(b, f'floor{k}', 'fixed', 'wood', B)
        # the ladder up to here: he climbs on the side of the hatch
        zb = tiers[k - 1] if k else 0; b = MB(); ly = hy - sg * .47; L = z - zb + .95
        for sx in (-1, 1): b.tube([(hx + sx * .245, ly, zb - .02), (hx + sx * .25, ly, zb + L * .5), (hx + sx * .245, ly, zb + L)], [.044, .04, .036], 'oldcut', 7)
        for j in range(int((L - .5) / .3) + 1): b.tube([(hx - .27, ly, zb + .28 + j * .3), (hx + .27, ly, zb + .28 + j * .3)], .021, 'oldcut', 5)
        s.put(b, f'{k}ladder', 'fixed', 'wood', [box(hx, ly, zb + L / 2, .25, .03, L / 2) if sg < 0 else [hx, zb + L / 2, -ly, .25, L / 2, .03, 0.0, 1.0, 0.0, 0.0]])  # one climbs on the side its front looks to
        # rail round the floors on the way
        if not top:
            for i, (u, v) in enumerate((((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))): b = MB(); p, r_ = at(*u, z + .87), at(*v, z + .87); strut(b, p, r_, .05, .12, 'oldcut'); frost(b, 0, math.dist(p, r_), -.025, .025, .06, .05, along(p, r_), i); p2, r2 = at(*u, z + .5), at(*v, z + .5); strut(b, p2, r2, .05, .1, 'oldcut'); s.put(b, f'rail{k}{i}', 'panel', 'wood', [mbox(along(p, r_), (math.dist(p, r_) / 2, 0, -.42), (math.dist(p, r_) / 2, .03, .5))], hp=50)
    W = hw(zt) + over; z = zt; rh = 1.02
    for i, rz in enumerate((0, 90, 180, 270)):  # boards round the lookout, breast high
        M = T(rz=rz) @ T(0, -W, z); n = 14; w = 2 * W / n
        for h in (0, 1):
            b = MB(); a, e = (-W, 0) if h == 0 else (0, W)
            for j in range(n // 2): x = a + (j + .5) * w; b.box((x, 0, rh / 2 - .06), (w - .012, .03, rh + .1 + q.uniform(-.02, .02)), 'brown' if name == 'palotorni' else 'falun', ch=0, grain=2, M=M)
            b.box(((a + e) / 2, .05, rh - .05), (e - a, .07, .09), 'oldcut', M=M); b.box(((a + e) / 2, .0, rh + .015), (e - a, .16, .035), 'oldcut', M=M); frost(b, a, e, -.07, .07, rh + .03, .07, M, i + h); s.put(b, f'par{i}{h}', 'panel', 'wood', [mbox(M, ((a + e) / 2, .01, rh / 2), ((e - a) / 2, .04, rh / 2))], hp=60)
    if cabin:
        zr = z + 2.28
        for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): b = MB(); b.box((sx * (W - .05), sy * (W - .05), z + 1.14), (.11, .11, 2.36), 'oldcut', ch=.008, grain=2); [strut(b, (sx * (W - .05), sy * (W - .05), z + 1.85), (sx * (W - .05) - dx, sy * (W - .05) - dy, z + 2.24), .06, .08, 'oldcut') for dx, dy in ((sx * .42, 0), (0, sy * .42))]; s.put(b, f'post{i}', 'wall', 'wood', [box(sx * (W - .05), sy * (W - .05), z + 1.14, .055, .055, 1.16)], hp=120)
        top_ = hip_roof(s, 2 * W, 2 * W, zr, 34, .34, 2, 1, 'shingle', 'planks', hp=60); hipsnow(s, 'cap', W + .34, top_, 34, seed=seed); b = MB(); trunk(b, (0, 0, zr + 1.1), (0, 0, zr + 2.7), .045, 'oldlog', 3, 6); b.lathe([(0, .0), (.09, .06), (.0, .3)], 'snowcap', 8, M=T(0, 0, zr + 2.66)); s.put(b, 'mast', 'panel', 'wood', [box(0, 0, zr + 1.9, .05, .05, .8)], hp=40)
        for i, (x, y) in enumerate(((0, -W - .3), (0, W + .3))): icicles(s, f'ic{i}', x, y, zr - .14, 2 * W, 9, i + 3)
    return s
def palotorni():
    """Lookout of the forest guard, high over the trees: from here they looked for smoke in the summer."""
    s = tower('palotorni', 10.8, (3.7, 7.3, 10.8), 2.55, 1.62, .42, True, 1); b = MB(); z = 10.8; b.box((0.15, .1, z + .5), (.1, .1, 1.0), 'oldcut', grain=2); b.lathe([(0, 0), (.36, 0), (.37, .02), (.36, .035), (0, .035)], 'painted', 20, M=T(.15, .1, z + 1.0)); b.box((.15, .1, z + 1.06), (.6, .03, .02), 'brass', (0, 0, 35), ch=0); s.put(b, 'dial', 'panel', 'wood', [box(.15, .1, z + .52, .2, .2, .52)], hp=30)
    b = MB(); b.box((1.55, 1.93, z + 1.35), (.34, .12, .46), 'darkwood', ch=.02); b.lathe([(.05, 0), (.05, .06), (.0, .07)], 'brass', 10, M=T(1.47, 1.86, z + 1.46, rx=90)); b.tube([(1.62, 1.84, z + 1.5), (1.62, 1.8, z + 1.3)], .02, 'dark', 6); b.box((1.55, 1.98, z + 1.25), (.1, .08, .6), 'oldcut', grain=2); s.put(b, 'phone', 'window', 'wood', [box(1.55, 1.93, z + 1.35, .17, .06, .23)], ghost=True, hp=8); return s
def vartiotorni(): return tower('vartiotorni', 5.0, (5.0,), 1.75, 1.3, .3, True, 2)
# ------------------------------------------------------------------ the loggers' bunkhouse
def bunk(s, id, x, y, z, rz=0, L=1.95, seed=0, low=False):
    """Two beds over each other, built of raw boards, straw and blankets on them. low: only the lower one, for under a window."""
    b = MB(); M = T(x, y, z, rz=rz); q = random.Random(seed)
    for sx in (-1, 1):
        for sy in (-1, 1): b.box((sx * (L / 2 - .04), sy * .4, .31 if low else .85), (.07, .07, .62 if low else 1.7), 'lumber', M=M, grain=2)
    for k, h in enumerate((.38,) if low else (.38, 1.24)):
        for sy in (-1, 1): b.box((0, sy * .43, h), (L, .03, .2), 'lumber', M=M)
        grid(b, -L / 2 + .03, L / 2 - .03, -.41, .41, lambda X, Y, h=h: h + .05 + .03 * nz(X * 5 + seed, Y * 6), 'hay', 9, 4, M=M); a = q.uniform(-.5, -.1); grid(b, a, L / 2 - .06, -.445, .43, lambda X, Y, h=h: h + .11 + .035 * nz(X * 4 + seed * 2, Y * 5) - .07 * max(0, abs(Y) - .36) * 6, 'blanket' if (k + seed) % 2 else 'tent_su', 9, 6, M=M); b.box((-L / 2 + .22, 0, h + .12), (.3, .56, .1), 'burlap', ch=.04, M=M)
    [b.box((L / 2 - .3 - .0, -.43, .55 + j * .3), (.3, .035, .05), 'lumber', M=M) for j in range(0 if low else 3)]; s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .28), (L / 2, .43, .28))] + ([] if low else [mbox(M, (0, 0, 1.24), (L / 2, .43, .1))]), inner=True, hp=34)
def kamppa():
    """Bunkhouse of a logging camp: one long room for thirty men and a kitchen, logs black with tar, a thick bed of snow on a low roof."""
    s = Set('kamppa'); W, D, F, Z, n = 15.0, 7.0, .27, .3, 12; S, E, N, O = sides(W, D); TOP = Z + n * .2 + .1; k = dict(mat='tarlog', trim='lumber', sill=True, winkw={'panes': (3, 2)}); w = lambda c: (c, 1.05, .85, 1.7)
    logwall(s, 's', S, W, Z, n, wins=[w(1.7), w(3.9), w(8.3), w(13.3)], doors=[(6.1, 1.08, 1.95), (11.2, 1.04, 1.95)], seed=1, **k); logwall(s, 'e', E, D, Z, n, wins=[w(2.4), w(5.0)], lift=.1, seed=2, **k); logwall(s, 'n', N, W, Z, n, wins=[w(2.4), w(9.6), w(11.8), w(13.9)], doors=[(6.6, 1.04, 1.95)], seed=3, **k); logwall(s, 'w', O, D, Z, n, wins=[w(1.96), w(5.04)], lift=.1, seed=4, **k)
    door(s, 'd1', S, 6.1, 1.04, 1.93, .29, 'planks', 118, -1, Z, 'lumber', .08); door(s, 'd2', S, 11.2, 1.0, 1.93, .29, 'planks', 100, 1, Z, 'lumber', .08); door(s, 'd3', N, 6.6, 1.0, 1.93, .29, 'planks', 96, 1, Z, 'lumber', .08)
    logwall(s, 'p', T(2.6, -D / 2, 0, rz=90), D, Z, n, doors=[(2.1, 1.04, 1.95)], lift=.1, seed=5, mat='log', trim='lumber', first=0, last=0, cross=0, sill=True); P = 25; loggable(s, 'ge', E, D, TOP + .02, P, seed=1, mat='tarlog'); loggable(s, 'gw', O, D, TOP + .02, P, seed=2, mat='tarlog'); gable_roof(s, W, D, TOP, P, .75, .7, 6, 2, snow=.36, eave='wood')
    for i, x in enumerate((-5.4, -2.6, .4, 4.9)): b = MB(); log(b, 'y', -D / 2 - .3, D / 2 + .3, (x, TOP + .02), .11, 911 + i); s.put(b, f'tie{i}', 'beam', 'log', [box(x, 0, TOP + .02, .1, D / 2, .1)])
    floor(s, 'fl', -W / 2, W / 2, -D / 2, D / 2, F, 2, 1); b = MB()
    for g in outline(W + .1, D + .1, .8, (('s', -2.2, -.6), ('s', 2.9, 4.5), ('n', -.1, 1.7))): drift(b, g, 1.15, .62, 5)
    for x in np.linspace(-W / 2, W / 2, 9):
        for y in (-D / 2, D / 2):
            if min(abs(x + 1.4), abs(x - 3.7)) > .95 or y > 0: abs(x - .9) > .9 or y < 0 or 1; rock(b, (x + R.uniform(-.1, .1), y, .03), .3, int(x * 7 + y), (1.2, .8, .9)) if not (y > 0 and abs(x - .9) < .95) else None
    B = [box(0, 0, -.12, W / 2 - .1, D / 2 - .1, .385)]
    for x, y in ((-1.4, -1), (3.7, -1), (.9, 1)): b.box((x, y * (D / 2 + .42), .04), (1.3, .5, .22), 'wood', ch=.02); B.append(box(x, y * (D / 2 + .42), -.15, .65, .25, .3))
    s.put(b, 'base', 'fixed', 'wood', B)
    # the big room: bunks along both walls, an iron stove, one long table
    for i, x in enumerate((-6.35, -4.25)): bunk(s, f'bu{i}', x, -2.88, F, 0, seed=i, low=True); bunk(s, f'bv{i}', x + .1, 2.88, F, 180, seed=i + 3, low=True)
    bunk(s, 'bw', -7.0, 0, F, 90, seed=8)
    b = MB(); M = T(-.6, 1.0, F); b.box((0, 0, .04), (1.2, 1.2, .08), 'brick'); b.lathe([(.3, .1), (.36, .14), (.38, .5), (.34, .9), (.2, 1.02), (.09, 1.06)], 'iron', 16, M=M); [b.tube([(math.cos(a) * .3, math.sin(a) * .3, .0), (math.cos(a) * .3, math.sin(a) * .3, .16)], .03, 'iron', 5, M=M) for a in (.8, 2.4, 3.9, 5.5)]; b.box((0, -.37, .42), (.26, .04, .24), 'iron', ch=.01, M=M); b.box((0, -.394, .4), (.18, .008, .1), 'ember', M=M); b.tube([(-.6, 1.0, F + 1.05), (-.6, 1.0, TOP + 1.9)], .085, 'iron', 10, caps=False); b.lathe([(.16, 0), (.0, .14)], 'iron', 10, M=T(-.6, 1.0, TOP + 1.98)); s.put(b, 'kamina', 'chimney', 'steel', [box(-.6, 1.0, F + .5, .38, .38, .5)], hp=300); s.mark('smoke', -.6, 1.0, TOP + 2.2); s.mark('lamp', -.6, .5, F + .5)
    table(s, 'tab', -3.6, -.55, F, 2.9, .85, 0, extra=pots, mat='lumber'); bench(s, 'b1', -3.6, -1.25, F, 2.7, mat='lumber'); bench(s, 'b2', -3.6, .2, F, 2.7, mat='lumber'); lamp(s, -3.6, -.5, F + 1.75); lamp(s, .8, -.6, F + 1.8, 'lamp2')
    # the kitchen
    oven(s, 6.35, 2.35, F, (TOP + .5, TOP + 2.35), 1.7, 1.5, 1.95, -90, back=.28, flank=.16); table(s, 'ktab', 5.4, -1.6, F, 1.9, .8, 0, extra=pots); shelf(s, 'ksh', 2.93, 1.9, F, 1.7, 1.9, 90, 4); goods(s, 'ks', [('sack', 6.9, -2.6, F, 1), ('sack', 6.4, -3.0, F, 2), ('tub', 4.2, 2.9, F, 3), ('can', 3.7, 3.0, F, 1), ('box', 6.9, -1.7, F, 5)]); lamp(s, 5.2, -.9, F + 1.8, 'lamp3')
    for i, x in enumerate((-5.6, -1.9, 1.6, 5.6)):
        for j, y in enumerate((-1.75, 1.75)): rubble(s, f'heap{i}{j}', x, y, 3.6, 3.4, .5, ('planks', 'wood'), .18, 10, i * 3 + j, 7)
    s.mark('door', -1.4, -D / 2 - 1.2, 0); return s
# ------------------------------------------------------------------ the border post
def rajatupa():
    """House of the frontier guards: red logs, white corners, a hall with stairs, guard room, kitchen, and beds under the roof with a window at each end."""
    s = Set('rajatupa'); W, D, F, n = 12.8, 7.2, .55, 13; S, E, N, O = sides(W, D); Z = F + .02; TOP = Z + n * .2 + .1; P = 41; t = math.tan(rad(P)); k = dict(mat='punalog', trim='white', sill=True, winkw={'panes': (2, 3)}); w = lambda c, a=1.05: (c, a, .85, 2.1); X = lambda x: x + W / 2
    logwall(s, 's', S, W, Z, n, wins=[w(X(-4.7)), w(X(-2.6)), w(X(2.7)), w(X(4.9))], doors=[(X(.35), 1.06, 2.03)], seed=11, **k); logwall(s, 'e', E, D, Z, n, wins=[w(1.9), w(5.2)], lift=.1, seed=12, **k); logwall(s, 'n', N, W, Z, n, wins=[w(W / 2 + 4.6), w(W / 2 - 3.3, .9)], doors=[(W / 2 - .85, 1.04, 2.0)], seed=13, **k); logwall(s, 'w', O, D, Z, n, wins=[w(2.0), w(5.2)], lift=.1, seed=14, **k)
    door(s, 'door', S, X(.35), 1.02, 2.0, .29, 'white', 112, 1, Z, 'white', .09); door(s, 'back', N, W / 2 - .85, 1.0, 1.97, .29, 'white', 95, -1, Z, 'white', .09)
    for q, x in enumerate((-1.45, 1.55)): logwall(s, 'pq'[q], T(x, -D / 2, 0, rz=90), D, Z, n, doors=[((1.5, 5.2)[q], 1.04, 1.97)], lift=.1, seed=15 + q, mat='log', trim='lumber', first=0, last=0, cross=0, sill=True)
    aw = [(D / 2, 1.1, TOP + .85, TOP + 1.95)]; gable(s, 'ge', E, D, TOP - .02, P, 'red', 'planks', .16, 4, aw, seed=5, winkw={'panes': (2, 3)}); gable(s, 'gw', O, D, TOP - .02, P, 'red', 'planks', .16, 4, aw, seed=6, winkw={'panes': (2, 3)}); [trims(s, q + 't', M, D, -.12, TOP, .05, .2, over=0) for q, M in (('ge', E), ('gw', O))]
    gable_roof(s, W, D, TOP, P, .55, .55, 6, 2, snow=.26, eave='white'); At = TOP + .06
    floor(s, 'fl', -W / 2, W / 2, -D / 2, D / 2, F + .02, 2, 1); hole = (-1.36, -.28, -1.06, 2.42); floor(s, 'at', -W / 2 + .1, W / 2 - .1, -D / 2 + .1, D / 2 - .1, At, 7, 3, th=.12, mat='planks', kind='beam', hole=hole, hp=60); stairs(s, 'stair', T(-.83, 2.72, F + .02, rz=180), .95, At - F - .02, 15, .25, 1); guard(s, 'grd', [(-.25, -.05), (-.25, 2.46), (-1.36, 2.46)], At)
    # footing, veranda on the yard side, snow
    b = MB()
    for M, L in ((S, W), (E, D), (N, W), (O, D)): quad(b, [(-.12, -.12, -.9), (L + .12, -.12, -.9), (L + .12, -.12, F + .03), (-.12, -.12, F + .03)], 'stone', M); quad(b, [(-.12, -.12, F + .02), (L + .12, -.12, F + .02), (L + .12, .14, F + .02), (-.12, .14, F + .02)], 'stone', M)
    for g in outline(W + .24, D + .24, .8, (('s', -1.9, 2.6), ('n', -.2, 1.9))): drift(b, g, 1.2, .55, 7)
    s.put(b, 'base', 'fixed', 'rock', [box(0, 0, F / 2 - .2, W / 2 + .1, D / 2 + .1, F / 2 + .2)]); px, pw, pd = .35, 3.6, 2.0; Y = -D / 2 - pd; b = MB(); m = 18
    for q in range(m): b.box((px - pw / 2 + pw * (q + .5) / m, Y + pd / 2 - .06, F - .03), (pw / m - .008, pd - .1, .05), 'planks', grain=1, ch=0)
    [b.box((px + sx * (pw / 2 - .12), y, .2), (.2, .2, .62), 'stone') for sx in (-1, 1) for y in (Y + .14, -D / 2 - .35)]; B = [box(px, Y + pd / 2 - .06, F - .2, pw / 2, pd / 2 - .02, .2)]
    for q in range(3): z = F - .17 * (q + 1); b.box((px, Y - .12 - q * .29, z - .02), (1.6, .33, .05), 'planks', ch=.006, grain=0); pillow(b, px - .78, px - .3, Y - .27 - q * .29, Y + .02 - q * .29, z, .05, seed=q); B.append(box(px, Y - .12 - q * .29, z - .16, .8, .165, .165))
    s.put(b, 'porch', 'fixed', 'wood', B)
    for q, sx in enumerate((-1, 1)):
        b = MB(); x = px + sx * (pw / 2 - .1); [b.box((x, y, F + 1.17), (.13, .13, 2.34), 'white', ch=.012) for y in (Y + .12, -D / 2 - .3)]; crossrail(b, T(x, Y + .15, 0, rz=90), pd - .4, F); s.put(b, f'post{q}', 'wall', 'wood', [box(x, Y + .12, F + 1.15, .08, .08, 1.15), box(x, Y + pd / 2 - .1, F + .45, .04, pd / 2 - .15, .42)], hp=45)
        b = MB(); x0 = px + sx * (pw / 2 - .1); x1 = px + sx * .95; b.box((x1, Y + .12, F + 1.17), (.13, .13, 2.34), 'white', ch=.012); crossrail(b, T(min(x0, x1), Y + .12, 0), abs(x0 - x1), F); s.put(b, f'rail{q}', 'wall', 'wood', [box((x0 + x1) / 2, Y + .12, F + .45, abs(x0 - x1) / 2, .04, .42), box(x1, Y + .12, F + 1.15, .07, .07, 1.15)], hp=45)
    with s.at(T(px, Y + pd / 2 + .1, rz=90), 'k'):
        gable_roof(s, pd + .2, pw, F + 2.4, 30, .25, .1, 1, 1, snow=.2, x0=-pd / 2 - .38, x1=pd / 2 - .12, edge=(1, 0), hp=50); b = MB(); tt = math.tan(rad(30)); quad(b, [(-pd / 2 - .1, pw / 2, F + 2.41), (-pd / 2 - .1, -pw / 2, F + 2.41), (-pd / 2 - .1, 0, F + 2.39 + pw / 2 * tt), (-pd / 2 - .1, 0, F + 2.4 + pw / 2 * tt)], 'white', None, [(0, 0), (pw, 0), (pw / 2, .8), (pw / 2, .8)]); b.box((-pd / 2 - .09, 0, F + 2.38), (.1, pw, .14), 'white'); s.put(b, 'front', 'panel', 'wood', [box(-pd / 2 - .1, 0, F + 2.65, .04, pw / 4, .32)], hp=30)
    b = MB(); [b.box((.85, D / 2 + .3 + q * .29, (F - .17 * (q + 1) + .05 - .3) / 2), (1.4, .33, F - .17 * (q + 1) + .35), 'stone', ch=.012) for q in range(3)]; s.put(b, 'bstep', 'fixed', 'rock', [box(.85, D / 2 + .3 + q * .29, F - .17 * (q + 1) - .13, .7, .165, .17) for q in range(3)])
    # guard room in the west
    f = F + .02; oven(s, -2.6, 2.42, f, (TOP + 1.2, TOP + 4.2), rz=0, stack=(0, -.4), back=.2); table(s, 'desk', -4.7, -2.5, f, 1.9, .9, 0, mat='darkwood'); chair(s, 'c1', -4.7, -1.65, f, 185); chair(s, 'c2', -3.1, -2.7, f, 80, mat='furniture'); shelf(s, 'bk', -6.05, .15, f, 1.2, 1.9, 90, 4, 'books'); bench(s, 'bn', -4.6, 3.05, f, 1.6); lamp(s, -4.5, -1.0, f + 1.8)
    b = MB(); sign(b, SIGN['map'], (-1.66, -.4, f + 1.45), 1.5, 1.5, T(-1.66, -.4, 0, rz=-90) @ T(1.66, .4, 0)); s.put(b, 'map', 'window', 'wood', [box(-1.64, -.4, f + 1.45, .02, .75, .75)], inner=True, ghost=True, hp=6)
    b = MB(); b.box((-6.05, 2.05, f + .55), (.3, 1.3, .06), 'lumber'); b.box((-6.12, 2.05, f + 1.15), (.14, 1.3, .08), 'lumber'); [b.box((-6.05, 2.05 + sy * .64, f + .62), (.3, .05, 1.24), 'lumber') for sy in (-1, 1)]
    for q in range(4): y = 1.6 + q * .3; b.box((-6.0, y, f + .85), (.05, .035, .5), 'furniture', (0, -6, 0)); b.tube([(-6.03, y, f + 1.0), (-6.11, y, f + 1.62)], .011, 'steel', 6)
    s.put(b, 'rack', 'panel', 'wood', [box(-6.05, 2.05, f + .6, .17, .66, .6)], inner=True, hp=26)
    # kitchen in the east, beds above
    with s.at(I4, 'k2'): oven(s, 5.35, 2.4, f, (TOP + 1.2, TOP + 3.9), 1.6, 1.4, 1.9, rz=0, stack=(0, -.35), back=.24, flank=.2)
    table(s, 'ktab', 3.6, -1.9, f, 2.0, .85, 0, extra=pots); bench(s, 'kb1', 3.6, -2.65, f, 1.9); bench(s, 'kb2', 3.6, -1.2, f, 1.9); cupboard(s, 'kcup', 1.95, .5, f, 90, .9); goods(s, 'kg', [('sack', 5.9, -2.9, f, 1), ('tub', 5.9, -.4, f, 3), ('can', 5.95, .15, f, 1), ('box', 5.8, -2.2, f, 4)]); lamp(s, 3.7, -1.5, f + 1.75, 'lamp2'); lamp(s, .55, .4, f + 1.85, 'lamp3')
    for q, (x, y, r) in enumerate(((-4.4, -1.35, 0), (-4.4, 1.35, 180), (3.2, -1.35, 0), (3.2, 1.35, 180))): bed(s, f'bd{q}', x, y, At, 90)
    [chest(s, f'tr{q}', x, y, At, r) for q, (x, y, r) in enumerate(((-2.4, -1.4, 10), (5.2, 1.5, 80)))]; lamp(s, -3.2, 0, At + 1.75, 'lamp4'); lamp(s, 3.4, 0, At + 1.75, 'lamp5')
    for q, x in enumerate((-4.6, 0, 4.4)): [rubble(s, f'heap{q}{j}', x, y, 3.8, 3.4, .55, ('red', 'white', 'planks'), F, 12, q * 3 + j, 6) for j, y in enumerate((-1.7, 1.7))]
    s.mark('door', px, Y - 1.5, 0); return s
def stripes(b, M, z0, z1, r, cols, step=.42, seg=10):
    """Painted rings on a post, each a little thicker than the wood under it shows."""
    k = 0; z = z0
    while z < z1 - .02: e = min(z1, z + step); b.tube([(0, 0, z), (0, 0, e)], r, cols[k % len(cols)], seg, caps=z == z0 or e >= z1 - .01, M=M); z = e; k += 1
def rajapylvas(name, cols, cap):
    s = Set(name); b = MB(); stripes(b, I4, -.4, 2.35, .13, cols); b.lathe([(.16, 0), (.16, .05), (.0, .2)], cap, 10, M=T(0, 0, 2.35)); b.lathe([(.18, 0), (.17, .07), (.09, .17), (0, .2)], 'snowcap', 10, M=T(0, 0, 2.4)); b.box((0, -.145, 1.62), (.34, .03, .42), 'white', ch=.008); drift(b, ring_(0, 0, .1), .55, .3, 2); s.put(b, 'p', 'panel', 'log', [box(0, 0, 1.2, .13, .13, 1.2)], hp=140); return s
def rajapylvas_fi(): return rajapylvas('rajapylvas_fi', ('rajasini', 'whitev'), 'rajasini')
def rajapylvas_su(): return rajapylvas('rajapylvas_su', ('redv', 'sagev'), 'redv')
def rajapuomi():
    """Barrier of the frontier road, standing open: 6 m of painted spruce with a box of stones as its weight."""
    s = Set('rajapuomi'); b = MB(); [b.box((x, 0, .62), (.16, .2, 1.7), 'oldcut', ch=.01, grain=2) for x in (-.14, .14)]; b.tube([(-.26, 0, 1.18), (.26, 0, 1.18)], .025, 'iron', 7); drift(b, ring_(0, 0, .2), .6, .34, 4); s.put(b, 'post', 'fixed', 'log', [box(0, 0, .7, .2, .12, .75)])
    b = MB(); A = T(0, 0, 1.18, rx=64) @ T(rx=-90); stripes(b, A, -1.3, 5.6, .075, ('whitev', 'rajasini'), .55, 8); b.box((0, 0, -1.15), (.42, .5, .5), 'planks', M=A); [rock(b, (sx * .1, .02 + .1 * sx, -1.05), .16, 3 + sx, (1, 1, 1), M=A) for sx in (-1, 1)]; s.put(b, 'arm', 'fixed', 'log', [mbox(A, (0, 0, 2.2), (.08, .08, 3.4)), mbox(A, (0, 0, -1.15), (.21, .25, .25))]); return s
def laavu():
    """Lean-to of poles and boards with snow on it, and in front of it a long fire: two logs on top of each other that burn the whole night."""
    s = Set('laavu'); b = MB(); L, H, D = 4.4, 1.75, 2.3; a = math.degrees(math.atan2(H - .1, D)); B = []
    for x in (-L / 2, 0, L / 2): trunk(b, (x, -.05, -.3), (x, 0, H + .15), .06, seed=int(x * 3), seg=7); trunk(b, (x, -.25, H + .12), (x, D + .1, .0), .05, seed=int(x * 5) + 1, seg=7)
    trunk(b, (-L / 2 - .25, 0, H + .06), (L / 2 + .25, 0, H + .06), .06, seed=8, seg=7); s.put(b, 'frame', 'panel', 'log', [box(x, 0, H / 2, .07, .07, H / 2) for x in (-L / 2, 0, L / 2)], hp=80)
    M = T(0, -.35, H + .33, rx=-a)
    for q in range(2): b = MB(); x0 = -L / 2 - .2 + q * (L / 2 + .2); [b.box((x0 + (j + .5) * .2, 1.45, -.02), (.19, 2.95, .03), 'oldcut' if j % 3 else 'lumber', grain=1, M=M) for j in range(12)]; pillow(b, x0 + .02, x0 + 2.4, .02, 2.9, 0, .24, M=M, seed=q + 3); s.put(b, f'roof{q}', 'roof', 'wood', [mbox(M, (x0 + 1.2, 1.45, 0), (1.2, 1.47, .05))], hp=60)
    b = MB(); grid(b, -L / 2 + .1, L / 2 - .1, -.1, D - .5, lambda X, Y: .07 + .05 * nz(X * 4, Y * 4), 'hay', 14, 6); [b.box((x, .9, .14), (.8, 1.7, .1), m_, (0, 0, r), ch=.04) for x, m_, r in ((-1.4, 'blanket', 4), (.0, 'tent_fi', -5), (1.35, 'blanket', 2))]; [b.box((x, 1.55, .24), (.4, .28, .16), 'burlap', (0, 0, r), ch=.05) for x, r in ((-1.4, 8), (.05, -12), (1.4, 5))]; drift(b, [(L / 2 + .2 - j * .55, D + .12, 0, 1) for j in range(9)], .8, .5, 3); s.put(b, 'bed', 'window', 'wood', [box(0, .8, .1, L / 2, .8, .08)], ghost=True)
    b = MB(); y = -1.55; trunk(b, (-1.7, y, .2), (1.7, y + .05, .2), .17, 'char', 5, 9); trunk(b, (-1.65, y + .04, .56), (1.6, y, .54), .16, 'char', 6, 9); b.box((0, y + .02, .38), (2.9, .16, .1), 'ember', ch=.02); [trunk(b, (x, y - .3, -.2), (x + .06, y - .26, .85), .045, seed=9, seg=6) for x in (-1.4, 1.45)]; [trunk(b, (x, y + .34, -.2), (x - .05, y + .3, .8), .045, seed=9, seg=6) for x in (-1.3, 1.35)]
    grid(b, -1.9, 1.9, y - .55, y + .55, lambda X, Y: .035 - .09 * max(0, (X / 1.9) ** 4, ((Y - y) / .55) ** 4), 'soot', 12, 6); s.put(b, 'fire', 'fixed', 'log', [box(0, y, .35, 1.7, .18, .36)]); s.mark('lamp', 0, y - .1, .55); s.mark('smoke', 0, y, .85); return s
def post(name, i, w=1.3, arrow=0, low=0):
    """A signpost with board number i of the hand-painted sheet (tools/gen/raatesigns.py); arrow: to which side the board sticks out."""
    s = Set(name); b = MB(); h = w / 4; x = w * .28 * arrow; z = 1.95 - low; X, Y = (i % 2) * 512, (i // 2) * 128; trunk(b, (0, 0, -.45), (.02, .01, z + h / 2 + .16), .062, 'oldlog', len(name) + i); b.box((x, -.085, z), (w + .06, .035, h + .06), 'wood', (0, (i * 37 % 7 - 3) * .7, 0), ch=.008); M = T(x, -.1045, z, 0, (i * 37 % 7 - 3) * .7, 0)
    quad(b, [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], 'raatek', M, [(X / 1024, 1 - (Y + 128) / 512), ((X + 512) / 1024, 1 - (Y + 128) / 512), ((X + 512) / 1024, 1 - Y / 512), (X / 1024, 1 - Y / 512)], 9); [b.box((x + a * w * .36, -.108, z), (.03, .012, .03), 'iron') for a in (-1, 1)]
    pillow(b, x - w / 2, x + w / 2, -.13, -.05, z + .02 + h / 2, .05); drift(b, ring_(0, 0, .1), .42, .2, 3); s.put(b, 's', 'panel', 'wood', [box(0, 0, z / 2 + .1, .06, .06, z / 2 + .2), box(x, -.09, z, w / 2, .03, h / 2)], hp=16); return s
def opasteet(): return [post('opaste_suomussalmi', 0, 1.7, -1), post('opaste_raate', 1, 1.5, 1), post('opaste_torni', 2, 1.4, 1), post('opaste_jaa', 3, 1.3, 0, .5), post('opaste_raja', 4, 1.7, 0), post('opaste_su', 5, 1.7, 0), post('opaste_miny', 6, .95, 0, .75), post('opaste_tyomaa', 7, 1.5, 0)]
RAATE = [opasteet, palotorni, vartiotorni, kamppa, rajatupa, rajapylvas_fi, rajapylvas_su, rajapuomi, laavu]
if __name__ == '__main__': main('raate', RAATE)
