"""Shanghai: the great gate over neon street, barricades, scaffolding of bamboo, stacks in the yards, cotton mill and chimney. Run: pk.sh shkama shkama"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shkit import *
from shvarasto import irons
from hanhai import pillar, hn, jar, crest
def sh_paifang():
    """Gate of three bays over the street: red pillars, painted beams, green tiles, a board with gold letters. 13 m wide."""
    s = town('sh_paifang'); X = (-6.2, -3.0, 3.0, 6.2); HZ = (5.4, 7.4, 7.4, 5.4)
    for i, (x, h) in enumerate(zip(X, HZ)): b = MB(); pillar(b, x, 0, .5, h, .24, 'shred' if False else 'lack', stone=False); b.lathe([(.62, -.3), (.62, .35), (.5, .5), (.34, .56), (.27, .62)], 'granite', 12, M=T(x, 0)); [ybox(b, x - .11, x + .11, *sorted((g * .22, g * .95)), -.2, 1.15 - .0, 'granite', ch=.03) for g in (-1, 1)]; s.put(b, f'p{i}', 'fixed', 'rock', [box(x, 0, h / 2, .24, .24, h / 2), box(x, 0, .45, .14, .92, .7)])
    b = MB(); B = []
    for x0, x1, zs in ((-6.2, -3.0, (3.9, 4.9)), (3.0, 6.2, (3.9, 4.9)), (-3.0, 3.0, (4.9, 6.9))):
        for z in zs:
            ybox(b, x0, x1, -.13, .13, z, z + .42, 'lack', ch=.015); L = x1 - x0 - .5; [hn(b, 'beam', ((x0 + x1) / 2, -.142, z + .21), L, .38, T(rz=r) if r == 0 else T((x0 + x1), 0, 0, rz=180)) for r in (0, 180)]; B.append(box((x0 + x1) / 2, 0, z + .21, (x1 - x0) / 2, .13, .21))
    for r in (0, 180): M = T(rz=r); ybox(b, -2.3, 2.3, -.2, -.1, 5.45, 6.8, 'goldp', M, ch=.02); neon(b, 'hotelli' if False else 'teatteri', (0, -.21, 6.12), 1, 1, M) if False else pict(b, 'k4', (0, -.206, 6.12), 4.4, 1.15, M)
    B.append(box(0, 0, 6.1, 2.3, .2, .7)); [ybox(b, (x0 + x1) / 2 - 1.2, (x0 + x1) / 2 + 1.2, -.07, .07, 4.34, 4.9, 'goldp') for x0, x1 in ((-6.2, -3.0), (3.0, 6.2))]; s.put(b, 'palkit', 'fixed', 'wood', B)
    for i, (x, w, z, d) in enumerate(((0, 7.4, 7.35, 1.35), (-4.75, 4.2, 5.35, 1.15), (4.75, 4.2, 5.35, 1.15))):
        b = MB(); n = 10; t = .72; lift = lambda u: .55 * abs(u) ** 4; [ybox(b, x - w / 2 + .3 + (w - .6) * k / 9 - .1, x - w / 2 + .3 + (w - .6) * k / 9 + .1, -.55, .55, z - .26, z - .02, ('lack', 'glazeg', 'glazeb')[k % 3]) for k in range(10)]
        for k in range(n):
            u0, u1 = -1 + 2 * k / n, -1 + 2 * (k + 1) / n; a, e = x + u0 * w / 2, x + u1 * w / 2
            for g in (-1, 1): f = [(a, g * d, z + lift(u0)), (e, g * d, z + lift(u1)), (e, 0, z + t + lift(u1) * .8), (a, 0, z + t + lift(u0) * .8)]; quad(b, f if g < 0 else f[::-1], 'glazeg', None, [(a, 0), (e, 0), (e, 1.5), (a, 1.5)][:: 1 if g < 0 else -1], 9); h = [(p[0], p[1], p[2] - .1) for p in f]; quad(b, h[::-1] if g < 0 else h, 'shbrown', cell=9); r = [(a, g * d, z + lift(u0) - .1), (e, g * d, z + lift(u1) - .1), (e, g * d, z + lift(u1)), (a, g * d, z + lift(u0))]; quad(b, r if g < 0 else r[::-1], 'goldp', cell=9)
        b.tube([(x - w / 2 + w * k / n, 0, z + t + lift(-1 + 2 * k / n) * .8 + .06) for k in range(n + 1)], .12, 'glazeg', 7); [b.add([(x + g * w / 2, -d, z + .55), (x + g * w / 2, d, z + .55), (x + g * w / 2, 0, z + t + .44)], [(0, 1, 2) if g > 0 else (2, 1, 0)], [[(0, 0), (1, 0), (.5, .5)]], 'lack', False) for g in (-1, 1)]; s.put(b, f'k{i}', 'roof', 'brick', [box(x, 0, z + .3, w / 2, d * .7, .35)], hp=420)
        tubes_ = MB(); [tubes(tubes_, [(x - w / 2 + w * k / n, g * (d + .04), z - .04 + lift(-1 + 2 * k / n)) for k in range(n + 1)], 'tubered' if i else 'tubegold', .026) for g in (-1, 1)]; s.put(tubes_, f'v{i}', 'window', 'glass', [box(x, g * (d + .04), z, w / 2, .04, .06) for g in (-1, 1)], ghost=True, hp=30)
    lanterns(s, 'ly', I4, [(x, g * .55, 4.5 if abs(x) > 2 else 4.25, .3, 'lanternr', .5) for x in (-4.6, 4.6, -1.6, 1.6) for g in (-1, 1)]); return s
def sh_sulku():
    """Barricade over half a street, 6.4 m wide and as high as a man: beds, doors, chests, sacks, a rickshaw wheel."""
    s = town('sh_sulku'); q = random.Random(5); b = MB(); B = [box(0, 0, .8, 3.1, .5, .8)]
    for i in range(4): x = -2.4 + i * 1.6; b.box((x, q.uniform(-.1, .1), .45), (1.5, .8, .9), ('darkwood', 'brown', 'planks', 'shbrown')[i], (0, 0, q.uniform(-6, 6)), ch=.015); [b.box((x + g * .36, -.42, .45), (.62, .03, .7), ('darkwood', 'brown', 'planks', 'shbrown')[i], (0, 0, 0), ch=.008) for g in (-1, 1)]
    for i, (x, w, h, m, t) in enumerate(((-2.5, .95, 2.05, 'shdoor', 8), (-1.3, 1.0, 1.9, 'shshut', -5), (-.1, .95, 2.1, 'tealv', 4), (1.2, 1.1, 1.8, 'shdoor', -9), (2.4, .9, 2.0, 'shbrown', 6))): M = T(x, -.62, 0) @ T(rx=-12, rz=0) @ T(ry=t); b.box((0, 0, h / 2), (w, .05, h), m, M=M, ch=.008, grain=2); [b.box((0, -.03, z), (w - .24, .02, h * .3), m, M=M, ch=.006) for z in (h * .27, h * .7)]
    [b.box((x, .1, 1.12), (1.3, .75, .32), m, (q.uniform(-5, 5), q.uniform(-7, 7), q.uniform(-12, 12)), ch=.02) for x, m in ((-2.0, 'planks'), (.3, 'brown'), (1.9, 'planks'))]; b.box((-.8, .05, 1.42), (.7, .5, .34), 'shbrown', (4, 8, 20), ch=.02); r = .52; P = [(2.75 + r * math.cos(a), -.8, .56 + r * math.sin(a)) for a in np.linspace(0, 6.283, 17)]; b.tube(P, .022, 'iron', 5); [b.tube([(2.75, -.8, .56), p], .008, 'iron', 4, caps=False) for p in P[:-1:2]]; b.tube([(2.75, -.9, .56), (2.75, -.7, .56)], .05, 'iron', 6); s.put(b, 'kasa', 'fixed', 'wood', B)
    b = MB(); [pillow(b, x - .4, x + .4, .35, .85, z, .28, n=4, seed=k, mat='burlap') for k, (x, z) in enumerate([(-2.6 + .8 * i, 0) for i in range(7)] + [(-2.2 + .8 * i, .26) for i in range(6)] + [(-1.8 + .8 * i, .52) for i in range(5)])]; s.put(b, 'sakit', 'fixed', 'sandbag', [box(0, .6, .38, 2.9, .26, .38)]); return s
def sh_teline():
    """Scaffolding of bamboo in front of a house, 8.4 m wide, 8 m high; stands 1.2 m deep before the wall at y = 0."""
    s = town('sh_teline'); q = random.Random(2); b = MB(); B = []
    for x in np.arange(-4.0, 4.1, 1.6):
        for y in (-1.15, -.18): b.tube([(x + q.uniform(-.05, .05), y, -.1), (x + q.uniform(-.08, .08), y, 8.2 + q.uniform(-.2, .7))], .045, 'bambu', 6)
        B += [box(x, -1.15, 2.6, .05, .05, 2.7)]
    for z in (2.35, 4.4, 6.5):
        for y in (-1.2, -.13): b.tube([(-4.4, y, z + q.uniform(-.06, .06)), (4.4, y, z + q.uniform(-.06, .06))], .04, 'bambu', 6)
        [b.tube([(x, -1.4, z + .06), (x, -.02, z + .06)], .032, 'bambu', 5) for x in np.arange(-4.0, 4.1, 1.6)]
    for i, (x0, x1, z) in enumerate(((-4.0, .8, 2.45), (-1.0, 4.0, 4.5), (-3.8, 2.4, 6.6))): [b.box(((x0 + x1) / 2 + q.uniform(-.1, .1), -.95 + k * .28, z + .02), (x1 - x0, .24, .035), 'planks', (0, q.uniform(-.6, .6), q.uniform(-.5, .5)), ch=0) for k in range(3)]
    for k in range(3): a = -1 if k % 2 else 1; b.tube([(a * 4.0, -1.24, .3 + k * 2.6), (-a * 4.0, -1.24, 2.9 + k * 2.6)], .035, 'bambu', 5)
    s.put(b, 'putket', 'fixed', 'wood', B); b = MB(); n = 8
    for i, (x, w, z0, z1) in enumerate(((-2.4, 3.0, 4.6, 7.6), (2.6, 2.2, 2.6, 6.2))):
        for k in range(n): a, e = x - w / 2 + w * k / n, x - w / 2 + w * (k + 1) / n; y = lambda u: -1.28 - .07 * math.sin(u * 5 + i); quad(b, [(a, y(a), z0), (e, y(e), z0), (e, y(e), z1), (a, y(a), z1)], 'punos', cell=1); quad(b, [(e, y(e) + .02, z0), (a, y(a) + .02, z0), (a, y(a) + .02, z1), (e, y(e) + .02, z1)], 'punos', cell=1)
    s.put(b, 'matot', 'window', 'cloth', [box(-2.4, -1.28, 6.1, 1.5, .08, 1.5), box(2.6, -1.28, 4.4, 1.1, .08, 1.8)], ghost=True, hp=30); return s
def sh_bambu():
    """Pile of bamboo poles, 6 m long, chest-high."""
    s = town('sh_bambu'); q = random.Random(3); b = MB(); n = 0
    for r in range(5):
        for k in range(11 - r): y = (k - (10 - r) / 2) * .17 + q.uniform(-.02, .02); z = .1 + r * .155; b.tube([(-3 + q.uniform(-.35, .1), y, z), (3 + q.uniform(-.1, .35), y + q.uniform(-.04, .04), z + q.uniform(-.01, .02))], .075 + q.uniform(-.012, .008), 'bambu', 6)
    for x in (-2, 2): [ybox(b, x - .05, x + .05, g * 1.02 - .05, g * 1.02 + .05, -.2, 1.25, 'planks') for g in (-1, 1)]
    s.put(b, 'pino', 'fixed', 'wood', [box(0, 0, .22, 3.0, .92, .22), box(0, 0, .6, 3.0, .66, .2)]); return s
def sh_bambupysty():
    """Rack with bamboo poles standing in it, 4 m wide, 7 m high."""
    s = town('sh_bambupysty'); q = random.Random(6); b = MB(); [ybox(b, x - .07, x + .07, -.07, .07, -.2, 3.0, 'planks') for x in (-2, 2)]; [strut(b, (x, .0, 2.7), (x, 1.5, 0), .1, .1, 'planks') for x in (-2, 2)]; ybox(b, -2.3, 2.3, -.12, -.02, 2.7, 2.84, 'planks')
    for g in range(2):
        for k in range(26): x = -1.9 + 3.8 * k / 25 + q.uniform(-.03, .03); b.tube([(x, -1.0 - g * .16 + q.uniform(-.08, .08), 0), (x + q.uniform(-.12, .12), .55 + q.uniform(-.1, .1) - g * .16, q.uniform(5.6, 7.6))], .055, 'bambu', 5)
    s.put(b, 'teline', 'fixed', 'wood', [mbox(Matrix.Translation((0, -.75, 1.5)) @ Matrix.Rotation(-math.atan2(1.5, 6.6), 4, 'X'), (0, 0, 0), (1.95, .16, 1.6)), mbox(Matrix.Translation((0, -.1, 4.5)) @ Matrix.Rotation(-math.atan2(1.5, 6.6), 4, 'X'), (0, 0, 0), (1.95, .16, 1.6))]); return s
def sh_ruukkupino():
    """Wine jars in rows, one on the other."""
    s = town('sh_ruukkupino'); b = MB(); q = random.Random(4); [jar(b, -1.6 + i * .64, -.32 + j * .64, 0, .3, .66, mat='quarry') for i in range(6) for j in range(2)]; [jar(b, -1.28 + i * .64, 0, .66, .3, .66, mat='quarry') for i in range(5)]; [b.lathe([(.0, 0), (.2, 0), (.22, .06), (.1, .1), (0, .1)], 'shred', 8, M=T(-1.28 + i * .64, 0, 1.3)) for i in range(5)]; s.put(b, 'ruukut', 'fixed', 'brick', [box(0, 0, .34, 1.9, .6, .34), box(0, 0, .98, 1.6, .3, .33)]); return s
def sh_suitsuke():
    """Incense burner of iron in front of the temple."""
    s = town('sh_suitsuke'); b = MB(); b.lathe([(0, .5), (.5, .5), (.72, .72), (.78, 1.0), (.68, 1.12), (.7, 1.2), (.6, 1.2), (.58, 1.08), (0, 1.02)], 'iron', 16); [b.tube([(.55 * math.cos(a), .55 * math.sin(a), .62), (.72 * math.cos(a), .72 * math.sin(a), .25), (.62 * math.cos(a), .62 * math.sin(a), 0)], .09, 'iron', 7) for a in (.5, 2.6, 4.7)]; [b.tube([(g * .74, 0, 1.1), (g * .95, 0, 1.3), (g * .82, 0, 1.55), (g * .66, 0, 1.4)], .05, 'iron', 6) for g in (-1, 1)]; q = random.Random(1); [b.tube([(q.uniform(-.35, .35), q.uniform(-.35, .35), 1.0), (q.uniform(-.4, .4), q.uniform(-.4, .4), 1.5)], .008, 'shred', 4) for _ in range(14)]; s.put(b, 'pata', 'fixed', 'steel', [box(0, 0, .6, .6, .6, .6)]); return s
def sh_paali():
    """Bales of cotton, pressed and bound."""
    s = town('sh_paali'); q = random.Random(9); b = MB(); B = []
    for i, (x, y, z, r) in enumerate(((-.9, 0, 0, 4), (.35, .05, 0, -3), (1.6, -.05, 0, 6), (-.3, 0, .82, -5), (1.0, .05, .82, 3))): M = T(x, y, z, rz=r); pillow(b, -.6, .6, -.42, .42, 0, .8, M=M, n=5, seed=i, mat='linen'); [b.tube([(u, -.435, .05), (u, -.44, .74), (u, 0, .81), (u, .44, .74), (u, .435, .05)], .012, 'iron', 4, M=M, caps=False) for u in (-.35, 0, .35)]; B.append(mbox(M, (0, 0, .4), (.58, .4, .39)))
    s.put(b, 'paalit', 'fixed', 'sandbag', B); return s
def sh_piippu():
    """Chimney of the mill, 27 m."""
    s = town('sh_piippu'); b = MB(); ybox(b, -1.9, 1.9, -1.9, 1.9, -.5, 3.2, 'shred', ch=.04); ybox(b, -2.0, 2.0, -2.0, 2.0, 3.2, 3.5, 'trimstone'); b.lathe([(1.6, 3.5), (1.05, 26.0), (1.3, 26.2), (1.3, 26.9), (1.1, 27.0), (.8, 27.0), (.8, 25)], 'shred', 14); [b.lathe([(1.6 - .55 * (z - 3.5) / 22.5 + .03, z), (1.6 - .55 * (z - 3.5) / 22.5 + .03, z + .1)], 'iron', 14) for z in (8, 13, 18, 23)]; s.put(b, 'piippu', 'fixed', 'brick', [box(0, 0, 1.6, 1.9, 1.9, 1.8), box(0, 0, 14, 1.0, 1.0, 13)]); return s
def sh_tehdas():
    """Cotton mill: one great hall under a saw-tooth roof with rows of looms, packing room and office at its west end. 52 x 30 m."""
    s = town('sh_tehdas'); F, EA = .2, 5.0; W, D = 52.0, 30.0; X, Y = W / 2, D / 2; th = .4; q = random.Random(11); S_, E_, N_, O_ = T(-X, -Y), T(X, -Y, rz=90), T(X, Y, rz=180), T(-X, Y, rz=-90); NB = 5; BD = D / NB; XW = -X + 11.0
    kw = dict(kind='G', frame='iron', sill='granite', rev='trimstone', step=3.2); IN = 'shcream'
    wl(s, 's0', S_, W, 0, EA, 'shgreyb', IN, [(x, 2.8, F + 1.1, F + 3.7) for x in (3.4, 8.0, 14.6, 25.0, 30.4, 41.0, 46.4)], [(19.8, 2.4, F + 2.9), (35.8, 2.4, F + 2.9)], **kw); wl(s, 'n0', N_, W, 0, EA, 'shgreyb', IN, [(x, 2.8, F + 1.1, F + 3.7) for x in (5.0, 10.4, 21.0, 26.4, 37.0, 43.8, 48.4)], [(15.6, 2.4, F + 2.9), (31.6, 1.6, F + 2.5)], **kw)
    wl(s, 'e0', E_, D, 0, EA, 'shgreyb', IN, [(x, 2.8, F + 1.1, F + 3.7) for x in (5.0, 10.0, 20.4, 25.4)], [(15.2, 3.0, F + 3.2)], **kw); wl(s, 'o0', O_, D, 0, EA, 'shgreyb', IN, [(x, 2.4, F + 1.0, F + 3.2) for x in (4.0, 9.0, 21.0, 26.0)], [(15.0, 1.6, F + 2.5)], **kw)
    # saw-tooth roof: glass to the north, tin to the south; one tooth has been hit
    for k in range(NB):
        y0 = -Y + BD * k; y1 = y0 + BD; zr = EA + 2.6; b = MB(); XS = np.linspace(-X - .2, X + .2, 14); bx = []; hole = k == 3
        for a, e in zip(XS, XS[1:]):
            for j in range(4):
                ya, ye = y0 + (BD - .5) * j / 4, y0 + (BD - .5) * (j + 1) / 4; za, ze = EA + 2.6 * j / 4, EA + 2.6 * (j + 1) / 4
                if hole and math.hypot((a + e) / 2 - 7.5 + q.uniform(-.8, .8), ((ya + ye) / 2 - y0 - 2.6) * 1.3) < 4.2: continue
                f = [(a, ya, za + .05), (e, ya, za + .05), (e, ye, ze + .05), (a, ye, ze + .05)]; quad(b, f, 'tin', cell=9); quad(b, [(p[0], p[1], p[2] - .09) for p in f][::-1], 'planks', cell=9); bx.append(box((a + e) / 2, (ya + ye) / 2, (za + ze) / 2, (e - a) / 2, (ye - ya) / 2, .36)) if (j % 2 == 0) else None
        s.put(b, f'k{k}', 'roof', 'steel', bx, hp=420); b = MB(); yv = y1 - .5; m = 26
        [ybox(b, -X + W * i / m - .03, -X + W * i / m + .03, yv, yv + .06, EA + .35, zr, 'iron') for i in range(m + 1)]; [ybox(b, -X, X, yv - .02, yv + .08, z, z + .09, 'iron') for z in (EA + .3, EA + 1.4, zr - .05)]; ybox(b, -X, X, yv - .06, yv + .12, EA - .1, EA + .32, 'trimstone'); ybox(b, -X, X, yv + .06, y1 + .02, EA - .06, EA + .06, 'tin'); s.put(b, f'v{k}', 'fixed', 'steel', [box(0, yv, EA + .1, X, .08, .22)]); glasspanes(s, f'gl{k}', T(-X, yv, rz=0) @ T(0, .02), 0, [(W * i / 13 + .04, W * (i + 1) / 13 - .04, EA + .4, zr - .06) for i in range(13) if not (hole and i in (7, 8, 9))])
        for g, xg in ((-1, -X), (1, X)):  # end walls of the teeth
            v = [(xg, y0, EA), (xg, y1, EA), (xg, yv + .05, EA), (xg, yv + .05, zr), (xg, y0 + .0, EA)]; t = [(xg, y0, EA - .02), (xg, yv + .05, EA - .02), (xg, yv + .05, zr)]; b = MB(); [b.add([(p[0] + o, p[1], p[2]) for p in t], [(0, 1, 2) if (g > 0) == (o * g >= 0) else (2, 1, 0)], [[(p[1], p[2]) for p in t]], 'shgreyb', False) for o in (0, -g * .3)]; s.put(b, f'pä{k}{g + 1}', 'fixed', 'brick', [box(xg - g * .15, y0 + BD * .66, EA + .8, .15, BD * .25, .8)])
    for i, x in enumerate((-9.0, -1.0, 7.0, 15.0)):
        for j in range(1, NB): y = -Y + BD * j; b = MB(); b.lathe([(.2, F), (.2, F + .06), (.1, F + .14), (.09, EA - .5), (.2, EA - .2), (.2, EA - .08)], 'greypaint', 8, M=T(x, y - .25)); s.put(b, f'c{i}{j}', 'fixed', 'steel', [box(x, y - .25, EA / 2, .1, .1, EA / 2)])
    b = MB(); [strut(b, (-X + .3, -Y + BD * j - .25, EA - .16), (X - .3, -Y + BD * j - .25, EA - .16), .16, .2, 'greypaint') for j in range(1, NB)]; s.put(b, 'palkit', 'fixed', 'steel', [box(0, -Y + BD * j - .25, EA - .16, X - .3, .08, .1) for j in range(1, NB)]); deck(s, 'l', -X + th, X - th, -Y + th, Y - th, F, 'floor', 8, 5, 'fixed', cell=1.6)
    inwall(s, 'v0', T(XW, -Y + th, rz=90), D - 2 * th, F, EA - .05, [(5.0, 1.6, 2.4), (14.6, 2.6, 2.8), (24.4, 1.4, 2.3)], 'greenl', IN, .2, 5); inwall(s, 'v1', T(-X + th, -4.4), XW + X - th, F, EA - .05, [(7.6, 1.3, 2.2)], IN, IN, .16, 6); inwall(s, 'v2', T(-X + th, 5.4), XW + X - th, F, EA - .05, [(7.6, 1.3, 2.2)], IN, IN, .16, 7)
    def loom(id, x, y, rz):
        b = MB(); M = T(x, y, F, rz=rz); [ybox(b, g * .95 - .05, g * .95 + .05, -.55, .55, 0, .95, 'greypaint', M) for g in (-1, 1)]; [ybox(b, g * .95 - .04, g * .95 + .04, -.05, .06, .95, 1.55, 'greypaint', M) for g in (-1, 1)]; ybox(b, -.95, .95, -.06, .07, 1.5, 1.6, 'iron', M); [b.lathe([(0, -.88), (r, -.88), (r, .88), (0, .88)], m, 10, M=M @ T(0, y_, z, ry=90)) for r, y_, z, m in ((.17, .42, .5, 'linen'), (.12, -.42, .55, 'linen'))]; quad(b, [(-.85, -.42, .68), (.85, -.42, .68), (.85, .42, .67), (-.85, .42, .67)], 'linen', M, cell=1); b.lathe([(0, 0), (.3, 0), (.3, .06), (0, .06)], 'iron', 12, M=M @ T(1.02, .1, .5, ry=90)); s.put(b, id, 'fixed', 'steel', [mbox(M, (0, 0, .5), (1.0, .5, .5))], inner=True)
    n = 0
    for i, x in enumerate((-11.6, -6.4, 1.4, 4.4, 9.4, 12.6, 18.0, 21.4)):
        for j, y in enumerate((-12.6, -7.4, -1.6, 3.6, 9.6, 12.6)):
            if (i * 5 + j * 3) % 7 in (0, 4) or (4 < x < 14 and 3 < y < 11): continue
            loom(f'pu{n}', x, y, 90 + q.uniform(-2, 2)); n += 1
    b = MB(); [quad(b, [(x + .06 * math.cos(a), -12 + 0 * a, 0)] * 4, 'iron') for x in () for a in ()]; [b.tube([(-X + 12, y, EA - .5), (X - 1, y, EA - .5)], .035, 'iron', 6) for y in (-7.4, 3.6)]; s.put(b, 'akselit', 'window', 'steel', [box(0, y, EA - .5, X - 7, .03, .03) for y in (-7.4, 3.6)], ghost=True, hp=200)
    [desk(s, f'ds{i}', x, y, F, 1.5, .8, r, on=on) for i, (x, y, r, on) in enumerate(((-21.4, -11.6, 90, (('lamp', .4, .2),)), (-19.4, 9.6, 0, (('type', 0, .1),)), (-23.0, 12.0, 90, (('books', 0, .1),))))]; [cupboard(s, f'kp{i}', x, y, F, r, 1.3, 2.0, 'darkwood') for i, (x, y, r) in enumerate(((-24.9, -7.0, 90), (-24.9, 7.6, 90)))]; shelf(s, 'hy0', -18.4, Y - th - .2, F, 1.6, 2.0, 180, 4, 'cloth', 'darkwood') if False else None; rubble(s, 'rub', 7.5, 6.0, 6.5, 5.0, .7, ('tin', 'planks', 'brick'), F, 34, 5)
    goods(s, 'tav', [('sack', -21.0, .0, F, 1), ('sack', -20.2, .4, F, 3), ('crate', -23.4, 3.6, F, 2), ('crate', -23.6, -2.8, F, 5), ('sack', -21.4, .8, F, 6), ('crate', -17.0, -3.4, F, 7), ('barrel', 24.4, 13.0, F, 3), ('barrel', 24.6, -13.2, F, 5)]); n = 0
    for x in (-20.5, -5, 3, 11, 19):
        for y in (-12, -.4, 11.4): bulb(s, x, y, EA - .6, id=f'lamp{n}', shade='enamel'); n += 1
    b = MB(); [pict(b, 'k2', (XW + X + 9.0, -.03, EA - .55), 5.4, .8, S_), pict(b, 'k2', (15.0, -.03, EA - .55), 5.4, .8, O_)]; s.put(b, 'nimi', 'window', 'wood', [box(XW + 9.0, -Y - .02, EA - .55, 2.7, .03, .4)], ghost=True, hp=40); b = MB(); o_, t2 = .05, th + .02; [ybox(b, *r, -.9, F - .002, 'granite') for r in ((-X - o_, X + o_, -Y - o_, -Y + t2), (X - t2, X + o_, -Y + t2, Y - t2), (-X - o_, X + o_, Y - t2, Y + o_), (-X - o_, -X + t2, -Y + t2, Y - t2))]; s.put(b, 'base', 'fixed', 'rock', [box(0, 0, F / 2 - .45, X + o_, Y + o_, F / 2 + .445)]); return s
if __name__ == '__main__': main('shkama', [sh_paifang, sh_sulku, sh_teline, sh_bambu, sh_bambupysty, sh_ruukkupino, sh_suitsuke, sh_paali, sh_piippu, sh_tehdas])
