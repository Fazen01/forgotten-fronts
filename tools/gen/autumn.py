"""Paints the leaves of a palace park in Courland in the most golden week of October: lime, maple, oak, horse chestnut, birch, larch, copper beech, hornbeam, clipped yew and box, red creeper for the walls, asters, dahlias, the last roses, reeds, and an orange tree for the house of glass.
Same brushes as jungle.py and forest.py.   python tools/gen/autumn.py [cell ...]   then packs autumn.webp + autumn_n.webp (4096 x 2048)"""
import sys, os, numpy as np
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jungle as J, forest as F, oasis as O
from jungle import Cell, C3, PAL, PROF, fit, sm
pi, up = np.pi, -np.pi / 2
PAL.update({
    'limegold': (C3(.290, .170, .014), C3(.700, .435, .050), C3(.70, .50, .12)), 'limegreen': (C3(.120, .150, .016), C3(.340, .350, .040), C3(.42, .42, .10)), 'flame': (C3(.330, .036, .008), C3(.800, .165, .020), C3(.80, .32, .05)), 'ember': (C3(.200, .016, .010), C3(.560, .060, .018), C3(.62, .16, .04)), 'orange': (C3(.430, .125, .010), C3(.860, .370, .035), C3(.86, .48, .08)), 'maplegold': (C3(.430, .205, .014), C3(.840, .480, .060), C3(.84, .60, .14)),
    'oakrust': (C3(.150, .066, .016), C3(.420, .205, .048), C3(.44, .26, .09)), 'oakgold': (C3(.260, .140, .018), C3(.590, .360, .060), C3(.58, .38, .12)), 'oakgreen': (C3(.060, .080, .014), C3(.200, .215, .040), C3(.28, .29, .09)), 'chestgold': (C3(.290, .150, .016), C3(.640, .380, .060), C3(.60, .40, .13)), 'chestbrown': (C3(.110, .048, .016), C3(.310, .150, .046), C3(.34, .2, .08)),
    'birchgold': (C3(.400, .235, .014), C3(.800, .540, .065), C3(.80, .62, .15)), 'larch': (C3(.320, .180, .024), C3(.700, .430, .080), C3(.7, .5, .12)), 'plumleaf': (C3(.062, .016, .014), C3(.225, .052, .034), C3(.30, .10, .06)), 'hornb': (C3(.130, .130, .018), C3(.370, .320, .048), C3(.42, .37, .11)),
    'yew': (C3(.012, .034, .013), C3(.046, .100, .032), C3(.10, .16, .07)), 'yewtip': (C3(.036, .080, .022), C3(.100, .170, .046), C3(.16, .22, .09)), 'box': (C3(.024, .064, .014), C3(.085, .165, .034), C3(.18, .27, .08)), 'apple': (C3(.420, .022, .014), C3(.780, .130, .040), C3(.7, .4, .1)), 'rowan': (C3(.560, .040, .010), C3(.900, .150, .024), C3(.8, .2, .05)), 'appleleaf': (C3(.070, .100, .018), C3(.230, .250, .046), C3(.32, .33, .10)),
    'aster': (C3(.250, .120, .420), C3(.560, .380, .780), C3(.6, .4, .8)), 'asterheart': (C3(.500, .270, .020), C3(.880, .580, .080), C3(.8, .5, .1)), 'dahliared': (C3(.300, .010, .020), C3(.720, .050, .060), C3(.75, .12, .1)), 'dahliaorange': (C3(.560, .130, .012), C3(.920, .380, .060), C3(.9, .5, .1)), 'rosepink': (C3(.560, .190, .190), C3(.900, .560, .500), C3(.9, .6, .5)), 'dullleaf': (C3(.040, .080, .022), C3(.135, .200, .056), C3(.25, .31, .13)),
    'reed': (C3(.230, .165, .060), C3(.580, .430, .180), C3(.52, .40, .18)), 'reedgreen': (C3(.120, .130, .030), C3(.330, .320, .090), C3(.4, .38, .15)), 'reedplume': (C3(.130, .070, .055), C3(.360, .230, .180), C3(.35, .22, .16)), 'orangeleaf': (C3(.018, .062, .016), C3(.070, .160, .032), C3(.20, .30, .09)), 'orangefruit': (C3(.700, .200, .010), C3(.950, .420, .030), C3(.9, .5, .1)), 'kentia': (C3(.026, .078, .020), C3(.090, .185, .044), C3(.2, .3, .1)), 'lawn': (C3(.050, .110, .018), C3(.160, .250, .044), C3(.26, .33, .10)), 'dewgrass': (C3(.150, .140, .036), C3(.390, .340, .100), C3(.4, .36, .13)),
})
tri = lambda x: np.abs((x % 1) * 2 - 1)
PROF.update({
    'lobe': lambda t: PROF['ovate'](t) * (.74 + .42 * tri(np.clip(t, 0, 1) * 3.2 + .4)), 'oak': lambda t: np.clip(t, 0, 1) ** .62 * np.clip(1 - t, 0, 1) ** .34 / .80 * (.80 + .19 * np.cos(np.clip(t, 0, 1) * 6.2832 * 3.2 - 2.0)), 'hand': lambda t: np.clip(t, 0, 1) ** .95 * np.clip(1 - t, 0, 1) ** .40 / .52, 'heart': lambda t: np.minimum(1, np.clip(t, 0, 1) * 9) ** .5 * np.clip(1 - t, 0, 1) ** .66 * 1.10,
})
def maple(c, x, y, a, L, pal, k, tilt, dark, br=0.):
    for da, f in ((-2.15, .50), (2.15, .50), (-1.10, .84), (1.10, .84), (0, 1.)): c.leaf(x, y, a + da, L * f, L * .54 * f, 'lobe', pal, k, tilt, 0, .30, .15, (5, 1.2, .20), .05, .95, dark=dark, ao=.20 if f < 1 else .30, blur=4, brown=br)
def chest(c, x, y, a, L, pal, k, tilt, dark, br=0.):
    for da, f in ((-1.95, .62), (1.95, .62), (-1.25, .84), (1.25, .84), (-.60, .96), (.60, .96), (0, 1.)): c.leaf(x, y, a + da, L * f, L * .33 * f, 'hand', pal, np.clip(k + c.R.normal(0, .10), 0, 1), tilt, 0, .34, .2, (11, .8, .22), .06, .9, dark=dark, ao=.26, blur=4, brown=br)
def oak(c, x, y, a, L, pal, k, tilt, dark, br=0.): c.leaf(x, y, a, L, L * .60, 'oak', pal, k, tilt, 0, .34, .3, (6, .7, .20), .06, .85, dark=dark, ao=.38, blur=4, brown=br)
def lime(c, x, y, a, L, pal, k, tilt, dark, br=0.): c.leaf(x, y, a, L, L * .88, 'heart', pal, k, tilt, 0, .30, .3, (6, .9, .18), .05, .95, dark=dark, ao=.36, blur=4, brown=br)
def plain(c, x, y, a, L, pal, k, tilt, dark, br=0.): c.leaf(x, y, a, L, L * .60, 'ovate', pal, k, tilt, 0, .34, .3, (8, .85, .18), .05, .92, dark=dark, ao=.36, blur=4, brown=br)
def grape(c, x, y, a, L, pal, k, tilt, dark, br=0.):  # five-fingered leaf of the wild vine
    for da, f in ((-1.7, .62), (1.7, .62), (-.85, .88), (.85, .88), (0, 1.)): c.leaf(x, y, a + da, L * f, L * .40 * f, 'ovate', pal, np.clip(k + c.R.normal(0, .06), 0, 1), tilt, 0, .30, .2, (6, .85, .18), .05, .95, dark=dark, ao=.24, blur=3.5, brown=br)
def branch(seed, leaf, pal, stems=9, Ls=(210, 410), LL=(50, 70), step=3, fan=1.0, hang=.35, wood='deadwood', br=.12, full=1., w=512, h=512, forks=2, r=3.0):
    """The end of a branch that grows upward from the middle of the lower edge, with leaves of any shape on it; deep ones dark, those on top in the light."""
    c = Cell(w, h, seed); R = c.R; names, share = list(pal), np.array(list(pal.values()), float); share /= share.sum(); J_ = []; m = max(LL) * .92
    def go(P, a, z, k): c.stem(P, r * (.7 if k else 1), .9, wood, .5, .25); [J_.append((z + R.uniform(-.12, .22), P[j], a + (1 if (j + q) % 2 else -1) * R.uniform(.35, 1.25) + hang * np.cos(a) * -.0, P[j])) for j in range(2 if k == 0 else 1, len(P)) for q in range(step)]; J_.append((z + .25, P[-1], a, P[-1]))
    for i in range(stems):
        o = (i - (stems - 1) / 2) / max(1, (stems - 1) / 2); a = up + o * fan + R.normal(0, .06); L = R.uniform(*Ls) * (1 - .16 * abs(o)); z = R.random() * .8; P = F.bend(w / 2 + o * 14, h - 2, a, L, o * R.uniform(-.1, .5), 8, .05, R); go(P, a, z, 0)
        for f in range(forks): j = int(R.integers(3, 7)); s = 1 if (f + i) % 2 else -1; go(F.bend(*P[j], a + s * R.uniform(.45, .85), L * R.uniform(.22, .38), -s * .3, 4), a + s * .6, z + .1, 1)
    for z, p, a, _ in sorted(J_, key=lambda q: q[0]):
        if R.random() > full: continue
        L = R.uniform(*LL); x, y = np.clip(p[0] + R.normal(0, 5), m, w - m), np.clip(p[1] + R.normal(0, 5), m, h - 12); leaf(c, x, y, a + R.normal(0, .35), L, names[int(R.choice(len(names), p=share))], np.clip(R.normal(.5, .22), 0, 1), tuple(R.normal(0, .30, 2)), .50 + .55 * np.clip(z, 0, 1), br * (R.random() < .4) * 3)
    return fit(c)
def larch(seed):
    """Larch: thin hanging twigs with tufts of soft golden needles."""
    c = Cell(512, 512, seed); R = c.R
    for i in range(13):
        z = i / 13; o = ((i * 5) % 13 - 6) / 6; P = F.bend(256 + o * 10, 510, up + o * .90, R.uniform(280, 430) * (1 - .12 * abs(o)), o * R.uniform(0, .4), 11, .05, R); c.stem(P, 2.4, 1.1, 'deadwood', .5, .2)
        for j in range(2, 12):
            for q in range(2): x, y = P[j] + R.normal(0, 5, 2); a0 = R.uniform(0, 6.28); [c.leaf(np.clip(x, 32, 480), np.clip(y, 32, 505), a0 + k * .5712, R.uniform(18, 27), 3.2, 'needle', 'larch', np.clip(R.normal(.5, .25), 0, 1), tuple(R.normal(0, .3, 2)), 0, .2, .2, (0, 0, 0), .01, .9, dark=.5 + .6 * z, ao=.14, blur=2) for k in range(11)]
    return fit(c)
def clipped(seed, pal, tip, L=15, W=3.4, n=170):
    """Clipped evergreen: short dense twigs, new needles lighter at their ends. Fills its picture nearly to the edge, so that a cone or a hedge of it is closed."""
    c = Cell(512, 512, seed); R = c.R
    for i in range(n):
        z = i / n; q = R.uniform(-1, 1); x = 256 + q * 226; top = 40 + 120 * abs(q) ** 2.4 + R.uniform(0, 26); y = top + (500 - top) * (1 - z) ** .8 * R.uniform(.55, 1.0) + 26 * R.random(); a = up + q * .30 + R.normal(0, .28); P = F.bend(x, min(508, y + 34), a, R.uniform(58, 88), R.normal(0, .3), 5); P = [np.clip(p, (16, 14), (496, 509)) for p in P]
        if W > 6: [c.leaf(*P[j], a + s * R.uniform(.5, 1.0), L * R.uniform(.8, 1.15), W, 'oval', tip if j > 3 else pal, np.clip(R.normal(.5, .2), 0, 1), tuple(R.normal(0, .3, 2)), 0, .3, .4, (0, 0, 0), .06, .6, dark=.42 + .62 * z, ao=.32, blur=3) for j in range(0, 6) for s in (-1, 1, .1)]
        else: F.needles(c, P, L, W, 1.9, pal, .45, .85, dark=.40 + .62 * z, tr=.4); F.needles(c, P[-3:], L * .8, W, 2.2, tip, .5, .85, dark=.50 + .62 * z, tr=.6)
    return fit(c)
def fruits(c, pal, n, size, box=(80, 430, 80, 400), cluster=1):
    R = c.R
    for _ in range(n):
        for t in range(50):
            x, y = R.uniform(*box[:2]), R.uniform(*box[2:])
            if c.A[int(y), int(x)] > .9: break
        for q in range(cluster): s = size * R.uniform(.85, 1.1); u, v = x + R.normal(0, size * .9) * (cluster > 1), y + R.normal(0, size * .7) * (cluster > 1); c.leaf(u - s / 2, v, 0, s, s, 'oval', pal, R.uniform(.2, .95), tuple(R.normal(0, .15, 2)), 0, .1, -.75, (0, 0, 0), .01, .12, dark=R.uniform(.8, 1.1), ao=.5, blur=4)
    return fit(c)
def heads(seed, kinds, n, r, petals, rows, leaf='dullleaf', LL=44, LW=15, tall=(170, 400)):
    """A flower bed plant: many stems, daisies or full round heads on them."""
    c = F.spray(seed, {leaf: 1.}, 15, tall, 9, LL, LW, 'lance', .12, 5, 1.8); R = c.R; H = [(R.random(), R.uniform(60, 452), R.uniform(36, 300)) for _ in range(n)]
    for z, x, y in sorted(H): c.stem(F.bend(256 + (x - 256) * .5, 400, np.arctan2(y - 400, (x - 256) * .5), np.hypot(y - 400, (x - 256) * .5), 0, 5), 1.8, 1.3, 'green stem', .5, .2)
    for z, x, y in sorted(H):
        pal = kinds[int(R.integers(len(kinds)))]; tl = R.normal(0, .3, 2)
        for q in range(rows, 0, -1): [c.leaf(x, y, R.uniform(0, .5) + k * 2 * pi / petals, r * q / rows, r * (.36 if rows == 1 else .52), 'oval', pal, np.clip(.30 + .5 * (rows - q) / rows + R.normal(0, .12), 0, 1), (np.cos(k * 2 * pi / petals) * .35 + tl[0], np.sin(k * 2 * pi / petals) * .35 + tl[1]), 0, .2, .3, (0, 0, 0), .01, .85, dark=.66 + .42 * z, ao=.26, blur=2.5) for k in range(petals)]
        if rows == 1: c.leaf(x - r * .3, y, 0, r * .6, r * .6, 'oval', 'asterheart', .6, tuple(tl), 0, .1, -.4, (0, 0, 0), .01, .4, dark=.8 + .3 * z, ao=.3, blur=2)
    return fit(c)
def reed(seed, plumes=9):
    """Reeds at the edge of the pond, gone the colour of straw, with brown plumes."""
    c = Cell(512, 512, seed); R = c.R; jobs = []
    for i in range(20):
        x = 256 + (i - 9.5) * 11 + R.normal(0, 6); a = up + (x - 256) / 900 + R.normal(0, .035); P = F.bend(x, 511, a, R.uniform(330, 440), R.normal(0, .08), 9); z = R.random(); jobs.append((z, 's', P, a, 0)); [jobs.append((z + .02 * (j % 3), 'l', P[j], a + (1 if (i + j) % 2 else -1) * R.uniform(.25, .55), R.uniform(90, 160))) for j in range(1, 8)]
        if i % 2 == 0 and plumes: jobs.append((z + .3, 'p', P[-1], a, 0))
    for z, k, p, a, L in sorted(jobs, key=lambda q: q[0]):
        if k == 's': c.stem(p, 2.3, 1.3, 'reed', .6, .25)
        elif k == 'l': s = np.sign(np.cos(a)) or 1; c.leaf(p[0], p[1], a, L, R.uniform(7, 11), 'blade', 'reed' if R.random() < .72 else 'reedgreen', R.uniform(.1, .9), tuple(R.normal(0, .25, 2)), s * R.uniform(.15, .6), .4, .2, (0, 0, 0), .1, .9, dark=.5 + .5 * min(1, z), ao=.28, blur=3, stripe=1.)
        else: Q = F.bend(p[0], p[1] + 10, a, R.uniform(56, 80), R.normal(0, .5), 6); [c.leaf(np.clip(q[0] + R.normal(0, 7), 8, 504), max(9, q[1] + R.normal(0, 6)), a + R.normal(0, .7) + .4, R.uniform(14, 28), 4, 'lance', 'reedplume', R.random(), (0, 0), 0, .2, .2, (0, 0, 0), .01, .8, ao=.14, blur=1.5) for q in Q for _ in range(10)]
    return fit(c, 5)
def creeper(seed, w=1024, h=512):
    """Wild vine on a wall, gone red: a curtain of leaves that hang like tiles. It lies flat; up is up."""
    c = Cell(w, h, seed); R = c.R
    for i in range(16): x = w * (.08 + .84 * R.random()); P = [np.clip(p, (30, 20), (w - 30, h - 4)) for p in F.bend(x, h - 4, up + R.normal(0, .25), R.uniform(260, 470), R.normal(0, .4), 10, .08, R)]; c.stem(P, 3.2, 1.2, 'deadwood', .4, .2)
    n = 620
    for i in range(n):
        x, y = R.uniform(46, w - 46), R.uniform(40, h - 40); e = min(1, (1 - abs(2 * x / w - 1) ** 3) * 1.25) * h * .92
        if h - y > e * (.72 + .30 * J.SOFT[int(x) % 1024, 7]) or R.random() < .06: continue
        z = i / n; grape(c, x, y, pi / 2 + R.normal(0, .35), R.uniform(30, 44), ['ember', 'flame', 'ember', 'orange', 'plumleaf', 'hornb'][int(R.choice(6, p=[.40, .27, .1, .08, .1, .05]))], np.clip(R.normal(.5, .22), 0, 1), (R.normal(0, .25), -.15 + R.normal(0, .25)), .42 + .62 * z)
    return fit(c, 3)
def fallen(seed, kinds, n=30, L=(26, 44)):
    """Leaves that lie on the grass."""
    c = Cell(512, 256, seed); R = c.R
    for i in range(n): f, pal = kinds[int(R.integers(len(kinds)))]; f(c, R.uniform(52, 460), R.uniform(48, 208), R.uniform(0, 6.28), R.uniform(*L), pal, R.random(), tuple(R.normal(0, .35, 2)), .62 + .4 * i / n, .15)
    return fit(c, 3)
def pads(seed):
    """The last water lily leaves, half of them already yellow."""
    c = Cell(512, 512, seed); R = c.R
    for x, y, r in ((250, 256, 118), (104, 116, 84), (412, 404, 86), (120, 408, 80), (416, 122, 78), (262, 74, 54), (256, 444, 52)):
        g = R.uniform(0, 6.28); n = 20; pal = ['dullleaf', 'limegold', 'oakrust', 'dullleaf'][int(R.integers(4))]; [c.leaf(x, y, g + .16 + k * (2 * pi - .32) / (n - 1), r * R.uniform(.97, 1.01), r * .36, 'blunt', pal, np.clip(.5 + R.normal(0, .07), 0, 1), (0, 0), 0, .14, 0, (0, 0, 0), .05, .5, brown=(R.random() < .25) * .3, ao=.04, blur=3) for k in range(n)]
    return fit(c, 3)
A_ = {'limegold': .72, 'limegreen': .28}
CELLS = {
    'boughA': (0, 0, 1024, 512, lambda: F.bough(1101, gaps=.10, cones=2, k=.36)), 'boughD': (1024, 0, 1024, 256, lambda: F.deadbough(1102, 1024, 256)), 'palm': (1024, 256, 1024, 256, lambda: J.frond(1024, 256, 1103, 34, 24, 'kentia', 1.15, .34, .5)), 'creeper': (2048, 0, 1024, 512, lambda: creeper(1104)), 'litterG': (3072, 0, 512, 256, lambda: fallen(1105, ((lime, 'limegold'), (plain, 'birchgold'), (maple, 'maplegold'), (lime, 'limegreen'), (oak, 'oakrust')))), 'litterR': (3072, 256, 512, 256, lambda: fallen(1106, ((maple, 'flame'), (maple, 'orange'), (maple, 'maplegold'), (plain, 'oakrust'), (chest, 'chestbrown')))), 'bare': (3584, 0, 512, 512, lambda: F.bare(1107)),
    'lime': (0, 512, 512, 512, lambda: branch(1111, lime, A_, 9, LL=(40, 56))), 'limeG': (512, 512, 512, 512, lambda: branch(1112, lime, {'limegreen': .62, 'limegold': .38}, 9, LL=(40, 56))), 'mapleR': (1024, 512, 512, 512, lambda: branch(1113, maple, {'flame': .56, 'orange': .26, 'ember': .18}, 8, LL=(42, 60), step=2)), 'mapleO': (1536, 512, 512, 512, lambda: branch(1114, maple, {'orange': .42, 'maplegold': .44, 'flame': .14}, 8, LL=(42, 60), step=2)),
    'oak': (2048, 512, 512, 512, lambda: branch(1115, oak, {'oakgold': .45, 'oakrust': .40, 'oakgreen': .15}, 9, LL=(54, 74), br=.16)), 'oakG': (2560, 512, 512, 512, lambda: branch(1116, oak, {'oakgreen': .50, 'oakgold': .32, 'oakrust': .18}, 9, LL=(54, 74), br=.12)), 'chest': (3072, 512, 512, 512, lambda: branch(1117, chest, {'chestgold': .60, 'chestbrown': .28, 'limegreen': .12}, 7, LL=(66, 92), step=1, br=.25)), 'birch': (3584, 512, 512, 512, lambda: F.spray(1118, {'birchgold': .86, 'limegreen': .14}, 17, (240, 420), 12, 33, 25, fan=.10, r=1.4, veins=(5, .8, .16))),
    'birchB': (0, 1024, 512, 512, lambda: F.spray(1119, {'birchgold': .62, 'limegreen': .26, 'orange': .12}, 14, (240, 420), 10, 32, 24, fan=.12, r=1.4, veins=(5, .8, .16))), 'larch': (512, 1024, 512, 512, lambda: larch(1120)), 'copper': (1024, 1024, 512, 512, lambda: branch(1121, plain, {'plumleaf': .72, 'ember': .16, 'oakrust': .12}, 10, LL=(44, 60))), 'yew': (1536, 1024, 512, 512, lambda: clipped(1122, 'yew', 'yewtip')), 'box': (2048, 1024, 512, 512, lambda: clipped(1123, 'box', 'box', 20, 12)), 'hornb': (2560, 1024, 512, 512, lambda: branch(1124, plain, {'hornb': .60, 'limegold': .25, 'oakrust': .15}, 10, LL=(38, 54))), 'apple': (3072, 1024, 512, 512, lambda: fruits(branch(1125, plain, {'appleleaf': .8, 'limegold': .2}, 9, LL=(38, 54)), 'apple', 9, 40)), 'rowan': (3584, 1024, 512, 512, lambda: fruits(F.spray(1126, {'orange': .45, 'ember': .30, 'limegold': .25}, 15, (190, 400), 13, 46, 15, 'lance', .125, 4, 2.0), 'rowan', 8, 12, cluster=16)),
    'leader': (0, 1536, 512, 512, lambda: F.leader(1131)), 'reed': (512, 1536, 512, 512, lambda: reed(1132)), 'grassD': (1024, 1536, 512, 512, lambda: F.grass(1133, {'dewgrass': .55, 'reed': .25, 'lawn': .20}, 230, 150, 480, (4, 8), 9)), 'lawn': (1536, 1536, 512, 512, lambda: F.grass(1134, {'lawn': .74, 'dewgrass': .26}, 230, 150, 470, (4, 9))), 'aster': (2048, 1536, 512, 512, lambda: heads(1135, ('aster',), 46, 23, 15, 1)), 'dahlia': (2560, 1536, 512, 512, lambda: heads(1136, ('dahliared', 'dahliaorange', 'dahliared'), 17, 36, 13, 4, LL=62, LW=30)), 'rose': (3072, 1536, 512, 512, lambda: heads(1137, ('rosepink', 'dahliared', 'rosepink'), 9, 27, 7, 4, LL=42, LW=24)), 'orange': (3584, 1536, 512, 512, lambda: fruits(F.spray(1138, {'orangeleaf': 1.}, 15, (190, 400), 11, 62, 28, 'ovate', .125, 4, 2.2), 'orangefruit', 8, 44)),
}
name = lambda k: os.path.join(F.TMP, 'au_' + k + '.npz')
def do(n): CELLS[n][4]().save('au_' + n)
def pack():
    c = np.zeros((2048, 4096, 4), np.uint8); n = np.full((2048, 4096, 3), (128, 128, 0), np.uint8)
    for k, (x, y, w, h, _) in CELLS.items():
        z = np.load(name(k)); q = [z['c'][..., :3], z['a'], z['n']]; assert q[1].shape == (h, w), k; c[y:y + h, x:x + w, :3], c[y:y + h, x:x + w, 3], n[y:y + h, x:x + w] = q
    Image.fromarray(c).save(os.path.join(J.T, 'autumn.webp'), quality=88, exact=True, method=5); Image.fromarray(n).save(os.path.join(J.T, 'autumn_n.webp'), quality=86, method=5); print('packed', *(os.path.getsize(os.path.join(J.T, f)) // 1024 for f in ('autumn.webp', 'autumn_n.webp')), 'kB')
if __name__ == '__main__':
    av = sys.argv[1:]
    if av == ['pack']: pack(); sys.exit()
    with Pool(4) as pool: pool.map(do, av or [k for k in CELLS if not os.path.exists(name(k))], chunksize=1)
    pack()
