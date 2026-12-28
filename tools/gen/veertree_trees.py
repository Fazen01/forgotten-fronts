"""Builds the trees and plants of the Dutch river country out of the leaves painted by veertree.py and writes public/assets/models/veertree.ffm.
python tools/gen/veertree_trees.py"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import veertree, autumn_trees as A, summer_trees as M, forest_trees as T, jungle_trees as K
from forest_trees import Plant, V, UP, polar, nz, stem, feet, at, tuft, litter, SPR, BEE, BIR, WOO, pi
from autumn_trees import dome, shrub, cone, OAK
K.CELLS = veertree.CELLS; K._hull.clear(); K.OUT = os.path.join(os.path.dirname(K.OUT), 'veertree.ffm'); K.TMP = os.path.join(os.path.dirname(K.TMP), 'veertree'); os.makedirs(K.TMP, exist_ok=True)
for k in veertree.CELLS:
    a, b = veertree.name(k), os.path.join(K.TMP, k + '.npz')
    if os.path.exists(a) and (not os.path.exists(b) or os.path.getmtime(a) > os.path.getmtime(b)): open(b, 'wb').write(open(a, 'rb').read())
def pollard(seed, l, h=2.5, r0=.40, L=3.3, n=26, lean=.12):
    """Pollard willow: a thick crooked trunk with a swollen head, and out of the head a sheaf of long straight rods full of narrow leaves."""
    s = Plant(seed); R = s.R; ln = polar(R.uniform(0, 6.28)) * lean; ts = np.array([-.12, .0, .18, .42, .66, .84, .95, 1.03]); P = np.array([[ln[0] * t * h, t * h, ln[2] * t * h] for t in ts]); P[2:-1, [0, 2]] += R.normal(0, .045, (5, 2)); s.tube(P, r0 * np.array([1.75, 1.35, 1.02, .92, 1.0, 1.32, 1.42, .75]), OAK, 9, (.8, 0, .3, 1), k=.7, cap=True); feet(s, r0, 5, OAK, r0 * 2.6, .5); top = P[-2]
    for i in range(7): a = i * 2.39996; K.limb(s, top + polar(a) * r0 * .9 - UP * .12, top + polar(a) * r0 * R.uniform(1.35, 1.75) + UP * R.uniform(.05, .28), r0 * .42, r0 * .30, l, OAK, n=3)
    c = 0; ce = top + UP * L * .28
    for i in range(n):
        q = np.sqrt((i + .5) / n); a = i * 2.39996 + R.normal(0, .15); z = L * R.uniform(.80, 1.08) * (1.04 - .30 * q); d = nz(UP * (1.25 - .95 * q) + polar(a) * (.12 + .95 * q)); b = top + polar(a) * r0 * (.3 + .8 * q); e = b + d * z + UP * -.10 * q * z; Q = K.limb(s, b, e, .030, .007, l, OAK, UP * z * .11 * q, 5)
        for j in range(5): t = (.22 + .70 * j / 4) * (len(Q) - 1); m = min(len(Q) - 2, int(t)); p = Q[m] + (Q[m + 1] - Q[m]) * (t - m); g = nz(Q[m + 1] - Q[m]); w = R.uniform(.95, 1.35); s.thin(c, (.50, 1.35, 1.1), (.34, 1.5, 1.25)); c += 1; dd = nz(g + polar(R.uniform(0, 6.28)) * .55 + UP * .1); s.card(('wil', 'wilB', 'wil')[c % 3], p - dd * w * .32, dd, w, polar(a) + R.normal(0, .4, 3), 7, .22, (.1, .5), (.55, 1.), ce, 0., 1.0, .5)
    s.whole(); return s
def poplar(seed, l, h=22., r0=.27, W=1.5, cells=('pop', 'popB', 'pop')):
    """Lombardy poplar: many boughs that all point at the sky."""
    s = Plant(seed); R = s.R; P, rad = stem(s, h * .95, r0, OAK, .006, .9, 10, .2, .02, 9, .8, .3, .85); feet(s, r0, 5, OAK, .9, .4); c = 0; ce = UP * h * .4
    for i in range(24):
        q = i / 23; y = h * (.07 + .82 * q); a = i * 2.39996 + R.normal(0, .2); L = h * (.15 - .05 * q) * R.uniform(.85, 1.1); r = W * (.55 + .55 * np.sin(pi * min(1, .12 + q * .95))) * R.uniform(.7, 1.0); b = at(P, y); e = b + polar(a) * r + UP * L; Q = K.limb(s, b, e, .05 * (1.3 - q), .012, l, OAK, polar(a) * r * .30, 5)
        for j in range(5): t = (.25 + .75 * j / 4) * (len(Q) - 1); m = min(len(Q) - 2, int(t)); p = Q[m] + (Q[m + 1] - Q[m]) * (t - m); z = R.uniform(1.15, 1.65) * (1.05 - .25 * q); s.thin(c, (.50, 1.35, 1.1), (.34, 1.5, 1.2)); c += 1; d = nz(UP * 1.1 + polar(a + R.normal(0, .8)) * .42); s.card(cells[c % 3], p - d * z * .35, d, z, polar(a) + R.normal(0, .4, 3), 7, .15, (.1, .45), (.55, 1.), ce, 0., .95, .5)
    s.whole(); s.card('pop', UP * (h - 1.3), UP, 1.5, polar(1.), 7, .05, (.2, .4), (.8, 1), ce, 0., .7, .4); return s
def pleached(seed, l, h=2.5, H=5.0, W=2.15, D=.62, cells=('lime', 'limeB', 'lime')):
    """Lime tree led along a frame before a house: a bare trunk and above it a flat green box."""
    s = Plant(seed); R = s.R; P, rad = stem(s, H - .3, .115, BEE, .006, .7, 8, .2, .03, 7, .8, .02, .7); feet(s, .115, 4, BEE, .4, .3); c = 0; ce = UP * (h + H) * .5
    for i in range(5):
        y = h + .2 + (H - h - .5) * i / 4
        for g in (-1, 1): K.limb(s, at(P, y - .12), V(g * W * .94, y, 0), .035, .012, l, BEE, V(0, .05, 0), 4)
    n = 9
    for i in range(5):
        for j in range(n):
            for g in (-1, 1):
                x = (j / (n - 1) * 2 - 1) * W * .90 + R.normal(0, .08); y = h + (H - h) * (i + .1) / 5; d = nz(V(R.normal(0, .45), 1, g * .18)); z = R.uniform(.74, .96); s.thin(c, (.55, 1.25, 1.12), (.38, 1.42, 1.25)); c += 1; s.card(cells[c % 3], V(x, y, g * D * .62) - d * z * .28, d, z, V(R.normal(0, .3), .15, g), 7, .12, (.04, .2), (.55, 1.), ce, 0., 1.05, .45)
    s.whole(); return s
def hedge(seed, l, L=2.0, H=1.15, D=.34, cell='thorn'):
    """Two metres of clipped hawthorn hedge, along x."""
    s = Plant(seed); R = s.R; c = 0; ce = UP * H * .35; A_ = [[V(x, y, z) for x in np.linspace(-L / 2, L / 2, 4)] for y, z in ((-.1, .20), (H * .86, .24), (H * .9, -.24), (-.1, -.20))]; s.skin(A_, [[(x, y) for x in np.linspace(0, 2, 4)] for y in (0, 1, 1.4, 2.4)], SPR, np.array([[(.30, 0, 0, 1)] * 4] * 4), [0, .5, .6, 1])
    for i in range(4):
        for j in range(8):
            for g in (-1, 1): x = -L / 2 + L * (j + .5) / 8 + R.normal(0, .05); y = H * (.02 + .22 * i); d = nz(V(R.normal(0, .3), 1, g * .22)); z = R.uniform(.50, .62); s.thin(c, (.6, 1.25, 1.1), (.42, 1.4, 1.2)); c += 1; s.card(cell, V(x, y, g * D * .66) - d * z * .15, d, z, V(0, .2, g), 6, .08, (.02, .1), (.5 + .15 * i, 1.), ce, 0., 1.1, .4)
    s.whole(); return s
def ivy(seed, l, w=4.2, h=3.4, n=9):
    """Ivy on a wall; lies in the plane z = 0, looks along +z, height 0 = the ground."""
    s = Plant(seed); R = s.R
    for i in range(4): x = (i - 1.5) * w * .15; s.tube([V(x * .5, -.1, .03), V(x * .9 + .1, h * .4, .03), V(x * 1.7, h * .85, .03)], [.028, .02, .008], OAK, 5, (.7, 0, .2, 1), k=1.2)
    for i in range(n): y = h * (.0 + .62 * (i / (n - 1))); x = (R.uniform(-.5, .5)) * w * .42 * (1.1 - .4 * i / n); z = R.uniform(1.7, 2.3); s.thin(i, (.7, 1.12, 1.1), (.55, 1.25, 1.2)); up_ = nz(V(R.normal(0, .12), 1, .02)); s.strip('ivy', V(x, y, .06 + .035 * (n - i)) - V(z * .5, 0, 0) + V(0, z * .42, 0), V(1, R.normal(0, .06), 0), z, z * .52, 3, ((-1, .02), (0, .05), (1, .0)), .0, roll=pi / 2, sway=(.02, .10), ao=(.72, 1.), flat=.3)
    s.whole(); return s
K.KINDS = {  # name: (builder, height, trunk radius, far, gone, how much it bends)
    'popA': (lambda l: poplar(1501, l), 22.4, .30, 33, 0, .4), 'popB': (lambda l: poplar(1502, l, 17., .21, 1.25, ('popB', 'pop', 'popB')), 17.4, .24, 29, 0, .45), 'wilA': (lambda l: pollard(1503, l), 5.6, .46, 23, 0, .10), 'wilB': (lambda l: pollard(1504, l, 2.1, .33, 2.5, 20, .2), 4.4, .38, 20, 0, .10), 'limeA': (lambda l: dome(1505, l, 16., .38, 2.8, 5.0, ('lime', 'lime', 'limeB'), 2.2, 7, 12, OAK, (.05, 1.15), (.42, .9)), 16.3, .42, 30, 0, .2), 'limeF': (lambda l: pleached(1506, l), 5.2, .14, 19, 0, .02),
    'elmA': (lambda l: dome(1507, l, 17.5, .40, 3.6, 5.6, ('elm', 'elm', 'lime'), 2.4, 7, 12, OAK, (.25, 1.2), (.58, .8)), 17.8, .44, 31, 0, .2), 'chest': (lambda l: dome(1508, l, 15., .46, 2.1, 5.6, ('chest',), 2.4, 7, 13, OAK, (-.05, 1.1), (.38, .85)), 15.3, .5, 31, 0, .14), 'apple': (lambda l: dome(1509, l, 4.9, .14, 1.55, 2.35, ('apple', 'apple', 'apple'), 1.25, 6, 8, OAK, (.10, .95), (.45, .9), .12, 4, 1), 5.0, .16, 19, 0, .1), 'appleB': (lambda l: dome(1510, l, 4.4, .13, 1.45, 2.15, ('appleG', 'apple', 'appleG'), 1.2, 6, 8, OAK, (.05, .9), (.45, .9), .14, 4, 1), 4.5, .15, 19, 0, .1),
    'willow': (lambda l: shrub(1511, l, ('willeaf', 'wil', 'willeaf'), 3.0, 24, 1.4, 1.35, 4, OAK), 3.4, 0, 16, 0, .2), 'thorn': (lambda l: shrub(1512, l, ('thorn', 'thorn', 'elm'), 2.7, 24, 1.3, 1.2), 2.9, 0, 16, 0, .12), 'hedge': (lambda l: hedge(1513, l), 1.3, 0, 13, 0, 0), 'bramble': (lambda l: K.bush(1514, l, ('bramble',), 1.35, 12, .55), 1.4, 0, 13, 0, .08), 'reedA': (lambda l: tuft(1515, l, 'reed', 2.4, 5, 1.0), 2.4, 0, 14, 0, .3), 'yew': (lambda l: cone(1516, l, 3.0, .85, 'yew'), 3.1, .8, 18, 0, 0),
    'sunfl': (lambda l: tuft(1517, l, 'sunfl', 2.1, 3, 1.0), 2.1, 0, 13, 95, .1), 'nettle': (lambda l: tuft(1518, l, 'nettle', 1.25, 4, 1.0), 1.2, 0, 11, 62, .15), 'beet': (lambda l: tuft(1519, l, 'beet', .62, 3, 1.15), .6, 0, 9, 58, .04), 'cabbage': (lambda l: tuft(1520, l, 'cabbage', .42, 3, 1.1), .4, 0, 8, 48, 0), 'ivy': (lambda l: ivy(1521, l), 3.6, 0, 17, 95, 0), 'pads': (lambda l: litter(1522, l, 'pads', 2, (1.7, 2.3), .01), .12, 0, 12, 80, 0),
    'dahlia': (lambda l: tuft(1523, l, 'dahlia', .98, 4, 1.0), .95, 0, 11, 62, .06), 'aster': (lambda l: tuft(1524, l, 'aster', .80, 4, 1.05), .78, 0, 11, 60, .06), 'tansy': (lambda l: tuft(1525, l, 'tansy', .92, 4, 1.0), .9, 0, 11, 60, .12), 'meadow': (lambda l: tuft(1526, l, 'meadow', .72, 4, 1.1), .68, 0, 9, 50, .14), 'lawn': (lambda l: tuft(1527, l, 'lawn', .40, 3, 1.15), .38, 0, 9, 40, .1), 'straw': (lambda l: tuft(1528, l, 'straw', .82, 4, 1.1), .78, 0, 9, 52, .16), 'litter': (lambda l: litter(1529, l, 'litter', 3, (.9, 1.5), .02), .12, 0, 9, 38, 0), 'litterA': (lambda l: litter(1530, l, 'litterA', 3, (.9, 1.4), .02), .12, 0, 9, 38, 0),
}
K.SPLIT = {'popA': 6., 'popB': 5., 'limeA': 4.8, 'elmA': 5.4, 'chest': 4.6}; K.DIRECT = set(); K.NEAR = {}; K.LATE = {'meadow': 26, 'lawn': 22, 'straw': 26, 'litter': 22, 'litterA': 22}
if __name__ == '__main__': K.write()
