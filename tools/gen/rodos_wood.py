"""Painted wood of the Greek town, one picture with shutters, doors, window sashes and a gate; near white, so that the paint colour comes from the surface table. python tools/gen/rodos_wood.py"""
import os, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
N = 1024; K = 2; S = N * K; rng = np.random.default_rng(71); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'assets', 'textures')
h = np.full((S, S), .5); dark = np.zeros((S, S)); wear = np.zeros((S, S)); grain = np.zeros((S, S))
def R(x0, y0, x1, y1): return slice(int(y0 * K), int(y1 * K)), slice(int(x0 * K), int(x1 * K))
def streak(w, hh, vert=True, seed=0):
    r = np.random.default_rng(seed); a = r.normal(size=(hh, w)); s = (26, 1.0) if vert else (1.0, 26); a = nd.gaussian_filter(a, s, mode='wrap'); return a / a.std()
def board(x0, y0, x1, y1, z, vert=True, bev=3):
    """One flat piece of wood at height z with worn, rounded edges."""
    q = R(x0, y0, x1, y1); hh, w = h[q].shape
    if hh < 3 or w < 3: return
    yy, xx = np.mgrid[0:hh, 0:w]; e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, hh - 1 - yy)) / K; k = np.clip(e / bev, 0, 1); h[q] = z - (1 - k) ** 2 * .10; g = streak(w, hh, vert, int(x0 * 7 + y0 * 13) % 9999); grain[q] = g; h[q] += g * .006; dark[q] = (1 - np.clip(e / 1.2, 0, 1)) * .35; wear[q] = np.clip(1 - e / 5, 0, 1) * .8 + (rng.random() * .3)
def nails(P, r=3.2):
    for x, y in P: q = R(x - r - 1, y - r - 1, x + r + 1, y + r + 1); yy, xx = np.mgrid[0:h[q].shape[0], 0:h[q].shape[1]]; d = np.hypot(xx / K - r - 1, yy / K - r - 1); m = d < r; h[q] = np.where(m, h[q] + .10 * np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)), h[q]); dark[q] = np.where((d >= r) & (d < r + 1.2), .5, dark[q]); wear[q] = np.where(m, 1.2, wear[q])
def louvres(x0, y0, x1, y1, n):
    s = (y1 - y0) / n
    for i in range(n):
        q = R(x0, y0 + i * s, x1, y0 + (i + 1) * s); hh, w = h[q].shape; t = np.linspace(0, 1, hh)[:, None]; h[q] = .28 + .30 * np.clip(t / .72, 0, 1) - np.where(t > .72, .30, 0) + streak(w, hh, False, i + int(x0)) * .004; dark[q] = np.where(t > .76, .78, 0) + .28 * np.clip(1 - t / .3, 0, 1); wear[q] = np.exp(-((t - .70) / .06) ** 2) * .9; grain[q] = streak(w, hh, False, i * 3 + 5)
def frame(x0, y0, x1, y1, st, rails, z=.62):
    for a, e in ((x0, x0 + st), (x1 - st, x1)): board(a, y0, e, y1, z, True)
    for a, e in rails: board(x0 + st, a, x1 - st, e, z, False)
# shutters: all louvres; louvres over a panel
frame(0, 0, 256, 512, 30, ((0, 34), (238, 268), (474, 512))); louvres(30, 34, 226, 238, 12); louvres(30, 268, 226, 474, 12); nails([(15, 60), (15, 450), (241, 60), (241, 450)])
frame(256, 0, 512, 512, 30, ((0, 34), (300, 332), (472, 512))); louvres(286, 34, 482, 300, 15); board(286, 332, 482, 472, .42, True); board(304, 352, 464, 454, .56, True, 8)
# door of boards, with ledges and nails
for i in range(5): board(512 + i * 51.2, 0, 512 + (i + 1) * 51.2 - 1.5, 512, .5, True, 4)
for y in (56, 250, 420): board(516, y, 764, y + 42, .66, False, 4); nails([(512 + 51.2 * (i + .5), y + 21 + (6 if i % 2 else -6)) for i in range(5)], 4)
# door with six panels
frame(768, 0, 1024, 512, 32, ((0, 34), (166, 190), (318, 350), (474, 512))); board(884, 34, 908, 474, .62, True)
for a, e in ((34, 166), (190, 318), (350, 474)):
    for u, w in ((800, 884), (908, 992)): board(u, a, w, e, .36, True, 2); board(u + 12, a + 12, w - 12, e - 12, .56, True, 9)
# sash with six panes; gate leaf with a brace; a plain painted board
frame(0, 512, 256, 1024, 26, ((512, 540), (672, 688), (836, 852), (992, 1024))); board(120, 540, 136, 992, .60, True, 2)
glass = np.zeros((S, S), bool)
for a, e in ((540, 672), (688, 836), (852, 992)):
    for u, w in ((26, 120), (136, 230)): q = R(u, a, w, e); h[q] = .30; glass[q] = True
for i in range(6): board(256 + i * 42.67, 512, 256 + (i + 1) * 42.67 - 1.5, 1024, .5, True, 4)
for y in (548, 942): board(260, y, 508, y + 44, .68, False, 4); nails([(256 + 42.67 * (i + .5), y + 22) for i in range(6)], 5)
im = Image.new('L', (S, S)); ImageDraw.Draw(im).polygon([(v[0] * K, v[1] * K) for v in ((262, 940), (300, 940), (506, 594), (468, 594))], fill=255); m = np.asarray(im) > 0; e = np.clip(nd.distance_transform_edt(m) / K / 4, 0, 1); h = np.where(m, .66 - (1 - e) ** 2 * .1, h); dark = np.where(m, (1 - np.clip(e * 3, 0, 1)) * .4, dark); ed = nd.binary_dilation(m, iterations=5) & ~m; dark = np.where(ed, .45, dark)
for i in range(4): board(512 + i * 64, 512, 512 + (i + 1) * 64 - 1.5, 1024, .5, True, 3)
for i in range(8): board(768, 512 + i * 64, 1024, 512 + (i + 1) * 64 - 1.5, .5, False, 3)
# colour: old paint, chipped at the edges down to grey wood, faded by the sun
f = lambda s, k: (lambda a: (a - a.mean()) / a.std())(nd.gaussian_filter(np.random.default_rng(k).normal(size=(S, S)), s, mode='wrap')); big, mid, fine = f(60, 1), f(9, 2), f(1.6, 3)
paint = np.array([.93, .935, .93]) * (1 + .030 * big + .022 * mid + .016 * grain)[..., None]; bare = np.array([.66, .56, .44]) * (1 + .11 * grain + .05 * fine)[..., None]
k = np.clip((wear * .9 + .32 * mid + .30 * fine + .20 * grain - 1.22) * 3.2, 0, 1)[..., None]; c = paint * (1 - k) + bare * k; c = c * (1 - np.clip(dark, 0, .85))[..., None]; ao = np.clip((nd.gaussian_filter(h, 7 * K) - h) * 1.6, 0, .35); c = c * (1 - ao)[..., None]; h = h - k[..., 0] * .02
yy = np.mgrid[0:S, 0:S][0]; gl = np.array([.10, .125, .14]) * (1 + .25 * np.clip(f(40, 9), -1, 2))[..., None] + .05 * np.clip(np.sin((yy + np.mgrid[0:S, 0:S][1]) / 46.), .82, 1)[..., None] - .04; c = np.where(glass[..., None], gl, c)
small = lambda a: a.reshape(N, K, N, K, *a.shape[2:]).mean((1, 3)); c = np.clip(small(c), 0, 1); hs = small(h) * 9; gx = (np.roll(hs, -1, 1) - np.roll(hs, 1, 1)) / 2; gy = (np.roll(hs, -1, 0) - np.roll(hs, 1, 0)) / 2; n = np.dstack([-gx, gy, np.ones_like(hs) * .9]); n /= np.linalg.norm(n, axis=-1, keepdims=True)
Image.fromarray((c * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, 'gr_wood.webp'), quality=84, method=6); Image.fromarray(((n * .5 + .5) * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, 'gr_wood_n.webp'), quality=88, method=6); print('gr_wood')
