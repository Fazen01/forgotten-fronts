"""Rhodes: the castle of the knights with the old temple in its yard, and the monastery."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rodoskuja import *
from alamein import rungs, grid, nz
CS = 'blockw'  # blocks of honey-coloured stone
smooth = lambda t: (lambda u: u * u * (3 - 2 * u))(max(0, min(1, t)))
WH = 3.7  # height of the wall walk over the yard
def blockwall(b, x0, x1, y0, y1, z0, z1, mat=CS, M=None, cell=1.0): ybox(b, x0, x1, y0, y1, z0, z1, mat, M, ch=0)
def teeth(s, id, M, L, z, y=0, ends=0, hp=None): merlons(s, id, M, L, z, y, .52, .62, 1.55, 1.25, .85, CS, CS, hp, ends)
def l_muuri():
    """Eight metres of castle wall with a walk on it and battlements to the outside (front)."""
    s = Set('l_muuri', ground=False); s.sky = .62; b = MB(); L = 8.0; y0, y1 = -1.15, 1.15; n = 4
    for i in range(n):
        a, e = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n
        quad(b, [(a, y0 - .55, -4.0), (e, y0 - .55, -4.0), (e, y0, .8), (a, y0, .8)], CS); quad(b, [(a, y0, .8), (e, y0, .8), (e, y0, WH), (a, y0, WH)], CS); quad(b, [(e, y1, -.6), (a, y1, -.6), (a, y1, WH), (e, y1, WH)], CS); quad(b, [(a, y0, WH), (e, y0, WH), (e, y1, WH), (a, y1, WH)], PV, cell=1.4)
    for x, sg in ((-L / 2, -1), (L / 2, 1)): f = [(x, y0 - .55, -4), (x, y1, -4), (x, y1, WH), (x, y0, WH), (x, y0, .8)]; b.add(f, [(0, 1, 2, 3, 4) if sg > 0 else (4, 3, 2, 1, 0)], [[(p[1], p[2]) for p in (f if sg > 0 else f[::-1])]], CS, False)
    b.box((0, y0 - .04, WH - .30), (L, .16, .16), 'marmor', ch=.02, grain=0); s.put(b, 'a', 'fixed', 'rock', [box(0, 0, (WH - .6) / 2, L / 2, 1.15, (WH + .6) / 2), box(0, -.2, -2.2, L / 2, 1.4, 1.7)])
    teeth(s, 't', T(-L / 2, y0), L, WH); return s
def broken(name, tops, seed, posterna=False):
    """A wall that was shot down: the core of rubble shows, with a heap of blocks on both sides."""
    s = Set(name, ground=False); s.sky = .62; L = 8.6 if not posterna else 8.0; q = random.Random(seed); n = 10
    for i in range(n):
        a, e = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n; f = lambda x: tops(x) + .16 * math.sin(x * 9 + seed)
        if tops((a + e) / 2) < .25: continue
        b = MB(); za, ze = f(a), f(e)
        for y, sg in ((-1.15, 1), (1.15, -1)): g = [(a, y, -1.2), (e, y, -1.2), (e, y, ze), (a, y, za)]; quad(b, g if sg > 0 else g[::-1], CS)
        m = [(a, -1.15, za), (e, -1.15, ze), (e, 0, ze + .22 * q.uniform(-1, 1)), (a, 0, za + .1), (e, 1.15, ze - .1), (a, 1.15, za - .1)]; quad(b, [m[0], m[1], m[2], m[3]], 'dryw'); quad(b, [m[3], m[2], m[4], m[5]], 'dryw')
        for x, sg in ((a, -1), (e, 1)): z = f(x); g = [(x, -1.15, -1.2), (x, 1.15, -1.2), (x, 1.15, z - .1), (x, -1.15, z)]; quad(b, g if sg > 0 else g[::-1], 'dryw')
        [rock(b, (q.uniform(a, e), q.uniform(-.8, .8), (za + ze) / 2 - .02), q.uniform(.16, .30), i * 5 + k, (1.2, 1, .75), 'blockw', 5, 4) for k in range(2)]
        s.put(b, f'w{i}', 'wall', 'rock', [box((a + e) / 2, 0, (min(za, ze) - 1.2) / 2, (e - a) / 2, 1.15, (min(za, ze) + 1.2) / 2)], hp=600)
    b = MB(); B = []
    for i in range(20):
        x, y = q.uniform(-L * .42, L * .42), q.choice((-1, 1)) * q.uniform(1.4, 2.7)
        if tops(x) < .25: y = q.uniform(-2.4, 2.4)
        r = q.uniform(.24, .46); b.box((x, y, r * .28), (r * 2.0, r * 1.25, r * 1.0), CS, (q.uniform(-14, 14), q.uniform(-12, 12), q.uniform(0, 180)), ch=.03)
    s.put(b, 'st', 'fixed', 'rock', [box(sg * L * .40, sy * 1.7, .1, .5, .35, .22) for sg in (-1, 1) for sy in (-1, 1)]); return s
def l_aukko(): return broken('l_aukko', lambda x: 3.6 * smooth((abs(x) - 1.9) / 1.7) + .5 * smooth((abs(x) - 1.7) / .3), 3)
def l_murtunut(): return broken('l_murtunut', lambda x: 1.5 + 2.1 * smooth((x + 3.0) / 5.0) + .5 * math.sin(x * 1.7), 8)
def arch_(s, b, M, x, w, z0, zs, th, mat=CS): pass
def l_takaportti():
    """Piece of the wall with a small gate for the goat path."""
    s = Set('l_takaportti', ground=False); s.sky = .62; L = 8.0; w = 1.7; h = 2.35; y0, y1 = -1.15, 1.15; b = MB(); B = []; F = lambda y, sg: T(0, y, 0) if sg > 0 else T(0, y, 0, rz=180); m = 8; r = w / 2; zs = h - r
    P = [(r * math.cos(math.pi * k / m), zs + r * math.sin(math.pi * k / m)) for k in range(m + 1)]
    for sg, y in ((1, y0), (-1, y1)):
        M = F(y, sg)
        for a, e in ((-L / 2, -2.4), (-2.4, -r), (r, 2.4), (2.4, L / 2)): quad(b, [(a, 0, -1.2), (e, 0, -1.2), (e, 0, WH), (a, 0, WH)], CS, M)
        for (xa, za), (xe, ze) in zip(P, P[1:]): quad(b, [(xe, 0, ze), (xa, 0, za), (xa, 0, WH), (xe, 0, WH)], CS, M); [quad(b, [(xe * k0, -.03, zs + (ze - zs) * k0), (xa * k0, -.03, zs + (za - zs) * k0), (xa * k1, -.03, zs + (za - zs) * k1), (xe * k1, -.03, zs + (ze - zs) * k1)], 'marmor', M, cell=2) for k0, k1 in ((1, 1.24),)]
    for (xa, za), (xe, ze) in zip([(r, -.6), *P, (-r, -.6)], [*P, (-r, -.6)]): quad(b, [(xa, y0, za), (xa, y1, za), (xe, y1, ze), (xe, y0, ze)], CS)
    for i in range(4): a, e = -L / 2 + L * i / 4, -L / 2 + L * (i + 1) / 4; quad(b, [(a, y0, WH), (e, y0, WH), (e, y1, WH), (a, y1, WH)], PV, cell=1.4)
    for x, sg in ((-L / 2, -1), (L / 2, 1)): g = [(x, y0, -1.2), (x, y1, -1.2), (x, y1, WH), (x, y0, WH)]; quad(b, g if sg > 0 else g[::-1], CS)
    s.put(b, 'a', 'fixed', 'rock', [*[box(sg * (r + L / 2) / 2, 0, (WH - 1.2) / 2, (L / 2 - r) / 2, 1.15, (WH + 1.2) / 2) for sg in (-1, 1)], box(0, 0, (h + WH) / 2, r + .02, 1.15, (WH - h) / 2), box(0, 0, -.7, r, 1.15, .6), *[box(sg * r * .82, 0, h - .16, r * .2, 1.15, .18) for sg in (-1, 1)]])
    teeth(s, 't', T(-L / 2, y0), L, WH); b = MB(); M = T(r - .02, y1 - .5, 0, rz=100); b.box((.78, 0, 1.0), (1.56, .08, 2.0), 'oldcut', ch=.01, grain=2, M=M); [b.box((.78, -.05, z), (1.5, .04, .10), 'iron', ch=0, M=M) for z in (.4, 1.6)]; s.put(b, 'd', 'door', 'wood', [mbox(M, (.78, 0, 1.0), (.78, .05, 1.0))], hp=60); return s
def l_portaat():
    """Steps along the inside of the wall up to the walk; the wall is behind (+y)."""
    s = Set('l_portaat', ground=False); s.sky = .62; b = MB(); B = []; n = 14; run = .34; h = WH / n; w = 1.15; x0 = -n * run / 2
    for i in range(n):
        a, e, z = x0 + i * run, x0 + (i + 1) * run, (i + 1) * h; quad(b, [(a, -w / 2, z), (e, -w / 2, z), (e, w / 2, z), (a, w / 2, z)], PV, cell=1.2); quad(b, [(a, w / 2, z - h), (a, -w / 2, z - h), (a, -w / 2, z), (a, w / 2, z)], CS); quad(b, [(a, -w / 2, -.6), (e, -w / 2, -.6), (e, -w / 2, z), (a, -w / 2, z)], CS); B.append(box((a + e) / 2, 0, (z - .6) / 2, run / 2 + .01, w / 2, (z + .6) / 2))
    a = x0 + n * run; e = a + 1.2; quad(b, [(a, -w / 2, WH), (e, -w / 2, WH), (e, w / 2, WH), (a, w / 2, WH)], PV, cell=1.2); quad(b, [(a, -w / 2, -.6), (e, -w / 2, -.6), (e, -w / 2, WH), (a, -w / 2, WH)], CS); quad(b, [(e, -w / 2, -.6), (e, w / 2, -.6), (e, w / 2, WH), (e, -w / 2, WH)], CS); B.append(box((a + e) / 2, 0, (WH - .6) / 2, .6, w / 2, (WH + .6) / 2)); s.put(b, 'a', 'fixed', 'rock', B); return s
def drum_(b, R0, R1, z0, z1, n, mat=CS, M=None): b.lathe([(R0, z0), (R1, z1)], mat, n, M)
def l_torni():
    """Round bastion at a corner: a platform level with the walk, battlements round the outer three quarters. The yard is behind and to the left (-x, +y)."""
    s = Set('l_torni', ground=False); s.sky = .62; b = MB(); n = 20; R = 3.7; b.lathe([(R + 1.0, -5.0), (R, 1.0), (R, WH - .38), (R + .14, WH - .34), (R + .14, WH - .20), (R, WH - .16), (R, WH), (0, WH)], CS, n); b.lathe([(R - .4, WH + .012), (0, WH + .012)], PV, n); s.put(b, 'a', 'fixed', 'rock', [mbox(T(rz=a), (0, 0, (WH - 5) / 2), (R * math.cos(rad(18)), R * math.sin(rad(18)) + .02, (WH + 5) / 2)) for a in (0, 36, 72, 108, 144)])
    k = 0
    for deg in range(-170, 90, 26): a = rad(deg + 13); M = T(R * math.cos(a), R * math.sin(a), 0, rz=math.degrees(a) + 90); teeth(s, f't{k}', M @ T(-.86, 0), 1.72, WH, 0, .24); k += 1
    return s
def l_paatorni():
    """The high tower: round, a room on the level of the walk with doors to both walls, stairs up to a platform one storey higher."""
    s = town('l_paatorni'); n = 16; R = 4.0; b = MB(); b.lathe([(R + 1.1, -5.0), (R + .02, 1.0), (R + .02, WH), (0, WH)], CS, n, T(rz=11.25)); s.put(b, 'a', 'fixed', 'rock', [mbox(T(rz=a + 11.25), (0, 0, (WH - 5) / 2), (R * math.cos(rad(22.5)), R * math.sin(rad(22.5)), (WH + 5) / 2)) for a in (0, 45, 90, 135)])
    o = Poly(s, n, R, .62); U = WH + 3.1; o.storey(0, WH, U, CS, IN, {d: (.42, WH + .9, WH + 1.9, {'open': 1}) for d in (180, 225, 270, 315)}, {0: (1.2, 2.1), 90: (1.2, 2.1)}, 3, core='blockd', hp=700)
    b = MB(); b.lathe([(o.ap - .5, WH + .012), (0, WH + .012)], PV, n); s.put(b, 'f0', 'fixed', 'rock', [box(0, 0, WH - .1, 2, 2, .1)])
    hole = (-2.35, -1.2, -1.2, 1.55); inwell(s, 'st', -2.3, -1.25, -1.7, 1.6, WH, U, 12, 1, PV); o.deck('u', U, 'floor', 4, 'beam', hole, 'planks', .16, 170, R - .3)
    b = MB(); o.band(b, U - .05, .24, .12, 'marmor'); s.put(b, 'bd', 'wall', 'rock', [box(0, 0, U + .02, R, R, .05)] if False else [mbox(o.out[k], (o.L / 2, .1, U + .06), (o.L / 2, .2, .12)) for k in range(n)], hp=500)
    for k in range(n): teeth(s, f't{k:02d}', o.out[k], o.L, U + .16, .02, .16 if o.L > 1.6 else .12, hp=300)
    lyhty(s, .3, .2, WH + 1.95, U - .2); bench_ = MB(); [ybox(bench_, .2, 1.9, -2.4, -2.0, WH + .38, WH + .44, 'oldcut'), *[ybox(bench_, x, x + .08, -2.36, -2.04, WH, WH + .38, 'oldcut') for x in (.3, 1.7)]]; s.put(bench_, 'be', 'panel', 'wood', [box(1.05, -2.2, WH + .22, .85, .2, .22)], hp=30, inner=True); return s
def l_portti():
    """Gatehouse: a vaulted way through between two square towers, the portcullis stuck half way up, a room above on the level of the walk, a roof with battlements."""
    s = town('l_portti'); W, D = 9.4, 6.4; w = 3.3; y0, y1 = -D / 2, D / 2; zs = 1.9; r = w / 2; h = zs + r; T0 = WH + .35; Z = T0 + 2.9; b = MB(); m = 10; P = [(r * math.cos(math.pi * k / m), zs + r * math.sin(math.pi * k / m)) for k in range(m + 1)]
    for sg, y in ((1, y0), (-1, y1)):
        M = T(0, y, 0) if sg > 0 else T(0, y, 0, rz=180)
        for a, e in ((-W / 2, -3.2), (-3.2, -r), (r, 3.2), (3.2, W / 2)): quad(b, [(a, 0, -1.5), (e, 0, -1.5), (e, 0, T0), (a, 0, T0)], CS, M)
        for (xa, za), (xe, ze) in zip(P, P[1:]): quad(b, [(xe, 0, ze), (xa, 0, za), (xa, 0, T0), (xe, 0, T0)], CS, M); quad(b, [(xe, -.05, ze), (xa, -.05, za), (xa * 1.2, -.05, zs + (za - zs) * 1.2), (xe * 1.2, -.05, zs + (ze - zs) * 1.2)], 'marmor', M, cell=2)
    for (xa, za), (xe, ze) in zip([(r, -.8), *P, (-r, -.8)], [*P, (-r, -.8)]): [quad(b, [(xa, y0 + D * j / 3, za), (xa, y0 + D * (j + 1) / 3, za), (xe, y0 + D * (j + 1) / 3, ze), (xe, y0 + D * j / 3, ze)], CS) for j in range(3)]
    for x, sg in ((-W / 2, -1), (W / 2, 1)): [quad(b, g if sg > 0 else g[::-1], CS) for g in ([(x, y0 + D * j / 3, -1.5), (x, y0 + D * (j + 1) / 3, -1.5), (x, y0 + D * (j + 1) / 3, T0), (x, y0 + D * j / 3, T0)] for j in range(3))]
    quad(b, [(-r, y0, .01), (r, y0, .01), (r, y1, .01), (-r, y1, .01)], PV, cell=1.4); quad(b, [(-W / 2, y0, T0), (W / 2, y0, T0), (W / 2, y1, T0), (-W / 2, y1, T0)], PV, cell=1.4)
    s.put(b, 'a', 'fixed', 'rock', [*[box(sg * (r + W / 2) / 2, 0, (T0 - 1.5) / 2, (W / 2 - r) / 2, D / 2, (T0 + 1.5) / 2) for sg in (-1, 1)], box(0, 0, (h + T0) / 2, r + .02, D / 2, (T0 - h) / 2), box(0, 0, -.7, r, D / 2, .7), *[box(sg * r * .84, 0, h - .42, r * .17, D / 2, .44) for sg in (-1, 1)], *[box(sg * r * .58, 0, h - .14, r * .17, D / 2, .16) for sg in (-1, 1)]])
    # the room over the gate; doors to the walks on both sides, one step up
    o = Shell(s, W, D, .55, 2.1); g = (T0 + .95, T0 + 1.95); opens(s, o, 0, T0, Z, CS, IN, {'s': [(-3.0, .45, *g), (-1.0, .7, *g), (1.0, .7, *g), (3.0, .45, *g)], 'n': [(-2.6, .7, *g), (2.6, .7, *g)]}, {'e': [(0, 1.15, 2.1)], 'o': [(0, 1.15, 2.1)], 'n': [(0, 1.15, 2.1)]}, 9, wkw={'none': 1}, dkw={'pic': 'plank', 'mat': 'gbrown', 'band': 'marmor'}); x0, x1, y0i, y1i = inner(o)
    roofdeck(s, 'r', x0 - .1, x1 + .1, y0i - .1, y1i + .1, Z, 3, 2, None, PV)
    for d, L in (('s', W), ('n', W), ('e', D - 1.04), ('o', D - 1.04)): M = {'s': T(-W / 2, y0), 'n': T(W / 2, y1, 0, rz=180), 'e': T(W / 2, y0 + .52, 0, rz=90), 'o': T(-W / 2, y1 - .52, 0, rz=-90)}[d]; teeth(s, 't' + d, M, L, Z + .02, 0, 0, hp=320)
    # portcullis and one wing of the gate
    b = MB(); yg = y0 + 1.0; zb = 2.25; [b.box((x, yg, (zb + h + .1) / 2), (.09, .09, h + .1 - zb), 'oldcut', ch=0) for x in np.linspace(-r + .1, r - .1, 9)]; [b.box((0, yg - .02, z), (w, .06, .1), 'oldcut', ch=0) for z in (zb + .25, zb + .75, zb + 1.2)]; [b.lathe([(.055, zb), (0, zb - .16)], 'iron', 5, T(x, yg, 0)) for x in np.linspace(-r + .1, r - .1, 9)]; s.put(b, 'ri', 'window', 'wood', [box(0, yg, (zb + h) / 2, r, .05, (h - zb) / 2)], ghost=False, hp=200)
    M = T(-r + .06, y0 + 1.5, 0, rz=84); b = MB(); b.box((.78, 0, 1.35), (1.56, .12, 2.7), 'oldcut', ch=.01, grain=2, M=M); [b.box((.78, -.075, z), (1.5, .03, .14), 'iron', ch=0, M=M) for z in (.4, 1.35, 2.3)]; s.put(b, 'o1', 'panel', 'wood', [mbox(M, (.78, 0, 1.35), (.78, .07, 1.35))], hp=120)
    table(s, 'ta', 1.8, .3, T0, 1.4, .8, 8, mat='gbrown'); chair(s, 'c0', 1.7, 1.15, T0, 0, mat='gbrown'); lyhty(s, 0, 0, T0 + 1.95, Z - .3); s.mark('door', 0, y0 - 2, 0); return s
# ------------------------------------------------------------------ the temple
def flutes(b, r0, r1, z0, z1, M=None, n=16, mat='marmor'):
    """A Doric shaft with hollows."""
    R = [];
    for r, z in ((r0, z0), ((r0 * .55 + r1 * .45) * 1.012, (z0 + z1) / 2), (r1, z1)): R.append([((r * (1 if k % 2 == 0 else .925)) * math.cos(math.pi * k / n), (r * (1 if k % 2 == 0 else .925)) * math.sin(math.pi * k / n), z) for k in range(2 * n)])
    b.loft(R, mat, True, True, M) if M is not None else b.loft(R, mat, True, True)
def l_temppeli():
    """The platform of the temple: three steps all round, floor of big slabs, pieces of the inner wall."""
    s = Set('l_temppeli', ground=False); s.sky = .66; b = MB(); B = []; W, D = 17.4, 10.2
    for i in range(3): w, d, z0, z1 = W / 2 - .42 * i, D / 2 - .42 * i, (.34 * i if i else -.5), .34 * (i + 1); [quad(b, q, 'marmor', cell=1.6) for q in ([(-w, -d, z0), (w, -d, z0), (w, -d, z1), (-w, -d, z1)], [(w, d, z0), (-w, d, z0), (-w, d, z1), (w, d, z1)], [(w, -d, z0), (w, d, z0), (w, d, z1), (w, -d, z1)], [(-w, d, z0), (-w, -d, z0), (-w, -d, z1), (-w, d, z1)], [(-w, -d, z1), (w, -d, z1), (w, d, z1), (-w, d, z1)])]; B.append(box(0, 0, (z0 + z1) / 2, w, d, (z1 - z0) / 2))
    n, m = 9, 5; w, d = W / 2 - 1.0, D / 2 - 1.0; q = random.Random(4); [b.box((-w + 2 * w * (i + .5) / n, -d + 2 * d * (j + .5) / m, 1.02 + q.uniform(-.012, .012)), (2 * w / n - .02, 2 * d / m - .02, .06), 'marmor' if q.random() < .7 else 'blockw', (q.uniform(-.4, .4), q.uniform(-.4, .4), 0), ch=.012, grain=0) for i in range(n) for j in range(m) if q.random() > .08]
    s.put(b, 'a', 'fixed', 'rock', B); z = 1.04
    for i, (x0, x1, y, rz, f) in enumerate(((-3.6, 4.6, 2.3, 0, lambda u: 2.4 - .22 * u + .3 * math.sin(u * 2.3)), (-3.6, 2.2, -2.3, 0, lambda u: 1.0 + .5 * math.sin(u * 1.4) + .12 * u))):
        L = x1 - x0; M = T(x0, y, 0, rz=rz); k = 5
        for j in range(k): a, e = L * j / k, L * (j + 1) / k; b = MB(); zt = z + max(.5, round(f((a + e) / 2) / .48) * .48); ybox(b, a, e - .02, -.28, .28, z, zt, CS, M, ch=.02); s.put(b, f'c{i}{j}', 'wall', 'rock', [mbox(M, ((a + e) / 2, 0, (z + zt) / 2), ((e - a) / 2, .28, (zt - z) / 2))], hp=700)
    return s
CH = 5.6
def shaft(b, x, y, z, h, full=True, seed=0):
    k = max(1, round(h / 1.12)); q = random.Random(seed); r = lambda t: .56 - .13 * t / CH
    for i in range(k): z0, z1 = h * i / k, h * (i + 1) / k; flutes(b, r(z0), r(z1), z0 + .008, z1, T(x + q.uniform(-.012, .012), y + q.uniform(-.012, .012), z, rz=q.uniform(-2, 2)), 14)
    if full: b.lathe([(.44, 0), (.47, .10), (.66, .26), (.68, .34)], 'marmor', 20, T(x, y, z + h)); b.box((x, y, z + h + .45), (1.42, 1.42, .22), 'marmor', ch=.02, grain=0)
def l_pylvaat():
    """Four standing columns with the stone beam across them."""
    s = Set('l_pylvaat', ground=False); s.sky = .7; X = (-4.05, -1.35, 1.35, 4.05); top = CH + .56
    for i, x in enumerate(X): b = MB(); shaft(b, x, 0, 0, CH, True, i); s.put(b, f'c{i}', 'wall', 'rock', [box(x, 0, CH / 2, .42, .42, CH / 2), box(x, 0, CH + .3, .68, .68, .26)], hp=900)
    for i, (a, e) in enumerate(((-4.75, -1.36), (-1.34, 1.34), (1.36, 4.4))): b = MB(); ybox(b, a, e, -.58, .58, top, top + .72, 'marmor', ch=.03); ybox(b, a, e, -.64, .64, top + .72, top + .84, 'marmor', ch=.02); [ybox(b, u - .28, u + .28, -.64, .64, top + .84, top + 1.42, 'marmor', ch=.02) for u in np.arange(a + .5, e - .2, 1.35)]; ybox(b, a + .1, e - .1, -.56, .56, top + .84, top + 1.40, CS, ch=.02) if i < 2 else None; s.put(b, f'b{i}', 'beam', 'rock', [box((a + e) / 2, 0, top + .7, (e - a) / 2, .58, .7)], hp=600)
    return s
def l_pylvas(): s = Set('l_pylvas', ground=False); b = MB(); shaft(b, 0, 0, 0, CH, True, 9); s.put(b, 'c', 'wall', 'rock', [box(0, 0, CH / 2, .42, .42, CH / 2), box(0, 0, CH + .3, .68, .68, .26)], hp=900); return s
def l_tynka(): s = Set('l_tynka', ground=False); b = MB(); shaft(b, 0, 0, 0, 2.2, False, 5); s.put(b, 'c', 'wall', 'rock', [box(0, 0, 1.1, .44, .44, 1.1)], hp=700); return s
def l_rummut():
    """Drums of a fallen column, lying one behind the other."""
    s = Set('l_rummut', ground=False); s.sky = .66; b = MB(); B = []; q = random.Random(6)
    for i, (x, y, r) in enumerate(((-2.2, .0, 8), (-1.0, .10, 14), (.25, .02, 6), (1.6, -.12, 22))): R = .56 - .03 * i; M = T(x, y, R * .92, rz=r) @ T(ry=90); flutes(b, R, R - .03, -.52, .52, M, 14); B.append(mbox(T(x, y, R * .92, rz=r), (0, 0, 0), (.52, R * .85, R * .85)))
    M = T(3.2, .3, .42, rz=30) @ T(ry=74); b.lathe([(.44, 0), (.47, .10), (.66, .26), (.68, .34), (0, .34)], 'marmor', 18, M); b.box((3.55, .5, .52), (1.35, 1.35, .22), 'marmor', (0, 66, 30), ch=.02); B.append(box(3.3, .35, .4, .4, .5, .4)); s.put(b, 'a', 'fixed', 'rock', B); return s
def l_kaivo():
    """The mouth of the old shaft down into the cistern, with an iron grid."""
    s = Set('l_kaivo', ground=False); b = MB(); b.lathe([(1.42, -.3), (1.38, .55), (1.44, .58), (1.44, .74), (.98, .74), (.98, -.6)], 'marmor', 20); [b.tube([(-1.0 * math.cos(math.asin(min(1, abs(y)))) , y, .70), (math.cos(math.asin(min(1, abs(y)))), y, .70)], .025, 'iron', 5) for y in np.linspace(-.8, .8, 7)]; s.put(b, 'a', 'fixed', 'rock', [mbox(T(rz=a), (0, sg * 1.2, .22), (.52, .22, .52)) for a in (0, 45, 90, 135) for sg in (-1, 1)] + [box(0, 0, .70, 1.0, 1.0, .03)]); return s
def l_kaide():
    """Low wall of old blocks beside an opening in the ground."""
    s = Set('l_kaide', ground=False); b = MB(); q = random.Random(2); [ybox(b, -1.2 + .8 * i, -1.2 + .8 * (i + 1) - .012, -.2, .2, -.2, .78 + q.uniform(-.05, .04), CS, ch=.02) for i in range(3)]; s.put(b, 'a', 'wall', 'rock', [box(0, 0, .29, 1.2, .2, .49)], hp=300); return s
# ------------------------------------------------------------------ the monastery
def m_muuri():
    """White yard wall of the monastery, tiled on top."""
    s = Set('m_muuri'); L = 6.0; H = 3.1; b = MB()
    for i in range(3): a, e = -L / 2 + L * i / 3, -L / 2 + L * (i + 1) / 3; quad(b, [(a, -.3, -.8), (e, -.3, -.8), (e, -.3, H), (a, -.3, H)], W_, cell=1.1); quad(b, [(e, .3, -.8), (a, .3, -.8), (a, .3, H), (e, .3, H)], W_, cell=1.1)
    for x, sg in ((-L / 2, -1), (L / 2, 1)): g = [(x, -.3, -.8), (x, .3, -.8), (x, .3, H), (x, -.3, H)]; quad(b, g if sg > 0 else g[::-1], W_)
    for sg in (-1, 1): quad(b, [(-L / 2, -.46, H - .02), (L / 2, -.46, H - .02), (L / 2, 0, H + .22), (-L / 2, 0, H + .22)] if sg < 0 else [(L / 2, .46, H - .02), (-L / 2, .46, H - .02), (-L / 2, 0, H + .22), (L / 2, 0, H + .22)], 'terra', cell=1.6); quad(b, [(-L / 2, -.46, H - .02), (-L / 2, -.3, H - .06), (L / 2, -.3, H - .06), (L / 2, -.46, H - .02)] if sg < 0 else [(L / 2, .46, H - .02), (L / 2, .3, H - .06), (-L / 2, .3, H - .06), (-L / 2, .46, H - .02)], W_, cell=2)
    s.put(b, 'a', 'wall', 'thick', [box(0, 0, (H - .8) / 2, L / 2, .3, (H + .9) / 2)], hp=900); return s
def m_pilari(): s = Set('m_pilari'); b = MB(); b.box((0, 0, 1.45), (.86, .86, 4.5), W_, ch=.03, grain=0); b.box((0, 0, 3.75), (1.06, 1.06, .16), 'marmor', ch=.03, grain=0); b.lathe([(.60, 3.83), (0, 4.25)], 'terra', 4, T(rz=45)); s.put(b, 'a', 'fixed', 'rock', [box(0, 0, 1.45, .43, .43, 2.35)]); return s
def m_aukko():
    """Yard wall with a hole shot through it."""
    s = Set('m_aukko'); L = 6.0; q = random.Random(12); f = lambda x: 3.1 if abs(x) > 2.3 else .35 + 2.6 * smooth((abs(x + .2) - 1.1) / 1.1) + .1 * math.sin(x * 11)
    for i in range(6): a, e = -3 + i, -2 + i; mpanel(s, f'w{i}', T(-3, 0), a + 3, e + 3, -.6, lambda u: f(u - 3), (), W_, W_, .6, seed=i, ends=(0, 0), core='dryw')
    b = MB(); B = []; [rock(b, (q.uniform(-1.9, 1.9), q.choice((-1, 1)) * q.uniform(.4, 1.5), .05), q.uniform(.12, .3), i, (1.2, 1, .7), 'greyrock' if i % 3 else 'blockw', 5, 4) for i in range(22)]; s.put(b, 'st', 'fixed', 'rock', [box(-1.0, .9, .05, .5, .3, .14), box(.9, -.9, .05, .5, .3, .14)]); return s
def m_ovi():
    """Garden door in the yard wall."""
    s = Set('m_ovi'); L = 6.0; H = 3.1; w = 1.35; mpanel(s, 'w', T(-3, 0), 0, L, -.6, lambda u: H, [(3 - w / 2, 3 + w / 2, -.61, 2.2)], W_, W_, .6, seed=3, ends=(0, 0), core='dryw'); archtop(s, 'ar', T(0, 0), 0, w - .02, 2.2, .5, .6, W_, W_, 'marmor'); b = MB(); [quad(b, g, 'terra', cell=1.6) for g in ([(-3, -.46, H - .02), (3, -.46, H - .02), (3, 0, H + .22), (-3, 0, H + .22)], [(3, .46, H - .02), (-3, .46, H - .02), (-3, 0, H + .22), (3, 0, H + .22)])]; s.put(b, 'ti', 'panel', 'stone', [box(0, 0, H + .08, 3, .4, .1)], hp=120); gdoor(s, 'd', T(0, 0), 0, w, 1.7, -.0, .6, leaves=1, pic='plank', bt=.10, mat='ggreen') ; return s
def portti_r():
    """Gate tower of the monastery: a vaulted way through, above it a room and an open bell storey with a red dome. Ladder inside up to the bells."""
    s = town('portti_r'); W, D = 6.0, 5.4; w = 2.5; zs = 1.75; r = w / 2; h = zs + r; T0 = 3.7; y0, y1 = -D / 2, D / 2; b = MB(); m = 10; P = [(r * math.cos(math.pi * k / m), zs + r * math.sin(math.pi * k / m)) for k in range(m + 1)]
    for sg, y in ((1, y0), (-1, y1)):
        M = T(0, y, 0) if sg > 0 else T(0, y, 0, rz=180)
        for a, e in ((-W / 2, -r), (r, W / 2)): quad(b, [(a, 0, -1.2), (e, 0, -1.2), (e, 0, T0), (a, 0, T0)], W_, M, cell=1.1)
        for (xa, za), (xe, ze) in zip(P, P[1:]): quad(b, [(xe, 0, ze), (xa, 0, za), (xa, 0, T0), (xe, 0, T0)], W_, M, cell=1.1); quad(b, [(xe, -.05, ze), (xa, -.05, za), (xa * 1.2, -.05, zs + (za - zs) * 1.2), (xe * 1.2, -.05, zs + (ze - zs) * 1.2)], 'marmor', M, cell=2)
    for (xa, za), (xe, ze) in zip([(r, -.6), *P, (-r, -.6)], [*P, (-r, -.6)]): [quad(b, [(xa, y0 + D * j / 2, za), (xa, y0 + D * (j + 1) / 2, za), (xe, y0 + D * (j + 1) / 2, ze), (xe, y0 + D * j / 2, ze)], IN) for j in range(2)]
    for x, sg in ((-W / 2, -1), (W / 2, 1)): [quad(b, g if sg > 0 else g[::-1], W_, cell=1.1) for g in ([(x, y0 + D * j / 2, -1.2), (x, y0 + D * (j + 1) / 2, -1.2), (x, y0 + D * (j + 1) / 2, T0), (x, y0 + D * j / 2, T0)] for j in range(2))]
    quad(b, [(-r, y0, .02), (r, y0, .02), (r, y1, .02), (-r, y1, .02)], 'mosaicw', cell=1.2); quad(b, [(-W / 2, y0, T0), (W / 2, y0, T0), (W / 2, y1, T0), (-W / 2, y1, T0)], PV, cell=1.3)
    s.put(b, 'a', 'fixed', 'rock', [*[box(sg * (r + W / 2) / 2, 0, (T0 - 1.2) / 2, (W / 2 - r) / 2, D / 2, (T0 + 1.2) / 2) for sg in (-1, 1)], box(0, 0, (h + T0) / 2, r + .02, D / 2, (T0 - h) / 2), box(0, 0, -.6, r, D / 2, .62), *[box(sg * r * .84, 0, h - .34, r * .17, D / 2, .36) for sg in (-1, 1)]])
    o = Shell(s, W, D, .5, 2.1); Z1 = T0 + 2.6; opens(s, o, 0, T0, Z1, W_, IN, {'s': [(0, .7, T0 + .9, T0 + 1.8)], 'n': [(-1.4, .6, T0 + .9, T0 + 1.8)], 'e': [(0, .6, T0 + .9, T0 + 1.8)]}, {'n': [(1.2, 1.0, 2.05)]}, 5, wkw={'mat': 'ggreen'}, dkw={'pic': 'plank', 'mat': 'ggreen'}); x0, x1, a0, a1 = inner(o)
    massive(s, 'ste', W / 2 + .62, 2.7 - .02, 1.24, T0, 15, .30, 1.2, sg=-1, mat=W_, tread=PV) if False else None
    b = MB(); hx, hy = -1.75, -1.35; roofdeck(s, 'r1', x0 - .1, x1 + .1, a0 - .1, a1 + .1, Z1, 2, 2, (hx - .5, hx + .5, hy - .5, hy + .5)); rungs(s, 'a', hx, hy + .52, T0, Z1 + .2, -1)
    # bell storey: four pillars with arches, a dome
    q = 4.4; Z2 = Z1 + 2.7; t = .62
    for i, (x, y) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): b = MB(); ybox(b, x * q / 2 - (t if x > 0 else 0), x * q / 2 + (0 if x > 0 else t), y * q / 2 - (t if y > 0 else 0), y * q / 2 + (0 if y > 0 else t), Z1, Z2, W_, ch=.02); s.put(b, f'p{i}', 'wall', 'brick', [box(x * (q / 2 - t / 2), y * (q / 2 - t / 2), (Z1 + Z2) / 2, t / 2, t / 2, (Z2 - Z1) / 2)], hp=420)
    for d, M in (('s', T(-q / 2, -q / 2 + t / 2)), ('n', T(q / 2, q / 2 - t / 2, 0, rz=180)), ('e', T(q / 2 - t / 2, -q / 2, 0, rz=90)), ('o', T(-q / 2 + t / 2, q / 2, 0, rz=-90))): archtop(s, 'ar' + d, M, q / 2, q - 2 * t, Z2, (q - 2 * t) / 2 * .9, t, W_, IN); para(s, 'pa' + d, M @ T(0, -t / 2 + .02), t, q - t, Z1, .8, .24, W_, 9, hp=120)
    b = MB(); [ybox(b, sx * (q / 2 - .05) - .17, sx * (q / 2 - .05) + .17, -q / 2 - .12, q / 2 + .12, Z2, Z2 + .2, 'marmor', ch=.02) for sx in (-1, 1)]; [ybox(b, -q / 2 + .12, q / 2 - .12, sy * (q / 2 - .05) - .17, sy * (q / 2 - .05) + .17, Z2, Z2 + .2, 'marmor', ch=.02) for sy in (-1, 1)]; ybox(b, -q / 2 + .1, q / 2 - .1, -q / 2 + .1, q / 2 - .1, Z2 + .02, Z2 + .18, W_, ch=0); s.put(b, 'co', 'roof', 'brick', [box(0, 0, Z2 + .1, q / 2 + .1, q / 2 + .1, .1)], hp=300); dome(s, 'do', 0, 0, Z2 + .2, 1.95, 1.7, .22, .16, 'domer', 12)
    b = MB(); b.tube([(-q / 2 + .3, 0, Z2 - .25), (q / 2 - .3, 0, Z2 - .25)], .07, 'oldcut', 7); bell(b, -.7, 0, Z2 - .3, .42); bell(b, .75, 0, Z2 - .3, .34); s.put(b, 'be', 'panel', 'steel', [box(-.7, 0, Z2 - .75, .34, .34, .36), box(.75, 0, Z2 - .7, .28, .28, .3), box(0, 0, Z2 - .25, 1.9, .07, .07)], hp=200)
    M = T(-r + .05, y1 - .9, 0, rz=80); b = MB(); b.box((.6, 0, 1.25), (1.2, .10, 2.5), 'ggreen', ch=.01, grain=2, M=M); s.put(b, 'd1', 'panel', 'wood', [mbox(M, (.6, 0, 1.25), (.6, .06, 1.25))], hp=90); s.mark('door', 0, y0 - 1.5, 0); return s
def sellit():
    """A row of four cells behind an arcade, with a flat roof one can walk on, reached by stairs at the end."""
    s = town('sellit'); W, D, th, F, Z = 19.2, 7.2, .46, .16, 3.35; ya = -D / 2 + 2.3; h = Shell(s, W, D - 2.3, th, 2.4); hy = 1.15; X = (-7.2, -2.4, 2.4, 7.2); g = (F + 1.0, F + 1.8)
    M = {d: T(0, hy) @ h.F[d] for d in 'sneo'}; o2 = Shell(s, W, D - 2.3, th, 2.4)
    for d in 'sneo': o2.F[d] = M[d]
    opens(s, o2, 0, F, Z, W_, IN, {'n': [(-x, .7, *g) for x in X], 's': [(x + 1.35, .7, *g) for x in X]}, {'s': [(x - .35, 1.05, 2.1) for x in X]}, 5, dkw={'mat': 'ggreen', 'pic': 'plank'}, wkw={'mat': 'ggreen'}) if False else None
    for d in 'sneo':
        L = h.L[d]; wins = [(h.u(d, x + 1.35), .7) for x in X] if d == 's' else [(h.u(d, -x if False else x), .7) for x in X] if d == 'n' else []; drs = [(h.u(d, x - .45), 1.05) for x in X] if d == 's' else []
        hs = [(u - w / 2, u + w / 2, g[0], g[1]) for u, w in wins] + [(u - w / 2, u + w / 2, F - .01, F + 2.1) for u, w in drs]; n = 4 if L > 10 else 2
        for i in range(n): a, e = L * i / n, L * (i + 1) / n; mpanel(s, f'w{d}{i}', M[d], a, e, F - .3, lambda u: Z, [q for q in hs if a <= (q[0] + q[1]) / 2 < e], W_, IN, th, seed=i + ord(d), ends=(0, 0), core=CO)
        for i, (u, w) in enumerate(wins): b = MB(); bandw(b, M[d], u, w, g[0], g[1], -th / 2, .10); [leafw(b, M[d] @ T(u + sg * (w / 2 + .02), -th / 2 - .02, g[0], rz=sg * 12) @ T(sg * w / 4, 0), w / 2 - .02, g[1] - g[0], 'lou', 'ggreen', .035) for sg in (-1, 1)]; s.put(b, f'v{d}{i}', 'window', 'wood', [mbox(M[d], (u, -th / 2, (g[0] + g[1]) / 2), (w, .05, .4))], ghost=True, hp=30)
        for i, (u, w) in enumerate(drs): gdoor(s, f'd{i}', M[d], u, w, 2.1, F, th, leaves=1, pic='plank', bt=.10, mat='ggreen')
    x0, x1, y0, y1 = -W / 2 + th, W / 2 - th, ya + th, D / 2 - th
    for i, xw in enumerate((-4.8, 0, 4.8)): iwl(s, f'i{i}', T(xw, y0, 0, rz=90), y1 - y0, F, Z - .16, [(2.6, 1.0, 2.05)] if i != 1 else [], IN, IN, .3, 5 + i, 2.3)
    AX = [.35, 3.05, 5.75, 8.45, 11.15, 13.85, 16.55, W - .35]; A = T(-W / 2, -D / 2 + .25); arcade(s, 'ar', A, AX[:-1] + [W - .35], F, F + 1.75, Z, .42, W_, IN, .18)
    for i, (a, e) in enumerate(((0, .35), (W - .35, W))): b = MB(); ybox(b, a, e, -.21, .21, F - .3, Z, W_, A, ch=0); s.put(b, f'ep{i}', 'wall', 'brick', [mbox(A, ((a + e) / 2, 0, (F + Z) / 2), ((e - a) / 2, .21, (Z - F) / 2))], hp=240)
    ground(s, W, D, F); b = MB(); quad(b, [(-W / 2 + .05, -D / 2 + .05, F), (W / 2 - .05, -D / 2 + .05, F), (W / 2 - .05, ya + .05, F), (-W / 2 + .05, ya + .05, F)], 'mosaicw', cell=1.2); quad(b, [(x0, y0 - .5, F + .004), (x1, y0 - .5, F + .004), (x1, y1, F + .004), (x0, y1, F + .004)], PV, cell=1.2); s.put(b, 'fl', 'fixed', 'rock', [box(0, 0, F / 2, W / 2, D / 2, F / 2)])
    roofdeck(s, 'r', -W / 2 + .2, W / 2 - .2, -D / 2 + .2, D / 2 - .2, Z, 6, 3); sh = Shell(s, W, D, .4, 2.3); paras(s, sh, Z, .55, .28, {'e': [(-1.2, .2)]}); massive(s, 'st', W / 2 + .62, 3.1, 1.24, Z, 14, .30, 1.4, sg=-1, mat=W_, tread=PV)
    for i, x in enumerate(X):
        bedw(s, f'b{i}', x + 1.25 * (1 if i % 2 else -1), y1 - 1.1, F, 0); i % 2 or table(s, f't{i}', x + 1.62, y0 + .33, F, .9, .6, 0, mat='gbrown'); shelf(s, f's{i}', T(x - .2, y1 - .02, 0, rz=180), 0, F + 1.5, .9, 3, i)
    b = MB(); [ybox(b, x - .9, x + .9, ya - .42, ya - .04, F, F + .42, W_, ch=.03) for x in (0.0,)]; s.put(b, 'pe', 'wall', 'brick', [box(0, ya - .23, F + .21, .9, .19, .21)], hp=200); lyhty(s, -4.8, -2.5, F + 2.2, Z - .2); lyhty(s, 4.8, -2.5, F + 2.2, Z - .2, 'lamp2'); [s.mark('ger', x, -D / 2 - .35, .3) for x in (-7.5, -2.0, 3.4)]; s.mark('door', 0, -D / 2 - 1.2, 0); return s
def kappeli_r():
    """A chapel no bigger than a room: white, a barrel roof, one bell."""
    s = town('kappeli_r'); W, D, th, F, Z = 4.0, 5.4, .46, .14, 2.45; o = Shell(s, W, D, th, 2.1); x0, x1, y0, y1 = inner(o); opens(s, o, 0, F, Z, W_, IN, {'e': [(.3, .45, F + 1.0, F + 1.7)], 'o': [(.3, .45, F + 1.0, F + 1.7)]}, {'s': [(0, 1.05, 2.05)]}, 3, wkw={'none': 1}); ground(s, W, D, F); simpledeck(s, 'fl', o, F, 'mosaicw', 1, 1, kind='fixed'); barrel(s, 'v', -W / 2, W / 2, -D / 2 + .42, D / 2 - .42, Z, 1.35, .24, 2, W_, IN)
    for i, M in enumerate((T(0, -D / 2 + .21), T(0, D / 2 - .21, 0, rz=180))): lune(s, f'l{i}', M, -W / 2, W / 2, Z, 1.35, .42, W_, IN, .22)
    b = MB(); [ybox(b, sx * .52 - .14, sx * .52 + .14, -D / 2 + .02, -D / 2 + .40, Z + 1.4, Z + 2.35, W_, ch=.02) for sx in (-1, 1)]; ybox(b, -.72, .72, -D / 2 - .02, -D / 2 + .44, Z + 2.35, Z + 2.52, W_, ch=.03); bell(b, 0, -D / 2 + .21, Z + 2.36, .26); b.box((0, -D / 2 + .21, Z + 2.8), (.07, .07, .6), W_, ch=0); b.box((0, -D / 2 + .21, Z + 2.88), (.36, .07, .07), W_, ch=0); s.put(b, 'bl', 'wall', 'brick', [box(0, -D / 2 + .21, Z + 1.95, .7, .2, .6)], hp=160)
    b = MB(); ybox(b, -.6, .6, y1 - .6, y1 - .02, F, F + .95, 'marmor', ch=.02); [b.lathe([(.035, 0), (.03, .22), (0, .23)], 'linen', 7, T(x, y1 - .3, F + .95)) for x in (-.4, -.25, .35)]; s.put(b, 'al', 'wall', 'stone', [box(0, y1 - .31, F + .48, .6, .29, .48)], hp=200, inner=True); lyhty(s, 0, .3, F + 1.9, Z + 1.0); s.mark('door', 0, -D / 2 - 1.1, 0); return s
# ------------------------------------------------------------------ dry stone walls of the fields
def dry(name, L, H, seed, low=-.35, th=.62, lean=.06, tops=None, ghost=False):
    """Wall of field stones without mortar: rough top, a few stones that stand out."""
    s = Set(name, ground=False); s.sky = .7; q = random.Random(seed); b = MB(); n = max(3, round(L / .42)); X = [-L / 2 + L * i / n for i in range(n + 1)]; f = tops or (lambda x: H); Z = [f(x) + (q.uniform(-.07, .06) if 0 < i < n else 0) for i, x in enumerate(X)]; h = th / 2
    for i in range(n):
        a, e, za, ze = X[i], X[i + 1], Z[i], Z[i + 1]; la, le = h - lean * (za - low), h - lean * (ze - low)
        for sg in (-1, 1): g = [(a, sg * h, low), (e, sg * h, low), (e, sg * le, ze), (a, sg * la, za)]; quad(b, g if sg < 0 else g[::-1], WA, None, [(a, low), (e, low), (e, ze), (a, za)] if sg < 0 else [(-e + 7, low), (-a + 7, low), (-a + 7, za), (-e + 7, ze)][::1] if False else None, 1.2)
        quad(b, [(a, -la, za), (e, -le, ze), (e, le, ze), (a, la, za)], WA, cell=1.2)
        if q.random() < .75: rock(b, ((a + e) / 2, q.uniform(-.08, .08), (za + ze) / 2 - .02), q.uniform(.13, .20), i + seed, (1.35, 1.1, .62), 'greyrock', 6, 4)
    for x, sg, z in ((X[0], -1, Z[0]), (X[-1], 1, Z[-1])): l = h - lean * (z - low); g = [(x, -h, low), (x, h, low), (x, l, z), (x, -l, z)]; quad(b, g if sg > 0 else g[::-1], WA, cell=1.2)
    k = max(1, round(L / 1.3)); s.put(b, 'a', 'wall', 'rock', [box(-L / 2 + L * (i + .5) / k, 0, (low + f(-L / 2 + L * (i + .5) / k)) / 2, L / k / 2, h * .92, (f(-L / 2 + L * (i + .5) / k) - low) / 2) for i in range(k)], hp=420); return s
def aita_ra(): return dry('aita_ra', 2.6, .95, 3)
def aita_rb(): return dry('aita_rb', 2.6, .95, 8)
def aita_rc(): return dry('aita_rc', 2.6, .95, 5, tops=lambda x: .95 - .72 * smooth((x + .7) / .9))
def penger(name, seed, tops=0):
    """Wall that holds a terrace: seen from below, its top lies level with the soil behind it. The origin is its upper front edge."""
    s = Set(name, ground=False); s.sky = .7; q = random.Random(seed); b = MB(); L = 2.6; n = 6; low = -2.5; X = [-L / 2 + L * i / n for i in range(n + 1)]; Z = [.10 + (q.uniform(-.05, .08) if 0 < i < n else 0) for i in range(n + 1)]; ln = .11
    for i in range(n):
        a, e, za, ze = X[i], X[i + 1], Z[i], Z[i + 1]; w = lambda z: ln * z; quad(b, [(a, w(low), low), (e, w(low), low), (e, 0, ze), (a, 0, za)], WA, cell=1.2); quad(b, [(a, 0, za), (e, 0, ze), (e, .55, ze - .06), (a, .55, za - .06)], WA, cell=1.2); quad(b, [(e, .55, -.5), (a, .55, -.5), (a, .55, za - .06), (e, .55, ze - .06)], WA, cell=1.2)
        if q.random() < .6: rock(b, ((a + e) / 2, .22, (za + ze) / 2 - .02), q.uniform(.14, .22), i + seed, (1.4, 1.1, .6), 'greyrock', 6, 4)
    for x, sg in ((-L / 2, -1), (L / 2, 1)): g = [(x, ln * low, low), (x, .55, low), (x, .55, .05), (x, 0, .10)]; quad(b, g if sg > 0 else g[::-1], WA, cell=1.2)
    s.put(b, 'a', 'fixed', 'rock', [box(-.65, .16, low / 2 + .04, .65, .38, -low / 2 + .04), box(.65, .16, low / 2 + .04, .65, .38, -low / 2 + .04)]); return s
def penger_a(): return penger('penger_a', 3)
def penger_b(): return penger('penger_b', 11)
def aloni():
    """Threshing floor: a round paved place with a low ring of upright stones."""
    s = Set('aloni'); b = MB(); q = random.Random(5); R = 5.6; b.lathe([(R + .3, -.5), (R + .3, .05), (0, .07)], PV, 28); B = [mbox(T(rz=a), (0, 0, -.2), (R * .92, R * .38, .26)) for a in (0, 45, 90, 135)]; s.put(b, 'f', 'fixed', 'rock', B); n = 34
    for part in range(4):
        b = MB(); C = []
        for i in range(n):
            if i // 9 != part or i in (3, 4, 20, 21): continue
            a = 6.2832 * i / n; h = q.uniform(.42, .62); M = T(R * math.cos(a), R * math.sin(a), 0, rz=math.degrees(a) + 90); b.box((0, 0, h / 2 - .1), (6.2832 * R / n - .03, .20, h + .2), 'greyrock', (q.uniform(-4, 4), q.uniform(-3, 3), 0), ch=.04, M=M); C.append(mbox(M, (0, 0, h / 2 - .1), (3.1416 * R / n - .015, .10, h / 2 + .1)))
        s.put(b, f'r{part}', 'wall', 'rock', C, hp=300)
    return s
def olkikasa():
    """Heap of threshed straw with a wooden fork."""
    s = Set('olkikasa'); b = MB(); q = random.Random(9); grid(b, -1.9, 1.9, -1.6, 1.6, lambda x, y: 1.25 * max(0, 1 - (x / 1.8) ** 2 - (y / 1.5) ** 2) ** .8 + .05 * nz(x * 3, y * 3) - .06, 'hay', 12, 10); s.put(b, 'a', 'fixed', 'canvas', [box(0, 0, .35, 1.25, 1.0, .38), box(0, 0, .85, .75, .6, .25)]); b = MB(); b.tube([(1.2, -.9, .1), (.9, -.55, 1.55)], .02, 'oldcut', 6); s.put(b, 'h', 'panel', 'wood', [box(1.05, -.72, .8, .1, .15, .75)], hp=8, ghost=True); return s
# ------------------------------------------------------------------ the camps: tents and stores of both armies under their own names, so that their big packs need not be loaded
def lent(f, n):
    def g(): s = f(); s.name = n; return s
    g.__name__ = n; return g
import alamein as AL, wadileiri as WL
CAMP = [lent(WL.teltta_it, 'teltta_ri'), lent(WL.varasto_it, 'varasto_ri'), lent(AL.teltta_de, 'teltta_rd'), lent(AL.varasto_de, 'varasto_rd'), lent(AL.kanisterit, 'kanisterit_r')]
LINNA = [*CAMP, aita_ra, aita_rb, aita_rc, penger_a, penger_b, aloni, olkikasa, l_muuri, l_aukko, l_murtunut, l_takaportti, l_portaat, l_torni, l_paatorni, l_portti, l_temppeli, l_pylvaat, l_pylvas, l_tynka, l_rummut, l_kaivo, l_kaide, m_muuri, m_pilari, m_aukko, m_ovi, portti_r, sellit, kappeli_r]
if __name__ == '__main__': main('rodoslinna', LINNA)
