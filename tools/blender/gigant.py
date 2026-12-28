"""The fallen giant of the big desert map: a cargo plane with six engines on its belly in the salt, broken behind the wing, with its tail, engines and load lying about; heaps of raked salt and walls of drums filled with sand. x = where it was flying, y = to its left. Run: FF_SUMMER=1 "$BLENDER" -b --factory-startup -P tools/blender/gigant.py -- ; faces.py -- gigant_s ; python tools/blender/apart.py gigant_s"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from myrsky import *
from wadileiri import case, pillowbag, flimsy
from army import barrel
TOP, LOW, IN = 'gobo', 'gobov', 'kangasi'
W, F, H = 1.72, .30, 4.12  # half the width of the hold, its floor, the top of its walls
def ragged(b, P, mat, back, q, k=0):
    """Four-cornered cloth (counter-clockwise from outside) with a big torn hole and rags."""
    f = lambda u, v: tuple(V(P[0]).lerp(V(P[1]), u).lerp(V(P[3]).lerp(V(P[2]), u), v)); n = 14; L = math.dist(P[0], P[1]); Z = math.dist(P[0], P[3]); E, O = [], []
    for i in range(n): a = 2 * math.pi * i / n; c, s_ = math.cos(a), math.sin(a); m = 1 / max(abs(c), abs(s_)); O.append((.5 + .5 * c * m, .5 + .5 * s_ * m)); r = q.uniform(.24, .40); E.append((.5 + r * c, .5 + r * s_))
    for i in range(n):
        j = (i + 1) % n; g = [O[i], O[j], E[j], E[i]]; v = [f(*p) for p in g]; U = [(p[0] * L, p[1] * Z) for p in g]; b.add(v, [(0, 1, 2, 3)], [U], mat, False); b.add(v, [(3, 2, 1, 0)], [U[::-1]], back, False)
    nrm = (V(P[1]) - V(P[0])).cross(V(P[3]) - V(P[0])).normalized()
    for i in range(1, n // 2, 2): a, c = f(*E[i]), f(*E[i + 1]); t = q.uniform(.25, .6); d = V(((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, (a[2] + c[2]) / 2 - t)) + nrm * q.uniform(-.12, .18); b.add([a, c, tuple(d)], [(0, 1, 2), (2, 1, 0)], [[(0, 0), (.3, 0), (.15, .4)], [(.15, .4), (.3, 0), (0, 0)]], mat, False)
def sheet(s, id, P, q, mat=TOP, back=IN, hp=16, th=.05, kind='panel'):
    """Cloth over the frame: stops nobody's bullet, but one does not see through it."""
    b = MB(); L, Z = math.dist(P[0], P[1]), math.dist(P[0], P[3]); quad(b, P, mat, None, [(0, 0), (L, 0), (L, Z), (0, Z)], 1.4); quad(b, P[::-1], back, None, [(0, Z), (L, Z), (L, 0), (0, 0)], 1.4); h = MB(); ragged(h, P, mat, back, q)
    c = [sum(p[k] for p in P) / 4 for k in range(3)]; lo, hi = [min(p[k] for p in P) for k in range(3)], [max(p[k] for p in P) for k in range(3)]; bx = [box(*c, *[max(th, (hi[k] - lo[k]) / 2) for k in range(3)])]; s.put(b, id, kind, 'canvas', bx, 'ok', hp=hp); s.put(h, id, kind, 'canvas', bx, 'hurt')
def foil_(c, t):
    """Thick wing: (from the front edge backwards, height), upper side first; the lower side is almost flat."""
    X = (0, .03, .10, .24, .42, .64, .84, 1.0); hu = lambda x: 5 * (.2969 * math.sqrt(x) - .126 * x - .3516 * x * x + .2843 * x ** 3 - .1036 * x ** 4); return [(-c * x, t * (.18 + .82 * hu(x) * 1.0)) if 0 < x < 1 else (-c * x, t * .16) for x in X], [(-c * x, t * (.16 - .30 * hu(x))) for x in X[1:-1]][::-1]
def slab(b, S, up=TOP, lo=LOW, torn=(0, 0), seed=0, bx=None):
    """Wing through stations (y, front edge x, chord, height of its middle line, thickness, twist up at the back). Gives the outlines back; bx collects boxes one can walk on."""
    q = random.Random(seed); P = []; m = 14
    for i, (y, xe, c, z, t) in enumerate(S):
        u, l = foil_(c, t); d = torn[0] if i == 0 else torn[1] if i == len(S) - 1 else 0; P.append([(xe + px, y + d * q.uniform(-1, .3) * (1 if i else -1), z + pz) for px, pz in u + l])
    m = len(P[0]); v = [p for r in P for p in r]; K = {up: ([], []), lo: ([], [])}; sg = 1 if S[-1][0] > S[0][0] else -1
    for i in range(len(P) - 1):
        for k in range(m): j = (k + 1) % m; g = (i * m + k, (i + 1) * m + k, (i + 1) * m + j, i * m + j); g = g if sg > 0 else g[::-1]; mt = up if k < 7 else lo; K[mt][0].append(g); K[mt][1].append([(v[h][0], v[h][1]) for h in g])
    [b.add(v, f, u, mt, True) for mt, (f, u) in K.items()]
    for r, fl in ((P[0], sg > 0), (P[-1], sg < 0)): g = tuple(range(m)); g = g if fl else g[::-1]; b.add(r, [g], [[(r[k][0], r[k][2]) for k in g]], 'dark', False)
    if bx is not None:
        for A_, E_ in zip(S, S[1:]):
            dy = E_[0] - A_[0]; L = math.hypot(dy, E_[3] - A_[3])
            for a, e in ((.02, .22), (.22, .66), (.66, .97)):
                def mid(s_): u, _ = foil_(s_[2], s_[4]); X = [-p[0] / s_[2] for p in u]; hh = [p[1] for p in u]; n = 5; return s_[1] - s_[2] * (a + e) / 2, sum(float(np.interp(a + (e - a) * k / n, X, hh)) for k in range(n + 1)) / (n + 1)
                (xa, ha), (xe_, he) = mid(A_), mid(E_); c = (A_[2] + E_[2]) / 2; M = T((xa + xe_) / 2, (A_[0] + E_[0]) / 2, (A_[3] + ha + E_[3] + he) / 2 - .13) @ T(rx=math.degrees(math.atan2(E_[3] + he - A_[3] - ha, dy) if dy > 0 else -math.atan2(E_[3] + he - A_[3] - ha, -dy))); bx.append(mbox(M, (0, 0, 0), (c * (e - a) / 2 + .01, L / 2 + .02, .13)))
    return P
def top_at(S, x, y):
    """Height of the wing's upper side."""
    for A_, E_ in zip(S, S[1:]):
        if min(A_[0], E_[0]) - 1e-6 <= y <= max(A_[0], E_[0]) + 1e-6:
            t = (y - A_[0]) / (E_[0] - A_[0]); o = []
            for s_ in (A_, E_): u, _ = foil_(s_[2], s_[4]); o.append((s_[1], s_[2], s_[3], [p[1] / s_[4] for p in u], s_[4]))
            xe, c, z, th = [o[0][k] + (o[1][k] - o[0][k]) * t for k in (0, 1, 2, 4)]; X = [-p[0] for p in foil_(1, 1)[0]]; return z + th * float(np.interp((xe - x) / c, X, o[0][3]))
    return 0
def ribs(b, S, y0, y1, step=.62, r=.012):
    """The ribs that show through the cloth of a wing."""
    y = y0
    while (y <= y1 if y1 > y0 else y >= y1): P = []; [P.append((x, y, top_at(S, x, y) + .004)) for x in np.linspace(-9, 6, 40) if any(min(a[0], e[0]) <= y <= max(a[0], e[0]) for a, e in zip(S, S[1:])) and inside(S, x, y)]; len(P) > 3 and b.tube(P, r, TOP, 4, caps=False); y += step if y1 > y0 else -step
def inside(S, x, y):
    for A_, E_ in zip(S, S[1:]):
        if min(A_[0], E_[0]) - 1e-6 <= y <= max(A_[0], E_[0]) + 1e-6: t = (y - A_[0]) / (E_[0] - A_[0]); xe = A_[1] + (E_[1] - A_[1]) * t; c = A_[2] + (E_[2] - A_[2]) * t; return xe - c * .97 < x < xe - c * .05
    return False
def engine(b, M, r=.66, L=2.0, turn=20, bent=(0, 0, 0), R=1.62, cone=True):
    """Radial engine in its cowling; its shaft along +x of M."""
    K = M @ T(rz=-90); S = [(.55, 0, r * .90, r * .90, r * .90), (.42, 0, r, r, r), (-.45, 0, r * 1.02, r * 1.02, r * 1.02), (-.60, 0, r * .84, r * .86, r * .86)] + ([(-L, .05, r * .42, r * .42, r * .36)] if cone else [(-.9, 0, r * .8, r * .8, r * .8)]); fuselage(b, S, TOP, TOP, K, 16, -.4, (False, True)); b.add([p for q in (ring(S[0], 16), ring((.30, 0, r * .78, r * .78, r * .78), 16)) for p in q], [(16 + i, i, (i + 1) % 16, 16 + (i + 1) % 16)[::-1] for i in range(16)], [[(0, 0), (.1, 0), (.1, .1), (0, .1)]] * 16, 'zerok', True, K); radial(b, .30, r * .78, K); prop(b, .80, R, K, turn=turn, bent=bent, mat='zerok')
    b.tube([(-.62, -.1, -r * .8), (-1.0, -.1, -r * 1.05), (-1.3, -.1, -r * 1.05)], .06, 'rust', 7, M=M)
def straight(b, f, c, r):
    """The army's plain straight cross, black with a pale edge. f(u, v, out) = place on the skin."""
    for (hw, m, o) in ((.30, 'linen', .012), (.17, 'dark', .020)):
        for t in (0, 1):
            for a, e in ((-1, 0), (0, 1)): P = [(-hw * r, a * r), (hw * r, a * r), (hw * r, e * r), (-hw * r, e * r)] if t else [(a * r, -hw * r), (e * r, -hw * r), (e * r, hw * r), (a * r, hw * r)]; v = [f(c[0] + u, c[1] + w, o + .002 * t) for u, w in P]; b.add(v, [(0, 1, 2, 3), (3, 2, 1, 0)], [[(0, 0), (.2, 0), (.2, .2), (0, .2)]] * 2, m, False)
LEFT = [(-1.76, 5.0, 8.7, 4.06, 1.05), (1.76, 5.0, 8.7, 4.06, 1.05), (5.4, 5.0, 8.4, 3.98, 1.0), (9.0, 4.9, 8.0, 3.72, .92), (13.0, 4.6, 7.2, 2.58, .82), (17.5, 4.15, 6.2, 1.24, .72), (22.0, 3.6, 5.0, -.02, .60), (25.2, 3.0, 3.6, -.55, .42)]
RIGHT = [(-1.76, 5.0, 8.7, 4.06, 1.05), (-5.4, 5.0, 8.4, 4.10, 1.0), (-9.0, 4.9, 8.0, 4.18, .92), (-11.6, 4.7, 7.5, 4.24, .86)]
def runko():
    """Front half: the hold one can run through, the wing over it (its left half hangs down to the ground: a ramp), four engines, the open nose."""
    s = Set('gigant'); s.sky = .8; q = random.Random(9); X = [-7.6, -5.6, -3.6, -1.6, .4, 2.4, 4.4, 6.4, 8.2]
    b = MB(); Y = lambda sg: sg * (W - .07)  # steel tubes
    for i, x in enumerate(X):
        [b.tube([(x, Y(sg), F - .1), (x, Y(sg), H)], .038, 'primer', 6, caps=False) for sg in (-1, 1)]; b.tube([(x, Y(-1), H - .06), (x, Y(1), H - .06)], .036, 'primer', 6, caps=False)
        if i + 1 < len(X):
            e = X[i + 1]; [(b.tube([(x, Y(sg), F if i % 2 else H), (e, Y(sg), H if i % 2 else F)], .028, 'primer', 5, caps=False), b.tube([(x, Y(sg), 2.2), (e, Y(sg), 2.2)], .024, 'primer', 5, caps=False), b.tube([(x, Y(sg), H - .03), (e, Y(sg), H - .03)], .034, 'primer', 5, caps=False)) for sg in (-1, 1)]; b.tube([(x, Y(1 if i % 2 else -1), H - .06), (e, Y(-1 if i % 2 else 1), H - .06)], .022, 'primer', 5, caps=False)
    s.put(b, 'putket', 'fixed', 'steel', [box(x, sg * (W - .07), H / 2, .05, .05, H / 2) for x in (X[0], X[-1]) for sg in (-1, 1)])
    b = MB()  # floor of the hold, ramp at the nose
    for k in range(9): y = -1.60 + k * .4; a = X[0] - q.uniform(-.1, .5); quad(b, [(a, y - .192, F), (8.2, y - .192, F), (8.2, y + .192, F), (a, y + .192, F)], 'planks', None, [(a, 0), (8.2, 0), (8.2, .38), (a, .38)], .8)
    b.box((.3, 0, F - .16), (15.8, 3.44, .26), LOW, ch=.04, grain=0); [b.box((x, 0, F + .012), (.08, 3.3, .03), 'primer', ch=0) for x in X[1:-1]]; s.put(b, 'lattia', 'fixed', 'wood', [box(.3, 0, F - .15, 7.9, W, .15)])
    for i, y in enumerate((-.86, .86)): b = MB(); M = T(9.62, y, F / 2 - .02, ry=math.degrees(math.atan2(F, 2.8))); b.box((0, 0, 0), (2.9, 1.46, .09), 'planks', ch=.01, grain=0, M=M); [b.box((u, 0, .055), (.06, 1.4, .03), 'primer', ch=0, M=M) for u in (-1.1, -.55, 0, .55, 1.1)]; s.put(b, f'ramppi{i}', 'fixed', 'wood', [mbox(M, (0, 0, 0), (1.45, .73, .045))])
    for i, (x, e) in enumerate(zip(X, X[1:])):  # the cloth on the sides; two places have been ripped open
        for sg in (-1, 1):
            if (i, sg) in ((2, 1), (4, -1)): continue
            P = [(x, sg * W, F - .22), (e, sg * W, F - .22), (e, sg * W, H), (x, sg * W, H)]; sheet(s, f'k{i}{int(sg > 0)}', P if sg < 0 else [P[1], P[0], P[3], P[2]], q)
    b = MB(); [ragged(b, P, TOP, IN, random.Random(k)) if False else None for k, P in ()]
    for i, sg in ((2, 1), (4, -1)):  # rags round the two holes
        x, e = X[i], X[i + 1]
        for k in range(7): u = x + (e - x) * (k + .5) / 7; d = q.uniform(.3, .9); v = [(u - .18, sg * W, H), (u + .18, sg * W, H), (u + q.uniform(-.1, .1), sg * (W + q.uniform(-.1, .12)), H - d)]; b.add(v, [(0, 1, 2), (2, 1, 0)], [[(0, 0), (.36, 0), (.18, d)], [(.18, d), (.36, 0), (0, 0)]], TOP, False)
    [b.add([(X[0], sg * W, F + k * .55), (X[0], sg * W, F + k * .55 + .5), (X[0] - q.uniform(.2, .8), sg * (W + q.uniform(-.1, .2)), F + k * .55 + q.uniform(.1, .5))], [(0, 1, 2), (2, 1, 0)], [[(0, 0), (.5, 0), (.25, .5)], [(.25, .5), (.5, 0), (0, 0)]], TOP, False) for sg in (-1, 1) for k in range(7)]; s.put(b, 'rievut', 'window', 'canvas', [box(-.5, 0, H - .5, 7, W, .1)], ghost=True, hp=20)
    bx = []; b = MB(); slab(b, LEFT, torn=(0, .3), seed=3, bx=bx); ribs(b, LEFT, 2.1, 24.2, .74); s.put(b, 'vasen', 'fixed', 'tin', bx)
    bx = []; b = MB(); slab(b, RIGHT, torn=(0, .7), seed=5, bx=bx); ribs(b, RIGHT, -2.1, -11.0, .74); [b.tube([(4.7 - 7.5 * u, -11.2, 4.5 + .1 * k), (4.7 - 7.5 * u + q.uniform(-.2, .2), -12.0 - q.uniform(.2, .7), 4.3 + q.uniform(-.3, .2))], .03, 'primer', 5) for k, u in enumerate((.12, .22, .4, .55, .7))]; s.put(b, 'oikea', 'fixed', 'tin', bx)
    b = MB(); straight(b, lambda u, w, o: (1.2 + w, 15.2 + u, top_at(LEFT, 1.2 + w, 15.2 + u) + o), (0, 0), 1.35); s.put(b, 'risti', 'window', 'canvas', [box(1.2, 15.2, 2.0, .1, .1, .1)], ghost=True, hp=900); b = MB(); straight(b, lambda u, w, o: (-4.6 + u, -(W + .012 + o), 2.25 + w), (0, 0), .86); s.put(b, 'k10', 'panel', 'canvas', (), 'ok')
    for k, (y, tn, bn) in enumerate(((4.9, 15, (0, 0, .7)), (8.4, 50, (.4, 0, 0)), (-4.9, -20, (0, 0, 0)), (-8.4, 35, (0, .5, 0)))): b = MB(); S_ = LEFT if y > 0 else RIGHT; z = float(np.interp(abs(y), [abs(p[0]) for p in S_[1:]] if y > 0 else [abs(p[0]) for p in S_], [p[3] for p in S_[1:]] if y > 0 else [p[3] for p in S_])) + .28; engine(b, T(6.3, y, z), turn=tn, bent=bn); s.put(b, f'moottori{k}', 'fixed', 'steel', [box(6.1, y, z, .9, .62, .62)])
    b = MB()  # where the cockpit sits on the front edge, over the doors
    L = [[(x, y, z) for y, z in ((-w, 4.02), (w, 4.02), (w, h - .30), (w * .72, h), (-w * .72, h), (-w, h - .30))] for x, w, h in ((8.35, .9, 4.75), (7.9, 1.25, 5.1), (6.9, 1.45, 5.62), (5.4, 1.5, 5.72), (3.4, 1.3, 5.45), (1.6, .8, 5.05))]
    for A_, E_ in zip(L, L[1:]): [quad(b, [E_[k], A_[k], A_[(k + 1) % 6], E_[(k + 1) % 6]][::-1], TOP, None, None, 1.2) for k in range(6)]
    quad(b, L[0][:1] + L[0][1:2] + L[0][2:3] + L[0][5:], TOP, None, None, 1.2); quad(b, [L[0][5], L[0][2], L[0][3], L[0][4]], TOP, None, None, 1.2)
    for y0, y1 in ((-.98, -.36), (-.31, .31), (.36, .98)): quad(b, [(7.86, y0 * 1.02, 5.13), (7.86, y1 * 1.02, 5.13), (7.0, y1 * 1.05, 5.60), (7.0, y0 * 1.05, 5.60)], 'dark', None, None, 9)
    for sg in (-1, 1): P = [(7.7, sg * 1.31, 4.72), (6.0, sg * 1.52, 4.86), (6.0, sg * 1.52, 5.32), (7.1, sg * 1.45, 5.26)]; quad(b, P if sg > 0 else P[::-1], 'dark', None, None, 9)
    s.put(b, 'ohjaamo', 'fixed', 'tin', [box(6.6, 0, 4.75, 1.6, 1.35, .72), box(3.6, 0, 4.7, 1.6, 1.0, .55)])
    # nose: the left half of the door swung wide open, over it the round edge of the frame
    b = MB(); [b.tube([(8.2, sg * (W - .02), F), (8.2, sg * (W - .02), H - .4), (8.2, sg * (W - .4), H)], .06, 'primer', 7) for sg in (-1, 1)]; b.tube([(8.2, -W + .4, H), (8.2, W - .4, H)], .06, 'primer', 7); s.put(b, 'kehys', 'fixed', 'steel', [box(8.2, 0, H, .06, W, .06)])
    nose(s, 'ovi', T(8.2, W, 0) @ T(rz=118)); nose(s, 'ovi2', T(11.4, -5.4, 1.56) @ T(rz=24) @ T(rx=86))  # the other half has been torn off and lies in front
    # wheels in their long fairings, pressed into the ground
    for sg in (-1, 1):
        b = MB(); Pr = [(5.2, .0), (4.9, .62), (3.8, .92), (.0, .95), (-3.2, .88), (-4.4, .5), (-4.7, .0)]; rg = [[(x, sg * (W + .02), 0) if k == 0 else (x, sg * (W + .02 + d), z) for k, (d, z) in enumerate(((0, -.2), (.62 * min(1, z1 + .2), -.2), (.66 * min(1, z1 + .2), z1 * .6), (.4, z1), (0, z1 + .06)))] for x, z1 in Pr]; rg = [[(x, y, z) for x, y, z in r] for r in rg]; b.loft([r if sg < 0 else r[::-1] for r in rg], TOP, True, True); [wheel(b, (0, 0, 0), .52, .34, T(x, sg * (W + .42), .22, rz=90) @ T(0, 0, 0)) for x in (4.0, 2.4, .8, -.8, -2.4)]; s.put(b, f'teli{int(sg > 0)}', 'fixed', 'tin', [box(.25, sg * (W + .36), .4, 4.6, .36, .52)])
    # what is left of the load
    b = MB(); [case(b, T(x, y, z, rz=a), w, d, h, 'lumber', k) for k, (x, y, z, a, w, d, h) in enumerate(((-.7, 1.05, F, 4, 1.25, .95, .86), (.5, 1.1, F, -6, .92, .8, .72), (-.6, 1.05, F + .86, 14, .8, .66, .5)))]; s.put(b, 'lasti0', 'panel', 'wood', [box(-.7, 1.05, F + .43, .63, .48, .43), box(.5, 1.1, F + .36, .46, .4, .36), box(-.6, 1.05, F + 1.11, .4, .33, .25)], hp=140)
    b = MB(); [case(b, T(x, y, z, rz=a), w, d, h, 'itkasa', k) for k, (x, y, z, a, w, d, h) in enumerate(((3.6, -1.08, F, -5, 1.1, .9, .8), (4.8, -1.1, F, 8, .9, .8, .62)))]; [pillowbag(b, 3.55 + dx, -1.05 + dy, F + .8, a, q) for dx, dy, a in ((-.2, .1, 20), (.25, -.1, -15))]; s.put(b, 'lasti1', 'panel', 'wood', [box(3.6, -1.08, F + .45, .55, .45, .5), box(4.8, -1.1, F + .31, .45, .4, .31)], hp=140)
    b = MB(); [(flimsy(b, -5.2 + .27 * i, -1.3 + (i % 2) * .05, F, q.uniform(-6, 6)), flimsy(b, -5.05 + .27 * i, -.95, F, q.uniform(-6, 6), mat='flimsyr' if i == 1 else 'flimsy')) for i in range(4)]; s.put(b, 'kannut', 'panel', 'tin', [box(-4.75, -1.13, F + .18, .56, .3, .18)], hp=40)
    s.mark('door', 11.5, 0, 0); return s
def nose(s, id, M, hp=60):
    """Half of the round nose: a shell of cloth over hoops. It hangs on the edge x = 0, y = 0 of M and closes along -y."""
    b = MB(); n, m = 6, 7; hoops = []
    for i in range(n + 1):
        a = math.pi / 2 * i / n; x = 2.5 * math.sin(a) * .98; r = []
        for k in range(m + 1): t = k / m; z = F - .15 + (H - F + .1) * t; w = 1 - .30 * abs(2 * t - 1) ** 3 if True else 1; r.append((x * (1 - .34 * abs(2 * t - 1) ** 2.4), -W * (1 - math.cos(a)) , z))
        hoops.append(r)
    v = [p for r in hoops for p in r]; f = [(i * (m + 1) + k, (i + 1) * (m + 1) + k, (i + 1) * (m + 1) + k + 1, i * (m + 1) + k + 1) for i in range(n) for k in range(m)]; U = lambda f: [[(v[h][0] - v[h][1], v[h][2]) for h in g] for g in f]; b.add(v, [g[::-1] for g in f], U([g[::-1] for g in f]), TOP, True, M); w = [(x * .97, y * .97 - .03, z) for x, y, z in v]; b.add(w, f, U(f), IN, True, M); [b.tube([(x * .955, y * .955 - .04, z) for x, y, z in r], .03, 'primer', 5, M=M) for r in hoops[::2]]; [b.tube([(r[k][0] * .955, r[k][1] * .955 - .04, r[k][2]) for r in hoops], .024, 'primer', 5, M=M) for k in (0, 3, 7)]
    s.put(b, id, 'fixed', 'canvas', [mbox(M @ T((hoops[i][3][0] + hoops[i + 2][3][0]) / 2, (hoops[i][3][1] + hoops[i + 2][3][1]) / 2, 0, rz=math.degrees(math.atan2(hoops[i + 2][3][1] - hoops[i][3][1], hoops[i + 2][3][0] - hoops[i][3][0]))), (0, 0, H / 2 + .1), (math.dist(hoops[i][3], hoops[i + 2][3]) / 2, .05, H / 2 - .1)) for i in (0, 2, 4)])
def pera():
    """Tail: it has rolled a little to one side; one can walk in where it broke and out through the ripped side. The tall fin can be seen from afar."""
    s = Set('gigant_b'); s.sky = .8; q = random.Random(21); S = [(0, 1.72, .22, 4.0), (-2.2, 1.62, .24, 3.9), (-4.4, 1.42, .34, 3.72), (-6.6, 1.16, .62, 3.56), (-8.8, .86, 1.10, 3.42), (-11.0, .55, 1.62, 3.30), (-12.6, .30, 2.0, 3.15)]; M = T(0, 0, 0)
    c = lambda k: [(S[k][0], -S[k][1], S[k][2]), (S[k][0], S[k][1], S[k][2]), (S[k][0], S[k][1], S[k][3]), (S[k][0], -S[k][1], S[k][3])]; b = MB()
    for k in range(len(S)): P = c(k); P = [(x, y * .96, z + (.04 if z < 2 else -.05)) for x, y, z in P]; b.tube(P + [P[0]], .034 if k < 5 else .024, 'primer', 5, caps=False); k + 1 < len(S) and [b.tube([P[a], tuple(np.array(c(k + 1)[e]) * (1, .96, 1))], .026, 'primer', 5, caps=False) for a, e in ((0, 3), (1, 2), (2, 2), (3, 3))]
    s.put(b, 'putket', 'fixed', 'steel', [box(S[k][0], sg * S[k][1] * .96, 2, .04, .04, 1.8) for k in (0, 1) for sg in (-1, 1)])
    for k in range(len(S) - 1):
        A_, E_ = c(k), c(k + 1)
        for nm, P in (('a', [A_[0], E_[0], E_[3], A_[3]][::-1]), ('b', [A_[1], E_[1], E_[2], A_[2]])):
            if (k, nm) == (1, 'b'): continue
            if k < 3: sheet(s, f'{nm}{k}', [P[1], P[0], P[3], P[2]] if nm == 'b' else [P[1], P[0], P[3], P[2]], q)
            else: b = MB(); quad(b, [P[1], P[0], P[3], P[2]], TOP, None, None, 1.4); z = (A_[0][2] + A_[2][2]) / 2; y = (abs(A_[0][1]) + abs(E_[0][1])) / 2 * (1 if nm == 'b' else -1); s.put(b, f'{nm}{k}', 'fixed', 'canvas', [box((A_[0][0] + E_[0][0]) / 2, y, z, 1.1, .08, (A_[2][2] - A_[0][2]) / 2)])
        b = MB(); quad(b, [A_[3], A_[2], E_[2], E_[3]][::-1] if False else [E_[3], E_[2], A_[2], A_[3]][::-1], TOP, None, None, 1.4); quad(b, [E_[3], E_[2], A_[2], A_[3]], IN, None, None, 1.4); s.put(b, f'katto{k}', 'fixed', 'canvas', [box((A_[0][0] + E_[0][0]) / 2, 0, (A_[2][2] + E_[2][2]) / 2, (A_[0][0] - E_[0][0]) / 2, (A_[1][1] + E_[1][1]) / 2, .05)])
        b = MB(); quad(b, [A_[0], A_[1], E_[1], E_[0]], 'planks' if k < 3 else IN, None, None, 1.2); quad(b, [E_[0], E_[1], A_[1], A_[0]], LOW, None, None, 1.4); s.put(b, f'pohja{k}', 'fixed', 'wood', [box((A_[0][0] + E_[0][0]) / 2, 0, (A_[0][2] + E_[0][2]) / 2 - .06, (A_[0][0] - E_[0][0]) / 2, (A_[1][1] + E_[1][1]) / 2, .07)])
    b = MB(); fin(b, 0, [(-7.2, 3.35), (-9.0, 4.4), (-9.9, 7.9), (-10.8, 8.5), (-12.6, 8.4), (-13.6, 7.6), (-13.9, 3.4), (-13.0, 2.3), (-11.0, 3.1)], .34, TOP, T(rz=90) @ T(0, 0, 0) if False else Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))); s.put(b, 'evasin', 'fixed', 'tin', [box(-11.7, 0, 5.8, 1.9, .14, 2.6)])
    for sg, sp in ((1, 7.6), (-1, 5.0)): b = MB(); St = [(sg * .2, -9.4, 3.6, 3.12, .40), (sg * 3.4, -9.8, 3.0, 3.20 + (.0 if sg > 0 else .1), .32), (sg * sp, -10.4, 2.1, 3.30 + (0 if sg > 0 else -.5), .22)]; bx = []; slab(b, St, torn=(0, .3 if sg < 0 else 0), seed=30 + sg, bx=bx); [b.tube([(-10.8, sg * .3, 1.95), (-11.0, sg * 3.2, 3.15)], .04, TOP, 6)]; s.put(b, f'vakaaja{int(sg > 0)}', 'fixed', 'tin', bx)
    b = MB(); straight(b, lambda u, w, o: (-5.55 + u, -(float(np.interp(-(-5.55 + u), [-p[0] for p in S], [p[1] for p in S])) + .012 + o), 2.35 + w), (0, 0), .74); s.put(b, 'a2', 'panel', 'canvas', (), 'ok')
    b = MB(); case(b, T(-3.2, -.85, .30, rz=9), .95, .75, .70, 'lumber'); [pillowbag(b, -1.1, -.95 + k * .1, .24 + k * .22, 80 + 9 * k, q) for k in range(2)]; s.put(b, 'lasti', 'panel', 'wood', [box(-3.2, -.85, .65, .48, .38, .36), box(-1.1, -.9, .45, .3, .36, .22)], hp=110)
    b = MB(); [b.add([(.0, sg * S[0][1], .3 + k * .55), (.0, sg * S[0][1], .8 + k * .55), (q.uniform(.2, .8), sg * (S[0][1] + q.uniform(-.1, .2)), .5 + k * .55)], [(0, 1, 2), (2, 1, 0)], [[(0, 0), (.5, 0), (.25, .5)], [(.25, .5), (.5, 0), (0, 0)]], TOP, False) for sg in (-1, 1) for k in range(6)]; s.put(b, 'rievut', 'window', 'canvas', [box(0, 0, 2, .2, 1.7, 1.6)], ghost=True, hp=20); s.mark('door', 2, 0, 0); return s
def siipi():
    """The end of the right wing, torn off and lying flat: as high as a man's chest at the thick end."""
    s = Set('gigant_c'); s.sky = .9; bx = []; b = MB(); S = [(-6.4, 3.4, 6.9, .18, .98), (-2.0, 3.1, 6.1, .16, .86), (2.6, 2.7, 5.1, .10, .72), (6.4, 2.2, 3.9, .04, .52), (7.6, 1.5, 2.2, .02, .3)]; slab(b, S, torn=(.8, 0), seed=8, bx=bx); ribs(b, S, -5.6, 7.0, .74); straight(b, lambda u, w, o: (.2 + w, 1.4 + u, top_at(S, .2 + w, 1.4 + u) + o), (0, 0), 1.2); s.put(b, 'siipi', 'fixed', 'tin', bx + [box((a[1] + a[1] - a[2]) / 2, (a[0] + e[0]) / 2, .2, a[2] * .40, (e[0] - a[0]) / 2, .22) for a, e in zip(S[:-1], S[1:])]); return s
def moottori():
    """Engine that has been torn off, its propeller bent, half dug into the salt."""
    s = Set('gigant_m'); s.sky = .9; b = MB(); engine(b, T(0, 0, .46) @ T(ry=16, rx=20), .68, 1.0, 40, (.9, -.5, .4), 1.6, False); [b.tube([(-.8, y, .5), (-1.5, y * 1.6, .25 + .2 * k)], .035, 'primer', 5) for k, y in enumerate((-.4, .1, .45))]; s.put(b, 'm', 'fixed', 'steel', [box(-.05, 0, .55, .8, .66, .62)]); return s
def lasti(name, L, sacks, tall):
    """Pile of cases thrown out of the hold."""
    s = Set(name); s.sky = .92; q = random.Random(len(name) * 7 + L[0][0]); 
    for k, (_, x, y, z, a, w, d, h, m) in enumerate(L): b = MB(); M = T(x, y, z, rz=a); case(b, M, w, d, h, m, k); s.put(b, f'c{k}', 'panel', 'wood', [mbox(M, (0, 0, h / 2), (w / 2, d / 2, h / 2))], hp=150)
    b = MB(); B = [];
    for x, y, z, a in sacks: pillowbag(b, x, y, z, a, q); B.append(mbox(T(x, y, z, rz=a), (0, 0, .11), (.34, .2, .11)))
    s.put(b, 'sakit', 'panel', 'sandbag', B, hp=110); return s
def lasti_a(): return lasti('lasti_a', [(1, -.75, 0, 0, 4, 1.5, 1.1, 1.0, 'lumber'), (1, .85, .12, 0, -7, 1.3, 1.1, .92, 'lumber'), (1, -.55, .05, 1.0, 12, 1.15, .9, .78, 'lumber'), (1, .7, .1, .92, -16, .92, .7, .55, 'itkasa')], [(1.95, .2, 0, 80), (1.98, -.3, 0, 95), (1.95, -.05, .2, 88)], True)
def lasti_b(): return lasti('lasti_b', [(2, -.9, .1, 0, -9, 1.2, .9, .85, 'lumber'), (2, .45, -.05, 0, 14, 1.0, .8, .72, 'itkasa')], [(1.4, .2, 0, 70), (1.42, -.3, 0, 100), (-.9, .1, .85, 20)], False)
def drums_(name, n, rows, bags):
    """Wall of drums filled with sand."""
    s = Set(name); s.sky = .93; q = random.Random(n * 3 + rows)
    for r in range(rows):
        for i in range(n - r):
            b = MB(); x = (i - (n - r - 1) / 2) * .61; M = T(x, .02 * q.uniform(-1, 1), r * .885, rz=q.uniform(0, 360)); barrel(b, M, 'drumsand' if q.random() < .74 else 'rust'); s.put(b, f'd{r}{i}', 'panel', 'sandbag', [mbox(T(x, 0, r * .885), (0, 0, .44), (.28, .27, .44))], hp=190)
    if bags: b = MB(); B = []; [(pillowbag(b, (i - (bags - 1) / 2) * .62, .02, rows * .885 - .04, q.uniform(-10, 10), q), B.append(box((i - (bags - 1) / 2) * .62, .02, rows * .885 + .11, .33, .2, .11))) for i in range(bags)]; s.put(b, 'sakit', 'panel', 'sandbag', B, hp=110)
    return s
def tynnyrit_a(): return drums_('tynnyrit_a', 6, 2, 0)
def tynnyrit_b(): return drums_('tynnyrit_b', 5, 1, 4)
def salt(name, R, h, seed):
    """Heap of raked salt, steep and crusted."""
    s = Set(name); s.sky = .97; b = MB(); n, m = 22, 8; v = []; f = []
    for j in range(m + 1):
        t = j / m
        for i in range(n): a = 2 * math.pi * i / n; r = R * (1 - t) ** .92 * (1 + .07 * nz(math.cos(a) * 2 + seed, math.sin(a) * 2 + t * 3)); z = h * (1 - (1 - t) ** 1.06) * (1 - .10 * math.exp(-((r / R) * 3) ** 2)) + .04 * nz(a * 3 + seed, t * 6); v.append((math.cos(a) * r, math.sin(a) * r, z if j else -.25))
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]; b.add(v, f, [[(v[k][0], v[k][1] + v[k][2] * .7) for k in g] for g in f], 'saltc', True)
    s.put(b, 'k', 'fixed', 'sandbag', [mbox(T(0, 0, h * (k + .5) / 5, rz=45 * (k % 2)), (0, 0, 0), (R * (1 - (k + .5) / 5) * .84, R * (1 - (k + .5) / 5) * .84, h / 10 + .01)) for k in range(5)]); return s
def suola_a(): return salt('suola_a', 2.3, 2.15, 1)
def suola_b(): return salt('suola_b', 1.5, 1.05, 5)
if __name__ == '__main__': main('gigant', [runko, pera, siipi, moottori, lasti_a, lasti_b, tynnyrit_a, tynnyrit_b, suola_a, suola_b])
