"""Paints the leaves of the Apuan Alps in April: olive, sweet chestnut in its first leaves, cypress, sea pine, broom in flower, tree heath, poppies in the grass.
Same brushes as forest.py, hills.py and oasis.py.   python tools/gen/apuan.py [cell ...]   then packs apuan.webp + apuan_n.webp (4096 x 2048)."""
import sys, os, numpy as np
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jungle as J, forest as F, hills as H, oasis as O
from jungle import Cell, C3, PAL, fit
pi, up = np.pi, -np.pi / 2; S = F.spray
PAL.update({'chestnut new': (C3(.070, .130, .014), C3(.205, .300, .042), C3(.33, .43, .10)), 'chestnut': (C3(.040, .098, .012), C3(.118, .205, .030), C3(.21, .31, .07)), 'broom green': (C3(.030, .075, .018), C3(.095, .165, .045), C3(.17, .25, .08)), 'broom': (C3(.48, .33, .010), C3(.90, .72, .030), C3(.86, .66, .08)), 'heath': (C3(.030, .066, .018), C3(.090, .140, .040), C3(.15, .20, .07)), 'heath bell': (C3(.42, .36, .36), C3(.82, .76, .74), C3(.7, .62, .6)), 'poppy red': (C3(.36, .020, .008), C3(.80, .070, .020), C3(.7, .10, .04)), 'stone pine': (C3(.026, .062, .020), C3(.085, .150, .046), C3(.16, .22, .08))})
def broom(seed, n=34):
    """Broom: a sheaf of thin green rods, yellow flowers all along the ends."""
    c = Cell(512, 512, seed); R = c.R
    for i in range(n):
        z = i / n; o = ((i * 11) % n) - n / 2; P = F.bend(256 + o * 2.4, 510, up + o * .030 + R.normal(0, .04), R.uniform(300, 480) * (1 - .010 * abs(o)), np.sign(o) * R.uniform(-.05, .28), 11, .03, R); c.stem(P, 2.0, .9, 'broom green', .3 + .5 * z, .2)
        for k in range(26):
            u = (.34 + .66 * R.random()) * (len(P) - 1.01); m = int(u); q = P[m] + (P[m + 1] - P[m]) * (u - m); s = 1 if k % 2 else -1; pal = 'broom' if R.random() < .16 + 1.0 * (u / len(P)) ** 2 else 'broom green'; big = pal == 'broom'; c.leaf(q[0], q[1], up + o * .03 + s * R.uniform(.3, .9), R.uniform(15, 23) if big else R.uniform(12, 20), 11 if big else 4.5, 'oval' if big else 'lance', pal, R.uniform(.25, 1.), tuple(R.normal(0, .3, 2)), 0, .2, .3, (0, 0, 0), .04, .9, dark=.55 + .5 * z, ao=.3, blur=2)
    return fit(c, 5)
def heath(seed, n=26):
    """Tree heath, taller than a man: brushes of tiny needles with clouds of small white bells."""
    c = Cell(512, 512, seed); R = c.R
    for i in range(n):
        z = i / n; o = ((i * 7) % n) - n / 2; P = F.bend(256 + o * 4, 510, up + o * .040 + R.normal(0, .05), R.uniform(260, 470) * (1 - .012 * abs(o)), np.sign(o) * R.uniform(-.05, .3), 9, .05, R); c.stem(P, 2.2, .9, 'deadwood', .3, .2)
        for k in range(120): u = (.15 + .85 * R.random()) * (len(P) - 1.01); m = int(u); q = P[m] + (P[m + 1] - P[m]) * (u - m) + R.normal(0, 5, 2); bell = R.random() < 1.1 * (u / len(P)) ** 2.5; c.leaf(q[0], q[1], up + R.normal(0, .8), 7 if bell else R.uniform(9, 16), 5.5 if bell else 2.6, 'oval' if bell else 'pin', 'heath bell' if bell else 'heath', R.uniform(.15, 1.), (0, 0), 0, .2, .3, (0, 0, 0), .02, .7, dark=.5 + .55 * z, ao=.25, blur=2)
    return fit(c, 5)
def poppies(seed):
    """A handful of poppies in long grass."""
    c = F.grass(seed, {'summer': .55, 'grass': .45}, 90, 70, 250, (4, 8)); R = c.R
    for i in range(9):
        x = 256 + R.normal(0, 95); P = F.bend(x, 508, up + (x - 256) / 900 + R.normal(0, .05), R.uniform(230, 390), R.normal(0, .15), 8, .02, R); c.stem(P, 1.6, 1.1, 'grass', .6, .2); e = P[-1]; k = R.uniform(17, 24)
        for m in range(5): b = R.uniform(0, 6.28) if m == 4 else m * pi / 2 + .4; c.leaf(e[0], e[1], b, k, k * 1.25, 'oval', 'poppy red', R.uniform(.35, 1.), tuple(R.normal(0, .3, 2)), 0, .3, .5, (0, 0, 0), .03, .8, dark=R.uniform(.8, 1.05), ao=.2, blur=2)
        c.leaf(e[0] - 4, e[1], 0, 8, 7, 'oval', 'deadwood', .05, (0, 0), 0, 0, .2, (0, 0, 0), .01, .2, dark=.4, ao=.1, blur=1)
    return fit(c, 5)
same = {k: F.CELLS[k] for k in ('boughD', 'moss', 'green', 'flowerA', 'ivy')}
CELLS = {**same,
    'ivy': (0, 0, 1024, 512, lambda: J.climber(301)), 'chestA': (1024, 0, 512, 512, lambda: S(701, {'chestnut new': .75, 'chestnut': .25}, 13, (190, 400), 9, 96, 30, 'lance', .135, 4, 2.4, (15, .9, .10))), 'chestB': (1536, 0, 512, 512, lambda: S(702, {'chestnut new': .6, 'chestnut': .4}, 14, (200, 410), 10, 90, 29, 'lance', .125, 4, 2.4, (15, .9, .10))),
    'pineA': (3072, 512, 512, 512, lambda: H.cpine(703, 14, 62)), 'pineB': (3584, 512, 512, 512, lambda: H.cpine(704, 12, 66)), 'cypress': (0, 1024, 512, 512, lambda: H.cypress(705)), 'oliveA': (512, 1024, 512, 512, O.CELLS['oliveA'][4]), 'oliveB': (1024, 1024, 512, 512, O.CELLS['oliveB'][4]), 'broom': (1536, 1024, 512, 512, lambda: broom(706)), 'broomB': (2048, 1024, 512, 512, lambda: broom(707, 28)), 'heath': (2560, 1024, 512, 512, lambda: heath(708)), 'weep': (3072, 1024, 512, 512, lambda: H.strands(709)),
    'oak': (3584, 1024, 512, 512, lambda: S(710, {'oak cn': .6, 'oak light': .4}, 15, (200, 410), 11, 56, 30, 'ovate', .125, 4, 2.2, (8, .85, .2))), 'hay': (0, 1536, 512, 512, lambda: F.grass(711, {'summer': .55, 'grass': .30, 'straw': .15}, 170, heads=26)), 'poppy': (512, 1536, 512, 512, lambda: poppies(712)), 'poppyB': (1024, 1536, 512, 512, lambda: poppies(713)), 'wild': (1536, 1536, 512, 512, lambda: F.flowers(714, ('bell', 'bell', 'fire'))),
    'green': (2560, 1536, 512, 512, F.CELLS['green'][4]), 'flowerA': (3072, 1536, 512, 512, F.CELLS['flowerA'][4]),
}
OLD = ('boughD', 'moss', 'green', 'flowerA')
def do(n): (F.CELLS[n] if n in OLD else CELLS[n])[4]().save(('' if n in OLD else 'ap_') + n)
name = lambda k: os.path.join(F.TMP, ('' if k in OLD else 'ap_') + k + '.npz')
def pack():
    c = np.zeros((2048, 4096, 4), np.uint8); n = np.full((2048, 4096, 3), (128, 128, 0), np.uint8)
    for k, (x, y, w, h, _) in CELLS.items(): z = np.load(name(k)); c[y:y + h, x:x + w, :3] = z['c'][..., :3]; c[y:y + h, x:x + w, 3] = z['a']; n[y:y + h, x:x + w] = z['n']
    Image.fromarray(c).save(os.path.join(J.T, 'apuan.webp'), quality=88, exact=True, method=5); Image.fromarray(n).save(os.path.join(J.T, 'apuan_n.webp'), quality=86, method=5); print('packed', *(os.path.getsize(os.path.join(J.T, f)) // 1024 for f in ('apuan.webp', 'apuan_n.webp')), 'KB')
if __name__ == '__main__':
    av = sys.argv[1:]
    if av and av[0] == 'pack': pack(); sys.exit()
    todo = av or [k for k in CELLS if not os.path.exists(name(k))]
    with Pool(3) as pool: pool.map(do, todo, chunksize=1)
    pack()
