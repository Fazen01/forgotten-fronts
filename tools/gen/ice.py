"""Pictures of ice for the winter road map: clear ice sawn out of a lake (jaapinta) and a frozen waterfall (jaaputous). Same helpers as textures.py.
Run: python tools/gen/ice.py [names]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures import *
n = 1024; YY, XX = np.mgrid[0:n, 0:n]
C = lambda *c: np.array(c, float) / 255
soft = lambda beta, seed, hi=12, **k: norm01(fnoise(n, beta, seed, hi=hi, **k))
def cracks(count, seed, wob, thin):
    """Thin white planes that run through the ice."""
    d, _ = worley(n, count, seed); w = fnoise(n, 2.2, seed + 1, hi=14) * wob; e = ndi.map_coordinates(d[..., 1] - d[..., 0], [YY + w, XX + np.roll(w, 311, 0)], order=1, mode='wrap'); return np.exp(-(e / thin) ** 2) * smooth(.4, .85, soft(2, seed + 2))
def feather(count, seed, wide):
    """White veils beside a crack: the ice has split a little further in there."""
    d, _ = worley(n, count, seed); w = fnoise(n, 2.2, seed + 1, hi=14) * 26; e = ndi.map_coordinates(d[..., 1] - d[..., 0], [YY + w, XX + np.roll(w, 311, 0)], order=1, mode='wrap'); return np.exp(-e / wide) * smooth(.5, .95, soft(2, seed + 2))
def jaapinta():
    """A block of lake ice seen from the side. 1024 = 1.6 m. Clear and nearly without colour, white sheets where it has split, a few strings of bubbles."""
    deep = soft(2.6, 911, 7); lay = soft(2.0, 913, 26, ax=6, ay=.5); fine = norm01(fnoise(n, 1.2, 912, lo=30)); cr = np.maximum(cracks(12, 914, 30, 1.5), .5 * cracks(40, 917, 16, .9)); vl = feather(12, 914, 30)
    r = np.random.default_rng(921); bub = np.zeros((n, n))
    for _ in range(46):
        x, y = r.integers(0, n), r.integers(0, n)
        for k in range(r.integers(4, 22)): y += r.integers(5, 26); x += r.integers(-2, 3); s = r.uniform(.5, 2.4) ** 2; bub[y % n, x % n] += s * 9; bub[(y + 1) % n, x % n] += s * 7; bub[(y + 2) % n, x % n] += s * 4
    for _ in range(900): bub[r.integers(0, n), r.integers(0, n)] += r.uniform(1, 7)
    bub = np.clip(ndi.gaussian_filter(bub, 1.25, mode='wrap') * 1.5, 0, 1)
    # nearly without colour, as thin as these blocks are: grey-green where it is clear, milky above, and hoarfrost over the sawn sides after some days in the open
    c = mix(C(108, 126, 130), C(176, 187, 186), deep * .6 + lay * .4); c = mix(c, C(146, 170, 166), smooth(.55, .95, soft(2.4, 930, 6)) * .35); c = mix(c, C(212, 220, 220), vl * .62); c = mix(c, C(238, 242, 241), cr * .8); c = mix(c, C(216, 224, 224), bub * .6)
    rime = smooth(.42, .78, soft(2.1, 941, 18) * .6 + fine * .4); saw = .5 + .5 * np.sin((YY + XX * .12) / n * 2 * np.pi * 46 + soft(2, 942, 8) * 9); c = mix(c, C(226, 231, 232), rime * .62 + .05 * saw)
    c = c * (.97 + .05 * fine)[..., None]; save('jaapinta', c); nrm('jaapinta', deep * 1.6 + lay * .5 + fine * .12 - cr * .25 + saw * .035, 2.2); light('jaapinta', 74); light('jaapinta_n', 82)
def jaaputous():
    """Frozen waterfall. 1024 = 3 m. Thick runs that hang down beside each other, white where air is in them, blue-green in the grooves."""
    w = fnoise(n, 2.2, 931, ax=.8, ay=1.8, hi=9) * 64; w2 = fnoise(n, 2.2, 932, ax=.8, ay=2.4, hi=16) * 18; u = (XX + w) / n; v = (XX + w * .6 + w2) / n
    a = np.abs(np.sin(u * np.pi * 5)) ** .5; b = np.abs(np.sin(v * np.pi * 13 + 1)) ** .55; long = soft(1.8, 933, 60, ax=.3, ay=4); knob = soft(1.8, 934, 22, ax=1.4, ay=1.2); h = a * .5 + b * .26 + long * .14 + knob * .22; h = (h - h.min()) / (h.max() - h.min()); h = ndi.gaussian_filter(h, 1.4, mode='wrap'); fine = norm01(fnoise(n, 1.2, 939, lo=30))
    air = soft(2.2, 936, 14, ax=.7, ay=2); c = mix(C(72, 112, 138), C(158, 197, 214), smooth(.2, .72, h)); c = mix(c, C(232, 242, 248), smooth(.5, .95, h * .72 + air * .42)); c = mix(c, C(190, 186, 150), smooth(.75, 1, soft(2.4, 938, 9, ax=.5, ay=3)) * .30); c = c * (.97 + .05 * fine)[..., None]; save('jaaputous', c); nrm('jaaputous', h * 3 + fine * .05, 5)
def graniitti():
    """Bare granite of the north. 1024 = 3 m. Grey with a breath of red, dark and pale grains, long joints, black seep marks and pale lichen."""
    big = soft(2.5, 951, 6); mid = soft(2.0, 952, 40); g1 = norm01(fnoise(n, .7, 953, lo=60)); g2 = norm01(fnoise(n, .6, 954, lo=90)); d, _ = worley(n, 9, 955); w = fnoise(n, 2.4, 956, hi=9) * 9; e = ndi.map_coordinates(d[..., 1] - d[..., 0], [(YY + w) , XX + np.roll(w, 300, 0)], order=1, mode='wrap'); jo = np.exp(-(e / 1.9) ** 2) * smooth(.3, .7, soft(2, 957)); seep = smooth(.6, .95, soft(2.0, 958, 24, ax=.3, ay=5)); li = smooth(.72, .82, norm01(fnoise(n, 1.7, 959, lo=4, hi=90))) * smooth(.5, .8, soft(2.2, 960, 8))
    c = mix(C(104, 102, 104), C(160, 154, 151), big * .5 + mid * .5); c = mix(c, C(158, 128, 118), smooth(.5, .95, soft(2.3, 961, 9)) * .45); c = mix(c, C(58, 58, 62), smooth(.72, .9, g1) * .55); c = mix(c, C(204, 200, 194), smooth(.76, .94, g2) * .45); c = mix(c, C(58, 60, 64), seep * .5); c = mix(c, C(172, 178, 162), li * .5); c = mix(c, C(40, 39, 42), jo * .85); save('graniitti', c); nrm('graniitti', mid * 1.1 + big * .8 + g1 * .12 - jo * 1.1, 3)
def light(name, q=72, size=1024):
    """The same picture in a smaller file."""
    f = os.path.join(OUT, name + '.webp'); Image.open(f).convert('RGB').resize((size, size), Image.LANCZOS).save(f, quality=q, method=6)
if __name__ == '__main__': [globals()[k]() for k in (sys.argv[1:] or ['jaapinta', 'jaaputous', 'graniitti'])]
