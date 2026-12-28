"""Builds the plants of Holland in April out of the branches painted by polder.py and writes public/assets/models/polder.ffm.
python tools/gen/polder_trees.py"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import polder, hills_trees as H, forest_trees as T, jungle_trees as K
from forest_trees import Plant, V, UP, polar, nz, stem, feet, dead, at, bushy, tuft, litter, SPR, BEE, BIR, PIN, WOO, pi
K.CELLS = polder.CELLS; K.CELLS['mossy'] = K.CELLS['moss']; K._hull.clear(); K.OUT = os.path.join(os.path.dirname(K.OUT), 'polder.ffm')
K.TMP = os.path.join(os.path.dirname(K.TMP), 'polder'); os.makedirs(K.TMP, exist_ok=True)
for k in polder.CELLS:
    a, b = polder.name('moss' if k == 'mossy' else k), os.path.join(K.TMP, k + '.npz')
    if os.path.exists(a) and (not os.path.exists(b) or os.path.getmtime(a) > os.path.getmtime(b)): open(b, 'wb').write(open(a, 'rb').read())
def poplar(seed, l, h=17., r0=.19, wide=1.75, n=92):
    """A poplar on a dike in its first leaves: tall and narrow, one still sees the sky through it."""
    s = Plant(seed); R = s.R; P, rad = stem(s, h, r0, BEE, .006, .8, 8, .2, .012, 10, .6, .35, .85); limbs = []; c = 0; dead(s, P, h * .12, h * .24, 4, (.3, .8), .1)
    for i in range(22): q = .20 + .75 * i / 21; b = at(P, h * q); a = i * 2.39996; L = wide * 1.35 * (1.12 - .72 * q); limbs.append(K.limb(s, b, b + polar(a, .98 + R.normal(0, .08)) * L, r0 * .24 * (1.1 - q), .008, 0, BEE, UP * L * .05, 4))
    for i in range(n): Q = limbs[i % 22] if i % 9 else P[-3:]; u = R.uniform(.35, 1.) * (len(Q) - 1.01); k = int(u); b = Q[k] + (Q[k + 1] - Q[k]) * (u - k); o = nz(V(b[0], 0, b[2]) + R.normal(0, .25, 3) * V(1, 0, 1)); z = R.uniform(1.15, 1.65) * (1.1 - .3 * b[1] / h); s.thin(c, (.55, 1.28, 1), (.40, 1.42, 1)); c += 1; s.card('poplar' if c % 2 else 'poplarB', b - UP * z * .2, nz(UP * .8 + o * R.uniform(.35, .9)), z, o + UP * .3 + R.normal(0, .3, 3), 7, .3, (.12, .95), (.62, 1.), V(0, b[1] - 1., 0), .1, 1., .65)
    s.whole(); return s
def pollard(seed, l, h=2.3, r0=.30, lean=.25, n=26, size=2.0):
    """A pollard willow: a thick old trunk with a knotted head, and straight young rods that stand up from it like hair."""
    s = Plant(seed); R = s.R; P, rad = stem(s, h, r0, SPR, .02, 1.25, 10, .7, r0 * 1.05, 7, .8, lean, .25, .9); feet(s, r0, 5, SPR, 1., .8); top = P[-1]
    for i in range(7): a = i * 2 * pi / 7 + R.normal(0, .15); s.thin(i, (.6, 1.15, 1), (.45, 1.3, 1)); K.limb(s, top - UP * .22, top + polar(a, .42) * r0 * R.uniform(1.5, 2.0), r0 * .62, r0 * .42, 0, SPR, UP * .06, 4)
    s.limbs = []; mid = top + UP * .2
    for i in range(n):
        f = np.sqrt((i + .5) / n); a = i * 2.39996 + R.normal(0, .12); o = polar(a); b = top + o * r0 * 1.25 * f - UP * (.05 + .20 * f); d = nz(UP * (1.25 - .60 * f) + o * f * 1.0 + R.normal(0, .06, 3)); s.thin(i, (.6, 1.18, 1.05), (.42, 1.38, 1.05)); s.card('shoots', b, d, size * R.uniform(.82, 1.15), o + UP * .1 + R.normal(0, .25, 3), 7, R.uniform(-.02, .16), (.05, .6), (.5, 1.), mid - UP * .6, .1, .92, .7)
    s.whole(); return s
def fruit(seed, l, h=4.4, r0=.10, cells=('pear', 'pear', 'pearB'), per=6, size=1.15): return H.oak(seed, l, h, r0, .37, 5, per, size, cells, BEE, .28, .5)
def lime(seed, l, w=3.7, y0=2.05, y1=5.2):
    """A lime tree trained flat before a house: a bare trunk, and a screen of green on level arms. Lies in the plane z = 0."""
    s = Plant(seed); R = s.R; P, rad = stem(s, y1 - .1, .10, BEE, .004, 1., 8, .2, .03, 8, .6, 0, .8); feet(s, .10, 4, BEE, .7, .2); c = 0
    for j in range(4):
        y = y0 + .35 + j * (y1 - y0 - .5) / 3.4
        for sg in (-1, 1): K.limb(s, at(P, y), at(P, y) + V(sg * w * .47, .02, 0), .045, .02, 0, BEE, UP * .03, 4)
        for i in range(9): x = (i - 4) / 4 * w * .45 + R.normal(0, .06); f = 1 if (i + j) % 2 else -1; z = R.uniform(.92, 1.2); s.thin(c, (.6, 1.25, 1), (.42, 1.45, 1)); c += 1; s.card('elmA' if c % 3 else 'elmB', V(x, y - .32, f * .06), nz(UP + V(R.normal(0, .25), 0, f * R.uniform(.05, .32))), z, V(R.normal(0, .3), .15, f), 7, .2, (.02, .22), (.55, 1.), V(x, y, -f * .5), .3, 1.02, .55)
    s.whole(); s.limbs = []; return s
def ghosted(f, a, b):
    """Builds a plant with other branches in place of those its builder names."""
    def g(*x, **k):
        old = Plant.card
        def card(s, cell, *p, **q): return old(s, a.get(cell, b), *p, **q)
        Plant.card = card
        try: return f(*x, **k)
        finally: Plant.card = old
    return g
hedge = ghosted(T.hedge, {'copperA': 'hedgeA', 'goldA': 'hedgeB'}, 'hedgeA'); green = ghosted(T.hedge, {'copperA': 'hedgeB', 'goldA': 'hedgeA'}, 'hedgeB')
K.KINDS = {  # name: (builder, height, trunk radius, far, gone, how much it bends)
    'poplar': (lambda l: poplar(601, l), 17, .19, 27, 0, .7), 'poplarB': (lambda l: poplar(602, l, 14., .16, 1.55, 76), 14, .16, 25, 0, .65),
    'knot': (lambda l: pollard(603, l), 4.4, .30, 20, 0, .1), 'knotB': (lambda l: pollard(604, l, 1.9, .36, .9, 28, 2.2), 4.2, .36, 20, 0, .1),
    'pear': (lambda l: fruit(605, l), 4.4, .10, 19, 0, .2), 'pearB': (lambda l: fruit(606, l, 3.7, .085, ('pear', 'pearB', 'pearB'), 5, 1.1), 3.7, .085, 18, 0, .2), 'cherry': (lambda l: fruit(607, l, 5.2, .13, ('cherry',), 7, 1.3), 5.2, .13, 20, 0, .22),
    'elm': (lambda l: H.oak(608, l, 14., .30, .30, 6, 8, 2.1, ('elmA', 'elmA', 'elmB'), BEE, .32, .8), 14, .30, 27, 0, .5), 'elmB': (lambda l: H.oak(609, l, 10., .20, .30, 5, 7, 1.7, ('elmA', 'elmB'), BEE, .32, .8), 10, .20, 24, 0, .4), 'lime': (lambda l: lime(610, l), 5.2, .10, 20, 0, .12),
    'pineA': (lambda l: H.cpine(611, l, 9.5, .20, .40, .32, 5, 2.2, .035, (1.05, 1.6), 8, 1.6), 9.5, .20, 24, 0, .22), 'pineB': (lambda l: H.cpine(612, l, 6.4, .14, .28, .34, 5, 2.0, .04, (.85, 1.3), 7), 6.4, .14, 20, 0, .2), 'pineY': (lambda l: H.cpine(613, l, 2.6, .05, .14, .34, 4, .4, .02, (.60, .95), 2), 2.6, 0, 13, 0, .15),
    'hedge': (lambda l: hedge(614, l), 2.05, 0, 17, 0, .03), 'hedgeG': (lambda l: green(615, l, 4., 1.5, .8), 1.5, 0, 16, 0, .03), 'thorn': (lambda l: bushy(616, l, ('thorn', 'thornB', 'thorn'), 2.0, 15, 1.0, 1.35), 2.0, 0, 14, 130, .15), 'thornB': (lambda l: bushy(617, l, ('thornB', 'thornB', 'thorn'), 1.4, 11, .8, 1.1), 1.4, 0, 13, 100, .13),
    'reed': (lambda l: tuft(618, l, 'reed', 1.95, 4, 1.0), 1.9, 0, 12, 95, .25), 'reedB': (lambda l: tuft(619, l, 'reed', 1.35, 3, 1.1), 1.35, 0, 12, 80, .2), 'marram': (lambda l: tuft(620, l, 'marram', .95, 4, 1.1), .95, 0, 11, 70, .2), 'grass': (lambda l: tuft(621, l, 'grass', .55), .55, 0, 9, 42, .12),
    'daffodil': (lambda l: tuft(622, l, 'daffodil', .55, 3, 1.05), .55, 0, 10, 60, .12), 'strayed': (lambda l: tuft(623, l, 'strayed', .55, 3, 1.), .55, 0, 10, 60, .12), 'wild': (lambda l: tuft(624, l, 'wild', .5), .5, 0, 9, 44, .14), 'flowers': (lambda l: tuft(625, l, 'flowerA', .5), .5, 0, 9, 42, .14), 'twigs': (lambda l: litter(626, l, 'boughD', 5, (.7, 1.3)), .15, 0, 9, 40, 0),
    'ivy': (lambda l: H.ivy(627, l), 3.6, 0, 11, 75, 0), 'ivyB': (lambda l: H.ivy(628, l, 4.2, 2.4, 10), 2.4, 0, 11, 75, 0),
    'snagA': (lambda l: T.snag(629, l, 6.2, .19, BEE, 7, 2, 0, 0), 6.2, .19, 20, 0, .05), 'snagB': (lambda l: T.snag(630, l, 3.6, .17, BEE, 5, 1, 0, 0), 3.6, .17, 18, 0, .03), 'shard': (lambda l: T.shard(631, l, 1.25, .2, BEE), 1.25, .2, 14, 90, 0),
}
K.SPLIT = {'poplar': 5., 'poplarB': 4.6, 'elm': 4.6, 'elmB': 4.2, 'pineA': 4.2}; K.DIRECT = set(); K.NEAR = {}; K.LATE = {'grass': 24, 'wild': 24, 'flowers': 24}
if __name__ == '__main__': K.write()
