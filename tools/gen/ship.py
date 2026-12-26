"""Pictures for the broken ship: riveted steel plates with worn paint, and a sheet with gauges, a sea chart and Japanese signs. Same helpers as textures.py.
Run: python tools/gen/ship.py [names]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures import *
from PIL import ImageFont, ImageDraw
n = 1024; YY, XX = np.mgrid[0:n, 0:n]
F = lambda f, z: ImageFont.truetype('C:/Windows/Fonts/' + f, z)
wrapd = lambda a, m: np.minimum(a % m, m - a % m)
def laiva():
    """Riveted ship's plates, painted long ago. 1024 = 4.8 m: four rows of plates 1.2 m high and 2.4 m long. Alpha 0 = rust, which takes no paint. The top of the picture is up: rust runs down."""
    H, W = 256, 512; row = YY // H; off = np.array([0, 210, 90, 330])[row]; x, y = (XX + off) % W, YY % H; r = np.random.default_rng(701)
    fine = norm01(fnoise(n, 1.2, 702, lo=24)); big = norm01(fnoise(n, 2.6, 703)); mid = norm01(fnoise(n, 1.9, 704, lo=5)); plate = r.random((4, 3))[row, ((XX + off) // W) % 3 % 2]
    # rivets: two rows along every lap, one on each side of every upright seam
    def dots(u, pu, v, at): return np.hypot(wrapd(u, pu), v - at)
    d = np.minimum.reduce([dots(x, 21.333, y, 12), dots(x + 10.67, 21.333, y, 27), dots(y, 21.333, wrapd(x, W), 11), dots(y + 10.67, 21.333, wrapd(x, W), 25), dots(x, 64, y, 140)]); riv = smooth(4.0, 1.9, d); dome = np.clip(1 - (d / 4.1) ** 2, 0, 1) ** .5
    lap = smooth(2.2, .4, np.abs(y - 1.0)); butt = smooth(1.9, .5, wrapd(x, W)); seam = np.maximum(lap, butt); near = np.maximum(smooth(40, 4, y) * .8, smooth(34, 4, wrapd(x, W)) * .7)
    # rust: it starts at rivets, seams and scratches and runs down with the rain
    seed = np.maximum(riv * (r.random(4096)[((XX + off) // 21 * 7 + YY // 21 * 131) % 4096] > .80), seam * smooth(.45, .8, mid)); run = np.zeros((n, n)); w = seed.copy()
    for k in range(1, 170): w = np.roll(w, 1, 0) * .982; run = np.maximum(run, w)
    run = ndi.gaussian_filter(run, (3, 1.3), mode='wrap') * (.55 + .7 * norm01(fnoise(n, 1.7, 705, ax=.25, ay=4, lo=4)))
    chip = fnoise(n, 1.75, 706, lo=5) * .75 + fnoise(n, 1.2, 707, lo=30) * .45 + near * .75 + big * .5; bare = smooth(1.86, 1.98, chip); edge = smooth(1.66, 1.9, chip) * (1 - bare); scr = smooth(2.75, 3.05, fnoise(n, 1.5, 708, ax=.5, ay=7, lo=14)) * .6
    paint = mix(C(204, 206, 204), C(246, 247, 244), .5 * big + .3 * fine + .2 * plate); paint = paint * (.94 + .1 * plate)[..., None]; paint = mix(paint, C(150, 148, 142), smooth(.5, 1, norm01(fnoise(n, 2, 709, ax=.35, ay=3.2))) * .42); paint = mix(paint, C(255, 255, 252), edge * .55)
    rn = norm01(fnoise(n, 1.8, 710, lo=4)); g = norm01(fnoise(n, .9, 711, lo=50)); rust = mix(mix(C(74, 40, 26), C(150, 78, 38), rn), C(188, 112, 58), smooth(.62, .95, g * .5 + rn * .5) * .6) * (.8 + .3 * fine)[..., None]
    c = mix(paint, C(150, 86, 48), np.clip(run * .85, 0, .8)); c = mix(c, C(64, 50, 42), np.clip(seam * .75 + scr * .5, 0, 1)); a = 1 - np.clip(run * .95 + seam * .6 + scr, 0, 1); c = mix(c, rust, bare); a = a * (1 - bare); shade = 1 - .30 * smooth(7.0, 3.6, d) * (1 - riv); c = c * shade[..., None]
    saveA('laiva', c, a); dent = fnoise(n, 3.0, 712, lo=2, hi=14) * .9; nrm('laiva', dome * 1.15 + dent * .55 - seam * .9 + smooth(0, 2, y) * smooth(40, 34, y) * .5 - bare * .42 + bare * rn * .4 + fine * .12, 3.2)
def kyltit():
    """Sheet with everything one can read or look at on board: gauges, telegraph, sea chart, plan of the ship, calendar, signs, sacks and crates."""
    im = Image.new('RGB', (n, n), (90, 84, 74)); d = ImageDraw.Draw(im); K = 'YuGothB.ttc'; r = np.random.default_rng(721)
    def text(x, y, s, z, col, f=K, anchor='mm'): d.text((x, y), s, font=F(f, z), fill=col, anchor=anchor)
    # sea chart, 512 x 384
    sea, land, ink = (214, 222, 214), (206, 186, 140), (70, 66, 60); d.rectangle([0, 0, 511, 383], sea)
    def coast(pts, seed, amp=9):
        q = np.random.default_rng(seed); P = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            m = max(2, int(math.dist((x0, y0), (x1, y1)) / 7)); P += [(x0 + (x1 - x0) * i / m + q.normal(0, amp * .33), y0 + (y1 - y0) * i / m + q.normal(0, amp * .33)) for i in range(m)]
        for k, c in ((13, (190, 208, 208)), (7, (178, 200, 202))): d.line(P + P[:1], fill=c, width=k * 2, joint='curve')
        d.polygon(P, land, ink)
    coast([(60, 236), (130, 210), (230, 214), (330, 236), (420, 262), (446, 292), (380, 318), (270, 322), (150, 304), (76, 276)], 1); coast([(300, 96), (372, 84), (430, 112), (470, 150), (440, 158), (380, 136), (318, 118)], 2); coast([(210, 142), (246, 134), (262, 150), (232, 160)], 3, 5); coast([(40, 60), (120, 90), (170, 128), (150, 136), (80, 104), (30, 76)], 4)
    for i in range(9): d.line([(i * 64, 0), (i * 64, 383)], (176, 188, 184), 1); d.line([(0, i * 64), (511, i * 64)], (176, 188, 184), 1)
    for _ in range(130):
        x, y = r.uniform(12, 500), r.uniform(12, 372); p = im.getpixel((int(x), int(y)))
        if p == sea: text(x, y, str(int(r.uniform(6, 640))), 9, (120, 128, 128), 'YuGothR.ttc')
    d.line([(8, 20), (120, 160), (206, 186), (268, 206)], (170, 40, 36), 2); [d.ellipse([x - 3, y - 3, x + 3, y + 3], outline=(170, 40, 36), width=2) for x, y in ((120, 160), (206, 186))]; d.line([(262, 200), (274, 212)], (170, 40, 36), 3); d.line([(274, 200), (262, 212)], (170, 40, 36), 3); text(256, 366, '南方海域図', 18, ink); d.rectangle([0, 0, 511, 383], outline=ink, width=4)
    for a in range(32): t = a * math.pi / 16; q = 34 if a % 4 == 0 else 24; d.line([(92 + 14 * math.cos(t), 330 + 14 * math.sin(t)), (92 + q * math.cos(t), 330 + q * math.sin(t))], (150, 84, 70), 1)
    # gauges, 128 x 128 each, row at y 384
    for k in range(4):
        x, y = 64 + k * 128, 448; d.rectangle([x - 64, y - 64, x + 63, y + 63], (62, 62, 60)); d.ellipse([x - 61, y - 61, x + 61, y + 61], (150, 122, 66)); d.ellipse([x - 52, y - 52, x + 52, y + 52], (232, 228, 212))
        for i in range(25): t = math.radians(135 + 270 * i / 24); q = 34 if i % 4 == 0 else 42; d.line([(x + 48 * math.cos(t), y + 48 * math.sin(t)), (x + q * math.cos(t), y + q * math.sin(t))], (40, 38, 36), 3 if i % 4 == 0 else 1)
        t = math.radians((150, 210, 138, 300)[k]); d.line([(x - 12 * math.cos(t), y - 12 * math.sin(t)), (x + 40 * math.cos(t), y + 40 * math.sin(t))], (150, 30, 26) if k % 2 else (30, 30, 30), 5); d.ellipse([x - 6, y - 6, x + 6, y + 6], (40, 38, 36)); text(x, y + 28, ('圧力', '温度', '油圧', '回転')[k], 15, (60, 56, 50))
    # engine telegraph and compass, 256 x 256, at (512, 0) and (768, 0)
    x, y = 640, 128; d.rectangle([512, 0, 767, 255], (150, 118, 60)); d.ellipse([x - 124, y - 124, x + 124, y + 124], (238, 234, 220)); names = ['停止', '微速', '半速', '全速', '用意', '全速', '半速', '微速']
    for i in range(8):
        t = math.radians(-90 + 45 * i); u = math.radians(-90 + 45 * i + 22.5); d.line([(x + 30 * math.cos(u), y + 30 * math.sin(u)), (x + 124 * math.cos(u), y + 124 * math.sin(u))], (40, 40, 40), 3); text(x + 84 * math.cos(t), y + 84 * math.sin(t), names[i], 30, (160, 34, 28) if 0 < i < 4 else (34, 34, 36))
    d.ellipse([x - 26, y - 26, x + 26, y + 26], (150, 118, 60)); d.line([(x, y), (x + 60, y + 92)], (110, 84, 40), 12)
    x, y = 896, 128; d.rectangle([768, 0, 1023, 255], (60, 50, 40)); d.ellipse([x - 124, y - 124, x + 124, y + 124], (236, 232, 214)); d.ellipse([x - 90, y - 90, x + 90, y + 90], outline=(50, 50, 50), width=3)
    for i in range(36): t = math.radians(i * 10); q = 92 if i % 3 else 78; d.line([(x + 112 * math.cos(t), y + 112 * math.sin(t)), (x + q * math.cos(t), y + q * math.sin(t))], (40, 40, 40), 3 if i % 3 == 0 else 2)
    for i in range(8): t = math.radians(i * 45 + 20); q = 84 if i % 2 == 0 else 52; d.polygon([(x + q * math.cos(t), y + q * math.sin(t)), (x + 13 * math.cos(t + .7), y + 13 * math.sin(t + .7)), (x, y), (x + 13 * math.cos(t - .7), y + 13 * math.sin(t - .7))], (166, 42, 34) if i == 6 else (50, 58, 72))
    # signs 256 x 64: danger, engine room, wheelhouse, keep out, lifeboat, galley, radio, mess
    for k, (s, bg, fg) in enumerate([('火気厳禁', (166, 38, 30), (244, 238, 224)), ('機関室', (232, 226, 208), (36, 36, 40)), ('操舵室', (232, 226, 208), (36, 36, 40)), ('立入禁止', (232, 226, 208), (166, 38, 30)), ('救命艇', (228, 222, 206), (30, 56, 96)), ('烹炊所', (232, 226, 208), (36, 36, 40)), ('無線室', (232, 226, 208), (36, 36, 40)), ('船員食堂', (232, 226, 208), (36, 36, 40))]):
        x, y = 512 + (k % 2) * 256, 256 + (k // 2) * 64; d.rectangle([x, y, x + 255, y + 63], bg); d.rectangle([x + 5, y + 5, x + 250, y + 58], outline=fg, width=2); text(x + 128, y + 31, s, 40, fg); [d.ellipse([a - 3, b - 3, a + 3, b + 3], (90, 80, 70)) for a in (x + 14, x + 241) for b in (y + 32,)]
    # calendar 192 x 256 at (0, 512)
    d.rectangle([0, 512, 191, 767], (236, 230, 212)); d.rectangle([0, 512, 191, 566], (166, 40, 34)); text(96, 540, '昭和十七年', 27, (240, 234, 220)); text(96, 588, '十一月', 30, (40, 38, 38))
    for i in range(30): c = i; x, y = 18 + (c % 7) * 26, 622 + (c // 7) * 27; text(x, y, str(i + 1), 17, (166, 40, 34) if c % 7 == 0 else (50, 48, 46)); (i < 14) and d.line([(x - 9, y + 8), (x + 9, y - 8)], (60, 70, 110), 2)
    # plan of the ship 320 x 128 at (192, 512)
    d.rectangle([192, 512, 511, 639], (54, 84, 122)); L = (200, 214, 228)
    for y0 in (548, 604): d.line([(206, y0), (222, y0 + 18), (468, y0 + 18), (498, y0 - 4), (480, y0 - 4), (206, y0 - 2), (206, y0)], L, 2); [d.line([(x, y0 - 3), (x, y0 + 18)], L, 1) for x in (240, 290, 330, 350, 400, 446)]
    d.rectangle([292, 530, 340, 546], outline=L, width=2); d.rectangle([318, 518, 330, 530], outline=L, width=2); [d.line([(x, 520), (x, 546)], L, 2) for x in (262, 420)]
    # photograph and letter at (192, 640) and (352, 640)
    d.rectangle([192, 640, 351, 767], (222, 214, 194)); d.rectangle([202, 650, 341, 757], (128, 116, 96)); d.polygon([(202, 720), (250, 684), (282, 704), (341, 676), (341, 757), (202, 757)], (92, 84, 70)); [(d.ellipse([x - 9, 700 - h, x + 9, 720 - h], (196, 180, 152)), d.polygon([(x - 15, 757), (x - 12, 722 - h), (x + 12, 722 - h), (x + 15, 757)], c)) for x, h, c in ((252, 0, (60, 54, 48)), (284, -6, (176, 164, 140)))]
    d.rectangle([352, 640, 511, 767], (230, 222, 200)); [d.line([(x, 652 + r.integers(0, 6)), (x, 752 - r.integers(0, 40))], (70, 70, 84), 3) for x in range(364, 506, 13)]
    # crates 256 x 128 at (512, 512...), sacks 256 x 256 at (768, 512)
    for k, (a, b2) in enumerate([('食糧', '乾パン 二〇'), ('弾薬', '小銃実包'), ('缶詰', '牛肉 四八')]):
        x, y = 512, 512 + k * 128; d.rectangle([x, y, x + 255, y + 127], (168, 136, 92)); [d.line([(x, y + 32 * j), (x + 255, y + 32 * j)], (92, 70, 44), 2) for j in range(1, 4)]
        for _ in range(60): yy = y + r.integers(2, 126); xx = x + r.integers(0, 200); d.line([(xx, yy), (xx + r.integers(20, 55), yy)], (154, 122, 80), 1)
        text(x + 128, y + 44, a, 62, (48, 40, 36)); text(x + 128, y + 98, b2, 26, (48, 40, 36))
    d.rectangle([768, 512, 1023, 895], (192, 172, 126))
    for i in range(0, 256, 6): d.line([(768 + i, 512), (768 + i, 895)], (170, 148, 102), 1)
    for i in range(0, 384, 6): d.line([(768, 512 + i), (1023, 512 + i)], (206, 188, 142), 1)
    text(896, 660, '米', 150, (70, 50, 44)); text(896, 790, '陸軍糧秣廠', 34, (70, 50, 44))
    # flag of the shipping line, and rows of books and flags for the shelves
    d.rectangle([0, 768, 255, 895], (228, 224, 212)); d.rectangle([0, 806, 255, 857], (30, 52, 98)); d.ellipse([92, 796, 164, 868], (176, 40, 34))
    x = 256
    while x < 512: w = int(r.integers(9, 26)); c = [(98, 40, 34), (40, 52, 74), (64, 72, 52), (112, 92, 58), (52, 46, 44)][r.integers(0, 5)]; h = int(r.integers(92, 124)); d.rectangle([x, 895 - h, min(511, x + w), 895], c); d.rectangle([x, 895 - h + 16, min(511, x + w), 895 - h + 21], (190, 160, 90)); x += w + 1
    # the plain white flag with the red disc, and two more pictures of canvas with nothing on them
    d.rectangle([0, 896, 255, 1023], (232, 228, 216)); [d.line([(x, 896), (x + int(r.integers(-6, 7)), 1023)], (218, 212, 198), 2) for x in range(12, 256, 26)]; d.ellipse([90, 922, 166, 998], (178, 36, 30))
    c = np.asarray(im, float) / 255; st = smooth(.5, 1, norm01(fnoise(n, 2.6, 731))); f = norm01(fnoise(n, 1.3, 732, lo=22)); spot = smooth(2.0, 2.3, fnoise(n, 1.8, 733, lo=6)); c = mix(c, C(118, 84, 52), st * .30 + spot * .55) * (.9 + .12 * f)[..., None]; save('kyltit', c); nrm('kyltit', f * .3 + st * .3, 1.4)
if __name__ == '__main__':
    for f in (sys.argv[1:] or ['laiva', 'kyltit']): globals()[f](); print(f)
