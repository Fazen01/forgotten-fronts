"""Ground and crop textures for summer maps. Uses the same helpers as textures.py."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures import *
N = 1024
def strokes(base, sets, seed, blur=.7):
    """Draw many short lines on a tiling picture. sets: (count, colours dark->light, length range, width, angle spread or None, curl). Later lines lie on top and are brighter."""
    r = np.random.default_rng(seed); im = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8)); hm = Image.new('L', (N, N), 40); d, dh = ImageDraw.Draw(im), ImageDraw.Draw(hm); jobs = []
    for cnt, cols, ln, w, spread, curl in sets:
        c0, c1 = np.array(cols[0], float), np.array(cols[1], float)
        for i in range(cnt):
            k = i / cnt; a = r.uniform(0, 6.283) if spread is None else r.normal(0, spread); jobs.append((k + r.uniform(0, .25), r.random(2) * N, a, r.uniform(*ln), (c0 + (c1 - c0) * r.random()) * (.42 + .58 * min(1, k + .1)) * r.uniform(.85, 1.12), w, r.normal(0, curl), int(50 + 200 * k * r.uniform(.7, 1))))
    jobs.sort(key=lambda j: j[0])
    for _, (x, y), a, L, c, w, cu, z in jobs:
        pts = [(0., 0.)]; 
        for q in range(3): pts.append((pts[-1][0] + np.cos(a + cu * q) * L / 3, pts[-1][1] + np.sin(a + cu * q) * L / 3))
        col = tuple(int(v) for v in np.clip(c, 0, 255))
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                if -L < x + ox < N + L and -L < y + oy < N + L: P = [(x + ox + u, y + oy + v) for u, v in pts]; d.line(P, col, w); dh.line(P, z, w)
    return np.asarray(im, float) / 255, ndi.gaussian_filter(np.asarray(hm, float) / 255, blur, mode='wrap')
def grass():
    n1 = norm01(fnoise(N, 2.6, 301)); base = mix(C(34, 34, 18), C(58, 56, 28), n1)
    a, h = strokes(base, [(26000, ((66, 82, 34), (112, 128, 58)), (16, 44), 3, None, .25), (9000, ((92, 108, 46), (138, 148, 76)), (18, 50), 2, None, .3), (2600, ((136, 126, 78), (176, 162, 108)), (12, 40), 2, None, .2)], 302)
    r = np.random.default_rng(303); im = Image.fromarray((a * 255).astype(np.uint8)); d = ImageDraw.Draw(im)  # clover leaves
    for _ in range(420):
        x, y = r.random(2) * N; g = r.uniform(.8, 1.1); q = r.uniform(4, 7)
        for k in range(3): t = k * 2.094 + r.random(); cx, cy = (x + np.cos(t) * q) % N, (y + np.sin(t) * q) % N; d.ellipse((cx - q * .8, cy - q * .8, cx + q * .8, cy + q * .8), (int(72 * g), int(104 * g), int(48 * g)))
    a = np.asarray(im, float) / 255; a = mix(a, a * np.array([1.12, 1.02, .82]), smooth(.45, .8, norm01(fnoise(N, 2.4, 304))) * .7)
    save('s_grass', a); nrm('s_grass', h, 4)
def dry():
    n1 = norm01(fnoise(N, 2.6, 311)); base = mix(C(70, 58, 38), C(104, 88, 58), n1)
    a, h = strokes(base, [(15000, ((112, 104, 60), (164, 150, 92)), (14, 42), 2, None, .3), (9000, ((92, 100, 50), (130, 132, 72)), (12, 34), 2, None, .3), (3000, ((168, 152, 104), (204, 186, 136)), (16, 46), 2, None, .15)], 312)
    save('s_dry', a); nrm('s_dry', h, 4)
def forest():
    n1 = norm01(fnoise(N, 2.2, 321)); base = mix(C(46, 34, 24), C(84, 62, 42), n1); ms = smooth(.48, .66, norm01(fnoise(N, 2.3, 322)) * .8 + .2 * norm01(fnoise(N, 1.2, 323, lo=20)))
    a, h = strokes(base, [(26000, ((88, 60, 38), (140, 98, 62)), (8, 20), 2, None, .1), (5000, ((120, 96, 66), (160, 132, 96)), (10, 24), 1, None, .1), (240, ((64, 52, 42), (112, 98, 84)), (50, 150), 4, None, .2)], 324)
    fine = norm01(fnoise(N, 1.1, 325, lo=24)); moss = mix(C(48, 60, 24), C(112, 122, 52), fine); a = mix(a, moss, ms * .92); h = h * (1 - ms * .6) + ms * (.55 + .6 * fine)
    r = np.random.default_rng(326); im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for _ in range(700):  # bilberry and lingonberry leaves
        x, y = r.random(2) * N; t = r.uniform(0, 6.28); q = r.uniform(4, 8); g = r.uniform(.7, 1.15); d.polygon([((x + np.cos(t + b) * q * m), (y + np.sin(t + b) * q * m)) for b, m in ((0, 1.3), (1.2, .6), (3.14, 1.3), (-1.2, .6))], (int(66 * g), int(88 * g), int(44 * g)))
    a = np.asarray(im, float) / 255; save('s_forest', a); nrm('s_forest', ndi.gaussian_filter(h, .8, mode='wrap'), 5)
def dirt():
    h = norm01(fnoise(N, 2.3, 331)); fine = norm01(fnoise(N, 1.0, 332, lo=30)); d, i = worley(N, 700, 333); r = np.random.default_rng(334); sz = r.uniform(2, 11, 700)[i[..., 0]]; st = smooth(sz, sz * .55, d[..., 0]) * (r.random(700)[i[..., 0]] > .45); tone = r.uniform(.8, 1.15, 700)[i[..., 0]]
    col = mix(C(126, 104, 78), C(172, 148, 114), h * .65 + fine * .35); col = mix(col, C(108, 88, 66), smooth(.62, .9, norm01(fnoise(N, 2.0, 335))) * .5); col = mix(col, C(146, 138, 128) * tone[..., None], st * .85)
    save('s_dirt', col); nrm('s_dirt', h * .5 + fine * .22 + st * .55, 5)
def field():
    yy = np.linspace(0, 1, N, endpoint=False)[:, None]; w = fnoise(N, 2.4, 341) * .006; row = .5 + .5 * np.cos((yy + w) * 2 * np.pi * 18); clod = norm01(fnoise(N, 1.7, 342, lo=8)); base = mix(C(74, 56, 40), C(124, 98, 72), clod * .7 + row * .3)
    a, h = strokes(base, [(5200, ((142, 122, 76), (198, 176, 118)), (10, 34), 2, None, .15), (2200, ((96, 104, 50), (132, 136, 72)), (10, 26), 2, None, .3)], 343)
    save('s_field', a); nrm('s_field', h * .5 + clod * .6 + row * .7, 5)
def bed():
    d, i = worley(N, 900, 351); r = np.random.default_rng(352); e = d[..., 1] - d[..., 0]; st = smooth(1.5, 9, e); t = r.random((900, 2))[i[..., 0]]; fine = norm01(fnoise(N, 1.4, 353, lo=16)); tone = mix(C(92, 78, 58), C(150, 134, 108), t[..., 0]); tone = mix(tone, C(104, 100, 94), (t[..., 1] > .65) * .7)
    silt = smooth(.5, .72, norm01(fnoise(N, 2.4, 354))); col = mix(C(58, 48, 34), tone * (.78 + .3 * fine)[..., None], st); col = mix(col, mix(C(96, 80, 54), C(128, 108, 76), fine), silt * .8)
    save('s_bed', col); nrm('s_bed', st * (1 - silt * .8) + fine * .2, 5)
def puddle():
    """Wet, churned earth."""
    h = norm01(fnoise(N, 2.4, 361)); fine = norm01(fnoise(N, 1.3, 362, lo=16)); d, _ = worley(N, 320, 363); c = smooth(4, 16, d[..., 0]); col = mix(C(72, 54, 38), C(118, 94, 68), h * .7 + fine * .3); col = mix(col, C(52, 40, 30), (1 - c) * .35); save('s_mud', col); nrm('s_mud', h * .8 + fine * .35 + c * .2, 6)
def ripples():
    """Tiling ripples for rivers: slopes in red and green, foam in blue, height in alpha."""
    n = 512; h = sum(k * fnoise(n, b, s, ax=x, ay=y, lo=lo) for k, b, s, x, y, lo in ((1, 3.2, 371, 1, 1.5, 5), (.45, 2.6, 372, 1.3, 1, 14), (.2, 2.2, 373, 1, 1, 34))); dx = np.roll(h, -1, 1) - np.roll(h, 1, 1); dy = np.roll(h, -1, 0) - np.roll(h, 1, 0); s = 1 / (np.abs(np.stack([dx, dy])).max() + 1e-9); d, _ = worley(n, 160, 374); foam = np.exp(-((d[..., 1] - d[..., 0]) / 3.2) ** 2) * smooth(.4, .8, norm01(fnoise(n, 2.4, 375)))
    rgba('s_water', np.stack([dx * s * .5 + .5, dy * s * .5 + .5, foam], -1), norm01(h) * .5 + .5)
def tiles():
    """Red clay roof tiles: 8 wide and 6 high on 2 x 2 metres."""
    n = 1024; r = np.random.default_rng(381); C8, R6 = 8, 6; yy, xx = np.mgrid[0:n, 0:n]; fx = xx / n * C8; fy = yy / n * R6; row = fy.astype(int) % R6; col = np.floor(fx).astype(int) % C8; u = fx - np.floor(fx); v = fy - np.floor(fy); rnd = r.random((R6, C8, 3))[row, col]
    roll = np.exp(-((u - .24) / .17) ** 2) * 1.0 - .35 * np.exp(-((u - .72) / .22) ** 2); h = roll * .9 + v * .55 + (rnd[..., 0] - .5) * .12; step = smooth(0, .09, v); seam = np.exp(-(np.minimum(u, 1 - u) / .035) ** 2)
    f = norm01(fnoise(n, 1.6, 382, lo=6)); fine = norm01(fnoise(n, .9, 383, lo=40)); c = mix(C(148, 72, 48), C(196, 112, 76), rnd[..., 1] * .7 + f * .3); c = mix(c, C(108, 62, 52), (rnd[..., 2] > .86) * .5); c *= (.62 + .3 * smooth(-.2, .7, roll) + .16 * fine)[..., None]; c *= (.42 + .58 * step)[..., None]; c *= (1 - .45 * seam)[..., None]
    moss = smooth(.7, .92, norm01(fnoise(n, 2.2, 384)) + .12 * (1 - step)); c = mix(c, mix(C(74, 82, 52), C(108, 112, 76), fine), moss * .7); lich = smooth(2.0, 2.5, fnoise(n, 1.0, 385, lo=30)); c = mix(c, C(176, 172, 150), lich * .5); save('tiles', c); nrm('tiles', h * 1.5 + fine * .06 - seam * .25, 5)
def seam():
    """Folded sheet-iron roof, painted: standing seams every 0.6 m, cross joints, streaks and a little rust. Grey, so any paint colour works. 1024 = 2.4 m."""
    n = 1024; yy, xx = np.mgrid[0:n, 0:n]; fx = xx / 256; u = fx % 1; k = fx.astype(int) % 4; off = np.array([0, .5, .15, .65])[k]; v = (yy / 512 + off) % 1; e = np.minimum(u, 1 - u); st = np.exp(-(e / .022) ** 2); jo = np.exp(-(np.minimum(v, 1 - v) / .009) ** 2); f = norm01(fnoise(n, 1.0, 421, lo=30)); w = norm01(fnoise(n, 2.4, 422)); strk = norm01(fnoise(n, 1.8, 423, ax=5, ay=.35)); tone = np.array([.96, 1.0, .93, 1.02])[k]
    c = np.ones((n, n, 3)) * .84 * tone[..., None]; c *= (.86 + .14 * w + .05 * f)[..., None]; c = mix(c, C(150, 146, 140), smooth(.62, .95, strk) * .4); c *= (1 - .34 * np.exp(-((u - .05) / .03) ** 2) - .22 * jo)[..., None]; ru = smooth(.8, .97, norm01(fnoise(n, 1.7, 424, lo=4)) + .16 * st + .22 * jo); c = mix(c, mix(C(92, 62, 48), C(128, 88, 66), f), ru * .75); c = np.clip(c + (st * .1)[..., None], 0, 1); save('seam', c); nrm('seam', st * 2.6 + jo * .5 + w * .5 + f * .05 - ru * .1, 4)
def _leaf(X, Y, cx, cy, a, L, W, n=1.0):
    """How far inside a leaf (0..1) every point is; tiles over n."""
    dx, dy = (X - cx + n / 2) % n - n / 2, (Y - cy + n / 2) % n - n / 2; u, v = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a); t = u / L; w = W * np.sqrt(np.clip(t * (1 - t) * 4, 0, 1)) * (1.15 - .5 * t); return smooth(0, .0022, w - np.abs(v)) * ((t > 0) & (t < 1)), np.abs(v), t
def _aged(c, seed):
    """Paper that has hung for years: faint stains, fading and grain."""
    n = c.shape[0]; st = smooth(.62, 1, norm01(fnoise(n, 2.8, seed))); f = norm01(fnoise(n, 1.4, seed + 1, lo=20)); return mix(c, C(150, 126, 88), st * .3) * (.92 + .1 * f)[..., None], f
def roses():
    """Wallpaper: roses on a climbing trellis, cream ground."""
    n = 1024; yy, xx = np.mgrid[0:n, 0:n] / n; c = np.ones((n, n, 3)) * C(233, 224, 202); c = mix(c, C(222, 210, 184), .5 + .5 * np.sin(xx * 2 * np.pi * 64) * .5)
    for sg in (1, -1): p = ((xx + sg * (yy + .012 * np.sin(yy * 2 * np.pi * 8))) * 4 + .5) % 1; c = mix(c, C(128, 146, 104), smooth(.03, .012, np.abs(p - .5)) * .8)
    r = np.random.default_rng(431)
    for i in range(4):
        for j in range(8):
            cx, cy = (i + .5 * (j % 2)) / 4, j / 8
            for a, L in ((.5, .062), (2.3, .058), (3.9, .062), (5.5, .056)): m, d, t = _leaf(xx, yy, cx, cy, a + r.uniform(-.2, .2), L, .012); c = mix(c, mix(C(96, 118, 74), C(134, 150, 98), t.clip(0, 1)), m); c = mix(c, C(82, 100, 64), m * smooth(.0018, .0006, d) * .7)
            dx, dy = (xx - cx + .5) % 1 - .5, (yy - cy + .5) % 1 - .5; rr = np.hypot(dx, dy); an = np.arctan2(dy, dx); red = (i + j // 2) % 3 != 0; dk, lt = (C(150, 62, 66), C(208, 128, 122)) if red else (C(186, 138, 80), C(226, 192, 130)); R = .033 * (1 + .07 * np.cos(an * 5 + i)); sw = .5 + .5 * np.sin(rr * 520 - an * 2 + i); m = smooth(R, R - .002, rr); c = mix(c, mix(dk, lt, sw * .75 + .25 * smooth(0, .03, rr)), m)
    c, f = _aged(c, 432); save('roses', c); nrm('roses', f * .22, 2)
def damask():
    """Wallpaper: large ornaments, tone in tone. Grey, so the surface table gives it a colour."""
    n = 1024; yy, xx = np.mgrid[0:n, 0:n] / n; m = np.zeros((n, n)); X, Y = xx * 2, yy * 2  # two repeats across
    og = np.zeros((n, n))
    for ox, oy in ((0, 0), (.5, .5)):
        dx, dy = (X - ox + .5) % 1 - .5, (Y - oy + .5) % 1 - .5; w = .235 * (np.cos(np.pi * np.clip(dy / .5, -1, 1)) * .5 + .5) ** .8 + .012; e = np.abs(np.abs(dx) - w); og = np.maximum(og, smooth(.014, .009, e)); A = np.abs(dx); r = np.hypot(dx, dy * .8); an = np.arctan2(dy * .8, dx)
        og = np.maximum(og, smooth(0, .006, .085 * (.62 + .38 * np.abs(np.cos(an * 4))) - r)); og *= 1 - smooth(.004, 0, np.abs(r - .032)) * (r < .06)
        for s_ in (-1, 1):
            for a, L, W, ys in ((1.12, .16, .02, .06), (.55, .12, .018, .05), (1.45, .24, .017, .07)):
                for sx in (-1, 1): q, d, t = _leaf(dx * sx, dy * s_, .0, ys, a, L, W, 4.0); og = np.maximum(og, q * (1 - .55 * smooth(.003, .001, d)))
    f0 = norm01(fnoise(n, 1.1, 441, lo=60)); g = .80 + .035 * np.sin(yy * 2 * np.pi * 170); c = np.ones((n, n, 3)) * g[..., None]; c = mix(c, C(247, 243, 233), og * .62); c, f = _aged(c, 442); save('damask', c); nrm('damask', og * .5 + f * .2 + f0 * .08, 2)
def twigs():
    """Wallpaper of the 1930s: leaning sprigs with leaves and berries on warm yellow."""
    n = 1024; yy, xx = np.mgrid[0:n, 0:n] / n; c = np.ones((n, n, 3)) * C(226, 204, 158); c = mix(c, C(216, 190, 142), smooth(.45, .55, np.abs(((xx * 6) % 1) - .5) * 2) * .5); r = np.random.default_rng(451)
    for i in range(3):
        for j in range(4):
            cx, cy = (i + .5 * (j % 2) + .12) / 3, (j + .5) / 4; lean = .22 if (i + j) % 2 else -.22
            for k in range(70): t = k / 69; px, py = cx + lean * .2 * t * t, cy + .085 - .19 * t; d = np.hypot((xx - px + .5) % 1 - .5, (yy - py + .5) % 1 - .5); c = mix(c, C(110, 84, 58), smooth(.0034, .0018, d))
            for k in range(8): t = .1 + k * .115; px, py = cx + lean * .2 * t * t, cy + .085 - .19 * t; sg = 1 if k % 2 else -1; m, d, q = _leaf(xx, yy, px, py, -np.pi / 2 + sg * .95 + lean, .062 - .022 * t, .0105); col = [C(122, 132, 84), C(152, 128, 72), C(104, 120, 92)][(k + i + j) % 3]; c = mix(c, col, m); c = mix(c, C(232, 214, 170), m * smooth(.0016, .0006, d) * .6)
            for k in range(3): px, py = cx + lean * .2 + r.uniform(-.022, .022), cy - .105 + r.uniform(-.016, .016); d = np.hypot((xx - px + .5) % 1 - .5, (yy - py + .5) % 1 - .5); c = mix(c, C(166, 70, 48), smooth(.0085, .0065, d)); c = mix(c, C(222, 150, 116), smooth(.003, .001, np.hypot((xx - px + .002 + .5) % 1 - .5, (yy - py + .0025 + .5) % 1 - .5)))
    c, f = _aged(c, 452); save('twigs', c); nrm('twigs', f * .22, 2)
def rug_s():
    """Rag rug of the summer houses: wide calm bands with rows of diamonds, blue, cream and madder."""
    n = 1024; yy, xx = np.mgrid[0:n, 0:n]; x = (xx + (fnoise(n, 2, 461) * 1.5).astype(int)) % n; base = np.zeros((n, n, 3)); B = [(0, 150, (214, 202, 174)), (150, 176, (52, 66, 88)), (176, 336, (120, 142, 158)), (336, 362, (52, 66, 88)), (362, 512, (214, 202, 174)), (512, 538, (120, 44, 38)), (538, 698, (168, 92, 68)), (698, 724, (120, 44, 38)), (724, 874, (214, 202, 174)), (874, 900, (64, 78, 58)), (900, 998, (132, 144, 104)), (998, 1024, (64, 78, 58))]
    for a, e, col in B: base[(x >= a) & (x < e)] = C(*col)
    for mid, col, hw in ((75, (120, 44, 38), 44), (256, (222, 212, 186), 52), (437, (52, 66, 88), 44), (618, (226, 208, 170), 52), (799, (64, 78, 58), 44)): d = np.abs(x - mid) / hw + np.abs(((yy + 64) % 128) - 64) / 58; base[(d < 1) & (d > .45)] = C(*col); base[d < .22] = C(*col)
    rib = .5 + .5 * np.cos(xx * 2 * np.pi / 8); wv = .5 + .5 * np.cos(yy * 2 * np.pi / 16 + (xx // 8 % 2) * np.pi); f = norm01(fnoise(n, 1.2, 462, lo=30)); w = norm01(fnoise(n, 2.4, 463)); base = mix(base, C(150, 138, 118), smooth(.55, 1, w) * .35); save('rug_s', base * (.62 + .2 * rib + .1 * wv + .16 * f)[..., None]); nrm('rug_s', rib * .5 * wv + f * .15, 4)
def ballast():
    """Crushed stone under railway tracks."""
    d, i = worley(N, 1900, 391); r = np.random.default_rng(392); e = d[..., 1] - d[..., 0]; st = smooth(1, 6, e); t = r.random((1900, 3))[i[..., 0]]; fine = norm01(fnoise(N, 1.3, 393, lo=20)); c = mix(C(98, 94, 90), C(150, 144, 136), t[..., 0]); c = mix(c, C(124, 98, 80), (t[..., 1] > .7) * .5); w = norm01(fnoise(N, 2.4, 394)); c = c * (.8 + .3 * fine)[..., None]; c = mix(c, C(112, 88, 66), smooth(.5, .9, w) * .35); save('ballast', mix(C(40, 36, 32), c, st)); nrm('ballast', smooth(0, 13, e) * 1.2 + (t[..., 2] - .5) * .7 * st + fine * .12, 6)
def ceramic():
    """Glazed tiles, 8 x 8 on a metre and a bit, some of them cracked."""
    n = 1024; r = np.random.default_rng(401); yy, xx = np.mgrid[0:n, 0:n]; fx, fy = xx / 128, yy / 128; u, v = fx % 1, fy % 1; k = r.random((8, 8, 3))[fy.astype(int), fx.astype(int)]; e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); g = smooth(.012, .03, e); f = norm01(fnoise(n, 2.2, 402)); d, _ = worley(n, 60, 403); cr = np.exp(-((d[..., 1] - d[..., 0]) / 1.4) ** 2) * (k[..., 1] > .84)
    c = mix(C(226, 226, 220), C(246, 246, 242), k[..., 0]) * (.93 + .08 * f)[..., None]; c = mix(c, C(150, 140, 122), smooth(.72, 1, norm01(fnoise(n, 2.6, 404))) * .35); c = mix(c, C(80, 74, 66), cr * .8); save('ceramic', mix(C(120, 114, 104), c, g)); nrm('ceramic', smooth(.01, .06, e) * 1.0 - cr * .25 + (k[..., 2] - .5) * .1, 3)
def signs2():
    """Signs, blackboard, maps and lettering for the summer of 1944."""
    from PIL import Image, ImageDraw, ImageFont
    n = 1024; F = lambda f, z: ImageFont.truetype('C:/Windows/Fonts/' + f, z); im = Image.new('RGB', (n, n), (120, 110, 98)); d = ImageDraw.Draw(im); INK = (28, 28, 28); r = np.random.default_rng(411)
    def txt(box, s, font, fill, bg=None, frame=None, gap=10, w=4):
        x0, y0, x1, y1 = box
        if bg: d.rectangle((x0, y0, x1 - 1, y1 - 1), bg)
        if frame: d.rectangle((x0 + 6, y0 + 6, x1 - 7, y1 - 7), outline=frame, width=w)
        L = s.split('\n'); b = [d.textbbox((0, 0), q, font=font) for q in L]; H = sum(q[3] - q[1] for q in b) + gap * (len(L) - 1); y = (y0 + y1 - H) / 2
        for q, k in zip(L, b): d.text(((x0 + x1 - (k[2] - k[0])) / 2 - k[0], y - k[1]), q, font=font, fill=fill); y += k[3] - k[1] + gap
    W, WH = (238, 236, 226), (228, 224, 208); txt((0, 0, 1024, 128), 'R U I S K O S K I', F('arialbd.ttf', 78), INK, W, INK, w=6)
    txt((0, 128, 512, 192), 'VIIPURI 27 KM    ANTREA 12 KM', F('arialbd.ttf', 26), INK, W, INK, w=2); txt((512, 128, 1024, 192), 'KANSAKOULU', F('georgiab.ttf', 44), (40, 36, 32), (214, 208, 190))
    txt((0, 192, 512, 288), 'OSUUSMEIJERI', F('georgiab.ttf', 56), (236, 226, 196), (38, 62, 88), (196, 176, 120)); txt((512, 192, 1024, 288), 'MAKASIINI  2', F('impact.ttf', 58), (232, 226, 206), (112, 44, 32))
    for k, q in enumerate(('IHANTALA  6', 'VIIPURI  21', 'TALI  4', 'ASEMA  1')): x, y = 512 * (k % 2), 288 + 80 * (k // 2); txt((x, y, x + 512, y + 80), q, F('arialbd.ttf', 52), INK, (226, 196, 92), INK)
    # the blackboard on the last day of school
    x0, y0 = 0, 448; bb = np.ones((320, 512, 3)) * C(38, 52, 46); sm_ = fnoise(512, 2.6, 412, ax=.4)[:320]; bb += (np.clip(sm_, 0, 2) * .035)[..., None]; im.paste(Image.fromarray((np.clip(bb, 0, 1) * 255).astype(np.uint8)), (x0, y0)); ch = (222, 226, 214); d.text((28, 460), 'Keskiviikko 31. toukokuuta 1944', font=F('segoesc.ttf', 24), fill=ch); d.text((52, 520), 'Hyvää kesää!', font=F('segoescb.ttf', 54), fill=ch); d.line([(60, 606), (400, 598)], ch, 3)
    for k, q in enumerate(('7 x 8 = 56', '9 x 6 = 54', '12 x 4 = 48')): d.text((40, 624 + k * 38), q, font=F('segoesc.ttf', 24), fill=ch)
    sx, sy = 400, 680; d.ellipse((sx - 34, sy - 34, sx + 34, sy + 34), outline=(232, 204, 110), width=4); [d.line([(sx + np.cos(a) * 44, sy + np.sin(a) * 44), (sx + np.cos(a) * 64, sy + np.sin(a) * 64)], (232, 204, 110), 4) for a in np.linspace(0, 6.283, 13)[:-1]]
    # wall map of the isthmus: sea, land, lake
    q = np.ones((320, 256, 3)) * C(206, 214, 170); X, Y = np.meshgrid(np.arange(256), np.arange(320)); w = fnoise(512, 2.6, 413, lo=2)[:320, :256] * 10; sea = (X * .9 + Y * .55 + w < 120) & (Y > 40); lake = (X * .8 - Y * .35 + w * 1.2 > 150); q[sea | lake] = C(150, 186, 204); edge = ndi.binary_dilation(sea | lake, iterations=2) & ~(sea | lake); q[edge] = C(96, 96, 84); f = fnoise(512, 2.4, 414, lo=5)[:320, :256]; q[(f > .9) & ~(sea | lake)] = C(166, 190, 132); q[(f < -1.5) & ~(sea | lake)] = C(150, 186, 204); im.paste(Image.fromarray((q * 255).astype(np.uint8)), (512, 448))
    d.line([(560, 768), (610, 660), (640, 590), (700, 470)], (150, 40, 34), 4); [d.ellipse((a - 5, b - 5, a + 5, b + 5), INK) for a, b in ((612, 656), (642, 588), (590, 710), (694, 480))]; txt((512, 448, 768, 486), 'KARJALAN KANNAS', F('georgiab.ttf', 21), INK, (232, 224, 198)); d.rectangle((513, 449, 766, 766), outline=(60, 48, 38), width=4); d.text((622, 650), 'Viipuri', font=F('georgiab.ttf', 16), fill=INK); d.text((652, 582), 'Ihantala', font=F('georgiab.ttf', 14), fill=INK)
    # timetable, travel poster
    d.rectangle((768, 448, 959, 703), (232, 226, 206)); txt((768, 452, 960, 484), 'AIKATAULU', F('georgiab.ttf', 24), (120, 30, 24))
    for k in range(10):
        y = 492 + k * 20; d.line([(776, y + 17), (952, y + 17)], (150, 140, 120), 1); d.text((780, y), ('Viipuri', 'Tali', 'Ruiskoski', 'Antrea', 'Hiitola', 'Elisenvaara', 'Sortavala', 'Tammisuo', 'Pilppula', 'Kavantsaari')[k], font=F('arial.ttf', 13), fill=INK); d.text((880, y), f'{6 + k}.{int(r.integers(10, 59))}', font=F('arialbd.ttf', 13), fill=INK); d.text((918, y), f'{13 + k // 2}.{int(r.integers(10, 59))}', font=F('arial.ttf', 13), fill=INK)
    d.rectangle((768, 704, 959, 959), (164, 196, 206)); d.polygon([(768, 850), (820, 800), (880, 838), (960, 790), (960, 960), (768, 960)], (92, 128, 88)); d.polygon([(768, 900), (850, 872), (960, 888), (960, 960), (768, 960)], (66, 96, 122)); d.ellipse((896, 724, 936, 764), (240, 214, 132)); d.polygon([(806, 900), (806, 820), (846, 892)], (240, 236, 222)); d.polygon([(788, 902), (856, 902), (842, 914), (800, 914)], (98, 56, 38)); txt((768, 912, 960, 960), 'KESÄ\nKANNAKSELLA', F('georgiab.ttf', 17), (244, 238, 218), gap=6)
    # crossing, high voltage, Soviet road signs, mines
    txt((0, 768, 256, 896), 'VARO\nJUNAA', F('arialbd.ttf', 46), (170, 30, 24), W, (170, 30, 24), w=7); d.rectangle((256, 768, 383, 895), (232, 196, 60)); d.rectangle((262, 774, 377, 889), outline=INK, width=4); d.polygon([(326, 782), (296, 834), (316, 834), (302, 872), (344, 820), (322, 820), (340, 782)], INK)
    pl = Image.open(os.path.join(OUT, 'planks.webp')).convert('RGB')
    for bx, s, z, ink in (((384, 768, 768, 848), 'НА ВЫБОРГ  21', 50, (28, 26, 22)), ((384, 848, 576, 928), 'МИНЫ!', 50, (160, 26, 20)), ((576, 848, 768, 928), 'MIINOJA', 46, (160, 26, 20))): a = np.asarray(pl.crop((60, 100, 60 + (bx[2] - bx[0]) * 2, 100 + (bx[3] - bx[1]) * 2)).resize((bx[2] - bx[0], bx[3] - bx[1])), float) * np.array((1.35, 1.25, 1.05)); im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), bx[:2]); txt(bx, s, F('impact.ttf', z), ink)
    # wagon lettering, flour sack, engine plate, star
    d.rectangle((0, 896, 383, 1023), (104, 50, 38)); d.text((20, 900), 'V R', font=F('arialbd.ttf', 46), fill=(226, 220, 204)); d.text((20, 956), 'Gb 18342', font=F('arialbd.ttf', 34), fill=(226, 220, 204)); d.text((200, 906), 'Kant. 15,0 t\nTaara 9,4 t\nPituus 9,6 m', font=F('arial.ttf', 26), fill=(226, 220, 204), spacing=5)
    txt((384, 928, 768, 1024), 'RUISJAUHO  50 KG\nRUISKOSKEN MYLLY', F('impact.ttf', 32), (44, 54, 92), (190, 172, 138)); txt((768, 960, 960, 1024), 'Hv  781', F('arialbd.ttf', 44), (222, 186, 96), (30, 28, 28), (222, 186, 96))
    d.rectangle((960, 448, 1023, 511), (92, 102, 74)); st = [(992 + np.sin(i * np.pi / 5) * (30 if i % 2 == 0 else 12), 482 - np.cos(i * np.pi / 5) * (30 if i % 2 == 0 else 12)) for i in range(10)]; d.polygon(st, (226, 224, 214)); st = [(992 + np.sin(i * np.pi / 5) * (25 if i % 2 == 0 else 10), 482 - np.cos(i * np.pi / 5) * (25 if i % 2 == 0 else 10)) for i in range(10)]; d.polygon(st, (178, 26, 22))
    for k in range(3): txt((960, 512 + k * 96, 1024, 608 + k * 96), '174'[k], F('arialbd.ttf', 84), (226, 224, 214), (92, 102, 74))
    # the shop's sign, letters above each other
    d.rectangle((960, 800, 1023, 1023), (150, 34, 28)); d.rectangle((963, 803, 1020, 1020), outline=(236, 232, 218), width=2)
    for k, q in enumerate('KAUPPA'): txt((960, 806 + k * 35, 1024, 841 + k * 35), q, F('arialbd.ttf', 34), (240, 236, 224))
    a = np.asarray(im, float) / 255; g = norm01(fnoise(n, 2, 415)); f = norm01(fnoise(n, 1.2, 416, lo=20)); a = a * (.84 + .16 * g + .05 * f)[..., None]; save('signs2', a); nrm('signs2', f * .2 + g * .1, 2)
def hay_s():
    """Hay made this summer: paler and greener than the old winter straw."""
    a = np.asarray(Image.open(os.path.join(OUT, 'hay.webp')).convert('RGB'), float) / 255; l = a.mean(2, keepdims=True); g = norm01(fnoise(a.shape[0], 1.6, 431, lo=3))[..., None]; a = (a * .42 + l * .58) * (np.array((1.12, 1.10, .80)) * (1 - g * .45) + np.array((.98, 1.10, .74)) * g * .45); save('hay_s', np.clip(a, 0, 1)); Image.open(os.path.join(OUT, 'hay_n.webp')).save(os.path.join(OUT, 'hay_s_n.webp'), quality=90)
if __name__ == '__main__':
    for f in (sys.argv[1:] or ['grass', 'dry', 'forest', 'dirt', 'field', 'bed', 'puddle', 'ripples', 'tiles', 'seam', 'roses', 'damask', 'twigs', 'rug_s', 'hay_s', 'ballast', 'ceramic', 'signs2']): globals()[f](); print('ok', f)
