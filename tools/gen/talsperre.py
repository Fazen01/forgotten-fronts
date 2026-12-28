"""Surfaces of the big forest map: the quarry stone of the old dam, and the mud on the bottom of the lake that has been let out. Run: python tools/gen/talsperre.py [stone silt]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forest_ground import *
import china
from china import grid as courses, lichens
T_ = lambda a: a[..., None]; GF = lambda a, s: ndi.gaussian_filter(a, s, mode='wrap')
def stone():
    """Greywacke from the quarry beside the dam, laid in courses of uneven length, lime and moss in the joints, long dark streaks where water runs down. 1024 = 2.8 m."""
    n = N; r = np.random.default_rng(1904); i, e, u, v = courses(9, 4, 1905, 3, 7.0, .5, .72); M = 36; tone = r.random(M); warm = r.random(M); out = r.random(M); fine = norm01(fnoise(n, .9, 1906, lo=40)); mid = norm01(fnoise(n, 1.9, 1907, lo=6)); big = norm01(fnoise(n, 2.4, 1908, lo=1)); drip = norm01(GF(fnoise(n, 2.3, 1909, ax=.8, ay=6, lo=1), (0, 3)))
    ridge = norm01(np.abs(fnoise(n, 1.7, 1910, lo=9))); body = smooth(2 + 4 * mid, 9 + 6 * mid, e + (fine - .5) * 3 + (mid - .5) * 6); face = GF(np.minimum(e, 46) / 46, 3); lean = (u - .5) * (r.random(M) - .5)[i] + (v - .5) * (r.random(M) - .5)[i]
    c = mix(C(96, 92, 85), C(146, 140, 127), T_(np.clip(tone[i] * .7 + mid * .35, 0, 1))); c = mix(c, C(140, 116, 88), T_(smooth(.6, 1, warm)[i] * (.15 + .35 * mid))); c = mix(c, C(92, 95, 97), T_((warm[i] < .2) * .4)); c = c * T_(.72 + .30 * fine + .22 * (ridge - .5)); lime = mix(C(158, 152, 138), C(84, 80, 70), T_(smooth(.32, .66, mid))) * T_(.72 + .4 * fine); c = mix(lime, c, T_(body))
    c = mix(c, C(172, 174, 158) * T_(.8 + .25 * fine), T_(lichens(230, 1911, 6, 30) * smooth(.35, .6, big) * .42)); run = smooth(.56, .92, drip); c = mix(c, c * C(104, 100, 92), T_(run * .36)); c = mix(c, C(196, 192, 178), T_(smooth(.90, .99, norm01(fnoise(n, 2.0, 1912, ax=.35, ay=5, lo=3))) * .35)); green = np.clip(smooth(.55, .8, big * .5 + (1 - body) * .30 + run * .2) * (.4 + .6 * mid), 0, 1); c = mix(c, mix(C(58, 64, 34), C(104, 110, 58), T_(fine)), T_(green * .42))
    h = body * (2.6 + 3.2 * face + 2.2 * out[i] + 3.6 * lean + 1.9 * (ridge - .5) + 1.4 * mid) + fine * .55; dark = np.clip((GF(h, 9) - h) * .12, -.12, .4); save('bruchstein', c * T_(1 - dark)); nrm('bruchstein', GF(h, .8), .95); print('bruchstein')
def silt():
    """Bottom of a lake a few weeks after the water went: grey mud that shrinks into plates and curls up at their edges, pale where it is dry; shells, twigs and small stones. 1024 = 2.7 m."""
    Y, X = np.mgrid[0:N, 0:N]; big = norm01(fnoise(N, 2.3, 1921)); mid = norm01(fnoise(N, 1.9, 1922, lo=5)); fine = norm01(fnoise(N, .9, 1923, lo=45))
    def plates(m, seed, w):
        """Cells round points that keep their distance: cracks of even width, and no slivers."""
        from scipy.spatial import cKDTree
        q = np.random.default_rng(seed); P = np.array([((i + .5 * (j % 2) + q.uniform(.08, .92)) / m * N % N, (j + q.uniform(.08, .92)) / m * N) for j in range(m) for i in range(m)]); A = np.concatenate([P + (dx, dy) for dx in (-N, 0, N) for dy in (-N, 0, N)]); U = np.stack([X + wx, Y + wy], -1).reshape(-1, 2); d, k = cKDTree(A).query(U, 3); k = k % len(P)
        L = lambda n_: np.abs(np.einsum('ij,ij->i', U - (A[kk[:, 0]] + A[kk[:, n_]]) / 2, (A[kk[:, n_]] - A[kk[:, 0]]) / np.linalg.norm(A[kk[:, n_]] - A[kk[:, 0]], axis=1)[:, None])); d, kk = cKDTree(A).query(U, 3); g = np.minimum(L(1), L(2)).reshape(N, N); return smooth(w, w * .35, g), g, q.random(len(P))[kk[:, 0] % len(P)].reshape(N, N)
    wx = GF(fnoise(N, 2.1, 1924, lo=3), 2.5) * 11; wy = GF(fnoise(N, 2.1, 1925, lo=3), 2.5) * 11; c1, g1, t1 = plates(10, 1926, 3.6); c2, g2, t2 = plates(23, 1928, 1.7); c2 = c2 * smooth(.40, .60, mid * .5 + t1 * .6); crack = np.clip(c1 + c2 * .8, 0, 1); curl = GF(smooth(20, 3, g1), 2.) * (1 - c1); dry = np.clip(.18 + .5 * t1 + .45 * big, 0, 1)
    b = mix(C(84, 76, 62), C(158, 147, 124), T_(dry)); b = b * T_(.86 + .20 * fine + .10 * mid) * T_(1 + .10 * curl); b = mix(b, C(34, 30, 24), T_(np.clip(c1 * .86 + c2 * .6, 0, 1))); b = mix(b, C(96, 98, 64), T_(smooth(.66, .9, norm01(fnoise(N, 2.2, 1930)) * .8 + (1 - dry) * .25) * .35)); h = .40 + .20 * t1 + .16 * curl + .08 * mid + .04 * fine - .42 * c1 - .20 * c2
    c = bed(1931, np.clip(b, 0, 1), np.clip(h, 0, 1)); R = c.R; PAL.update({'mussel': (C3(.10, .10, .11), C3(.44, .43, .42), C3(.5, .5, .5)), 'silt stone': (C3(.12, .105, .08), C3(.30, .27, .21), C3(.3, .28, .24))})
    for _ in range(300): L = R.uniform(4, 13); c.leaf(R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.28), L, L * R.uniform(.6, .95), 'oval', 'silt stone', R.random(), tuple(R.normal(0, .1, 2)), 0, 0, 1.0, (0, 0, 0), .001, .1, dark=R.uniform(.7, 1.1), ao=.5, blur=2 + L * .08, h=.45 * R.uniform(.6, 1.1))
    for _ in range(46): L = R.uniform(9, 17); c.leaf(R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.28), L, L * .52, 'ovate', 'mussel', R.random(), tuple(R.normal(0, .2, 2)), 0, .2, .8, (0, 0, 0), .02, .3, dark=R.uniform(.7, 1.1), ao=.5, blur=2.4, h=.5)
    twigs(c, 16, (30, 120), (.9, 2.4), ('deadwood', 'wood')); straw_(c, 420, (10, 34), ('dead', 'hay' if 'hay' in PAL else 'dead'), (.5, 1.), .2); cover(c, 'f_silt', np.clip(h, 0, 1), .8, 9, 1.0, .5)
if __name__ == '__main__': [dict(stone=stone, silt=silt)[k]() for k in (sys.argv[1:] or ['stone', 'silt'])]
