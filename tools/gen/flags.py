"""Flags of the later maps, woven like the first two. python tools/gen/flags.py [name ...]"""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'assets', 'textures'); W, H, S = 512, 320, 4
def cloth(seed):
    """Threads, seams at the edge and soft dirt."""
    r = np.random.default_rng(seed); y, x = np.mgrid[0:H, 0:W].astype(float); t = .016 * np.sin(x * 2.1) * np.sin(y * 2.1) + .02 * r.normal(size=(H, W)); dirt = gaussian_filter(r.normal(size=(H, W)), 26, mode='wrap'); dirt = np.clip(dirt / dirt.std(), -1.5, 2.2) * .022; seam = np.minimum(np.minimum(x, W - x), np.minimum(y, H - y)); return t - dirt - .10 * np.exp(-((seam - 7) / 1.3) ** 2) - .05 * (x > W - 26) * (.5 + .5 * np.sin(y * .5))
def draw(f): im = Image.new('RGB', (W * S, H * S)); f(ImageDraw.Draw(im), W * S, H * S); return np.asarray(im.resize((W, H), Image.LANCZOS), float) / 255
def star(d, cx, cy, r, c): d.polygon([(cx + np.sin(k * np.pi / 5) * r * (1 if k % 2 == 0 else .382), cy - np.cos(k * np.pi / 5) * r * (1 if k % 2 == 0 else .382)) for k in range(10)], fill=c)
def us(d, w, h):
    for i in range(13): d.rectangle([0, h * i / 13, w, h * (i + 1) / 13], fill=(170, 34, 48) if i % 2 == 0 else (232, 229, 220))
    cw, ch = w * .40, h * 7 / 13; d.rectangle([0, 0, cw, ch], fill=(38, 44, 88))
    for j in range(6):
        for i in range(8): star(d, cw * (i + .5) / 8, ch * (j + .5) / 6, h * .031, (232, 229, 220))
def jp(d, w, h): d.rectangle([0, 0, w, h], fill=(234, 231, 222)); r = h * .30; d.ellipse([w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r], fill=(186, 28, 40))
def de(d, w, h):
    # the black and white cross that the army painted on everything that rolled
    d.rectangle([0, 0, w, h], fill=(228, 226, 216)); c, m = (w / 2, h / 2), h * .42
    for a, col in ((h * .20, (246, 244, 236)), (h * .115, (26, 27, 30))): d.rectangle([c[0] - m, c[1] - a, c[0] + m, c[1] + a], fill=col); d.rectangle([c[0] - a, c[1] - m, c[0] + a, c[1] + m], fill=col)
    b = h * .115; d.rectangle([c[0] - m, c[1] - b, c[0] + m, c[1] + b], fill=(26, 27, 30)); d.rectangle([c[0] - b, c[1] - m, c[0] + b, c[1] + m], fill=(26, 27, 30))
def cn(d, w, h):
    # the Republic of China: red, a blue corner, a white sun with twelve rays
    d.rectangle([0, 0, w, h], fill=(172, 32, 42)); d.rectangle([0, 0, w / 2, h / 2], fill=(36, 60, 120)); cx, cy, R = w / 4, h / 4, h * .19
    for k in range(12): a = k * np.pi / 6; d.polygon([(cx + np.sin(a) * R, cy - np.cos(a) * R), (cx + np.sin(a + .262) * R * .56, cy - np.cos(a + .262) * R * .56), (cx + np.sin(a - .262) * R * .56, cy - np.cos(a - .262) * R * .56)], fill=(234, 231, 222))
    r = R * .56; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(36, 60, 120)); r = R * .5; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(234, 231, 222))
def uk(d, w, h):
    # the Union Flag: the thin red arms of the diagonal cross are turned like a windmill
    B, R, W_ = (28, 42, 98), (184, 30, 44), (234, 231, 222); d.rectangle([0, 0, w, h], fill=B); L = np.hypot(w, h); ux, uy = w / L, h / L
    def arm(cx, cy, dx, dy, a, b, col): nx, ny = -dy, dx; e = L; d.polygon([(cx + nx * a, cy + ny * a), (cx + dx * e + nx * a, cy + dy * e + ny * a), (cx + dx * e + nx * b, cy + dy * e + ny * b), (cx + nx * b, cy + ny * b)], fill=col)
    for dx, dy in ((ux, uy), (-ux, uy), (ux, -uy), (-ux, -uy)): arm(w / 2, h / 2, dx, dy, -h * .1, h * .1, W_)
    for dx, dy in ((ux, uy), (-ux, -uy)): arm(w / 2, h / 2, dx, dy, -h * .067, 0, R)
    for dx, dy in ((-ux, uy), (ux, -uy)): arm(w / 2, h / 2, dx, dy, -h * .067, 0, R)
    for a, col in ((h / 6, W_), (h / 10, R)): d.rectangle([w / 2 - a, 0, w / 2 + a, h], fill=col); d.rectangle([0, h / 2 - a, w, h / 2 + a], fill=col)
def it(d, w, h):
    for i, c in enumerate(((36, 108, 66), (234, 231, 222), (178, 38, 46))): d.rectangle([w * i / 3, 0, w * (i + 1) / 3, h], fill=c)
FLAGS = {'us': us, 'jp': jp, 'de': de, 'cn': cn, 'uk': uk, 'it': it}
for i, n in enumerate(sys.argv[1:] or FLAGS): Image.fromarray((np.clip(draw(FLAGS[n]) + cloth(40 + i)[..., None], 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, f'flag_{n}.webp'), quality=90, method=6); print(n)
