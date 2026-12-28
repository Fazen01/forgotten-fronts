"""Builds the plants of the Norman hedge country out of the branches painted by bocage.py and writes public/assets/models/bocage.ffm.
python tools/gen/bocage_trees.py"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bocage, polder_trees as Q, hills_trees as H, forest_trees as T, jungle_trees as K
from forest_trees import Plant, V, UP, polar, nz, bushy, tuft, litter, SPR, BEE, BIR
K.CELLS = bocage.CELLS; K.CELLS['mossy'] = K.CELLS['moss']; K._hull.clear(); K.OUT = os.path.join(os.path.dirname(K.OUT), 'bocage.ffm')
K.TMP = os.path.join(os.path.dirname(K.TMP), 'bocage'); os.makedirs(K.TMP, exist_ok=True)
for k in bocage.CELLS:
    a, b = bocage.name('moss' if k == 'mossy' else k), os.path.join(K.TMP, k + '.npz')
    if os.path.exists(a) and (not os.path.exists(b) or os.path.getmtime(a) > os.path.getmtime(b)): open(b, 'wb').write(open(a, 'rb').read())
hedge = Q.ghosted(T.hedge, {'copperA': 'hedgeA', 'goldA': 'hedgeB'}, 'hedgeA')
def wild(seed, l, whips=9, briars=5):
    """The same wall of green as the trimmed one, but nobody has cut it this year: whips stand up out of it and brambles hang down its sides."""
    s = Q.ghosted(T.hedge, {'copperA': 'hedgeB', 'goldA': 'hedgeA'}, 'hedgeB')(seed, l); R = s.R; feet = s.feet
    for i in range(whips): x = ((i + .5) / whips - .5) * 3.7 + R.normal(0, .12); s.thin(i, (.6, 1.2, 1), (.3, 1.6, 1.2)); d = nz(UP + V(R.normal(0, .22), 0, R.normal(0, .30))); s.card('whips', V(x, 1.62, R.normal(0, .14)), d, R.uniform(.8, 1.35), V(R.normal(), .2, R.normal()), 6, R.uniform(.05, .3), (.06, .6), (.5, 1.), V(0, 1., 0), .5, 1., .5)
    for i in range(briars): x = ((i + .5) / briars - .5) * 3.6 + R.normal(0, .2); e = 1 if i % 2 else -1; s.thin(i, (.6, 1.2, 1), (.3, 1.6, 1.2)); s.card('briar', V(x, .15, e * .42), nz(UP * .9 + V(R.normal(0, .3), 0, e * R.uniform(.35, .7))), R.uniform(.95, 1.3), V(R.normal(0, .3), .3, e), 6, .3, (.05, .4), (.45, .95), V(0, .6, 0), .8, 1.1, .5)
    s.feet = feet; return s
K.KINDS = {  # name: (builder, height, trunk radius, far, gone, how much it bends)
    'oak': (lambda l: H.oak(801, l, 12.5, .34, .34, 6, 8, 2.3, ('oakA', 'oakA', 'oakB'), BEE, .36, .9), 12.5, .34, 27, 0, .4), 'oakB': (lambda l: H.oak(802, l, 9.5, .24, .32, 5, 7, 1.9, ('oakA', 'oakB'), BEE, .34, .8), 9.5, .24, 24, 0, .35), 'ash': (lambda l: H.oak(803, l, 15., .27, .36, 6, 8, 2.0, ('ashA', 'ashA', 'ashB'), BEE, .27, .7), 15, .27, 27, 0, .55),
    'poplar': (lambda l: Q.poplar(804, l), 17, .19, 27, 0, .7), 'poplarB': (lambda l: Q.poplar(805, l, 14., .16, 1.55, 76), 14, .16, 25, 0, .65),
    'apple': (lambda l: H.oak(806, l, 4.6, .13, .33, 5, 7, 1.25, ('appleA', 'appleA', 'appleB'), BEE, .34, .55), 4.6, .13, 19, 0, .2), 'appleB': (lambda l: H.oak(807, l, 3.9, .11, .35, 5, 6, 1.15, ('appleB', 'appleA'), BEE, .36, .5), 3.9, .11, 18, 0, .2),
    'hedge': (lambda l: hedge(808, l), 2.05, 0, 17, 0, .03), 'hedgeW': (lambda l: wild(809, l), 2.9, 0, 17, 0, .05), 'hedgeG': (lambda l: hedge(810, l, 4., 1.5, .8), 1.5, 0, 16, 0, .03),
    'thorn': (lambda l: bushy(811, l, ('thorn', 'thornB', 'thorn'), 2.0, 17, 1.0, 2.3), 2.0, 0, 14, 130, .15), 'thornB': (lambda l: bushy(812, l, ('thornB', 'thornB', 'thorn'), 1.4, 12, .8, 1.6), 1.4, 0, 13, 100, .13), 'briar': (lambda l: bushy(813, l, ('briar',), .95, 11, 1.1, 1.15), .95, 0, 12, 80, .1),
    'nettle': (lambda l: tuft(814, l, 'nettle', 1.05, 4, 1.1), 1.05, 0, 11, 70, .14), 'fern': (lambda l: bushy(815, l, ('fernG',), .8, 7, .7, 1.0), .8, 0, 11, 65, .12), 'grass': (lambda l: tuft(816, l, 'grass', .62), .62, 0, 9, 42, .12), 'wild': (lambda l: tuft(817, l, 'wild', .55), .55, 0, 9, 44, .14), 'flowers': (lambda l: tuft(818, l, 'flowerA', .55), .55, 0, 9, 42, .14), 'twigs': (lambda l: litter(819, l, 'boughD', 5, (.7, 1.3)), .15, 0, 9, 40, 0),
    'ivy': (lambda l: H.ivy(820, l), 3.6, 0, 11, 75, 0), 'ivyB': (lambda l: H.ivy(821, l, 4.2, 2.4, 10), 2.4, 0, 11, 75, 0),
    'snagA': (lambda l: T.snag(822, l, 6.2, .19, BEE, 7, 2, 0, 0), 6.2, .19, 20, 0, .05), 'snagB': (lambda l: T.snag(823, l, 3.6, .17, BEE, 5, 1, 0, 0), 3.6, .17, 18, 0, .03), 'shard': (lambda l: T.shard(824, l, 1.25, .2, BEE), 1.25, .2, 14, 90, 0),
}
K.SPLIT = {'oak': 4.4, 'oakB': 4.0, 'ash': 5., 'poplar': 5., 'poplarB': 4.6}; K.DIRECT = set(); K.NEAR = {}; K.LATE = {'grass': 24, 'wild': 24, 'flowers': 24}
if __name__ == '__main__': K.write()
