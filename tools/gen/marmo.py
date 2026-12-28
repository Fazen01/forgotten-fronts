"""Pictures of marble for the quarry mountain in the Apuan Alps (src/maps/marmoclay.ts): a sawn wall, a floor full of dust and scratches, stone broken by powder.
python tools/gen/marmo.py  -> public/assets/textures/marmocut.webp, marmofloor.webp, marmorough.webp and their _n"""
import sys
from forest_ground import *
yy, xx = np.mgrid[0:N, 0:N]
def warp(a, u, v): return a[(yy + v).round().astype(int) % N, (xx + u).round().astype(int) % N]
def soft(seed, r): a = np.fft.irfft2(np.fft.rfft2(np.random.default_rng(seed).normal(0, 1, (N, N))) * np.exp(-2 * (np.pi * r) ** 2 * (np.fft.fftfreq(N)[:, None] ** 2 + np.fft.rfftfreq(N)[None] ** 2)), (N, N)); return a / a.std()
def veins(seed, k=1.):
    """Grey veins of Carrara: thin lines where a slow noise passes through zero, thick in some places, none in others."""
    a = soft(seed, 95) + .35 * soft(seed + 4, 38); w = norm01(soft(seed + 1, 80)); a = warp(a, 16 * soft(seed + 2, 24) + 3 * soft(seed + 5, 7), 16 * soft(seed + 3, 24) + 3 * soft(seed + 6, 7))
    gx, gy = np.gradient(ndi.gaussian_filter(a, 1, mode='wrap')); g = np.hypot(gx, gy) + 2e-3; d = np.abs(a) / g; return np.clip(np.exp(-(d / (1.0 + 3.2 * w ** 2)) ** 1.2) * smooth(.30, .75, w) * k + .30 * np.exp(-(d / (10 + 34 * w)) ** 2) * smooth(.35, .8, w), 0, 1)
def stone(seed):
    c = norm01(soft(seed, 60) + .5 * soft(seed + 1, 20) + .2 * fnoise(N, 2, seed + 2, lo=8) / 1.); b = mix(C(236, 235, 230), C(214, 216, 217), smooth(.35, .75, c)); v = np.maximum(np.maximum(veins(seed + 10), .8 * veins(seed + 20, .8)), .6 * veins(seed + 30, .7)); b = mix(b, C(126, 132, 141), v * .66); g = norm01(fnoise(N, .8, seed + 5, lo=40)); return b * (.965 + .07 * g)[..., None], v, g
def cut():
    """A wall sawn with the endless wire: fine lines all one way, a step now and then where the wire was set anew, drill holes, rust running down from old iron."""
    b, v, g = stone(1201); R = np.random.default_rng(1202); row = np.zeros(N)
    for i in range(26): y, w, a = R.uniform(0, N), R.uniform(1.5, 5), R.uniform(.25, 1); d = (np.arange(N) - y + N / 2) % N - N / 2; row += a * np.exp(-(d / w) ** 2)
    fine = np.repeat(ndi.gaussian_filter1d(R.normal(0, 1, N), .8, mode='wrap')[:, None], N, 1); line = warp(np.repeat(row[:, None], N, 1), 0 * xx, fnoise(N, 2.6, 1203, lo=1, ) / 1. * 0 + 5 * np.sin(xx / N * 2 * np.pi)); fine = warp(fine, 0 * xx, 5 * np.sin(xx / N * 2 * np.pi))
    h = .5 + .10 * fine - .30 * np.clip(line, 0, 1) + .10 * g; b = b * (1 + .018 * fine - .11 * np.clip(line, 0, 1))[..., None]
    drip = norm01(ndi.gaussian_filter(R.normal(0, 1, (N, N)), (95, 2.2), mode='wrap')) * norm01(ndi.gaussian_filter(R.normal(0, 1, (N, N)), (60, 26), mode='wrap')); drip = smooth(.38, .62, drip); b = mix(b, C(176, 158, 132), drip * .38)
    for i in range(7):  # the ends of old drill holes
        x, y = R.uniform(0, N, 2); dx = (xx - x + N / 2) % N - N / 2; dy = (yy - y + N / 2) % N - N / 2; d = np.hypot(dx, dy); on = smooth(7, 5, d); b = mix(b, C(70, 68, 66), on * .85); h -= on * .5; tail = smooth(5, 0, np.abs(dx)) * smooth(0, 6, dy) * smooth(120, 10, dy); b = mix(b, C(150, 118, 84), tail * .4)
    save('marmocut', b); nrm('marmocut', h, 2.2); print('marmocut', b.mean((0, 1)).round(3))
def ground():
    """The floor of the quarry: marble under white dust and chips, scratched by blocks that were dragged over it."""
    b, v, g = stone(1231); R = np.random.default_rng(1232); h = .5 + .08 * g; d1 = norm01(soft(1233, 40) + .5 * soft(1238, 12) + .25 * soft(1239, 4)); dust = smooth(.42, .72, d1); b = mix(b, C(196, 194, 187), dust * .75); im = np.zeros((N, N))
    for i in range(170):
        x, y, a, L, w = *R.uniform(0, N, 2), R.normal(.5, .5), R.uniform(60, 420), R.uniform(.7, 2.4); t = np.linspace(0, 1, int(L * 1.5)); X, Y = (x + np.cos(a) * L * t + 6 * np.sin(t * 5 + i)), (y + np.sin(a) * L * t); im[Y.round().astype(int) % N, X.round().astype(int) % N] += w
    im = np.clip(ndi.gaussian_filter(im, .9, mode='wrap') * 1.5, 0, 1); b = b * (1 - .20 * im * (1 - dust * .7))[..., None]; h -= im * .22
    d, cell = worley(N, 5200, 1234); q = np.random.default_rng(1235).random(5201)[cell[..., 0]]; big = (q > .80) & (d[..., 1] - d[..., 0] > 2.0) & (d1 > .5); chip = ndi.gaussian_filter(big.astype(float), .7, mode='wrap'); s = np.random.default_rng(1236).random(5201)[cell[..., 0]]; edge = ndi.gaussian_filter(big.astype(float), 3, mode='wrap') * (1 - chip); b = b * (1 - .42 * edge)[..., None]; b = mix(b, mix(C(214, 213, 208), C(168, 170, 172), s), chip * .9); h += chip * (.2 + .35 * s)
    b = b * (.93 + .1 * norm01(fnoise(N, 1.2, 1237, lo=12)))[..., None]; save('marmofloor', b); nrm('marmofloor', h, 3.2); print('marmofloor', b.mean((0, 1)).round(3))
def rough():
    """Marble that was torn out with powder and wedges: planes that catch the light, sharp edges, clay in the cracks."""
    b, v, g = stone(1261); d, cell = worley(N, 260, 1262); u, w = 7 * soft(1263, 14) + 2 * soft(1269, 4), 7 * soft(1264, 14) + 2 * soft(1270, 4); c = warp(cell[..., 0], u, w); e = warp(d[..., 1] - d[..., 0], u, w); R = np.random.default_rng(1265); a, k, z = R.uniform(0, 6.28, 261), R.uniform(.1, 1, 261), R.random(261)
    cx = warp(d[..., 0], u, w); px = ndi.gaussian_filter(np.cos(a[c]) * k[c], 1.2, mode='wrap'); f = norm01(fnoise(N, 1.7, 1266, lo=8)); h = .45 * z[c] - .004 * cx * k[c] + .28 * f + .06 * g; h = ndi.gaussian_filter(h, 1.1, mode='wrap'); lit = .80 + .20 * z[c] + .10 * px + .05 * soft(1271, 5); b = b * ndi.gaussian_filter(lit, 1.2, mode='wrap')[..., None]
    crack = smooth(6, 0, e) * smooth(.35, .7, norm01(soft(1267, 40))); b = mix(b, C(138, 122, 100), crack * .55); b = b * (1 - .22 * smooth(4, 0, e))[..., None]; stain = smooth(.55, .85, norm01(soft(1268, 50) + .3 * soft(1272, 9))); b = mix(b, C(190, 176, 152), stain * .45); h -= crack * .2
    save('marmorough', b); nrm('marmorough', h, 5.5); print('marmorough', b.mean((0, 1)).round(3))
def gravel():
    """The yard in front of the quarry: chips of white marble, trodden into pale dust."""
    b = np.zeros((N, N, 3)) + C(188, 184, 172); f = norm01(fnoise(N, 1.4, 1291, lo=10)); b = b * (.90 + .16 * f)[..., None]; h = .20 + .06 * f; tread = smooth(.40, .66, norm01(soft(1292, 60) + .5 * soft(1293, 18)))
    for n, seed, some, top in ((5600, 1294, .52, .26), (1500, 1297, .30, .46), (420, 1300, .12, .62)):
        d, cell = worley(N, n, seed); u, w = 2.2 * soft(seed + 1, 5), 2.2 * soft(seed + 2, 5); c = warp(cell[..., 0], u, w); e = warp(d[..., 1] - d[..., 0], u, w); R = np.random.default_rng(seed); q, s, a, k = R.random(n + 1), R.random(n + 1), R.uniform(0, 6.28, n + 1), R.random(n + 1); size = np.sqrt(N * N / n); on = (q[c] < some * (1.25 - .75 * tread)); m = ndi.gaussian_filter(on * smooth(size * .10, size * .22, e), .7, mode='wrap'); cx = warp(d[..., 0], u, w) / size
        rim = ndi.gaussian_filter(m, size * .16, mode='wrap') * (1 - m); b = b * (1 - .50 * rim)[..., None]; col = mix(C(233, 232, 227), C(170, 174, 178), (s[c] ** 2.2)[..., None] if False else s[c] ** 2.2); col = col * (.88 + .16 * np.cos(a[c]) * k[c] * (cx - .3) + .08 * f)[..., None]; b = mix(b, col, m); h = np.maximum(h, m * (top * (.75 + .25 * k[c]) + .10 * (1 - cx)))
    save('marmoghi', b); nrm('marmoghi', h, 5.); print('marmoghi', b.mean((0, 1)).round(3))
if __name__ == '__main__': [dict(cut=cut, floor=ground, rough=rough, gravel=gravel)[n]() for n in sys.argv[1:] or ('cut', 'floor', 'rough', 'gravel')]
