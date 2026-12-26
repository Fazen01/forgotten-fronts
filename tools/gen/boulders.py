"""The boulders of the north: granite blocks the ice left behind, worn round, with broken faces, cracks and ledges.
Each is a distance in every direction from its middle. From that come: a mesh with few triangles (src/render/boulders.json) and a picture of its fine shape seen from above, all directions folded out into a disc
(public/assets/textures/boulders.webp: slope in red and green, how much sky reaches it in blue, how hollow it lies in alpha). render/Boulders.ts puts them together with close-up pictures of granite and moss.
python tools/gen/boulders.py [look]"""
import os, sys, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); T = os.path.join(ROOT, 'public', 'assets', 'textures'); C = 512
nz = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def value3(P, seed):
    """Soft noise in space, -1 to 1."""
    R = np.random.default_rng(seed); G = R.uniform(-1, 1, (32, 32, 32)); I = np.floor(P).astype(int); F = P - I; F = F * F * F * (F * (F * 6 - 15) + 10); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + G[(I[..., 0] + a) % 32, (I[..., 1] + b) % 32, (I[..., 2] + c) % 32] * (F[..., 0] if a else 1 - F[..., 0]) * (F[..., 1] if b else 1 - F[..., 1]) * (F[..., 2] if c else 1 - F[..., 2])
    return o
def fbm(P, seed, n=4, gain=.5): return sum(value3(P * 2 ** i + 7.3 * i, seed + i) * gain ** i for i in range(n))
class Rock:
    def __init__(s, name, seed, half, flat=11, sharp=13, cracks=2, chips=3, tall=False):
        s.name, s.half, s.R = name, np.array(half), np.random.default_rng(seed); R = s.R; s.seed = seed; s.sharp = sharp
        # a sloping top, sides that lean in, some skew faces
        top = nz(np.array([R.normal(0, .22), 1, R.normal(0, .22)])); N = [top]; a0 = R.uniform(0, 6.28); m = flat // 2
        for i in range(m): a = a0 + (i + R.uniform(-.28, .28)) * 6.283 / m; N.append(nz(np.array([np.cos(a), R.uniform(-.05, .38), np.sin(a)])))
        for i in range(flat - m - 1): a = R.uniform(0, 6.28); N.append(nz(np.array([np.cos(a), R.uniform(.5, 1.3), np.sin(a)])))
        s.N = np.array(N); s.h = np.concatenate([[R.uniform(.70, .80)], R.uniform(.70, .92, m), R.uniform(.80, .96, flat - m - 1)])
        s.cr = [(nz(R.normal(0, 1, 3) * np.array([1, .5, 1])), R.uniform(-.25, .25), R.uniform(.006, .012), R.uniform(.018, .034)) for _ in range(cracks)]
        s.chip = [(nz(np.array([R.normal(), R.uniform(0, 1.2), R.normal()])), R.uniform(.83, .93)) for _ in range(chips)]; s.k = np.ones(3)
        D = nz(np.random.default_rng(1).normal(0, 1, (20000, 3))); Q = D * s.r(D)[:, None]; s.k = s.half / np.array([np.abs(Q[:, 0]).max(), Q[:, 1].max(), np.abs(Q[:, 2]).max()])
    def r(s, d, fine=True):
        """How far it is to the surface in direction d."""
        w = d + .10 * np.stack([value3(d * 1.7 + 3, s.seed + 40 + i) for i in range(3)], -1); c = np.maximum(w @ s.N.T, 0) / s.h; v = (c ** s.sharp).sum(-1) + 1.12 ** -s.sharp; r = v ** (-1 / s.sharp)
        for n, h in s.chip: q = np.maximum(d @ n, 1e-3); r = np.minimum(r, h / q * (1 + .035 * value3(d * 5, s.seed + 60)))  # freshly broken faces: flat, with a hard edge
        low = np.clip(-d[..., 1] / .55, 0, 1); r = r * (1 + .30 * low * low * (3 - 2 * low) * np.sqrt(np.maximum(1 - d[..., 1] ** 2, 0)))  # it stands broad in the ground
        r = r * (1 + .060 * fbm(d * 1.6, s.seed + 1, 2) + .028 * fbm(d * 4.5, s.seed + 5, 3))
        if fine:
            P = d * r[..., None]; bed = P @ nz(np.array([.25, 1, .12])) + .05 * value3(P * 2, s.seed + 9); r = r - .020 * np.clip(value3(np.stack([bed * 9, bed * 0, bed * 0], -1), s.seed + 11) * 3, 0, 1) * (.5 + .5 * value3(P * 2.2, s.seed + 12))  # ledges where it split
            for n, c0, w0, dp in s.cr: q = np.abs(P @ n - c0 + .045 * fbm(P * 3, s.seed + 13, 2)); r = r - dp * np.exp(-(q / w0) ** 2) * np.clip(.35 + value3(P * 1.6, s.seed + 15) * 1.6, 0, 1)
            r = r + .010 * fbm(d * 15, s.seed + 20, 4, .62)
        return r
    def at(s, d): return d * s.r(d)[..., None] * s.k
    def picture(s):
        j = (np.arange(C) + .5) / C * 2 - 1; X, Y = np.meshgrid(j / .98, j / .98); q = X * X + Y * Y; f = np.minimum(q, .9995); c = np.sqrt(1 - f); g = np.sqrt(np.maximum(q / np.maximum(f, 1e-9), 1)); d = np.stack([2 * X / g * c, 1 - 2 * f, 2 * Y / g * c], -1); P = s.at(nz(d))
        n = nz(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))); n = np.where(((n * d).sum(-1) < 0)[..., None], -n, n); size = float(s.half.mean()); r = np.linalg.norm(P, axis=-1) / size
        hol = sum(k * (ndi.gaussian_filter(r, w) - r) for w, k in ((3, 1.6), (8, 1.), (22, .55)))  # how far below its surroundings a spot lies
        low = np.clip((P[..., 1] + s.half[1] * .72) / (s.half[1] * .62), 0, 1); low = low * low * (3 - 2 * low); ao = np.clip(1 - np.clip(hol, 0, 1) * 7.5, .25, 1) * (.42 + .58 * low) * (.62 + .38 * np.clip(n[..., 1] * .5 + .75, 0, 1))
        e = n[..., [0, 2]] / np.sqrt(2 * (1 + np.maximum(n[..., 1:2], -.999))); out = np.concatenate([e * .5 + .5, ao[..., None], np.clip(.5 + hol * 9, 0, 1)[..., None]], -1); return out, n
    def mesh(s, count):
        """Corners where they matter most: starts with a few and adds one wherever the surface is furthest off."""
        g = (1 + 5 ** .5) / 2; D = nz(np.array([[a, b * g, 0] for a in (-1, 1) for b in (-1, 1)] + [[0, a, b * g] for a in (-1, 1) for b in (-1, 1)] + [[b * g, 0, a] for a in (-1, 1) for b in (-1, 1)], float)); i = np.arange(5200); y = 1 - 2 * (i + .5) / 5200; a = i * 2.39996323; S = np.stack([np.cos(a) * np.sqrt(1 - y * y), y, np.sin(a) * np.sqrt(1 - y * y)], -1); soft = lambda d: d * s.r(d, False)[..., None] * s.k; Q = soft(S)
        while True:
            F = ConvexHull(D).simplices; V = soft(D); A, B, E = (V[F[:, k]] for k in range(3)); n = np.cross(B - A, E - A); sg = np.sign((n * A).sum(1)); n = n * sg[:, None]; h = (n * A).sum(1); F = np.where(sg[:, None] < 0, F[:, [0, 2, 1]], F)
            if len(D) >= count: break
            da, db, dc = (D[F[:, k]] for k in range(3)); ins = np.minimum.reduce([S @ np.cross(p, q).T for p, q in ((da, db), (db, dc), (dc, da))]); f = ins.argmax(1); rr = h[f] / np.maximum((nz(Q) * n[f]).sum(1), 1e-6); err = np.abs(np.linalg.norm(Q, axis=1) - rr) * np.where(S[:, 1] < -.35, .25, 1.); new = []
            for k in np.argsort(-err): 
                if all(S[k] @ p < .985 for p in new) and (D @ S[k]).max() < .9995: new.append(S[k])
                if len(new) >= min(6, count - len(D)): break
            D = np.vstack([D, new])
        return V, F, float(err.max()) if count > 12 else 0
ROCKS = [('rockA', 21, (.97, .72, .86), 130, {}), ('rockA2', 34, (.90, .66, .97), 130, dict(flat=9, sharp=17, chips=4)), ('rockB', 47, (.68, .53, .55), 90, dict(flat=9, cracks=1)), ('rockC', 58, (1.84, 1.20, 1.76), 190, dict(flat=12, sharp=15, cracks=3, chips=4)), ('rockC2', 75, (1.72, 1.24, 1.86), 190, dict(flat=10, sharp=20, cracks=2, chips=5)), ('tankstone', 82, (.58, .77, .42), 44, dict(flat=9, sharp=22, cracks=0, chips=4, tall=True))]
def main():
    im = np.full((C * 2, C * 4, 4), .5); im[..., 2:] = 1; J = {}
    for i, (name, seed, half, n, o) in enumerate(ROCKS):
        r = Rock(name, seed, half, **o); p, nn = r.picture(); im[(i // 4) * C:(i // 4 + 1) * C, (i % 4) * C:(i % 4 + 1) * C] = p; V, F, e = r.mesh(n); J[name] = dict(cell=[i % 4, i // 4], k=[round(float(v), 4) for v in r.k], p=[round(float(v), 3) for v in V.ravel()], x=F.ravel().tolist()); print(name, len(V), 'corners', len(F), 'triangles, furthest off', round(e, 3), 'reaches', V.min(0).round(2), V.max(0).round(2), 'sky', p[..., 2].mean().round(2))
        if 'look' in sys.argv: l = nz(np.array([.5, .62, .4])); Image.fromarray((np.clip(((nn @ l).clip(0) * .85 + .18) * p[..., 2], 0, 1) ** .6 * 255).astype(np.uint8)).save(os.path.join(sys.argv[sys.argv.index('look') + 1], name + '.png'))
    Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(T, 'boulders.webp'), quality=93, exact=True, method=5); json.dump(J, open(os.path.join(ROOT, 'src', 'render', 'boulders.json'), 'w'), separators=(',', ':')); print(os.path.getsize(os.path.join(T, 'boulders.webp')) // 1024, 'kB')
main()
