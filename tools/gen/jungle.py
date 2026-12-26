"""Paints every leaf of the jungle by hand: colour, shape, slope of the surface and how much sun shines through.
Leaves are painted one over the other ("stamps"), each with its own midrib, veins, fold and tilt, so that light plays over them in the game as over real ones.
python tools/gen/jungle.py [cell ...]   without names: everything, then packs jungle.webp + jungle_n.webp (4096 x 2048)."""
import sys, os, zlib, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.interpolate import splprep, splev
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, '..', '..', 'public', 'assets', 'textures'); TMP = os.path.join(os.environ.get('TEMP', '/tmp'), 'fh', 'jungle'); os.makedirs(TMP, exist_ok=True)
f32 = np.float32
def noise(n, sizes, seed, w=None):
    """Tiling cloudy noise, 0 to 1."""
    r = np.random.default_rng(seed); o = np.zeros((n, n), f32)
    for i, s in enumerate(sizes): a = ndi.gaussian_filter(r.standard_normal((n, n)).astype(f32), s, mode='wrap'); o += a / a.std() * (1 if w is None else w[i])
    lo, hi = np.quantile(o, (.01, .99)); return np.clip((o - lo) / (hi - lo), 0, 1)
SOFT = noise(1024, (60, 22, 8), 1, (1, .8, .5)); FINE = noise(1024, (5, 2, 1), 2, (1, .8, .6)); SPOT = noise(1024, (14, 5), 3)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def catmull(p, n=240, closed=False):
    p = np.array(p, float); tck, _ = splprep(p.T, s=0, per=closed, k=3); return np.stack(splev(np.linspace(0, 1, n), tck), 1)
# shapes: half width along the leaf, 0 to 1
PROF = {
    'lance': lambda t: np.maximum(np.sin(np.pi * np.clip(t, 0, 1) ** .72), 0) ** .85, 'ovate': lambda t: (np.clip(t, 0, 1) ** .42 * np.clip(1 - t, 0, 1) ** .72) / .605, 'drip': lambda t: np.maximum((np.clip(t / .84, 0, 1) ** .45 * np.clip(1 - t / .84, 0, 1) ** .72) / .605, .05 * sm(1.0, .86, t)),
    'strap': lambda t: np.minimum(1, (np.clip(t, 0, 1) * 7 + .18) ** .7) * np.clip((1 - t) * 3.4, 0, 1) ** .62, 'blade': lambda t: np.minimum(1, np.clip(t, 0, 1) * 9 + .35) * np.clip(1 - t, 0, 1) ** .55, 'needle': lambda t: np.minimum(1, np.clip(t, 0, 1) * 6 + .3) * np.clip(1 - t, 0, 1) ** .42,
    'stem': lambda t: 1 - .45 * t, 'pin': lambda t: np.clip(1 - t, 0, 1) ** .5, 'oval': lambda t: np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)), 'blunt': lambda t: (.12 + .88 * np.clip(t, 0, 1) ** .8) * np.clip((1 - t) * 14, 0, 1) ** .5,
}
C3 = lambda *c: np.array(c, f32)
# colours in linear light: dark and light end of what one plant can have, its veins, its stem
PAL = {
    'deep': (C3(.020, .058, .012), C3(.050, .125, .020), C3(.13, .23, .06)), 'mid': (C3(.036, .092, .014), C3(.082, .175, .024), C3(.19, .30, .08)), 'young': (C3(.085, .175, .018), C3(.17, .285, .035), C3(.27, .38, .10)), 'palm': (C3(.034, .085, .015), C3(.080, .150, .024), C3(.20, .26, .08)), 'banana': (C3(.052, .125, .016), C3(.115, .215, .026), C3(.26, .36, .11)),
    'fern': (C3(.034, .098, .012), C3(.086, .190, .022), C3(.10, .12, .03)), 'blue': (C3(.022, .066, .026), C3(.052, .125, .044), C3(.15, .25, .10)), 'grass': (C3(.060, .120, .020), C3(.140, .210, .040), C3(.22, .28, .10)), 'dry': (C3(.13, .080, .032), C3(.33, .225, .105), C3(.36, .27, .15)), 'dead': (C3(.055, .030, .015), C3(.185, .098, .042), C3(.24, .15, .08)),
    'rust': (C3(.15, .045, .018), C3(.32, .115, .040), C3(.34, .20, .08)), 'red': (C3(.26, .012, .010), C3(.62, .055, .020), C3(.75, .28, .04)), 'pink': (C3(.45, .03, .10), C3(.80, .16, .25), C3(.85, .5, .5)), 'white': (C3(.55, .53, .47), C3(.82, .80, .74), C3(.85, .83, .7)), 'wood': (C3(.050, .038, .025), C3(.125, .098, .066), C3(.16, .13, .09)), 'green stem': (C3(.055, .100, .022), C3(.12, .17, .045), C3(.2, .25, .1)), 'moss': (C3(.030, .055, .008), C3(.085, .125, .018), C3(.1, .14, .03)),
}
class Cell:
    """A picture being painted. wrap = it goes on at the left where it ends at the right (and up/down with wrap 2)."""
    def __init__(s, w, h, seed=0, wrap=0): s.w, s.h, s.wrap = w, h, wrap; s.C = np.zeros((h, w, 3), f32); s.A = np.zeros((h, w), f32); s.NX = np.zeros((h, w), f32); s.NY = np.zeros((h, w), f32); s.T = np.zeros((h, w), f32); s.H = np.zeros((h, w), f32); s.R = np.random.default_rng(seed)
    def over(s, X0, Y0, a, col, nx, ny, tr, ao=.45, h=0., blur=3.):
        """Lay a painted piece on top; what lies below gets darker around it and lets less light through."""
        H, W = a.shape
        for oy in ((0,) if s.wrap < 2 else (-s.h, 0, s.h)):
            for ox in ((0,) if not s.wrap else (-s.w, 0, s.w)):
                x0, y0 = X0 + ox, Y0 + oy; xa, ya, xb, yb = max(0, x0), max(0, y0), min(s.w, x0 + W), min(s.h, y0 + H)
                if xa >= xb or ya >= yb: continue
                S = np.s_[ya:yb, xa:xb]; Q = np.s_[ya - y0:yb - y0, xa - x0:xb - x0]; al = a[Q][..., None]
                if ao: sh = ndi.gaussian_filter(a, blur)[Q]; s.C[S] *= (1 - ao * np.clip(sh * 1.25, 0, 1))[..., None]
                was = s.A[S]; s.C[S] = s.C[S] * (1 - al) + col[Q] * al; q = a[Q]; s.NX[S] = s.NX[S] * (1 - q) + nx[Q] * q; s.NY[S] = s.NY[S] * (1 - q) + ny[Q] * q; s.T[S] = s.T[S] * (1 - q) + (tr if np.isscalar(tr) else tr[Q]) * (1 - .62 * was) * q; s.H[S] = np.maximum(s.H[S] * (1 - q), 0) + (h + s.H[S] * .35) * q; s.A[S] = was + (1 - was) * q
    def leaf(s, x, y, ang, L, W, prof='ovate', pal='mid', k=None, tilt=None, bend=0., fold=.35, cup=.25, veins=(9, .9, .16), rib=.055, tr=.85, brown=0., eaten=0., ao=.45, dark=1., h=1., blur=3., stripe=0., age=0.):
        """One leaf. x, y = where it is attached, ang = where it points (0 = right, clockwise), L long, W wide, all in dots. veins: how many pairs, how slanted, how strong."""
        R = s.R; L, W = float(L), float(W); ca, sa = np.cos(ang), np.sin(ang); m = W * .5 + 4; pts = np.array([[t * L, bend * L * t * t] for t in (0, .25, .5, .75, 1)]); px = x + pts[:, 0] * ca - pts[:, 1] * sa; py = y + pts[:, 0] * sa + pts[:, 1] * ca
        X0, X1, Y0, Y1 = int(px.min() - m), int(px.max() + m) + 1, int(py.min() - m), int(py.max() + m) + 1
        if not s.wrap: X0, X1, Y0, Y1 = max(X0, 0), min(X1, s.w), max(Y0, 0), min(Y1, s.h)
        if X1 - X0 < 2 or Y1 - Y0 < 2: return
        gx, gy = np.meshgrid(np.arange(X0, X1, dtype=f32) + .5 - x, np.arange(Y0, Y1, dtype=f32) + .5 - y); u = gx * ca + gy * sa; v = -gx * sa + gy * ca; t = u / L; v = v - bend * L * np.clip(t, 0, 1.2) ** 2; hw = np.maximum(W * .5 * PROF[prof](t), 1e-3); sl = np.clip(v / hw, -1.6, 1.6)
        a = np.clip(hw - np.abs(v) + .5, 0, 1) * np.clip(u + .5, 0, 1) * np.clip(L - u + .5, 0, 1); k = R.random() if k is None else k; ox, oy = R.integers(0, 1024, 2); I = (np.arange(Y0, Y1) + oy) % 1024; J = (np.arange(X0, X1) + ox) % 1024; n1, n2, n3 = SOFT[np.ix_(I, J)], FINE[np.ix_(I, J)], SPOT[np.ix_(I, J)]; c0, c1, cv = PAL[pal]
        base = (c0 + (c1 - c0) * np.clip(k + (n1 - .5) * .7 + (t - .5) * .25, 0, 1)[..., None]) * (.90 + .20 * n2)[..., None]; av = np.abs(v); mid = np.exp(-(v / max(rib * W * .5 * 1., .55)) ** 2 * np.clip(1 + t * 1.6, 1, 3)); base = base + (cv - base) * (mid * .75)[..., None]; nu = np.zeros_like(u); sg = np.tanh(v / 1.6); nv = -sg * fold - sl * cup * 1.6 + 0 * u
        nv += (v / max(rib * W, 1.)) * mid * .55  # the rounded midrib
        n, slant, amp = veins
        if n:
            q = (u - av * slant - .0) / L * n; fr = q - np.floor(q); w1 = np.exp(-(np.minimum(fr, 1 - fr) / .10) ** 2) * sm(0, .25, np.abs(sl) + .12) * sm(1.0, .75, np.abs(sl)); base = base + (cv - base) * (w1 * .34)[..., None]; base *= (1 - .10 * np.sin(np.pi * fr))[..., None] ** -1; d = np.cos(2 * np.pi * fr) * amp * 1.6; nu += -np.sin(2 * np.pi * fr) * amp * 1.5; nv += np.sign(v) * np.sin(2 * np.pi * fr) * amp * .8 * slant; void = d
        if stripe: q = sl * stripe; nv += np.sin(q * np.pi * 2) * .22; base *= (1 + .10 * np.cos(q * np.pi * 2))[..., None]  # long veins of grasses and palms
        edge = sm(.80, 1., np.abs(sl)); base = base * (1 - .22 * edge)[..., None]
        if age: y_ = PAL['dry'][1] * np.array([1.0, .95, .45], f32); g = np.clip(sm(.35, .95, n3 * .7 + edge * .35 + t * .25) * age, 0, 1)[..., None]; base = base * (1 - g) + y_ * g
        if brown: d0 = PAL['dead'][0] + (PAL['dead'][1] - PAL['dead'][0]) * n2[..., None]; g = np.clip(sm(1.25 - brown, 1.45 - brown, t * .75 + n3 * .42 + edge * .28), 0, 1)[..., None]; base = base * (1 - g) + d0 * g; tr = tr * (1 - .6 * g[..., 0])
        if eaten: a = a * (1 - sm(1 - eaten, 1 - eaten + .05, n3 * .8 + n2 * .2) * (np.abs(sl) > .16))
        tl = tilt if tilt is not None else R.normal(0, .22, 2); nx = nu * ca - nv * sa + tl[0]; ny = nu * sa + nv * ca + tl[1]; s.over(X0, Y0, a.astype(f32), base * dark, nx, ny, tr if np.isscalar(tr) else tr, ao, h, blur)
    def stem(s, pts, r0, r1, pal='green stem', k=.5, ao=.35, tr=.08):
        """A round stalk through points."""
        pts = np.array(pts, float)
        for i in range(len(pts) - 1):
            d = pts[i + 1] - pts[i]; L = np.hypot(*d); a = np.arctan2(d[1], d[0]); q = i / max(1, len(pts) - 1); w = 2 * (r0 + (r1 - r0) * q); s.leaf(pts[i][0] - np.cos(a) * w * .2, pts[i][1] - np.sin(a) * w * .2, a, L + w * .4, w, 'stem', pal, k, (0, 0), 0, 0., 1.0, (0, 0, 0), .001, tr, ao=ao, blur=1.5)
    def big(s, ox, oy, S, outline, veins, pal, k=.5, ang=0., quilt=.5, slits=(), holes=(), cup=.2, brown=0., rib=1.0, fine=0.):
        """A big single leaf from its outline and lines of veins; units of S dots, x along the leaf. The surface bulges between the veins."""
        w, h = s.w, s.h; ca, sa = np.cos(ang), np.sin(ang); P = lambda p: (np.array(p, float) @ np.array([[ca, sa], [-sa, ca]])) * S + [ox, oy]; K = 3
        def mask(draw): im = Image.new('L', (w * K, h * K), 0); draw(ImageDraw.Draw(im)); return np.asarray(im.resize((w, h), Image.LANCZOS), f32) / 255
        a = mask(lambda d: d.polygon([tuple(q * K) for q in P(outline)], 255))
        for sl, wd in slits:  # cuts from the edge inward
            q = P(sl); a *= 1 - mask(lambda d: [d.line([tuple(q[i] * K), tuple(q[i + 1] * K)], 255, max(1, int(wd * S * K * (i + 1) / len(q)))) for i in range(len(q) - 1)] + [d.ellipse([*(q[i] * K - wd * S * K * i / len(q) / 2), *(q[i] * K + wd * S * K * i / len(q) / 2)], 255) for i in range(1, len(q))])
        for c, rx, ry, an in holes: th = np.linspace(0, 6.283, 30); e = np.stack([np.cos(th) * rx * np.cos(an) - np.sin(th) * ry * np.sin(an) + c[0], np.cos(th) * rx * np.sin(an) + np.sin(th) * ry * np.cos(an) + c[1]], 1); a *= 1 - mask(lambda d: d.polygon([tuple(q * K) for q in P(e)], 255))
        H = np.zeros((h, w), f32); vein = np.zeros((h, w), f32); near = np.full((h, w), 1e6, f32)
        for line, wd, up in veins:
            q = P(line); im = Image.new('L', (w, h), 255); ImageDraw.Draw(im).line([tuple(z) for z in q], 0, 1); d = ndi.distance_transform_edt(np.asarray(im) > 128).astype(f32); near = np.minimum(near, d / max(.35, up)); g = np.exp(-(d / max(.7, wd * S)) ** 2); H += g * wd * S * .9 * up * rib; vein = np.maximum(vein, g * (.35 + .65 * up))
        bul = near.max() * .5; H += quilt * S * .030 * (1 - np.exp(-near / (S * .030))); n1 = np.roll(SOFT, (int(s.R.integers(1024)), 77), (0, 1))[:h, :w]; n2 = FINE[:h, :w]; n3 = np.roll(SPOT, int(s.R.integers(1024)), 0)[:h, :w]; H += (n1 - .5) * S * .02
        if fine: gx, gy = np.meshgrid(np.arange(w), np.arange(h)); u = ((gx - ox) * ca + (gy - oy) * sa) / S; v = (-(gx - ox) * sa + (gy - oy) * ca) / S; q = (u - np.abs(v) * .25) * fine; H += np.cos(q * 6.283) * .35
        din = ndi.distance_transform_edt(a > .5).astype(f32); H = ndi.gaussian_filter(H, .8); gyy, gxx = np.gradient(H); c0, c1, cv = PAL[pal]; base = (c0 + (c1 - c0) * np.clip(k + (n1 - .5) * .75 + np.clip(near / (S * .05), 0, 1) * .12 - .1, 0, 1)[..., None]) * (.90 + .2 * n2)[..., None]; base = base + (cv - base) * (vein * .62)[..., None]; e = np.exp(-din / (S * .012)); base *= (1 - .3 * e)[..., None]
        if brown: g = np.clip(sm(1.2 - brown, 1.35 - brown, n3 * .55 + np.exp(-din / (S * .05)) * .55 + .1 * n2), 0, 1)[..., None]; base = base * (1 - g) + (PAL['dead'][0] + (PAL['dead'][1] - PAL['dead'][0]) * n2[..., None]) * g
        gx, gy = np.meshgrid(np.arange(w), np.arange(h)); u = ((gx - ox) * ca + (gy - oy) * sa) / S; v = (-(gx - ox) * sa + (gy - oy) * ca) / S; nv = -np.tanh(v * 40) * .18 - v * cup * 2; nu = -(u - .4) * cup; s.over(0, 0, a, base, -gxx * 1.15 + nu * ca - nv * sa, -gyy * 1.15 + nu * sa + nv * ca, .9 - .65 * vein, .45, 1.)
    def save(s, name):
        """Fill the colour outward past the edges, so that small versions of the picture get no dark rims."""
        idx = ndi.distance_transform_edt(s.A < .55, return_distances=False, return_indices=True) if s.A.min() < .55 else None; f = lambda a: a if idx is None else a[idx[0], idx[1]]
        z = 1 / np.sqrt(1 + s.NX ** 2 + s.NY ** 2); srgb = lambda c: np.where(c < .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055); c = np.clip(srgb(f(s.C)), 0, 1); n = np.stack([f(s.NX * z) * .5 + .5, .5 - f(s.NY * z) * .5, np.clip(f(s.T), 0, 1)], -1); np.savez_compressed(os.path.join(TMP, name), c=(c * 255 + .5).astype(np.uint8), a=(np.clip(s.A, 0, 1) * 255 + .5).astype(np.uint8), n=(np.clip(n, 0, 1) * 255 + .5).astype(np.uint8), h=s.H.astype(np.float16)); print(name, s.w, s.h, 'covers %.0f %%' % (s.A.mean() * 100), flush=True)
pi = np.pi
# ---------------------------------------------------------------- the cells: (x, y, w, h) in the atlas and who paints them
def frond(w, h, seed, n, wd, pal, a0=1.28, a1=.38, short=.45, reach=1.0, sag=.10, brown=.12, gap=0., rib=7., stripes=1.5):
    """Feather palm: long narrow leaflets on both sides of a stalk."""
    c = Cell(w, h, seed); R = c.R; y0 = h / 2; jobs = []; x0 = w * .055
    for sg in (-1, 1):
        for i in range(n):
            t = max(0, (i + R.uniform(-.25, .25)) / n); q = max(0, np.sin(np.pi * min(1, .22 + .74 * t) ** .85)) ** .6; an = a0 + (a1 - a0) * t ** 1.15 + R.normal(0, .045); L = (h * .5 / max(.35, np.sin(a0 + (a1 - a0) * .35))) * (short + (1 - short) * q) * reach * R.uniform(.92, 1.05); L = min(L, (h * .49) / max(np.sin(an), .05) * 1.0, (w * .995 - (x0 + (w * .965 - x0) * t)) / max(np.cos(an), .05)); jobs.append((t + R.uniform(-.004, .004), sg, x0 + (w * .965 - x0) * t, an, L))
    c.leaf(0, y0, 0, w * .97, rib * 2, 'stem', 'green stem', .75, (0, 0), 0, 0, .9, (0, 0, 0), .001, .06)
    for t, sg, x, an, L in sorted(jobs): c.leaf(x, y0 + sg * rib * .55 * (1 - .6 * t), sg * an, L, wd * (1.05 - .35 * t) * R.uniform(.88, 1.1), 'needle', pal, np.clip(R.normal(.42, .2), 0, 1), (R.normal(0, .13), sg * R.uniform(-.10, .22)), sg * -sag * R.uniform(.3, 1.6), .42, 0, (0, 0, 0), .10, .88, brown=(R.random() < .45) * R.uniform(.0, 2.2) * brown, ao=.30, blur=2., stripe=stripes, age=(R.random() < .15) * .5)
    c.stem([(0, y0), (w * .3, y0), (w * .6, y0), (w * .96, y0)], rib, 1.2, 'green stem', .9, .2); return c
def fern(w, h, seed, n, m, pal='fern', L0=.94, open_=1.15, lace=.23):
    """Fern: leaflets made of leaflets."""
    c = Cell(w, h, seed); R = c.R; y0 = h / 2; jobs = []
    for sg in (-1, 1):
        for i in range(n):
            t = (i + .5 + R.uniform(-.2, .2)) / n; L = h * .5 * L0 * (np.sin(np.pi * min(1, .26 + .80 * t) ** .85) ** .8) * R.uniform(.93, 1.05); jobs.append((t, sg, w * (.05 + .915 * t), open_ - .50 * t + R.normal(0, .04), max(L, 7)))
    c.leaf(0, y0, 0, w * .97, 9, 'stem', 'wood', .5, (0, 0), 0, 0, .9, (0, 0, 0), .001, .05)
    for t, sg, x, an, L in sorted(jobs, key=lambda j: j[0]):
        a = sg * an; b = -sg * R.uniform(.02, .16); col = np.clip(R.normal(.45 + .25 * t, .14), 0, 1); tl = (R.normal(0, .12), sg * R.uniform(-.05, .25)); mm = max(4, int(m * L / (h * .5))); d = 1.0
        for j in range(mm):
            u = (j + .5) / mm; px, py = u * L, b * L * u * u; X = x + px * np.cos(a) - py * np.sin(a); Y = y0 + px * np.sin(a) + py * np.cos(a); q = L * lace * (1 - u) ** .75 + 2.5; aa = a + np.arctan(2 * b * u)
            for s2 in (-1, 1): c.leaf(X, Y, aa + s2 * 1.05, q, max(2.6, L / mm * 1.12), 'needle' if q > 9 else 'oval', pal, np.clip(col + R.normal(0, .07), 0, 1), (tl[0] + R.normal(0, .07), tl[1] + s2 * .16), 0, .22, .2, (0, 0, 0), .10, .92, ao=.16, blur=1.2)
        c.stem([(x + u * L * np.cos(a) - b * L * u * u * np.sin(a), y0 + u * L * np.sin(a) + b * L * u * u * np.cos(a)) for u in (0, .35, .7, .97)], 1.5, .6, 'green stem', .6, .1)
    c.stem([(0, y0), (w * .4, y0), (w * .95, y0)], 4.2, 1., 'wood', .8, .2); return c
def banana(w, h, seed, torn, pal='banana', brown=.1):
    """Huge paddle leaf. The wind has torn it along its veins, and every piece hangs a little differently."""
    c = Cell(w, h, seed); R = c.R; gx, gy = np.meshgrid(np.arange(w, dtype=f32) + .5, np.arange(h, dtype=f32) + .5); x0, L, y0 = w * .10, w * .885, h / 2; u = gx - x0; v = gy - y0; t = u / L; sg = np.sign(v); av = np.abs(v); hw = np.maximum(h * .478 * np.minimum(1, (np.clip(t, 0, 1) * 6.5 + .10) ** .60) * np.clip((1 - t) * 3.6, 0, 1) ** .58, .001); sl = av / hw; a = np.zeros_like(u); C = np.zeros((h, w, 3), f32); NU = np.zeros_like(u); NV = np.zeros_like(u); c0, c1, cv = PAL[pal]; brn = np.zeros_like(u)
    for side in (-1, 1):
        n = torn + int(R.integers(0, 3)); cut = np.sort(np.concatenate([[0], R.uniform(.05, .97, n), [1.3]])) * L; M = sg == side
        ul = u - av * .30 - (av / (h * .5)) ** 2 * h * .06
        for i in range(n + 1):
            k = R.uniform(-.055, .055); w0, w1 = cut[i], cut[i + 1]; dep = R.uniform(.02, .55) if i else 0; uu = ul + k * av; g0 = np.where(sl > dep, (sl - dep) * R.uniform(1., 7.), 0) if i else 0; IN = M & (uu >= w0 + g0) & (uu < w1); if_ = np.clip(np.minimum(uu - w0 - g0 + .5, w1 - uu + .5), 0, 1) if i else np.clip(w1 - uu + .5, 0, 1); al = np.clip(hw * R.uniform(.955, 1.0) - av + .5, 0, 1) * np.clip(u + .5, 0, 1) * np.where(IN, 1, 0) * np.maximum(if_, sl < dep); tl = R.normal(0, .17); nz = R.uniform(-.12, .22); q = uu / 7.2; fr = q - np.floor(q); q2 = uu / 1.9
            col = (c0 + (c1 - c0) * np.clip(.42 + R.normal(0, .10) + (SOFT[:h, :w] - .5) * .5 + .2 * (1 - sl), 0, 1)[..., None]) * (.93 + .14 * FINE[:h, :w])[..., None]; ve = np.exp(-(np.minimum(fr, 1 - fr) / .16) ** 2); col = col + (cv - col) * (ve * .20)[..., None]; put = al > a; a = np.where(put, al, a); C[put] = col[put]; NU = np.where(put, tl - np.sin(2 * pi * fr) * .17 + np.sin(2 * pi * q2) * .04, NU); NV = np.where(put, side * (nz + sl * .30 - .18), NV); brn = np.where(put, sm(.9, 1.02, sl + (SPOT[:h, :w] - .5) * .22 + brown) * (.5 + .5 * R.random()), brn)
    d0 = PAL['dead'][0] * 1.6 + (PAL['dry'][1] - PAL['dead'][0]) * FINE[:h, :w][..., None]; C = C * (1 - brn[..., None]) + d0 * brn[..., None]; rw = h * .034 * np.clip(1.15 - t, .2, 1.2); rib = np.exp(-(v / rw) ** 2) * (t < .985); C = C + (C3(.30, .40, .14) - C) * (np.clip(rib * 1.4, 0, 1) * .85)[..., None]; NV = NV * (1 - rib) + np.clip(v / rw, -1.5, 1.5) * .55 * rib; NU *= 1 - rib; stalk = np.clip(h * .030 - av + .5, 0, 1) * (u < 6); a = np.maximum(a, stalk); C = np.where((stalk > a * .9)[..., None] & (u < 0)[..., None], C3(.17, .25, .07), C); c.over(0, 0, a.astype(f32), C, NU, NV, .95 - .8 * np.clip(rib * 1.3, 0, 1) - .3 * brn, 0, 1.); return c
TARO = [(1, 0), (.90, .085), (.70, .225), (.46, .345), (.20, .405), (-.04, .385), (-.22, .285), (-.315, .165), (-.315, .075), (-.22, .022), (-.02, .004)]
def halves(o): p = catmull(o, 120); return np.concatenate([p, p[::-1] * [1, -1]])
def bez(a, b, c, n=14): t = np.linspace(0, 1, n)[:, None]; a, b, c = map(np.array, (a, b, c)); return a * (1 - t) ** 2 + 2 * b * t * (1 - t) + c * t * t
def taro(seed, pal, k):
    """Elephant ear: a big heart with the veins running out from where the stalk holds it."""
    c = Cell(512, 512, seed); O = halves(TARO); V = [([(0, 0), (.98, 0)], .0100, 1.)]
    for sg in (-1, 1):
        ends = [(.80, .155), (.62, .270), (.42, .36), (.17, .405), (-.08, .372)]
        for i, e in enumerate(ends): b = (.44 - .13 * i if i < 4 else .0, 0); V.append((bez(b, ((b[0] + e[0]) / 2 + .02, sg * e[1] * .35), (e[0], sg * e[1])), .0062, .8))
        V.append((bez((0, 0), (-.10, sg * .06), (-.26, sg * .20)), .0062, .8))
        for i in range(17): u = -.05 + i * .055; y = .40 * (1 - abs(u - .12) ** 1.6 * 1.05); V.append((bez((u - .10, sg * .02), (u, sg * y * .45), (u + .10, sg * y * .98)), .0026, .32))
    c.big(178, 256, 325, O, V, pal, k, 0, .75, cup=.18, brown=.12); return c
def monstera(seed):
    c = Cell(512, 512, seed); R = c.R; O = halves([(1, 0), (.93, .10), (.76, .27), (.52, .40), (.24, .455), (-.02, .42), (-.20, .31), (-.27, .17), (-.25, .07), (-.16, .02), (0, .003)]); V = [([(0, 0), (.98, 0)], .0110, 1.)]; sl = []; ho = []
    for sg in (-1, 1):
        for i in range(7):
            b = .66 - i * .115; e = [(.90, .15), (.77, .275), (.60, .375), (.40, .435), (.17, .455), (-.05, .41), (-.21, .30)][i]; V.append((bez((max(b, 0), 0), ((max(b, 0) + e[0]) / 2 + .01, sg * e[1] * .40), (e[0], sg * e[1])), .0062, .8))
            if i < 6: f = [(.90, .15), (.77, .275), (.60, .375), (.40, .435), (.17, .455), (-.05, .41), (-.21, .30)][i + 1]; o = np.array([(e[0] + f[0]) / 2 + .0, sg * (e[1] + f[1]) / 2]); bb = max((b + max(b - .115, 0)) / 2, 0); q = R.uniform(.24, .40); s0 = np.array([bb + (o[0] - bb) * q, o[1] * q]); mid = np.array([bb + (o[0] - bb) * .62, o[1] * .60]); sl.append(([s0, (s0 + mid) / 2, mid, (mid + o) / 2, o * 1.0, o + (o - mid) * .5], R.uniform(.040, .062)))
            if i < 5: hx = max(b, 0) - .035; ho.append(((hx + .035, sg * .075), .030, .012, sg * 1.0))
    c.big(150, 256, 345, O, V, 'deep', .62, 0, .8, sl, ho, .22, .0); return c
def fan(seed, n=17):
    """Round fan palm: pleated segments joined around the end of the stalk."""
    c = Cell(512, 512, seed); R = c.R; ox, oy = 236, 256
    for r in (0, 1):
        for i in range(n):
            if i % 2 != r: continue
            a = -2.62 + 5.24 * i / (n - 1); L = 246 * (1 - .10 * abs(a / 2.62)) * R.uniform(.95, 1.03); L = min(L, 270 / max(.3, np.cos(a)) if np.cos(a) > 0 else 1e9); c.leaf(ox, oy, a, L, 74, 'blunt', 'palm', np.clip(R.normal(.55, .10), 0, 1), (R.normal(0, .06), R.normal(0, .06)), R.normal(0, .015), .55, 0, (0, 0, 0), .07, .85, brown=.10, ao=.28, blur=4, stripe=3.2)
    c.stem([(0, oy), (ox, oy)], 5, 4, 'green stem', .7); return c
def strap(seed, w, h, pal, k, n=26, brown=.1, prof='strap', tr=.85, wid=.96): c = Cell(w, h, seed); c.leaf(1, h / 2, 0, w - 3, h * wid, prof, pal, k, (0, 0), 0, .22, .20, (n, .55, .13), .05, tr, brown=brown, ao=0); return c
def twig(c, x, y, ang, L, r, leaves, LL, LW, prof, pal, spread=1.0, k=.45, var=.18, hang=0., tr=.85, veins=(8, .9, .17), order=None, brown=.05, tilt=.32, fold=.35, age=0., pet=.0):
    """A shoot with leaves on both sides; returned as jobs so that a whole branch can be painted from the back to the front."""
    R = c.R; p = np.array([x, y], float); pts = [p.copy()]; a = ang; n = max(3, leaves)
    for i in range(n): a += R.normal(0, .07) + hang * np.cos(a) / n; p = p + np.array([np.cos(a), np.sin(a)]) * L / n; pts.append(p.copy())
    J = [(-1, 'stem', pts, r)]
    for i in range(1, n + 1):
        t = i / n; d = pts[min(i, n)] - pts[i - 1]; aa = np.arctan2(d[1], d[0]); sg = 1 if i % 2 else -1; f = R.uniform(.62, 1.); q = LL * (.62 + .38 * np.sin(np.pi * min(1, t * .85 + .15))) * R.uniform(.82, 1.12); an = aa + sg * R.uniform(.55, 1.15) * spread * (1.1 - .55 * t); b0 = pts[i] + np.array([np.cos(an), np.sin(an)]) * pet * q; J.append((R.random() + t * .3, 'leaf', b0, an, q * f if R.random() < .5 else q, LW * R.uniform(.80, 1.1) * (1 if R.random() < .6 else R.uniform(.5, .85)), np.clip(R.normal(k + .22 * (t - .5), var), 0, 1), pts[i]))
    J.append((1.2, 'leaf', pts[-1], a + R.normal(0, .15), LL * R.uniform(.8, 1.), LW * .9, np.clip(k + .25, 0, 1), pts[-1])); st = dict(prof=prof, pal=pal, veins=veins, tr=tr, brown=brown, tilt=tilt, fold=fold, age=age, pet=pet); return J, st
def fill(groups, w=512, h=512, m=7, most=1.5):
    """Stretch a branch so that it just fills its picture and nothing is cut off; it stays where it is held, in the middle of the lower edge."""
    groups = [(z, ([j for j in J if j[1] == 'stem' or (j[2][1] + np.sin(j[3]) * j[4] < h - 14 - abs(j[2][0] - w / 2) * .22 and j[2][1] < h - 20)], st)) for z, (J, st) in groups]; P = []
    for _, (J, _s) in groups:
        for j in J:
            if j[1] == 'stem': P += [tuple(p) + (0,) for p in j[2]]
            else: b, a, L, W = j[2:6]; P += [(b[0] + np.cos(a) * L, b[1] + np.sin(a) * L, 0), (b[0] + np.cos(a) * L * .4, b[1] + np.sin(a) * L * .4, W * .5)]
    x0, y0 = w / 2, h - 4; kx = min((w / 2 - m) / max(1, abs(x - x0) + r) for x, y, r in P); ky = min((h - 4 - m) / max(1, y0 - y + r) for x, y, r in P); lo = max(0, max(y + r - y0 for x, y, r in P)); k = min(kx, ky, most); kx, ky = min(kx, k * 1.15), min(ky, k * 1.3); f = lambda p: np.array([x0 + (p[0] - x0) * kx, min(y0 + 2, y0 + (p[1] - y0) * ky)]); o = []
    for z, (J, st) in groups:
        N = []
        for j in J:
            if j[1] == 'stem': N.append((j[0], 'stem', [f(p) for p in j[2]], j[3])); continue
            b, a, L, W = j[2:6]; e = f((b[0] + np.cos(a) * L, b[1] + np.sin(a) * L)); b2 = f(b); d = e - b2; N.append((j[0], 'leaf', b2, np.arctan2(d[1], d[0]), np.hypot(*d), W * (kx + ky) / 2, j[6], f(j[7])))
        o.append((z, (N, st)))
    return o
def paint(c, groups):
    """From the back to the front; what is further back is darker."""
    al = [(z + gz, j, st) for gz, (J, st) in groups for j in J for z in [j[0]]]; al.sort(key=lambda q: q[0]); lo, hi = al[0][0], al[-1][0] + 1e-6; R = c.R
    for z, j, st in al:
        f = (z - lo) / (hi - lo); d = np.array([.34 + .74 * f ** 1.15, .37 + .70 * f ** 1.15, .46 + .54 * f ** 1.15], f32)  # deep between the leaves it is dark and cool; the outer ones catch the light
        if j[1] == 'stem': c.stem(j[2], j[3], j[3] * .4, 'wood' if j[3] > 1.6 else 'green stem', .45, .3); continue
        _, _, b, an, L, W, k, at = j
        if st['pet'] > .05: c.stem([at, b], 1.3, 1.1, 'green stem', .6, .2)
        new = st['pal'] in ('mid', 'deep') and f > .55 and R.random() < .13; c.leaf(b[0], b[1], an, L, W, st['prof'], 'young' if new else 'deep' if st['pal'] == 'mid' and f < .4 and R.random() < .6 else st['pal'], k * (.55 if new else 1), tuple(R.normal(0, st['tilt'], 2)), R.normal(0, .09), st['fold'], .28, st['veins'], .055, st['tr'], brown=(R.random() < .3) * R.uniform(0, 3) * st['brown'], eaten=(R.random() < .16) * R.uniform(.05, .22), dark=d * (.72 if new else 1), ao=.52, blur=4.5, age=(R.random() < .10) * R.uniform(.3, .9) + st['age'])
def spray(seed, kind):
    """Ends of branches, 512 x 512, growing upward from the middle of the lower edge."""
    c = Cell(512, 512, seed); R = c.R; G = []; up = -pi / 2
    if kind == 'big':  # large oval leathery leaves in rosettes
        for i in range(11): a = up + (i - 5) * .165 + R.normal(0, .06); G.append((R.uniform(0, 1.2), twig(c, 256 + (i - 5) * 4, 508, a, R.uniform(200, 380) * (1 - .05 * abs(i - 5)), 2.4, 8, 112, 50, 'ovate', 'deep', 1.05, .45, tr=.7)))
    if kind == 'medium':
        for i in range(17): a = up + (i - 8) * .112 + R.normal(0, .07); L = R.uniform(190, 400) * (1 - .035 * abs(i - 8)); G.append((R.uniform(0, 1.4), twig(c, 256 + (i - 8) * 4, 508, a, L, 2.2, 11, 78, 35, 'drip', 'mid', 1., .45)))
    if kind == 'small':  # feathered leaves, as acacias and tamarinds have
        for i in range(15):
            a = up + (i - 7) * .135 + R.normal(0, .05); L = R.uniform(250, 400) * (1 - .03 * abs(i - 7)); z = R.uniform(0, 1.4); G.append((z, twig(c, 256 + (i - 7) * 3, 508, a, L * .72, 1.8, 4, 6, 3, 'oval', 'mid')))
            for j in range(8): t = .25 + .75 * j / 7; q = np.array([256 + (i - 7) * 3, 508]) + np.array([np.cos(a), np.sin(a)]) * L * .72 * t; sg = 1 if j % 2 else -1; G.append((z + .1 * j, twig(c, q[0], q[1], a + sg * R.uniform(.5, 1.), R.uniform(80, 120), 1.1, 16, 19, 9, 'oval', 'mid', 1.25, .5, veins=(0, 0, 0), tilt=.18, fold=.2)))
    if kind == 'droop':  # new leaves, light and hanging
        for i in range(14): a = up + (i - 6.5) * .14 + R.normal(0, .08); G.append((R.uniform(0, 1.2), twig(c, 256 + (i - 6.5) * 4, 506, a, R.uniform(180, 360), 2.0, 10, 104, 29, 'drip', 'young', .9, .4, hang=np.sign(i - 5) * .0 + .0, tr=.95)))
    if kind == 'broad':  # understorey bush: few, big, clean leaves
        for i in range(8): a = up + (i - 3.5) * .20 + R.normal(0, .06); G.append((R.uniform(0, 1.), twig(c, 256 + (i - 3.5) * 6, 508, a, R.uniform(180, 330) * (1 - .05 * abs(i - 3.5)), 3.2, 5, 160, 74, 'drip', 'mid', 1.0, .55, veins=(9, .95, .20), pet=.10, tr=.85)))
    paint(c, fill(G)); return fit(c)
def fit(c, edge=6):
    """Nothing may be cut off at the edges of the picture: fade the last dots."""
    h, w = c.A.shape; yy, xx = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(xx, w - 1 - xx), yy); c.A *= np.clip(e / edge, 0, 1); return c
def clump(seed):
    """A piece of a crown seen from outside: leaves everywhere, pointing outward from the middle."""
    c = Cell(512, 512, seed); R = c.R; G = []
    for i in range(84): a = i * 2.39996; f = np.sqrt((i + .5) / 84); G.append((R.uniform(0, 1.5) + (1 - f) * .8, twig(c, 256 + np.cos(a) * f * 170 - np.cos(a) * 34 * (1 - f), 256 + np.sin(a) * f * 170 - np.sin(a) * 34 * (1 - f), a + R.normal(0, .8 + 1.5 * (f < .4)), R.uniform(46, 74), 1.4, 5, 62, 27, 'drip', 'mid', 1.1, .45, tilt=.4)))
    paint(c, G); return fit(c)
def vine(seed, w=1024, h=256):
    """A climbing stem with heart-shaped leaves; tiles along its length."""
    c = Cell(w, h, seed, 1); R = c.R; X = np.linspace(0, w, 40); Y = h / 2 + np.sin(X / w * 2 * pi * 2) * 16 + np.sin(X / w * 2 * pi * 5 + 1) * 7; c.stem(list(zip(X, Y)), 3.2, 3.2, 'wood', .7); J = []
    for i in range(64): x = R.uniform(0, w); y = np.interp(x, X, Y); sg = R.choice((-1, 1)); J.append((R.random(), x, y, sg * R.uniform(.25, 1.35) + (0 if R.random() < .8 else pi), R.uniform(56, 100)))
    for z, x, y, a, L in sorted(J): p = 20; bx, by = x + np.cos(a) * p, y + np.sin(a) * p; c.stem([(x, y), (bx, by)], 1.4, 1.2); L = min(L, (h * .48 - abs(by - h / 2)) / max(.25, abs(np.sin(a)))); L > 20 and c.leaf(bx, by, a, L, L * .72, 'ovate', 'mid' if R.random() < .7 else 'young', np.clip(R.normal(.45, .2), 0, 1), tuple(R.normal(0, .3, 2)), R.normal(0, .08), .35, .3, (6, .85, .2), .06, .85, dark=.42 + .62 * z, blur=5, brown=(R.random() < .2) * .3)
    return c
def climber(seed, w=1024, h=512):
    """Leaves that lie on a trunk like scales; tiles in both directions, with gaps where the bark shows."""
    c = Cell(w, h, seed, 2); R = c.R; J = []
    for i in range(330):
        x, y = R.uniform(0, w), R.uniform(0, h); g = SOFT[int(y * 2) % 1024, int(x) % 1024]
        if g < .36: continue
        J.append((R.random() + g * .6, x, y, pi / 2 * 0 + R.normal(0, .55), R.uniform(44, 92) * (.6 + .6 * g)))
    for z, x, y, a, L in sorted(J): c.leaf(x, y, a, L, L * R.uniform(.62, .80), 'ovate', 'deep' if R.random() < .5 else 'mid' if R.random() < .9 else 'young', np.clip(R.normal(.5, .24), 0, 1), tuple(R.normal(0, .30, 2)), R.normal(0, .06), .32, .3, (6, .85, .22), .06, .7, dark=.36 + .70 * min(1, z / 1.3), blur=5, brown=(R.random() < .15) * .4)
    return c
def roots(seed, w=1024, h=256):
    """Thin roots and lichen hanging down in a curtain; hangs to the right."""
    c = Cell(w, h, seed); R = c.R
    for i in range(64):
        y = h / 2 + R.normal(0, h * .17); L = w * R.uniform(.35, .99) * np.exp(-((y - h / 2) / (h * .36)) ** 2); n = 14; pts = []; q = R.uniform(0, 6.28); am = R.uniform(1, 7)
        for j in range(n + 1): t = j / n; pts.append((L * t, np.clip(y + np.sin(t * 9 + q) * am * t + R.normal(0, 1.) + (y - h / 2) * .15 * t, 3, h - 3)))
        c.stem(pts, R.uniform(.9, 2.4), .5, 'wood' if R.random() < .62 else 'moss', R.uniform(.2, 1), .25)
        for j in range(int(L / 26)): t = R.uniform(.05, 1); x = L * t; yy = np.interp(x, [p[0] for p in pts], [p[1] for p in pts]); c.leaf(x, yy, R.normal(0, .5), R.uniform(9, 26), R.uniform(1.6, 3.6), 'needle', 'moss', R.random(), (R.normal(0, .3), R.normal(0, .3)), R.normal(0, .2), .2, .2, (0, 0, 0), .1, .7, ao=.15, blur=1.5)
    return fit(c, 3)
def mossy(seed, w=1024, h=256):
    """Fringe of moss and small ferns that grows on logs and roots; grows upward, tiles along its length."""
    c = Cell(w, h, seed, 1); R = c.R
    for i in range(1500): x = R.uniform(0, w); L = R.uniform(18, 58) * (.55 + .9 * SOFT[40, int(x)]); c.leaf(x, h + 2, -pi / 2 + R.normal(0, .38), L, R.uniform(3, 6.5), 'needle', 'moss', R.random(), (R.normal(0, .25), R.normal(0, .25)), R.normal(0, .25), .2, .3, (0, 0, 0), .1, .8, ao=.10, blur=1.5)
    for i in range(26):
        x = R.uniform(0, w); L = R.uniform(80, 205); a = -pi / 2 + R.normal(0, .45); b = R.normal(0, .3)
        for j in range(20):
            u = (j + 2) / 22; X = x + u * L * np.cos(a) - b * L * u * u * np.sin(a); Y = h + u * L * np.sin(a) + b * L * u * u * np.cos(a); q = L * .20 * np.sin(np.pi * min(1, u * .8 + .22)) + 2; aa = a + np.arctan(2 * b * u)
            for s2 in (-1, 1): c.leaf(X, Y, aa + s2 * 1.15, q, L * .040 + 1.6, 'lance', 'fern', np.clip(R.normal(.5, .15), 0, 1), (R.normal(0, .15), R.normal(0, .15)), 0, .2, .2, (0, 0, 0), .1, .9, ao=.2, blur=1.5)
    return c
def bamboo(seed):
    c = Cell(512, 512, seed); R = c.R; G = []
    for i in range(17): a = -pi / 2 + (i - 8) * .135 + R.normal(0, .06); L = R.uniform(210, 370); G.append((R.uniform(0, 1.4), twig(c, 256 + (i - 8) * 3, 508, a, L, 1.5, 12, 92, 15, 'lance', 'grass', .75, .40, veins=(0, 0, 0), tilt=.25, fold=.3, brown=.10, age=.06)))
    paint(c, fill(G)); return fit(c)
def tuft(seed, dry=.2):
    """Tall jungle grass."""
    c = Cell(512, 512, seed); R = c.R
    for i in range(210): x = 256 + R.normal(0, 26); a = -pi / 2 + (x - 256) / 90 + R.normal(0, .20); L = R.uniform(170, 500); z = i / 210; c.leaf(x, 511, a, min(L, 480 / max(.4, abs(np.sin(a)))), R.uniform(6, 11.5), 'blade', 'dry' if R.random() < dry else 'grass', R.random(), (R.normal(0, .25), R.normal(0, .15)), np.sign(np.cos(a)) * R.uniform(0, .42) * (1 if R.random() < .85 else -.5), .3, .1, (0, 0, 0), .12, .85, dark=.62 + .38 * z, ao=.22, blur=2, brown=(R.random() < .3) * .35, stripe=1.5)
    return fit(c)
def flower(seed, kind):
    if kind == 'heliconia':  # red lobster claws on a stalk, growing upward
        c = Cell(256, 512, seed); R = c.R; c.stem([(128, 511), (126, 360), (130, 200), (128, 30)], 5, 3, 'red', .4)
        for i in range(9): y = 430 - i * 46; sg = 1 if i % 2 else -1; c.leaf(128, y, -pi / 2 + sg * (1.02 - .06 * i), 122 - i * 7, 40 - 2 * i, 'drip', 'red', .5 + .4 * R.random(), (sg * .2, -.1), -sg * .16, .6, .3, (0, 0, 0), .10, .5); c.leaf(128 + sg * 34, y - 24, -pi / 2 + sg * .55, 52, 13, 'lance', 'young', .8, (0, 0), 0, .3, .2, (0, 0, 0), .1, .6)
        return c
    c = Cell(256, 256, seed); R = c.R; pal = {'hibiscus': 'red', 'orchid': 'pink', 'white': 'white'}[kind]
    for i in range(5): a = i * 1.2566 + .3; c.leaf(128 + np.cos(a) * 6, 128 + np.sin(a) * 6, a, 112, 92 if kind != 'orchid' else 62, 'ovate' if kind != 'hibiscus' else 'oval', pal, .5 + R.uniform(-.2, .2), (np.cos(a) * .3, np.sin(a) * .3), .06, .12, -.3, (9, .7, .16), .05, .9, ao=.35, blur=5)
    c.leaf(128, 128, -.7, 70, 10, 'stem', 'red' if kind != 'white' else 'young', .9, (0, 0), .1, 0, .8, (0, 0, 0), .01, .3); [c.leaf(128 + 60 * np.cos(-.7) + R.normal(0, 6), 128 + 60 * np.sin(-.7) + R.normal(0, 6), R.uniform(0, 6.28), 8, 7, 'oval', 'dry', 1., (0, 0), 0, 0, .8, (0, 0, 0), .01, .3, ao=.1) for _ in range(14)]; return c
def litter(seed, i):
    c = Cell(256, 128, seed); [lambda: c.leaf(4, 64, 0, 246, 112, 'drip', 'dead', .75, (0, 0), .05, .3, .5, (9, .9, .3), .05, .4, ao=0, eaten=.12), lambda: c.leaf(4, 64, 0, 246, 96, 'ovate', 'dry', .5, (0, 0), -.06, .3, -.5, (8, .9, .3), .05, .5, ao=0)][i](); return c
CELLS = {  # name: (x, y, w, h, painter)
    'coco': (0, 0, 2048, 512, lambda: frond(2048, 512, 11, 92, 17.5, 'palm')), 'areca': (2048, 0, 1024, 512, lambda: frond(1024, 512, 12, 34, 23, 'mid', 1.12, .45, .55, sag=.05, brown=.05, rib=5.5, stripes=2.5)), 'treefern': (3072, 0, 1024, 512, lambda: fern(1024, 512, 13, 23, 24, lace=.125)),
    'bananaA': (0, 512, 1024, 256, lambda: banana(1024, 256, 21, 5)), 'bananaB': (0, 768, 1024, 256, lambda: banana(1024, 256, 22, 17, brown=.13)), 'strapA': (1024, 512, 1024, 128, lambda: strap(23, 1024, 128, 'mid', .60, 30)), 'strapB': (1024, 640, 1024, 128, lambda: strap(24, 1024, 128, 'blue', .45, 0, .25, 'blade', .5, .9)), 'fern': (1024, 768, 1024, 256, lambda: fern(1024, 256, 25, 40, 11, L0=.98, open_=1.3)),
    'taroA': (2048, 512, 512, 512, lambda: taro(31, 'mid', .55)), 'monstera': (2560, 512, 512, 512, lambda: monstera(32)), 'fan': (3072, 512, 512, 512, lambda: fan(33)), 'taroB': (3584, 512, 512, 512, lambda: taro(34, 'blue', .60)),
    'big': (0, 1024, 512, 512, lambda: spray(41, 'big')), 'medium': (512, 1024, 512, 512, lambda: spray(42, 'medium')), 'small': (1024, 1024, 512, 512, lambda: spray(43, 'small')), 'droop': (1536, 1024, 512, 512, lambda: spray(44, 'droop')), 'broad': (2048, 1024, 512, 512, lambda: spray(45, 'broad')), 'bamboo': (2560, 1024, 512, 512, lambda: bamboo(46)), 'tuft': (3072, 1024, 512, 512, lambda: tuft(47)), 'clump': (3584, 1024, 512, 512, lambda: clump(48)),
    'vine': (0, 1536, 1024, 256, lambda: vine(51)), 'roots': (0, 1792, 1024, 256, lambda: roots(52)), 'climber': (1024, 1536, 1024, 512, lambda: climber(53)), 'mossy': (2048, 1536, 1024, 256, lambda: mossy(54)), 'heliconia': (3072, 1536, 256, 512, lambda: flower(55, 'heliconia')), 'hibiscus': (3328, 1536, 256, 256, lambda: flower(56, 'hibiscus')), 'orchid': (3584, 1536, 256, 256, lambda: flower(57, 'orchid')), 'white': (3840, 1536, 256, 256, lambda: flower(58, 'white')),
    'litterA': (3328, 1792, 256, 128, lambda: litter(59, 0)), 'litterB': (3328, 1920, 256, 128, lambda: litter(60, 1)),
}
def look(names, out, lit=True, k=1.0):
    """A quick look at some cells, lit as in the game: sun from the upper left, half of it from behind."""
    ims = []
    for n in names:
        z = np.load(os.path.join(TMP, n + '.npz')); c = (z['c'] / 255.) ** 2.2; a = z['a'] / 255.; nm = z['n'] / 255.; x, y = nm[..., 0] * 2 - 1, nm[..., 1] * 2 - 1; w = np.sqrt(np.clip(1 - x * x - y * y, 0, 1)); l = np.array([-.5, .55, .67]); d = np.clip(x * l[0] + y * l[1] + w * l[2], 0, 1); hv = l + [0, 0, 1]; hv = hv / np.linalg.norm(hv); sp = np.clip(x * hv[0] + y * hv[1] + w * hv[2], 0, 1) ** 40 * .10
        o = c * (d[..., None] * 3.0 + .75) + sp[..., None] * 1.4; b = c * (.5 + 2.6 * nm[..., 2:3] * np.array([1.5, 1.35, .35])); bg = np.array([.30, .36, .42]); f = lambda q: (np.clip(q * a[..., None] + bg * (1 - a[..., None]), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8); im = np.concatenate([f(o), f(b)], 0) if lit else f(c * 3); ims.append(Image.fromarray(im))
    if k != 1: ims = [i.resize((int(i.width * k), int(i.height * k)), Image.LANCZOS) for i in ims]
    W = max(i.width for i in ims); rows = [[]]; x = 0
    for i in ims:
        if x + i.width > max(W, 1536): rows.append([]); x = 0
        rows[-1].append(i); x += i.width
    H = sum(max(i.height for i in r) for r in rows); o = Image.new('RGB', (max(sum(i.width for i in r) for r in rows), H)); y = 0
    for r in rows:
        x = 0
        for i in r: o.paste(i, (x, y)); x += i.width
        y += max(i.height for i in r)
    o.save(out)
def pack():
    c = np.zeros((2048, 4096, 4), np.uint8); n = np.full((2048, 4096, 3), (128, 128, 0), np.uint8)
    for k, (x, y, w, h, _) in CELLS.items(): z = np.load(os.path.join(TMP, k + '.npz')); c[y:y + h, x:x + w, :3] = z['c']; c[y:y + h, x:x + w, 3] = z['a']; n[y:y + h, x:x + w] = z['n']
    Image.fromarray(c).save(os.path.join(T, 'jungle.webp'), quality=88, exact=True, method=5); Image.fromarray(n).save(os.path.join(T, 'jungle_n.webp'), quality=86, method=5); print('packed', *(os.path.getsize(os.path.join(T, f)) // 1024 for f in ('jungle.webp', 'jungle_n.webp')), 'kB')
if __name__ == '__main__':
    av = sys.argv[1:]
    if av and av[0] == 'look': look(av[2:], av[1], k=float(os.environ.get('K', 1))); sys.exit()
    if av and av[0] == 'pack': pack(); sys.exit()
    for n in av or CELLS: c = CELLS[n][4](); c.save(n)
    if not av: pack()
