"""Surfaces of the forest map: slate roofs, mossy concrete, layered rock, signs of both armies. Run: python tools/gen/eifel.py [slate concrete rock signs]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forest_ground import *
from PIL import ImageFont, ImageDraw
F = lambda f, z: ImageFont.truetype('C:/Windows/Fonts/' + f, z); B = 'arialbd.ttf'; NN = 'ARIALN.TTF' if os.path.exists('C:/Windows/Fonts/ARIALN.TTF') else 'arial.ttf'
def slate():
    """Roof of split slate laid in slanting rows, every stone with a round heel. 1024 = 2.4 m."""
    y, x = np.mgrid[0:N, 0:N].astype(float); R = np.random.default_rng(701); rows, cols = 16, 13; rh, cw = N / rows, N / cols; wob = fnoise(N, 2.2, 702) * 2.2; b = np.zeros((N, N, 3)); h = np.zeros((N, N)); top = np.full((N, N), -1.0); g = norm01(fnoise(N, 1.8, 703, ax=.8, ay=1.5)); fine = norm01(fnoise(N, 1.1, 704, lo=40)); dark = np.ones((N, N))
    # painted from the bottom row up: each row covers the head of the one below it
    for r in range(-1, rows + 1):
        for c in range(cols + 1):
            q = np.random.default_rng(701 + (c % cols) * 31 + (r % rows) * 977).random(4); cx = (c + .5 * (r % 2) + (q[0] - .5) * .12) * cw; y0 = N - (r + 0.0) * rh + (q[1] - .5) * 3; dx = (x - cx + N / 2) % N - N / 2 + wob; u = dx / (cw * .56); dy = y0 - y; low = rh * .42 * np.clip(np.abs(u + .15), 0, 1.3) ** 2.6; m = (np.abs(u) < 1) & (dy > low) & (dy < rh * 1.75)
            t = .36 + .5 * q[2]; col = mix(C(58, 64, 72), C(116, 124, 132), np.clip(t * .7 + g * .25 + fine * .12, 0, 1)); 
            if q[3] > .86: col = mix(col, C(116, 98, 82), .45)
            edge = np.minimum(dy - low, (1 - np.abs(u)) * cw * .5); hh = .5 + .4 * np.clip(edge / 5, 0, 1) - dy / (rh * 1.75) * .35 + q[2] * .12
            b[m] = col[m]; h[m] = hh[m]; dark[m] = (.42 + .58 * np.clip(edge / 5, 0, 1))[m]; sh = (np.abs(u) < 1.04) & (dy <= low) & (dy > low - 7); dark[sh] *= .72
    b = b * dark[..., None]; mo = smooth(.62, .82, norm01(fnoise(N, 2.2, 705)) * .75 + (1 - dark) * .45 + fine * .1); b = mix(b, mix(C(58, 66, 34), C(108, 116, 58), fine), mo * .75); d, _ = worley(N, 90, 706); li = smooth(15, 9, d[..., 0] + fine * 7) * smooth(.45, .6, g); b = mix(b, C(172, 174, 158), li * .55); save('schiefer', b); nrm('schiefer', h * 1.2 + mo * .25, 5); print('schiefer')
def concrete():
    """Poured against rough boards, stained by years of rain, moss in every seam. 1024 = 2.4 m, boards lie level."""
    y, x = np.mgrid[0:N, 0:N].astype(float); m = 9; v = y / N * m + fnoise(N, 2.4, 712) * .02; bi = np.floor(v).astype(int) % m; fr = v - np.floor(v); gap = np.minimum(fr, 1 - fr); R = np.random.default_rng(711); t = R.uniform(.35, .65, m)[bi]; step = R.uniform(0, 1, m)[bi]; grain = norm01(fnoise(N, 1.5, 713, ax=5, ay=.5, lo=6)); g = norm01(fnoise(N, 2.1, 714)); fine = norm01(fnoise(N, .9, 715, lo=40)); run = norm01(fnoise(N, 1.9, 716, ax=.4, ay=3.0, lo=3)); pit = smooth(2.1, 2.8, fnoise(N, 1.2, 717, lo=30)); seam = smooth(.045, .0, gap)
    b = mix(C(104, 102, 95), C(158, 154, 143), np.clip(t * .45 + g * .35 + grain * .2, 0, 1)); b = mix(b, C(70, 68, 60), smooth(.52, .9, run) * .62); b = mix(b, C(126, 104, 78), smooth(.70, .95, norm01(fnoise(N, 2.3, 718))) * .4); b *= (1 - .45 * seam - .45 * pit)[..., None]; al = smooth(.50, .78, norm01(fnoise(N, 2.2, 719)) * .8 + run * .3); b = mix(b, C(78, 86, 56), al * .5)
    h = grain * .16 + step * .22 + g * .3 - seam * .5 - pit * .6; c = bed(720, b, h * .4); r = c.R; my = norm01(fnoise(N, 2.3, 721))
    for i in range(9000):  # moss: thick along the seams, in patches elsewhere
        X, Y = r.uniform(0, N), r.uniform(0, N); q = my[int(Y), int(X)] + .55 * seam[int(Y), int(X)] + .1 * run[int(Y), int(X)]
        if q < .80 + .16 * r.random(): continue
        L = r.uniform(5, 11); c.leaf(X, Y, r.uniform(0, 6.28), L, L * .5, 'ovate', 'moss', np.clip(r.normal(.45, .2), 0, 1), tuple(r.normal(0, .4, 2)), 0, .2, .2, (0, 0, 0), .1, .8, ao=.18, blur=1.5, dark=.55 + .5 * r.random(), h=.3 * r.uniform(.6, 1.1))
    cover(c, 'moosbeton', h * .5, 1.0, 5, 1.0); print('moosbeton')
def rock_():
    """Greywacke and slate in thick crooked layers, broken across, wet below, moss and leaves on the ledges. 1024 = 3 m."""
    y, x = np.mgrid[0:N, 0:N].astype(float); w = fnoise(N, 2.6, 731, ax=1.6, ay=.9) * 13; tilt = np.sin(x / N * 2 * np.pi) * 20; R = np.random.default_rng(732); e = [0]
    while e[-1] < N - 46: e.append(e[-1] + R.uniform(16, 74))
    e[-1] = N; e = np.array(e); v = (y + w + tilt) % N; bi = np.clip(np.searchsorted(e, v, 'right') - 1, 0, len(e) - 2); lo, hi = e[bi], e[bi + 1]; fr = (v - lo) / (hi - lo); t = R.random(len(e))[bi]; out = R.random(len(e))[bi]
    # cracks across each layer
    ph = R.random((len(e), 9)); k = np.floor((x / N + ph[bi, 0]) * (3 + np.floor(ph[bi, 1] * 6)) ); xx = (x / N + ph[bi, 0]) * (3 + np.floor(ph[bi, 1] * 6)); jag = fnoise(N, 1.7, 733) * .03; f2 = (xx + jag) % 1; blk = np.random.default_rng(734).random((len(e), 16))[bi, (np.floor(xx + jag) % 16).astype(int)]; cr = smooth(.030, .0, np.minimum(f2, 1 - f2)); lay = smooth(5, 0, np.minimum(v - lo, hi - v)); g = norm01(fnoise(N, 1.7, 735, ax=1.8, ay=.8)); fine = norm01(fnoise(N, 1.1, 736, lo=30))
    b = mix(C(84, 80, 74), C(150, 142, 128), np.clip(t * .35 + blk * .3 + g * .3 + fine * .15, 0, 1)); b = mix(b, C(138, 104, 70), smooth(.60, .92, norm01(fnoise(N, 2.2, 737)) * .8 + blk * .25) * .5); b = mix(b, C(70, 76, 82), smooth(.6, .9, t) * .5); hh = (out * .55 + blk * .4) + g * .28 + fine * .08 - lay * .55 - cr * .5; b *= (1 - .62 * lay - .55 * cr)[..., None] * (.72 + .42 * smooth(1, 0, fr))[..., None]; b = mix(b, C(156, 160, 146), smooth(.8, .95, fine * .5 + norm01(fnoise(N, 2.2, 738)) * .6) * .5)
    c = bed(739, b, np.clip(hh * .35, 0, 1)); r = c.R; my = norm01(fnoise(N, 2.2, 740))
    for i in range(12000):
        X, Y = r.uniform(0, N), r.uniform(0, N); q = my[int(Y), int(X)] * .8 + .35 * smooth(.45, 0, fr[int(Y), int(X)]) + .1 * out[int(Y), int(X)]
        if q < .74 + .18 * r.random(): continue
        L = r.uniform(5, 12); c.leaf(X, Y, r.uniform(0, 6.28), L, L * .5, 'ovate', 'moss', np.clip(r.normal(.45, .22), 0, 1), tuple(r.normal(0, .4, 2)), 0, .2, .2, (0, 0, 0), .1, .8, ao=.2, blur=1.6, dark=.5 + .55 * r.random(), h=.32 * r.uniform(.6, 1.2))
    fallen(c, 26, (26, 40), (.6, 1.0), .7); cover(c, 'fels', np.clip(hh * .5, 0, 1), 1.1, 7, 1.0); print('fels')
def signs():
    """Boards of both armies and of the villages. No emblems. 1024 x 1024."""
    n = 1024; im = Image.new('RGB', (n, n), (120, 116, 108)); d = ImageDraw.Draw(im); r = np.random.default_rng(1944)
    def text(x, y, s, z, col, f=B, anchor='mm'): d.text((x, y), s, font=F(f, z), fill=col, anchor=anchor)
    def board(x, y, w, h, bg, edge=None): d.rectangle([x, y, x + w - 1, y + h - 1], bg); edge and d.rectangle([x + 5, y + 5, x + w - 6, y + h - 6], outline=edge, width=4)
    ink, yel, wh, red, ol = (26, 24, 22), (204, 162, 50), (222, 218, 206), (156, 34, 26), (74, 78, 52)
    # 0,0 and 512,0 the yellow place signs 512 x 160
    for x, s in ((0, 'Vossenack'), (512, 'Kommerscheidt')): board(x, 0, 512, 160, yel, ink); text(x + 256, 66, s, 74 if x == 0 else 62, ink); text(x + 256, 126, 'Kreis Düren', 30, ink, NN)
    # arrows 512 x 80
    def arrow(x, y, s, sub=None, left=False, bg=(188, 172, 136)):
        board(x, y, 512, 80, bg); c = (34, 30, 28); text(x + (276 if left else 236), y + (32 if sub else 42), s, 44, c, NN); sub and text(x + (276 if left else 236), y + 64, sub, 19, c, NN); q = x + (44 if left else 468); g = -1 if left else 1; d.polygon([(q + 30 * g, y + 40), (q - 6 * g, y + 14), (q - 6 * g, y + 32), (q - 26 * g, y + 32), (q - 26 * g, y + 48), (q - 6 * g, y + 48), (q - 6 * g, y + 66)], c)
    arrow(0, 160, 'KALL TRAIL', 'foot traffic only', bg=wh); arrow(512, 160, 'Kommerscheidt', '1,2 km'); arrow(0, 240, 'VOSSENACK', 'keep off the road by day', True, wh); arrow(512, 240, 'Vossenack', '1,4 km', True)
    # 0,320 mines 512 x 128 | 512,320 Achtung Minen
    board(0, 320, 512, 128, wh, red); text(256, 362, 'MINES', 74, red); text(256, 420, 'STAY INSIDE THE TAPE', 32, ink, NN); board(512, 320, 512, 128, (176, 160, 126)); text(768, 384, 'Achtung Minen!', 62, (140, 30, 24))
    # 0,448 tree bursts 512 x 128 | 512,448 saw mill
    board(0, 448, 512, 128, ol); text(256, 490, 'TREE BURSTS', 58, wh); text(256, 542, 'GET UNDER A ROOF, NOT A TREE', 29, wh, NN); board(512, 448, 512, 128, (92, 66, 44), (214, 200, 168)); text(768, 492, 'Sägewerk', 62, (226, 214, 184)); text(768, 544, 'Bretter  ·  Balken  ·  Grubenholz', 28, (226, 214, 184), NN)
    # 0,576 the mill 512 x 128 | 512,576 forester
    board(0, 576, 512, 128, (206, 200, 184), (54, 74, 60)); text(256, 620, 'Kallmühle', 62, (54, 74, 60)); text(256, 672, 'anno 1777', 30, (54, 74, 60), NN); board(512, 576, 512, 128, (54, 74, 60), (214, 206, 180)); text(768, 640, 'Forsthaus', 66, (226, 220, 198))
    # 0,704 bunker number 256 x 128 | 256,704 no smoking | 512,704 crate stencils 512 x 128
    board(0, 704, 256, 128, (150, 146, 136)); text(128, 768, '374', 92, ink); board(256, 704, 256, 128, (206, 200, 184), red); text(384, 746, 'Rauchen', 40, red, NN); text(384, 794, 'verboten', 40, red, NN); board(512, 704, 512, 128, (166, 134, 92)); text(768, 744, 'RATIONS  10-IN-1', 48, ink, NN); text(768, 798, 'U.S. ARMY', 40, ink, NN)
    # 0,832 mine gallery 512 x 96 | 512,832 street name
    board(0, 832, 512, 96, (120, 96, 68)); text(256, 880, 'Stollen 3 · 1868', 54, (38, 30, 24), NN); board(512, 832, 512, 96, (34, 58, 108)); d.rectangle([516, 836, 1019, 923], outline=(222, 224, 222), width=3); text(768, 880, 'Baptist-Palm-Weg' if False else 'Kirchstraße', 58, (230, 232, 230))
    # 0,928 chalk on wood 256 x 96 | 256,928 painted helmet box | 512,928 white tape texture 512 x 96
    board(0, 928, 256, 96, (92, 74, 56)); text(128, 976, 'Co. B', 56, (214, 212, 204), 'segoesc.ttf' if os.path.exists('C:/Windows/Fonts/segoesc.ttf') else B); board(256, 928, 256, 96, ol); text(384, 976, 'CAL .30', 50, (206, 170, 60), NN); board(512, 928, 512, 96, (226, 224, 214))
    a = np.asarray(im, float) / 255; g = norm01(fnoise(n, 1.8, 11, lo=4)); f = norm01(fnoise(n, 1.3, 12, lo=20)); a *= (.82 + .22 * g)[..., None]; w = smooth(.78, .9, f * .6 + g * .45)[..., None]; a = a * (1 - w * .55) + np.array([.36, .32, .26]) * w * .55; run = smooth(.6, .9, norm01(fnoise(n, 1.9, 13, ax=.5, ay=3)))[..., None]; a = a * (1 - .28 * run); save('eifelkyltit', a); nrm('eifelkyltit', f * .3 + w[..., 0] * .3, 1.3); print('eifelkyltit')
if __name__ == '__main__': [dict(slate=slate, concrete=concrete, rock=rock_, signs=signs)[k]() for k in (sys.argv[1:] or ['slate', 'concrete', 'rock', 'signs'])]
