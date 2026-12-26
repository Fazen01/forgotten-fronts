"""Small things of the forest map. Run: FF_SUMMER=1 tools/blender/build.sh eifel4.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eifel import *
from forts import coil
def pole_(b, x, y, h, r=.045, seed=0, tilt=(0, 0), mat='rinde'): log(b, 'x', 0, h + .35, (0, 0), r, seed, mat=mat, seg=6, M=T(x, y, -.35) @ T(rx=tilt[0], ry=-90 + tilt[1]))
def stacheldraht():
    """German wire: two rolls and a third on top, four metres."""
    s = Set('stacheldraht'); q = random.Random(6); b = MB(); [coil(b, -2.05, 2.05, y, z, .42, q, 8) for y, z in ((-.45, .42), (.45, .42), (0, 1.02))]; [pole_(b, x, y, 1.15, .04, int(x * 5) + 9, (q.uniform(-5, 5), 0)) for x, y in ((-1.7, 0), (0, .05), (1.7, 0))]; s.put(b, 'w', 'panel', 'wood', [box(0, 0, .6, 2.05, .7, .6)], hp=90); return s
def schild(name, k, w, h, z=1.2, post=1, y=0, ground=.0):
    s = Set(name); b = MB(); [pole_(b, x, .05, z + h * .4, .04, int(x * 9) + 4) for x in ((0,) if post == 1 else (-w / 2 + .1, w / 2 - .1))]; b.box((0, 0, z), (w, .03, h), 'balken', ch=.004, grain=0); ek(b, k, (0, -.02, z), w - .02, h - .02); s.put(b, 'p', 'panel', 'wood', [box(0, 0, z / 2, .06, .05, z / 2 + .1)], hp=16); return s
def s_minen(): return schild('s_minen', 'minen', .9, .225, .8)
def s_mines(): return schild('s_mines', 'mines', 1.0, .25, .9)
def s_burst(): return schild('s_burst', 'burst', 1.2, .3, 1.35, 2)
def s_ration(): return schild('s_ration', 'ration', 1.2, .3, 1.35, 2)
def s_voss(): return schild('s_voss', 'voss', 1.9, .594, 1.7, 2)
def s_komm(): return schild('s_komm', 'komm', 1.9, .594, 1.7, 2)
def wegweiser(name, rows):
    s = Set(name); b = MB(); pole_(b, 0, .06, 2.1, .06, 3)
    for k, z, dx, rz in rows: M = T(0, 0, z, rz=rz); b.box((dx, 0, 0), (1.3, .03, .205), 'balken', ch=.004, grain=0, M=M); ek(b, k, (dx, -.02, 0), 1.28, .2, M); K = M @ T(dx, .02, 0, rz=180); ek(b, k, (0, 0, 0), 1.28, .2, K)
    s.put(b, 'p', 'panel', 'wood', [box(0, .05, 1.0, .07, .07, 1.05)], hp=24); return s
def weiser_us(): return wegweiser('weiser_us', (('trail', 1.95, .5, 0), ('voss_us', 1.68, -.4, 8)))
def weiser_de(): return wegweiser('weiser_de', (('komm_', 1.95, .5, 0), ('voss_', 1.68, -.4, -7)))
def band():
    """White engineer tape between two sticks: the way that has been cleared of mines."""
    s = Set('band'); b = MB(); [pole_(b, x, 0, .62, .022, int(x) + 5) for x in (-2, 0)]; n = 6
    for a in (-2, 0): P = [(a + 2 * i / n, .012 * (-1) ** i, .56 - .16 * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]; v = [(x, y, z + d) for x, y, z in P for d in (-.028, .028)]; f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]; b.add(v, f + [g[::-1] for g in f], [[(0, 0), (.3, 0), (.3, .05), (0, .05)]] * (2 * n), 'gefach', True)
    s.put(b, 'b', 'window', 'wood', [box(0, 0, .3, 2, .03, .3)], ghost=True, hp=6); return s
def stapel():
    """Spruce trunks ready to be fetched, held by stakes."""
    s = Set('stapel'); b = MB(); q = random.Random(3); r = .2; L = 4.2; n = 0
    for row, m in enumerate((6, 5, 4, 2)):
        for k in range(m): e = q.uniform(-.22, .22); log(b, 'x', -L / 2 + e, L / 2 + e, ((k - (m - 1) / 2) * r * 2.03 + (.2 if row == 3 else 0), r + .06 + row * r * 1.74), r * q.uniform(.84, 1.05), n, mat='rinde', seg=8); n += 1
    [strut(b, (x, -1.3, .05), (x, 1.3, .05), .14, .1, 'balken') for x in (-1.4, 1.4)]; [pole_(b, x, sy * 1.28, 1.0, .05, int(x * 3) + 8, (-sy * 6, 0)) for x in (-1.4, 1.4) for sy in (-1, 1)]; pillow(b, -1.9, -.2, -.55, .25, 1.12, .07, mat='moos', seed=2); s.put(b, 'l', 'fixed', 'log', [box(0, 0, .3, L / 2, 1.2, .3), box(0, 0, .85, L / 2, .82, .3), box(0, .1, 1.25, L / 2, .4, .16)]); return s
def feldmauer():
    """Dry wall between the fields, moss on it, one stretch slumped."""
    s = Set('feldmauer'); q = random.Random(8); b = MB(); n = 9; B = []
    top = lambda x: .92 - .34 * G_(x, 1.1, .5) + .05 * nz(x * 3, 1); w = .3
    for i in range(n):
        x0, x1 = -2 + 4 * i / n, -2 + 4 * (i + 1) / n; h0, h1 = top(x0), top(x1)
        for sy in (-1, 1): p = [(x0, sy * (w + .06), -.3), (x1, sy * (w + .06), -.3), (x1, sy * (w - .03), h1), (x0, sy * (w - .03), h0)]; quad(b, p if sy < 0 else p[::-1], 'bruchstone', cell=1.5)
        rock(b, ((x0 + x1) / 2 + q.uniform(-.05, .05), q.uniform(-.05, .05), (h0 + h1) / 2), q.uniform(.27, .34), i + 30, (1.0, .95, .42), 'moos' if i % 3 != 1 else 'bruchstone', 7, 5); B.append(box((x0 + x1) / 2, 0, (h0 + h1) / 4 + .04, 2 / n, w, (h0 + h1) / 4 + .04))
    [quad(b, [(sx * 2, -w * sx * (-1), -.3), (sx * 2, w * sx * (-1), -.3), (sx * 2, w * sx * (-1), top(sx * 2)), (sx * 2, -w * sx * (-1), top(sx * 2))][::-1], 'bruchstone', cell=1.5) for sx in (-1, 1)]; [rock(b, (1.1 + q.uniform(-.6, .6), sy * q.uniform(.45, .8), .06), q.uniform(.12, .22), k + 50, (1.2, 1, .7), 'bruchstone', 6, 4) for k in range(5) for sy in (-1, 1)]; s.put(b, 'm', 'fixed', 'rock', B); return s
def zaun(name, broken):
    s = Set(name); b = MB(); q = random.Random(4 + broken); [pole_(b, x, 0, 1.15, .06, int(x * 3) + 7, (q.uniform(-6, 6), 0)) for x in (-2, 0)]; R_ = [(-2.05, 0, .5), (-2.05, 0, .98), (0, 0, .52), (0, 0, 1.0)]
    for i, (x, y, z) in enumerate(R_): e = (x + 2.05, .02, z + q.uniform(-.03, .03)) if not (broken and i in (1, 2)) else (x + 1.9, .35, .06); b.tube([(x, -.06, z), ((x + e[0]) / 2, -.05 + (e[1]) / 2, (z + e[2]) / 2 - .02), e], .04, 'balken', 5, endmat='cutwood')
    s.put(b, 'z', 'panel', 'wood', [box(0, 0, .55, 2.0, .06, .55)] if not broken else [box(x, 0, .55, .07, .07, .55) for x in (-2, 0)], hp=36); return s
def zaun_a(): return zaun('zaun_a', 0)
def zaun_b(): return zaun('zaun_b', 1)
def wegkreuz():
    """Stone cross at the wayside, two hundred years old."""
    s = Set('wegkreuz'); b = MB(); b.box((0, 0, .2), (1.1, .9, .5), 'bruchstone', ch=.04); b.box((0, 0, .85), (.62, .5, .9), 'trimstone', ch=.03); b.box((0, 0, 1.33), (.74, .6, .1), 'granite', ch=.02); b.box((0, 0, 1.95), (.2, .18, 1.2), 'trimstone', ch=.03); b.box((0, 0, 2.12), (.78, .17, .2), 'trimstone', ch=.03); b.box((0, -.262, .86), (.4, .02, .4), 'moosbeton'); pillow(b, -.5, .5, -.4, .4, .45, .05, mat='moos'); s.put(b, 'k', 'fixed', 'rock', [box(0, 0, .65, .5, .4, .68), box(0, 0, 1.95, .12, .1, .62), box(0, 0, 2.12, .39, .09, .1)]); return s
def graeber():
    """Four old gravestones in the churchyard."""
    s = Set('graeber'); b = MB(); B = []
    for i, (x, y, h, t) in enumerate(((-1.9, .1, .95, 3), (-.6, -.1, 1.15, -4), (.8, .15, .85, 9), (2.0, -.05, 1.05, -2))): M = T(x, y, 0, rx=t); m = ('granite', 'trimstone', 'bruchstone', 'granite')[i]; b.box((0, 0, h / 2 - .1), (.62, .16, h + .2), m, ch=.03, M=M); i % 2 and (b.box((0, 0, h + .2), (.13, .12, .46), m, ch=.02, M=M), b.box((0, 0, h + .25), (.4, .11, .12), m, ch=.02, M=M)); pillow(b, x - .3, x + .3, y - 1.6, y - .2, 0, .14, mat='moos', seed=i); B.append(mbox(M, (0, 0, h / 2), (.31, .09, h / 2)))
    s.put(b, 'g', 'fixed', 'rock', B); return s
def kisten(name, us):
    s = Set(name); b = MB(); I_ = ((-.5, 0, 0, 4), (.45, .05, 0, -3), (-.05, 0, .42, 8)) if us else ((-.45, 0, 0, 2), (.5, .05, 0, -5), (.45, .03, .42, 3)); m = 'cutwood' if us else 'olive'
    for i, (x, y, z, r) in enumerate(I_): M = T(x, y, z, rz=r); b.box((0, 0, .21), (.86, .5, .42), 'planks' if us else 'olive', ch=.01, grain=0, M=M); [b.box((sx * .36, 0, .21), (.07, .53, .44), 'balken', M=M) for sx in (-1, 1)]; us and ek(b, 'ration' if i != 1 else 'cal', (0, -.252, .22), .56 if i != 1 else .4, .14 if i != 1 else .15, M)
    if us: [b.box((.95 + k * .19, -.3, .24), (.14, .34, .46), 'olive', ch=.02) for k in range(3)]; [b.tube([(.95 + k * .19, -.42, .48), (.95 + k * .19, -.42, .52), (.95 + k * .19, -.2, .52), (.95 + k * .19, -.2, .48)], .012, 'olive', 5) for k in range(3)]
    else: [b.lathe([(0, 0), (.13, 0), (.13, .5), (.06, .56), (0, .56)], 'greyv', 10, M=T(1.15 + .28 * k, -.2, 0)) for k in range(2)]
    s.put(b, 'k', 'panel', 'wood', [box(0, 0, .42, .95, .27, .42), box(1.15, -.25, .24, .28, .2, .24)], hp=60); return s
def kisten_us(): return kisten('kisten_us', True)
def kisten_de(): return kisten('kisten_de', False)
def obstbaum(name, seed):
    """Old apple tree in November: bare but for a few leaves."""
    s = Set(name, ground=False); q = random.Random(seed); b = MB(); lv = MB()
    def branch(p, d, l, r, k):
        n = 3; P = [V(p)]; e = V(d).normalized()
        for i in range(n): e = (e + V((q.uniform(-.28, .28), q.uniform(-.28, .28), q.uniform(-.05, .22)))).normalized(); P.append(P[-1] + e * l / n)
        b.tube([x[:] for x in P], [r, r * .85, r * .66, r * .45], 'rinde', 8 if k == 0 else 5 if k == 1 else 3, caps=False)
        if k < 3:
            for i in range((5, 3, 3)[k]): a = q.uniform(0, 6.283); t = q.uniform(.45, 1); s_ = P[min(n, 1 + int(t * (n - 1) + .5))]; o = V((math.cos(a), math.sin(a), q.uniform(.15, .75))); branch(s_[:], ((e * .5) + o)[:], l * (.95 if k == 0 else .62), r * (.5 if k else .48), k + 1)
        elif q.random() < .5: c = P[-1]; g = V((q.uniform(-1, 1), q.uniform(-1, 1), .4)).normalized() * .07; h = V((-g.y, g.x, .02)); lv.add([(c - g)[:], (c + h)[:], (c + g)[:], (c - h)[:]], [(0, 1, 2, 3), (3, 2, 1, 0)], [[(0, 0), (.1, 0), (.1, .1), (0, .1)]] * 2, 'laub')
    branch((0, 0, -.2), (q.uniform(-.15, .15), q.uniform(-.15, .15), 1), 1.75, .2, 0); b.v += lv.v if False else []; s.put(b, 's', 'fixed', 'log', [box(0, 0, .8, .17, .17, 1.0)]); s.put(lv, 'l', 'window', 'hay', [box(0, 0, 3, 1, 1, .5)], ghost=True, hp=9); return s
def obst_a(): return obstbaum('obst_a', 3)
def obst_b(): return obstbaum('obst_b', 11)
def lore():
    """Tipping wagon beside the old mine railway."""
    s = Set('lore'); b = MB(); [b.lathe([(0, -.03), (.2, -.03), (.2, .02), (.235, .02), (.235, .05), (0, .05)], 'rust', 14, M=T(sx * .31, sy * .45, .22, ry=90 * sx)) for sx in (-1, 1) for sy in (-1, 1)]; b.box((0, 0, .34), (.5, 1.5, .1), 'rust', ch=.01); v = [(sx * w_, sy * l, z) for z, w_, l in ((.4, .3, .62), (1.05, .52, .8)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F_ = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; b.add(v, F_ + [f[::-1] for f in F_], [[(0, 0), (1, 0), (1, .7), (0, .7)]] * 8, 'rust', False); quad(b, [(-.32, -.65, .5), (.32, -.65, .5), (.32, .65, .5), (-.32, .65, .5)], 'laub'); s.put(b, 'l', 'fixed', 'steel', [box(0, 0, .55, .48, .8, .52)]); return s
MAKERS = [stacheldraht, s_minen, s_mines, s_burst, s_ration, s_voss, s_komm, weiser_us, weiser_de, band, stapel, feldmauer, zaun_a, zaun_b, wegkreuz, graeber, kisten_us, kisten_de, obst_a, obst_b, lore]
if __name__ == '__main__': main('eifel4', MAKERS)
