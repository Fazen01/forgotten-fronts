"""Builds the plants of Provence out of the branches painted by provence.py and writes public/assets/models/provence.ffm.
python tools/gen/provence_trees.py"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import apuan_trees as AT, provence
from apuan_trees import K, Plant, V, UP, polar, nz, feet, bushy, tuft, WOO, pi
OLD = dict(K.KINDS)
K.CELLS = provence.CELLS; K.CELLS['mossy'] = K.CELLS['moss']; K._hull.clear(); K.OUT = os.path.join(os.path.dirname(K.OUT), 'provence.ffm')
K.TMP = os.path.join(os.path.dirname(K.TMP), 'provence'); os.makedirs(K.TMP, exist_ok=True)
for k in provence.CELLS:
    a, b = provence.name('moss' if k == 'mossy' else k), os.path.join(K.TMP, k + '.npz')
    if os.path.exists(a) and (not os.path.exists(b) or os.path.getmtime(a) > os.path.getmtime(b)): open(b, 'wb').write(open(a, 'rb').read())
def vine(seed, l, L=1.35, h=1.42):
    """One vine of a row: a gnarled stem, two arms along the row (x), a wall of leaves above. A crouching man is hidden behind it, a standing man looks over it."""
    s = Plant(seed); R = s.R; P = [V(R.normal(0, .02), y, R.normal(0, .03)) for y in (-.12, .10, .30, .50)]; s.tube(P, [.050, .038, .034, .036], WOO, 6, (.8, 0, 0, 1), k=1.)
    for e in (-1, 1): s.tube([P[-1], P[-1] + V(e * L * .22, .08, 0), P[-1] + V(e * L * .48, .10, 0)], [.028, .020, .012], WOO, 5, (.8, 0, 0, 1), k=1.)
    for i in range(10): t = (i * .618) % 1 - .5; f = 1 if i % 2 else -1; s.thin(i, (.6, 1.12, 1.15), (.5, 1.1, 1.3)); s.card(('vine', 'vineB')[i % 2 if i % 3 else 0], V(t * L * .95, .34 + R.uniform(-.06, .10), f * .06), nz(UP + V(t * .5, 0, f * R.uniform(.10, .30))), (h - .32) * R.uniform(.80, 1.02), V(R.normal(0, .35), .1, f), 7, R.uniform(.1, .4), (.05, .35), (.55, 1.), V(t * L * .8, .2, 0), .5, 1.05, .45)
    return s
K.KINDS = {**{k: v for k, v in OLD.items() if not k.startswith(('chest', 'poppy'))},
    'vine': (lambda l: vine(801, l), 1.42, 0, 13, 0, .08), 'vineB': (lambda l: vine(802, l, 1.35, 1.28), 1.3, 0, 13, 0, .08),
    'lavender': (lambda l: bushy(803, l, ('lav', 'lavB'), .78, 5, .42, .82), .8, 0, 10, 75, .16),
    'hay': (lambda l: tuft(805, l, 'hay', .70, 3, 1.05), .7, 0, 9, 50, .12),
}
K.SPLIT = {'pineA': 5.6, 'willow': 4.}; K.DIRECT = set(); K.NEAR = {}; K.LATE = {'hay': 26, 'green': 24}
if __name__ == '__main__': K.write()
