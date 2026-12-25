"""Two sheets of pictures for what stands inside the town houses: 'kaluste' (joinery) and 'koti' (cloth, tiles, metal, paintings).
Everything is drawn as a height first, so mouldings, buttons and carving catch the light although the furniture itself is flat.
tools/blender/sisustus.py cuts its pieces from the same places (see A and B). Run: python tools/gen/home.py [kaluste] [koti]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures import *
from PIL import ImageFont
from scipy.ndimage import gaussian_filter as gauss, distance_transform_edt as edt
A = {'veneer': (0, 0, 512, 256), 'vitrine': (512, 0, 768, 256), 'desk': (768, 0, 1024, 256), 'doorU': (0, 256, 320, 640), 'doorL': (0, 640, 320, 864), 'drawer': (320, 256, 640, 352), 'head': (320, 352, 640, 576), 'crest': (320, 576, 640, 640), 'crate': (320, 640, 576, 832), 'crate2': (576, 640, 832, 832), 'staves': (0, 864, 512, 1024), 'lid': (512, 832, 704, 1024), 'top': (704, 832, 1024, 1024), 'panel': (640, 256, 832, 512), 'cane': (640, 512, 768, 640), 'radio': (768, 512, 896, 640), 'splat': (832, 256, 896, 448), 'brass': (832, 448, 896, 512), 'clock': (896, 256, 1024, 640), 'trunk': (832, 640, 1024, 768), 'books': (832, 768, 1024, 832)}
B = {'tile': (0, 0, 256, 256), 'frieze': (256, 0, 512, 96), 'fire': (256, 96, 448, 256), 'iron': (448, 96, 512, 256), 'button': (512, 0, 768, 192), 'seat': (768, 0, 1024, 96), 'drum': (768, 96, 864, 192), 'lamph': (864, 96, 960, 192), 'mech': (960, 96, 1024, 192), 'raanu': (0, 256, 320, 576), 'sheet': (320, 256, 576, 384), 'pillow': (320, 384, 512, 512), 'linen': (512, 384, 576, 512), 'cloth': (576, 192, 832, 448), 'castle': (832, 192, 1024, 336), 'man': (832, 336, 960, 512), 'pleat': (960, 336, 1024, 512), 'lake': (640, 448, 832, 592), 'flowers': (640, 592, 832, 736), 'rug': (0, 576, 384, 832), 'ryijy': (384, 512, 640, 768), 'curtain': (832, 512, 1024, 768), 'register': (384, 768, 576, 960), 'hella': (0, 832, 288, 1024), 'mirror': (288, 832, 384, 1024), 'press': (576, 768, 832, 928), 'typer': (832, 768, 1024, 928), 'china': (576, 928, 1024, 1024), 'apple': (320, 512, 384, 576), 'potato': (576, 448, 640, 512), 'cabbage': (512, 192, 576, 256), 'onion': (384, 960, 448, 1024), 'egg': (448, 960, 512, 1024), 'fish': (512, 960, 576, 1024)}
N, S = 1024, 2; F = lambda f, z: ImageFont.truetype('C:/Windows/Fonts/' + f, int(z * S)); st = smooth
class Sheet:
    def __init__(s, seed): m = N * S; s.c = np.zeros((m, m, 3)); s.a = np.ones((m, m)); s.h = np.full((m, m), .5); s.r = np.random.default_rng(seed); s.f = norm01(fnoise(m, 1.5, seed + 1, lo=6)); s.g = norm01(fnoise(m, 2.4, seed + 2)); s.weave = None
    def at(s, r): s.R = r; x0, y0, x1, y1 = [q * S for q in r]; s.sl = (slice(y0, y1), slice(x0, x1)); s.Y, s.X = np.mgrid[0:y1 - y0, 0:x1 - x0] / S; s.w, s.hh = (x1 - x0) / S, (y1 - y0) / S; return s
    def col(s, c, m=None, a=None):
        c = np.asarray(c, float); q = s.c[s.sl]
        if m is None: q[:] = c
        else: q[:] = q * (1 - m[..., None]) + c * m[..., None]
        if a is not None: s.a[s.sl] = a if m is None else s.a[s.sl] * (1 - m) + a * m
    def up(s, v, m=None): q = s.h[s.sl]; q[:] = (v if m is None else q * (1 - m) + v * m)
    def add(s, v): s.h[s.sl] += v
    def box(s, x0, y0, x1, y1, r=0):
        """Distance inside a rounded box, in pixels; negative outside."""
        dx, dy = np.abs(s.X - (x0 + x1) / 2) - (x1 - x0) / 2 + r, np.abs(s.Y - (y0 + y1) / 2) - (y1 - y0) / 2 + r; return r - (np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0))
    def ring(s, cx, cy, r): return r - np.hypot(s.X - cx, s.Y - cy)
    def arch(s, x0, y0, x1, y1, rise): cx, w = (x0 + x1) / 2, (x1 - x0) / 2; R = (w * w + rise * rise) / (2 * rise); return np.where(s.Y < y0 + rise * 1.6, np.minimum(s.box(x0, y0, x1, y1), R - np.hypot(s.X - cx, s.Y - (y0 + R))), s.box(x0, y0, x1, y1))
    def prof(s, d, P):
        """Moulding: height as a function of the distance from an edge."""
        k = d > P[0][0]; s.h[s.sl] = np.where(k, np.interp(d, [p[0] for p in P], [p[1] for p in P]), s.h[s.sl])
    def raised(s, d, k=1.0, flat=.62): s.prof(d, [(0, .5), (1.5 * k, .2), (3 * k, .2), (5 * k, .5), (7 * k, .44), (8 * k, .24), (17 * k, flat), (19 * k, flat + .03), (900, flat + .03)])
    def draw(s, f, blur=1.0):
        """Mask drawn with PIL in cell coordinates."""
        im = Image.new('L', (int(s.w * S), int(s.hh * S)), 0); f(ImageDraw.Draw(im)); m = np.asarray(im, float) / 255; return gauss(m, blur * S) if blur else m
    def line(s, d, P, w, fill=255): d.line([(x * S, y * S) for x, y in P], fill, max(1, int(w * S)), joint='curve')
    def text(s, x, y, t, font, blur=0): return s.draw(lambda d: d.text((x * S, y * S), t, font=font, fill=255, anchor='mm'), blur)
    def grain(s, base=(150, 118, 88), along='x', fine=.5, seed=0):
        """Polished wood: long wavy figure and fine pores."""
        X, Y = (s.X, s.Y) if along == 'x' else (s.Y, s.X); k = int(s.r.integers(0, 900)); lo = gauss(s.g, 14 * S)[s.sl] * 9; t = Y * .19 + np.sin(X * .009 + k) * 1.1 + lo + k; fig = .5 + .32 * np.sin(t * 1.7 + np.sin(t * .6) * 1.3) + .18 * np.sin(t * 5.3 + 2 * np.sin(t)); q = np.random.default_rng(seed + k); m = (int(s.w * S), int(s.hh * S)) if along == 'x' else (int(s.hh * S), int(s.w * S)); po = gauss(q.normal(size=(m[1], m[0])), (.5, 14 * S)); po = po / po.std(); po = po if along == 'x' else po.T
        s.pore = np.clip(po, -2, 2) * .5; s.col(np.asarray(base, float) / 255 * (.84 + .20 * fig + fine * .15 * s.pore)[..., None], a=1.0); s.add(-.02 * np.clip(s.pore, 0, 1))
    def knob(s, x, y, r=4.5): d = s.ring(x, y, r); m = st(-.6, .6, d); s.col(C(196, 154, 78), m, 0.0); s.prof(d, [(0, .55), (r * .4, .85), (r, 1.0)])
    def keyhole(s, x, y): d = s.box(x - 4, y - 7, x + 4, y + 7, 4); m = st(-.5, .5, d); s.col(C(190, 148, 74), m, 0.0); s.prof(d, [(0, .55), (1.5, .68), (99, .68)]); k = np.maximum(st(-.4, .4, s.ring(x, y - 2, 1.7)), st(-.4, .4, s.box(x - .8, y - 2, x + .8, y + 4))); s.col(C(24, 18, 14), k); s.up(.35, k)
    def pull(s, x, y, w=30):
        """Brass drop handle."""
        for q in (-1, 1): d = s.ring(x + q * w / 2, y, 4); m = st(-.5, .5, d); s.col(C(196, 152, 76), m, 0.0); s.prof(d, [(0, .55), (4, .85)])
        def f(d): s.line(d, [(x + math.sin(t) * w / 2 * -1, y + 1 + max(0, math.cos(t)) * 9) for t in np.linspace(-1.571, 1.571, 14)], 3)
        m = s.draw(f, .4); s.col(C(88, 62, 34), np.clip(s.draw(f, 2.2) * .8, 0, 1)); s.col(C(206, 164, 86), m, 0.0); s.up(.95, m)
    def scroll(s, x, y, z, both=True, w=4.4, amp=.46):
        """Carved leaf scrolls to the left and right of a middle leaf."""
        def f(d):
            for sg in ((-1, 1) if both else (1,)):
                P = []
                for t in np.linspace(0, 8.4, 60): r = z * .42 * math.exp(-.19 * t); P.append((x + sg * (z * .62 + math.cos(math.pi - t) * r), y + math.sin(math.pi - t) * r * .9))
                for i in range(len(P) - 1): s.line(d, P[i:i + 2], w * (1 - .6 * i / len(P)) * z / 60)
                for t in (.2, 1.1, 2.0, 2.9): r = z * .42 * math.exp(-.19 * t); X0, Y0 = x + sg * (z * .62 + math.cos(math.pi - t) * r), y + math.sin(math.pi - t) * r * .9; a = math.pi - t; d.polygon([(S * p, S * q) for p, q in ((X0, Y0), (X0 + sg * math.cos(a + .5) * z * .2, Y0 + math.sin(a + .5) * z * .2), (X0 + sg * math.cos(a - .5) * z * .1, Y0 + math.sin(a - .5) * z * .1))], 255)
                s.line(d, [(x + sg * z * .2, y + z * .02), (x + sg * z * .1, y + z * .22), (x, y + z * .28)], w * .8 * z / 60)
            for a in (-.9, -.45, 0, .45, .9): d.polygon([(S * p, S * q) for p, q in ((x, y + z * .2), (x + math.sin(a) * z * .22 - math.cos(a) * z * .05, y - math.cos(a) * z * .16), (x + math.sin(a) * z * .3, y - math.cos(a) * z * .36), (x + math.sin(a) * z * .22 + math.cos(a) * z * .05, y - math.cos(a) * z * .16))], 255)
        m = np.clip(s.draw(f, .9) * 1.25, 0, 1); s.add(m * amp)
    def save(s, name, bump=9.0, lit=.55):
        h = s.h; cav = np.clip(gauss(h, 3 * S) - h, 0, 1) + .6 * np.clip(gauss(h, 1.2 * S) - h, 0, 1); hi = np.clip(h - gauss(h, 2.2 * S), 0, 1); c = s.c * (1 - np.clip(cav * 2.6, 0, .78))[..., None]; c = c + (hi * lit)[..., None] * (c * .9 + .10); c = c * (.95 + .08 * s.g)[..., None]
        D = lambda q: q.reshape(N, S, N, S, *q.shape[2:]).mean((1, 3)); saveA(name, D(c), D(s.a)); nrm(name, D(h + s.f * .012), bump)
import math
def kaluste():
    s = Sheet(21); W = (150, 118, 88); G, AR = 'georgiab.ttf', 'arialbd.ttf'
    s.at(A['veneer']).grain(W)
    def frame(r, along='y'): s.at(r); s.up(.56); s.grain(W, along)
    frame(A['doorU'])  # two tall doors with an arched carved panel each
    for k in (0, 1): x = k * 160; s.prof(s.box(x + 3, 3, x + 157, 381), [(0, .1), (2, .5), (4, .56), (900, .56)]); s.raised(s.arch(x + 24, 28, x + 136, 262, 26)); s.raised(s.box(x + 24, 282, x + 136, 358)); s.scroll(x + 80, 82, 62); s.scroll(x + 80, 318, 40, w=5)
    d = s.box(154, 3, 166, 381, 5); s.prof(d, [(0, .3), (3, .78), (6, .84)]); s.keyhole(146, 214); s.knob(174, 214, 5)
    frame(A['doorL'])
    for k in (0, 1): x = k * 160; s.prof(s.box(x + 3, 3, x + 157, 221), [(0, .1), (2, .5), (4, .56), (900, .56)]); d = s.box(x + 24, 24, x + 136, 200); s.raised(d); s.prof(np.minimum(np.abs(s.X - x - 80) * -.7 - np.abs(s.Y - 112) * .42 + 42, d - 20), [(0, .65), (3, .78), (6, .7), (99, .74)])
    s.keyhole(150, 100); s.knob(171, 100, 5)
    frame(A['drawer'], 'x'); s.prof(s.box(3, 3, 317, 93, 2), [(0, .1), (2, .5), (6, .62), (9, .62), (12, .46), (900, .5)]); [s.pull(x, 44, 40) for x in (72, 248)]; s.keyhole(160, 34)
    frame(A['head'])  # bedhead
    s.raised(s.box(18, 96, 104, 206)); s.raised(s.box(216, 96, 302, 206)); s.raised(s.arch(118, 70, 202, 206, 24)); s.scroll(160, 36, 92, w=6, amp=.4); s.scroll(160, 136, 40, w=5); s.prof(s.box(0, 80, 112, 88, 3), [(0, .5), (3, .8)]); s.prof(s.box(208, 80, 320, 88, 3), [(0, .5), (3, .8)])
    frame(A['crest'], 'x'); y = s.Y; s.up(np.interp(y, [0, 3, 7, 9, 13, 22, 24, 40, 42, 46, 50, 54, 64], [.7, .8, .8, .5, .62, .8, .45, .45, .7, .78, .5, .4, .4])); m = st(.2, .5, np.abs(((s.X / 10) % 1) - .5) * 1.0) ; s.up(np.where((y > 25) & (y < 39), .45 + .32 * (1 - m), s.h[s.sl]))
    # boxes: boards, iron-bound edges, nails and stencils
    for r, t, u, sd in ((A['crate'], 'VIIPURI', 'N:o 214', 3), (A['crate2'], 'TULLI', '1944', 4)):
        s.at(r); s.up(.5); s.grain((172, 146, 108), 'x', .9, sd); yy = s.Y / 32; k = np.floor(yy); e = np.minimum(yy - k, 1 - yy + k) * 32; s.up(np.interp(e, [0, 1.2, 2.6, 99], [0, .1, .44, .5])); s.c[s.sl] *= (.86 + .24 * ((k * 7.3 + sd * 3.1) % 1))[..., None]; fr = np.minimum.reduce([s.X, 256 - s.X, s.Y, 192 - s.Y]); m = st(27, 26, fr); s.c[s.sl] *= (1 - .12 * m)[..., None]; s.up(np.interp(np.minimum(fr, 27 - fr), [0, 1.5, 99], [.45, .8, .84]), m); dg = np.abs((s.X - 27) / 202 - (s.Y - 27) / 138) * 110 if sd == 3 else np.full(s.X.shape, 99.); m = st(12, 11, dg) * (1 - m); s.up(np.interp(12 - dg, [0, 1.5, 99], [.45, .74, .78]), m)
        for x in (13, 243):
            for q in range(6): d = s.ring(x + (q % 2) * 6 - 3, 16 + q * 32, 1.8); s.col(C(60, 50, 44), st(-.4, .4, d), 0.); s.prof(d, [(0, .8), (2, .95)])
        m = np.maximum(s.text(128 if sd == 4 else 160, 84 if sd == 4 else 66, t, F(AR, 34 if sd == 4 else 25)), s.text(128 if sd == 4 else 88, 118 if sd == 4 else 134, u, F(AR, 22 if sd == 4 else 18))); s.col(C(34, 28, 26), m * (.55 + .4 * s.f[s.sl]))
    # cask: 16 staves and four hoops, wraps round
    s.at(A['staves']); s.grain((150, 116, 80), 'y', 1.0, 5); u = s.X / 32; k = np.floor(u); e = np.minimum(u - k, 1 - u + k) * 32; s.up(np.interp(e, [0, 1, 3, 99], [.2, .36, .5, .5])); s.c[s.sl] *= (.78 + .34 * ((k * 5.7) % 1))[..., None]
    for y0, y1 in ((8, 24), (44, 57), (103, 116), (136, 152)): d = np.minimum(s.Y - y0, y1 - s.Y); m = st(-.5, .5, d); s.col(C(84, 72, 64) * (.7 + .6 * s.f[s.sl])[..., None], m, 0.); s.col(C(128, 74, 42), m * st(.5, .8, s.g[s.sl]) * .7); s.prof(d, [(0, .55), (1.5, .8), (99, .82)]); [s.prof(s.ring(24 + (y0 * 7) % 400 + q * 9, (y0 + y1) / 2, 2.2), [(0, .82), (2, 1.0)]) for q in (0, 1)]
    s.at(A['lid']); s.grain((142, 110, 78), 'y', 1.0, 6); e = np.minimum(s.X % 27, 27 - s.X % 27); s.up(np.interp(e, [0, 1, 2.4, 99], [.1, .3, .45, .45])); d = 96 - np.hypot(s.X - 96, s.Y - 96); m = st(9, 8, d); s.up(np.interp(d, [0, 2, 8, 9], [.6, .8, .8, .5]), m); d = s.ring(130, 96, 6); s.col(C(40, 28, 20), st(-.5, .5, d)); s.prof(d, [(0, .45), (2, .15), (9, .15)])
    s.at(A['top']); s.up(.55); s.grain(W, 'x'); d = s.box(0, 0, 320, 192); s.prof(d, [(0, .2), (4, .5), (8, .55), (900, .55)]); s.col(C(214, 184, 130), st(.8, .2, np.abs(d - 22) - 1.0) * .85, .3); s.col(C(58, 38, 28), st(.8, .2, np.abs(d - 27) - .6) * .8)
    frame(A['panel']); s.raised(s.box(26, 34, 166, 214), 1.15); s.prof(s.box(-20, 8, 212, 20, 3), [(0, .4), (4, .8)]); s.prof(s.box(-20, 230, 212, 250, 2), [(0, .4), (3, .75), (99, .78)])
    for x in (0, 192): s.prof(s.box(x - 12, 24, x + 12, 226, 3), [(0, .45), (2, .7), (99, .72)]); [s.up(.56, st(1.6, .8, np.abs(np.abs(s.X - x) - q)) * st(30, 34, s.Y) * st(220, 216, s.Y)) for q in (0, 6)]
    s.scroll(96, 124, 52, w=4)
    frame(A['cane']); d = s.box(12, 12, 116, 116, 8); m = st(-.5, .5, d); u, v = s.X, s.Y; q = np.maximum.reduce([st(1.8, 1.0, np.abs((u % 8) - 4)), st(1.8, 1.0, np.abs((v % 8) - 4)), st(1.4, .8, np.abs(((u + v) % 8) - 4)) * .8, st(1.4, .8, np.abs(((u - v) % 8) - 4)) * .8]); s.col(C(204, 172, 116) * (.55 + .5 * q)[..., None], m, .25); s.up(.3 + .22 * q, m); s.prof(np.minimum(d + 4, 4 - d), [(0, .56), (4, .78)])
    frame(A['radio'], 'x')
    d = s.arch(4, 4, 124, 124, 22); s.prof(d, [(0, .2), (4, .7), (99, .72)]); d = s.arch(18, 18, 110, 74, 16); m = st(-.5, .5, d); w = .5 + .5 * np.sin(s.X * 1.9) * np.sin(s.Y * 1.9); s.col(C(186, 152, 92) * (.6 + .4 * w)[..., None], m, 0.); s.prof(d, [(0, .72), (2, .4), (99, .42)]); s.add(w * .08 * m); [s.up(.78, st(2.4, 1.6, np.abs(s.X - x)) * m) for x in (45, 83)]
    d = s.box(30, 82, 98, 97, 3); m = st(-.5, .5, d); s.col(C(240, 206, 128), m, 0.); [s.col(C(70, 40, 24), st(.7, .2, np.abs(s.X - x)) * m * st(4, 3, np.abs(s.Y - (88 if i % 3 else 90)))) for i, x in enumerate(range(34, 96, 5))]; s.col(C(180, 30, 24), st(.9, .4, np.abs(s.X - 71)) * m); [s.knob(x, 110, 6.5) for x in (32, 64, 96)]
    frame(A['splat']); s.raised(s.box(10, 12, 54, 180, 10)); s.scroll(32, 66, 34, w=6); s.scroll(32, 130, 28, w=6)
    s.at(A['brass']); s.col(C(200, 158, 82) * (.8 + .3 * s.f[s.sl])[..., None], a=0.); s.up(.6)
    frame(A['clock']); s.prof(s.box(3, 3, 125, 381), [(0, .2), (3, .56), (900, .56)])  # long-case clock: dial, pendulum behind glass, plinth
    s.scroll(64, 24, 46, w=6); d = s.box(12, 40, 116, 144, 2); s.prof(d, [(0, .5), (3, .85), (6, .5)]); d = s.box(18, 46, 110, 138); m = st(-.5, .5, d); s.col(C(196, 160, 92), m, 0.); d = s.ring(64, 92, 42); s.col(C(236, 230, 212), st(-.5, .5, d), 0.); s.prof(d, [(0, .5), (2, .8), (4, .6), (99, .6)])
    for k, t in enumerate(('XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')): a = k * math.pi / 6; s.col(C(26, 22, 20), s.text(64 + math.sin(a) * 33, 92 - math.cos(a) * 33, t, F(G, 8)))
    s.col(C(20, 18, 18), s.draw(lambda d: (s.line(d, [(64, 92), (47, 82)], 3.2), s.line(d, [(64, 92), (79, 67)], 2.2)), .3)); d = s.box(30, 164, 98, 292, 2); s.prof(d, [(0, .56), (3, .8), (6, .3), (99, .3)]); m = st(5, 6, d); s.col(C(30, 24, 22), m, 0.); s.col(C(206, 164, 84), st(1.2, .6, np.abs(s.X - 64)) * m * st(270, 268, s.Y)); d = s.ring(64, 262, 15); s.col(C(224, 182, 98), st(-.5, .5, d)); s.prof(d, [(0, .4), (4, .62), (15, .7)]); s.col(C(120, 132, 140), m * np.exp(-((s.X - s.Y * .4 + 40) / 9) ** 2) * .35); s.raised(s.box(22, 312, 106, 368))
    s.at(A['trunk']); s.col(C(112, 78, 52) * (.75 + .4 * s.f[s.sl])[..., None], a=1.); s.up(.5); s.add(s.f[s.sl] * .1)
    for x0, x1 in ((28, 46), (146, 164)): d = s.box(x0, -9, x1, 137); m = st(-.5, .5, d); s.col(C(62, 42, 30), m, .5); s.prof(d, [(0, .55), (2, .75), (99, .76)]); [s.knob((x0 + x1) / 2, y, 2.6) for y in range(12, 128, 21)]
    d = np.minimum.reduce([s.X, 192 - s.X, s.Y, 128 - s.Y]); m = st(7, 6, d); s.col(C(84, 74, 66), m, 0.); s.up(.78, m); d = s.box(82, 18, 110, 52, 4); s.col(C(190, 150, 80), st(-.5, .5, d), 0.); s.prof(d, [(0, .6), (3, .86), (99, .88)]); s.keyhole(96, 36)
    s.at(A['books']); s.col(C(26, 20, 18), a=0.); s.up(.1); x = 1.0; P = [(120, 44, 38), (44, 60, 88), (172, 142, 92), (66, 86, 60), (206, 194, 166), (76, 50, 36), (52, 38, 60), (140, 92, 44)]
    while x < 186:
        w = s.r.uniform(6, 13); t = s.r.uniform(3, 18); d = s.box(x, t, min(191, x + w), 64); m = st(-.4, .4, d); c = C(*P[int(s.r.integers(0, 8))]) * s.r.uniform(.8, 1.1); s.col(c, m); s.prof(d, [(0, .2), (w * .3, .62), (99, .7)]); [s.col(C(214, 176, 96), m * st(1.1, .5, np.abs(s.Y - y))) for y in (t + 6, t + 9, 56)]; x += w + .4
    frame(A['vitrine'])  # glazed doors with china behind
    for k in (0, 1):
        x = k * 128; s.prof(s.box(x + 2, 3, x + 126, 253), [(0, .1), (2, .5), (4, .6), (900, .6)]); d = s.arch(x + 16, 18, x + 112, 238, 18); m = st(-.4, .4, d); s.prof(d, [(0, .6), (2, .75), (5, .25), (99, .25)]); s.col(C(38, 28, 24), st(3.5, 4.5, d), 0.); g = st(3.5, 4.5, d)
        for q, y in enumerate((92, 162, 232)):
            s.col(C(104, 74, 50), g * st(2.4, 1.6, np.abs(s.Y - y)));
            for j in range(3): cx = x + 34 + j * 30; kind = (q + j + k) % 3; r = 13 if kind == 0 else 9; e = s.ring(cx, y - 15, r) if kind == 0 else s.box(cx - r, y - 20 - kind * 7, cx + r, y - 2, 4); s.col([C(222, 218, 206), C(150, 176, 190), C(202, 150, 96)][(q * 2 + j) % 3] * (1.0 - .35 * st(0, 14, np.abs(s.X - cx + 3)))[..., None], st(-.5, .5, e) * g); s.col(C(60, 86, 130), g * st(1.0, .4, np.abs(e - 3)) * (kind == 0) * .8)
        s.col(C(170, 184, 190), g * np.exp(-((s.X - x - 20 - s.Y * .35) / 10) ** 2) * .22); s.up(.7, st(2.6, 1.8, np.abs(s.X - x - 64)) * m); s.col(np.array(W) / 255 * .8, st(2.6, 1.8, np.abs(s.X - x - 64)) * m, 1.)
    s.keyhole(120, 130); s.knob(136, 130, 4)
    frame(A['desk'], 'x')  # desk: drawers on both sides of the knee hole
    for x0 in (0, 176):
        for q in range(3): s.prof(s.box(x0 + 4, 50 + q * 66, x0 + 76, 112 + q * 66, 2), [(0, .1), (2, .5), (5, .64), (8, .5), (900, .54)]); s.pull(x0 + 40, 80 + q * 66, 22)
    s.prof(s.box(4, 6, 252, 44, 2), [(0, .1), (2, .5), (5, .64), (8, .5), (900, .54)]); s.pull(64, 22, 26); s.pull(192, 22, 26); s.keyhole(128, 23); d = s.box(80, 50, 176, 256); m = st(-.5, .5, d); s.col(C(34, 26, 22), m * .92); s.up(.1, m)
    s.save('kaluste')
def koti():
    s = Sheet(41); m1 = 1.0; G, I = 'georgiab.ttf', 'impact.ttf'; tw = lambda k=1.15: .5 + .25 * np.sin(s.X * math.pi * k) + .25 * np.sin(s.Y * math.pi * k)
    # stove tiles, 2 x 2, glazed, with a flower in relief
    s.at(B['tile']); s.col(C(214, 214, 204) * (.9 + .12 * s.g[s.sl])[..., None], a=1.); s.up(.5)
    for i in (0, 1):
        for j in (0, 1):
            x, y = i * 128, j * 128; d = s.box(x + 1, y + 1, x + 127, y + 127, 4); s.prof(d, [(0, .1), (3, .5), (8, .62), (12, .5), (15, .66), (18, .5), (900, .52)]); cx, cy = x + 64, y + 64
            def f(dr): [dr.ellipse([S * (cx + math.cos(a) * 24 - q), S * (cy + math.sin(a) * 24 - q), S * (cx + math.cos(a) * 24 + q), S * (cy + math.sin(a) * 24 + q)], 255) for a in np.linspace(0, 6.283, 9)[:-1] for q in (9,)]; [s.line(dr, [(cx + math.cos(a) * 34, cy + math.sin(a) * 34), (cx + math.cos(a) * 60, cy + math.sin(a) * 60)], 5) for a in (.785, 2.356, 3.927, 5.498)]
            m = s.draw(f, 1.4); s.add(m * .28); s.prof(s.ring(cx, cy, 11), [(0, .5), (5, .85), (11, .95)])
    j = np.minimum.reduce([s.X % 128, 128 - s.X % 128, s.Y % 128, 128 - s.Y % 128]); s.col(C(70, 62, 54), st(1.6, .6, j), 0.); s.col(s.c[s.sl] * .82, st(.62, .9, s.g[s.sl]) * .5); s.up(.1, st(1.2, .5, j)); cr = st(.95, 1.0, 1 - np.abs(s.f[s.sl] - .5) * 9); s.col(C(120, 112, 98), cr * .25)
    s.at(B['frieze']); s.col(C(214, 214, 204), a=1.); s.up(np.interp(s.Y, [0, 4, 12, 16, 22, 26, 70, 74, 80, 84, 96], [.6, .85, .85, .5, .7, .45, .45, .7, .75, .5, .5])); [s.scroll(x, 50, 46, w=6, amp=.4) for x in (43, 128, 213)]
    s.at(B['fire']); s.col(C(196, 152, 76) * (.72 + .4 * s.f[s.sl])[..., None], a=0.); s.up(.5); s.prof(s.box(1, 1, 191, 159, 3), [(0, .1), (3, .7), (8, .75), (11, .5), (900, .52)])
    for k in (0, 1): s.prof(s.box(12 + k * 85, 13, 95 + k * 85, 147, 2), [(0, .2), (3, .66), (7, .5), (900, .55)]); s.scroll(53 + k * 85, 62, 40, w=6, amp=.4); [s.up(.1, st(-.5, .5, s.box(30 + k * 85 + q * 12, 112, 36 + k * 85 + q * 12, 134, 3))) for q in range(4)]
    s.col(C(40, 30, 22), np.clip(.55 - s.h[s.sl], 0, .5) * 1.6); s.prof(s.ring(96, 86, 7), [(0, .7), (4, 1.0)])
    s.at(B['iron']); s.col(C(62, 60, 58) * (.7 + .5 * s.f[s.sl])[..., None], a=0.); s.up(.5)
    # buttoned upholstery; colour comes from the tint
    s.at(B['button']); s.col(C(206, 204, 200) * (.86 + .16 * s.f[s.sl])[..., None], a=1.); p, q = 64, 64; u, v = s.X / p, s.Y / q; a_, b_ = u + v, u - v; da, db = np.abs(a_ - np.round(a_)), np.abs(b_ - np.round(b_)); fold = np.minimum(da, db); s.up(.25 + .75 * np.sqrt(np.clip(fold * 2, 0, 1)))
    for i in range(-1, 6):
        for j in range(-1, 5):
            if (i + j) % 2 == 0: d = s.ring(i * 32, j * 32, 5); s.prof(d, [(0, .1), (2, .3), (5, .4)])
    for i in range(0, 5):
        for j in range(0, 4): d = s.ring(i * 64 % 257, j * 64, 5); s.prof(d, [(0, .1), (2, .3), (5, .42)])
    s.at(B['seat']); w = tw(.5); s.col(C(204, 202, 198) * (.84 + .14 * s.f[s.sl] + .05 * w)[..., None], a=1.); d = s.box(1, 1, 255, 95, 9); s.prof(d, [(-60, .1), (0, .2), (3, .7), (6, .75), (8, .45), (24, .7), (48, .8)]); s.add(-.06 * st(.5, .9, s.g[s.sl]))
    def woven(rows, seed): w = tw(.5); s.add(.12 * w); s.c[s.sl] *= (.86 + .18 * w + .1 * s.f[s.sl])[..., None]; s.a[s.sl] = 0.
    s.at(B['raanu']); s.up(.5); s.col(C(192, 180, 152)); K = [C(126, 44, 38), C(42, 58, 78), C(196, 150, 70), C(72, 88, 62), C(200, 188, 160), C(92, 54, 40)]; y = 0  # striped woven bedspread
    while y < 320:
        w = float(s.r.choice([8, 12, 20, 34])); c = K[int(s.r.integers(0, 6))]; m = st(y - .4, y + .4, s.Y) * st(y + w + .4, y + w - .4, s.Y); s.col(c, m)
        if w > 18: z = np.abs(((s.X / 20) % 1) - .5) * 2; mm = m * st(.12, .05, np.abs((s.Y - y) / w - .25 - .5 * z)); s.col(K[int(s.r.integers(0, 6))] * 1.1, mm)
        y += w
    woven(0, 1)
    def lace(d, hole=5.0): q = (.5 + .5 * np.cos(s.X * 6.283 / hole)) * (.5 + .5 * np.cos(s.Y * 6.283 / hole)); return q * st(2, 4, d) * st(26, 22, d)
    s.at(B['sheet']); s.col(C(222, 216, 200), a=0.); s.up(.5); d = 128 - s.Y; q = lace(d); s.col(C(120, 108, 92), q * .8); s.up(.6 - .3 * q, st(27, 26, d)); s.add(.12 * np.sin(s.X * .13 + np.sin(s.Y * .05) * 2) * st(26, 60, d)); s.prof(np.minimum(d - 26, 32 - d), [(0, .5), (3, .75)])
    s.at(B['pillow']); s.col(C(226, 220, 204), a=0.); d = s.box(0, 0, 192, 128); q = lace(d - 1, 6); s.up(np.interp(d, [0, 26, 28, 30, 60], [.3, .5, .3, .5, .85])); s.col(C(130, 118, 100), q * .7); s.add(.10 * np.sin((s.X + s.Y * .6) * .16) * st(30, 40, d) * st(.4, .8, s.g[s.sl])); s.col(C(150, 60, 54), s.text(96, 64, 'K·H', F(G, 20)) * .8)
    s.at(B['linen']); s.col(C(216, 210, 194) * (.92 + .1 * s.f[s.sl])[..., None], a=0.); s.up(.5)
    s.at(B['cloth']); d = s.box(0, 0, 256, 256); w = tw(.5); s.col(C(224, 216, 196) * (.9 + .08 * w)[..., None], a=0.); s.up(.5 + .05 * w); q = lace(d, 7.); s.col(C(110, 92, 74), q * .8); s.col(C(164, 62, 54), st(1.6, .8, np.abs(d - 34)) + st(.9, .3, np.abs(d - 40))); z = np.abs((((s.X + s.Y) / 16) % 1) - .5); s.col(C(164, 62, 54), st(.9, .3, np.abs(d - 50 - z * 14)) * .9)
    for cx, cy in ((128, 128), (76, 76), (180, 76), (76, 180), (180, 180)): r = np.hypot(s.X - cx, s.Y - cy); a = np.arctan2(s.Y - cy, s.X - cx); R = (30 if cx == 128 else 13) * (.72 + .28 * np.cos(a * 8)); s.col(C(164, 62, 54), st(1.0, .3, np.abs(r - R)) + st(R * .4 + .5, R * .4 - .5, r) * .8)
    fo = st(1.4, .4, np.minimum(np.abs(s.X - 128), np.abs(s.Y - 128))); s.add(.06 * fo)
    # paintings, frames and all
    def painting(r, P, fw=13):
        s.at(r); d = s.box(0, 0, s.w, s.hh); s.a[s.sl] = 0.; pic = P(s.X, s.Y); s.c[s.sl] = np.clip(pic, 0, 1) * (.86 + .22 * s.f[s.sl])[..., None]; s.up(.4 + .12 * s.f[s.sl]); m = st(fw + .4, fw - .4, d); s.col(C(190, 146, 72) * (.7 + .5 * s.f[s.sl])[..., None], m); s.up(np.interp(d, [0, 2, 5, 7, 10, 12, 13], [.3, .8, .95, .6, .82, .75, .4]), m); z = (.5 + .5 * np.cos((s.X + s.Y) * .8)) * st(3, 4, d) * st(7, 6, d); s.add(z * .12)
    n1 = lambda k, sd: gauss(np.random.default_rng(sd).normal(size=(int(s.hh * S), int(s.w * S))), k * S) * k * S * 3.2
    def lake(X, Y):
        sky = mix(C(120, 150, 176), C(238, 206, 160), np.clip(Y / 70, 0, 1)); sky = mix(sky, C(250, 236, 212), st(.4, 1.6, n1(6, 1)) * .8); far = 66 + 5 * np.sin(X / 22) + n1(5, 2) * 1.2; c = mix(sky, C(70, 92, 104), st(-1, 1, Y - far)); near = 78 + 7 * np.sin(X / 31 + 2) + np.abs(np.sin(X * .9)) * 4; c = mix(c, C(38, 58, 44), st(-.6, .6, Y - near)); wat = mix(C(196, 178, 148), C(66, 96, 112), np.clip((Y - 88) / 44, 0, 1)); c = mix(c, wat + n1(1.2, 3)[..., None] * .05, st(-.5, .5, Y - 88 - 1.5 * np.sin(X / 40)))
        for tx, th in ((22, 96), (38, 78), (160, 88), (172, 70)): c = mix(c, C(56, 38, 30), st(1.6, .8, np.abs(X - tx - np.sin(Y * .06))) * st(130 - th, 134 - th, Y)); c = mix(c, C(34, 54, 36), st(.1, .6, n1(2.5, int(tx)) * .5 + 1 - np.hypot((X - tx) / 15, (Y - 134 + th) / 17)))
        return c
    def castle(X, Y):
        c = mix(mix(C(196, 120, 88), C(246, 204, 140), np.clip(Y / 80, 0, 1)), C(170, 96, 92), st(.6, 1.5, n1(7, 5)) * .7); B_ = lambda x0, y0, x1, y1: st(-.5, .5, np.minimum.reduce([X - x0, x1 - X, Y - y0, y1 - Y])); lit = mix(C(226, 206, 170), C(120, 106, 98), st(0, 1, (X % 30) / 30)); c = mix(c, C(134, 120, 110), B_(38, 70, 150, 100)); c = mix(c, C(222, 204, 172), B_(84, 28, 100, 98)); c = mix(c, C(150, 138, 126), B_(94, 28, 100, 98)); dm = st(-.5, .5, 11 - np.hypot(X - 92, (Y - 28) * 1.0)) * st(29, 28, Y); c = mix(c, C(74, 110, 92), dm); c = mix(c, C(120, 52, 40), st(-.5, .5, np.minimum(Y - 60, 10 - np.abs(X - 126) * .42)) * st(71, 70, Y)); [c.__setitem__(slice(None), mix(c, C(60, 46, 42), B_(x, y, x + 2.4, y + 4.5))) for x in range(44, 148, 9) for y in (76, 86)]; c = mix(c, C(76, 82, 56), st(-.5, .5, Y - 96 - 3 * np.sin(X / 17))); w = mix(C(206, 158, 122), C(58, 82, 104), np.clip((Y - 104) / 36, 0, 1)); w = mix(w, C(226, 200, 164), st(9, 3, np.abs(X - 92 + n1(2, 8) * 3)) * .5); c = mix(c, w + n1(1.0, 6)[..., None] * .06, st(-.5, .5, Y - 105)); hull = st(-.5, .5, np.minimum(Y - 116, 10 - np.abs(X - 40) * .5)); c = mix(c, C(44, 32, 30), hull * st(123, 122, Y)); return mix(c, C(232, 220, 196), st(-.5, .5, np.minimum(X - 41, (Y - 84) * .5 - (X - 41))) * st(115, 114, Y))
    def man(X, Y):
        c = mix(C(74, 58, 44), C(40, 32, 28), np.clip(np.hypot(X - 60, Y - 70) / 100, 0, 1)); e = lambda x, y, a, b: st(-.03, .03, 1 - np.hypot((X - x) / a, (Y - y) / b)); c = mix(c, C(30, 30, 38), np.maximum(e(64, 176, 50, 66), 0)); c = mix(c, C(222, 214, 198), st(-.5, .5, np.minimum(9 - np.abs(X - 64) - (Y - 108) * .25, Y - 104))); c = mix(c, C(92, 28, 30), st(3.4, 2.6, np.abs(X - 64)) * st(112, 114, Y) * st(150, 146, Y)); c = mix(c, C(206, 158, 126), e(64, 100, 10, 14)); face = e(64, 74, 20, 27); c = mix(c, mix(C(226, 178, 144), C(160, 108, 84), st(-6, 16, X - 64)), face); c = mix(c, C(92, 76, 62), np.maximum(e(64, 52, 21, 12), e(84, 64, 5, 13)) ); c = mix(c, C(92, 76, 62), e(64, 88, 11, 3.6)); [c.__setitem__(slice(None), mix(c, C(40, 30, 26), e(x, 71, 3, 1.6))) for x in (56, 72)]; c = mix(c, C(190, 128, 102), e(64, 79, 3, 6) * .6); return c
    def flowers(X, Y):
        c = mix(C(62, 58, 48), C(36, 32, 30), np.clip(Y / 100, 0, 1)); c = mix(c, C(112, 74, 48), st(-.5, .5, Y - 112)); e = lambda x, y, a, b: st(-.05, .05, 1 - np.hypot((X - x) / a, (Y - y) / b)); q = np.random.default_rng(5)
        for _ in range(60): c = mix(c, C(56, 80, 46) * q.uniform(.7, 1.3), e(q.normal(96, 28), q.normal(56, 18), 8, 5))
        c = mix(c, mix(C(196, 206, 212), C(86, 104, 124), st(80, 112, X)), e(96, 106, 19, 22)); c = mix(c, C(60, 80, 124), e(96, 106, 9, 9) * .7)
        for k in range(17): x, y, r, col = q.normal(96, 25), q.normal(50, 15), q.uniform(7, 12), [C(196, 60, 52), C(232, 214, 190), C(222, 152, 70), C(196, 118, 140)][k % 4]; [c.__setitem__(slice(None), mix(c, col * f, e(x + o, y + o, r * z, r * z * .85))) for f, z, o in ((.72, 1, 0), (1., .74, -1), (.66, .4, 0), (1.1, .24, -1))]
        return c
    painting(B['lake'], lake); painting(B['castle'], castle); painting(B['man'], man); painting(B['flowers'], flowers)
    # carpets
    s.at(B['rug']); d = s.box(0, 0, 384, 256); s.up(.5); s.col(C(112, 30, 30)); X, Y = s.X, s.Y; qx, qy = np.abs(X - 192), np.abs(Y - 128)
    for a, b, c in ((0, 6, (206, 190, 156)), (6, 12, (40, 44, 66)), (12, 40, (160, 124, 78)), (40, 46, (40, 44, 66)), (46, 49, (206, 186, 146))): s.col(C(*c), st(a - .4, a + .4, d) * st(b + .4, b - .4, d))
    z = np.abs(((X + 6) / 24) % 1 - .5) * 2; zy = np.abs(((Y + 4) / 24) % 1 - .5) * 2; b = st(13, 14, d) * st(39, 38, d); s.col(C(112, 32, 32), b * st(.55, .45, z + np.abs(((d - 26) / 13)) * .6)); s.col(C(36, 46, 70), b * st(.2, .12, z + np.abs((d - 26) / 13) * .5)); s.col(C(112, 32, 32), b * st(.55, .45, zy + np.abs((d - 26) / 13) * .6) * (qy < 90) * (qx > 148)); dm = qx / 118 + qy / 70; inn = st(49, 50, d); s.col(C(38, 44, 68), inn * st(1.0, .98, dm)); s.col(C(196, 164, 108), inn * st(.03, .015, np.abs(dm - .95))); s.col(C(132, 40, 36), inn * st(.70, .68, dm)); s.col(C(204, 176, 122), inn * st(.03, .015, np.abs(dm - .62))); a = np.arctan2((Y - 128) * 1.6, X - 192); r = np.hypot(X - 192, (Y - 128) * 1.5); s.col(C(206, 184, 140), inn * st(1.5, -1.5, r - 30 - 9 * np.cos(a * 8))); s.col(C(38, 44, 68), inn * st(1.5, -1.5, r - 17 - 5 * np.cos(a * 8))); f = (np.abs(((X / 28) % 1) - .5) + np.abs(((Y / 28) % 1) - .5)); s.col(C(196, 160, 104), inn * st(.17, .12, f) * st(1.02, 1.04, dm)); s.col(C(60, 78, 66), inn * st(.17, .12, f) * st(.72, .74, dm) * st(.92, .9, dm)); worn = st(.6, .95, s.g[s.sl]); s.col(C(150, 122, 96), worn * .38); woven(0, 2); fr = st(7, 6, np.minimum(X, 384 - X)); s.up(.3 + .3 * (.5 + .5 * np.sin(Y * 1.6)), fr)
    s.at(B['ryijy']); d = s.box(0, 0, 256, 256); s.up(.5); s.col(C(62, 66, 58)); X, Y = s.X, s.Y; [s.col(C(*c), st(a - .4, a + .4, d) * st(b + .4, b - .4, d)) for a, b, c in ((0, 10, (34, 34, 38)), (10, 28, (156, 116, 60)), (28, 34, (120, 40, 36)), (34, 38, (206, 190, 152)))]; m = st(38, 39, d); u, v = np.abs(((X / 45.0) % 1) - .5), np.abs(((Y / 45.0) % 1) - .5); s.col(C(122, 42, 38), m * st(.36, .33, u + v)); s.col(C(206, 184, 138), m * st(.22, .19, u + v)); s.col(C(40, 52, 70), m * st(.11, .08, u + v)); z = np.abs(((X / 16) % 1) - .5) * 14; s.col(C(48, 40, 40), st(1.6, .8, np.abs(np.minimum.reduce([Y, 256 - Y]) - 14 - z * .8)) * .9); s.add(.28 * s.f[s.sl]); woven(0, 3); s.c[s.sl] *= (.7 + .5 * s.f[s.sl])[..., None]
    s.at(B['curtain']); s.col(C(216, 206, 182), a=.5); s.up(.5); X, Y = s.X, s.Y; w = tw(.5); s.c[s.sl] *= (.92 + .08 * w)[..., None]
    for i in range(5):
        for j in range(6): x, y = i * 48 + (j % 2) * 24, j * 43 + 20; r = np.hypot(X - x, Y - y); a = np.arctan2(Y - y, X - x); s.col(C(176, 92, 80), st(.8, -.8, r - 7 - 2.6 * np.cos(a * 5)) * .85, 0.); s.col(C(214, 172, 96), st(3, 2, r), 0.); s.col(C(96, 116, 84), st(1.4, .6, np.abs(X - x - 3 * np.sin((Y - y) * .2))) * st(6, 8, Y - y) * st(24, 22, Y - y), 0.)
    d = 256 - Y; q = lace(d, 7.); s.col(C(96, 84, 70), q * .85, 0.); s.col(C(176, 92, 80), st(1.2, .5, np.abs(d - 28)))
    s.at(B['pleat']); q = .5 + .5 * np.cos(s.X * 6.283 / 8); d = 176 - s.Y; s.col(mix(np.broadcast_to(C(196, 92, 62), (*s.X.shape, 3)), C(255, 196, 120), .25 + .6 * st(150, 40, d)) * (.88 + .14 * q)[..., None], a=.6); s.up(.3 + .1 * q); fr = st(34, 33, d); s.col(C(214, 170, 96) * (.72 + .3 * (.5 + .5 * np.cos(s.X * 6.283 / 4)))[..., None], fr, 0.); s.up(.3 + .15 * (.5 + .5 * np.cos(s.X * 6.283 / 4)), fr); s.prof(np.minimum(d - 32, 40 - d), [(0, .5), (4, .95)]); s.prof(np.minimum(s.Y, 7 - s.Y), [(0, .5), (3, .9)])
    # cash register, kitchen range, mirror, press, typewriter, shelf of china
    s.at(B['register']); s.col(C(168, 146, 104) * (.7 + .45 * s.f[s.sl])[..., None], a=0.); s.up(.5); d = s.box(1, 1, 191, 191, 4); s.prof(d, [(0, .1), (4, .7), (8, .5), (900, .55)]); d = s.box(24, 12, 168, 46, 4); s.col(C(26, 26, 26), st(-.4, .4, d)); s.prof(d, [(0, .75), (4, .3), (99, .3)]); s.col(C(236, 232, 214), np.maximum(st(-.4, .4, s.box(60, 18, 90, 40)), st(-.4, .4, s.box(100, 18, 130, 40)))); s.col(C(20, 20, 20), np.maximum(s.text(75, 29, '12', F(G, 17)), s.text(115, 29, '50', F(G, 17)))); s.scroll(96, 66, 40, w=5)
    for i in range(9):
        for j in range(4): x, y = 26 + i * 17.5, 90 + j * 16; d = s.ring(x, y, 6.2); s.col(C(232, 226, 208) if (i % 5) else C(150, 40, 36), st(-.4, .4, d)); s.prof(d, [(0, .4), (2, .95), (6, .9)]); s.col(C(30, 28, 26), s.text(x, y, str((i * 3 + j) % 10), F(G, 8)))
    d = s.box(12, 152, 180, 184, 2); s.prof(d, [(0, .15), (3, .7), (900, .7)]); s.scroll(96, 168, 30, w=6); s.knob(40, 168, 5); s.knob(152, 168, 5)
    s.at(B['hella']); s.col(C(214, 208, 192) * (.9 + .1 * s.g[s.sl])[..., None], a=1.); s.up(.5); g = np.minimum.reduce([s.X % 48, 48 - s.X % 48, s.Y % 48, 48 - s.Y % 48]); s.up(np.interp(g, [0, 1, 3, 99], [.2, .3, .55, .57])); s.col(C(96, 86, 74), st(1.4, .6, g), 0.); d = s.box(18, 0, 270, 156); m = st(-.5, .5, d); s.col(C(46, 45, 45) * (.8 + .4 * s.f[s.sl])[..., None], m, 0.); s.up(.6, m)
    for x0, y0, x1, y1 in ((28, 24, 106, 84), (28, 96, 106, 142), (120, 24, 260, 142)): d = s.box(x0, y0, x1, y1, 3); s.prof(d, [(0, .3), (3, .85), (8, .88), (11, .6), (900, .64)]); s.scroll((x0 + x1) / 2, (y0 + y1) / 2 + 2, min(x1 - x0, 96) * .5, w=5); s.knob(x1 - 10, (y0 + y1) / 2, 4)
    s.prof(s.box(10, 6, 278, 14, 4), [(0, .6), (4, 1.)]); s.col(C(200, 158, 84), st(-.5, .5, s.box(10, 6, 278, 14, 4)), 0.); s.col(C(230, 110, 40), st(-.5, .5, s.box(52, 118, 82, 122, 2)) * .9)
    s.at(B['mirror']); d = s.arch(0, 0, 96, 192, 20); s.col(C(196, 152, 78) * (.7 + .5 * s.f[s.sl])[..., None], a=0.); s.up(.3); s.prof(d, [(0, .4), (4, .95), (8, .6), (10, .8), (12, .4), (99, .4)]); gl = mix(C(150, 158, 160), C(74, 78, 78), np.clip(s.Y / 180, 0, 1)); gl = mix(gl, C(226, 226, 216), np.exp(-((s.X - 70 + s.Y * .4) / 13) ** 2) * .5); gl = mix(gl, C(52, 48, 44), st(.75, 1, s.f[s.sl]) * .5); s.col(gl, st(11, 12, d))
    s.at(B['press']); s.col(C(40, 58, 48) * (.8 + .3 * s.f[s.sl])[..., None], a=0.); s.up(.5); d = s.box(1, 1, 255, 159, 6); s.prof(d, [(0, .2), (4, .75), (10, .78), (12, .5), (900, .5)]); s.col(C(206, 166, 86), st(1.1, .5, np.abs(d - 16)))
    for cx, cy, r, t in ((78, 92, 44, 30), (156, 70, 28, 20), (204, 108, 32, 22)): R = np.hypot(s.X - cx, s.Y - cy); a = np.arctan2(s.Y - cy, s.X - cx); e = r - R + 3 * np.sign(np.cos(a * t)); m = st(-.5, .5, e); s.col(C(94, 92, 90) * (.7 + .5 * s.f[s.sl])[..., None], m); s.up(np.interp(r - R, [-4, 0, 6, 7, r - 12, r - 11, r], [.75, .8, .8, .55, .55, .9, .95]), m); sp = m * st(6, 7, r - R) * st(r - 11, r - 12, r - R) * st(.1, .25, np.abs(np.cos(a * 2.5))); s.col(C(20, 24, 22), sp); s.up(.15, sp); s.col(C(190, 150, 80), st(-.5, .5, 5 - R)); s.col(C(24, 20, 18), m * st(.55, .9, s.g[s.sl]) * .5)
    d = s.box(94, 124, 176, 148, 3); s.col(C(200, 160, 84), st(-.5, .5, d)); s.prof(d, [(0, .55), (3, .8), (99, .8)]); s.col(C(40, 26, 18), s.text(135, 136, 'KONEPAJA', F(G, 13)))
    s.at(B['typer']); s.col(C(30, 30, 32) * (.8 + .4 * s.f[s.sl])[..., None], a=0.); s.up(.5); d = s.box(6, 6, 186, 34, 5); s.col(C(200, 194, 180), st(-.5, .5, d)); s.prof(d, [(0, .4), (4, .8), (14, 1.)]); [s.col(C(110, 106, 100), st(.7, .3, np.abs(s.Y - y)) * st(-.5, .5, s.box(40, 6, 152, 34)) * .7) for y in (13, 19, 25)]; d = s.box(20, 42, 172, 82, 8); s.prof(d, [(0, .3), (5, .75), (99, .8)]); s.col(C(206, 168, 88), s.text(96, 62, 'Kannas', F(G, 17)))
    for j in range(4):
        for i in range(10): d = s.ring(18 + i * 16.4 + j * 3.5, 96 + j * 16, 5.8); s.col(C(214, 208, 190), st(-.4, .4, d)); s.prof(d, [(0, .2), (1.6, .95), (3, .75), (6, .75)]); s.col(C(24, 22, 22), s.text(18 + i * 16.4 + j * 3.5, 96 + j * 16, 'QWERTYUIOPASDFGHJKLÖZXCVBNM,.Ä-1234567890'[(j * 10 + i) % 41], F('arialbd.ttf', 7)))
    s.at(B['china']); s.col(C(66, 48, 36), a=0.); s.up(.1); x = 6
    while x < 420:
        k = int(s.r.integers(0, 5)); c = [C(228, 224, 212), C(146, 172, 188), C(196, 140, 86), C(206, 196, 168), C(120, 140, 110)][int(s.r.integers(0, 5))]; w = [46, 26, 30, 24, 34][k]; hh = [46, 24, 44, 58, 36][k]; d = s.ring(x + w / 2, 96 - w / 2, w / 2) if k == 0 else s.box(x, 95 - hh, x + w, 95, [0, 6, 3, 9, 12][k]); m = st(-.4, .4, d); s.col(c * (1.05 - .4 * np.clip(np.abs((s.X - x - w * .4) / w), 0, 1))[..., None], m); s.prof(d, [(0, .2), (6, .7), (99, .8)] if k else [(0, .3), (3, .7), (9, .5), (99, .55)])
        if k == 0: s.col(C(60, 88, 134), m * st(1.2, .5, np.abs(d - 5)))
        elif k == 3: s.col(C(110, 74, 46), st(-.4, .4, s.box(x + 4, 31, x + w - 4, 38, 2))); s.col(C(232, 226, 206), st(-.4, .4, s.box(x + 3, 60, x + w - 3, 80)))
        else: s.col(C(176, 66, 56), m * st(1.4, .6, np.abs(s.Y - 95 + hh * .55)))
        x += w + int(s.r.integers(2, 8))
    def heap(r, cols, rad, n, sq=1.0, seed=0, extra=None):
        """Fruit or the like, heaped in a box and seen from above."""
        s.at(B[r]); q = np.random.default_rng(seed); s.a[s.sl] = 0.; Z = np.zeros(s.X.shape); c = np.zeros((*s.X.shape, 3)) + C(30, 22, 16)
        for k in range(n):
            x, y, a, R = q.uniform(0, 64), q.uniform(0, 64), q.uniform(0, 3.14), rad * q.uniform(.85, 1.12); dx, dy = s.X - x, s.Y - y; u, v = (dx * math.cos(a) + dy * math.sin(a)) / R, (dy * math.cos(a) - dx * math.sin(a)) / (R * sq); d = u * u + v * v; z = k / n * .55 + .45 * np.sqrt(np.clip(1 - d, 0, 1)); m = (d < 1) & (z > Z); col = C(*cols[int(q.integers(0, len(cols)))]) * q.uniform(.85, 1.1); w = np.broadcast_to(col, c.shape).copy()
            if extra == 'leaf': w = mix(w, C(196, 206, 150), st(.12, .02, np.abs(np.sin(np.arctan2(v, u) * 3.5)) * np.sqrt(d + .01)) * .8)
            if extra == 'blush': w = mix(w, C(214, 176, 74), st(.3, 1.0, u * .7 + .5 * s.f[s.sl]) * .7); w = mix(w, C(50, 32, 20), st(.03, .01, d))
            if extra == 'skin': w = w * (.8 + .4 * np.abs(np.sin(v * 7)))[..., None]
            if extra == 'scales': w = mix(w, C(66, 78, 88), st(.0, .5, v)); w = w * (.85 + .3 * (.5 + .5 * np.sin(u * 40) * np.sin(v * 14)))[..., None]; w = mix(w, C(16, 16, 18), st(.012, .006, (u - .78) ** 2 + (v / 2.4 + .05) ** 2))
            c[m] = (w * (.45 + .6 * np.sqrt(np.clip(1 - d, 0, 1)))[..., None])[m]; Z = np.where(m, z, Z)
        s.col(c); s.up(Z)
    heap('apple', [(178, 44, 36), (190, 70, 40), (150, 36, 32)], 7, 90, 1, 3, 'blush'); heap('potato', [(160, 126, 82), (142, 108, 68), (176, 142, 96)], 7.5, 90, .74, 4); heap('cabbage', [(112, 146, 84), (130, 160, 98)], 14, 26, 1, 5, 'leaf'); heap('onion', [(176, 112, 54), (160, 92, 46), (196, 140, 74)], 6.5, 100, .95, 6, 'skin'); heap('egg', [(226, 206, 178), (214, 184, 148), (236, 226, 206)], 6, 110, .76, 7); heap('fish', [(168, 178, 184), (148, 160, 168)], 19, 34, .2, 8, 'scales')
    # film projector: the lid of a film drum, the lamp house and the works behind their little window
    def enamel(r): s.at(B[r]); s.col(C(128, 142, 128) * (.84 + .22 * s.f[s.sl])[..., None], a=0.); s.up(.5 + .05 * s.g[s.sl])
    BR, DK = C(214, 172, 92), C(26, 20, 18)
    enamel('drum'); R = np.hypot(s.X - 48, s.Y - 48); a = np.arctan2(s.Y - 48, s.X - 48); d = 46 - R; s.prof(d, [(0, .3), (2, .85), (5, .9), (7, .58), (46, .66)]); s.col(BR, st(1.2, .5, np.abs(d - 9)))
    w = np.abs(((a / 6.283 * 5 + .25) % 1) - .5) * 6.283 / 5 * R; h = np.minimum(np.minimum(33 - R, R - 13), .5 * 6.283 / 5 * R - 4.5 - w); m = st(-.6, .6, h); s.col(DK * (1 + .9 * st(.55, .75, .5 + .5 * np.sin(R * 2.4)))[..., None], m); s.prof(h, [(0, .6), (1.5, .85), (3, .22), (20, .22)]); s.knob(48, 48, 7)
    enamel('lamph'); s.prof(s.box(1, 1, 95, 95, 5), [(0, .25), (2.5, .8), (5, .84), (7, .5), (60, .5)]); s.prof(s.box(11, 10, 85, 74, 4), [(0, .5), (1, .25), (2, .25), (4, .7), (60, .72)])
    for i in range(5): d = s.box(20, 17 + i * 6, 76, 20.4 + i * 6, 1.6); s.col(DK, st(-.4, .5, d)); s.prof(d, [(0, .9), (1.2, .2), (3, .2)])
    d = s.ring(38, 60, 9); s.col(BR, st(-.4, .4, d)); s.prof(d, [(0, .6), (2, .95), (3.4, .6), (9, .7)]); s.col(mix(np.broadcast_to(C(150, 54, 20), (*s.X.shape, 3)), C(255, 176, 80), st(6, 0, np.hypot(s.X - 36, s.Y - 58))), st(-.4, .4, d - 3)); s.pull(66, 58, 16); d = s.box(24, 79, 72, 90, 2); s.col(BR, st(-.4, .4, d)); s.prof(d, [(0, .5), (1.6, .8), (20, .8)]); s.col(DK, s.text(48, 84.5, '35 mm', F('arialbd.ttf', 9)))
    enamel('mech'); s.prof(s.box(1, 1, 63, 95, 5), [(0, .25), (2.5, .8), (5, .84), (7, .5), (60, .5)]); d = s.box(10, 9, 54, 56, 4); s.col(BR, st(-.4, .4, d)); s.prof(d, [(0, .5), (1.5, .9), (3.2, .9), (4, .4), (60, .4)]); s.col(DK * 1.2, st(-.3, .3, d - 3.6)); f = s.draw(lambda q: s.line(q, [(32, 11), (32, 17), (24, 22), (24, 28), (34, 33), (34, 40), (26, 46), (32, 54)], 3.4), .3); s.col(C(150, 104, 58), f * st(-.2, .4, d - 3.6))
    for x, y, r in ((28, 20, 4.6), (30, 32, 5.4), (30, 46, 4.6)): d = s.ring(x, y, r); s.col(C(196, 198, 194), st(-.4, .4, d)); s.prof(d, [(0, .4), (1.4, .85), (9, .7)]); s.col(DK, st(-.3, .3, s.ring(x, y, 1.5)))
    [s.knob(x, 66, 3.6) for x in (18, 32, 46)]; d = s.ring(32, 82, 8); s.col(BR, st(-.4, .4, np.minimum(d, 3 - d))); s.prof(np.minimum(d, 3 - d), [(0, .5), (1.4, .95)]); s.knob(32, 82, 2.6)
    s.save('koti')
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as ex: [f.result() for f in [ex.submit(globals()[k]) for k in sys.argv[1:] or ['kaluste', 'koti']]]
