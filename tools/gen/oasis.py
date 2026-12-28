"""Paints the leaves of the oasis and the desert round it: date palm, olive, bougainvillea, oleander, pomegranate, tamarisk, prickly pear, agave, reeds, halfa grass, thorny scrub.
Same brushes as jungle.py and forest.py.   python tools/gen/oasis.py [cell ...]   then packs oasis.webp + oasis_n.webp (4096 x 2048).   python tools/gen/oasis.py barks"""
import sys, os, numpy as np
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jungle as J, forest as F
from jungle import Cell, C3, PAL, fit
pi, up = np.pi, -np.pi / 2
PAL.update({
    'date': (C3(.042, .080, .040), C3(.130, .185, .090), C3(.22, .27, .13)), 'date dry': (C3(.150, .098, .046), C3(.360, .260, .140), C3(.34, .25, .13)), 'date fruit': (C3(.260, .085, .012), C3(.720, .330, .050), C3(.55, .28, .07)),
    'olive': (C3(.036, .062, .026), C3(.112, .150, .070), C3(.17, .21, .10)), 'olive silver': (C3(.120, .150, .110), C3(.270, .310, .235), C3(.26, .30, .20)), 'bract': (C3(.330, .016, .130), C3(.760, .070, .370), C3(.80, .16, .42)), 'garden': (C3(.030, .080, .014), C3(.098, .180, .032), C3(.19, .28, .07)),
    'oleander': (C3(.030, .070, .026), C3(.095, .160, .060), C3(.17, .24, .09)), 'oleander bloom': (C3(.560, .160, .250), C3(.900, .480, .560), C3(.85, .45, .50)), 'pom fruit': (C3(.330, .030, .016), C3(.720, .150, .060), C3(.5, .15, .06)), 'tamarisk': (C3(.060, .092, .060), C3(.165, .215, .140), C3(.23, .28, .17)), 'tamarisk bloom': (C3(.420, .270, .290), C3(.760, .590, .600), C3(.7, .5, .5)),
    'cactus': (C3(.050, .098, .046), C3(.140, .220, .100), C3(.10, .16, .06)), 'agave': (C3(.055, .110, .090), C3(.160, .250, .205), C3(.13, .20, .13)), 'halfa': (C3(.200, .165, .080), C3(.480, .410, .230), C3(.46, .38, .18)), 'scrub': (C3(.090, .100, .064), C3(.235, .245, .165), C3(.24, .25, .15)), 'reed': (C3(.060, .105, .030), C3(.190, .260, .082), C3(.30, .36, .13)), 'plume': (C3(.330, .270, .190), C3(.700, .610, .470), C3(.65, .55, .40)),
    'cypress': (C3(.016, .040, .016), C3(.062, .108, .040), C3(.09, .13, .05)), 'vine': (C3(.055, .115, .016), C3(.180, .290, .050), C3(.34, .46, .10)), 'geranium': (C3(.360, .012, .014), C3(.820, .060, .050), C3(.75, .12, .08)), 'lemon fruit': (C3(.480, .300, .018), C3(.880, .700, .070), C3(.6, .5, .08)),
})
S = F.spray
def dates(seed):
    """A bunch of ripe dates on its yellow strings. The tree turns the picture upside down."""
    c = Cell(512, 512, seed); R = c.R; jobs = []
    for i in range(38):
        o = (i - 18.5) / 18.5; P = F.bend(256 + o * 8, 510, up + o * .42 + R.normal(0, .05), R.uniform(250, 455), -o * .5, 9, .04, R); jobs.append((R.random(), P))
    for z, P in sorted(jobs, key=lambda q: q[0]):
        c.stem(P, 2.6, 1.5, 'straw', .85, .2)
        for k in range(17):
            u = .34 + .66 * k / 17; m = min(len(P) - 2, int(u * (len(P) - 1))); q = P[m] + (P[m + 1] - P[m]) * (u * (len(P) - 1) - m); s = 1 if k % 2 else -1; c.leaf(q[0], q[1], up + s * R.uniform(.7, 1.3), R.uniform(24, 31), 15.5, 'oval', 'date fruit', np.clip(R.normal(.5, .25), 0, 1), (R.normal(0, .15), R.normal(0, .15)), 0, .1, -.6, (0, 0, 0), .01, .15, dark=.45 + .62 * z, ao=.45, blur=3)
    return fit(c)
def bloom(seed, leaf, flower, petals, LL, LW, n, base, size=15, wide=11):
    """A spray with heads of flowers (or bracts) over the leaves."""
    c = S(seed, leaf, *base); R = c.R; H = []
    for _ in range(n):
        for t in range(60):
            x, y = R.uniform(40, 472), R.uniform(34, 380)
            if c.A[int(y), int(x)] > .8: break
        H.append((R.random(), x, y))
    for z, x, y in sorted(H):
        for k in range(size):
            px, py, a0 = x + R.normal(0, wide), y + R.normal(0, wide), R.uniform(0, 6.28); [c.leaf(px, py, a0 + j * 2 * pi / petals, LL * R.uniform(.85, 1.1), LW, 'ovate', flower, np.clip(R.normal(.55, .2), 0, 1), tuple(R.normal(0, .3, 2)), 0, .3, .3, (4, .9, .10), .03, .95, dark=.62 + .42 * z, ao=.28, blur=2.5) for j in range(petals)]
    return fit(c)
def fruit(seed, spray, pal, n, size):
    c = S(seed, *spray); R = c.R
    for _ in range(n):
        for t in range(50):
            x, y = R.uniform(80, 430), R.uniform(70, 400)
            if c.A[int(y), int(x)] > .9: break
        a = R.uniform(1.1, 2.0); c.leaf(x, y, a, size, size, 'oval', pal, R.uniform(.2, .95), tuple(R.normal(0, .15, 2)), 0, .1, -.7, (0, 0, 0), .01, .1, dark=R.uniform(.75, 1.05), ao=.6, blur=5); [c.leaf(x + np.cos(a) * size * .94, y + np.sin(a) * size * .94, a + t, 11, 5, 'lance', pal, .7, (0, 0), 0, 0, .2, (0, 0, 0), .01, .2, ao=.3, blur=2) for t in (-.5, 0, .5)]
    return c
def tamarisk(seed):
    """Tamarisk: feathers of scale-thin twigs, the ends pale rose."""
    c = Cell(512, 512, seed); R = c.R
    for i in range(30):
        z = i / 30; o = ((i * 11) % 30 - 14.5) / 14.5; a = up + o * .85 + R.normal(0, .08); L = R.uniform(260, 450) * (1 - .18 * abs(o)); P = F.bend(256 + o * 14, 510, a, L, np.sign(o) * R.uniform(.1, .7), 9, .05, R); c.stem(P, 1.8, .8, 'deadwood', .45, .2)
        for j in range(2, 10):
            for s in (-1, 1): Q = F.bend(*P[j], a + s * R.uniform(.35, .8), L * .20 * R.uniform(.7, 1.2), s * .35, 4); F.needles(c, Q, 9, 2.4, 1.9, 'tamarisk bloom' if j > 6 and R.random() < .55 else 'tamarisk', .45, .5, dark=.5 + .55 * z, tr=.6)
    return fit(c)
def pad(seed, fruits=0):
    """One pad of a prickly pear: thick, blue-green, thorns in rows, sometimes a row of red fruits on its rim. It stands on its narrow end."""
    c = Cell(512, 512, seed); R = c.R
    for i in range(fruits): t = (i - (fruits - 1) / 2) * .30 + R.normal(0, .05); x, y = 256 + np.sin(t) * 178, 214 - np.cos(t) * 122; c.leaf(x, y, up + t * .9, R.uniform(56, 72), 34, 'oval', 'pom fruit' if R.random() < .75 else 'cactus', R.uniform(.3, .9), (0, 0), 0, 0, -.8, (0, 0, 0), .01, .1, dark=.95, ao=.5, blur=5)
    c.leaf(256, 508, up, 430, 372, 'oval', 'cactus', .5, (0, 0), 0, 0, -.55, (0, 0, 0), .01, .1, dark=1., ao=.35, blur=9, brown=.05)
    for i in range(-5, 6):
        for j in range(12):
            y = 470 - j * 36 - (i % 2) * 18; x = 256 + i * 34 + R.normal(0, 2); w = 178 * np.sin(pi * np.clip((505 - y) / 425, 0, 1)) ** .62
            if abs(x - 256) > w - 10 or y < 88: continue
            c.leaf(x - 4, y, 0, 9, 8, 'oval', 'straw', .15, (0, 0), 0, 0, -.4, (0, 0, 0), .01, .1, dark=.62, ao=.5, blur=2); [c.leaf(x, y, R.uniform(0, 6.28), R.uniform(15, 27), 1.7, 'lance', 'straw', 1., (0, 0), 0, 0, 0, (0, 0, 0), .01, .3, ao=.12, blur=1) for _ in range(4)]
    return fit(c, 3)
def scrub(seed):
    """A thorny dwarf bush of the steppe: grey twigs in every direction, hardly a leaf."""
    c = Cell(512, 512, seed); R = c.R
    for i in range(46):
        z = i / 46; o = R.uniform(-1, 1); a = up + o * 1.15; L = R.uniform(170, 390) * (1 - .25 * abs(o)); P = F.bend(256 + o * 26, 510, a, L, R.normal(0, .5), 7, .16, R); c.stem(P, 2.6, .9, 'deadwood', .45 + .3 * z, .25)
        for j in range(2, 8):
            for s in (-1, 1): Q = F.bend(*P[j], a + s * R.uniform(.5, 1.1), L * .16, 0, 3, .2, R); F.needles(c, Q, 11, 3.0, 3.4, 'scrub', .45, .8, dark=.45 + .6 * z, tr=.4)
    return fit(c)
def reeds(seed):
    """Reeds at the water: tall stalks, blades that hang to one side, silky plumes."""
    c = Cell(512, 512, seed); R = c.R; jobs = []
    for i in range(15):
        x = 256 + (i - 7) * 11 + R.normal(0, 5); a = up + (x - 256) / 620 + R.normal(0, .035); L = R.uniform(330, 440); P = F.bend(x, 511, a, L, R.normal(0, .08), 9); z = R.random(); jobs.append((z, 'stem', P, a, 0)); [jobs.append((z + .02 * (j % 3), 'leaf', P[j], a + (1 if (i + j) % 2 else -1) * R.uniform(.32, .75), R.uniform(105, 170))) for j in range(1, 9)]
        if i % 2 == 0: jobs.append((z + .3, 'plume', P[-1], a, 0))
    for z, k, p, a, L in sorted(jobs, key=lambda q: q[0]):
        if k == 'stem': c.stem(p, 2.6, 1.6, 'reed', .6, .3)
        elif k == 'leaf': s = np.sign(np.cos(a)) or 1; c.leaf(p[0], p[1], a, min(L, (244 - s * (p[0] - 256)) / max(.3, abs(np.cos(a)) + .1)), R.uniform(8, 13), 'blade', 'reed', R.uniform(.1, .9), (R.normal(0, .3), R.normal(0, .2)), s * R.uniform(.2, .7), .4, .2, (0, 0, 0), .10, .95, dark=.5 + .5 * z, ao=.35, blur=3, brown=(R.random() < .35) * .4, stripe=1.)
        else: Q = F.bend(p[0], p[1] + 8, a, R.uniform(52, 72), R.normal(0, .5), 6); [c.leaf(q[0] + R.normal(0, 7), q[1] + R.normal(0, 5), a + R.normal(0, .5), R.uniform(12, 22), 3, 'lance', 'plume', R.random(), (0, 0), 0, .2, .2, (0, 0, 0), .01, .95, ao=.1, blur=1) for q in Q for _ in range(9)]
    return fit(c, 5)
def cypress(seed):
    """A dense dark flame of cypress twigs, all of them pointing up."""
    c = Cell(512, 512, seed); R = c.R
    for i in range(54):
        z = i / 54; o = ((i * 23) % 54 - 26.5) / 26.5; a = up + o * .30 + R.normal(0, .05); L = R.uniform(270, 480) * (1 - .34 * abs(o)); P = F.bend(256 + o * 62, 510, a, L, -np.sign(o) * R.uniform(.1, .45), 9, .04, R); c.stem(P, 1.8, .8, 'deadwood', .3, .2)
        for j in range(1, 10):
            for s in (-1, 1): Q = F.bend(*P[j], a + s * R.uniform(.25, .55), L * .17 * R.uniform(.7, 1.2), -s * .30, 4); F.needles(c, Q, 11, 3.4, 1.8, 'cypress', .40, .45, dark=.42 + .66 * z, tr=.35)
    return fit(c)
def vineleaves(seed):
    """Vine leaves that lie on laths, seen from above: broad, light green, with a ragged edge and holes for the sun."""
    c = Cell(512, 512, seed); R = c.R; J_ = []
    for i in range(210):
        a, r = R.uniform(0, 6.28), 232 * np.sqrt(R.random()); x, y = 256 + np.cos(a) * r, 256 + np.sin(a) * r
        if J.SOFT[int(y * 2 + 90) % 1024, int(x * 2 + 40) % 1024] < .30: continue
        J_.append((R.random(), x, y, R.uniform(0, 6.28), R.uniform(46, 70)))
    for z, x, y, a, L in sorted(J_): b = (x - np.cos(a) * L * .5, y - np.sin(a) * L * .5); [c.leaf(b[0], b[1], a + t, L * k, L * k * .62, 'ovate', 'vine', np.clip(R.normal(.5, .2), 0, 1), tuple(R.normal(0, .25, 2)), 0, .3, .3, (4, .9, .2), .05, .8, dark=.46 + .60 * z, ao=.32, blur=4, brown=(R.random() < .08) * .4) for t, k in ((-.75, .74), (.75, .74), (0, 1.))]
    return fit(c)
def blade(seed): c = J.strap(seed, 1024, 128, 'agave', .55, 0, .10, 'blade', .12, .97); return c
same = {k: F.CELLS[k] for k in ('boughD', 'flowerA', 'green')}
CELLS = {
    'date': (0, 0, 2048, 512, lambda: J.frond(2048, 512, 501, 118, 13.5, 'date', .98, .34, .62, .80, .03, .06, 0., 8.5, 1.)), 'dateB': (0, 512, 1024, 256, lambda: J.frond(1024, 256, 502, 64, 8.5, 'date dry', 1.02, .36, .6, .85, .10, .3, 0., 5.5, 1.)), 'agave': (1024, 512, 1024, 128, lambda: blade(503)),
    'boughD': (1024, 640, 512, 256, None), 'dates': (2048, 0, 512, 512, lambda: dates(504)), 'padA': (2560, 0, 512, 512, lambda: pad(505)), 'padB': (3072, 0, 512, 512, lambda: pad(506, 7)), 'reed': (3584, 0, 512, 512, lambda: reeds(507)),
    'oliveA': (2048, 512, 512, 512, lambda: S(511, {'olive': .62, 'olive silver': .38}, 19, (200, 440), 17, 47, 11.5, 'lance', .115, 4, 1.7, (0, 0, 0), .2)), 'oliveB': (2560, 512, 512, 512, lambda: S(512, {'olive': .55, 'olive silver': .45}, 17, (200, 430), 18, 45, 11, 'lance', .125, 4, 1.7, (0, 0, 0), .2)),
    'bougA': (3072, 512, 512, 512, lambda: bloom(513, {'garden': 1.}, 'bract', 3, 17, 15, 17, (12, (220, 440), 9, 44, 30, 'ovate', .15, 4, 1.8), 13, 21)), 'bougB': (3584, 512, 512, 512, lambda: bloom(514, {'garden': 1.}, 'bract', 3, 17, 15, 10, (14, (210, 440), 10, 46, 31, 'ovate', .135, 4, 1.8), 11, 19)),
    'oleander': (0, 1024, 512, 512, lambda: bloom(515, {'oleander': 1.}, 'oleander bloom', 5, 13, 11, 8, (17, (240, 460), 13, 82, 15, 'lance', .085, 4, 2., (0, 0, 0)), 9, 15)), 'pom': (512, 1024, 512, 512, lambda: fruit(516, ({'garden': 1.}, 19, (200, 430), 13, 46, 17, 'lance', .115, 4, 1.8, (6, .8, .12)), 'pom fruit', 7, 40)), 'tamarisk': (1024, 1024, 512, 512, lambda: tamarisk(517)), 'scrub': (1536, 1024, 512, 512, lambda: scrub(518)),
    'halfa': (2048, 1024, 512, 512, lambda: F.grass(519, {'halfa': .72, 'straw': .18, 'scrub': .10}, 210, 170, 480, (2.6, 5), 14)), 'scrubB': (2560, 1024, 512, 512, lambda: scrub(520)), 'crop': (3072, 1024, 512, 512, lambda: F.grass(521, {'garden': .55, 'reed': .45}, 190, 200, 450, (6, 11))), 'garden': (3584, 1024, 512, 512, lambda: S(522, {'garden': 1.}, 17, (200, 440), 11, 60, 40, 'ovate', .115, 4, 2.2)),
    'wallB': (0, 1536, 1024, 512, lambda: wall(523)), 'green': (1024, 1536, 512, 512, None), 'flowerA': (1536, 1536, 512, 512, None),
    # the Greek island
    'cyp': (2048, 1536, 512, 512, lambda: cypress(531)), 'vineF': (2560, 1536, 512, 512, lambda: vineleaves(532)), 'ger': (3072, 1536, 512, 512, lambda: bloom(533, {'garden': 1.}, 'geranium', 5, 14, 13, 9, (15, (130, 350), 9, 62, 60, 'ovate', .15, 4, 1.8), 13, 13)), 'lemon': (3584, 1536, 512, 512, lambda: fruit(534, ({'garden': 1.}, 19, (200, 440), 13, 56, 25, 'lance', .115, 4, 1.8, (6, .8, .12)), 'lemon fruit', 8, 38)),
}
def wall(seed):
    """Bougainvillea that has covered a wall: leaves behind, a froth of bracts before them."""
    c = J.climber(seed); R = c.R; SO = J.SOFT
    for i in range(1500):
        x, y = R.uniform(0, 1024), R.uniform(0, 512)
        if SO[int(y * 2 + 300) % 1024, int(x + 500) % 1024] < .44: continue
        a0 = R.uniform(0, 6.28); [c.leaf(x, y, a0 + j * 2 * pi / 3, 17, 15, 'ovate', 'bract', np.clip(R.normal(.55, .2), 0, 1), tuple(R.normal(0, .3, 2)), 0, .3, .3, (4, .9, .1), .03, .95, dark=.62 + .4 * R.random(), ao=.28, blur=2.5) for j in range(3)]
    return c
name = lambda k: os.path.join(F.TMP, ('' if k in same else 'oa_') + k + '.npz')
def do(n): (same[n] if n in same else CELLS[n])[4]().save(('' if n in same else 'oa_') + n)
def pack():
    c = np.zeros((2048, 4096, 4), np.uint8); n = np.full((2048, 4096, 3), (128, 128, 0), np.uint8)
    for k, (x, y, w, h, _) in CELLS.items():
        z = np.load(name(k)); q = [z['c'][..., :3], z['a'], z['n']]
        if q[1].shape != (h, w): q = [np.asarray(Image.fromarray(a).resize((w, h), Image.LANCZOS)) for a in q]
        c[y:y + h, x:x + w, :3], c[y:y + h, x:x + w, 3], n[y:y + h, x:x + w] = q
    Image.fromarray(c).save(os.path.join(J.T, 'oasis.webp'), quality=88, exact=True, method=5); Image.fromarray(n).save(os.path.join(J.T, 'oasis_n.webp'), quality=86, method=5); print('packed', *(os.path.getsize(os.path.join(J.T, f)) // 1024 for f in ('oasis.webp', 'oasis_n.webp')), 'kB')
def barks():
    from textures import save, nrm, norm01, fnoise, smooth, mix, C, worley
    from scipy.ndimage import gaussian_filter
    N = 1024; Y, X = np.mgrid[0:N, 0:N]; R = np.random.default_rng(531)
    # date palm: the cut stumps of old fronds in diamonds, right over left over right, with grey fibre between them. the picture runs along the trunk from left to right, so it is turned at the end
    f = norm01(fnoise(N, 1.1, 532, lo=40)); g = norm01(fnoise(N, 2.2, 533)); st = norm01(fnoise(N, 1.3, 534, ax=6, ay=.5, lo=14)); cols, rows = 6, 8; H = np.zeros((N, N)); T = np.zeros((N, N)); Dk = np.zeros((N, N)); w1 = gaussian_filter((norm01(fnoise(N, 2., 535)) - .5) * 60, 14, mode='wrap')
    for r in range(rows):
        for q in range(cols):
            cx = (q + .5 * (r % 2)) * N / cols + R.normal(0, 7); cy = (r + .5) * N / rows + R.normal(0, 6); dx = (X + w1 - cx + N / 2) % N - N / 2; dy = (Y - cy + N / 2) % N - N / 2; hw, hh = N / cols * R.uniform(.44, .52), N / rows * R.uniform(.62, .74); y = dy / hh; wid = np.clip(1.02 - .62 * np.clip(-y * .5 + .5, 0, 1) ** 1.5, .1, 1); d = np.minimum((1 - np.abs(dx) / (hw * wid)) * hw * wid, (1 - np.abs(y)) * hh); on = smooth(-1., 3., d); lift = .5 + .5 * np.clip(-y, -1, 1); h = (.35 + .55 * lift) * (1 - .35 * (np.abs(dx) / hw) ** 2); m = on * (h > H * .2); cut = smooth(-.52, -.66, y) * on
            H = H * (1 - on) + np.maximum(h, H * 0) * on; T = T * (1 - on) + (R.random() * .7 + .5 * cut) * on; Dk = Dk * (1 - on) + smooth(12, 0, d) * on
    b = mix(C(92, 76, 60), C(168, 146, 118), np.clip(T * .55 + f * .25 + st * .2, 0, 1)[..., None]); b = mix(b, C(58, 45, 35), (Dk * .65)[..., None]); b = mix(b, C(70, 54, 42), (smooth(.16, .02, H) * .9)[..., None]); b = mix(b, C(188, 170, 142), (smooth(.7, .95, T) * .35)[..., None]); H = H + f * .05; fib = norm01(fnoise(N, 1.4, 536, ax=.4, ay=5, lo=20)); b = b * (.86 + .24 * fib)[..., None]; save('d_palm', np.rot90(b, -1)); nrm('d_palm', np.rot90(H + fib * .10, -1), 6.)
    # olive: old, grey, twisted cords with deep hollows
    tw = (norm01(fnoise(N, 2.3, 541)) - .5) * 190; co = norm01(fnoise(N, 1.7, 542, ax=4.2, ay=.45, lo=4)); v = np.sin((X + tw + Y * .0) / N * 2 * np.pi * 7) * .5 + .5; f = norm01(fnoise(N, 1.1, 543, lo=40)); h = v * .45 + co * .55; b = mix(C(70, 62, 54), C(158, 150, 136), np.clip(h * .75 + f * .25, 0, 1)[..., None]); b = mix(b, C(40, 34, 29), (smooth(.34, .12, h) * .8)[..., None]); save('d_olive', b); nrm('d_olive', h + f * .06, 4.)
    # the woody foot of old prickly pears
    f = norm01(fnoise(N, 1.2, 551, lo=30)); g = norm01(fnoise(N, 2.1, 552)); d, _ = worley(N, 160, 553); k = smooth(10, 26, d[..., 1] - d[..., 0]); b = mix(C(104, 96, 74), C(158, 148, 118), np.clip(g * .5 + f * .4 + k * .15, 0, 1)[..., None]); b = mix(b, C(92, 112, 70), (smooth(.55, .85, g) * .4)[..., None]); b = mix(b, C(70, 60, 48), ((1 - k) * .55)[..., None]); save('d_cactus', b); nrm('d_cactus', k * .5 + f * .12, 3.); print('barks')
if __name__ == '__main__':
    av = sys.argv[1:]
    if av == ['barks']: barks(); sys.exit()
    if av == ['pack']: pack(); sys.exit()
    todo = av or [k for k in CELLS if not os.path.exists(name(k))]
    with Pool(5) as pool: pool.map(do, todo, chunksize=1)
    pack()
