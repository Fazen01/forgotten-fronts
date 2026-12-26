"""Paints the leaves of the Finnish summer forest: spruce, pine, birch, aspen, alder, willow, blueberry, lingonberry, ferns, flowers.
Same brushes as forest.py; what is the same there (needles, birch, juniper, flowers) is taken over.
python tools/gen/summer.py [cell ...]   without names: everything that is missing, then packs summer.webp + summer_n.webp (4096 x 2048)."""
import sys, os, numpy as np
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jungle as J, forest as F
from jungle import Cell, C3, PAL, fit, fern
pi, up = np.pi, -np.pi / 2
PAL.update({
    'aspen': (C3(.044, .100, .026), C3(.125, .215, .056), C3(.24, .32, .13)), 'alder': (C3(.022, .066, .014), C3(.060, .138, .026), C3(.14, .23, .07)), 'willow': (C3(.052, .092, .036), C3(.150, .205, .090), C3(.23, .28, .14)), 'rowan': (C3(.034, .086, .018), C3(.092, .176, .034), C3(.18, .27, .08)),
    'blueberry': (C3(.044, .098, .018), C3(.120, .200, .040), C3(.21, .29, .09)), 'lingon': (C3(.018, .056, .014), C3(.052, .118, .026), C3(.10, .17, .05)), 'green bracken': (C3(.044, .100, .016), C3(.118, .205, .034), C3(.14, .17, .05)), 'heath': (C3(.050, .050, .026), C3(.120, .112, .052), C3(.17, .15, .08)), 'birch leaf': (C3(.040, .098, .014), C3(.108, .205, .030), C3(.20, .30, .08)),
})
def rowan(seed):
    """Rowan: feathered leaves on upright shoots."""
    c = Cell(512, 512, seed); R = c.R; jobs = []
    for i in range(8):
        o = i - 3.5; P = F.bend(256 + o * 5, 510, up + o * .17, R.uniform(280, 400), np.sign(o) * R.uniform(.1, .5), 8, .05, R); jobs.append((-1., None, P))
        for j in range(3, 9): jobs.append((R.random(), P[j], up + o * .17 + (1 if j % 2 else -1) * R.uniform(.5, 1.25)))
    for z, p, a in sorted(jobs, key=lambda q: q[0]):
        if p is None: c.stem(a, 2.6, 1.3, 'deadwood', .5, .2); continue
        L = R.uniform(105, 150); Q = F.bend(p[0], p[1], a, L, R.normal(0, .25), 6); c.stem(Q, 1.3, .8, 'green stem', .5, .1)
        for k in range(6):
            for s in (-1, 1): q = Q[1 + min(4, k * 5 // 6)] + (Q[2 + min(4, k * 5 // 6)] - Q[1 + min(4, k * 5 // 6)]) * ((k * 5 / 6) % 1); c.leaf(q[0], q[1], a + s * 1.05, 44 * R.uniform(.85, 1.1), 14, 'lance', 'rowan', R.uniform(.15, .85), tuple(R.normal(0, .25, 2)), 0, .3, .3, (6, .85, .16), .05, .9, dark=.5 + .55 * z, ao=.4, blur=3)
        c.leaf(Q[-1][0], Q[-1][1], a, 44, 14, 'lance', 'rowan', .6, (0, 0), 0, .3, .3, (6, .85, .16), .05, .9, dark=.5 + .55 * z, ao=.3, blur=3)
    return fit(c, 9)
def veil(seed, pal, n=128, L=20, W=15, prof='ovate', spread=.62, long=(80, 190), step=12, tight=.45, veins=(3, .8, .10)):
    """The end of a branch of a birch or an aspen: a cloud of small leaves on many fine twigs, open at the rim, nothing that looks like fingers."""
    c = Cell(512, 512, seed); R = c.R; G = []; ks, ws = list(pal), np.array(list(pal.values())); root = np.array([256., 508.])
    for i in range(7): o = (i - 3) / 3 * spread * .9; c.stem(F.bend(*root, up + o, R.uniform(250, 370), -o * .35, 8, .05, R), 2.2, .8, 'deadwood', .5, .2)
    for i in range(n):
        o = np.clip(R.normal(0, spread * .62), -spread * 1.5, spread * 1.5); f = R.uniform(.02, 1) ** .56; d = f * 385 * (1.06 - .26 * abs(o)); p = root + np.array([np.cos(up + o), np.sin(up + o)]) * d + R.normal(0, 9, 2); G.append((R.random(), p, up + o * tight + R.normal(0, .42), R.uniform(*long) * (1.12 - .42 * f), o))
    for z, p, a, l, o in sorted(G, key=lambda q: q[0]):
        P = F.bend(p[0], p[1], a, l, R.normal(0, .5), 7, .06, R); c.stem(P, 1.0, .6, 'deadwood', .45 + .3 * z, .2); m = max(3, int(l / step))
        for j in range(m): u = (j + .6) / m * 6.99; k = int(u); q = P[k] + (P[k + 1] - P[k]) * (u - k); sg = 1 if j % 2 else -1; b = a + sg * R.uniform(.45, 1.15); g = 1.05 - .35 * j / m; c.leaf(q[0], q[1], b, L * g * R.uniform(.85, 1.2), W * g * R.uniform(.7, 1.1), prof, str(R.choice(ks, p=ws / ws.sum())), R.uniform(.12, .9), tuple(R.normal(0, .4, 2)), 0, .3, .3, veins, .05, .95, brown=.4 if R.random() < .012 else 0., dark=.50 + .62 * z, ao=.4, blur=3)
    return fit(c, 8)
def heather(seed):
    """Heather, still without flowers: dark wiry shoots."""
    c = Cell(512, 512, seed); R = c.R
    for i in range(54): z = i / 54; x = 256 + R.normal(0, 46); a = up + (x - 256) / 95 + R.normal(0, .16); P = F.bend(256 + (x - 256) * .4, 510, a, min(R.uniform(210, 430), 236 / max(.05, abs(np.cos(a)))), R.normal(0, .3), 6, .08, R); F.needles(c, P, 11, 2.6, 3.0, 'heath' if R.random() < .55 else 'lingon', .5, .7, bare=.18, dark=.45 + .6 * z, tr=.3)
    return fit(c)
BI = {'birch leaf': .82, 'summer': .18}; AS = {'aspen': 1.}; AL = {'alder': .85, 'rowan': .15}; WI = {'willow': 1.}
S = F.spray; same = {k: F.CELLS[k] for k in ('boughA', 'boughB', 'boughD', 'fern', 'moss', 'pineA', 'pineB', 'leader', 'juniper', 'green', 'flowerA', 'flowerB', 'bare')}
CELLS = {**same,
    'fernG': (3072, 0, 1024, 512, lambda: fern(1024, 512, 74, 19, 21, 'green bracken', L0=1.0, open_=1.25, lace=.15)),
    'alderF': (1024, 512, 1024, 512, lambda: F.beech(75, AL, n=14, full=.90, LL=52, LW=40)), 'birchF': (2048, 512, 1024, 512, lambda: F.beech(76, BI, n=19, full=.84, LL=36, LW=26)),
    'birchA': (0, 1024, 512, 512, lambda: veil(77, BI)), 'birchB': (512, 1024, 512, 512, lambda: veil(78, BI, 104, 21, 15, long=(110, 240), spread=.5, tight=.3)),
    'aspenA': (1024, 1024, 512, 512, lambda: veil(79, AS, 118, 23, 21, 'oval', .66, (60, 140), 13, .7)), 'alderA': (1536, 1024, 512, 512, lambda: S(80, AL, 19, (190, 400), 12, 42, 34, 'oval', .10, 4, 1.8, (6, .85, .2))), 'willowA': (2048, 1024, 512, 512, lambda: S(81, WI, 21, (220, 430), 15, 58, 13, 'lance', .092, 4, 1.4, (0, 0, 0))),
    'blueberry': (2560, 1024, 512, 512, lambda: S(82, {'blueberry': .9, 'berry': .1}, 27, (200, 430), 13, 30, 19, 'oval', .085, 5, 1.5, (4, .8, .14), brown=.03)), 'rowan': (3072, 1024, 512, 512, lambda: rowan(83)), 'hay': (3584, 1024, 512, 512, lambda: F.grass(84, {'summer': .40, 'grass': .34, 'straw': .26}, 170, heads=20)),
    'lingon': (1024, 1536, 512, 512, lambda: S(85, {'lingon': 1.}, 25, (170, 380), 12, 28, 18, 'oval', .09, 5, 1.6, (3, .8, .10), brown=.02)), 'heather': (1536, 1536, 512, 512, lambda: heather(86)),
}
def do(n): (F.CELLS[n] if n in same else CELLS[n])[4]().save(n)
def pack():
    c = np.zeros((2048, 4096, 4), np.uint8); n = np.full((2048, 4096, 3), (128, 128, 0), np.uint8)
    for k, (x, y, w, h, _) in CELLS.items(): z = dict(np.load(os.path.join(F.TMP, k + '.npz'))); z['c'] = np.clip(z['c'][..., :3] * np.array([1.12, 1.0, .74]), 0, 255).astype(np.uint8) if k == 'juniper' else z['c']; c[y:y + h, x:x + w, :3] = z['c']; c[y:y + h, x:x + w, 3] = z['a']; n[y:y + h, x:x + w] = z['n']
    Image.fromarray(c).save(os.path.join(J.T, 'summer.webp'), quality=88, exact=True, method=5); Image.fromarray(n).save(os.path.join(J.T, 'summer_n.webp'), quality=86, method=5); print('packed', *(os.path.getsize(os.path.join(J.T, f)) // 1024 for f in ('summer.webp', 'summer_n.webp')), 'kB')
if __name__ == '__main__':
    av = sys.argv[1:]
    if av and av[0] == 'look': J.look(av[2:], av[1], k=float(os.environ.get('K', 1))); sys.exit()
    if av and av[0] == 'pack': pack(); sys.exit()
    with Pool(4) as pool: pool.map(do, av or [k for k in CELLS if not os.path.exists(os.path.join(F.TMP, k + '.npz'))], chunksize=1)
    if not av: pack()
