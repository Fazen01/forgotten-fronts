"""Round the palace: arcades of the court, corner pavilions, iron fence and gate, park wall, terrace wall with its stairs, urns, statues behind boards, the great round basin.
Run: FF_SUMMER=1 tools/blender/build.sh palatsipiha.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palatsikit import *
AS, TOP = 'ashlar', 'trimstone'
def small(name): s = Set(name); s.sky = .72; return s
def blocks(b, M, x0, x1, y, z0, z1, sg=-1, mat=AS): face(b, M, x0, x1, z0, z1, mat, y, sg, None, 1.6)
def solidwall(b, M, x0, x1, y0, y1, z0, z1, mat=AS, top=None, ends=(1, 1)):
    blocks(b, M, x0, x1, y0, z0, z1, -1, mat); blocks(b, M, x0, x1, y1, z0, z1, 1, mat); quad(b, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top or mat, M, cell=1.6)
    for on, x, sg in ((ends[0], x0, -1), (ends[1], x1, 1)):
        if on: q = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]; quad(b, q if sg > 0 else q[::-1], mat, M, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)] if sg > 0 else [(y0, z1), (y1, z1), (y1, z0), (y0, z0)])
def vase(b, M, h=1.0, mat=WH, seg=14):
    k = h; b.lathe([(.16 * k, 0), (.17 * k, .05 * k), (.07 * k, .10 * k), (.06 * k, .17 * k), (.11 * k, .20 * k), (.22 * k, .32 * k), (.27 * k, .50 * k), (.24 * k, .64 * k), (.19 * k, .72 * k), (.29 * k, .82 * k), (.31 * k, .86 * k), (.27 * k, .87 * k), (.17 * k, .74 * k), (.0, .70 * k)], mat, seg, M)
    for i in range(6): a = i * math.pi / 3; b.tube([(math.cos(a) * .24 * k, math.sin(a) * .24 * k, .62 * k), (math.cos(a) * .29 * k, math.sin(a) * .29 * k, .50 * k), (math.cos(a) * .24 * k, math.sin(a) * .24 * k, .36 * k)], [.012 * k, .035 * k, .012 * k], mat, 5, caps=False, M=M)
# ---------------------------------------------------------------- arcade: three bays, 14.4 m, open to the court (south side of the model)
def pp_kaari():
    s = Set('pp_kaari'); s.sky = .9; L, W, H, t = 14.4, 3.6, 4.5, .5; b = MB(); quad(b, [(-L / 2, -W / 2 - .12, .16), (L / 2, -W / 2 - .12, .16), (L / 2, W / 2, .16), (-L / 2, W / 2, .16)], CK, None, None, 1.2); solidwall(b, None, -L / 2, L / 2, -W / 2 - .14, W / 2 + .02, -.6, .15, AS); s.put(b, 'floor', 'fixed', 'rock', [box(0, -.06, -.22, L / 2, W / 2 + .08, .375)])
    A = T(-L / 2, -W / 2 + t / 2, 0); B = T(L / 2, W / 2 - t / 2, 0, rz=180); xs = (2.4, 7.2, 12.0)
    wall(s, 'f', A, L, .1, H, (), [(x, 3.3, 3.35) for x in xs], YEL, 'palin', th=t, step=4.8, zs=[.1, H], corner=(0, 0), trim=None, frames=False, make=fpanel, mat='brick', core='brick', hp=620, seed=3)
    [archtop(s, f'fa{i}', A, x, 3.3, 3.35, .95, t, YEL, 'palin', hp=300, kind='wall') for i, x in enumerate(xs)]
    wall(s, 'b', B, L, .1, H, [(2.4, 1.3, 1.1, 3.1), (12.0, 1.3, 1.1, 3.1)], [(7.2, 1.5, 2.7)], YEL, 'palin', th=t, step=4.8, zs=[.1, H], corner=(0, 0), trim=None, frames=False, make=fpanel, mat='brick', core='brick', hp=620, seed=5)
    [pwin(s, f'wb{i}', B, x, 1.3, 1.1, 3.1, t, style='key') for i, x in enumerate((2.4, 12.0))]
    b = MB(); [ybox(b, 7.2 + sg * .75 - .09, 7.2 + sg * .75 + .09, -t / 2 - .05, t / 2 + .05, .1, 2.86, WH, B) for sg in (-1, 1)]; ybox(b, 7.2 - .92, 7.2 + .92, -t / 2 - .07, t / 2 + .07, 2.7, 2.92, WH, B); s.put(b, 'bframe', 'window', 'brick', [mbox(B, (7.2, 0, 2.8), (.9, .3, .1))], ghost=True, hp=200)
    for i, x in enumerate((0, 4.8, 9.6, 14.4)): pilaster(s, f'p{i}', A, min(max(x, .3), L - .3), .1, H - .42, t / 2, .6 if x in (0, 14.4) else .72, .10)
    b = MB()
    for i, x in enumerate(xs):  # arches of white stone, a shell on top of each
        n = 14; P = [(x + 1.65 * -math.cos(k * math.pi / n), 2.40 + .95 * math.sin(k * math.pi / n)) for k in range(n + 1)]; b = MB(); [quad(b, [(p[0], -t / 2 - .06, p[1]), (q[0], -t / 2 - .06, q[1]), (x + (q[0] - x) * 1.13, -t / 2 - .06, 2.4 + (q[1] - 2.4) * 1.2), (x + (p[0] - x) * 1.13, -t / 2 - .06, 2.4 + (p[1] - 2.4) * 1.2)][::-1], WH, A, cell=2) for p, q in zip(P, P[1:])]; face(b, A, x - .34, x + .34, 3.28, 3.86, STU, -t / 2 - .10, -1, CART, 9); s.put(b, f'arc{i}', 'window', 'brick', [mbox(A, (x, -t / 2, 3.2), (1.7, .06, .5))], ghost=True, hp=200)
    bands(s, 'bf', A, L, H - .42, [(0, .14, .10), (.30, .42, .26)], t / 2, WH, 4.8); bands(s, 'bb', B, L, H - .42, [(0, .14, .10), (.30, .42, .26)], t / 2, WH, 4.8)
    for i in range(3):
        a, e = -L / 2 + 4.8 * i, -L / 2 + 4.8 * (i + 1); b = MB(); quad(b, [(a, W / 2 - t, H - .1), (e, W / 2 - t, H - .1), (e, -W / 2 + t, H - .1), (a, -W / 2 + t, H - .1)], 'palceil', None, None, 1.6); quad(b, [(a, -W / 2 + .3, H + .05), (e, -W / 2 + .3, H + .05), (e, W / 2 - .3, H + .05), (a, W / 2 - .3, H + .05)], 'lead', None, None, 1.6); s.put(b, f'roof{i}', 'roof', 'wood', [box((a + e) / 2, 0, H - .02, 2.4, W / 2 - .3, .07)], hp=260)
        for sg in (-1, 1):
            b = MB(); M = T(0, sg * (W / 2 - .22), 0); balus(b, M, a + .24, e - .24, H, .86, WH, .27); ybox(b, a - .0, a + .24, -.15, .15, H, H + .94, WH, M); ybox(b, e - .24, e, -.15, .15, H, H + .94, WH, M); s.put(b, f'ba{i}{sg > 0:d}', 'panel', 'stone', [mbox(M, ((a + e) / 2, 0, H + .43), (2.4, .1, .43))], hp=140)
        b = MB(); M = T(a + (0 if i else .24), -W / 2 + .22, H + .94); vase(b, M, .95); s.put(b, f'vase{i}', 'window', 'stone', [mbox(M, (0, 0, .4), (.25, .25, .4))], ghost=True, hp=40)
        b = MB(); x = (a + e) / 2; b.tube([(x, 0, H - .1), (x, 0, 3.35)], .012, 'iron', 4, caps=False); b.lathe([(0, 3.34), (.12, 3.30), (.17, 3.0), (.12, 2.92), (0, 2.9)], 'iron', 6, T(x, 0, 0)); s.put(b, f'lyhty{i}', 'window', 'steel', [box(x, 0, 3.1, .15, .15, .2)], ghost=True, hp=8)
    return s
# ---------------------------------------------------------------- corner pavilion 8.4 x 8.4: doors in the south, east and north
def pp_paviljonki():
    s = Set('pp_paviljonki'); s.sky = .94; W = D = 8.4; t = .55; F0, H = .45, 4.9; sh = Shell(s, W, D, t, 2.8); w = [(-2.6, 1.2, F0 + .85, F0 + 3.0), (2.6, 1.2, F0 + .85, F0 + 3.0)]; wins = {'s': w, 'e': w, 'n': w, 'o': [*w, (0, 1.2, F0 + .85, F0 + 3.0)]}; doors = {'s': [(0, 1.4, 2.9)], 'e': [(0, 1.4, 2.9)], 'n': [(0, 1.4, 2.9)]}
    sh.storey(0, F0, H, YEL, 'silkgreen', {k: [(*q[:4], {'open': 1}) for q in v] for k, v in wins.items()}, doors, 61, step=2.8, make=fpanel, hp=700)
    for d in 'seno':
        [pwin(s, f'w{d}{i}', sh.F[d], sh.u(d, q[0]), q[1], q[2], q[3], t, style='key') for i, q in enumerate(wins[d])]
        for i, q in enumerate(doors.get(d, ())): pdoor(s, f'd{d}', sh.F[d], sh.u(d, 0), 1.4, 2.9 - .35, t, F0, (96, 102), -1, False, leaves=2)
        [pilaster(s, f'p{d}{i}', sh.F[d], x, F0, H - .55, t / 2, .62, .10) for i, x in enumerate((.31, W - .31))]; bands(s, f'b{d}', sh.F[d], W, H - .55, [(0, .14, .10), (.40, .55, .34)], t / 2, WH, 2.8, (.34, .34), rel=(.14, .26, LA, .04))
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F0, AS)]
    for d in 'sen': M = sides(W, D)['seno'.index(d)]; B += steps(b, M, W / 2, 2.2, F0, 2, TOP, 0, .32)
    s.put(b, 'base', 'fixed', 'rock', B); deck(s, 'fl', -W / 2 + t, W / 2 - t, -D / 2 + t, D / 2 - t, F0, PQ, 3, 3, 'fixed', cell=1.4); deck(s, 'up', -W / 2 + t - .1, W / 2 - t + .1, -D / 2 + t - .1, D / 2 - t + .1, H, 'planks', 3, 3, ceiling='palceil', hp=300, cell=3)
    zr = hip_roof(s, W, D, H, 36, .45, 3, 1, ROOF, 'planks', WH, 200); b = MB(); b.lathe([(.55, zr - .35), (.5, zr + .1), (.62, zr + .16), (.42, zr + .55), (.12, zr + .85), (.08, zr + 1.2), (.17, zr + 1.35), (.12, zr + 1.5), (.02, zr + 1.95)], 'giltpl', 10); s.put(b, 'huippu', 'chimney', 'steel', [box(0, 0, zr + .7, .3, .3, .8)], hp=90)
    tilestove(s, 'st', -W / 2 + t + .75, D / 2 - t - .5, F0, 3.2, 0, mat='ceramic'); table(s, 'tb', -1.6, -1.6, F0, 1.6, .85, 12, on=()); chair(s, 'c0', -1.6, -2.7, F0, 8); chair(s, 'c1', -2.9, -1.4, F0, -84); sacks(s, 'sk', 2.6, -3.3, F0, 3, 2, 0, 8); crate(s, 'k0', 2.9, 2.9, F0, 1.1, .75, .7, 6); crate(s, 'k1', 2.85, 2.9, F0 + .73, .8, .6, .5, 20); straw(s, 'sw', 1.0, 2.8, F0, 1.9, .9, 86, 2); return s
# ---------------------------------------------------------------- fence, gate, walls
def spear(b, x, y, z0, z1, M=None, r=.012): b.tube([(x, y, z0), (x, y, z1)], r, 'iron', 4, caps=False, M=M); b.tube([(x, y, z1 - .02), (x, y, z1 + .05), (x, y, z1 + .16)], [.012, .032, .002], 'giltpl', 4, caps=False, M=M)
def pier(s, id, x, y, h=2.9, w=.72, v=1.0, M=None):
    b = MB(); [solidwall(b, M, x - a, x + a, y - a, y + a, z0, z1, m) for a, z0, z1, m in ((w / 2 + .10, -.5, .42, AS), (w / 2, .42, h - .24, YEL), (w / 2 + .10, h - .24, h - .10, WH), (w / 2 + .16, h - .10, h, WH))]; [face(b, T(x, y, 0, rz=r) if M is None else M @ T(x, y, 0, rz=r), -w / 2 + .09, w / 2 - .09, .62, h - .45, STU, -w / 2 - .012, -1, LEAF, 9) for r in (0, 90, 180, 270)]; vase(b, (M or T()) @ T(x, y, h), v) if v else None; s.put(b, id, 'wall', 'brick', [mbox(M or T(), (x, y, h / 2 - .25), (w / 2 + .05, w / 2 + .05, h / 2 + .25))], hp=900)
def pp_aita():
    """Iron fence on a stone foot, 5.2 m, a stone post at its left end."""
    s = small('pp_aita'); L = 5.2; pier(s, 'pier', -L / 2, 0, 2.7, .62, .8); b = MB(); solidwall(b, None, -L / 2 + .36, L / 2 - .30, -.2, .2, -.5, .5, AS, TOP); s.put(b, 'foot', 'fixed', 'rock', [box(.03, 0, 0, L / 2 - .33, .2, .5)])
    for k in range(2):
        a, e = (-L / 2 + .36, .03) if k == 0 else (.03, L / 2 - .30); b = MB(); [ybox(b, a, e, -.02, .02, z, z + .045, 'iron') for z in (.62, 1.0, 2.0)]; n = round((e - a) / .165); [spear(b, a + (e - a) * (i + .5) / n, 0, .5, 2.22 + .12 * math.sin((a + (e - a) * (i + .5) / n + L / 2) / L * math.pi)) for i in range(n)]
        for i in range(0, n - 1, 2): x = a + (e - a) * (i + 1) / n; b.tube([(x + math.cos(t_ * .7854) * .068, 0, .84 + math.sin(t_ * .7854) * .12) for t_ in range(9)], .008, 'giltpl', 3, caps=False)
        s.put(b, f'bars{k}', 'panel', 'steel', [box((a + e) / 2, 0, 1.45, (e - a) / 2, .03, .95)], hp=160)
    return s
def pp_portti():
    """The great gate: two pairs of stone posts, wings of iron and gold that stand open, one hangs crooked."""
    s = small('pp_portti'); [pier(s, f'p{i}', x, 0, 4.0 if abs(x) < 4 else 3.1, .95 if abs(x) < 4 else .7, 1.3 if abs(x) < 4 else .9) for i, x in enumerate((-5.2, -3.3, 3.3, 5.2))]
    for sg in (-1, 1):
        b = MB(); solidwall(b, None, *sorted((sg * 3.78, sg * 4.85)), -.2, .2, -.5, .5, AS, TOP); s.put(b, f'f{sg > 0:d}', 'fixed', 'rock', [box(sg * 4.3, 0, 0, .53, .2, .5)]); b = MB(); [ybox(b, *sorted((sg * 3.78, sg * 4.85)), -.02, .02, z, z + .045, 'iron') for z in (.62, 2.1)]; [spear(b, sg * (3.88 + .165 * i), 0, .5, 2.4) for i in range(6)]; s.put(b, f'sb{sg > 0:d}', 'panel', 'steel', [box(sg * 4.3, 0, 1.5, .53, .03, 1.0)], hp=160)
        M = T(sg * 2.80, .1, .06) @ T(rz=(78 if sg < 0 else -106)) @ (T(ry=5, rx=4) if sg > 0 else T()); w = 2.6; b = MB(); u = lambda x: x if sg < 0 else -x; top = lambda x: 2.5 + .9 * (x / w) ** 1.6
        [b.tube([(u(x), 0, .1), (u(x), 0, top(x))], .026 if x in (0, w) else .013, 'iron', 5, caps=False, M=M) for x in [w * i / 14 for i in range(15)]]; [b.tube([(u(x), 0, top(x)), (u(x), 0, top(x) + .07), (u(x), 0, top(x) + .2)], [.012, .036, .002], 'giltpl', 4, caps=False, M=M) for x in [w * i / 14 for i in range(1, 15)]]; [ybox(b, *sorted((u(0), u(w))), -.022, .022, z, z + .05, 'iron', M) for z in (.12, 1.05, 2.2)]
        for i in range(4):
            for sg2 in (-1, 1): c = (.33 + .65 * i, .62); b.tube([(u(c[0] + sg2 * .15 * (1 - t_ / 14) * math.cos(t_ * .62) + sg2 * .10), 0, c[1] + .30 * (1 - t_ / 16) * math.sin(t_ * .62)) for t_ in range(13)], .012, 'giltpl', 4, caps=False, M=M)
        s.put(b, f'wing{sg > 0:d}', 'panel', 'steel', [mbox(M, (u(w / 2), 0, 1.4), (w / 2, .03, 1.35))], hp=220)
    return s
def coping(b, a, e, H, t, M=None):
    for sg in (-1, 1): q = [(a, sg * (t / 2 + .13), H - .02), (e, sg * (t / 2 + .13), H - .02), (e, 0, H + .24), (a, 0, H + .24)]; quad(b, q if sg < 0 else q[::-1], 'tiles', M, cell=.9); q = [(a, sg * (t / 2 + .13), H - .02), (e, sg * (t / 2 + .13), H - .02), (e, sg * t / 2, H - .02), (a, sg * t / 2, H - .02)]; quad(b, q[::-1] if sg < 0 else q, WH, M, cell=2)
    [quad(b, [(x, -t / 2 - .13, H - .02), (x, t / 2 + .13, H - .02), (x, .01, H + .23), (x, -.01, H + .23)][::1 if x > a else -1], WH, M, cell=2) for x in (a, e)]
def pp_muuri():
    """Plastered wall of the park, 8 m, 2.4 m high, with a roof of red tiles; a pillar at its left end."""
    s = small('pp_muuri'); L, H, t = 8.0, 2.35, .5
    for i in range(2): a, e = -4 + 4 * i, 4 * i; b = MB(); solidwall(b, None, a, e, -t / 2 - .06, t / 2 + .06, -.7, .45, AS, None, (i == 0, i == 1)); [ledge(b, None, a, e, .45, .5, .06, AS, sg * t / 2, sg) for sg in (-1, 1)]; solidwall(b, None, a, e, -t / 2, t / 2, .45, H, YEL, None, (i == 0, i == 1)); coping(b, a, e, H, t); s.put(b, f'm{i}', 'wall', 'brick', [box((a + e) / 2, 0, H / 2 - .2, 2.0, t / 2, H / 2 + .3)], hp=650)
    b = MB(); x = -4; [solidwall(b, None, x - a, x + a, -a, a, z0, z1, m) for a, z0, z1, m in ((.46, -.7, .5, AS), (.40, .5, 2.6, YEL), (.50, 2.6, 2.74, WH))]; b.lathe([(.36, 2.74), (.30, 2.82), (.12, 2.9), (.14, 2.98), (.22, 3.1), (.22, 3.22), (.13, 3.34), (0, 3.38)], WH, 12, T(x, 0, 0)); s.put(b, 'post', 'wall', 'brick', [box(x, 0, 1.0, .42, .42, 1.7)], hp=800); return s
def pp_muurirei():
    """The same wall with a hole shot through it."""
    s = small('pp_muurirei'); L, H, t = 8.0, 2.35, .5; sm = lambda q: (lambda w: w * w * (3 - 2 * w))(max(0, min(1, q)))
    torn(s, 'w', T(-4, -t / 2), 8, -.5, lambda x: .5 + 2.3 * sm((2.1 - x) / 1.1) + 2.3 * sm((x - 5.4) / 1.2) - .32 * sm((x - 2.4) / .6) * sm((5.2 - x) / .6) + .12 * math.sin(x * 5), YEL, YEL, t, 4, 21, hp=500); b = MB(); x = -4; [solidwall(b, None, x - a, x + a, -a, a, z0, z1, m) for a, z0, z1, m in ((.46, -.7, .5, AS), (.40, .5, 2.6, YEL), (.50, 2.6, 2.74, WH))]; b.lathe([(.36, 2.74), (.30, 2.82), (.12, 2.9), (.14, 2.98), (.22, 3.1), (.22, 3.22), (.13, 3.34), (0, 3.38)], WH, 12, T(x, 0, 0)); s.put(b, 'post', 'wall', 'brick', [box(x, 0, 1.0, .42, .42, 1.7)], hp=800)
    for i, (a, e) in enumerate(((-4, -2.55), (2.95, 4))): b = MB(); coping(b, a, e, H - .03, t); s.put(b, f'cop{i}', 'window', 'brick', [box((a + e) / 2, 0, H + .1, (e - a) / 2, t / 2, .1)], ghost=True, hp=200)
    b = MB(); q = random.Random(7); [b.box((q.gauss(-.1, .9), q.gauss(0, .75), .05 + .05 * (i % 3)), (q.uniform(.14, .36), q.uniform(.12, .24), q.uniform(.08, .15)), q.choice(('brick', YEL, 'brick', 'tiles')), (q.uniform(-14, 14), q.uniform(-14, 14), q.uniform(0, 180)), ch=0) for i in range(30)]; s.put(b, 'kivet', 'window', 'brick', [box(0, 0, .05, 1.2, .8, .05)], ghost=True, hp=900); return s
# ---------------------------------------------------------------- terrace: the wall is 1.8 m high (origin at its foot), its front looks south
def terrace(name, L=4.0, broken=False):
    s = small(name); H, D = 1.8, 1.1; b = MB(); blocks(b, None, -L / 2, L / 2, 0, -.6, .3); [ledge(b, None, -L / 2, L / 2, z0, z1, d, m, 0, -1) for z0, z1, d, m in ((-.6, .28, .10, AS), (H - .26, H - .10, .07, WH), (H - .10, H + .03, .16, WH))]; blocks(b, None, -L / 2, L / 2, 0, .28, H - .26); face(b, None, -L / 2 + .55, L / 2 - .55, .48, H - .42, YEL, -.022, -1); frame_(b, T(), -L / 2 + .55, L / 2 - .55, .48, H - .42, -.022, -1, .07, WH); quad(b, [(-L / 2, -.16, H + .03), (L / 2, -.16, H + .03), (L / 2, D, H + .03), (-L / 2, D, H + .03)], TOP, None, None, 1.4)
    [quad(b, [(x, -.10, -.6), (x, D, -.6), (x, D, H + .03), (x, -.10, H + .03)][::1 if x > 0 else -1], AS, None, cell=1.6) for x in (-L / 2, L / 2)]; s.put(b, 'wall', 'fixed', 'rock', [box(0, D / 2 - .05, H / 2 - .285, L / 2, D / 2 + .05, H / 2 + .315)])
    b = MB(); M = T(0, .18, 0); z = H + .03; balus(b, M, -L / 2 + .26, L / 2, z, .84); s.put(b, 'balus', 'panel', 'stone', [mbox(M, (.13, 0, z + .42), (L / 2 - .13, .1, .42))], hp=170); b = MB(); ybox(b, -L / 2 - .24, -L / 2 + .26, -.24, .24, z, z + .84, WH, M); ybox(b, -L / 2 - .29, -L / 2 + .31, -.29, .29, z + .84, z + .95, WH, M); s.put(b, 'post', 'panel', 'stone', [mbox(M, (-L / 2, 0, z + .47), (.26, .26, .47))], hp=260); return s
def pp_terassi(): return terrace('pp_terassi')
def pp_terassiB():
    """A bay a shell has torn out: broken ends left and right, blocks on the ramp between them."""
    s = small('pp_terassiB'); H = 1.8; q = random.Random(9)
    for sg in (-1, 1):
        b = MB(); B = []; z = -.5
        for k in range(6): h = .4; w = max(.12, .85 - .13 * k + q.uniform(-.12, .16)) if k < 6 else 0; x = sg * (2.0 - w / 2); ybox(b, x - w / 2, x + w / 2, -.02, 1.1, z, z + h - .012, AS); B.append(box(x, .54, z + h / 2, w / 2, .56, h / 2)); z += h
        s.put(b, f'end{sg > 0:d}', 'fixed', 'rock', B)
    b = MB(); [b.box((q.uniform(-1.5, 1.5), y, .05 + max(0, (y + 2.4) / 3.6) * 1.75), (q.uniform(.4, .8), q.uniform(.3, .45), q.uniform(.22, .36)), q.choice((AS, AS, WH, YEL)), (q.uniform(-16, 16) - 20, q.uniform(-12, 12), q.uniform(0, 180)), ch=.02) for y in [q.uniform(-2.8, 1.0) for _ in range(13)]]; [b.tube([(q.uniform(-1.5, 1.5), -2.4, .10), (q.uniform(-1.5, 1.5), -2.0, .14), (q.uniform(-1.5, 1.5), -1.9, .12)], [.05, .075, .04], WH, 6) for _ in range(3)]; s.put(b, 'kivet', 'window', 'stone', [box(0, -.8, .4, 1.4, 1.4, .3)], ghost=True, hp=9000); return s
def stairs_(name, W):
    """Stairs from the terrace down to the garden; the origin lies at the foot of the wall, in its line."""
    s = small(name); H, n, run = 1.8, 11, .36; b = MB(); B = []; w = W / 2 - .38
    for i in range(n): z = H + .03 - (H + .03) * i / n; y = -run * i; ybox(b, -w, w, y - run, y + (1.1 if i == 0 else .04), -.5 if i > n - 2 else z - .34, z, TOP); B.append(box(0, y - run / 2 + (.55 if i == 0 else 0), (z - .5) / 2, w, run / 2 + (.55 if i == 0 else 0), (z + .5) / 2))
    s.put(b, 'steps', 'fixed', 'rock', B)
    for sg in (-1, 1):
        x = sg * (W / 2 - .19); b = MB(); L = run * n; v = [(x - .19, 1.1, -.5), (x + .19, 1.1, -.5), (x + .19, -L - .5, -.5), (x - .19, -L - .5, -.5), (x - .19, 1.1, H + .42), (x + .19, 1.1, H + .42), (x + .19, 0, H + .42), (x - .19, 0, H + .42), (x + .19, -L - .1, .46), (x - .19, -L - .1, .46), (x + .19, -L - .5, .46), (x - .19, -L - .5, .46)]
        for f in ((4, 7, 6, 5), (7, 9, 8, 6), (9, 11, 10, 8), (3, 2, 10, 11), (0, 4, 5, 1), (1, 5, 6, 8, 10, 2), (0, 3, 11, 9, 7, 4)): p = [v[i] for i in f]; b.add(p, [tuple(range(len(p)))[::-1]], [[((r[1] if f[0] in (0, 1) and len(f) > 4 else r[0]) / 1.6, (r[2] if len(f) > 4 or f in ((3, 2, 10, 11), (0, 4, 5, 1)) else r[1]) / 1.6) for r in p][::-1]], AS if len(f) > 4 else TOP)
        k = math.atan2(H - .04, L + .1); s.put(b, f'side{sg > 0:d}', 'fixed', 'rock', [box(x, .55, H / 2 - .04, .19, .55, H / 2 + .46), mbox(T(x, 0, H + .42) @ T(rx=math.degrees(k)), (0, -math.hypot(H - .04, L + .1) / 2, -.35), (.19, math.hypot(H - .04, L + .1) / 2, .35)), box(x, -L - .3, -.02, .19, .2, .48)]); b = MB(); vase(b, T(x, -L - .3, .46), .95); s.put(b, f'v{sg > 0:d}', 'panel', 'stone', [box(x, -L - .3, .88, .24, .24, .42)], hp=60); b = MB(); vase(b, T(x, .85, H + .42), .95); s.put(b, f'u{sg > 0:d}', 'panel', 'stone', [box(x, .85, H + .84, .24, .24, .42)], hp=60)
    return s
def pp_portaat(): return stairs_('pp_portaat', 10.0)
def pp_portaatS(): return stairs_('pp_portaatS', 4.0)
# ---------------------------------------------------------------- single things
def pedestal(b, h=1.1, w=.9): [solidwall(b, None, -a, a, -a, a, z0, z1, m) for a, z0, z1, m in ((w / 2 + .12, -.4, .16, AS), (w / 2 + .05, .16, .26, WH), (w / 2, .26, h - .16, AS), (w / 2 + .06, h - .16, h - .08, WH), (w / 2 + .10, h - .08, h, WH))]; [face(b, T(rz=r), -w / 2 + .1, w / 2 - .1, .36, h - .26, STU, -w / 2 - .012, -1, CART, 9) for r in (0, 90, 180, 270)]
def pp_urna(): s = small('pp_urna'); b = MB(); pedestal(b, .95, .72); s.put(b, 'jalka', 'fixed', 'rock', [box(0, 0, .3, .42, .42, .65)]); b = MB(); vase(b, T(0, 0, .95), 1.35, WH, 18); s.put(b, 'urna', 'panel', 'stone', [box(0, 0, 1.52, .34, .34, .57)], hp=70); return s
def pp_patsas():
    """A statue behind boards, as they were hidden from splinters in the war; straw sticks out of the joints."""
    s = small('pp_patsas'); b = MB(); pedestal(b, 1.15, 1.0); s.put(b, 'jalka', 'fixed', 'rock', [box(0, 0, .38, .56, .56, .77)]); b = MB(); q = random.Random(4); w, z0, z1 = .46, 1.15, 3.25
    for r in range(4):
        M = T(rz=90 * r); n = 5
        for i in range(n): a = -w + 2 * w * i / n; e = a + 2 * w / n - .012; g = .12 if (r, i) == (0, 3) else 0; ybox(b, a, e, -w - .03, -w, z0 + q.uniform(-.0, .05) + g, z1 + q.uniform(-.06, .06), 'planks', M @ T(rz=q.uniform(-.6, .6)))
        [ybox(b, -w - .05, w + .05, -w - .065, -w - .03, z, z + .11, 'planks', M) for z in (z0 + .25, z0 + 1.05, z1 - .3)]
    v = [(-w - .1, -w - .1, z1), (w + .1, -w - .1, z1), (w + .1, w + .1, z1), (-w - .1, w + .1, z1), (0, 0, z1 + .5)]; [b.add([v[i], v[(i + 1) % 4], v[4]], [(0, 1, 2)], [[(0, 0), (1, 0), (.5, .7)]], 'planks') for i in range(4)]; quad(b, [v[3], v[2], v[1], v[0]], 'planks'); quad(b, [(-w + .02, -w + .03, z0 + .02), (w - .02, -w + .03, z0 + .02), (w - .02, -w + .03, z1), (-w + .02, -w + .03, z1)], 'pstraw', None, cell=.6)
    [b.tube([(q.uniform(-.4, .4), -w - .02, z0 + q.uniform(.0, 1.9)), (q.uniform(-.4, .4), -w - .12, z0 + q.uniform(.0, 1.9))], [.012, .002], 'pstraw', 3) for _ in range(0)]; s.put(b, 'laudat', 'panel', 'wood', [box(0, 0, (z0 + z1) / 2, w, w, (z1 - z0) / 2)], hp=140); return s
def pp_kello():
    """Sundial of brass on a stone foot."""
    s = small('pp_kello'); b = MB(); b.lathe([(.42, -.3), (.42, .12), (.30, .16), (.17, .26), (.13, .5), (.15, .72), (.22, .82), (.34, .88), (.36, .96), (0, .96)], WH, 14); b.lathe([(.27, .962), (.27, .985), (0, .985)], 'brass', 20); b.add([(0, -.16, .985), (0, .16, .985), (0, .16, 1.24)], [(0, 1, 2), (2, 1, 0)], [[(0, 0), (1, 0), (1, 1)]] * 2, 'brass'); s.put(b, 'kello', 'panel', 'stone', [box(0, 0, .4, .22, .22, .6)], hp=200); return s
def pp_penkki():
    s = small('pp_penkki'); b = MB(); [ybox(b, -.95, .95, -.24 + .125 * i, -.13 + .125 * i, .44, .475, 'white') for i in range(4)]; [b.box((0, .30 + .03 * i, .60 + .13 * i), (1.9, .03, .10), 'white', (10, 0, 0)) for i in range(3)]
    for x in (-.8, .8): b.tube([(x, -.22, 0), (x, -.18, .25), (x, -.22, .44), (x, .24, .44), (x, .34, .92)], .022, 'iron', 6); b.tube([(x, .22, .44), (x, .20, .2), (x, .30, 0)], .022, 'iron', 6); b.tube([(x, -.22, .44), (x, -.24, .62), (x, -.05, .68), (x, .30, .66)], .018, 'iron', 5)
    s.put(b, 'penkki', 'panel', 'wood', [box(0, 0, .24, .95, .25, .24), mbox(T(0, .33, .72) @ T(rx=-12), (0, 0, 0), (.95, .03, .2))], hp=60); return s
def pp_allas():
    """Rim of the great round basin, 9 m from the middle, and its fountain of two bowls, dry since the war."""
    s = small('pp_allas'); n = 32; r0, r1 = 8.95, 9.55; prof = [(r1, -.35), (r1, .22), (r1 + .10, .24), (r1 + .10, .42), (r0 - .06, .42), (r0 - .06, .26), (r0, .24), (r0, -1.1)]
    for k in range(8):
        b = MB(); B = []
        for i in range(4):
            a0, a1 = (k * 4 + i) * 2 * math.pi / n, (k * 4 + i + 1) * 2 * math.pi / n; P = lambda a, q: (math.cos(a) * q[0], math.sin(a) * q[0], q[1]); u = 0
            for p, q in zip(prof, prof[1:]): l = math.dist(p, q); quad(b, [P(a0, p), P(a1, p), P(a1, q), P(a0, q)], WH if .2 < p[1] else AS, None, [(a0 * r1, u), (a1 * r1, u), (a1 * r1, u + l), (a0 * r1, u + l)]); u += l
            am = (a0 + a1) / 2; B.append(mbox(T(rz=math.degrees(am)), ((r0 + r1) / 2 + .02, 0, -.33), ((r1 - r0) / 2 + .08, math.pi * r1 / n + .02, .75)))
        s.put(b, f'reuna{k}', 'fixed', 'rock', B)
    b = MB(); q = random.Random(3); [rock(b, (math.cos(i * .9) * .75, math.sin(i * .9) * .75, -.55), .62, i, (1, 1, .8), 'rock', 8, 5) for i in range(7)]; b.lathe([(.62, -.9), (.60, .2), (.34, .34), (.28, .7), (.40, .84), (.85, .95), (1.55, 1.18), (1.80, 1.40), (1.86, 1.46), (1.76, 1.47), (1.45, 1.28), (.6, 1.10), (.26, 1.08), (.20, 1.35), (.17, 1.8), (.24, 1.92), (.55, 2.02), (.88, 2.22), (.92, 2.27), (.85, 2.27), (.5, 2.12), (.14, 2.10), (.13, 2.35), (.24, 2.5), (.26, 2.68), (.16, 2.9), (0, 3.02)], WH, 20)
    for i in range(12): a = i * math.pi / 6; b.tube([(math.cos(a) * 1.05, math.sin(a) * 1.05, 1.0), (math.cos(a) * 1.55, math.sin(a) * 1.55, 1.15), (math.cos(a) * 1.82, math.sin(a) * 1.82, 1.38)], [.02, .07, .03], WH, 5, caps=False)
    s.put(b, 'suihku', 'fixed', 'rock', [box(0, 0, -.1, .55, .55, 1.0), box(0, 0, 1.25, 1.3, 1.3, .16), box(0, 0, 1.9, .3, .3, .9)]); return s
def pp_raunio():
    """What has come down from the torn corner of the palace: bricks, beams and sheets of the roof on the heap one can climb. The heap itself is ground; origin at the foot of the wall."""
    s = small('pp_raunio'); q = random.Random(12); f = lambda x, y: 5.75 * max(0, min(1, 1 + y / 9.5)) * max(0, min(1, (4.6 - abs(x)) / 2.6)); b = MB()
    for i in range(70):
        x, y = q.uniform(-3.6, 3.6), q.uniform(-10.5, -.4); m = q.choice(('brick', 'brick', YEL, 'brick', WH)); b.box((x, y, f(x, y) + .03), (q.uniform(.22, .62), q.uniform(.18, .42), q.uniform(.12, .3)), m, (q.uniform(-25, 25) - 31, q.uniform(-25, 25), q.uniform(0, 180)), ch=0)
    for i in range(9): x, y = q.uniform(-2.8, 2.8), q.uniform(-9, -1.5); a = q.uniform(0, 6.28); l = q.uniform(1.0, 2.1); u, w = x + math.cos(a) * l, y + math.sin(a) * l; strut(b, (x, y, f(x, y) + .10), (u, w, f(u, w) + .14), .16, .18, 'wood')
    for i in range(6):
        x, y = q.uniform(-2.8, 2.8), q.uniform(-9.5, -2.0); M = T(x, y, f(x, y) + .16) @ T(rx=-31 + q.uniform(-9, 9), rz=0) @ T(rz=q.uniform(-40, 40)); w, l = q.uniform(.5, .8), q.uniform(.7, 1.3); [quad(b, [(-w, -l, 0), (w, -l, .06), (w, l, 0), (-w, l, .05)][::sg], ROOF, M) for sg in (1, -1)]
    s.put(b, 'kivet', 'window', 'brick', [box(0, -5, 2.6, 3, 4, .4)], ghost=True, hp=9000); return s
if __name__ == '__main__': main('palatsipiha', [pp_raunio, pp_kaari, pp_paviljonki, pp_aita, pp_portti, pp_muuri, pp_muurirei, pp_terassi, pp_terassiB, pp_portaat, pp_portaatS, pp_urna, pp_patsas, pp_kello, pp_penkki, pp_allas])
