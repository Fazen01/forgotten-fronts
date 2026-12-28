"""Building kit for Shanghai at the blue hour: shop houses, neon, lanterns, round tables. Yaw 0: the street side looks south (-y)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sisustus import *
from viipuri import inner, base
from hanhai import crest, jar, pillar
# places on the neon sheet (pixels, from the top left), the same list as in tools/gen/shanghai.py
NE = {**{k: (i * 128, 0, i * 128 + 128, 384) for i, k in enumerate(('tee', 'silkki', 'laake', 'kuva', 'viini', 'majatalo', 'kirja', 'kello'))}, **{k: ((i % 2) * 512, 384 + i // 2 * 128, (i % 2) * 512 + 512, 512 + i // 2 * 128) for i, k in enumerate(('teatteri', 'orient', 'hotelli', 'kangas', 'cafe', 'hotel', 'sekatavara', 'leivos'))}, **{k: (i * 128, 896, i * 128 + 128, 1024) for i, k in enumerate(('kuppi', 'kala', 'nuoli', 'sade', 'viuhka', 'kukka', 'taulu', 'lyhty'))}}
SG = {**{f'k{i}': ((i % 2) * 512, i // 2 * 96, (i % 2) * 512 + 512, i // 2 * 96 + 96) for i in range(8)}, **{f'r{i}': (i * 64, 384, i * 64 + 64, 640) for i in range(8)}, **{f'katu{i}': (512 + (i % 2) * 256, 384 + i // 2 * 64, 768 + (i % 2) * 256, 448 + i // 2 * 64) for i in range(4)}, **{f't{i}': (512 + i * 64, 512, 576 + i * 64, 576) for i in range(8)}, 'varasto': (512, 576, 1024, 640), **{f'j{i}': (i * 128, 640, i * 128 + 128, 832) for i in range(8)}, 'iskulause': (0, 832, 512, 928), 'lehdet': (512, 832, 1024, 1024), 'kangas': (0, 928, 512, 1024)}
def neon(b, k, c, w, h, M=None): sign(b, NE[k], c, w, h, M, 'shneon')
def pict(b, k, c, w, h, M=None): sign(b, SG[k], c, w, h, M, 'shsign')
def board(s, id, M, k, x, z, w=4.4, h=.82, y=-.1, frame='goldp', hp=30):
    """Name of the shop in gold letters over the door."""
    b = MB(); ybox(b, x - w / 2 - .05, x + w / 2 + .05, y, .02, z - h / 2 - .05, z + h / 2 + .05, frame, M, ch=.01); pict(b, k, (x, y - .005, z), w, h, M); s.put(b, id, 'panel', 'wood', [mbox(M, (x, y / 2, z), (w / 2, .06, h / 2))], hp=hp)
def tubes(b, P, mat, r=.022, M=None): b.tube(P, r, mat, 5, M=M)
def lantern_(b, x, y, z, r=.2, h=.44, mat='lanternr', drop=.3, M=None):
    M = (M or I4) @ T(x, y, z); b.lathe([(r * .42, -h / 2), (r * .82, -h * .36), (r, 0), (r * .82, h * .36), (r * .42, h / 2)], mat, 10, M=M); [b.lathe([(0, g * h / 2 - .02), (r * .46, g * h / 2 - .02), (r * .46, g * h / 2 + .02), (0, g * h / 2 + .02)], 'goldp', 8, M=M) for g in (-1, 1)]; b.tube([(0, 0, h / 2), (0, 0, h / 2 + drop)], .006, 'iron', 4, M=M, caps=False); b.tube([(0, 0, -h / 2 - .22), (0, 0, -h / 2)], .022, 'velvet', 5, M=M)
def lanterns(s, id, M, L):
    b = MB(); bx = []
    for x, y, z, *k in L: r = k[0] if k else .2; lantern_(b, x, y, z, r, r * 2.2, k[1] if len(k) > 1 else 'lanternr', k[2] if len(k) > 2 else .3, M); bx.append(mbox(M, (x, y, z), (r * .8, r * .8, r)))
    s.put(b, id, 'window', 'glass', bx, ghost=True, hp=5)
def roundtable(s, id, x, y, z, r=.62, cloth=None, n=5, seed=0, set_=True):
    """Round table with stools, bowls and a teapot."""
    b = MB(); M = T(x, y, z); b.lathe([(0, .74), (r, .74), (r, .78), (0, .785)], 'shbrown', 18, smooth=False, M=M); b.lathe([(r * .55, 0), (r * .5, .06), (.1, .12), (.08, .74)], 'shbrown', 10, M=M); q = random.Random(seed)
    if cloth: b.lathe([(r + .02, .62), (r + .012, .787), (0, .79)], cloth, 18, M=M)
    if set_:
        for k in range(n): a = 6.283 * k / n + .4; b.lathe([(0, .79), (.035, .79), (.07, .84), (.062, .842), (.03, .80), (0, .80)], 'enamel', 9, M=M @ T(math.cos(a) * r * .66, math.sin(a) * r * .66))
        b.lathe([(0, .79), (.08, .79), (.11, .86), (.08, .93), (.03, .95), (0, .98)], 'glazeb', 10, M=M); b.tube([(.09, 0, .85), (.17, 0, .93)], .014, 'glazeb', 5, M=M)
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .39), (r * .8, r * .8, .39))], inner=True, hp=24)
    for k in range(n):
        a = 6.283 * k / n + .4 + q.uniform(-.2, .2); t = q.random() < .16; C = T(x + math.cos(a) * (r + .34), y + math.sin(a) * (r + .34), z + (.19 if t else 0), rz=q.uniform(0, 90)) @ (T(rx=90) @ T(0, 0, -.2) if t else I4); b = MB(); b.lathe([(0, .44), (.17, .44), (.17, .48), (0, .48)], 'shbrown', 10, smooth=False, M=C); [b.tube([(math.cos(j * 1.571) * .15, math.sin(j * 1.571) * .15, 0), (math.cos(j * 1.571) * .11, math.sin(j * 1.571) * .11, .44)], .018, 'shbrown', 5, M=C) for j in range(4)]; s.put(b, f'{id}s{k}', 'panel', 'wood', [mbox(C, (0, 0, .24), (.14, .14, .24))], inner=True, hp=10)
def lattice(b, M, x, w, z0, z1, mat='shbrown', y=0, nx=3, nz_=5, d=.05):
    """Chinese lattice of thin bars in a frame."""
    [ybox(b, x + g * w / 2 - (d if g > 0 else 0), x + g * w / 2 + (d if g < 0 else 0), y - .03, y + .03, z0, z1, mat, M) for g in (-1, 1)]; [ybox(b, x - w / 2, x + w / 2, y - .029, y + .03, z, z + d, mat, M) for z in (z0, z1 - d)]; W, H = w - 2 * d, z1 - z0 - 2 * d; X, Z = x - W / 2, z0 + d
    for i in range(1, nx): ybox(b, X + W * i / nx - .011, X + W * i / nx + .011, y - .014, y + .014, Z, Z + H, mat, M)
    for j in range(1, nz_): ybox(b, X, X + W, y - .013, y + .013, Z + H * j / nz_ - .011, Z + H * j / nz_ + .011, mat, M)
def railing(s, id, M, x0, x1, y, z, h=.95, mat='lack', posts=1.4, hp=40):
    """Wooden railing with a Chinese pattern."""
    n = max(1, round((x1 - x0) / posts)); w = (x1 - x0) / n
    for i in range(n): b = MB(); a = x0 + w * i; lattice(b, M, a + w / 2, w, z + .08, z + h, mat, y, 4, 3, .045); ybox(b, a + w * .32, a + w * .68, y - .02, y + .02, z + h * .38, z + h * .7, mat, M); ybox(b, a, a + w, y - .05, y + .05, z + h, z + h + .05, mat, M); s.put(b, f'{id}{i}', 'panel', 'wood', [mbox(M, (a + w / 2, y, z + h / 2), (w / 2, .035, h / 2))], hp=hp)
def flatroof(s, W, D, Z, out, h=.8, cap_='trimstone', sides_='seno', th=.3, stuff='concrete'):
    """Flat roof with a low wall round it."""
    b = MB(); X, Y = W / 2, D / 2; quad(b, [(-X + .05, -Y + .05, Z + .12), (X - .05, -Y + .05, Z + .12), (X - .05, Y - .05, Z + .12), (-X + .05, Y - .05, Z + .12)], stuff, cell=.5); quad(b, [(-X + .05, Y - .05, Z - .06), (X - .05, Y - .05, Z - .06), (X - .05, -Y + .05, Z - .06), (-X + .05, -Y + .05, Z - .06)], 'render', cell=.5); s.put(b, 'katto', 'fixed', 'concrete', [box(0, 0, Z + .03, X - .05, Y - .05, .09)])
    for d, M in zip('seno', sides(W, D)):
        if d in sides_: L = W if d in 'sn' else D; e = 0 if d in 'sn' else th; parapet(s, 'pa' + d, M, L, Z, [(e, L - e, h)], out if not callable(out) else out(d, 0), th, cap_)
def tank(b, x, y, z, r=.75, h=1.5):
    """Water tank of planks on the roof."""
    b.lathe([(0, .7), (r, .7), (r * .94, .7 + h), (r * 1.06, .7 + h), (0, .7 + h + .5)], 'greywood' if False else 'planks', 14, M=T(x, y, z), smooth=False); [b.tube([(x + r * .97 * math.cos(a), y + r * .97 * math.sin(a), z + k) for a in np.linspace(0, 6.283, 15)], .018, 'iron', 4) for k in (1.0, 1.9)]; [ybox(b, x + g * r * .6 - .05, x + g * r * .6 + .05, y + j * r * .6 - .05, y + j * r * .6 + .05, z, z + .72, 'iron') for g in (-1, 1) for j in (-1, 1)]
def shutters(b, M, x, w, z0, z1, mat='shshut', y=.05):
    """Shop closed with upright boards, as every evening."""
    n = max(3, round(w / .32)); [ybox(b, x - w / 2 + w * i / n + .006, x - w / 2 + w * (i + 1) / n - .006, y + (.012 if i % 2 else 0), y + .05, z0, z1, mat, M, grain=2) for i in range(n)]; [ybox(b, x - w / 2, x + w / 2, y - .03, y + .02, z, z + .09, mat, M) for z in (z0 + .25, z1 - .4)]
def shop(name, W, D, H, out, walls, front, floor_='floor', upfloor='floor', door_=0, seed=0, up={}, back=None, Y=2.2, th=.34, top=None, roof=None, door_mat='shdoor', kw={}, side=None, foot_='granite'):
    """Shop house: below the shop and a room behind it, a stair on the west side, above it two rooms; higher floors can only be seen. H: heights of the floors. walls: colours (shop, back, front room above, back room above, stairs). front: windows of the shop (place, width). top: function that adds the closed floors."""
    s = town(name); F, U, Z = H[0], H[1], H[2]; sh = Shell(s, W, D, th); x0, x1, y0, y1 = inner(sh); X = x0 + 1.22; back = back or out; side = side or out; a, c, d_, e_, st = walls
    o = lambda d, p: out if d == 's' else back if d == 'n' else side; g = lambda d, p: (a if p < Y else c) if d in 'eo' else a if d == 's' else c; u = lambda d, p: (d_ if p < Y else e_) if d in 'eo' else d_ if d == 's' else e_; cut = {'e': [Y], 'o': [Y]}
    sh.storey(0, F, U, o, g, {'s': [(p, w, F + .62, F + 3.0) for p, w in front], 'n': [(x1 - 1.6, 1.1, F + 1.1, F + 2.4, dict(kind='T', style='none', frame='shdoor'))]}, {'s': [(door_, 1.5, 2.75)], 'n': [(x0 + 1.9, 1.15, 2.3)]}, seed, dict(kind='X', style='none', frame=door_mat, rev=out, sill=foot_), cut, core='brick')
    sh.storey(1, U, Z, o, u, up.get('wins', {'s': [(p, 1.2, U + .8, U + 2.6) for p in (-W * .3, 0, W * .3)], 'n': [(p, 1.1, U + .85, U + 2.5) for p in (-W * .12, W * .28)]}), up.get('doors', {}), seed + 3, {**dict(rev=out, style='band', orn='trimstone', frame='white'), **kw}, cut)
    cdoor(s, 'd', sh.F['s'], sh.u('s', door_), 1.5, 2.75, th, F, door_mat, double=True, light=.45, rev=out); cdoor(s, 'dn', sh.F['n'], sh.u('n', x0 + 1.9), 1.15, 2.3, th, F, 'brown', hinge=1, rev=back)
    deck(s, 'fl', x0, x1, y0, y1, F, (lambda x, y: floor_ if y < Y else 'quarry'), 3, 4, 'fixed', cy=[Y]); hole = (x0 - .1, X - .02, -2.0, 3.25); deck(s, 'u', x0 - .1, x1 + .1, y0 - .1, y1 + .1, U, (lambda x, y: upfloor if y < Y else 'floor'), 4, 4, hole=hole, cy=[Y])
    n = 20; flight(s, 'st', T(x0 + .58, -2.2, F), 1.1, U - F, n, 5.42 / n, 1, 'shbrown', 'render'); rail(s, 'rl', [(X + .03, 3.25), (X + .03, -2.06), (x0, -2.06)], U)
    lx = lambda x: x - X; dx = min(x1 - 1.4, X + (x1 - X) * .62); inwall(s, 'q0', T(X, Y), x1 - X, F, U - .12, [(lx(dx), 1.2, 2.2)], a, c, seed=seed + 5); inwall(s, 'q1', T(X, Y), x1 - X, U, Z - .12, [(lx(dx), 1.1, 2.15)], d_, e_, seed=seed + 7)
    base(s, sh, F, (('s', door_, 1.6), ('n', x0 + 1.9, 1.15)), foot_); s.X = X; s.dx = dx; cap_deck(s, sh, Z); return s, sh, (x0, x1, y0, y1)
def upper(s, sh, z0, z1, out, wins, k=0, back=None, side=None, frame='white', style='band', orn='trimstone', bwins=(), sides_='eo', lit=.62, seed=0, w=1.2, sill=.85, h=1.75, secs=2, **kw):
    """A floor nobody can enter: windows with a light on here and there. wins: middles of the windows in the front."""
    q = random.Random(seed + k * 7); W, D = sh.W, sh.D; M = sides(W, D); op = lambda: ({'lit': q.randrange(16)} if q.random() < lit else {'dark': q.random() < .3}); L = lambda P, ww: [(W / 2 + p, ww, z0 + sill, z0 + sill + h, op()) for p in P]
    mock(s, f'm{k}s', M[0], W, z0, z1, L(wins, w), out, secs=secs, frame=frame, style=style, orn=orn, seed=seed + k, **kw); mock(s, f'm{k}n', M[2], W, z0, z1, L(bwins, 1.1), back or out, secs=secs, frame=frame, style='none', seed=seed + k + 3)
    for d, i in (('e', 1), ('o', 3)):
        if d in sides_: mock(s, f'm{k}{d}', M[i], D, z0, z1, [], side or back or out, secs=3, seed=seed + k + i)
def cap_deck(s, sh, z): b = MB(); X, Y = sh.W / 2 - .05, sh.D / 2 - .05; quad(b, [(-X, Y, z - .1), (X, Y, z - .1), (X, -Y, z - .1), (-X, -Y, z - .1)], 'render', cell=.6); quad(b, [(-X, -Y, z + .02), (X, -Y, z + .02), (X, Y, z + .02), (-X, Y, z + .02)], 'planks', cell=.6); s.put(b, 'katto1', 'fixed', 'concrete', [box(0, 0, z - .04, X, Y, .06)])
def pediment(s, id, W, y, z, out, orn, prof, th=.34): showgable(s, id, 0, y, z, prof, th, out, orn, 'tinblack', 30, eye=False)
def cpanel(rev):
    """Plain wall sections with few triangles; rev = surface in the openings."""
    return lambda s, id, M, x0, x1, z0, top, holes, out, inn, th=.4, **k: mpanel(s, id, M, x0, x1, z0, top, holes, out, inn, th=th, **{**k, 'reveal': rev, 'fine': 1.4})
def wl(s, id, M, L, z0, z1, out, inn, wins=(), doors=(), th=.4, step=2.6, hp=None, seed=0, core='brick', mat='brick', rev=None, **win):
    """Straight piece of wall with windows and openings. M: x along the wall, its outer face is y = 0 and looks to -y. wins: (middle, width, bottom, top[, options]); option 'free' leaves the hole empty."""
    C = M @ T(0, th / 2); f = lambda m: m if callable(m) else (lambda _: m); r = rev or (out if not callable(out) else 'trimstone')
    wall(s, id, C, L, z0, z1, [w[:4] for w in wins], [tuple(d) for d in doors], f(out), f(inn), th=th, step=step, zs=[z0, z1], corner=(0, 0), trim=None, frames=False, make=cpanel(r), mat=mat, core=core, seed=seed + sum(map(ord, id)) % 50, hp=hp)
    for k, w in enumerate(wins):
        o = {**dict(rev=r, style='none', frame='white', deep=.1), **win, **(w[4] if len(w) > 4 else {})}
        if not o.pop('free', 0): cwin(s, f'{id}w{k}', C, *w[:4], th, **o)
def slab(s, id, x0, x1, y0, y1, z, top='concrete', under='render', nx=2, ny=2, th=.16, hole=None, hp=900, cell=1.3): deck(s, id, x0, x1, y0, y1, z, top, nx, ny, 'beam', hole, under, hp, th, cell=cell)
def leafdoor(s, id, M, x, w, h, z, mat='shdoor', hinge=-1, open_=95, th=.4, glass=False):
    """Single door leaf standing open to the inside of a wall made by wl."""
    b = MB(); L = M @ T(x + hinge * w / 2, th - .02, z) @ T(rz=-hinge * open_) @ T(-hinge * w / 2, 0, 0)
    if glass: [ybox(b, *sorted((g * (w / 2 - .02), g * (w / 2 - .13))), -.025, .025, 0, h - .03, mat, L) for g in (-1, 1)]; [ybox(b, -w / 2 + .02, w / 2 - .02, -.024, .024, a, e, mat, L) for a, e in ((0, .3), (h - .16, h - .03))]; b.tube([(-w * .3, -.06, 1.05), (w * .3, -.06, 1.05)], .018, 'brass', 6, M=L); glasspanes(s, id + 'g', L, 0, [(-w / 2 + .13, w / 2 - .13, .3, h - .16)])
    else: b.box((0, 0, h / 2 - .02), (w - .04, .05, h - .05), mat, ch=.008, grain=2, M=L); [b.box((0, g * .03, zc), (w - .3, .015, hz), mat, ch=.006, M=L) for g in (-1, 1) for zc, hz in ((h * .26, h * .34), (h * .7, h * .38))]
    s.put(b, id, 'door', 'wood', [mbox(L, (0, 0, h / 2), (w / 2 - .03, .03, h / 2 - .03))], hp=34)
def sconce(b, M, x, z, mat='tubewhite'):
    """Lamp of milk glass on a wall, a fan as in every cinema of the time."""
    [b.box((x + (k - 2) * .09, -.06 - .02 * (2 - abs(k - 2)), z), (.075, .06, .5 - abs(k - 2) * .11), mat, M=M) for k in range(5)]; ybox(b, x - .24, x + .24, -.12, 0, z - .34, z - .26, 'goldp', M)
