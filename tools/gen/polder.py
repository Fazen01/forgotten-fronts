"""Paints the leaves of Holland in April: poplars and pollard willows in their first green, pears and cherries in blossom, clipped beech hedges that still hold their copper leaves, pines and marram grass of the dunes, reeds of last year, tulips.
Same brushes as forest.py, summer.py and hills.py.   python tools/gen/polder.py [cell ...]   then packs polder.webp + polder_n.webp (4096 x 2048) and tulips.webp (1024 x 512: white petals, the ground says what colour they are)."""
import sys, os, numpy as np
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jungle as J, forest as F, summer as U, hills as H
from jungle import Cell, C3, PAL, fit
pi, up = np.pi, -np.pi / 2
PAL.update({
    'poplar new': (C3(.090, .110, .018), C3(.235, .275, .050), C3(.34, .37, .10)), 'poplar bronze': (C3(.120, .088, .024), C3(.290, .220, .070), C3(.36, .29, .10)), 'willow new': (C3(.090, .135, .028), C3(.240, .310, .075), C3(.35, .42, .13)), 'elm new': (C3(.075, .125, .016), C3(.205, .285, .042), C3(.32, .40, .10)),
    'pear leaf': (C3(.070, .125, .022), C3(.190, .270, .055), C3(.30, .38, .11)), 'cherry leaf': (C3(.120, .070, .026), C3(.260, .165, .060), C3(.36, .22, .09)), 'blossom': (C3(.44, .43, .42), C3(.86, .85, .81), C3(.80, .78, .70)), 'cherry bloom': (C3(.46, .23, .28), C3(.86, .58, .64), C3(.84, .54, .56)), 'bloom heart': (C3(.20, .22, .04), C3(.48, .46, .12), C3(.4, .4, .1)),
    'beech new': (C3(.060, .125, .012), C3(.180, .300, .036), C3(.31, .44, .09)), 'marram': (C3(.095, .115, .052), C3(.270, .290, .150), C3(.36, .38, .18)), 'reed old': (C3(.160, .118, .058), C3(.430, .345, .200), C3(.44, .36, .20)), 'reed plume': (C3(.120, .084, .056), C3(.330, .250, .180), C3(.4, .32, .22)),
    'tulip leaf': (C3(.050, .105, .050), C3(.150, .245, .115), C3(.22, .34, .12)), 'petal': (C3(.36, .36, .36), C3(.80, .80, .80), C3(.8, .8, .8)), 'daffodil': (C3(.42, .28, .010), C3(.86, .66, .040), C3(.8, .6, .08)), 'spring': (C3(.050, .115, .014), C3(.140, .255, .034), C3(.24, .37, .08)),
})
def blooming(seed, pal, leafpal, stems=13, size=15, per=5, leaves=.8, L=(210, 420), fan=.135):
    """The end of a branch in full blossom: bunches of flowers with five petals all along the twigs, a few young leaves between them."""
    c = Cell(512, 512, seed); R = c.R; jobs = []
    for i in range(stems):
        o = i - (stems - 1) / 2; P = F.bend(256 + o * 4, 509, up + o * fan + R.normal(0, .07), R.uniform(*L) * (1 - .035 * abs(o)), np.sign(o) * R.uniform(0, .4), 9, .07, R); c.stem(P, 2.6, 1.1, 'deadwood', .35, .2); z = R.random()
        for j in range(2, 10):
            q = P[min(j, len(P) - 1)]; R.random() < .82 and jobs.append((z + .3 * R.random(), 'bunch', q + R.normal(0, 7, 2), 0))
            if j > 3 and R.random() < .55: a = up + o * fan + (1 if j % 2 else -1) * R.uniform(.5, 1.1); Q = F.bend(q[0], q[1], a, R.uniform(50, 110), 0, 4, .06, R); c.stem(Q, 1.4, .8, 'deadwood', .4, .2); [jobs.append((z + .3 * R.random(), 'bunch', k + R.normal(0, 5, 2), 0)) for k in Q[1:]]
            if R.random() < leaves: jobs.append((z + .25 * R.random(), 'leaf', q, up + o * fan + (1 if j % 2 else -1) * R.uniform(.4, 1.3)))
    for z, k, p, a in sorted(jobs, key=lambda q: q[0]):
        d = .60 + .36 * min(1.2, z); p = np.asarray(p, float)
        if not (38 < p[0] < 474 and p[1] > 36): continue  # nothing is cut off at the edge
        if k == 'leaf': c.leaf(p[0], p[1], a, R.uniform(30, 48), R.uniform(15, 22), 'ovate', leafpal, R.uniform(.2, .95), tuple(R.normal(0, .35, 2)), 0, .3, .3, (5, .85, .15), .05, .95, dark=d, ao=.35, blur=3); continue
        for _ in range(per):
            x, y = p + R.normal(0, 13, 2); t = R.uniform(0, 6.28); s = size * R.uniform(.8, 1.15); sq = R.uniform(.55, 1.)
            for m in range(5): b = t + m * 2 * pi / 5; c.leaf(x, y, np.arctan2(np.sin(b) * sq, np.cos(b)), s * (1 if sq > .8 else .92), s * .86, 'oval', pal, R.uniform(.45, 1.), tuple(R.normal(0, .22, 2)), 0, .1, .4, (0, 0, 0), .01, .85, dark=d * R.uniform(.92, 1.06), ao=.18, blur=2)
            if sq > .7: c.leaf(x - 3, y, 0, 6, 5, 'oval', 'bloom heart', R.random(), (0, 0), 0, 0, .4, (0, 0, 0), .01, .2, dark=d, ao=.1, blur=1)
    return fit(c, 6)
def shoots(seed):
    """What a pollard willow has on its head in spring: straight yellow rods with small narrow leaves."""
    c = Cell(512, 512, seed); R = c.R
    for i in range(17):
        z = i / 17; o = (((i * 7) % 17) - 8); P = F.bend(256 + o * 5, 510, up + o * .062 + R.normal(0, .03), R.uniform(330, 490) * (1 - .018 * abs(o)), np.sign(o) * R.uniform(-.05, .2), 10, .03, R); c.stem(P, 2.3, .9, 'willow new' if R.random() < .4 else 'straw', .35 + .4 * z, .2)
        for k in range(34):
            u = (.10 + .90 * (k + R.random()) / 34) * (len(P) - 1.01); m = int(u); q = P[m] + (P[m + 1] - P[m]) * (u - m); s = 1 if k % 2 else -1; c.leaf(q[0], q[1], up + o * .06 + s * R.uniform(.3, .85), R.uniform(24, 42), 8.5, 'lance', 'willow new', R.uniform(.1, .95), tuple(R.normal(0, .3, 2)), s * R.uniform(-.1, .3), .3, .3, (0, 0, 0), .10, .95, dark=.55 + .5 * z, ao=.35, blur=3)
    return fit(c, 7)
def reeds(seed):
    """Reeds of last year: pale stalks, broken leaves, brown plumes, and the first green blades at the foot."""
    c = F.grass(seed, {'reed old': .75, 'spring': .25}, 90, 90, 300, (5, 9)); R = c.R
    for i in range(23):
        z = i / 23; x = 256 + R.normal(0, 62); a = up + (x - 256) / 900 + R.normal(0, .06); P = F.bend(x, 510, a, R.uniform(330, 480), np.sign(np.cos(a)) * R.uniform(0, .12), 9, .015, R); c.stem(P, 2.0, 1.1, 'reed old', .4 + .5 * z, .15); e = P[-1]
        for k in range(2, 8):
            if R.random() < .62: s = 1 if R.random() < .5 else -1; c.leaf(P[k][0], P[k][1], up + s * R.uniform(.35, .8), R.uniform(70, 130), 8, 'lance', 'reed old', R.random(), (R.normal(0, .3), 0), s * R.uniform(.1, .7), .3, .2, (0, 0, 0), .06, .9, dark=.55 + .45 * z, ao=.25, blur=2, stripe=1.)
        if i % 5 < 4: [c.leaf(e[0] + R.normal(0, 5) - np.cos(a) * 52 * u, e[1] - np.sin(a) * 52 * u, up + R.normal(.35, .4), R.uniform(12, 24), 3.4, 'lance', 'reed plume', R.random(), (0, 0), 0, .2, .2, (0, 0, 0), .01, .6, dark=.6 + .4 * z, ao=.12, blur=1) for u in np.linspace(0, 1, 34)]
    return fit(c, 5)
def tulip(c, x, y, a, H, z, size=1., green='tulip leaf', pal='petal'):
    """One tulip: two or three broad grey-green leaves, a stalk, a cup of petals."""
    R = c.R; d = .58 + .46 * z; P = F.bend(x, y, a, H, R.normal(0, .10), 6); c.stem(P, 2.3 * size, 1.8 * size, 'tulip leaf', .7, .2)
    for s in ((-1, 1, -1) if R.random() < .5 else (1, -1)): c.leaf(x + s * 1.5, y - 3, a + s * R.uniform(.22, .55), H * R.uniform(.52, .80), R.uniform(12, 19) * size, 'lance', green, R.uniform(.1, .95), (R.normal(0, .25), R.normal(0, .15)), s * R.uniform(.1, .55), .45, .3, (0, 0, 0), .05, .8, dark=d, ao=.35, blur=3, stripe=.7)
    e = P[-1]; b = a + R.normal(0, .12); L = R.uniform(38, 48) * size; W = L * .60
    for off, k, w in ((-.24, .55, .86), (.24, .55, .86), (-.40, .72, .72), (.40, .72, .72), (0, 1., .98)): c.leaf(e[0] + np.cos(b) * 2, e[1] + 6 * size, b + off * .55, L * (1.04 if abs(off) < .3 else .96), W * w, 'oval', pal, k * R.uniform(.82, 1.), (off * .8, 0), 0, .25, .5, (0, 0, 0), .02, .75, dark=d * (.80 + .22 * k), ao=.30, blur=2, stripe=.35)
def bed(seed, w=1024, h=512, n=34):
    """A row of tulips, seen from the side: what stands on a metre and a quarter of a bulb field."""
    c = Cell(w, h, seed); R = c.R; l = [((i + .5) / n * (w - 90) + 45 + R.normal(0, 7), R.random()) for i in range(n)]
    for x, z in sorted(l, key=lambda q: q[1]): tulip(c, x, h - 2 - 10 * (1 - z), up + R.normal(0, .045), R.uniform(318, 392) - 30 * (1 - z), z, 1.62)
    return c
def daffodils(seed):
    c = F.grass(seed, {'spring': .7, 'tulip leaf': .3}, 90, 200, 400, (8, 13)); R = c.R
    for i in range(12):
        x = 256 + R.normal(0, 70); a = up + (x - 256) / 260; P = F.bend(256 + (x - 256) * .5, 510, a, R.uniform(330, 455), 0, 6, .03, R); e = P[-1]; c.stem(P, 2.4, 1.8, 'green stem', .6, .15)
        for q in range(6): c.leaf(e[0], e[1], q * 2 * pi / 6 + .2, 33, 17, 'ovate', 'daffodil', R.uniform(.6, 1.), tuple(R.normal(0, .2, 2)), 0, .3, .3, (0, 0, 0), .02, .85, ao=.25, blur=2)
        for q in range(9): c.leaf(e[0], e[1], q * 2 * pi / 9, 14, 9, 'oval', 'daffodil', R.uniform(.15, .5), (0, 0), 0, .2, -.4, (0, 0, 0), .02, .6, ao=.35, blur=1.5)
    return fit(c, 5)
S = F.spray; keep = ('boughD', 'moss', 'green', 'flowerA')
CELLS = {**{k: F.CELLS[k] for k in keep}, 'green': (2560, 1536, 512, 512, F.CELLS['green'][4]), 'flowerA': (3072, 1536, 512, 512, F.CELLS['flowerA'][4]),
    'ivy': (0, 0, 1024, 512, lambda: J.climber(501)), 'pineA': (3072, 512, 512, 512, lambda: H.cpine(502, 14, 50)), 'pineB': (3584, 512, 512, 512, lambda: H.cpine(503, 12, 56)),
    'elmA': (1024, 0, 512, 512, lambda: U.veil(504, {'elm new': .8, 'spring': .2}, 104, 27, 19, 'ovate', .62, (60, 150), 15, .6)), 'elmB': (1536, 0, 512, 512, lambda: S(505, {'elm new': .7, 'spring': .3}, 14, (190, 400), 11, 50, 32, 'ovate', .13, 4, 2.2, (8, .85, .20))),
    'poplar': (0, 1024, 512, 512, lambda: U.veil(506, {'poplar new': .74, 'poplar bronze': .26}, 92, 25, 22, 'ovate', .60, (60, 150), 16, .58)), 'poplarB': (512, 1024, 512, 512, lambda: U.veil(507, {'poplar new': .85, 'poplar bronze': .15}, 78, 25, 22, 'ovate', .64, (70, 170), 18, .6)),
    'shoots': (1024, 1024, 512, 512, lambda: shoots(508)), 'pear': (1536, 1024, 512, 512, lambda: blooming(509, 'blossom', 'pear leaf')), 'pearB': (2048, 1024, 512, 512, lambda: blooming(510, 'blossom', 'pear leaf', 11, 15, 4, 1.0, (230, 440))), 'cherry': (2560, 1024, 512, 512, lambda: blooming(511, 'cherry bloom', 'cherry leaf', 13, 16, 5, .5)),
    'hedgeA': (3072, 1024, 512, 512, lambda: S(512, {'copper': .62, 'beech new': .38}, 16, (190, 400), 11, 50, 31, 'ovate', .13, 4, 2.2, (8, .85, .20))), 'hedgeB': (3584, 1024, 512, 512, lambda: S(513, {'copper': .30, 'beech new': .70}, 16, (190, 400), 11, 48, 30, 'ovate', .13, 4, 2.2, (8, .85, .20))),
    'reed': (0, 1536, 512, 512, lambda: reeds(514)), 'marram': (512, 1536, 512, 512, lambda: F.grass(515, {'marram': .75, 'reed old': .25}, 210, 220, 480, (3.6, 6.4), 8)), 'grass': (1024, 1536, 512, 512, lambda: F.grass(516, {'spring': .8, 'summer': .2}, 190, 150, 430, (5, 9))), 'daffodil': (1536, 1536, 512, 512, lambda: daffodils(517)),
    'wild': (1024, 512, 512, 512, lambda: F.flowers(518, ('daisy', 'butter', 'butter'))), 'thorn': (1536, 512, 512, 512, lambda: blooming(519, 'blossom', 'spring', 17, 10, 4, 1.0, (180, 400))), 'strayed': (2048, 1536, 512, 512, lambda: strayed(520)), 'thornB': (2048, 512, 512, 512, lambda: S(521, {'spring': .7, 'elm new': .3}, 22, (190, 420), 13, 27, 19, 'ovate', .10, 5, 1.8, (3, .8, .12))),
}
def strayed(seed):
    """Tulips that stand alone at the edge of a field: red and yellow."""
    c = F.grass(seed, {'spring': .8, 'summer': .2}, 90, 90, 230, (5, 8)); PAL['red petal'] = (C3(.24, .012, .010), C3(.66, .040, .024), C3(.7, .08, .04)); R = c.R; [tulip(c, 256 + (i - 3) * 42 + R.normal(0, 9), 508, up + (i - 3) * .06, R.uniform(280, 390), R.random(), 1.35, pal='daffodil' if i % 3 == 1 else 'red petal') for i in range(7)]; return fit(c, 5)
def do(n): (bed(530) if n == 'bed' else F.CELLS[n][4]() if n in keep else CELLS[n][4]()).save(('' if n in keep else 'nl_') + n)
name = lambda k: os.path.join(F.TMP, ('' if k in keep else 'nl_') + k + '.npz')
def pack():
    c = np.zeros((2048, 4096, 4), np.uint8); n = np.full((2048, 4096, 3), (128, 128, 0), np.uint8)
    for k, (x, y, w, h, _) in CELLS.items(): z = np.load(name(k)); c[y:y + h, x:x + w, :3] = z['c'][..., :3]; c[y:y + h, x:x + w, 3] = z['a']; n[y:y + h, x:x + w] = z['n']
    Image.fromarray(c).save(os.path.join(J.T, 'polder.webp'), quality=88, exact=True, method=5); Image.fromarray(n).save(os.path.join(J.T, 'polder_n.webp'), quality=86, method=5); z = np.load(name('bed')); t = np.dstack([z['c'][..., :3], z['a']]); Image.fromarray(t).save(os.path.join(J.T, 'tulips.webp'), quality=88, exact=True, method=5); print('packed', *(os.path.getsize(os.path.join(J.T, f)) // 1024 for f in ('polder.webp', 'polder_n.webp', 'tulips.webp')), 'kB')
if __name__ == '__main__':
    av = sys.argv[1:]
    if av and av[0] == 'pack': pack(); sys.exit()
    todo = av or [k for k in [*CELLS, 'bed'] if not os.path.exists(name(k))]
    with Pool(3) as pool: pool.map(do, todo, chunksize=1)
    pack()
