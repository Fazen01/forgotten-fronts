"""The great grain warehouse by the creek: concrete, five storeys, three of them and the roof can be walked on. Run: pk.sh shvarasto shvarasto"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shkit import *
from palatsikit import sacks, crate
class Always:
    """A heap that has lain outside the wall all along, not one that appears when the wall comes down."""
    def __init__(o, s): o.s = s
    def put(o, b, id, kind, mat, boxes): o.s.put(b, id, 'fixed', 'stone', boxes)
def cpanel(s, id, M, x0, x1, z0, top, holes, out, inn, th=.4, **k): k.pop('reveal', 0); k.pop('fine', 0); mpanel(s, id, M, x0, x1, z0, top, holes, out, inn, th=th, reveal='silo', fine=1.5, **k)
CO, IN = 'silo', 'greyl'; F, H4 = 1.1, 4.3; Z = [F + H4 * i for i in range(6)]
def mushroom(s, id, x, y, z0, z1):
    b = MB(); b.lathe([(.44, z0), (.44, z0 + .5), (.36, z0 + .55), (.34, z1 - 1.15), (.42, z1 - .85), (.7, z1 - .42), (1.02, z1 - .2)], CO, 8, smooth=False, M=T(x, y, rz=22.5)); ybox(b, x - 1.25, x + 1.25, y - 1.25, y + 1.25, z1 - .2, z1 - .02, CO); ybox(b, x - .46, x + .46, y - .46, y + .46, z0, z0 + .06, 'tubewhite' if False else 'gochre' if False else CO)
    s.put(b, id, 'fixed', 'concrete', [box(x, y, (z0 + z1) / 2, .33, .33, (z1 - z0) / 2), box(x, y, z1 - .12, 1.2, 1.2, .1), box(x, y, z1 - .5, .6, .6, .25)])
def irons(s, id, M, w, rise, n, run=.26):
    """Outside stair of iron: open treads, railing on both sides."""
    L = n * run; h = rise / n; b = MB(); bx = []
    for i in range(n): ybox(b, -w / 2, w / 2, i * run, (i + 1) * run + .02, (i + 1) * h - .035, (i + 1) * h, 'iron', M); bx.append(mbox(M, (0, (i + .5) * run, (i + 1) * h - .06), (w / 2, run / 2 + .02, .06)))
    for g in (-1, 1):
        strut(b, (g * w / 2, 0, -.02), (g * w / 2, L, rise - .1), .05, .22, 'rust', M); strut(b, (g * w / 2, 0, .95), (g * w / 2, L, rise + .95), .04, .04, 'rust', M); strut(b, (g * w / 2, 0, .5), (g * w / 2, L, rise + .5), .025, .025, 'rust', M); [b.tube([(g * w / 2, (i + .5) * run, (i + 1) * h), (g * w / 2, (i + .5) * run, (i + 1) * h + .93 - h * .3)], .016, 'rust', 5, M=M, caps=False) for i in range(0, n, 4)]
        bx.append([*mbox(M @ T(g * w / 2, L / 2, rise / 2 + .5) @ T(rx=math.degrees(math.atan2(rise, L))), (0, 0, 0), (.03, math.hypot(L, rise) / 2 - .15, .42))])
    s.put(b, id, 'fixed', 'steel', bx)
def grate(s, id, x0, x1, y0, y1, z, legs=(), rails='', gaps={}):
    b = MB(); ybox(b, x0, x1, y0, y1, z - .05, z, 'iron'); [ybox(b, *r, z - .22, z - .05, 'rust') for r in ((x0, x0 + .08, y0, y1), (x1 - .08, x1, y0, y1), (x0, x1, y0, y0 + .08), (x0, x1, y1 - .08, y1))]; bx = [box((x0 + x1) / 2, (y0 + y1) / 2, z - .1, (x1 - x0) / 2, (y1 - y0) / 2, .1)]
    for x, y in legs: ybox(b, x - .06, x + .06, y - .06, y + .06, -.2, z - .2, 'rust'); bx.append(box(x, y, z / 2, .06, .06, z / 2))
    for d in rails:
        p, q = {'s': ((x0, y0), (x1, y0)), 'n': ((x0, y1), (x1, y1)), 'e': ((x1, y0), (x1, y1)), 'w': ((x0, y0), (x0, y1))}[d]; a, e = gaps.get(d, (0, 1)); p, q = (p[0] + (q[0] - p[0]) * a, p[1] + (q[1] - p[1]) * a), (p[0] + (q[0] - p[0]) * e, p[1] + (q[1] - p[1]) * e); L = math.dist(p, q); n = max(1, round(L / 1.1)); [strut(b, (*p, z + h), (*q, z + h), .04, .04, 'rust') for h in (.5, .98)]; [b.tube([(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, z), (p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, z + .98)], .018, 'rust', 5, caps=False) for i in range(n + 1)]; bx.append(mbox(along((*p, z + .5), (*q, z + .5)), (L / 2, 0, 0), (L / 2, .03, .5)))
    s.put(b, id, 'fixed', 'steel', bx)
def slide(s, id, M, x, w, h, z, shift):
    """Sheet steel door on a rail, pushed aside."""
    b = MB(); X = x + shift; ybox(b, X - w / 2, X + w / 2, -.14, -.08, z, z + h, 'rust' if False else 'shdoor', M); [ybox(b, X - w / 2 + w * k / 3 - .04, X - w / 2 + w * k / 3 + .04, -.17, -.14, z, z + h, 'iron', M) for k in range(4)]; [ybox(b, X - w / 2, X + w / 2, -.17, -.14, q, q + .08, 'iron', M) for q in (z, z + h / 2, z + h - .08)]; b.tube([(x - w * .6 + min(0, shift), -.11, z + h + .12), (x + w * .6 + max(0, shift), -.11, z + h + .12)], .04, 'iron', 6, M=M); s.put(b, id, 'door', 'steel', [mbox(M, (X, -.12, z + h / 2), (w / 2, .05, h / 2))], hp=200)
def sh_varasto():
    s = town('sh_varasto'); W, D, th = 36.0, 24.0, .4; X, Y = W / 2, D / 2; sh = Shell(s, W, D, th, 3.0); x0, x1, y0, y1 = inner(sh); q = random.Random(7); bays = [-15, -9, -3, 3, 9, 15]; by = [-9, -3, 3, 9]; SX, SY = 14.6, 5.5  # stairwell in the north-east corner
    win = dict(kind='G', style='none', frame='iron', rev=CO, sill=CO, inn=IN); g = lambda z, w=4.4: (w, z + 1.15, z + 3.3); k0 = lambda P, z, w=4.4: [(p, *g(z, w)) for p in P]
    # ground floor: four loading doors, a small door to the east; the wall on the west side has been shot through
    sh.storey(0, Z[0], Z[1], CO, IN, {'s': k0((-15, -3, 3, 15), Z[0]), 'n': k0((-15, -3, 3), Z[0]), 'o': k0((9, -9), Z[0]), 'e': k0((-9, 3 - 1.5), Z[0], 3.0)}, {'s': [(-9, 3.2, 3.3), (9, 3.2, 3.3)], 'n': [(-9, 3.2, 3.3), (9, 3.2, 3.3)], 'e': [(-4.2, 1.6, 2.6)], 'o': [(1.2, 1.7, 2.3)]}, 3, win, core='brick', mat='thick', hp=520, step=3.0, make=cpanel)
    sh.storey(1, Z[1], Z[2], CO, IN, {'s': k0(bays, Z[1]), 'n': k0(bays[:5], Z[1]), 'e': k0((-9, -3 + .0), Z[1], 3.4)}, {'e': [(2.6, 1.5, 2.5)]}, 5, win, core='brick', mat='thick', hp=520, step=3.0, make=cpanel, skip='o')
    sh.storey(2, Z[2], Z[3], CO, IN, {'s': k0(bays, Z[2]), 'n': k0(bays[:5], Z[2]), 'e': k0((-9, 3), Z[2], 3.4), 'o': k0((9, -9), Z[2], 3.4)}, {'e': [(-3.0, 1.5, 2.5)]}, 7, win, core='brick', mat='thick', hp=520, step=3.0, make=cpanel)
    O = sh.F['o']; L = sh.L['o']; torn(s, 'rep', O @ T(0, -th / 2), L, Z[1], lambda x: H4 if x < 5.4 or x > 18.6 else max(.0, .9 + 1.6 * abs((x - 12) / 6.6) ** 2.2 * 2.0 + .4 * math.sin(x * 2.1)), CO, IN, th, 12, 5, .38, 300)
    b = MB(); [b.tube([(-X + .2, y, Z[1] + .0 + h), (-X - q.uniform(.1, .5), y + q.uniform(-.2, .2), Z[1] + h + q.uniform(.4, 1.0))], .016, 'rust', 4) for y in np.arange(-5.4, 5.6, .55) for h in (1.0 + .5 * abs(y / 5.5) ** 2,)]; [b.tube([(-X + q.uniform(0, .3), y, Z[2] - .06), (-X - q.uniform(.3, .9), y + q.uniform(-.2, .2), Z[2] - q.uniform(.3, .9))], .016, 'rust', 4) for y in np.arange(-5.8, 5.8, .5)]; s.put(b, 'raudat', 'window', 'steel', [box(-X, 0, Z[1] + 1.6, .2, 5, .5)], ghost=True, hp=9000)
    # closed floors above, with a light here and there
    for k in (3, 4):
        op = lambda: ({'lit': q.choice((4, 9, 14))} if q.random() < .2 else {'dark': q.random() < .4}); M4 = sides(W, D)
        for i, (P, LL) in enumerate((([X + p for p in bays], W), ([Y + p for p in by], D), ([X + p for p in bays], W), ([Y + p for p in by], D))): mock(s, f'm{k}{"seno"[i]}', M4[i], LL, Z[k], Z[k + 1], [(p, 4.4 if i % 2 == 0 else 3.4, Z[k] + 1.15, Z[k] + 3.3, {**op(), 'panes': (8, 4), 'style': 'none'}) for p in P], CO, secs=6 if i % 2 == 0 else 4, style='none', frame='iron', sill=CO, seed=k * 5 + i, scar=False, hp=900)
    # concrete frame seen from outside, name of the firm, frieze
    b = MB(); [ybox(b, x - .34, x + .34, *sorted((g_ * Y, g_ * (Y + .16))), 0, Z[5] + .9, CO) for x in (-17.66, -12, -6, 0, 6, 12, 17.66) for g_ in (-1, 1)]; [ybox(b, *sorted((g_ * X, g_ * (X + .16))), y - .34, y + .34, 0, Z[5] + .9, CO) for y in (-11.66, -6, 0, 6, 11.66) for g_ in (-1, 1) if not (g_ < 0 and y == 0)]; ybox(b, -X - .16, -X, -.34, .34, Z[2], Z[5] + .9, CO); ybox(b, -X - .16, -X, -.34, .34, 0, Z[1], CO); s.put(b, 'kehys', 'fixed', 'concrete', [box(x, g_ * (Y + .08), Z[5] / 2, .34, .08, Z[5] / 2) for x in (-17.66, -12, -6, 0, 6, 12, 17.66) for g_ in (-1, 1)] + [box(X + .08, y, Z[5] / 2, .08, .34, Z[5] / 2) for y in (-11.66, -6, 0, 6, 11.66)])
    b = MB(); [pict(b, 'varasto', (0, -Y - .175, Z[5] - .42 + .0), 15.0, 1.6, T(rz=r)) for r in (0, 180)]; [ybox(b, -7.7, 7.7, -Y - .17, -Y, Z[5] - 1.35, Z[5] + .5, CO, T(rz=r)) for r in (0, 180)]; s.put(b, 'nimi', 'fixed', 'concrete', [box(0, g_ * (Y + .08), Z[5] - .4, 7.7, .09, .9) for g_ in (-1, 1)])
    # floors, columns, stairs
    deck(s, 'l0', x0, x1, y0, y1, Z[0], 'concrete', 6, 4, 'fixed', cell=1.3); SH = (SX - .02, x1 + .2, SY + 1.5, y1 + .2)
    for k in (1, 2, 3, 4): deck(s, f'l{k}', x0 - .1, x1 + .1, y0 - .1, y1 + .1, Z[k], 'concrete', 6, 4, hole=SH, ceiling=IN, hp=1400, cx=[SX], cy=[SY], cell=1.3)
    for k in (0, 1, 2): [mushroom(s, f'c{k}{i}{j}', x, y, Z[k], Z[k + 1]) for i, x in enumerate((-12, -6, 0, 6, 12)) for j, y in enumerate((-6, 0, 6)) if not (x == 12 and y == 6 and False)]
    sw = x1 - SX - .16; mx = SX + .16 + sw / 2; w = (sw - .16) / 2
    for k in range(5): dogleg(s, f'st{k}', T(mx, SY + 1.5, Z[k]), w, H4, 26, .27, y1 - SY - 1.5 - 13 * .27, .14, CO, 1, IN)
    for k in range(5):
        ds = [(.75, 1.15, 2.2)]; top = Z[k + 1] - .12; inwall(s, f'sw{k}', T(SX, SY, rz=90), y1 - SY, Z[k], top, ds, IN, IN, .16, k); inwall(s, f'sv{k}', T(SX + .16, SY), x1 - SX - .16, Z[k], top, [], IN, IN, .16, k + 5)
        if k > 2:  # locked
            b = MB(); ybox(b, SX - .06, SX + .02, SY + .18, SY + 1.32, Z[k], Z[k] + 2.2, 'greypaint'); s.put(b, f'lukko{k}', 'fixed', 'steel', [box(SX - .02, SY + .75, Z[k] + 1.1, .05, .6, 1.1)]); b = MB(); quad(b, [(x1, SY + .1, Z[k]), (x1, y1, Z[k]), (x1, y1, top + .12), (x1, SY + .1, top + .12)], IN, cell=.8); quad(b, [(x1, y1, Z[k]), (SX + .1, y1, Z[k]), (SX + .1, y1, top + .12), (x1, y1, top + .12)], IN, cell=.8); s.put(b, f'vuori{k}', 'fixed', 'concrete', [box(x1 + .1, (SY + y1) / 2, Z[k] + 2, .1, (y1 - SY) / 2, 2)])
    b = MB(); [pict(b, f't{k}', (0, -.012, 0), .5, .5, T(SX, SY + 1.75, Z[k] + 1.6, rz=-90)) if False else None for k in range(3)]
    # roof with the house over the stairs, water tank, sandbags behind the parapet
    R_ = Z[5]; b = MB(); [quad(b, [(a, c, R_ + .02), (e, c, R_ + .02), (e, d, R_ + .02), (a, d, R_ + .02)], 'ballast', cell=2.0) for a, e, c, d in ((-X + .1, SX, -Y + .1, Y - .1), (SX, X - .1, -Y + .1, SY + 1.5))]; quad(b, [(-X + .1, Y - .1, R_ - .14), (X - .1, Y - .1, R_ - .14), (X - .1, -Y + .1, R_ - .14), (-X + .1, -Y + .1, R_ - .14)], IN, cell=.5) if False else None; quad(b, [(SX, SY + 1.5, R_ - .14), (SX, SY + 1.5, R_ + .02), (x1, SY + 1.5, R_ + .02), (x1, SY + 1.5, R_ - .14)], CO, cell=9); quad(b, [(SX, SY + 1.5, R_ - .12), (SX, SY, R_ - .12), (x1, SY, R_ - .12), (x1, SY + 1.5, R_ - .12)][::1], IN, cell=9); s.put(b, 'katto', 'fixed', 'concrete', [box((SX - X) / 2, 0, R_ - .06, (SX + X) / 2 - .05, Y - .1, .08), box((SX + X) / 2, (SY + 1.5 - Y) / 2, R_ - .06, (X - SX) / 2, (SY + 1.5 + Y) / 2, .08)])
    for d, M, LL in zip('seno', sides(W, D), (W, D, W, D)): parapet(s, 'pa' + d, M, LL, R_, [(0 if d in 'sn' else th, LL - (0 if d in 'sn' else th), 1.0)], CO, th, CO, hp=600)
    hs = R_ + 2.6; inwall(s, 'hw', T(SX, SY, rz=90), Y - SY - .4, R_, hs, [(.75, 1.15, 2.1)], CO, IN, .2, 40); inwall(s, 'hs', T(SX + .2, SY), X - SX - .6, R_, hs, [], CO, IN, .2, 41); inwall(s, 'he', T(X - .4 - .0, SY, rz=90) @ T(0, -.2), Y - SY - .4, R_, hs, [], IN, CO, .2, 42); inwall(s, 'hn', T(SX, Y - .6), X - SX - .4, R_, hs, [], IN, CO, .2, 43); b = MB(); ybox(b, SX - .35, X - .1, SY - .3, Y - .15, hs, hs + .16, CO); s.put(b, 'hk', 'roof', 'concrete', [box((SX + X) / 2, (SY + Y) / 2, hs + .08, (X - SX) / 2, (Y - SY) / 2, .08)], hp=500)
    b = MB(); tank(b, -9.5, 5.5, R_ + .02, 1.7, 2.6); tank(b, -5.2, 6.6, R_ + .02, 1.1, 1.8); s.put(b, 'sailiot', 'fixed', 'wood', [box(-9.5, 5.5, R_ + 1.9, 1.4, 1.4, 1.5), box(-5.2, 6.6, R_ + 1.6, .9, .9, 1.2)]); [sacks(s, f'rs{i}', x, y, R_ + .02, 4, 4, r, i) for i, (x, y, r) in enumerate(((0, -9.2, 0), (-1.9, -7.9, 90), (1.9, -7.9, 90), (9, 3, 0), (-14, -6, 90)))]
    # loading platforms along the quay and the yard, with ramps
    for g_, n in ((-1, 's'), (1, 'n')):
        M = T(rz=0 if g_ < 0 else 180); b = MB(); ybox(b, -13.5, 13.5, -Y - 3.0, -Y + .02, -.3, F, CO, M, ch=.03); ybox(b, -13.56, 13.56, -Y - 3.05, -Y - 2.9, F - .2, F + .01, 'iron', M); B = [mbox(M, (0, -Y - 1.5, F / 2 - .1), (13.5, 1.5, F / 2 + .1))]
        for sx in (-1, 1): x_ = sx * 13.5; RL = 4.2; P = [(0, 0), (RL, 0), (0, F)]; f = [(x_ + sx * p, -Y - 3.0, z - (0 if z else .3)) for p, z in P]; f2 = [(x_ + sx * p, -Y - .16, z - (0 if z else .3)) for p, z in P]; b.add(f, [(0, 1, 2) if sx > 0 else (2, 1, 0)], [[(p[0], p[2]) for p in (f if sx > 0 else f[::-1])]], CO, False, M); b.add(f2, [(2, 1, 0) if sx > 0 else (0, 1, 2)], [[(p[0], p[2]) for p in (f2[::-1] if sx > 0 else f2)]], CO, False, M); r = [(x_, -Y - 3.0, F), (x_ + sx * RL, -Y - 3.0, -.0), (x_ + sx * RL, -Y - .16, -.0), (x_, -Y - .16, F)]; quad(b, r if sx > 0 else r[::-1], 'concrete', M, cell=.5); an = math.atan2(F, RL); B.append(mbox(M @ T(x_ + sx * RL / 2, -Y - 1.58, F / 2) @ T(ry=sx * math.degrees(an)), (0, 0, -.1), (math.hypot(RL, F) / 2, 1.42, .1)))
        s.put(b, 'laituri' + n, 'fixed', 'concrete', B); b = MB(); ybox(b, -12.6, 12.6, -Y - 2.9, -Y + .05, Z[1] - .5, Z[1] - .34, CO, M, ch=.02); [strut(b, (x, -Y - 2.6, Z[1] - .34), (x, -Y, Z[1] + .7), .05, .05, 'rust', M) for x in (-12, -6, 0, 6, 12)]; s.put(b, 'lippa' + n, 'fixed', 'concrete', [mbox(M, (0, -Y - 1.45, Z[1] - .42), (12.6, 1.45, .09))]); [slide(s, f'lo{n}{i}', M, x, 3.3, 3.3, F, d) for i, (x, d) in enumerate(((-9, 2.9 * -g_ * -1), (9, 2.9)))]; [sacks(s, f'ls{n}{i}', *(M @ V((x, -Y - 2.4, F)))[:3], 3, 3, 0 if g_ < 0 else 180, i) for i, x in enumerate((-5.0, 4.6, 12.0))]
    # iron stairs outside in the east: yard, first floor, second floor; the hidden way
    E0 = X + .2; grate(s, 'ta0', E0, E0 + 1.5, -5.2, -3.2, Z[0], ((E0 + 1.4, -5.1), (E0 + 1.4, -3.3)), 'e'); irons(s, 'rp0', T(E0 + .75, -8.1, 0) , 1.2, Z[0], 7, .41) if False else None; b = MB(); [ybox(b, E0 + .1, E0 + 1.4, -5.2 - .3 * (i + 1), -5.2 - .3 * i, -.2, Z[0] - Z[0] / 6 * (i + 1), CO) for i in range(5)]; s.put(b, 'porras', 'fixed', 'concrete', [box(E0 + .75, -5.2 - .3 * (i + .5), (Z[0] - Z[0] / 6 * (i + 1)) / 2, .65, .15, (Z[0] - Z[0] / 6 * (i + 1)) / 2) for i in range(5)])
    irons(s, 'rp1', T(E0 + .85, -3.2 - .02, Z[0]) , 1.2, H4, 20, .24); grate(s, 'ta1', E0, E0 + 3.0, 1.58, 3.6, Z[1], ((E0 + 2.9, 1.7), (E0 + 2.9, 3.5), (E0 + .15, 3.5)), 'en', {}); irons(s, 'rp2', T(E0 + 2.3, 1.6, Z[1]) @ T(rz=180), 1.2, H4, 20, .24); grate(s, 'ta2', E0, E0 + 3.0, -5.2, -3.18, Z[2], ((E0 + 2.9, -5.1), (E0 + .1, -5.1)), 'es', {})
    # grain, crates, scales, office
    n = 0
    for z, L in ((Z[0], ((-14.5, -8.5, 4, 3, 0), (-14.5, -7.9, 4, 3, 0), (-9, -3, 3, 4, 90), (-3, -9, 5, 4, 0), (-3, -8.4, 3, 4, 0), (3.2, -3, 3, 4, 0), (9.2, -3.2, 4, 3, 90), (3, 3, 4, 4, 90), (-3.2, 3.4, 3, 3, 0), (-9, 8.7, 5, 4, 0), (-9, 3.2, 3, 3, 0), (9, -9.6, 5, 4, 0), (3, 9.6, 4, 4, 0), (-15.6, 4, 4, 3, 90))), (Z[1], ((-10, -9, 4, 4, 0), (-3, -3, 4, 4, 90), (3, -9, 3, 4, 0), (3.2, 3, 5, 4, 0), (9.4, 0, 3, 4, 90), (-9, 3, 3, 4, 0), (-3, 9, 4, 4, 0), (15.4, -3.2, 3, 3, 0), (9, 9.4, 4, 3, 0))), (Z[2], ((-12, -9.4, 3, 4, 0), (-4, -9.6, 4, 4, 0), (9, -9.4, 4, 4, 0), (3, 0, 4, 4, 90), (-9, 3, 5, 4, 90), (3, 8.8, 4, 4, 0), (-15.6, 0, 3, 4, 90), (9, 3, 3, 3, 0)))):
        for x, y, r, m, rz in L: sacks(s, f'sk{n}', x, y, z, r, m, rz, n, 260, ('burlap', 'burlap', 'linen')[n % 3]); n += 1
    for i, (x, y, z, w_, d, h, r) in enumerate(((-6, -3, Z[0], 1.3, 1.0, .95, 10), (-5.7, -1.7, Z[0], 1.1, .9, .8, -20), (6.4, 6.6, Z[0], 1.4, 1.0, 1.0, 4), (12.2, -8.2, Z[0], 1.2, .9, .9, 30), (-13.2, 9.6, Z[0], 1.2, 1.0, 1.0, -6), (0, -6.8, Z[1], 1.4, 1.0, 1.0, 12), (-15, 8.4, Z[1], 1.2, 1.0, 1.0, 5), (12.6, -9.4, Z[1], 1.3, 1.0, 1.0, -8), (0, 5.6, Z[2], 1.3, 1.0, 1.0, 14), (14.6, -8.8, Z[2], 1.3, 1.0, 1.0, 3))): crate(s, f'kr{i}', x, y, z, w_, d, h, r)
    b = MB(); O = T(-3, -2.8, Z[0]); ybox(b, -.5, .5, -.35, .35, 0, .16, 'iron', O); b.tube([(0, .3, .1), (0, .3, 1.25)], .05, 'iron', 6, M=O); ybox(b, -.35, .35, .22, .38, 1.2, 1.3, 'brass', O); s.put(b, 'vaaka', 'panel', 'steel', [mbox(O, (0, 0, .1), (.5, .35, .1)), mbox(O, (0, .3, .7), (.1, .1, .6))], inner=True, hp=60)
    lx = SX - 5.4; inwall(s, 'to1', T(lx, SY + .8, rz=90), y1 - SY - .8, Z[0], Z[1] - .2, [], 'greenl', IN, .12, 60) if False else None
    n = 0
    for z in Z[:3]:
        for x in (-15, -9, -3, 3, 9): 
            for y in (-3, 3):
                if (x + y + round(z)) % 2 == 0 or z == Z[0]: bulb(s, x, y, z + 3.0, id=f'lamp{n}', shade='enamel'); n += 1
    for k in range(3): bulb(s, mx, SY + .75, Z[k] + 2.6, id=f'lampst{k}', shade='enamel')
    b = MB(); B = [foot(b, -X, X, -Y, Y, F, CO, .03, ledge=th + .02)]; s.put(b, 'base', 'fixed', 'concrete', B); rubble(s, 'rub0', -15.5, 0, 4, 9, .6, ('silo', 'brick', 'concrete'), Z[1], 26, 5); rubble(Always(s), 'rub1', -X - 2.2, 0, 4, 9, .9, ('silo', 'brick', 'concrete'), 0, 34, 9); return s
if __name__ == '__main__': main('shvarasto', [sh_varasto])
