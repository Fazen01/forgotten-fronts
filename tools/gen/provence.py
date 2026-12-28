"""Paints the leaves of Provence in August: vines with ripe grapes, lavender, olive, cypress, sea pine, evergreen oak, dry broom, tree heath.
Same brushes as forest.py, hills.py, oasis.py and apuan.py.   python tools/gen/provence.py [cell ...]   then packs provence.webp + provence_n.webp (4096 x 2048)."""
import sys, os, numpy as np
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jungle as J, forest as F, hills as H, apuan as A
from jungle import Cell, C3, PAL, fit
pi, up = np.pi, -np.pi / 2
PAL.update({'vine': (C3(.036, .088, .012), C3(.105, .205, .026), C3(.21, .33, .07)), 'vine light': (C3(.080, .150, .016), C3(.215, .315, .045), C3(.34, .44, .11)), 'vine red': (C3(.12, .060, .012), C3(.30, .150, .035), C3(.42, .27, .08)), 'grape': (C3(.010, .008, .022), C3(.040, .025, .075), C3(.12, .09, .18)),
    'lav stalk': (C3(.085, .110, .058), C3(.205, .250, .130), C3(.33, .38, .22)), 'lavender': (C3(.060, .040, .150), C3(.190, .135, .390), C3(.36, .28, .60))})
def vine(seed, n=9, hang=3):
    """The shoots of a vine: broad leaves with three lobes, set left and right, and a few dark bunches of grapes."""
    c = Cell(512, 512, seed); R = c.R; G = []
    for i in range(n):
        o = i - (n - 1) / 2; P = F.bend(256 + o * 26, 510, up + o * .085 + R.normal(0, .07), R.uniform(250, 430) * (1 - .06 * abs(o)), np.sign(o) * R.uniform(-.1, .55), 11, .06, R); c.stem(P, 2.6, 1.0, 'deadwood', .45, .2)
        for k in range(13): u = (.06 + .92 * k / 12) * (len(P) - 1.01); m = int(u); q = P[m] + (P[m + 1] - P[m]) * (u - m); G.append((R.random() + .25 * k / 12, q, (1 if k % 2 else -1), k / 12))
    for i in range(hang):  # behind the front leaves
        x, y = 256 + (i - (hang - 1) / 2) * 120 + R.normal(0, 18), R.uniform(250, 330)
        for k in range(46): t = k / 46; w = 30 * (1 - t) ** .7; c.leaf(x + R.uniform(-w, w), y + 92 * t, R.uniform(0, 6.28), 15, 15, 'oval', 'grape', R.uniform(.2, 1.), tuple(R.normal(0, .3, 2)), 0, .1, .7, (0, 0, 0), .02, .3, ao=.3, blur=1)
    for z, q, side, t in sorted(G, key=lambda g: g[0]):
        a = up + side * R.uniform(.5, 1.5); L = R.uniform(34, 50) * (1.08 - .38 * t); e = q + np.array([np.cos(a), np.sin(a)]) * L * .45; pal = 'vine red' if R.random() < .05 else 'vine light' if R.random() < .16 + .45 * t else 'vine'; col = R.uniform(.15, .95); tl = tuple(R.normal(0, .34, 2)); d = R.uniform(.78, 1.08)
        for s, k in ((-1.15, .66), (1.15, .66), (-.55, .9), (.55, .9), (0, 1.)): c.leaf(e[0], e[1], a + s, L * k, L * .62 * k, 'ovate', pal, col, tl, s * .1, .3, .3, (4, .8, .22), .05, .85, dark=d, ao=.4, blur=2)
    return fit(c, 5)
def lavender(seed, n=62):
    """A bush of lavender in flower: a grey-green cushion below, a sheaf of thin stalks with violet ears above it."""
    c = F.grass(seed, {'lav stalk': 1.}, 95, 90, 210, (3, 6)); R = c.R
    for i in range(n):
        z = i / n; o = ((i * 17) % n) - n / 2; P = F.bend(256 + o * 2.0, 510, up + o * .019 + R.normal(0, .04), R.uniform(330, 470) * (1 - .006 * abs(o)), np.sign(o) * R.uniform(-.03, .22), 9, .02, R); c.stem(P, 1.5, .9, 'lav stalk', .4 + .5 * z, .2); e, b = P[-1], P[-3]; a = np.arctan2(*(e - b)[::-1])
        for k in range(20): u = k / 19; q = b + (e - b) * (u * 1.12 - .02); s = 1 if k % 2 else -1; c.leaf(q[0], q[1], a + s * R.uniform(.5, 1.2), R.uniform(7, 12), R.uniform(5, 8), 'oval', 'lavender', R.uniform(.1, 1.), tuple(R.normal(0, .4, 2)), 0, .1, .5, (0, 0, 0), .02, .7, dark=R.uniform(.8, 1.15), ao=.25, blur=1)
    return fit(c, 5)
C = A.CELLS; OWN = ('vine', 'vineB', 'lav', 'lavB', 'hay')
CELLS = {**{k: v for k, v in C.items() if k not in ('chestA', 'chestB', 'poppy', 'poppyB')},
    'vine': (1024, 0, 512, 512, lambda: vine(801)), 'vineB': (1536, 0, 512, 512, lambda: vine(802, 8, 4)), 'lav': (512, 1536, 512, 512, lambda: lavender(803)), 'lavB': (1024, 1536, 512, 512, lambda: lavender(804, 54)),
    'hay': (0, 1536, 512, 512, lambda: F.grass(805, {'summer': .20, 'grass': .10, 'straw': .70}, 170, heads=30)),
}
assert not set(v[:2] for k, v in C.items() if k in CELLS and k not in OWN) & set(CELLS[k][:2] for k in OWN)
def name(k): return os.path.join(F.TMP, 'pr_' + k + '.npz') if k in OWN else A.name(k)
def do(n): (CELLS[n][4]().save('pr_' + n) if n in OWN else A.do(n))
def pack():
    c = np.zeros((2048, 4096, 4), np.uint8); n = np.full((2048, 4096, 3), (128, 128, 0), np.uint8)
    for k, (x, y, w, h, _) in CELLS.items(): z = np.load(name(k)); c[y:y + h, x:x + w, :3] = z['c'][..., :3]; c[y:y + h, x:x + w, 3] = z['a']; n[y:y + h, x:x + w] = z['n']
    Image.fromarray(c).save(os.path.join(J.T, 'provence.webp'), quality=88, exact=True, method=5); Image.fromarray(n).save(os.path.join(J.T, 'provence_n.webp'), quality=86, method=5); print('packed', *(os.path.getsize(os.path.join(J.T, f)) // 1024 for f in ('provence.webp', 'provence_n.webp')), 'KB')
if __name__ == '__main__':
    av = sys.argv[1:]
    if av and av[0] == 'pack': pack(); sys.exit()
    todo = av or [k for k in CELLS if not os.path.exists(name(k))]
    with Pool(2) as pool: pool.map(do, todo, chunksize=1)
    pack()
