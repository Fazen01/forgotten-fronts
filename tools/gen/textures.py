"""Procedural tiling textures and effect sprites for Forgotten Fronts."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'public', 'assets', 'textures')
os.makedirs(OUT, exist_ok=True)

def fnoise(n, beta=2.0, seed=0, ax=1.0, ay=1.0, lo=0.0, hi=1e9):
    """Tileable spectral noise; ax/ay stretch it, lo/hi band-limit. Zero mean, unit std."""
    r = np.random.default_rng(seed)
    fy = np.fft.fftfreq(n)[:, None] * n; fx = np.fft.fftfreq(n)[None, :] * n
    f = np.sqrt((fx * ax) ** 2 + (fy * ay) ** 2); f[0, 0] = 1
    amp = f ** (-beta / 2.0); amp[(f < lo) | (f > hi)] = 0; amp[0, 0] = 0
    z = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) * amp).real
    return (z - z.mean()) / (z.std() + 1e-9)

def worley(n, count, seed=0, k=2):
    r = np.random.default_rng(seed); p = r.random((count, 2)) * n
    pts = np.concatenate([p + np.array([dx, dy]) * n for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
    yy, xx = np.mgrid[0:n, 0:n]
    d, i = cKDTree(pts).query(np.stack([xx.ravel(), yy.ravel()], 1), k=k)
    return d.reshape(n, n, k), (i.reshape(n, n, k) % count)

def norm01(a, lo=1, hi=99):
    l, h = np.percentile(a, [lo, hi]); return np.clip((a - l) / (h - l + 1e-9), 0, 1)
def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t):
    a = np.asarray(a, float); b = np.asarray(b, float)
    if np.ndim(t) == 2: t = t[..., None]
    return a * (1 - t) + b * t
def save(name, rgb):
    a = np.clip(rgb, 0, 1)
    Image.fromarray((a * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, name + '.webp'), quality=92 if name.endswith('_n') else 88, method=4, exact=True)
def nrm(name, h, s):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s
    v = np.stack([-dx, dy, np.ones_like(h)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True)
    save(name + '_n', v * .5 + .5)
C = lambda *a: np.array(a, float) / 255.0

def snow():
    n = 1024
    h = norm01(fnoise(n, 3.2, 1, lo=2)) * .8 + norm01(fnoise(n, 1.6, 2, lo=24)) * .22
    wind = norm01(fnoise(n, 2.4, 3, ax=.35, ay=1.6, lo=4)); h += wind * .35
    nrm('snow', ndi.gaussian_filter(h, .8, mode='wrap'), 5.0)
    grain = norm01(fnoise(n, .6, 5, lo=60))
    save('snow', mix(C(214, 222, 236), C(250, 251, 255), norm01(h) * .75 + grain * .25))
    r = np.random.default_rng(9); sp = np.zeros((n, n)); idx = r.integers(0, n, (5200, 2))
    sp[idx[:, 0], idx[:, 1]] = r.random(5200) ** 2
    a = np.stack([norm01(fnoise(n, 2.6, 11)), norm01(fnoise(n, 1.8, 12, lo=6)), sp, norm01(fnoise(n, 3.4, 14))], -1)
    save('noise', a)

def ground():
    n = 1024
    h = norm01(fnoise(n, 2.4, 21)); d, _ = worley(n, 420, 22); st = smooth(9, 2, d[..., 0]) * (norm01(fnoise(n, 2, 23)) > .45)
    base = mix(C(58, 47, 38), C(104, 88, 70), h); base = mix(base, C(118, 114, 108), st * .8)
    save('mud', base); nrm('mud', h * 1.0 + st * .35, 7)
    # packed snow road with ruts
    y = np.linspace(0, 1, n, endpoint=False)[None, :]
    rut = sum(np.exp(-((y - c) / w) ** 2) for c, w in ((.24, .055), (.76, .055)))
    rut = rut * (1 + .25 * norm01(fnoise(n, 2.2, 24, ax=2.5, ay=.4)))
    nn = norm01(fnoise(n, 2.2, 25)); clods = norm01(fnoise(n, 1.5, 26, lo=20))
    col = mix(C(196, 202, 214), C(228, 233, 242), nn); col = mix(col, C(150, 143, 136), smooth(.35, 1.0, rut) * .75)
    col = mix(col, C(120, 106, 92), (clods > .82) * .45); save('road', col); nrm('road', nn * .4 + clods * .22 - rut * .7, 6)
    col = mix(C(200, 206, 218), C(232, 237, 245), nn); col = mix(col, C(150, 140, 130), (clods > .86) * .35); save('packed', col); nrm('packed', nn * .5 + clods * .25, 5)
    # ice
    d, _ = worley(n, 46, 31); warp = fnoise(n, 3, 32) * 9
    yy, xx = np.mgrid[0:n, 0:n]; e = d[..., 1] - d[..., 0]
    e = ndi.map_coordinates(e, [yy + warp, xx + np.roll(warp, 200, 0)], order=1, mode='wrap')
    cr = np.exp(-(e / 1.7) ** 2) + .35 * np.exp(-(e / 7) ** 2); cl = norm01(fnoise(n, 3, 33))
    col = mix(C(88, 122, 142), C(150, 180, 196), cl); col = mix(col, C(228, 238, 244), np.clip(cr, 0, 1) * .75)
    bub = norm01(fnoise(n, 1, 35, lo=50)); col = mix(col, C(210, 226, 234), (bub > .93) * .5)
    save('ice', col); nrm('ice', cr * .25 + cl * .15, 3)
    # forest rock
    h = norm01(fnoise(n, 2.2, 41)); d, _ = worley(n, 60, 42); c2 = np.exp(-((d[..., 1] - d[..., 0]) / 4) ** 2)
    lich = smooth(.62, .8, norm01(fnoise(n, 2.0, 43)))
    col = mix(C(92, 92, 94), C(156, 152, 146), h); col = mix(col, C(60, 58, 58), c2 * .7); col = mix(col, C(128, 134, 104), lich * .5)
    save('rock', col); nrm('rock', h - c2 * .3, 8)

def wood():
    n = 1024
    g = fnoise(n, 2.0, 51, ax=9, ay=.55); g2 = fnoise(n, 1.4, 52, ax=22, ay=.6, lo=20); gr = norm01(g * .65 + g2 * .5)
    crack = smooth(1.75, 2.5, fnoise(n, 1.8, 53, ax=26, ay=1.1, lo=16)); big = norm01(fnoise(n, 3, 54))
    r = np.random.default_rng(5); yy, xx = np.mgrid[0:n, 0:n]; kn = np.zeros((n, n))
    for _ in range(9):
        cx, cy, s = r.random() * n, r.random() * n, r.uniform(9, 17)
        dx = (xx - cx + n / 2) % n - n / 2; dy = (yy - cy + n / 2) % n - n / 2
        q = np.sqrt((dx / 1.7) ** 2 + dy ** 2) / s; kn = np.maximum(kn, np.exp(-q ** 2) * (.75 + .25 * np.cos(q * 9)))
    col = mix(C(104, 92, 80), C(176, 160, 140), gr); col = mix(col, C(138, 134, 130), big * .5)
    col = mix(col, C(48, 38, 32), crack * .85); col = mix(col, C(62, 44, 32), kn * .8)
    save('wood', col); nrm('wood', gr * .7 - crack * .8 - kn * .3, 4)
    # planks: six boards running along U
    m = 6; v = np.arange(n) / n * m; bi = v.astype(int); fr = v - bi; gap = np.minimum(fr, 1 - fr)
    out = np.zeros((n, n, 3)); hh = np.zeros((n, n))
    for i in range(m):
        s = r.integers(0, n, 2); rows = bi == i
        out[rows] = np.roll(col, s, (0, 1))[rows] * r.uniform(.78, 1.08); hh[rows] = np.roll(gr, s, (0, 1))[rows] * .35 + r.uniform(0, .25)
        joint = r.integers(0, n); jj = np.abs((np.arange(n) - joint + n / 2) % n - n / 2) < 2.2; out[np.ix_(rows, jj)] *= .35; hh[np.ix_(rows, jj)] -= .6
    dark = smooth(.0, .035, gap)[:, None]; save('planks', out * (.22 + .78 * dark)[..., None]); nrm('planks', hh + dark * 1.0, 4)
    # polished walnut/birch gunstock
    fig = norm01(fnoise(n, 2.4, 57, ax=5, ay=.5) + .5 * np.sin(fnoise(n, 3.2, 58, ax=2.5, ay=.4) * 5)); pore = smooth(1.5, 2.4, fnoise(n, 1.0, 59, ax=16, ay=.8, lo=40))
    col = mix(C(92, 52, 28), C(158, 98, 56), fig); col = mix(col, C(46, 26, 15), pore * .6); wear = norm01(fnoise(n, 2.4, 60)); col = mix(col, C(168, 116, 74), smooth(.78, .97, wear) * .35)
    save('stock', col); nrm('stock', -pore * .5 + fig * .1, 2.0)

def bark():
    n = 1024
    d, _ = worley(n, 520, 61); e = norm01(d[..., 1] - d[..., 0]); ns = norm01(fnoise(n, 2, 62))
    col = mix(C(52, 42, 36), C(122, 106, 94), e * .7 + ns * .3); col = mix(col, C(132, 134, 122), smooth(.7, .9, norm01(fnoise(n, 2.2, 63))) * .5)
    save('bark_spruce', col); nrm('bark_spruce', e * .8 + ns * .3, 6)
    d, _ = worley(n, 90, 64); e = np.clip((d[..., 1] - d[..., 0]) / 22, 0, 1); lay = norm01(fnoise(n, 2, 65, ax=.6, ay=2))
    col = mix(C(58, 38, 30), C(158, 98, 66), e * .6 + lay * .4); col = mix(col, C(178, 132, 102), smooth(.7, .95, lay) * .5)
    save('bark_pine', col); nrm('bark_pine', e * .9 + lay * .3, 6)
    w = norm01(fnoise(n, 2.4, 66)); col = mix(C(196, 190, 182), C(240, 237, 230), w)
    lent = smooth(1.55, 2.0, fnoise(n, 1.4, 67, ax=.7, ay=7, lo=10)); blot = smooth(1.5, 2.1, fnoise(n, 2.8, 68, ax=.9, ay=1.6))
    col = mix(col, C(66, 58, 54), np.clip(lent * .75 + blot, 0, 1)); col = mix(col, C(206, 170, 144), smooth(.75, 1, norm01(fnoise(n, 2, 69, ax=.5, ay=3))) * .35)
    save('bark_birch', col); nrm('bark_birch', w * .2 - lent * .3 - blot * .5, 4)

def hard():
    n = 1024
    h = norm01(fnoise(n, 2, 71)); fine = norm01(fnoise(n, .8, 72, lo=40)); pit = smooth(2.0, 2.7, fnoise(n, 1.2, 73, lo=30)); st = norm01(fnoise(n, 2.4, 74, ax=3.4, ay=.6))
    v = np.arange(n) / n * 5; fr = v - v.astype(int); seam = np.exp(-(np.minimum(fr, 1 - fr) / .018) ** 2)[:, None]
    col = mix(C(120, 118, 114), C(172, 169, 162), h * .6 + fine * .4); col = mix(col, C(92, 86, 78), smooth(.6, .95, st) * .45); col *= (1 - .28 * seam - .4 * pit)[..., None]
    save('concrete', col); nrm('concrete', h * .5 + fine * .2 - pit * .7 - seam * .5, 5)
    sc = smooth(2.1, 3.0, fnoise(n, 1.2, 75, ax=14, ay=1, lo=30)); w = norm01(fnoise(n, 2.2, 76)); f = norm01(fnoise(n, .7, 77, lo=60))
    col = mix(C(120, 122, 126), C(168, 170, 174), w * .6 + f * .4); col = mix(col, C(225, 226, 230), sc * .6); save('steel', col); nrm('steel', f * .25 + sc * .2, 1.6)
    # chipped winter paint over olive drab
    p = norm01(fnoise(n, 2.1, 78) + .55 * fnoise(n, 1.2, 79, lo=12)); wh = smooth(.36, .52, p); chip = smooth(1.75, 2.1, fnoise(n, 1.6, 80, lo=12)); strk = norm01(fnoise(n, 2, 81, ax=5, ay=.6))
    col = mix(mix(C(62, 68, 46), C(84, 90, 62), w), mix(C(196, 198, 194), C(228, 229, 226), w), wh); col = mix(col, C(74, 50, 36), chip * .8); col = mix(col, C(116, 104, 88), smooth(.62, .95, strk) * .4)
    save('armor', col); nrm('armor', wh * .25 + f * .15 - chip * .3, 2.4)
    p = norm01(fnoise(n, 2.2, 82)); col = mix(C(74, 80, 54), C(100, 106, 74), p); col = mix(col, C(66, 48, 36), chip * .7); col = mix(col, C(120, 108, 90), smooth(.62, .95, strk) * .35); save('olive', col); nrm('olive', f * .2 - chip * .3, 2.2)
    # bricks
    rows = 14; cols = 5; yy, xx = np.mgrid[0:n, 0:n] / n; ry = yy * rows; ri = ry.astype(int); rx = xx * cols + (ri % 2) * .5; ci = rx.astype(int) % cols
    fx = np.minimum(rx % 1, 1 - rx % 1) / cols * n; fy = np.minimum(ry % 1, 1 - ry % 1) / rows * n; b = smooth(3, 7, np.minimum(fx, fy)); rnd = np.random.default_rng(3).random((rows, cols))[ri, ci]
    col = mix(C(108, 56, 42), C(166, 92, 68), rnd * .7 + h * .3); col = mix(col, C(46, 40, 38), smooth(.6, .9, norm01(fnoise(n, 2.6, 83))) * .6); col = mix(C(140, 134, 126), col, b); save('brick', col); nrm('brick', b + fine * .2, 5)

def cloth():
    n = 512; yy, xx = np.mgrid[0:n, 0:n]
    tw = .5 + .5 * np.sin((xx + yy) * 2 * np.pi / 8) * np.cos((xx - yy) * 2 * np.pi / 16); fz = norm01(fnoise(n, 1.0, 91, lo=30)); fo = norm01(fnoise(n, 2.8, 92, lo=2)); w = norm01(fnoise(n, 2, 93))
    save('cloth', mix(C(176, 176, 176), C(244, 244, 244), tw * .25 + fz * .35 + w * .4)); nrm('cloth', tw * .18 + fz * .35 + fo * 2.2, 3.2)
    f = norm01(fnoise(n, 1.2, 94, ax=2.4, ay=.7, lo=12)); save('fur', mix(C(120, 116, 112), C(246, 244, 240), f)); nrm('fur', f * 1.4, 4)
    d, _ = worley(n, 700, 95); e = norm01(d[..., 1] - d[..., 0]); save('leather', mix(C(120, 116, 112), C(226, 222, 218), e * .4 + w * .6)); nrm('leather', e * .4 + w * .3, 3)
    # burlap for sandbags
    bl = (.5 + .5 * np.sin(xx * 2 * np.pi / 8)) * .5 + (.5 + .5 * np.sin(yy * 2 * np.pi / 8)) * .5; save('burlap', mix(C(112, 98, 74), C(176, 160, 128), bl * .5 + w * .5)); nrm('burlap', bl * .5 + fo, 3)
    fc = norm01(fnoise(n, 2.4, 96)); col = mix(C(196, 146, 122), C(224, 178, 154), fc); col = mix(col, C(206, 118, 102), smooth(.6, .9, norm01(fnoise(n, 3, 97))) * .5); save('skin', col); nrm('skin', fz * .2 + fc * .3, 1.6)

def rgba(name, rgb, a):
    h, w = a.shape; o = np.zeros((h, w, 4)); o[..., :3] = rgb; o[..., 3] = a; save(name, o)
def fx():
    n = 256; yy, xx = np.mgrid[0:n, 0:n]; dx = (xx - n / 2 + .5) / (n / 2); dy = (yy - n / 2 + .5) / (n / 2); rr = np.hypot(dx, dy); an = np.arctan2(dy, dx)
    # 2x2 smoke puff atlas
    big = np.zeros((512, 512)); lum = np.zeros((512, 512))
    for i in range(4):
        nz = norm01(fnoise(n, 4.4, 100 + i, lo=2)); nz2 = norm01(fnoise(n, 3.4, 110 + i, lo=3)); a = smooth(1.0, .1, rr + (nz - .5) * .7) * (.6 + .4 * nz2)
        l = .62 + .3 * nz2 - .22 * dy; y, x = divmod(i, 2); big[y * n:y * n + n, x * n:x * n + n] = a * smooth(1, .85, rr); lum[y * n:y * n + n, x * n:x * n + n] = l
    rgba('smoke', np.repeat(lum[..., None], 3, 2), big)
    # muzzle flash 2x1 (star, side)
    r = np.random.default_rng(4); f = np.zeros((n, n))
    for k in range(9):
        t = r.random() * 6.28; L = r.uniform(.45, .98); w = r.uniform(.05, .13); u = dx * np.cos(t) + dy * np.sin(t); v = -dx * np.sin(t) + dy * np.cos(t); f += np.where(u > 0, np.exp(-(v / (w * (1.05 - np.clip(u / L, 0, 1)) + .008)) ** 2) * smooth(L, L * .2, u), 0)
    f += np.exp(-(rr / .22) ** 2) * 1.6; f = np.clip(f, 0, 1.6) * smooth(1, .8, rr); col = mix(C(255, 120, 30), C(255, 246, 214), np.clip(f, 0, 1)); rgba('flash', col, np.clip(f, 0, 1))
    g = np.clip(1 - rr, 0, 1) ** 2.2; rgba('glow', np.ones((n, n, 3)), g)
    fl = smooth(1, .2, rr + (norm01(fnoise(n, 3.0, 121, lo=3)) - .5) * .9); rgba('puff', mix(C(214, 222, 236), C(255, 255, 255), norm01(fnoise(n, 1.6, 122, lo=6))), fl * (.55 + .45 * norm01(fnoise(n, 2.4, 123, lo=6))))
    # fire
    fb = np.zeros((512, 512)); fc = np.zeros((512, 512, 3))
    for i in range(4):
        nz = norm01(fnoise(n, 3.8, 130 + i, ax=1.5, ay=.8, lo=3)); a = smooth(.95, .1, rr + (nz - .5) * 1.0); y, x = divmod(i, 2); hot = np.clip(a * 1.25 - .25 * nz, 0, 1)
        fb[y * n:y * n + n, x * n:x * n + n] = a * smooth(1, .85, rr); fc[y * n:y * n + n, x * n:x * n + n] = mix(mix(C(120, 24, 6), C(255, 118, 22), smooth(.1, .6, hot)), C(255, 238, 178), smooth(.6, 1, hot))
    rgba('fire', fc, fb)
    m = 512; yy, xx = np.mgrid[0:m, 0:m]; dx = (xx - m / 2 + .5) / (m / 2); dy = (yy - m / 2 + .5) / (m / 2); rr = np.hypot(dx, dy); an = np.arctan2(dy, dx); ray = ndi.gaussian_filter1d(np.random.default_rng(8).random(m), 2.5, mode='wrap'); ray = (ray - ray.min()) / np.ptp(ray); rv = ray[((an + np.pi) / (2 * np.pi) * (m - 1)).astype(int)]
    nz = norm01(fnoise(m, 2, 140)); a = smooth(1.0, .1, rr / (.45 + .55 * rv)) * (.6 + .4 * nz); rgba('scorch', mix(C(38, 32, 28), C(86, 74, 62), nz * smooth(.1, .8, rr)), a * .95 * smooth(1, .8, rr))
    a = smooth(1.0, .2, rr + (norm01(fnoise(m, 2.4, 141, lo=3)) - .5) * 1.1); rgba('blood', mix(C(70, 6, 6), C(132, 16, 14), norm01(fnoise(m, 2, 142))), (a > .35) * smooth(.3, .6, a) * .85 * smooth(1, .85, rr))
    # bullet hole
    k = 64; yy, xx = np.mgrid[0:k, 0:k]; q = np.hypot(xx - 31.5, yy - 31.5) / 32; rgba('hole', np.repeat((.06 + .5 * smooth(.25, .6, q))[..., None], 3, 2), smooth(1, .3, q + (norm01(fnoise(k, 1.6, 7)) - .5) * .5))
    # snowflake/soft dot
    rgba('flake', np.ones((k, k, 3)), smooth(1, .1, q))

# ------------------------------------------------------------------ village and army surfaces. Alpha = how much a material's tint colours the texel (paint yes, bare wood no).
def saveA(name, rgb, a): save(name, np.dstack([np.clip(rgb, 0, 1), np.clip(a, 0, 1)]))
def woodbase(seed, n=1024):
    g = fnoise(n, 2.0, seed, ax=9, ay=.55); g2 = fnoise(n, 1.4, seed + 1, ax=22, ay=.6, lo=20); gr = norm01(g * .65 + g2 * .5); crack = smooth(1.75, 2.5, fnoise(n, 1.8, seed + 2, ax=26, ay=1.1, lo=16))
    return gr, crack, mix(mix(C(112, 104, 96), C(170, 160, 148), gr), C(52, 44, 38), crack * .8)
def boards(m, seed, n=1024, step=1.0):
    """Random per-board offsets and shades for m boards running along U."""
    r = np.random.default_rng(seed); v = (np.arange(n) + .5) / n * m; bi = v.astype(int) % m; return r, bi, v - v.astype(int)
def siding():
    n = 1024; m = 8; gr, crack, bare = woodbase(151); r, bi, fr = boards(m, 5)
    wear = norm01(fnoise(n, 2.0, 154, ax=2.2, ay=.8) + .5 * fnoise(n, 1.3, 155, ax=7, ay=.7, lo=8)); drip = norm01(fnoise(n, 2.2, 156, ax=.5, ay=3.5))
    off = np.stack([np.roll(gr, r.integers(0, n), 1)[bi == i] for i in range(m)]).reshape(n, n); wr = np.concatenate([np.roll(wear, r.integers(0, n), 1)[bi == i] for i in range(m)]); sh = r.uniform(.88, 1.04, m)[bi][:, None]
    edge = smooth(.0, .05, fr)[:, None]; low = smooth(1.0, .86, fr)[:, None]  # shadow under each board's lip
    mask = smooth(.10, .22, wr - crack * .3 - (1 - edge) * .1); paint = mix(C(214, 212, 208), C(250, 249, 246), off) * sh[..., None]; paint = mix(paint, C(150, 142, 132), smooth(.62, .98, drip) * .35)
    col = mix(bare * sh[..., None], paint, mask) * (.42 + .58 * edge * (.55 + .45 * low))[..., None]; saveA('siding', col, mask)
    nrm('siding', off * .25 - crack * .3 + mask * .12 + (fr[:, None] * 1.3) * np.ones((1, n)), 4)
def boardsv():
    """Painted boards with battens, for red ochre houses and doors: boards run along U."""
    n = 1024; m = 7; gr, crack, bare = woodbase(161); r, bi, fr = boards(m, 6); gap = np.minimum(fr, 1 - fr)[:, None]
    wear = norm01(fnoise(n, 1.9, 164, ax=3.2, ay=.6)); wr = np.concatenate([np.roll(wear, r.integers(0, n), 1)[bi == i] for i in range(m)]); g = np.concatenate([np.roll(gr, r.integers(0, n), 1)[bi == i] for i in range(m)]); sh = r.uniform(.84, 1.05, m)[bi][:, None]
    mask = smooth(.06, .3, wr - crack * .35); paint = mix(C(196, 192, 188), C(246, 244, 240), g * .7 + wr * .3) * sh[..., None]; bat = smooth(.13, .115, gap); d = smooth(.0, .02, np.abs(gap - .122)); seam = .45 + .55 * d
    col = mix(bare * sh[..., None], paint, mask) * seam[..., None]; saveA('boards', col, mask); nrm('boards', g * .28 - crack * .3 + bat * .9, 4)
def shingle():
    n = 1024; rows = 10; gr, crack, bare = woodbase(171); r = np.random.default_rng(7); yy = np.arange(n) / n * rows; ri = yy.astype(int); fy = yy - ri; col = np.zeros((n, n, 3)); h = np.zeros((n, n))
    for i in range(rows):
        w = r.uniform(.6, 1.5, 11); e = np.concatenate([[0], np.cumsum(w) / w.sum()]) * n; o = r.integers(0, n); sel = np.where(ri == i)[0]
        for k in range(11):
            xs = np.arange(int(e[k]), int(e[k + 1])); X = (xs + o) % n; sh = r.uniform(.62, 1.1); jag = r.uniform(-.05, .05); src = np.roll(bare, r.integers(0, n, 2), (0, 1)).swapaxes(0, 1); sg = np.roll(gr, r.integers(0, n), 0).swapaxes(0, 1); f = fy[sel] + jag
            gx = smooth(0, 3, np.minimum(xs - xs[0], xs[-1] - xs + 0.)); q = (.35 + .65 * smooth(0, .16, f))[:, None] * (.4 + .6 * gx)[None]; col[np.ix_(sel, X)] = src[np.ix_(sel, X)] * (sh * q)[..., None]; h[np.ix_(sel, X)] = sg[np.ix_(sel, X)] * .25 + (1 - np.clip(f, 0, 1))[:, None] * -1.1 + gx[None] * .3 + r.uniform(0, .2)
    mo = smooth(.68, .9, norm01(fnoise(n, 2.2, 175))); col = mix(col, C(92, 98, 74), mo * .5); saveA('shingle', col, np.ones((n, n))); nrm('shingle', h, 4)
def masonry():
    n = 1024; warp = fnoise(n, 2.6, 181, lo=3) * 7; r = np.random.default_rng(11); m = 7; pts = np.array([((i + .5 * (j % 2) + r.uniform(.18, .82)) / m * .5 * 2, (j + r.uniform(.2, .8)) / 9) for j in range(9) for i in range(m)]) % 1 * n
    pp = np.concatenate([pts + np.array([dx, dy]) * n for dx in (-1, 0, 1) for dy in (-1, 0, 1)]); yy, xx = np.mgrid[0:n, 0:n]; K = np.array([1, 1.35]); d, ix = cKDTree(pp * K).query(np.stack([(xx + warp).ravel(), (yy + np.roll(warp, 300, 1)).ravel()], 1) * K, k=2); d = d.reshape(n, n, 2); ix = ix[:, 0].reshape(n, n) % len(pts); e = d[..., 1] - d[..., 0]
    st = smooth(6, 20, e); rnd = r.random((len(pts), 3)); h = norm01(fnoise(n, 1.9, 184)); fine = norm01(fnoise(n, .9, 185, lo=40)); speck = smooth(1.6, 2.2, fnoise(n, .6, 186, lo=80))
    tone = mix(C(104, 104, 108), C(158, 150, 142), rnd[ix][..., 0]); tone = mix(tone, C(150, 118, 106), (rnd[ix][..., 1] > .72) * .55); stone = tone * (.74 + .34 * h + .12 * fine)[..., None]; stone = mix(stone, C(44, 42, 44), speck * .6); lich = smooth(.7, .86, norm01(fnoise(n, 2, 187))); stone = mix(stone, C(132, 138, 112), lich * .4)
    mortar = mix(C(104, 98, 90), C(140, 134, 124), fine); saveA('masonry', mix(mortar * .78, stone, st), np.ones((n, n))); nrm('masonry', smooth(3, 34, e) * 1.5 + h * .35 + fine * .08, 6)
def hay():
    n = 1024; r = np.random.default_rng(12); im = Image.new('RGB', (n, n), (92, 74, 42)); hm = Image.new('L', (n, n), 60); d, dh = ImageDraw.Draw(im), ImageDraw.Draw(hm); N = 15000
    for i in range(N):
        x, y = r.random(2) * n; a = r.normal(0, .55); L = r.uniform(30, 130); k = i / N; dx, dy = np.cos(a) * L, np.sin(a) * L; t = r.random(); c = tuple(int(v) for v in ((1 - t) * np.array([150, 122, 66]) + t * np.array([214, 188, 122])) * (.5 + .5 * k)); z = int(60 + 190 * k * r.uniform(.7, 1))
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                if -L < x + ox < n + L and -L < y + oy < n + L: q = (x + ox, y + oy, x + ox + dx, y + oy + dy); d.line(q, c, 3); dh.line(q, z, 3)
    a = np.asarray(im, float) / 255; saveA('hay', a, np.ones((n, n))); nrm('hay', ndi.gaussian_filter(np.asarray(hm, float) / 255, .8, mode='wrap'), 4)
def plaster():
    n = 1024; h = norm01(fnoise(n, 2.4, 191)); fine = norm01(fnoise(n, 1.2, 192, lo=24)); d, _ = worley(n, 26, 193); w = fnoise(n, 2.4, 194) * 8; yy, xx = np.mgrid[0:n, 0:n]; e = ndi.map_coordinates(d[..., 1] - d[..., 0], [yy + w, xx + np.roll(w, 99, 0)], order=1, mode='wrap'); cr = np.exp(-(e / 1.5) ** 2) * smooth(.45, .8, norm01(fnoise(n, 2, 195)))
    col = mix(C(206, 202, 192), C(240, 238, 230), h * .7 + fine * .3); col = mix(col, C(120, 108, 92), smooth(.7, 1, norm01(fnoise(n, 2.8, 196))) * .3); col = mix(col, C(84, 78, 70), cr * .7); saveA('plaster', col, np.ones((n, n))); nrm('plaster', h * .5 + fine * .25 - cr * .5, 3.5)
def wallpaper():
    n = 1024; yy, xx = np.mgrid[0:n, 0:n] / n; s = np.abs(((xx * 8) % 1) - .5) * 2; col = mix(C(196, 190, 160), C(148, 158, 128), smooth(.42, .5, s)); line = np.exp(-((s - .46) / .03) ** 2); col = mix(col, C(120, 92, 66), line * .5)
    for j in range(8):
        for i in range(8):
            cx, cy = (i + .5) / 8, (j + .5 * (i % 2) + .25) / 8; dx = ((xx - cx + .5) % 1 - .5) * 8; dy = ((yy - cy + .5) % 1 - .5) * 8; rr = np.hypot(dx, dy); an = np.arctan2(dy, dx); pet = smooth(.17, .13, rr / (.62 + .38 * np.abs(np.cos(an * 2.5)))); col = mix(col, C(158, 74, 62), pet * .8); col = mix(col, C(214, 178, 96), smooth(.05, .03, rr)); leaf = smooth(.05, .02, np.abs(dx + .22 * dy)) * smooth(.12, .16, dy) * smooth(.4, .34, dy); col = mix(col, C(86, 104, 70), leaf * .8)
    st = smooth(.5, 1, norm01(fnoise(n, 2.8, 201))); col = mix(col, C(140, 116, 80), st * .45); f = norm01(fnoise(n, 1.4, 202, lo=20)); col *= (.9 + .12 * f)[..., None]; saveA('wallpaper', col, np.ones((n, n))); nrm('wallpaper', f * .25 + norm01(fnoise(n, 2.6, 203)) * .5, 2)
def rug():
    n = 1024; r = np.random.default_rng(14); pal = [C(140, 44, 38), C(38, 58, 92), C(206, 196, 170), C(60, 84, 62), C(196, 150, 72), C(52, 46, 44), C(150, 96, 74)]; x = 0; cols = np.zeros((n, 3)); last = -1
    while x < n:
        w = int(r.choice([10, 16, 26, 44])); k = int(r.integers(0, len(pal))); k = (k + 1) % len(pal) if k == last else k; cols[x:x + w] = pal[k] * r.uniform(.85, 1.1); x += w; last = k
    yy, xx = np.mgrid[0:n, 0:n]; wob = (fnoise(n, 2, 211) * 1.5).astype(int); c = cols[(xx + wob) % n]; rib = .5 + .5 * np.cos(xx * 2 * np.pi / 8); wv = .5 + .5 * np.cos(yy * 2 * np.pi / 16 + (xx // 8 % 2) * np.pi); f = norm01(fnoise(n, 1.2, 212, lo=30)); c = c * (.66 + .2 * rib + .1 * wv + .14 * f)[..., None]; saveA('rug', c, np.ones((n, n))); nrm('rug', rib * .5 * wv + f * .15, 4)
def tin():
    n = 1024; v = np.arange(n) / n * 2; fr = v - v.astype(int); seam = np.exp(-(np.minimum(fr, 1 - fr) / .012) ** 2)[:, None]; w = norm01(fnoise(n, 2.2, 221)); f = norm01(fnoise(n, .9, 222, lo=40)); st = norm01(fnoise(n, 2.2, 223, ax=.5, ay=4)); ru = smooth(.62, .82, norm01(fnoise(n, 2.0, 224) + .6 * fnoise(n, 1.2, 225, lo=16)) + seam * .05)
    pa = mix(C(196, 196, 196), C(236, 236, 236), w * .6 + f * .4); pa = mix(pa, C(150, 140, 130), smooth(.6, 1, st) * .3); rust = mix(C(96, 52, 30), C(150, 88, 50), f); col = mix(pa, rust, ru) * (1 - .3 * np.roll(seam, 14, 0))[..., None]; saveA('tin', col, 1 - ru); nrm('tin', seam * 1.4 + f * .1 - ru * .15 + w * .2, 4)
def canvas():
    n = 1024; yy, xx = np.mgrid[0:n, 0:n]; tw = (.5 + .5 * np.sin(xx * 2 * np.pi / 6.4)) * .5 + (.5 + .5 * np.sin(yy * 2 * np.pi / 6.4)) * .5; w = norm01(fnoise(n, 2.4, 231)); fo = norm01(fnoise(n, 3.2, 232, ax=.7, ay=2, lo=2)); st = smooth(.66, .95, norm01(fnoise(n, 2.6, 233))); se = np.exp(-((((yy / n * 2) % 1) - .5) / .006) ** 2)
    col = mix(C(178, 176, 170), C(240, 238, 232), w * .55 + tw * .2 + fo * .25); col = mix(col, C(116, 106, 90), st * .35); col *= (1 - .3 * se)[..., None]; saveA('canvas', col, np.ones((n, n))); nrm('canvas', fo * 2.4 + tw * .1 + se * .3, 3.4)
def rust():
    n = 1024; w = norm01(fnoise(n, 2.0, 241)); f = norm01(fnoise(n, 1.0, 242, lo=30)); fl = smooth(.55, .75, norm01(fnoise(n, 1.7, 243, lo=6))); col = mix(C(70, 42, 30), C(146, 88, 54), w * .6 + f * .4); col = mix(col, C(58, 54, 54), fl * .6); saveA('rust', col, np.ones((n, n))); nrm('rust', w * .5 + f * .4 - fl * .4, 4)
def signs():
    from PIL import ImageFont
    n = 1024; F = lambda f, z: ImageFont.truetype('C:/Windows/Fonts/' + f, z); im = Image.new('RGB', (n, n), (120, 110, 98)); d = ImageDraw.Draw(im); pl = Image.open(os.path.join(OUT, 'planks.webp')).convert('RGB'); wd = Image.open(os.path.join(OUT, 'boards.webp')).convert('RGB')
    def txt(box, s, font, fill, bg=None, frame=None):
        x0, y0, x1, y1 = box
        if bg: d.rectangle(box, bg)
        if frame: d.rectangle((x0 + 6, y0 + 6, x1 - 7, y1 - 7), outline=frame, width=5)
        lines = s.split('\n'); hs = [d.textbbox((0, 0), q, font=font) for q in lines]; H = sum(b[3] - b[1] for b in hs) + 12 * (len(hs) - 1); y = (y0 + y1 - H) / 2
        for q, b in zip(lines, hs): d.text(((x0 + x1 - (b[2] - b[0])) / 2 - b[0], y - b[1]), q, font=font, fill=fill); y += b[3] - b[1] + 12
    txt((0, 0, 1024, 128), 'O S U U S K A U P P A', F('georgiab.ttf', 72), (232, 214, 164), (30, 62, 46), (196, 160, 92))
    for i, q in enumerate(('KIRKKO  0,4', 'HONKAJÄRVI', 'SAHA  1,1', 'VIIPURI  46')): txt((512 * (i % 2), 128 + 96 * (i // 2), 512 * (i % 2) + 512, 224 + 96 * (i // 2)), q, F('arialbd.ttf', 58), (26, 26, 26), (226, 222, 208), (26, 26, 26))
    def crate(x, y, w, h, s, tint, ink, z):
        q = np.asarray(pl.crop((40, 60, 40 + w * 2, 60 + h * 2)).resize((w, h)), float) * np.array(tint); im.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), (x, y)); m = Image.new('L', (w, h), 0); md = ImageDraw.Draw(m); f = F('impact.ttf', z); L = s.split('\n'); hh = z * 1.12
        for k, t in enumerate(L): b = md.textbbox((0, 0), t, font=f); md.text(((w - b[2]) / 2, h / 2 - hh * len(L) / 2 + k * hh - 4), t, font=f, fill=235)
        a = np.asarray(m, float) * (.35 + .65 * (fnoise(256, 1.6, x + y + 3, lo=6)[:h, :w] > -.7)) if h <= 256 and w <= 256 else np.asarray(m, float) * .85; im.paste(Image.new('RGB', (w, h), ink), (x, y), Image.fromarray(a.astype(np.uint8)))
    crate(0, 320, 384, 176, '7,62 x 53 R\n900 KPL  LAPUA', (1.12, 1.02, .82), (34, 30, 26), 52); crate(384, 320, 384, 176, 'ПАТРОНЫ\n7,62 мм  ЛПС', (.72, .8, .54), (24, 24, 20), 56); crate(768, 320, 256, 176, 'KRANAATIT\nM/32', (1.05, .98, .8), (120, 30, 22), 46); crate(0, 496, 384, 176, 'ГРАНАТЫ Ф-1\n20 штук', (.7, .78, .52), (222, 214, 190), 52); crate(384, 496, 384, 176, 'HUOLTO\n4. KOMPPANIA', (1.0, .96, .82), (30, 28, 26), 50)
    # map on the table
    x, y, s = 768, 496, 256; d.rectangle((x, y, x + s, y + s), (222, 212, 184)); h = fnoise(256, 3.4, 77, lo=2)
    q = np.asarray(im.crop((x, y, x + s, y + s)), float).copy(); iso = np.abs((h * 4) % 1 - .5) < .07; q[iso] = q[iso] * .6 + np.array([140, 96, 60]) * .4; q[h < -1.1] = (150, 182, 196); fo = fnoise(256, 3, 78, lo=2) > .5; q[fo] = q[fo] * .75 + np.array([110, 142, 92]) * .25; im.paste(Image.fromarray(q.astype(np.uint8)), (x, y)); d.line([(x + 10, y + 200), (x + 90, y + 150), (x + 150, y + 160), (x + 246, y + 70)], (150, 40, 30), 4)
    for k in range(7): d.line([(x + 40 + k * 28, y + 60 + k * 14), (x + 60 + k * 28, y + 52 + k * 14)], (30, 60, 130), 5)
    for k in range(1, 4): d.line([(x + k * 64, y), (x + k * 64, y + s)], (180, 168, 140), 1); d.line([(x, y + k * 64), (x + s, y + k * 64)], (180, 168, 140), 1)
    # clock face, notice, shelf goods, books
    d.ellipse((4, 676, 252, 924), (236, 232, 220), (40, 34, 30), 10)
    for k in range(12): a = k * np.pi / 6; d.line([(128 + np.sin(a) * 88, 800 - np.cos(a) * 88), (128 + np.sin(a) * 108, 800 - np.cos(a) * 108)], (30, 26, 24), 9 if k % 3 == 0 else 5)
    d.line([(128, 800), (128 + 60, 800 + 28)], (24, 22, 22), 11); d.line([(128, 800), (128 - 20, 800 - 92)], (24, 22, 22), 7)
    txt((256, 672, 448, 928), 'ILMOITUS', F('georgiab.ttf', 30), (40, 34, 30), (224, 216, 194)); d.rectangle((262, 678, 442, 922), outline=(60, 50, 44), width=3)
    for k in range(9): d.line([(276, 832 + k * 9), (428 - (k * 37 % 50), 832 + k * 9)], (90, 82, 74), 3)
    r = np.random.default_rng(3); xx = 452
    while xx < 1020: w = int(r.integers(16, 44)); hh = int(r.integers(60, 118)); c = tuple(int(v) for v in r.choice([[150, 48, 38], [44, 74, 108], [206, 186, 132], [58, 92, 66], [196, 142, 62], [222, 214, 200], [92, 62, 48]])); d.rectangle((xx, 800 - hh, xx + w, 800), c, (30, 24, 20)); d.rectangle((xx + 3, 800 - hh * .62, xx + w - 3, 800 - hh * .3), (232, 222, 196)); xx += w + int(r.integers(1, 7))
    xx = 452
    while xx < 1020: w = int(r.integers(8, 20)); hh = int(r.integers(80, 122)); c = tuple(int(v) for v in r.choice([[98, 40, 34], [40, 52, 74], [74, 60, 42], [56, 70, 52], [130, 100, 66]])); d.rectangle((xx, 928 - hh, xx + w, 928), c, (20, 16, 14)); d.line([(xx + 2, 928 - hh + 16), (xx + w - 2, 928 - hh + 16)], (190, 160, 96), 2); xx += w
    for k in range(4): txt((k * 256, 932, k * 256 + 256, 1024), ('RAUHASSA', 'TALLI', 'POSTI', 'ASEMA')[k], F('georgiab.ttf', 40), (50, 44, 40), (206, 202, 192))
    a = np.asarray(im, float) / 255; g = norm01(fnoise(n, 2, 251)); f = norm01(fnoise(n, 1.2, 252, lo=20)); a = a * (.84 + .16 * g + .05 * f)[..., None]; saveA('signs', a, np.ones((n, n))); nrm('signs', f * .2 + g * .1, 2)
def flags():
    h, w = 320, 512; f = fnoise(512, 1.6, 261, lo=8)[:h, :w] * .012; yy, xx = np.mgrid[0:h, 0:w]; tw = ((xx + yy) % 3 == 0) * .02
    fi = np.ones((h, w, 3)) * C(238, 238, 236); fi[(np.abs(yy - h / 2) < h * 3 / 22) | (np.abs(xx - w * 6.5 / 18) < w * 1.5 / 18)] = C(10, 58, 122); save('flag_fi', fi + (f - tw)[..., None])
    S = 4; im = Image.new('RGB', (w * S, h * S), (178, 20, 22)); d = ImageDraw.Draw(im); g = (232, 186, 52); cx, cy, k = 92 * S, 104 * S, 1.0 * S
    star = lambda x, y, r0, r1: [(x + np.sin(i * np.pi / 5) * (r0 if i % 2 == 0 else r1), y - np.cos(i * np.pi / 5) * (r0 if i % 2 == 0 else r1)) for i in range(10)]
    d.polygon(star(cx, 34 * S, 17 * S, 6.8 * S), g); d.polygon(star(cx, 34 * S, 10 * S, 4 * S), (178, 20, 22)); q = [(cx + np.cos(a) * 40 * k, cy + np.sin(a) * 40 * k) for a in np.linspace(-1.15, 2.35, 40)] + [(cx - 6 * k + np.cos(a) * 33 * k, cy - 5 * k + np.sin(a) * 33 * k) for a in np.linspace(2.35, -1.0, 40)]; d.polygon(q, g)
    d.line([(cx - 30 * k, cy + 30 * k), (cx - 44 * k, cy + 44 * k)], g, int(10 * k)); d.line([(cx - 16 * k, cy - 16 * k), (cx + 38 * k, cy + 40 * k)], g, int(9 * k)); d.polygon([(cx - 34 * k, cy - 12 * k), (cx - 10 * k, cy - 36 * k), (cx + 2 * k, cy - 24 * k), (cx - 22 * k, cy)], g)
    save('flag_su', np.asarray(im.resize((w, h), Image.LANCZOS), float) / 255 + (f - tw)[..., None]); save('flag_none', np.ones((h, w, 3)) * C(196, 196, 192) + (f - tw)[..., None])

if __name__ == '__main__':
    for f in (sys.argv[1:] or ['snow', 'ground', 'wood', 'bark', 'hard', 'cloth', 'fx', 'siding', 'boardsv', 'shingle', 'masonry', 'hay', 'plaster', 'wallpaper', 'rug', 'tin', 'canvas', 'rust', 'signs', 'flags']): globals()[f](); print('ok', f)
