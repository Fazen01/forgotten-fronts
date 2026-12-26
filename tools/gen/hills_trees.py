"""Builds the plants of the mountains north of Beiping out of the branches painted by hills.py and writes public/assets/models/hills.ffm.
python tools/gen/hills_trees.py"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hills, summer_trees as M, forest_trees as T, jungle_trees as K
from forest_trees import Plant, V, UP, polar, nz, stem, feet, dead, at, bushy, tuft, litter, smooth, SPR, BEE, BIR, PIN, WOO, HANG, FLAT, pi
K.CELLS = hills.CELLS; K.CELLS['mossy'] = K.CELLS['moss']; K._hull.clear(); K.OUT = os.path.join(os.path.dirname(K.OUT), 'hills.ffm')
K.TMP = os.path.join(K.TMP, 'hills'); os.makedirs(K.TMP, exist_ok=True)
for k in hills.CELLS:
    a, b = hills.name('moss' if k == 'mossy' else k), os.path.join(K.TMP, k + '.npz')
    if os.path.exists(a) and (not os.path.exists(b) or os.path.getmtime(a) > os.path.getmtime(b)): open(b, 'wb').write(open(a, 'rb').read())
def cpine(seed, l, h=12., r0=.20, low=.42, wide=.27, tiers=6, lean=1.0, crook=.022, size=(.95, 1.45), per=8, flat=1., top=1.):
    """Chinese pine: a crooked trunk, and limbs that carry level cushions of needles with air between them. Old ones end in a flat table."""
    s = Plant(seed); R = s.R; P, rad = stem(s, h * .95, r0, PIN, crook, .8, 9, .10, .04, 10, .6, lean, .72); feet(s, r0, 4, PIN, .9, .1); dead(s, P, h * .22, h * low, 5, (.4, 1.1), .05); limbs = []; a = R.uniform(0, 6.28)
    for i in range(tiers):
        q = low + (.955 - low) * i / (tiers - 1); n = 3 if i < tiers - 1 else 4
        for j in range(n):
            a += 2.39996 + R.normal(0, .25); f = 1.12 - .62 * (i / (tiers - 1)) ** 1.5 if flat < 1.5 else .80 + .32 * np.sin(pi * (.25 + .6 * i / (tiers - 1))); L = h * wide * f * R.uniform(.70, 1.22); b = at(P, h * (q - .05 * R.random())); limbs.append(K.limb(s, b, b + polar(a, R.normal(.10, .07)) * L, r0 * .32 * (1.2 - .7 * i / tiers), .020, 0, PIN, UP * L * R.uniform(-.13, -.03), 6))
    c = 0
    for Q in limbs + [P[-3:]]:
        L = np.linalg.norm(Q[-1] - Q[0]); mid = Q[-2] - UP * .9
        for j in range(per):  # cushions: brushes that all look up, those at the rim a little outward
            u = R.uniform(.36, 1.02) * (len(Q) - 1) if j else len(Q) - 1.01; k = min(len(Q) - 2, int(u)); b = Q[k] + (Q[k + 1] - Q[k]) * (u - k); o = polar(R.uniform(0, 6.28)); d = nz(nz(Q[-1] - Q[0]) * .55 + o * .95 + UP * R.uniform(.25, .75)); z = R.uniform(*size) * (.85 + .15 * min(2, L / 2)); s.thin(c, (.55, 1.30, 1), (.40, 1.42, 1)); c += 1; s.card('pineA' if R.random() < .5 else 'pineB', b + o * .12 - UP * .05, d, z, UP * 1.3 + R.normal(0, .35, 3), 7, .35, (.03, .22), (.50, 1.), mid, .15, 1.05, .6)
    s.whole(); return s
def cypress(seed, l, h=8.5, r0=.15, wide=1.25, n=44):
    """Temple cypress: a dark flame down to a man's knees."""
    s = Plant(seed); R = s.R; P, rad = stem(s, h * .94, r0, SPR, .004, .9, 8, .1, .02, 8, .6, .15, .8); feet(s, r0, 4, SPR, .7, .1)
    for i in range(n):
        q = (i + .5) / n; y = h * (.10 + .84 * q); w = wide * (np.sin(pi * min(1, .20 + .62 * q)) ** .8) * (1.06 - .55 * q ** 2); a = i * 2.39996; o = polar(a); z = R.uniform(1.25, 1.8) * (1.10 - .35 * q); b = at(P, y) + o * w * R.uniform(.25, .52) - UP * z * .32; s.thin(i, (.6, 1.24, 1), (.42, 1.42, 1)); s.card('cypress', b, nz(UP + o * R.uniform(.16, .42)), z, o + UP * .15 + R.normal(0, .15, 3), 7, .25, (.02, .16), (.42, 1.), V(0, y - .5, 0), 0., 1.0, .8, dome=.16)
    s.whole(); return s
def oak(seed, l, h=8.5, r0=.17, wide=.30, forks=4, per=7, size=1.45, cells=('oakA', 'oakB'), mat=SPR, low=.30, lean=.7):
    """Mountain oak: short trunk, a broad heavy crown."""
    s = Plant(seed); R = s.R; H = h * low; P, rad = stem(s, H, r0, mat, .02, 1.0, 9, .3, r0 * .62, 7, .6, lean * .4, .3, .95); feet(s, r0, 5, mat, .9, .4); top = P[-1]; st = [(top - UP * .14 * i, i * 2.39996 + R.normal(0, .2), R.uniform(.85, 1.15)) for i in range(forks)]; ends, mids = T.tips_of(s, st, h, wide, r0, mat, 2, .72, .05); lead = top + UP * h * .40 + polar(R.uniform(0, 6)) * .4; K.limb(s, top, lead, r0 * .5, r0 * .1, 0, mat); ends.append(lead); c = top + UP * h * .12
    for e in ends + [top + (m - top) * .9 + UP * .5 for m in mids[:3]]: K.bunch(s, e, .85 * h / 8.5, max(3, round(per * R.uniform(.75, 1.2))), cells, c, size, 0, sway=.35)
    s.whole(); return s
def weeping(seed, l, h=9.5, r0=.24):
    """A weeping willow: thick trunk, a dome, and curtains of whips nearly down to the ground."""
    s = Plant(seed); R = s.R; H = h * .30; P, rad = stem(s, H, r0, SPR, .02, 1.0, 9, .3, r0 * .7, 6, .6, .6, .3, .95); feet(s, r0, 5, SPR, 1., .4); top = P[-1]; ends = []
    for i in range(6): a = i * 2.39996 + R.normal(0, .2); Q = K.limb(s, top - UP * .1 * (i % 3), top + polar(a, .95 if i % 2 else .70) * h * R.uniform(.36, .46), r0 * .5, .035, 0, SPR, UP * h * .06, 6); ends += [Q[-1], Q[-2], Q[3]]
    ends.append(top + UP * h * .52); K.limb(s, top, ends[-1], r0 * .5, .04, 0, SPR); c = 0; mid = top + UP * h * .18
    for e in ends:
        r = np.hypot(e[0], e[2])
        for j in range(7): a = R.uniform(0, 6.28); o = polar(a); q = e + o * R.uniform(.15, 1.15) + UP * R.uniform(-.1, .45); z = min(q[1] - R.uniform(.55, 1.5), R.uniform(2.3, 3.6)); s.thin(c, (.55, 1.30, 1.04), (.40, 1.45, 1.06)); c += 1; s.card('weep', q, nz(-UP + nz(q - mid) * V(.22, 0, .22)), z, nz(V(q[0], .1, q[2])) + R.normal(0, .3, 3), 7, .06, (.08, 1.15), (1., .72), mid, .1, R.uniform(.62, .85), .75)
        K.bunch(s, e + UP * .15, .75, 3, ('locust', 'poplar'), mid, 1.25, 0, sway=.4)
    s.whole(); return s
def poplar(seed, l, h=16., r0=.17, wide=1.45, n=120):
    """A poplar beside a road: tall and narrow, the leaves never still."""
    s = Plant(seed); R = s.R; P, rad = stem(s, h, r0, BEE, .006, .8, 8, .1, .012, 10, .6, .4, .85); limbs = []; c = 0
    for i in range(20): q = .20 + .74 * i / 19; b = at(P, h * q); a = i * 2.39996; L = wide * 1.35 * (1.1 - .7 * q); limbs.append(K.limb(s, b, b + polar(a, 1.02 + R.normal(0, .08)) * L, r0 * .22 * (1.1 - q), .008, 0, BEE, UP * L * .05, 4))
    for i in range(n): Q = limbs[i % 20] if i % 9 else P[-3:]; u = R.uniform(.35, 1.) * (len(Q) - 1.01); k = int(u); b = Q[k] + (Q[k + 1] - Q[k]) * (u - k); o = nz(V(b[0], 0, b[2]) + R.normal(0, .25, 3) * V(1, 0, 1)); z = R.uniform(1.05, 1.5) * (1.1 - .3 * b[1] / h); s.thin(c, (.55, 1.28, 1), (.40, 1.42, 1)); c += 1; s.card('poplar', b - UP * z * .2, nz(UP * .8 + o * R.uniform(.35, .9)), z, o + UP * .3 + R.normal(0, .3, 3), 7, .3, (.12, .95), (.55, 1.), V(0, b[1] - 1., 0), .1, 1., .65)
    s.whole(); return s
def ivy(seed, l, w=2.6, h=3.6, n=9):
    """Creeper on a wall: lies in the plane z = 0 and looks along +z, root at the bottom."""
    s = Plant(seed); R = s.R
    for i in range(n): f = (i + .5) / n; y = h * f * R.uniform(.85, 1.05); L = R.uniform(1.0, 1.7) * (1.15 - .5 * f); x = R.normal(0, w * .22); a = R.uniform(.5, 2.64); d = V(np.cos(a), np.sin(a), 0); s.thin(i, (.7, 1.1, 1.1), (.55, 1.2, 1.2)); s.strip('ivy', V(x, y * .8, .05 + .012 * (i % 4)) - d * L * .4, d, L, L * R.uniform(.62, .9), 3, ((-1, 0), (0, .02), (1, 0)), 0, R.uniform(0, .3), 1., sway=(.0, .06), ao=(.7, 1.), up=V(0, 0, 1), flat=1.)
    s.whole(); return s
K.KINDS = {  # name: (builder, height, trunk radius, far, gone, how much it bends)
    'pineA': (lambda l: cpine(401, l), 12, .20, 24, 0, .3), 'pineB': (lambda l: cpine(402, l, 9., .23, .52, .36, 4, 1.7, .035, (1.05, 1.6), 9, 2.), 9, .23, 24, 0, .22), 'pineC': (lambda l: cpine(403, l, 6.2, .14, .30, .33, 5, 1.3, .035, (.80, 1.25), 7), 6.2, .14, 20, 0, .2), 'pineY': (lambda l: cpine(404, l, 2.7, .05, .16, .32, 4, .3, .02, (.60, .95), 2), 2.7, 0, 13, 0, .15),
    'cypress': (lambda l: cypress(405, l), 8.5, .15, 22, 0, .22),
    'oakA': (lambda l: oak(411, l), 8.5, .17, 23, 0, .3), 'oakB': (lambda l: oak(412, l, 5.8, .12, .33, 4, 6, 1.2, low=.24), 5.8, .12, 20, 0, .25), 'oakY': (lambda l: bushy(413, l, ('oakA', 'oakB', 'hazel'), 2.0, 14, .95, 1.55), 2.1, 0, 14, 130, .15),
    'locust': (lambda l: oak(421, l, 11.5, .24, .30, 5, 7, 1.75, ('locust',), SPR, .32, .9), 11.5, .24, 25, 0, .4), 'willow': (lambda l: weeping(422, l), 9.5, .24, 24, 0, .3), 'poplar': (lambda l: poplar(423, l), 16, .17, 26, 0, .7), 'peach': (lambda l: oak(424, l, 4.3, .085, .36, 4, 6, 1.05, ('peach', 'peachF'), BEE, .24, .5), 4.3, .085, 18, 0, .2),
    'vitex': (lambda l: bushy(431, l, ('vitex', 'vitexB'), 1.35, 9, .62), 1.4, 0, 12, 90, .12), 'jujube': (lambda l: bushy(432, l, ('jujube',), 1.7, 10, .7), 1.75, 0, 12, 90, .12), 'hazel': (lambda l: bushy(433, l, ('hazel', 'jujube'), 1.1, 8, .6), 1.15, 0, 11, 70, .1),
    'sorghum': (lambda l: sorg(441, l), 2.5, 0, 12, 120, .22), 'silver': (lambda l: tuft(442, l, 'silver', 1.55, 4, 1.05), 1.5, 0, 12, 85, .28),
    'hay': (lambda l: tuft(443, l, 'hay', .80, 3, 1.05), .8, 0, 9, 50, .12), 'green': (lambda l: tuft(444, l, 'green', .5), .5, 0, 9, 42, .1), 'flowers': (lambda l: tuft(445, l, 'flowerA', .6), .6, 0, 9, 42, .15), 'wild': (lambda l: tuft(446, l, 'wild', .75), .75, 0, 9, 46, .15), 'twigs': (lambda l: litter(447, l, 'boughD', 5, (.7, 1.3)), .15, 0, 9, 40, 0),
    'ivy': (lambda l: ivy(451, l), 3.6, 0, 11, 75, 0), 'ivyB': (lambda l: ivy(452, l, 4.2, 2.4, 10), 2.4, 0, 11, 75, 0),
}
def sorg(seed, l):
    """A square metre of a sorghum field."""
    s = Plant(seed); R = s.R; a0 = R.uniform(0, 3)
    for i in range(4): a = a0 + i * pi / 4 + R.normal(0, .1); b = polar(i * 2.39996) * (.14 + .16 * (i % 2)) - UP * .05; s.thin(i, (.76, 1.05, 1.08), (.5, 1.05, 1.25)); s.card('sorghumA' if i % 2 else 'sorghumB', b, nz(UP + R.normal(0, .05, 3)), 2.45 * R.uniform(.92, 1.06), polar(a), 7, .06, (.03, .55), (.38, 1.), None, 1., 1.0)
    return s
K.SPLIT = {'pineA': 4.4, 'poplar': 5., 'locust': 4.6, 'willow': 4.}; K.DIRECT = set(); K.NEAR = {}; K.LATE = {'hay': 26, 'green': 24}
if __name__ == '__main__': K.write()
