"""Ground of the town after the rain: street setts, field cobbles and granite slabs. Alpha = height of the stone (0 in the joints), so water can lie between the stones and leave their tops dry.
Run: python tools/gen/street.py [names]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures import *
n = 1024; YY, XX = np.mgrid[0:n, 0:n]
def rows_of(q, per, seed, wob, jag):
    """Stones laid in q rows, each row with its own number and widths. Gives: distance to the nearest joint (in rows), four random numbers per stone, place across the stone."""
    r = np.random.default_rng(seed); w = fnoise(n, 2.4, seed + 1) * jag; w2 = fnoise(n, 2.4, seed + 2) * jag; line = np.cumsum(np.concatenate([[0], 1 + r.uniform(-.13, .13, q)])); line = line / line[-1]
    y = ((YY + w) / n + fnoise(n, 3.2, seed + 3) * wob) % 1; ry = np.clip(np.searchsorted(line, y.ravel(), 'right') - 1, 0, q - 1).reshape(n, n); lo, hi = line[ry], line[ry + 1]; x = ((XX + w2) / n) % 1
    e = np.zeros((n, n)); rn = np.zeros((n, n, 4)); U = np.zeros((n, n)); V = (y - lo) / (hi - lo)
    for i in range(q):
        m = per + int(r.integers(-1, 2)); s = np.cumsum(np.concatenate([[0], 1 + r.uniform(-.3, .3, m)])); s = s / s[-1]; k = ry == i; xx = (x[k] + i * .381 + r.uniform(0, .05)) % 1; j = np.clip(np.searchsorted(s, xx, 'right') - 1, 0, m - 1); L, H = s[j], s[j + 1]; rr = r.random((m, 4)); rn[k] = rr[j]; U[k] = (xx - L) / (H - L); e[k] = np.minimum(xx - L, H - xx) * q
    return np.minimum(e, np.minimum(V, 1 - V)), rn, U, V
def granite(rn, seed, tones):
    """Wet-looking granite: grey, reddish or dark stones with fine grain."""
    grain = norm01(fnoise(n, .8, seed, lo=60)); spot = norm01(fnoise(n, 1.5, seed + 1, lo=24)); a, b, red, dk = tones; c = mix(a, b, rn[..., 0]); c = mix(c, red, (rn[..., 1] > .66) * (.35 + .5 * rn[..., 2])); c = mix(c, dk, (rn[..., 3] > .8) * .65); return c * (.86 + .16 * grain + .12 * spot)[..., None], grain, spot
def sett():
    """Hewn street stones in rows. 1024 = 2.4 m, 17 rows."""
    e, rn, U, V = rows_of(17, 14, 811, .004, 1.6); q = e + fnoise(n, 1.8, 815, lo=14) * .028; st = smooth(.035, .115, q); dome = np.clip(16 * U * (1 - U) * V * (1 - V), 0, 1) ** .42 * smooth(.0, .16, q); c, grain, spot = granite(rn, 816, (C(142, 140, 140), C(186, 184, 180), C(172, 150, 142), C(106, 109, 116))); worn = smooth(.25, .5, q)
    c = c * (.82 + .2 * worn)[..., None]; moss = smooth(.55, .8, norm01(fnoise(n, 2.4, 818))); gap = mix(C(50, 51, 52), C(80, 80, 78), norm01(fnoise(n, 1.4, 819, lo=18))); gap = mix(gap, C(70, 82, 54), moss * .5); tilt = (rn[..., 2] - .5) * (U - .5) + (rn[..., 3] - .5) * (V - .5); low = (rn[..., 0] - .5) * .22
    h = st * (.5 + .5 * dome) + low * st; saveA('g_sett', mix(gap, c, st), np.clip(h, 0, 1)); nrm('g_sett', st * .75 + dome * 1.5 + tilt * st * 1.3 + low * st + grain * .1 + spot * .16, 6.5)
def cobble():
    """Round field stones set in sand, as in the back lanes and the castle yard. 1024 = 2.2 m."""
    r = np.random.default_rng(831); q, m = 14, 13; P = np.array([((i + .5 * (j % 2) + r.uniform(.24, .76)) / m, (j + r.uniform(.28, .72)) / q) for j in range(q) for i in range(m)]) % 1 * n; big = r.uniform(-9, 9, len(P)); w = fnoise(n, 2.2, 832) * 3.2
    d, ix = cKDTree(np.concatenate([P + np.array([a, b]) * n for a in (-1, 0, 1) for b in (-1, 0, 1)])).query(np.stack([(XX + w).ravel(), (YY + np.roll(w, 99, 1)).ravel()], 1), k=4); ix = ix % len(P); dd = d - big[ix]; o = np.argsort(dd, 1); dd = np.take_along_axis(dd, o, 1); near = np.take_along_axis(ix, o, 1)[:, 0].reshape(n, n); e = (dd[:, 1] - dd[:, 0]).reshape(n, n); rn = r.random((len(P), 4))[near]
    st = smooth(7, 17, e); dome = 1 - (1 - smooth(4, 66, e)) ** 1.7; c, grain, spot = granite(rn, 836, (C(132, 130, 129), C(186, 180, 170), C(174, 138, 124), C(102, 103, 108))); c = c * (.7 + .34 * dome)[..., None]; sand = mix(C(74, 68, 58), C(116, 106, 90), norm01(fnoise(n, 1.3, 838, lo=20))); sand = mix(sand, C(82, 98, 46), smooth(.5, .72, norm01(fnoise(n, 2.3, 839))) * .75)
    low = (rn[..., 0] - .5) * .2; h = st * (.4 + .6 * dome) + low * st; saveA('g_cobble', mix(sand, c, st), np.clip(h, 0, 1)); nrm('g_cobble', dome * 2.6 + st * .35 + low * st + grain * .1 + spot * .14, 5.5)
def slab():
    """Sawn granite slabs of the pavements, worn hollow in the middle, a few cracked. 1024 = 3 m, five rows."""
    e, rn, U, V = rows_of(5, 4, 851, .0012, .9); grain = norm01(fnoise(n, .8, 852, lo=60)); wide = norm01(fnoise(n, 2.4, 853)); q = e * 5 / 5; st = smooth(.010, .030, q + fnoise(n, 1.7, 854, lo=20) * .004); lip = smooth(.01, .09, q); d, _ = worley(n, 22, 875); w = fnoise(n, 2.2, 856) * 7; ed = ndi.map_coordinates(d[..., 1] - d[..., 0], [YY + w, XX + np.roll(w, 200, 0)], order=1, mode='wrap'); cr = np.exp(-(ed / 1.4) ** 2) * (rn[..., 3] > .78)
    c = mix(C(144, 142, 141), C(184, 179, 172), rn[..., 0]); c = mix(c, C(178, 152, 142), (rn[..., 1] > .7) * .5); c = c * (.84 + .12 * grain + .16 * wide)[..., None]; c = c * (.86 + .16 * lip)[..., None]; c = mix(c, C(88, 84, 80), smooth(.6, 1, norm01(fnoise(n, 2, 857))) * .3); c = mix(c, C(48, 44, 40), cr * .8); c = mix(C(66, 60, 50), c, st)
    hollow = 1 - smooth(.05, .5, q) * (.10 + .22 * rn[..., 2]); tilt = (rn[..., 2] - .5) * (U - .5) + (rn[..., 0] - .5) * (V - .5); h = st * np.clip(hollow * .82 + tilt * .22 + .1 * wide, 0, 1) - cr * .3; saveA('g_slab', c, np.clip(h, 0, 1)); nrm('g_slab', st * .8 + hollow * .8 + tilt * st * 1.2 - cr * .7 + grain * .12 + wide * .3, 5)
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    L = sys.argv[1:] or ['sett', 'cobble', 'slab']
    with ProcessPoolExecutor(3) as ex: [f.result() for f in [ex.submit(globals()[k]) for k in L]]
