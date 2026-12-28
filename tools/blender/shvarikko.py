"""Tram depot in Shanghai: a steel hall with three tracks over pits, workshop and offices along its south side. Run: pk.sh shvarikko shvarikko
The floor lies at .3; under the hall the ground has to be lowered to -1.2, for the pits."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from heaps import Always
from shkit import *
from shvarasto import irons, grate
F, U, EA, W, D = .3, 4.0, 7.2, 46.0, 29.0; X, Y = W / 2, D / 2; HY = -7.0; TR = (-3.0, 3.6, 10.2); PX = (-9.0, 11.0); RY = (HY + Y) / 2; HALF = (Y - HY) / 2; P_ = 20; RID = EA + HALF * math.tan(rad(P_)); BAYS = 8; BW = W / BAYS
def sh_varikko():
    s = town('sh_varikko'); th = .4; q = random.Random(8); S_, E_, N_, O_ = T(-X, -Y), T(X, -Y, rz=90), T(X, Y, rz=180), T(-X, Y, rz=-90); IN = 'greenl'; two = lambda _: IN; LO = lambda y: Y - y
    kw = dict(kind='G', frame='iron', sill='granite', rev='trimstone', step=2.9)
    # west: three great doors for the trams, workshop and office beside them
    wl(s, 'o0', O_, Y - HY, 0, EA, 'shred', IN, [], [(LO(y), 4.4, F + 5.2) for y in TR], **{**kw, 'step': 3.4}); wl(s, 'o1', T(-X, HY, rz=-90), HY + Y, 0, U, 'shred', IN, [(4.6, 2.2, F + 1.0, F + 2.9)], [(1.7, 1.4, F + 2.4)], **kw); wl(s, 'o2', T(-X, HY, rz=-90), HY + Y, U, EA + .3, 'shred', 'shcream', [(1.9, 1.6, U + .9, U + 2.5), (5.0, 1.6, U + .9, U + 2.5)], **kw)
    # east: windows and one small door; the iron stairs lead up to the office
    wl(s, 'e0', E_, HY + Y, 0, U, 'shred', IN, [(2.4, 2.2, F + 1.0, F + 2.9)], [(6.0, 1.4, F + 2.4)], **kw); wl(s, 'e1', E_, HY + Y, U, EA + .3, 'shred', 'shcream', [(5.2, 1.6, U + .9, U + 2.5)], [(1.7, 1.2, U + 2.2)], **kw); wl(s, 'e2', T(X, HY, rz=90), Y - HY, 0, EA, 'shred', IN, [(4.0, 3.2, F + 1.2, F + 4.8), (10.6, 3.2, F + 1.2, F + 4.8), (17.2, 3.2, F + 1.2, F + 4.8)], [(7.3, 1.6, F + 2.5), (20.3, 1.4, F + 2.4)], **kw)
    wl(s, 'n0', N_, W, 0, EA, 'shred', IN, [(BW * (i + .5), 3.6, F + 1.2, F + 5.0) for i in range(BAYS) if i not in (2, 6)], [(BW * 2.5, 2.0, F + 2.6), (BW * 6.5, 2.0, F + 2.6)], **kw)
    wl(s, 's0', S_, W, 0, U, 'shred', IN, [(x, 2.6, F + 1.0, F + 2.9) for x in (3.4, 9.0, 20.4, 26.0, 37.6, 43.0)], [(14.6, 2.8, F + 3.0), (32.0, 1.5, F + 2.4)], **kw); wl(s, 's1', S_, W, U, EA + .3, 'shred', 'shcream', [(BW * (i + .5), 2.6, U + .9, U + 2.5) for i in range(BAYS)], **kw)
    # gables of the hall
    for id, M, sg in (('w', O_, -1), ('e', T(X, HY, rz=90), 1)):
        L = Y - HY; f = lambda v, L=L: EA + (L / 2 - abs(v - L / 2)) * math.tan(rad(P_)) + .35; hs = [(L / 2 - 2.6, L / 2 + 2.6, EA + .9, EA + 2.5)]
        for k in range(4): a, e = L * k / 4, L * (k + 1) / 4; mpanel(s, f'g{id}{k}', M @ T(0, th / 2), a, e, EA, f, hs, 'shred', IN, th=th, reveal='trimstone', fine=1.4, core='brick', mat='brick', seed=k)
        cwin(s, f'gw{id}', M @ T(0, th / 2), L / 2, 5.2, EA + .9, EA + 2.5, th, kind='G', rev='trimstone', style='none', frame='iron', sill='trimstone'); b = MB(); m = 12
        for i in range(m): a, e = L * i / m, L * (i + 1) / m; b.add([(a, -.06, f(a)), (e, -.06, f(e)), (e, th + .06, f(e)), (a, th + .06, f(a)), (a, -.06, f(a) + .1), (e, -.06, f(e) + .1), (e, th + .06, f(e) + .1), (a, th + .06, f(a) + .1)], [(4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6)], [[(0, 0), (1.8, 0), (1.8, .5), (0, .5)]] * 3, 'trimstone', False, M)
        s.put(b, 'gc' + id, 'fixed', 'rock', [mbox(M, (L / 2, th / 2, EA + 4.2), (.6, .2, .15))])
    b = MB(); [pict(b, f't{k}', (LO(y), -.03, F + 5.75), .8, .8, O_) for k, y in enumerate(TR)]; [ybox(b, LO(y) - .5, LO(y) + .5, -.025, 0, F + 5.25, F + 6.25, 'trimstone', O_) for y in TR]; [ybox(b, LO(y) + g * 2.2 - .16, LO(y) + g * 2.2 + .16, -.14, .02, 0, F + 5.3, 'trimstone', O_, ch=.02) for y in TR for g in (-1, 1)]; [ybox(b, LO(y) - 2.5, LO(y) + 2.5, -.18, .02, F + 5.2, F + 5.45, 'trimstone', O_, ch=.02) for y in TR]; s.put(b, 'numerot', 'fixed', 'brick', [mbox(O_, (LO(y) + g * 2.2, -.07, 2.7), (.16, .07, 2.7)) for y in TR for g in (-1, 1)])
    for k, y in enumerate(TR):  # doors of sheet and boards, standing open to the outside
        for g in (-1, 1): b = MB(); L = O_ @ T(LO(y) + g * 2.18, -.16, F) @ T(rz=g * (96 if (k + g) % 3 else 78)) @ T(-g * 1.08, 0, 0); ybox(b, -1.08, 1.08, -.04, .04, 0, 4.4, 'greenl' if False else 'tramg', L); [ybox(b, -1.08, 1.08, s_ * .04 - .02, s_ * .04 + .02, z, z + .12, 'iron', L) for z in (.2, 2.2, 4.1) for s_ in (-1, 1)]; [strut(b, (-1.0, s_ * .055, .3), (1.0, s_ * .055, 2.2), .09, .03, 'iron', L) for s_ in (-1, 1)]; s.put(b, f'ovi{k}{g + 1}', 'door', 'steel', [mbox(L, (0, 0, 2.2), (1.08, .05, 2.2))], hp=260)
    # floor with pits
    b = MB(); B = []; x0, x1, y0, y1 = -X + th, X - th, -Y + th, Y - th; ys = [y0, HY]; PB = F - 1.35
    def fl(a, e, c, d, m='concrete', z=F): quad(b, [(a, c, z), (e, c, z), (e, d, z), (a, d, z)], m, cell=1.4); B.append(box((a + e) / 2, (c + d) / 2, z - .1, (e - a) / 2, (d - c) / 2, .1))
    n = 0
    def put_(id): s.put(b, id, 'fixed', 'concrete', B)
    fl(x0, x1, y0, HY, 'quarry'); put_('f0'); edge = HY
    for k, y in enumerate(TR):
        b = MB(); B = []; fl(x0, x1, edge, y - .6); fl(x0, PX[0], y - .6, y + .6); fl(PX[1], x1, y - .6, y + .6); fl(PX[0], PX[1], y - .6, y + .6, 'glazec', PB)
        for g in (-1, 1): w = [(PX[0], y + g * .6, PB), (PX[1], y + g * .6, PB), (PX[1], y + g * .6, F), (PX[0], y + g * .6, F)]; quad(b, w if g > 0 else w[::-1], 'glazec', cell=1.4); B.append(box((PX[0] + PX[1]) / 2, y + g * .7, (PB + F) / 2 - .1, (PX[1] - PX[0]) / 2, .1, (F - PB) / 2 - .1))
        for g, xe in ((-1, PX[0]), (1, PX[1])):  # five steps down at each end
            w = [(xe, y - .6, PB), (xe, y + .6, PB), (xe, y + .6, F), (xe, y - .6, F)]; quad(b, w if g < 0 else w[::-1], 'glazec', cell=1.4)
            for i in range(5): h = PB + (F - PB) / 6 * (5 - i); a, e = sorted((xe - g * .3 * i, xe - g * .3 * (i + 1))); ybox(b, a, e, y - .6, y + .6, PB, h, 'concrete'); B.append(box((a + e) / 2, y, (PB + h) / 2, .15, .6, (h - PB) / 2))
        for g in (-1, 1): ybox(b, x0 - th - .3, x1, y + g * .72 - .035, y + g * .72 + .035, F - .02, F + .012, 'steel'); ybox(b, *PX, *sorted((y + g * .6, y + g * .68)), F - .1, F + .004, 'iron')
        put_(f'f{k + 1}'); edge = y + .6
    b = MB(); B = []; fl(x0, x1, edge, y1); put_('f9')
    # columns, trusses, roof with strips of glass; a shell has torn one bay open
    cols = [(-X + BW * i, y) for i in range(1, BAYS) for y in (.3, 6.9)]
    for i, (x, y) in enumerate(cols):
        zc = EA + (HALF - abs(y - RY)) * math.tan(rad(P_)) - .3; b = MB(); [ybox(b, x - .16, x + .16, *sorted((y + g * .13, y + g * .16)), F, EA - .1, 'greypaint', None) for g in (-1, 1)]; ybox(b, x - .02, x + .02, y - .13, y + .13, F, EA - .1, 'greypaint'); ybox(b, x - .3, x + .3, y - .3, y + .3, F, F + .06, 'iron'); s.put(b, f'p{i}', 'fixed', 'steel', [box(x, y, (F + EA) / 2, .16, .16, (EA - F) / 2)])
    b = MB(); tz = lambda y: EA + (HALF - abs(y - RY)) * math.tan(rad(P_))
    for i in range(1, BAYS):
        x = -X + BW * i; N = 8; pts = [HY + .1 + (2 * HALF - .2) * k / N for k in range(N + 1)]; strut(b, (x, HY, EA - .12), (x, Y - .2, EA - .12), .16, .16, 'greypaint')
        for p, e in zip(pts, pts[1:]): strut(b, (x, p, tz(p) - .16), (x, e, tz(e) - .16), .14, .14, 'greypaint')
        for k in range(1, N): p = pts[k]; strut(b, (x, p, EA - .1), (x, p, tz(p) - .16), .07, .07, 'greypaint'); o = pts[k + 1] if k < N / 2 else pts[k - 1]; strut(b, (x, p, EA - .1), (x, o, tz(o) - .16), .06, .06, 'greypaint') if k != N / 2 else None
    for y in (.3, 6.9): strut(b, (-X + .3, y, EA - .22), (X - .3, y, EA - .22), .12, .2, 'greypaint')
    s.put(b, 'ristikko', 'fixed', 'steel', [box(-X + BW * i, RY, EA - .1, .08, HALF, .1) for i in range(1, BAYS)]); c_ = math.cos(rad(P_)); t_ = math.tan(rad(P_)); HOLE = (5, 1)
    for i in range(BAYS):
        for g in (-1, 1):
            a, e = -X + BW * i - (.3 if i == 0 else 0), -X + BW * (i + 1) + (.3 if i == BAYS - 1 else 0); b = MB(); bx = []; ye = RY + g * (HALF + (.45 if g > 0 else .0)); f = lambda x, d, o=0: (x, RY + g * d, RID - d * t_ + o); DE = abs(ye - RY); SK = (2.2, 5.0)
            tear = (i, g) == HOLE
            for d0, d1 in ((0, SK[0]), (SK[1], DE)):
                xs = [a + (e - a) * k / 5 for k in range(6)]
                for x_, xe in zip(xs, xs[1:]):
                    ds = [d0 + (d1 - d0) * k / 4 for k in range(5)]
                    for p, r in zip(ds, ds[1:]):
                        if tear and math.hypot((x_ + xe) / 2 - (a + e) / 2 + q.uniform(-.4, .4), (p + r) / 2 - 6.0) < 2.6: continue
                        w = [f(x_, r, .06), f(xe, r, .06), f(xe, p, .06), f(x_, p, .06)]; quad(b, w if g < 0 else w[::-1], 'tinl' if False else 'tin', None, [(x_, r), (xe, r), (xe, p), (x_, p)][:: 1 if g < 0 else -1], 9); v = [f(x_, r), f(xe, r), f(xe, p), f(x_, p)]; quad(b, v[::-1] if g < 0 else v, 'planks', None, cell=9)
                bx += [box((a + e) / 2, 0, 0, .1, .1, .1)] and []
                if not tear: m = 3; bx += [box((a + e) / 2, RY + g * (d0 + (d1 - d0) * (k + .5) / m), RID - (d0 + (d1 - d0) * (k + .5) / m) * t_ - .02, (e - a) / 2, (d1 - d0) / m / 2, .1 + (d1 - d0) / m * t_ / 2) for k in range(m)]
                else: bx += [box((a + e) / 2, RY + g * .8, RID - .4, (e - a) / 2, .8, .35)]
            for d in (*SK, DE, 0): w = [f(a, d, -.02), f(e, d, -.02), f(e, d, .07), f(a, d, .07)]; out_ = d in (SK[0], DE); quad(b, w if (g < 0) == out_ else w[::-1], 'iron', cell=9) if d else None
            s.put(b, f'r{i}{g + 1}', 'roof', 'steel', bx, hp=260)
            K = T((a + e) / 2, RY, RID) @ (T(rz=0) if g < 0 else T(rz=180)) @ T(rx=P_ - 90) if False else None; b = MB(); n = 6
            for k in range(n + 1): x_ = a + (e - a) * k / n; strut(b, f(x_, SK[0], .03), f(x_, SK[1], .03), .05, .07, 'iron')
            strut(b, f(a, 3.6, .03), f(e, 3.6, .03), .05, .05, 'iron'); s.put(b, f'v{i}{g + 1}', 'window', 'steel', [box((a + e) / 2, RY + g * 3.6, RID - 3.6 * t_, (e - a) / 2, .1, .1)], ghost=True, hp=200)
            if not tear: M = T(rz=0 if g < 0 else 180); A = Matrix.Translation((0, RY, RID)) @ M @ Matrix.Rotation(rad(-90 + P_), 4, 'X'); xa, xe_ = (a, e) if g < 0 else (-e, -a); glasspanes(s, f'gl{i}{g + 1}', A, 0, [(xa + (xe_ - xa) * k / 3 + .03, xa + (xe_ - xa) * (k + 1) / 3 - .03, -SK[1] / c_ + .05, -SK[0] / c_ - .05) for k in range(3)])
    b = MB(); b.tube([(-X - .3, RY, RID + .09), (X + .3, RY, RID + .09)], .14, 'tin', 8); s.put(b, 'harja', 'roof', 'steel', [box(0, RY, RID + .05, X, .14, .1)], hp=600)
    # workshop below, offices above; wall towards the hall with wide openings
    wl(s, 'i0', T(-X + th, HY), W - 2 * th, 0, U, IN, IN, [], [(3.4, 1.4, F + 2.4), (13.0, 4.0, F + 3.1), (24.5, 1.4, F + 2.4), (36.0, 4.0, F + 3.1)], th=.3, step=3.0, rev='trimstone'); wl(s, 'i1', T(-X + th, HY), W - 2 * th, U, EA + .1, 'shcream', IN, [(x, 3.0, U + .95, U + 2.5, {'free': 1}) for x in (4.0, 11.0, 18.4, 32.0, 40.0)], [(25.4, 1.4, U + 2.2)], th=.3, step=3.0, rev='shdoor')
    slab(s, 'u', -X + th - .1, X - th + .1, -Y + th - .1, HY + .02, U, 'floor', 'whitel', 6, 1); b = MB(); quad(b, [(-X + .05, -Y + .05, EA + .3), (X - .05, -Y + .05, EA + .3), (X - .05, HY + .3, EA + .3), (-X + .05, HY + .3, EA + .3)], 'ballast', cell=2); quad(b, [(-X + .05, HY + .3, EA + .1), (X - .05, HY + .3, EA + .1), (X - .05, -Y + .05, EA + .1), (-X + .05, -Y + .05, EA + .1)], 'whitel', cell=2); s.put(b, 'kf', 'fixed', 'concrete', [box(0, (HY - Y) / 2, EA + .2, X, (HY + Y) / 2, .1)]); [parapet(s, 'pp' + k, M, L, EA + .3, [(a, L - a, .8)], 'shred', .3) for k, M, L, a in (('s', S_, W, 0), ('e', E_, HY + Y, .3), ('o', T(-X, HY, rz=-90), HY + Y, .3))]
    [inwall(s, f'u{i}', T(x, -Y + th, rz=90), HY + Y - th, U, EA + .1, [(p, 1.2, 2.2)], 'shcream', 'greenl', .14, i) for i, (x, p) in enumerate(((-9.0, 5.8), (8.5, 5.4)))]
    # iron stairs: in the hall and outside in the east
    irons(s, 'rp', T(-4.6, HY + .75, F) @ T(rz=-90), 1.2, U - F, 18, .28); grate(s, 'ta', .42, 4.0, HY + .02, HY + 1.5, U, ((3.9, HY + 1.4), (.6, HY + 1.4)), 'ne'); irons(s, 'rq', T(X + .85, -Y + 7.75, 0) @ T(rz=180), 1.2, U, 19, .27); grate(s, 'tb', X + .02, X + 1.6, -Y + .6, -Y + 2.62, U, ((X + 1.5, -Y + .7), (X + 1.5, -Y + 2.5)), 'es')
    # workshop: benches, lathe, wheels, a hoist; office: desks, cupboards, the big board with the lines
    for i, x in enumerate((-20.6, 5.0, 16.6)): b = MB(); O = T(x, -Y + th + .45, F); ybox(b, -1.6, 1.6, -.4, .4, .8, .9, 'planks', O); [ybox(b, sx * 1.4 - .06, sx * 1.4 + .06, sy * .3 - .06, sy * .3 + .06, 0, .8, 'greywood' if False else 'planks', O) for sx in (-1, 0, 1) for sy in (-1, 1)]; ybox(b, -1.5, 1.5, -.34, .34, .3, .34, 'planks', O); ybox(b, -.9, -.6, .1, .42, .9, 1.16, 'iron', O); [b.box((q.uniform(-.4, 1.4), q.uniform(-.25, .25), .95), (q.uniform(.1, .3), .06, .06), 'steel', (0, 0, q.uniform(0, 180)), M=O) for _ in range(5)]; s.put(b, f'penkki{i}', 'panel', 'wood', [mbox(O, (0, 0, .85), (1.6, .4, .06)), mbox(O, (0, 0, .4), (1.5, .3, .4))], inner=True, hp=60)
    b = MB(); O = T(-13.4, -10.0, F); [ybox(b, g * 1.0 - .22, g * 1.0 + .22, -.35, .35, 0, .75, 'greypaint', O, ch=.02) for g in (-1, 1)]; ybox(b, -1.3, 1.3, -.28, .28, .75, .92, 'greypaint', O, ch=.02); ybox(b, -1.3, -.7, -.3, .3, .92, 1.4, 'greypaint', O, ch=.04); b.lathe([(0, 0), (.24, 0), (.24, .12), (.05, .13), (.05, 1.2), (0, 1.2)], 'steel', 14, M=O @ T(-.7, 0, 1.16) @ T(ry=90)); ybox(b, .7, 1.1, -.18, .18, .92, 1.25, 'greypaint', O, ch=.02); s.put(b, 'sorvi', 'fixed', 'steel', [mbox(O, (0, 0, .7), (1.3, .33, .7))], inner=True)
    def axle(id, x, y, rz): b = MB(); O = T(x, y, F, rz=rz); [b.lathe([(0, -.05), (.36, -.05), (.39, -.02), (.39, .03), (.33, .06), (.1, .05), (.1, .1), (0, .1)], 'steel', 16, M=O @ T(0, g * .74, .39, rx=-90 * g)) for g in (-1, 1)]; b.tube([(0, -.74, .39), (0, .74, .39)], .06, 'iron', 8, M=O); s.put(b, id, 'fixed', 'steel', [mbox(O, (0, 0, .39), (.3, .8, .39))], inner=True)
    [axle(f'aks{i}', x, y, r) for i, (x, y, r) in enumerate(((-17.4, -9.2, 4), (-16.3, -9.4, -3), (10.6, -9.6, 85), (20.4, 6.9, 2), (19.4, 7.0, -4), (-20.4, 6.9, 0), (-19.2, 6.8, 8)))]
    b = MB(); [ybox(b, x - .12, x + .12, y - .4, y + .4, F, F + .5 + .18 * (k % 2), 'planks', None) for k, (x, y) in enumerate(((-14.6, .3), (-14.0, .3), (14.2, 6.9), (14.8, 6.9)))]; s.put(b, 'pukit', 'panel', 'wood', [box(-14.3, .3, F + .3, .45, .4, .3), box(14.5, 6.9, F + .3, .45, .4, .3)], inner=True, hp=90)
    goods(s, 'tav', [('barrel', 21.6, -9.0, F, 1), ('barrel', 21.7, -10.0, F, 2), ('crate', 19.4, -13.4, F, 3), ('crate', -10.4, -13.6, F, 5), ('barrel', -21.8, .3, F, 4), ('crate', 21.6, 13.4, F, 6), ('barrel', -21.8, 13.2, F, 3)]); shelf(s, 'hylly0', -5.4, HY - .32, F, 1.6, 2.0, 180, 4, 'goods', 'darkwood'); shelf(s, 'hylly1', 9.2, HY - .32, F, 1.6, 2.0, 180, 4, 'goods', 'darkwood')
    [desk(s, f'ds{i}', x, y, U, 1.5, .8, r, on=on) for i, (x, y, r, on) in enumerate(((-19.4, -10.2, 90, (('lamp', .4, .2), ('books', -.4, .1))), (-14.4, -11.8, 0, (('type', 0, .1),)), (-2.0, -11.6, 0, (('radio', .3, .2),)), (4.6, -10.8, 90, (('lamp', .4, .1),)), (14.0, -11.4, 0, (('type', .2, .1),)), (19.0, -10.4, 90, (('books', .2, .1),))))]; [chair(s, f'ch{i}', x, y, U, r, t) for i, (x, y, r, t) in enumerate(((-18.5, -10.2, 90, 0), (-14.4, -10.8, 5, 0), (-2.0, -10.5, 0, 88), (5.4, -10.8, 95, 0), (14.2, -10.4, -10, 0)))]; [cupboard(s, f'kp{i}', x, -Y + th + .32, U, 0, 1.3, 2.0, 'darkwood') for i, x in enumerate((-11.4, -6.2, 6.8, 11.4))]
    b = MB(); M = T(-3.0, -Y + th, rz=180); ybox(b, -2.2, 2.2, -.05, 0, U + .9, U + 2.6, 'darkwood', M); ybox(b, -2.1, 2.1, -.06, -.05, U + 1.0, U + 2.5, 'papers', M); [tubes(b, [(-2 + k * .5 + .2 * math.sin(j + k), -.07, U + 1.1 + .33 * j) for j in range(5)], ('tramg', 'shred', 'glazeb', 'goldp')[k % 4], .012, M) for k in range(8)]; s.put(b, 'taulu', 'window', 'wood', [mbox(M, (0, -.03, U + 1.75), (2.2, .04, .85))], inner=True, ghost=True, hp=20) if False else None
    n = 0
    for x, y, z in [(-X + BW * (i + .5), y, EA + (.9 if y == TR[1] else -.3)) for i in (0, 2, 4, 6) for y in TR] + [(-17, -10.8, U - .7), (-6, -10.8, U - .7), (5, -10.8, U - .7), (16, -10.8, U - .7), (-17, -11, EA - .6), (-3, -11, EA - .6), (15, -11, EA - .6)]: bulb(s, x, y, z, id=f'lamp{n}', shade='enamel'); n += 1
    b = MB(); [quad(b, [(PX[0] + 3.0 * i, y + g * .592, F - .55), (PX[0] + 3.0 * i + .5, y + g * .592, F - .55), (PX[0] + 3.0 * i + .5, y + g * .592, F - .3), (PX[0] + 3.0 * i, y + g * .592, F - .3)][:: 1 if g > 0 else -1], 'tubewhite', cell=9) for y in TR for g in (-1, 1) for i in range(1, 6)]; s.put(b, 'kuoppavalot', 'window', 'glass', [box(PX[0] + 3.0 * i + .25, y + g * .59, F - .42, .25, .01, .12) for y in TR for g in (-1, 1) for i in range(1, 6)], inner=True, ghost=True, hp=9000)
    b = MB(); B = [box(0, y, F / 2 - .7, X + .05, .25, F / 2 + .695) for y in (-Y + .2, Y - .2)] + [box(x, 0, F / 2 - .7, .25, Y, F / 2 + .695) for x in (-X + .2, X - .2)]; o_, t2 = .05, th + .02; [ybox(b, *r, -1.4, F - .002, 'granite') for r in ((-X - o_, X + o_, -Y - o_, -Y + t2), (X - t2, X + o_, -Y + t2, Y - t2), (-X - o_, X + o_, Y - t2, Y + o_), (-X - o_, -X + t2, -Y + t2, Y - t2))]
    for y in TR: r = [(-X - 2.4, y - 2.2, -.02), (-X - o_, y - 2.2, F - .004), (-X - o_, y + 2.2, F - .004), (-X - 2.4, y + 2.2, -.02)]; quad(b, r[::-1] if False else [r[0], r[1], r[2], r[3]], 'concrete', cell=1.2); [b.add([(-X - 2.4, y + g * 2.2, -.3), (-X - o_, y + g * 2.2, -.3), (-X - o_, y + g * 2.2, F - .004), (-X - 2.4, y + g * 2.2, -.02)], [(0, 1, 2, 3) if g < 0 else (3, 2, 1, 0)], [[(0, 0), (2.4, 0), (2.4, .6), (0, .3)]], 'concrete', False) for g in (-1, 1)]; B.append(mbox(T(-X - 1.2, y, F / 2 - .02) @ T(ry=-math.degrees(math.atan2(F, 2.35))), (0, 0, -.1), (1.2, 2.2, .1)))
    def st(M, x, w): ybox(b, x - w / 2 - .2, x + w / 2 + .2, -.4, 0, -.1, F * .52, 'granite', M); B.append(mbox(M, (x, -.2, .03), (w / 2 + .2, .2, F * .4)))
    for M, x, w in ((T(-X, HY, rz=-90), 1.7, 1.4), (E_, 6.0, 1.4), (T(X, HY, rz=90), 7.3, 1.6), (T(X, HY, rz=90), 20.3, 1.4), (N_, BW * 2.5, 2.0), (N_, BW * 6.5, 2.0), (S_, 14.6, 2.8), (S_, 32.0, 1.5)): st(M, x, w)
    s.put(b, 'base', 'fixed', 'rock', B); rubble(Always(s), 'rub0', -X + BW * 5.5, RY + 6, 4.6, 3.6, .7, ('tin', 'planks', 'brick'), F, 24, 5); return s
if __name__ == '__main__': main('shvarikko', [sh_varikko])
