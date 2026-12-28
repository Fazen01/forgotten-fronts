"""Tanks of the desert war, autumn 1942: Crusader III, Valentine, Sherman, Panzer III and Panzer IV. Run: blender -b --factory-startup -P tools/blender/tanks42.py -- name [fast]
Every tank has three models: <name> (hull), <name>_top (turret and gun) and gear_<name> (all that rolls). Origin = centre of the physics body, forward is +y.
h = height above the ground, L(h) = that height as z. Run decals42.py first: it draws the signs."""
import sys, os, random; sys.path.insert(0, os.path.dirname(__file__))
from tanks44 import *
S = 9.0; HULL, SMALL = 1536, 1024
SAND = dict(mudc=((.215, .160, .095), (.40, .31, .19)), dustc=(.42, .33, .205))
def coat(c, camo=(), low=None, **k): return dict(k='tank', c=c, r=.68, w=.62, ww=0, snow=.32, dust=1, camo=camo, **SAND, **({'low': low} if low is not None else {}), **k)
STONE, OLIVE, BROWN, GELB, GRAU = (.43, .325, .175), (.075, .080, .040), (.155, .090, .048), (.255, .165, .078), (.140, .128, .085)
PAINT.update({
    'crusader': coat(STONE, ((.082, .086, .046),)), 'crusader_t': coat(STONE, ((.082, .086, .046),), 0, decal='sq_tri', dy=.24, dz=.90, dw=.46, dh=.46), 'crusader_f': coat(STONE, ((.082, .086, .046),), decal='flash42', dy=2.05, dz=.03, dw=.36, dh=.36),
    'valentine': coat((.455, .350, .195)), 'valentine_t': coat((.455, .350, .195), (), 0, decal='sq_ring', dy=.02, dz=1.10, dw=.40, dh=.40), 'valentine_f': coat((.455, .350, .195), decal='flash42', dy=1.90, dz=.18, dw=.34, dh=.34),
    'sherman': coat((.40, .295, .155), ((.120, .095, .052), (.070, .078, .042))), 'sherman_t': coat((.40, .295, .155), ((.120, .095, .052), (.070, .078, .042)), 0, decal='sq_square', dy=-.42, dz=1.44, dw=.42, dh=.42),
    'panzer3': coat(GELB), 'panzer3_t': coat(GELB, (), 0, decal='dak_312', dy=.12, dz=1.13, dw=.62, dh=.31), 'panzer3_x': coat(GELB, decal='cross42', dy=-.28, dz=.60, dw=.27, dh=.27),
    'panzer4': coat((.235, .150, .072), (GRAU,)), 'panzer4_t': coat((.235, .150, .072), (GRAU,), 0, decal='dak_431', dy=.02, dz=1.30, dw=.62, dh=.31), 'panzer4_x': coat((.235, .150, .072), (GRAU,), decal='cross42', dy=-.55, dz=.78, dw=.28, dh=.28),
    'gear_uk': coat(STONE, (), .50), 'gear_us': coat((.36, .27, .145), (), .50), 'gear_de': coat((.225, .148, .072), (), .52), 'track42': dict(PAINT['track44'], c=(.115, .098, .080), low=.45, **SAND), 'tyre42': dict(PAINT['tyre44'], c=(.024, .023, .022), low=.46, **SAND),
    'cast_uk': dict(k='paint', c=STONE, r=.74, w=.4, cast=1), 'cast_us': dict(k='paint', c=(.36, .265, .14), r=.74, w=.4, cast=1), 'cast_de': dict(k='paint', c=GELB, r=.74, w=.4, cast=1), 'canvas42': dict(PAINT['canvas'], c=(.30, .245, .150)), 'net42': dict(k='cloth', c=(.13, .125, .065), r=.97, s=95, w=.1), 'can_uk': dict(k='paint', c=(.36, .27, .14), r=.6, w=.9), 'can_de': dict(k='paint', c=(.165, .135, .075), r=.6, w=.9)})
PI = math.pi
def rr(w, yf, yb, r, n=5, wf=None):
    """Rounded box seen from above, counter-clockwise: half width w (wf at the front), from yb to yf, corner radius r."""
    wf = w if wf is None else wf; o = []
    for cx, cy, a0 in ((wf - r, yf - r, 0), (-(wf - r), yf - r, PI / 2), (-(w - r), yb + r, PI), (w - r, yb + r, PI * 1.5)): o += [(cx + math.cos(a0 + PI / 2 * i / (n - 1)) * r, cy + math.sin(a0 + PI / 2 * i / (n - 1)) * r) for i in range(n)]
    return o
def lp(a, b, t): return [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in zip(a, b)]
def sx2(half): return half + [(-x, y) for x, y in half[::-1]]  # outline from its right half, front to back
def ccw(P): return P if sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) > 0 else P[::-1]
def shell(b, rows, mat, smooth=False, M=None): b.loft([ringz(ccw(p), z) for p, z in rows], mat, smooth, True, M)
def lie(b, p0, p1, r, mat='canvas42', n=5, seed=0, straps=(.25, .75), M=None):
    """Rolled canvas or blankets lying from p0 to p1, held by straps."""
    p0, p1 = V(p0), V(p1); q = random.Random(seed); ax = (p1 - p0).normalized(); pts = [p0.lerp(p1, i / (n - 1)) + V((0, 0, q.uniform(-.012, .012))) for i in range(n)]; b.tube([p[:] for p in pts], [r * q.uniform(.9, 1.06) for _ in pts], mat, 14, M=M)
    for t in straps: Z = Matrix.Translation(p0.lerp(p1, t)) @ ax.to_track_quat('Z', 'Y').to_matrix().to_4x4(); b.lathe([(r * 1.03, -.016), (r * 1.09, -.014), (r * 1.09, .014), (r * 1.03, .016)], 'leather_dk', 16, (M or I_) @ Z)
I_ = Matrix.Identity(4)
def jerry(b, M, mat='can_de'):
    """Fuel can, 47 cm high, standing on the origin of M with its narrow side along x."""
    b.loft([[(x * k, y * k, z) for x, y in rr(.083, .173, -.173, .03, 3)] for k, z in ((.93, 0), (1, .012), (1, .40), (.96, .425), (.90, .432))], mat, False, M=M)
    for sx in (-1, 1):
        for d in ((-.115, .07, .115, .35), (-.115, .35, .115, .07)): b.tube([(sx * .083, d[0], d[1]), (sx * .083, d[2], d[3])], .008, mat, 5, M=M)
    for x in (-.045, 0, .045): b.tube([(x, -.09, .425), (x, -.075, .470), (x, .055, .470), (x, .075, .425)], .0085, mat, 6, M=M)
    b.lathe([(.032, 0), (.032, .028), (1e-5, .032)], mat, 12, M @ T(0, .125, .424, -28))
def flimsy(b, M, mat='can_uk'): b.box((0, 0, .165), (.235, .235, .33), mat, ch=.006, M=M); b.tube([(-.07, 0, .33), (-.06, 0, .365), (.06, 0, .365), (.07, 0, .33)], .006, 'iron', 6, M=M); [b.box((0, 0, z), (.240, .240, .010), mat, M=M) for z in (.09, .24)]
def boxy(b, c, d, mat, lid=True, r=(0, 0, 0)):
    """Tool or stowage box with a lid, hinges and a clasp."""
    b.box(c, d, mat, r, ch=.010)
    if lid: x, y, z = c; a, e, h = d; b.box((x, y, z + h / 2 - .012), (a + .014, e + .014, .036), mat, r, ch=.006); long = a > e; [b.box((x + (q * a if long else 0), y + (0 if long else q * e), z + h / 2 - .014), (.03 if long else a + .03, e + .03 if long else .03, .05), 'iron', r, ch=.004) for q in (-.28, .28)]
def fender(b, m, prof, x, w, t=.010, lip=.045, ribs=()):
    """Track guard from its side outline (y, z), front to back."""
    n = len(prof); up = [V((0, *p)) for p in prof]; low = []
    for i in range(n): d = (up[min(i + 1, n - 1)] - up[max(i - 1, 0)]).normalized(); low.append(((up[i] + V((0, d.z, -d.y)) * -t).y, (up[i] + V((0, -d.z, d.y)) * t).z))
    b.prism(prof + low[::-1], w, m, T(x, 0, 0)); s_ = 1 if x > 0 else -1
    for (y0, z0), (y1, z1) in zip(prof, prof[1:]): o = x + s_ * w / 2; b.loft([[(o - .004, y, z), (o + .004, y, z), (o + .004, y, z - lip), (o - .004, y, z - lip)] for y, z in ((y0, z0), (y1, z1))], m, False)
    for y in ribs: z = float(np.interp(-y, [-p[0] for p in prof], [p[1] for p in prof])); b.box((x, y, z + .006), (w * .96, .030, .012), m, ch=.003)
def skirt(b, m, pts, x, t=.010, seams=(), z0=0, z1=0):
    """Thin side plate from its outline (y, z), with seams and bolts."""
    s_ = 1 if x > 0 else -1; b.prism(pts, t, m, T(x, 0, 0))
    for y in seams: b.box((x + s_ * .007, y, (z0 + z1) / 2), (.008, .060, z1 - z0 - .02), m, ch=.002); [bolt(b, (x + s_ * .010, y + d, z), (s_, 0, 0), .010, m) for d in (-.018, .018) for z in np.linspace(z0 + .05, z1 - .05, 3)]
def visor(b, M, w=.20, h=.075, m='cast_uk', slit=.7): b.box((0, 0, .012), (w, h, .030), m, ch=.010, M=M); b.box((0, 0, .0275), (w * slit, .012, .003), 'black', M=M)
def face(p, n, up=(0, 0, 1)):
    """Frame on a plate: z out of it, y up along it, x to its right as seen from outside mirrored."""
    n = V(n).normalized(); y = (V(up) - n * n.dot(V(up))).normalized(); x = y.cross(n); return Matrix(((x.x, y.x, n.x, p[0]), (x.y, y.y, n.y, p[1]), (x.z, y.z, n.z, p[2]), (0, 0, 0, 1)))
def twin(b, P, cx, cy, w, l, z, m, g, names=('hatch_l', 'hatch_r'), parent='turret', thick=.022, round_=0):
    """Two lids over one opening that fold out to both sides: P puts points of the turret into the world."""
    for sx, nm in ((-1, names[0]), (1, names[1])):
        c = MB()
        if round_: q = [(math.cos(a) * round_ * sx * 1 + .003 * sx, math.sin(a) * round_) for a in np.linspace(-PI / 2, PI / 2, 13)]; shell(c, [([P(cx + x, cy + y, 0)[:2] for x, y in q], P(0, 0, z)[2]), ([P(cx + x, cy + y, 0)[:2] for x, y in q], P(0, 0, z + thick)[2]), ([P(cx + x * .95, cy + y * .95, 0)[:2] for x, y in q], P(0, 0, z + thick + .008)[2])], m); e = round_
        else: c.box(P(cx + sx * w / 2, cy, z + thick / 2), (w - .008, l, thick), m, ch=.006); e = w
        hinge(c, P(cx + sx * (e + .006), cy - l * .28, z + .012), (0, 1, 0), m, .10, .014); hinge(c, P(cx + sx * (e + .006), cy + l * .28, z + .012), (0, 1, 0), m, .10, .014); handle(c, P(cx + sx * e * .34, cy, z + thick + (.008 if round_ else 0)), (0, 1, 0), (0, 0, 1), m, .13, .035, .008); g.part(nm, c, P(cx + sx * (e + .006), cy, z + .010), parent=parent)
def tubeX(b, pts, r, mat, seg=8): b.tube(pts, r, mat, seg)
# ------------------------------------------------------------------ running gear, shared shapes
def disc(b, r, x0, x1, tire, hub, m, side, seg=36, holes=0, ribs=0, dish=.03, tyre='tyre42', bolts=8):
    """One wheel disc between x0 and x1 with a rubber tyre; side = which way it bulges."""
    a, c = min(x0, x1), max(x0, x1); s_ = side; o = c if s_ > 0 else a
    b.lathe([(r - tire, a), (r - .006, a), (r, a + .008), (r, c - .008), (r - .006, c), (r - tire, c)], tyre, seg, RX)
    b.lathe([(r - tire + .001, a), (r - tire + .001, c)], m, seg, RX); b.lathe([(r - tire, o - s_ * .002), (r - tire - .014, o - s_ * .002), (r - tire - .022, o - s_ * dish), ((r - tire) * .62, o - s_ * dish * 1.5), (hub * 1.55, o - s_ * dish * .9), (hub * 1.35, o - s_ * .004), (hub * 1.05, o + s_ * .012), (hub, o + s_ * .030), (hub * .6, o + s_ * .036), (1e-5, o + s_ * .036)], m, seg, RX); i_ = a if s_ > 0 else c; b.lathe([(r - tire, i_), (r - tire - .02, i_ + s_ * .02), (hub, i_ + s_ * .025)], m, seg, RX)
    for i in range(bolts): q = 2 * PI * i / bolts; bolt(b, (o + s_ * .006, math.cos(q) * hub * 1.2, math.sin(q) * hub * 1.2), (s_, 0, 0), .0095, m)
    for i in range(holes): q = 2 * PI * (i + .5) / holes; R_ = (r - tire + hub * 1.4) / 2; b.lathe([(.034, 0), (1e-5, .0008)], 'black', 14, aim((o - s_ * dish * 1.32, math.cos(q) * R_, math.sin(q) * R_), (s_, 0, 0))); b.lathe([(.034, -.004), (.041, .001), (.041, .004), (.034, .004)], m, 14, aim((o - s_ * dish * 1.4, math.cos(q) * R_, math.sin(q) * R_), (s_, 0, 0)))
    for i in range(ribs): q = 2 * PI * i / ribs; d = V((0, math.cos(q), math.sin(q))); e = V((0, -math.sin(q), math.cos(q))); b.loft([[(V((o + s_ * k, 0, 0)) + d * rr_ + e * u)[:] for u, k in ((-hw, -dish * 1.6), (hw, -dish * 1.6), (hw * .6, h), (-hw * .6, h))] for rr_, hw, h in ((hub * 1.3, .020, .000), ((r - tire) * .7, .015, -dish * .7), (r - tire - .018, .013, -.006))], m, False)
def toothed(b, x, r, nt, m, side, tooth=.040, w=.020, holes=0, hub=.13, dish=.03):
    """Toothed ring on a dished disc."""
    pts = []
    for i in range(nt):
        a = 2 * PI * i / nt
        for q, k in ((-.30, r - .014), (-.12, r + tooth), (.12, r + tooth), (.30, r - .014)): t = a + q * 2 * PI / nt; pts.append((math.cos(t) * k, math.sin(t) * k))
    b.prism(pts, w, m, T(x, 0, 0)); s_ = side; b.lathe([(r - .045, x - .010), (r - .045, x + s_ * .022), ((r + hub) / 2, x + s_ * dish), (hub * 1.25, x + s_ * dish * .6), (hub, x + s_ * (dish + .025)), (hub * .7, x + s_ * (dish + .045)), (1e-5, x + s_ * (dish + .047))], m, 32, RX)
    [bolt(b, (x + s_ * .012, math.cos(q) * (r - .030), math.sin(q) * (r - .030)), (s_, 0, 0), .012, m) for q in np.linspace(0, 2 * PI, 13)[:-1]]
    for q in np.linspace(.26, 2 * PI + .26, holes + 1)[:-1]: R_ = (r + hub) / 2 + .01; b.lathe([(.036, x + s_ * (dish + .002)), (1e-5, x + s_ * (dish + .003))], 'black', 14, T(0, math.cos(q) * R_, math.sin(q) * R_) @ RX)
def spoked(b, x, r, m, side, n=8, w=.05, hub=.08, tire=0):
    b.lathe([(r - .040, x - w / 2), (r - .005, x - w / 2), (r, x - w / 2 + .008), (r, x + w / 2 - .008), (r - .005, x + w / 2), (r - .040, x + w / 2), (r - .040, x - w / 2)], 'tyre42' if tire else m, 34, RX); b.lathe([(hub, x - .02), (hub, x + side * .045), (hub * .6, x + side * .065), (1e-5, x + side * .065)], m, 22, RX)
    for i in range(n): t = i * 2 * PI / n; d = V((0, math.cos(t), math.sin(t))); e = V((0, -math.sin(t), math.cos(t))); b.loft([[(V((x + q, 0, 0)) + d * k + e * u)[:] for u, q in ((-hw, -.014), (hw, -.014), (hw, .014), (-hw, .014))] for k, hw in ((hub * .8, .040), (r * .5, .022), (r - .035, .034))], m, False)
def plate42(b, w, p, horns, M=None, ribs=(-.3, .3), mat='track42', thick=.018, rubber=False, pins=5):
    """Track plate, inner side up: w wide, pitch p, guide horns at the given x."""
    M = M or I_; b.box((0, 0, 0), (w, p * .80, thick), 'tyre42' if rubber else mat, ch=.004, M=M)
    if rubber: b.box((0, 0, -.018), (w * .98, p * .74, .024), 'tyre42', ch=.006, M=M); [b.box((s_ * (w / 2 + .006), 0, 0), (.020, p * 1.02, .034), mat, ch=.004, M=M) for s_ in (-1, 1)]
    else: b.box((0, .010, -.016), (w * .98, .018, .026), mat, ch=.004, M=M); [b.box((w * q, 0, -.010), (.022, p * .78, .018), mat, ch=.003, M=M) for q in ribs]
    if not rubber:
        for yy, n0 in ((p / 2, pins), (-p / 2, pins - 1)): g_ = w / (2 * pins - 1); [b.tube([(x - g_ * .46, yy, 0), (x + g_ * .46, yy, 0)], .0125, mat, 7, M=M) for x in [(i - (n0 - 1) / 2) * g_ * 2 for i in range(n0)]]
    for x0 in horns: b.loft([[(x0 + x * a, y * c, z) for x, y in ((-.020, -.032), (.020, -.032), (.020, .032), (-.020, .032))] for z, a, c in ((.004, 1, 1), (.050, .75, .8), (.080, .40, .35))], mat, False, M=M)
GV = [((4.4, 1.2, 1.0), (0, 1.1, 0), 46, (1500, 700)), ((.7, 4.0, .5), (0, 3.2, 0), 56, (900, 600))]
# ------------------------------------------------------------------ Crusader III
CR = .854
def crusader():
    m, mf = 'crusader', 'crusader_f'; g = Gun('crusader', HULL, S); b = MB(); L = lambda h: h - CR; W = .985; DK = 1.24
    b.prism([(1.42, L(DK)), (2.72, L(.98)), (2.86, L(.88)), (2.86, L(.76)), (2.42, L(.46)), (2.25, L(.42)), (-2.30, L(.42)), (-2.72, L(.62)), (-2.80, L(.80)), (-2.74, L(1.05)), (-2.50, L(1.14)), (-1.0, L(DK))], W * 2, m, ch=.008)
    gn = V((0, .196, .981)); G_ = lambda x, y, out=0: V((x, y, L(DK) - (y - 1.42) * .2)) + gn * out
    for sx in (-1, 1): weld(b, [G_(sx * W, 1.45)[:], G_(sx * W, 2.70)[:]], m, .009); rivets(b, (sx * (W + .001), 2.0, L(.52)), (sx * (W + .001), -2.2, L(.52)), (sx, 0, 0), .15, .012, m); [bolt(b, G_(sx * .90, y, .001)[:], gn, .015, m) for y in np.linspace(1.55, 2.62, 7)]
    [bolt(b, G_(x, 2.62, .001)[:], gn, .015, m) for x in np.linspace(-.72, .72, 7)]; b.box((0, 2.87, L(.82)), (1.80, .035, .13), m, ch=.008); [bolt(b, (x, 2.888, L(.82)), (0, 1, 0), .015, m) for x in np.linspace(-.82, .82, 9)]
    for sx in (-1, 1):  # towing eyes, brake lids on the glacis
        b.prism([(0, -.06), (.12, -.05), (.16, 0), (.12, .05), (0, .06)], .035, m, T(sx * .62, 2.80, L(.70)), ch=.004); b.tube(curve([(sx * .62 - .05, 2.93, L(.70)), (sx * .62 - .045, 3.01, L(.66)), (sx * .62 + .045, 3.01, L(.66)), (sx * .62 + .05, 2.93, L(.70))], 4), .013, 'iron', 7)
        plate(b, [G_(sx * .50 + ex * .21, y, .016)[:] for ex, y in ((-1, 2.02), (1, 2.02), (1, 2.44), (-1, 2.44))], .016, m); [hinge(b, G_(sx * .50 + q, 2.00, .018)[:], (1, 0, 0), m, .10, .014) for q in (-.12, .12)]; handle(b, G_(sx * .50, 2.36, .016)[:], (1, 0, 0), gn, m, .13, .035)
        b.prism([(0, -.05), (-.12, -.045), (-.15, 0), (-.12, .045), (0, .05)], .035, m, T(sx * .66, -2.76, L(.70)), ch=.004)
    # driver's armoured box on the right, flat plate where the little turret used to be on the left
    X = .43; b.loft([[(X + sx * w, y, z) for sx, y in ((-1, .98), (1, .98), (1, yf), (-1, yf))] for w, yf, z in ((.37, 1.62, L(DK - .04)), (.35, 1.56, L(1.47)), (.335, 1.545, L(1.485)))], m, False); F = face((X, 1.590, L(1.36)), (0, 1, .16)); b.box((0, 0, .012), (.40, .19, .024), m, ch=.006, M=F); visor(b, F @ T(0, .01, .022), .24, .080); [hinge(b, tuple(F @ V((q, .105, .012))), (1, 0, 0), m, .11, .014) for q in (-.12, .12)]
    for sx in (-1, 1): weld(b, [(X + sx * .36, 1.60, L(DK)), (X + sx * .345, 1.555, L(1.475))], m, .007); visor(b, face((X + sx * .362, 1.36, L(1.38)), (sx, 0, .06)), .13, .055)
    for q in (-.165, .165): b.box((X + q, 1.24, L(1.497)), (.30, .42, .022), m, ch=.006); [hinge(b, (X + q * 1.98, 1.24 + d, L(1.500)), (0, 1, 0), m, .09, .014) for d in (-.12, .12)]; handle(b, (X + q * .5, 1.24, L(1.508)), (0, 1, 0), (0, 0, 1), m, .12, .03)
    b.lathe([(.33, 0), (.33, .018), (.30, .026), (1e-5, .026)], m, 40, T(-.46, 1.36, L(DK) - .008) @ Matrix.Rotation(-.0, 4, 'X')); [bolt(b, (-.46 + math.cos(a) * .30, 1.36 + math.sin(a) * .30, L(DK) + .016), (0, 0, 1), .013, m) for a in np.linspace(0, 6.283, 13)[:-1]]
    lie(b, (-.80, 1.02, L(DK) + .085), (-.18, 1.04, L(DK) + .085), .085, seed=3)
    # track guards with rounded noses, skirts that hide the upper track, squadron flash
    for sx in (-1, 1):
        prof = [(3.02, L(.62)), (3.01, L(.76)), (2.94, L(.90)), (2.80, L(1.01)), (2.60, L(1.065)), (2.3, L(1.075)), (-2.45, L(1.075)), (-2.70, L(1.03)), (-2.86, L(.92)), (-2.92, L(.78))]; fender(b, m, prof, sx * 1.165, .345, ribs=(2.3, 1.4, .5, -.4, -1.3, -2.2))
        skirt(b, mf, [(2.80, L(.70)), (2.95, L(.86)), (2.80, L(1.00)), (2.58, L(1.06)), (-2.45, L(1.06)), (-2.80, L(.95)), (-2.62, L(.80)), (-2.3, L(.755)), (2.2, L(.755))], sx * 1.332, .008, (1.55, .45, -.65, -1.75), L(.77), L(1.05))
        [b.lathe([(.11, 0), (.11, .04), (.08, .06), (.07, .10), (1e-5, .10)], m, 18, T(sx * W, y, L(.445)) @ sideM(sx)) for y in (1.74, .87, .0, -.87, -1.74)]; b.lathe([(.19, 0), (.19, .04), (.13, .06), (1e-5, .07)], m, 24, T(sx * W, 2.42, L(.66)) @ sideM(sx)); b.lathe([(.27, 0), (.27, .05), (.21, .08), (.14, .10), (1e-5, .10)], m, 26, T(sx * W, -2.44, L(.68)) @ sideM(sx))
        lamp(b, sx * 1.16, 2.86, L(1.13), m, .070); b.box((sx * 1.16, 2.82, L(1.03)), (.05, .05, .09), m, ch=.006)
    # boxes, tools and water on the guards
    z = L(1.075); boxy(b, (-1.165, .92, z + .135), (.30, 1.05, .26), m); boxy(b, (1.165, .55, z + .12), (.30, .72, .23), m); shovel(b, 1.16, 1.42, z + .035); [flimsy(b, T(-1.165, y, z, 0, 0, r_)) for y, r_ in ((-.02, 3), (-.29, -2))]; [flimsy(b, T(1.165, y, z, 0, 0, r_)) for y, r_ in ((-.02, 2), (-.28, -3), (-.54, 4))]; cable(b, [(-.80, 1.75, L(1.20)), (-.86, 2.2, L(1.11)), (-.55, 2.56, L(1.04)), (.1, 2.60, L(1.03)), (.5, 2.55, L(1.04)), (.86, 2.2, L(1.11)), (.88, 1.75, L(1.20))], .013); lie(b, (1.17, -.72, z + .10), (1.17, -1.42, z + .10), .098, 'net42', seed=5)
    # engine deck: long raised lids, air boxes, grilles, silencers, spare fuel drum on the tail
    b.loft([[(sx * w, y, z) for sx, y in ((-1, y0), (1, y0), (1, y1), (-1, y1))] for w, y0, y1, z in ((.86, -2.42, -.86, L(1.10)), (.86, -2.42, -.86, L(DK + .02)), (.80, -2.32, -.92, L(DK + .10)))], m, False)
    for sx in (-1, 1):
        for y0, y1 in ((-1.55, -.97), (-2.24, -1.62)): ym = (y0 + y1) / 2; b.box((sx * .40, ym, L(DK + .112)), (.72, y1 - y0, .028), m, ch=.008); [hinge(b, (sx * .765, ym + q, L(DK + .125)), (0, 1, 0), m, .10, .015) for q in (-.18, .18)]; handle(b, (sx * .12, ym, L(DK + .126)), (0, 1, 0), (0, 0, 1), m, .14, .04, .009); [b.box((sx * (.30 + .12 * i), ym, L(DK + .130)), (.035, y1 - y0 - .14, .014), m, ch=.004) for i in range(3)]
        b.box((sx * 1.165, -1.92, L(1.075) + .155), (.31, .76, .31), m, ch=.03); [b.box((sx * 1.165, -1.92 + q, L(1.075) + .16), (.325, .035, .325), 'iron', ch=.01) for q in (-.24, .24)]; b.tube(curve([(sx * 1.05, -1.56, L(1.075) + .20), (sx * 1.00, -1.40, L(1.075) + .22), (sx * .86, -1.34, L(DK) + .02)], 4), .055, m, 12)
        b.lathe([(1e-5, 0), (.10, .005), (.105, .03), (.105, .52), (.09, .55), (1e-5, .555)], 'iron', 20, T(sx * .20, -2.63, L(1.02)) @ sideM(sx)); b.tube([(sx * .72, -2.66, L(1.02)), (sx * .80, -2.72, L(1.00)), (sx * .82, -2.86, L(.97))], .034, 'iron', 12)
    louvres(b, -.80, .80, -2.70, -2.46, L(1.165), 5, m); b.lathe([(1e-5, -.72), (.17, -.715), (.195, -.69), (.20, -.66), (.20, .66), (.195, .69), (.17, .715), (1e-5, .72)], m, 28, T(0, -2.98, L(.90)) @ RX); [b.lathe([(.201, -.022), (.209, -.020), (.209, .020), (.201, .022)], 'iron', 28, T(x, -2.98, L(.90)) @ RX) for x in (-.42, .42)]; [b.box((x, -2.82, L(.80)), (.05, .16, .06), 'iron', (20, 0, 0), ch=.006) for x in (-.42, .42)]; b.lathe([(.04, 0), (.04, .03), (1e-5, .034)], 'iron', 12, aim((.10, -3.02, L(1.095)), (0, -.2, 1)))
    b.lathe([(.80, L(DK) - .01), (.87, L(DK) - .01), (.87, L(DK) + .014), (.82, L(DK) + .020)], m, 48, T(0, .30, 0)); g.part('hull', b, sharp=28)
    g.mark('exhaust', (.82, -2.88, L(.98))); g.mark('engine', (0, -1.6, L(DK + .14))); g.mark('turret', (0, .30, L(DK) + .02)); g.mark('driver', (X, 1.62, L(1.38))); g.views = [((5.0, 5.8, 2.4), (0, .1, .05), 50, (1500, 900)), ((-4.4, -5.6, 3.0), (0, -.2, .1), 50, (1500, 900)), ((2.6, 5.0, 1.6), (.2, 1.8, .3), 44, (1300, 800))]; g.finish(tp=0)
def top_crusader():
    m, mt = 'crusader', 'crusader_t'; g = Gun('crusader_top', SMALL, S); L = lambda h: h - CR; o = (0, .30, L(1.26)); M = T(*o); P = lambda x, y, z: tuple(M @ V((x, y, z))); H = .74
    low = [(.42, .80), (.70, .40), (.70, -.42), (.44, -.86)]; mid = [(.52, 1.02), (1.04, .46), (1.04, -.46), (.66, -1.08)]; top = [(.44, .72), (.76, .30), (.76, -.40), (.50, -.86)]; O = lambda h: ccw(sx2(h)); b = MB(); b.lathe([(.80, -.012), (.85, -.012), (.85, .05), (.72, .05)], m, 48, M)
    shell(b, [(O(low), .03), (O(mid), .25), (O([(x * .995, y * .995) for x, y in mid]), .30), (O(top), H - .012), (O([(x * .985, y * .985) for x, y in top]), H)], mt, False, M)

    for sx in (-1, 1):  # welds, bolts, lifting eyes, pistol port
        for i in range(4): a, c = mid[i], top[i]; weld(b, [P(sx * a[0], a[1], .29), P(sx * c[0], c[1], H - .01)], m, .008)
        for i in range(3): a, c = mid[i], mid[i + 1]; [bolt(b, P(sx * (a[0] + (c[0] - a[0]) * t) * .985, (a[1] + (c[1] - a[1]) * t) * .985, .345), (sx * (a[1] - c[1]), (c[0] - a[0]), .5), .015, m) for t in ((.2, .5, .8) if i != 1 else (.1, .3, .5, .7, .9))]
        b.tube(curve([P(sx * .66, .26 - .05, H - .02), P(sx * .66, .26 - .045, H + .05), P(sx * .66, .26 + .045, H + .05), P(sx * .66, .26 + .05, H - .02)], 4), .012, m, 7)
    b.lathe([(.085, -.02), (.085, .012), (.055, .026), (.045, .05), (1e-5, .052)], 'cast_uk', 20, aim(P(-.905, -.36, .52), (-1, 0, .60)))
    boxy(b, P(0, -1.17, .40), (1.12, .30, .36), m); lie(b, P(-.52, -1.16, .66), P(.52, -1.18, .66), .085, seed=8); [b.box(P(sx * .5, -1.02, .30), (.05, .14, .05), 'iron', ch=.005) for sx in (-1, 1)]
    # roof: ventilator, sight heads, edge of the hatch, aerial, smoke tubes
    b.lathe([(.12, H - .01), (.12, H + .03), (.10, H + .055), (1e-5, H + .06)], 'cast_uk', 24, M @ T(.42, .30, 0)); b.lathe([(.075, H), (.075, H + .03), (.055, H + .05), (.055, H + .13), (.045, H + .15), (1e-5, H + .152)], 'cast_uk', 18, M @ T(-.36, .38, 0)); b.box(P(-.36, .433, H + .105), (.07, .008, .035), 'black')
    b.loft([[(P(ex * (.375 + q), -.26 + ey * (.30 + q), z)) for ex, ey in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, z in ((.030, H - .01), (.030, H + .022), (.008, H + .030))], m, False); b.box(P(0, -.26, H + .0155), (.74, .59, .010), 'black')
    b.lathe([(.04, H - .02), (.04, H + .05), (.018, H + .07), (.014, H + .13), (1e-5, H + .13)], m, 14, M @ T(-.60, -.55, 0)); b.tube([P(-.60, -.55, H + .1), P(-.61, -.59, H + .9), P(-.62, -.68, H + 1.9)], [.0085, .006, .004], 'iron', 6); [b.lathe([(1e-5, 0), (.048, .002), (.048, .20), (.040, .20), (.038, .02), (1e-5, .02)], m, 16, aim(P(.98, .28 + i * .12, .36), (.30, .75, .65))) for i in range(2)]
    pv = (0, .74, .44); b.box(P(0, .86, .44), (.74, .10, .42), m, (0, 0, 0), ch=.02); [bolt(b, P(sx * .33, .915, .44 + dz), (0, 1, 0), .017, m) for sx in (-1, 1) for dz in (-.15, -.05, .05, .15)]; g.part('turret', b, o, sharp=28)
    twin(b, P, 0, -.26, .37, .58, H + .030, m, g)
    Q = M @ T(*pv); b = MB(); arc = [(math.cos(a) * .285, math.sin(a) * .285) for a in np.linspace(-.92, .92, 13)]; b.loft([[(x, y * k, z * k) for y, z in arc + [(.10, .17), (.10, -.17)]] for x, k in ((-.265, .96), (-.255, 1), (.255, 1), (.265, .96))], 'cast_uk', False, M=Q); b.lathe([(.125, .22), (.125, .31), (.105, .345), (.092, .36), (.092, .52), (.080, .535), (1e-5, .535)], 'cast_uk', 26, Q, True, 'Y'); b.lathe([(.040, .22), (.040, .33), (.030, .335), (.018, .335), (.018, .46), (1e-5, .46)], 'blued_old', 14, Q @ T(-.175, 0, .02), True, 'Y'); b.lathe([(.030, .24), (.030, .305), (.018, .306), (1e-5, .29)], 'black', 14, Q @ T(.175, 0, .05), True, 'Y'); g.part('gun', b, P(*pv), parent='turret')
    b = MB(); b.lathe([(1e-5, .40), (.066, .40), (.066, .80), (.060, .82), (.056, 1.30), (.044, 2.10), (.044, 2.28), (.052, 2.29), (.052, 2.40), (.047, 2.41), (.030, 2.41), (.030, 2.2), (1e-5, 2.2)], m, 26, Q, True, 'Y'); g.part('barrel', b, P(*pv), parent='gun')
    g.mark('muzzle', P(0, pv[1] + 2.42, pv[2]), parent='barrel'); g.mark('coax', P(-.175, pv[1] + .47, pv[2] + .02), parent='gun'); g.mark('hatch', P(0, -.26, H + .1), parent='turret'); g.views = [((3.6, 4.0, 2.2), (0, .8, .7), 50, (1400, 800)), ((-3.0, -3.2, 2.6), (0, .2, .7), 48, (1400, 800)), ((-3.4, 1.4, 1.0), (0, .5, .75), 48, (1400, 700))]; g.finish(tp=0)
def gear_crusader():
    g = Gun('gear_crusader', SMALL, S); m = 'gear_uk'; r = .405; b = MB()
    for sx in (-1, 1): disc(b, r, sx * .035, sx * .125, .055, .085, m, sx, 42, holes=0, ribs=10, dish=.035)
    b.lathe([(.10, -.05), (.10, .05)], m, 20, RX); g.part('wheel', b)
    b = MB(); [disc(b, .115, sx * .03, sx * .10, .02, .035, m, sx, 22, dish=.012, bolts=0) for sx in (-1, 1)]; g.part('roller', b, (0, .65, 0), shift=True)
    b = MB(); [spoked(b, sx * .085, .300, m, sx, 9, .055) for sx in (-1, 1)]; b.lathe([(.06, -.09), (.06, .09)], m, 16, RX); g.part('idler', b, (0, 1.45, 0), shift=True)
    b = MB(); [toothed(b, sx * .095, .300, 22, m, sx, .036, holes=6) for sx in (-1, 1)]; b.lathe([(.13, -.10), (.13, .10)], m, 22, RX); g.part('sprocket', b, (0, 2.25, 0), shift=True)
    b = MB(); plate42(b, .27, .11, (0,), pins=4); g.part('link', b, (0, 3.2, 0), shift=True); g.views = GV; g.finish(tp=0)
# ------------------------------------------------------------------ Valentine
VA = .719
def valentine():
    m, mf = 'valentine', 'valentine_f'; g = Gun('valentine', HULL, S); b = MB(); L = lambda h: h - VA; W = .90; DK = 1.42
    b.prism([(1.34, L(1.10)), (2.36, L(.98)), (2.60, L(.86)), (2.60, L(.76)), (2.10, L(.44)), (-2.10, L(.44)), (-2.52, L(.62)), (-2.58, L(.80)), (-2.50, L(1.02)), (-1.05, L(1.30)), (-1.02, L(1.10))], W * 2, m, ch=.008)
    # fighting compartment: plates lean in a little; the side plates carry rows of big bolts
    b.loft([[(sx * w, y, z) for sx, y in ((-1, -1.06), (1, -1.06), (1, yf), (-1, yf))] for w, yf, z in ((.985, 1.40, L(1.00)), (.985, 1.40, L(1.09)), (.93, 1.30, L(DK - .010)), (.92, 1.29, L(DK)))], m, False)
    for sx in (-1, 1):
        n = V((sx, 0, .17)); [bolt(b, (sx * (.985 - .055 * t), y, L(1.09 + .33 * t)), n, .019, m) for y in np.linspace(-.96, 1.22, 9) for t in (.18, .82)]; weld(b, [(sx * .985, 1.40, L(1.09)), (sx * .93, 1.30, L(DK - .01))], m, .009); rivets(b, (sx * (W + .002), 2.0, L(.55)), (sx * (W + .002), -2.0, L(.55)), (sx, 0, 0), .16, .013, m)
    F = face((0, 1.352, L(1.255)), (0, 1, .30)); b.box((0, 0, .010), (.46, .24, .030), m, ch=.010, M=F); visor(b, F @ T(0, .035, .024), .30, .085); [bolt(b, tuple(F @ V((x, y, .008))), (0, 1, .3), .018, m) for x in (-.78, -.52, .52, .78) for y in (-.11, .11)]; [b.box(tuple(F @ V((sx * .40, .03, .010))), (.11, .05, .02), m, (0, 0, 0), ch=.008) or b.box(tuple(F @ V((sx * .40, .03, .021))), (.08, .004, .010), 'black') for sx in (-1, 1)]
    for sx in (-1, 1): b.loft([[(sx * .56 + x * k, 1.02 + y * k, z) for x, y in ((-.24, -.20), (.24, -.20), (.24, .20), (-.24, .20))] for k, z in ((1, L(DK) - .01), (1, L(DK) + .020), (.95, L(DK) + .028))], m, False); [hinge(b, (sx * .82, 1.02 + d, L(DK) + .018), (0, 1, 0), m, .10, .016) for d in (-.12, .12)]; handle(b, (sx * .42, 1.02, L(DK) + .028), (0, 1, 0), (0, 0, 1), m, .12, .03); b.lathe([(.05, L(DK)), (.05, L(DK) + .07), (.04, L(DK) + .09), (1e-5, L(DK) + .092)], m, 14, T(sx * .20, 1.10, 0)); b.box((sx * .20, 1.145, L(DK) + .058), (.05, .010, .028), 'black')
    # nose: brake lids, towing hooks, spare links across the front
    gn = V((0, .116, .993)); gz = lambda y: L(1.10) - (y - 1.34) * .1177
    for sx in (-1, 1): b.box((sx * .45, 1.90, gz(1.90) + .012), (.52, .46, .026), m, (-6.7, 0, 0), ch=.008); [hinge(b, (sx * .45 + q, 1.67, gz(1.67) + .026), (1, 0, 0), m, .12, .016) for q in (-.15, .15)]; [bolt(b, (sx * .45 + ex * .22, 1.90 + ey * .19, gz(1.9 + ey * .19) + .024), gn, .015, m) for ex in (-1, 1) for ey in (-1, 1)]; b.prism([(0, -.07), (.10, -.05), (.14, 0), (.10, .05), (0, .07)], .04, m, T(sx * .60, 2.57, L(.80)), ch=.004); b.prism([(0, -.06), (-.10, -.05), (-.14, 0), (-.10, .05), (0, .06)], .04, m, T(sx * .60, -2.54, L(.72)), ch=.004)
    [bolt(b, (x, 2.605, L(.81)), (0, 1, 0), .017, m) for x in np.linspace(-.80, .80, 9)]; ln = V((0, .52, -.854)); [b.box((x, 2.38, L(.605)), (.34, .15, .03), 'track42', (-32.6, 0, 0), ch=.006) for x in (-.36, 0, .36)]; b.box((0, 2.40, L(.590)), (1.16, .03, .02), 'iron', (-32.6, 0, 0))
    # track guards, short skirts, flash
    for sx in (-1, 1):
        prof = [(2.72, L(.62)), (2.72, L(.78)), (2.64, L(.93)), (2.48, L(1.02)), (2.25, L(1.045)), (-2.25, L(1.045)), (-2.52, L(1.0)), (-2.68, L(.88)), (-2.72, L(.74))]; fender(b, m, prof, sx * 1.105, .400, ribs=(2.2, 1.3, .4, -.5, -1.4, -2.2))
        skirt(b, mf, [(2.52, L(.86)), (2.56, L(.95)), (2.42, L(1.02)), (2.2, L(1.035)), (-2.2, L(1.035)), (-2.45, L(.98)), (-2.42, L(.86))], sx * 1.300, .008, (1.35, .30, -.75, -1.8), L(.87), L(1.03))
        for y in (1.18, -1.18): b.lathe([(.12, 0), (.12, .06), (.09, .08), (1e-5, .08)], m, 20, T(sx * W, y, L(.52)) @ sideM(sx))
        b.lathe([(.22, 0), (.22, .05), (.17, .08), (1e-5, .08)], m, 24, T(sx * W, -2.22, L(.63)) @ sideM(sx)); b.lathe([(.12, 0), (.12, .07), (1e-5, .08)], m, 20, T(sx * W, 2.24, L(.62)) @ sideM(sx)); [b.lathe([(.05, 0), (.05, .06), (1e-5, .06)], m, 12, T(sx * W, y, L(.86)) @ sideM(sx)) for y in (1.25, 0, -1.25)]
        lamp(b, sx * 1.12, 2.55, L(1.14), m, .065); b.box((sx * 1.12, 2.51, L(1.05)), (.05, .05, .08), m, ch=.006)
    z = L(1.045); boxy(b, (1.11, .78, z + .13), (.33, .92, .25), m); boxy(b, (-1.11, 1.15, z + .12), (.33, .62, .23), m); lie(b, (-1.12, .72, z + .105), (-1.12, -.08, z + .105), .10, seed=2); [flimsy(b, T(1.12, y, z, 0, 0, r_)) for y, r_ in ((.14, -3), (-.13, 2))]; shovel(b, 1.12, 1.86, z + .035); pick(b, -1.12, 1.95, z + .035)
    b.tube(curve([(-1.0, -.42, z + .16), (-1.12, -.50, z + .13), (-1.12, -.70, z + .12)], 4), .035, 'iron', 10); b.lathe([(1e-5, 0), (.10, .01), (.11, .04), (.11, 1.06), (.10, 1.09), (1e-5, 1.10)], 'iron', 20, aim((-1.12, -.66, z + .125), (0, -1, 0))); [b.lathe([(.111, -.016), (.119, -.014), (.119, .014), (.111, .016)], m, 20, T(-1.12, y, z + .125), True, 'Y') for y in (-.92, -1.50)]; b.tube(curve([(-1.12, -1.74, z + .125), (-1.12, -1.98, z + .125), (-1.14, -2.2, z + .10)], 4), .034, 'iron', 10)
    boxy(b, (1.11, -.92, z + .11), (.33, 1.10, .21), m); [jerry(b, T(1.10, y, z, 0, 0, 90), 'can_uk') for y in (-1.72, -1.94)]
    # sloping engine deck with louvred lids
    zd = lambda y: L(1.30) + (y + 1.05) * (.28 / 1.45); an = math.degrees(math.atan2(.28, 1.45)); dn = V((0, -.19, .98))
    for sx in (-1, 1): louvres(b, sx * .43 - .34, sx * .43 + .34, -1.80, -1.16, 0, 9, m, zd); b.box((sx * .43, -2.13, zd(-2.13) + .012), (.74, .50, .026), m, (an, 0, 0), ch=.008); [hinge(b, (sx * .43 + q, -1.87, zd(-1.87) + .026), (1, 0, 0), m, .12, .016) for q in (-.2, .2)]; handle(b, (sx * .43, -2.28, zd(-2.28) + .025), (1, 0, 0), dn, m, .16, .04, .009)
    lie(b, (-.80, -2.47, zd(-2.47) + .10), (.80, -2.47, zd(-2.47) + .10), .095, seed=6, straps=(.15, .5, .85)); b.box((0, -2.56, L(.80)), (1.5, .03, .24), m, (6, 0, 0), ch=.006)
    b.lathe([(.80, L(DK) - .01), (.86, L(DK) - .01), (.86, L(DK) + .016), (.82, L(DK) + .022)], m, 48, T(0, .16, 0)); g.part('hull', b, sharp=28)
    g.mark('exhaust', (-1.14, -2.22, z + .10)); g.mark('engine', (0, -1.6, L(1.30))); g.mark('turret', (0, .16, L(DK) + .02)); g.mark('driver', (0, 1.4, L(1.30))); g.views = [((4.6, 5.4, 2.4), (0, .1, .1), 50, (1500, 900)), ((-4.2, -5.2, 3.0), (0, -.2, .1), 50, (1500, 900)), ((2.4, 4.7, 1.6), (.1, 1.5, .3), 44, (1300, 800))]; g.finish(tp=0)
def top_valentine():
    m, mt = 'valentine', 'valentine_t'; g = Gun('valentine_top', SMALL, S); L = lambda h: h - VA; o = (0, .16, L(1.44)); M = T(*o); P = lambda x, y, z: tuple(M @ V((x, y, z))); H = .64; b = MB(); b.lathe([(.78, -.012), (.84, -.012), (.84, .035), (.72, .035)], m, 48, M)
    ol = lambda k=1.0, d=0: ccw([(x * k, (y - d) * k) for x, y in sx2([(.40, .90), (.62, .78), (.80, .50), (.84, .18), (.84, -.36), (.76, -.66), (.56, -.88), (.30, -.96)])])
    shell(b, [(ol(.97), .03), (ol(), .05), (ol(1.0), .30), (ol(.93), H - .012), (ol(.915), H)], mt, False, M)
    for sx in (-1, 1): [bolt(b, P(sx * x, y, z), (sx, dy, .1), .020, m) for x, y, dy in ((.835, .08, .12), (.84, -.08, 0), (.84, -.26, 0), (.80, -.52, -.3)) for z in (.10,)]; [bolt(b, P(sx * .80, y, .54), (sx, 0, .2), .020, m) for y in (.08, -.28)]; b.tube(curve([P(sx * .60, -.40, H - .02), P(sx * .60, -.395, H + .05), P(sx * .60, -.305, H + .05), P(sx * .60, -.30, H - .02)], 4), .012, m, 7)
    b.lathe([(.075, -.02), (.075, .012), (.05, .024), (.04, .045), (1e-5, .046)], 'cast_uk', 20, aim(P(-.83, .26, .36), (-1, .08, .15))); b.box(P(.836, .30, .40), (.03, .16, .07), m, (0, 0, -8), ch=.008); b.box(P(.853, .30, .402), (.004, .11, .012), 'black', (0, 0, -8))
    boxy(b, P(0, -1.06, .30), (.94, .26, .36), m); lie(b, P(-.44, -1.05, .56), P(.44, -1.06, .56), .080, 'net42', seed=4)
    b.lathe([(.11, H - .01), (.11, H + .03), (.09, H + .05), (1e-5, H + .055)], 'cast_uk', 24, M @ T(-.36, .30, 0)); b.lathe([(.070, H), (.070, H + .03), (.052, H + .05), (.052, H + .12), (.042, H + .14), (1e-5, H + .142)], 'cast_uk', 18, M @ T(.30, .38, 0)); b.box(P(.30, .43, H + .095), (.065, .008, .032), 'black')
    cz = .11; b.loft([[(P(ex * (.33 + q), -.20 + ey * (.30 + q), z)) for ex, ey in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, z in ((.055, H - .01), (.030, H + cz - .01), (.012, H + cz))], m, False); b.box(P(0, -.20, H + cz - .003), (.66, .60, .010), 'black'); [visor(b, face(P(sx * .375, -.20, H + .055), (sx, 0, .2)), .14, .045, m) for sx in (-1, 1)]; visor(b, face(P(0, .145, H + .055), (0, 1, .2)), .16, .045, m)
    b.lathe([(.04, H - .02), (.04, H + .05), (.018, H + .07), (.014, H + .13), (1e-5, H + .13)], m, 14, M @ T(-.45, -.62, 0)); b.tube([P(-.45, -.62, H + .1), P(-.46, -.66, H + .9), P(-.47, -.74, H + 1.8)], [.0085, .006, .004], 'iron', 6); [b.lathe([(1e-5, 0), (.046, .002), (.046, .19), (.038, .19), (.036, .02), (1e-5, .02)], m, 16, aim(P(.80, .52 + i * .11, .30), (.30, .78, .6))) for i in range(2)]
    pv = (0, .70, .33); b.loft([[P(x * k, y, .33 + z * k) for x, z in ((-.36, -.20), (.36, -.20), (.36, .20), (-.36, .20))] for k, y in ((1.05, .80), (1.0, .945), (.94, .955))], 'cast_uk', False); [bolt(b, P(sx * .31, .952, .33 + dz), (0, 1, 0), .017, m) for sx in (-1, 1) for dz in (-.14, 0, .14)]; g.part('turret', b, o, sharp=28)
    twin(b, P, 0, -.20, .33, .58, H + cz, m, g)
    Q = M @ T(*pv); b = MB(); arc = [(math.cos(a) * .315, math.sin(a) * .315) for a in np.linspace(-.52, .52, 9)]; b.loft([[(x, y * k, z * k) for y, z in arc + [(.12, .15), (.12, -.15)]] for x, k in ((-.250, .96), (-.240, 1), (.240, 1), (.250, .96))], 'cast_uk', False, M=Q); b.lathe([(.105, .24), (.105, .33), (.085, .36), (.070, .37), (.070, .50), (.060, .515), (1e-5, .515)], 'cast_uk', 24, Q, True, 'Y'); b.lathe([(.040, .24), (.040, .35), (.030, .355), (.018, .355), (.018, .50), (1e-5, .50)], 'blued_old', 14, Q @ T(-.165, 0, .02), True, 'Y'); b.lathe([(.028, .26), (.028, .325), (.018, .326), (1e-5, .30)], 'black', 14, Q @ T(.165, 0, .04), True, 'Y'); g.part('gun', b, P(*pv), parent='turret')
    b = MB(); b.lathe([(1e-5, .40), (.050, .40), (.050, .78), (.044, .80), (.040, 1.20), (.032, 1.82), (.032, 1.90), (.039, 1.91), (.039, 1.98), (.034, 1.99), (.021, 1.99), (.021, 1.8), (1e-5, 1.8)], m, 24, Q, True, 'Y'); g.part('barrel', b, P(*pv), parent='gun')
    g.mark('muzzle', P(0, pv[1] + 2.0, pv[2]), parent='barrel'); g.mark('coax', P(-.165, pv[1] + .51, pv[2] + .02), parent='gun'); g.mark('hatch', P(0, -.20, H + .2), parent='turret'); g.views = [((3.2, 3.6, 2.4), (0, .7, 1.0), 50, (1400, 800)), ((-2.8, -3.0, 2.7), (0, .1, 1.0), 48, (1400, 800)), ((-3.2, 1.3, 1.4), (0, .4, 1.05), 48, (1400, 700))]; g.finish(tp=0)
def gear_valentine():
    g = Gun('gear_valentine', SMALL, S); m = 'gear_uk'; r = .305; b = MB()
    for sx in (-1, 1): disc(b, r, sx * .035, sx * .125, .050, .075, m, sx, 36, holes=6, dish=.028)
    b.lathe([(.09, -.05), (.09, .05)], m, 18, RX); g.part('wheel', b)
    b = MB(); [disc(b, .135, sx * .03, sx * .105, .024, .040, m, sx, 22, dish=.012, bolts=0) for sx in (-1, 1)]; g.part('roller', b, (0, .65, 0), shift=True)
    b = MB(); [disc(b, .270, sx * .035, sx * .115, .030, .070, m, sx, 32, holes=8, dish=.030, tyre=m) for sx in (-1, 1)]; b.lathe([(.08, -.05), (.08, .05)], m, 16, RX); g.part('idler', b, (0, 1.35, 0), shift=True)
    b = MB(); [toothed(b, sx * .100, .285, 20, m, sx, .036, holes=8, hub=.11) for sx in (-1, 1)]; b.lathe([(.12, -.10), (.12, .10)], m, 22, RX); g.part('sprocket', b, (0, 2.1, 0), shift=True)
    # rocking beam with the big spring leg: front half drawn, the back one is the same piece turned round. y+ = towards the big wheel
    b = MB()
    for sx in (-1, 1): x = sx * .148; b.prism([(.62, -.16), (.68, -.10), (.60, -.03), (.16, .10), (-.12, .10), (-.52, -.06), (-.56, -.14), (-.48, -.20), (-.06, -.02), (.10, -.02)], .024, m, T(x, 0, 0), ch=.005); [b.lathe([(.045, 0), (.045, .02), (1e-5, .024)], m, 14, T(x, y, z) @ sideM(sx)) for y, z in ((0, .04), (.61, -.10), (-.50, -.13))]
    b.tube([(0, .02, .05), (0, .30, .19), (0, .44, .25)], [.030, .030, .030], 'steel', 12); b.tube([(0, .14, .11), (0, .42, .24)], .055, m, 14); [b.lathe([(.056, -.008), (.064, 0), (.056, .008)], m, 14, aim((0, .14 + i * .045, .11 + i * .0215), (0, .28, .134))) for i in range(6)]; b.tube([(-.15, .02, .04), (.15, .02, .04)], .055, m, 16); b.tube([(-.10, -.32, -.10), (.10, -.32, -.10)], .03, m, 10); g.part('bogie', b, (0, 2.95, 0), shift=True)
    b = MB(); plate42(b, .356, .112, (-.055, .055), pins=5); g.part('link', b, (0, 3.9, 0), shift=True); g.views = [((4.6, 1.4, 1.0), (0, 1.5, 0), 46, (1500, 700)), ((1.2, 4.3, .6), (0, 3.3, 0), 46, (900, 600))]; g.finish(tp=0)
# ------------------------------------------------------------------ Sherman II (M4A1 with its cast hull)
SH = .747
def sherman():
    m, c_ = 'sherman', 'cast_us'; g = Gun('sherman', HULL, S); b = MB(); L = lambda h: h - SH; W = .875
    # tub and the big bolted gearbox cover at the nose
    b.prism([(2.30, L(.44)), (2.30, L(1.10)), (-2.62, L(1.10)), (-2.62, L(.86)), (-2.42, L(.47)), (-2.30, L(.44))], W * 2, m, ch=.006)
    nose = [(2.22, L(.44)), (2.46, L(.46)), (2.68, L(.58)), (2.83, L(.76)), (2.87, L(.92)), (2.82, L(1.06)), (2.70, L(1.17)), (2.52, L(1.26)), (2.22, L(1.30))]; b.prism(nose, W * 2 + .02, c_, ch=.02, smooth=False)
    for x in (-.88, -.30, .30, .88): b.prism([(y + (.030 if 0 < i < 8 else 0) * math.cos(a), z + (.030 if 0 < i < 8 else 0) * math.sin(a)) for i, ((y, z), a) in enumerate(zip(nose, (-1.6, -1.1, -.75, -.4, 0, .5, .9, 1.2, 1.5)))], .055, c_, T(x, 0, 0), ch=.006)
    [bolt(b, (sx * x + d, y, z), n_, .016, m) for sx in (-1, 1) for x in (.30, .86) for d in (-.045, .045) for y, z, n_ in ((2.60, L(.52), (0, .7, -.7)), (2.78, L(.68), (0, .85, -.5)), (2.875, L(.86), (0, 1, 0)), (2.86, L(1.02), (0, 1, .3)), (2.74, L(1.155), (0, .7, .7)))]
    b.box((0, 2.50, L(1.285)), (1.78, .07, .05), m, (-20, 0, 0), ch=.01); [bolt(b, (x, 2.52, L(1.305)), (0, .35, .94), .016, m) for x in np.linspace(-.82, .82, 13)]
    for sx in (-1, 1): [b.prism([(0, -.06), (.10, -.045), (.13, 0), (.10, .045), (0, .06)], .035, c_, T(sx * .52 + d, 2.80, L(.68)), ch=.004) for d in (-.045, .045)]; b.tube([(sx * .52 - .075, 2.885, L(.68)), (sx * .52 + .075, 2.885, L(.68))], .018, 'iron', 8); b.prism([(0, -.06), (-.12, -.05), (-.15, 0), (-.12, .05), (0, .06)], .035, m, T(sx * .62, -2.60, L(.70)), ch=.004)
    # cast upper hull: soft all round, the front slopes, the sides stand over the tracks
    def ring(w, yf, yb, r, wf): return rr(w, yf, yb, r, 7, wf)
    rows = [(ring(1.27, 2.36, -2.74, .16, 1.24), L(1.075)), (ring(1.305, 2.42, -2.79, .20, 1.27), L(1.11)), (ring(1.310, 2.30, -2.80, .24, 1.26), L(1.24)), (ring(1.295, 2.10, -2.78, .28, 1.22), L(1.38)), (ring(1.255, 1.86, -2.72, .32, 1.14), L(1.52)), (ring(1.180, 1.60, -2.62, .36, 1.02), L(1.64)), (ring(1.075, 1.36, -2.52, .38, .90), L(1.715)), (ring(.93, 1.16, -2.40, .36, .78), L(1.752)), (ring(.70, .95, -2.20, .30, .60), L(1.765))]; shell(b, rows, m, True)
    gn = V((0, .80, .60))
    # drivers' hoods with their lids and glass blocks
    for sx in (-1, 1):
        x = sx * .52; H_ = lambda w, yf, yb, r: [(x + a, y) for a, y in rr(w, yf, yb, r, 6, w * .88)]; b.loft([ringz(H_(.34, 2.00, .98, .14), L(1.44)), ringz(H_(.325, 1.90, .98, .14), L(1.62)), ringz(H_(.295, 1.80, .99, .13), L(1.80)), ringz(H_(.255, 1.72, 1.0, .11), L(1.855)), ringz(H_(.18, 1.62, 1.05, .08), L(1.872))], c_, True)
        F = face((x, 1.868, L(1.685)), (0, .87, .46)); visor(b, F, .24, .085, c_); b.box(tuple(F @ V((0, .058, .012))), (.26, .02, .02), m); b.loft([ringz([(x + a, y - .0) for a, y in rr(.215, 1.50, 1.03, .09, 5)], z) for z in (L(1.855), L(1.888))] + [ringz([(x + a * .94, 1.265 + (y - 1.265) * .94) for a, y in rr(.215, 1.50, 1.03, .09, 5)], L(1.895))], m, False); hinge(b, (x + sx * .205, 1.26, L(1.885)), (0, 1, 0), m, .24, .018); b.lathe([(.055, 0), (.055, .045), (.045, .06), (1e-5, .062)], c_, 16, T(x - sx * .02, 1.32, L(1.89))); handle(b, (x - sx * .13, 1.18, L(1.893)), (0, 1, 0), (0, 0, 1), m, .11, .03)
    B = face((.56, 2.225, L(1.335)), (0, .66, .75)); B = face((.62, 2.17, L(1.40)), (0, .80, .60)); b.lathe([(.165, -.05), (.160, .01), (.135, .05), (.105, .070), (.098, .055), (1e-5, .055)], c_, 26, B); b.lathe([(1e-5, .125), (.045, .12), (.080, .09), (.090, .05)], c_, 20, B); d0 = B @ V((0, 0, .08)); b.tube([d0[:], (d0 + V((0, .30, .02)))[:]], .026, 'blued_old', 12); b.tube([(d0 + V((0, .28, .02)))[:], (d0 + V((0, .40, .027)))[:]], .012, 'blued_old', 10)
    # lamps with guards, hooks, ventilator, siren, spare links on the slope
    for sx in (-1, 1): lamp(b, sx * 1.02, 2.30, L(1.45), m, .075); [b.tube(curve([(sx * 1.02 + d, 2.40, L(1.26)), (sx * 1.02 + d, 2.42, L(1.50)), (sx * 1.02 + d, 2.28, L(1.58)), (sx * 1.02 + d, 2.06, L(1.52))], 4), .010, m, 6) for d in (-.10, .10)]
    for x in (-.24, -.06, .12): b.box((x, 2.265, L(1.365)), (.155, .30, .035), 'track42', (-51, 0, 0), ch=.008); [b.box((x, 2.265 + q * .8, L(1.375) - q * 1.0), (.165, .02, .05), 'track42', (-51, 0, 0), ch=.004) for q in (-.08, 0, .08)]
    b.lathe([(.13, 0), (.13, .03), (.10, .07), (1e-5, .085)], c_, 24, T(0, 1.20, L(1.755))); [b.tube(curve([(sx * 1.02, y - .05, L(1.70)), (sx * 1.03, y - .045, L(1.78)), (sx * 1.03, y + .045, L(1.78)), (sx * 1.02, y + .05, L(1.70))], 4), .014, m, 7) for sx in (-1, 1) for y in (.95, -2.25)]
    # desert skirts over the upper track, mudguards
    for sx in (-1, 1):
        prof = [(2.92, L(.62)), (2.94, L(.80)), (2.88, L(.97)), (2.74, L(1.08)), (2.56, L(1.12)), (2.30, L(1.12))]; fender(b, m, prof, sx * 1.10, .43); skirt(b, m, [(2.90, L(.82)), (2.86, L(.96)), (2.72, L(1.06)), (2.5, L(1.11)), (2.45, L(1.22)), (-2.60, L(1.22)), (-2.72, L(1.10)), (-2.62, L(.90)), (-2.3, L(.80)), (2.4, L(.80))], sx * 1.325, .008, (1.75, .75, -.25, -1.25, -2.25), L(.82), L(1.20)); fender(b, m, [(-2.55, L(1.12)), (-2.78, L(1.10)), (-2.92, L(1.00)), (-2.98, L(.86))], sx * 1.10, .43)
        b.lathe([(.25, 0), (.25, .05), (.20, .07), (.14, .09), (1e-5, .09)], m, 26, T(sx * W, 2.36, L(.70)) @ sideM(sx)); b.lathe([(.12, 0), (.12, .06), (1e-5, .08)], m, 20, T(sx * W, -2.32, L(.62)) @ sideM(sx))
    # engine deck: grille, lids, filler caps, exhaust box, rack with cans and rolls
    zt = L(1.757); b.box((0, -1.18, zt + .012), (1.10, .62, .030), m, ch=.008); louvres(b, -.44, .44, -1.44, -.94, zt + .022, 8, m); [b.lathe([(.075, 0), (.075, .025), (.05, .04), (1e-5, .042)], c_, 18, T(sx * .74, y, zt - .012)) for sx in (-1, 1) for y in (-1.0, -1.35)]; b.box((0, -1.90, zt + .004), (1.0, .70, .028), m, ch=.008); b.box((0, -1.90, zt + .019), (.010, .70, .004), 'black'); [hinge(b, (sx * .50, -1.90 + q, zt + .012), (0, 1, 0), m, .12, .016) for sx in (-1, 1) for q in (-.22, .22)]; [handle(b, (sx * .12, -1.9, zt + .018), (0, 1, 0), (0, 0, 1), m, .16, .04, .009) for sx in (-1, 1)]
    b.box((0, -2.74, L(1.03)), (1.56, .16, .20), m, ch=.02); [b.box((x, -2.80, L(1.00)), (.02, .10, .14), m) for x in np.linspace(-.66, .66, 9)]; b.box((0, -2.655, L(.78)), (1.3, .03, .34), m, (10, 0, 0), ch=.008); [bolt(b, (sx * .60, -2.68, L(h)), (0, -1, 0), .016, m) for sx in (-1, 1) for h in (.66, .78, .90)]
    for i, x in enumerate((-.72, -.53, -.34)): jerry(b, T(x, -2.97, L(1.15), 0, 0, 2 * i - 2), 'can_uk')
    b.box((0, -2.96, L(1.14)), (1.86, .40, .02), m, ch=.004); [b.tube([(sx * .92, -3.15, L(1.15)), (sx * .92, -3.15, L(1.42))], .013, m, 7) for sx in (-1, 1)]; b.tube([(-.92, -3.15, L(1.42)), (.92, -3.15, L(1.42))], .012, m, 7); [b.box((sx * .7, -2.86, L(1.09)), (.03, .20, .09), m, (24, 0, 0)) for sx in (-1, 1)]; lie(b, (-.12, -2.96, L(1.255)), (.86, -2.96, L(1.255)), .105, seed=9); lie(b, (.0, -2.95, L(1.42)), (.78, -2.97, L(1.42)), .080, 'net42', seed=11)
    for sx in (-1, 1): cable(b, [(sx * 1.27, 1.3, L(1.50)), (sx * 1.30, .5, L(1.44)), (sx * 1.30, -.6, L(1.43)), (sx * 1.29, -1.6, L(1.46)), (sx * 1.24, -2.1, L(1.54))], .014) if sx < 0 else None
    boxy(b, (1.20, -1.55, L(1.665)), (.24, .86, .20), m); shovel(b, 1.16, .55, L(1.695)); pick(b, -1.12, -1.4, L(1.72))
    b.lathe([(.87, L(1.758) - .02), (.94, L(1.758) - .02), (.94, L(1.758) + .025), (.89, L(1.758) + .032)], m, 52, T(0, .18, 0)); g.part('hull', b, sharp=35)
    g.mark('exhaust', (0, -2.86, L(.96))); g.mark('engine', (0, -1.7, L(1.77))); g.mark('turret', (0, .18, L(1.78))); g.mark('driver', (-.52, 1.95, L(1.70))); g.views = [((4.8, 5.8, 2.6), (0, .1, .2), 50, (1500, 900)), ((-4.4, -5.6, 3.2), (0, -.2, .2), 50, (1500, 900)), ((2.6, 5.0, 1.8), (.1, 1.8, .4), 44, (1300, 800))]; g.finish(tp=0)
def top_sherman():
    m, mt, c_ = 'sherman', 'sherman_t', 'cast_us'; g = Gun('sherman_top', SMALL, S); L = lambda h: h - SH; o = (0, .18, L(1.79)); M = T(*o); P = lambda x, y, z: tuple(M @ V((x, y, z))); H = .74; b = MB(); b.lathe([(.86, -.012), (.92, -.012), (.92, .04), (.80, .04)], m, 52, M)
    half = [(.0, .98), (.40, .96), (.70, .80), (.90, .46), (.98, .05), (.97, -.38), (.86, -.80), (.60, -1.16), (.32, -1.30), (.0, -1.33)]; ol = closed(mirror(half), 4); sc = lambda kx, ky, dy=0: [(x * kx, y * ky + dy) for x, y in ol]
    b.loft([ringz(sc(.88, .84), .035), ringz(sc(.955, .94), .075), ringz(sc(1, 1), .17), ringz(sc(.995, .99), .30), ringz(sc(.965, .955), .45), ringz(sc(.895, .885), .59), ringz(sc(.78, .775), .69), ringz(sc(.62, .62), .735), ringz(sc(.40, .40), H + .008)], mt, True, M=M)
    # commander's ring with its lid in two halves, sight, ventilators, pistol port, rails, box behind
    cx, cy = .36, -.22; b.loft([ringz([(cx + math.sin(a) * r, cy + math.cos(a) * r) for a in np.linspace(0, 6.2832, 41)[:-1]], z) for r, z in ((.46, H - .10), (.44, H - .005), (.425, H + .06), (.40, H + .072), (.33, H + .072), (.32, H + .055))], c_, True, M=M); b.lathe([(1e-5, H + .066), (.33, H + .066)], 'black', 32, M @ T(cx, cy, 0)); [bolt(b, P(cx + math.cos(a) * .375, cy + math.sin(a) * .375, H + .070), (0, 0, 1), .014, m) for a in np.linspace(0, 6.283, 13)[:-1]]
    for x, y in ((-.42, .22), (.36, .42)): b.lathe([(.105, H - .04), (.105, H + .02), (.075, H + .035), (.070, H + .09), (.055, H + .115), (1e-5, H + .12)], c_, 20, M @ T(x, y, 0)); b.box(P(x, y + .066, H + .07), (.10, .010, .040), 'black')
    b.lathe([(.15, H - .08), (.15, H - .02), (.12, H + .015), (1e-5, H + .03)], c_, 24, M @ T(-.20, -.74, 0)); b.lathe([(.085, -.03), (.085, .015), (.060, .03), (.045, .055), (1e-5, .058)], c_, 20, aim(P(-.965, -.12, .30), (-1, -.05, .05))); b.box(P(-1.01, -.12, .385), (.03, .13, .025), m)
    for sx in (-1, 1): b.tube(curve([P(sx * .80, .35, .60), P(sx * .84, .36, .68), P(sx * .84, .45, .66), P(sx * .78, .47, .58)], 4), .013, m, 7)
    boxy(b, P(0, -1.44, .34), (1.16, .30, .40), m); lie(b, P(-.54, -1.44, .63), P(.54, -1.45, .63), .092, seed=12); [b.box(P(sx * .42, -1.27, .30), (.05, .12, .05), 'iron', ch=.005) for sx in (-1, 1)]
    b.lathe([(.045, H - .10), (.045, H + .02), (.018, H + .05), (.014, H + .11), (1e-5, H + .11)], m, 14, M @ T(-.52, -.60, -.02)); b.tube([P(-.52, -.60, H + .06), P(-.53, -.65, H + .9), P(-.55, -.76, H + 1.9)], [.0085, .006, .004], 'iron', 6)
    pv = (0, .80, .36); b.loft([[P(x * k, y, .36 + z * k) for x, z in ((-.52, -.24), (-.42, -.31), (.42, -.31), (.52, -.24), (.52, .22), (.42, .30), (-.42, .30), (-.52, .22))] for k, y in ((1.04, .72), (1.0, 1.02), (.95, 1.045))], c_, False); [bolt(b, P(sx * .47, 1.035, .36 + dz), (0, 1, 0), .018, m) for sx in (-1, 1) for dz in (-.17, 0, .16)]; g.part('turret', b, o, sharp=35)
    twin(b, P, cx, cy, .33, .6, H + .070, m, g, round_=.325)
    Q = M @ T(*pv); b = MB(); arc = [(math.cos(a) * .335, math.sin(a) * .335) for a in np.linspace(-.85, .85, 13)]; b.loft([[(x, y * k, z * k) for y, z in arc + [(.14, .23), (.14, -.23)]] for x, k in ((-.38, .95), (-.365, 1), (.365, 1), (.38, .95))], c_, False, M=Q); b.lathe([(.165, .26), (.165, .335), (.135, .40), (.110, .44), (.104, .62), (.090, .64), (1e-5, .64)], c_, 28, Q, True, 'Y'); b.lathe([(.042, .24), (.042, .36), (.030, .365), (.018, .365), (.018, .52), (1e-5, .52)], 'blued_old', 14, Q @ T(-.245, 0, .02), True, 'Y'); b.lathe([(.030, .26), (.030, .345), (.018, .346), (1e-5, .32)], 'black', 14, Q @ T(.245, 0, .05), True, 'Y'); [b.tube(curve([tuple(Q @ V((sx * .25 - .03, .24, .235))), tuple(Q @ V((sx * .25 - .025, .24, .29))), tuple(Q @ V((sx * .25 + .025, .24, .29))), tuple(Q @ V((sx * .25 + .03, .24, .235)))], 3), .010, c_, 7) for sx in (-1, 1)]; g.part('gun', b, P(*pv), parent='turret')
    b = MB(); b.lathe([(1e-5, .50), (.078, .50), (.078, .95), (.072, .97), (.066, 1.45), (.056, 2.06), (.056, 2.12), (.060, 2.13), (.060, 2.20), (.056, 2.21), (.038, 2.21), (.038, 2.0), (1e-5, 2.0)], m, 28, Q, True, 'Y'); g.part('barrel', b, P(*pv), parent='gun')
    g.mark('muzzle', P(0, pv[1] + 2.22, pv[2]), parent='barrel'); g.mark('coax', P(-.245, pv[1] + .53, pv[2] + .02), parent='gun'); g.mark('hatch', P(cx, cy, H + .15), parent='turret'); g.views = [((3.8, 4.2, 2.7), (0, .7, 1.4), 50, (1400, 800)), ((-3.2, -3.4, 3.0), (0, 0, 1.4), 48, (1400, 800)), ((-3.6, 1.5, 1.8), (0, .4, 1.45), 48, (1400, 700))]; g.finish(tp=0)
def gear_sherman():
    g = Gun('gear_sherman', SMALL, S); m = 'gear_us'; r = .254; b = MB(); disc(b, r, -.115, .115, .045, .065, m, 1, 36, ribs=5, dish=.040); disc(b, r, -.114, .114, .045, .065, m, -1, 36, ribs=5, dish=.040); g.part('wheel', b)
    b = MB(); [disc(b, .130, sx * .01, sx * .115, .012, .040, m, sx, 22, dish=.012, bolts=0, tyre=m) for sx in (-1, 1)]; g.part('roller', b, (0, .60, 0), shift=True)
    b = MB(); [spoked(b, sx * .080, .280, m, sx, 6, .075, tire=1) for sx in (-1, 1)]; b.lathe([(.07, -.09), (.07, .09)], m, 16, RX); g.part('idler', b, (0, 1.25, 0), shift=True)
    b = MB(); [toothed(b, sx * .185, .315, 13, m, sx, .046, .026, holes=0, hub=.15, dish=.02) for sx in (-1, 1)]; b.lathe([(.18, -.19), (.15, -.10), (.15, .10), (.18, .19)], m, 26, RX); g.part('sprocket', b, (0, 2.05, 0), shift=True)
    # upright spring frame: two cast arms, the springs between them, skid on top. Middle = pivot, wheels at +-.375
    b = MB()
    for sx in (-1, 1):
        x = sx * .165; b.prism([(-.13, -.20), (.13, -.20), (.17, .02), (.13, .24), (-.13, .24), (-.17, .02)], .030, m, T(x * .98, 0, 0), ch=.008); [b.prism([(sy * .02, .02), (sy * .06, .09), (sy * .40, -.07), (sy * .44, -.13), (sy * .40, -.19), (sy * .30, -.17), (sy * .05, -.06)], .034, m, T(x, 0, 0), ch=.006) for sy in (-1, 1)]; [b.lathe([(.055, 0), (.055, .025), (1e-5, .030)], m, 16, T(x, sy * .375, -.13) @ sideM(sx)) for sy in (-1, 1)]; [b.lathe([(.05, .015), (.05, .035), (1e-5, .038)], m, 14, T(x, sy * .055, .02) @ sideM(sx)) for sy in (-1, 1)]
    for sy in (-1, 1): b.tube([(0, sy * .075, -.14), (0, sy * .075, .20)], .060, m, 14); [b.lathe([(.060, -.010), (.074, 0), (.060, .010)], 'steel', 14, T(0, sy * .075, -.10 + i * .055)) for i in range(5)]; b.tube([(-.13, sy * .375, -.13), (.13, sy * .375, -.13)], .030, m, 10)
    b.box((0, 0, .245), (.32, .28, .045), m, ch=.012); b.box((0, -.20, .275), (.10, .26, .03), m, ch=.008); g.part('bogie', b, (0, 2.75, 0), shift=True)
    b = MB(); plate42(b, .42, .152, (), rubber=True); [b.loft([[(sx * .235 + x * a, y * c, z) for x, y in ((-.014, -.05), (.014, -.05), (.014, .05), (-.014, .05))] for z, a, c in ((-.01, 1, 1), (.055, .8, .55), (.075, .5, .3))], 'track42', False) for sx in (-1, 1)]; g.part('link', b, (0, 3.6, 0), shift=True); g.views = [((4.6, 1.4, 1.0), (0, 1.4, 0), 46, (1500, 700)), ((1.4, 4.0, .6), (0, 3.0, 0), 46, (900, 600))]; g.finish(tp=0)
# ------------------------------------------------------------------ Panzer III L
P3 = .709
def spare42(b, M, w=.38, mat='track42'): plate42(b, w, .12, (0,), M)
def cross_side(b, m, sx, x, y, z, s_=.30): b.box((sx * x, y, z), (.010, s_, s_), m, ch=.002)
def panzer3():
    m, mx = 'panzer3', 'panzer3_x'; g = Gun('panzer3', HULL, S); b = MB(); L = lambda h: h - P3; W = .94; DK = 1.52
    b.prism([(1.52, L(1.20)), (2.42, L(1.02)), (2.64, L(.90)), (2.68, L(.78)), (2.46, L(.50)), (2.10, L(.39)), (-2.20, L(.39)), (-2.60, L(.58)), (-2.72, L(.80)), (-2.66, L(1.12)), (-2.50, L(1.20)), (-1.0, L(1.20))], W * 2, m, ch=.006)
    b.box((0, 2.655, L(.71)), (1.60, .05, .36), m, (-36, 0, 0), ch=.008); [bolt(b, (x, 2.70 - (.84 - h) * .60, L(h) - .012), (0, .8, -.6), .018, m) for x in (-.70, -.35, 0, .35, .70) for h in (.82, .60)]
    gz = lambda y: L(1.20) - (y - 1.52) * .2; ga = -11.3
    for i in range(7): spare42(b, T((i - 3) * .0 + -.60 + i * .20, 2.44, L(1.055) + .02, ga, 0, 90), .38)
    b.box((0, 2.28, gz(2.28) + .045), (1.50, .025, .04), m, (ga, 0, 0)); b.box((0, 2.62, L(.965)), (1.50, .025, .05), m, (-30, 0, 0))
    for sx in (-1, 1):
        b.prism([(0, -.06), (.14, -.05), (.17, 0), (.14, .05), (0, .06)], .035, m, T(sx * .78, 2.60, L(.77)), ch=.004); b.prism([(0, -.06), (-.14, -.05), (-.17, 0), (-.14, .05), (0, .06)], .035, m, T(sx * .78, -2.64, L(.66)), ch=.004); b.box((sx * .50, 1.88, gz(1.88) + .010), (.46, .42, .022), m, (ga, 0, 0), ch=.006); [hinge(b, (sx * .50 + q, 1.67, gz(1.67) + .022), (1, 0, 0), m, .10, .014) for q in (-.14, .14)]; b.loft([[(sx * .50 + x, 2.12 + y, z) for x, y in ((-.10, -.07), (.10, -.07), (.10, f), (-.10, f))] for z, f in ((L(1.04), .09), (L(1.14), .06), (L(1.165), -.02))], m, False)
        fz = L(.985); prof = [(2.86, L(.74)), (2.83, L(.88)), (2.70, fz - .02), (2.54, fz), (-2.52, fz), (-2.70, fz - .03), (-2.80, L(.84))]; fender(b, m, prof, sx * 1.205, .53, ribs=(2.4, 1.2, 0, -1.2, -2.4)); [b.tube([(sx * (.97 + i * .066), 2.50, fz + .004), (sx * (.97 + i * .066), -2.5, fz + .004)], .005, m, 5, False) for i in range(1, 7)]
        b.lathe([(.29, 0), (.29, .04), (.25, .07), (.19, .10), (.17, .14), (1e-5, .14)], m, 28, T(sx * W, 2.34, L(.60)) @ sideM(sx)); [bolt(b, (sx * (W + .045), 2.34 + math.cos(a) * .265, L(.60) + math.sin(a) * .265), (sx, 0, 0), .014, m) for a in np.linspace(0, 6.283, 13)[:-1]]; b.lathe([(.12, 0), (.12, .08), (.08, .12), (1e-5, .12)], m, 20, T(sx * W, -2.34, L(.56)) @ sideM(sx))
        for i in range(6): y = 1.43 - i * .572; b.lathe([(.075, 0), (.075, .05), (.05, .07), (1e-5, .07)], m, 14, T(sx * W, y + .16, L(.46)) @ sideM(sx)); b.loft([[(sx * (W + .03 + dx), yy, zz + dz) for dx, dz in ((-.022, -.036), (.022, -.036), (.022, .036), (-.022, .036))] for yy, zz in ((y + .17, L(.46)), (y, L(.30)))], m, False)
        for y in (1.02, 0, -1.02): b.lathe([(.06, 0), (.045, .12), (1e-5, .12)], m, 14, T(sx * W, y, L(.775)) @ sideM(sx))
    # box over the tracks: steep front plate with a second plate ahead of it, side walls straight up
    b.loft([[(sx * w, y, z) for sx, y in ((-1, -1.02), (1, -1.02), (1, yf), (-1, yf))] for w, yf, z in ((1.085, 1.34, L(1.0)), (1.085, 1.34, L(1.10)), (1.080, 1.28, L(DK - .012)), (1.070, 1.27, L(DK)))], m, False); fy = lambda h: 1.34 - (h - 1.10) * .146
    F = lambda x, h, out=0: face((x, fy(h) + out, L(h)), (0, 1, .146)); b.box(tuple(F(0, 1.32, .10) @ V((0, 0, 0))), (1.96, .022, .34), m, (8.3, 0, 0), ch=.006); [b.box(tuple(F(x, 1.32, .05) @ V((0, 0, 0))), (.05, .10, .05), m, (8.3, 0, 0)) for x in (-.9, -.05, .9)]; [bolt(b, tuple(F(x, h, .110) @ V((0, 0, 0))), (0, 1, .146), .017, m) for x in (-.90, -.08, .12, .90) for h in (1.20, 1.45)]
    V_ = F(-.50, 1.34, .108); b.box((0, 0, .014), (.40, .17, .034), m, ch=.010, M=V_); b.box((0, .0, .032), (.26, .014, .003), 'black', M=V_); [b.lathe([(.016, 0), (1e-5, .001)], 'black', 10, V_ @ T(x, .115, .001)) for x in (-.05, .05)]
    B = F(.48, 1.325, .105); b.lathe([(.180, -.02), (.178, .012), (.150, .045), (.112, .060), (.105, .045), (1e-5, .045)], 'cast_de', 28, B); b.lathe([(1e-5, .115), (.05, .11), (.085, .08), (.095, .045)], 'cast_de', 20, B); d0 = B @ V((0, 0, .08)); b.tube([d0[:], (d0 + V((0, .13, .0)))[:]], .030, 'cast_de', 12); b.tube([(d0 + V((0, .12, .0)))[:], (d0 + V((0, .34, .004)))[:]], .013, 'blued_old', 10); [bolt(b, tuple(B @ V((math.cos(a) * .160, math.sin(a) * .160, .028))), (0, 1, .1), .012, m) for a in np.linspace(0, 6.283, 9)[:-1]]
    for sx in (-1, 1): visor(b, face((sx * 1.0845, 1.02, L(1.36)), (sx, 0, 0)), .22, .09, m); weld(b, [(sx * 1.085, 1.34, L(1.10)), (sx * 1.080, 1.28, L(DK - .012))], m, .008); cross_side(b, mx, sx, 1.088, -.28, L(1.31), .30); [bolt(b, (sx * 1.02, y, L(DK)), (0, 0, 1), .014, m) for y in np.linspace(-.92, 1.18, 8)]
    # engine deck: four lids with raised air covers, intakes along the sides, silencers under the tail
    zd = lambda y: L(1.50) + (y + 1.02) * (.16 / 1.5); an = 6.1; b.loft([[(sx * w, y, z) for sx, z in ((-1, L(1.0)), (1, L(1.0)), (1, zd(y)), (-1, zd(y)))] for y, w in ((-1.0, 1.00), (-1.7, .99), (-2.44, .94), (-2.54, .92))], m, False)
    for sx in (-1, 1):
        for y0, y1 in ((-1.62, -1.12), (-2.34, -1.76)): ym = (y0 + y1) / 2; b.box((sx * .44, ym, zd(ym) + .012), (.76, y1 - y0, .026), m, (an, 0, 0), ch=.007); [hinge(b, (sx * .84, ym + q, zd(ym) + .026), (0, 1, 0), m, .09, .014) for q in (-.15, .15)]; handle(b, (sx * .14, ym, zd(ym) + .026), (0, 1, 0), (0, 0, 1), m, .13, .035, .008); b.loft([[(sx * .50 + x * k, ym + y * k, zd(ym) + z) for x, y in ((-.17, -.14), (.17, -.14), (.17, .14), (-.17, .14))] for k, z in ((1.0, .02), (1.0, .075), (.9, .085))], m, False)
        b.box((sx * 1.075, -1.55, L(1.20)), (.22, .88, .34), m, (0, sx * 5, 0), ch=.012); louvres(b, sx * 1.075 - .08, sx * 1.075 + .08, -1.93, -1.17, L(1.375), 9, m); b.lathe([(1e-5, -.33), (.105, -.325), (.115, -.30), (.115, .30), (.105, .325), (1e-5, .33)], 'iron', 20, T(sx * .44, -2.72, L(.98)) @ RX); b.tube(curve([(sx * .70, -2.74, L(1.0)), (sx * .80, -2.76, L(.97)), (sx * .82, -2.78, L(.86)), (sx * .82, -2.82, L(.80))], 4), .042, 'iron', 12)
    b.box((0, -2.655, L(.78)), (1.60, .03, .22), m, (-14, 0, 0), ch=.006)
    # what desert crews carried: spare wheels, cans with white crosses for water, boxes, tools, rolls
    z = L(.985); [b.lathe([(.055, 0), (.075, .02), (.19, .025), (.205, .005), (.26, .003), (.263, .02), (.263, .085), (.255, .10), (.21, .10), (.19, .07), (.09, .06), (.06, .09), (1e-5, .09)], 'tyre42', 30, T(sx * 1.205, -2.24, z + .008 + dz)) for sx in (-1, 1) for dz in (0, .10)]
    for i in range(4): jerry(b, T(-.62 + i * .20, -2.24, zd(-2.24) + .085, an, 0, 0))
    b.box((-.32, -2.24, zd(-2.24) + .078), (.92, .42, .014), 'boards', (an, 0, 0)); lie(b, (.22, -2.28, zd(-2.3) + .175), (.84, -2.27, zd(-2.3) + .175), .10, seed=21); boxy(b, (1.215, 1.92, z + .10), (.36, .50, .19), m); boxy(b, (-1.215, .55, z + .10), (.24, .80, .19), m); shovel(b, 1.36, .85, z + .035); pick(b, -1.36, -.55, z + .035); b.tube([(1.20, .75, z + .10), (1.20, .05, z + .10)], [.055, .055], 'iron', 14); b.box((1.20, .06, z + .10), (.13, .10, .12), 'iron', ch=.01); cable(b, [(-1.12, 2.3, z + .016), (-1.12, 1.4, z + .016), (-1.20, 1.1, z + .016), (-1.32, 1.4, z + .016), (-1.32, 2.2, z + .016)], .013)
    for sx in (-1, 1): b.lathe([(1e-5, -.06), (.035, -.055), (.04, 0), (.058, .02), (.055, .024), (1e-5, .0)], 'iron', 14, T(sx * 1.28, 2.44, z + .11), True, 'Y'); b.box((sx * 1.28, 2.42, z + .05), (.035, .035, .10), m)
    b.lathe([(.80, L(DK) - .01), (.86, L(DK) - .01), (.86, L(DK) + .018), (.82, L(DK) + .024)], m, 48, T(0, .16, 0)); g.part('hull', b, sharp=28)
    g.mark('exhaust', (.82, -2.86, L(.78))); g.mark('engine', (0, -1.7, L(1.50))); g.mark('turret', (0, .16, L(DK) + .02)); g.mark('driver', (-.5, 1.42, L(1.34))); g.views = [((5.0, 5.8, 2.6), (0, .1, .1), 50, (1500, 900)), ((-4.4, -5.6, 3.0), (0, -.2, .1), 50, (1500, 900)), ((-2.4, 5.0, 1.7), (-.1, 1.6, .4), 44, (1300, 800))]; g.finish(tp=0)
def cupola(b, P, M, cx, cy, H, r=.36, h=.24, n=5):
    b.loft([ringz([(cx + math.sin(a) * q, cy + math.cos(a) * q) for a in np.linspace(0, 6.2832, 37)[:-1]], z) for q, z in ((r + .03, H - .06), (r + .02, H + .02), (r, H + h - .02), (r - .03, H + h), (r - .09, H + h + .004))], 'cast_de', True, M=M); b.lathe([(1e-5, H + h - .004), (r - .085, H + h - .004)], 'black', 30, M @ T(cx, cy, 0))
    for i in range(n): a = i * 2 * PI / n; Z = M @ T(cx + math.sin(a) * (r + .012), cy + math.cos(a) * (r + .012), H + h * .52) @ Matrix.Rotation(-a, 4, 'Z'); b.box((0, 0, 0), (.24, .05, .115), 'cast_de', ch=.014, M=Z); b.box((0, .0265, .0), (.17, .004, .020), 'black', M=Z)
def turret_de(name, base, m, mt, o, ol, H, lean, front, cup, box, gun, views):
    """German turret: ol = right half of the outline (front to back) at its foot, lean = how much smaller the roof is."""
    g = Gun(name, SMALL, S); M = T(*o); P = lambda x, y, z: tuple(M @ V((x, y, z))); b = MB(); b.lathe([(.78, -.012), (.84, -.012), (.84, .035), (.72, .035)], m, 48, M); y0 = front[0]
    O = lambda kx, ky: ccw(sx2([(x * kx, y * ky if y < .5 else y - (1 - ky) * .22) for x, y in ol])); shell(b, [(O(.985, .985), .025), (O(1, 1), .05), (O(1 - lean * .96, 1 - lean * .8), H - .05), (O(1 - lean, 1 - lean * .85), H - .035), (O(1 - lean * 1.35, 1 - lean * 1.2), H)], mt, False, M)
    wall = lambda x, y, z: (x * (1 - lean * z / H), y * (1 - lean * .85 * z / H), z); return g, M, P, b, wall
def doors(b, P, wall, m, pts, sx, visor_=True):
    """Square way out in the turret's side with two leaves."""
    (xa, ya), (xb, yb) = pts; n = V((yb - ya, -(xb - xa), 0)); n = V((-n.x, -n.y, 0)) if n.x < 0 else n; n = V((n.x * sx, n.y, .28 * n.length)).normalized(); c = lambda t, z: P(*wall(sx * (xa + (xb - xa) * t), ya + (yb - ya) * t, z)); F = face(c(.5, .29), n); W_ = math.dist(pts[0], pts[1]) * .84
    for q in (-1, 1): b.box((q * W_ * .25, 0, .010), (W_ * .485, .40, .024), m, ch=.008, M=F); [hinge(b, tuple(F @ V((q * W_ * .51, d, .018))), tuple(F.to_3x3() @ V((0, 1, 0))), m, .08, .014) for d in (-.12, .12)]
    b.box((-W_ * .27, .02, .028), (.16, .07, .022), m, ch=.008, M=F); b.box((-W_ * .27, .02, .040), (.11, .010, .003), 'black', M=F); handle(b, tuple(F @ V((W_ * .10, -.02, .022))), tuple(F.to_3x3() @ V((0, 1, 0))), n, m, .11, .03, .008)
def top_panzer3():
    L = lambda h: h - P3; H = .60; o = (0, .16, L(1.54)); ol = [(.62, .84), (.80, .78), (.92, .10), (.92, -.24), (.78, -.72), (.52, -.98), (.26, -1.06)]
    g, M, P, b, wall = turret_de('panzer3_top', P3, 'panzer3', 'panzer3_t', o, ol, H, .14, (.84,), 0, 0, 0, 0); m = 'panzer3'
    for sx in (-1, 1): doors(b, P, wall, 'panzer3_t', ((.905, .22), (.93, -.30)), sx); [b.lathe([(1e-5, 0), (.046, .002), (.046, .19), (.038, .19), (.036, .02), (1e-5, .02)], m, 14, aim(P(sx * .82, .52 + i * .115, .30), (sx * .45, .70, .55))) for i in range(3)]; b.tube(curve([P(sx * .60, .30 - .05, H - .02), P(sx * .60, .255, H + .05), P(sx * .60, .345, H + .05), P(sx * .60, .35, H - .02)], 4), .013, m, 7)
    [visor(b, face(P(*wall(sx * .865, .46, .40)), (sx, .18, .2)), .15, .07, m) for sx in (-1, 1)]
    cupola(b, P, M, 0, -.62, H); boxy(b, P(0, -1.22, .28), (1.30, .34, .40), m); [b.box(P(sx * .4, -1.04, .26), (.06, .14, .06), 'iron', ch=.005) for sx in (-1, 1)]; lie(b, P(-.56, -1.22, .58), P(.10, -1.22, .58), .090, 'net42', seed=31); [jerry(b, M @ T(.30 + i * .19, -1.22, .485, 0, 0, 0)) for i in range(2)]
    b.lathe([(.13, H - .01), (.13, H + .03), (.10, H + .06), (1e-5, H + .065)], 'cast_de', 24, M @ T(.42, -.18, 0)); b.box(P(-.40, .30, H + .015), (.34, .34, .026), m, ch=.006); b.box(P(.36, .34, H + .012), (.24, .24, .022), m, ch=.006); [bolt(b, P(x, .60, H - .004), (0, 0, 1), .014, m) for x in np.linspace(-.5, .5, 7)]
    pv = (0, .72, .30); b.loft([[P(x * k, y, .30 + z * k) for x, z in ((-.56, -.235), (.56, -.235), (.52, .22), (-.52, .22))] for k, y in ((1.02, .70), (1.0, .895), (.97, .905))], m, False); g.part('turret', b, o, sharp=28)
    twin(b, P, 0, -.62, .27, .5, H + .245, m, g, round_=.265)
    Q = M @ T(*pv); b = MB(); arc = [(math.cos(a) * .27 + .02, math.sin(a) * .27) for a in np.linspace(-.92, .92, 13)]; b.loft([[(x, y * k, z * k) for y, z in arc + [(.14, .18), (.14, -.18)]] for x, k in ((-.43, .95), (-.415, 1), (.415, 1), (.43, .95))], 'cast_de', False, M=Q); b.box(tuple(Q @ V((0, .345, 0))), (.70, .020, .30), m, ch=.006); [bolt(b, tuple(Q @ V((sx * .31, .355, dz))), (0, 1, 0), .016, m) for sx in (-1, 1) for dz in (-.11, .11)]
    b.lathe([(.125, .33), (.125, .42), (.100, .47), (.086, .49), (.086, .82), (.074, .84), (1e-5, .84)], 'cast_de', 26, Q, True, 'Y'); b.lathe([(.040, .33), (.040, .42), (.028, .425), (.018, .425), (.018, .60), (1e-5, .60)], 'blued_old', 14, Q @ T(.24, 0, .02), True, 'Y'); b.lathe([(.030, .33), (.030, .40), (.018, .401), (1e-5, .38)], 'black', 14, Q @ T(-.24, 0, .05), True, 'Y'); g.part('gun', b, P(*pv), parent='turret')
    b = MB(); b.lathe([(1e-5, .70), (.062, .70), (.062, 1.10), (.055, 1.12), (.050, 1.75), (.041, 2.50), (.041, 2.56), (.046, 2.57), (.046, 2.62), (.041, 2.63), (.025, 2.63), (.025, 2.4), (1e-5, 2.4)], m, 26, Q, True, 'Y'); g.part('barrel', b, P(*pv), parent='gun')
    g.mark('muzzle', P(0, pv[1] + 2.64, pv[2]), parent='barrel'); g.mark('coax', P(.24, pv[1] + .61, pv[2] + .02), parent='gun'); g.mark('hatch', P(0, -.62, H + .34), parent='turret'); g.views = [((3.8, 4.2, 2.4), (0, .7, 1.1), 50, (1400, 800)), ((-3.2, -3.4, 2.8), (0, 0, 1.1), 48, (1400, 800)), ((-3.6, 1.5, 1.5), (0, .4, 1.15), 48, (1400, 700))]; g.finish(tp=0)
def gear_panzer3():
    g = Gun('gear_panzer3', SMALL, S); m = 'gear_de'; b = MB()
    for sx in (-1, 1): disc(b, .26, sx * .045, sx * .140, .036, .070, m, sx, 34, dish=.030)
    b.lathe([(.070, -.05), (.070, .05)], m, 16, RX); g.part('wheel', b)
    b = MB(); [disc(b, .155, sx * .042, sx * .112, .020, .042, m, sx, 26, dish=.014, bolts=0) for sx in (-1, 1)]; g.part('roller', b, (0, .60, 0), shift=True)
    b = MB(); [spoked(b, sx * .085, .350, m, sx, 8, .070, .090) for sx in (-1, 1)]; b.lathe([(.07, -.09), (.07, .09)], m, 18, RX); g.part('idler', b, (0, 1.35, 0), shift=True)
    b = MB(); [toothed(b, sx * .105, .352, 21, m, sx, .038, holes=6, hub=.14, dish=.026) for sx in (-1, 1)]; b.lathe([(.15, -.11), (.15, .11)], m, 24, RX); g.part('sprocket', b, (0, 2.25, 0), shift=True); b = MB(); link3(b, None, 'track42'); g.part('link', b, (0, 3.2, 0), shift=True); g.views = GV; g.finish(tp=0)
# ------------------------------------------------------------------ Panzer IV with the long gun
P4 = .700
def panzer4():
    m, mx = 'panzer4', 'panzer4_x'; g = Gun('panzer4', HULL, S); b = MB(); L = lambda h: h - P4; W = .955; DK = 1.68; FZ = .965
    b.prism([(1.72, L(1.12)), (2.42, L(1.04)), (2.76, L(.92)), (2.80, L(.80)), (2.52, L(.52)), (2.16, L(.40)), (-2.30, L(.40)), (-2.70, L(.62)), (-2.80, L(.86)), (-2.78, L(1.10)), (-1.0, L(1.12))], W * 2, m, ch=.006)
    b.box((0, 2.74, L(.72)), (1.70, .05, .40), m, (-38, 0, 0), ch=.008); [bolt(b, (x, 2.79 - (.88 - h) * .72, L(h) - .012), (0, .79, -.61), .018, m) for x in (-.74, -.37, 0, .37, .74) for h in (.85, .61)]
    for i in range(8): spare42(b, T(-.70 + i * .20, 2.795, L(.835), -68, 0, 90) @ T(0, 0, .02), .38)
    b.box((0, 2.80, L(1.00)), (1.64, .04, .05), m, (-30, 0, 0), ch=.004); b.box((0, 2.86, L(.655)), (1.64, .05, .025), m, (-30, 0, 0), ch=.004)
    for sx in (-1, 1):
        b.prism([(0, -.06), (.14, -.05), (.17, 0), (.14, .05), (0, .06)], .035, m, T(sx * .84, 2.70, L(.74)), ch=.004); b.prism([(0, -.06), (-.14, -.05), (-.17, 0), (-.14, .05), (0, .06)], .035, m, T(sx * .80, -2.76, L(.72)), ch=.004); b.box((sx * .50, 2.02, L(1.103)), (.50, .46, .024), m, (-6.5, 0, 0), ch=.006); [hinge(b, (sx * .50 + q, 1.79, L(1.135)), (1, 0, 0), m, .10, .014) for q in (-.14, .14)]; handle(b, (sx * .50, 2.18, L(1.10)), (1, 0, 0), (0, .1, 1), m, .13, .035, .008)
        fz = L(FZ); prof = [(2.98, L(.72)), (2.95, L(.86)), (2.82, fz - .02), (2.66, fz), (-2.62, fz), (-2.80, fz - .03), (-2.90, L(.82))]; fender(b, m, prof, sx * 1.225, .50, ribs=(2.5, 1.3, .1, -1.1, -2.4)); [b.tube([(sx * (1.00 + i * .066), 2.62, fz + .004), (sx * (1.00 + i * .066), -2.6, fz + .004)], .005, m, 5, False) for i in range(1, 7)]
        b.lathe([(.28, 0), (.28, .05), (.23, .08), (.17, .12), (1e-5, .12)], m, 28, T(sx * W, 2.46, L(.585)) @ sideM(sx)); [bolt(b, (sx * (W + .055), 2.46 + math.cos(a) * .255, L(.585) + math.sin(a) * .255), (sx, 0, 0), .014, m) for a in np.linspace(0, 6.283, 13)[:-1]]; b.lathe([(.13, 0), (.13, .08), (.08, .11), (1e-5, .11)], m, 20, T(sx * W, -2.46, L(.58)) @ sideM(sx))
        [b.box((sx * (W + .03), y, L(.50)), (.07, .20, .16), m, ch=.015) for y in (1.5, .5, -.5, -1.5)]; [b.lathe([(.055, 0), (.045, .12), (1e-5, .12)], m, 14, T(sx * W, y, L(.80)) @ sideM(sx)) for y in (1.55, .52, -.52, -1.55)]; [b.box((sx * (W + .03), y, L(.70)), (.05, .10, .06), 'tyre42', ch=.01) for y in (1.9, 1.0, 0, -1.0, -1.9)]
    # wide superstructure over the tracks
    b.loft([[(sx * w, y, z) for sx, y in ((-1, -.98), (1, -.98), (1, yf), (-1, yf))] for w, yf, z in ((1.20, 1.56, L(FZ + .005)), (1.20, 1.56, L(1.12)), (1.195, 1.47, L(DK - .012)), (1.185, 1.46, L(DK)))], m, False); fy = lambda h: 1.56 - (h - 1.12) * .165; F = lambda x, h, out=0: face((x, fy(h) + out, L(h)), (0, 1, .165))
    for sx in (-1, 1): weld(b, [(sx * 1.20, 1.56, L(1.12)), (sx * 1.195, 1.47, L(DK - .012))], m, .009); visor(b, face((sx * 1.198, 1.20, L(1.50)), (sx, 0, 0)), .24, .10, m); cross_side(b, mx, sx, 1.203, -.55, L(1.48), .31); [bolt(b, (sx * 1.13, y, L(DK)), (0, 0, 1), .014, m) for y in np.linspace(-.90, 1.36, 9)]
    V_ = F(-.55, 1.45, .0); b.box((0, 0, .016), (.42, .19, .036), m, ch=.010, M=V_); b.box((0, .0, .035), (.27, .014, .003), 'black', M=V_); [b.lathe([(.016, 0), (1e-5, .001)], 'black', 10, V_ @ T(x, .125, .001)) for x in (-.05, .05)]
    B = F(.55, 1.43); b.lathe([(.185, -.02), (.183, .014), (.152, .050), (.112, .064), (.105, .048), (1e-5, .048)], 'cast_de', 28, B); b.lathe([(1e-5, .118), (.05, .112), (.085, .082), (.095, .048)], 'cast_de', 20, B); d0 = B @ V((0, 0, .08)); b.tube([d0[:], (d0 + V((0, .13, .0)))[:]], .030, 'cast_de', 12); b.tube([(d0 + V((0, .12, .0)))[:], (d0 + V((0, .34, .004)))[:]], .013, 'blued_old', 10); [bolt(b, tuple(B @ V((math.cos(a) * .165, math.sin(a) * .165, .030))), (0, 1, .1), .012, m) for a in np.linspace(0, 6.283, 9)[:-1]]
    for sx in (-1, 1): b.box((sx * .62, 1.16, L(DK) + .012), (.44, .40, .026), m, ch=.007); [hinge(b, (sx * .85, 1.16 + d, L(DK) + .026), (0, 1, 0), m, .10, .014) for d in (-.12, .12)]; handle(b, (sx * .47, 1.16, L(DK) + .026), (0, 1, 0), (0, 0, 1), m, .12, .032, .008)
    # engine deck, side intakes, big silencer across the tail
    zd = lambda y: L(1.64) + (y + .98) * (.07 / 1.7); b.loft([[(sx * w, y, z) for sx, z in ((-1, L(1.0)), (1, L(1.0)), (1, zd(y)), (-1, zd(y)))] for y, w in ((-.96, 1.0), (-2.66, .97), (-2.72, .95))], m, False)
    for sx in (-1, 1):
        b.box((sx * 1.085, -1.72, L(1.30)), (.22, 1.36, .56), m, (0, sx * 4, 0), ch=.014); [b.box((sx * (1.20 - .0), -1.72, L(1.18 + i * .10)), (.030, 1.24, .05), m, (0, sx * -35, 0), ch=.004) for i in range(4)]; louvres(b, sx * 1.075 - .07, sx * 1.075 + .07, -2.32, -1.12, L(1.585), 13, m)
        for y0, y1 in ((-1.62, -1.10), (-2.44, -1.76)): ym = (y0 + y1) / 2; b.box((sx * .46, ym, zd(ym) + .012), (.80, y1 - y0, .026), m, (2.4, 0, 0), ch=.007); [hinge(b, (sx * .88, ym + q, zd(ym) + .026), (0, 1, 0), m, .09, .014) for q in (-.16, .16)]; handle(b, (sx * .14, ym, zd(ym) + .026), (0, 1, 0), (0, 0, 1), m, .13, .035, .008)
        [b.box((sx * .46, -1.36 + (i - 2.5) * .07, zd(-1.36) + .034), (.52, .030, .022), m, (30, 0, 0)) for i in range(6)]
    b.lathe([(1e-5, -.50), (.15, -.495), (.165, -.47), (.165, .47), (.15, .495), (1e-5, .50)], 'iron', 24, T(-.10, -2.90, L(1.12)) @ RX); [b.lathe([(.166, -.018), (.175, -.016), (.175, .016), (.166, .018)], m, 24, T(x, -2.90, L(1.12)) @ RX) for x in (-.42, .22)]; b.tube(curve([(.34, -2.92, L(1.18)), (.50, -2.94, L(1.20)), (.54, -2.98, L(1.30))], 4), .045, 'iron', 12); b.lathe([(1e-5, -.17), (.08, -.165), (.09, -.15), (.09, .15), (.08, .165), (1e-5, .17)], 'iron', 18, T(.72, -2.88, L(1.05)) @ RX); [b.box((x, -2.80, L(.95)), (.06, .14, .10), m, ch=.008) for x in (-.42, .22)]
    # stowage
    z = L(FZ); zz = zd(-2.1) + .03; b.box((0, -2.12, zz + .14), (1.50, .48, .026), 'boards', (2.4, 0, 0)); [b.box((sx * .72, -2.12, zz + .07), (.03, .46, .14), 'boards') for sx in (-1, 1)]; [jerry(b, T(-.62 + i * .195, -2.12, zz + .155, 2.4, 0, i)) for i in range(4)]; lie(b, (.20, -2.05, zz + .255), (.72, -2.05, zz + .255), .098, seed=41); lie(b, (.20, -2.25, zz + .24), (.72, -2.25, zz + .24), .085, 'net42', seed=42)
    boxy(b, (-1.35, .72, z + .14), (.22, .95, .27), m); boxy(b, (1.35, 1.05, z + .11), (.22, .60, .21), m); shovel(b, 1.35, .30, z + .035); pick(b, -1.34, -.45, z + .035); [b.lathe([(.055, 0), (.075, .02), (.165, .025), (.18, .005), (.235, .003), (.237, .02), (.237, .075), (.23, .088), (.185, .088), (.165, .06), (.09, .05), (.06, .08), (1e-5, .08)], 'tyre42', 28, T(sx * 1.225, -2.40 + dy, z + .006)) for sx, dy in ((1, 0), (-1, 0))]; cable(b, [(1.12, 2.45, z + .016), (1.12, 1.8, z + .016), (1.22, 1.66, z + .016), (1.36, 1.8, z + .016), (1.36, 2.45, z + .016)], .013); boxy(b, (-1.22, 2.05, z + .10), (.38, .54, .19), m)
    for sx in (-1, 1): b.lathe([(1e-5, -.06), (.035, -.055), (.04, 0), (.058, .02), (.055, .024), (1e-5, .0)], 'iron', 14, T(sx * 1.30, 2.56, z + .11), True, 'Y'); b.box((sx * 1.30, 2.54, z + .05), (.035, .035, .10), m)
    b.lathe([(.82, L(DK) - .01), (.88, L(DK) - .01), (.88, L(DK) + .018), (.84, L(DK) + .024)], m, 48, T(0, .12, 0)); g.part('hull', b, sharp=28)
    g.mark('exhaust', (.54, -3.0, L(1.34))); g.mark('engine', (0, -1.8, L(1.66))); g.mark('turret', (0, .12, L(DK) + .02)); g.mark('driver', (-.55, 1.6, L(1.45))); g.views = [((5.0, 5.9, 2.7), (0, .1, .2), 50, (1500, 900)), ((-4.6, -5.8, 3.2), (0, -.2, .2), 50, (1500, 900)), ((-2.4, 5.2, 1.8), (-.1, 1.7, .4), 44, (1300, 800))]; g.finish(tp=0)
def top_panzer4():
    L = lambda h: h - P4; H = .62; o = (0, .12, L(1.70)); ol = [(.86, .94), (.97, .90), (1.05, .30), (1.05, -.18), (.88, -.72), (.66, -1.02), (.40, -1.12)]
    g, M, P, b, wall = turret_de('panzer4_top', P4, 'panzer4', 'panzer4_t', o, ol, H, .13, (.94,), 0, 0, 0, 0); m = 'panzer4'
    for sx in (-1, 1): doors(b, P, wall, 'panzer4_t', ((1.055, -.14), (.90, -.66)), sx); visor(b, face(P(*wall(sx * 1.02, .52, .40)), (sx, .14, .2)), .17, .08, m); b.tube(curve([P(sx * .66, .40 - .05, H - .02), P(sx * .66, .355, H + .05), P(sx * .66, .445, H + .05), P(sx * .66, .45, H - .02)], 4), .013, m, 7)
    cupola(b, P, M, 0, -.60, H + .0, .37, .27)
    # rounded box on the turret's back, rolls on it
    b.loft([ringz(ccw([(-.70, -1.12), (.70, -1.12), (.76, -1.30), (.60, -1.52), (.30, -1.62), (-.30, -1.62), (-.60, -1.52), (-.76, -1.30)]), z_) for z_ in (.08, .47)] + [ringz(ccw([(x * .97, -1.12 + (y + 1.12) * .97) for x, y in ((-.70, -1.12), (.70, -1.12), (.76, -1.30), (.60, -1.52), (.30, -1.62), (-.30, -1.62), (-.60, -1.52), (-.76, -1.30))]), .485)], m, False, M=M); b.box(P(0, -1.36, .492), (1.36, .42, .012), m, ch=.004); [b.box(P(sx * .42, -1.625, .42), (.06, .03, .12), 'iron', (0, 0, sx * -18), ch=.005) for sx in (-1, 1)]; lie(b, P(-.60, -1.34, .60), P(.58, -1.34, .60), .10, seed=44, straps=(.2, .5, .8))
    b.lathe([(.13, H - .01), (.13, H + .03), (.10, H + .06), (1e-5, H + .065)], 'cast_de', 24, M @ T(.46, .02, 0)); b.box(P(-.48, .28, H + .015), (.36, .36, .026), m, ch=.006); b.box(P(.46, .48, H + .012), (.24, .24, .022), m, ch=.006); [bolt(b, P(x, .74, H - .004), (0, 0, 1), .014, m) for x in np.linspace(-.6, .6, 8)]
    pv = (0, .80, .31); b.loft([[P(x * k, y, .31 + z * k) for x, z in ((-.80, -.265), (.80, -.265), (.745, .235), (-.745, .235))] for k, y in ((1.02, .80), (1.0, .985), (.98, .997))], m, False); [b.lathe([(.022, 0), (1e-5, .001)], 'black', 10, aim(P(x, .998, .42), (0, 1, 0))) for x in (-.60, .60)]; [visor(b, face(P(sx * .60, .997, .36), (0, 1, 0)), .16, .08, m) for sx in (-1, 1)]; g.part('turret', b, o, sharp=28)
    twin(b, P, 0, -.60, .28, .5, H + .275, m, g, round_=.275)
    Q = M @ T(*pv); b = MB(); arc = [(math.cos(a) * .30 + .02, math.sin(a) * .30) for a in np.linspace(-.90, .90, 13)]; b.loft([[(x, y * k, z * k) for y, z in arc + [(.16, .20), (.16, -.20)]] for x, k in ((-.40, .95), (-.385, 1), (.385, 1), (.40, .95))], 'cast_de', False, M=Q)
    b.lathe([(.165, .30), (.165, .40), (.140, .44), (.128, .46), (.128, .86), (.115, .88), (1e-5, .88)], 'cast_de', 28, Q, True, 'Y'); [b.lathe([(.129, y - .014), (.137, y - .012), (.137, y + .012), (.129, y + .014)], m, 26, Q, True, 'Y') for y in (.52, .80)]; b.lathe([(.040, .29), (.040, .38), (.028, .385), (.018, .385), (.018, .56), (1e-5, .56)], 'blued_old', 14, Q @ T(.27, 0, .02), True, 'Y'); b.lathe([(.030, .29), (.030, .36), (.018, .361), (1e-5, .34)], 'black', 14, Q @ T(-.27, 0, .05), True, 'Y'); g.part('gun', b, P(*pv), parent='turret')
    b = MB(); b.lathe([(1e-5, .70), (.082, .70), (.082, 1.30), (.074, 1.32), (.068, 1.9), (.058, 2.56), (.058, 2.62), (.070, 2.64), (.108, 2.68), (.122, 2.74), (.118, 2.80), (.090, 2.85), (.066, 2.87), (.066, 2.89), (.040, 2.892), (.040, 2.6), (1e-5, 2.6)], m, 28, Q, True, 'Y'); [b.box(tuple(Q @ V((sx * .104, 2.75, 0))), (.040, .070, .110), 'black', ch=.006) for sx in (-1, 1)]; g.part('barrel', b, P(*pv), parent='gun')
    g.mark('muzzle', P(0, pv[1] + 2.90, pv[2]), parent='barrel'); g.mark('coax', P(.27, pv[1] + .57, pv[2] + .02), parent='gun'); g.mark('hatch', P(0, -.60, H + .37), parent='turret'); g.views = [((4.0, 4.4, 2.6), (0, .8, 1.2), 50, (1400, 800)), ((-3.4, -3.6, 3.0), (0, 0, 1.2), 48, (1400, 800)), ((-3.8, 1.5, 1.6), (0, .4, 1.25), 48, (1400, 700))]; g.finish(tp=0)
def gear_panzer4():
    g = Gun('gear_panzer4', SMALL, S); m = 'gear_de'; b = MB()
    for sx in (-1, 1): disc(b, .235, sx * .040, sx * .130, .034, .066, m, sx, 32, dish=.028)
    b.lathe([(.066, -.05), (.066, .05)], m, 16, RX); g.part('wheel', b)
    b = MB(); [disc(b, .125, sx * .040, sx * .110, .018, .038, m, sx, 24, dish=.012, bolts=0) for sx in (-1, 1)]; g.part('roller', b, (0, .55, 0), shift=True)
    b = MB(); [spoked(b, sx * .085, .320, m, sx, 7, .070, .085) for sx in (-1, 1)]; b.lathe([(.07, -.09), (.07, .09)], m, 18, RX); g.part('idler', b, (0, 1.25, 0), shift=True)
    b = MB(); [toothed(b, sx * .105, .345, 20, m, sx, .038, holes=10, hub=.12, dish=.024) for sx in (-1, 1)]; b.lathe([(.14, -.11), (.14, .11)], m, 24, RX); g.part('sprocket', b, (0, 2.10, 0), shift=True)
    # pair of wheels on a swinging frame with a leaf spring. Middle = pivot on the hull, wheels at +-.25, .10 lower
    b = MB()
    for sx in (-1, 1): x = sx * .150; b.prism([(-.30, -.13), (-.24, -.17), (-.06, -.06), (.06, -.06), (.24, -.17), (.30, -.13), (.27, -.05), (.10, .07), (-.10, .07), (-.27, -.05)], .026, m, T(x, 0, 0), ch=.005); [b.lathe([(.05, 0), (.05, .022), (1e-5, .026)], m, 14, T(x, y, z) @ sideM(sx)) for y, z in ((0, .0), (.25, -.11), (-.25, -.11))]
    for i in range(6): l = .30 - i * .034; b.loft([[(sx * .035, q * l, .055 + i * .013 + (q * l) ** 2 * -.35 + dz) for sx, dz in ((-1, 0), (1, 0), (1, .0105), (-1, .0105))] for q in np.linspace(-1, 1, 7)], 'iron', False)
    b.box((0, 0, .10), (.10, .10, .10), m, ch=.01); b.tube([(-.15, 0, 0), (.15, 0, 0)], .045, m, 14); [b.tube([(-.13, sy * .25, -.11), (.13, sy * .25, -.11)], .028, m, 10) for sy in (-1, 1)]; g.part('bogie', b, (0, 2.85, 0), shift=True)
    b = MB(); link3(b, None, 'track42'); g.part('link', b, (0, 3.5, 0), shift=True); g.views = GV; g.finish(tp=0)
if __name__ == '__main__': n = sys.argv[sys.argv.index('--') + 1]; globals()['top_' + n[:-4] if n.endswith('_top') else n]()
