"""Paints the leaves of the Dutch river country in the third week of September: willow, poplar, lime, elm, horse chestnut that is turning brown, apple trees full of red fruit, hawthorn with berries, ivy, reed, nettles, beet, meadow grass, sunflowers and dahlias for the gardens, lily pads for the moat.
Same brushes as jungle.py, forest.py and autumn.py.   python tools/gen/veertree.py [cell ...]   then packs veertree.webp + veertree_n.webp (4096 x 2048)"""
import sys, os, numpy as np
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jungle as J, forest as F, autumn as A
from jungle import Cell, C3, PAL, fit
from autumn import branch, lime, plain, chest, oak, fruits, heads, reed, clipped, fallen
pi, up = np.pi, -np.pi / 2
PAL.update({
    'willow': (C3(.085, .130, .050), C3(.330, .405, .200), C3(.38, .45, .17)), 'willowpale': (C3(.230, .290, .180), C3(.500, .560, .400), C3(.45, .50, .28)), 'popgreen': (C3(.052, .100, .016), C3(.210, .285, .044), C3(.36, .42, .10)), 'popgold': (C3(.280, .200, .016), C3(.600, .460, .060), C3(.62, .52, .12)), 'linden': (C3(.044, .090, .016), C3(.170, .252, .040), C3(.33, .41, .09)), 'lindenlight': (C3(.110, .150, .018), C3(.330, .370, .050), C3(.44, .46, .11)),
    'elm': (C3(.032, .068, .018), C3(.125, .188, .044), C3(.27, .34, .10)), 'chestgreen': (C3(.050, .082, .016), C3(.190, .235, .042), C3(.33, .37, .10)), 'thorn': (C3(.034, .070, .016), C3(.128, .190, .038), C3(.28, .35, .09)), 'bramble': (C3(.030, .062, .018), C3(.115, .168, .042), C3(.25, .31, .10)), 'blackberry': (C3(.020, .010, .026), C3(.100, .040, .100), C3(.12, .05, .1)), 'ivy': (C3(.016, .046, .014), C3(.072, .142, .036), C3(.18, .26, .08)),
    'beet': (C3(.040, .100, .016), C3(.150, .280, .044), C3(.32, .44, .09)), 'meadow': (C3(.066, .130, .020), C3(.200, .305, .050), C3(.32, .40, .10)), 'nettle': (C3(.040, .086, .020), C3(.140, .220, .050), C3(.28, .36, .10)), 'sunpetal': (C3(.600, .320, .010), C3(.930, .640, .040), C3(.9, .65, .08)), 'tansy': (C3(.500, .340, .014), C3(.880, .690, .060), C3(.8, .6, .1)), 'redapple': (C3(.300, .012, .010), C3(.620, .070, .026), C3(.6, .2, .06)), 'greenapple': (C3(.260, .300, .030), C3(.600, .610, .110), C3(.6, .6, .15)), 'straw': (C3(.250, .180, .060), C3(.590, .450, .180), C3(.5, .4, .18)),
})
def sunflowers(seed):
    """Tall stalks with broad leaves, heavy yellow heads on them."""
    c = Cell(512, 512, seed); R = c.R; H = []
    for i in range(7):
        x = 256 + (i - 3) * 20; o = (i - 3) / 3; a = up + o * .34 + R.normal(0, .04); L = R.uniform(280, 430) * (1 - .12 * abs(o)); P = F.bend(x, 510, a, L, R.normal(0, .2), 9); c.stem(P, 4.4, 2.6, 'green stem', .5, .2); H.append((R.random(), P[-1])); [c.leaf(P[j][0], P[j][1], a + s * R.uniform(.8, 1.35), R.uniform(58, 88), R.uniform(38, 54), 'heart', 'nettle', np.clip(R.normal(.5, .2), 0, 1), tuple(R.normal(0, .3, 2)), 0, .3, .3, (5, .8, .2), .05, .95, dark=.6 + .06 * j, ao=.3, blur=4) for j in range(2, 8) for s in ((-1, 1) if j % 2 else (1,))]
    for z, (x, y) in sorted(H, key=lambda q: q[0]): x, y = np.clip(x, 62, 450), max(62, y); [c.leaf(x, y, k * 2 * pi / 18 + R.normal(0, .06), R.uniform(44, 54), 15, 'lance', 'sunpetal', R.random(), tuple(R.normal(0, .3, 2)), 0, .2, .3, (0, 0, 0), .02, .9, dark=.72 + .35 * z, ao=.25, blur=2) for k in range(18)]; c.leaf(x - 23, y, 0, 46, 46, 'oval', 'chestbrown', .35, (0, 0), 0, .1, -.5, (0, 0, 0), .04, .2, dark=.8, ao=.4, blur=3)
    return fit(c)
def beet(seed):
    """One sugar beet: a fan of long wavy leaves."""
    c = Cell(512, 512, seed); R = c.R
    for i in range(17): z = i / 17; o = ((i * 7) % 17 - 8) / 8; a = up + o * 1.05; L = R.uniform(250, 380) * (1 - .22 * abs(o)); P = F.bend(256 + o * 14, 508, a, L * .5, o * .2, 5); c.stem(P, 6, 4.4, 'lindenlight', .6, .2); x, y = P[-2]; c.leaf(x, y, a + o * .15, L * .66, L * .27, 'ovate', 'beet', np.clip(R.normal(.5, .2), 0, 1), tuple(R.normal(0, .3, 2)), o * .3, .35, .4, (7, .75, .22), .10, .95, dark=.52 + .55 * z, ao=.3, blur=5, brown=(R.random() < .15) * .3)
    return fit(c)
def ivy(seed, w=1024, h=512):
    """Ivy on a wall: a curtain of leaves that hang like tiles."""
    c = Cell(w, h, seed); R = c.R
    for i in range(16): x = w * (.08 + .84 * R.random()); P = [np.clip(p, (30, 20), (w - 30, h - 4)) for p in F.bend(x, h - 4, up + R.normal(0, .25), R.uniform(260, 470), R.normal(0, .4), 10, .08, R)]; c.stem(P, 3.2, 1.2, 'deadwood', .4, .2)
    n = 700
    for i in range(n):
        x, y = R.uniform(46, w - 46), R.uniform(40, h - 40); e = min(1, (1 - abs(2 * x / w - 1) ** 3) * 1.25) * h * .92
        if h - y > e * (.72 + .30 * J.SOFT[int(x) % 1024, 7]) or R.random() < .06: continue
        z = i / n; a, L = pi / 2 + R.normal(0, .4), R.uniform(26, 40); [c.leaf(x, y, a + da, L * f, L * .52 * f, 'ovate', 'ivy' if R.random() < .94 else 'linden', np.clip(R.normal(.5, .22), 0, 1), (R.normal(0, .22), -.15 + R.normal(0, .22)), 0, .3, .2, (4, .85, .16), .05, .8, dark=.42 + .62 * z, ao=.24, blur=3.5) for da, f in ((-.95, .72), (.95, .72), (0, 1.))]
    return fit(c, 3)
def pads(seed):
    """Water lilies: green leaves, two flowers still open."""
    c = Cell(512, 512, seed); R = c.R
    for x, y, r in ((250, 256, 118), (104, 116, 84), (412, 404, 86), (120, 408, 80), (416, 122, 78), (262, 74, 54), (256, 444, 52)):
        g = R.uniform(0, 6.28); n = 20; pal = ['thorn', 'meadow', 'thorn', 'lindenlight'][int(R.integers(4))]; [c.leaf(x, y, g + .16 + k * (2 * pi - .32) / (n - 1), r * R.uniform(.97, 1.01), r * .36, 'blunt', pal, np.clip(.5 + R.normal(0, .07), 0, 1), (0, 0), 0, .14, 0, (0, 0, 0), .05, .5, ao=.04, blur=3) for k in range(n)]
    for x, y in ((176, 250), (344, 316)): [c.leaf(x, y, k * 2 * pi / 11 + q * .28, 46 - q * 13, 17, 'lance', 'apple' if False else 'willowpale', .95, (0, 0), 0, .2, .3, (0, 0, 0), .02, .9, dark=1.35, ao=.3, blur=2) for q in range(2) for k in range(11)]; c.leaf(x - 9, y, 0, 18, 18, 'oval', 'tansy', .7, (0, 0), 0, .1, -.4, (0, 0, 0), .01, .3, ao=.3, blur=2)
    return fit(c, 3)
W_ = {'willow': .78, 'willowpale': .16, 'popgold': .06}; P_ = {'popgreen': .80, 'popgold': .20}; L_ = {'linden': .82, 'lindenlight': .18}
CELLS = {
    'ivy': (0, 0, 1024, 512, lambda: ivy(1401)), 'litter': (1024, 0, 512, 256, lambda: fallen(1402, ((lime, 'limegold'), (plain, 'popgold'), (chest, 'chestbrown'), (lime, 'lindenlight'), (plain, 'oakrust')), 24)), 'litterA': (1024, 256, 512, 256, lambda: fallen(1403, ((plain, 'popgold'), (plain, 'lindenlight'), (plain, 'greenapple')), 18, (22, 34))), 'bare': (1536, 0, 512, 512, lambda: F.bare(1404)), 'sunfl': (2048, 0, 512, 512, lambda: sunflowers(1405)), 'beet': (2560, 0, 512, 512, lambda: beet(1406)), 'pads': (3072, 0, 512, 512, lambda: pads(1407)), 'yew': (3584, 0, 512, 512, lambda: clipped(1408, 'yew', 'yewtip')),
    'wil': (0, 512, 512, 512, lambda: F.spray(1411, W_, 15, (260, 450), 17, 62, 12.5, 'lance', .085, 5, 1.5, (0, 0, 0), brown=.05)), 'wilB': (512, 512, 512, 512, lambda: F.spray(1412, W_, 12, (260, 450), 15, 66, 13, 'lance', .11, 5, 1.5, (0, 0, 0), brown=.05)), 'pop': (1024, 512, 512, 512, lambda: F.spray(1413, P_, 16, (240, 430), 12, 35, 30, 'ovate', .09, 4, 1.6, (5, .8, .16))), 'popB': (1536, 512, 512, 512, lambda: F.spray(1414, {'popgreen': .58, 'popgold': .42}, 14, (240, 430), 11, 35, 30, 'ovate', .10, 4, 1.6, (5, .8, .16))),
    'lime': (2048, 512, 512, 512, lambda: branch(1415, lime, L_, 9, LL=(38, 54))), 'limeB': (2560, 512, 512, 512, lambda: branch(1416, lime, {'linden': .62, 'lindenlight': .26, 'limegold': .12}, 9, LL=(38, 54))), 'elm': (3072, 512, 512, 512, lambda: branch(1417, plain, {'elm': .86, 'lindenlight': .14}, 10, LL=(38, 54))), 'chest': (3584, 512, 512, 512, lambda: branch(1418, chest, {'chestgreen': .56, 'chestbrown': .24, 'chestgold': .20}, 7, LL=(66, 92), step=1, br=.25)),
    'apple': (0, 1024, 512, 512, lambda: fruits(branch(1421, plain, {'appleleaf': .55, 'linden': .45}, 9, LL=(38, 54)), 'redapple', 11, 25)), 'appleG': (512, 1024, 512, 512, lambda: fruits(branch(1422, plain, {'appleleaf': .5, 'linden': .5}, 9, LL=(38, 54)), 'greenapple', 8, 27)), 'thorn': (1024, 1024, 512, 512, lambda: fruits(branch(1423, oak, {'thorn': .92, 'lindenlight': .08}, 11, LL=(28, 40), step=4), 'rowan', 12, 14, cluster=5)), 'bramble': (1536, 1024, 512, 512, lambda: fruits(branch(1424, plain, {'bramble': .9, 'ember': .1}, 9, LL=(36, 54)), 'blackberry', 9, 17, cluster=4)),
    'reed': (2048, 1024, 512, 512, lambda: greenreed(1425)), 'nettle': (2560, 1024, 512, 512, lambda: F.spray(1426, {'nettle': .92, 'lindenlight': .08}, 13, (240, 440), 10, 62, 34, 'ovate', .10, 10, 3.0, (8, .85, .18), droop=.5)), 'meadow': (3072, 1024, 512, 512, lambda: F.grass(1427, {'meadow': .78, 'straw': .22}, 230, 150, 480, (4, 9), 9)), 'lawn': (3584, 1024, 512, 512, lambda: F.grass(1428, {'meadow': .86, 'lindenlight': .14}, 230, 130, 440, (4, 9))),
    'straw': (0, 1536, 512, 512, lambda: F.grass(1431, {'straw': .74, 'meadow': .26}, 230, 160, 480, (4, 8), 14)), 'dahlia': (512, 1536, 512, 512, lambda: heads(1432, ('dahliared', 'dahliaorange', 'rosepink'), 17, 36, 13, 4, leaf='nettle', LL=62, LW=30)), 'tansy': (1024, 1536, 512, 512, lambda: fruits(F.spray(1433, {'nettle': .7, 'meadow': .3}, 13, (240, 430), 9, 46, 13, 'lance', .10, 6, 2.0), 'tansy', 22, 15, (70, 440, 40, 260), 5)), 'aster': (1536, 1536, 512, 512, lambda: heads(1434, ('aster',), 46, 23, 15, 1, leaf='nettle')), 'willeaf': (2048, 1536, 512, 512, lambda: F.spray(1435, W_, 17, (190, 400), 13, 58, 13, 'lance', .13, 4, 1.8, (0, 0, 0))), 'cabbage': (2560, 1536, 512, 512, lambda: cabbage(1436)),
}
def greenreed(seed):
    keep = PAL['reed']; PAL['reed'] = (C3(.120, .140, .034), C3(.350, .370, .110), C3(.42, .42, .16)); c = reed(seed); PAL['reed'] = keep; return c
def cabbage(seed):
    """A head of cabbage seen from the side."""
    c = Cell(512, 512, seed); R = c.R
    for i in range(30): z = i / 30; o = np.sin(i * 2.4); a = up + o * (1.35 - 1.0 * z); L = 300 - 90 * z; c.leaf(256 + o * 60 * (1 - z), 500, a, L, L * .72, 'blunt', 'willow' if i % 3 else 'thorn', np.clip(.35 + .5 * z + R.normal(0, .1), 0, 1), tuple(R.normal(0, .25, 2)), -o * .3, .4, .5, (6, .8, .22), .08, .7, dark=.5 + .5 * z, ao=.35, blur=6)
    return fit(c)
name = lambda k: os.path.join(F.TMP, 'po_' + k + '.npz')
def do(n): CELLS[n][4]().save('po_' + n)
def pack():
    c = np.zeros((2048, 4096, 4), np.uint8); n = np.full((2048, 4096, 3), (128, 128, 0), np.uint8)
    for k, (x, y, w, h, _) in CELLS.items():
        z = np.load(name(k)); q = [z['c'][..., :3], z['a'], z['n']]; assert q[1].shape == (h, w), k; c[y:y + h, x:x + w, :3], c[y:y + h, x:x + w, 3], n[y:y + h, x:x + w] = q
    Image.fromarray(c).save(os.path.join(J.T, 'veertree.webp'), quality=86, exact=True, method=5); Image.fromarray(n).save(os.path.join(J.T, 'veertree_n.webp'), quality=84, method=5); print('packed', *(os.path.getsize(os.path.join(J.T, f)) // 1024 for f in ('veertree.webp', 'veertree_n.webp')), 'kB')
if __name__ == '__main__':
    av = sys.argv[1:]
    if av == ['pack']: pack(); sys.exit()
    with Pool(4) as pool: pool.map(do, av or [k for k in CELLS if not os.path.exists(name(k))], chunksize=1)
    pack()
