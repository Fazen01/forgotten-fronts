"""Paints the leaves of the mountains north of Beiping in August: Chinese pine, mountain oak, temple cypress, pagoda tree, weeping willow, poplar, peach, vitex, jujube, silver grass, sorghum, vines.
Same brushes as forest.py and summer.py.   python tools/gen/hills.py [cell ...]   then packs hills.webp + hills_n.webp (4096 x 2048)."""
import sys, os, numpy as np
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jungle as J, forest as F, summer as U
from jungle import Cell, C3, PAL, fit
pi, up = np.pi, -np.pi / 2
PAL.update({
    'pine cn': (C3(.020, .050, .020), C3(.066, .122, .046), C3(.13, .19, .08)), 'pine dry': (C3(.085, .058, .024), C3(.200, .150, .062), C3(.22, .17, .08)), 'oak cn': (C3(.030, .074, .014), C3(.088, .160, .032), C3(.17, .25, .07)), 'oak light': (C3(.060, .112, .020), C3(.150, .215, .044), C3(.22, .29, .09)), 'cypress': (C3(.016, .046, .018), C3(.056, .104, .036), C3(.10, .15, .06)),
    'locust': (C3(.030, .082, .018), C3(.088, .176, .038), C3(.18, .28, .08)), 'weep': (C3(.050, .100, .024), C3(.150, .225, .060), C3(.24, .31, .11)), 'peach': (C3(.030, .080, .014), C3(.090, .172, .030), C3(.18, .27, .07)), 'peach fruit': (C3(.30, .120, .050), C3(.66, .330, .150), C3(.6, .3, .1)), 'vitex': (C3(.044, .078, .036), C3(.120, .170, .086), C3(.18, .24, .12)), 'vitex bloom': (C3(.130, .090, .260), C3(.330, .260, .560), C3(.4, .3, .55)),
    'jujube': (C3(.030, .082, .012), C3(.096, .182, .026), C3(.17, .26, .06)), 'sorghum': (C3(.040, .092, .018), C3(.115, .200, .044), C3(.22, .31, .09)), 'sorghum head': (C3(.110, .034, .016), C3(.300, .108, .044), C3(.28, .12, .05)), 'silver': (C3(.260, .220, .165), C3(.560, .500, .400), C3(.6, .55, .45)),
})
def cpine(seed, tufts=15, L=46):
    """Chinese pine: short stiff brushes, close together, dark; some old needles have turned."""
    c = Cell(512, 512, seed); R = c.R; T = []
    for i in range(tufts): o = i - (tufts - 1) / 2; a = up + o * .138 + R.normal(0, .07); l = R.uniform(200, 425) * (1 - .035 * abs(o)); T.append((R.random(), F.bend(256 + o * 3, 508, a, l, -np.sign(o) * R.uniform(.0, .5), 7, .06, R), a, l))
    for z, P, a, l in T: c.stem(P, 4.0, 2.0, 'bark red', .4, .2)
    for z, P, a, l in sorted(T, key=lambda q: q[0]):
        d = .46 + .56 * z; F.needles(c, P[2:], L, 2.7, .95, 'pine cn', .42, 1.0, dark=d, tr=.4, tip=1.)
        for s in (-1, 1): F.needles(c, F.bend(*P[3 + (s > 0)], a + s * .85, l * R.uniform(.2, .3), -s * .4, 4), L * .85, 2.6, 1.05, 'pine cn' if R.random() < .93 else 'pine dry', .42, 1.0, dark=d * R.uniform(.9, 1.1), tr=.4)
    return fit(c, 9)
def cypress(seed):
    """Oriental arborvitae, the cypress of the temples: flat scaly sprays that stand upright."""
    c = Cell(512, 512, seed); R = c.R
    for i in range(38):
        z = i / 38; x = 256 + R.normal(0, 60) * (.45 + z * .5); a = up + (x - 256) / 200 + R.normal(0, .12); L = R.uniform(180, 470) * (1 - abs(x - 256) / 460); P = F.bend(x * .5 + 128, 510, a, min(L, 485), 0, 9, .05, R); F.needles(c, P, 9, 3.6, 2.6, 'cypress', .45, .55, dark=.45 + .6 * z)
        for j in range(1, 9):
            for s in (-1, 1): Q = F.bend(*P[j], a + s * .62, L * .20 * (1.1 - .07 * j), -s * .4, 4); F.needles(c, Q, 9, 3.6, 2.4, 'cypress', .45, .55, dark=.45 + .6 * z); [F.needles(c, F.bend(*Q[k], a + s * 1.05, L * .075, 0, 3), 8, 3.4, 2.4, 'cypress', .5, .55, dark=.5 + .6 * z) for k in (1, 2)]
    return fit(c)
def feather(seed, pal, shoots=9, LL=27, LW=13, pairs=8, L=(95, 140)):
    """Leaves with many small round leaflets on both sides, as the pagoda tree has them."""
    c = Cell(512, 512, seed); R = c.R; jobs = []
    for i in range(shoots):
        o = i - (shoots - 1) / 2; P = F.bend(256 + o * 5, 510, up + o * .125, R.uniform(260, 400), np.sign(o) * R.uniform(.1, .5), 9, .05, R); jobs.append((-1., None, P))
        for j in range(2, 10): jobs.append((R.random(), P[min(j, len(P) - 1)], up + o * .11 + (1 if j % 2 else -1) * R.uniform(.35, 1.2)))
    for z, p, a in sorted(jobs, key=lambda q: q[0]):
        if p is None: c.stem(a, 2.4, 1.2, 'deadwood', .5, .2); continue
        l = R.uniform(*L); Q = F.bend(p[0], p[1], a, l, R.normal(0, .35), 8); c.stem(Q, 1.1, .7, 'green stem', .5, .1)
        for k in range(pairs):
            u = (k + .8) / pairs * (len(Q) - 1.01); m = int(u); q = Q[m] + (Q[m + 1] - Q[m]) * (u - m)
            for s in (-1, 1): c.leaf(q[0], q[1], a + s * 1.1, LL * R.uniform(.85, 1.12), LW, 'oval', pal, R.uniform(.12, .9), tuple(R.normal(0, .3, 2)), 0, .3, .3, (4, .8, .12), .05, .9, dark=.48 + .58 * z, ao=.4, blur=3)
        c.leaf(Q[-1][0], Q[-1][1], a, LL, LW, 'oval', pal, .6, (0, 0), 0, .3, .3, (4, .8, .12), .05, .9, dark=.5 + .55 * z, ao=.3, blur=3)
    return fit(c, 9)
def strands(seed):
    """What hangs from a weeping willow: long whips with narrow leaves. The tree turns the picture upside down."""
    c = Cell(512, 512, seed); R = c.R
    for i in range(17):
        z = i / 17; x = 256 + (((i * 7) % 17) - 8) * 25 + R.normal(0, 6); P = F.bend(256 + (x - 256) * .72, 510, up + (x - 256) / 1500, R.uniform(300, 492), R.normal(0, .08), 12, .03, R); c.stem(P, 1.5, .7, 'green stem', .5, .1)
        for k in range(46):
            u = (k + R.random()) / 46 * (len(P) - 1.01); m = int(u); q = P[m] + (P[m + 1] - P[m]) * (u - m); s = 1 if k % 2 else -1; c.leaf(q[0], q[1], up + s * R.uniform(.22, .62), R.uniform(34, 54), 8.5, 'lance', 'weep', R.uniform(.1, .9), tuple(R.normal(0, .3, 2)), s * R.uniform(-.2, .4), .3, .3, (0, 0, 0), .10, .95, dark=.52 + .55 * z, ao=.35, blur=3)
    return fit(c, 9)
def vitex(seed):
    """Vitex: grey-green leaves like open hands, and spikes of small violet flowers above them."""
    c = Cell(512, 512, seed); R = c.R; jobs = []
    for i in range(19):
        o = i - 9; P = F.bend(256 + o * 5, 510, up + o * .10 + R.normal(0, .05), R.uniform(230, 440) * (1 - .02 * abs(o)), np.sign(o) * R.uniform(0, .35), 8, .05, R); z = R.random(); jobs.append((z - 1, 'stem', P, 0)); [jobs.append((z + .1 * R.random(), 'hand', P[j], up + o * .1 + (1 if j % 2 else -1) * R.uniform(.5, 1.3))) for j in range(1, 8)]
        if i % 2 == 0: jobs.append((1.3 + R.random(), 'spike', P[-1], up + o * .08 + R.normal(0, .1)))
    for z, k, p, a in sorted(jobs, key=lambda q: q[0]):
        if k == 'stem': c.stem(p, 2.2, 1.0, 'wood', .55, .2)
        elif k == 'hand': [c.leaf(p[0] + np.cos(a) * 14, p[1] + np.sin(a) * 14, a + t, R.uniform(48, 66) * (1 - .22 * abs(t)), 14, 'lance', 'vitex', R.uniform(.1, .9), tuple(R.normal(0, .3, 2)), 0, .3, .3, (6, .8, .15), .05, .85, dark=.5 + .5 * min(1, max(0, z)), ao=.4, blur=3) for t in (-1.1, 1.1, -.55, .55, 0)]
        else:
            Q = F.bend(p[0], p[1] + 10, a, R.uniform(80, 125), R.normal(0, .2), 6); c.stem(Q, 1.3, .7, 'green stem', .5, .1)
            for j in range(64): u = j / 64; m = min(4, int(u * 5)); q = Q[m] + (Q[m + 1] - Q[m]) * (u * 5 - m); w = 9 * (1.15 - u); c.leaf(q[0] + R.normal(0, w * .55), q[1] + R.normal(0, 3), R.uniform(0, 6.28), 8, 5.5, 'oval', 'vitex bloom', R.random(), (0, 0), 0, .3, .3, (0, 0, 0), .01, .6, dark=.7 + .4 * R.random(), ao=.25, blur=1.5)
    return fit(c, 9)
def sorghum(seed, ripe=True):
    """Sorghum taller than a man: stout stalks, long arching leaves, heads that begin to redden."""
    c = Cell(512, 512, seed); R = c.R; jobs = []
    for i in range(6):
        x = 256 + (i - 2.5) * 30 + R.normal(0, 7); a = up + (i - 2.5) * .035 + R.normal(0, .025); L = R.uniform(385, 440); P = F.bend(x, 511, a, L, R.normal(0, .06), 9); z = R.random(); jobs.append((z, 'stem', P, 0, 0))
        for j in range(8): jobs.append((z + .02 + .03 * (j % 3), 'leaf', P[1 + j], a + (1 if (j + i) % 2 else -1) * R.uniform(.42, .72), R.uniform(150, 215) * (1.05 - .05 * j)))
        jobs.append((z + .2, 'head', P[-1], a, 0))
    for z, k, p, a, L in sorted(jobs, key=lambda q: q[0]):
        if k == 'stem': c.stem(p, 4.2, 2.6, 'green stem', .5, .3)
        elif k == 'leaf': s = np.sign(np.cos(a)) or 1; L = min(L, (246 - s * (p[0] - 256)) / max(.35, abs(np.cos(a)) + .12)); c.leaf(p[0], p[1], a, L, R.uniform(17, 25), 'strap' if 'strap' in J.PROF else 'lance', 'sorghum', R.uniform(.1, .9), (R.normal(0, .3), R.normal(0, .2)), s * R.uniform(.55, 1.15), .4, .3, (0, 0, 0), .09, .9, dark=.5 + .55 * z, ao=.4, blur=4, brown=(R.random() < .3) * .35, stripe=1.2)
        else:
            Q = F.bend(p[0], p[1] + 6, a, R.uniform(54, 74), R.normal(0, .3), 5)
            for j in range(120): u = R.random(); m = min(3, int(u * 4)); q = Q[m] + (Q[m + 1] - Q[m]) * (u * 4 - m); w = 13 * np.sin(pi * min(1, u * .8 + .16)); c.leaf(q[0] + R.normal(0, w * .55), q[1] + R.normal(0, 3), up + R.normal(0, .6), 7.5, 5.5, 'oval', 'sorghum head' if R.random() < .85 else 'straw', R.random(), (0, 0), 0, .3, .4, (0, 0, 0), .01, .3, dark=.6 + .5 * R.random(), ao=.3, blur=1.5)
    return fit(c, 5)
def silver(seed):
    """Silver grass: a fountain of narrow leaves and pale plumes that glow against the light."""
    c = F.grass(seed, {'summer': .30, 'sorghum': .40, 'straw': .30}, 150, 130, 400, (4, 7.5)); R = c.R
    for i in range(12):
        x = 256 + R.normal(0, 24); a = up + (x - 256) / 85 + R.normal(0, .10); P = F.bend(x, 505, a, R.uniform(330, 440), np.sign(np.cos(a)) * .22, 8); c.stem(P, 1.5, .8, 'straw', .7, .1); e = P[-1]; b = np.arctan2(*(P[-1] - P[-2])[::-1])
        for j in range(8): Q = F.bend(e[0] - np.cos(b) * 60 * j / 8, e[1] - np.sin(b) * 60 * j / 8, b + R.normal(0, .30), R.uniform(38, 66), np.sign(np.cos(a)) * .5, 5); [c.leaf(q[0], q[1], b + R.normal(0, .55), R.uniform(9, 15), 2.6, 'lance', 'silver', R.random(), (0, 0), 0, .2, .2, (0, 0, 0), .01, .9, ao=.08, blur=1.) for q in Q for _ in (0, 1)]
    return fit(c)
S = F.spray; same = {k: F.CELLS[k] for k in ('boughD', 'moss', 'green', 'flowerA', 'ivy')}
CELLS = {**same,
    'ivy': (0, 0, 1024, 512, lambda: J.climber(301)), 'pineA': (3072, 512, 512, 512, lambda: cpine(302)), 'pineB': (3584, 512, 512, 512, lambda: cpine(303, 13, 50)),
    'oakA': (1024, 0, 512, 512, lambda: S(304, {'oak cn': .84, 'oak light': .16}, 15, (210, 420), 11, 66, 37, 'ovate', .125, 4, 2.4, (9, .85, .20))), 'oakB': (1536, 0, 512, 512, lambda: S(305, {'oak cn': .75, 'oak light': .25}, 13, (190, 400), 10, 74, 42, 'ovate', .135, 4, 2.4, (9, .85, .20))),
    'cypress': (0, 1024, 512, 512, lambda: cypress(306)), 'locust': (512, 1024, 512, 512, lambda: feather(307, 'locust')), 'weep': (1024, 1024, 512, 512, lambda: strands(308)), 'poplar': (1536, 1024, 512, 512, lambda: U.veil(309, {'aspen': .55, 'locust': .45}, 112, 27, 24, 'ovate', .62, (60, 150), 14, .6)),
    'peach': (2048, 1024, 512, 512, lambda: S(310, {'peach': 1.}, 18, (200, 420), 13, 62, 17, 'lance', .10, 4, 2., (6, .8, .12))), 'peachF': (2560, 1024, 512, 512, lambda: peachy(311)), 'vitex': (3072, 1024, 512, 512, lambda: vitex(312)), 'vitexB': (3584, 1024, 512, 512, lambda: vitex(313)),
    'jujube': (0, 1536, 512, 512, lambda: S(314, {'jujube': .97, 'berry red': .03}, 25, (200, 440), 15, 30, 18, 'oval', .085, 5, 1.6, (3, .8, .12))), 'sorghumA': (512, 1536, 512, 512, lambda: sorghum(315)), 'sorghumB': (1024, 1536, 512, 512, lambda: sorghum(316)), 'silver': (1536, 1536, 512, 512, lambda: silver(317)), 'hay': (2048, 1536, 512, 512, lambda: F.grass(318, {'summer': .30, 'grass': .25, 'straw': .45}, 170, heads=26)),
    'wild': (1024, 512, 512, 512, lambda: F.flowers(319, ('bell', 'fire', 'bell'))), 'hazel': (1536, 512, 512, 512, lambda: S(320, {'oak cn': .5, 'summer': .5}, 17, (190, 400), 11, 50, 42, 'oval', .11, 4, 1.8, (7, .85, .2))),
    'green': (2560, 1536, 512, 512, F.CELLS['green'][4]), 'flowerA': (3072, 1536, 512, 512, F.CELLS['flowerA'][4]),
}
def peachy(seed):
    """A branch of a peach tree with ripe fruit."""
    c = S(seed, {'peach': 1.}, 17, (200, 420), 12, 60, 17, 'lance', .10, 4, 2., (6, .8, .12)); R = c.R
    for _ in range(15):
        for t in range(40):
            x, y = R.uniform(90, 420), R.uniform(60, 400)
            if c.A[int(y), int(x)] > .9: break
        c.leaf(x, y, R.uniform(1.2, 1.9), 25, 25, 'oval', 'peach fruit', R.uniform(.2, .95), tuple(R.normal(0, .15, 2)), 0, .1, -.6, (0, 0, 0), .01, .15, dark=R.uniform(.7, 1.05), ao=.55, blur=4)
    return c
def do(n): (F.CELLS[n] if n in ('boughD', 'moss', 'green', 'flowerA') else CELLS[n])[4]().save(('' if n in ('boughD', 'moss', 'green', 'flowerA') else 'cn_') + n)
name = lambda k: os.path.join(F.TMP, ('' if k in ('boughD', 'moss', 'green', 'flowerA') else 'cn_') + k + '.npz')
def pack():
    c = np.zeros((2048, 4096, 4), np.uint8); n = np.full((2048, 4096, 3), (128, 128, 0), np.uint8)
    for k, (x, y, w, h, _) in CELLS.items(): z = np.load(name(k)); c[y:y + h, x:x + w, :3] = z['c'][..., :3]; c[y:y + h, x:x + w, 3] = z['a']; n[y:y + h, x:x + w] = z['n']
    Image.fromarray(c).save(os.path.join(J.T, 'hills.webp'), quality=88, exact=True, method=5); Image.fromarray(n).save(os.path.join(J.T, 'hills_n.webp'), quality=86, method=5); print('packed', *(os.path.getsize(os.path.join(J.T, f)) // 1024 for f in ('hills.webp', 'hills_n.webp')), 'kB')
if __name__ == '__main__':
    av = sys.argv[1:]
    if av and av[0] == 'pack': pack(); sys.exit()
    todo = av or [k for k in CELLS if not os.path.exists(name(k))]
    with Pool(4) as pool: pool.map(do, todo, chunksize=1)
    pack()
