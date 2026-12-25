"""Trucks of 1944: the Soviet ZIS-5 with its wooden cab, and a Finnish Sisu. Run: blender -b --factory-startup -P tools/blender/trucks.py -- name [fast]
Origin = centre of the physics body, halfway between the axles; the ground lies at z = -0.95. Forward is +y."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
import tanks; from tanks import *
from tanks import aim, rivet, rivets, bolt, hinge, handle, RX
for k in ('tsu44', 'tsu44_num', 'tfi44'): PAINT[k] = dict(PAINT[k], lz=-.86)
G = -.95; R = .42; AX = 1.90; AZ = G + R; S = 8.0
FY0, FY1, FW, FZ = -.20, -3.26, 1.04, .16   # the bed: front, back, half width, floor
_lamp = lamp
def lamp(b, x, y, z, mat, r=.062): n = len(b.m); _lamp(b, x, y, z, mat, r); w = b.mi('white'); q = b.mi('lens'); b.m[n:] = [q if k == w else k for k in b.m[n:]]
def tyre(b, x, r=R, w=.19):
    h = w / 2; rim = r * .60
    b.lathe([(rim, x - h * .72), (r * .80, x - h * .98), (r * .955, x - h * .90), (r * .985, x - h * .62), (r * .985, x + h * .62), (r * .955, x + h * .90), (r * .80, x + h * .98), (rim, x + h * .72)], 'tyre44', 40, RX)
    n = 26
    for i in range(n):  # chunky blocks across the tread
        a = 2 * math.pi * i / n; o = (i % 2) * .5 * h
        for sx in (-1, 1): c, s_ = math.cos(a), math.sin(a); b.box((x + sx * h * .52, c * r * .992, s_ * r * .992), (h * .66, .030, .055), 'tyre44', (math.degrees(a), 0, sx * 9), ch=.006)
def rim(b, x, m, side, r=R, w=.19, holes=6):
    """Pressed steel disc wheel, dished towards the outside."""
    q = r * .60; h = w / 2; s_ = side; b.lathe([(q + .008, x - h * .74), (q + .012, x - h * .70), (q - .02, x - h * .55), (q - .02, x + h * .55), (q + .012, x + h * .70), (q + .008, x + h * .74)], m, 34, RX)
    b.lathe([(q - .018, x + s_ * .02), (q * .82, x + s_ * .030), (q * .62, x + s_ * .060), (.115, x + s_ * .062), (.085, x + s_ * .058)], m, 34, RX); b.lathe([(q - .018, x + s_ * .012), (q * .82, x + s_ * .022), (q * .62, x + s_ * .052), (.085, x + s_ * .050)], m, 34, RX)
    for i in range(holes): a = 2 * math.pi * (i + .5) / holes; b.lathe([(.030, 0), (1e-5, .001)], 'black', 14, aim((x + s_ * .0375, math.cos(a) * q * .77, math.sin(a) * q * .77), (s_, 0, 0))); b.lathe([(.031, -.004), (.036, -.001), (.036, .002), (.031, .003)], m, 14, aim((x + s_ * .036, math.cos(a) * q * .77, math.sin(a) * q * .77), (s_, 0, 0)))
    b.lathe([(.085, x - s_ * .03), (.085, x + s_ * .075), (.060, x + s_ * .105), (.045, x + s_ * .135), (1e-5, x + s_ * .140)], m, 22, RX); [b.lathe([(.013, 0), (.013, .014), (1e-5, .016)], 'iron', 6, aim((x + s_ * .062, math.cos(a) * .102, math.sin(a) * .102), (s_, 0, 0)), False) for a in np.linspace(0, 6.283, 7)[:-1]]
def wheels(g, m):
    b = MB(); tyre(b, 0); rim(b, 0, m, 1); g.part('wheel', b, (0, 4.5, 0), shift=True)
    b = MB(); [tyre(b, x) for x in (.115, -.115)]; rim(b, .115, m, -1); rim(b, -.115, m, 1); b.lathe([(.085, .05), (.095, .16), (.075, .185), (.05, .19), (1e-5, .195)], m, 20, RX); [b.lathe([(.014, 0), (.014, .02), (1e-5, .022)], 'iron', 6, aim((.075, math.cos(a) * .102, math.sin(a) * .102), (1, 0, 0)), False) for a in np.linspace(0, 6.283, 7)[:-1]]; g.part('dual', b, (0, 5.7, 0), shift=True)
def spring(b, x, y, z, L=1.05, n=6):
    for i in range(n): l = L / 2 * (1 - i * .13); b.loft([[(x + sx * .030, y + q * l, z - i * .013 + (q * l) ** 2 * .26 + dz) for sx, dz in ((-1, 0), (1, 0), (1, .0105), (-1, .0105))] for q in np.linspace(-1, 1, 7)], 'iron', False)
    b.box((x, y, z - .03), (.085, .10, .10), 'iron', ch=.008); [b.tube([(x - .045, y + sy * L / 2, z + (L / 2) ** 2 * .26 + .006), (x + .045, y + sy * L / 2, z + (L / 2) ** 2 * .26 + .006)], .020, 'iron', 8) for sy in (-1, 1)]
def underside(b, m, nose):
    """Frame, axles, springs, engine, shaft and exhaust."""
    for sx in (-1, 1):
        x = sx * .42; b.loft([[(x + dx, y, z) for dx, z in ((-.032, z0), (.032, z0), (.032, -.165), (-.032, -.165))] for y, z0 in ((-3.05, -.245), (-1.2, -.31), (1.2, -.31), (nose, -.26))], m, False); rivets(b, (x + sx * .034, -2.9, -.20), (x + sx * .034, nose - .1, -.20), (sx, 0, 0), .34, .011, m)
        spring(b, sx * .52, AX, -.455); spring(b, sx * .55, -AX, -.415, 1.25, 8); [b.box((sx * .50, y, -.29), (.10, .05, .19), 'iron', ch=.008) for y in (AX - .53, AX + .53, -AX - .63, -AX + .63)]
        b.prism([(0, 0), (.10, .02), (.13, .055), (.10, .09), (0, .07)], .022, 'iron', T(x, nose - .01, -.25), ch=.004)
    for y in (nose - .06, .85, -.35, -1.25, -3.02): b.box((0, y, -.235), (.80, .07, .12), m, ch=.006)
    b.loft([[(x, AX + y, AZ + dz + z) for y, z in ((-.028, -.045), (.028, -.045), (.028, .045), (-.028, .045))] for x, dz in ((-.66, .02), (-.52, -.03), (.52, -.03), (.66, .02))], 'gear44', False); b.tube([(-.52, AX - .16, AZ + .02), (.52, AX - .16, AZ + .02)], .017, 'iron', 8)
    b.lathe([(1e-5, -.80), (.055, -.80), (.055, -.17), (.10, -.13), (.17, -.04), (.17, .04), (.10, .13), (.055, .17), (.055, .80), (1e-5, .80)], 'gear44', 22, T(0, -AX, AZ) @ RX); b.lathe([(.12, 0), (.12, .03), (.09, .06), (1e-5, .07)], 'gear44', 18, aim((0, -AX - .15, AZ), (0, -1, 0))); b.tube([(0, -AX + .16, AZ + .01), (0, .55, -.27)], .036, 'iron', 10); b.box((0, .72, -.24), (.30, .50, .28), 'gear44', ch=.03)
    b.box((0, 1.62, -.13), (.42, .95, .46), 'iron', ch=.03); b.box((0, 1.62, -.40), (.30, .70, .14), 'iron', ch=.05); [b.box((-.24, 1.32 + i * .2, -.02), (.09, .11, .10), 'iron', ch=.015) for i in range(4)]; b.lathe([(.16, -.012), (.17, 0), (.16, .012), (1e-5, .012)], 'iron', 20, aim((0, 2.12, .10), (0, 1, 0)))
    b.tube(curve([(.26, 1.75, .02), (.34, 1.55, -.20), (.34, .9, -.38), (.36, -.4, -.40), (.58, -.95, -.40)], 5), .028, 'iron', 9); b.lathe([(1e-5, 0), (.07, .01), (.075, .03), (.075, .52), (.07, .54), (1e-5, .55)], 'iron', 16, aim((.62, -.55, -.40), (0, -1, 0))); b.tube(curve([(.62, -1.08, -.40), (.66, -1.25, -.40), (.86, -1.30, -.41), (1.02, -1.30, -.42)], 5), .024, 'iron', 9)
def bed(b, m, fi):
    """Wooden bed with a bench along each side."""
    L = FY0 - FY1; mid = (FY0 + FY1) / 2; n = 11
    for k in range(n): w = 2 * FW / n; b.box((-FW + w * (k + .5), mid, FZ - .018), (w - .006, L, .036), 'boards', ch=.003, grain=1)
    for y in (-.32, -1.05, -2.72, -3.18): b.box((0, y, FZ - .076), (2 * FW - .06, .09, .08), m, ch=.006)
    for sx in (-1, 1): b.box((sx * .42, mid, -.11), (.09, L - .1, .11), m, ch=.006)
    H = 3 if not fi else 2; ph = .185
    for sx in (-1, 1):
        for i in range(H): b.box((sx * (FW + .014), mid, FZ + .012 + ph * (i + .5)), (.028, L, ph - .007), m, ch=.004, grain=1)
        ys = np.linspace(FY0 - .16, FY1 + .16, 5)
        for y in ys: b.box((sx * (FW + .034), y, FZ + ph * H / 2 - .02), (.012, .055, ph * H + .10), 'iron', ch=.002); [bolt(b, (sx * (FW + .040), y, FZ + .012 + ph * (i + .5) + q), (sx, 0, 0), .010, 'iron') for i in range(H) for q in (-.045, .045)]; b.tube([(sx * (FW + .036), y - .035, FZ - .035), (sx * (FW + .036), y + .035, FZ - .035)], .014, 'iron', 8)
        if fi:  # high slatted sides
            for i in range(3): b.box((sx * (FW + .008), mid, FZ + ph * 2 + .13 + i * .155), (.022, L - .04, .085), m, ch=.004, grain=1)
            for y in ys: b.box((sx * (FW - .022), y, FZ + .46), (.034, .055, .86), m, ch=.005, grain=2)
        b.box((sx * .84, mid, FZ + .425), (.30, L - .10, .030), 'boards', ch=.004, grain=1); [b.box((sx * .84, y, FZ + .205), (.26, .035, .41), 'boards', ch=.004, grain=2) for y in (FY0 - .22, mid, FY1 + .22)]
        b.box((sx * (FW + .03), FY1 + .035, FZ + .30), (.03, .05, .06), 'iron', ch=.004); b.tube(curve([(sx * (FW + .03), FY1 + .06, FZ + .50), (sx * (FW + .045), FY1 + .02, FZ + .36), (sx * (FW - .02), FY1 - .03, FZ + .34)], 5), .006, 'iron', 6)
    hh = 5 if fi else 4
    for i in range(hh): b.box((0, FY0 + .012, FZ + .012 + ph * (i + .5)), (2 * FW, .028, ph - .007), m, ch=.004, grain=0)
    for x in (-.8, 0, .8): b.box((x, FY0 + .038, FZ + ph * hh / 2 - .02), (.055, .030, ph * hh + .06), m, ch=.004, grain=2)
    for i in range(3 if not fi else 2): b.box((0, FY1 - .014, FZ + .012 + ph * (i + .5)), (2 * FW + .05, .028, ph - .007), m, ch=.004, grain=0)
    for x in (-.75, 0, .75): b.box((x, FY1 - .034, FZ + .24), (.055, .012, .62), 'iron', ch=.002); [bolt(b, (x, FY1 - .040, FZ + .10 + q), (0, -1, 0), .010, 'iron') for q in (0, .09, .19, .28)]; b.tube([(x - .035, FY1 - .036, FZ - .035), (x + .035, FY1 - .036, FZ - .035)], .014, 'iron', 8)
    for sx in (-1, 1): b.box((sx * .74, FY1 + .02, -.28), (.40, .012, .26), 'rubber', (6, 0, 0), ch=.002); b.box((sx * .74, FY1 + .035, -.13), (.42, .03, .04), 'iron'); [b.box((sx * .74 + q, FY1 + .035, -.04), (.03, .012, .20), 'iron') for q in (-.15, .15)]
    lamp(b, -.62, FY1 + .05, -.05, 'iron', .035); b.box((.30, FY1 - .005, -.07), (.34, .008, .12), 'black', ch=.002); b.box((.30, FY1 - .010, -.07), (.31, .004, .09), 'pwhite' if fi else 'pwhite')
    # shovel, axe and a rolled tarpaulin
    b.tube([(-.86, FY0 - .10, FZ + .60), (-.3, FY0 - .105, FZ + .606), (.3, FY0 - .10, FZ + .60), (.86, FY0 - .10, FZ + .60)], [.070, .078, .076, .068], 'canvas', 16); [b.lathe([(.080, -.013), (.085, -.012), (.085, .012), (.080, .013)], 'leather', 16, T(x, FY0 - .10, FZ + .60) @ RX) for x in (-.5, .5)]
def sill(b, m): # running boards
    for sx in (-1, 1): b.box((sx * .80, .52, -.42), (.36, 1.02, .022), m, ch=.004); [b.box((sx * .80, .12 + i * .11, -.406), (.30, .035, .008), m, ch=.002) for i in range(8)]; [b.loft([[(sx * x, y + dy, z) for dy, z in ((-.018, z0), (.018, z0), (.018, z1), (-.018, z1))][::sx] for x, z0, z1 in ((.44, -.36, -.28), (.62, -.47, -.432), (.95, -.455, -.432))], 'iron', False) for y in (.16, .88)]
def seats(b, m):
    b.box((0, .20, .02), (1.44, .52, .26), 'boards', ch=.01); b.loft([[(x * .70, y, z) for x, y, z in ((-1, -.05, .14), (1, -.05, .14), (1, .46, .16), (-1, .46, .16))], [(x * .71, y, z) for x, y, z in ((-1, -.06, .20), (1, -.06, .20), (1, .48, .23), (-1, .48, .23))], [(x * .69, y, z) for x, y, z in ((-1, -.03, .245), (1, -.03, .245), (1, .45, .27), (-1, .45, .27))]], 'leather', True)
    b.loft([[(x * .70, y, z) for x, y, z in ((-1, -.06, .25), (1, -.06, .25), (1, .03, .25), (-1, .03, .25))], [(x * .71, y, z) for x, y, z in ((-1, -.09, .48), (1, -.09, .48), (1, .02, .48), (-1, .02, .48))], [(x * .69, y, z) for x, y, z in ((-1, -.09, .70), (1, -.09, .70), (1, -.03, .70), (-1, -.03, .70))]], 'leather', True)
    # board with dials, levers, pedals
    b.box((0, .885, .47), (1.46, .05, .17), m, ch=.012); [b.lathe([(.045, 0), (.045, .008), (.036, .010), (1e-5, .009)], 'black' if i else 'iron', 18, aim((-.30 + i * .11, .858, .475), (0, -1, 0))) for i in range(3)]; [b.lathe([(.034, .0101), (1e-5, .0102)], 'white', 14, aim((-.30 + i * .11, .858, .475), (0, -1, 0))) for i in (0, 2)]
    b.tube(curve([(-.02, .66, -.12), (-.02, .60, .14), (-.03, .52, .33)], 5), .010, 'iron', 8); b.sphere((-.03, .515, .345), .024, 'bakelite', 12, 8); b.tube([(.10, .60, -.12), (.10, .50, .22)], .011, 'iron', 8); [b.box((x, .84, -.03), (.055, .012, .075), 'iron', (-35, 0, 0), ch=.003) for x in (-.52, -.39, -.25)]; b.tube([(-.36, .98, -.02), (-.36, .60, .44)], .020, 'iron', 10)
def steer(g):
    b = MB(); M = T(-.36, .585, .455) @ Matrix.Rotation(rad(48), 4, 'X'); n = 32; b.tube([(math.cos(a) * .205, math.sin(a) * .205, 0) for a in np.linspace(0, 6.2832, n + 1)], .0135, 'bakelite', 8, caps=False, M=M); [b.box((math.cos(a) * .10, math.sin(a) * .10, -.008), (.20, .020, .007), 'iron', (0, 0, math.degrees(a)), M=M) for a in (.0, 2.094, 4.189)]; b.lathe([(.036, -.03), (.036, .002), (.022, .012), (1e-5, .014)], 'bakelite', 16, M); g.part('steer', b, (-.36, .585, .455))
def sect_hood(w, z0, z1, r, k=5):
    """Cross-section of a bonnet: straight sides, rounded shoulders, slightly arched on top. Going round from the lower left."""
    a = [(-w, z0), (-w, z1 - r)] + [(-w + r - math.cos(t) * r, z1 - r + math.sin(t) * r) for t in np.linspace(.3, math.pi / 2, k)]; p = a + [(-w * .4, z1 + .012), (0, z1 + .018)]; return p + [(-x, z) for x, z in p[-2::-1]]
def cab_shell(b, m, W, planks, roof, fi):
    """Walls with open side windows, a back window and a split windscreen. W = half width, inner floor at -.12."""
    y0, y1 = -.12, .94; b.box((0, .42, -.135), (2 * W, 1.10, .03), 'boards', ch=.003, grain=1)
    for sx in (-1, 1):
        x = sx * (W - .018)
        if planks: n = 9; w = (y1 - y0) / n; [b.box((x, y0 + w * (i + .5), .19), (.034, w - .004, .66), m, ch=.006, grain=2) for i in range(n)]
        else: b.box((x, (y0 + y1) / 2, .19), (.034, y1 - y0, .66), m, ch=.010)
        b.box((sx * (W + .002), .46, .515), (.045, .98, .035), m, ch=.008); b.box((x, .905, .87), (.050, .07, .70), m, ch=.008); b.box((x, .00, .87), (.036, .25, .70), m, ch=.008); b.box((x, .42, 1.195), (.05, 1.05, .055), m, ch=.008)
        for y in (.845, .155): b.box((x, y, .85), (.030, .035, .64), m, ch=.004)  # door window frame
        for y in (.878, .138): b.box((sx * (W + .0005), y, .36), (.003, .006, 1.0), 'black')  # gap round the door
        b.box((sx * (W + .0005), .508, -.125), (.003, .74, .006), 'black'); [hinge(b, (sx * (W + .010), .895 if fi else .12, z), (0, 0, 1), m, .09, .012) for z in (-.02, .40)]; handle(b, (sx * (W + .004), .25 if fi else .78, .43), (0, 1, 0), (sx, 0, 0), 'steel', .11, .035, .007)
        b.tube([(sx * (W + .02), .93, .62), (sx * (W + .16), .99, .70)], .007, 'iron', 7); b.box((sx * (W + .17), .985, .72), (.10, .012, .15), 'iron', ch=.004); b.box((sx * (W + .17), .977, .72), (.085, .004, .13), 'steel')
    b.box((0, y0 - .016, .19), (2 * W, .032, .66), m, ch=.008); [b.box((sx * (W - .27), y0 - .016, .86), (.54, .032, .70), m, ch=.008) for sx in (-1, 1)]; b.box((0, y0 - .016, 1.12), (2 * W - 1.06, .032, .18), m, ch=.004); b.box((0, y0 - .016, .60), (2 * W - 1.06, .032, .17), m, ch=.004)
    if planks: [b.box((-W + (i + .5) * 2 * W / 14, y0 - .038, .19), (2 * W / 14 - .004, .012, .66), m, ch=.004, grain=2) for i in range(14)]
    b.box((0, .955, .19), (2 * W - .03, .03, .66), m, ch=.004); b.box((0, .955, .545), (2 * W, .055, .06), m, ch=.010); b.box((0, .945, 1.195), (2 * W, .055, .06), m, ch=.010); b.box((0, .955, .86), (.035, .035, .62), m, ch=.005); [b.box((sx * .20, .985, .62), (.30, .008, .010), 'iron', (0, sx * -38, 0)) for sx in (-1, 1)]
    # roof
    P = lambda k, dz: [(-W - .03, 1.215 + dz), (-W - .015, 1.25 + dz), (-W * .8, 1.215 + .035 + roof * .55 * k + dz), (-W * .4, 1.25 + roof * .92 * k + dz), (0, 1.25 + roof * k + dz)]
    def ring(y, k, dz, sh=1.0): p = P(k, dz); p = p + [(-x, z) for x, z in p[-2::-1]]; return [(x * sh, y, z) for x, z in p] + [(x * sh * .985, y, min(z - .02, 1.225 + dz * .3)) for x, z in p[::-1]]
    b.loft([ring(-.19, .55, -.03, .97), ring(-.165, .85, -.008), ring(-.05, 1, 0), ring(.80, 1, 0), ring(1.00, .85, -.012), ring(1.07 if fi else 1.05, .5, -.035, .98)], m, True)
def panes(g, b=None):
    b = MB(); [b.box((sx * .38, .955, .87), (.70, .005, .60), 'glass') for sx in (-1, 1)]; b.box((0, -.136, .86), (.52, .005, .36), 'glass'); g.glass(b)
def zis():
    m = 'tsu44'; g = Gun('zis5', 2048, S); b = MB(); underside(b, m, 2.42); bed(b, m, 0); sill(b, m); seats(b, m); cab_shell(b, m, .80, True, .05, 0)
    # bonnet, cowl and radiator
    b.loft([[(x, y, z) for x, z in sect_hood(w, z0, z1, .09)] for y, w, z0, z1 in ((2.20, .335, .00, .60), (1.62, .39, .00, .64), (1.12, .455, .00, .665))], m, True); b.loft([[(x, y, z) for x, z in sect_hood(w, z0, z1, r)] for y, w, z0, z1, r in ((1.125, .47, -.12, .675, .09), (1.06, .52, -.12, .67, .09), (.965, .79, -.12, .56, .07))], m, True)
    b.tube([(0, 1.12, .690), (0, 2.20, .626)], .008, m, 7)
    for sx in (-1, 1):
        for i in range(11): y = 1.24 + i * .075; w = .455 - (y - 1.12) * .113; b.box((sx * (w + .003), y, .30), (.014, .045, .30), m, (0, 0, sx * 24), ch=.003)
        [b.box((sx * (.45 - (y - 1.12) * .11), y, .015), (.02, .05, .05), 'steel', ch=.004) for y in (1.30, 2.02)]; b.box((sx * .415, 1.66, .53), (.10, .010, .010), 'black')
    rk = lambda q: [(-.36 - q, -.20), (-.36 - q, .50 + q), (-.30 - q * .6, .585 + q), (-.12, .625 + q), (.12, .625 + q), (.30 + q * .6, .585 + q), (.36 + q, .50 + q), (.36 + q, -.20)]
    b.loft([[(x, y, z) for x, z in rk(q)] for y, q in ((2.19, 0), (2.20, .012), (2.31, .012), (2.325, -.004))], m, False); b.loft([[(x * .86, y, -.13 + (z + .20) * .86) for x, z in rk(0)] for y in (2.322, 2.328)], 'black', False); [b.box((x, 2.334, .19), (.007, .012, .62 - abs(x) * .22), 'iron') for x in np.linspace(-.285, .285, 25)]; [b.box((0, 2.336, z), (.60, .008, .010), 'iron') for z in (.02, .22, .42)]; b.lathe([(.040, 0), (.040, .025), (.028, .040), (1e-5, .044)], 'steel', 16, T(0, 2.25, .635))
    b.tube([(0, 2.30, -.21), (0, 2.52, -.21)], .014, 'iron', 8); b.tube([(0, 2.52, -.21), (0, 2.52, -.33), (0, 2.62, -.33)], .012, 'iron', 8)
    # flat, bent wings of the war years
    pr = [(2.66, -.30), (2.54, .00), (2.30, .09), (1.46, .09), (1.18, -.03), (1.04, -.41), (.98, -.418)]; t = .010; dn = [(y - (.010 if i < 2 else -.010 if i > 3 else 0), z - (t if 1 < i < 5 else .004)) for i, (y, z) in enumerate(pr)]
    for sx in (-1, 1):
        b.prism(pr + dn[::-1], .50, m, T(sx * .765, 0, 0)); b.box((sx * 1.012, 1.88, .078), (.006, .86, .030), m); b.box((sx * .515, 1.90, .02), (.010, .90, .14), m); b.tube([(sx * .45, 2.05, -.20), (sx * .80, 2.05, .07)], .014, 'iron', 8); [rivet(b, (sx * .56, y, .092), (0, 0, 1), .008, m) for y in np.linspace(1.55, 2.25, 6)]
    b.tube([(-.62, 2.36, .06), (-.62, 2.36, .20)], .014, 'iron', 8); lamp(b, -.62, 2.40, .29, m, .105); b.tube([(-.45, 2.36, .10), (.45, 2.36, .10)], .013, 'iron', 8)
    # toolbox, fuel can, bucket under the tail
    b.box((-.80, -.72, -.22), (.38, .70, .28), m, ch=.012); [hinge(b, (-.995, y, -.09), (0, 1, 0), 'iron', .07, .008) for y in (-.92, -.52)]; b.box((-.995, -.72, -.17), (.014, .05, .06), 'steel', ch=.003); b.lathe([(.10, 0), (.135, .24), (.138, .245), (.13, .24), (.095, .01), (1e-5, .008)], 'steel', 18, T(.62, FY1 + .16, -.62)); b.tube(curve([(.49, FY1 + .16, -.38), (.62, FY1 + .16, -.24), (.75, FY1 + .16, -.38)], 5), .005, 'iron', 6); b.tube([(.62, FY1 + .16, .06), (.62, FY1 + .16, -.235), (.62, FY1 + .185, -.25)], .008, 'iron', 6)
    b.box((.88, -.66, -.21), (.17, .36, .44), m, ch=.02); b.box((.88, -.66, .025), (.03, .22, .025), m); b.box((.88, -.66, -.21), (.19, .04, .46), 'leather', ch=.004)
    g.part('body', b); steer(g); wheels(g, 'gear44'); panes(g); marks(g); g.finish(tp=0)
def wing(b, m, path, x0, x1, crown=.10):
    """Pressed wing: sheet metal along a curved path, rolled down at the outer edge."""
    P = [V((0, y, z)) for y, z in curve([(0, y, z) for y, z in path], 4) for y, z in [(y, z)]] if False else [V(p) for p in curve([(0, y, z) for y, z in path], 4)]; rings = []; s_ = 1 if x1 > 0 else -1
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n = V((0, -d.z, d.y)) if d.y < 0 else V((0, -d.z, d.y)); n = -n if n.z < 0 or (abs(n.z) < .2 and n.y < 0 and i < len(P) / 2) else n; W = abs(x1 - x0); top = [(0, 0), (.45, .006), (.72, -.008), (.90, -.045), (.985, -.10), (1.0, -crown - .04)]; up = [p + n * h + V((x0 + s_ * u * W, 0, 0)) for u, h in top]; lo = [p + n * (h - .010) + V((x0 + s_ * min(u, .985) * W, 0, 0)) for u, h in top]; rings.append([q[:] for q in up + lo[::-1]])
    b.loft(rings if s_ > 0 else [r[::-1] for r in rings], m, True)
def sisu():
    m = 'tfi44'; g = Gun('sisu', 2048, S); b = MB(); underside(b, m, 2.42); bed(b, m, 1); sill(b, m); seats(b, m); cab_shell(b, m, .80, False, .085, 1)
    H = lambda y, w, z0, z1, r, k=1.0: [(x * k, y, z) for x, z in sect_hood(w, z0, z1, r, 7)]
    b.loft([H(2.30, .30, -.02, .56, .20), H(2.18, .345, -.04, .625, .20), H(1.70, .40, -.04, .67, .20), H(1.12, .50, -.04, .69, .19)], m, True); b.loft([H(1.125, .515, -.12, .70, .19), H(1.05, .58, -.12, .69, .17), H(.965, .79, -.12, .57, .10)], m, True); b.tube([(0, 1.12, .712), (0, 1.70, .692), (0, 2.18, .646), (0, 2.31, .57)], .010, 'steel', 8)
    # pointed grille with level bars
    nz = lambda z: 2.34 + .10 * (1 - max(0, (z - .05) / .5) ** 2 * .55); b.loft([[(-.29, 2.30, z), (0, nz(z) - .012, z), (.29, 2.30, z), (0, 2.27, z)] for z in (-.18, .10, .35, .50, .54)], 'black', False)
    for z in np.arange(-.17, .52, .043): w = .30 if z < .30 else .30 - (z - .30) * .35; [b.tube([(sx * w, 2.305, z), (sx * w * .5, (2.305 + nz(z)) / 2 + .012, z), (0, nz(z), z)], .0085, m, 7) for sx in (-1, 1)]
    b.tube(curve([(-.31, 2.305, -.20), (-.312, 2.305, .10), (-.300, 2.305, .34), (-.235, 2.318, .49), (0, 2.372, .565), (.235, 2.318, .49), (.300, 2.305, .34), (.312, 2.305, .10), (.31, 2.305, -.20)], 5), .024, m, 9); b.loft([[(-.31, y, -.20), (-.315, y, .28), (-.24, y, .47), (-.10, y + e, .545), (0, y + e * 1.5, .555), (.10, y + e, .545), (.24, y, .47), (.315, y, .28), (.31, y, -.20)] for y, e in ((2.24, 0), (2.30, .02))], m, True)
    b.tube([(0, nz(-.19), -.19), (0, nz(.1), .10), (0, nz(.35), .35), (0, nz(.55) - .01, .55)], .014, m, 9); b.loft([[(sx * .335, y, z) for sx, y in ((-1, 2.22), (-1, 2.32), (1, 2.32), (1, 2.22))] for z in (-.24, -.18)], m, False)
    for sx in (-1, 1):
        for i in range(5): b.box((sx * (.455 - i * .0), 1.62, .16 + i * .062), (.020, .62, .034), m, (0, sx * 28, sx * 6.2), ch=.004)
        wing(b, m, [(2.60, -.34), (2.56, -.10), (2.36, .075), (1.92, .125), (1.50, .06), (1.24, -.14), (1.08, -.36), (.98, -.415)], sx * .44, sx * 1.04, .06); b.box((sx * .46, 1.90, .02), (.012, .95, .20), m, ch=.002)
        lamp(b, sx * .60, 2.40, .22, m, .115); b.lathe([(1e-5, -.20), (.04, -.17), (.075, -.10), (.09, -.02)], m, 18, T(sx * .60, 2.40, .22), True, 'Y'); b.box((sx * .60, 2.33, .10), (.05, .09, .10), m, ch=.010)
        b.tube([(sx * .805, .94, .47), (sx * .806, -.12, .47)], .009, m, 7)
    b.loft([[(x, 2.62 - abs(x) ** 2 * .10 + y, z) for y, z in ((0, -.36), (.018, -.345), (.018, -.235), (0, -.22), (-.012, -.235), (-.012, -.345))] for x in np.linspace(-1.02, 1.02, 11)], m, True); [b.box((sx * .42, 2.52, -.28), (.06, .20, .05), 'iron', ch=.006) for sx in (-1, 1)]; b.box((0, 2.645, -.29), (.36, .008, .10), 'pwhite', ch=.002)
    # fuel tank with straps on the left, box on the right
    b.lathe([(1e-5, 0), (.15, .004), (.165, .02), (.165, .70), (.15, .716), (1e-5, .72)], m, 24, aim((-.80, -.42, -.22), (0, -1, 0))); [b.lathe([(.167, 0), (.172, .002), (.172, .034), (.167, .036)], 'iron', 24, aim((-.80, y, -.22), (0, -1, 0))) for y in (-.56, -.92)]; b.lathe([(.035, 0), (.035, .03), (1e-5, .034)], 'steel', 14, T(-.86, -.50, -.065)); b.box((.82, -.74, -.21), (.34, .66, .26), m, ch=.012); b.box((.995, -.74, -.14), (.012, .05, .06), 'steel', ch=.003)
    g.part('body', b); steer(g); wheels(g, 'gear44'); panes(g); marks(g); g.finish(tp=0)
def marks(g):
    g.mark('exhaust', (1.04, -1.30, -.42)); g.mark('engine', (0, 1.65, .60)); g.views = [((4.9, 6.0, 1.9), (0, .0, .0), 48, (1500, 900)), ((-5.2, -4.6, 2.9), (0, -.3, .1), 50, (1500, 900)), ((-3.4, 3.2, 1.3), (-.3, 1.0, .25), 48, (1300, 800))]
if __name__ == '__main__': {'zis5': zis, 'sisu': sisu}[sys.argv[sys.argv.index('--') + 1]]()
