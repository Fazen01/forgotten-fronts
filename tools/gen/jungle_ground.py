"""Jungle floor, sand and bark. (The ground from before, *_old.webp, came from an earlier version of this file.) python tools/gen/jungle_ground.py [floor green path sand bark palm root bamboo]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jungle import *
from textures import fnoise, norm01, smooth, mix, save, nrm, worley, C
N = 1024
lin = lambda c: np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def out(c, name, s=1.0, h=None, hs=0.):
    """Painted leaves already know their slope; h adds the soil beneath them."""
    nx, ny = c.NX * s, c.NY * s
    if h is not None: k = 1 - c.A * .75; nx = nx - (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * hs * k; ny = ny - (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * hs * k
    z = 1 / np.sqrt(1 + nx ** 2 + ny ** 2); col = np.clip(c.C, 0, 1); save(name, np.where(col < .0031308, col * 12.92, 1.055 * np.maximum(col, 1e-6) ** (1 / 2.4) - .055)); save(name + '_n', np.stack([nx * z * .5 + .5, .5 - ny * z * .5, z * .5 + .5], -1)); print(name, flush=True)
def cover(c, name, soil_h, s=1.0, hs=0., up=1., deep=.55):
    """Like out, but the picture also knows how high everything lies: hollows are dark, tops are light, and the blue channel holds the height, so that in the game one kind of ground lies on top of the next."""
    A = np.clip(c.A, 0, 1); H = soil_h * .42 * (1 - A) + (c.H + .10 + soil_h * .15) * A; wrap = lambda a, r: ndi.gaussian_filter(a, r, mode='wrap'); cav = np.clip((wrap(H, 9) - H) * 1.1 + (wrap(H, 2.5) - H) * .9, -.5, .8); c.C = c.C * np.clip(1 - cav * deep * 1.6, .25, 1.45)[..., None]
    nx, ny = c.NX * s, c.NY * s; k = 1 - A * .75; nx = nx - (np.roll(soil_h, -1, 1) - np.roll(soil_h, 1, 1)) * hs * k; ny = ny - (np.roll(soil_h, -1, 0) - np.roll(soil_h, 1, 0)) * hs * k; z = 1 / np.sqrt(1 + nx ** 2 + ny ** 2); lo, hi = np.percentile(H, [1, 99]); Q = np.clip((wrap(H, 1.) - lo) / (hi - lo), 0, 1); col = np.clip(c.C * up, 0, 1)
    save(name, np.where(col < .0031308, col * 12.92, 1.055 * np.maximum(col, 1e-6) ** (1 / 2.4) - .055)); save(name + '_n', np.stack([nx * z * .5 + .5, .5 - ny * z * .5, Q], -1)); print(name, 'mean', (col.mean((0, 1))).round(3), 'height', Q.mean().round(2), flush=True)
PAL.update({'ochre': (C3(.20, .115, .028), C3(.46, .30, .080), C3(.46, .34, .16)), 'pale': (C3(.17, .135, .092), C3(.40, .335, .235), C3(.46, .39, .28)), 'wine': (C3(.075, .020, .016), C3(.210, .062, .042), C3(.26, .13, .08)), 'grey': (C3(.078, .058, .040), C3(.205, .162, .112), C3(.26, .21, .15)), 'coral': (C3(.50, .44, .37), C3(.80, .75, .67), C3(.8, .75, .68)), 'shell': (C3(.55, .36, .27), C3(.86, .70, .58), C3(.70, .45, .33)), 'weed': (C3(.035, .030, .012), C3(.105, .085, .030), C3(.12, .10, .05)), 'stone': (C3(.070, .066, .058), C3(.210, .200, .180), C3(.2, .19, .17))})
def bed(seed, base, h):
    """Bare earth to paint on."""
    c = Cell(N, N, seed, 2); c.C[:] = lin(np.clip(base, 0, 1)); return c
def earth(seed, dark, light, grit=1.):
    """Soil made of crumbs of all sizes, darker where it is hollow."""
    big = norm01(fnoise(N, 2.2, seed)); mid = norm01(fnoise(N, 1.5, seed + 1, lo=12)); h = big * .45 + mid * .25; tone = np.zeros((N, N))
    for i, (r, k) in enumerate(((26, .30), (13, .24), (7, .16))):
        d, cell = worley(N, int(N * N / (r * r * 2.6)), seed + 3 + i); lump = np.clip(1 - (d[..., 0] / (r * .82)) ** 2, 0, 1) ** .6; q = np.random.default_rng(seed + 9 + i).random(int(cell.max()) + 1)[cell[..., 0]]; lump = lump * (q > .45); h = h + lump * k * grit; tone = tone + lump * (q - .7) * .5
    fine = norm01(fnoise(N, .7, seed + 7, lo=70)); h = norm01(h + fine * .10); return mix(dark, light, np.clip(h * .62 + big * .22 + tone * .5 + fine * .22 - .08, 0, 1)) * (.88 + .24 * fine)[..., None], h
def twigs(c, n, L, r, pals=('wood',), h=.35, dark=(.7, 1.1)):
    R = c.R
    for _ in range(n):
        x, y, a = R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.28); l = R.uniform(*L); pts = [(x, y)]; w = R.uniform(*r); pal = str(R.choice(pals)); k = R.random(); d = R.uniform(*dark)
        for i in range(6): a += R.normal(0, .20); pts.append((pts[-1][0] + np.cos(a) * l / 6, pts[-1][1] + np.sin(a) * l / 6))
        for i in range(6): q = pts[i]; e = pts[i + 1]; sl = np.hypot(e[0] - q[0], e[1] - q[1]); ww = 2 * w * (1 - .55 * i / 6); c.leaf(q[0], q[1], np.arctan2(e[1] - q[1], e[0] - q[0]), sl + ww * .5, ww, 'stem', pal, k, (0, 0), 0, 0., 1., (0, 0, 0), .001, .1, ao=.42, blur=2.2, h=h, dark=d)
KINDS = (('dead', .30, .6), ('dry', .24, .75), ('grey', .11, .8), ('pale', .11, .8), ('rust', .08, .6), ('ochre', .08, .8), ('wine', .06, .8))
BROWN = (('dead', .46, .55), ('dry', .22, .60), ('grey', .20, .7), ('pale', .06, .6), ('rust', .03, .4), ('ochre', .03, .5))  # leaves that have lain in the wet for weeks
def dead(c, n, size, fresh=.0, tint=(.75, 1.1), h=.4, rot=.35, ao=.55, blur=5., width=(.34, .56), old=1., kinds=KINDS):
    """Fallen leaves of many trees: brown, grey, pale undersides, rust, ochre, wine red. rot = how many are torn; old = how often the plain brown ones."""
    R = c.R; w = np.array([k[1] * (old if i < 3 else 1) for i, k in enumerate(kinds)]); w = w / w.sum()
    for i in range(n):
        z = i / n; L = R.uniform(*size) * (.75 + .5 * R.random()); pal, _, kk = kinds[int(R.choice(len(kinds), p=w))]; k = R.uniform(0, kk)
        if R.random() < fresh: pal, k = ('mid', R.uniform(.2, .9)) if R.random() < .6 else ('young', R.uniform(0, .5))
        c.leaf(R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.28), L, L * R.uniform(*width), str(R.choice(['ovate', 'drip', 'lance', 'ovate', 'oval'])), pal, k, tuple(R.normal(0, .34, 2)), R.normal(0, .18), R.uniform(.1, .6), R.uniform(-1.0, .5), (int(R.integers(6, 11)), .9, .22) if L > 22 else (0, 0, 0), .06, .5, brown=.35 * R.random(), eaten=(R.random() < rot) * R.uniform(.05, .42), dark=R.uniform(*tint) * (.80 + .20 * z), ao=ao, blur=blur * min(1, L / 50) + 1.2, h=h * R.uniform(.6, 1.2))
def crumbs(c, n, size, pals, tint=(.6, 1.1), h=.15):
    """Bits of rotten leaf and bark that fill every gap."""
    R = c.R
    for _ in range(n): L = R.uniform(*size); c.leaf(R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.28), L, L * R.uniform(.3, .85), str(R.choice(['oval', 'ovate', 'blade'])), str(R.choice(pals)), R.random(), tuple(R.normal(0, .45, 2)), R.normal(0, .3), .2, R.uniform(-.8, .5), (0, 0, 0), .02, .2, dark=R.uniform(*tint), ao=.40, blur=1.8, h=h)
def moss(c, spots, n, reach, h=.22):
    """Cushions of moss: thousands of tiny pointed leaves, lighter in the middle of each cushion."""
    R = c.R
    for _ in range(spots):
        x, y, r = R.uniform(0, N), R.uniform(0, N), R.uniform(*reach)
        for i in range(int(n * (r / reach[1]) ** 2)): a, q = R.uniform(0, 6.28), np.sqrt(1 - i / n * .98) * R.uniform(.55, 1); L = R.uniform(4, 9); c.leaf(x + np.cos(a) * r * q, y + np.sin(a) * r * q, a + R.normal(0, .6), L, L * .5, 'ovate', 'moss' if R.random() < .72 else 'young', np.clip(R.normal(.75 - .4 * q, .2), 0, 1), (np.cos(a) * q * .5, np.sin(a) * q * .5), 0, .2, .2, (0, 0, 0), .1, .8, ao=.16, blur=1.4, dark=1.15 - .45 * q, h=h * (1.3 - .6 * q))
def sprouts(c, n, size):
    """Seedlings: two or three small bright leaves."""
    R = c.R
    for _ in range(n):
        x, y, a, L = R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.28), R.uniform(*size); m = int(R.integers(2, 5)); pal = 'young' if R.random() < .5 else 'mid'
        for k in range(m): c.leaf(x, y, a + k * 6.283 / m + R.normal(0, .15), L, L * .5, 'ovate', pal, R.uniform(.2, .9), tuple(R.normal(0, .2, 2)), R.normal(0, .1), .4, .3, (5, .8, .16), .08, .8, ao=.50, blur=3.2, h=.75)
def floor():
    """The floor of a rainforest: leaves rot within weeks in the heat and the wet, so they lie thin and brown over dark soil, crumbs, twigs and roots."""
    b, h = earth(1501, C(38, 27, 19), C(100, 74, 51)); c = bed(1502, b, h); crumbs(c, 3600, (6, 19), ('dead', 'wood', 'grey', 'dead', 'dead', 'dry'), (.45, .95)); twigs(c, 90, (40, 150), (1., 2.2), ('wood', 'grey')); dead(c, 520, (18, 46), tint=(.50, .85), h=.22, rot=.75, kinds=BROWN)
    twigs(c, 13, (460, 1000), (4.5, 10.), ('wood', 'wood', 'grey'), h=.75, dark=(.80, 1.2)); crumbs(c, 1300, (5, 14), ('dead', 'dry', 'wood', 'grey'), (.6, 1.05), .28); moss(c, 13, 420, (16, 50), .35)
    dead(c, 250, (28, 68), tint=(.66, 1.0), h=.38, rot=.5, kinds=BROWN); twigs(c, 34, (90, 280), (1.3, 3.2), ('wood', 'grey', 'pale'), h=.5); dead(c, 85, (36, 88), fresh=.05, tint=(.78, 1.08), h=.52, blur=7., ao=.60, kinds=BROWN); dead(c, 4, (110, 140), tint=(.75, 1.), h=.65, blur=9, ao=.62, width=(.40, .60), kinds=BROWN); crumbs(c, 320, (4, 11), ('pale', 'dry', 'grey', 'dead'), (.8, 1.1), .5); sprouts(c, 22, (13, 24)); cover(c, 'j_floor', h, .95, 4, 1.28)
def green():
    """Low creeping plants, moss and clover over damp soil; the ground shows only here and there."""
    b, h = earth(1511, C(36, 28, 19), C(80, 64, 42)); c = bed(1513, b, h); R = c.R; crumbs(c, 900, (7, 18), ('dead', 'wood', 'dry'), (.55, 1.)); dead(c, 330, (26, 66), tint=(.6, 1.), h=.25, rot=.5); g0 = norm01(fnoise(N, 2.2, 1512)); g1 = norm01(fnoise(N, 2.0, 1514))
    for i in range(9000):  # moss and the smallest leaves
        x, y = R.uniform(0, N), R.uniform(0, N); g = g0[int(y), int(x)]
        if g < .30 + .25 * R.random(): continue
        L = R.uniform(5, 11); c.leaf(x, y, R.uniform(0, 6.28), L, L * .55, 'ovate', 'moss' if R.random() < .75 else 'mid', np.clip(R.normal(.35 + .4 * g, .2), 0, 1), tuple(R.normal(0, .4, 2)), 0, .2, .2, (0, 0, 0), .1, .8, ao=.18, blur=1.5, dark=.6 + .5 * g, h=.18)
    for i in range(3000):
        x, y = R.uniform(0, N), R.uniform(0, N); z = i / 3000; g = g1[int(y), int(x)]
        if g0[int(y), int(x)] < .22 + .2 * R.random(): continue
        a = R.uniform(0, 6.28); d = .52 + .55 * z; col = np.clip(R.normal(.30 + .45 * z, .18), 0, 1); tl = tuple(R.normal(0, .22, 2)); hh = .30 + .5 * z
        if g < .46:  # clover: three round leaves with a pale mark
            L = R.uniform(8, 15); [c.leaf(x, y, a + k * 2.094, L, L * .92, 'oval', 'mid' if R.random() < .8 else 'young', col, tl, 0, .25, .3, (5, .7, .12), .07, .8, ao=.30, blur=2.6, dark=d, h=hh) for k in range(3)]
        elif g < .62:  # creepers with pointed leaves along a stalk
            L = R.uniform(14, 28); [c.leaf(x + np.cos(a) * k * L * .42, y + np.sin(a) * k * L * .42, a + (.95 if k % 2 else -.95), L * (1 - .12 * k), L * .52, 'ovate', 'mid' if R.random() < .7 else 'deep', col, tl, .1, .4, .2, (6, .8, .18), .08, .8, ao=.34, blur=3., dark=d, h=hh) for k in range(4)]
        else:  # grass-like tufts
            L = R.uniform(16, 38); [c.leaf(x, y, a + k * .9 + R.normal(0, .3), L * R.uniform(.7, 1.1), R.uniform(2.6, 4.6), 'blade', 'grass', np.clip(col + R.normal(0, .15), 0, 1), tl, R.normal(0, .35), .3, .1, (0, 0, 0), .1, .8, ao=.24, blur=2., dark=d * 1.05, h=hh, brown=(R.random() < .12) * .4) for k in range(6)]
    dead(c, 34, (28, 62), fresh=.1, tint=(.8, 1.15), h=.8); [c.leaf(x := R.uniform(0, N), y := R.uniform(0, N), 0, 1, 1) or [c.leaf(x, y, k * 1.2566, 7, 5.5, 'oval', 'white', .9, (0, 0), 0, .1, .3, (0, 0, 0), .01, .6, ao=.35, blur=2., h=.95) for k in range(5)] for _ in range(20)]; cover(c, 'j_green', h, .85, 4, 1.0)
def prints(seed, n):
    """Boots in wet earth: heel, sole and the rim they pushed up. Down = below 0, up = above 0."""
    R = np.random.default_rng(seed); o = np.zeros((N, N)); gx, gy = np.meshgrid(np.arange(N), np.arange(N))
    for i in range(n):
        x, y, a, k = R.uniform(0, N), R.uniform(0, N), -pi / 2 + R.normal(0, .35) + pi * (R.random() < .5), R.uniform(.45, 1); dx = (gx - x + N / 2) % N - N / 2; dy = (gy - y + N / 2) % N - N / 2; u = dx * np.cos(a) + dy * np.sin(a); v = -dx * np.sin(a) + dy * np.cos(a); L = 44
        sole = np.maximum(((u - 13) / 27) ** 2 + (v / (14.5 + 1.5 * np.tanh(u / 20))) ** 2, 0); heel = ((u + 29) / 13) ** 2 + (v / 11.5) ** 2; e = np.minimum(sole, heel); ins = smooth(1.12, .82, e); rim = np.exp(-((np.sqrt(e) - 1.16) / .13) ** 2); bars = .5 + .5 * np.sin(u * .95); far = (np.abs(dx) < L * 2) & (np.abs(dy) < L * 2); o = np.where(far & (e < 3), o * (1 - ins) + (-ins * (.75 + .25 * bars * (e < .8)) + rim * .38) * k, o)
    return o
def path():
    """A trodden path: wet earth pressed smooth, boot prints, pebbles, leaves trampled into it."""
    b0, h0 = earth(1521, C(58, 42, 29), C(122, 92, 64)); G = lambda a, q: ndi.gaussian_filter(a, q, mode='wrap'); p = norm01(G(fnoise(N, 2.6, 1522), 5)); fine = norm01(fnoise(N, .7, 1525, lo=70)); ft = G(prints(1523, 34), .9); loose = smooth(.52, .80, p); soft = norm01(G(fnoise(N, 2.2, 1526), 4)); tone = np.clip(.30 + .45 * soft + .25 * p, 0, 1)
    h = np.clip((.34 + .22 * soft + .02 * fine) * (1 - loose) + (.25 + .55 * h0) * loose + ft * .26, 0, 1); wet = smooth(.40, .22, G(h, 1.5)) * .8 + smooth(.5, .2, p) * .35; b = mix(mix(C(62, 45, 31), C(118, 89, 62), tone) * (.95 + .10 * fine)[..., None], b0, loose * .8); b = b * (1 - .40 * np.clip(wet, 0, 1))[..., None] * (1 + .28 * np.clip(ft, 0, 1))[..., None]; c = bed(1524, b, h); R = c.R
    for _ in range(170): x, y, L = R.uniform(0, N), R.uniform(0, N), R.uniform(4, 17) * (1 + (R.random() < .06)); c.leaf(x, y, R.uniform(0, 6.28), L, L * R.uniform(.62, .95), 'oval', 'stone' if R.random() < .7 else 'grey', R.random(), (0, 0), 0, 0, 1.15, (0, 0, 0), .001, .1, ao=.50, blur=2.4, dark=R.uniform(.7, 1.15), h=.35)
    crumbs(c, 620, (5, 15), ('dead', 'dry', 'wood', 'grey'), (.6, 1.05), .12); twigs(c, 34, (30, 130), (.9, 2.1), ('wood', 'grey')); dead(c, 105, (22, 58), tint=(.55, .95), h=.22, rot=.8, ao=.45); dead(c, 26, (34, 70), fresh=.15, tint=(.85, 1.1), h=.5); cover(c, 'j_path', h, .7, 8, 1.0, .5)
def sand():
    """White coral sand: wind ripples, coarser grains in the hollows, shells, bits of coral, a little seaweed."""
    y = np.arange(N)[:, None] / N; x = np.arange(N)[None] / N; G = lambda a, q: ndi.gaussian_filter(a, q, mode='wrap'); w = G(fnoise(N, 2.6, 1531), 26); w2 = G(fnoise(N, 2.2, 1536, lo=3), 13); ph = y * 26 + w * 1.15 + w2 * .16 + np.sin(x * 6.2832 * 2 + 1) * .3; r = ph % 1; rip = np.where(r < .68, r / .68, (1 - r) / .32); rip = rip * rip * (3 - 2 * rip); calm = smooth(.22, .62, norm01(G(fnoise(N, 2.4, 1532), 16))); lump = norm01(G(fnoise(N, 2.1, 1534, lo=3), 9)); fine = norm01(fnoise(N, .35, 1533, lo=170)); h = norm01(G(rip, 2.2) * calm * .50 + lump * .50) * .985 + fine * .015
    b = mix(C(198, 180, 148), C(240, 228, 203), np.clip(h * .75 + .18, 0, 1)) * (.93 + .12 * fine)[..., None]; dk = norm01(fnoise(N, .2, 1537, lo=200)); b = mix(b, C(150, 126, 96), ((dk > .965) * (.35 + .5 * (1 - h)))[..., None]); b = mix(b, C(252, 247, 236), ((dk < .03) * .7)[..., None]); c = bed(1535, b, h); R = c.R
    for _ in range(260): x_, y_ = R.uniform(0, N), R.uniform(0, N); L = R.uniform(2.5, 7); c.leaf(x_, y_, R.uniform(0, 6.28), L, L * R.uniform(.5, .95), 'oval', str(R.choice(['coral', 'coral', 'shell', 'stone'])), R.random(), (0, 0), 0, 0, 1., (0, 0, 0), .01, 0, dark=R.uniform(.7, 1.1), ao=.32, blur=1.5, h=.25)
    for _ in range(15):  # shells: ribs that run out like a fan
        x_, y_, a, L = R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.28), R.uniform(9, 17); pal = 'shell' if R.random() < .55 else 'coral'; k = R.random(); [c.leaf(x_, y_, a + q * .21, L * (1 - .035 * q * q), L * .27, 'oval', pal, np.clip(k + R.normal(0, .1), 0, 1), (np.cos(a) * .3, np.sin(a) * .3), 0, 0, 1.1, (0, 0, 0), .001, 0, ao=.22, blur=2., h=.5) for q in range(-3, 4)]
    for _ in range(13):  # broken branches of coral
        x_, y_, a = R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.28); L = R.uniform(9, 20); q = R.uniform(3.2, 5.2); [c.leaf(x_ + np.cos(a) * L * s0, y_ + np.sin(a) * L * s0, a + da, L * l, q * l ** .4, 'stem', 'coral', .8, (0, 0), 0, 0., 1.1, (0, 0, 0), .001, 0, ao=.36, blur=2.4, h=.5) for s0, da, l in ((0, 0, 1), (.45, .8, .5), (.65, -.75, .42))]
    twigs(c, 9, (22, 70), (.9, 1.9), ('weed', 'wood')); dead(c, 4, (26, 46), h=.5); cover(c, 'j_sand_ripples', h, .8, 6, 1.0, .30)  # not in the game: the user liked the first sand better, so j_sand is that one again
def bark():
    """Smooth grey bark of big rainforest trees: fine cracks, pale lichen, green algae and cushions of moss."""
    g = norm01(fnoise(N, 2.0, 541, ax=.55, ay=1.7)); f = norm01(fnoise(N, 1.5, 542, ax=.5, ay=3.2, lo=10)); cr = smooth(.70, .92, norm01(fnoise(N, 1.7, 543, ax=.35, ay=3.6, lo=8))); wr = smooth(.72, .95, norm01(fnoise(N, 1.6, 544, ax=5, ay=.6, lo=10))); b = mix(C(84, 72, 58), C(150, 136, 114), g * .6 + f * .4); b = mix(b, C(48, 39, 31), cr * .8); b = mix(b, C(70, 60, 49), wr * .45)
    al = smooth(.50, .72, norm01(fnoise(N, 2.3, 545))); b = mix(b, C(88, 100, 60) * (.7 + .6 * f)[..., None], al * .55); d, _ = worley(N, 46, 546); q = norm01(fnoise(N, 1.8, 547, lo=8)); li = smooth(34, 20, d[..., 0] + q * 34) * smooth(.45, .6, norm01(fnoise(N, 2.4, 548))); b = mix(b, mix(C(150, 160, 138), C(196, 202, 182), q), li * .8); mo = smooth(.60, .74, norm01(fnoise(N, 2.2, 549)) * .8 + q * .2); mf = norm01(fnoise(N, .9, 550, lo=50)); b = mix(b, mix(C(46, 56, 22), C(104, 116, 54), mf), mo * .85)
    save('j_bark', b); nrm('j_bark', g * .35 + f * .30 - cr * .55 - wr * .22 + li * .10 + mo * (.30 + .35 * mf), 5.5); print('j_bark')
def palm():
    """Coconut trunk: a scar all the way round for every leaf that fell, cracks between them. Along the picture = up the tree."""
    r = np.random.default_rng(551); e = np.cumsum(np.concatenate([[0], r.uniform(.7, 1.3, 19)])); e = e / e[-1]; x = (np.arange(N) + .5) / N; wob = (norm01(fnoise(N, 2.6, 552, ax=1, ay=1)) - .5) * .020; X = (x[None] + wob) % 1; i = np.searchsorted(e, X, 'right') - 1; i = np.clip(i, 0, 18); t = (X - e[i]) / (e[i + 1] - e[i]); shade = r.uniform(.84, 1.1, 19)[i]; ring = np.exp(-(np.minimum(t, 1 - t) / .10) ** 2); lip = smooth(0, .22, t) * smooth(1.0, .55, t)
    g = norm01(fnoise(N, 1.8, 553, ax=.8, ay=2.2)); cr = smooth(.74, .95, norm01(fnoise(N, 1.5, 554, ax=.6, ay=5, lo=12))) * (1 - ring); b = mix(C(112, 100, 84), C(172, 160, 140), g * .6 + lip * .4) * shade[..., None]; b = mix(b, C(66, 55, 44), ring * .72); b = mix(b, C(50, 41, 33), cr * .85); al = smooth(.55, .8, norm01(fnoise(N, 2.4, 555))); b = mix(b, C(98, 104, 74), al * .38); d, _ = worley(N, 60, 556); li = smooth(22, 12, d[..., 0] + g * 20); b = mix(b, C(196, 196, 180), li * .5)
    save('j_palm', b); nrm('j_palm', lip * .55 - ring * .45 + g * .22 - cr * .5, 5); print('j_palm')
def root():
    """Lianas and roots: strands twisted around each other."""
    y = np.arange(N)[:, None] / N; x = np.arange(N)[None] / N; w = fnoise(N, 2.4, 561) * .012; s = (y * 9 + x * 2 + w * 9) % 1; st = np.sin(np.pi * s) ** .7; f = norm01(fnoise(N, 1.4, 562, ax=.45, ay=3.4, lo=10)); g = norm01(fnoise(N, 2.2, 563)); b = mix(C(58, 45, 33), C(140, 118, 92), st * .55 + f * .35 + g * .1); mo = smooth(.58, .75, norm01(fnoise(N, 2.2, 564)) * .75 + st * .25); mf = norm01(fnoise(N, .9, 565, lo=50)); b = mix(b, mix(C(48, 58, 24), C(104, 116, 54), mf), mo * .8); save('j_root', b); nrm('j_root', st * .8 + f * .3 + mo * mf * .4, 5); print('j_root')
def bamboo_():
    """Green cane: a ring at every joint, pale dust below it."""
    x = np.arange(N)[None] / N * np.ones((N, 1)); t = (x * 2) % 1; g = norm01(fnoise(N, 2.2, 571, ax=.4, ay=2.5)); r = np.random.default_rng(572); col = np.interp((np.arange(N) / N * 32) % 32, np.arange(33), np.append(v := r.random(32), v[0]))[:, None]; b = mix(C(74, 104, 38), C(142, 158, 74), g * .6 + col * .4); b = mix(b, C(190, 176, 96), smooth(.80, 1., col) * .5); ring = np.exp(-((t - .5) / .012) ** 2); dust = smooth(.44, .49, t) * (t < .5); b = mix(b, C(186, 190, 164), dust * .6); b = mix(b, C(82, 66, 40), ring * .85); b = mix(b, C(112, 104, 78), smooth(.7, .9, norm01(fnoise(N, 2., 573))) * .4); save('j_bamboo', b); nrm('j_bamboo', np.exp(-((t - .5) / .022) ** 2) * 1.2 - ring * .8 + g * .1, 6); print('j_bamboo')
if __name__ == '__main__':
    F = dict(floor=floor, green=green, path=path, sand=sand, bark=bark, palm=palm, root=root, bamboo=bamboo_)
    for n in sys.argv[1:] or F: F[n]()
