"""Pictures for the warehouse on the Suzhou Creek: marble with veins, and one sheet of signs. All writing is drawn from our own strokes (src/render/strokes.json), no font is used.
python3 tools/gen/shanghai.py [marmori shkyltit]"""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures import *
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
T = lambda a: a[..., None]; G = lambda a, s: ndi.gaussian_filter(a, s, mode='wrap')
N = 1024; ST = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src', 'render', 'strokes.json'), encoding='utf8'))
def marmori():
    """White marble: cloudy, with grey veins that run one way, break off and cross."""
    n = 512; f = lambda s, lo, a=2.0, **k: norm01(fnoise(n, a, s, lo=lo, **k)); big, mid, fine = f(701, 2), f(702, 5), f(703, 30, 1.0); y, x = np.mgrid[0:n, 0:n] / n; w1, w2 = norm01(G(f(704, 2), 5)) - .5, norm01(G(f(705, 3), 4)) - .5; big = norm01(G(big, 6)); mid = norm01(G(mid, 2.2)); s6 = norm01(G(f(706, 3), 6))
    vein = lambda ph, p, sh: np.clip(1 - np.abs(((ph % 1) - .5) * 2) / sh, 0, 1) ** p; a = vein(x * 2 + y * 3 + w1 * .62 + (mid - .5) * .10, 1.5, .11) * smooth(.35, .7, big); b = vein(x * 5 - y * 2 + w2 * .8 + (mid - .5) * .12, 1.4, .08) * smooth(.5, .8, s6) * .6; c = vein(x * 1 + y * 2 + w1 * .9, 1.2, .5) * .3
    v = np.clip(a + b + c, 0, 1); col = mix(C(226, 223, 214), C(204, 203, 198), T(big * .6 + mid * .4)); col = mix(col, C(104, 108, 112), T(v * .85)) * T(.95 + .08 * fine); save('marmori', col); nrm('marmori', fine * .25 + v * -.3, .5)
RECT = {}
def shkyltit():
    S = 2; im = Image.new('RGB', (N * S, N * S), (120, 112, 100)); d = ImageDraw.Draw(im); r = np.random.default_rng(1937)
    def box(x0, y0, x1, y1, col, line=None, w=0, i=0): d.rectangle([(x0 + i) * S, (y0 + i) * S, (x1 - i) * S - 1, (y1 - i) * S - 1], col, line, w * S)
    def brush(key, x, y, s, col, fat=.115, dry=True):
        """One sign in a box of s dots: every stroke set down heavily, drawn out thinner."""
        for p in ST[key]:
            pts = [(p[i], p[i + 1]) for i in range(0, len(p), 2)]; L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; tot = sum(L) or 1; run = 0; soft = key.isascii()
            for (a, b), l in zip(zip(pts, pts[1:]), L):
                n = max(2, int(l / 10 * s * S / 1.2))
                for i in range(n + 1): t = i / n; u = (run + l * t) / tot; R = s * S * fat * (.5 if soft else (.62 - .30 * u + .10 * math.exp(-((u - 1) / .06) ** 2) + .10 * math.exp(-(u / .07) ** 2))); cx, cy = x * S + (a[0] + (b[0] - a[0]) * t) / 10 * s * S, y * S + (a[1] + (b[1] - a[1]) * t) / 10 * s * S; d.ellipse([cx - R, cy - R * (1 if soft else .86), cx + R, cy + R * (1 if soft else .86)], col)
                run += l
    def across(txt, x0, x1, y, s, col, fat=.115, back=True): t = txt[::-1] if back else txt; st = (x1 - x0) / len(t); [brush(c, x0 + st * (i + .5) - s / 2, y, s, col, fat) for i, c in enumerate(t)]
    def latin(txt, xm, y, s, col, fat=.17): st = s * .86; x0 = xm - st * len(txt) / 2; [brush(c, x0 + i * st + st * .5 - s * .4, y, s, col, fat) for i, c in enumerate(txt) if c != ' ']
    def down(txt, xm, y0, y1, s, col, fat=.115): st = (y1 - y0) / len(txt); [brush(c, xm - s / 2, y0 + st * (i + .5) - s / 2, s, col, fat) for i, c in enumerate(txt)]
    # names over the lane gates, cut into stone, read from the right
    for i, txt in enumerate(('平安里', '天福里', '春花里')): x = [0, 341, 682][i]; box(x, 0, x + 342, 160, (150, 146, 136)); box(x, 0, x + 342, 160, (168, 164, 152), (104, 100, 92), 4, 10); box(x, 0, x + 342, 160, None, (126, 122, 112), 2, 20); across(txt, x + 30, x + 312, 33, 96, (112, 106, 96)); across(txt, x + 28, x + 310, 30, 96, (96, 34, 26))
    # boards over shops: black and gold, red and cream
    box(0, 160, 512, 256, (24, 22, 24), (148, 112, 56), 4, 5); across('大上海旅店', 26, 486, 172, 72, (206, 162, 82)); box(512, 160, 1024, 256, (112, 34, 26), (214, 186, 130), 3, 6); across('天福米店', 548, 988, 171, 74, (232, 214, 170))
    # hanging signs
    for i, (txt, bg, fg) in enumerate((('茶', (222, 210, 178), (44, 32, 26)), ('大酒店', (134, 30, 24), (238, 212, 142)), ('米店', (34, 58, 84), (232, 226, 206)), ('花布店', (30, 74, 62), (240, 204, 118)), ('平安倉庫', (218, 206, 178), (140, 34, 26)), ('金月', (26, 24, 28), (220, 170, 82)), ('福', (150, 34, 26), (30, 22, 20)), ('春茶', (70, 44, 32), (226, 190, 118)))): x = i * 128; box(x, 256, x + 128, 640, bg); box(x, 256, x + 128, 640, None, fg, 3, 7); k = len(txt); s = {1: 108, 2: 104, 3: 100, 4: 86}[k]; down(txt, x + 64, 266 + (384 - 20 - k * s * 1.12) / 2, 256 + 374 - (384 - 20 - k * s * 1.12) / 2, s, fg)
    # enamel plates
    box(0, 640, 256, 768, (32, 56, 102), (226, 224, 214), 5, 6); latin('GODOWN', 128, 660, 40, (230, 228, 218)); latin('4', 128, 706, 50, (230, 228, 218)); box(256, 640, 512, 768, (224, 220, 206), (32, 56, 102), 5, 6); across('大倉庫', 276, 492, 654, 58, (32, 56, 102)); latin('CREEK ROAD', 384, 726, 25, (32, 56, 102)); box(512, 640, 768, 768, (222, 214, 196), (160, 34, 26), 5, 6); latin('NO LANDING', 640, 660, 26, (160, 34, 26)); across('平安', 560, 720, 690, 62, (160, 34, 26)); box(768, 640, 1024, 768, (28, 26, 28), (196, 152, 76), 4, 6); latin('SILK', 896, 674, 58, (212, 168, 86))
    # posters: a moon over the water, tea, a fan
    for i, (bg, lo, key, fg, txt) in enumerate((((34, 52, 98), (18, 28, 56), '*moon', (238, 214, 140), '中天月'), ((196, 120, 60), (150, 62, 40), '*kettle', (60, 26, 22), '春茶'), ((44, 110, 104), (24, 62, 66), '*fan', (236, 196, 176), '金花'))):
        x = i * 256; [d.line([(x * S, y), ((x + 256) * S, y)], tuple(int(a + (b - a) * (y / S - 768) / 256) for a, b in zip(bg, lo))) for y in range(768 * S, 1024 * S)]; brush(key, x + 58, 782, 140, fg, .05 if i != 1 else .07); box(x, 960, x + 256, 1024, (224, 210, 176)); across(txt, x + 20, x + 236, 968, 50, (150, 34, 26)); box(x, 768, x + 256, 1024, None, (226, 216, 190), 6, 2)
    # wall of small steel doors in the vault
    for a in range(5):
        for b in range(8): x0, y0 = 768 + b * 32, 768 + a * 51.2; g = int(96 + 22 * r.random()); box(x0, y0, x0 + 32, y0 + 51, (g, g + 3, g + 4)); box(x0, y0, x0 + 32, y0 + 51, None, (46, 48, 50), 1, 1); d.ellipse([(x0 + 13) * S, (y0 + 30) * S, (x0 + 19) * S, (y0 + 36) * S], (176, 142, 74)); box(x0 + 9, y0 + 9, x0 + 23, y0 + 16, (176, 142, 74))
    a = np.asarray(im.resize((N, N), Image.LANCZOS), float) / 255; g = norm01(fnoise(N, 1.8, 711, lo=4)); f = norm01(fnoise(N, 1.2, 712, lo=24)); s = norm01(fnoise(N, 1.6, 713, ax=.25, ay=1.6, lo=8)); a *= T(.78 + .28 * g); worn = smooth(.70, .84, f * .5 + g * .3 + s * .35); a = mix(a, C(126, 114, 98) * T(.7 + .5 * f), T(worn * .65)); save('shkyltit', a); lum = a.mean(-1); nrm('shkyltit', (G(lum, 1.6) * 1.4 - G(worn, 1.2) * .5)[::2, ::2], .8)
if __name__ == '__main__':
    F = dict(marmori=marmori, shkyltit=shkyltit)
    for q in sys.argv[1:] or F: F[q]()
