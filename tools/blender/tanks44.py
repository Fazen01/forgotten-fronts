"""Tanks of 1944: T-34-85 and the Finnish Sturmi (StuG III G). Run: blender -b --factory-startup -P tools/blender/tanks44.py -- name [fast]
Origin = centre of the physics body. Forward is +y. h = height above the ground, L(h) = that height as z."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from tanks import *
import gunkit
S = 9.0; RL = RX.inverted(); sideM = lambda sx: RX if sx > 0 else RL
def ringz(pts, z): return [(x, y, z) for x, y in pts]
def closed(pts, n=5):
    """Smooth closed curve through points."""
    k = len(pts); out = []
    for i in range(k):
        a, b, c, d = (V((*pts[(i + j) % k], 0)) for j in (-1, 0, 1, 2))
        for t in range(n): u = t / n; p = .5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3); out.append((p.x, p.y))
    return out
def mirror(half): return half + [(-x, y) for x, y in half[::-1] if abs(x) > 1e-6]
def weld(b, pts, mat, r=.010):
    """Rough bead where two plates meet."""
    b.tube(pts, r, mat, 6)
def rail(b, a, c, out, mat, h=.06, r=.011):
    """Long hand rail for the men who ride on top."""
    a, c, o = V(a), V(c), V(out).normalized() * h; d = (c - a).normalized() * .05; b.tube([a[:], (a + d * .3 + o * .8)[:], (a + d + o)[:], (c - d + o)[:], (c - d * .3 + o * .8)[:], c[:]], r, mat, 8)
def drum(b, x, y0, y1, z, r, m, tilt=0):
    """Outside fuel tank with straps and filler cap."""
    ym = (y0 + y1) / 2; b.lathe([(1e-5, y0), (r * .82, y0 + .004), (r * .97, y0 + .022), (r, y0 + .045), (r, y1 - .045), (r * .97, y1 - .022), (r * .82, y1 - .004), (1e-5, y1)], m, 26, T(x, 0, z), True, 'Y')
    for y in (ym - (y1 - y0) * .28, ym + (y1 - y0) * .28): b.lathe([(r + .001, y - .020), (r + .007, y - .018), (r + .007, y + .018), (r + .001, y + .020)], 'iron', 26, T(x, 0, z), True, 'Y')
    s_ = 1 if x > 0 else -1; b.lathe([(.034, 0), (.034, .028), (.022, .036), (1e-5, .038)], 'iron', 12, aim((x + s_ * r * .45, ym, z + r * .88), (s_ * .45, 0, .88)))
# ------------------------------------------------------------------ T-34-85
def t34():
    m = 'tsu44'; g = Gun('t34', 2048, S); b = MB(); L = lambda h: h - .885; NOSE, TAIL = 2.96, -2.93; W = .90; WS = 1.36; WR = .92; ZS, ZR = L(1.0), L(1.55); YG, YR = 1.98, -2.36
    # tub between the tracks, and the sloped upper hull above them
    b.prism([(NOSE - .01, ZS - .02), (NOSE - .06, ZS - .09), (2.26, L(.42)), (2.12, L(.40)), (-2.42, L(.40)), (-2.58, L(.45)), (TAIL + .03, ZS - .06), (TAIL + .02, ZS)], W * 2, m, ch=.006)
    up = lambda f: [(-(WS + (WR - WS) * f), YR + (TAIL - YR) * (1 - f)), (WS + (WR - WS) * f, YR + (TAIL - YR) * (1 - f)), (WS + (WR - WS) * f, NOSE + (YG - NOSE) * f), (-(WS + (WR - WS) * f), NOSE + (YG - NOSE) * f)]
    b.loft([ringz(up(0), ZS - .035), ringz(up(0), ZS), ringz(up(1), ZR)], m, False)
    P = lambda x, f, out=0: V((x, NOSE + (YG - NOSE) * f, ZS + (ZR - ZS) * f)) + V((0, .490, .872)) * out; gn = V((0, .490, .872)); sn = lambda sx: V((sx * .78, 0, .624)); Q = lambda sx, y, f, out=0: V((sx * (WS + (WR - WS) * f), y, ZS + (ZR - ZS) * f)) + sn(sx) * out
    b.tube([(-WS + .02, NOSE - .015, ZS - .012), (WS - .02, NOSE - .015, ZS - .012)], .048, m, 18)  # rounded beam where the front plates meet
    for sx in (-1, 1): weld(b, [Q(sx, NOSE - .03, 0, .002)[:], Q(sx, YG, 1, .002)[:]], m); weld(b, [Q(sx, YG, 1, .0)[:], Q(sx, YR, 1, .0)[:]], m, .008); weld(b, [Q(sx, YR, 1, .002)[:], Q(sx, TAIL + .01, 0, .002)[:]], m)
    # driver's hatch: thick cast lid with two raised sight housings
    gM = lambda x, f, out=0: Matrix.Translation(P(x, f, out)) @ Matrix.Rotation(-math.atan2(ZR - ZS, NOSE - YG), 4, 'X'); D = gM(-.38, .545, .0)
    b.loft([[(x * k, y * k, z) for x, y in ((-.30, -.29), (.30, -.29), (.33, -.25), (.33, .24), (.29, .30), (-.29, .30), (-.33, .24), (-.33, -.25))] for k, z in ((1.12, -.01), (1.11, .018), (1.06, .024))], m, False, M=D); b.loft([[(x * k, y * k, z) for x, y in ((-.27, -.26), (.27, -.26), (.30, -.22), (.30, .21), (.26, .27), (-.26, .27), (-.30, .21), (-.30, -.22))] for k, z in ((1.0, .0), (1.0, .045), (.95, .060))], 'cast44', False, M=D)
    for sx in (-1, 1): b.loft([[(sx * .135 + x * k, .085 + y * k, z) for x, y in ((-.085, -.075), (.085, -.075), (.085, .075), (-.085, .075))] for k, z in ((1.1, .05), (1.0, .115), (.8, .125))], 'cast44', False, M=D); b.box((sx * .135, .012, .098), (.115, .008, .028), 'black', M=D); b.tube([(sx * .20 - .05, .30, .05), (sx * .20 + .05, .30, .05)], .034, m, 10, M=D)
    # bow machine gun in its ball under a cast hood
    B = gM(.46, .60); b.lathe([(.235, -.02), (.232, .015), (.205, .055), (.165, .100), (.120, .126), (.098, .128), (.092, .105), (1e-5, .105)], 'cast44', 28, B); b.lathe([(1e-5, .165), (.05, .160), (.085, .135), (.092, .10)], 'cast44', 20, B); gd = (B @ V((0, 0, .12))); b.tube([gd[:], (gd + V((0, .16, .004)))[:]], .026, 'cast44', 12); b.tube([(gd + V((0, .14, .004)))[:], (gd + V((0, .34, .006)))[:]], .011, 'blued_old', 10); [bolt(b, tuple(B @ V((math.cos(a) * .218, math.sin(a) * .218, .03))), tuple(gn), .013, m) for a in np.linspace(0, 6.283, 9)[:-1]]
    for sx in (-1, 1):  # tow hooks with their locks, lifting eyes
        H = Matrix.Translation(V((sx * .60, NOSE - .10, ZS - .13))); b.box((sx * .60, NOSE - .10, ZS - .10), (.11, .10, .16), m, (32, 0, 0), ch=.012); b.tube(curve([(sx * .60, NOSE - .10, ZS - .15), (sx * .60, NOSE + .03, ZS - .19), (sx * .60, NOSE + .075, ZS - .12), (sx * .60, NOSE + .035, ZS - .065)], 5), [.034, .034, .033, .032, .031, .030, .029, .028, .027, .026, .025, .024, .022, .020, .018, .016][:16], m, 9); b.box((sx * .60, NOSE - .005, ZS + .055), (.03, .08, .05), m, (-30, 0, 0), ch=.005)
        b.box((sx * .60, TAIL - .01, ZS - .15), (.11, .09, .15), m, (-38, 0, 0), ch=.012); b.tube(curve([(sx * .60, TAIL, ZS - .18), (sx * .60, TAIL - .11, ZS - .20), (sx * .60, TAIL - .14, ZS - .13), (sx * .60, TAIL - .10, ZS - .08)], 4), .026, m, 9)
    # spare track links on the glacis, held by a bar
    for i in range(3): link34(b, gM(.44 - i * .001, .16 + i * .145, .030) @ Matrix.Rotation(math.pi / 2 * 0, 4, 'Z') @ Matrix.Rotation(math.pi, 4, 'Y'))
    # track guards: narrow shelf along the side, rounded ends over the wheels
    for sx in (-1, 1):
        fz = ZS - .030; prof = [(3.13, L(.66)), (3.12, L(.75)), (3.05, L(.88)), (2.93, L(.965)), (2.78, fz + .012), (-2.72, fz + .012), (-2.88, L(.965)), (-3.01, L(.87)), (-3.07, L(.75)), (-3.075, L(.68))]; t = .010; inn = [(y - (.010 if i < 3 else -.010 if i > 6 else 0), z - (t if 2 < i < 7 else .004)) for i, (y, z) in enumerate(prof)]
        b.prism(prof + inn[::-1], .53, m, T(sx * 1.225, 0, 0)); b.box((sx * 1.487, .02, fz - .004), (.008, 5.5, .040), m); [b.box((sx * 1.225, y, fz + .020), (.53, .035, .008), m) for y in (2.75, -2.68)]; [rivet(b, (sx * (1.00 + i * .11), y, fz + .024), (0, 0, 1), .009, m) for i in range(5) for y in (2.75, -2.68)]
        for y in (1.55, .3, -1.0, -2.1): b.prism([(0, 0), (.0, -.10), (.012, -.10), (.13, -.012), (.13, 0)], .010, m, T(sx * 1.362, y, fz + .012) @ Matrix.Rotation(-math.pi / 2 * sx, 4, 'Z'))
        # axle stubs and stops on the tub
        for y in (1.86, .98, -.02, -.94, -1.86): b.lathe([(.12, 0), (.12, .03), (.085, .05), (.07, .13), (1e-5, .13)], m, 18, T(sx * W, y, L(.455)) @ sideM(sx)); b.box((sx * (W + .02), y + .10, L(.82)), (.05, .10, .10), m, ch=.012)
        b.lathe([(.20, 0), (.20, .03), (.14, .05), (.12, .13), (1e-5, .13)], m, 24, T(sx * W, 2.60, L(.66)) @ sideM(sx)); b.lathe([(.26, 0), (.26, .05), (.21, .075), (.15, .12), (1e-5, .12)], m, 26, T(sx * W, -2.64, L(.66)) @ sideM(sx)); [bolt(b, (sx * (W + .052), -2.64 + math.cos(a) * .235, L(.66) + math.sin(a) * .235), (sx, 0, 0), .013, m) for a in np.linspace(0, 6.283, 13)[:-1]]
        # hand rails on the sides
        rail(b, Q(sx, 1.72, .80), Q(sx, .70, .80), sn(sx), m); rail(b, Q(sx, -1.05 if sx > 0 else -.55, .82), Q(sx, -1.95, .82), sn(sx), m); rail(b, P(-.86 * -sx, .30), P(-.86 * -sx, .86), gn, m, .055)
    # fuel drums: two on the right, one on the left; tool boxes, saw, cable
    for sx, y0, y1 in ((1, -1.70, -.92), (1, -2.62, -1.84), (-1, -2.42, -1.64)):
        c = Q(sx, 0, .30, .205); drum(b, c.x, y0, y1, c.z, .185, m); [b.loft([[(q + V((0, dy, 0)))[:] for dy in (-.02, .02)][::1] + [(q2 + V((0, dy, 0)))[:] for dy in (.02, -.02)] for q, q2 in ((Q(sx, y, .02, .0), Q(sx, y, .02, .02)), (Q(sx, y, .02, .10), Q(sx, y, -.02, .12)))], m, False) for y in (y0 + .2, y1 - .2)]
    c = Q(-1, .20, .20, .11); b.box(tuple(c), (.24, .95, .20), m, (0, 38.6, 0), ch=.010); [b.box(tuple(Q(-1, .20 + q, .20, .115)), (.255, .035, .22), 'iron', (0, 38.6, 0), ch=.004) for q in (-.32, .32)]; hinge(b, Q(-1, .20, .42, .10), (0, 1, 0), m, .85, .010)
    c = Q(1, .1, .14, .05); b.box((c.x + .02, .15, c.z + .02), (.13, 1.25, .11), 'boards', (0, -38.6, 0), ch=.004); [b.box(tuple(Q(1, .15 + q, .16, .075)), (.15, .03, .13), 'iron', (0, -38.6, 0), ch=.003) for q in (-.45, .45)]
    cable(b, [Q(1, 1.75, .36, .02)[:], Q(1, 1.1, .50, .02)[:], Q(1, .2, .55, .02)[:], Q(1, -.6, .50, .02)[:], Q(1, -.85, .36, .02)[:], Q(1, -.78, .24, .02)[:]], .014); [b.tube(curve([(Q(1, y, .36, .02) + V((0, dy * .02, 0)))[:], (Q(1, y + dy * .10, .44, .02))[:], (Q(1, y + dy * .19, .36, .02))[:], (Q(1, y + dy * .10, .28, .02))[:], (Q(1, y, .36, .02))[:]], 5), .017, 'iron', 7) for y, dy in ((1.75, 1),)]
    lamp(b, -1.13, 2.36, L(1.40), m, .085); b.box((-1.13, 2.33, L(1.27)), (.05, .05, .13), m, ch=.006); b.lathe([(1e-5, -.05), (.035, -.045), (.04, 0), (.066, .03), (.062, .032), (1e-5, .0)], 'iron', 14, T(1.12, 2.36, L(1.33)), True, 'Y'); b.box((1.12, 2.34, L(1.25)), (.04, .04, .13), m, ch=.005)
    # engine deck: raised centre hatch with slats, side grilles, mesh over the fan
    b.box((0, -1.02, ZR + .035), (.86, .92, .075), m, ch=.020); louvres(b, -.28, .28, -1.38, -.70, ZR + .072, 8, m); [bolt(b, (sx * .39, y, ZR + .072), (0, 0, 1), .014, m) for sx in (-1, 1) for y in (-1.40, -1.02, -.64)]
    for sx in (-1, 1): louvres(b, sx * .69 - .17, sx * .69 + .17, -1.78, -.55, ZR + .010, 13, m)
    b.box((0, -1.98, ZR + .018), (1.62, .56, .036), m, ch=.010); louvres(b, -.68, .68, -2.20, -1.76, ZR + .034, 7, m); [bolt(b, (x, y, ZR + .036), (0, 0, 1), .013, m) for x in (-.76, .76) for y in (-2.20, -1.98, -1.76)]; [hinge(b, (x, -1.71, ZR + .040), (1, 0, 0), m, .12, .014) for x in (-.5, .5)]
    # tail: round bolted hatch, two exhausts under armoured hoods, spare drums' straps
    rf = lambda f, x=0, out=0: V((x, TAIL + (YR - TAIL) * f, ZS + (ZR - ZS) * f)) + V((0, -.695, .72)) * out; rn = (0, -.695, .72); R = aim(rf(.52), rn); b.lathe([(.32, -.01), (.32, .020), (.30, .026), (.17, .034), (.155, .050), (1e-5, .056)], m, 36, R); [bolt(b, tuple(R @ V((math.cos(a) * .285, math.sin(a) * .285, .022))), rn, .014, m) for a in np.linspace(0, 6.283, 17)[:-1]]
    for sx in (-1, 1): X = aim(rf(.46, sx * .62), (0, -.90, .43)); b.lathe([(.155, -.06), (.150, .02), (.125, .06), (.108, .11), (.098, .115), (.090, .10)], 'cast44', 24, X); b.lathe([(.082, -.02), (.082, .20), (.070, .20), (.066, .02), (1e-5, .0)], 'iron', 20, X); [bolt(b, tuple(X @ V((math.cos(a) * .135, math.sin(a) * .135, .045))), (0, -.9, .43), .012, m) for a in np.linspace(.4, 6.683, 7)[:-1]]
    [b.box(tuple(rf(.12, x, .012)), (.09, .03, .10), m, (44, 0, 0), ch=.006) for x in (-.95, .95, -.25, .25)]; b.box(tuple(rf(.80, 0, .035)), (.95, .15, .10), 'boards', (46, 0, 0), ch=.006); [b.box(tuple(rf(.80, x, .042)), (.04, .16, .115), 'iron', (46, 0, 0), ch=.003) for x in (-.33, .33)]
    b.tube([(-.62, -.42, ZR + .075), (-.2, -.43, ZR + .083), (.2, -.42, ZR + .078), (.62, -.43, ZR + .074)], [.072, .080, .078, .070], 'canvas', 16); [b.lathe([(.080, -.013), (.086, -.012), (.086, .012), (.080, .013)], 'leather_dk', 16, T(x, -.425, ZR + .078) @ RX) for x in (-.36, .36)]
    b.lathe([(.86, ZR - .01), (.93, ZR - .01), (.93, ZR + .012), (.88, ZR + .018)], m, 48, T(0, .52, 0)); g.part('hull', b, sharp=27)
    g.mark('exhaust', rf(.46, .62, .26)[:]); g.mark('engine', (0, -1.2, ZR + .05)); g.mark('turret', (0, .52, ZR + .015)); g.mark('driver', (-.38, 2.2, L(1.4))); g.views = [((5.6, 6.2, 2.6), (0, .1, .1), 50, (1500, 900)), ((-4.6, -6.0, 3.2), (0, -.2, .1), 50, (1500, 900)), ((-2.4, 5.2, 1.5), (0, 2.1, .35), 42, (1300, 800))]; g.finish(tp=0)
def link34(b, M=None, mat='track44'):
    """T-34 track plate, 50 cm wide with guide horn, inner side up. Pitch .172."""
    M = M or Matrix.Identity(4); w = .50; p = .172; b.box((0, 0, 0), (w, p * .86, .016), mat, ch=.004, M=M)
    for i in range(7): x = -w / 2 + .035 + i * (w - .07) / 6; b.box((x, 0, -.016), (.012, p * .82, .020), mat, ch=.003, M=M)
    for y in (-.045, .015, .062): b.box((0, y, -.014), (w * .97, .011, .016), mat, ch=.002, M=M)
    for yy, xs in ((p / 2, (-.20, -.08, .08, .20)), (-p / 2, (-.14, 0, .14))): [b.tube([(x - .036, yy, 0), (x + .036, yy, 0)], .0135, mat, 7, M=M) for x in xs]
    b.loft([[(x * sx, y * sy, z) for x, y in ((-.030, -.050), (.030, -.050), (.030, .050), (-.030, .050))] for z, sx, sy in ((.004, 1, 1), (.060, .75, .72), (.092, .35, .30))], mat, False, M=M)
def gear_t34():
    g = Gun('gear_t34', 2048, S); m = 'gear44'; b = MB(); r = .415
    for sx in (-1, 1):  # double road wheel with rubber tyres and pressed ribs
        a, c = sx * .050, sx * .180; b.lathe([(r - .052, a), (r - .006, a), (r, a + sx * .008), (r, c - sx * .008), (r - .006, c), (r - .052, c)], 'tyre44', 40, RX); b.lathe([(r - .050, a), (r - .050, c), (r - .064, c), (r - .072, c - sx * .030), (.250, c - sx * .052), (.150, c - sx * .020), (.112, c + sx * .004), (.098, c + sx * .024), (.060, c + sx * .034), (1e-5, c + sx * .034)], m, 40, RX); b.lathe([(r - .050, a), (r - .064, a), (.14, a + sx * .02), (.10, a)], m, 34, RX)
        for i in range(12):
            t = i * math.pi / 6; d = V((0, math.cos(t), math.sin(t))); e = V((0, -math.sin(t), math.cos(t))); b.loft([[(V((c + sx * q, 0, 0)) + d * rr + e * u)[:] for u, q in ((-hw, -.055), (hw, -.055), (hw * .6, h), (-hw * .6, h))] for rr, hw, h in ((.125, .020, .004), (.24, .017, -.020), (r - .062, .014, -.004))], m, False)
        [bolt(b, (c + sx * .030, math.cos(q) * .078, math.sin(q) * .078), (sx, 0, 0), .011, m) for q in np.linspace(0, 6.283, 7)[:-1]]
    b.lathe([(.11, -.07), (.11, .07)], m, 22, RX); g.part('wheel', b)
    b = MB(); r = .305  # front wheel that tightens the track: two cast rims with holes
    for sx in (-1, 1):
        x = sx * .115; b.lathe([(r - .050, x - .055), (r - .006, x - .055), (r, x - .045), (r, x + .045), (r - .006, x + .055), (r - .050, x + .055), (r - .050, x - .055)], m, 34, RX)
        for i in range(8): t = i * math.pi / 4; d = V((0, math.cos(t), math.sin(t))); e = V((0, -math.sin(t), math.cos(t))); b.loft([[(V((x + q, 0, 0)) + d * rr + e * u)[:] for u, q in ((-hw, -.016), (hw, -.016), (hw, .016), (-hw, .016))] for rr, hw in ((.07, .052), (.16, .034), (r - .045, .052))], m, False)
        b.lathe([(.095, x - .03), (.095, x + sx * .055), (.060, x + sx * .075), (1e-5, x + sx * .075)], m, 22, RX)
    b.lathe([(.075, -.12), (.075, .12)], m, 18, RX); g.part('idler', b, (0, 1.2, 0), shift=True)
    b = MB(); r = .318  # driving wheel at the back: two discs with rollers between them that catch the horns
    for sx in (-1, 1):
        x = sx * .135; b.lathe([(r - .035, x - .055), (r - .005, x - .055), (r, x - .045), (r, x + .045), (r - .005, x + .055), (r - .035, x + .055), (r - .055, x + sx * .040), (.20, x + sx * .020), (.13, x + sx * .050), (.10, x + sx * .075), (1e-5, x + sx * .078)], m, 36, RX); b.lathe([(r - .035, x - sx * .055), (.12, x - sx * .045)], m, 30, RX)
        [bolt(b, (x + sx * .030, math.cos(q) * .235, math.sin(q) * .235), (sx, 0, 0), .020, m) for q in np.linspace(0, 6.283, 7)[:-1]]; [bolt(b, (x + sx * .062, math.cos(q) * .085, math.sin(q) * .085), (sx, 0, 0), .012, m) for q in np.linspace(.3, 6.583, 7)[:-1]]
    [b.tube([(-.10, math.cos(q) * .245, math.sin(q) * .245), (.10, math.cos(q) * .245, math.sin(q) * .245)], .038, 'steel', 14) for q in np.linspace(0, 6.283, 7)[:-1]]; b.lathe([(.12, -.12), (.12, .12)], m, 20, RX); g.part('sprocket', b, (0, 2.3, 0), shift=True)
    b = MB(); link34(b); g.part('link', b, (0, 3.2, 0), shift=True); g.views = [((2.6, 1.0, .8), (0, 1.2, 0), 46, (1500, 700)), ((.7, 3.9, .5), (0, 3.2, 0), 60, (900, 600))]; g.finish(tp=0)
def top_t34():
    m, mt = 'tsu44', 'tsu44_t'; g = Gun('t34_top', 2048, S); o = (0, .52, .68); M = T(*o); H = .78; P = lambda x, y, z: tuple(M @ V((x, y, z)))
    half = [(.0, 1.10), (.36, 1.09), (.62, 1.00), (.84, .66), (.97, .16), (.985, -.30), (.90, -.80), (.70, -1.18), (.40, -1.36), (.0, -1.40)]; ol = closed(mirror(half), 4); sc = lambda kx, ky, dy=0: [(x * kx, y * ky + dy) for x, y in ol]; ring = lambda r, k=48: [(math.sin(a) * r, math.cos(a) * r) for a in np.linspace(0, 6.2832, k + 1)[:-1]]
    b = MB(); b.lathe([(.80, -.012), (.86, -.012), (.86, .06), (.80, .06)], m, 48, M)
    b.loft([ringz(sc(.90, .93), .040), ringz(sc(.985, .985), .075), ringz(sc(1.0, 1.0), .150), ringz(sc(.985, .985), .30), ringz(sc(.955, .960), .44), ringz(sc(.900, .925), .60), ringz(sc(.850, .895), H - .075), ringz(sc(.815, .870), H - .025), ringz(sc(.765, .835), H - .004), ringz(sc(.70, .78), H + .006), ringz(sc(.30, .4), H + .016)], mt, True, M=M)
    weld(b, [P(x * .990, y * .990, .285) for x, y in ol + ol[:1]], m, .009)  # seam from the mould
    top = lambda x, y: H + .010
    # commander's cupola at the left back, loader's lid, two ventilators, sight heads
    cx, cy = -.40, -.18; b.loft([ringz([(cx + x, cy + y) for x, y in ring(r, 40)], z) for r, z in ((.385, H - .03), (.375, H + .05), (.355, H + .205), (.340, H + .225), (.300, H + .232))], 'cast44', True, M=M); b.lathe([(1e-5, H + .222), (.300, H + .222)], 'black', 32, M @ T(cx, cy, 0)); b.lathe([(.36, H + .215), (.372, H + .222), (.372, H + .236), (.30, H + .242)], m, 40, M @ T(cx, cy, 0))
    for i in range(5): a = -.0 + i * 1.2566; Z = M @ T(cx + math.sin(a) * .366, cy + math.cos(a) * .366, H + .135) @ Matrix.Rotation(-a, 4, 'Z'); b.box((0, .0, 0), (.22, .030, .075), 'cast44', ch=.010, M=Z); b.box((0, .0165, 0), (.155, .004, .020), 'black', M=Z)
    lx, ly = .42, -.10; b.loft([ringz([(lx + x, ly + y) for x, y in ring(r, 32)], z) for r, z in ((.31, H - .02), (.31, H + .030), (.295, H + .036), (.27, H + .030))], m, True, M=M); b.lathe([(1e-5, H + .026), (.275, H + .026)], 'black', 28, M @ T(lx, ly, 0))
    for x in (-.30, .30): b.lathe([(.165, H - .03), (.165, H + .035), (.150, H + .075), (.105, H + .110), (1e-5, H + .122)], 'cast44', 28, M @ T(x, -.82, 0)); [bolt(b, P(x + math.cos(q) * .155, -.82 + math.sin(q) * .155, H + .030), (0, 0, 1), .010, m) for q in np.linspace(0, 6.283, 9)[:-1]]
    for x, y in ((-.44, .52), (.42, .46)): b.lathe([(.105, H - .02), (.105, H + .025), (.085, H + .035), (.080, H + .070), (.055, H + .10), (1e-5, H + .108)], 'cast44', 22, M @ T(x, y, 0)); b.box(P(x, y + .045, H + .115), (.10, .055, .085), 'cast44', ch=.012); b.box(P(x, y + .0735, H + .125), (.075, .004, .035), 'black')
    [b.tube(curve([P(x - ex * .05, y - ey * .05, H - .02), P(x - ex * .045, y - ey * .045, H + .055), P(x + ex * .045, y + ey * .045, H + .055), P(x + ex * .05, y + ey * .05, H - .02)], 4), .013, m, 8) for x, y, ex, ey in ((-.62, .30, 0, 1), (.62, .30, 0, 1), (-.52, -.92, .6, .8), (.52, -.92, -.6, .8))]
    # rails, pistol ports, aerial, rolled tarpaulin behind
    sd = lambda sx, y, z: (sx * np.interp(y, [-1.18, -.80, -.30, .16, .66], [.70, .90, .985, .97, .84]) * np.interp(z, [.15, .30, .44, .60, .70], [1.0, .985, .955, .90, .85]), y, z)
    for sx in (-1, 1): rail(b, P(*sd(sx, .52, .64)), P(*sd(sx, -.56, .64)), (sx, 0, .3), m, .065); b.lathe([(.060, -.02), (.060, .010), (.040, .022), (.034, .045), (1e-5, .048)], 'cast44', 18, aim(P(*sd(sx, -1.02, .38)), (sx, -.45, .25))); b.box(P(*sd(sx, .56, .50)), (.05, .17, .055), 'cast44', (0, 0, sx * -18), ch=.012); rail(b, P(sx * .34, -1.36, .42), P(sx * .66, -1.13, .42), (sx * .5, -.9, .1), m, .055)
    b.lathe([(.040, H - .02), (.040, H + .05), (.020, H + .065), (.016, H + .12), (1e-5, H + .12)], m, 14, M @ T(-.60, .02 + .36, 0)); b.tube([P(-.60, .38, H + .10), P(-.612, .35, H + .75), P(-.63, .28, H + 1.45)], [.0085, .007, .005], 'iron', 6)
    b.tube([P(-.42, -1.44, .30), P(-.15, -1.505, .295), (P(.15, -1.505, .30)), P(.42, -1.44, .295)], [.070, .082, .080, .068], 'canvas', 14); [b.lathe([(.082, -.013), (.088, -.012), (.088, .012), (.082, .013)], 'leather_dk', 16, M @ T(x, -1.493, .298) @ RX) for x in (-.22, .22)]
    # collar the gun moves in
    pv = (0, .90, .40); b.loft([[(x * k, y, .40 + z * k) for x, z in ((-.36, -.20), (-.28, -.29), (.28, -.29), (.36, -.20), (.36, .19), (.27, .27), (-.27, .27), (-.36, .19))] for k, y in ((1.10, .84), (1.08, 1.06), (.99, 1.13), (.90, 1.13))], 'cast44', False, M=M); g.part('turret', b, o)
    # lids: they fold out to the sides
    half_ = lambda sx, r, n=13: (lambda q: q if sx > 0 else q[::-1])([(sx * (math.cos(t) * r + .003), math.sin(t) * r) for t in np.linspace(-math.pi / 2, math.pi / 2, n)])
    b = MB(); full = ring(.300, 32); b.loft([ringz([(cx + x, cy + y) for x, y in full], H + .240), ringz([(cx + x, cy + y) for x, y in full], H + .262), ringz([(cx + x * .94, cy + y * .94) for x, y in full], H + .270)], m, False, M=M); b.lathe([(.075, H + .262), (.070, H + .300), (.05, H + .315), (1e-5, H + .318)], 'cast44', 18, M @ T(cx + .10, cy + .10, 0)); handle(b, P(cx + .08, cy - .14, H + .270), (0, 1, 0), (0, 0, 1), m, .14, .04, .009); [hinge(b, P(cx - .31, cy + q, H + .245), (0, 1, 0), m, .10, .018) for q in (-.10, .10)]; g.part('hatch_l', b, P(cx - .31, cy, H + .245), parent='turret')
    b = MB(); full = ring(.275, 28); b.loft([ringz([(lx + x, ly + y) for x, y in full], H + .034), ringz([(lx + x, ly + y) for x, y in full], H + .054), ringz([(lx + x * .94, ly + y * .94) for x, y in full], H + .060)], m, False, M=M); handle(b, P(lx - .10, ly, H + .060), (0, 1, 0), (0, 0, 1), m, .14, .04, .009); hinge(b, P(lx + .285, ly, H + .040), (0, 1, 0), m, .22, .017); g.part('hatch_r', b, P(lx + .285, ly, H + .040), parent='turret')
    # 85 mm gun: big cast shield that narrows to a sleeve, long smooth barrel
    Q = M @ T(*pv); b = MB(); sec = lambda w, h, r, n=5: [(sx * (w - r) + math.cos(a) * r, sz * (h - r) + math.sin(a) * r) for sx, sz, a0 in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 4.712)) for a in np.linspace(a0, a0 + math.pi / 2, n)]
    b.loft([[(x, y, z) for x, z in sec(w, h, r)] for y, w, h, r in ((.10, .285, .215, .05), (.245, .300, .235, .06), (.36, .290, .225, .09), (.44, .235, .190, .12), (.52, .165, .155, .14), (.70, .142, .140, .135), (.86, .128, .128, .125), (.90, .110, .110, .108), (.90, .06, .06, .058))][::-1], 'cast44', True, M=Q)
    b.lathe([(.040, .34), (.040, .47), (.028, .475), (1e-5, .465)], 'cast44', 16, Q @ T(.215, 0, .02), True, 'Y'); b.lathe([(1e-5, .44), (.012, .44), (.012, .60), (1e-5, .60)], 'blued_old', 10, Q @ T(.215, 0, .02), True, 'Y'); b.lathe([(.034, .36), (.034, .43), (.020, .432), (1e-5, .40)], 'black', 14, Q @ T(-.215, 0, .045), True, 'Y'); [b.tube(curve([(Q @ V((x - .03, .30, .228)))[:], (Q @ V((x - .025, .30, .285)))[:], (Q @ V((x + .025, .30, .285)))[:], (Q @ V((x + .03, .30, .228)))[:]], 3), .010, 'cast44', 7) for x in (-.18, .18)]; g.part('gun', b, P(*pv), parent='turret')
    b = MB(); b.lathe([(1e-5, .80), (.084, .80), (.084, 1.30), (.078, 1.32), (.074, 2.0), (.0665, 3.10), (.0625, 3.62), (.0625, 3.64), (.0675, 3.648), (.0675, 3.72), (.0635, 3.73), (.0435, 3.73), (.0435, 3.45), (1e-5, 3.45)], m, 28, Q, True, 'Y'); g.part('barrel', b, P(*pv), parent='gun')
    g.mark('muzzle', P(pv[0], pv[1] + 3.74, pv[2]), parent='barrel'); g.mark('coax', P(.215, pv[1] + .61, pv[2] + .02), parent='gun'); g.mark('hatch', P(cx, cy, H + .3), parent='turret'); g.views = [((4.2, 4.6, 2.6), (0, 1.0, 1.05), 50, (1400, 800)), ((-3.2, -3.4, 2.7), (0, .4, 1.0), 48, (1400, 800)), ((-3.6, 1.6, 1.5), (0, .7, 1.0), 48, (1400, 700))]; g.finish(tp=0)
# ------------------------------------------------------------------ Sturmi (StuG III G)
def stug():
    m = 'tfi44'; g = Gun('stug', 2048, S); b = MB(); L = lambda h: h - .71; W = .94
    b.prism([(2.52, L(1.02)), (2.70, L(.92)), (2.72, L(.80)), (2.48, L(.50)), (2.10, L(.39)), (-2.20, L(.39)), (-2.60, L(.58)), (-2.72, L(.80)), (-2.66, L(1.16)), (-2.50, L(1.26)), (-1.02, L(1.34)), (-.9, L(1.34)), (.9, L(1.34)), (1.48, L(1.26))], W * 2, m, ch=.006)
    # nose: extra plate bolted on, towing eyes, brake hatches, air scoops
    b.box((0, 2.665, L(.72)), (1.52, .05, .36), m, (-38, 0, 0), ch=.008); [bolt(b, (x, 2.70 - (.86 - h) * .62 + .015, L(h) - .01), (0, .79, -.61), .018, m) for x in (-.68, -.34, 0, .34, .68) for h in (.84, .62)]
    for sx in (-1, 1): b.prism([(0, -.06), (.14, -.05), (.17, 0), (.14, .05), (0, .06)], .035, m, T(sx * .78, 2.62, L(.78)), ch=.004); b.prism([(0, -.06), (-.14, -.05), (-.17, 0), (-.14, .05), (0, .06)], .035, m, T(sx * .78, -2.64, L(.66)), ch=.004); b.box((sx * .52, 1.98, L(1.165)), (.46, .40, .022), m, (-13.0, 0, 0), ch=.006); [hinge(b, (sx * .52 + q, 1.79, L(1.215)), (1, 0, 0), m, .10, .014) for q in (-.14, .14)]; b.loft([[(sx * .52 + x, 2.26 + y, z) for x, y in ((-.11, -.08), (.11, -.08), (.11, f), (-.11, f))] for z, f in ((L(1.06), .10), (L(1.15), .06), (L(1.175), -.02))], m, False)
    # track guards
    for sx in (-1, 1):
        fz = L(.985); prof = [(2.86, L(.74)), (2.83, L(.88)), (2.70, fz - .02), (2.54, fz), (-2.52, fz), (-2.70, fz - .03), (-2.80, L(.84))]; t = .010; inn = [(y - (.010 if i < 2 else -.010 if i > 5 else 0), z - (t if 1 < i < 6 else .004)) for i, (y, z) in enumerate(prof)]; b.prism(prof + inn[::-1], .53, m, T(sx * 1.205, 0, 0)); b.box((sx * 1.468, .02, fz - .012), (.008, 5.0, .040), m); [b.tube([(sx * (.96 + i * .062), 2.50, fz + .004), (sx * (.96 + i * .062), -2.5, fz + .004)], .005, m, 5, False) for i in range(1, 8)]
        [hinge(b, (sx * 1.2 + q, 2.55, fz + .010), (1, 0, 0), m, .12, .012) for q in (-.16, .16)]
        # running gear on the tub: final drive, arms, stops
        b.lathe([(.29, 0), (.29, .04), (.25, .07), (.19, .10), (.17, .14), (1e-5, .14)], m, 28, T(sx * W, 2.34, L(.60)) @ sideM(sx)); [bolt(b, (sx * (W + .045), 2.34 + math.cos(a) * .265, L(.60) + math.sin(a) * .265), (sx, 0, 0), .014, m) for a in np.linspace(0, 6.283, 13)[:-1]]; b.lathe([(.12, 0), (.12, .08), (.08, .12), (1e-5, .12)], m, 20, T(sx * W, -2.34, L(.56)) @ sideM(sx))
        for i in range(6): y = 1.43 - i * .572; b.lathe([(.075, 0), (.075, .05), (.05, .07), (1e-5, .07)], m, 14, T(sx * W, y + .16, L(.46)) @ sideM(sx)); b.loft([[(sx * (W + .03 + dx), yy, zz + dz) for dx, dz in ((-.022, -.036), (.022, -.036), (.022, .036), (-.022, .036))] for yy, zz in ((y + .17, L(.46)), (y, L(.30)))], m, False)
        for y in (1.30, -1.26): b.tube([(sx * (W + .02), y, L(.80)), (sx * (W + .02), y - .14, L(.50))], .045, m, 12)
        for y in (1.02, 0, -1.02): b.lathe([(.06, 0), (.045, .12), (1e-5, .12)], m, 14, T(sx * W, y, L(.775)) @ sideM(sx))
    # front blocks left and right of the gun, driver's visor, concrete poured on top as the Finns did
    zt = L(1.60); fy = lambda h: 1.52 - (h - 1.20) * .16
    for x0, x1 in ((-1.02, -.30), (.42, 1.02)): b.loft([[(x, y, L(h)) for x, y in ((x0, .55), (x1, .55), (x1, fy(h)), (x0, fy(h)))] for h in (1.0, 1.595)] + [[(x, y, L(1.60)) for x, y in ((x0 + .008, .56), (x1 - .008, .56), (x1 - .008, fy(1.6) - .01), (x0 + .008, fy(1.6) - .01))]], m, False); xc = (x0 + x1) / 2; b.box((xc, fy(1.40) + .022, L(1.405)), (x1 - x0 - .04, .05, .33), m, (9, 0, 0), ch=.008); [bolt(b, (x, fy(h) + .049, L(h)), (0, 1, .16), .017, m) for x in (x0 + .07, x1 - .07) for h in (1.29, 1.52)]
    b.box((-.66, fy(1.45) + .065, L(1.46)), (.34, .06, .12), m, (9, 0, 0), ch=.014); b.box((-.66, fy(1.45) + .098, L(1.455)), (.24, .006, .020), 'black', (9, 0, 0)); b.box((-1.025, 1.17, L(1.45)), (.03, .20, .10), m, ch=.008); b.box((-1.042, 1.17, L(1.455)), (.004, .13, .014), 'black')
    for x0, x1, sd in ((-1.03, -.27, 1), (.40, 1.03, 2)):
        r_ = random.Random(sd); rows = []
        for y, h0, h1 in ((1.50, 1.565, 1.60), (1.44, 1.565, 1.71), (1.26, 1.565, 1.81), (1.02, 1.565, 1.875), (.84, 1.565, 1.885)): xs = np.linspace(x0, x1, 7); rows.append([(x, y + r_.uniform(-.012, .012), L(h1 - (.045 if i in (0, 6) else 0) + r_.uniform(-.010, .010))) for i, x in enumerate(xs)] + [(x, y, L(h0)) for x in xs[::-1]])
        b.loft([[p for p in r[::-1]] for r in rows], 'concrete', True)
    # fighting compartment: sloped sides, roof
    cs = lambda k, h: [(x, y, L(h)) for x, y in ((-(1.33 - .215 * k), -.98 + .12 * k), (1.33 - .215 * k, -.98 + .12 * k), (1.33 - .215 * k, .60 - .06 * k), (.98 - .1 * k, .99 - .10 * k), (-(.98 - .1 * k), .99 - .10 * k), (-(1.33 - .215 * k), .60 - .06 * k))]; b.loft([cs(0, 1.0), cs(.985, 1.875), [(x * .99, y * .99, z) for x, y, z in cs(1.0, 1.885)]], 'tfi44_n', False); RT = L(1.885)
    for sx in (-1, 1): weld(b, [(sx * 1.33, .60, L(1.0)), (sx * 1.115, .54, L(1.875))], m, .009); weld(b, [(sx * 1.33, -.98, L(1.0)), (sx * 1.115, -.86, L(1.875))], m, .009); [bolt(b, (sx * 1.04, y, RT), (0, 0, 1), .014, m) for y in (-.70, -.25, .2, .45)]
    b.box((0.06, 1.02, L(1.44)), (.70, .10, .80), m, ch=.010) # back wall of the gun opening
    # commander's cupola with seven glass blocks, lid for the loader, ventilator, periscope hood
    cx, cy = -.50, -.38; ring = lambda r, z, k=36: [(cx + math.sin(a) * r, cy + math.cos(a) * r, z) for a in np.linspace(0, 6.2832, k + 1)[:-1]]; b.loft([ring(.42, RT - .01), ring(.41, RT + .045), ring(.385, RT + .19), ring(.36, RT + .215), ring(.28, RT + .222)], 'castfi44', True); b.lathe([(1e-5, RT + .212), (.285, RT + .212)], 'black', 30, T(cx, cy, 0))
    for i in range(7): a = i * .8976; Z = T(cx + math.sin(a) * .392, cy + math.cos(a) * .392, RT + .125) @ Matrix.Rotation(-a, 4, 'Z'); b.box((0, 0, 0), (.20, .035, .080), 'castfi44', ch=.010, M=Z); b.box((0, .019, 0), (.14, .004, .030), 'black', M=Z)
    b.loft([[(x, y, RT + z) for x, y in ((-.92, .02), (-.12, .02), (-.16, .02 + d), (-.84, .02 + d))] for z, d in ((0, .20), (.12, .09), (.17, .02))], 'castfi44', False) # shot deflector ahead of the cupola
    b.lathe([(.16, RT - .01), (.16, RT + .025), (.13, RT + .045), (1e-5, RT + .05)], m, 24, T(.02, -.62, 0)); b.box((-.28, .50, RT + .04), (.30, .26, .09), m, ch=.014); b.box((-.28, .632, RT + .05), (.20, .006, .045), 'black'); b.loft([[(.50 + ex * (.255 + q), -.42 + ey * (.27 + q), RT + z) for ex, ey in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, z in ((.014, -.004), (.014, .016), (0, .018))], m, False); b.box((.50, -.42, RT + .008), (.50, .53, .004), 'black')
    b.lathe([(.075, RT), (.075, RT + .035), (.045, RT + .05), (.040, RT + .08), (1e-5, RT + .08)], m, 18, T(.46, .10, 0)) # post the roof gun turns on
    # engine deck with four lids, air intakes that hang over the tracks, tail
    zd = lambda y: L(1.355) + (y + 1.0) * (.09 / 1.55); b.loft([[(sx * w, y, z) for sx, z in ((-1, L(1.0)), (1, L(1.0)), (1, zd(y) + .01), (-1, zd(y) + .01))] for y, w in ((-.97, .98), (-1.62, .98), (-2.46, .94), (-2.54, .92))], m, False)
    for sx in (-1, 1):
        for y0, y1 in ((-1.58, -1.08), (-2.32, -1.72)): ym = (y0 + y1) / 2; b.box((sx * .44, ym, zd(ym) + .020), (.74, y1 - y0, .026), m, (3.3, 0, 0), ch=.007); [hinge(b, (sx * .82, ym + q, zd(ym) + .034), (0, 1, 0), m, .09, .014) for q in (-.15, .15)]; handle(b, (sx * .14, ym, zd(ym) + .034), (0, 1, 0), (0, 0, 1), m, .13, .035, .008); b.loft([[(sx * .50 + x * k, ym + y * k, zd(ym) + z) for x, y in ((-.15, -.13), (.15, -.13), (.15, .13), (-.15, .13))] for k, z in ((1.0, .03), (1.0, .075), (.9, .085))], m, False)
        b.box((sx * 1.10, -1.52, L(1.20)), (.28, .86, .30), m, (0, sx * 6, 0), ch=.012); louvres(b, sx * 1.10 - .10, sx * 1.10 + .10, -1.90, -1.15, L(1.356), 9, m); b.lathe([(1e-5, -.33), (.105, -.325), (.115, -.30), (.115, .30), (.105, .325), (1e-5, .33)], 'iron', 20, T(sx * .44, -2.70, L(.96)) @ RX); b.tube(curve([(sx * .70, -2.72, L(.98)), (sx * .80, -2.74, L(.95)), (sx * .82, -2.76, L(.84)), (sx * .82, -2.80, L(.78))], 4), .042, 'iron', 12)
    b.box((0, -2.655, L(.78)), (1.60, .03, .22), m, (-14, 0, 0), ch=.006)
    # load on the back: spare wheels, box, cans, bundle, tools. Logs along the sides
    for x, y in ((.36, -2.02), (-.36, -2.02)): b.lathe([(.055, 0), (.075, .02), (.19, .025), (.205, .005), (.26, .003), (.263, .02), (.263, .085), (.255, .10), (.21, .10), (.19, .07), (.09, .06), (.06, .09), (1e-5, .09)], 'gear44', 30, T(x, y, zd(-2.0) + .058))
    b.box((0, -1.32, zd(-1.3) + .17), (1.34, .44, .24), 'boards', (3.3, 0, 0), ch=.008); [b.box((x, -1.32, zd(-1.3) + .172), (.05, .455, .255), 'iron', (3.3, 0, 0), ch=.003) for x in (-.45, .45)]; [b.box((0, -1.32 + q, zd(-1.3) + .296), (1.34, .006, .004), 'black', (3.3, 0, 0)) for q in (-.075, .075)]; b.tube([(-.60, -1.65, zd(-1.65) + .11), (-.1, -1.66, zd(-1.65) + .118), (.35, -1.65, zd(-1.65) + .112), (.62, -1.66, zd(-1.65) + .11)], [.075, .083, .080, .070], 'canvas', 14); [b.lathe([(.084, -.013), (.090, -.012), (.090, .012), (.084, .013)], 'leather_dk', 16, T(x, -1.655, zd(-1.65) + .114) @ RX) for x in (-.30, .30)]
    for sx in (-1, 1):
        for i in range(3): r_ = random.Random(i + sx * 7); r0 = .072 + r_.uniform(-.006, .008); x = 1.375 - (i % 2) * .012 - i * .03; b.tube([(sx * x, y, L(1.075 + i * .142) + math.sin(y * 2 + i) * .006) for y in np.linspace(.92 - i * .07, -.98 + i * .05, 9)], [r0 * k for k in (1.0, 1.02, .99, 1.01, .98, .99, .96, .97, .94)], 'log', 12)
        [b.tube([(sx * 1.31, y, L(1.0)), (sx * 1.455, y, L(1.02)), (sx * 1.44, y, L(1.24)), (sx * 1.33, y, L(1.46)), (sx * 1.24, y, L(1.47))], .010, 'iron', 7) for y in (.62, -.72)]
        lamp(b, sx * 1.20, 2.46, L(1.12), m, .075); b.box((sx * 1.20, 2.42, L(1.02)), (.05, .05, .09), m, ch=.005)
    shovel(b, 1.18, 1.62, L(1.015)); pick(b, -1.18, 1.65, L(1.015)); cable(b, [(-1.36, 2.2, L(1.01)), (-1.36, 1.5, L(1.01)), (-1.30, 1.12, L(1.01)), (-1.10, 1.14, L(1.01)), (-1.05, 1.5, L(1.01)), (-1.05, 2.1, L(1.01))], .013); b.box((1.20, -2.28, L(1.09)), (.34, .40, .19), m, ch=.010); b.box((-1.20, -2.28, L(1.075)), (.30, .42, .16), m, ch=.010); g.part('hull', b, sharp=30)
    g.mark('exhaust', (.82, -2.84, L(.76))); g.mark('engine', (0, -1.75, L(1.45))); g.mark('turret', (.06, .80, L(1.50))); g.mark('driver', (-.66, 1.5, L(1.45))); g.views = [((5.0, 5.8, 2.6), (0, .2, .1), 50, (1500, 900)), ((-4.4, -5.6, 3.0), (0, -.1, .1), 50, (1500, 900)), ((-2.4, 5.0, 1.8), (0, 1.4, .5), 42, (1300, 800))]; g.finish(tp=0)
def link3(b, M=None, mat='track44'):
    """Track plate 40 cm wide with one guide horn, inner side up. Pitch .12."""
    M = M or Matrix.Identity(4); w = .40; p = .12; b.box((0, -.01, 0), (w * .9, p * .52, .016), mat, ch=.004, M=M); b.box((0, .012, -.017), (w * .96, .016, .028), mat, ch=.004, M=M); [b.box((sx * w * .40, 0, .0), (w * .17, p * .90, .022), mat, ch=.005, M=M) for sx in (-1, 1)]; [b.box((sx * w * .155, .006, 0), (w * .10, p * .80, .018), mat, ch=.004, M=M) for sx in (-1, 1)]
    for yy, xs in ((p / 2, (-.155, 0, .155)), (-p / 2, (-.08, .08))): [b.tube([(x - .036, yy, 0), (x + .036, yy, 0)], .013, mat, 7, M=M) for x in xs]
    b.loft([[(x * sx, y * sy, z) for x, y in ((-.020, -.030), (.020, -.030), (.020, .030), (-.020, .030))] for z, sx, sy in ((.004, 1, 1), (.050, .8, .8), (.078, .4, .35))], mat, False, M=M)
def gear_stug():
    g = Gun('gear_stug', 2048, S); m = 'gear44'
    def double(r, gap, w, tire, hub, seg):
        b = MB()
        for sx in (-1, 1): a, c = sx * gap, sx * (gap + w); b.lathe([(r - tire, a), (r - .005, a), (r, a + sx * .006), (r, c - sx * .006), (r - .005, c), (r - tire, c)], 'tyre44', seg, RX); b.lathe([(r - tire + .001, a), (r - tire + .001, c), (r - tire - .012, c), (r - tire - .018, c - sx * .030), (hub * 1.7, c - sx * .038), (hub * 1.35, c - sx * .004), (hub * 1.15, c + sx * .016), (hub * .6, c + sx * .024), (1e-5, c + sx * .024)], m, seg, RX); b.lathe([(r - tire, a), (hub, a)], m, seg, RX); [bolt(b, (c + sx * .010, math.cos(q) * hub * 1.2, math.sin(q) * hub * 1.2), (sx, 0, 0), .010, m) for q in np.linspace(0, 6.283, 9)[:-1]]
        b.lathe([(hub, -gap), (hub, gap)], m, 16, RX); return b
    g.part('wheel', double(.26, .045, .095, .036, .070, 34)); g.part('roller', double(.155, .042, .070, .020, .042, 26), (0, .6, 0), shift=True)
    b = MB(); r = .350
    for sx in (-1, 1):  # back wheel with eight spokes
        x = sx * .085; b.lathe([(r - .040, x - .035), (r - .005, x - .035), (r, x - .026), (r, x + .026), (r - .005, x + .035), (r - .040, x + .035), (r - .040, x - .035)], m, 36, RX); b.lathe([(.090, x - .02), (.090, x + sx * .045), (.055, x + sx * .065), (1e-5, x + sx * .065)], m, 22, RX)
        for i in range(8): t = i * math.pi / 4; d = V((0, math.cos(t), math.sin(t))); e = V((0, -math.sin(t), math.cos(t))); b.loft([[(V((x + q, 0, 0)) + d * rr + e * u)[:] for u, q in ((-hw, -.013), (hw, -.013), (hw, .013), (-hw, .013))] for rr, hw in ((.07, .036), (.18, .020), (r - .035, .030))], m, False)
    b.lathe([(.070, -.09), (.070, .09)], m, 18, RX); g.part('idler', b, (0, 1.4, 0), shift=True)
    b = MB(); r = .352; nt = 21
    for sx in (-1, 1):  # toothed driving wheel with six holes
        x = sx * .105; pts = []
        for i in range(nt):
            a = 2 * math.pi * i / nt
            for q, rr in ((-.30, r - .014), (-.12, r + .038), (.12, r + .038), (.30, r - .014)): t = a + q * 2 * math.pi / nt; pts.append((math.cos(t) * rr, math.sin(t) * rr))
        b.prism(pts, .020, m, T(x, 0, 0)); b.lathe([(r - .055, x - .010), (r - .055, x + sx * .026), (.24, x + sx * .030), (.17, x + sx * .018), (.135, x + sx * .055), (.095, x + sx * .075), (1e-5, x + sx * .078)], m, 34, RX); [bolt(b, (x + sx * .012, math.cos(q) * (r - .035), math.sin(q) * (r - .035)), (sx, 0, 0), .013, m) for q in np.linspace(0, 6.283, 13)[:-1]]
        [b.lathe([(.040, x + sx * .020), (.040, x + sx * .034), (.030, x + sx * .034), (.030, x + sx * .022), (1e-5, x + sx * .0225)], 'black', 14, T(0, math.cos(q) * .205, math.sin(q) * .205) @ RX) for q in np.linspace(.26, 6.543, 7)[:-1]]
    b.lathe([(.15, -.11), (.15, .11)], m, 24, RX); g.part('sprocket', b, (0, 2.3, 0), shift=True); b = MB(); link3(b); g.part('link', b, (0, 3.2, 0), shift=True); g.views = [((2.8, 1.0, .8), (0, 1.3, 0), 46, (1500, 700)), ((.6, 3.8, .45), (0, 3.2, 0), 60, (900, 600))]; g.finish(tp=0)
def top_stug():
    """The gun with its rounded shield, the two lids, and the machine gun behind its plate on the roof."""
    m = 'tfi44'; g = Gun('stug_top', 2048, S); L = lambda h: h - .71; o = (.06, .80, L(1.50)); RT = L(1.885); Q = T(*o); P = lambda x, y, z: tuple(Q @ V((x, y, z)))
    b = MB(); b.box(P(0, .24, .02), (.58, .12, .56), m, ch=.02); g.part('turret', b, o)
    b = MB(); el = lambda w, h, n=22: [(math.cos(a) * w * abs(math.cos(a)) ** -.18 if abs(math.cos(a)) > .02 else 0, math.sin(a) * h * abs(math.sin(a)) ** -.12 if abs(math.sin(a)) > .02 else 0) for a in np.linspace(0, 6.2832, n + 1)[:-1]]
    b.loft([[(x, y, z + dz) for x, z in el(w, h)] for y, w, h, dz in ((.22, .285, .275, .01), (.40, .300, .285, .01), (.58, .285, .270, .005), (.74, .240, .235, 0), (.86, .190, .190, 0), (.95, .145, .145, 0), (1.02, .118, .118, 0), (1.05, .100, .100, 0), (1.05, .05, .05, 0))][::-1], 'castfi44', True, M=Q); [b.tube(curve([P(x - .03, .52, .27), P(x - .025, .52, .325), P(x + .025, .52, .325), P(x + .03, .52, .27)], 3), .011, 'castfi44', 7) for x in (0,)]; [bolt(b, P(sx * .285, y, .09), (sx, 0, .2), .015, m) for sx in (-1, 1) for y in (.34, .50)]; b.lathe([(.024, .985), (.024, 1.0), (1e-5, .99)], 'black', 12, Q @ T(-.105, -.12, .10), True, 'Y'); g.part('gun', b, o, parent='turret')
    b = MB(); b.lathe([(1e-5, .95), (.080, .95), (.080, 1.20), (.072, 1.215), (.066, 1.9), (.056, 2.86), (.056, 2.90), (.064, 2.91), (.064, 2.96), (.092, 2.975), (.096, 3.0), (.096, 3.05), (.070, 3.062), (.056, 3.075), (.056, 3.135), (.074, 3.150), (.100, 3.165), (.100, 3.225), (.088, 3.24), (.046, 3.24), (.0385, 3.235), (.0385, 2.95), (1e-5, 2.95)], m, 28, Q, True, 'Y')
    for sx in (-1, 1): b.box(P(sx * .079, 3.105, 0), (.030, .090, .090), 'black', ch=.004)  # openings of the muzzle brake
    g.part('barrel', b, o, parent='gun')
    cx, cy = -.50, -.38; ring = lambda r, z, k=30: [(cx + math.sin(a) * r, cy + math.cos(a) * r, z) for a in np.linspace(0, 6.2832, k + 1)[:-1]]; b = MB(); b.loft([ring(.285, RT + .222), ring(.285, RT + .242), ring(.268, RT + .250)], m, False); handle(b, (cx + .12, cy, RT + .250), (0, 1, 0), (0, 0, 1), m, .14, .04, .009); [hinge(b, (cx - .30, cy + q, RT + .228), (0, 1, 0), m, .09, .016) for q in (-.10, .10)]; g.part('hatch_l', b, (cx - .30, cy, RT + .228))
    b = MB(); b.box((.50, -.42, RT + .028), (.51, .54, .020), m, ch=.006); [handle(b, (.40, -.42 + q, RT + .038), (1, 0, 0), (0, 0, 1), m, .12, .035, .008) for q in (-.13, .13)]; [hinge(b, (.765, -.42 + q, RT + .030), (0, 1, 0), m, .10, .015) for q in (-.17, .17)]; b.box((.50, -.42, RT + .0395), (.50, .006, .003), 'black'); g.part('hatch_r', b, (.765, -.42, RT + .030))
    # roof machine gun: Finnish tanks carried captured DTs. Turns around its post
    pm = (.46, .10, RT + .20); X = T(*pm); b = MB(); b.tube([(X @ V((0, 0, -.13)))[:], (X @ V((0, 0, -.02)))[:]], .024, 'iron', 12); b.box((X @ V((0, .02, -.01)))[:], (.07, .16, .05), 'iron', ch=.006)
    b.loft([[(X @ V((x, .20 + (.05 - z) * .18 + d, z)))[:] for x, z in ((-.30, -.17), (.30, -.17), (.30, .10), (.22, .22), (-.22, .22), (-.30, .10))] for d in (0, .012)], m, False); b.box((X @ V((0, .205, .055)))[:], (.10, .030, .13), 'black', (-10, 0, 0))
    b.box((X @ V((0, .02, .045)))[:], (.045, .30, .070), 'blued_old', ch=.006); b.lathe([(1e-5, -.022), (.095, -.022), (.100, -.016), (.100, .030), (.092, .036), (1e-5, .038)], 'blued_old', 26, X @ T(0, .03, .105)); b.lathe([(1e-5, .16), (.021, .16), (.021, .20), (.017, .21), (.0165, .56), (.024, .57), (.024, .60), (.010, .60), (1e-5, .58)], 'blued_old', 14, X @ T(0, 0, .045), True, 'Y'); b.tube([(X @ V((0, -.13, .045)))[:], (X @ V((0, -.30, .035)))[:]], .010, 'steel', 8); b.tube([(X @ V((0, -.30, .10)))[:], (X @ V((0, -.32, -.06)))[:]], .011, 'steel', 8); b.tube([(X @ V((0, -.09, .02)))[:], (X @ V((0, -.12, -.08)))[:]], .016, 'wood_dark', 10); g.part('mg', b, pm)
    g.mark('muzzle', P(0, 3.25, 0), parent='barrel'); g.mark('coax', (pm[0], pm[1] + .61, pm[2] + .045), parent='mg'); g.mark('hatch', (cx, cy, RT + .3)); g.views = [((3.6, 5.6, 2.4), (.1, 1.9, .9), 48, (1400, 800)), ((-2.2, -2.4, 2.4), (.2, .3, 1.1), 44, (1400, 800)), ((1.7, 1.2, 1.9), (.46, .15, 1.35), 42, (1200, 800))]; g.finish(tp=0)
if __name__ == '__main__': import random; {'gear_t34': gear_t34, 't34': t34, 't34_top': top_t34, 'gear_stug': gear_stug, 'stug': stug, 'stug_top': top_stug}[sys.argv[sys.argv.index('--') + 1]]()
