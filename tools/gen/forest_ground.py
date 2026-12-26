"""Bark and floor of the northern forest. python tools/gen/forest_ground.py [spruce beech birch pine wood needles leaves moss mud bed]
Bark: along the picture = up the tree. Floors: the blue channel of the slopes holds the height, so that one ground lies on top of the next."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forest  # its colours
from jungle_ground import *
import jungle_ground as G_
def flakes(R, count, up, side, seed):
    """Thin scales that lie over each other like shingles, thrown one after the other. Gives height, a tone for every flake and the shadow under its rim."""
    H = np.zeros((N, N)); tone = np.full((N, N), .3); dark = np.zeros((N, N)); w1, w2 = norm01(fnoise(N, 2.5, seed, lo=9)) - .5, norm01(fnoise(N, 2.5, seed + 1, lo=9)) - .5
    for k in range(count):
        a, c = up * R.uniform(.55, 1.35), side * R.uniform(.6, 1.3); m = int(max(a, c) * 1.5) + 4; cx, cy = R.integers(0, N, 2); g = np.arange(-m, m + 1); X, Y = np.meshgrid(g, g); xi, yi = (cx + g) % N, (cy + g) % N; ix = np.ix_(yi, xi); t = R.normal(0, .35); x = X * np.cos(t) + Y * np.sin(t) + w1[ix] * a * 1.5; y = -X * np.sin(t) + Y * np.cos(t) + w2[ix] * c * 1.5
        q = (np.abs(x / a) ** 2.6 + np.abs(y / c) ** 2.6) ** (1 / 2.6); d = (1 - q) * min(a, c); on = smooth(-.6, .9, d); sh = smooth(-5, 0, d) * (1 - on); lift = R.uniform(.35, 1.); tilt = (x / a) * -.22 + smooth(4.5, 0, d) * .16  # the lower rim stands off a little
        H[ix] = H[ix] * (1 - on) + (H[ix] * .55 + .30 * lift + tilt) * on; tone[ix] = tone[ix] * (1 - on) + R.random() * on; dark[ix] = np.maximum(dark[ix] * (1 - on), sh * lift * smooth(.2, -.6, x / a) * .9)
    return norm01(H), tone, dark
def spruce():
    """Old spruce: thin flakes, grey outside and reddish where one has come off, with a little lichen and green film."""
    R = np.random.default_rng(611); h, t, dark = flakes(R, 7800, 17, 13, 612); g = norm01(fnoise(N, 2.1, 613, ax=1.6, ay=.6)); f = norm01(fnoise(N, 1.2, 614, lo=40)); st = norm01(fnoise(N, 1.4, 618, ax=5., ay=.5, lo=10)); h = h * .8 + f * .10 + st * .12
    b = mix(C(80, 67, 57), C(146, 131, 117), np.clip(t * .56 + g * .22 + f * .22, 0, 1)); b = mix(b, C(122, 84, 62), smooth(.84, .97, t) * .42); b = mix(b, C(38, 30, 26), dark * .85); b = mix(b, C(70, 59, 51), smooth(.55, .85, st) * .30); q = norm01(fnoise(N, 2.2, 615)); d2, _ = worley(N, 60, 616); li = smooth(30, 12, d2[..., 0] + f * 30 + g * 14) * smooth(.45, .62, q); b = mix(b, mix(C(126, 133, 114), C(166, 172, 150), f), li * .6); al = smooth(.56, .82, norm01(fnoise(N, 2.4, 617))); b = mix(b, C(88, 92, 66), al * .30)
    save('f_spruce', b); nrm('f_spruce', h * .9 + li * .08, 3.2); print('f_spruce')
def beech():
    """Smooth silver bark: fine wrinkles across, old eyes where branches were, green film, white lichen."""
    g = norm01(fnoise(N, 2.3, 621)); w = norm01(fnoise(N, 1.6, 622, ax=4.2, ay=.6, lo=8)); f = norm01(fnoise(N, 1.1, 623, lo=60)); b = mix(C(70, 69, 63), C(124, 122, 112), g * .55 + f * .25 + w * .2); wr = smooth(.74, .96, w); b = mix(b, C(74, 73, 66), wr * .5); h = g * .25 - wr * .35 + f * .10; y, x = np.mgrid[0:N, 0:N]; R = np.random.default_rng(624)
    for _ in range(5):
        cx, cy, k = R.uniform(0, N), R.uniform(0, N), R.uniform(.7, 1.3); dx = (x - cx + N / 2) % N - N / 2; dy = (y - cy + N / 2) % N - N / 2; q = np.hypot(dx / (17 * k), dy / (34 * k)); ring = np.exp(-((q - 1) / .22) ** 2) + .6 * np.exp(-((q - 1.6) / .2) ** 2); b = mix(b, C(62, 58, 51), np.clip(ring, 0, 1) * .55); b = mix(b, C(84, 78, 68), smooth(1, .5, q) * .6); h = h + ring * .35 - smooth(1, .3, q) * .3
    al = smooth(.46, .74, norm01(fnoise(N, 2.2, 625, ax=.6, ay=1.4))); b = mix(b, C(68, 74, 50) * (.8 + .4 * f)[..., None], al * .40); d, _ = worley(N, 54, 626); li = smooth(36, 24, d[..., 0] + g * 30) * smooth(.4, .55, norm01(fnoise(N, 2.4, 627))); b = mix(b, C(152, 156, 144), li * .5); save('f_beech', b); nrm('f_beech', h + li * .06, 4.5); print('f_beech')
def birch():
    """White paper bark, dark dashes across, black cracks low down."""
    g = norm01(fnoise(N, 2.2, 631)); f = norm01(fnoise(N, 1.2, 632, ax=3., ay=.7, lo=30)); b = mix(C(202, 196, 184), C(238, 234, 224), g * .6 + f * .4); b = mix(b, C(214, 178, 150), smooth(.62, .9, norm01(fnoise(N, 2.3, 633))) * .35); R = np.random.default_rng(634); h = f * .15; y, x = np.mgrid[0:N, 0:N]
    for _ in range(150): cx, cy = R.uniform(0, N), R.uniform(0, N); L, W = R.uniform(14, 70), R.uniform(1.6, 4.2); dx = np.abs((x - cx + N / 2) % N - N / 2); dy = np.abs((y - cy + N / 2) % N - N / 2); m = np.clip(1.2 - np.hypot(dx / W, dy / L), 0, 1); b = mix(b, C(58, 50, 45), np.clip(m * 3, 0, 1) * .85); h = h - m * .5
    cr = smooth(.80, .92, norm01(fnoise(N, 1.9, 635, ax=.6, ay=1.8))); b = mix(b, C(44, 38, 34), cr * .9); peel = smooth(.86, .97, norm01(fnoise(N, 1.4, 636, ax=4, ay=.8, lo=12))); b = mix(b, C(250, 246, 238), peel * .6); save('f_birch', b); nrm('f_birch', h - cr * .8 + peel * .5, 4.5); print('f_birch')
def pine():
    """Long plates of grey-brown and red-brown scales, with narrow cracks that run up the trunk. No loud pattern: from ten steps away it has to look like one colour."""
    y, x = np.mgrid[0:N, 0:N]; soft = lambda q, k: (lambda v: (v - v.mean()) / v.std())(ndi.gaussian_filter(fnoise(N, 2.0, q), k, mode='wrap')); w1, w2 = soft(646, 5), soft(647, 5); d, cell = worley(N, 250, 641); X = ((x + w1 * 7) % N).astype(int); Y = ((y + w2 * 22) % N).astype(int)
    # plates twice as tall as wide: the picture is taken from two columns of a squeezed one
    sq = lambda q: np.concatenate([q[:, ::2], q[:, ::2]], 1); d, cell = sq(d), sq(cell); d, cell = d[Y, X], cell[Y, X]; r = np.random.default_rng(642).random(int(cell.max()) + 1); e = d[..., 1] - d[..., 0]; lip = smooth(1, 15, e + (norm01(fnoise(N, 1.2, 649, ax=.5, ay=2., lo=24)) - .5) * 9); lay = norm01(fnoise(N, 1.4, 644, ax=.6, ay=1.6, lo=12)); st = np.floor(lay * 6) / 6; t = r[cell[..., 0]]; fine = norm01(fnoise(N, 1.0, 648, lo=50)); big = norm01(fnoise(N, 2.4, 645))
    b = mix(C(112, 78, 57), C(146, 110, 86), np.clip(t * .30 + st * .45 + fine * .25, 0, 1)); b = mix(b, C(124, 113, 101), smooth(.42, .80, big) * .60); b = mix(b, C(160, 112, 80), smooth(.72, .95, st * .6 + t * .4) * .35); b = mix(b, C(64, 46, 36), (1 - lip) * .72); b = mix(b, C(58, 42, 33), smooth(.80, .95, 1 - lay) * .35); save('f_pine', b); nrm('f_pine', lip * .9 + st * .55 + fine * .12, 6); print('f_pine')
def wood():
    """Freshly torn wood: pale yellow fibres, splinters, dark cracks."""
    f = norm01(fnoise(N, 1.4, 651, ax=.12, ay=4.5, lo=6)); g = norm01(fnoise(N, 2.1, 652, ax=.4, ay=1.6)); fine = norm01(fnoise(N, .9, 653, ax=.10, ay=3.0, lo=40)); b = mix(C(168, 124, 74), C(236, 204, 150), f * .6 + fine * .4); b = mix(b, C(196, 128, 70), smooth(.60, .85, g) * .45); cr = smooth(.80, .95, norm01(fnoise(N, 1.5, 654, ax=.10, ay=4.0, lo=8))); b = mix(b, C(76, 50, 30), cr * .8); b = mix(b, C(120, 104, 82), smooth(.6, .9, norm01(fnoise(N, 2.4, 655))) * .3); save('f_wood', b); nrm('f_wood', f * .9 + fine * .5 - cr * .9, 7); print('f_wood')
AUTUMN = (('copper', .42, .8), ('dead', .18, .7), ('gold', .20, .7), ('bracken', .12, .8), ('dry', .05, .7), ('lemon', .03, .6))
def fallen(c, n, size, tint, h, kinds=AUTUMN, blur=6., rot=.25):
    """Beech leaves: all of one shape, in every colour from gold to brown."""
    R = c.R; w = np.array([k[1] for k in kinds]); w = w / w.sum()
    for i in range(n): z = i / n; L = R.uniform(*size); pal, _, kk = kinds[int(R.choice(len(kinds), p=w))]; c.leaf(R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.28), L, L * R.uniform(.50, .64), 'ovate', pal, R.uniform(0, kk), tuple(R.normal(0, .36, 2)), R.normal(0, .14), R.uniform(.1, .6), R.uniform(-1.0, .6), (7, .85, .24), .06, .5, brown=.25 * R.random(), eaten=(R.random() < rot) * R.uniform(.05, .25), dark=R.uniform(*tint) * (.78 + .22 * z), ao=.55, blur=blur * min(1, L / 50) + 1.2, h=h * R.uniform(.6, 1.2))
def straw_(c, n, L, pals, dark=(.6, 1.1), h=.2):
    """Fallen needles, millions of them: short strokes criss-cross."""
    R = c.R
    for i in range(n): z = i / n; l = R.uniform(*L); c.leaf(R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.28), l, R.uniform(1.5, 2.4), 'pin', str(R.choice(pals)), R.random(), tuple(R.normal(0, .35, 2)), R.normal(0, .1), .4, .1, (0, 0, 0), .001, .1, dark=R.uniform(*dark) * (.6 + .4 * z), ao=.26, blur=1.2, h=h * (.4 + .6 * z))
def cushions(c, spots, dense, reach, h=.34):
    """Cushions of moss, round and full."""
    R = c.R
    for _ in range(spots):
        x, y, r = R.uniform(0, N), R.uniform(0, N), R.uniform(*reach); n = int(dense * r * r)
        for i in range(n): a, q = R.uniform(0, 6.28), np.sqrt(1 - i / n) * (1 + .22 * np.sin(3 * i * .37 + r)); L = R.uniform(4, 9); c.leaf(x + np.cos(a) * r * q, y + np.sin(a) * r * q, a + R.normal(0, .6), L, L * .5, 'ovate', 'moss', np.clip(R.normal(.85 - .5 * q, .2), 0, 1), (np.cos(a) * q * .5, np.sin(a) * q * .5), 0, .2, .2, (0, 0, 0), .1, .8, ao=.16, blur=1.4, dark=1.1 - .5 * q, h=h * (1.3 - .7 * q))
def grass():
    """The bald ridges in November: pale beaten grass, still green below, wet earth between."""
    b, h = earth(1651, C(44, 34, 23), C(96, 75, 50)); c = bed(1652, b, h); R = c.R; g0 = norm01(fnoise(N, 2.2, 1653)); g1 = norm01(fnoise(N, 2.4, 1654))
    for i in range(15000):
        x, y = R.uniform(0, N), R.uniform(0, N); z = i / 15000; g = g0[int(y), int(x)]
        if g < .20 + .15 * R.random(): continue
        L = R.uniform(14, 44) * (.7 + .5 * g); a = 6.28 * g1[int(y), int(x)] * 1.5 + R.normal(0, .7); pal = 'straw' if R.random() < .30 + .40 * z else 'grass' if R.random() < .7 else 'dry'; c.leaf(x, y, a, L, R.uniform(2., 4.), 'blade', pal, np.clip(R.normal(.4, .25), 0, 1), tuple(R.normal(0, .28, 2)), R.normal(0, .3), .3, .1, (0, 0, 0), .1, .8, ao=.20, blur=1.8, dark=.42 + .55 * z, h=.12 + .5 * z * g)
    fallen(c, 26, (30, 46), (.6, 1.), .7); cover(c, 'f_grass', h, .8, 4, 1.0)
def needles():
    """Under dark spruces: a brown bed of needles, cones, dead twigs, cushions of moss."""
    b, h = earth(1601, C(30, 21, 15), C(74, 52, 36), .7); c = bed(1602, b, h); R = c.R; straw_(c, 15000, (9, 19), ('bracken', 'dead', 'bracken', 'copper', 'wood')); twigs(c, 60, (40, 190), (1., 2.4), ('wood', 'grey', 'deadwood')); cushions(c, 13, .19, (22, 74)); straw_(c, 3600, (9, 18), ('bracken', 'copper', 'dead', 'dry'), (.8, 1.2), .4); fallen(c, 34, (30, 46), (.7, 1.), .5)
    for _ in range(15): forest.cone(c, R.uniform(30, N - 80), R.uniform(30, N - 30), R.uniform(-1.2, 1.2), R.uniform(46, 66), R.uniform(17, 22))
    twigs(c, 24, (90, 300), (1.4, 3.4), ('grey', 'deadwood', 'wood'), h=.6); cover(c, 'f_needles', h, .95, 4, 1.30)
def leaves():
    """Under beeches: a deep rustling carpet of copper and gold."""
    b, h = earth(1611, C(40, 26, 17), C(90, 62, 40)); c = bed(1612, b, h); fallen(c, 700, (30, 50), (.42, .72), .18); twigs(c, 34, (60, 240), (1., 2.6), ('wood', 'grey', 'deadwood'), h=.3); fallen(c, 640, (32, 54), (.62, .95), .36); fallen(c, 330, (34, 58), (.85, 1.12), .58, blur=8); twigs(c, 9, (90, 320), (1.6, 3.6), ('grey', 'deadwood'), h=.8); cover(c, 'f_leaves', h, .9, 4, 1.12)
def moss():
    """Moss, wood sorrel, thin grass, with leaves and needles lying in it."""
    b, h = earth(1621, C(34, 27, 18), C(74, 60, 40)); c = bed(1622, b, h); R = c.R; straw_(c, 2600, (8, 17), ('bracken', 'dead')); g0 = norm01(fnoise(N, 2.2, 1623)); g1 = norm01(fnoise(N, 2.0, 1624))
    for i in range(12500):
        x, y = R.uniform(0, N), R.uniform(0, N); g = g0[int(y), int(x)]; L = R.uniform(5, 12)
        if g > .16 + .18 * R.random(): c.leaf(x, y, R.uniform(0, 6.28), L, L * .46, 'ovate', 'moss', np.clip(R.normal(.30 + .5 * g, .2), 0, 1), tuple(R.normal(0, .4, 2)), 0, .2, .2, (0, 0, 0), .1, .8, ao=.18, blur=1.5, dark=.50 + .6 * g, h=.16 + .2 * g)
    for i in range(1700):
        x, y = R.uniform(0, N), R.uniform(0, N); z = i / 1700; g = g1[int(y), int(x)]; a = R.uniform(0, 6.28); d = .5 + .55 * z; hh = .30 + .4 * z
        if g < .36: L = R.uniform(8, 14); [c.leaf(x, y, a + k * 2.094, L, L * .95, 'oval', 'summer' if R.random() < .7 else 'mid', R.random(), (0, 0), 0, .5, .3, (0, 0, 0), .07, .8, ao=.30, blur=2.6, dark=d, h=hh) for k in range(3)]
        elif g > .66: L = R.uniform(18, 46); [c.leaf(x, y, a + k * .9 + R.normal(0, .3), L * R.uniform(.7, 1.1), R.uniform(2., 3.6), 'blade', 'straw' if R.random() < .5 else 'grass', R.random(), (0, 0), R.normal(0, .4), .3, .1, (0, 0, 0), .1, .8, ao=.24, blur=2., dark=d * .95, h=hh) for k in range(6)]
    fallen(c, 95, (32, 50), (.7, 1.05), .7); straw_(c, 1100, (8, 17), ('bracken', 'copper', 'dry'), (.8, 1.2), .6); twigs(c, 16, (60, 240), (1.2, 2.8), ('grey', 'deadwood'), h=.7); cover(c, 'f_moss', h, .85, 4, 1.05)
def mud():
    """The trail in November: churned wet mud, boot prints, puddly hollows, leaves trodden in."""
    G = lambda a, q: ndi.gaussian_filter(a, q, mode='wrap'); b0, h0 = earth(1631, C(44, 32, 23), C(98, 73, 51)); p = norm01(G(fnoise(N, 2.4, 1632), 4)); fine = norm01(fnoise(N, .7, 1635, lo=70)); ft = G(prints(1633, 46), .9); soft = norm01(G(fnoise(N, 2.0, 1636), 3)); loose = smooth(.55, .8, p); h = np.clip((.32 + .30 * soft + .03 * fine) * (1 - loose) + (.25 + .55 * h0) * loose + ft * .34, 0, 1); wet = np.clip(smooth(.42, .20, G(h, 1.5)) * .9 + smooth(.45, .15, p) * .5, 0, 1); b = mix(mix(C(50, 36, 25), C(104, 77, 53), np.clip(.25 + .5 * soft + .25 * p, 0, 1)) * (.95 + .10 * fine)[..., None], b0, loose * .8); b = b * (1 - .45 * wet)[..., None] * (1 + .25 * np.clip(ft, 0, 1))[..., None]; c = bed(1634, b, h); R = c.R
    for _ in range(240): x, y, L = R.uniform(0, N), R.uniform(0, N), R.uniform(4, 15) * (1 + 1.4 * (R.random() < .08)); c.leaf(x, y, R.uniform(0, 6.28), L, L * R.uniform(.62, .95), 'oval', 'stone', R.random(), (0, 0), 0, 0, 1.15, (0, 0, 0), .001, .1, ao=.50, blur=2.4, dark=R.uniform(.55, 1.0), h=.35)
    straw_(c, 700, (8, 16), ('bracken', 'dead')); fallen(c, 120, (30, 48), (.35, .7), .15, blur=3); twigs(c, 22, (30, 150), (.9, 2.3), ('wood', 'deadwood')); fallen(c, 42, (32, 50), (.7, 1.0), .5); cover(c, 'f_mud', h, .7, 9, 1.0, .5)
def bed_():
    """Bed and banks of the stream: round stones of every size, dark and wet, with leaves caught between them."""
    b, h = earth(1641, C(40, 36, 30), C(92, 82, 66)); c = bed(1642, b, h); R = c.R; PAL.update({'slate': (C3(.040, .044, .046), C3(.150, .155, .155), C3(.2, .2, .2)), 'ochre stone': (C3(.090, .066, .040), C3(.240, .190, .125), C3(.3, .25, .18))})
    for n, lo, hi, t, hh in ((900, 9, 22, .6, .2), (420, 20, 46, .75, .4), (150, 40, 92, .9, .65), (34, 80, 150, 1., .95)):
        for i in range(n): L = R.uniform(lo, hi); c.leaf(R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.28), L, L * R.uniform(.62, .92), 'oval', str(R.choice(['stone', 'slate', 'stone', 'ochre stone'])), R.random(), tuple(R.normal(0, .12, 2)), 0, 0, 1.0, (0, 0, 0), .001, .1, dark=t * R.uniform(.7, 1.15), ao=.62, blur=2 + L * .09, h=hh * R.uniform(.7, 1.1))
    fallen(c, 40, (32, 48), (.6, 1.), .9); cover(c, 'f_bed', h, .9, 4, 1.05, .7)
if __name__ == '__main__':
    F = dict(spruce=spruce, beech=beech, birch=birch, pine=pine, wood=wood, needles=needles, leaves=leaves, moss=moss, mud=mud, bed=bed_, grass=grass)
    for n in sys.argv[1:] or F: F[n]()
