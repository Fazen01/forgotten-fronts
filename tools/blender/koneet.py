"""Aeroplanes of the island map: a Grumman Wildcat and a Zero, standing, crashed and in pieces. The nose points to +y (north), wings along x. Run: FF_SUMMER=1 tools/blender/build.sh koneet.py wildcat ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from saari import *
def ring(sec, m=20):
    """Cross-section of a fuselage: (y, height of its middle, half width, up, down, squareness)."""
    y, zc, w, hu, hd = sec[:5]; k = sec[5] if len(sec) > 5 else 1.0; out = []
    for i in range(m): a = 2 * math.pi * i / m; c, s_ = math.cos(a), math.sin(a); f = lambda v: math.copysign(abs(v) ** k, v); out.append((w * f(c), y, zc + (hu if s_ > 0 else hd) * f(s_)))
    return out
def between(S, y):
    """Cross-section at any place along the fuselage."""
    for a, e in zip(S, S[1:]):
        if a[0] >= y >= e[0]: t = (a[0] - y) / (a[0] - e[0]); A_, E_ = list(a) + [1.0] * (6 - len(a)), list(e) + [1.0] * (6 - len(e)); return tuple(p + (q - p) * t for p, q in zip(A_, E_))
    return S[0] if y > S[0][0] else S[-1]
def fuselage(b, S, top, belly, M=None, m=20, line=-.25, ends=(True, True), torn=(None, None), wave=0.0, step=.5):
    """Skin round the sections. line: where the belly colour begins (share of the height). torn: ragged edge at the front or back end, with this depth."""
    Y = []
    for a, e in zip(S, S[1:]): n = max(1, round((a[0] - e[0]) / step)); Y += [a[0] + (e[0] - a[0]) * k / n for k in range(n)]
    Y.append(S[-1][0]); L = [between(S, y) for y in Y]; q = random.Random(int(abs(S[0][0]) * 100)); R_ = [ring(s_, m) for s_ in L]
    for e, d in ((0, torn[0]), (-1, torn[1])):
        if d: R_[e] = [(x, y + (d if e == 0 else -d) * q.uniform(-.3, 1), z) for x, y, z in R_[e]]
    per = [sum(math.dist(r[i], r[(i + 1) % m]) for i in range(m)) for r in R_]; v = [p for r in R_ for p in r]; F_, U = {top: [], belly: []}, {top: [], belly: []}
    for j in range(len(R_) - 1):
        zc, hu, hd = L[j][1], L[j][3], L[j][4]
        for i in range(m):
            a = 2 * math.pi * (i + .5) / m; lim = line + wave * math.sin(L[j][0] * 2.3); mat = top if math.sin(a) > lim else belly; g = (j * m + i, (j + 1) * m + i, (j + 1) * m + (i + 1) % m, j * m + (i + 1) % m); g = g[::-1]; w = 3.6; U[mat].append([(-v[k][1], ((k % m) if not (i == m - 1 and k % m == 0) else m) / m * w) for k in g]); F_[mat].append(g)
    for mat in {top, belly}: F_[mat] and b.add(v, F_[mat], U[mat], mat, True, M)
    for e, on in ((0, ends[0]), (-1, ends[1])):
        if on: r = R_[e]; b.add(r, [tuple(range(m)) if e else tuple(range(m))[::-1]], [[(p[0], p[2]) for p in (r if e else r[::-1])]], belly, False, M)
        elif torn[0 if e == 0 else 1]:  # one sees the inside, with its frames
            sg = -1 if e == 0 else 1; r0 = R_[e]; r1 = [(x * .97, y, z) for x, y, z in ring(between(S, S[e][0] + sg * .9), m)]; b.add([*[(x * .985, y, z) for x, y, z in r0], *r1], [((i, m + i, m + (i + 1) % m, i + m * 0 if False else (i + 1) % m) if sg < 0 else ((i + 1) % m, m + (i + 1) % m, m + i, i)) for i in range(m)], [[(0, 0), (0, .9), (.2, .9), (.2, 0)]] * m, 'primer', True, M); b.add(r1, [tuple(range(m)) if sg > 0 else tuple(range(m))[::-1]], [[(p[0], p[2]) for p in (r1 if sg > 0 else r1[::-1])]], 'dark', False, M)
def foil(c, t):
    """Profile of a wing: front edge at 0, back edge at -c. Upper side first."""
    X = (0, .04, .16, .34, .62, 1.0); H_ = lambda x: 5 * t * (.2969 * math.sqrt(x) - .126 * x - .3516 * x * x + .2843 * x ** 3 - .1036 * x ** 4); up = [(-c * x, c * H_(x) * 1.15) for x in X]; lo = [(-c * x, -c * H_(x) * .75) for x in X[1:-1]][::-1]; return up + lo
def wing(b, side, y0, z0, x0, span, c0, c1, th=(.14, .09), dihed=4, sweep=.0, round_=.0, top='wildb', bot='wildg', M=None, to=1.0, frm=0.0, n=7, torn=0, seed=0, bend=0):
    """One wing. side: 1 = right (+x). Chord c0 at the root, c1 at the tip; round_: the share of the span that is rounded off. frm..to: the part that is still there."""
    q = random.Random(seed); P = []; S_ = [frm + (to - frm) * k / n for k in range(n + 1)]
    if round_ and to == 1: S_ = [frm + (1 - round_ - frm) * k / n for k in range(n + 1)] + [1 - round_ + round_ * t for t in (.3, .55, .75, .9, .985)]
    for s_ in S_:
        c = c0 + (c1 - c0) * s_; yl = y0 - sweep * s_
        if round_ and s_ > 1 - round_: k = math.sqrt(max(.0, 1 - ((s_ - 1 + round_) / round_) ** 2)); k = max(k, .06); yl -= c * (1 - k) * .45; c *= k
        x = x0 + (span - x0) * s_; z = z0 + (x - x0) * math.tan(rad(dihed)) + bend * max(0, s_ - .45) ** 2; pr = foil(c, th[0] + (th[1] - th[0]) * s_); j = [0] * len(pr)
        if torn and s_ == to < 1: j = [q.uniform(-.1, .5) * torn for _ in pr]
        if torn and s_ == frm > 0: j = [-q.uniform(-.1, .5) * torn for _ in pr]
        P.append([(side * (x + d), yl + p, z + h) for (p, h), d in zip(pr, j)])
    m = len(P[0]); v = [p for r in P for p in r]; F_ = {top: [], bot: []}; U = {top: [], bot: []}
    for i in range(len(P) - 1):
        for k in range(m):
            k2 = (k + 1) % m; g = (i * m + k, (i + 1) * m + k, (i + 1) * m + k2, i * m + k2); g = g if side < 0 else g[::-1]; mat = top if k < 5 else bot; F_[mat].append(g); U[mat].append([(-v[h][1], v[h][0]) for h in g])
    [b.add(v, F_[mt], U[mt], mt, True, M) for mt in {top, bot}]
    for r, on, sg in ((P[-1], True, 1), (P[0], frm > 0, -1)):
        if on: g = tuple(range(m)); g = g if (side * sg > 0) == False else g[::-1]; b.add(r, [g[::-1]], [[(r[k][1], r[k][2]) for k in g[::-1]]], 'dark' if torn else bot, False, M)
    return P
def fin(b, x, pts, th, mat, M=None, flat=False):
    """Tail surface with a rounded front edge. pts: outline (y, z) seen from the side, or (y, x) when it lies flat."""
    pts = [p for i in range(len(pts)) for p in ((pts[i][0] * .78 + pts[(i + 1) % len(pts)][0] * .22, pts[i][1] * .78 + pts[(i + 1) % len(pts)][1] * .22), (pts[i][0] * .22 + pts[(i + 1) % len(pts)][0] * .78, pts[i][1] * .22 + pts[(i + 1) % len(pts)][1] * .78))]  # rounded corners
    n = len(pts); cy = sum(p[0] for p in pts) / n; cz = sum(p[1] for p in pts) / n; mk = lambda p, s_, k: ((x + s_ * th * .5, cy + (p[0] - cy) * k, cz + (p[1] - cz) * k) if not flat else (cz + (p[1] - cz) * k, cy + (p[0] - cy) * k, x + s_ * th * .5)); L = [mk(p, -1, .84) for p in pts]; C_ = [mk(p, 0, 1) for p in pts]; R_ = [mk(p, 1, .84) for p in pts]; ar = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)); fl = (ar > 0) != flat; v = L + C_ + R_; F_ = [tuple(range(n)) if not fl else tuple(range(n))[::-1], tuple(range(2 * n, 3 * n))[::-1] if not fl else tuple(range(2 * n, 3 * n))]
    for i in range(n): j = (i + 1) % n; F_ += [g if not fl else g[::-1] for g in ((i, n + i, n + j, j), (n + i, 2 * n + i, 2 * n + j, n + j))]
    b.add(v, F_, [[((-v[k][1], v[k][2]) if not flat else (-v[k][1], v[k][0])) for k in g] for g in F_], mat, True, M)
def canopy(s, id, S, y0, y1, w, h, bars, M=None, slide=None, z=None, gone=False):
    """Glass over the cockpit in a frame. bars: places of the hoops. slide: the part (from, to) that has been pushed back over the rest."""
    b, g = MB(), MB(); M = M or I4; n = 8; hoop = lambda y, k=1.0, up=0: [(w * k * math.cos(a), y, (z or between(S, y)[1] + between(S, y)[3] * .86) + up + h * prof(y) * k * math.sin(a) ** .8) for a in np.linspace(.0, math.pi, n + 1)]; prof = lambda y: min(1, (y0 - y) / .42 + .05) if y > y0 - .4 else min(1, .42 + (y - y1) / 1.1) if y < y1 + .64 else 1
    for i, y in enumerate(bars):
        if slide and slide[0] > y > slide[1]: continue
        P = hoop(y); b.tube(P, .018, 'zerok' if False else 'wildb', 4, caps=False, M=M)
        if i + 1 < len(bars) and not gone:
            y2 = bars[i + 1]; m = (y + y2) / 2
            if slide and slide[0] > m > slide[1]: continue
            Q = hoop(y2); [g.add([P[k], P[k + 1], Q[k + 1], Q[k]], [(0, 1, 2, 3)], [[(0, 0), (.2, 0), (.2, .4), (0, .4)]], 'glass', False, M) for k in range(n)]; [b.tube([P[k], Q[k]], .012, 'wildb', 4, caps=False, M=M) for k in (0, 2, 4, 6, 8)]
    if slide:  # the hood, pushed back
        L = slide[0] - slide[1]; o = -L * .92; K_ = [slide[0] + o, (slide[0] + slide[1]) / 2 + o, slide[1] + o]; H_ = [[(x * 1.06, yy, zz + .03) for (x, _, zz), yy in zip(hoop(slide[1] + .2), [y] * (n + 1))] for y in K_]; [b.tube(P, .02, 'wildb', 4, caps=False, M=M) for P in H_]; [g.add([P[k], P[k + 1], Q[k + 1], Q[k]], [(0, 1, 2, 3)], [[(0, 0), (.2, 0), (.2, .4), (0, .4)]], 'glass', False, M) for P, Q in zip(H_, H_[1:]) for k in range(n)]; [b.tube([H_[0][k], H_[-1][k]], .013, 'wildb', 4, caps=False, M=M) for k in (0, 2, 6, 8)]
    ym = (y0 + y1) / 2; c = M @ V((0, ym, hoop(ym)[n // 2][2])); bx = [mbox(M, (0, ym, hoop(ym)[n // 2][2] - h * .5), (w * .8, (y0 - y1) / 2, h * .4))]; s.put(b, id, 'fixed', 'tin', bx, ghost=True); g.f and s.put(g, id + 'g', 'window', 'tin', bx, ghost=True)
def cockpit(b, S, y0, y1, w, M=None):
    """Open tub with seat, stick and dials; the skin above it has to be cut by covering it with this dark well."""
    zt = lambda y: between(S, y)[1] + between(S, y)[3] * .9; ym = (y0 + y1) / 2; z = zt(ym); P = [(-w, y0, zt(y0) + .035), (w, y0, zt(y0) + .035), (w, y1, zt(y1) + .035), (-w, y1, zt(y1) + .035)]; b.add(P, [(3, 2, 1, 0), (0, 1, 2, 3)], [[(0, 0)] * 4] * 2, 'dark', False, M); b.box((0, y1 + .34, z + .12), (w * 1.1, .09, .62), 'primer', (-10, 0, 0), ch=.02, M=M); b.box((0, y1 + .30, z + .5), (.3, .1, .24), 'leather', (-10, 0, 0), ch=.03, M=M); b.box((0, y0 - .06, z + .12), (w * 1.75, .05, .3), 'dark', M=M); sk(b, 'dash', (0, y0 - .0905, z + .13), w * 1.6, w * .53, (M or I4)); b.tube([(0, ym + .12, z), (0, ym + .06, z + .26)], .016, 'iron', 5, M=M)
def prop(b, y, r, M=None, blades=3, turn=10, hub=.14, bent=(0, 0, 0), mat='zerok', spin=None, z=0):
    A_ = (M or I4) @ T(0, y, z)
    for k in range(blades):
        B = A_ @ T(ry=turn + k * 360 / blades); sec = []; bd = bent[k]
        for t, c, tw, th in ((.06, .10, 60, .08), (.2, .17, 50, .05), (.42, .25, 36, .034), (.7, .24, 25, .022), (.92, .17, 18, .014), (1, .05, 16, .008)):
            z_ = r * t; yb = -bd * max(0, t - .3) ** 1.6 * r; z_ -= abs(bd) * max(0, t - .45) ** 2 * r * .8; a = rad(tw); sec.append([(c * u * math.cos(a) - w_ * th * math.sin(a), yb + c * u * math.sin(a) + w_ * th * math.cos(a), z_) for u, w_ in ((-.5, 0), (0, .5), (.5, 0), (0, -.5))])
        b.loft(sec[:-1], mat, True, True, B); b.loft(sec[-2:], 'yellow2' if False else 'primer', True, False, B)
    if spin: b.lathe([(spin, -.08), (spin * .98, .1), (spin * .7, .3), (spin * .3, .42), (0, .45)], 'alu', 14, M=A_ @ T(rx=-90))
    else: b.lathe([(hub, -.1), (hub, .1), (hub * .6, .16), (hub * .6, .3), (0, .32)], 'iron', 10, M=A_ @ T(rx=-90))
def radial(b, y, r, M=None, n=9, z=0):
    """Engine behind the propeller: a ring of cylinders."""
    A_ = (M or I4) @ T(0, y, z); b.lathe([(r * .98, -.12), (r * .98, -.10), (0, -.10)], 'dark', 16, M=A_ @ T(rx=-90)); b.lathe([(r * .42, -.1), (r * .42, .1), (r * .25, .2), (r * .1, .26), (0, .26)], 'olive', 12, M=A_ @ T(rx=-90))
    for k in range(n): a = 2 * math.pi * k / n; B = A_ @ T(ry=math.degrees(a)); b.tube([(0, 0, r * .36), (0, 0, r * .84)], r * .15, 'iron', 7, M=B); b.box((0, .02, r * .86), (r * .2, .1, r * .09), 'steel', M=B); b.tube([(r * .07, .12, r * .34), (r * .07, .09, r * .84)], .012, 'steel', 4, caps=False, M=B)
def wheel(b, c, r, w, M=None, rz=0, hub='alu'):
    A_ = (M or I4) @ T(*c, rz=rz) @ T(ry=90); b.lathe([(r * .56, -w * .42), (r * .82, -w * .5), (r * .97, -w * .3), (r, 0), (r * .97, w * .3), (r * .82, w * .5), (r * .56, w * .42)], 'leather', 16, M=A_); [b.lathe([(r * .57, sg * w * .42), (r * .5, sg * w * .3), (r * .16, sg * w * .34), (0, sg * w * .38)][::1 if sg < 0 else 1], hub, 14, M=A_ if sg > 0 else A_ @ T(rx=180) @ Matrix.Diagonal((1, 1, -1, 1)) if False else A_) for sg in (1,)]; b.lathe([(r * .57, -w * .42), (0, -w * .38)][::-1], hub, 14, M=A_)
def onwing(P, side, x, y):
    """Height of the top of a wing at a place, from the points wing() returned."""
    for A_, E_ in zip(P, P[1:]):
        if abs(A_[0][0]) <= abs(x) <= abs(E_[0][0]) or abs(E_[0][0]) <= abs(x) <= abs(A_[0][0]):
            t = (abs(x) - abs(A_[0][0])) / (abs(E_[0][0]) - abs(A_[0][0]) + 1e-9); h = []
            for r in (A_, E_): up = r[:6]; h.append(float(np.interp(-y, [-p[1] for p in up], [p[2] for p in up])))
            return h[0] + (h[1] - h[0]) * t
    return P[0][0][2]
def mark(b, P, side, x, y, r, k, M=None, under=False, rz=0): z = lambda u, v: onwing(P, side, x + (u * math.cos(rad(rz)) - v * math.sin(rad(rz))), y + (u * math.sin(rad(rz)) + v * math.cos(rad(rz)))) + .012; disc(b, k, r, (M or I4) @ T(x, y, 0, rz=rz), 20, dome=z)
def sidemark(b, S, y, z, r, k, M=None):
    """Round mark on both sides of the fuselage, bent round it."""
    for sg in (-1, 1):
        def off(u, v, sg=sg): s_ = between(S, y + u * -sg if sg > 0 else y + u); zz = z + v - s_[1]; h = s_[3] if zz > 0 else s_[4]; return s_[2] * math.sqrt(max(0, 1 - min(1, (zz / h)) ** 2)) + .012
        A_ = Matrix(((0, 0, sg, 0), (-sg if False else (1 if sg < 0 else -1), 0, 0, y), (0, 1, 0, z), (0, 0, 0, 1))); A_ = Matrix(((0, 0, sg, 0), (sg, 0, 0, y), (0, 1, 0, z), (0, 0, 0, 1))); disc(b, k, r, (M or I4) @ A_, 20, dome=lambda u, v, sg=sg: off(u if sg < 0 else -u, v))
# ------------------------------------------------------------------ Wildcat
F4 = [(3.0, 0, .47, .47, .47), (2.93, 0, .58, .58, .58), (2.7, 0, .655, .655, .655), (2.0, 0, .68, .68, .68), (1.82, 0, .69, .70, .70), (1.2, -.03, .66, .74, .80), (.5, -.04, .63, .80, .84), (-.5, -.02, .57, .84, .78), (-1.4, .04, .47, .72, .64), (-2.4, .12, .34, .50, .46), (-3.4, .19, .21, .31, .30), (-4.3, .26, .10, .17, .16), (-4.75, .30, .04, .08, .08)]
def f4f(s, id, M, gear=True, bent=(0, 0, 0), wings=(1.0, 1.0), hood=(.62, -.38), tail=True, turn=15, mark_='star', bump=0):
    b = MB(); T_, B_ = 'wildb', 'wildg'; m = 20; fuselage(b, F4, T_, B_, M, m, -.42, (False, True)); b.add([p for r_ in (ring(F4[0], m), ring((2.98, 0, .43, .43, .43), m), ring((2.4, 0, .5, .5, .5), m)) for p in r_], [((j + 1) * m + i, j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m)[::-1] for j in range(2) for i in range(m)], [[(0, 0), (.1, 0), (.1, .1), (0, .1)]] * (2 * m), 'zerok', True, M)
    radial(b, 2.55, .5, M); prop(b, 3.05, 1.48, M, turn=turn, bent=bent); [b.tube([(sg * .69, 1.9 - .02, -.5 + .1 * k), (sg * .70, 1.6, -.52 + .1 * k)], .035, 'rust', 5, M=M) for sg in (-1, 1) for k in range(2)]; P = []; fr = lambda y: between(F4, y)
    for sd, to in ((1, wings[0]), (-1, wings[1])):
        p = wing(b, sd, 1.55, .10, .45, 5.79, 2.45, 1.52, (.15, .09), 5, .28, .06, T_, B_, M, to=to, torn=.5 if to < 1 else 0, seed=3 + sd, bend=bump if to == 1 else 0); P.append(p)
        if to > .72: mark(b, p, sd, sd * 4.1, .62, .56, mark_, M, rz=0)
        [b.tube([(sd * x, 1.52 - .28 * (x - .45) / 5.3, .10 + (x - .45) * math.tan(rad(5)) - .02), (sd * x, 1.86 - .28 * (x - .45) / 5.3, .10 + (x - .45) * math.tan(rad(5)) - .02)], .022, 'dark', 5, M=M) for x in (2.2, 2.5, 3.0) if x < .45 + 5.3 * to]
    sidemark(b, F4, -1.85, .12, .36, mark_, M)
    if tail: fin(b, 0, [(-3.15, .48), (-3.62, 1.32), (-3.86, 1.48), (-4.42, 1.50), (-4.80, 1.36), (-5.02, .9), (-4.98, .42), (-4.7, .16), (-4.2, .2)], .11, T_, M); [fin(b, .52, [(-3.35, sd * .12), (-3.55, sd * 1.7), (-3.75, sd * 2.02), (-4.35, sd * 2.06), (-4.72, sd * 1.85), (-4.72, sd * .3), (-4.6, sd * .1)][::1 if sd > 0 else -1], .09, T_, M, True) for sd in (-1, 1)]
    cockpit(b, F4, .52, -.5, .36, M)
    if gear:
        for sd in (-1, 1): c = (sd * .98, 1.35, -1.52); wheel(b, c, .33, .2, M); b.tube([(sd * .52, 1.3, -.55), (sd * .84, 1.35, -1.5)], .045, 'steel', 7, M=M); b.tube([(sd * .5, .7, -.7), (sd * .82, 1.3, -1.46)], .03, 'steel', 6, M=M); b.tube([(sd * .3, 1.3, -.8), (sd * .8, 1.35, -1.2)], .028, 'steel', 6, M=M)
        wheel(b, (0, -4.05, -.22), .11, .08, M); b.tube([(0, -3.95, .02), (0, -4.05, -.2)], .03, 'steel', 6, M=M)
    b.tube([(0, .72, between(F4, .72)[3] - .1), (0, .9, between(F4, .8)[3] + .5), (0, .93, 1.62)], [.03, .022, .008], T_, 5, M=M); wire(b, (M @ V((0, .93, 1.58)))[:], (M @ V((0, -4.0, 1.46)))[:], .05, .005, 5)
    bx = [mbox(M, (0, 2.2, 0), (.6, .85, .6)), mbox(M, (0, .4, 0), (.58, 1.0, .72)), mbox(M, (0, -1.6, .08), (.38, 1.05, .52)), mbox(M, (0, -3.7, .2), (.16, 1.05, .26))] + [mbox(M @ T(sd * .45, 0, .1, ry=-5 * sd), (sd * 5.3 * to / 2, .52, 0), (5.3 * to / 2, .98, .09)) for sd, to in ((1, wings[0]), (-1, wings[1]))]
    if tail: bx += [mbox(M, (0, -4.3, .9), (.04, .6, .55)), mbox(M, (0, -4.1, .52), (1.95, .58, .05))]
    s.put(b, id, 'fixed', 'tin', bx); canopy(s, id + 'c', F4, 1.0, -.95, .38, .50, (.98, .62, .12, -.38, -.62), M, hood); return P
def wildcat():
    """Parked on its own wheels, nose up, hood open."""
    s = Set('wildcat'); s.sky = .9; f4f(s, 'kone', T(0, .3, 1.41) @ T(rx=15.7), hood=(.62, -.38)); return s
def wildcat_b():
    """Came down without wheels: belly in the ground, propeller bent, one wing torn off."""
    s = Set('wildcat_b'); s.sky = .9; M = T(0, 0, .62) @ T(rx=-3, ry=-7, rz=0); f4f(s, 'kone', M, gear=False, bent=(.55, .15, -.4), wings=(1.0, .52), turn=48, bump=-1.1); b = MB(); N = T(-4.9, -3.4, .16) @ T(rz=64, ry=6, rx=8); p = wing(b, -1, 1.55, .10, .45, 5.79, 2.45, 1.52, (.15, .09), 5, .28, .06, 'wildb', 'wildg', N @ T(4.4, -.6, -.32), to=1.0, frm=.55, torn=.5, seed=9); mark(b, p, -1, -4.1, .62, .56, 'star', N @ T(4.4, -.6, -.32)); s.put(b, 'tip', 'fixed', 'tin', [mbox(N, (-.15, -.0, .05), (1.2, .9, .12))]); soilheap(s, 'soil', 0, 3.1, 1.6, 1.0, .34, 5); return s
def soilheap(s, id, x, y, w, d, h, seed): b = MB(); q = seed; grid(b, x - w, x + w, y - d, y + d, lambda X, Y: -.12 + max(0, 1 - ((X - x) / w) ** 2) * max(0, 1 - ((Y - y) / d) ** 2) * (h + .12) * (1 + .5 * nz(X * 2.4 + q, Y * 2.4)), 'earth', 12, 9); s.put(b, id, 'fixed', 'dirt', [box(x, y, h * .2, w * .5, d * .5, h * .3)])
# ------------------------------------------------------------------ Zero
A6 = [(3.18, 0, .40, .40, .40), (3.12, 0, .50, .50, .50), (2.9, 0, .56, .56, .56), (2.2, 0, .585, .585, .585), (2.05, 0, .58, .59, .58), (1.4, 0, .55, .62, .60), (.6, .0, .52, .66, .60), (-.6, .03, .46, .62, .55), (-1.8, .08, .36, .48, .44), (-3.0, .14, .24, .31, .31), (-4.2, .19, .13, .18, .18), (-5.1, .22, .05, .07, .07), (-5.45, .23, .012, .02, .02)]
def a6m(s, id, M, cut=None, bent=(0, 0, 0), wings=(1.0, 1.0), tail=True, turn=0, top='zerog', nose=True, bend=0, hood=None):
    """cut: how much of the fuselage is there, from y to y."""
    b = MB(); T_, B_ = top, 'zerog'; m = 18; y0, y1 = cut or (9, -9); S = [x for x in A6 if y0 >= x[0] >= y1]; cow = [x for x in S if x[0] >= 2.2]; rest = [x for x in S if x[0] <= 2.2]
    if y1 > -9: rest.append(between(A6, y1))
    if y0 < 9: rest.insert(0, between(A6, y0))
    if nose and cow: fuselage(b, cow, 'zerok', 'zerok', M, m, -.3, (False, False)); b.add([p for r_ in (ring(A6[0], m), ring((3.15, 0, .36, .36, .36), m), ring((2.6, 0, .42, .42, .42), m)) for p in r_], [((j + 1) * m + i, (j + 1) * m + (i + 1) % m, j * m + (i + 1) % m, j * m + i) for j in range(2) for i in range(m)], [[(0, 0), (.1, 0), (.1, .1), (0, .1)]] * (2 * m), 'zerok', True, M); radial(b, 2.7, .42, M); prop(b, 3.2, 1.45, M, turn=turn, bent=bent, mat='alu', spin=.17); b.box((0, 2.5, -.6), (.42, .9, .16), 'zerok', ch=.05, M=M)
    fuselage(b, rest, T_, B_, M, m, -.35, (False, y1 < -9), torn=(.35 if y0 < 9 else None, .4 if y1 > -9 else None), wave=.05 if top != 'zerog' else 0); bx = []; c = lambda a, e, w, h, z=0: bx.append(mbox(M, (0, (a + e) / 2, z), (w, abs(a - e) / 2, h)))
    if y0 > 3: c(3.1, 1.5, .5, .5); c(1.5, max(-1.2, y1), .46, .54)
    if y1 < -3: c(min(-1.2, y0), -3, .3, .38, .08); c(-3, -5.2, .12, .16, .2)
    for sd, to in ((1, wings[0]), (-1, wings[1])):
        if not to: continue
        p = wing(b, sd, 1.75, -.36, .40, 6.0, 2.5, 1.35, (.14, .09), 5.7, .42, .20, T_, B_, M, to=to, torn=.55 if to < 1 else 0, seed=13 + sd, bend=bend); (to > .8) and mark(b, p, sd, sd * 4.1, .62, .60, 'red', M); bx.append(mbox(M @ T(sd * .4, 0, -.36, ry=-5.7 * sd), (sd * 5.6 * to / 2, .6, 0), (5.6 * to / 2, .95, .09)))
        (to > .5) and b.tube([(sd * 2.3, 1.5, -.18), (sd * 2.3, 1.95, -.18)], .03, 'dark', 6, M=M)
    if y0 > -2 > y1: sidemark(b, A6, -2.35, .12, .30, 'red', M)
    if tail and y1 < -5: fin(b, 0, [(-3.75, .34), (-4.3, .92), (-4.62, 1.32), (-4.9, 1.44), (-5.2, 1.36), (-5.45, .95), (-5.48, .5), (-5.3, .2)], .09, T_, M); [fin(b, .27, [(-3.95, sd * .1), (-4.25, sd * 1.3), (-4.5, sd * 2.0), (-4.75, sd * 2.2), (-5.0, sd * 2.0), (-5.15, sd * 1.2), (-5.12, sd * .12)][::1 if sd > 0 else -1], .08, T_, M, True) for sd in (-1, 1)]; bx += [mbox(M, (0, -4.9, .8), (.04, .4, .5)), mbox(M, (0, -4.6, .27), (1.9, .42, .05))]
    if y0 > 1: cockpit(b, A6, .5, -.45, .34, M)
    s.put(b, id, 'fixed', 'tin', bx)
    if y0 > 1: canopy(s, id + 'c', A6, .95, -1.75, .35, .46, (.93, .55, .1, -.42, -.8, -1.2, -1.6), M, hood)
def zero_b():
    """Shot down: the nose has ploughed into the ground, one wing is torn off, the tail lies broken behind it."""
    s = Set('zero_b'); s.sky = .9; M = T(0, .6, .74) @ T(rx=-9, ry=9); a6m(s, 'nokka', M, cut=(9, -2.0), bent=(.6, -.35, .5), wings=(1.0, .34), turn=30, bend=-.5, hood=(.55, -.42)); N = T(.7, -1.1, .32) @ T(rz=-24, ry=-22, rx=5); a6m(s, 'pyrsto', N, cut=(-2.2, -9), wings=(0, 0), nose=False)
    b = MB(); K_ = T(-5.0, -1.6, .10) @ T(rz=-58, rx=4); Q = K_ @ T(4.2, -.7, .02) @ T(ry=-5.7); p = wing(b, -1, 1.75, -.0, .40, 6.0, 2.5, 1.35, (.14, .09), 5.7, .42, .20, 'zerog', 'zerog', Q, to=1.0, frm=.38, torn=.5, seed=21); mark(b, p, -1, -4.1, .62, .60, 'red', Q); s.put(b, 'siipi', 'fixed', 'tin', [mbox(Q, (-4.0, .5, .38), (1.7, .85, .1))]); soilheap(s, 'soil', 0, 3.6, 1.7, 1.2, .5, 8); q = random.Random(3); b = MB()
    for _ in range(9): a = q.uniform(0, 6.28); r = q.uniform(2.5, 5); x, y = math.cos(a) * r - 1, math.sin(a) * r - .8; w = q.uniform(.2, .55); b.box((x, y, .04), (w, w * .6, .012), 'zerog', (q.uniform(-14, 14), q.uniform(-14, 14), q.uniform(0, 180)), M=None)
    s.put(b, 'bits', 'fixed', 'tin', [box(0, 0, .02, .1, .1, .01)], ghost=True); return s
MAKERS = [wildcat, wildcat_b, zero_b]
if __name__ == '__main__': main('koneet', MAKERS)
