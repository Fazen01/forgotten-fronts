"""Pictures for the town map: old plaster, cut stone, clinker, cobbles, floors, wallpaper, signs and the painted rooms behind windows. Same helpers as textures.py.
Run: python tools/gen/city.py [names]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures import *
from PIL import ImageFont
n = 1024; YY, XX = np.mgrid[0:n, 0:n]
F = lambda f, z: ImageFont.truetype('C:/Windows/Fonts/' + f, z)
wrapd = lambda a, m: np.minimum(a % m, m - a % m)
def bricks(cols, rows, seed, joint=.055, jag=0.0):
    """Tiling brickwork: returns joint mask (1 on the brick), a random triple per brick, and position across it."""
    r = np.random.default_rng(seed); w = fnoise(n, 2.2, seed + 1) * jag; fy = (YY + np.roll(w, 77, 0)) / n * rows; ry = np.floor(fy).astype(int) % rows; fx = (XX + w) / n * cols + .5 * (ry % 2); cx = np.floor(fx).astype(int) % cols; u, v = fx - np.floor(fx), fy - np.floor(fy); a = cols / rows; e = np.minimum(np.minimum(u, 1 - u) / a, np.minimum(v, 1 - v)); return smooth(joint * .5, joint * 1.5, e), r.random((rows, cols, 3))[ry, cx], u, v, e
def lime():
    """Old lime plaster: stains running down, hair cracks, and a few spots where it has come off the brick. 1024 = 4 m. Alpha 0 = bare brick, which takes no paint."""
    h = norm01(fnoise(n, 2.5, 501)); fine = norm01(fnoise(n, 1.2, 502, lo=26)); trowel = norm01(fnoise(n, 1.8, 503, ax=.6, ay=1.6, lo=6)); d, _ = worley(n, 34, 504); w = fnoise(n, 2.3, 505) * 11; e = ndi.map_coordinates(d[..., 1] - d[..., 0], [YY + w, XX + np.roll(w, 200, 0)], order=1, mode='wrap'); cr = np.exp(-(e / 1.1) ** 2) * smooth(.55, .85, norm01(fnoise(n, 2, 506)))
    run = norm01(fnoise(n, 1.9, 508, ax=.35, ay=4)); damp = norm01(fnoise(n, 2.6, 509)); c = mix(C(206, 204, 198), C(247, 246, 242), h * .45 + fine * .2 + trowel * .35); c = mix(c, C(146, 140, 128), smooth(.55, 1, run) * .5); c = mix(c, C(176, 172, 158), smooth(.62, .95, damp) * .45); c = mix(c, C(92, 86, 78), cr * .75)
    f = fnoise(n, 2.5, 511, lo=3) + .22 * fnoise(n, 1.4, 512, lo=18); off = smooth(2.02, 2.1, f); rim = smooth(1.86, 2.04, f) * (1 - off); br, rn, u, v, _ = bricks(16, 53, 513, .16); bc = mix(C(168, 158, 142), mix(C(134, 70, 50), C(178, 104, 78), rn[..., 0]), br) * (.8 + .3 * fine)[..., None]; c = mix(c, C(214, 206, 192), rim * .5); c = mix(c, bc, off)
    saveA('lime', c, 1 - off); nrm('lime', h * .5 + trowel * .35 + fine * .2 - cr * .5 - off * 2.2 + off * br * .5, 3.6)
def ashlar():
    """Rough-faced blocks of reddish Viipuri granite in level courses. 1024 = 2.4 m, five courses."""
    r = np.random.default_rng(521); rows = 5; fy = YY / n * rows; ry = np.floor(fy).astype(int) % rows; v = fy - np.floor(fy); wd = np.array([[.21, .29, .24, .26], [.27, .22, .28, .23], [.24, .26, .2, .3], [.3, .23, .25, .22], [.22, .27, .29, .22]]); st = np.array([0, .13, .05, .19, .1]); x = (XX / n + st[ry]) % 1; ed = np.concatenate([np.zeros((5, 1)), np.cumsum(wd, 1)], 1); k = np.sum(x[..., None] >= ed[ry][..., 1:4], -1); L, H = ed[ry, k], ed[ry, k + 1]; e = np.minimum(np.minimum(x - L, H - x) * rows, np.minimum(v, 1 - v)); rn = r.random((5, 4, 4))[ry, k]
    j = smooth(.014, .04, e); lift = smooth(.0, .16, e + .05 * fnoise(n, 1.8, 522, lo=8)); rough = norm01(fnoise(n, 1.9, 523, lo=5)); g = norm01(fnoise(n, .7, 524, lo=50)); d, i = worley(n, 15000, 525); q = r.random((15000, 2))[i[..., 0]]; cell = smooth(.5, 2.5, d[..., 1] - d[..., 0])
    c = mix(C(136, 116, 106), C(186, 164, 150), rn[..., 0]); c = mix(c, C(150, 146, 142), rn[..., 1] * .55); c = c * (.9 + .16 * q[..., 0] * cell + .1 * g)[..., None]; c = mix(c, C(84, 74, 70), ((q[..., 1] > .88) * cell * .5)); c = c * ((.74 + .34 * rough) * (.7 + .3 * lift) * (1.08 - .2 * v))[..., None]; c = mix(c, C(104, 98, 90), smooth(.6, 1, norm01(fnoise(n, 2, 526, ax=.4, ay=3))) * .4); c = mix(C(74, 68, 62), c, j)
    save('ashlar', c); nrm('ashlar', lift * 1.7 + rough * lift * .9 + j * .3, 5)
def clinker():
    """Hard brown-red facing brick, darkened by fifty years of coal smoke, with grey joints and dark headers. 1024 = 2 m."""
    b, rn, u, v, e = bricks(8, 26, 531, .13); fine = norm01(fnoise(n, 1.2, 532, lo=30)); w = norm01(fnoise(n, 2.3, 533)); run = norm01(fnoise(n, 1.9, 534, ax=.4, ay=3)); c = mix(C(104, 58, 48), C(146, 86, 68), rn[..., 0] * .8 + fine * .2); c = mix(c, C(72, 50, 50), (rn[..., 1] > .8) * .75); c = mix(c, C(152, 112, 86), (rn[..., 1] < .1) * .55); c = c * (.76 + .32 * w + .12 * fine)[..., None]; c = mix(mix(C(104, 96, 88), C(134, 124, 114), fine), c, b); c = mix(c, C(58, 52, 50), smooth(.45, 1, run) * .55); c = mix(c, C(204, 198, 188), smooth(2.0, 2.6, fnoise(n, 1.9, 535, lo=4)) * .35); save('clinker', c); nrm('clinker', b * 1.0 + (rn[..., 2] - .5) * .25 * b + fine * .14, 4.2)
def boulder():
    """Medieval wall: big field stones bedded in pale lime mortar that is smeared half over them. 1024 = 3 m."""
    r = np.random.default_rng(541); warp = fnoise(n, 2.5, 542, lo=3) * 9; m, q = 7, 8; P = np.array([((i + .5 * (j % 2) + r.uniform(.2, .8)) / m, (j + r.uniform(.25, .75)) / q) for j in range(q) for i in range(m)]) % 1 * n; big = r.uniform(-16, 26, len(P)); PP = np.concatenate([P + np.array([a, b]) * n for a in (-1, 0, 1) for b in (-1, 0, 1)]); K = np.array([1, 1.25]); d, ix = cKDTree(PP * K).query(np.stack([(XX + warp).ravel(), (YY + np.roll(warp, 333, 1)).ravel()], 1) * K, k=3); ix = ix % len(P); dd = np.sort(d - big[ix], 1); near = ix[np.arange(len(ix)), np.argmin(d - big[ix], 1)].reshape(n, n); e = (dd[:, 1] - dd[:, 0]).reshape(n, n)
    fine = norm01(fnoise(n, 1.1, 543, lo=30)); h = norm01(fnoise(n, 2, 544)); smear = norm01(fnoise(n, 2.1, 545, lo=3)); st = smooth(20, 38, e - smear * 26 + 8); dome = smooth(6, 120, e); rn = r.random((len(P), 4))[near]; s = mix(C(110, 108, 108), C(160, 152, 142), rn[..., 0]); s = mix(s, C(152, 112, 98), (rn[..., 1] > .6) * .6); s = mix(s, C(84, 86, 92), (rn[..., 2] > .78) * .6); s = s * (.76 + .3 * h + .14 * fine)[..., None]; s = mix(s, C(56, 54, 56), smooth(1.6, 2.3, fnoise(n, .7, 546, lo=70)) * .5); li = smooth(.72, .9, norm01(fnoise(n, 2, 547))); s = mix(s, C(142, 146, 116), li * .45)
    mo = mix(C(158, 150, 136), C(204, 197, 182), fine * .5 + smear * .5); mo = mix(mo, C(112, 106, 96), smooth(.55, 1, norm01(fnoise(n, 2, 548, ax=.4, ay=3))) * .5); save('boulder', mix(mo, s, st)); nrm('boulder', st * (dome * 1.6 + .35) + h * .45 * st + fine * .14 + smear * .2, 6)
def sora():
    """What is left of a house: broken bricks, lumps of mortar and plaster, splinters and dust, all in one picture so the heaps need few real stones. 1024 = 1.6 m."""
    r = np.random.default_rng(611); fine = norm01(fnoise(n, 1.0, 612, lo=40)); h0 = norm01(fnoise(n, 2.1, 613)); grit = norm01(fnoise(n, .5, 614, lo=60)); c = mix(C(112, 98, 84), C(168, 152, 134), h0 * .55 + fine * .45); c = mix(c, C(136, 82, 64), smooth(.55, .85, norm01(fnoise(n, 1.7, 615, lo=5))) * .45) * (.78 + .34 * grit)[..., None]; H = h0 * .5 + grit * .35; lit = np.ones((n, n))
    size = np.clip(np.sort(r.pareto(1.5, 4200) * 5 + 5), 5, r.uniform(17, 34, 4200)); size = np.where(np.arange(4200) % 3 == 0, r.permutation(size), size)  # small ones on top of big ones here and there
    for q, z in enumerate(size):
        k = r.random(); long = r.uniform(1.0, 2.1) if k < .5 else r.uniform(1, 1.5); a = r.uniform(0, 6.283); cx, cy = r.uniform(0, n, 2); R_ = int(z * long * 1.6) + 9; ix = (np.arange(-R_, R_ + 1) + int(cx)); iy = (np.arange(-R_, R_ + 1) + int(cy)); X, Y = np.meshgrid(ix - cx, iy - cy); u = (X * np.cos(a) + Y * np.sin(a)) / (z * long); v = (-X * np.sin(a) + Y * np.cos(a)) / z
        e = np.minimum(1 - np.abs(u), 1 - np.abs(v)) * z  # distance to the edge in pixels
        for _ in range(3): t = r.uniform(0, 6.283); e = np.minimum(e, (r.uniform(.82, 1.25) - (u * np.cos(t) + v * np.sin(t))) * z)  # broken corners
        W = np.ix_(iy % n, ix % n); e = e + (fine[W] - .5) * 5; m = smooth(-.8, 1.2, e)
        col = mix(C(104, 62, 50), C(150, 100, 80), r.random()) if k < .5 else mix(C(138, 128, 114), C(176, 166, 149), r.random()) if k < .74 else mix(C(104, 102, 100), C(140, 134, 126), r.random()) if k < .88 else C(58, 50, 46) if k < .93 else mix(C(116, 94, 70), C(148, 126, 98), r.random())
        tilt = r.uniform(-.5, .5, 2); hh = .9 + z * .022 + (tilt[0] * u + tilt[1] * v) * .5; p = col * (.82 + .16 * fine[W] + .2 * grit[W] + .16 * (tilt[0] * u + tilt[1] * v))[..., None]; p = mix(p, C(150, 135, 117), .22 + smooth(.4, .9, h0[W] + .3 * fine[W]) * .4)
        sh = smooth(-z * .28 - 3, 0, e) * (1 - m); c[W] = c[W] * (1 - .5 * sh)[..., None]; c[W] = mix(c[W], p, m); H[W] = H[W] * (1 - m) + (H[W].mean() + hh * smooth(-1, 4, e)) * m
    c = mix(c, C(150, 136, 118), smooth(.5, .85, norm01(fnoise(n, 1.9, 616, lo=3))) * .72); save('sora', c); nrm('sora', H * .8, 4.5)
def cobble():
    """Rounded street stones in rows, wet earth and grass between. 1024 = 2 m."""
    r = np.random.default_rng(551); q, m = 12, 11; P = np.array([((i + .5 * (j % 2) + r.uniform(.32, .68)) / m, (j + r.uniform(.38, .62)) / q) for j in range(q) for i in range(m)]) % 1 * n; d, ix = cKDTree(np.concatenate([P + np.array([a, b]) * n for a in (-1, 0, 1) for b in (-1, 0, 1)])).query(np.stack([XX.ravel(), YY.ravel()], 1), k=2); d = d.reshape(n, n, 2); ix = ix[:, 0].reshape(n, n) % len(P); e = d[..., 1] - d[..., 0]; st = smooth(6, 17, e); dome = smooth(0, 62, e); rn = r.random((len(P), 3))[ix]; fine = norm01(fnoise(n, 1.1, 552, lo=30)); h = norm01(fnoise(n, 2, 553)); c = mix(C(104, 104, 108), C(160, 154, 146), rn[..., 0]); c = mix(c, C(152, 118, 106), (rn[..., 1] > .7) * .5); c = c * (.72 + .22 * fine + .2 * h)[..., None]; gap = mix(C(58, 50, 40), C(78, 84, 46), smooth(.5, .7, h)); save('cobble', mix(gap, c, st)); nrm('cobble', dome * 2.2 + st * .3 + fine * .12, 5)
def checker():
    """Cement floor tiles in two colours, worn along the way people walk. 1024 = 1.6 m, eight tiles."""
    k = 8; r = np.random.default_rng(561); fx, fy = XX / n * k, YY / n * k; i, j = fx.astype(int), fy.astype(int); u, v = fx - i, fy - j; e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); rn = r.random((k, k))[j, i]; fine = norm01(fnoise(n, 1.4, 562, lo=20)); w = norm01(fnoise(n, 2.5, 563)); c = np.where(((i + j) % 2)[..., None] > 0, C(214, 206, 188), C(64, 62, 64)) * (.88 + .16 * rn + .08 * fine)[..., None]; c = mix(c, C(138, 128, 114), smooth(.5, 1, w) * .42); c = mix(C(96, 88, 78), c, smooth(.008, .022, e)); d, _ = worley(n, 30, 564); cr = np.exp(-((d[..., 1] - d[..., 0]) / 1.2) ** 2) * (rn > .8); c = mix(c, C(50, 46, 42), cr * .8); save('checker', c); nrm('checker', smooth(0, .03, e) * .7 + fine * .1 - cr * .5 + rn * .08, 3)
def parquet():
    """Oak blocks laid herringbone fashion. 1024 = 1.6 m."""
    g = 16; L = 4; x, y = XX / n * g, YY / n * g; i, j = np.floor(x).astype(int), np.floor(y).astype(int); s = (i - j) % (2 * L); hor = s < L  # a block runs along x or along y
    bx = np.where(hor, i - s, i); by = np.where(hor, j, j - (2 * L - 1 - s)); a = np.where(hor, (x - bx) / L, (y - by) / L); b = np.where(hor, y - j, x - i); key = ((bx % g) * 31 + (by % g) * 17 + hor * 7) % 97; r = np.random.default_rng(571); rn = r.random((97, 3))[key]; gr = norm01(fnoise(n, 2, 572, ax=8, ay=.6)); gr = np.where(hor, np.roll(gr, 211, 1), gr.T); e = np.minimum(np.minimum(b, 1 - b), np.minimum(a, 1 - a) * L); c = mix(C(122, 80, 48), C(178, 126, 80), rn[..., 0] * .65 + gr * .35) * (.86 + .2 * rn[..., 1])[..., None]; w = norm01(fnoise(n, 2.4, 573)); c = mix(c, C(112, 96, 80), smooth(.55, 1, w) * .5); c = c * (.4 + .6 * smooth(.0, .05, e))[..., None]; save('parquet', c); nrm('parquet', smooth(0, .07, e) * .8 + gr * .15 + rn[..., 2] * .2, 3)
def flower(d, cx, cy, s, a, col, ink):
    """Stylised tulip on a whiplash stem, the way they drew them around 1905."""
    R = lambda x, y: (cx + (x * np.cos(a) - y * np.sin(a)) * s, cy + (x * np.sin(a) + y * np.cos(a)) * s); d.polygon([R(*p) for p in ((-.2, 0), (-.28, -.34), (-.12, -.2), (0, -.44), (.12, -.2), (.28, -.34), (.2, 0), (.08, .12), (-.08, .12))], col); d.line([R(-.1, .02), R(-.09, -.18)], ink, max(2, int(s * .02))); d.line([R(.1, .02), R(.09, -.18)], ink, max(2, int(s * .02)))
def aged(im, seed, name, bump=.3):
    c = np.asarray(im.resize((n, n), Image.LANCZOS), float) / 255; st = smooth(.55, 1, norm01(fnoise(n, 2.7, seed))); f = norm01(fnoise(n, 1.3, seed + 1, lo=22)); c = mix(c, C(132, 108, 74), st * .42); run = smooth(.75, 1, norm01(fnoise(n, 1.9, seed + 2, ax=.4, ay=4))); c = mix(c, C(104, 84, 60), run * .3) * (.9 + .12 * f)[..., None]; tear = smooth(2.3, 2.36, fnoise(n, 2.4, seed + 3, lo=3)); c = mix(c, C(206, 200, 186), tear); saveA(name, c, 1 - tear * .8); nrm(name, f * bump + norm01(fnoise(n, 2.6, seed + 4)) * .5 - tear * .6, 2)
def paperj():
    z = 2048; im = Image.new('RGB', (z, z), (222, 214, 186)); d = ImageDraw.Draw(im); U = z // 4
    for i in range(-1, 5):
        for j in range(-1, 5):
            x, y = i * U + U / 2 * (j % 2) + U / 2, j * U
            for sg in (-1, 1):
                P = [(x + sg * (U * .02 + U * .36 * np.sin(t * np.pi) * (1 - .35 * t)), y + U * (1.04 - t * 1.5)) for t in np.linspace(0, 1, 40)]; d.line(P, (112, 132, 96), 13, joint='curve'); d.line([(p[0] + sg * 16, p[1] + 9) for p in P[6:30]], (164, 172, 128), 6, joint='curve')
                q = P[-1]; flower(d, q[0], q[1], U * .34, sg * -.5, (176, 92, 84), (120, 54, 56))
                for t in (.25, .5): k = P[int(t * 39)]; d.polygon([(k[0], k[1]), (k[0] + sg * U * .17, k[1] - U * .1), (k[0] + sg * U * .2, k[1] - U * .22), (k[0] + sg * U * .06, k[1] - U * .13)], (126, 146, 106))
            flower(d, x, y - U * .16, U * .5, 0, (204, 150, 82), (150, 98, 48)); d.line([(x, y - U * .1), (x, y + U * .5)], (112, 132, 96), 11)
    aged(im, 581, 'paperj')
def papers():
    z = 2048; im = Image.new('RGB', (z, z), (196, 194, 190)); d = ImageDraw.Draw(im); U = z // 8
    for i in range(8):
        d.rectangle((i * U, 0, i * U + U * .5, z), (232, 229, 222)); [d.line([(i * U + k, 0), (i * U + k, z)], (150, 142, 132), 5) for k in (U * .06, U * .44)]
        for j in range(17):
            x, y = i * U + U * .75, j * U * .5 + (i % 2) * U * .25; s = U * .15; d.polygon([(x, y - s), (x + s * .62, y), (x, y + s), (x - s * .62, y)], (238, 232, 214)); d.ellipse((x - s * .28, y - s * .28, x + s * .28, y + s * .28), (166, 156, 142))
    aged(im, 591, 'papers')
def signs3():
    im = Image.new('RGB', (n, n), (120, 112, 100)); d = ImageDraw.Draw(im); r = np.random.default_rng(9)
    def txt(box, s, font, fill, bg=None, frame=None, fw=4, gap=8):
        x0, y0, x1, y1 = box
        if bg: d.rectangle((x0, y0, x1 - 1, y1 - 1), bg)
        if frame: d.rectangle((x0 + 5, y0 + 5, x1 - 6, y1 - 6), outline=frame, width=fw)
        L = s.split('\n'); b = [d.textbbox((0, 0), q, font=font) for q in L]; H = sum(k[3] - k[1] for k in b) + gap * (len(b) - 1); y = (y0 + y1 - H) / 2
        for q, k in zip(L, b): d.text(((x0 + x1 - (k[2] - k[0])) / 2 - k[0], y - k[1]), q, font=font, fill=fill); y += k[3] - k[1] + gap
    G, A, I = 'georgiab.ttf', 'arialbd.ttf', 'impact.ttf'
    txt((0, 0, 512, 96), 'A P T E E K K I', F(G, 56), (228, 200, 128), (22, 44, 36), (170, 140, 80)); txt((512, 0, 1024, 96), 'Kahvila Rinkeli', F('segoescb.ttf' if os.path.exists('C:/Windows/Fonts/segoescb.ttf') else G, 43), (120, 40, 36), (238, 226, 198), (120, 40, 36)); txt((0, 96, 512, 176), 'LEIPOMO', F(G, 54), (60, 38, 24), (222, 196, 140), (96, 62, 34)); txt((512, 96, 1024, 176), 'KINO LINNA', F(I, 62), (246, 226, 170), (120, 24, 24), (230, 190, 100))
    txt((0, 176, 1024, 256), 'K A N N A K S E N   P A N K K I', F(G, 50), (222, 196, 128), (52, 46, 44), None); txt((0, 256, 512, 336), 'KIRJAPAINO', F(A, 58), (240, 236, 222), (34, 48, 70), (240, 236, 222)); txt((512, 256, 1024, 336), 'KAUPPAHALLI', F(G, 52), (240, 230, 206), (66, 34, 28), (190, 150, 90)); txt((0, 336, 512, 400), 'TULLIMAKASIINI  2', F(A, 40), (30, 30, 30), (224, 218, 200), (30, 30, 30)); txt((512, 336, 1024, 400), 'RAVINTOLA TORNI', F(G, 40), (230, 206, 142), (58, 26, 26), (180, 140, 80))
    for k, (a, b) in enumerate((('LINNANKATU', 'SLOTTSGATAN'), ('VESIPORTINK.', 'VATTENPORTSG.'), ('KAUPPATORI', 'SALUTORGET'), ('TORNIKATU', 'TORNGATAN'))): x = k * 256; d.rectangle((x, 400, x + 255, 463), (24, 52, 96)); d.rectangle((x + 4, 404, x + 251, 459), outline=(232, 236, 240), width=2); txt((x, 402, x + 256, 434), a, F(A, 25), (240, 242, 244)); txt((x, 432, x + 256, 462), b, F(A, 21), (240, 242, 244))
    def poster(x, title, sub, sky, land, fig, ink):  # 192 x 288, y from 464
        y = 464
        for k in range(288): q = k / 288; d.line([(x, y + k), (x + 191, y + k)], tuple(int(a + (b - a) * q) for a, b in zip(sky, land)))
        if fig == 'ship': d.polygon([(x + 30, y + 190), (x + 165, y + 190), (x + 145, y + 218), (x + 48, y + 218)], (40, 34, 34)); d.polygon([(x + 95, y + 70), (x + 95, y + 184), (x + 40, y + 184)], (236, 226, 204)); d.polygon([(x + 101, y + 84), (x + 101, y + 184), (x + 150, y + 184)], (222, 206, 176)); d.ellipse((x + 130, y + 60, x + 166, y + 96), (244, 200, 120))
        if fig == 'pair': [(d.ellipse((x + a, y + b, x + a + 52, y + b + 62), c), d.polygon([(x + a - 22, y + 230), (x + a + 74, y + 230), (x + a + 50, y + b + 62), (x + a + 4, y + b + 62)], e)) for a, b, c, e in ((44, 92, (226, 180, 150), (38, 36, 48)), (98, 108, (238, 198, 170), (150, 40, 44)))]; d.pieslice((x + 38, y + 80, x + 102, y + 140), 180, 360, (40, 28, 24)); d.pieslice((x + 92, y + 98, x + 156, y + 168), 160, 380, (190, 130, 60)); d.ellipse((x + 100, y + 112, x + 148, y + 168), (238, 198, 170))
        if fig == 'castle': d.rectangle((x + 78, y + 84, x + 116, y + 210), (232, 224, 206)); d.pieslice((x + 74, y + 56, x + 120, y + 110), 180, 360, (70, 100, 84)); d.polygon([(x + 20, y + 214), (x + 172, y + 214), (x + 150, y + 160), (x + 46, y + 166)], (120, 108, 98)); d.rectangle((x, y + 212, x + 191, y + 236), (70, 110, 140))
        txt((x, y + 4, x + 192, y + 52), title, F(I, 30), ink); txt((x, y + 236, x + 192, y + 284), sub, F(A, 16), ink, gap=5); d.rectangle((x, y, x + 191, y + 287), outline=(40, 34, 30), width=2)
    poster(0, 'MEREN KUTSU', 'KINO LINNA\nklo 19 ja 21', (52, 84, 118), (24, 44, 70), 'ship', (244, 226, 180)); poster(192, 'KESÄYÖ', 'Suuri rakkauselokuva\nTÄNÄÄN', (228, 170, 96), (110, 44, 52), 'pair', (252, 240, 214)); poster(384, 'VIIPURI', 'KARJALAN HELMI\nTERVETULOA', (240, 214, 160), (196, 140, 96), 'castle', (60, 30, 30))
    x, y = 576, 464; d.rectangle((x, y, x + 191, y + 287), (226, 220, 202)); txt((x, y + 6, x + 192, y + 44), 'KANNAS', F(G, 34), (30, 28, 26)); d.line([(x + 8, y + 50), (x + 184, y + 50)], (40, 36, 32), 2); txt((x + 8, y + 54, x + 184, y + 82), 'KESÄKUU 1944', F(A, 17), (30, 28, 26))
    for c in range(3):
        for k in range(22):
            if c == 1 and 3 < k < 12: continue
            d.line([(x + 10 + c * 60, y + 94 + k * 8), (x + 10 + c * 60 + int(r.integers(36, 53)), y + 94 + k * 8)], (100, 94, 86), 2)
    d.rectangle((x + 68, y + 122, x + 124, y + 186), (120, 114, 104)); d.polygon([(x + 70, y + 184), (x + 92, y + 146), (x + 106, y + 166), (x + 122, y + 184)], (70, 66, 60))
    x = 768; d.rectangle((x, y, x + 255, y + 287), (34, 40, 36)); d.rectangle((x, y, x + 255, y + 287), outline=(110, 74, 44), width=9); txt((x, y + 14, x + 256, y + 54), 'Tänään', F('segoesc.ttf' if os.path.exists('C:/Windows/Fonts/segoesc.ttf') else G, 30), (236, 236, 226))
    for k, (a, b) in enumerate((('Korviketta', '2:-'), ('Rinkeli', '1:50'), ('Hernekeitto', '4:-'), ('Karjalanp.', '3:-'), ('Marjamehu', '2:50'))): d.text((x + 24, y + 70 + k * 40), a, font=F('segoesc.ttf' if os.path.exists('C:/Windows/Fonts/segoesc.ttf') else G, 23), fill=(230, 230, 220)); d.text((x + 184, y + 70 + k * 40), b, font=F('segoesc.ttf' if os.path.exists('C:/Windows/Fonts/segoesc.ttf') else G, 23), fill=(240, 214, 130))
    cx, cy = 128, 882; d.rectangle((0, 752, 255, 1023), (120, 112, 100)); d.ellipse((2, 756, 254, 1008), (232, 226, 208), (38, 34, 30), 9)  # tower clock, 20.10
    for k, q in enumerate(('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')): a = k * np.pi / 6; t = Image.new('L', (90, 90), 0); td = ImageDraw.Draw(t); b = td.textbbox((0, 0), q, font=F(G, 27)); td.text((45 - (b[0] + b[2]) / 2, 45 - (b[1] + b[3]) / 2), q, font=F(G, 27), fill=255); t = t.rotate(-np.degrees(a), Image.BICUBIC); im.paste(Image.new('RGB', (90, 90), (26, 24, 24)), (int(cx + np.sin(a) * 92 - 45), int(cy - np.cos(a) * 92 - 45)), t)
    for a, L, w in ((np.radians(20.17 * 30), 56, 13), (np.radians(10 * 6), 88, 8)): d.line([(cx - np.sin(a) * 18, cy + np.cos(a) * 18), (cx + np.sin(a) * L, cy - np.cos(a) * L)], (22, 20, 20), w)
    d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), (150, 116, 56))
    x0, y0 = 256, 752  # pharmacy jars, 384 x 128
    d.rectangle((x0, y0, x0 + 383, y0 + 127), (44, 34, 28)); xx = x0 + 6
    while xx < x0 + 370:
        w = int(r.integers(16, 30)); h = int(r.integers(54, 92)); c = tuple(int(q) for q in r.choice([[226, 222, 208], [112, 66, 34], [60, 88, 74], [70, 86, 120], [214, 208, 190]])); d.rounded_rectangle((xx, y0 + 122 - h, xx + w, y0 + 124), 4, c, (24, 20, 18)); d.rectangle((xx + w * .3, y0 + 112 - h, xx + w * .7, y0 + 122 - h), tuple(int(q * .7) for q in c)); d.rectangle((xx + 3, y0 + 122 - h * .66, xx + w - 3, y0 + 122 - h * .3), (236, 228, 202)); d.line([(xx + 6, y0 + 122 - h * .48), (xx + w - 6, y0 + 122 - h * .48)], (80, 60, 44), 2); xx += w + int(r.integers(2, 8))
    x0 = 640; d.rectangle((x0, y0, x0 + 383, y0 + 127), (70, 48, 32)); xx = x0 + 6  # bread, 384 x 128
    while xx < x0 + 350:
        k = r.random(); c = tuple(int(q) for q in np.array([[166, 104, 50], [122, 72, 36], [196, 144, 84]][int(r.integers(0, 3))]) * r.uniform(.85, 1.1))
        if k < .5: w = int(r.integers(58, 84)); d.rounded_rectangle((xx, y0 + 74, xx + w, y0 + 122), 22, c, (52, 32, 18), 2); [d.line([(xx + w * t, y0 + 80), (xx + w * t - 12, y0 + 100)], (222, 184, 130), 4) for t in (.35, .55, .75)]
        else: w = 62; d.ellipse((xx, y0 + 62, xx + w, y0 + 122), c, (52, 32, 18), 2); d.ellipse((xx + 22, y0 + 82, xx + 40, y0 + 102), (56, 38, 26))
        xx += w + int(r.integers(2, 9))
    x0, y0 = 256, 880; d.rectangle((x0, y0, x0 + 255, y0 + 143), (92, 66, 42))  # type case, 256 x 144
    for i in range(8):
        for j in range(5): a, b = x0 + 5 + i * 31, y0 + 5 + j * 27; d.rectangle((a, b, a + 27, b + 23), (40, 30, 22)); [d.rectangle((a + p, b + q, a + p + 4, b + q + 4), (150, 150, 152)) for p, q in r.integers(1, 20, (int(r.integers(3, 14)), 2))]
    x0 = 512; d.rectangle((x0, y0, x0 + 255, y0 + 143), (230, 228, 220)); q = np.asarray(im.crop((x0, y0, x0 + 256, y0 + 144)), float).copy(); g = norm01(fnoise(256, 2.6, 600))[:144, :256]; yy, xx_ = np.mgrid[0:144, 0:256]; hill = 86 + 14 * np.sin(xx_ / 31) + 8 * np.sin(xx_ / 13 + 1); s = np.where(yy < hill, 196 - yy * .5 + g * 20, 70 + g * 46); s *= 1 - .45 * (np.hypot((xx_ - 128) / 150, (yy - 72) / 92) ** 2); q[...] = s[..., None]; im.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), (x0, y0)); d.rectangle((x0 + 118, y0 + 52, x0 + 128, y0 + 92), (30, 30, 30)); d.ellipse((x0 + 116, y0 + 42, x0 + 130, y0 + 56), (40, 40, 40))  # a film still, 256 x 144
    txt((768, 880, 1024, 952), 'KASSA', F(G, 44), (228, 200, 128), (40, 34, 32), (170, 140, 80)); txt((768, 952, 896, 1024), 'WC', F(A, 44), (30, 30, 30), (226, 222, 206), (30, 30, 30)); txt((896, 952, 1024, 1024), '8', F(A, 56), (240, 242, 244), (24, 52, 96), (240, 242, 244))
    a = np.asarray(im, float) / 255; g = norm01(fnoise(n, 1.8, 601, lo=4)); a = a * (.86 + .16 * g)[..., None]; a = mix(a, C(96, 70, 50), smooth(1.9, 2.4, fnoise(n, 1.7, 602, lo=8)) * .6); save('signs3', a); nrm('signs3', g * .3, 2)
def rooms():
    """Nine back walls of rooms, seen straight on: what stands behind the windows of houses one cannot enter. 3 x 3 cells of 341 pixels, each 3.2 m wide and 2.9 m high."""
    Z = 682; sheet = np.zeros((n, n, 3)); r = np.random.default_rng(12); m = lambda v: int(v * Z / 3.2); fy = lambda h: int(Z - h * Z / 2.9)
    looks = [((168, 150, 112), 'stripe', 'sofa'), ((122, 140, 128), 'flower', 'bed'), ((176, 128, 108), 'plain', 'kitchen'), ((142, 150, 170), 'stripe', 'books'), ((190, 176, 140), 'flower', 'table'), ((116, 100, 90), 'plain', 'office'), ((150, 164, 134), 'stripe', 'stove'), ((184, 168, 154), 'plain', 'empty'), ((156, 116, 104), 'flower', 'piano')]
    for i, (base, pat, what) in enumerate(looks):
        im = Image.new('RGB', (Z, Z), base); d = ImageDraw.Draw(im); lt, dk = tuple(min(255, int(c * 1.14)) for c in base), tuple(int(c * .8) for c in base); wood = [(92, 60, 38), (70, 46, 32), (120, 82, 50)][i % 3]; wd = tuple(int(c * .6) for c in wood)
        if pat == 'stripe': [d.rectangle((x, 0, x + 12, Z), lt) for x in range(0, Z, 34)]
        if pat == 'flower': [(d.ellipse((x + (y // 44 % 2) * 22 - 6, y - 6, x + (y // 44 % 2) * 22 + 6, y + 6), lt), d.line([(x + (y // 44 % 2) * 22, y + 6), (x + (y // 44 % 2) * 22, y + 18)], dk, 3)) for x in range(0, Z + 44, 44) for y in range(0, Z, 44)]
        d.rectangle((0, 0, Z, fy(2.62)), (214, 206, 190)); d.rectangle((0, fy(2.64), Z, fy(2.58)), tuple(int(c * .7) for c in base)); d.rectangle((0, fy(.14), Z, Z), wd)
        B = lambda x0, x1, h0, h1, c, o=None: (d.rectangle((m(x0) + 8, fy(h1) + 6, m(x1) + 12, fy(h0)), tuple(int(q * .55) for q in base)), d.rectangle((m(x0), fy(h1), m(x1), fy(h0)), c, o or tuple(int(q * .5) for q in c), 3))
        def picture(x, h, w, g, c): B(x, x + w, h, h + g, (150, 116, 62)); d.rectangle((m(x) + 9, fy(h + g) + 9, m(x + w) - 9, fy(h) - 9), c); d.polygon([(m(x) + 9, fy(h) - 9), (m(x + w * .5), fy(h + g * .6)), (m(x + w) - 9, fy(h) - 9)], tuple(int(q * .6) for q in c))
        def lampstand(x, h): d.rectangle((m(x) - 3, fy(h), m(x) + 3, fy(h - .3)), (150, 120, 60)); d.polygon([(m(x - .16), fy(h)), (m(x + .16), fy(h)), (m(x + .08), fy(h + .24)), (m(x - .08), fy(h + .24))], (222, 196, 140))
        if what == 'sofa': B(.7, 2.6, .12, .98, (124, 54, 48)); B(.7, 2.6, .3, .52, (142, 66, 56)); B(.6, .78, .1, .66, wood); B(2.52, 2.7, .1, .66, wood); picture(1.2, 1.4, .9, .62, (120, 146, 150)); picture(.35, 1.5, .5, .5, (160, 140, 100)); B(2.8, 3.1, .1, .8, wood); lampstand(2.95, 1.12)
        if what == 'bed': B(.3, 1.5, .1, 1.15, wood); B(.36, 2.3, .28, .62, (214, 208, 192)); B(.7, 2.3, .26, .56, (96, 110, 134)); B(.4, .8, .56, .76, (232, 228, 214)); B(2.45, 3.05, .1, 1.95, wood); d.line([(m(2.75), fy(1.95)), (m(2.75), fy(.1))], wd, 4); picture(1.35, 1.45, .55, .7, (150, 126, 110))
        if what == 'kitchen': B(.2, 1.7, .1, .92, (196, 200, 186)); [B(.24 + k * .48, .68 + k * .48, .16, .84, (206, 210, 196)) for k in range(3)]; B(.2, 1.7, 1.5, 1.56, wood); [d.rectangle((m(.28 + k * .2), fy(1.56 + .1 + .06 * (k % 3)), m(.42 + k * .2), fy(1.56)), c) for k, c in enumerate(((200, 60, 50), (70, 100, 130), (226, 220, 200), (190, 150, 70), (110, 130, 90), (226, 220, 200), (150, 70, 60)))]; B(2.0, 2.95, .1, .95, (60, 58, 58)); d.rectangle((m(2.16), fy(.7), m(2.5), fy(.45)), (24, 22, 22)); B(2.6, 2.78, .95, 2.9, (54, 52, 52)); d.ellipse((m(2.1), fy(1.14), m(2.42), fy(.95)), (176, 178, 176))
        if what == 'books':
            B(.25, 2.0, .1, 2.2, wood)
            for q in range(5):
                x = .33; h = .2 + q * .4
                while x < 1.86: w = r.uniform(.03, .08); d.rectangle((m(x), fy(h + r.uniform(.2, .31)), m(x + w), fy(h)), tuple(int(v) for v in r.choice([[120, 44, 38], [48, 62, 86], [170, 140, 88], [70, 88, 62], [206, 194, 166], [80, 56, 40]]))); x += w + .008
                d.rectangle((m(.28), fy(h), m(1.97), fy(h - .04)), wd)
            B(2.25, 3.0, .1, .5, (96, 70, 48)); B(2.25, 3.0, .5, 1.16, (104, 78, 52)); picture(2.3, 1.5, .6, .5, (140, 150, 130))
        if what == 'table': B(1.0, 2.4, .7, .78, wood); [B(x, x + .07, .1, .7, wood) for x in (1.08, 2.24)]; [(B(x, x + .4, .42, .47, wood), B(x + s, x + s + .06, .1, 1.0, wood)) for x, s in ((.5, 0), (2.5, .34))]; d.polygon([(m(1.5), fy(1.9)), (m(1.9), fy(1.9)), (m(1.78), fy(2.1)), (m(1.62), fy(2.1))], (226, 196, 130)); d.line([(m(1.7), fy(2.1)), (m(1.7), 0)], (60, 50, 40), 4); picture(.3, 1.3, .6, .8, (110, 128, 140)); d.ellipse((m(1.55), fy(.98), m(1.85), fy(.78)), (90, 120, 150)); [d.line([(m(1.7), fy(.95)), (m(1.7 + q), fy(1.3))], (90, 110, 60), 5) for q in (-.14, 0, .13)]
        if what == 'office': B(.5, 2.1, .1, .84, wood); [B(.58, 1.0, .16 + k * .22, .34 + k * .22, tuple(int(c * 1.15) for c in wood)) for k in range(3)]; B(2.3, 3.0, .1, 1.5, (86, 92, 82)); [d.line([(m(2.34), fy(h)), (m(2.96), fy(h))], (50, 54, 48), 4) for h in (.5, .85, 1.2)]; B(.7, 1.9, 1.35, 2.2, (190, 180, 146)); [d.line([(m(r.uniform(.75, 1.85)), fy(r.uniform(1.4, 2.15))) for _ in range(5)], c, 4) for c in ((96, 120, 140), (150, 60, 50), (110, 120, 80))]; lampstand(1.75, 1.1)
        if what == 'stove': B(.25, 1.15, .05, 2.6, (206, 212, 200)); [d.line([(m(.25), fy(h)), (m(1.15), fy(h))], (150, 158, 146), 3) for h in np.arange(.25, 2.6, .22)]; [d.line([(m(.25 + k * .225), fy(2.6)), (m(.25 + k * .225), fy(.05))], (150, 158, 146), 3) for k in range(1, 4)]; B(.55, .85, .45, .8, (150, 120, 60)); B(1.6, 2.9, .1, .9, wood); B(1.75, 2.75, 1.2, 1.95, (170, 180, 182)); d.line([(m(1.9), fy(1.3)), (m(2.4), fy(1.85))], (214, 222, 222), 9); lampstand(1.8, 1.2)
        if what == 'empty': B(1.9, 2.75, .02, 2.1, (138, 104, 72)); B(2.0, 2.65, 1.15, 1.95, (126, 94, 64)); B(2.0, 2.65, .2, 1.0, (126, 94, 64)); d.rectangle((m(.6), fy(1.9), m(1.3), fy(1.2)), lt); B(.5, 1.0, .1, .45, (150, 122, 80)); d.polygon([(m(1.1), fy(.12)), (m(1.5), fy(.12)), (m(1.42), fy(.3)), (m(1.2), fy(.34))], (190, 184, 168)); d.polygon([(m(.1), fy(2.62)), (m(.7), fy(2.62)), (m(.5), fy(2.2)), (m(.3), fy(2.35))], (196, 186, 166))
        if what == 'piano': B(.6, 2.1, .1, 1.3, (44, 32, 28)); B(.52, 2.18, .68, .78, (52, 38, 32)); [d.rectangle((m(.66 + k * .055), fy(.77), m(.7 + k * .055), fy(.71)), (232, 228, 214)) for k in range(26)]; picture(.95, 1.55, .75, .6, (150, 110, 84)); B(1.15, 1.6, .1, .5, (90, 40, 36)); lampstand(.8, 1.56); B(2.5, 3.0, .1, 1.1, wood); d.ellipse((m(2.58), fy(1.42), m(2.92), fy(1.1)), (170, 100, 64)); [d.line([(m(2.75), fy(1.35)), (m(2.75 + q), fy(1.8))], (70, 100, 56), 7) for q in (-.2, -.07, .1, .22)]
        a = np.asarray(im.resize((341, 341), Image.LANCZOS), float) / 255; yy, xx = np.mgrid[0:341, 0:341] / 341; a = a * (.62 + .38 * np.exp(-((xx - .5) ** 2 + (yy - .55) ** 2) * 2.6))[..., None]; a = a * (.92 + .1 * norm01(fnoise(341, 1.6, 700 + i)))[..., None]; y0, x0 = (i // 3) * 341, (i % 3) * 341; sheet[y0:y0 + 341, x0:x0 + 341] = a
    sheet[1023] = sheet[1022]; sheet[:, 1023] = sheet[:, 1022]; save('rooms', sheet); save('rooms_n', np.ones((8, 8, 3)) * np.array([.5, .5, 1]))
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    L = sys.argv[1:] or ['lime', 'ashlar', 'clinker', 'boulder', 'cobble', 'checker', 'parquet', 'paperj', 'papers', 'signs3', 'rooms', 'sora']
    with ProcessPoolExecutor(5) as ex: [f.result() for f in [ex.submit(globals()[k]) for k in L]]
