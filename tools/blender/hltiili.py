"""Brickworks De Hoop on the river: ring kiln with two vaulted tunnels, tall chimney, drying sheds, stacks of bricks, narrow rails with tip carts, a crane on the quay. Run: pk.sh hltiili hltiili"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlkit import *
K, KD = 'hlkiln', 'hldark'
class Always:
    """A heap that lies there all along, not one that appears when something comes down."""
    def __init__(o, s): o.s = s
    def put(o, b, id, kind, mat, boxes): o.s.put(b, id, 'fixed', 'stone', boxes)
def hl_uuni():
    """The kiln: two tunnels along x, joined at both ends; doors on the long sides; on top the floor of the stokers under a wide tiled roof."""
    s = town('hl_uuni'); X, Y = 18.0, 7.5; xi, yo, yi, xe = 12.6, 5.4, 2.0, 16.0; sp, cr, TOP, dh = 2.1, 3.1, 4.2, 2.08; doors = (-10.4, -5.2, 0, 5.2, 10.4); dw = .72; b = MB(); B = []; nA = 8
    arc = lambda y0, y1, z0, h, n=nA: [((y0 + y1) / 2 - (y1 - y0) / 2 * math.cos(math.pi * i / n), z0 + h * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for sg in (-1, 1):
        y0, y1 = sorted((sg * yi, sg * yo)); A = arc(y0, y1, sp, cr - sp); seg = [-xi, -7.8, -2.6, 2.6, 7.8, xi]
        for a, e in zip(seg, seg[1:]):  # vault, seen from below
            for (p, zp), (q, zq) in zip(A, A[1:]): quad(b, [(a, p, zp), (a, q, zq), (e, q, zq), (e, p, zp)], K, None, cell=1.3)
        # inner faces of the walls, with the doors left open
        for y, w in ((sg * yo, 1), (sg * yi, 0)):
            cuts = [(d - dw, d + dw, dh) for d in doors] if w else [(-.95, .95, dh)]; xs = -xi
            for a, e, h in cuts + [(xi, xi, 0)]:
                f = lambda p, q, z0, z1: [(p, y, z0), (q, y, z0), (q, y, z1), (p, y, z1)]; inward = (w == 1) == (sg > 0)
                if a > xs: v = f(xs, a, 0, sp); quad(b, v if inward else v[::-1], K, None, cell=1.3)
                if h: v = f(a, e, h, sp); quad(b, v if inward else v[::-1], K, None, cell=1.3)
                xs = e
        for d in doors:  # the short way through the thick wall
            for g in (-1, 1): x = d + g * dw; v = [(x, sg * yo, 0), (x, sg * Y, 0), (x, sg * Y, dh), (x, sg * yo, dh)]; quad(b, v if (g > 0) == (sg < 0) else v[::-1], K, None, cell=1.3)
            v = [(d - dw, sg * yo, dh), (d + dw, sg * yo, dh), (d + dw, sg * Y, dh), (d - dw, sg * Y, dh)]; quad(b, v[::-1] if sg > 0 else v, K, None, cell=1.3)
        # outside
        xs = -X; f = lambda p, q, z0, z1: [(p, sg * Y, z0), (q, sg * Y, z0), (q, sg * Y, z1), (p, sg * Y, z1)]
        for d in [*doors, None]:
            a = d - dw if d is not None else X; v = f(xs, a, -.3, dh); quad(b, v if sg < 0 else v[::-1], KD, None, cell=1.6)
            if d is not None: xs = d + dw
        v = f(-X, X, dh, TOP); quad(b, v if sg < 0 else v[::-1], KD, None, cell=1.6)
        for d in doors:  # arch of standing bricks over each door
            for i in range(9): t = -1 + 2 * i / 8; b.box((d + t * .78, sg * (Y + .02), dh + .2 + .13 * (1 - t * t)), (.17, .09, .42), 'hlred', (0, t * 14, 0), ch=.01)
            ybox(b, d - dw - .12, d - dw, sg * (Y + .06) if sg < 0 else sg * Y, sg * Y if sg < 0 else sg * (Y + .06), 0, dh + .02, 'trimstone'); ybox(b, d + dw, d + dw + .12, sg * (Y + .06) if sg < 0 else sg * Y, sg * Y if sg < 0 else sg * (Y + .06), 0, dh + .02, 'trimstone')
        bx = [-X, *[v for d in doors for v in (d - dw, d + dw)], X]; B += [box((a + e) / 2, sg * (Y + yo) / 2, dh / 2 - .15, (e - a) / 2, (Y - yo) / 2, dh / 2 + .15) for a, e in zip(bx[::2], bx[1::2])]; B.append(box(0, sg * (Y + yo) / 2, (dh + TOP) / 2, X, (Y - yo) / 2, (TOP - dh) / 2)); B += [box(0, sg * y, sp + .55, xi, .28, .45) for y in (yo - .2, yi + .2)]
        for x in (-15.6, *[(p + q) / 2 for p, q in zip(doors, doors[1:])], 15.6): o0, o1 = sorted((sg * Y, sg * (Y + .5))); ybox(b, x - .45, x + .45, o0, o1, -.3, 2.9, KD); strut(b, (x, sg * (Y + .52), 2.86), (x, sg * (Y + .02), 3.5), 1.0, .14, KD); B.append(box(x, sg * (Y + .25), 1.4, .45, .26, 1.6))
        for z in (1.0, 2.6, 3.7): ybox(b, -X - .02, X + .02, sg * (Y + .035) if sg < 0 else sg * Y, sg * Y if sg < 0 else sg * (Y + .035), z, z + .09, 'rust') if z > 2.5 else None
    # core with a passage broken through it
    for g in (-1, 1): v = [(g * .95, -yi, 0), (g * .95, yi, 0), (g * .95, yi, dh), (g * .95, -yi, dh)]; quad(b, v if g < 0 else v[::-1], K, None, cell=1.3); B.append(box(g * (xi + .95) / 2, 0, sp / 2 + .5, (xi - .95) / 2, yi, sp / 2 + .5))
    quad(b, [(-.95, yi, dh), (.95, yi, dh), (.95, -yi, dh), (-.95, -yi, dh)], K, None, cell=1.3); B.append(box(0, 0, (dh + cr) / 2, .95, yi, (cr - dh) / 2))
    # end halls
    for sg in (-1, 1):
        A = arc(xi, xe, cr, .6, 6)
        for (p, zp), (q, zq) in zip(A, A[1:]): v = [(sg * p, -yo, zp), (sg * p, yo, zp), (sg * q, yo, zq), (sg * q, -yo, zq)]; quad(b, v if sg > 0 else v[::-1], K, None, cell=1.3)
        v = [(sg * xe, -yo, 0), (sg * xe, yo, 0), (sg * xe, yo, cr), (sg * xe, -yo, cr)]; quad(b, v[::-1] if sg < 0 else v, K, None, cell=1.3) if False else quad(b, v if sg < 0 else v[::-1], K, None, cell=1.3)
        for g in (-1, 1): v = [(sg * xi, g * yo, 0), (sg * xe, g * yo, 0), (sg * xe, g * yo, cr), (sg * xi, g * yo, cr)]; quad(b, v if (sg > 0) == (g > 0) else v[::-1], K, None, cell=1.3); w6 = [(sg * p, g * yo, z) for p, z in A]; w6 = w6 if (sg > 0) == (g > 0) else w6[::-1]; b.add(w6, [tuple(range(7))], [[(q[0], q[2]) for q in w6]], K, False)
        for g in (-1, 1):  # wall over the mouths of the tunnels
            y0, y1 = sorted((g * yi, g * yo)); T_ = arc(y0, y1, sp, cr - sp)
            for (p, zp), (q, zq) in zip(T_, T_[1:]):
                if min(cr - zp, cr - zq) < 0: continue
                v = [(sg * xi, p, zp), (sg * xi, q, zq), (sg * xi, q, cr), (sg * xi, p, cr)]; quad(b, v[::-1] if sg < 0 else v, K, None, cell=1.3)
        v = [(sg * xi, -yi, 0), (sg * xi, yi, 0), (sg * xi, yi, cr), (sg * xi, -yi, cr)]; quad(b, v[::-1] if sg < 0 else v, K, None, cell=1.3); v = [(sg * X, -Y, -.3), (sg * X, Y, -.3), (sg * X, Y, TOP), (sg * X, -Y, TOP)]; quad(b, v[::-1] if sg < 0 else v, KD, None, cell=1.6)
        B.append(box(sg * (xe + X) / 2, 0, TOP / 2 - .15, (X - xe) / 2, Y, TOP / 2 + .15)); [B.append(box(sg * (xi + xe) / 2, g * (yo + Y) / 2, TOP / 2, (xe - xi) / 2, (Y - yo) / 2, TOP / 2)) for g in (-1, 1)]
    quad(b, [(-X, -Y, .03), (X, -Y, .03), (X, Y, .03), (-X, Y, .03)], 'hlpave', None, cell=1.6); quad(b, [(-X, -Y, TOP), (X, -Y, TOP), (X, Y, TOP), (-X, Y, TOP)], 'hlpave', None, cell=1.6); B.append(box(0, 0, (cr + .35 + TOP) / 2, X, Y, (TOP - cr - .35) / 2)); s.put(b, 'uuni', 'fixed', 'rock', B)
    b = MB(); [b.lathe([(.15, TOP), (.15, TOP + .06), (.05, TOP + .1), (0, TOP + .16)], 'iron', 8, M=T(x, y)) for x in np.linspace(-12, 12, 13) for y in (-4.4, -3.0, 3.0, 4.4)]; s.put(b, 'kannet', 'fixed', 'steel', [])  if False else None
    # low wall round the upper floor, with gaps; bricks laid ready on it
    b = MB(); bx = []
    for sg in (-1, 1):
        for a, e in ((-X, -11.5), (-8.5, -2.0), (1.5, 8.0), (11, X)): y0, y1 = sorted((sg * Y, sg * (Y - .3))); ybox(b, a, e, y0, y1, TOP, TOP + .85, KD); ybox(b, a - .04, e + .04, y0 - .05, y1 + .05, TOP + .85, TOP + .95, 'trimstone', ch=.02); bx.append(box((a + e) / 2, (y0 + y1) / 2, TOP + .46, (e - a) / 2, .16, .48))
    x0, x1 = X - .3, X; [(ybox(b, *sorted((sg * x0, sg * x1)), a, e, TOP, TOP + .85, KD), bx.append(box(sg * (x0 + x1) / 2, (a + e) / 2, TOP + .43, .16, (e - a) / 2, .43))) for sg, L in ((-1, ((-Y, .16), (1.72, Y))), (1, ((-Y, -1.72), (-.16, Y)))) for a, e in L]; s.put(b, 'reuna', 'fixed', 'rock', bx)
    # posts and roof
    b = MB(); bx = []; H = TOP + 2.7
    for x in np.linspace(-X + .5, X - .5, 7):
        for y in (-Y + .5, -2.5, 2.5, Y - .5): ybox(b, x - .13, x + .13, y - .13, y + .13, TOP, H, 'hltar', ch=.012); bx.append(box(x, y, (TOP + H) / 2, .13, .13, (H - TOP) / 2)); [strut(b, (x, y, H - .8), (x + g * .75, y, H - .06), .12, .12, 'hltar') for g in (-1, 1)]
    for y in (-Y + .5, -2.5, 2.5, Y - .5): ybox(b, -X + .2, X - .2, y - .12, y + .12, H - .12, H + .06, 'hltar')
    s.put(b, 'tolpat', 'fixed', 'wood', bx); zr = fixedroof(s, 'katto', 2 * X + .4, 2 * Y + .4, H + .06, 27, .7, 'hltile', 'planks', True); b = MB(); [ybox(b, -9, 9, y, y + .02, z, z + .5, 'dark') for y, z in ()]; ybox(b, -9.5, 9.5, -.9, .9, zr - .5, zr + .7, 'hltar'); s.put(b, 'harja', 'fixed', 'wood', [box(0, 0, zr, 9.5, .9, .6)]); C = T(0, 0, zr + .7); fixedroof(s, 'katto2', 19.0, 1.8, zr + .7, 30, .3, 'hltile', 'planks', False)
    # stairs at both ends: west along the end wall, east too
    for sg in (-1, 1): n = 22; run = .28; A = T(sg * (X + .72), -sg * 7.9 + sg * .0, 0, rz=0 if sg > 0 else 180); L = n * run; flight(s, f'st{sg + 1}', A, 1.2, TOP, n, run, 1, 'planks', 'hltar'); ye = -sg * 7.9 + sg * L; b = MB(); a, e = sorted((ye, ye + sg * 1.6)); x_ = sorted((sg * X, sg * (X + 1.35))); ybox(b, *x_, a, e, TOP - .16, TOP, 'planks'); [ybox(b, sg * (X + 1.2) - .1, sg * (X + 1.2) + .1, y - .1, y + .1, 0, TOP - .16, 'hltar') for y in (a + .15, e - .15)]; s.put(b, f'taso{sg + 1}', 'fixed', 'wood', [box(sum(x_) / 2, (a + e) / 2, TOP - .08, .68, .8, .08), *[box(sg * (X + 1.2), y, TOP / 2, .1, .1, TOP / 2) for y in (a + .15, e - .15)]]); rail(s, f'rl{sg + 1}', [(sg * (X + 1.3), ye), (sg * (X + 1.3), ye + sg * 1.55), (sg * (X + .05), ye + sg * 1.55)], TOP, mat='hltar')
    nameb = MB(); hsign(nameb, 'steen', (0, -Y - .56, 3.62), 7.4, .78); ybox(nameb, -3.8, 3.8, -Y - .55, -Y, 3.18, 4.06, 'hlcream'); s.put(nameb, 'nimi', 'panel', 'wood', [box(0, -Y - .3, 3.62, 3.8, .28, .44)], hp=60)
    # coal, barrows of bricks, a wall of green bricks left in one tunnel
    rubble(Always(s), 'hiili', -9, 0, 5, 3.4, .8, ('kohle' if False else 'coal', 'coal'), TOP, 34, 3); rubble(Always(s), 'hiili2', 7, -1, 4, 3, .6, ('coal', 'coal'), TOP, 24, 5); rubble(Always(s), 'tiilet', 1.5, 3.7, 3.0, 2.2, .5, (K, K, 'hlred'), .03, 26, 7)
    for i, (x, y, w) in enumerate(((-9.0, 4.6, 2.4), (6.8, -4.5, 2.0), (-14.6, -4.4, 1.6))): b = MB(); stackb(b, x, y, .03, w, 1.2, 1.45, i); s.put(b, f'pino{i}', 'fixed', 'brick', [box(x, y, .74, w / 2, .6, .72)])
    [(bulb(s, x, y, 2.35 if abs(x) < 12 else 2.7, id=f'l{i}')) for i, (x, y) in enumerate(((-7.8, 3.7), (7.8, 3.7), (-7.8, -3.7), (7.8, -3.7), (-14.3, 0), (14.3, 0)))]; [bulb(s, x, 0, TOP + 2.1, id=f'm{i}') for i, x in enumerate((-10, 0, 10))]; return s
def stackb(b, x, y, z, w, d, h, seed=0, mat=K, M=None):
    """Bricks piled up in courses with gaps; the top is uneven."""
    q = random.Random(seed); n = max(2, round(w / .5)); m = max(3, round(h / .30)); C = (M or I4) @ T(x, y, z)
    for j in range(m):
        z0, z1 = h * j / m, h * (j + 1) / m
        for i in range(n):
            if j == m - 1 and q.random() < .4: continue
            a, e = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n; g = .012; ybox(b, a + g + q.uniform(-.01, .01), e - g, -d / 2 + q.uniform(-.02, .02), d / 2 + q.uniform(-.02, .02), z0, z1 - .004, mat if q.random() < .8 else 'hlred', C)
def hl_piippu():
    """Chimney in one piece, 38 m tall; its middle is 6 m above the ground, so put it there."""
    s = Set('hl_piippu'); b = MB(); G = -6.4; ybox(b, -2.5, 2.5, -2.5, 2.5, G, -2.4, K); ybox(b, -2.62, 2.62, -2.62, 2.62, -2.4, -2.15, 'trimstone', ch=.03); ybox(b, -2.62, 2.62, -2.62, 2.62, G, G + .9, KD); [ybox(b, -.6 if k % 2 == 0 else -2.53, .6 if k % 2 == 0 else -2.47, -2.53 if k % 2 == 0 else -.6, -2.47 if k % 2 == 0 else .6, G + .9, G + 2.6, 'iron') for k in range(2)]
    zs = np.linspace(-2.15, 29.4, 15); R = lambda z: 1.95 - .85 * (z + 2.15) / 31.5; b.lathe([(R(z), z) for z in zs], K, 20); b.lathe([(R(29.4), 29.4), (R(29.4) + .10, 29.5), (R(29.4) + .10, 29.9), (R(29.4) + .24, 30.0), (R(29.4) + .24, 30.6), (R(29.4) + .08, 30.8), (R(29.4) + .08, 31.5), (R(29.4) - .22, 31.5), (R(29.4) - .24, 28.5)], KD, 20); [b.lathe([(R(z) + .03, z), (R(z) + .03, z + .1)], 'rust', 20) for z in np.linspace(1, 28, 10)]
    for k in range(66): z = -1.6 + k * .46; r = R(z); b.tube([(-.2, -r + .02, z), (-.2, -r - .16, z), (.2, -r - .16, z), (.2, -r + .02, z)], .012, 'iron', 4, caps=False)
    s.put(b, 'piippu', 'fixed', 'rock', [box(0, 0, (G - 2.15) / 2, 2.55, 2.55, (-2.15 - G) / 2), *[box(0, 0, (a + e) / 2, R(a) * .9, R(a) * .9, (e - a) / 2) for a, e in zip(zs[::2], zs[2::2])], box(0, 0, 30.4, 1.2, 1.2, 1.0)]); return s
def hl_kuivaus():
    """Drying shed, 24 m long: a low tiled roof on posts, racks full of grey green bricks on both sides, an aisle in the middle."""
    s = town('hl_kuivaus'); L, W, H = 24.0, 7.6, 2.5; n = 8; b = MB(); bx = []; q = random.Random(4)
    for i in range(n + 1):
        x = -L / 2 + L * i / n
        for y in (-W / 2 + .1, -1.15, 1.15, W / 2 - .1): ybox(b, x - .08, x + .08, y - .08, y + .08, 0, H + (1.6 if abs(y) < 2 else 0), 'hltar'); bx.append(box(x, y, H / 2, .08, .08, H / 2))
        ybox(b, x - .07, x + .07, -W / 2, W / 2, H - .16, H, 'hltar')
    s.put(b, 'rungot', 'fixed', 'wood', bx)
    for g in (-1, 1):
        for i in range(n):
            if (g, i) in ((-1, 2), (-1, 5), (1, 1), (1, 4), (1, 6)): continue
            a, e = -L / 2 + L * i / n + .1, -L / 2 + L * (i + 1) / n - .1; b = MB(); y0, y1 = sorted((g * (W / 2 - .25), g * (W / 2 - 1.35))); m = 5
            for j in range(m):
                z = .18 + (H - .5) * j / m; ybox(b, a, e, y0 - .04, y1 + .04, z - .03, z, 'planks')
                if q.random() < .16: continue
                for yy in (y0 + .22, y1 - .22): c0 = a + (q.uniform(.4, 1.6) if q.random() < .25 else .02); ybox(b, c0, e - .02, yy - .11, yy + .11, z, z + (H - .5) / m * .72, 'hlraw')
            s.put(b, f'hylly{g + 1}{i}', 'panel', 'brick', [box((a + e) / 2, (y0 + y1) / 2, H / 2 - .1, (e - a) / 2, .5, H / 2 - .12)], hp=230)
    tile_roof(s, L, W, H, 27, .75, .4, 6, 1, 'hltile', 'planks', 'hltar', 170); b = MB(); [quad(b, [(sg * (L / 2 - .02), -W / 2, H), (sg * (L / 2 - .02), W / 2, H), (sg * (L / 2 - .02), 0, H + W / 2 * .5)][:3] + [(sg * (L / 2 - .02), 0, H + W / 2 * .5)], 'hltar', None, cell=9) for sg in ()]; [(b.add([(sg * (L / 2 - .06), -W / 2, H), (sg * (L / 2 - .06), W / 2, H), (sg * (L / 2 - .06), 0, H + W / 2 * .505)], [(0, 1, 2) if sg > 0 else (2, 1, 0)], [[(0, 0), (W, 0), (W / 2, 2)]], 'hltar', False), b.add([(sg * (L / 2 - .1), -W / 2, H), (sg * (L / 2 - .1), W / 2, H), (sg * (L / 2 - .1), 0, H + W / 2 * .505)], [(2, 1, 0) if sg > 0 else (0, 1, 2)], [[(0, 0), (W, 0), (W / 2, 2)]], 'hltar', False)) for sg in (-1, 1)]; s.put(b, 'paadyt', 'panel', 'wood', [box(sg * (L / 2 - .08), 0, H + .6, .03, W * .3, .5) for sg in (-1, 1)], hp=60); return s
def pile(name, w, d, h, seed):
    s = Set(name); b = MB(); stackb(b, 0, 0, 0, w, d, h, seed); s.put(b, 'pino', 'fixed', 'brick', [box(0, 0, h / 2 - .06, w / 2, d / 2, h / 2 - .03)]); return s
def hl_pino(): return pile('hl_pino', 3.0, 1.25, 1.35, 3)
def hl_pino2(): return pile('hl_pino2', 4.4, 1.3, 2.2, 8)
def hl_pino3(): return pile('hl_pino3', 1.6, 1.2, .95, 5)
def hl_rata():
    """8 m of narrow rail on iron sleepers."""
    s = Set('hl_rata'); b = MB(); [ybox(b, x - .07, x + .07, -.5, .5, .0, .05, 'rust') for x in np.linspace(-3.7, 3.7, 11)]; [ybox(b, -4.0, 4.0, y - .022, y + .022, .05, .12, 'iron') for y in (-.3, .3)]; s.put(b, 'rata', 'fixed', 'steel', [box(0, 0, .03, 4, .4, .04)]); return s
def hl_vaunu():
    """Tip cart on the narrow rails, half full of clay."""
    s = Set('hl_vaunu'); b = MB(); [b.lathe([(.0, -.04), (.2, -.04), (.2, .03), (.24, .03), (.24, .06), (0, .06)], 'iron', 12, M=T(x, y * .3, .34, rx=90 * y)) for x in (-.42, .42) for y in (-1, 1)]; [ybox(b, -.8, .8, y - .04, y + .04, .36, .5, 'rust') for y in (-.24, .24)]; [ybox(b, x - .05, x + .05, -.45, .45, .5, .72, 'rust') for x in (-.62, .62)]; P = [(-.72, 1.32), (-.5, .74), (0, .56), (.5, .74), (.72, 1.32)]; X = .78
    for (a, za), (e, ze) in zip(P, P[1:]): v = [(-X, a, za), (X, a, za), (X, e, ze), (-X, e, ze)]; quad(b, v, 'rust', None, cell=1); quad(b, v[::-1], 'rust', None, cell=1)
    for x in (-X, X): v = [(x, a, z) for a, z in P]; b.add(v, [tuple(range(5))], [[(p[1], p[2]) for p in v]], 'rust', False); b.add(v[::-1], [tuple(range(5))], [[(p[1], p[2]) for p in v[::-1]]], 'rust', False); strut(b, (x, -.74, 1.32), (x, .74, 1.32), .05, .05, 'iron')
    [strut(b, (-X, y, 1.32), (X, y, 1.32), .05, .05, 'iron') for y in (-.73, .73)]; b.loft([[(-.74, -.6, 1.12), (.74, -.6, 1.12), (.74, .6, 1.12), (-.74, .6, 1.12)], [(-.4, -.25, 1.36), (.35, -.3, 1.33), (.4, .25, 1.38), (-.35, .3, 1.34)]], 'earth', True, False); quad(b, [(-.4, -.25, 1.36), (.35, -.3, 1.33), (.4, .25, 1.38), (-.35, .3, 1.34)], 'earth'); s.put(b, 'vaunu', 'fixed', 'steel', [box(0, 0, .72, .8, .62, .6)]); return s
def hl_nosturi():
    """Wooden crane on the quay with an iron hook."""
    s = Set('hl_nosturi'); b = MB(); ybox(b, -1.3, 1.3, -1.3, 1.3, 0, .35, 'granite', ch=.03); ybox(b, -.22, .22, -.22, .22, .35, 5.4, 'hltar', ch=.03); strut(b, (0, .3, 5.0), (0, -5.2, 6.9), .3, .3, 'hltar'); strut(b, (0, -.2, 2.2), (0, -3.1, 6.0), .2, .2, 'hltar'); strut(b, (0, 0, 5.4), (0, -5.0, 6.96), .04, .04, 'iron'); strut(b, (0, .1, 5.2), (0, 2.0, 3.4), .2, .2, 'hltar'); ybox(b, -.7, .7, 1.4, 2.5, 2.7, 3.7, 'granite', ch=.03); b.tube([(0, -5.1, 6.8), (0, -5.1, 3.2)], .02, 'iron', 5); b.tube([(0, -5.1, 3.2), (.12, -5.1, 3.05), (.06, -5.1, 2.9), (-.08, -5.1, 2.95)], .03, 'iron', 6); b.lathe([(.3, -.45), (.3, .45)], 'iron', 12, M=T(0, -.5, 1.4, ry=90)); [b.tube([(g * .5, -.5, 1.4), (g * .5, -.5 + .4, 1.4), (g * .8, -.1, 1.4)], .025, 'iron', 5) for g in (-1, 1)]; s.put(b, 'nosturi', 'fixed', 'wood', [box(0, 0, .18, 1.3, 1.3, .18), box(0, 0, 2.8, .24, .24, 2.6), mbox(along((0, .3, 5.0), (0, -5.2, 6.9)), (2.9, 0, 0), (2.9, .15, .15)), box(0, 1.95, 3.2, .7, .55, .5)]); return s
if __name__ == '__main__': main('hltiili', [hl_uuni, hl_piippu, hl_kuivaus, hl_pino, hl_pino2, hl_pino3, hl_rata, hl_vaunu, hl_nosturi])
