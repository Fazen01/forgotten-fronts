"""The floor of the Finnish summer forest: a carpet of feather moss, needles and cones where it is thin, blueberry and lingonberry leaves, a little grey lichen.
python tools/gen/summer_floor.py  -> public/assets/textures/s_floor.webp + s_floor_n.webp"""
import summer
from forest_ground import *
def floor():
    b, h = earth(1701, C(44, 32, 21), C(100, 72, 47), .7); c = bed(1702, b, h); R = c.R; straw_(c, 9000, (6, 13), ('bracken', 'copper', 'dead', 'dry', 'wood'), (.7, 1.2)); twigs(c, 34, (40, 170), (.9, 2.2), ('wood', 'grey', 'deadwood')); g0 = norm01(fnoise(N, 2.3, 1703, lo=2)); g1 = norm01(fnoise(N, 2.1, 1704, lo=3)); PAL.update({'feather moss': (C3(.040, .070, .014), C3(.135, .172, .034), C3(.18, .22, .05)), 'lichen': (C3(.170, .185, .140), C3(.400, .420, .340), C3(.3, .32, .26))})
    for i in range(21000):  # little fronds that lie over each other
        x, y = R.uniform(0, N), R.uniform(0, N); g = g0[int(y), int(x)]; z = i / 21000
        if g > .30 + .16 * R.random(): L = R.uniform(7, 16); c.leaf(x, y, R.uniform(0, 6.28), L, L * .40, 'ovate', 'feather moss' if R.random() < .72 else 'moss', np.clip(R.normal(.20 + .62 * g, .20), 0, 1), tuple(R.normal(0, .45, 2)), R.normal(0, .3), .2, .2, (0, 0, 0), .1, .8, ao=.22, blur=1.6, dark=.42 + .42 * g + .34 * z, h=.14 + .34 * g)
    for i in range(1500):
        x, y = R.uniform(0, N), R.uniform(0, N); z = i / 1500; g = g1[int(y), int(x)]; a = R.uniform(0, 6.28); d = .55 + .5 * z; hh = .34 + .4 * z
        if g < .40: L = R.uniform(7, 12); [c.leaf(x, y, a + k * 1.256, L, L * .60, 'oval', 'blueberry' if g < .25 else 'lingon', R.random(), tuple(R.normal(0, .2, 2)), 0, .4, .3, (0, 0, 0), .07, .8, ao=.30, blur=2.4, dark=d, h=hh) for k in range(5)]
        elif g > .72: L = R.uniform(16, 40); [c.leaf(x, y, a + k * .9 + R.normal(0, .3), L * R.uniform(.7, 1.1), R.uniform(1.6, 2.8), 'blade', 'straw' if R.random() < .35 else 'grass', R.random(), (0, 0), R.normal(0, .4), .3, .1, (0, 0, 0), .1, .8, ao=.24, blur=2., dark=d * .95, h=hh) for k in range(6)]
        elif .505 < g < .53: [c.leaf(x + R.normal(0, 7), y + R.normal(0, 7), R.uniform(0, 6.28), 8, 3.4, 'ovate', 'lichen', R.random(), (0, 0), 0, .2, .2, (0, 0, 0), .1, .6, ao=.2, blur=1.2, dark=.9, h=hh) for k in range(16)]
    straw_(c, 1500, (6, 13), ('bracken', 'copper', 'dry'), (.75, 1.1), .6); twigs(c, 13, (60, 220), (1.1, 2.6), ('grey', 'deadwood'), h=.7)
    for _ in range(7): forest.cone(c, R.uniform(30, N - 80), R.uniform(30, N - 30), R.uniform(-1.2, 1.2), R.uniform(22, 30), R.uniform(7, 9))
    cover(c, 's_floor', h, .85, 4, 1.05)
if __name__ == '__main__': floor()
