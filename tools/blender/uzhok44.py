"""The pass of Uzhok, October 1944: a stone viaduct, a railway tunnel with a side tunnel, a gallery against falling stones and snow, lime kilns, an open saw shed.
Everything long runs along x, +y is up the mountain; z = 0 is the top of the ballast (13 m above the river). The viaduct stands on z = 0 = the river, its deck at 13.
Run: FF_SUMMER=1 python3 tools/blender/uzhok44.py   then faces.py -- uzhok44_s and apart.py uzhok44_s"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from teras import *
STONE, CAP, SOIL = 'bruchstone', 'granite', 'moos'
def flat(b, pts, mat, M=None, c=1.0): quad(b, pts, mat, M, None, c)
def pole(b, p, q, r, mat='log', seg=6): b.tube([p, q], r, mat, seg)
def arch(cx, r, zs, n): return [(cx - r * math.cos(math.pi * k / n), zs + r * math.sin(math.pi * k / n)) for k in range(n + 1)]
def track(b, x0, x1, z=.0):
    n = round((x1 - x0) / .7); [b.box((x0 + (k + .5) * (x1 - x0) / n, 0, z + .03), (.24, 2.5, .1), 'creosote', grain=1) for k in range(n)]; [b.box(((x0 + x1) / 2, sy * .76, z + .15), (x1 - x0, .07, .14), 'rust', grain=0) for sy in (-1, 1)]
def uz_viadukt():
    """Forty metres, three arches, a parapet with two holes shot through it."""
    s = Set('uz_viadukt', ground=False); s.sky = .5; X, Z, W, R, N = 20.0, 13.0, 2.9, 5.2, 10; zs = 6.2; A = [-12.0, 0.0, 12.0]; P = [-18.9, -6.0, 6.0, 18.9]; b = MB(); B = []
    for cx in A:
        a = arch(cx, R, zs, N)
        for (x0, z0), (x1, z1) in zip(a, a[1:]):
            flat(b, [(x0, -W, z0), (x1, -W, z1), (x1, -W, Z), (x0, -W, Z)], STONE); flat(b, [(x1, W, z1), (x0, W, z0), (x0, W, Z), (x1, W, Z)], STONE); flat(b, [(x0, W, z0), (x1, W, z1), (x1, -W, z1), (x0, -W, z0)], STONE)
            B.append(box((x0 + x1) / 2, 0, (max(z0, z1) + Z) / 2, (x1 - x0) / 2, W, max(.05, (Z - max(z0, z1)) / 2)))
        for k in range(N): t = math.pi * (k + .5) / N; [b.box((cx - (R + .02) * math.cos(t), sy * (W + .03), zs + (R + .02) * math.sin(t)), (1.58, .16, .75 if k in (4, 5) else .6), CAP, (0, math.degrees(t) - 90, 0), ch=.03) for sy in (-1, 1)]
    s.put(b, 'bogen', 'fixed', 'stone', B); b = MB(); B = []
    for x in P:
        w = .8 if abs(x) < 10 else 1.7; x_ = x; b.box((x_, 0, (zs - 2) / 2 - 1), (2 * w, 2 * W, zs + 4), STONE); [flat(b, q, STONE) for q in ([(x_ - w, -W, zs), (x_ + w, -W, zs), (x_ + w, -W, Z), (x_ - w, -W, Z)], [(x_ + w, W, zs), (x_ - w, W, zs), (x_ - w, W, Z), (x_ + w, W, Z)])]; B.append(box(x_, 0, Z / 2 - 1.5, w, W, Z / 2 + 1.5))
        if abs(x) < 10: b.box((x_, 0, 2.6), (2 * w + .5, 2 * W + .5, 5.2), STONE, ch=.12); B.append(box(x_, 0, 2.6, w + .25, W + .25, 2.6))
    s.put(b, 'pfeiler', 'fixed', 'stone', B)
    b = MB(); flat(b, [(-X, -W, Z), (X, -W, Z), (X, W, Z), (-X, W, Z)], 'ballast'); track(b, -X, X, Z); s.put(b, 'deck', 'fixed', 'rock', [box(0, 0, Z - .3, X, W, .3)]); b = MB(); B = []
    for sy, cuts in ((-1, [(-20.6, -8.2), (-4.6, 7.0), (9.6, 20.6)]), (1, [(-20.6, -13.4), (-10.8, 4.2), (7.2, 20.6)])):
        for x0, x1 in cuts: m = (x0 + x1) / 2; b.box((m, sy * (W + .05), Z + .32), (x1 - x0, .42, .74), STONE, ch=.02); n = max(1, round((x1 - x0) / 1.6)); [b.box((x0 + (k + .5) * (x1 - x0) / n, sy * (W + .05), Z + .78), ((x1 - x0) / n - .03, .56, .2), CAP, ch=.04) for k in range(n)]; B.append(box(m, sy * (W + .05), Z + .42, (x1 - x0) / 2, .24, .46))
    s.put(b, 'bruest', 'fixed', 'stone', B); return s
def lid(b, B, L, O, Z, n, seed, cell=1.0):
    """Turf and rock that lie over a tunnel: a little higher in the middle, its edges down in the ground."""
    ny = 6; q = lambda i, j: (-L / 2 + L * i / n, -O + 2 * O * j / ny, Z - .75 * abs(j / ny * 2 - 1) ** 3 + .1 * nz(i * .9 + seed, j * .7) + .1 * nz(j * 1.3, i * .4 + seed))
    V = [q(i, j) for j in range(ny + 1) for i in range(n + 1)]; F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(ny) for i in range(n)]; b.add(V, F, [[(V[k][0] * cell, V[k][1] * cell) for k in f] for f in F], SOIL, True); B.append(box(0, 0, Z - .2, L / 2, O - 1.2, .2)); [B.append(box(0, sy * (O - .7), Z - .45, L / 2, .7, .2)) for sy in (-1, 1)]
def portal(b, B, x, sx, r, zs, w, z0, z1, d=.7, mat=STONE, seg=8):
    """The face of a tunnel: a wall with a round hole. It looks toward sx."""
    M = T(x, 0, 0, rz=0 if sx > 0 else 180); a = [(-r, z0)] + arch(0, r, zs, seg) + [(r, z0)]; e = d / 2; f = lambda p: flat(b, p, mat, M)
    for (y0, a0), (y1, a1) in zip(a, a[1:]):
        if abs(y1 - y0) > .01: f([(e, y0, a0), (e, y1, a1), (e, y1, z1), (e, y0, z1)]); f([(-e, y1, a1), (-e, y0, a0), (-e, y0, z1), (-e, y1, z1)])
        f([(e, y0, a0), (-e, y0, a0), (-e, y1, a1), (e, y1, a1)])
    for sy in (-1, 1): p = [(e, sy * r, z0), (e, sy * w, z0), (e, sy * w, z1), (e, sy * r, z1)]; f(p if sy > 0 else p[::-1]); p = [(-e, y, z) for _, y, z in p]; f(p[::-1] if sy > 0 else p); p = [(-e, sy * w, z0), (-e, sy * w, z1), (e, sy * w, z1), (e, sy * w, z0)]; f(p if sy < 0 else p[::-1]); B.append(mbox(M, (0, sy * (w + r) / 2, (z0 + z1) / 2), (e, (w - r) / 2, (z1 - z0) / 2)))
    B.append(mbox(M, (0, 0, (zs + r + z1) / 2), (e, r, (z1 - zs - r) / 2))); [B.append(mbox(M, (0, sy * r * .84, zs + r * .78), (e, r * .2, r * .26))) for sy in (-1, 1)]
    b.box((0, 0, z1 + .12), (d + .3, 2 * w + .3, .3), CAP, M=M, ch=.05)
    for k in range(seg): t = math.pi * (k + .5) / seg; b.box((e + .02, -(r + .3) * math.cos(t), zs + (r + .3) * math.sin(t)), (.16, 2 * r * math.pi / seg / 2 + .1, .6), CAP, (90 - math.degrees(t), 0, 0), M=M, ch=.03)
def uz_tunneli():
    """Forty-two metres of tunnel with a way out through its southern wall, seven metres west of the middle."""
    s = Set('uz_tunneli', ground=False); s.sky = .55; L, R, ZS = 42.0, 2.75, 2.9; D = (-8.1, -5.9, 2.35); b = MB(); B = []; X = L / 2
    for sy in (-1, 1):
        for x0, x1, z0 in (((-X, D[0], -.3), (D[0], D[1], D[2]), (D[1], X, -.3)) if sy < 0 else ((-X, X, -.3),)): p = [(x0, sy * R, z0), (x1, sy * R, z0), (x1, sy * R, ZS), (x0, sy * R, ZS)]; flat(b, p if sy > 0 else p[::-1], STONE); p = p[::-1] if sy > 0 else p; B.append(box((x0 + x1) / 2, sy * (R + .22), (z0 + ZS + .4) / 2, (x1 - x0) / 2, .22, (ZS + .4 - z0) / 2))
    a = arch(0, R, ZS, 8); n = 7
    for (y0, z0), (y1, z1) in zip(a, a[1:]): 
        for k in range(n): x0, x1 = -X + L * k / n, -X + L * (k + 1) / n; flat(b, [(x0, y1, z1), (x1, y1, z1), (x1, y0, z0), (x0, y0, z0)], STONE)
        B.append(mbox(T(0, (y0 + y1) / 2 * 1.08, ZS + ((z0 + z1) / 2 - ZS) * 1.08, rx=math.degrees(math.atan2(z1 - z0, y1 - y0))), (0, 0, 0), (X, math.hypot(y1 - y0, z1 - z0) / 2 + .1, .12)))
    for sx in (-1, 1): x = D[0] if sx < 0 else D[1]; p = [(x, -R, -.3), (x, -R - .5, -.3), (x, -R - .5, D[2]), (x, -R, D[2])]; flat(b, p if sx < 0 else p[::-1], STONE)
    flat(b, [(D[0], -R, D[2]), (D[1], -R, D[2]), (D[1], -R - .5, D[2]), (D[0], -R - .5, D[2])][::-1], STONE); s.put(b, 'rohr', 'fixed', 'stone', B)
    b = MB(); track(b, -X, X); s.put(b, 'gleis', 'fixed', 'rock', [], ghost=True); b = MB(); B = []; lid(b, B, L, 4.9, 8.5, 26, 1); s.put(b, 'deckel', 'fixed', 'dirt', B); b = MB(); B = []; [portal(b, B, sx * X, sx, R, ZS, 5.0, -.5, 8.7) for sx in (-1, 1)]; s.put(b, 'portal', 'fixed', 'stone', B)
    b = MB(); [b.box((x, 1.6 * sy, 5.0), (.12, .12, .3), 'iron') for x in (-14, 0, 14) for sy in (0,)]; s.put(b, 'haken', 'fixed', 'steel', [], ghost=True); return s
def uz_stollen():
    """The side tunnel: timbered, one man wide, twelve metres. Its mouth (+x) is in the face of the rock."""
    s = Set('uz_stollen', ground=False); s.sky = .3; L, W, H = 13.0, 1.1, 2.35; X = L / 2; b = MB(); B = []
    for sy in (-1, 1): p = [(-X, sy * W, -.3), (X, sy * W, -.3), (X, sy * W, H), (-X, sy * W, H)]; flat(b, p if sy > 0 else p[::-1], 'fels'); B.append(box(0, sy * (W + .2), H / 2, X, .2, H / 2 + .3))
    flat(b, [(-X, W, H), (X, W, H), (X, -W, H), (-X, -W, H)], 'planks'); B.append(box(0, 0, H + .15, X, W + .3, .15)); s.put(b, 'rohr', 'fixed', 'rock', B); b = MB(); [(pole(b, (x, sy * (W - .1), -.2), (x, sy * (W - .1), H - .15), .1, 'oldlog'), pole(b, (x, -W, H - .12), (x, W, H - .12), .11, 'oldlog')) for x in np.linspace(-X + .5, X - .2, 7) for sy in (-1, 1)]; s.put(b, 'holz', 'fixed', 'log', [], ghost=True)
    b = MB(); B = []; lid(b, B, L, 3.1, 8.35, 9, 4); s.put(b, 'deckel', 'fixed', 'dirt', B); b = MB(); B = []
    for sy in (-1, 1): p = [(X, sy * W, -.5), (X, sy * 3.0, -.5), (X, sy * 3.0, 8.0), (X, sy * W, 8.0)]; flat(b, p if sy > 0 else p[::-1], 'fels'); B.append(box(X - .15, sy * (W + 3) / 2, 3.7, .15, (3 - W) / 2, 4.2))
    flat(b, [(X, -W, H), (X, W, H), (X, W, 8.0), (X, -W, 8.0)], 'fels'); B.append(box(X - .15, 0, (H + 8) / 2, .15, W, (8 - H) / 2)); b.box((X + .05, 0, H + .1), (.3, 2 * W + .7, .28), 'oldlog', grain=1); [b.box((X + .05, sy * (W + .1), H / 2), (.28, .24, H + .3), 'oldlog', grain=2) for sy in (-1, 1)]; s.put(b, 'mund', 'fixed', 'rock', B); return s
def uz_galerie():
    """Twelve metres of roof over the railway: a wall against the mountain, pillars toward the valley, low walls between them. One can stand on it, behind a kerb."""
    s = Set('uz_galerie', ground=False); s.sky = .45; X, Y = 6.0, 3.5; zi, zo = 5.3, 4.9; b = MB(); B = [box(0, Y + .3, 2.6, X, .3, 2.9)]; flat(b, [(X, Y, -.3), (-X, Y, -.3), (-X, Y, zi), (X, Y, zi)][::-1], STONE); flat(b, [(-X, Y + .6, -.3), (-X, Y, -.3), (-X, Y, zi), (-X, Y + .6, zi)][::-1], STONE); flat(b, [(X, Y + .6, -.3), (X, Y, -.3), (X, Y, zi), (X, Y + .6, zi)], STONE)
    for x in (-5.45, -2.0, 2.0, 5.45): b.box((x, -Y, zo / 2 - .2), (1.0, .9, zo + .4), STONE, ch=.05); B.append(box(x, -Y, zo / 2 - .2, .5, .45, zo / 2 + .2))
    for x0, x1 in ((-4.95, -2.5), (2.5, 4.95)): b.box(((x0 + x1) / 2, -Y, .3), (x1 - x0, .5, 1.2), STONE, ch=.03); b.box(((x0 + x1) / 2, -Y, .97), (x1 - x0, .64, .16), CAP, ch=.03); B.append(box((x0 + x1) / 2, -Y, .45, (x1 - x0) / 2, .28, .62))
    s.put(b, 'waende', 'fixed', 'stone', B); O, I = -Y - .8, Y + 2.2; b = MB(); B = []; z = lambda y: zo + (zi - zo) * (y + Y) / (2 * Y)
    flat(b, [(-X, O, z(O) + .5), (X, O, z(O) + .5), (X, I, z(I) + .5), (-X, I, z(I) + .5)], 'ballast'); flat(b, [(-X, I, z(I)), (X, I, z(I)), (X, O, z(O)), (-X, O, z(O))], 'concrete'); flat(b, [(-X, O, z(O)), (X, O, z(O)), (X, O, z(O) + .5), (-X, O, z(O) + .5)], 'concrete'); [flat(b, [(sx * X, O, z(O)), (sx * X, I, z(I)), (sx * X, I, z(I) + .5), (sx * X, O, z(O) + .5)][::sx], 'concrete') for sx in (-1, 1)]
    a = math.degrees(math.atan2(zi - zo, 2 * Y)); B.append(mbox(T(0, (O + I) / 2, z((O + I) / 2) + .25, rx=a), (0, 0, 0), (X, (I - O) / 2, .25))); [b.box((x, 0, z(0) - .2), (.4, 2 * Y, .42), 'concrete', (a, 0, 0)) for x in (-2, 2)]; s.put(b, 'dach', 'fixed', 'concrete', B)
    b = MB(); B = []
    for x0, x1 in ((-6, -1.6), (1.0, 6)): b.box(((x0 + x1) / 2, O + .3, z(O) + .85), (x1 - x0, .4, .74), STONE, ch=.04); B.append(box((x0 + x1) / 2, O + .3, z(O) + .85, (x1 - x0) / 2, .2, .37))
    s.put(b, 'kante', 'fixed', 'stone', B); return s
def uz_kalkki():
    """A lime kiln: a round tower with three mouths at its foot, where men can stand inside, and a platform on top from which stone was tipped in. A gangway leads to the path behind it (+y)."""
    s = Set('uz_kalkki'); s.sky = .4; N, H, R0, R1, RI, HI = 12, 7.3, 3.7, 3.2, 2.35, 2.5; b = MB(); B = []; an = lambda k: 2 * math.pi * (k - .5) / N - math.pi / 2; P = lambda r, k, z: (r * math.cos(an(k)), r * math.sin(an(k)), z); r = lambda z: R0 + (R1 - R0) * z / H; HO = 2.05
    for k in range(N):
        o = k in (0, 3, 9); z0 = HO if o else -.4; hs = [z0, 3.6, H]
        for a, c in zip(hs, hs[1:]): b.add([P(r(a), k, a), P(r(a), k + 1, a), P(r(c), k + 1, c), P(r(c), k, c)], [(0, 1, 2, 3)], [[(k * 1.35, a), ((k + 1) * 1.35, a), ((k + 1) * 1.35, c), (k * 1.35, c)]], STONE, False)
        flat(b, [P(RI, k + 1, z0), P(RI, k, z0), P(RI, k, HI), P(RI, k + 1, HI)], 'noki_a' if False else STONE)
        if o: flat(b, [P(r(HO), k, HO), P(RI, k, HO), P(RI, k + 1, HO), P(r(HO), k + 1, HO)], CAP); [flat(b, q if j else q[::-1], STONE) for j in (0, 1) for q in [[P(r(0), k + j, -.4), P(RI, k + j, -.4), P(RI, k + j, HO), P(r(HO), k + j, HO)]]]
        m = an(k + .5); rm = (R0 + RI) / 2; B.append(mbox(T(rm * math.cos(m), rm * math.sin(m), 0, rz=math.degrees(m)), (0, 0, (z0 + HI) / 2), ((R0 - RI) / 2 - .05, 2 * rm * math.pi / N / 2 + .04, (HI - z0) / 2)))
    b.add([P(RI + .02, k, HI) for k in range(N)][::-1], [tuple(range(N))], [[(RI * math.cos(an(k)), RI * math.sin(an(k))) for k in range(N)][::-1]], STONE, False); B.append(box(0, 0, (HI + H) / 2, 2.45, 3.0, (H - HI) / 2)); B.append(box(0, 0, (HI + H) / 2, 3.0, 2.4, (H - HI) / 2)); s.put(b, 'turm', 'fixed', 'stone', B)
    b = MB(); b.add([P(R1 + .02, k, H + .02) for k in range(N)], [tuple(range(N))], [[(3 * math.cos(an(k)), 3 * math.sin(an(k))) for k in range(N)]], 'ballast', False); b.lathe([(1.1, H), (1.1, H + .16), (.85, H + .16), (.85, H + .03)], 'rust', 14); [b.box((0, y, H + .1), (1.8 - abs(y) * .8, .07, .06), 'rust', grain=0) for y in (-.6, -.3, 0, .3, .6)]; s.put(b, 'grund', 'fixed', 'rock', [box(0, 0, H, .1, .1, .02)])
    b = MB(); B = []
    for k in range(N):
        if k == 6: continue
        m = an(k + .5); w = 2 * R1 * math.pi / N; hh = .95 if k % 3 else .7; M = T((R1 - .16) * math.cos(m), (R1 - .16) * math.sin(m), H, rz=math.degrees(m) + 90); b.box((0, 0, hh / 2), (w + .06, .34, hh), STONE, M=M, ch=.04); B.append(mbox(M, (0, 0, hh / 2), (w / 2 + .03, .17, hh / 2)))
    s.put(b, 'kranz', 'fixed', 'stone', B); b = MB(); b.box((0, 4.3, H - .06), (1.9, 3.2, .12), 'planks', grain=1); [b.box((x, 4.3, H - .22), (.16, 3.3, .2), 'oldlog', grain=1) for x in (-.7, .7)]; [pole(b, (x, y, H), (x, y, H + 1.0), .04, 'oldlog', 5) for x in (-.92, .92) for y in (3.2, 5.6)]; [pole(b, (x, 3.0, H + .95), (x, 5.8, H + .95), .04, 'oldlog', 5) for x in (-.92, .92)]; s.put(b, 'steg', 'fixed', 'wood', [box(0, 4.3, H - .1, .95, 1.6, .1)]); return s
def uz_saha():
    """An open shed eighteen metres long: a roof on posts, a saw frame in the middle, logs on a carriage, boards along one side."""
    s = Set('uz_saha'); s.sky = .5; L, W, Z, ZR = 18.0, 8.0, 3.3, 5.7; b = MB(); B = []; xs = np.linspace(-L / 2 + .3, L / 2 - .3, 6)
    for x in xs: 
        for sy in (-1, 1): b.box((x, sy * (W / 2 - .3), Z / 2), (.24, .24, Z), 'oldlog', grain=2); B.append(box(x, sy * (W / 2 - .3), Z / 2, .14, .14, Z / 2)); strut(b, (x, sy * (W / 2 - .3), Z), (x, 0, ZR - .1), .12, .18, 'oldlog'); strut(b, (x, sy * (W / 2 - .3), Z - .9), (x, sy * (W / 2 - 1.5), Z + .5), .1, .12, 'oldlog')
        strut(b, (x, -W / 2 + .3, Z), (x, W / 2 - .3, Z), .14, .2, 'oldlog')
    [b.box((0, sy * (W / 2 - .3), Z + .02), (L, .2, .2), 'oldlog', grain=0) for sy in (-1, 1)]; s.put(b, 'pfosten', 'fixed', 'log', B)
    for i, sy in enumerate((-1, 1)):
        for k in range(3):
            x0, x1 = -L / 2 - .4 + k * (L + .8) / 3, -L / 2 - .4 + (k + 1) * (L + .8) / 3; y, z0 = sy * (W / 2 + .5), Z - (ZR - Z) * .8 / (W / 2 - .3); p = [(x0, y, z0), (x1, y, z0), (x1, 0, ZR), (x0, 0, ZR)]; b = MB(); flat(b, p if sy < 0 else p[::-1], 'shingle'); d = [(a, c, z - .08) for a, c, z in p]; flat(b, d[::-1] if sy < 0 else d, 'planks'); A = math.atan2(ZR - z0, W / 2 + .5); s.put(b, f'dach{i}{k}', 'roof', 'wood', [mbox(T((x0 + x1) / 2, y / 2, (z0 + ZR) / 2 - .04, rx=math.degrees(A) * -sy), (0, 0, 0), ((x1 - x0) / 2, math.hypot(W / 2 + .5, ZR - z0) / 2, .06))], hp=200)
    for i, (x0, x1) in enumerate(((-8.6, -5.4), (-1.6, 1.6), (5.4, 8.6))): b = MB(); [b.box(((x0 + x1) / 2, W / 2 - .3, .2 + .27 * k), (x1 - x0, .06, .25), 'planks', grain=0) for k in range(5 if i != 1 else 10)]; h = 1.4 if i != 1 else 2.8; s.put(b, f'brett{i}', 'panel', 'wood', [box((x0 + x1) / 2, W / 2 - .3, h / 2, (x1 - x0) / 2, .05, h / 2)], hp=120)
    b = MB(); [b.box((0, sy * 1.0, 1.35), (.3, .26, 2.7), 'iron') for sy in (-1, 1)]; b.box((0, 0, 2.6), (.34, 2.3, .26), 'iron'); b.box((0, 0, 1.9), (.12, 1.7, .1), 'rust'); [b.box((0, y, 1.35), (.05, .02, 1.1), 'iron') for y in (-.45, -.15, .15, .45)]; b.lathe([(0, .08), (.6, .08), (.62, -.08), (0, -.08)], 'rust', 16, M=T(.1, 1.45, .9, rx=90)); B = [box(0, sy * 1.0, 1.35, .16, .14, 1.35) for sy in (-1, 1)] + [box(0, 0, 2.3, .16, 1.1, .4)]; s.put(b, 'gatter', 'fixed', 'steel', B)
    b = MB(); [b.box((x, 0, .16), (.18, 1.3, .16), 'oldlog', grain=1) for x in np.linspace(-8, 8, 12)]; [b.box((0, sy * .5, .28), (16.6, .08, .1), 'rust', grain=0) for sy in (-1, 1)]; log(b, 0, -7.4, -2.2, (0, .68), .34, 5, mat='log') if False else pole(b, (-7.4, 0, .74), (-1.6, .05, .74), .34, 'log', 10); [b.box((x, 0, .4), (.3, 1.2, .16), 'oldlog', grain=1) for x in (-6.6, -2.6)]; [b.box((4.2, y, .42 + .06), (5.0, .3, .06), 'cutwood', grain=0) for y in (-.36, 0, .36)]; [b.box((4.2, y * .8, .56), (5.0, .34, .06), 'cutwood', grain=0) for y in (-.3, .3)]; s.put(b, 'wagen', 'fixed', 'log', [box(-4.5, 0, .6, 2.9, .4, .5), box(4.2, 0, .35, 2.5, .6, .28)]); return s
def uz_liuku():
    """Six metres of timber slide: a trough of logs in which the trunks came down."""
    s = Set('uz_liuku', ground=False); b = MB(); [pole(b, (-3.05, y, z), (3.05, y, z), .15, m, 7) for y, z, m in ((-.62, .5, 'oldlog'), (-.36, .24, 'log'), (0, .16, 'oldlog'), (.36, .24, 'log'), (.62, .5, 'oldlog'))]; [pole(b, (x, -.95, .05), (x, .95, .05), .12, 'oldlog') for x in (-2.2, 0, 2.2)]; s.put(b, 'a', 'fixed', 'log', [box(0, 0, .2, 3.0, .6, .2)] + [box(0, sy * .62, .42, 3.0, .15, .24) for sy in (-1, 1)]); return s
def uz_prell():
    """Four kerb stones along the edge of the mountain road, with a rail of iron through them."""
    s = Set('uz_prell'); b = MB(); [b.box((x, 0, .4), (.46, .4, 1.0), CAP, (0, 0, x * 5), ch=.1) for x in (-1.8, -.6, .6, 1.8)]; b.box((0, 0, .55), (4.4, .09, .12), 'rust', grain=0); s.put(b, 'a', 'fixed', 'stone', [box(x, 0, .42, .24, .21, .48) for x in (-1.8, -.6, .6, 1.8)] + [box(0, 0, .55, 2.2, .05, .07)]); return s
def uz_stuetz():
    """Six metres of retaining wall against the slope, leaning back a little."""
    s = Set('uz_stuetz', ground=False); b = MB(); H, X = 6.4, 3.0; flat(b, [(-X, -.7, -.6), (X, -.7, -.6), (X, .35, H), (-X, .35, H)], STONE); [flat(b, [(sx * X, -.7, -.6), (sx * X, 1.2, -.6), (sx * X, 1.2, H), (sx * X, .35, H)][::sx], STONE) for sx in (-1, 1)]; [b.box((-X + (k + .5) * 1.5, .5, H + .1), (1.47, .7, .24), CAP, ch=.04) for k in range(4)]; s.put(b, 'a', 'fixed', 'stone', [mbox(T(0, .1, H / 2 - .3, rx=-math.degrees(math.atan2(1.05, H + .6))), (0, 0, 0), (X, .3, H / 2 + .35)), box(0, .5, H + .1, X, .35, .12)]); return s
ALL = [uz_viadukt, uz_tunneli, uz_stollen, uz_galerie, uz_kalkki, uz_saha, uz_liuku, uz_prell, uz_stuetz]
def whole(f):
    """Parts nobody can bump into still need a place in the list of solid parts."""
    def g():
        s = f()
        for p in s.pieces.values():
            if not p['boxes']: p['boxes'] = [box(0, 0, 1.0, .1, .1, .1)]; p['ghost'] = True
        return s
    g.__name__ = f.__name__; return g
if __name__ == '__main__': main('uzhok44', [whole(f) for f in ALL])
