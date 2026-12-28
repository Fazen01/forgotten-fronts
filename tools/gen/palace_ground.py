"""Ground of the palace park in October: clipped lawn with fallen leaves, pale gravel, a deep carpet of maple and lime leaves, mud, a mown meadow, garden soil, the bed of the pond, long dry grass. python tools/gen/palace_ground.py [grass road floor mud field bed dry]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jungle_ground as J
from jungle_ground import *
from burma_ground import blades, pebbles
PAL.update({
    'lawn': (C3(.030, .070, .012), C3(.120, .200, .040), C3(.24, .34, .09)), 'lawn dry': (C3(.120, .120, .030), C3(.330, .320, .110), C3(.40, .40, .16)), 'straw3': (C3(.250, .190, .085), C3(.600, .490, .270), C3(.55, .45, .25)),
    'limeleaf': (C3(.420, .260, .012), C3(.860, .640, .070), C3(.85, .65, .16)), 'mapleleaf': (C3(.360, .070, .010), C3(.800, .270, .030), C3(.80, .36, .10)), 'maplered': (C3(.260, .022, .010), C3(.620, .090, .030), C3(.62, .16, .07)), 'oakleaf': (C3(.120, .060, .024), C3(.380, .220, .100), C3(.40, .26, .14)), 'greenleaf': (C3(.110, .140, .016), C3(.330, .380, .060), C3(.40, .46, .12)),
})
FALL = ('limeleaf', 'limeleaf', 'limeleaf', 'mapleleaf', 'oakleaf', 'maplered', 'greenleaf')
def maple(c, x, y, a, s, pal, k, dark, h, brown):
    """Five pointed lobes from one stalk."""
    R = c.R; tilt = tuple(R.normal(0, .22, 2))
    for da, l in ((-1.75, .50), (1.75, .50), (-.86, .84), (.86, .84), (0, 1.)): c.leaf(x, y, a + da, s * l, s * .46 * (.8 + .2 * l), 'lance', pal, np.clip(k + R.normal(0, .06), 0, 1), tilt, R.normal(0, .06), .4, R.uniform(-.2, .3), (5, .7, .3), .05, .7, brown=brown, dark=dark, ao=.35, blur=5., h=h)
    c.stem([(x, y), (x - s * .75 * np.cos(a + R.normal(0, .3)), y - s * .75 * np.sin(a + R.normal(0, .3)))], 1.7, 1.2, 'wood', .6, .3)
def fallen(c, n, size, pals=FALL, tint=(.75, 1.1), h=.5, maples=.4, where=None):
    R = c.R
    for i in range(n):
        x, y = R.uniform(0, N), R.uniform(0, N)
        if where is not None and where[int(y), int(x)] < R.random(): continue
        z = i / n; pal = str(R.choice(pals)); L = R.uniform(*size); d = R.uniform(*tint) * (.80 + .20 * z); b = (R.random() < .4) * R.uniform(0, .5); k = np.clip(R.normal(.5, .24), 0, 1)
        if R.random() < maples and pal != 'oakleaf': maple(c, x, y, R.uniform(0, 6.28), L * .62, pal, k, d, h, b)
        else: c.leaf(x, y, R.uniform(0, 6.28), L, L * R.uniform(.55, .78), 'ovate', pal, k, tuple(R.normal(0, .28, 2)), R.normal(0, .12), R.uniform(.2, .6), R.uniform(-.7, .4), (int(R.integers(6, 10)), .9, .28), .05, .55, brown=b, eaten=(R.random() < .2) * .2, dark=d, ao=.5, blur=5., h=h)
def grass():
    """Lawn that nobody has cut since summer: thick, green, wet, with yellow leaves in it."""
    b, h = earth(2101, C(48, 44, 24), C(98, 88, 52), .7); c = bed(2102, b, h); blades(c, 4200, (14, 34), (2.4, 4.0), ('lawn', 'lawn', 'lawn', 'lawn dry'), None, (.45, .95), (.1, .6)); blades(c, 1500, (18, 42), (2.2, 3.8), ('lawn', 'lawn dry', 'straw3'), None, (.85, 1.2), (.6, .95), .5, 4); fallen(c, 42, (22, 42), h=.95); cover(c, 'pa_grass', h, .9, 4, 1.08)
def road():
    """Raked gravel of the park ways: pale, warm, fine, with leaves blown over it."""
    b, h = earth(2111, C(140, 122, 98), C(206, 188, 158), .5); c = bed(2112, b, h); pebbles(c, 3600, (4, 10), ('stone', 'pale', 'pale'), (.95, 1.45), .2); pebbles(c, 420, (9, 17), ('stone', 'pale'), (.95, 1.4), .36); crumbs(c, 260, (4, 11), ('oakleaf', 'straw3', 'dead'), (.7, 1.1), .3); blades(c, 34, (14, 30), (2.2, 3.4), ('lawn', 'lawn dry'), tuft=4); fallen(c, 26, (20, 38), h=.75); cover(c, 'pa_road', h, .8, 3.4, 1.04)
def floor():
    """Under the old trees: leaves upon leaves, gold and red, hardly any grass."""
    b, h = earth(2121, C(52, 36, 22), C(104, 74, 46)); c = bed(2122, b, h); crumbs(c, 900, (6, 16), ('dead', 'oakleaf', 'wood'), (.5, .9)); fallen(c, 900, (26, 50), ('oakleaf', 'oakleaf', 'limeleaf', 'mapleleaf'), (.40, .75), .25, .3); twigs(c, 14, (80, 240), (1.4, 3.2), ('wood', 'grey'), h=.45); blades(c, 260, (18, 38), (2.2, 3.6), ('lawn', 'lawn dry'), None, (.7, 1.05), (.3, .6)); fallen(c, 760, (28, 56), tint=(.62, 1.02), h=.55); fallen(c, 200, (32, 60), ('limeleaf', 'limeleaf', 'mapleleaf', 'maplered', 'greenleaf'), (.95, 1.18), .9, .6); cover(c, 'pa_floor', h, .95, 4, 1.10)
def mud():
    """Trodden earth of the paddock and the shell holes: dark, wet, hoof prints."""
    n1, n2 = norm01(fnoise(N, 2.2, 2131)), norm01(fnoise(N, 1.4, 2132, lo=14)); h = n1 * .6 + n2 * .18; R0 = np.random.default_rng(2133); yy, xx = np.mgrid[0:N, 0:N]
    for _ in range(34):
        x, y, a = R0.uniform(0, N), R0.uniform(0, N), R0.uniform(0, 6.28); dx, dy = (xx - x + N / 2) % N - N / 2, (yy - y + N / 2) % N - N / 2; u, v = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a); d = np.hypot(u / 21, v / 18); shoe = np.exp(-((d - 1) / .22) ** 2) * (u > -14); h = h - .20 * shoe - .07 * (d < 1); h = h + .08 * np.exp(-((d - 1.5) / .25) ** 2)
    h = norm01(h); b = mix(C(56, 43, 31), C(124, 99, 73), np.clip(h * .8 + n2 * .2, 0, 1)); c = bed(2134, b, h); crumbs(c, 420, (5, 14), ('dead', 'oakleaf', 'straw3'), (.6, 1.)); pebbles(c, 200, (5, 14), tint=(.7, 1.1), h=.3); blades(c, 60, (14, 30), (2.2, 3.6), ('lawn', 'lawn dry'), tuft=4); fallen(c, 22, (24, 42), ('oakleaf', 'limeleaf', 'mapleleaf'), (.6, .95), .6); cover(c, 'pa_mud', h, .8, 6, 1.0)
def field():
    """Beds of the kitchen garden: dark dug soil in lumps, a little straw, weeds."""
    b, h = earth(2141, C(54, 39, 26), C(118, 88, 60), 1.4); c = bed(2142, b, h); crumbs(c, 500, (5, 14), ('dead', 'straw3', 'oakleaf'), (.6, 1.)); blades(c, 160, (12, 28), (2.4, 4.), ('lawn', 'lawn'), None, (.7, 1.1), (.4, .8)); sprouts(c, 26, (14, 26)); fallen(c, 26, (22, 40), h=.8); cover(c, 'pa_field', h, .85, 6, 1.0)
def bedl():
    """Shore and bed of the pond: grey silt, black leaves, weed."""
    n1, n2 = norm01(fnoise(N, 2.2, 2151)), norm01(fnoise(N, 1.2, 2152, lo=18)); h = norm01(n1 * .6 + n2 * .3); b = mix(C(70, 62, 46), C(132, 118, 90), np.clip(h * .7 + n2 * .3, 0, 1)); c = bed(2153, b, h); pebbles(c, 420, (5, 14), ('stone', 'pale'), (.7, 1.1)); fallen(c, 230, (26, 48), ('oakleaf', 'oakleaf', 'limeleaf'), (.40, .75), .35); twigs(c, 14, (60, 200), (1.5, 3.4), ('wood', 'grey'), h=.4); blades(c, 300, (18, 46), (2.2, 3.8), ('waterweed', 'moss'), None, (.6, 1.1), (.2, .5), .5); fallen(c, 36, (26, 46), h=.7); cover(c, 'pa_bed', h, .8, 5, 1.0)
def dry():
    """Meadow that was not mown: long pale grass, fallen over, green at the bottom."""
    b, h = earth(2161, C(62, 52, 30), C(120, 100, 62), .8); c = bed(2162, b, h); blades(c, 2000, (20, 50), (2.4, 4.0), ('lawn', 'lawn dry', 'lawn'), None, (.45, .9), (.15, .5), .6); blades(c, 2600, (26, 70), (2.2, 3.8), ('straw3', 'straw3', 'lawn dry'), None, (.65, 1.12), (.45, .9), .8, 4); fallen(c, 34, (22, 42), h=.95); cover(c, 'pa_dry', h, .88, 4, 1.05)
if __name__ == '__main__':
    G = {'grass': grass, 'road': road, 'floor': floor, 'mud': mud, 'field': field, 'bed': bedl, 'dry': dry}
    for k in sys.argv[1:] or G: G[k]()
