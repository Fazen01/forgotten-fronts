"""Builds the trees and plants of the palace park out of the leaves painted by autumn.py and writes public/assets/models/autumn.ffm.
python tools/gen/autumn_trees.py"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import autumn, summer_trees as M, forest_trees as T, jungle_trees as K
from forest_trees import Plant, V, UP, polar, nz, stem, feet, dead, at, spruce, bushy, tuft, litter, smooth, FROND1, HANG, FLAT, SPR, BEE, BIR, WOO, pi
K.CELLS = autumn.CELLS; K._hull.clear(); K.OUT = os.path.join(os.path.dirname(K.OUT), 'autumn.ffm'); K.TMP = os.path.join(os.path.dirname(K.TMP), 'autumn'); os.makedirs(K.TMP, exist_ok=True)
for k in autumn.CELLS:
    a, b = autumn.name(k), os.path.join(K.TMP, k + '.npz')
    if os.path.exists(a) and (not os.path.exists(b) or os.path.getmtime(a) > os.path.getmtime(b)): open(b, 'wb').write(open(a, 'rb').read())
OAK = 'j_bark'
def dome(seed, l, h, r0, low, W, cells, size=1.9, per=7, limbs=9, mat=OAK, el=(.12, 1.05), form=(.46, 1.), twist=.05, roots=5, sub=2, foot=.7, up=.35, puff=1.):
    """A tree that has had room on all sides, as in a park: a trunk, boughs that end where the outline of the crown is, and smaller ones between them.
    low: height of the lowest leaves; W: half its width; form: how high its widest place lies (share of the crown), and how pointed it is on top."""
    s = Plant(seed); R = s.R; H = h * .80; P, rad = stem(s, H, r0, mat, .010 + twist * .10, foot, 11, .22, r0 * .20, 9, .8, twist * h * .5, .80); roots and feet(s, r0, roots, mat, r0 * 3.4, .5); y0, y1 = low, h - size * .30; ym = y0 + (y1 - y0) * form[0]; c = V(0, ym, 0); tips = []
    edge = lambda y: W * (max(0, 1 - ((y - ym) / (y1 - ym)) ** 2) ** (.5 * form[1]) if y > ym else max(0, 1 - ((ym - y) / (ym - y0 + size * .5)) ** 2) ** .5)
    for i in range(limbs):
        q = (i + .5) / limbs; y = y0 + (y1 * .97 - y0) * q ** .92; a = i * 2.39996 + R.normal(0, .2); e_ = el[0] + (el[1] - el[0]) * q; r = max(.25, edge(y) - size * .36) * R.uniform(.88, 1.08); b = at(P, min(H * .98, max(h * .16, y - r * np.tan(e_)))); e = V(np.cos(a) * r, y + R.normal(0, .02) * h, np.sin(a) * r); Q = K.limb(s, b, e, r0 * (.46 - .28 * q), r0 * .07, l, mat, UP * np.linalg.norm(e - b) * .07 + R.normal(0, twist, 3) * r, 6); tips.append(e)
        for j in range(sub if r > 1.6 else 1):
            m = 2 + j if j < 3 else 3; a2 = a + (1 if j % 2 else -1) * R.uniform(.55, .95); y2 = min(y1, Q[m][1] + R.uniform(.02, .11) * h); r2 = max(.4, edge(y2) - size * .34) * R.uniform(.80, 1.02); f = V(np.cos(a2) * r2, y2, np.sin(a2) * r2); K.limb(s, Q[m], f, r0 * .17, r0 * .05, l, mat, n=4); tips.append(f)
    tips.append(V(P[-1][0], y1 - size * .15, P[-1][2])); K.limb(s, P[-1], tips[-1], r0 * .18, r0 * .05, l, mat, n=3); K.crown(s, l, tips, cells, size, size * .44 * puff, per, c - UP * (y1 - y0) * .12, up=up); s.whole(); return s
def birch(seed, l, h=16., cells=('birch', 'birchB', 'birch'), per=8): return M.birch(seed, l, h, .135, cells, per, .28, 14, .20)
def larch(seed, l, h=21., r0=.20, low=.22, wide=2.7):
    """Larch in the week when it is golden: a straight trunk, level branches with hanging twigs, light between them."""
    s = Plant(seed); R = s.R; P, rad = stem(s, h, r0, SPR, .005, .9, 9, .25, .012, 9, .8, .4); feet(s, r0, 4, SPR, .8); dead(s, P, 1.6, h * low, 6, (.5, 1.2)); y = h * low; c = 0; c0 = V(0, h * .5, 0)
    while y < h * .96:
        q = (y / h - low) / (1 - low); f = (1 - q) ** .85 * min(1, .6 + 2.6 * q) + .10; m = 5 if q < .7 else 4; a0 = R.uniform(0, 6.28)
        for i in range(m):
            a = a0 + i * 2 * pi / m + R.normal(0, .2); L = wide * f * R.uniform(.8, 1.15); b = at(P, y + R.uniform(-.2, .2)); d = polar(a, -.10 + .7 * q); e = b + d * L; L > .8 and K.limb(s, b, e, .035 * (1.2 - q), .008, l, SPR, -UP * L * .08, 4); n = max(1, round(L / .85))
            for j in range(n): t = (j + .75) / n; p = b + (e - b) * t; z = (1.35 - .45 * q) * R.uniform(.8, 1.15); s.thin(c, (.55, 1.25, 1.1), (.42, 1.35, 1.2)); c += 1; dd = nz(d * .65 + polar(a + (1 if j % 2 else -1) * R.uniform(.3, 1.2), 0) * .5 - UP * R.uniform(.1, .7)); s.card('larch', p - dd * z * .25, dd, z, UP + R.normal(0, .4, 3), 7, .4, (.1, .6), (.55, 1.), c0, .2, 1.05, .4)
        y += 1.10 - .55 * q
    s.whole()
    for i in range(3): s.card('larch', UP * (h - .9), nz(UP + polar(i * 2.1) * .2), 1.1, polar(i * 2.1), 7, .1, (.1, .3), (.8, 1.), c0, 0., .8, .4)
    return s
def poplar(seed, l, h=23., r0=.30, W=1.55):
    """Lombardy poplar: a yellow flame. Many boughs that all point at the sky."""
    s = Plant(seed); R = s.R; P, rad = stem(s, h * .95, r0, OAK, .006, .9, 10, .2, .02, 9, .8, .3, .85); feet(s, r0, 5, OAK, .9, .4); c = 0; ce = UP * h * .4
    for i in range(24):
        q = i / 23; y = h * (.07 + .82 * q); a = i * 2.39996 + R.normal(0, .2); L = h * (.15 - .05 * q) * R.uniform(.85, 1.1); r = W * (.55 + .55 * np.sin(pi * min(1, .12 + q * .95))) * R.uniform(.7, 1.0); b = at(P, y); e = b + polar(a) * r + UP * L; Q = K.limb(s, b, e, .05 * (1.3 - q), .012, l, OAK, polar(a) * r * .30, 5)
        for j in range(5): t = (.25 + .75 * j / 4) * (len(Q) - 1); m = min(len(Q) - 2, int(t)); p = Q[m] + (Q[m + 1] - Q[m]) * (t - m); z = R.uniform(1.15, 1.65) * (1.05 - .25 * q); s.thin(c, (.50, 1.35, 1.1), (.34, 1.5, 1.2)); c += 1; d = nz(UP * 1.1 + polar(a + R.normal(0, .8)) * .42); s.card(('birch', 'limeG', 'birchB')[c % 3], p - d * z * .35, d, z, polar(a) + R.normal(0, .4, 3), 7, .15, (.1, .45), (.55, 1.), ce, 0., .95, .5)
    s.whole(); s.card('birch', UP * (h - 1.3), UP, 1.5, polar(1.), 7, .05, (.2, .4), (.8, 1), ce, 0., .7, .4); return s
def cone(seed, l, h=3.6, r=1.05, cell='yew', ball=False, rows=8):
    """Yew clipped to a cone, or box to a ball: a dark closed body and short twigs that all lie on its surface."""
    s = Plant(seed); R = s.R; n = 12; ys = np.linspace(0, 1, 9); prof = (lambda t: (np.sin(np.clip(t * .94 + .06, 0, 1) * pi) ** .55) * r) if ball else (lambda t: r * (1 - t) ** .82 * (.80 + .20 * min(1, t * 9)) + .03); rr = [prof(t) for t in ys]; A = [[V(np.cos(j * 2 * pi / n) * q * .88, -.1 + (h * .97 + .1) * t, np.sin(j * 2 * pi / n) * q * .88) for j in range(n + 1)] for t, q in zip(ys, rr)]; s.skin(A, [[(j * .5, t * h * .6) for j in range(n + 1)] for t in ys], SPR, np.array([[(.34, 0, 0, 1)] * (n + 1)] * 9), ys); c = 0; ce = UP * h * .42
    for i in range(rows):
        t = (i + .35) / rows; q = prof(t); m = max(3, round(2 * pi * q / (.42 if not ball else .30))); sl = nz(V(prof(min(1, t + .08)) - prof(max(0, t - .08)), h * .16, 0))
        for j in range(m): a = (j + .5 * (i % 2)) * 2 * pi / m + R.normal(0, .05); out = polar(a); d = nz(polar(a) * sl[0] + UP * sl[1] + R.normal(0, .07, 3)); z = (.62 if not ball else .42) * R.uniform(.92, 1.12) * (1 if t < .8 else .8); s.thin(c, (.62, 1.22, 1.1), (.40, 1.42, 1.2)); c += 1; s.card(cell, V(out[0] * q, h * t, out[2] * q) - d * z * .28 - out * .05, d, z, nz(out + UP * .25), 6, .05, (.0, .06), (.46 + .3 * t, 1.), ce, .9, 1.1, .25)
    s.whole(); [s.card(cell, UP * (h * .93), nz(UP + polar(i * 2.1) * .25), .34 if not ball else .30, polar(i * 2.1), 6, .05, (0, .05), (.8, 1.), ce, .8, .9, .3) for i in range(3)]; s.feet = [[round(float(v), 2) for y in (0, .35, .7) for g in range(6) for v in V(0, h * y, 0) + polar(g * pi / 3) * prof(y) * .72]]; return s
def pot(seed, l, h=2.3, cells=('orange',), size=.72, r=.62):
    """An orange tree on a thin stem with a round head; its box stands in the map as a thing of its own."""
    s = Plant(seed); R = s.R; P, rad = stem(s, h * .55, .040, OAK, .004, .3, 7, .1, .032, 5, 1.2, .02, .2); c = UP * h * .74; ends = [c + polar(i * 2.39996, 1.2 - 2.1 * (i + .5) / 9) * r for i in range(9)]
    for e in ends: K.limb(s, P[-1], e, .018, .006, l, OAK, n=4)
    for i, e in enumerate(ends):
        for j in range(4): d = nz(e - c + R.normal(0, .5, 3) * r + UP * .2 * r); s.thin(i * 4 + j, (.6, 1.25, 1.1), (.45, 1.35, 1.2)); z = size * R.uniform(.85, 1.1); s.card(cells[(i + j) % len(cells)], e - d * z * .45, d, z, nz(e - c) + R.normal(0, .5, 3), 7, .2, (.05, .2), (.55, 1.), c, 0., 1.05, .5)
    s.whole(); return s
def kentia(seed, l, h=2.0, n=11, L=1.9):
    """Palm for a winter garden: green arching feathers out of one tub."""
    s = Plant(seed); R = s.R; [s.tube([polar(i * 2.1) * .06 - UP * .1, polar(i * 2.1) * .09 + UP * h * .16, polar(i * 2.1) * .12 + UP * h * .3], [.045, .04, .026], BEE, 6, (.7, 0, .3, 1)) for i in range(3)]
    for i in range(n): q = i / (n - 1); a = i * 2.39996 + R.normal(0, .1); z = L * R.uniform(.85, 1.1) * (1.05 - .25 * q); s.thin(i, (.7, 1.05, 1.15), (.5, 1.05, 1.35)); s.strip('palm', UP * h * (.24 - .06 * q) + polar(a) * .05, polar(a, 1.34 - .62 * q), z, z * .36, 5, FROND1, 1.05 + .45 * q, roll=R.normal(0, .2), sway=(.02, .4), ao=(.55, 1.))
    s.whole(); return s
def creeper(seed, l, w=4.2, h=3.6, n=9):
    """Red wild vine on a wall; lies in the plane z = 0, looks along +z, height 0 = the ground."""
    s = Plant(seed); R = s.R
    for i in range(4): x = (i - 1.5) * w * .15; s.tube([V(x * .5, -.1, .03), V(x * .9 + .1, h * .4, .03), V(x * 1.7, h * .85, .03)], [.028, .02, .008], OAK, 5, (.7, 0, .2, 1), k=1.2)
    for i in range(n):
        y = h * (.0 + .62 * (i / (n - 1))); x = (R.uniform(-.5, .5)) * w * .42 * (1.1 - .4 * i / n); z = R.uniform(1.7, 2.3); s.thin(i, (.7, 1.12, 1.1), (.55, 1.25, 1.2)); up_ = nz(V(R.normal(0, .12), 1, .02)); s.strip('creeper', V(x, y, .06 + .035 * (n - i)) - V(z * .5, 0, 0) + V(0, z * .42, 0), V(1, R.normal(0, .06), 0), z, z * .52, 3, ((-1, .02), (0, .05), (1, .0)), .0, roll=pi / 2, sway=(.02, .10), ao=(.72, 1.), flat=.3)
    s.whole(); return s
def shrub(seed, l, cells, h, n, spread, size, legs=3, mat=BEE):
    """A tall bush on a few stems."""
    s = Plant(seed); R = s.R
    for i in range(legs): a = i * 2.1 + R.normal(0, .3); K.limb(s, polar(a) * .08 - UP * .15, polar(a) * spread * R.uniform(.35, .6) + UP * h * R.uniform(.48, .62), .045, .015, 0, mat, UP * .1, 4)
    for i in range(n): a = i * 2.39996; q = np.sqrt((i + .4) / n); y = h * R.uniform(.10, .62) * (1.05 - .45 * q); d = nz(UP * .9 + polar(a) * q * 1.05 + R.normal(0, .14, 3)); s.thin(i, (.6, 1.18, 1.18), (.42, 1.3, 1.4)); s.card(cells[i % len(cells)], polar(a) * spread * q * .72 + UP * y, d, size * R.uniform(.8, 1.12), polar(a + R.normal(0, .5), .35), 7, R.uniform(.1, .4), (.06, .5), (.45, 1.), V(0, h * .30, 0), 0., 1.05, .6)
    s.whole(); return s
K.KINDS = {  # name: (builder, height, trunk radius, far, gone, how much it bends)
    'limeA': (lambda l: dome(1201, l, 20., .42, 2.6, 5.4, ('lime', 'lime', 'limeG'), 2.3, 7, 13, OAK, (.05, 1.15), (.40, .9)), 20.3, .46, 32, 0, .22), 'limeB': (lambda l: dome(1202, l, 14.5, .30, 2.5, 3.7, ('lime', 'limeG', 'lime'), 2.0, 6, 11, OAK, (.15, 1.15), (.42, .9)), 14.8, .33, 27, 0, .25), 'mapleR': (lambda l: dome(1203, l, 14., .31, 2.7, 5.0, ('mapleR', 'mapleR', 'mapleO'), 2.1, 7, 11, OAK, (.12, 1.1), (.45, 1.)), 14.3, .34, 30, 0, .22), 'mapleO': (lambda l: dome(1204, l, 16.5, .36, 3.0, 5.4, ('mapleO', 'mapleO', 'mapleR'), 2.2, 7, 12, OAK, (.12, 1.1), (.45, 1.)), 16.8, .4, 30, 0, .2),
    'oakA': (lambda l: dome(1205, l, 18., .66, 3.4, 8.8, ('oak', 'oakG', 'oak'), 2.6, 8, 13, OAK, (.02, 1.0), (.42, .8), .16, 7, 3, .8), 18.4, .72, 36, 0, .08), 'oakB': (lambda l: dome(1206, l, 15., .42, 3.2, 5.8, ('oakG', 'oak', 'oakG'), 2.3, 7, 11, OAK, (.05, 1.05), (.45, .9), .12, 6, 2), 15.3, .46, 32, 0, .14), 'chest': (lambda l: dome(1207, l, 16., .48, 2.1, 5.8, ('chest',), 2.4, 7, 13, OAK, (-.05, 1.1), (.38, .85)), 16.3, .52, 32, 0, .14), 'copper': (lambda l: dome(1208, l, 18., .50, 2.0, 6.2, ('copper',), 2.4, 7, 13, BEE, (.0, 1.15), (.36, .85)), 18.4, .56, 33, 0, .14),
    'birchA': (lambda l: birch(1209, l), 16, .15, 27, 0, .55), 'birchB': (lambda l: M.birch(1210, l, 12.5, .10, ('birchB', 'birch', 'birch'), 8, .26, 12, .19), 12.6, .12, 25, 0, .6), 'larch': (lambda l: larch(1211, l), 21, .22, 30, 0, .35), 'poplar': (lambda l: poplar(1212, l), 23.4, .34, 34, 0, .4), 'spruceA': (lambda l: spruce(1213, l, 20., .22, .14, 3.0, (.92, .55), 5, 8, 4, ('boughA',), 1., 1.8), 20.2, .25, 28, 0, .3), 'spruceB': (lambda l: spruce(1214, l, 12.5, .15, .10, 2.3, (.78, .46), 5, 4, 4, ('boughA',), 1., 1.5), 12.6, .17, 24, 0, .3),
    'apple': (lambda l: dome(1215, l, 5.4, .15, 1.75, 2.5, ('apple', 'apple', 'hornb'), 1.25, 6, 8, OAK, (.10, .95), (.45, .9), .12, 4, 1), 5.6, .17, 20, 0, .1), 'rowan': (lambda l: M.round_(1216, l, 7.0, .09, BEE, ('rowan',), 3, .26, .20, 5, 1.35, 11), 7.2, .11, 21, 0, .4), 'hornY': (lambda l: shrub(1217, l, ('hornb', 'lime', 'hornb'), 2.5, 22, 1.25, 1.25), 2.7, 0, 16, 0, .15), 'mapleY': (lambda l: K.sapling(1218, l, 3.6, ('mapleO', 'mapleR', 'mapleO')), 4.1, .05, 15, 0, .4), 'bushR': (lambda l: shrub(1219, l, ('rowan', 'mapleR', 'hornb'), 1.8, 18, 1.0, 1.1), 2.0, 0, 15, 0, .15), 'reedA': (lambda l: tuft(1220, l, 'reed', 2.5, 5, 1.0), 2.4, 0, 14, 0, .3),
    'cone': (lambda l: cone(1221, l), 3.7, 1.0, 19, 0, 0), 'coneS': (lambda l: cone(1222, l, 2.1, .62, 'yew', False, 6), 2.2, .6, 16, 0, 0), 'orange': (lambda l: pot(1223, l), 2.4, .04, 14, 78, .05), 'kentia': (lambda l: kentia(1224, l), 2.1, 0, 16, 85, .06),
    'ball': (lambda l: cone(1225, l, .95, .55, 'box', True, 5), 1.0, 0, 13, 80, 0), 'creeper': (lambda l: creeper(1226, l), 3.8, 0, 17, 95, 0), 'rose': (lambda l: K.bush(1227, l, ('rose',), .95, 8, .40), 1.05, 0, 12, 65, .08), 'aster': (lambda l: tuft(1228, l, 'aster', .80, 4, 1.05), .78, 0, 11, 60, .06), 'dahlia': (lambda l: tuft(1229, l, 'dahlia', .98, 4, 1.0), .95, 0, 11, 62, .06),
    'grassD': (lambda l: tuft(1231, l, 'grassD', .66, 4, 1.1), .62, 0, 9, 46, .12), 'lawn': (lambda l: tuft(1232, l, 'lawn', .42, 3, 1.15), .4, 0, 9, 40, .1), 'bushH': (lambda l: K.bush(1233, l, ('hornb', 'lime'), 1.2, 10, .45), 1.3, 0, 12, 68, .1), 'litterG': (lambda l: litter(1234, l, 'litterG', 3, (.9, 1.5), .02), .12, 0, 9, 38, 0), 'litterR': (lambda l: litter(1235, l, 'litterR', 3, (.9, 1.5), .02), .12, 0, 9, 38, 0),
}
K.SPLIT = {'limeA': 5.2, 'limeB': 4.6, 'mapleR': 4.8, 'mapleO': 5.2, 'oakA': 5.6, 'oakB': 5.2, 'chest': 4.6, 'copper': 4.8, 'birchA': 6., 'birchB': 5., 'larch': 7., 'poplar': 6., 'spruceA': 6.5, 'spruceB': 5.}; K.DIRECT = set(); K.NEAR = {}; K.LATE = {'grassD': 26, 'lawn': 22, 'litterG': 22, 'litterR': 22}
if __name__ == '__main__': K.write()
