"""The second generation of hands: grown from distance fields with the bones, pads, tendons, creases and nails of a real hand.
Same joints and same rest pose as hands.py, so every hold that was worked out for the weapons keeps fitting.
Right hand at rest: wrist at the origin, fingers along +Y, palm facing -Z, thumb towards -X."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from hands import *
import openvdb as vdb, random
mm = .001
def spl(xs, ys):
    """Smooth curve through points that never overshoots (monotone cubic)."""
    xs = np.array(xs, float); ys = np.array(ys, float); h = np.diff(xs); d = np.diff(ys) / h; m = np.zeros(len(xs)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(xs) - 1): m[i] = 0 if d[i - 1] * d[i] <= 0 else 3 * (h[i - 1] + h[i]) / ((2 * h[i] + h[i - 1]) / d[i - 1] + (h[i] + 2 * h[i - 1]) / d[i])
    def f(x):
        x = np.clip(x, xs[0], xs[-1]); i = np.clip(np.searchsorted(xs, x) - 1, 0, len(h) - 1); t = (x - xs[i]) / h[i]
        return ((1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h[i] * m[i + 1]).astype(np.float32)
    return f
# Along a finger, in joints: 0 knuckle, 1 and 2 the joints, 3 the last bone's end, TIP the end of the flesh. Half width, height of the back, depth of the pad, in mm for the middle finger.
TIP = 3.31
FW = spl([-.4, 0, .3, .6, .9, 1, 1.15, 1.5, 1.85, 2, 2.3, 2.65, 2.95, 3.14, 3.25, TIP], [10.6, 10.6, 9.9, 9.5, 9.8, 9.9, 9.6, 8.9, 8.9, 8.9, 8.6, 8.3, 7.2, 5.3, 3.3, .3])
FD = spl([-.4, 0, .3, .6, .9, 1, 1.15, 1.5, 1.85, 2, 2.3, 2.65, 2.95, 3.14, 3.25, TIP], [8.8, 9.2, 8.5, 8.2, 8.8, 8.9, 8.2, 7.4, 7.5, 7.3, 6.4, 5.9, 4.9, 3.4, 2.0, .2])
FP = spl([-.4, 0, .25, .5, .8, 1, 1.15, 1.5, 1.82, 2, 2.25, 2.55, 2.85, 3.1, 3.24, TIP], [10.4, 10.6, 10.8, 10.5, 9.4, 8.7, 9.3, 9.8, 8.7, 8.2, 9.3, 9.8, 8.7, 5.9, 3.4, .3])
# the same for the thumb, in metres along it
TW = spl([0, 20, 36, 43, 52, 66, 78, 86, 96, 105, 111, 115], [12, 12.8, 12.2, 12.0, 11.0, 10.6, 11.0, 11.0, 10.4, 8.2, 5.2, .3])
TBK = spl([0, 20, 43, 55, 66, 78, 88, 98, 106, 111, 115], [9.5, 10.2, 11.0, 9.2, 8.5, 9.2, 7.1, 6.1, 4.3, 2.4, .2])
TP = spl([0, 20, 43, 55, 66, 78, 90, 99, 107, 112, 115], [13, 14, 11.4, 10.5, 10.3, 9.2, 10.4, 9.6, 6.6, 3.8, .3])
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
class Field:
    """Distances on a grid; every shape only touches the box it can reach."""
    def __init__(s, lo, hi, vox): s.lo = np.array(lo, np.float32); s.vox = vox; s.n = np.ceil((np.array(hi) - s.lo) / vox).astype(int) + 1; s.f = np.full(s.n, .03, np.float32)
    def add(s, fn, lo, hi, k, sub=False):
        a = np.clip(np.floor((np.array(lo) - k - .004 - s.lo) / s.vox).astype(int), 0, s.n); b = np.clip(np.ceil((np.array(hi) + k + .004 - s.lo) / s.vox).astype(int) + 1, 0, s.n)
        if np.any(b <= a): return
        sl = tuple(slice(i, j) for i, j in zip(a, b)); ax = [s.lo[i] + np.arange(a[i], b[i], dtype=np.float32) * s.vox for i in range(3)]; X, Y, Z = np.meshgrid(*ax, indexing='ij'); d = fn(X, Y, Z).astype(np.float32); s.f[sl] = -smin(-s.f[sl], d, k) if sub else smin(s.f[sl], d, k)
    def tubes(s, a, b, ra, rb, k, flat=1.0):
        """A bone with flesh: from a to b, radius from ra to rb; flat squeezes it in height."""
        a = np.array(a, np.float32); b = np.array(b, np.float32); r = max(ra, rb); q = b - a; L = float(q @ q)
        def fn(X, Y, Z): t = np.clip(((X - a[0]) * q[0] + (Y - a[1]) * q[1] + (Z - a[2]) * q[2]) / L, 0, 1); return np.sqrt((X - a[0] - t * q[0]) ** 2 + (Y - a[1] - t * q[1]) ** 2 + ((Z - a[2] - t * q[2]) / flat) ** 2) - (ra + (rb - ra) * t)
        s.add(fn, np.minimum(a, b) - r, np.maximum(a, b) + r, k)
    def egg(s, c, r, k, ax=None, sub=False):
        """Ellipsoid; ax = three directions."""
        c = np.array(c, np.float32); r = np.array(r, np.float32); A = np.eye(3, dtype=np.float32) if ax is None else np.array([V(v).normalized()[:] for v in ax], np.float32)
        def fn(X, Y, Z): p = [(X - c[0]) * v[0] + (Y - c[1]) * v[1] + (Z - c[2]) * v[2] for v in A]; k0 = np.sqrt(sum((p[i] / r[i]) ** 2 for i in range(3))); k1 = np.sqrt(sum((p[i] / r[i] ** 2) ** 2 for i in range(3))); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
        m = max(r); s.add(fn, c - m, c + m, k, sub)
    def sheet(s, A, B, C, r, k):
        """Rounded triangle: the skin between thumb and hand."""
        A, B, C = (np.array(q, np.float32) for q in (A, B, C)); ba, cb, ac = B - A, C - B, A - C; n = np.cross(ba, ac)
        def fn(X, Y, Z):
            P = np.stack([X, Y, Z], -1); pa, pb, pc = P - A, P - B, P - C; dot = lambda u, v: np.sum(u * v, -1)
            ins = (np.sign(dot(np.cross(ba, n), pa)) + np.sign(dot(np.cross(cb, n), pb)) + np.sign(dot(np.cross(ac, n), pc))) < 2
            e = lambda e_, p: (lambda w: dot(w, w))(e_ * np.clip(dot(p, np.broadcast_to(e_, p.shape)) / (e_ @ e_), 0, 1)[..., None] - p); return np.sqrt(np.where(ins, np.minimum(np.minimum(e(ba, pa), e(cb, pb)), e(ac, pc)), dot(pa, np.broadcast_to(n, pa.shape)) ** 2 / (n @ n))) - r
        s.add(fn, np.minimum(np.minimum(A, B), C) - r, np.maximum(np.maximum(A, B), C) + r, k)
    def limb(s, o, d, side, back, s0, s1, wf, df, pf, k, n=2.25, to=lambda q: q):
        """Generalised finger: half width, back and pad change along it. to() turns metres along it into the profiles' own measure."""
        o, d, side, back = (np.array(V(q)[:], np.float32) for q in (o, d, side, back)); e0, e1 = o + d * s0, o + d * s1
        def fn(X, Y, Z):
            p = (X - o[0], Y - o[1], Z - o[2]); S = p[0] * d[0] + p[1] * d[1] + p[2] * d[2]; t = p[0] * side[0] + p[1] * side[1] + p[2] * side[2]; h = p[0] * back[0] + p[1] * back[1] + p[2] * back[2]; q = to(np.clip(S, s0, s1)); w = wf(q) * mm; hh = np.where(h > 0, df(q), pf(q)) * mm; g = (np.abs(t / w) ** n + np.abs(h / hh) ** n) ** (1 / n); r = (g - 1) * np.minimum(w, hh); r = np.where(g > 1, np.minimum(r, (g - 1) / np.maximum(g, 1e-6) * np.sqrt(t * t + h * h)), r); over = np.maximum(S - s1, s0 - S); return np.where(over > 0, np.sqrt(np.maximum(r, 0) ** 2 + over ** 2), r)
        s.add(fn, np.minimum(e0, e1) - .016, np.maximum(e0, e1) + .016, k)
    def mesh(s, name):
        g = vdb.FloatGrid(.03); g.copyFromArray(s.f, tolerance=0); p, q = g.convertToQuads(isovalue=0.0); p = p * s.vox + s.lo; me = bpy.data.meshes.new(name); me.from_pydata([], [], []); me.vertices.add(len(p)); me.vertices.foreach_set('co', p.astype(np.float32).ravel()); me.loops.add(len(q) * 4); me.polygons.add(len(q)); me.loops.foreach_set('vertex_index', q[:, ::-1].astype(np.int32).ravel()); me.polygons.foreach_set('loop_start', np.arange(len(q), dtype=np.int32) * 4); me.update(calc_edges=True); me.validate(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        c = sum((V(q.center).dot(q.normal) * q.area for q in me.polygons), 0.0)
        if c < 0: me.flip_normals()
        return o
def fgeo(k):
    """Of finger k: start, direction, sideways, metres -> joints, size against the middle finger."""
    p, L, r, sp = FINGERS[k]; d = V((-math.sin(rad(sp)), math.cos(rad(sp)), 0)); side = V((d.y, -d.x, 0)); c = np.array([0, L[0], L[0] + L[1], sum(L)]); end = sum(L) + .0077 * r[2] / .0100
    to = lambda S: np.interp(S, [-.4 * L[0], 0, c[1], c[2], c[3], end], [-.4, 0, 1, 2, 3, TIP]).astype(np.float32); return V(p), d, side, to, r[0] / .0121, end, c
BACK = V((0, 0, 1))
def grow(vox=.0006, arm=-.075, fat=0.0):
    """The whole hand as one smooth surface. arm = where it stops towards the elbow; fat = thickness of a glove."""
    F = Field((-.118, arm - .004, -.062), (.058, .214, .046), vox); W = [(-.0135, .008, .0015), (-.0045, .006, .0032), (.0055, .006, .0030), (.0145, .008, .0008)]
    # wrist and forearm: flat ellipse that grows rounder towards the elbow
    ww = spl([-.31, -.2, -.12, -.06, -.02, .012, .03], [42, 42.5, 36.5, 30, 28.2, 29.5, 27]); wz = spl([-.31, -.2, -.12, -.06, -.02, .012, .03], [38, 37, 30, 22.5, 19.2, 18.2, 14])
    def fore(X, Y, Z): w = ww(Y) * mm; h = wz(Y) * mm; g = np.sqrt((X / w) ** 2 + ((Z + .0005) / h) ** 2); r = (g - 1) * np.minimum(w, h); return np.maximum(r, Y - .03)
    F.add(fore, (-.05, arm, -.045), (.05, .03, .045), .012)
    for k in range(4):
        p, d, side, to, z, end, c = fgeo(k); F.tubes(W[k], p + V((0, -.004, -.0005)), .0112, .0098 * z + .0004, .009, .92)
    F.egg((.000, .052, -.0055), (.0375, .048, .0125), .010); F.egg((.0245, .034, -.0100), (.0135, .034, .0125), .009, ((1, -.08, 0), (.08, 1, 0), (0, 0, 1)))
    F.egg(TB + TD * .019 + V((.004, .000, -.0045)), (.0140, .0300, .0150), .009, (TX, TD, TZ))
    F.tubes((-.0315, .0925, -.0075), (.0300, .0850, -.0085), .0092, .0088, .007)
    F.sheet((-.026, .030, -.007), TB + TD * .046 + TX * 0 + V((.003, .003, .001)), V(FINGERS[0][0]) + V((-.003, -.006, -.002)), .0058, .010)
    F.egg((-.0375, .056, -.0050), (.0100, .024, .0095), .009, ((1, .35, 0), (-.35, 1, 0), (0, 0, 1)))
    F.limb(TB, TD, TX, TZ, .012, .115, TW, TBK, TP, .010, 2.2, lambda q: q * 1000)
    for k in range(4):
        p, d, side, to, z, end, c = fgeo(k); f = lambda q, g=None, z=z: q * z
        F.limb(p, d, side, BACK, -.012, end, lambda q, z=z: FW(q) * z, lambda q, z=z: FD(q) * z, lambda q, z=z: FP(q) * (.35 + .65 * z), .0045, 2.3, to); F.egg(p + V((0, -.001, .0035)), (.0072 * z, .0085, .0072), .006)
        if k: a = V(FINGERS[k - 1][0]); m = (a + p) / 2; F.tubes(m + V((-.004, .0135, -.0052)), m + V((.004, .0125, -.0052)), .0062, .0062, .0060)
    F.egg((.0225, -.010, .0105), (.0085, .0105, .0080), .010)  # the bone on the outside of the wrist
    if fat: F.f -= fat
    return F
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def arr(o, what='co'):
    n = len(o.data.vertices); a = np.zeros(n * 3, np.float32); (o.data.vertices if what == 'co' else o.data.vertices).foreach_get('co' if what == 'co' else 'normal', a); return a.reshape(-1, 3)
def noises(P, f, seed=0.0, sc=(1, 1, 1)): return np.array([noise.noise(V((x * f * sc[0] + seed, y * f * sc[1], z * f * sc[2]))) for x, y, z in P], np.float32)
def lane(P, pts, n=14):
    """Distance of every point to a soft line through pts, and how far along it lies (0..1)."""
    C = np.array(curve(pts, n), np.float32); best = np.full(len(P), 1e9, np.float32); at = np.zeros(len(P), np.float32)
    for i in range(len(C) - 1): a, b = C[i], C[i + 1]; q = b - a; t = np.clip((P - a) @ q / (q @ q), 0, 1); d = np.linalg.norm(P - a - t[:, None] * q, axis=1); w = d < best; best[w] = d[w]; at[w] = (i + t[w]) / (len(C) - 1)
    return best, at
def weights(P):
    """Which joints move each point: soft over every joint, shared in the skin between the fingers, nowhere a jump."""
    st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); n = len(P); D = np.zeros((n, len(NAMES))); y = P[:, 1]; ix = NAMES.index; share = np.zeros((n, 4)); S = np.zeros((n, 4)); C = []
    for k in range(4):
        p, d, side, to, z, end, c = fgeo(k); q = P - np.array(p[:]); s = q @ np.array(d[:]); S[:, k] = s; C.append(c); share[:, k] = 1 / np.maximum(np.linalg.norm(q - np.clip(s, 0, end)[:, None] * np.array(d[:]), axis=1), .002) ** 6
    q = P - np.array(TB[:]); s = q @ np.array(TD[:]); dt = np.linalg.norm(q - np.clip(s, .030, .115)[:, None] * np.array(TD[:]), axis=1); share /= share.sum(1, keepdims=True) + 1 / np.maximum(dt, .002)[:, None] ** 6; up = np.clip(P[:, 2] / .012, -1, 1); fing = np.zeros(n)
    for k, f in enumerate('imrp'):
        s = S[:, k]; c = C[k]; a = st(s, -.011 + .003 * up, .013 + .003 * up) * share[:, k]; b1 = st(s, c[1] - .0075, c[1] + .0065); b2 = st(s, c[2] - .0060, c[2] + .0055); D[:, ix(f + '1')] = a * (1 - b1); D[:, ix(f + '2')] = a * b1 * (1 - b2); D[:, ix(f + '3')] = a * b1 * b2; fing += a
    q = P - np.array(TB[:]); s = q @ np.array(TD[:]); dt = np.linalg.norm(q - np.clip(s, 0, .115)[:, None] * np.array(TD[:]), axis=1); h = np.linalg.norm(P - np.stack([np.clip(P[:, 0], -.022, .03), np.clip(y, .0, .1), np.zeros(n)], 1), axis=1); near = 1 / np.maximum(dt - .003, .002) ** 4; far = 1 / np.maximum(h - .003, .002) ** 4; a = st(s, .0, .040) * near / (near + far) * (1 - fing); b1 = st(s, .043 - .009, .043 + .008); b2 = st(s, .078 - .0075, .078 + .0065); D[:, ix('t1')] = a * (1 - b1); D[:, ix('t2')] = a * b1 * (1 - b2); D[:, ix('t3')] = a * b1 * b2; D[:, 0] = np.clip(1 - fing - a, 0, 1)
    k = st(y, .014, -.040); D *= (1 - k)[:, None]; e = st(y, ELBOW.y + .07, ELBOW.y - .07); D[:, ix('fore')] = k * (1 - e); D[:, ix('upper')] = k * e
    I = np.argsort(-D, axis=1)[:, :4]; W = np.take_along_axis(D, I, 1); W /= W.sum(1, keepdims=True); W[W < .02] = 0; W /= W.sum(1, keepdims=True); return I, W
def posed(ob, pose, H, side, name='posed'):
    """Copy bent into a pose, for pictures."""
    n = len(ob.data.vertices); P = np.zeros(n * 3, np.float32); ob.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3); I, W = weights(P); M = pose_mats(pose); A = np.array([np.array((H @ (MIR if side == 'L' else I4())) @ M[k]) for k in NAMES]); Q = np.concatenate([P, np.ones((n, 1))], 1); O = np.einsum('nk,nkij,nj->ni', W, A[I], Q)[:, :3]; q = ob.copy(); q.data = ob.data.copy(); q.name = name; q.data.vertices.foreach_set('co', O.astype(np.float32).ravel()); q.matrix_world = I4(); bpy.context.scene.collection.objects.link(q)
    if side == 'L': q.data.flip_normals()
    q.data.update(); return q
TONES = {  # skin, its red, its shade in the folds, the pale over bones and tendons
    'light': dict(c=(.470, .270, .192), red=(.500, .188, .135), deep=(.215, .075, .048), pale=(.520, .335, .245), vein=(.345, .235, .200), nail=(.500, .272, .205), tip=(.56, .42, .33)),
    'east': dict(c=(.452, .272, .176), red=(.470, .200, .128), deep=(.200, .078, .046), pale=(.510, .335, .228), vein=(.335, .235, .180), nail=(.480, .278, .196), tip=(.55, .43, .32)),
    'sun': dict(c=(.402, .216, .138), red=(.430, .160, .105), deep=(.180, .064, .040), pale=(.445, .270, .180), vein=(.300, .190, .150), nail=(.450, .245, .180), tip=(.54, .41, .32)),
    'brown': dict(c=(.300, .160, .092), red=(.330, .130, .080), deep=(.130, .048, .028), pale=(.360, .205, .125), vein=(.225, .140, .095), nail=(.400, .225, .155), tip=(.50, .38, .28))}
def detail(o, tone='light', dirt=.6):
    """Knuckle folds, creases, veins, tendons, nails: moved for real on the fine hand, with their colours."""
    P = arr(o); N = arr(o, 'no'); K = np.zeros(len(P), np.float32); T_ = TONES[tone]; col = np.ones((len(P), 4), np.float32); col[:, :3] = T_['c']; gl = np.zeros(len(P), np.float32); ex = lambda x: np.exp(-x * x)
    def mix(c, w): w = np.clip(w, 0, 1)[:, None]; col[:, :3] = col[:, :3] * (1 - w) + np.array(c, np.float32) * w
    n1 = noises(P, 60); n2 = noises(P, 170, 9.); n3 = noises(P, 480, 3.); up = N[:, 2]; pal = np.clip(-up * 1.4, 0, 1)
    mix(T_['red'], .30 * pal * (P[:, 1] > .0)); mix(T_['red'], .22 * np.clip(n1 + .1, 0, 1)); mix(T_['pale'], .25 * np.clip(-n1, 0, 1))
    # tendons fan out from the middle of the wrist, veins wander over them
    for k in range(4): p = V(FINGERS[k][0]); d, a = lane(P, [(.001 + .0035 * (k - 1.5), .012, .02), (p.x * .62, .050, .02), (p.x, p.y - .006, .018)]); w = (up > .35) * np.clip((up - .35) * 3, 0, 1) * np.clip(a * 6, 0, 1) * np.clip((1 - a) * 5, 0, 1); dx = np.abs(d * d - np.clip(P[:, 2] - .02, -1, 1) ** 2) ** .5; K += w * ex(dx / .0021) * .00055; mix(T_['pale'], w * ex(dx / .0018) * .22)
    for pts, amp in (([(-.012, -.030, .02), (-.010, .010, .02), (-.017, .036, .018), (-.021, .062, .016), (-.0215, .084, .014)], .00055), ([(.014, -.032, .02), (.012, .006, .02), (.006, .030, .02), (.0005, .055, .018), (.000, .082, .016)], .00060), ([(.006, .030, .02), (.016, .048, .017), (.0205, .066, .015), (.0215, .082, .013)], .00050), ([(-.017, .036, .018), (-.009, .047, .02), (.0005, .055, .018)], .00040), ([(-.030, .028, .012), (-.022, .030, .016), (-.017, .036, .018)], .0004)):
        pts = [V(q) for q in pts]; Q = P.copy(); Q[:, 2] = 0; d, a = lane(Q, [(q.x, q.y, 0) for q in pts]); d = d + .0006 * n2; w = np.clip((up - .3) * 3, 0, 1); K += w * ex(d / .00125) * amp; mix(T_['vein'], w * ex(d / .0012) * .38)
    def folds(S, t, back, wd, at, offs, amp, wide, bend, both=0):
        """Folds across a finger: at = where, offs = (mm along, strength), bend = how much they curve."""
        for off, st in offs: c = at + off * mm + bend * (t / wd) ** 2 * mm * (1 if off >= 0 else -1) + .00035 * n2; w = np.clip((back - .15) * 2.2, 0, 1) * np.clip(1.25 - np.abs(t / wd), 0, 1); yield w * ex((S - c) / (wide * mm)) * st * amp * mm
    for k in range(5):
        th = k == 4
        if th: p, d, side, bk, z, end, c = TB, TD, TX, TZ, 1.0, .115, np.array([0, .043, .078, .107]); wd = .0108
        else: p, d, side, to, z, end, c = fgeo(k); bk = BACK; wd = .0095 * z
        p, d, side, bk = (np.array(q[:], np.float32) for q in (p, d, side, bk)); S = (P - p) @ d; t = (P - p) @ side; h = (P - p) @ bk; back = N @ bk; mine = (np.abs(t) < .0145 * z) & (np.abs(h) < .0165) & (S > (.028 if th else .010)) & (S < end + .004)
        J1, J2 = c[1], c[2]
        for w in folds(S, t, back, wd, J1 if not th else J2, ((-5.2, .5), (-3.1, .8), (-1.2, 1), (.9, 1), (3.0, .8), (5.0, .45)), .34, .50, 1.0): w = w * mine; K -= w; mix(T_['deep'], w / .00034 * .30)
        if not th:
            for w in folds(S, t, back, wd, J2, ((-2.2, .6), (-.6, 1), (1.0, .9), (2.5, .5)), .24, .38, .6): w = w * mine; K -= w; mix(T_['deep'], w / .00024 * .22)
        kn = ex((S - (J2 if th else J1)) / .0085) * np.clip(back, 0, 1) * mine; mix(T_['red'], kn * .50); mix(T_['red'], ex((S - (J1 if th else J2)) / .006) * np.clip(back, 0, 1) * mine * .30); K += kn * .0003
        for at, off, st in ((J1 if not th else J2, (-1.3, 1.1), 1), (J2 if not th else J1, (0,) if not th else (-2, 1.5), .9), *(((.0215 * z + .001, (-1.2, 1.4), .75),) if not th else ())):
            for o_ in off: w = ex((S - at - o_ * mm - .0004 * n2) / .00062) * np.clip((-back - .05) * 2.5, 0, 1) * mine * st; w = w * np.clip(.62 + .9 * n1 + .5 * n2, .15, 1); K -= w * .00052; mix(T_['deep'], w * .34)
        mix(T_['red'], np.clip((S - c[2] - .008) / .012, 0, 1) * mine * .34 * (.35 + .65 * np.clip(-back + .5, 0, 1)))
        # nail
        n0, n1_ = c[2] + (c[3] - c[2]) * .60, end - .0034; sc_, ln = (n0 + n1_) / 2, (n1_ - n0) / 2; nw = (.0076 if th else .0061 * z); u = t / nw; v = (S - sc_) / ln; r = (np.abs(u) ** 3.2 + np.abs(v) ** 3.0) ** (1 / 3.1); on = mine & (back > .12); plate = np.clip((1 - r) / .07, 0, 1) * on; free = plate * np.clip((v - .74) / .08, 0, 1); rim = ex((r - 1.05) / .055) * on * (v < .8); fold = ex((r - 1.24) / .12) * on * (v < .75); K += plate * (.00022 - .00030 * np.abs(u) ** 3) - rim * .00040 + fold * .00028; col[:, :3] = col[:, :3] * (1 - plate[:, None]) + np.array(T_['nail'], np.float32) * plate[:, None]; mix(T_['tip'], plate * ex((v + .98 + .55 * u * u) / .28) * .35); mix(T_['tip'], free * .6); mix(T_['deep'], rim * .60); mix((.075, .050, .034), dirt * .55 * ex((v - .80) / .05) * plate); gl = np.maximum(gl, plate)
    # the three lines of the palm, and the folds at the wrist
    for pts, amp in (([(-.036, .070, -.02), (-.022, .062, -.02), (-.012, .044, -.02), (-.011, .018, -.02)], 1.0), ([(-.037, .073, -.02), (-.014, .064, -.02), (.010, .052, -.02), (.027, .046, -.02)], .8), ([(.036, .066, -.02), (.018, .068, -.02), (-.002, .078, -.02), (-.014, .090, -.02)], .9), ([(-.027, .003, -.02), (.000, -.001, -.02), (.027, .004, -.02)], .6), ([(-.026, -.005, -.02), (.000, -.009, -.02), (.026, -.004, -.02)], .45)): Q = P.copy(); Q[:, 2] = 0; d, a = lane(Q, [(q[0], q[1], 0) for q in pts]); w = ex((d + .0004 * n2) / .00085) * np.clip((-up - .2) * 3, 0, 1) * np.clip(a * 7, 0, 1) * np.clip((1 - a) * 7, 0, 1) * amp; w = w * np.clip(.62 + .9 * n1 + .5 * n2, .15, 1); K -= w * .00070; mix(T_['deep'], w * .36)
    K += .00011 * n3 * (1 - gl) + .00016 * n2 * (1 - gl); mix((.115, .080, .055), dirt * .42 * np.clip(n1 * 1.3 + n2 * .8 - .12, 0, 1)); mix((.10, .066, .044), dirt * .35 * np.clip((-K - .00012) / .0004, 0, 1)); P2 = P + N * K[:, None]; o.data.vertices.foreach_set('co', P2.astype(np.float32).ravel()); col[:, 3] = gl
    a = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', col.ravel()); o.data.update(); return o
def region(P):
    """Where on a glove every point lies: along (u) and round (v), in metres, separately for every finger, the thumb and the hand, the way gloves are made; and the part's number."""
    I, W = weights(P); top = I[np.arange(len(P)), np.argmax(W, axis=1)]; part = np.array([4 if NAMES[i][0] == 't' and NAMES[i] != 'fore' else 'imrp'.index(NAMES[i][0]) if NAMES[i][-1] in '123' and NAMES[i][0] in 'imrp' else 5 for i in range(len(NAMES))])[top]; u = P[:, 1].copy(); th = np.linspace(-math.pi, math.pi, 721); a, c = .043, .0150; step = np.sqrt((a * np.sin(th[:-1])) ** 2 + (c * np.cos(th[:-1])) ** 2) * (th[1] - th[0]); v = np.interp(np.arctan2(P[:, 2] / c, P[:, 0] / a), th, np.concatenate([[0], np.cumsum(step)])).astype(np.float32); t = np.zeros(len(P), np.float32); h = t.copy()
    for k in range(5):
        if k == 4: p, d, side, bk, r = TB, TD, TX, TZ, .0125
        else: p, d, side, to, z, end, c_ = fgeo(k); bk = BACK; r = .0112 * z
        q = P - np.array(p[:]); m = part == k; t_, h_ = q @ np.array(side[:]), q @ np.array(bk[:]); u[m] = (q @ np.array(d[:]))[m]; v[m] = (np.arctan2(h_, t_) * r)[m]; t[m] = t_[m]; h[m] = h_[m]
    return u, v, part, t, h
def gloves(o, kind, tint=None):
    """Turn the grown hand into a glove: knitted wool or leather."""
    P = arr(o); N = arr(o, 'no'); u, v, part, t, h = region(P); n1 = noises(P, 55); n2 = noises(P, 160, 9.); n3 = noises(P, 24, 5.); ex = lambda x: np.exp(-x * x); up = N[:, 2]; col = np.ones((len(P), 4), np.float32); K = np.zeros(len(P), np.float32)
    c = tint or dict(knit=(.165, .166, .170), leather=(.115, .062, .033))[kind]; col[:, :3] = c
    def mix(q, w): w = np.clip(w, 0, 1)[:, None]; col[:, :3] = col[:, :3] * (1 - w) + np.array(q, np.float32) * w
    fold = np.zeros(len(P), np.float32); knuckle = fold.copy()
    for k in range(5):  # it folds inside the joints and stretches over them
        if k == 4: J = (.043, .078); wd = .0115; side, bk = TX, TZ
        else: p, d, side, to, z, end, c_ = fgeo(k); J = (0.0, c_[1], c_[2]); wd = .0105 * z; bk = BACK
        m = part == k; back = N @ np.array(bk[:])
        for i, j in enumerate(J):
            for off, st in ((-3.4, .55), (-.4, 1.0), (2.9, .6)): fold += m * ex((u - j - off * mm - .0011 * n1 - .0004 * n2) / (.0011 if kind == 'leather' else .0017)) * np.clip(.35 - back, 0, 1.2) * st * np.clip(.65 + n2, .1, 1)
            if kind == 'leather':
                for off, st in ((-4.6, .5), (-2.0, .8), (1.0, .9), (3.8, .5)): fold += m * ex((u - j - off * mm - .0012 * n1 - .0005 * n2) / .00075) * np.clip(back, 0, 1) * st * .55 * np.clip(.6 + 1.2 * n2, 0, 1)
            knuckle += m * ex((u - j) / .0075) * np.clip(back, 0, 1)
    if kind == 'knit':
        rib = np.clip((.004 - P[:, 1]) / .006, 0, 1) * (part == 5); K += rib * (np.abs(np.sin(v * math.pi / .0062)) ** .7 - .55) * .0011; K -= fold * .0011; K += n1 * .00035 + n3 * .0005; mix((.52, .52, .51), rib * (np.abs(P[:, 1] + .0235) < .0022)); mix((.52, .52, .51), rib * (np.abs(P[:, 1] + .0310) < .0022)); mix(tuple(x * .55 for x in c), fold * .5); mix(tuple(x * 1.35 for x in c), np.clip(n1 * 1.2, 0, 1) * .4); mix((.30, .30, .30), knuckle * .25)
    else:
        for x0, x1 in ((-.0185, -.0215), (-.0002, -.0005), (.0175, .0195)):  # three stitched lines on the back of the hand
            Q = P.copy(); Q[:, 2] = 0; d, a = lane(Q, [(x0 * .62, .028, 0), (x0 * .85, .052, 0), (x1, .078, 0)]); w = np.clip((up - .3) * 3, 0, 1) * np.clip(a * 8, 0, 1) * np.clip((1 - a) * 8, 0, 1); K += w * (ex(d / .0012) * .00095 - ex((d - .0021) / .0009) * .00035); mix(tuple(q * .45 for q in c), w * ex((d - .0019) / .0008) * .6)
        for k in range(5):  # the seams down both sides of every finger
            m = part == k; r = .0125 if k == 4 else .0112 * fgeo(k)[4]; a = v / r
            for s_ in (.42, math.pi - .42): dd = (a - s_) * r; K += m * (ex(dd / .00075) * .00070 - ex((np.abs(dd) - .0015) / .0007) * .00028); mix(tuple(q * .40 for q in c), m * ex((np.abs(dd) - .0014) / .0006) * .6)
        K -= fold * .0011; K += n1 * .0004 + n3 * .0006 + n2 * .00012; mix(tuple(x * .32 for x in c), np.clip(fold, 0, 1) * .55); mix(tuple(min(1, x * 2.1 + .02) for x in c), knuckle * np.clip(.55 + n2, 0, 1) * .55); mix(tuple(x * 1.5 for x in c), np.clip(n1, 0, 1) * .5); mix(tuple(x * .6 for x in c), np.clip(-n3 * 1.4, 0, 1) * .5); hem = (P[:, 1] < -.004) * (np.abs(P[:, 1] + .0065) < .0009); K -= hem * .0005
    P2 = P + N * K[:, None]; o.data.vertices.foreach_set('co', P2.astype(np.float32).ravel()); o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', col.ravel()); g = np.ones((len(P), 4), np.float32); g[:, 0] = u + .1; g[:, 1] = v + .1; g[:, 2] = (part == 5) & (P[:, 1] < .003); o.data.color_attributes.new('G', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', g.ravel()); o.data.update(); return o
def skin3(o, kind):
    """Paint of a glove: stitches of wool, or the grain of leather."""
    m = bpy.data.materials.new('skin3'); b = NB(m); M_, A_, S_ = (lambda a, c: b.m('MULTIPLY', a, c)), (lambda a, c: b.m('ADD', a, c)), (lambda a, c: b.m('SUBTRACT', a, c)); P = b.n('NewGeometry').outputs['Position']; col = b.n('VertexColor', {'layer_name': 'Col'}).outputs[0]; G_ = b.n('SeparateColor', None, i0=b.n('VertexColor', {'layer_name': 'G'}).outputs[0]).outputs; ao = b.n('AmbientOcclusion', {'samples': 16, 'only_local': True}, Distance=.010).outputs[1]; n1 = b.noise(P, 130, 4); fz = b.noise(P, 2100, 3)
    if kind == 'knit':
        a = M_(b.m('PINGPONG', A_(b.m('DIVIDE', G_[1], .00285), M_(S_(fz, .5), .20)), .5), 2.0); leg = b.m('SINE', M_(a, math.pi)); row = A_(M_(b.m('SINE', A_(M_(G_[0], 6.2832 / .00215), M_(a, 3.6))), .5), .5); st = M_(leg, A_(.45, M_(row, .55))); H = A_(M_(st, 1.5), M_(fz, .55)); col = b.mix(M_(S_(1.0, b.step(st, .05, .62)), .62), col, b.mix(1.0, col, (.30, .30, .31), 'MULTIPLY')); col = b.mix(1.0, col, b.mix(b.noise(P, 900, 2), (.72, .72, .73), (1.30, 1.30, 1.29)), 'MULTIPLY'); rg = A_(.93, M_(S_(fz, .5), .1)); dist, power = .0010, .75
    else:
        cell = b.n('TexVoronoi', {'feature': 'DISTANCE_TO_EDGE'}, Vector=P, Scale=1150).outputs[0]; vo = b.step(cell, 0, .20); H = A_(M_(vo, .5), M_(fz, .35)); col = b.mix(M_(S_(1.0, vo), .28), col, b.mix(1.0, col, (.35, .33, .32), 'MULTIPLY')); col = b.mix(1.0, col, b.mix(n1, (.78, .77, .76), (1.22, 1.22, 1.22)), 'MULTIPLY'); rg = A_(A_(.50, M_(S_(n1, .5), .30)), M_(S_(1.0, vo), .14)); dist, power = .0005, .42
    col = b.mix(M_(S_(1.0, b.step(ao, .30, .92)), .60), col, b.mix(1.0, col, (.25, .24, .23), 'MULTIPLY')); nrm = b.n('Bump', None, Strength=power, Distance=dist, Height=H); em = b.n('Emission'); b.n('OutputMaterial', None, Surface=em); orm = b.n('CombineColor', None, i0=b.step(ao, -.10, .95), i1=rg, i2=0.0); lk = b.t.links
    def use(what):
        if what in ('normal', 'preview'):
            p = b.t.nodes.get('pp') or b.n('BsdfPrincipled', {'name': 'pp'}); lk.new(nrm.outputs[0], p.inputs['Normal']); lk.new(p.outputs[0], b.t.nodes['Material Output'].inputs[0])
            if what == 'preview': b.set(p, 'Base Color', col); b.set(p, 'Roughness', rg); p.inputs['Sheen Weight'].default_value = .4 if kind == 'knit' else 0
        else: lk.new(col if what == 'color' else orm.outputs[0], em.inputs[0]); lk.new(em.outputs[0], b.t.nodes['Material Output'].inputs[0])
    o.data.materials.clear(); o.data.materials.append(m); return use
def light(o, faces):
    """A light copy with about so many triangles."""
    q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); m = q.modifiers.new('d', 'DECIMATE'); m.ratio = faces / max(1, sum(len(p.vertices) - 2 for p in q.data.polygons)); only(q); bpy.ops.object.modifier_apply(modifier='d'); q.data.polygons.foreach_set('use_smooth', [True] * len(q.data.polygons)); return q
def skin2(o):
    """Paint of the fine hand: its own colours, the pattern of the skin, pores."""
    m = bpy.data.materials.new('skin2'); b = NB(m); P = b.n('NewGeometry').outputs['Position']; vc = b.n('VertexColor', {'layer_name': 'Col'}); col = vc.outputs[0]; nail = vc.outputs[1]; ao = b.n('AmbientOcclusion', {'samples': 16, 'only_local': True}, Distance=.010).outputs[1]; n1 = b.noise(P, 130, 4); pore = b.noise(P, 1700, 2); cell = b.n('TexVoronoi', {'feature': 'DISTANCE_TO_EDGE'}, Vector=b.n('Mapping', None, Vector=P, Scale=(1, .62, 1)), Scale=1500).outputs[0]; vo = b.step(cell, 0, .22); sk = b.m('SUBTRACT', 1.0, nail)
    col = b.mix(1.0, col, b.mix(n1, (.84, .80, .78), (1.14, 1.15, 1.15)), 'MULTIPLY'); col = b.mix(b.m('MULTIPLY', b.m('SUBTRACT', 1.0, b.step(ao, .30, .92)), .62), col, (.215, .070, .045)); col = b.mix(b.m('MULTIPLY', b.m('MULTIPLY', b.m('SUBTRACT', 1.0, vo), .10), sk), col, (.24, .10, .068)); H_ = b.m('MULTIPLY', b.m('ADD', b.m('MULTIPLY', vo, .40), b.m('MULTIPLY', pore, .50)), sk); nrm = b.n('Bump', None, Strength=.34, Distance=.0004, Height=H_); em = b.n('Emission'); b.n('OutputMaterial', None, Surface=em); rg = b.m('ADD', b.m('ADD', .50, b.m('MULTIPLY', b.m('SUBTRACT', n1, .5), .26)), b.m('ADD', b.m('MULTIPLY', b.m('SUBTRACT', pore, .5), .16), b.m('MULTIPLY', nail, -.20))); orm = b.n('CombineColor', None, i0=b.step(ao, -.10, .95), i1=rg, i2=b.m('SUBTRACT', 1.0, b.m('MULTIPLY', nail, .6))); lk = b.t.links
    def use(what):
        if what in ('normal', 'preview'):
            p = b.t.nodes.get('pp') or b.n('BsdfPrincipled', {'name': 'pp'}); lk.new(nrm.outputs[0], p.inputs['Normal']); lk.new(p.outputs[0], b.t.nodes['Material Output'].inputs[0])
            if what == 'preview': b.set(p, 'Base Color', col); b.set(p, 'Roughness', rg); p.inputs['Subsurface Weight'].default_value = .12; p.inputs['Subsurface Radius'].default_value = (.006, .002, .001); p.inputs['Subsurface Scale'].default_value = .6
        else: lk.new(col if what == 'color' else orm.outputs[0], em.inputs[0]); lk.new(em.outputs[0], b.t.nodes['Material Output'].inputs[0])
    o.data.materials.clear(); o.data.materials.append(m); return use
def picture(path, frm, to, lens, size=(900, 700), samples=48, sun=((.5, .3, .8), 3.2)):
    """A quick look, lit like outdoors."""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = size; sc.view_settings.view_transform = 'AgX'
    if not bpy.data.lights.get('lk'):
        l = bpy.data.lights.new('lk', 'SUN'); l.energy = sun[1]; l.angle = .02; l.color = (1, .94, .85); q = bpy.data.objects.new('lk', l); sc.collection.objects.link(q); q.rotation_euler = V(sun[0]).to_track_quat('Z', 'Y').to_euler(); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .66, .82, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55; c = bpy.data.cameras.new('cam'); q = bpy.data.objects.new('cam', c); sc.collection.objects.link(q); sc.camera = q
    c = sc.camera; c.data.lens = lens; c.data.clip_start = .01; c.location = frm; c.rotation_euler = (V(to) - V(frm)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = path; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--') + 1]; vox = float(sys.argv[sys.argv.index('--') + 2]) if len(sys.argv) > sys.argv.index('--') + 2 else .0008; reset(); t0 = time.time(); F = grow(vox); o = F.mesh('fine'); print('grown', len(o.data.vertices), round(time.time() - t0, 1)); detail(o); print('detail', round(time.time() - t0, 1)); skin2(o)('preview')
    A = [8, 10, 6, 0, 10, 12, 8, 0, 12, 14, 8, 0, 14, 16, 10, 0, 5, 0, 8, 10]; B = [55, 60, 30, 0, 60, 62, 34, 0, 62, 60, 34, 0, 60, 58, 34, 0, 18, 6, 22, 24]
    o.hide_render = True; a = posed(o, A, I4(), 'R', 'a'); a.hide_render = False; picture(out + '_back.png', (.05, .02, .42), (-.018, .085, 0), 60); picture(out + '_palm.png', (-.10, -.02, -.40), (-.018, .085, 0), 60); picture(out + '_nails.png', (-.03, .30, .20), (-.01, .155, 0), 80)
    a.hide_render = True; q = posed(o, B, I4(), 'R', 'b'); q.hide_render = False; picture(out + '_fist.png', (-.22, .20, .22), (-.015, .075, -.01), 60); print('done', round(time.time() - t0, 1))
