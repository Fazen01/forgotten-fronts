"""Builds the plants of the oasis and the desert out of the leaves painted by oasis.py and writes public/assets/models/oasis.ffm.
python tools/gen/oasis_trees.py"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oasis, hills_trees as H, summer_trees as M, forest_trees as T, jungle_trees as K
from forest_trees import Plant, V, UP, polar, nz, stem, feet, at, bushy, tuft, litter, smooth, HANG, FLAT, pi
K.CELLS = oasis.CELLS; K._hull.clear(); K.OUT = os.path.join(os.path.dirname(K.OUT), 'oasis.ffm')
K.TMP = os.path.join(os.path.dirname(K.TMP), 'oasis'); os.makedirs(K.TMP, exist_ok=True)
for k in oasis.CELLS:
    a, b = oasis.name(k), os.path.join(K.TMP, k + '.npz')
    if os.path.exists(a) and (not os.path.exists(b) or os.path.getmtime(a) > os.path.getmtime(b)): open(b, 'wb').write(open(a, 'rb').read())
PALM, OLI, WOO, CAC = 'd_palm', 'd_olive', 'f_wood', 'd_cactus'
KEEL = ((-1, .46), (-.5, .20), (0, 0), (.5, .20), (1, .46)); KEEL1 = ((-1, .4), (0, 0), (1, .4))
def date(seed, l, h=11., lean=.8, nf=34, L=3.7, r=.21, skirt=9, fruit=5, sucker=0):
    """Date palm: a straight trunk armoured with the stumps of old fronds, a full round head of stiff grey-green fronds, bunches of dates under it, a skirt of dead fronds."""
    s = Plant(seed); R = s.R; n = 8; t = np.linspace(0, 1, n); ln = polar(R.uniform(0, 6.28)) * lean; P = np.stack([ln[0] * t ** 1.6, -.3 + (h + .3) * t, ln[2] * t ** 1.6], 1); P += np.outer(np.sin(t * pi * 1.4) * .008 * h, polar(R.uniform(0, 6))); rad = r * (1.04 - .16 * t) + r * .55 * np.exp(-np.maximum(P[:, 1], 0) / .30); s.tube(P, rad, PALM, 10, (1, 0, 0, 1), k=.85); top = P[-1]; ax = nz(P[-1] - P[-2])
    s.tube([top - ax * .55, top - ax * .1, top + ax * .35, top + ax * .8], [r * .9, r * 1.55, r * 1.25, r * .3], PALM, 9, (.62, 0, 0, 1), k=1.1)
    for i in range(nf):  # the youngest stand like a brush, the oldest hang below the level
        q = i / (nf - 1); az = i * 2.39996 + R.normal(0, .10); el = 1.42 - 2.02 * q ** .86 + R.normal(0, .05); f = L * (.66 + .36 * np.sin(pi * min(1, .28 + q * .62))) * R.uniform(.94, 1.06); d = nz(polar(az, el) + ax * .10); b = top + ax * (.62 - .62 * q) + polar(az) * r * .7
        s.thin(i, (.80, 1, 1.18), (.42, 1.02, 1.45)); s.strip('date', b, d, f, f * .275, 6, KEEL, .62 * (.70 + .75 * q) * R.uniform(.8, 1.2), roll=R.normal(0, .25), sway=(.01, .42), ao=(.50 - .14 * q, 1.02 - .20 * q), dry=max(0, q - .88) * 2.6, curl=R.normal(0, .28))
    for i in range(skirt): az = i * 2.39996 + R.normal(0, .3); s.thin(i, (.6, 1, 1.3), (.35, 1, 1.7)); s.strip('dateB', top - ax * R.uniform(.10, .55) + polar(az) * r * .9, polar(az, R.uniform(-1.25, -.85)), L * R.uniform(.5, .72), L * .22, 4, KEEL1, .45, roll=R.normal(0, .5), sway=(.02, .30), ao=(.42, .75), curl=R.normal(0, .7))
    for i in range(fruit):
        az = i * 2.39996 + .7; o = polar(az); s.thin(i, (.8, 1.05, 1.1), (.4, 1.2, 1.4)); e = top + ax * .05 + o * (r + .42); Q = K.curve(top + ax * .25 + o * r * .6, e, UP * .22, 4); s.tube(Q, .022, 'f_wood', 4, (.8, .05, 0, 1)); s.card('dates', e + UP * .06, nz(-UP + o * .16), R.uniform(.95, 1.2), o + R.normal(0, .3, 3), 7, .12, (.02, .22), (.95, .62), top - UP * .8, .2, .95, .5); s.card('dates', e + UP * .05, nz(-UP + o * .16), 1.0, polar(az + 1.5), 6, .12, (.02, .22), (.95, .62), top - UP * .8, .2, .95, .5)
    s.whole()
    for i in range(sucker):  # young shoots at the foot
        a = i * 2.1 + R.normal(0, .3); b = polar(a) * (r + .20) - UP * .05
        for j in range(8): az = a + (j - 3.5) * .5 + R.normal(0, .1); s.thin(j, (.75, 1, 1.2), (.4, 1, 1.5)); s.strip('date', b, polar(az, R.uniform(.55, 1.2)), R.uniform(1.2, 1.9), .46, 4, KEEL1, .5, sway=(.02, .4), ao=(.5, 1.), curl=R.normal(0, .3))
        s.whole()
    return s
def young(seed, l, n=20, L=2.7):
    """A young date palm that has no trunk yet: a fountain of fronds, thick enough to hide behind."""
    s = Plant(seed); R = s.R; s.tube([-UP * .2, UP * .25, UP * .55], [.26, .24, .10], PALM, 8, (.6, 0, 0, 1))
    for i in range(n): q = i / (n - 1); az = i * 2.39996 + R.normal(0, .12); el = 1.40 - 1.02 * q ** .9; f = L * (.75 + .3 * np.sin(pi * min(1, .3 + q * .6))) * R.uniform(.92, 1.08); s.thin(i, (.7, 1, 1.25), (.4, 1.02, 1.5)); s.strip('date', UP * (.42 - .25 * q) + polar(az) * .16, polar(az, el), f, f * .29, 6, KEEL, .80 * (.75 + .5 * q), roll=R.normal(0, .25), sway=(.02, .45), ao=(.42, 1.), dry=max(0, q - .85) * 2.5, curl=R.normal(0, .3))
    return s
def olive(seed, l, h=5.2, r0=.26, wide=.36):
    """An old olive tree: a short trunk like twisted rope, split in two, a loose silver crown."""
    s = Plant(seed); R = s.R; tops = []; a0 = R.uniform(0, 6)
    for j in range(2): o = polar(a0 + j * pi); P = np.stack([o * .10 * (1 - k) + o * k ** 1.5 * .55 + polar(a0 + j * pi + k * 3.0) * .09 + UP * (-.25 + (h * .33 + .25) * k) for k in np.linspace(0, 1, 7)]); s.tube(P, r0 * np.array([1.5, 1.12, .86, .80, .74, .68, .62]), OLI, 8, (.92, 0, 0, 1), k=1.1); tops.append(P[-1])
    feet(s, r0 * 1.2, 5, OLI, .7, 0.); ends = []
    for t in tops:
        for i in range(3): a = i * 2.1 + R.uniform(0, 6); e = t + polar(a, .75) * h * R.uniform(.24, .34) + nz(V(t[0], 0, t[2])) * .35; Q = K.limb(s, t - UP * .08, e, r0 * .48, .035, 0, OLI, UP * R.uniform(-.15, .2), 5); ends += [Q[-1], Q[3]]
        ends.append(t + UP * h * .32); K.limb(s, t, ends[-1], r0 * .4, .03, 0, OLI)
    c = np.mean(tops, 0) + UP * h * .22
    for e in ends: K.bunch(s, e, .80 * h / 5.2, 9, ('oliveA', 'oliveB'), c, 1.25 * h / 5.2, 0, sway=.4)
    s.whole(); return s
def cactus(seed, l, h=2.0, wide=1.1, arms=7, low=False):
    """Prickly pear: pads that grow out of pads. A hedge of them stops a man, but not what he shoots."""
    s = Plant(seed); R = s.R; pads = []
    def grow(b, d, f, z, k):
        s.thin(len(pads), (.72, 1.12, 1.12), (.5, 1.25, 1.3)); top = b + d * z * .84; last = k == 0 or top[1] > h; s.card('padB' if last and R.random() < .62 else 'padA', b, d, z, f, 7, R.normal(0, .12), (0, .02), (.50 + .28 * min(1, b[1] / h), .72 + .3 * min(1, top[1] / h)), V(0, h * .35, 0), .25, 1., .35, dome=.05); pads.append(b)
        if last: return
        sd = np.cross(d, f)
        for j in range(2 if R.random() < .72 else 3 if k > 2 else 1): t = R.uniform(-.62, .62) if j else R.uniform(-.25, .25); t = t if j == 0 else (np.sign(t) or 1) * max(.40, abs(t)); nd = nz(d * np.cos(t) + sd * np.sin(t) + UP * .22 + R.normal(0, .16, 3)); q = K.turn(nz(f), nd, R.normal(0, .75)); grow(b + (d * np.cos(t * .9) * .80 + sd * np.sin(t * .9) * .40) * z, nd, q, z * R.uniform(.84, .98), k - 1)
    for i in range(arms): a = i * 2.39996 + R.normal(0, .2); q = np.sqrt((i + .3) / arms); b = polar(a) * wide * q * .62 - UP * .10; d = nz(UP + polar(a) * R.uniform(.15, .75) * (q + .2)); (i < 3 and not low) and s.tube([b - UP * .1, b + d * .30], [.11, .08], CAC, 6, (.6, 0, 0, 1)); grow(b + d * (.18 if i < 3 and not low else 0), d, polar(a + R.normal(0, .8)), R.uniform(.44, .56), 1 if low else 2 + (R.random() < .6))
    s.whole(); return s
def agave(seed, l, n=26, L=1.05):
    s = Plant(seed); R = s.R
    for i in range(n): q = i / (n - 1); az = i * 2.39996; el = 1.38 - 1.18 * q; s.thin(i, (.65, 1, 1.3), (.45, 1, 1.5)); s.strip('agave', UP * .05 + polar(az) * .08, polar(az, el), L * R.uniform(.85, 1.1) * (.72 + .35 * np.sin(pi * min(1, .25 + q * .7))), .17, 4, ((-1, .34), (0, 0), (1, .34)), R.uniform(-.15, .55) * (.3 + q), sway=(0, .02), ao=(.45, 1.), curl=R.normal(0, .15), flat=.8)
    return s
def shrub(seed, l, cells, h, n, spread, size, legs=3, mat=WOO):
    """A tall bush on a few stems."""
    s = Plant(seed); R = s.R; ends = []
    for i in range(legs): a = i * 2.1 + R.normal(0, .3); e = polar(a) * spread * R.uniform(.35, .6) + UP * h * R.uniform(.48, .62); K.limb(s, polar(a) * .08 - UP * .15, e, .045, .015, 0, mat, UP * .1, 4); ends.append(e)
    for i in range(n): a = i * 2.39996; q = np.sqrt((i + .4) / n); y = h * R.uniform(.10, .62) * (1.05 - .45 * q); b = polar(a) * spread * q * .72 + UP * y; d = nz(UP * .9 + polar(a) * q * 1.05 + R.normal(0, .14, 3)); z = size * R.uniform(.8, 1.12); s.thin(i, (.6, 1.18, 1.18), (.42, 1.3, 1.4)); s.card(cells[i % len(cells)], b, d, z, polar(a + R.normal(0, .5), .35), 7, R.uniform(.1, .4), (.06, .5), (.45, 1.), V(0, h * .30, 0), 0., 1.05, .6)
    s.whole(); return s
def wallflower(seed, l, w=2.8, h=2.6, n=8):
    """Bougainvillea on a wall: lies in the plane z = 0 and looks along +z, root at the bottom."""
    s = Plant(seed); R = s.R; s.tube([V(.1, -.1, .05), V(.02, h * .3, .07), V(-.1, h * .55, .06)], [.045, .035, .02], WOO, 5, (.7, 0, 0, 1))
    for i in range(n): f = (i + .5) / n; y = h * (.28 + .70 * f) * R.uniform(.93, 1.05); L = R.uniform(1.0, 1.5) * (.75 + .5 * f); x = R.normal(0, w * .20) * (.6 + f); a = R.uniform(-.5, .5); d = V(np.cos(a), np.sin(a), 0); s.thin(i, (.7, 1.1, 1.1), (.55, 1.2, 1.2)); s.strip('wallB', V(x, y, .06 + .014 * (i % 4)) - d * L * .5, d, L, L * R.uniform(.62, .85), 3, ((-1, 0), (0, .10), (1, 0)), 0, R.uniform(0, .3), 1., sway=(.0, .05), ao=(.8, 1.), up=V(0, 0, 1), flat=1.)
    for i in range(7): x = R.uniform(-.5, .5) * w; s.thin(i, (.6, 1.1, 1.2), (.4, 1.2, 1.3)); s.card('bougA' if i % 2 else 'bougB', V(x, h * R.uniform(.55, .95), .08), nz(V(R.normal(0, .6), R.uniform(-.3, .8), .75)), R.uniform(.55, .85), V(0, .3, 1), 6, .5, (.05, .4), (.75, 1.), V(x * .6, h * .6, -.6), 0., 1., .6)
    s.whole(); return s
def cypress(seed, l, h=11., w=.72, r=.16):
    """A cypress: a dark flame, dense from the foot to the point."""
    s = Plant(seed); R = s.R; s.tube([-UP * .3, UP * .5, UP * h * .5, UP * h * .86], [r * 1.5, r, r * .6, .03], WOO, 7, (.7, 0, 0, 1)); n = int(h * 6.4)
    for i in range(n):
        q = (i + .5) / n; y = .16 + (h - .9) * q ** 1.04; a = i * 2.39996 + R.normal(0, .2); k = np.sin(pi * min(1, .30 + q * .72)) ** .75; o = polar(a); z = (1.75 - .55 * q) * R.uniform(.88, 1.12) * (h / 11) ** .4; s.thin(i, (.62, 1.16, 1.2), (.42, 1.25, 1.4)); s.card('cyp', UP * y + o * w * k * .42 - UP * .12, nz(UP + o * .16 + R.normal(0, .05, 3)), z, o + UP * .15 + R.normal(0, .25, 3), 7, .22, (.02, .16), (.58, .98), UP * y * .98, .15, .84, .55)
    s.card('cyp', UP * (h - 1.35), UP, 1.4, polar(1.), 7, 0, (.1, .3), (.9, 1.), UP * (h - 2), 0., .6, .3); s.card('cyp', UP * (h - 1.35), UP, 1.4, polar(2.6), 7, 0, (.1, .3), (.9, 1.), UP * (h - 2), 0., .6, .3); s.whole(); return s
def fruittree(seed, l, h=3.3, cells=('lemon', 'garden', 'lemon')):
    """A small round tree on a short stem."""
    s = Plant(seed); R = s.R; s.tube([-UP * .25, UP * .4, UP * h * .34], [.12, .085, .07], WOO, 7, (.8, 0, 0, 1)); t = UP * h * .33; ends = []
    for i in range(5): a = i * 1.2566 + R.uniform(0, .5); e = t + polar(a, .75) * h * R.uniform(.24, .32); Q = K.limb(s, t - UP * .05, e, .045, .015, 0, WOO, UP * .08, 4); ends.append(Q[-1])
    ends.append(t + UP * h * .36); c = t + UP * h * .20
    for e in ends: K.bunch(s, e, h * .19, 10, cells, c, h * .29, 0, sway=.3)
    s.whole(); return s
def plane(seed, l, h=12.5, r0=.42):
    """The old plane tree of the square: a thick pale trunk that parts low, a wide roof of leaves."""
    s = Plant(seed); R = s.R; s.tube([-UP * .3, UP * .6, UP * 1.8, UP * 3.1], [r0 * 1.6, r0 * 1.08, r0, r0 * .98], 'f_beech', 12, (.9, 0, 0, 1)); feet(s, r0 * 1.2, 6, 'f_beech', .9, 0.); t = UP * 3.0; ends = []
    for i in range(6):
        a = i * 1.0472 + R.uniform(-.2, .2); e = t + polar(a, R.uniform(.42, .72)) * h * R.uniform(.36, .44); Q = K.limb(s, t - UP * .15, e, r0 * .52, .08, 0, 'f_beech', UP * R.uniform(.1, .5), 6); ends += [Q[-1], Q[4]]
        for j in range(3): b = Q[3 + j % 3]; f = b + polar(a + (j - 1) * .9, R.uniform(.3, 1.)) * h * R.uniform(.14, .20); K.limb(s, b, f, .09, .03, 0, 'f_beech'); ends.append(f)
    ends.append(t + UP * h * .52); K.limb(s, t, ends[-1], r0 * .5, .06, 0, 'f_beech'); c = t + UP * h * .26
    for e in ends: K.bunch(s, e, h * .13, 12, ('garden', 'boughD', 'garden'), c, h * .175, 0, sway=.4)
    s.whole(); return s
def carob(seed, l, h=6.2, r0=.24):
    """A carob tree: wide, dark and thick right down to the height of a man; the best shade on the island."""
    s = Plant(seed); R = s.R; s.tube([-UP * .25, UP * .5, UP * 1.5], [r0 * 1.5, r0 * 1.05, r0 * .95], WOO, 9, (.9, 0, 0, 1)); t = UP * 1.45; ends = []
    for i in range(6):
        a = i * 1.0472 + R.uniform(-.25, .25); e = t + polar(a, R.uniform(.22, .62)) * h * R.uniform(.34, .42); Q = K.limb(s, t - UP * .1, e, r0 * .5, .05, 0, WOO, UP * R.uniform(.1, .4), 5); ends += [Q[-1], Q[3]]
    ends += [t + UP * h * .56, t + UP * h * .42 + polar(.8) * 1.2, t + UP * h * .42 + polar(3.9) * 1.2]; K.limb(s, t, ends[-3], r0 * .5, .05, 0, WOO); c = t + UP * h * .22
    for e in ends: K.bunch(s, e, h * .17, 9, ('boughD', 'boughD', 'garden'), c, h * .24, 0, sway=.25)
    s.whole(); return s
def lentisk(seed, l, h=1.5, wide=1.25):
    """A mastic bush: a dense round cushion of dark leaves from the ground up."""
    s = Plant(seed); R = s.R; c = UP * h * .35
    for i in range(6): a = i * 2.39996; q = np.sqrt((i + .3) / 6) * .55; e = polar(a) * wide * q + UP * h * (.62 - .42 * q); K.limb(s, polar(a) * .08 - UP * .1, e, .035, .015, 0, WOO, UP * .1, 3); K.bunch(s, e, h * .30, 6, ('boughD', 'garden', 'boughD'), c, h * .50, 0, sway=.2)
    s.whole(); return s
def vinebush(seed, l, h=1.05):
    """A vine of a vineyard without wires: a knotty foot and long shoots that fall over."""
    s = Plant(seed); R = s.R; s.tube([-UP * .15, UP * .18 + V(.03, 0, .02), UP * .40], [.07, .055, .065], OLI, 6, (.8, 0, 0, 1))
    for i in range(11): a = i * 2.39996; q = np.sqrt((i + .4) / 11); b = UP * .34 + polar(a) * .10; s.thin(i, (.6, 1.1, 1.15), (.45, 1.2, 1.3)); s.card('vineF' if i % 3 else 'garden', b + polar(a) * q * .34 + UP * (.14 - .16 * q), nz(polar(a) * (.35 + q * .9) + UP * (1.0 - .75 * q)), h * R.uniform(.62, .85), UP * .8 + polar(a) * .3 + R.normal(0, .2, 3), 7, .55, (.05, .4), (.55, 1.), UP * .2, .1, 1.05, .5)
    s.whole(); return s
def vineroof(seed, l, n=7, w=2.1):
    """A piece of vine on the laths of a pergola: lies flat at height 0, shoots hang down at the edge."""
    s = Plant(seed); R = s.R
    for i in range(n): a = i * 2.39996; q = np.sqrt((i + .2) / n); o = polar(a) * q * w * .42; s.thin(i, (.7, 1.05, 1.1), (.5, 1.1, 1.2)); g = R.uniform(0, 6.28); d = polar(g); z = R.uniform(1.05, 1.35); s.strip('vineF', o - d * z * .5 + UP * (.05 + .035 * (i % 4)), d, z, z, 3, ((-1, -.06), (0, .05), (1, -.06)), R.uniform(-.1, .25), sway=(.0, .06), ao=(.8, 1.), flat=.9)
    for i in range(6): a = i * 1.05 + R.uniform(0, .6); o = polar(a) * w * R.uniform(.34, .5); s.thin(i, (.6, 1.1, 1.2), (.4, 1.2, 1.3)); s.strip('vineF', o + UP * .10, nz(polar(a) * .55 - UP * .5), R.uniform(.6, .95), .75, 3, ((-1, -.05), (0, .05), (1, -.05)), .7, sway=(.02, .35), ao=(.95, .7))
    s.whole(); return s
def pots(seed, l):
    """Geraniums without their pot."""
    s = Plant(seed); R = s.R
    for i in range(5): a = i * 2.39996; q = np.sqrt((i + .2) / 5); s.card('ger', polar(a) * q * .09 - UP * .03, nz(UP + polar(a) * q * .7), R.uniform(.38, .50), polar(a + R.normal(0, .5), .4), 7, .3, (.02, .25), (.55, 1.), V(0, -.1, 0), 0., 1.05, .55)
    return s
K.KINDS = {  # name: (builder, height, trunk radius, far, gone, how much it bends)
    'dateA': (lambda l: date(601, l), 14.2, .23, 30, 0, .32), 'dateB': (lambda l: date(602, l, 8.2, 1.3, 31, 3.6, .22, 7, 6, 2), 11.4, .24, 28, 0, .26), 'dateC': (lambda l: date(603, l, 5.0, .5, 28, 3.3, .23, 5, 6, 3), 8., .25, 25, 0, .18), 'dateD': (lambda l: date(604, l, 13.6, 1.8, 33, 3.6, .19, 11, 4), 16.8, .21, 32, 0, .45), 'dateE': (lambda l: date(605, l, 6.6, 3.0, 28, 3.4, .21, 6, 5), 9.4, .23, 27, 0, .25),
    'dateY': (lambda l: young(606, l), 2.6, 0, 15, 0, .1), 'dateZ': (lambda l: young(607, l, 14, 1.8), 1.8, 0, 12, 0, .1),
    'oliveA': (lambda l: olive(611, l), 5.2, .30, 21, 0, .16), 'oliveB': (lambda l: olive(612, l, 4.1, .22), 4.1, .26, 19, 0, .15),
    'pom': (lambda l: shrub(613, l, ('pom', 'garden', 'pom'), 2.6, 22, 1.15, 1.15), 2.7, 0, 16, 0, .15), 'oleander': (lambda l: shrub(614, l, ('oleander',), 2.2, 20, 1.0, 1.25), 2.4, 0, 15, 0, .18), 'tamarisk': (lambda l: shrub(615, l, ('tamarisk',), 3.4, 26, 1.7, 1.75, 5), 3.7, 0, 18, 0, .3),
    'boug': (lambda l: shrub(616, l, ('bougA', 'bougB'), 1.9, 20, 1.15, 1.15), 2.1, 0, 15, 0, .12), 'bougW': (lambda l: wallflower(617, l), 2.8, 0, 14, 0, 0),
    'cactusA': (lambda l: cactus(621, l), 2.1, .42, 17, 0, 0), 'cactusB': (lambda l: cactus(622, l, 1.5, 1.2, 8), 1.6, .45, 15, 0, 0), 'cactusC': (lambda l: cactus(623, l, .8, .7, 5, True), .9, 0, 12, 70, 0), 'agave': (lambda l: agave(624, l), 1.0, 0, 12, 80, 0),
    'reed': (lambda l: tuft(631, l, 'reed', 2.7, 5, 1.05), 2.6, 0, 14, 0, .3), 'scrub': (lambda l: bushy(632, l, ('scrub', 'scrubB'), .85, 7, .5), .85, 0, 11, 80, .05), 'scrubS': (lambda l: bushy(633, l, ('scrubB',), .5, 4, .25), .5, 0, 9, 50, .04), 'halfa': (lambda l: tuft(634, l, 'halfa', .95, 4, 1.1), .9, 0, 11, 75, .12), 'halfaS': (lambda l: tuft(635, l, 'halfa', .55, 3, 1.15), .55, 0, 9, 45, .1),
    'crop': (lambda l: tuft(636, l, 'crop', .62, 3, 1.1), .6, 0, 9, 46, .12), 'green': (lambda l: tuft(637, l, 'green', .5), .5, 0, 9, 42, .1), 'flowers': (lambda l: tuft(638, l, 'flowerA', .55), .55, 0, 9, 42, .12), 'fronds': (lambda l: litter(639, l, 'dateB', 4, (1.3, 2.4), .10), .2, 0, 10, 48, 0),
    # the Greek island
    'cypA': (lambda l: cypress(641, l), 11., .20, 24, 0, .10), 'cypB': (lambda l: cypress(642, l, 7.6, .62, .13), 7.6, .16, 21, 0, .08), 'lemon': (lambda l: fruittree(643, l), 3.2, .12, 17, 0, .1), 'planeA': (lambda l: plane(644, l), 12.5, .46, 30, 0, .15),
    'carob': (lambda l: carob(651, l), 6.2, .24, 22, 0, .1), 'lentA': (lambda l: lentisk(652, l), 1.5, 0, 14, 0, .08), 'lentB': (lambda l: lentisk(653, l, 1.0, .95), 1.0, 0, 12, 110, .06),
    'vineB': (lambda l: vinebush(645, l), 1.0, 0, 12, 90, .05), 'vineP': (lambda l: vineroof(646, l), .4, 0, 14, 110, 0), 'ger': (lambda l: pots(647, l), .5, 0, 9, 45, .05),
}
K.SPLIT = {'dateA': 7.4, 'dateB': 5.2, 'dateD': 9.6, 'dateE': 4.6}; K.DIRECT = set(); K.NEAR = {}; K.LATE = {'halfa': 26, 'crop': 24}
if __name__ == '__main__': K.write()
