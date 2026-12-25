"""The harbour of the town: bridge to the castle, stairs and ladders in the quay, boats, a barge, a pier, a crane and cargo. All in one file.
Run: FF_SUMMER=1 blender -b --factory-startup -P tools/blender/satama.py. Things that belong in the water have z = 0 at its surface; the quay is 1.75 m above it and the bed 1.15 m below."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitcity import *
from linna import block
from village import hull
TOP, BED = 1.75, -1.15
def linnansilta():
    """Stone bridge along x, 22 m long and 8 m wide, on three low arches one can wade through. z = 0 is the street. Solid walls over the pillars to kneel behind, iron railings between them."""
    s = town('linnansilta'); s.ground = False; L, W, A = 22.0, 8.0, 2.6; C = (-6.7, 0, 6.7); SP, LOW = -1.5, -3.3; X = L / 2; hump = lambda x: .42 * max(0, 1 - (x / X) ** 2)
    def arch(x):
        for c in C:
            if abs(x - c) < A - 1e-6: return SP + (hump(x) - .55 - SP) * math.sqrt(1 - ((x - c) / A) ** 2)
        return LOW
    xs = [-X]
    for c in C: xs += [c - A] + [c - A * math.cos(a) for a in np.linspace(0, math.pi, 19)][1:-1] + [c + A]
    xs.append(X); b = MB(); Y = W / 2
    for sy in (-1, 1):
        o = (lambda c: c) if sy < 0 else (lambda c: c[::-1])
        for a, e in zip(xs, xs[1:]):
            m = (a + e) / 2; open_ = any(abs(m - c) < A for c in C); za, ze = (arch(a) if arch(a) > LOW else SP, arch(e) if arch(e) > LOW else SP) if open_ else (LOW, LOW); n = 1 if open_ else 2
            for k in range(n): p, q = a + (e - a) * k / n, a + (e - a) * (k + 1) / n; zp, zq = (za, ze) if open_ else (LOW, LOW); quad(b, o([(p, sy * Y, zp), (q, sy * Y, zq), (q, sy * Y, hump(q) - .08), (p, sy * Y, hump(p) - .08)]), 'ashlar', cell=1.4)
        for c in C:  # ring of cut stones round each arch
            for k in range(13): r = hump(c) - .55 - SP; u = -1 + 2 * (k + .5) / 13; t = math.acos(max(-1, min(1, -math.copysign(abs(u) ** .8, u)))); nx, nz_ = -math.cos(math.pi - t) * r, math.sin(t) * A; l = math.hypot(nx, nz_); nx, nz_ = nx / l, nz_ / l; b.box((c + math.cos(t) * A * 1 + nx * .22, sy * (Y + .015), SP + math.sin(t) * r + nz_ * .22), (.43, .1, .46), 'granite', (0, math.degrees(math.atan2(nx, nz_)), 0), ch=.012)
        for k in range(22): a, e = -X + k, -X + k + 1; an = math.degrees(math.atan2(hump(a) - hump(e), 1)); b.box((a + .5, sy * (Y - .05), hump(a + .5) - .02), (.99, .5, .24), 'granite', (0, an, 0), ch=.02)
    for c in C:
        P = [(c - A * math.cos(a), arch(c - A * math.cos(a)) if 0 < i < 14 else SP) for i, a in enumerate(np.linspace(0, math.pi, 15))]
        for (x0, z0), (x1, z1) in zip(P, P[1:]): quad(b, [(x0, Y, z0), (x1, Y, z1), (x1, -Y, z1), (x0, -Y, z0)], 'boulder', cell=1.6)
        for sx in (-1, 1): q = [(c + sx * A, -Y, LOW), (c + sx * A, Y, LOW), (c + sx * A, Y, SP), (c + sx * A, -Y, SP)]; quad(b, q[::-1] if sx > 0 else q, 'boulder', cell=1.6)
    for x in (-3.35, 3.35):  # pointed ends of the pillars, against the ice
        for sy in (-1, 1): R = lambda z, g: [(x - .8 * g, sy * (Y - .1), z), (x, sy * (Y + .95 * g), z), (x + .8 * g, sy * (Y - .1), z)][::sy * -1 or 1]; b.loft([R(LOW, 1.05), R(-1.0, 1), R(-.75, .9), R(-.45, .1)], 'granite', False, False)
    hw = 2.9; F = .11; Nx = 22
    grid(b, -X, X, -hw, hw, lambda x, y: hump(x) + .02 + .03 * (1 - (y / hw) ** 2) - (.05 if abs(x) > X - .01 else 0), 'cobble', Nx, 6)
    for sy in (-1, 1):
        y0, y1 = sorted((sy * hw, sy * (Y - .28)))
        for k in range(Nx): a, e = -X + k, -X + k + 1; za, ze = hump(a) + F, hump(e) + F; quad(b, [(a, y0, za), (e, y0, ze), (e, y1, ze), (a, y1, za)], 'granite', cell=1.0); q = [(a, sy * hw, za - .2), (e, sy * hw, ze - .2), (e, sy * hw, ze), (a, sy * hw, za)]; quad(b, q[::-1] if sy < 0 else q, 'granite', cell=1.0)
    B = []; n = 11
    for k in range(n):
        a, e = -X + k * L / n, -X + (k + 1) * L / n; m = (a + e) / 2; an = math.degrees(math.atan2(hump(a) - hump(e), e - a)); M = T(m, 0, (hump(a) + hump(e)) / 2, ry=an); B.append(mbox(M, (0, 0, -.22), (L / n / 2 + .02, Y, .25)))
        for sy in (-1, 1): B.append(mbox(M, (0, sy * (hw + Y - .28) / 2, F - .1), (L / n / 2 + .01, (Y - .28 - hw) / 2, .1)))
    for x, w in ((-10.15, .85), (-3.35, .75), (3.35, .75), (10.15, .85)): B.append(box(x, 0, (LOW - .3) / 2, w, Y, (-.3 - LOW) / 2))
    for c in C:
        for sx in (-1, 1): B.append(box(c + sx * (A - .22), 0, -.75, .24, Y, .5))
    s.put(b, 'body', 'fixed', 'rock', B)
    for i, (x, w) in enumerate(((-10.2, 1.6), (-3.35, 2.4), (3.35, 2.4), (10.2, 1.6))):
        for sy in (-1, 1): z = hump(x); b = MB(); b.box((x, sy * (Y - .1), z + .5), (w, .42, 1.15), 'ashlar', ch=.02); b.box((x, sy * (Y - .1), z + 1.13), (w + .1, .52, .14), 'granite', ch=.03); s.put(b, f'par{i}{"ab"[sy > 0]}', 'wall', 'stone', [box(x, sy * (Y - .1), z + .55, w / 2, .21, .65)], hp=900)
    for i, (a, e) in enumerate(((-9.4, -4.55), (-2.15, 2.15), (4.55, 9.4))):
        for j in range(2):
            p, q = a + (e - a) * j / 2, a + (e - a) * (j + 1) / 2; zp, zq = hump(p) + F, hump(q) + F
            for sy in (-1, 1):
                if (i, j, sy) == (2, 0, -1): continue  # one length was shot away
                with s.at(T(p, sy * (Y - .1), zp, ry=-math.degrees(math.atan2(zq - zp, q - p))), f'r{i}{j}{"ab"[sy > 0]}'): rail(s, '', [(0, 0), (math.dist((p, zp), (q, zq)), 0)], 0, 1.0, hp=45)
    return s
def laiturirappu():
    """Granite stairs along the quay wall, from the street down into the water. The wall is y = 0, the water in front."""
    s = town('laiturirappu'); s.ground = False; b = MB(); B = []; w, run, n = 1.6, .29, 16; h = (TOP - BED) / n; x = -2.9; block(b, B, x, x + 1.2, -w, .1, BED - .4, TOP, 'ashlar', cell=1.4, top='granite'); x += 1.2
    for k in range(n): z = TOP - (k + 1) * h; a = x + k * run; block(b, B, a, a + run + .01, -w, .1, BED - .4, z - .06, 'ashlar', cell=1.4); b.box((a + run / 2 - .012, -w / 2 + .03, z - .05), (run + .03, w + .08, .11), 'granite', ch=.012)
    B = [box(-2.3, -w / 2 + .05, (TOP + BED - .4) / 2, .6, w / 2 + .05, (TOP - BED + .4) / 2)] + [box(x + (k + .5) * run, -w / 2 + .05, (TOP - (k + 1) * h + BED - .4) / 2, run / 2, w / 2 + .05, (TOP - (k + 1) * h - BED + .4) / 2) for k in range(n)]; s.put(b, 'a', 'fixed', 'rock', B)
    b = MB(); [b.tube([(q, -w + .07, z), (q, -w + .07, z + .9)], .022, 'iron', 6) for q, z in ((-2.8, TOP), (-1.75, TOP))]; b.tube([(-2.8, -w + .07, TOP + .88), (-1.75, -w + .07, TOP + .88), (x + n * run - .1, -w + .07, BED + 1.05)], .02, 'iron', 6); [b.tube([(x + (k + .5) * run, -w + .07, TOP - (k + 1) * h), (x + (k + .5) * run, -w + .07, TOP + .88 - (k + .9) * h)], .016, 'iron', 5) for k in range(2, n, 3)]; s.put(b, 'r', 'panel', 'steel', [box(-2.3, -w + .07, TOP + .45, .55, .02, .45)] + [box(x + (k + 1) * run, -w + .07, TOP - (k + 1.5) * h + .45, run, .02, .45) for k in range(0, n - 2, 2)], hp=40); return s
def laituritikas():
    """Iron ladder let into the quay wall (y = 0)."""
    s = town('laituritikas'); s.ground = False; b = MB(); y = -.13; z0, z1 = BED + .1, TOP - .02
    for sg in (-1, 1): b.tube([(sg * .23, y, z0), (sg * .23, y, z1), (sg * .23, y + .02, z1 + .22), (sg * .23, .1, z1 + .3), (sg * .23, .32, z1 + .22), (sg * .23, .36, z1 - .02)], .02, 'rust', 6); [b.tube([(sg * .23, y, z), (sg * .23, .03, z)], .014, 'rust', 5) for z in (z0 + .5, -.1 + .6, z1 - .25)]
    n = 9; [b.tube([(-.23, y, z0 + .15 + (z1 - z0 - .2) * k / (n - 1)), (.23, y, z0 + .15 + (z1 - z0 - .2) * k / (n - 1))], .014, 'rust', 6) for k in range(n)]; s.put(b, 'ladder', 'fixed', 'steel', [box(0, y, (z0 + z1) / 2, .23, .018, (z1 - z0) / 2)], ghost=True); return s
def puulaituri():
    """Wooden pier on piles, 9 m out from a natural shore (y = 0 to -9), with a ladder at its end."""
    s = town('puulaituri'); s.ground = False; q = random.Random(5); W, Z = 2.3, .62
    for i in range(3):
        y0 = 1.0 - i * 3.33; b = MB(); [b.box((q.uniform(-.03, .03), y0 - (k + .5) * 3.33 / 17, Z - .03 + q.uniform(-.004, .004)), (W + q.uniform(-.06, .08), 3.33 / 17 - .014, .05), 'oldcut', (0, 0, q.uniform(-.7, .7)), grain=0) for k in range(17) if (i, k) not in ((1, 9), (2, 4))]; [ybox(b, sx * .85 - .07, sx * .85 + .07, y0 - 3.33, y0, Z - .24, Z - .055, 'creosote') for sx in (-1, 1)]; s.put(b, f'deck{i}', 'panel', 'wood', [box(0, y0 - 1.665, Z - .06, W / 2, 1.665, .055)], hp=160)
    b = MB(); B = []
    for i in range(4):
        y = .4 - i * 2.95; ybox(b, -W / 2 - .1, W / 2 + .1, y - .08, y + .08, Z - .42, Z - .24, 'creosote')
        for sx in (-1, 1): t = .75 + .2 * ((i + (sx > 0)) % 2); b.tube([(sx * 1.2, y, -1.7), (sx * 1.18, y, Z + t * (i > 0) - .1)], [.13, .11], 'creosote', 9); B.append(box(sx * 1.19, y, -.3, .11, .11, .95 if i else .85))
    s.put(b, 'piles', 'fixed', 'wood', B); b = MB(); [b.tube([(sx * .22, -9.1, BED + .1), (sx * .22, -9.1, Z + .25)], .026, 'oldcut', 6) for sx in (-1, 1)]; [b.tube([(-.24, -9.1, BED + .3 + k * .28), (.24, -9.1, BED + .3 + k * .28)], .018, 'oldcut', 6) for k in range(6)]; s.put(b, 'ladder', 'fixed', 'wood', [box(0, -9.1, (BED + .1 + Z) / 2, .22, .02, (Z - BED - .1) / 2)], ghost=True); return s
def rope(b, p, q, sag=.3, r=.018, n=9): b.tube([(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t - sag * (1 - (2 * t - 1) ** 2)) for t in np.linspace(0, 1, n)], r, 'burlap', 5, caps=False)
def coil(b, x, y, z, r=.26, n=3): [b.tube([(x + math.cos(a) * (r - k * .015), y + math.sin(a) * (r - k * .015), z + .025 + k * .045) for a in np.linspace(0, 6.283, 17)], .024, 'burlap', 5, caps=False) for k in range(n)]
def vene():
    """Rowing boat afloat, oars laid in."""
    s = town('vene'); s.ground = False; b = MB(); M = T(0, 0, -.17); hull(b, 4.3, 1.45, .58, 'tealv', 'wood', M); [b.box((x, 0, .4), (.24, 1.2 - abs(x) * .22, .03), 'planks', M=M, grain=1) for x in (-1.3, -.1, 1.15)]; b.tube([(2.12, 0, .1), (2.17, 0, .74)], .03, 'oldcut', 6, M=M); ybox(b, -1.4, 1.4, -.3, .3, .1, .125, 'planks', M)
    for sg in (-1, 1): b.tube([(-1.5, sg * .28, .46), (1.0, sg * .36, .47)], .022, 'wood', 6, M=M); b.box((1.32, sg * .37, .47), (.7, .12, .02), 'wood', (0, 0, sg * 2), M=M)
    coil(b, 1.6, 0, .02, .15, 2); s.put(b, 'b', 'panel', 'wood', [box(0, 0, -.08, 1.75, .5, .06), box(0, -.6, .14, 1.4, .05, .24), box(0, .6, .14, 1.4, .05, .24)], hp=60); return s
def kalavene():
    """Fishing boat with a wheelhouse, 8.6 m."""
    s = town('kalavene'); s.ground = False; b = MB(); M = T(0, 0, -.75); hull(b, 8.6, 2.8, 1.35, 'white', 'greyv', M); Q = lambda t: 1.36 * (1 - abs(t) ** 2.6) ** .75
    ts = np.linspace(-.93, .93, 17); V_ = [(t * 4.3, -Q(t) * .985, .2 + .1 * abs(t) ** 2) for t in ts] + [(t * 4.3, Q(t) * .985, .2 + .1 * abs(t) ** 2) for t in ts]; b.add(V_, [(i, i + 1, i + 18, i + 17) for i in range(16)], [[(V_[k][0], V_[k][1]) for k in (i, i + 1, i + 18, i + 17)] for i in range(16)], 'planks', False)
    for sg in (-1, 1): R = np.linspace(-.99, .99, 23); b.tube([(t * 4.32, sg * (Q(t) * 1.03 + .01), .62 + .3 * abs(t) ** 2.5) for t in R], .045, 'bluetrim', 6); b.tube([(t * 4.32, sg * (Q(t) * 1.02), .3 + .3 * abs(t) ** 2.5) for t in R], .03, 'bluetrim', 5)
    b.tube([(4.25, 0, -.6), (4.42, 0, 1.12)], .06, 'bluetrim', 6); ybox(b, -4.75, -4.28, -.03, .03, -.8, .55, 'bluetrim'); B = [box(0, 0, -.15, 3.3, 1.05, .36), box(0, -1.24, .4, 2.7, .06, .27), box(0, 1.24, .4, 2.7, .06, .27), box(3.5, 0, .3, .5, .55, .5), box(-3.5, 0, .3, .5, .55, .45)]
    ybox(b, .4, 1.9, -.6, .6, .2, .62, 'greyv', ch=.02); ybox(b, .35, 1.95, -.65, .65, .62, .68, 'planks'); B.append(box(1.15, 0, .44, .78, .63, .24)); b.tube([(2.4, 0, .2), (2.4, 0, 4.4)], [.07, .045], 'wood', 8); b.tube([(2.35, 0, 1.0), (-.3, 0, 2.7)], .04, 'wood', 7); rope(b, (2.4, 0, 4.3), (4.35, 0, 1.0), .05, .008); rope(b, (2.4, 0, 4.3), (-2.4, 0, 2.35), .08, .008); [rope(b, (2.4, 0, 4.0), (1.9, sg * 1.3, .7), .02, .008) for sg in (-1, 1)]
    x0, x1, y1, z0, z1 = -2.9, -1.3, .78, .2, 2.12; ybox(b, x0, x1, -y1, y1, z1, z1 + .07, 'tar', None, ch=.02)
    for a, e, M_ in ((x0, x1, T(0, 0, 0)), (-x1, -x0, T(rz=180))): ybox(b, a, e, -y1, -y1 + .05, z0, 1.2, 'white', M_); ybox(b, a, e, -y1, -y1 + .05, 1.85, z1, 'white', M_); [ybox(b, k - .06, k + .06, -y1, -y1 + .05, 1.2, 1.85, 'white', M_) for k in (a + .06, (a + e) / 2, e - .06)]
    ybox(b, x1 - .05, x1, -y1, y1, z0, 1.2, 'white'); ybox(b, x1 - .05, x1, -y1, y1, 1.85, z1, 'white'); [ybox(b, x1 - .05, x1, k - .05, k + .05, 1.2, 1.85, 'white') for k in (-y1 + .05, 0, y1 - .05)]; ybox(b, x0, x0 + .05, -y1, -.35, z0, z1, 'white'); ybox(b, x0, x0 + .05, .35, y1, z0, z1, 'white'); b.tube([(-1.6, 0, .2), (-1.6, 0, 1.1)], .03, 'iron', 6); b.tube([(-1.65, math.cos(a) * .26, 1.12 + math.sin(a) * .26) for a in np.linspace(0, 6.283, 17)], .02, 'darkwood', 6); b.tube([(-2.6, .5, z1), (-2.6, .5, z1 + .65)], .06, 'iron', 8)
    B += [box((x0 + x1) / 2, sg * (y1 - .03), .7, .8, .04, .5) for sg in (-1, 1)] + [box(x1 - .03, 0, .7, .04, y1, .5), box((x0 + x1) / 2, 0, z1 + .03, .8, y1, .05)]; coil(b, 3.1, .1, .25, .2, 3)
    for k in range(7): b.lathe([(0, 0), (.09, .02), (.1, .06), (.05, .1), (0, .1)], 'cutwood', 8, M=T(-.6 + (k % 4) * .22, -.75 + (k // 4) * .16, .5))
    grid(b, -1.1, .3, -1.0, -.2, lambda x, y: .2 + .34 * max(0, 1 - ((x + .4) / .7) ** 2) ** .6 * max(0, 1 - ((y + .6) / .4) ** 2) ** .6 + .03 * nz(x * 9, y * 9), 'burlap', 12, 8); s.put(b, 'b', 'fixed', 'wood', B)
    for i, M_ in enumerate((T((x0 + x1) / 2, 0), T((x0 + x1) / 2, 0, rz=180))): glasspanes(s, f'g{i}', M_, -y1 + .025, [(-.72, -.06, 1.2, 1.85), (.06, .72, 1.2, 1.85)])
    glasspanes(s, 'gf', T(x1, 0, rz=90), .025, [(-.7, -.05, 1.2, 1.85), (.05, .7, 1.2, 1.85)]); return s
def proomu():
    """Barge that sank to the bottom and lies there with its deck above the water: a second way across, with an open hold to take cover in. 15 m along x."""
    s = town('proomu'); s.ground = False; L, W, Z = 15.0, 4.4, .55; X, Y = L / 2, W / 2; b = MB(); q = random.Random(9)
    S_ = [(-X, .62, .35), (-X + 1.0, .9, .1), (-X + 2.4, 1, 0), (X - 2.4, 1, 0), (X - 1.0, .9, .1), (X, .62, .35)]; prof = lambda x, w, u: [(x, -Y * w, Z + u), (x, -Y * w * .96, BED + .1 + u), (x, -Y * w * .8, BED - .4 + u * 2), (x, Y * w * .8, BED - .4 + u * 2), (x, Y * w * .96, BED + .1 + u), (x, Y * w, Z + u)]
    R = [prof(*p) for p in S_]
    for A_, B_ in zip(R, R[1:]):
        for k in range(5): quad(b, [A_[k], A_[k + 1], B_[k + 1], B_[k]], 'tar', cell=.9)
    quad(b, [R[0][k] for k in (0, 5, 4, 1)], 'tar', cell=.9); quad(b, [R[-1][k] for k in (5, 0, 1, 4)], 'tar', cell=.9)
    hx, hy = 3.6, 1.45
    def deck(x0, x1, y0, y1):
        n = max(1, round((y1 - y0) / .21)); [ybox(b, x0 + q.uniform(0, .02), x1 - q.uniform(0, .02), y0 + (y1 - y0) * k / n + .004, y0 + (y1 - y0) * (k + 1) / n - .004, Z - .05, Z + q.uniform(-.004, .004), 'oldcut') for k in range(n)]
    deck(-X + 1.0, -hx, -Y * .93, Y * .93); deck(hx, X - 1.0, -Y * .93, Y * .93); deck(-hx, hx, -Y, -hy); deck(-hx, hx, hy, Y)
    for sx in (-1, 1): p, r = S_[0 if sx < 0 else 5], S_[1 if sx < 0 else 4]; quad(b, [(r[0], -Y * r[1], Z + r[2]), (p[0], -Y * p[1], Z + p[2]), (p[0], Y * p[1], Z + p[2]), (r[0], Y * r[1], Z + r[2])][::sx], 'oldcut', cell=.6); ybox(b, sx * (X - 1.75), sx * (X - 1.6), -.5, .5, Z, Z + .28, 'creosote'); [b.tube([(sx * (X - 1.68), y, Z), (sx * (X - 1.68), y, Z + .55)], .08, 'iron', 8) for y in (-.35, .35)]
    for sg in (-1, 1): ybox(b, -hx, hx, sg * hy, sg * (hy + .09), -.55, Z + .42, 'creosote'); ybox(b, sg * hx, sg * (hx + .09), -hy - .09, hy + .09, -.55, Z + .42, 'creosote')
    ybox(b, -hx, hx, -hy, hy, -.55, -.5, 'planks'); [ybox(b, sx * 2.4 - .6, sx * 2.4 + .6, -hy - .15, hy + .15, Z + .42, Z + .48, 'planks') for sx in (-1,)]
    B = [box(0, 0, (BED - .4 - .5) / 2, X - 1.2, Y * .95, (-.5 - BED + .4) / 2), box(0, -(Y + hy) / 2, Z / 2 - .25, hx + .05, (Y - hy) / 2, Z / 2 + .25), box(0, (Y + hy) / 2, Z / 2 - .25, hx + .05, (Y - hy) / 2, Z / 2 + .25)] + [box(sx * (hx + X - 1.2) / 2, 0, Z / 2 - .25, (X - 1.2 - hx) / 2, Y * .93, Z / 2 + .25) for sx in (-1, 1)] + [box(sx * (X - .6), 0, 0, .6, Y * .72, .75) for sx in (-1, 1)] + [box(0, sg * (hy + .045), Z + .2, hx, .05, .22) for sg in (-1, 1)] + [box(sg * (hx + .045), 0, Z + .2, .05, hy + .09, .22) for sg in (-1, 1)]; s.put(b, 'body', 'fixed', 'wood', B)
    goods(s, 'cargo', [('crate', -2.7, .6, -.5, 1), ('crate', -1.5, .75, -.5, 2), ('barrel', 2.9, -.9, -.5, 3), ('barrel', 2.95, -.25, -.5, 4), ('box', -2.7, .6, .34, 5)], False)
    for i, sx in enumerate((-1, 1)):  # steps out of the hold and boards out of the water, so that nobody is caught
        b = MB(); a = sx * 1.3; [ybox(b, a - .4, a + .4, sx * (hy - .3 - k * .28), sx * (hy - k * .28), -.5, Z - .02 - (k + 0) * .35 + .0, 'lumber') for k in range(3)]; s.put(b, f'step{i}', 'fixed', 'wood', [box(a, sx * (hy - .15 - k * .28), (-.5 + Z - .02 - k * .35) / 2, .4, .15, (Z - .02 - k * .35 + .5) / 2) for k in range(3)])
        b = MB(); p, r = (sx * 5.0, -sx * (Y - .15), Z + .04), (sx * 5.0, -sx * (Y + 3.3), BED - .05); D = math.dist(p, r); K = along(p, r); [b.box((D / 2, y, 0), (D, .28, .05), 'oldcut', (q.uniform(-1, 1), 0, 0), M=K, grain=0) for y in (-.3, 0, .3)]; [b.box((.3 + k * .42, 0, .04), (.05, .9, .04), 'oldcut', M=K) for k in range(int(D / .42))]; s.put(b, f'ramp{i}', 'fixed', 'wood', [mbox(K, (D / 2, 0, 0), (D / 2, .45, .03))])
    return s
def lankonki():
    """Gangway of planks, 4.6 m along x."""
    s = town('lankonki'); s.ground = False; b = MB(); q = random.Random(2); [b.box((0, y, 0), (4.6, .29, .05), 'oldcut', (q.uniform(-1, 1), 0, 0), grain=0) for y in (-.62, -.31, 0, .31, .62)]; [b.box((-2.1 + k * .42, 0, .04), (.05, 1.54, .035), 'wood') for k in range(11)]; [b.box((sx * 1.5, 0, -.06), (.1, 1.58, .08), 'wood') for sx in (-1, 1)]; s.put(b, 'p', 'panel', 'wood', [box(0, 0, 0, 2.3, .78, .04)], hp=160); return s
def kiinnitys():
    """Mooring post of iron with a rope round it."""
    s = town('kiinnitys'); b = MB(); b.lathe([(.24, 0), (.24, .04), (.15, .08), (.13, .34), (.2, .4), (.22, .47), (.17, .54), (0, .56)], 'iron', 14); [b.tube([(math.cos(a) * .155, math.sin(a) * .155, .14 + k * .05 + a * .005) for a in np.linspace(0, 6.283, 13)], .022, 'burlap', 5, caps=False) for k in range(3)]; coil(b, .52, .12, 0, .24, 3); s.put(b, 'b', 'fixed', 'steel', [box(0, 0, .27, .17, .17, .28)]); return s
def nosturi():
    """Old hand crane of the harbour; the arm reaches out over the water (to -y), with a crate on its hook."""
    s = town('nosturi'); b = MB(); b.lathe([(1.15, 0), (1.15, .35), (1.05, .42), (0, .42)], 'granite', 16); b.lathe([(.55, .42), (.5, .5), (.3, .62), (.24, 1.2), (.2, 3.4), (.26, 3.45), (.26, 3.6), (0, 3.62)], 'greypaint', 14); tip = (0, -5.0, 5.6)
    for sg in (-1, 1): a, c = (sg * .34, -.3, 1.0), (sg * .07, tip[1], tip[2]); strut(b, a, c, .09, .13, 'greypaint'); strut(b, (sg * .2, .1, 3.5), c, .035, .035, 'iron'); strut(b, (sg * .34, .5, 1.0), (sg * .2, .1, 3.5), .08, .1, 'greypaint'); strut(b, (sg * .34, -.4, 1.0), (sg * .34, 1.1, 1.0), .1, .14, 'greypaint')
    for k in range(1, 8): t = k / 8; w = .34 + (.07 - .34) * t; p = (-.3 + (tip[1] + .3) * t, 1.0 + (tip[2] - 1.0) * t); strut(b, (-w, *p), (w, *p), .05, .05, 'greypaint'); t2 = min(1, t + .125); w2 = .34 + (.07 - .34) * t2; strut(b, (-w, *p), (w2, -.3 + (tip[1] + .3) * t2, 1.0 + (tip[2] - 1.0) * t2), .03, .03, 'greypaint')
    b.box((0, 1.05, 1.15), (.75, .6, .6), 'iron', ch=.04); b.lathe([(.16, -.32), (.2, -.3), (.14, -.27), (.14, .27), (.2, .3), (.16, .32)], 'iron', 14, M=T(0, .35, 1.35, ry=90)); [b.lathe([(.32, 0), (.36, .02), (.32, .05), (.28, .02), (.32, 0)], 'rust', 18, M=T(sg * .42, .35, 1.35, ry=90 * sg)) for sg in (-1, 1)]; [b.tube([(sg * .46, .35, 1.35), (sg * .46, .6, 1.6), (sg * .72, .6, 1.6)], .018, 'steel', 6) for sg in (-1, 1)]
    b.lathe([(.05, -.05), (.17, -.045), (.13, 0), (.17, .045), (.05, .05)], 'iron', 14, M=T(*tip, ry=90)); b.tube([(0, -5.13, 5.6), (0, -5.13, 3.0)], .012, 'iron', 5); b.tube([(0, .35, 1.5), (0, -5.0, 5.75)], .01, 'iron', 4); b.lathe([(0, 0), (.09, .05), (.1, .16), (.04, .24), (0, .25)], 'iron', 10, M=T(0, -5.13, 2.85)); s.put(b, 'crane', 'fixed', 'steel', [box(0, 0, .2, 1.05, 1.05, .22), box(0, 0, 2.0, .24, .24, 1.6), box(0, .4, 1.1, .4, .9, .3)])
    b = MB(); [strut(b, (0, -5.13, 2.86), (sx * .45, -5.13 + sy * .35, 2.0), .015, .015, 'burlap') for sx in (-1, 1) for sy in (-1, 1)]; b.box((0, -5.13, 1.65), (1.0, .8, .7), 'lumber', ch=.01); [b.box((sx * .44, -5.13 + sy * .405, 1.65), (.1, .03, .72), 'wood') for sx in (-1, 1) for sy in (-1, 1)]; s.put(b, 'load', 'panel', 'wood', [box(0, -5.13, 1.65, .5, .4, .35)], hp=30); return s
def lasti(name, items, tarp=None):
    s = town(name); goods(s, 'a', items[:len(items) // 2], False, 60); goods(s, 'b', items[len(items) // 2:], False, 60)
    if tarp: x0, x1, y0, y1, z = tarp; b = MB(); m = lambda x, y: min((x - x0), (x1 - x), (y - y0), (y1 - y)); grid(b, x0, x1, y0, y1, lambda x, y: z + .02 + .03 * nz(x * 4, y * 4) - (max(0, .22 - m(x, y)) * 3.4) - .05 * abs(math.sin(x * 5)) * (m(x, y) < .2), 'canvas', 18, 14); s.put(b, 'tarp', 'panel', 'cloth', [box((x0 + x1) / 2, (y0 + y1) / 2, z, .4, .4, .02)], hp=20, ghost=True)
    return s
def lasti1(): return lasti('lasti1', [('crate', -1.2, 0, 0, 1), ('crate', 0, .05, 0, 2), ('crate', 1.2, -.05, 0, 3), ('crate', -.6, 0, .83, 4), ('box', 1.1, .1, .83, 5), ('barrel', 2.1, .1, 0, 6), ('barrel', 2.3, -.5, 0, 7), ('box', -2.1, .1, 0, 8)])
def lasti2(): return lasti('lasti2', [('barrel', -.9, -.3, 0, 1), ('barrel', -.3, -.35, 0, 2), ('barrel', .35, -.3, 0, 3), ('barrel', -.6, .28, 0, 4), ('barrel', .05, .3, 0, 5), ('lay', 1.2, 0, 0, 6), ('lay', 1.75, .1, 0, 7), ('lay', 1.45, .05, .32, 8), ('barrel', -.35, -.05, .9, 9)])
def lasti3():
    """Fish boxes, nets on a rack and a coil of rope."""
    s = town('lasti3'); b = MB(); q = random.Random(4); B = []
    for k, (x, y, z) in enumerate(((0, 0, 0), (0, .02, .24), (0, -.02, .48), (.82, .05, 0), (.8, 0, .24), (.45, .7, 0))): M = T(x, y, z, rz=q.uniform(-7, 7)); [ybox(b, -.36, .36, sg * .22, sg * .235, .01, .21, 'lumber', M) for sg in (-1, 1)]; [ybox(b, sg * .36, sg * .375, -.235, .235, .01, .23, 'lumber', M) for sg in (-1, 1)]; ybox(b, -.36, .36, -.22, .22, .01, .03, 'lumber', M); B.append(mbox(M, (0, 0, .12), (.37, .23, .12)))
    coil(b, -.8, .1, 0, .3, 4); s.put(b, 'a', 'panel', 'wood', B, hp=30); b = MB(); [b.tube([(x, 1.5, -.2), (x, 1.5, 2.0)], .045, 'oldcut', 7) for x in (-1.6, 0, 1.6)]; b.tube([(-1.8, 1.5, 1.95), (1.8, 1.5, 1.95)], .035, 'oldcut', 6)
    for i in range(2): a, e = -1.55 + i * 1.62, -.06 + i * 1.62; Nn = 9; [b.tube([(a + (e - a) * k / Nn, 1.5 + .05 * math.sin(k * 2 + z * 3), z) for z in np.linspace(1.93, .55 + .1 * math.sin(k * 1.3), 6)], .005, 'burlap', 3, caps=False) for k in range(Nn + 1)]; [b.tube([(a + (e - a) * t, 1.5 + .05 * math.sin(t * 18 + z * 3), z - .06 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 8)], .005, 'burlap', 3, caps=False) for z in np.linspace(1.8, .62, 9)]; [b.lathe([(0, -.04), (.05, -.02), (.05, .02), (0, .04)], 'cutwood', 6, M=T(a + (e - a) * (k + .5) / 5, 1.5, 1.9)) for k in range(5)]
    s.put(b, 'net', 'panel', 'wood', [box(x, 1.5, 1.0, .045, .045, 1.0) for x in (-1.6, 0, 1.6)], hp=25); return s
MAKERS = [linnansilta, laiturirappu, laituritikas, puulaituri, vene, kalavene, proomu, lankonki, kiinnitys, nosturi, lasti1, lasti2, lasti3]
if __name__ == '__main__': main('satama', MAKERS)
