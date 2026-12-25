"""Digital clay: soft shapes given as distance fields, grown together and turned into meshes. X right, Y forward, Z up, metres."""
import numpy as np, openvdb as vdb
F = np.float32
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
_lat = np.random.default_rng(5).random((64, 64, 64)).astype(F) * 2 - 1
def noise(x, y, z, seed=0):
    """Smooth noise, -1..1, one bump per unit."""
    x, y, z = x + seed * 7.13, y + seed * 3.71, z + seed * 5.37; i, j, k = np.floor(x).astype(np.int32), np.floor(y).astype(np.int32), np.floor(z).astype(np.int32); u, v, w = x - i, y - j, z - k; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); w = w * w * (3 - 2 * w); i &= 63; j &= 63; k &= 63; a, b, c = (i + 1) & 63, (j + 1) & 63, (k + 1) & 63; L = _lat
    return ((L[i, j, k] * (1 - u) + L[a, j, k] * u) * (1 - v) + (L[i, b, k] * (1 - u) + L[a, b, k] * u) * v) * (1 - w) + ((L[i, j, c] * (1 - u) + L[a, j, c] * u) * (1 - v) + (L[i, b, c] * (1 - u) + L[a, b, c] * u) * v) * w
def fbm(x, y, z, seed=0, n=3): return sum(noise(x * 2 ** i, y * 2 ** i, z * 2 ** i, seed + i) * .5 ** i for i in range(n))
def ridge(x, y, z, seed=0): return 1 - 2.2 * np.abs(noise(x, y, z, seed) + .35 * noise(x * 2.1, y * 2.1, z * 2.1, seed + 3))
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def cap(P, a, b, ra, rb=None, flat=1.0, ax=None):
    """Tapered capsule. flat squashes it along the axis ax."""
    rb = ra if rb is None else rb; x, y, z = P; d = [b[i] - a[i] for i in range(3)]; q = [x - a[0], y - a[1], z - a[2]]; t = np.clip((q[0] * d[0] + q[1] * d[1] + q[2] * d[2]) / (d[0] ** 2 + d[1] ** 2 + d[2] ** 2 + 1e-9), 0, 1); e = [q[i] - t * d[i] for i in range(3)]
    if ax is not None: e[ax] = e[ax] / flat
    return np.sqrt(e[0] ** 2 + e[1] ** 2 + e[2] ** 2) - (ra + (rb - ra) * t)
def ell(P, c, r): x, y, z = (P[0] - c[0]) / r[0], (P[1] - c[1]) / r[1], (P[2] - c[2]) / r[2]; k = np.sqrt(x * x + y * y + z * z) + 1e-6; g = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2) + 1e-6; return k * (k - 1) / g
def rot(P, c, r):
    """Points seen from a turned frame at c. r = degrees round x, y, z."""
    x, y, z = P[0] - c[0], P[1] - c[1], P[2] - c[2]; a, b, g = [-np.radians(q) for q in r]; x, y = x * np.cos(g) - y * np.sin(g), x * np.sin(g) + y * np.cos(g); x, z = x * np.cos(b) + z * np.sin(b), -x * np.sin(b) + z * np.cos(b); y, z = y * np.cos(a) - z * np.sin(a), y * np.sin(a) + z * np.cos(a); return x, y, z
def box(P, c, h, r=.005, turn=None):
    x, y, z = rot(P, c, turn) if turn else (P[0] - c[0], P[1] - c[1], P[2] - c[2]); a, b, e = np.abs(x) - h[0] + r, np.abs(y) - h[1] + r, np.abs(z) - h[2] + r; return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2 + np.maximum(e, 0) ** 2) + np.minimum(np.maximum(a, np.maximum(b, e)), 0) - r
def loft(P, rows, p=2.3):
    """Body with oval cross sections. rows: (z, half width, half depth, y of the middle), from the top down."""
    x, y, z = P; R = np.array(sorted(rows), F); q = lambda i: np.interp(z, R[:, 0], R[:, i]).astype(F); a, b, c = q(1), q(2), q(3); k = (np.abs(x / a) ** p + np.abs((y - c) / b) ** p) ** (1 / p); d = (k - 1) * np.minimum(a, b) * .97; return np.maximum(d, np.maximum(R[0, 0] - z, z - R[-1, 0]))
class Clay:
    """Region of space at a given fineness. shape(f, fold) returns (points, quads)."""
    def __init__(s, lo, hi, h): s.lo, s.h = np.array(lo, F), h; n = [int(np.ceil((b - a) / h)) + 1 for a, b in zip(lo, hi)]; s.P = np.meshgrid(*[np.arange(k, dtype=F) * h + a for k, a in zip(n, lo)], indexing='ij')
    def shape(s, f, fold=None, post=None, reach=.03):
        d = f(s.P).astype(F)
        if fold: m = np.abs(d) < reach; q = [c[m] for c in s.P]; d[m] -= fold(q).astype(F)
        if post: d = post(s.P, d).astype(F)
        for ax in range(3): d[tuple([0 if i == ax else slice(None) for i in range(3)])] = s.h; d[tuple([-1 if i == ax else slice(None) for i in range(3)])] = s.h
        g = vdb.FloatGrid(1.0); g.copyFromArray(d); p, q = g.convertToQuads(0.0); return p.astype(F) * s.h + s.lo, q
