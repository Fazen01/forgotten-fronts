"""Pictures of the Shanghai map: neon letters, painted shop signs, posters, lit windows. Run: python tools/gen/shanghai.py [names]
The characters are drawn from the outlines of a font that is installed on the machine; only the finished picture goes into the game."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures import *
from PIL import Image, ImageDraw, ImageFont
n = 1024
CJK = next(p for p in ('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', 'C:/Windows/Fonts/msjhbd.ttc') if os.path.exists(p)); LAT = next(p for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', 'C:/Windows/Fonts/arialbd.ttf') if os.path.exists(p))
F = lambda z, f=CJK: ImageFont.truetype(f, z)
G = lambda a, s: ndi.gaussian_filter(a, s)
def thin(m):
    """Skeleton of a drawing (Zhang and Suen): one line in the middle of every stroke, as glass tubes run."""
    a = np.pad(m.astype(np.uint8), 1)
    while True:
        gone = 0
        for k in (0, 1):
            P = [np.roll(a, s, (0, 1)) for s in ((1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1))]; B = sum(p.astype(int) for p in P); A = sum(((P[i] == 0) & (P[(i + 1) % 8] == 1)).astype(int) for i in range(8)); c = (P[0] * P[2] * P[4] == 0) & (P[2] * P[4] * P[6] == 0) if k == 0 else (P[0] * P[2] * P[6] == 0) & (P[0] * P[4] * P[6] == 0); d = (a == 1) & (B >= 2) & (B <= 6) & (A == 1) & c; a[d] = 0; gone += d.sum()
        if not gone: return a[1:-1, 1:-1].astype(bool)
# ------------------------------------------------------------------ neon: place on the picture (x0, y0, x1, y1), text, colour. The same list stands in tools/blender/shanghai.py
RED, PINK, BLUE, TEAL, GREEN, GOLD, WHITE, VIO = (255, 58, 34), (255, 84, 150), (70, 130, 255), (60, 225, 235), (70, 255, 130), (255, 176, 60), (255, 226, 190), (176, 96, 255)
DOWN = [('茶樓', GREEN, RED), ('綢緞莊', PINK, BLUE), ('大藥房', TEAL, GREEN), ('照相館', GOLD, RED), ('大酒家', RED, GOLD), ('旅館', BLUE, PINK), ('書局', WHITE, TEAL), ('鐘錶行', VIO, GOLD)]
ACROSS = [('東方大戲院', RED, GOLD), ('ORIENT', PINK, BLUE), ('百福飯店', TEAL, VIO), ('福隆綢莊', GOLD, RED), ('CAFÉ', RED, WHITE), ('HOTEL', BLUE, TEAL), ('南北貨', GREEN, GOLD), ('糕餅', PINK, WHITE)]
def tube(im, mask, col, w=2.6, halo=11, k=1.0):
    d = ndi.distance_transform_edt(~mask); core = smooth(w + 1.0, w - .8, d); glow = np.exp(-(d / halo) ** 1.15) * .55 * k; hot = smooth(w * .75, 0, d) * .55; c = np.array(col, float) / 255; im += (glow * (1 - core))[..., None] * c * .8; im[:] = np.where(core[..., None] > .02, im * (1 - core[..., None]) + core[..., None] * (c * (1 - hot[..., None]) + hot[..., None]), im)
def glyphs(size, items):
    """items: (text, middle x, y, height, font) -> skeleton of everything together."""
    im = Image.new('L', size, 0); d = ImageDraw.Draw(im); [d.text((x, y), t, font=F(z, f), fill=255, anchor='mm') for t, x, y, z, f in items]; return thin(np.asarray(im) > 110)
def sh_neon():
    a = np.zeros((n, n, 3)); q = norm01(fnoise(n, 1.2, 5, lo=20)); a += (np.array([20, 22, 30]) / 255) * (.7 + .5 * q[..., None])
    def field(x0, y0, x1, y1, items, col, rim):
        w, h = x1 - x0, y1 - y0; p = np.zeros((h, w, 3)); p += a[y0:y1, x0:x1]; r = Image.new('L', (w, h), 0); d = ImageDraw.Draw(r); d.rounded_rectangle([9, 9, w - 10, h - 10], 14, outline=255, width=1); tube(p, np.asarray(r) > 0, rim, 2.0, 8, .8); tube(p, glyphs((w, h), items), col, 2.7 if h > w else 3.2, 12); d = ImageDraw.Draw(m := Image.new('L', (w, h), 0)); d.rectangle([0, 0, w - 1, h - 1], outline=255, width=3); p[np.asarray(m) > 0] = (.10, .10, .11); a[y0:y1, x0:x1] = p
    for i, (t, c, r) in enumerate(DOWN): k = len(t); z = 96 if k < 3 else 88; field(i * 128, 0, i * 128 + 128, 384, [(ch, 64, 192 + (j - (k - 1) / 2) * (112 if k > 2 else 140), z, CJK) for j, ch in enumerate(t)], c, r)
    for i, (t, c, r) in enumerate(ACROSS): x, y = (i % 2) * 512, 384 + (i // 2) * 128; lat = t.isascii() or 'É' in t; k = len(t); s = 512 / (k + .4) if not lat else 460 / k; field(x, y, x + 512, y + 128, [(ch, x_, 64, 92 if not lat else 96, CJK if not lat else LAT) for j, ch in enumerate(t) for x_ in (256 + (j - (k - 1) / 2) * min(s, 112),)], c, r)
    # small pictures, 128 each: cup, fish, arrow, star of rays, fan, flower, clock, lantern
    y = 896
    def small(i, draw, col, col2=None):
        x = i * 128; p = a[y:y + 128, x:x + 128].copy()
        for k, c in enumerate((col, col2)):
            if c is None: continue
            im = Image.new('L', (128, 128), 0); draw(ImageDraw.Draw(im), k); tube(p, np.asarray(im) > 0, c, 2.6, 11)
        a[y:y + 128, x:x + 128] = p
    L = lambda d, P: d.line(P, 255, 1)
    small(0, lambda d, k: (L(d, [(30, 58), (36, 96), (78, 96), (84, 58), (30, 58)]), d.arc([76, 62, 104, 88], -90, 90, 255)) if k == 0 else [L(d, [(x + 5 * math.sin(t * .7), 48 - t * 3.2) for t in range(10)]) for x in (44, 58, 72)], GOLD, WHITE)
    small(1, lambda d, k: (d.arc([18, 30, 96, 100], 200, 340, 255), d.arc([18, 30, 96, 100], 20, 160, 255), L(d, [(92, 54), (114, 40), (108, 65), (114, 90), (92, 76)])) if k == 0 else (d.ellipse([32, 56, 38, 62], outline=255), d.arc([40, 50, 58, 80], -70, 70, 255), d.arc([56, 50, 74, 80], -70, 70, 255)), TEAL, RED)
    small(2, lambda d, k: L(d, [(18, 50), (70, 50), (70, 30), (110, 64), (70, 98), (70, 78), (18, 78), (18, 50)]) if k == 0 else L(d, [(30, 64), (92, 64)]), RED, GOLD)
    small(3, lambda d, k: [L(d, [(64 + (18 if k == 0 else 30) * math.cos(t), 64 + (18 if k == 0 else 30) * math.sin(t)), (64 + (52 if k == 0 else 44) * math.cos(t), 64 + (52 if k == 0 else 44) * math.sin(t))]) for t in np.arange(k * .2618, 6.28, .5236)], GOLD, PINK)
    small(4, lambda d, k: (d.arc([10, 24, 118, 132], 200, 340, 255), L(d, [(13, 60), (64, 104), (115, 60)])) if k == 0 else [L(d, [(64, 104), (64 + 50 * math.cos(t), 78 + 50 * math.sin(t))]) for t in np.radians((225, 247, 270, 293, 315))], PINK, VIO)
    small(5, lambda d, k: [d.ellipse([64 + 24 * math.cos(t) - 17, 64 + 24 * math.sin(t) - 17, 64 + 24 * math.cos(t) + 17, 64 + 24 * math.sin(t) + 17], outline=255) for t in np.arange(-1.57, 4.7, 1.2566)] if k == 0 else d.ellipse([54, 54, 74, 74], outline=255), PINK, GOLD)
    small(6, lambda d, k: (d.ellipse([16, 16, 112, 112], outline=255), [L(d, [(64 + 38 * math.sin(t), 64 - 38 * math.cos(t)), (64 + 45 * math.sin(t), 64 - 45 * math.cos(t))]) for t in np.arange(0, 6.28, .5236)]) if k == 0 else (L(d, [(64, 64), (64, 34)]), L(d, [(64, 64), (86, 76)])), WHITE, RED)
    small(7, lambda d, k: (d.ellipse([28, 34, 100, 92], outline=255), d.ellipse([48, 34, 80, 92], outline=255), L(d, [(48, 32), (80, 32)]), L(d, [(48, 94), (80, 94)])) if k == 0 else [L(d, [(64 + s, 98), (64 + s, 118)]) for s in (-8, 0, 8)], RED, GOLD)
    save('sh_neon', np.clip(a, 0, 1)); nrm('sh_neon', G(q, 1) * .3, .5)
def sh_signs():
    im = Image.new('RGB', (n, n), (120, 112, 100)); d = ImageDraw.Draw(im); r = np.random.default_rng(37)
    def text(x, y, s, z, col, f=CJK, fat=0): d.text((x, y), s, font=F(z, f), fill=col, anchor='mm', stroke_width=fat, stroke_fill=col)
    def board(x, y, w, h, back, front, s, z, rim=None, fat=1, f=CJK, step=1.12):
        d.rectangle([x, y, x + w - 1, y + h - 1], back); d.rectangle([x + 5, y + 5, x + w - 6, y + h - 6], outline=rim or front, width=4); k = len(s)
        if f != CJK: text(x + w / 2, y + h / 2, s, z, front, f); return
        [text(x + w / 2 + ((j - (k - 1) / 2) * z * step if w >= h else 0), y + h / 2 + (0 if w >= h else (j - (k - 1) / 2) * z * step), c, z, front, f, fat) for j, c in enumerate(s)]
    gold, black, lac, cream, blue, green = (222, 178, 84), (26, 24, 26), (142, 30, 26), (232, 222, 196), (30, 62, 122), (28, 82, 66)
    # 0,0 eight boards over shop doors, 512 x 96
    for i, (s, b, c) in enumerate((('泰和茶莊', black, gold), ('天寶綢緞', lac, gold), ('同春藥鋪', black, gold), ('大成米行', cream, black), ('福滿樓菜館', lac, gold), ('新光照相', blue, cream), ('文華書局', green, cream), ('永利五金', cream, lac))): board((i % 2) * 512, (i // 2) * 96, 512, 96, b, c, s, 66)
    # 0,384 eight hanging boards, 64 x 256
    for i, (s, b, c) in enumerate((('當', lac, gold), ('名茶上市', green, cream), ('綢布呢絨', lac, gold), ('參茸丸散', black, gold), ('正宗老酒', black, cream), ('鐘表眼鏡', blue, cream), ('南北雜貨', cream, lac), ('大減價', (206, 60, 34), cream))): board(i * 64, 384, 64, 256, b, c, s, 48 if len(s) > 1 else 56, step=1.14)
    # 512,384 enamel plates of the streets, 256 x 64 | tram plates 64 x 64
    for i, s in enumerate(('河 濱 路', '花 園 路', '虹 橋 街', '倉 庫 路')): board(512 + (i % 2) * 256, 384 + (i // 2) * 64, 256, 64, blue, cream, s, 40, step=.72)
    for i, s in enumerate(('3', '7', '12', '18', '站', '車', '←', '→')): board(512 + i * 64, 512, 64, 64, cream if i < 4 else green, lac if i < 4 else cream, s, 40, f=LAT if i < 4 else CJK)
    # 512,576 PORT 512 x 64: name on the warehouse
    board(512, 576, 512, 64, (196, 190, 176), (60, 56, 52), '大生糧食堆棧', 50, rim=(196, 190, 176), step=1.4)
    # 0,640 four posters of the cinema and four of shops, 128 x 192; all invented
    def poster(i, back, low, name, small, fig, ink=cream):
        x, y = i * 128, 640; 
        for k in range(192): t = k / 191; d.line([(x, y + k), (x + 127, y + k)], tuple(int(a * (1 - t) + b * t) for a, b in zip(back, low)))
        fig(x, y); text(x + 64, y + 24, name, 28, ink, fat=1); text(x + 64, y + 176, small, 14, ink); d.rectangle([x, y, x + 127, y + 191], outline=(214, 204, 180), width=4)
    lady = lambda c, h: (lambda x, y: (d.ellipse([x + 46, y + 58, x + 84, y + 104], (236, 204, 176)), d.pieslice([x + 40, y + 48, x + 90, y + 104], 180, 360, h), d.rectangle([x + 40, y + 74, x + 48, y + 98], h), d.rectangle([x + 82, y + 74, x + 90, y + 98], h), d.polygon([(x + 34, y + 160), (x + 48, y + 112), (x + 82, y + 112), (x + 96, y + 160)], c), d.rectangle([x + 58, y + 100, x + 72, y + 116], (228, 194, 166)), d.line([(x + 58, y + 92), (x + 72, y + 92)], (170, 40, 40), 3), d.line([(x + 54, y + 80), (x + 60, y + 80)], (30, 24, 24), 2), d.line([(x + 70, y + 80), (x + 76, y + 80)], (30, 24, 24), 2)))
    ship = lambda x, y: (d.ellipse([x + 70, y + 50, x + 108, y + 88], (250, 220, 150)), d.polygon([(x + 18, y + 128), (x + 110, y + 128), (x + 98, y + 150), (x + 30, y + 150)], (60, 36, 34)), d.polygon([(x + 62, y + 58), (x + 62, y + 124), (x + 24, y + 124)], (214, 96, 60)), d.polygon([(x + 68, y + 70), (x + 68, y + 124), (x + 100, y + 124)], (232, 150, 80)))
    bird = lambda x, y: (d.ellipse([x + 30, y + 54, x + 98, y + 122], (206, 60, 44)), [d.polygon([(x + 34 + q, y + 100 - q // 2), (x + 62 + q, y + 74 - q // 2), (x + 70 + q, y + 92 - q // 2)], (246, 240, 226)) for q in (0, 22)])
    cup = lambda x, y: (d.polygon([(x + 34, y + 90), (x + 94, y + 90), (x + 84, y + 134), (x + 44, y + 134)], (240, 236, 224)), d.ellipse([x + 34, y + 82, x + 94, y + 98], (150, 90, 40)), [d.arc([x + 48 + k * 12, y + 48, x + 60 + k * 12, y + 78], 90, 270, (240, 236, 224), 3) for k in range(3)])
    poster(0, (88, 26, 60), (208, 92, 70), '夜明珠', '今晚九時', lady((40, 60, 120), (26, 20, 24))); poster(1, (24, 60, 108), (120, 160, 170), '江上帆', '全部對白', ship); poster(2, (226, 178, 96), (160, 60, 44), '春歸燕', '即日開映', bird, (60, 24, 24)); poster(3, (30, 78, 80), (16, 34, 50), '茶花女', '星期六起', lady((180, 40, 60), (40, 24, 18)))
    poster(4, (34, 90, 60), (18, 50, 40), '龍井茶', '泰和茶莊', cup); poster(5, (210, 196, 160), (190, 150, 110), '牡丹皂', '潔白芬芳', lady((200, 90, 110), (30, 22, 24)), (110, 30, 40)); poster(6, (40, 66, 126), (90, 130, 180), '輪船票', '寧波天津', ship); poster(7, (190, 50, 40), (110, 24, 26), '明星鐘', '準時可靠', lambda x, y: (d.ellipse([x + 28, y + 56, x + 100, y + 128], (240, 234, 214), (60, 40, 30), 5), d.line([(x + 64, y + 92), (x + 64, y + 68)], (30, 24, 24), 5), d.line([(x + 64, y + 92), (x + 82, y + 100)], (30, 24, 24), 5)))
    # 0,832 slogan on a wall 512 x 96 | 512,832 newspaper wall 512 x 192 | 0,928 cloth over the street 512 x 96
    board(0, 832, 512, 96, (178, 170, 154), (40, 70, 126), '保衛大上海', 76, rim=(178, 170, 154)); board(0, 928, 512, 96, (214, 204, 180), (150, 30, 26), '一寸山河一寸血', 60)
    for i in range(4):
        x = 512 + i * 128; d.rectangle([x + 3, 835, x + 124, 1021], (212, 204, 182)); text(x + 64, 852, ('申聞報', '江海報', '晚報', '商務報')[i], 24, (30, 28, 28), fat=1)
        for c in range(9): [d.rectangle([x + 10 + c * 12, 872 + k * 6, x + 15 + c * 12, 875 + k * 6], (70, 66, 62)) for k in range(24) if r.random() < .86 and not (c in (1, 2, 3) and i == 1 and k < 12)]
        if i == 1: d.rectangle([x + 20, 872, x + 60, 942], (110, 106, 100))
    a = np.asarray(im, float) / 255; g = norm01(fnoise(n, 1.8, 61, lo=4)); f = norm01(fnoise(n, 1.2, 62, lo=24)); a = a * (.84 + .22 * g)[..., None]; worn = smooth(.80, .93, f * .6 + g * .4); a = a * (1 - worn[..., None] * .35) + worn[..., None] * .35 * np.array([.5, .46, .4]); save('sh_signs', np.clip(a, 0, 1)); nrm('sh_signs', G(f - worn, 1), .5)
def sh_panes():
    """Lit windows seen from outside: curtains, blinds, a lamp, a plant, a shelf. 4 x 4 pictures of 256."""
    r = np.random.default_rng(9); a = np.zeros((n, n, 3)); yy, xx = np.mgrid[0:256, 0:256] / 255.
    for k in range(16):
        i, j = k % 4, k // 4; warm = [(1.0, .74, .40), (1.0, .82, .54), (1.0, .66, .32), (.94, .86, .66)][k % 4]; lx, ly = r.uniform(.3, .7), r.uniform(.12, .3); L = .34 + .75 * np.exp(-((xx - lx) ** 2 + (yy - ly) ** 2) * 5); p = L[..., None] * np.array(warm)
        kind = k % 5
        if kind == 0: c = (xx < .26 + .06 * np.sin(yy * 5)) | (xx > .74 + .05 * np.sin(yy * 4 + 1)); fold = .55 + .3 * np.sin(xx * 95) ** 2; p = np.where(c[..., None], p * fold[..., None] * np.array([.95, .55, .42]), p)
        if kind == 1: b = yy < .52; p = np.where(b[..., None], p * (.62 + .1 * (np.sin(yy * 180) > 0))[..., None] * np.array([1, .86, .6]), p)
        if kind == 2: s = ((yy * 4) % 1 < .07); p = np.where(s[..., None], p * .25, p); q = ((np.sin(xx * 60 + np.floor(yy * 4) * 7) > .1) & ((yy * 4) % 1 > .35)); p = np.where(q[..., None], p * .38, p)
        if kind == 3: d = np.hypot((xx - .5) * 1.4, yy - 1.02); leaf = (d < .38 + .10 * np.sin(np.arctan2(yy - 1.02, xx - .5) * 13)); p = np.where(leaf[..., None], p * np.array([.12, .2, .1]), p)
        if kind == 4: fold = .6 + .28 * np.sin(xx * 70 + np.sin(yy * 3)) ** 2; p = p * fold[..., None]
        for t in (.5,): p = np.where((np.abs(xx - t) < .022)[..., None], .05, p)
        p = np.where(((np.abs(yy - .34) < .018) | (np.abs(yy - .67) < .012) | (xx < .035) | (xx > .965) | (yy < .03) | (yy > .97))[..., None], .05, p); a[j * 256:j * 256 + 256, i * 256:i * 256 + 256] = p
    save('sh_panes', np.clip(a, 0, 1)); nrm('sh_panes', np.zeros((n, n)), .1)
def far(name, cols, rows, lit, seed, wall, stone):
    """The front of a great house far away at dusk: most of it dark blue, some windows lit. Repeats sideways and upwards."""
    N = 512; r = np.random.default_rng(seed); a = np.ones((N, N, 3)) * np.array(wall); w, h = N / cols, N / rows; yy, xx = np.mgrid[0:N, 0:N] + .5; a *= (.86 + .2 * norm01(fnoise(N, 1.6, seed, lo=3)))[..., None]
    u, v = (xx / w) % 1, (yy / h) % 1; pier = (u < .10) | (u > .90); band = v > .88; a[pier] *= stone; a[band] *= stone * 1.12; a[(v > .97)] *= .5
    for j in range(rows):
        run = 0
        for i in range(cols):
            m = (np.floor(xx / w) == i) & (np.floor(yy / h) == j) & (u > .24) & (u < .76) & (v > .2) & (v < .78); c = np.array([.030, .045, .075]) * r.uniform(.6, 1.6)
            if r.random() < (lit * 1.8 if run else lit): c = np.array([(1.0, .70, .34), (1.0, .80, .5), (1.0, .60, .28), (.86, .92, .84), (1.0, .74, .42)][r.integers(5)]) * r.uniform(.45, 1.0); run = 1
            else: run = 0
            k = c[None] * (1 - .45 * ((v[m] < .2 + .58 * r.choice([0, 0, .4, .7]))[:, None])); a[m] = k
    bar = ((np.abs(u - .5) < .025) | (np.abs(v - .46) < .02)) & (u > .24) & (u < .76) & (v > .2) & (v < .78); a[bar] *= .25; save(name, np.clip(a, 0, 1)); nrm(name, np.zeros((N, N)), .1)
def sh_far(): far('sh_far', 8, 8, .30, 4, (.085, .10, .145), 1.35)
def sh_far2(): far('sh_far2', 12, 8, .36, 15, (.12, .105, .115), 1.5)
ALL = [sh_neon, sh_signs, sh_panes, sh_far, sh_far2]
if __name__ == '__main__':
    want = sys.argv[1:]; [f() for f in ALL if not want or f.__name__ in want]
