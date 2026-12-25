"""Things that make a village: fences, well, hay, timber, bridge, boats, poles, signs, graves. Pack: village.ffm"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
from houses import lumber, firewood
def pole(b, a, e, r=.04, mat='oldlog', seg=6, taper=.75):
    a, e = V(a), V(e); m = a.lerp(e, .5) + V((R.uniform(-.02, .02), R.uniform(-.02, .02), 0)); b.tube([a[:], m[:], e[:]], [r, r * (1 + taper) / 2, r * taper], mat, seg, endmat='cutwood')
def fence():
    """Finnish round-pole fence: slanting split poles held between pairs of stakes."""
    s = Set('fence')
    for i, x in enumerate((-1.5, 1.5)):
        b = MB()
        for xx in (x - .75, x + .75): [pole(b, (xx + sy * .02, sy * .09, -.3), (xx + R.uniform(-.05, .05), sy * .07, 1.42 + R.uniform(-.1, .12)), .034) for sy in (-1, 1)]; [b.tube([(xx - .05, -.12, z), (xx + .05, .12, z + .03), (xx + .02, .13, z + .05), (xx - .06, -.11, z + .02)], .012, 'burlap', 4) for z in (.45, .95)]
        for k in range(7): o = x - 1.5 + k * .43 + R.uniform(-.05, .05); pole(b, (o - .6, R.uniform(-.03, .03), max(-.05, R.uniform(-.02, .05))), (o + 1.75, R.uniform(-.03, .03), 1.12 + R.uniform(-.08, .1)), .038 + R.uniform(-.006, .008))
        s.put(b, f'f{i}', 'panel', 'wood', [box(x, 0, .55, 1.5, .08, .55)], hp=32)
    return s
def fence_run(name, left, right, seed):
    """Three metres of the same fence. At a closed end every slanting pole is sawn off against a stout post, the way real ones finish at a gate or a corner."""
    s, b, q = Set(name), MB(), random.Random(seed)
    for xx in (-.75, .75): [pole(b, (xx + sy * .02, sy * .09, -.3), (xx + q.uniform(-.05, .05), sy * .07, 1.42 + q.uniform(-.1, .12)), .034) for sy in (-1, 1)]; [b.tube([(xx - .05, -.12, z), (xx + .05, .12, z + .03), (xx + .02, .13, z + .05), (xx - .06, -.11, z + .02)], .012, 'burlap', 4) for z in (.45, .95)]
    for k in range(-2 if left else 0, 8 if right else 7):
        o = -1.5 + k * .43 + q.uniform(-.05, .05); a, e = V((o - .6, q.uniform(-.03, .03), max(-.05, q.uniform(-.02, .05)))), V((o + 1.75, q.uniform(-.03, .03), 1.12 + q.uniform(-.08, .1))); d = e - a
        t0 = max(0, (-1.5 - a.x) / d.x) if left else 0; t1 = min(1, (1.5 - a.x) / d.x) if right else 1
        if t1 - t0 > .15: pole(b, (a + d * t0)[:], (a + d * t1)[:], .038 + q.uniform(-.006, .008), taper=1 - .25 * (t1 - t0))
    for on, x in ((left, -1.54), (right, 1.54)):
        if on: pole(b, (x, 0, -.35), (x + q.uniform(-.02, .02), 0, 1.5), .068, taper=.88, seg=8); [b.tube([(x - .075, -.02, z), (x, -.08, z + .01), (x + .075, 0, z + .02), (x, .08, z + .03), (x - .075, -.01, z + .035)], .011, 'burlap', 4) for z in ((.62, .68) if x < 0 else (.42, .48))]
    s.put(b, 'f0', 'panel', 'wood', [box(0, 0, .55, 1.5 + .05 * (left or right), .08, .55)], hp=32); return s
def fence_l(): return fence_run('fence_l', True, False, 11)
def fence_m(): return fence_run('fence_m', False, False, 12)
def fence_r(): return fence_run('fence_r', False, True, 13)
def stonewall():
    s = Set('stonewall')
    for i, x in enumerate((-1.0, 1.0)):
        b, H = MB(), MB(); q = random.Random(i + 3)
        for r, (z, n, sz) in enumerate(((.16, 4, .34), (.48, 4, .3), (.76, 5, .25))):
            for k in range(n):
                for y in ((-.17, .17) if r < 2 else (0,)): c = (x - 1 + (k + .5) * 2 / n + q.uniform(-.05, .05), y + q.uniform(-.04, .04), z); a = dict(r=sz * q.uniform(.9, 1.1), seed=r * 31 + k * 7 + i + int(y * 9), scale=(1.05, .85, .66), seg=7, rings=5); rock(b, c, **a); (r == 0 or q.random() < .3) and rock(H, c, **a)
        capline(b, [(x - 1 + .03 * (i == 0), 0), (x + 1 - .03 * (i == 1), 0)], .24, .86, .13, .13, i, (i == 0, i == 1)); [rock(H, (x + q.uniform(-1, 1), q.choice((-1, 1)) * q.uniform(.3, .9), .08), q.uniform(.15, .28), k + 60, (1, .9, .7), seg=7, rings=5) for k in range(8)]; bx = [box(x, 0, .45, 1, .3, .47)]; s.put(b, f'w{i}', 'panel', 'stone', bx, 'ok', hp=360); s.put(H, f'w{i}', 'panel', 'stone', bx, 'hurt', hp=360)
    return s
def well():
    s = Set('well'); b = MB()
    for k in range(5): [log(b, 'x' if ax else 'y', -.75, .75, ((sg * .55) if ax else (sg * .55), .1 + k * .19 + (.09 if ax else 0)), .095, k * 5 + sg + ax, mat='oldlog', seg=7) for ax in (0, 1) for sg in (-1, 1)]
    quad(b, [(-.5, -.5, .3), (.5, -.5, .3), (.5, .5, .3), (-.5, .5, .3)], 'dark'); [pillow(b, x0, x1, y0, y1, 1.0, .1) for x0, x1, y0, y1 in ((-.75, .75, -.66, -.44), (-.75, .75, .44, .66))]; b.lathe([(0, 0), (.13, 0), (.16, .26), (.145, .26), (.12, .03), (0, .03)], 'lumber', 12, M=T(.55, -.55, 1.03)); s.put(b, 'crib', 'panel', 'log', [box(0, 0, .5, .72, .72, .52)], hp=200); b = MB(); pole(b, (2.6, 0, -.4), (2.6, 0, 3.6), .12, taper=.8, seg=8); pole(b, (5.2, 0, 1.5), (-.1, 0, 5.9), .1, taper=.5, seg=8); b.tube([(-.05, 0, 5.85), (-.02, 0, 2.6)], .022, 'wood', 5); b.lathe([(0, 0), (.12, 0), (.15, .24), (.135, .24), (.11, .03), (0, .03)], 'lumber', 12, M=T(-.02, 0, 2.2)); rock(b, (4.9, 0, 1.45), .26, 3); b.tube([(-.02, 0, 2.6), (-.02, 0, 2.42)], .008, 'iron', 5); s.put(b, 'sweep', 'panel', 'log', [box(2.6, 0, 1.7, .12, .12, 1.8)], hp=90); b = MB(); drift(b, outline(1.6, 1.6, .5)[0], .8, .35, 4); s.put(b, 'snow', 'fixed', 'wood', [box(0, 0, .05, .8, .8, .1)]); return s
def haystack():
    s = Set('haystack'); b = MB(); n, m = 14, 9; v, f = [], []; pr = [(1.15, 0), (1.42, .35), (1.5, .8), (1.38, 1.35), (1.1, 1.9), (.75, 2.35), (.4, 2.7), (.14, 2.92), (.05, 2.95)]
    for j, (r, z) in enumerate(pr):
        for i in range(n): a = 6.283 * i / n; k = 1 + .09 * nz(math.cos(a) * 2 + j * .6, math.sin(a) * 2); v.append((math.cos(a) * r * k, math.sin(a) * r * k, z - .05))
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]; b.add(v, f, [[(math.atan2(v[k][1], v[k][0]) * .3 + v[k][0], v[k][2]) for k in g] for g in f], 'hay', True); pole(b, (0, 0, 2.5), (.05, 0, 3.7), .045); s.put(b, 'h', 'panel', 'hay', [box(0, 0, .7, 1.05, 1.05, .72), box(0, 0, 1.9, .7, .7, .55)], hp=160); return s
def hayrack():
    """Drying rack with hay left on it."""
    s = Set('hayrack')
    for i, x in enumerate((-1.6, 1.6)):
        b = MB(); [pole(b, (xx, 0, -.3), (xx + .03, 0, 2.1), .05) for xx in (x - 1.4, x + 1.4)]; [pole(b, (x - 1.75, .02, z), (x + 1.75, -.02, z + .03), .035) for z in (.55, 1.05, 1.6)]
        for z in (.55, 1.05, 1.6):
            if z > 1.5 and not i: continue
            pr = [(0, .13), (.11, .1), (.17, -.02), (.21, -.18), (.24, -.34), (.17, -.45), (.05, -.4), (-.06, -.41), (-.18, -.46), (-.23, -.33), (-.2, -.17), (-.16, -.01), (-.1, .1)]; n, m = 15, len(pr); x0, x1 = -1.38 + .12 * nz(z * 5, i), 1.36 + .12 * nz(z * 3, i + 4); v = []
            for j in range(n):
                t = j / (n - 1); e = min(1, .42 + 3.4 * min(t, 1 - t)); X = x + x0 + (x1 - x0) * t
                for k, (py, pz) in enumerate(pr): q = 1 + .3 * nz(X * 2.3 + z * 7, k * .7 + i * 3) + .16 * nz(X * 6.1, k * 1.9 + z); v.append((X + .05 * nz(k * 1.3, z * 9 + j), py * q * e, z + (pz * (q if pz < 0 else 1) * (.6 + .4 * e))))
            f = [(j * m + k, (j + 1) * m + k, (j + 1) * m + (k + 1) % m, j * m + (k + 1) % m) for j in range(n - 1) for k in range(m)] + [tuple(range(m)), tuple(range((n - 1) * m, n * m))[::-1]]; b.add(v, f, [[(v[k][0], v[k][2] + abs(v[k][1])) for k in g] for g in f], 'hay', True)
        s.put(b, f'r{i}', 'panel', 'wood', [box(x, 0, .95, 1.6, .16, .85)], hp=40)
    return s
def logpile():
    s = Set('logpile'); b = MB(); r = .19; L = 4.2; n = 0
    for row in range(4):
        for k in range(8 - row): y = (k - (7 - row) / 2) * r * 2.02; e = R.uniform(-.2, .2); log(b, 'x', -L / 2 + e, L / 2 + e, (y, r + row * r * 1.74), r * R.uniform(.86, 1.04), n, mat='pinebark', seg=9); n += 1
    [log(b, 'x', 0, 1.6, (0, 0), .06, 90 + i, mat='oldlog', seg=6, M=T(x, sy * 1.62, -.2, ry=-90)) for i, x in enumerate((-1.4, 1.4)) for sy in (-1, 1)]; pillow(b, -L / 2 + .1, L / 2 - .1, -.95, .95, r + 4 * r * 1.74 - .16, .17); s.put(b, 'p', 'panel', 'log', [box(0, 0, .32, 2.1, 1.5, .34), box(0, 0, .95, 2.1, .95, .36)], hp=420); return s
def lumberstack(): s = Set('lumberstack'); lumber(s, 'l', 0, 0, 0, 4.0, 7, 9, 0, 3, hp=200); b = MB(); pillow(b, -1.95, 1.95, -.62, .62, .93, .14); s.put(b, 'l', 'panel', 'log', [], hp=200); return s
def woodpile(): s = Set('woodpile'); b = MB(); firewood(b, -1.5, 1.5, 0, .04, 1.15, .5, 4); [log(b, 'x', 0, 1.7, (0, 0), .05, 3 + i, mat='oldlog', seg=6, M=T(x, 0, -.3, ry=-90)) for i, x in enumerate((-1.58, 1.62))]; pillow(b, -1.5, 1.5, -.27, .27, 1.16, .12); s.put(b, 'p', 'panel', 'log', [box(0, 0, .6, 1.55, .26, .6)], hp=130); return s
def bridge():
    """Log bridge, 12 m long and wide enough for a tank. The deck can be blown up in sections."""
    s = Set('bridge'); L, W = 12.0, 5.0
    for i in range(3):
        x0 = -L / 2 + i * L / 3; x1 = x0 + L / 3; b = MB(); [log(b, 'x', x0 - .02, x1 + .02, (y, -.36), .17, i * 9 + k, mat='oldlog', ea='cut' if i == 0 else 'seam', ee='cut' if i == 2 else 'seam') for k, y in enumerate((-2.0, -.7, .7, 2.0))]; n = 19
        for k in range(n): x = x0 + (x1 - x0) * (k + .5) / n; log(b, 'y', -W / 2 - R.uniform(0, .14), W / 2 + R.uniform(0, .14), (x, -.1), .1, i * 40 + k, mat='oldlog', seg=6)
        for y in (-W / 2 + .16, W / 2 - .16): log(b, 'x', x0, x1, (y, .13), .13, i * 5 + 3, mat='oldlog', seg=8)
        s.put(b, f'deck{i}', 'beam', 'log', [box((x0 + x1) / 2, 0, -.12, L / 6, W / 2, .13)], hp=620)
    for sy in (-1, 1):
        for i in range(3): x0 = -L / 2 + i * L / 3; b = MB(); [pole(b, (x0 + .3 + k * 1.7, sy * W / 2, -.3), (x0 + .3 + k * 1.7, sy * W / 2, 1.08), .085, seg=8) for k in range(3)]; pole(b, (x0, sy * W / 2, 1.0), (x0 + L / 3, sy * W / 2, 1.0), .075, taper=1, seg=8); pole(b, (x0, sy * W / 2, .55), (x0 + L / 3, sy * W / 2, .55), .06, taper=1, seg=7); s.put(b, f'rail{i}{sy > 0:d}', 'panel', 'log', [box(x0 + L / 6, sy * W / 2, .55, L / 6, .08, .54)], hp=70)
    for i, x in enumerate((-2.0, 2.0)): b = MB(); [log(b, 'x', 0, 3.6, (0, 0), .16, 60 + i * 5 + k, mat='oldlog', M=T(x, y * 1.12, -4.0, y * -2.2, -90, 0)) for k, y in enumerate((-1.95, 0, 1.95))]; log(b, 'y', -2.5, 2.5, (x, -.6), .16, 71 + i, mat='oldlog'); [b.box((x, 0, -2.0), (.08, 5.1, .16), 'wood', (sg * 29, 0, 0), grain=1) for sg in (-1, 1)]; s.put(b, f'trestle{i}', 'fixed', 'log', [box(x, 0, -2.4, .18, 2.25, 1.95)])
    b = MB(); [rock(b, (sx * (L / 2 + .3), y, -.7), .7, int(y * 3) + sx, (.9, 1, .8), seg=8, rings=5) for sx in (-1, 1) for y in (-2.1, -.7, .7, 2.1)]; s.put(b, 'ends', 'fixed', 'rock', [box(sx * (L / 2 + .3), 0, -.72, .55, 2.6, .6) for sx in (-1, 1)]); return s
def pier():
    s = Set('pier'); b = MB(); L = 7.0; [b.box((R.uniform(-.03, .03), -L / 2 + (k + .5) * L / 34, .42), (1.5, L / 34 - .015, .045), 'planks', (0, 0, R.uniform(-1, 1)), grain=0) for k in range(34)]; [b.box((sx * .55, 0, .33), (.12, L, .14), 'wood') for sx in (-1, 1)]; [log(b, 'x', 0, 1.9, (0, 0), .08, i * 3 + sx, mat='oldlog', seg=7, M=T(sx * .72, y, -1.2, ry=-90)) for i, y in enumerate((-3.2, -1.1, 1.1, 3.2)) for sx in (-1, 1)]; pillow(b, -.75, .75, -L / 2, L / 2, .435, .09); s.put(b, 'p', 'panel', 'wood', [box(0, 0, .36, .75, L / 2, .1)], hp=120); return s
def hull(b, L, W, H, mat, inn, M=None):
    n, m = 12, 8; v = []
    for i in range(n + 1):
        t = i / n * 2 - 1; w = W / 2 * (1 - abs(t) ** 2.6) ** .75 if abs(t) < 1 else .02; w = max(.02, w); up = .22 * H * abs(t) ** 2.5
        for j in range(m + 1): a = math.pi * j / m; v.append((t * L / 2, -math.cos(a) * w, H - math.sin(a) ** .8 * (H - up * .8) + up * (1 - math.sin(a))))
    f = [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)]; uv = lambda g: [(v[k][0], (k % (m + 1)) * W / m * .8) for k in g]; b.add(v, f, [uv(g) for g in f], inn, True, M); g_ = [g[::-1] for g in f]; v2 = [(p[0] * 1.012, p[1] * 1.03, p[2] - .012) for p in v]; b.add(v2, g_, [uv(g) for g in g_], mat, True, M)
def rowboat():
    s = Set('rowboat'); b = MB(); M = T(0, 0, .62, 180 - 9, 0, 0); hull(b, 4.2, 1.4, .56, 'painted', 'wood', M); [b.box((x, 0, .4), (.22, 1.1, .03), 'planks', M=M, grain=1) for x in (-.9, .2, 1.1)]; b.tube([(-2.0, 0, -.0), (0, 0, -.03), (2.0, 0, 0)], .02, 'wood', 5, M=M); grid(b, -1.7, 1.7, -.5, .45, lambda x, y: .6 + .13 * max(0, 1 - (x / 1.75) ** 2) * max(0, 1 - (y / .52) ** 2) ** .6 - .28 * (y / .7) ** 2, None if SUMMER else 'snowcap', 12, 6); [log(b, 'y', -.8, .8, (x, .06), .07, int(x * 3) + 9, mat='oldlog', seg=6) for x in (-1.2, 1.2)]; s.put(b, 'b', 'panel', 'wood', [box(0, 0, .4, 1.8, .55, .3)], hp=60); return s
def sleigh():
    s = Set('sleigh'); b = MB()
    for sy in (-1, 1): b.tube([(-1.35, sy * .42, .07), (0, sy * .42, .05), (1.1, sy * .42, .06), (1.5, sy * .42, .2), (1.66, sy * .42, .48)], .035, 'wood', 6); [b.box((x, sy * .42, .24), (.06, .05, .36), 'wood') for x in (-1.0, -.1, .8)]
    [b.box((x, 0, .42), (.07, 1.0, .06), 'wood') for x in (-1.0, -.1, .8)]; [b.box((-.15, -.42 + k * .168, .47), (2.3, .15, .03), 'planks', grain=0) for k in range(6)]; [b.box((-.15, sy * .52, .6), (2.3, .03, .2), 'planks', grain=0, r=(sy * -14, 0, 0)) for sy in (-1, 1)]; [pole(b, (1.55, sy * .4, .42), (3.5, sy * .34, .62), .03) for sy in (-1, 1)]; grid(b, -1.2, .75, -.4, .4, lambda x, y: .48 + .34 * max(0, 1 - abs((x + .25) / 1.0) ** 3) ** .6 * max(0, 1 - abs(y / .42) ** 3) ** .6 + .02 * nz(x * 6, y * 6), 'hay', 12, 6); s.put(b, 's', 'panel', 'wood', [box(-.1, 0, .42, 1.3, .52, .38)], hp=40); return s
def telegraph():
    s = Set('telegraph'); b = MB(); log(b, 'x', 0, 7.7, (0, 0), .13, 5, 'cut', 'cut', 'oldlog', M=T(0, 0, -.6, .6, -90, 0), seg=9); b.box((0, 0, 6.5), (1.7, .1, .12), 'wood', ch=.01); b.box((0, 0, 5.95), (1.3, .1, .12), 'wood', ch=.01); [b.box((sx * .3, .06, 6.2), (.78, .03, .05), 'iron', (0, sx * 44, 0)) for sx in (-1, 1)]
    for x, z in ((-.75, 6.56), (.75, 6.56), (-.55, 6.01), (.55, 6.01)): b.tube([(x, 0, z), (x, 0, z + .12)], .012, 'iron', 6); b.lathe([(.045, .1), (.05, .15), (.035, .17), (.045, .2), (.03, .24), (0, .25)], 'tinwhite', 10, M=T(x, 0, z)); s.mark('wire', x, 0, z + .19)
    pillow(b, -.8, .8, -.05, .05, 6.56, .05); drift(b, [(math.cos(a) * .14, math.sin(a) * .14, math.cos(a), math.sin(a)) for a in np.linspace(0, 6.283, 9)], .5, .22, 3); s.put(b, 'p', 'panel', 'log', [box(0, 0, 3.4, .13, .13, 3.5)], hp=150); return s
def signpost(name, r, w=1.3, arrow=1):
    s = Set(name); b = MB(); log(b, 'x', 0, 2.75, (0, 0), .06, len(name), 'cut', 'cut', 'oldlog', M=T(0, 0, -.4, ry=-90), seg=8); h = w * (r[3] - r[1]) / (r[2] - r[0]); b.box((w * .28 * arrow, -.085, 1.95), (w + .05, .035, h + .05), 'white', ch=.008); sign(b, r, (w * .28 * arrow, -.105, 1.95), w, h); pillow(b, w * .28 * arrow - w / 2, w * .28 * arrow + w / 2, -.12, -.05, 1.97 + h / 2, .05); s.put(b, 's', 'panel', 'wood', [box(0, 0, 1.1, .06, .06, 1.15), box(w * .28 * arrow, -.09, 1.95, w / 2, .03, h / 2)], hp=16); return s
def signs(): return [signpost('sign_kirkko', SIGN['kirkko'], arrow=1), signpost('sign_viipuri', SIGN['viipuri'], 1.4, -1), signpost('sign_saha', SIGN['saha'], arrow=-1)]
def villagesign():
    s = Set('sign_village'); b = MB(); [log(b, 'x', 0, 2.5, (0, 0), .06, 3 + sx, 'cut', 'cut', 'oldlog', M=T(sx * .85, 0, -.4, ry=-90), seg=8) for sx in (-1, 1)]; b.box((0, -.08, 1.72), (2.0, .04, .42), 'white', ch=.01); sign(b, SIGN['village'], (0, -.103, 1.72), 1.94, .364); pillow(b, -1, 1, -.13, -.03, 1.93, .07); s.put(b, 's', 'panel', 'wood', [box(0, -.04, 1.2, .95, .06, .75)], hp=20); return s
def notice():
    s = Set('notice'); b = MB(); [b.box((sx * .62, 0, .95), (.09, .09, 2.3), 'wood') for sx in (-1, 1)]; b.box((0, 0, 1.4), (1.2, .04, 1.0), 'planks', grain=0); sign(b, SIGN['notice'], (-.28, -.03, 1.42), .5, .666); b.box((.3, -.027, 1.5), (.3, .006, .42), 'bedding', (0, 3, 0)); b.box((.32, -.027, 1.12), (.24, .006, .2), 'bedding', (0, -4, 0)); [quad(b, [(-.8, sy * .34, 1.98), (.8, sy * .34, 1.98), (.8, 0, 2.2), (-.8, 0, 2.2)][::1 if sy < 0 else -1], 'shingle') for sy in (-1, 1)]; pillow(b, -.78, .78, -.3, .3, 2.08, .16); s.put(b, 'n', 'panel', 'wood', [box(0, 0, 1.0, .68, .06, 1.0)], hp=22); return s
def graves():
    out = []
    for i, nm in enumerate(('grave_wood', 'grave_iron', 'grave_stone')):
        s = Set(nm); b = MB()
        if i == 0: b.box((0, 0, .55), (.12, .05, 1.3), 'white', (0, 2, 0), ch=.008); b.box((0, -.01, .82), (.62, .05, .12), 'white', (0, 2, 0), ch=.008); pillow(b, -.3, .3, -.03, .03, .87, .04)
        elif i == 1: b.box((0, 0, .1), (.42, .3, .4), 'stone', ch=.03); b.box((0, 0, .85), (.055, .055, 1.15), 'iron', ch=.01); b.box((0, 0, 1.08), (.6, .055, .055), 'iron', ch=.01); [b.lathe([(.05, -.015), (.075, 0), (.05, .015)], 'iron', 10, M=T(x, 0, z, rx=90)) for x, z in ((-.32, 1.08), (.32, 1.08), (0, 1.45))]; b.lathe([(.15, -.012), (.17, 0), (.15, .012)], 'iron', 16, M=T(0, 0, 1.08, rx=90))
        else: b.box((0, 0, .06), (.75, .36, .3), 'stone', ch=.03); b.box((0, 0, .62), (.58, .17, .95), 'concrete', ch=.04); b.box((0, -.088, .75), (.36, .01, .3), 'dark'); pillow(b, -.3, .3, -.1, .1, 1.08, .09)
        drift(b, [(math.cos(a) * .3, math.sin(a) * .16, math.cos(a), math.sin(a)) for a in np.linspace(0, 6.283, 9)], .4, .18, i); s.put(b, 'g', 'panel', 'stone' if i else 'wood', [box(0, 0, .55, .3, .09, .55)], hp=[14, 90, 200][i]); out.append(s)
    return out
def skis():
    s = Set('skis'); b = MB()
    for k in range(3):
        for sx in (-1, 1): x = k * .42 + sx * .07; b.tube([(x, .0, -.15), (x, .03, 1.5), (x, .02, 1.85), (x, -.09, 2.08)], .035, 'lumber' if k != 1 else 'darkwood', 4, squash=.35); b.box((x, -.02, .95), (.07, .05, .1), 'leather')
        b.tube([(k * .42 + .2, .02, -.1), (k * .42 + .24, .05, 1.35)], .011, 'cutwood', 5); b.lathe([(.07, -.006), (.08, 0), (.07, .006)], 'leather', 10, M=T(k * .42 + .203, .02, .08))
    s.put(b, 's', 'panel', 'wood', [box(.42, 0, 1, .6, .06, 1.0)], hp=6); return s
def trough():
    s = Set('trough'); b = MB(); log(b, 'x', -1.1, 1.1, (0, .3), .27, 4, mat='pinebark', seg=11); b.box((0, 0, .54), (1.9, .34, .06), 'dark'); pillow(b, -.95, .95, -.17, .17, .55, .05); [log(b, 'y', -.4, .4, (x, .05), .08, 6, mat='oldlog', seg=6) for x in (-.7, .7)]; s.put(b, 't', 'panel', 'log', [box(0, 0, .3, 1.1, .27, .3)], hp=120); return s
if __name__ == '__main__': main('village', [fence, stonewall, well, haystack, hayrack, logpile, lumberstack, woodpile, bridge, pier, rowboat, sleigh, telegraph, signs, villagesign, notice, graves, skis, trough, fence_l, fence_m, fence_r])
