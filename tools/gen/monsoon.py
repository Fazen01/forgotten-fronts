"""Paints the leaves of central Burma in January: teak, toddy palm, banyan, red silk-cotton, frangipani, rain tree, giant bamboo, banana, rice, lotus, elephant grass, the beds of the floating gardens.
Same brushes as jungle.py and forest.py.   python tools/gen/monsoon.py [cell ...]   then packs monsoon.webp + monsoon_n.webp (4096 x 2048)"""
import sys, os, numpy as np
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jungle as J, forest as F, oasis as O
from jungle import Cell, C3, PAL, fit
pi, up = np.pi, -np.pi / 2
PAL.update({
    'teakleaf': (C3(.060, .088, .022), C3(.205, .235, .062), C3(.33, .36, .13)), 'teakgold': (C3(.170, .105, .022), C3(.470, .310, .075), C3(.52, .38, .13)), 'teakdry': (C3(.120, .062, .028), C3(.330, .190, .090), C3(.34, .21, .11)),
    'toddy': (C3(.050, .088, .034), C3(.150, .215, .085), C3(.27, .33, .14)), 'toddydry': (C3(.160, .110, .058), C3(.400, .300, .170), C3(.36, .28, .16)), 'banyan': (C3(.022, .062, .014), C3(.082, .150, .032), C3(.22, .30, .09)), 'silk': (C3(.340, .014, .010), C3(.780, .070, .030), C3(.82, .16, .06)), 'frangi': (C3(.760, .700, .520), C3(.950, .920, .820), C3(.95, .78, .25)), 'frangileaf': (C3(.040, .100, .024), C3(.125, .220, .055), C3(.27, .38, .14)),
    'rain': (C3(.034, .082, .014), C3(.120, .210, .036), C3(.23, .33, .08)), 'canegold': (C3(.120, .130, .024), C3(.340, .330, .080), C3(.46, .43, .14)), 'ricegold': (C3(.260, .185, .040), C3(.660, .500, .130), C3(.66, .50, .16)), 'riceyoung': (C3(.060, .150, .014), C3(.210, .390, .050), C3(.34, .52, .10)), 'lotusleaf': (C3(.040, .105, .050), C3(.120, .230, .105), C3(.24, .36, .17)), 'lotusrose': (C3(.700, .170, .300), C3(.950, .600, .700), C3(.90, .40, .52)),
    'kaing': (C3(.190, .160, .058), C3(.500, .420, .180), C3(.46, .39, .17)), 'kaingplume': (C3(.520, .440, .330), C3(.900, .820, .700), C3(.8, .7, .55)), 'marigold': (C3(.620, .200, .008), C3(.950, .500, .030), C3(.95, .6, .08)), 'tomatored': (C3(.420, .022, .012), C3(.800, .110, .040), C3(.6, .15, .06)), 'hyacinth': (C3(.300, .180, .480), C3(.640, .500, .820), C3(.6, .45, .75)), 'cabbage': (C3(.060, .130, .050), C3(.210, .330, .150), C3(.42, .52, .28)),
})
S = F.spray
def fan(seed, pal, n=38, brown=.05):
    """Leaf of the toddy palm: a stiff grey-green wheel, split into swords at its edge. Its stalk comes from the left."""
    c = Cell(512, 512, seed); R = c.R; ox, oy = 232, 256
    for r in (0, 1):
        for i in range(n):
            if i % 2 != r: continue
            a = -2.75 + 5.5 * i / (n - 1); L = 240 * (1 - .06 * abs(a / 2.75)) * R.uniform(.90, 1.04); L = min(L, 268 / max(.3, np.cos(a)) if np.cos(a) > 0 else 1e9, 246 / max(.2, abs(np.sin(a)))); c.leaf(ox, oy, a, L, 40, 'lance' if r else 'blunt', pal, np.clip(R.normal(.5, .14), 0, 1), (R.normal(0, .08), R.normal(0, .08)), R.normal(0, .02), .60, 0, (0, 0, 0), .08, .6, brown=brown + (R.random() < .25) * .35, ao=.30, blur=3.5, stripe=2.4)
    for i in range(0, n - 1): a = -2.75 + 5.5 * (i + .5) / (n - 1); c.leaf(ox, oy, a, 132, 26, 'blunt', pal, .42, (0, 0), 0, .5, 0, (0, 0, 0), .05, .5, ao=.12, blur=3)
    c.stem([(0, oy), (ox, oy)], 6, 5, 'green stem' if pal == 'toddy' else 'straw', .7); return c
def silk(seed):
    """A bare grey twig of the red silk-cotton tree, set with fat red flowers. Not a leaf on it."""
    c = Cell(512, 512, seed); R = c.R; T = []
    for i in range(9):
        o = (i - 4) / 4; P = F.bend(256 + o * 8, 511, up + o * .95 + R.normal(0, .06), R.uniform(300, 430) * (1 - .12 * abs(o)), -o * R.uniform(.2, .7), 9, .05, R); c.stem(P, 5.2, 1.8, 'deadwood', .55, .25)
        for j in range(2, 9):
            T.append((R.random(), P[j]))
            if j % 2 == 0: Q = F.bend(*P[j], up + o * .95 + (1 if R.random() < .5 else -1) * R.uniform(.6, 1.0), R.uniform(60, 110), 0, 4, .05, R); c.stem(Q, 2.4, 1.4, 'deadwood', .5, .2); T.append((R.random(), Q[-1]))
    for z, p in sorted(T, key=lambda q: q[0]):
        if R.random() < .50: continue
        x, y = np.clip(p[0], 44, 468), np.clip(p[1], 44, 480); s = R.uniform(.8, 1.15); a0 = R.uniform(0, 6.28); [c.leaf(x, y, a0 + k * 1.2566, 39 * s, 25 * s, 'oval', 'silk', np.clip(R.normal(.5, .2), 0, 1), (np.cos(a0 + k * 1.2566) * .35, np.sin(a0 + k * 1.2566) * .35), .05, .2, -.35, (5, .8, .12), .04, .7, dark=.60 + .45 * z, ao=.45, blur=4) for k in range(5)]; [c.leaf(x + R.normal(0, 4), y + R.normal(0, 4), R.uniform(0, 6.28), 9, 3, 'lance', 'teakgold', .9, (0, 0), 0, 0, 0, (0, 0, 0), .01, .3, ao=.1, blur=1) for _ in range(7)]
    return fit(c)
def frangi(seed):
    """Frangipani: long leaves in a wheel at the end of each fat twig, white flowers with a yellow heart in the middle."""
    c = Cell(512, 512, seed); R = c.R; H = [(256 + np.cos(a) * r, 236 + np.sin(a) * r * .8) for a, r in ((.4, 118), (2.1, 128), (3.6, 122), (5.2, 126), (0, 0))]
    [c.stem([(256, 511), ((256 + x) / 2, (500 + y) / 2), (x, y)], 7, 5, 'deadwood', .6, .3) for x, y in H]
    for q, (x, y) in enumerate(H):
        for k in range(13): a = k * 2.39996 + q; L = R.uniform(96, 134); a = a if y - 236 < 60 else a; L = min(L, (248 - abs(x - 256)) / max(.15, abs(np.cos(a)))) if np.cos(a) * (x - 256) > 0 else L; c.leaf(x, y, a, L, 30, 'lance', 'frangileaf', np.clip(R.normal(.5, .2), 0, 1), (R.normal(0, .25), R.normal(0, .25)), R.normal(0, .06), .35, .25, (13, .9, .10), .07, .85, dark=.50 + .5 * R.random(), ao=.4, blur=4)
        for n in range(7):
            fx, fy, a0 = x + R.normal(0, 24), y + R.normal(0, 22), R.uniform(0, 6.28); [c.leaf(fx, fy, a0 + j * 1.2566, 20, 13, 'oval', 'frangi', .35 + .5 * R.random(), (np.cos(a0 + j * 1.2566) * .2, np.sin(a0 + j * 1.2566) * .2), .15, .1, .1, (0, 0, 0), .01, .9, dark=.95, ao=.30, blur=3) for j in range(5)]; c.leaf(fx - 4, fy, 0, 9, 9, 'oval', 'marigold', .9, (0, 0), 0, 0, -.3, (0, 0, 0), .01, .5, ao=.05, blur=1)
    return fit(c)
def feather(seed, pal='rain', stems=15):
    """Fine feathered leaves of the rain tree."""
    c = Cell(512, 512, seed); R = c.R
    for i in range(stems):
        z = i / stems; o = ((i * 7) % stems - (stems - 1) / 2) / (stems / 2); a = up + o * .98 + R.normal(0, .06); L = R.uniform(280, 430) * (1 - .12 * abs(o)); P = F.bend(256 + o * 12, 510, a, L, -o * R.uniform(.1, .5), 8, .04, R); c.stem(P, 2.4, 1., 'wood', .45, .2)
        for j in range(2, 9):
            for s in (-1, 1): Q = F.bend(*P[j - 1], a + s * R.uniform(.55, 1.0), L * .30 * R.uniform(.75, 1.1), s * .25, 7); F.needles(c, Q, 11, 3.6, 3.4, pal, .5, .35, dark=.45 + .60 * z, tr=.8)
    return fit(c)
def rice(seed, pal, ears, n=150, lo=200, hi=430):
    """A tuft of rice; ripe it bows under its ears."""
    c = Cell(512, 512, seed); R = c.R; names, share = list(pal), np.array(list(pal.values()), float); share /= share.sum()
    for i in range(n): x = 256 + R.normal(0, 30); a = up + (x - 256) / 120 + R.normal(0, .17); z = i / n; L = min(R.uniform(lo, hi), 238 / max(.05, abs(np.cos(a)))); c.leaf(x, 511, a, L, R.uniform(4, 7.5), 'blade', names[int(R.choice(len(names), p=share))], R.random(), (R.normal(0, .25), R.normal(0, .15)), (np.sign(np.cos(a)) or 1) * R.uniform(.1, .6), .3, .1, (0, 0, 0), .12, .9, dark=.5 + .5 * z, ao=.2, blur=2, brown=(R.random() < .25) * .3, stripe=1.2)
    for i in range(ears):
        z = i / max(1, ears); x = 256 + R.normal(0, 40); a = up + (x - 256) / 240 + R.normal(0, .10); s = np.sign(np.cos(a)) or 1; P = F.bend(x, 511, a, R.uniform(330, 440), s * R.uniform(.25, .5), 7); c.stem(P, 1.9, 1.2, 'ricegold', .5, .2); E = F.bend(*P[-1], a + s * R.uniform(.5, .8), R.uniform(80, 120), s * R.uniform(1.2, 1.9), 9)
        for k, q in enumerate(E):
            if not 16 < q[0] < 496: continue
            for g in range(5): c.leaf(np.clip(q[0] + R.normal(0, 6), 12, 500), np.clip(q[1] + R.normal(0, 6), 12, 500), pi / 2 + R.normal(0, .6), R.uniform(9, 14), 5, 'oval', 'ricegold', np.clip(R.normal(.65, .2), 0, 1), (R.normal(0, .3), 0), 0, .1, -.5, (0, 0, 0), .01, .4, dark=.70 + .4 * z, ao=.22, blur=1.5)
    return fit(c)
def lotusleaf(seed):
    """Lotus leaves on the water, seen from above."""
    c = Cell(512, 512, seed); R = c.R
    for x, y, r in ((262, 250, 172), (96, 110, 82), (420, 418, 82), (112, 420, 74), (424, 96, 70)):
        a0 = R.uniform(0, 6.28); n = 22
        for k in range(n): a = a0 + k * 2 * pi / n; c.leaf(x, y, a, r * R.uniform(.96, 1.02), r * .40, 'blunt', 'lotusleaf', np.clip(.45 + R.normal(0, .06), 0, 1), (np.cos(a) * -.08, np.sin(a) * -.08), 0, .16, 0, (0, 0, 0), .05, .6, brown=(R.random() < .2) * .25, ao=.04, blur=3)
        c.leaf(x - 7, y, 0, 15, 14, 'oval', 'riceyoung', .8, (0, 0), 0, 0, .2, (0, 0, 0), .01, .5, ao=.1, blur=2)
    return fit(c, 3)
def lotusflower(seed):
    """Lotus: a rose flower, a bud and a leaf that stand above the water."""
    c = Cell(512, 512, seed); R = c.R
    for P in ([(256, 511), (262, 350), (250, 190)], [(250, 511), (190, 380), (120, 300)], [(262, 511), (330, 400), (392, 330)]): c.stem(P, 4.5, 3.5, 'green stem', .55, .3)
    for k in range(18): a = up + (k / 17 - .5) * 2.6; c.leaf(392, 330, a if k % 2 else a, 108, 40, 'blunt', 'lotusleaf', .5 + R.normal(0, .08), (np.cos(a) * .3, .2), 0, .25, 0, (0, 0, 0), .05, .7, ao=.18, blur=4)
    for r, (n, w, L, sp) in enumerate(((9, 52, 150, 1.25), (7, 52, 146, .85), (5, 50, 138, .45))):
        for k in range(n): a = up + (k / (n - 1) - .5) * 2 * sp; c.leaf(250, 196, a, L * R.uniform(.92, 1.04), w, 'ovate', 'lotusrose', np.clip(.25 + .2 * r + R.normal(0, .1), 0, 1), (np.cos(a) * .4, -.1), 0, .2, .45, (11, .9, .08), .01, .95, dark=.72 + .14 * r, ao=.35, blur=5)
    for k in (-1, 1, 0): c.leaf(120, 304, up + k * .22, 82, 36, 'ovate', 'lotusrose', .35 + .2 * (k == 0), (k * .3, 0), 0, .2, .4, (9, .9, .08), .01, .8, ao=.4, blur=4)
    return fit(c)
def kaing(seed, plumes=11):
    """Elephant grass: canes with long hanging blades, gone gold in the dry season, with silver plumes."""
    c = Cell(512, 512, seed); R = c.R; jobs = []
    for i in range(24):
        x = 256 + (i - 11.5) * 8 + R.normal(0, 5); a = up + (x - 256) / 560 + R.normal(0, .04); L = R.uniform(300, 420); P = F.bend(x, 511, a, L, R.normal(0, .10), 9); z = R.random(); jobs.append((z, 'stem', P, a, 0)); [jobs.append((z + .02 * (j % 3), 'leaf', P[j], a + (1 if (i + j) % 2 else -1) * R.uniform(.22, .62), R.uniform(130, 215))) for j in range(1, 9)]
        if i % 2 == 0 and plumes > 0: jobs.append((z + .35, 'plume', P[-1], a, 0))
    for z, k, p, a, L in sorted(jobs, key=lambda q: q[0]):
        if k == 'stem': c.stem(p, 2.4, 1.4, 'kaing', .55, .3)
        elif k == 'leaf': s = np.sign(np.cos(a)) or 1; c.leaf(p[0], p[1], a, min(L, (246 - s * (p[0] - 256)) / max(.3, abs(np.cos(a)) + .1), (p[1] - 8) / max(.3, abs(np.sin(a)))), R.uniform(7, 12), 'blade', 'kaing' if R.random() < .74 else 'canegold', R.uniform(.1, .9), (R.normal(0, .3), R.normal(0, .2)), s * R.uniform(.35, .95), .4, .2, (0, 0, 0), .10, .95, dark=.48 + .52 * min(1, z), ao=.32, blur=3, stripe=1.)
        else: Q = F.bend(p[0], p[1] + 8, a, R.uniform(70, 96), R.normal(0, .5), 6); [c.leaf(np.clip(q[0] + R.normal(0, 7), 8, 504), max(8, q[1] + R.normal(0, 6)), a + R.normal(0, .5), R.uniform(14, 26), 3.2, 'lance', 'kaingplume', R.random(), (0, 0), 0, .2, .2, (0, 0, 0), .01, .95, ao=.1, blur=1) for q in Q for _ in range(11)]
    return fit(c, 5)
def heads(seed, leaf, flower, n, r=15, petals=11, rows=3):
    """A bed plant with round flower heads: marigolds."""
    c = S(seed, {leaf: 1.}, 13, (170, 380), 9, 46, 20, 'lance', .15, 4, 1.8); R = c.R; T = []
    for i in range(n): x, y = R.uniform(70, 440), R.uniform(40, 330); T.append((R.random(), x, y))
    for z, x, y in sorted(T):
        for q in range(rows, 0, -1): [c.leaf(x, y, R.uniform(0, 1) + k * 2 * pi / petals, r * q * .62 + 6, 12, 'oval', 'marigold', np.clip(.35 + .2 * (rows - q) + R.normal(0, .12), 0, 1), tuple(R.normal(0, .25, 2)), 0, .2, .2, (0, 0, 0), .01, .8, dark=.66 + .4 * z, ao=.30, blur=2.5) for k in range(petals)]
    return fit(c)
def tomato(seed): c = O.fruit(seed, ({'rain': .6, 'frangileaf': .4}, 17, (200, 430), 11, 54, 24, 'lance', .125, 4, 2.0, (6, .8, .12)), 'tomatored', 13, 44); return fit(c)
def hyacinth(seed):
    """Water hyacinth: shining round leaves and pale violet spikes."""
    c = Cell(512, 512, seed); R = c.R; T = [(R.random(), 'l', 256 + R.normal(0, 60), up + R.normal(0, .55), R.uniform(150, 330)) for _ in range(26)] + [(.5 + R.random() * .5, 'f', 256 + R.normal(0, 60), up + R.normal(0, .25), R.uniform(300, 400)) for _ in range(5)]
    for z, k, x, a, L in sorted(T, key=lambda q: q[0]):
        P = F.bend(x, 511, a, L, R.normal(0, .3), 5); P = [np.clip(p, (60, 70), (452, 511)) for p in P]; c.stem(P, 3.4, 2.4, 'green stem', .55, .3)
        if k == 'l': c.leaf(P[-1][0] - np.cos(a) * 30, P[-1][1] - np.sin(a) * 30, a + R.normal(0, .3), 86, 74, 'oval', 'frangileaf', np.clip(R.normal(.6, .2), 0, 1), tuple(R.normal(0, .3, 2)), 0, .2, .4, (8, .5, .12), .04, .8, dark=.5 + .5 * z, ao=.45, blur=5)
        else: [c.leaf(P[-1][0] + R.normal(0, 13), P[-1][1] + R.uniform(-46, 46), R.uniform(0, 6.28), R.uniform(16, 24), 13, 'oval', 'hyacinth', np.clip(R.normal(.5, .25), 0, 1), tuple(R.normal(0, .3, 2)), 0, .2, .2, (0, 0, 0), .01, .9, dark=.8 + .2 * z, ao=.3, blur=2.5) for _ in range(34)]
    return fit(c)
def cabbage(seed):
    c = Cell(512, 512, seed); R = c.R
    for q in range(4):
        for k in range(9): a = k * .698 + q * .35; r = 236 * (1 - q * .22); c.leaf(256, 256, a, r, r * .78, 'blunt', 'cabbage', np.clip(.25 + q * .2 + R.normal(0, .08), 0, 1), (np.cos(a) * (.4 - .15 * q), np.sin(a) * (.4 - .15 * q)), 0, .2, .4, (7, .8, .16), .05, .8, dark=.62 + .13 * q, ao=.5, blur=6)
    return fit(c, 3)
big = (7, .92, .19)
CELLS = {
    'bananaA': (0, 0, 1024, 256, lambda: J.banana(1024, 256, 721, 6)), 'bananaB': (0, 256, 1024, 256, lambda: J.banana(1024, 256, 722, 19, brown=.2)), 'roots': (1024, 0, 1024, 256, lambda: J.roots(723)), 'vine': (1024, 256, 1024, 256, lambda: J.vine(724)), 'climber': (2048, 0, 1024, 512, lambda: J.climber(725)), 'fan': (3072, 0, 512, 512, lambda: fan(701, 'toddy')), 'fanD': (3584, 0, 512, 512, lambda: fan(702, 'toddydry', 26, .5)),
    'teak': (0, 512, 512, 512, lambda: S(703, {'teakleaf': .8, 'teakgold': .2}, 9, (190, 380), 6, 142, 82, 'ovate', .20, 5, 3.2, big, .1, .8, .2)), 'teakD': (512, 512, 512, 512, lambda: S(704, {'teakgold': .55, 'teakdry': .45}, 7, (190, 380), 5, 128, 70, 'ovate', .23, 5, 3.2, big, .2, .7, .5)), 'banyan': (1024, 512, 512, 512, lambda: S(705, {'banyan': .86, 'rain': .14}, 17, (190, 410), 11, 74, 41, 'ovate', .118, 4, 2.4, (8, .85, .16))), 'silk': (1536, 512, 512, 512, lambda: silk(706)),
    'frangi': (2048, 512, 512, 512, lambda: frangi(707)), 'rain': (2560, 512, 512, 512, lambda: feather(708)), 'bamboo': (3072, 512, 512, 512, lambda: S(709, {'canegold': .5, 'grass': .5}, 17, (210, 380), 12, 96, 15, 'lance', .135, 3, 1.5, (0, 0, 0), .2, .95, .1)), 'bougA': (3584, 512, 512, 512, lambda: O.bloom(710, {'garden': 1.}, 'bract', 3, 17, 15, 17, (12, (220, 440), 9, 44, 30, 'ovate', .15, 4, 1.8), 13, 21)),
    'rice': (0, 1024, 512, 512, lambda: rice(711, {'ricegold': .7, 'canegold': .3}, 34)), 'riceY': (512, 1024, 512, 512, lambda: rice(712, {'riceyoung': .8, 'rain': .2}, 0, 190, 220, 470)), 'lotusL': (1024, 1024, 512, 512, lambda: lotusleaf(713)), 'lotusF': (1536, 1024, 512, 512, lambda: lotusflower(714)), 'kaing': (2048, 1024, 512, 512, lambda: kaing(715)), 'kaingB': (2560, 1024, 512, 512, lambda: kaing(716, 0)), 'dryG': (3072, 1024, 512, 512, lambda: F.grass(717, {'kaing': .7, 'canegold': .3}, 230, 150, 480, (3, 7), 10)), 'green': (3584, 1024, 512, 512, lambda: F.grass(718, {'riceyoung': .35, 'rain': .4, 'canegold': .25}, 230, 150, 470, (4, 9))),
    'marigold': (0, 1536, 512, 512, lambda: heads(719, 'rain', 'marigold', 17)), 'tomato': (512, 1536, 512, 512, lambda: tomato(720)), 'hyac': (1024, 1536, 512, 512, lambda: hyacinth(726)), 'cabbage': (1536, 1536, 512, 512, lambda: cabbage(727)), 'leafy': (2048, 1536, 512, 512, lambda: S(728, {'frangileaf': .6, 'rain': .4}, 13, (190, 410), 9, 84, 42, 'ovate', .145, 4, 2.4, (8, .85, .16))), 'fern': (2560, 1536, 1024, 256, lambda: J.fern(1024, 256, 729, 40, 11, L0=.98, open_=1.3)), 'litterT': (2560, 1792, 512, 256, lambda: leaves(730)), 'silkB': (3584, 1536, 512, 512, lambda: silk(731)),
}
def leaves(seed):
    """Fallen teak leaves, big and brown."""
    c = Cell(512, 256, seed); R = c.R; [c.leaf(R.uniform(70, 440), R.uniform(60, 196), R.uniform(0, 6.28), R.uniform(46, 62), 34, 'ovate', 'teakdry' if R.random() < .7 else 'teakgold', R.random(), tuple(R.normal(0, .35, 2)), 0, .2, .3, big, .05, .4, dark=.6 + .4 * i / 16, ao=.5, blur=4, brown=.3) for i in range(16)]; return fit(c, 3)
name = lambda k: os.path.join(F.TMP, 'mo_' + k + '.npz')
def do(n): CELLS[n][4]().save('mo_' + n)
def pack():
    c = np.zeros((2048, 4096, 4), np.uint8); n = np.full((2048, 4096, 3), (128, 128, 0), np.uint8)
    for k, (x, y, w, h, _) in CELLS.items():
        z = np.load(name(k)); q = [z['c'][..., :3], z['a'], z['n']]; assert q[1].shape == (h, w), k; c[y:y + h, x:x + w, :3], c[y:y + h, x:x + w, 3], n[y:y + h, x:x + w] = q
    Image.fromarray(c).save(os.path.join(J.T, 'monsoon.webp'), quality=88, exact=True, method=5); Image.fromarray(n).save(os.path.join(J.T, 'monsoon_n.webp'), quality=86, method=5); print('packed', *(os.path.getsize(os.path.join(J.T, f)) // 1024 for f in ('monsoon.webp', 'monsoon_n.webp')), 'kB')
def cane():
    """The stems of old bamboo in the dry season: the green ones of the jungle, gone golden."""
    a = np.asarray(Image.open(os.path.join(J.T, 'j_bamboo.webp')).convert('RGB')).astype(float) / 255; g = a.mean(-1, keepdims=True); o = np.clip(g * np.array([1.30, 1.12, .50]) * 1.12 + (a - g) * .42, 0, 1); Image.fromarray((o * 255).astype(np.uint8)).save(os.path.join(J.T, 'm_cane.webp'), quality=84, method=5); Image.open(os.path.join(J.T, 'j_bamboo_n.webp')).save(os.path.join(J.T, 'm_cane_n.webp'), quality=80, method=5)
if __name__ == '__main__':
    av = sys.argv[1:]
    if av == ['pack']: pack(); sys.exit()
    if av == ['cane']: cane(); sys.exit()
    todo = av or [k for k in CELLS if not os.path.exists(name(k))]
    with Pool(4) as pool: pool.map(do, todo, chunksize=1)
    pack()
