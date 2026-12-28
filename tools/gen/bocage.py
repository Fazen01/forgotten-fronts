"""Paints the leaves of the Norman hedge country in July: oaks and ashes, hazel and hawthorn on the banks with brambles in flower between them, apple trees with small green apples, nettles, ferns, meadow flowers.
Same brushes as forest.py, summer.py and polder.py.   python tools/gen/bocage.py [cell ...]   then packs bocage.webp + bocage_n.webp (4096 x 2048)."""
import sys, os, numpy as np
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jungle as J, forest as F, summer as U, polder as O
from jungle import Cell, C3, PAL, fit
pi, up = np.pi, -np.pi / 2
PAL.update({
    'oak july': (C3(.034, .080, .012), C3(.108, .190, .030), C3(.20, .30, .08)), 'ash july': (C3(.050, .105, .020), C3(.150, .250, .052), C3(.26, .36, .11)), 'hazel': (C3(.042, .100, .014), C3(.130, .230, .036), C3(.24, .35, .09)), 'haw': (C3(.030, .078, .014), C3(.095, .175, .032), C3(.18, .28, .08)),
    'apple leaf': (C3(.048, .098, .024), C3(.150, .232, .062), C3(.26, .34, .12)), 'apple': (C3(.130, .170, .030), C3(.360, .400, .090), C3(.42, .44, .15)), 'apple blush': (C3(.200, .090, .030), C3(.520, .230, .080), C3(.5, .28, .12)),
    'bramble': (C3(.036, .078, .020), C3(.112, .180, .050), C3(.20, .28, .10)), 'bramble bloom': (C3(.44, .38, .40), C3(.84, .77, .79), C3(.8, .72, .74)), 'poplar july': (C3(.050, .098, .022), C3(.155, .238, .058), C3(.27, .36, .12)), 'nettle': (C3(.026, .072, .018), C3(.085, .165, .042), C3(.17, .27, .09)),
})
S, V = F.spray, U.veil
def fruiting(seed, stems=13, L=(210, 420), fan=.135):
    """The end of an apple branch: oval leaves in bunches, and small apples that hang between them."""
    c = Cell(512, 512, seed); R = c.R; jobs = []
    for i in range(stems):
        o = i - (stems - 1) / 2; P = F.bend(256 + o * 4, 509, up + o * fan + R.normal(0, .07), R.uniform(*L) * (1 - .035 * abs(o)), np.sign(o) * R.uniform(0, .4), 9, .07, R); c.stem(P, 2.6, 1.1, 'deadwood', .35, .2); z = R.random()
        for j in range(2, 10):
            q = P[min(j, len(P) - 1)]
            for k in range(4): jobs.append((z + .3 * R.random(), 'leaf', q + R.normal(0, 9, 2), up + o * fan + (1 if (j + k) % 2 else -1) * R.uniform(.2, 1.5)))
            if R.random() < .20: jobs.append((z + .3 * R.random(), 'apple', q + R.normal(0, 10, 2), 0))
    for z, k, p, a in sorted(jobs, key=lambda q: q[0]):
        d = .56 + .40 * min(1.2, z)
        if not (38 < p[0] < 474 and p[1] > 36): continue
        if k == 'leaf': c.leaf(p[0], p[1], a, R.uniform(38, 56), R.uniform(21, 29), 'oval', 'apple leaf', R.uniform(.2, .95), tuple(R.normal(0, .35, 2)), 0, .3, .3, (6, .85, .16), .05, .92, dark=d, ao=.35, blur=3)
        else: c.leaf(p[0], p[1], 0, 25, 24, 'oval', 'apple' if R.random() < .62 else 'apple blush', R.uniform(.5, .95), (0, 0), 0, .1, .8, (0, 0, 0), .01, .2, dark=d * 1.02, ao=.35, blur=3)
    return fit(c, 6)
def briar(seed):
    """Brambles: arching canes with leaves in threes and pale flowers."""
    c = Cell(512, 512, seed); R = c.R; jobs = []
    for i in range(15):
        o = i - 7; P = F.bend(256 + o * 9, 509, up + o * .12 + R.normal(0, .08), R.uniform(260, 460) * (1 - .03 * abs(o)), np.sign(o or 1) * R.uniform(.2, .9), 10, .05, R); c.stem(P, 2.2, 1.0, 'bark red', .5, .2); z = R.random()
        for j in range(1, 10):
            q = P[min(j, len(P) - 1)]; a = up + o * .12 + (1 if j % 2 else -1) * R.uniform(.5, 1.2)
            for k in (-.75, 0, .75): jobs.append((z + .25 * R.random(), 'leaf', q + 14 * np.array([np.cos(a), np.sin(a)]), a + k))
            if j > 6 and R.random() < .42: jobs.append((z + .4, 'bloom', q + R.normal(0, 7, 2), 0))
    for z, k, p, a in sorted(jobs, key=lambda q: q[0]):
        d = .52 + .42 * min(1.2, z)
        if not (34 < p[0] < 478 and p[1] > 34): continue
        if k == 'leaf': c.leaf(p[0], p[1], a, R.uniform(36, 50), R.uniform(23, 31), 'ovate', 'bramble', R.uniform(.2, .95), tuple(R.normal(0, .35, 2)), 0, .3, .3, (6, .8, .22), .10, .9, dark=d, ao=.35, blur=3)
        else: [c.leaf(p[0], p[1], m * 2 * pi / 5, 12, 10, 'oval', 'bramble bloom', R.uniform(.5, 1.), (0, 0), 0, .1, .4, (0, 0, 0), .01, .85, dark=d * 1.05, ao=.15, blur=2) for m in range(5)]
    return fit(c, 6)
def nettles(seed):
    c = Cell(512, 512, seed); R = c.R
    for i in range(19):
        z = i / 19; o = ((i * 7) % 19) - 9; P = F.bend(256 + o * 15, 510, up + o * .025 + R.normal(0, .04), R.uniform(300, 480) * (1 - .02 * abs(o)), 0, 11, .02, R); c.stem(P, 2.4, 1.0, 'nettle', .5 + .3 * z, .2)
        for j in range(1, 11):
            for s in (-1, 1): c.leaf(P[j][0], P[j][1], up + s * R.uniform(.9, 1.5), 50 * (1.1 - j * .06), 23 * (1.1 - j * .06), 'ovate', 'nettle', R.uniform(.2, .95), tuple(R.normal(0, .3, 2)), s * .3, .3, .3, (5, .85, .2), .12, .9, dark=.5 + .5 * z, ao=.35, blur=3)
    return fit(c, 6)
keep = ('boughD', 'moss', 'green', 'flowerA'); mix = {'hazel': .62, 'haw': .38}
CELLS = {**{k: F.CELLS[k] for k in keep}, 'green': (2560, 1536, 512, 512, F.CELLS['green'][4]), 'flowerA': (3072, 1536, 512, 512, F.CELLS['flowerA'][4]),
    'ivy': (0, 0, 1024, 512, lambda: J.climber(701)), 'fernG': (3072, 0, 1024, 512, U.CELLS['fernG'][4]),
    'oakA': (1024, 0, 512, 512, lambda: V(702, {'oak july': .85, 'summer': .15}, 112, 25, 20, 'oval', .64, (60, 150), 15, .62)), 'oakB': (1536, 0, 512, 512, lambda: S(703, {'oak july': .8, 'summer': .2}, 15, (190, 400), 12, 48, 32, 'oval', .13, 4, 2.2, (8, .85, .20))),
    'ashA': (0, 1024, 512, 512, lambda: V(704, {'ash july': 1.}, 116, 27, 13, 'ovate', .62, (60, 150), 13, .62)), 'ashB': (512, 1024, 512, 512, lambda: S(705, {'ash july': 1.}, 15, (190, 410), 15, 44, 19, 'ovate', .13, 4, 2., (6, .85, .16))),
    'poplar': (1024, 1024, 512, 512, lambda: V(706, {'poplar july': 1.}, 108, 25, 23, 'ovate', .60, (60, 150), 14, .58)), 'poplarB': (1536, 1024, 512, 512, lambda: V(707, {'poplar july': .85, 'summer': .15}, 96, 25, 22, 'ovate', .64, (70, 170), 15, .6)),
    'appleA': (2048, 1024, 512, 512, lambda: fruiting(708)), 'appleB': (2560, 1024, 512, 512, lambda: fruiting(709, 11, (230, 440))),
    'hedgeA': (3072, 1024, 512, 512, lambda: S(710, mix, 17, (190, 400), 12, 50, 35, 'ovate', .13, 4, 2.2, (8, .85, .20))), 'hedgeB': (3584, 1024, 512, 512, lambda: S(711, {'haw': .6, 'hazel': .25, 'oak july': .15}, 17, (190, 400), 13, 42, 29, 'ovate', .13, 4, 2.2, (6, .85, .20))),
    'whips': (0, 1536, 512, 512, lambda: S(712, {'hazel': .7, 'ash july': .3}, 12, (260, 440), 11, 46, 31, 'ovate', .09, 6, 2.4, (8, .85, .2))), 'briar': (512, 1536, 512, 512, lambda: briar(713)), 'nettle': (1024, 1536, 512, 512, lambda: nettles(714)), 'grass': (1536, 1536, 512, 512, lambda: F.grass(715, {'summer': .55, 'grass': .30, 'straw': .15}, 190, 170, 450, (5, 9), 10)),
    'wild': (1024, 512, 512, 512, lambda: F.flowers(716, ('daisy', 'butter', 'daisy'))), 'thorn': (1536, 512, 512, 512, lambda: S(717, {'haw': .8, 'hazel': .2}, 22, (190, 420), 14, 29, 22, 'ovate', .10, 5, 1.8, (3, .8, .16))), 'thornB': (2048, 512, 512, 512, lambda: S(718, {'haw': .5, 'hazel': .5}, 20, (190, 420), 13, 33, 24, 'ovate', .10, 5, 1.8, (4, .8, .16))),
}
own = lambda k: k not in keep
name = lambda k: os.path.join(F.TMP, ('bo_' if own(k) else '') + k + '.npz')
def do(n): CELLS[n][4]().save(('bo_' if own(n) else '') + n)
def pack():
    c = np.zeros((2048, 4096, 4), np.uint8); n = np.full((2048, 4096, 3), (128, 128, 0), np.uint8)
    for k, (x, y, w, h, _) in CELLS.items(): z = np.load(name(k)); c[y:y + h, x:x + w, :3] = z['c'][..., :3]; c[y:y + h, x:x + w, 3] = z['a']; n[y:y + h, x:x + w] = z['n']
    Image.fromarray(c).save(os.path.join(J.T, 'bocage.webp'), quality=88, exact=True, method=5); Image.fromarray(n).save(os.path.join(J.T, 'bocage_n.webp'), quality=86, method=5); print('packed', *(os.path.getsize(os.path.join(J.T, f)) // 1024 for f in ('bocage.webp', 'bocage_n.webp')), 'kB')
if __name__ == '__main__':
    av = sys.argv[1:]
    if av and av[0] == 'pack': pack(); sys.exit()
    todo = av or [k for k in CELLS if not os.path.exists(name(k))]
    with Pool(4) as pool: pool.map(do, todo, chunksize=1)
    pack()
