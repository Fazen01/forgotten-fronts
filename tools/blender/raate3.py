"""What is left of the column on the winter road: an armoured car, a tracked tractor, guns, a staff bus and a mobile workshop, snowed in where they stopped. All of them face +y like the other wrecks.
Run: tools/blender/build.sh raate3.py <names>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from raate2 import *
from raate2 import ring2, snowon
from wrecks import hulk, bank, FRONT, REAR
from army import wheel as spokewheel
DOWN = lambda: T(rz=-90)
def shell(b, P, mat='olive', ends=True):
    """Armour from its outline seen from the side: P = (x, z, half width there), going round clockwise as seen from the right (-y)."""
    n = len(P); v = [(x, -w, z) for x, z, w in P] + [(x, w, z) for x, z, w in P]; c = (sum(p[0] for p in P) / n, sum(p[1] for p in P) / n, sum(p[2] for p in P) / n); v += [(c[0], -c[2], c[1]), (c[0], c[2], c[1])]; f = []
    for i in range(n): j = (i + 1) % n; f += [(i, j, 2 * n), (j + n, i + n, 2 * n + 1), (j, i, i + n, j + n)]
    a = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); f = f if a > 0 else [g[::-1] for g in f]; b.add(v, f, autouv(v, f), mat, False)
def rivets(b, p, q, n, r=.012, mat='olive'):
    p, q = V(p), V(q); [b.box(p.lerp(q, (i + .5) / n)[:], (r * 2, r * 2, r * 2), mat, ch=0) for i in range(n)]
def ba10():
    """Six-wheeled armoured car BA-10. Its hatch is open, one door hangs, a tyre is flat."""
    s = Set('ba10'); b = MB(); o = 'olive'; q = random.Random(3)
    [b.box((-.1, sy * .4, .52), (4.3, .1, .16), 'iron') for sy in (-1, 1)]
    shell(b, [(2.12, .62, .34), (2.2, .72, .36), (2.16, 1.08, .36), (2.02, 1.17, .34), (.98, 1.34, .56), (.98, .6, .58)])
    shell(b, [(1.0, .5, .66), (1.02, 1.32, .66), (.78, 1.72, .62), (.62, 1.8, .60), (-.32, 1.8, .68), (-.42, 1.62, .76), (-1.62, 1.62, .76), (-2.06, 1.22, .74), (-2.12, .72, .72), (-1.9, .5, .7)])
    # bonnet flaps, grille, visor, machine gun in its ball beside the driver
    for sy in (-1, 1): b.box((1.52, sy * .42, 1.0), (.8, .02, .3), o, (0, 5, -11.5 * sy), ch=.01); [b.box((1.3 + k * .13, sy * (.475 - k * .026), .95), (.05, .015, .2), 'dark', (0, 0, -11.5 * sy), ch=0) for k in range(4)]; b.lathe([(0, -.08), (.07, -.07), (.11, 0), (.11, .03), (.1, .035)], o, 14, M=T(2.1, sy * .56, 1.02, ry=90)); b.lathe([(.1, .03), (0, -.03)], 'dark' if sy > 0 else 'tinwhite', 14, M=T(2.1, sy * .56, 1.02, ry=90)); b.tube([(2.02, sy * .34, .95), (2.05, sy * .54, .98)], .015, 'iron', 5)
    [b.box((2.2, -.24 + k * .08, .92), (.03, .025, .3), 'iron', ch=0) for k in range(7)]; b.box((2.32, 0, .56), (.05, 1.5, .09), 'iron', (0, 0, 2), ch=.01); b.box((.93, .3, 1.53), (.03, .42, .15), o, (0, -31, 0), ch=.008); b.box((.955, .3, 1.53), (.02, .26, .025), 'dark', (0, -31, 0), ch=0)
    b.lathe([(.12, 0), (.11, .04), (.07, .09), (0, .11)], 'iron', 14, M=T(.9, -.3, 1.5, ry=58)); b.tube([(.94, -.3, 1.52), (1.42, -.3, 1.56)], .018, 'iron', 7)
    # turret with the short 45
    A = T(-.62, 0, 1.6, rz=-24); b.lathe([(.72, 0), (.70, .06), (.60, .46), (.55, .5), (0, .53)], o, 24, M=A); shell_ = [(0, 0)]; b.box((.52, 0, .28), (.3, .46, .32), o, (0, -6, 0), ch=.04, M=A); b.tube([(.6, 0, .28), (.95, 0, .27), (.96, 0, .27), (2.0, 0, .235)], [.075, .07, .045, .034], o, 12, M=A); b.tube([(1.99, 0, .235), (1.9, 0, .238)], [.026, .02], 'dark', 8, M=A); b.tube([(.64, -.15, .3), (.98, -.15, .29)], .016, 'iron', 6, M=A)
    b.lathe([(.27, 0), (.27, .03), (0, .035)], o, 16, M=A @ T(-.2, .22, .52)); b.lathe([(.26, 0), (.26, .025), (0, .03)], o, 16, M=A @ T(-.46, -.24, .76, ry=-78)); b.lathe([(.23, .001), (0, .001)], 'dark', 16, M=A @ T(-.2, -.24, .525)); b.box((.2, 0, .55), (.16, .1, .08), o, ch=.02, M=A); [b.box((math.cos(a) * .665, math.sin(a) * .665, .26), (.02, .16, .03), 'dark', (0, -14, math.degrees(a)), ch=0, M=A) for a in (1.4, -1.4)]
    # doors: the right one is shut, the left one hangs open
    b.box((.45, -.685, 1.12), (.72, .03, .92), o, (0, 0, 0), ch=.012); b.box((.72, -.71, 1.2), (.05, .03, .14), 'iron'); b.box((.45, .672, 1.12), (.66, .02, .86), 'dark', ch=0); b.box((-.36, 0, 0), (.72, .03, .92), o, ch=.012, M=T(.82, .72, 1.1, 3, 0, -62))
    for y in (-.77, .77): rivets(b, (-.5, y, 1.52), (-1.6, y, 1.52), 9); rivets(b, (-.5, y, .72), (-1.9, y, .72), 11)
    # wings, spare wheels that turn along on rough ground, tracks for the rear wheels rolled up on the back
    for sy in (-1, 1):
        a = np.linspace(-.1, 2.9, 8); P = [(1.42 + math.cos(t) * .56, .45 + math.sin(t) * .56) for t in a]; vv = [(p[0], sy * y, p[1]) for p in P for y in (.52, .96)]; ff = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(7)]; uv = [[(k * .2, 0), (k * .2, .4), (k * .2 + .2, .4), (k * .2 + .2, 0)] for k in range(7)]; b.add(vv, ff, uv, o, True); b.add([(p[0], p[1], p[2] - .015) for p in vv], [g[::-1] for g in ff], [u[::-1] for u in uv], o, True)
        b.box((-1.42, sy * .92, 1.02), (1.5, .36, .03), o, ch=.008); b.box((-.62, sy * .92, .9), (.03, .36, .26), o, (0, 24, 0)); b.box((-2.2, sy * .92, .9), (.03, .36, .28), o, (0, -20, 0)); gunwheel(b, T(.2, sy * .84, .68, rz=0 if sy > 0 else 180), .4, .17, o)
        for x in (1.42, -1.0, -1.86): gunwheel(b, T(x, sy * .8, .4, rz=(0 if sy > 0 else 180) + (13 if x > 0 else 0)), .41, .18, o)
        for x in (-1.0, -1.86): gunwheel(b, T(x, sy * .99, .4, rz=0 if sy > 0 else 180), .41, .16, o)
    b.tube([(1.42, -.75, .4), (1.42, .75, .4)], .05, 'iron', 8); [b.tube([(x, -.95, .4), (x, .95, .4)], .06, 'iron', 8) for x in (-1.0, -1.86)]
    [b.box((-1.42 + k * .1, .92, 1.09 + .035 * math.sin(k * 1.3)), (.075, .28, .07), 'iron', (0, 12 * math.sin(k * 2), 0)) for k in range(-5, 6)]; b.box((-1.4, -.92, 1.16), (.7, .28, .24), 'lumber', (0, 0, 3), ch=.01); [wrecks.hole(b, x, z, -1, .765, r) for x, z, r in ((-1.2, 1.2, .022), (-1.05, 1.34, .013), (-.75, .95, .013))]
    snowover(b, lambda X, Y: 1.625, lambda X, Y: .13 - .5 * max(0, -X - 1.45) - .1 * nz(X * 3, Y * 3) - .6 * max(0, X + .95), -1.62, -.5, -.72, .72, .13); snowover(b, lambda X, Y: 1.36 - (X - 1) * .16, lambda X, Y: .08 + .05 * nz(X * 3, Y * 4) - .25 * abs(Y) ** 2 * 3, 1.02, 1.98, -.42, .42, .12); C_ = A @ T(0, 0, .5); snowover(b, lambda X, Y: .035 - .02 * math.hypot(X, Y), lambda X, Y: .10 - .5 * max(0, math.hypot(X, Y) - .38) * 2 - .5 * max(0, .3 - math.hypot(X + .2, Y + .24)), -.55, .55, -.55, .55, .11, C_); [frost(b, -2.1, -.7, sy * .92 - .17, sy * .92 + .17, 1.035, .06, seed=3) for sy in (-1,)]
    bank(b, -2.2, 2.2, -.95, .95, .34, 4, ((.6, 1.7, 1.2),), .7)
    with s.at(DOWN()): s.put(b, 'p', 'fixed', 'steel', [box(1.55, 0, .85, .65, .5, .42), box(-.5, 0, 1.05, 1.6, .74, .66), mbox(A, (0, 0, .26), (.62, .62, .28)), mbox(A, (1.3, 0, .26), (.7, .05, .05)), box(1.42, 0, .5, .5, .95, .48), box(-1.42, 0, .55, .95, 1.05, .52), box(.2, 0, .68, .38, .92, .38)])
    return s
def treads(b, y, w, C, mat='iron', step=.105):
    """Track round its wheels. C = (x, z, r) in the order the track meets them, going round."""
    n = len(C); P = []
    for i in range(n):
        (x0, z0, r0), (x1, z1, r1) = C[i], C[(i + 1) % n]; d = math.dist((x0, z0), (x1, z1)); a = math.atan2(z1 - z0, x1 - x0) + math.acos(max(-1, min(1, (r0 - r1) / d))); P.append((a, i))
    pts = []
    for i in range(n):
        a0 = P[i - 1][0]; a1 = P[i][0]; x, z, r = C[i]
        while a1 > a0 + .001: a1 -= 2 * math.pi
        while a1 < a0 - 2 * math.pi: a1 += 2 * math.pi
        if a0 - a1 > math.pi * 1.6: a1 = a0
        m = max(1, int((a0 - a1) * r / .08)); pts += [(x + math.cos(a0 + (a1 - a0) * k / m) * r, z + math.sin(a0 + (a1 - a0) * k / m) * r) for k in range(m + 1)]
    pts.append(pts[0]); L = [0]
    for p, q in zip(pts, pts[1:]): L.append(L[-1] + math.dist(p, q))
    n = round(L[-1] / step)
    for k in range(n):
        u = (k + .5) * L[-1] / n; x = float(np.interp(u, L, [p[0] for p in pts])); z = float(np.interp(u, L, [p[1] for p in pts])); e = .03; x2, z2 = float(np.interp((u + e) % L[-1], L, [p[0] for p in pts])), float(np.interp((u + e) % L[-1], L, [p[1] for p in pts])); b.box((x, y, z), (step * .9, w, .032), mat, (0, -math.degrees(math.atan2(z2 - z, x2 - x)), 0), ch=0)
def komsomolets():
    """Small armoured tractor for the anti-tank guns, two benches back to back behind its cab."""
    s = Set('komsomolets'); b = MB(); o = 'olive'
    shell(b, [(1.62, .42, .52), (1.74, .62, .52), (1.62, .86, .52), (1.16, 1.02, .52), (.98, 1.46, .5), (.86, 1.54, .48), (.36, 1.54, .48), (.28, 1.42, .52), (.28, .36, .52), (1.4, .32, .52)]); shell(b, [(.3, .36, .52), (.3, .8, .52), (-1.62, .8, .52), (-1.7, .6, .52), (-1.5, .36, .52)])
    b.lathe([(.13, 0), (.12, .04), (.07, .1), (0, .12)], 'iron', 14, M=T(1.06, -.22, 1.2, ry=68)); b.tube([(1.12, -.22, 1.22), (1.6, -.22, 1.28)], .018, 'iron', 7); b.box((1.06, .24, 1.27), (.03, .3, .16), o, (0, -20, 0), ch=.01); b.box((1.085, .24, 1.27), (.02, .2, .025), 'dark', (0, -20, 0), ch=0); b.box((.62, .22, 1.555), (.42, .4, .03), o, ch=.008); b.box((.3, -.24, 1.62), (.42, .38, .03), o, (0, 28, 0), ch=.008); b.box((.68, -.24, 1.548), (.34, .36, .004), 'dark', ch=0)
    for sy in (-1, 1):
        y = sy * .74; C = [(1.36, .5, .23), (.72, .27, .24), (.16, .27, .24), (-.5, .27, .24), (-1.12, .34, .27)]; hullC = [(1.36, .5, .24), (-1.12, .36, .28), (-1.06, .30, .30), (.72, .30, .28)]; treads(b, y, .2, [(1.36, .5, .25), (.74, .27, .27), (-1.12, .34, .29)])
        for x, z, r in C: b.lathe([(0, -.07), (r * .4, -.075), (r * .55, -.03), (r * .82, -.03), (r * .84, -.075), (r * .98, -.07), (r * .98, .07), (r * .84, .075), (r * .82, .03), (r * .55, .03), (r * .4, .075), (0, .07)], o if x < 1.3 else 'iron', 16, M=T(x, y, z, rx=90))
        b.box((-.1, sy * .58, .42), (1.5, .08, .1), 'iron'); [b.box((x, sy * .6, .33), (.1, .06, .22), 'iron') for x in (.44, -.8)]; b.box((-.05, sy * .76, .835), (3.1, .34, .025), o, ch=.006); b.box((1.5, sy * .76, .78), (.3, .34, .02), o, (0, 24, 0), ch=.005)
        b.box((-.7, sy * .62, .98), (1.75, .36, .06), 'planks', ch=.01, grain=0); b.box((-.7, sy * .44, 1.22), (1.75, .05, .42), 'planks', (sy * 8, 0, 0), ch=.008, grain=0); [b.box((x, sy * .62, .9), (.05, .3, .12), 'iron') for x in (-1.45, -.7, .05)]; b.lathe([(0, -.07), (.06, -.06), (.095, 0), (.095, .03), (0, .03)], o, 12, M=T(1.58, sy * .4, .98, ry=90))
    b.box((-.7, 0, .95), (1.8, .8, .3), 'olive', ch=.02); b.box((-1.68, 0, .55), (.12, .3, .16), 'iron', ch=.02)
    b.box((-.6, .1, 1.3), (1.3, .6, .34), 'canvas', (4, 0, 5), ch=.12); snowover(b, lambda X, Y: 1.47, lambda X, Y: .09 + .06 * nz(X * 3, Y * 3) - .5 * max(0, abs(Y - .1) - .18), -1.2, .02, -.25, .45, .11); snowover(b, lambda X, Y: 1.015, lambda X, Y: .12 + .07 * nz(X * 3, Y * 5) - .9 * abs(abs(Y) - .66), -1.55, .15, -.8, .8, .1); snowover(b, lambda X, Y: 1.545, lambda X, Y: .07 - .4 * max(0, abs(Y) - .34) - .5 * max(0, .24 - math.hypot(X - .68, Y + .24)), .4, .84, -.46, .46, .08)
    bank(b, -1.6, 1.6, -.8, .8, .36, 9, ((-1.9, 0, .8),), .6)
    with s.at(DOWN()): s.put(b, 'p', 'fixed', 'steel', [box(.95, 0, .95, .62, .52, .6), box(-.7, 0, .75, 1.0, .82, .42), box(-.7, 0, 1.25, .88, .42, .22), box(.0, 0, .42, 1.6, .85, .4)])
    return s
def tykki45():
    """45 mm anti-tank gun, left on the road with its trails open."""
    s = Set('tykki45'); b = MB(); b.M = Matrix.Scale(.82, 4); G, h = cannon(b, 'zis', droop=-1, twist=5, trail=(26, 22)); b.M = I4; [frost(b, -.18, .02, sy * .28 - .3, sy * .28 + .3, 1.04, .05, seed=sy) for sy in (-1, 1)]; [rock(b, (x, y, .02), .3, int(x * 9 + y * 5), (1.4, 1, .5), 'snowcap', 9, 6) for x, y in ((.15, -.62), (-.1, .66), (-2.1, 1.0), (-2.15, -.95))]
    with s.at(DOWN()): s.put(b, 'p', 'fixed', 'steel', [box(-.05, 0, .55, .3, .66, .5), box(1.1, 0, .75, .95, .05, .06), mbox(T(-1.2, .5, .28, rz=-26), (0, 0, 0), (1.0, .07, .1)), mbox(T(-1.2, -.45, .28, rz=22), (0, 0, 0), (1.0, .07, .1))])
    return s
def tykki76():
    """Short regimental gun of 1927 behind its tall shield, on spoked wheels, a limber with shells beside it."""
    s = Set('tykki76'); b = MB(); o = 'olive'; r = .55; [spokewheel(b, T(0, sy * .78, r, rz=0 if sy > 0 else 180), r, .11) for sy in (-1, 1)]; b.tube([(0, -.8, r), (0, .8, r)], .045, 'iron', 8)
    for sy in (-1, 1): strut(b, (.1, sy * .3, .62), (-1.7, sy * .2, .2), .08, .16, o); strut(b, (-1.7, sy * .2, .2), (-2.25, sy * .07, .1), .08, .14, o)
    [b.box((x, 0, .62 - (.1 - x) * .235), (.08, .56 - (.1 - x) * .08, .06), o) for x in (-.4, -1.0, -1.6)]; b.box((-2.28, 0, .1), (.1, .42, .3), 'iron', (0, 20, 0)); G = T(.05, 0, .92, ry=-5, rz=-4); b.box((-.1, 0, 0), (1.3, .26, .2), o, ch=.04, M=G); b.tube([(-.6, 0, .17), (.05, 0, .17), (.06, 0, .17), (.98, 0, .17)], [.115, .11, .085, .07], o, 14, M=G); b.tube([(.975, 0, .17), (.8, 0, .17)], [.05, .04], 'dark', 10, M=G); b.box((-.66, 0, .17), (.16, .25, .25), 'iron', ch=.02, M=G)
    for sy in (-1, 1): z0, z1 = .5, 1.5; c = [(.26, sy * .13, z0), (.24, sy * .82, z0 + .08), (.12, sy * .82, z1 - .22), (.10, sy * .6, z1), (.12, sy * .13, z1)]; c = c if sy > 0 else c[::-1]; b.loft([c, [(p[0] - .014, p[1], p[2]) for p in c]], o, False); frost(b, .05, .15, sy * .36 - .22, sy * .36 + .22, z1, .05, seed=sy)
    b.box((.13, 0, 1.38), (.02, .3, .24), o, (0, 7, 0)); b.box((.24, 0, .58), (.02, .3, .16), o)
    L = T(-1.2, 2.1, 0, rz=35); [spokewheel(b, L @ T(0, sy * .7, r, rz=0 if sy > 0 else 180), r, .11) for sy in (-1, 1)]; b.tube([(0, -.72, r), (0, .72, r)], .045, 'iron', 8, M=L); b.box((0, 0, .95), (.75, 1.1, .6), o, ch=.02, M=L); b.box((-.39, 0, 1.0), (.03, 1.02, .5), o, (0, 0, 0), M=L); pillow(b, -.38, .38, -.55, .55, 1.25, .14, M=L); trunk(b, (L @ V((.3, 0, .62)))[:], (L @ V((2.5, 0, .1)))[:], .05, 'oldcut', 4, 7)
    q = random.Random(2); [b.lathe([(0, 0), (.044, 0), (.044, .3), (.04, .32), (.038, .38), (0, .5)], 'brass', 10, M=T(-1.0 - i * .13, -1.0 + (i % 2) * .16, .06, 90, 0, q.uniform(60, 110))) for i in range(4)]
    for x, y in ((0, -.78), (0, .78), (-2.25, 0), (-1.2, 1.5), (-1.3, 2.7)): rock(b, (x, y, .02), .3, int(x * 9 + y * 5), (1.4, 1.1, .55), 'snowcap', 9, 6)
    with s.at(DOWN()): s.put(b, 'p', 'fixed', 'steel', [box(.12, 0, 1.0, .1, .84, .52), box(.6, 0, 1.12, .5, .07, .08), mbox(T(-1.0, 0, .4, ry=-13), (0, 0, 0), (1.25, .26, .1)), box(0, -.78, .52, .5, .07, .5), box(0, .78, .52, .5, .07, .5), mbox(L, (0, 0, .75), (.5, .72, .5))])
    return s
def van(name, kind, seed):
    """Lorry with a house on it. bus: benches and windows, its officers' map still on the table; shop: a workshop with a stove pipe."""
    s = Set(name); b = MB(); o = 'olive'; bus = kind == 'bus'; hulk(b, bed='full', doors=('shut', 'open') if bus else ('open', 'shut'), wheels={(FRONT, 1): 'flat', (REAR, -1): 'flat'} if bus else {(FRONT, -1): 'flat'}, screen='smashed', seed=seed); X0, X1, Y, Z0, Z1 = -2.7, .04, 1.0, 1.0, 2.62
    n = 14
    wins = [(-2.25, .52), (-1.52, .52), (-.79, .52)] if bus else [(-1.75, .5), (-.7, .5)]
    for sy in (-1, 1):
        for k in range(n):
            x = X0 + (X1 - X0) * (k + .5) / n; w = (X1 - X0) / n; hole = any(abs(x - c) < g / 2 + .02 for c, g in wins)
            for za, ze in (((Z0 + .0, 1.62), (2.2, Z1)) if hole else ((Z0, Z1),)): b.box((x, sy * Y, (za + ze) / 2), (w - .006, .045, ze - za), o, ch=0, grain=2)
        for c, g in wins: [b.box((c + d, sy * (Y + .01), 1.91), (.05, .07, .62), 'oldcut') for d in (-g / 2 - .02, g / 2 + .02)]; [b.box((c, sy * (Y + .01), z), (g + .08, .07, .05), 'oldcut') for z in (1.62, 2.2)]; b.box((c, sy * Y, 1.91), (.03, .03, .56), 'oldcut')
        frost(b, X0, X1, sy * Y - .03, sy * Y + .03, 1.645 if False else Z1 + .02, .03, seed=seed)
    b.box((X1, 0, (Z0 + Z1) / 2), (.045, 2 * Y - .05, Z1 - Z0), o, ch=0, grain=2)
    for y, w in ((-.72, .56), (.72, .56)): b.box((X0, y, (Z0 + Z1) / 2), (.045, w, Z1 - Z0), o, ch=0, grain=2)
    b.box((X0, 0, 2.52), (.045, .9, .2), o, ch=0); D = T(X0 - .02, -.42, Z0 + .02, rz=-118); b.box((0, .43, .72), (.035, .86, 1.44), o, ch=.008, M=D, grain=2); b.box((X0 - .3, 0, .62), (.34, .74, .05), 'planks', grain=1); [b.tube([(X0 - .02, y, .95), (X0 - .14, y, .62), (X0 - .46, y, .62)], .016, 'iron', 6) for y in (-.33, .33)]; b.box((X0 - .72, .05, .15), (.5, .8, .42), 'lumber', (0, 0, 7), ch=.01)
    # vaulted roof with a load of snow
    m = 8; pr = [(math.cos(a) * (Y + .05), Z1 - .02 + math.sin(a) * .2) for a in np.linspace(0, math.pi, m + 1)]; v = [(x, y, z) for x in (X0 - .06, X1 + .05) for y, z in pr]; f = [(i, i + 1, i + m + 2, i + m + 1) for i in range(m)]; b.add(v, f, autouv(v, f), o, True); b.add([(p[0], p[1], p[2] - .03) for p in v], [g[::-1] for g in f], autouv(v, f), 'planks', True); [b.add([(x, y, z) for y, z in pr], [tuple(range(m + 1)) if sg > 0 else tuple(range(m + 1))[::-1]], [[(y, z) for y, z in (pr if sg > 0 else pr[::-1])]], o, False) for x, sg in ((X0 - .05, -1), (X1 + .04, 1))]
    grid(b, X0 - .1, X1 + .1, -Y - .06, Y + .06, lambda x, y: Z1 + .02 + .2 * math.sqrt(max(0, 1 - (y / (Y + .07)) ** 2)) + .2 * (1 - max(abs(y) / (Y + .06), abs(x - (X0 + X1) / 2) / ((X1 - X0) / 2 + .1)) ** 8) + .03 * nz(x * 2 + seed, y * 2), 'snowcap', 16, 12, skirt=Z1 - .02)
    if bus:
        for sy in (-1, 1): b.box((-1.35, sy * .76, 1.42), (2.3, .4, .08), 'leather', ch=.03); b.box((-1.35, sy * .76, 1.2), (2.2, .34, .36), 'planks', ch=0, grain=0)
        b.box((-.5, 0, 1.7), (.8, .55, .04), 'lumber'); b.box((-.5, 0, 1.33), (.08, .08, .72), 'lumber'); sign(b, SIGN['map'], (0, 0, 0), .55, .46, T(-.5, 0, 1.727, rx=-90, rz=0)); b.box((-1.9, .1, 1.05), (.5, .3, .18), 'leather', (0, 0, 30), ch=.03)
    else:
        b.box((-1.3, .7, 1.75), (2.2, .5, .07), 'lumber', ch=.01); [b.box((x, .7, 1.36), (.08, .4, .72), 'lumber') for x in (-2.2, -.4)]; b.box((-1.7, .68, 1.86), (.26, .16, .18), 'iron', ch=.03); b.box((-1.7, .5, 1.88), (.1, .2, .08), 'iron'); [b.box((-.9 + k * .17, .75, 1.81), (.05, .28, .04), ('iron', 'steel')[k % 2], (0, 0, k * 17)) for k in range(4)]; b.box((-.5, -.7, 1.25), (.7, .45, .5), 'lumber', ch=.01); b.lathe([(.0, 0), (.17, 0), (.17, .5), (.05, .56)], 'iron', 12, M=T(-2.35, -.66, 1.0)); b.tube([(-2.35, -.66, 1.5), (-2.35, -.66, 3.25)], .05, 'iron', 8); b.lathe([(.1, 0), (0, .09)], 'iron', 8, M=T(-2.35, -.66, 3.27))
    snowcaps_ = wrecks.snowcaps; snowcaps_(b, 0, .12, .07); bank(b, -2.6, 2.3, -.9, .9, .42, seed, ((-3.0, 0, 1.0), (.6, 1.5 if bus else -1.5, 1.1)), .8)
    M = T(rz=-90) @ T(0, 0, 0, 2.2 if bus else -1.6, 0, 0)
    lo = [box((X0 + X1) / 2, sy * Y, (Z0 + 1.62) / 2, 1.37, .05, .31) for sy in (-1, 1)] + [box((X0 + X1) / 2, sy * Y, 2.42, 1.37, .05, .22) for sy in (-1, 1)]; e = [X0] + [t for c, g in wins for t in (c - g / 2, c + g / 2)] + [X1]; mid = [box((e[i] + e[i + 1]) / 2, sy * Y, 1.91, (e[i + 1] - e[i]) / 2, .05, .3) for sy in (-1, 1) for i in range(0, len(e), 2)]
    with s.at(M): s.put(b, 'p', 'fixed', 'steel', [box(1.75, 0, .95, .7, .75, .45), box(.65, 0, 1.25, .62, .7, .95), box(-1.33, 0, .8, 1.37, 1.0, .18), box(-1.33, 0, 2.72, 1.4, 1.02, .1), box(X1, 0, 1.8, .05, 1.0, .82), *[box(X0, y, 1.8, .05, .28, .82) for y in (-.72, .72)], *lo, *mid] + ([box(-1.35, sy * .76, 1.22, 1.15, .2, .23) for sy in (-1, 1)] if bus else [box(-1.3, .7, 1.4, 1.1, .25, .38), box(-.5, -.7, 1.25, .35, .23, .25)]))
    return s
def esikuntabussi(): return van('esikuntabussi', 'bus', 21)
def pajaauto(): return van('pajaauto', 'shop', 27)
COLUMN = [ba10, komsomolets, tykki45, tykki76, esikuntabussi, pajaauto]
if __name__ == '__main__': main('raate_column', COLUMN)
