"""Builds the plants of central Burma out of the leaves painted by monsoon.py and writes public/assets/models/monsoon.ffm.
python tools/gen/monsoon_trees.py"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monsoon, summer_trees as M, forest_trees as T, jungle_trees as K
from forest_trees import Plant, V, UP, polar, nz, stem, feet, at, bushy, tuft, litter, smooth, HANG, FLAT, pi
K.CELLS = monsoon.CELLS; K._hull.clear(); K.OUT = os.path.join(os.path.dirname(K.OUT), 'monsoon.ffm')
K.TMP = os.path.join(os.path.dirname(K.TMP), 'monsoon'); os.makedirs(K.TMP, exist_ok=True)
for k in monsoon.CELLS:
    a, b = monsoon.name(k), os.path.join(K.TMP, k + '.npz')
    if os.path.exists(a) and (not os.path.exists(b) or os.path.getmtime(a) > os.path.getmtime(b)): open(b, 'wb').write(open(a, 'rb').read())
BARK, PALM, ROOT, CANE, PALE = 'j_bark', 'j_palm', 'j_root', 'j_bamboo', 'f_beech'
CUPF = ((-1, .16), (0, 0), (1, .16))
def trunk(s, h, r0, mat, lean=.03, wob=.008, seg=10, n=8, flare=1.0, taper=.42, moss=.15, col=.95):
    R = s.R; ln = polar(R.uniform(0, 6.28)) * h * lean; t = np.linspace(0, 1, n); P = np.stack([ln[0] * t ** 1.4, -.35 + (h + .35) * t, ln[2] * t ** 1.4], 1); P += np.outer(np.sin(t * pi * 2.1) * h * wob, polar(R.uniform(0, 6.28))); rad = r0 * (1 - taper * t) + r0 * flare * np.exp(-np.maximum(P[:, 1], 0) / .34); s.tube(P, rad, mat, seg, (col, 0, moss, 1), k=.8); return P, rad
def teak(seed, l, h=19., r0=.27, low=.46, cells=('teak', 'teak', 'teakD', 'teak'), per=7, size=2.1, forks=5):
    """Teak: a straight pale trunk, fluted at its foot, a high open crown of enormous leaves; by January many of them are brown or gone."""
    s = Plant(seed); R = s.R; H = h * low; P, rad = trunk(s, h * .80, r0, PALE, .025, .006, 11, 9, .9, .72); feet(s, r0 * 1.2, 5, PALE, .65, 0.); tips = []; yy = lambda y: np.array([np.interp(y, P[:, 1], P[:, c]) for c in range(3)]); c = yy(h * .74)
    for i in range(forks * 2 + 1):
        q = i / (forks * 2); y = H + (h * .78 - H) * q; a = i * 2.39996 + R.normal(0, .25); L = h * (.27 - .12 * q) * R.uniform(.85, 1.12); b = yy(y); e = b + polar(a, .42 + .5 * q + R.normal(0, .08)) * L; Q = K.limb(s, b, e, r0 * (.36 - .16 * q), r0 * .09, l, PALE, UP * L * .08); tips.append(e)
        if i % 2 == 0: f = Q[2] + polar(a + (1 if R.random() < .5 else -1) * .9, .5) * L * .55; K.limb(s, Q[2], f, r0 * .14, r0 * .05, l, PALE, n=4); tips.append(f)
    tips.append(yy(h * .80) + UP * h * .10); K.limb(s, yy(h * .79), tips[-1], r0 * .22, r0 * .06, l, PALE); K.crown(s, l, tips, cells, size, size * .42, per, c - UP * h * .10, up=.35); return s
def silkcotton(seed, l, h=22., r0=.44):
    """The red silk-cotton tree: grey, straight as a mast, fins at the foot, branches in wheels one above the other, and in January nothing on it but fat red flowers."""
    s = Plant(seed); R = s.R; K.buttress(s, 5, r0, 0, 1.75, l, 2.9, PALE); t = np.linspace(0, 1, 8); P = np.stack([np.sin(t * 3) * .12, 2.3 + (h * .93 - 2.3) * t, np.cos(t * 2.6) * .10], 1); rad = r0 * (.92 - .78 * t); s.tube(P, rad, PALE, 12, (.95, 0, .1, 1), k=.8); yy = lambda y: np.array([np.interp(y, P[:, 1], P[:, c]) for c in range(3)]); T_ = []; c = UP * h * .55
    for w in range(5):
        y = h * (.36 + .135 * w); L = h * (.30 - .045 * w); a0 = R.uniform(0, 6.28)
        for i in range(5 if w < 4 else 4):
            a = a0 + i * 2 * pi / (5 if w < 4 else 4) + R.normal(0, .12); b = yy(y); e = b + polar(a, .10 + .09 * w + R.normal(0, .05)) * L * R.uniform(.85, 1.1); Q = K.limb(s, b, e, r0 * (.34 - .05 * w), .035, l, PALE, -UP * L * .05, 6); T_.append(e)
            for j in (2, 3, 4): f = Q[j] + polar(a + (1 if j % 2 else -1) * R.uniform(.5, .9), R.uniform(.25, .7)) * L * R.uniform(.20, .32); s.thin(j, (.7, 1, 1.1)); K.limb(s, Q[j], f, .05, .02, l, PALE, n=3); T_.append(f); s.whole()
    for k, e in enumerate(T_):
        for j in range(3): a = R.uniform(0, 6.28); z = R.uniform(1.3, 1.9); s.thin(k * 3 + j, (.6, 1.2, 1.1), (.4, 1.35, 1.2)); d = nz(polar(a, .3) * .7 + UP * .55 + nz(e - c) * .5); s.card('silk' if (k + j) % 2 else 'silkB', e - d * z * .30, d, z, UP * .5 + R.normal(0, .5, 3), 7, R.uniform(.1, .5), (.05, .35), (.74, 1.), c, 0., 1.05, .5)
    s.card('silk', UP * h * .90, UP, 1.8, polar(1.), 7, 0, (.1, .3), (.9, 1.), c, 0., 1, .5); s.whole(); return s
def banyan(seed, l, h=16., wide=.62, legs=9, r0=.95):
    """Banyan: one tree that is a wood by itself. A trunk grown together from many stems, heavy level boughs, and roots that have come down from them and become pillars."""
    s = Plant(seed); R = s.R; H = h * .30; n = 10; tw = .7
    for i in range(n):
        a = i * 2 * pi / n; m = 7; t = np.linspace(0, 1, m); r = r0 * (.72 - .10 * t) + r0 * 1.15 * np.exp(-t * 6) * R.uniform(.5, 1.1); P = np.stack([np.cos(a + tw * t) * r, -.35 + (H + .35) * t, np.sin(a + tw * t) * r], 1); P += R.normal(0, .03, P.shape); P[0, 1] -= .4; rr = r0 * (np.linspace(.36, .30, m) * R.uniform(.8, 1.2) + .07 * np.exp(-t * 7)); s.feet += [[round(float(v), 2) for q in (k, k + 1) for g in range(6) for v in P[q] + polar(g * pi / 3) * rr[q]] for k in (0, 1, 2)]; s.tube(P, rr, ROOT, 7, (.85, 0, .30, 1), k=.75)
    s.tube([(0, -.2, 0), (0, H * .5, 0), (0, H + .3, 0)], [r0 * .85, r0 * .74, r0 * .68], ROOT, 9, (.35, 0, .3, 1), k=.6); top = UP * H; tips, inner = [], []; c = top + UP * h * .20
    for i in range(9):
        a = i * 2.39996; L = h * wide * R.uniform(.85, 1.08) * (1 if i < 6 else .55); e = top + polar(a, (.22 if i < 6 else .85) + R.normal(0, .06)) * L; Q = K.limb(s, top - UP * .3, e, r0 * .40, .09, l, ROOT, UP * L * .10, 6); tips.append(e); inner.append(Q[3]); i < 6 and inner.append(Q[4])
        for j in range(3): b = Q[2 + j]; f = b + polar(a + (j - 1) * 1.0, .62 + R.normal(0, .15)) * h * R.uniform(.20, .28); K.limb(s, b, f, .13, .04, l, ROOT, n=4); tips.append(f)
    K.crown(s, l, tips, ('banyan', 'banyan', 'leafy'), 2.3, 1.15, 8, c - UP * 2.2, up=.32)
    for i in range(legs):  # roots that have reached the ground and grown thick
        p = inner[i % len(inner)] * V(1, 1, 1) + R.normal(0, .25, 3) * V(1, 0, 1); r = R.uniform(.09, .20) if i < 6 else R.uniform(.03, .06); q = V(p[0] * 1.03, -.5, p[2] * 1.03); Q = K.curve(p, q, R.normal(0, .10, 3), 5); s.tube(Q, [r * .85, r * .8, r * .85, r, r * 1.5], ROOT, 6 if r > .08 else 5, (.8, 0, .25, 1), k=1.)
        if r > .08: s.feet.append([round(float(v), 2) for y in (3, 4) for g in range(6) for v in V(Q[y][0], [2.6, -.4][y - 3], Q[y][2]) + polar(g * pi / 3) * r])
    K.curtain(s, inner + tips, 14, l); s.whole(); return s
def toddy(seed, l, h=14., lean=.5, nf=30, L=2.3, r=.21, skirt=8):
    """Toddy palm: a black ringed pillar with a round head of stiff fans, each as wide as a cartwheel; the dead ones hang below."""
    s = Plant(seed); R = s.R; n = 9; t = np.linspace(0, 1, n); ln = polar(R.uniform(0, 6.28)) * lean; P = np.stack([ln[0] * t ** 1.6, -.3 + (h + .3) * t, ln[2] * t ** 1.6], 1); P += np.outer(np.sin(t * pi * 1.4) * .006 * h, polar(R.uniform(0, 6))); rad = r * (1.02 - .22 * t) + r * .20 * np.exp(-((t - .55) / .12) ** 2) + r * .8 * np.exp(-np.maximum(P[:, 1], 0) / .32); s.tube(P, rad, PALM, 10, (.80, 0, .15, 1), k=.85); top = P[-1]; ax = nz(P[-1] - P[-2]); s.tube([top - ax * .4, top + ax * .1, top + ax * .6], [r * .8, r * 1.25, r * .4], PALM, 8, (.55, 0, 0, 1), k=1.1)
    for i in range(nf):
        q = i / (nf - 1); az = i * 2.39996 + R.normal(0, .10); el = 1.36 - 2.05 * q ** .88 + R.normal(0, .06); f = L * R.uniform(.92, 1.08) * (.82 + .22 * np.sin(pi * min(1, .25 + q))); d = nz(polar(az, el) + ax * .08); s.thin(i, (.80, 1.02, 1.10), (.45, 1.1, 1.3)); s.strip('fan', top + ax * (.45 - .5 * q) + polar(az) * r * .6, d, f, f * R.uniform(.92, 1.05), 4, CUPF, .22 + .30 * q, roll=R.normal(0, .55), sway=(.01, .30), ao=(.50 - .12 * q, 1.02 - .22 * q), dry=max(0, q - .86) * 2.6, curl=R.normal(0, .18))
    for i in range(skirt): az = i * 2.39996 + R.normal(0, .3); s.thin(i, (.6, 1, 1.3), (.35, 1, 1.7)); s.strip('fanD', top - ax * R.uniform(.10, .75) + polar(az) * r * .9, polar(az, R.uniform(-1.30, -.90)), L * R.uniform(.70, .92), L * .72, 3, CUPF, .25, roll=R.normal(0, .5), sway=(.02, .22), ao=(.42, .72), curl=R.normal(0, .4))
    s.whole(); return s
def toddyY(seed, l, n=15, L=1.9):
    """A young toddy palm without a trunk: fans that come straight out of the ground."""
    s = Plant(seed); R = s.R; s.tube([-UP * .2, UP * .3, UP * .7], [.24, .22, .10], PALM, 8, (.6, 0, 0, 1))
    for i in range(n): q = i / (n - 1); az = i * 2.39996 + R.normal(0, .12); s.thin(i, (.7, 1, 1.2), (.45, 1.05, 1.4)); f = L * R.uniform(.85, 1.1) * (1.1 - .25 * q); s.strip('fan' if q < .85 else 'fanD', UP * (.55 - .35 * q) + polar(az) * .12, polar(az, 1.35 - 1.05 * q), f, f * .96, 4, CUPF, .30 + .4 * q, roll=R.normal(0, .4), sway=(.02, .35), ao=(.42, 1.), curl=R.normal(0, .2))
    return s
def raintree(seed, l, h=13.5, r0=.42, wide=.62):
    """Rain tree: a short thick trunk, boughs that spread like the ribs of an umbrella, a flat feathery roof wider than the tree is high."""
    s = Plant(seed); R = s.R; H = h * .30; P, rad = trunk(s, H, r0, BARK, .04, .01, 12, 6, .8, .22); feet(s, r0 * 1.2, 6, BARK, .9, .1); top = P[-1]; tips = []; c = top + UP * h * .10
    for i in range(7):
        a = i * 2 * pi / 7 + R.normal(0, .15); L = h * wide * R.uniform(.88, 1.1); e = top + polar(a, .46 + R.normal(0, .06)) * L; Q = K.limb(s, top - UP * .2, e, r0 * .50, .06, l, BARK, UP * L * .10, 6); tips.append(e)
        for j in range(3): b = Q[2 + j]; f = b + polar(a + (j - 1) * .85 + R.normal(0, .1), .72 - .12 * j) * L * R.uniform(.34, .46); K.limb(s, b, f, .10, .03, l, BARK, n=4); tips.append(f)
    tips.append(top + UP * h * .46); K.limb(s, top, tips[-1], r0 * .4, .06, l, BARK); K.crown(s, l, tips, ('rain',), 2.5, 1.2, 8, c - UP * h * .22, up=.5); return s
def mango(seed, l, h=9.5, r0=.30, cells=('banyan', 'leafy', 'banyan')):
    """Mango: a dark round dome, thick to below the height of a horseman."""
    s = Plant(seed); R = s.R; H = h * .24; P, rad = trunk(s, H, r0, BARK, .04, .01, 11, 5, .8, .15); feet(s, r0 * 1.2, 5, BARK, .7, .1); top = P[-1]; ends = []; c = top + UP * h * .30
    for i in range(8):
        a = i * 2.39996 + R.normal(0, .15); e = top + polar(a, .32 + .62 * (i / 7)) * h * R.uniform(.36, .44); Q = K.limb(s, top - UP * .1, e, r0 * .5, .05, l, BARK, UP * .2, 5); ends += [Q[-1], Q[3]]
    ends += [top + UP * h * .60, top + UP * h * .50 + polar(.8) * 1.6, top + UP * h * .50 + polar(3.9) * 1.6]; K.limb(s, top, ends[-3], r0 * .5, .05, l, BARK)
    for e in ends: K.bunch(s, e, h * .17, 9, cells, c, h * .22, 0, sway=.3)
    s.whole(); return s
def frangipani(seed, l, h=4.6, r0=.17):
    """Frangipani beside a shrine: fat grey forked limbs, wheels of leaves with white flowers at their ends."""
    s = Plant(seed); R = s.R; P, rad = trunk(s, h * .26, r0, PALE, .05, .01, 9, 4, .5, .1); E = []
    def grow(b, d, L, r, k):
        e = b + d * L; s.tube(K.curve(b, e, UP * L * .06, 3), [r, r * .9, r * .82], PALE, 7 if r > .06 else 5, (.9, 0, .1, 1), k=1.)
        if k == 0: E.append((e, d)); return
        a0 = R.uniform(0, 6.28); x = K.side_of(d + V(.01, 0, .02)); y = np.cross(d, x)
        for j in range(3 if k > 1 else 2): a = a0 + j * 2 * pi / (3 if k > 1 else 2); grow(e, nz(d * .72 + (x * np.cos(a) + y * np.sin(a)) * .72 + UP * .20), L * .80, r * .74, k - 1)
    for i in range(3): grow(P[-1] - UP * .05, nz(polar(i * 2.1 + R.normal(0, .2)) * .72 + UP * .8), h * .20, r0 * .72, 2)
    c = UP * h * .45
    for i, (e, d) in enumerate(E):
        for j in range(2): s.thin(i * 2 + j, (.75, 1.12, 1.1), (.5, 1.25, 1.2)); z = R.uniform(.95, 1.2); dd = nz(d + R.normal(0, .25, 3) + UP * .15); s.card('frangi', e - dd * z * .32, dd, z, R.normal(0, 1, 3) + UP * .3, 7, .25, (.05, .3), (.7, 1.), c, .2, 1., .5)
    s.whole(); return s
def shrub(seed, l, cells, h, n, spread, size, legs=3, mat=BARK):
    """A tall bush on a few stems."""
    s = Plant(seed); R = s.R; ends = []
    for i in range(legs): a = i * 2.1 + R.normal(0, .3); e = polar(a) * spread * R.uniform(.35, .6) + UP * h * R.uniform(.48, .62); K.limb(s, polar(a) * .08 - UP * .15, e, .045, .015, 0, mat, UP * .1, 4); ends.append(e)
    for i in range(n): a = i * 2.39996; q = np.sqrt((i + .4) / n); y = h * R.uniform(.10, .62) * (1.05 - .45 * q); b = polar(a) * spread * q * .72 + UP * y; d = nz(UP * .9 + polar(a) * q * 1.05 + R.normal(0, .14, 3)); z = size * R.uniform(.8, 1.12); s.thin(i, (.6, 1.18, 1.18), (.42, 1.3, 1.4)); s.card(cells[i % len(cells)], b, d, z, polar(a + R.normal(0, .5), .35), 7, R.uniform(.1, .4), (.06, .5), (.45, 1.), V(0, h * .30, 0), 0., 1.05, .6)
    s.whole(); return s
def lotus(seed, l, n=4, flower=True):
    """Lotus leaves that lie on the water, and a flower or two that stand above it."""
    s = Plant(seed); R = s.R
    for i in range(n): a = i * 2.39996; q = np.sqrt((i + .2) / n); o = polar(a) * q * 1.15; g = R.uniform(0, 6.28); z = R.uniform(1.0, 1.35); s.thin(i, (.75, 1.05, 1.1), (.75, 1.05, 1.1)); s.strip('lotusL', o - polar(g) * z * .5 + UP * (.05 + .015 * i), polar(g), z, z, 2, ((-1, .015), (0, 0), (1, .015)), 0, sway=(0, .02), ao=(.9, 1.), flat=1.)
    s.whole()
    if flower:
        for i in range(2): a = i * 2.6 + .5; s.thin(i, (1, 1, 1), (.5, 1, 1.2)); s.card('lotusF', polar(a) * .55 - UP * .14, nz(UP + polar(a) * .10), R.uniform(.72, .92), polar(a + 1.3), 6, .1, (.02, .12), (.75, 1.), None, 1., 1.)
    s.whole(); return s
def cabbages(seed, l):
    s = Plant(seed); R = s.R
    for i in range(3): z = R.uniform(.40, .52); o = polar(i * 2.1 + .4) * .34; g = R.uniform(0, 6.28); s.strip('cabbage', o - polar(g) * z * .5 + UP * .16, polar(g), z, z, 2, ((-1, .20), (0, 0), (1, .20)), 0, sway=(0, .02), ao=(.8, 1.), flat=.9)
    return s
def wallroots(seed, l, h=5.4, w=3.2, n=11):
    """Roots of a strangler fig that flow down over a wall of brick; lies in the plane z = 0, looks along +z, height 0 = the ground. At the top a young tree has taken hold."""
    s = Plant(seed); R = s.R; T0 = V(R.normal(0, .2), h, -.05); ends = []
    for i in range(n):
        o = (i - (n - 1) / 2) / (n / 2); m = 8; t = np.linspace(0, 1, m); x = T0[0] + o * w * .5 * smooth(t * 1.5) + np.cumsum(R.normal(0, .07, m)) + np.sin(t * R.uniform(5, 9) + i) * .10; y = h * (1 - t * R.uniform(.80, 1.06)); r = (.115 if i % 3 == 1 else .055) * R.uniform(.8, 1.25); s.thin(i, (.8, 1, 1.1)); P = np.stack([x, y, .02 + r * .55 + .05 * np.sin(t * 7 + i)], 1); P[0] = T0 + V(0, .15, .05); s.tube(P, r * (1.25 - .60 * t) + .008, ROOT, 6, (.85, 0, .35, 1), k=1.)
        if i % 3 == 0: b = P[3]; Q = K.curve(b, b + V(R.choice((-1, 1)) * R.uniform(.5, .9), -R.uniform(.9, 1.6), .02), V(.05, 0, .03), 4); s.only(); s.tube(Q, [.035, .03, .024, .012], ROOT, 4, (.8, 0, .3, 1), k=1.2); s.whole()
    for i in range(4): a = -.9 + i * .6; e = T0 + V(np.sin(a) * 1.1, 1.0 + .5 * np.cos(a), .55 + .2 * (i % 2)); K.limb(s, T0, e, .09, .03, l, ROOT, n=4); ends.append(e)
    for e in ends: K.bunch(s, e, .75, 6, ('banyan', 'leafy'), T0 + UP * .3, 1.25, 0, sway=.3)
    for i in range(3): s.only(); s.strip('roots', T0 + V(R.uniform(-.8, .8), -.4, .16), V(R.normal(0, .1), -1, .02), R.uniform(1.6, 2.6), .5, 3, ((-1, 0), (0, .04), (1, 0)), .05, .02, .85, sway=(.02, .5), ao=(.7, .95))
    s.whole(); return s
def topfig(seed, l, h=5.2):
    """A young fig that grows on a ruin: its roots grip the stones."""
    s = Plant(seed); R = s.R; ends = []
    for i in range(7): a = i * .8976 + R.normal(0, .2); L = R.uniform(.9, 1.7); s.thin(i, (.7, 1.1, 1.1)); s.tube([UP * .8, UP * .30 + polar(a) * .25, polar(a) * L * .6 - UP * .02, polar(a) * L - UP * .75], [.12, .085, .06, .03], ROOT, 5, (.8, 0, .3, 1), k=1.)
    s.whole(); s.tube([UP * .2, UP * .9, UP * h * .42], [.20, .15, .11], ROOT, 8, (.85, 0, .25, 1)); t = UP * h * .40; c = t + UP * h * .16
    for i in range(5): a = i * 1.2566 + R.uniform(0, .4); e = t + polar(a, .55 + R.normal(0, .1)) * h * R.uniform(.28, .38); Q = K.limb(s, t, e, .07, .02, l, ROOT, n=4); ends += [Q[-1]]
    ends.append(t + UP * h * .42)
    for e in ends: K.bunch(s, e, h * .18, 8, ('banyan', 'leafy'), c, h * .26, 0, sway=.35)
    s.whole(); return s
K.KINDS = {  # name: (builder, height, trunk radius, far, gone, how much it bends)
    'teakA': (lambda l: teak(801, l), 19.5, .30, 29, 0, .3), 'teakB': (lambda l: teak(802, l, 15.5, .21, .42, ('teak', 'teakD', 'teak'), 7, 1.9, 4), 16, .24, 26, 0, .35), 'teakC': (lambda l: teak(803, l, 17.5, .25, .44, ('teakD', 'teakD', 'teak'), 4, 1.8, 4), 18, .27, 27, 0, .3), 'silkA': (lambda l: silkcotton(804, l), 22, .52, 32, 0, .12), 'banyan': (lambda l: banyan(805, l), 16.5, .95, 34, 0, .06),
    'toddyA': (lambda l: toddy(811, l), 16, .23, 30, 0, .30), 'toddyB': (lambda l: toddy(812, l, 9.6, .9, 28, 2.25, .22, 9), 11.6, .24, 28, 0, .2), 'toddyC': (lambda l: toddy(813, l, 17.0, 1.1, 27, 2.2, .20, 7), 19, .22, 32, 0, .42), 'toddyY': (lambda l: toddyY(814, l), 2.4, 0, 15, 0, .08), 'raintree': (lambda l: raintree(815, l), 14, .46, 32, 0, .1), 'mango': (lambda l: mango(816, l), 9.6, .34, 26, 0, .1), 'frangi': (lambda l: frangipani(817, l), 4.7, .18, 18, 0, .06),
    'cane': (lambda l: K.bamboo(821, l, 13.), 13, .62, 25, 0, .7), 'caneS': (lambda l: K.bamboo(822, l, 6.5), 6.6, .40, 19, 0, .4), 'banana': (lambda l: K.banana(823, l), 4.2, .12, 16, 0, .4), 'teakY': (lambda l: K.sapling(824, l, 4.4, ('teak', 'teakD', 'teak')), 4.9, .05, 15, 0, .4), 'leafyY': (lambda l: K.sapling(825, l, 3.2, ('banyan', 'leafy')), 3.7, .04, 13, 0, .4),
    'boug': (lambda l: shrub(826, l, ('bougA', 'leafy', 'bougA'), 1.9, 20, 1.15, 1.15), 2.1, 0, 15, 0, .12), 'bushL': (lambda l: K.bush(827, l, ('leafy', 'banyan'), 1.6, 14, .48), 1.7, 0, 13, 0, .1), 'bushT': (lambda l: K.bush(828, l, ('teak', 'teakD'), 1.25, 9, .45), 1.4, 0, 12, 70, .1), 'kaingA': (lambda l: tuft(831, l, 'kaing', 3.1, 6, 1.05), 3.0, 0, 15, 0, .3), 'kaingB': (lambda l: tuft(832, l, 'kaingB', 2.2, 5, 1.1), 2.1, 0, 13, 0, .25),
    'dryG': (lambda l: tuft(833, l, 'dryG', .75, 4, 1.1), .7, 0, 9, 46, .12), 'greenG': (lambda l: tuft(834, l, 'green', .58, 3, 1.1), .55, 0, 9, 42, .1), 'riceA': (lambda l: tuft(835, l, 'rice', 1.0, 4, 1.15), .95, 0, 10, 62, .12), 'riceB': (lambda l: tuft(836, l, 'riceY', .52, 3, 1.15), .5, 0, 9, 46, .1), 'fern': (lambda l: K.fern(837, l), .85, 0, 9, 42, .1), 'litterT': (lambda l: litter(838, l, 'litterT', 3, (1.0, 1.6), .02), .12, 0, 9, 36, 0),
    'lotus': (lambda l: lotus(841, l), .85, 0, 12, 70, .02), 'lotusS': (lambda l: lotus(842, l, 5, False), .15, 0, 11, 60, 0), 'hyac': (lambda l: tuft(843, l, 'hyac', .55, 4, 1.15), .5, 0, 10, 55, .04), 'tomato': (lambda l: tuft(844, l, 'tomato', .95, 4, .95), .9, 0, 11, 60, .06), 'marigold': (lambda l: tuft(845, l, 'marigold', .62, 4, 1.05), .6, 0, 10, 55, .06), 'cabbage': (lambda l: cabbages(846, l), .3, 0, 9, 48, 0),
    'wallroots': (lambda l: wallroots(851, l), 7.2, 0, 22, 0, 0), 'wallrootB': (lambda l: wallroots(852, l, 3.6, 2.4, 8), 5.2, 0, 20, 85, 0), 'topfig': (lambda l: topfig(853, l), 5.3, .2, 20, 0, .08),
}
K.SPLIT = {'teakA': 8.2, 'teakB': 6., 'teakC': 7.2, 'silkA': 7.4, 'banyan': 4.6, 'toddyA': 11., 'toddyB': 7., 'toddyC': 14., 'raintree': 5., 'mango': 2.6}; K.DIRECT = set(); K.NEAR = {}; K.LATE = {'dryG': 26, 'greenG': 24, 'riceB': 26, 'litterT': 22}
if __name__ == '__main__': K.write()
