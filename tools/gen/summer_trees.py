"""Builds the plants of the Finnish summer forest out of the branches painted by summer.py and writes public/assets/models/summer.ffm.
The builders are those of forest_trees.py; the names say what grows on the map Ruiskoski.
python tools/gen/summer_trees.py"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import summer, forest_trees as T, jungle_trees as K
from forest_trees import Plant, V, UP, polar, nz, stem, feet, dead, at, spruce, pine, bushy, tuft, stump, fallen, litter, bracken, smooth, SMALL_N, SPR, BEE, BIR, PIN, WOO, FROND, HANG, pi
K.CELLS = summer.CELLS; K.CELLS['mossy'] = K.CELLS['moss']; K._hull.clear(); K.OUT = os.path.join(os.path.dirname(K.OUT), 'summer.ffm')
def birch(seed, l, h=15., r0=.13, cells=('birchA', 'birchB', 'birchA'), per=9, low=.30, n=14, wide=.20, droop=1., size=(1.25, 1.95), lean=.8):
    """A silver birch in full leaf: white trunk, rising limbs, and long thin twigs that hang from them."""
    s = Plant(seed); R = s.R; P, rad = stem(s, h, r0, BIR, .012, .6, 8, .25, .012, 10, .7, lean, .9); limbs = []
    for i in range(n): q = low + (.97 - low) * i / (n - 1); b = at(P, h * q); a = i * 2.39996 + R.normal(0, .2); L = h * wide * (1.12 - .75 * q) * R.uniform(.8, 1.2) + .4; Q = K.limb(s, b, b + polar(a, .72 + R.normal(0, .12)) * L, r0 * .26 * (1.1 - q), .008, 0, BIR, UP * L * .10, 5); limbs.append(Q)
    c = 0
    for j_, Q in enumerate(limbs + [P[-3:]]):
        for j in range(per): u = R.uniform(.25, 1.) * (len(Q) - 1); k = min(len(Q) - 2, int(u)); b = Q[k] + (Q[k + 1] - Q[k]) * (u - k); hang = R.uniform(-1.35, -.1) * droop if j % 4 else R.uniform(.1, .9); d = nz(polar(R.uniform(0, 6.28), hang) + nz(Q[-1] - Q[0]) * .40); z = R.uniform(*size) * (1.1 - .30 * j_ / n); s.thin(c, (.60, 1.22, 1), (.42, 1.40, 1)); c += 1; s.card(cells[c % len(cells)], b, d, z, None, 7, R.uniform(.1, .5), (.15, .75), (.62, 1.), V(0, h * .62, 0), .75, .9, .7)
    s.whole(); return s
def round_(seed, l, h, r0, mat, cells, stems=1, low=.30, wide=.24, per=6, size=1.5, n=9, up=.55, sway=.5):
    """Aspen, alder, rowan: one or several trunks and a loose round crown."""
    s = Plant(seed); R = s.R; c = 0; ends = []
    for m in range(stems):
        a0 = m * 6.283 / stems + R.uniform(0, .6); f = 1. if stems == 1 else R.uniform(.78, 1.); P, rad = stem(s, h * f, r0 * f, mat, .014, .5, 7, .3, .012, 8, .7, .6 if stems == 1 else 1.5, .85)
        if stems > 1: turn = polar(a0) * .16; [s.m]  # they all come out of one root
        for i in range(max(4, n // stems + 1)): q = low + (.96 - low) * (i + .5) / max(4, n // stems + 1); b = at(P, h * f * q); a = a0 + i * 2.39996 + R.normal(0, .2); L = h * wide * (1.15 - .72 * q) * R.uniform(.8, 1.2) + .2; Q = K.limb(s, b, b + polar(a, up + R.normal(0, .12)) * L, r0 * .30 * (1.1 - q), .010, 0, mat, UP * L * .08, 4); ends += [Q[-1], Q[2]]
        ends.append(P[-1])
    for e in ends: K.bunch(s, e, .55 * size, max(2, round(per * R.uniform(.7, 1.2))), cells, V(0, h * .6, 0), size, 0, sway=sway)
    s.whole(); return s
def pine_(seed, l, h=20., r0=.20, low=.56, dry=8, wide=.175, size=(1.15, 1.75), per=9):
    """A tall pine in full needle: long bare trunk, red above, and a crown of flat cushions with sky between them."""
    s = Plant(seed); R = s.R; P, rad = stem(s, h * .97, r0, PIN, .010, .6, 9, .15, .03, 10, .6, .7, .75); dry and dead(s, P, h * .30, h * low, dry, (.5, 1.5), .1); limbs = []
    for i in range(14): q = low + (.97 - low) * i / 13; b = at(P, h * q); a = i * 2.39996 + R.normal(0, .3); L = h * wide * (1.2 - .85 * (i / 13) ** 1.6) * R.uniform(.72, 1.25); Q = K.limb(s, b, b + polar(a, .08 + .62 * i / 13 + R.normal(0, .1)) * L, r0 * .30 * (1.2 - i / 14), .018, 0, PIN, -UP * L * .08, 5); limbs.append(Q)
    c = 0; mid = V(0, h * (low + .97) / 2, 0)
    for Q in limbs + [P[-3:]]:
        for j in range(per): u = R.uniform(.40, 1.) * (len(Q) - 1) if j else len(Q) - 1.001; k = min(len(Q) - 2, int(u)); b = Q[k] + (Q[k + 1] - Q[k]) * (u - k); d = nz(nz(Q[-1] - Q[0]) * .8 + polar(R.uniform(0, 6.28), R.uniform(-.1, .7)) * .95 + UP * .28); z = R.uniform(*size); s.thin(c, (.62, 1.2, 1), (.5, 1.28, 1)); c += 1; s.card('pineA' if R.random() < .6 else 'pineB', b - d * .12 * z, d, z, UP + R.normal(0, .5, 3), 7, .3, (.05, .3), (.55, 1.), mid, .1, 1., .55)
    s.whole(); return s
def pine_old(seed, l, h=14., r0=.26):
    """A pine that grew up alone in a field: crooked, broad, branches far down."""
    s = Plant(seed); R = s.R; P, rad = stem(s, h * .95, r0, PIN, .016, .8, 9, .15, .05, 10, .6, 1.1, .7); limbs = []
    for i in range(12): q = .34 + .62 * i / 11; b = at(P, h * q); a = i * 2.39996 + R.normal(0, .25); L = h * .27 * (1.2 - .8 * q ** 1.5) * R.uniform(.75, 1.2); Q = K.limb(s, b, b + polar(a, .10 + .55 * i / 11 + R.normal(0, .1)) * L, r0 * .36 * (1.2 - i / 12), .020, 0, PIN, UP * L * R.uniform(-.05, .14), 6); limbs.append(Q)
    c = 0; mid = V(0, h * .6, 0)
    for Q in limbs + [P[-3:]]:
        for j in range(11): u = R.uniform(.34, 1.) * (len(Q) - 1) if j else len(Q) - 1.001; k = min(len(Q) - 2, int(u)); b = Q[k] + (Q[k + 1] - Q[k]) * (u - k); d = nz(nz(Q[-1] - Q[0]) * .7 + polar(R.uniform(0, 6.28), R.uniform(-.1, .8)) * .9 + UP * .35); z = R.uniform(1.15, 1.85); s.thin(c, (.60, 1.22, 1), (.46, 1.34, 1)); c += 1; s.card('pineA' if c % 2 else 'pineB', b, d, z, None, 7, R.uniform(.0, .3), (.05, .35), (.55, 1.), mid, .7, .85, .8)
    s.whole(); return s
K.KINDS = {  # name: (builder, height, trunk radius, far, gone, how much it bends)
    # firs: under others bare and dark below, by themselves green down to the ground
    'spruceA': (lambda l: spruce(301, l, 20., .20, .30, 2.4), 20, .20, 28, 0, .55), 'spruceB': (lambda l: spruce(302, l, 16., .15, .16, 2.1, (.70, .42), 5, 9, 3), 16, .15, 26, 0, .6), 'spruceD': (lambda l: spruce(304, l, 15., .20, .035, 2.7, (.76, .42), 6, 0, 4), 15, .20, 26, 0, .5), 'spruceE': (lambda l: spruce(305, l, 9.5, .13, .03, 2.0, (.60, .36), 5, 0, 3, lead=1.3), 9.5, .13, 22, 0, .45),
    'youngS': (lambda l: spruce(306, l, 3.1, .042, .05, 1.10, lead=.75, cells=('boughA',), **SMALL_N), 3.1, 0, 15, 0, .25), 'tiny': (lambda l: spruce(307, l, 1.15, .018, .04, .52, lead=.38, cells=('boughA',), **{**SMALL_N, 'gap': (.17, .13), 'per': 4}), 1.15, 0, 10, 55, .1),
    'pineA': (lambda l: pine_(311, l, 18., .20, .54, 8), 18, .20, 27, 0, .4), 'pineB': (lambda l: pine_(312, l, 21., .23, .62, 9, .16), 21, .23, 28, 0, .4), 'pineC': (lambda l: pine_old(313, l), 14, .26, 26, 0, .3), 'pineY': (lambda l: pine(314, l, 5.2, .06, .12, 0), 5.2, 0, 16, 0, .3),
    'birchA': (lambda l: birch(321, l), 15, .14, 25, 0, .6), 'birchB': (lambda l: birch(322, l, 9., .09, ('birchB', 'birchA'), 7, .22, 11, .21, .9, (1.05, 1.6), .5), 9, .09, 21, 0, .6), 'birchC': (lambda l: birch(323, l, 17.5, .17, ('birchA', 'birchA', 'birchB'), 11, .22, 17, .215, 1.2, (1.4, 2.2), .5), 17.5, .17, 26, 0, .55),
    'aspen': (lambda l: round_(331, l, 16., .15, BEE, ('aspenA',), 1, .38, .20, 5, 2.0, 12, .75), 16, .15, 25, 0, .6), 'alder': (lambda l: round_(332, l, 6., .08, BEE, ('alderA',), 3, .28, .24, 4, 1.15, 12, .7), 6, .08, 19, 0, .4), 'rowan': (lambda l: round_(333, l, 5.2, .07, BEE, ('rowan',), 2, .30, .26, 4, 1.15, 10, .7), 5.2, .07, 18, 0, .4),
    'willow': (lambda l: bushy(341, l, ('willowA', 'willowA', 'alderA'), 2.4, 15, .85, 1.75), 2.6, 0, 15, 150, .25), 'shrub': (lambda l: bushy(342, l, ('birchA', 'alderA', 'birchB'), 1.7, 12, .62, 1.35), 1.9, 0, 13, 110, .2), 'juniper': (lambda l: bushy(343, l, ('juniper',), 1.9, 10, .45), 2., 0, 13, 120, .1), 'raspberry': (lambda l: bushy(344, l, ('rowan', 'birchB'), .95, 7, .5), 1., 0, 11, 55, .1),
    'twigs': (lambda l: litter(353, l, 'boughD', 5, (.8, 1.5)), .15, 0, 9, 40, 0),
    'bracken': (lambda l: bracken(361, l, 8, 1.15, 'fernG'), .95, 0, 11, 55, .05), 'fern': (lambda l: K.fern(362, l, 13, .72, 1.0), .62, 0, 9, 42, .05), 'blueberry': (lambda l: bushy(363, l, ('blueberry',), .40, 10, .55), .42, 0, 9, 40, .03), 'lingon': (lambda l: bushy(364, l, ('lingon',), .26, 8, .45), .28, 0, 8, 32, .02), 'heather': (lambda l: bushy(365, l, ('heather', 'heather', 'lingon'), .42, 8, .42), .45, 0, 9, 38, .03),
    'hay': (lambda l: tuft(366, l, 'hay', .85, 4, 1.05), .85, 0, 9, 50, .12), 'green': (lambda l: tuft(367, l, 'green', .55), .55, 0, 9, 42, .1), 'flowers': (lambda l: tuft(368, l, 'flowerA', .62), .62, 0, 9, 42, .15), 'fireweed': (lambda l: tuft(369, l, 'flowerB', 1.15, 4, .55), 1.1, 0, 10, 55, .2),
}
K.SPLIT = {'spruceA': 6.4, 'spruceB': 5.2, 'spruceD': 5.2, 'pineA': 10., 'pineB': 11., 'birchA': 5., 'birchC': 6., 'aspen': 6.}; K.DIRECT = set(); K.NEAR = {}; K.LATE = {'hay': 26, 'green': 24}
if __name__ == '__main__': K.write()
