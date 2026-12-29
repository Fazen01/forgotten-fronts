"""Bridges and water works of Veerdam: white lift bridge, brick arch bridge, footbridge over the moat, quay walls, a quay stair, the lock through the dyke, a span of the blown up river bridge. Run: pk.sh hlsilta hlsilta
Height 0 is the street on the quay; the water stands 1.55 m below it, the bed of the canal 2.7 m."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlkit import *
from satama import rope
WET, BED, UP = -1.55, -2.75, .55   # water, bed, height of the bridge heads over the quay
def wallface(b, M, x0, x1, z0, z1, out='hldark', slope=None):
    """Brick face of a quay: dark and green where the water reaches it."""
    t0, t1 = slope or (z1, z1); w = WET + .28
    quad(b, [(x0, 0, z0), (x1, 0, z0), (x1, 0, w), (x0, 0, w)], 'hlwet', M, cell=1.6); quad(b, [(x0, 0, w), (x1, 0, w), (x1, 0, t1), (x0, 0, t0)], out, M, cell=1.6)
def capstones(b, M, x0, x1, y0, y1, z, n, seed=0, h=.16, mat='trimstone'):
    q = random.Random(seed); L = (x1 - x0) / n
    for i in range(n): ybox(b, x0 + L * i + .008, x0 + L * (i + 1) - .008, y0 + q.uniform(-.008, .008), y1, z - h, z + q.uniform(-.006, .006), mat, M, ch=.018)
def ring(b, x, z, M): b.tube([(x + math.cos(t) * .11, -.05, z + math.sin(t) * .11) for t in np.linspace(0, 6.283, 13)], .016, 'iron', 5, M=M); b.tube([(x, .02, z + .11), (x, -.07, z + .11)], .022, 'iron', 6, M=M)
def fender(b, x, M): b.box((x, -.09, (BED + .1) / 2), (.2, .18, -BED + .1), 'hltar', grain=2, ch=.02, M=M)
def bollard(b, x, y, M=None): b.lathe([(0, .02), (.15, .02), (.13, .12), (.11, .42), (.17, .48), (.17, .56), (.1, .62), (0, .63)], 'iron', 12, M=(M or I4) @ T(x, y))
def quay(name, L, seed, extra=True):
    """Straight quay wall. y = 0 is the face over the water, the stone reaches 1.2 m back."""
    s = Set(name); b = MB(); n = round(L / 1.33); wallface(b, None, -L / 2, L / 2, BED - .5, -.12); capstones(b, None, -L / 2, L / 2, -.06, .55, .03, n, seed); quad(b, [(-L / 2, .53, .012), (L / 2, .53, .012), (L / 2, 1.25, .012), (-L / 2, 1.25, .012)], 'granite', cell=1.2)
    for x, sg in ((-L / 2, -1), (L / 2, 1)): f = [(x, 0, BED - .5), (x, 1.25, BED - .5), (x, 1.25, .0), (x, 0, .0)]; quad(b, f if sg > 0 else f[::-1], 'hldark', cell=1.6)
    if extra: q = random.Random(seed); [ring(b, x, -.5, None) for x in (-L * .28, L * .22)]; [fender(b, x, None) for x in (-L * .42, L * .06, L * .44)]; bollard(b, q.uniform(-1, 1), .38)
    s.put(b, 'muuri', 'fixed', 'rock', [box(0, .62, (BED - .5) / 2, L / 2, .63, -(BED - .5) / 2)] + ([box(0, .38, .3, .14, .14, .3)] if False else [])); return s
def hl_laituri(): return quay('hl_laituri', 8.0, 3)
def hl_laituri_b(): return quay('hl_laituri_b', 4.0, 9, False)
def hl_porras():
    """Quay with a stair that runs down along the wall into the water. The stair takes 1 m, the wall behind it stands back."""
    s = Set('hl_porras'); L = 8.0; b = MB(); B = []; n = 15; run = .31; rise = -(BED + .15) / n; x0 = -2.9; Y = 1.02
    wallface(b, T(0, Y), -L / 2, L / 2, BED - .5, -.12); capstones(b, None, -L / 2, L / 2, Y - .06, Y + .55, .03, 6, 4); quad(b, [(-L / 2, Y + .53, .012), (L / 2, Y + .53, .012), (L / 2, Y + 1.25, .012), (-L / 2, Y + 1.25, .012)], 'granite', cell=1.2); B.append(box(0, Y + .62, (BED - .5) / 2, L / 2, .63, -(BED - .5) / 2))
    ybox(b, -L / 2, x0, 0, Y, BED - .5, .0, 'hldark'); capstones(b, None, -L / 2, x0, -.05, Y, .03, 1, 7); B.append(box((-L / 2 + x0) / 2, Y / 2, (BED - .5) / 2, (x0 + L / 2) / 2, Y / 2, -(BED - .5) / 2))
    for i in range(n):  # treads of stone on a brick body
        z = -rise * (i + 1); a, e = x0 + run * i, x0 + run * (i + 1); ybox(b, a, e + .03, -.04, Y, z - .16, z, 'trimstone' if z > WET + .2 else 'greyrock' if False else 'granite', ch=.012); f = [(a, 0, BED - .5), (e, 0, BED - .5), (e, 0, z - .1), (a, 0, z - .1)]; quad(b, f, 'hldark' if z > WET + .3 else 'hlwet', cell=1.6); B.append(box((a + e) / 2, Y / 2, (z + BED - .5) / 2, run / 2, Y / 2, (z - BED + .5) / 2))
    xe = x0 + run * n; ybox(b, xe, L / 2, -.02, Y, BED - .5, BED + .06, 'granite'); B.append(box((xe + L / 2) / 2, Y / 2, BED - .22, (L / 2 - xe) / 2, Y / 2, .28)); ybox(b, L / 2 - .9, L / 2, 0, Y, BED - .5, .0, 'hldark'); capstones(b, None, L / 2 - .9, L / 2, -.05, Y, .03, 1, 8); B.append(box(L / 2 - .45, Y / 2, (BED - .5) / 2, .45, Y / 2, -(BED - .5) / 2)); [ring(b, x, -.6, T(0, Y)) for x in (1.2, 2.6)]; s.put(b, 'muuri', 'fixed', 'rock', B)
    b = MB(); p0, p1 = (x0 - .1, -.10, .02), (xe - .15, -.10, -rise * n + .16); strut(b, p0, p1, .2, .52, 'trimstone'); ln = math.dist(p0, p1); s.put(b, 'reuna', 'fixed', 'rock', [mbox(along(p0, p1), (ln / 2, 0, 0), (ln / 2, .1, .26))])  # a low stone cheek, so that nobody falls off the open side
    b = MB(); [b.tube([(x, Y - .08, z), (x, Y - .08, z + .9)], .018, 'iron', 6) for x, z in ((x0 + .1, 0), (x0 + 2.3, -rise * 8), (x0 + 4.4, -rise * 14.5))]; b.tube([(x0 + .1, Y - .08, .9), (x0 + 4.4, Y - .08, .9 - rise * 14.5)], .024, 'iron', 7); s.put(b, 'kaide', 'panel', 'steel', [box(x0 + 2.2, Y - .08, -.6, 2.2, .02, .06)], ghost=True, hp=30); return s
def hl_paatymuuri():
    """Brick block that closes a wall where the canal turns or ends."""
    s = Set('hl_paatymuuri'); b = MB(); ybox(b, -.7, .7, -.7, .7, BED - .5, .02, 'hldark'); ybox(b, -.78, .78, -.78, .78, -.12, .06, 'trimstone', ch=.02); bollard(b, 0, 0, T(0, 0, .04)); s.put(b, 'muuri', 'fixed', 'rock', [box(0, 0, (BED - .5) / 2, .75, .75, -(BED - .5) / 2 + .03), box(0, 0, .35, .15, .15, .3)]); return s
def abut(b, B, W, x0, x1, out='hldark', top=UP):
    """Bridge heads on both banks."""
    for sg in (-1, 1): a, e = sorted((sg * x0, sg * x1)); ybox(b, a, e, -W / 2, W / 2, BED - .5, top - .06, out); ybox(b, a - .05, e + .05, -W / 2 - .06, W / 2 + .06, top - .22, top - .06, 'trimstone', ch=.015); B.append(box((a + e) / 2, 0, (BED - .5 + top - .06) / 2, (e - a) / 2, W / 2, (top - .06 - BED + .5) / 2))
def hl_nostosilta():
    """White lift bridge: one leaf, a gate of beams, and the long balance on top of it that holds the leaf by chains."""
    s = Set('hl_nostosilta'); W = 5.4; b = MB(); B = []; abut(b, B, W + .5, 5.9, 7.9); px = -4.0
    ybox(b, px - .75, px + .75, -W / 2 - .5, W / 2 + .5, BED - .5, UP - .42, 'hldark'); ybox(b, px - .75 - .004, px + .754, -W / 2 - .504, W / 2 + .504, BED - .5, WET + .25, 'hlwet'); ybox(b, px - .82, px + .82, -W / 2 - .57, W / 2 + .57, UP - .5, UP - .34, 'trimstone', ch=.02); B.append(box(px, 0, (BED - .5 + UP - .4) / 2, .75, W / 2 + .5, (UP - .4 - BED + .5) / 2)); s.put(b, 'pilari', 'fixed', 'rock', B)
    b = MB(); bx = []; q = random.Random(4)  # deck: beams along, planks across
    for y in np.linspace(-W / 2 + .3, W / 2 - .3, 5): ybox(b, -6.6, 6.6, y - .11, y + .11, UP - .36, UP - .08, 'hltar', ch=.01)
    n = 58
    for i in range(n): x = -6.5 + 13.0 * (i + .5) / n; b.box((x, q.uniform(-.02, .02), UP - .035 + q.uniform(-.004, .004)), (13.0 / n - .014, W + .1, .07), 'planks', grain=1)
    for sg in (-1, 1): ybox(b, -6.5, 6.5, sg * (W / 2 - .02) - .1, sg * (W / 2 - .02) + .1, UP, UP + .16, 'hlcream', ch=.02); ybox(b, -6.5, 6.5, sg * (W / 2 + .06) - .03, sg * (W / 2 + .06) + .03, UP - .36, UP + .02, 'hlcream')
    ybox(b, -7.5, -6.45, -W / 2, W / 2, UP - .3, UP - .0, 'granite'); ybox(b, 6.45, 7.5, -W / 2, W / 2, UP - .3, UP - .0, 'granite'); bx = [box(0, 0, UP - .15, 7.5, W / 2 + .05, .15)]; s.put(b, 'kansi', 'fixed', 'wood', bx)
    b = MB(); bx = []; H = 6.1  # gate
    for sg in (-1, 1):
        y = sg * (W / 2 + .28); b.box((px, y, (UP - .4 + H) / 2), (.42, .40, H - UP + .4), 'hlcream', grain=2, ch=.03, M=None); bx.append(box(px, y, (UP - .4 + H) / 2, .21, .2, (H - UP + .4) / 2)); strut(b, (px - 1.9, y, UP + .02), (px - .1, y, UP + 3.0), .2, .2, 'hlcream'); ybox(b, px - 2.1, px + .3, y - .16, y + .16, UP - .36, UP + .04, 'hlcream', ch=.02); strut(b, (px, y - sg * .1, H - 1.35), (px, y - sg * 1.45, H - .2), .2, .2, 'hlcream')
    ybox(b, px - .24, px + .24, -W / 2 - .75, W / 2 + .75, H - .42, H, 'hlcream', ch=.03); ybox(b, px - .16, px + .16, -W / 2, W / 2, H - .98, H - .72, 'hlcream', ch=.02); ybox(b, px - .28, px + .28, -W / 2 - .8, W / 2 + .8, H, H + .06, 'tinblack'); bx.append(box(px, 0, H - .2, .24, W / 2 + .7, .2)); s.put(b, 'portti', 'fixed', 'wood', bx)
    b = MB(); an = 7.0; A = T(px, 0, H + .32) @ T(ry=-an); bx = []  # balance
    for sg in (-1, 1): y = sg * (W / 2 + .1); b.box((-.6, y, 0), (11.4, .34, .42), 'hlcream', grain=0, ch=.03, M=A); bx.append(mbox(A, (-.6, y, 0), (5.7, .17, .21))); b.lathe([(.3, -.2), (.3, .2)], 'iron', 12, M=A @ T(0, y, -.1, rx=90))
    for x in (4.6, 1.8, -2.4): ybox(b, x - .13, x + .13, -W / 2, W / 2, -.15, .15, 'hlcream', A, ch=.02)
    ybox(b, -6.1, -4.5, -W / 2 + .2, W / 2 - .2, -.45, .4, 'hlcream', A, ch=.03); [ybox(b, -6.13 + .55 * k, -6.05 + .55 * k, -W / 2 + .16, W / 2 - .16, -.49, .44, 'iron', A) for k in (.4, 1.4, 2.4)]; bx.append(mbox(A, (-5.3, 0, 0), (.8, W / 2 - .2, .45))); [strut(b, (-2.4, -sg * W / 2, .0), (1.8, sg * W / 2, .0), .14, .1, 'hlcream', A) for sg in (-1, 1)]; s.put(b, 'balanssi', 'fixed', 'wood', bx)
    b = MB(); bx = []
    for sg in (-1, 1):
        y = sg * (W / 2 + .1); p = A @ V((5.0, y, -.2)); L = p.z - UP - .1; k = max(1, round(L / .16)); x_ = p.x
        for i in range(k): z = UP + .1 + L * (i + .5) / k; M_ = T(x_, y, z, rz=0 if i % 2 else 90); b.box((0, 0, 0), (.075, .022, L / k + .03), 'iron', M=M_)
        ybox(b, x_ - .14, x_ + .14, y - .1, y + .1, UP - .1, UP + .14, 'iron'); bx.append(box(x_, y, UP + L / 2, .04, .04, L / 2))
    s.put(b, 'ketjut', 'panel', 'steel', bx, ghost=True, hp=70)
    for sg in (-1, 1):  # railings
        for k in range(4):
            a, e = -6.4 + 3.2 * k, -6.4 + 3.2 * (k + 1); b = MB(); y = sg * (W / 2 - .02); [b.box((x, y, UP + .6), (.1, .1, 1.0), 'hlcream', grain=2, ch=.01) for x in ((a + .05, e - .05) if k == 3 else (a + .05,))]; [b.box(((a + e) / 2, y, UP + h), (e - a, .07, t), 'hlcream', grain=0, ch=.01) for h, t in ((1.08, .09), (.62, .06))]; strut(b, (a + .1, y, UP + .2), (e, y, UP + .62), .05, .05, 'hlcream'); s.put(b, f'kaide{sg + 1}{k}', 'panel', 'wood', [box((a + e) / 2, y, UP + .58, (e - a) / 2, .04, .52)], hp=34)
    return s
def hl_kaarisilta():
    """Brick bridge with one flat arch; the road goes up and down over it."""
    s = Set('hl_kaarisilta'); W = 5.6; b = MB(); B = []; X = 7.9; top = lambda x: UP + 1.02 * (.5 + .5 * math.cos(math.pi * x / X)); R = 5.4; hz = 2.35; arch = lambda x: WET - .35 + hz * math.sqrt(max(0, 1 - (x / R) ** 2)); n = 16; abutx = 5.4
    xs = [-X, -6.6] + [-R * math.cos(math.pi * i / n) for i in range(n + 1)] + [6.6, X]
    for a, e in zip(xs, xs[1:]):
        inn = a >= -R - .01 and e <= R + .01; za, ze = (arch(a), arch(e)) if inn else (BED - .5, BED - .5)
        for sg in (-1, 1): v = [(a, sg * W / 2, za), (e, sg * W / 2, ze), (e, sg * W / 2, top(e)), (a, sg * W / 2, top(a))]; quad(b, v if sg < 0 else v[::-1], 'hlred', None, cell=1.4)
        if inn: v = [(a, W / 2, za), (e, W / 2, ze), (e, -W / 2, ze), (a, -W / 2, za)]; quad(b, v[::-1], 'hldark', None, cell=1.4); m = (za + ze) / 2; t = (top(a) + top(e)) / 2; B.append(box((a + e) / 2, 0, (m + t) / 2, (e - a) / 2 + .01, W / 2, (t - m) / 2))
        else: B.append(box((a + e) / 2, 0, (BED - .5 + top((a + e) / 2)) / 2, (e - a) / 2, W / 2, (top((a + e) / 2) - BED + .5) / 2))
        quad(b, [(a, -W / 2 + .4, top(a) + .02), (e, -W / 2 + .4, top(e) + .02), (e, W / 2 - .4, top(e) + .02), (a, W / 2 - .4, top(a) + .02)], 'pavew' if False else 'hlpave', None, [(a, -W / 2), (e, -W / 2), (e, W / 2), (a, W / 2)], 9)
    for sg in (-1, 1):  # inside of the piers, ring of white stones
        v = [(sg * R, -W / 2, BED - .5), (sg * R, W / 2, BED - .5), (sg * R, W / 2, WET - .35), (sg * R, -W / 2, WET - .35)]; quad(b, v[::-1] if sg > 0 else v, 'hlwet', None, cell=1.6)
        for i in range(15): t = math.pi * (i + .5) / 15; x, z = -R * math.cos(t), WET - .35 + hz * math.sin(t); d = math.degrees(math.atan2(math.sin(t) * R, math.cos(t) * -hz)); z > WET - .1 and b.box((x * 1.03, sg * (W / 2 + .015), z + .14), (.40 if i % 2 else .52, .07, .3), 'trimstone' if i % 2 == 0 else 'hlred', (0, 90 - d if False else -math.degrees(math.atan2(-hz * x / R / R, math.sqrt(max(.02, 1 - (x / R) ** 2)))), 0), ch=.01)
    s.put(b, 'kaari', 'fixed', 'rock', B)
    m = 8
    for sg in (-1, 1):
        b = MB(); bx = []
        for i in range(m): a, e = -X + 2 * X * i / m, -X + 2 * X * (i + 1) / m; y0, y1 = sorted((sg * (W / 2 + .02), sg * (W / 2 - .38))); v = [(a, y0, top(a) - .1), (e, y0, top(e) - .1), (e, y0, top(e) + .86), (a, y0, top(a) + .86)]; quad(b, v, 'hlred', None, cell=1.4); quad(b, [(p[0], y1, p[2]) for p in v[::-1]], 'hlred', None, cell=1.4); L = math.dist((a, top(a)), (e, top(e))); an = math.degrees(math.atan2(top(e) - top(a), e - a)); b.box(((a + e) / 2, sg * (W / 2 - .18), (top(a) + top(e)) / 2 + .92), (L + .01, .56, .15), 'trimstone', (0, -an, 0), ch=.02); bx.append(box((a + e) / 2, sg * (W / 2 - .18), (top(a) + top(e)) / 2 + .42, (e - a) / 2, .2, .55))
        for x in (-X, X): ybox(b, x - .3, x + .3, sg * (W / 2 - .18) - .32, sg * (W / 2 - .18) + .32, top(X) - .6, top(X) + 1.2, 'hlred'); ybox(b, x - .36, x + .36, sg * (W / 2 - .18) - .38, sg * (W / 2 - .18) + .38, top(X) + 1.18, top(X) + 1.32, 'trimstone', ch=.02); b.sphere((x, sg * (W / 2 - .18), top(X) + 1.52), .22, 'trimstone', 10, 8); bx.append(box(x, sg * (W / 2 - .18), top(X) + .5, .3, .32, .85))
        s.put(b, f'rinta{sg + 1}', 'fixed', 'rock', bx)
    return s
def hl_pikkusilta():
    """Plank bridge over the moat, 10 m long, 3 m wide."""
    s = Set('hl_pikkusilta'); b = MB(); B = []; q = random.Random(8)
    for x in (-2.6, 2.6): [b.tube([(x, y, -3.2), (x, y, -.3)], .13, 'hltar', 8) for y in (-1.3, 1.3)]; ybox(b, x - .12, x + .12, -1.7, 1.7, -.42, -.2, 'hltar', ch=.01); B += [box(x, y, -1.7, .13, .13, 1.4) for y in (-1.3, 1.3)]; strut(b, (x, -1.3, -1.8), (x, 1.3, -.5), .1, .1, 'hltar')
    for y in (-1.2, 0, 1.2): ybox(b, -5.1, 5.1, y - .1, y + .1, -.22, -.04, 'hltar')
    [b.box((-5.0 + 10 * (i + .5) / 44, q.uniform(-.03, .03), .0), (10 / 44 - .014, 3.1, .06), 'planks', grain=1) for i in range(44)]; B.append(box(0, 0, -.06, 5.1, 1.55, .09)); s.put(b, 'kansi', 'fixed', 'wood', B)
    for sg in (-1, 1):
        for k in range(3): a, e = -5 + 10 * k / 3, -5 + 10 * (k + 1) / 3; b = MB(); y = sg * 1.48; [b.box((x, y, .5), (.1, .1, 1.05), 'hlcream', grain=2, ch=.01) for x in ((a + .05, e - .05) if k == 2 else (a + .05,))]; [b.box(((a + e) / 2, y, h), (e - a, .06, .08), 'hlcream', grain=0) for h in (.98, .5)]; s.put(b, f'kaide{sg + 1}{k}', 'panel', 'wood', [box((a + e) / 2, y, .5, (e - a) / 2, .04, .5)], hp=30)
    return s
# lock through the dyke: 0 = street level of the town (1.2 m over the fields); y runs from the town (-) to the river (+)
def hl_sulku():
    """Two long brick walls through the dyke, 6.4 m apart, gates of tarred wood that stand open, and the bridge of the dyke road over them."""
    s = Set('hl_sulku'); C = 4.0; P = [(-19.0, .0), (-9.5, C), (9.5, C), (20.0, -.45)]; top = lambda y: next(p[1] + (q[1] - p[1]) * (y - p[0]) / (q[0] - p[0]) for p, q in zip(P, P[1:]) if p[0] - 1e-6 <= y <= q[0] + 1e-6); X = 3.2
    for sg in (-1, 1):
        b = MB(); B = []; ys = list(np.linspace(-19, 20, 27)); x0, x1 = sg * X, sg * (X + 1.35)
        for a, e in zip(ys, ys[1:]):
            m = (a + e) / 2; f = lambda x, z0, z1, z2, z3: [(x, a, z0), (x, e, z1), (x, e, z2), (x, a, z3)]; w = WET + .28
            for x, flip in ((x0, sg > 0), (x1, sg < 0)): v = f(x, w, w, top(e), top(a)); quad(b, v[::-1] if flip else v, 'hlred', None, cell=1.6); v = f(x, BED - .5, BED - .5, w, w); x == x0 and quad(b, v[::-1] if flip else v, 'hlwet', None, cell=1.6)
            L = math.dist((a, top(a)), (e, top(e))); an = math.degrees(math.atan2(top(e) - top(a), e - a)); b.box(((x0 + x1) / 2, m, (top(a) + top(e)) / 2 + .02), (1.5, L - .015, .18), 'trimstone', (an, 0, 0), ch=.02); B.append(box((x0 + x1) / 2, m, (BED - .5 + min(top(a), top(e))) / 2, .68, (e - a) / 2, (min(top(a), top(e)) - BED + .5) / 2)); lo, hi = sorted((top(a), top(e))); hi - lo > .02 and B.append(mbox(T((x0 + x1) / 2, m, (lo + hi) / 2 - .04, rx=an), (0, 0, 0), (.68, L / 2, .12)))
        for y, sy in ((-19, -1), (20, 1)): v = [(x0, y, BED - .5), (x1, y, BED - .5), (x1, y, top(y)), (x0, y, top(y))]; quad(b, v if (sg > 0) == (sy < 0) else v[::-1], 'hlred', None, cell=1.6); ybox(b, min(x0, x1) - .12, max(x0, x1) + .12, y - .5, y + .5, BED - .5, top(y) + .1, 'hlred'); ybox(b, min(x0, x1) - .2, max(x0, x1) + .2, y - .58, y + .58, top(y) + .02, top(y) + .2, 'trimstone', ch=.02); B.append(box((x0 + x1) / 2, y, (BED - .5 + top(y) + .1) / 2, .8, .5, (top(y) + .1 - BED + .5) / 2))
        [ybox(b, *sorted((x0 - sg * .04, x0 + sg * .06)), y - .3, y + .3, BED - .5, C - .4, 'trimstone', ch=.02) for y in (-7.5, 7.5)]; s.put(b, f'seina{sg + 1}', 'fixed', 'rock', B)
        for k, y in enumerate((-7.2, 7.8)):  # gates, folded back against the wall
            b = MB(); x = sg * (X - .26); L = 3.5; H = (BED + .3, 2.5); y0, y1 = y - L if k == 0 else y - L, y; n = 11; [ybox(b, x - .05, x + .05, y0 + L * i / n + .006, y0 + L * (i + 1) / n - .006, *H, 'hltar') for i in range(n)]; [ybox(b, *sorted((x - sg * .05, x - sg * .19)), y0, y1, z, z + .24, 'hltar', ch=.015) for z in np.linspace(H[0] + .1, H[1] - .24, 6)]; [ybox(b, x - .13, x + .13, yy - .14, yy + .14, H[0], H[1] + .3, 'hltar', ch=.02) for yy in (y0 + .14, y1 - .14)]; strut(b, (x - sg * .13, y0 + .2, H[1] - .3), (x - sg * .13, y1 - .2, H[0] + .4), .16, .1, 'hltar'); [ybox(b, *sorted((x - sg * .2, x - sg * .215)), y1 - .9, y1, z + .06, z + .18, 'iron') for z in np.linspace(H[0] + .1, H[1] - .24, 6)[1::2]]; s.put(b, f'portti{sg + 1}{k}', 'fixed', 'wood', [box(x, (y0 + y1) / 2, sum(H) / 2, .15, L / 2, (H[1] - H[0]) / 2)])
    b = MB(); W = 7.2  # bridge of the dyke road
    for y in np.linspace(-W / 2 + .3, W / 2 - .3, 5): ybox(b, -X - 1.2, X + 1.2, y - .1, y + .1, C - .52, C - .14, 'iron'); [ybox(b, -X - 1.2, X + 1.2, y - .2, y + .2, z, z + .03, 'iron') for z in (C - .54, C - .16)]
    q = random.Random(3); n = 38; [b.box((-X - 1.3 + (2 * X + 2.6) * (i + .5) / n, 0, C - .05), ((2 * X + 2.6) / n - .012, W, .1), 'planks', grain=1) for i in range(n)]; s.put(b, 'silta', 'fixed', 'wood', [box(0, 0, C - .27, X + 1.3, W / 2, .27)])
    for sg in (-1, 1):
        for k in range(3): a, e = -4.6 + 9.2 * k / 3, -4.6 + 9.2 * (k + 1) / 3; b = MB(); y = sg * (W / 2 - .06); [b.tube([(x, y, C), (x, y, C + 1.0)], .03, 'iron', 7) for x in ((a, e) if k == 2 else (a,))]; [b.tube([(a, y, C + h), (e, y, C + h)], .022, 'iron', 6) for h in (.97, .5)]; s.put(b, f'kaide{sg + 1}{k}', 'panel', 'steel', [box((a + e) / 2, y, C + .5, (e - a) / 2, .03, .5)], hp=60)
    # winches beside the gates
    b = MB(); bx = []
    for sg in (-1, 1):
        for y in (-8.6, 8.8): x = sg * (X + .7); z = top(y); b.lathe([(.16, 0), (.12, .1), (.1, .9), (.14, .95), (0, .98)], 'iron', 10, M=T(x, y, z)); b.tube([(x + math.cos(t) * .42, y, z + .85 + math.sin(t) * .42) for t in np.linspace(0, 6.283, 17)], .022, 'iron', 6); [b.tube([(x, y, z + .85), (x + math.cos(t) * .42, y, z + .85 + math.sin(t) * .42)], .014, 'iron', 5) for t in (0, 1.57, 3.14, 4.71)]; bx.append(box(x, y, z + .6, .2, .12, .6))
    s.put(b, 'vintturit', 'fixed', 'steel', bx); return s
def bar_(p, q, w=.07, d=.08): L = math.dist(p, q) / 2; return mbox(along(p, q), (L, 0, 0), (L, w, d))
def hl_terassilta():
    """One span of the road bridge over the river, 48 m: two trusses with a bent top, cross beams, a broken road between them."""
    s = Set('hl_terassilta'); L = 24.0; W = 3.6; n = 10; h = lambda x: 2.6 + 4.6 * (1 - (x / L) ** 2); xs = [-L + 2 * L * i / n for i in range(n + 1)]; m = 'rust'; b = MB(); B = []
    for sg in (-1, 1):
        y = sg * W; ybox(b, -L, L, y - .16, y + .16, -.5, -.1, m); ybox(b, -L, L, y - .24, y + .24, -.12, -.06, m)
        for i, (a, e) in enumerate(zip(xs, xs[1:])): strut(b, (a, y, h(a)), (e, y, h(e)), .38, .34, m); strut(b, (a, y, -.3), (a, y, h(a)), .2, .24, m); (strut(b, (a, y, -.2), (e, y, h(e)), .12, .16, m) if i < n / 2 else strut(b, (a, y, h(a)), (e, y, -.2), .12, .16, m)); B += [box(a, y, h(a) / 2 - .15, .1, .12, h(a) / 2 + .15), bar_((a, y, -.2), (e, y, h(e))) if i < n / 2 else bar_((a, y, h(a)), (e, y, -.2))]
        strut(b, (L, y, -.3), (L, y, h(L)), .2, .24, m); B += [box(L, y, h(L) / 2 - .15, .1, .12, h(L) / 2 + .15), box(0, y, -.3, L, .2, .22)]; B += [mbox(along((a, y, h(a)), (e, y, h(e))), (math.dist((a, h(a)), (e, h(e))) / 2, 0, 0), (math.dist((a, h(a)), (e, h(e))) / 2, .17, .19)) for a, e in zip(xs, xs[1:])] if True else []
    [strut(b, (x, -W, h(x)), (x, W, h(x)), .18, .2, m) for x in xs[2:-2]]; [strut(b, (a, -W * sg, h(a)), (e, W * sg, h(e)), .08, .1, m) for a, e in zip(xs[2:-2], xs[3:-2]) for sg in (-1, 1)]; [ybox(b, x - .12, x + .12, -W, W, -.62, -.2, m) for x in np.linspace(-L + .2, L - .2, 21)]; s.put(b, 'ristikko', 'fixed', 'steel', B)
    b = MB(); q = random.Random(2); [ybox(b, -L + .8 * i + .01, -L + .8 * (i + 1) - .01, -W + .3 + (q.uniform(0, 2.4) if 34 < i < 44 else 0), W - .3 - (q.uniform(0, 2.4) if 34 < i < 44 else 0), -.2, -.1, 'planks') for i in range(60) if not (36 < i < 42 and q.random() < .7)]; s.put(b, 'tie', 'fixed', 'wood', [box(-2.4, 0, -.15, 21.6, W - .2, .06)]); return s
def hl_pilari():
    """Pier of the river bridge: grey stone with a pointed front on both sides, 9 m high; 0 = its top."""
    s = Set('hl_pilari'); b = MB(); P = [(-1.5, -4.6), (0, -6.2), (1.5, -4.6), (1.5, 4.6), (0, 6.2), (-1.5, 4.6)]; n = len(P); lay = [(1.12, -9.5, -7.2, 'hlwet'), (1.06, -7.2, -.6, 'granite'), (1.18, -.6, 0, 'trimstone')]
    for k, z0, z1, m in lay: [quad(b, [(P[i][0] * k, P[i][1] * k, z0), (P[(i + 1) % n][0] * k, P[(i + 1) % n][1] * k, z0), (P[(i + 1) % n][0] * k, P[(i + 1) % n][1] * k, z1), (P[i][0] * k, P[i][1] * k, z1)], m, cell=1.6) for i in range(n)]; b.add([(x * k, y * k, z1) for x, y in P], [tuple(range(n))], [[(x, y) for x, y in P]], m if m != 'hlwet' else 'granite', False)
    b.add([(x * 1.18, y * 1.18, -.6) for x, y in P[::-1]], [tuple(range(n))], [[(x, y) for x, y in P[::-1]]], 'trimstone', False); s.put(b, 'pilari', 'fixed', 'rock', [box(0, 0, -4.7, 1.65, 5.2, 4.7)]); return s
if __name__ == '__main__': main('hlsilta', [hl_pilari, hl_laituri, hl_laituri_b, hl_porras, hl_paatymuuri, hl_nostosilta, hl_kaarisilta, hl_pikkusilta, hl_sulku, hl_terassilta])
