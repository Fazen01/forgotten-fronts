"""The lanes of Shanghai: rows of brick houses with stone gates and little courtyards, the gate of the lane, laundry, food stall. Run: pk.sh shkujat shkujat"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shkit import *
from hanhai import wa, verge, wing
F, U, Z = .15, 3.45, 6.35
def bulbs(s, L, shade='enamel'): [bulb(s, *q, id=f'lamp{i}', shade=shade) for i, q in enumerate(L)]
def stonegate(s, id, M, x, w=1.35, h=2.45, orn=0, th=.3, open_=100):
    """Gate frame of cut stone under a carved gable, two black leaves with rings."""
    b = MB(); W = w / 2; [ybox(b, x + g * W, x + g * (W + .24), -.1, th + .04, 0, h + .02, 'granite', M, ch=.012) for g in (-1, 1)]; ybox(b, x - W - .24, x + W + .24, -.1, th + .04, h, h + .3, 'granite', M, ch=.012); ybox(b, x - W - .34, x + W + .34, -.17, .02, h + .3, h + .4, 'trimstone', M)
    P = [[(-1, 0), (1, 0), (0, .55)], [(-1, 0), (1, 0), (.92, .3), (.7, .5), (.35, .62), (0, .66), (-.35, .62), (-.7, .5), (-.92, .3)], [(-1, 0), (1, 0), (1, .32), (.62, .36), (.5, .62), (0, .72), (-.5, .62), (-.62, .36), (-1, .32)]][orn % 3]; R_ = W + .3; V = [(x + p * R_, -.1, h + .4 + q) for p, q in P]; n = len(P); b.add(V, [tuple(range(n))], [[(v[0], v[2]) for v in V]], 'trimstone', False, M)
    for (p, q), (r, t) in zip(P[1:], P[2:] + P[:1]): b.box((x + (p + r) / 2 * R_, -.05, h + .4 + (q + t) / 2), (math.hypot((r - p) * R_, t - q) + .05, .24, .07), 'trimstone', (0, -math.degrees(math.atan2(t - q, (r - p) * R_)), 0), M=M)
    b.lathe([(.16, 0), (.17, .04), (.1, .06), (0, .06)], 'granite', 12, M=(M or I4) @ T(x, -.1, h + .66, rx=90)); s.put(b, id, 'window', 'stone', [mbox(M, (x + g * (W + .12), th / 2, h / 2), (.12, .15, h / 2)) for g in (-1, 1)] + [mbox(M, (x, th / 2 - .05, h + .5), (R_, .15, .5))], hp=200)
    for g in (-1, 1): b = MB(); L = M @ T(x + g * (W - .03), th - .04, 0) @ T(rz=-g * open_) @ T(-g * (W - .03) / 2, 0, h / 2); b.box((0, 0, 0), (W - .05, .06, h - .04), 'tinblack', ch=.008, grain=2, M=L); [b.lathe([(.055, 0), (.06, .02), (.03, .035), (0, .035)], 'brass', 10, M=L @ T(-g * (W / 2 - .15), y, .05, rx=90 if y < 0 else -90)) for y in (-.03, .03)]; s.put(b, f'{id}l{g + 1}', 'door', 'wood', [mbox(L, (0, 0, 0), ((W - .05) / 2, .035, h / 2 - .02))], hp=40)
def stepgable(s, id, x, y0, y1, zr, zl, out='shgreyb', th=.3):
    """Fire wall between two houses: it climbs over the roof in steps, each step with a little roof of tiles."""
    n = 3; ym = (y0 + y1) / 2; q = []; w = (y1 - y0) / (2 * n - 1)
    for i in range(2 * n - 1): k = min(i, 2 * n - 2 - i); q.append((y0 + w * i, y0 + w * (i + 1), zl + (zr - zl) * k / (n - 1)))
    for i, (a, e, z) in enumerate(q):
        b = MB(); M = T(x, 0, 0, rz=90); ybox(b, a, e, -th / 2, th / 2, zl - .7, z, out, M); L = [(a - .1, e + .1)]; m = 1
        for g in (-1, 1): f = [(a - .12, g * (th / 2 + .16), z), (e + .12, g * (th / 2 + .16), z), (e + .12, 0, z + .2), (a - .12, 0, z + .2)]; quad(b, f if g < 0 else f[::-1], 'tongwa', M, [(p[0], abs(p[1])) for p in (f if g < 0 else f[::-1])], 9); f = [(a - .12, g * (th / 2 + .16), z - .05), (e + .12, g * (th / 2 + .16), z - .05), (e + .12, g * (th / 2 + .16), z), (a - .12, g * (th / 2 + .16), z)]; quad(b, f if g < 0 else f[::-1], 'tongwa', M, cell=9); f = [(a - .12, g * (th / 2 + .16), z - .05), (a - .12, 0, z - .05), (e + .12, 0, z - .05), (e + .12, g * (th / 2 + .16), z - .05)]; quad(b, f if g < 0 else f[::-1], 'shwhite', M, cell=9)
        b.tube([(a - .16, 0, z + .3), (a, 0, z + .22), (e, 0, z + .22), (e + .16, 0, z + .3)], .07, 'tongwa', 6, M=M); s.put(b, f'{id}{i}', 'wall', 'brick', [mbox(M, ((a + e) / 2, 0, (zl - .7 + z) / 2), ((e - a) / 2, th / 2, (z - zl + .7) / 2))], hp=170)
def house(name, W=10.4, twin=False, seed=0, gate=0, red=False, dead=False):
    """House of three bays: gate, courtyard between two wings, hall, kitchen with a back door. twin: two families, two gates, the upper floor closed."""
    s = town(name); q = random.Random(seed); br, tr = ('shred', 'shgreyb') if red else ('shgreyb', 'shred'); D = 12.4; X, Y0, Y1 = W / 2, -D / 2, D / 2; th = .3; H, K = -2.4, 3.0; cw = 2.1  # H: front of the hall, K: back of the two-storey part, cw: half the courtyard
    B = [];  FM = T(-X, Y0, 0); mk = lambda id, M, L, z0, z1, wins=(), doors=(), o=br, i='limein', hp=None, kw={}: (wall(s, id, M @ T(0, th / 2), L, z0, z1, [(w[0], *w[1:4]) for w in wins], [tuple(d) for d in doors], (lambda _: o), (lambda _: i), th=th, step=2.2, zs=[z0, z1], corner=(0, 0), trim=None, frames=False, make=mpanel, mat='brick', core='brick', seed=seed + len(id), hp=hp, cuts=[]), [cwin(s, f'{id}w{k}', M @ T(0, th / 2), *w[:4], th, **{**dict(rev=o, style='band' if z0 > 1 else 'none', orn=tr, frame='shdoor', sill='granite', deep=.1), **kw}) for k, w in enumerate(wins)])
    gates = [-X / 2 + .0, X / 2] if twin else [0]; G = [(X + g, 1.35, 2.45) for g in gates]
    # front: wall of the courtyard with the gate, both wings behind it
    mk('f', FM, W, 0, 3.55, [], G, br, 'shwhite'); [stonegate(s, f'g{i}', FM, g[0], orn=gate + i) for i, g in enumerate(G)]
    b = MB(); [ybox(b, 0, W, -.05, .02, z, z + .2, tr, FM) for z in (1.0, 3.2)]; ybox(b, -.0, W, -.08, th + .08, 3.55, 3.66, 'trimstone', FM); s.put(b, 'kruunu', 'window', 'brick', [mbox(FM, (X, th / 2, 3.6), (X, .18, .06))], ghost=True, hp=60)
    ws = X - cw - .0
    for g in (-1, 1):
        A = T(-X, Y0) if g < 0 else T(cw, Y0); mid = ws / 2; mk(f'wf{g + 1}', A, ws, 3.66 - .02, Z, [(mid, 1.3, 4.25, 5.85)], [], br, 'papers' if g < 0 else 'papers2'); I = (T(-cw, Y0, rz=90) if g < 0 else T(cw, H, rz=-90)); L = H - Y0; wm = L * .5
        mk(f'wi{g + 1}', I, L, F, U - .1, [(wm + (.35 if g < 0 else -.35), 1.2, F + .95, F + 2.35)], [], 'shwhite', 'limein'); mk(f'wu{g + 1}', I, L, U - .1, Z, [(wm, 1.4, U + .85, U + 2.4)], [], 'shwhite', 'papers' if g < 0 else 'papers2')
    # hall: open lattice front between the wings, windows above
    HM = T(-cw, H); b = MB(); n = 4; w = 2 * cw / n
    for k in (0, 3): b = MB(); lattice(b, HM, w * (k + .5), w - .02, F + .02, F + 2.5, 'shbrown', .08, 3, 6, .06); ybox(b, w * k + .06, w * (k + 1) - .06, .06, .1, F + .05, F + .8, 'shbrown', HM); s.put(b, f'hl{k}', 'panel', 'wood', [mbox(HM, (w * (k + .5), .08, F + 1.25), (w / 2, .035, 1.24))], hp=22)
    for k, g in ((1, -1), (2, 1)): b = MB(); L = HM @ T(w * (1 if k == 1 else 3), .1) @ T(rz=g * -86) @ T(-g * w / 2, 0); lattice(b, L, 0, w - .06, F + .03, F + 2.48, 'shbrown', 0, 3, 6, .06); ybox(b, -w / 2 + .08, w / 2 - .08, -.02, .02, F + .08, F + .8, 'shbrown', L); s.put(b, f'hd{k}', 'door', 'wood', [mbox(L, (0, 0, F + 1.25), (w / 2 - .03, .03, 1.2))], hp=22)
    b = MB(); lattice(b, HM, cw, 2 * cw, F + 2.52, U - .12, 'shbrown', .08, 12, 2, .05); s.put(b, 'hy', 'panel', 'wood', [mbox(HM, (cw, .08, U - .5), (cw, .035, .35))], hp=20); mk('hu', HM, 2 * cw, U - .1, Z, [(1.1, 1.2, U + .85, U + 2.4), (3.1, 1.2, U + .85, U + 2.4)], [], 'shwhite', 'limein')
    # end walls and back wall of the high part, kitchen behind it
    for g, k in ((1, 'e'), (-1, 'o')): M = T(g * X, Y0 if g > 0 else K, rz=90 * g); mk('s' + k, M, K - Y0, 0, U, [], [], br, 'limein'); mk('t' + k, M, K - Y0, U, Z, [], [], br, 'papers')
    N = T(X, K, rz=180); kd = [X - 2.0, X + 2.6] if twin else [X - 1.4]; mk('n', N @ T(0, -.0), W, F, U - .1, [], [(d, 1.2, 2.2) for d in kd], 'limein', 'limein'); mk('nu', N, W, U - .1, Z, [(2.2, 1.2, U + .85, U + 2.4), (W - 2.2, 1.2, U + .85, U + 2.4)] + ([] if twin else []), [] if twin else [(X, 1.1, 2.2)], br, 'papers')
    KN = T(X, Y1, rz=180); bd = [X - 3.6, X + 3.4] if twin else [X + 2.2]; mk('k', KN, W, 0, U - .1, [(w_, 1.0, F + 1.1, F + 2.2) for w_ in ((X - .9, X + 1.0) if twin else (1.8, X - .6))], [(d, 1.1, 2.2 + F) for d in bd], br, 'limein')
    for i, d in enumerate(bd): b = MB(); L = KN @ T(d + .52, th - .05, F) @ T(rz=-94) @ T(-.52, 0, 1.08); b.box((0, 0, 0), (1.02, .05, 2.14), 'shdoor', ch=.006, grain=2, M=L); s.put(b, f'kd{i}', 'door', 'wood', [mbox(L, (0, 0, 0), (.5, .03, 1.06))], hp=30); b = MB(); ybox(b, d - .66, d + .66, -.05, .02, 2.2 + F, 2.36 + F, 'trimstone', KN); [ybox(b, d + g * .55, d + g * .68, -.045, .02, 0, 2.2 + F, 'trimstone', KN) for g in (-1, 1)]; s.put(b, f'kf{i}', 'window', 'stone', [mbox(KN, (d, 0, 2.28 + F), (.66, .05, .08))], ghost=True, hp=30)
    for g, k in ((1, 'e'), (-1, 'o')): M = T(g * X, K if g > 0 else Y1 - th, rz=90 * g); mk('k' + k, M, Y1 - K - th, 0, U - .1, [], [], br, 'limein')
    # floors: stone below, boards above, a terrace for the laundry over the kitchen
    x0, x1 = -X + th, X - th; deck(s, 'fl', x0, x1, H, Y1 - th, F, lambda x, y: 'quarry' if y > K else 'floor', 4, 3, 'fixed', cy=[K]); [deck(s, f'fw{g + 1}', *((x0, -cw + .02) if g < 0 else (cw - .02, x1)), Y0 + th, H, F, 'floor', 1, 1, 'fixed') for g in (-1, 1)]; b = MB(); quad(b, [(-cw, Y0 + .02, F - .06), (cw, Y0 + .02, F - .06), (cw, H, F - .06), (-cw, H, F - .06)], 'paving', cell=.6); s.put(b, 'piha', 'fixed', 'concrete', [box(0, (Y0 + H) / 2, F - .11, cw, (H - Y0) / 2, .05)])
    hole = None if twin else (x0 + .02, x0 + 1.12, -2.6, 2.62); ud = lambda id, a, e, c, d, h=None: deck(s, id, a, e, c, d, U, 'floor', max(1, round((e - a) / 2.2)), max(1, round((d - c) / 2.4)), hole=h, cell=.62)
    ud('ua', x0 - .1, x1 + .1, H, K + .1, hole); [ud(f'ub{g + 1}', *((x0 - .1, -cw + .1) if g < 0 else (cw - .1, x1 + .1)), Y0 + .1, H, hole if g < 0 else None) for g in (-1, 1)]
    b = MB(); quad(b, [(-X + .02, K, U - .02), (X - .02, K, U - .02), (X - .02, Y1 - .02, U - .02), (-X + .02, Y1 - .02, U - .02)], 'quarry', cell=.6); quad(b, [(-X + .02, Y1 - .02, U - .14), (X - .02, Y1 - .02, U - .14), (X - .02, K, U - .14), (-X + .02, K, U - .14)], 'render', cell=.6); s.put(b, 'terassi', 'fixed', 'concrete', [box(0, (K + Y1) / 2, U - .08, X - .02, (Y1 - K) / 2, .06)])
    for M, L, k in ((T(X, Y1, rz=180), W, 'n'), (T(X, K, rz=90), Y1 - K, 'e'), (T(-X, Y1, rz=-90), Y1 - K, 'o')): parapet(s, 'tp' + k, M, L, U - .02, [(0 if k == 'n' else .0, L if k == 'n' else L - .3 if k == 'e' else L, .95)] if k == 'n' else [((0, L - .31, .95) if k == 'e' else (.31, L, .95))], br, .3)
    # rooms
    if not twin:
        flight(s, 'st', T(x0 + .58, -2.7, F), 1.0, U - F, 17, 5.2 / 17, 1, 'shbrown', 'limein'); rail(s, 'rl', [(x0 + 1.16, 2.6), (x0 + 1.16, -2.62), (x0, -2.62)], U); inwall(s, 'p0', T(-cw - .0, H + .02, rz=90), K - H - .04, F, U - .12, [(1.1, 1.2, 2.2), (K - H - 1.0, 1.1, 2.2)], 'limein', 'limein', .12, seed); inwall(s, 'p1', T(cw + .12, H + .02, rz=90), K - H - .04, F, U - .12, [(2.6, 1.2, 2.2)], 'limein', 'papers2', .12, seed + 1)
        inwall(s, 'p2', T(cw + .12, H + .02, rz=90), K - H - .04, U, Z - .12, [(3.0, 1.1, 2.15)], 'limein', 'papers2', .12, seed + 2)
        b = MB(); M = T(0, K); ybox(b, -1.1, 1.1, -.62, -.12, .92, .98, 'lack', M @ T(0, 0, F)); [ybox(b, x - .04, x + .04, y - .04, y + .04, 0, .92, 'lack', M @ T(0, 0, F)) for x in (-1.0, 1.0) for y in (-.56, -.18)]; ybox(b, -1.0, 1.0, -.58, -.54, .72, .9, 'lack', M @ T(0, 0, F)); [b.lathe([(0, .98), (.05, .98), (.06, 1.02), (.02, 1.06), (.025, 1.2), (.0, 1.22)], 'brass', 8, M=M @ T(x, -.36, F)) for x in (-.5, .5)]; b.lathe([(0, .98), (.1, .98), (.13, 1.08), (.1, 1.12), (0, 1.1)], 'brass', 10, M=M @ T(0, -.36, F)); s.put(b, 'alttari', 'panel', 'wood', [mbox(M, (0, -.37, F + .5), (1.1, .25, .5))], inner=True, hp=30); b = MB(); painting(b, T(0, K), 0, F + 2.0, .7, 1.2, 'lake'); s.put(b, 'taulu', 'window', 'wood', [box(0, K - .05, F + 2.0, .36, .04, .6)], inner=True, ghost=True, hp=6)
        roundtable(s, 'pt', .1, .2, F, .6, None, 4, seed); bed(s, 'bd', X - 1.15, -1.0, F, 0, 'darkwood', True); dresser(s, 'dr', x1 - .27, 1.6, F, -90, mirror=True); table(s, 'tk', X - 1.5, Y0 + 1.6, F, 1.3, .8, 0, on=(('lamp', .3, .1),)); chair(s, 'ck', X - 1.5, Y0 + 2.4, F, 8); goods(s, 'sk', [('sack', -X + 1.1, Y0 + .8, F, seed), ('tub', -X + 2.5, Y0 + .8, F, 1)]); b = MB(); [jar(b, -cw + .5 + k * .0, H - .5 - k * .62, F - .06, .27, .62, mat='glazeb' if k else 'quarry') for k in range(2)]; jar(b, cw - .45, Y0 + .75, F - .06, .34, .7, mat='glazeg'); s.put(b, 'ruukut', 'window', 'brick', [box(-cw + .5, H - .8, F + .25, .27, .55, .3), box(cw - .45, Y0 + .75, F + .28, .3, .3, .33)], hp=14)
        bed(s, 'bd2', X - 1.15, .6, U, 0); bed(s, 'bd3', .0, 1.7, U, 90); cupboard(s, 'kp2', X - 1.4, Y0 + .6, U, 180, w=1.2, mat='darkwood'); table(s, 'tk2', -.1, -1.3, U, 1.2, .7, 0, on=(('radio', .2, .1),)); chair(s, 'c2', -.1, -.6, U, 10); trunk(s, 'tr', -X + 1.7, Y0 + 1.0, U, 6)
        kx = [2.6]; rubbles(s, ((0, 0, 8, 4.6), (X - 1.5, -4.2, 2.6, 3)), F, (br, 'planks', 'wood'))
    else:
        inwall(s, 'pm', T(.06, H + .02, rz=90), K - H - .04, F, U - .12, [], 'papers', 'greenl', .12, seed); inwall(s, 'pk', T(.06, K, rz=90), Y1 - th - K, F, U - .16, [], 'limein', 'limein', .12, seed + 1); b = MB(); ybox(b, -.08, .08, Y0 + th, H, F - .1, 2.4, 'shwhite'); ybox(b, -.13, .13, Y0 + th, H, 2.4, 2.5, 'tongwa'); s.put(b, 'vali', 'wall', 'brick', [box(0, (Y0 + th + H) / 2, 1.2, .08, (H - Y0 - th) / 2, 1.25)], hp=120)
        for g in (-1, 1): roundtable(s, f'pt{g + 1}', g * 2.6, .2, F, .55, None, 4, seed + g); bed(s, f'bd{g + 1}', g * (X - 1.0), -.4, F, 0, 'darkwood'); dresser(s, f'dr{g + 1}', g * (X - th - .27), 1.9, F, -90 * g); cupboard(s, f'kp{g + 1}', g * .45 + g * .3, 2.6, F, 0, 1.0, 1.9, 'tealv' if g < 0 else 'darkwood')
        kx = [-3.0 + .0, 1.4]; rubbles(s, ((0, 0, 8, 4.6),), F, (br, 'planks', 'wood'))
    for i, x in enumerate(kx if not twin else (-X + 1.2, X - 1.2)): b = MB(); O = T(x if not twin else x, K + .5, F); ybox(b, -.7, .7, -.4, .4, 0, .8, 'brick', O, ch=.02); [b.lathe([(0, .02), (.2, .06), (.28, .16), (.3, .16), (.3, .13)], 'iron', 12, M=O @ T(k, 0, .7)) for k in (-.33, .33)]; [ybox(b, k - .12, k + .12, .39, .42, .15, .4, 'dark', O) for k in (-.33, .33)]; s.put(b, f'liesi{i}', 'fixed', 'brick', [mbox(O, (0, 0, .4), (.7, .4, .4))], inner=True)
    goods(s, 'hk', [('sack', X - 1.0 if not twin else .5, Y1 - .8, F, 3), ('tub', -X + 1.0 if not twin else -.5, Y1 - .8, F, 1)])
    # roofs: the hall with its ridge along the lane, both wings falling towards the courtyard
    R_ = T(0, (H + K) / 2); sv = s.G.copy(); s.G = sv @ R_; Dm = K - H; zr = tile_roof(s, W - .5, Dm, Z, 29, .4, .0, 4, 2, 'tongwa', 'planks', None, 60, id='r'); crest(s, 'cr', -X + .3, X - .3, zr + .02, .22, .12); s.G = sv
    for g in (-1, 1):
        P = 24; t = math.tan(rad(P)); c = math.cos(rad(P)); L = (ws + .3) / c; Mw = Matrix.Translation((g * (cw - .3), (Y0 + H) / 2, Z - .12)) @ Matrix.Rotation(rad(90 if g < 0 else -90), 4, 'Z') @ Matrix.Rotation(rad(P), 4, 'X') if False else Matrix.Translation((g * (cw - .3), (Y0 + H) / 2, Z - .06)) @ Matrix.Rotation(rad(90 * g), 4, 'Z') @ Matrix.Rotation(rad(P), 4, 'X'); hw = (H - Y0) / 2 + .32; pslope(s, f'w{"ab"[g > 0]}', Mw, [(-hw, 0), (hw, 0), (hw, L), (-hw, L)], 2, 1, 'tongwa', 'planks', (0, 1, 3), None, 60); zt = Z + ws * t
        for y, k in ((Y0, 0), (H + .02, 1)): b = MB(); A = [(g * cw, Z - .02), (g * X, Z - .02), (g * X, zt - .02)]; A = A if g > 0 else [A[1], A[0], A[2]]; [b.add([(p[0], y + o, p[1]) for p in A], [(0, 1, 2) if o == 0 else (2, 1, 0)], [[p for p in (A if o == 0 else A[::-1])]], br if k == 0 else 'shwhite', False) for o in (0, th)]; s.put(b, f'kolm{g + 1}{k}', 'wall', 'brick', [box(g * (cw + ws * .66), y + th / 2, Z + (zt - Z) * .33, ws * .32, th / 2, (zt - Z) * .33)], hp=120)
    zg = Z + ws * math.tan(rad(24)); [stepgable(s, 'pa' + k, g * (X - th / 2), Y0, K, max(zr, zg) + 1.15, zg + .45, br, th) for g, k in ((1, 'e'), (-1, 'o'))]
    bulbs(s, ((-2.6, .3, F + 2.4), (2.6, .3, F + 2.4), (-2, 4.6, F + 2.4), (2.2, 4.6, F + 2.4)) if twin else ((0, .3, F + 2.4), (X - 1.5, -3.6, F + 2.4), (X - 1.5, .6, F + 2.4), (0, 4.6, F + 2.4), (.3, -.2, U + 2.1), (X - 1.5, .2, U + 2.1)))
    b = MB(); f_ = foot(b, -X, X, Y0, Y1, F, 'granite', .03, ledge=.3); B = [f_]; [ybox(b, -X + g[0] - .75, -X + g[0] + .75, Y0 - .3, Y0 + .3, -.1, .12, 'granite') for g in G]; s.put(b, 'base', 'fixed', 'rock', B); return s
def lo_iso(): return house('lo_iso', seed=3)
def lo_iso2(): return house('lo_iso2', seed=8, gate=1, red=True)
def lo_pari(): return house('lo_pari', twin=True, seed=5, gate=2)
def lo_pari2(): return house('lo_pari2', twin=True, seed=6, gate=1, red=True)
# ------------------------------------------------------------------ gate of the lane, a room above an arch
def lo_portti():
    s = town('lo_portti'); W, D, A, Z1, Z2 = 9.0, 5.0, 3.6, 4.4, 7.7; X, Y = W / 2, D / 2; th = .4
    for g in (-1, 1):  # two legs with a room for the keeper
        for d, M, L in (('s', T(-X if g < 0 else A / 2, -Y), X - A / 2), ('n', T(-A / 2 if g < 0 else X, Y, rz=180), X - A / 2)): mock(s, f'j{d}{g + 1}', M, L, 0, Z1, [(L / 2, 1.0, 1.1, 2.7, {'lit': 5 + g} if d == 's' else {'dark': True})], 'shgreyb', style='key', seed=g + 5, depth=.4)
        for k, M in ((0, T(g * A / 2, Y if g > 0 else -Y, rz=-90 if g > 0 else 90)), (1, T(g * X, -Y if g > 0 else Y, rz=90 if g > 0 else -90))): mock(s, f'j{"io"[k]}{g + 1}', M, D, 0, Z1, [], 'shgreyb', seed=g + 9 + k, depth=.4)
    b = MB(); n = 14; R_ = A / 2; za = Z1 - 1.9; P = [(R_ * math.cos(math.pi * k / n), za + 1.35 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    for sg, y in ((-1, -Y), (1, Y)):
        for k in range(n):
            (p, q), (r, t) = P[k], P[k + 1]; f = [(p, y, q), (p, y, Z1), (r, y, Z1), (r, y, t)]; quad(b, f if sg < 0 else f[::-1], 'shgreyb', cell=9); an = math.atan2((q + t) / 2 - za, (p + r) / 2); b.box(((p + r) / 2 + math.cos(an) * .12, y + sg * .02, (q + t) / 2 + math.sin(an) * .12), (.3, .1, math.dist((p, q), (r, t)) + .03), 'trimstone' if k % 2 else 'shred', (0, -math.degrees(an), 0))
    for k in range(n): (p, q), (r, t) = P[k], P[k + 1]; quad(b, [(p, -Y, q), (r, -Y, t), (r, Y, t), (p, Y, q)][::-1], 'shwhite', cell=9)
    s.put(b, 'kaari', 'fixed', 'brick', [box(g * (R_ - .15), 0, Z1 - .85, .3, Y, .85) for g in (-1, 1)] + [box(0, 0, Z1 - .27, R_, Y, .27)])
    Mx = sides(W, D); op = lambda k: {'lit': k}
    mock(s, 'ys', Mx[0], W, Z1, Z2, [(1.5, 1.1, Z1 + .8, Z1 + 2.5, op(3)), (3.4, 1.1, Z1 + .8, Z1 + 2.5, op(6)), (5.6, 1.1, Z1 + .8, Z1 + 2.5, op(1)), (7.5, 1.1, Z1 + .8, Z1 + 2.5)], 'shred', secs=2, style='key', seed=4); mock(s, 'yn', Mx[2], W, Z1, Z2, [(2.5, 1.1, Z1 + .8, Z1 + 2.5, op(9)), (6.5, 1.1, Z1 + .8, Z1 + 2.5)], 'shred', secs=2, style='none', seed=6); [mock(s, 'yeo'[0] + 'eo'[k > 1], Mx[k], D, Z1, Z2, [], 'shred', seed=k) for k in (1, 3)]
    sh = Shell(s, W, D); b = MB(); [moulding(b, sh, z, [(0, .14, .06), (.14, .28, .14)], 'trimstone') for z in (Z1 - .1, Z2 - .28)]; s.put(b, 'lista', 'window', 'brick', [box(0, 0, Z1, X + .1, Y + .1, .1)], ghost=True, hp=90); flatroof(s, W, D, Z2, 'shred', .6); pediment(s, 'paaty', W, -Y, Z2 + .7, 'shred', 'trimstone', [(2.4, 0), (2.4, .4), (1.7, .55), (1.3, 1.1), (0, 1.35)]); board(s, 'nimi', T(0, -Y), 'katu1', 0, Z1 - .05 + .42, 2.6, .5); lanterns(s, 'lyhdyt', T(0, -Y - .5), [(x, 0, 3.4, .24, 'lanternw', .7) for x in (-2.3, 2.3)]); b = MB(); [strut(b, (x, -Y, 4.35), (x, -Y - .55, 4.35), .04, .04, 'iron') for x in (-2.3, 2.3)]; s.put(b, 'varret', 'window', 'steel', [box(x, -Y - .3, 4.35, .03, .3, .03) for x in (-2.3, 2.3)], ghost=True, hp=20); return s
# ------------------------------------------------------------------ small things of the lanes
def cloths(b, x0, x1, y, z, q, M=None, n=5):
    C = ('linen', 'kangasb', 'linen', 'velvet', 'kangasg', 'shblue', 'linen', 'silkp'); x = x0 + .15
    while x < x1 - .3:
        w = q.uniform(.4, .85); w = min(w, x1 - x - .05); h = q.uniform(.5, 1.05); m = q.choice(C); k = q.random(); e = .05
        if k < .55: P = [(x, z), (x, z - h), (x + w, z - h + q.uniform(-.05, .05)), (x + w, z)]
        elif k < .8: P = [(x, z), (x, z - .22), (x + w * .22, z - .22), (x + w * .24, z - h), (x + w * .76, z - h), (x + w * .78, z - .22), (x + w, z - .22), (x + w, z)]
        else: P = [(x, z), (x + w * .06, z - h), (x + w * .42, z - h), (x + w * .5, z - .3), (x + w * .58, z - h), (x + w * .94, z - h), (x + w, z)]
        sw = q.uniform(-.09, .09); V = [(p, y + (z - r) * sw, r) for p, r in P]; uv = [(p, r) for p, r in P]; b.add(V, [tuple(range(len(P)))], [uv], m, False, M); b.add([(a, c + .008, d) for a, c, d in V], [tuple(range(len(P)))[::-1]], [uv[::-1]], m, False, M); x += w + q.uniform(.03, .2)
def laundry(name, L, seed):
    """Bamboo poles from house to house with washing on them; they rest in iron hooks on both walls. Along x."""
    s = town(name); q = random.Random(seed); b = MB(); bx = []
    for k in range(3): y, z = (k - 1) * .95, 3.75 + .38 * (k % 2); b.tube([(-L / 2 - .05, y, z), (L / 2 + .05, y, z)], .028, 'bambu', 6); [b.box((g * (L / 2 + .0), y, z - .05), (.12, .03, .05), 'iron') for g in (-1, 1)]; cloths(b, -L / 2 + .2, L / 2 - .2, y, z - .02, q); bx.append(box(0, y, z - .4, L / 2, .05, .45))
    s.put(b, 'pyykki', 'window', 'cloth', bx, ghost=True, hp=8); return s
def lo_pyykki(): return laundry('lo_pyykki', 3.3, 2)
def lo_pyykki2(): return laundry('lo_pyykki2', 3.3, 11)
def lo_kaivo():
    s = town('lo_kaivo'); b = MB(); b.lathe([(.36, -.1), (.52, -.1), (.55, .1), (.5, .52), (.46, .56), (.36, .56), (.34, .1)], 'granite', 14); b.lathe([(0, .12), (.35, .12)], 'dark', 14); ybox(b, -1.3, 1.3, -1.2, 1.2, -.12, .05, 'granite', ch=.02); b.lathe([(.13, 0), (.17, .3), (.15, .3), (.11, .03), (0, .03)], 'wood', 12, M=T(.85, .4, .05)); b.tube([(.7, .4, .34), (.85, .4, .52), (1.0, .4, .34)], .012, 'iron', 5); s.put(b, 'kaivo', 'fixed', 'rock', [box(0, 0, .25, .46, .46, .32), box(0, 0, -.03, 1.3, 1.2, .08)]); return s
def lo_keittio():
    """Stall with noodle soup: steamer baskets, a stove, a cloth roof and two lanterns."""
    s = town('lo_keittio'); b = MB(); ybox(b, -1.1, 1.1, -.45, .45, .78, .84, 'shbrown'); [ybox(b, x - .04, x + .04, y - .04, y + .04, 0, 2.25 if y > 0 else 2.0, 'shbrown') for x in (-1.06, 1.06) for y in (-.42, .42)]; ybox(b, -1.06, 1.06, -.4, .4, .3, .34, 'shbrown'); s.put(b, 'runko', 'panel', 'wood', [box(0, 0, .42, 1.1, .45, .42), box(0, 0, 2.1, 1.1, .45, .05)], hp=50); b = MB()
    for k in range(3): b.lathe([(0, 0), (.2, 0), (.2, .11), (.19, .12), (0, .13)], 'punos', 14, M=T(.55, .05, .84 + k * .125))
    b.lathe([(.22, 0), (.27, .3), (.25, .32), (0, .3)], 'iron', 14, M=T(-.45, 0, .84)); [b.lathe([(0, 0), (.035, 0), (.07, .05), (.062, .052), (.03, .01), (0, .01)], 'enamel', 9, M=T(x, -.28, .84 + z)) for x, z in ((0, 0), (0, .03), (.16, 0), (.9, 0))]; s.put(b, 'korit', 'window', 'wood', [box(.55, 0, 1.0, .2, .2, .2), box(-.45, 0, 1.0, .25, .25, .16)], hp=10)
    b = MB(); P = [(-1.25, -.85, 1.95), (1.25, -.85, 1.95), (1.25, .5, 2.32), (-1.25, .5, 2.32)]; quad(b, P, 'kangasb', cell=1); quad(b, [(x, y, z - .01) for x, y, z in P[::-1]], 'kangasb', cell=1); quad(b, [(-1.25, -.85, 1.75), (1.25, -.85, 1.75), (1.25, -.85, 1.95), (-1.25, -.85, 1.95)], 'kangasb', cell=1); pict(b, 'r2', (-.9, -.9, 1.55), .3, .9) if False else None; s.put(b, 'katos', 'window', 'canvas', [box(0, -.2, 2.12, 1.25, .68, .12)], ghost=True, hp=8); lanterns(s, 'lyhdyt', T(0, -.8), [(-1.0, 0, 1.55, .17, 'lanternr', .16), (1.0, 0, 1.55, .17, 'lanternr', .16)])
    for i, x in enumerate((-.8, .1, .9)): b = MB(); C = T(x, -1.15 - (i % 2) * .15); ybox(b, -.2, .2, -.13, .13, .42, .46, 'shbrown', C); [ybox(b, g * .16 - .02, g * .16 + .02, -.11, .11, 0, .42, 'shbrown', C) for g in (-1, 1)]; s.put(b, f'jakkara{i}', 'panel', 'wood', [mbox(C, (0, 0, .23), (.2, .13, .23))], hp=9)
    return s
def lo_ruukut():
    s = town('lo_ruukut'); b = MB(); q = random.Random(4); B = []
    for x, y, r, h, m in ((-.7, 0, .36, .78, 'quarry'), (.05, .1, .3, .6, 'glazeg'), (.62, -.1, .24, .46, 'glazeb'), (-.2, -.5, .2, .34, 'quarry')): jar(b, x, y, 0, r, h, mat=m); B.append(box(x, y, h / 2, r * .8, r * .8, h / 2))
    s.put(b, 'r', 'window', 'brick', B, hp=16); return s
def lo_riksa():
    """Rickshaw with its hood folded back."""
    s = town('lo_riksa'); b = MB()
    for g in (-1, 1): C = T(g * .52, 0, .56, rz=90); W = C @ T(rx=90); b.tube([(math.cos(a) * .54, math.sin(a) * .54, 0) for a in np.linspace(0, 6.283, 25)], .026, 'rubber', 6, M=W); [b.tube([(0, 0, 0), (math.cos(a) * .53, math.sin(a) * .53, 0)], .008, 'chromep', 4, M=W, caps=False) for a in np.linspace(0, 6.283, 13)[:-1]]; b.tube([(0, 0, -.05), (0, 0, .05)], .05, 'brass', 8, M=W); b.tube([(g * .38, .75, .62), (g * .38, -.6, .66), (g * .34, -1.4, .8), (g * .3, -2.2, .14)], .028, 'lack', 6)
    b.tube([(-.55, 0, .56), (.55, 0, .56)], .022, 'iron', 6); b.tube([(-.3, -2.05, .24), (.3, -2.05, .24)], .024, 'lack', 6); ybox(b, -.42, .42, -.45, .3, .66, .84, 'lack', ch=.02); ybox(b, -.4, .4, -.42, .22, .84, .95, 'velvet', ch=.03); b.box((0, .3, 1.16), (.84, .09, .56), 'velvet', (-12, 0, 0), ch=.03); [b.box((g * .42, -.05, .98), (.05, .6, .3), 'lack', ch=.015) for g in (-1, 1)]; ybox(b, -.36, .36, -1.0, -.55, .5, .54, 'lack'); [b.box((0, .42 + k * .06, 1.36 - k * .05), (.9, .05, .3), 'tinblack', (30 + k * 12, 0, 0)) for k in range(4)]; [b.lathe([(.05, 0), (.06, .12), (.03, .16), (0, .16)], 'brass', 8, M=T(g * .48, -.4, .8)) for g in (-1, 1)]
    s.put(b, 'riksa', 'panel', 'wood', [box(0, 0, .72, .5, .5, .35), box(0, .32, 1.15, .42, .1, .3), box(0, -1.3, .6, .4, .7, .08)], hp=45); return s
if __name__ == '__main__': main('shkujat', [lo_iso, lo_iso2, lo_pari, lo_pari2, lo_portti, lo_pyykki, lo_pyykki2, lo_kaivo, lo_keittio, lo_ruukut, lo_riksa])
