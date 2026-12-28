"""The round stable yard of the palace: eight houses of boulders and brick in a ring, with two gate towers. Horse boxes behind arches, the coach house with the golden coach, one house burnt out.
Every house is 12 x 7 m and turns its front (-y) to the yard. Run: FF_SUMMER=1 tools/blender/build.sh tallit.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palatsikit import *
ST, BR, TR = 'stonep', 'brick', 'trimstone'; W, D, TH, F0, H = 12.0, 7.0, .5, .12, 4.0
def small(name, sky=.8): s = Set(name); s.sky = sky; return s
def brickframe(s, id, M, x, w, z0, z1, rise=0, th=TH, arch=True):
    """Red bricks round an opening, on both sides of the wall."""
    b = MB()
    for y in (-th / 2 - .035, th / 2 + .035):
        for sg in (-1, 1): ybox(b, x + sg * (w / 2 + .13) - .14, x + sg * (w / 2 + .13) + .14, y - .035, y + .035, z0, z1 - rise, BR, M, ch=0)
        n = 10 if rise else 1; P = [(x - (w / 2) * math.cos(math.pi * k / n), z1 - rise + rise * math.sin(math.pi * k / n)) for k in range(n + 1)] if rise else [(x - w / 2 - .27, z1), (x + w / 2 + .27, z1)]
        for p, q in zip(P, P[1:]):
            o = (lambda v: (x + (v[0] - x) * (1 + .56 / w), z1 - rise + (v[1] - z1 + rise) * (1 + .28 / rise))) if rise else (lambda v: (v[0], v[1] + .28)); a, c = o(p), o(q); s0 = -1 if y < 0 else 1; f = [(p[0], y + s0 * .035, p[1]), (q[0], y + s0 * .035, q[1]), (c[0], y + s0 * .035, c[1]), (a[0], y + s0 * .035, a[1])]; quad(b, f if s0 < 0 else f[::-1], BR, M, cell=.7); g = [(a[0], y + s0 * .035, a[1]), (c[0], y + s0 * .035, c[1]), (c[0], y, c[1]), (a[0], y, a[1])]; quad(b, g if s0 < 0 else g[::-1], BR, M, cell=.7); g = [(q[0], y + s0 * .035, q[1]), (p[0], y + s0 * .035, p[1]), (p[0], y - s0 * .1, p[1]), (q[0], y - s0 * .1, q[1])]; quad(b, g if s0 < 0 else g[::-1], BR, M, cell=.7)
    s.put(b, id, 'window', 'brick', [mbox(M, (x, 0, (z0 + z1) / 2), (w / 2 + .27, th / 2 + .05, (z1 - z0) / 2 + .1))], ghost=True, hp=240)
def house(s, wins, doors, arches, inn='limein', roof=True, seed=0, loft=False, skip='', hp=None):
    """Walls of boulders, corners of brick, roof of red tiles. arches[side] = [(place, width, height, rise)]."""
    sh = Shell(s, W, D, TH, 2.4); dd = {k: [*doors.get(k, ()), *[(a, w, h - F0) for a, w, h, r in arches.get(k, ())]] for k in 'seno'}; sh.storey(0, F0, H, ST, inn, {k: [(*q[:4], {'open': 1}) for q in v] for k, v in wins.items()}, dd, seed, core='stonep', mat='rock' if False else 'brick', hp=hp or 420, skip=skip)
    for d in 'seno':
        if d in skip: continue
        for i, q in enumerate(wins.get(d, ())): M, x = sh.F[d], sh.u(d, q[0]); brickframe(s, f'wf{d}{i}', M, x, q[1], q[2], q[3]); cwin(s, f'w{d}{i}', M, x, q[1], q[2], q[3], TH, 'limein', 'greentrim', style='none', sill='brick')
        for i, q in enumerate(doors.get(d, ())): brickframe(s, f'df{d}{i}', sh.F[d], sh.u(d, q[0]), q[1], F0, F0 + q[2])
        for i, (a, w, h, r) in enumerate(arches.get(d, ())): M, x = sh.F[d], sh.u(d, a); archtop(s, f'at{d}{i}', M, x, w, h, r, TH, ST, inn, hp=260, kind='wall'); brickframe(s, f'af{d}{i}', M, x, w, F0, h, r)
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F0, ST, .06, .8)]; quad(b, [(-W / 2 + .3, -D / 2 + .3, F0 + .004), (W / 2 - .3, -D / 2 + .3, F0 + .004), (W / 2 - .3, D / 2 - .3, F0 + .004), (-W / 2 + .3, D / 2 - .3, F0 + .004)], 'clinker', cell=1.2); s.put(b, 'base', 'fixed', 'rock', B)
    if roof:
        b = MB(); [ybox(b, *q, H - .16, H + .02, TR, ch=0) for q in ((-W / 2 - .12, W / 2 + .12, -D / 2 - .14, -D / 2 + .02), (-W / 2 - .12, W / 2 + .12, D / 2 - .02, D / 2 + .14))]; s.put(b, 'kruunu', 'window', 'stone', [box(0, sg * D / 2, H - .07, W / 2, .08, .09) for sg in (-1, 1)], ghost=True, hp=300)
        for d in 'eo': gable2(s, f'g{d}', sides(W, D)['seno'.index(d)] @ T(0, .25), D, H, 40, ST, ST, th=.42, cols=3, wins=[(D / 2, .9, H + .8, H + 1.8)], mat='brick', core='stonep', make=mpanel)
        tile_roof(s, W, D, H, 40, .5, .3, 5, 2, hp=80); b = MB()
        for x in (-4, 0, 4): ybox(b, x - .12, x + .12, -D / 2 + .3, D / 2 - .3, H - .28, H - .02, 'wood', ch=0); strut(b, (x, 0, H - .02), (x, 0, H + 2.5), .16, .16, 'wood')
        s.put(b, 'palkit', 'beam', 'wood', [box(x, 0, H - .15, .12, D / 2 - .3, .13) for x in (-4, 0, 4)], hp=300)
    return sh
def strawbed(s, id, x, y, w, d, seed=0): b = MB(); pillow(b, -w / 2, w / 2, -d / 2, d / 2, 0, .13, M=T(x, y, F0 + .01), n=6, seed=seed, mat='pstraw'); s.put(b, id, 'window', 'hay', [box(x, y, F0 + .06, w / 2, d / 2, .06)], ghost=True, inner=True, hp=60)
def horsebox(s, id, x, open_=False, seed=0):
    """Box for a horse: planks below, iron bars above, a manger in the corner."""
    y0, y1 = .55, D / 2 - TH; b = MB(); [ybox(b, x - .035, x + .035, y0, y1, F0 + .02 + .24 * k, F0 + .24 + .24 * k, 'oldlog', ch=0) for k in range(6)]; [b.tube([(x, y0 + .15 + i * .19, F0 + 1.48), (x, y0 + .15 + i * .19, F0 + 2.1)], .011, 'iron', 4, caps=False) for i in range(int((y1 - y0 - .2) / .19))]; ybox(b, x - .04, x + .04, y0, y1, F0 + 2.08, F0 + 2.15, 'oldlog', ch=0); ybox(b, x - .07, x + .07, y0 - .07, y0 + .07, F0, F0 + 2.4, 'oldlog'); b.lathe([(.07, F0 + 2.4), (.10, F0 + 2.46), (.06, F0 + 2.58), (0, F0 + 2.6)], 'brass', 8, T(x, y0, 0)); s.put(b, id, 'panel', 'wood', [box(x, (y0 + y1) / 2, F0 + .75, .05, (y1 - y0) / 2, .75)], hp=90)
def saddlery(s, id, M, x, z):
    b = MB(); b.box((x, -.14, z), (.10, .3, .08), 'wood', M=M); q = b; [q.tube([(x + math.sin(a) * .16, -.16, z - .1 - .2 * (1 - math.cos(a))) for a in [math.pi * 2 * k / 10 for k in range(11)]], .02, 'leather', 5, M=M)]; s.put(b, id, 'window', 'wood', [mbox(M, (x, -.12, z - .1), (.2, .12, .3))], ghost=True, inner=True, hp=8)
# ---------------------------------------------------------------- stable: three arches to the yard, four boxes, a back door
def tl_talli():
    s = small('tl_talli', .86); wins = {'n': [(-4.6, 1.0, 1.9, 2.9), (-1.7, 1.0, 1.9, 2.9), (4.5, 1.0, 1.9, 2.9)], 'e': [(-1.9, 1.0, 1.3, 2.7)], 'o': [(1.9, 1.0, 1.3, 2.7)]}; sh = house(s, wins, {'n': [(1.5, 1.4, 2.3)], 'e': [(1.0, 1.2, 2.2)]}, {'s': [(-3.9, 2.6, 3.2, .9), (0, 2.6, 3.2, .9), (3.9, 2.6, 3.2, .9)]}, seed=11)
    [horsebox(s, f'k{i}', x) for i, x in enumerate((-3.1, -.05, 2.75))]
    for i, x in enumerate((-4.4, -1.5, 4.2)):
        strawbed(s, f'o{i}', x, 1.75, 2.3, 2.2, i); b = MB(); ybox(b, x - .5, x + .5, D / 2 - TH - .5, D / 2 - TH - .02, F0 + .75, F0 + 1.05, 'granite'); ybox(b, x - .42, x + .42, D / 2 - TH - .42, D / 2 - TH - .08, F0 + 1.045, F0 + 1.055, 'pstraw', ch=0); s.put(b, f's{i}', 'panel', 'stone', [box(x, D / 2 - TH - .26, F0 + .9, .5, .24, .15)], hp=160)
    b = MB(); [b.tube([(5.3, 2.6 - .1 * k, F0 + .3 * k), (5.0, 2.6 - .1 * k, F0 + .3 * k)], .02, 'wood', 5) for k in range(1)]; crate(s, 'kk', -5.0, -2.2, F0, .9, .7, .7, 5); straw(s, 'pa0', 4.9, -1.9, F0, 1.1, .7, 20, 3); sacks(s, 'kaura', -4.9, -.7, F0, 2, 2, 90, 3, mat='sakki'); saddlery(s, 'sat0', sh.F['s'], sh.u('s', 1.95), 2.2) if False else None
    b = MB(); b.lathe([(.16, 0), (.21, .30), (.195, .30), (.15, .02), (0, .02)], 'tin', 10, T(1.6, -.4, F0)); b.tube([(1.45, -.4, F0 + .3), (1.6, -.4, F0 + .52), (1.75, -.4, F0 + .3)], .008, 'iron', 4, caps=False); b.tube([(5.15, -2.75, F0 + .02), (5.3, -2.95, F0 + 1.6)], .018, 'wood', 5); [b.tube([(5.15 + dx, -2.75, F0 + .02), (5.15 + dx, -2.60, F0 + .02)], .008, 'iron', 4) for dx in (-.09, 0, .09)]; s.put(b, 'aemp', 'window', 'tin', [box(1.6, -.4, F0 + .2, .2, .2, .2)], ghost=True, inner=True, hp=6); return s
# ---------------------------------------------------------------- the burnt house: walls that are broken off, black rafters
def tl_palanut():
    s = small('tl_palanut', .95); wins = {'n': [(-4.2, 1.0, 1.9, 2.9)], 'o': [(1.9, 1.0, 1.3, 2.7)]}; q = random.Random(9); F = {d: M for d, M in zip('seno', sides(W, D))}; Hs = {'s': lambda x: 3.4 - .9 * math.sin(x * .9) - (2.2 if 7.2 < x < 9.8 else 0), 'n': lambda x: 3.3 + .5 * math.sin(x * 1.3 + 1) - (2.6 if 4.2 < x < 7.4 else 0), 'e': lambda x: 2.1 + .7 * math.sin(x * 2), 'o': lambda x: 4.4 - .28 * x}
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F0, ST, .06, .8)]; quad(b, [(-W / 2 + .3, -D / 2 + .3, F0 + .004), (W / 2 - .3, -D / 2 + .3, F0 + .004), (W / 2 - .3, D / 2 - .3, F0 + .004), (-W / 2 + .3, D / 2 - .3, F0 + .004)], 'ash', cell=1.2); s.put(b, 'base', 'fixed', 'rock', B)
    for d in 'seno':
        L = W if d in 'sn' else D - 2 * TH; M = F[d] @ T(0 if d in 'sn' else TH, 0, 0); holes = {'s': [(1.0, 3.4), (4.8, 7.2)], 'n': [(8.7, 9.7)], 'e': [(2.4, 3.6)], 'o': []}[d]; a = 0; k = 0
        for h0, h1 in [*holes, (L, L)]:
            if h0 - a > .3: torn(s, f'{d}{k}', M @ T(a, 0, 0), h0 - a, F0, (lambda x, a=a, d=d: max(.4, Hs[d](x + a))), ST, 'limeb' if False else 'soot', TH, max(1, round((h0 - a) / 2)), seed=k + ord(d), hp=420)
            a = h1; k += 1
    b = MB(); bx = []
    for i, x in enumerate((-5.2, -3.4, -1.6)):
        for sg in (-1, 1):
            if (i, sg) == (2, 1): continue
            p, r = (x, sg * (D / 2 - .2), 3.55), (x, sg * .06, 6.35 - (.0 if i < 2 else 1.6)); r = r if i < 2 else (x, sg * 1.7, 5.0); strut(b, p, r, .13, .17, 'char'); M = along(p, r); L = math.dist(p, r); bx.append(mbox(M, (L / 2, 0, 0), (L / 2, .07, .09)))
    strut(b, (-5.6, 0, 6.38), (-3.1, 0, 6.38), .12, .16, 'char'); strut(b, (-5.5, -1.9, 4.86), (-1.7, -1.9, 4.86), .09, .1, 'char'); strut(b, (-5.5, 1.9, 4.86), (-3.2, 1.9, 4.86), .09, .1, 'char'); ybox(b, -5.32, -5.08, -D / 2 + .2, D / 2 - .2, 3.4, 3.62, 'char', ch=0); ybox(b, -3.52, -3.28, -D / 2 + .2, D / 2 - .2, 3.4, 3.62, 'char', ch=0); s.put(b, 'orret', 'fixed', 'wood', bx)
    b = MB(); [strut(b, a, e, .16, .2, 'char') for a, e in (((0.6, -2.6, F0 + .1), (4.4, 1.4, F0 + 1.25)), ((2.2, 2.4, F0 + .12), (5.0, -1.9, F0 + .7)), ((-1.2, 1.0, F0 + .1), (2.8, 2.9, F0 + .55)), ((1.4, -.6, F0 + .1), (-2.2, 2.3, F0 + .35)))]; grid(b, .2, 5.3, -2.9, 2.9, lambda x, y: F0 + .03 + .95 * math.exp(-(((x - 3.2) / 1.7) ** 2 + ((y - .3) / 1.6) ** 2)) * (.8 + .2 * nz(x * 2, y * 2)), 'ash', 10, 10); q = random.Random(4)
    for i in range(70): x, y = q.uniform(.4, 5.2), q.uniform(-2.7, 2.7); z = F0 + .05 + .95 * math.exp(-(((x - 3.2) / 1.7) ** 2 + ((y - .3) / 1.6) ** 2)); b.box((x, y, z), (q.uniform(.18, .34), q.uniform(.12, .24), q.uniform(.05, .12)), q.choice(('tiles', 'tiles', 'brick', 'char')), (q.uniform(-20, 20), q.uniform(-20, 20), q.uniform(0, 180)), ch=0)
    s.put(b, 'kasa', 'fixed', 'rock', [box(3.2, .3, F0 + .3, 1.4, 1.3, .34)]); b = MB(); [b.tube([(x, .7 + i * .24, F0), (x + .1, .7 + i * .24, F0 + 1.7 + .3 * math.sin(i))], .012, 'rust', 4, caps=False) for x in (-3.1,) for i in range(8)]; s.put(b, 'raudat', 'window', 'steel', [box(-3.05, 1.6, F0 + .8, .1, 1, .8)], ghost=True, hp=40); return s
# ---------------------------------------------------------------- coach house: two wide gates, the golden coach and a sleigh
def wheel(b, M, r, n=12, mat='palbrown'):
    b.lathe([(r - .06, -.03), (r, -.03), (r, .03), (r - .06, .03), (r - .06, -.03)], mat, 18, M); b.lathe([(0, -.10), (.09, -.08), (.09, .08), (0, .10)], 'giltpl', 8, M); [b.tube([(0, 0, 0), (math.cos(a) * (r - .04), math.sin(a) * (r - .04), 0)], .018, 'giltpl', 4, caps=False, M=M) for a in [2 * math.pi * k / n for k in range(n)]]
def tl_vaunut():
    s = small('tl_vaunut', .86); sh = house(s, {'e': [(0, 1.1, 1.4, 2.7)], 'o': [(-1.6, 1.0, 1.4, 2.7)], 'n': [(-3.4, 1.1, 1.8, 2.9), (3.4, 1.1, 1.8, 2.9)]}, {'n': [(0, 1.3, 2.3)], 'o': [(1.4, 1.1, 2.2)]}, {'s': [(-3.0, 3.4, 3.4, .8), (3.0, 3.4, 3.4, .8)]}, seed=23)
    for i, (x, sg, o) in enumerate(((-4.7, 1, -104), (-1.3, -1, 98), (4.7, -1, 112))): b = MB(); M = sh.F['s'] @ T(sh.u('s', x), -.26, F0) @ T(rz=o * 1.0) @ T(sg * .83, 0, 0); [ybox(b, -.8 + .2 * k + .006, -.8 + .2 * (k + 1) - .006, -.03, .03, .04, 2.5, 'greentrim', M, ch=0) for k in range(8)]; [ybox(b, -.78, .78, -.06, -.03, z, z + .16, 'greentrim', M, ch=0) for z in (.35, 1.9)]; s.put(b, f'portti{i}', 'door', 'wood', [mbox(M, (0, 0, 1.27), (.8, .045, 1.23))], hp=90)
    # the coach
    X, Y = -3.0, .55; R = T(X, Y, F0, rz=90); b = MB(); [wheel(b, R @ T(x, sg * .78, r, rx=90), r) for x, r in ((-1.25, .62), (1.25, .48)) for sg in (-1, 1)]; [b.tube([(x, -.78, r), (x, .78, r)], .04, 'iron', 6, M=R) for x, r in ((-1.25, .62), (1.25, .48))]; [b.tube([(-1.5, sg * .36, .95), (-1.2, sg * .36, .70), (0, sg * .36, .60), (1.2, sg * .36, .72), (1.55, sg * .36, 1.05)], .045, 'giltpl', 6, M=R) for sg in (-1, 1)]
    prof = [(-.80, 1.30), (-.62, .92), (.62, .92), (.80, 1.30), (.92, 1.72), (.96, 2.42), (-.96, 2.42), (-.92, 1.72)]
    for sg in (-1, 1): v = [(x, sg * .62, z) for x, z in prof]; f = tuple(range(8)); b.add(v, [f if sg < 0 else f[::-1]], [[(x, z) for x, z in (prof if sg < 0 else prof[::-1])]], 'palwine' if False else 'redteak', False, R) if False else None
    b.box((0, 0, 1.30), (1.5, 1.24, .74), 'giltpl', ch=.10, M=R); b.box((0, 0, 1.98), (1.86, 1.28, .10), 'giltpl', ch=.03, M=R); [b.box((x, sg * .60, 2.02 - .36 + .36), (.10, .10, .74), 'giltpl', ch=.02, M=R) for x in (-.88, -.32, .32, .88) for sg in (-1, 1)]; [b.box((sx * .60, 0, 1.68), (.56, 1.20, .50), 'silkrose', ch=.05, M=R) for sx in (-1, 1)]; b.box((0, 0, 2.42), (2.04, 1.46, .10), 'giltpl', ch=.03, M=R); b.lathe([(1.0, 2.46), (.88, 2.60), (.45, 2.74), (0, 2.78)], 'palbrown', 4, R @ T(rz=45) if False else R); b.lathe([(.05, 2.76), (.14, 2.86), (.10, 2.98), (.02, 3.05)], 'giltpl', 8, R)
    for sg in (-1, 1): face(b, R @ T(0, 0, 0, rz=0 if sg < 0 else 180), -.36, .36, .98, 1.62, STU, -.632, -1, CART, 9)
    b.box((1.5, 0, 1.45), (.5, 1.0, .10), 'silkrose', ch=.03, M=R); b.box((1.62, 0, 1.15), (.08, .9, .55), 'giltpl', (0, -18, 0), ch=.02, M=R); b.tube([(1.3, 0, .55), (2.7, 0, .50)], .045, 'giltpl', 6, M=R); s.put(b, 'vaunu', 'fixed', 'wood', [mbox(R, (0, 0, 1.45), (.85, .62, .95)), mbox(R, (0, 0, .5), (1.7, .8, .35))])
    dusted(s, 'pressu', 3.3, .9, F0, 1.6, 2.9, 1.5, 4, 5, .35); crate(s, 'k0', 5.0, -1.4, F0, .9, .7, .7, 8); [saddlery(s, f'sat{i}', sh.F['n'] @ T(0, 0, 0, rz=180), -sh.u('n', x), 2.3) for i, x in enumerate(())]
    b = MB(); wheel(b, T(-.3, D / 2 - TH - .12, F0 + .5, rx=78), .5); wheel(b, T(.45 - 1.9, D / 2 - TH - .12, F0 + .62, rx=80), .62); s.put(b, 'pyorat', 'window', 'wood', [box(-.9, D / 2 - TH - .1, F0 + .55, 1.0, .08, .55)], ghost=True, inner=True, hp=20); return s
# ---------------------------------------------------------------- gate house: wide passage, a guard room on each side, a turret with a clock
def tl_portti():
    s = small('tl_portti', .86); P = 2.1; sh = house(s, {'n': [(-4.2, 1.0, 1.2, 2.6), (4.2, 1.0, 1.2, 2.6)], 's': [(-4.2, 1.0, 1.2, 2.6), (4.2, 1.0, 1.2, 2.6)], 'e': [(0, 1.0, 1.2, 2.6)], 'o': [(0, 1.0, 1.2, 2.6)]}, {}, {'s': [(0, 3.6, 3.5, 1.3)], 'n': [(0, 3.6, 3.5, 1.3)]}, seed=37)
    for k, sg in enumerate((-1, 1)): inwall(s, f'iw{k}', T(sg * (P + .15), -D / 2 + TH, 0, rz=90), D - 2 * TH, F0, H, [(3.0 if sg > 0 else 3.4, 1.1, 2.15)], ST if sg > 0 else 'limein', 'limein' if sg > 0 else ST, .3, 40 + k)
    deck(s, 'kat', -P, P, -D / 2 + TH, D / 2 - TH, H - .02, 'planks', 2, 2, ceiling='planks', hp=120, th=.1)
    # turret
    z0 = H + 2.0; w = 2.5; b = MB(); solid = lambda b, r, za, zb, m: [quad(b, [(-r, -r, za), (r, -r, za), (r, -r, zb), (-r, -r, zb)], m, T(rz=90 * k), cell=1.0) for k in range(4)]; solid(b, w / 2, H + 1.2, z0 + 2.7, 'limein'); [ybox(b, sx * (w / 2) - .16, sx * (w / 2) + .16, sy * (w / 2) - .16, sy * (w / 2) + .16, H + 1.0, z0 + 2.7, BR, ch=0) for sx in (-1, 1) for sy in (-1, 1)]
    ybox(b, -w / 2 - .22, w / 2 + .22, -w / 2 - .22, w / 2 + .22, z0 + 2.7, z0 + 2.88, TR); [ybox(b, -w / 2 - .1, w / 2 + .1, -w / 2 - .1, w / 2 + .1, z0 + .5, z0 + .6, TR, ch=0)]
    for k in range(4):
        M = T(rz=90 * k) @ T(0, -w / 2, 0); c = z0 + 1.72; b.lathe([(.74, 0), (.74, .06), (.64, .09), (.62, .05), (0, .05)], TR, 24, M @ T(0, 0, c, rx=90)); b.lathe([(.60, .055), (0, .056)], 'enamel', 24, M @ T(0, 0, c, rx=90)); [b.box((math.sin(a) * .50, -.062, c + math.cos(a) * .50), (.035, .01, .10), 'dark', (0, math.degrees(a), 0), ch=0, grain=0, M=M) for a in [math.pi * 2 * j / 12 for j in range(12)]]
        for a, L, t in ((math.radians(298), .30, .05), (math.radians(102), .44, .035)): b.box((math.sin(a) * L / 2, -.075, c + math.cos(a) * L / 2), (t, .01, L), 'dark', (0, math.degrees(a), 0), ch=0, grain=0, M=M)
    zt = z0 + 2.88; prof = [(1.95, 0), (1.72, .16), (1.35, .75), (1.22, 1.2), (.72, 1.75), (.62, 1.95)]; pr = [(r / 1.4142 * 1.0, z) for r, z in prof]
    for (r0, a), (r1, e) in zip(pr, pr[1:]): [quad(b, [(-r0, -r0, zt + a), (r0, -r0, zt + a), (r1, -r1, zt + e), (-r1, -r1, zt + e)], 'copperp', T(rz=90 * k), cell=.9) for k in range(4)]
    r = pr[-1][0]; quad(b, [(-r, -r, zt + 1.95), (r, -r, zt + 1.95), (r, r, zt + 1.95), (-r, r, zt + 1.95)], 'copperp'); b.lathe([(.16, 1.95), (.10, 2.2), (.05, 2.5), (.17, 2.68), (.12, 2.84), (.03, 2.95), (.02, 4.0)], 'giltpl', 8, T(0, 0, zt)); b.box((.28, 0, zt + 3.72), (.62, .02, .26), 'giltpl', ch=0); s.put(b, 'torni', 'chimney', 'brick', [box(0, 0, (H + 1.2 + zt + 1.0) / 2, w / 2, w / 2, (zt - .2 - H) / 2)], hp=900)
    table(s, 'pt', 4.2, -.6, F0, 1.3, .75, 88); chair(s, 't0', 3.3, -.6, F0, 86); sacks(s, 'sk', -4.0, 2.5, F0, 2, 3, 0, 6); crate(s, 'k0', -4.9, -1.6, F0, 1.0, .75, .7, 86); bunk = None; straw(s, 'olj', 4.6, 2.3, F0, 1.9, .9, 0, 7); return s
# ---------------------------------------------------------------- wall between two houses, 5.4 m, with a gate, a hole or whole
def yardwall(name, kind):
    s = small(name, .72); L, h, t = 5.3, 2.7, .45; hole = {'gate': [(L / 2, 1.5, 2.2)], 'hole': [], 'full': []}[kind]
    if kind == 'hole': torn(s, 'a', T(-L / 2, -t / 2, 0), L, -.3, lambda x: 3.0 - 2.75 * math.exp(-((x - 2.7) / 1.05) ** 4), ST, ST, t, 4, 8, hp=420); b = MB(); q = random.Random(3); [rock(b, (q.uniform(-1.3, 1.1), q.uniform(-1.4, 1.4), .08), q.uniform(.12, .26), k, (1.2, 1, .7), ST, 7, 5) for k in range(16)]; s.put(b, 'k', 'window', 'rock', [box(0, 0, .1, 1.2, 1.2, .1)], ghost=True, hp=900); return s
    wall(s, 'a', T(-L / 2, 0, 0), L, -.3, h, (), [(x, w, hh + .3) for x, w, hh in hole], ST, ST, th=t, step=2.65, zs=[-.3, h], corner=(1, 1), trim=None, frames=False, make=mpanel, mat='brick', core='stonep', hp=420, seed=6)
    b = MB(); [ybox(b, x0, x1, -t / 2 - .07, t / 2 + .07, h, h + .12, 'tiles', ch=0) for x0, x1 in ((-L / 2, 0), (0, L / 2))]; s.put(b, 'katto', 'window', 'stone', [box(0, 0, h + .06, L / 2, t / 2, .07)], ghost=True, hp=300)
    if kind == 'gate': brickframe(s, 'kehys', T(), 0, 1.5, 0, 2.2, 0, t); leaf(s, 'ovi', T(-L / 2, 0, 0), L / 2, 1.5, 2.2, t, 'greentrim', 104, -1, 0, -1)
    return s
def tl_kaivo():
    """Round trough of granite with a pump, in the middle of the yard."""
    s = small('tl_kaivo', .72); b = MB(); b.lathe([(1.75, -.3), (1.75, .52), (1.70, .58), (1.48, .58), (1.45, .52), (1.45, .12), (0, .12)], 'granite', 20); quad(b, [(-1.02, -1.02, .44), (1.02, -1.02, .44), (1.02, 1.02, .44), (-1.02, 1.02, .44)], 'pbluegl', cell=2); [quad(b, [(1.44 * math.cos(a), 1.44 * math.sin(a), .44), (1.44 * math.cos(a + .7854), 1.44 * math.sin(a + .7854), .44), (.9 * math.cos(a + .7854), .9 * math.sin(a + .7854), .441), (.9 * math.cos(a), .9 * math.sin(a), .441)], 'pbluegl') for a in [k * .7854 for k in range(8)]]; b.lathe([(.30, .1), (.30, .7), (.22, .8), (.18, 1.9), (.26, 2.0), (.20, 2.2), (.08, 2.35), (.12, 2.5), (0, 2.6)], 'granite', 10); [b.tube([(0, 0, 1.35), (math.cos(a) * .5, math.sin(a) * .5, 1.40), (math.cos(a) * .62, math.sin(a) * .62, 1.22)], .04, 'iron', 6) for a in (0, 2.09, 4.19)]; s.put(b, 'kaivo', 'fixed', 'rock', [*[mbox(T(rz=45 * k), (0, 0, .12), (1.75, .72, .44)) for k in range(4)], box(0, 0, 1.3, .24, .24, 1.2)]); return s
if __name__ == '__main__': main('tallit', [tl_talli, tl_palanut, tl_vaunut, tl_portti, lambda: yardwall('tl_muuri', 'full'), lambda: yardwall('tl_muuriportti', 'gate'), lambda: yardwall('tl_muurirei', 'hole'), tl_kaivo])
