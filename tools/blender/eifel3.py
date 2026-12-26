"""Two ruins with the same plan: the church of Vossenack and the burnt manor barn of Kommerscheidt. Run: FF_SUMMER=1 tools/blender/build.sh eifel3.py kirche gutshof"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eifel import *
def ruine(name, church):
    """Hall without a roof and half a tower. Ways in: the portal at the front, the breach at the back, the big window in the end wall, the door of the tower. A stair in the tower leads to a gallery over the hall and to a lookout seven metres up."""
    s = town(name); s.sky = .8; F, Z, WN, D, TW, th = .3, 3.95, 14.4, 8.8, 6.0, .7; cx, tx = 3.0, 3.0 - 7.2 - 3.0; q = random.Random(12); out = 'palow' if church else 'bruchstone'; two = ['palod2', 'palow'] if church else ['bruchstone', 'palow']; core = 'bruchstone'; L1, L2, ZT = 4.0, 7.2, 8.1; Zg = lambda x, y: 0
    s.smoke = lambda p, N: min(1, .06 + .32 * max(0, min(1, (p[2] - 2.6) / 2.6)) + .3 * math.exp(-((p[0] - 6) ** 2 + (p[2] - 4) ** 2) / 7) + .22 * max(0, 1 - p[2] / .9))
    wz = (F + 1.35, F + 3.35); rise = .55; W_ = {'s': [(-5.4, 1.1, *wz), (-2.5, 1.1, *wz), (.4, 1.1, *wz), (5.9, 1.1, *wz)], 'n': [(-5.4, 1.1, *wz), (4.9, 1.1, *wz)], 'e': [(.0, 1.9, F + .95, F + 3.4)]}
    def arches(o, d, i, p, w, a, e, r=rise, g=True):
        M = o.F[d]; u = o.u(d, p)
        if church: archtop(s, f'{d}a{i}', M, u, w - .02, e, r, o.th, out, two[1], 'trimstone' if w > 1.5 else None); g and grille(s, f'{d}g{i}', M, u, w, a, e, o.th, r, i)
        else:
            b = MB(); ybox(b, u - w / 2 - .25, u + w / 2 + .25, -o.th / 2 - .03, o.th / 2 + .03, e - .02, e + .22, 'kohle', M); ybox(b, u - w / 2 - .06, u + w / 2 + .06, -o.th / 2 - .06, -o.th / 2 + .1, a - .1, a + .01, 'granite', M); g and [ybox(b, u + k - .035, u + k + .035, -.05, .05, a, e, 'kohle', M) for k in ((0,) if i % 2 else (0, -w * .28))]; s.put(b, f'{d}a{i}', 'window', 'wood', [mbox(M, (u, 0, (a + e) / 2), (w / 2, .06, (e - a) / 2))], ghost=True, hp=24)
    with s.at(T(cx, 0), 'h'):
        o = Ruin(s, WN, D, th, 2.1); o.reveal = two[1]; o.core = core; x0, x1, y0, y1 = inner(o); H = WN / 2; H_ = y1 - .72; zz = [F, F + 1.3, Z]; top_ = lambda x: .25 + 1.5 * G_(x, -6.4, 2.2) + 1.2 * G_(x, 6.6, 1.4) + .5 * G_(x, 1.6, .8)
        o.run('s0', 's', -H, H, F, Z, out, two, W_['s'], [(3.2, 1.9, 2.85)], 1, zz); o.run('n0', 'n', -H, -1.7, F, Z, out, two, W_['n'][:1], (), 2, zz); o.run('n1', 'n', 2.7, H, F, Z, out, two, W_['n'][1:], (), 3, zz); o.run('e0', 'e', y0, y1, F, Z, out, two, W_['e'], (), 4, zz)
        o.top('ts', 's', -H, H, Z, top_, out, two[1], 8, 5); o.top('tn0', 'n', -H, -1.7, Z, lambda x: 1.5 * G_(x, -7, 2.0) + .1, out, two[1], 3, 6); o.top('tn1', 'n', 2.7, H, Z, lambda x: 1.5 * G_(x, 7.2, 2.0) + .1, out, two[1], 3, 7); o.top('br', 'n', -1.7, 2.7, F, lambda x: 3.5 * G_(x, -1.9, .42) + 3.4 * G_(x, 2.9, .42) + .1, out, two[1], 4, 8); o.top('te', 'e', y0, y1, Z, lambda y: max(.15, (3.5 - abs(y) * .92) * (1 if y > -1.4 else .38)), out, two[1], 6, 9)
        for d in 'sne': [arches(o, d, i, *w, r=rise if w[1] < 1.5 else .8, g=not (d == 'e' or (d == 's' and i == 2))) for i, w in enumerate(W_[d])]
        arches(o, 's', 9, 3.2, 1.9, F, F + 2.85, .75, False); simpledeck(s, 'fl', o, F, 'stone' if church else 'granite', 4, 3, kind='fixed'); deck(s, 'fl2', -H - .02, x0, y0, y1, F, 'stone' if church else 'granite', 1, 3, kind='fixed'); [(o.run(f'o{k}', 'o', *p, F, Z, out, two, (), (), 11 + k, zz), o.top(f'to{k}', 'o', *p, Z, lambda y: 1.2, out, two[1], 1, 70 + k)) for k, p in enumerate(((-H_ - .72, -2.95), (2.95, H_ + .72)))]; b = MB(); M4 = sides(WN, D)
        for k, d in ((0, 's'), (2, 'n')):  # buttresses, or stout corner stones
            for p in (-7.0, -4.0, 1.75 if d == 's' else -9, 4.6 if d == 's' else 3.0, 7.0):
                if p < -8: continue
                u = o.u(d, p); (ybox(b, u - .24, u + .24, -.38, .02, 0, 2.9, 'trimstone', M4[k]), b.box((u, -.17, 3.0), (.46, .5, .1), 'schiefer', (38, 0, 0), M=M4[k])) if church else [b.box((u + (.05 if j % 2 else -.05), -.02, .25 + j * .46), (.5 if j % 2 else .36, .1, .42), 'granite', ch=.02, M=M4[k]) for j in range(8)]
        s.put(b, 'pfeiler', 'fixed', 'rock', [mbox(M4[k], (o.u(d, p), -.18, 1.45), (.24, .2, 1.45)) for k, d in ((0, 's'), (2, 'n')) for p in (-7.0, -4.0, 1.75 if d == 's' else -9, 4.6 if d == 's' else 3.0, 7.0) if p > -8]); b = MB()
        # burnt timbers of the roof
        zr = Z + 4.4; P_ = [((x, sy * (D / 2 - .4), Z + .3 + 1.3 * G_(x, -6.4, 2.2)), (x + .1 * sy, 0, zr - (.0 if x < -5 else .2))) for x in (-6.4, -4.9) for sy in (-1, 1)]; [strut(b, p, e, .17, .19, 'kohle') for p, e in P_]; strut(b, (-7.1, 0, zr + .02), (-3.6, 0, zr - .05), .17, .2, 'kohle'); [strut(b, (x, -2.2, Z + 2.55), (x, 2.2, Z + 2.55), .13, .15, 'kohle') for x in (-6.4,)]; s.put(b, 'sparren', 'roof', 'wood', [box(-5.6, 0, zr - .1, 1.6, .3, .2)], hp=160)
        P2 = [((-1.2, -3.4, F + 2.5), (1.6, -.8, F + .15)), ((6.2, 3.3, F + 2.9), (4.2, .6, F + .2)), ((-.4, 1.0, F + .22), (3.0, 2.6, F + .45))]; b = MB(); [strut(b, p, e, .2, .22, 'kohle') for p, e in P2]; s.put(b, 'balken', 'fixed', 'log', [mbox(along(p, e), (math.dist(p, e) / 2, 0, 0), (math.dist(p, e) / 2, .1, .11)) for p, e in P2])
        hb = lambda X, Y: F - .04 + max(0, .62 * G_(X, .9, 2.2) * G_(Y, 2.9, 1.7) + .55 * G_(X, 6.3, 1.0) * G_(Y, -2.6, 1.2) + .3 * G_(X, -1.6, 1.4) * G_(Y, -3.2, .9) + .07 * nz(X * 2.4, Y * 2.4)); b = MB(); grid(b, x0, x1, y0, y1 + .5, hb, 'sora', 24, 16)
        litter(b, [(x, y, hb(x, y) - F + .05) for x, y in ((q.uniform(-2.4, 3.6), q.uniform(1.3, 4.2)) for _ in range(20))] + [(x, y, hb(x, y) - F + .04) for x, y in ((q.uniform(5.2, 6.6), q.uniform(-3.6, -1.6)) for _ in range(8))], 8, F, ('bruchstone', 'bruchstone', out, 'schiefer', 'kohle')); s.put(b, 'schutt', 'fixed', 'rock', [box(.9, 3.3, F + .2, 1.2, .5, .22), box(6.2, -2.9, F + .18, .5, .6, .2)])
        SB = MB(); B, f = slope(SB, 2.1, -.5, .8, 0, F + .02, .9, 6); MR = T(.5, D / 2 + .1, 0, rz=90); litter(SB, [(x, y, f(x, y)) for x, y in ((q.uniform(0, 2.4), q.uniform(-1.6, 1.6)) for _ in range(20))], 17, 0, ('bruchstone', 'bruchstone', out, 'schiefer')); SB.v = [(MR @ V(p_))[:] for p_ in SB.v]; s.put(SB, 'halde', 'fixed', 'rock', [mbox(MR, (k[0], -k[2], k[1]), (k[3], k[5], k[4])) for k in B])
        fallen(s, 'k0', -3.6, 2.3, F, 24, 2.3, 1.1, .4, 41, 14, out, two[1], two[1]); fallen(s, 'k1', 4.4, -.6, F, 74, 2.1, 1.15, .4, 43, -12, out, two[1], two[1])
        for i, (x, y, rz) in enumerate(((-3.9, -2.3, 90), (-2.0, -2.2, 86), (-.2, -2.1, 95), (1.9, -.4, 78))):  # pews, or mangers: the same to kneel behind
            b = MB(); M = T(x, y, F, rz=rz)
            if church: b.box((0, 0, .45), (2.3, .36, .05), 'darkwood', ch=.004, grain=0, M=M); b.box((0, .2, .7), (2.3, .04, .5), 'darkwood', (-7, 0, 0), ch=.004, grain=0, M=M); [b.box((sx * 1.13, .04, .46), (.05, .46, .92), 'darkwood', ch=.01, grain=2, M=M) for sx in (-1, 1)]; b.box((0, .27, .9), (2.3, .2, .035), 'darkwood', ch=0, grain=0, M=M)
            else: [b.box((0, sy * .2, .66), (2.3, .04, .46), 'barn', (sy * -12, 0, 0), ch=0, grain=0, M=M) for sy in (-1, 1)]; b.box((0, 0, .46), (2.3, .3, .05), 'barn', ch=0, grain=0, M=M); [b.box((sx * 1.05, 0, .46), (.08, .5, .92), 'balken', ch=0, grain=2, M=M) for sx in (-1, 1)]; pillow(b, -1.0, 1.0, -.16, .16, .55, .2, M, mat='hay')
            s.put(b, f'bank{i}', 'panel', 'wood', [mbox(M, (0, .08, .46), (1.15, .24, .46))], inner=True, hp=55)
        b = MB(); X = 6.1
        if church: b.box((X, 1.3, F + .5), (.8, 1.7, 1.0), 'trimstone', ch=.02); b.box((X, 1.3, F + 1.03), (.95, 1.9, .1), 'granite', ch=.015); b.lathe([(0, 0), (.08, 0), (.03, .05), (.025, .3), (.05, .32), (0, .34)], 'brass', 9, M=T(X, 1.9, F + 1.08)); bell(b, 2.6, 2.6, F + 1.15, .5, M=None) if False else None
        else: b.box((X, 1.3, F + .5), (.8, 1.7, 1.0), 'bruchstone', ch=.04); b.box((X, 1.3, F + 1.03), (.95, 1.9, .1), 'granite', ch=.03)
        s.put(b, 'altar', 'fixed', 'rock', [box(X, 1.3, F + .54, .45, .92, .54)]); s.mark('lamp', 3.4, 0, F + 1.6) if False else None
        # gallery at the tower
        b = MB(); gx = x0 + 2.3; ybox(b, -H - .02, gx, y0 + .02, y1 - .02, L1 - .12, L1, 'planks', grain=1); [ybox(b, a, a + .18, y0 + .02, y1 - .02, L1 - .34, L1 - .12, 'balken', grain=1) for a in (x0 + .15, gx - .25)]; [b.box((gx - .16, y, (F + L1) / 2 - .15), (.2, .2, L1 - F - .35), 'balken', ch=.01, grain=2) for y in (-2.6, 2.6)]; [strut(b, (gx - .16, y, L1 - 1.0), (gx - .16, y * .72, L1 - .3), .1, .12, 'balken') for y in (-2.6, 2.6)]; s.put(b, 'empore', 'beam', 'wood', [box((gx - H) / 2, 0, L1 - .08, (gx + H) / 2 + .03, y1, .08)] + [box(gx - .16, y, (F + L1) / 2 - .1, .1, .1, (L1 - F) / 2 - .12) for y in (-2.6, 2.6)], hp=330); guard(s, 'ge', [(gx - .04, y0 + .1), (gx - .04, 1.2)], L1); guard(s, 'ge2', [(gx - .04, 2.3), (gx - .04, y1 - .1)], L1)
        b = MB(); Bf = [foot(b, -WN / 2, WN / 2, -D / 2, D / 2, F, 'bruchstone', .1)] + steps(b, M4[0], o.u('s', 3.2), 2.7, F, 1, 'granite', run=.45); s.put(b, 'base', 'fixed', 'rock', Bf)
    with s.at(T(tx, 0), 't'):
        t = Ruin(s, TW, TW, th, 2.2); t.reveal = two[1]; t.core = core; a0, a1, b0, b1 = inner(t); h = TW / 2; w0 = [(-1.2, .7, F + 1.5, F + 2.8)]
        t.run('s0', 's', -h, h, F, L1, out, two, (), [(1.0, 1.35, 2.5)], 21, [F, F + 1.3, L1]); t.run('n0', 'n', -h, h, F, L1, out, two, [(1.2, .75, F + 1.3, F + 2.6)], (), 22, [F, F + 1.3, L1]); t.run('o0', 'o', b0, b1, F, L1, out, two, w0, (), 23, [F, F + 1.3, L1]); t.run('e0', 'e', b0, b1, F, L1, two, two, (), [(-.2, 1.45, 2.4)], 24, [F, F + 1.3, L1])
        ws = {'s': [(.3, .95, L1 + .95, L1 + 2.35)], 'n': [(.9, .95, L1 + .95, L1 + 2.35)], 'o': [(-1.55, .8, L1 + .95, L1 + 2.35)], 'e': []}
        for i, d in enumerate('seno'):
            t.run(d + '1', d, *((-h, h) if d in 'sn' else (b0, b1)), L1, L2, out, two[1], ws[d], [(1.7, 1.15, 2.1)] if d == 'e' else (), 25 + i); [arches(t, d, 5 + k, *w, r=.4, g=False) for k, w in enumerate(ws[d])]
            t.top('t' + d, d, *((-h, h) if d in 'sn' else (b0, b1)), L2, {'s': lambda x: 1.0 + 3.4 * G_(x, -2.9, 1.0) + .12 * nz(x * 2, 1), 'o': lambda y: 1.05 + 3.6 * G_(y, 2.6, 1.7) + 2.4 * G_(y, -2.6, .6), 'n': lambda x: 1.0 + 4.0 * G_(x, -2.8, 1.5), 'e': lambda y: .95 + .9 * G_(y, 2.4, .7)}[d], out, two[1], 5, 60 + i)
        [arches(t, d, 3, *w, r=.35, g=False) for d, w in (('n', (1.2, .75, F + 1.3, F + 2.6)), ('o', w0[0]))]; arches(t, 's', 4, 1.0, 1.35, F, F + 2.5, .5, False); b = MB()
        for M_, L in zip(sides(TW, TW), (TW,) * 4): [ybox(b, 0, L, -.08, .02, z - .14, z + .04, 'trimstone' if church else 'granite', M_) for z in (L1, L2)]; [[b.box((u + (.04 if (j + k) % 2 else -.04), -.02, .25 + j * .46), (.5 if j % 2 else .36, .1, .42), 'trimstone' if church else 'granite', ch=.02, M=M_) for j in range(15)] for k, u in enumerate((.26, L - .26))]
        s.put(b, 'ecken', 'fixed', 'rock', [box(0, 0, F / 2, .1, .1, .05)], ghost=True); simpledeck(s, 'fl', t, F, 'stone' if church else 'granite', 2, 2, kind='fixed'); run, land = .25, .95; xc = a0 + 1.07; ys = b1 - 10 * run - land; hole = (a0 - .1, xc + 1.08, ys, b1 + .1)
        for i, (za, ze) in enumerate(((F, L1), (L1, L2))): simpledeck(s, f'u{i}', t, ze, 'planks', 2, 2, hole=hole, th=.16, ceiling='planks', hp=320); dogleg(s, f'st{i}', T(xc, ys, za), 1.0, ze - za, 20 if i == 0 else 18, run, land, .1, 'balken', 1, 'planks'); guard(s, f'rl{i}', [(xc + 1.12, b1), (xc + 1.12, ys - .02)], ze)
        guard(s, 'rz', [(a0, ys - .03), (xc - .06, ys - .03)], L2); bulb(s, 1.2, -.6, F + 2.7, id='lamp0'); goods(s, 'g', [('box', 1.8, 1.9, F, 1), ('sack', 1.2, 1.9, F, 2)]); sacks(s, 'sk', .7, b0 + .3, L2, 3, 1, 2, 0, 11); b = MB(); Bf = [foot(b, -h, h, -h, h, F, 'bruchstone', .1)] + steps(b, sides(TW, TW)[0], t.u('s', 1.0), 2.0, F, 1, 'granite', run=.4); s.put(b, 'base', 'fixed', 'rock', Bf)
        b = MB(); [strut(b, p, e, .16, .18, 'kohle') for p, e in (((-2.4, 2.3, L2 + 3.6), (.6, .2, L2 + 2.7)), ((-2.4, -2.2, L2 + 1.9), (-2.3, 2.2, L2 + 3.4)))]; church and bell(b, -1.9, 1.2, L2 + 2.4, .42); s.put(b, 'glocke', 'beam', 'wood', [box(-1.9, 1.2, L2 + 2.6, .3, .3, .5)], hp=200)
    b = MB()
    if church:  # the helm of the tower lies in the churchyard
        K = T(tx - 1.6, 6.6, .5, rz=24) @ T(rx=82); R_ = 1.5; pts = lambda z, r: [(math.cos(rad(22.5 + 45 * k)) * r, math.sin(rad(22.5 + 45 * k)) * r, z) for k in range(8)]
        for k in range(8):
            if k in (2, 5): continue
            a = pts(0, R_); c = pts(3.6, .12); g = (a[k], a[(k + 1) % 8], c[(k + 1) % 8], c[k]); b.add(g, [(0, 1, 2, 3), (3, 2, 1, 0)], [[(0, 0), (1.1, 0), (.6, 3.6), (.5, 3.6)]] * 2, 'schiefer', False, K)
        [b.tube([p, c], .05, 'kohle', 5, M=K) for p, c in zip(pts(0, R_ - .05), pts(3.5, .1))]; b.tube([(0, 0, 3.4), (0, 0, 4.7)], .03, 'iron', 6, M=K); b.box((0, 0, 4.35), (.62, .04, .05), 'iron', M=K)
        S_ = [mbox(K, (0, 0, .8), (.95, .95, .8)), mbox(K, (0, 0, 2.3), (.45, .45, .8))]
    else:  # a hay wagon burnt down to the iron
        K = T(tx - 1.6, 6.6, .0, rz=24); [b.lathe([(.5, -.04), (.56, -.04), (.56, .04), (.5, .04), (.5, -.04)], 'rust', 20, M=K @ T(sx * .85, sy * 1.25 + .4, .56, ry=90 + 4 * sx)) for sx in (-1, 1) for sy in (-1, 1)]; [b.box((math.cos(a) * .27, math.sin(a) * .27, 0), (.5, .05, .05), 'kohle', (0, 0, math.degrees(a)), M=K @ T(sx * .85, sy * 1.25 + .4, .56, ry=90)) for sx in (-1, 1) for sy in (-1, 1) for a in np.linspace(0, 6.283, 9)[:-1]]; [b.box((x, .4, .86), (.16, 3.4, .12), 'kohle', ch=0, grain=1, M=K) for x in (-.5, -.15, .2, .55)]; [strut(b, (sx * .7, y, .85), (sx * 1.0, y + .1, 1.75), .07, .07, 'kohle', K) for sx in (-1, 1) for y in (-1.0, .2, 1.6)]; [b.box((0, sy * 1.25 + .4, .56), (1.9, .1, .12), 'rust', M=K) for sy in (-1, 1)]
        S_ = [mbox(K, (0, .4, .8), (.95, 1.7, .75))]
    s.put(b, 'helm', 'fixed', 'wood', S_); s.mark('door', 0, -D / 2 - 1.8, 0); return s
def kirche(): return ruine('kirche', True)
def gutshof(): return ruine('gutshof', False)
if __name__ == '__main__': main('eifel3', [kirche, gutshof])
