"""The walled white town of the big desert map: the caravan inn with its court of arches, the bath house, the gatehouse, the market street under vaults, the yard of the dyers, the town wall. Run: FF_SUMMER=1 "$BLENDER" -b --factory-startup -P tools/blender/medina.py -- ; faces.py -- medina_s ; python tools/blender/apart.py medina_s"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wadi import *
from wadipiha import ONE, kuja
import kitcity; _quad = kitcity.quad
def wide(on=True):
    """Floors in bigger squares: the inn and the street have a great deal of floor."""
    kitcity.quad = (lambda b, p, mat, M=None, uv=None, cell=.7: _quad(b, p, mat, M, uv, max(cell, 1.5))) if on else _quad
def rects(R, h):
    """The rectangles (x0, x1, y0, y1) without the hole h."""
    out = []
    for a, e, c, d in R:
        if not h or h[0] >= e or h[1] <= a or h[2] >= d or h[3] <= c: out.append((a, e, c, d)); continue
        g = (max(a, h[0]), min(e, h[1]), max(c, h[2]), min(d, h[3])); out += [r for r in ((a, g[0], c, d), (g[1], e, c, d), (g[0], g[1], c, g[2]), (g[0], g[1], g[3], d)) if r[1] - r[0] > .03 and r[3] - r[2] > .03]
    return out
def bays(s, id, M, L, n, z0, spring, rise, z1, w=.42, th=.42, out=O, inn=I, band=False, ends=(1, 1), round_=False, hp=230):
    """Row of n round arches on pillars from x = 0 to L; the outside looks to -y."""
    B = L / n; ow = B - w; zt = z0 + spring + rise
    for i in range(n + 1):
        if not ends[0] and i == 0 or not ends[1] and i == n: continue
        b = MB(); x = i * B; zs = z0 + spring; [b.box((x, 0, u), (w * .96, th * .96, l), out, ch=.05, grain=2, M=M) for l in ((spring - .29) / 2,) for u in (z0 + .155 + l / 2, zs - .135 - l / 2)] if not round_ else b.lathe([(w * .56, z0), (w * .56, z0 + .16), (w * .42, z0 + .22), (w * .40, zs - .22), (w * .42, zs - .2)], out, 10, M @ T(x, 0, 0)); b.box((x, 0, zs - .07), (w + .12, th + .12, .14), out, ch=.03, grain=0, M=M); b.box((x, 0, zs + rise / 2), (w, th, rise), out, ch=0, grain=2, M=M); b.box((x, 0, z0 + .08), (w + .08, th + .08, .16), out, ch=.02, grain=0, M=M) if not round_ else None
        s.put(b, f'{id}p{i}', 'wall', 'brick', [mbox(M, (x, 0, (z0 + zt) / 2), (w / 2 - .035, th / 2 - .035, (zt - z0) / 2))], hp=hp)
    for i in range(n):
        x = (i + .5) * B; archtop(s, f'{id}a{i}', M, x, ow, zt, rise, th, out, inn, hp=90); b = MB(); h = z1 - zt; quad(b, [(x - B / 2, -th / 2, zt), (x + B / 2, -th / 2, zt), (x + B / 2, -th / 2, z1), (x - B / 2, -th / 2, z1)], out, M, cell=.9); quad(b, [(x + B / 2, th / 2, zt), (x - B / 2, th / 2, zt), (x - B / 2, th / 2, z1), (x + B / 2, th / 2, z1)], inn, M, cell=.9); quad(b, [(x + B / 2, -th / 2, zt), (x - B / 2, -th / 2, zt), (x - B / 2, th / 2, zt), (x + B / 2, th / 2, zt)], out, M, cell=9)
        s.put(b, f'{id}w{i}', 'wall', 'brick', [mbox(M, (x, 0, zt + h / 2), (B / 2, th / 2, h / 2))], hp=130)
        if band: b = MB(); border(b, M, x, ow, z0 + spring - .02, zt, -th / 2 - .004, .11, arch=rise); s.put(b, f'{id}b{i}', 'window', 'wood', [mbox(M, (x, -th / 2, zt - rise / 2), (ow / 2, .04, rise / 2))], ghost=True, hp=30)
FW, FD, FT, F0, F1, F2 = 24.0, 21.0, .45, .15, 3.3, 6.3; XR, YR, XA, YA = 8.1, 7.1, 5.4, 4.5
def funduq():
    """Caravan inn: below the animals and the goods, above the traders, all round a court with two storeys of arches. Two gates, two stairs up to the gallery and two more up to the roof."""
    wide(); s = town('funduq'); W, D, th = FW, FD, FT; o = Shell(s, W, D, th, 2.4); X, Y = W / 2 - th, D / 2 - th; hi, up = (F0 + 1.55, F0 + 2.15), (F1 + .85, F1 + 1.95); K = dict(core=CO, make=mpanel)
    g = {'s': [(x, .55, *hi, {'open': 1}) for x in (-9.6, -5.2, 5.2, 9.6)], 'n': [(x, .55, *hi, {'open': 1}) for x in (-9.6, -5.2, 5.2, 9.6)], 'e': [(y, .55, *hi, {'open': 1}) for y in (-9.0, -4.6, 3.6)], 'o': [(y, .55, *hi, {'open': 1}) for y in (9.0, 4.6, -3.6)]}
    u = {'s': [(x, .8, *up, {'open': 1}) for x in (-9.6, -5.6, 0, 5.6, 9.6)], 'n': [(x, .8, *up, {'open': 1}) for x in (-9.6, -5.6, 0, 5.6, 9.6)], 'e': [(y, .8, *up, {'open': 1}) for y in (-8.8, -5.2, 6.0)], 'o': [(y, .8, *up, {'open': 1}) for y in (8.8, 5.2, -6.0)]}
    o.storey(0, F0, F1, O, I, g, {'s': [(0, 2.7, 2.85)], 'n': [(0, 1.6, 2.35)], 'e': [(6.0, 1.15, 2.15)]}, 3, step=2.4, **K); o.storey(1, F1, F2, O, I, u, {}, 11, step=2.4, **K)
    for d in 'seno':
        for i, w in enumerate(g[d]): b = MB(); x = o.u(d, w[0]); border(b, o.F[d], x, .55, *hi, -th / 2, .08); [b.box((x + k * .16, 0, (hi[0] + hi[1]) / 2), (.02, .02, .6), 'iron', ch=0, M=o.F[d]) for k in (-1, 0, 1)]; s.put(b, f'{d}g{i}', 'window', 'wood', [mbox(o.F[d], (x, 0, hi[0] + .3), (.3, .04, .3))], ghost=True, hp=12)
        for i, w in enumerate(u[d]): win(s, f'{d}u{i}', o.F[d], o.u(d, w[0]), .8, *up, th, shut=(150 - 14 * (i % 2), 118 + 16 * (i % 3)), grille=(i % 3 == 1))
    doorway(s, 'dn', o.F['n'], o.u('n', 0), 1.6, 2.35, F0, th, leaves=2); doorway(s, 'de', o.F['e'], o.u('e', 6.0), 1.15, 2.15, F0, th, leaves=1); S = o.F['s']; c = W / 2; archtop(s, 'ga', S, c, 2.7, F0 + 2.85, 1.15, th, O, I)
    b = MB()  # the great gate: a panel that stands out, with a blue band and stepped points
    [b.box((c + sg * 1.86, -th / 2 - .10, 2.6), (.98, .20, 5.5), O, ch=.03, grain=0, M=S) for sg in (-1, 1)]; b.box((c, -th / 2 - .10, 4.18), (2.76, .20, 2.34), O, ch=0, grain=0, M=S); border(b, S, c, 2.7, F0, F0 + 2.85, -th / 2 - .20, .20, arch=1.15); [b.box((c, -th / 2 - .215, z), (4.4, .03, .10), 'limeb', ch=0, M=S) for z in (3.42, 5.16)]; [ba(b, 'tiles', (c + (k - 2) * .72, -th / 2 - .224, 4.30), .62, .62, S) for k in range(5)]; s.put(b, 'portaali', 'wall', 'brick', [mbox(S, (c + sg * 1.86, -th / 2 - .1, 2.6), (.49, .1, 2.75)) for sg in (-1, 1)] + [mbox(S, (c, -th / 2 - .1, 4.2), (1.36, .1, 1.15))], hp=400)
    archtop(s, 'gb', S @ T(0, -th / 2 - .10, 0), c, 2.72, F0 + 2.88, 1.15, .20, O, O); [leaf_(s, f'pl{i}', S, c + sg * .68, 1.32, 2.35, F0, sg, 96 + 8 * i, th / 2 + .02, hp=90) for i, sg in enumerate((-1, 1))]
    # floors: everything below at one height, the court paved
    deck(s, 'fl', -X, X, -Y, Y, F0, lambda x, y: 'paveb' if abs(x) < XA and abs(y) < YA else FL, 7, 7, 'fixed', cx=(-XA, XA), cy=(-YA, YA)); ground(s, W, D, F0); st = (-X, -10.12, -5.6, -1.4); rs = (-X, -10.12, 1.0, 4.92); turn = lambda h: (-h[1], -h[0], -h[3], -h[2])
    for z, k, h in ((F1, 'g', st), (F2, 'r', rs)):
        for i, (a, e, c0, d) in enumerate(((-XR, XR, -YR, -YA), (-XR, XR, YA, YR), (-XR, -XA, -YA, YA), (XA, XR, -YA, YA))): flat(s, f'{k}a{i}', a, e, c0, d, z, 6 if i < 2 else 1, 1 if i < 2 else 4, beam='y' if i < 2 else 'x')
        for i, (a, e, c0, d) in enumerate(((-X - .1, X + .1, -Y - .1, -YR), (-X - .1, X + .1, YR, Y + .1), (-X - .1, -XR, -YR, YR), (XR, X + .1, -YR, YR))): deck(s, f'{k}b{i}', a, e, c0, d, z, FL, 8 if i < 2 else 1, 1 if i < 2 else 5, 'beam', (h if i == 2 else turn(h) if i == 3 else None), 'limein', 130, .16)
    for q in (0, 1):  # the same twice, turned half round
        with s.at(T(rz=180 * q), 'AB'[q]):
            A_ = dict(a=I, c=I, th=.34, step=2.3); V_ = lambda x, y: T(x, y, 0, rz=90)
            iwl(s, 'sl', T(-XR, -YR, 0), 2 * XR, F0, F1, [(XR - 5.0, 2.0, 2.5), (XR, 2.7, 2.85), (XR + 5.0, 2.0, 2.5)], th=.34, step=2.3, seed=2); [archtop(s, f'sa{i}', T(-XR, -YR, 0), x, w, F0 + h, r, .34, I, I) for i, (x, w, h, r) in enumerate(((XR - 5.0, 2.0, 2.5, .8), (XR, 2.7, 2.85, 1.15), (XR + 5.0, 2.0, 2.5, .8)))]
            iwl(s, 'wl', V_(-XR, -YR + .17), 2 * YR - .34, F0, F1, [(YR - .17 - 3.4, 1.6, 2.4), (YR - .17 + 3.8, 1.6, 2.4)], th=.34, step=2.3, seed=4); [archtop(s, f'wa{i}', V_(-XR, -YR + .17), YR - .17 + y, 1.6, F0 + 2.4, .7, .34, I, I) for i, y in enumerate((-3.4, 3.8))]
            iwl(s, 'p0', T(-X, -YR, 0), X - XR - .0, F0, F1, [(1.9, 1.1, 2.1)], th=.3, seed=6); iwl(s, 'p1', T(-X, .1, 0), X - XR - .17, F0, F1, [(2.45, 1.05, 2.1)], th=.3, seed=7); [(iwl(s, f'p2{i}', V_(x, -Y), Y - YR - .17, F0, F1, [(1.45, 1.1, 2.1)], th=.3, seed=8 + i)) for i, x in enumerate((-1.68, 1.68))]
            # upstairs a ring of rooms: every one leads into the next
            up0 = (F1 + .9, F1 + 1.8); wall(s, 'us', T(-XR, -YR, 0), 2 * XR, F1, F2, [(XR - 4.0, .7, *up0), (XR + 4.0, .7, *up0)], [(XR - 6.2, 1.05, 2.1), (XR, 1.05, 2.1), (XR + 6.2, 1.05, 2.1)], I, I, .3, 2.3, 1, None, (0, 0), None, 12, None, 'brick', {}, False, mpanel, CO); [(doorway(s, f'ud{i}', T(-XR, -YR, 0, rz=0), XR + x, 1.05, 2.1, F1, .3, leaves=1 if i != 1 else 0, open_=(100, 0), band=False)) for i, x in enumerate((-6.2, 0, 6.2))]
            wall(s, 'uw', V_(-XR, -YR + .15), 2 * YR - .3, F1, F2, [(YR - .15 - 3.6, .7, *up0), (YR - .15 + 1.6, .7, *up0)], [(YR - .15 - .85, 1.1, 2.1), (YR - .15 + 5.0, 1.05, 2.1)], I, I, .3, 2.3, 1, None, (0, 0), None, 14, None, 'brick', {}, False, mpanel, CO); [archtop(s, f'ue{i}', V_(-XR, -YR + .15), YR - .15 + y, w, F1 + 2.1, .4, .3, I, I) for i, (y, w) in enumerate(((-.85, 1.1), (5.0, 1.05)))]
            iwl(s, 'v0', T(-X, -YR, 0), X - XR, F1, F2, [(2.3, 1.05, 2.1)], th=.26, seed=16); iwl(s, 'v1', T(-X, .1, 0), X - XR - .15, F1, F2, [(2.5, 1.05, 2.1)], th=.26, seed=17); [iwl(s, f'v2{i}', V_(x, -Y), Y - YR - .15, F1, F2, [(1.5, 1.0, 2.1)], th=.26, seed=18 + i) for i, x in enumerate((-2.9, 2.9))]
            with s.at(T(0, 0, F0), 'c'): massive(s, 'st', -X + .70, st[2], 1.38, F1 - F0, 15, .28, 1.1, low=-.02, mat=I)
            with s.at(T(0, 0, F1), 'd'): massive(s, 'sr', -X + .70, rs[2], 1.38, F2 - F1, 14, .28, 1.0, low=-.02, mat=I)
            [para(s, f'ph{i}', M, 0, L, F2, .55, .22) for i, (M, L) in enumerate(((T(-10.0, rs[2] - .1, 0, rz=90), rs[3] - rs[2] + .1), (T(-X, rs[2] - .12, 0), 1.5)))]; para(s, 'pg', T(-10.0, st[2] - .1, 0, rz=90), 0, st[3] - st[2] + .1, F1, .75, .2); para(s, 'pf', T(-X, st[2] - .1, 0), 0, 1.5, F1, .75, .2)
            # the arches of the court, two storeys
            for z0, z1, sp, ri, k, bd in ((F0, F1, 1.72, .98, 'x', False), (F1, F2, 1.62, .84, 'y', True)):
                bays(s, k + 's', T(XA, -YA, 0, rz=180), 2 * XA, 4, z0, sp, ri, z1, band=bd, round_=bd, hp=230); bays(s, k + 'w', T(-XA, -YA, 0, rz=90), 2 * YA, 3, z0, sp, ri, z1, band=bd, round_=bd, ends=(0, 0))
            [para(s, 'q' + k, M, .2, L - .2, F1, .8, .2, mat=O) for k, M, L in (('s', T(XA, -YA, 0, rz=180), 2 * XA), ('w', T(-XA, -YA, 0, rz=90), 2 * YA))]; [para(s, 't' + k, M, 0 if k == 's' else .2, L - (0 if k == 's' else .2), F2, .42, .34, mat=O) for k, M, L in (('s', T(XA, -YA, 0, rz=180), 2 * XA), ('w', T(-XA, -YA, 0, rz=90), 2 * YA))]
            lyhty(s, 0, -5.8, F0 + 2.25, F1 - .3, 'l0'); lyhty(s, -6.75, 0, F0 + 2.25, F1 - .3, 'l1'); lyhty(s, -5.4, -8.6, F1 + 2.0, F2 - .16, 'l2'); lyhty(s, -9.3, 2.4 if q else -4.0, F0 + 2.2, F1 - .16, 'l3')
            # what stands in the rooms
            b = MB(); [sack(b, -10.9 + .52 * (i % 3), -9.6 + .42 * (i // 3), F0, i, .66, .23) for i in range(6)]; s.put(b, 'sa', 'panel', 'canvas', [box(-10.4, -9.4, F0 + .3, .75, .42, .32)], inner=True, hp=40); jars(s, 'ja', [(-3.1, -9.65, .25, .64, 'quarry'), (-2.5, -9.7, .2, .5, 'quarry'), (-3.7, -9.7, .22, .56, 'enamel')], F0); b = MB(); b.box((-6.4, -9.65, .42), (2.4, .62, .5), 'palmw', ch=.02); [b.box((-6.4 + k * .8, -9.65, .16), (.12, .5, .3), 'palmw', ch=0) for k in (-1, 0, 1)]; b.box((-6.4, -9.65, .70), (2.2, .46, .1), 'hay', ch=.04); s.put(b, 'kaukalo', 'panel', 'wood', [box(-6.4, -9.65, F0 + .3, 1.2, .31, .32)], inner=True, hp=60)
            jars(s, 'jb', [(-11.2, 6.6, .26, .7, 'quarry'), (-10.6, 6.65, .2, .52, 'quarry'), (-11.2, 6.0, .2, .5, 'quarry')], F0); chest(s, 'ch', -11.2, 3.0, F0, 90); rug(s, 'r0', -5.4, -8.5, F1, 1.6, 3.0, 90); divan(s, 'd0', -7.0, -3.7, -Y + .02, -Y + .68, F1, 2 + q); tray(s, 't0', -4.6, -8.55, F1); rug(s, 'r1', -9.4, -8.6, F1, 1.5, 2.4, 0, 'kilim2'); divan(s, 'd1', -X + .02, -X + .70, -9.4, -7.6, F1, 4 + q); chest(s, 'c1', -10.6, 6.75, F1, 0); shelf(s, 's1', T(0, YR - .13, 0), -9.6, F1 + 1.6, 1.2, 4, 3 + q); b = MB(); [pillow(b, .2 + i * .7, .75 + i * .7, -Y + .1, -Y + .62, F1, .14, seed=i, mat=m) for i, m in enumerate(('villar', 'villab'))]; s.put(b, 'cu', 'panel', 'canvas', [box(.8, -Y + .36, F1 + .07, .65, .28, .07)], ghost=True, hp=6)
    [para(s, f'pp{k}', o.F[k], 0, o.L[k], F2, .62, .34) for k in 'seno']; horns(s, 'h', [(sx * (W / 2 - .2), sy * (D / 2 - .2)) for sx in (-1, 1) for sy in (-1, 1)], F2 + .55, .7, .5); horns(s, 'hg', [(sg * 1.86, -D / 2 - .08) for sg in (-1, 1)], 5.36, .62, .42)
    s.mark('door', 0, -D / 2 - 1.8, 0); wide(False); return s
def stars(b, x, y, z, r, h, drum=.22, n=7):
    """Round pieces of glass in the dome, bright inside and out."""
    for ring_, (el, m) in enumerate(((28, n), (52, max(4, n - 2)), (74, 3))):
        for k in range(m):
            a = 2 * math.pi * (k + .5 * (ring_ % 2)) / m; e = rad(el)
            for rr, hh, up in ((r + .012, h + .012, 1), (r - .172, h - .14, -1)): P = Vector((x + rr * math.cos(e) * math.cos(a), y + rr * math.cos(e) * math.sin(a), z + drum + .04 * (up > 0) + hh * math.sin(e))); d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e) * r / h)).normalized() * up; q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); b.lathe([(.115, 0), (0, .012)], 'tahti', 6, Matrix.Translation(P) @ q)
def hammam():
    """Bath house: rooms under domes with stars of glass. Dim and warm, thick walls, a door on every side."""
    s = town('hammam'); s.sky = .6; W, D, th, F, Z = 13.0, 10.6, .55, .12, 3.15; o = Shell(s, W, D, th, 2.4); x0, x1, y0, y1 = inner(o); g = (F + 1.9, F + 2.35); K = dict(core=CO, make=mpanel); xm, ym = -.1, -.3
    o.storey(0, F, Z, O, I, {'s': [(4.6, .5, *g, {'open': 1})], 'e': [(2.6, .5, *g, {'open': 1})], 'o': [(-2.6, .5, *g, {'open': 1}), (2.6, .5, *g, {'open': 1})], 'n': [(3.4, .5, *g, {'open': 1})]}, {'s': [(-3.3, 1.3, 2.2)], 'n': [(-3.3, 1.15, 2.1)], 'e': [(-3.4, 1.15, 2.1)]}, 5, **K)
    doorway(s, 'ds', o.F['s'], o.u('s', -3.3), 1.3, 2.2, F, th); doorway(s, 'dn', o.F['n'], o.u('n', -3.3), 1.15, 2.1, F, th, leaves=1); doorway(s, 'de', o.F['e'], o.u('e', -3.4), 1.15, 2.1, F, th, leaves=1)
    V_ = T(xm, y0, 0, rz=90); iwl(s, 'm', V_, y1 - y0, F, Z, [(1.7, 1.15, 2.05), (7.4, 1.15, 2.05)], th=.4, seed=3); [archtop(s, f'ma{i}', V_, u, 1.15, F + 2.05, .42, .4, I, I) for i, u in enumerate((1.7, 7.4))]; H_ = T(x0, ym, 0); iwl(s, 'k', H_, xm - x0 - .2, F, Z, [(4.2, 1.15, 2.05)], th=.36, seed=5); archtop(s, 'ka', H_, 4.2, 1.15, F + 2.05, .42, .36, I, I)
    simpledeck(s, 'fl', o, F, 'paveb', 4, 3, kind='fixed'); ground(s, W, D, F); D_ = [((x0 + xm) / 2 - .1, (y0 + ym) / 2, 1.42, 1.25, 1.0), ((x0 + xm) / 2 - .1, (ym + y1) / 2, 1.42, 1.25, 1.0), ((xm + x1) / 2 + .1, .55, 2.25, 2.0, 1.62)]
    for i, (a, e, c, d) in enumerate(((x0 - .1, xm, y0 - .1, ym), (x0 - .1, xm, ym, y1 + .1), (xm, x1 + .1, y0 - .1, y1 + .1))): x, y, r, h, q = D_[i]; deck(s, f'r{i}', a, e, c, d, Z, FL, 3, 3, 'beam', (x - q, x + q, y - q, y + q), 'limein', 150, .2); dome(s, f'cu{i}', x, y, Z, r, h, .34, seg=6); b = MB(); stars(b, x, y, Z, r, h, .34, 6 if i < 2 else 9); s.put(b, f'cs{i}', 'window', 'glass', [box(x, y, Z + 1, r * .7, r * .7, .8)], ghost=True, hp=400); s.mark('lamp', x, y, Z + .3)
    [para(s, 'p' + k, o.F[k], 0, o.L[k], Z, .42, .34) for k in 'seno']; horns(s, 'h', [(sx * (W / 2 - .2), sy * (D / 2 - .2)) for sx in (-1, 1) for sy in (-1, 1)], Z + .36, .5, .4)
    b = MB(); cx, cy = D_[2][0], D_[2][1]; b.lathe([(1.30, -.05), (1.30, .40), (1.24, .46), (0, .46)], 'paveb', 8, T(cx, cy, F, rz=22.5), smooth=False); s.put(b, 'kivi', 'fixed', 'rock', [mbox(T(cx, cy, F + .2, rz=45 * k), (0, 0, 0), (1.2, .5, .26)) for k in range(4)])
    b = MB(); B = []  # basin along the wall, benches of masonry
    for a, e, c, d, h in ((x1 - 1.5, x1, y1 - 1.6, y1, .62),): [b.box(((p + q) / 2, (u + w) / 2, F + h / 2), (q - p, w - u, h), 'paveb', ch=.03, grain=0) for p, q, u, w in ((a, e, c, c + .22), (a, a + .22, c + .22, d))]; quad(b, [(a + .22, c + .22, F + h - .16), (e, c + .22, F + h - .16), (e, d, F + h - .16), (a + .22, d, F + h - .16)], 'glaze', None, None, .8); B.append(box((a + e) / 2, (c + d) / 2, F + h / 2, (e - a) / 2, (d - c) / 2, h / 2))
    for a, e, c, d in ((x0, x0 + .62, y0 + .1, ym - .3), (x0, x0 + .62, ym + .3, y1 - .1), (xm + .4, 4.4, y0, y0 + .6)): b.box(((a + e) / 2, (c + d) / 2, F + .22), (e - a, d - c, .44), I, ch=.04, grain=0); B.append(box((a + e) / 2, (c + d) / 2, F + .22, (e - a) / 2, (d - c) / 2, .22))
    s.put(b, 'penkit', 'fixed', 'brick', B); jars(s, 'ja', [(-.6, y1 - .4, .24, .6, 'enamel'), (-1.15, y1 - .35, .18, .46, 'enamel')], F); hangrug(s, 'k0', T(x0, 0, 0, rz=90), -2.4, F + 1.5, .9, 1.5, 'blue'); hangrug(s, 'k1', T(xm - .2, 0, 0, rz=-90), 1.7, F + 1.5, .9, 1.5, 'red'); [lyhty(s, x, y, F + 2.1, Z + .3, f'lamp{i}') for i, (x, y) in enumerate(((D_[0][0], D_[0][1]), (D_[1][0], D_[1][1])))]; s.mark('door', -3.3, -D / 2 - 1.5, 0); return s
def bab():
    """Gatehouse of the town: two square towers, a high arch between them, over it a room that looks both ways; a stair on either side goes up inside the wall."""
    s = town('bab'); W, D, th, H, Z = 10.0, 5.0, .5, 4.5, 7.2; h = D / 2; ow, oh, ri = 3.3, 3.7, 1.45; S, N = T(-W / 2, -h + .3, 0), T(W / 2, h - .3, 0, rz=180); hole = [(W / 2 - ow / 2, W / 2 + ow / 2, -.5, oh)]
    for k, M in (('s', S), ('n', N)):
        for i, (a, e) in enumerate(((0, 1.6), (1.6, W / 2 - ow / 2 + .1), (W / 2 - ow / 2 + .1, W / 2), (W / 2, W / 2 + ow / 2 - .1), (W / 2 + ow / 2 - .1, W - 1.6), (W - 1.6, W))): mpanel(s, f'{k}{i}', M, a, e, -.5, H, hole, O, O, .6, seed=i * 3 + (k == 'n'), mat='brick', hp=420, ends=(i == 0, i == 5), core=CO)
        archtop(s, k + 'a', M, W / 2, ow, oh, ri, .6, O, O); b = MB(); border(b, M, W / 2, ow, 0, oh, -.3, .22, arch=ri); [b.box((W / 2, -.315, z), (W - .1, .03, .1), 'limeb', ch=0, M=M) for z in (4.05, 4.42)]; [ba(b, 'tiles', (W / 2 + (q - 3.5) * .5, -.318, 4.235), .24, .24, M) for q in range(8)]; s.put(b, k + 'b', 'window', 'wood', [mbox(M, (W / 2, -.3, 2), (ow / 2, .04, 2))], ghost=True, hp=60)
    for sg in (-1, 1):  # the sides of the passage, and the ends
        xi = sg * (ow / 2 + .25); M = T(xi, -h + .6, 0, rz=90); mpanel(s, f'i{sg}', M, 0, D - 1.2, -.5, H - .02, [], O if sg < 0 else I, I if sg < 0 else O, .5, seed=5 + sg, mat='brick', hp=420, core=CO); M = T(sg * W / 2, -h, 0, rz=90) if sg > 0 else T(-W / 2, h, 0, rz=270); mpanel(s, f'e{sg}', M @ T(0, .25, 0), .6, D - .6, -.5, H, [], O, I, .5, seed=8 + sg, mat='brick', hp=420, core=CO); b = MB(); b.box((sg * (ow / 2 - .28), 0, .22), (.5, 3.2, .44), O, ch=.05, grain=0); s.put(b, f'pe{sg}', 'fixed', 'brick', [box(sg * (ow / 2 - .28), 0, .22, .25, 1.6, .22)])
    flat(s, 'fl', -W / 2 + .1, W / 2 - .1, -h + .1, h - .1, H, 4, 2, beam='y'); u = Shell(s, W - .3, D - .3, .4, 2.3); gu = (H + .8, H + 1.8)
    wu = {'s': [(x, .75, *gu, {'open': 1}) for x in (-3.4, -1.15, 1.15, 3.4)], 'n': [(-1.2, .75, *gu, {'open': 1}), (1.2, .75, *gu, {'open': 1})], 'e': [(0, .7, *gu, {'open': 1})], 'o': [(0, .7, *gu, {'open': 1})]}; u.storey(1, H, Z, O, I, wu, {'n': [(-3.6, 1.1, 2.1), (3.6, 1.1, 2.1)]}, 9, core=CO, make=mpanel); [win(s, f'w{k}{i}', u.F[k], u.u(k, q[0]), q[1], *gu, .4, shut=(152, 118 + 20 * (i % 2)), grille=False) for k in wu for i, q in enumerate(wu[k])]; [doorway(s, f'd{i}', u.F['n'], u.u('n', x), 1.1, 2.1, H, .4, leaves=1, open_=(96, 0)) for i, x in enumerate((-3.6, 3.6))]
    x0, x1, y0, y1 = inner(u); flat(s, 'r', x0 - .1, x1 + .1, y0 - .1, y1 + .1, Z, 3, 2, beam='y', ends=(.45, .45)); [para(s, 'p' + k, u.F[k], 0, u.L[k], Z, .55, .3) for k in 'seno']; horns(s, 'h', [(x, sy * (h - .3)) for x in (-W / 2 + .35, -2.4, 0, 2.4, W / 2 - .35) for sy in (-1, 1)], Z + .48, .6, .44)
    for sg in (-1, 1):  # stairs along the inside of the town wall
        with s.at(T(rz=90 * sg), 'l' if sg < 0 else 'r'): massive(s, 'st', sg * (h + .62), -9.55, 1.24, H, 20, .27, 1.3)
    [para(s, f'ps{i}', T(a, h + 1.14, 0), 0, 1.3, H, .8, .2) for i, a in enumerate((-4.15 - .0, 2.85))]
    lyhty(s, 0, 0, 3.0, H - .3, 'l0'); lyhty(s, 0, 0, H + 1.95, Z - .3, 'l1'); rug(s, 'r0', 0, .2, H, 1.5, 2.8, 90); chest(s, 'ch', 0, y1 - .32, H); s.mark('door', 0, -h - 2, 0); return s
def street(name, seed, open_):
    """Six metres of market street: shops on both sides, a vault over the lane with gaps for the light. open_: side of the shop that is a way through."""
    s = town(name); s.sky = .62; L, a, d, Z, R, F, th = 6.0, 2.0, 2.35, 2.75, 1.35, .10, .36; h = L / 2; xo = a + d
    for sg in (-1, 1):
        k = 'v' if sg < 0 else 'o'  # wall towards the lane: two wide arches
        Q = T(-a, -h, 0, rz=90) if sg < 0 else T(a, h, 0, rz=270); bays(s, k, Q, L, 2, F, 1.45, .95, Z + .02, w=.5, th=.4, out=O, inn=I, band=True, hp=240); through = sg == open_; bk = T(-xo, h, 0, rz=270) if sg < 0 else T(xo, -h, 0, rz=90); doors = [((1.5 if (seed + sg) % 2 else 4.5), 1.3, 2.15)] if through else []; wall(s, k + 'b', bk @ T(0, .18, 0), L, F - .5, Z, [((4.5 if not through or doors[0][0] < 3 else 1.5), .5, F + 1.5, F + 2.0)], [(q[0], q[1], q[2] + .5) for q in doors], O, I, th, 2.0, 1, None, (0, 0), None, seed + sg, None, 'brick', {}, False, mpanel, CO)
        if through: doorway(s, k + 'd', bk @ T(0, .18, 0), doors[0][0], 1.3, 2.15, F, th, leaves=1, open_=(104, 0))
        for e in (-1, 1): M_ = T(sg * (a + .2 + (d - .2) / 2), e * (h - .13), 0); mpanel(s, f'{k}s{e}', M_ @ T(-(d - .62) / 2, 0, 0), 0, d - .62, F, Z, [] if seed % 2 else [((d - .62) / 2 - .5, (d - .62) / 2 + .5, F, F + 2.05)], I, I, .26, seed=seed + e, mat='brick', hp=110, core=CO)
        flat(s, k + 'r', *sorted((sg * (a - .2), sg * (xo + .02))), -h, h, Z + .16, 1, 3, beam='x', skip=True); para(s, k + 'e', bk @ T(0, .16, 0), 0, L, Z + .16, .38, .28)
    for j, (y0, y1) in enumerate(((-h, -h + 1.55), (-h + 2.35, h - 2.35), (h - 1.55, h))):
        barrel(s, f'k{j}', -a, a, y0, y1, Z, R, .2, 1)
    for y in (-h + 1.95, h - 1.95): b = MB(); [b.tube([(-a + .1, y + e * .3, Z + .1), (a - .1, y + e * .3, Z + .1)], .05, 'palmlog', 6) for e in (-1, 1)]; s.put(b, f'ta{y:.0f}', 'beam', 'wood', [box(0, y + e * .3, Z + .1, a - .1, .05, .05) for e in (-1, 1)], hp=70)
    deck(s, 'fl', -xo, xo, -h, h, F, lambda x, y: 'paveb' if abs(x) < a - .1 else FL, 4, 2, 'fixed', cx=(-a, a)); q = random.Random(seed); b = MB(); B = [foot(b, -xo - .02, xo + .02, -h, h, F, CO, out=.02, deep=.8, ledge=.04)]; s.put(b, 'base', 'fixed', 'rock', B); KS = ('orangef', 's0', 's1', 's2', 's3')
    n = 0
    for sg in (-1, 1):
        for y in (-1.5, 1.5):
            if sg == open_ and (y < 0) == ((seed + sg) % 2 == (1 if sg > 0 else 0)): continue
            b = MB(); x = sg * (a + .62); b.box((x, y, F + .34), (.62, 1.7, .06), 'palmw', ch=.01); [b.box((x, y + e * .72, F + .16), (.5, .07, .32), 'palmw', ch=0) for e in (-1, 1)]; [kori(b, x + .02 * i, y - .56 + i * .56, F + .37, .25, .18, KS[(n + i) % 5]) for i in range(3)]; s.put(b, f'my{n}', 'panel', 'wood', [box(x, y, F + .28, .31, .85, .28)], hp=20); W_ = T(sg * (xo - .02), 0, 0, rz=-90 * sg); n += 1
            if n % 3 == 1: hangrug(s, f'kh{n}', W_, -sg * y if sg > 0 else y, F + 1.4, 1.0, 1.9, 'kilim' if n % 2 else 'kilim2')
            elif n % 3 == 2: shelf(s, f'hy{n}', W_, -sg * y if sg > 0 else y, F + 1.6, 1.3, 5, n)
            else: jars(s, f'ja{n}', [(sg * (xo - .35), y - .4, .24, .62, 'quarry'), (sg * (xo - .33), y + .15, .19, .48, 'quarry'), (sg * (xo - .32), y + .6, .16, .4, 'enamel')], F)
    [lyhty(s, 0, y, F + 2.35, Z + R - .25, f'l{i}') for i, y in enumerate((-2.2, 2.2))]; s.mark('door', 0, -h - 1.2, 0); return s
def katettu_a(): return street('katettu_a', 3, 1)
def katettu_b(): return street('katettu_b', 4, -1)
def townwall(name, L, H=4.3, low=None, seed=0):
    """Town wall: thick at the foot, rounded teeth on top. low: a stretch that has fallen (from, to, height)."""
    s = Set(name); s.sky = .9; th = .9; n = round(L / 2); M = T(-L / 2, 0, 0); f = lambda x: H + .05 * nz(x + seed, 2)
    if low: f = lambda x: H - (H - low[2]) * min(1, max(0, 1 - max(low[0] - x, x - low[1], 0) / 1.3)) + .16 * nz(x * 2.1 + seed, 3) * (1 if low[0] - 1.4 < x < low[1] + 1.4 else .2)
    for i in range(n):
        a, e = L * i / n, L * (i + 1) / n; mpanel(s, f'w{i}', M, a, e, -.6, f, [], O, O, th, seed=seed + i * 3, mat='brick', hp=330, ends=(i == 0, i == n - 1), core=CO); x = (a + e) / 2
        for sg in (-1, 1): b = MB(); y = sg * th / 2; P = [(a, y, .95 if f(x) > 2 else .5), (e, y, .95 if f(x) > 2 else .5), (e, y + sg * .22, -.5), (a, y + sg * .22, -.5)]; quad(b, P if sg > 0 else P[::-1], CO, M, cell=1.0); s.put(b, f'w{i}', 'wall', 'brick', ())
        if f(x) > H - .3:
            for k, u in enumerate((a + .5, a + 1.5)): b = MB(); b.box((u, 0, f(u) + .22), (.62, .52, .5), O, ch=.09, grain=0, M=M); s.put(b, f't{i}{k}', 'wall', 'brick', [mbox(M, (u, 0, f(u) + .22), (.31, .26, .25))], hp=70)
    if low:
        q = random.Random(seed); b = MB(); B = []
        for k in range(16): x = (low[0] + low[1]) / 2 - L / 2 + q.uniform(-1.9, 1.9); y = q.choice((-1, 1)) * q.uniform(.5, 1.7); w = q.uniform(.18, .5); b.box((x, y, w * .22), (w * 1.3, w, w * .7), CO if k % 3 else O, (q.uniform(-20, 20), q.uniform(-20, 20), q.uniform(0, 90)), ch=.03, grain=0)
        s.put(b, 'rau', 'fixed', 'brick', [box((low[0] + low[1]) / 2 - L / 2, 0, .02, .1, .1, .02)], ghost=True)
    return s
def kaupunkimuuri_a(): return townwall('kaupunkimuuri_a', 8.0)
def kaupunkimuuri_b(): return townwall('kaupunkimuuri_b', 4.0, seed=5)
def kaupunkimuuri_c(): return townwall('kaupunkimuuri_c', 8.0, low=(2.6, 5.4, .30), seed=9)
def kaupunkitorni():
    """Corner tower of the town wall, solid, with teeth."""
    s = Set('kaupunkitorni'); s.sky = .9; H = 5.9; b = MB(); R = lambda z: 2.0 - .30 * z / H; P = [[(math.copysign(abs(math.cos(a)) ** .42, math.cos(a)) * R(z), math.copysign(abs(math.sin(a)) ** .42, math.sin(a)) * R(z), z) for a in np.linspace(0, 2 * math.pi, 21)[:-1]] for z in (-.6, .9, 2.4, 3.9, 5.2, H)]; b.loft([r for r in P[:2]], CO, True, False); b.loft(P[1:], O, True, True); s.put(b, 't', 'fixed', 'brick', [box(0, 0, H / 2 - .3, 1.75, 1.75, H / 2 + .3)]); horns(s, 'h', [(x * 1.38, y * 1.38) for x, y in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))], H - .04, .62, .5); return s
def varit():
    """Vats of the dyers: round basins built together, full of colour."""
    s = Set('varit'); s.sky = .95; b = MB(); C_ = ('vatr', 'vati', 'vaty', 'vatg', 'vati', 'glaze', 'vatr', 'vaty'); q = random.Random(4); b.box((0, 0, .24), (6.3, 3.2, .60), O, ch=.08, grain=0)
    for i in range(8): x, y = -2.34 + (i % 4) * 1.56, -.78 + (i // 4) * 1.56; b.lathe([(.74, .40), (.76, .70), (.70, .77), (.60, .77), (.56, .70), (.56, .42)], O, 14, T(x, y, 0)); b.lathe([(.57, .60), (0, .60)], C_[i], 12, T(x, y, 0)); quad(b, [(x + .2, y - .775 + .001, .3), (x + .42, y - .755, .3), (x + .42, y - .70, .75), (x + .2, y - .735, .75)], C_[i], None, None, 9) if i % 3 == 0 else None
    s.put(b, 'a', 'fixed', 'brick', [box(0, 0, .3, 3.15, 1.6, .42)]); b = MB(); [b.tube([(x, y, .4), (x + .5, y + .2, 1.5)], .025, 'palmw', 5) for x, y in ((-2.4, .8), (.8, -.8))]; s.put(b, 'kepit', 'window', 'wood', [box(0, 0, 1.2, .1, .1, .2)], ghost=True, hp=10); return s
def cloths(name, K, L):
    """Lengths of dyed cloth hung up to dry between poles."""
    s = Set(name); s.sky = .95; n = len(K); b = MB(); H = 3.1; X = [-L / 2 + L * i / 2 for i in range(3)]; [b.tube([(x, 0, -.4), (x, 0, H + .1)], .055, 'palmw', 7) for x in X]; b.tube([(-L / 2 - .1, 0, H), (L / 2 + .1, 0, H)], .035, 'palmw', 6); s.put(b, 'p', 'beam', 'wood', [box(x, 0, H / 2, .055, .055, H / 2) for x in X], hp=60); w = (L - .3) / n
    for i, k in enumerate(K):
        x = -L / 2 + .15 + w * (i + .5); b = MB(); m, r = 4, 6; h = 2.35 + .2 * ((i * 7) % 3 - 1); v = [(x - w * .46 + w * .92 * a / m, .05 * math.sin(a * 1.9 + i) * (c / r) + .03 * math.sin(c * 1.3 + a), H - .02 - h * c / r + .05 * math.sin(a * 1.4 + i) * (c == r)) for c in range(r + 1) for a in range(m + 1)]; f = [(c * (m + 1) + a, c * (m + 1) + a + 1, (c + 1) * (m + 1) + a + 1, (c + 1) * (m + 1) + a) for c in range(r) for a in range(m)]; U = lambda F_: [[(v[g][0], v[g][2]) for g in q] for q in F_]; g_ = [q[::-1] for q in f]; b.add([(p[0], p[1] - .006, p[2]) for p in v], g_, U(g_), k, True); b.add([(p[0], p[1] + .006, p[2]) for p in v], f, U(f), k, True); s.put(b, f'k{i}', 'window', 'canvas', [box(x, 0, H - h / 2, w * .46, .05, h / 2)], ghost=True, hp=9)
    return s
def kankaat_a(): return cloths('kankaat_a', ('dyer', 'dyey', 'dyei'), 4.6)
def kankaat_b(): return cloths('kankaat_b', ('dyei', 'linen', 'dyeg', 'dyer'), 6.0)
def riad():
    """Through-house: a hall with a door to the lane on either side, a room beside it; upstairs half of it a room, half a terrace with a cloth over it, reached by the stairs outside."""
    s = town('riad'); W, D, th, F, Z, Z2 = 9.0, 8.0, .45, .15, 3.05, 5.85; o = Shell(s, W, D, th, 2.3); x0, x1, y0, y1 = inner(o); g = (F + .95, F + 1.95); K = dict(core=CO, make=mpanel)
    w = {'s': [(-3.0, .8, *g, {'open': 1}), (3.0, .8, *g, {'open': 1})], 'n': [(-3.0, .8, *g, {'open': 1}), (2.9, .8, *g, {'open': 1})], 'o': [(1.9, .8, *g, {'open': 1})]}; d = {'s': [(0, 1.35, 2.3)], 'n': [(0, 1.35, 2.3)]}; o.storey(0, F, Z, O, I, w, d, 13, **K)
    [win(s, f'w{k}{i}', o.F[k], o.u(k, q[0]), q[1], *g, th, grille=k == 'n') for k in w for i, q in enumerate(w[k])]; [doorway(s, 'd' + k, o.F[k], o.u(k, 0), 1.35, 2.3, F, th, leaves=2 if k == 's' else 1) for k in 'sn']
    for i, x in enumerate((-1.15, 1.15)): V_ = T(x, y0, 0, rz=90); u = (2.2, 5.0)[i]; iwl(s, f'i{i}', V_, y1 - y0, F, Z, [(u, 1.3, 2.15)], th=.3, seed=6 + i, step=2.3); archtop(s, f'ia{i}', V_, u, 1.3, F + 2.15, .45, .3, I, I)
    simpledeck(s, 'fl', o, F, FL, 3, 2, kind='fixed'); ground(s, W, D, F); flat(s, 'r', x0 - .1, x1 + .1, y0 - .1, y1 + .1, Z, 4, 3, ends=(.4, .4)); u = Shell(s, W, 4.3, .4, 2.3); gu = (Z + .85, Z + 1.95)
    with s.at(T(0, D / 2 - 2.15, 0), 'u'):
        wu = {'n': [(-2.6, .8, *gu, {'open': 1}), (0, .8, *gu, {'open': 1}), (2.6, .8, *gu, {'open': 1})], 'o': [(0, .8, *gu, {'open': 1})], 'e': [(0, .8, *gu, {'open': 1})], 's': [(0, .9, *gu, {'open': 1})]}; u.storey(1, Z, Z2, O, I, wu, {'s': [(-2.7, 1.1, 2.1), (2.7, 1.1, 2.1)]}, 15, **K); [win(s, f'w{k}{i}', u.F[k], u.u(k, q[0]), q[1], *gu, .4) for k in wu for i, q in enumerate(wu[k])]; [doorway(s, f'd{i}', u.F['s'], u.u('s', x), 1.1, 2.1, Z, .4, leaves=1) for i, x in enumerate((-2.7, 2.7))]
        a, e, c, f = inner(u); flat(s, 'r', a - .08, e + .08, c - .08, f + .08, Z2, 3, 2, beam='y', ends=(.4, .4)); [para(s, 'p' + k, u.F[k], 0, u.L[k], Z2, .5, .28) for k in 'seno']; horns(s, 'h', [(sx * (W / 2 - .17), sy * 1.98) for sx in (-1, 1) for sy in (-1, 1)], Z2 + .45); rug(s, 'ru', -2.2, 0, Z, 1.6, 3.0, 90, 'kilim2'); divan(s, 'dv', a + .02, a + .7, -1.6, 1.4, Z, 3); tray(s, 'tr', -2.4, .2, Z); chest(s, 'ch', 3.0, f - .32, Z); lyhty(s, 0, 0, Z + 2.0, Z2 - .3)
    ys = 3.75; n = 15; R = .27; massive(s, 'st', W / 2 + .75, -ys, 1.5, Z, n, R, 1.5); q = -ys + n * R; E = o.F['e']; para(s, 'e0', E, 0, q + D / 2 + .05, Z, .8, .3); para(s, 'e1', E, q + 1.45 + D / 2, D / 2 + 3.7 - D / 2 + .0, Z, .8, .3) if q + 1.45 < -.3 else None; para(s, 'ps', o.F['s'], 0, W, Z, .8, .3); para(s, 'po', o.F['o'], D / 2 - .3, D, Z, .8, .3); horns(s, 'h', [(sx * (W / 2 - .17), -D / 2 + .17) for sx in (-1, 1)], Z + .75)
    b = MB(); P = [(-3.9, -3.5), (.9, -3.5), (-3.9, -.45), (.9, -.45)]; [b.tube([(x, y, Z), (x, y, Z + 2.25)], .045, 'palmw', 6) for x, y in P]; m, r = 6, 4; v = [(-4.0 + 5.0 * i / m, -3.65 + 3.35 * j / r, Z + 2.24 - .28 * math.sin(math.pi * i / m) * math.sin(math.pi * j / r)) for j in range(r + 1) for i in range(m + 1)]; f = [(j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i) for j in range(r) for i in range(m)]; U = lambda Q: [[(v[k][0], v[k][1]) for k in t] for t in Q]; b.add(v, f, U(f), 'dyey', True); g_ = [t[::-1] for t in f]; b.add([(p[0], p[1], p[2] - .012) for p in v], g_, U(g_), 'dyey', True); s.put(b, 'katos', 'beam', 'wood', [box(x, y, Z + 1.1, .05, .05, 1.1) for x, y in P], hp=30)
    rug(s, 'rt', -1.6, -2.0, Z, 1.5, 3.0, 90, 'kilim'); b = MB(); [pillow(b, x - .3, x + .3, y - .3, y + .3, Z, .14, seed=i, mat=m) for i, (x, y, m) in enumerate(((-3.2, -2.9, 'villab'), (-2.5, -3.1, 'villar')))]; s.put(b, 'cu', 'panel', 'canvas', [box(-2.85, -3.0, Z + .07, .65, .35, .07)], ghost=True, hp=6); jars(s, 'jt', [(3.7, -3.4, .22, .55, 'quarry')], Z)
    lyhty(s, 0, 0, F + 2.0, Z - .3, 'l0'); rug(s, 'r0', 0, .3, F, 1.3, 3.4, 0); divan(s, 'd0', x0 + .02, x0 + .72, -1.4, 3.2, F, 2); tray(s, 't0', -2.9, .9, F); shelf(s, 's0', T(x1, 0, 0, rz=-90), 1.6, F + 1.6, 1.4, 5, 4); jars(s, 'ja', [(x1 - .35, 3.1, .24, .62, 'quarry'), (x1 - .9, 3.2, .2, .5, 'quarry'), (x1 - .35, -3.1, .22, .55, 'enamel')], F); s.mark('door', 0, -D / 2 - 1.4, 0); return s
def shutdoor(s, id, M, x, w, h, th, pic='door'):
    """Closed door under a blind arch, on a closed house."""
    b = MB(); border(b, M, x, w, 0, h, -th / 2, .14, arch=.4); s.put(b, id + 'b', 'window', 'wood', [mbox(M, (x, -th / 2, h * .5), (w / 2, .03, h * .5))], ghost=True, hp=30); b = MB(); [ba(b, pic, (x + sg * w / 4, -th / 2 - .02, h / 2 + .02), w / 2 - .02, h, M @ T(0, 0, 0)) for sg in (-1, 1)]; b.box((x, -th / 2 - .012, h / 2), (w, .02, h), 'bluewood', ch=0, M=M); b.box((x, -th / 2 - .05, .02), (w + .3, .3, .12), 'paveb', ch=.02, grain=0, M=M); s.put(b, id, 'panel', 'wood', [mbox(M, (x, -th / 2 - .01, h / 2), (w / 2, .02, h / 2))], hp=60, ghost=True)
def closed(name, W, D, H, doors, wins, seed, up=None):
    """Closed house for the rows between the open ones: walls, blue doors and shutters, a flat roof with a rim. up: (x0, x1, height) of a second storey over part of it."""
    s = Set(name); s.sky = .82; F = sides(W, D); L = (W, D, W, D); b = MB(); solid = [box(0, 0, H / 2 - .3, W / 2 - .1, D / 2 - .1, H / 2 + .28)]
    for k in range(4): n = max(1, round(L[k] / 2.6)); [mpanel(s, f'{"seno"[k]}{i}', F[k], L[k] * i / n, L[k] * (i + 1) / n, -.7, H, [], O, O, .3, seed=seed + k * 7 + i, mat='brick', hp=400, core=CO) for i in range(n)]
    quad(b, [(-W / 2 + .1, -D / 2 + .1, H), (W / 2 - .1, -D / 2 + .1, H), (W / 2 - .1, D / 2 - .1, H), (-W / 2 + .1, D / 2 - .1, H)], FL, None, None, 1.6); s.put(b, 'ydin', 'fixed', 'rock', solid)
    for i, (k, x) in enumerate(doors): shutdoor(s, f'd{i}', F['seno'.index(k)], x, 1.15, 2.1, .3)
    for i, (k, x, z) in enumerate(wins):
        M = F['seno'.index(k)]; b = MB(); border(b, M, x, .8, z, z + 1.0, -.15, .09); [b.box((x + sg * .2, -.17, z + .5), (.38, .035, .96), 'bluewood', ch=.006, M=M) for sg in (-1, 1)]; [b.box((x + sg * .2, -.19, z + h), (.34, .012, .05), 'bluewood', ch=0, M=M) for sg in (-1, 1) for h in (.16, .84)]; s.put(b, f'w{i}', 'window', 'wood', [mbox(M, (x, -.17, z + .5), (.4, .03, .5))], ghost=True, hp=30)
    if up:
        a, e, Z = up; G = [T(a, -D / 2, 0), T(e, -D / 2, 0, rz=90), T(e, D / 2, 0, rz=180), T(a, D / 2, 0, rz=270)]; l = (e - a, D, e - a, D)
        for k in range(4): n = max(1, round(l[k] / 2.6)); [mpanel(s, f'u{"seno"[k]}{i}', G[k], l[k] * i / n, l[k] * (i + 1) / n, H, Z, [], O, O, .3, seed=seed + 40 + k * 7 + i, mat='brick', hp=300, core=CO) for i in range(n)]
        b = MB(); quad(b, [(a + .1, -D / 2 + .1, Z), (e - .1, -D / 2 + .1, Z), (e - .1, D / 2 - .1, Z), (a + .1, D / 2 - .1, Z)], FL, None, None, 1.6); s.put(b, 'ydinu', 'fixed', 'rock', [box((a + e) / 2, 0, (H + Z) / 2, (e - a) / 2 - .1, D / 2 - .1, (Z - H) / 2)]); [para(s, 'q' + 'seno'[k], G[k], 0, l[k], Z, .45, .28) for k in range(4)]; horns(s, 'hu', [(x, y * (D / 2 - .17)) for x in (a + .17, e - .17) for y in (-1, 1)], Z + .4, .42, .34)
        for i, (k, t) in enumerate((('s', .5), ('n', .5))): M = G['seno'.index(k)]; x = l['seno'.index(k)] * t; b = MB(); border(b, M, x, .8, H + .9, H + 1.9, -.15, .09); [b.box((x + sg * .2, -.17, H + 1.4), (.38, .035, .96), 'bluewood', ch=.006, M=M) for sg in (-1, 1)]; s.put(b, f'uw{i}', 'window', 'wood', [mbox(M, (x, -.17, H + 1.4), (.4, .03, .5))], ghost=True, hp=30)
    for k in range(4):
        t0, t1 = 0, L[k]
        if up and up[0] <= -W / 2 + .01:
            if k == 0: t0 = up[1] + W / 2
            elif k == 2: t1 = W / 2 - up[1]
            elif k == 3: continue
        para(s, 'p' + 'seno'[k], F[k], t0, t1, H, .5, .28)
    horns(s, 'h', [(x, y * (D / 2 - .17)) for x in ((W / 2 - .17,) if up else (-W / 2 + .17, W / 2 - .17)) for y in (-1, 1)], H + .45, .42, .34); return s
def kortteli_a(): return closed('kortteli_a', 9.4, 8.0, 3.2, (('s', 6.6), ('n', 2.4)), (('s', 2.2, 1.0), ('s', 8.5, 1.1), ('e', 4.0, 1.0), ('n', 6.4, 1.0), ('o', 5.6, 1.0)), 3, (-4.7, .6, 5.9))
def kortteli_b(): return closed('kortteli_b', 7.4, 6.6, 3.5, (('s', 3.7), ('e', 1.7)), (('s', 1.4, 1.1), ('s', 6.0, 1.1), ('n', 3.7, 1.2), ('o', 3.3, 1.2)), 21)
def kortteli_c(): return closed('kortteli_c', 12.0, 7.0, 3.1, (('s', 2.4), ('s', 9.8), ('n', 6.0)), (('s', 6.1, 1.0), ('n', 2.4, 1.0), ('n', 9.6, 1.0), ('e', 3.4, 1.0), ('o', 3.4, 1.0)), 33, (-6.0, -.4, 5.7))
def sabat():
    """Room that bridges a lane: one goes under it through a low vault."""
    s = Set('sabat'); s.sky = .6; W, D, ow, oh, ri, Z, H = 5.0, 4.4, 2.6, 2.05, .85, 3.1, 5.6; S, N = T(-W / 2, -D / 2 + .2, 0), T(W / 2, D / 2 - .2, 0, rz=180); hole = [(W / 2 - ow / 2, W / 2 + ow / 2, -.7, oh)]
    for k, M in (('s', S), ('n', N)):
        for i in range(2): mpanel(s, f'{k}{i}', M, W / 2 * i, W / 2 * (i + 1), -.7, H, hole, O, O, .4, seed=i * 3 + (k == 'n'), mat='brick', hp=420, core=CO)
        archtop(s, k + 'a', M, W / 2, ow, oh, ri, .4, O, O); b = MB(); border(b, M, W / 2, ow, 0, oh, -.2, .16, arch=ri); s.put(b, k + 'b', 'window', 'wood', [mbox(M, (W / 2, -.2, 1), (ow / 2, .04, 1))], ghost=True, hp=60); b = MB(); border(b, M, W / 2, .8, 3.7, 4.8, -.2, .1, arch=.3); [b.box((W / 2 + sg * .2, -.21, 4.25), (.38, .04, 1.06), 'bluewood', ch=.006, M=M) for sg in (-1, 1)]; s.put(b, k + 'w', 'window', 'wood', [mbox(M, (W / 2, -.2, 4.2), (.4, .04, .6))], ghost=True, hp=30)
    for sg in (-1, 1): x = sg * (ow / 2 + .2); M = T(x, -D / 2 + .4, 0, rz=90); mpanel(s, f'i{sg}', M, 0, D - .8, -.7, oh + .12, [], O if sg < 0 else I, I if sg < 0 else O, .4, seed=5 + sg, mat='brick', hp=420, core=CO); M = T(sg * W / 2, -D / 2, 0, rz=90) if sg > 0 else T(-W / 2, D / 2, 0, rz=270); mpanel(s, f'e{sg}', M @ T(0, .15, 0), .4, D - .4, -.7, H, [], O, I, .3, seed=8 + sg, mat='brick', hp=420, core=CO)
    barrel(s, 'k', -ow / 2 - .1, ow / 2 + .1, -D / 2 + .38, D / 2 - .38, oh, ri + .05, .2, 2, mat=I); b = MB(); quad(b, [(-W / 2 + .1, -D / 2 + .1, H - .02), (W / 2 - .1, -D / 2 + .1, H - .02), (W / 2 - .1, D / 2 - .1, H - .02), (-W / 2 + .1, D / 2 - .1, H - .02)], FL, None, None, 1.6); s.put(b, 'katto', 'fixed', 'rock', [box(0, 0, (H + Z) / 2 + .04, W / 2 - .3, D / 2 - .3, (H - Z) / 2 - .06)]); [para(s, 'p' + k, F, 0, L, H, .42, .28) for k, F, L in zip('seno', sides(W, D), (W, D, W, D))]; lyhty(s, 0, 0, 2.05, oh + ri, 'l'); return s
RO, OP = 'roman', 'opusw'
def pier(b, x, H, w=1.5, d=1.9, seed=0, broken=False):
    """Pier of big blocks with a foot and a moulding. Returns its boxes."""
    b.box((x, 0, -.1), (w + .5, d + .5, 1.2), RO, ch=.04, grain=0); q = random.Random(seed); z = .5; k = 0
    while z < H - .05:
        h = min(.92, H - z); t = 1 - .012 * k; dx, dy = q.uniform(-.02, .02), q.uniform(-.02, .02)
        for sg in (-1, 1): e = w * t / 2 * (1 + (.12 if (k % 2) else -.12) * sg); b.box((x + dx + sg * w * t / 2 - sg * e / 2, dy, z + h / 2), (e - .012, d * t, h - .012), RO, ch=.035, grain=0) if not (broken and z + h > H - .2 and sg > 0) else None
        z += h; k += 1
    return [box(x, 0, .0, w / 2 + .22, d / 2 + .22, .5), box(x, 0, H / 2, w / 2 - .01, d / 2 - .01, H / 2)]
def arch_(b, x, S, H, r, d=1.5, frm=0, to=14):
    """Ring of wedge stones over an opening, wall on top of it up to H."""
    n = 14
    for i in range(frm, to):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n; P = [(x - math.cos(a) * R, S + math.sin(a) * R) for a, R in ((a0, r), (a1, r), (a1, r + .72), (a0, r + .72))]; f = [(p[0], -d / 2 - .03, p[1]) for p in P]; g = [(p[0], d / 2 + .03, p[1]) for p in P]; m = [(p[0] - x, p[1]) for p in P]; quad(b, f, RO, None, m, 9); quad(b, g[::-1], RO, None, m[::-1], 9); quad(b, [f[0], g[0], g[1], f[1]], RO, None, [(0, 0), (d, 0), (d, .5), (0, .5)], 9); quad(b, [f[2], g[2], g[3], f[3]], RO, None, [(0, 0), (d, 0), (d, .5), (0, .5)], 9)
        if i in (frm, to - 1): quad(b, ([f[3], g[3], g[0], f[0]] if i == frm else [f[1], g[1], g[2], f[2]]), RO, None, [(0, 0), (d, 0), (d, .7), (0, .7)], 9)
def akvedukti(name, piers, arches, top, seed, span=6.2, S=5.0, half=None):
    """Aqueduct of the Romans: piers, arches, the wall with the water channel on top. top: from, to of the stretch where the channel still lies."""
    s = Set(name); s.sky = .95; r = (span - 1.5) / 2; H = S + r + .72
    for i, (x, h) in enumerate(piers): b = MB(); B = pier(b, x, h, seed=seed + i, broken=h < S - .1); (b.box((x, 0, S + .06), (1.86, 2.2, .24), RO, ch=.04, grain=0), B.append(box(x, 0, S + .06, .93, 1.1, .12))) if h >= S - .1 else None; s.put(b, f'p{i}', 'fixed', 'rock', B)
    for i, x in enumerate(arches): b = MB(); arch_(b, x, S + .18, H, r); s.put(b, f'a{i}', 'fixed', 'rock', [mbox(T(x - math.cos(a) * (r + .36), 0, S + .18 + math.sin(a) * (r + .36), ry=math.degrees(a) - 90), (0, 0, 0), (.62, .74, .36)) for a in [math.pi * (k + .5) / 7 for k in range(7)]])
    if half: x, a, e = half; b = MB(); arch_(b, x, S + .18, H, r, 1.5, a, e); s.put(b, 'h', 'fixed', 'rock', [mbox(T(x - math.cos(q) * (r + .36), 0, S + .18 + math.sin(q) * (r + .36), ry=math.degrees(q) - 90), (0, 0, 0), (.5, .74, .36)) for q in [math.pi * (k + .5) / 14 for k in range(a, e)][::2]])
    for i, (x0, x1) in enumerate(top):  # rubble wall filling up to the channel, the channel of slabs
        n = max(1, round((x1 - x0) / 1.55)); M = T(0, 0, 0); g = lambda x: max([S + .18 + math.sqrt(max(0, (r + .72) ** 2 - (x - c) ** 2)) for c in arches if abs(x - c) < r + .72] + [S + .18]); b = MB(); Hh = H + .55; N = n * 3; B = []
        for k in range(N):
            a, e = x0 + (x1 - x0) * k / N, x0 + (x1 - x0) * (k + 1) / N; z0, z1 = g(a), g(e)
            for sg in (-1, 1): q = [(a, sg * .72, z0 - .02), (e, sg * .72, z1 - .02), (e, sg * .72, Hh), (a, sg * .72, Hh)]; quad(b, q if sg < 0 else q[::-1], OP, None, None, 1.6)
        for a, sg in ((x0, -1), (x1, 1)): z = g(a); q = [(a, -.72, z), (a, .72, z), (a, .72, Hh), (a, -.72, Hh)]; quad(b, q if sg > 0 else q[::-1], OP, None, None, 1.2) if Hh - z > .1 else None
        w = (x1 - x0) / n; [b.box((x0 + w * (k + .5), 0, Hh + .10), (w - .02, 1.76, .2), RO, (0, 0, .4 * nz(k + seed, 3)), ch=.03, grain=0) for k in range(n)]; [b.box((x0 + w * (k + .5), sg * .52, Hh + .46), (w - .03, .42, .52), RO, ch=.03, grain=0) for k in range(n) for sg in (-1, 1) if (k * 5 + sg + seed) % 7]; s.put(b, f't{i}', 'fixed', 'rock', [box((x0 + x1) / 2, 0, Hh + .1, (x1 - x0) / 2, .86, .12), box((x0 + x1) / 2, 0, (H + Hh) / 2, (x1 - x0) / 2, .72, (Hh - H) / 2 + .05)])
    return s
def akvedukti_a(): return akvedukti('akvedukti_a', ((-6.2, 5.0), (0, 5.0), (6.2, 5.0)), (-3.1, 3.1), ((-6.9, 6.9),), 1)
def akvedukti_b(): return akvedukti('akvedukti_b', ((-3.1, 5.0), (3.1, 5.0)), (0,), ((-3.8, 2.4),), 5, half=(6.2, 0, 4))
def akvedukti_c(): return akvedukti('akvedukti_c', ((0, 3.4),), (), (), 8)
def lohkareet():
    """Stones that have come down from the aqueduct, a piece of the channel still whole among them."""
    b = MB(); q = random.Random(12); B = []; M = T(.3, .2, .55, rx=14, ry=-19, rz=24); b.box((0, 0, 0), (2.6, 1.5, .24), RO, ch=.03, grain=0, M=M); [b.box((0, sg * .52, .36), (2.6, .42, .5), RO, ch=.04, grain=0, M=M) for sg in (-1, 1)]; B.append(mbox(M, (0, 0, .2), (1.3, .75, .4)))
    for x, y, w, h, rz in ((-1.7, -.6, 1.0, .8, 20), (-1.3, .9, .9, .62, -30), (1.9, -.8, 1.1, .7, 50), (2.3, .7, .8, .6, 10), (-2.6, .3, .7, .5, 70), (.2, -1.5, .85, .55, -12)): b.box((x, y, h * .36), (w, w * .75, h), RO, (q.uniform(-14, 14), q.uniform(-14, 14), rz), ch=.05, grain=0); B.append(mbox(T(x, y, h * .32, rz=rz), (0, 0, 0), (w * .47, w * .35, h * .42)))
    return ONE('lohkareet', b, 'rock', B, kind='fixed')
if __name__ == '__main__': main('medina', [funduq, hammam, bab, katettu_a, katettu_b, kaupunkimuuri_a, kaupunkimuuri_b, kaupunkimuuri_c, kaupunkitorni, varit, kankaat_a, kankaat_b, riad, kortteli_a, kortteli_b, kortteli_c, sabat, akvedukti_a, akvedukti_b, akvedukti_c, lohkareet])
