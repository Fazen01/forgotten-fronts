"""Building kit for the Lofoten harbour: board cabins, turf and slate roofs, walks of planks on piles, dried cod, rigging. Yaw 0: the front looks south (-y). Height 0 is where one walks: the ground, or the planks of the quays."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sisustus import *
from viipuri import inner, base
from satama import rope, coil
from village import hull
DEEP = -5.2  # how far piles go down below the planks
def piles(b, B, XY, z1=-.24, z0=DEEP, r=.13, seed=0, mat='creosote'):
    """Round piles, a dark wet foot with weed on it. XY: list of places."""
    q = random.Random(seed)
    for x, y in XY: k = r * q.uniform(.88, 1.12); b.tube([(x + q.uniform(-.05, .05), y + q.uniform(-.05, .05), z0), (x, y, z1)], [k * 1.1, k], mat, 7); B.append(box(x, y, (z0 + z1) / 2, k, k, (z1 - z0) / 2))
def boards(b, x0, x1, y0, y1, z=0, along='x', mat='planks', w=.19, seed=0, gap=.012, skip=0, th=.05):
    """Planks side by side; along: which way the plank runs. skip: how many are missing (share)."""
    q = random.Random(seed); n = max(1, round(((y1 - y0) if along == 'x' else (x1 - x0)) / w))
    for i in range(n):
        if skip and q.random() < skip: continue
        t = q.uniform(-.004, .004); e = q.uniform(-.03, .05); r = q.uniform(-.3, .3)
        if along == 'x': d = (y1 - y0) / n; b.box(((x0 + x1) / 2, y0 + d * (i + .5), z - th / 2 + t), (x1 - x0 + e, d - gap, th), mat, (0, 0, r), grain=0)
        else: d = (x1 - x0) / n; b.box((x0 + d * (i + .5), (y0 + y1) / 2, z - th / 2 + t), (d - gap, y1 - y0 + e, th), mat, (0, 0, r), grain=1)
def platform(s, id, x0, x1, y0, y1, along='y', step=2.6, seed=0, hole=None, edge=.1, z0=DEEP):
    """Planks on joists on piles. In pieces of about 3 m that can break; the piles stay."""
    b = MB(); B = []; nx, ny = max(1, round((x1 - x0) / step)), max(1, round((y1 - y0) / step)); P = [(x0 + edge + (x1 - x0 - 2 * edge) * i / nx, y0 + edge + (y1 - y0 - 2 * edge) * j / ny) for i in range(nx + 1) for j in range(ny + 1)]; piles(b, B, P, seed=seed, z0=z0)
    for j in range(ny + 1): y = y0 + edge + (y1 - y0 - 2 * edge) * j / ny; ybox(b, x0, x1, y - .09, y + .09, -.26, -.05, 'creosote')
    for i in range(nx): x = x0 + (x1 - x0) * (i + .5) / nx; b.tube([(x - (x1 - x0) / nx * .46, y0 + edge, -.5), (x + (x1 - x0) / nx * .46, y0 + edge, -2.6)], .06, 'creosote', 6); b.tube([(x + (x1 - x0) / nx * .46, y1 - edge, -.5), (x - (x1 - x0) / nx * .46, y1 - edge, -2.6)], .06, 'creosote', 6)
    s.put(b, id + 'p', 'fixed', 'wood', B); m, k = max(1, round((x1 - x0) / 3)), max(1, round((y1 - y0) / 3))
    for i in range(m):
        for j in range(k):
            a, e, c, d = x0 + (x1 - x0) * i / m, x0 + (x1 - x0) * (i + 1) / m, y0 + (y1 - y0) * j / k, y0 + (y1 - y0) * (j + 1) / k; b = MB(); boards(b, a, e, c, d, 0, along, seed=seed + i * 7 + j); s.put(b, f'{id}{i}{j}', 'beam', 'wood', [box((a + e) / 2, (c + d) / 2, -.05, (e - a) / 2, (d - c) / 2, .05)], hp=220)
def handrail(s, id, pts, z=0, h=.98, mat='wood', gaps=(), hp=30, step=1.9, low=True):
    """Posts and two rails along a line, in pieces of one bay."""
    k = 0
    for (ax, ay), (ex, ey) in zip(pts, pts[1:]):
        L = math.dist((ax, ay), (ex, ey)); n = max(1, round(L / step))
        for i in range(n):
            p, q = [(ax + (ex - ax) * t, ay + (ey - ay) * t) for t in (i / n, (i + 1) / n)]; m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); k += 1
            if any(math.dist(m, g[:2]) < g[2] for g in gaps): continue
            b = MB(); [ybox(b, u - .045, u + .045, v - .045, v + .045, z - .05, z + h, mat, ch=.006) for u, v in (p, q)]; a = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])); l = L / n
            for zz, t in ((h, .05), (h * .52, .035)) if low else ((h, .05),): b.box((m[0], m[1], z + zz), (l + .08, .09, t), mat, (0, 0, a), grain=0, ch=.006)
            s.put(b, f'{id}{k}', 'panel', 'wood', [mbox(T(m[0], m[1], z, rz=a), (0, 0, h / 2), (l / 2, .04, h / 2))], hp=hp)
def turfroof(s, W, D, top, pitch, ov=.42, ovx=.4, n=3, id='r', seed=0):
    """Turf on birch bark: thick green slopes held by a board, tufts along the ridge."""
    t = math.tan(rad(pitch)); c = math.cos(rad(pitch)); L = (D / 2 + ov) / c; X = W / 2 + ovx; q = random.Random(seed)
    for g in (-1, 1):
        for i in range(n):
            a, e = -X + 2 * X * i / n, -X + 2 * X * (i + 1) / n; M = Matrix.Translation((0, g * (D / 2 + ov), top - ov * t)) @ Matrix.Rotation(rad(0 if g < 0 else 180), 4, 'Z') @ Matrix.Rotation(rad(pitch), 4, 'X'); u, v = (a, e) if g < 0 else (-e, -a); b = MB(); ybox(b, u, v, 0, L, .0, .05, 'planks', M)
            nx, ny = max(2, round((v - u) / .5)), max(3, round(L / .5)); f = lambda x, y: .20 + .035 * nz(x * 2.1 + seed, y * 2.3 + g) - .08 * (y < .12) - (.0 if y < L - .1 else .02); grid(b, u, v, .02, L + .03, f, 'turf', nx, ny, M=M, skirt=.05)
            ybox(b, u, v, -.04, .02, -.02, .17, 'oldlog', M); [b.tube([(x, -.03, .1), (x, .35, .12)], .025, 'wood', 5, M=M) for x in (u + .4, v - .4)]; s.put(b, f'{id}{"ab"[g > 0]}{i}', 'roof', 'wood', [mbox(M, ((u + v) / 2, L / 2, .1), ((v - u) / 2, L / 2, .11))], hp=80)
    b = MB(); [b.box((x * X, g * (D / 2 + ov) / 2, top + (D / 2) * t / 2 - ov * t / 2 + .08), (.05, L + .1, .24), 'white', (-g * pitch, 0, 0), grain=1) for x in (-1, 1) for g in (-1, 1)]; s.put(b, id + 't', 'window', 'wood', [box(0, 0, top + D / 2 * t, X, .1, .1)], ghost=True, hp=40)
def slateroof(s, W, D, top, pitch, ov=.35, ovx=.35, nx=4, nj=2, under='planks', cover='schiefer', eave='white', id='r'): return tile_roof(s, W, D, top, pitch, ov, ovx, nx, nj, cover, under, eave, id=id)
def pipe(s, x, y, z0, z1, id='savu'): b = MB(); b.tube([(x, y, z0), (x, y, z1)], .085, 'tinblack', 9); b.lathe([(.0, .22), (.17, .1), (.17, .08), (.085, .02)], 'tinblack', 9, M=T(x, y, z1)); s.put(b, id, 'window', 'steel', [box(x, y, (z0 + z1) / 2, .09, .09, (z1 - z0) / 2)], hp=30)
def ironstove(s, id, x, y, z, rz=0):
    b = MB(); M = T(x, y, z, rz=rz); ybox(b, -.3, .3, -.22, .22, .16, .66, 'iron', M, ch=.02); ybox(b, -.34, .34, -.26, .26, .66, .7, 'iron', M, ch=.01); [ybox(b, u - .03, u + .03, v - .03, v + .03, 0, .16, 'iron', M) for u in (-.25, .25) for v in (-.17, .17)]; ybox(b, -.17, .17, -.24, -.21, .26, .56, 'rust', M, ch=.01); b.lathe([(0, .7), (.12, .7), (.14, .84), (.1, .92), (0, .93)], 'tinblue' if False else 'enamel', 10, M=M @ T(.12, 0)); s.put(b, id, 'fixed', 'steel', [mbox(M, (0, 0, .36), (.32, .25, .36))])
def bunk(s, id, x, y, z, rz=0):
    """Two beds, one over the other."""
    b = MB(); M = T(x, y, z, rz=rz); [ybox(b, u - .04, u + .04, v - .04, v + .04, 0, 1.75, 'painted', M) for u in (-.42, .42) for v in (-.95, .95)]
    for h in (.38, 1.28): ybox(b, -.44, .44, -.97, .97, h - .06, h, 'painted', M); ybox(b, .4, .44, -.97, .97, h, h + .16, 'painted', M); pillow(b, -.38, .38, -.92, .92, h, .16, M, 5, int(x * 7 + h * 10), 'blanket'); pillow(b, -.3, .3, .55, .9, h + .1, .14, M, 4, 3, 'bedding')
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .3), (.44, .97, .3)), mbox(M, (0, 0, 1.3), (.44, .97, .12))], inner=True, hp=60)
def cod(b, x, y, z, L=.62, rz=0, seed=0):
    """Pair of dried cod, hung by the tails over a pole."""
    q = random.Random(seed)
    for g in (-1, 1):
        M = T(x, y, z, rz=rz) @ T(0, g * .055, 0, rx=g * 5 + q.uniform(-4, 4), rz=q.uniform(-14, 14)); l = L * q.uniform(.85, 1.12); P = [(0, .012), (-.12, .035), (-.34, .055), (-.72, .075), (-.92, .05), (-1, .012)]; V_ = []; F_ = []
        for h, r in P: V_ += [(-r, 0, h * l), (0, -r * .42, h * l), (r, 0, h * l), (0, r * .42, h * l)]
        for i in range(len(P) - 1):
            for k in range(4): F_.append((i * 4 + k, i * 4 + 4 + k, i * 4 + 4 + (k + 1) % 4, i * 4 + (k + 1) % 4))
        b.add(V_, F_, [[(V_[i][0] * 2 + .3 * V_[i][1] + seed * .13, V_[i][2]) for i in f] for f in F_], 'cod' if q.random() < .6 else 'codd', True, M)
def barrel(b, x, y, z=0, r=.29, h=.86, M=None, mat='kaluo', lid=True, seed=0):
    A = (M or I4) @ T(x, y, z, rz=seed * 31); turned(b, 0, 0, [(r * .86, 0), (r * .98, h * .25), (r * 1.04, h * .5), (r * .98, h * .77), (r * .87, h)], 'kalut', A, 14, 'staves'); b.lathe([(0, h - .04), (r * .85, h - .04)][::-1], 'planks', 14, M=A)
def barrels(s, id, L, hp=60, inner=False):
    """Barrels: (x, y, z, seed) standing, (x, y, z, seed, turn) lying."""
    b = MB(); B = []
    for x, y, z, k, *t in L:
        if t: barrel(b, 0, 0, 0, M=T(x, y, z + .3, rz=t[0]) @ T(rx=90) @ T(0, 0, -.43), seed=k); B.append(mbox(T(x, y, z + .28, rz=t[0]), (0, 0, 0), (.27, .42, .27)))
        else: barrel(b, x, y, z, seed=k); B.append(box(x, y, z + .43, .27, .27, .43))
    s.put(b, id, 'panel', 'wood', B, hp=hp, inner=inner)
def fishbox(b, x, y, z, rz=0, full=True, seed=0):
    M = T(x, y, z, rz=rz); q = random.Random(seed); [ybox(b, -.42, .42, g * .26 - .012, g * .26 + .012, 0, .24, 'planks', M) for g in (-1, 1)]; [ybox(b, g * .42 - .012, g * .42 + .012, -.26, .26, 0, .24, 'planks', M) for g in (-1, 1)]; ybox(b, -.42, .42, -.26, .26, .01, .03, 'planks', M)
    if full: [cod(b, x + .36 * math.cos(rad(rz)), y + .36 * math.sin(rad(rz)), z + .2, .7, rz, seed + k) for k in ()]; grid(b, -.4, .4, -.24, .24, lambda u, v: .19 + .035 * nz(u * 9 + seed, v * 11), 'codd', 8, 5, M=M)
