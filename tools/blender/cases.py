"""Ammunition boxes of the armies that have no boxes of their own yet: no writing on them, only colours, battens, ropes and tins.
   Used by burmaleiri.py (British, Japanese) and keittio.py (Germans)."""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from kit44 import T
def case(b, M, w, d, h, mat, batten=None, stripe=None, open_=False, load='brass', seed=0):
    """Wooden box with battens round it, rope at both ends and iron catches; open_: the lid leans at the back, cartridges lie in rows inside."""
    q = random.Random(seed); t = .022; batten = batten or mat
    if open_:
        [b.box((0, sy * (d / 2 - t / 2), h / 2), (w, t, h), mat, ch=.004, M=M) for sy in (-1, 1)]; [b.box((sx * (w / 2 - t / 2), 0, h / 2), (t, d - 2 * t, h), mat, ch=.004, M=M) for sx in (-1, 1)]; b.box((0, 0, t / 2 + .004), (w - .01, d - .01, t), mat, M=M)
        b.box((0, 0, h * .30), (w - 2 * t, d - 2 * t, h * .5), 'burlap', M=M); n = max(6, int((w - .1) / .042)); [b.lathe([(0, 0), (.015, 0), (.015, .062), (.007, .075), (.0065, .098), (0, .112)], load, 7, M=M @ T(-w / 2 + .06 + (w - .12) * i / (n - 1), y, h * .55 - q.uniform(0, .02))) for i in range(n) for y in (-d * .24, 0, d * .24) if q.random() < .86]
        L = M @ T(0, d / 2 + .10, h * .52, rx=-76); b.box((0, 0, 0), (w + .03, d + .03, t), mat, ch=.004, M=L); [b.box((sx * w * .33, 0, .017), (.055, d - .04, .016), batten, M=L) for sx in (-1, 1)]
    else:
        b.box((0, 0, h / 2 - .008), (w, d, h - .016), mat, ch=.006, M=M); b.box((0, 0, h + .004), (w + .03, d + .03, .026), mat, ch=.006, M=M); [b.box((sx * w * .33, 0, h + .026), (.055, d + .02, .018), batten, ch=.004, M=M) for sx in (-1, 1)]
        [b.box((sx * w * .22, -d / 2 - .012, h - .05), (.05, .018, .075), 'steel', ch=.004, M=M) for sx in (-1, 1)]
    [b.box((sx * w * .33, sy * (d / 2 + .009), h * .46), (.055, .018, h * .9), batten, ch=.004, M=M) for sx in (-1, 1) for sy in (-1, 1)]
    for sx in (-1, 1): b.box((sx * (w / 2 + .012), 0, h * .62), (.024, d * .72, .05), batten, ch=.004, M=M); b.tube([M @ V((sx * (w / 2 + .026), y, h * .62 - z)) for y, z in ((-d * .24, 0), (-d * .20, .07), (-d * .08, .115), (d * .08, .115), (d * .20, .07), (d * .24, 0))], .011, 'burlap', 6)
    if stripe: b.box((0, -d / 2 - .002, h * .34), (w * .58, .006, .05), stripe, M=M)
def tin(b, M, mat='olive', band=None, w=.15, d=.30, h=.24):
    """Steel box with a lid and a folding handle."""
    b.box((0, 0, h / 2 - .01), (w, d, h - .02), mat, ch=.010, M=M); b.box((0, 0, h - .006), (w + .012, d + .012, .034), mat, ch=.008, M=M); b.tube([M @ V((0, y, h + z)) for y, z in ((-.07, .008), (-.065, .035), (.065, .035), (.07, .008))], .006, 'steel', 6); b.box((0, -d / 2 - .010, h - .035), (.045, .014, .07), 'steel', ch=.003, M=M)
    if band: b.box((0, 0, h * .42), (w + .004, d + .004, .032), band, M=M)
def lie(x, y, z, rz): return T(x, y, z, rz=rz)
def boxes_uk(name):
    """British: dark green boxes with a yellow stripe, one open, steel tins, a pair of tubes for mortar bombs."""
    s = Set(name); b = MB(); case(b, lie(-.55, 0, 0, 4), .86, .38, .34, 'olive', 'olive', 'ochre'); case(b, lie(-.50, .03, .375, -6), .80, .36, .30, 'olive', 'olive', 'ochre'); case(b, lie(.52, -.04, 0, -9), .78, .38, .30, 'olive', 'olive', open_=True, seed=3)
    for i, (x, y, z, r) in enumerate(((1.22, -.10, 0, 6), (1.41, -.06, 0, 2), (1.60, -.12, 0, -8), (1.33, -.08, .26, 14))): tin(b, lie(x, y, z, r), 'olive', 'ochre' if i % 2 == 0 else None)
    for y, z in ((-.52, .055), (-.65, .055), (-.585, .165)): b.lathe([(0, -.29), (.055, -.29), (.055, -.22), (.05, -.215), (.05, .215), (.055, .22), (.055, .29), (0, .29)], 'olive', 12, M=T(-.35, y, z, ry=90))
    s.put(b, 'k', 'panel', 'wood', [box(-.53, .01, .35, .46, .22, .35), box(.52, .02, .17, .41, .24, .17), box(1.41, -.10, .18, .30, .18, .18), box(-.35, -.58, .11, .29, .12, .11)], hp=70); return s
def boxes_jp(name):
    """Japanese: boxes of plain wood tied with rope, one open, flat tins of the machine guns, a bucket."""
    s = Set(name); b = MB(); case(b, lie(-.50, 0, 0, -3), .82, .40, .30, 'cutwood', 'planks'); case(b, lie(-.46, .02, .335, 7), .76, .36, .26, 'cutwood', 'planks'); case(b, lie(.55, .05, 0, 11), .74, .38, .28, 'cutwood', 'planks', open_=True, seed=8)
    for i, (x, y, z, r) in enumerate(((1.24, -.10, 0, -5), (1.47, -.06, 0, 4), (1.35, -.10, .21, 12))): tin(b, lie(x, y, z, r), 'ochre', None, .20, .34, .19)
    for x, y in ((-.62, -.56), (-.30, -.62)):
        M = T(x, y, 0); b.lathe([(0, .01), (.115, .01), (.145, .27), (.150, .275), (.150, .29), (.138, .29), (.112, .04), (0, .04)], 'planks', 14, M=M); b.tube([M @ V((math.cos(a) * .15, 0, .28 + math.sin(a) * .17)) for a in [math.pi * k / 8 for k in range(9)]], .008, 'burlap', 5)
    s.put(b, 'k', 'panel', 'wood', [box(-.48, .01, .31, .44, .23, .31), box(.55, .10, .16, .41, .26, .16), box(1.36, -.09, .16, .26, .20, .17), box(-.46, -.59, .15, .32, .17, .15)], hp=60); return s
def boxes_de(name):
    """German: grey-green boxes with dark battens, one open, tins with belts, two baskets of steel for shells."""
    s = Set(name); b = MB(); case(b, lie(-.52, 0, 0, 3), .90, .38, .32, 'olive', 'balken'); case(b, lie(-.55, -.02, .355, -5), .84, .36, .28, 'olive', 'balken', 'white'); case(b, lie(.56, .04, 0, -7), .80, .38, .30, 'olive', 'balken', open_=True, seed=5)
    for x, y, z, r in ((1.24, -.12, 0, 5), (1.40, -.10, 0, -3), (1.57, -.14, 0, 9), (1.32, -.10, .22, -10), (1.50, -.12, .22, 4)): tin(b, lie(x, y, z, r), 'greypaint', None, .125, .32, .20)
    for x, y, lean in ((-.72, -.55, 4), (-.40, -.60, -5)):
        M = T(x, y, 0, rx=lean * .4, ry=lean * .5); b.lathe([(0, .015), (.095, .015), (.095, .05), (.082, .06), (.082, .52), (.095, .53), (.095, .57), (.06, .59), (0, .59)], 'olive', 14, M=M); [b.lathe([(.086, z), (.092, z + .008), (.092, z + .024), (.086, z + .032)], 'steel', 14, M=M) for z in (.16, .38)]; b.tube([M @ V((-.05, 0, .585)), M @ V((-.045, 0, .64)), M @ V((.045, 0, .64)), M @ V((.05, 0, .585))], .008, 'burlap', 5)
    s.put(b, 'k', 'panel', 'wood', [box(-.53, -.01, .33, .48, .23, .33), box(.56, .08, .17, .44, .26, .17), box(1.40, -.12, .20, .27, .19, .21), box(-.56, -.57, .29, .28, .13, .29)], hp=70); return s
