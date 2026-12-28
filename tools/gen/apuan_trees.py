"""Builds the plants of the Apuan Alps out of the branches painted by apuan.py and writes public/assets/models/apuan.ffm.
python tools/gen/apuan_trees.py"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import apuan, summer_trees as M, forest_trees as T, jungle_trees as K, hills_trees as HT
from forest_trees import Plant, V, UP, polar, nz, stem, feet, dead, at, bushy, tuft, litter, smooth, SPR, BEE, BIR, PIN, WOO, HANG, FLAT, pi
from hills_trees import cpine, cypress, oak, ivy
K.CELLS = apuan.CELLS; K.CELLS['mossy'] = K.CELLS['moss']; K._hull.clear(); K.OUT = os.path.join(os.path.dirname(K.OUT), 'apuan.ffm')
K.TMP = os.path.join(os.path.dirname(K.TMP), 'apuan'); os.makedirs(K.TMP, exist_ok=True)
for k in apuan.CELLS:
    a, b = apuan.name('moss' if k == 'mossy' else k), os.path.join(K.TMP, k + '.npz')
    if os.path.exists(a) and (not os.path.exists(b) or os.path.getmtime(a) > os.path.getmtime(b)): open(b, 'wb').write(open(a, 'rb').read())
OLI = BIR  # the fourth bark of this set is that of the olive
def olive(seed, l, h=5.2, r0=.26, wide=.36):
    """An old olive tree: a short trunk like twisted rope, split in two, a loose silver crown."""
    s = Plant(seed); R = s.R; tops = []; a0 = R.uniform(0, 6)
    for j in range(2): o = polar(a0 + j * pi); P = np.stack([o * .10 * (1 - k) + o * k ** 1.5 * .55 + polar(a0 + j * pi + k * 3.0) * .09 + UP * (-.25 + (h * .33 + .25) * k) for k in np.linspace(0, 1, 7)]); s.tube(P, r0 * np.array([1.5, 1.12, .86, .80, .74, .68, .62]), OLI, 8, (.92, 0, 0, 1), k=1.1); tops.append(P[-1])
    feet(s, r0 * 1.25, 5, OLI, .5, 0.); ends = []
    for t in tops:
        for i in range(3): a = i * 2.1 + R.uniform(0, 6); e = t + polar(a, .75) * h * R.uniform(.24, .34) + nz(V(t[0], 0, t[2])) * .35; Q = K.limb(s, t - UP * .08, e, r0 * .48, .035, 0, OLI, UP * R.uniform(-.15, .2), 5); ends += [Q[-1], Q[3]]
        ends.append(t + UP * h * .32); K.limb(s, t, ends[-1], r0 * .4, .03, 0, OLI)
    c = np.mean(tops, 0) + UP * h * .22
    for e in ends: K.bunch(s, e, .98 * h / 5.2, 9, ('oliveA', 'oliveB'), c, 1.45 * h / 5.2, 0, sway=.4)
    s.whole(); return s
def weeping(seed, l, h=9.5, r0=.24):
    """The willow of the hills, without the locust leaves on top."""
    old = K.bunch; K.bunch = lambda s, e, r, n, cells, *a, **k: old(s, e, r, n, ('oak', 'weep') if 'locust' in cells else cells, *a, **k)
    try: return HT.weeping(seed, l, h, r0)
    finally: K.bunch = old
K.KINDS = {  # name: (builder, height, trunk radius, far, gone, how much it bends)
    'chestA': (lambda l: oak(701, l, 11.5, .42, .36, 5, 7, 2.0, ('chestA', 'chestB'), SPR, .26, .5), 11.5, .42, 25, 0, .3), 'chestB': (lambda l: oak(702, l, 8.5, .22, .32, 4, 7, 1.7, ('chestB', 'chestA'), SPR, .34, .9), 8.5, .22, 23, 0, .35), 'chestY': (lambda l: bushy(703, l, ('chestA', 'chestB'), 2.2, 13, .95, 1.6), 2.2, 0, 14, 130, .2),
    'oliveA': (lambda l: olive(711, l, 5.4, .165), 5.4, .27, 21, 0, .16), 'oliveB': (lambda l: olive(712, l, 4.3, .14), 4.3, .23, 19, 0, .15),
    'cypress': (lambda l: cypress(705, l, 10.5, .16, 1.05, 48), 10.5, .16, 22, 0, .22), 'pineA': (lambda l: cpine(721, l, 12.5, .22, .58, .30, 5, 1.2, .02, (1.1, 1.7), 9, 1.8), 12.5, .22, 24, 0, .28), 'pineC': (lambda l: cpine(723, l, 6.4, .14, .34, .32, 5, 1.0, .03, (.85, 1.35), 7), 6.4, .14, 20, 0, .2), 'pineY': (lambda l: cpine(724, l, 2.6, .05, .16, .32, 4, .3, .02, (.60, .95), 2), 2.6, 0, 13, 0, .15),
    'oakA': (lambda l: oak(731, l, 7.6, .18, .32, 4, 7, 1.4, ('oak',), SPR, .28, .7), 7.6, .18, 22, 0, .3), 'willow': (lambda l: weeping(732, l), 9.5, .24, 24, 0, .3),
    'broom': (lambda l: bushy(741, l, ('broom', 'broomB'), 1.65, 10, .75), 1.7, 0, 12, 95, .16), 'heath': (lambda l: bushy(742, l, ('heath',), 1.9, 10, .7), 1.95, 0, 12, 95, .12), 'oakY': (lambda l: bushy(743, l, ('oak', 'heath'), 1.5, 10, .75), 1.55, 0, 12, 95, .12),
    'hay': (lambda l: tuft(751, l, 'hay', .70, 3, 1.05), .7, 0, 9, 50, .12), 'green': (lambda l: tuft(752, l, 'green', .5), .5, 0, 9, 42, .1), 'flowers': (lambda l: tuft(753, l, 'flowerA', .6), .6, 0, 9, 42, .15), 'poppy': (lambda l: tuft(754, l, 'poppy', .62), .62, 0, 9, 46, .15), 'poppyB': (lambda l: tuft(755, l, 'poppyB', .58), .58, 0, 9, 46, .15), 'wild': (lambda l: tuft(756, l, 'wild', .7), .7, 0, 9, 46, .15), 'twigs': (lambda l: litter(757, l, 'boughD', 5, (.7, 1.3)), .15, 0, 9, 40, 0),
    'ivy': (lambda l: ivy(761, l), 3.6, 0, 11, 75, 0), 'ivyB': (lambda l: ivy(762, l, 4.2, 2.4, 10), 2.4, 0, 11, 75, 0),
}
K.SPLIT = {'pineA': 5.6, 'chestA': 4.4, 'willow': 4.}; K.DIRECT = set(); K.NEAR = {}; K.LATE = {'hay': 26, 'green': 24}
if __name__ == '__main__': K.write()
