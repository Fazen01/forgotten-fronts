"""Hand-painted signposts of the winter road map: brush letters drawn stroke by stroke, no font at all. 1024 x 512, eight boards of 512 x 128. Run: python tools/gen/raatesigns.py"""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures import *
from PIL import Image, ImageDraw
def arc(cx, cy, rx, ry, a, b, n=14): return [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
# width of the letter, then its strokes; x to the right, y down, height 1
G = {'A': (.68, [(0, 1), (.34, 0), (.68, 1)], [(.13, .66), (.55, .66)]), 'E': (.5, [(.5, 0), (0, 0), (0, 1), (.5, 1)], [(0, .48), (.42, .48)]), 'G': (.66, arc(.35, .5, .35, .5, -50, -345), [(.42, .56), (.69, .56), (.69, .8)]), 'H': (.6, [(0, 0), (0, 1)], [(.6, 0), (.6, 1)], [(0, .5), (.6, .5)]), 'I': (.02, [(0, 0), (0, 1)]), 'J': (.38, [(.38, 0), (.38, .72)] + arc(.19, .74, .19, .26, 0, 170)), 'K': (.56, [(0, 0), (0, 1)], [(.54, 0), (.02, .58)], [(.2, .42), (.57, 1)]), 'L': (.46, [(0, 0), (0, 1), (.46, 1)]), 'M': (.76, [(0, 1), (.04, 0), (.38, .68), (.72, 0), (.76, 1)]), 'N': (.6, [(0, 1), (0, 0), (.6, 1), (.6, 0)]), 'O': (.72, arc(.36, .5, .36, .5, -90, 275, 26)), 'P': (.5, [(0, 1), (0, 0), (.24, 0)] + arc(.24, .27, .27, .27, -90, 90) + [(0, .54)]), 'S': (.5, arc(.26, .26, .24, .26, -25, -260) + arc(.25, .75, .26, .25, -85, 160)), 'T': (.6, [(0, 0), (.6, 0)], [(.3, 0), (.3, 1)]), 'U': (.58, [(0, 0), (0, .68)] + arc(.29, .7, .29, .3, 180, 0) + [(.58, 0)]), 'V': (.64, [(0, 0), (.32, 1), (.64, 0)]), 'Y': (.6, [(0, 0), (.3, .5), (.6, 0)], [(.3, .5), (.3, 1)]),
     '2': (.5, arc(.25, .27, .25, .27, -165, 35) + [(0, 1), (.52, 1)]), '4': (.56, [(.4, 1), (.4, 0), (0, .68), (.56, .68)]), '5': (.48, [(.46, 0), (.06, 0), (.03, .44)] + arc(.2, .68, .28, .32, -110, 140)), 'Г': (.46, [(0, 1), (0, 0), (.46, 0)]), 'И': (.6, [(0, 0), (0, 1), (.6, 0), (.6, 1)]), 'Ц': (.66, [(0, 0), (0, 1), (.66, 1), (.66, 1.18)], [(.56, 0), (.56, 1)]), 'С': (.62, arc(.36, .5, .36, .5, -48, -312)), 'Ы': (.72, [(0, 0), (0, 1), (.22, 1)] + arc(.22, .74, .24, .26, 90, -90) + [(0, .48)], [(.72, 0), (.72, 1)]), ' ': (.3,)}
G['R'] = (.54, *G['P'][1:], [(.22, .54), (.54, 1)]); dots = lambda x: ([(x - .15, -.2), (x - .149, -.2)], [(x + .15, -.2), (x + .151, -.2)]); G['Ä'] = (.68, *G['A'][1:], *dots(.34)); G['Ö'] = (.72, *G['O'][1:], *dots(.36))
for a, b in zip('АЕКМНОРТ', 'AEKMHOPT'): G[a] = G[b]
K = 3; W, H = 1024, 512; im = Image.new('RGB', (W * K, H * K), (150, 122, 88)); d = ImageDraw.Draw(im); R = random.Random(77)
def words(cx, cy, s, h, ink, thick=.15, gap=.24, wide=None):
    """One line of brush letters, its middle at cx, cy; h = height of the letters; wide = no wider than that."""
    L = sum(G[c][0] + gap for c in s) - gap; h = min(h, wide / L) if wide else h; x = cx - L * h / 2
    for c in s:
        w, *st = G[c]; tilt, up = R.uniform(-.025, .025), R.uniform(-.02, .02)
        for line in st:
            p = [((x + (a - (b - .5) * tilt) * h) * K, (cy + (b - .5 + up + R.uniform(-.006, .006)) * h) * K) for a, b in line]; r = thick * h * K / 2; n = 0
            for (a, b), (e, f) in zip(p, p[1:]):  # a round brush, a little lighter toward the end of the stroke
                k = max(1, int(math.hypot(e - a, f - b) / 1.5))
                for i in range(k + 1): q = r * (1.04 - .1 * min(1, n / (h * K * 1.3))); X, Y = a + (e - a) * i / k, b + (f - b) * i / k; d.ellipse([X - q, Y - q, X + q, Y + q], ink); n += 1.5
        x += (w + gap) * h
def board(i, bg, edge=None): x, y = (i % 2) * 512, (i // 2) * 128; d.rectangle([x * K, y * K, (x + 512) * K, (y + 128) * K], bg); edge and d.rectangle([(x + 9) * K, (y + 9) * K, (x + 503) * K, (y + 119) * K], outline=edge, width=5 * K); return x, y
def arrow(x, y, right, ink): q = x + (462 if right else 50); g = 1 if right else -1; d.polygon([(a * K, (y + b) * K) for a, b in ((q + 26 * g, 64), (q - 12 * g, 34), (q - 12 * g, 55), (q - 40 * g, 55), (q - 40 * g, 73), (q - 12 * g, 73), (q - 12 * g, 94))], ink)
white, black, red, green, raw, cream = (212, 206, 190), (30, 28, 27), (152, 36, 28), (44, 66, 50), (158, 128, 92), (220, 210, 178)
x, y = board(0, white, black); words(x + 292, y + 66, 'SUOMUSSALMI 24', 54, black, wide=370); arrow(x, y, False, black)
x, y = board(1, white, black); words(x + 220, y + 66, 'RAATE 5', 62, black); arrow(x, y, True, black)
x, y = board(2, green, cream); words(x + 222, y + 66, 'PALOTORNI', 56, cream, wide=350); arrow(x, y, True, cream)
x, y = board(3, white, red); words(x + 256, y + 72, 'HEIKKO JÄÄ', 62, red, .17, wide=440)
x, y = board(4, white, black); words(x + 256, y + 42, 'VALTAKUNNAN RAJA', 38, black, wide=440); words(x + 256, y + 92, 'RIKSGRÄNS', 26, black)
x, y = board(5, green, cream); words(x + 256, y + 66, 'ГРАНИЦА СССР', 56, cream, wide=430)
x, y = board(6, raw); words(x + 256, y + 66, 'МИНЫ', 80, black, .18)
x, y = board(7, raw, black); words(x + 256, y + 72, 'JÄÄTYÖMAA', 60, black, wide=430)
a = np.asarray(im.resize((W, H), Image.LANCZOS), float) / 255; n = 1024; q = lambda *z, **k: norm01(fnoise(n, *z, **k))[:H]
dirt, fine, run = q(1.8, 911, lo=4), q(1.2, 912, lo=26), q(1.9, 913, ax=.5, ay=3); grain = q(1.5, 914, ax=5, ay=.5, lo=6); a *= (.80 + .24 * dirt + .1 * (grain - .5))[..., None]; w = smooth(.80, .93, fine * .55 + grain * .3 + dirt * .25)[..., None]; a = a * (1 - w * .75) + np.array([.44, .37, .29]) * w * .75; a *= 1 - .22 * smooth(.62, .92, run)[..., None]
rime = smooth(.52, .80, q(1.7, 915, lo=8) * .7 + fine * .4)[..., None] * .20; a = a * (1 - rime) + np.array([.90, .93, .97]) * rime  # hoarfrost
Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/assets/textures/raatekyltit.webp'), quality=74); h = grain * .5 + fine * .25 - w[..., 0] * .35
gx, gy = np.gradient(h, axis=1) * 2.2, np.gradient(h, axis=0) * 2.2; l = np.sqrt(gx * gx + gy * gy + 1); Image.fromarray(np.dstack([(-gx / l * .5 + .5) * 255, (gy / l * .5 + .5) * 255, (1 / l * .5 + .5) * 255]).astype('uint8')).resize((W // 2, H // 2), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/assets/textures/raatekyltit_n.webp'), quality=72); print('raatekyltit')
