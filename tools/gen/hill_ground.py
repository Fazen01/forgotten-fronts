"""Ground of the mountains north of Beiping: hill grass, dry grass, trodden loess, bare loess, cliff, broken bricks, the floor under pines. python tools/gen/hill_ground.py [grass dry path earth cliff rubble litter coal]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forest_ground import *
import math
from PIL import ImageDraw, Image
YY, XX = np.mgrid[0:N, 0:N].astype(float); T_ = lambda a: a[..., None]; GF = lambda a, s: ndi.gaussian_filter(a, s, mode='wrap')
PAL.update({'loess stone': (C3(.200, .160, .110), C3(.420, .350, .250), C3(.4, .35, .25)), 'grey stone': (C3(.130, .112, .086), C3(.330, .296, .240), C3(.3, .3, .28)), 'herb': (C3(.046, .078, .018), C3(.120, .165, .040), C3(.2, .25, .08)), 'hill': (C3(.050, .085, .016), C3(.145, .190, .042), C3(.24, .28, .10)), 'hay': (C3(.190, .145, .062), C3(.420, .335, .165), C3(.4, .33, .18)), 'needle': (C3(.110, .060, .026), C3(.280, .165, .075), C3(.3, .2, .1))})
LO, HI = C(120, 92, 62), C(192, 158, 114)
def pebbles(c, n, lo, hi, pals=('loess stone', 'grey stone'), h=.4, ao=.55):
    R = c.R
    for _ in range(n): L = R.uniform(lo, hi); c.leaf(R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.28), L, L * R.uniform(.6, .95), 'oval', str(R.choice(pals)), R.random(), tuple(R.normal(0, .1, 2)), 0, 0, 1.1, (0, 0, 0), .001, .1, dark=R.uniform(.6, 1.05), ao=ao, blur=1.6 + L * .08, h=h * R.uniform(.7, 1.1))
def blades(c, n, g0, g1, thin, L, pals, dark, h, seed_miss=.2):
    R = c.R
    for i in range(n):
        x, y = R.uniform(0, N), R.uniform(0, N); z = i / n; g = g0[int(y), int(x)]
        if g < thin + .16 * R.random(): continue
        l = R.uniform(*L) * (.65 + .55 * g); a = 6.28 * g1[int(y), int(x)] * 1.4 + R.normal(0, .8); p = pals[0] if R.random() < .72 - .1 * z else pals[1 + int(R.integers(0, len(pals) - 1))]; c.leaf(x, y, a, l, R.uniform(1.9, 3.9), 'blade', p, np.clip(R.normal(.45, .25), 0, 1), tuple(R.normal(0, .28, 2)), R.normal(0, .35), .3, .1, (0, 0, 0), .1, .8, ao=.20, blur=1.8, dark=dark[0] + (dark[1] - dark[0]) * z, h=h * (.3 + .7 * z * g))
def grass():
    """Hill grass in August: green tufts, herbs, pale earth and small stones between."""
    b, h = earth(2051, LO * .72, HI * .82); c = bed(2052, b, h); R = c.R; g0 = norm01(fnoise(N, 2.1, 2053, lo=3)); g1 = norm01(fnoise(N, 2.4, 2054)); pebbles(c, 260, 5, 15)
    blades(c, 25000, g0, g1, .05, (15, 46), ('hill', 'herb', 'hay', 'dry'), (.44, 1.08), .6)
    for i in range(300):
        x, y = R.uniform(0, N), R.uniform(0, N)
        if g0[int(y), int(x)] < .4: continue
        a = R.uniform(0, 6.28); L = R.uniform(8, 17); [c.leaf(x, y, a + k * 1.05 + R.normal(0, .15), L * R.uniform(.8, 1.1), L * .5, 'ovate', 'herb', R.random(), tuple(R.normal(0, .25, 2)), 0, .3, .2, (0, 0, 0), .1, .8, ao=.3, blur=2, dark=R.uniform(.75, 1.05), h=.55) for k in range(6)]
    cover(c, 'h_grass', h, .8, 4, 1.02)
def dry():
    """Sunny slope: yellow bent grass, thyme, much bare ochre earth."""
    b, h = earth(2061, LO * .85, HI * .96); c = bed(2062, b, h); g0 = norm01(fnoise(N, 2.1, 2063, lo=3)); g1 = norm01(fnoise(N, 2.4, 2064)); pebbles(c, 520, 5, 20); blades(c, 10800, g0, g1, .26, (14, 46), ('hay', 'dry', 'hill', 'grass'), (.55, 1.02), .5); cover(c, 'h_dry', h, .8, 4, 1.0)
def path():
    """A path that feet have beaten hard: pale loess, smooth where they go, a few stones."""
    G = GF; b0, h0 = earth(2031, LO * 1.05, HI * 1.08, .45); soft = norm01(G(fnoise(N, 2.1, 2032), 3)); fine = norm01(fnoise(N, .8, 2033, lo=60)); dd, _ = worley(N, 150, 2034); wx = (fnoise(N, 2.2, 2035, lo=4) * 7).astype(int); wy = (fnoise(N, 2.2, 2040, lo=4) * 7).astype(int); dd = dd[(YY.astype(int) + wy) % N, (XX.astype(int) + wx) % N]; cr = smooth(2.4, .5, dd[..., 1] - dd[..., 0]) * smooth(.52, .75, norm01(fnoise(N, 2.2, 2036))); pr = G(prints(2037, 26), 1.1)
    b = mix(LO * 1.12, HI * 1.1, np.clip(.25 + .5 * soft + .18 * fine, 0, 1)); b = mix(b, b0, .45 * smooth(.45, .7, norm01(fnoise(N, 2.3, 2038)))); b = b * (1 - .35 * cr)[..., None] * (1 + .10 * np.clip(pr, -1, 1))[..., None]; h = np.clip(.45 + .22 * soft + .05 * fine - .2 * cr + pr * .14 + .1 * h0, 0, 1); c = bed(2039, b, h); pebbles(c, 420, 4, 13, h=.35, ao=.45); pebbles(c, 26, 16, 34, h=.6); R = c.R
    for _ in range(160): c.leaf(R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.28), R.uniform(10, 30), R.uniform(1.6, 2.6), 'blade', 'hay', R.random(), tuple(R.normal(0, .2, 2)), R.normal(0, .4), .3, .1, (0, 0, 0), .1, .8, ao=.25, blur=1.6, dark=R.uniform(.7, 1), h=.3)
    cover(c, 'h_path', h, .7, 7, 1.0, .5)
def earth_():
    """Dug or slid loess: crumbs and lumps."""
    b, h = earth(2041, LO * .74, HI * .94, 1.25); c = bed(2042, b, h); pebbles(c, 620, 5, 18); pebbles(c, 60, 18, 40, h=.7); cover(c, 'h_earth', h, .8, 9, 1.0)
def cliff():
    """Rock that stands in beds, split across, weathered ochre and grey, grass on a ledge here and there. V = up."""
    n1, n2, n3 = (norm01(fnoise(N, b, q, lo=l)) for b, q, l in ((2.3, 2001, 1), (2.0, 2002, 4), (1.6, 2003, 14))); sm_ = lambda *a, k=5, **q: (lambda v: (v - v.mean()) / v.std())(GF(fnoise(N, *a, **q), k)); wob = sm_(2.4, 2004, lo=1) * 26 + sm_(2.0, 2005, lo=7, k=3.5) * 4.5; Y = (YY + wob) % N; r = np.random.default_rng(2006); K = 11; e = np.sort((np.arange(K) + (r.random(K) - .5) * .7) / K * N); i = (Y[..., None] >= e).sum(-1) - 1; i = i % K; a = e[i]; z = np.append(e[1:], e[0] + N)[i]; y = (Y - a) % N; Hh = (z - a) % N; v = y / Hh  # 0 = upper edge of a bed
    M = 5; X = (XX + sm_(2.2, 2007, lo=2) * 16 + sm_(2.0, 2008, lo=10, k=3) * 3.5) % N; off = r.random((K, M)); ed = np.sort((np.arange(M) + off * .8) / M * N, axis=1); E = ed[i]; j = ((X[..., None] >= E).sum(-1) - 1) % M; xa = np.take_along_axis(E, j[..., None], -1)[..., 0]; xb = np.take_along_axis(np.concatenate([E, E[..., :1] + N], -1), (j + 1)[..., None], -1)[..., 0]; x = (X - xa) % N; W = (xb - xa) % N; W[W == 0] = N; num = i * M + j; q = r.random(K * M); q2 = r.random(K * M); edge = np.minimum(np.minimum(x, W - x), np.minimum(y, Hh - y)); d, _ = worley(N, 340, 2009); chip = smooth(1.0, 5.0, d[..., 1] - d[..., 0]); facet = np.random.default_rng(3).random(400)[_[..., 0] % 400]
    body = smooth(1.0, 10 + 9 * GF(n2, 6), edge + sm_(1.8, 2013, lo=14, k=2.5) * 1.6); body = 1 - (1 - body) * (.25 + .75 * smooth(.35, .65, GF(n1, 4))); out = q[num]; tilt = (v - .5) * (q2[num] - .35) * .9 + (x / W - .5) * (q[num] - .5) * .8; h = body * (.22 + .70 * out + tilt * .40) + .12 * facet * chip + n2 * .10 + n3 * .07; h = GF(h, .8)
    c = mix(C(118, 112, 102), C(176, 166, 148), np.clip(q2[num] * .55 + n2 * .5, 0, 1)); c = mix(c, C(186, 146, 98), np.clip(smooth(.45, .85, n1 * .6 + q[num] * .4) * .55, 0, 1)); c = mix(c, C(206, 198, 180), smooth(.62, .9, facet * .6 + n3 * .4) * .30); run = norm01(fnoise(N, 1.9, 2010, ax=.35, ay=4.5, lo=2)); c = mix(c, C(84, 78, 72), smooth(.62, .95, run) * .38); c = c * (.80 + .30 * n3)[..., None]; dark = np.clip((GF(h, 14) - h) * 1.7 + (GF(h, 3) - h) * 1.0, -.4, .55); c = c * (1 - dark)[..., None]; li = smooth(.60, .80, norm01(fnoise(N, 1.6, 2011, lo=5))) * smooth(.4, .7, body); c = mix(c, C(150, 152, 128), li * .35)
    k = bed(2012, np.clip(c, 0, 1), h); R = k.R
    for _ in range(46):  # tufts that hang on the ledges
        t = int(r.integers(0, K)); x0 = R.uniform(0, N); y0 = (e[t] - wob[int(e[t]) % N, int(x0)]) % N; [k.leaf(x0 + R.normal(0, 13), y0 + R.uniform(-3, 5), -1.57 + R.normal(0, .8), R.uniform(16, 40), R.uniform(2, 4), 'blade', 'hill' if R.random() < .6 else 'hay', R.random(), tuple(R.normal(0, .3, 2)), R.normal(0, .8), .3, .1, (0, 0, 0), .1, .8, ao=.2, blur=2, dark=R.uniform(.5, .95), h=.5) for _ in range(17)]
    out_(k, 'h_cliff', h, 9.)
def out_(k, name, h, hs): from jungle_ground import out; out(k, name, .9, h, hs)
def rubble(name='h_rubble', dust=((112, 100, 84), (178, 164, 142)), brick=((112, 108, 102), (168, 158, 142), (172, 134, 100), .7, 3), lime=(206, 198, 182)):
    """What shells make of the Wall: broken bricks of all sizes in lime dust."""
    r = np.random.default_rng(2021); b, h0 = earth(2022, C(*dust[0]), C(*dust[1]), .8); H = h0 * .25; col = b.copy(); fine = norm01(fnoise(N, .9, 2023, lo=40)); mid = norm01(fnoise(N, 1.8, 2024, lo=8)); sh = np.zeros((N, N))
    for lv, (cnt, L0, L1) in enumerate(((620, 14, 30), (300, 34, 74), (170, 60, 118))):
        for q in range(cnt):
            L = r.uniform(L0, L1); W = L * r.uniform(.42, .62) if r.random() < .75 else L * r.uniform(.7, .95); a = r.uniform(0, math.pi); cx, cy = r.integers(0, N, 2); m = int(math.hypot(L, W) / 2) + 6; g = np.arange(-m, m + 1); X, Y = np.meshgrid(g, g); ix = np.ix_((cy + g) % N, (cx + g) % N); u, v = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a); w = (mid[ix] - .5) * 9; cut = u * r.uniform(-.9, .9) + v * r.uniform(-.9, .9) + r.uniform(.28, .8) * L; d = np.minimum(np.minimum(L / 2 - np.abs(u), W / 2 - np.abs(v)), cut) + w * (.35 + .3 * (r.random() < .4)); on = smooth(-.6, .9, d); tx, ty = r.normal(0, .5, 2); top = .28 + .20 * lv + r.uniform(0, .2) + (u / L * tx + v / W * ty) * .30; hh = top + .10 * smooth(0, 5, d); s = smooth(-7, 0, d) * (1 - on)
            col[ix] = col[ix] * (1 - .55 * s)[..., None]; t = r.random(); base = mix(C(*brick[0]), C(*brick[1]), np.full(X.shape, t)); base = mix(base, C(*brick[2]), np.full(X.shape, (r.random() ** brick[4]) * brick[3])); base = base * (.78 + .34 * fine[ix] + (u / L * tx + v / W * ty) * -.22)[..., None]; base = mix(base, C(*lime), smooth(.6, .85, mid[ix]) * (.55 if r.random() < .5 else .1)); col[ix] = col[ix] * (1 - on)[..., None] + base * on[..., None]; H[ix] = H[ix] * (1 - on) + hh * on
    dark = np.clip((GF(H, 12) - H) * 1.3 + (GF(H, 3) - H) * 1.1, -.3, .7); col = np.clip(col * (1 - dark)[..., None], 0, 1); hz = H; dx = (np.roll(hz, -1, 1) - np.roll(hz, 1, 1)) * 7; dy = (np.roll(hz, -1, 0) - np.roll(hz, 1, 0)) * 7; z = 1 / np.sqrt(1 + dx ** 2 + dy ** 2); save(name, col); save(name + '_n', np.stack([-dx * z * .5 + .5, .5 + dy * z * .5, np.clip(norm01(H), 0, 1)], -1)); print(name)
def litter():
    """Under the pines: long needles, cones, thin grass, stones."""
    b, h = earth(2071, C(70, 50, 34), C(140, 106, 72), .7); c = bed(2072, b, h); R = c.R; pebbles(c, 200, 6, 18); straw_(c, 9500, (22, 52), ('needle', 'bracken', 'copper', 'needle')); g0 = norm01(fnoise(N, 2.2, 2073)); g1 = norm01(fnoise(N, 2.4, 2074)); blades(c, 2600, g0, g1, .52, (14, 34), ('hill', 'grass', 'hay'), (.5, 1.), .45); straw_(c, 2600, (22, 50), ('needle', 'hay', 'copper'), (.8, 1.2), .4)
    for _ in range(10): forest.cone(c, R.uniform(30, N - 80), R.uniform(30, N - 30), R.uniform(-1.2, 1.2), R.uniform(34, 46), R.uniform(16, 20))
    twigs(c, 24, (60, 240), (1.2, 3.), ('grey', 'deadwood', 'wood'), h=.6); cover(c, 'h_litter', h, .9, 4, 1.05)
def coal():
    """Floor of an open pit and what is tipped out beside it: trodden coal dust, broken lumps with bright edges, pale shale between."""
    r = np.random.default_rng(2081); b, h0 = earth(2082, C(40, 37, 35), C(80, 73, 66), 1.0); H = h0 * .22; col = b.copy(); fine = norm01(fnoise(N, .9, 2083, lo=40)); mid = norm01(fnoise(N, 1.8, 2084, lo=8)); patch = norm01(fnoise(N, 2.2, 2085, lo=2))
    for lv, (cnt, L0, L1) in enumerate(((5200, 4, 11), (1700, 10, 24), (330, 22, 48))):
        for q in range(cnt):
            L = r.uniform(L0, L1); cx, cy = r.integers(0, N, 2)
            if patch[cy, cx] < .30 + .12 * lv * r.random(): continue
            m = int(L * .62) + 9; g = np.arange(-m, m + 1); X, Y = np.meshgrid(g, g); ix = np.ix_((cy + g) % N, (cx + g) % N); K = r.integers(4, 7); A = np.sort(r.uniform(0, 6.283, K)); d = np.full(X.shape, 1e9)
            for a_ in A: d = np.minimum(d, L * r.uniform(.24, .5) - (X * math.cos(a_) + Y * math.sin(a_)))
            on = smooth(-.5, .8, d) * (np.hypot(X, Y) < L * .6); a_ = r.uniform(0, 6.283); f = (X * math.cos(a_) + Y * math.sin(a_)) / L; ridge = np.abs(f - r.uniform(-.15, .15)); t = r.random(); shale = r.random() < .16; base = mix(C(66, 61, 55), C(108, 100, 88), np.full(X.shape, t)) if shale else mix(C(24, 24, 27), C(62, 62, 68), np.full(X.shape, t))
            s = smooth(-5, 0, d) * (1 - on) * smooth(L * .62 + 7, L * .5, np.hypot(X, Y)); col[ix] = col[ix] * (1 - .5 * s)[..., None]; lit = .72 + .5 * smooth(-.5, .5, f) + .25 * fine[ix] + (0 if shale else 1.1) * smooth(.05, .0, ridge) * r.random() + .5 * smooth(2.2, .6, d) * smooth(-.2, .5, f); col[ix] = col[ix] * (1 - on)[..., None] + base * lit[..., None] * on[..., None]; hh = .26 + .2 * lv + r.uniform(0, .15) + .25 * f - .3 * ridge; H[ix] = H[ix] * (1 - on) + hh * on
    dark = np.clip((GF(H, 9) - H) * 1.0 + (GF(H, 2.5) - H) * 1.1, -.3, .6); col = np.clip(col * (1 - dark)[..., None], 0, 1); dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * 7; dy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * 7; z = 1 / np.sqrt(1 + dx ** 2 + dy ** 2); save('h_coal', col); save('h_coal_n', np.stack([-dx * z * .5 + .5, .5 + dy * z * .5, np.clip(norm01(H), 0, 1)], -1)); print('h_coal')
TONE = {'h_grass': (.77, 1.0, .74), 'h_dry': (.96, 1.0, .88), 'h_litter': (.86, .97, .96), 'h_earth': (.97, .98, 1.02), 'h_path': (.94, .97, 1.02)}  # the low sun is warm enough
def tone(n):
    if n in TONE: from PIL import Image; f = f'public/assets/textures/{n}.webp'; a = np.asarray(Image.open(f).convert('RGB')).astype(float) * np.array(TONE[n]); Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(f, quality=90, method=5)
if __name__ == '__main__':
    F = dict(grass=grass, dry=dry, path=path, earth=earth_, cliff=cliff, rubble=rubble, litter=litter, coal=coal)
    for q in sys.argv[1:] or F: F[q](); tone('h_' + q)
