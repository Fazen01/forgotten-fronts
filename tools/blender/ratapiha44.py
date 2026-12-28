"""A railway depot, July 1944: light goods wagons that stand in long rows, dead locomotives, an armoured train, a turntable and the round engine shed behind it.
Everything on rails runs along x; the ground is z = 0, the top of the rails RT. The bays of the shed point outward along +y.
Run: FF_SUMMER=1 python3 tools/blender/ratapiha44.py   then faces.py -- ratapiha44_s and apart.py ratapiha44_s"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from teras import *
from rail44 import RT, G2
F = 1.22  # floor of a goods wagon
# ------------------------------------------------------------------ rolling stock
def wheel(b, x, r=.48, y=.76, mat='iron', seg=12):
    for sy in (-1, 1): b.lathe([(0, .04), (r, .04), (r + .03, -.07), (0, -.07)], mat, seg, M=T(x, sy * y, RT + r, rx=90 * -sy))
    b.tube([(x, -y, RT + r), (x, y, RT + r)], .06, 'iron', 5, caps=False)
def frame(b, L, ax, f=F, W=2.7, mat='iron'):
    [b.box((0, sy * 1.08, f - .2), (L, .1, .26), mat) for sy in (-1, 1)]; [b.box((sx * (L / 2 - .05), 0, f - .2), (.12, W, .3), mat) for sx in (-1, 1)]
    for x in ax: wheel(b, x); [b.box((x, sy * 1.1, RT + .46), (.5, .14, .3), 'rust') for sy in (-1, 1)]
    for sx in (-1, 1): [b.lathe([(0, 0), (.08, 0), (.06, .4), (.2, .42), (.2, .47), (0, .5)], 'iron', 8, M=T(sx * L / 2, sy * .87, RT + .72, ry=90 * sx)) for sy in (-1, 1)]
def fbox(L, ax, f=F): 
    """Solid parts of a frame. Between the wheels there is room for a man who crawls."""
    return [box(0, 0, f - .12, L / 2, 1.3, .12)] + [box(x, 0, (f + .1) / 2, .5, 1.0, (f - .3) / 2) for x in ax]
def flat(b, pts, mat, M=None, c=1.0): quad(b, pts, mat, M, None, c)
def treads(b, M, x, w, f, side=1):
    """Two wooden steps in front of a door; returns their solid parts."""
    B = []
    for k, y, d in ((1, -.28, .62), (2, -.84, .5)): z = f * (3 - k) / 3; b.box((x, y, z - .05), (w, d, .1), 'planks', M=M, grain=0); [b.box((x + sx * (w / 2 - .12), y, (z - .1) / 2), (.12, .44, z - .1), 'oldlog', M=M) for sx in (-1, 1)]; B.append(mbox(M, (x, y, z / 2), (w / 2, d / 2, z / 2)))
    return B
def boards(b, M, x0, x1, z0, z1, out, inn=None):
    flat(b, [(x0, -.03, z0), (x1, -.03, z0), (x1, -.03, z1), (x0, -.03, z1)], out, M, .9)
    if inn: flat(b, [(x1, .03, z0), (x0, .03, z0), (x0, .03, z1), (x1, .03, z1)], inn, M, .9)
    for x in (x0, x1): flat(b, [(x, -.03, z0), (x, .03, z0), (x, .03, z1), (x, -.03, z1)][::(-1 if x == x0 else 1)], out, M)
def roof(b, L, W, Z, out='tar', inn='planks', h=.5, n=6):
    A = [((k / n * 2 - 1) * (W / 2 + .1), Z + h * (1 - (k / n * 2 - 1) ** 2)) for k in range(n + 1)]; X = L / 2 + .08
    for (y0, z0), (y1, z1) in zip(A, A[1:]): flat(b, [(-X, y0, z0 + .03), (X, y0, z0 + .03), (X, y1, z1 + .03), (-X, y1, z1 + .03)], out, None, 1.0); inn and flat(b, [(-X, y1, z1 - .02), (X, y1, z1 - .02), (X, y0, z0 - .02), (-X, y0, z0 - .02)], inn, None, 1.0)
    for sx in (-1, 1): p = [(sx * X, y, z + .03) for y, z in A]; p = p if sx > 0 else p[::-1]; b.add(p, [tuple(range(len(p)))], [[(q[1], q[2]) for q in p]], out, False)
SD = lambda L, W: (T(-L / 2, -W / 2, 0), T(L / 2, W / 2, 0, rz=180))
def ribs(b, M, L, Z, xs): [b.box((x, -.07, (F + Z) / 2), (.07, .07, Z - F), 'iron', M=M) for x in xs]; [b.box((L / 2, -.07, z), (L, .06, .08), 'iron', M=M) for z in (F + .04, Z - .04)]
def goods(name, col, op, seed=0):
    """Goods wagon. op: its doors stand open on both sides, with loading steps in front, so one runs straight through."""
    s = Set(name); L, W, Z = 7.6, 2.8, 3.55; ax = (-1.95, 1.95); b = MB(); frame(b, L, ax); flat(b, [(-L / 2, -W / 2, F), (L / 2, -W / 2, F), (L / 2, W / 2, F), (-L / 2, W / 2, F)], 'planks'); s.put(b, 'base', 'fixed', 'steel', fbox(L, ax))
    D = (2.75, 4.85)
    for i, M in enumerate(SD(L, W)):
        for j, (x0, x1) in enumerate(((0, D[0]), (D[1], L)) if op else ((0, L),)): b = MB(); boards(b, M, x0, x1, F, Z, col, 'planks' if op else None); s.put(b, f's{i}{j}', 'panel', 'wood', [mbox(M, ((x0 + x1) / 2, 0, (F + Z) / 2), ((x1 - x0) / 2, .05, (Z - F) / 2))], hp=160) if op else s.put(b, f's{i}{j}', 'fixed', 'wood', [mbox(M, (L / 2, W / 4, (F + Z) / 2), (L / 2, W / 4, (Z - F) / 2))])  # full of goods
        b = MB(); ribs(b, M, L, Z, (.05, 1.4, 2.75, 4.85, 6.2, L - .05))
        if op: boards(b, M @ T(0, -.12, 0), D[1] - .05, D[1] + 2.0, F + .03, Z - .12, col, None)
        else: [b.box((L / 2, -.1, z), (2.1, .06, .08), 'iron', M=M) for z in (F + .3, F + 1.2, Z - .3)]; b.box((L / 2, -.1, (F + Z) / 2), (.05, .07, Z - F - .2), 'iron', M=M)
        if op: s.put(b, f'r{i}', 'fixed', 'wood', treads(b, M, 3.8, 2.0, F))
        else: s.put(b, f'r{i}', 'panel', 'steel', [], ghost=True)
    for i, x in enumerate((-L / 2, L / 2)): b = MB(); M = T(x, W / 2, 0, rz=-90) if i == 0 else T(x, -W / 2, 0, rz=90); boards(b, M, 0, W, F, Z, col, 'planks' if op else None); [b.box((y, -.06, (F + Z) / 2), (.08, .07, Z - F), 'iron', M=M) for y in (.7, 2.1)]; s.put(b, f'e{i}', 'panel', 'wood', [mbox(M, (W / 2, 0, (F + Z) / 2), (W / 2, .05, (Z - F) / 2))], hp=160)
    b = MB(); roof(b, L, W, Z); s.put(b, 'dach', 'roof', 'wood', [box(0, 0, Z + .25, L / 2, .8, .26), *[box(0, sy * 1.1, Z + .12, L / 2, .32, .12) for sy in (-1, 1)]], hp=170); return s
def rp_tavara(): return goods('rp_tavara', 'wagon', False)
def rp_tavara_h(): return goods('rp_tavara_h', 'usgrey' if False else 'greyv', False)
def rp_auki(): return goods('rp_auki', 'wagon', True)
def rp_auki_h(): return goods('rp_auki_h', 'greyv', True)
def rp_kori():
    """The body of an old wagon, set down on sleepers: somebody lives in it."""
    global F; keep = F; F = .34; L, W, Z = 7.6, 2.8, 2.65; s = Set('rp_kori'); b = MB(); [b.box((x, 0, .1), (.26, 3.0, .24), 'creosote', grain=1) for x in (-3.3, -1.1, 1.1, 3.3)]; flat(b, [(-L / 2, -W / 2, F), (L / 2, -W / 2, F), (L / 2, W / 2, F), (-L / 2, W / 2, F)], 'planks'); b.box((0, 0, F - .07), (L, W, .1), 'iron'); s.put(b, 'base', 'fixed', 'wood', [box(0, 0, F / 2, L / 2, W / 2, F / 2)])
    for i, M in enumerate(SD(L, W)):
        H = ((0, 2.75), (4.85, L)); 
        for j, (x0, x1) in enumerate(H): b = MB(); boards(b, M, x0, x1, F, Z, 'wagon', 'planks'); s.put(b, f's{i}{j}', 'panel', 'wood', [mbox(M, ((x0 + x1) / 2, 0, (F + Z) / 2), ((x1 - x0) / 2, .05, (Z - F) / 2))], hp=160)
        b = MB(); ribs(b, M, L, Z, (.05, 1.4, 2.75, 4.85, 6.2, L - .05)); boards(b, M @ T(0, -.12, 0), 4.8, 6.85, F + .03, Z - .12, 'greentrim', None); s.put(b, f'r{i}', 'panel', 'steel', [], ghost=True)
    for i, x in enumerate((-L / 2, L / 2)):
        M = T(x, W / 2, 0, rz=-90) if i == 0 else T(x, -W / 2, 0, rz=90); b = MB(); B = []
        for x0, x1, z0, z1 in ((0, .9, F, Z), (1.9, W, F, Z), (.9, 1.9, F, 1.35), (.9, 1.9, 2.15, Z)): boards(b, M, x0, x1, z0, z1, 'wagon', 'planks'); B.append(mbox(M, ((x0 + x1) / 2, 0, (z0 + z1) / 2), ((x1 - x0) / 2, .05, (z1 - z0) / 2)))
        [b.box((1.4, -.04, z), (1.2, .06, .07), 'white', M=M) for z in (1.32, 2.18)]; [b.box((q, -.04, 1.75), (.07, .06, .9), 'white', M=M) for q in (.87, 1.93)]; s.put(b, f'e{i}', 'panel', 'wood', B, hp=160)
    b = MB(); roof(b, L, W, Z); b.tube([(2.4, .5, Z + .2), (2.4, .5, Z + 1.1)], .07, 'rust', 8); s.put(b, 'dach', 'roof', 'wood', [box(0, 0, Z + .25, L / 2, .8, .26), *[box(0, sy * 1.1, Z + .12, L / 2, .32, .12) for sy in (-1, 1)]], hp=170); F = keep; return s
def rp_lava():
    """Flat wagon: low enough to climb over, and something on it to hide behind."""
    s = Set('rp_lava'); L = 8.6; ax = (-2.6, 2.6); b = MB(); frame(b, L, ax, 1.12); b.box((0, 0, 1.08), (L, 2.8, .08), 'planks', grain=0); s.put(b, 'base', 'fixed', 'steel', fbox(L, ax, 1.12))
    for k, (x, y, w, d, h, a) in enumerate(((-3.1, .5, 1.5, 1.2, .9, 6), (-3.3, -.8, 1.0, .8, .7, -8), (3.0, -.45, 1.7, 1.3, 1.0, 3), (3.1, .8, 1.1, .8, .6, 12))): b = MB(); M = T(x, y, 1.12, rz=a); b.box((0, 0, h / 2), (w, d, h), 'planks', M=M, grain=0); [b.box((sx * w * .38, 0, h / 2), (.08, d + .03, h + .02), 'oldcut', M=M) for sx in (-1, 1)]; s.put(b, f'k{k}', 'panel', 'wood', [mbox(M, (0, 0, h / 2), (w / 2, d / 2, h / 2))], hp=90)
    return s
def rp_avo():
    """Open wagon with coal."""
    s = Set('rp_avo'); L, W, Z = 8.0, 2.8, 2.45; ax = (-2.2, 2.2); b = MB(); frame(b, L, ax); s.put(b, 'base', 'fixed', 'steel', fbox(L, ax))
    for i, (M, l) in enumerate([(m, L) for m in SD(L, W)] + [(T(-L / 2, W / 2, 0, rz=-90), W), (T(L / 2, -W / 2, 0, rz=90), W)]): b = MB(); boards(b, M, 0, l, F, Z, 'wagon', 'planks'); [b.box((x, -.07, (F + Z) / 2), (.08, .08, Z - F), 'iron', M=M) for x in np.linspace(.1, l - .1, 5 if l > 3 else 3)]; b.box((l / 2, -.02, Z), (l, .12, .06), 'iron', M=M); s.put(b, f's{i}', 'panel', 'wood', [mbox(M, (l / 2, 0, (F + Z) / 2), (l / 2, .05, (Z - F) / 2))], hp=170)
    b = MB(); grid(b, -L / 2 + .04, L / 2 - .04, -W / 2 + .04, W / 2 - .04, lambda x, y: Z - .25 + .3 * math.cos(x * .8) * math.cos(y * 1.0) + .06 * wave(x * 3, y * 3), 'coal', 10, 5); s.put(b, 'kohle', 'fixed', 'rock', [box(0, 0, (F + Z) / 2 - .05, L / 2 - .05, W / 2 - .05, (Z - F) / 2 - .06)]); return s
def rp_palo():
    """What a fire leaves of a goods wagon: iron. One sees and shoots through it, and can climb over it in the middle."""
    s = Set('rp_palo'); L, W, Z = 7.6, 2.8, 3.55; ax = (-1.95, 1.95); f = 1.12; b = MB(); frame(b, L, ax, f, mat='rust'); q = random.Random(4); [b.box((x, 0, f - .02), (.5, 2.6, .05), 'char', (q.uniform(-2, 2), 0, q.uniform(-3, 3)), grain=1) for x in np.linspace(-3.4, 3.4, 11)]; s.put(b, 'base', 'fixed', 'steel', fbox(L, ax, f))
    b = MB(); B = []
    for i, x in enumerate((-3.75, -2.5, -1.15, 1.15, 2.5, 3.75)):
        a = q.uniform(-5, 5)
        for sy in (-1, 1): z1 = Z - q.uniform(0, .25); strut(b, (x, sy * W / 2, f), (x + a * .02, sy * W / 2, z1), .08, .08, 'rust'); abs(x) > 1.5 and B.append(box(x, sy * W / 2, (f + z1) / 2, .06, .06, (z1 - f) / 2))
        P = [(x + a * .02, y, Z - .1 + .5 * (1 - (y / 1.4) ** 2) - abs(a) * .03) for y in np.linspace(-1.4, 1.4, 6)]; [strut(b, p, e, .06, .06, 'rust') for p, e in zip(P, P[1:])]
    [strut(b, (-3.75, sy * W / 2, z), (3.75, sy * W / 2, z - .1), .07, .07, 'rust') for sy in (-1, 1) for z in (Z - .08,)]; [strut(b, (x0, sy * W / 2, f + .9), (x1, sy * W / 2, f + .85), .06, .07, 'rust') for sy in (-1, 1) for x0, x1 in ((-3.75, -1.15), (1.15, 3.75))]
    s.put(b, 'rippen', 'fixed', 'steel', B); b = MB(); [flat(b, [(x, y, f + .02), (x + .8, y, f + .02), (x + .7, y + .02, f + h), (x + .05, y, f + h * .7)], 'char') for x, y, h in ((-3.7, -1.38, .7), (-2.4, 1.38, .5), (2.6, 1.38, .8))]; s.put(b, 'reste', 'panel', 'wood', [], ghost=True); return s
def rp_veturi():
    """Tank engine that has not been under steam for weeks. Boiler, tanks, a cab one can look through."""
    s = Set('rp_veturi'); C = 'loco'; b = MB(); [wheel(b, x, .62, mat='iron', seg=16) for x in (-2.4, -.7, 1.0)]; wheel(b, 2.9, .4); [b.box((-.7, sy * .95, RT + .62), (3.6, .06, .12), 'steel') for sy in (-1, 1)]; [b.box((0, sy * .95, 1.42), (8.4, .7, .06), 'iron') for sy in (-1, 1)]; [b.box((sx * 4.2, 0, 1.25), (.14, 2.7, .42), 'red') for sx in (-1, 1)]; [b.box((3.4, sy * 1.05, 1.0), (.9, .42, .5), C) for sy in (-1, 1)]
    for sx in (-1, 1): [b.lathe([(0, 0), (.08, 0), (.06, .3), (.2, .32), (.2, .37), (0, .4)], 'iron', 8, M=T(sx * 4.25, sy * .87, 1.2, ry=90 * sx)) for sy in (-1, 1)]
    s.put(b, 'werk', 'fixed', 'steel', [box(0, 0, .95, 4.2, 1.1, .5)])
    b = MB(); M = T(-1.5, 0, 2.25, ry=90); b.lathe([(0, 0), (.74, 0), (.74, 4.4), (.78, 4.42), (.78, 5.5), (.5, 5.6), (0, 5.62)], C, 18, M=M); b.lathe([(.2, 0), (.17, .5), (.26, .95), (.2, .95), (.15, .5)], C, 12, M=T(3.4, 0, 2.95)); b.lathe([(.3, 0), (.3, .42), (.18, .56), (0, .58)], C, 12, M=T(1.6, 0, 2.92)); b.lathe([(.26, 0), (.26, .34), (.12, .46), (0, .47)], 'brass', 12, M=T(.1, 0, 2.92)); [b.box((1.0, sy * 1.02, 1.95), (3.4, .56, 1.0), C, ch=.03) for sy in (-1, 1)]
    [b.tube([(-1.4, sy * .8, 2.75), (3.6, sy * .8, 2.75)], .02, 'brass', 5) for sy in (-1, 1)]; s.put(b, 'kessel', 'fixed', 'steel', [box(1.2, 0, 2.2, 2.9, .72, .75), *[box(1.0, sy * 1.02, 1.95, 1.7, .28, .5) for sy in (-1, 1)]])
    b = MB(); X0, X1 = -4.1, -1.5
    for sy in (-1, 1): [b.box(((x0 + x1) / 2, sy * 1.3, (z0 + z1) / 2), (x1 - x0, .06, z1 - z0), C) for x0, x1, z0, z1 in ((X0, -3.2, 1.42, 3.4), (-2.3, X1, 1.42, 2.3), (-1.8, X1, 2.3, 3.4), (-3.2, -1.8, 3.1, 3.4))]
    b.box((X1, 0, 2.6), (.06, 2.6, 2.4), C); b.box((X0, 0, 1.95), (.06, 2.6, 1.05), C); [b.box((X0, sy * 1.15, 2.9), (.06, .3, .9), C) for sy in (-1, 1)]; roof_ = [((k / 4 * 2 - 1) * 1.45, 3.4 + .28 * (1 - (k / 4 * 2 - 1) ** 2)) for k in range(5)]
    for (y0, z0), (y1, z1) in zip(roof_, roof_[1:]): flat(b, [(X0 - .2, y0, z0), (X1 + .2, y0, z0), (X1 + .2, y1, z1), (X0 - .2, y1, z1)], C); flat(b, [(X0 - .2, y1, z1 - .04), (X1 + .2, y1, z1 - .04), (X1 + .2, y0, z0 - .04), (X0 - .2, y0, z0 - .04)], 'iron')
    b.box((-3.9, 0, 2.0), (.5, 2.2, 1.0), 'coal', ch=.1); s.put(b, 'haus', 'fixed', 'steel', [box(X1, 0, 2.6, .05, 1.3, 1.0), box(X0 + .15, 0, 1.95, .3, 1.3, .55), box(-2.8, 0, 3.5, 1.5, 1.4, .12), *[box((X0 - 3.2) / 2, sy * 1.3, 2.4, .45, .04, 1.0) for sy in (-1, 1)], *[box(-1.9, sy * 1.3, 1.9, .4, .04, .45) for sy in (-1, 1)]]); return s
def rp_tenderi():
    s = Set('rp_tenderi'); b = MB(); [wheel(b, x, .48) for x in (-1.7, 0, 1.7)]; [b.box((0, sy * 1.02, 1.0), (5.0, .1, .36), 'iron') for sy in (-1, 1)]; b.box((0, 0, 1.95), (5.0, 2.6, 1.5), 'loco', ch=.04); [b.box((0, sy * 1.28, 2.9), (4.9, .05, .5), 'loco') for sy in (-1, 1)]; b.box((-2.45, 0, 2.9), (.05, 2.6, .5), 'loco'); grid(b, -2.4, 2.4, -1.25, 1.25, lambda x, y: 2.75 + .3 * math.cos(x * .6) * math.cos(y) + .05 * wave(x * 4, y * 4), 'coal', 7, 4); s.put(b, 'a', 'fixed', 'steel', [box(0, 0, 1.75, 2.5, 1.3, 1.1), box(0, 0, .6, 2.2, .9, .4)]); return s
# ------------------------------------------------------------------ the armoured train
A_ = 'dgruen'
def plate(b, M, L, z0, z1, holes=(), lean=0.0, inn='iron'):
    """Armour plate with loopholes: outside, inside, and the edges of the holes."""
    cut = sorted({0, L, *[c for h in holes for c in h[:2]]})
    for x0, x1 in zip(cut, cut[1:]):
        h = next((h for h in holes if h[0] <= x0 and h[1] >= x1), None); spans = [(z0, z1)] if not h else [(z0, h[2]), (h[3], z1)]
        for a, e in spans:
            if e - a < .02: continue
            off = lambda z: lean * (z - z0); flat(b, [(x0, off(a), a), (x1, off(a), a), (x1, off(e), e), (x0, off(e), e)], A_, M); flat(b, [(x1, off(a) + .08, a), (x0, off(a) + .08, a), (x0, off(e) + .08, e), (x1, off(e) + .08, e)], inn, M)
        if h: flat(b, [(x0, 0, h[2]), (x1, 0, h[2]), (x1, .08, h[2]), (x0, .08, h[2])], A_, M); flat(b, [(x1, 0, h[3]), (x0, 0, h[3]), (x0, .08, h[3]), (x1, .08, h[3])], A_, M)
def pbox(M, L, z0, z1, holes=()):
    B = []; cut = sorted({0, L, *[c for h in holes for c in h[:2]]})
    for x0, x1 in zip(cut, cut[1:]):
        h = next((h for h in holes if h[0] <= x0 and h[1] >= x1), None)
        for a, e in ([(z0, z1)] if not h else [(z0, h[2]), (h[3], z1)]):
            if e - a > .02: B.append(mbox(M, ((x0 + x1) / 2, .04, (a + e) / 2), ((x1 - x0) / 2, .05, (e - a) / 2)))
    return B
def skirt(b, L): [flat(b, [(-L / 2, -1.42, .35), (L / 2, -1.42, .35), (L / 2, -1.42, 1.25), (-L / 2, -1.42, 1.25)], A_, M) for M in (I4, T(rz=180))]; [flat(b, [(L / 2, 1.42, .35), (-L / 2, 1.42, .35), (-L / 2, 1.42, 1.25), (L / 2, 1.42, 1.25)][::-1], 'iron', M) for M in (I4, T(rz=180))]
def rp_juna_mies():
    """Wagon for riflemen: loopholes all round, a door in the middle of each side with a step, so the train is no dead wall."""
    s = Set('rp_juna_mies'); L, W, Z, f = 11.0, 2.9, 3.4, 1.22; ax = (-4.2, -2.9, 2.9, 4.2); b = MB(); [wheel(b, x) for x in ax]; skirt(b, L); [b.box((sx * L / 2, 0, 1.0), (.12, 2.7, .3), 'iron') for sx in (-1, 1)]; b.box((0, 0, f - .04), (L, W, .08), 'planks', grain=0); s.put(b, 'base', 'fixed', 'steel', [box(0, 0, f - .2, L / 2, W / 2, .2), box(-3.5, 0, .55, 1.5, 1.35, .5), box(3.5, 0, .55, 1.5, 1.35, .5)])
    H = [(.75, 1.35, 2.68, 3.04), (2.15, 2.75, 2.68, 3.04), (3.4, 4.0, 2.68, 3.04), (4.75, 6.25, f, 3.15), (7.0, 7.6, 2.68, 3.04), (8.25, 8.85, 2.68, 3.04), (9.65, 10.25, 2.68, 3.04)]
    for i, M in enumerate(SD(L, W)): b = MB(); plate(b, M, L, f, Z, H); s.put(b, f's{i}', 'fixed', 'steel', pbox(M, L, f, Z, H)); b = MB(); b.box((6.9, -.1, (f + 3.1) / 2 + .05), (1.35, .06, 1.8), A_, M=M); s.put(b, f't{i}', 'fixed', 'wood', treads(b, M, 5.5, 1.5, f))
    for i, x in enumerate((-L / 2, L / 2)): b = MB(); M = T(x, W / 2, 0, rz=-90) if i == 0 else T(x, -W / 2, 0, rz=90); h = [(1.15, 1.75, 2.68, 3.04)]; plate(b, M, W, f, Z, h); s.put(b, f'e{i}', 'fixed', 'steel', pbox(M, W, f, Z, h))
    b = MB(); X = L / 2; [flat(b, p, m) for p, m in (([(-X, -W / 2, Z), (X, -W / 2, Z), (X, -.8, Z + .35), (-X, -.8, Z + .35)], A_), ([(-X, -.8, Z + .35), (X, -.8, Z + .35), (X, .8, Z + .35), (-X, .8, Z + .35)], A_), ([(-X, .8, Z + .35), (X, .8, Z + .35), (X, W / 2, Z), (-X, W / 2, Z)], A_), ([(-X, W / 2, Z - .02), (X, W / 2, Z - .02), (X, -W / 2, Z - .02), (-X, -W / 2, Z - .02)], 'iron'))]; [flat(b, [(sx * X, -W / 2, Z), (sx * X, W / 2, Z), (sx * X, .8, Z + .35), (sx * X, -.8, Z + .35)][::sx], A_) for sx in (-1, 1)]; [b.lathe([(.38, 0), (.38, .3), (0, .34)], A_, 12, M=T(x, 0, Z + .35)) for x in (-3.2, 3.2)]; s.put(b, 'dach', 'fixed', 'steel', [box(0, 0, Z + .17, X, W / 2, .17)])
    b = MB(); [b.box((x, 0, f + .42), (2.4, .4, .06), 'planks', grain=0) for x in (-3.5, 3.5)]; [b.box((x + d, 0, f + .2), (.08, .3, .4), 'oldlog') for x in (-3.5, 3.5) for d in (-1.0, 1.0)]; s.put(b, 'bank', 'panel', 'wood', [box(x, 0, f + .22, 1.2, .2, .22) for x in (-3.5, 3.5)], hp=60); return s
def rp_juna_tykki():
    """Gun wagon: low armoured hull with a turret on a drum."""
    s = Set('rp_juna_tykki'); L, W, Z = 12.0, 2.9, 2.3; b = MB(); [wheel(b, x) for x in (-4.6, -3.3, 3.3, 4.6)]; skirt(b, L); hull = [(-6, .9), (-6, 1.6), (-5.2, 2.3), (5.2, 2.3), (6, 1.6), (6, .9)]
    for sy in (-1, 1): p = [(x, sy * W / 2, z) for x, z in hull]; p = p[::-1] if sy < 0 else p; b.add(p, [tuple(range(6))], [[(q[0], q[2]) for q in p]], A_, False)
    for (x0, z0), (x1, z1) in zip(hull, hull[1:]): flat(b, [(x0, -W / 2, z0), (x1, -W / 2, z1), (x1, W / 2, z1), (x0, W / 2, z0)], A_)
    s.put(b, 'wanne', 'fixed', 'steel', [box(0, 0, 1.6, 5.4, W / 2, .7), box(0, 0, .9, 6, 1.4, .55)])
    b = MB(); b.lathe([(1.25, 0), (1.2, .35)], A_, 18, M=T(0, 0, 2.3)); q = [(-1.35, -.75), (-.7, -1.15), (.7, -1.15), (1.3, -.6), (1.3, .6), (.7, 1.15), (-.7, 1.15), (-1.35, .75)]; n = len(q); lo = [(x, y, 2.62) for x, y in q]; hi = [(x * .82, y * .78, 3.4) for x, y in q]; [flat(b, [lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]], A_) for i in range(n)]; b.add(hi, [tuple(range(n))], [[(p[0], p[1]) for p in hi]], A_, False); b.lathe([(.32, 0), (.32, .28), (0, .32)], A_, 12, M=T(-.4, .3, 3.4)); b.tube([(1.1, 0, 3.0), (1.7, 0, 3.02)], .2, A_, 10); b.tube([(1.6, 0, 3.02), (4.0, 0, 3.12)], [.085, .065], 'steel', 10); s.put(b, 'turm', 'fixed', 'steel', [box(0, 0, 2.95, 1.2, 1.0, .5), box(2.7, 0, 3.05, 1.3, .1, .1)]); return s
def rp_juna_veturi():
    """The engine of the train in its armour, with the funnel sticking out."""
    s = Set('rp_juna_veturi'); L, W = 12.0, 2.9; b = MB(); [wheel(b, x, .6, seg=14) for x in (-3.6, -1.6, .2, 2.0, 4.4)]; skirt(b, L); hull = [(-6, .9), (-6, 3.7), (-3.2, 3.7), (-2.9, 3.0), (5.0, 3.0), (6, 1.9), (6, .9)]
    for sy in (-1, 1): p = [(x, sy * W / 2, z) for x, z in hull]; p = p[::-1] if sy < 0 else p; b.add(p, [tuple(range(7))], [[(q[0], q[2]) for q in p]], A_, False); [b.box((x, sy * (W / 2 + .03), 2.0), (.06, .05, 2.0), A_) for x in (-4.6, -2.9, -1, 1, 3)]; b.box((-4.4, sy * (W / 2 + .03), 3.1), (.7, .05, .16), 'dark')
    for (x0, z0), (x1, z1) in zip(hull, hull[1:]): flat(b, [(x0, -W / 2, z0), (x1, -W / 2, z1), (x1, W / 2, z1), (x0, W / 2, z0)], A_)
    b.lathe([(.26, 0), (.22, .7), (.3, .9), (.24, .9), (.18, .5)], 'loco', 12, M=T(4.2, 0, 3.0)); b.lathe([(.4, 0), (.4, .2), (0, .3)], A_, 12, M=T(1.5, 0, 3.0)); s.put(b, 'a', 'fixed', 'steel', [box(1.4, 0, 1.75, 4.6, W / 2, 1.25), box(-4.6, 0, 2.1, 1.4, W / 2, 1.6), box(0, 0, .6, 6, 1.4, .3)]); return s
def rp_juna_vaunu():
    """The first car of the train, a flat one that is meant to set off the mines: rails, sleepers and sandbags on it. One can climb over."""
    s = Set('rp_juna_vaunu'); L = 9.0; f = 1.12; ax = (-2.8, 2.8); b = MB(); frame(b, L, ax, f); b.box((0, 0, f - .04), (L, 2.9, .08), 'planks', grain=0); s.put(b, 'base', 'fixed', 'steel', fbox(L, ax, f)); b = MB(); [b.box((3.0 + i * .02, -1.0 + i * .27, f + .1 + .19 * j), (2.4, .24, .17), 'creosote', grain=0) for i in range(5) for j in range(3)]; s.put(b, 'schwellen', 'panel', 'log', [box(3.0, -.45, f + .3, 1.2, .68, .3)], hp=260)
    b = MB(); q = random.Random(2)
    for j in range(4): [b.box((x + .28 * (j % 2), y, f + .1 + .19 * j), (.55, .32, .2), 'burlap', (0, 0, q.uniform(-7, 7) + r), ch=.07) for x, y, r in [(-4.0 + .56 * k, -1.2, 0) for k in range(4 - j // 2)] + [(-4.0 + .56 * k, 1.2, 0) for k in range(4 - j // 2)]]; [b.box((-4.25, -.8 + .4 * k, f + .1 + .19 * j), (.32, .42, .2), 'burlap', (0, 0, q.uniform(-7, 7)), ch=.07) for k in range(5)]
    s.put(b, 'sand', 'fixed', 'sand', [box(-3.1, -1.2, f + .4, 1.1, .17, .4), box(-3.1, 1.2, f + .4, 1.1, .17, .4), box(-4.25, 0, f + .4, .17, 1.0, .4)]); return s
# ------------------------------------------------------------------ turntable
PIT, DEEP = 10.4, 1.1
def rp_poyta():
    """Bridge of the turntable, along x: two girders, planks between the rails, a railing, the little hut of the man who turned it."""
    s = Set('rp_poyta'); L = 2 * PIT - .5; b = MB(); [ibeam(b, (-L / 2, sy * 1.15, -.18), (L / 2, sy * 1.15, -.18), .62, .3, .04, 'girder') for sy in (-1, 1)]; b.box((0, 0, .1), (L, 3.9, .08), 'planks', grain=1); [b.box((0, sy * G2, .22), (L, .07, .14), 'rust') for sy in (-1, 1)]; b.lathe([(.9, -DEEP), (.9, -.8), (.5, -.75), (.5, -.4)], 'concrete', 16); [wheel(b, sx * (L / 2 - .7), .25) for sx in ()]; s.put(b, 'deck', 'fixed', 'steel', [box(0, 0, -.12, L / 2, 1.95, .26), box(0, 0, -.7, .9, .9, .4)])
    b = MB(); [b.tube([(x, sy * 1.9, .1), (x, sy * 1.9, 1.15)], .025, 'rust', 5, caps=False) for sy in (-1, 1) for x in np.linspace(-L / 2 + .3, L / 2 - .3, 9) if not (sy > 0 and abs(x) < 1.6)]; [b.tube([(x0, sy * 1.9, z), (x1, sy * 1.9, z)], .022, 'rust', 5, caps=False) for sy, x0, x1 in ((-1, -L / 2 + .3, L / 2 - .3), (1, -L / 2 + .3, -2.4), (1, 2.4, L / 2 - .3)) for z in (.65, 1.15)]; s.put(b, 'rail', 'window', 'steel', [], ghost=True); return s
def rp_keha():
    """An eighth of the rim of the pit: a wall and a wide ring of concrete on top. The middle of the pit is the middle of the model, the piece lies to the north."""
    s = Set('rp_keha'); b = MB(); n = 4; a0 = math.pi / 8; B = []
    for k in range(n):
        p, e = -a0 + 2 * a0 * k / n, -a0 + 2 * a0 * (k + 1) / n; c = lambda a, r, z: (r * math.sin(a), r * math.cos(a), z); Ri, Ro, zt = PIT, PIT + 2.5, .22
        flat(b, [c(p, Ri, -DEEP - .3), c(e, Ri, -DEEP - .3), c(e, Ri, zt), c(p, Ri, zt)], 'concrete'); flat(b, [c(p, Ri, zt), c(e, Ri, zt), c(e, Ro, zt), c(p, Ro, zt)], 'concrete'); flat(b, [c(e, Ro, -.3), c(p, Ro, -.3), c(p, Ro, zt), c(e, Ro, zt)], 'concrete'); m = (p + e) / 2; w = math.tan(a0 / n); B += [mbox(T(rz=-math.degrees(m)), (0, Ri + .2, -.55), ((Ri + .4) * w, .2, .77)), mbox(T(rz=-math.degrees(m)), (0, (Ri + Ro) / 2, -.08), (Ro * w, (Ro - Ri) / 2, .3))]
        flat(b, [c(p, Ri - .75, -DEEP + .14), c(e, Ri - .75, -DEEP + .14), c(e, Ri - .65, -DEEP + .14), c(p, Ri - .65, -DEEP + .14)], 'steel')
    s.put(b, 'a', 'fixed', 'concrete', B); return s
def rp_keha_p():
    """Three steps of old sleepers up the wall of the pit; the wall is to the north."""
    s = Set('rp_keha_p'); b = MB(); h = (DEEP + .22) / 3; [b.box((0, -.2 - .42 * k, (2 - k) * h / 2 - DEEP - .1), (1.7, .44, (2 - k) * h + .2), 'creosote', grain=0) for k in (0, 1)]; s.put(b, 'a', 'fixed', 'log', [box(0, -.2 - .42 * k, (2 - k) * h / 2 - DEEP, .85, .22, (2 - k) * h / 2) for k in (0, 1)]); return s
# ------------------------------------------------------------------ the round shed: bays of a ninth of 160 degrees, from 27 to 50 m from the middle
R1, R2, BA = 27.0, 50.0, math.radians(160 / 9 / 2); RM = (R1 + R2) / 2; wx = lambda y, k=1: k * (RM + y) * math.tan(BA); YI, YA = R1 - RM, R2 - RM
ZI, ZT, ZA = 7.0, 8.7, 6.4; YT = 1.0  # height of the roof in front, at its highest, at the back
def top(y): return ZI + (ZT - ZI) * (y - YI) / (YT - YI) if y < YT else ZT + (ZA - ZT) * (y - YT) / (YA - YT)
def bay(name, front, back, gone=False, seed=0):
    """front: 'open' both leaves folded out, 'half' one leaf, 'shut'. back: 'windows', 'door', 'hole'."""
    s = Set(name); s.sky = .42; q = random.Random(seed)
    b = MB(); x = wx(YI); b.box((-x, YI, ZI / 2 - .2), (.75, .75, ZI + .4), 'brick', ch=.02); b.box((-x, YI, .25), (.95, .95, .5), 'concrete', ch=.03); s.put(b, 'pf', 'fixed', 'brick', [box(-x, YI, ZI / 2, .38, .38, ZI / 2)])
    b = MB(); b.box((0, YI, 5.95), (2 * x, .5, 2.1), 'brick'); b.box((0, YI - .05, 4.95), (2 * x, .5, .2), 'girder'); b.box((0, YI - .05, 7.05), (2 * x + .3, .7, .14), 'concrete'); s.put(b, 'sturz', 'fixed', 'brick', [box(0, YI, 5.95, x, .25, 1.08)])
    LW = x - .42; ang = {'open': (104, 104), 'half': (104, 0), 'shut': (0, 0)}[front]
    for i, (sx, a) in enumerate(((-1, ang[0]), (1, ang[1]))):
        b = MB(); M = T(sx * (x - .4), YI - .1, 0, rz=(-a if sx < 0 else 180 + a)); w = LW - .03
        if not a: M = T(sx * (x - .4), YI - .1, 0, rz=0 if sx < 0 else 180)
        zt = 4.85; fl = 1 if sx < 0 else -1; [b.box((w / 2, 0, zt / 2 + .1), (w, .07, zt), 'greentrim' if seed % 2 else 'wagon', M=M, grain=2)]; [b.box((w / 2, f_ * .055, z), (w, .04, .16), 'iron', M=M) for z in (.6, 2.5, 4.4) for f_ in (-1, 1)]; [b.box((w * u, f_ * .05, 3.7), (.7, .03, 1.0), 'sootglass', M=M) for u in (.3, .7) for f_ in (-1, 1)]; s.put(b, f'tor{i}', 'door', 'wood', [mbox(M, (w / 2, 0, zt / 2 + .1), (w / 2, .05, zt / 2))], hp=420)
    # the back wall, brick with big iron windows
    X = wx(YA); M = T(X, YA, 0, rz=180); Lb = 2 * X; H = {'windows': [(1.6, 5.4, 1.15, 5.0), (Lb - 5.4, Lb - 1.6, 1.15, 5.0)], 'door': [(1.6, 5.4, 1.15, 5.0), (Lb / 2 - .9, Lb / 2 + .9, 0, 2.6), (Lb - 5.4, Lb - 1.6, 1.15, 5.0)], 'hole': [(1.6, 5.4, 1.15, 5.0), (Lb / 2 - .6, Lb / 2 + 3.2, 0, 4.2)]}[back]; th = .5
    b = MB(); cut = sorted({0, Lb, *[c for h in H for c in h[:2]]}); B = []
    for x0, x1 in zip(cut, cut[1:]):
        h = next((h for h in H if h[0] <= x0 and h[1] >= x1), None)
        for a, e in ([(0, ZA)] if not h else [(0, h[2]), (h[3], ZA)]):
            if e - a < .05: continue
            flat(b, [(x0, 0, a), (x1, 0, a), (x1, 0, e), (x0, 0, e)], 'brick', M); flat(b, [(x1, th, a), (x0, th, a), (x0, th, e), (x1, th, e)], 'brick', M); B.append(mbox(M, ((x0 + x1) / 2, th / 2, (a + e) / 2), ((x1 - x0) / 2, th / 2, (e - a) / 2)))
        if h: flat(b, [(x0, 0, h[2]), (x1, 0, h[2]), (x1, th, h[2]), (x0, th, h[2])], 'concrete', M); flat(b, [(x1, 0, h[3]), (x0, 0, h[3]), (x0, th, h[3]), (x1, th, h[3])], 'brick', M); flat(b, [(x0, 0, h[2]), (x0, th, h[2]), (x0, th, h[3]), (x0, 0, h[3])], 'brick', M); flat(b, [(x1, th, h[2]), (x1, 0, h[2]), (x1, 0, h[3]), (x1, th, h[3])], 'brick', M)
    [b.box((x_, .25, ZA / 2 + .1), (.7, .8, ZA + .2), 'brick', M=M) for x_ in (.0,)]; b.box((Lb / 2, .2, ZA + .06), (Lb, .8, .14), 'concrete', M=M); s.put(b, 'rueck', 'fixed', 'brick', B)
    for i, h in enumerate(H):
        if h[2] < .5: continue
        b = MB(); w, hh = h[1] - h[0], h[3] - h[2]; [b.box((h[0] + w * k / 4, .2, (h[2] + h[3]) / 2), (.05, .05, hh), 'iron', M=M) for k in range(5)]; [b.box(((h[0] + h[1]) / 2, .2, h[2] + hh * k / 5), (w, .05, .05), 'iron', M=M) for k in range(6)]
        for u in range(4):
            for v in range(5):
                if v >= 1 and q.random() < .5: x0, z0 = h[0] + w * u / 4, h[2] + hh * v / 5; p = [(x0, .2, z0), (x0 + w / 4, .2, z0), (x0 + w / 4, .2, z0 + hh / 5), (x0, .2, z0 + hh / 5)]; flat(b, p, 'sootglass', M); flat(b, p[::-1], 'sootglass', M)
        s.put(b, f'fen{i}', 'window', 'steel', [], ghost=True)
    # iron posts on the line to the neighbour, and the beam they carry
    b = MB(); P = []
    for y in (-3.6, 4.4): xx = -wx(y); b.box((xx, y, .2), (.6, .6, .4), 'concrete', ch=.03); b.box((xx, y, top(y) / 2), (.26, .26, top(y)), 'girder'); P.append(box(xx, y, top(y) / 2, .15, .15, top(y) / 2))
    s.put(b, 'stuetzen', 'fixed', 'steel', P); b = MB(); line = lambda y: (-wx(y), y, top(y) - .25)
    [ibeam(b, line(a), line(e), .4, .2, .03, 'girder') for a, e in ((YI, YT), (YT, YA))]; [strut(b, (-wx(y), y, top(y) - .15), (wx(y), y, top(y) - .15), .12, .2, 'rust') for y in (-8, -4.4, YT, 4.6, 8.4)]; s.put(b, 'binder', 'fixed', 'steel', [], ghost=True)
    # the roof
    rows = [YI - .4, -7.6, -3.4, YT, 4.6, 8.4, YA + .5]
    for r, (y0, y1) in enumerate(zip(rows, rows[1:])):
        if gone and r in (1, 2, 3): continue
        b = MB(); z0, z1 = top(max(y0, YI)) + (.0 if y0 > YI else -.05), top(min(y1, YA)) - (0 if y1 < YA else .12); a, e = wx(y0) + .02, wx(y1) + .02; flat(b, [(-a, y0, z0 + .08), (a, y0, z0 + .08), (e, y1, z1 + .08), (-e, y1, z1 + .08)], 'tar', None, 1.0); flat(b, [(-e, y1, z1 - .04), (e, y1, z1 - .04), (a, y0, z0 - .04), (-a, y0, z0 - .04)], 'planks', None, .9)
        if r in (0, 5): p = [(-a, y0, z0 - .04), (a, y0, z0 - .04), (a, y0, z0 + .08), (-a, y0, z0 + .08)] if r == 0 else [(e, y1, z1 - .04), (-e, y1, z1 - .04), (-e, y1, z1 + .08), (e, y1, z1 + .08)]; flat(b, p, 'tar')
        ry = math.degrees(math.atan2(z1 - z0, y1 - y0)); s.put(b, f'd{r}', 'roof', 'wood', [mbox(T(0, (y0 + y1) / 2, (z0 + z1) / 2, rx=ry), (0, 0, .02), (min(a, e), math.hypot(y1 - y0, z1 - z0) / 2, .07))], hp=260)
    if not gone: b = MB(); yv = -5.6; z = top(yv); b.box((0, yv, z + .5), (1.5, 2.6, 1.0), 'planks', grain=2); b.box((0, yv, z + 1.05), (1.9, 3.0, .1), 'tar'); s.put(b, 'rauch', 'roof', 'wood', [box(0, yv, z + .5, .75, 1.3, .5)], hp=90)
    else:
        b = MB(); [b.box((q.uniform(-4, 4), q.uniform(-6, 3), .25 + q.random() * .5), (q.uniform(1.4, 3.4), .22, .1), q.choice(('planks', 'char', 'planks')), (q.uniform(-20, 20), q.uniform(-22, 22), q.uniform(0, 180)), grain=0) for _ in range(16)]; s.put(b, 'schutt', 'fixed', 'wood', [box(-1.6, -2, .25, 1.6, 1.8, .3), box(2.2, .8, .25, 1.4, 1.2, .3)])
        b = MB(); ibeam(b, (-3.4, -5.5, 5.8), (1.4, -2.0, .2), .36, .2, .03, 'girder'); s.put(b, 'traeger', 'fixed', 'steel', [mbox(along((-3.4, -5.5, 5.8), (1.4, -2.0, .2)), (4.1, 0, 0), (4.1, .12, .2))])
    return s
def rp_talli_a(): return bay('rp_talli_a', 'open', 'windows', seed=1)
def rp_talli_b(): return bay('rp_talli_b', 'shut', 'windows', seed=2)
def rp_talli_c(): return bay('rp_talli_c', 'half', 'hole', True, seed=3)
def rp_talli_d(): return bay('rp_talli_d', 'open', 'door', seed=4)
def rp_talli_e(): return bay('rp_talli_e', 'half', 'windows', seed=6)
def rp_talli_m():
    """Wall across the shed along the line between two bays, with a wide door in it. x = 0 is that line."""
    s = Set('rp_talli_m'); b = MB(); th = .5; D = (-1.6, 1.4, 3.2); B = []; Y = [YI + .1, -5.5, D[0], D[1], 5.5, YA]
    for y0, y1 in zip(Y, Y[1:]):
        dz = D[2] if y0 == D[0] else 0
        for sx in (-1, 1): p = [(sx * th / 2, y0, dz), (sx * th / 2, y1, dz), (sx * th / 2, y1, top(y1) - .05), (sx * th / 2, y0, top(y0) - .05)]; flat(b, p if sx > 0 else p[::-1], 'brick')
        z1 = min(top(y0), top(y1)); B.append(box(0, (y0 + y1) / 2, (dz + z1) / 2, th / 2, (y1 - y0) / 2, (z1 - dz) / 2))
    flat(b, [(-th / 2, D[1], D[2]), (th / 2, D[1], D[2]), (th / 2, D[0], D[2]), (-th / 2, D[0], D[2])], 'girder'); flat(b, [(-th / 2, D[0], 0), (th / 2, D[0], 0), (th / 2, D[0], D[2]), (-th / 2, D[0], D[2])][::-1], 'brick'); flat(b, [(-th / 2, D[1], 0), (th / 2, D[1], 0), (th / 2, D[1], D[2]), (-th / 2, D[1], D[2])], 'brick'); s.put(b, 'a', 'fixed', 'brick', B); return s
# ------------------------------------------------------------------ the wagon works and the coal stage
def rp_halli():
    """Long shed where wagons are mended: 34 by 15 m, a gate at each end, side doors, and a gallery along the north side with a stair at both ends."""
    s = Set('rp_halli'); s.sky = .42; L, W, Z, ZR = 34.0, 15.0, 6.6, 9.4; th = .45; HX, HY = L / 2, W / 2
    def wal(id, M, l, z1, H, up=None):
        b = MB(); cut = sorted({0, l, *[c for h in H for c in h[:2]], *([l / 2] if up else [])}); B = []; t = lambda x: z1 + (up * (1 - abs(x - l / 2) / (l / 2)) if up else 0)
        for x0, x1 in zip(cut, cut[1:]):
            h = next((h for h in H if h[0] <= x0 and h[1] >= x1), None)
            for a, e in ([(0, None)] if not h else [(0, h[2]), (h[3], None)]):
                e0, e1 = (t(x0), t(x1)) if e is None else (e, e)
                if max(e0, e1) - a < .05: continue
                flat(b, [(x0, 0, a), (x1, 0, a), (x1, 0, e1), (x0, 0, e0)], 'clinker', M); flat(b, [(x1, th, a), (x0, th, a), (x0, th, e0), (x1, th, e1)], 'whitel', M); B.append(mbox(M, ((x0 + x1) / 2, th / 2, (a + min(e0, e1)) / 2), ((x1 - x0) / 2, th / 2, (min(e0, e1) - a) / 2)))
            if h: flat(b, [(x0, 0, h[2]), (x1, 0, h[2]), (x1, th, h[2]), (x0, th, h[2])], 'concrete', M); flat(b, [(x1, 0, h[3]), (x0, 0, h[3]), (x0, th, h[3]), (x1, th, h[3])], 'concrete', M); flat(b, [(x0, 0, h[2]), (x0, th, h[2]), (x0, th, h[3]), (x0, 0, h[3])], 'clinker', M); flat(b, [(x1, th, h[2]), (x1, 0, h[2]), (x1, 0, h[3]), (x1, th, h[3])], 'clinker', M)
        s.put(b, id, 'fixed', 'brick', B)
        for i, h in enumerate(H):
            if h[2] < .5: continue
            b = MB(); w, hh = h[1] - h[0], h[3] - h[2]; [b.box((h[0] + w * k / 3, .2, (h[2] + h[3]) / 2), (.05, .05, hh), 'iron', M=M) for k in range(4)]; [b.box(((h[0] + h[1]) / 2, .2, h[2] + hh * k / 3), (w, .05, .05), 'iron', M=M) for k in range(4)]; s.put(b, f'{id}f{i}', 'window', 'steel', [], ghost=True)
    wn = [(x, x + 2.6, 1.2, 3.1) for x in (1.6, 6.4)] + [(11.0, 13.4, 0, 3.0)] + [(x, x + 2.6, 1.2, 3.1) for x in (15.7, 20.5)] + [(25.0, 27.4, 0, 3.0)] + [(29.4, 32.0, 1.2, 3.1)]
    wal('s', T(-HX, -HY, 0), L, Z, wn); wn2 = [(x, x + 2.4, 4.6, 5.9) for x in (2.2, 7.4, 12.6, 19.0, 24.2, 29.4)] + [(16.0, 18.0, 0, 2.6)]; wal('n', T(HX, HY, 0, rz=180), L, Z, wn2)
    for i, M in enumerate((T(-HX, HY, 0, rz=-90), T(HX, -HY, 0, rz=90))): g = (5.2, 9.8, 0, 4.7); wal('we'[i], M, W, Z, [g, (1.0, 2.4, 0, 2.5)] if i else [g, (12.6, 14.0, 0, 2.5)], ZR - Z)
    b = MB(); [b.box((x, y, Z / 2), (.24, .24, Z), 'girder') for x in (-11.3, 0, 11.3) for y in (2.6,)]; s.put(b, 'st', 'fixed', 'steel', [box(x, 2.6, Z / 2, .14, .14, Z / 2) for x in (-11.3, 0, 11.3)])
    b = MB()
    for x in (-11.3, -5.7, 0, 5.7, 11.3): [strut(b, (x, sy * HY, Z), (x, 0, ZR - .15), .14, .2, 'rust') for sy in (-1, 1)]; strut(b, (x, -HY, Z), (x, HY, Z), .1, .16, 'rust'); strut(b, (x, 0, Z), (x, 0, ZR - .2), .08, .1, 'rust')
    s.put(b, 'binder', 'fixed', 'steel', [], ghost=True); a = math.degrees(math.atan2(ZR - Z, HY)); lr = math.hypot(ZR - Z, HY)
    for i, sy in enumerate((-1, 1)):
        for k in range(5):
            if (i, k) == (0, 3): continue  # a bomb came through here
            x0, x1 = -HX - .3 + k * (L + .6) / 5, -HX - .3 + (k + 1) * (L + .6) / 5; p = [(x0, sy * (HY + .4), Z - .1), (x1, sy * (HY + .4), Z - .1), (x1, 0, ZR), (x0, 0, ZR)]; b = MB(); flat(b, p if sy < 0 else p[::-1], 'corru' if False else 'tinblack'); d = [(x, y, z - .1) for x, y, z in p]; flat(b, d[::-1] if sy < 0 else d, 'planks'); s.put(b, f'd{i}{k}', 'roof', 'tin', [mbox(T((x0 + x1) / 2, sy * (HY + .4) / 2, (Z + ZR) / 2 - .05, rx=-sy * a), (0, 0, 0), ((x1 - x0) / 2, lr / 2 + .15, .06))], hp=200)
    # the gallery
    g0, zg, GX = 4.6, 3.3, 10.4; b = MB(); b.box((0, (g0 + HY - th) / 2, zg - .06), (2 * GX, HY - th - g0, .12), 'planks', grain=1); [b.box((x, g0 + .1, zg / 2), (.16, .16, zg), 'girder') for x in np.linspace(-10.0, 10.0, 6)]; b.box((0, g0 + .1, zg - .2), (2 * GX, .12, .2), 'rust'); s.put(b, 'galerie', 'fixed', 'wood', [box(0, (g0 + HY - th) / 2, zg - .08, GX, (HY - th - g0) / 2, .1), *[box(x, g0 + .1, zg / 2, .09, .09, zg / 2) for x in np.linspace(-10.0, 10.0, 6)]])
    b = MB(); [b.tube([(x, g0 + .08, zg), (x, g0 + .08, zg + 1.0)], .025, 'rust', 5, caps=False) for x in np.linspace(-10.3, 10.3, 12)]; b.box((0, g0 + .08, zg + .45), (20.6, .03, .8), 'tin'); s.put(b, 'bruest', 'panel', 'tin', [box(0, g0 + .08, zg + .45, 10.3, .03, .42)], hp=90)
    for i, sx in enumerate((-1, 1)):
        n = 14; b = MB(); run = .365; x0 = sx * GX; B = []
        for k in range(n): z = zg * (n - k) / (n + 0) - zg / n; x = x0 + sx * (k + .5) * run * .9; b.box((x, 5.85, z + zg / n - .03), (.3, 1.7, .06), 'planks', grain=1)
        e = sx * n * run * .9; A = math.degrees(math.atan2(-zg * sx, abs(e))); M = T(x0 + e / 2, 5.85, zg / 2 - .05, ry=math.degrees(math.atan2(zg, abs(e))) * sx); s.put(b, f'tr{i}', 'fixed', 'wood', [mbox(M, (0, 0, 0), (math.hypot(zg, e) / 2, .85, .06))]); [None for _ in (A,)]
    return s
def rp_hiililava():
    """Coal stage: a high deck of timber from which baskets of coal were tipped into the engines. A stair at each end, planks along the edge to lie behind."""
    s = Set('rp_hiililava'); L, W, Z = 12.0, 4.4, 3.1; b = MB(); [b.box((x, y, Z / 2), (.28, .28, Z), 'oldlog') for x in np.linspace(-5.8, 5.8, 5) for y in (-2.0, 2.0)]; [strut(b, (x0, y, .2), (x0 + 2.9, y, Z - .2), .1, .18, 'oldlog') for x0 in (-5.8, 2.9) for y in (-2.0, 2.0)]; s.put(b, 'beine', 'fixed', 'log', [box(x, y, Z / 2, .15, .15, Z / 2) for x in np.linspace(-5.8, 5.8, 5) for y in (-2.0, 2.0)])
    b = MB(); b.box((0, 0, Z - .06), (L, W, .12), 'planks', grain=1); [b.box((0, y, Z - .24), (L, .2, .26), 'oldlog', grain=0) for y in (-2.0, 2.0)]; s.put(b, 'deck', 'fixed', 'wood', [box(0, 0, Z - .1, L / 2, W / 2, .12)])
    b = MB(); [b.box((0, sy * 2.15, Z + .2 + .24 * k), (L, .05, .21), 'planks', grain=0) for sy in (-1, 1) for k in range(4)]; [b.box((x, sy * 2.1, Z + .5), (.1, .1, 1.0), 'oldlog') for sy in (-1, 1) for x in np.linspace(-5.9, 5.9, 6)]; s.put(b, 'bord', 'panel', 'wood', [box(0, sy * 2.15, Z + .52, L / 2, .05, .5) for sy in (-1, 1)], hp=240)
    b = MB(); [b.box((x, .9, Z + .35), (.8, .8, .7), 'coal', (0, 0, x * 40), ch=.2) for x in (-2.5, -1.4, 2.8)]; s.put(b, 'korb', 'panel', 'rock', [box(-2, .9, Z + .35, .9, .4, .35), box(2.8, .9, Z + .35, .4, .4, .35)], hp=200)
    for i, sx in enumerate((-1, 1)):
        n = 13; b = MB(); run = .345
        for k in range(n): b.box((sx * (L / 2 + (k + .5) * run), -.9, Z - (k + 1) * Z / n + Z / n - .03), (.3, 1.7, .06), 'planks', grain=1)
        [strut(b, (sx * L / 2, y, Z - .1), (sx * (L / 2 + n * run), y, 0), .08, .24, 'oldlog') for y in (-1.75, -.05)]; M = T(sx * (L / 2 + n * run / 2), -.9, Z / 2 - .05, ry=math.degrees(math.atan2(Z, n * run)) * sx); s.put(b, f'tr{i}', 'fixed', 'wood', [mbox(M, (0, 0, 0), (math.hypot(Z, n * run) / 2, .85, .06))])
    return s
def rp_rata():
    """Twelve metres of track, light: for the many tracks of the yard."""
    s = Set('rp_rata', ground=False); L = 12.0; b = MB(); W = 1.62; A = [(-W - 1.0, -.1), (-W, .2), (W, .2), (W + 1.0, -.1)]
    for (y0, z0), (y1, z1) in zip(A, A[1:]): flat(b, [(-L / 2, y0, z0), (L / 2, y0, z0), (L / 2, y1, z1), (-L / 2, y1, z1)], 'ballast', None, .6)
    s.put(b, 'bed', 'fixed', 'rock', [box(0, 0, .0, L / 2, W, .2)] + [mbox(T(0, sy * (W + .5), -.05, rx=-sy * 16.7), (0, 0, 0), (L / 2, .52, .08)) for sy in (-1, 1)]); b = MB(); n = 18; [b.box((-L / 2 + (k + .5) * L / n, 0, .24), (.24, 2.6, .1), 'creosote', grain=1) for k in range(n)]; [(b.box((0, sy * G2, RT - .015), (L, .07, .03), 'steel', grain=0), b.box((0, sy * G2, RT - .08), (L, .03, .12), 'rust', grain=0)) for sy in (-1, 1)]; s.put(b, 'rail', 'panel', 'steel', [], ghost=True, hp=900); return s
def rp_rata_n():
    """Twelve metres of track without its bed: where the ground itself is as high as the ballast."""
    s = Set('rp_rata_n', ground=False); L = 12.0; b = MB(); n = 16; [b.box((-L / 2 + (k + .5) * L / n, 0, .235), (.24, 2.5, .09), 'creosote', grain=1) for k in range(n)]; [(b.box((0, sy * G2, RT - .015), (L, .07, .03), 'steel', grain=0), b.box((0, sy * G2, RT - .08), (L, .03, .12), 'rust', grain=0)) for sy in (-1, 1)]; s.put(b, 'rail', 'panel', 'steel', [], ghost=True, hp=900); return s
def rp_akselit():
    """Wheelsets that wait for a wagon."""
    s = Set('rp_akselit'); b = MB(); B = []
    for x, a in ((-1.1, 4), (0, -3), (1.12, 5)): M = T(x, 0, 0, rz=a); [b.lathe([(0, .05), (.42, .05), (.45, .06), (.5, .06), (.52, -.05), (.12, -.07), (.1, -.2), (0, -.2)], 'rust', 14, M=M @ T(0, sy * .74, .5, rx=90 * -sy)) for sy in (-1, 1)]; b.tube([(x, -.74, .5), (x, .74, .5)], .08, 'iron', 6, caps=False); B += [mbox(M, (0, sy * .76, .5), (.45, .08, .5)) for sy in (-1, 1)] + [mbox(M, (0, 0, .5), (.09, .7, .09))]
    [b.box((.1 * i, -.45 + .3 * i, .3 + .05 * i), (3.0, .24, .16), 'creosote', (0, 0, 4 * i - 5), grain=0) for i in range(4)]; [b.box((x, 0, .1), (.24, 1.3, .2), 'creosote', grain=1) for x in (-.55, .56)]; B.append(box(0, 0, .28, 1.35, .7, .26)); s.put(b, 'a', 'fixed', 'steel', B); return s
def rp_polkyt():
    """Old sleepers, stacked crosswise."""
    s = Set('rp_polkyt'); b = MB(); q = random.Random(7)
    for k in range(7): [b.box(((-1.0 + i * .5 if k % 2 == 0 else 0) + q.uniform(-.03, .03), (0 if k % 2 == 0 else -1.0 + i * .5), .08 + k * .165), (.25, 2.5, .16) if k % 2 == 0 else (2.5, .25, .16), 'creosote', (0, 0, q.uniform(-2, 2)), grain=1 if k % 2 == 0 else 0) for i in range(5) if k < 6 or i in (1, 2)]
    s.put(b, 'a', 'fixed', 'log', [box(0, 0, .5, 1.25, 1.25, .5), box(0, -.25, 1.07, 1.25, .4, .08)]); return s
def rp_valli():
    """A breastwork of old sleepers between stakes, as high as sandbags."""
    s = Set('rp_valli'); b = MB(); q = random.Random(17)
    for k in range(5): [b.box((x + (.18 if k % 2 else -.12) + q.uniform(-.05, .05), y + q.uniform(-.02, .02), .09 + k * .172), (2.55 if k % 2 else 2.8, .25, .165), 'creosote', (0, 0, q.uniform(-1, 1)), grain=0) for x, y in ((0, -.14), (.1, .14))]
    [b.box((x, y, .52), (.1, .1, 1.04), 'oldlog', (q.uniform(-3, 3), 0, 0), grain=2) for x in (-1.1, 1.05) for y in (-.32, .32)]
    s.put(b, 'a', 'fixed', 'log', [box(0, 0, .44, 1.5, .27, .44)]); return s
def rp_kiskot():
    """Rails in a low heap on two sleepers: enough for a man who lies down."""
    s = Set('rp_kiskot'); b = MB(); q = random.Random(9); [b.box((x, 0, .08), (.25, 2.0, .16), 'creosote', grain=1) for x in (-2, 2)]; [b.box((q.uniform(-.2, .2), -.6 + i * .3 + k * .15, .24 + k * .15), (7.0, .08, .14), 'rust', (0, 0, q.uniform(-.6, .6)), grain=0) for k in range(4) for i in range(5 - k)]; s.put(b, 'a', 'fixed', 'steel', [box(0, 0, .35, 3.5, .7, .35)]); return s
def rp_tynnyrit():
    """Oil drums: a row standing, some on top."""
    s = Set('rp_tynnyrit'); b = MB(); q = random.Random(11); B = []
    for x, y, z in [(-1.3 + k * .64, 0, 0) for k in range(5)] + [(-1.0 + k * .64, .6, 0) for k in range(4)] + [(-.95, .25, .88), (.4, .3, .88)]: c = q.choice(('rust', 'dgruen', 'dgruen', 'iron')); b.lathe([(.27, .02), (.29, .03), (.29, .28), (.305, .3), (.29, .32), (.29, .56), (.305, .58), (.29, .6), (.29, .85), (.27, .86), (0, .84)], c, 11, M=T(x + q.uniform(-.02, .02), y, z, rz=q.uniform(0, 90))); B.append(box(x, y, z + .43, .27, .27, .43))
    s.put(b, 'a', 'fixed', 'steel', B); return s
def rp_hiili():
    """Small heap of coal."""
    s = Set('rp_hiili'); b = MB(); h = lambda x, y: max(-.12, 1.15 * (1 - (x / 1.9) ** 2 - (y / 1.35) ** 2) * (1 + .1 * wave(x * 2, y * 2)) + .05 * wave(x * 5, y * 6)); grid(b, -2.0, 2.0, -1.45, 1.45, h, 'coal', 12, 9); s.put(b, 'a', 'fixed', 'rock', [box(0, 0, .3, 1.35, .95, .3), box(0, 0, .72, .85, .55, .16)]); return s
def rp_aukko():
    """Ten metres of the ash tunnel with a hole blown through the cover. The slabs lie as one broad ramp along one wall, so that one can really walk out there; broken lids stand on its edge, and the passage beside it stays free."""
    from teras2 import kanava, KF, KW
    s = kanava('rp_aukko', 10, seed=31, hole=(-4.4, 3.0)); b = MB(); B = []; q = random.Random(4); y0, y1 = -KW + .01, .14; xa, xb = 2.5, -3.5; up = lambda x: KF + (0.0 - KF) * min(1, max(0, (xa - x) / (xa - xb)))
    n = 9
    for i in range(n):  # what lies under the ramp
        x0 = 1.6 - i * (6.0 / n); x1 = x0 - 6.0 / n; h = up(x0) - .16; b.box(((x0 + x1) / 2, (y0 + y1) / 2, (KF - .1 + h) / 2), (x0 - x1 - .01, y1 - y0 - .06, h - KF + .1), q.choice(('clinker', 'brick', 'brick')), ch=.015); B.append(box((x0 + x1) / 2, (y0 + y1) / 2, (KF + h) / 2, (x0 - x1) / 2, (y1 - y0) / 2, (h - KF) / 2))
    a = math.degrees(math.atan2(-KF, xa - xb)); L = math.hypot(-KF, xa - xb); m = 3
    for i in range(m): t = (i + .5) / m; x, z = xa + (xb - xa) * t, KF - KF * t; M = T(x, (y0 + y1) / 2, z, ry=a) @ T(0, 0, -.09); b.box((0, 0, 0), (L / m - .02, y1 - y0, .18), 'concrete', (0, 0, 0), ch=.02, M=M); B.append(mbox(M, (0, 0, 0), (L / m / 2 + .02, (y1 - y0) / 2, .09)))
    b.box((-3.98, (y0 + y1) / 2, -.09), (.98, y1 - y0, .18), 'concrete', ch=.02); B.append(box(-3.98, (y0 + y1) / 2, -.09, .5, (y1 - y0) / 2, .09))
    for x, w, h in ((.55, 1.15, .62), (-.65, 1.1, .8), (-1.85, 1.2, .7), (-3.0, .95, .75)): z = up(x) + h - .55; z0 = KF - .05; b.box((x, y1 + .07, (z0 + z) / 2), (w, .13, z - z0), 'concrete', (q.uniform(-1.5, 1.5), q.uniform(-4, 4), 0), ch=.02); B.append(box(x, y1 + .07, (KF + z) / 2, w / 2 + .04, .07, (z - KF) / 2))
    b.box((-3.95, y1 + .07, (KF - .1) / 2), (.98, .12, -KF - .1), 'brick', ch=.01); B.append(box(-3.95, y1 + .07, KF / 2, .5, .07, -KF / 2)); s.put(b, 'f', 'fixed', 'concrete', B); return s
ALL = [rp_kori, rp_tavara, rp_tavara_h, rp_auki, rp_auki_h, rp_lava, rp_avo, rp_palo, rp_veturi, rp_tenderi, rp_juna_mies, rp_juna_tykki, rp_juna_veturi, rp_juna_vaunu, rp_poyta, rp_keha, rp_keha_p, rp_talli_a, rp_talli_b, rp_talli_c, rp_talli_d, rp_talli_e, rp_talli_m, rp_halli, rp_hiililava, rp_rata, rp_rata_n, rp_akselit, rp_polkyt, rp_valli, rp_kiskot, rp_tynnyrit, rp_hiili, rp_aukko]
def whole(f):
    """Parts nobody can bump into still need a place in the list of solid parts."""
    def g():
        s = f()
        for p in s.pieces.values():
            if not p['boxes']: p['boxes'] = [box(0, 0, 1.5, .1, .1, .1)]; p['ghost'] = True
        return s
    g.__name__ = f.__name__; return g
if __name__ == '__main__': main('ratapiha44', [whole(f) for f in ALL])
