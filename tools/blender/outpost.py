"""What tells of the night at the outpost on Kidney Ridge: British six-pounders, one still whole and one knocked out, a burnt carrier; and what stands about at the halt: sleepers in stacks, a luggage trolley, a water cart, tyres and jacks of the lorry men.
Run: FF_SUMMER=1 tools/blender/build.sh outpost.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from war44 import *
from alamein import *
def small(name, sky=.78): s = Set(name); s.sky = sky; return s
def six(b, m='uksand', wheels=(True, True), droop=-2, twist=0, trail=(27, 27), iron='iron'):
    """British six-pounder in its own frame: muzzle towards +x, axle at x = 0. Low and long, the shield wavy along its top."""
    r, yw, h = .43, .80, .46; b.tube([(0, -yw + .08, r), (0, yw - .08, r)], .05, m, 8); b.box((-.02, 0, h + .04), (.52, .46, .16), m, ch=.03); [gunwheel(b, T(0, sy * yw, r) @ T(rz=0 if sy > 0 else 180), r, .20, m) for sy, ok in zip((-1, 1), wheels) if ok]; ends = []
    for sy, a in zip((-1, 1), trail):
        d = V((-math.cos(math.radians(a)), sy * math.sin(math.radians(a)), 0)); p = V((-.18, sy * .20, h)); e = p + d * 2.35 - V((0, 0, h - .10)); strut(b, p, e, .10, .13, m); b.box(e[:], (.09, .30, .30), iron, (0, 20, math.degrees(math.atan2(-d.y, -d.x))), ch=.01); q = p.lerp(e, .86); b.tube([(q + V((0, 0, .06)))[:], (q + d * -.10 + V((0, 0, .17)))[:], (p.lerp(e, .76) + V((0, 0, .08)))[:]], .012, iron, 5); ends.append(e)
    G = T(.02, 0, h + .27, rz=twist) @ T(ry=-droop); L = 2.55; b.box((-.05, 0, -.02), (1.45, .20, .17), m, ch=.03, M=G); b.box((-.66, 0, .11), (.40, .24, .25), iron, ch=.02, M=G); b.box((-.88, 0, .11), (.07, .13, .15), 'dark', M=G); b.tube([(-.5, 0, .11), (.25, 0, .11), (.26, 0, .11), (L, 0, .11)], [.095, .09, .062, .044], m, 12, M=G); b.lathe([(.044, 0), (.058, .01), (.058, .05), (.03, .05), (.03, -.10), (0, -.10)], iron, 12, G @ T(L, 0, .11, ry=90)); b.tube([(-.35, .17, .02), (-.75, .24, .02)], .022, iron, 6, M=G); b.box((-.35, -.18, .20), (.16, .05, .09), 'dark', M=G)
    n = 14; y = lambda k: -(yw + .16) + 2 * (yw + .16) * k / n; bend = lambda v: .30 - .16 * max(0, abs(v) - .45); zt = lambda v: h + .50 + .035 * math.sin(v * 11) - .10 * max(0, abs(v) - .62)
    for k in range(n):
        a, e = y(k), y(k + 1)
        if abs((a + e) / 2) < .13: z0a = h + .52
        else: z0a = h - .16
        f = [(bend(a), a, z0a), (bend(e), e, z0a), (bend(e) - .10, e, zt(e)), (bend(a) - .10, a, zt(a))]; quad(b, f, m); quad(b, [(p[0] - .014, p[1], p[2]) for p in f[::-1]], m); quad(b, [f[3], f[2], (f[2][0] - .014, f[2][1], f[2][2]), (f[3][0] - .014, f[3][1], f[3][2])], m)
    return G
def al_tykki():
    """Six-pounder that held out: spent cases behind it, a net pulled off the barrel."""
    s = small('al_tykki'); b = MB(); six(b, droop=-1); s.put(b, 'tykki', 'panel', 'steel', [box(.02, 0, .52, .42, .92, .46), box(1.4, 0, .86, 1.2, .07, .08), box(-1.3, 0, .24, 1.1, .75, .14)], hp=360); q = random.Random(2); b = MB(); [shell(b, T(-1.5 + q.uniform(-.7, .4), q.uniform(-.5, .5), .045, rz=q.uniform(0, 360)), .44, .040) for _ in range(9)]; s.put(b, 'hylsyt', 'window', 'brass', [box(-1.6, 0, .05, .7, .5, .05)], ghost=True, hp=30); return s
def al_tykki_r():
    """The other one took a direct hit: one wheel off, shield bent and black, barrel in the sand."""
    s = small('al_tykki_r'); b = MB(); q = b.M; F = T(0, 0, -.05, rx=15); b.M = F; six(b, 'soot', (False, True), 8, -9, (34, 15), 'rust'); [hole(b, p, (1, 0, .1), r) for p, r in (((.31, .5, .7), .05), ((.30, -.44, .62), .03), ((.31, .3, .86), .025))]; b.M = q; s.put(b, 'tykki', 'panel', 'steel', [mbox(F, (.02, 0, .5), (.42, .88, .44)), mbox(F, (1.3, -.2, .66), (1.1, .12, .10)), mbox(F, (-1.3, 0, .24), (1.0, .6, .14))], hp=340)
    b = MB(); gunwheel(b, T(.9, -1.7, .10, rx=86, rz=20), .43, .20, 'soot'); [b.box((x, y, .03), (l, .24, .015), 'soot', (5, -6, a)) for x, y, l, a in ((1.7, .9, .45, 40), (-.9, -1.5, .3, 110), (.4, 1.6, .25, 10))]; s.put(b, 'pyora', 'panel', 'rubber', [box(.9, -1.7, .10, .4, .4, .10)], hp=60); return s
def band(b, pts, w, mat, y, t=.03, M=None):
    """Closed track of flat links round its wheels."""
    n = len(pts); cx = sum(p[0] for p in pts) / n; cz = sum(p[1] for p in pts) / n
    for i in range(n):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % n]; L = math.hypot(x1 - x0, z1 - z0); m = max(1, round(L / .13)); ang = math.degrees(math.atan2(z1 - z0, x1 - x0))
        for k in range(m): u = (k + .5) / m; b.box((x0 + (x1 - x0) * u, y, z0 + (z1 - z0) * u), (L / m * .84, w, t), mat, (0, -ang, 0), ch=0, grain=0, M=M)
def al_carrier():
    """Universal Carrier, burnt out: a tin tub on tracks, open on top, one track run off."""
    s = small('al_carrier', .72); b = MB(); m, k = 'soot', 'rust'
    def plate(p, mat=m, t=.02): quad(b, p, mat, cell=.6); c = (V(p[1]) - V(p[0])).cross(V(p[3]) - V(p[0])).normalized() * t; quad(b, [(V(q) - c)[:] for q in p[::-1]], mat, cell=.6)
    ybox(b, -1.55, 1.45, -.72, .72, .34, .40, m, ch=0); [plate([(-1.62, sg * .74, .36), (1.35, sg * .74, .36), (1.62, sg * .74, .74), (-1.62, sg * .74, .74)][::1 if sg < 0 else -1]) for sg in (-1, 1)]
    for sg in (-1, 1):
        o = 1 if sg < 0 else -1; plate([(-1.72, sg * 1.02, .72), (.55, sg * 1.02, .72), (.55, sg * .98, 1.36), (-1.72, sg * .98, 1.28)][::o]); plate([(.55, sg * 1.02, .72), (1.58, sg * 1.02, .72), (1.42, sg * .98, 1.02), (.55, sg * .98, 1.36)][::o]); quad(b, [(-1.72, sg * .74, .74), (1.6, sg * .74, .74), (1.6, sg * 1.02, .74), (-1.72, sg * 1.02, .74)][::-o], m); plate([(-1.72, sg * .34, .74), (-.10, sg * .34, .74), (-.10, sg * .34, 1.30), (-1.72, sg * .34, 1.24)][::-o], k)
    plate([(1.62, .74, .74), (1.62, -.74, .74), (1.35, -.74, .36), (1.35, .74, .36)][::-1]); plate([(1.60, -1.02, .74), (1.60, 1.02, .74), (1.10, .99, 1.12), (1.10, -.99, 1.12)]); plate([(1.10, -.99, 1.12), (1.10, .34, 1.12), (1.00, .34, 1.42), (1.00, -.97, 1.42)]); plate([(1.10, .34, 1.10), (1.10, .99, 1.10), (1.04, .97, 1.24), (1.04, .34, 1.24)]); plate([(-1.72, 1.0, .74), (-1.72, -1.0, .74), (-1.72, -.98, 1.28), (-1.72, .98, 1.28)]); plate([(-1.62, .74, .36), (-1.62, -.74, .36), (-1.72, -.74, .76), (-1.72, .74, .76)])
    ybox(b, -1.55, -.12, -.31, .31, .40, 1.12, k, ch=.03); [b.box((-1.3 + .2 * i, 0, 1.13), (.08, .5, .02), 'dark', ch=0) for i in range(5)]; b.box((.45, -.45, .62), (.08, .5, .5), k, (0, -12, 0)); b.box((.25, -.45, .48), (.42, .5, .08), k); b.box((.45, .5, .62), (.08, .45, .5), k, (0, -12, 0)); b.tube([(.78, -.45, .66), (.70, -.45, .98)], .018, 'iron', 6); b.lathe([(.17, 0), (.19, .012), (.17, .024), (.17, 0)], 'iron', 14, T(.69, -.45, .99, ry=-22)); b.box((1.09, -.44, 1.27), (.03, .34, .10), 'dark', (0, -18, 0), ch=0); b.tube([(1.02, .62, 1.20), (1.62, .66, 1.32)], .022, 'iron', 6)
    # paint left in places, rust where it burnt hottest, rivets, straps, what hung on the outside
    q = random.Random(11)
    def side(x, z, sg, d=.012): f = min(1, max(0, (z - .72) / .60)); return (x, sg * (1.02 - .04 * f + d), z)
    def blot(cx, cz, rx, rz, sg, mat, d): n = 11; P = []; [P.append((cx + rx * math.cos(a) * w, cz + rz * math.sin(a) * w)) for i in range(n) for a, w in ((2 * math.pi * i / n, q.uniform(.68, 1.12)),)]; P = [side(max(-1.70, min(1.50, x)), max(.735, min(1.27 if x < .5 else 1.30 - (x - .5) * .36, z)), sg, d) for x, z in P]; c = side(cx, cz, sg, d); [b.add([c, P[i], P[(i + 1) % n]], [(0, 1, 2) if sg < 0 else (2, 1, 0)], [[(c[0], c[2]), (P[i][0], P[i][2]), (P[(i + 1) % n][0], P[(i + 1) % n][2])]], mat, False, b.M) for i in range(n)]
    for sg in (-1, 1):
        for cx, cz, rx, rz, mat, d in ((-1.30, 1.06, .42, .22, 'uksand', .006), (.95, .90, .50, .16, 'uksand', .006), (-.35, .84, .50, .11, 'uksand', .007), (-.62, 1.10, .46, .17, 'rust', .009), (.28, 1.02, .24, .26, 'rust', .010), (-1.52, .82, .20, .10, 'rust', .011), (1.22, .80, .22, .07, 'rust', .011)): blot(cx + q.uniform(-.12, .12), cz, rx, rz, sg, mat, d)
        for x in (-1.69, -1.05, -.42, .20, .56): b.box(side(x, 1.0, sg, .012), (.045, .014, .54), k, (sg * -4 if sg else 0, 0, 0), ch=0); [b.lathe([(.013, 0), (.009, .010), (0, .013)], 'iron', 5, T(*side(x, z, sg, .018), rx=-90 * sg)) for z in (.78, .90, 1.02, 1.14, 1.24)]
        [b.lathe([(.012, 0), (.008, .010), (0, .012)], 'iron', 5, T(*side(-1.60 + .16 * i, .765, sg, .008), rx=-90 * sg)) for i in range(20)]
        b.box(side(-1.18, .90, sg, .10), (.70, .17, .24), 'soot' if sg < 0 else 'uksand', ch=.015); b.box(side(-1.18, 1.03, sg, .10), (.72, .19, .025), k, ch=.006); b.tube([side(-.30, 1.18, sg, .05), side(.46, 1.20, sg, .05)], .016, k, 6); b.box(side(-.40, 1.18, sg, .05), (.24, .03, .17), 'iron', ch=.006)
    [b.box((1.40, y, .93), (.30, .02, .012), k, (0, 38, 0), ch=0) for y in (-.62, -.05, .48)]; [b.lathe([(0, .0), (.075, .0), (.085, .05), (.07, .09), (0, .09)], k, 10, T(1.52, y, .90, ry=70)) for y in (-.86, .86)]; [b.tube([(1.60, y, .62), (1.72, y, .60), (1.72, y, .52), (1.62, y, .50)], .018, 'iron', 6) for y in (-.45, .45)]
    b.tube([(-.2, .20, 1.13), (-1.0, .26, 1.18), (-1.78, .26, 1.16), (-1.92, .26, 1.10)], .038, k, 8); b.box((-1.80, -.45, 1.02), (.16, .52, .34), 'uksand', ch=.02); [b.box((-1.81, -.62 + .17 * i, 1.24), (.13, .14, .10), k, (0, 0, q.uniform(-8, 8)), ch=.01) for i in range(3)]; [hole(b, p_, (0, -1, 0), r_) for p_, r_ in ((side(-.10, 1.06, -1, .014), .055), (side(.72, .92, -1, .014), .03))]
    for sg in (-1, 1):
        y = sg * .87
        ybox(b, -1.66, 1.50, *sorted((sg * .74, sg * 1.04)), .725, .745, k, ch=0)
        for x, z, r in ((-1.42, .52, .27), (-.72, .29, .245), (-.16, .29, .245), (.72, .29, .245), (1.40, .55, .22)): b.lathe([(0, -.05), (.07, -.07), (r - .07, -.05), (r - .06, -.08), (r, -.08), (r, .08), (r - .06, .08), (r - .07, .05), (.07, .07), (0, .05)], 'rust' if r > .25 else 'soot', 16, T(x, y, z, rx=90))
        if sg > 0: band(b, [(-1.42, .80), (-1.64, .70), (-1.70, .50), (-1.60, .30), (-.95, .035), (.90, .035), (1.52, .36), (1.63, .56), (1.54, .74), (1.40, .78)], .24, 'rust', y)
    s.put(b, 'runko', 'fixed', 'steel', [box(-.05, 0, .55, 1.62, .74, .20), box(-.60, 0, .95, 1.10, .32, .20), *[box(-.10, sg * .98, 1.02, 1.55, .05, .30) for sg in (-1, 1)], box(1.18, 0, .98, .22, .98, .32), box(-1.70, 0, 1.0, .04, .98, .28), *[box(0, sg * .88, .36, 1.65, .13, .34) for sg in (-1, 1)]])
    b = MB(); q = random.Random(4); [b.box((-1.9 + .13 * i, -1.25 - .5 * math.sin(i * .16) + .02 * q.random(), .02 + .012 * math.sin(i)), (.11, .24, .03), 'rust', (0, 0, -18 + 3.0 * i * .5), ch=0) for i in range(24)]; s.put(b, 'tela', 'window', 'steel', [box(-.4, -1.35, .03, 1.5, .4, .03)], ghost=True, hp=200); return s
def al_polkyt():
    """Sleepers in a stack, crosswise: breast high."""
    b = MB(); q = random.Random(6); B = [box(0, 0, .56, 1.28, 1.12, .56)]
    for lay in range(6):
        n = 6 if lay < 5 else 3
        for i in range(n): u = -.98 + .39 * i + q.uniform(-.02, .02); w = (2.5 + q.uniform(-.05, .05), .24, .15); b.box((q.uniform(-.05, .05), u, .10 + lay * .165) if lay % 2 == 0 else (u * 1.05, q.uniform(-.05, .05), .10 + lay * .165), w, 'creosote', (0, 0, q.uniform(-1.5, 1.5) + (90 if lay % 2 else 0)), ch=.012)
    [b.box((x, y, .09), (2.5, .24, .15), 'creosote', (0, 0, a), ch=.012) for x, y, a in ((.2, -1.55, 4), (-.3, 1.62, -7))]; return one('al_polkyt', b, 'log', B, kind='fixed')
def al_karry():
    """Luggage trolley of the railway with the trunks of somebody who missed the last train."""
    s = small('al_karry'); b = MB(); W_, D_ = 1.9, .9; [ybox(b, -W_ / 2 + .19 * k + .005, -W_ / 2 + .19 * (k + 1) - .005, -D_ / 2, D_ / 2, .46, .50, 'planks', ch=0) for k in range(10)]; [ybox(b, -W_ / 2, W_ / 2, sg * .36 - .04, sg * .36 + .04, .38, .46, 'greentrim') for sg in (-1, 1)]; [b.lathe([(.05, -.03), (.15, -.02), (.19, -.03), (.21, -.03), (.21, .03), (.19, .03), (.15, .02), (.05, .03), (.05, -.03)], 'rust', 14, T(x, sg * .40, .21, rx=90)) for x in (-.62, .62) for sg in (-1, 1)]; [b.tube([(x, -.40, .21), (x, .40, .21)], .02, 'iron', 5) for x in (-.62, .62)]
    b.tube([(-.95, -.40, .48), (-1.0, -.40, 1.18), (-1.0, .40, 1.18), (-.95, .40, .48)], .024, 'iron', 6); b.tube([(-.98, -.40, .85), (-.98, .40, .85)], .018, 'iron', 5); b.tube([(.95, 0, .42), (1.55, .06, .10)], .02, 'iron', 5); s.put(b, 'karry', 'panel', 'wood', [box(0, 0, .30, .98, .45, .22)], hp=80)
    for i, (x, y, z, w, d, h, a, m) in enumerate(((-.45, .02, .50, .80, .52, .42, 4, 'leather'), (.36, -.05, .50, .72, .56, .34, -6, 'darkwood'), (.32, -.02, .84, .56, .38, .20, 11, 'leather'), (-.42, 0, .92, .50, .36, .30, -12, 'wicker'))):
        M = T(x, y, z, rz=a); b = MB(); b.box((0, 0, h / 2), (w, d, h), m, ch=.03, M=M); [b.box((u * w, 0, h / 2), (.035, d + .012, h + .012), 'brass' if m == 'darkwood' else 'dark', ch=0, M=M) for u in (-.3, .3)]; b.tube([(-.07, -d / 2, h * .6), (-.06, -d / 2 - .04, h * .56), (.06, -d / 2 - .04, h * .56), (.07, -d / 2, h * .6)], .010, 'dark', 5, M=M); s.put(b, f'laukku{i}', 'panel', 'wood', [mbox(M, (0, 0, h / 2), (w / 2, d / 2, h / 2))], hp=22)
    return s
def al_renkaat():
    """The lorry men's corner: tyres in a pile, a jack, an axle on blocks, a tarpaulin on the sand."""
    s = small('al_renkaat'); b = MB(); tyre = lambda M, r=.44: b.lathe([(r - .16, -.10), (r - .03, -.115), (r, -.07), (r, .07), (r - .03, .115), (r - .16, .10), (r - .16, -.10)], 'rubber', 18, M=M); [tyre(T(-.7 + .03 * k, .02 * (-1) ** k, .12 + .225 * k)) for k in range(4)]; [tyre(T(-.02, .62, .12 + .225 * k)) for k in range(2)]; tyre(T(-.10, -.18, .42, rx=68, rz=80)); s.put(b, 'renkaat', 'panel', 'rubber', [box(-.68, 0, .45, .40, .40, .45), box(-.02, .62, .22, .40, .40, .22)], hp=140)
    b = MB(); [ybox(b, x - .14, x + .14, -.3, .3, z, z + .15, 'wood') for x in (1.0, 2.2) for z in (0, .155)]; b.tube([(.6, 0, .40), (2.6, 0, .40)], .055, 'rust', 8); b.sphere((1.6, 0, .40), .17, 'rust', 10, 7); tyre(T(2.62, 0, .44, ry=90)); s.put(b, 'akseli', 'panel', 'steel', [box(1.6, 0, .30, 1.0, .16, .28), box(2.62, 0, .44, .12, .42, .44)], hp=160)
    b = MB(); grid(b, .3, 2.7, -1.5, -.35, lambda x, y: .025 + .03 * math.sin(x * 5) * math.sin(y * 6) ** 2, 'burlap', 7, 4); b.box((.9, -.9, .10), (.42, .22, .16), 'tankred', (0, 0, 12), ch=.01); [b.box((1.5 + .16 * k, -.85 + .07 * k, .055), (.03, .30, .02), 'steel', (0, 0, 20 * k), ch=0) for k in range(4)]; b.lathe([(.09, 0), (.10, .02), (.05, .06), (.045, .24), (.06, .25), (.06, .28), (0, .28)], 'iron', 9, T(2.2, -.7, .03)); s.put(b, 'kangas', 'window', 'canvas', [box(1.5, -.9, .06, 1.2, .55, .08)], ghost=True, hp=40); return s
def al_vesikarry():
    """Two-wheeled water cart with its barrel, resting on its shafts."""
    s = small('al_vesikarry'); b = MB(); F = T(0, 0, 0, ry=7); [cartwheel(b, 0, sg * .78, .58) for sg in (-1, 1)]; b.tube([(0, -.78, .58), (0, .78, .58)], .04, 'iron', 6); [strut(b, (-.95, sg * .42, .80), (2.45, sg * .46, .12), .07, .09, 'greentrim') for sg in (-1, 1)]; [ybox(b, x - .05, x + .05, -.52, .52, .72, .80, 'wood', F) for x in (-.62, .62)]; R_ = [.36, .42, .45, .45, .42, .36]; X = [-.78, -.5, -.18, .18, .5, .78]
    M = F @ T(0, 0, 1.20) @ T(ry=90); b.lathe([(0, X[0] + .03), *[(r, x) for r, x in zip(R_, X)], (0, X[-1] - .03)], 'dgbox', 16, M); [b.lathe([(r + .004, x - .025), (r + .012, x - .025), (r + .012, x + .025), (r + .004, x + .025)], 'rust', 16, M) for r, x in ((.37, -.72), (.44, -.28), (.44, .28), (.37, .72))]; b.tube([(-.80, 0, 1.0), (-.92, 0, .98), (-.92, 0, .90)], .02, 'brass', 6, M=F); b.lathe([(.11, 0), (.12, .06), (0, .07)], 'dgbox', 9, F @ T(0, 0, 1.64)); b.lathe([(.12, 0), (.15, .28), (.13, .27), (.11, .02), (0, .02)], 'tinsand', 11, T(-1.05, .05, 0)); s.put(b, 'karry', 'panel', 'wood', [mbox(F, (0, 0, 1.18), (.80, .42, .44)), box(0, .78, .58, .56, .05, .56), box(0, -.78, .58, .56, .05, .56), mbox(T(.75, 0, .47, ry=11), (0, 0, 0), (1.7, .5, .06))], hp=110); return s
if __name__ == '__main__': main('outpost', [al_tykki, al_tykki_r, al_carrier, al_polkyt, al_karry, al_renkaat, al_vesikarry])
