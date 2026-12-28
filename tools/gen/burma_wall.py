"""Walls and woods of the golden hill: beaten gold, thin old red brick, black teak boards, a sheet with carving in relief, red lacquer with golden stencils, worn tiles of the pagoda court. python tools/gen/burma_wall.py [gold brick teak carve lacquer tile]"""
import os, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
N = 1024; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'assets', 'textures')
yy, xx = np.mgrid[0:N, 0:N].astype(float)
def fn(p, seed, lo=1):
    """Tileable cloud noise, 0 to 1."""
    r = np.random.default_rng(seed); f = np.fft.fftfreq(N) * N; q = np.hypot(f[:, None], f[None]); a = np.where(q >= lo, 1 / np.maximum(q, 1) ** p, 0); n = np.fft.ifft2(np.fft.fft2(r.normal(size=(N, N))) * a).real; lo_, hi = np.percentile(n, [1, 99]); return np.clip((n - lo_) / (hi - lo_), 0, 1)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); mix = lambda a, b, k: a + (np.asarray(b) - a) * (k[..., None] if np.ndim(k) == 2 else k); C = lambda *c: np.array(c, float) / 255
def save(name, c, h, s=6., a=None, flat=.9):
    hs = h * s; gx = (np.roll(hs, -1, 1) - np.roll(hs, 1, 1)) / 2; gy = (np.roll(hs, -1, 0) - np.roll(hs, 1, 0)) / 2; n = np.dstack([-gx, gy, np.ones_like(hs) * flat]); n /= np.linalg.norm(n, axis=-1, keepdims=True); c = np.clip(c, 0, 1); im = Image.fromarray((c * 255 + .5).astype(np.uint8))
    if a is not None: im.putalpha(Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)))
    im.save(os.path.join(OUT, name + '.webp'), quality=86, method=6); Image.fromarray(((n * .5 + .5) * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, name + '_n.webp'), quality=88, method=6); print(name, c.mean((0, 1)).round(3), flush=True)
def cells(rows, cols, off=.5, jit=0., seed=1, gap=3., wob=0., soft=5.):
    """Running bond, tileable: number of the piece, distance to its edge in pixels, place in it."""
    r = np.random.default_rng(seed); w = (fn(2., seed + 5, 4) - .5) * wob; w2 = (fn(2., seed + 6, 4) - .5) * wob; H = N / rows; W = N / cols; y = (yy + w) % N; j = np.floor(y / H).astype(int) % rows; x = (xx + w2 + (j % 2) * off * W + r.uniform(-jit, jit, rows)[j] * W) % N; i = np.floor(x / W).astype(int) % cols; u, v = x - i * W, y - j * H; return j * cols + i, np.minimum(np.minimum(u, W - u), np.minimum(v, H - v)), u / W, v / H
def gold():
    r = np.random.default_rng(3); id_, d, u, v = cells(10, 6, .5, .1, 11, wob=5); n1, n2, n3 = fn(2.2, 12), fn(1.6, 13, 5), fn(.9, 14, 50); tone = r.random(80)[id_]; h = .5 + .10 * n1 + .05 * n2 + .012 * n3 - .10 * (1 - sm(0, 4, d)) + .035 * sm(0, 26, d)
    c = mix(C(214, 142, 42), C(255, 206, 98), np.clip(.15 + .35 * n1 + .30 * tone + .30 * n2, 0, 1)); c = mix(c, C(150, 86, 26), (1 - sm(0, 3.4, d)) * .75); worn = sm(.70, .92, fn(1.7, 15, 3) * .7 + n3 * .3); c = mix(c, C(176, 92, 40), worn * .55); run = nd.gaussian_filter(r.normal(size=(N, N)), (90, 2.4), mode='wrap'); run = sm(1.2, 2.6, run / run.std()); c = mix(c, C(128, 84, 36), run * .35); save('bu_gold', c, h, 9)
def brick():
    r = np.random.default_rng(5); rows, cols = 32, 7; id_, d, u, v = cells(rows, cols, .5, .22, 21, wob=7); n1, n2, n3 = fn(2.2, 22), fn(1.6, 23, 6), fn(.8, 24, 60); m = rows * cols + 9; tone, sink = r.random(m)[id_], r.random(m)[id_]; er = sm(.45, .9, fn(1.8, 25, 3)); e = sm(.6, 5.5 + 5 * er, d + (n2 - .5) * 5); h = e * (.55 + .16 * (sink > .86) * -1 + .10 * sink) + .10 * n3 * e + .10 * n2 - .12 * er * n2
    c = mix(C(132, 58, 36), C(196, 104, 68), np.clip(tone * .7 + n2 * .35 - .05, 0, 1)); c = mix(c, C(150, 86, 62), sm(.5, .9, n1) * .5); c = c * (.80 + .34 * n3)[..., None]; c = mix(C(74, 48, 36) * np.ones_like(c), c, sm(.10, .75, e)); lime = sm(.70, .84, fn(1.7, 26, 2) + .12 * (n3 - .5)); c = mix(c, C(206, 190, 164) * (.82 + .25 * n2)[..., None], lime * .62 * sm(.2, .8, e)); moss = sm(.64, .82, fn(1.8, 27, 3) * .8 + .2 * (1 - e)); c = mix(c, C(86, 92, 44) * (.6 + .7 * n3)[..., None], moss * .55); black = sm(.66, .9, fn(1.9, 28, 2)); c = c * (1 - .38 * black)[..., None]; save('bu_brick', c, h, 11)
def teak():
    r = np.random.default_rng(7); rows = 8; H = N / rows; j = np.floor(yy / H).astype(int); v = yy - j * H; d = np.minimum(v, H - v); x = (xx + r.uniform(0, N, rows)[j]) % N; joint = np.minimum(x, N - x); g = nd.gaussian_filter(r.normal(size=(N, N)), (1.1, 34), mode='wrap'); g /= g.std(); g2 = nd.gaussian_filter(r.normal(size=(N, N)), (4., 120), mode='wrap'); g2 /= g2.std(); n1, n2 = fn(2., 32), fn(1.2, 33, 20); tone = r.random(rows)[j]; e = sm(0, 5, d) * sm(0, 3.5, joint)
    crack = sm(2.1, 3.0, g + .4 * g2); h = .5 * e + .035 * g + .05 * g2 - .22 * crack + .05 * tone; c = mix(C(48, 33, 24), C(108, 78, 56), np.clip(.40 + .17 * g + .14 * g2 + .30 * (tone - .5), 0, 1)); c = mix(c, C(128, 116, 100), sm(.55, .95, n1 * .6 + n2 * .2 + .06 * g + .1) * .55); c = c * (1 - .75 * crack)[..., None]; c = mix(C(16, 11, 8) * np.ones_like(c), c, e)
    for k in range(rows):
        for q in (.0,): px = (N - r.uniform(0, 1)) % N
    save('bu_teak', c, h, 8)
# ---- carving
def disc(x, y, cx, cy, r): return r - np.hypot(x - cx, y - cy)
def seg_(x, y, a, b, r0, r1):
    ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay; t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1); return r0 + (r1 - r0) * t - np.hypot(x - ax - t * dx, y - ay - t * dy)
def carve():
    """1024 x 1024: 0-192 a row of flames (repeats 4 times), 192-384 a scroll with leaves, 384-448 a bead and petal moulding, 448-1024 left a door leaf, right a panel with a wheel flower and vines."""
    D = np.full((N, N), -1e3)  # height as distance into the shape
    def up(f, x0, x1, y0, y1, rep=1):
        s = np.s_[y0:y1, x0:x1]; X, Y = xx[s] - x0, yy[s] - y0; P = (x1 - x0) / rep; D[s] = np.maximum(D[s], f(X % P, Y, P, y1 - y0))
    def flame(x, y, P, H):
        x = np.abs(x - P / 2); q = np.full(x.shape, -1e3); base = H - 34
        for i, (h0, off, w) in enumerate(((150, 0, 26), (112, 46, 20), (78, 84, 16), (52, 112, 12))):
            pts = [(off + 26 * math_sin(t * 2.6) * (1 if i else .0) - (18 * t * t if i else 0), base - h0 * t) for t in np.linspace(0, 1, 9)]
            for k in range(8): q = np.maximum(q, seg_(x, y, pts[k], pts[k + 1], w * (1 - k / 8) ** .8 + 1.5, w * (1 - (k + 1) / 8) ** .8 + 1.5))
        for t in range(3): q = np.maximum(q, 10 - np.abs(np.hypot(x - 46 * t * 1.02, y - base + 6) - 14))
        return np.maximum(q, np.minimum(y - (H - 28), H - 4 - y) * .8)
    def scroll(x, y, P, H):
        q = np.minimum(np.minimum(y - 2, 14 - y), 9); q = np.maximum(q, np.minimum(np.minimum(y - (H - 14), H - 2 - y), 9)); m = H / 2; q = np.maximum(q, 6.5 - np.abs(y - m - 40 * np.sin(x / P * 2 * np.pi)))
        for sg, cx in ((1, P * .25), (-1, P * .75)):
            cy = m + sg * -8; a = np.arctan2(y - cy, x - cx); R = np.hypot(x - cx, y - cy)
            for k in range(3): rr = 10 + 13 * (a * sg / (2 * np.pi) % 1 + k); q = np.maximum(q, np.where(rr < 48, 5.6 - np.abs(R - rr), -1e3))
            for k in range(9): t = k / 9 * 6.283; q = np.maximum(q, seg_(x, y, (cx + 50 * np.cos(t), cy + 40 * np.sin(t)), (cx + 72 * np.cos(t + .5), cy + 60 * np.sin(t + .5)), 8, 1.5))
            q = np.maximum(q, disc(x, y, cx, cy, 11))
        return q
    def beads(x, y, P, H): q = disc(x, y, P / 2, H * .28, 11); a = np.abs(x - P / 2); return np.maximum(np.maximum(q, np.minimum(P / 2 - 3 - a, (H * .52 + 26) - y - (a / P * 2) ** 2 * 26) * (y > H * .52)), np.minimum(y, 5 - y))
    def frame(x, y, W, H, w): return np.minimum(np.maximum(np.maximum(w - x, x - (W - w)), np.maximum(w - y, y - (H - w))), 12)
    def flower(x, y, cx, cy, R, n=12):
        a, r_ = np.arctan2(y - cy, x - cx), np.hypot(x - cx, y - cy); q = disc(x, y, cx, cy, R * .22); f = np.abs(((a / 6.2832 * n) % 1) - .5) * 2; q = np.maximum(q, np.minimum((1 - f) * r_ * 3.0 / n, np.minimum(r_ - R * .28, R * (1 - .22 * f ** 2) - r_))); f2 = np.abs(((a / 6.2832 * n + .5) % 1) - .5) * 2; q = np.maximum(q, np.minimum((1 - f2) * r_ * 2.4 / n, np.minimum(r_ - R * .85, R * 1.28 - r_) * .6)); return np.maximum(q, 5 - np.abs(r_ - R * 1.36))
    def vine(x, y, pts, w=5.5, leaf=17):
        q = np.full(x.shape, -1e3)
        for k in range(len(pts) - 1):
            a, b = pts[k], pts[k + 1]; q = np.maximum(q, seg_(x, y, a, b, w, w)); L = np.hypot(b[0] - a[0], b[1] - a[1]); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; sg = 1 if k % 2 else -1; e = (a[0] + ux * leaf * 1.2 - uy * sg * leaf * 1.6, a[1] + uy * leaf * 1.2 + ux * sg * leaf * 1.6); q = np.maximum(q, seg_(x, y, a, e, leaf * .55, 1.5))
        return q
    def door(x, y, W, H):
        q = frame(x, y, W, H, 26); q = np.maximum(q, np.minimum(np.minimum(y - H * .60, H * .66 - y), 12)); q = np.maximum(q, frame(x - 0, y, W, H, 40) * .5 - 1); q = np.maximum(q, flower(x, y, W / 2, H * .30, 82, 14))
        for sx in (-1, 1): q = np.maximum(q, vine(x, y, [(W / 2 + sx * (150 + 22 * math_sin(i * .9)), 60 + i * 27) for i in range(11)]))
        for sx in (-1, 1): q = np.maximum(q, vine(x, y, [(W / 2 + sx * (20 + 165 * i / 7), H * .70 + 56 + 48 * math_sin(i * .9 + .4)) for i in range(8)], 5.5, 15))
        q = np.maximum(q, flower(x, y, W / 2, H * .83, 40, 10)); return q
    def panel(x, y, W, H):
        q = frame(x, y, W, H, 24); q = np.maximum(q, flower(x, y, W / 2, H / 2, 128, 16))
        for sx in (-1, 1):
            for sy in (-1, 1): q = np.maximum(q, vine(x, y, [(W / 2 + sx * (225 - 14 * i - 6 * math_sin(i * 1.3)), H / 2 + sy * (30 + 27 * i)) for i in range(8)], 5.5, 19)); q = np.maximum(q, flower(x, y, W / 2 + sx * 186, H / 2 + sy * 212, 24, 8))
        return q
    up(flame, 0, N, 0, 192, 4); up(scroll, 0, N, 192, 384, 4); up(beads, 0, N, 384, 448, 24); up(door, 0, 512, 448, N); up(panel, 512, N, 448, N)
    r = np.random.default_rng(9); e = np.clip(D / 9, -1, 1); body = np.where(D > 0, np.sqrt(np.clip(1 - (1 - np.clip(D / 10, 0, 1)) ** 2, 0, 1)), 0); g = nd.gaussian_filter(r.normal(size=(N, N)), (26, 1.), mode='wrap'); g /= g.std(); n2 = fn(1.4, 43, 8); h = body + .02 * g + .06 * n2; near = sm(-9, 0, D) * (D <= 0); ao = np.clip(nd.gaussian_filter(body, 6) - body, 0, 1)
    k = np.clip(.42 + .60 * body - .30 * near + .10 * (n2 - .5) + .045 * g, .08, 1.15) * (1 - .55 * ao); c = np.dstack([k * .86, k * .84, k * .80]); save('bu_carve', c, h, 7)
def lacquer():
    """Red lacquer with golden stencils in rows; the red can be tinted, the gold not."""
    r = np.random.default_rng(13); n1, n2, n3 = fn(2., 51), fn(1.4, 52, 10), fn(.8, 53, 80); P = N / 4; x, y = xx % P, yy % P; a, R = np.arctan2(y - P / 2, x - P / 2), np.hypot(x - P / 2, y - P / 2); f = np.abs(((a / 6.2832 * 8) % 1) - .5) * 2; q = disc(x, y, P / 2, P / 2, 13); q = np.maximum(q, np.minimum((1 - f) * R * .42, np.minimum(R - 20, 66 - 12 * f ** 2 - R))); q = np.maximum(q, 2.6 - np.abs(R - 78)); R2 = np.hypot((x + P / 2) % P - P / 2, (y + P / 2) % P - P / 2); a2 = np.arctan2((y + P / 2) % P - P / 2, (x + P / 2) % P - P / 2); f2 = np.abs(((a2 / 6.2832 * 4) % 1) - .5) * 2; q = np.maximum(q, np.minimum((1 - f2) * R2 * .6, 44 * (1 - .35 * f2) - R2)); q = np.maximum(q, disc(x, y, P / 2, 0, 7)); q = np.maximum(q, disc(x, y, 0, P / 2, 7)); q = np.maximum(q, disc(x, y, P / 2, P, 7)); q = np.maximum(q, disc(x, y, P, P / 2, 7))
    g = sm(-.8, .8, q) * (1 - .85 * sm(.60, .84, n2 * .5 + n1 * .5)); red = mix(C(120, 22, 14), C(178, 40, 24), np.clip(.2 + .5 * n1 + .25 * n2, 0, 1)); wood = sm(.80, .92, n2 * .6 + n3 * .25 + .2 * n1); red = mix(red, C(70, 42, 28), wood * .8); c = mix(red, mix(C(206, 146, 52), C(246, 200, 100), n2), g); save('bu_lacquer', c, .5 + .05 * g - .06 * wood + .02 * n3, 6, 1 - g)
def tile():
    """Court of the pagoda: square tiles, cream and brick red, polished by bare feet, some cracked."""
    r = np.random.default_rng(15); K = 6; id_, d, u, v = cells(K, K, 0, 0, 61, wob=2.5); i, j = (xx // (N / K)).astype(int), (yy // (N / K)).astype(int); n1, n2, n3 = fn(2., 62), fn(1.5, 63, 6), fn(.8, 64, 70); tone = r.random(K * K)[id_]; chk = ((i + j) % 2)
    a = mix(C(206, 196, 176), C(232, 226, 210), np.clip(.3 * tone + .7 * n1, 0, 1)); b = mix(C(170, 96, 70), C(204, 134, 102), np.clip(.5 * tone + .5 * n1, 0, 1)); c = np.where(chk[..., None], a, b); e = sm(.4, 3.2, d); q = np.random.default_rng(66); crack = np.zeros((N, N))
    for t in range(K * K):
        if q.random() < .24: m = id_ == t; w = np.abs((u - .5) * q.uniform(-1, 1) + (v - .5) * q.uniform(-1, 1) + q.uniform(-.15, .15) + .10 * (n2 - .5)); crack = np.where(m, sm(.012, .0, w), crack)
    dirt = sm(.45, .85, n1 * .5 + n2 * .5); c = c * (1 - .30 * dirt * (.6 + .4 * n3))[..., None]; c = mix(C(92, 70, 52) * np.ones_like(c), c, e * (1 - .8 * crack)); c = c * (.95 + .08 * n3)[..., None]; save('bu_tile', c, .5 * e - .25 * crack + .03 * tone + .02 * n2, 5)
import math; math_sin = math.sin
ALL = dict(gold=gold, brick=brick, teak=teak, carve=carve, lacquer=lacquer, tile=tile)
if __name__ == '__main__': [ALL[k]() for k in (sys.argv[1:] or ALL)]
