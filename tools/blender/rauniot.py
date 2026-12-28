"""Burnt-out workers' houses at the steel works: four floors, 11 m deep, in sections of 12 m. A section is whole ('w'), has the stairs ('s'), has lost its front ('o': rooms open like shelves) or has come down to a stump with a slope of rubble one can walk up ('r').
Run: FF_SUMMER=1 tools/blender/build.sh rauniot.py rauniot"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from teras import *
from kit import grid, rock
SW, D2, F0, SH, TH = 12.0, 5.5, .5, 3.2, .42; ZK = [F0 + SH * k for k in range(5)]; WIN = (.85, 2.15, .9, 2.4)
PAINT = [('palod2', 'palow'), ('palog', 'palow'), ('palov', 'palow'), ('palor', 'palow')]
def knots(K, rough, seed):
    """Upper edge of a broken wall: straight between the knots, ragged where it is lower than the full height."""
    q = random.Random(seed); ph = [q.uniform(0, 9) for _ in range(3)]; full = max(h for _, h in K)
    def f(x):
        for (a, h), (e, g) in zip(K, K[1:]):
            if x <= e: h = h + (g - h) * (x - a) / max(1e-6, e - a); break
        else: h = K[-1][1]
        d = full - h; return h if d < .02 else h + min(1, d) * rough * (math.sin(x * 2.9 + ph[0]) * .6 + math.sin(x * 6.7 + ph[1]) * .45 + math.sin(x * 13.1 + ph[2]) * .25)
    f.full = full; f.K = K; return f
def wallx(b, B, M, x0, x1, z0, top, holes, th, front, back, cuts=(), end=(True, True), sill='trimstone'):
    """Wall from x0 to x1 with openings (a, e, z, t) and any upper edge. front(b, a, e, za, zb, ta, tb) and back(...) draw the two faces."""
    h = th / 2; xs = {x0, x1, *[min(x1, max(x0, v)) for o in holes for v in o[:2]], *[c for c in cuts if x0 < c < x1]}
    for (a, ha), (e, he) in zip(top.K, top.K[1:]):
        if min(ha, he) < top.full - .02: xs |= {min(x1, max(x0, a + (e - a) * i / max(1, round((e - a) / .5)))) for i in range(max(1, round((e - a) / .5)) + 1)}
    xs = sorted(xs); xs = [x for i, x in enumerate(xs) if i == 0 or x - xs[i - 1] > .02]; run = None
    def flush():
        nonlocal run
        if run: a, e, r = run; [B.append(mbox(M, ((a + e) / 2, 0, (za + zb) / 2), ((e - a) / 2, h, (zb - za) / 2))) for za, zb in r if zb - za > .05]
        run = None
    for a, e in zip(xs, xs[1:]):
        m = (a + e) / 2; ta, te = top(a), top(e); H = sorted([o for o in holes if o[0] < m < o[1]], key=lambda o: o[2]); z = z0; r = []
        for o in [*H, None]:
            lim = o[2] if o else 1e9; ua, ue = min(ta, lim), min(te, lim)
            if max(ua, ue) > z + .02:
                ua, ue = max(ua, z), max(ue, z); front(b, a, e, z, ua, ue); back(b, a, e, z, ua, ue); r.append((round(z, 3), round((ua + ue) / 2, 3)))
                if o is None or max(ta, te) < lim: b.add([(a, -h, ua), (e, -h, ue), (e, h, ue), (a, h, ua)], [(0, 1, 2, 3)], [[(a, 0), (e, 0), (e, th), (a, th)]], 'brick', M=M)
            if o is None or max(ta, te) <= lim: break
            z = o[3]
            if max(ta, te) <= z: break
        flat = abs(ta - top.full) < .02 and abs(te - top.full) < .02
        if run and flat and run[2] == r and abs(run[1] - a) < 1e-6: run = (run[0], e, r)
        else: flush(); run = (a, e, r)
    flush()
    for a, e, z, t in holes:
        ta, te = top(a), top(e)
        if z <= z0 + .02: pass
        elif min(ta, te) > z: b.add([(a, -h, z), (e, -h, z), (e, h, z), (a, h, z)], [(0, 1, 2, 3)], [[(a, 0), (e, 0), (e, th), (a, th)]], sill, M=M)
        for x, sg, hh in ((a, 1, ta), (e, -1, te)):
            u = min(t, hh)
            if u > z + .02: v = [(x, -h, z), (x, h, z), (x, h, u), (x, -h, u)]; v = v[::-1] if sg > 0 else v; v = v[::-1]; b.add(v, [(0, 1, 2, 3)], [[(p[1], p[2]) for p in v]], 'palow', M=M)
        if min(ta, te) > t + .02: b.add([(a, h, t), (e, h, t), (e, -h, t), (a, -h, t)], [(0, 1, 2, 3)], [[(a, 0), (e, 0), (e, th), (a, th)]], 'palow', M=M)
    for x, sg, on in ((x0, -1, end[0]), (x1, 1, end[1])):
        if on and top(x) > z0 + .02: v = [(x, -h, z0), (x, h, z0), (x, h, top(x)), (x, -h, top(x))]; v = v if sg > 0 else v[::-1]; b.add(v, [(0, 1, 2, 3)], [[(p[1], p[2]) for p in v]], 'brick', M=M)
def band(a, e, z, ua, ue, c0, c1):
    """The part of a strip of wall (level foot z, sloping top ua..ue) between two heights, as a clean polygon."""
    P = [(a, z), (e, z), (e, ue), (a, ua)]
    for lim, sg in ((c0, 1), (c1, -1)):
        Q = []
        for p, r in zip(P, P[1:] + P[:1]):
            i, j = (p[1] - lim) * sg >= 0, (r[1] - lim) * sg >= 0
            if i: Q.append(p)
            if i != j: k = (lim - p[1]) / (r[1] - p[1]); Q.append((p[0] + (r[0] - p[0]) * k, lim))
        P = Q
        if len(P) < 3: return []
    P = [p for i, p in enumerate(P) if math.dist(p, P[i - 1]) > 1e-4]; return P if len(P) > 2 and max(p[1] for p in P) - min(p[1] for p in P) > .004 else []
def facade(seed, tone):
    """Plaster with soot round every window: the picture is as wide as one window and as high as one storey."""
    q = random.Random(seed); pick = []
    for _ in range(40): long = q.random() < .45; k = q.choice('ab'); pick.append([(k if long else q.choice('ccd'), long and 0 or q.random() < .5) for _ in range(6)])  # a long tongue of soot goes on into the picture above it, so there the same one stands
    def f(b, a, e, z, ua, ue):
        i = int(((a + e) / 2) // 3); v = lambda z: (z - F0) / SH; h = TH / 2; cuts = [z] + [c for c in ZK if z + .01 < c < max(ua, ue) - .01] + [1e9]
        for c0, c1 in zip(cuts, cuts[1:]):
            k, mir = pick[i % 40][max(0, min(5, int((c0 - F0 + .01) // SH) + 1))]; u = lambda x: (1 - (x - 3 * i) / 3) if mir else (x - 3 * i) / 3; P = band(a, e, z, ua, ue, c0, c1); P and b.add([(X, -h, Z) for X, Z in P], [tuple(range(len(P)))], [[(u(X), v(Z)) for X, Z in P]], f'noki{k}{tone}', M=f.M)
    return f
def inside(h, M, paint=None, sg=1):
    """Painted walls: oil paint up to a man's breast, whitewash above it. Another colour on every floor."""
    def f(b, a, e, z, ua, ue):
        cuts = [z]; [cuts.extend((zk, zk + 1.45)) for zk in ZK]; cuts = sorted(c for c in cuts if z <= c < max(ua, ue) - .02); cuts.append(1e9)
        for c0, c1 in zip(cuts, cuts[1:]):
            k = max(0, min(3, int((c0 - F0 + .01) // SH))); W = paint or PAINT[k]; mt = W[0] if c0 < ZK[k] + 1.44 else W[1]; P = band(a, e, z, ua, ue, c0, c1)
            if P: P = P[::-1] if sg > 0 else P; b.add([(X, sg * h, Z) for X, Z in P], [tuple(range(len(P)))], [[(X, Z) for X, Z in P]], mt, M=M)
    return f
def slab_(b, B, x0, x1, ya, yb, z, q, top='floor', step=1.0, rebar=True, th=.24):
    """Floor from the ragged edge ya(x) to yb(x), both functions; the edges show the concrete and its iron."""
    n = max(1, round((x1 - x0) / step)); X = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    for a, e in zip(X, X[1:]):
        p = [(a, ya(a)), (e, ya(e)), (e, yb(e)), (a, yb(a))]
        if min(p[2][1] - p[1][1], p[3][1] - p[0][1]) < .12: continue
        b.add([(x, y, z) for x, y in p], [(0, 1, 2, 3)], [[(y, x) for x, y in p]], top); b.add([(x, y, z - th) for x, y in p[::-1]], [(0, 1, 2, 3)], [[(x, y) for x, y in p[::-1]]], 'palow')
        for (u, v), sg in (((p[0], p[1]), 1), ((p[2], p[3]), 1)): b.add([(*u, z - th), (*v, z - th), (*v, z), (*u, z)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, th), (0, th)]], 'concrete')
        lo, hi = (p[0][1] + p[1][1]) / 2, (p[2][1] + p[3][1]) / 2; B.append(box((a + e) / 2, (lo + hi) / 2, z - th / 2, (e - a) / 2 + .005, (hi - lo) / 2, th / 2))
        if rebar and ya.broken:
            for j in range(3): x = a + (e - a) * (j + .5) / 3; y = ya(x); l = q.uniform(.15, .75); b.tube([(x, y + .1, z - .13), (x + q.uniform(-.05, .05), y - l * .5, z - .13 - l * .08), (x + q.uniform(-.15, .15), y - l, z - .13 - l * q.uniform(.2, .7))], .011, 'rust', 4, caps=False)
    for x, sg in ((x0, -1), (x1, 1)): v = [(x, ya(x), z - th), (x, yb(x), z - th), (x, yb(x), z), (x, ya(x), z)]; v = v if sg > 0 else v[::-1]; b.add(v, [(0, 1, 2, 3)], [[(p[1], p[2]) for p in v]], 'concrete')
def line(v, broken=False): f = lambda x: v; f.broken = broken; return f
def raggededge(base, amp, seed, cap=None):
    q = random.Random(seed); ph = [q.uniform(0, 9) for _ in range(3)]; f = lambda x: min(cap if cap is not None else 9, base + amp * (.6 * math.sin(x * .55 + ph[0]) + .3 * math.sin(x * 1.7 + ph[1]) + .22 * math.sin(x * 4.1 + ph[2]))); f.broken = True; return f
def heap(b, B, x, y, w, d, h, seed, stuff=('brick', 'palob', 'concrete'), n=40, mat='tiilimurska', z=0):
    """Rubble heap, round, that one can walk over."""
    q = random.Random(seed); f = lambda X, Y: h * max(0, 1 - math.hypot((X - x) / (w / 2), (Y - y) / (d / 2)) ** 1.8); grid(b, x - w / 2 - .2, x + w / 2 + .2, y - d / 2 - .2, y + d / 2 + .2, lambda X, Y: z + f(X, Y) - .14 * (f(X, Y) < .02) + .09 * nz(X * 2 + seed, Y * 2) * min(1, f(X, Y) * 4), mat, max(6, int(w / .45)), max(5, int(d / .45)))
    for _ in range(n): a, r = q.uniform(0, 6.28), q.uniform(0, 1.05) ** .6; X, Y = x + math.cos(a) * r * w / 2, y + math.sin(a) * r * d / 2; big = q.random() < .16; b.box((X, Y, z + f(X, Y) + .03), (q.uniform(.4, .9), q.uniform(.3, .5), q.uniform(.12, .22)) if big else (.25, .12, .075), q.choice(stuff), (q.uniform(-28, 28), q.uniform(-28, 28), q.uniform(0, 180)), ch=.02 if big else 0)
    for k, t in ((.92, .2), (.72, .5), (.48, .78)): B.append(box(x, y, z + h * t / 2, w / 2 * k * .82, d / 2 * k * .82, h * t / 2))
def block(name, plan, tone, seed, balconies=()):
    s = Set(name); s.sky = .95; n = len(plan); L = SW * n; o = -L / 2; q = random.Random(seed); FULL = ZK[4] + .3; M0 = T(o, -D2 + TH / 2, 0); M1 = T(o + L, D2 - TH / 2, 0, 0, 0, 180)
    # upper edges of the front and the back
    kf, kb = [], []
    for i, c in enumerate(plan):
        a, e = i * SW, (i + 1) * SW
        kf += {'w': [(a, FULL), (e, FULL)], 's': [(a, FULL), (e, FULL)], 'o': [(a + .1, FULL - 1.5 if i and plan[i - 1] != 'o' else 2.2), (a + 1.7, 3.6), (a + 3.2, 1.5), (e - 3.5, 1.1), (e - 1.5, 4.2), (e - .1, FULL - 2.5 if i + 1 < n and plan[i + 1] != 'o' else 3.0)], 'r': [(a + .1, FULL - 3), (a + 1.3, 5.4), (a + 3, 2.4), (a + 8, .9), (e, 1.4)] if not i == 0 else [(a, 1.4), (a + 4, .9), (e - 3, 2.4), (e - 1.3, 5.4), (e - .1, FULL - 3)]}[c]
        kb += {'w': [(a, FULL), (e, FULL)], 's': [(a, FULL), (e, FULL)], 'o': [(a, FULL), (e, FULL)] if 0 < i < n - 1 else ([(a, 8.2), (a + 3, 10.5), (a + 6, FULL), (e, FULL)] if i == 0 else [(a, FULL), (e - 6, FULL), (e - 3, 10.2), (e, 7.6)]), 'r': [(a, FULL), (a + 1.5, 9.6), (a + 4, 6.6), (a + 7.5, 5.9), (e, 3.2)] if i else [(a, 3.2), (a + 4.5, 5.9), (a + 8, 6.6), (e - 1.5, 9.6), (e, FULL)]}[c]
    fix = lambda K: [p for i, p in enumerate(K) if i == 0 or p[0] > K[i - 1][0] + .005 or p[1] != K[i - 1][1]]; order = lambda K: sorted(((round(max(0, min(L, x)), 3) + i * 1e-4, h) for i, (x, h) in enumerate(K))); tf = knots(order(fix(kf)), .35, seed); tb_ = knots(order([(L - x, h) for x, h in fix(kb)][::-1]), .4, seed + 1); tf.full = tb_.full = FULL
    # openings
    def holes(back):
        H = []
        for i in range(4 * n):
            sec = plan[(4 * n - 1 - i if back else i) // 4]; j = i % 4
            for k in range(4):
                if k == 0 and sec == 's' and j == (2 if back else 1): H.append((3 * i + .85, 3 * i + 2.15, F0, F0 + 2.4)); continue
                H.append((3 * i + WIN[0], 3 * i + WIN[1], ZK[k] + (0 if not back and (i, k) in balconies else WIN[2]), ZK[k] + WIN[3]))  # doors lead out to the balconies
        return H
    for j, (M, top, back) in enumerate(((M0, tf, False), (M1, tb_, True))):
        for i in range(n):
            a, e = i * SW, (i + 1) * SW; b = MB(); B = []; fr = facade(seed + 7 * j, tone); fr.M = M; wallx(b, B, M, a, e, F0, top, [h for h in holes(back) if a <= h[0] < e], TH, fr, inside(TH / 2, M), end=(i == 0, i == n - 1))
            quad(b, [(a, -TH / 2 - .06, -.6), (e, -TH / 2 - .06, -.6), (e, -TH / 2 - .06, F0 - .04), (a, -TH / 2 - .06, F0 - .04)], 'concrete', M, cell=9); quad(b, [(a, -TH / 2 - .06, F0 - .04), (e, -TH / 2 - .06, F0 - .04), (e, TH / 2, F0), (a, TH / 2, F0)], 'concrete', M, cell=9); B.append(mbox(M, ((a + e) / 2, -.03, F0 / 2 - .3), (SW / 2, TH / 2 + .03, F0 / 2 + .3)))
            x0 = a
            while x0 < e:  # cornice where the wall still has its full height
                if min(top(x0), top(min(L, x0 + 3))) > FULL - .02 and top(x0 + 1.5) > FULL - .02: b.box((x0 + 1.5, -TH / 2 - .1, FULL - .22), (3, .24, .3), 'palow', M=M, grain=0)
                x0 += 3
            for x in np.arange(a + 1.5, e, 3):  # rusty radiators under a few windows, seen from the yard where the front is gone
                for k in range(4):
                    if q.random() < .3 and top(x) > ZK[k] + .85: [b.box((x - .45 + r * .1, TH / 2 + .1, ZK[k] + .42), (.07, .12, .6), 'rust', M=M) for r in range(10)]
            s.put(b, f'{"nb"[0] if back else "s"}{i}', 'fixed', 'brick', B)
    # cross walls: one at each end and one between two sections
    for i in range(n + 1):
        l, r = plan[i - 1] if i else None, plan[i] if i < n else None; ends = l is None or r is None; near = 'r' if 'r' in (l, r) else 'o' if 'o' in (l, r) else 'w'; x = o + i * SW + (TH / 2 if i == 0 else -TH / 2 if i == n else 0); M = T(x, -D2 + TH, 0, 0, 0, 90); W = 2 * D2 - 2 * TH; hf, hb = tf(i * SW if i < n else L - .01), tb_(L - i * SW if i else L - .01)
        K = [(0, FULL), (W, FULL)] if near == 'w' and not ends else [(0, hf), (W * .5, max(hf, hb) if not ends else (hf + hb) / 2 + .8), (W, hb)] if ends else [(0, max(hf - .5, 2)), (1.6, FULL - 2.2), (3.6, FULL), (W, FULL)] if near == 'o' else [(0, max(hf - .3, 2)), (2.4, FULL - 3.4), (5, FULL - .8), (W, hb)]
        tp = knots([(a + j * 1e-4, h) for j, (a, h) in enumerate(K)], .3, seed + 20 + i); tp.full = FULL; b = MB(); B = []; H = [] if ends else [(6.45, 7.55, ZK[k], ZK[k] + 2.15) for k in range(4)]; H += [(2.2, 3.2, ZK[k], ZK[k] + 2.1) for k in range(1, 3)] if not ends and near != 'r' else []
        if ends and (l or r) in ('w', 's'): H += [(2.0, 3.3, ZK[k] + .9, ZK[k] + 2.4) for k in range(4)]
        out = facade(seed + 31 + i, tone)
        def plain(b, a, e, z, ua, ue, M=M): h = TH / 2; b.add([(a, -h, z), (e, -h, z), (e, -h, ue), (a, -h, ua)], [(0, 1, 2, 3)], [[(a, z), (e, z), (e, ue), (a, ua)]], 'palot', M=M)
        out.M = M; h = TH / 2; fI, bI = inside(h, M, sg=-1), inside(h, M); wallx(b, B, M, 0, W, F0 - .3, tp, H, TH, fI if i < n else plain, bI if i else (lambda b, a, e, z, ua, ue, M=M: b.add([(e, TH / 2, z), (a, TH / 2, z), (a, TH / 2, ua), (e, TH / 2, ue)], [(0, 1, 2, 3)], [[(e, z), (a, z), (a, ua), (e, ue)]], 'palot', M=M)), end=(False, False)); s.put(b, f'x{i}', 'fixed', 'brick', B)
    # inside of every section
    for i, c in enumerate(plan):
        a, e = o + i * SW + (TH if i == 0 else TH / 2), o + (i + 1) * SW - (TH if i == n - 1 else TH / 2); x0 = o + i * SW; f, k_ = -D2 + TH, D2 - TH; b = MB(); B = []; b.add([(a, f, F0), (e, f, F0), (e, k_, F0), (a, k_, F0)], [(0, 1, 2, 3)], [[(a, f), (e, f), (e, k_), (a, k_)]], 'concrete'); B.append(box((a + e) / 2, 0, F0 / 2 - .3, (e - a) / 2, D2 - TH, F0 / 2 + .3)); s.put(b, f'g{i}', 'fixed', 'concrete', B)
        far = i > 0  # which side of a stump has fallen: the one away from the other sections
        SPY = .5; b = MB(); B = []; Ms = T(a, SPY, 0); W = e - a; tsp = {'w': [(0, ZK[4]), (W, ZK[4])], 's': [(0, ZK[4]), (W, ZK[4])], 'o': [(0, ZK[4] - .4), (W, ZK[4] - .4)], 'r': [(0, 9), (3, 6.3), (6, 3.3), (W, 2.2)] if far else [(0, 2.2), (W - 6, 3.3), (W - 3, 6.3), (W, 9)]}[c]; ts = knots(tsp, .3, seed + 40 + i); ts.full = ZK[4]
        Hs = [(1.6, 2.7, ZK[k], ZK[k] + 2.1) for k in range(4)] + [(8.4, 9.5, ZK[k], ZK[k] + 2.1) for k in range(4)] if c != 's' else [(1.0, 2.1, ZK[k], ZK[k] + 2.1) for k in range(4)] + [(7.6, 9.2, ZK[k], ZK[k] + 2.1) for k in range(4)]
        wallx(b, B, Ms, 0, W, F0, ts, Hs, .2, inside(.1, Ms, sg=-1), inside(.1, Ms), end=(False, False)); s.put(b, f'm{i}', 'fixed', 'brick', B)
        for k in range(1, 4):  # floors
            z = ZK[k]; b = MB(); B = []; tops = ('floor', 'planks', 'floor')[k - 1]
            if c == 'r':
                if k > 2: continue
                lim = 6.4 if k == 1 else 2.6; xa, xe = (a, a + lim) if far else (e - lim, e); slab_(b, B, xa, xe, raggededge(f + .5 + k * .6, 1.0, seed + 60 + i + k, SPY - .5), line(SPY - .1), z, q, tops, .8); slab_(b, B, xa, xe, line(SPY + .1), line(k_), z, q, tops, .8, False)
            else:
                fr = raggededge(f + 1.2 + .75 * k, .9, seed + 50 + i * 5 + k, SPY - .6) if c == 'o' else line(f)
                slab_(b, B, a, e, fr, line(SPY - .1), z, q, tops, 1.0)
                if c == 's': slab_(b, B, a, x0 + 2.2, line(SPY + .1), line(k_), z, q, 'concrete', 3, False); slab_(b, B, x0 + 2.2, x0 + 6.0, line(SPY + .1), line(2.4), z, q, 'concrete', 4, False); slab_(b, B, x0 + 6.0, e, line(SPY + .1), line(k_), z, q, 'concrete', 3, False)
                else: slab_(b, B, a, e, line(SPY + .1), line(k_), z, q, 'concrete', 3, False)
            s.put(b, f'f{i}{k}', 'fixed', 'concrete', B)
        if c in 'wo':  # a room wall in the front half
            b = MB(); B = []; Mr = T(x0 + 6.05, f, 0, 0, 0, 90); Lr = SPY - .1 - f
            for k in range(4):
                g = 0 if c == 'w' else min(Lr - 1.6, 1.6 + .75 * k) if k else 2.4
                if c == 'w' or Lr - g > 1.2: tr = knots([(0, ZK[k] + SH - .24), (Lr, ZK[k] + SH - .24)] if c == 'w' or k == 0 and False else [(0, ZK[k] + .3), (g + .01, ZK[k] + .5), (g + .9, ZK[k] + SH - .26), (Lr, ZK[k] + SH - .24)], .25, seed + 70 + k); wallx(b, B, Mr, g, Lr, ZK[k], tr, [(Lr - 1.35, Lr - .3, ZK[k], ZK[k] + 2.1)], .16, inside(.08, Mr, sg=-1), inside(.08, Mr), end=(True, False))
            s.put(b, f'r{i}', 'fixed', 'brick', B)
        if c == 's':  # two flights to every floor
            for k in range(3):
                z = ZK[k]; b = MB(); B = []; h = SH / 20; run = .28
                for lane, (ya, yb), sg, zz in ((0, (2.45, 3.68), 1, z), (1, (3.80, 5.06), -1, z + SH / 2)):
                    xs = x0 + 2.2 if sg > 0 else x0 + 2.2 + 9 * run
                    for t in range(10 if sg < 0 else 10):
                        if t == 9: continue
                        x = xs + sg * (t + .5) * run; ybox(b, x - run / 2 - .015, x + run / 2 + .015, ya, yb, zz + (t + 1) * h - .05, zz + (t + 1) * h, 'concrete'); b.box((xs + sg * t * run + sg * .012, (ya + yb) / 2, zz + (t + .5) * h - .02), (.03, yb - ya, h), 'concrete'); B.append(box(x, (ya + yb) / 2, zz + (t + 1) * h - .08, run / 2 + .012, (yb - ya) / 2, .08))
                    p0, p1 = (xs, zz), (xs + sg * 9 * run, zz + 9 * h); [b.add([(p0[0], y, p0[1] - .02), (p1[0], y, p1[1] - .02), (p1[0], y, p1[1] - .2), (p0[0], y, p0[1] - .2)][::(1 if (y == yb) == (sg > 0) else -1)], [(0, 1, 2, 3)], [[(0, 0), (3, 0), (3, .2), (0, .2)]], 'concrete') for y in (ya, yb)]; v = [(p0[0], ya, p0[1] - .2), (p0[0], yb, p0[1] - .2), (p1[0], yb, p1[1] - .2), (p1[0], ya, p1[1] - .2)]; b.add(v if sg > 0 else v[::-1], [(0, 1, 2, 3)], [[(u[0], u[1]) for u in (v if sg > 0 else v[::-1])]], 'palow')
                xl = x0 + 2.2 + 9 * run; ybox(b, xl, x0 + 6.0, 2.4, k_ + .01, z + SH / 2 - .2, z + SH / 2, 'concrete'); B.append(box((xl + x0 + 6.0) / 2, (2.4 + k_) / 2, z + SH / 2 - .1, (x0 + 6.0 - xl) / 2, (k_ - 2.4) / 2, .1)); yb = 3.74
                [b.tube([(x0 + 2.2, yb, z + .9), (xl, yb, z + SH / 2 + .9), (xl + .02, yb, z + SH / 2 + .9), (x0 + 2.25, yb, z + SH + .9)], .022, 'rust', 5, caps=False)]; [b.tube([(x0 + 2.2 + t * 9 * run, yb, z + t * SH / 2 - .02), (x0 + 2.2 + t * 9 * run, yb, z + SH - t * SH / 2 + .9)], .012, 'rust', 4, caps=False) for t in (.1, .5, .9)]; s.put(b, f't{i}{k}', 'fixed', 'concrete', B)
            b = MB(); z = ZK[3]; [b.tube([(x0 + 2.2, 2.42, z + h), (x0 + 6.0, 2.42, z + h)], .022, 'rust', 5, caps=False) for h in (.5, .98)]; [b.tube([(x, 2.42, z), (x, 2.42, z + .98)], .022, 'rust', 5, caps=False) for x in (x0 + 3.2, x0 + 4.6, x0 + 6.0)]; s.put(b, f'v{i}', 'fixed', 'steel', [box(x0 + 4.6, 2.42, z + .75, 1.4, .03, .25)])
            b = MB(); xd = x0 + 4.5; [ybox(b, xd - .9, xd + .9, -D2 - .35 * (2 - j) - .1, -D2 + .05, -.3, F0 * (j + 1) / 3, 'concrete') for j in range(2)]; xb = o + L - (( n - 1 - i) * SW + 7.5); [ybox(b, xb - .9, xb + .9, D2 - .05, D2 + .35 * (2 - j) + .1, -.3, F0 * (j + 1) / 3, 'concrete') for j in range(2)]; s.put(b, f'd{i}', 'fixed', 'concrete', [box(xx, sy * (D2 + .175 * (2 - j)), F0 * (j + 1) / 6 - .15, .9, .175 * (2 - j) + .05, F0 * (j + 1) / 6 + .15) for xx, sy in ((xd, -1), (xb, 1)) for j in range(2)])
        if c == 'o': b = MB(); B = []; heap(b, B, x0 + 5.6, -D2 - .9, 10.5, 5.6, 1.35, seed + 90 + i, n=60); heap(b, B, x0 + 3.4, -D2 + 2.0, 5, 3, .55, seed + 91 + i, n=24, z=F0); s.put(b, f'h{i}', 'fixed', 'brick', B)
        if c == 'r':  # the slope up to the first floor
            b = MB(); B = []; sx = 1 if far else -1; cx = x0 + (4.0 if far else SW - 4.0); y1, y0 = f + 1.7, -D2 - 7.4; hh = ZK[1] - .02; fz = lambda y: hh * min(1, max(0, (y - y0) / (y1 - y0))); P = lambda X, Y: fz(Y) * max(0, 1 - max(0, abs(X - cx) - 1.5) / 3.6) ** 1.1
            grid(b, cx - 5.2, cx + 5.2, y0 - .6, y1, lambda X, Y: P(X, Y) - .14 * (P(X, Y) < .02) + .07 * nz(X * 2 + seed, Y * 2) * min(1, P(X, Y) * 3) * min(1, (y1 - Y) * 2), 'tiilimurska', 24, 24); l = math.hypot(y1 - y0, hh); an = math.degrees(math.atan2(hh, y1 - y0)); A = T(cx, y0, 0) @ T(rx=an); B.append(mbox(A, (0, l / 2, -.4), (1.6, l / 2, .4)))
            for sg in (-1, 1):
                for t0, t1 in ((.15, .4), (.4, .7), (.7, 1)): zt = hh * (t0 + t1) / 2; yy = y0 + (y1 - y0) * (t0 + t1) / 2; g = math.degrees(math.atan2(zt, 3.4)); B.append(mbox(T(cx + sg * 1.5, yy, zt) @ T(ry=sg * g), (sg * math.hypot(3.4, zt) / 2, 0, -.2), (math.hypot(3.4, zt) / 2, (y1 - y0) * (t1 - t0) / 2, .2)))
            qq = random.Random(seed + 5)
            for _ in range(90): X, Y = cx + qq.gauss(0, 2.2), qq.uniform(y0, y1 - .3); g = P(X, Y); big = qq.random() < .15; b.box((X, Y, g + .03), (qq.uniform(.5, 1.1), qq.uniform(.3, .6), qq.uniform(.12, .2)) if big else (.25, .12, .075), qq.choice(('brick', 'palob', 'concrete')), (qq.uniform(-24, 24), qq.uniform(-24, 24), qq.uniform(0, 180)), ch=.02 if big else 0)
            heap(b, B, x0 + (8.6 if far else SW - 8.6), .4, 6.4, 8.6, 1.5, seed + 95, n=50, z=F0 - .02); s.put(b, f'h{i}', 'fixed', 'brick', B)
        if c in 'ws':  # what the fire left of the roof
            b = MB(); [strut(b, (x, -D2 + .3 + q.uniform(0, .6), FULL - .05), (x + q.uniform(-.5, .5), q.uniform(-1.4, .4), FULL + 1.7 + q.uniform(-.5, .4)), .12, .16, 'char') for x in np.arange(x0 + 1, x0 + SW, 1.9) if q.random() < .7]; [strut(b, (x, D2 - .3, FULL - .05), (x + q.uniform(-.4, .4), q.uniform(1.4, 3.4), FULL + q.uniform(.6, 1.4)), .12, .16, 'char') for x in np.arange(x0 + 1.4, x0 + SW, 1.9) if q.random() < .55]; [strut(b, (x, -D2 + .1, ZK[4] - .1), (x + q.uniform(-.2, .2), D2 - .1, ZK[4] - .1 - q.uniform(0, .3)), .14, .2, 'char') for x in np.arange(x0 + .9, x0 + SW, 2.1) if q.random() < .6]; b.f and s.put(b, f'c{i}', 'fixed', 'wood', [box(x0 + SW / 2, 0, ZK[4] - .1, .1, D2, .1)], ghost=True)
    for i, (col, k) in enumerate(balconies):
        x = o + 3 * col + 1.5; z = ZK[k]; b = MB(); ybox(b, x - 1.1, x + 1.1, -D2 - 1.0, -D2 + .02, z - .16, z, 'concrete'); P = [(x - 1.05, -D2), (x - 1.05, -D2 - .95), (x + 1.05, -D2 - .95), (x + 1.05, -D2)]; [strut(b, (*u, z + h), (*v, z + h), .035, .035, 'rust') for u, v in zip(P, P[1:]) for h in (.12, 1.0)]; [strut(b, (u[0] + (v[0] - u[0]) * t / m, u[1] + (v[1] - u[1]) * t / m, z), (u[0] + (v[0] - u[0]) * t / m, u[1] + (v[1] - u[1]) * t / m, z + 1.0), .016, .016, 'rust') for u, v, m in ((P[0], P[1], 6), (P[1], P[2], 13), (P[2], P[3], 6)) for t in range(m + 1) if q.random() < .82]; s.put(b, f'b{i}', 'fixed', 'concrete', [box(x, -D2 - .5, z - .08, 1.1, .5, .08)])
    s.mark('door', o + SW, -D2 - 2, 0); return s
def rauniot(): return [block('raunio_a', 'osw', '', 1, [(5, 2), (9, 1), (9, 3), (6, 3)]), block('raunio_b', 'wsr', 'r', 2, [(2, 1), (6, 2), (1, 3)]), block('raunio_c', 'so', 'h', 3, [(2, 1), (2, 3)])]
RAUNIOT = [rauniot]
if __name__ == '__main__': main('rauniot', RAUNIOT)
