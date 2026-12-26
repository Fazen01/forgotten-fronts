"""Signs of the storm map: German and Russian boards, a supply canister, chalk marks. Run: python tools/gen/holm.py"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures import *
from PIL import ImageFont, ImageDraw
n = 1024; F = lambda f, z: ImageFont.truetype('C:/Windows/Fonts/' + f, z); B = 'arialbd.ttf'; N = 'ARIALN.TTF' if os.path.exists('C:/Windows/Fonts/ARIALN.TTF') else 'arial.ttf'
def holmkyltit():
    im = Image.new('RGB', (n, n), (120, 116, 108)); d = ImageDraw.Draw(im); r = np.random.default_rng(1942)
    def text(x, y, s, z, col, f=B, anchor='mm'): d.text((x, y), s, font=F(f, z), fill=col, anchor=anchor)
    def board(x, y, w, h, bg, edge=None): d.rectangle([x, y, x + w - 1, y + h - 1], bg); edge and d.rectangle([x + 5, y + 5, x + w - 6, y + h - 6], outline=edge, width=4)
    # 0,0 CHOLM, the yellow German place sign 512 x 160 | 512,0 the Russian one
    board(0, 0, 512, 160, (206, 164, 52), (26, 24, 22)); text(256, 84, 'CHOLM', 118, (26, 24, 22)); board(512, 0, 512, 160, (222, 220, 210), (36, 62, 104)); text(768, 82, 'ХОЛМ', 118, (36, 62, 104))
    # arrows 512 x 80: 0,160 landing ground | 512,160 bridge | 0,240 prison | 512,240 command post
    def arrow(x, y, s, sub=None, left=False):
        board(x, y, 512, 80, (188, 172, 136)); c = (34, 30, 28); text(x + (276 if left else 236), y + (32 if sub else 42), s, 44, c, N); sub and text(x + (276 if left else 236), y + 64, sub, 19, c, N); q = x + (44 if left else 468); g = -1 if left else 1; d.polygon([(q + 30 * g, y + 40), (q - 6 * g, y + 14), (q - 6 * g, y + 32), (q - 26 * g, y + 32), (q - 26 * g, y + 48), (q - 6 * g, y + 48), (q - 6 * g, y + 66)], c)
    arrow(0, 160, 'Landeplatz', '400 m'); arrow(512, 160, 'Brücke zerstört', 'über das Eis gehen', True); arrow(0, 240, 'Gefängnis', None); arrow(512, 240, 'Gefechtsstand', None, True)
    # 0,320 warning about snipers 512 x 128 | 512,320 mined
    board(0, 320, 512, 128, (206, 200, 184), (150, 34, 26)); text(256, 360, 'ACHTUNG!', 50, (150, 34, 26)); text(256, 412, 'Scharfschützen – nicht stehenbleiben', 27, (30, 28, 26), N)
    board(512, 320, 512, 128, (176, 160, 126)); text(768, 362, 'МИНЫ', 62, (140, 30, 24)); text(768, 418, 'ПРОХОДА НЕТ', 34, (30, 28, 26))
    # 0,448 the grain store in the church 768 x 128 | 768,448 shop
    board(0, 448, 768, 128, (64, 92, 78), (214, 206, 180)); text(384, 492, 'ЗАГОТЗЕРНО', 66, (226, 220, 198)); text(384, 545, 'СКЛАД № 3', 34, (226, 220, 198)); board(768, 448, 256, 128, (146, 44, 32)); text(896, 512, 'МАГАЗИН', 48, (232, 226, 206), N)
    # 0,576 collective farm 768 x 128 | 768,576 days counted on a cell wall
    board(0, 576, 768, 128, (150, 36, 28), (228, 214, 170)); text(384, 616, 'КОЛХОЗ', 50, (232, 222, 188)); text(384, 666, '«КРАСНЫЙ БЕРЕГ»', 50, (232, 222, 188))
    d.rectangle([768, 576, 1023, 703], (196, 192, 180))
    for k in range(6):
        for i in range(5): x = 790 + (k % 3) * 76 + i * 11; y = 596 + (k // 3) * 52; j = r.integers(-3, 4, 4); d.line([(x + j[0], y), (x + j[1], y + 34)], (70, 66, 62), 3) if i < 4 else d.line([(x - 52, y + 28 + j[2]), (x + 2, y + 6 + j[3])], (70, 66, 62), 3)
    # streets 512 x 64 in blue enamel: 0,704 and 512,704
    for x, s in ((0, 'ул. Октябрьская'), (512, 'Набережная ул.')): board(x, 704, 512, 64, (34, 58, 108)); d.rectangle([x + 4, 708, x + 507, 763], outline=(222, 224, 222), width=3); text(x + 256, 736, s, 40, (230, 232, 230))
    # 0,768 the supply canister, unrolled 512 x 256 | 512,768 chalk on a door 256 x 256 | 768,768 a map of the town 256 x 256
    d.rectangle([0, 768, 511, 1023], (92, 98, 92)); [d.rectangle([0, 768 + y, 511, 768 + y + 22], (150, 36, 30)) for y in (40, 196)]; [text(x, 896, 'NACHSCHUB', 40, (226, 224, 212)) for x in (128, 384)]; [text(x, 934, '250 kg  oben ↑', 20, (226, 224, 212), 'arial.ttf') for x in (128, 384)]
    d.rectangle([512, 768, 767, 1023], (92, 74, 56)); text(640, 850, '2./123', 58, (214, 212, 204), 'comicbd.ttf' if os.path.exists('C:/Windows/Fonts/comicbd.ttf') else B); text(640, 930, 'besetzt', 46, (214, 212, 204), 'segoesc.ttf' if os.path.exists('C:/Windows/Fonts/segoesc.ttf') else B)
    d.rectangle([768, 768, 1023, 1023], (214, 206, 184)); P = [(768, 936), (810, 926), (850, 896), (880, 878), (896, 896), (912, 914), (942, 896), (982, 866), (1023, 856)]; d.line(P, (128, 158, 178), 16, 'curve'); d.arc([808, 800, 984, 992], 180, 360, (120, 104, 84), 5); d.arc([808, 800, 984, 992], 0, 180, (120, 104, 84), 5)
    for k in range(22): a = k / 22 * 6.283; x, y = 896 + math.cos(a) * (100 + r.integers(-10, 11)), 896 + math.sin(a) * (106 + r.integers(-10, 11)); d.rectangle([x - 5, y - 4, x + 5, y + 4], (92, 60, 48))
    d.line([(884, 846), (908, 946)], (120, 104, 84), 4); [d.line([(896 + 60 * math.cos(t) * k, 896 + 40 * math.sin(t) * k), (896 + 78 * math.cos(t) * k, 896 + 56 * math.sin(t) * k)], (170, 40, 34), 4) for t, k in ((.3, 1), (.9, 1), (2.4, 1), (4.1, 1), (5.4, 1))]
    # weather: scratches, dirt and frost along the edges
    a = np.asarray(im, float) / 255; g = norm01(fnoise(n, 1.8, 11, lo=4)); f = norm01(fnoise(n, 1.3, 12, lo=20)); a *= (.84 + .2 * g)[..., None]; w = smooth(.80, .9, f * .6 + g * .45)[..., None]; a = a * (1 - w * .55) + np.array([.42, .38, .33]) * w * .55
    save('holmkyltit', a); nrm('holmkyltit', f * .3 + w[..., 0] * .3, 1.3)
def junkers():
    """Corrugated skin of a Junkers, 1024 = 2.4 m: 40 waves along U (nose to tail), rows of rivets, winter white brushed over green. Alpha 0 = where the white has worn off."""
    YY, XX = np.mgrid[0:n, 0:n]; wrapd = lambda a, m: np.minimum(a % m, m - a % m); w = np.cos(YY / n * 40 * 2 * math.pi); fine = norm01(fnoise(n, 1.2, 21, lo=24)); big = norm01(fnoise(n, 2.5, 22)); run = norm01(fnoise(n, 1.9, 23, ax=3.2, ay=.5, lo=4))
    seam = smooth(2.4, .6, np.minimum(wrapd(XX, 512), wrapd(YY - 6, 341.33))); riv = smooth(3.2, 1.8, np.minimum(np.hypot(wrapd(XX, 512) - 9, wrapd(YY, 25.6)), np.hypot(wrapd(XX - 170, 341), wrapd(YY, 25.6))))
    worn = smooth(.50, .66, big * .42 + run * .34 + fine * .26 + w * .06 + seam * .12); green = mix(C(74, 84, 64), C(96, 104, 78), fine) * (.92 + .1 * big)[..., None]; alu = C(150, 154, 156) * (.9 + .15 * fine)[..., None]; chip = smooth(.93, .985, fine * .75 + riv * .3 + seam * .22)
    under = mix(green, alu, chip); white = mix(C(206, 208, 204), C(238, 240, 238), fine * .5 + big * .5); c = mix(white, under, np.maximum(worn, chip * .8)); c = c * (.80 + .20 * (w * .5 + .5))[..., None]; c = mix(c, C(52, 50, 48), seam * .55 + smooth(.72, 1, run) * .22); a = (1 - np.maximum(worn, chip)) * (1 - seam); saveA('junkers', c, a); nrm('junkers', w * 3.4 + riv * 1.2 - seam * 1.4 + fine * .1, 2.2)
if __name__ == '__main__': [globals()[k]() for k in (sys.argv[1:] or ['holmkyltit', 'junkers'])]
