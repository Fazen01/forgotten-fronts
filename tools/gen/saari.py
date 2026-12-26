"""Pictures for the things on the island: palm-leaf thatch, woven walls, corrugated iron, the skin of aeroplanes and a sheet of signs.
Run: python tools/gen/saari.py [names]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures import *
from ship import saveA, wrapd, F
from PIL import Image, ImageDraw
n = 1024; YY, XX = np.mgrid[0:n, 0:n]
def strips(x, seed, lo, hi):
    """Splits a line of 1024 into strips of uneven width. Returns number, place across (0..1) and width of the strip at every x."""
    r = np.random.default_rng(seed); w = r.uniform(lo, hi, 4096); c = np.cumsum(w); k = int(np.searchsorted(c, n)); e = np.concatenate([[0], c[:k] * n / c[k - 1]]); i = np.clip(np.searchsorted(e, x % n, 'right') - 1, 0, k - 1); return i, (x % n - e[i]) / (e[i + 1] - e[i]), e[i + 1] - e[i], k
def lehti():
    """Thatch of dry palm leaves, 1024 = 2 m. The top of the picture is up: every course hangs over the one below it."""
    R = 8; H = n // R; rng = np.random.default_rng(801); big = norm01(fnoise(n, 2.6, 802)); fine = norm01(fnoise(n, 1.0, 803, ax=.6, ay=8, lo=16)); mid = norm01(fnoise(n, 2.0, 804, lo=5))
    col = np.zeros((n, n, 3)); hgt = np.zeros((n, n)); done = np.zeros((n, n), bool); shade = np.ones((n, n)); cut = np.full((n, n), -1.0)
    LEAN = rng.uniform(-.10, .10, R * 2)
    # from the topmost layer down: leaves of the course above that still reach here, then this course, then the dark behind
    for back in (2, 1, 0, -1):
        for sub in (0, 1):
            row = YY // H - back; y = YY - row * H; q = (row % R) * 2 + sub; lean = LEAN[q] + .16 * np.sin(XX / 1024 * 6.2832 * 3 + q * 2.1); wav = 3.2 * np.sin(YY / 1024 * 6.2832 * 3 + q * 1.7 + XX / 1024 * 6.2832 * 5) + 2.2 * np.sin(XX / 1024 * 6.2832 * 11 + q * 2.3)
            I = np.zeros((n, n), int); U = np.zeros((n, n)); W = np.zeros((n, n)); L = np.zeros((n, n)); T = np.zeros((n, n)); G = np.zeros((n, n))
            for s in np.unique(q):
                m = q == s; x = XX[m] + lean[m] * y[m] + wav[m]; i, u, w, k = strips(x, 810 + s, 8, 24); r = np.random.default_rng(840 + s); ln = r.uniform(1.12, 1.95, k) * H * (1 if sub == 0 else .9); tone = r.random(k); gap = r.random(k) < (.16 if sub == 0 else .05); I[m], U[m], W[m], L[m], T[m], G[m] = i, u, w, ln[i], tone[i], gap[i]
            t = np.maximum(y / L, 0); half = .5 * np.clip((1 - t) * 3.2, 0, 1) ** .7; on = (np.abs(U - .5) < half * 1.02) & (t < 1) & (y > -.72 * H * (.6 + .4 * T)) & (G < .5) & ~done
            base = mix(mix(C(196, 168, 112), C(148, 122, 80), T), C(128, 118, 100), smooth(.35, .9, big) * .55 + .15 * mid); base = mix(base, C(110, 78, 46), (T > .86) * .55); base = base * (.80 + .34 * fine)[..., None]; rib = smooth(.14, .02, np.abs(U - .5)); base = mix(base, C(222, 200, 150), rib * .35); edge = smooth(.30, .5, np.abs(U - .5)); base = base * (1 - .28 * edge)[..., None]; base = mix(base, C(92, 70, 48), smooth(.86, 1, t) * .5)
            col[on] = base[on]; hgt[on] = (y / H * .30 - sub * .10 + .16 * (1 - (2 * U - 1) ** 2) + .05 * T)[on]; done |= on
    col[~done] = C(44, 34, 24); hgt[~done] = -.35
    # what hangs over throws a shadow on what lies below
    b = ndi.gaussian_filter(hgt, (7, 3), mode='wrap'); sh = np.clip((np.roll(b, 9, 0) - hgt) * 1.0, 0, 1); col = col * (1 - .62 * smooth(.02, .55, sh))[..., None]
    save('lehti', col); nrm('lehti', ndi.gaussian_filter(hgt, .7, mode='wrap') * 1.3 + fine * .12, 3.4)
def punos():
    """Wall of plaited split bamboo, 1024 = 1.6 m."""
    W = 32; N = n // W; i, j = XX // W, YY // W; u, v = (XX % W) / W, (YY % W) / W; r = np.random.default_rng(821); over = ((i + j) % 4) < 2; th, tv = r.random(N), r.random(N); streakh = norm01(fnoise(n, 1.2, 822, ax=.25, ay=7, lo=10)); streakv = norm01(fnoise(n, 1.2, 823, ax=7, ay=.25, lo=10)); big = norm01(fnoise(n, 2.5, 824))
    ph = ((XX + YY * 0) / W + j) % 4; pv = ((YY) / W + i) % 4; bh = np.sin(np.clip(ph / 2, 0, 1) * math.pi); bv = np.sin(np.clip((pv - 2) / 2, 0, 1) * math.pi); bh = np.where(over, bh, 0); bv = np.where(~over, np.abs(np.sin(((YY / W + i) % 2) / 2 * math.pi)), 0)
    ch = mix(C(206, 176, 118), C(160, 128, 78), th[j]) * (.80 + .32 * streakh)[..., None]; cv = mix(C(190, 158, 102), C(142, 112, 68), tv[i]) * (.80 + .32 * streakv)[..., None]; c = np.where(over[..., None], ch, cv)
    across = np.where(over, np.abs(v - .5), np.abs(u - .5)) * 2; round_ = 1 - across ** 4 * .5; lift = np.where(over, bh, bv); shade = (.60 + .40 * smooth(0, .45, lift)) * (1 - .45 * smooth(.80, 1, across)); c = c * shade[..., None]; c = mix(c, C(118, 106, 86), smooth(.45, 1, big) * .5); spots = smooth(2.0, 2.4, fnoise(n, 1.7, 825, lo=6)); c = mix(c, C(82, 66, 46), spots * .5)
    save('punos', c); nrm('punos', lift * .75 * round_ + round_ * .5 + np.where(over, streakh, streakv) * .1, 3.6)
def aalto():
    """Corrugated iron, 1024 = 1.2 m: sixteen waves running up and down, one lap across, rust where alpha is 0."""
    w = np.cos(XX / 64 * 2 * math.pi); big = norm01(fnoise(n, 2.4, 831)); fine = norm01(fnoise(n, 1.1, 832, lo=30)); run = norm01(fnoise(n, 1.7, 833, ax=.3, ay=5, lo=5)); lap = smooth(26, 0, YY) ; edge = smooth(3, 1, np.abs(YY - 3.)); zinc = mix(C(196, 200, 202), C(226, 229, 229), big * .6 + fine * .4) * (.93 + .07 * w)[..., None]; zinc = mix(zinc, C(168, 170, 168), smooth(.55, 1, run) * .5)
    # crystals of zinc
    d, i = worley(n, 900, 834, 1); zinc = zinc * (.95 + .09 * np.random.default_rng(835).random(900)[i[..., 0]])[..., None]
    nail = np.minimum(np.hypot(wrapd(XX, 128), YY - 16.), np.hypot(wrapd(XX, 256), YY - 512.)); head = smooth(6, 4, nail); seed = head.copy(); down = np.zeros((n, n)); q = seed.copy()
    for _ in range(200): q = np.roll(q, 1, 0) * .984; down = np.maximum(down, q)
    down = ndi.gaussian_filter(down, (2, 2.2), mode='wrap') * 1.7; k = smooth(.57, .67, big * .52 + run * .30 + fine * .22 + lap * .10 - .06 * w + .04); rn = norm01(fnoise(n, 1.8, 836, lo=5)); rust = mix(mix(C(84, 46, 30), C(158, 86, 44), rn), C(188, 116, 64), smooth(.6, .95, fine) * .5) * (.8 + .3 * fine)[..., None]
    c = mix(zinc, C(150, 92, 56), np.clip(down * .8, 0, .85)); c = mix(c, rust, k); c = mix(c, C(60, 58, 56), edge * .8); c = c * (1 - .25 * smooth(8, 5, nail) * (1 - head))[..., None]; a = (1 - k) * (1 - np.clip(down, 0, 1)) * (1 - edge); saveA('aalto', c, a); nrm('aalto', w * 6.0 + head * 1.0 - edge * 1.4 + fine * .12 - k * .25, 2.4)
def kone():
    """Skin of an aeroplane, 1024 = 2.4 m: riveted sheets, worn paint. Alpha 0 = bare metal, which takes no paint. U runs from nose to tail."""
    xs = [[0, 300, 560, 830], [120, 400, 700, 930], [40, 330, 610, 880], [180, 450, 760, 980]]; ys = [0, 262, 512, 790]; fine = norm01(fnoise(n, 1.2, 851, lo=24)); big = norm01(fnoise(n, 2.6, 852)); d = np.full((n, n), 99.); ln = np.full((n, n), 99.); tone = np.zeros((n, n)); r = np.random.default_rng(853)
    for a, y0 in enumerate(ys):
        y1 = ys[a + 1] if a < 3 else n; m = (YY >= y0) & (YY < y1); ln = np.minimum(ln, wrapd(YY - y0, n)); d = np.minimum(d, np.hypot(wrapd(XX, 13.47), wrapd(YY - y0, n) - 8))
        for b, x0 in enumerate(xs[a]):
            dx = wrapd(XX - x0, n); ln = np.where(m, np.minimum(ln, dx), ln); d = np.where(m, np.minimum(d, np.hypot(dx - 8, wrapd(YY - y0, 13.47))), d); x1 = xs[a][b + 1] if b < 3 else xs[a][0] + n; tone[m & (((XX - x0) % n) < (x1 - x0))] = r.random()
            for q in np.arange(x0 + 90, x1 - 60, 95): d = np.where(m, np.minimum(d, np.hypot(wrapd(XX - q, n), wrapd(YY - y0, 20.0))), d)
    riv = smooth(2.6, 1.5, d); seam = smooth(1.8, .4, ln); near = smooth(26, 2, ln); wear = fnoise(n, 1.7, 854, lo=6) * .7 + fnoise(n, 1.1, 855, lo=40) * .5 + near * 1.25 + riv * .6; bare = smooth(2.25, 2.4, wear); scr = smooth(2.9, 3.15, fnoise(n, 1.4, 856, ax=6, ay=.5, lo=14)); oil = smooth(.62, 1, norm01(fnoise(n, 2.0, 857, ax=4, ay=.22, lo=3)))
    p = mix(C(214, 216, 214), C(248, 249, 247), .4 * big + .35 * fine + .25 * tone); p = mix(p, C(150, 142, 128), oil * .38); p = mix(p, C(178, 172, 160), near * .22); alu = mix(C(150, 154, 158), C(206, 208, 208), fine); c = mix(p, alu, np.clip(bare + scr * .8, 0, 1)); c = mix(c, C(58, 58, 58), seam * .72); c = c * (1 - .20 * smooth(4.4, 2.6, d) * (1 - riv))[..., None]; a = 1 - np.clip(bare + scr * .8 + seam * .3, 0, 1); dent = fnoise(n, 3.0, 858, lo=2, hi=16); saveA('kone', 'runko', c, a); nrm('kone', 'runko', riv * .8 - seam * 1.3 + dent * .35 - bare * .2, 2.4)
def runko():
    """Felled palm trunk, 1024 = 1.1 m. The log runs from left to right: faint uneven scars of old leaves across it, fine cracks along it."""
    big = norm01(fnoise(n, 2.4, 901)); wob = ndi.gaussian_filter(norm01(fnoise(n, 2.2, 902, lo=2)) - .5, 14, mode='wrap'); fine = norm01(fnoise(n, 1.0, 903, ax=8, ay=.6, lo=12)); grit = norm01(fnoise(n, .7, 904, lo=40)); x = XX + wob * 70; i, u, w, k = strips(x, 905, 52, 96); r = np.random.default_rng(906); tone, deep = r.random(k)[i], r.uniform(.3, 1, k)[i]
    scar = np.exp(-((u * w - 5) / 3.2) ** 2) * deep; lip = np.exp(-((u * w - 14) / 7) ** 2) * deep; crack = np.zeros((n, n)); rc = np.random.default_rng(907)
    for _ in range(150):
        y0, x0, l, h = rc.uniform(0, n), rc.uniform(0, n), rc.uniform(50, 210), rc.uniform(1.2, 3.4); dx = (XX - x0 + n / 2) % n - n / 2; dy = (YY - y0 - 5 * np.sin(XX / 1024 * 6.2832 * 4 + y0) + n / 2) % n - n / 2; crack = np.maximum(crack, np.exp(-(dy / h) ** 2) * np.clip(1 - (dx / l) ** 2, 0, 1))
    c = mix(C(158, 146, 124), C(126, 112, 90), smooth(.25, .8, big)); c = mix(c, C(172, 160, 138), tone * .35); c = mix(c, C(118, 122, 86), smooth(.68, .95, 1 - big) * .35); c = c * (.84 + .3 * fine)[..., None] * (.93 + .14 * grit)[..., None]; c = mix(c, C(66, 54, 42), scar * .62); c = mix(c, C(196, 184, 160), lip * .22); c = mix(c, C(52, 42, 32), crack * .72); hg = -.9 * scar + .55 * lip - 1.1 * crack + .30 * fine + .10 * grit; save('runko', c); nrm('runko', ndi.gaussian_filter(hg, .8, mode='wrap'), 2.6)
def saarikyltit():
    """Sheet with stars, crates, signs, maps, radios and dials for the island."""
    im = Image.new('RGB', (n, n), (92, 84, 66)); d = ImageDraw.Draw(im); K = 'YuGothB.ttc'; r = np.random.default_rng(861); ST = 'STENCIL.TTF' if os.path.exists('C:/Windows/Fonts/STENCIL.TTF') else 'arialbd.ttf'
    def text(x, y, s, z, col, f=ST, anchor='mm'): d.text((x, y), s, font=F(f, z), fill=col, anchor=anchor)
    def star(x, y, R, col): d.polygon([(x + (R if k % 2 == 0 else R * .382) * math.sin(k * math.pi / 5), y - (R if k % 2 == 0 else R * .382) * math.cos(k * math.pi / 5)) for k in range(10)], col)
    # 0,0 blue disc with the white star (summer 1942: no red dot in it any more) | 256,0 the red disc | 512,0 white star on olive
    d.rectangle([0, 0, 255, 255], (32, 46, 86)); star(128, 128, 126, (236, 236, 230)); d.rectangle([256, 0, 511, 255], (170, 40, 32)); d.rectangle([512, 0, 639, 127], (86, 88, 58)); star(576, 66, 58, (224, 222, 206))
    # 640,0 instruments of an aeroplane 384 x 128
    d.rectangle([640, 0, 1023, 127], (34, 36, 36))
    for k in range(10):
        x, y = 672 + (k % 6) * 64 + (32 if k > 5 else 0), 34 + (k // 6) * 62; q = 26; d.ellipse([x - q, y - q, x + q, y + q], (18, 18, 18), (110, 110, 104), 2)
        for i in range(12): t = i * math.pi / 6; d.line([(x + 23 * math.cos(t), y + 23 * math.sin(t)), (x + 18 * math.cos(t), y + 18 * math.sin(t))], (222, 222, 206), 1)
        t = r.uniform(0, 6.28); d.line([(x, y), (x + 19 * math.cos(t), y + 19 * math.sin(t))], (236, 236, 222), 2)
    # 512,128 American radio | 768,128 Japanese radio, 256 x 128 each
    for x0, c, jp in ((512, (74, 78, 56), False), (768, (112, 104, 70), True)):
        d.rectangle([x0, 128, x0 + 255, 255], c); d.rectangle([x0 + 6, 134, x0 + 249, 249], outline=(40, 40, 32), width=2); [(d.ellipse([x0 + x - q, 128 + y - q, x0 + x + q, 128 + y + q], (24, 24, 24), (150, 148, 132), 2), d.line([(x0 + x, 128 + y), (x0 + x + q * .8, 128 + y - q * .5)], (220, 220, 210), 2)) for x, y, q in ((44, 44, 24), (112, 36, 16), (160, 36, 16), (210, 44, 24), (40, 98, 11), (74, 98, 11), (108, 98, 11))]; d.rectangle([x0 + 136, 76 + 128, x0 + 236, 114 + 128], (28, 28, 26)); [d.line([(x0 + 140, 208 + i * 6), (x0 + 232, 208 + i * 6)], (70, 70, 62), 2) for i in range(6)]; text(x0 + 74, 128 + 74, '送信' if jp else 'TUNING', 14, (222, 220, 200), K if jp else 'arialbd.ttf')
    # crates 256 x 128 from 0,256
    for k, (a, b2, c2) in enumerate([('AMMUNITION', '1500 CARTRIDGES', 'CAL. .30 M2 BALL'), ('U.S. RATION', 'TYPE C  8 UNITS', '1ST MARINE DIV.'), ('GRENADES', 'HAND FRAG. MK II', '25  FIBER CONT.'), ('CAL. .50', '110 CTGS LINKED', 'AIRCRAFT')]):
        x, y = (k % 4) * 256, 256; d.rectangle([x, y, x + 255, y + 127], (172, 140, 96)); [d.line([(x, y + 32 * j + 31), (x + 255, y + 32 * j + 31)], (96, 74, 48), 2) for j in range(4)]
        for _ in range(60): yy = y + r.integers(2, 126); xx = x + r.integers(0, 200); d.line([(xx, yy), (xx + r.integers(20, 55), yy)], (156, 124, 82), 1)
        text(x + 128, y + 34, a, 36 if len(a) > 9 else 42, (40, 36, 32)); text(x + 128, y + 74, b2, 25, (40, 36, 32)); text(x + 128, y + 104, c2, 22, (40, 36, 32))
    # signs 512 x 96 / 256 x 64 from 0,384
    d.rectangle([0, 384, 511, 479], (222, 216, 196)); d.rectangle([6, 390, 505, 473], outline=(40, 44, 40), width=4); text(256, 420, 'HENDERSON FIELD', 50, (36, 40, 38)); text(256, 458, 'ELEVATION 28 FT.   NO SMOKING ON THE LINE', 19, (150, 40, 32), 'arialbd.ttf')
    for k, (s, bg, fg) in enumerate([('WATER POINT', (96, 98, 66), (232, 228, 208)), ('MESS TENT', (222, 216, 196), (36, 40, 38)), ('C.P.  1ST BN', (96, 98, 66), (232, 228, 208)), ('TO THE BEACH', (222, 216, 196), (36, 40, 38)), ('KEEP OUT', (166, 44, 34), (240, 234, 220)), ('NO FIRES', (222, 216, 196), (166, 44, 34))]):
        x, y = 512 + (k % 2) * 256, 384 + (k // 2) * 48; d.rectangle([x, y, x + 255, y + 47], bg); d.rectangle([x + 3, y + 3, x + 252, y + 44], outline=fg, width=2); text(x + 128, y + 24, s, 31, fg)
    # arms of a signpost 256 x 48 from 0,480
    for k, s in enumerate(['TOKYO  3360 MI.', 'SAN FRANCISCO  5900', 'BROOKLYN  8460 MI.', 'SYDNEY  1750 MI.']):
        x, y = (k % 2) * 256, 480 + (k // 2) * 48; d.rectangle([x, y, x + 255, y + 47], ((206, 200, 180), (188, 176, 148), (206, 200, 180), (170, 160, 134))[k]); text(x + 128, y + 24, s, 23, (40, 40, 38), 'arialbd.ttf')
    # Japanese boards 128 x 256 from 512,528 : headquarters, field kitchen, no entry, water
    for k, (s, fg) in enumerate([('大隊本部', (36, 34, 32)), ('炊事場', (36, 34, 32)), ('立入禁止', (166, 40, 32)), ('飲料水', (36, 34, 32))]):
        x, y = 512 + k * 128, 528; d.rectangle([x, y, x + 127, y + 255], (198, 176, 132)); d.rectangle([x + 5, y + 5, x + 122, y + 250], outline=(120, 96, 62), width=2); m = len(s); [text(x + 64, y + 34 + (i + .0) * (232 / m) + (232 / m) * .36, ch, min(62, int(210 / m)), fg, K) for i, ch in enumerate(s)]
    # map of the island, American 384 x 256 at 0,576 and a page of notes 128 x 256 at 384,576
    d.rectangle([0, 576, 383, 831], (222, 214, 190)); P = [(20, 700), (60, 664), (130, 650), (200, 660), (262, 646), (320, 668), (362, 704), (340, 742), (270, 772), (190, 780), (110, 764), (50, 740)]; Q = []
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]): m = 9; Q += [(x0 + (x1 - x0) * i / m + r.normal(0, 2.2), y0 + (y1 - y0) * i / m + r.normal(0, 2.2)) for i in range(m)]
    d.polygon(Q, (190, 186, 142), (70, 70, 62))
    for q in (.78, .56, .34, .16): d.line([((x - 200) * q + 200, (y - 722) * q + 726) for x, y in Q + Q[:1]], (150, 126, 84), 1)
    for x in (110, 180, 236): d.line([(x, 654), (x + 8, 684), (x - 6, 712), (x + 4, 740)], (70, 104, 140), 2)
    for i in range(1, 8): d.line([(i * 48, 576), (i * 48, 831)], (196, 190, 168), 1); d.line([(0, 576 + i * 48), (383, 576 + i * 48)], (196, 190, 168), 1) if i < 6 else None
    d.arc([140, 632, 236, 712], 20, 170, (170, 40, 34), 4); [d.line([(x, y), (x + 14, y - 12)], (40, 60, 140), 4) for x, y in ((150, 700), (170, 708), (196, 706))]; text(192, 594, 'LUNGA POINT AND VICINITY', 17, (60, 58, 52), 'arialbd.ttf'); text(192, 816, 'RESTRICTED     SCALE 1:20 000', 13, (150, 40, 34), 'arialbd.ttf'); d.rectangle([0, 576, 383, 831], outline=(70, 66, 58), width=3)
    d.rectangle([384, 576, 511, 831], (228, 222, 204)); text(448, 596, 'ORDERS OF THE DAY', 11, (60, 58, 54), 'arialbd.ttf'); [d.line([(396, 616 + i * 12), (396 + int(r.integers(50, 104)), 616 + i * 12)], (104, 100, 94), 2) for i in range(16)]
    # drum lid 128 x 128 at 0,832, playing cards 128 x 128 at 128,832, bananas and fish on a mat are not needed; cloth of a cot at 256,832
    d.rectangle([0, 832, 127, 959], (92, 94, 62)); d.ellipse([4, 836, 123, 955], (100, 102, 68), (60, 60, 42), 3); text(64, 880, 'GASOLINE', 19, (230, 226, 206)); text(64, 906, '100 OCT.', 19, (230, 226, 206))
    d.rectangle([128, 832, 255, 959], (118, 92, 62))
    for _ in range(11): x, y, t = r.uniform(150, 232), r.uniform(854, 936), r.uniform(0, 3.14); c, s = math.cos(t), math.sin(t); d.polygon([(x + a * c - b2 * s, y + a * s + b2 * c) for a, b2 in ((-9, -13), (9, -13), (9, 13), (-9, 13))], (236, 232, 222), (90, 86, 80)); d.ellipse([x - 3, y - 3, x + 3, y + 3], (170, 36, 30) if r.random() < .5 else (30, 30, 30))
    d.rectangle([256, 832, 511, 959], (134, 126, 90)); [d.line([(256, 832 + i * 16), (511, 832 + i * 16)], (118, 110, 78), 1) for i in range(8)]; text(384, 896, 'U.S.', 60, (58, 56, 42))
    # dials of a jeep and of a roller 256 x 128 at 512,784, a net of leaves at 768,784
    d.rectangle([512, 784, 767, 911], (84, 86, 58)); [(d.ellipse([x - 24, 848 - 24, x + 24, 848 + 24], (22, 22, 20), (150, 148, 130), 2), d.line([(x, 848), (x - 12, 834)], (230, 226, 210), 2), d.arc([x - 18, 830, x + 18, 866], 140, 400, (220, 216, 200), 2)) for x in (556, 640, 712)]
    d.rectangle([768, 784, 1023, 911], (72, 78, 50))
    for _ in range(420): x, y, t, l = r.uniform(768, 1023), r.uniform(784, 911), r.uniform(0, 6.28), r.uniform(6, 20); d.line([(x, y), (min(1023, max(768, x + l * math.cos(t))), min(911, max(784, y + l * math.sin(t))))], [(98, 104, 60), (58, 66, 40), (122, 112, 70), (84, 84, 50)][r.integers(0, 4)], 4)
    c = np.asarray(im, float) / 255; st = smooth(.5, 1, norm01(fnoise(n, 2.6, 871))); f = norm01(fnoise(n, 1.3, 872, lo=22)); spot = smooth(2.1, 2.4, fnoise(n, 1.8, 873, lo=6)); c = mix(c, C(112, 88, 56), st * .22 + spot * .42) * (.9 + .13 * f)[..., None]; save('saarikyltit', c); nrm('saarikyltit', f * .3 + st * .25, 1.3)
if __name__ == '__main__':
    for f in (sys.argv[1:] or ['lehti', 'punos', 'aalto', 'kone', 'runko', 'saarikyltit']): globals()[f](); print(f)
