"""Builds the plants of the northern forest out of the branches painted by forest.py and writes public/assets/models/forest.ffm.
Same technique as the jungle (jungle_trees.py): every plant has a detailed, a middle and a simple version that slide into each other, and one for shadows.
python tools/gen/forest_trees.py"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forest, jungle_trees as K
from jungle_trees import Plant, V, UP, polar, nz, turn, side_of, curve, FROND, FROND1, HANG, FLAT, FOLD, CUP
from jungle_trees import smooth
pi = np.pi
def nothing(): pass
K.CELLS, K.TMP, K.fan_uv = forest.CELLS, forest.TMP, nothing; K.CELLS['mossy'] = K.CELLS['moss']; K._hull.clear(); K.OUT = os.path.join(os.path.dirname(K.OUT), 'forest.ffm')
SPR, BEE, BIR, PIN, WOO = 'f_spruce', 'f_beech', 'f_birch', 'f_pine', 'f_wood'
NEED = ((-1, -.62), (-.5, -.20), (0, 0), (.5, -.20), (1, -.62)); LOW = ((0, 0), (.5, .03), (1, 0))
def at(P, y): return V(np.interp(y, P[:, 1], P[:, 0]), y, np.interp(y, P[:, 1], P[:, 2]))
def stem(s, h, r0, mat, wob=.010, flare=.9, seg=9, moss=.35, top=.012, n=9, k=.8, lean=0., pw=.85, col=.92):
    """A trunk that stands straight, as trees in a wood do, a little thicker at the foot."""
    R = s.R; t = np.linspace(0, 1, n) ** 1.15; y = -.35 + (h + .35) * t; ln = polar(R.uniform(0, 6.28)); P = np.stack([ln[0] * lean * t ** 1.6, y, ln[2] * lean * t ** 1.6], 1); P += np.outer(np.sin(t * pi * 2.4 + 1) * h * wob, polar(R.uniform(0, 6.28))); P[0, [0, 2]] = P[1, [0, 2]]; rad = np.maximum(r0 * (1 - t) ** pw, top) + r0 * flare * np.exp(-np.maximum(P[:, 1], 0) / .30) * .6; s.tube(P, rad, mat, seg, (col, 0, moss, 1), k=k, moss=moss * (.16 + .84 * np.exp(-np.maximum(P[:, 1], 0) / 1.3))); return P, rad  # moss climbs from the foot
def feet(s, r0, n, mat, reach=1.1, moss=.8):
    """Roots that run out from the foot of the trunk into the ground."""
    R = s.R; a0 = R.uniform(0, 6.28)
    for i in range(n): a = a0 + i * 2 * pi / n + R.normal(0, .2); L = reach * R.uniform(.7, 1.15); w = R.normal(0, .25); t = np.linspace(0, 1, 5); P = np.stack([np.cos(a + w * t) * (r0 * .7 + L * t), .28 * (1 - t) ** 1.8 - .52 * t ** 1.25 - .02, np.sin(a + w * t) * (r0 * .7 + L * t)], 1); s.thin(i, (.6, 1, 1.1)); s.tube(P, r0 * .48 * (1 - .82 * t) + .012, mat, 6, (.80, 0, moss, 1), k=.9)
    s.whole()
def dead(s, P, y0, y1, n, L=(.6, 1.5), sag=-.12):
    """Bare grey branches low on the trunk."""
    R = s.R
    for i in range(n):
        y = y0 + (y1 - y0) * (i + R.random()) / n; a = i * 2.39996 + R.normal(0, .3); l = R.uniform(*L) * (.6 + .4 * (y - y0) / max(.1, y1 - y0)); s.thin(i, (.5, 1.1, 1.2), (0, 1, 1)); s.strip('boughD', at(P, y), polar(a, sag + R.normal(0, .14)), l, l * .46, 3, FROND1, R.uniform(.0, .35), roll=R.normal(0, .6), sway=(.0, .25), ao=(.42, .72), flat=1.)
    s.whole()
def spruce(seed, l, h=23., r0=.21, low=.33, wide=2.5, gap=(.80, .46), per=5, dry=13, roots=4, cells=('boughA', 'boughA', 'boughB'), full=1., lead=1.8, under=True):
    """A spruce: a straight trunk, whorls of branches that hang and lift their tips, short ones at the top, dead ones below the crown."""
    s = Plant(seed); R = s.R; P, rad = stem(s, h, r0, SPR, .0035 if h > 6 else .006, seg=9 if h > 6 else 6); roots and feet(s, r0, roots, SPR); y0 = low * h; dry and dead(s, P, min(1.5, y0 * .4), y0 + h * .05, dry); y = y0; j = 0; c = 0
    while y < h * .965:
        q = (y - y0) / (h - y0); f = (1 - q) ** .80 * min(1., .62 + q * 2.6) + .10; m = per if q < .7 else per - 1; a0 = R.uniform(0, 6.28)
        for i in range(m):
            if R.random() > full: continue
            a = a0 + i * 2 * pi / m + R.normal(0, .16); L = max(wide * f * R.uniform(.80, 1.14), .16 * min(1, h / 4)); el = -.42 + 1.02 * q ** .8 + R.normal(0, .07); b = at(P, y + R.uniform(-.12, .12) * gap[0]); cell = cells[int(R.integers(len(cells)))]; ao = (.30 + .25 * q, .74 + .26 * q)
            s.thin(c, (.66, 1.04, 1.22), (.52, 1.08, 1.42)); c += 1; s.strip(cell, b, polar(a, el), L, L * (R.uniform(.46, .60) if L > 1 else .68), 4 if L > 1.3 else 3, NEED, -.40 + .55 * q + R.normal(0, .08), roll=R.normal(0, .13), sway=(.0, .16 + .2 * min(1, 3 / h)), ao=ao, flat=.55)
            if under and L > .9 and i % 2 == 0: s.only(); s.strip(cell, b + polar(a, el) * L * .12, polar(a, el), L * .84, L * .60, 3, LOW, -.40 + .55 * q, roll=pi / 2 + R.normal(0, .15), sway=(.0, .24), ao=(.26 + .2 * q, .60 + .2 * q), flat=.4)
        y += gap[0] + (gap[1] - gap[0]) * q; j += 1
    s.whole(); top = at(P, h - lead * .93)
    for i in range(2): s.thin(i, (1, 1, 1.1), (.5, 1, 1.2)); s.card('leader', top, UP, lead, polar(i * pi / 2 + .4), 7, .04, (.02, .2), (.7, 1.), V(0, h - lead, 0), .6, .62, .4)
    return s
def tips_of(s, starts, h, wide, r0, mat, fork=2, up=.55, bow=.10):
    """Branches that fork twice; gives back their ends."""
    R = s.R; ends, mids = [], []
    for i, (b, a, k) in enumerate(starts):
        e = b + polar(a, up + R.normal(0, .14)) * h * wide * k; Q = K.limb(s, b, e, r0 * .42 * k ** .5, r0 * .13, 0, mat, UP * h * wide * bow * R.uniform(-.2, 1), 5); ends.append(e); mids.append(Q[len(Q) // 2])
        for j in range(fork): p = Q[len(Q) // 2 + j % 2]; e2 = p + polar(a + (j * 2 - 1) * R.uniform(.6, 1.1), up * .7 + R.normal(0, .2)) * h * wide * k * R.uniform(.45, .75); K.limb(s, p, e2, r0 * .20, r0 * .05, 0, mat, n=4); ends.append(e2)
    return ends, mids
def layers(s, limbs, cell, n, L, wide=.52, sag=.25, ao=(.5, 1.), w=(.62, 1.10, 1.24), w2=(.36, 1.15, 1.5), dry=0.):
    """Flat sprays left and right of the branches, one above the other like shelves, as beeches have them."""
    R = s.R; c = 0
    for P in limbs:
        l = np.linalg.norm(P[-1] - P[0]); d0 = nz(P[-1] - P[0]); m = max(2, round(l * n)); a0 = np.arctan2(d0[2], d0[0])
        for j in range(m): u = (.30 + .70 * (j + R.random()) / m) * (len(P) - 1); q = min(len(P) - 2, int(u)); b = P[q] + (P[q + 1] - P[q]) * (u - q); z = R.uniform(*L); s.thin(c, w, w2); c += 1; s.strip(cell if isinstance(cell, str) else cell[int(R.integers(len(cell)))], b, polar(a0 + (1 if j % 2 else -1) * R.uniform(.35, 1.05), R.normal(.06, .16)), z, z * wide, 3, HANG, sag * R.uniform(.3, 1.6), roll=R.normal(0, .28), sway=(.08, .55), ao=ao, flat=1., dry=dry)
    s.whole()
def beech(seed, l, h=21., r0=.27, tone='gold', low=.46, wide=.25, forks=5, side_=3, per=6, size=1.9, mat=BEE, cards=('goldA', 'goldA', 'copperA'), flats=('beechG', 'beechG', 'beechC'), thin_=1.):
    """A beech in November: a smooth grey pillar, arms that reach up, half its golden leaves still there."""
    s = Plant(seed); R = s.R; H = h * low; P, rad = stem(s, H, r0, mat, .008, 1.1, 11, .55, r0 * .60, 8, .55, .4, .30, .95); feet(s, r0, 5, mat, 1.2, .95); top = P[-1]; st = [(top - UP * .22 * i, i * 2.39996 + R.normal(0, .2), R.uniform(.85, 1.15)) for i in range(forks)]; ends, mids = tips_of(s, st, h, wide, r0, mat, 2, .95, .06); lead = top + UP * h * .30 + polar(R.uniform(0, 6)) * .5; K.limb(s, top, lead, r0 * .45, r0 * .1, 0, mat); ends.append(lead); big = list(s.limbs); s.limbs = []
    for i in range(side_): y = H * (.42 + .5 * (i + .5) / side_); a = i * 2.2 + R.uniform(0, 1); b = at(P, y); K.limb(s, b, b + polar(a, .22 + R.normal(0, .12)) * R.uniform(1.9, 3.2), r0 * .16, r0 * .035, 0, mat, UP * .15, 5)
    layers(s, s.limbs, flats, 2.6, (1.0, 1.7), ao=(.6, 1.)); c = top + UP * h * .10; layers(s, big, flats, 1.05 * thin_, (1.4, 2.3), ao=(.45, .9))
    for e in ends: K.bunch(s, e, 1.05, max(3, round(per * R.uniform(.7, 1.2) * thin_)), cards, c, size, 0, sway=.5)
    s.whole(); return s
def sapling(seed, l, h=3.6, cells=('beechC', 'beechC', 'beechG'), mat=BEE, n=17, L=(.8, 1.4), low=.12):
    """A young beech keeps its copper leaves all winter."""
    s = Plant(seed); R = s.R; P, _ = stem(s, h, .038, mat, .02, .6, 6, .2, .008, 6, 1.2, .35, .8)
    for i in range(n): q = low + (1 - low) * i / (n - 1); b = at(P, h * q * .98); a = i * 2.39996 + R.normal(0, .25); z = R.uniform(*L) * (1.12 - .62 * q); s.thin(i, (.65, 1.12, 1.2), (.6, 1.1, 1.3)); s.strip(cells[int(R.integers(len(cells)))], b, polar(a, .20 + .75 * smooth((q - .7) * 3) + R.normal(0, .14)), z, z * .54, 3, HANG, .38 * R.uniform(.4, 1.4), roll=R.normal(0, .25), sway=(.06, .55), ao=(.55, 1.), flat=1.)
    return s
def birch(seed, l, h=15., r0=.12, cell='birchY', per=9):
    s = Plant(seed); R = s.R; P, rad = stem(s, h, r0, BIR, .012, .6, 8, .25, .012, 10, .7, .8, .9); limbs = []
    for i in range(13): q = .34 + .62 * i / 12; b = at(P, h * q); a = i * 2.39996 + R.normal(0, .2); L = h * .17 * (1.12 - .75 * q) * R.uniform(.8, 1.2) + .5; Q = K.limb(s, b, b + polar(a, .85 + R.normal(0, .12)) * L, r0 * .26 * (1.1 - q), .008, 0, BIR, -UP * L * .10, 5); limbs.append(Q)
    c = 0
    for Q in limbs:
        for j in range(per): u = R.uniform(.35, 1.) * (len(Q) - 1); k = min(len(Q) - 2, int(u)); b = Q[k] + (Q[k + 1] - Q[k]) * (u - k); d = nz(polar(R.uniform(0, 6.28), R.uniform(-1.3, -.2)) + nz(Q[-1] - Q[0]) * .35); z = R.uniform(.9, 1.5); s.thin(c, (.45, 1.36, 1), (.28, 1.6, 1)); c += 1; s.card(cell, b, d, z, None, 7, R.uniform(.3, .9), (.2, .85), (.62, 1.), V(0, h * .62, 0), 0., .85, .5)
    s.whole(); return s
def pine(seed, l, h=20., r0=.20, low=.60, dry=7):
    """A pine: a long bare trunk, red above, a loose crown of needle brushes."""
    s = Plant(seed); R = s.R; P, rad = stem(s, h * .97, r0, PIN, .008, .6, 9, .15, .03, 10, .6, .5, .75); dry and dead(s, P, h * .32, h * low, dry, (.5, 1.3), .1); limbs = []
    for i in range(13): q = low + (.97 - low) * i / 12; b = at(P, h * q); a = i * 2.39996 + R.normal(0, .25); L = h * .15 * (1.25 - .9 * (i / 12) ** 1.4) * R.uniform(.8, 1.2); Q = K.limb(s, b, b + polar(a, .15 + .55 * i / 12 + R.normal(0, .1)) * L, r0 * .30 * (1.2 - i / 13), .018, 0, PIN, -UP * L * .10, 5); limbs.append(Q)
    c = 0; mid = V(0, h * (low + .97) / 2, 0)
    for Q in limbs + [P[-3:]]:
        for j in range(8): u = R.uniform(.45, 1.) * (len(Q) - 1) if j else len(Q) - 1.001; k = min(len(Q) - 2, int(u)); b = Q[k] + (Q[k + 1] - Q[k]) * (u - k); d = nz(nz(Q[-1] - Q[0]) * .8 + polar(R.uniform(0, 6.28), R.uniform(-.1, .8)) * .9 + UP * .3); z = R.uniform(.9, 1.45); s.thin(c, (.62, 1.2, 1), (.5, 1.28, 1)); c += 1; s.card('pineA' if R.random() < .6 else 'pineB', b, d, z, UP + R.normal(0, .5, 3), 7, .3, (.05, .3), (.55, 1.), mid, 0., 1., .55)
    s.whole(); return s
# ================================================================ what the shells leave
def splinters(s, c, d, r, n=9, tall=(.35, 1.3), x=None):
    """Where a trunk was torn off: long pale splinters round a hollow."""
    R = s.R; d = nz(np.asarray(d, float)); x = side_of(d); y = np.cross(d, x); m = 11; a = np.arange(m + 1) * 2 * pi / m; hh = R.uniform(.15, 1, m) ** 1.7 * (tall[1] - tall[0]) * .55 + tall[0] * .35; hh = np.append(hh, hh[0]); ring = lambda k, up: np.array([np.asarray(c) + (np.cos(q) * x + np.sin(q) * y) * r * k + d * up * u for q, u in zip(a, hh)])
    N = [np.cos(q) * x + np.sin(q) * y for q in a]; T = [[(0, j / m * .8) for j in range(m + 1)], [(.6, j / m * .8) for j in range(m + 1)]]; A = [ring(1.0, 0) - d * .06, ring(.86, 1)]; g = (A, [N, N], T, [[(.95, 0, 0, 1)] * (m + 1), [(1, 0, 0, 1)] * (m + 1)]); X = np.arange(m + 1); s.grid(WOO, g, X, g, X, (0, 1), [0, 1], c, True); B = [ring(.86, 1), np.tile(np.asarray(c) - d * .12, (m + 1, 1))]; g = (B, [[-q * .7 + d * .5 for q in N]] * 2, T, [[(.85, 0, 0, 1)] * (m + 1), [(.25, 0, 0, 1)] * (m + 1)]); s.grid(WOO, g, X, g, X, (0, 1), [0, 1], c, True)
    for i in range(n): q = R.uniform(0, 6.28); b = np.asarray(c) + (np.cos(q) * x + np.sin(q) * y) * r * R.uniform(.45, .88) - d * .08; l = R.uniform(*tall); s.thin(i, (.6, 1, 1.3), (.3, 1, 1.4)); s.tube([b, b + d * l * .55 + R.normal(0, .02, 3), b + d * l + R.normal(0, .06, 3) * l], [r * R.uniform(.16, .30), r * .13, .004], WOO, 4, (.95, 0, 0, 1), k=1.1)
    s.whole()
def gash(s, P, rad, y0, y1, a, w=.55, out=.012):
    """Bark torn away by splinters: the pale wood shows."""
    R = s.R; m, n = 7, 5; rows, no, uvs, cs = [], [], [], []
    for i in range(m):
        t = i / (m - 1); y = y0 + (y1 - y0) * t; c = at(P, y); r = np.interp(y, P[:, 1], rad) + out * np.sin(pi * min(max(t, .03), .97)); ww = w * (np.sin(pi * t) ** .6) * R.uniform(.75, 1.2); q = np.linspace(-ww, ww, n) + a; rows.append([c + polar(b) * (r if 0 < j < n - 1 else r - out * 1.6) for j, b in enumerate(q)]); no.append([polar(b) for b in q]); uvs.append([((y - y0) * .7, .3 + .10 * j) for j in range(n)]); cs.append([(1, 0, 0, 1)] * n)
    s.thin(0, (1, 1, 1)); g = (rows, no, uvs, cs); X = np.arange(n); s.grid(WOO, g, X, g, X, np.arange(m) / (m - 1), [0, 2, 4, 6], at(P, (y0 + y1) / 2), False)
def snag(seed, l, h=7., r0=.21, mat=SPR, stubs=7, gashes=2, hang=2, limbs=0):
    """What a shell in the crown leaves: a trunk torn off high up, stubs, yellow wounds."""
    s = Plant(seed); R = s.R; P, rad = stem(s, h, r0, mat, .004, seg=10, top=r0 * .62, n=8, pw=.32, k=.8 if mat == SPR else .55); feet(s, r0, 4, mat); splinters(s, P[-1] - UP * .05, P[-1] - P[-2], rad[-1], 9, (.35, 1.5))
    for i in range(gashes): y = R.uniform(1.2, h * .62); gash(s, P, rad, y, y + R.uniform(.7, 1.7), R.uniform(0, 6.28), R.uniform(.4, .75))
    for i in range(stubs):
        y = h * (.30 + .66 * (i + R.random()) / stubs); a = i * 2.39996; b = at(P, y); d = polar(a, R.uniform(-.2, .5)); L = R.uniform(.18, .75); s.thin(i, (.5, 1, 1)); s.tube([b, b + d * L], [r0 * .20, r0 * .14], mat, 5, (.85, 0, .1, 1)); on = s.k[0][0]
        if i % 2 == 0: s.only(); splinters_(s, b + d * L, d, r0 * .14)
    for i in range(limbs): y = h * R.uniform(.55, .85); a = R.uniform(0, 6.28); b = at(P, y); s.whole(); Q = K.limb(s, b, b + polar(a, .7) * R.uniform(1.6, 2.8), r0 * .42, r0 * .22, 0, mat); splinters(s, Q[-1], Q[-1] - Q[-2], r0 * .22, 5, (.2, .7)); s.limbs = []; layers(s, [Q], 'beechC', 1.2, (.9, 1.4))
    s.whole(); hang and dead(s, P, h * .35, h * .95, hang * 3, (.7, 1.6), -.7); return s
def splinters_(s, c, d, r):
    for i in range(3): b = c + s.R.normal(0, r * .3, 3); s.tube([b - d * .05, b + d * s.R.uniform(.12, .35)], [r * .5, .003], WOO, 3, (.95, 0, 0, 1), k=1.2)
def mast(seed, l, h=15., r0=.21):
    """A spruce stripped of its crown, still standing, with rags of green on it."""
    s = Plant(seed); R = s.R; P, rad = stem(s, h, r0, SPR, .004, seg=9, top=r0 * .35, n=9, pw=.55); feet(s, r0, 4, SPR); splinters(s, P[-1] - UP * .05, P[-1] - P[-2], rad[-1], 7, (.3, 1.1)); dead(s, P, 1.6, h * .5, 9)
    for i in range(3): y = R.uniform(2., h * .7); gash(s, P, rad, y, y + R.uniform(.8, 2.), R.uniform(0, 6.28), R.uniform(.5, .8))
    for i in range(20): y = h * (.42 + .56 * R.random()); a = i * 2.39996; L = R.uniform(.4, 1.9); s.thin(i, (.6, 1.05, 1.2), (.45, 1.1, 1.5)); s.strip('boughB' if R.random() < .5 else 'boughD', at(P, y), polar(a, R.uniform(-1.0, .1)), L, L * .6, 3, NEED, R.uniform(.0, .7), roll=R.normal(0, .5), sway=(0, .3), ao=(.5, 1.), flat=.6)
    s.whole(); return s
def shard(seed, l, h=1.25, r0=.23, mat=SPR):
    """A shattered stump as high as a man's chest."""
    s = Plant(seed); P, rad = stem(s, h, r0, mat, .0, seg=10, top=r0 * .9, n=5, pw=.10); feet(s, r0, 5, mat); splinters(s, P[-1] - UP * .1, UP + s.R.normal(0, .12, 3), rad[-1], 11, (.2, .85)); return s
def fallen(seed, l, L=10., r=.21, green=True, old=False, mat=SPR):
    """A trunk on the ground. Freshly felled ones still have their branches, old ones their coat of moss."""
    s = Plant(seed); R = s.R; n = 9; t = np.linspace(0, 1, n); y = r * (.72 if old else .92); P = np.stack([(t - .5) * L, y + .02 * np.sin(t * 5), np.sin(t * 3 + 1) * .08], 1); rad = r * (1.05 - .35 * t); s.tube(P, rad, mat, 10, (.88, 0, 1. if old else .25, 1), k=.8, cap=True)
    f = [0, .5, 1]; s.feet = [[round(float(q), 2) for u in (a, b) for g in range(8) for q in (V((u - .5) * L, y, np.interp(u, t, P[:, 2])) + V(0, np.sin(g * pi / 4), np.cos(g * pi / 4)) * np.interp(u, t, rad) * .97)] for a, b in zip(f, f[1:])]  # one can lie down behind it
    if not old: splinters(s, P[0] + V(.05, 0, 0), V(-1, .05, 0), rad[0], 8, (.25, .9))
    else: s.tube(P[:2][::-1], [rad[1] * .55, rad[0] * .97], WOO, 9, (.30, 0, .4, 1), k=.7); K.mossline(s, P, r * .95, 22)
    if green:
        for i in range(34): q = .22 + .78 * i / 33; b = V(np.interp(q, t, P[:, 0]), y, np.interp(q, t, P[:, 2])); a = i * 2.39996; d = V(.55, np.sin(a), np.cos(a)); d[1] = abs(d[1]) * .8 if np.sin(a) > -.2 else .05; l_ = R.uniform(.9, 1.7) * (1.15 - .6 * q); s.thin(i, (.6, 1.05, 1.25), (.4, 1.1, 1.5)); s.strip('boughA' if R.random() < .6 else 'boughB', b, nz(d), l_, l_ * .62, 3, NEED, .25, roll=R.normal(0, .4), sway=(0, .15), ao=(.45, .95), flat=.55)
        s.whole()
    else:
        for i in range(6): q = R.uniform(.25, .95); b = V(np.interp(q, t, P[:, 0]), y, 0); a = R.uniform(.2, 2.9); s.thin(i, (.6, 1, 1)); s.tube([b, b + V(R.normal(.1, .1), np.sin(a), np.cos(a)) * R.uniform(.35, .7)], [r * .20, r * .10], mat, 5, (.9, 0, .3, 1))
        s.whole()
    return s
def plate(seed, l, r=1.35):
    """The root of a tree the storm or a shell has thrown over: a wall of earth and roots, with a piece of the trunk."""
    s = Plant(seed); R = s.R; m = 15; a = np.arange(m + 1) * 2 * pi / m; edge = r * (1 + .16 * np.sin(a * 3 + 1) + .10 * np.sin(a * 5)); edge[-1] = edge[0]; c = V(0, r * .72, 0); rings, uvs, cols = [], [], []
    for x, k, sh in ((-.28, .02, .55), (-.30, .45, .6), (-.20, .86, .75), (.02, 1., .85), (.24, .84, .6), (.40, .42, .45), (.44, .02, .4)): rings.append([c + V(x + .08 * np.sin(q * 4 + x * 9) * (k > .1), np.sin(q) * e * k, np.cos(q) * e * k) for q, e in zip(a, edge)]); uvs.append([(k * .9 + x, j / m * 5) for j in range(m + 1)]); cols.append([(sh * .62, 0, .25 * (x > 0), 1)] * (m + 1))
    s.skin(rings, uvs, SPR, np.array(cols), np.arange(7) / 6)
    for i in range(22): q = i * 2.39996; k = R.uniform(.35, 1.); b = c + V(-.2, np.sin(q) * r * k * .8, np.cos(q) * r * k * .8); d = nz(V(-R.uniform(.1, .9), np.sin(q), np.cos(q)) * V(1, 1, 1) + R.normal(0, .3, 3)); L = R.uniform(.35, 1.0); s.thin(i, (.5, 1, 1.2), (.3, 1, 1.2)); s.tube([b, b + d * L * .5 + R.normal(0, .06, 3), b + d * L + V(0, -.12, 0)], [R.uniform(.03, .075), .03, .006], SPR, 5, (.75, 0, 0, 1), k=1.1)
    s.whole(); t = np.linspace(0, 1, 6); P = np.stack([.2 + 4.6 * t, c[1] * (1 - t) ** 1.1 + .20, .05 * np.sin(t * 4)], 1); rad = .24 * (1 - .22 * t); s.tube(P, rad, SPR, 10, (.9, 0, .6, 1), k=.8); splinters(s, P[-1], V(1, -.1, 0), rad[-1], 6, (.2, .7)); K.mossline(s, P[1:], .2, 9); f = lambda v: [round(float(q), 2) for q in v]; s.feet = [f(np.concatenate([c + V(x, np.sin(q) * r * .92, np.cos(q) * r * .92) for x in (-.24, .30) for q in np.arange(8) * pi / 4])), f(np.concatenate([P[i] + V(0, np.sin(q), np.cos(q)) * rad[i] * .95 for i in (0, -1) for q in np.arange(6) * pi / 3]))]; return s
# ================================================================ undergrowth
def bracken(seed, l, n=8, L=1.15, cell='bracken', el=1.05):
    """Bracken, brown and broken by the frost."""
    s = Plant(seed); R = s.R
    for i in range(n): a = i * 2.39996 + R.normal(0, .3); z = L * R.uniform(.75, 1.15); e = el * R.uniform(.55, 1.1); b = polar(R.uniform(0, 6.28)) * .16; s.thin(i, (.75, 1.08, 1.15), (.7, 1.1, 1.2)); s.strip(cell, b, polar(a, e), z, z * .60, 5, HANG, R.uniform(.9, 1.7), roll=R.normal(0, .3), sway=(.05, .6), ao=(.45, 1.), flat=1., curl=R.normal(0, .3))
    return s
def bushy(seed, l, cells, h, n, spread, size=None, flat=.7):
    """A low bush out of upright branches."""
    s = Plant(seed); R = s.R; size = size or h
    for i in range(n): a = i * 2.39996; q = np.sqrt((i + .4) / n); b = polar(a) * spread * q * .7 - UP * .05; d = nz(UP + polar(a) * q * .75 + R.normal(0, .12, 3)); s.thin(i, (.6, 1.12, 1.15), (.5, 1.1, 1.3)); z = size * R.uniform(.78, 1.12) * (1.08 - .25 * q); s.card(cells[i % len(cells)], b, d, z, polar(a + R.normal(0, .5), .4), 7, R.uniform(.1, .45), (.05, .5), (.5, 1.), V(0, -h * .3, 0), flat, 1.05, .45)
    return s
def hedge(seed, l, L=4., h=2.05, w=.98):
    """Four metres of the clipped beech hedges that shelter the farms of the high Eifel from the wind. The copper leaves hang on till spring. Runs along x."""
    s = Plant(seed); R = s.R; prof = [(-.5, -.3), (-.5, .55), (-.44, .9), (-.26, 1.), (.26, 1.), (.44, .9), (.5, .55), (.5, -.3)]; m = len(prof); xs = (-.5, -.496, -.3, -.1, .1, .3, .496, .5); rings, uvs, cols = [], [], []
    for x in xs: k = .76 * (.05 if abs(x) == .5 else 1); rings.append([V(x * L * .985, (h * .5 + (y * h - h * .5) * k) * .97, z * w * k) for z, y in prof + prof[:1]]); uvs.append([(x * L * .8, j * .7) for j in range(m + 1)]); cols.append([(.30 + .18 * max(0, y), 0, 0, 1) for z, y in prof + prof[:1]])
    s.skin(rings, uvs, SPR, np.array(cols), np.arange(len(xs)) / (len(xs) - 1))
    cells = ('copperA', 'copperA', 'copperA', 'copperA', 'copperA', 'goldA', 'copperA'); i = 0
    def leaf(p, out, up, z): nonlocal i; s.thin(i, (.62, 1.22, 1.1), (.25, 1.7, 1.3)); d = nz(up + out * R.uniform(.0, .42) + R.normal(0, .12, 3)); s.card(cells[i % len(cells)], p - d * z * .46 + nz(out) * (.46 * z * max(0, float(np.dot(d, nz(out)))) - .02), d, z, nz(out + R.normal(0, .25, 3)), 6, R.uniform(.0, .3), (.02, .28), (.34, .80), V(0, h * .4, 0), .9, 1.25, .35); i += 1
    for side in (-1, 1):
        for a in range(5):
            for b in range(12): y = h * (.10 + .20 * a + R.normal(0, .03)); leaf(V((-.5 + (b + .5 + .5 * (a % 2) - .25) / 12) * L + R.normal(0, .07), y, side * w * .5 * (.88 if y < h * .7 else .78)), V(0, .1, side), nz(UP + V(R.normal(0, .35), 0, 0)), R.uniform(.54, .74) * (.9 if a == 4 else 1))
    for b in range(13): leaf(V((-.5 + (b + .5) / 13) * L, h * .97, R.uniform(-.28, .28) * w), V(R.normal(0, .5), .5, R.choice((-1, 1))), nz(UP + V(R.normal(0, .4), 0, R.normal(0, .5))), R.uniform(.42, .60))
    for e in (-1, 1):
        for a in range(8): leaf(V(e * L * .47, h * (.14 + .25 * (a // 2)), (.24 if a % 2 else -.24) * w), V(e, .1, 0), UP, R.uniform(.60, .76))
    s.whole(); s.feet = [[round(float(q), 2) for x in (-1, 1) for y in (-.1, h * .95) for z in (-1, 1) for q in (x * L * .49, y, z * w * .40)]]; return s
def tuft(seed, l, cell, h, n=3, w=1.):
    s = Plant(seed); R = s.R; a0 = R.uniform(0, 3)
    for i in range(n): s.thin(i, (.67, 1.05, 1.1), (.67, 1, 1.1)); s.card(cell, polar(i * 2.1) * .05 - UP * .04, nz(UP + polar(a0 + i * 2.1) * .12), h * R.uniform(.9, 1.1), polar(a0 + i * pi / n), 6, .15, (.05, .75), (.5, 1.), None, 1., w)
    return s
def stump(seed, l, r=.21, h=.42):
    """An old sawn stump under a cap of moss."""
    s = Plant(seed); P, rad = stem(s, h, r, SPR, 0, 1.2, 9, 1., r * .95, 4, .8, 0, .1); s.tube([P[-1] - UP * .02, P[-1] + UP * .015], [rad[-1], .01], WOO, 9, (.55, 0, .8, 1), k=.8); feet(s, r, 5, SPR, .8, 1.); a = np.arange(9) * pi / 4; K.mossline(s, [polar(q) * r * .9 + UP * (h - .04) for q in a], .10, 12); return s
def litter(seed, l, cell, n, L, h=.07):
    """Broken branches that lie about."""
    s = Plant(seed); R = s.R
    for i in range(n): z = R.uniform(*L); a = R.uniform(0, 6.28); s.thin(i, (.7, 1, 1.1)); s.strip(cell, polar(R.uniform(0, 6.28)) * R.uniform(0, .6) + UP * (h * (i + 1) / n + .03), polar(a, .10), z, z * .58, 3, ((-1, -.12), (0, .05), (1, -.12)), .14, roll=R.normal(0, .12), sway=(0, .03), ao=(.55, .95), flat=1.)
    return s
SMALL_N = dict(gap=(.34, .24), per=5, dry=0, roots=0, under=False)
K.KINDS = {  # name: (builder, height, trunk radius, far, gone, how much it bends)
    'spruceA': (lambda l: spruce(201, l), 23, .21, 30, 0, .55), 'spruceB': (lambda l: spruce(202, l, 26., .25, .40, 2.7, (.92, .50), 5, 15), 26, .25, 32, 0, .5), 'spruceC': (lambda l: spruce(203, l, 18., .16, .26, 1.9, (.66, .42), 5, 11, 3), 18, .16, 27, 0, .6), 'spruceD': (lambda l: spruce(204, l, 19., .20, .06, 3.1, (.80, .44), 6, 0, 4), 19, .20, 28, 0, .5),
    'young': (lambda l: spruce(205, l, 3.1, .042, .05, 1.10, lead=.75, cells=('boughA',), **SMALL_N), 3.1, .04, 15, 0, .25), 'youngB': (lambda l: spruce(206, l, 5.2, .065, .04, 1.45, lead=.9, cells=('boughA', 'boughA', 'boughB'), **{**SMALL_N, 'gap': (.42, .28)}), 5.2, .06, 18, 0, .35), 'tiny': (lambda l: spruce(207, l, 1.15, .018, .04, .52, lead=.38, cells=('boughA',), **{**SMALL_N, 'gap': (.17, .13), 'per': 4}), 1.15, 0, 10, 55, .1),
    'beechA': (lambda l: beech(211, l), 21, .27, 30, 0, .3), 'beechB': (lambda l: beech(212, l, 18., .22, low=.40, wide=.27, forks=4, side_=4, cards=('copperA', 'goldA', 'copperA'), flats=('beechC', 'beechG')), 18, .22, 28, 0, .35), 'beechC': (lambda l: beech(213, l, 24., .34, low=.50, wide=.27, forks=6, side_=2, thin_=.62, cards=('copperA', 'bare', 'goldA', 'bare'), flats=('beechC', 'beechC', 'beechG')), 24, .34, 32, 0, .3), 'beechY': (lambda l: sapling(214, l), 3.6, .04, 14, 0, .4),
    'birch': (lambda l: birch(215, l), 15, .12, 24, 0, .6), 'pine': (lambda l: pine(216, l), 20, .20, 28, 0, .4), 'birchG': (lambda l: birch(218, l, 14., .115, 'birchS'), 14, .115, 24, 0, .6),
    'snagA': (lambda l: snag(221, l), 7.6, .21, 22, 0, 0), 'snagB': (lambda l: snag(222, l, 4.6, .30, BEE, 4, 2, 0, 1), 5.6, .30, 20, 0, 0), 'snagC': (lambda l: snag(223, l, 10.5, .23, SPR, 11, 3, 3), 11, .23, 24, 0, 0), 'mast': (lambda l: mast(224, l), 15.5, .21, 26, 0, .1), 'shard': (lambda l: shard(225, l), 1.7, .22, 16, 130, 0),
    'log': (lambda l: fallen(231, l, 7.5, .24, False, True), 1., 0, 17, 110, 0), 'logB': (lambda l: fallen(232, l, 11., .20), 1.5, 0, 20, 130, 0), 'logC': (lambda l: fallen(233, l, 6.5, .22, False), 1., 0, 17, 110, 0), 'plate': (lambda l: plate(234, l), 2.4, 0, 18, 140, 0),
    'bracken': (lambda l: bracken(241, l), .95, 0, 11, 55, .05), 'brackenB': (lambda l: bracken(242, l, 6, .85, el=.8), .6, 0, 9, 45, .05), 'fern': (lambda l: K.fern(243, l, 13, .72, 1.0), .62, 0, 9, 42, .05), 'berry': (lambda l: bushy(244, l, ('berry',), .42, 9, .42), .45, 0, 9, 38, .03), 'bramble': (lambda l: bushy(245, l, ('bramble',), .85, 8, .5), .9, 0, 11, 52, .05), 'beechS': (lambda l: bushy(246, l, ('copperA', 'goldA'), 1.1, 8, .32), 1.2, 0, 11, 55, .15), 'straw': (lambda l: tuft(247, l, 'straw', .72), .7, 0, 9, 48, .1), 'strawB': (lambda l: tuft(248, l, 'straw', .95, 5, 1.1), .95, 0, 10, 55, .1), 'green': (lambda l: tuft(249, l, 'green', .55), .55, 0, 9, 42, .1), 'juniper': (lambda l: bushy(250, l, ('juniper',), 1.9, 9, .45), 2., 0, 13, 65, .1), 'flowers': (lambda l: tuft(251, l, 'flowerA', .62), .62, 0, 9, 42, .15), 'fireweed': (lambda l: tuft(252, l, 'flowerB', 1.15, 4, .55), 1.1, 0, 10, 50, .2),
    'hedge': (lambda l: hedge(257, l), 2.1, 0, 15, 190, .02), 'hedgeB': (lambda l: hedge(258, l, 4., 1.92, 1.05), 2., 0, 15, 190, .02),
    'stump': (lambda l: stump(253, l), .5, .2, 12, 70, 0), 'twigs': (lambda l: litter(254, l, 'boughD', 5, (.8, 1.5)), .15, 0, 9, 40, 0), 'boughs': (lambda l: litter(255, l, 'boughA', 5, (.45, .95), .10), .25, 0, 10, 45, 0),
}
K.SPLIT = {'spruceA': 7.0, 'spruceB': 9.0, 'spruceC': 5.4, 'beechA': 8.4, 'beechB': 6.4, 'beechC': 10.5, 'birch': 5.4, 'birchG': 5., 'pine': 11.}; K.DIRECT = set(); K.NEAR = {}; K.LATE = {'straw': 26, 'strawB': 26, 'green': 24}
if __name__ == '__main__': K.write()
