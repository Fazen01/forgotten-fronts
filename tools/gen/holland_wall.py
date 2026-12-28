"""Walls and roofs of the Dutch town: small hand-made bricks with pale joints, curved pantiles, thatch of reed with moss, and a sheet with signs. python tools/gen/holland_wall.py [brick tile reed signs]"""
import os, sys, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd
from burma_wall import N, xx, yy, fn, sm, mix, C, save
def brick():
    """Cross bond: a row of long sides, a row of heads. 32 courses in 1.66 m. Tints in the game turn it brown, yellow or purple."""
    R, r = 32, np.random.default_rng(8101); H = N / R; n1, n2, n3, n4 = fn(2.1, 8102), fn(1.4, 8103, 8), fn(.8, 8104, 80), fn(2.0, 8105, 3); w = (fn(1.8, 8106, 10) - .5) * 4; w2 = (fn(1.8, 8107, 10) - .5) * 4; y = (yy + w) % N; j = np.floor(y / H).astype(int) % R; head = j % 2 == 1; W = np.where(head, 64., 128.); x = (xx + w2 + np.where(head, 32, np.where(j % 4 == 0, 0, 64))) % N; i = np.floor(x / W).astype(int); u, v = x - i * W, y - j * H; d = np.minimum(np.minimum(u, W - u), np.minimum(v, H - v) * 1.0); K = (j * 16 + i) % 512
    tone, hue, out = r.random(512)[K], r.random(512)[K], r.normal(0, 1, 512)[K]; e = sm(1.2, 4.4, d + 1.8 * (n3 - .5) + 1.0 * (n2 - .5)); c = np.where((hue < .55)[..., None], C(148, 82, 62), np.where((hue < .80)[..., None], C(130, 68, 54), np.where((hue < .93)[..., None], C(168, 108, 78), C(100, 64, 58)))); c = c * (.76 + .42 * tone)[..., None] * (.84 + .30 * n2)[..., None] * (.94 + .12 * n3)[..., None]
    lime = mix(C(142, 132, 114), C(184, 174, 154), n2) * (.92 + .14 * n3)[..., None]; lime = mix(lime, C(112, 104, 88), sm(.55, .85, n4) * .7); c = lime + (c - lime) * e[..., None]; run = sm(.60, .88, nd.gaussian_filter(fn(1.9, 8108, 2), (30, 2), mode='wrap')); c = c * (1 - .16 * sm(.5, .9, n1) - .10 * run)[..., None]; bloom = sm(.70, .92, fn(1.9, 8109, 3)); c = mix(c, C(210, 196, 176), bloom * .22)
    save('hl_brick', c, .62 * e + .05 * out * e + .08 * n2 * e + .05 * n3, 5.5)
def tile():
    """Pantiles: every tile a wave, the next one lies over its edge. 8 wide, 5 high."""
    A, B = 8, 5; W, H = N / A, N / B; r = np.random.default_rng(8121); n1, n2, n3, n4 = fn(2.0, 8122), fn(1.4, 8123, 7), fn(.8, 8124, 70), fn(1.9, 8125, 3); j = np.floor(yy / H).astype(int); i = np.floor(xx / W).astype(int); K = j * A + i; dx, dy, tone, hue = r.normal(0, 1.6, 40)[K], r.normal(0, 3.0, 40)[K], r.random(40)[K], r.random(40)[K]
    u, v = (xx - i * W + dx) / W, (yy - j * H + dy) / H; wave = .5 + .5 * np.cos((u - .28) * 2 * math.pi); wave = wave ** .8; lip = sm(1.0, .955, v); over = sm(.965, .99, u); h = .62 * wave + .26 * v + .10 * over; shade = 1 - .55 * sm(.10, .0, v) * (v >= 0) - .45 * sm(.93, .985, u) * (1 - over); low = sm(.62, .0, wave)
    c = np.where((hue < .6)[..., None], C(176, 88, 52), np.where((hue < .85)[..., None], C(152, 70, 46), C(194, 112, 70))) * (.78 + .36 * tone)[..., None] * (.86 + .24 * n2)[..., None] * (.95 + .10 * n3)[..., None]; c = c * shade[..., None] * (1 - .46 * low)[..., None]; c = c * (1 - .35 * (1 - lip))[..., None]; moss = sm(.60, .80, n4 * .55 + .25 * low + .20 * n3) ; c = mix(c, mix(C(74, 82, 38), C(128, 132, 74), n2), moss * .62); soot = sm(.55, .9, n1); c = c * (1 - .22 * soot)[..., None]; lich = sm(.80, .84, fn(1.2, 8126, 14)); c = mix(c, C(196, 184, 146), lich * .38); save('hl_tile', c, h + .03 * n3 + .03 * moss * n2, 16)
def reed():
    """Thatch: stalks of reed combed downwards, cut in soft waves, grey from the weather, moss in the damp places. V = up."""
    r = np.random.default_rng(8141); g = [nd.gaussian_filter(r.normal(size=(N, N)), (l, w), mode='wrap') for l, w in ((34, 1.0), (16, .8), (70, 2.6))]; g = [q / q.std() for q in g]; n1, n2, n3 = fn(2.0, 8142), fn(1.5, 8143, 5), fn(.8, 8144, 60); s = .5 * g[0] + .35 * g[1] + .4 * g[2]; rows = (yy + 16 * (fn(1.9, 8145, 2) - .5)) / (N / 4); f = rows % 1; edge = sm(.0, .10, f) ; h = .5 + .13 * s + .10 * f + .10 * n1; c = mix(C(74, 62, 46), C(172, 150, 114), np.clip(.46 + .19 * s + .22 * (n2 - .5), 0, 1)); c = mix(c, C(132, 130, 122), sm(.35, .8, n1) * .45); c = c * (.80 + .20 * edge)[..., None]; moss = sm(.62, .80, .7 * fn(1.9, 8146, 2) + .3 * n2); c = mix(c, mix(C(66, 78, 32), C(122, 128, 58), np.clip(.5 + .25 * g[1], 0, 1)), moss * .72); c = c * (.92 + .16 * n3)[..., None]; save('hl_reed', c, h + .08 * moss * n2, 7)
F_ = {k: '/usr/share/fonts/truetype/' + v for k, v in {'serif': 'dejavu/DejaVuSerif-Bold.ttf', 'sans': 'dejavu/DejaVuSans-Bold.ttf'}.items()}
def signs():
    """Painted boards: shops, inn, brickworks, name of the town, blue street names, house numbers, a poster, a weathered list of prices."""
    im = Image.new('RGB', (1024, 1024), (60, 50, 40)); d = ImageDraw.Draw(im); q = np.random.default_rng(8161)
    def board(x0, y0, x1, y1, bg, fg, lines, font='serif', edge=None, size=None, gap=1.12):
        d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=bg); w, h = x1 - x0, y1 - y0
        if edge: [d.rectangle((x0 + k, y0 + k, x1 - 1 - k, y1 - 1 - k), outline=edge) for k in range(7, 11)]
        s = size or int((h - 26) / len(lines) / gap)
        while s > 8 and max(d.textlength(t, font=ImageFont.truetype(F_[font], s)) for t in lines) > w - 44: s -= 1
        f = ImageFont.truetype(F_[font], s); H = s * gap * len(lines)
        for k, t in enumerate(lines): d.text((x0 + w / 2 + 2, y0 + h / 2 - H / 2 + s * gap * (k + .5) + 2), t, font=f, fill=tuple(int(c * .45) for c in bg), anchor='mm'); d.text((x0 + w / 2, y0 + h / 2 - H / 2 + s * gap * (k + .5)), t, font=f, fill=fg, anchor='mm')
    L = [('BAKKERIJ', (38, 70, 52), (232, 206, 130)), ('SLAGERIJ', (120, 34, 30), (240, 228, 204)), ('CAFÉ DE ZWAAN', (34, 40, 58), (236, 214, 150)), ('KRUIDENIER', (214, 200, 168), (70, 40, 28)), ('HOTEL DE BRUG', (232, 224, 204), (40, 62, 92)), ('SMEDERIJ', (52, 48, 46), (206, 198, 184)), ('SCHEEPSWERF', (190, 176, 146), (40, 48, 60)), ('BOEKHANDEL', (76, 46, 30), (228, 200, 142))]
    for k, (t, bg, fg) in enumerate(L): x, y = (k % 2) * 512, (k // 2) * 96; board(x, y, x + 512, y + 96, bg, fg, [t], edge=fg)
    board(0, 384, 1024, 496, (206, 196, 174), (52, 44, 38), ['STEENFABRIEK  DE  HOOP'], 'sans'); board(0, 496, 512, 624, (28, 58, 104), (238, 236, 226), ['VEERDAM'], 'sans', (238, 236, 226)); board(512, 496, 1024, 560, (28, 58, 104), (238, 236, 226), ['GRACHTSTRAAT'], 'sans', (238, 236, 226)); board(512, 560, 1024, 624, (28, 58, 104), (238, 236, 226), ['MARKTPLEIN'], 'sans', (238, 236, 226))
    board(0, 624, 512, 752, (236, 226, 196), (150, 34, 30), ['BRUG', 'max. 3 TON'], 'sans', (150, 34, 30)); board(512, 624, 1024, 752, (222, 210, 180), (60, 44, 34), ['VERSE MELK', 'EIEREN  APPELS'], 'serif', (60, 44, 34)); [board(k * 128, 752, k * 128 + 128, 848, (30, 54, 92), (240, 238, 230), [str(n)], 'sans', (240, 238, 230)) for k, n in enumerate((3, 7, 12, 16, 21, 24, 35, 48))]
    board(0, 848, 256, 1024, (232, 220, 188), (44, 74, 60), ['KAAS', 'MARKT'], 'serif', (44, 74, 60)); board(256, 848, 512, 1024, (198, 90, 40), (246, 234, 208), ['CIRCUS', 'in de', 'STAD'], 'serif', (246, 234, 208)); board(512, 848, 1024, 1024, (60, 78, 66), (226, 216, 190), ['MOLEN DE ZWALUW', 'ANNO 1743'], 'serif', (226, 216, 190))
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(.6))).astype(float) / 255; n1, n2, n3 = fn(1.8, 8162, 3), fn(1.2, 8163, 14), fn(.7, 8164, 80); a = a * (.80 + .28 * n1)[..., None]; a = mix(a, C(120, 104, 82), sm(.70, .84, n2 * .7 + n3 * .3) * .75); a = mix(a, C(96, 58, 34), sm(.82, .95, n1) * .35); save('hl_signs', a, .5 + .05 * n3 - .06 * sm(.70, .84, n2 * .7 + n3 * .3), 4)
def paint():
    """Painted wood without any pattern: brush strokes along the grain, fine cracks, a few chips down to the grey wood. White, so that tints turn it into every colour of the town."""
    s = lambda k, a, b: nd.gaussian_filter(np.random.default_rng(k).random((N, N)), (a, b), mode='wrap'); u = lambda v: (v - v.min()) / (v.max() - v.min()); grain, brush, n1, n2, n3 = u(s(8171, 42, .8)), u(s(8172, 90, 3.2)), fn(2.0, 8173), fn(1.3, 8174, 10), fn(.8, 8175, 70)
    c = np.ones((N, N, 3)) * (.80 + .10 * brush + .07 * (grain - .5) + .07 * (n1 - .5))[..., None] * np.array([1., .995, .985]); crack = sm(.80, .90, grain) * sm(.45, .75, n2); c = c * (1 - .22 * crack)[..., None]; chip = sm(.80, .86, n2 * .62 + grain * .22 + n3 * .22); wood = mix(C(108, 92, 74), C(150, 134, 112), grain); c = mix(c, wood, chip * .9); c = mix(c, C(150, 138, 118), sm(.55, .95, fn(1.9, 8176, 3)) * .22)
    save('hl_paint', c, .5 + .10 * (grain - .5) + .06 * (brush - .5) - .12 * chip - .10 * crack, 3.5)
if __name__ == '__main__':
    G = {'brick': brick, 'tile': tile, 'reed': reed, 'signs': signs, 'paint': paint}
    for k in sys.argv[1:] or G: G[k]()
