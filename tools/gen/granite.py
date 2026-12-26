"""Close-up pictures for the boulders (boulders.py): Finnish granite with lichen on it, and the moss that lies on top.
python tools/gen/granite.py  -> public/assets/textures/granite.webp, granite_n.webp, rockmoss.webp, rockmoss_n.webp"""
import sys
from forest_ground import *
def granite():
    """Rapakivi that has stood in the rain for ten thousand years: grey, a little red where feldspar shows, fine dark mica, round lichens that grow into each other."""
    f = norm01(fnoise(N, 1.0, 805, lo=60)); g = norm01(fnoise(N, 2.2, 806)); yy, xx = np.mgrid[0:N, 0:N]; w1, w2 = fnoise(N, 1.6, 831, lo=24), fnoise(N, 1.6, 832, lo=24)
    ix, iy = (xx + w1 * 3.2).round().astype(int) % N, (yy + w2 * 3.2).round().astype(int) % N; d, cell = worley(N, 15000, 802); cell = cell[iy, ix]; e = smooth(0, 2., (d[..., 1] - d[..., 0])[iy, ix]); r = np.random.default_rng(803).random(15001)[cell[..., 0]]; r2 = np.random.default_rng(804).random(15001)[cell[..., 0]]
    b = mix(C(132, 122, 114), C(152, 139, 129), r2); b = np.where((r > .42)[..., None], mix(C(124, 124, 121), C(150, 149, 145), r2), b); b = np.where((r > .86)[..., None], mix(C(82, 80, 79), C(100, 97, 94), r2), b); b = ndi.gaussian_filter(b, (.7, .7, 0), mode='wrap')
    b = b * (.95 + .05 * e + .16 * (f - .5))[..., None] * (.84 + .28 * g)[..., None]; b = mix(b, C(112, 100, 86), smooth(.50, .85, norm01(fnoise(N, 2.4, 807))) * .45); b = mix(b, C(92, 92, 88), smooth(.52, .80, norm01(fnoise(N, 2.0, 813))) * .40)  # rust water, dark film of algae
    h = norm01(fnoise(N, 1.7, 808)) * .60 + f * .14 + e * .03 - (r > .86) * .03; pit = smooth(.70, .92, norm01(fnoise(N, 1.2, 809, lo=20))); h = h - pit * .20; b = mix(b, C(74, 70, 65), pit * .40)
    R = np.random.default_rng(812); q = norm01(fnoise(N, 2.2, 810, lo=3)); n1, n2 = norm01(fnoise(N, 1.5, 814, lo=8)) - .5, norm01(fnoise(N, 1.1, 815, lo=30)) - .5; grain = norm01(fnoise(N, .6, 816, lo=50))
    for i in range(330):
        x, y = R.uniform(0, N, 2); k = q[int(y), int(x)]
        if R.random() > (k * 1.5) ** 2: continue
        z = R.random(); size = 7 + 40 * R.random() ** 2.2; dx = (xx - x + N / 2) % N - N / 2; dy = (yy - y + N / 2) % N - N / 2; m = int(size * 1.6 + 10); sel = (np.abs(dx) < m) & (np.abs(dy) < m); dd = np.hypot(dx[sel], dy[sel]) + n1[sel] * size * .75 + n2[sel] * 11; on = smooth(2, -2.5, dd - size); rim = np.exp(-((dd - size + 3.5) / 3.2) ** 2) * on; mid = smooth(size * .55, 0, dd) * (z > .45)
        col = (C(150, 154, 142), C(168, 172, 158), C(104, 105, 96), C(146, 150, 120), C(158, 128, 66))[0 if z < .34 else 1 if z < .60 else 2 if z < .86 else 3 if z < .965 else 4]; v = (.80 + .40 * grain[sel])[..., None] * col; a = on * (.42 + .36 * grain[sel]) * (1 - .55 * mid); a = np.clip(a, 0, 1)[:, None]; b[sel] = b[sel] * (1 - a) + v * a; a = (rim * .35)[:, None]; b[sel] = b[sel] * (1 - a) + np.minimum(v * 1.12, 1) * a; h[sel] += on * (.03 + .09 * grain[sel])
    save('granite', b); nrm('granite', h, 5.0); print('granite', b.mean((0, 1)).round(3))
def moss():
    b, h = earth(821, C(30, 30, 14), C(62, 58, 28)); c = bed(822, b, h); R = c.R; g0 = norm01(fnoise(N, 2.3, 823, lo=3)); PAL.update({'rock moss': (C3(.040, .062, .012), C3(.150, .178, .034), C3(.20, .24, .05)), 'old moss': (C3(.070, .066, .020), C3(.190, .165, .060), C3(.2, .2, .06))})
    for i in range(26000):
        x, y = R.uniform(0, N), R.uniform(0, N); g = g0[int(y), int(x)]; z = i / 26000; L = R.uniform(6, 13); c.leaf(x, y, R.uniform(0, 6.28), L, L * .42, 'ovate', 'old moss' if R.random() < .14 + .3 * (g < .35) else 'rock moss', np.clip(R.normal(.18 + .66 * g, .2), 0, 1), tuple(R.normal(0, .5, 2)), R.normal(0, .3), .2, .2, (0, 0, 0), .1, .8, ao=.24, blur=1.7, dark=.40 + .50 * g + .30 * z, h=.10 + .75 * g + .08 * z)
    for i in range(420): x, y = R.uniform(0, N), R.uniform(0, N); c.leaf(x, y, R.uniform(0, 6.28), R.uniform(6, 13), 1.8, 'pin', 'bracken' if R.random() < .6 else 'dry', R.random(), (0, 0), 0, .3, .1, (0, 0, 0), .001, .1, dark=.95, ao=.2, blur=1.1, h=.9)
    cover(c, 'rockmoss', h, .9, 4, 1.05)
if __name__ == '__main__': [dict(granite=granite, moss=moss)[n]() for n in sys.argv[1:] or ('granite', 'moss')]
