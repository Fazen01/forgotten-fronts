"""What fire leaves of a Karelian village: chimneys, stone footings, charred walls. And a few things that only stand outdoors in summer. Build with FF_SUMMER=1."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
def charlog(b, ax, a, e, c, r, seed, M=None): log(b, ax, a, e, c, r, seed, 'seam', 'seam', 'char', 8, M)
def footing(s, W, D, h=.34, gaps=(), seed=0, id='foot'):
    """Field stones the house stood on."""
    b = MB(); q = random.Random(seed); bx = []
    for side, L, F in (('s', W, lambda t: (t - W / 2, -D / 2)), ('n', W, lambda t: (t - W / 2, D / 2)), ('w', D, lambda t: (-W / 2, t - D / 2)), ('e', D, lambda t: (W / 2, t - D / 2))):
        t = .1
        while t < L - .05:
            x, y = F(t); w = q.uniform(.3, .52); t += w * 1.12
            if any(g[0] == side and g[1] < t < g[2] for g in gaps): continue
            rock(b, (x + q.uniform(-.05, .05), y + q.uniform(-.05, .05), h * .32), w * .56, q.randrange(999), (1.05, .8, q.uniform(.6, .95) * h / .3), 'granite', 7, 5)
        bx.append(box(0, -D / 2 if side == 's' else D / 2, h * .3, W / 2, .2, h * .5) if side in 'sn' else box(-W / 2 if side == 'w' else W / 2, 0, h * .3, .2, D / 2, h * .5))
    s.put(b, id, 'fixed', 'stone', bx)
def ash(s, W, D, h=.16, seed=0, id='ash'):
    """Ash, bricks and burnt boards inside the footing."""
    b = MB(); q = random.Random(seed + 3); z = lambda x, y: .02 + h * max(0, 1 - (abs(x) / (W * .52)) ** 4) * max(0, 1 - (abs(y) / (D * .52)) ** 4) * (.7 + .6 * nz(x * .8 + seed, y * .9)); grid(b, -W / 2, W / 2, -D / 2, D / 2, z, 'ash', int(W / .4), int(D / .4))
    for k in range(int(W * D * .55)): x, y = q.uniform(-.46, .46) * W, q.uniform(-.46, .46) * D; b.box((x, y, z(x, y) + .03), (q.uniform(.25, 1.1), q.uniform(.1, .2), .03), 'char', (q.uniform(-12, 12), q.uniform(-9, 9), q.uniform(0, 180)))
    for k in range(int(W * D * .5)): x, y = q.uniform(-.46, .46) * W, q.uniform(-.46, .46) * D; b.box((x, y, z(x, y) + .02), (.24, .115, .07), 'brick', (q.uniform(-30, 30), q.uniform(-30, 30), q.uniform(0, 180)))
    s.put(b, id, 'fixed', 'wood', [box(0, 0, 0, W / 2 - .1, D / 2 - .1, .07)])
def stack(s, x, y, base, w, top, seed=0, face=-1):
    """Oven and chimney: brick does not burn, so it stays."""
    bw, bd, bh = base; b = MB(); q = random.Random(seed); b.box((x, y, bh / 2), (bw, bd, bh), 'brick', ch=.02, grain=0); b.box((x, y, bh + .03), (bw + .1, bd + .1, .1), 'soot', ch=.02); yf = y + face * bd / 2
    b.box((x - bw * .12, yf + face * -.05, .95), (.62, .16, .46), 'dark'); b.box((x - bw * .12, yf + face * .05, .69), (.8, .2, .06), 'concrete', ch=.01); b.box((x - bw * .12, yf + face * .02, 1.22), (.8, .1, .1), 'soot', ch=.01); b.box((x + bw * .3, yf - face * .04, .4), (.3, .12, .3), 'dark'); b.box((x + bw * .3, yf + face * .015, .62), (.34, .04, .05), 'iron')
    s.put(b, 'oven', 'fixed', 'brick', [box(x, y, bh / 2, bw / 2, bd / 2, bh / 2 + .04)]); z = bh + .06; n = max(2, round((top - z) / 1.7))
    for i in range(n):
        a, e = z + (top - z) * i / n, z + (top - z) * (i + 1) / n; b = MB(); k = w * (1 - .02 * i); cx = x + .02 * i; b.box((cx, y, (a + e) / 2), (k, k, e - a), 'brick', ch=.012, grain=0)
        if i == 0: b.box((cx, y, a + .06), (k + .16, k + .16, .14), 'brick', ch=.02)
        if i == n - 1: b.box((cx, y, e - .1), (k + .1, k + .1, .13), 'soot', ch=.015); b.box((cx, y, e + .035), (k - .02, k - .02, .1), 'soot', ch=.01); b.box((cx, y, e + .083), (k - .26, k - .26, .012), 'dark')
        s.put(b, f'chim{i}', 'chimney', 'brick', [box(cx, y, (a + e) / 2, k / 2, k / 2, (e - a) / 2)], hp=700 if i == 0 else 300)
    s.mark('smoke', x + .02 * n, y, top + .1)
def corner(s, id, x, y, dx, dy, Lx, Ly, n, z0=.3, r=.115, step=.2, seed=0):
    """Two charred walls meeting in a corner, lower and lower away from it. dx, dy: which way they run."""
    q = random.Random(seed)
    for ax, L in (('x', Lx), ('y', Ly)):
        if not L: continue
        b = MB(); bx = []; top = 0; low = 0
        for i in range(n):
            t = (1 - (i / n) ** 1.6) * q.uniform(.75, 1.05); l = max(.35, L * t); z = z0 + (i + (.5 if ax == 'y' else 0)) * step; d = dx if ax == 'x' else dy; o = -.22 * d
            if ax == 'x': charlog(b, 'x', *sorted((x + o, x + d * l)), (y, z), r * (1 - .012 * i), seed * 31 + i)
            else: charlog(b, 'y', *sorted((y + o, y + d * l)), (x, z), r * (1 - .012 * i), seed * 37 + i)
        for a, e, h in ((0, .5, .55), (.5, 1, .28)): m, hl = (a + e) / 2 * L, (e - a) / 2 * L; hh = n * step * h; bx.append(box(x + dx * m, y, z0 + hh - .1, hl, r, hh) if ax == 'x' else box(x, y + dy * m, z0 + hh - .1, r, hl, hh))
        s.put(b, id + ax, 'wall', 'log', bx, hp=170)
def beams(s, W, D, n, seed=0, z=.3, up=1.1):
    """Roof timbers that came down across everything."""
    q = random.Random(seed + 9)
    for i in range(n):
        a = q.uniform(0, 180); x, y = q.uniform(-.25, .25) * W, q.uniform(-.25, .25) * D; L = q.uniform(1.3, 2.3); t = q.uniform(4, 22); b = MB(); M = T(x, y, z + L * math.sin(rad(t)) + .02, 0, -t, a); charlog(b, 'x', -L, L, (0, 0), q.uniform(.075, .11), seed * 17 + i, M=M); s.put(b, f'beam{i}', 'panel', 'log', [mbox(M, (0, 0, 0), (L, .09, .09))], hp=60)
def ruin_farm():
    s = Set('ruin_farm'); W, D = 8.6, 6.4; footing(s, W, D, .4, (('s', 3.2, 4.9),), 1); ash(s, W, D, .2, 1); stack(s, .4, .3, (1.9, 1.35, 1.95), .66, 6.6, 1); corner(s, 'a', -W / 2, D / 2, 1, -1, 3.4, 2.4, 7, .42, seed=2); corner(s, 'b', W / 2, -D / 2, -1, 1, 1.9, 2.8, 4, .42, seed=5); beams(s, W, D, 6, 2)
    b = MB(); M = T(2.7, 1.5, .28, 4, 6, 24); [b.tube([(sx * .95, -.4, 0), (sx * .95, -.4, .8 if sx < 0 else .55), (sx * .95, .4, .8 if sx < 0 else .55), (sx * .95, .4, 0)], .016, 'rust', 6, M=M) for sx in (-1, 1)]; [b.tube([(-.95, y, .3), (.95, y, .3)], .012, 'rust', 5, M=M) for y in (-.4, -.2, 0, .2, .4)]; [b.tube([(-.95, y, 0), (-.95, y, .8)], .009, 'rust', 5, M=M) for y in (-.2, 0, .2)]; s.put(b, 'bed', 'panel', 'steel', [mbox(M, (0, 0, .3), (.95, .42, .25))], hp=60)
    b = MB(); [b.box((-.2, -D / 2 - .3 - i * .3, .3 - .13 * i), (1.6, .34, .16), 'concrete', ch=.02) for i in range(2)]; s.put(b, 'step', 'fixed', 'stone', [box(-.2, -D / 2 - .45, .14, .8, .35, .16)]); return s
def ruin_cabin():
    s = Set('ruin_cabin'); W, D = 6.0, 5.0; footing(s, W, D, .3, (('s', 1.2, 2.6),), 7); ash(s, W, D, .16, 7); stack(s, 1.1, .5, (1.5, 1.2, 1.7), .58, 4.9, 7); corner(s, 'a', -W / 2, -D / 2, 1, 1, 1.0, 3.6, 5, .32, seed=11); corner(s, 'b', W / 2, D / 2, -1, -1, 3.0, 1.2, 6, .32, seed=13); beams(s, W, D, 4, 7); return s
def ruin_barn():
    s = Set('ruin_barn'); W, D = 9.4, 6.6; footing(s, W, D, .3, (('s', 2.6, 6.8),), 21); ash(s, W, D, .22, 21)
    for i, (x, y, h, lx, ly) in enumerate(((-W / 2, -D / 2, 2.6, 3, 1), (-W / 2, D / 2, 3.4, -2, 4), (0, D / 2, 3.0, 5, -2), (W / 2, D / 2, 1.5, 0, -4), (W / 2, -D / 2, 2.2, -5, 2))): b = MB(); M = T(x, y, .2, ly, lx, 0); charlog(b, 'x', 0, h, (0, 0), .12, 200 + i, M=M @ T(ry=-90)); s.put(b, f'post{i}', 'panel', 'log', [mbox(M, (0, 0, h / 2), (.12, .12, h / 2))], hp=90)
    b = MB(); charlog(b, 'x', -W / 2 - .2, .1, (D / 2, 3.45), .11, 230, M=T(0, 0, 0, 0, 2.2, 0)); s.put(b, 'plate', 'beam', 'log', [box(-W / 4, D / 2, 3.45, W / 4, .11, .12)], hp=70); corner(s, 'a', -W / 2, D / 2, 1, -1, 4.2, 3.2, 4, .32, seed=23); beams(s, W, D, 8, 21); return s
def chimney_lone():
    s = Set('chimney_lone'); footing(s, 4.6, 3.8, .24, (('s', 1, 2.4), ('e', 1.6, 3.2)), 31); ash(s, 4.6, 3.8, .1, 31); stack(s, 0, .2, (1.6, 1.2, 1.6), .6, 5.6, 31); return s
# ------------------------------------------------------------------ summer things
def haypole():
    """Hay drying on a stake, as on every meadow in Karelia."""
    s = Set('haypole'); b = MB(); log(b, 'x', -.3, 2.35, (0, 0), .035, 3, 'cut', 'cut', 'oldlog', 6, T(ry=-90)); n, m = 13, 9; v, f = [], []; q = random.Random(4)
    for j in range(m + 1):
        t = j / m; z = .28 + 1.85 * t; r = (.50 * math.sin(min(1, t * 1.9 + .42) * 1.571) * (1 - t ** 3 * .82)) * (1 if j < m else .15)
        for i in range(n): a = 6.2832 * i / n; k = r * (1 + .2 * nz(a * 1.4 + j, z * 2.1) + q.uniform(-.06, .06)); v.append((math.cos(a) * k, math.sin(a) * k, z - (.12 * (1 + nz(a * 3, 2)) if j == 0 else 0)))
    for j in range(m):
        for i in range(n): f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    b.add(v, f, [[(math.atan2(v[i][1], v[i][0]) * .5, v[i][2]) for i in g] for g in f], 'hay', True); b.add(v[:n], [tuple(range(n))[::-1]], [[(p[0], p[1]) for p in v[:n]][::-1]], 'hay', False)
    s.put(b, 'h', 'panel', 'hay', [box(0, 0, 1.15, .36, .36, .95)], hp=18); return s
def cart():
    """Farm cart, shafts on the ground."""
    s = Set('cart'); b = MB(); M = T(0, 0, .62, 0, 5, 0); L = 2.3
    [b.box((0, (k - 2) * .21, .04), (L, .2, .03), 'planks', M=M, grain=0) for k in range(5)]; [b.box((0, sy * .56, .2 + .14 * j), (L, .025, .13), 'planks', (sy * -12, 0, 0), M=M, grain=0) for sy in (-1, 1) for j in range(2)]; [b.box((sx * L / 2, 0, .2), (.03, 1.05, .3), 'planks', M=M, grain=1) for sx in (-1, 1)]; [b.box((x, sy * .58, .2), (.05, .05, .5), 'wood', (sy * -12, 0, 0), M=M) for sy in (-1, 1) for x in (-.9, 0, .9)]
    b.box((0, 0, -.06), (.12, 1.5, .12), 'oldlog', M=M, grain=1); [log(b, 'x', L / 2 - .3, L / 2 + 2.3, (sy * .42, -.02), .038, 5 + sy, mat='oldlog', seg=6, M=M @ T(0, 0, 0, 0, 7, 0)) for sy in (-1, 1)]
    for sy in (-1, 1):
        W = T(0, sy * .76, .56, 90, 0, 0); b.lathe([(.53, -.035), (.57, -.035), (.57, .035), (.53, .035), (.47, .03), (.47, -.03), (.53, -.035)], 'oldlog', 22, M=W); b.lathe([(.572, -.03), (.582, -.03), (.582, .03), (.572, .03)], 'rust', 22, M=W); b.lathe([(0, -.1), (.075, -.1), (.09, 0), (.075, .1), (0, .1)], 'oldlog', 10, M=W)
        for k in range(10): a = k * 36; b.box((0, 0, 0), (.42, .035, .045), 'oldlog', M=W @ T(rz=a) @ T(.27, 0, 0), grain=0)
    s.put(b, 'c', 'panel', 'wood', [box(0, 0, .8, 1.15, .6, .22), box(0, .76, .56, .5, .05, .5), box(0, -.76, .56, .5, .05, .5)], hp=60); return s
def logheap():
    """Felled trunks across a road."""
    s = Set('felled'); q = random.Random(5)
    for i, (y, z, a) in enumerate(((-.5, .2, 3), (.1, .22, -4), (.55, .2, 6), (-.2, .55, -2), (.3, .56, 5))): b = MB(); L = q.uniform(2.9, 3.6); M = T(q.uniform(-.3, .3), y, z, 0, q.uniform(-3, 3), a); log(b, 'x', -L, L, (0, 0), .19, 40 + i, mat='pinebark', seg=10, M=M); [log(b, 'x', .15, q.uniform(.35, .6), (0, 0), .03, k + i * 9, mat='pinebark', seg=5, M=M @ T(q.uniform(-L, L) * .9, 0, 0, q.uniform(0, 360), -90, 0)) for k in range(5)]; s.put(b, f'l{i}', 'panel', 'log', [mbox(M, (0, 0, 0), (L, .18, .18))], hp=260)
    return s
if __name__ == '__main__': main('ruins', [ruin_farm, ruin_cabin, ruin_barn, chimney_lone, haypole, cart, logheap])
