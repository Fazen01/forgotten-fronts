"""Ground of central Burma in the dry season: short gold and green grass over red earth, a road of red laterite, a forest floor of big teak leaves and bamboo straw, mud of the rice fields, mossy red stone, stubble, the bed of the lake, dry grass. python tools/gen/burma_ground.py [grass road floor mud rock field bed dry]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jungle_ground as J
from jungle_ground import *
PAL.update({
    'gold': (C3(.230, .150, .042), C3(.620, .455, .170), C3(.60, .46, .20)), 'straw2': (C3(.300, .225, .100), C3(.700, .570, .320), C3(.62, .50, .28)), 'teak dry': (C3(.120, .064, .030), C3(.400, .235, .115), C3(.42, .28, .15)), 'teak pale': (C3(.220, .150, .088), C3(.500, .385, .255), C3(.50, .40, .27)),
    'teak red': (C3(.150, .042, .018), C3(.420, .150, .062), C3(.42, .20, .09)), 'blade': (C3(.060, .085, .016), C3(.235, .275, .065), C3(.36, .38, .10)), 'waterweed': (C3(.020, .045, .012), C3(.075, .130, .035), C3(.10, .16, .05)), 'lich': (C3(.26, .27, .20), C3(.55, .56, .44), C3(.5, .5, .4)),
})
def blades(c, n, size, wide, pals, where=None, dark=(.55, 1.1), h=(.25, .8), lie=.4, tuft=5):
    """Tufts of grass seen from above, some of it trodden flat."""
    R = c.R
    for i in range(n):
        x, y, z = R.uniform(0, N), R.uniform(0, N), i / n
        if where is not None and where[int(y), int(x)] < R.random(): continue
        a = R.uniform(0, 6.28); pal = str(R.choice(pals)); k = np.clip(R.normal(.5, .22), 0, 1)
        for j in range(tuft): L = R.uniform(*size); c.leaf(x, y, a + j * 6.283 / tuft * (1 - lie) + R.normal(0, .4), L, R.uniform(*wide), 'blade', pal, np.clip(k + R.normal(0, .14), 0, 1), tuple(R.normal(0, .25, 2)), R.normal(0, .35), .3, .1, (0, 0, 0), .1, .7, ao=.26, blur=2., dark=(dark[0] + (dark[1] - dark[0]) * z) * R.uniform(.9, 1.1), h=h[0] + (h[1] - h[0]) * z)
def teak(c, n, size, pals=('teak dry', 'teak dry', 'teak pale', 'teak red'), tint=(.7, 1.1), h=.5):
    """Leaves of the teak tree: as large as a plate, dry, curled, with strong ribs."""
    R = c.R
    for i in range(n): L = R.uniform(*size); c.leaf(R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.28), L, L * R.uniform(.52, .72), str(R.choice(['oval', 'ovate'])), str(R.choice(pals)), R.uniform(.1, .95), tuple(R.normal(0, .3, 2)), R.normal(0, .15), R.uniform(.2, .7), R.uniform(-1.1, .4), (int(R.integers(8, 13)), .95, .34), .05, .45, brown=.3 * R.random(), eaten=(R.random() < .4) * R.uniform(.05, .35), dark=R.uniform(*tint) * (.82 + .18 * i / n), ao=.6, blur=8., h=h * R.uniform(.7, 1.15))
def pebbles(c, n, size, pals=('stone', 'teak red', 'pale'), tint=(.7, 1.2), h=.3):
    R = c.R
    for _ in range(n): L = R.uniform(*size); c.leaf(R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.28), L, L * R.uniform(.62, .95), 'oval', str(R.choice(pals)), R.random(), (0, 0), 0, 0., 1.0, (0, 0, 0), .001, .3, ao=.5, blur=2.6, h=h, dark=R.uniform(*tint))
RED = (C(112, 56, 34), C(192, 116, 74))
def road():
    """Laterite: red, packed hard by carts, with small round stones, dust and a few leaves."""
    b, h = earth(1701, C(124, 74, 50), C(202, 144, 106), .55); n1 = norm01(fnoise(N, 2.3, 1702)); b = mix(b, C(222, 164, 118) * np.ones_like(b), smooth(.55, .85, n1) * .45); c = bed(1703, b, h); pebbles(c, 1500, (3, 8), tint=(.8, 1.25), h=.18); pebbles(c, 150, (8, 17), tint=(.75, 1.15), h=.34); crumbs(c, 260, (4, 11), ('straw2', 'dry', 'teak dry'), (.8, 1.2), .3); blades(c, 26, (16, 34), (2.2, 3.6), ('gold', 'straw2'), tuft=3, dark=(.8, 1.1)); teak(c, 3, (60, 90), h=.6); dead(c, 16, (18, 40), tint=(.8, 1.1), h=.5); cover(c, 'bu_road', h, .8, 3.2, 1.0)
def grass():
    """Short grass grazed by oxen: gold where it is dry, green in the hollows, red earth shines through."""
    b, h = earth(1711, C(96, 52, 32), C(162, 102, 66), .9); c = bed(1712, b, h); g = norm01(fnoise(N, 2.1, 1713)); crumbs(c, 900, (4, 12), ('straw2', 'dry', 'gold'), (.6, 1.1)); blades(c, 1500, (12, 30), (2.2, 3.8), ('gold', 'straw2', 'dry'), smooth(.15, .5, g) * .9, (.5, .95), (.15, .5)); blades(c, 2600, (12, 32), (2.4, 4.2), ('blade', 'blade', 'grass'), smooth(.30, .62, norm01(fnoise(N, 2.0, 1714))), (.55, 1.15), (.25, .8)); blades(c, 700, (16, 36), (2.2, 3.6), ('gold', 'straw2'), None, (.75, 1.15), (.5, .85), tuft=4); dead(c, 34, (20, 46), tint=(.8, 1.1), h=.7); teak(c, 3, (64, 90), h=.75); cover(c, 'bu_grass', h, .85, 4, 1.04)
def dry():
    """Long dry grass that has fallen over in waves."""
    b, h = earth(1721, C(104, 60, 36), C(160, 104, 66), .8); c = bed(1722, b, h); g = norm01(fnoise(N, 2.0, 1723)); blades(c, 2400, (22, 60), (2.4, 4.0), ('gold', 'straw2', 'dry'), smooth(.05, .40, g), (.5, 1.0), (.15, .6), .72); blades(c, 260, (16, 36), (2.4, 3.8), ('blade',), None, (.7, 1.0), (.4, .7)); blades(c, 1500, (24, 66), (2.2, 3.8), ('gold', 'straw2', 'straw2'), None, (.8, 1.18), (.45, .9), .8, 4); cover(c, 'bu_dry', h, .85, 4, 1.02)
def floor():
    """Under teak and bamboo in the dry season: large crackling leaves, thin bamboo leaves and sheaths, hardly any green."""
    b, h = earth(1731, C(62, 40, 26), C(126, 84, 55)); c = bed(1732, b, h); crumbs(c, 2600, (6, 18), ('dead', 'teak dry', 'wood', 'dry'), (.5, 1.)); blades(c, 900, (20, 46), (3.2, 5.6), ('straw2', 'teak pale', 'dry'), None, (.5, .9), (.15, .4), .1, 3); teak(c, 90, (44, 96), tint=(.5, .85), h=.35); twigs(c, 26, (90, 300), (1.4, 3.6), ('wood', 'grey', 'pale'), h=.5); dead(c, 150, (22, 52), tint=(.6, 1.), h=.45, rot=.5); teak(c, 46, (62, 118), tint=(.75, 1.12), h=.62); blades(c, 420, (24, 52), (3.0, 5.0), ('straw2', 'teak pale', 'gold'), None, (.8, 1.15), (.6, .8), .1, 3); teak(c, 9, (104, 140), tint=(.9, 1.15), h=.8); sprouts(c, 12, (13, 24)); cover(c, 'bu_floor', h, .95, 4, 1.10)
def mud():
    """Bottom of a flooded plot: smooth grey-brown mud, footprints of oxen, old roots of rice in rows."""
    n1, n2 = norm01(fnoise(N, 2.2, 1741)), norm01(fnoise(N, 1.4, 1742, lo=14)); h = n1 * .6 + n2 * .16; R0 = np.random.default_rng(1743); yy, xx = np.mgrid[0:N, 0:N]
    for _ in range(26):
        x, y, a = R0.uniform(0, N), R0.uniform(0, N), R0.uniform(0, 6.28); dx, dy = (xx - x + N / 2) % N - N / 2, (yy - y + N / 2) % N - N / 2; u, v = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a); d = np.hypot(u / 22, (np.abs(v) - 9) / 9); h = h - .22 * np.exp(-d ** 4) + .10 * np.exp(-((d - 1.35) / .25) ** 2)
    h = norm01(h); b = mix(C(74, 54, 40), C(136, 104, 78), np.clip(h * .8 + n2 * .2, 0, 1)); c = bed(1744, b, h); R = c.R
    for i in range(8):
        for j in range(8): x, y = (i + .5 + R.normal(0, .12)) * N / 8, (j + .5 + R.normal(0, .12)) * N / 8; [c.leaf(x, y, R.uniform(0, 6.28), R.uniform(8, 20), R.uniform(2.6, 4.2), 'blade', 'straw2' if R.random() < .7 else 'blade', R.random(), tuple(R.normal(0, .3, 2)), 0, .3, .1, (0, 0, 0), .1, .5, ao=.4, blur=2.2, h=.5) for _ in range(11)]
    crumbs(c, 240, (5, 14), ('dead', 'dry', 'straw2'), (.6, 1.)); cover(c, 'bu_mud', h, .8, 6, 1.0)
def field():
    """Under the ripe rice: earth, stalks in rows, fallen straw."""
    b, h = earth(1751, C(98, 62, 40), C(160, 112, 72), .8); c = bed(1752, b, h); R = c.R; crumbs(c, 700, (5, 14), ('straw2', 'gold', 'dry'), (.6, 1.05))
    for i in range(9):
        for j in range(9): x, y = (i + .5 + R.normal(0, .10)) * N / 9, (j + .5 + R.normal(0, .10)) * N / 9; [c.leaf(x + R.normal(0, 4), y + R.normal(0, 4), R.uniform(0, 6.28), R.uniform(12, 30), R.uniform(3, 5), 'blade', 'straw2' if R.random() < .6 else 'gold', R.random(), tuple(R.normal(0, .3, 2)), 0, .3, .1, (0, 0, 0), .1, .6, ao=.45, blur=2.4, h=.6, dark=R.uniform(.7, 1.1)) for _ in range(15)]
    blades(c, 900, (30, 84), (2.4, 3.6), ('straw2', 'gold'), None, (.7, 1.12), (.4, .85), .9, 2); cover(c, 'bu_field', h, .9, 4, 1.02)
def bedl():
    """Shore and bed of the lake: silt, weed, small shells, driftwood."""
    n1, n2 = norm01(fnoise(N, 2.2, 1761)), norm01(fnoise(N, 1.2, 1762, lo=18)); h = norm01(n1 * .6 + n2 * .3); b = mix(C(104, 84, 58), C(176, 150, 110), np.clip(h * .7 + n2 * .3, 0, 1)); c = bed(1763, b, h); g = smooth(.5, .72, norm01(fnoise(N, 2.1, 1764))); blades(c, 700, (16, 44), (2.2, 3.8), ('waterweed', 'waterweed', 'moss'), g, (.6, 1.1), (.2, .5), .5); pebbles(c, 700, (4, 11), ('stone', 'pale', 'shell'), (.8, 1.2)); crumbs(c, 420, (5, 16), ('dead', 'wood', 'dry', 'straw2'), (.6, 1.1)); twigs(c, 16, (60, 200), (1.5, 3.6), ('wood', 'grey'), h=.4); cover(c, 'bu_bed', h, .8, 5, 1.0)
def rock():
    """Red stone on the hill: worn layers, a few cracks, moss in the hollows and flat pale lichen."""
    n1, n2, n3, n4 = norm01(fnoise(N, 2.3, 1772)), norm01(fnoise(N, 1.7, 1773, lo=5)), norm01(fnoise(N, .9, 1774, lo=60)), norm01(fnoise(N, 2.0, 1775, lo=3)); rid = 1 - np.abs(norm01(fnoise(N, 2.0, 1777, lo=3)) * 2 - 1); crack = 1 - smooth(.965, .995, rid) * smooth(.35, .6, n4); lay_ = (n1 * 5 + n2 * .9) % 1; step = smooth(0, .22, lay_) * (1 - lay_ * .55); h = norm01(n1 * .40 + n2 * .24 + step * .20 + n3 * .07) * (.35 + .65 * crack)
    b = mix(C(96, 62, 47), C(188, 142, 112), np.clip(.05 + h * .75 + n3 * .20, 0, 1)); b = mix(b, C(132, 122, 108) * (.72 + .5 * n2)[..., None], smooth(.45, .70, n4) * .65); lich = smooth(.62, .70, norm01(fnoise(N, 1.6, 1778, lo=9))) * smooth(.40, .60, n1); b = mix(b, C(178, 180, 152) * (.8 + .3 * n3)[..., None], lich * .7); c = bed(1776, b, h); R = c.R; mk = smooth(.66, .44, h) * smooth(.34, .56, n2)
    for i in range(9000):
        x, y = R.uniform(0, N), R.uniform(0, N)
        if mk[int(y), int(x)] < R.random() * .8 + .12: continue
        L = R.uniform(4, 9); c.leaf(x, y, R.uniform(0, 6.28), L, L * .5, 'ovate', 'moss' if R.random() < .75 else 'blade', np.clip(R.normal(.5, .2), 0, 1), tuple(R.normal(0, .35, 2)), 0, .2, .2, (0, 0, 0), .1, .8, ao=.18, blur=1.5, dark=R.uniform(.6, 1.05), h=.22)
    dead(c, 22, (20, 44), tint=(.7, 1.05), h=.5); cover(c, 'bu_rock', h, .9, 13, 1.0)
ALL = {'grass': grass, 'road': road, 'floor': floor, 'mud': mud, 'rock': rock, 'field': field, 'bed': bedl, 'dry': dry}
if __name__ == '__main__':
    from multiprocessing import Pool
    names = [a for a in sys.argv[1:] if a in ALL] or list(ALL); P = [(n,) for n in names]
    if len(P) == 1: ALL[names[0]]()
    else:
        import subprocess
        for i in range(0, len(names), 4): [p.wait() for p in [subprocess.Popen([sys.executable, __file__, n]) for n in names[i:i + 4]]]
