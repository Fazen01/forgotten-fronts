"""Building kit for the golden hill in Burma: roofs in tiers with golden flames along their edges, red pillars, carved friezes, golden spires.
Yaw 0 looks north: a stairway climbs towards +y."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rodoslinna import *
W, GOLD, GC, TK, TC, RD, RC, LQ, CT, BR, RR, RG, ZN = 'limew', 'goldleaf', 'goldcarve', 'teakdark', 'teakcarve', 'redteak', 'redcarve', 'lacq', 'courttile', 'oldbrick', 'roofred', 'roofgreen', 'roofzinc'
CARVE = {'flame': (0, 192), 'scroll': (192, 384), 'bead': (384, 448)}; TI, TF = 'teakin', 'teakfl'  # teak inside houses is lighter: rubbed and oiled
DOOR, PANEL = (0, 448, 512, 1024), (512, 448, 1024, 1024)
FL = [(0, .28), (.06, .45), (.12, .32), (.17, .58), (.25, .42), (.33, .76), (.40, .52), (.5, .97), (.60, .52), (.67, .76), (.75, .42), (.83, .58), (.88, .32), (.94, .45), (1, .28)]; FS = [(0, .32), (.17, .60), (.27, .42), (.5, .97), (.73, .42), (.83, .60), (1, .32)]
def frieze(b, M, x0, x1, z, h, kind='scroll', mat=GC, y=0):
    """Strip of carving, facing -y; the picture repeats as often as it fits."""
    a, e = CARVE[kind]; k = max(1, round((x1 - x0) / (h * 256 / (e - a)))); sign(b, (0, a, 256 * k, e), ((x0 + x1) / 2, y, z + h / 2), x1 - x0, h, M, mat)
def fringe(b, M, x0, x1, z, h, mat=GC, y=0, down=False, fine=False, zf=None, w=None):
    """A row of golden flames, cut out, seen from both sides. zf(x): how much higher the edge lies at x."""
    P = FL if fine else FS; n = max(1, round((x1 - x0) / (w or h * 1.35))); c = (x1 - x0) / n; sg = -1 if down else 1; zf = zf or (lambda x: 0)
    for i in range(n):
        X = [x0 + c * (i + u) for u, _ in P]; v = [(x, y, z + zf(x)) for x in X] + [(x, y, z + zf(x) + sg * h * t) for x, (_, t) in zip(X, P)]; m = len(P); uv = [((i % 4 + u) / 4, 1 - 188 / 1024) for u, _ in P] + [((i % 4 + u) / 4, 1 - 192 * (1 - t) / 1024) for u, t in P]; F = [(k, k + 1, m + k + 1, m + k) for k in range(m - 1)]; F = F if not down else [q[::-1] for q in F]
        b.add(v, F, [[uv[q] for q in f] for f in F], mat, False, M); F = [q[::-1] for q in F]; b.add(v, F, [[uv[q] for q in f] for f in F], mat, False, M)
def flame(b, M, w, h, mat=GC, t=.05, n=3):
    """One free-standing ornament of flames (over a door, on a corner), a little thick."""
    P = []
    for i in range(n, 0, -1): u = i / n * .5; P += [(-u, .06 + .20 * (1 - i / n)), (-u * .97 - .02, .30 + .42 * (1 - (i - .3) / n) ** 1.1), (-u + .5 / n * .55, .22 + .38 * (1 - i / n))]
    P += [(0, 1)]; P += [(-x, z) for x, z in P[-2::-1]]; Q = [(x * w, z * h) for x, z in P]; m = len(Q); v = [(x, sg * t / 2, z) for sg in (-1, 1) for x, z in Q] + [(x, sg * t / 2, 0) for sg in (-1, 1) for x, _ in Q]; U = lambda x, z: (.75 + x / w * .42, .29 + z / h * .42)
    for s_, o in ((0, 1), (1, -1)): F = [(2 * m + s_ * m + k, 2 * m + s_ * m + k + 1, s_ * m + k + 1, s_ * m + k)[::o] for k in range(m - 1)]; b.add(v, F, [[U(v[q][0], v[q][2]) for q in f] for f in F], mat, False, M)
    F = [(k, k + 1, m + k + 1, m + k) for k in range(m - 1)]; b.add(v, F, [[(.70, .3 + .02 * j) for j in range(4)] for f in F], mat, False, M)
def rise_(x, y, z0, z1, d=.55): n = max(2, round((z1 - z0) / d)); return [(x, y, z0 + (z1 - z0) * i / n) for i in range(n + 1)]  # light is worked out at the rings only: with rings just at the ends (in the ground, under the roof) a pillar would be black
def qbox(b, x0, x1, y0, y1, z0, z1, mat, M=None, cell=.8):
    """Upright box whose sides are cut into pieces, so that light can change along it."""
    for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): quad(b, [(*p, z0), (*q, z0), (*q, z1), (*p, z1)], mat, M, cell=cell)
    quad(b, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], mat, M, cell=cell)
def column(s, id, x, y, z0, z1, r=.15, mat=RD, hp=260, base=True, cap_=True, kind='beam', seg=10):
    """Lacquered pillar: stone lotus foot, golden stencils up to the height of a man, golden capital."""
    b = MB(); a = z0 + (.16 if base else 0); m = min(z1 - .5, z0 + 1.5); b.tube(rise_(x, y, a, m), r * 1.015, LQ, seg, caps=False, uvk=1.2); b.tube(rise_(x, y, m, z1), r, mat, seg, caps=False)
    if base: b.lathe([(r * 1.7, z0 - .05), (r * 1.75, z0 + .05), (r * 1.35, z0 + .11), (r * 1.2, z0 + .17), (r, z0 + .18)], W, seg, T(x, y, 0))
    b.lathe([(r * 1.02, m - .02), (r * 1.12, m), (r * 1.12, m + .05), (r * 1.0, m + .07)], GOLD, seg, T(x, y, 0))
    if cap_: b.lathe([(r * 1.0, z1 - .34), (r * 1.15, z1 - .30), (r * 1.08, z1 - .22), (r * 1.5, z1 - .06), (r * 1.5, z1)], GOLD, seg, T(x, y, 0))
    s.put(b, id, kind, 'wood', [box(x, y, (z0 + z1) / 2, r, r, (z1 - z0) / 2)], hp=hp)
def tier(s, id, hx, hy, z, rise, ov, tx, ty, cover=RR, cx=0, cy=0, up=.34, neck=.5, hp=120, fine=False, n=6, m=3, under=RD, edge=GC, horn=.55, plain=False):
    """One roof of a tower of roofs: walls below reach hx, hy from the middle; the roof runs from ov outside them up to tx, ty. Slopes hollow like a sail, corners drawn up, golden flames below the edge; on it the low wall that carries the next roof."""
    b = MB(); B = []
    for k in range(4):
        M = T(cx, cy, 0, rz=90 * k); a, d, at, dt = (hx + ov, hy + ov, tx, ty) if k % 2 == 0 else (hy + ov, hx + ov, ty, tx); run = d - dt; L = math.hypot(run, rise); lift = lambda x, t: up * min(1, abs(x) / (a + (at - a) * t)) ** 5 * (1 - t) ** 2; P = []
        for j in range(m + 1):
            t = j / m; hw = a + (at - a) * t; P += [((-1 + 2 * i / n) * hw, -(d - run * t), z + rise * (.80 * t + .20 * t ** 3) + lift((-1 + 2 * i / n) * hw, t)) for i in range(n + 1)]
        F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]; uv = [(p[0], (q // (n + 1)) / m * L) for q, p in enumerate(P)]; b.add(P, F, [[uv[q] for q in f] for f in F], cover, True, M); lo = [(x, y, q - .06) for x, y, q in P]; b.add(lo, [f[::-1] for f in F], [[uv[q] for q in f[::-1]] for f in F], under, True, M)
        for i in range(n): p, q = P[i], P[i + 1]; quad(b, [(p[0], p[1] - .015, p[2] - .13), (q[0], q[1] - .015, q[2] - .13), (q[0], q[1] - .015, q[2] + .035), (p[0], p[1] - .015, p[2] + .035)], edge, M, [(i * a * 2 / n * 1.2, 1 - 446 / 1024), ((i + 1) * a * 2 / n * 1.2, 1 - 446 / 1024), ((i + 1) * a * 2 / n * 1.2, 1 - 386 / 1024), (i * a * 2 / n * 1.2, 1 - 386 / 1024)], 9)
        if not plain: fringe(b, M, -a, a, z - .11, .30, edge, -d - .01, True, fine, lambda x: lift(x, 0), .42)
        b.tube([((at + (a - at) * t), -(dt + run * t), z + rise * (.80 * (1 - t) + .20 * (1 - t) ** 3) + up * t ** 2 + .03) for t in (0, .33, .66, 1.0)], .055, edge, 5, caps=True, M=M)
        if horn: flame(b, M @ T(a + .02, -d - .02, z + up - .02, rz=-45), horn * .8, horn, edge, .04, 2)
        for q in range(2): t0, t1 = q / 2, (q + 1) / 2; za, ze = (z + rise * (.80 * t + .20 * t ** 3) for t in (t0, t1)); l = math.hypot(run / 2, ze - za); B.append(mbox(M @ T(0, -(d - run * (t0 + t1) / 2), (za + ze) / 2 - .02, rx=math.degrees(math.atan2(ze - za, run / 2))), (0, 0, 0), (a + (at - a) * (t0 + t1) / 2 + .02, l / 2, .06)))
    zt = z + rise
    if neck:
        for k in range(4): M = T(cx, cy, 0, rz=90 * k); at, dt = (tx, ty) if k % 2 == 0 else (ty, tx); quad(b, [(-at, -dt, zt - .12), (at, -dt, zt - .12), (at, -dt, zt + neck), (-at, -dt, zt + neck)], RD, M, cell=9); frieze(b, M, -at + .04, at - .04, zt + .06, min(.34, neck - .1), 'scroll', edge, -dt - .012)
        B.append(box(cx, cy, zt + neck / 2, tx, ty, neck / 2))
    s.put(b, id, 'roof', 'wood', B, hp=hp); return zt + neck
def spire(s, id, x, y, z, h, r=.42, mat=GOLD, hp=110):
    """Golden point: lotus, rings, bud, umbrella."""
    b = MB(); f = lambda P: [(q * r, z + t * h) for q, t in P]; b.lathe(f([(1.5, -.03), (1.45, .03), (1.05, .06), (1.2, .10), (1.25, .14), (.8, .18), (.9, .22), (.62, .27), (.70, .31), (.48, .36), (.55, .40), (.36, .45), (.42, .52), (.34, .62), (.16, .74), (.10, .78)]), mat, 10, T(x, y, 0)); b.lathe(f([(.62, .775), (.60, .80), (.12, .86)]), mat, 9, T(x, y, 0)); b.lathe(f([(.12, .775), (.62, .775)]), mat, 9, T(x, y, 0)); b.lathe(f([(.42, .85), (.40, .87), (.09, .92), (.04, .98), (0, 1.0)]), mat, 8, T(x, y, 0)); s.put(b, id, 'beam', 'wood', [box(x, y, z + h * .4, r * .8, r * .8, h * .43)], hp=hp)
def pyat(s, id, hx, hy, z, n=3, k=.62, rise=.95, ov=.75, cover=RR, cx=0, cy=0, sp=2.6, neck=.55, up=.34, fine=False, ovy=None, sr=.42, plain=False):
    """n roofs one above the other, and the spire."""
    for i in range(n): tx, ty = hx * k, hy * k; z = tier(s, f'{id}{i}', hx, hy, z, rise, ov, tx, ty, cover, cx, cy, up * (.9 ** i), neck, fine=fine, horn=.62 * .88 ** i, n=6 if i < 2 else 4, plain=plain); hx, hy, ov, rise, neck = tx, ty, ov * .80, rise * .86, neck * .88
    q = MB(); quad(q, [(cx - hx, cy - hy, z), (cx + hx, cy - hy, z), (cx + hx, cy + hy, z), (cx - hx, cy + hy, z)], GOLD, cell=9); s.put(q, f'{id}t', 'roof', 'wood', [box(cx, cy, z - .03, hx, hy, .03)], hp=80); spire(s, id + 's', cx, cy, z, sp, sr); return z + sp
def steps(b, x0, x1, y0, z0, n, run, h, low=-.7, tread=CT, riser=W, M=None, B=None, sides=True):
    """Solid stairs towards +y; boxes go into B."""
    for i in range(n):
        a, e, z = y0 + i * run, y0 + (i + 1) * run, z0 + (i + 1) * h; quad(b, [(x0, a, z), (x1, a, z), (x1, e, z), (x0, e, z)], tread, M, cell=1.6); quad(b, [(x0, a, z - h), (x1, a, z - h), (x1, a, z), (x0, a, z)], riser, M, cell=1.6)
        if sides: zl = z0 + i * h + low; quad(b, [(x1, a, zl), (x1, e, zl), (x1, e, z), (x1, a, z)], riser, M, cell=2); quad(b, [(x0, e, zl), (x0, a, zl), (x0, a, z), (x0, e, z)], riser, M, cell=2)
        if B is not None: zl = z0 + i * h + low; B.append(mbox(M or I4, ((x0 + x1) / 2, (a + e) / 2, (z + zl) / 2), ((x1 - x0) / 2, run / 2 + .005, (z - zl) / 2)))
def lampion(s, x, y, z, top, id='lamp'): lyhty(s, x, y, z, top, id)
def bud(b, x, y, z, r=.16, h=.5, mat=GOLD): b.lathe([(r * 1.2, z - .02), (r * 1.25, z + .05 * h), (r * .7, z + .14 * h), (r, z + .34 * h), (r * .92, z + .52 * h), (r * .4, z + .82 * h), (0, z + h)], mat, 9, T(x, y, 0))
