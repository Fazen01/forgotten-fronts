"""Materials of the desert map: clay smoothed by hand, lime wash, sandstone, Roman stone, palm wood, a mosaic. 1024 = 2.5 m unless said otherwise. Run: python tools/gen/desert.py [names]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from china import *
import china
from desert_tone import tone
_save = save
def save(name, col): _save(name, tone(name, col))
Z = lambda a, k=0: (lambda v: (v - v.mean()) / (v.std() + 1e-9))(G(a, k) if k else a)
def roll(a, wx, wy): return a[(YY.astype(int) + wy.astype(int)) % n, (XX.astype(int) + wx.astype(int)) % n]
def cracks(seed, count, wide, wob=6):
    d, c = worley(n, count, seed); wx, wy = Z(fnoise(n, 2.1, seed + 1, lo=5), 2) * wob, Z(fnoise(n, 2.1, seed + 2, lo=5), 2) * wob; d = roll(d[..., 1] - d[..., 0], wx, wy); return smooth(wide, wide * .2, d), roll(c[..., 0], wx, wy)
def stones(count, seed, r0, r1, power=2.2):
    """Little stones in the clay: height and tone."""
    r = np.random.default_rng(seed); h = np.zeros((n, n)); t = np.zeros((n, n))
    for _ in range(count):
        a = r0 + (r1 - r0) * r.random() ** power; b = a * r.uniform(.6, 1); w = r.uniform(0, 3.14); m = int(a * 1.3) + 2; g = np.arange(-m, m + 1); X, Y = np.meshgrid(g, g); ix = np.ix_((r.integers(0, n) + g) % n, (r.integers(0, n) + g) % n); u, v = X * math.cos(w) + Y * math.sin(w), -X * math.sin(w) + Y * math.cos(w); q = (abs(u / a) ** 2.4 + abs(v / b) ** 2.4) ** (1 / 2.4); on = smooth(1.05, .86, q); h[ix] = np.maximum(h[ix], np.sqrt(np.clip(1 - q * q, 0, 1)) * on * (.4 + .6 * a / r1)); t[ix] = np.where(on > .5, r.random(), t[ix])
    return h, t
def swipes(count, seed, L=(90, 190), W=(26, 44)):
    """Strokes of a flat hand through wet clay: bent bands with the furrows of the fingers."""
    r = np.random.default_rng(seed); h = np.zeros((n, n)); cover = np.zeros((n, n))
    for _ in range(count):
        l, w, a, bend = r.uniform(*L), r.uniform(*W), r.normal(.5, .7), r.uniform(-.9, .9); m = int(l * .75) + int(w) + 4; g = np.arange(-m, m + 1); X, Y = np.meshgrid(g, g); ix = np.ix_((r.integers(0, n) + g) % n, (r.integers(0, n) + g) % n); u, v = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a); v = v - bend * (u / l) ** 2 * l * .8
        on = smooth(1, .75, abs(v) / (w / 2)) * smooth(1, .7, abs(u) / (l / 2)); f = np.cos(v / w * 8 * math.pi) * .30 - smooth(.7, 1, abs(v) / (w / 2)) * -.8 + (u / l) * .5; h[ix] = h[ix] * (1 - on) + f * on; cover[ix] = np.maximum(cover[ix], on)
    return h, cover
def adobe():
    """Walls cut out of the hill or built of clay: smoothed by hand, washed by the few rains, with stones and chopped straw."""
    fine = norm01(fnoise(n, 1.0, 2, lo=26)); mid = norm01(fnoise(n, 2.0, 3, lo=5)); big = norm01(fnoise(n, 2.5, 4, lo=1)); hand, c0 = swipes(420, 5); hand = G(hand, 1.4); st, tone = stones(520, 6, 3, 15); run = norm01(fnoise(n, 1.9, 7, ax=.32, ay=5.5, lo=3)); hair, _ = cracks(8, 34, 2.4, 9); hair *= smooth(.52, .75, mid)
    im = Image.new('L', (n * 2, n * 2), 0); d = ImageDraw.Draw(im); r = np.random.default_rng(9)
    for _ in range(1500): x, y, a, l = r.random() * n * 2, r.random() * n * 2, r.uniform(0, 3.14), 8 + 20 * r.random(); [d.line([(x + sx, y + sy), (x + sx + l * math.cos(a), y + sy + l * math.sin(a))], int(100 + 130 * r.random()), 2) for sx in (0, -2 * n) for sy in (0, -2 * n)]
    straw = np.asarray(im.resize((n, n), Image.LANCZOS), float) / 255; c = mix(C(176, 140, 98), C(210, 176, 128), T(np.clip(mid * .45 + big * .35 + hand * .22 + .12, 0, 1))) * T(.88 + .20 * fine); c = mix(c, C(222, 200, 156), T(straw * .42)); s = smooth(.05, .25, st); c = mix(c, mix(C(150, 126, 100), C(214, 194, 164), T(tone)) * T(.8 + .3 * fine), T(s * .8)); c = mix(c, c * C(214, 190, 164), T(smooth(.55, .92, run) * .55)); c = mix(c, C(96, 70, 48), T(hair * .75)); wash = smooth(.6, .85, big * .6 + run * .4); c = mix(c, C(218, 190, 146) * T(.86 + .2 * fine), T(wash * .35))
    h = hand * 2.4 + mid * 5 + big * 5 + fine * .9 + st * 4.6 + straw * .6 - hair * 3; dark = np.clip((G(h, 10) - h) * .045, -.12, .22); save('adobe', c * T(1 - dark)); nrm('adobe', G(h, .8), .62)
def limewash():
    """Lime painted on clay with a bunch of palm fibre, year after year: soft lumps, brush marks, a flake missing here and there, a breath of blue."""
    fine = norm01(fnoise(n, 1.0, 12, lo=30)); mid = norm01(fnoise(n, 2.0, 13, lo=5)); big = norm01(fnoise(n, 2.5, 14, lo=1)); hand, _ = swipes(260, 15, (120, 260), (40, 70)); hand = G(hand, 2.2); br1 = norm01(fnoise(n, 1.4, 16, ax=5, ay=.35, lo=10)); br2 = norm01(fnoise(n, 1.4, 17, ax=.35, ay=5, lo=10)); br = np.where(big > .5, br1, br2); hair, cell = cracks(18, 260, 1.7, 4); hair *= smooth(.55, .8, norm01(fnoise(n, 2.2, 19, lo=2)))
    e = norm01(G(fnoise(n, 2.6, 20, lo=2), 2)) * .80 + .15 * norm01(fnoise(n, 1.8, 22, lo=16)) + .05 * fine; fl = smooth(.838, .850, e); rim = smooth(.79, .838, e) * (1 - fl); c = mix(C(226, 220, 207), C(249, 246, 238), T(np.clip(br * .45 + mid * .35 + .2 * fine, 0, 1))); c = mix(c, C(206, 214, 218), T(smooth(.62, .9, norm01(fnoise(n, 2.4, 21, lo=1))) * .34)); c = mix(c, C(214, 192, 160), T(smooth(.55, .95, 1 - mid) * .36)); c = mix(c, C(150, 136, 118), T(hair * .5)); clay = mix(C(172, 134, 94), C(204, 168, 122), T(mid)) * T(.84 + .24 * fine); c = mix(c, clay * .55 + C(226, 212, 190) * .45, T(fl)); c *= T(1 - .08 * rim)
    h = hand * 2.0 + mid * 5 + big * 4 + br * 1.3 + fine * .4 - fl * 3.2 - hair * 1.2; save('limewash', c); nrm('limewash', G(h, .8), .55)
def sandrock():
    """Sandstone in thin beds, ochre and rose, with hollows that wind and salt have eaten. 1024 = 5 m, V = up."""
    wob = Z(fnoise(n, 2.6, 31, lo=1), 14) * 15 + Z(fnoise(n, 2.4, 32, lo=6), 7) * 2.6; Y = (YY + wob) % n; r = np.random.default_rng(33); K = 26; e = np.sort((np.arange(K) + (r.random(K) - .5) * .9) / K * n); i = ((Y[..., None] >= e).sum(-1) - 1) % K; a = e[i]; b = np.append(e[1:], e[0] + n)[i]; v = ((Y - a) % n) / ((b - a) % n + 1e-9); hard = r.random(K); tone = r.random(K); fine = norm01(fnoise(n, 1.0, 34, lo=26)); mid = norm01(fnoise(n, 2.0, 35, lo=4)); lam = norm01(fnoise(n, 1.5, 36, ax=.22, ay=5, lo=12))
    d, _ = worley(n, 420, 37); pit = smooth(15, 5, d[..., 0] + (fine - .5) * 5) * smooth(.60, .74, norm01(fnoise(n, 2.0, 38, lo=3))) * smooth(.35, .6, hard)[i]; split, _ = cracks(39, 40, 3.2, 12); split *= smooth(.4, .6, mid); c = mix(C(176, 122, 82), C(214, 170, 118), T(tone[i])); c = mix(c, C(196, 128, 100), T(smooth(.66, .96, np.roll(tone, 5)[i]) * .6)); c = mix(c, C(228, 204, 164), T(smooth(.8, 1, hard)[i] * .55)); c = c * T(.80 + .16 * fine + .18 * lam); c = mix(c, C(120, 78, 54), T(np.clip(pit * .6 + split * .55, 0, 1))); run = norm01(fnoise(n, 1.9, 40, ax=.3, ay=5, lo=3)); c = mix(c, C(92, 66, 52), T(smooth(.62, .95, run) * .32)); c = mix(c, C(230, 200, 154), T(smooth(.7, .95, 1 - v) * hard[i] * .32))
    h = hard[i] * 9 * smooth(0, .18, v) * smooth(1, .8, v) + lam * 2.6 + fine * 1.3 + mid * 6 - pit * 10 - split * 7; save('sandrock', c); nrm('sandrock', G(h, .8), .52)
def forumslab():
    """The square of the Roman town: big slabs of yellow limestone, worn smooth, sand and dry weeds in the joints."""
    r = np.random.default_rng(41); i, e, u, v = grid(4, 3, 42, 4, 1.6, .5, .3); N = 12; tone = r.random(N); fine = norm01(fnoise(n, .9, 43, lo=30)); mid = norm01(fnoise(n, 2.0, 44, lo=6)); big = norm01(fnoise(n, 2.5, 45, lo=1)); body = smooth(5 + 6 * mid, 13 + 6 * mid, e + (fine - .5) * 4); br, cell = cracks(46, 26, 3, 14); br = br * np.isin(i, [1, 4, 6, 10]) * body; pit = smooth(.84, .96, norm01(fnoise(n, .8, 47, lo=44))) * smooth(.4, .7, mid)
    c = mix(C(188, 164, 124), C(222, 202, 164), T(np.clip(tone[i] * .6 + mid * .4, 0, 1))) * T(.86 + .18 * fine); c = mix(c, C(236, 222, 192), T(smooth(.5, .85, big) * smooth(24, 60, e) * .35)); c = mix(c, C(136, 112, 82), T(np.clip(pit * .5 + br * .7, 0, 1))); sand = mix(C(170, 132, 88), C(212, 176, 126), T(fine)) ; c = mix(sand, c, T(body)); drift = smooth(.62, .80, norm01(fnoise(n, 2.4, 48, lo=2)) * .8 + .2 * fine); c = mix(c, sand * 1.04, T(drift * .8))
    im = Image.new('L', (n * 2, n * 2), 0); d = ImageDraw.Draw(im); jj = np.argwhere(body < .2)
    for _ in range(520):
        y, x = jj[r.integers(0, len(jj))] * 2; [d.line([(x, y), (x + 34 * math.cos(q), y + 34 * math.sin(q))], int(120 + 130 * r.random()), 3) for q in r.uniform(0, 6.28, 4)]
    weed = np.asarray(im.resize((n, n), Image.LANCZOS), float) / 255 * smooth(.5, .7, big); c = mix(c, C(150, 134, 76), T(weed * .8)); h = body * (6 + 3 * r.random(N)[i]) - G(smooth(20, 90, e), 14) * -1.2 + fine * .7 - br * 4 - pit * 1.5 + drift * 3 + weed * 2; save('forumslab', c); nrm('forumslab', G(h, .8), .75)
def romanstone():
    """Hewn limestone, golden, 5 courses of half a metre: edges knocked off, holes where the iron clamps were stolen."""
    r = np.random.default_rng(51); i, e, u, v = grid(5, 3, 52, 3, 1.4, .5, .3); N = 15; tone = r.random(N); fine = norm01(fnoise(n, .9, 53, lo=34)); mid = norm01(fnoise(n, 1.9, 54, lo=6)); big = norm01(fnoise(n, 2.5, 55, lo=1)); worn = smooth(.55, .8, norm01(fnoise(n, 2.2, 56, lo=2))); body = smooth(2.5 + 11 * worn * mid, 8 + 16 * worn * mid, e + (fine - .5) * 3); d, _ = worley(n, 900, 57); pit = smooth(9, 3, d[..., 0] + 4 * fine) * smooth(.55, .7, mid); lay = norm01(fnoise(n, 1.6, 58, ax=.25, ay=4, lo=8)); hole = np.zeros((n, n))
    for q in range(11): cx, cy = r.integers(0, n, 2); dx = (XX - cx + n / 2) % n - n / 2; dy = (YY - cy + n / 2) % n - n / 2; hole = np.maximum(hole, smooth(15, 9, np.maximum(abs(dx), abs(dy) * .8) + (fine - .5) * 5))
    c = mix(C(184, 154, 110), C(224, 200, 156), T(np.clip(tone[i] * .55 + mid * .45, 0, 1))) * T(.84 + .14 * fine + .10 * lay); c = mix(c, C(206, 150, 100), T(smooth(.6, .95, big) * .3)); run = norm01(fnoise(n, 1.9, 59, ax=.3, ay=5, lo=3)); c = mix(c, C(112, 92, 72), T(smooth(.58, .95, run) * .42)); c = mix(c, C(126, 98, 70), T(np.clip(pit * .55 + hole * .85, 0, 1))); c = mix(C(120, 94, 66) * T(.8 + .4 * fine), c, T(body)); h = body * 7 + mid * 3 * worn - pit * 2.4 - hole * 8 + lay * 1.2 + fine * .8; save('romanstone', c); nrm('romanstone', G(h, .8), .7)
def opus():
    """Waterproof plaster of a Roman cistern: crushed brick in lime, brown skin where the water stood, white crust."""
    fine = norm01(fnoise(n, 1.0, 61, lo=30)); mid = norm01(fnoise(n, 2.0, 62, lo=5)); big = norm01(fnoise(n, 2.5, 63, lo=1)); st, tone = stones(1500, 64, 2, 9, 1.6); run = norm01(fnoise(n, 1.8, 65, ax=.35, ay=5, lo=3)); fl = smooth(.76, .79, norm01(fnoise(n, 1.9, 66, lo=4)) * .8 + .2 * mid); hair, _ = cracks(67, 40, 2.6, 10); c = mix(C(176, 146, 122), C(208, 184, 158), T(mid)) * T(.84 + .22 * fine); s = smooth(.1, .3, st); c = mix(c, mix(C(166, 96, 72), C(212, 190, 164), T(tone)), T(s * .6)); c = mix(c, C(112, 92, 74), T(smooth(.45, .9, run) * .5)); c = mix(c, C(224, 216, 200), T(smooth(.66, .9, big * .6 + run * .4) * .5)); under = mix(C(140, 116, 90), C(182, 156, 122), T(fine)); c = mix(c, under, T(fl)); c = mix(c, C(74, 60, 50), T(hair * .6)); h = mid * 4 + st * 2 * (1 - fl) - fl * 5 + fine + smooth(.66, .9, big) * 1.6 - hair * 3; save('opus', c); nrm('opus', G(h, .8), .6)
def palmwood():
    """Split trunk of a date palm: coarse threads along the grain (V), grey from the sun, gaps between boards. 1024 = 1.2 m."""
    r = np.random.default_rng(71); W = n / 7; k = (XX // W).astype(int); x = XX / W - k; off = r.random(7); th = norm01(fnoise(n, 1.2, 72, ax=.055, ay=2.2, lo=6)); th2 = norm01(fnoise(n, .8, 73, ax=.03, ay=1.5, lo=20)); mid = norm01(fnoise(n, 2.0, 74, ax=.5, ay=1.6, lo=3)); fine = norm01(fnoise(n, 1.0, 75, lo=30)); edge = np.minimum(x, 1 - x) * W + (th - .5) * 9; gap = smooth(8, 3, edge); c = mix(C(112, 92, 70), C(182, 158, 124), T(np.clip(th * .5 + th2 * .3 + off[k] * .2, 0, 1))); c = mix(c, C(150, 144, 132), T(smooth(.45, .85, mid) * .45)); c = mix(c, C(70, 50, 34), T(np.clip(smooth(.75, .95, 1 - th2) * .5 + gap, 0, 1))); c *= T(.86 + .2 * fine); h = th * 5 + th2 * 3 + np.sin(x * math.pi) * 6 - gap * 12; save('palmwood', c); nrm('palmwood', G(h, .7), .7)
def mosaik():
    """Floor of a Roman house, 2.5 m square: black and white border of waves, inside it a sea with fish; stones of 1.2 cm, gone in places."""
    q = 205; S = 4; im = Image.new('RGB', (q * S, q * S), (222, 212, 188)); d = ImageDraw.Draw(im); K = (44, 42, 46); R_ = (150, 62, 44); O = (206, 146, 66); B = (72, 104, 122); B2 = (120, 150, 158); Gn = (104, 116, 72); R = lambda *a: [v * S for v in a]
    d.rectangle(R(3, 3, 202, 202), K); d.rectangle(R(6, 6, 199, 199), (222, 212, 188))
    for k in range(4):  # running waves round the edge
        for j in range(12):
            x = 14 + j * 16; t = Image.new('L', (q * S, q * S), 0); dd = ImageDraw.Draw(t); dd.pieslice(R(x - 7, 9, x + 9, 25), 180, 360, 255); dd.ellipse(R(x + 1, 13, x + 9, 21), 0); dd.rectangle(R(x - 8, 17, x + 9, 21), 255); dd.ellipse(R(x - 1, 12, x + 6, 19), 0); im.paste(K, mask=t.rotate(90 * k))
    d.rectangle(R(24, 24, 181, 181), K); d.rectangle(R(27, 27, 178, 178), (222, 212, 188))
    for a in range(27, 178, 9):  # plait
        for k, (x0, y0, w, h_) in enumerate(((a, 28, 9, 10), (a, 167, 9, 10), (28, a, 10, 9), (167, a, 10, 9))): c1, c2 = ((R_, O) if (a // 9 + k) % 2 else (B, B2)); d.ellipse(R(x0 - 1, y0, x0 + w, y0 + h_), K); d.ellipse(R(x0, y0 + 1, x0 + w - 1, y0 + h_ - 1), c1); d.ellipse(R(x0 + 2, y0 + 3, x0 + w - 3, y0 + h_ - 3), c2)
    d.rectangle(R(40, 40, 165, 165), K); d.rectangle(R(42, 42, 163, 163), (206, 206, 190))
    for y in range(50, 162, 11): [d.arc(R(x + (y // 11 % 2) * 7, y, x + 11 + (y // 11 % 2) * 7, y + 6), 200, 340, B2, S) for x in range(40, 158, 15)]
    def fish(cx, cy, L, a, body, back):
        t = Image.new('RGBA', (q * S, q * S), (0, 0, 0, 0)); e = ImageDraw.Draw(t); P = lambda pts: [((cx + x * L) * S, (cy + y * L) * S) for x, y in pts]; o = [(-.5, 0), (-.30, -.16), (0, -.21), (.28, -.12), (.44, -.03), (.62, -.2), (.60, 0), (.62, .2), (.44, .03), (.28, .12), (0, .19), (-.30, .13)]; e.polygon(P(o), body + (255,)); e.polygon(P([(-.5, 0), (-.30, -.16), (0, -.21), (.28, -.12), (.44, -.03), (.2, -.05), (-.2, -.05)]), back + (255,)); e.polygon(P([(-.1, -.19), (.08, -.34), (.2, -.16)]), back + (255,)); e.line(P(o + o[:1]), K + (255,), S * 2); e.ellipse([(cx - .36 * L) * S - S * 1.5, (cy - .04 * L) * S - S * 1.5, (cx - .36 * L) * S + S * 1.5, (cy - .04 * L) * S + S * 1.5], (240, 236, 220, 255)); e.line(P([(-.22, -.1), (-.18, 0), (-.22, .1)]), K + (255,), S); t = t.rotate(a, center=(cx * S, cy * S), resample=Image.BICUBIC); im.paste(t, mask=t)
    fish(74, 66, 44, 8, O, R_); fish(132, 78, 40, 200, B2, B); fish(68, 116, 36, -28, (196, 176, 140), Gn); fish(104, 100, 52, 25, O, B); fish(138, 128, 42, 170, (208, 168, 120), R_); fish(92, 146, 40, 4, B2, K)
    a = np.asarray(im.resize((q, q), Image.BOX), float) / 255; r = np.random.default_rng(81); P = n / q; wx, wy = Z(fnoise(n, 2.4, 82, lo=3), 3) * 1.6, Z(fnoise(n, 2.4, 83, lo=3), 3) * 1.6; X, Y = (XX + wx) % n / P, (YY + wy) % n / P; k, j = X.astype(int) % q, Y.astype(int) % q; ox, oy = r.uniform(-.1, .1, (q, q)), r.uniform(-.1, .1, (q, q)); x, y = X % 1 - .5 - ox[j, k], Y % 1 - .5 - oy[j, k]; e = np.maximum(abs(x), abs(y)); on = smooth(.50, .36, e); fine = norm01(fnoise(n, 1.0, 84, lo=30)); big = norm01(fnoise(n, 2.4, 85, lo=2)); c = a[j, k] * T(.80 + .28 * r.random((q, q))[j, k]); c = mix(c, C(190, 168, 132), T(.16 + .2 * smooth(.4, .8, big))); mort = C(150, 134, 112) * T(.8 + .3 * fine); lost = smooth(.80, .81, norm01(fnoise(q, 1.9, 86, lo=2)) + .10 * r.random((q, q)))[j, k]; c = mix(mort, c, T(on * (1 - lost))); sand = mix(C(178, 140, 96), C(214, 178, 128), T(fine)); dr = smooth(.66, .86, big * .8 + fine * .2); c = mix(c, sand, T(np.clip(dr * .75 + lost * .35, 0, 1))); h = on * (1 - lost) * 2.2 + fine * .5 + dr * 1.2; save('mosaik', c); nrm('mosaik', G(h, .6), .7)
def basar():
    """One sheet for the market: two striped awnings, two flat-woven carpets, a blue door with nails, glazed tiles, baskets of spices and dates seen from above."""
    K = 2; W = 1024 * K; im = Image.new('RGB', (W, W), (200, 190, 170)); d = ImageDraw.Draw(im); r = np.random.default_rng(91); R = lambda a, b, c, e, f: d.rectangle([a * K, b * K, c * K - 1, e * K - 1], fill=f); P = lambda q, f: d.polygon([(x * K, y * K) for x, y in q], fill=f)
    for ox, a, b, thin in ((0, (164, 44, 36), (232, 218, 188), (214, 150, 60)), (512, (38, 62, 112), (230, 222, 200), (96, 142, 168))):
        x = 0; k = 0
        while x < 512: w = 46 if k % 2 == 0 else 39; R(ox + x, 0, ox + min(512, x + w), 512, a if k % 2 == 0 else b); (k % 2) and R(ox + x + 17, 0, ox + min(512, x + 22), 512, thin); x += w; k += 1
    def kilim(ox, oy, base, c1, c2, c3, c4):
        R(ox, oy, ox + 256, oy + 512, base); 
        for i in range(32): R(ox + i * 8 + 2, oy, ox + i * 8 + 5, oy + 12, (226, 214, 186)); R(ox + i * 8 + 2, oy + 500, ox + i * 8 + 5, oy + 512, (226, 214, 186))
        for y0, h, bg in ((14, 26, c1), (472, 26, c1)):
            R(ox, oy + y0, ox + 256, oy + y0 + h, bg); [P([(ox + i * 32, oy + y0 + h), (ox + i * 32 + 16, oy + y0 + 3), (ox + i * 32 + 32, oy + y0 + h)], c3) for i in range(8)]
        R(ox + 8, oy + 44, ox + 248, oy + 468, c2); R(ox + 16, oy + 52, ox + 240, oy + 460, base)
        for j in range(4):
            cy = oy + 104 + j * 102; cx = ox + 128
            for k, c in ((96, c1), (76, c3), (58, base), (42, c4), (24, c3), (10, c1)): st = 8; q = [(cx - k + (st * (t // 1)), 0) for t in ()]; P([(cx - k, cy), (cx, cy - k * .5), (cx + k, cy), (cx, cy + k * .5)], c)
            for sx in (-1, 1): [P([(cx + sx * 106, cy + dy - 12), (cx + sx * 92, cy + dy), (cx + sx * 106, cy + dy + 12)], c4) for dy in (-34, 0, 34)]
    kilim(0, 512, (142, 34, 30), (32, 44, 78), (222, 200, 156), (212, 140, 50), (70, 96, 84)); kilim(256, 512, (36, 52, 88), (150, 44, 34), (226, 208, 170), (206, 132, 62), (232, 220, 190))
    B1, B2, N = (46, 118, 158), (36, 98, 136), (34, 34, 38); R(512, 512, 768, 1024, B1); [R(512 + i * 32, 512, 512 + i * 32 + 2, 1024, (24, 70, 100)) for i in range(9)]
    for y in (548, 700, 852, 984): R(512, y, 768, y + 20, B2); [d.ellipse([(526 + i * 25.5 - 5) * K, (y + 5) * K, (526 + i * 25.5 + 5) * K, (y + 15) * K], fill=N) for i in range(10)]
    for cx in (640,): [d.ellipse([(cx + rr * math.cos(t) - 4) * K, (776 + rr * math.sin(t) - 4) * K, (cx + rr * math.cos(t) + 4) * K, (776 + rr * math.sin(t) + 4) * K], fill=N) for rr, m in ((62, 20), (38, 14), (14, 6)) for t in np.arange(m) * 6.2832 / m]
    R(626, 906, 654, 912, N); d.ellipse([628 * K, 900 * K, 652 * K, 930 * K], outline=N, width=4 * K)
    for i in range(4):
        for j in range(4):
            x, y = 768 + i * 64, 512 + j * 64; R(x, y, x + 64, y + 64, (226, 222, 206)); cx, cy = x + 32, y + 32; [P([(cx + 30 * math.cos(a), cy + 30 * math.sin(a)), (cx + 11 * math.cos(a + .39), cy + 11 * math.sin(a + .39)), (cx, cy), (cx + 11 * math.cos(a - .39), cy + 11 * math.sin(a - .39))], (30, 92, 140) if k % 2 else (38, 128, 118)) for k in range(8) for a in [k * math.pi / 4]]; d.ellipse([(cx - 6) * K, (cy - 6) * K, (cx + 6) * K, (cy + 6) * K], fill=(212, 160, 60)); [P([(x + sx * 64, y + sy * 64), (x + sx * 64 + (12 if sx == 0 else -12), y + sy * 64), (x + sx * 64, y + sy * 64 + (12 if sy == 0 else -12))], (30, 92, 140)) for sx in (0, 1) for sy in (0, 1)]; d.rectangle([x * K, y * K, (x + 64) * K - 1, (y + 64) * K - 1], outline=(160, 154, 138), width=K)
    cols = [(196, 84, 28), (214, 160, 36), (120, 34, 26), (98, 58, 30)]
    for i in range(2):
        for j in range(2): x, y = 768 + i * 128, 768 + j * 128; R(x, y, x + 128, y + 128, (112, 88, 58)); [d.ellipse([(x + 64 - q) * K, (y + 64 - q) * K, (x + 64 + q) * K, (y + 64 + q) * K], fill=f) for q, f in ((62, (168, 136, 88)), (57, (128, 98, 60)), (53, cols[i * 2 + j]))]
    c = np.asarray(im.resize((1024, 1024), Image.LANCZOS), float) / 255; f = norm01(fnoise(1024, .9, 92, lo=40)); g = norm01(fnoise(1024, 2.2, 93, lo=2)); y, x = np.mgrid[0:1024, 0:1024]; weave = .5 + .25 * np.sin(x * 2.1) + .25 * np.sin(y * 2.1); cloth = (((y < 512) | (x < 512)) * 1.)[..., None]; big = np.zeros((1024, 1024))
    for q in range(2600): px, py = r.integers(778, 1014, 2); big[py:py + 5, px:px + 4] = r.random()
    c = c * (1 - .16 * cloth * weave[..., None]) * (.84 + .16 * f + .12 * g)[..., None]; sp = ((y >= 768) & (x >= 768)); c = np.where((sp & (np.hypot((x - 768) % 128 - 64, (y - 768) % 128 - 64) < 52))[..., None], c * (.72 + .5 * big)[..., None], c); door = ((x >= 512) & (x < 768) & (y >= 512)); wear = smooth(.66, .86, norm01(fnoise(1024, 1.9, 94, ax=5, ay=.6, lo=6))) * door; c = mix(c, C(150, 128, 100), (wear * .6)[..., None]); c = mix(c, C(196, 176, 146), (smooth(.55, .95, g) * .10)[..., None]); save('basar', c); nrm('basar', weave * .5 * cloth[..., 0] + f * .5 - wear * .8, .5)
if __name__ == '__main__':
    F = dict(adobe=adobe, limewash=limewash, sandrock=sandrock, forumslab=forumslab, romanstone=romanstone, opus=opus, palmwood=palmwood, mosaik=mosaik, basar=basar)
    for q in sys.argv[1:] or F: F[q](); print(q)
