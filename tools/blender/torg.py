"""The new quarters of the big storm map: the trading rows round the market, the fire brigade with its tower, houses of two storeys, stalls; the flax mill with its boiler house, chimney, drying shed and bales; a windmill, stacks of boards. Run: tools/blender/build.sh torg.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from holm import *
from eifel import collar, at
from houses44 import guard
from kaupunki import *
from kit import outline
S_ = lambda W, D, d: sides(W, D)['seno'.index(d)]
def heap(s, id, pts, seed, f0=.8, w=1.2, h=.6):
    """Snow blown up against walls. pts: lists of (x, y, nx, ny)."""
    b = MB(); [drift(b, p, w, h, seed + i, f0) for i, p in enumerate(pts)]; s.put(b, id, 'fixed', 'snow', [box(0, 0, .02, .1, .1, .02)], ghost=True)
def line(a, e, n, nx, ny): return [(a[0] + (e[0] - a[0]) * i / n, a[1] + (e[1] - a[1]) * i / n, nx, ny) for i in range(n + 1)]
def charred(s, id, B, seed=0):
    """Beams that fell in: from p to e."""
    b = MB(); q = random.Random(seed); C = []
    for p, e in B: strut(b, p, e, .18, .22, 'char'); M = along(p, e); L = math.dist(p, e); C.append(mbox(M, (0, L / 2, 0), (.09, L / 2, .11)) if False else mbox(M, (L / 2, 0, 0), (L / 2, .1, .11)))
    s.put(b, id, 'beam', 'log', C, hp=160)
# ------------------------------------------------------------------ the market
def rows(name, L, R, burnt=None, seed=1):
    """Trading rows: a long low house, an arcade along its front, shops behind it with a door to the arcade and one to the yard. L and R bays (3.4 m) left and right of the gate that leads right through. burnt = from this bay on the right the roof is gone. Front = the square."""
    s = town(name); g = 3.4; F, Z, P, D = .28, 3.95, 31, 10.0; W = (L + R) * g + 5.4; x0_ = -(L * g + 2.7); cx = x0_ + W / 2; X = lambda x: x - cx  # the gate is in the middle of the outline only when both sides are alike
    o = Ruin(s, W, D, .5, 2.4); x0, x1, y0, y1 = inner(o); ya = -D / 2 + 2.75; bays = [X(-2.7 - g * (k + .5) + .15) for k in range(L)][::-1] + [X(2.7 + g * (k + .5) - .15) for k in range(R)]; gate = X(0); out = lambda d, p: 'ochrel'; Bx = X(2.7 + g * burnt) if burnt is not None else x1 + 9
    arch = [(p, 2.3, 2.75) for p in bays] + [(gate, 3.1, 3.05)]; backs = [p for i, p in enumerate(bays) if i % 2 == (L + 1) % 2]; bw = [p for p in bays if p not in backs]
    ends = -D / 2 + 1.55
    # outer walls: the arcade in front, the back with doors and small barred windows
    o.storey(0, F, Z, 'ochrel', lambda d, p: 'whitel' if d == 's' else 'soot' if d == 'n' and p > Bx else 'palow', {'n': [(p, 1.0, F + 1.25, F + 2.3) for p in bw], 'e': [(1.6, 1.0, F + 1.25, F + 2.3)], 'o': [(1.6, 1.0, F + 1.25, F + 2.3)]}, {'s': arch, 'n': [(p, 1.15, 2.2) for p in backs] + [(gate, 3.1, 3.05)], 'e': [(ends, 1.7, 2.6)], 'o': [(ends, 1.7, 2.6)]}, seed, core='whitel')
    for i, (p, w, h) in enumerate(arch): archtop(s, f'as{i}', o.F['s'], o.u('s', p), w, F + h, w * .42, .5, 'ochrel', 'whitel', 'trimstone')
    archtop(s, 'agn', o.F['n'], o.u('n', gate), 3.1, F + 3.05, 1.3, .5, 'ochrel', 'whitel', 'trimstone'); [archtop(s, 'ae' + d, o.F[d], o.u(d, ends), 1.7, F + 2.6, .7, .5, 'ochrel', 'whitel', 'trimstone') for d in 'eo']
    for i, p in enumerate(bw): bars(s, f'bn{i}', o.F['n'], o.u('n', p), 1.0, F + 1.25, F + 2.3, .5, i + seed, bent=i % 3 == 1)
    for d in 'eo': bars(s, 'b' + d, o.F[d], o.u(d, 1.6), 1.0, F + 1.25, F + 2.3, .5, 9)
    # the wall between the arcade and the shops: a wide window and a door in turns
    runs = [(x0, gate - 1.75), (gate + 1.75, x1)]; B2 = lambda p: any(abs(p - q) < .1 for q in backs)
    for r, (a, e) in enumerate(runs):
        mine = [p for p in bays if a < p < e]; dr = [(p - a, 1.2, 2.25) for p in mine if B2(p)]; wi = [(p - a, 1.7, F + .75, F + 2.2) for p in mine if not B2(p)]; M = T(a, ya)
        inwall(s, f'if{r}', M, e - a, F, Z - .02, dr, lambda x, a=a: 'ochrel', lambda x, a=a: 'soot' if a + x > Bx else 'whitel', .3, seed + 5 + r, 1.7, 'brown', wins=wi)
        for i, (c, w, z0, z1) in enumerate(wi):  # shop windows: broken, one boarded up
            b = MB(); h = .15; [ybox(b, c + sg * (w / 2 - .04) - .04, c + sg * (w / 2 - .04) + .04, -.05, .05, z0, z1, 'brown', M) for sg in (-1, 1)]; ybox(b, c - w / 2, c + w / 2, -.05, .05, z0, z0 + .07, 'brown', M); ybox(b, c - w / 2, c + w / 2, -.05, .05, z1 - .07, z1, 'brown', M); ybox(b, c - .025, c + .025, -.04, .04, z0, z1, 'brown', M); ybox(b, c - w / 2 - .06, c + w / 2 + .06, -h - .12, h + .03, z0 - .06, z0, 'oldcut', M)
            if (i + r + seed) % 3 == 0: [b.box((c, -h - .02, z0 + .12 + k * .24), (w + .2, .03, .2), 'planks', (0, (k * 37 % 5) - 2, 0), grain=0, M=M) for k in range(6)]
            s.put(b, f'sw{r}{i}', 'window', 'wood', [mbox(M, (c, 0, (z0 + z1) / 2), (w / 2, .06, (z1 - z0) / 2))], ghost=True)
        for i, (c, w, h) in enumerate(dr): door(s, f'ds{r}{i}', M, c, 1.12, 2.18, .3, 'tealv' if i % 2 else 'brown', 96, 1 if i % 2 else -1, F, 'brown', out=1)
        k = [p for p in mine if B2(p)]
        for i in range(1, len(mine)):  # a wall between two shops
            m = (mine[i - 1] + mine[i]) / 2
            if i % 2 == (0 if r else len(mine) % 2) and 2 < m - a < e - a - 2: inwall(s, f'ip{r}{i}', T(m, ya + .15, rz=90), y1 - ya - .15, F, Z - .02, [((y1 - ya) * .62, 1.1, 2.1)] if i % 4 else [((y1 - ya) * .3, 1.1, 2.1)], 'soot' if m > Bx else 'whitel', 'soot' if m > Bx - .2 else 'whitel', .24, seed + 11 + i, 2.0, 'brown')
        inwall(s, f'ig{r}', T(gate + (-1.75 if r == 0 else 1.99), ya + .15, rz=90), y1 - ya - .15, F, Z - .02, [], 'whitel', 'whitel', .24, seed + 21 + r, 2.4)
    for i, p in enumerate(backs): door(s, f'dn{i}', o.F['n'], o.u('n', p), 1.07, 2.14, .5, 'brown', 92 if i % 2 else 104, 1 if i % 2 else -1, F, 'brown', out=1)
    # floors, ceiling, roof
    simpledeck(s, 'fl', o, F, lambda x, y: 'granite' if y < ya or abs(x - gate) < 1.8 else 'planks', max(4, round(W / 4)), 2, kind='fixed', cx=(gate - 1.8, gate + 1.8), cy=(ya,)); re = min(x1 + .1, Bx)
    deck(s, 'up', x0 - .1, re, y0 - .1, y1 + .1, Z, 'planks', max(3, round((re - x0) / 3.4)), 2, ceiling='whitel', hp=95, th=.14); tile_roof(s, W, D, Z, P, .5, .4, max(4, round((re - x0) / 3.3)), 3, 'tinblack', 'planks', 'trimstone', x1=re if burnt is not None else None)
    gable2(s, 'go', S_(W, D, 'o') @ T(0, .25), D, Z, P, 'ochrel', 'planks', .4, 4, [(D / 2, 1.0, Z + .8, Z + 1.8)], (), 'white', seed + 31, None, {}, mpanel, 'brick', 'brick')
    if burnt is None: gable2(s, 'ge', S_(W, D, 'e') @ T(0, .25), D, Z, P, 'ochrel', 'planks', .4, 4, [(D / 2, 1.0, Z + .8, Z + 1.8)], (), 'white', seed + 32, None, {}, mpanel, 'brick', 'brick')
    else: gable2(s, 'gm', S_(W, D, 'e') @ T(0, W / 2 - re - .1), D, Z, P, 'planks', 'planks', .1, 4, [], (), None, seed + 33, 60, {}, None, 'wood', 'wood')
    # the pediment over the gate
    b = MB(); M = S_(W, D, 's'); u = o.u('s', gate); t = math.tan(rad(28)); w = 2.75
    for y, fl in ((-.10, False), (.42, True)): q = [(u - w, y, Z - .05), (u + w, y, Z - .05), (u + w, y, Z + .5), (u, y, Z + .5 + w * t), (u - w, y, Z + .5)]; b.add(q, [(4, 3, 2, 1, 0) if fl else (0, 1, 2, 3, 4)], [[(p[0], p[2]) for p in (q[::-1] if fl else q)]], 'ochrel', False, M)
    for sg in (-1, 1): quad(b, [(u + sg * w, -.1, Z - .05), (u + sg * w, .42, Z - .05), (u + sg * w, .42, Z + .5), (u + sg * w, -.1, Z + .5)][::sg], 'ochrel', M, cell=1); strut(b, tuple(M @ V((u + sg * (w + .15), .16, Z + .52))), tuple(M @ V((u, .16, Z + .58 + (w + .15) * t))), .78, .13, 'trimstone'); [frost(b, u + sg * w * k - .32, u + sg * w * k + .32, -.18, .5, Z + .62 + w * (1 - k) * t, .16, M, k) for k in (.2, .45, .7, .92)]
    b.lathe([(0, 0), (.52, 0), (.52, .07), (.44, .09), (0, .09)][::-1], 'trimstone', 18, M=M @ T(u, -.09, Z + .85, rx=90)); b.lathe([(0, 0), (.40, 0), (.40, .04), (0, .04)][::-1], 'dark', 18, M=M @ T(u, -.16, Z + .85, rx=90)); s.put(b, 'giebel', 'fixed', 'brick', [mbox(M, (u, .16, Z + .55), (w, .26, .6)), mbox(M, (u, .16, Z + 1.4), (w * .5, .26, .35))])
    b = MB(); moulding(b, o, Z - .22, [(0, .10, .05), (.10, .24, .13)], 'trimstone'); [ybox(b, o.u('s', p) - .17, o.u('s', p) + .17, -.10, .02, F, F + 2.0, 'whitel', M) for p in [(a + e) / 2 for a, e in zip(bays[:-1], bays[1:]) if e - a < 4] + [X(x0_ + .55), X(x0_ + W - .55)]]; hoops(s, b, 'band', 'brick')
    if burnt is not None:  # the burnt end: broken tops, beams, snow on what fell in
        q = random.Random(seed + 3); o.top('ts', 's', Bx, W / 2, Z, lambda x: .12 + .9 * G_(x, W / 2 - .6, 1.0) + .5 * G_(x, Bx + 3.2, .8), 'ochrel', 'soot', 4, seed + 41, 200); o.top('tn', 'n', Bx, W / 2, Z, lambda x: .1 + .7 * G_(x, W / 2 - 1.2, 1.1), 'ochrel', 'soot', 4, seed + 43, 200); o.top('te', 'e', -D / 2 + .5, D / 2 - .5, Z, lambda y: .15 + 1.9 * G_(y, .3, 1.8), 'ochrel', 'soot', 4, seed + 45, 200)
        xm = (Bx + x1) / 2; charred(s, 'pal', [((Bx + .3, y1 - .6, Z - .1), (Bx + 3.4, y0 + 4.6, F + .1)), ((x1 - .4, ya + .5, Z + .1), (x1 - 3.0, y1 - 1.2, F + .1)), ((xm - 1.2, y1 - .3, Z - .4), (xm + .4, ya + 1.0, F + .2)), ((Bx + .1, ya + .2, Z + .05), (x1 - .2, ya + .3, Z + .12))], seed); b = MB()
        hb = lambda x, y: F - .02 + max(0, .55 * G_(x, x1, 1.0) + .4 * G_(y, y1, .8) * (1 - .9 * max([G_(x, p, .8) for p in backs] or [0])) + .1 * nz(x * 2, y * 2) - .06); grid(b, Bx + .1, x1, ya + .2, y1, hb, 'sora', 12, 10); snowover(b, hb, lambda x, y: .05 + .10 * nz(x * 1.1 + seed, y * 1.3) + .12 * G_(x, xm, 2.0) * G_(y, 1.6, 2.0) - .1 * max([G_(x, p, .7) * G_(y, y1, 2) for p in backs] or [0]), Bx + .1, x1, ya + .2, y1, .33); litter(b, [(q.uniform(Bx + .4, x1 - .2), q.uniform(ya + .5, y1 - .2), F + .12) for _ in range(26)], seed + 9, 0); s.put(b, 'schutt', 'fixed', 'rock', [box(x1 - .3, 1.6, F + .15, .3, 2.6, .25)])
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'granite', .07, ledge=.52)]; B += steps(b, M, W / 2, W - .8, F, 1, 'granite', run=.42); [B.extend(steps(b, S_(W, D, 'n'), o.u('n', p), w_, F, 1, 'granite', run=.42)) for p, w_ in [(p, 1.9) for p in backs] + [(gate, 3.4)]]; [B.extend(steps(b, S_(W, D, d), ends + D / 2 if d == 'e' else D / 2 - ends, 2.0, F, 1, 'granite', run=.42)) for d in 'eo']; s.put(b, 'base', 'fixed', 'rock', B)
    # inside the shops
    q = random.Random(seed + 77); n = 0
    for i, p in enumerate(bays):
        if p > Bx - 1: continue
        if B2(p): counter(s, f'th{i}', T(p + (1.0 if i % 2 else -1.0) - 1.0, 1.35, F, rz=0), 1.5, 1.0, .55, 'darkwood', 'planks'); bulb(s, p, .6, F + 2.6, f'la{i}')
        else:
            shelves(s, f're{i}', T(p + .3, y1 - .19, F), 2.0, 1.2, .34, 3, 'purkit'); goods(s, f'go{i}', [(q.choice(['sack', 'box', 'barrel', 'crate']), p + dx, y, F, n * 3 + k) for k, (dx, y) in enumerate(((-.9, ya + 1.0), (.1, ya + .9), (.9, ya + 1.1)))])
        n += 1
    [bulb(s, p, (y0 + ya) / 2, F + 2.7, f'lb{i}') for i, p in enumerate(bays) if i % 3 == 1 and p < Bx - 1]
    crates(s, 'cra', [(gate + 1.2, 1.4, F, 6, 0, .9), (gate + 1.15, 1.45, F + .48, -9, 1, .75)]); O = [(-W / 2, W / 2, D / 2, 1)]
    segs = []; bk = sorted([p for p in backs] + [gate]); last = -W / 2
    for p in bk + [W / 2 + 1.6]:
        if p - 1.7 - last > 1.6: segs.append(line((last + (0 if last == -W / 2 else 1.7), D / 2 + .05), (min(W / 2, p - 1.7), D / 2 + .05), max(3, round((p - 1.7 - last) / .8)), 0, 1))
        last = p
    heap(s, 'kinos', segs, seed + 3); s.mark('door', 0, -D / 2 - 1.5, 0); return s
def ryady(): return rows('ryady', 4, 4, 2, 3)
def ryady_b(): return rows('ryady_b', 3, 2, None, 8)
def kalancha():
    """The fire brigade: a hall with two gates for the carts, and the tower beside it from which a man looked out for smoke. One climbs four flights to the platform under its roof. Front = the gates."""
    s = town('kalancha'); s.sky = .8; W, D, F, Z, P = 9.4, 9.0, .2, 4.3, 30; o = Shell(s, W, D, .45, 2.0); x0, x1, y0, y1 = inner(o); br = 'palob'
    gates = [(-2.35, 2.9, 3.1), (1.75, 2.9, 3.1)]; o.storey(0, F, Z, br, 'whitel', {'n': [(-2.6, 1.0, F + 1.1, F + 2.5), (0, 1.0, F + 1.1, F + 2.5)], 'o': [(-1.6, 1.0, F + 1.1, F + 2.5), (2.4, 1.0, F + 1.1, F + 2.5)]}, {'s': gates, 'e': [(2.1, 1.25, 2.2)], 'n': [(2.9, 1.2, 2.2)]}, 61)
    for i, (p, w, h) in enumerate(gates):
        archtop(s, f'ag{i}', o.F['s'], o.u('s', p), w, F + h, .7, .45, br, 'whitel', 'trimstone'); M = o.F['s']; u = o.u('s', p)
        for sg in (-1, 1):  # the wings of the gates stand open
            L = M @ T(u + sg * (w / 2 + .02), -.24, F) @ T(rz=sg * (12 if (i, sg) != (1, 1) else 58)) @ T(sg * w / 4, 0, 1.45); b = MB(); b.box((0, 0, 0), (w / 2 - .04, .06, 2.8), 'redv', grain=2, M=L); [b.box((0, -.04, z), (w / 2 - .06, .03, .16), 'white', M=L) for z in (-1.1, 0, 1.1)]; s.put(b, f'tor{i}{sg}', 'panel', 'wood', [mbox(L, (0, 0, 0), (w / 4 - .03, .05, 1.4))], hp=70)
    for i, (d, p) in enumerate((('n', -2.6), ('n', 0), ('o', -1.6), ('o', 2.4))): cwin(s, f'w{i}', o.F[d], o.u(d, p), 1.0, F + 1.1, F + 2.5, .45, br, 'white', 'T', 'none', 'trimstone')
    door(s, 'dn', o.F['n'], o.u('n', 2.9), 1.12, 2.14, .45, 'brown', 98, 1, F, 'brown', out=1)
    simpledeck(s, 'fl', o, F, 'concrete', 3, 3, kind='fixed'); simpledeck(s, 'up', o, Z, 'planks', 4, 3, ceiling='planks', hp=95, th=.16); tile_roof(s, W, D, Z, P, .45, .12, 4, 2, 'tinred', 'planks', 'trimstone')
    for d, k in (('e', 0), ('o', 1)): gable2(s, 'g' + d, S_(W, D, d) @ T(0, .2), D, Z, P, br, 'planks', .38, 4, [(D / 2, .9, Z + .7, Z + 1.7)], (), 'white', 63 + k, 220, {}, mpanel, 'brick', 'brick', drop=.02)
    # the tower: four metres square, leaning on the east side of the hall
    a = 4.5; tx, ty = W / 2 + a / 2 - .02, 2.1; C = T(tx, ty); H = 11.3; th = .42; lv = [F, F + 3.7, F + 7.4, H]; i0 = a / 2 - th
    for k in range(3):
        z0, z1 = lv[k], lv[k + 1]
        for d, M in zip('seno', sides(a, a)):
            M = C @ M @ T(0, th / 2); N = M if d in 'sn' else M @ T(th, 0); L = a if d in 'sn' else a - 2 * th; c = L / 2; wi = [] if d == 'o' and k == 0 else [(c, .75, z0 + 1.5, z0 + 2.7)]; dr = [(c, 1.25, 2.2)] if (d == 'o' and k == 0) or (d == 's' and k == 0) else []
            if dr: wi = []
            wall(s, f't{d}{k}', N, L, z0, z1, wi, dr, br, 'whitel', th=th, step=2.4, zs=[z0, z1], corner=(0, 0), trim=None, frames=False, make=mpanel, mat='brick', core='brick', seed=70 + k * 4 + 'seno'.index(d), hp=330)
            for w in wi: bars(s, f'tb{d}{k}', N, *w[:4], th, k * 5 + 1)
        dogleg(s, f'st{k}', C @ T(0, -i0, z0), 1.12, z1 - z0, 22, .235, .98, .1, 'concrete', 1 if k % 2 == 0 else 1, 'whitel')
        if k < 2: deck(s, f'te{k}', tx - i0 - .1, tx + i0 + .1, ty - i0 - .1, ty - i0 + .02, z1, 'concrete', 1, 1, ceiling='whitel', hp=300, th=.14)
    b = MB()
    for z, r, h in ((lv[1] - .1, .1, .2), (lv[2] - .1, .1, .2), (H - .35, .16, .22), (H - .13, .26, .2)): [ybox(b, tx - a / 2 - r, tx + a / 2 + r, ty + sg * (a / 2 + r / 2) - r / 2, ty + sg * (a / 2 + r / 2) + r / 2, z, z + h, 'trimstone') for sg in (-1, 1)]; [ybox(b, tx + sg * (a / 2 + r / 2) - r / 2, tx + sg * (a / 2 + r / 2) + r / 2, ty - a / 2, ty + a / 2, z, z + h, 'trimstone') for sg in (-1, 1)]
    s.put(b, 'tband', 'fixed', 'brick', [box(tx, ty, H - .15, a / 2 + .2, a / 2 + .2, .02)], ghost=True); g = i0 + .1; hy = -i0 + .98
    # platform: open well where the stair comes up, boards round it, a railing one can shoot over, a roof on posts
    b = MB(); e = a / 2 + .2; hole = (tx - 1.25, tx + 1.25, ty - i0 - .02, ty - i0 + 2.62)
    for (xa, xb, yb, yc) in ((tx - e, hole[0], ty - e, ty + e), (hole[1], tx + e, ty - e, ty + e), (hole[0], hole[1], ty - e, hole[2]), (hole[0], hole[1], hole[3], ty + e)): ybox(b, xa, xb, yb, yc, H - .06, H + .06, 'planks', None, grain=1)
    s.put(b, 'plat', 'fixed', 'wood', [box((xa + xb) / 2, (yb + yc) / 2, H, (xb - xa) / 2, (yc - yb) / 2, .07) for xa, xb, yb, yc in ((tx - e, hole[0], ty - e, ty + e), (hole[1], tx + e, ty - e, ty + e), (hole[0], hole[1], ty - e, hole[2]), (hole[0], hole[1], hole[3], ty + e))])
    for k, M in enumerate(sides(2 * e, 2 * e)):
        M = C @ M; b = MB(); ybox(b, 0, 2 * e, .02, .10, H + .06, H + .92, 'tealv', M); ybox(b, -.05, 2 * e + .05, -.04, .16, H + .92, H + .99, 'white', M); [ybox(b, i * e / 3 - .02, i * e / 3 + .02, -.01, .03, H + .06, H + .92, 'white', M) for i in range(7)]; frost(b, .1, 2 * e - .1, -.02, .14, H + .99, .07, M, k); s.put(b, f'brus{k}', 'panel', 'wood', [mbox(M, (e, .06, H + .5), (e, .05, .47))], hp=90)
    b = MB(); zt = H + 2.75; [b.box((tx + sx * (e - .1), ty + sy * (e - .1), (H + zt) / 2), (.15, .15, zt - H), 'white', grain=2) for sx in (-1, 1) for sy in (-1, 1)]; [ybox(b, tx - e, tx + e, ty + sy * (e - .1) - .07, ty + sy * (e - .1) + .07, zt - .02, zt + .16, 'white') for sy in (-1, 1)]; [ybox(b, tx + sx * (e - .1) - .07, tx + sx * (e - .1) + .07, ty - e, ty + e, zt - .02, zt + .16, 'white') for sx in (-1, 1)]; s.put(b, 'pfost', 'beam', 'wood', [box(tx + sx * (e - .1), ty + sy * (e - .1), (H + zt) / 2, .09, .09, (zt - H) / 2) for sx in (-1, 1) for sy in (-1, 1)], hp=260)
    b = MB(); r = e + .35; ap = (tx, ty, zt + 2.3); q = [(tx - r, ty - r, zt + .1), (tx + r, ty - r, zt + .1), (tx + r, ty + r, zt + .1), (tx - r, ty + r, zt + .1)]
    for i in range(4): p, w_ = q[i], q[(i + 1) % 4]; b.add([p, w_, ap], [(0, 1, 2)], [[(0, 0), (2 * r, 0), (r, 3.2)]], 'tinred', False); b.add([p, w_, ap], [(2, 1, 0)], [[(r, 3.2), (2 * r, 0), (0, 0)]], 'planks', False)
    for i in range(4):  # snow on it, thin at the top
        p, w_ = V(q[i]), V(q[(i + 1) % 4]); A = V(ap); n = (w_ - p).cross(A - p).normalized() * .12; m = [p.lerp(A, .02) + n, w_.lerp(A, .02) + n, w_.lerp(A, .72) + n * .6, p.lerp(A, .72) + n * .6]; b.add([tuple(v) for v in m] + [tuple(p.lerp(A, .02)), tuple(w_.lerp(A, .02))], [(0, 1, 2, 3), (4, 5, 1, 0)], [[(0, 0), (3, 0), (2, 3), (1, 3)], [(0, 0), (3, 0), (3, .2), (0, .2)]], 'snowcap', False)
    b.tube([ap, (tx, ty, ap[2] + 2.6)], .04, 'iron', 6); b.sphere((tx, ty, ap[2] + 1.9), .24, 'dark', 10, 8); b.sphere((tx, ty, ap[2] + 1.25), .24, 'dark', 10, 8); s.put(b, 'dach', 'roof', 'steel', [box(tx, ty, zt + .4, r * .9, r * .9, .3), box(tx, ty, zt + 1.3, r * .45, r * .45, .7)], hp=260)
    # the hall: a cart with a pump, ladders on the wall, buckets
    b = MB(); cx, cy = -2.35, .7; M = T(cx, cy, F); ybox(b, -.75, .75, -1.7, 1.5, .62, .74, 'redv', M); b.lathe([(0, 0), (.5, 0), (.52, .1), (.52, .74), (.46, .8), (0, .8)], 'redv', 16, M=M @ T(0, .7, .74)); [b.lathe([(.5 - .03, 0), (.5 + .03, 0)], 'iron', 16, M=M @ T(0, .7, z)) for z in (.95, 1.35)]; b.box((0, -.35, 1.15), (.5, .7, .8), 'brass', ch=.05, M=M); b.tube([(-1.0, -.35, 1.75), (1.0, -.35, 1.9)], .03, 'iron', 6, M=M); b.tube([(0, -.35, 1.5), (0, -.35, 1.85)], .04, 'iron', 6, M=M)
    for wx in (-.86, .86):
        for wy, r in ((-1.15, .44), (1.0, .52)): W_ = M @ T(wx, wy, r, ry=90); b.lathe([(r - .07, -.04), (r, -.04), (r, .04), (r - .07, .04), (r - .07, -.04)], 'iron', 18, M=W_); b.lathe([(0, -.08), (.08, -.08), (.08, .08), (0, .08)], 'wood', 8, M=W_); [b.tube([(0, 0, 0), (math.cos(k * .785) * (r - .05), math.sin(k * .785) * (r - .05), 0)], .02, 'wood', 5, caps=False, M=W_) for k in range(8)]
    b.box((0, -2.4, .55), (.09, 1.6, .09), 'wood', (12, 0, 0), M=M); s.put(b, 'spritze', 'panel', 'steel', [mbox(M, (0, 0, .75), (.95, 1.6, .7))], inner=True, hp=200); crates(s, 'cr', [(3.6, -.6, F, 4, 0, .9), (3.55, -.55, F + .48, -8, 1, .75), (-.35, 3.6, F, 88, 0, .85)]); b = MB()
    for y in (-.6, -.2): [b.tube([(x0 + .1, -3.0, F + 1.7 + y), (x0 + .1, 1.6, F + 1.7 + y)], .03, 'wood', 5)]
    [b.tube([(x0 + .1, -2.8 + i * .34, F + 1.1), (x0 + .1, -2.8 + i * .34, F + 1.5)], .018, 'wood', 5) for i in range(13)]; s.put(b, 'leiter', 'window', 'wood', [box(x0 + .1, -.7, F + 1.3, .05, 2.3, .25)], inner=True, ghost=True, hp=20); [bulb(s, x, -.4, F + 2.9, f'l{i}') for i, x in enumerate((-2.35, 1.75))]
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'granite', .06, ledge=.46), foot(b, tx - a / 2, tx + a / 2, ty - a / 2, ty + a / 2, F, 'granite', .06, ledge=.44)]; ybox(b, tx - i0, tx + i0, ty - i0, ty + i0, F - .1, F, 'concrete'); B.append(box(tx, ty, F - .06, i0, i0, .06)); B += steps(b, S_(W, D, 'n'), o.u('n', 2.9), 1.8, F, 1, 'granite', run=.4) + steps(b, C @ sides(a, a)[0], a / 2, 1.9, F, 1, 'granite', run=.4) + steps(b, S_(W, D, 's'), W / 2, W - .6, F, 1, 'granite', run=.6); s.put(b, 'base', 'fixed', 'rock', B)
    heap(s, 'kinos', [line((-W / 2, -3.8), (-W / 2, 4.4), 10, -1, 0), line((-W / 2, D / 2), (1.8, D / 2), 8, 0, 1), line((tx + a / 2, ty - 1.9), (tx + a / 2, ty + 2.2), 6, 1, 0), line((tx - 1.8, ty + a / 2), (tx + 2.2, ty + a / 2), 5, 0, 1)], 5); s.mark('door', 0, -D / 2 - 1.5, 0); return s
def dom(name, col, trim, seed, flip=1):
    """Merchant's house: a shop of whitewashed brick below, a storey of painted boards above, a tin roof with four slopes. Front = the street."""
    s = town(name); W, D, F, U, Z, P = 11.2, 8.8, .42, 3.35, 6.1, 30; f = flip; o = Shell(s, W, D, .42, 1.6); x0, x1, y0, y1 = inner(o); g = (F + .75, F + 2.15); u = (U + .8, U + 2.05); mx = 1.2 * f
    fx = lambda L: [(p * f, *r) for p, *r in L]; w0 = {'s': fx([(-4.0, 1.5, *g), (-.1, 1.3, *g), (4.2, 1.3, *g)]), 'n': fx([(4.1, 1.0, *g), (-.6, 1.0, *g)]), 'e': [(-1.6, 1.0, *g), (1.8, 1.0, *g)], 'o': [(-.2, 1.0, *g)]}; d0 = {'s': fx([(-2.1, 1.2, 2.25), (2.6, 1.15, 2.2)]), 'n': fx([(2.2, 1.12, 2.15)]), }
    w1 = {'s': fx([(p, .95, *u) for p in (-4.2, -2.1, 0, 2.1, 4.2)]), 'n': fx([(p, .95, *u) for p in (-3.6, -.6, 2.6)]), 'e': [(-2.2, .95, *u), (1.8, .95, *u)], 'o': [(-1.8, .95, *u), (1.8, .95, *u)]}
    o.storey(0, F, U - .1, 'whitel', lambda d, p: 'palow' if p * f < mx * f else 'roses', w0, d0, seed); o.storey(1, U - .1, Z, col, lambda d, p: 'roses' if p * f < .4 else 'palow', w1, {}, seed + 1, make=panel, mat='log', core='wood', hp=110)
    for d in w0: [cwin(s, f'w0{d}{i}', o.F[d], o.u(d, w[0]), w[1], *g, .42, 'whitel', 'white', 'T', 'none', 'trimstone', board=(i + 'seno'.index(d) + seed) % 5 == 0) for i, w in enumerate(w0[d])]
    for d in w1:
        for i, w in enumerate(w1[d]): window(s, f'w1{d}{i}', o.F[d], o.u(d, w[0]), .95, *u, .42, trim, (2, 3), .13); b = MB(); M = o.F[d]; uu = o.u(d, w[0]); b.add([(uu - .66, -.27, u[1] + .16), (uu + .66, -.27, u[1] + .16), (uu, -.27, u[1] + .46), (uu - .66, -.21, u[1] + .16), (uu + .66, -.21, u[1] + .16), (uu, -.21, u[1] + .46)], [(0, 1, 2), (0, 2, 5, 3), (2, 1, 4, 5), (1, 0, 3, 4)], [[(0, 0), (1.3, 0), (.65, .3)]] + [[(0, 0), (.7, 0), (.7, .06), (0, .06)]] * 3, trim, False, M); b.f and s.put(b, f'k{d}{i}', 'window', 'wood', [mbox(M, (uu, -.24, u[1] + .28), (.6, .03, .14))], ghost=True, hp=20)
    door(s, 'df', o.F['s'], o.u('s', -2.1 * f), 1.14, 2.18, .42, 'tealv', 100, -f, F, 'brown', out=1); door(s, 'dg', o.F['s'], o.u('s', 2.6 * f), 1.08, 2.12, .42, 'brown', 98, f, F, 'brown', out=1); door(s, 'db', o.F['n'], o.u('n', 2.2 * f), 1.06, 2.08, .42, 'brown', 96, f, F, 'brown', out=1)
    inwall(s, 'i0', T(mx, y0, rz=90), y1 - y0, F, U - .14, [((y1 - y0) * .42, 1.2, 2.15)], 'palow' if f < 0 else 'roses', 'roses' if f < 0 else 'palow', .18, seed + 7, 2.0, 'brown'); inwall(s, 'i1', T(.4 * f, y0, rz=90), y1 - y0, U, Z - .02, [((y1 - y0) * .36, 1.1, 2.05)], 'palow', 'roses', .16, seed + 8, 2.0, 'white')
    simpledeck(s, 'fl', o, F, 'planks', 4, 2, kind='fixed'); sx = (x1 - .6) if f > 0 else (x0 + .6); ys = -1.2; ho = (sx - .62, sx + .62, ys, ys + 3.42); simpledeck(s, 'up', o, U, 'floor', 5, 3, hole=ho, ceiling='planks', hp=95, th=.14); stairs(s, 'st', T(sx, ys, F), 1.02, U - F, 14, .245, -f, 'floor'); guard(s, 'gd', [(sx - .66 * f, ys + 3.4), (sx - .66 * f, ys - .04), (sx + .6 * f, ys - .04)], U)
    simpledeck(s, 'ce', o, Z, 'planks', 4, 2, ceiling='whitel', hp=60, th=.1); hip_roof(s, W, D, Z, P, .55, 4, 2, 'tinred' if seed % 2 else 'tingreen', 'planks', trim)
    b = MB(); moulding(b, o, U - .28, [(0, .1, .04), (.1, .2, .1)], 'trimstone'); [ybox(b, o.u(d, p) - .13, o.u(d, p) + .13, -.03, .02, U - .02, Z - .02, trim, S_(W, D, d)) for d, q in (('s', W / 2), ('n', W / 2)) for p in (-q + .13, q - .13)]; hoops(s, b, 'band', 'brick')
    stack(s, 'ka', -.4 * f, .8, Z + .4, Z + 3.0, .7, .55, 'brick', 1); tilestove(s, 'of', 1.7 * f, y1 - .55, F, U - F - .2, 0) if False else roundstove(s, 'of', 1.75 * f, y1 - .7, F, U - F - .12, .34, 200); roundstove(s, 'ofu', -.2 * f, y1 - .7, U, Z - U - .08, .32, 180)
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'fieldstone', .07, ledge=.44)]; [B.extend(steps(b, S_(W, D, d), o.u(d, p * f), 1.9, F, 2, 'granite', run=.34)) for d, p in (('s', -2.1), ('s', 2.6), ('n', 2.2))]; s.put(b, 'base', 'fixed', 'rock', B)
    counter(s, 'th', T(-3.9 * f, 1.5, F), 2.0, 1.0, .55, 'darkwood', 'planks'); shelves(s, 're', T(-2.4 * f, y1 - .19, F), 2.2, 2.1, .34, 5, 'purkit'); goods(s, 'g', [('barrel', -.4 * f, 3.3, F, seed), ('sack', .3 * f, 3.4, F, seed + 1), ('box', -4.4 * f, -3.2, F, seed + 2)])
    table(s, 't0', 3.0 * f, -2.4, F, 1.3, .8, 0); chair(s, 'c0', 2.9 * f, -1.6, F, 185, 0); bed(s, 'b0', -4.2 * f, 2.3, U, 0); trunk(s, 'tr', -4.75 * f, -.6, U, 90 * f); table(s, 't1', -2.0 * f, -2.6, U, 1.4, .8, 0); chair(s, 'c1', -2.2 * f, -1.8, U, 170, 88 if seed % 2 else 0); cupboard(s, 'cu', 1.3 * f, y1 - .27, U, 0, 1.0); bed(s, 'b1', 2.2 * f, -2.7, U, 90)
    [bulb(s, x * f, y, z, f'l{i}') for i, (x, y, z) in enumerate(((-2.1, -1.2, F + 2.1), (3.2, -.6, F + 2.1), (-2.4, 0, U + 2.0), (2.6, -.6, U + 2.0)))]
    heap(s, 'kinos', [line((-W / 2, -D / 2 + .2), (-W / 2, D / 2 - .2), 9, -1, 0), line((W / 2, -D / 2 + .2), (W / 2, D / 2 - .2), 9, 1, 0), line((-W / 2, D / 2), ((2.2 * f - 1.3) if f > 0 else W / 2 - 9.2, D / 2), 7, 0, 1)], seed); s.mark('door', 0, -D / 2 - 1.5, 0); return s
def dom_a(): return dom('dom_a', 'tealv', 'white', 11)
def dom_b(): return dom('dom_b', 'ochre' if False else 'palev', 'white', 24, -1)
def laryok():
    """A booth on the market, its shutter up, 2.8 by 2.1 m; one can step in from behind."""
    s = town('laryok'); W, D, Z = 2.8, 2.1, 2.3; b = MB(); B = []; q = random.Random(5)
    for M, L, lo in ((S_(W, D, 's'), W, 1.02), (S_(W, D, 'e'), D, Z), (S_(W, D, 'o'), D, Z)):
        n = round(L / .17); [b.box((L * (i + .5) / n, .03, lo / 2), (L / n - .008, .035, lo), 'sagev' if M is not None and lo < 2 else 'palev', grain=2, M=M) for i in range(n)]; B.append(mbox(M, (L / 2, .03, lo / 2), (L / 2, .04, lo / 2)))
    N = S_(W, D, 'n'); [b.box((.45 + i * .17 if i < 1 else .1 + i * .17, .03, Z / 2), (.16, .035, Z), 'palev', grain=2, M=N) for i in range(9)]; B.append(mbox(N, (.75, .03, Z / 2), (.75, .04, Z / 2))); [b.box((sx * (W / 2 - .05), sy * (D / 2 - .05), Z / 2), (.1, .1, Z), 'white', grain=2) for sx in (-1, 1) for sy in (-1, 1)]; ybox(b, -W / 2 - .05, W / 2 + .05, -D / 2 - .22, -D / 2 + .25, 1.02, 1.07, 'planks'); B.append(box(0, -D / 2, 1.03, W / 2, .24, .04)); ybox(b, -W / 2, W / 2, -D / 2, -D / 2 + .1, Z - .14, Z, 'white')
    s.put(b, 'bude', 'panel', 'wood', B, hp=110); b = MB(); L = T(0, -D / 2, Z - .1) @ T(rx=-28); [b.box((-W / 2 + .1 + (i + .5) * .185, -.62, 0), (.175, 1.2, .03), 'sagev', grain=1, M=L) for i in range(14)]; [b.tube([(sx * 1.2, -D / 2, 1.5), (sx * 1.2, -D / 2 - 1.0, Z + .32)], .016, 'iron', 5) for sx in (-1, 1)]; s.put(b, 'klappe', 'panel', 'wood', [mbox(L, (0, -.62, 0), (W / 2, .6, .04))], hp=30)
    b = MB(); R = lambda x, y: Z + .42 - .28 * (y + D / 2) / D * 1.0; ov = .25; v = [(-W / 2 - ov, -D / 2 - ov), (W / 2 + ov, -D / 2 - ov), (W / 2 + ov, D / 2 + ov), (-W / 2 - ov, D / 2 + ov)]; quad(b, [(x, y, R(x, y) + .04) for x, y in v], 'planks', cell=1); quad(b, [(x, y, R(x, y)) for x, y in v[::-1]], 'planks', cell=1); [quad(b, [(*v[i], R(*v[i])), (*v[(i + 1) % 4], R(*v[(i + 1) % 4])), (*v[(i + 1) % 4], R(*v[(i + 1) % 4]) + .04), (*v[i], R(*v[i]) + .04)], 'planks') for i in range(4)]
    snowover(b, lambda x, y: R(x, y) + .04, lambda x, y: .20 + .05 * nz(x * 2, y * 2), -W / 2 - ov, W / 2 + ov, -D / 2 - ov, D / 2 + ov, .4); s.put(b, 'dach', 'panel', 'wood', [box(0, 0, Z + .3, W / 2 + ov, D / 2 + ov, .1)], hp=80); goods(s, 'g', [('box', -.9, .5, 0, 3), ('sack', .2, .6, 0, 4)])
    b = MB(); drift(b, line((-W / 2, -D / 2), (-W / 2, D / 2), 4, -1, 0), .8, .5, 3); drift(b, line((W / 2, -D / 2), (W / 2, D / 2), 4, 1, 0), .8, .4, 6); s.put(b, 'kinos', 'fixed', 'snow', [box(0, 0, .02, .1, .1, .02)], ghost=True); return s
def counter_row(name, seed, broken=False):
    """Long table of the market under a narrow roof on posts, 5.6 m. broken: one half of the roof has come down over the table."""
    s = town(name); q = random.Random(seed); L = 5.6; b = MB(); B = [box(0, 0, .46, L / 2, .5, .46)]; ybox(b, -L / 2, L / 2, -.5, .5, .86, .93, 'planks'); n = 22
    for sy in (-1, 1): [b.box((-L / 2 + (i + .5) * L / n, sy * .44, .42), (L / n - .012, .03, .82 - q.uniform(0, .03)), 'oldcut', grain=2) for i in range(n) if q.random() < .92]
    for sx in (-1, 1): ybox(b, sx * (L / 2 - .03) - .02, sx * (L / 2 - .03) + .02, -.44, .44, 0, .86, 'oldcut')
    snowover(b, lambda x, y: .93, lambda x, y: .02 + .09 * nz(x * 1.7 + seed, y * 2.1) + (.05 if broken else -.03), -L / 2 + .03, L / 2 - .03, -.47, .47, .25); s.put(b, 'tisch', 'panel', 'wood', B, hp=190); b = MB(); C = []; H = 2.42
    for x in (-L / 2 + .2, 0, L / 2 - .2):
        for y in (-.62, .62):
            if broken and x > 1 and y < 0: continue
            b.box((x, y, H / 2 - .1), (.11, .11, H + .2), 'oldcut', grain=2); C.append(box(x, y, H / 2, .06, .06, H / 2))
    s.put(b, 'pf', 'beam', 'wood', C, hp=120); P = 24; t = math.tan(rad(P)); parts = [(-L / 2 - .25, L / 2 + .25, I4)] if not broken else [(-L / 2 - .25, .1, I4), (.1, L / 2 + .25, T(.1, 0, H) @ T(ry=19, rx=-9) @ T(-.1, 0, -H))]
    for k, (a, e, M) in enumerate(parts):
        b = MB(); w = 1.15
        for sg in (-1, 1): c = [(a, sg * w, H - .1), (e, sg * w, H - .1), (e, 0, H - .1 + w * t), (a, 0, H - .1 + w * t)]; c = c if sg < 0 else c[::-1]; quad(b, [(x, y, z + .035) for x, y, z in c], 'planks', M, cell=.8); quad(b, c[::-1], 'planks', M, cell=.8); quad(b, [(a, sg * w, H - .1), (e, sg * w, H - .1), (e, sg * w, H - .065), (a, sg * w, H - .065)][::-sg], 'planks', M)
        f = lambda x, y: H - .065 + (w - abs(y)) * t; snowover(b, f, lambda x, y: .15 + .05 * nz(x * 1.8 + seed, y * 2), a, e, -w - .03, w + .03, .29, M); s.put(b, f'dach{k}', 'panel', 'wood', [mbox(M, ((a + e) / 2, 0, H + .15), ((e - a) / 2, w, .2))], hp=80)
    return s
def prilavok(): return counter_row('prilavok', 3)
def prilavok_b(): return counter_row('prilavok_b', 8, True)
# ------------------------------------------------------------------ the flax mill
def karsta(s, id, x, y, z, rz, seed):
    """Machine that combs the flax: iron sides, a big drum and small ones round it, a table where the fibre goes in."""
    b = MB(); M = T(x, y, z, rz=rz); q = random.Random(seed)
    for sx in (-1, 1): v = [(-1.15, 0), (1.05, 0), (1.05, .7), (.72, 1.25), (-.35, 1.42), (-.85, 1.0), (-1.15, .75)]; n = len(v); b.add([(sx * .72 + d, p, h) for d in (-.03, .03) for p, h in v], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], [[(v[i][0], v[i][1]) for i in range(n)][::-1], [(v[i][0], v[i][1]) for i in range(n)]] + [[(0, 0), (.1, 0), (.1, .06), (0, .06)]] * n, 'greentrim', False, M)
    D_ = M @ T(-.7, 0, .78, ry=90); b.lathe([(0, 0), (.55, 0), (.55, 1.4), (0, 1.4)], 'steel', 20, M=D_); [b.lathe([(0, 0), (r, 0), (r, 1.4), (0, 1.4)], 'iron', 10, M=M @ T(-.7, p, h, ry=90)) for p, h, r in ((.62, 1.0, .13), (.42, 1.32, .12), (.05, 1.44, .12), (-.62, .98, .11), (.78, .55, .15))]
    ybox(b, -.68, .68, -1.75, -1.0, .72, .78, 'planks', M); [ybox(b, sx * .6 - .03, sx * .6 + .03, -1.72, -1.66, 0, .72, 'iron', M) for sx in (-1, 1)]; W_ = M @ T(.86, 0, .78, ry=90); b.lathe([(.36, 0), (.42, 0), (.42, .09), (.36, .09), (.36, 0)], 'iron', 20, M=W_); [b.tube([(0, 0, .04), (math.cos(k * 1.257) * .38, math.sin(k * 1.257) * .38, .04)], .022, 'iron', 5, caps=False, M=W_) for k in range(5)]
    [b.sphere((q.uniform(-.5, .5), -1.38 + q.uniform(-.2, .2), .8), q.uniform(.12, .2), 'flax', 7, 5, M=M @ T(0, 0, 0), ) for _ in range(3)]; s.put(b, id, 'panel', 'steel', [mbox(M, (0, 0, .7), (.8, 1.1, .7)), mbox(M, (0, -1.4, .4), (.68, .36, .4))], inner=True, hp=420)
def lnozavod():
    """The hall of the flax mill, 42 by 15 metres: brick, big windows, two rows of iron columns, machines between them and the walls. A bomb has taken the roof off the eastern half and thrown down a piece of the back wall. Gates in both ends, two doors on each long side."""
    s = town('lnozavod'); s.sky = .8; W, D, F, Z, P = 42.0, 15.0, .25, 5.3, 24; o = Ruin(s, W, D, .5, 2.6); x0, x1, y0, y1 = inner(o); t = math.tan(rad(P)); br = 'palob'; two = ['palod', 'palow']; a_, e_ = 4.0, 15.5  # here the roof is gone
    wz = (F + 1.25, F + 3.95); PX = [-19 + 4 * i for i in range(10)] ; sdoor = [(-13, 1.5, 2.4), (5, 3.0, 3.3)]; ndoor = [(-5, 3.0, 3.3), (11, 1.5, 2.4)]; free = lambda L, p: all(abs(p - d[0]) > d[1] / 2 + 1.35 for d in L)
    ws = [(p, 1.9, *wz) for p in PX + [19.0] if free(sdoor, p)]; wn = [(p, 1.9, *wz) for p in PX + [19.0] if free(ndoor, p) and not 13.6 < p < 19.4]; br0, br1 = 14.4, 18.2; zs = [F, F + 1.2, F + 2.6, Z]
    o.run('s', 's', -W / 2, W / 2, F, Z, br, ['palod', 'palow', 'palow'], ws, sdoor, 1, zs); o.run('nw', 'n', -W / 2, br0, F, Z, br, ['palod', 'palow', 'palow'], wn, ndoor, 2, zs); o.run('ne', 'n', br1, W / 2, F, Z, br, ['palod', 'palow', 'palow'], [], (), 3, zs); o.top('tb', 'n', br0, br1, F, lambda x: 3.6 * G_(x, br0, .5) + 3.9 * G_(x, br1, .45) + .12, br, 'palow', 3, 4, 260)
    for d, k in (('e', 5), ('o', 6)): o.run(d, d, -D / 2 + .5, D / 2 - .5, F, Z, br, ['palod', 'palow', 'palow'], [(sg * 4.7, 1.9, *wz) for sg in (-1, 1)], [(0, 3.2, 3.5)], k, zs)
    q = random.Random(4); k = 0
    for d, L in (('s', ws), ('n', wn), ('e', [(-4.7, 1.9, *wz), (4.7, 1.9, *wz)]), ('o', [(-4.7, 1.9, *wz), (4.7, 1.9, *wz)])):
        for w in L: k += 1; far = d in 'sn' and a_ - 1 < w[0] < e_ + 2; (bars if False else cwin)(s, f'w{d}{k}', o.F[d], o.u(d, w[0]), 1.9, *wz, .5, br, 'greyv', 'G', 'none', 'trimstone', board=q.random() < .22 and not far); archtop(s, f'a{d}{k}', o.F[d], o.u(d, w[0]), 1.9, wz[1], .38, .5, br, 'palow', 'trimstone')
    for d, p, w, h in [('s', *sdoor[1]), ('n', *ndoor[0]), ('e', 0, 3.2, 3.5), ('o', 0, 3.2, 3.5)]:  # sliding gates pushed aside on their rails
        M = o.F[d]; u = o.u(d, p); sg = 1 if d in 'so' else -1; L = M @ T(u + sg * (w * .92), -.34, F + h / 2 + .02); b = MB(); m = 9; [b.box((-w / 2 + (i + .5) * w / m, 0, 0), (w / m - .01, .05, h), 'redv', grain=2, M=L) for i in range(m)]; [b.box((0, -.04, z), (w, .035, .16), 'redv', grain=0, M=L) for z in (-h * .38, 0, h * .38)]; s.put(b, 'tor' + d, 'panel', 'wood', [mbox(L, (0, 0, 0), (w / 2, .05, h / 2))], hp=90); b = MB(); b.box((u + sg * w * .45, -.32, F + h + .1), (w * 2, .06, .09), 'iron', M=M); s.put(b, 'gl' + d, 'window', 'steel', [mbox(M, (u, -.3, F + h + .1), (w, .05, .05))], ghost=True)
    for i, (d, p, w, h) in enumerate((('s', *sdoor[0]), ('n', *ndoor[1]))): door(s, f'd{i}', o.F[d], o.u(d, p), 1.42, 2.34, .5, 'brown', 98, 1, F, 'brown', out=1)
    b = MB(); moulding(b, o, Z - .5, [(0, .12, .05), (.12, .3, .13)], 'trimstone', 'sn')
    for d in 'sn': [ybox(b, o.u(d, p) - .27, o.u(d, p) + .27, -.11, .02, F, Z - .5, br, S_(W, D, d)) for p in [-20.7, -17, -9, -1, 7.8, 15, 20.7] if not (d == 'n' and (br0 - .4 < p < br1 + .4)) and free(sdoor if d == 's' else ndoor, p) or abs(p) > 20]
    hoops(s, b, 'band', 'brick'); simpledeck(s, 'fl', o, F, 'concrete', 12, 4, kind='fixed')
    # the roof west and east of the hole, bare trusses over it
    tile_roof(s, W, D, Z, P, .5, .35, 7, 3, 'tinblack', 'planks', 'trimstone', x1=a_, id='r'); tile_roof(s, W, D, Z, P, .5, .35, 2, 3, 'tinblack', 'planks', 'trimstone', x0=e_, id='q')
    for d, k in (('e', 0), ('o', 1)): gable2(s, 'g' + d, S_(W, D, d) @ T(0, .25), D, Z, P, br, 'palow', .45, 6, [(D / 2, 1.8, Z + .7, Z + 2.2)], (), 'white', 13 + k, 260, {'snow': False}, mpanel, 'brick', 'brick', drop=.02)
    TX = [-17.5 + 5 * i for i in range(8)]; zp = Z + (D / 2 - 2.7) * t - .22; zr = Z + D / 2 * t
    for i, x in enumerate(TX):
        bent = x in (7.5, 12.5)
        for j, y in enumerate((-2.7, 2.7)):
            if x == 12.5 and y > 0: b = MB(); strut(b, (x, y, F - .1), (x + .5, y + .3, F + 1.6), .15, .15, 'iron'); strut(b, (x + .4, y + .2, F + 1.5), (x + 2.6, y + 1.4, F + .1), .14, .14, 'iron'); s.put(b, 'krumm', 'fixed', 'steel', [box(x + .2, y + .1, F + .8, .16, .16, .8)]); continue
            ironpost(s, f'ip{i}{j}', x, y, F, Z - .1, .1, arms='eo' if not bent else '')
        b = MB(); strut(b, (x, y0 - .1, Z - .02), (x, y1 + .1 if x != 12.5 else 2.0, Z - .02 if x != 12.5 else Z - .5), .1, .16, 'iron')
        if not bent: [strut(b, (x, sg * 2.7, Z), (x, sg * 2.7, zp + .1), .07, .07, 'iron') for sg in (-1, 1)]; strut(b, (x, 0, Z), (x, 0, zr - .3), .06, .06, 'iron'); [strut(b, (x, 0, Z + .05), (x, sg * 2.7, zp), .06, .06, 'iron') for sg in (-1, 1)]
        for sg in (-1, 1):
            if x == 12.5 and sg > 0: continue
            strut(b, (x, sg * (D / 2 - .4), Z + .1), (x, 0 if not (bent and sg < 0) else -1.2, zr - .24 if not (bent and sg < 0) else zr - .8), .08, .15, 'iron')
        s.put(b, f'tr{i}', 'beam', 'steel', [box(x, 0 if x != 12.5 else -2.5, Z, .07, y1 if x != 12.5 else 4.4, .09)], hp=340)
    # what came down: sheets of tin, beams, a heap of bricks at the breach, snow over all of it
    b = MB(); hb = lambda x, y: F - .03 + max(0, .75 * G_(x, 10.6, 1.8) * G_(y, 4.4, 1.6) + .55 * G_(x, 8.4, 1.4) * G_(y, -4.6, 1.3) + .62 * G_(x, 16.2, 1.7) * G_(y, 6.8, 1.2) + .10 * nz(x * 2, y * 2) - .05); grid(b, a_ - .8, e_ + 3.2, y0 + .05, y1 - .02, hb, 'sora', 26, 24)
    snowover(b, hb, lambda x, y: .02 + .08 * nz(x * 1.1, y * 1.2) + .17 * G_(x, 9.8, 3.2) * G_(y, .4, 4.6) - .16 * (G_(x, 5, 1.3) * G_(y, -7, 1.6) + G_(x, 11, .9) * G_(y, 7, 1.4)), a_ - .8, e_ + 2.6, y0 + .05, y1 - .02, .36); litter(b, [(q.uniform(a_, e_ + 2), q.uniform(y0 + .3, y1 - .3), F + .1) for _ in range(60)], 7, 0); s.put(b, 'schutt', 'fixed', 'rock', [box(10.6, 4.4, F + .22, 1.3, 1.0, .35), box(8.4, -4.6, F + .16, .9, .8, .26)]); fallen(s, 'k0', 16.2, D / 2 + 1.5, 0, 8, 2.8, 1.2, .5, 5, 18); fallen(s, 'k1', 9.6, -1.2, F, 70, 2.4, 1.15, .4, 7, -12)
    charred(s, 'pal', [((a_ + .2, -4.0, Z + 1.0), (7.6, -1.6, F + .1)), ((e_ - .2, 3.2, Z + 1.4), (12.2, 5.6, F + .3)), ((8.0, y0 + .2, Z - .1), (10.4, -3.0, F + .2)), ((14.6, -.4, F + .2), (11.0, 1.4, F + .9))], 5)
    b = MB()
    for i, (x, y, r, a1, a2, L) in enumerate(((6.4, 1.8, 20, 14, 6, 2.4), (13.4, -3.6, -30, -10, 16, 2.0), (12.0, 2.0, 74, 22, -8, 2.2))):
        M = T(x, y, F + .55 + i * .08, rz=r) @ T(rx=a1, ry=a2); m = 8
        for fl in (0, 1): v = [(-L / 2 + L * i_ / m, sy * .75, .12 * math.sin(i_ / m * 3.14) + .03 * (i_ % 2) + fl * .012) for sy in (-1, 1) for i_ in range(m + 1)]; f = [(k_, k_ + 1, k_ + m + 2, k_ + m + 1) for k_ in range(m)]; b.add(v, f if fl else [g[::-1] for g in f], [[(v[j][0], v[j][1]) for j in (g if fl else g[::-1])] for g in f], 'tinblack', False, M)
    s.put(b, 'blech', 'panel', 'steel', [box(6.4, 1.8, F + .4, 1.0, .7, .45), box(13.4, -3.6, F + .4, .9, .7, .45), box(12.0, 2.0, F + .45, .7, .9, .45)], hp=120)
    # machines, the shaft that drove them, bales, carts
    for i, (x, y, r) in enumerate(((-16, 4.6, 0), (-12.4, 4.6, 0), (-8.8, 4.6, 0), (-16, -4.6, 180), (-9.2, -4.6, 180), (-5.4, -4.6, 180), (-1.6, -4.6, 180), (.6, 4.6, 0), (17.6, -4.4, 180))): karsta(s, f'm{i}', x, y, F, r, i)
    b = MB(); [b.tube([(-19.8, y, Z - .55), (a_ - .3, y, Z - .55)], .035, 'steel', 8) for y in (-2.45, 2.45)]
    for x, y in ((-16, 2.45), (-12.4, 2.45), (-8.8, 2.45), (-16, -2.45), (-9.2, -2.45), (-5.4, -2.45), (-1.6, -2.45), (.6, 2.45)): b.lathe([(0, 0), (.24, 0), (.24, .14), (0, .14)], 'oldcut', 16, M=T(x + .84, y, Z - .55, ry=90)); sg = 1 if y > 0 else -1; [strut(b, (x + .91, y + e * .0 + sg * .2, Z - .55), (x + .91, sg * 4.6 - sg * e, F + .8), .1, .012, 'leather') for e in (.35,)]
    s.put(b, 'welle', 'window', 'steel', [box(-8, 0, Z - .55, 11, 2.5, .05)], ghost=True, hp=60)
    for i, (x, y, r, n) in enumerate(((-18.6, -1.0, 0, 3), (-3.6, 5.6, 0, 4), (-.6, .3, 90, 2), (-12.4, -.2, 5, 2), (19.2, 3.8, 90, 4))): bales(s, f'ba{i}', x, y, F, r, n, i)
    [bulb(s, x, 1.4, F + 4.9, f'l{i}') for i, x in enumerate((-15, -7.5, 0))]
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'granite', .08, ledge=.52)]; [B.extend(steps(b, S_(W, D, d), o.u(d, p) + (.5 if False else 0) + (0 if d in 'sn' else .5), w + .6, F, 1, 'granite', run=.5)) for d, p, w in (('s', -13, 1.5), ('s', 5, 3.0), ('n', -5, 3.0), ('n', 11, 1.5), ('e', 0, 3.2), ('o', 0, 3.2))]; B += steps(b, S_(W, D, 'n'), o.u('n', 16.3), 3.4, F, 1, 'sora', run=.7); s.put(b, 'base', 'fixed', 'rock', B)
    heap(s, 'kinos', [line((-W / 2, D / 2), (-7.6, D / 2), 16, 0, 1), line((-2.4, D / 2), (9.6, D / 2), 14, 0, 1), line((-W / 2, -D / 2), (-14.6, -D / 2), 8, 0, -1), line((-11.6, -D / 2), (2.6, -D / 2), 16, 0, -1), line((9.2, -D / 2), (W / 2, -D / 2), 14, 0, -1)], 9); s.mark('door', 0, -D / 2 - 1.5, 0); return s
def bales(s, id, x, y, z, rz, n, seed, h=1):
    """Bales of flax bound with cord, one on two."""
    b = MB(); q = random.Random(seed * 13 + 5); B = []; w, d, e = .98, .62, .58; k = 0; row = n; lay = 0
    while row > 0 and lay < 3:
        for i in range(row):
            M = T(x, y, z, rz=rz) @ T((i - (row - 1) / 2) * (w + .03), q.uniform(-.05, .05), lay * e, rz=q.uniform(-4, 4)); pts = []; b.box((0, 0, e / 2), (w, d, e - .02), 'flax', ch=.07, grain=0, M=M); [b.box((c, 0, e / 2), (.025, d + .02, e + .004), 'burlap', ch=.0, grain=1, M=M) for c in (-.26, .26)]; B.append(mbox(M, (0, 0, e / 2), (w / 2, d / 2, e / 2)))
        row -= 1 if row < 4 else 2; lay += 1
    s.put(b, id, 'panel', 'wood', B, hp=150)
def kipy():
    """Bales of flax outside, under snow: four metres one can shoot over at one end."""
    s = town('kipy'); [bales(s, f'a{j}', 0, (j - .5) * .7, 0, 0, 4, j + 3) for j in range(2)]; b = MB(); snowover(b, lambda x, y: 1.75 - .58 * (abs(x) > .98) - .58 * (abs(x) > 1.98) if False else (1.74 if abs(x) < 1.0 else 1.16 if abs(x) < 1.0 else .59), lambda x, y: .10 + .05 * nz(x * 2, y * 2), -.98, .98, -.68, .68, .33); [snowover(b, lambda x, y: .58, lambda x, y: .08 + .05 * nz(x * 2, y * 3), a, e, -.68, .68, .33) for a, e in ((-2.0, -1.05), (1.05, 2.0))]; s.put(b, 'lumi', 'fixed', 'snow', [box(0, 0, .6, .5, .3, .1)], ghost=True); return s
def kotelnaya():
    """Boiler house of the mill: a low brick house with a door on three sides, the boiler in its masonry, a heap of coal. The chimney stands beside it (truba). Front = the yard."""
    s = town('kotelnaya'); W, D, F, Z, P = 10.4, 8.0, .22, 4.5, 26; o = Shell(s, W, D, .45, 2.0); x0, x1, y0, y1 = inner(o); br = 'palob'; wz = (F + 1.2, F + 3.0); w0 = {'s': [(3.4, 1.5, *wz), (-3.8, 1.2, *wz)], 'n': [(-3.4, 1.5, *wz), (0, 1.5, *wz)], 'e': [(1.8, 1.4, *wz)], 'o': [(-1.8, 1.4, *wz)]}
    o.storey(0, F, Z, br, lambda d, p: 'soot' if d == 'n' or d == 'e' else 'palow', w0, {'s': [(0, 2.7, 3.0)], 'n': [(3.2, 1.3, 2.25)], 'o': [(1.9, 1.3, 2.25)]}, 81); [cwin(s, f'w{d}{i}', o.F[d], o.u(d, w[0]), *w[1:4], .45, br, 'greyv', 'G', 'none', 'trimstone') for d in w0 for i, w in enumerate(w0[d])]; [archtop(s, f'a{d}{i}', o.F[d], o.u(d, w[0]), w[1], w[3], .3, .45, br, 'palow', 'trimstone') for d in w0 for i, w in enumerate(w0[d])]
    archtop(s, 'ag', o.F['s'], o.u('s', 0), 2.7, F + 3.0, .55, .45, br, 'palow', 'trimstone'); door(s, 'dn', o.F['n'], o.u('n', 3.2), 1.22, 2.19, .45, 'brown', 96, 1, F, 'brown', out=1); door(s, 'do', o.F['o'], o.u('o', 1.9), 1.22, 2.19, .45, 'brown', 102, -1, F, 'brown', out=1)
    simpledeck(s, 'fl', o, F, 'brick', 3, 2, kind='fixed'); tile_roof(s, W, D, Z, P, .4, .3, 4, 2, 'tinblack', 'planks', 'trimstone'); [gable2(s, 'g' + d, S_(W, D, d) @ T(0, .22), D, Z, P, br, 'soot', .4, 4, [(D / 2, 1.0, Z + .5, Z + 1.4)], (), 'white', 83 + k, 230, {}, mpanel, 'brick', 'brick', drop=.02) for k, d in enumerate('eo')]
    b = MB(); [strut(b, (x, y0 - .1, Z - .05), (x, y1 + .1, Z - .05), .12, .18, 'oldcut') for x in (-2.6, 0, 2.6)]; s.put(b, 'balk', 'beam', 'wood', [box(x, 0, Z - .05, .07, y1, .1) for x in (-2.6, 0, 2.6)], hp=170)
    b = MB(); cx, cy = 2.75, 1.05; ybox(b, cx - 1.75, cx + 1.75, cy - 1.15, cy + 1.6, F, F + 1.35, 'brick'); M = T(cx - 1.95, cy + .2, F + 1.45, ry=90); b.lathe([(0, 0), (.92, 0), (1.0, .08), (1.0, 3.82), (.92, 3.9), (0, 3.9)], 'iron', 22, M=M); [b.lathe([(1.0, 0), (1.03, .01), (1.03, .09), (1.0, .1)], 'rust', 22, M=M @ T(0, 0, z)) for z in (.5, 1.6, 2.7, 3.4)]; [b.lathe([(0, 0), (.3, 0), (.3, .06), (0, .06)][::-1], 'rust', 14, M=T(cx - 1.97 - .06, cy + y, F + z, ry=90)) for y, z in ((-.35, .75), (.7, .75))]; b.tube([(cx + .6, cy + .2, F + 2.4), (cx + .6, cy + .2, F + 3.2), (cx + 1.6, cy + .9, F + 3.5), (x1 + .2, cy + .9, F + 3.5)], .2, 'rust', 12); b.lathe([(0, 0), (.13, 0), (.13, .05), (0, .06)], 'brass', 12, M=T(cx - 2.0, cy + .2, F + 2.0, ry=-90)); s.put(b, 'kessel', 'fixed', 'steel', [box(cx, cy + .2, F + .68, 1.75, 1.4, .68), box(cx, cy + .2, F + 1.8, 1.95, .8, .65)])
    b = MB(); hb = lambda x, y: F - .02 + 1.0 * G_(x, -3.6, 1.1) * G_(y, 2.6, 1.0) + .05 * nz(x * 5, y * 5) - .03; grid(b, -4.7, -1.6, .9, y1 - .02, hb, 'coal' if False else 'char', 14, 12); s.put(b, 'kohle', 'fixed', 'rock', [box(-3.7, 2.8, F + .3, .8, .6, .35)]); goods(s, 'g', [('barrel', -4.2, -2.9, F, 2), ('box', -3.4, -3.1, F, 5)]); table(s, 't', 4.2, -2.6, F, 1.2, .7, 90, on=()); [bulb(s, x, -1.2, F + 2.7, f'l{i}') for i, x in enumerate((-1.6, 1.8))]
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'granite', .06, ledge=.47)]; [B.extend(steps(b, S_(W, D, d), o.u(d, p) + (0 if d in 'sn' else .45), w, F, 1, 'granite', run=.42)) for d, p, w in (('s', 0, 3.2), ('n', 3.2, 1.9), ('o', 1.9, 1.9))]; s.put(b, 'base', 'fixed', 'rock', B); heap(s, 'kinos', [line((-W / 2, D / 2), (1.9, D / 2), 8, 0, 1), line((W / 2, -D / 2), (W / 2, D / 2), 9, 1, 0), line((-W / 2, -D / 2), (-1.7, -D / 2), 4, 0, -1)], 4); s.mark('door', 0, -D / 2 - 1.5, 0); return s
def truba():
    """The chimney of the mill, twenty-four metres of brick with iron hoops; a shell has bitten a piece out of its rim."""
    s = town('truba'); b = MB(); ybox(b, -1.45, 1.45, -1.45, 1.45, -.6, 2.6, 'palob'); ybox(b, -1.6, 1.6, -1.6, 1.6, 2.6, 2.82, 'trimstone'); ybox(b, -1.55, 1.55, -1.55, 1.55, -.6, .35, 'granite'); [frost(b, -1.6 if sx else 1.18, 1.6 if sx else 1.6, a, e, 2.82, .14, None, a) for sx, a, e in ((1, -1.6, -1.15), (1, 1.15, 1.6))]; s.put(b, 'fuss', 'fixed', 'brick', [box(0, 0, 1.1, 1.45, 1.45, 1.75)]); n = 16; H = 24.0; r = lambda z: 1.22 - .44 * (z - 2.8) / (H - 2.8)
    for k in range(5):
        z0, z1 = 2.8 + (H - 2.8) * k / 5, 2.8 + (H - 2.8) * (k + 1) / 5; b = MB(); q = random.Random(k); top = [z1 - (0 if k < 4 else max(0, 1.9 * G_(i, 4.5, 1.5) + q.uniform(0, .12))) for i in range(n)]
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; j = (i + 1) % n; P = lambda a, z, d=0: ((r(z) - d) * math.cos(a), (r(z) - d) * math.sin(a), z); v = [P(a0, z0), P(a1, z0), P(a1, top[j]), P(a0, top[i])]; b.add(v, [(0, 1, 2, 3)], [[(r(z0) * a0, z0), (r(z0) * a1, z0), (r(z0) * a1, top[j]), (r(z0) * a0, top[i])]], 'palob', True)
            if k == 4: w = [P(a0, top[i]), P(a1, top[j]), P(a1, top[j], .24), P(a0, top[i], .24)]; b.add(w, [(0, 1, 2, 3)], [[(0, 0), (.3, 0), (.3, .24), (0, .24)]], 'brick', False); y = [P(a1, z0, .24), P(a0, z0, .24), P(a0, top[i], .24), P(a1, top[j], .24)]; b.add(y, [(0, 1, 2, 3)], [[(0, 0), (.4, 0), (.4, 4), (0, 4)]], 'soot', True)
        for z in np.arange(z0 + .9, z1 - .3, 1.45): b.lathe([(r(z), 0), (r(z) + .025, .005), (r(z) + .025, .085), (r(z), .09)], 'iron', n, M=T(0, 0, z))
        if k == 4: b.lathe([(r(z1 - 2.4) - .01, 0), (r(z1 - 2.4) + .14, .08), (r(z1 - 2.4) + .14, .26), (r(z1 - 2.4), .34)], 'trimstone', n, M=T(0, 0, z1 - 2.5))
        s.put(b, f'z{k}', 'fixed', 'brick', [box(0, 0, (z0 + z1) / 2, r(z0) * .88, r(z0) * .88, (z1 - z0) / 2)])
    b = MB(); [b.tube([(sx * .2, -r(z) - .16 if False else -r(3) - .02 + (z - 3) * .0207, z) for z in (3.0, 23.0)], .018, 'iron', 5) for sx in (-1, 1)]; [b.tube([(-.2, -r(3) - .02 + (z - 3) * .0207, z), (.2, -r(3) - .02 + (z - 3) * .0207, z)], .012, 'iron', 4) for z in np.arange(3.2, 23, .5)]; s.put(b, 'leiter', 'window', 'steel', [box(0, -1.2, 12, .2, .05, 9)], ghost=True); return s
def sushilka():
    """The drying shed: a roof on posts, open on all sides, sixteen metres; sheaves of flax stand in it on low racks with gaps between them."""
    s = town('sushilka'); W, D, Z, P = 16.0, 6.6, 3.0, 27; q = random.Random(6); b = MB(); B = []; PX = [-7.6, -3.8, 0, 3.8, 7.6]
    for x in PX:
        for y in (-3.0, 3.0): log(b, 'x', -.5, Z - .05, (0, 0), .13, int(x * 3 + y) + 40, mat='oldlog', seg=8, M=T(x, y, 0, ry=-90)); B.append(box(x, y, Z / 2, .13, .13, Z / 2)); sg = 1 if y > 0 else -1; [strut(b, (x, y, Z - .95), (x + dx * .8, y, Z - .05), .09, .09, 'oldcut') for dx in (-1, 1) if abs(x + dx) < 8]
    s.put(b, 'pf', 'fixed', 'log', B); b = MB(); [strut(b, (-W / 2, y, Z), (W / 2, y, Z), .16, .18, 'oldcut') for y in (-3.0, 3.0)]; [strut(b, (x, -3.1, Z + .05), (x, 3.1, Z + .05), .14, .16, 'oldcut') for x in PX]; s.put(b, 'rahmen', 'beam', 'wood', [box(0, y, Z, W / 2, .08, .1) for y in (-3, 3)] + [box(x, 0, Z + .05, .08, 3, .08) for x in PX], hp=240); tile_roof(s, W, D, Z + .1, P, .5, .5, 5, 2, 'shingle', 'planks', 'oldcut')
    for i, (x, y, r, L) in enumerate(((-5.6, -1.5, 0, 2.7), (-1.8, 1.4, 0, 2.9), (2.1, -1.6, 0, 2.7), (5.8, 1.3, 0, 2.6), (-6.3, 1.9, 0, 1.6))):
        b = MB(); M = T(x, y, 0, rz=r); [ybox(b, -L / 2, L / 2, sy * .35 - .04, sy * .35 + .04, .22, .3, 'oldcut', M) for sy in (-1, 1)]; [ybox(b, sx * (L / 2 - .1) - .05, sx * (L / 2 - .1) + .05, -.45, .45, 0, .22, 'oldcut', M) for sx in (-1, 1)]; n = round(L / .34)
        for k in range(n):
            for sy in (-1, 1):  # a sheaf: narrow at its band, spread above and below
                X = -L / 2 + (k + .5) * L / n + q.uniform(-.03, .03); h = q.uniform(1.05, 1.25); C = M @ T(X, sy * .23, .28) @ T(rx=sy * q.uniform(4, 10), ry=q.uniform(-5, 5)); b.lathe([(.19, 0), (.12, h * .45), (.12, h * .52), (.21, h), (.12, h + .06), (0, h + .04)], 'flax', 8, M=C); b.lathe([(.125, 0), (.135, .01), (.135, .05), (.125, .06)], 'burlap', 8, M=C @ T(0, 0, h * .45))
        s.put(b, f'g{i}', 'panel', 'wood', [mbox(M, (0, 0, .72), (L / 2, .42, .72))], hp=140)
    b = MB(); [drift(b, line((a, y), (e, y), 6, 0, 1 if y > 0 else -1), .9, .35, 3 + k) for k, (a, e, y) in enumerate(((-7.2, -4.2, 3.0), (.4, 3.4, 3.0), (-3.4, -.4, -3.0), (4.2, 7.2, -3.0)))]; s.put(b, 'kinos', 'fixed', 'snow', [box(0, 0, .02, .1, .1, .02)], ghost=True); return s
# ------------------------------------------------------------------ the timber yard and its mill
def doski():
    """Boards stacked to dry, thin sticks between the layers, snow on top. Four metres."""
    s = town('doski'); b = MB(); q = random.Random(4); L, W_ = 4.0, 1.25; B = [box(0, 0, .82, L / 2, W_ / 2, .82)]; [ybox(b, x - .09, x + .09, -W_ / 2, W_ / 2, 0, .2, 'oldlog' if False else 'oldcut') for x in (-1.6, 0, 1.6)]; z = .2; n = 9
    for k in range(n):
        for i in range(5): d = q.uniform(-.09, .09); b.box((d, -W_ / 2 + (i + .5) * W_ / 5, z + .06), (L, W_ / 5 - .02, .10), 'lumber' if (k + i) % 3 else 'cutwood', ch=0, grain=0)
        z += .12
        if k < n - 1: [ybox(b, x - .03, x + .03, -W_ / 2 - .03, W_ / 2 + .03, z, z + .04, 'oldcut') for x in (-1.6, 0, 1.6)]; z += .04
    snowover(b, lambda x, y: z, lambda x, y: .15 + .05 * nz(x * 1.7, y * 2.2), -L / 2 - .03, L / 2 + .03, -W_ / 2 - .03, W_ / 2 + .03, .32); s.put(b, 'st', 'fixed', 'log', B); return s
def vetryak():
    """Post mill, nine metres high: a log body on a crossed frame of beams that could be turned into the wind; two of its four sails are broken. It is locked; there is room to crouch under it."""
    s = town('vetryak'); b = MB(); q = random.Random(9); a = 4.4; z0, z1 = 1.55, 7.2; B = []
    for r in (0, 90): strut(b, tuple(T(rz=r) @ V((-2.7, 0, .28))), tuple(T(rz=r) @ V((2.7, 0, .28))), .34, .36, 'oldcut'); B.append(mbox(T(rz=r), (0, 0, .28), (2.7, .17, .2)))
    for r in (45, 135, 225, 315): M = T(rz=r - 45); strut(b, tuple(M @ V((2.4, 0, .4))), tuple(M @ V((.35, 0, 1.6))), .24, .24, 'oldcut')
    b.lathe([(.36, 0), (.36, 1.7)], 'oldlog', 12); B += [box(0, 0, .9, .45, .45, .9)] + [mbox(T(rz=r), (1.3, 0, .9), (.5, .14, .35)) for r in (0, 90, 180, 270)]; s.put(b, 'bock', 'fixed', 'log', B); b = MB(); n = 26
    for M in sides(a, a): [b.box((a * (i + .5) / n, .03, (z0 + z1) / 2 + q.uniform(-.03, .03)), (a / n - .012, .05, z1 - z0), 'oldcut' if (i * 7) % 5 else 'greyv', grain=2, M=M) for i in range(n)]; [b.box((a / 2, -.01, z), (a + .08, .06, .16), 'oldcut', grain=0, M=M) for z in (z0 + .1, 4.3, z1 - .1)]
    quad(b, [(-a / 2, a / 2, z0), (a / 2, a / 2, z0), (a / 2, -a / 2, z0), (-a / 2, -a / 2, z0)], 'oldcut', cell=1); N = sides(a, a)[2]; b.box((a / 2, -.05, z0 + 1.05), (1.0, .06, 1.9), 'brown', grain=2, M=N); ybox(b, a / 2 - .4, a / 2 + .4, -.09, -.04, 5.2, 5.9, 'dark', N); s.put(b, 'rumpf', 'fixed', 'wood', [box(0, 0, (z0 + z1) / 2, a / 2, a / 2, (z1 - z0) / 2)]); tile_roof(s, a, a, z1, 40, .35, .35, 2, 2, 'shingle', 'planks', 'oldcut')
    for d in 'eo': b = MB(); M = S_(a, a, d); t = math.tan(rad(40)); b.add([(0, .03, z1), (a, .03, z1), (a / 2, .03, z1 + a / 2 * t)], [(0, 1, 2), (2, 1, 0)], [[(0, 0), (a, 0), (a / 2, 2)], [(a / 2, 2), (a, 0), (0, 0)]], 'oldcut', False, M); s.put(b, 'gi' + d, 'fixed', 'wood', [mbox(M, (a / 2, .05, z1 + .6), (a * .3, .05, .6))])
    Y = -a / 2 - .75; zc = 6.7; b = MB(); b.tube([(0, 0, zc), (0, Y - .2, zc)], .19, 'oldlog', 10); C = []
    for k in range(4):
        M = T(0, Y, zc) @ T(ry=k * 90 + 24) ; L = 5.0 if k in (0, 1, 3) else 2.6; strut(b, tuple(M @ V((0, 0, 0))), tuple(M @ V((0, 0, L))), .13, .16, 'oldcut')
        for i in range(2, int(L / .42)): h = i * .42; w = 1.15 if not (k == 3 and i > 7) and q.random() < .9 else .4; b.box((w / 2 - .12, -.02, h), (w, .03, .05), 'oldcut', ch=0, grain=0, M=M)
        if L > 3: b.box((.95, -.02, L / 2 + .3), (.04, .03, L - 1.0 if k != 3 else 2.2), 'oldcut', ch=0, grain=2, M=M if k != 3 else M @ T(0, 0, -.9));
        if k == 0: quad(b, [(0, .02, 1.0), (.95, .02, 1.0), (.95, .02, 4.6), (0, .02, 4.6)], 'burlap', M, cell=1); quad(b, [(0, .02, 4.6), (.95, .02, 4.6), (.95, .02, 1.0), (0, .02, 1.0)], 'burlap', M, cell=1)
    s.put(b, 'fluegel', 'panel', 'wood', [mbox(T(0, Y, zc) @ T(ry=k * 90 + 24), (.3, 0, 2.4), (.3, .06, 2.3)) for k in (0, 1, 3)], hp=200); b = MB(); L = T(0, a / 2 + .05, z0 + .1) @ T(rx=-48); [strut(b, tuple(L @ V((sx * .42, 0, 0))), tuple(L @ V((sx * .42, 0, -2.35))), .07, .14, 'oldcut') for sx in (-1, 1)]; [b.box((0, 0, -.25 - i * .3), (.8, .2, .04), 'oldcut', (48, 0, 0), ch=0, M=L) for i in range(7)]; s.put(b, 'treppe', 'panel', 'wood', [mbox(L, (0, 0, -1.2), (.45, .06, 1.2))], hp=90)
    b = MB(); hb = lambda x, y: 0.0; snowover(b, lambda x, y: .02, lambda x, y: .22 * G_(math.hypot(x, y), 2.9, .8) - .03 + .04 * nz(x * 2, y * 2), -3.8, 3.8, -3.8, 3.8, .4); s.put(b, 'kinos', 'fixed', 'snow', [box(0, 0, .02, .1, .1, .02)], ghost=True); return s
if __name__ == '__main__': main('torg', [ryady, ryady_b, kalancha, dom_a, dom_b, laryok, prilavok, prilavok_b, lnozavod, kipy, kotelnaya, truba, sushilka, doski, vetryak])
