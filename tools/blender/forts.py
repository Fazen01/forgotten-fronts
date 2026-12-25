"""Field works: bunker, dugout, trenches, sandbags, wire, tank obstacles. All in one pack: public/assets/models/forts.ffm"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
from houses import bed, table, bench, shelf, pots, chair
def bag(b, x, y, z, rz, q, M=None, L=.52, W=.27, H=.17, mat='burlap'):
    n, m = 5, 7; v, f = [], []; ph = q.uniform(0, 9)
    for i in range(n):
        t = i / (n - 1) * 2 - 1; k = (1 - abs(t) ** 3.4) ** .5 * .86 + .14; k = k if abs(t) < .99 else .3
        for j in range(m): a = 2 * math.pi * j / m; c, s_ = math.cos(a), math.sin(a); e = lambda u: math.copysign(abs(u) ** .75, u); v.append((t * L / 2, e(c) * W / 2 * k, e(s_) * H / 2 * k * (1 + .08 * math.sin(t * 5 + ph)) - .012 * (1 - t * t)))
    for i in range(n - 1):
        for j in range(m): j2 = (j + 1) % m; f.append((i * m + j, i * m + j2, (i + 1) * m + j2, (i + 1) * m + j))
    f += [tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))]; T_ = T(x, y, z, q.uniform(-5, 5), q.uniform(-4, 4), rz + q.uniform(-7, 7)); T_ = M @ T_ if M else T_
    b.add(v, f, [[(v[k][0] + ph, v[k][1] + v[k][2]) for k in g] for g in f], mat, True, T_)
def baglines(s, id, pts, rows, seed, hp=190, z0=0, piece=1.6, snow=True, header=2):
    """Bag wall along a line of points, cut into breakable sections."""
    P = [V((*p, 0)) for p in pts]; seg = [(P[i], P[i + 1]) for i in range(len(P) - 1)]; L = [(b_ - a).length for a, b_ in seg]; tot = sum(L); n = max(1, round(tot / piece)); q = random.Random(seed)
    def at(t):
        for (a, b_), l in zip(seg, L):
            if t <= l + 1e-6: d = (b_ - a) / l; return a + d * t, d
            t -= l
        return P[-1], (seg[-1][1] - seg[-1][0]).normalized()
    for k in range(n):
        t0, t1 = tot * k / n, tot * (k + 1) / n; b = MB(); H = MB(); bx = []
        for r in range(rows):
            h = r * .145 + .08 + z0; m = max(1, math.ceil((t1 - t0) / .455))
            for u in range(m):
                x = t0 + (t1 - t0) * (u + (.66 if r % 2 else .38)) / m; p, d = at(min(tot, x)); a = math.degrees(math.atan2(d.y, d.x)); nrm = V((-d.y, d.x, 0))
                for w in ((-.14, .14) if r < rows - 1 or header == 2 else (0,)): c = p + nrm * w; tgt = [b] if r >= rows * .55 and q.random() < .75 else [b, H]; [bag(g, c.x, c.y, h + q.uniform(-.008, .008), a, random.Random(int(x * 100) + r * 7 + int(w * 50))) for g in tgt]
        m = 3
        for i in range(m): a, da = at(t0 + (t1 - t0) * i / m); e, _ = at(t0 + (t1 - t0) * (i + 1) / m); c = (a + e) / 2; d = e - a; ang = math.degrees(math.atan2(d.y, d.x)); bx.append(mbox(T(c.x, c.y, z0, rz=ang), (0, 0, rows * .0725), (d.length / 2 + .02, .25, rows * .0725))); None
        if snow: capline(b, pts, .26, rows * .145 + z0 - .03, .1, .07, seed, (k == 0, k == n - 1), span=(k / n, (k + 1) / n))
        for i in range(6): p, d = at(q.uniform(t0, t1)); bag(H, p.x + q.uniform(-.5, .5), p.y + q.uniform(-.5, .5), z0 + .08, q.uniform(0, 180), q)
        s.put(b, f'{id}{k}', 'panel', 'sandbag', bx, 'ok', hp=hp); s.put(H, f'{id}{k}', 'panel', 'sandbag', bx, 'hurt', hp=hp)
def sandbags(): s = Set('sandbags'); baglines(s, 's', [(-1.6, 0), (1.6, 0)], 6, 1); b = MB(); drift(b, outline(3.3, .52, .7)[0], .5, .2, 2); s.put(b, 'snow', 'fixed', 'wood', [box(0, 0, .03, 1.6, .25, .05)], ghost=True); return s
def nest():
    s = Set('nest'); a = [(math.cos(t) * 1.75, -math.sin(t) * 1.75) for t in np.linspace(math.pi * -.12, math.pi * 1.12, 11)]; baglines(s, 's', a, 6, 3); b = MB(); [b.box((x, .1, .095), (.235, 2.2 + R.uniform(-.07, .07), .04), 'planks', (0, 0, R.uniform(-1, 1)), grain=1) for x in np.arange(-1.125, 1.13, .25)]; [b.box((0, y, .045), (2.5, .09, .07), 'wood') for y in (-.75, .95)]; s.put(b, 'floor', 'fixed', 'wood', [box(0, .1, .05, 1.25, 1.1, .055)]); b = MB(); drift(b, [(math.cos(t) * 1.96, -math.sin(t) * 1.96, math.cos(t), -math.sin(t)) for t in np.linspace(math.pi * -.13, math.pi * 1.13, 31)], 1.05, .3, 5, .32); s.put(b, 'snow', 'fixed', 'wood', [box(0, -1.9, .03, .6, .2, .05)], ghost=True); b = MB(); b.box((.92, .75, .27), (.55, .3, .3), 'olive', ch=.012); b.box((.92, .75, .43), (.57, .32, .03), 'olive', ch=.008); s.put(b, 'box', 'panel', 'steel', [box(.92, .75, .27, .28, .16, .17)], hp=60); return s
def broken(b, f, out, seed=0, mat='concrete'): pass
def concrete():
    """Low wall with a hurt version full of craters."""
    s = Set('concrete'); q = random.Random(5)
    for i, x in enumerate((-2, 0, 2)):
        ok, H = MB(), MB(); n, m = 14, 8; cr = [(q.uniform(-.8, .8), q.uniform(.4, 1.1), q.uniform(.25, .45)) for _ in range(3)]
        for b, hurt in ((ok, 0), (H, 1)):
            top = lambda X: 1.15 - (max(0, .34 * math.cos((X - cr[0][0]) * 2.6) + .1 * nz(X * 5, i)) if hurt else 0)
            def side(sy):
                v = []
                for j in range(m + 1):
                    for k in range(n + 1):
                        X = -1 + 2 * k / n; Z = -.3 + (top(X) + .3) * j / m; d = 0
                        if hurt: d = max([max(0, 1 - math.hypot(X - c[0], Z - c[1]) / c[2]) ** .6 * .13 for c in cr[:2 + (sy > 0)]] + [0]) * (.75 + .5 * abs(nz(X * 9, Z * 9))) if 0 < k < n else 0
                        v.append((x + X, sy * (.24 + (.06 if Z < .1 else 0) - d), Z))
                f = [(j * (n + 1) + k, j * (n + 1) + k + 1, (j + 1) * (n + 1) + k + 1, (j + 1) * (n + 1) + k) for j in range(m) for k in range(n)]; f = f if sy < 0 else [g[::-1] for g in f]; b.add(v, f, [[(v[g][0], v[g][2]) for g in p] for p in f], 'concrete', not hurt); return v[-(n + 1):]
            A, B = side(-1), side(1); v = A + B; f = [(k, k + 1, n + 2 + k, n + 1 + k) for k in range(n)]; b.add(v, f, [[(v[g][0], v[g][1]) for g in p] for p in f], 'concrete', False)
            for sx in (-1, 1): quad(b, [(x + sx, -.24 * sx, -.3), (x + sx, .24 * sx, -.3), (x + sx, .24 * sx, top(sx)), (x + sx, -.24 * sx, top(sx))], 'concrete')
            if not hurt: pillow(b, x - .99, x + .99, -.24, .24, 1.14, .08, seed=i)
            else:
                for c in cr[:2]: [b.tube([(x + c[0] - c[2] * .8, sy * .17, c[1] + o), (x + c[0] + c[2] * .8, sy * .17, c[1] + o)], .008, 'rust', 5) for sy in (-1, 1) for o in (-.1, .1)]
                for k in range(7): rock(b, (x + q.uniform(-.9, .9), q.choice((-1, 1)) * q.uniform(.4, .8), .04), q.uniform(.06, .15), k + i * 9, (1, 1, .7), 'concrete', 6, 4)
        bx = [box(x, 0, .42, 1, .26, .73)]; s.put(ok, f'c{i}', 'wall', 'concrete', bx, 'ok'); s.put(H, f'c{i}', 'wall', 'concrete', bx, 'hurt')
    return s

# ------------------------------------------------------------------ concrete bunker under snow and earth
def bunker():
    s = Set('bunker', ground=True); W, D, H, t = 7.6, 5.6, 2.1, .75; F = .06; TOP = F + H  # inside 6.1 x 4.1; gun slit to the front (-y), steel door at the back
    w0, d0 = W / 2, D / 2; b = MB(); bx = []
    def blk(x0, x1, y0, y1, z0, z1, mat='concrete'):
        b.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), mat, ch=.03, grain=0); bx.append(box((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2))
    s0, s1 = F + 1.37, F + 1.78; blk(-w0, w0, -d0, -d0 + t, -1.2, s0); blk(-w0, w0, -d0, -d0 + t, s1, TOP); blk(-w0, -1.7, -d0, -d0 + t, s0, s1); blk(1.7, w0, -d0, -d0 + t, s0, s1); blk(-.18, .18, -d0 + .2, -d0 + t, s0, s1)
    blk(-w0, -w0 + t, -d0 + t, d0 - t, -1.2, TOP); blk(w0 - t, w0, -d0 + t, d0 - t, -1.2, TOP); blk(-w0, 1.05, d0 - t, d0, -1.2, TOP); blk(2.05, w0, d0 - t, d0, -1.2, TOP); blk(1.05, 2.05, d0 - t, d0, F + 1.95, TOP); blk(-w0 - .15, w0 + .15, -d0 - .55, d0 + .15, TOP, TOP + .72); blk(-w0, w0, -d0, d0, -1.4, F)
    for sx, xx in ((-1, -1.7), (1, 1.7), (1, -.18), (-1, .18)): pass
    # stepped slit lips
    for k in range(3): b.box((0, -d0 - .02 - .0, s1 + .07 + k * .11), (3.6 + k * .3, .12 + .1 * k, .11), 'concrete', ch=.012); b.box((0, -d0 - .02, s0 - .07 - k * .11), (3.6 + k * .3, .12 + .1 * k, .11), 'concrete', ch=.012)
    s.put(b, 'body', 'fixed', 'concrete', bx); b = MB(); M = T(1.05, d0 - .3, F) @ T(rz=-98) @ T(.5, 0, .97); b.box((0, 0, 0), (.98, .07, 1.92), 'steel', ch=.015, M=M); [b.lathe([(.0, .0), (.025, 0), (.018, .018), (0, .022)], 'steel', 6, M=M @ T(x, -.035, z, rx=90)) for x in (-.42, 0, .42) for z in (-.88, -.45, 0, .45, .88)]; b.box((.36, -.07, 0), (.05, .08, .22), 'iron', ch=.01, M=M); s.put(b, 'door', 'door', 'steel', [mbox(M, (0, 0, 0), (.49, .05, .96))], hp=400)
    c = MB(); pc = [(.62, 0), (.62, .3), (.52, .56), (.28, .7), (0, .73)]; c.lathe([(.78, -.02), (.78, .06), (.63, .08)], 'steel', 24, M=T(-2.2, .4, TOP + .72)); c.lathe(pc, 'steel', 24, M=T(-2.2, .4, TOP + .75)); [c.box((-2.2 + math.cos(a) * .6, .4 + math.sin(a) * .6, TOP + 1.05), (.1, .26, .07), 'dark', (0, 0, math.degrees(a))) for a in np.linspace(0, 6.283, 7)[:-1]]; s.put(c, 'cupola', 'fixed', 'steel', [box(-2.2, .4, TOP + 1.05, .55, .55, .38)])
    # the earth and snow piled over it are real ground, one can walk on them: src/render/Mounds.ts, same shape as bankz here. In the model: walls that hold them back, stones, snow on the edges
    def bankz(x, y):
        dx = max(0, abs(x) - w0); fr = max(0, -d0 - y); back = max(0, y - d0); far = math.hypot(dx, back); z = 3.0 + .1 * nz(x * .8, y * .8) - .72 * far - 1.6 * fr
        if y > d0 + .16: z = min(z, max(0, .6 - x, x - 2.6) * 1.35 + .81 - 1.05 * min(1, max(0, (back - 1.1) / .9)))
        return z + .06 * nz(x * 1.9 + 3, y * 1.9) * min(1, (far + fr) / .6)
    e = MB(); pillow(e, -w0 - .15, w0 + .15, -d0 - .56, -d0 + .25, TOP + .72, .22); pillow(e, .3, 2.9, d0 - .3, d0 + .22, TOP + .72, .2); wing = [(0, -1.2), (0, TOP - .01), (-.56, TOP - .01), (-1.96, .08), (-1.96, -1.2)]
    for sx in (-1, 1): e.prism(wing, .46, 'concrete', T(sx * (w0 - .17), -d0, 0), .03); pillow(e, sx * (w0 - .17) - .21, sx * (w0 - .17) + .21, -d0 - 1.0, -d0 - .56, TOP - .62, .01) if False else None
    for k in range(34):  # stones lie half sunk in the bank, most of them where it falls away in front
        side = k > 21; r = R.uniform(.2, .46) * (.8 if side else 1); x = R.choice((-1, 1)) * (R.uniform(w0 + 1.2, w0 + 3.6) if side else R.uniform(w0 + .3, w0 + 2.3)); y = R.uniform(-d0, d0 + .8) if side else -d0 - R.uniform(.35, 1.7); z = bankz(x, y)
        if z > -.12: rock(e, (x, y, z - .34 * r), r, k, (1.2, 1, .85), seg=8, rings=6)
    B = lambda x0, x1, y0, y1, top: box((x0 + x1) / 2, (y0 + y1) / 2, top / 2 - .3, abs(x1 - x0) / 2, (y1 - y0) / 2, top / 2 + .3)  # solid earth inside the bank
    earth = [B(sx * (w0 + p), sx * (w0 + q), -d0, d0, t_) for sx in (-1, 1) for p, q, t_ in ((0, .85, 2.2), (.85, 1.55, 1.7), (1.55, 2.2, 1.25))] + [B(sx * w0, sx * (w0 + 1.0), -d0 - .7, -d0, 1.0) for sx in (-1, 1)] + [B(-w0, -1.5, d0 + p, d0 + q, t_) for p, q, t_ in ((.15, .85, 2.2), (.85, 1.55, 1.7), (1.55, 2.2, 1.0))] + [B(-w0 - 1.15, -w0, d0, d0 + 1.15, 1.6), B(-1.5, -.7, d0 + .15, d0 + 1.2, 1.7), B(-.7, .1, d0 + .15, d0 + 1.2, 1.0), B(3.1, w0, d0 + .15, d0 + 1.2, 1.2), B(w0, w0 + 1.0, d0, d0 + 1.0, 1.6)]
    s.put(e, 'cover', 'fixed', 'snow', [box(0, .1, TOP + .68, w0 + .1, d0 + .1, .14), *earth, *[box(sx * (w0 - .17), -d0 - .62, .65, .23, .62, 1.0) for sx in (-1, 1)], *[box(sx * (w0 - .17), -d0 - 1.5, .1, .23, .42, .7) for sx in (-1, 1)]]); b = MB()
    for i in range(9): b.box((1.6, d0 + .12 + i * .23, F - .03), (1.85, .215, .05), 'planks', ch=.006, grain=0)
    for sx in (-1, 1): [b.box((1.6 + sx * .97, d0 + .95, .12 + k * .2), (.05, 1.95 - k * .1, .19), 'planks', grain=1, r=(R.uniform(-1, 1), 0, 0)) for k in range(6)]; [b.box((1.6 + sx * .97, d0 + .15 + (.92 - k * .09) / 2, 1.32 + k * .2), (.05, .92 - k * .09, .19), 'planks', grain=1, r=(R.uniform(-1, 1), 0, 0)) for k in range(9)]; [log(b, 'x', 0, 1.5 - k * .15, (0, 0), .06, 70 + k, mat='oldlog', seg=6, M=T(1.6 + sx * .9, d0 + .35 + k * .75, -.15, ry=-90)) for k in range(3)]
    s.put(b, 'steps', 'fixed', 'wood', [box(1.6, d0 + 1.0, F - .06, .92, 1.05, .06)] + [box(1.6 + sx * .98, d0 + .95, .6, .06, .98, .6) for sx in (-1, 1)])
    bed(s, 'bunk', -2.35, .85, F, 0, two=True, sheet='blanket'); table(s, 'tab', .2, 1.5, F, 1.3, .6, extra=lambda b, M: sign(b, SIGN['map'], (0, 0, 0), .56, .56, M @ T(0, 0, .012, rx=-90))); b = MB(); b.box((-.95, -1.75, F + .28), (.9, .45, .55), 'olive', ch=.015); b.box((.95, -1.75, F + .5), (1.5, .5, .07), 'planks', ch=.01); [b.box((x, -1.75, F + .24), (.07, .4, .48), 'wood') for x in (.35, 1.55)]; s.put(b, 'gear', 'panel', 'wood', [box(-.95, -1.75, F + .28, .45, .22, .28), box(.95, -1.75, F + .27, .75, .25, .27)], inner=True, hp=50)
    b = MB(); b.lathe([(0, 0), (.2, 0), (.22, .1), (.22, .62), (.16, .7), (0, .7)], 'iron', 14, M=T(2.55, -.9, F)); b.tube([(2.55, -.9, F + .7), (2.55, -.9, TOP + 1.7)], .06, 'iron', 8); b.box((2.55, -1.12, F + .32), (.16, .02, .13), 'ember'); s.put(b, 'stove', 'fixed', 'steel', [box(2.55, -.9, F + .36, .22, .22, .36)]); s.mark('smoke', 2.55, -.9, TOP + 1.9); lamp(s, .2, .5, F + 1.89); s.mark('gun', .9, -d0 + .3, s0); s.mark('lamp', 2.55, -1.4, F + .4); return s

# ------------------------------------------------------------------ korsu: dugout with log roof
def korsu():
    s = Set('korsu'); W, D, F, H = 6.0, 4.0, .06, 1.98; Z = F + H; S, E, N, O = sides(W, D); kw = dict(step=.2, r=.112, mat='oldlog', cross=0, cut=1.6, group=5, frames=False, sill=True); n = 10
    logwall(s, 's', S, W, F, n, doors=[(4.7, 1.04, 1.9)], wins=[(1.8, .7, 1.2, 1.6)], seed=1, **kw); logwall(s, 'n', N, W, F, n, seed=2, **kw); logwall(s, 'e', E, D, F, n, seed=3, **kw); logwall(s, 'w', O, D, F, n, seed=4, **kw); door(s, 'door', S, 4.7, 1.0, 1.88, .24, 'planks', 98, 1, F, 'wood', .07)
    for k in range(3):  # three layers would stop a shell; one layer is drawn
        b = MB(); a = -W / 2 - .3 + (W + .6) * k / 3
        for i in range(9): log(b, 'y', -D / 2 - .5, D / 2 + .4, (a + .115 + i * .245, Z + .11), .125, k * 20 + i, mat='oldlog')
        X0, X1 = a, a + (W + .6) / 3
        def h(x, y): ex = min(1, (W / 2 + .45 - abs(x)) / .7) if abs(x) > W / 2 - .3 else 1; ey = min(1, (y + D / 2 + .55) / .45, (D / 2 + .5 - y) / .5); return Z + .2 + .62 * math.sqrt(max(0, min(ex, ey, 1))) * (.9 + .2 * nz(x * .9, y * .9))
        b.box(((X0 + X1) / 2, -.03, Z + .27), (X1 - X0, D + .7, .16), 'earth', ch=.0); grid(b, X0, X1, -D / 2 - .46, D / 2 + .4, h, cap(), 8, 18, skirt=Z + .22)
        s.put(b, f'roof{k}', 'roof', 'log', [box((X0 + X1) / 2, 0, Z + .35, (X1 - X0) / 2, D / 2 + .4, .35)], hp=620)
    d0 = D / 2; w0 = W / 2  # the bank round it is real ground: src/render/Mounds.ts
    B = lambda x0, x1, y0, y1, top: box((x0 + x1) / 2, (y0 + y1) / 2, top / 2 - .3, abs(x1 - x0) / 2, (y1 - y0) / 2, top / 2 + .3); earth = [B(sx * (w0 + .14), sx * (w0 + q), -d0 + .1, d0, t_) for sx in (-1, 1) for q, t_ in ((.7, 1.75), (1.35, 1.2))] + [B(-w0, w0, d0 + .14, d0 + q, t_) for q, t_ in ((.7, 1.75), (1.35, 1.2))] + [B(sx * w0, sx * (w0 + .9), d0, d0 + .9, 1.2) for sx in (-1, 1)]
    e = MB(); rock(e, (-w0 - 1.6, -d0 - .5, .05), .34, 3, (1.2, 1, .8), seg=8, rings=6); rock(e, (w0 + 1.9, -d0 - .35, .05), .3, 5, (1.2, 1, .8), seg=8, rings=6); s.put(e, 'bank', 'fixed', 'snow', earth); b = MB()
    for i in range(5): b.box((1.7, -d0 - .28 - i * .23, F - .03), (1.05, .215, .05), 'planks', ch=.006, grain=0)
    for sx in (-1, 1): [log(b, 'y', -d0 - 1.5 + k * .06, -d0 - .1, (1.7 + sx * .76, .1 + k * .19), .1, 90 + k, mat='oldlog') for k in range(6)]
    s.put(b, 'entry', 'fixed', 'log', [box(1.7, -d0 - .75, F - .07, .52, .6, .07)] + [box(1.7 + sx * .76, -d0 - .8, .55, .1, .7, .6) for sx in (-1, 1)]); floor(s, 'fl', -w0, w0, -d0, d0, F)
    bed(s, 'b1', -2.35, .75, F, 0, two=True, sheet='blanket'); bed(s, 'b2', -1.3, .75, F, 0, two=True, sheet='blanket'); table(s, 'tab', .6, .9, F, 1.1, .6, 0, extra=pots); bench(s, 'be', .6, 1.45, F, 1.1); b = MB(); b.lathe([(0, 0), (.22, 0), (.25, .1), (.25, .7), (.18, .8), (0, .8)], 'iron', 14, M=T(2.4, 1.3, F)); b.tube([(2.4, 1.3, F + .8), (2.4, 1.3, Z + 1.7)], .065, 'iron', 8); b.box((2.4, 1.045, F + .36), (.2, .02, .16), 'ember'); s.put(b, 'stove', 'chimney', 'steel', [box(2.4, 1.3, F + .4, .25, .25, .4)], hp=300); s.mark('smoke', 2.4, 1.3, Z + 1.95); s.mark('lamp', 2.4, .7, F + .45); lamp(s, .6, .9, F + 1.72)
    for i, x in enumerate((-1.6, 1.4)): rubble(s, f'heap{i}', x, .1, 3.0, 3.7, .5, ('planks', 'wood'), F, 6, 80 + i, 12)
    return s

# ------------------------------------------------------------------ trench parts (for a ditch about 1.5 m deep)
def revet(name, L=2.0, rowmat='oldlog', logs=True, seed=0):
    """Wall that holds back the earth. The game lays the snow bank on top (src/maps/Trench.ts), because that has to follow the real ground."""
    s = Set(name, ground=False); b = MB(); q = random.Random(seed)
    if logs: [log(b, 'x', -L / 2 - .03, L / 2 + .03, (.09, -1.58 + k * .155), .076, seed * 40 + k, mat=rowmat, seg=6) for k in range(11)]
    else: [b.box((0, .07, -1.55 + k * .2), (L + .02, .035, .185), 'barn', (0, q.uniform(-.8, .8), 0)) for k in range(9)]
    for x in ((-L * .36, L * .36) if L > 1.5 else (0,)): log(b, 'x', 0, 2.0, (0, 0), .07, seed * 9 + int(x * 5), mat='oldlog', seg=6, M=T(x, -.05, -1.75, ry=-90))
    s.put(b, 'w', 'fixed', 'log', [box(0, .07, -.8, L / 2, .08, .84)]); return s
def trench(): return revet('trench', seed=3)
def trench2(): return revet('trenchboards', logs=False, seed=4)
def trench_s(): return revet('trench_s', 1.0, seed=5)
def trench2_s(): return revet('trenchboards_s', 1.0, logs=False, seed=6)
def trenchpost(): s = Set('trenchpost', ground=False); b = MB(); log(b, 'x', 0, 2.1, (0, 0), .1, 77, mat='oldlog', seg=8, M=T(0, 0, -1.8, ry=-90)); s.put(b, 'p', 'fixed', 'log', [box(0, 0, -.8, .08, .08, .95)]); return s
def duckboard():
    s = Set('duckboard'); b = MB(); [b.box((sx * .3, 0, .03), (.07, 2.0, .06), 'wood') for sx in (-1, 1)]; [b.box((R.uniform(-.015, .015), -.93 + k * .168, .075), (.78, .125, .03), 'planks', (0, 0, R.uniform(-2.5, 2.5)), grain=0) for k in range(12)]; s.put(b, 'd', 'fixed', 'wood', [box(0, 0, .03, .39, 1, .06)]); return s
def trenchroof():
    s = Set('trenchroof'); b = MB(); [log(b, 'x', -1.45, 1.45, (-1.1 + k * .22, .12), .11, 60 + k, mat='oldlog') for k in range(11)]; pillow(b, -1.35, 1.35, -1.2, 1.2, .2, .32); s.put(b, 'r', 'roof', 'log', [box(0, 0, .2, 1.4, 1.2, .2)], hp=480); return s
def ladder():
    s = Set('ladder'); b = MB(); M = T(0, 0, 0, rx=-12)
    for sx in (-1, 1): b.tube([(sx * .22, 0, 0), (sx * .2, 0, 2.1)], .032, 'wood', 6, M=M)
    for k in range(7): b.tube([(-.25, 0, .2 + k * .28), (.25, 0, .2 + k * .28)], .02, 'wood', 6, M=M)
    s.put(b, 'l', 'panel', 'wood', [mbox(M, (0, 0, 1.05), (.24, .04, 1.05))], hp=12); return s
def parapet():
    s = Set('parapet'); b = MB(); grid(b, -1.55, 1.55, -.95, .75, lambda x, y: -.12 + .54 * max(0, 1 - ((y + .1) / .8) ** 2) * (.85 + .3 * nz(x * 1.3, y * 2)) * math.sqrt(min(1, max(0, 1.55 - abs(x)) / .45)), cap(), 14, 9); q = random.Random(8); [bag(b, x, .32, .3 + .0, 0, q) for x in np.arange(-1.3, 1.4, .5)]; [bag(b, x, .3, .44, 0, q) for x in (-1.05, -.55, .75, 1.25)]; s.put(b, 'p', 'fixed', 'snow', [box(0, -.1, .1, 1.5, .5, .24)]); return s

# ------------------------------------------------------------------ obstacles
def tankstones():
    """One stretch of the granite tank barrier: stones in two staggered rows."""
    s = Set('tankstones'); q = random.Random(11); b = MB(); bx = []
    for r in range(2):
        for i in range(3):
            x, y = -1.9 + i * 1.9 + r * .95 + q.uniform(-.14, .14) - .45, (r - .5) * 1.9 + q.uniform(-.15, .15); h = q.uniform(.85, 1.25); sd = q.uniform(0, 6); rg = 6; A = [a * 6.283 / rg + sd + q.uniform(-.28, .28) for a in range(rg)]; O = [q.uniform(.82, 1.15) for _ in range(rg)]; tilt = (q.uniform(-.22, .22), q.uniform(-.22, .22)); v = []
            for z, k in ((-.4, 1.08), (.2, 1.02), (h * .62, .84), (h, .52)): v += [(x + math.cos(A[a]) * .56 * k * O[a] + (.06 * nz(a * 1.7, z * 3 + sd)), y + math.sin(A[a]) * .47 * k * O[a] + .05 * nz(z * 3, a * 1.3 + sd), z + (tilt[0] * math.cos(A[a]) + tilt[1] * math.sin(A[a])) * max(0, z / h) ** 2) for a in range(rg)]
            f = [(j * rg + a, j * rg + (a + 1) % rg, (j + 1) * rg + (a + 1) % rg, (j + 1) * rg + a) for j in range(3) for a in range(rg)] + [tuple(3 * rg + a for a in range(rg))]; b.add(v, f, autouv(v, f), 'granite', False); bx.append(box(x, y, h * .4, .42, .36, h * .52)); pillow(b, x - .24, x + .24, y - .2, y + .2, h - .03, .1, seed=i); drift(b, [(x + math.cos(a) * .5, y + math.sin(a) * .43, math.cos(a), math.sin(a)) for a in np.linspace(0, 6.283, 9)], .55, .24, i + r * 3)
    s.put(b, 'stones', 'fixed', 'rock', bx); return s
def strand(b, a, e, sag, q, r=.007, barb=.11):
    n = 7; p = [V(a).lerp(V(e), i / n) - V((0, 0, sag * 4 * (i / n) * (1 - i / n))) + V((0, q.uniform(-.02, .02), 0)) for i in range(n + 1)]; b.tube([x[:] for x in p], r, 'rust', 3, caps=False); L = (V(e) - V(a)).length
    for k in range(int(L / barb)): t = (k + .5) / int(L / barb) * n; i = min(n - 1, int(t)); c = p[i].lerp(p[i + 1], t - i); d = V((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-1, 1))).normalized() * .035; g = V((0, 0, 1)).cross(d).normalized() * .006 if abs(d.z) < .034 else V((.006, 0, 0)); b.add([(c - d - g)[:], (c + d - g)[:], (c + d + g)[:], (c - d + g)[:]], [(0, 1, 2, 3), (3, 2, 1, 0)], [[(0, 0), (.05, 0), (.05, .01), (0, .01)]] * 2, 'rust')
def coil(b, x0, x1, y, z, r, q, turns, wire=.007):
    n = int(turns * 12); p = [(x0 + (x1 - x0) * i / n + .1 * math.sin(i * 1.7), y + math.cos(i / 12 * 6.283) * r * (1 + .07 * math.sin(i * .9)), max(.02, z + math.sin(i / 12 * 6.283) * r * (1 + .06 * math.cos(i * 1.3)))) for i in range(n + 1)]; b.tube(p, wire, 'rust', 3, caps=False)
    for i in range(0, n, 2): c = V(p[i]); d = V((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-1, 1))).normalized() * .035; g = V((.004, .004, .004)); b.add([(c - d - g)[:], (c + d - g)[:], (c + d + g)[:], (c - d + g)[:]], [(0, 1, 2, 3), (3, 2, 1, 0)], [[(0, 0), (.05, 0), (.05, .01), (0, .01)]] * 2, 'rust')
def wire():
    """Three rows of posts with barbed wire, 4 m long."""
    s = Set('wire'); q = random.Random(2); b = MB(); P = [[(x + q.uniform(-.1, .1), y + q.uniform(-.08, .08), q.uniform(.95, 1.15)) for x in (-2, 0, 2)] for y in (-.8, 0, .8)]
    for r in P:
        for x, y, h in r[:2] if False else r: log(b, 'x', 0, h + .3, (0, 0), .045, int(x * 7 + y * 3) + 20, mat='oldlog', seg=6, M=T(x, y, -.3, q.uniform(-5, 5), -90 + q.uniform(-6, 6)))
    for r in P:
        for i in range(2): [strand(b, (r[i][0], r[i][1], h), (r[i + 1][0], r[i + 1][1], h), q.uniform(.02, .07), q, barb=.17) for h in (.3, .62, .92)]
    for j in range(2):
        for i in range(2): strand(b, (P[j][i][0], P[j][i][1], .9), (P[j + 1][i + 1][0], P[j + 1][i + 1][1], .3), .05, q, barb=.17); strand(b, (P[j][i + 1][0], P[j][i + 1][1], .9), (P[j + 1][i][0], P[j + 1][i][1], .3), .05, q, barb=.17)
    s.put(b, 'w', 'panel', 'wood', [box(0, 0, .45, 2.0, .85, .45)], hp=90); return s
def wirecoil(): s = Set('wirecoil'); q = random.Random(6); b = MB(); coil(b, -1.6, 1.6, 0, .4, .4, q, 9); s.put(b, 'w', 'panel', 'wood', [box(0, 0, .35, 1.6, .35, .35)], hp=60); return s
def kniferest():
    s = Set('kniferest'); q = random.Random(9); b = MB(); log(b, 'x', -1.6, 1.6, (0, .62), .055, 1, mat='oldlog', seg=6)
    for x in (-1.45, 1.45): [log(b, 'x', -.85, .85, (0, 0), .05, 3 + int(x), mat='oldlog', seg=6, M=T(x, 0, .6, 0, 0, 90) @ T(ry=sg * 47)) for sg in (-1, 1)]
    for a in ((-.55, 1.12), (.55, 1.12), (-.55, .12), (.55, .12), (0, .95)): strand(b, (-1.45, *a), (1.45, *a), .05, q, barb=.16)
    for sg in (-1, 1): strand(b, (-1.45, -.55, 1.1 if sg > 0 else .12), (1.45, .55, .12 if sg > 0 else 1.1), .02, q, barb=.16)
    s.put(b, 'k', 'panel', 'wood', [box(0, 0, .55, 1.55, .5, .55)], hp=70); return s
def roadblock():
    """Log barrier filled with stones. Tanks have to blow it up."""
    s = Set('roadblock')
    for i, x in enumerate((-1.5, 1.5)):
        b = MB()
        for y in (-.5, .5): [log(b, 'x', x - 1.55, x + 1.55, (y, .14 + k * .25), .13, i * 20 + k + int(y * 9), mat='pinebark' if k % 2 else 'oldlog') for k in range(5)]
        for xx in (x - 1.2, x + 1.2): [log(b, 'x', 0, 1.75, (0, 0), .11, 77 + int(xx * 3 + y * 5), mat='oldlog', M=T(xx, y, -.2, ry=-90)) for y in (-.77, .77)]
        for k in range(9): rock(b, (x - 1.3 + k * .32, R.uniform(-.15, .15), 1.02 + R.uniform(-.05, .08)), R.uniform(.2, .3), k + i * 11, seg=7, rings=5)
        pillow(b, x - 1.5, x + 1.5, -.55, .55, 1.12, .16, seed=i); s.put(b, f'b{i}', 'wall', 'stone', [box(x, 0, .65, 1.5, .62, .65)], hp=560)
        rubble(s, f'h{i}', x, 0, 3.0, 2.4, .5, ('wood',), 0, 4, i, 7)
    return s
if __name__ == '__main__': main('forts', [sandbags, nest, concrete, bunker, korsu, trench, trench2, trench_s, trench2_s, trenchpost, duckboard, trenchroof, ladder, parapet, tankstones, wire, wirecoil, kniferest, roadblock])
