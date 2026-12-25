"""Village houses. Run: blender -b --factory-startup -P tools/blender/houses.py [-- names to try]"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
# ------------------------------------------------------------------ furniture (only looks and light cover)
def table(s, id, x, y, z, w=1.5, d=.8, rz=0, h=.76, mat='furniture', extra=None):
    b = MB(); M = T(x, y, z, rz=rz); b.box((0, 0, h - .02), (w, d, .04), mat, ch=.006, M=M)
    for sx in (-1, 1):
        for sy in (-1, 1): b.box((sx * (w / 2 - .08), sy * (d / 2 - .08), h / 2 - .02), (.06, .06, h - .04), mat, M=M)
    b.box((0, 0, h - .09), (w - .2, d - .2, .09), mat, M=M)
    if extra: extra(b, M @ T(0, 0, h))
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, h / 2), (w / 2, d / 2, h / 2))], inner=True, hp=22)
def bench(s, id, x, y, z, w=1.4, rz=0, mat='furniture', h=.45, d=.28):
    b = MB(); M = T(x, y, z, rz=rz); b.box((0, 0, h - .02), (w, d, .04), mat, ch=.006, M=M)
    for sx in (-1, 1): b.box((sx * (w / 2 - .14), 0, h / 2 - .02), (.05, d - .04, h - .04), mat, M=M)
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, h / 2), (w / 2, d / 2, h / 2))], inner=True, hp=12)
def chair(s, id, x, y, z, rz=0, tip=0, mat='furniture'):
    b = MB(); M = T(x, y, z + (.02 if not tip else .2), rz=rz) @ T(rx=tip); b.box((0, 0, .45), (.4, .4, .035), mat, ch=.006, M=M)
    for sx in (-1, 1):
        b.box((sx * .17, -.17, .22), (.04, .04, .44), mat, M=M); b.box((sx * .17, .17, .46), (.04, .04, .92), mat, M=M)
    for zz in (.6, .72, .86): b.box((0, .17, zz), (.34, .02, .06), mat, M=M)
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .25), (.19, .19, .25))], inner=True, hp=6)
def bed(s, id, x, y, z, rz=0, mat='furniture', two=False, sheet='bedding'):
    b = MB(); M = T(x, y, z, rz=rz); H = 1.7 if two else .85
    for sy in (-1, 1):
        for sx in (-1, 1): b.box((sx * .42, sy * .98, H / 2), (.06, .06, H), mat, M=M)
        b.box((0, sy * .98, .5), (.84, .03, .45), mat, ch=.005, M=M)
    for lv in ((.38, 1.32) if two else (.38,)):
        for sx in (-1, 1): b.box((sx * .42, 0, lv - .04), (.03, 1.94, .16), mat, M=M)
        grid(b, -.4, .4, -.94, .94, lambda X, Y: lv + .11 * min(1, (.4 - abs(X)) * 9, (.94 - abs(Y)) * 9) + .012 * nz(X * 9, Y * 7), sheet, 6, 12, M=M); grid(b, -.45, .45, -.96, .42, lambda X, Y: lv + .145 * min(1, max(-.4, (.44 - abs(X)) * 7)) + .02 * nz(X * 6 + 2, Y * 5), 'blanket', 8, 12, M=M); b.box((0, .74, lv + .15), (.6, .34, .11), sheet, (6, 0, 0), ch=.05, M=M)
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .28), (.45, 1, .28))] + ([mbox(M, (0, 0, 1.3), (.45, 1, .1))] if two else []), inner=True, hp=30)
def shelf(s, id, x, y, z, w=1.2, h=1.9, rz=0, rows=4, pic='goods', mat='furniture'):
    b = MB(); M = T(x, y, z, rz=rz)
    for sx in (-1, 1): b.box((sx * w / 2, 0, h / 2), (.035, .3, h), mat, M=M)
    b.box((0, .14, h / 2), (w, .02, h), mat, grain=0, M=M)
    for i in range(rows + 1): b.box((0, 0, .06 + (h - .1) * i / rows), (w, .3, .03), mat, M=M)
    for i in range(rows): r = SIGN[pic]; k = 330 if pic == 'books' else 235; q = (i * 71 + int(x * 13)) % max(1, int(r[2] - r[0] - w * k)); r = (r[0] + q, r[1], r[0] + q + int(w * k), r[3]); hh = (h - .1) / rows * .8; sign(b, r, (0, -.05, .075 + (h - .1) * i / rows + hh / 2), w - .06, hh, M)
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, h / 2), (w / 2, .16, h / 2))], inner=True, hp=26)
def rug(s, id, x, y, z, w, d, rz=0):
    b = MB(); grid(b, -w / 2, w / 2, -d / 2, d / 2, lambda X, Y: .012 + .008 * nz(X * 4, Y * 4), 'rug', 8, 8, M=T(x, y, z, rz=rz)); s.put(b, id, 'window', 'wood', [box(x, y, z + .01, w / 2, d / 2, .01)], inner=True, ghost=True)
def pots(b, M):
    """Iron pot with soup, two enamel mugs and a plate. All have an inside, or they look cut open."""
    A = M @ T(.3, .1); b.lathe([(0, 0), (.09, 0), (.12, .045), (.122, .11), (.13, .118), (.12, .121), (.112, .112), (.11, .075)], 'iron', 16, M=A); b.lathe([(.112, .078), (0, .08)], 'leather', 16, M=A); [b.tube([(sg * .12, -.035, .095), (sg * .15, -.03, .1), (sg * .155, 0, .1), (sg * .15, .03, .1), (sg * .12, .035, .095)], .006, 'iron', 5, M=A) for sg in (-1, 1)]
    for x, y, a in ((-.2, -.15, 40), (.05, .22, 200)):
        C = M @ T(x, y, rz=a); b.lathe([(0, 0), (.034, 0), (.039, .006), (.041, .086), (.043, .09), (.0385, .09), (.0365, .084), (.035, .012), (0, .01)], 'enamel', 14, M=C); b.tube([(.039, 0, .074), (.058, 0, .076), (.068, 0, .06), (.064, 0, .038), (.04, 0, .024)], .0045, 'enamel', 5, M=C)
    b.lathe([(0, 0), (.075, 0), (.13, .02), (.132, .024), (.126, .024), (.078, .007), (0, .006)], 'enamel', 18, M=M @ T(-.45, .08))
def oven(s, x, y, z, zs, w=1.7, d=1.5, h=1.95, rz=-90, stack=(.0, .0), back=0, flank=0):
    """Big whitewashed baking oven with a glowing fire; its chimney goes on up through the roof. back, flank: how far it is to the walls behind it and beside it (negative = on its left), bricked up so that no thin gap is left."""
    M = T(x, y, z, rz=rz); b = MB();
    if back: b.box((0, d / 2 + back / 2 - .03, h / 2 - .02), (w - .1, back + .06, h - .04), 'plaster', M=M)
    if flank: b.box((math.copysign(w / 2 + abs(flank) / 2 - .03, flank), back / 2 + .05, h / 2 - .02), (abs(flank) + .06, d - .1 + back - .1, h - .04), 'plaster', M=M)
    X, Y, e, q = w / 2 - .05, d / 2, .05, random.Random(5); rx, rh, zc, z0, deep, L = .36, .3, .92, .685, .55, 0
    foot = [(-X, -Y), (X, -Y), (X + e, e - Y), (X + e, Y - e), (X, Y), (-X, Y), (-X - e, Y - e), (-X - e, e - Y)]
    for i in range(8):
        p, r = foot[i], foot[(i + 1) % 8]; l = math.dist(p, r)
        if i: quad(b, [(*p, 0), (*r, 0), (*r, h), (*p, h)], 'plaster', M, [(L, 0), (L + l, 0), (L + l, h), (L, h)])
        L += l
    for x0, x1, a0, a1 in ((-X, X, 0, z0), (-X, -rx, z0, zc), (rx, X, z0, zc)): quad(b, [(x0, -Y, a0), (x1, -Y, a0), (x1, -Y, a1), (x0, -Y, a1)], 'plaster', M)
    ts = np.linspace(0, math.pi, 13); arc = [(math.cos(t) * rx, math.sin(t) * rh + zc) for t in ts]; out = [(math.cos(t) * k, math.sin(t) * k + zc) for t in ts for k in (min(X / max(1e-6, abs(math.cos(t))), (h - zc) / max(1e-6, math.sin(t))),)]
    for i in range(12):
        g = [arc[i], out[i], out[i + 1], arc[i + 1]]; side = lambda p: abs(abs(p[0]) - X) < 1e-4
        if side(out[i]) != side(out[i + 1]): g.insert(2, (math.copysign(X, out[i][0] + out[i + 1][0]), h))
        b.add([(p[0], -Y, p[1]) for p in g], [tuple(range(len(g)))], [[tuple(p) for p in g]], 'plaster', False, M)
    hole = [(rx, z0), *arc, (-rx, z0)]; b.add([(p[0], y_, p[1]) for p in hole for y_ in (-Y, deep / 2 - Y, deep - Y)], [(3 * i + k, 3 * i + 3 + k, 3 * i + 4 + k, 3 * i + 1 + k) for i in range(len(hole) - 1) for k in (0, 1)], [[(0, 0), (.1, 0), (.1, .27), (0, .27)] for _ in range(2 * len(hole) - 2)], 'soot', True, M); b.add([(p[0], deep - Y, p[1]) for p in hole], [tuple(range(len(hole)))], [hole], 'dark', False, M); quad(b, [(-rx, -Y, z0), (rx, -Y, z0), (rx, deep - Y, z0), (-rx, deep - Y, z0)], 'brick', M, cell=.3)
    b.box((0, -.05, h + .02), (w + .08, d + .06, .07), 'brick', ch=.01, M=M); b.box((0, -d / 2 - .18, .32), (w * .8, .4, .64), 'brick', ch=.015, M=M); b.box((0, -d / 2 - .18, .66), (w * .84, .44, .05), 'stone', ch=.01, M=M)
    def stone(p):  # one brick of the arch: four corners seen from the front, sticking out a little
        v = [(k[0], y_, k[1]) for y_ in (-Y - .045, .03 - Y) for k in p]; f = [(0, 1, 2, 3)] + [(k, k + 4, (k + 1) % 4 + 4, (k + 1) % 4) for k in range(4)]; o = q.uniform(0, 3); b.add(v, f, [[(v[k][0] + v[k][1] + o, v[k][2] + o) for k in g] for g in f], 'brick', False, M)
    at = lambda t, r: (math.cos(t) * (rx + r), math.sin(t) * (rh + r) + zc)
    for i in range(11): t0, t1 = math.pi * i / 11 + .012, math.pi * (i + 1) / 11 - .012; stone([at(t0, -.006), at(t0, .13), at(t1, .13), at(t1, -.006)])
    for sg in (-1, 1):
        for k in range(3): z1, z2 = z0 + .005 + k * .0783, z0 + .078 + k * .0783; xa, xb = sorted((sg * (rx - .006), sg * (rx + .13))); stone([(xa, z1), (xb, z1), (xb, z2), (xa, z2)])
    for k in range(4): b.tube([(-.24 + q.uniform(-.05, .05), .16 - Y + k * .09, z0 + .035 + .02 * (k % 2)), (.22 + q.uniform(-.05, .05), .2 - Y + k * .08, z0 + .05)], .034, 'dark', 6, M=M)
    for k in range(16): rock(b, (q.uniform(-.25, .25), q.uniform(.08, .45) - Y, z0 + q.uniform(.01, .045)), q.uniform(.03, .05), k, (1, 1, .7), 'ember', 6, 4, M=M)
    hx, hz = w * .31, h - .31; b.box((hx, -Y - .008, hz), (.24, .03, .2), 'iron', ch=.006, M=M); b.box((hx, -Y - .026, hz), (.18, .02, .14), 'iron', ch=.007, M=M); [b.tube([(hx - .1, -Y - .03, hz + g - .018), (hx - .1, -Y - .03, hz + g + .018)], .009, 'iron', 6, M=M) for g in (-.045, .045)]; b.tube([(hx + .066, -Y - .03, hz), (hx + .066, -Y - .062, hz)], .007, 'brass', 6, M=M); b.sphere((hx + .066, -Y - .068, hz), .015, 'brass', 8, 6, M=M)
    s.put(b, 'oven', 'chimney', 'brick', [mbox(M, (flank / 2, back / 2 - .1, h / 2), (w / 2 + abs(flank) / 2, d / 2 + .1 + back / 2, h / 2))], hp=800); s.mark('lamp', *(M @ V((0, -d / 2 - .5, .95)))); c = M @ V((stack[0], stack[1], 0)); chimney(s, c.x, c.y, z + h + .05, zs)
def pots_shelf(s, *a): pass
def crossrail(b, M, L, z, mat='white'):
    for zz in (z + .06, z + .8): b.box((L / 2, 0, zz), (L, .05, .06), mat, M=M)
    a = math.degrees(math.atan2(.7, L)); H = math.hypot(L, .7)
    for sg in (-1, 1): b.box((L / 2, 0, z + .43), (H, .035, .04), mat, (0, sg * a, 0), M=M)

# ------------------------------------------------------------------ red farmhouse
def farmhouse():
    s = Set('farmhouse'); W, D, F, Z = 10.4, 6.8, .55, 3.35; P = 40; S, E, N, O = sides(W, D); th = .17; win = lambda c: (c, 1.0, F + .85, F + 2.2)
    wall(s, 's', S, W, F, Z, [win(1.7), win(3.5), win(7.3), win(9.0)], [(5.3, 1.04, 2.05)], 'red', 'wallpaper', th, seed=1); wall(s, 'e', E, D, F, Z, [win(2.0), win(4.8)], (), 'red', 'wallpaper', th, seed=2); wall(s, 'n', N, W, F, Z, [win(1.8), win(5.4), win(8.4)], [(3.4, 1.04, 2.05)], 'red', 'wallpaper', th, seed=3); wall(s, 'w', O, D, F, Z, [win(1.8), win(4.8)], (), 'red', 'wallpaper', th, seed=4)
    aw = [(D / 2, .8, Z + .75, Z + 1.65)]; gable(s, 'ge', E, D, Z, P, 'red', 'planks', th, 4, aw, seed=5); gable(s, 'gw', O, D, Z, P, 'red', 'planks', th, 4, aw, seed=6)
    for k, M in (('ge', E), ('gw', O)): trims(s, k + 't', M, D, -th / 2 - .02, Z + .02, .04, .16, over=0)
    door(s, 'door', S, 5.3, 1.01, 2.03, th, 'door', 100, -1, F); door(s, 'back', N, 3.4, 1.01, 2.03, th, 'door', 98, 1, F)
    # rooms: living room west, hall and bedroom east
    x = 1.25; wall(s, 'p', T(x, -D / 2 + .09, rz=90), D - .18, F, Z, (), [(1.0, 1.04, 2.0), (5.6, 1.04, 2.0)], 'wallpaper2', 'wallpaper', .12, 1.4, 2, None, (0, 0), None, 7, hp=90); wall(s, 'q', T(x + .06, .35), W / 2 - x - .15, F, Z, (), [(3.1, 1.04, 2.0)], 'wallpaper2', 'wallpaper2', .12, 1.4, 2, None, (0, 0), None, 8, hp=90)
    floor(s, 'fl', -W / 2 + .05, W / 2 - .05, -D / 2 + .05, D / 2 - .05, F, 1, 1); floor(s, 'at', -W / 2 + .07, W / 2 - .07, -D / 2 + .07, D / 2 - .07, Z + .1, 6, 3, th=.13, mat='planks', kind='beam', hole=(-2.015, -1.385, 1.815, 2.445), hp=60)
    gable_roof(s, W, D, Z, P, .55, .5, 5, 2, snow=.2, cover='tar', bare=lambda x, y, sd: nz(x * .7 + sd, y * .8) * 1.3 - .55 if sd < 0 else nz(x * .6, y * .7 + 4) * 1.2 - .75)
    oven(s, -1.7, 2.53, F, (Z + 1.1, 7.4), rz=0, stack=(0, -.4), back=.08); rubs = [(-3.4, -1.6), (-3.4, 1.6), (0, -1.6), (3.4, -1.6), (3.4, 1.6)]
    # stone footing, porch, snow against the walls
    b = MB()
    for M, L in ((S, W), (E, D), (N, W), (O, D)): quad(b, [(-.06, -.06, -.9), (L + .06, -.06, -.9), (L + .06, -.06, F + .01), (-.06, -.06, F + .01)], 'stone', M); quad(b, [(-.06, -.06, F), (L + .06, -.06, F), (L + .06, .14, F), (-.06, .14, F)], 'stone', M)
    for g in outline(W + .1, D + .1, .8, (('s', -1.5, 1.7), ('n', 1.1, 2.6))): drift(b, g, 1.1, .5, 2)
    s.put(b, 'base', 'fixed', 'rock', [box(0, 0, F / 2 - .2, W / 2 + .05, D / 2 + .05, F / 2 + .19)]); px, pw, pd = .1, 2.7, 1.75; b = MB(); Y = -D / 2 - pd
    for k in range(9): b.box((px - pw / 2 + pw * (k + .5) / 9, Y + pd / 2 - .03, F - .03), (pw / 9 - .008, pd, .05), 'planks', grain=1)
    for sx in (-1, 1):
        for y in (Y + .12, -D / 2 - .3): b.box((px + sx * (pw / 2 - .1), y, .22), (.16, .16, .5), 'stone')
    for i in range(3): b.box((px, Y - .14 - i * .28, F - .17 * (i + 1) - .02), (1.5, .32, .05), 'planks', ch=.006, grain=0); pillow(b, px - .75, px + .75, Y - .29 - i * .28, Y - .0 - i * .28, F - .17 * (i + 1), .035, seed=i)
    s.put(b, 'porch', 'fixed', 'wood', [box(px, Y + pd / 2, F - .17, pw / 2, pd / 2, .17)] + [box(px, Y - .14 - i * .28, F - .17 * (i + 1) - .16, .75, .16, .165) for i in range(3)])
    for k, sx in enumerate((-1, 1)): b = MB(); X = px + sx * (pw / 2 - .1); b.box((X, Y + .12, F + 1.15), (.12, .12, 2.3), 'white', ch=.012); b.box((X, Y + .12, F + 2.2), (.2, .2, .1), 'white', ch=.01); crossrail(b, T(X, Y + .15, 0, rz=90), pd - .2, F); s.put(b, f'post{k}', 'wall', 'wood', [box(X, Y + .12, F + 1.1, .08, .08, 1.1), box(X, Y + pd / 2, F + .45, .04, pd / 2, .42)], hp=40)
    with s.at(T(px, Y + pd / 2 + .1, rz=90), 'k'):
        gable_roof(s, pd + .2, pw, F + 2.35, 32, .25, .1, 1, 1, snow=.16, x0=-pd / 2 - .35, x1=pd / 2 - .12, edge=(1, 0), hp=45); b = MB(); t = math.tan(rad(32)); quad(b, [(-pd / 2 - .1, pw / 2, F + 2.36), (-pd / 2 - .1, -pw / 2, F + 2.36), (-pd / 2 - .1, 0, F + 2.34 + pw / 2 * t), (-pd / 2 - .1, 0, F + 2.35 + pw / 2 * t)], 'white', None, [(0, 0), (pw, 0), (pw / 2, .8), (pw / 2, .8)]); b.box((-pd / 2 - .09, 0, F + 2.33), (.1, pw, .13), 'white'); s.put(b, 'front', 'panel', 'wood', [box(-pd / 2 - .1, 0, F + 2.55, .04, pw / 4, .3)], hp=30)
    b = MB()
    for i in range(3): b.box((W / 2 - 3.4, D / 2 + .2 + i * .28, F - .17 * (i + 1) + .02), (1.3, .32, .06), 'stone', ch=.01)
    s.put(b, 'bstep', 'fixed', 'rock', [box(W / 2 - 3.4, D / 2 + .2 + i * .28, F - .17 * (i + 1) - .13, .65, .16, .17) for i in range(3)])
    # furniture
    def spread(b, M): pots(b, M)
    table(s, 'tab', -3.2, -1.2, F, 1.9, .85, 0, extra=spread); bench(s, 'b1', -3.2, -2.0, F, 1.8); bench(s, 'b2', -3.2, -.4, F, 1.8); rug(s, 'rug', -3.3, .72, F, 2.6, .85, 0); shelf(s, 'sh', -4.95, .1, F, 1.2, 1.9, 90, 4, 'goods'); bed(s, 'bed', 4.0, 2.72, F, -90); bed(s, 'bed2', 2.5, .96, F, 90); chair(s, 'ch', 2.5, 2.9, F, 200); shelf(s, 'bk', 2.4, .1, F, 1.0, 1.6, 0, 4, 'books'); table(s, 'tb2', 3.2, -2.9, F, 1.1, .5); chair(s, 'ch2', -4.5, 2.6, F, 40); rug(s, 'rug2', 3.2, 1.8, F, 1.5, .8, 90)
    lamp(s, -3.2, -1.2, F + 1.85); lamp(s, 3.2, -1.4, F + 1.95, 'lamp2'); lamp(s, 3.2, 1.9, F + 1.95, 'lamp3')
    for i, (a, c) in enumerate(rubs): rubble(s, f'heap{i}', a, c, 3.2, 3.0, .6, ('red', 'white', 'planks', 'wallpaper'), F, 16, i)
    s.mark('door', px, Y - 1, 0); return s

# ------------------------------------------------------------------ log cabin, sauna
def cabin():
    s = Set('cabin'); W, D, F = 7.2, 5.4, .27; S, E, N, O = sides(W, D); Z = .3; n = 12; TOP = Z + n * .2 + .1; w = lambda c: (c, .9, .8, 1.74)
    logwall(s, 's', S, W, Z, n, wins=[w(.75), w(5.4)], doors=[(3.0, 1.04, 1.95)], seed=1, sill=True); logwall(s, 'e', E, D, Z, n, wins=[w(2.0)], lift=.1, seed=2, sill=True); logwall(s, 'n', N, W, Z, n, wins=[w(2.1), w(5.4)], seed=3, sill=True); logwall(s, 'w', O, D, Z, n, wins=[w(3.3)], lift=.1, seed=4, sill=True); door(s, 'door', S, 3.0, 1.0, 1.93, .29, 'planks', 112, -1, Z, 'wood', .08)
    loggable(s, 'ge', E, D, TOP + .02, 32, seed=1); loggable(s, 'gw', O, D, TOP + .02, 32, seed=2); gable_roof(s, W, D, TOP, 32, .55, .5, 4, 2, snow=.22, eave='wood')
    for i, x in enumerate((-1.2, 1.2)): b = MB(); log(b, 'y', -D / 2 - .2, D / 2 + .2, (x, TOP + .02), .1, 911 + i); s.put(b, f'tie{i}', 'beam', 'log', [box(x, 0, TOP + .02, .09, D / 2, .09)])
    floor(s, 'fl', -W / 2, W / 2, -D / 2, D / 2, F); b = MB()
    for g in outline(W + .1, D + .1, .8, (('s', -1.4, .2),)): drift(b, g, 1.0, .5, 5)
    for x in np.linspace(-W / 2, W / 2, 6):
        for y in (-D / 2, D / 2):
            if y > 0 or abs(x + .6) > 1.05: rock(b, (x + R.uniform(-.1, .1), y, .04), .3, int(x * 7 + y), (1.2, .8, .9))  # none in the doorway
    b.box((-.6, -D / 2 - .42, .04), (1.2, .5, .22), 'wood', ch=.02); pillow(b, -1.2, 0, -D / 2 - .66, -D / 2 - .18, .15, .04); s.put(b, 'base', 'fixed', 'wood', [box(0, 0, -.12, W / 2 - .1, D / 2 - .1, .385), box(-.6, -D / 2 - .42, -.15, .6, .25, .3)])
    oven(s, 2.75, 1.75, F, (4.0, 5.2), 1.3, 1.25, 1.6, 0, back=.27, flank=.14); table(s, 'tab', -2.2, -.7, F, 1.5, .8, extra=pots); bench(s, 'be', -2.2, -1.5, F, 1.4); bench(s, 'be2', -2.2, .1, F, 1.4); bed(s, 'bed', -3.0, 1.55, F, 180, two=True); rug(s, 'rug', .5, .3, F, 2.2, .8, 12); lamp(s, -1.2, -.35, F + 1.95)
    for i, x in enumerate((-2.4, 0, 2.4)):
        for j, y in enumerate((-1.35, 1.35)): rubble(s, f'heap{i}{j}', x, y, 2.7, 3.0, .42, ('planks', 'wood'), .18, 9, i * 3 + j, 6)
    s.mark('door', -.6, -D / 2 - 1, 0); return s
def sauna():
    s = Set('sauna'); W, D, F, Z, n = 4.4, 3.4, .22, .24, 10; S, E, N, O = sides(W, D); TOP = Z + n * .2 + .1
    logwall(s, 's', S, W, Z, n, wins=[(1.1, .55, .95, 1.45)], doors=[(3.1, 1.02, 1.92)], seed=11, mat='oldlog', cut=1.1, sill=True); logwall(s, 'e', E, D, Z, n, lift=.1, seed=12, mat='oldlog', cut=1.1, sill=True); logwall(s, 'n', N, W, Z, n, wins=[(3.0, .5, 1.0, 1.4)], seed=13, mat='oldlog', cut=1.1, sill=True); logwall(s, 'w', O, D, Z, n, lift=.1, seed=14, mat='oldlog', cut=1.1, sill=True); door(s, 'door', S, 3.1, .99, 1.9, .29, 'planks', 98, 1, Z, 'wood', .08)
    loggable(s, 'ge', E, D, TOP + .02, 30, seed=5, mat='oldlog'); loggable(s, 'gw', O, D, TOP + .02, 30, seed=6, mat='oldlog'); gable_roof(s, W, D, TOP, 30, .45, .5, 2, 2, snow=.24, x1=W / 2 + 1.5, eave='wood'); floor(s, 'fl', -W / 2, W / 2, -D / 2, D / 2, F); b = MB()
    for g in outline(W + .1, D + .1, .7, (('s', .2, 1.7),)): drift(b, g, .9, .45, 8)
    for x in np.linspace(-W / 2, W / 2, 4):
        for y in (-D / 2, D / 2):
            if y > 0 or abs(x - .9) > 1.0: rock(b, (x, y, .02), .28, int(x * 9 + y), (1.2, .9, .9))  # none in the doorway
    b.box((.9, -D / 2 - .36, .02), (1.0, .45, .16), 'wood', ch=.02); s.put(b, 'base', 'fixed', 'wood', [box(0, 0, -.12, W / 2 - .1, D / 2 - .1, .335), box(.9, -D / 2 - .36, -.18, .5, .22, .27)])
    for k, y in enumerate((-D / 2 + .1, D / 2 - .1)): b = MB(); log(b, 'x', 0, 2.05, (0, 0), .07, 71 + k, M=T(W / 2 + 1.25, y, -.1, ry=-90)); s.put(b, f'post{k}', 'wall', 'log', [box(W / 2 + 1.25, y, 1.05, .07, .07, 1.05)], hp=60)
    b = MB() # woodpile under the overhang
    for r in range(7):
        for k in range(10): rr = R.uniform(.055, .085); log(b, 'y', -.3, .3, (0, 0), rr, r * 31 + k, mat='birch', seg=6, M=T(W / 2 + .42 + (r % 2) * .05, -1.25 + k * .165 + (r % 2) * .08, .1 + r * .145, rz=0) @ T(rz=90))
    s.put(b, 'pile', 'panel', 'wood', [box(W / 2 + .44, -.45, .55, .32, .9, .5)], hp=70); b = MB(); b.box((-1.75, 1.05, .55), (.6, .6, .62), 'iron', ch=.02)
    for k in range(16): rock(b, (-1.75 + R.uniform(-.22, .22), 1.05 + R.uniform(-.22, .22), .92 + R.uniform(0, .12)), .1, k, seg=6, rings=4)
    b.box((-1.75, .74, .5), (.3, .02, .22), 'iron', ch=.005); b.box((-1.75, .728, .5), (.2, .01, .12), 'ember'); b.tube([(-1.75, 1.25, .8), (-1.75, 1.25, 4.1)], .07, 'iron', 10); b.lathe([(.12, 4.1), (.0, 4.2)], 'iron', 10, M=T(-1.75, 1.25)); s.put(b, 'kiuas', 'chimney', 'steel', [box(-1.75, 1.05, .6, .3, .3, .45)], hp=300); s.mark('smoke', -1.75, 1.25, 4.35); s.mark('lamp', -1.75, .45, .55); b = MB()
    for k, (y0, z) in enumerate(((.35, .65), (.95, 1.1))):
        for i in range(4): b.box((.55, y0 + i * .13, z), (2.5, .11, .035), 'lumber', ch=.005)
        for x in (-.6, .5, 1.7): b.box((x, y0 + .2, z / 2 + .1), (.07, .5, z - .2), 'lumber')
    s.put(b, 'lauteet', 'panel', 'wood', [box(.55, .55, .45, 1.25, .25, .22), box(.55, 1.15, .65, 1.25, .25, .45)], inner=True); b = MB(); b.lathe([(0, 0), (.14, 0), (.17, .28), (.155, .28), (.13, .03), (0, .03)], 'lumber', 12, M=T(-.9, -.6, F)); s.put(b, 'bucket', 'panel', 'wood', [box(-.9, -.6, F + .14, .15, .15, .14)], inner=True, hp=4)
    lamp(s, .9, -.7, 1.85); rubble(s, 'heap0', -1, 0, 2.2, 3.0, .4, ('planks', 'wood'), .14, 8, 3, 6); rubble(s, 'heap1', 1.1, 0, 2.2, 3.0, .4, ('planks', 'wood'), .14, 8, 4, 6); return s

# ------------------------------------------------------------------ hay barn a tank can hide in, wood shed, outhouse
def barn():
    s = Set('barn'); W, D, n, st = 11.4, 7.4, 13, .245; S, E, N, O = sides(W, D); TOP = .1 + n * st; big = [(W / 2, 3.5, 2.95)]
    kw = dict(step=st, r=.112, mat='oldlog', cross=.3, group=6, frames=False, cut=1.5); logwall(s, 's', S, W, .06, n, doors=big, seed=21, **kw); logwall(s, 'n', N, W, .06, n, doors=big, seed=23, **kw); logwall(s, 'e', E, D, .06, n, lift=.12, seed=22, **kw); logwall(s, 'w', O, D, .06, n, lift=.12, seed=24, wins=[(D / 2, 1.2, 1.9, 2.6)], **kw)
    loggable(s, 'ge', E, D, TOP + .1, 34, st, .112, 'oldlog', 3); loggable(s, 'gw', O, D, TOP + .1, 34, st, .112, 'oldlog', 4, hatch=(.95, .8, 1.95)); gable_roof(s, W, D, TOP, 34, .7, .6, 5, 2, snow=.2, under='barn', cover='shingle', eave='barn', bare=lambda x, y, sd: nz(x * .55 + sd * 2, y * .6 + 1) * 1.4 - .55)
    for i, x in enumerate((-1.95, 1.95)): b = MB(); log(b, 'y', -D / 2 - .25, D / 2 + .25, (x, TOP), .13, 31 + i, mat='oldlog'); s.put(b, f'tie{i}', 'beam', 'log', [box(x, 0, TOP, .11, D / 2, .11)])
    for i, (M, x, hg) in enumerate(((S, W / 2 - 1.75, -1), (S, W / 2 + 1.75, 1), (N, W / 2 - 1.75, -1), (N, W / 2 + 1.75, 1))):
        b = MB(); L = M @ T(x, -.2, 0) @ T(rz=hg * -1 * (118 if i % 3 else 95) * (1)) if False else M @ T(x + hg * .88, -.2, 0); b = MB()
        for k in range(8): b.box((-.77 + k * .22, 0, 1.5), (.2, .035, 2.8 + R.uniform(-.06, .06)), 'barn', grain=2, M=L)
        for z in (.5, 1.5, 2.5): b.box((0, -.04, z), (1.72, .04, .14), 'barn', M=L)
        b.box((0, -.04, 1.5), (2.55, .035, .12), 'barn', (0, 48 * hg, 0), M=L); s.put(b, f'leaf{i}', 'door', 'wood', [mbox(L, (0, 0, 1.5), (.88, .04, 1.4))], hp=40)
    b = MB(); grid(b, -W / 2 + .1, W / 2 - .1, -D / 2 + .1, D / 2 - .1, lambda x, y: .1 + .03 * nz(x * 1.3, y * 1.5), 'earth', 12, 8, skirt=-.1)
    for g in outline(W + .1, D + .1, .8, (('s', -2, 2), ('n', -2, 2))): drift(b, g, 1.3, .7, 9)
    s.put(b, 'base', 'fixed', 'wood', [box(0, 0, -.2, W / 2 - .2, D / 2 - .2, .28)])
    for i, (x, y, w, d, h) in enumerate(((-4.0, 1.5, 3.0, 4.0, 2.1), (4.1, 2.0, 2.8, 3.0, 1.5), (4.3, -2.2, 2.2, 2.2, .7))): b = MB(); grid(b, x - w / 2, x + w / 2, y - d / 2, y + d / 2, lambda X, Y: .03 + h * max(0, 1 - abs((X - x) / w * 2) ** 3) ** .7 * max(0, 1 - abs((Y - y) / d * 2) ** 3) ** .7 * (.85 + .2 * nz(X * 2 + i, Y * 2)), 'hay', 16, 16); s.put(b, f'hay{i}', 'panel', 'hay', [box(x, y, h * .3, w * .4, d * .4, h * .3), box(x, y, h * .72, w * .28, d * .28, h * .16)], hp=150)
    U = TOP + .19; b = MB(); M = T(-.86, -.45, 0, ry=-14)  # leans on the tie beam, up to the hay loft
    for sy in (-1, 1): b.tube([(0, sy * .22, 0), (0, sy * .2, 4.55)], .035, 'wood', 6, M=M)
    for k in range(14): b.tube([(0, -.24, .3 + k * .31), (0, .24, .3 + k * .31)], .02, 'wood', 6, M=M)
    s.put(b, 'ladder', 'panel', 'wood', [mbox(M, (0, 0, 2.27), (.04, .24, 2.27))], inner=True, hp=10)
    for k, (ya, yb) in enumerate(((-3.5, -1.2), (-1.2, 1.2), (1.2, 3.5))):
        b = MB(); m = round((yb - ya) / .2); [b.box(((-5.58 - 1.82) / 2, ya + (yb - ya) * (i + .5) / m, U - .025), (3.76, (yb - ya) / m - .012, .05), 'barn', grain=0) for i in range(m)]; [log(b, 'y', ya + .02, yb - .02, (x, U - .13), .075, 60 + k * 5 + i, mat='oldlog') for i, x in enumerate((-4.7, -3.3))]; s.put(b, f'loft{k}', 'beam', 'wood', [box((-5.6 - 1.82) / 2, (ya + yb) / 2, U - .05, 1.89, (yb - ya) / 2, .05)], hp=70)
    b = MB(); [b.tube([(-1.95, a, U + h), (-1.95, c, U + h)], .035, 'oldlog', 7) for a, c in ((-3.3, -1.0), (.1, 3.3)) for h in (.45, .9)]; [b.box((-1.95, y, U + .47), (.08, .08, .94), 'wood') for y in (-3.3, -2.1, -1.0, .1, 1.7, 3.3)]; s.put(b, 'lrail', 'window', 'wood', [box(-1.95, (a + c) / 2, U + .47, .04, (c - a) / 2, .47) for a, c in ((-3.3, -1.0), (.1, 3.3))], hp=16)
    for i, (x, y, w, d, h) in enumerate(((-4.4, 2.3, 2.3, 2.2, 1.0), (-4.7, -2.6, 1.7, 1.6, .7))): b = MB(); grid(b, x - w / 2, x + w / 2, y - d / 2, y + d / 2, lambda X, Y: U + .02 + h * max(0, 1 - abs((X - x) / w * 2) ** 3) ** .7 * max(0, 1 - abs((Y - y) / d * 2) ** 3) ** .7 * (.85 + .2 * nz(X * 2 + i, Y * 2)), 'hay', 14, 14); s.put(b, f'lhay{i}', 'panel', 'hay', [box(x, y, U + h * .3, w * .38, d * .38, h * .3)], inner=True, hp=110)
    b = MB(); G = O @ T(D / 2, 0, TOP + .1); [b.box((sx * .5, 0, 1.375), (.09, .3, 1.27), 'wood', M=G) for sx in (-1, 1)]; [b.box((0, 0, z), (1.09, .3, .09), 'wood', M=G) for z in (.78, 1.97)]; L = G @ T(-.56, -.17, -.35, rz=8); [b.box((-.12 - k * .235, 0, 1.375), (.225, .03, 1.15), 'barn', grain=2, M=L) for k in range(4)]; [b.box((-.47, -.03, z), (.9, .035, .1), 'barn', M=L) for z in (1.0, 1.75)]; s.put(b, 'hatch', 'window', 'wood', [mbox(L, (-.47, 0, 1.375), (.46, .03, .57))], ghost=True, hp=20); b = MB()
    for sy in (-1, 1): b.lathe([(.42, -.03), (.47, -.03), (.47, .03), (.42, .03), (.42, -.03)], 'wood', 18, M=T(3.6, -.5 + sy * .55, .47, rx=90)); [b.box((3.6 + math.cos(a) * .22, -.5 + sy * .55, .47 + math.sin(a) * .22), (.42, .03, .035), 'wood', (0, -math.degrees(a), 0)) for a in np.linspace(0, 6.28, 9)[:-1]]
    b.box((3.4, -.5, .66), (2.2, .9, .05), 'barn'); b.tube([(4.4, -.8, .66), (5.4, -.7, .3)], .03, 'wood', 6); b.tube([(4.4, -.2, .66), (5.4, -.3, .3)], .03, 'wood', 6); [b.box((3.4, -.5 + sy * .44, .86), (2.2, .03, .36), 'barn') for sy in (-1, 1)]; s.put(b, 'cart', 'panel', 'wood', [box(3.4, -.5, .55, 1.1, .5, .5)], inner=True, hp=40)
    for i, x in enumerate((-3.8, 0, 3.8)):
        for j, y in enumerate((-1.8, 1.8)): rubble(s, f'heap{i}{j}', x, y, 3.7, 3.5, .5, ('barn', 'wood'), .04, 9, i * 3 + j + 40, 7)
    return s
def firewood(b, x0, x1, y, z0, h, L=.45, seed=0, step=.145):
    q = random.Random(seed); r = 0
    while z0 + r * step < h:
        x = x0 + (.07 if r % 2 else 0)
        while x < x1 - .05:
            a = q.uniform(0, 360); rr = q.uniform(.07, .095); ln = L * q.uniform(.92, 1.05); yy = y + q.uniform(-.03, .03); M = T(x + .07, yy, z0 + r * step + .07, ry=a); t = [(0, -rr * .55)] + [(math.cos(k) * rr, math.sin(k) * rr - rr * .35) for k in (.35, 1.05, 1.57, 2.1, 2.8)]; v = [(p[0], -ln / 2, p[1]) for p in t] + [(p[0], ln / 2, p[1]) for p in t]; m = len(t); f = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))]; uv = [[(p[0], p[1]) for p in t], [(p[0], p[1]) for p in t[::-1]]]; b.add(v, f, uv, 'cutwood', False, M)
            for k in range(m): k2 = (k + 1) % m; b.add([v[k], v[m + k], v[m + k2], v[k2]], [(0, 1, 2, 3)], [[(0, k * .05), (ln, k * .05), (ln, k * .05 + .05), (0, k * .05 + .05)]], 'birch' if 1 <= k <= 4 else 'cutwood', False, M)
            x += q.uniform(.135, .165)
        r += 1
def woodshed():
    s = Set('woodshed'); W, D = 4.6, 2.2; b = MB()
    for i in range(4):
        for y, h in ((-D / 2, 2.5), (D / 2, 1.9)): log(b, 'x', 0, h + .1, (0, 0), .075, i * 3 + int(y * 9), M=T(-W / 2 + W * i / 3, y, -.1, ry=-90), mat='oldlog')
    s.put(b, 'posts', 'wall', 'log', [box(-W / 2 + W * i / 3, y, h / 2, .07, .07, h / 2) for i in range(4) for y, h in ((-D / 2, 2.5), (D / 2, 1.9))], hp=120)
    for i in range(3):
        b = MB(); x = -W / 2 + W * (i + .5) / 3
        for k in range(8): b.box((x, D / 2 + .05, .2 + k * .21), (W / 3 - .01, .028, .19), 'barn', (R.uniform(-1, 1), R.uniform(-1, 1), 0))
        s.put(b, f'back{i}', 'panel', 'wood', [box(x, D / 2 + .05, .95, W / 6, .03, .88)], hp=35); b = MB(); firewood(b, x - W / 6 + .08, x + W / 6 - .08, .62, .05, 1.65 - i * .25, .5, i); firewood(b, x - W / 6 + .08, x + W / 6 - .08, .08, .05, 1.35 - i * .4, .5, i + 9); s.put(b, f'stack{i}', 'panel', 'log', [box(x, .35, .75 - i * .15, W / 6 - .08, .52, .72 - i * .15)], hp=130)
    M = Matrix.Translation((0, D / 2 + .35, 1.95)) @ Matrix.Rotation(rad(180), 4, 'Z') @ Matrix.Rotation(rad(15), 4, 'X'); slope(s, 'r', M, -W / 2 - .3, W / 2 + .3, D + .9, 3, 1, .2, 'barn', eave='barn'); b = MB(); log(b, 'x', 0, .5, (0, 0), .24, 5, mat='pinebark', M=T(-.9, -1.9, 0, ry=-90)); M = T(-.86, -1.9, .5, 0, 24, 30); b.tube([(0, 0, 0), (.02, 0, .72)], .018, 'lumber', 7, squash=1.5, M=M); b.box((-.07, 0, .06), (.2, .035, .1), 'steel', ch=.012, M=M); s.put(b, 'block', 'panel', 'wood', [box(-.9, -1.9, .26, .23, .23, .26)], hp=40); b = MB(); drift(b, outline(W, D + .1, .7)[0][14:22] if False else [(x, D / 2 + .08, 0, 1) for x in np.linspace(-W / 2 - .2, W / 2 + .2, 8)], 1.0, .7, 3); s.put(b, 'snow', 'fixed', 'wood', [box(0, D / 2 + .3, .1, W / 2, .2, .1)]); return s
def outhouse():
    """Small, but a soldier must get out again as easily as in: a wide doorway, and the door swung right out of the way."""
    s = Set('outhouse'); W = 1.55; H = 2.3; S, E, N, O = sides(W, W); kw = dict(th=.06, step=2, levels=2, trim=None, seed=61, hp=30, mat='wood'); under = lambda y: H - .1 + (W / 2 + .25 - y) * math.tan(rad(12))  # the walls reach up to the sloping roof
    wall(s, 's', S, W, .1, under(-W / 2), (), [(W / 2, .98, 1.98)], 'redv', 'planks', **kw); wall(s, 'e', E, W, .1, H, (), (), 'redv', 'planks', top=lambda x: under(x - W / 2), **kw); wall(s, 'n', N, W, .1, under(W / 2), (), (), 'redv', 'planks', **kw); wall(s, 'w', O, W, .1, H, (), (), 'redv', 'planks', top=lambda x: under(W / 2 - x), **kw); door(s, 'door', S, W / 2, .96, 1.96, .06, 'white', 124, 1, .1, 'white', .07); b = MB()
    b.box((0, 0, .06), (W, W, .1), 'planks'); se = MB(); se.box((0, .5, .33), (W - .1, .44, .46), 'planks', ch=.01); se.lathe([(.14, .0), (.0, .0)], 'dark', 14, M=T(0, .49, .566)); s.put(se, 'seat', 'panel', 'wood', [box(0, .5, .33, W / 2 - .08, .22, .23)], inner=True, hp=40)
    for g in outline(W, W, .4, (('s', -.7, .7),)): drift(b, g, .7, .45, 4)
    s.put(b, 'base', 'fixed', 'wood', [box(0, 0, .0, W / 2, W / 2, .11)]); slope(s, 'r', Matrix.Translation((0, W / 2 + .25, H - .1)) @ Matrix.Rotation(rad(180), 4, 'Z') @ Matrix.Rotation(rad(12), 4, 'X'), -W / 2 - .2, W / 2 + .2, W + .6, 1, 1, .2, 'planks', eave='white'); return s

# ------------------------------------------------------------------ village shop with a flat upstairs
def shop():
    s = Set('shop'); W, D, F, U, Z = 11.2, 8.2, .45, 3.65, 6.35; S, E, N, O = sides(W, D); th = .18; w2 = lambda c: (c, .95, U + .8, U + 2.05); big = lambda c: (c, 1.75, F + .65, F + 2.45); w1 = lambda c: (c, .95, F + .9, F + 2.2); k = dict(th=th, step=1.6, levels=4, out='mint', inn='plaster')
    wall(s, 's', S, W, F, Z, [big(2.0), big(9.2), w2(1.8), w2(4.3), w2(6.9), w2(9.4)], [(5.6, 1.5, 2.3)], seed=1, **k); wall(s, 'e', E, D, F, Z, [w1(2.0), w1(5.6), w2(2.0), w2(5.8)], (), seed=2, **k); wall(s, 'n', N, W, F, Z, [w1(3.0), w2(2.2), w2(5.6), w2(9.0)], [(1.35, 1.04, 2.05)], seed=3, **k); wall(s, 'w', O, D, F, Z, [w2(2.4), w2(6.0), w1(6.0)], (), seed=4, **k)
    P = 33; aw = [(D / 2, .8, Z + .7, Z + 1.6)]; gable(s, 'ge', E, D, Z, P, 'mint', 'planks', th, 4, aw, seed=5); gable(s, 'gw', O, D, Z, P, 'mint', 'planks', th, 4, aw, seed=6)
    for k_, (M, L) in enumerate(((S, W), (E, D), (N, W), (O, D))): trims(s, f'bm{k_}', M, L, -th / 2 - .02, U + .02, .04, .2, 1.6); trims(s, f'bt{k_}', M, L, -th / 2 - .02, Z - .02, .04, .18, 1.6)
    b = MB(); b.box((0, -D / 2 - .2, U + .12), (5.2, .07, .66), 'white', ch=.01); sign(b, SIGN['shop'], (0, -D / 2 - .24, U + .12), 5.1, .6); [b.box((x, -D / 2 - .14, U + .12), (.06, .14, .4), 'iron') for x in (-2.2, 2.2)]; s.put(b, 'sign', 'panel', 'wood', [box(0, -D / 2 - .18, U + .12, 2.6, .1, .33)], hp=25)
    doubledoor(s, 'd', S, 5.6, 1.48, 2.28, th, 'door', 100, F)
    door(s, 'back', N, 1.35, 1.01, 2.03, th, 'door', 98, -1, F); x = 2.0; wall(s, 'p', T(x, -D / 2 + .1, rz=90), D - .2, F, U - .1, (), [(5.0, 1.04, 2.05)], 'plaster', 'plaster', .13, 1.7, 2, None, (0, 0), None, 7, hp=90); wall(s, 'q', T(-W / 2 + .1, 1.75), W / 2 + x - .15, F, U - .1, (), [(6.6, 1.04, 2.05)], 'plaster', 'plaster', .13, 1.7, 2, None, (0, 0), None, 8, hp=90); wall(s, 'u', T(.6, -D / 2 + .1, rz=90), D - .2, U, Z, (), [(3.2, 1.04, 2.0)], 'wallpaper', 'wallpaper2', .13, 1.7, 2, None, (0, 0), None, 9, hp=80)
    floor(s, 'fl', -W / 2 + .05, W / 2 - .05, -D / 2 + .05, D / 2 - .05, F); n = 16; rise = U - F; sx0 = -W / 2 + .95; hole = (sx0 + 1.1, sx0 + n * .27 + .05, 2.95, 4.0); floor(s, 'up', -W / 2 + .07, W / 2 - .07, -D / 2 + .07, D / 2 - .07, U, 6, 4, kind='beam', hole=hole, hp=70, mat='floor', th=.1); floor(s, 'at', -W / 2 + .07, W / 2 - .07, -D / 2 + .07, D / 2 - .07, Z + .1, 6, 3, kind='beam', mat='planks', hp=55, th=.13); stairs(s, 'stair', T(sx0, 3.47, F, rz=-90), .95, rise, n, .27, 1); b = MB()
    for xx in np.arange(hole[0], hole[1] - .5, .9): b.box((xx, 2.92, U + .45), (.05, .05, .9), 'wood')
    b.box(((hole[0] + hole[1]) / 2 - .25, 2.92, U + .92), (hole[1] - hole[0] - .5, .06, .05), 'wood', ch=.01); s.put(b, 'rail', 'panel', 'wood', [box((hole[0] + hole[1]) / 2 - .25, 2.92, U + .47, (hole[1] - hole[0]) / 2 - .25, .03, .47)], hp=14, inner=True)
    gable_roof(s, W, D, Z, P, .55, .5, 5, 2, snow=.2, cover='tar', bare=lambda x, y, sd: nz(x * .5 + sd * 3, y * .7) * 1.3 - .6); chimney(s, 3.4, 1.2, F, (U - .12, Z - .02, 9.9), .62)
    b = MB()
    for M, L in ((S, W), (E, D), (N, W), (O, D)): quad(b, [(-.06, -.06, -.9), (L + .06, -.06, -.9), (L + .06, -.06, F + .01), (-.06, -.06, F + .01)], 'stone', M); quad(b, [(-.06, -.06, F), (L + .06, -.06, F), (L + .06, .14, F), (-.06, .14, F)], 'stone', M)
    for g in outline(W + .1, D + .1, .8, (('s', -1.6, 1.6), ('n', 3.4, 5.4))): drift(b, g, 1.0, .5, 12)
    st = [box(0, -D / 2 - .5, F / 2 - .1, 1.5, .5, F / 2 + .08)]; b.box((0, -D / 2 - .52, F / 2 - .1), (3.0, 1.0, F + .16), 'stone', ch=.02)
    for i in range(2): b.box((0, -D / 2 - 1.17 - i * .3, F - .17 * (i + 1) - .25), (2.6, .32, .5), 'stone', ch=.015); st.append(box(0, -D / 2 - 1.17 - i * .3, F - .17 * (i + 1) - .25, 1.3, .16, .25))
    for i in range(3): b.box((W / 2 - 1.35, D / 2 + .22 + i * .28, F - .16 * i - .3), (1.3, .32, .56), 'stone', ch=.015); st.append(box(W / 2 - 1.35, D / 2 + .22 + i * .28, F - .16 * i - .3, .65, .16, .28))
    s.put(b, 'base', 'fixed', 'rock', [box(0, 0, F / 2 - .2, W / 2 + .05, D / 2 + .05, F / 2 + .19), *st])
    b = MB(); b.box((-.6, -.5, F + .5), (4.6, .6, 1.0), 'painted', ch=.01); b.box((-.6, -.5, F + 1.02), (4.8, .74, .05), 'darkwood', ch=.01); b.lathe([(0, 0), (.12, 0), (.12, .02), (.02, .05), (.02, .24)], 'brass', 12, M=T(.6, -.5, F + 1.05)); b.box((.6, -.5, F + 1.3), (.5, .03, .03), 'brass'); [b.lathe([(0, 0), (.09, .02), (.1, .035)], 'brass', 10, M=T(.6 + q * .24, -.5, F + 1.14)) for q in (-1, 1)]; b.lathe([(0, 0), (.09, 0), (.1, .2), (.07, .26), (.07, .28)], 'plaster', 10, M=T(-1.6, -.5, F + 1.05)); b.box((-2.4, -.5, F + 1.13), (.35, .25, .16), 'cutwood', ch=.01); s.put(b, 'counter', 'panel', 'wood', [box(-.6, -.5, F + .52, 2.4, .36, .52)], inner=True, hp=60)
    for i, xx in enumerate((-4.3, -2.9, -1.5)): shelf(s, f'sh{i}', xx, 1.5, F, 1.3, 2.3, 0, 5)
    for i, y in enumerate((-.62, .72)): shelf(s, f'sw{i}', -W / 2 + .3, y, F, 1.3, 2.1, 90, 5)
    b = MB()
    for i, (xx, yy, h) in enumerate(((-4.6, -3.2, .85), (-3.9, -3.3, .85), (3.0, -3.3, .6), (3.75, -3.2, .6))): b.lathe([(0, 0), (.24, 0), (.3, h * .5), (.25, h), (.23, h - .03), (0, h - .03)], 'lumber', 14, M=T(xx, yy, F)); [b.lathe([(.27, 0), (.285, .02), (.275, .05)], 'iron', 14, M=T(xx, yy, F + h * q)) for q in (.15, .78)]
    s.put(b, 'tubs', 'panel', 'wood', [box(xx, yy, F + h / 2, .24, .24, h / 2) for xx, yy, h in ((-4.6, -3.2, .85), (-3.9, -3.3, .85), (3.0, -3.3, .6), (3.75, -3.2, .6))], inner=True, hp=30); table(s, 'desk', 4.6, -2.6, F, 1.5, .75, 90); chair(s, 'dch', 3.9, -2.4, F, 100); shelf(s, 'bk', 2.35, -1.4, F, 1.2, 2.0, 90, 5, 'books'); table(s, 'ut', -3.2, -2.4, U, 1.6, .85, extra=pots); chair(s, 'uc1', -3.2, -1.6, U, 10); chair(s, 'uc2', -4.3, -2.3, U, 95); bench(s, 'ub', -3.2, -3.2, U, 1.4); bed(s, 'ubed', 4.9, 2.6, U, 180); bed(s, 'ubed2', 4.9, -2.8, U, 0); rug(s, 'ur', 3.0, -.2, U, 2.4, .85, 90); shelf(s, 'ubk', 1.05, 2.8, U, 1.2, 1.7, 90, 4, 'books'); rug(s, 'ur2', -2.6, .4, U, 2.4, .85)
    lamp(s, -.6, -1.4, F + 2.0); lamp(s, 4.0, -2.2, F + 2.0, 'lamp2'); lamp(s, -3.2, -2.4, U + 1.75, 'lamp3'); lamp(s, 3.4, 0, U + 1.75, 'lamp4'); lamp(s, -2.2, 2.6, F + 2.1, 'lamp5')
    for i, xx in enumerate((-3.6, 0, 3.6)):
        for j, y in enumerate((-2.0, 2.0)): rubble(s, f'heap{i}{j}', xx, y, 3.5, 3.7, .75, ('mint', 'white', 'planks', 'wallpaper'), F, 18, i * 3 + j)
    s.mark('door', 0, -D / 2 - 2, 0); return s

# ------------------------------------------------------------------ wooden church with a bell tower one can climb
def church():
    s = Set('church'); L, W, F, Z, P = 15.0, 8.6, .5, 5.0, 42; tw, X = 3.9, -7.5  # built with the nave along x and the tower in the west, then turned to face the front
    with s.at(T(rz=90)):
        S, E, N, O = sides(L, W); th = .2; k = dict(th=th, step=1.9, levels=3, out='ochre', inn='whitewall'); tall = lambda c: (c, 1.05, 1.9, 4.2); wk = dict(winkw=dict(panes=(2, 5), casing=.14)); ws = [tall(c) for c in (2.0, 5.0, 8.4, 11.8)]
        wall(s, 's', S, L, F, Z, ws, (), seed=1, **k, **wk); wall(s, 'n', N, L, F, Z, [tall(L - c) for c in (2.0, 5.0, 8.4, 11.8)], (), seed=3, **k, **wk); wall(s, 'e', E, W, F, Z, [(W / 2 - 2.6, .9, 2.0, 3.9), (W / 2 + 2.6, .9, 2.0, 3.9)], (), seed=2, **k, **wk); wall(s, 'w', O, W, F, Z, (), [(W / 2 - .35, 1.5, 2.6)], seed=4, **k)
        gable(s, 'ge', E, W, Z, P, 'ochre', 'planks', th, 4, [(W / 2, 1.0, Z + 1.1, Z + 2.2)], seed=5, winkw=dict(panes=(2, 2), casing=.12)); gable(s, 'gw', O, W, Z, P, 'ochre', 'planks', th, 4, (), seed=6); gable_roof(s, L, W, Z, P, .5, .35, 5, 2, snow=.17, cover='tar', x0=X + .12, edge=(0, 1), bare=lambda x, y, sd: nz(x * .5 + sd * 2 + 1, y * .6) * 1.3 - .35)
        for k_, (M, l) in enumerate(((S, L), (E, W), (N, L), (O, W))): trims(s, f'corn{k_}', M, l, -th / 2 - .03, Z - .06, .08, .24, over=.05)
        for i, x in enumerate((-4.4, -1.4, 1.6, 4.6)): b = MB(); b.box((x, 0, Z), (.22, W, .24), 'white', ch=.012, grain=1); s.put(b, f'tie{i}', 'beam', 'wood', [box(x, 0, Z, .11, W / 2, .12)], hp=80)
        # tower
        H, B, TOP = 7 * 1.33 + F, 0, 0; B = H; TOP = B + 2.9; cx = X - tw / 2 + .05
        with s.at(T(cx, 0), 't'):
            q = sides(tw, tw); kt = dict(th=.18, step=1.95, out='ochre', inn='planks', corner=(False, False)); kc = dict(kt, corner=(True, True)); op = [(tw / 2, 1.9, B + .95, B + 2.45)]; tall2 = [(tw / 2, .6, 5.6, 7.0)]; lv = 7
            for i, nm in ((0, 's'), (2, 'n')): wall(s, nm, q[i], tw, F, B, tall2, (), levels=5, seed=11 + i, **kc, winkw=dict(panes=(2, 3))); wall(s, nm + 'U', q[i], tw, B, TOP, op, (), levels=2, seed=21 + i, **kc, frames=False); panel_open(s, nm + 'o', q[i], *op[0], .18)
            wall(s, 'w', q[3], tw, F, B, [(tw / 2, .7, 3.7, 4.7)], [(tw / 2, 1.5, 2.5)], levels=5, seed=14, **kt); wall(s, 'wU', q[3], tw, B, TOP, op, (), levels=2, seed=24, **kt, frames=False); panel_open(s, 'wo', q[3], *op[0], .18); wall(s, 'e', q[1], tw, Z + .02, B, (), (), levels=3, seed=15, **kt); wall(s, 'eU', q[1], tw, B, TOP, op, (), levels=2, seed=25, **kt, frames=False); panel_open(s, 'eo', q[1], *op[0], .18)
            doubledoor(s, 'd', q[3], tw / 2, 1.48, 2.48, .18, 'blue', 100, F)
            b = MB(); r = .82; pts = [(math.cos(a) * r, math.sin(a) * r) for a in np.linspace(0, 2 * math.pi, 25)[:-1]]; b.add([(tw / 2 + p[0], -.13, 8.35 + p[1]) for p in pts], [tuple(range(24))], [[((128 + p[0] / r * 124) / 1024, 1 - (800 - p[1] / r * 124) / 1024) for p in pts]], 'signs', False, q[3]); b.lathe([(r, -.03), (r + .09, -.03), (r + .09, .05), (r, .05)], 'white', 24, M=q[3] @ T(tw / 2, -.12, 8.35, rx=90)); s.put(b, 'clock', 'window', 'wood', [mbox(q[3], (tw / 2, 0, 8.35), (.8, .15, .8))], ghost=True)
            for z, n_ in ((B - .12, 'b1'), (TOP - .1, 'b2')):
                for k_, M in enumerate(q): trims(s, f'{n_}{k_}', M, tw, -.13, z, .1, .2, 1.95, over=.08)
            a0 = tw / 2 - .09; w_ = .86; c_ = a0 - w_ / 2; fk = dict(kind='beam', hp=90); floor(s, 'bf', -a0, a0, -a0, -a0 + w_, B, 2, 1, **fk); floor(s, 'bg', -a0, a0 - w_, -a0 + w_, a0 - w_, B, 2, 1, **fk); floor(s, 'bh', -a0, -a0 + w_, a0 - w_, a0, B, 1, 1, **fk); run = (2 * a0 - 2 * w_) / 7
            for i in range(7):  # flights run round the walls: south, east, north, west ...
                z = F + i * 1.33; A = [0, 90, 180, 270][i % 4]; R_ = T(rz=A); stairs(s, f'st{i}', R_ @ T(-a0 + w_, -c_, z, rz=-90), w_, 1.33, 7, run, 1, hp=90, kind='panel')
                if i < 6: b = MB(); zz = z + 1.33; b.box((c_, -c_, zz - .03), (w_ + .02, w_ + .02, .06), 'floor', grain=0, M=R_); b.box((c_, -c_, zz - .12), (w_, .1, .12), 'wood', M=R_); s.put(b, f'ld{i}', 'panel', 'wood', [mbox(R_, (c_, -c_, zz - .05), (w_ / 2, w_ / 2, .05))], hp=90)
            b = MB(); b.box((0, 0, TOP - .2), (tw - .2, .18, .2), 'wood', ch=.01); b.box((.35, 0, TOP - .32), (.09, .22, .09), 'iron', ch=.01); b.lathe([(0, .62), (.1, .6), (.17, .5), (.21, .25), (.3, .06), (.38, 0), (.36, 0), (.26, .1), (.0, .45)], 'brass', 20, M=T(.35, 0, TOP - .96)); b.tube([(.35, 0, TOP - .6), (.35, 0, TOP - 1.0)], .025, 'iron', 6); s.put(b, 'bell', 'beam', 'steel', [box(0, 0, TOP - .2, tw / 2 - .1, .09, .1), box(.35, 0, TOP - .65, .3, .3, .31)], hp=160)
            b = MB(); e = tw / 2 + .38; rings = [(e, TOP + .02), (e * .62, TOP + 1.15), (.42, TOP + 5.6), (.06, TOP + 7.6)]
            for j, ((r0, z0), (r1, z1)) in enumerate(zip(rings, rings[1:])):
                b = MB() if j else b; sn = MB()
                for M in (T(), T(rz=90), T(rz=180), T(rz=270)): quad(b, [(-r0, -r0, z0), (r0, -r0, z0), (r1, -r1, z1), (-r1, -r1, z1)], 'shingle', M, [(-r0, 0), (r0, 0), (r1, z1 - z0 + r0 - r1), (-r1, z1 - z0 + r0 - r1)]); quad(b, [(r0 - .05, -r0 + .05, z0 - .02), (-r0 + .05, -r0 + .05, z0 - .02), (-r1, -r1 + .06, z1 - .05), (r1, -r1 + .06, z1 - .05)], 'planks', M)
                if j == 0:
                    for M in (T(), T(rz=90), T(rz=180), T(rz=270)): b.box((0, -r0, z0 - .06), (2 * r0, .05, .16), 'white', M=M)
                    b.box((0, 0, z0 - .08), (2 * r0 - .02, 2 * r0 - .02, .03), 'planks')
                h = (z0 + z1) / 2; m = (r0 + r1) / 2 * .8; s.put(b, f'sp{j}', 'roof', 'wood', [box(0, 0, h, m, m, (z1 - z0) / 2)], hp=150)
            b = MB(); zt = TOP + 7.5; b.tube([(0, 0, zt), (0, 0, zt + 1.5)], .035, 'iron', 8); b.box((0, 0, zt + 1.05), (.06, .75, .06), 'iron', ch=.01); b.box((0, 0, zt + .35), (.18, .18, .18), 'brass', ch=.05); s.put(b, 'cross', 'panel', 'steel', [box(0, 0, zt + .7, .05, .3, .75)], hp=40)
        b = MB(); xs = (X - tw + .05, L / 2)
        for M, l in ((S, L), (E, W), (N, L), (O, W)): quad(b, [(-.08, -.08, -.6), (l + .08, -.08, -.6), (l + .08, -.08, F + .01), (-.08, -.08, F + .01)], 'stone', M); quad(b, [(-.08, -.08, F), (l + .08, -.08, F), (l + .08, .16, F), (-.08, .16, F)], 'stone', M)
        for M in sides(tw, tw): M = T(cx, 0) @ M; quad(b, [(-.08, -.08, -.6), (tw + .08, -.08, -.6), (tw + .08, -.08, F + .01), (-.08, -.08, F + .01)], 'stone', M); quad(b, [(-.08, -.08, F), (tw + .08, -.08, F), (tw + .08, .16, F), (-.08, .16, F)], 'stone', M)
        for g in outline(L + .1, W + .1, .9, (('w', -2.6, 2.6),)): drift(b, g, 1.2, .6, 14)
        st = []
        for i in range(3): b.box((cx - tw / 2 - .3 - i * .32, 0, F - .17 * i - .3), (.36, 2.6 + i * .3, .58), 'stone', ch=.015); st.append(box(cx - tw / 2 - .24 - i * .32, 0, F - .17 * i - .3, .24, 1.3 + i * .15, .29))
        s.put(b, 'base', 'fixed', 'rock', [box(0, 0, F / 2 - .4, L / 2 + .05, W / 2 + .05, F / 2 + .39), box(cx, 0, F / 2 - .4, tw / 2 + .05, tw / 2 + .05, F / 2 + .39), *st]); floor(s, 'fl', -L / 2 + .05, L / 2 - .05, -W / 2 + .05, W / 2 - .05, F, board=.24); floor(s, 'tfl', cx - tw / 2 + .05, cx + tw / 2, -tw / 2 + .05, tw / 2 - .05, F)
        for i in range(6):
            for j, y in enumerate((-2.35, 2.35)): x = -5.2 + i * 1.35; b = MB(); b.box((x, y, F + .44), (.36, 2.5, .04), 'pew', grain=1); b.box((x - .19, y, F + .62), (.04, 2.5, .6), 'pew', grain=1, r=(0, -6, 0)); [b.box((x - .03, y + q * 1.24, F + .46), (.46, .05, .92), 'pew', ch=.01) for q in (-1, 1)]; s.put(b, f'pew{i}{j}', 'panel', 'wood', [box(x - .02, y, F + .46, .23, 1.27, .46)], inner=True, hp=24)
        b = MB(); b.box((5.6, 0, F + .09), (3.2, W - .5, .18), 'floor', grain=1); s.put(b, 'dais', 'fixed', 'wood', [box(5.6, 0, F + .09, 1.6, W / 2 - .25, .09)], inner=True); b = MB(); b.box((6.3, 0, F + .68), (.8, 2.2, 1.0), 'bedding', ch=.02); [b.lathe([(.05, 0), (.03, .04), (.015, .08), (.015, .3), (.03, .31)], 'brass', 10, M=T(6.3, y, F + 1.18)) or b.lathe([(.012, .31), (.02, .5), (.0, .56)], 'flame' if False else 'plaster', 8, M=T(6.3, y, F + 1.18)) for y in (-.8, .8)]; b.box((6.3, 0, F + 1.55), (.05, .07, .75), 'brass', ch=.008); b.box((6.3, 0, F + 1.7), (.05, .42, .07), 'brass', ch=.008); s.put(b, 'altar', 'panel', 'wood', [box(6.3, 0, F + .68, .4, 1.1, .5)], inner=True, hp=60); b = MB(); b.box((4.6, 2.9, F + 1.35), (.95, .95, 1.0), 'blue', ch=.02); b.box((4.6, 2.9, F + .5), (.4, .4, .8), 'blue'); b.box((4.6, 2.9, F + 1.88), (1.08, 1.08, .08), 'white', ch=.015); s.put(b, 'pulpit', 'panel', 'wood', [box(4.6, 2.9, F + 1.0, .5, .5, .95)], inner=True, hp=50)
        grid(b := MB(), -7.2, 4.0, -.55, .55, lambda x, y: F + .012, 'rug', 22, 3); s.put(b, 'aisle', 'window', 'wood', [box(-1.5, 0, F + .02, 5.5, .5, .01)], inner=True, ghost=True); lamp(s, -4.4, 0, 3.4); lamp(s, 1.6, 0, 3.4, 'lamp2'); lamp(s, 4.6, -1.6, 2.9, 'lamp3'); lamp(s, cx - 1.1, 1.1, 2.9, 'lamp4')
        for i, x in enumerate((-5.5, -1.8, 1.9, 5.6)):
            for j, y in enumerate((-2.1, 2.1)): rubble(s, f'heap{i}{j}', x, y, 3.6, 4.0, .8, ('ochre', 'white', 'planks'), F, 16, i * 3 + j + 50)
        rubble(s, 'heapt', cx, 0, 3.7, 3.7, 1.3, ('ochre', 'planks', 'shingle'), F, 20, 71); s.mark('door', cx - tw / 2 - 2, 0, 0)
    return s
def panel_open(s, id, M, x, w, z0, z1, th):
    """White frame round an opening without glass."""
    f = MB()
    for y in (-th / 2 - .012, th / 2 + .012):
        for sx in (-1, 1): f.box((x + sx * (w / 2 + .05), y, (z0 + z1) / 2), (.12, .03, z1 - z0 + .04), 'white', ch=.005, M=M)
        f.box((x, y, z1 + .05), (w + .24, .036, .12), 'white', ch=.005, M=M); f.box((x, y, z0 - .04), (w + .24, .036, .1), 'white', ch=.005, M=M)
    s.put(f, id, 'window', 'wood', [mbox(M, (x, 0, (z0 + z1) / 2), (w / 2, th / 2, (z1 - z0) / 2))], ghost=True)

# ------------------------------------------------------------------ open sawmill
def sawmill():
    s = Set('sawmill'); W, D, Z, P = 14.0, 7.0, 3.5, 24; n = 5; xs = [-W / 2 + .2 + (W - .4) * i / (n - 1) for i in range(n)]
    for i, x in enumerate(xs):
        for j, y in enumerate((-D / 2, D / 2)):
            b = MB(); log(b, 'x', 0, Z + .1, (0, 0), .13, i * 7 + j, 'cut', 'cut', 'oldlog', M=T(x, y, -.1, ry=-90)); bx = [box(x, y, Z / 2, .12, .12, Z / 2)]
            for q in ((-1, 1) if 0 < i < n - 1 else ((1,) if i == 0 else (-1,))): b.box((x + q * .42, y, Z - .45), (1.15, .09, .11), 'wood', (0, 45 * q, 0))
            s.put(b, f'post{i}{j}', 'wall', 'log', bx, hp=150)
    for j, y in enumerate((-D / 2, D / 2)):
        for i in range(n - 1): b = MB(); log(b, 'x', xs[i] - (.4 if i == 0 else 0), xs[i + 1] + (.4 if i == n - 2 else 0), (y, Z + .1), .13, 50 + i * 3 + j, 'cut' if i == 0 else 'seam', 'cut' if i == n - 2 else 'seam', 'oldlog'); s.put(b, f'plate{i}{j}', 'beam', 'log', [box((xs[i] + xs[i + 1]) / 2, y, Z + .1, (xs[i + 1] - xs[i]) / 2, .12, .12)], hp=120)
    for i, x in enumerate(xs): b = MB(); log(b, 'y', -D / 2 - .3, D / 2 + .3, (x, Z + .3), .11, 80 + i, mat='oldlog'); h = D / 2 * math.tan(rad(P)); b.box((x, 0, Z + .3 + h / 2), (.14, .14, h), 'wood'); s.put(b, f'tie{i}', 'beam', 'log', [box(x, 0, Z + .3, .1, D / 2, .1)], hp=120)
    gable_roof(s, W, D, Z + .2, P, .8, .6, 5, 2, snow=.2, under='barn', cover='shingle', eave='barn', bare=lambda x, y, sd: nz(x * .6 + sd, y * .7 + 2) * 1.3 - .6)
    for i in range(n - 1):  # boarded back, open towards the lake
        b = MB(); a, e = xs[i] + .12, xs[i + 1] - .12
        for k in range(int((e - a) / .24)): b.box((a + .12 + k * .24, D / 2 + .13, 1.2 + R.uniform(-.05, .05)), (.21, .028, 2.4), 'barn', (R.uniform(-1, 1), R.uniform(-1, 1), 0), grain=2)
        for z in (.5, 1.9): b.box(((a + e) / 2, D / 2 + .08, z), (e - a + .2, .06, .12), 'barn')
        s.put(b, f'back{i}', 'panel', 'wood', [box((a + e) / 2, D / 2 + .12, 1.2, (e - a) / 2, .05, 1.2)], hp=45)
    b = MB(); grid(b, -W / 2 - .3, W / 2 + .3, -D / 2 - .3, D / 2 + .3, lambda x, y: .09 + .025 * nz(x * 1.1, y * 1.3), 'earth', 14, 7, skirt=-.1); s.put(b, 'ground', 'fixed', 'wood', [box(0, 0, -.2, W / 2 + .2, D / 2 + .2, .27)]); b = MB()
    for y in (-.75, .75): b.box((0, y, .75), (8.4, .16, .2), 'wood', ch=.01); [b.box((x, y, .33), (.16, .16, .66), 'wood') for x in np.linspace(-4, 4, 6)]
    for x in np.linspace(-4, 4, 6): b.box((x, 0, .55), (.12, 1.5, .12), 'wood')
    b.box((1.2, .2, .87), (2.0, 1.3, .06), 'steel', ch=.01); teeth = []; m = 44
    for k in range(m * 2): a = math.pi * k / m; r = .62 if k % 2 else .56; teeth.append((math.cos(a) * r, math.sin(a) * r))
    for sy in (-1, 1): b.add([(1.2 + p[0], .05 + sy * .004, 1.0 + p[1]) for p in teeth], [tuple(range(m * 2)) if sy < 0 else tuple(range(m * 2 - 1, -1, -1))], [[p for p in (teeth if sy < 0 else teeth[::-1])]], 'steel', False)
    b.lathe([(0, -.05), (.09, -.05), (.09, .05), (0, .05)], 'iron', 12, M=T(1.2, .05, 1.0, rx=90)); b.tube([(1.2, .05, 1.0), (1.2, 1.5, 1.0)], .035, 'iron', 8); b.lathe([(.3, -.09), (.34, -.09), (.34, .09), (.3, .09), (0, .02), (0, -.02), (.3, -.09)], 'iron', 20, M=T(1.2, 1.5, 1.0, rx=90)); s.put(b, 'bench', 'panel', 'steel', [box(0, 0, .5, 4.2, .85, .45), box(1.2, .05, 1.2, .6, .03, .35), box(1.2, 1.4, 1.0, .35, .2, .35)], hp=420)
    b = MB(); log(b, 'x', -4.2, .5, (0, 0), .24, 9, mat='pinebark', seg=11, M=T(0, -.12, 1.1)); s.put(b, 'cut', 'panel', 'log', [box(-1.85, -.12, 1.1, 2.35, .22, .22)], hp=170)
    for i, (x, y, l, nx, nz_, a) in enumerate(((4.4, 2.3, 4.0, 6, 7, 2), (4.6, -2.4, 3.6, 5, 4, -4), (-4.8, 2.5, 3.8, 6, 5, 1))): lumber(s, f'lum{i}', x, y, .05, l, nx, nz_, a, i)
    b = MB(); grid(b, .2, 3.4, -2.6, -.6, lambda X, Y: .03 + .6 * max(0, 1 - ((X - 1.8) / 1.6) ** 2) * max(0, 1 - ((Y + 1.6) / 1.0) ** 2) * (.9 + .1 * nz(X * 3, Y * 3)), 'lumber', 16, 10); s.put(b, 'dust', 'panel', 'hay', [box(1.8, -1.6, .2, .9, .6, .2)], hp=100); lamp(s, 0, -1.0, 2.6); lamp(s, 3.4, .6, 2.6, 'lamp2')
    for i, x in enumerate((-4.8, 0, 4.8)):
        for j, y in enumerate((-1.7, 1.7)): rubble(s, f'heap{i}{j}', x, y, 4.4, 3.3, .55, ('barn', 'wood', 'shingle'), .04, 12, i * 3 + j + 90, 4)
    return s
def lumber(s, id, x, y, z, l, nx, nz_, rz=0, seed=0, hp=110):
    q = random.Random(seed + 5); b = MB(); M = T(x, y, z, rz=rz); h = .05
    for k in range(nz_):
        for e in (-.36, 0, .36): b.box((e * l, 0, k * .1 + .02), (.06, nx * .19, .035), 'wood', M=M)
        for i in range(nx): b.box((q.uniform(-.09, .09), (i - (nx - 1) / 2) * .19, k * .1 + .065), (l * q.uniform(.94, 1.0), .165, h), 'lumber', (0, 0, q.uniform(-.7, .7)), grain=0, M=M)
    s.put(b, id, 'panel', 'log', [mbox(M, (0, 0, nz_ * .05), (l / 2, nx * .095, nz_ * .05))], hp=hp)
if __name__ == '__main__': main('houses', [farmhouse, cabin, sauna, barn, woodshed, outhouse, shop, church, sawmill])
