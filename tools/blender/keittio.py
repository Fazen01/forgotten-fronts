"""What gardeners and grooms left behind at the palace: rows of cabbages, pumpkins and beans in the kitchen garden, compost bays; and in the stable yard the manure heap and the treasures of the palace, packed for a journey that never began.
Run: FF_SUMMER=1 tools/blender/build.sh keittio.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palatsikit import *
from puisto import Green, hedge
from yard44 import cartwheel
from cases import boxes_de
class Out(Green):
    """Stands in the open: nothing of it belongs to the inside of a house."""
    def put(s, *a, **k): k.pop('inner', None); return super().put(*a, **k)
def small(name, sky=.8): s = Out(name); s.sky = sky; return s
def leafy(b, M, L, w, mat, lift=.5, curl=.35, n=4):
    """One broad leaf that starts at M and grows along +y: rises, then bends over."""
    f = lambda u: (L * u, L * (lift * u - curl * u * u * 1.6)); wd = lambda u: w * math.sin(min(1, .12 + u * .95) * math.pi) ** .7
    v, q, uv = [], [], []
    for i in range(n + 1):
        u = i / n; y, z = f(u); [(v.append((k * wd(u) / 2, y, z + abs(k) * .16 * w)), uv.append((k * wd(u) / 2, y))) for k in (-1, 0, 1)]
    for i in range(n):
        for k in (0, 1): a = i * 3 + k; q.append((a, a + 1, a + 4, a + 3)); q.append((a + 3, a + 4, a + 1, a))
    b.add(v, q, [[uv[i] for i in f_] for f_ in q], mat, True, M)
def head(b, x, y, r, seed):
    """Cabbage: a tight ball and a wreath of loose leaves."""
    q = random.Random(seed); b.sphere((x, y, r * .72), r, 'kaalip', 9, 6)
    for k in range(6): a = k * 60 + q.uniform(-12, 12); leafy(b, T(x, y, .03, rz=a) @ T(0, r * .30, 0), r * q.uniform(1.75, 2.15), r * 1.5, 'kaalip' if k % 2 else 'kaaliu', q.uniform(.75, 1.0), q.uniform(.30, .45), 3)
def pu_kaali():
    """Four metres of cabbages in two rows; some are cut already."""
    s = small('pu_kaali'); q = random.Random(11); b = MB()
    for i in range(6):
        for j in (-1, 1):
            x, y = -1.7 + .68 * i + q.uniform(-.05, .05) + (.17 if j > 0 else -.17), j * .36 + q.uniform(-.04, .04)
            if (i, j) in ((1, 1), (4, -1), (5, 1)): b.tube([(x, y, -.05), (x + .01, y, .09)], [.035, .03], 'kaalip', 6); [leafy(b, T(x, y, .02, rz=a), .24, .16, 'kaaliu', .4, .4, 2) for a in (20, 200)]; continue
            head(b, x, y, q.uniform(.135, .185), i * 2 + j)
    s.put(b, 'kaalit', 'window', 'hay', [box(0, 0, .15, 1.9, .55, .15)], ghost=True, hp=14); return s
def pumpkin(b, x, y, r, seed, tilt=0):
    n, v, f, uv = 16, [], [], []; M = T(x, y, r * .62, rx=tilt, rz=seed * 47)
    for j in range(7):
        t = math.pi * j / 6
        for i in range(n): a = 6.2832 * i / n; k = r * (1 - .10 * (i % 2)) * math.sin(t) ** .85 if 0 < j < 6 else r * .05; v.append((k * math.cos(a), k * math.sin(a), r * .70 * -math.cos(t) * (1 - .16 * math.exp(-((t - math.pi) / .5) ** 2)))); uv.append((a * r, t * r))
    for j in range(6):
        for i in range(n): f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    b.add(v, f, [[(uv[k][0] + (6.2832 * r if m in (1, 2) and k % n == 0 else 0), uv[k][1]) for m, k in enumerate(g)] for g in f], 'kurpitsap', True, M); b.tube([(0, 0, r * .55), (.01, .02, r * .78), (.05, .03, r * .92)], [.03, .022, .02], 'kaaliu', 5, M=M)
def pu_kurpitsa():
    """Pumpkins that lie ripe between their withered leaves."""
    s = small('pu_kurpitsa'); q = random.Random(5); b = MB(); spots = [(-1.5, .2, .27), (-.75, -.45, .21), (-.1, .35, .32), (.75, -.15, .24), (1.35, .45, .20), (1.7, -.4, .28)]
    for i, (x, y, r) in enumerate(spots): pumpkin(b, x, y, r, i, (0, 14, 0, -18, 24, 0)[i])
    pts = [(-1.95, -.1, .03)] + [(-1.95 + .56 * i, .25 * math.sin(i * 1.7), .035) for i in range(1, 8)]; b.tube(pts, .012, 'kaaliu', 5)
    for i in range(13): x = -1.9 + .31 * i; y = q.uniform(-.75, .75); M = T(x, y, .02, rz=q.uniform(0, 360)); b.tube([(0, 0, 0), (.02, .02, .2)], .008, 'kaaliu', 4, M=M); leafy(b, M @ T(0, 0, .18), .34, .36, ('kaaliu', 'kaaliu', 'leavesp')[i % 3], .15, .35, 3)
    s.put(b, 'kurpitsat', 'window', 'hay', [box(0, 0, .2, 1.9, .6, .2)], ghost=True, hp=20); return s
def pu_papu():
    """Beans on crossed poles, as high as a man: hides whoever goes between the rows."""
    s = small('pu_papu', .75); q = random.Random(8); b = MB(); hedge(b, -1.86, 1.86, .40, 1.78, 'hornb', .085, .3, top=lambda x: 1.60 + .20 * math.sin(x * 2.6) + .10 * math.sin(x * 6.1), seed=21, z0=.06); s.put(b, 'pavut', 'fixed', 'hedge', [box(0, 0, .86, 1.84, .17, .86)])
    b = MB()
    for i in range(6): x = -1.75 + .7 * i; [b.tube([(x + sg * .05 + q.uniform(-.04, .04), sg * .42, -.1), (x - sg * .04, -sg * .13, 2.30 + q.uniform(-.1, .14))], [.017, .012], 'wood', 5) for sg in (-1, 1)]
    b.tube([(-1.95, 0, 1.96), (1.95, .02, 1.99)], .016, 'wood', 5); s.put(b, 'kepit', 'window', 'wood', [box(0, 0, 1.95, 1.9, .2, .3)], ghost=True, hp=60); return s
def pu_komposti():
    """Two bays of old boards with leaves and black earth, a fork stuck into them."""
    s = small('pu_komposti'); w, d, h = 1.55, 1.5, 1.05
    for i, x in enumerate((-w, 0, w)):
        b = MB(); [ybox(b, x - .05, x + .05, sy * (d / 2) - .05, sy * (d / 2) + .05, -.2, h + .06, 'wood') for sy in (-1, 1)]; [ybox(b, x - .02, x + .02, -d / 2 + .05, d / 2 - .05, .04 + .26 * k, .25 + .26 * k, 'planks') for k in range(4)]; s.put(b, f'v{i}', 'panel', 'wood', [box(x, 0, h / 2, .05, d / 2, h / 2)], hp=60)
    for i, x in enumerate((-w / 2, w / 2)):
        b = MB(); [ybox(b, x - w / 2 + .05, x + w / 2 - .05, d / 2 - .02, d / 2 + .02, .04 + .26 * k, .25 + .26 * k, 'planks') for k in range(4)]; [ybox(b, x - w / 2 + .05, x + w / 2 - .05, -d / 2 - .02, -d / 2 + .02, .04 + .26 * k, .25 + .26 * k, 'planks') for k in range(2 - i)]; s.put(b, f't{i}', 'panel', 'wood', [box(x, d / 2, h / 2, w / 2 - .05, .03, h / 2)], hp=50)
        b = MB(); g = lambda u, v, x=x, i=i: (.62 if i else .80) + .20 * math.cos((u - x) * 1.9) * math.cos(v * 1.9) - (.28 if i else .1) * max(0, -v / d); grid(b, x - w / 2 + .04, x + w / 2 - .04, -d / 2 + .03, d / 2 - .03, g, 'leavesp' if i else 'earth', 6, 6, skirt=0); s.put(b, f'k{i}', 'fixed', 'hay', [box(x, 0, .36, w / 2 - .06, d / 2 - .06, .36)])
    fork(s, 'talikko', -.7, .1, .78); return s
def fork(s, id, x, y, z, a=8, L=1.25):
    b = MB(); M = T(x, y, z, rz=30) @ T(rx=a); b.tube([(0, 0, .06), (0, 0, L)], .017, 'wood', 6, M=M); b.tube([(-.10, 0, .05), (.10, 0, .05)], .011, 'iron', 5, M=M); [b.tube([(k * .066, 0, .05), (k * .066, .015, -.22)], .007, 'iron', 4, M=M) for k in (-1.5, -.5, .5, 1.5)]; s.put(b, id, 'window', 'wood', [mbox(M, (0, 0, .5), (.1, .03, .6))], ghost=True, hp=8)
def tl_lantala():
    """Manure heap of the stables between boards, straw hanging out of it: soft, high enough to lie behind."""
    s = small('tl_lantala'); b = MB(); W_, D_ = 2.5, 1.7; hgt = lambda x, y: -.05 + 1.12 * max(0, 1 - (abs(x) / W_) ** 2.6 - max(0, (-y / D_)) ** 2.2) ** .8 * (1 + .09 * math.sin(x * 4.2 + y * 3) + .06 * math.sin(x * 9 - y * 7)); grid(b, -W_, W_, -D_, D_ - .12, hgt, 'lantap', 16, 11, skirt=-.1); q = random.Random(3)
    for k in range(26): x, y = q.uniform(-2.1, 2.1), q.uniform(-1.4, 1.3); z = max(0, hgt(x, y)); a = q.uniform(0, 6.28); b.tube([(x, y, z + .005), (x + .2 * math.cos(a), y + .2 * math.sin(a), max(0, hgt(x + .2 * math.cos(a), y + .2 * math.sin(a))) + .03)], .009, 'pstraw', 3)
    for x, y, r in ((-1.0, -.5, 0), (.9, -.1, 40), (.1, .7, 80)): pillow(b, -.55, .55, -.3, .3, 0, .12, M=T(x, y, hgt(x, y) - .03, rz=r, rx=-10 if y < 0 else 0), n=4, seed=int(r), mat='pstraw')
    s.put(b, 'kasa', 'fixed', 'hay', [box(0, .35, .40, 1.75, 1.15, .48), box(0, -.75, .22, 1.5, .55, .30)]); b = MB(); [ybox(b, x - .06, x + .06, D_ - .04, D_ + .08, -.3, 1.25, 'wood') for x in (-2.4, -.8, .8, 2.4)]; [ybox(b, -2.5 + .02 * (k % 2), 2.5 - .03 * (k % 3), D_ - .10, D_ - .05, .02 + .27 * k, .26 + .27 * k, 'planks') for k in range(4)]; s.put(b, 'laudat', 'panel', 'wood', [box(0, D_ - .05, .55, 2.5, .06, .55)], hp=90); fork(s, 'talikko', 1.3, -.2, hgt(1.3, -.2) + .1, 14); return s
def portrait(b, M, w, h, n=0):
    """Gilded frame with its picture; leans wherever it is put."""
    ybox(b, -w / 2, w / 2, -.012, .012, 0, h, 'palbrown', M, ch=0)
    for x0, x1, z0, z1 in ((-w / 2, w / 2, 0, .09), (-w / 2, w / 2, h - .09, h), (-w / 2, -w / 2 + .09, .09, h - .09), (w / 2 - .09, w / 2, .09, h - .09)): ybox(b, x0, x1, -.05, .015, z0, z1, 'giltpl', M, ch=.012)
    u, v = (n % 2) * 256, (n // 2 % 3) * 341; face(b, M, -w / 2 + .08, w / 2 - .08, .08, h - .08, SK, -.018, -1, (u + 3, v + 30, u + 253, v + 320), 9)
def tl_kuorma():
    """Flat wagon loaded with what the palace held dear: crates, rolled carpets, a statue in its box. The shafts point to +x, nobody came to pull it."""
    s = small('tl_kuorma'); b = MB(); [cartwheel(b, x, sy * .86, r) for x, r in ((-1.25, .50), (1.35, .42)) for sy in (-1, 1)]; [b.tube([(x, -.84, z), (x, .84, z)], .045, 'iron', 7) for x, z in ((-1.25, .50), (1.35, .42))]; [b.box((0, sy * .5, .78), (4.5, .1, .1), 'wood', grain=0) for sy in (-1, 1)]; [b.box((x, 0, .69), (.14, 1.5, .14), 'wood', grain=1) for x in (-1.25, 1.35)]; [b.box((-2.25 + (k + .5) * .375, 0, .855), (.36, 1.7, .04), 'planks', grain=1) for k in range(12)]
    [strut(b, (2.0, sy * .38, .66), (4.5, sy * .40, .10), .07, .07, 'wood') for sy in (-1, 1)]; s.put(b, 'vankkuri', 'panel', 'wood', [box(0, 0, .70, 2.25, .85, .18)] + [box(x, sy * .86, .42, .42, .05, .40) for x in (-1.25, 1.35) for sy in (-1, 1)], hp=150); z = .876
    crate(s, 'k0', -1.55, -.25, z, 1.15, .9, .85, 3, straw=True, open_=True, statue=1); crate(s, 'k1', 1.45, .30, z, 1.2, .8, .7, -4); crate(s, 'k2', 1.40, .28, z + .70, .9, .6, .5, 9)
    b = MB(); [b.tube([(-.85 + .03 * k, y, zz), (.80, y + .04, zz)], .135, m, 9) for k, (y, zz, m) in enumerate(((-.55, z + .135, 'runnerp'), (-.26, z + .135, 'silkplum'), (-.40, z + .37, 'runnerp')))]; s.put(b, 'matot', 'panel', 'cloth', [box(0, -.4, z + .24, .82, .30, .24)], hp=40)
    b = MB(); portrait(b, T(.1, .66, z, rx=-9), 1.3, 1.0, 0); portrait(b, T(-.25, .52, z, rx=-13), .8, .72, 1); s.put(b, 'taulut', 'panel', 'wood', [box(.05, .60, z + .48, .64, .10, .48)], hp=12); b = MB(); [b.tube([(x, -.92, .80), (x, -.72, z + 1.02), (x + .02, 0, z + 1.12), (x, .80, z + 1.0), (x, .92, .80)], .014, 'burlap', 5) for x in (-1.9, 1.0)]; return s
def tl_aarteet():
    """Things that still stand on the stones and wait to be loaded: crates, trunks, a golden chair, pictures against a box, something tall under a sheet."""
    s = small('tl_aarteet'); crate(s, 'k0', 0, 0, 0, 1.3, .9, .85, 4); crate(s, 'k1', 1.25, .25, 0, 1.0, .8, .7, -12, straw=True, open_=True); crate(s, 'k2', .05, .02, .85, .9, .65, .55, 16); dusted(s, 'pressu', -1.45, .2, 0, 1.0, .8, 1.75, 8, 3, .3); goldchair(s, 'tuoli', 1.0, -1.0, 0, 205); goldchair(s, 'tuoli2', -.6, -1.15, 0, 30, 'silkgreen', 80)
    b = MB(); portrait(b, T(.1, -.62, 0, rx=-14), 1.1, .95, 2); s.put(b, 'taulu', 'panel', 'wood', [mbox(T(.1, -.62, 0, rx=-14), (0, 0, .48), (.55, .05, .48))], hp=10); return s
def tl_laatikot_de(): return boxes_de('tl_laatikot_de')
if __name__ == '__main__': main('keittio', [tl_laatikot_de, pu_kaali, pu_kurpitsa, pu_papu, pu_komposti, tl_lantala, tl_kuorma, tl_aarteet])
