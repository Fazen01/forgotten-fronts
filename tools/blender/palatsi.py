"""The palace in Courland: middle part with ballroom and great staircase, and the two long parts with their row of halls.
Run: FF_SUMMER=1 tools/blender/build.sh palatsi.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palatsikit import *
F, U, TH = .6, 5.6, .9  # floor over the ground, upper floor, thickness of the outer walls
def openings(s, sh, k, z0, wins, doors, kw={}):
    for d in 'seno':
        for i, w in enumerate(wins.get(d, ())): o = {**kw.get(d, {}), **(w[4] if len(w) > 4 else {})}; pwin(s, f'w{d}{k}{i}', sh.F[d], sh.u(d, w[0]), w[1], w[2], w[3], sh.th, **o)
        for i, q in enumerate(doors.get(d, ())): o = q[3] if len(q) > 3 else {}; o.get('none') or gdoor_(s, f'g{d}{k}{i}', sh.F[d], sh.u(d, q[0]), q[1], q[2], z0, sh.th, **o)
def gdoor_(s, id, M, x, w, h, z0, th, light=.9, open_=(97, 104), style='key', torn_=None, wood=False):
    """Glass door to the terrace, or a wooden one (wood), with a light above it."""
    f = MB(); W = w / 2; hh = th / 2; Y = .06; H = h - light
    for sg in (-1, 1): quad(f, [(x + sg * (W - .006), -hh, z0), (x + sg * (W - .006), hh, z0), (x + sg * (W - .006), hh, z0 + h), (x + sg * (W - .006), -hh, z0 + h)][::1 if sg < 0 else -1], WH, M, cell=2); ybox(f, x + sg * W, x + sg * (W - .07), Y - .05, Y + .05, z0, z0 + h, 'white', M)
    quad(f, [(x - W, hh, z0 + h - .006), (x + W, hh, z0 + h - .006), (x + W, -hh, z0 + h - .006), (x - W, -hh, z0 + h - .006)], WH, M, cell=2); [ybox(f, x - W, x + W, Y - .05, Y + .05, a, e, 'white', M) for a, e in ((z0 + H - .05, z0 + H + .05), (z0 + h - .06, z0 + h))]; [ybox(f, x + c - .02, x + c + .02, Y - .03, Y + .03, z0 + H, z0 + h, 'white', M) for c in (-w / 4, 0, w / 4)]
    front_(f, M, x, w, z0, z0 + h, hh, style); s.put(f, id + 'f', 'window', 'wood', [mbox(M, (x, 0, z0 + h / 2), (W, hh, h / 2))], ghost=True, hp=60); glasspanes(s, id + 'l', M, Y, [(x - W + .08 + (w - .16) * i / 4, x - W + .08 + (w - .16) * (i + 1) / 4 - .02, z0 + H + .05, z0 + h - .06) for i in range(4)])
    for i, q in enumerate((-1, 1)):
        if open_[i] is None: continue
        lw = w / 2 - .08; L = M @ T(x + q * (W - .07), Y + .03, z0 + .015) @ T(rz=-q * open_[i]) @ T(-q * lw / 2, 0, 0); b = MB(); HH = H - .07
        if wood: ybox(b, -lw / 2, lw / 2, -.03, .03, 0, HH, 'palbrown', L); [face(b, L, -lw / 2 + .04, lw / 2 - .04, .04, HH - .04, 'palbrownr', sg * .034, sg, LEAF, 9) for sg in (-1, 1)]
        else:
            for a, e, c, g in ((-lw / 2, -lw / 2 + .09, 0, HH), (lw / 2 - .09, lw / 2, 0, HH), (-lw / 2 + .09, lw / 2 - .09, 0, .72), (-lw / 2 + .09, lw / 2 - .09, HH - .1, HH)): ybox(b, a, e, -.026, .026, c, g, 'white', L)
            [ybox(b, -lw / 2 + .09, lw / 2 - .09, -.014, .014, zz - .014, zz + .014, 'white', L) for zz in (1.30, 1.88)]; [face(b, L, -lw / 2 + .12, lw / 2 - .12, .08, .66, STU, sg * .03, sg, LEAFLOW, 9) for sg in (-1, 1)]
        d_ = 'brass'; [b.box((-q * (lw / 2 - .06), sy * .05, 1.05), (.03, .05, .15), d_, ch=.01, M=L) for sy in (-1, 1)]; s.put(b, f'{id}{i}', 'door', 'wood', [mbox(L, (0, 0, HH / 2 if wood else .36), (lw / 2 - .01, .034, HH / 2 if wood else .36))], hp=30 if not wood else 60)
        if not wood: glasspanes(s, f'{id}p{i}', L, 0, [(-lw / 2 + .09, lw / 2 - .09, a, e) for a, e in ((.72, 1.30), (1.30, 1.88), (1.88, HH - .1))])
def plinth(s, sh, doors, steps_=4):
    b = MB(); B = [foot(b, -sh.W / 2, sh.W / 2, -sh.D / 2, sh.D / 2, F, 'ashlar', .07, .9, ledge=sh.th + .01)]
    for d, p, w in doors: M = sides(sh.W, sh.D)['seno'.index(d)]; X = sh.u(d, p) + (sh.th if d in 'eo' else 0); B += stairs_(b, M, X, w + 1.0, F, steps_)
    s.put(b, 'base', 'fixed', 'rock', B)
def stairs_(b, M, x, w, H, n, run=.34, mat='trimstone', lo=-.35):
    """Broad steps in front of a door, stepped on three sides like in a palace."""
    B = []
    for i in range(n): z = H - H / n * i; o = run * (i + 1); ybox(b, x - w / 2 - o + run, x + w / 2 + o - run, -o, .02 if i == 0 else -o + run + .02, lo if i == n - 1 else z - H / n - .02, z - .004 * (i == 0), mat, M, ch=0) if i == 0 else [ybox(b, x - w / 2 - o + run, x + w / 2 + o - run, -o, -o + run + .01, lo, z, mat, M, ch=0), [ybox(b, *sorted((x + sg * (w / 2 + o - run), x + sg * (w / 2 + o - 2 * run - .01))), -o + run + .01, 0, lo, z, mat, M, ch=0) for sg in (-1, 1)]]; B.append(mbox(M, (x, -o / 2, (z + lo) / 2), (w / 2 + o - run, o / 2, (z - lo) / 2)))
    return B
# ------------------------------------------------------------------ 1. middle: ballroom over two floors and the great staircase
def pl_keski():
    s = Set('pl_keski'); s.sky = .96; W, D, Z = 22.0, 21.0, 10.7; sh = Shell(s, W, D, TH, 3.0); x0, x1, y0, y1 = inner(sh); PY, PT = 1.15, .5  # wall between ballroom and staircase
    ball = lambda d, p: 'palin' if d == 's' or (d in 'eo' and p < PY) else 'palcream'
    A = (-8.0, -4.0, 0, 4.0, 8.0); W0 = {'s': [(p, 1.9, F + .5, F + 3.9, {'style': 'key'}) for p in (A[0], A[4])], 'n': [(p, 1.5, F + .9, F + 3.7, {'style': 'key'}) for p in (-8.0, -4.6, 4.6, 8.0)]}
    D0 = {'s': [(p, 1.9, 3.9, {'style': 'key'}) for p in A[1:4]], 'n': [(0, 2.2, 3.7, {'wood': True, 'style': 'shell', 'light': .8})], 'e': [(-5.5, 1.5, 2.7, {'none': 1}), (5.2, 1.2, 2.4, {'none': 1})], 'o': [(-5.5, 1.5, 2.7, {'none': 1}), (5.2, 1.2, 2.4, {'none': 1})]}
    W1 = {'s': [(p, 1.7, U + .75, U + 3.45, {'style': 'hood' if p == 0 else 'ears'}) for p in A], 'n': [(p, 1.4, U + .9, U + 3.4, {'style': 'ears' if p else 'hood'}) for p in (-8.0, -4.3, 0, 4.3, 8.0)]}; D1 = {'e': [(-5.5, 1.5, 2.5, {'none': 1}), (2.75, 1.2, 2.3, {'none': 1})], 'o': [(-5.5, 1.5, 2.5, {'none': 1}), (2.75, 1.2, 2.3, {'none': 1})]}
    cut = {'e': [PY + .25], 'o': [PY + .25]}
    for k, z0, z1, w, d in ((0, F, U, W0, D0), (1, U, Z, W1, D1)): sh.storey(k, z0, z1, YEL, ball, {q: [(*v[:4], {'open': 1}) for v in L] for q, L in w.items()}, {q: [v[:3] for v in L] for q, L in d.items()}, 3 + k, step=3.67, make=fpanel, hp=1100, cuts=cut); openings(s, sh, k, z0, w, d, {'s': {'light': .72}, 'n': {'light': .72}})
    # floors
    deck(s, 'fb', x0, x1, y0, PY + PT / 2, F, PQ, 5, 3, 'fixed', cell=1.3); deck(s, 'fs', x0, x1, PY + PT / 2, y1, F, CK, 5, 2, 'fixed', cell=1.3); M = T(x0, PY + PT / 2)
    L = x1 - x0; c = lambda x: x - x0; iw(s, 'p0', M, L, F, U, [(c(0), 2.0, 3.0), (c(-6.4), 1.5, 2.7), (c(6.4), 1.5, 2.7)], 'palin', 'palcream', PT, 11, 3.37, 500); iw(s, 'p1', M, L, U, Z, [(c(0), 1.8, 2.6)], 'palin', 'palcream', PT, 17, 3.37, 500); m = T(0, PY + PT / 2)
    pdoor(s, 'dp', m, 0, 2.0, 3.0, PT, F, (96, 91), 1, True, 0); [pdoor(s, f'dq{i}', m, x, 1.5, 2.7, PT, F, (95, None if i else 100), 1, True, 2 + i) for i, x in enumerate((-6.4, 6.4))]; pdoor(s, 'dr', m, 0, 1.8, 2.6, PT, U, (100, 95), 1, True, 4)
    for sg in (-1, 1): E = T(sg * (W / 2 - TH / 2), 0, 0, rz=90 * sg); pdoor(s, f'ds{sg > 0:d}', E, sg * -5.5, 1.5, 2.7, TH, F, (92, 98), -1, True, 1 + (sg > 0)); pdoor(s, f'dt{sg > 0:d}', E, sg * -5.5, 1.5, 2.5, TH, U, (None if sg > 0 else 100, 94), -1, True, 3); pdoor(s, f'du{sg > 0:d}', E, sg * 5.2, 1.2, 2.4, TH, F, (93, 0), 1, False, leaves=1); pdoor(s, f'dv{sg > 0:d}', E, sg * 2.75, 1.2, 2.3, TH, U, (88, 0), 1, False, leaves=1)
    # ceiling of the ballroom: painted sky; plain stucco over the stairs; between them the dark attic
    for i in range(6):
        for j in range(3):
            a, e, c0, c1 = x0 - .1 + (L + .2) * i / 6, x0 - .1 + (L + .2) * (i + 1) / 6, y0 - .1 + (PY - y0 + .1) * j / 3, y0 - .1 + (PY - y0 + .1) * (j + 1) / 3; b = MB(); z = Z - .02; uv = lambda x, y: ((x - x0 + .1) / (L + .2), 1 - (y - y0 + .1) / (PY - y0 + .1)); P = [(a, c1, z - .1), (e, c1, z - .1), (e, c0, z - .1), (a, c0, z - .1)]; quad(b, P, 'skyp', None, [uv(*p[:2]) for p in P], 1.6); quad(b, [(a, c0, z), (e, c0, z), (e, c1, z), (a, c1, z)], 'planks', None, None, 4); s.put(b, f'at{i}{j}', 'beam', 'wood', [box((a + e) / 2, (c0 + c1) / 2, z - .05, (e - a) / 2, (c1 - c0) / 2, .05)], hp=420)
    deck(s, 'as', x0 - .1, x1 + .1, PY, y1 + .1, Z, 'planks', 5, 3, ceiling='palceil', hp=420, cell=3)
    # gallery round the ballroom
    g0, g1 = PY - 1.9, PY + .05; gx, ge = x1 - 1.8, -7.2
    def slab_(id, a, e, c0, c1): b = MB(); quad(b, [(a, c0, U), (e, c0, U), (e, c1, U), (a, c1, U)], PQ, None, None, 1.2); quad(b, [(a, c1, U - .2), (e, c1, U - .2), (e, c0, U - .2), (a, c0, U - .2)], WH, None, None, 1.0); [quad(b, q, WH, None, None, 3) for q in ([(a, c0, U - .2), (e, c0, U - .2), (e, c0, U), (a, c0, U)], [(e, c0, U - .2), (e, c1, U - .2), (e, c1, U), (e, c0, U)], [(a, c1, U - .2), (a, c0, U - .2), (a, c0, U), (a, c1, U)])]; s.put(b, id, 'beam', 'stone', [box((a + e) / 2, (c0 + c1) / 2, U - .1, (e - a) / 2, (c1 - c0) / 2, .1)], hp=520)
    XS = [-gx, -4.9, -1.7, 1.7, 4.9, gx]; [slab_(f'ga{i}', XS[i], XS[i + 1], g0, g1) for i in range(5)]
    for sg in (-1, 1): [slab_(f'gb{sg > 0:d}{j}', *sorted((sg * gx, sg * (x1 + .05))), c0, c1) for j, (c0, c1) in enumerate(((ge, -4.0), (-4.0, g1)))]
    for i, x in enumerate((-gx, -4.9, -1.7, 1.7, 4.9, gx)): marble_column(s, f'c{i}', x, g0 + .22, F, U - .2, .22)
    for sg in (-1, 1): marble_column(s, f'cc{sg > 0:d}', sg * (gx + .2), ge + .3, F, U - .2, .22); goldrail(s, f'rb{sg > 0:d}', T(sg * (gx + .06), ge, 0, rz=90), 0, g0 - ge, U); goldrail(s, f'rc{sg > 0:d}', T(0, ge + .06), *sorted((sg * (gx + .06), sg * x1)), U)
    goldrail(s, 'ra', T(0, g0 + .06), -gx, gx, U)
    for i in range(5): b = MB(); strip(b, None, XS[i], XS[i + 1], U - .62, .42, SC, GILT, g0 - .012); ledge(b, None, XS[i], XS[i + 1], U - .2, U + .03, .07, WH, g0); quad(b, [(XS[i], g0 + .02, U - .62), (XS[i + 1], g0 + .02, U - .62), (XS[i + 1], g0 + .02, U - .2), (XS[i], g0 + .02, U - .2)][::-1], WH); s.put(b, f'gz{i}', 'window', 'wood', [box((XS[i] + XS[i + 1]) / 2, g0, U - .4, (XS[i + 1] - XS[i]) / 2, .02, .2)], ghost=True, inner=True, hp=60)
    # mirrors across from the windows, pilasters between the windows
    for i, x in enumerate((-9.1, -3.3, 3.3, 9.1)): b = MB(); face(b, m, x - .62, x + .62, F + 1.15, F + 3.6, 'mirrorp', -PT / 2 - .05, -1, (0, 0, 1024, 1024), 9); frame_(b, m, x - .74, x + .74, F + 1.03, F + 3.72, -PT / 2 - .06, -1, .13); face(b, m, x - .5, x + .5, F + 3.66, F + 4.4, GILT, -PT / 2 - .07, -1, CART, 9); s.put(b, f'mi{i}', 'window', 'glass', [mbox(m, (x, -PT / 2 - .05, F + 2.4), (.7, .03, 1.3))], inner=True, ghost=True, hp=6)
    for i, x in enumerate((-10.0 + .25, -6.0, -2.0, 2.0, 6.0, 9.75)): b = MB(); y = y0; ledge(b, None, x - .3, x + .3, F + .2, Z - 1.35, .09, WH, y, 1, True); face(b, None, x - .2, x + .2, F + 1.2, Z - 1.9, GILT, y + .096, 1, (20, 392, 1000, 440), 9); face(b, None, x - .4, x + .4, Z - 1.5, Z - .8, GILT, y + .13, 1, (256, 0, 512, 160), 9); s.put(b, f'pi{i}', 'window', 'wood', [box(x, y + .05, Z / 2, .3, .05, Z / 2 - .8)], inner=True, ghost=True, hp=120)
    # the great staircase
    run, n = .30, 14; H = (U - F) / 2; r1 = 2.0; ya = y1 - 1.9
    for sg in (-1, 1):
        flight(s, f's{sg > 0:d}a', T(sg * 2.6, y1 - .95, F, rz=-90 * sg), 1.9, H, n, run, 0, 'trimstone', WH); xe = 2.6 + n * run; b = MB(); z = F + H; a, e = sorted((sg * xe, sg * x1)); quad(b, [(a, ya, z), (e, ya, z), (e, y1, z), (a, y1, z)], 'trimstone'); quad(b, [(a, y1, z - .2), (e, y1, z - .2), (e, ya, z - .2), (a, ya, z - .2)], WH); quad(b, [(a, ya, z - .2), (e, ya, z - .2), (e, ya, z), (a, ya, z)], WH); quad(b, [(a, y1, z - .2), (a, ya, z - .2), (a, ya, z), (a, y1, z)] if sg > 0 else [(e, ya, z - .2), (e, y1, z - .2), (e, y1, z), (e, ya, z)], WH); s.put(b, f'sl{sg > 0:d}', 'beam', 'stone', [box((a + e) / 2, (ya + y1) / 2, z - .1, (e - a) / 2, (y1 - ya) / 2, .1)], hp=700)
        ww = 2.2; X = sg * (x1 - ww / 2); flight(s, f's{sg > 0:d}b', T(X, ya, z, rz=180), ww, H, n, (ya - (PY + PT + 2.15)) / n, 0, 'trimstone', WH); yb = PY + PT + 2.15
        marble_column(s, f'sc{sg > 0:d}', sg * (xe + .25), ya + .25, F, z - .2, .2, gold=False)
        # railings: outer edge of the first flight, inner edge of the second
        P = lambda t: (sg * (2.6 + n * run * t), ya + .08, F + H * t); Q = lambda t: (sg * (x1 - ww + .08), ya + (yb - ya) * t, z + H * t)
        for nm, f_, l in (('a', P, n), ('b', Q, n)):
            b = MB(); strut(b, V(f_(0)) + V((0, 0, 1.12)), V(f_(1)) + V((0, 0, .96)), .10, .08, 'darkwood')
            for i in range(l): t = (i + .5) / l; p = V(f_(t)); b.tube([p + V((0, 0, -.1)), p + V((0, 0, .32)), p + V((0, 0, .62)), p + V((0, 0, 1.0))], [.03, .06, .025, .035], 'giltpl', 5, caps=False)
            a_, e_ = V(f_(0)), V(f_(1)); G = along(a_ + V((0, 0, .55)), e_ + V((0, 0, .5))); s.put(b, f'sr{sg > 0:d}{nm}', 'panel', 'steel', [mbox(G, ((e_ - a_).length / 2, 0, 0), ((e_ - a_).length / 2, .04, .42))], inner=True, hp=130)
    yb = PY + PT + 2.15; X_ = [-x1 - .05, -6, -2.1, 2.1, 6, x1 + .05]
    for i in range(5): a, e = X_[i], X_[i + 1]; b = MB(); quad(b, [(a, PY + .1, U), (e, PY + .1, U), (e, yb, U), (a, yb, U)], CK); quad(b, [(a, yb, U - .2), (e, yb, U - .2), (e, PY + .1, U - .2), (a, PY + .1, U - .2)], WH); quad(b, [(e, yb, U - .2), (a, yb, U - .2), (a, yb, U), (e, yb, U)], WH); s.put(b, f'ul{i}', 'beam', 'stone', [box((a + e) / 2, (PY + .1 + yb) / 2, U - .1, (e - a) / 2, (yb - PY - .1) / 2, .1)], hp=700)
    for i, x in enumerate((-6, -2.1, 2.1, 6)): marble_column(s, f'uc{i}', x, yb - .28, F, U - .2, .24, gold=False)
    b = MB(); balus(b, T(0, yb - .1), -(x1 - ww), x1 - ww, U, .96, WH, .26); s.put(b, 'ur', 'panel', 'stone', [box(0, yb - .1, U + .48, x1 - ww, .08, .48)], inner=True, hp=260)
    b = MB(); quad(b, [(-1.1, PY + PT, F + .012), (1.1, PY + PT, F + .012), (1.1, y1 - .1, F + .012), (-1.1, y1 - .1, F + .012)], 'runnerp', None, [(0, 0), (1, 0), (1, 3.4), (0, 3.4)], 1.4); s.put(b, 'crp', 'panel', 'canvas', [box(0, 5, F + .01, 1.1, 3.6, .01)], inner=True, ghost=True, hp=60)
    # outside: pilasters, bands, cornice
    for d, xs in (('s', (-10.55, -6.0, -2.0, 2.0, 6.0, 10.55)), ('n', (-10.55, -6.3, -2.35, 2.35, 6.3, 10.55))):
        for i, x in enumerate(xs): u = sh.u(d, x); w = .82; pilaster(s, f'px{d}{i}a', sh.F[d], u, F, U, TH / 2, w, cap_=False); pilaster(s, f'px{d}{i}b', sh.F[d], u, U, Z - .7, TH / 2, w, base_=False)
        gaps = [(sh.u(d, x) - .5, sh.u(d, x) + .5) for x in xs]; bands(s, f'bn{d}', sh.F[d], W, U, [(-.18, 0, .06), (0, .14, .14)], TH / 2, WH, 3.67, (.0, .0), gaps=gaps); bands(s, f'bc{d}', sh.F[d], W, Z - .7, [(0, .16, .14), (.54, .66, .30), (.66, .82, .46)], TH / 2, WH, 3.67, (.46, .46), rel=(.16, .38, LA, .06), hp=300)
        for i, x in enumerate(A if d == 's' else (-8.0, -4.3, 0, 4.3, 8.0)):
            if d == 'n' and x == 0: continue
            b = MB(); face(b, sh.F[d], sh.u(d, x) - .62, sh.u(d, x) + .62, U - .02 + .16, U + .66, STU, -TH / 2 - .03, -1, LEAFLOW, 9); s.put(b, f'rl{d}{i}', 'window', 'brick', [mbox(sh.F[d], (sh.u(d, x), -TH / 2 - .02, U + .4), (.6, .02, .26))], ghost=True, hp=120)
        # pediment
        M = sh.F[d]; c = W / 2; b = MB(); y = -TH / 2; a = 6.6; H_ = 2.7; z = Z + .12; b.add([(c - a, y - .02, z), (c + a, y - .02, z), (c, y - .02, z + H_)], [(0, 1, 2)], [[(0, 0), (2 * a, 0), (a, H_)]], YEL, False, M); an = math.degrees(math.atan2(H_, a)); Lp = math.hypot(a, H_)
        for sg in (-1, 1): b.box((c + sg * (a / 2 + .08), y + .25, z + H_ / 2 + .06), (Lp + .3, 1.0, .20), WH, (0, sg * an, 0), ch=0, grain=0, M=M); b.box((c + sg * (a / 2 + .05), y + .12, z + H_ / 2 - .10), (Lp + .1, .5, .16), WH, (0, sg * an, 0), ch=0, grain=0, M=M)
        ybox(b, c - a - .3, c + a + .3, y - .28, y + .3, z - .1, z + .08, WH, M); face(b, M, c - 1.25, c + 1.25, z + .12, z + 2.25, STU, y - .05, -1, CART, 9); [face(b, M, *sorted((c + sg * 1.5, c + sg * 4.1)), z + .12, z + 1.0, STU, y - .045, -1, (0, 164, 512, 284) if sg > 0 else (512, 164, 0, 284), 9) for sg in (-1, 1)]
        s.put(b, f'pe{d}', 'wall', 'brick', [mbox(M, (c, y + .2, z + .6), (a * .75, .3, .6)), mbox(M, (c, y + .2, z + 1.7), (a * .35, .3, .5))], hp=700)
        r = MB(); [quad(r, ([(c - a - .3, y - .05, z + .06), (c, y - .05, z + H_ + .16), (c, 5.0, z + H_ + .16), (c - a - .3, 5.0, z + .06)] if sg < 0 else [(c, y - .05, z + H_ + .16), (c + a + .3, y - .05, z + .06), (c + a + .3, 5.0, z + .06), (c, 5.0, z + H_ + .16)])[::-1], ROOF, M, [(0, 0), (Lp, 0), (Lp, 5), (0, 5)][::-1], 2.4) for sg in (-1, 1)]; s.put(r, f'pr{d}', 'roof', 'wood', [mbox(M, (c, 2.0, z + 1.0), (a * .5, 2.0, .7))], hp=420)
    # the dome: four curved slopes, a balcony of iron, a lantern with a golden ball
    prof = [(0, 0), (.55, .75), (1.15, 1.9), (2.0, 3.3), (3.2, 4.6), (4.7, 5.6), (6.4, 6.2)]; ov = .5
    for k, (hx, hy) in enumerate(((W / 2, D / 2), (D / 2, W / 2)) * 2):
        M = T(0, 0, Z + .12, rz=90 * k)
        for j in range(3):
            b = MB()
            for q in range(j * 2, j * 2 + 2):
                (i0, h0), (i1, h1) = prof[q], prof[q + 1]; X0, X1, Y0, Y1 = hx + ov - i0, hx + ov - i1, hy + ov - i0, hy + ov - i1; quad(b, [(-X0, -Y0, h0), (X0, -Y0, h0), (X1, -Y1, h1), (-X1, -Y1, h1)], ROOF, M, [(-X0, h0 * 1.2), (X0, h0 * 1.2), (X1, h1 * 1.2), (-X1, h1 * 1.2)], 2.6); quad(b, [(X0, -Y0, h0 - .12), (-X0, -Y0, h0 - .12), (-X1, -Y1, h1 - .12), (X1, -Y1, h1 - .12)], 'planks', M, None, 5)
                strut(b, (-X0, -Y0, h0 + .03), (-X1, -Y1, h1 + .03), .16, .12, ROOF, M)
            (i0, h0), (i1, h1) = prof[j * 2], prof[j * 2 + 2]; an = math.degrees(math.atan2(h1 - h0, i1 - i0)); l = math.hypot(h1 - h0, i1 - i0); s.put(b, f'ro{k}{j}', 'roof', 'wood', [mbox(M @ T(0, -(hy + ov - (i0 + i1) / 2), (h0 + h1) / 2, rx=an), (0, 0, 0), (hx - (i0 + i1) / 2, l / 2, .08))], hp=700)
    zt = Z + .12 + 6.2; hx, hy = W / 2 + .5 - 6.4, D / 2 + .5 - 6.4; b = MB(); quad(b, [(-hx, -hy, zt), (hx, -hy, zt), (hx, hy, zt), (-hx, hy, zt)], ROOF, None, None, 2); s.put(b, 'rot', 'roof', 'wood', [box(0, 0, zt - .05, hx, hy, .06)], hp=600)
    b = MB(); [ybox(b, *sorted((sx * 1.2, sx * .92)), *sorted((sy * 1.2, sy * .92)), zt, zt + 2.6, WH) for sx in (-1, 1) for sy in (-1, 1)]; ybox(b, -1.3, 1.3, -1.3, 1.3, zt, zt + .7, YEL); ybox(b, -1.4, 1.4, -1.4, 1.4, zt + .7, zt + .84, WH); ybox(b, -1.45, 1.45, -1.45, 1.45, zt + 2.5, zt + 2.76, WH); b.loft([[(math.cos(rad(45 + 90 * k)) * q_ * 1.414, math.sin(rad(45 + 90 * k)) * q_ * 1.414, zt + 2.76 + h_) for k in range(4)] for q_, h_ in ((1.6, 0), (1.45, .35), (1.0, .8), (.45, 1.15), (.16, 1.9), (.06, 2.6))], ROOF, False, False); b.sphere((0, 0, zt + 5.4), .26, 'giltpl', 12, 9); b.tube([(0, 0, zt + 5.2), (0, 0, zt + 6.7)], .035, 'giltpl', 6); s.put(b, 'lan', 'roof', 'wood', [box(0, 0, zt + 1.4, 1.2, 1.2, 1.4), box(0, 0, zt + 3.6, .6, .6, .8)], hp=600)
    plinth(s, sh, [('s', 0, 9.9), ('n', 0, 2.2)])
    # what stands in the ballroom
    chandelier(s, 'lampa', -5.0, -4.2, 7.0, 1.0, 10); s.mark('lamp', -5.0, -4.2, 6.6); chandelier(s, 'lus', 0, 0, 0, 1.0, 10, True, T(4.6, -4.9, F + .55, rx=62, rz=30))
    dusted(s, 'pno', -7.2, -7.3, F, 2.1, 1.5, 1.05, 14, 3, .1); [dusted(s, f'du{i}', x, y, F, .8, .8, .95, r, i + 5, .5) for i, (x, y, r) in enumerate(((-9.2, -3.9, 5), (-9.3, -2.7, -8), (8.9, -7.2, 12)))]
    [crate(s, f'cr{i}', *q) for i, q in enumerate(((-2.2, -2.0, F, 1.5, .9, .95, 8), (-3.5, -2.6, F, 1.0, .8, .7, -14, True), (2.6, -2.1, F, 1.4, .8, .8, -5), (2.5, -2.05, F + .8, .9, .7, .55, 14), (7.8, -3.6, F, 1.2, .9, .85, 70, True), (6.7, -7.9, F, 1.5, .8, .75, 4)))]; [straw(s, f'st{i}', *q) for i, q in enumerate(((-4.3, -1.7, F, 1.9, 1.1, 20, 3), (1.2, -2.9, F, 1.6, .9, -30, 5), (7.2, -5.2, F, 1.9, 1.1, 50, 8)))]
    [sacks(s, f'sk{i}', *q) for i, q in enumerate(((-4.0, -7.4, F, 4, 3, 0, 1), (4.0, -7.4, F, 3, 3, 0, 2), (-8.3, 3.6, F, 3, 3, 90, 3), (7.9, 4.4, F, 4, 3, 20, 4)))]
    rubbles(s, ((-5, -4, 9, 8), (5, -4, 9, 8), (0, 5, 16, 6)), F, (YEL, 'planks', WH)); return s
# ------------------------------------------------------------------ 2. the long parts: a row of halls in the south, everyday rooms in the north
def side(name, sg):
    """sg = 1: east of the middle part, -1: west. u runs from the middle part (-10) outward (10). In the west a shell has torn off the upper corner."""
    s = Set(name); s.sky = .96; W, D, Z = 20.0, 17.0, 10.1; sh = Shell(s, W, D, TH, 3.34); PY, west = .5, sg < 0; X = lambda u: sg * u; end, inn_ = ('e', 'o') if sg > 0 else ('o', 'e'); xo = W / 2 - TH; y0, y1 = -D / 2 + TH, D / 2 - TH; ang = 90 * sg
    span = lambda a, e: tuple(sorted((X(a), X(e)))); S1, S2, N1, N2 = ('silkrose', 'silkgreen', 'palwall', 'palwall') if west else ('silkblue', 'silkgold', 'palwall', 'palwall'); T1, T2, M1, M2 = ('silkblue', 'silkgold', 'palwall', 'palwall') if west else ('silkplum', 'silkgreen', 'palwall', 'palcream')
    room = lambda a, b_, c, d_: (lambda d, p: (a if X(p) < 0 else b_) if d == 's' else (c if X(p) < 0 else d_) if d == 'n' else (b_ if p < PY else d_))
    us = (-8.33, -5, -1.67, 1.67, 5, 8.33); g = [u for u in us if not (west and u > 4)]
    W0 = {'s': [(X(u), 1.5, F + .55, F + 3.5) for u in g if abs(u) != 5], 'n': [(X(u), 1.4, F + .95, F + 3.3, {'style': 'key'}) for u in us if u != 5], end: [(4.2, 1.4, F + .95, F + 3.3)]}; D0 = {'s': [(X(u), 1.6, 3.5, {'open_': (None, 99) if west else (96, 103)}) for u in g if abs(u) == 5], 'n': [(X(5), 1.3, 3.0, {'wood': True, 'light': .6})], end: [(-5.5, 1.5, 3.1, {'light': .5})]}
    W1 = {'s': [(X(u), 1.4, U + .85, U + 3.35, {'style': 'ears'}) for u in us if not west or u < 0], 'n': [(X(u), 1.3, U + .9, U + 3.2, {'style': 'ears', **({'gone': .6} if west and u > 0 else {})}) for u in us], end: [] if west else [(-4.2, 1.4, U + .85, U + 3.35, {'style': 'ears'}), (4.2, 1.4, U + .85, U + 3.35, {'style': 'ears'})]}
    strip_ = lambda w: {q: [(*v[:4], {'open': 1}) for v in L] for q, L in w.items()}; dd = lambda w: {q: [v[:3] for v in L] for q, L in w.items()}
    sh.storey(0, F, U, YEL, room(S1, S2, N1, N2), strip_(W0), dd(D0), 21 + sg, step=3.34, make=fpanel, hp=900, skip=inn_, cuts={end: [PY]}); openings(s, sh, 0, F, W0, D0)
    if not west: sh.storey(1, U, Z, YEL, room(T1, T2, M1, M2), strip_(W1), {}, 27, step=3.34, make=fpanel, hp=900, skip=inn_, cuts={end: [PY]}); openings(s, sh, 1, U, W1, {})
    else:
        sh.storey(1, U, Z, YEL, room(T1, T2, M1, M2), {'n': strip_(W1)['n']}, {}, 27, step=3.34, make=fpanel, hp=900, skip='s' + inn_ + end); openings(s, sh, 1, U, W1, {}); M = sh.F['s']  # south wall seen from outside: its left end is the torn corner
        wall(s, 's1', M @ T(10, 0, 0), 10, U, Z, [(sh.u('s', X(u)) - 10, 1.4, U + .85, U + 3.35) for u in (-1.67, -5, -8.33)], (), YEL, T1, th=TH, step=3.34, zs=[U, Z], corner=(0, 0), trim=None, frames=False, make=fpanel, mat='brick', core='brick', hp=900, seed=33)
        sm = lambda t: (lambda q: q * q * (3 - 2 * q))(max(0, min(1, t))); torn(s, 'ts', M @ T(0, -TH / 2), 10, U, lambda x: .35 + 1.1 * sm((1.6 - x) / 1.6) + 4.0 * sm((x - 7.2) / 2.6) + .25 * math.sin(x * 2.1), YEL, T2, TH, 6, 4, hp=900); torn(s, 'to', sh.F[end] @ T(0, -TH / 2), D - 2 * TH, U, lambda x: 4.35 if x < 7.4 else .5 + 3.9 * sm((10.6 - x) / 3.0) + .7 * sm((x - 13.2) / 2) + .2 * math.sin(x * 3), YEL, 'palwall', TH, 7, 9, hp=900)
    # floors and ceilings
    a0, a1 = span(-10, xo + .1); deck(s, 'fs', a0, a1, y0, PY, F, PQ, 4, 2, 'fixed', cell=1.4); deck(s, 'fn', a0, a1, PY, y1, F, lambda x, y: ('quarry' if west else PQ) if X(x) > 0 else CK, 4, 2, 'fixed', cx=[0], cell=1.4)
    hx = span(-3.0, -.40); hole = (*hx, 2.15, y1 + .02); deck(s, 'un', a0, a1, PY, y1 + .1, U, lambda x, y: PQ, 6, 3, hole=hole, ceiling='palceil', hp=420, cell=1.4); bite = (*span(4.2, 7.4), -4.6, -2.2) if west else None; deck(s, 'us', a0, a1, y0 - .1, PY, U, PQ, 6, 3, hole=bite, ceiling='palceil', hp=420, cell=1.4)
    if west: deck(s, 'an', a0, a1, PY, y1 + .1, Z, 'planks', 5, 2, ceiling='palceil', hp=420, cell=3); deck(s, 'as', *span(-10, .3), y0 - .1, PY, Z, 'planks', 3, 2, ceiling='palceil', hp=420, cell=3)
    else: deck(s, 'at', a0, a1, y0 - .1, y1 + .1, Z, 'planks', 5, 4, ceiling='palceil', hp=420, cell=3)
    # inner walls: along the house, across it
    L = xo + 10; P = T(a0, PY) if sg > 0 else T(a0 + .1, PY); c = lambda u: X(u) - (a0 if sg > 0 else a0 + .1); L = 19.1; t = .34; side_ = lambda a, b_: (lambda q: a if X(q + (a0 if sg > 0 else a0 + .1)) < 0 else b_)
    iw(s, 'l0', P, L, F, U, [(c(-6.6), 1.3, 2.5), (c(5), 1.3, 2.5)], side_(S1, S2), side_(N1, N2), t, 41, 3.2); iw(s, 'l1', P, L, U, Z, [(c(-6.6), 1.3, 2.4), (c(5), 1.3, 2.4)], side_(T1, T2), side_(M1, M2), t, 43, 3.2)
    for k, zz in ((0, F), (1, U)): [pdoor(s, f'dl{k}{i}', P, c(u), 1.3, 2.5 - .1 * k, t, zz, (94, 102) if (i + k) % 2 else (100, None if west and k else 92), 1, i == 0, k * 2 + i) for i, u in enumerate((-6.6, 5))]
    Q = T(0, 0, 0, rz=90); cs = lambda y: y - y0; za = (S1, S2, N1, N2), (T1, T2, M1, M2)
    for k, zz, ze in ((0, F, U), (1, U, Z)):
        A = za[k]; w_, e_ = (A[0], A[1]) if sg > 0 else (A[1], A[0]); o_, f_ = (A[2], A[3]) if sg > 0 else (A[3], A[2]); hh = 2.7 if k == 0 else 2.5
        iw(s, f'x{k}', T(0, y0, 0, rz=90), PY - t / 2 - y0, zz, ze, [(cs(-5.5), 1.5, hh)], e_, w_, t, 51 + k, 4.2); pdoor(s, f'dx{k}', T(0, y0, 0, rz=90), cs(-5.5), 1.5, hh, t, zz, (97, 90), sg, True, 1 + k)
        iw(s, f'y{k}', T(0, PY + t / 2, 0, rz=90), y1 - PY - t / 2, zz, ze, [(1.05, 1.1, 2.3)], f_, o_, t, 55 + k, 4.2); pdoor(s, f'dy{k}', T(0, PY + t / 2, 0, rz=90), 1.05, 1.1, 2.3, t, zz, (95, 0), sg, False, leaves=1)
    # back stairs
    dogleg(s, 'bs', T(X(-1.70), 2.2, F), 1.12, U - F, 28, .27, 1.2, .1, 'trimstone', 1 if sg > 0 else -1, WH); rail(s, 'br', [(X(-3.02), 2.12), (X(-3.02), y1 - .02)], U); rail(s, 'bq', [(X(-3.02), 2.12), (X(-1.72), 2.12)], U)
    # outside: pilasters, bands, quoins
    for d in 'sn':
        for i, u in enumerate((9.55, 0) if not (west and d == 's') else (0,)): x = sh.u(d, X(u)); w = .8 if u else .7; pilaster(s, f'px{d}{i}a', sh.F[d], x, F, U, TH / 2, w, cap_=False); pilaster(s, f'px{d}{i}b', sh.F[d], x, U, Z - .7, TH / 2, w, base_=False)
        if west and d == 's': pilaster(s, 'pxsca', sh.F['s'], sh.u('s', X(9.55)), F, U, TH / 2, .8, cap_=False)
        gp = [(sh.u(d, X(u)) - .46, sh.u(d, X(u)) + .46) for u in (9.55, 0)]; tw = west and d == 's'; bands(s, f'bn{d}', sh.F[d], W, U, [(-.18, 0, .06), (0, .14, .14)], TH / 2, WH, 3.34, gaps=gp); E = sh.F[d] @ T(10, 0) if tw else sh.F[d]; ex = (0, 0) if tw else (0, .46) if (d == 's') == (sg > 0) else (.46, 0); bands(s, f'bc{d}', E, 10 if tw else W, Z - .7, [(0, .16, .14), (.54, .66, .30), (.66, .82, .46)], TH / 2, WH, 3.34, ex, rel=(.16, .38, LA, .06), hp=300)
        for i, u in enumerate(us):
            if tw and u > 0: continue
            b = MB(); x = sh.u(d, X(u)); face(b, sh.F[d], x - .58, x + .58, U + .16, U + .70, STU, -TH / 2 - .03, -1, LEAFLOW, 9); s.put(b, f'rl{d}{i}', 'window', 'brick', [mbox(sh.F[d], (x, -TH / 2 - .02, U + .4), (.6, .02, .26))], ghost=True, hp=120)
    B = sides(W, D)['seno'.index(end)] @ T(0, TH / 2); bands(s, 'bne', B, D, U, [(-.18, 0, .06), (0, .14, .14)], TH / 2, WH, 3.4, (.14, .14)); bands(s, 'bce', B if not west else B, D if not west else 8.2, Z - .7, [(0, .16, .14), (.54, .66, .30), (.66, .82, .46)], TH / 2, WH, 3.4, (.46, .46) if not west else (.46, 0), rel=(.16, .38, LA, .06), hp=300)
    for i, y in enumerate((-8.05, 8.05, 0) if not west else (8.05, 0)): x = y + 8.5 if end == 'e' else 8.5 - y; w = .8 if y else .7; pilaster(s, f'pxe{i}a', B, x, F, U, TH / 2, w, cap_=False); pilaster(s, f'pxe{i}b', B, x, U, Z - .7, TH / 2, w, base_=False)
    if west: pilaster(s, 'pxeca', B, 8.5 + 8.05, F, U, TH / 2, .8, cap_=False)
    # roof
    ri = lambda *k: tuple(f'rs{i if sg > 0 else 5 - i}{q}' for i, q in k); skip = () if not west else (*ri((3, 'a'), (4, 'a'), (5, 'a'), (3, 'b'), (4, 'b'), (5, 'b')), 'rob0', 'ro0a', 'ro1a', 'ro2a')
    zr = mansard(s, W, D, Z, skip=skip, ends=end, dormers=[(d, (u if d == 's' else -u)) for d in 'sn' for u in ((-6.6, 0, 6.6) if not (west and d == 's') else (3.3, 8.2)) if not (west and d == 's' and u < 1)] + ([(end, 0)] if not west else [])); chimney_(s, 'ch0', X(-4.4), 1.6, Z, zr + 1.3); chimney_(s, 'ch1', X(3.6), 1.9, Z, zr + 1.1)
    if west: ruined(s, X, y0, Z, zr, PY)
    plinth(s, sh, [('s', X(u), 1.6) for u in (-5, 5) if not (west and u > 0)] + [('n', X(5), 1.3), (end, -5.5, 1.5)]); (furnish_west if west else furnish_east)(s, X, sg, y0, y1, PY, xo); rubbles(s, [(X(u), y, 9, 7) for u in (-5, 5) for y in (-4, 4)], F, (YEL, 'planks', WH)); return s
def ruined(s, X, y0, Z, zr, PY):
    """Broken ends of rafters and boards round the hole that the shell left in the roof."""
    q = random.Random(5); b = MB(); B = []
    for i in range(5): u = .5 + i * 2.2 + q.uniform(-.2, .2); r = q.uniform(.25, .8); y = -.1; strut(b, (X(u), y + .3, zr - .3), (X(u) + q.uniform(-.1, .1), y - 7.0 * r, zr - .3 - 2.4 * r), .14, .16, 'wood')
    for i in range(12): u = q.uniform(.4, 9); L = q.uniform(.5, 1.7); y = .12; strut(b, (X(u), y, zr - .22), (X(u) + q.uniform(-.3, .3), y - L, zr - .22 - L * .36), .16, .03, 'planks')
    for i in range(8): y = -q.uniform(.6, 6.7); L = q.uniform(.5, 1.6); strut(b, (X(-.25), y, Z + 2.62 + (y + 7) * .343), (X(L), y + q.uniform(-.2, .2), Z + 2.56 + (y + 7) * .343 - q.uniform(0, .2)), .16, .04, 'planks')
    s.put(b, 'rafters', 'roof', 'wood', [box(X(4), -1.0, zr - .4, 4, 1.0, .3)], ghost=True, hp=200); b = MB(); u0 = 6.4; strut(b, (X(3.0), -6.8, U + .12), (X(8.6), -.4, U + 2.5), .22, .26, 'wood'); strut(b, (X(7.6), -7.0, U + .1), (X(3.4), -1.4, U + .5), .2, .22, 'wood'); [strut(b, (X(q.uniform(1.2, 8.4)), q.uniform(-6.8, -.8), U + .05), (X(q.uniform(1.2, 8.4)), q.uniform(-6.8, -.8), U + q.uniform(.08, .4)), .18, .035, 'planks') for _ in range(9)]; s.put(b, 'fallen', 'beam', 'wood', [mbox(along((X(3.0), -6.8, U + .12), (X(8.6), -.4, U + 2.5)), (4.3, 0, 0), (4.3, .11, .13))], hp=200)
def furnish_east(s, X, sg, y0, y1, PY, xo):
    # blue hall
    delft(s, 'st1', X(-9.1), PY - .75, F, 3.7, rz=0); longtable(s, 'tb1', X(-5.2), -3.6, F, 3.4, 1.2, 6); [goldchair(s, f'c{i}', X(u), y, F, r, 'silkblue', tp) for i, (u, y, r, tp) in enumerate(((-6.4, -2.4, 10, 0), (-4.6, -2.5, -12, 0), (-5.8, -4.7, 185, 0), (-3.0, -4.0, -95, 0), (-3.4, -6.4, 40, 88)))]; [crate(s, f'k{i}', X(u), y, F, *r) for i, (u, y, *r) in enumerate(((-1.2, -1.2, 1.3, .8, .8, 0), (-1.25, -1.2 - .95, 1.1, .7, .6, 8, True)))]; pic2(s, 'pa', T(X(-3.4), PY - .17), 0, F + 2.6, 1.9, 1.3, 0); rose(s, 'ro1', X(-5), -4, U - .13)
    # golden music room
    piano(s, 'pi', X(3.0), -4.2, F, 60); goldchair(s, 'c8', X(4.3), -5.0, F, 65, 'silkgold'); dusted(s, 'd1', X(8.2), -1.0, F, 1.9, .9, 1.0, 0, 3); tilestove(s, 'st2', X(1.0), PY - .55, F, 3.4, 0, mat='kaakeli'); [goldchair(s, f'cg{i}', X(u), -.6 - .5 * (i % 2), F, 8 * i - 10, 'silkgold') for i, u in enumerate((3.4, 6.2, 6.8))]; pic2(s, 'pb', T(X(7.4), PY - .17), 0, F + 2.6, 1.7, 1.3, 3); sacks(s, 'sk1', X(8.33), -6.9, F, 4, 2, 0, 5); straw(s, 'sw1', X(6.6), -3.2, F, 1.9, 1.0, 30, 3); rose(s, 'ro2', X(5), -4, U - .13)
    # staircase room, library
    table(s, 'tt', X(-7.6), 6.4, F, 1.9, .85, 0, on=()); radio_(s, 'rad', X(-7.6), 6.5, F + .77); chair(s, 'ct', X(-7.4), 5.5, F, 170); [crate(s, f'kn{i}', X(u), y, F, *r) for i, (u, y, *r) in enumerate(((-9.2, 2.0, 1.1, .75, .7, 90), (-9.2, 3.3, 1.1, .75, .7, 85)))]
    zc = U - .14; E = T(X(xo), 0, 0, rz=-90 * sg); [bookwall(s, f'bk{i}', M, a, e, F, zc, seed=i, gaps=g) for i, (M, a, e, g) in enumerate(((T(0, PY + .17, 0, rz=180), *sorted((-X(.4), -X(4.2))), .05), (T(0, PY + .17, 0, rz=180), *sorted((-X(5.8), -X(xo - .5))), .15), (T(0, y1), *sorted((X(2.5), X(4.2))), .1), (T(0, y1), *sorted((X(6.0), X(7.45))), .1), (T(X(xo), 0, 0, rz=-90) if sg > 0 else T(X(xo), 0, 0, rz=90), *sorted((-1.0 * sg, -3.3 * sg)), .3), (T(X(xo), 0, 0, rz=-90) if sg > 0 else T(X(xo), 0, 0, rz=90), *sorted((-5.1 * sg, -7.0 * sg)), .1)))]
    desk(s, 'dk', X(5.0), 3.9, F, 1.9, .95, 0, mat='darkwood', on=(('books', -.6, .2, 8), ('lamp', .65, .2))); chair(s, 'cd', X(5.1), 4.9, F, 5, mat='darkwood'); globe(s, 'gl', X(7.9), 5.6, F); booksheap(s, 'bh1', X(2.6), 3.4, F, 18, 1.0, 1); booksheap(s, 'bh2', X(7.2), 2.4, F, 14, .8, 2); laddr(s, 'ld', X(2.0), PY + .62, F)
    # upstairs: a lady's bedroom, quarters of the soldiers, a study
    canopybed(s, 'cb', X(-6.8), -2.3, U, 0, 'silkplum'); dusted(s, 'd2', X(-2.4), -.6, U, 1.6, .7, 1.1, 0, 7); tilestove(s, 'st3', X(-9.0), PY - .55, U, 3.2, 0, mat='ceramic'); goldchair(s, 'cu1', X(-4.4), -4.0, U, 70, 'silkplum'); pic2(s, 'pc', T(X(-4.2), PY - .17), 0, U + 2.4, 1.3, 1.1, 4); rose(s, 'ro3', X(-5), -4, 9.96)
    [straw(s, f'sq{i}', X(u), y, U, 1.9, .9, r, i) for i, (u, y, r) in enumerate(((2.0, -1.2, 90), (3.4, -1.2, 86), (7.0, -1.4, 92), (8.2, -1.3, 88)))]; sacks(s, 'sk2', X(5), -6.9, U, 3, 3, 0, 6); [crate(s, f'ku{i}', X(u), y, U, *r) for i, (u, y, *r) in enumerate(((1.4, -6.6, 1.0, .7, .6, 0), (8.4, -6.8, 1.0, .7, .6, 20)))]; tilestove(s, 'st4', X(1.0), PY - .55, U, 3.2, 0, mat='kaakeli')
    desk(s, 'dk2', X(6.0), 5.2, U, 1.7, .85, 180, on=(('books', .5, .2, 8),)); chair(s, 'cd2', X(6.1), 4.2, U, 180); dusted(s, 'd3', X(1.6), 5.6, U, 1.0, 1.9, .85, 0, 9); dusted(s, 'd4', X(-8.6), 5.4, U, 1.2, 2.2, 1.3, 0, 11)
def furnish_west(s, X, sg, y0, y1, PY, xo):
    # rose dining hall
    longtable(s, 'tb1', X(-5.0), -3.5, F, 5.0, 1.3, 0); [goldchair(s, f'c{i}', X(u), y, F, r, 'silkrose', tp) for i, (u, y, r, tp) in enumerate(((-6.8, -2.3, 4, 0), (-5.6, -2.3, -6, 0), (-3.8, -2.2, 12, 0), (-6.4, -4.7, 178, 0), (-4.9, -4.7, 186, 0), (-3.0, -5.0, 150, 88), (-8.4, -3.4, 94, 0)))]; tilestove(s, 'st1', X(-9.1), PY - .55, F, 3.6, 0, mat='kaakeli'); pic2(s, 'pa', T(X(-3.6), PY - .17), 0, F + 2.6, 1.9, 1.3, 1); dusted(s, 'd0', X(-1.0), -1.4, F, .8, 2.0, 1.1, 0, 4); rose(s, 'ro1', X(-5), -3.5, U - .13)
    # green hall under the torn corner: plaster and beams have come down
    b = MB(); q = random.Random(3); B = []; n = 9; hf = lambda x, y: 1.15 * max(0, 1 - ((x - X(5.8)) / 2.6) ** 2 - ((y + 3.4) / 2.1) ** 2) * (1 + .22 * math.sin(x * 4.1 + y * 2.3)) - .04
    grid(b, X(5.8) - 2.7, X(5.8) + 2.7, -5.6, -1.2, lambda x, y: F + max(-.05, hf(x, y)) + .05 * nz(x * 5, y * 5) * (hf(x, y) > 0), 'debris', 18, 14); P_ = [(X(5.8) + q.gauss(0, 1.0), -3.4 + q.gauss(0, .85), k) for k in range(46)]; [b.box((px, py, F + max(0, hf(px, py)) + (.05 if k < 34 else .09)), (.25, .12, .08) if k < 34 else (q.uniform(.3, .6), q.uniform(.2, .36), q.uniform(.14, .24)), 'brick' if k < 34 else q.choice((YEL, 'brick', WH)), (q.uniform(-26, 26), q.uniform(-26, 26), q.uniform(0, 180)), ch=0) for px, py, k in P_]; [strut(b, (X(5.8) + q.uniform(-2.2, 2.2), -3.4 + q.uniform(-1.8, 1.8), F + .1), (X(5.8) + q.uniform(-1.4, 1.4), -3.4 + q.uniform(-1, 1), F + q.uniform(.9, 1.6)), .14, .10, 'wood') for _ in range(5)]; s.put(b, 'heap', 'fixed', 'rock', [box(X(5.8), -3.4, F + .28, 1.9, 1.5, .28), box(X(5.8), -3.4, F + .62, 1.1, .85, .2)]); pic2(s, 'pb', T(X(2.6), PY - .17), 0, F + 2.6, 1.9, 1.3, 2); pic2(s, 'pb2', T(X(7.6), PY - .17), 0, F + 2.6, 1.7, 1.3, 5); sacks(s, 'sk1', X(1.67), -6.9, F, 3, 2, 0, 5); goldchair(s, 'cg', X(2.6), -4.4, F, 220, 'silkgreen', 88)
    # pantry with the back stairs; kitchen
    cupboard(s, 'cu1', X(-7.6), y1 - .3, F, 0, 1.3, 2.1, 'tealv'); [crate(s, f'kn{i}', X(u), y, F, *r) for i, (u, y, *r) in enumerate(((-9.2, 2.2, 1.1, .75, .7, 90), (-5.6, 6.8, 1.2, .8, .7, 5, True)))]; hearthk(s, 'he', X(xo), 6.0, F, sg); longtable(s, 'kt', X(4.6), 3.7, F, 2.6, 1.1, 0, False); pans(s, 'pn', X(4.6), 3.7, F + .77); cupboard(s, 'cu2', X(1.0), 6.9, F, 0, 1.3, 2.1, 'tealv'); sacks(s, 'sk3', X(7.6), 1.2, F, 3, 2, 0, 7); bench(s, 'bk', X(4.6), 4.7, F, 2.0)
    # upstairs
    canopybed(s, 'cb', X(-6.8), -2.3, U, 0, 'silkblue'); tilestove(s, 'st3', X(-9.0), PY - .55, U, 3.2, 0, mat='ceramic'); dusted(s, 'd2', X(-2.4), -.6, U, 1.6, .7, 1.1, 0, 7); goldchair(s, 'cu2_', X(-4.2), -4.4, U, 60, 'silkblue'); [straw(s, f'sq{i}', X(u), y, U, 1.9, .9, r, i) for i, (u, y, r) in enumerate(((2.0, 6.4, 0), (4.4, 6.5, 6)))]; [crate(s, f'ku{i}', X(u), y, U, *r) for i, (u, y, *r) in enumerate(((8.2, 6.6, 1.4, .9, .9, 0, True), (8.3, 5.4, 1.2, .8, .7, 90), (1.0, 2.6, 1.2, .8, .8, 90)))]; dusted(s, 'd4', X(-8.6), 5.4, U, 1.2, 2.2, 1.3, 0, 11)
def radio_(s, id, x, y, z): b = MB(); ybox(b, -.28, .28, -.16, .16, 0, .36, 'olive', T(x, y, z)); [b.lathe([(.05, 0), (.05, .03), (0, .035)], 'blackp', 10, T(x + a, y - .16, z + .22, rx=90)) for a in (-.14, 0, .14)]; b.tube([(x + .2, y, z + .36), (x + .2, y, z + 1.5)], .006, 'iron', 4); ybox(b, -.55, -.38, -.1, .1, 0, .16, 'leather', T(x, y, z)); s.put(b, id, 'panel', 'steel', [box(x, y, z + .18, .3, .17, .18)], inner=True, hp=16)
def globe(s, id, x, y, z): b = MB(); M = T(x, y, z); b.sphere((0, 0, .92), .36, 'pbluegl', 14, 10, M); b.tube([(math.cos(a) * .42, 0, .92 + math.sin(a) * .42) for a in np.linspace(-1.9, 1.3, 12)], .02, 'brass', 5, M=M); b.lathe([(.26, 0), (.28, .04), (.06, .10), (.05, .3), (.09, .4), (.04, .5)], 'palbrown', 10, M); s.put(b, id, 'panel', 'wood', [box(x, y, z + .65, .3, .3, .65)], inner=True, hp=14)
def laddr(s, id, x, y, z): b = MB(); C = T(x, y, z) @ T(rx=-12); [b.tube([(sx * .24, .6, 0), (sx * .20, .6, 3.3)], .028, 'palbrown', 6, M=C) for sx in (-1, 1)]; [b.tube([(-.23, .6, .3 * k), (.23, .6, .3 * k)], .02, 'palbrown', 5, M=C) for k in range(1, 11)]; s.put(b, id, 'window', 'wood', [mbox(C, (0, .6, 1.6), (.25, .04, 1.6))], inner=True, ghost=True, hp=14)
def hearthk(s, id, x, y, z, sg):
    """Open kitchen hearth with a hood, copper and a fire place."""
    b = MB(); M = T(x, y, z, rz=-90 * sg); ybox(b, -1.05, 1.05, -1.15, 0, 0, .78, 'brick', M); ybox(b, -1.1, 1.1, -1.2, 0, .78, .84, 'trimstone', M); [ybox(b, *sorted((g * 1.05, g * .85)), -1.0, 0, .84, 1.9, WH, M) for g in (-1, 1)]; v = [(-1.2, -1.25, 1.9), (1.2, -1.25, 1.9), (1.2, 0, 1.9), (-1.2, 0, 1.9), (-.5, -.6, 4.4), (.5, -.6, 4.4), (.5, 0, 4.4), (-.5, 0, 4.4)]; [quad(b, [v[i] for i in f], WH, M) for f in ((0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7))]; quad(b, [v[3], v[2], v[1], v[0]], 'soot', M); ybox(b, -1.25, 1.25, -1.3, 0, 1.82, 1.94, 'wood', M); face(b, M, -.84, .84, .84, 1.86, 'soot', -.02, -1); [b.lathe([(0, .02), (r, .0), (r * 1.05, h * .3), (r * .95, h), (r * .8, h), (r * .75, .04)], 'copperp', 12, M @ T(a, c, .84)) for a, c, r, h in ((-.4, -.6, .2, .24), (.3, -.7, .16, .2), (.05, -.35, .13, .3))]; ybox(b, -.3, .3, -1.17, -1.1, .15, .6, 'dark', M)
    s.put(b, id, 'chimney', 'brick', [mbox(M, (0, -.57, .42), (1.05, .57, .42)), mbox(M, (0, -.4, 3.1), (.9, .4, 1.2))], hp=600)
def pans(s, id, x, y, z):
    b = MB(); [b.lathe([(0, .012), (r, .0), (r * 1.05, h), (r * .96, h), (r * .9, .03), (0, .03)], 'copperp', 12, T(x + a, y + c, z)) for a, c, r, h in ((-.8, .1, .17, .16), (.2, -.2, .2, .1), (.9, .15, .14, .22))]; [b.tube([(x - 1.0 + .3 * i, y + .3, z), (x - 1.0 + .3 * i, y + .3, z + .3)], .045, 'ceramic', 7) for i in range(3)]; s.put(b, id, 'window', 'wood', [box(x, y, z + .1, 1.0, .4, .1)], inner=True, ghost=True, hp=6)
def pl_ita(): return side('pl_ita', 1)
def pl_lansi(): return side('pl_lansi', -1)
if __name__ == '__main__': main('palatsi', [pl_keski, pl_ita, pl_lansi])
