"""The Orchard Farm and the open country: farmhouse with a great thatched barn, hay barracks, tarred shed, glider, apple crates, gate, small drainage mill, signpost; and the barge on the canal. Run: pk.sh hltila hltila"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlkit import *
from satama import rope
F = .16
def hl_hoeve():
    """Farmhouse: in front (south) two rooms of brick, behind them the barn with posts, stalls and a hay loft."""
    s = town('hl_hoeve'); G = dict(kind='G', frame='hlcream', style='none', orn='trimstone', sill='trimstone'); W, D, Z, y0 = 11.0, 7.4, 3.2, -14.0; yb = y0 + D; th = .36; BW, y2, H, P = 13.6, 14.0, 2.45, 47
    with s.at(T(0, y0 + D / 2), 'v'):
        sh = Shell(s, W, D, th); x0, x1, a0, a1 = inner(sh); qx = .4
        sh.storey(0, F, Z, 'hlred', lambda d, p: 'whitel' if (d in 'sn' and p > qx) or d == 'e' else 'greenl', {'s': [(-4.0, 1.1, F + .8, F + 2.5, G), (-1.9, 1.1, F + .8, F + 2.5, G), (2.2, 1.1, F + .8, F + 2.5, G), (4.2, 1.1, F + .8, F + 2.5, G)], 'e': [(-1.2, 1.1, F + .8, F + 2.4, G)], 'o': [(-1.2, 1.1, F + .8, F + 2.4, G)]}, {'s': [(.1, 1.2, 2.45)], 'n': [(2.6, 1.2, 2.2), (-3.2, 1.2, 2.2)], 'e': [(2.2, 1.1, 2.15)]}, 3, dict(rev='hlred'), {}, core='brick')
        [luik(s, f'lu{i}', sides(W, D)[0], W / 2 + x, 1.1, F + .8, F + 2.5, 'hlgreen', 'hlox') for i, x in enumerate((-4.0, -1.9, 2.2, 4.2))]; cdoor(s, 'd', sh.F['s'], sh.u('s', .1), 1.2, 2.45, th, F, 'hlgreen', light=.4, rev='hlred', open_=86); cdoor(s, 'de', sh.F['e'], sh.u('e', 2.2), 1.1, 2.15, th, F, 'hlgreen', rev='hlred', open_=86)
        deck(s, 'fl', x0, x1, a0, a1, F, lambda x, y: 'quarry' if x > qx else 'floor', 4, 2, 'fixed'); inwall(s, 'q', T(-.7, a0, rz=90), a1 - a0, F, Z - .1, [((a1 - a0) / 2 + 1.2, 1.1, 2.1)], 'greenl', 'whitel', seed=4); base(s, sh, F, (('s', .1, 1.2), ('e', 2.2, 1.1)), 'granite'); cap_deck(s, sh, Z); fixedroof(s, 'katto', W, D, Z, 50, .4, 'hltile', 'hlred', False); stacks(s, 'ch', [(-4.3, .2, Z + 2.8, Z + 5.6, .9, .66), (4.3, .2, Z + 2.8, Z + 5.6, .9, .66)], 'hlred'); b = MB(); ties(b, sides(W, D)[0], [.3, 3.4, 7.2, W - .3], Z - .3); moulding(b, sh, Z - .14, [(0, .14, .06)], 'hlcream', 's'); hoops(s, b, 'ankkurit', 'stone')
        for i, x in enumerate((-2.6, 2.6)): z = Z + 1.0; y = -D / 2 + .5; b = MB(); ybox(b, x - .65, x + .65, y, y + 1.4, z - .5, z + 1.1, 'hlcream'); ybox(b, x - .45, x + .45, y - .012, y, z + .05, z + .95, 'dark'); [ybox(b, x + u - .03, x + u + .03, y - .045, y, z + .02, z + .98, 'hlcream') for u in (-.45, 0, .45)]; [ybox(b, x - .48, x + .48, y - .045, y, z + v, z + v + .06, 'hlcream') for v in (.0, .45, .93)]; ybox(b, x - .8, x + .8, y - .16, y + 1.6, z + 1.1, z + 1.2, 'hltar', ch=.01); s.put(b, f'kui{i}', 'fixed', 'wood', [box(x, y + .7, z + .3, .65, .7, .8)])
        table(s, 'tb', 3.0, -.6, F, 1.9, .9, 0, cloth='cloth', on=(('lamp', .5, .1),)); [chair(s, f'c{i}', x, y, F, r) for i, (x, y, r) in enumerate(((1.7, -.6, 90), (4.3, -.5, -92), (3.0, .5, 180)))]; tilestove(s, 'uuni', -5.2 + .45, 0, F, 2.1, 90, .9, .6); b = MB(); O = T(4.55, 2.9, F); ybox(b, -.6, .6, -.4, .4, 0, .82, 'kaakeli', O, ch=.02); ybox(b, -.64, .64, -.44, .4, .82, .87, 'iron', O); ybox(b, -.7, .7, -.5, .42, 2.1, 2.9, 'whitel', O, ch=.03); s.put(b, 'liesi', 'chimney', 'brick', [mbox(O, (0, 0, .44), (.62, .42, .44)), mbox(O, (0, 0, 2.5), (.7, .45, .4))], inner=True, hp=300); bed(s, 'bd', -2.0, 2.2, F, 0); cupboard(s, 'kp', -4.2, a1 - .28, F, 180, w=1.4, mat='hlblue') if False else None; dresser(s, 'dr', -2.6, a0 + .3, F, 0); cupboard(s, 'kp2', .9, a1 - .28, F, 180, w=1.0, mat='hlblue'); carpet(s, 'rug', -3.0, -.6, F, 2.4, 1.8); bulb(s, 3.0, -.4, F + 2.2); bulb(s, -2.8, -.4, F + 2.2, 'l2'); rubble(s, 'r0', 0, 0, 9, 5, .55, ('hlred', 'planks', 'brick'), F, 26, 3)
    # barn: low brick walls, gable of tarred boards, posts; one great roof of reed
    L = y2 - yb; ym = (y2 + yb) / 2; X = BW / 2; E_, O_, N_ = T(X, yb, rz=90), T(-X, y2, rz=-90), T(X, y2, rz=180); sw = dict(kind='G', frame='hlcream', sill='trimstone', rev='hlred')
    wl(s, 'be', E_, L, F, H, 'hlred', 'whitel', [(c, 1.1, F + 1.25, F + 1.95, sw) for c in (3.0, 7.2, 17.6)], [(12.6, 2.6, 2.15)], .3, 2.6, seed=11); wl(s, 'bo', O_, L, F, H, 'hlred', 'whitel', [(c, 1.1, F + 1.25, F + 1.95, sw) for c in (2.4, 6.4, 13.2, 17.4)], [(9.8, 1.2, 2.1)], .3, 2.6, seed=14); wl(s, 'bn', N_, BW, F, H, 'hlred', 'whitel', [(c, .9, F + 1.2, F + 1.9, sw) for c in (1.8, BW - 1.8)], [(4.7, 2.7, 2.2), (9.2, 2.7, 2.2)], .3, 2.6, seed=17)
    for g in (-1, 1): wl(s, f'bs{g + 1}', T(-X if g < 0 else W / 2, yb), X - W / 2, F, H, 'hlred', 'whitel', (), (), .3, 2.6, seed=20 + g)
    gable2(s, 'gn', N_ @ T(0, .1), BW, H, P, 'hltar', 'planks', .1, 6, [], [(BW / 2, 1.5, H + 1.6, H + 3.4)], 'hlcream', 7, mat='wood', core='planks', make=panel); gable2(s, 'gs', T(-X, yb + .12), BW, H, P, 'hltar', 'planks', .1, 6, [], [], 'hlcream', 9, mat='wood', core='planks', make=panel)
    with s.at(T(0, ym, 0, rz=90), 'k'): zr = tile_roof(s, L, BW, H, P, .75, .35, 6, 2, 'hlreed', 'planks', 'hlreed', 260)
    b = MB(); bx = []; pz = H + (X - 3.1) * math.tan(rad(P)) - .25; ys = [yb + 2.0 + i * (L - 4.0) / 4 for i in range(5)]
    for i, y in enumerate(ys):
        for g in (-1, 1):
            b = MB(); ybox(b, g * 3.1 - .15, g * 3.1 + .15, y - .15, y + .15, F, pz, 'planks', ch=.02); strut(b, (g * 3.1, y, pz - 1.5), (g * 1.7, y, pz - .5), .18, .16, 'planks')
            if g > 0: ybox(b, -3.4, 3.4, y - .13, y + .13, pz - .55, pz - .27, 'planks', ch=.02)
            s.put(b, f'gebint{i}{"lr"[g > 0]}', 'fixed', 'wood', [box(g * 3.1, y, (F + pz) / 2, .15, .15, (pz - F) / 2)])
    b = MB(); bx = [box(g * 3.1, ym, pz + .04, .11, L / 2 - .3, .1) for g in (-1, 1)]
    [ybox(b, g * 3.1 - .11, g * 3.1 + .11, yb + .3, y2 - .3, pz - .06, pz + .14, 'planks') for g in (-1, 1)]; s.put(b, 'gebint', 'fixed', 'wood', bx); b = MB(); quad(b, [(-X + .25, yb + .02, F), (X - .25, yb + .02, F), (X - .25, y2 - .28, F), (-X + .25, y2 - .28, F)], 'hlpave', cell=1.2); s.put(b, 'blattia', 'fixed', 'concrete', [box(0, ym, F / 2 - .2, X, L / 2, F / 2 + .2)]); b = MB(); s.put(b, 'bbase', 'fixed', 'rock', [foot(b, -X, X, yb + .1, y2, F, 'granite', .05, ledge=.4)])
    # stalls in the west aisle, hay loft at the back with a stair, hay
    for i, y in enumerate(np.linspace(yb + 1.4, y2 - 5.6, 6)): b = MB(); [ybox(b, -X + .5, -X + 2.3, y - .025, y + .025, F + z, F + z + .26, 'planks') for z in (.15, .45, .75)]; ybox(b, -X + 2.25, -X + 2.37, y - .06, y + .06, F, F + 1.3, 'hltar'); s.put(b, f'pilttuu{i}', 'panel', 'wood', [box(-X + 1.4, y, F + .55, .95, .04, .52)], inner=True, hp=40)
    zl = F + 2.95; ya, ye = ys[-2] - .15, y2 - .3; deck(s, 'parvi', -3.25, 3.25, ya, ye, zl, 'planks', 3, 3, 'beam', None, 'planks', 240); n = 15; run = .27; flight(s, 'st', T(2.4, ya - n * run + .02), 1.0, zl - F, n, run, 0, 'planks', 'planks'); rail(s, 'rl', [(-3.2, ya + .05), (1.85, ya + .05)], zl, mat='hltar'); b = MB(); [ybox(b, x - .1, x + .1, y - .1, y + .1, F, zl - .1, 'planks') for x in (0,) for y in (ya + .1,)]; s.put(b, 'parvitolppa', 'fixed', 'wood', [box(0, ya + .1, (F + zl) / 2, .1, .1, (zl - F) / 2)])
    for i, (x, y, z, w, d, h) in enumerate(((-2.0, y2 - 1.7, zl, 2.0, 2.0, 1.1), (4.9, y2 - 2.4, F, 2.6, 3.4, 1.9), (4.9, yb + 1.9, F, 2.4, 2.6, 1.2), (-5.4, y2 - 2.0, F, 1.6, 2.6, 1.0))): b = MB(); pillow(b, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z - .02, h, mat='hay', n=6); s.put(b, f'heina{i}', 'fixed', 'dirt', [box(x, y, z + h * .42, w * .42, d * .42, h * .42)], inner=True)
    goods(s, 'tavara', [('sack', 5.6, yb + 5.0, F, 1), ('sack', 5.5, yb + 5.8, F, 2), ('tub', 5.8, yb + 8.4, F, 1)]); [bulb(s, 0, y, pz - 1.35, id=f'bl{i}') for i, y in enumerate((ys[1], ys[2]))]; rubble(s, 'r1', 0, ym, 11, 16, .7, ('hlred', 'planks', 'hlreed'), F, 44, 6); return s
def panel(*a, **k):
    from kit44 import panel as p; return p(*a, **k)
def hl_hooiberg():
    """Hay barrack: a roof that slides up and down on four tall poles, hay below it, half of it already used."""
    s = town('hl_hooiberg'); R = 3.0; Zt = 5.2; b = MB(); bx = []
    for sx in (-1, 1):
        for sy in (-1, 1): b.tube([(sx * R, sy * R, -.2), (sx * R, sy * R, 8.6)], [.15, .11], 'hltar', 8); bx.append(box(sx * R, sy * R, 4.2, .14, .14, 4.4)); [b.tube([(sx * R - .16, sy * R, z), (sx * R + .16, sy * R, z)], .025, 'iron', 5) for z in (Zt - .35, Zt + 1.6, Zt + 2.4)]
    ybox(b, -R - .2, R + .2, -R - .2, R + .2, 0, .14, 'granite'); bx.append(box(0, 0, .07, R + .2, R + .2, .07)); [ybox(b, *q, Zt - .24, Zt - .04, 'hltar', ch=.01) for q in ((-R - .4, R + .4, -R - .1, -R + .1), (-R - .4, R + .4, R - .1, R + .1), (-R - .1, -R + .1, -R - .4, R + .4), (R - .1, R + .1, -R - .4, R + .4))]; s.put(b, 'pylvaat', 'fixed', 'wood', bx)
    b = MB(); r = R + .75; P = [(r, Zt - .1), (r + .04, Zt + .16), (r * .55, Zt + 1.7), (.12, Zt + 2.9)]
    for k in range(4):
        A = T(rz=90 * k); up = 0
        for (a, za), (e, ze) in zip(P, P[1:]): l = math.hypot(a - e, ze - za); b.add([(-a, -a, za), (a, -a, za), (e, -e, ze), (-e, -e, ze)], [(0, 1, 2, 3)], [[(-a, up), (a, up), (e, up + l), (-e, up + l)]], 'hlreed', False, A); up += l
    quad(b, [(-r, r, Zt - .1), (r, r, Zt - .1), (r, -r, Zt - .1), (-r, -r, Zt - .1)], 'planks', cell=2); b.sphere((0, 0, Zt + 2.95), .16, 'hlcream', 8, 6); s.put(b, 'katto', 'fixed', 'wood', [box(0, 0, Zt + .5, r * .8, r * .8, .6), box(0, 0, Zt + 1.7, r * .45, r * .45, .7)])
    b = MB(); pillow(b, -2.7, 2.7, -.1, 2.7, .12, 3.5, mat='hay', n=9); pillow(b, -2.7, .7, -2.7, .3, .12, 1.35, mat='hay', n=8); pillow(b, .4, 2.8, -2.6, -.3, .12, .5, mat='hay', n=5); s.put(b, 'heina', 'fixed', 'dirt', [box(0, 1.35, 1.6, 2.5, 1.2, 1.55), box(-1.05, -1.2, .7, 1.5, 1.25, .62)]); return s
def hl_vaja():
    """Tarred shed for carts, one end open."""
    s = town('hl_vaja'); L, W, H, th = 8.0, 5.6, 2.6, .1; b = MB(); bx = []; S_, E_, N_, O_ = sides(L, W); kw = dict(th=th, step=2.0, out='hltar', inn='planks', trim='hlcream', mat='wood', core='planks')
    from kit44 import wall as w4; w4(s, 's', S_ @ T(0, th / 2), L, .05, H, [(2.2, .9, 1.1, 1.8)], [(5.6, 1.3, 2.1)], seed=2, **kw); w4(s, 'n', N_ @ T(0, th / 2), L, .05, H, [(2.2, .9, 1.1, 1.8), (5.8, .9, 1.1, 1.8)], (), seed=5, **kw); w4(s, 'e', E_ @ T(0, th / 2), W, .05, H, (), (), seed=8, **kw); gable2(s, 'ge', E_ @ T(0, th / 2), W, H, 45, 'hltar', 'planks', th, 3, (), (), 'hlcream', 3, mat='wood', core='planks', make=panel); gable2(s, 'go', O_ @ T(0, th / 2), W, H, 45, 'hltar', 'planks', th, 3, (), (), 'hlcream', 6, mat='wood', core='planks', make=panel)
    for x in (-L / 2 + .1, 0, L / 2 - .1): [ybox(b, x - .1, x + .1, y - .1, y + .1, 0, H, 'planks') for y in (-W / 2 + .2, W / 2 - .2)]; ybox(b, x - .09, x + .09, -W / 2 + .1, W / 2 - .1, H - .2, H, 'planks'); bx += [box(x, y, H / 2, .1, .1, H / 2) for y in (-W / 2 + .2, W / 2 - .2)]
    s.put(b, 'runko', 'fixed', 'wood', bx); tile_roof(s, L, W, H, 45, .4, .35, 3, 1, 'hltile', 'planks', 'hltar', 150); goods(s, 'tavara', [('sack', 2.8, 1.6, 0, 1), ('tub', 2.2, -1.8, 0, 1)]); b = MB(); pillow(b, .4, 3.4, .2, 2.4, 0, 1.0, mat='hay', n=6); s.put(b, 'heina', 'fixed', 'dirt', [box(1.9, 1.3, .4, 1.3, .9, .4)], inner=True); return s
def star(b, M, c, r, back=False):
    """White star on a blue disc with white bars: the mark of the American aeroplanes in 1944."""
    n = 24; sg = -1 if back else 1; put = lambda P, mat, d: b.add([(c[0] + sg * x, -d, c[1] + z) for x, z in P], [tuple(range(len(P)))], [[p for p in P]], mat, False, M)
    put([(-2.05 * r, -.32 * r), (2.05 * r, -.32 * r), (2.05 * r, .32 * r), (-2.05 * r, .32 * r)], 'planeblue2' if False else 'hlblue', .004); put([(-1.92 * r, -.22 * r), (1.92 * r, -.22 * r), (1.92 * r, .22 * r), (-1.92 * r, .22 * r)], 'hlcream', .008); put([(math.cos(2 * math.pi * k / n) * r * 1.04, math.sin(2 * math.pi * k / n) * r * 1.04) for k in range(n)], 'hlblue', .012)
    for k in range(5): a = math.pi / 2 + k * 2 * math.pi / 5; put([(0, 0), (math.cos(a - .628) * r * .38, math.sin(a - .628) * r * .38), (math.cos(a) * r * .98, math.sin(a) * r * .98), (math.cos(a + .628) * r * .38, math.sin(a + .628) * r * .38)], 'hlcream', .016)
def hl_liitokone():
    """Transport glider after a hard landing: nose lifted, one wing broken off and lying beside it, black and white bands. One can walk through the body."""
    s = Set('hl_liitokone', ground=False); s.sky = .8; m = 'hlolive'; b = MB(); B = []; w, h = 1.05, 2.05
    sec = [(-3.4, w, .28, .28 + h), (1.2, w, .28, .28 + h), (3.2, w * .86, .5, .28 + h), (6.0, w * .5, .95, 2.1), (9.4, w * .16, 1.3, 1.85)]; ring = lambda y, W, a, e: [(-W, y, a), (W, y, a), (W, y, e - .25), (W * .72, y, e), (-W * .72, y, e), (-W, y, e - .25)]
    for (p, q) in zip(sec, sec[1:]):
        P, Q = ring(*p), ring(*q); l = q[0] - p[0]
        for k in range(6):
            j = (k + 1) % 6
            if k in (1, 5) and p[0] == -3.4:  # doors on both sides
                for y0, y1 in ((-3.4, -.6), (.5, 1.2)): x = P[k][0] if k == 1 else P[0][0]; v = [(x, y0, .28), (x, y1, .28), (x, y1, .28 + h - .25), (x, y0, .28 + h - .25)]; v = v if k == 1 else v[::-1]; quad(b, v, m, None, cell=1.2); quad(b, [(q_[0] * .97, q_[1], q_[2]) for q_ in v[::-1]], 'canvas', None, cell=1.2)
                x = P[k][0] if k == 1 else P[0][0]; continue
            v = [P[k], P[j], Q[j], Q[k]]; mt = 'planks' if k == 0 and p[0] < 3 else m; f = lambda u: [(q_[0], q_[1] + q_[2] * .3) if k in (0, 3) else (q_[1], q_[2]) for q_ in u]; b.add(v[::-1], [(0, 1, 2, 3)], [f(v[::-1])], mt, False); v2 = [(q_[0] * .96, q_[1], q_[2] * .985 + .015) for q_ in v]; b.add(v2, [(0, 1, 2, 3)], [f(v2)], 'canvas' if k else 'planks', False)
    for y in np.linspace(-3.4, 3.2, 7): W = w if y < 1.3 else w * .9; [b.tube([(sx * W * .95, y, .3), (sx * W * .95, y, 2.0), (sx * W * .7, y, 2.28)], .022, 'steel', 5, caps=False) for sx in (-1, 1)]; b.tube([(-W * .7, y, 2.28), (W * .7, y, 2.28)], .022, 'steel', 5, caps=False)
    B += [box(0, -1.1, .22, w, 2.4, .08), *[box(sx * w, y, 1.25, .05, hl, 1.0) for sx in (-1, 1) for y, hl in ((-2.0, 1.4), (.85, .35), (2.2, 1.0))], box(0, 0, 2.3, w, 3.4, .06), box(0, 4.6, 1.5, .7, 1.4, .7), box(0, 7.6, 1.6, .35, 1.8, .4)]; s.put(b, 'runko', 'fixed', 'steel', B)
    b = MB(); N = T(0, -3.45, .28 + h) @ T(rx=-62)  # nose, swung up
    prof = [(0, w, -h, 0), (-1.1, w * .92, -h * .98, -.18), (-1.9, w * .7, -h * .86, -.7), (-2.3, w * .35, -h * .66, -1.0)]
    for p, q in zip(prof, prof[1:]):
        P, Q = [(-p[1], p[0], p[2]), (p[1], p[0], p[2]), (p[1], p[0], p[3]), (-p[1], p[0], p[3])], [(-q[1], q[0], q[2]), (q[1], q[0], q[2]), (q[1], q[0], q[3]), (-q[1], q[0], q[3])]
        for k in range(4): j = (k + 1) % 4; v = [P[k], P[j], Q[j], Q[k]]; mt = 'glass_' if False else ('dark' if k == 2 and p[0] < -.5 else m); b.add(v, [(0, 1, 2, 3)], [[(q_[0] + q_[1], q_[2]) for q_ in v]], mt, False, N); b.add(v[::-1], [(0, 1, 2, 3)], [[(q_[0] + q_[1], q_[2]) for q_ in v[::-1]]], 'canvas', False, N)
    q = prof[-1]; v = [(-q[1], q[0], q[2]), (q[1], q[0], q[2]), (q[1], q[0], q[3]), (-q[1], q[0], q[3])]; b.add(v, [(0, 1, 2, 3)], [[(p[0], p[2]) for p in v]], m, False, N); [b.tube([(sx * w * p[1] / w * 1.01, p[0], p[3]) for p in prof], .025, 'steel', 5, M=N) for sx in (-1, 1)]; s.put(b, 'nokka', 'fixed', 'steel', [mbox(N, (0, -.9, -1.0), (.9, 1.0, .9))])
    def wing(b, A, x0, x1, stripes, M=None):
        n = 9; ch = lambda x: 3.2 - 1.5 * max(0, (abs(x) - 5) / 8) ** 1.3; prof = lambda x: [(-.35 * ch(x), .0), (-.30 * ch(x), .17), (-.05 * ch(x), .30), (.30 * ch(x), .17), (.65 * ch(x), .02), (.1 * ch(x), -.03), (-.28 * ch(x), -.06)]; xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
        for a, e in zip(xs, xs[1:]):
            P, Q = prof(a), prof(e); mid = (abs(a) + abs(e)) / 2; k0 = int((mid - 5.0) / .62) if 5.0 < mid < 8.1 and stripes else -1; mt = 'plane' if k0 < 0 else ('hlcream' if k0 % 2 == 0 else 'hltar')
            for k in range(7): j = (k + 1) % 7; v = [(a, *P[k]), (a, *P[j]), (e, *Q[j]), (e, *Q[k])]; v = v if x1 < x0 else v[::-1]; b.add(v, [(0, 1, 2, 3)], [[(q_[0], q_[1]) for q_ in v]], mt if mt != 'plane' else ('greyl' if k in (4, 5, 6) else m), False, A)
        for x, fl in ((x0, x1 < x0), (x1, x1 > x0)): v = [(x, *p) for p in prof(x)]; v = v[::-1] if fl else v; b.add(v, [tuple(range(7))], [[(p[1], p[2]) for p in v]], m, False, A)
    b = MB(); A = T(0, -.4, 2.36) @ T(ry=4); wing(b, A, 1.4, -12.6, True); s.put(b, 'siipi', 'fixed', 'steel', [mbox(A, (-6.6, .3, .1), (5.9, 1.3, .13))]); b = MB(); [strut(b, (-w, -.2, .5), (-5.6, -.2, 1.98 + .4), .1, .16, m) for _ in (0,)]; s.put(b, 'tuki', 'fixed', 'steel', [mbox(along((-w, -.2, .5), (-5.6, -.2, 2.38)), (2.4, 0, 0), (2.4, .08, .08))])
    b = MB(); A2 = T(3.4, -1.0, .62) @ T(rz=-24) @ T(ry=5.2); wing(b, A2, 0, 9.6, True); star(b, A2 @ T(rx=-90 + 5) @ T(4.0, 0, 0) @ T(0, -.30, 0), (0, 0), .62); s.put(b, 'siipi2', 'fixed', 'steel', [mbox(A2, (4.8, .3, .1), (4.7, 1.2, .14))])
    b = MB(); ybox(b, -.05, .05, 8.2, 10.0, 1.8, 3.9, m, ch=.02); wing_ = [(-2.6, 8.9), (2.6, 8.9), (2.2, 10.0), (-2.2, 10.0)]; [b.add([(x, y, z) for x, y in (wing_ if up else wing_[::-1])], [(0, 1, 2, 3)], [[p for p in wing_]], m, False) for z, up in ((1.9, 1), (1.82, 0))]; [star(b, T(sx * w * 1.0 if False else sx * (w * .74), 3.9, 1.5, rz=90 * sx) @ T(rz=0) @ T(0, -.02, 0), (0, 0), .0001) for sx in ()]
    for sx in (-1, 1): A3 = along((sx * w * .86 * (1.0), 3.2, 0), (sx * w * .5, 6.0, 0)) if sx > 0 else along((sx * w * .5, 6.0, 0), (sx * w * .86, 3.2, 0)); star(b, A3 @ T(1.35, -.01, 1.5), (0, 0), .42); [quad(b, [(x, -.012, .78), (x + .25, -.012, .8), (x + .25, -.012, 2.0), (x, -.012, 2.02)], 'hlcream' if k % 2 == 0 else 'hltar', A3, cell=9) for k, x in enumerate(()) ]
    s.put(b, 'pyrsto', 'fixed', 'steel', [box(0, 9.1, 2.8, .06, .9, 1.1), box(0, 9.4, 1.86, 2.4, .55, .06)]); b = MB()
    for sx in (-1, 1): ybox(b, *sorted((sx * w * .92, sx * w * .55)), -2.9, 1.0, .66, .70, 'planks'); [ybox(b, sx * w * .6 - .02, sx * w * .6 + .02, y - .02, y + .02, .28, .68, 'steel') for y in (-2.7, -.9, .9)]
    [b.lathe([(0, -.07), (.33, -.07), (.33, .07), (0, .07)], 'rubber', 14, M=T(sx * 1.25, -.1, .33, ry=90)) for sx in (-1, 1)]; s.put(b, 'penkit', 'panel', 'wood', [box(sx * w * .74, -1.0, .6, .2, 1.9, .06) for sx in (-1, 1)], hp=60); return s
def apples(b, x0, x1, y0, y1, z, q, n, M=None): [b.sphere((q.uniform(x0, x1), q.uniform(y0, y1), z + q.uniform(0, .05)), .042, 'redpaint' if q.random() < .7 else 'appley', 6, 4, M=M) for _ in range(n)]
def crate(b, x, y, z, rz, q, full=True):
    M = T(x, y, z, rz=rz); [ybox(b, -.32, .32, sy * .21 - .012, sy * .21 + .012, k, k + .1, 'planks', M) for sy in (-1, 1) for k in (.02, .15)]; [ybox(b, sx * .31 - .012, sx * .31 + .012, -.2, .2, .0, .27, 'planks', M) for sx in (-1, 1)]; ybox(b, -.31, .31, -.2, .2, .0, .02, 'planks', M); full and (ybox(b, -.29, .29, -.19, .19, .02, .19, 'redpaint', M), apples(b, -.27, .27, -.17, .17, .20, q, 22, M))
def hl_omenat():
    """Crates of apples under a ladder."""
    s = Set('hl_omenat'); q = random.Random(3); b = MB(); [crate(b, x, y, z, r, q, f) for x, y, z, r, f in ((-.5, 0, 0, 4, 1), (.25, .1, 0, -8, 1), (-.15, .05, .28, 12, 1), (.95, -.3, 0, 30, 1), (-.9, -.7, 0, 50, 0))]; apples(b, .3, 1.4, -1.0, -.5, .04, q, 14); s.put(b, 'laatikot', 'panel', 'wood', [box(-.1, .05, .26, .75, .28, .26), box(.95, -.3, .14, .3, .25, .14)], hp=36); return s
def hl_tikkaat():
    """Fruit ladder, wide at the foot, with a third leg."""
    s = Set('hl_tikkaat'); b = MB(); [strut(b, (g * .55, -.7, 0), (g * .12, .25, 3.6), .06, .06, 'planks') for g in (-1, 1)]; strut(b, (0, 1.5, 0), (0, .25, 3.6), .06, .06, 'planks'); [ybox(b, -.55 + .43 * k / 11, .55 - .43 * k / 11, -.7 + .95 * k / 11 - .025, -.7 + .95 * k / 11 + .025, 3.6 * k / 11 - .02, 3.6 * k / 11 + .02, 'planks') for k in range(1, 11)]; s.put(b, 'tikkaat', 'panel', 'wood', [box(0, -.2, 1.8, .3, .1, 1.7)], ghost=True, hp=22); return s
def hl_veraja():
    """White field gate between two posts, it stands open."""
    s = Set('hl_veraja'); b = MB(); [ybox(b, g * 1.9 - .11, g * 1.9 + .11, -.11, .11, -.3, 1.5, 'hlcream', ch=.02) for g in (-1, 1)]; s.put(b, 'tolpat', 'fixed', 'wood', [box(g * 1.9, 0, .6, .11, .11, .9) for g in (-1, 1)]); b = MB(); M = T(-1.8, .1) @ T(rz=74); [ybox(b, 0, 3.3, -.03, .03, z, z + .1, 'hlcream', M) for z in (.25, .55, .85, 1.15)]; [ybox(b, x - .05, x + .05, -.045, .045, .15, 1.35, 'hlcream', M) for x in (.05, 3.25)]; strut(b, (.1, .0, .25), (3.2, .0, 1.2), .08, .05, 'hlcream', M); s.put(b, 'portti', 'panel', 'wood', [mbox(M, (1.65, 0, .72), (1.65, .05, .55))], hp=30); return s
def hl_aita():
    """4 m of white rail fence."""
    s = Set('hl_aita'); s.sky = .7; b = MB(); [ybox(b, x - .06, x + .06, -.06, .06, -.2, 1.1, 'hlcream', ch=.012) for x in (-2, 0)]; [ybox(b, -2.0, 2.0, -.105, -.062, z, z + .11, 'hlcream') for z in (.45, .9)]; s.put(b, 'aita', 'panel', 'wood', [box(-1, 0, .55, 1.0, .05, .52), box(1, 0, .55, 1.0, .05, .52)], hp=34); return s
def hl_pikkumylly():
    """Small open mill that lifts water from a ditch: a tarred hut on legs with four little sails."""
    s = Set('hl_pikkumylly'); b = MB(); B = []; [strut(b, (sx * .95, sy * .95, 0), (sx * .45, sy * .45, 3.4), .14, .14, 'hltar') for sx in (-1, 1) for sy in (-1, 1)]; [ybox(b, *q, z, z + .1, 'hltar') for z in (1.2,) for q in ((-.85, .85, -.82, -.72), (-.85, .85, .72, .82), (-.82, -.72, -.85, .85), (.72, .82, -.85, .85))]; ybox(b, -.75, .75, -.9, .9, 3.4, 4.9, 'hltar'); fr = [(-.95, 0), (.95, 0), (0, .85)]; b.prism(fr, 2.1, 'hlreed', T(0, 0, 4.9, rz=90)); ybox(b, -.16, .16, -.16, .16, 0, 3.5, 'planks'); B += [box(0, 0, 4.2, .75, .9, .75), box(0, 0, 1.7, .6, .6, 1.7)]; H = T(0, -1.05, 4.6) @ T(rx=9); b.lathe([(0, -.3), (.14, -.3), (.14, .5)], 'iron', 8, M=H @ T(rx=90) @ T(rx=180))
    for k in range(4): A = H @ T(0, -.2, 0) @ T(ry=20 + 90 * k); ybox(b, -.05, .05, -.05, .05, 0, 2.9, 'hltar', A); [ybox(b, -.1, .62, .01, .04, z - .015, z + .015, 'hlcream', A) for z in np.linspace(.7, 2.85, 7)]; [ybox(b, x - .015, x + .015, .0, .03, .65, 2.9, 'hlcream', A) for x in (.3, .62)]; k % 2 == 0 and quad(b, [(.06, -.02, .7), (.6, -.02, .7), (.6, -.02, 2.85), (.06, -.02, 2.85)], 'hlsail', A, cell=1)
    strut(b, (0, .9, 4.0), (0, 2.6, .9), .1, .1, 'hltar'); s.put(b, 'mylly', 'fixed', 'wood', B); return s
def hl_aak():
    """Barge for bricks, 21 m: open hold with bricks and room to hide, a cabin behind, the mast laid down. 0 = the water."""
    s = Set('hl_aak'); L, W = 21.0, 4.3; b = MB(); B = []; n = 20; hw = lambda t: W / 2 * (1 - abs(t) ** 5) ** .5 if abs(t) < 1 else .0; sheer = lambda t: .72 + .5 * abs(t) ** 3; xs = [(-1 + 2 * i / n) for i in range(n + 1)]
    P = [(max(.25, hw(t)), t * L / 2, sheer(t)) for t in xs]
    for (w0, y0, z0), (w1, y1, z1) in zip(P, P[1:]):
        for g in (-1, 1):
            for (o0, a0), (o1, a1), mt in (((.72, -1.3), (.96, -.5), 'hltar'), ((.96, -.5), (1.0, .1), 'hltar'), ((1.0, .1), (1.0, 9), 'hlgreen')): v = [(g * w0 * o0, y0, a0), (g * w1 * o0, y1, a0), (g * w1 * o1, y1, z1 if a1 == 9 else a1), (g * w0 * o1, y0, z0 if a1 == 9 else a1)]; quad(b, v if g > 0 else v[::-1], mt, None, cell=1.4)
            strut(b, (g * w0, y0, z0), (g * w1, y1, z1), .14, .12, 'planks')
        B.append(box(0, (y0 + y1) / 2, -.4, min(w0, w1) * .97, (y1 - y0) / 2, .55)) if abs(y0 + y1) / 2 < 9.6 else None
    for g in (-1, 1): w, y, z = P[0 if g < 0 else -1]; v = [(-w * .72, y, -1.3), (w * .72, y, -1.3), (w, y, z), (-w, y, z)]; quad(b, v if g < 0 else v[::-1], 'hltar', None, cell=1.4)
    h0, h1, hb = -6.2, 3.6, .08  # hold, its boards just above the water
    dk = .62
    for (w0, y0, z0), (w1, y1, z1) in zip(P, P[1:]):
        m = (y0 + y1) / 2
        if h0 < m < h1:
            for g in (-1, 1): v = [(g * (W / 2 - .62), y0, dk), (g * w0 * .98, y0, dk), (g * w1 * .98, y1, dk), (g * (W / 2 - .62), y1, dk)]; quad(b, v if g > 0 else v[::-1], 'planks', None, cell=1)
        else: v = [(-w0 * .98, y0, dk + (z0 - .72) * .6), (w0 * .98, y0, dk + (z0 - .72) * .6), (w1 * .98, y1, dk + (z1 - .72) * .6), (-w1 * .98, y1, dk + (z1 - .72) * .6)]; quad(b, v, 'planks', None, cell=1)
    X = W / 2 - .62; ya = min((p[1] for p in P if p[1] > h0 - .6), key=lambda v: abs(v - h0)); ye = min((p[1] for p in P), key=lambda v: abs(v - h1)); 
    for g in (-1, 1): ybox(b, *sorted((g * X, g * (X + .1))), ya, ye, hb, dk + .4, 'hltar'); B.append(box(g * (X + .4), (ya + ye) / 2, .2, .32, (ye - ya) / 2, .42)); B.append(box(g * (X + .05), (ya + ye) / 2, dk + .2, .06, (ye - ya) / 2, .2))
    for y in (ya, ye): ybox(b, -X, X, y - .05, y + .05, hb, dk + .4, 'hltar'); B.append(box(0, y, dk + .1, X, .06, .3))
    quad(b, [(-X, ya, hb), (X, ya, hb), (X, ye, hb), (-X, ye, hb)], 'planks', None, cell=1); B += [box(0, (-10.0 + ya) / 2, .2, 1.8, (ya + 10.0) / 2, .42), box(0, (10.0 + ye) / 2, .2, 1.8, (10.0 - ye) / 2, .42)]; s.put(b, 'runko', 'fixed', 'wood', B)
    b = MB(); from hltiili import stackb; stackb(b, 0, ya + 1.6, hb, 2.6, 2.2, 1.25, 4); s.put(b, 'lasti', 'fixed', 'brick', [box(0, ya + 1.6, hb + .6, 1.3, 1.1, .6)]); b = MB(); q = random.Random(2); [b.box((q.uniform(-1.2, 1.2), q.uniform(ya + 3.2, ye - .4), hb + .05), (.22, .11, .06), 'hlkiln', (0, 0, q.uniform(0, 180))) for _ in range(26)]; [ybox(b, *sorted((-X + .05, -X + .5)), ye - .35 - .3 * i, ye - .05 - .3 * i, hb, hb + .25 * (3 - i), 'planks') for i in range(3)]; s.put(b, 'portaat', 'fixed', 'wood', [box(-X + .28, ye - .2 - .3 * i, hb + .125 * (3 - i), .24, .15, .125 * (3 - i)) for i in range(3)])
    b = MB(); c0, c1 = 5.0, 8.4; ybox(b, -1.35, 1.35, c0, c1, dk, dk + 1.25, 'hlgreen', ch=.02); b.loft([[(-1.5, y, dk + 1.25), (-1.5, y, dk + 1.33), (-.75, y, dk + 1.5), (0, y, dk + 1.55), (.75, y, dk + 1.5), (1.5, y, dk + 1.33), (1.5, y, dk + 1.25)] for y in (c0 - .15, c1 + .15)], 'hlcream', False, True); [(ybox(b, g * 1.35 - .02, g * 1.35 + .02, y - .34, y + .34, dk + .5, dk + .98, 'hlcream'), ybox(b, g * 1.35 - .03, g * 1.35 + .03, y - .28, y + .28, dk + .56, dk + .92, 'dark')) for g in (-1, 1) for y in (5.9, 7.4)]; ybox(b, -.35, .35, c0 - .03, c0, dk + .05, dk + 1.15, 'hlcream'); b.tube([(.8, 7.9, dk + 1.4), (.8, 7.9, dk + 2.2)], .07, 'iron', 8); s.put(b, 'hytti', 'fixed', 'wood', [box(0, (c0 + c1) / 2, dk + .75, 1.35, (c1 - c0) / 2, .75)])
    b = MB(); strut(b, (0, -7.6, dk + .4), (0, 4.8, dk + 1.75), .2, .2, 'planks'); b.lathe([(0, 0), (.16, 0), (.13, .5), (.2, .55), (0, .6)], 'iron', 10, M=T(0, -8.3, dk + .1)); [b.box((g * (W / 2 + .1), -1.0, .25), (.1, 2.6, 1.3), 'planks', (8, 0, 0), grain=1, ch=.03) for g in (-1, 1)]; rope(b, (0, -8.3, dk + .5), (g_ if False else 2.6, -7.0, 1.55), .25); b.tube([(0, 9.9, dk + .9), (0, 8.7, dk + 1.0)], .05, 'planks', 6); b.box((0, 10.7, .1), (.12, .7, 2.0), 'hltar', ch=.02); s.put(b, 'masto', 'panel', 'wood', [mbox(along((0, -7.6, dk + .4), (0, 4.8, dk + 1.75)), (6.2, 0, 0), (6.2, .1, .1))], ghost=True, hp=80); return s
def hl_lankku():
    """Gangplank from the quay down to a barge: 0 = the edge of the quay, it runs along -y and drops 0.9 m."""
    s = Set('hl_lankku'); b = MB(); an = math.degrees(math.atan2(.92, 2.3)); M = T(0, .25, .06) @ T(rx=an); [ybox(b, x, x + .28, -2.75, .0, -.03, .03, 'planks', M) for x in (-.45, -.15, .15)]; [ybox(b, -.45, .43, -y - .03, -y + .03, .03, .06, 'planks', M) for y in np.linspace(.3, 2.5, 8)]; s.put(b, 'lankku', 'fixed', 'wood', [mbox(M, (0, -1.37, 0), (.45, 1.38, .035))]); return s
def hl_viitta():
    """Signpost where the lane meets the dyke."""
    s = Set('hl_viitta'); b = MB(); ybox(b, -.07, .07, -.07, .07, -.2, 2.7, 'hlcream', ch=.015); ybox(b, -.08, .08, -.08, .08, -.2, .5, 'hltar'); M = T(0, 0, 0); ybox(b, -.95, .95, -.10, -.07, 1.95, 2.45, 'hlcream'); hsign(b, 'dorp', (0, -.104, 2.2), 1.8, .45); ybox(b, -.95, .95, .07, .10, 1.95, 2.45, 'hlcream'); hsign(b, 'dorp', (0, -.104, 2.2), 1.8, .45, T(rz=180)); s.put(b, 'viitta', 'panel', 'wood', [box(0, 0, 1.3, .07, .07, 1.4), box(0, 0, 2.2, .95, .1, .25)], hp=30); return s
if __name__ == '__main__': main('hltila', [hl_hoeve, hl_hooiberg, hl_vaja, hl_liitokone, hl_omenat, hl_tikkaat, hl_veraja, hl_aita, hl_pikkumylly, hl_aak, hl_lankku, hl_viitta])
