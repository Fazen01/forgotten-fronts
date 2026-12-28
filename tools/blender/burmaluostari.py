"""The teak monastery: a great hall and a sleeping house on posts, a library of white stone, wall and gate of the yard, well, drum.
Run: FF_SUMMER=1 tools/blender/build.sh burmaluostari.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from burmakit import *
SH, BW, BD, BP, GWD = 'shingle', 'bamboow', 'bamboob', 'bamboop', 'greywood'
def wood(o, k, z0, z1, wins={}, doors={}, seed=0, out=TK, inn=TI, step=None, skip='', hp=None): o.storey(k, z0, z1, out, inn, {d: [(*q[:4], {'open': 1}) for q in L] for d, L in wins.items()}, {d: [q[:3] for q in L] for d, L in doors.items()}, seed, core='wood', make=panel, mat='log', step=step, skip=skip, hp=hp)
def post(b, x, y, z0, z1, r=.13, mat=TK, seg=8): b.tube(rise_(x, y, z0, z1), r, mat, seg)
def cdoor(s, id, M, x, w, h, z0, th, open_=(100, 106), mat=TC, frame=TC, out=False, top=True):
    """Double door with carved leaves, standing open, a carved frame and a flame over it."""
    b = MB()
    for sg in (-1, 1): ybox(b, x + sg * (w / 2 + .10) - .11, x + sg * (w / 2 + .10) + .11, -th / 2 - .07, th / 2 + .04, z0, z0 + h + .02, TK, M, ch=.012, grain=2); [frieze(b, M @ T(0, 0, 0, rz=r), sg_ * x + sg * sg_ * (w / 2 + .10) - .09, sg_ * x + sg * sg_ * (w / 2 + .10) + .09, z0 + .1, h - .2, 'scroll', frame, y) for r, sg_, y in ((0, 1, -th / 2 - .075), (180, -1, -th / 2 - .045))]
    ybox(b, x - w / 2 - .24, x + w / 2 + .24, -th / 2 - .09, th / 2 + .05, z0 + h, z0 + h + .24, TK, M, ch=.012, grain=0); frieze(b, M, x - w / 2 - .22, x + w / 2 + .22, z0 + h + .02, .20, 'scroll', frame, -th / 2 - .095)
    if top: flame(b, M @ T(x, -th / 2 - .05, z0 + h + .22), w * 1.35, .95, frame, .06, 4)
    s.put(b, id + 'f', 'window', 'wood', [mbox(M, (x + sg * (w / 2 + .10), 0, z0 + h / 2), (.10, th / 2 + .03, h / 2)) for sg in (-1, 1)], ghost=True, hp=60); k = -1 if out else 1
    for i, sg in enumerate((-1, 1)):
        b = MB(); L = M @ T(x + sg * (w / 2 - .01), .05 * k, z0 + .03) @ T(rz=-sg * open_[i] * k) @ T(-sg * w / 4, 0, 0); lw, lh = w / 2 - .02, h - .06; [sign(b, DOOR, (0, -.032, 0), lw, lh, L @ T(0, 0, lh / 2, rz=r), mat) for r in (0, 180)]; [quad(b, [(-.032, 0, 0), (.032, 0, 0), (.032, 0, lh), (-.032, 0, lh)], TK, L @ T(sx * lw / 2, 0, 0, rz=90 * sx)) for sx in (-1, 1)]; quad(b, [(-lw / 2, -.032, lh), (lw / 2, -.032, lh), (lw / 2, .032, lh), (-lw / 2, .032, lh)], TK, L); s.put(b, f'{id}{i}', 'door', 'wood', [mbox(L, (0, 0, lh / 2), (lw / 2, .035, lh / 2))], hp=45)
def lattice(s, id, M, x, w, z0, z1, th, mat=TC, n=5, shut=None):
    """Window of turned wooden bars in a carved frame."""
    b = MB(); [ybox(b, x + sg * w / 2 - .06, x + sg * w / 2 + .06, -th / 2 - .05, th / 2 + .03, z0 - .06, z1 + .06, TK, M, ch=.01, grain=2) for sg in (-1, 1)]; [ybox(b, x - w / 2, x + w / 2, -th / 2 - .05, th / 2 + .03, z - .06, z + .06, TK, M, ch=.01, grain=0) for z in (z0, z1)]; frieze(b, M, x - w / 2 - .1, x + w / 2 + .1, z1 + .06, .22, 'scroll', mat, -th / 2 - .03); [b.tube([(x - w / 2 + w * (i + .5) / n, 0, z0), (x - w / 2 + w * (i + .5) / n, 0, z1)], .022, RD, 5, caps=False, M=M) for i in range(n)]; s.put(b, id, 'window', 'wood', [mbox(M, (x, 0, (z0 + z1) / 2), (w / 2, th / 2, (z1 - z0) / 2))], ghost=True, hp=10)
def platform(s, X, Y, F, nx, ny, mat=TF, r=.17, zdeep=-.5, skirt=True, holes=(), lamp=True):
    """Floor of boards on posts; the space below stays open."""
    b = MB(); B = []
    for i in range(nx + 1):
        for j in range(ny + 1): x, y = -X + .25 + (2 * X - .5) * i / nx, -Y + .25 + (2 * Y - .5) * j / ny; post(b, x, y, zdeep, F - .22, r); b.lathe([(r * 1.9, -.12), (r * 1.9, .06), (r * 1.2, .12)], W, 8, T(x, y, 0)); B.append(box(x, y, (F - .22) / 2, r, r, F / 2 - .1))
    s.put(b, 'po', 'fixed', 'wood', B); b = MB(); B = []
    for j in range(ny + 1): y = -Y + .25 + (2 * Y - .5) * j / ny; ybox(b, -X + .05, X - .05, y - .09, y + .09, F - .26, F - .08, TK, ch=0, grain=0); B.append(box(0, y, F - .17, X - .05, .09, .09))
    s.put(b, 'be', 'fixed', 'wood', B); b = MB(); kx, ky = max(2, round(2 * X / 2.6)), max(2, round(2 * Y / 2.6)); quad(b, [(-X, -Y, F), (X, -Y, F), (X, Y, F), (-X, Y, F)], mat, cell=1.6); quad(b, [(-X, Y, F - .08), (X, Y, F - .08), (X, -Y, F - .08), (-X, -Y, F - .08)], TK, cell=1.6)
    for k in range(4): M = T(rz=90 * k); a, d = (X, Y) if k % 2 == 0 else (Y, X); ybox(b, -a - .04, a + .04, -d - .05, -d + .03, F - .34, F + .015, TK, M, ch=0, grain=0); skirt and frieze(b, M, -a, a, F - .32, .30, 'scroll', TC, -d - .056)
    s.put(b, 'fl', 'fixed', 'wood', [box(0, 0, F - .04, X, Y, .04)])
def balustrade(s, id, M, x0, x1, z, h=.85, mat=TC):
    """Carved panels between short posts, lotus buds on top."""
    n = max(1, round((x1 - x0) / 1.7)); b = MB(); [ybox(b, x0 + (x1 - x0) * i / n - .07, x0 + (x1 - x0) * i / n + .07, -.07, .07, z, z + h + .06, TK, M, ch=.012, grain=2) for i in range(n + 1)]; [b.lathe([(.06, z + h + .06), (.09, z + h + .12), (.05, z + h + .2), (0, z + h + .28)], TK, 7, M @ T(x0 + (x1 - x0) * i / n, 0, 0)) for i in range(n + 1)]
    ybox(b, x0, x1, -.05, .05, z + h - .06, z + h, TK, M, ch=0, grain=0); [quad(b, [(-(x1 - x0) / 2, -.022, z + .05), ((x1 - x0) / 2, -.022, z + .05), ((x1 - x0) / 2, -.022, z + h - .05), (-(x1 - x0) / 2, -.022, z + h - .05)], mat, M @ T((x0 + x1) / 2, 0, 0, rz=r), [(0, 1 - 384 / 1024), (n * .5, 1 - 384 / 1024), (n * .5, 1 - 192 / 1024), (0, 1 - 192 / 1024)], 9) for r in (0, 180)]; s.put(b, id, 'panel', 'wood', [mbox(M, ((x0 + x1) / 2, 0, z + h / 2), ((x1 - x0) / 2, .06, h / 2))], hp=70)
def curlstairs(s, id, M, w, rise, n, run=.30):
    """White brick stairs with cheeks that roll up at the foot, as in front of old monasteries. Climbs along +y; y = 0 at the foot."""
    b = MB(); B = []; steps(b, -w / 2, w / 2, 0, 0, n, run, rise / n, -.35, W, W, M, B, sides=False); L = n * run
    for sg in (-1, 1):
        x = sg * (w / 2 + .19); P = [(L, -.35), (L, rise + .55), (L - .7, rise + .52)] + [(L - .7 - (L - .7) * t, rise + .52 - (rise + .10) * t ** .8) for t in (.25, .5, .75, .92)]; P += [(-.32 + .36 * math.cos(a), .44 + .36 * math.sin(a)) for a in (.9, 1.6, 2.4, 3.2, 4.0, 4.7)] + [(-.30, -.35)]; b.prism(P, .38, W, M @ T(x, 0, 0), .03); b.lathe([(.0, -.21), (.13, -.21), (.16, 0), (.13, .21), (0, .21)], GOLD, 10, M @ T(x, -.32, .44, ry=90)); B += [mbox(M, (x, L * (i + .5) / 3, (rise * (i + 1) / 3 + .5 - .35) / 2), (.19, L / 6, (rise * (i + 1) / 3 + .85) / 2)) for i in range(3)]
    s.put(b, id, 'fixed', 'rock', B)
def roofridge(s, id, hx, z, cy=0, mat=TC):
    """Comb of flames along the top of a long roof, larger at the ends."""
    b = MB(); fringe(b, T(0, cy, 0), -hx, hx, z - .06, .62, mat, 0, False, True, w=.8); [flame(b, T(sg * (hx + .05), cy, z - .1), 1.1, 1.5, mat, .07, 3) for sg in (-1, 1)]; ybox(b, -hx - .2, hx + .2, cy - .10, cy + .10, z - .14, z + .04, TK, ch=0, grain=0); s.put(b, id, 'roof', 'wood', [box(0, cy, z + .2, hx, .06, .3)], hp=60)
def luostari():
    """The great hall, 26 x 15 m, on posts 2.2 m high. Dark inside, with golden pillars; one can walk about under the floor."""
    s = Set('b_luostari'); s.sky = lambda p: .85 if abs(p[0]) < 9.3 and abs(p[1]) < 4.5 and p[2] > 2.1 else .58; X, Y, F, HX, HY, H = 13.0, 7.6, 2.2, 9.2, 4.4, 3.5; platform(s, X, Y, F, 8, 5)
    o = Shell(s, 2 * HX, 2 * HY, .14, 2.3); D = {'s': [(-5.2, 1.7, 2.5), (0, 2.0, 2.6), (5.2, 1.7, 2.5)], 'n': [(-3.6, 1.6, 2.4), (3.6, 1.6, 2.4)], 'e': [(0, 1.7, 2.4)], 'o': [(0, 1.7, 2.4)]}; WN = {'s': [(-7.6, 1.1, F + .9, F + 2.2), (-2.6, 1.1, F + .9, F + 2.2), (2.6, 1.1, F + .9, F + 2.2), (7.6, 1.1, F + .9, F + 2.2)], 'n': [(-7.2, 1.1, F + .9, F + 2.2), (0, 1.1, F + .9, F + 2.2), (7.2, 1.1, F + .9, F + 2.2)], 'e': [(-2.8, 1.0, F + .9, F + 2.2), (2.8, 1.0, F + .9, F + 2.2)], 'o': [(-2.8, 1.0, F + .9, F + 2.2), (2.8, 1.0, F + .9, F + 2.2)]}
    wood(o, 0, F, F + H, WN, D, 3, TK, TI)
    for d, L in D.items(): [cdoor(s, f'd{d}{i}', o.F[d], o.u(d, q[0]), q[1], q[2], F, .14) for i, q in enumerate(L)]
    for d, L in WN.items(): [lattice(s, f'v{d}{i}', o.F[d], o.u(d, q[0]), *q[1:4], .14) for i, q in enumerate(L)]
    for k, (d, L) in enumerate((('s', 2 * HX), ('n', 2 * HX), ('e', 2 * HY - .28), ('o', 2 * HY - .28))): b = MB(); M = o.F[d]; frieze(b, M, 0, L, F + .02, .50, 'scroll', TC, -.085); frieze(b, M, 0, L, F + H - .62, .46, 'scroll', TC, -.085); ybox(b, 0, L, -.12, -.07, F + H - .14, F + H, TK, M, ch=0, grain=0); s.put(b, f'z{d}', 'window', 'wood', [mbox(M, (L / 2, -.09, F + .3), (L / 2, .03, .25))], ghost=True, hp=50)
    # golden pillars inside, dark posts of the veranda
    i = 0
    for x in (-6.4, -2.15, 2.15, 6.4):
        for y in (-1.9, 1.9): b = MB(); b.tube(rise_(x, y, F, F + 1.35), .25, LQ, 12, caps=False, uvk=1.0); b.tube(rise_(x, y, F + 1.35, F + H + 1.35), .24, GOLD, 12, caps=False); b.lathe([(.42, F - .02), (.42, F + .08), (.30, F + .16), (.25, F + .24)], RD, 12, T(x, y, 0)); b.lathe([(.25, F + 1.32), (.29, F + 1.35), (.29, F + 1.42), (.24, F + 1.45)], RD, 12, T(x, y, 0)); s.put(b, f'g{i}', 'beam', 'wood', [box(x, y, F + H / 2 + .6, .24, .24, H / 2 + .68)], hp=420); i += 1
    b = MB(); B = []
    for x in (-X + .3, -8.6, -4.3, 0, 4.3, 8.6, X - .3):
        for y in (-Y + .3, Y - .3): post(b, x, y, F, F + 2.62, .13); [b.prism([(0, 0), (.62, 0), (.40, -.12), (.16, -.30), (0, -.62)], .06, TC, T(x, y, F + 2.60, rz=a)) for a in ((0, 180) if abs(x) < X - 1 else (0,) if x < 0 else (180,)) for a in (a - 90,)]; B.append(box(x, y, F + 1.3, .13, .13, 1.32))
    for y in (-2.6, 2.6):
        for x in (-X + .3, X - .3): post(b, x, y, F, F + 2.62, .13); B.append(box(x, y, F + 1.3, .13, .13, 1.32))
    s.put(b, 'vp', 'beam', 'wood', B, hp=600); b = MB(); B = []
    for k in range(4): M = T(rz=90 * k); a, d = (X - .3, Y - .3) if k % 2 == 0 else (Y - .3, X - .3); ybox(b, -a - .12, a + .12, -d - .10, -d + .10, F + 2.58, F + 2.80, TK, M, ch=0, grain=0); frieze(b, M, -a, a, F + 2.60, .20, 'scroll', TC, -d - .105); B.append(mbox(M, (0, -d, F + 2.69), (a, .10, .11)))
    s.put(b, 'vb', 'beam', 'wood', B, hp=420); quad(q := MB(), [(-HX, HY, F + H + 1.36), (HX, HY, F + H + 1.36), (HX, -HY, F + H + 1.36), (-HX, -HY, F + H + 1.36)], RD, cell=2); s.put(q, 'ce', 'roof', 'wood', [box(0, 0, F + H + 1.4, HX - 1.4, HY - 1.0, .04)], hp=200)
    # balustrade with gaps at the stairs
    zz = F
    for id, M, L in (('bs', T(0, -Y + .3, 0), ((-X + .3, -7.6), (-5.2, 5.2), (7.6, X - .3))), ('bn', T(0, Y - .3, 0, rz=180), ((-X + .3, -1.25), (1.25, X - .3))), ('be', T(X - .3, 0, 0, rz=90), ((-Y + .3, -1.15), (1.15, Y - .3))), ('bo', T(-X + .3, 0, 0, rz=-90), ((-Y + .3, -1.15), (1.15, Y - .3)))): [balustrade(s, f'{id}{i}', M, a, e, zz) for i, (a, e) in enumerate(L)]
    n = 12; [curlstairs(s, f'st{i}', T(x, y, 0, rz=r), 1.9, F, n) for i, (x, y, r) in enumerate(((-6.4, -Y - n * .30, 0), (6.4, -Y - n * .30, 0), (0, Y + n * .30, 180), (X + n * .30, 0, 90), (-X - n * .30, 0, -90)))]
    # three roofs and a comb of flames
    z = tier(s, 'r0', HX + .1, HY + .1, F + 2.78, 1.95, 4.2, HX - .9, HY - .9, SH, up=.42, neck=1.0, hp=170, n=8, under=TK, edge=TC, horn=.9); z = tier(s, 'r1', HX - .9, HY - .9, z - .14, 1.35, 1.15, HX - 2.6, HY - 2.3, SH, up=.36, neck=.8, hp=140, n=8, under=TK, edge=TC, horn=.75); z = tier(s, 'r2', HX - 2.6, HY - 2.3, z - .12, 1.55, 1.0, HX - 4.4, .06, SH, up=.3, neck=0, hp=140, n=8, under=TK, edge=TC, horn=.65); roofridge(s, 'rr', HX - 4.4, z + .05)
    # inside: a red dais with a golden chair, mats, chests, lamps
    b = MB(); ybox(b, 6.9, 8.9, -1.5, 1.5, F, F + .42, RD, ch=.02, grain=0); frieze(b, T(6.9, 0, 0, rz=-90), -1.45, 1.45, F + .04, .34, 'scroll', GC, -.012); sign(b, PANEL, (0, -.02, F + 1.55), 2.0, 2.0, T(9.02, 0, 0, rz=-90), GC); s.put(b, 'da', 'wall', 'wood', [box(7.9, 0, F + .21, 1.0, 1.5, .21)], inner=True, hp=260); b = MB(); [quad(b, [(x - .9, y - .55, F + .012), (x + .9, y - .55, F + .012), (x + .9, y + .55, F + .012), (x - .9, y + .55, F + .012)], BD if (i % 2) else BW, None, [(0, 0), (1.8, 0), (1.8, 1.1), (0, 1.1)], 9) for i, (x, y) in enumerate(((-5, 0), (-1.6, .2), (1.0, -.3), (4.2, .1), (-4.4, 3.2), (3.8, 3.3), (0.2, -3.3)))]; s.put(b, 'mt', 'window', 'canvas', [box(0, 0, F + .01, .5, .5, .01)], inner=True, ghost=True)
    [chest_(s, f'k{i}', x, y, F, rz) for i, (x, y, rz) in enumerate(((-8.3, 3.4, 90), (-8.3, -3.2, 90), (4.8, 3.7, 0), (-.9, 3.75, 0)))]; [lampion(s, x, 0, F + 2.5, F + H + 1.3, f'la{i}') for i, x in enumerate((-7.2, -4.3, 0, 4.3, 7.4))]; return s
def chest_(s, id, x, y, F, rz=0, w=1.25):
    """Red lacquer chest for palm-leaf books, on small feet."""
    b = MB(); M = T(x, y, F, rz=rz); b.box((0, 0, .44), (w, .60, .60), RD, ch=.012, M=M); [frieze(b, M @ T(rz=r), -w / 2 + .02, w / 2 - .02, .22, .44, 'scroll', GC, -.306) for r in (0, 180)]; b.box((0, 0, .78), (w + .08, .68, .08), GOLD, ch=.012, M=M); [b.box((sx * (w / 2 - .1), sy * .22, .07), (.12, .12, .14), RD, M=M) for sx in (-1, 1) for sy in (-1, 1)]; s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .41), (w / 2 + .02, .32, .41))], inner=True, hp=60)
def makuu():
    """Sleeping house on posts, walls of woven bamboo, iron roof."""
    s = Set('b_makuu'); s.sky = lambda p: .85 if abs(p[0]) < 6.7 and abs(p[1]) < 2.8 and p[2] > 1.6 else .58; X, Y, F, H = 7.6, 4.4, 1.7, 2.5; platform(s, X, Y, F, 5, 3, skirt=False, r=.13); HX, HY = 6.6, 2.7; o = Shell(s, 2 * HX, 2 * HY, .10, 2.2); D = {'s': [(-3.2, 1.2, 2.05), (3.2, 1.2, 2.05)], 'n': [(0, 1.2, 2.05)], 'e': [(0, 1.1, 2.05)]}; WN = {'s': [(-5.2, 1.2, F + .8, F + 1.8), (0, 1.4, F + .8, F + 1.8), (5.2, 1.2, F + .8, F + 1.8)], 'n': [(-4.4, 1.3, F + .8, F + 1.8), (4.4, 1.3, F + .8, F + 1.8)], 'o': [(0, 1.3, F + .8, F + 1.8)]}; wood(o, 0, F, F + H, WN, D, 8, BW, BW)
    for d, L in WN.items(): [flap(s, f'v{d}{i}', o.F[d], o.u(d, q[0]), *q[1:4], .10) for i, q in enumerate(L)]
    for d, L in D.items():
        for i, q in enumerate(L): b = MB(); M = o.F[d]; u = o.u(d, q[0]); [ybox(b, u + sg * q[1] / 2 - .06, u + sg * q[1] / 2 + .06, -.09, .09, F, F + q[2], TK, M, ch=0, grain=2) for sg in (-1, 1)]; ybox(b, u - q[1] / 2 - .1, u + q[1] / 2 + .1, -.09, .09, F + q[2], F + q[2] + .12, TK, M, ch=0, grain=0); s.put(b, f'f{d}{i}', 'window', 'wood', [mbox(M, (u, 0, F + q[2] + .06), (q[1] / 2, .08, .05))], ghost=True, hp=30)
    b = MB(); B = []; [post(b, x, y, F, F + H + (.1 if abs(y) < 3 else -.55), .09) or B.append(box(x, y, F + H / 2, .09, .09, H / 2)) for x in (-HX, -2.2, 2.2, HX) for y in (-HY, HY, -Y + .2, Y - .2)]; s.put(b, 'po2', 'beam', 'wood', B, hp=420); iw = MB(); wall(s, 'iw', T(-1.2, -HY + .1, 0, rz=90), 2 * HY - .2, F, F + H - .2, (), [(3.6, 1.1, 2.0)], BD, BD, .08, 2.2, 1, None, (0, 0), None, 4, 90, 'log', {}, False, panel, 'wood')
    z = tier(s, 'r0', HX, HY, F + H - .72, 1.75, 1.95, HX - .4, .9, ZN, up=.10, neck=.45, hp=110, n=8, under=TK, edge=TC, horn=.45); z = tier(s, 'r1', HX - .4, .9, z - .1, .75, .75, HX - 1.0, .05, ZN, up=.08, neck=0, hp=100, n=8, m=2, under=TK, edge=TC, horn=.4); roofridge(s, 'rr', HX - 1.0, z + .03)
    [balustrade(s, f'b{i}', M, a, e, F, .75, BD) for i, (M, a, e) in enumerate(((T(0, -Y + .2, 0), -X + .2, -4.0), (T(0, -Y + .2, 0), -2.4, 2.4), (T(0, -Y + .2, 0), 4.0, X - .2)))]; n = 10
    for i, (x, y, r) in enumerate(((-3.2, -Y - n * .27, 0), (3.2, -Y - n * .27, 0), (0, Y + n * .27, 180))): stairs(s, f'st{i}', T(x, y, 0, rz=r), 1.3, F, n, .27, 2, TK, hp=None and 0 or 260)
    [mat_(s, f'm{i}', x, y, F, rz) for i, (x, y, rz) in enumerate(((-5.6, 1.2, 0), (-4.2, 1.3, 4), (-2.8, 1.2, -3), (2.2, 1.3, 0), (3.7, 1.2, 5), (5.4, 1.2, -4)))]; [chest_(s, f'k{i}', x, y, F, rz, 1.0) for i, (x, y, rz) in enumerate(((-6.1, -1.6, 90), (5.9, -1.5, 90)))]; jars(s, 'ja', [(.4, 2.0, .24, .5, 'terrab'), (.95, 2.15, .18, .38, 'terrab')], F); lampion(s, 2.4, -.4, F + 1.95, F + H - .1); lampion(s, -4.2, -.4, F + 1.95, F + H - .1, 'lamp2'); return s
def mat_(s, id, x, y, F, rz=0): b = MB(); M = T(x, y, F, rz=rz); b.box((0, 0, .03), (.95, 1.95, .05), BD, ch=.01, M=M); b.box((0, .78, .10), (.5, .26, .11), 'clothw', ch=.04, grain=0, M=M); grid(b, -.42, .42, -.92, .45, lambda X, Y: .065 + .05 * min(1, (.42 - abs(X)) * 7) + .012 * nz(X * 6 + x, Y * 5), 'redcloth', 5, 7, M=M); s.put(b, id, 'panel', 'canvas', [mbox(M, (0, 0, .05), (.47, .97, .05))], inner=True, hp=15)
def flap(s, id, M, x, w, z0, z1, th, mat=BW):
    """Woven shutter hinged at the top and propped open with a stick."""
    b = MB(); [ybox(b, x + sg * w / 2 - .04, x + sg * w / 2 + .04, -th / 2 - .02, th / 2 + .02, z0 - .04, z1 + .04, BP, M, ch=0, grain=2) for sg in (-1, 1)]; [ybox(b, x - w / 2, x + w / 2, -th / 2 - .02, th / 2 + .02, z - .04, z + .04, BP, M, ch=0, grain=0) for z in (z0, z1)]; s.put(b, id + 'f', 'window', 'wood', [mbox(M, (x, 0, (z0 + z1) / 2), (w / 2, th / 2, (z1 - z0) / 2))], ghost=True, hp=12)
    b = MB(); h = z1 - z0 + .05; L = M @ T(x, -th / 2 - .04, z1 + .03, rx=-58); ybox(b, -w / 2 - .03, w / 2 + .03, -.02, .02, -h, 0, mat, L, ch=0, grain=0); [ybox(b, -w / 2 - .03, w / 2 + .03, -.035, .035, z - .03, z + .03, BP, L, ch=0, grain=0) for z in (-h + .03, -.03)]; e = L @ V((0, 0, -h + .05)); a = M @ V((x, -th / 2, z0)); b.tube([a[:], e[:]], .016, BP, 5); s.put(b, id + 's', 'window', 'wood', [mbox(L, (0, 0, -h / 2), (w / 2, .025, h / 2))], ghost=True, hp=8)
def kirjasto():
    """Library: a small square house of white stone on a high foot, doors on all four sides, a tower of roofs with a golden spire."""
    s = Set('b_kirjasto'); s.sky = .55; F = .9; HX = 3.1; H = 3.3; b = MB(); B = []
    for k in range(4): M = T(rz=90 * k); a = HX + .9; quad(b, [(-a, -a, -.5), (a, -a, -.5), (a, -a, F), (-a, -a, F)], W, M, cell=1.4); ybox(b, -a - .06, a + .06, -a - .06, -a + .1, F - .16, F + .02, W, M, ch=.02, grain=0); ybox(b, -a - .08, a + .08, -a - .08, -a + .1, -.1, .22, W, M, ch=.02, grain=0); frieze(b, M, -a, a, .30, .36, 'bead', GC, -a - .012); steps(b, -.95, .95, -a - 1.45, 0, 5, .29, F / 5, -.4, CT, W, M, B)
    quad(b, [(-HX - .9, -HX - .9, F), (HX + .9, -HX - .9, F), (HX + .9, HX + .9, F), (-HX - .9, HX + .9, F)], CT, cell=1.6); s.put(b, 'f', 'fixed', 'rock', [box(0, 0, F / 2 - .2, HX + .9, HX + .9, F / 2 + .2), *B]); o = Shell(s, 2 * HX, 2 * HX, .42, 2.1); D = {d: [(0, 1.4, 2.35)] for d in 'seno'}; o.storey(0, F, F + H, W, 'limein', {}, D, 5, core='whitestone' if False else 'brick', make=mpanel)
    for d in 'seno':
        M = o.F[d]; u = o.u(d, 0); cdoor(s, f'd{d}', M, u, 1.4, 2.35, F, .42, (96, 101), GC, GC); b = MB(); [qbox(b, u + sg * (HX - .30) - .28, u + sg * (HX - .30) + .28, -.30, -.18, F, F + H, W, M) for sg in (-1, 1)]; [ybox(b, u - HX - .06, u + HX + .06, -.32, -.17, F + z, F + z + .2, W, M, ch=.02, grain=0) for z in (.0, H - .2)]; frieze(b, M, u - HX + .1, u + HX - .1, F + H - .56, .34, 'scroll', GC, -.225); s.put(b, f'z{d}', 'beam', 'rock', [mbox(M, (u + sg * (HX - .30), -.24, F + H / 2), (.28, .06, H / 2)) for sg in (-1, 1)], hp=600)
    q = MB(); quad(q, [(-HX, HX, F + H), (HX, HX, F + H), (HX, -HX, F + H), (-HX, -HX, F + H)], LQ, cell=1.7); s.put(q, 'k', 'roof', 'wood', [box(0, 0, F + H + .04, HX, HX, .05)], hp=160); pyat(s, 'r', HX, HX, F + H - .08, 4, .62, 1.05, 1.0, RG, sp=3.0, neck=.62); chest_(s, 'k0', 1.9, 1.9, F, 45, 1.2); chest_(s, 'k1', -1.95, 1.9, F, -45, 1.2); lampion(s, 0, 0, F + 2.35, F + H); return s
def aitam(name, L=4.0):
    """4 m of the white wall round the yard, chest high, with coping and buds."""
    s = Set(name); b = MB(); h = L / 2; ybox(b, -h, h, -.17, .17, -.5, 1.02, W, ch=0, grain=0); ybox(b, -h, h, -.23, .23, -.5, .22, W, ch=.02, grain=0); ybox(b, -h, h, -.25, .25, 1.02, 1.14, W, ch=.03, grain=0); [ybox(b, x - .26, x + .26, -.27, .27, -.5, 1.30, W, ch=.02, grain=0) for x in (-h + .26,)]; bud(b, -h + .26, 0, 1.30, .20, .60, W); s.put(b, 'a', 'wall', 'thick', [box(0, 0, .32, h, .19, .83)], hp=900); return s
def b_aita(): return aitam('b_aita')
def b_aita_r():
    """The same wall, broken open by a shell."""
    s = Set('b_aita_r'); q = random.Random(4)
    for i, (x0, x1, f) in enumerate(((-2.0, -.75, lambda x: 1.02 - .62 * max(0, (x + 1.35) / .6) ** 1.2), (.95, 2.0, lambda x: .30 + .72 * min(1, max(0, (x - .95) / .62)) ** .8))):
        b = MB(); n = 5; X = [x0 + (x1 - x0) * k / n for k in range(n + 1)]; T_ = [max(.12, f(x) + (.06 * q.uniform(-1, 1) if 0 < k < n else 0)) for k, x in enumerate(X)]
        for k in range(n): a, e, ta, te = X[k], X[k + 1], T_[k], T_[k + 1]; quad(b, [(a, -.17, -.5), (e, -.17, -.5), (e, -.17, te), (a, -.17, ta)], W); quad(b, [(e, .17, -.5), (a, .17, -.5), (a, .17, ta), (e, .17, te)], W); quad(b, [(a, -.17, ta), (e, -.17, te), (e, .17, te), (a, .17, ta)], BR)
        for x, t, o_ in ((x0, T_[0], -1), (x1, T_[-1], 1)): g = [(x, -.17, -.5), (x, .17, -.5), (x, .17, t), (x, -.17, t)]; quad(b, g if o_ > 0 else g[::-1], BR)
        s.put(b, f'a{i}', 'wall', 'thick', [box((x0 + x1) / 2, 0, .05, (x1 - x0) / 2, .17, .55)], hp=700)
    b = MB(); [b.box((q.uniform(-.9, 1.1), q.uniform(-.75, .75), .04 + .05 * q.random()), (q.uniform(.14, .34), q.uniform(.12, .24), q.uniform(.08, .16)), q.choice((BR, BR, W)), (q.uniform(-14, 14), q.uniform(-14, 14), q.uniform(0, 180)), ch=.01) for _ in range(16)]; s.put(b, 'r', 'fixed', 'rock', [box(0, 0, .05, .9, .5, .06)]); return s
def aitaportti():
    """Gate of the monastery yard: white posts, red doors, two small roofs with golden flames."""
    s = Set('b_aitaportti'); b = MB(); B = []
    for sg in (-1, 1): ybox(b, sg * 1.75 - .34, sg * 1.75 + .34, -.36, .36, -.5, 3.15, W, ch=.03, grain=0); [ybox(b, sg * 1.75 - .42, sg * 1.75 + .42, -.44, .44, z, z + .18, m, ch=.02, grain=0) for z, m in ((2.75, GOLD), (.0, W), (.42, GOLD))]; [frieze(b, T(sg * 1.75, 0, 0, rz=r), -.26, .26, .75, 1.8, 'scroll', GC, -.366) for r in (0, 180)]; B.append(box(sg * 1.75, 0, 1.35, .36, .38, 1.85))
    s.put(b, 'a', 'fixed', 'rock', B); b = MB(); ybox(b, -2.1, 2.1, -.22, .22, 3.10, 3.42, RD, ch=.02, grain=0); [frieze(b, T(rz=r), -2.0, 2.0, 3.12, .28, 'scroll', GC, -.226) for r in (0, 180)]; s.put(b, 'l', 'beam', 'wood', [box(0, 0, 3.26, 2.1, .22, .17)], hp=320); z = tier(s, 'r0', 2.05, .3, 3.40, .72, .62, 1.35, .10, RG, up=.24, neck=.36, hp=90, n=6, m=2, horn=.5); tier(s, 'r1', 1.35, .10, z - .06, .55, .45, .75, .03, RG, up=.18, neck=0, hp=80, n=4, m=2, horn=.42); flame(q := MB(), T(0, 0, z + .42), 1.3, 1.1, GC, .07, 3); s.put(q, 'fl', 'roof', 'wood', [box(0, 0, z + .8, .4, .05, .4)], hp=40)
    for i, sg in enumerate((-1, 1)): b = MB(); L = T(sg * 1.40, 0, .06, rz=-sg * 74) @ T(-sg * .68, 0, 0); [sign(b, DOOR, (0, -.035, 0), 1.34, 2.45, L @ T(0, 0, 1.23, rz=r), RC) for r in (0, 180)]; quad(b, [(-.67, -.035, 2.455), (.67, -.035, 2.455), (.67, .035, 2.455), (-.67, .035, 2.455)], RD, L); [quad(b, [(-.035, 0, 0), (.035, 0, 0), (.035, 0, 2.455), (-.035, 0, 2.455)], RD, L @ T(sx * .67, 0, 0, rz=90 * sx)) for sx in (-1, 1)]; s.put(b, f'd{i}', 'door', 'wood', [mbox(L, (0, 0, 1.23), (.67, .04, 1.23))], hp=90)
    return s
def kaivo_b():
    """Round brick well with a wooden frame, a rope and a bucket."""
    s = Set('b_kaivo'); b = MB(); b.lathe([(1.02, -.3), (1.02, .72), (1.10, .74), (1.10, .86), (.74, .86), (.74, -.2)], BR, 18); b.lathe([(.74, .06), (0, .06)], 'waterd', 14); s.put(b, 'a', 'wall', 'rock', [box(0, 0, .35, 1.02, 1.02, .52)], hp=900); b = MB(); [ybox(b, sg * 1.18 - .08, sg * 1.18 + .08, -.08, .08, -.2, 2.35, TK, ch=.01, grain=2) for sg in (-1, 1)]; b.tube([(-1.35, 0, 2.2), (1.35, 0, 2.2)], .07, TK, 8); b.tube([(0, 0, 2.18), (.02, 0, 1.28)], .015, 'coir_' if False else BD, 5); b.lathe([(0, .98), (.13, .98), (.17, 1.26), (.155, 1.26), (.12, 1.01), (0, 1.0)], BP, 10, T(.02, 0, 0)); s.put(b, 'b', 'panel', 'wood', [box(sg * 1.18, 0, 1.1, .08, .08, 1.25) for sg in (-1, 1)] + [box(0, 0, 2.2, 1.3, .07, .07)], hp=70); return s
def rumpu():
    """Great drum on a stand."""
    s = Set('b_rumpu'); b = MB(); M = T(0, 0, 1.05, ry=90); b.lathe([(.44, -.75), (.54, -.45), (.57, 0), (.54, .45), (.44, .75)], RD, 18, M); [b.lathe([(0, z), (.40, z), (.44, z * .985)][::(1 if z > 0 else -1)], 'clothw', 18, M) for z in (-.76, .76)]; [b.lathe([(r, z - .05), (r + .025, z), (r, z + .05)], GOLD, 18, M) for r, z in ((.47, -.66), (.555, -.28), (.555, .28), (.47, .66))]; [b.prism([(-.62, -.1), (.62, -.1), (.50, .30), (.30, .62), (-.30, .62), (-.50, .30)], .10, TC, T(x, 0, 0)) for x in (-.42, .42)]; s.put(b, 'a', 'panel', 'wood', [box(0, 0, .8, .74, .5, .8)], hp=80); return s
def pyykki_b():
    """Dark red robes drying on a bamboo pole."""
    s = Set('b_kaavut'); b = MB(); [b.tube([(x, 0, -.2), (x, 0, 2.05)], .035, BP, 6) for x in (-1.9, 1.9)]; b.tube([(-2.15, 0, 1.98), (2.15, 0, 2.02)], .03, BP, 6); s.put(b, 'a', 'panel', 'wood', [box(x, 0, 1, .05, .05, 1) for x in (-1.9, 1.9)] + [box(0, 0, 2, 2, .04, .04)], hp=20); b = MB()
    for x0, w, h, sd in ((-1.75, 1.05, 1.35, 1), (-.55, .95, 1.15, 5), (.55, 1.15, 1.4, 9)):
        n, m = 7, 5; v = [(x0 + w * i / n, .035 * math.sin(i * 1.7 + sd) * (j / m) + sg * .035 * (1 - j / m), 2.03 - (h + .05 * math.sin(i * 1.3 + sd)) * j / m) for sg in (-1,) for j in range(m + 1) for i in range(n + 1)]; F = [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(m) for i in range(n)]; [b.add(v, [g[::o] for g in F], [[(v[q][0], v[q][2]) for q in g[::o]] for g in F], 'redcloth', True) for o in (1, -1)]
    s.put(b, 'c', 'window', 'canvas', [box(0, 0, 1.4, 1.75, .04, .6)], ghost=True, hp=6); return s
def kulhot():
    """Low table under a small roof with black bowls: here the monks had their meals."""
    s = Set('b_kulhot'); b = MB(); ybox(b, -1.9, 1.9, -.42, .42, .34, .40, TK, ch=.01, grain=0); [ybox(b, x - .05, x + .05, y - .05, y + .05, -.1, .34, TK, ch=0) for x in (-1.7, 0, 1.7) for y in (-.32, .32)]; q = random.Random(2); [b.lathe([(0, .40), (.09, .405), (.17, .47), (.18, .54), (.14, .60), (.12, .60), (.155, .53), (0, .44)], 'black_b' if i % 3 else 'terrab', 11, T(-1.6 + .54 * i + q.uniform(-.05, .05), q.uniform(-.18, .18), 0)) for i in range(7)]; s.put(b, 'a', 'panel', 'wood', [box(0, 0, .22, 1.9, .42, .22)], hp=40); return s
ALL = [luostari, makuu, kirjasto, b_aita, b_aita_r, aitaportti, kaivo_b, rumpu, pyykki_b, kulhot]
if __name__ == '__main__': main('burmaluostari', ALL)
