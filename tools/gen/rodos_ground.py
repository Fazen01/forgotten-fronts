"""Ground and walls of the Greek island: dry straw-coloured grass on grey stone, red earth under the olives, beach pebbles, lanes of flat stones with white painted joints, black and white pebble pictures, dry stone walls, honey-coloured castle blocks. python tools/gen/rodos_ground.py [reg track soil earth rock sand bed pave mosaic wall block]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desert_ground as D, desert_tone as Q, numpy as np
from desert_ground import *
from PIL import Image, ImageDraw
H = Q.H
Q.TONE.update({
    #            light parts        dark parts        how much of the pattern's contrast stays
    'gr_reg': (H(45, .19, .77), H(52, .25, .45), 1.05),      # dry grass, grey stones, pale earth
    'gr_track': (H(40, .12, .85), H(33, .17, .69), 1.0),
    'gr_soil': (H(23, .30, .62), H(18, .36, .42), 1.0),       # the red earth of the olive groves
    'gr_earth': (H(44, .42, .84), H(30, .42, .52), 1.0),      # stubble
    'gr_rock': (H(42, .07, .82), H(34, .13, .50), 1.05),      # grey limestone
    'gr_sand': (H(40, .20, .93), H(34, .26, .78), .9),
    'gr_bed': (H(38, .08, .88), H(28, .16, .46), 1.1),
    'gr_pave': (H(42, .10, .84), H(36, .15, .58), 1.0),
    'gr_wall': (H(39, .15, .82), H(30, .22, .44), 1.05),
    'gr_block': (H(41, .27, .91), H(34, .36, .70), 1.0),
})
Q.KEEP.update(g_reg=.6, g_rock=.5, g_bed=.6, g_soil=.5, g_earth=.6, g_pave=.5, g_wall=.6, g_block=.5)
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = lambda n: np.asarray(Image.open(os.path.join(HERE, '..', '..', 'public', 'assets', 'textures', n + '.webp')).convert('RGB')).astype(np.float64) / 255
def again(new, old, f=None): a = TEX(old); a = f(a) if f else a; save(new, Q.tone(new, a)); print(new, 'from', old, flush=True)
def strokes(seed, count, lo, hi, wide, bend=.3, turn=None):
    """Stalks lying about: a picture of how much of each spot they cover, and one of how light they are."""
    r = np.random.default_rng(seed); a, t = Image.new('L', (N, N)), Image.new('L', (N, N)); da, dt = ImageDraw.Draw(a), ImageDraw.Draw(t)
    for _ in range(count):
        x, y, L, g = r.uniform(0, N), r.uniform(0, N), r.uniform(lo, hi), r.uniform(0, 6.283) if turn is None else r.normal(turn, .35); q = r.normal(0, bend); P = [(x, y)]
        for k in range(4): x += math.cos(g + q * k) * L / 4; y += math.sin(g + q * k) * L / 4; P.append((x, y))
        c = int(r.uniform(110, 255)); w = max(1, round(r.uniform(.7, 1.4) * wide))
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                if any(-9 < px + ox < N + 9 and -9 < py + oy < N + 9 for px, py in P): z = [(px + ox, py + oy) for px, py in P]; da.line(z, fill=255, width=w); dt.line(z, fill=c, width=w)
    return GF(np.asarray(a) / 255., .55), np.asarray(t) / 255.
def reg():
    """The hills: thin pale earth, grey stones, dry grass that has fallen over, a little thyme."""
    r = np.random.default_rng(6111); col, h = dust(6112); col, h = lay(col, h, r, ((3600, 2, 5, .10), (1300, 5, 12, .22), (150, 12, 26, .42), (16, 26, 44, .6)), 6115); n = norm01(fnoise(N, 2.2, 6117, lo=2))
    for q, (cnt, lo, hi, w, k) in enumerate(((5200, 20, 60, 1.6, .75), (4200, 26, 80, 1.8, .9))):
        a, t = strokes(6120 + q, cnt, lo, hi, w); a = a * smooth(.30, .62, n + .12 * q) * k; sh = np.roll(np.roll(GF(a, 1.4), 2, 0), 2, 1) * (1 - a); col = col * (1 - .45 * sh)[..., None]; col = mix(col, mix(C(150, 116, 60), C(246, 220, 158), t), a); h = h + a * (.05 + .05 * t)
    a, t = strokes(6130, 2600, 5, 13, 3.0); a = a * smooth(.60, .78, norm01(fnoise(N, 2.0, 6131, lo=4))) * .8; col = mix(col, mix(C(74, 82, 52), C(150, 154, 112), t), a); h = h + a * .06; done('gr_reg', np.clip(col, 0, 1), h, 5.5, .9)
def earth_g():
    """A mown field: stubble in rows, straw, red earth between."""
    b, h = earth(6141, C(120, 74, 50), C(182, 124, 84), .8); a, t = strokes(6142, 5200, 14, 60, 1.7, .15, .1); sh = np.roll(GF(a, 1.6), 2, 0) * (1 - a); b = b * (1 - .4 * sh)[..., None]; b = mix(b, mix(C(170, 128, 62), C(250, 224, 156), t), a * .85); h = h * .7 + a * .12; Y = np.arange(N)[:, None] / N; row = .5 + .5 * np.cos(Y * 2 * np.pi * 14); g, t2 = strokes(6144, 9000, 5, 11, 2.2, .1); g = g * smooth(.55, .85, row); b = mix(b, mix(C(140, 104, 56), C(236, 206, 140), t2), g * .8); h = h + g * .12; done('gr_earth', np.clip(b, 0, 1), h, 5.5)
def soil_g():
    """Red earth hoed under the trees: crumbs, grey leaves of the olive, a few black fruits, grey stones."""
    b, h = earth(6151, C(104, 52, 34), C(168, 92, 60), 1.1); b, h = lay(b, h * .8, np.random.default_rng(6152), ((800, 3, 8, .14), (90, 8, 18, .30)), 6153)
    for q, (c0, c1) in enumerate(((C(104, 104, 78), C(176, 178, 146)), (C(140, 112, 76), C(206, 180, 132)))): a, t = strokes(6156 + q, 1900, 7, 13, 3.2, .1); b = b * (1 - .35 * np.roll(GF(a, 1.5), 2, 0) * (1 - a))[..., None]; b = mix(b, mix(c0, c1, t), a * .9); h = h + a * .05
    done('gr_soil', np.clip(b, 0, 1), h, 6.)
def bed_g():
    """The beach below the monastery: pebbles the sea has made round, grey, white, rust and black."""
    r = np.random.default_rng(6161); D.TONES[:] = np.array([[196, 192, 184], [150, 150, 150], [232, 228, 218], [104, 106, 112], [176, 134, 110], [214, 204, 186], [128, 124, 118], [188, 186, 190]]) / 255.; col, h = dust(6162); col = col * .7; col, h = lay(col, h, r, ((4200, 5, 11, .22), (3000, 10, 20, .36), (900, 18, 34, .52), (70, 34, 54, .7)), 6165, ring=.6); done('gr_bed', col, h, 6.)
def cells(count, seed, flat=1.0):
    """Flat stones fitted together: which stone, how far to its edge (in pixels), and a value for each stone. flat > 1: longer than high."""
    r = np.random.default_rng(seed); P = r.uniform(0, 1, (count, 2)); G = np.stack(np.meshgrid(np.arange(160) / 160, np.arange(160) / 160), -1).reshape(-1, 2)
    for _ in range(2):  # pushed apart a little, so that no stone becomes a splinter
        D_ = (G[:, None] - P[None] + .5) % 1 - .5; w = np.argmin((D_[..., 0]) ** 2 + (D_[..., 1] * flat) ** 2, 1); P = np.array([(P[i] + D_[w == i, i].mean(0) * .7) % 1 if (w == i).any() else P[i] for i in range(count)])
    from scipy.spatial import cKDTree
    ax = np.array([1., flat]); wx, wy = (GF(norm01(fnoise(N, 1.9, seed + 1, lo=6)), 4) - .5) * .034, (GF(norm01(fnoise(N, 1.9, seed + 2, lo=6)), 4) - .5) * .034; Y, X = np.mgrid[0:N, 0:N] / N; pts = np.concatenate([(P + [i, j]) for i in (-1, 0, 1) for j in (-1, 0, 1)]) * ax; T_ = cKDTree(pts); d, k = T_.query(np.stack([(X + wx) * ax[0], (Y + wy) * ax[1]], -1).reshape(-1, 2), k=3); a, b = pts[k[:, 0]], pts[k[:, 1]]; c = pts[k[:, 2]]; p = np.stack([(X + wx) * ax[0], (Y + wy) * ax[1]], -1).reshape(-1, 2)
    e = lambda q: ((d[:, q] ** 2 - d[:, 0] ** 2) / (2 * np.linalg.norm(pts[k[:, q]] - a, axis=1) + 1e-9)); m = np.minimum(e(1), e(2)) * N; return (k[:, 0] % count).reshape(N, N), m.reshape(N, N), r.random((count, 4))
def pave():
    """A lane: flat grey stones of all sizes, and every spring somebody paints the joints white. One picture is two and a half metres."""
    k, e, v = cells(46, 6171); n1, n2, n3 = norm01(fnoise(N, 1.8, 6172, lo=8)), norm01(fnoise(N, 1.1, 6173, lo=50)), norm01(fnoise(N, 2.3, 6174, lo=2)); e = e + (GF(n1, 3) - .5) * 14 + 5; on = smooth(17, 20, e); T_ = np.array([[150, 146, 138], [176, 170, 158], [128, 126, 122], [192, 182, 164], [160, 150, 140]]) / 255.; c = T_[(v[k][..., 0] * 5).astype(int)] * (.86 + .22 * v[k][..., 1])[..., None]; c = c * (.80 + .26 * n1 + .16 * n2)[..., None]; dome = np.sqrt(np.clip(1 - (1 - np.clip((e - 17) / 26, 0, 1)) ** 2, 0, 1)); tx, ty = v[k][..., 2] - .5, v[k][..., 3] - .5; Y, X = np.mgrid[0:N, 0:N] / N; h = .45 + .22 * dome + .05 * n1 + .02 * n2
    worn = smooth(.50, .82, n3 * .55 + n1 * .45); lime = mix(C(238, 236, 228), C(196, 186, 168), worn[..., None][..., 0]); joint = 1 - on; edge = smooth(24, 18, e) * on * (1 - worn) * .55; c = mix(c, C(232, 228, 218), edge); c = mix(c, lime * (.92 + .1 * n2)[..., None], joint); h = h - joint * .02; c = c * (1 - .22 * smooth(4, 0, np.abs(e - 18)) * worn)[..., None]
    lum = c.copy(); col = np.clip(lum, 0, 1); cav = np.clip((GF(h, 6) - h) * .9, -.1, .4); col = np.clip(col * (1 - cav)[..., None], 0, 1); dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 5; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 5; z = 1 / np.sqrt(1 + dx ** 2 + dy ** 2); save('gr_pave', col); save('gr_pave_n', np.stack([-dx * z * .5 + .5, .5 + dy * z * .5, norm01(h)], -1)); print('gr_pave', (col.mean((0, 1)) * 255).round(), flush=True)
def mosaic():
    """Black and white beach pebbles set on edge in patterns: diamonds with a flower inside, a wave between two lines. One picture is two metres."""
    count = 5200; k, e, v = cells(count, 6181); 
    from scipy.ndimage import mean as mean_
    Y, X = np.mgrid[0:N, 0:N] / N; cx, cy = [np.zeros(count) for _ in range(2)]; ang = lambda q: np.angle(np.bincount(k.ravel(), np.cos(q * 6.2832).ravel(), count) + 1j * np.bincount(k.ravel(), np.sin(q * 6.2832).ravel(), count)) / 6.2832 % 1; px, py = ang(X), ang(Y)
    u, w = (px * 2) % 1 - .5, (py * 2) % 1 - .5; dia = np.abs(u) + np.abs(w); r_ = np.hypot(u, w); th = np.arctan2(w, u); flower = r_ < .10 + .13 * np.abs(np.cos(th * 2)); line = np.abs(dia - .43) < .035; core = r_ < .045; black = (line | (flower & ~core)); u2, w2 = (px * 2 + .5) % 1 - .5, (py * 2 + .5) % 1 - .5; r2 = np.hypot(u2, w2); black |= (np.abs(r2 - .16) < .028) | (r2 < .05)
    B = black[k]; c = np.where(B[..., None], C(58, 58, 62), C(224, 218, 204)) * (.78 + .34 * v[k][..., 0])[..., None]; rust = (v[k][..., 1] > .95); c = np.where(rust[..., None], C(166, 104, 78) * (.8 + .3 * v[k][..., 0])[..., None], c); on = smooth(.8, 2.4, e); dome = np.sqrt(np.clip(1 - (1 - np.clip(e / 6.5, 0, 1)) ** 2, 0, 1)); n1 = norm01(fnoise(N, 2.0, 6183, lo=3)); c = c * (.62 + .42 * dome)[..., None] * (.86 + .24 * n1)[..., None]; c = mix(C(138, 126, 108) * (.8 + .3 * n1)[..., None], c, on); h = .3 + dome * .42 * on + n1 * .06; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 3; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 3; z = 1 / np.sqrt(1 + dx ** 2 + dy ** 2); save('gr_mosaic', np.clip(c, 0, 1)); save('gr_mosaic_n', np.stack([-dx * z * .5 + .5, .5 + dy * z * .5, norm01(h)], -1)); print('gr_mosaic', flush=True)
def wall_():
    """A wall of field stones laid without mortar: dark gaps, grey and rust-coloured lichen. One picture is two metres."""
    k, e, v = cells(96, 6191, 1.7); n1, n2, n3 = norm01(fnoise(N, 1.8, 6192, lo=8)), norm01(fnoise(N, 1.1, 6193, lo=50)), norm01(fnoise(N, 2.3, 6194, lo=2)); e = e + (GF(n1, 3) - .5) * 12 - 2; on = smooth(1.5, 6, e); dome = np.sqrt(np.clip(1 - (1 - np.clip(e / 30, 0, 1)) ** 2, 0, 1)); T_ = np.array([[188, 178, 160], [160, 154, 144], [204, 192, 168], [140, 132, 122], [184, 160, 132], [172, 168, 160]]) / 255.; c = T_[(v[k][..., 0] * 6).astype(int)] * (.82 + .3 * v[k][..., 1])[..., None] * (.72 + .30 * n1 + .22 * n2)[..., None]; Y, X = np.mgrid[0:N, 0:N] / N; tilt = (v[k][..., 2] - .5) * .2
    lich = smooth(.70, .82, n1 * .6 + n3 * .4) * on; c = mix(c, C(196, 142, 74), lich * .35 * (v[k][..., 3] > .55)); c = mix(c, C(214, 212, 200), lich * .4 * (v[k][..., 3] < .4)); c = c * (.45 + .55 * on)[..., None] * (.72 + .28 * dome)[..., None]; h = np.where(on > 0, on * (.35 + .45 * dome + tilt * dome + .10 * (n1 - .5) + .06 * (n2 - .5)), 0); done('gr_wall', np.clip(c, 0, 1), h, 6., 1.2)
def block():
    """The knights' castle: squared blocks of honey-coloured stone in even courses, worn at the edges, pale mortar, dark runs of rain. One picture is two and a half metres, five courses."""
    r = np.random.default_rng(6201); Y, X = np.mgrid[0:N, 0:N] / N; n1, n2, n3 = norm01(fnoise(N, 1.9, 6202, lo=5)), norm01(fnoise(N, 1.1, 6203, lo=50)), norm01(fnoise(N, 2.4, 6204, lo=1)); K = 5; y = (Y + (n3 - .5) * .006) * K; row = np.floor(y).astype(int) % K; fy = (y - np.floor(y)) / K; e = np.minimum(fy, 1 / K - fy) * N; t = np.zeros((N, N)); t2 = np.zeros((N, N))
    for k in range(K):
        J = np.sort((np.arange(3) + r.uniform(-.17, .17, 3) + .5 * (k % 2)) / 3 % 1); m = row == k; d = np.min([np.abs((X - j + .5) % 1 - .5) for j in J], 0) * N; e = np.where(m, np.minimum(e, d), e); w = sum((X > j).astype(int) for j in J) % 3; a, b = r.random(3), r.random(3); t = np.where(m, a[w], t); t2 = np.where(m, b[w], t2)
    m1 = GF(n1, 3); e = e + (m1 - .5) * 8 - smooth(.66, .8, m1) * 10 + 1.5; on = smooth(3, 7, e); dome = np.sqrt(np.clip(1 - (1 - np.clip((e - 3) / 16, 0, 1)) ** 2, 0, 1)); pit = smooth(.78, .9, n2) * smooth(.4, .7, n1); c = mix(C(214, 178, 122), C(238, 210, 158), np.clip(t * .75 + .3 * n1, 0, 1)) * (.84 + .16 * n2 + .14 * t2)[..., None]; c = mix(c, C(180, 170, 150), (smooth(.55, .8, n3) * .5 * t2)); c = c * (1 - .35 * pit)[..., None]; c = mix(C(206, 192, 164) * (.8 + .3 * n2)[..., None], c, on); runs = smooth(.62, .86, norm01(GF(fnoise(N, 1.6, 6206, lo=6), (90, 1.4)))) * smooth(.3, .7, n3); c = mix(c, C(150, 128, 96), runs * .22); h = .25 + .40 * dome * on + .10 * (n1 - .5) + .05 * (n2 - .5) - .12 * pit + (t2 - .5) * .10 * on; done('gr_block', np.clip(c, 0, 1), h, 6., .9)
def rock_g():
    """Grey limestone, eaten by rain into ribs and hollows, split by clefts, with rust-yellow and white lichen. One picture is four metres."""
    n1, n2, n3 = norm01(fnoise(N, 2.1, 6212, lo=3)), norm01(fnoise(N, 1.2, 6213, lo=40)), norm01(fnoise(N, 2.4, 6214, lo=1)); wx, wy = ((GF(fnoise(N, 2.2, 6215, lo=2), 6) * 34).astype(int), (GF(fnoise(N, 2.2, 6216, lo=2), 6) * 34).astype(int)); Y, X = np.mgrid[0:N, 0:N]; W_ = lambda a: a[(Y + wy) % N, (X + wx) % N]
    ribs = W_(norm01(GF(fnoise(N, 1.7, 6217, lo=5), (34, 5)))); ribs = np.abs(ribs * 2 - 1) ** .7; k, e, v = cells(26, 6218, .62); e = W_(e); k = W_(k); cleft = smooth(13, 1, e + (GF(n1, 2) - .5) * 16) * smooth(.25, .5, n3 + .2 * v[k][..., 2]); pits = smooth(.66, .84, GF(n2, 1.2) * .6 + n1 * .4)
    H_ = .42 + .26 * ribs + .22 * (n1 - .5) + .08 * (n2 - .5) + (v[k][..., 0] - .5) * .16 - .42 * cleft - .16 * pits; c = mix(C(124, 120, 114), C(208, 204, 194), np.clip(.15 + .5 * ribs + .4 * n1 + .16 * (v[k][..., 1] - .5), 0, 1)) * (.84 + .3 * n2)[..., None]; c = c * (1 - .55 * cleft)[..., None]
    l = smooth(.60, .70, norm01(fnoise(N, 1.7, 6219, lo=9)) * .7 + n2 * .3) * (1 - cleft); c = mix(c, C(190, 134, 66), l * .55 * smooth(.45, .6, n3)); c = mix(c, C(224, 222, 212), l * .5 * smooth(.55, .4, n3)); done('gr_rock', np.clip(c, 0, 1), H_, 7., 1.1)
if __name__ == '__main__':
    F = dict(reg=reg, track=lambda: again('gr_track', 'd_track'), soil=soil_g, earth=earth_g, rock=rock_g, sand=lambda: again('gr_sand', 'd_sand'), bed=bed_g, pave=pave, mosaic=mosaic, wall=wall_, block=block)
    for q in sys.argv[1:] or F: F[q]()
