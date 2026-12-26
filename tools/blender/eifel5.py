"""The two tanks that never got further: a Sherman that threw its track on the ledge, a Panzer IV at the bunker. The same size to hide behind. Run: FF_SUMMER=1 tools/blender/build.sh eifel5.py sherman panzer"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eifel import *
X90 = T(ry=90)
def disc(b, x, y, z, r, w, mat, seg=14, hub=.4, dish=.03, M=None):
    """Wheel standing along the y axis; its middle at (x, y, z)."""
    b.lathe([(0, w / 2 + dish), (r * hub, w / 2 + dish), (r * .72, w / 2 - dish), (r * .86, w / 2), (r, w / 2), (r, -w / 2), (r * .86, -w / 2), (r * .7, -w / 2 + dish), (0, -w / 2 + dish)], mat, seg, M=(M or I4) @ T(x, y, z, ry=90))
def loop(pts, step):
    """Even steps along a closed line of (y, z): place and slope of every one."""
    P = [V((0, *p)) for p in pts] + [V((0, *pts[0]))]; L = [(q - p).length for p, q in zip(P, P[1:])]; tot = sum(L); n = round(tot / step); out = []
    for i in range(n):
        d = tot * i / n; k = 0
        while d > L[k]: d -= L[k]; k += 1
        c = P[k].lerp(P[k + 1], d / L[k]); e = P[k + 1] - P[k]; out.append((c.y, c.z, math.degrees(math.atan2(e.z, e.y))))
    return out
def plates(b, x, path, w, p, mat, grouser):
    for i, (y, z, a) in enumerate(path): M = T(x, y, z, rx=a); b.box((0, 0, 0), (w, p * .9, .045), mat, ch=0, M=M); b.box((0, 0, -.034), (w * .96, p * (.22 if grouser else .5), .03), mat, ch=0, M=M)
def arcp(cy, cz, r, a0, a1, n): return [(cy + math.cos(rad(a)) * r, cz + math.sin(rad(a)) * r) for a in np.linspace(a0, a1, n)]
def lying(b, x, y0, w, p, n, mat, seed, drift_=.05):
    """Track that came off, spread on the ground in front."""
    q = random.Random(seed); y, a = y0, 0
    for i in range(n): a += q.uniform(-2, 2) + drift_ * 20; M = T(x, y, .05 + .04 * abs(math.sin(i * .7)) * (i < 5), rz=a, rx=6 * math.sin(i * .7) * (i < 5)); b.box((0, 0, 0), (w, p * .9, .045), mat, ch=0, M=M); b.box((0, 0, .035), (w * .3, .04, .05), mat, ch=0, M=M); x -= math.sin(rad(a)) * p; y += math.cos(rad(a)) * p
def star(b, c, r, M, mat='gefach'):
    v = [(c[0] + math.sin(rad(36 * k)) * r * (1 if k % 2 == 0 else .4), c[1], c[2] + math.cos(rad(36 * k)) * r * (1 if k % 2 == 0 else .4)) for k in range(10)] + [tuple(c)]; b.add(v, [(10, (k + 1) % 10, k) for k in range(10)], [[(0, 0), (.1, 0), (.1, .1)]] * 10, mat, False, M)
def hatch(b, x, y, z, w, d, mat, a, side, M=None): K = (M or I4) @ T(x, y, z, rz=side) @ T(rx=a); b.box((0, d / 2, .015), (w, d, .035), mat, ch=.01, M=K); b.box((0, d * .6, .05), (w * .4, .03, .03), 'iron', M=K)
def finish(s, b, h_top):
    b.v = [(-v[0], -v[1], v[2]) for v in b.v]; s.put(b, 'wanne', 'fixed', 'steel', [box(0, 0, .66, 1.32, 2.75, .7), box(0, .25, 1.65, 1.3, 2.3, .32), box(0, .15, 2.3, .86, 1.12, .38)]); return s
def sherman(name='sherman', m='uslack', stars=True):
    s = Set(name); s.sky = .85; b = MB(); q = random.Random(4)
    b.prism([(2.62, .62), (2.80, .82), (2.80, 1.02), (2.62, 1.24), (2.38, 1.36), (-2.55, 1.36), (-2.72, 1.2), (-2.5, .62), (-2.2, .46), (2.2, .46)], 1.72, m, ch=.02); b.prism([(2.50, 1.26), (1.52, 1.98), (-1.05, 2.02), (-2.3, 1.90), (-2.86, 1.74), (-2.86, 1.30), (-2.6, 1.22), (2.42, 1.22)], 2.62, m, ch=.015)
    for sx in (-1, 1):  # driver's hoods, fenders, lamps, bogies
        b.loft([[(sx * .47 + x * k, y, z) for x, y in ((-.30, y0), (.30, y0), (.30, y1), (-.30, y1))] for z, k, y0, y1 in ((1.62, 1.0, 2.0, 1.2), (1.98, .95, 1.78, 1.2), (2.10, .72, 1.62, 1.26))], m, True); hatch(b, sx * .47, 1.26, 2.09, .5, .42, m, 74 if sx > 0 else 0, 180 if sx < 0 else 0); b.box((sx * 1.1, 2.62, 1.20), (.44, .56, .02), m, (-14, 0, 0), ch=0); b.lathe([(0, 0), (.09, 0), (.11, .05), (.09, .12), (0, .13)], m, 10, M=T(sx * .86, 2.30, 1.52, rx=-90)); [b.tube([(sx * .86 + d, 2.2, 1.5), (sx * .86 + d, 2.44, 1.58), (sx * .86 + d, 2.36, 1.74)], .012, m, 4) for d in (-.13, .13)]
        for y in (1.55, .12, -1.32):
            b.prism([(y - .22, .66), (y + .22, .66), (y + .16, 1.06), (y - .16, 1.06)], .30, m, T(sx * 1.08, 0, 0), ch=.02); [b.prism([(y + d * .02, .78), (y + d * .02, .56), (y + d * .38, .36), (y + d * .44, .44)], .22, m, T(sx * 1.08, 0, 0), ch=.01) for d in (-1, 1)]; b.tube([(sx * 1.0, y - .1, 1.12), (sx * 1.22, y - .1, 1.12)], .10, 'iron', 10)
            for d in (-1, 1): z = .36; disc(b, sx * 1.09, y + d * .37, z, .255, .23, 'rubber', 14); disc(b, sx * 1.09, y + d * .37, z, .19, .25, m, 12, .3, .04)
        disc(b, sx * 1.09, 2.32, .92, .29, .40, m, 13, .45, .05); [b.box((sx * 1.09 + e, 2.32 + math.cos(a) * .32, .92 + math.sin(a) * .32), (.04, .09, .07), 'iron', (math.degrees(a), 0, 0), ch=0) for e in (-.18, .18) for a in np.linspace(0, 6.283, 14)[:-1]]; disc(b, sx * 1.09, -2.42, .66, .28, .22, m, 13, .4, .05)
        path = arcp(2.32, .92, .36, 105, -75, 7) + [(1.95, .09), (-1.75, .07)] + arcp(-2.42, .66, .33, 250, 95, 6) + [(-1.4, 1.20), (.1, 1.17), (1.5, 1.21)]; L = loop(path, .152); plates(b, sx * 1.09, L if sx > 0 else [t for t in L if not (t[0] > .9 and t[1] > .2) and not (t[1] > 1.05)], .42, .152, 'rust' if sx < 0 else 'iron', True)
    lying(b, -1.09, 1.95, .42, .152, 24, 'rust', 3, .05)
    # nose: bolted cover, towing eyes, ball of the bow gun, spare links
    [b.box((x, 2.66, 1.2), (.05, .10, .30), m, (30, 0, 0), ch=.01) for x in (-.6, -.2, .2, .6)]; [b.tube([(sx * .55, 2.74, .84), (sx * .55, 2.90, .86), (sx * .55, 2.90, .74), (sx * .55, 2.76, .74)], .025, 'iron', 6) for sx in (-1, 1)]; b.sphere((-.47, 2.17, 1.56), .13, m, 12) if hasattr(b, 'sphere') else None; b.tube([(-.47, 2.2, 1.57), (-.47, 2.52, 1.60)], .022, 'iron', 6); [b.box((x, 2.02 - .0, 1.64), (.40, .14, .06), 'rust', (-36, 0, 0), ch=.006) for x in (.02,)]; [b.box((.02, 2.30 - k * .13, 1.44 + k * .095), (.42, .13, .05), 'rust', (-36, 0, 0), ch=.004) for k in range(3)]
    # deck
    b.box((0, -1.75, 2.0), (1.5, 1.0, .05), m, (6, 0, 0), ch=.01); [b.box((0, -2.15 + k * .1, 2.0 + k * .009), (1.36, .05, .035), 'iron', (24, 0, 0), ch=0) for k in range(9)]; b.tube([(-.95, -2.3, 1.98), (.9, -2.35, 1.98)], .13, 'canvas', 9); [b.tube([(x, -2.52, 1.9), (x, -2.3, 2.14), (x, -2.12, 1.96)], .014, 'leather', 4) for x in (-.6, .1, .7)]; [b.box((sx * 1.05, -.9 + k * .22, 2.17), (.3, .17, .34), 'olive', ch=.02) for sx, k in ((1, 0), (1, 1), (-1, 3))]; b.tube([(1.2, 1.2, 2.02), (1.24, .2, 2.04), (1.2, -1.2, 2.04), (.9, -2.0, 1.97)], .02, 'iron', 5)
    # turret: cast, round, a little turned
    K = T(0, .35, 0, rz=-24); sup = lambda a, n=2.6: (abs(math.cos(a)) ** (2 / n) * (1 if math.cos(a) >= 0 else -1), abs(math.sin(a)) ** (2 / n) * (1 if math.sin(a) >= 0 else -1)); R_ = [[(sup(a)[0] * w, sup(a)[1] * l + o, z + .05 * math.sin(a) * (z > 2.3)) for a in np.linspace(0, 6.283, 25)[:-1]] for z, w, l, o in ((2.0, .84, .92, 0), (2.08, .92, 1.10, -.10), (2.30, .93, 1.18, -.16), (2.50, .86, 1.10, -.16), (2.62, .72, .92, -.14), (2.68, .5, .66, -.12))]; b.loft(R_, m, True, M=K); b.prism([(1.02, 2.12), (1.26, 2.16), (1.26, 2.52), (1.0, 2.58)], 1.0, m, K, ch=.03); b.lathe([(.15, 0), (.13, .16), (.085, .2), (.075, .3), (.06, 2.2), (.066, 2.22), (.066, 2.3), (.044, 2.3), (.044, 2.0)], m, 12, M=K @ T(0, 1.22, 2.34, rx=-93)); b.lathe([(.40, -.02), (.40, .10), (.33, .13), (.28, .1), (.28, -.02)], m, 16, M=K @ T(.36, -.32, 2.66)); [hatch(b, .36 + sg * .30, -.32, 2.79, .5, .27, m, 80, 90 * -sg, K) for sg in (-1, 1)]; b.lathe([(0, 0), (.27, 0), (0, .001)], 'dark', 12, M=K @ T(.36, -.32, 2.72)); hatch(b, -.4, .15, 2.66, .42, .42, m, 0, 180, K); b.tube([(-.3, -.95, 2.6), (-.34, -1.1, 4.4)], [.012, .004], 'iron', 4, M=K); b.box((0, -1.42, 2.33), (1.1, .34, .4), 'olive', ch=.03, M=K) if False else b.tube([(-.55, -1.42, 2.28), (.55, -1.42, 2.28)], .14, 'burlap', 8, M=K)
    for sx in (-1, 1) if stars else (): star(b, (0, 0, 0), .24, K @ T(sx * .945, -.12, 2.27, rz=90 * sx, rx=0)); star(b, (0, 0, 0), .2, T(sx * 1.318, -.2, 1.62, rz=90 * sx))
    [b.box((q.uniform(-1.1, 1.1), q.uniform(-2.4, 1.4), 2.06), (.09, .07, .012), 'laub', (q.uniform(-20, 20), 0, q.uniform(0, 180)), ch=0) for _ in range(14 if stars else 0)]; return finish(s, b, 2.7)
def panzer(name='panzer', m='dgelb', g='dgruen'):
    s = Set(name); s.sky = .85; b = MB(); q = random.Random(9)
    b.prism([(2.46, .60), (2.72, .92), (2.62, 1.16), (1.52, 1.30), (1.50, 1.36), (-2.55, 1.36), (-2.86, 1.2), (-2.70, .66), (-2.35, .44), (2.1, .44)], 1.80, m, ch=.01); b.prism([(1.60, 1.32), (1.50, 1.94), (-1.10, 1.96), (-1.3, 1.90), (-2.7, 1.80), (-2.86, 1.32)], 2.60, m, ch=.012)
    for sx in (-1, 1):
        b.box((sx * 1.12, -.05, 1.30), (.46, 5.5, .025), m, ch=0); b.box((sx * 1.12, 2.62, 1.22), (.44, .32, .02), m, (-30, 0, 0), ch=0)
        for k in range(8): y = 1.68 - k * .47; disc(b, sx * 1.10, y, .32, .235, .26, 'rubber', 13); disc(b, sx * 1.10, y, .32, .165, .29, m if k % 3 else g, 10, .35, .03)
        for y in (1.45, .4, -.65, -1.65): disc(b, sx * 1.10, y, 1.05, .12, .24, 'iron', 10)
        [b.prism([(y - .3, .42), (y + .3, .42), (y + .1, .62), (y - .1, .62)], .1, 'iron', T(sx * .95, 0, 0)) for y in (1.45, .5, -.44, -1.38)]; disc(b, sx * 1.10, 2.24, .80, .30, .36, m, 14, .4, .05); [b.box((sx * 1.10 + e, 2.24 + math.cos(a) * .33, .80 + math.sin(a) * .33), (.035, .09, .07), 'iron', (math.degrees(a), 0, 0), ch=0) for e in (-.17, .17) for a in np.linspace(0, 6.283, 15)[:-1]]; disc(b, sx * 1.10, -2.50, .66, .28, .24, 'iron', 13, .4, .05)
        path = arcp(2.24, .80, .37, 100, -70, 7) + [(1.75, .07), (-1.75, .07)] + arcp(-2.50, .66, .33, 245, 95, 6) + [(-1.65, 1.19), (-.1, 1.16), (1.45, 1.19)]; L = loop(path, .12); plates(b, sx * 1.10, [t for i, t in enumerate(L) if i % 1 == 0] if sx > 0 else [t for t in L if not (t[0] > .9 and t[1] > .2) and not (t[1] > 1.03)], .40, .12, 'rust' if sx < 0 else 'iron', True)
    lying(b, -1.10, 1.8, .40, .13, 28, 'rust', 5, -.04)
    [b.box((x, 1.62 + .02, 1.62), (.34, .05, .14), 'iron', (-9, 0, 0), ch=.01) for x in (.5,)]; b.sphere((-.5, 1.62, 1.62), .15, m, 12) if hasattr(b, 'sphere') else None; b.tube([(-.5, 1.66, 1.62), (-.5, 1.98, 1.64)], .022, 'iron', 6); [b.box((x, 2.03 + k * .0, 1.262 + .0), (.38, .5, .03), m, (-7, 0, 0), ch=.005) for x in (-.5, .5) for k in (0,)]; [b.box((-.66 + k * .33, 2.70, 1.02), (.30, .06, .12), 'rust', (22, 0, 0), ch=.004) for k in range(5)]
    [b.box((x, -1.9, 1.90), (.95, 1.1, .05), m, (4, 0, 0), ch=.01) for x in (-.62, .62)]; [b.box((sx * 1.28, -1.6 + k * .12, 1.62), (.03, .07, .34), 'iron', ch=0) for sx in (-1, 1) for k in range(8)]; b.tube([(-.7, -2.98, 1.0), (.55, -2.98, 1.0)], .16, 'rust', 11); b.tube([(1.22, 1.3, 1.34), (1.22, -.2, 1.36)], .02, 'iron', 5); b.box((-1.15, .9, 1.42), (.22, .5, .2), 'balken', ch=.01)
    K = T(0, .10, 0, rz=31); P_ = [(-.62, 1.05), (.62, 1.05), (.98, .25), (.86, -.95), (-.86, -.95), (-.98, .25)]; b.loft([[(x * k, y * k2, z) for x, y in P_] for z, k, k2 in ((1.97, 1.0, 1.0), (2.46, .88, .93), (2.60, .74, .74))], m, False, M=K); b.box((0, 1.12, 2.24), (.92, .16, .42), g, ch=.02, M=K); b.lathe([(.16, 0), (.15, .22), (.10, .26), (.085, .5), (.062, 2.6), (.10, 2.62), (.10, 2.72), (.06, 2.74), (.06, 2.8), (.10, 2.82), (.10, 2.92), (.045, 2.92), (.045, 2.6)], m, 12, M=K @ T(0, 1.2, 2.26, rx=-89)); b.lathe([(.36, 0), (.36, .26), (.30, .30), (.25, .30), (.25, 0)], m, 16, M=K @ T(0, -.52, 2.54)); hatch(b, -.28, -.52, 2.84, .5, .5, m, 98, 90, K); b.lathe([(0, 0), (.25, 0), (0, .001)], 'dark', 12, M=K @ T(0, -.52, 2.78)); b.box((0, -1.32, 2.22), (1.45, .62, .42), m, ch=.03, M=K)
    for sx in (-1, 1):  # thin plates hung round the turret
        n = 5
        for k in range(n): a0, a1 = [rad(-38 + 96 * t / n) for t in (k, k + 1)]; p, e = [(sx * (1.18 * math.cos(a)), -.25 - 1.32 * math.sin(a)) for a in (a0, a1)]; L = math.dist(p, e); b.box((0, 0, 0), (L + .01, .012, .56), g if (k + (sx > 0)) % 3 == 0 else m, M=K @ T((p[0] + e[0]) / 2, (p[1] + e[1]) / 2, 2.26, rz=math.degrees(math.atan2(e[1] - p[1], e[0] - p[0]))), ch=0)
        [b.box((sx * 1.0, y, 2.4), (.36, .03, .03), 'iron', ch=0, M=K) for y in (.2, -.8)]; b.box((sx * 1.303, .2, 1.62), (.012, .5, .34), g, ch=0); b.box((sx * 1.303, -.7, 1.7), (.012, .7, .2), g, ch=0)
    [b.box((q.uniform(-1.1, 1.1), q.uniform(-2.4, 1.2), 1.985), (.09, .07, .012), 'laub', (q.uniform(-20, 20), 0, q.uniform(0, 180)), ch=0) for _ in range(14 if g == 'dgruen' else 0)]; return finish(s, b, 2.7)
if __name__ == '__main__': main('eifel5', [sherman, panzer])
