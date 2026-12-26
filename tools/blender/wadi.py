"""The white village by the oasis: a house with a roof terrace, the market vaults, a courtyard house with a dome, a stacked storehouse, the domed house by the pool. Run: FF_SUMMER=1 tools/blender/build.sh wadi.py menzel souk dar ghorfa kubba"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hanhai import *
import functools; mpanel = functools.partial(mpanel, reveal='limew')  # doors and windows are painted all the way through
BA = {'red': (2, 2, 510, 510), 'blue': (514, 2, 1022, 510), 'kilim': (0, 512, 256, 1024), 'kilim2': (256, 512, 512, 1024), 'door': (514, 514, 766, 1022), 'half': (514, 552, 766, 852), 'tiles': (768, 512, 1024, 768), 's0': (770, 770, 894, 894), 's1': (770, 898, 894, 1022), 's2': (898, 770, 1022, 894), 's3': (898, 898, 1022, 1022)}
O, I, FL, CO = 'limew', 'limein', 'limefloor', 'adobew'
def ba(b, k, c, w, h, M=None): sign(b, BA[k], c, w, h, M, 'basar')
UP = T(rx=-90)
def iwl(s, id, M, L, z0, z1, doors=(), a=I, c=I, th=.3, seed=0, step=2.0, trim=None): wall(s, id, M, L, z0, z1, (), doors, a, c, th, step, 1, None, (0, 0), None, seed, None, 'brick', {}, False, mpanel, CO)
def leaf_(s, id, M, x, w, h, z0, hinge, open_=100, y=0, pic='door', hp=34):
    """Blue door leaf with nails, standing open."""
    b = MB(); L = M @ T(x + hinge * w / 2, y, z0) @ T(rz=-hinge * open_) @ T(-hinge * w / 2, 0, h / 2); [ba(b, pic, (0, -.03, 0), w - .02, h - .02, L @ T(rz=r)) for r in (0, 180)]; b.box((0, 0, 0), (w - .02, .056, h - .02), 'bluewood', ch=0, grain=2, M=L); s.put(b, id, 'door', 'wood', [mbox(L, (0, 0, 0), (w / 2 - .02, .03, h / 2 - .02))], hp=hp)
def border(b, M, x, w, z0, z1, y, t=.1, mat='limeb', arch=0, sill=True, out=.018):
    """Band of blue paint round an opening."""
    for sg in (-1, 1): b.box((x + sg * (w / 2 + t / 2), y - out / 2, (z0 + z1 - arch + .05) / 2), (t, out, z1 - arch - z0 + .05), mat, ch=0, M=M)
    if arch:
        W = w / 2; R_ = (W * W + arch * arch) / (2 * arch); cz = z1 - R_; a0 = math.asin(min(1, W / R_)) if arch <= W else math.pi - math.asin(min(1, W / R_)); n = 10; P = [[(x + math.sin(t_) * r, y - o, cz + math.cos(t_) * r) for t_ in np.linspace(-a0, a0, n + 1)] for r, o in ((R_, out), (R_ + t, out), (R_ + t, 0))]
        for i in range(n): quad(b, [P[0][i], P[0][i + 1], P[1][i + 1], P[1][i]], mat, M, cell=9); quad(b, [P[1][i], P[1][i + 1], P[2][i + 1], P[2][i]], mat, M, cell=9)
    else: b.box((x, y - out / 2, z1 + t / 2), (w + 2 * t, out, t), mat, ch=0, M=M)
def win(s, id, M, x, w, z0, z1, th, shut=(150, 118), grille=False):
    """Small deep window: blue band outside, two shutters, a sill."""
    b = MB(); border(b, M, x, w, z0, z1, -th / 2, .09); b.box((x, -th / 2 - .03, z0 - .035), (w + .3, .12, .07), O, ch=.015, grain=0, M=M); [b.box((x + sg * (w / 2 - .02), .04, (z0 + z1) / 2), (.04, .07, z1 - z0), 'bluewood', ch=0, M=M) for sg in (-1, 1)]; b.box((x, .04, z1 - .02), (w, .07, .04), 'bluewood', ch=0, M=M); [b.box((x - w / 2 + w * (i + 1) / 5, .04, (z0 + z1) / 2), (.018, .018, z1 - z0), 'iron', ch=0, M=M) for i in range(4)] if grille else None
    s.put(b, id, 'window', 'wood', [mbox(M, (x, 0, (z0 + z1) / 2), (w / 2, th / 2, (z1 - z0) / 2))], ghost=True, hp=12); [leaf_(s, f'{id}l{i}', M, x + sg * w / 4, w / 2, z1 - z0, z0, sg, -a, -th / 2 - .035, 'half', 8) for i, (sg, a) in enumerate(zip((-1, 1), shut)) if a]
def doorway(s, id, M, x, w, h, z0, th, arch=.42, leaves=2, open_=(98, 104), out=O, inn=I, band=True):
    """Arched door with a band of blue paint and blue leaves that open to the inside."""
    archtop(s, id + 'a', M, x, w, z0 + h, arch, th, out, inn)
    if band: b = MB(); border(b, M, x, w, z0, z0 + h, -th / 2, .13, arch=arch); s.put(b, id + 'b', 'window', 'wood', [mbox(M, (x, -th / 2, z0 + h / 2), (w / 2 + .1, .05, h / 2))], ghost=True, hp=30)
    H = h - arch * .82
    if leaves == 2: [leaf_(s, f'{id}l{i}', M, x + sg * w / 4, w / 2 - .02, H, z0, sg, open_[i], th / 2 + .02) for i, sg in enumerate((-1, 1))]
    elif leaves == 1: leaf_(s, id + 'l', M, x, w - .04, H, z0, -1, open_[0], th / 2 + .02)
def para(s, id, M, x0, x1, z, h=.55, t=.24, mat=O, step=2.1, y=0, hp=70, top=None):
    """Low wall round a roof, soft at the top as if smoothed by hand. M: along x."""
    n = max(1, round((x1 - x0) / step)); f = top or (lambda x: h)
    for i in range(n):
        a, e = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; b = MB(); q = t / 2; R = []; m = 3
        for k in range(m + 1): u = a + (e - a) * k / m; g = f(u) + .025 * nz(u * 1.7, z + y); R.append([(u, y - q, z - .02), (u, y - q, z + g - .09), (u, y - q * .62, z + g - .015), (u, y, z + g), (u, y + q * .62, z + g - .015), (u, y + q, z + g - .09), (u, y + q, z - .02)][::-1])
        b.loft(R, mat, True, True, M=M); g = (f(a) + f(e)) / 2; s.put(b, f'{id}{i}', 'wall', 'brick', [mbox(M, ((a + e) / 2, y, z + g / 2), ((e - a) / 2, q, g / 2))], hp=hp)
def horns(s, id, P, z, h=.42, w=.34, mat=O):
    """The little stepped points on the corners of a roof."""
    for i, (x, y) in enumerate(P): b = MB(); b.lathe([(w * .62, -.02), (w * .60, h * .22), (w * .50, h * .48), (w * .33, h * .78), (w * .13, h * 1.02), (0, h * 1.08)], mat, 9, T(x, y, z)); s.put(b, f'{id}{i}', 'wall', 'brick', [box(x, y, z + h / 2, w / 2, w / 2, h / 2)], hp=40)
def smoothuv(b, x, y, z, r):
    """Picture laid over a dome like a cloth: nothing runs together at the top."""
    for i, f in enumerate(b.f):
        q = []
        for v in f: dx, dy, dz = b.v[v][0] - x, b.v[v][1] - y, b.v[v][2] - z; h = math.hypot(dx, dy); d = (math.pi / 2 - math.atan2(max(dz, 0), h)) * r - min(dz, 0); q.append((dx / (h + 1e-6) * d, dy / (h + 1e-6) * d))
        b.uv[i] = q
def dome(s, id, x, y, z, r, h=None, drum=.22, t=.16, mat=O, seg=7, knob=True):
    """Dome in four quarters, plastered inside as well."""
    h = h or r; m = 6; A = [math.pi / 2 * i / m for i in range(m + 1)]; out = [(r + .07, 0), (r + .07, drum), (r, drum + .04)] + [(max(.001, r * math.cos(a)), drum + .04 + h * math.sin(a)) for a in A[1:]]; ri, hi = r - t, h - t * .8; inn = [(max(.001, ri * math.cos(a)), drum + hi * math.sin(a)) for a in A[::-1]] + [(ri, -.04)]
    for k in range(4):
        b = MB(); arc = (k / 4, (k + 1) / 4); b.lathe(out, mat, seg, T(x, y, z), arc=arc); b.lathe(inn, I, seg, T(x, y, z), arc=arc); smoothuv(b, x, y, z + drum, r); a = (k + .5) * math.pi / 2; B = []
        for f0, f1, rr in ((0, .42, .90), (.42, .76, .72), (.76, 1.0, .36)): R = T(x, y, z, rz=math.degrees(a)); B.append(mbox(R, (rr * r, 0, drum * (1 if f0 else .5) + h * (f0 + f1) / 2), (.13 + (.16 if f0 > .5 else 0), rr * r * .78, h * (f1 - f0) / 2 + (.0 if f0 else drum / 2))))
        for p in (0, 1):  # the cut edges, seen when a quarter is missing
            g = (k + p) * math.pi / 2; c, sn = math.cos(g), math.sin(g); u = [(r * math.cos(q), drum + .04 + h * math.sin(q)) for q in A]; v = [(ri * math.cos(q), drum + hi * math.sin(q)) for q in A]
            for i in range(m): f = [(x + u[i][0] * c, y + u[i][0] * sn, z + u[i][1]), (x + u[i + 1][0] * c, y + u[i + 1][0] * sn, z + u[i + 1][1]), (x + v[i + 1][0] * c, y + v[i + 1][0] * sn, z + v[i + 1][1]), (x + v[i][0] * c, y + v[i][0] * sn, z + v[i][1])]; quad(b, f if p else f[::-1], CO, cell=9)
        s.put(b, f'{id}{k}', 'roof', 'brick', B, hp=90)
    if knob: b = MB(); Z = z + drum + .04 + h; b.lathe([(.10, -.05), (.07, .06), (.10, .13), (.10, .20), (.04, .27), (.03, .36), (.055, .41), (.03, .47), (.012, .62), (0, .63)], O, 10, T(x, y, Z)); s.put(b, id + 'k', 'beam', 'brick', [box(x, y, Z + .25, .09, .09, .3)], hp=20)
def barrel(s, id, x0, x1, y0, y1, z, rise, t=.2, ny=2, mat=O, inn=I):
    """Vault along y, in halves."""
    xc, a = (x0 + x1) / 2, (x1 - x0) / 2; m = 5; A = [math.pi / 2 * i / m for i in range(m + 1)]
    for j in range(ny):
        ya, ye = y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny
        for sg in (-1, 1):
            b = MB(); P = [(xc + sg * a * math.cos(q), z + rise * math.sin(q)) for q in A]; Q = [(xc + sg * (a - t) * math.cos(q), z + (rise - t) * math.sin(q)) for q in A]; L = [0]
            for i in range(m): L.append(L[-1] + math.dist(P[i], P[i + 1]))
            for R, k, fl in ((P, mat, sg < 0), (Q, inn, sg > 0)):
                v = [(px, yy, pz) for yy in (ya, ye) for px, pz in R]; f = [(i, i + 1, m + 1 + i + 1, m + 1 + i) for i in range(m)]; f = [g[::-1] for g in f] if not fl else f; b.add(v, f, [[(v[q][1], L[q % (m + 1)] + j) for q in g] for g in f], k, True)
            for yy, fl in ((ya, sg > 0), (ye, sg < 0)):
                for i in range(m): g = [(P[i][0], yy, P[i][1]), (P[i + 1][0], yy, P[i + 1][1]), (Q[i + 1][0], yy, Q[i + 1][1]), (Q[i][0], yy, Q[i][1])]; quad(b, g[::-1] if fl else g, CO, cell=9)
            B = []
            for q0, q1 in ((0, 30), (30, 60), (60, 90)): u, w = [(xc + sg * (a - t / 2) * math.cos(rad(q)), z + (rise - t / 2) * math.sin(rad(q))) for q in (q0, q1)]; d = math.dist(u, w); B.append(mbox(T((u[0] + w[0]) / 2, (ya + ye) / 2, (u[1] + w[1]) / 2, ry=-math.degrees(math.atan2(w[1] - u[1], w[0] - u[0]))), (0, 0, 0), (d / 2 + .03, (ye - ya) / 2, t / 2)))
            s.put(b, f'{id}{j}{int(sg > 0)}', 'roof', 'brick', B, hp=110)
def lune(s, id, M, x0, x1, z, rise, th=.36, out=O, inn=I, up=.1, hole=None, hp=110):
    """The round end of a vault."""
    xc, a = (x0 + x1) / 2, (x1 - x0) / 2; n = 12; b = MB(); r = rise + up; P = [(xc - a * math.cos(math.pi * i / n), z + r * math.sin(math.pi * i / n)) for i in range(n + 1)]; h = th / 2
    for i in range(n):
        (p, zp), (q, zq) = P[i], P[i + 1]
        for y, m, fl in ((-h, out, False), (h, inn, True)): g = [(p, y, z), (q, y, z), (q, y, zq), (p, y, zp)]; quad(b, g[::-1] if fl else g, m, M, cell=.8)
    rim(b, [(p, zp) for p, zp in P], th, M); s.put(b, id, 'wall', 'brick', [mbox(M, (xc + a * k, 0, z + r * f / 2), (a * w, h, r * f / 2)) for k, w, f in ((-.68, .24, .66), (0, .44, .93), (.68, .24, .66))], hp=hp)
def rim(b, P, th, M, mat=O, r=.085):
    """Rounded edge on top of a round gable."""
    h = th / 2 + .03; K = [(-h, -.06), (-h, .03), (-h * .6, .075), (h * .6, .075), (h, .03), (h, -.06)]; R = []
    for i, (x, z) in enumerate(P): a, e = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; d = math.dist(a, e); nx, nz_ = -(e[1] - a[1]) / d, (e[0] - a[0]) / d; R.append([(x + nx * k, y, z + nz_ * k) for y, k in K][::-1])
    b.loft(R, mat, True, True, M=M)
def beams(s, id, x0, x1, y0, y1, z, along='y', gap=.62, r=.07, per=3, mat='palmlog'):
    """Palm trunks under a flat roof, with ends that show outside."""
    a, e = (x0, x1) if along == 'y' else (y0, y1); n = max(1, round((e - a) / gap)); X = [a + (e - a) * (i + .5) / n for i in range(n)]
    for k in range(0, n, per):
        b = MB(); B = []
        for i, u in enumerate(X[k:k + per]): p, q = ((u, y0, z), (u, y1, z)) if along == 'y' else ((x0, u, z), (x1, u, z)); w = .012 * ((i * 7 + k) % 3 - 1); b.tube([p, (p[0] + (q[0] - p[0]) / 2, p[1] + (q[1] - p[1]) / 2, z + w), q], r * (1 + .1 * ((i + k) % 3 - 1)), mat, 6, True); B.append(box(u, (y0 + y1) / 2, z, .06, (y1 - y0) / 2, .06) if along == 'y' else box((x0 + x1) / 2, u, z, (x1 - x0) / 2, .06, .06))
        s.put(b, f'{id}{k}', 'beam', 'wood', B, hp=150)
def massive(s, id, x, y0, w, rise, n, run=.27, land=0, sg=1, low=-1.2, mat=O, tread=FL):
    """Solid outside stairs along y (sg: which way they climb), each step standing on masonry, and a landing."""
    b = MB(); B = []; h = rise / n; x0, x1 = x - w / 2, x + w / 2
    for i in range(n + (1 if land else 0)):
        a = y0 + sg * i * run; e = a + sg * (run if i < n else land); z = min(i + 1, n) * h; lo, hi = min(a, e), max(a, e); quad(b, [(x0, lo, z), (x1, lo, z), (x1, hi, z), (x0, hi, z)], tread, cell=.8)
        f = [(x0, a, z - (h if i else -low + h)), (x1, a, z - (h if i else -low + h)), (x1, a, z), (x0, a, z)]; i < n and quad(b, f if sg > 0 else f[::-1], mat, cell=.8); g = [(x1, lo, low), (x1, hi, low), (x1, hi, z), (x1, lo, z)]; quad(b, g, mat, cell=.8); g = [(x0, hi, low), (x0, lo, low), (x0, lo, z), (x0, hi, z)]; quad(b, g, mat, cell=.8); B.append(box(x, (lo + hi) / 2, (z + low) / 2, w / 2, (hi - lo) / 2 + (.01 if i < n else 0), (z - low) / 2))
    e = y0 + sg * (n * run + land); f = [(x0, e, low), (x1, e, low), (x1, e, rise), (x0, e, rise)]; quad(b, f[::-1] if sg > 0 else f, mat, cell=.8); s.put(b, id, 'fixed', 'brick', B)
# ------------------------------------------------------------------ things in the rooms
def rug(s, id, x, y, F, w=1.5, h=3.0, rz=0, k='kilim'): b = MB(); M = T(x, y, F + .012, rz=rz); ba(b, k, (0, 0, 0), w, h, M @ UP); s.put(b, id, 'panel', 'canvas', [mbox(M, (0, 0, 0), (w / 2, h / 2, .01))], inner=True, ghost=True, hp=10)
def divan(s, id, x0, x1, y0, y1, F, seed=0, back=None):
    """Masonry bench along a wall with cushions."""
    b = MB(); b.box(((x0 + x1) / 2, (y0 + y1) / 2, F + .17), (x1 - x0, y1 - y0, .34), O, ch=.03, grain=0); L = x1 - x0 > y1 - y0; n = max(2, round(max(x1 - x0, y1 - y0) / .8)); q = random.Random(seed)
    for i in range(n): a, e = i / n, (i + 1) / n; X = (x0 + (x1 - x0) * a + .02, x0 + (x1 - x0) * e - .02, y0 + .04, y1 - .04) if L else (x0 + .04, x1 - .04, y0 + (y1 - y0) * a + .02, y0 + (y1 - y0) * e - .02); pillow(b, *X, F + .35, .11, seed=i + seed, mat=('villar', 'villab', 'villaw')[(i + seed) % 3], n=4)
    s.put(b, id, 'fixed', 'brick', [box((x0 + x1) / 2, (y0 + y1) / 2, F + .2, (x1 - x0) / 2, (y1 - y0) / 2, .22)], inner=True)
def tray(s, id, x, y, F, r=.42):
    """Low round table with a brass tray, a pot of tea and glasses."""
    b = MB(); b.lathe([(r * .62, 0), (r * .5, .06), (r * .42, .3), (r * .6, .34), (0, .34)], 'bluewood', 10, T(x, y, F)); b.lathe([(0, .35), (r * .94, .355), (r, .39), (r * 1.02, .385), (r * .96, .34), (0, .34)][::-1], 'brass', 18, T(x, y, F)); b.lathe([(0, 0), (.06, 0), (.085, .05), (.06, .11), (.025, .14), (.03, .17), (0, .2)], 'enamel', 9, T(x - .08, y + .05, F + .36)); [b.lathe([(0, 0), (.022, 0), (.028, .07), (.024, .07), (0, .02)], 'quarry', 7, T(x + a, y + c, F + .36)) for a, c in ((.14, .1), (.18, -.05), (.05, -.18))]; s.put(b, id, 'panel', 'wood', [box(x, y, F + .2, r * .8, r * .8, .2)], inner=True, hp=14)
def chest(s, id, x, y, F, rz=0, w=1.05):
    b = MB(); M = T(x, y, F, rz=rz); b.box((0, 0, .27), (w, .5, .5), 'bluewood', ch=.012, M=M); b.box((0, 0, .555), (w + .04, .54, .07), 'palmw', ch=.012, M=M); [b.box((sx * w * .33, 0, .29), (.05, .52, .52), 'brass', ch=0, M=M) for sx in (-1, 1)]; b.box((0, -.256, .42), (.12, .02, .14), 'brass', ch=.005, M=M); s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .3), (w / 2, .26, .3))], inner=True, hp=24)
def kori(b, x, y, z, r=.27, h=.3, k='s0', M=None, heap=.08):
    """Round basket, full to the brim."""
    M = (M or I4) @ T(x, y, z); b.lathe([(r * .72, 0), (r * .9, h * .4), (r, h), (r * .93, h + .012), (r * .9, h - .05)], 'wicker', 12, M)
    if k in BA:  # the picture is stretched over a low heap
        x0, y0, x1, y1 = BA[k]; n = 10; v = [(0, 0, h + heap - .02)] + [(math.cos(i / n * 6.2832) * r * .93, math.sin(i / n * 6.2832) * r * .93, h - .03) for i in range(n)]; u = lambda p: ((x0 + x1) / 2048 + p[0] / r * (x1 - x0) / 2048 * .88, 1 - ((y0 + y1) / 2048 + p[1] / r * (y1 - y0) / 2048 * .88)); b.add(v, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], [[u(v[0]), u(v[i + 1]), u(v[(i + 1) % n + 1])] for i in range(n)], 'basar', True, M)
    elif k:
        q = random.Random(int(x * 97 + y * 31)); [b.sphere((math.cos(a) * d, math.sin(a) * d, h + .01 + (.05 if d < .05 else 0)), .052, k, 7, 4, M) for a, d in [(0, 0)] + [(i * 1.05 + q.random() * .2, r * .42) for i in range(6)] + [(i * .57, r * .74) for i in range(11)]]
def pot(b, x, y, z, r=.2, h=.5, mat='quarry', M=None, seg=11):
    """Water jar with a narrow neck and two ears."""
    M = (M or I4) @ T(x, y, z); b.lathe([(0, .01), (r * .45, 0), (r * .8, h * .22), (r, h * .46), (r * .82, h * .68), (r * .42, h * .82), (r * .38, h * .93), (r * .52, h), (r * .42, h), (r * .3, h * .9), (0, h * .8)], mat, seg, M); [b.tube([(sg * r * .40, 0, h * .92), (sg * r * .78, 0, h * .9), (sg * r * .76, 0, h * .7)], r * .07, mat, 5, False, M=M) for sg in (-1, 1)]
def jars(s, id, L, F, hp=9): 
    b = MB(); B = []
    for x, y, r, h, m in L: pot(b, x, y, F, r, h, m); B.append(box(x, y, F + h / 2, r * .8, r * .8, h / 2))
    s.put(b, id, 'panel', 'glass', B, inner=True, hp=hp)
def shelf(s, id, M, x, z, w=1.2, n=4, seed=0):
    """Board on the wall with bowls and jars; the wall is at y = 0, the room at -y."""
    b = MB(); q = random.Random(seed); b.box((x, -.13, z), (w, .24, .035), 'palmw', ch=.005, M=M); [b.box((x + sg * w * .38, -.1, z - .08), (.035, .18, .13), 'palmw', ch=0, M=M) for sg in (-1, 1)]
    for i in range(n):
        u = x - w / 2 + w * (i + .5) / n; k = q.random(); pot(b, u, -.13, z + .02, .085, .22 + .1 * q.random(), q.choice(('quarry', 'enamel', 'bluewood')), M, 8) if k < .55 else b.lathe([(0, 0), (.05, 0), (.11, .07), (.1, .07), (0, .015)], q.choice(('quarry', 'enamel')), 10, M @ T(u, -.13, z + .02))
    s.put(b, id, 'window', 'wood', [mbox(M, (x, -.13, z + .08), (w / 2, .12, .16))], inner=True, ghost=True, hp=7)
def hangrug(s, id, M, x, z, w=1.0, h=1.9, k='kilim'): b = MB(); ba(b, k, (x, -.02, z), w, h, M); b.tube([(x - w / 2 - .06, -.03, z + h / 2), (x + w / 2 + .06, -.03, z + h / 2)], .016, 'palmw', 5, M=M); s.put(b, id, 'window', 'canvas', [mbox(M, (x, -.03, z), (w / 2, .02, h / 2))], inner=True, ghost=True, hp=8)
def lyhty(s, x, y, z, top, id='lamp'):
    """Lantern of brass and coloured glass on a chain."""
    b = MB(); b.lathe([(.03, -.17), (.085, -.12), (.10, .02), (.075, .1)], 'lantern', 8, T(x, y, z)); b.lathe([(0, -.21), (.04, -.18), (.095, -.125), (.03, -.16)], 'brass', 8, T(x, y, z)); b.lathe([(.11, .02), (.115, .05), (.08, .11), (.02, .2), (0, .22)], 'brass', 8, T(x, y, z)); b.tube([(x, y, z + .2), (x, y, top)], .006, 'iron', 4); s.put(b, id, 'window', 'glass', [box(x, y, z, .1, .1, .18)], inner=True, ghost=True, hp=3); s.mark('lamp', x, y, z)
def flat(s, id, x0, x1, y0, y1, z, nx=3, ny=2, hole=None, beam='y', skip=False, ends=(.0, .0), **k):
    """Flat roof: beaten lime on palm trunks."""
    deck(s, id, x0, x1, y0, y1, z, FL, nx, ny, 'beam', hole, 'palmw', 130, .16, **k)
    if not skip:
        if hole: a, e = hole[0], hole[1]; [beams(s, f'{id}b{i}', p, q, y0 - ends[0], y1 + ends[1], z - .235) for i, (p, q) in enumerate(((x0, a), (e, x1))) if q - p > .4]; b = MB(); B = []; [(b.box(((a + e) / 2, yy, z - .25), (e - a + .5, .16, .17), 'palmw', ch=.01), B.append(box((a + e) / 2, yy, z - .25, (e - a) / 2 + .2, .08, .08))) for yy in (hole[2] - .1, hole[3] + .1)]; s.put(b, id + 'c', 'beam', 'wood', B, hp=200)
        else: beams(s, id + 'b', x0, x1, y0 - ends[0], y1 + ends[1], z - .235, beam) if beam == 'y' else beams(s, id + 'b', x0 - ends[0], x1 + ends[1], y0, y1, z - .235, 'x')
def ground(s, W, D, F, x=0, y=0, id='base'): b = MB(); B = [foot(b, x - W / 2 - .04, x + W / 2 + .04, y - D / 2 - .04, y + D / 2 + .04, F, CO, out=.05, deep=1.4, ledge=.05)]; s.put(b, id, 'fixed', 'rock', B)
# ------------------------------------------------------------------ the houses
def menzel():
    """Two storeys: rooms below, an upper room with a lattice bay over the lane, and a roof terrace with stairs outside."""
    s = town('menzel'); W, D, th, F, Z, Z2 = 8.6, 7.0, .45, .15, 3.0, 5.75; o = Shell(s, W, D, th, 2.2); x0, x1, y0, y1 = inner(o); g = (F + .95, F + 1.95); xi = .29
    w = {'s': [(-3.25, .8, *g, {'open': 1}), (1.55, .8, *g, {'open': 1}), (3.2, .8, *g, {'open': 1})], 'o': [(-1.4, .8, *g, {'open': 1}), (1.6, .8, *g, {'open': 1})], 'n': [(-2.2, .8, *g, {'open': 1})]}; d = {'s': [(-1.35, 1.3, 2.25)], 'n': [(2.3, 1.15, 2.2)]}
    o.storey(0, F, Z, O, I, w, d, 3, core=CO, make=mpanel); [win(s, f'w{k}{i}', o.F[k], o.u(k, q[0]), q[1], *g, th, grille=k == 'o') for k in w for i, q in enumerate(w[k])]; doorway(s, 'ds', o.F['s'], o.u('s', -1.35), 1.3, 2.25, F, th); doorway(s, 'dn', o.F['n'], o.u('n', 2.3), 1.15, 2.2, F, th, leaves=1)
    iwl(s, 'i', T(xi, y0, rz=90), y1 - y0, F, Z, [(4.1, 1.2, 2.15)], I, I, .3, 5, 2.1, trim=None); archtop(s, 'ia', T(xi, y0, rz=90), 4.1, 1.2, F + 2.15, .42, .3, I, I)
    simpledeck(s, 'fl', o, F, FL, 3, 2, kind='fixed'); flat(s, 'r', x0 - .1, x1 + .1, y0 - .1, y1 + .1, Z, 4, 3, ends=(.62, .3)); ground(s, W, D, F)
    U = (-4.3 + .3 + 4.3) / 2; UW = 4.3 + xi + .19; UX = -4.3 + UW / 2; u = Shell(s, UW, D, .38, 2.2); gu = (Z + .85, Z + 1.95)
    with s.at(T(UX, 0, 0), 'u'):
        wu = {'s': [(0, 1.5, *gu, {'open': 1})], 'o': [(-1.7, .8, *gu, {'open': 1}), (1.5, .8, *gu, {'open': 1})], 'n': [(0, .8, *gu, {'open': 1})], 'e': [(-2.1, .8, *gu, {'open': 1})]}; u.storey(1, Z, Z2, O, I, wu, {'e': [(.6, 1.15, 2.1)]}, 9, core=CO, make=mpanel); [win(s, f'w{k}{i}', u.F[k], u.u(k, q[0]), q[1], *gu, .38) for k in 'one' for i, q in enumerate(wu[k])]; doorway(s, 'de', u.F['e'], u.u('e', .6), 1.15, 2.1, Z, .38, leaves=1, open_=(100, 0))
        ux0, ux1, uy0, uy1 = inner(u); flat(s, 'r', ux0 - .08, ux1 + .08, uy0 - .08, uy1 + .08, Z2, 2, 3, beam='x', ends=(.5, .5)); [para(s, f'p{k}', u.F[k], 0, u.L[k], Z2, .5, .26) for k in 'seno']; horns(s, 'h', [(sx * (UW / 2 - .17), sy * (D / 2 - .17)) for sx in (-1, 1) for sy in (-1, 1)], Z2 + .45)
        b = MB(); M = T(0, -D / 2, 0); bw, bd, z0, z1 = 1.8, .62, Z + .55, Z + 2.25; [b.box((0, -bd / 2, z), (bw, bd, .08), 'bluewood', ch=.01, M=M) for z in (z0, z1)]; b.box((0, -bd / 2, z0 + .42), (bw - .04, bd - .02, .05), 'bluewood', ch=0, M=M); [b.box((sx * (bw / 2 - .04), y, (z0 + z1) / 2), (.07, .07, z1 - z0), 'bluewood', ch=0, M=M) for sx in (-1, 1) for y in (-bd + .04, -.05)]; b.box((0, -bd + .03, z0 + .22), (bw - .1, .03, .38), 'bluewood', ch=0, M=M); [b.box((sx * (bw / 2 - .03), -bd / 2, z0 + .22), (.03, bd - .1, .38), 'bluewood', ch=0, M=M) for sx in (-1, 1)]
        for k in range(9): x = -bw / 2 + .1 + (bw - .2) * k / 8; k not in (3, 4, 5) and b.box((x, -bd + .03, (z0 + z1) / 2 + .2), (.03, .03, z1 - z0 - .45), 'bluewood', ch=0, M=M)
        [b.box((sx * (bw / 2 - .03), -bd * f, (z0 + z1) / 2 + .2), (.03, .03, z1 - z0 - .45), 'bluewood', ch=0, M=M) for sx in (-1, 1) for f in (.3, .55, .78)]; v = [(-bw / 2 - .1, -bd - .1, z1 + .05), (bw / 2 + .1, -bd - .1, z1 + .05), (bw / 2 + .1, 0, z1 + .32), (-bw / 2 - .1, 0, z1 + .32)]; quad(b, v, 'palmw', M); quad(b, v[::-1], 'palmw', M); [strut(b, (sx * .7, -.02, z0 - .5), (sx * .7, -bd + .1, z0 - .03), .07, .07, 'palmw', M) for sx in (-1, 1)]; s.put(b, 'bay', 'window', 'wood', [mbox(M, (0, -bd / 2, z0 + .2), (bw / 2, bd / 2, .24)), mbox(M, (0, -bd / 2, z1), (bw / 2, bd / 2, .06))], hp=40)
        rug(s, 'rug', .1, -.6, Z, 1.7, 3.3); divan(s, 'dv', ux0 + .02, ux0 + .72, -.6, uy1 - .1, Z, 2); tray(s, 'tr', -.3, .8, Z); chest(s, 'ch', 1.2, uy1 - .32, Z); shelf(s, 'sh', T(ux1, 0, 0, rz=-90), 2.3, Z + 1.5, 1.2, 4, 3); lyhty(s, .1, .2, Z + 2.0, Z2 - .3)
    tx0 = xi + .19; E = o.F['e']; ys = -2.9; n = 15; R = .27; ye = ys + n * R; land = 1.5; massive(s, 'st', W / 2 + .75, ys, 1.5, Z, n, R, land); gap = (ye + .05 - y0, ye + land - .05 - y0); para(s, 'pe0', E, 0, gap[0], Z, .8, .3); para(s, 'pe1', E, gap[1], y1 - y0, Z, .8, .3); [para(s, 'p' + k, o.F[k], *((tx0 + W / 2, W) if k == 's' else (0, W / 2 - tx0)), Z, .8, .3) for k in 'sn']; horns(s, 'h', [(W / 2 - .17, sy * (D / 2 - .17)) for sy in (-1, 1)], Z + .75)
    rug(s, 'rg', -2.0, .3, F, 1.6, 3.1, 90, 'kilim2'); divan(s, 'dv', x0 + .02, x0 + .72, .1, y1 - .7, F, 1); divan(s, 'dv2', x0 + .72, -1.0, y1 - .7, y1 - .02, F, 4); tray(s, 'tr', -2.3, 1.6, F); lyhty(s, -1.9, .4, F + 2.0, Z - .3); shelf(s, 'sh', T(0, y1, 0), -3.3, F + 1.6, 1.1, 4, 5) 
    jars(s, 'ja', [(x1 - .35, y0 + .4, .24, .62, 'quarry'), (x1 - .85, y0 + .35, .18, .46, 'quarry'), (x1 - .34, y0 + .95, .2, .52, 'enamel')], F); chest(s, 'ch', x1 - .32, -.9, F, 90); shelf(s, 'sh2', T(x1, 0, 0, rz=-90), -.9, F + 1.55, 1.5, 5, 8); b = MB(); [kori(b, 1.0 + i * .62, y1 - .36, F, .26, .3, k) for i, k in enumerate(('orangef', 's3'))]; s.put(b, 'ko', 'panel', 'wood', [box(1.31, y1 - .36, F + .16, .55, .25, .16)], inner=True, hp=8); lyhty(s, 2.2, .5, F + 2.0, Z - .3, 'lamp2')
    b = MB(); [pillow(b, x - .3, x + .3, y - .3, y + .3, Z, .14, seed=i, mat=m) for i, (x, y, m) in enumerate(((1.1, 2.6, 'villar'), (1.8, 2.75, 'villab')))]; s.put(b, 'cu', 'panel', 'canvas', [box(1.45, 2.67, Z + .07, .65, .35, .07)], ghost=True, hp=6); jars(s, 'jt', [(3.75, 2.9, .2, .5, 'quarry')], Z); s.mark('door', -1.35, -D / 2 - 1.4, 0); return s
def souk():
    """Three vaulted shops side by side, open to the lane, joined inside, with a back door."""
    s = town('souk'); B3, D, th, F, Z, R = 3.4, 5.4, .4, .12, 2.35, 1.3; W = 3 * B3; o = Shell(s, W, D, th, 2.0); x0, x1, y0, y1 = inner(o); S, N = o.F['s'], o.F['n']; ow = 2.3; oh = 2.5; bay = lambda i: (i + .5) * B3
    for i in range(3):
        c = bay(i); f = lambda x, c=c: Z + (R + .13) * math.sqrt(max(0, 1 - ((x - c) / (B3 / 2)) ** 2)); hole = [(c - ow / 2, c + ow / 2, F - .01, F + oh)]
        for k, (a, e) in enumerate(((-B3 / 2, -ow / 2), (-ow / 2, 0), (0, ow / 2), (ow / 2, B3 / 2))): mpanel(s, f's{i}{k}', S, c + a, c + e, F, f, hole, O, I, th, seed=i * 5 + k, ends=(i == 0 and k == 0, i == 2 and k == 3), core=CO)
        b = MB(); rim(b, [(c - B3 / 2 * math.cos(math.pi * q / 14), Z + (R + .13) * math.sin(math.pi * q / 14)) for q in range(15)], th, S); s.put(b, f'rm{i}', 'beam', 'brick', [mbox(S, (c + k, 0, f(c + k)), (.5, th / 2, .06)) for k in (-.6, .6)], hp=60, ghost=True); archtop(s, f'sa{i}', S, c, ow, F + oh, .95, th, O, I); b = MB(); border(b, S, c, ow, F, F + oh, -th / 2, .13, arch=.95); s.put(b, f'sb{i}', 'window', 'wood', [mbox(S, (c, -th / 2, F + 1.2), (ow / 2 + .1, .05, 1.2))], ghost=True, hp=30)
        lune(s, f'n{i}', N, W - c - B3 / 2, W - c + B3 / 2, Z, R, th); barrel(s, f'v{i}', c - W / 2 - B3 / 2 + .0, c - W / 2 + B3 / 2 - .0, y0 - .0, y1 + .0, Z, R, .2, 2)
    wn = [(sg * B3, .7, F + 1.3, F + 2.0, {'open': 1}) for sg in (-1, 1)]; o.storey(0, F, Z, O, I, {'n': wn}, {'n': [(0, 1.15, 2.15)]}, 7, skip='s', core=CO, make=mpanel); doorway(s, 'dn', N, W / 2, 1.15, 2.15, F, th, leaves=1); [win(s, f'wn{i}', N, o.u('n', q[0]), .7, q[2], q[3], th, grille=True) for i, q in enumerate(wn)]
    for i, x in enumerate((-B3 / 2, B3 / 2)): iwl(s, f'i{i}', T(x, y0, rz=90), y1 - y0, F, Z, [(3.2, 1.2, 2.1)], I, I, .36, 5 + i, 2.3, trim=None); archtop(s, f'ia{i}', T(x, y0, rz=90), 3.2, 1.2, F + 2.1, .42, .36, I, I)
    simpledeck(s, 'fl', o, F, FL, 3, 2, kind='fixed'); ground(s, W, D, F)
    for i, k in enumerate(('red', 'blue', 'red')): awn(s, f'aw{i}', S @ T(bay(i), -th / 2, 0), ow + .5, F + 2.72, 1.7, .62, k)
    for i, (x, kk) in enumerate(((-B3 + .1, ('s0', 's2', 's1')), (.0, ('orangef', 's3', 'orangef')), (B3 - .1, ('s2', 's0', 's3')))):
        b = MB(); q = -D / 2 - .42 if i != 1 else -D / 2 + 1.35; X = [x - .75, x - .1, x + .55] if i != 1 else [x - .72, x - .05, x + .62]; b.box((x - .1 if i != 1 else x - .05, q, .33), (2.0, .62, .05), 'palmw', ch=.008); [b.box((x - .1 + sx * .85, q, .15), (.07, .5, .32), 'palmw', ch=0) for sx in (-1, 1)]; [kori(b, u, q, .355, .27, .2, k) for u, k in zip(X, kk)]; s.put(b, f'st{i}', 'panel', 'wood', [box(x - .1, q, .28, 1.0, .3, .28)], hp=16)
    hangrug(s, 'k0', T(x0, 0, 0, rz=90), -1.1, F + 1.45, 1.0, 2.0); hangrug(s, 'k1', T(x0, 0, 0, rz=90), .1, F + 1.45, 1.0, 2.0, 'kilim2'); hangrug(s, 'k2', T(x1, 0, 0, rz=-90), .9, F + 1.45, 1.0, 2.0, 'kilim2'); b = MB(); [b.tube([(x0 + .3 + .19 * (i % 3), y1 - .7 + .06 * (i // 3), F + .13 + .2 * (i // 3)), (x0 + 1.6 + .19 * (i % 3) * .2, y1 - .32 - .1 * (i % 3), F + .13 + .2 * (i // 3))], .1, ('villar', 'villab', 'villaw')[i % 3], 8) for i in range(5)]; s.put(b, 'ro', 'panel', 'canvas', [box(x0 + 1.0, y1 - .5, F + .2, .75, .35, .2)], inner=True, hp=12)
    shelf(s, 'sh0', T(0, y1, 0), 1.15, F + 1.75, .9, 4, 2); shelf(s, 'sh1', T(x1, 0, 0, rz=-90), -1.4, F + 1.6, 1.3, 5, 6); jars(s, 'ja', [(x1 - .32, y1 - .35, .26, .7, 'quarry'), (x1 - .85, y1 - .34, .2, .52, 'quarry'), (x1 - 1.3, y1 - .3, .17, .42, 'enamel')], F); [lyhty(s, bay(i) - W / 2, .2, F + 2.25, Z + 1.0, f'lamp{i}') for i in range(3)]; s.mark('door', 0, -D / 2 - 1.6, 0); return s
def awn(s, id, M, w, z, d, drop, k='red'):
    """Striped cloth on two poles, in front of an opening (wall at y = 0)."""
    n = 6; b = MB(); r = BA[k]; R = lambda u, v: ((r[0] + (r[2] - r[0]) * u) / 1024, 1 - (r[1] + (r[3] - r[1]) * v) / 1024); m = 4
    f = lambda u, v: (-w / 2 + w * u, -d * v, z - drop * v - .10 * math.sin(v * math.pi) - .05 * math.sin(u * math.pi) * v)
    V_ = [f(i / n, j / m) for j in range(m + 1) for i in range(n + 1)] + [(-w / 2 + w * i / n, -d - .01, z - drop - .05 * math.sin(i / n * math.pi) - (.2 if i % 2 else .13)) for i in range(n + 1)]; UVs = [R(i / n, j / m * .86) for j in range(m + 1) for i in range(n + 1)] + [R(i / n, 1) for i in range(n + 1)]; F_ = [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(m + 1) for i in range(n)]
    b.add(V_, F_, [[UVs[q] for q in g] for g in F_], 'basar', True, M); b.add([(p[0], p[1], p[2] - .012) for p in V_], [g[::-1] for g in F_], [[UVs[q] for q in g[::-1]] for g in F_], 'basar', True, M); s.put(b, id, 'window', 'canvas', [mbox(M @ T(0, -d / 2, z - drop / 2 - .06) @ T(rx=math.degrees(math.atan2(drop, d))), (0, 0, 0), (w / 2, math.hypot(d, drop) / 2, .03))], ghost=True, hp=10)
    b = MB(); [b.tube([(sx * (w / 2 - .04), -d + .02, -.2), (sx * (w / 2 - .04), -d + .02, z - drop)], .038, 'palmw', 6, M=M) for sx in (-1, 1)]; b.tube([(-w / 2, -d + .02, z - drop - .03), (w / 2, -d + .02, z - drop - .03)], .026, 'palmw', 6, M=M); s.put(b, id + 'p', 'window', 'wood', [mbox(M, (sx * (w / 2 - .04), -d + .02, (z - drop) / 2), (.04, .04, (z - drop) / 2)) for sx in (-1, 1)], hp=26)
def dar():
    """House round a court: gate to the lane, a side room, the domed room at the back, stairs in the court up to the roof."""
    s = town('dar'); W, D, th, F, Z = 9.2, 9.2, .42, .12, 3.05; h = th / 2; X0, X1, Y0, Y1 = -W / 2, W / 2, -D / 2, D / 2; xs, yb = -1.7, .0; P = lambda x: x; g = (F + .95, F + 1.9); o = Shell(s, W, D, th, 2.0); low = 2.45; K = dict(trim=None, frames=False, make=mpanel, mat='brick', core=CO, corner=(0, 0), step=2.1, zs=None, levels=1)
    f = lambda u: Z if u < xs - X0 + .2 else low; wall(s, 's', o.F['s'], W, 0, Z, [(o.u('s', -3.2), .8, *g)], [(o.u('s', .7), 1.7, 2.2)], O, I, th, top=f, seed=3, cuts=(xs - X0 + .2,), **K); win(s, 'ws', o.F['s'], o.u('s', -3.2), .8, *g, th, grille=True); doorway(s, 'ds', o.F['s'], o.u('s', .7), 1.7, 2.2, 0, th, arch=.6)
    et = lambda u: low if u < 2.1 else min(Z + .55, low + (u - 2.1) * .72) if u < yb - Y0 - .4 else Z; wall(s, 'e', o.F['e'], D - 2 * th, 0, Z, [(o.u('e', 2.6), .8, *g)], [], O, I, th, top=et, seed=4, cuts=(2.1, yb - Y0 - .4), **K); win(s, 'we', o.F['e'], o.u('e', 2.6), .8, *g, th)
    wall(s, 'n', o.F['n'], W, 0, Z, [(o.u('n', -2.9), .8, *g), (o.u('n', .6), .8, *g)], [(o.u('n', 3.1), 1.15, 2.2)], O, I, th, seed=5, **K); [win(s, f'wn{i}', o.F['n'], o.u('n', x), .8, *g, th) for i, x in enumerate((-2.9, .6))]; doorway(s, 'dn', o.F['n'], o.u('n', 3.1), 1.15, 2.2, 0, th, leaves=1)
    wall(s, 'o', o.F['o'], D - 2 * th, 0, Z, [(o.u('o', -2.2), .8, *g), (o.u('o', 2.3), .8, *g)], [], O, I, th, seed=6, **K); [win(s, f'wo{i}', o.F['o'], o.u('o', y), .8, *g, th, grille=True) for i, y in enumerate((-2.2, 2.3))]
    A = T(xs, yb, 0); wall(s, 'a', A, X1 - th - xs, 0, Z, [(3.95, .8, *g)], [(2.3, 1.3, 2.2)], O, I, .36, seed=7, **K); doorway(s, 'da', A, 2.3, 1.3, 2.2, 0, .36); win(s, 'wa', A, 3.95, .8, *g, .36, shut=(150, 0)); C = T(xs, Y0 + th, 0, rz=90); wall(s, 'c', C, yb - Y0 - th, 0, Z, [(3.0, .8, *g)], [(1.35, 1.15, 2.15)], O, I, .36, seed=8, **K); doorway(s, 'dc', C, 1.35, 1.15, 2.15, 0, .36, leaves=1); win(s, 'wc', C, 3.0, .8, *g, .36)
    iwl(s, 'i', T(X0 + th, yb, 0), xs - X0 - th, 0, Z, [(1.2, 1.15, 2.1)], I, I, .3, 3, 2.2, trim=None); archtop(s, 'ia', T(X0 + th, yb, 0), 1.2, 1.15, 2.1, .4, .3, I, I); iwl(s, 'j', T(xs, yb + .18, rz=90), Y1 - th - yb - .18, 0, Z, [(1.7, 1.2, 2.1)], I, I, .3, 4, 2.2, trim=None); archtop(s, 'ja', T(xs, yb + .18, rz=90), 1.7, 1.2, 2.1, .42, .3, I, I)
    deck(s, 'fl', X0 + th, xs + .0, Y0 + th, Y1 - th, F - .06, FL, 2, 3, 'fixed'); deck(s, 'fk', xs, X1 - th, yb, Y1 - th, F - .06, FL, 2, 2, 'fixed'); r = 1.55; q = .97; dc = (.75, 2.75); flat(s, 'rb', xs - .1, X1 - th + .1, yb - .1, Y1 - th + .1, Z, 4, 3, hole=(dc[0] - q, dc[0] + q, dc[1] - q, dc[1] + q), ends=(.5, .5)); flat(s, 'rl', X0 + th - .1, xs - .1, Y0 + th - .1, Y1 - th + .1, Z, 2, 4, beam='x', ends=(.6, .0)); dome(s, 'cu', *dc, Z, r, 1.5, .34)
    para(s, 'pn', o.F['n'], 0, W, Z, .5, .28); para(s, 'po', o.F['o'], 0, D - 2 * th, Z, .5, .28); para(s, 'ps', o.F['s'], 0, xs - X0 + .1, Z, .5, .28); para(s, 'pe', o.F['e'], yb - Y0 - .4, D - 2 * th, Z, .5, .28); para(s, 'pc', C, 0, yb - Y0 - th - .1, Z, .32, .26); para(s, 'pa', A, .2, 4.32, Z, .32, .26); horns(s, 'h', [(X0 + .17, Y0 + .17), (X0 + .17, Y1 - .17), (X1 - .17, Y1 - .17)], Z + .45); para(s, 'pf', o.F['s'], xs - X0 + .2, W, low, .1, .46); 
    n = 12; R = .26; massive(s, 'st', X1 - th - .75, yb - .18 - n * R, 1.5, Z, n, R, 0, low=-.3); deck(s, 'co', xs + .18, X1 - th, Y0 + th, yb - .18, .05, 'paveb', 2, 2, 'fixed')
    b = MB(); b.lathe([(.80, -.1), (.80, .42), (.74, .47), (.62, .47), (.58, .40), (.58, .16), (0, .16)], O, 8, T(.55, -2.25, 0, rz=22.5), smooth=False); [ba(b, 'tiles', (0, -.752, .22), .60, .38, T(.55, -2.25, 0, rz=45 * k)) for k in range(8)]; b.lathe([(.10, .1), (.08, .5), (.05, .8), (.22, .92), (.24, .96), (.20, .96), (0, .9)], O, 10, T(.55, -2.25, 0)); s.put(b, 'fo', 'fixed', 'brick', [box(.55, -2.25, .2, .7, .7, .27)])
    jars(s, 'ja', [(xs + .55, yb - .5, .24, .62, 'quarry'), (xs + 1.05, yb - .42, .18, .46, 'quarry'), (X1 - 1.75, Y0 + .75, .22, .58, 'enamel')], .05); rug(s, 'r0', .9, 2.6, F - .06, 1.7, 3.2, 90); divan(s, 'd0', xs + .2, xs + .85, 2.9, Y1 - th, F - .06, 1); tray(s, 't0', .75, 2.6, F - .06); chest(s, 'c0', X1 - th - .3, 1.4, F - .06, 90); shelf(s, 's0', T(X1 - th, 0, 0, rz=-90), -1.3, F + 1.55, 1.1, 4, 1); lyhty(s, *dc, F + 2.3, Z + 1.6)
    rug(s, 'r1', -3.0, -1.9, F - .06, 1.4, 2.8, 0, 'kilim2'); divan(s, 'd1', X0 + th, X0 + th + .7, -3.6, -1.3, F - .06, 3); lyhty(s, -3.0, -1.7, F + 2.05, Z - .3, 'lamp2'); b = MB(); [kori(b, -3.75 + i * .6, Y1 - th - .35, F - .06, .26, .32, k) for i, k in enumerate(('s3', 'orangef', 's0'))]; s.put(b, 'ko', 'panel', 'wood', [box(-3.15, Y1 - th - .35, F + .15, .85, .26, .2)], inner=True, hp=9); jars(s, 'jb', [(X0 + th + .3, 1.0, .25, .66, 'quarry'), (X0 + th + .32, 1.55, .19, .48, 'quarry')], F - .06); lyhty(s, -3.0, 2.3, F + 2.05, Z - .3, 'lamp3')
    b = MB(); B = [foot(b, X0 - .04, X1 + .04, Y0 - .04, Y1 + .04, .02, CO, out=.05, deep=.7, ledge=.05)]; s.put(b, 'base', 'fixed', 'rock', B); s.mark('door', .7, Y0 - 1.5, 0); return s
def ghorfa():
    """Storehouse: two vaults on top of two rooms, a ledge in front of the upper doors, stairs at the side."""
    s = town('ghorfa'); W, D, th, F, Z = 5.8, 5.8, .42, .12, 2.7; o = Shell(s, W, D, th, 2.0); x0, x1, y0, y1 = inner(o); o.storey(0, F, Z, O, I, {'n': [(-1.45, .7, F + 1.2, F + 1.85, {'open': 1})], 'e': [(.5, .7, F + 1.1, F + 1.85, {'open': 1})]}, {'s': [(-1.45, 1.1, 2.05), (1.45, 1.1, 2.05)], 'n': [(1.45, 1.05, 2.05)]}, 3, core=CO, make=mpanel)
    [doorway(s, f'd{i}', o.F['s'], o.u('s', x), 1.1, 2.05, F, th, leaves=1, open_=(100 - 8 * i, 0)) for i, x in enumerate((-1.45, 1.45))]; doorway(s, 'dn', o.F['n'], o.u('n', 1.45), 1.05, 2.05, F, th, leaves=1); win(s, 'wn', o.F['n'], o.u('n', -1.45), .7, F + 1.2, F + 1.85, th, grille=True); win(s, 'we', o.F['e'], o.u('e', .5), .7, F + 1.1, F + 1.85, th); iwl(s, 'i', T(0, y0, rz=90), y1 - y0, F, Z, [(3.4, 1.15, 2.05)], I, I, .32, 5, 2.4, trim=None); archtop(s, 'ia', T(0, y0, rz=90), 3.4, 1.15, F + 2.05, .4, .32, I, I)
    simpledeck(s, 'fl', o, F, FL, 2, 2, kind='fixed'); flat(s, 'r', x0 - .1, x1 + .1, y0 - .1, y1 + .1, Z, 2, 3, beam='x', ends=(.3, .3)); ground(s, W, D, F); yu = -1.25; UD = D / 2 - yu; ZS, R = Z + 1.35, 1.3; Uy = (yu + D / 2) / 2; u = Shell(s, W, UD, .38, 2.0)
    with s.at(T(0, Uy, 0), 'u'):
        u.storey(1, Z, ZS, O, I, {}, {}, 8, core=CO, skip='sn', make=mpanel); ux0, ux1, uy0, uy1 = inner(u)
        for i, c in enumerate((W / 4, W * 3 / 4)):
            f = lambda x, c=c: ZS + (R + .12) * math.sqrt(max(0, 1 - ((x - c) / (W / 4)) ** 2))
            for d, M, hs in (('s', u.F['s'], [(c - .5, c + .5, Z - .01, Z + 1.95)]), ('n', u.F['n'], [(c - .3, c + .3, Z + 1.0, Z + 1.6)])):
                [mpanel(s, f'{d}{i}{k}', M, c + a, c + e, Z, f, hs, O, I, .38, seed=i * 7 + k, ends=(i == 0 and k == 0, i == 1 and k == 2), core=CO) for k, (a, e) in enumerate(((-W / 4, -.5), (-.5, .5), (.5, W / 4)))]; b = MB(); rim(b, [(c - W / 4 * math.cos(math.pi * q / 14), ZS + (R + .12) * math.sin(math.pi * q / 14)) for q in range(15)], .38, M); s.put(b, f'rm{d}{i}', 'beam', 'brick', [mbox(M, (c + k, 0, f(c + k)), (.45, .19, .06)) for k in (-.55, .55)], hp=60, ghost=True)
            doorway(s, f'd{i}', u.F['s'], c, 1.0, 1.95, Z, .38, leaves=1, open_=(96 + 8 * i, 0)); barrel(s, f'v{i}', c - W / 2 - W / 4, c - W / 2 + W / 4, uy0, uy1, ZS, R, .18, 2)
        iwl(s, 'i', T(0, uy0, rz=90), uy1 - uy0, Z, ZS + .1, [(1.9, 1.1, 1.75)] if False else [], I, I, .32, 6, 1.9, trim=None); b = MB(); [pot(b, x, y, Z, r, h, m) for x, y, r, h, m in ((-2.2, 1.5, .27, .72, 'quarry'), (-1.6, 1.6, .22, .56, 'quarry'), (-2.25, .85, .2, .5, 'quarry'), (2.2, 1.5, .25, .66, 'quarry'))]; s.put(b, 'ja', 'panel', 'glass', [box(x, y, Z + h / 2, r * .8, r * .8, h / 2) for x, y, r, h in ((-2.2, 1.5, .27, .72), (-1.6, 1.6, .22, .56), (-2.25, .85, .2, .5), (2.2, 1.5, .25, .66))], inner=True, hp=9); b = MB(); [sack(b, x, y, Z, i, .62, .22) for i, (x, y) in enumerate(((1.2, 1.55), (.65, 1.6), (.9, 1.1)))]; s.put(b, 'sa', 'panel', 'canvas', [box(.9, 1.4, Z + .3, .5, .4, .3)], inner=True, hp=30)
    n = 13; R_ = .28; ye = -D / 2 + 1.6; massive(s, 'st', W / 2 + .75, ye + n * R_, 1.5, Z, n, R_, 1.6, sg=-1); para(s, 'pl', o.F['s'], .0, W, Z, .38, .24); b = MB(); [kori(b, x, y, F, .28, .34, k) for x, y, k in ((-2.1, 2.05, 's3'), (-1.45, 2.1, 's0'), (2.1, -.2, 'orangef'))]; s.put(b, 'ko', 'panel', 'wood', [box(-1.78, 2.07, F + .18, .6, .28, .18), box(2.1, -.2, F + .18, .26, .26, .18)], inner=True, hp=9); b = MB(); [sack(b, x, y, F, i + 5, .66, .23) for i, (x, y) in enumerate(((2.1, .9), (2.1, 1.4), (1.55, 1.25)))] if False else [sack(b, x, y, F, i + 5, .66, .23) for i, (x, y) in enumerate(((.5, -1.9), (.5, -1.4)))]; s.put(b, 'sb', 'panel', 'canvas', [box(.5, -1.65, F + .3, .24, .5, .32)], inner=True, hp=30); [lyhty(s, sx * 1.45, .2, F + 1.95, Z - .3, f'lamp{i}') for i, sx in enumerate((-1, 1))]; s.mark('door', -1.45, -D / 2 - 1.4, 0); return s
def kubba():
    """The domed house by the pool: one room, a door on three sides, cool and white."""
    s = town('kubba'); W, D, th, F, Z = 5.0, 5.0, .5, .3, 3.0; o = Shell(s, W, D, th, 1.7); x0, x1, y0, y1 = inner(o); g = (F + 1.0, F + 1.9); o.storey(0, F, Z, O, I, {'o': [(0, .8, *g, {'open': 1})]}, {'s': [(0, 1.5, 2.3)], 'n': [(0, 1.15, 2.2)], 'e': [(0, 1.15, 2.2)]}, 11, core=CO, make=mpanel); doorway(s, 'ds', o.F['s'], o.u('s', 0), 1.5, 2.3, F, th, arch=.7); [doorway(s, 'd' + k, o.F[k], o.u(k, 0), 1.15, 2.2, F, th, arch=.5, leaves=0) for k in 'ne']; win(s, 'wo', o.F['o'], o.u('o', 0), .8, *g, th, grille=True)
    simpledeck(s, 'fl', o, F, 'paveb', 2, 2, kind='fixed'); q = 1.32; flat(s, 'r', x0 - .1, x1 + .1, y0 - .1, y1 + .1, Z, 3, 3, hole=(-q, q, -q, q), skip=True); dome(s, 'cu', 0, 0, Z, 2.04, 1.9, .42, seg=8); [para(s, 'p' + k, o.F[k], 0, o.L[k], Z, .34, .3) for k in 'seno']; horns(s, 'h', [(sx * (W / 2 - .22), sy * (D / 2 - .22)) for sx in (-1, 1) for sy in (-1, 1)], Z + .28, .62, .44)
    b = MB(); B = [foot(b, -W / 2 - .5, W / 2 + .5, -D / 2 - .5, D / 2 + .5, F, O, out=.03, deep=.7, ledge=.03)]; [B.extend(steps(b, sides(W, D)[k] @ T(0, -.5, 0), W / 2, w, F, 2, O, run=.32)) for k, w in ((0, 2.4), (1, 1.6), (2, 1.6))]; s.put(b, 'base', 'fixed', 'rock', B); divan(s, 'd0', x0, x0 + .6, y1 - 1.5, y1, F, 2); divan(s, 'd1', x1 - .6, x1, y0, y0 + 1.2, F, 5); rug(s, 'r0', 0, 0, F, 1.5, 2.9, 0); jars(s, 'ja', [(x0 + .35, y0 + .4, .24, .62, 'quarry'), (x0 + .85, y0 + .34, .17, .44, 'enamel')], F); lyhty(s, 0, 0, F + 2.4, Z + 1.9); s.mark('door', 0, -D / 2 - 1.8, 0); return s
if __name__ == '__main__': main('wadi', [menzel, souk, dar, ghorfa, kubba])
