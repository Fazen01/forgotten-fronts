"""Things for the desert: lane walls, gate, stalls and carpets of the white village, the stones of the Roman town, breastworks and camp things on the plain. Run: FF_SUMMER=1 "$BLENDER" -b --factory-startup -P tools/blender/wadipiha.py -- ; python tools/blender/apart.py wadipiha_s"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wadi import *
from yard44 import cartwheel
def ONE(name, b, mat, boxes, hp=None, kind='panel', ghost=False): s = Set(name); s.put(b, 'a', kind, mat, boxes, hp=hp, ghost=ghost); return s
# ------------------------------------------------------------------ the village
def kuja(name, L=4.0, h=2.25, low=None, seed=0, mat=O, th=.36, step=2.0, core=CO, top=None, hp=110):
    """Lane wall, white on top of a clay foot, soft at the top. low: height at each end where it has fallen."""
    s = Set(name); n = max(1, round(L / step)); M = T(-L / 2, 0, 0); f = top or ((lambda x: h + .05 * nz(x * 1.3 + seed, 2)) if not low else (lambda x: low[0] + (low[1] - low[0]) * x / L + .15 * nz(x * 2.3, seed)))
    for i in range(n):
        a, e = L * i / n, L * (i + 1) / n; mpanel(s, f'w{i}', M, a, e, -.45, (lambda x: f(x) - .06) if not low else f, [], mat, mat, th, seed=seed + i * 3, mat='brick', hp=hp, ends=(i == 0, i == n - 1), core=core)
        if not low:
            b = MB(); q = th / 2 + .012; R = []; m = 4
            for k in range(m + 1): u = a + (e - a) * k / m; g = f(u); R.append([(u, -q, g - .12), (u, -q, g - .05), (u, -q * .62, g + .06), (u, 0, g + .095), (u, q * .62, g + .06), (u, q, g - .05), (u, q, g - .12)][::-1])
            b.loft(R, mat, True, True, M=M); s.put(b, f'c{i}', 'wall', 'brick', [mbox(M, ((a + e) / 2, 0, f((a + e) / 2)), ((e - a) / 2, th / 2, .08))], hp=40)
    return s
def kuja_a(): return kuja('kuja_a')
def kuja_b(): return kuja('kuja_b', 2.0, seed=4)
def kuja_c(): return kuja('kuja_c', 4.0, low=(2.0, .7), seed=9)
def savi_a(): return kuja('savi_a', 4.0, 1.05, seed=2, mat=CO, th=.4, hp=70)
def savi_b(): return kuja('savi_b', 2.0, 1.0, seed=6, mat=CO, th=.4, hp=70)
def savi_c(): return kuja('savi_c', 4.0, low=(1.0, .35), seed=5, mat=CO, th=.4, hp=70)
def portti():
    """Gate across the lane: a round arch, stepped points on top."""
    s = Set('kujaportti'); W, H, th, ow, oh = 6.0, 4.3, .8, 3.0, 3.5; M = T(-W / 2, 0, 0); f = lambda x: H + (.45 if abs(x - W / 2) < 1.0 else 0); hole = [((W - ow) / 2, (W + ow) / 2, -.5, oh)]
    for i, (a, e) in enumerate(((0, 1.5), (1.5, 2.0), (2.0, 4.0), (4.0, 4.5), (4.5, W))): mpanel(s, f'w{i}', M, a, e, -.45, H + (.45 if i == 2 else 0), hole, O, O, th, seed=i * 3, mat='brick', hp=260, ends=(i == 0, i == 4), core=CO)
    archtop(s, 'a', M, W / 2, ow, oh, 1.35, th, O, O); b = MB(); [border(b, M @ (I4 if k == 0 else T(W, 0, 0, rz=180)), W / 2, ow, 0, oh, -th / 2, .16, arch=1.35) for k in (0, 1)]; s.put(b, 'b', 'window', 'wood', [mbox(M, (W / 2, 0, 2), (ow / 2 + .1, th / 2 + .03, 2))], ghost=True, hp=40)
    horns(s, 'h', [(x, 0) for x in (-W / 2 + .3, -W / 2 + 1.15, W / 2 - 1.15, W / 2 - .3)], H - .04, .55, .42); horns(s, 'g', [(x, 0) for x in (-.72, 0, .72)], H + .41, .55, .42)
    for sg in (-1, 1): b = MB(); b.box((sg * (W / 2 - .75), -.62, .2), (1.4, .5, .62), O, ch=.05, grain=0); s.put(b, f'p{sg}', 'fixed', 'brick', [box(sg * (W / 2 - .75), -.62, .2, .7, .25, .31)])
    return s
def varjo(name, k, w=4.8, L=3.4, h=3.05):
    """Striped cloth over the lane on four poles."""
    s = Set(name); r = BA[k]; n, m = 8, 6; R = lambda u, v: ((r[0] + (r[2] - r[0]) * u) / 1024, 1 - (r[1] + (r[3] - r[1]) * v) / 1024); f = lambda u, v: h - .42 * math.sin(math.pi * u) * (.55 + .45 * math.sin(math.pi * v)) - .10 * math.sin(math.pi * v) + .03 * math.sin(u * 19 + v * 5)
    for q in range(4):  # four strips, so that a hole is not the whole cloth
        b = MB(); a0 = q * n // 4; v = []; uv = []
        for i in range(a0, a0 + n // 4 + 1): [(v.append((-w / 2 + w * i / n, -L / 2 + L * j / m, f(i / n, j / m))), uv.append(R(i / n, j / m))) for j in range(m + 1)]
        F = [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n // 4) for j in range(m)]; b.add(v, F, [[uv[p] for p in g] for g in F], 'basar', True); b.add([(x, y, z - .012) for x, y, z in v], [g[::-1] for g in F], [[uv[p] for p in g[::-1]] for g in F], 'basar', True)
        x = -w / 2 + w * (q + .5) / 4; s.put(b, f'c{q}', 'window', 'canvas', [box(x, 0, f((q + .5) / 4, .5), w / 8, L / 2, .06)], ghost=True, hp=9)
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): b = MB(); b.tube([(sx * (w / 2 + .05), sy * (L / 2 + .02), -.4), (sx * (w / 2), sy * L / 2, h + .12)], [.055, .045], 'palmw', 7); b.tube([(sx * w / 2, sy * L / 2, h), (sx * (w / 2 + .62), sy * (L / 2 + .1), .0)], .009, 'olki', 4); s.put(b, f'p{i}', 'beam', 'wood', [box(sx * w / 2, sy * L / 2, h / 2, .055, .055, h / 2)], hp=60)
    return s
def varjo_a(): return varjo('varjo_a', 'red')
def varjo_b(): return varjo('varjo_b', 'blue')
def koju():
    """Market stall with fruit and spices under a blue awning."""
    s = Set('koju'); b = MB(); b.box((0, 0, .72), (2.3, .95, .06), 'palmw', ch=.01); [b.box((sx * .95, sy * .36, .34), (.08, .08, .7), 'palmw', ch=0) for sx in (-1, 1) for sy in (-1, 1)]; b.box((0, 0, .24), (2.0, .7, .04), 'palmw', ch=0); [kori(b, -.85 + i * .57, -.16, .75, .25, .2, k) for i, k in enumerate(('orangef', 's0', 's2', 'orangef'))]; [kori(b, -.6 + i * .6, .28, .75, .2, .18, k) for i, k in enumerate(('s1', 's3', 's0'))]; [pot(b, -.7 + i * .5, .02, .26, .16, .4, ('quarry', 'enamel', 'quarry')[i]) for i in range(3)]; s.put(b, 't', 'panel', 'wood', [box(0, 0, .4, 1.15, .47, .4), box(0, 0, .85, 1.1, .45, .1)], hp=30)
    awn(s, 'aw', T(0, .75, 0), 2.7, 2.65, 1.75, .45, 'blue'); b = MB(); [b.tube([(sx * 1.31, .73, -.2), (sx * 1.31, .73, 2.68)], .038, 'palmw', 6) for sx in (-1, 1)]; b.tube([(-1.35, .73, 2.62), (1.35, .73, 2.62)], .026, 'palmw', 6); s.put(b, 'po', 'window', 'wood', [box(sx * 1.31, .73, 1.3, .04, .04, 1.3) for sx in (-1, 1)], hp=26); b = MB(); [kori(b, x, y, 0, .3, .36, k) for x, y, k in ((-1.5, -.7, 's3'), (1.55, -.55, 'orangef'))]; s.put(b, 'ko', 'panel', 'wood', [box(x, y, .2, .28, .28, .2) for x, y in ((-1.5, -.7), (1.55, -.55))], hp=9); return s
def mattonaru():
    """Carpets hung out on a line."""
    s = Set('mattonaru'); b = MB(); [(b.tube([(sx * 2.2, 0, -.4), (sx * 2.15, 0, 2.3)], .05, 'palmw', 7), b.tube([(sx * 2.15, 0, 2.2), (sx * 2.9, 0, 0)], .009, 'olki', 4)) for sx in (-1, 1)]; b.tube([(-2.16, 0, 2.2), (0, 0, 2.1), (2.16, 0, 2.2)], .012, 'olki', 5); s.put(b, 'p', 'beam', 'wood', [box(sx * 2.17, 0, 1.15, .05, .05, 1.15) for sx in (-1, 1)], hp=50)
    for i, (x, w, k, dy) in enumerate(((-1.42, 1.15, 'kilim', .0), (-.1, 1.2, 'kilim2', .03), (1.3, 1.25, 'red', -.02))): b = MB(); [ba(b, k, (0, -.03, 0), w, 1.7, T(x, dy, 1.27, rx=-2 if r else 2) @ T(rz=r)) for r in (0, 180)]; b.box((x, 0, 2.12), (w, .07, .03), 'cloth', ch=0); s.put(b, f'm{i}', 'window', 'canvas', [box(x, 0, 1.27, w / 2, .04, .85)], ghost=True, hp=8)
    return s
def wadikaivo():
    """Well with a wooden frame, a wheel, a rope and a leather bag."""
    b = MB(); b.lathe([(1.0, -.4), (1.0, .62), (.95, .74), (.72, .74), (.68, .62), (.68, .02), (0, .02)], 'limew', 18); b.lathe([(.67, .3), (0, .3)][::-1], 'dark', 14); [(b.tube([(sx * .92, 0, .5), (sx * .84, 0, 2.35)], .06, 'palmw', 7), b.tube([(sx * .9, .02, .7), (sx * .3, .02, 2.3)], .03, 'palmw', 5)) for sx in (-1, 1)]; b.tube([(-1.05, 0, 2.3), (1.05, 0, 2.3)], .065, 'palmw', 7); b.lathe([(.05, -.05), (.2, -.05), (.17, 0), (.2, .05), (.05, .05)], 'palmw', 14, T(0, 0, 2.02) @ T(ry=90)); b.tube([(0, -.19, 2.02), (0, -.19, 1.0)], .012, 'olki', 5); b.tube([(0, .19, 2.02), (.2, .8, .9), (.5, 1.25, .1)], .012, 'olki', 5); b.lathe([(0, 0), (.14, .02), (.19, .2), (.16, .34), (.13, .34)], 'brown', 9, T(0, -.19, .68)); return ONE('wadikaivo', b, 'rock', [box(0, 0, .37, .72, .72, .37)] + [box(sx * .88, 0, 1.4, .06, .06, .95) for sx in (-1, 1)] + [box(0, 0, 2.3, 1.0, .06, .06)], kind='fixed')
def wadiruukut():
    b = MB(); L = ((0, 0, .34, .88, 'quarry'), (.62, .18, .26, .66, 'quarry'), (.28, -.5, .22, .56, 'enamel'), (-.52, -.32, .2, .5, 'quarry')); [pot(b, x, y, 0, r, h, m) for x, y, r, h, m in L]; pot(b, 0, 0, 0, .2, .5, 'quarry', T(-.7, .5, .15, ry=82, rz=30)); return ONE('wadiruukut', b, 'glass', [box(x, y, h / 2, r * .8, r * .8, h / 2) for x, y, r, h, _ in L], hp=10)
def penkka(): 
    s = Set('penkka'); divan(s, 'd', -1.3, 1.3, -.32, .32, 0, 3); s.recs[-1]['inner'] = False; return s
def tabuna():
    """Clay oven for flat bread, soot round its mouth, a basket and loaves."""
    b = MB(); b.lathe([(.72, -.1), (.70, .2), (.60, .52), (.40, .74), (.27, .80), (.25, .74), (.3, .5), (0, .3)], 'adobew', 16); b.lathe([(.30, .775), (.262, .81), (.24, .74)], 'char', 14); b.box((0, -.68, .16), (.34, .12, .3), 'char', ch=0); kori(b, .95, -.2, 0, .27, .16, None); [b.lathe([(0, .02), (.13, .02), (.15, .045), (.1, .07), (0, .075)], 'limefloor', 10, T(.95 + dx, -.2 + dy, .12 + k * .04)) for k, (dx, dy) in enumerate(((0, 0), (.05, .06), (-.05, .03)))]; return ONE('tabuna', b, 'brick', [box(0, 0, .4, .55, .55, .4)], kind='fixed')
def aasikarry():
    """Two-wheeled cart, standing on its shafts, with sacks and dates."""
    b = MB(); [cartwheel(b, .3, sy * .74, .56) for sy in (-1, 1)]; M = T(.3, 0, .56, ry=6) @ T(-.3, 0, -.56); b.tube([(.3, -.72, .56), (.3, .72, .56)], .04, 'iron', 7); b.box((.2, 0, .74), (2.0, 1.15, .05), 'palmw', ch=0, M=M); [b.box((.2, sy * .57, .92), (2.0, .04, .3), 'bluewood', ch=.006, M=M) for sy in (-1, 1)]; b.box((1.2, 0, .92), (.04, 1.15, .3), 'bluewood', ch=.006, M=M); [b.tube([(-.5, sy * .5, .68), (-2.35, sy * .42, .66)], .038, 'palmw', 7, M=M) for sy in (-1, 1)]; [sack(b, x, y, .77, i, .6, .22, M=M) for i, (x, y) in enumerate(((.85, .25), (.85, -.28), (.35, .22)))]; kori(b, .25, -.28, .77, .25, .3, 's3', M); return ONE('aasikarry', b, 'wood', [mbox(M, (.2, 0, .8), (1.0, .58, .25)), box(.3, 0, .5, .5, .76, .5)], hp=60)
# ------------------------------------------------------------------ the Roman town
RO, OP = 'roman', 'opusw'
def shaft(b, z0, z1, r0, r1, M, mat=RO, flutes=18, rings=3, caps=False):
    """Fluted drum, a little slimmer towards the top."""
    R = [[((r0 + (r1 - r0) * j / rings) * (1 if k % 2 == 0 else .925) * math.cos(k * math.pi / flutes), (r0 + (r1 - r0) * j / rings) * (1 if k % 2 == 0 else .925) * math.sin(k * math.pi / flutes), z0 + (z1 - z0) * j / rings) for k in range(2 * flutes)] for j in range(rings + 1)]; b.loft(R, mat, True, caps, M=M)
def capital(b, z, r, M, h=.62, mat=RO):
    """Two rows of acanthus leaves, four curls, a square slab."""
    b.lathe([(r * .98, z - .05), (r * 1.05, z - .02), (r * .92, z + .02), (r * .95, z + h * .55), (r * 1.25, z + h * .84)], mat, 14, M)
    for row, (n, zz, L, o) in enumerate(((8, z + .02, h * .46, 0), (8, z + .06, h * .76, .39))):
        for k in range(n): N = M @ T(rz=math.degrees(k / n * 6.2832 + o)); w = r * .36; P = [(r * .95, zz), (r * 1.0, zz + L * .55), (r * 1.16, zz + L * .92), (r * 1.33, zz + L * .84)]; [b.add([(P[i][0], -w * f0, P[i][1]), (P[i][0], w * f0, P[i][1]), (P[i + 1][0], w * f1, P[i + 1][1]), (P[i + 1][0], -w * f1, P[i + 1][1])], [(0, 1, 2, 3)], [[(-w, i * .2), (w, i * .2), (w, i * .2 + .2), (-w, i * .2 + .2)]], mat, True, N) for i, (f0, f1) in enumerate(((.8, 1), (1, .85), (.85, .4)))]
    [b.sphere((r * 1.28 * sx, r * 1.28 * sy, z + h * .78), r * .22, mat, 7, 5, M) for sx in (-1, 1) for sy in (-1, 1)]; b.box((0, 0, z + h * .93), (r * 2.95, r * 2.95, h * .16), mat, ch=.02, grain=0, M=M)
def column(s, id, x, y, H=5.4, r=.36, z=0, full=True, hp=320):
    M = T(x, y, z); b = MB(); b.box((0, 0, .10), (r * 2.9, r * 2.9, .34), RO, ch=.02, grain=0, M=M); b.lathe([(r * 1.42, .26), (r * 1.46, .33), (r * 1.36, .40), (r * 1.16, .43), (r * 1.14, .49), (r * 1.24, .53), (r * 1.20, .60), (r * 1.02, .63)], RO, 20, M); zt = H - .62 if full else H; cuts = [.6] + [.6 + (zt - .6) * k / (3 if full else 2) for k in range(1, 4 if full else 3)]; rad_ = lambda q: r * (1 - .14 * (q - .6) / 5); shaft(b, cuts[0], cuts[1], r, rad_(cuts[1]), M, rings=1); s.put(b, id + 'a', 'fixed', 'rock', [mbox(M, (0, 0, .3), (r * 1.4, r * 1.4, .32)), mbox(M, (0, 0, (.6 + cuts[1]) / 2), (r * .88, r * .88, (cuts[1] - .6) / 2))])
    for k in range(1, len(cuts) - 1): b = MB(); shaft(b, cuts[k] + .008, cuts[k + 1], rad_(cuts[k]), rad_(cuts[k + 1]), M, rings=1, caps=True); s.put(b, f'{id}s{k}', 'beam', 'rock', [mbox(M, (0, 0, (cuts[k] + cuts[k + 1]) / 2), (r * .84, r * .84, (cuts[k + 1] - cuts[k]) / 2))], hp=hp)
    if full: b = MB(); capital(b, zt, rad_(zt), M); s.put(b, id + 'k', 'beam', 'rock', [mbox(M, (0, 0, zt + .32), (r * 1.3, r * 1.3, .32))], hp=hp)
    else: b = MB(); [rock(b, (x + .12 * math.cos(a), y + .12 * math.sin(a), z + H), r * .62, 7 + k, (1, 1, .45), RO, 7, 4) for k, a in enumerate((.4, 2.6, 4.4))]; s.put(b, id + 't', 'beam', 'rock', [mbox(M, (0, 0, H + .05), (r * .7, r * .7, .1))], hp=hp)
def beam_(s, id, x0, x1, y, z, hp=300):
    """Stone beam from column to column, with a cornice above."""
    b = MB(); L = x1 - x0; xm = (x0 + x1) / 2; [b.box((xm, y, z + zz), (L, d, h), RO, ch=.012, grain=0) for zz, d, h in ((.11, .62, .22), (.32, .66, .20), (.445, .78, .07), (.62, .60, .28), (.80, .86, .09), (.90, 1.06, .12))]; n = round(L / .3); [b.box((x0 + L * (i + .5) / n, y + sg * .36, z + .73), (.13, .16, .09), RO, ch=0) for i in range(n) for sg in (-1, 1)]; s.put(b, id, 'beam', 'rock', [box(xm, y, z + .48, L / 2, .36, .48)], hp=hp)
def pylvas(): s = Set('romapylvas'); column(s, 'c', 0, 0); return s
def tynka(): s = Set('tynka'); column(s, 'c', 0, 0, 2.1, full=False); return s
def pylvasrivi():
    """Four columns of the hall that stood round the square; three still carry their beam."""
    s = Set('pylvasrivi'); X = [-4.8, -1.6, 1.6, 4.8]; [column(s, f'c{i}', x, 0) for i, x in enumerate(X[:3])]; column(s, 'c3', X[3], 0, 3.1, full=False); beam_(s, 'b0', X[0] - .5, X[1], 0, 5.4); beam_(s, 'b1', X[1], X[2] + .3, 0, 5.4); b = MB(); M = T(0, 0, 0); [b.box((x, 0, -.12), (3.4, 1.35, .4), RO, ch=.02, grain=0) for x in (-4.6, -1.3, 2.0, 5.1)]; s.put(b, 'st', 'fixed', 'rock', [box(.2, 0, -.12, 6.6, .67, .2)]); return s
def rummut():
    """A column as it fell: drums in a row, the capital upside down."""
    b = MB(); B = []; 
    for i, (x, y, L, rz) in enumerate(((-1.7, .1, 1.5, 4), (-.05, -.05, 1.4, -7), (1.6, .2, 1.3, 11))): M = T(x, y, .33, rz=rz) @ T(ry=90) @ T(0, 0, -L / 2); shaft(b, 0, L, .36 - i * .015, .35 - i * .015, M, rings=1, caps=True); B.append(mbox(M, (0, 0, L / 2), (.31, .31, L / 2)))
    capital(b, 0, .31, T(2.85, -.35, .62, rx=162, rz=30)); B.append(box(2.85, -.35, .32, .38, .38, .32)); return ONE('rummut', b, 'rock', B, kind='fixed')
def kivet():
    """Blocks from a fallen wall: something to lie behind."""
    b = MB(); q = random.Random(5); B = []
    for i, (x, y, z, w, d, h, rz, ry) in enumerate(((-1.1, 0, .25, 1.15, .62, .55, 8, 0), (.15, .12, .25, 1.0, .66, .55, -5, 0), (1.25, -.1, .22, .9, .6, .5, 20, 0), (-.5, .05, .79, 1.05, .6, .52, -9, 3), (.62, 0, .77, .9, .58, .5, 14, -4), (-1.75, -.7, .2, .7, .55, .45, 40, 12), (1.0, .85, .18, .8, .5, .42, -30, -10), (-.1, 0, 1.24, .8, .5, .42, 24, 5))): b.box((x, y, z), (w, d, h), RO, (0, ry, rz), ch=.03, grain=0); B.append(mbox(T(x, y, z, rz=rz), (0, 0, 0), (w / 2, d / 2, h / 2)))
    return ONE('kivet', b, 'rock', B, kind='fixed')
def ruina(name, f, L=4.0, holes=(), seed=0, step=2.0, rend=O):
    """Wall of small stones and brick courses, broken at the top; a little painted plaster is left inside."""
    s = Set(name); M = T(-L / 2, 0, 0); n = max(1, round(L / step))
    for i in range(n): a, e = L * i / n, L * (i + 1) / n; mpanel(s, f'w{i}', M, a, e, -.4, f, holes, OP, 'opusred', .55, seed=seed + i * 3, mat='rock', hp=300, ends=(i == 0, i == n - 1), core=OP)
    return s
def ruina_a(): return ruina('ruina_a', lambda x: 2.75 + .32 * nz(x * 1.9, 1) - .25 * (x > 3.3))
def ruina_b(): return ruina('ruina_b', lambda x: 1.7 - .3 * x + .22 * nz(x * 2.6, 4), seed=5)
def ruina_c():
    s = ruina('ruina_c', lambda x: 3.1 + .25 * nz(x * 2.1, 7), holes=[(1.3, 2.7, -.5, 2.35)], seed=9); b = MB(); b.box((0, 0, 2.5), (2.1, .62, .32), RO, ch=.02, grain=0); [b.box((sg * .76, 0, 1.15), (.24, .64, 2.4), RO, ch=.015, grain=0) for sg in (-1, 1)]; b.box((0, 0, -.06), (1.6, .66, .2), RO, ch=.02, grain=0); s.put(b, 'k', 'beam', 'rock', [box(0, 0, 2.5, 1.05, .3, .16)] + [box(sg * .76, 0, 1.15, .1, .3, 1.2) for sg in (-1, 1)], hp=360); return s
def ruina_d(): return ruina('ruina_d', lambda x: 3.3 + .4 * nz(x * 2.4, 3), 2.0, seed=12)
def mosaiikki():
    b = MB(); quad(b, [(-2.2, -2.2, .045), (2.2, -2.2, .045), (2.2, 2.2, .045), (-2.2, 2.2, .045)], 'mosaikk', None, [(0, 0), (1, 0), (1, 1), (0, 1)], 1.2); [b.box((*c, -.03), (*d, .16), RO, ch=.012, grain=0) for c, d in (((0, -2.32), (4.9, .25)), ((0, 2.32), (4.9, .25)), ((-2.32, 0), (.25, 4.4)), ((2.32, 0), (.25, 4.4)))]; return ONE('mosaiikki', b, 'rock', [box(0, 0, -.02, 2.44, 2.44, .065)], kind='fixed')
def kaari():
    """Triumphal arch at the western end of the square: one gate, half columns on either side, the attic half gone."""
    s = Set('kaari'); W, D, ow, oh, H = 7.4, 2.0, 3.1, 5.0, 5.7; sg2 = (-1, 1)
    for sg in sg2:
        x = sg * (ow / 2 + (W - ow) / 4); w = (W - ow) / 2; b = MB(); b.box((x, 0, .45), (w + .16, D + .3, 1.2), RO, ch=.03, grain=0); b.box((x, 0, 1.12), (w + .28, D + .42, .16), RO, ch=.04, grain=0); s.put(b, f'f{sg}', 'fixed', 'rock', [box(x, 0, .5, w / 2 + .06, D / 2 + .12, .7)])
        for k, (z0, z1) in enumerate(((1.2, 3.4), (3.4, H))):
            b = MB(); b.box((x, 0, (z0 + z1) / 2), (w, D, z1 - z0), RO, ch=.012, grain=0); [b.box((x, 0, z), (w + .015, D + .015, .025), 'opusd', ch=0) for z in np.arange(z0 + .02, z1, .55)]
            if k == 0: [b.box((x, sy * (D / 2 + .01), 2.45), (w * .42, .05, 1.35), 'opusd', ch=0, grain=0) for sy in sg2]
            s.put(b, f'p{sg}{k}', 'wall', 'rock', [box(x, 0, (z0 + z1) / 2, w / 2, D / 2, (z1 - z0) / 2)], hp=1500)
        for sy in sg2: b = MB(); [(lambda M: (b.lathe([(.30, 0), (.32, .08), (.26, .16), (.23, .2)], RO, 12, M), shaft(b, .2, 3.72, .225, .195, M, flutes=10, rings=1), capital(b, 3.72, .195, M, .46)))(T(sg * xx, sy * (D / 2 + .14), 1.2)) for xx in (ow / 2 + .38, W / 2 - .38)]; s.put(b, f'c{sg}{sy}', 'beam', 'rock', [box(sg * xx, sy * (D / 2 + .16), 3.3, .2, .2, 2.1) for xx in (ow / 2 + .38, W / 2 - .38)], hp=420)
    M = T(0, 0, 0); archtop(s, 'a', M, 0, ow, H, 0.9 + .65, D, RO, RO, kind='beam'); b = MB(); W_, r = ow / 2, 1.55; [b.box((math.sin(t) * (r + .17), sy * (D / 2 + .03), H - r + math.cos(t) * (r + .17)), (.42, .14, .36), RO, (0, math.degrees(t), 0), ch=.015, grain=0) for t in np.linspace(-1.42, 1.42, 11) for sy in sg2]; s.put(b, 'v', 'window', 'rock', [box(0, 0, H - .3, W_, D / 2 + .08, .5)], ghost=True, hp=600); b = MB(); [b.box((0, 0, z), (W + o, D + o + .35, h), RO, ch=.02, grain=0) for z, h, o in ((5.82, .24, .10), (6.05, .22, .16), (6.24, .18, .46))]; s.put(b, 'e', 'beam', 'rock', [box(0, 0, 6.02, W / 2 + .1, D / 2 + .25, .32)], hp=1500)
    for i, (a, e, h) in enumerate(((-3.5, -1.6, 1.5), (-1.6, .4, 1.42), (.4, 1.7, .8), (1.7, 3.0, .42))): b = MB(); b.box(((a + e) / 2, 0, 6.33 + h / 2), (e - a - .015, D - .1, h), RO, (0, 0, .6 * (i - 1)), ch=.03, grain=0); i < 2 and [b.box(((a + e) / 2, sy * (D / 2 - .04), 6.33 + h * .5), (e - a - .3, .03, h * .55), 'opusd', ch=0, grain=0) for sy in sg2]; s.put(b, f't{i}', 'beam', 'rock', [box((a + e) / 2, 0, 6.33 + h / 2, (e - a) / 2, D / 2 - .05, h / 2)], hp=500)
    return s
def temppeli():
    """Temple on its podium: broad steps, four columns with the corner of a gable, behind them the walls of the inner room, open to the sky."""
    s = Set('temppeli'); s.sky = .66; W, D, F = 8.6, 10.4, 1.3; b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2 + 1.0, D / 2, F, RO, out=.10, deep=.6, ledge=.10)]; quad(b, [(-W / 2, -D / 2 + 1.0, F + .004), (W / 2, -D / 2 + 1.0, F + .004), (W / 2, D / 2, F + .004), (-W / 2, D / 2, F + .004)], 'forumfl', cell=.9); n = 5
    for i in range(n): z = F * (n - i) / (n + 1); y = -D / 2 + 1.0 - (i + 1) * .36; b.box((0, y + .18, z / 2 - .15), (W - 1.4, .37, z + .3), RO, ch=.012, grain=0); B.append(box(0, y + .18, z / 2 - .1, W / 2 - .7, .19, z / 2 + .1))
    for sg in (-1, 1): b.box((sg * (W / 2 - .35), -D / 2 + .1, .35), (.7, 1.9, 1.3), RO, ch=.03, grain=0); B.append(box(sg * (W / 2 - .35), -D / 2 + .1, .35, .35, .95, .65))
    s.put(b, 'base', 'fixed', 'rock', B); X = [-3.6, -1.2, 1.2, 3.6]; Y = -D / 2 + 1.75; [column(s, f'c{i}', x, Y, 5.2, .34, F) for i, x in enumerate(X[:3])]; column(s, 'c3', X[3], Y, 2.4, .34, F, False); beam_(s, 'b0', -4.1, X[1], Y, F + 5.2); beam_(s, 'b1', X[1], X[2] + .35, Y, F + 5.2)
    b = MB(); z = F + 6.18; P = [(-4.1, z), (.7, z), (.35, z + 1.05), (-.2, z + 1.5), (-1.0, z + 1.18)]; h = .26; v = [(x, Y + sg * h, zz) for sg in (-1, 1) for x, zz in P]; m = len(P); b.add(v, [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, m + i, m + (i + 1) % m, (i + 1) % m) for i in range(m)], [[P[i] for i in range(m)], [P[i] for i in range(m - 1, -1, -1)]] + [[(0, 0), (.5, 0), (.5, 1), (0, 1)]] * m, RO); b.box((-2.55, Y, z + .66), (3.5, .78, .16), RO, (0, -20.9, 0), ch=.02, grain=0); s.put(b, 'g', 'beam', 'rock', [box(-1.9, Y, z + .35, 2.1, .26, .35), box(-.4, Y, z + 1.0, .8, .26, .35)], hp=420)
    y0 = -.4; K = dict(step=2.0, levels=1, corner=(0, 0), trim=None, frames=False, make=mpanel, mat='rock', core=OP, hp=340); t = .55; top = lambda x: F + 3.4 + .35 * nz(x * 1.8, 2)
    wall(s, 'n', T(W / 2 - .5, D / 2 - .5, 0, rz=180), W - 1.0, F, F + 3.5, [], [(2.0, 1.3, 2.3)], OP, 'opusred', t, top=top, seed=3, **K); wall(s, 'o', T(-W / 2 + .75, D / 2 - .75, 0, rz=-90), D / 2 - .4, F, F + 3.5, [], [], OP, 'opusred', t, top=lambda x: F + 3.5 - .45 * x + .3 * nz(x * 2, 5), seed=4, **K); wall(s, 'e', T(W / 2 - .75, y0, 0, rz=90), D / 2 - .4, F, F + 3.5, [], [], OP, 'opusred', t, top=lambda x: F + 1.0 + .62 * x + .3 * nz(x * 2, 8), seed=5, **K)
    b = MB(); b.box((-.6, D / 2 - 1.45, F + .45), (1.3, .95, .9), RO, ch=.03, grain=0); b.box((-.6, D / 2 - 1.45, F + .94), (1.45, 1.1, .12), RO, ch=.03, grain=0); fig = [(.34, 0), (.36, .3), (.30, .9), (.27, 1.25), (.33, 1.55), (.30, 1.75), (.13, 1.86), (.10, 1.95), (0, 1.97)]; R = [[(r * (1 + .10 * math.sin(k / 18 * 6.2832 * 6 + z * 1.5) * (1 if z < 1.3 else .3)) * math.cos(k / 18 * 6.2832) * 1.08, r * (1 + .10 * math.sin(k / 18 * 6.2832 * 6 + z * 1.5) * (1 if z < 1.3 else .3)) * math.sin(k / 18 * 6.2832) * .72, z) for k in range(18)] for r, z in fig[:-1]]; b.loft(R, RO, True, True, M=T(-.6, D / 2 - 1.45, F + 1.0)); [b.tube([(-.6 + sg * .30, D / 2 - 1.47, F + 2.52), (-.6 + sg * .40, D / 2 - 1.55, F + 2.1), (-.6 + sg * .2, D / 2 - 1.82, F + 1.98)], [.10, .085, .06], RO, 7) for sg in (-1,)]; s.put(b, 'pa', 'fixed', 'rock', [box(-.6, D / 2 - 1.45, F + .5, .7, .5, .5), box(-.6, D / 2 - 1.45, F + 1.9, .3, .22, .9)]); s.mark('door', 0, -D / 2 - 2.2, 0); return s
def teatteri():
    """Five half rings of stone seats round a paved floor."""
    b = MB(); B = []; n = 16
    for i in range(5):
        r0, r1, z = 4.2 + i * .8, 5.0 + i * .8, .36 * (i + 1)
        for k in range(n):
            a, e = math.pi * k / n, math.pi * (k + 1) / n
            if (i == 4 and k in (2, 3, 9)) or (i == 3 and k == 3): continue
            p = lambda r, t, zz: (r * math.cos(t), r * math.sin(t), zz); quad(b, [p(r0, a, z), p(r1, a, z), p(r1, e, z), p(r0, e, z)], RO, cell=.8); quad(b, [p(r0, e, z - .36 if i else -.3), p(r0, a, z - .36 if i else -.3), p(r0, a, z), p(r0, e, z)], RO, cell=.8); m = (a + e) / 2; rm = (r0 + r1) / 2; B.append(mbox(T(rm * math.cos(m), rm * math.sin(m), 0, rz=math.degrees(m)), (0, 0, z / 2 - .1), ((r1 - r0) / 2, rm * math.pi / n / 2 + .05, z / 2 + .1)))
            if i == 4 or (i == 3 and k in (2, 3, 9)): quad(b, [p(r1, a, -.4), p(r1, e, -.4), p(r1, e, z), p(r1, a, z)], OP, cell=.8)
            if i == 4 and (k in (1, 4, 8, 10) ): t = e if k in (1, 8) else a; f = [p(r0, t, z - .36), p(r1, t, -.4), p(r1, t, z), p(r0, t, z)]; quad(b, f if k in (1, 8) else f[::-1], OP, cell=.8); 
    for k, sg in ((0, 1), (n, -1)):
        t = math.pi * k / n; x = lambda r: r * math.cos(t)
        for i in range(5): r0, r1, z = 4.2 + i * .8, 5.0 + i * .8, .36 * (i + 1); f = [(x(r0), 0, -.3), (x(r1), 0, -.3), (x(r1), 0, z), (x(r0), 0, z)]; quad(b, f if sg > 0 else f[::-1], RO, cell=.8)
    s = Set('teatteri'); s.put(b, 'a', 'fixed', 'rock', B); return s
# ------------------------------------------------------------------ the plain and the camps
def sangar():
    """Breastwork of loose stones: a ring one lies behind, open at the back."""
    b = MB(); q = random.Random(3); B = []; r = 1.75
    for lay, (z, n, k) in enumerate(((.14, 15, .30), (.42, 14, .26), (.68, 12, .22))):
        for i in range(n): a = math.radians(-160 + 140 * (i + .5 * (lay % 2)) / (n - 1)) if False else math.radians(-190 + 200 * (i + .3 * (lay % 2)) / (n - 1)); rr = r + q.uniform(-.09, .09); rock(b, (math.cos(a) * rr, math.sin(a) * rr, z), k * q.uniform(.85, 1.2), lay * 40 + i, (1.05, .95, .72), 'desertrock', 7, 4)
    for i in range(6): a = math.radians(-190 + 200 * (i + .5) / 6); B.append(mbox(T(math.cos(a) * r, math.sin(a) * r, 0, rz=math.degrees(a)), (0, 0, .38), (.24, .56, .42)))
    return ONE('sangar', b, 'rock', B, kind='fixed')
def kiviaita(name, L=4.0, h=.85, seed=0, low=None):
    """Dry wall of field stones."""
    f = lambda x: (h if not low else low[0] + (low[1] - low[0]) * (x / L + .5)) + .07 * nz(x * 2.1 + seed, 3); b = MB(); R = []; n = 8; t = .30
    for i in range(n + 1): x = -L / 2 + L * i / n; g = f(x); w = .04 * nz(x * 1.7, seed); R.append([(x, -t - .06 + w, -.4), (x, -t + w, g * .5), (x, -t * .72 + w, g - .03), (x, t * .72 + w, g), (x, t + w, g * .5), (x, t + .06 + w, -.4)][::-1])
    b.loft(R, 'drystone', True, True); q = random.Random(seed); [rock(b, (x := -L / 2 + L * (i + q.random()) / 9, q.uniform(-.12, .12), f(x) + .03), q.uniform(.13, .22), seed + i, (1.2, .9, .6), 'desertrock', 7, 4) for i in range(9)]; return ONE(name, b, 'rock', [box(-L / 2 + L * (i + .5) / 2, 0, f(-L / 2 + L * (i + .5) / 2) / 2 - .1, L / 4, t, f(-L / 2 + L * (i + .5) / 2) / 2 + .13) for i in range(2)], kind='fixed')
def kiviaita_a(): return kiviaita('kiviaita_a')
def kiviaita_b(): return kiviaita('kiviaita_b', 4.0, low=(.8, .3), seed=7)
def bensakanat():
    """Square petrol tins in their wooden crates, as the British carried water and petrol."""
    b = MB(); q = random.Random(4)
    for x, y, z, r, op in ((0, 0, 0, 4, 1), (.62, .05, 0, -6, 0), (.3, .02, .42, 9, 0), (-.7, -.3, 0, 30, 1)):
        M = T(x, y, z, rz=r); [b.box((sx * .128, 0, .2), (.24, .235, .36), 'tinsand', ch=.012, grain=2, M=M) for sx in (-1, 1)]; [b.box((sx * .128, .02, .4), (.12, .02, .035), 'iron', ch=0, M=M) for sx in (-1, 1)]; [b.box((0, sy * .135, zz), (.54, .014, .09), 'planks', ch=0, M=M) for sy in (-1, 1) for zz in (.08, .3)]; [b.box((sx * .264, 0, .2), (.014, .27, .36), 'planks', ch=0, M=M) for sx in (-1, 1)]
    M = T(.2, -.62, .12, rx=90, rz=20); b.box((0, 0, 0), (.24, .235, .36), 'tinsand', ch=.012, grain=2, M=M); return ONE('bensakanat', b, 'wood', [box(.2, 0, .2, .75, .2, .2), box(.3, 0, .6, .27, .14, .2)], hp=26)
def varjokatos():
    """Sand-coloured sheet over poles and guy ropes: shade for a camp."""
    s = Set('varjokatos'); n, m = 8, 6; w, L = 5.4, 4.2; f = lambda u, v: 2.25 + .35 * math.sin(math.pi * v) - .22 * math.sin(math.pi * u * 2) ** 2 + .04 * math.sin(u * 13 + v * 9)
    for q in range(2):
        b = MB(); v = []; 
        for i in range(q * n // 2, q * n // 2 + n // 2 + 1): v += [(-w / 2 + w * i / n, -L / 2 + L * j / m, f(i / n, j / m)) for j in range(m + 1)]
        F = [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n // 2) for j in range(m)]; uv = [[(v[p][0], v[p][1]) for p in g] for g in F]; b.add(v, F, uv, 'tentsand', True); b.add([(x, y, z - .015) for x, y, z in v], [g[::-1] for g in F], [u[::-1] for u in uv], 'tentsand', True); s.put(b, f'c{q}', 'window', 'canvas', [box((q - .5) * w / 2, 0, 2.4, w / 4, L / 2, .1)], ghost=True, hp=20)
    b = MB(); B = []; 
    for sx in (-1, 0, 1):
        for sy in (-1, 1): x, y = sx * w / 2 * .98, sy * L / 2 * .98; z = f(sx / 2 + .5, sy / 2 + .5); b.tube([(x, y, -.3), (x, y, z + .05)], .032, 'palmw', 6); B.append(box(x, y, z / 2, .035, .035, z / 2)); b.tube([(x, y, z), (x * 1.0 + sx * .5, y + sy * 1.1, 0)], .007, 'olki', 4)
    [b.tube([(sx * w / 4, 0, -.3), (sx * w / 4, 0, f(sx / 4 + .5, .5) + .02)], .034, 'palmw', 6) for sx in (-1, 1)]; B += [box(sx * w / 4, 0, 1.2, .035, .035, 1.2) for sx in (-1, 1)]; s.put(b, 'p', 'beam', 'wood', B, hp=70); return s
def viitta_wadi():
    """Signpost at the crossing."""
    b = MB(); b.tube([(0, 0, -.4), (0, 0, 2.5)], .05, 'palmw', 7); [b.box((sg * .42, -.06, z), (.95, .03, .2), 'limew', (0, 0, r), ch=0, grain=0) for sg, z, r in ((1, 2.2, 6), (-1, 1.9, -9), (1, 1.6, -4))]; return ONE('viitta_wadi', b, 'wood', [box(0, 0, 1.2, .06, .06, 1.25)], hp=30)
def kilimi(name, w, h, k):
    """Carpet hung from a pole on the front of the storehouse (the wall is at y = 0, the pole at z = 0)."""
    b = MB(); b.tube([(-w / 2 - .12, -.13, 0), (w / 2 + .12, -.13, 0)], .02, 'palmw', 5); ba(b, k, (0, -.155, -h / 2 + .01), w, h); b.box((0, -.147, -h / 2), (w - .01, .008, h - .02), 'olki', ch=0); [strut(b, (x, .12, .02), (x, -.17, 0), .045, .045, 'palmw') for x in (-w / 2 - .05, w / 2 + .05)]; return ONE(name, b, 'canvas', [box(0, -.15, -h / 2, w / 2, .03, h / 2)], hp=10, ghost=True, kind='window')
def kilimi_a(): return kilimi('kilimi_a', .98, 1.85, 'kilim')
def kilimi_b(): return kilimi('kilimi_b', .98, 1.75, 'kilim2')
def kilimi_c(): return kilimi('kilimi_c', 1.05, 1.35, 'blue')
def ksartikut():
    """Palm trunks that stick out over the doors: the sacks were pulled up on them. Five in a row, one with its rope."""
    b = MB()
    for i in range(-2, 3): x = i * 2.9 + .1 * nz(i, 2); L = .62 + .12 * nz(i * 3, 5); b.tube([(x, .2, .02 * nz(i, 7)), (x + .03, -L, .03 + .05 * nz(i, 9))], .055, 'palmw', 6); i in (-1, 2) and b.tube([(x + .02, -L + .1, .03), (x + .02, -L + .08, -.5), (x + .05, -L + .1, -1.15)], .011, 'olki', 4)
    return ONE('ksartikut', b, 'wood', [box(i * 2.9, -.3, 0, .06, .32, .06) for i in range(-2, 3)], hp=20, ghost=True, kind='window')
def ksarovi():
    """Small door of split palm trunks, standing open into the cell."""
    s = Set('ksarovi'); b = MB(); w, h = 1.05, 1.78; L = T(-w / 2, .1, 0) @ T(rz=96) @ T(w / 2, 0, h / 2); [b.box((-w / 2 + w * (i + .5) / 5, 0, .03 * nz(i, 3)), (w / 5 - .012, .055, h), 'palmw', ch=.008, M=L) for i in range(5)]; [b.box((0, -.05, z), (w - .06, .04, .1), 'palmw', ch=.006, M=L) for z in (-.6, .55)]; s.put(b, 'l', 'door', 'wood', [mbox(L, (0, 0, 0), (w / 2, .045, h / 2))], hp=34); return s
def oljymylly():
    """Olive mill: a round stone bed, the wheel on its edge, the beam the donkey walked round with."""
    s = Set('oljymylly'); b = MB(); b.lathe([(1.30, -.2), (1.28, .42), (1.22, .52), (1.12, .56), (1.06, .50), (1.02, .47), (0, .47)], 'roman', 22); b.lathe([(1.22, -.2), (1.38, -.2), (1.34, .05), (1.27, .12)], 'adobew', 22); s.put(b, 'a', 'fixed', 'rock', [mbox(T(rz=r), (0, 0, .16), (1.2, .5, .37)) for r in (0, 45, 90, 135)])
    b = MB(); M = T(.60, 0, 1.02, rz=0) @ T(ry=90); b.lathe([(0, -.17), (.52, -.17), (.55, -.13), (.55, .13), (.52, .17), (0, .17)], 'roman', 20, M); s.put(b, 'w', 'fixed', 'rock', [box(.60, 0, 1.02, .17, .5, .5)])
    b = MB(); b.tube([(0, 0, .3), (.01, 0, 2.05)], .075, 'palmlog', 8); b.tube([(-.35, 0, 1.03), (2.35, .02, 1.12)], .055, 'palmw', 7); b.tube([(0, 0, 1.9), (1.7, .01, 1.12)], .014, 'olki', 4); s.put(b, 'b', 'beam', 'wood', [box(1.55, 0, 1.08, .8, .06, .07), box(0, 0, 1.5, .08, .08, .5)], hp=60); return s
def sakit():
    """Grain sacks and baskets from the store cells, stacked in the yard: something to kneel behind."""
    b = MB(); q = random.Random(9)
    for i, (x, y, z, rz) in enumerate(((-.72, .1, 0, 5), (-.02, .16, 0, -8), (.7, .08, 0, 10), (-.38, .12, .34, 14), (.34, .13, .34, -6), (-.04, .1, .66, 3))): sack(b, x, y, z, i, .82, .27, rz, True)
    [sack(b, x, y, 0, 11 + k, .74, .25, rz) for k, (x, y, rz) in enumerate(((1.42, .05, 20), (-1.45, .2, -15)))]; kori(b, 1.25, -.62, 0, .30, .30, 's1'); kori(b, .55, -.60, 0, .26, .26, 's3'); kori(b, -1.05, -.55, 0, .28, .3, 'orangef'); return ONE('sakit', b, 'soft' if False else 'canvas', [box(0, .12, .2, 1.1, .3, .26), box(0, .12, .66, .72, .27, .26), box(1.42, .05, .33, .26, .22, .36), box(-1.45, .2, .33, .26, .22, .36), box(.1, -.58, .14, 1.4, .28, .16)], hp=60)
def palmukatos():
    """Shade of palm leaves in front of a room: two posts, the back rests in the wall (y = 0)."""
    s = Set('palmukatos'); w, D = 2.9, 1.9; b = MB(); q = random.Random(2); [b.box((x, -D / 2, 2.24 + .02 * nz(x, 4)), (.34, D + .3 + .15 * q.random(), .055), 'olki', (7, 0, 3 * nz(x, 8)), ch=.01) for x in np.linspace(-w / 2 + .05, w / 2 - .05, 10)]; [b.box((x, -D / 2, 2.29), (.30, D + .1 + .3 * q.random(), .05), 'olki', (7, 0, 9 * nz(x, 6)), ch=.01) for x in np.linspace(-w / 2 + .2, w / 2 - .2, 8)]; s.put(b, 'k', 'window', 'wood', [mbox(T(0, -D / 2, 2.25, rx=7), (0, 0, 0), (w / 2, D / 2, .07))], ghost=True, hp=26)
    b = MB(); [b.tube([(sx * (w / 2 - .12), -D + .1, -.3), (sx * (w / 2 - .10), -D + .1, 2.12)], .05, 'palmw', 7) for sx in (-1, 1)]; b.tube([(-w / 2 - .1, -D + .1, 2.11), (w / 2 + .1, -D + .1, 2.11)], .045, 'palmw', 6); [b.tube([(x, .1, 2.33), (x, -D - .05, 2.13)], .035, 'palmw', 6) for x in (-1.1, 0, 1.1)]; s.put(b, 'p', 'beam', 'wood', [box(sx * (w / 2 - .11), -D + .1, 1.0, .05, .05, 1.1) for sx in (-1, 1)], hp=50); return s
def vuode_wadi():
    """Bench of clay at the end of a cave room with bedding, a niche with a lamp and jars above it (the end wall is at y = 0)."""
    b = MB(); b.box((0, -.52, .18), (2.35, 1.04, .52), 'limew', ch=.05, grain=0); pillow(b, -1.12, .75, -1.0, -.06, .45, .10, n=6, seed=3, mat='villab'); pillow(b, .72, 1.12, -.95, -.1, .45, .16, n=4, seed=5, mat='villar'); pillow(b, -.55, .2, -1.03, -.03, .53, .05, n=5, seed=8, mat='villaw'); return ONE('vuode_wadi', b, 'brick', [box(0, -.52, .2, 1.17, .52, .27)], kind='fixed')
def matto_a(): b = MB(); ba(b, 'kilim', (0, 0, .014), 1.35, 2.5, UP); return ONE('matto_a', b, 'canvas', [box(0, 0, .01, .67, 1.25, .01)], ghost=True, hp=10)
def matto_b(): b = MB(); ba(b, 'kilim2', (0, 0, .014), 1.35, 2.3, UP); return ONE('matto_b', b, 'canvas', [box(0, 0, .01, .67, 1.15, .01)], ghost=True, hp=10)
def hiekkasalko():
    """Flag pole held up by stones of the desert."""
    s = Set('hiekkasalko'); b = MB(); b.lathe([(.075, -.4), (.07, 1), (.04, 8.4), (0, 8.42)], 'white', 10); b.lathe([(0, 8.4), (.07, 8.45), (.09, 8.52), (.07, 8.6), (0, 8.64)], 'brass', 12); b.tube([(.075, 0, .9), (.06, 0, 8.3)], .006, 'olki', 4); [rock(b, (math.cos(a) * .36, math.sin(a) * .36, .05), .25, int(a * 7), (1.1, .95, .75), 'desertrock', 8, 5) for a in np.linspace(0, 6.2832, 8)[:-1]]; [rock(b, (math.cos(a) * .16, math.sin(a) * .16, .22), .19, int(a * 9) + 3, (1, 1, .8), 'desertrock', 7, 5) for a in (.4, 2.5, 4.6)]
    s.put(b, 'p', 'fixed', 'wood', [box(0, 0, 4, .06, .06, 4.4), box(0, 0, .1, .5, .5, .18)]); s.mark('flag', 0, 0, 8.2); return s
def kuoppaovi():
    """Door of palm wood in the white wall of a pit house (opening 1.1 x 2.0, floor at z = 0)."""
    s = Set('kuoppaovi'); leaf_(s, 'l', I4, 0, 1.05, 1.95, 0, -1, 96, .1); return s
if __name__ == '__main__': main('wadipiha', [kuja_a, kuja_b, kuja_c, savi_a, savi_b, savi_c, portti, varjo_a, varjo_b, koju, mattonaru, wadikaivo, wadiruukut, penkka, tabuna, aasikarry, pylvas, tynka, pylvasrivi, rummut, kivet, ruina_a, ruina_b, ruina_c, ruina_d, mosaiikki, kaari, temppeli, teatteri, sangar, kiviaita_a, kiviaita_b, bensakanat, varjokatos, viitta_wadi, kilimi_a, kilimi_b, kilimi_c, ksartikut, ksarovi, oljymylly, sakit, palmukatos, vuode_wadi, matto_a, matto_b, hiekkasalko, kuoppaovi])
