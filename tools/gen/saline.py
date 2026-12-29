"""Blackthorn of the salt walls: thousands of thin branches laid in layers, dark and thorny, with a grey-white crust where the brine has dried. Writes dorn.webp and dorn_n.webp. Run: python3 tools/gen/saline.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures import *
def dorn():
    n = 1024; r = np.random.default_rng(77); im = Image.new('RGB', (n, n), (24, 19, 16)); hm = Image.new('L', (n, n), 20); d, dh = ImageDraw.Draw(im), ImageDraw.Draw(hm); N = 21000; row = n / 5
    def line(x, y, a, L, c, z, w):
        dx, dy = np.cos(a) * L, np.sin(a) * L
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                if -L < x + ox < n + L and -L < y + oy < n + L: q = (x + ox, y + oy, x + ox + dx, y + oy + dy); d.line(q, c, w); dh.line(q, z, w)
    for i in range(N):
        k = i / N; x, y = r.random(2) * n; f = (y % row) / row; a = r.normal(0, .5) + (np.pi if r.random() < .5 else 0); L = r.uniform(18, 95) * (1.15 - .5 * k); t = r.random(); s = (.42 + .62 * k) * (.55 + .55 * np.sin(np.pi * min(1, f * 1.15)) ** .6) * r.uniform(.75, 1.15)
        c = tuple(int(min(255, v * s)) for v in ((1 - t) * np.array([74, 58, 48]) + t * np.array([128, 106, 88]))); z = int(30 + 200 * k * (.6 + .4 * np.sin(np.pi * f))); line(x, y, a, L, c, z, 3 if r.random() < .3 else 2)
        if r.random() < .35: [line(x + np.cos(a) * L * u, y + np.sin(a) * L * u, a + r.choice((-1.3, 1.3)), r.uniform(6, 14), c, z, 1) for u in r.random(3)]
    a = np.asarray(im, float) / 255; h = ndi.gaussian_filter(np.asarray(hm, float) / 255, .7, mode='wrap'); crust = smooth(.56, .86, norm01(fnoise(n, 2.3, 78, lo=3)) * .6 + norm01(fnoise(n, 1.7, 79, lo=20)) * .25 + h * .25)
    a = mix(a, C(176, 168, 156) * (.62 + .5 * h[..., None]), crust * .62); saveA('dorn', a, np.ones((n, n))); nrm('dorn', h, 5)
if __name__ == '__main__': dorn()
