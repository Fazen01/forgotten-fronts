"""Shanghai: houses with closed shutters that fill the streets, and two that are only ruins. Run: pk.sh shtalot2 shtalot2"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from heaps import Always
from shkit import *
HI = 3.3
def closed(name, W, D, G, n, out, cols, seed, sign_, orn='trimstone', frame='shdoor', style='band', shut_='shshut', side=None, wide=1.3, bay=None, roof_=.8, top=None, lit=.5, sidewins=()):
    """Shop house that is locked: boards before the shop below, windows above, some with a light on. cols: middles of the windows; G: height of the shop; n: floors above it; bay: floors with a closed balcony of wood."""
    s = town(name); q = random.Random(seed); M = sides(W, D); side = side or out; Z = [0, G] + [G + HI * (i + 1) for i in range(n)]; op = lambda: ({'lit': q.randrange(16)} if q.random() < lit else {'dark': q.random() < .4}); bk = dict(style='none', frame=frame, sill='granite', scar=False)
    dr = W * .5 - 1.0; mock(s, 'p0s', M[0], W, 0, G, [(W / 2 - .55, W - 2.3, .25, G - 1.15, {'dark': True}), (W - .95, 1.0, .25, G - 1.15, {'dark': True})], 'shbrown', style='none', frame='shbrown', sill=None, scar=False, hp=300, seed=seed)
    b = MB(); shutters(b, M[0], W / 2 - .55, W - 2.34, .27, G - 1.17, shut_, .06); shutters(b, M[0], W - .95, .97, .27, G - 1.17, 'shdoor', .08); [ybox(b, x - .1, x + .1, -.08, .02, 0, G - .1, orn, M[0]) for x in (.12, W - 1.55, W - .12)]; ybox(b, 0, W, -.16, .02, G - .16, G + .1, orn, M[0]); ybox(b, .1, W - 1.6, -.1, .02, 0, .25, 'granite', M[0]); s.put(b, 'luukut', 'door', 'wood', [mbox(M[0], (W / 2 - .55, .08, G / 2 - .4), (W / 2 - 1.2, .04, G / 2 - .7))], hp=90)
    if sign_: board(s, 'kyltti', M[0], sign_, W / 2 - .55, G - .62, min(4.6, W - 2.6), .74)
    mock(s, 'p0n', M[2], W, 0, G, [(W * .3, 1.1, .1, 2.3, {'shut': 'shdoor'}), (W * .72, 1.2, 1.2, 2.5, op())], side, seed=seed + 1, **bk)
    for d, k in (('e', 1), ('o', 3)):
        for j in range(n + 1): mock(s, f'q{j}{d}', M[k], D, Z[j], Z[j + 1], [(x, 1.0, Z[j] + 1.0, Z[j] + 2.5, op()) for x in sidewins] if j else [], side, seed=seed + j + k, secs=2, **bk)
    for j in range(1, n + 1):
        z = Z[j]; mock(s, f'p{j}s', M[0], W, z, Z[j + 1], [(x, wide, z + .75, z + 2.6, op()) for x in cols], out, secs=2, style=style, frame=frame, orn=orn, seed=seed + j * 3); mock(s, f'p{j}n', M[2], W, z, Z[j + 1], [(x, 1.1, z + .9, z + 2.4, op()) for x in (W * .26, W * .74)], side, seed=seed + j * 5, **bk)
    if bay:
        x, w, j0, j1 = bay; z0, z1 = Z[j0], Z[j1] + 2.95; b = MB(); A = M[0]; ybox(b, x - w / 2, x + w / 2, -.95, 0, z0 + .1, z0 + .3, 'shbrown', A); ybox(b, x - w / 2 - .08, x + w / 2 + .08, -1.05, 0, z1, z1 + .14, orn, A)
        for j in range(j0, j1 + 1):
            z = Z[j]; ybox(b, x - w / 2, x + w / 2, -.93, 0, z + .3 if j == j0 else z - .35, z + 1.05, out if j % 2 else 'shbrown', A); m = max(2, round(w / .75))
            for i in range(m): a = x - w / 2 + w * i / m; e = a + w / m; k = q.randrange(16); quad(b, [(a + .05, -.86, z + 1.05), (e - .05, -.86, z + 1.05), (e - .05, -.86, z + 2.6), (a + .05, -.86, z + 2.6)], 'shpane' if q.random() < lit else 'dark', A, [(k % 4 / 4 + u * .25, 1 - (k // 4) / 4 - .25 + v * .25) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]); [ybox(b, X - .05, X + .05, -.93, -.8, z + 1.05, z + 2.65, 'shbrown', A) for X in (a + .05 if i == 0 else a, e - .05 if i == m - 1 else e)]
            for g in (-1, 1): X = x + g * (w / 2 - .02); f = [(X, -.86, z + 1.05), (X, 0, z + 1.05), (X, 0, z + 2.6), (X, -.86, z + 2.6)]; quad(b, f if g > 0 else f[::-1], 'shbrown', A, cell=9)
            ybox(b, x - w / 2, x + w / 2, -.93, 0, z + 2.6, z + 2.95, 'shbrown', A)
        s.put(b, 'erkkeri', 'wall', 'wood', [mbox(A, (x, -.48, (z0 + z1) / 2), (w / 2, .46, (z1 - z0) / 2))], hp=260)
    sh = SimpleNS(W=W, D=D, th=.34); R_ = Z[-1]; moulding(s_ := MB(), sh, R_ - .3, CORNICE, orn, on='sn') if False else None; b = MB(); [ybox(b, -.0, W, -o, .02, R_ - .34 + a, R_ - .34 + e, orn, M[0]) for a, e, o in CORNICE]; s.put(b, 'lista', 'window', 'brick', [mbox(M[0], (W / 2, -.1, R_ - .1), (W / 2, .12, .2))], ghost=True, hp=400); flatroof(s, W, D, R_, out if not callable(out) else side, roof_, orn, th=.28); b = MB(); r = random.Random(seed); tank(b, W * .2, D * .22, R_ + .12, .8, 1.5); ybox(b, -W * .3 - .9, -W * .3 + .9, D * .1 - 1.1, D * .1 + 1.1, R_ + .1, R_ + 2.1, side); ybox(b, -W * .3 - 1.0, -W * .3 + 1.0, D * .1 - 1.2, D * .1 + 1.2, R_ + 2.1, R_ + 2.22, orn); s.put(b, 'katolla', 'fixed', 'brick', [box(W * .2, D * .22, R_ + 1.4, .7, .7, 1.2), box(-W * .3, D * .1, R_ + 1.1, .9, 1.1, 1.1)])
    top and top(s, R_, M); b = MB(); s.put(b, 'jalka', 'fixed', 'rock', [foot(b, -W / 2, W / 2, -D / 2, D / 2, .12, 'granite', .04, ledge=.3)]); return s
class SimpleNS:
    def __init__(s, **k): s.__dict__.update(k)
def fins(col, W, xs, h=2.2, mat='trimstone'):
    def f(s, R_, M):
        b = MB(); [ybox(b, x - .16, x + .16, -.3, .1, R_ - 2.0, R_ + h - abs(x - W / 2) * .35, mat, M[0], ch=.02) for x in xs]; ybox(b, W / 2 - 2.0, W / 2 + 2.0, -.1, .28, R_ + .3, R_ + 1.5, mat, M[0]); [tubes(b, [(x, -.33, R_ - 1.9), (x, -.33, R_ + h - .15 - abs(x - W / 2) * .35)], col, .026, M[0]) for x in xs]; s.put(b, 'evat', 'fixed', 'concrete', [mbox(M[0], (W / 2, 0, R_ + .5), (2.0, .2, 1.0))])
    return f
def su_a(): return closed('su_a', 8.0, 12.0, 4.1, 3, 'shgreyb', (1.6, 4.0, 6.4), 3, 'k2', bay=(4.0, 5.4, 1, 2), sidewins=(4, 8.4))
def su_b(): return closed('su_b', 10.0, 12.0, 4.3, 3, 'shcream', (1.7, 5.0, 8.3), 11, 'k3', orn='trimstone', style='band', shut_='shdoor', wide=1.5, side='shgreyb', lit=.6)
def su_c(): return closed('su_c', 9.0, 12.0, 4.3, 4, 'shrose', (1.8, 4.5, 7.2), 17, 'k5', style='none', shut_='shbrown', wide=1.7, side='shgreyb', top=fins('tubepink', 9.0, (3.3, 3.9, 4.5, 5.1, 5.7)), lit=.6)
def su_d(): return closed('su_d', 12.0, 12.0, 4.2, 2, 'shred', (1.6, 4.4, 7.6, 10.4), 23, 'k6', orn='trimstone', shut_='shblueb', wide=1.3, side='shred', bay=(6.0, 3.6, 1, 2), sidewins=(3.4, 8.6))
def su_e(): return closed('su_e', 7.0, 12.0, 4.0, 3, 'shjade', (1.7, 5.3), 31, 'k7', wide=1.6, side='shgreyb', lit=.7)
def ruin(name, W, D, H, out, inn, seed, open_e=False):
    """What a bomb has left of a shop house: walls up to the first floor, the heap inside can be climbed over."""
    s = town(name); q = random.Random(seed); M = sides(W, D); th = .38; f = lambda a, w, k, lo: (lambda x: max(lo, H * (.5 + .5 * math.cos(x * w + a)) * (.72 + .28 * math.sin(x * k))))
    prof = {'s': lambda x: 3.6 if x < 1.6 else 4.6 if x > W - 2.2 else (.5 if 2.2 < x < 4.2 else 1.0), 'n': lambda x: 5.4 - 2.6 * abs(math.sin(x * .7)) if x < W * .55 else .6 + .3 * math.sin(x * 3), 'e': lambda x: 5.6 - x * .42 if x < D * .72 else 1.0 + .3 * math.sin(x * 4), 'o': lambda x: 1.2 + 4.6 * max(0, (x - 3) / (D - 3)) ** .8}
    for d, A in zip('seno', M): L = W if d in 'sn' else D; a = 0 if d in 'sn' else th; torn(s, 'r' + d, A @ T(a, 0), L - 2 * a, 0, lambda x, g=prof[d], a=a: (lambda v: 0 if (d == 's' and 2.2 < x < 4.0) or (d == 'n' and W - 3.4 < x < W - 1.8) else v)(g(x + a)), out, inn, th, 8 if L > 10 else 6, seed + ord(d), .4, 420)
    b = MB(); z = 3.3; [ybox(b, W / 2 - th - 2.2 + i * .0, W / 2 - th + .02, D / 2 - th - 1.0 - i * 1.1, D / 2 - th - i * 1.1 + .1 - (.0), z - .16, z - q.uniform(0, .01), 'planks') for i in range(0)]; [strut(b, (W / 2 - th - .05, -D / 2 + 2 + i * 1.5, 3.2), (W / 2 - th - q.uniform(1.2, 3.0), -D / 2 + 2.3 + i * 1.5, q.uniform(1.0, 2.2)), .16, .2, 'oldbeam' if False else 'planks') for i in range(4)]; s.put(b, 'palkit', 'beam', 'wood', [box(W / 2 - 1.4, 0, 2.6, .8, 2.4, .1)], ghost=True, hp=70)
    rubble(Always(s), 'kasa0', -W * .12, D * .08, W * .62, D * .5, 1.25, (out, 'brick', 'planks'), 0, 60, seed); rubble(Always(s), 'kasa1', W * .22, -D * .28, W * .4, D * .3, .7, (out, 'brick', 'render'), 0, 30, seed + 4); b = MB(); s.put(b, 'jalka', 'fixed', 'rock', [foot(b, -W / 2, W / 2, -D / 2, D / 2, .08, 'granite', .03, ledge=.4)]); return s
def rivi(name, L, seed):
    """Three or four houses in one piece, for the far side of a street where nobody gets in: only the front, 5 m deep, one solid body. L: (width, height of the shop, floors, colour, orn, window width, sign)."""
    s = town(name); q = random.Random(seed); T_ = sum(l[0] for l in L); x = -T_ / 2; D = 5.0; b = MB(); B = []
    for i, (W, G, n, out, orn, ww, sg) in enumerate(L):
        A = T(x, -D / 2); H = G + HI * n; R_ = H + .7; k = max(2, round(W / 3.1)); xs = [W * (j + .5) / k for j in range(k)]; wins = [(p - ww / 2, p + ww / 2, G + HI * f + .75, G + HI * f + 2.6) for f in range(n) for p in xs]; low = [(.9, W - .9, .25, G - 1.15)]
        for a, e, za, ze, ta, te in cutrect(0, W, 0, lambda _: R_, wins + low): quad(b, [(a, 0, za), (e, 0, ze), (e, 0, te), (a, 0, ta)], 'shbrown' if te <= G - .2 else out, A, cell=2.2)
        for a, e, z0, z1 in wins:
            for X, sgn in ((a, -1), (e, 1)): f = [(X, 0, z0), (X, .16, z0), (X, .16, z1), (X, 0, z1)]; quad(b, f if sgn < 0 else f[::-1], out, A, cell=9)
            lit = q.random() < .5; k_ = q.randrange(16); quad(b, [(a, .16, z0), (e, .16, z0), (e, .16, z1), (a, .16, z1)], 'shpane' if lit else 'rooms', A, [(k_ % 4 / 4 + u * .25, 1 - (k_ // 4) / 4 - .25 + v * .25) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]); quad(b, [(a, 0, z0), (e, 0, z0), (e, .16, z0), (a, .16, z0)], orn, A, cell=9); quad(b, [(a, .16, z1), (e, .16, z1), (e, 0, z1), (a, 0, z1)], out, A, cell=9); ybox(b, a - .12, e + .12, -.06, .0, z1, z1 + .16, orn, A); ybox(b, a - .1, e + .1, -.09, .02, z0 - .09, z0, orn, A)
        shutters(b, A, W / 2, W - 1.8, .25, G - 1.15, ('shshut', 'shdoor', 'shbrown')[i % 3], .06); quad(b, [(.9, .14, .25), (W - .9, .14, .25), (W - .9, .14, G - 1.15), (.9, .14, G - 1.15)], 'dark', A, cell=9); ybox(b, 0, W, -.14, .02, G - .16, G + .12, orn, A); [ybox(b, 0, W, -o, .02, H - .34 + a, H - .34 + e, orn, A) for a, e, o in CORNICE]; ybox(b, 0, W, -.03, .3, R_, R_ + .1, orn, A)
        if sg: ybox(b, W / 2 - 2.1, W / 2 + 2.1, -.1, .02, G - .98, G - .26, 'goldp', A); pict(b, sg, (W / 2, -.105, G - .62), 4.0, .64, A)
        for X, sgn in ((0, -1), (W, 1)):
            hn = L[i + sgn][1] + HI * L[i + sgn][2] + .7 if 0 <= i + sgn < len(L) else 0
            if hn < R_: f = [(X, 0, hn), (X, D, hn), (X, D, R_), (X, 0, R_)]; quad(b, f if sgn > 0 else f[::-1], 'shgreyb', A, cell=2.2)
        quad(b, [(0, .3, H + .1), (W, .3, H + .1), (W, D, H + .1), (0, D, H + .1)], 'concrete', A, cell=9); quad(b, [(W, D, 0), (0, D, 0), (0, D, H + .1), (W, D, H + .1)], 'shgreyb', A, cell=2.2); quad(b, [(W, .3, H + .1), (0, .3, H + .1), (0, .3, R_), (W, .3, R_)], out, A, cell=9); B.append(mbox(A, (W / 2, D / 2, R_ / 2), (W / 2, D / 2, R_ / 2))); x += W
    s.put(b, 'rivi', 'fixed', 'brick', B); return s
def su_rivi1(): return rivi('su_rivi1', [(9.6, 4.1, 3, 'shgreyb', 'trimstone', 1.2, 'k4'), (10.4, 4.3, 2, 'shcream', 'trimstone', 1.5, None), (10.0, 4.1, 3, 'shred', 'trimstone', 1.2, 'k6')], 3)
def su_rivi2(): return rivi('su_rivi2', [(10.4, 4.2, 2, 'shred', 'trimstone', 1.3, None), (9.2, 4.3, 4, 'shrose', 'trimstone', 1.7, 'k5'), (10.4, 4.0, 3, 'shgreyb', 'trimstone', 1.2, None)], 8)
def su_rivi3(): return rivi('su_rivi3', [(9.8, 4.3, 3, 'shjade', 'trimstone', 1.5, 'k7'), (10.2, 4.1, 2, 'shgreyb', 'trimstone', 1.3, 'k2'), (10.0, 4.3, 3, 'shcream', 'trimstone', 1.4, None)], 21)
def su_r1(): return ruin('su_r1', 9.0, 12.0, 6.0, 'shcream', 'greenl', 5)
def su_r2(): return ruin('su_r2', 8.0, 12.0, 6.0, 'shgreyb', 'papers2', 14)
if __name__ == '__main__': main('shtalot2', [su_a, su_b, su_c, su_d, su_e, su_rivi1, su_rivi2, su_rivi3, su_r1, su_r2])
