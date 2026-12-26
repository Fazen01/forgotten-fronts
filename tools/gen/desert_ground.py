"""Ground of the desert: rippled sand, gravel plain, beaten track, dug earth, sandstone in beds, soil under palms, bed of the dry river, clay that has cracked. python tools/gen/desert_ground.py [sand reg track earth soil bed clay]
The blue channel of the slopes holds the height, so that sand fills the hollows between the stones. The rock is sandrock from desert.py."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hill_ground import *
from desert_tone import tone
PAL.update({'sand stone': (C3(.260, .180, .100), C3(.520, .390, .240), C3(.4, .35, .25)), 'flint': (C3(.070, .056, .046), C3(.200, .160, .125), C3(.3, .3, .28)), 'white stone': (C3(.420, .360, .270), C3(.640, .570, .450), C3(.4, .4, .38)), 'rust stone': (C3(.150, .070, .040), C3(.330, .170, .095), C3(.3, .25, .2)), 'straw': (C3(.260, .200, .090), C3(.520, .420, .220), C3(.4, .33, .18)), 'wadi green': (C3(.060, .085, .024), C3(.170, .195, .060), C3(.24, .28, .10))})
STONES = ('sand stone', 'sand stone', 'flint', 'white stone', 'rust stone')
SLO, SHI = C(172, 128, 82), C(222, 182, 130)
def wind(m, steps, seed, L0=5.2, q=.12, b=2.1, D=.30):
    """Ripples as the wind makes them: every spot sends a few grains flying, high spots send them farther; steep ones roll back down (after Nishimori and Ouchi)."""
    r = np.random.default_rng(seed); h = r.random((m, m)) * .3; I = np.arange(m)[None, :].repeat(m, 0); J = np.arange(m)[:, None].repeat(m, 1)
    for k in range(steps):
        L = np.clip(L0 + b * h + r.normal(0, .25, (m, m)), .5, 30); t = I + L; a = np.floor(t).astype(int); f = t - a; g = np.zeros((m, m)); np.add.at(g, (J, a % m), q * (1 - f)); np.add.at(g, (J, (a + 1) % m), q * f); h = h - q + g; n4 = (np.roll(h, 1, 0) + np.roll(h, -1, 0) + np.roll(h, 1, 1) + np.roll(h, -1, 1)) / 6 + (np.roll(np.roll(h, 1, 0), 1, 1) + np.roll(np.roll(h, 1, 0), -1, 1) + np.roll(np.roll(h, -1, 0), 1, 1) + np.roll(np.roll(h, -1, 0), -1, 1)) / 12; h = h + D * (n4 - h); h = np.clip(h, h.mean() - 4, h.mean() + 4)
    return h
def grains(seed): f = norm01(fnoise(N, .5, seed, lo=120)); return f, smooth(.93, .985, norm01(fnoise(N, .1, seed + 1, lo=200))), smooth(.95, .99, norm01(fnoise(N, .1, seed + 2, lo=200)))
def sand():
    """Pale gold with ripples a hand apart; coarse dark grains gather on the crests."""
    m = 384; h = wind(m, 420, 3001); h = ndi.zoom(np.pad(h, 8, mode='wrap'), N / m, order=3)[int(8 * N / m):int(8 * N / m) + N, int(8 * N / m):int(8 * N / m) + N]; h = norm01(GF(h, 1.4)); big = norm01(fnoise(N, 2.6, 3003, lo=1)); f, dk, lt = grains(3004); s = np.roll(h, -7, 1) - np.roll(h, 7, 1)
    c = mix(SLO, SHI, np.clip(.50 + .30 * (h - .5) + .30 * (big - .5) + .30 * (f - .5), 0, 1)); c = mix(c, C(150, 108, 74), np.clip(smooth(.72, 1, h) * .16 + dk * .45, 0, 1)); c = mix(c, C(246, 220, 176), lt * .5 + smooth(.4, .0, h) * .10); c = c * (1 - np.clip(-s, 0, 1) * .10)[..., None]; H = np.clip(.30 + h * .40 + (big - .5) * .2, 0, 1); hz = h * 5.2 + big * 5 + f * .35; dx = (np.roll(hz, -1, 1) - np.roll(hz, 1, 1)) * .62; dy = (np.roll(hz, -1, 0) - np.roll(hz, 1, 0)) * .62; z = 1 / np.sqrt(1 + dx ** 2 + dy ** 2); save('d_sand', tone('d_sand', c)); save('d_sand_n', np.stack([-dx * z * .5 + .5, .5 + dy * z * .5, H], -1)); print('d_sand')
TONES = np.array([[204, 172, 128], [186, 150, 106], [216, 194, 158], [134, 112, 90], [166, 118, 84], [172, 150, 122], [196, 160, 120], [208, 180, 140]]) / 255.
def lay(col, H, r, sets, seed, sink=.35, ring=.50):
    """Stones thrown one after the other, small ones first: opaque, knobbly, each with its own colour and a shadow where it meets the ground. sets = (how many, smallest, largest, how high)."""
    n1, n2 = norm01(fnoise(N, 1.8, seed, lo=10)), norm01(fnoise(N, 1.2, seed + 1, lo=40)); W = [norm01(ndi.gaussian_filter(fnoise(256, 2.4, seed + 2 + q, lo=2), 5, mode='wrap')) - .5 for q in range(6)]; SM = lambda A, y, x: (lambda y0, x0, fy, fx: (A[y0 % 256, x0 % 256] * (1 - fx) + A[y0 % 256, (x0 + 1) % 256] * fx) * (1 - fy) + (A[(y0 + 1) % 256, x0 % 256] * (1 - fx) + A[(y0 + 1) % 256, (x0 + 1) % 256] * fx) * fy)(np.floor(y).astype(int), np.floor(x).astype(int), y - np.floor(y), x - np.floor(x))
    for cnt, lo, hi, up in sets:
        for q in range(cnt):
            a = lo + (hi - lo) * r.random() ** 1.7; b = a * r.uniform(.62, .98); t = r.uniform(0, 3.14); m = int(a * 1.55) + 4; g = np.arange(-m, m + 1); X, Y = np.meshgrid(g, g); ix = np.ix_((r.integers(0, N) + g) % N, (r.integers(0, N) + g) % N); u, v = X * math.cos(t) + Y * math.sin(t), -X * math.sin(t) + Y * math.cos(t); sx, sy = r.integers(0, 256, 2); f = 40. / a; w = SM(W[q % 6], Y * f + sy, X * f + sx)
            e = r.uniform(2., 3.0); d = (1 - (abs(u / a) ** e + abs(v / b) ** e) ** (1 / e) + w * .42) * b; on = smooth(-.4, .9, d); dome = np.sqrt(np.clip(1 - (1 - np.clip(d / (b * .75), 0, 1)) ** 2, 0, 1)); tx, ty = r.normal(0, .12, 2); hh = up * r.uniform(.7, 1.15) * (dome * (1 + tx * u / a + ty * v / b) * .9 + w * .15); sh = smooth(-a * .32 - 2, 0, d) * (1 - on); col[ix] *= (1 - ring * sh)[..., None]; c = TONES[r.integers(0, 8)] * r.uniform(.84, 1.10); c = c * (.80 + .24 * n2[ix] + .16 * n1[ix] + .20 * w)[..., None]; c = c * (.72 + .28 * smooth(0, .5, dome))[..., None]; col[ix] = col[ix] * (1 - on)[..., None] + c * on[..., None]; H[ix] = H[ix] * (1 - on) + np.maximum(hh + H[ix] * sink, H[ix] * .6) * on
    return col, H
def done(name, col, H, s, deep=1.0):
    cav = np.clip((GF(H, 10) - H) * .55 + (GF(H, 2.5) - H) * .6, -.18, .5) * deep; col = np.clip(col * (1 - cav)[..., None], 0, 1); dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * s; dy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * s; z = 1 / np.sqrt(1 + dx ** 2 + dy ** 2); lo, hi = np.percentile(H, [1, 99]); Q = np.clip((GF(H, 1.) - lo) / (hi - lo), 0, 1); save(name, tone(name, col)); save(name + '_n', np.stack([-dx * z * .5 + .5, .5 + dy * z * .5, Q], -1)); print(name, 'mean', (col.mean((0, 1)) * 255).round(), 'height', Q.mean().round(2), flush=True)
def dust(seed, k=.5):
    big = norm01(fnoise(N, 2.5, seed, lo=1)); mid = norm01(fnoise(N, 1.9, seed + 1, lo=8)); f, dk, lt = grains(seed + 2); c = mix(SLO, SHI, np.clip(.30 + .35 * big + .20 * mid + .22 * (f - .3), 0, 1)); c = mix(c, C(140, 104, 74), dk * .5); c = mix(c, C(240, 216, 176), lt * .5); return c, (big * .10 + mid * .10 + f * .03) * k
def reg():
    """The plain: wind has carried off the sand and left a skin of small stones, sand between them, dead stalks."""
    r = np.random.default_rng(3011); col, H = dust(3012); thin = norm01(fnoise(N, 2.3, 3014, lo=2)); col, H = lay(col, H, r, ((5200, 2.5, 6, .10), (1500, 6, 13, .20), (170, 13, 26, .36)), 3015)
    done('d_reg', col, H, 5.5, .8)
def track():
    """Beaten flat by wheels, hooves and boots: pale dust, small stones pressed in."""
    b0, h0 = earth(3021, SLO * 1.0, SHI * 1.03, .4); soft = norm01(GF(fnoise(N, 2.1, 3022), 3)); fine = norm01(fnoise(N, .8, 3023, lo=60)); pr = GF(prints(3027, 22), 1.1); b = mix(C(188, 148, 104), C(228, 192, 144), np.clip(.2 + .55 * soft + .2 * fine, 0, 1)); b = mix(b, b0, .4); b = b * (1 + .09 * np.clip(pr, -1, 1))[..., None]; h = np.clip(.42 + .2 * soft + .05 * fine + pr * .14 + .1 * h0, 0, 1); b, h = lay(b, h * .35, np.random.default_rng(3028), ((420, 2.5, 5, .06), (46, 6, 13, .12)), 3030, ring=.16); done('d_track', b, h, 5., .45)
def floor_():
    """Yards and rooms: clay trodden hard and swept, hairline cracks, footprints, chaff and straw."""
    b0, h0 = earth(3081, SLO * 1.02, SHI * 1.02, .3); soft = norm01(GF(fnoise(N, 2.2, 3082), 3)); fine = norm01(fnoise(N, .9, 3083, lo=50)); pr = GF(prints(3084, 34), 1.4); d, _ = worley(N, 60, 3085); wx, wy = (GF(fnoise(N, 2.2, 3086, lo=3), 4) * 14).astype(int), (GF(fnoise(N, 2.2, 3087, lo=3), 4) * 14).astype(int); I = (YY.astype(int) + wy) % N, (XX.astype(int) + wx) % N; e = (d[..., 1] - d[..., 0])[I]; crack = smooth(2.4, .6, e + (fine - .5) * 2) * smooth(.45, .75, soft)
    b = mix(C(188, 150, 108), C(226, 190, 144), np.clip(.2 + .55 * soft + .2 * fine, 0, 1)); b = mix(b, b0, .35); b = b * (1 + .07 * np.clip(pr, -1, 1))[..., None]; b = b * (1 - .42 * crack)[..., None]; h = np.clip(.42 + .22 * soft + .05 * fine + pr * .10 + .08 * h0 - .22 * crack, 0, 1); b, h = lay(b, h * .4, np.random.default_rng(3088), ((90, 2.5, 5, .05),), 3089, ring=.10)
    from PIL import Image, ImageDraw
    r = np.random.default_rng(3090); im = Image.new('L', (N, N)); dr = ImageDraw.Draw(im); wide = N / 1024
    for _ in range(1500):
        x, y, a, L, g = r.uniform(0, N), r.uniform(0, N), r.uniform(0, 6.28), r.uniform(5, 30) * wide * (.4 + r.random() ** 3), int(r.uniform(90, 255)); bend = r.normal(0, .18); P = [(x, y), (x + math.cos(a) * L * .5, y + math.sin(a) * L * .5), (x + math.cos(a) * L * .5 + math.cos(a + bend) * L * .5, y + math.sin(a) * L * .5 + math.sin(a + bend) * L * .5)]
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                if -40 < x + ox < N + 40 and -40 < y + oy < N + 40: dr.line([(px + ox, py + oy) for px, py in P], fill=g, width=max(1, round(1.5 * wide)))
    m = GF(np.asarray(im) / 255., .6); sh = np.roll(np.roll(GF(m, 1.2), 1, 0), 1, 1); b = b * (1 - .20 * sh * (1 - m))[..., None]; b = mix(b, C(244, 216, 156), m * .72); h = h + m * .05; done('d_floor', b, h, 5., .45)
def earth_():
    """Dug out of the ditch: crumbs and lumps of ochre clay, darker because it still holds a little water."""
    b, h = earth(3041, C(132, 92, 58), C(194, 150, 102), 1.3); b, h = lay(b, h * .8, np.random.default_rng(3042), ((900, 3, 9, .14), (110, 10, 24, .32), (16, 26, 44, .5)), 3043); done('d_earth', b, h, 6.)
def soil():
    """Under the date palms: dark watered earth, fallen dates, grey palm leaves, young green."""
    b, h = earth(3051, C(66, 48, 32), C(126, 96, 64), .9); c = bed(3052, b, h); R = c.R; pebbles(c, 220, 4, 12, ('sand stone', 'loess stone')); straw_(c, 3400, (26, 90), ('straw', 'hay', 'dry'), (.5, .95), .35)
    for _ in range(420): L = R.uniform(9, 13); c.leaf(R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.28), L, L * .55, 'oval', str(R.choice(['rust stone', 'flint', 'sand stone'])), R.random() * .5, tuple(R.normal(0, .1, 2)), 0, 0, 1.1, (0, 0, 0), .001, .1, dark=R.uniform(.5, .9), ao=.5, blur=2.4, h=.5)
    g0 = norm01(fnoise(N, 2.1, 3053, lo=3)); g1 = norm01(fnoise(N, 2.4, 3054)); blades(c, 9000, g0, g1, .42, (14, 40), ('wadi green', 'hill', 'hay'), (.5, 1.05), .5); cover(c, 'd_soil', h, .85, 4, 1.02)
def bed_():
    """The dry river: round stones of every size, pale, sand and dust between them."""
    r = np.random.default_rng(3061); col, H = dust(3062); col, H = lay(col, H, r, ((2600, 4, 11, .12), (900, 12, 26, .28), (260, 26, 52, .52), (44, 54, 92, .85)), 3065); sand_ = smooth(.60, .78, norm01(fnoise(N, 2.3, 3068, lo=2)) - GF(H, 2) * .25); c2, _ = dust(3069); col = mix(col, c2, sand_ * .85); H = H * (1 - sand_ * .6) + .16 * sand_; done('d_bed', col, H, 7.)
def clay():
    """Where rain stood in spring: a skin of fine clay, dried into plates that curl at the edges."""
    d, cell = worley(N, 150, 3071); wx, wy = (GF(fnoise(N, 2.4, 3072, lo=3), 6) * 9).astype(int), (GF(fnoise(N, 2.4, 3073, lo=3), 6) * 9).astype(int); I = (YY.astype(int) + wy) % N, (XX.astype(int) + wx) % N; e = (d[..., 1] - d[..., 0])[I]; k = cell[..., 0][I]; d2, _ = worley(N, 900, 3074); e2 = (d2[..., 1] - d2[..., 0])[I]; r = np.random.default_rng(3075); tone = r.random(int(cell.max()) + 1)[k]; tx, ty = r.normal(0, 1, int(cell.max()) + 1)[k], r.normal(0, 1, int(cell.max()) + 1)[k]; fine = norm01(fnoise(N, 1.0, 3076, lo=30)); mid = norm01(fnoise(N, 2.1, 3077, lo=3)); gap = smooth(5.5, 1.5, e + (fine - .5) * 2); small = smooth(2.6, .8, e2) * smooth(.4, .7, mid) * (1 - gap); curl = smooth(34, 8, e) * (1 - gap)
    b = mix(C(184, 150, 112), C(224, 196, 156), np.clip(tone * .5 + mid * .3 + fine * .2, 0, 1)); b = mix(b, C(236, 214, 180), curl * .35); b = mix(b, C(92, 64, 42), np.clip(gap * .85 + small * .4, 0, 1)); sd = smooth(.55, .8, mid) * smooth(20, 2, e); b = mix(b, SHI * .98, sd * .7); H = np.clip(.45 + curl * .28 + (tone - .5) * .15 - gap * .42 - small * .1 + sd * .12, 0, 1); hz = H * 13 + fine * .5; dx = (np.roll(hz, -1, 1) - np.roll(hz, 1, 1)) * .6; dy = (np.roll(hz, -1, 0) - np.roll(hz, 1, 0)) * .6; z = 1 / np.sqrt(1 + dx ** 2 + dy ** 2); save('d_clay', tone('d_clay', b)); save('d_clay_n', np.stack([-dx * z * .5 + .5, .5 + dy * z * .5, H], -1)); print('d_clay')
CLODS = np.array([[206, 168, 122], [190, 150, 104], [214, 180, 136], [176, 136, 94], [198, 156, 108], [184, 146, 106], [222, 196, 158], [168, 130, 92]]) / 255.
def rubble():
    """What a wall of clay becomes when it falls: whole and broken bricks, sharp lumps, crumbs and dust, all of the wall's own yellow, with straw sticking out."""
    r = np.random.default_rng(3081); n1, n2 = norm01(fnoise(N, 1.5, 3082, lo=14)), norm01(fnoise(N, 1.0, 3083, lo=60)); mid = norm01(fnoise(N, 2.2, 3084, lo=3)); f, dk, lt = grains(3085)
    col = mix(C(158, 122, 84), C(212, 176, 130), np.clip(.2 + .4 * mid + .4 * f, 0, 1)); H = mid * .16 + f * .03; W = [norm01(ndi.gaussian_filter(fnoise(256, 2.0, 3086 + q, lo=3), 2.5, mode='wrap')) - .5 for q in range(6)]
    for cnt, lo, hi, up in ((3600, 3, 8, .12), (1500, 9, 18, .24), (420, 18, 36, .40), (120, 34, 62, .62), (26, 58, 84, .84)):
        for q in range(cnt):
            a = r.uniform(lo, hi); brick = hi > 30 and r.random() < .55; b = a * (r.uniform(.46, .56) if brick else r.uniform(.55, .95)); t = r.uniform(0, 6.283); m = int(a * 1.5) + 4; g = np.arange(-m, m + 1); X, Y = np.meshgrid(g, g); ix = np.ix_((r.integers(0, N) + g) % N, (r.integers(0, N) + g) % N); u, v = X * math.cos(t) + Y * math.sin(t), -X * math.sin(t) + Y * math.cos(t); w = W[q % 6][np.ix_((g + r.integers(0, 256)) % 256, (g + r.integers(0, 256)) % 256)]
            # a brick has four straight sides and often a broken end; a lump is cut by five to seven planes
            if brick: P = [(1, 0, a * r.uniform(.55, 1)), (-1, 0, a), (0, 1, b), (0, -1, b)] + ([(math.cos(z), math.sin(z), a * r.uniform(.55, .8)) for z in r.uniform(-.7, .7, 1)] if r.random() < .6 else [])
            else: P = [(math.cos(z), math.sin(z), (a + b) / 2 * r.uniform(.74, 1.0)) for z in np.linspace(0, 6.283, r.integers(5, 8), endpoint=False) + r.uniform(-.3, .3)]
            d = np.min([k - u * i - v * j for i, j, k in P], 0) + w * min(a * .20, 5) + (n2[ix] - .5) * .5; on = smooth(-.5, .8, d); edge = max(2.4, a * (.20 if brick else .42)); dome = np.sqrt(np.clip(1 - (1 - np.clip(d / edge, 0, 1)) ** 2, 0, 1)); tx, ty = r.normal(0, .42, 2); side = .5 + .5 * np.clip((u * r.normal(0, 1) + v * r.normal(0, 1)) / a, -1, 1); hh = up * r.uniform(.75, 1.15) * (dome * (.85 + tx * u / a + ty * v / b) + w * .30); sh = smooth(-a * .22 - 2.5, 0, d) * (1 - on); col[ix] *= (1 - .46 * sh)[..., None]
            c = CLODS[r.integers(0, 8)] * r.uniform(.86, 1.08); c = c * (.80 + .22 * n2[ix] + .18 * n1[ix] + .12 * w)[..., None]; c = c * (.74 + .26 * smooth(0, .6, dome))[..., None]; c = c * (.90 + .16 * side)[..., None]
            if hi > 30: c = np.where((n1[ix] > .80)[..., None], c * .78, c)  # holes the straw left
            col[ix] = col[ix] * (1 - on)[..., None] + c * on[..., None]; H[ix] = H[ix] * (1 - on) + np.maximum(hh + H[ix] * .32, H[ix] * .6) * on
    low = smooth(.34, .14, GF(H, 2)); d2, _ = dust(3095); col = mix(col, d2 * C(238, 214, 178), low * .55)
    for _ in range(620):  # straw
        x, y, t, L = r.uniform(0, N), r.uniform(0, N), r.uniform(0, 3.14), r.uniform(8, 26); k = np.arange(0, L, .5); yy, xx = (y + np.sin(t) * k + .02 * k ** 2 * r.uniform(-1, 1)).astype(int) % N, (x + np.cos(t) * k).astype(int) % N; col[yy, xx] = col[yy, xx] * .35 + np.array([.90, .78, .52]) * r.uniform(.75, 1.05) * .65; H[yy, xx] += .02
    done('d_rubble', np.clip(col, 0, 1), H, 7.5)
if __name__ == '__main__':
    F = dict(sand=sand, reg=reg, track=track, earth=earth_, floor=floor_, soil=soil, bed=bed_, clay=clay, rubble=rubble)
    for q in sys.argv[1:] or F: F[q]()
