"""Halls of the palace in Courland: parquet in panels, stucco and gilding in relief, a painted sky for the ballroom, a sheet with landscapes, blue stove tiles and books, and the leaves of a clipped hedge. python tools/gen/palace_wall.py [parquet gilt sky sheet hedge]"""
import os, sys, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
from burma_wall import N, xx, yy, fn, sm, mix, C, save, cells, disc, seg_
sin, cos, pi = math.sin, math.cos, math.pi
def grain(seed, long=46, wide=1.2): r = np.random.default_rng(seed); g = nd.gaussian_filter(r.normal(size=(N, N)), (wide, long), mode='wrap'); return g / g.std()
def parquet():
    """Oak panels as in French palaces: a frame, and in it bands woven aslant. Two by two panels; dull and trodden, the wax is gone in places."""
    P = N // 2; x, y = xx % P, yy % P; r = np.random.default_rng(81); pan = (xx // P + 2 * (yy // P)).astype(int); n1, n2, n3 = fn(2., 82), fn(1.5, 83, 6), fn(.8, 84, 70); B = 40.; edge = np.minimum(np.minimum(x, P - x), np.minimum(y, P - y)); hor = np.minimum(y, P - y) < np.minimum(x, P - x)
    a, b = (x + y) / math.sqrt(2), (x - y) / math.sqrt(2) + 1000; q = (P - 2 * B) / math.sqrt(2) / 2; w = 34.; fa, fb = (a - B * math.sqrt(2)) % q, (b - 1000) % q; ia, ib = np.floor((a - B * math.sqrt(2)) / q).astype(int), np.floor((b - 1000) / q).astype(int); ina, inb = np.minimum(fa, q - fa) < w / 2, np.minimum(fb, q - fb) < w / 2; ka, kb = np.floor((a - B * math.sqrt(2)) / q + .5).astype(int), np.floor((b - 1000) / q + .5).astype(int); over = (ka + kb) % 2 == 0
    # which piece of wood: 0 frame, 1 band along b, 2 band along a, 3 filling
    kind = np.where(edge < B, 0, np.where(ina & (~inb | over), 1, np.where(inb, 2, 3))); da, db = w / 2 - np.minimum(fa, q - fa), w / 2 - np.minimum(fb, q - fb)
    third = (q - w) / 3; fill_a = np.clip(fa - w / 2, 0, q - w); strip = np.floor(fill_a / third).astype(int); ds = np.minimum(fill_a - strip * third, (strip + 1) * third - fill_a)
    d = np.where(kind == 0, np.minimum(edge, B - edge), np.where(kind == 1, np.where(over & inb, np.minimum(da, 99), np.where(inb, da, np.minimum(da, 99))), np.where(kind == 2, db, np.minimum(ds, np.minimum(-da, -db))))); d = np.where((kind == 1) & ~over, da, d); cut = np.where(kind == 1, np.where(over, 99, 99), np.where((kind == 2) & ina, -99, 99)); d = np.where((kind == 2), np.minimum(db, np.where(over, -da, 99)), d); d = np.where((kind == 1), np.minimum(da, np.where(~over, -db, 99)), d); mitre = np.abs(np.minimum(x, P - x) - np.minimum(y, P - y)) / math.sqrt(2); d = np.where(kind == 0, np.minimum(d, mitre + .4), d)
    idn = (kind * 7919 + ka * 131 * (kind == 1) + kb * 137 * (kind == 2) + np.where(kind == 1, kb // 1 + (ib + over), 0) * 17 + np.where(kind == 2, ia + 3, 0) * 19 + (kind == 3) * (ia * 31 + ib * 37 + strip * 41) + (kind == 0) * (hor * 3 + (x > P / 2) * 5 * ~hor + (y > P / 2) * 7 * hor) + pan * 977) % 4096; tone = r.random(4096)[idn]
    G = grain(85); rot = lambda t: nd.map_coordinates(G, [(-xx * sin(t) + yy * cos(t)) % N, (xx * cos(t) + yy * sin(t)) % N], order=1, mode='wrap'); g0, g90, gp, gm = G, G.T, rot(pi / 4), rot(-pi / 4); g = np.where(kind == 0, np.where(hor, g0, g90), np.where(kind == 1, gm, np.where(kind == 2, gp, gm)))
    e = sm(.0, 2.4, d); c = mix(C(112, 70, 38), C(190, 132, 78), np.clip(.42 + .15 * g + .55 * (tone - .5) + .18 * (n1 - .5), 0, 1)); c = np.where((kind == 3)[..., None], c * .93, c); c = np.where((kind == 0)[..., None], c * .86, c); worn = sm(.52, .82, n1 * .55 + n2 * .45); c = mix(c, C(168, 138, 104) * (.86 + .10 * g)[..., None], worn * .50); stain = sm(.72, .86, fn(1.8, 86, 3)); c = c * (1 - .30 * stain * (.6 + .4 * n2))[..., None]
    scr = nd.gaussian_filter(r.normal(size=(N, N)), (22, .7), mode='wrap'); scr = np.maximum(nd.rotate(np.tile(scr, (2, 2)), 28, reshape=False, order=1, mode='wrap')[N // 2:N // 2 + N, N // 2:N // 2 + N], 0); scr = sm(2.4, 3.4, scr / scr.std()); c = mix(c, C(196, 164, 126), scr * .35); c = mix(C(46, 28, 17) * np.ones_like(c), c, .25 + .75 * e); c = c * (.95 + .10 * n3)[..., None]; save('pa_parquet', c, .5 * e + .02 * g + .06 * (tone - .5) - .05 * worn * n2, 5)
# ---- relief: gilded wood and white stucco come from the same sheet and only differ in their tint
def line(x, y, P, w0, w1):
    q = np.full(x.shape, -1e3); n = len(P) - 1
    for k in range(n): q = np.maximum(q, seg_(x, y, P[k], P[k + 1], w0 + (w1 - w0) * k / n, w0 + (w1 - w0) * (k + 1) / n))
    return q
def curl(cx, cy, r0, a0, turns, sg, n=26): return [(cx + r0 * (1 - .80 * t) * cos(a0 + sg * turns * 2 * pi * t), cy + r0 * (1 - .80 * t) * sin(a0 + sg * turns * 2 * pi * t)) for t in [i / n for i in range(n + 1)]]
def cee(x, y, cx, cy, r, a0, sg, w): P = curl(cx, cy, r, a0, 1.35, sg); q = line(x, y, P, w, w * .55); return np.maximum(q, disc(x, y, *P[-1], w * 1.15))
def frond(x, y, bx, by, a, L, w, n=5):
    """Leaf of the acanthus: a rib with lobes that roll outwards."""
    P = [(bx + L * t * cos(a), by + L * t * sin(a)) for t in np.linspace(0, 1, 6)]; q = line(x, y, P, w * .34, w * .10)
    for i in range(n):
        t = .10 + .78 * i / n; l = w * (1.25 - .75 * t); px, py = bx + L * t * cos(a), by + L * t * sin(a)
        for s in (-1, 1): e = a + s * .85; m = (px + l * .6 * cos(e), py + l * .6 * sin(e)); f = (m[0] + l * .55 * cos(a + s * .35), m[1] + l * .55 * sin(a + s * .35)); q = np.maximum(q, line(x, y, [(px, py), m, f], w * .27, w * .13))
    return np.maximum(q, disc(x, y, *P[-1], w * .17))
def shell(x, y, cx, cy, R, up=-1):
    a = np.arctan2((y - cy) * -up, x - cx); r = np.hypot(x - cx, y - cy); q = np.full(x.shape, -1e3)
    for i in range(9): t = pi * (.06 + .88 * i / 8); L = R * (.80 + .20 * sin(t)); q = np.maximum(q, line(x, y, [(cx + R * .16 * cos(t), cy + up * R * .16 * sin(t)), (cx + L * cos(t), cy + up * L * sin(t))], R * .035, R * .115))
    return np.maximum(q, disc(x, y, cx, cy, R * .20))
def rose(x, y, cx, cy, R):
    q = disc(x, y, cx, cy, R * .30)
    for i in range(5): t = i * 2 * pi / 5 - pi / 2; q = np.maximum(q, disc(x, y, cx + R * .56 * cos(t), cy + R * .56 * sin(t), R * .34) - 1.2)
    return q
def gilt():
    """1024 x 1024: 0-160 acanthus (4), 160-288 scrolls (2), 288-352 eggs (16), 352-384 beads (32), 384-448 laurel (8); below: door leaf 0-384, wall panel 384-704, shell cartouche 704-1024 over a flower basket."""
    D = np.full((N, N), -1e3)
    def up(f, x0, x1, y0, y1, rep=1): s = np.s_[y0:y1, x0:x1]; X, Y = xx[s] - x0, yy[s] - y0; P = (x1 - x0) / rep; D[s] = np.maximum(D[s], f(X % P, Y, P, y1 - y0))
    rails = lambda y, H, w=8: np.maximum(np.minimum(y - 1, w - y), np.minimum(y - (H - w), H - 1 - y))
    def acan(x, y, P, H):
        q = rails(y, H, 12)
        for k in (-1, 0, 1): q = np.maximum(q, frond(x, y, P / 2 + k * P, H - 14, -pi / 2, H - 42, 44)); q = np.maximum(q, frond(x, y, k * P + P, H - 14, -pi / 2, H * .50, 26, 4)); [q := np.maximum(q, cee(x, y, P / 2 + k * P + s * 66, H * .32, 26, pi / 2, s, 6)) for s in (-1, 1)]
        return q
    def scroll(x, y, P, H):
        q = rails(y, H); m = H / 2; q = np.maximum(q, line(x, y, [(P * i / 24, m + 30 * sin(i / 24 * 2 * pi)) for i in range(25)], 6, 6))
        for s, cx in ((1, P * .25), (-1, P * .75)): q = np.maximum(q, cee(x, y, cx, m - s * 6, 36, 0 if s > 0 else pi, s, 6)); q = np.maximum(q, rose(x, y, cx, m - s * 6, 15)); [q := np.maximum(q, frond(x, y, cx + j * 66, m + s * j * 16, (0 if j > 0 else pi) - s * .5, 44, 20, 3)) for j in (-1, 1)]
        return q
    def eggs(x, y, P, H): a = np.abs(x - P / 2); q = np.minimum(1, 1) * (17 - np.hypot(a * 1.0, (y - H * .46) * .72)); q = np.maximum(q, 3.4 - np.abs(np.hypot(a, (y - H * .46) * .74) - 24)); q = np.maximum(q, np.minimum(4 - (P / 2 - a) , H * .75 - y)); return np.maximum(q, rails(y, H, 6))
    def beads(x, y, P, H): return np.maximum(disc(x, y, P / 2, H / 2, 11), -1e3)
    def laurel(x, y, P, H):
        q = np.maximum(rails(y, H, 5), 4 - np.abs(y - H / 2)); [q := np.maximum(q, line(x, y, [(P * u, H / 2 + s * 3), (P * u + 26, H / 2 + s * 14), (P * u + 50, H / 2 + s * 18)], 7.5, 2)) for u in (-.5, 0, .5) for s in (-1, 1)]; [q := np.maximum(q, disc(x, y, P * (u + .28), H / 2 + s * 9, 4.6)) for u in (0, .5) for s in (-1, 1)]; return q
    frame = lambda x, y, x0, x1, y0, y1, w: np.where((x > x0) & (x < x1) & (y > y0) & (y < y1), np.minimum(np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - y0, y1 - y)), w - np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - y0, y1 - y))), -1e3)
    def door(x, y, W, H):
        q = np.full(x.shape, -1e3)
        for y0, y1 in ((22, 252), (272, 332), (352, H - 22)): q = np.maximum(q, frame(x, y, 40, W - 40, y0, y1, 15)); q = np.maximum(q, frame(x, y, 62, W - 62, y0 + 20, y1 - 20, 5) if y1 - y0 > 90 else -1e3)
        for cy, s in ((80, 1), (458, 1)): q = np.maximum(q, shell(x, y, W / 2, cy + 26, 44)); [q := np.maximum(q, cee(x, y, W / 2 + k * 76, cy + 18, 25, pi / 2, -k, 6)) for k in (-1, 1)]; [q := np.maximum(q, frond(x, y, W / 2 + k * 26, cy + 44, pi / 2 - k * .5, 76, 24, 4)) for k in (-1, 1)]
        q = np.maximum(q, rose(x, y, W / 2, 302, 22)); [q := np.maximum(q, frond(x, y, W / 2 + k * 28, 302, 0 if k > 0 else pi, 78, 20, 4)) for k in (-1, 1)]; return q
    def panel(x, y, W, H):
        q = frame(x, y, 22, W - 22, 20, H - 20, 14); q = np.maximum(q, frame(x, y, 42, W - 42, 40, H - 40, 5)); q = np.maximum(q, shell(x, y, W / 2, 70, 48)); q = np.maximum(q, shell(x, y, W / 2, H - 52, 36, 1))
        for k in (-1, 1): q = np.maximum(q, cee(x, y, W / 2 + k * 74, 52, 26, pi / 2, -k, 6.5)); q = np.maximum(q, cee(x, y, W / 2 + k * 60, H - 58, 22, -pi / 2, k, 6)); q = np.maximum(q, frond(x, y, W / 2 + k * 92, 66, pi / 2 - k * .15, 84, 22, 4)); q = np.maximum(q, line(x, y, [(W / 2 + k * (18 + 20 * sin(i / 9 * pi)), 86 + i * 13) for i in range(10)], 4, 4)); [q := np.maximum(q, line(x, y, [(W / 2 + k * (18 + 20 * sin(i / 9 * pi)), 86 + i * 13), (W / 2 + k * (18 + 20 * sin(i / 9 * pi) + 15), 82 + i * 13)], 5.5, 1.5)) for i in range(1, 10)]
        q = np.maximum(q, rose(x, y, W / 2, 214, 20)); return np.maximum(q, frond(x, y, W / 2, 230, pi / 2, 66, 24, 4))
    def carto(x, y, W, H):
        q = shell(x, y, W / 2, 112, 82); q = np.maximum(q, np.minimum(1 - np.hypot((x - W / 2) / 60, (y - 176) / 66), .16) * 60); ov = np.hypot((x - W / 2) / 60, (y - 176) / 66); q = np.maximum(q, 6 - np.abs(ov - 1) * 62)
        for k in (-1, 1): q = np.maximum(q, cee(x, y, W / 2 + k * 100, 96, 38, pi / 2, -k, 9)); q = np.maximum(q, cee(x, y, W / 2 + k * 92, 214, 30, -pi / 2, k, 8)); q = np.maximum(q, frond(x, y, W / 2 + k * 84, 148, pi / 2 - k * .9, 78, 30, 4)); q = np.maximum(q, frond(x, y, W / 2 + k * 40, 246, pi / 2 - k * 1.0, 74, 24, 4))
        return q
    def basket(x, y, W, H):
        q = np.full(x.shape, -1e3); body = np.minimum(np.minimum(y - 168, 250 - y), 70 - (y - 168) * .28 - np.abs(x - W / 2)); q = np.maximum(q, np.minimum(body, 7) - 3 * ((np.floor(x / 14) + np.floor(y / 11)) % 2)); q = np.maximum(q, np.minimum(np.minimum(y - 158, 172 - y), 84 - np.abs(x - W / 2))); q = np.maximum(q, np.minimum(np.minimum(y - 248, 260 - y), 60 - np.abs(x - W / 2)))
        for i, (dx, dy, R) in enumerate(((0, 116, 34), (-52, 132, 28), (52, 132, 28), (-26, 82, 26), (28, 84, 27), (0, 52, 22), (-84, 146, 20), (84, 146, 20))): q = np.maximum(q, rose(x, y, W / 2 + dx, dy, R))
        for k in (-1, 1): q = np.maximum(q, frond(x, y, W / 2 + k * 60, 108, -pi / 2 + k * .7, 66, 24, 4)); q = np.maximum(q, frond(x, y, W / 2 + k * 92, 160, k * .4 + (0 if k > 0 else pi), 58, 22, 4))
        return q
    up(acan, 0, N, 0, 160, 4); up(scroll, 0, N, 160, 288, 2); up(eggs, 0, N, 288, 352, 16); up(beads, 0, N, 352, 384, 32); up(laurel, 0, N, 384, 448, 8); up(door, 0, 384, 448, N); up(panel, 384, 704, 448, N); up(carto, 704, N, 448, 736); up(basket, 704, N, 736, N)
    body = np.where(D > 0, np.sqrt(np.clip(1 - (1 - np.clip(D / 9, 0, 1)) ** 2, 0, 1)), 0); n1, n2, n3 = fn(2., 91), fn(1.5, 92, 8), fn(.8, 93, 80); near = sm(-9, 0, D) * (D <= 0); ao = np.clip(nd.gaussian_filter(body, 5) - body, 0, 1); k = np.clip(.80 + .26 * body - .30 * near + .10 * (n1 - .5) + .05 * (n3 - .5), .1, 1.1) * (1 - .55 * ao); k *= 1 - .22 * sm(.62, .85, n2)
    crack = 1 - np.abs(fn(2., 94, 3) * 2 - 1); k *= 1 - .25 * sm(.985, .998, crack) * (body < .1); gild = np.clip(sm(-1.5, 1.5, D), 0, 1); c = np.dstack([k, k * .985, k * .955]); save('pa_gilt', c, body + .015 * n3, 6.5, 1 - .0 * gild)
def clouds(seed, lo=2, p=1.9): return fn(p, seed, lo)
def sky():
    """Painted sky over the ballroom, 2 : 1 pressed into a square: a golden oval frame, a painted balustrade, clouds, swallows. Plaster has fallen in one corner."""
    u, v = (xx + .5) / N * 2 - 1, (yy + .5) / N * 2 - 1; o = (np.abs(u) ** 2.6 + np.abs(v) ** 2.6) ** (1 / 2.6); r = np.random.default_rng(101); base = mix(C(96, 146, 190), C(206, 220, 220), sm(.0, 1., o)); big = clouds(102, 2, 2.0); mid = clouds(103, 6, 1.7); fine = clouds(104, 30, 1.2); cl = sm(.44, .74, big * .60 + mid * .30 + fine * .10 + .16 * o); lit = np.clip(.5 + 2.4 * (big * .6 + mid * .4 - np.roll(np.roll(big * .6 + mid * .4, 26, 0), 14, 1)) + .3 * (fine - .5), 0, 1); warm = mix(C(178, 160, 164), C(255, 240, 212), lit); c = mix(base, warm, cl * .95); c = mix(c, C(255, 222, 160), sm(.75, .1, np.hypot(u + .25, v + .1)) * .35)
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for i in range(13):
        x, y, s = r.uniform(230, 790), r.uniform(240, 780), r.uniform(9, 17); t = r.uniform(-.35, .35); W = [(k, -.62 * (1 - (abs(k) - 1) ** 2) * .9 + (.55 * max(0, abs(k) - 1.0) ** 1.5)) for k in np.linspace(-2, 2, 17)]; Q = [(x + (a * cos(t) - b * sin(t)) * s / 2, y + (a * sin(t) + b * cos(t)) * s) for a, b in W]; d.line(Q, fill=(70, 66, 76), width=2, joint='curve'); d.ellipse([x - 1.6, y - 2.4, x + 1.6, y + 4], fill=(62, 58, 68))
    c = np.asarray(im).astype(float) / 255; ang = np.arctan2(v, u); bal = (o > .80) & (o < .90); n2 = fn(1.6, 105, 5); rep = (ang / (2 * pi) * 88) % 1; post = sm(.36, .24, np.abs(rep - .5) + .10 * np.cos((o - .85) / .05 * 3.4)); stone = mix(C(150, 138, 124), C(238, 226, 204), np.clip(.55 + .5 * np.cos((rep - .35) * 6.28) * .6 + .2 * n2, 0, 1)); c = np.where(bal[..., None], mix(c * .92, stone, post), c); rail = ((o > .775) & (o < .805)) | ((o > .895) & (o < .925)); c = np.where(rail[..., None], C(232, 220, 198) * (.86 + .2 * n2 - .25 * ((o > .797) & (o < .805)) - .25 * ((o > .917) & (o < .925)))[..., None], c)
    gold = mix(C(120, 74, 24), C(248, 206, 116), np.clip(.5 + .5 * np.sin((o - .925) / .065 * 9.4) + .25 * np.cos(ang * 96) * (o > .945) * (o < .975), 0, 1)); c = np.where((o > .925)[..., None] & (o < .99)[..., None], gold, c); out_ = mix(C(232, 224, 206), C(212, 200, 178), n2); c = np.where((o >= .99)[..., None], out_, c); n3 = fn(1.8, 106, 3); fall = sm(.02, -.02, np.hypot(u - .72, v - .60) - .30 - .30 * (n3 - .5)); lath = mix(C(150, 128, 100), C(98, 76, 54), sm(.35, .5, np.abs((yy / 15) % 1 - .5))); c = mix(c, lath, fall); fade = sm(.60, .85, fn(1.7, 107, 3)); c = mix(c, c * .80 + .10, fade * .7); crack = 1 - np.abs(fn(2.1, 108, 2) * 2 - 1); c = c * (1 - .35 * sm(.988, .999, crack))[..., None]; save('pa_sky', c, .3 - .35 * fall + .05 * n2 + .12 * bal * post + .15 * ((o > .925) & (o < .99)) * np.sin((o - .925) / .065 * pi), 6)
def sheet():
    """Left half: six landscapes in their varnish. Right half, above: blue and white stove tiles; below: two shelves of old books."""
    c = np.zeros((N, N, 3)); h = np.full((N, N), .3); r = np.random.default_rng(111)
    def land(w, hh, seed):
        q = np.random.default_rng(seed); S = 3; W, H = w * S // 2, hh * S // 2; y, x = np.mgrid[0:H, 0:W] / H; hor = q.uniform(.46, .62); f = lambda p, s, lo=2: np.asarray(Image.fromarray((fn(p, s, lo) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(float) / 255; a, b, e = f(2., seed + 1), f(1.6, seed + 2, 5), f(1.0, seed + 3, 30); hue = q.random(); top, low = (C(74, 104, 130), C(238, 206, 150)) if hue < .55 else (C(96, 100, 112), C(222, 180, 122)); p = mix(top, low, sm(0, hor, y)); cl = sm(.45, .72, a * .6 + b * .4) * sm(hor, hor * .2, y); p = mix(p, mix(C(150, 134, 128), C(250, 232, 200), b), cl * .85)
        for k in range(4): t = hor - .05 + .07 * k; line_ = t + .07 * (f(2., seed + 10 + k)[H // 2] - .5) * (1.6 - .3 * k); m = y > line_[None]; col = mix(C(128, 136, 138), C(58, 60, 30), k / 3); p = np.where(m[..., None], (col * (.75 + .5 * b)[..., None]), p)
        if seed % 3 == 0: m = (y > hor + .16) & (y < hor + .30 + .05 * a); p = np.where(m[..., None], mix(C(92, 104, 108), C(214, 196, 158), sm(.4, .8, e * .4 + (1 - np.abs(x * H / W - .5)) * .6)), p)
        im = Image.fromarray((np.clip(p, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for k in range(int(q.integers(3, 7))):
            tx, ty, s = q.uniform(.02, .98) * W, (hor + q.uniform(.10, .42)) * H, q.uniform(.16, .52) * H; col = tuple(int(v) for v in np.array([54, 44, 22]) * q.uniform(.7, 1.3)); d.line([(tx, ty), (tx + s * .05, ty - s * .55)], fill=(40, 28, 16), width=max(2, int(s * .05)))
            for j in range(190): u1, v1 = q.normal(0, .23) * s, q.normal(0, .19) * s; g = q.random(); cc = np.array([62, 58, 24]) * (1 - g) + np.array([178, 128, 48]) * g; z = s * .035 * q.uniform(.6, 1.5); X, Y = tx + s * .05 + u1, ty - s * .66 + v1; d.ellipse([X - z * 1.4, Y - z, X + z * 1.4, Y + z], fill=tuple(int(v) for v in cc * (.65 + .5 * (v1 < 0))))
        if seed % 3 == 1: X, Y, s = q.uniform(.3, .7) * W, (hor + .10) * H, .15 * H; d.rectangle([X - s, Y - s * .8, X + s, Y], fill=(196, 178, 148)); d.polygon([(X - s * 1.2, Y - s * .8), (X, Y - s * 1.7), (X + s * 1.2, Y - s * .8)], fill=(120, 66, 44)); d.rectangle([X - s * .1, Y - s * .5, X + s * .2, Y], fill=(60, 44, 34))
        if seed % 3 == 2:
            for k in range(5): X, Y = q.uniform(.1, .9) * W, (hor + q.uniform(.2, .34)) * H; s = .035 * H; d.ellipse([X - s * 1.6, Y - s, X + s * 1.2, Y + s * .5], fill=(116, 70, 42) if k % 2 else (214, 200, 176)); d.rectangle([X - s * 1.2, Y, X - s, Y + s * 1.1], fill=(70, 46, 30)); d.rectangle([X + s * .7, Y, X + s * .9, Y + s * 1.1], fill=(70, 46, 30)); d.ellipse([X + s, Y - s * 1.1, X + s * 1.8, Y - s * .4], fill=(100, 62, 38))
        im = im.filter(ImageFilter.ModeFilter(5)).resize((w, hh), Image.LANCZOS); p = np.asarray(im).astype(float) / 255; vy, vx = np.mgrid[0:hh, 0:w]; vig = np.minimum(np.minimum(vx, w - vx) / (w * .22), np.minimum(vy, hh - vy) / (hh * .22)).clip(0, 1); p = p * C(238, 214, 168) * (.62 + .38 * vig)[..., None]; return p
    k = 0
    for i, (y0, hh) in enumerate(((0, 341), (341, 341), (682, 342))):
        for j in range(2): c[y0:y0 + hh, j * 256:j * 256 + 256] = land(256, hh, 121 + k * 7); k += 1
    # stove tiles, eight by eight
    T = 64; n1, n2 = fn(1.7, 112, 4), fn(.9, 113, 40)
    for a in range(8):
        for b in range(8):
            im = Image.new('RGB', (T * 4, T * 4), tuple(int(v) for v in np.array([226, 230, 228]) - r.integers(0, 14))); d = ImageDraw.Draw(im); B = tuple(int(v) for v in np.array([44, 74, 138]) + r.integers(-14, 20, 3)); L = (112, 140, 188); q = T * 4
            for sx in (0, 1):
                for sy in (0, 1): X, Y = sx * q, sy * q; [d.arc([X - z, Y - z, X + z, Y + z], 0, 360, fill=B, width=5) for z in (26, 44)]; d.line([(X, Y), (X + (1 - 2 * sx) * 54, Y + (1 - 2 * sy) * 54)], fill=B, width=5)
            m = q / 2; kind = int(r.integers(0, 6)); d.line([(m - 70, m + 52), (m + 70, m + 52)], fill=L, width=6)
            if kind == 0: d.polygon([(m - 46, m + 26), (m + 50, m + 26), (m + 32, m + 50), (m - 34, m + 50)], fill=B); d.line([(m, m + 26), (m, m - 62)], fill=B, width=6); d.polygon([(m + 5, m - 56), (m + 46, m + 14), (m + 5, m + 14)], fill=L); d.polygon([(m - 6, m - 48), (m - 38, m + 14), (m - 6, m + 14)], fill=L)
            elif kind == 1: d.polygon([(m - 16, m - 16), (m + 16, m - 16), (m + 26, m + 52), (m - 26, m + 52)], fill=B); [d.line([(m - 54 * cos(t), m - 20 - 54 * sin(t)), (m + 54 * cos(t), m - 20 + 54 * sin(t))], fill=L, width=9) for t in (.6, .6 + pi / 2)]
            elif kind == 2: d.line([(m, m + 52), (m, m - 10)], fill=B, width=6); [d.ellipse([m + 30 * cos(t) - 15, m - 28 + 30 * sin(t) - 15, m + 30 * cos(t) + 15, m - 28 + 30 * sin(t) + 15], fill=B if i % 2 else L) for i, t in enumerate(np.arange(0, 6.28, 1.047))]; d.ellipse([m - 11, m - 39, m + 11, m - 17], fill=(226, 230, 228)); [d.ellipse([m + s * 8 - (30 if s < 0 else 0), m + 14, m + s * 8 + (30 if s > 0 else 0), m + 30], fill=B) for s in (-1, 1)]
            elif kind == 3: d.ellipse([m - 40, m - 10, m + 28, m + 28], fill=B); d.ellipse([m + 14, m - 34, m + 46, m - 4], fill=B); d.polygon([(m + 44, m - 22), (m + 62, m - 16), (m + 44, m - 12)], fill=L); d.polygon([(m - 36, m + 4), (m - 72, m - 14), (m - 62, m + 16)], fill=L); [d.line([(m + z, m + 26), (m + z, m + 52)], fill=B, width=4) for z in (-10, 6)]
            elif kind == 4: d.rectangle([m - 5, m, m + 5, m + 52], fill=B); [d.ellipse([m + dx - 26, m + dy - 22, m + dx + 26, m + dy + 22], fill=B if z else L) for z, (dx, dy) in enumerate(((0, -34), (-24, -12), (24, -12)))]
            else: d.rectangle([m - 40, m - 4, m + 30, m + 52], fill=L); d.polygon([(m - 48, m - 4), (m - 5, m - 46), (m + 38, m - 4)], fill=B); d.rectangle([m - 12, m + 18, m + 6, m + 52], fill=B)
            p = np.asarray(im.filter(ImageFilter.GaussianBlur(2)).resize((T, T), Image.LANCZOS)).astype(float) / 255; Y0, X0 = a * T, 512 + b * T; vy, vx = np.mgrid[0:T, 0:T]; e = np.minimum(np.minimum(vx + .5, T - .5 - vx), np.minimum(vy + .5, T - .5 - vy)); ee = sm(.3, 2.6, e); c[Y0:Y0 + T, X0:X0 + T] = mix(C(104, 96, 86) * np.ones_like(p), p, ee); h[Y0:Y0 + T, X0:X0 + T] = .25 + .25 * sm(0, 5, e)
    s = np.s_[0:512, 512:1024]; c[s] *= (1 - .18 * sm(.6, .85, n1[s]))[..., None]
    # books
    for row in range(2):
        y0 = 512 + row * 256; c[y0:y0 + 256, 512:] = C(26, 17, 12); h[y0:y0 + 256, 512:] = 0; x = 512.
        while x < 1016:
            w = r.uniform(11, 27); w = min(w, 1021 - x); H = r.uniform(168, 226); col = [C(98, 52, 32), C(70, 40, 26), C(122, 84, 48), C(56, 66, 48), C(110, 34, 30), C(150, 122, 84), C(44, 48, 66), C(186, 166, 130)][int(r.integers(0, 8))] * r.uniform(.8, 1.15)
            if r.random() < .06: x += r.uniform(10, 26); continue
            X0, X1, Y0, Y1 = int(x), int(x + w - 1), int(y0 + 236 - H), y0 + 236; vx = (np.arange(X0, X1) - X0 + .5) / max(1, X1 - X0) * 2 - 1; rnd = np.sqrt(np.clip(1 - vx ** 2 * .85, 0, 1)); p = col * (.45 + .65 * rnd)[None, :, None] * np.ones((Y1 - Y0, 1, 1)); vy = np.arange(Y0, Y1) - Y0; gold_ = C(214, 170, 84)
            for t in (.08, .24, .42, .60, .78, .93): z = int(t * H); p[z:z + 3] = p[z:z + 3] * .3 + gold_ * rnd[None, :, None] * .7
            if w > 15: z0, z1 = int(.27 * H), int(.40 * H); p[z0:z1, 2:-2] = C(118, 26, 22) * rnd[2:-2][None, :, None]; [p.__setitem__((slice(z, z + 2), slice(4, max(5, X1 - X0 - 4))), gold_ * .85) for z in range(z0 + 5, z1 - 4, 6)]
            c[Y0:Y1, X0:X1] = p[:, :X1 - X0]; h[Y0:Y1, X0:X1] = .3 + .4 * rnd[None]; x += w
        c[y0 + 236:y0 + 256, 512:] = C(92, 60, 38) * (.8 + .3 * n2[y0 + 236:y0 + 256, 512:])[..., None]; h[y0 + 236:y0 + 256, 512:] = .8
    c = c * (.95 + .08 * n2)[..., None]; save('pa_sheet', c, h, 3.2)
def hedge():
    """A clipped hedge from close by: thousands of small leaves, cut tips, dark holes. Tinted dark for yew, golden for hornbeam."""
    r = np.random.default_rng(131); S = 2; M = N * S; im = Image.new('RGB', (M, M), (14, 18, 8)); hm = Image.new('L', (M, M), 0); d, e = ImageDraw.Draw(im), ImageDraw.Draw(hm); n = 15000
    for i in range(n):
        z = i / n; x, y, a, L = r.uniform(0, M), r.uniform(0, M), r.uniform(0, 6.283), r.uniform(26, 54) * (1.12 - .2 * z); W = L * r.uniform(.36, .52); t = np.linspace(-1, 1, 7); up_ = [(L / 2 * k, W / 2 * (1 - abs(k) ** 2.2)) for k in t]; P = up_ + [(k, -w) for k, w in up_[::-1][1:-1]]; g = .30 + .70 * z; k = r.random(); col = (np.array([58, 86, 30]) * (1 - k) + np.array([124, 146, 60]) * k) * g * r.uniform(.8, 1.15); col = col if r.random() > .05 else np.array([176, 132, 52]) * g; fold = np.array(col) * 1.22
        for ox in (-M, 0, M):
            for oy in (-M, 0, M):
                if not (-60 < x + ox < M + 60 and -60 < y + oy < M + 60): continue
                Q = [(x + ox + px * cos(a) - py * sin(a), y + oy + px * sin(a) + py * cos(a)) for px, py in P]; d.polygon(Q, fill=tuple(int(min(255, v)) for v in col)); d.polygon(Q[:7], fill=tuple(int(min(255, v)) for v in fold)); d.line([Q[0], Q[6]], fill=tuple(int(v * .72) for v in col), width=2); e.polygon(Q, fill=int(50 + 200 * z)); e.line([Q[0], Q[6]], fill=int(max(0, 20 + 200 * z)), width=3)
    c = np.asarray(im.resize((N, N), Image.LANCZOS)).astype(float) / 255; h = np.asarray(hm.resize((N, N), Image.LANCZOS)).astype(float) / 255; ao = np.clip(nd.gaussian_filter(h, 9, mode='wrap') - h, 0, 1); c = c * (1 - 1.1 * ao).clip(.25, 1)[..., None] * (.88 + .24 * fn(2., 132))[..., None]; save('pa_hedge', c, h, 5)
ALL = dict(parquet=parquet, gilt=gilt, sky=sky, sheet=sheet, hedge=hedge)
if __name__ == '__main__': [ALL[k]() for k in (sys.argv[1:] or ALL)]
