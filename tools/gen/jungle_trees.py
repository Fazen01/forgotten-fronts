"""Builds the plants of the jungle out of the leaves painted by jungle.py and writes public/assets/models/jungle.ffm.
Metres, y up. Every plant has three versions: 0 = close by, 1 = a few metres off, 2 = only for its shadow; the pictures for far away are taken by the game itself.
Colours of the corners: r = how open it lies (dark inside a crown), g = how much the wind moves it, b = leaves: withered / bark: mossy, a = leaves: 1 a real surface, 0 part of a crown that is lit as one.
python tools/gen/jungle_trees.py"""
import sys, os, json, struct, numpy as np
from multiprocessing import Pool
from scipy.spatial import ConvexHull
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jungle import CELLS, TMP
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'assets', 'models', 'jungle.ffm')
pi, V = np.pi, lambda *a: np.array(a, float); UP = V(0, 1, 0)
nz = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
def polar(a, e=0.): return V(np.cos(a) * np.cos(e), np.sin(e), np.sin(a) * np.cos(e))
def side_of(d): s = np.cross(d, UP); return nz(s) if np.linalg.norm(s) > .05 else V(1, 0, 0)
def turn(v, k, a): return v * np.cos(a) + np.cross(k, v) * np.sin(a) + k * np.dot(k, v) * (1 - np.cos(a))
def uv(cell, x, y):
    """x, y: 0 to 1 inside a cell, y upward -> place in the atlas (v runs upward)."""
    X, Y, W, H = CELLS[cell][:4]; e = .75; return (X + e + x * (W - 2 * e)) / 4096, 1 - (Y + H - e - y * (H - 2 * e)) / 2048
_hull = {}
def hull(cell, n, up=True):
    """The smallest shape with n corners that holds all leaves of a picture: nothing see-through is drawn for nothing."""
    if (cell, n) in _hull: return _hull[cell, n]
    a = np.load(os.path.join(TMP, cell + '.npz'))['a']; h, w = a.shape; ys, xs = np.nonzero(a > 90); p = np.stack([(xs + .5) / w, 1 - (ys + .5) / h], 1); q = p[ConvexHull(p).vertices]; c0 = q.mean(0); q = c0 + (q - c0) * 1.012
    while len(q) > n:
        best = None
        for i in range(len(q)):
            a0, a1, b1, b0 = q[i - 1], q[i], q[(i + 1) % len(q)], q[(i + 2) % len(q)]; d, e = a1 - a0, b1 - b0; det = d[0] * -e[1] + e[0] * d[1]
            if abs(det) < 1e-9: continue
            r = b0 - a0; t = (r[0] * -e[1] + e[0] * r[1]) / det; s = (d[0] * r[1] - d[1] * r[0]) / det
            if t < 1 or s < 1: continue
            x = a0 + d * t
            if x.min() < -.001 or x.max() > 1.001: continue
            ar = abs((b1[0] - a1[0]) * (x[1] - a1[1]) - (b1[1] - a1[1]) * (x[0] - a1[0])) / 2
            if best is None or ar < best[0]: best = (ar, i, x)
        if best is None: break
        _, i, x = best; j = (i + 1) % len(q); q[i] = x; q = np.delete(q, j, 0)
    _hull[cell, n] = np.clip(q, 0, 1); return _hull[cell, n]
LV = 0  # which version is being made
SPLITS, TOL = 1e9, .05  # of the kind that is being made: the height above which it is a crown, and how far (metres) the simple version may be off
def keep(A, tol, must=()):
    """The rows of a sheet or tube that are enough to stay within tol of all of them."""
    A = np.asarray(A, float); A = A[:, None] if A.ndim == 2 else A; n = len(A); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A.mean(1), axis=0), axis=1))]); K = sorted({0, n - 1, *must})
    while len(K) < n:
        w = np.interp(L, L[K], np.arange(len(K))); lo = np.minimum(w.astype(int), len(K) - 2); f = (w - lo)[:, None, None]; k = np.array(K); I = A[k[lo]] * (1 - f) + A[k[lo + 1]] * f; d = np.linalg.norm(A - I, axis=2).max(1); i = int(d.argmax())
        if d[i] <= tol or i in K: break
        K = sorted(K + [i])
    return K
PART = 'detailed'
class Plant:
    """Collects triangles per material. All versions of a plant are built by the same steps with the same dice, so every leaf of the simple version sits exactly where it sits in the detailed one.
    Each corner of the detailed version also knows where it lies in the simple one (`to`): the game slides it there as you walk away, and changes over when both look the same."""
    def __init__(s, seed): s.R = np.random.default_rng(seed); s.m = {}; s.limbs = []; s.feet = []; s.whole()
    # Four versions: 0 detailed; 1 the middle one, with every leaf but only the corners it needs; 2 the simple one, with fewer and larger leaves; 3 for shadows. PART says which is being built.
    # PART 'later' is the middle one again, as it looks when it has become the simple one: whatever that leaves out has shrunk to where it is fastened.
    # which pieces the simple version and the shadow have: (share of them that stay, how much larger they get, how much wider)
    def have(s, k): s.k = [(1., 1.), (1., 1.)] if PART in ('detailed', 'middle') else k; s.gone = PART == 'later' and k[0][0] == 0; s.small = False
    def whole(s): s.have([(1., 1.), (1., 1.)])
    def only(s): s.have([(0., 0.), (0., 0.)])
    def tiny(s): s.only(); s.k = [(0., 0.), (0., 0.)]; s.small = True  # so thin that only the detailed version has it
    def thin(s, i, one, two=(0, 1, 1)): s.have([(g, w) if int((i + 1) * a + .75) > int(i * a + .75) else (0., 0.) for a, g, w in (one, two)])
    def here(s): return LV == 0 or (not s.small if PART in ('middle', 'later') else s.k[LV - 1][0] > 0)
    def add(s, mat, p, n, t, c, f, at=None, to=None):
        """at: where this piece is fastened."""
        d = s.m.setdefault(mat, [[], [], [], [], [], 0, [], []]); p = np.asarray(p, float); p = np.broadcast_to(np.asarray(p[0] if at is None else at, float), p.shape).copy() if s.gone else p; d[6].append(p if to is None else np.asarray(to, float)); d[7].append(np.broadcast_to(np.asarray(p[0] if at is None else at, float), (len(p), 3))); f = np.asarray(f, int).reshape(-1, 3); d[4].append(f + d[5]); d[5] += len(p); d[0].append(p); d[1].append(nz(np.asarray(n, float))); d[2].append(np.asarray(t, float)); c = np.asarray(c, float); d[3].append(np.broadcast_to(c, (len(p), 4)))
    def grid(s, mat, full, x0, simple, x1, y, K, at, flip=False, fold=None):
        """A sheet of corners. full, simple: (places, directions, picture, colours) by row and column; x0, x1: where their columns are; y: where the rows are; K: rows of the simple one. fold: where the corners go if the simple version does not have this piece."""
        if LV: A, N, T, C = (np.asarray(q, float)[K] for q in simple); to = None
        else:
            A, N, T, C = (np.asarray(q, float) for q in full); m, n = A.shape[:2]
            if fold is not None: to = np.broadcast_to(np.asarray(fold, float).reshape(-1, 1, 3), (m, n, 3)).reshape(-1, 3)
            else:
                S = np.asarray(simple[0], float); y, x0, x1 = (np.asarray(q, float) for q in (y, x0, x1)); w = np.interp(y, y[K], np.arange(len(K))); a = np.minimum(w.astype(int), len(K) - 2); w = (w - a)[:, None, None]; k = np.array(K); r = S[k[a]] * (1 - w) + S[k[a + 1]] * w; v = np.interp(x0, x1, np.arange(len(x1))); b = np.minimum(v.astype(int), len(x1) - 2); v = (v - b)[None, :, None]; to = (r[:, b] * (1 - v) + r[:, b + 1] * v).reshape(-1, 3)
        m, n = A.shape[:2]; f = np.array([(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, i * n + j, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)]).reshape(-1, 3); s.add(mat, A.reshape(-1, 3), N.reshape(-1, 3), T.reshape(-1, 2), np.broadcast_to(C, (m, n, 4)).reshape(-1, 4), f[:, ::-1] if flip else f, at if np.ndim(at) < 2 else np.repeat(np.asarray(at)[K] if LV else at, n, 0), to); return to
    # -------- wood
    def tube(s, pts, rad, mat='j_bark', seg=8, col=(1, 0, 0, 1), sway=None, k=1., v0=0., cap=False, off=0., moss=None):
        """Round stem through points. Bark runs along it; k = how large the bark is drawn. sway: per point."""
        P = np.asarray(pts, float); n = len(P); rad = np.broadcast_to(np.asarray(rad, float), (n,)); up = np.nonzero(P[:, 1] > SPLITS)[0]; s.K = K = keep(np.c_[P, rad], TOL * (3 if LV == 2 else 1), ([int(up[0])] if len(up) and P[0, 1] <= SPLITS else []) + ([int(np.argmax(P[:, 1] > .7))] if P[0, 1] < .3 and rad.max() > .08 and P[:, 1].max() > 1 else []))  # both versions have a ring where the crown begins, so that no gap opens between one version's foot and the other's crown
        if not s.here() or LV == 2 and np.max(rad) < .06: return P  # too thin for a shadow
        T = nz(np.gradient(P, axis=0)); sd = side_of(T[0]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); per = max(1, round(2 * pi * rad.max() * k)) if 2 * pi * rad.max() * k > .75 else 2 * pi * rad.max() * k; sides = []
        for i in range(n): sd = nz(sd - T[i] * np.dot(sd, T[i])); sides.append(sd)
        def rings(m):
            a = np.arange(m + 1) * 2 * pi / m; p, no, t, c = [], [], [], []
            for i in range(n): sd = sides[i]; w = np.cross(sd, T[i]); r = np.cos(a)[:, None] * sd + np.sin(a)[:, None] * w; g = (rad[min(i + 1, n - 1)] - rad[max(i - 1, 0)]) / max(1e-6, L[min(i + 1, n - 1)] - L[max(i - 1, 0)]); p.append(P[i] + r * rad[i]); no.append(r - T[i] * g); t.append(np.stack([np.full(m + 1, L[i] * k + v0), a / (2 * pi) * per + off], 1)); q = np.array(col, float); q[1] = sway[i] if sway is not None else q[1]; q[2] = moss[i] if moss is not None else q[2]; c.append(np.tile(q, (m + 1, 1)))
            return p, no, t, c
        m = min(4, seg) if LV == 2 else max(3, int(np.ceil(seg * .45))); F, G = rings(seg), rings(m); to = s.grid(mat, F, np.arange(seg + 1) / seg, G, np.arange(m + 1) / m, L, K, P, True, None if s.k[0][0] else P)
        if cap:
            q, m = (G, m) if LV else (F, seg); e = P[-1]; ring = q[0][-1]; s.add(mat, np.vstack([ring, e]), np.tile(T[-1], (m + 2, 1)), np.vstack([q[2][-1] * .3, q[2][-1][:1] * .3 + .1]), np.array(col, float), [(j, m + 1, j + 1) for j in range(m)], e, None if LV else np.vstack([to[-(seg + 1):], e]))
        return P
    def skin(s, rings, uvs, mat, col, y):
        """Skin over rings of equally many points (not closed: the last point repeats the first)."""
        A = np.asarray(rings, float); m, n = A.shape[:2]; du = np.gradient(A, axis=0); dv = np.roll(A[:, :-1], -1, 1) - np.roll(A[:, :-1], 1, 1); dv = np.concatenate([dv, dv[:, :1]], 1); N = nz(np.cross(dv, du)); mid = A[:, :-1].mean(1, keepdims=True); flip = np.sign(((A - mid) * N).sum((1, 2)).sum()); q = (A, N * flip, np.asarray(uvs, float), np.asarray(col, float)); s.grid(mat, q, np.arange(n), q, np.arange(n), y, keep(A, TOL * (3 if LV == 2 else 1.6), [1, 3]), A.mean(1), flip < 0)  # the outside is the side one sees
    # -------- leaves
    def strip(s, cell, base, d, L, W, n=5, prof=((-1, 0), (0, .15), (1, 0)), droop=.6, x0=0., x1=1., roll=0., sway=(.1, .8), dry=0., ao=(1, 1), y=(0, 1), taper=None, up=UP, curl=0., flat=1.):
        """A leaf or frond whose picture lies along x: starts at base toward d, bends down by `droop` (radians in all). prof: across it, (place -1..1, height in half widths)."""
        if not s.here(): return
        d = nz(np.asarray(d, float)); sd = nz(np.cross(d, up)) if np.linalg.norm(np.cross(d, up)) > .05 else side_of(d); sd = turn(sd, d, roll); base = np.asarray(base, float); P = base.copy(); PR = np.array(prof, float); D = d; rows = []; PS = PR.copy()
        if len(PR) == 5: PS[:, 1] += (PR[1, 1] + PR[3, 1]) / 4 - (PR[0, 1] + 2 * PR[2, 1] + PR[4, 1]) / 8  # with only three corners across, a bent leaf lies halfway between touching and cutting the corner
        for i in range(n + 1):
            q = i / n; rows.append((q, P, D, nz(np.cross(sd, D))))
            if i < n:
                P = P + D * L / n; ax = nz(np.cross(UP, D)) if np.linalg.norm(np.cross(UP, D)) > .04 else sd; b = droop / n * (.45 + 1.1 * q); e = np.arcsin(np.clip(D[1], -1, 1)); b = min(b, e + 1.45) if droop > 0 else b; D = nz(turn(D, ax, b))
        def sheet(cols, g, gw, PR=PR):
            pr = PR[cols]; hgt = pr[:, 1]; sl = np.gradient(hgt, pr[:, 0]); p, no, t, c = [], [], [], []
            for q, P, D, N in rows:
                w = W * .5 * (1 if taper is None else taper(q)) * g * gw; tw = turn(sd, D, curl * q); N2 = nz(np.cross(tw, D)); O = base + (P - base) * g; p.append([O + tw * a * w + N2 * h * w for a, h in pr]); no.append([nz(N2 - tw * k) for k in sl]); t.append([uv(cell, x0 + (x1 - x0) * q, y[0] + (y[1] - y[0]) * (.5 - .5 * a)) for a, h in pr]); c.append([(ao[0] + (ao[1] - ao[0]) * q, sway[0] + (sway[1] - sway[0]) * q * q, dry if np.isscalar(dry) else dry[0] + (dry[1] - dry[0]) * q, flat)] * len(pr))
            return p, no, t, c
        m = len(PR); few = {7: 3, 6: 3, 5: 3, 4: 2, 3: 2, 2: 1}.get(n, n); few = min(few, 3 if L > 1.6 else 2) if LV == 2 else few; cols = [0, m - 1] if LV == 2 or W < .16 else [0, m // 2, m - 1]; K = np.unique(np.round(np.linspace(0, n, few + 1)).astype(int)).tolist(); g, w = s.k[1 if LV == 2 else 0]; s.grid('leaf', sheet(list(range(m)), 1, 1), PR[:, 0], sheet(cols, g or 1, w or 1, PR if LV == 2 else PS), PR[cols, 0], np.arange(n + 1) / n, K, base, False, None if g else base)
    def card(s, cell, base, d, size, face=None, n=7, bend=.25, sway=(.15, .7), ao=(.6, 1.), centre=None, flat=0., wide=1., puff=.7, dome=.10, solid=True, dry=0., heart=None, deep=None, few=5):
        """A branch picture that grows upward from its lower edge. face: roughly where its front looks. centre: middle of the crown, so that the whole crown is lit as one round thing. heart: middle of the clump of leaves it belongs to; deep(point): how open it lies. few: corners in the simple version."""
        R = s.R; d = nz(np.asarray(d, float)); fc = np.asarray(face if face is not None else R.normal(0, 1, 3), float); base = np.asarray(base, float)
        if not s.here(): return
        fc = nz(fc - d * np.dot(fc, d)); sd = np.cross(d, fc); g, gw = s.k[1 if LV == 2 else 0]
        def place(x, y, g=1., gw=1.): q = d * np.sin(bend * y) / max(bend, .01) - fc * (1 - np.cos(bend * y)) / max(bend, .01); r = np.hypot(x - .5, y - .5); h = dome * (1 - 2.4 * r * r); return base + (sd * (x - .5) * wide * gw + q + fc * h) * size * g
        H1 = hull(cell, 4 if LV == 2 else few); solid = solid and not LV; H = H1 if LV else hull(cell, n); pts = np.vstack([H, H.mean(0)]) if solid else H; p, no, t, c, to = [], [], [], [], []
        for x, y in pts: w = place(x, y); nn = nz(fc + sd * (x - .5) * .8 + d * (y - .5) * .5); o = nn if centre is None else nz(w - np.asarray(centre)) if heart is None else nz(nz(w - heart) * .68 + nz(w - np.asarray(centre)) * .32); no.append(nn if centre is None else nz(o * puff + nn * (1 - puff) * np.sign(np.dot(nn, o) + .2) + UP * .22)); t.append(uv(cell, x, y)); c.append(((ao[0] + (ao[1] - ao[0]) * min(1, y * 1.15)) * (1 if deep is None else deep(w)), sway[0] + (sway[1] - sway[0]) * y, dry, flat)); p.append(place(x, y, g, gw) if LV else w)
        if not LV and g:  # where each corner lies on the few triangles of the simple version
            S = [place(x, y, g, gw) for x, y in H1]
            for q in pts:
                best = None
                for i in [i for i in range(1, len(H1) - 1) if abs(np.linalg.det(np.array([H1[i] - H1[0], H1[i + 1] - H1[0]]))) > 1e-9]: b = np.linalg.solve(np.array([H1[i] - H1[0], H1[i + 1] - H1[0]]).T, q - H1[0]); b = np.array([1 - b.sum(), *b]); e = -min(0, b.min()); b = np.clip(b, 0, 1); b /= b.sum(); best = (e, i, b) if best is None or e < best[0] else best
                _, i, b = best; to.append(S[0] * b[0] + S[i] * b[1] + S[i + 1] * b[2])
        m = len(H); s.add('leaf', p, no, t, c, [(i, (i + 1) % m, m) for i in range(m)] if solid else [(0, i, i + 1) for i in range(1, m - 1)], base, None if LV else to if g else np.tile(base, (len(p), 1)))
    def ball(s, c, r, cell, at, col, rings=4, seg=6, squash=1.):
        if not s.here(): return
        q = [[V(np.sin(b) * np.cos(a), np.cos(b) * squash, np.sin(b) * np.sin(a)) for j in range(seg + 1) for a in [j / seg * 2 * pi]] for i in range(rings + 1) for b in [i / rings * pi]]; g = (np.asarray(c) + np.array(q) * r, q, [[uv(cell, at[0] + .10 * i / rings, at[1] + .06 * j / seg) for j in range(seg + 1)] for i in range(rings + 1)], np.broadcast_to(np.asarray(col, float), (rings + 1, seg + 1, 4))); x = np.arange(seg + 1); s.grid('leaf', g, x, g, x, np.arange(rings + 1), [0, rings // 2, rings], c, False, None if s.k[0][0] else c)
def curve(a, b, bow=(0, 0, 0), n=5): t = np.linspace(0, 1, n)[:, None]; a, b = np.asarray(a, float), np.asarray(b, float); return a + (b - a) * t + np.asarray(bow, float) * (4 * t * (1 - t))
FROND = ((-1, -.62), (-.5, -.20), (0, 0), (.5, -.20), (1, -.62)); FROND1 = ((-1, -.5), (0, 0), (1, -.5)); FOLD = ((-1, .22), (0, 0), (1, .22)); CUP = ((-1, .34), (-.5, .08), (0, 0), (.5, .08), (1, .34)); HANG = ((-1, -.35), (0, 0), (1, -.35)); FLAT = ((-1, 0), (1, 0))
# ================================================================ palms
def palm(seed, l, h, lean, nf, L, r=.17, nuts=True, old=3, up0=1.35, sag=1.35, cell='coco', width=.36, trunk='j_palm', low=-.75):
    """Coconut palm: a curved trunk, a round head of long fronds: the young ones stand up, the old ones hang."""
    s = Plant(seed); R = s.R; n = 9; t = np.linspace(0, 1, n); a = 0.; ln = polar(a) * lean; P = np.stack([ln[0] * t ** 1.7, -.3 + (h + .3) * t, ln[2] * t ** 1.7], 1); P += np.outer(np.sin(t * pi * 1.5) * .018 * h, polar(a + 1.6)); rad = r * (1 - .42 * t) + r * .95 * np.exp(-np.maximum(P[:, 1], 0) / .32); s.tube(P, rad, trunk, 10, (1, 0, .35, 1), k=.8); at = lambda y: (V(np.interp(y, P[:, 1], P[:, 0]), y, np.interp(y, P[:, 1], P[:, 2])), np.interp(y, P[:, 1], rad)); Y = (-.3, .5, 1.6, 2.7) if lean > 1 else ()
    s.feet = [[round(float(v), 2) for y in q for c, w in (at(y),) for g in range(8) for v in c + polar(g * pi / 4) * w] for q in zip(Y, Y[1:])]  # a leaning trunk is solid where it is, not straight above its foot
    top = P[-1]; ax = nz(P[-1] - P[-2]); s.tube([top - ax * .25, top + ax * .15, top + ax * .55], [r * .62, r * .95, r * .3], 'j_root', 8, (.62, 0, 0, 1), k=1.4); N = nf
    for i in range(N):
        q = i / (N - 1); az = i * 2.39996 + R.normal(0, .12); el = up0 + (low - up0) * q ** .9 + R.normal(0, .06); f = L * (.72 + .30 * np.sin(pi * min(1, .25 + q * .7))) * R.uniform(.92, 1.06); d = polar(az, el); d = nz(d + ax * .12); base = top + ax * (.30 - .30 * q) + polar(az) * r * .5
        s.thin(i, (1, 1, 1.05), (.55, 1, 1.12)); s.strip(cell, base, d, f, f * width, 7, FROND, sag * (.75 + .5 * q) * R.uniform(.85, 1.15), roll=R.normal(0, .22), sway=(.02, .55), ao=(.55 - .15 * q, 1 - .15 * q), dry=max(0, q - .80) * 1.8 * (R.random() < .5), curl=R.normal(0, .35))
    s.thin(0, (1, 1, 1))
    for i in range(old): az = R.uniform(0, 6.28); s.strip(cell, top - ax * .1, polar(az, -.95), L * .8, L * .24, 5, FROND1, .55, roll=R.normal(0, .4), sway=(.02, .35), ao=(.6, .8), dry=.95, curl=R.normal(0, .8))
    if nuts:
        s.only()
        for i in range(8): az = i * 2.4 + R.normal(0, .3); s.ball(top - ax * R.uniform(.02, .32) + polar(az) * r * R.uniform(1.5, 2.1), R.uniform(.10, .135), *(('strapA', (.42, .60)) if R.random() < .6 else ('litterA', (.42, .55))), (.62, 0, 0, 1), 4, 6, 1.15)
    return s
def areca(seed, l):
    """Clump of thin green cane palms."""
    s = Plant(seed); R = s.R
    for i in range(9):
        a = i * 2.4; o = polar(a) * .32 * np.sqrt(i / 8); h = R.uniform(1.0, 3.0); q = polar(a + R.normal(0, .4)) * h * R.uniform(.08, .28); P = curve(o - UP * .1, o + q + UP * h, -q * .2, 4); s.whole(); s.tube(P, [.045, .04, .034, .03], 'j_bamboo', 5, (.8, 0, 0, 1), k=.9); ax = nz(P[-1] - P[-2])
        for j in range(6): az = a + j * 2.4 + R.normal(0, .2); el = 1.25 - j * .24; s.thin(i * 6 + j, (.8, 1.03, 1.14), (.30, 1.05, 1.3)); s.strip('areca', P[-1] - ax * .04 * j, polar(az, el), R.uniform(1.25, 1.75), .92, 5, FROND, 1.25, roll=R.normal(0, .3), sway=(.05, .7), ao=(.55, 1), dry=.5 * (R.random() < .06))
    return s
def fanpalm(seed, l):
    s = Plant(seed); R = s.R; n = 11
    for i in range(n):
        a = i * 2.39996 + R.normal(0, .15); q = i / n; el = 1.35 - .95 * q + R.normal(0, .06); L = R.uniform(.95, 1.45) * (1 - .15 * q); P = curve((0, .0, 0), polar(a, el) * L, UP * .10 * q, 4); s.only(); s.tube(P, .011, 'j_bamboo', 3, (.6, .1, 0, 1), k=1); s.whole(); d = nz(P[-1] - P[-2]); W = R.uniform(.85, 1.15); fc = nz(UP * .9 + polar(a) * .5); fd = nz(d * .55 + polar(a, -.25) * .75); s.card('fanU', P[-1] - fd * W * .46, fd, W, turn(nz(UP - fd * fd[1]), fd, R.normal(0, .25)), 8, .45, (.25, .8), (.8, 1), flat=1., dome=.12, few=6)
    return s
def treefern(seed, l, h=3.1):
    """Tree fern: a dark hairy trunk with a flat umbrella of huge fronds."""
    s = Plant(seed); R = s.R; ln = polar(R.uniform(0, 6.28)) * .35; P = curve((0, -.2, 0), ln + UP * h, (0, 0, 0), 5); s.tube(P, np.linspace(.17, .10, len(P)), 'j_root', 8, (.95, 0, .75, 1), k=1.1); top = P[-1]; n = 21
    for i in range(n): q = i / (n - 1); a = i * 2.39996 + R.normal(0, .1); el = 1.30 - 1.22 * q ** .8; L = R.uniform(1.75, 2.2) * (.75 + .3 * min(1, q * 2)); s.thin(i, (.67, 1.06, 1.28), (.5, 1.05, 1.25)); s.strip('treefern', top + polar(a) * .05 + UP * .02, polar(a, el), L, L * .44, 6, HANG, 1.35 - .3 * q, roll=R.normal(0, .15), sway=(.04, .6), ao=(.6, 1), dry=.8 * (q > .92 and R.random() < .5), curl=R.normal(0, .2))
    s.thin(0, (1, 1, 1))
    for i in range(4): a = R.uniform(0, 6.28); s.strip('treefern', top - UP * .1, polar(a, -1.0), 1.2, .45, 3, FROND1, .3, sway=(.05, .4), ao=(.5, .7), dry=1., curl=R.normal(0, .8))
    return s
def banana(seed, l):
    s = Plant(seed); R = s.R
    for k in range(4):
        a0 = k * 2.1 + R.normal(0, .3); o = polar(a0) * (.0 if k == 0 else R.uniform(.35, .7)); h = [2.3, 1.5, 1.1, .8][k] * R.uniform(.9, 1.1); q = polar(a0) * .18 * h; P = curve(o - UP * .15, o + q + UP * h, (0, 0, 0), 4); P[0, 1] -= .2; s.whole(); s.tube(P, np.array([.125, .10, .085, .06]) * (.55 + h * .22), 'j_bamboo', 8, (.72, 0, .2, 1), k=.35, v0=.55); top = P[-1]; n = [8, 6, 5, 4][k]
        for i in range(n): t = i / n; a = a0 + i * 2.3 + R.normal(0, .25); el = 1.42 - 1.05 * t; L = R.uniform(1.5, 2.1) * (.55 + .22 * h) * (.7 + .3 * min(1, t * 3)); s.thin(i, (.8, 1.05, 1.15), (.75, 1.05, 1.15)); s.strip('bananaA' if R.random() < .45 else 'bananaB', top - UP * .12 * t, polar(a, el), L, L * .27, 7, FOLD, 1.9 - .4 * t, roll=R.normal(0, .45), sway=(.03, .8), ao=(.72, 1), dry=(.0, .55) if t > .8 and R.random() < .6 else 0., curl=R.normal(0, .5))
    s.only(); s.strip('bananaB', V(.05, 1.9, 0), polar(R.uniform(0, 6.28), -1.1), 1.4, .34, 4, FROND1, .3, sway=(.03, .4), dry=1., ao=(.5, .8), curl=.9)
    return s
def bamboo(seed, l, h=11.):
    s = Plant(seed); R = s.R; n = 20
    for i in range(n):
        a = i * 2.39996; o = polar(a) * .65 * np.sqrt((i + .3) / n); H = h * R.uniform(.62, 1.); out = polar(a + R.normal(0, .3)) * H * R.uniform(.10, .30); t = np.linspace(0, 1, 7); P = o + np.outer(t ** 2.6, out) + np.outer(H * (t - .16 * t ** 5), UP) - UP * .1; P[0, 1] -= .2; r = R.uniform(.035, .052); s.thin(i, (.6, 1, 1), (.4, 1, 1)); on = [q[0] for q in s.k]; s.tube(P, r * (1.05 - .85 * t), 'j_bamboo', 6, (.85, 0, .1, 1), sway=.35 * t ** 2, k=1.15, v0=R.random()); m = 11
        for j in range(m):
            q = .30 + .70 * (j + R.random() * .6) / m; b = np.array([np.interp(q, t, P[:, c]) for c in range(3)]); d = nz(polar(R.uniform(0, 6.28), R.uniform(-.25, .75)) + nz(out) * .5 * q); s.thin(j, (.45 * on[0], 1.42, 1), (.27 * on[1], 1.8, 1)); s.card('bamboo', b, d, R.uniform(.75, 1.25), n=6, bend=.9, sway=(.35 * q * q, .4 + .5 * q), ao=(.62, 1.), centre=b * .75 + UP * h * .1, puff=.45)
    return s
def pandanus(seed, l):
    """Screw pine: stands on stilt roots, forks, and ends in heads of long sword leaves."""
    s = Plant(seed); R = s.R; f = V(.1, 1.25, 0)
    for i in range(9): a = i * 2 * pi / 9 + R.normal(0, .15); s.tube(curve(f * R.uniform(.55, .9) + polar(a) * .05, polar(a) * R.uniform(.45, .8) - UP * .30, polar(a) * .10 + UP * .06, 4), [.035, .034, .036, .04], 'j_root', 5, (.7, 0, .1, 1), k=1.2)
    s.tube(curve(f * .4, f + UP * .5, (0, 0, 0), 3), [.09, .095, .085], 'j_palm', 7, (.8, 0, .1, 1)); c = f + UP * .5; ends = []
    for i in range(4): a = i * 1.57 + R.normal(0, .3); e = c + polar(a, .85) * R.uniform(1.1, 1.9); P = curve(c - UP * .05, e, polar(a) * .16 - UP * .10, 4); s.tube(P, [.075, .062, .058, .060], 'j_palm', 6, (.8, 0, .1, 1)); ends.append((e, nz(P[-1] - P[-2])))
    for e, ax in ends:
        n = 26
        for i in range(n): q = i / n; a = i * 2.39996; d = nz(ax * (1.45 - 1.75 * q) + polar(a, .1)); L = R.uniform(.95, 1.35); s.thin(i, (.42, 1.02, 2.1), (.2, 1, 3.2)); s.strip('strapB', e + ax * (.12 - .22 * q), d, L, .085, 4, FOLD, 1.3, sway=(.03, .55), ao=(.5, 1), dry=.95 * (q > .86), curl=R.normal(0, .6))
    return s
# ================================================================ trees
def limb(s, a, b, r0, r1, l, mat='j_bark', bow=None, n=5, sw=0.):
    d = np.asarray(b) - np.asarray(a); L = np.linalg.norm(d); bow = bow if bow is not None else s.R.normal(0, .05, 3) * L - UP * L * .05; P = curve(a, b, bow, n); s.tube(P, np.linspace(r0, r1, len(P)), mat, max(4, min(9, int(5 + r0 * 14))), (.85, 0, .25, 1), sway=np.linspace(0, sw, len(P)), k=.8); s.limbs.append(P); return P
def bunch(s, c, r, n, cells, centre, size, l, up=.35, sway=.5, ao=1.):
    """Branches that spread from one point, outward from the middle of the crown."""
    R = s.R; o = nz(np.asarray(c) - np.asarray(centre)); a0 = R.uniform(0, 6.28); x = side_of(o + V(.01, 0, .02)); y = np.cross(o, x)
    c = np.asarray(c, float); heart = c - UP * r * .55 - o * r * .25; deep = lambda w: .44 + .56 * smooth(((w - c) @ UP / (r + size * .35) + .62) / 1.25) * (.72 + .28 * smooth(np.hypot(*(w - c)[[0, 2]]) / (r + size * .5)))
    for i in range(n):  # leaves lie on a low dome like tiles: the upper ones look at the sky, those at the rim hang over it
        a = a0 + i * 2.39996; u = (i + .5) / n; h = V(np.cos(a), 0, np.sin(a)); e = polar(a, 1.15 - 1.32 * u); z = size * R.uniform(.72, 1.22); d = nz(h * (.55 + .6 * u) + UP * (.62 - 1.0 * u + R.normal(0, .15)) + o * .25 * V(1, .4, 1)); b = c + e * V(.80, .55, .80) * r - d * z * .30; s.thin(i, (.55, 1.36, 1), (.26, 1.52, 1)); s.card(cells[int(R.integers(len(cells)))], b, d, z, e * .7 + UP * .75 + R.normal(0, .30, 3), 7, R.uniform(.45, 1.05), (sway * .4, sway), (.68 * ao, ao), centre, 0., 1.05, .62, heart=heart, deep=deep)
def crown(s, l, tips, cells, size, r, n, centre, **k):
    R = s.R; c = 0
    for t in tips: q = R.uniform(.78, 1.28); bunch(s, t, r * 1.35 * q, max(3, round(n * q)), cells, centre, size, l, **k)
    for P in s.limbs:  # leaves along the branches too, so that no branch is bare
        L = np.linalg.norm(P[-1] - P[0])
        for j in range(int(L / size * 1.5)): u = R.uniform(.35, .95) * (len(P) - 1); m = min(len(P) - 2, int(u)); b = P[m] + (P[m + 1] - P[m]) * (u - m); a = R.uniform(0, 6.28); d = nz(polar(a, R.uniform(-.45, .5)) + nz(P[-1] - P[0]) * .5); z = size * R.uniform(.6, .95); s.thin(c, (.4, 1.4, 1)); c += 1; s.card(cells[int(R.integers(len(cells)))], b, d, z, UP + R.normal(0, .5, 3), 7, R.uniform(.4, 1.), (.15, .5), (.34, .72), centre, 0., 1., .4)
    s.whole()
def lianas(s, l, tops, n, foot=0.):
    """Ropes that hang from the crown, some down to the ground, some with leaves on them."""
    R = s.R
    for i in range(n):
        p = tops[int(R.integers(len(tops)))] + R.normal(0, .5, 3) * V(1, .2, 1); low = foot - 2.6 if R.random() < .7 else R.uniform(2.2, 5.5); q = p.copy(); q[1] = low; q += polar(R.uniform(0, 6.28)) * R.uniform(.2, 1.6); m = 10; P = curve(p, q, polar(R.uniform(0, 6.28)) * R.uniform(.1, .8), m)
        u = np.linspace(0, 1, m); P += np.outer(np.sin(u * pi) * np.sin(u * R.uniform(5, 9) + R.uniform(0, 6)) * R.uniform(.1, .3), polar(R.uniform(0, 6.28)))
        r = R.uniform(.018, .045) * (1 if low < foot else np.linspace(1, .12, m) ** .7); sw = np.sin(np.linspace(0, pi, m)) * .55 if low < foot else np.linspace(0, .9, m); s.thin(i, (.67, 1, 1)); on = s.k[0][0]; s.tube(P, r, 'j_root', 5, (.8, 0, .3, 1), sway=sw, k=1.6)
        if i % 2 == 0: W = R.uniform(.45, .75); d = nz(np.diff(P, axis=0)); a = R.uniform(0, 3.14); ribbon(s, 'vine', P, W, polar(a), sw, 1.9); s.only(); ribbon(s, 'vine', P, W, polar(a + 1.57), sw, 1.9)
    s.whole()
def ribbon(s, cell, P, W, sd, sw, per, ao=.85, y=(0, 1)):
    """A picture that repeats along the line of the last tube, cut into whole lengths so that it never leaves its place in the atlas."""
    if not s.here() or LV == 2: return
    P = np.asarray(P, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); K = s.K; whole = np.arange(0, L[-1], per); at = lambda q, k: np.array([np.interp(q, L[k], P[k, c]) for c in range(3)]); every = list(range(len(P)))
    def cut(k): c = np.unique(np.concatenate([L[k], whole])); return c[np.concatenate([[True], np.diff(c) > .02])]
    def side(a, b, k): A, B = at(a, k), at(b, k); t = nz(B - A); return A, B, nz(sd - t * np.dot(sd, t)), t
    few, C = cut(K), cut(K if LV else every)
    for a, b in zip(C[:-1], C[1:]):
        u0 = (a / per) % 1; u0 = 0 if u0 > .995 else u0; u1 = u0 + (b - a) / per; A, B, w, t = side(a, b, K if LV else every); n = np.cross(w, t); s0, s1 = np.interp(a, L, sw), np.interp(b, L, sw); to = None
        if not LV: i = min(np.searchsorted(few, a + .01, 'right') - 1, len(few) - 2); w1 = side(few[i], few[i + 1], K)[2] * s.k[0][0]; A1, B1 = at(a, K), at(b, K); to = [A1 - w1 * W / 2, A1 + w1 * W / 2, B1 - w1 * W / 2, B1 + w1 * W / 2]
        s.add('leaf', [A - w * W / 2, A + w * W / 2, B - w * W / 2, B + w * W / 2], [n] * 4, [uv(cell, u0, y[0]), uv(cell, u0, y[1]), uv(cell, min(u1, 1), y[0]), uv(cell, min(u1, 1), y[1])], [(ao, s0 + .15, 0, 1), (ao, s0 + .15, 0, 1), (ao, s1 + .15, 0, 1), (ao, s1 + .15, 0, 1)], [(0, 1, 3), (0, 3, 2)], P[0], to)
def curtain(s, tops, n, l):
    """Thin air roots hanging from the branches; the upper edge follows the branch."""
    R = s.R
    for i in range(n):
        if not s.limbs: break
        P = s.limbs[int(R.integers(len(s.limbs)))]; u = R.uniform(.2, .85) * (len(P) - 1); m = min(len(P) - 2, int(u)); p = P[m] + (P[m + 1] - P[m]) * (u - m); g = nz(P[m + 1] - P[m]); W = R.uniform(.22, .5); L = R.uniform(1.4, 3.8); x = R.uniform(0, .5); ln = R.normal(0, .05, 3) * V(1, 0, 1); pts, t, c = [], [], []; fc = np.cross(g, UP); rows = (0, .4, 1); s.thin(i, (.5, 1, 1.25))
        for q in rows: pts.append([p + g * V(1, 1 - q * .6, 1) * e * W / 2 * (1 - .35 * q) + UP * .03 - UP * L * q + ln * L * q for e in (-1, 1)]); t.append([uv('roots', .02 + .80 * q, x + .22 * (e + 1)) for e in (-1, 1)]); c.append([(.6 + .35 * q, .8 * q * q, .55, 1)] * 2)
        if not s.here(): continue
        N = np.broadcast_to(fc, (3, 2, 3)); mid = np.array(pts).mean(1, keepdims=True); wide = mid + (np.array(pts) - mid) * (s.k[0][1] or 1); s.grid('leaf', (pts, N, t, c), (0, 1), (wide, N, t, c), (0, 1), rows, [0, 2], p, False, None if s.k[0][0] else p)
    s.whole()
def climb(s, P, rad, y0, y1, l, k=.55, grow=.03, wide=.9):
    """Ivy: strips of the climbing plant's picture that lie on the trunk and thin out upward."""
    R = s.R; P = np.asarray(P, float); rad = np.asarray(rad, float); at = lambda y: (np.array([np.interp(y, P[:, 1], P[:, c]) for c in range(3)]), np.interp(y, P[:, 1], rad)); r = at((y0 + y1) / 2)[1]; n = max(4, int(2 * pi * r / (wide * .62) * (y1 - y0) / 1.8 * k * 2.2))
    for i in range(n):
        y = y0 + (y1 - y0 - 1.2) * (i / n) ** 1.25; a = i * 2.39996 + R.normal(0, .3); L = R.uniform(1.5, 2.1); W = wide * R.uniform(.8, 1.15); fx, fy = R.random() < .5, R.random() < .5; hs = np.linspace(0, 1, 3); off = grow * R.uniform(.7, 1.6); s.thin(i, (.5, 1, 1))
        if not s.here(): continue
        def sheet(m):
            p, no, t, c = [], [], [], []
            for u in hs:
                ce, ra = at(y + L * u); half = min(1.4, W / 2 / (ra + off)); Q = [(q, polar(q * half + a + .25 * u)) for q in np.linspace(-1, 1, m + 1)]; p.append([ce + e * (ra + off + .05 * (1 - q * q)) for q, e in Q]); no.append([e for q, e in Q]); t.append([uv('climber', 1 - u if fx else u, 1 - w if fy else w) for q, e in Q for w in [.5 * (q + 1)]]); c.append([(.55 + .45 * (1 - abs(q)), .10, 0, 1) for q, e in Q])
            return p, no, t, c
        F = sheet(4); s.grid('leaf', F, np.linspace(0, 1, 5), sheet(3), np.linspace(0, 1, 4), hs, [0, 2], F[0][0][2], True, None if s.k[0][0] else F[0][0][2])
    s.whole()
def perch(s, at, out, l, size=1.):
    """A bird's nest fern that has settled on a trunk or a branch."""
    R = s.R; out = nz(np.asarray(out, float)); a0 = R.uniform(0, 6.28)
    for i in range(11): a = a0 + i * 2.39996; q = i / 11; L = size * R.uniform(.75, 1.1); s.thin(i, (.55, 1.03, 1.6)); s.strip('strapA', np.asarray(at) + polar(a) * .06, nz(polar(a, 1.05 - .75 * q) + out * .75), L, L * .17, 4, FOLD, 1.35, roll=R.normal(0, .15), sway=(.02, .35), ao=(.35, 1), dry=.6 * (R.random() < .12), curl=R.normal(0, .2))
    s.whole()
def perches(s, P, rad, ys, l, size=1.):
    P = np.asarray(P, float)
    for y in ys: a = s.R.uniform(0, 6.28); perch(s, V(np.interp(y, P[:, 1], P[:, 0]), y, np.interp(y, P[:, 1], P[:, 2])) + polar(a) * np.interp(y, P[:, 1], rad) * .9, polar(a), l, size * s.R.uniform(.8, 1.15))
smooth = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def buttress(s, fins, r0, top, reach, l, height, mat='j_bark'):
    """The foot of a giant: walls of wood that run out from the trunk like the fins of a rocket."""
    R = s.R; A = np.arange(fins) * 2 * pi / fins + R.normal(0, .16, fins); far = reach * R.uniform(.70, 1.12, fins); hh = height * R.uniform(.75, 1.05, fins); s.feet = []
    def fin(i, y):  # corners of one fin at this height, the same ones that are drawn
        f = np.clip(1 - max(y, 0) / hh[i], 0, 1); e = r0 + (far[i] - r0) * f ** 2.3; w0 = .17 * f + .05; wt = .055 + .03 * f; bend = .10 * f * np.sin(i * 2.1)
        return [polar(g) * rr + polar(g + pi / 2) * o + UP * y for g, rr, o in ((A[i], r0 * 1.02, -w0 - r0 * .20), (A[i], (r0 + e) / 2, -(w0 * .5 + wt)), (A[i] + bend, e, -wt), (A[i] + bend, e, wt), (A[i], (r0 + e) / 2, w0 * .5 + wt), (A[i], r0 * 1.02, w0 + r0 * .20))]
    for i in range(fins):  # what one bumps into: every fin in three pieces, because its edge curves inward
        for y0, y1 in ((-.35, .45), (.45, 1.3), (1.3, 2.9)): s.feet.append([round(float(v), 2) for y in (y0, y1) for q in fin(i, y) for v in q])
    rows = np.array([0, .05, .12, .22, .36, .54, .76, 1.]); rings, uvs, cols = [], [], []
    for q in rows:
        y = -.35 + (height * 1.08 + .35) * q if q else -1.5; pts, us, cs = [], [], []
        for i in range(fins):
            f = np.clip(1 - max(y, 0) / hh[i], 0, 1); sink = 1 - .16 * smooth((q - .72) / .28); e = r0 + (far[i] - r0) * f ** 2.3; b = A[(i + 1) % fins] + (2 * pi if i == fins - 1 else 0); w0 = .17 * f + .05; wt = .055 + .03 * f; bend = .10 * f * np.sin(i * 2.1)
            for ang, rr, off in ((A[i], r0 * 1.02, -w0 - r0 * .20), (A[i], (r0 + e) / 2, -(w0 * .5 + wt)), (A[i] + bend, e, -wt), (A[i] + bend, e, wt), (A[i], (r0 + e) / 2, w0 * .5 + wt), (A[i], r0 * 1.02, w0 + r0 * .20), ((A[i] + b) / 2, r0 * (.93 + .1 * f), 0)): pts.append((polar(ang) * rr + polar(ang + pi / 2) * off) * sink + UP * y); cs.append((1 - .78 * smooth(min(1, f * 2.2)) * (1 - np.clip((rr - r0 * .95) / max(.35, (e - r0) * .55), 0, 1)) ** 1.3, 0, .30 + .45 * f, 1))  # deep between the walls it is dark
        pts.append(pts[0]); cs.append(cs[0]); P = np.array(pts); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); us = [(y * .8, v * .8) for v in L]; rings.append(P); uvs.append(us); cols.append(cs)
    s.skin(rings, uvs, mat, np.array(cols), rows)
def giant(seed, l, h=29., r0=.62):
    """The tallest tree: fins at the foot, a bare pillar, far up a wide roof of leaves with ropes hanging from it."""
    s = Plant(seed); R = s.R; ln = polar(R.uniform(0, 6.28)) * .9; H = h * .66; t = np.linspace(0, 1, 9); P = np.stack([ln[0] * t ** 1.5, 3.6 + (H - 3.6) * t, ln[2] * t ** 1.5], 1); P += np.outer(np.sin(t * 5.) * .12, polar(1.)); rad = r0 * (1 - .38 * t); rad[0] *= .84; buttress(s, 6, r0, 0, 2.7, l, 4.6); s.tube(P, rad, 'j_bark', 14, (.95, 0, .3, 1), k=.8); tips, inner = [], []; top = P[-1]; c = top + UP * h * .10
    for i in range(7):
        a = i * 2.39996 + R.normal(0, .2); y = P[-1 - (i % 3 == 0) * 2]; e = y + polar(a, .55 + R.normal(0, .12)) * h * R.uniform(.20, .27); Q = limb(s, y - UP * .3, e, r0 * .40, r0 * .13, l); tips.append(e); inner.append(Q[len(Q) // 2])
        for j in range(3): b = Q[len(Q) // 2]; e2 = b + polar(a + (j - 1) * .95 + R.normal(0, .15), .40 + R.normal(0, .25)) * h * R.uniform(.12, .19); limb(s, b, e2, r0 * .20, r0 * .05, l, n=4); tips.append(e2)
    crown(s, l, tips, ('small', 'medium', 'small', 'medium', 'droop'), 2.7, 1.30, 12, c - UP * h * .16, up=.35); climb(s, np.vstack([[0, 0, 0], P]), np.concatenate([[r0], rad]), 3.2, 15., l, .55, .04, 1.2); lianas(s, l, inner + tips[:8], 9); curtain(s, inner + tips[:10], 9, l); perches(s, P, rad, (5.2, 7.9, 11.5), l, 1.25); [perch(s, q + UP * .15, UP + R.normal(0, .3, 3), l, 1.3) for q in inner[::2]]; return s
def fig(seed, l, h=20.):
    """Strangler fig: a net of roots that has swallowed another tree."""
    s = Plant(seed); R = s.R; H = h * .55; n = 11; tw = R.uniform(1.4, 2.2)
    for i in range(n):
        a = i * 2 * pi / n; m = 9; t = np.linspace(0, 1, m); w = (1 if i % 2 else -1) * tw * (.5 + .4 * R.random()); r = .58 - .18 * t + 1.5 * np.exp(-t * 9) * R.uniform(.5, 1.1); P = np.stack([np.cos(a + w * t) * r, -.25 + (H + .25) * t, np.sin(a + w * t) * r], 1); P += R.normal(0, .03, P.shape); P[0, 1] -= .5; rr = np.linspace(.17, .13, m) * R.uniform(.75, 1.25) + .06 * np.exp(-t * 8); s.feet += [[round(float(v), 2) for q in (k, k + 1) for g in range(6) for v in P[q] + polar(g * pi / 3) * rr[q]] for k in (0, 1)]; s.tube(P, rr, 'j_root', 7, (.85, 0, .45, 1), k=.75)
    s.tube([(0, -.2, 0), (0, H * .5, 0), (0, H, 0)], [.50, .40, .34], 'j_root', 8, (.30, 0, .4, 1), k=.6); tips, inner = [], []; top = V(0, H - .3, 0); c = top + UP * h * .12
    for i in range(8):
        a = i * 2.39996; e = top + polar(a, .62 + R.normal(0, .15)) * h * R.uniform(.26, .36); Q = limb(s, top, e, .24, .08, l, 'j_root'); tips.append(e); inner.append(Q[len(Q) // 2])
        for j in range(2): b = Q[len(Q) // 2]; e2 = b + polar(a + (j * 2 - 1) * .9, .35 + R.normal(0, .2)) * h * R.uniform(.14, .22); limb(s, b, e2, .11, .03, l, 'j_root', n=4); tips.append(e2)
    crown(s, l, tips, ('medium', 'big', 'medium', 'small'), 2.2, 1.05, 10, c - UP * 1.8, up=.3)
    for i in range(6): p = inner[i] + V(0, -.1, 0); q = V(p[0] * 1.05, -2., p[2] * 1.05); s.tube(curve(p, q, R.normal(0, .12, 3), 5), R.uniform(.03, .08), 'j_root', 5, (.8, 0, .3, 1), k=1.2)  # roots that have reached the ground
    curtain(s, inner + tips, 12, l); perches(s, [(0, 0, 0), (0, H, 0)], [.7, .55], (3.6, 6.1), l, 1.15); [perch(s, q + UP * .12, UP, l, 1.1) for q in inner[1::3]]; return s
def canopy(seed, l, h, cells, size, forks=4, r0=.22, wide=.27, low=.60, per=8, vine=3, climbs=True, up=.4, flatc=0.):
    """A tree of the middle storey: a thin crooked trunk that forks high up."""
    s = Plant(seed); R = s.R; ln = polar(R.uniform(0, 6.28)) * h * .06; H = h * low; t = np.linspace(0, 1, 8); P = np.stack([ln[0] * t ** 1.4, -.3 + (H + .3) * t, ln[2] * t ** 1.4], 1); P += np.outer(np.sin(t * pi * 2.2) * h * .008, polar(R.uniform(0, 6.28))); rad = r0 * (1 - .40 * t) + r0 * 1.0 * np.exp(-np.maximum(P[:, 1], 0) / .30); s.tube(P, rad, 'j_bark', 10, (.95, 0, .35, 1), k=.8); tips, inner = [], []; top = P[-1]; c = top + UP * h * .14
    for i in range(forks):
        a = i * 2.39996 + R.normal(0, .25); e = top + polar(a, .85 - flatc + R.normal(0, .12)) * h * wide * R.uniform(.85, 1.15); Q = limb(s, top - UP * .25 * i, e, r0 * .48, r0 * .16, l); tips.append(e); inner.append(Q[len(Q) // 2])
        for j in range(2): b = Q[len(Q) // 2]; e2 = b + polar(a + (j * 2 - 1) * .95 + R.normal(0, .2), .45 - flatc + R.normal(0, .2)) * h * wide * R.uniform(.55, .85); limb(s, b, e2, r0 * .24, r0 * .06, l, n=4); tips.append(e2)
    tips.append(top + UP * h * .16); limb(s, top, tips[-1], r0 * .4, r0 * .1, l); crown(s, l, tips, cells, size, size * .45, per, c - UP * h * .07, up=up)
    if climbs: climb(s, P, rad, .1, h * .45, l, .8, .025, .75)
    if h > 13: perches(s, P, rad, (h * .30, h * .47), l, .95)
    if vine: lianas(s, l, inner + tips, vine)
    return s
def sapling(seed, l, h=5.2, cells=('big', 'droop', 'big')):
    """Young tree reaching for the light: a thin stem with big leaves in layers."""
    s = Plant(seed); R = s.R; ln = polar(R.uniform(0, 6.28)) * .5; t = np.linspace(0, 1, 6); P = np.stack([ln[0] * t ** 1.5, -.15 + (h + .15) * t, ln[2] * t ** 1.5], 1); s.tube(P, .052 * (1 - .75 * t), 'j_bark', 6, (.9, 0, .2, 1), sway=t * t * .25, k=1.2); n = 19
    for i in range(n): q = .26 + .74 * i / (n - 1); b = np.array([np.interp(q, t, P[:, c]) for c in range(3)]); a = i * 2.39996 + R.normal(0, .2); z = R.uniform(1.05, 1.45) * (1.18 - .45 * q); s.thin(i, (.65, 1.22, 1), (.65, 1.2, 1)); s.card(cells[i % len(cells)], b, nz(polar(a, .30 + .85 * smooth((q - .8) * 5) + R.normal(0, .15))), z, UP * .9 + R.normal(0, .2, 3), 7, 1.05, (.10 + .2 * q, .85), (.55, 1.), np.array([b[0], b[1] - 1.2, b[2]]), 1., puff=.25)
    return s
# ================================================================ undergrowth
def taro(seed, l, h=1.25, cell=('taroA', 'taroA', 'taroB'), n=8, size=.78):
    """Elephant ears: big hearts on long stalks, nodding."""
    s = Plant(seed); R = s.R; x0, x1, y0, y1 = 70 / 512, 508 / 512, 120 / 512, 392 / 512
    for i in range(n): a = i * 2.39996 + R.normal(0, .2); q = i / n; e = polar(a, 1.32 - .85 * q) * h * R.uniform(.8, 1.1) * (1 - .22 * q); P = curve((0, 0, 0), e, UP * .12 * q, 5); s.thin(i, (.76, 1.08, 1.08), (.76, 1.08, 1.08)); s.tube(P, np.linspace(.021, .010, len(P)), 'j_bamboo', 5, (.65, .12, 0, 1), sway=np.linspace(0, .25, len(P)), k=.35, v0=.1); L = size * R.uniform(.7, 1.12); d = polar(a + R.normal(0, .2), R.uniform(-.75, -.15) if q > .15 else .1); s.strip(cell[int(R.integers(len(cell)))], e - d * L * .28, d, L, L * .62, 4, CUP, .75, x0, x1, R.normal(0, .25), (.22, .55), 0. if R.random() < .93 else .5, (.9, 1), (y0, y1))
    return s
def monstera(seed, l):
    s = Plant(seed); R = s.R
    for i in range(9): a = i * 2.39996 + R.normal(0, .2); q = i / 9; e = polar(a, 1.25 - .95 * q) * R.uniform(.7, 1.15); s.tiny(); s.tube(curve((0, 0, 0), e, UP * .12, 4), [.014, .012, .010, .008], 'j_bamboo', 3, (.6, .12, 0, 1), k=.35, v0=.1); L = R.uniform(.50, .72); d = polar(a, R.uniform(-.6, .1)); s.thin(i, (.67, 1.15, 1.06), (.67, 1.15, 1.06)); s.strip('monstera', e - d * L * .22, d, L, L * .74, 4, CUP, .7, 52 / 512, 500 / 512, R.normal(0, .3), (.2, .5), 0, (.9, 1), (92 / 512, 420 / 512))
    return s
def fern(seed, l, n=15, L=.95, el=1.2):
    s = Plant(seed); R = s.R
    for i in range(n): a = i * 2.39996 + R.normal(0, .15); q = i / n; f = L * R.uniform(.75, 1.12); s.thin(i, (.62, 1.04, 1.36), (.62, 1.04, 1.3)); s.strip('fern', polar(a) * .03, polar(a, el - .85 * q), f, f * .27, 5, HANG, 1.5 - .3 * q, roll=R.normal(0, .15), sway=(.02, .6), ao=(.5, 1), dry=.8 * (R.random() < .05), curl=R.normal(0, .25))
    return s
def nest(seed, l):
    """Bird's nest fern: a cup of long shining straps."""
    s = Plant(seed); R = s.R; n = 17
    for i in range(n): a = i * 2.39996; q = i / n; L = R.uniform(.75, 1.05); s.thin(i, (.65, 1.02, 1.42), (.6, 1, 1.4)); s.strip('strapA', polar(a) * .05, polar(a, 1.25 - .80 * q), L, L * .165, 5, FOLD, 1.15, roll=R.normal(0, .12), sway=(.01, .35), ao=(.45, 1), dry=(0., .7) if R.random() < .12 else 0., curl=R.normal(0, .15))
    return s
def ginger(seed, l, flowers=True, h=1.9):
    """Tall leaning stems with a row of leaves on both sides; red flowers low between them."""
    s = Plant(seed); R = s.R
    for i in range(9):
        a = i * 2.39996; o = polar(a) * .22 * np.sqrt(i / 9); H = h * R.uniform(.65, 1.05); ln = polar(a + R.normal(0, .3)) * H * R.uniform(.18, .42); m = 5; t = np.linspace(0, 1, m); P = o + np.outer(t ** 2, ln) + np.outer(t * H * (1 - .12 * t), UP); P[0, 1] -= .12; s.thin(i, (.67, 1, 1), (.67, 1, 1)); on = s.k[0][0]; s.tube(P, .013 * (1.2 - .7 * t), 'j_bamboo', 4, (.75, 0, 0, 1), sway=.3 * t * t, k=.35, v0=.1); k = 10; sd = nz(np.cross(ln, UP))
        for j in range(k): q = .24 + .76 * (j + .5) / k; b = np.array([np.interp(q, t, P[:, c]) for c in range(3)]); g = 1 if j % 2 else -1; d = nz(sd * g * .8 + nz(ln) * .55 + UP * (.42 + .3 * q)); L = R.uniform(.40, .58) * 1.1; s.thin(j, (.6 * on, 1.22, 1.15), (.6 * on, 1.22, 1.1)); s.strip('strapA', b, d, L, L * .24, 3, FOLD, .95, sway=(.3 * q * q, .55), ao=(.65, 1), roll=g * .3)
    s.only()
    if flowers:
        for i in range(3): a = R.uniform(0, 6.28); d = nz(UP + polar(a) * .35); s.card('heliconia', polar(a) * .12 + UP * .25, d, R.uniform(.55, .75), polar(a + .5), 6, .15, (.1, .3), (.9, 1), flat=1., wide=.5, dome=0)
    return s
def bush(seed, l, cells, h=1.35, n=13, spread=.42, blossom=None, flat=1.):
    s = Plant(seed); R = s.R; c = UP * h * .30
    for i in range(n): a = i * 2.39996 + R.normal(0, .2); q = np.sqrt((i + .3) / n); e = polar(a, 1.45 - 1.0 * q); z = h * R.uniform(.62, .80); b = polar(a) * q * h * spread * .55 + UP * h * (.32 * (1 - q) + .02); s.tiny(); s.tube([(0, 0, 0), b + e * z * .1], [.012, .007], 'j_bark', 3, (.5, 0, 0, 1), k=1.5); s.thin(i, (.6, 1.24, 1), (.6, 1.15, 1)); s.card(cells[i % len(cells)], b, e, z, UP * .9 + polar(a) * .5 + R.normal(0, .3, 3), 7, .6, (.08, .55), (.45, 1.), c, flat, puff=.4)
    s.only()
    if blossom:
        for i in range(9): a = R.uniform(0, 6.28); e = polar(a, R.uniform(.25, 1.35)); p = c + e * h * R.uniform(.58, .72); w = R.uniform(.11, .15); s.card(blossom, p - np.cross(side_of(e), e) * -w * .5, np.cross(side_of(e), e) * -1, w, e, 6, .05, (.4, .5), (1, 1), flat=1., dome=-.10)
    return s
def kunai(seed, l, h=1.75, n=9, w=.62):
    s = Plant(seed); R = s.R
    for i in range(n): a = i * 2.39996; o = polar(a) * .42 * np.sqrt((i + .2) / n); s.thin(i, (.5, 1.08, 1.3), (.45, 1, 1.3)); s.card('tuft', o - UP * .12, nz(UP + polar(a) * .10 + R.normal(0, .07, 3)), h * R.uniform(.72, 1.12), polar(R.uniform(0, 6.28)), 6, .35, (.02, 1.), (.38, 1.), -UP * .9, 0., w, .85, 0.)
    return s
def sprout(seed, l, kind=0):
    """Small things that cover the floor."""
    s = Plant(seed); R = s.R
    if kind == 0: [s.strip('taroA' if R.random() < .7 else 'taroB', e - polar(a, -.3) * L * .28, polar(a, -.3), L, L * .62, 2, FOLD, .4, 70 / 512, 508 / 512, R.normal(0, .3), (.1, .4), 0, (.9, 1), (120 / 512, 392 / 512)) for i in range(6) for a in [i * 2.4] for L in [R.uniform(.13, .26)] for e in [polar(a, R.uniform(.5, 1.3)) * R.uniform(.12, .34)]]
    if kind == 1: [s.strip('fern', V(0, 0, 0), polar(i * 2.4, 1.0 - .1 * i), R.uniform(.28, .45), .11, 3, FROND1, 1.2, sway=(0, .4), ao=(.6, 1)) for i in range(7)]
    if kind == 2: [s.card('broad', polar(i * 2.1) * .03, polar(i * 2.1, .9), R.uniform(.34, .5), UP, 6, .6, (.05, .4), (.5, 1), -UP * .2, 1., puff=.3) for i in range(4)]
    if kind == 3: [s.strip('strapA', polar(i * 2.4) * .02, polar(i * 2.4, 1.1 - .08 * i), R.uniform(.24, .42), .062, 3, FOLD, 1.2, sway=(0, .4), ao=(.5, 1)) for i in range(9)]
    return s
def mossline(s, P, W, n, sw=0.):
    """A fringe of moss and little ferns along a line."""
    R = s.R; P = np.asarray(P, float)
    for i in range(n): t = R.uniform(.03, .97); k = t * (len(P) - 1); j = min(len(P) - 2, int(k)); b = P[j] + (P[j + 1] - P[j]) * (k - j); d = nz(P[j + 1] - P[j]); a = R.normal(0, .75); u = turn(UP, d, a); L = R.uniform(.5, .9); x = R.uniform(0, .75); c = b + u * W * .88; w = turn(d, u, R.normal(0, .35)); s.thin(i, (.4, 1.2, 1)); h = u * L * .27; g = s.k[0][0]; q = ([nz(np.cross(w, u) + UP)] * 2,) * 2, [[uv('mossy', x + e, v) for e in (0, .25)] for v in (0, 1)], [[(.6, 0, 0, 1)] * 2, [(1, .3, 0, 1)] * 2]; sheet = lambda g: [[c + (w * e * L / 2 + h * v) * g for e in (-1, 1)] for v in (0, 1)]; s.here() and s.grid('leaf', (sheet(1), *q), (0, 1), (sheet(g), *q), (0, 1), (0, 1), [0, 1], c, False, None if g else c)
    s.whole()
def log(seed, l, L=7.5, r=.42):
    """A fallen giant, long overgrown."""
    s = Plant(seed); R = s.R; n = 9; t = np.linspace(0, 1, n); P = np.stack([(t - .5) * L, r * .62 + np.sin(t * 3) * .06, np.sin(t * 4 + 1) * .12], 1); rad = r * (1.06 - .22 * t) * (1 + .05 * np.sin(t * 17)); s.tube(P, rad, 'j_bark', 14, (.85, 0, 1., 1), k=.7, cap=True); s.tube(P[:2][::-1] * [[1, 1, 1], [1.0, 1, 1]], [rad[1] * .55, rad[0] * .97], 'j_root', 10, (.22, 0, 0, 1), k=.7); s.tiny(); e = P[0]
    for i in range(9): a = i * .7; q = polar(0); d = V(0, np.cos(a), np.sin(a)); s.tube([e + d * r * .9, e + d * r * 1.0 - V(R.uniform(.1, .45), 0, 0)], [.05, .008], 'j_root', 3, (.6, 0, 0, 1), k=1.5)  # torn wood
    s.whole()
    for i in range(2): k = R.uniform(.3, .8); b = np.array([np.interp(k, t, P[:, c]) for c in range(3)]); a = R.uniform(.3, 2.8); s.tube([b, b + V(R.normal(0, .2), np.sin(a), np.cos(a)) * .75], [.10, .06], 'j_bark', 6, (.9, 0, .8, 1), cap=True)
    mossline(s, P, r * .92, 26); return s
def liana(seed, l, span=7.):
    """A rope between two trees, sagging."""
    s = Plant(seed); R = s.R; m = 13; t = np.linspace(0, 1, m); P = np.stack([(t - .5) * span, -4 * t * (1 - t) * span * .24, np.sin(t * 7) * .12], 1); sw = np.sin(t * pi) * .5; s.tube(P, .03 + .008 * np.sin(t * 20), 'j_root', 6, (.85, 0, .4, 1), sway=sw, k=1.6); ribbon(s, 'vine', P, .6, V(0, 1, .2), sw, 1.9); s.only(); ribbon(s, 'vine', P, .6, V(0, -.3, 1), sw, 1.9); curtain(s, [P[i] for i in range(3, 10)], 4, l)
    return s
def rootfoot(seed, l):
    """Roots that crawl over the floor."""
    s = Plant(seed); R = s.R
    for i in range(7):
        a = i * .9 + R.normal(0, .2); L = R.uniform(1.6, 3.2); n = 7; t = np.linspace(0, 1, n); w = R.normal(0, .5); P = np.stack([np.cos(a + w * t) * L * t, .10 - .17 * t + .05 * np.sin(t * 9 + i), np.sin(a + w * t) * L * t], 1); s.tube(P, .10 * (1 - .8 * t) + .012, 'j_root', 6, (.8, 0, .7, 1), k=.9)
    return s
# the fan's picture stands on its stalk, which points left in the atlas: turn it upright
def fan_uv():
    a = np.load(os.path.join(TMP, 'fan.npz'))['a']; np.savez_compressed(os.path.join(TMP, 'fanU.npz'), a=np.rot90(a, 1)); CELLS['fanU'] = CELLS['fan']; old = globals()['uv']
    def uv2(cell, x, y): return old('fan', y, 1 - x) if cell == 'fanU' else old(cell, x, y)
    globals()['uv'] = uv2
KINDS = {  # name: (builder, height, trunk radius, far = metres at which the simple version takes over, gone = metres at which it is no longer drawn (0 = picture of it), how much the whole plant bends in the wind)
    'cocoA': (lambda l: palm(101, l, 11.5, 3.4, 23, 4.7), 14.5, .17, 30, 0, .9), 'cocoB': (lambda l: palm(102, l, 14.5, 1.2, 24, 4.9), 18, .17, 32, 0, 1.), 'cocoC': (lambda l: palm(103, l, 1.3, .25, 17, 4.0, .15, False, 2, 1.42, 1.25, low=-.05), 5.2, .16, 18, 0, .2), 'cocoD': (lambda l: palm(104, l, 8.0, 5.0, 21, 4.4), 11, .16, 28, 0, .7),
    'giant': (lambda l: giant(111, l), 32, .72, 38, 0, .15), 'fig': (lambda l: fig(112, l), 21, .62, 32, 0, .1), 'canopyA': (lambda l: canopy(113, l, 17, ('medium', 'small', 'medium', 'big'), 2.0, 5, .24, .25, .60, 9, 4), 18, .24, 28, 0, .3), 'canopyB': (lambda l: canopy(114, l, 13.5, ('small',), 2.2, 5, .20, .36, .56, 7, 3, up=.55, flatc=.32), 14, .2, 26, 0, .3), 'canopyC': (lambda l: canopy(115, l, 11, ('droop', 'medium', 'droop'), 1.7, 4, .15, .25, .58, 8, 2), 12, .15, 24, 0, .5),
    'sapling': (lambda l: sapling(121, l), 5.8, .05, 15, 0, .5), 'saplingB': (lambda l: sapling(122, l, 3.6, ('medium', 'big', 'droop')), 4.2, .04, 13, 0, .4), 'treefern': (lambda l: treefern(123, l), 4.3, .13, 16, 0, .2), 'banana': (lambda l: banana(124, l), 4.2, .12, 16, 0, .4), 'bamboo': (lambda l: bamboo(125, l), 11, .5, 22, 0, .6), 'pandanus': (lambda l: pandanus(126, l), 4.6, .1, 15, 0, .2), 'areca': (lambda l: areca(127, l), 4.4, .12, 15, 0, .4),
    'fanpalm': (lambda l: fanpalm(131, l), 1.7, 0, 11, 55, .1), 'taro': (lambda l: taro(132, l), 1.6, 0, 11, 55, .1), 'taroS': (lambda l: taro(133, l, .75, ('taroA', 'taroB'), 7, .5), 1.0, 0, 9, 42, .1), 'monstera': (lambda l: monstera(134, l), 1.3, 0, 10, 48, .1), 'fern': (lambda l: fern(135, l), .85, 0, 9, 42, .1), 'fernB': (lambda l: fern(136, l, 19, 1.35, 1.32), 1.25, 0, 11, 50, .1), 'nest': (lambda l: nest(137, l), .9, 0, 10, 45, .05), 'ginger': (lambda l: ginger(138, l), 2., 0, 12, 60, .3),
    'bushA': (lambda l: bush(141, l, ('broad',), 1.5, 13, .42, 'hibiscus'), 1.6, 0, 12, 60, .1), 'bushB': (lambda l: bush(142, l, ('droop', 'medium'), 1.25, 14, .5, 'white'), 1.4, 0, 11, 55, .1), 'bushC': (lambda l: bush(143, l, ('big', 'medium'), 1.9, 15, .45), 2., 0, 13, 65, .1), 'kunai': (lambda l: kunai(144, l), 1.85, 0, 10, 70, .1), 'kunaiS': (lambda l: kunai(145, l, .85, 6, .8), .8, 0, 8, 42, .1),
    'sproutA': (lambda l: sprout(151, l, 0), .4, 0, 6, 26, 0), 'sproutB': (lambda l: sprout(152, l, 1), .4, 0, 6, 26, 0), 'sproutC': (lambda l: sprout(153, l, 2), .4, 0, 6, 26, 0), 'sproutD': (lambda l: sprout(154, l, 3), .4, 0, 6, 26, 0),
    'log': (lambda l: log(161, l), 1., 0, 18, 110, 0), 'liana': (lambda l: liana(162, l), .4, 0, 18, 80, 0), 'roots': (lambda l: rootfoot(163, l), .2, 0, 14, 60, 0),
}
DIRECT = {'fanpalm'}  # its simple version has every leaf already
SPLIT = {'giant': 13., 'fig': 8.5, 'canopyA': 9.2, 'canopyB': 6.6, 'canopyC': 5.6, 'cocoA': 8.6, 'cocoB': 11., 'cocoD': 6.}  # above this height a tree is a crown, which the game leaves out when it is not in the picture
def make(name):
    """All versions of one kind."""
    global LV, PART, SPLITS, TOL; fn, h, tr, far, gone, flex = KINDS[name]; o = []; SPLITS, TOL = SPLIT.get(name, 1e9), .0028 * far
    for LV, PART in (((0, 'direct'), (1, 'simple')) if name in DIRECT else ((0, 'detailed'), (1, 'middle'), (1, 'later'), (1, 'simple'))) + (((2, 'shadow'),) if h > .7 else ()):
        pl = fn(0)
        if PART != 'later': o.append((pl.m, pl.feet)); continue
        for mat, d in pl.m.items(): mid = o[-1][0][mat]; assert all(len(a) == len(b) for a, b in zip(mid[0], d[0])) and len(mid[0]) == len(d[0]), (name, mat); mid[6] = d[0]
    if name in DIRECT: o.insert(1, None)
    elif size(o[1]) <= size(o[2]) * 1.65: o[1:3] = [None, o[1]]  # the middle version is hardly dearer and has every leaf: it does the work of both
    return o
def size(v): return sum(len(f) for d in v[0].values() for f in d[4])
def when(name, made, far):
    """How far away the middle and the simple version take over. A change is seen less from further off, but every metre costs triangles: this is where the leaf surface that moves (m2 times m) and the triangles saved weigh the same for all kinds."""
    have = [v for v in made[:3] if v]; r = []
    for v, w in zip(have, have[1:]):
        m = 0.
        for d in v[0].values():
            p, f, to = (np.concatenate(d[c]) for c in (0, 4, 6)); a = np.linalg.norm(np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]), axis=1) / 2; m += float((a * np.linalg.norm(to - p, axis=1)[f].mean(1)).sum())
        r.append(60 * (m / max(size(v) - size(w), 1)) ** .25)
    r[0] = max(r[0], far * .7, NEAR.get(name, 0)); return [round(q, 1) for q in (r[0], max(LATE.get(name, r[-1]), r[0] / .6) if len(r) > 1 else r[0])]
NEAR = {'areca': 15.5, 'fanpalm': 15}  # they reach right over the paths
LATE = {'kunai': 30}  # there are hundreds of them
def write():
    head, blob = [], bytearray(); tot = 0; names = sorted(KINDS, key=lambda n: -KINDS[n][1])
    with Pool(4, fan_uv) as pool: made = dict(zip(names, pool.imap(make, names)))
    for name, (fn, h, tr, far, gone, flex) in KINDS.items():
        SPLITS = SPLIT.get(name, 1e9)
        lods = []; say = []
        for l, v in enumerate(made[name]):
            parts = []; n = 0; stuff = v[0] if v else {}
            for mat, (p, no, t, c, f, _, to, at) in stuff.items():
                if name not in ('liana', 'log', 'logB', 'logC', 'plate', 'twigs', 'boughs', 'roots'): c = [np.c_[a[:, :1] * (.50 + .50 * smooth((b[:, 1:2] + .1) / min(1.1, h * .35))), a[:, 1:]] for a, b in zip(c, p)]  # darker where it meets the ground
                P, NO, T, C, F, TO, AT = (np.concatenate(x) for x in (p, no, t, c, f, to, at)); up = AT[F][:, :, 1].min(1) > SPLITS if l < 3 else np.zeros(len(F), bool); tone = np.modf(np.abs(np.sin(AT @ V(12.99, 78.23, 37.72))) * 437.58)[0]  # a leaf belongs to the crown or the foot as a whole, and has its own green
                for top in (0, 1):
                    f = F[up == bool(top)]
                    if not len(f): continue
                    use, f = np.unique(f, return_inverse=True); f = f.reshape(-1, 3); p, no, t, c, at, w = P[use], NO[use], T[use], C[use], TO[use], tone[use]; v = len(p); k = max(1e-3, np.abs(p).max(), np.abs(at).max()); q = lambda a, d: (blob.extend(b'\0' * (-len(blob) % 4)), o := len(blob), blob.extend(np.ascontiguousarray(a, d).tobytes()))[1]; m = 1. if mat == 'leaf' else 64.  # leaves: places in the atlas; bark repeats
                    if mat != 'leaf': t = t - np.floor(t.min(0))
                    parts.append(dict(m=mat, v=v, i=len(f) * 3, k=round(float(k), 5), u=m, w=top, p=q(np.round(np.c_[p / k, np.zeros(v)] * 32767), '<i2'), n=q(np.round(np.c_[no, w] * 127), 'i1'), t=q(np.round(np.clip(t / m, 0, 1) * 65535), '<u2'), c=q(np.round(np.clip(c, 0, 1) * 255), 'u1'), a=q(np.round(np.c_[at / k, np.zeros(v)] * 32767), '<i2') if l < 2 else -1, x=q(f.ravel(), '<u2' if v < 65536 else '<u4'))); n += len(f)
            lods.append(parts); say.append(n)
        head.append(dict(n=name, h=h, r=tr, far=far, on=when(name, made[name], far), gone=gone, flex=flex, feet=made[name][0][1], lods=lods)); tot += sum(say); print('%-9s' % name, ' / '.join('%4d' % q for q in say), 'triangles')
    j = json.dumps(head, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(OUT, 'wb').write(b'JGL1' + struct.pack('<I', len(j)) + j + bytes(blob)); print('wrote', os.path.getsize(OUT) // 1024, 'kB', tot, 'triangles')
if __name__ == '__main__': write()
