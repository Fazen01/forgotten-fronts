"""Ground of the northern island in May: short sheep-bitten turf, grey gravel road, crowberry heath, wet peat, streaked gneiss with lichen, white shell sand, last year's grass. python tools/gen/lofoten_ground.py [grass road heath mud rock beach dry]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hill_ground import *
from burma_ground import blades as tufts, pebbles as stones
PAL.update({
    'turf': (C3(.040, .078, .022), C3(.130, .200, .058), C3(.24, .32, .12)), 'turf dry': (C3(.130, .125, .050), C3(.340, .320, .150), C3(.40, .38, .20)), 'bent': (C3(.270, .225, .125), C3(.600, .520, .330), C3(.55, .47, .30)),
    'heath': (C3(.050, .046, .026), C3(.150, .125, .060), C3(.20, .18, .09)), 'heathred': (C3(.105, .040, .026), C3(.260, .105, .060), C3(.28, .14, .08)), 'crowberry': (C3(.034, .058, .026), C3(.096, .140, .058), C3(.15, .20, .09)), 'reindeer': (C3(.420, .430, .360), C3(.720, .730, .640), C3(.7, .7, .62)),
    'gneiss': (C3(.120, .125, .130), C3(.330, .340, .345), C3(.3, .31, .32)), 'gneiss pale': (C3(.300, .300, .295), C3(.560, .560, .545), C3(.5, .5, .5)), 'shell': (C3(.560, .530, .480), C3(.860, .840, .790), C3(.8, .78, .72)), 'kelp': (C3(.050, .034, .014), C3(.180, .110, .036), C3(.24, .15, .06)),
})
def nbed(seed, lo, hi, g=.7): b, h = earth(seed, C(*lo), C(*hi), g); return bed(seed + 1, b, h), h
def cushions(c, n, r, pals, dark=(.6, 1.05), h=.4, leaf=(5, 11)):
    """Low round cushions of tiny leaves."""
    R = c.R
    for _ in range(n):
        x, y, q = R.uniform(0, N), R.uniform(0, N), R.uniform(*r); p = str(R.choice(pals)); m = int(q * q * .10)
        for _k in range(m): a, d = R.uniform(0, 6.28), q * np.sqrt(R.random()); c.leaf(x + d * np.cos(a), y + d * np.sin(a), R.uniform(0, 6.28), R.uniform(*leaf), R.uniform(2.4, 4.4), 'ovate', p, np.clip(R.normal(.5, .25), 0, 1), tuple(R.normal(0, .3, 2)), 0, .2, .2, (0, 0, 0), .1, .8, ao=.3, blur=1.8, dark=R.uniform(*dark) * (.72 + .28 * d / q), h=h * (1.25 - .5 * d / q))
def grass():
    """Turf that sheep keep short: cool green, a little dead grass between, crowberry and a stone here and there."""
    c, h = nbed(7011, (48, 46, 32), (92, 88, 62)); stones(c, 70, (6, 16), ('gneiss', 'gneiss pale'), (.7, 1.05), .3); tufts(c, 5200, (11, 26), (2.0, 3.4), ('turf', 'turf', 'turf', 'turf dry'), None, (.45, .95), (.1, .6)); tufts(c, 2300, (12, 30), (1.9, 3.2), ('turf', 'turf dry', 'bent'), None, (.82, 1.15), (.5, .95), .5, 4); cushions(c, 9, (18, 38), ('crowberry', 'heath'), h=.5); cover(c, 'nf_grass', h, .88, 4, 1.05)
def road():
    """Road of crushed stone: cool grey, two worn lanes come from the tracks."""
    c, h = nbed(7021, (106, 104, 100), (176, 172, 164), .5); stones(c, 4200, (4, 11), ('gneiss', 'gneiss pale', 'gneiss pale'), (.9, 1.4), .22); stones(c, 420, (10, 20), ('gneiss', 'gneiss pale'), (.85, 1.3), .4); tufts(c, 50, (10, 24), (2.0, 3.2), ('turf', 'turf dry'), tuft=4); cover(c, 'nf_road', h, .8, 4, 1.03)
def heath():
    """Heath: crowberry, heather that has just lost its winter red, pale reindeer moss."""
    c, h = nbed(7031, (46, 36, 26), (88, 70, 50)); stones(c, 60, (6, 18), ('gneiss', 'gneiss pale'), (.6, 1.), .3); tufts(c, 1500, (12, 34), (2.0, 3.4), ('heath', 'bent', 'heath'), None, (.5, .95), (.1, .5)); cushions(c, 120, (24, 58), ('heath', 'heathred', 'crowberry', 'crowberry', 'heath'), (.55, 1.05), .5); cushions(c, 16, (12, 26), ('reindeer',), (.7, 1.), .55, (4, 8)); cover(c, 'nf_heath', h, .92, 5, 1.08)
def mud():
    """Peat and wet earth."""
    n1, n2 = norm01(fnoise(N, 2.2, 7041)), norm01(fnoise(N, 1.3, 7042, lo=14)); h = norm01(n1 * .6 + n2 * .25); c = bed(7043, mix(C(40, 32, 25), C(98, 80, 62), np.clip(h * .8 + n2 * .2, 0, 1)), h); stones(c, 260, (5, 18), ('gneiss', 'gneiss pale'), (.65, 1.05), .35); crumbs(c, 420, (5, 14), ('heath', 'kelp', 'bent'), (.6, 1.)); tufts(c, 60, (12, 28), (2.0, 3.4), ('turf', 'bent'), tuft=4); cover(c, 'nf_mud', h, .8, 6, 1.0)
def rock():
    """Gneiss: bands of dark and pale grey that wave, white veins, cracks, black streaks where water runs, yellow-green and orange lichen. V = up."""
    n1, n2, n3 = (norm01(fnoise(N, b, q, lo=l)) for b, q, l in ((2.3, 7051, 1), (2.0, 7052, 4), (1.5, 7053, 14))); sm_ = lambda *a, k=5, **q: (lambda v: (v - v.mean()) / v.std())(GF(fnoise(N, *a, **q), k)); wave = sm_(2.4, 7054, lo=1) * 34 + sm_(2.1, 7055, lo=5, k=3) * 9
    Y = YY + wave + XX * 0; band = .5 + .5 * np.sin(Y / N * 6.2832 * 9 + 1.4 * sm_(2.2, 7056, lo=2)); fine = .5 + .5 * np.sin(Y / N * 6.2832 * 31 + 2.2 * sm_(2.0, 7057, lo=3)); h = .34 * GF(band, 2) + .10 * fine + .34 * n1 + .16 * n2 + .08 * n3
    # cracks: long ones that cut the rock into blocks
    d, idx = worley(N, 26, 7058); jx, jy = ((sm_(2.1, 7059 + q * 40, lo=3, k=2.5) * 11 + sm_(1.8, 7065 + q * 40, lo=12, k=1.5) * 3).astype(int) for q in (0, 1)); at = ((YY.astype(int) + jy) % N, (XX.astype(int) + jx) % N); d, idx = d[at], idx[at]; dd = d[..., 1] - d[..., 0]; big = smooth(8.5, 1.5, GF(dd, 1.2) + 4 * sm_(2.0, 7066, lo=4)); d2, _ = worley(N, 190, 7060); small = smooth(2.6, .6, d2[..., 1] - d2[..., 0] + 2 * sm_(2.0, 7061, lo=10, k=2)) * smooth(.45, .7, n1); face = np.random.default_rng(7).random(64)[idx[..., 0] % 64]; h = GF(h + .30 * face - .55 * big - .22 * small, .8)
    c = mix(C(92, 95, 98), C(172, 172, 168), np.clip(.55 * band + .25 * n2 + .22 * fine * n1, 0, 1)); c = c * (.86 + .24 * face)[..., None]; vein = smooth(.955, .985, .5 + .5 * np.sin(Y / N * 6.2832 * 4 + 2.6 * sm_(2.3, 7062, lo=2))) * smooth(.4, .7, n2); c = mix(c, C(222, 219, 210), vein * .75); c = mix(c, C(150, 118, 92), smooth(.66, .92, norm01(fnoise(N, 2.0, 7063, lo=2))) * .34); run = norm01(GF(fnoise(N, 2.3, 7064, ax=.5, ay=3.5, lo=1), 3)); c = mix(c, C(48, 50, 52), smooth(.55, .92, run) * .45); c = c * (.86 + .22 * n3)[..., None]; c = c * (1 - .55 * big - .28 * small)[..., None]
    dark = np.clip((GF(h, 14) - h) * 1.3 + (GF(h, 3) - h) * .9, -.35, .5); c = c * (1 - dark)[..., None]
    for q, (col, t, k) in enumerate(((C(168, 172, 96), .70, .62), (C(196, 138, 62), .80, .6), (C(206, 208, 200), .72, .5), (C(58, 60, 56), .70, .5))): spot = norm01(fnoise(N, 1.5, 7070 + q, lo=9)) * .6 + norm01(fnoise(N, 2.0, 7080 + q, lo=2)) * .4; c = mix(c, col, smooth(t, t + .07, spot) * (1 - big) * k)
    k = bed(7090, np.clip(c, 0, 1), h); out_(k, 'nf_rock', h, 8.)
def beach():
    """White shell sand, a line of kelp, small shells; under water it looks turquoise."""
    n1, n2, n3 = norm01(fnoise(N, 2.2, 7101)), norm01(fnoise(N, 1.2, 7102, lo=20)), norm01(fnoise(N, .7, 7103, lo=80)); wob = GF(fnoise(N, 2.2, 7104, lo=2), 6); wob = wob / wob.std() * 9; rip = .5 + .5 * np.sin((YY + wob) / N * 6.2832 * 26); h = norm01(.35 * n1 + .22 * GF(rip, 2) * smooth(.3, .6, n1) + .1 * n2 + .05 * n3); c = bed(7105, mix(C(196, 184, 160), C(242, 236, 220), np.clip(.25 + .5 * h + .22 * n3, 0, 1)), h); stones(c, 420, (3, 8), ('shell', 'shell', 'gneiss pale'), (.95, 1.2), .3); stones(c, 26, (9, 22), ('gneiss', 'gneiss pale'), (.8, 1.1), .5); crumbs(c, 150, (5, 16), ('kelp', 'shell'), (.7, 1.1), .3); cover(c, 'nf_beach', h, .8, 4, 1.0)
def dry():
    """Last year's grass, bleached and pressed flat by the snow, green coming through."""
    c, h = nbed(7111, (58, 50, 34), (112, 98, 68), .8); tufts(c, 2200, (16, 40), (2.2, 3.6), ('turf', 'turf dry', 'turf'), None, (.45, .9), (.15, .5), .6); tufts(c, 3000, (24, 62), (2.0, 3.6), ('bent', 'bent', 'turf dry'), None, (.62, 1.08), (.45, .9), .8, 4); cushions(c, 6, (18, 34), ('crowberry', 'heathred'), h=.6); cover(c, 'nf_dry', h, .88, 4, 1.04)
if __name__ == '__main__':
    G = {'grass': grass, 'road': road, 'heath': heath, 'mud': mud, 'rock': rock, 'beach': beach, 'dry': dry}
    for k in sys.argv[1:] or G: G[k]()
