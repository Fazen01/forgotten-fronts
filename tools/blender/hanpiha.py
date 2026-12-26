"""Things for the villages, the yard of the fortress and the breaches of the Great Wall map. Run: FF_SUMMER=1 "$BLENDER" -b --factory-startup -P tools/blender/hanpiha.py -- ; python tools/blender/apart.py hanpiha_s"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hanhai import *
from yard44 import cartwheel
def ONE_(name, b, mat, boxes, hp=None, kind='panel', ghost=False): s = Set(name); s.put(b, 'a', kind, mat, boxes, hp=hp, ghost=ghost); return s
def bricks(b, n, w, d, zf, seed, mat='wallbrick'):
    """Loose bricks of the Wall: 40 x 20 x 10 cm, lying as they fell."""
    q = random.Random(seed)
    for _ in range(n):
        a, r = q.uniform(0, 6.2832), math.sqrt(q.random()); x, y = math.cos(a) * r * w / 2, math.sin(a) * r * d / 2; L = q.choice((.4, .4, .28, .2)); b.box((x, y, zf(x, y) + .03), (L, .2, .1), mat, (q.uniform(-22, 22), q.uniform(-22, 22), q.uniform(0, 180)), ch=0, grain=0)
def chunk(b, c, size, rot, seed, mat='wallbrick'):
    """A piece of the Wall that came down in one: courses of brick, stepped edges."""
    q = random.Random(seed); w, d, h = size; M = Matrix.Translation(c) @ Matrix.Rotation(rad(rot[2]), 4, 'Z') @ Matrix.Rotation(rad(rot[1]), 4, 'Y') @ Matrix.Rotation(rad(rot[0]), 4, 'X'); n = max(2, round(h / .12))
    x0, x1, y0, y1 = -w / 2, w / 2, -d / 2, d / 2
    for i in range(n): a, e, f, g = (q.uniform(0, .2) for _ in range(4)); k = 1 - .35 * abs(i / (n - 1) - .4); z = -h / 2 + i * h / n; b.box((((x0 + a) + (x1 - e)) / 2 * k, ((y0 + f) + (y1 - g)) / 2 * k, z + h / n / 2), ((x1 - x0 - a - e) * k, (y1 - y0 - f - g) * k, h / n - .004), mat, ch=0, grain=0, M=M)
    return M
def raunio_a():
    s = Set('raunio_a'); b = MB(); zf = lambda x, y: .42 * max(0, 1 - (x / 1.7) ** 2 - (y / 1.25) ** 2) - .04; grid(b, -1.8, 1.8, -1.35, 1.35, lambda x, y: zf(x, y) + .07 * nz(x * 3.1, y * 3.1) - .03, 'debris', 11, 9); bricks(b, 26, 3.5, 2.6, zf, 3); M = chunk(b, (.3, .1, .42), (1.0, .7, .6), (14, -20, 30), 4); s.put(b, 'a', 'fixed', 'rock', [box(0, 0, .1, 1.1, .8, .22), mbox(M, (0, 0, 0), (.46, .32, .29))]); return s
def raunio_b():
    s = Set('raunio_b'); b = MB(); zf = lambda x, y: .24 * max(0, 1 - (x / 1.3) ** 2 - (y / 1.0) ** 2) - .04; grid(b, -1.4, 1.4, -1.1, 1.1, lambda x, y: zf(x, y) + .05 * nz(x * 3.3 + 5, y * 3.3) - .03, 'debris', 9, 7); bricks(b, 22, 2.7, 2.1, zf, 8); s.put(b, 'a', 'fixed', 'rock', [box(0, 0, .02, .8, .6, .14)]); return s
def lohkare():
    """Big tumbled piece with a battlement still on it: cover."""
    s = Set('lohkare'); b = MB(); M = chunk(b, (0, 0, .5), (2.1, .85, 1.15), (8, -11, 0), 11); N = chunk(b, (1.35, -.5, .22), (.8, .7, .5), (-20, 14, 40), 12); bricks(b, 16, 3.6, 2.4, lambda x, y: 0, 13); s.put(b, 'a', 'fixed', 'rock', [mbox(M, (0, 0, 0), (.95, .38, .52)), mbox(N, (0, 0, 0), (.35, .3, .22))]); return s
def bricksies():
    """Only loose bricks, to walk over."""
    s = Set('tiilia', ground=False); b = MB(); bricks(b, 18, 3.4, 2.6, lambda x, y: 0, 21); s.put(b, 'a', 'window', 'rock', [box(0, 0, .03, 1.4, 1.0, .03)], ghost=True); return s
def mylly_kivi():
    """The village mill: a stone roller on a round stone table, turned by a donkey."""
    b = MB(); [b.box((math.cos(a) * .55, math.sin(a) * .55, .3), (.3, .3, .62), 'fels', (0, 0, math.degrees(a)), ch=.03) for a in (.5, 2.6, 4.7)]; b.lathe([(0, .55), (1.05, .55), (1.12, .6), (1.12, .74), (1.06, .79), (0, .78)], 'fels', 24); b.lathe([(0, 0), (.3, 0), (.33, .06), (.3, .82), (0, .82)], 'fels', 16, M=T(.1, 0, 1.09, ry=90)); b.tube([(0, 0, .7), (0, 0, 1.75)], .06, 'oldlog', 8, True)
    for sy in (-1, 1): b.box((.52, sy * .42, 1.09), (1.25, .07, .09), 'oldlog', ch=.01, grain=0)
    [b.box((x, 0, 1.09), (.08, .92, .1), 'oldlog', ch=.01, grain=1) for x in (0, 1.1)]; b.tube([(1.1, .4, 1.09), (1.9, .55, 1.0)], .035, 'oldlog', 6, True); return ONE_('mylly_kivi', b, 'rock', [box(0, 0, .4, 1.0, 1.0, .4), box(.55, 0, 1.1, .45, .34, .32)], kind='fixed')
def karry():
    """Farm cart with two wheels, its shafts on the ground."""
    b = MB(); K = T(0, 0, 0, ry=-7); [cartwheel(b, 0, sy * .78, .62, 14) for sy in (-1, 1)]; b.tube([(0, -.8, .62), (0, .8, .62)], .05, 'oldlog', 8, True); b.box((0, 0, .75), (2.2, 1.15, .06), 'planks', ch=.006, grain=0, M=K); [b.box((.75, sy * .5, .68), (4.0, .09, .1), 'oldlog', ch=.012, grain=0, M=K) for sy in (-1, 1)]
    for sy in (-1, 1): [b.box((x, sy * .55, .97), (.05, .05, .42), 'oldlog', ch=0, M=K) for x in (-1.0, -.35, .35, 1.0)]; b.box((0, sy * .55, 1.15), (2.15, .05, .06), 'oldlog', ch=0, grain=0, M=K)
    pillow(b, -.95, .8, -.48, .48, .78, .42, K, seed=4, mat='olki'); s = ONE_('karry', b, 'wood', [mbox(K, (0, 0, .85), (1.1, .6, .2)), box(0, .78, .62, .55, .06, .55), box(0, -.78, .62, .55, .06, .55)], 60); return s
def cob(b, p, d, L=.2, r=.03): e = tuple(p[i] + d[i] * L for i in range(3)); m = tuple(p[i] + d[i] * L * .5 for i in range(3)); b.tube([p, m, e], r, 'maissi', 5, True)
def maissi():
    """Corn hung up to dry round a post, as they do it in the north."""
    q = random.Random(5); b = MB(); b.tube([(0, 0, 0), (0, 0, 2.5)], .06, 'oldlog', 7, True)
    for k in range(9):
        z = 2.25 - k * .2
        for i in range(11): a = i * .571 + k * .3; b.box((math.cos(a) * .17, math.sin(a) * .17, z), (.065, .065, .24), 'maissi', (0, 0, math.degrees(a)), ch=.018, grain=2, M=None)
    b.lathe([(0, .3), (.34, .02), (.36, 0), (0, .22)], 'olki', 10, M=T(0, 0, 2.38)); return ONE_('maissi', b, 'wood', [box(0, 0, 1.35, .22, .22, 1.2)], 30)
def olkiaita():
    """Fence of sorghum stalks, bound with straw."""
    q = random.Random(9); b = MB(); n = 26
    for i in range(n): x = -1.5 + 3 * (i + .5) / n; h = 1.45 + q.uniform(-.16, .2); b.tube([(x, q.uniform(-.03, .03), -.15), (x + q.uniform(-.06, .06), q.uniform(-.05, .05), h)], .024, 'olki', 4)
    [b.box((0, sy * .04, z), (3.05, .03, .045), 'oldlog', ch=0, grain=0) for z in (.42, 1.1) for sy in (-1, 1)]; return ONE_('olkiaita', b, 'wood', [box(0, 0, .72, 1.5, .05, .75)], 18)
def ruukut(): b = MB(); jar(b, 0, 0, 0, .42, .95); jar(b, .82, .12, 0, .34, .72); jar(b, .3, .72, 0, .26, .5); b.lathe([(0, .03), (.44, .0), (.44, .03), (0, .06)], 'planks', 12, M=T(0, 0, .94)); return ONE_('ruukut', b, 'glass', [box(0, 0, .47, .38, .38, .47), box(.82, .12, .36, .3, .3, .36)], 16)
def korit():
    b = MB()
    for x, y, r, h in ((0, 0, .32, .3), (.62, .2, .27, .24), (.25, .62, .3, .1)): b.lathe([(0, .02), (r * .75, 0), (r, h), (r - .03, h), (r * .7, .04), (0, .05)], 'punos', 14, M=T(x, y, 0)); pillow(b, x - r * .8, x + r * .8, y - r * .8, y + r * .8, h * .55, h * .55, seed=int(x * 9), mat='maissi' if h > .25 else 'olki', n=5)
    return ONE_('korit', b, 'wood', [box(.2, .2, .15, .4, .4, .15)], 9, ghost=True)
def stele():
    """Inscribed stone on the back of a tortoise."""
    b = MB(); b.lathe([(0, .5), (.38, .44), (.58, .26), (.6, .1), (.5, 0), (0, 0)][::-1], 'fels', 14, M=Matrix.Diagonal((1.35, 1, 1, 1))); b.lathe([(0, .2), (.12, .16), (.16, .02), (.12, -.1), (0, -.14)][::-1], 'fels', 8, M=T(.92, 0, .42)); [b.box((sx * .5, sy * .5, .08), (.3, .22, .16), 'fels', (0, 0, sx * sy * 30), ch=.03) for sx in (-1, 1) for sy in (-1, 1)]
    b.box((0, 0, 1.42), (.24, .92, 1.95), 'wallstone', ch=.02, grain=2); b.lathe([(0, -.13), (.5, -.13), (.5, .13), (0, .13)], 'wallstone', 18, M=T(0, 0, 2.38, ry=90)); [b.box((.122, y, 1.45), (.01, .035, 1.5), 'dark', ch=0) for y in (-.27, -.09, .09, .27)]; return ONE_('stele', b, 'rock', [box(0, 0, .25, .75, .5, .25), box(0, 0, 1.6, .14, .46, 1.25)], kind='fixed')
def lion(sg):
    """Guardian lion of stone on its plinth, one paw on a ball."""
    b = MB(); b.box((0, 0, .3), (.7, .95, .6), 'wallstone', ch=.02, grain=0); b.box((0, 0, .63), (.8, 1.05, .08), 'wallstone', ch=.015, grain=0); L = 'fels'; S_ = lambda x, y, z, r, k=(1, 1, 1): b.sphere((x, y, z), r, L, seg=12, rings=8, scale=k)
    S_(0, .2, .9, .27, (.95, 1.1, .9)); S_(0, -.02, 1.12, .25, (.9, .95, 1.25)); S_(0, -.12, 1.5, .25, (1.05, 1, .95)); S_(0, -.34, 1.43, .14, (1.1, .9, .7)); S_(0, -.33, 1.33, .1, (1.1, .9, .5))
    for x in (-1, 1): b.tube([(x * .15, -.2, 1.15), (x * .17, -.33, .9), (x * .17, -.36, .68)], .075, L, 7, True); S_(x * .17, -.4, .71, .085, (1, 1.3, .6)); S_(x * .24, .22, .78, .15, (.8, 1.4, .8)); S_(x * .1, -.36, 1.56, .035); [S_(x * (.2 + .02 * k), -.05 + k * .07, 1.62 - k * .14, .085) for k in range(4)]; S_(x * .1, .02, 1.7, .08)
    S_(sg * .17, -.42, .76, .11); b.tube([(0, .42, .9), (.02, .5, 1.12), (0, .4, 1.32)], .06, L, 6, True); return ONE_('leijona_' + ('a' if sg < 0 else 'b'), b, 'rock', [box(0, 0, .33, .36, .49, .34), box(0, 0, 1.15, .24, .34, .5)], kind='fixed')
def pyhakko():
    """Small shrine by the road, with a stone bowl for incense."""
    s = Set('pyhakko'); b = MB(); b.box((0, .1, .25), (1.5, 1.2, .5), 'wallstone', ch=.02, grain=0); [b.box((sg * .55, .15, 1.05), (.22, .9, 1.1), 'wallbrick', ch=0) for sg in (-1, 1)]; b.box((0, .52, 1.05), (1.0, .16, 1.1), 'wallbrick', ch=0); b.box((0, -.2, 1.52), (1.12, .1, .2), 'lack', ch=.01, grain=0); hn(b, 'fu', (0, .43, 1.1), .56, .56); b.lathe([(0, 0), (.16, 0), (.2, .12), (.17, .2), (.15, .18), (0, .16)], 'iron', 12, M=T(0, -.05, .5)); [b.tube([(x, -.05, .66), (x * 1.5, -.06, .95)], .006, 'lack', 4) for x in (-.05, 0, .05)]
    s.put(b, 'a', 'fixed', 'rock', [box(0, .1, .25, .75, .6, .25), box(0, .3, 1.05, .66, .35, .56)]); tile_roof(s, 1.5, 1.1, 1.6, 34, .22, .1, 1, 1, 'tongwa', 'planks', None, 30); crest(s, 'cr', -.8, .8, 1.6 + .55 * math.tan(rad(34)) + .08, .14, .12); [gable2(s, f'g{k}', sides(1.32, 1.1)[k], 1.1, 1.6, 34, 'wallbrick', 'wallbrick', .16, 2, (), make=mpanel, mat='brick', core='brick', trim=None) for k in (1, 3)]; b = MB(); b.lathe([(.0, 0), (.24, 0), (.26, .3), (.36, .34), (.4, .62), (.36, .66), (.32, .6), (0, .56)], 'fels', 14, M=T(0, -1.15, 0)); [b.tube([(x, -1.15, .56), (x * 1.3, -1.14, .9)], .007, 'lack', 4) for x in (-.09, -.03, .04, .1)]; s.put(b, 'bowl', 'fixed', 'rock', [box(0, -1.15, .33, .32, .32, .33)]); return s
def katos():
    """Roof on four posts over the stairs that come up from the tunnel."""
    s = Set('katos'); W, D, Z, P = 3.4, 6.0, 2.5, 28; b = MB(); B = []
    for sx in (-1, 1):
        for y in (-2.7, 0, 2.7): pillar(b, sx * 1.5, y, 0, Z, .1); B.append(box(sx * 1.5, y, Z / 2, .1, .1, Z / 2))
        b.box((sx * 1.5, 0, Z - .08), (.14, D, .18), 'lack', ch=0, grain=1); B.append(box(sx * 1.5, 0, Z - .08, .07, D / 2, .09))
    [b.box((0, y, Z - .08), (3.0, .12, .16), 'lack', ch=0, grain=0) for y in (-2.7, 0, 2.7)]; s.put(b, 'p', 'beam', 'wood', B, hp=300)
    with s.at(T(rz=90)): z = tile_roof(s, D, W, Z, P, .4, .25, 3, 1, 'tongwa', 'planks', None, 50); crest(s, 'cr', -D / 2 - .22, D / 2 + .22, z + .02, .22, .15)
    return s
def porttiovi():
    """One leaf of the fortress gate: thick timber with rows of iron nails."""
    b = MB(); w, h = 1.62, 3.3; both(b, 'leaf', T(0, 0, h / 2), w, h, .075); b.box((0, 0, h / 2), (w, .14, h), 'lack', ch=0, grain=2); return ONE_('porttiovi', b, 'wood', [box(0, 0, h / 2, w / 2, .07, h / 2)], 900, 'fixed')
def tunnelilamppu():
    """Lamp in a wire cage under the vault."""
    b = MB(); b.lathe([(0, 0), (.09, 0), (.09, -.05), (.05, -.08), (0, -.08)][::-1], 'iron', 10); b.lathe([(0, -.24), (.05, -.2), (.055, -.14), (.03, -.08), (0, -.08)], 'flame', 9); [b.tube([(math.cos(a) * .05, math.sin(a) * .05, -.07), (math.cos(a) * .085, math.sin(a) * .085, -.17), (0, 0, -.28)], .005, 'iron', 4) for a in (0, 1.57, 3.14, 4.71)]; s = Set('tunnelilamppu', ground=False); s.put(b, 'a', 'window', 'glass', [box(0, 0, -.14, .08, .08, .14)], ghost=True, hp=3); s.mark('lamp', 0, 0, -.16); return s
def laituri():
    """Platform of the station: stone edge, slabs."""
    s = Set('asemalaituri'); b = MB(); b.box((0, 0, -.1), (6.0, 3.6, 1.0), 'wallstone', ch=0, grain=0); quad(b, [(-3, -1.8, .404), (3, -1.8, .404), (3, 1.8, .404), (-3, 1.8, .404)], 'paving', cell=2); b.box((0, -1.72, .4), (6.0, .3, .06), 'trimstone', ch=.008, grain=0); s.put(b, 'a', 'fixed', 'rock', [box(0, 0, -.1, 3.0, 1.8, .5)]); return s
def luiska():
    """Slope at the end of the platform."""
    s = Set('laituriluiska'); b = MB(); L = 2.4; P = [(0, .404), (L, .0), (L, -.6), (0, -.6)]; quad(b, [(0, -1.8, .404), (L, -1.8, 0), (L, 1.8, 0), (0, 1.8, .404)], 'paving', cell=2); [b.add([(x, sg * 1.8, z) for x, z in P], [(3, 2, 1, 0) if sg < 0 else (0, 1, 2, 3)], [[(x, z) for x, z in (P[::-1] if sg < 0 else P)]], 'wallstone', False) for sg in (-1, 1)]; a = math.degrees(math.atan2(.404, L)); M = T(0, 0, .404) @ T(ry=a); s.put(b, 'a', 'fixed', 'rock', [mbox(M, (1.217, 0, -.2), (1.217, 1.8, .2))]); return s
def laatikot():
    """Ammunition boxes of the Chinese army, one open, with stick grenades."""
    s = Set('laatikot_cn'); b = MB(); B = []
    for x, y, z, a in ((0, 0, 0, 3), (.02, .0, .32, -5), (.95, .1, 0, 12), (-.2, -.72, 0, 85)): M = T(x, y, z, rz=a); b.box((0, 0, .155), (.84, .42, .3), 'planks', ch=.01, grain=0, M=M); [b.box((sx * .3, 0, .155), (.06, .45, .32), 'wood', ch=0, M=M) for sx in (-1, 1)]; [hn(b, 'crate', (0, -.212, .155), .3, .2, M @ T(rz=r)) for r in (0, 180)]; B.append(mbox(M, (0, 0, .155), (.42, .21, .155)))
    M = T(.95, .1, .31, rz=12); [b.tube([(-.26 + k * .1, -.12, .03), (-.26 + k * .1, .1, .03)], .014, 'wood', 6, True, M=M) for k in range(6)]; [b.tube([(-.26 + k * .1, .06, .03), (-.26 + k * .1, .17, .03)], .03, 'iron', 7, True, M=M) for k in range(6)]; s.put(b, 'a', 'panel', 'wood', B, hp=40); return s
def asemakyltti():
    b = MB(); [b.box((sx * 1.0, 0, 1.2), (.1, .1, 2.5), 'whitel', ch=.008) for sx in (-1, 1)]; b.box((0, 0, 1.95), (2.2, .06, .92), 'whitel', ch=.008, grain=0); hn(b, 'station', (0, -.036, 1.95), 2.05, .86); hn(b, 'station', (0, -.036, 1.95), 2.05, .86, T(rz=180)); return ONE_('asemakyltti', b, 'wood', [box(0, 0, 1.95, 1.05, .05, .46), box(-1, 0, 1.2, .06, .06, 1.2), box(1, 0, 1.2, .06, .06, 1.2)], 30)
def kmkivi(): b = MB(); b.box((0, 0, .5), (.42, .16, 1.0), 'whitel', ch=.02); hn(b, 'km', (0, -.083, .72), .38, .22); hn(b, 'km', (0, -.083, .72), .38, .22, T(rz=180)); return ONE_('kmkivi', b, 'rock', [box(0, 0, .5, .21, .08, .5)], kind='fixed')
def kiinapenkki():
    """Table and four stools of stone under the tree."""
    b = MB(); b.lathe([(.26, 0), (.18, .1), (.17, .5), (.28, .62), (.52, .64), (.55, .68), (.55, .74), (0, .74)], 'wallstone', 18); [b.lathe([(.17, 0), (.21, .1), (.21, .32), (.17, .42), (0, .42)], 'wallstone', 12, M=T(math.cos(a) * 1.02, math.sin(a) * 1.02, 0)) for a in (.4, 1.97, 3.54, 5.11)]; b.lathe([(0, 0), (.06, 0), (.09, .07), (.05, .13), (0, .15)], 'quarry', 9, M=T(.12, .1, .74)); return ONE_('kiinapenkki', b, 'rock', [box(0, 0, .37, .42, .42, .37)] + [box(math.cos(a) * 1.02, math.sin(a) * 1.02, .21, .17, .17, .21) for a in (.4, 1.97, 3.54, 5.11)], kind='fixed')
def tornisalko():
    """Short flag pole for the tower room, on a block of stone."""
    b = MB(); b.lathe([(.2, 0), (.2, .14), (.08, .18), (0, .18)], 'wallstone', 12); b.tube([(0, 0, .1), (0, 0, 2.9)], .026, 'lack', 8, True); b.sphere((0, 0, 2.93), .045, 'brass'); s = ONE_('tornisalko', b, 'wood', [box(0, 0, 1.45, .06, .06, 1.45)], kind='fixed'); s.mark('flag', 0, 0, 2.86); return s
def tikapuu(name='tikapuu', long=7.7, foot=1.88):
    """Storm ladder of bamboo, leaning on the Wall (which is at y = 0). foot: how far from the Wall it stands."""
    s = Set(name); b = MB(); M = T(0, -foot, 0, rx=-15.5); [b.tube([(sx * .28, 0, -.1), (sx * .22, 0, long)], .042, 'bambu', 7, True, M=M) for sx in (-1, 1)]; [b.tube([(-.31 + k * .0012, .03, .28 + k * .31), (.31 - k * .0012, .03, .28 + k * .31)], .025, 'bambu', 6, True, M=M) for k in range(int((long - .35) / .31))]
    for z in (long * .33, long * .68): b.tube([(-.27, .06, z - .16), (.26, .06, z + .13)], .018, 'bambu', 5, True, M=M)
    s.put(b, 'ladder', 'panel', 'wood', [mbox(M, (0, 0, long / 2), (.25, .03, long / 2))], hp=60); return s
if __name__ == '__main__': main('hanpiha', [raunio_a, raunio_b, lohkare, bricksies, mylly_kivi, karry, maissi, olkiaita, ruukut, korit, stele, lambda: lion(-1), lambda: lion(1), pyhakko, katos, porttiovi, tunnelilamppu, laituri, luiska, laatikot, asemakyltti, kmkivi, kiinapenkki, tornisalko, tikapuu, lambda: tikapuu('tikapuu_b', 6.4, 1.5)])
