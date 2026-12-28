"""Lorries of the desert war: a snub-nosed Canadian 3-tonner of the British army and a German 3-ton lorry with a round bonnet. Run: blender -b --factory-startup -P tools/blender/trucks42.py -- name [fast]
Same frame, axles and seats as in trucks.py: origin halfway between the axles, the ground at z = -0.95, forward is +y."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
import trucks; from trucks import *
import tanks42; from tanks42 import coat, STONE, GELB, SAND, jerry, flimsy, lie, boxy, face, rr, ccw, shell
from tanks44 import closed, ringz
PAINT.update({'cmp': coat((.43, .325, .175), ((.082, .086, .046),), lz=-.86), 'blitz': coat((.235, .160, .080), lz=-.86), 'gear44': dict(PAINT['gear_uk'], low=.55), 'tyre44': dict(PAINT['tyre42']), 'boards': dict(PAINT['boards'], c=(.30, .235, .150), d=(.17, .125, .075)), 'canvas': dict(PAINT['canvas42']), 'cover': dict(k='cloth', c=(.36, .285, .165), r=.95, s=170, w=.15)})
def hoops(b, m, h=1.18, covered=.0):
    """Bare iron hoops over the bed; the cover is rolled up behind the cab."""
    for y in np.linspace(FY0 - .10, FY1 + .10, 5): b.tube(curve([(-FW + .02, y, FZ + .30), (-FW + .02, y, FZ + h - .16), (-FW + .20, y, FZ + h), (0, y, FZ + h + .07), (FW - .20, y, FZ + h), (FW - .02, y, FZ + h - .16), (FW - .02, y, FZ + .30)], 4), .016, m, 7)
    for x, z in ((-FW + .12, FZ + h - .05), (0, FZ + h + .075), (FW - .12, FZ + h - .05)): b.tube([(x, FY0 - .10, z), (x, FY1 + .10, z)], .011, m, 6)
    P = [(-FW + .05, FZ + h - .10), (-FW + .22, FZ + h + .03), (0, FZ + h + .11), (FW - .22, FZ + h + .03), (FW - .05, FZ + h - .10)]; b.tube(curve([(x, FY0 - .16, z) for x, z in P], 5), [.095 + .012 * math.sin(i * 1.9) for i in range(21)], 'cover', 12)
    for i in (2, 6, 10, 14, 18): p = curve([(x, FY0 - .16, z) for x, z in P], 5)[i]; b.lathe([(.108, -.012), (.114, -.010), (.114, .010), (.108, .012)], 'leather', 14, T(*p) @ RX)
def cab(b, m, W, front, rounded, roof='cover', fi=0):
    """Low doors, posts, split windscreen, a soft or hard roof."""
    y0, y1 = -.12, .94; b.box((0, .42, -.135), (2 * W, 1.10, .03), 'boards', ch=.003, grain=1)
    for sx in (-1, 1):
        x = sx * (W - .018); b.box((x, (y0 + y1) / 2, .19), (.034, y1 - y0, .66), m, ch=.012); b.box((sx * (W + .002), .46, .515), (.045, .98, .035), m, ch=.010); b.box((x, .905, .87), (.050, .065, .70), m, ch=.010); b.box((x, .00, .87), (.036, .22 if rounded else .06, .70), m, ch=.010); b.box((x, .42, 1.195), (.05, 1.05, .055), m, ch=.010)
        for y in (.878, .138): b.box((sx * (W + .0005), y, .19), (.003, .006, .66), 'black')
        b.box((sx * (W + .0005), .508, -.125), (.003, .74, .006), 'black'); [hinge(b, (sx * (W + .010), .895, z), (0, 0, 1), m, .09, .012) for z in (-.02, .40)]; handle(b, (sx * (W + .004), .25, .43), (0, 1, 0), (sx, 0, 0), 'steel', .11, .035, .007); b.box((sx * (W + .006), .50, .16), (.010, .52, .32), m, ch=.004)
        b.tube([(sx * (W + .02), .93, .62), (sx * (W + .16), .99, .70)], .007, 'iron', 7); b.box((sx * (W + .17), .985, .72), (.10, .012, .15), 'iron', ch=.004); b.box((sx * (W + .17), .977, .72), (.085, .004, .13), 'steel')
    b.box((0, y0 - .016, .19), (2 * W, .032, .66), m, ch=.010); [b.box((sx * (W - .27), y0 - .016, .86), (.54, .032, .70), m if rounded else 'cover', ch=.008) for sx in (-1, 1)]; b.box((0, y0 - .016, 1.12), (2 * W - 1.06, .032, .18), m if rounded else 'cover', ch=.004); b.box((0, y0 - .016, .60), (2 * W - 1.06, .032, .17), m if rounded else 'cover', ch=.004)
    b.box((0, .955, .19), (2 * W - .03, .03, .66), m, ch=.004); b.box((0, .955, .545), (2 * W, .055, .06), m, ch=.010); b.box((0, .945, 1.195), (2 * W, .055, .06), m, ch=.010); b.box((0, .955, .86), (.035, .035, .62), m, ch=.005); [b.box((sx * .20, .985, .62), (.30, .008, .010), 'iron', (0, sx * -38, 0)) for sx in (-1, 1)]
    k_ = .10 if rounded else .05
    def ring(y, k, dz, sh=1.0): p = [(-W - .025, 1.205 + dz), (-W - .012, 1.25 + dz), (-W * .85, 1.25 + k_ * .62 * k + dz), (-W * .4, 1.25 + k_ * .95 * k + dz), (0, 1.25 + k_ * k + dz)]; p = p + [(-x, z) for x, z in p[-2::-1]]; return [(x * sh, y, z) for x, z in p] + [(x * sh * .985, y, min(z - .02, 1.225 + dz * .3)) for x, z in p[::-1]]
    b.loft([ring(-.19, .55, -.03, .97), ring(-.165, .85, -.008), ring(-.05, 1, 0), ring(.38, .84 if not rounded else 1, 0), ring(.80, 1, 0), ring(1.00, .85, -.012), ring(1.05, .5, -.035, .98)], m if rounded else 'cover', True)
def cmp():
    m = 'cmp'; g = Gun('cmp', 1536, S); b = MB(); underside(b, m, 2.30); bed(b, m, 0); hoops(b, 'iron'); sill(b, m); seats(b, m); cab(b, m, .82, 0, False)
    # blunt nose: bonnet that widens to the cab, wide flat face with two lamps behind a guard, slatted grille
    O = lambda w, z0, z1, r: [(x, z) for x, z in sect_hood(w, z0, z1, r, 5)]
    b.loft([[(x, y, z) for x, z in O(w, z0, z1, r)] for y, w, z0, z1, r in ((2.24, .50, -.06, .60, .07), (2.10, .52, -.06, .635, .08), (1.40, .56, -.06, .675, .09), (1.05, .62, -.12, .70, .09), (.965, .80, -.12, .57, .08))], m, True)
    b.loft([[(sx * w, y, z) for sx, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))] for y, w, z0, z1 in ((2.20, .66, -.20, .50), (2.27, .66, -.20, .50), (2.285, .645, -.185, .485))], m, False); b.loft([[(x, y, z) for x, z in ((-.40, -.14), (.40, -.14), (.40, .40), (.30, .46), (-.30, .46), (-.40, .40))] for y in (2.282, 2.292)], 'black', False)
    [b.box((0, 2.300, z), (.79 - max(0, z - .38) * 1.6, .010, .014), m, (25, 0, 0)) for z in np.arange(-.12, .45, .040)]; [b.box((x, 2.306, .15), (.014, .012, .60), m) for x in (-.27, 0, .27)]
    for sx in (-1, 1): b.lathe([(.105, -.02), (.108, .012), (.095, .022), (.090, .010)], m, 24, T(sx * .53, 2.285, .20), True, 'Y'); b.lathe([(.092, .008), (.05, .022), (1e-5, .026)], 'lens', 20, T(sx * .53, 2.285, .20), True, 'Y'); [b.tube([(sx * .53 + q, 2.30, .06), (sx * .53 + q, 2.34, .10), (sx * .53 + q, 2.34, .30), (sx * .53 + q, 2.30, .34)], .006, 'iron', 6) for q in (-.05, .05)]
    for sx in (-1, 1):  # flat mudguards with a sharp fold, tool boxes below
        pr = [(2.50, -.22), (2.44, .02), (2.30, .12), (1.44, .12), (1.20, .00), (1.05, -.40), (.98, -.418)]; t = .010; dn = [(y - (.010 if i < 2 else -.010 if i > 3 else 0), z - (t if 1 < i < 5 else .004)) for i, (y, z) in enumerate(pr)]; b.prism(pr + dn[::-1], .50, m, T(sx * .79, 0, 0)); b.box((sx * 1.036, 1.87, .102), (.008, .90, .040), m); b.box((sx * .545, 1.86, .03), (.012, .92, .18), m); [rivet(b, (sx * .60, y, .122), (0, 0, 1), .009, m) for y in np.linspace(1.50, 2.25, 6)]
        [louvres(b, sx * .57 - .001, sx * .57 + .001, 1.2, 1.3, .3, 1, m) for _ in ()]; [b.box((sx * .555, 1.30 + i * .085, .36), (.018, .05, .24), m, (0, 0, sx * 22), ch=.003) for i in range(9)]; b.box((sx * .60, 1.80, .53), (.10, .012, .012), 'black')
    b.loft([[(x, 2.46 + y, z) for y, z in ((0, -.42), (.03, -.41), (.03, -.29), (0, -.28))] for x in (-.98, .98)], m, False); [b.box((sx * .42, 2.38, -.33), (.07, .18, .06), 'iron', ch=.006) for sx in (-1, 1)]; [b.prism([(0, -.05), (.08, -.04), (.11, 0), (.08, .04), (0, .05)], .03, 'iron', T(sx * .42, 2.49, -.35), ch=.004) for sx in (-1, 1)]
    b.box((.62, 2.496, -.35), (.20, .006, .11), 'pred'); b.box((.62, 2.499, -.35), (.05, .006, .11), 'pwhite')  # red and white mark of the army
    boxy(b, (-.80, -.72, -.22), (.38, .72, .28), m); [flimsy(b, T(.66 + .26 * (i % 2), -.52 - .26 * (i // 2), -.38), 'can_uk') for i in range(4)]; b.box((.79, -.65, -.392), (.54, .56, .018), 'boards'); b.lathe([(1e-5, 0), (.15, .004), (.165, .02), (.165, .60), (.15, .616), (1e-5, .62)], m, 24, aim((-.62, 2.02 - 3.3, -.28), (0, -1, 0))) if 0 else None
    # sand boards on the side, water bag
    [b.box((-1.10, -1.75, .30 + dz), (.022, 1.70, .20), 'iron', (0, 0, 0), ch=.004) for dz in (0,)]; [b.box((-1.114, -2.45 + i * .14, .30), (.004, .06, .10), 'black') for i in range(11)]; b.loft([[(1.075 + d, -.62 + y * k, .50 + z * k) for y, z in rr(.16, .20, -.16, .06, 4)] for d, k in ((0, .8), (.03, 1), (.07, 1), (.095, .8))], 'cover', True); b.tube([(1.10, -.70, .68), (1.09, -.62, .76), (1.10, -.54, .68)], .007, 'leather', 6)
    g.part('body', b); steer(g); wheels(g, 'gear44'); panes(g); marks(g); g.finish(tp=0)
def blitz():
    PAINT['gear44'] = dict(PAINT['gear_de'], low=.55); m = 'blitz'; g = Gun('blitz', 1536, S); b = MB(); underside(b, m, 2.42); bed(b, m, 0); hoops(b, 'iron'); sill(b, m); seats(b, m); cab(b, m, .80, 0, True)
    H = lambda y, w, z0, z1, r, k=1.0: [(x * k, y, z) for x, z in sect_hood(w, z0, z1, r, 7)]
    b.loft([H(2.34, .27, -.10, .50, .16), H(2.27, .33, -.10, .59, .19), H(2.10, .36, -.08, .635, .20), H(1.62, .42, -.04, .675, .20), H(1.12, .50, -.04, .695, .19)], m, True); b.loft([H(1.125, .515, -.12, .705, .19), H(1.05, .58, -.12, .695, .17), H(.965, .79, -.12, .57, .10)], m, True); b.tube([(0, 1.12, .717), (0, 1.62, .698), (0, 2.10, .657), (0, 2.27, .612)], .011, m, 8)
    b.loft([[(x * k, y, .16 + z * k) for x, z in ccw([(-.215, -.24), (.215, -.24), (.235, .02), (.215, .22), (.12, .31), (-.12, .31), (-.215, .22), (-.235, .02)])] for y, k in ((2.33, 1.0), (2.352, 1.0))], 'black', False); [b.box((0, 2.362, z), (.44 - max(0, z - .34) * 1.5, .012, .012), m, (20, 0, 0)) for z in np.arange(-.06, .46, .035)]; b.box((0, 2.368, .19), (.030, .014, .56), m, ch=.004); b.tube(curve([(-.225, 2.35, -.10), (-.245, 2.35, .18), (-.225, 2.35, .38), (-.12, 2.35, .48), (0, 2.35, .495), (.12, 2.35, .48), (.225, 2.35, .38), (.245, 2.35, .18), (.225, 2.35, -.10)], 4), .016, m, 8)
    for sx in (-1, 1):
        for i in range(4): b.box((sx * (.425 + .02 * (i % 1)), 1.60, .16 + i * .075), (.022, .66, .036), m, (0, sx * 28, sx * 6.2), ch=.004)
        wing(b, m, [(2.64, -.34), (2.60, -.10), (2.40, .085), (1.94, .140), (1.50, .07), (1.24, -.14), (1.08, -.36), (.98, -.415)], sx * .44, sx * 1.05, .06); b.box((sx * .46, 1.90, .02), (.012, .95, .20), m, ch=.002)
        lamp(b, sx * .60, 2.42, .24, m, .105); b.lathe([(1e-5, -.20), (.04, -.17), (.075, -.10), (.085, -.02)], m, 18, T(sx * .60, 2.42, .24), True, 'Y'); b.box((sx * .60, 2.35, .12), (.05, .09, .10), m, ch=.010); b.tube([(sx * .98, 2.50, .06), (sx * .99, 2.50, .46)], .007, 'iron', 6); b.sphere((sx * .99, 2.50, .475), .020, 'pwhite', 10, 6)
    b.loft([[(x, 2.62 - abs(x) ** 2 * .06 + y, z) for y, z in ((0, -.36), (.018, -.345), (.018, -.235), (0, -.22), (-.012, -.235), (-.012, -.345))] for x in np.linspace(-1.02, 1.02, 9)], m, True); [b.box((sx * .42, 2.52, -.28), (.06, .20, .05), 'iron', ch=.006) for sx in (-1, 1)]
    b.lathe([(1e-5, 0), (.15, .004), (.165, .02), (.165, .70), (.15, .716), (1e-5, .72)], m, 24, aim((-.80, -.42, -.22), (0, -1, 0))); [b.lathe([(.167, 0), (.172, .002), (.172, .034), (.167, .036)], 'iron', 24, aim((-.80, y, -.22), (0, -1, 0))) for y in (-.56, -.92)]; b.box((.80, -.70, -.392), (.40, .72, .018), 'boards'); [jerry(b, T(.80, -.42 - i * .19, -.382, 0, 0, 90), 'can_de') for i in range(4)]
    for sx in (-1, 1): b.box((sx * (.80 + .012), .50, .17), (.004, .005, .005), m)
    shovel(b, 0, 0, 0) if 0 else None; b.lathe([(.055, 0), (.10, .02), (.20, .03), (.30, .02), (.40, .02), (.42, .06), (.42, .14), (.40, .19), (.26, .19), (.24, .15), (.12, .13), (1e-5, .13)], 'tyre44', 34, T(0, FY0 + .055, FZ + .72) @ Matrix.Rotation(rad(-90), 4, 'X')) if 0 else None
    g.part('body', b); steer(g); wheels(g, 'gear44'); panes(g); marks(g); g.finish(tp=0)
if __name__ == '__main__': {'cmp': cmp, 'blitz': blitz}[sys.argv[sys.argv.index('--') + 1]]()
