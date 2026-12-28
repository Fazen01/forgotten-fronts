"""Ground of the coast desert at El Alamein: bone-white limestone gravel, pale yellow sand, white rock. python tools/gen/alamein_ground.py [reg bed cut rock sand track soil earth clay]
The gravel and the broken stone have patterns of their own; the others keep the pattern of the desert ground (their slopes are used again) and get other colours."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desert_ground as D, desert_tone as Q, numpy as np
from desert_ground import *
from PIL import Image
H = Q.H
Q.TONE.update({
    #            light parts        dark parts        how much of the pattern's contrast stays
    'e_reg': (H(42, .13, .84), H(34, .15, .50), 1.05),      # limestone and grey flint
    'e_bed': (H(44, .09, .90), H(34, .14, .54), 1.1),       # broken white stone
    'e_rock': (H(46, .10, .92), H(36, .18, .64), 1.0),
    'e_sand': (H(44, .15, .95), H(38, .21, .82), .9),       # the white dunes of this coast, a breath of yellow in them
    'e_track': (H(41, .17, .89), H(34, .22, .72), 1.0),
    'e_soil': (H(43, .24, .80), H(39, .28, .60), .95),       # where the thorn bushes stand: grey-green dust and dead leaves
    'e_earth': (H(34, .24, .79), H(28, .31, .58), 1.0),     # fresh out of the trench: the only red on the map
    'e_clay': (H(44, .07, .93), H(38, .12, .74), 1.0),      # a white pan of lime
})
Q.KEEP.update(e_rock=.25, e_reg=.55, e_bed=.4, e_sand=.4, e_soil=.6)
def again(new, old):
    a = np.asarray(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'assets', 'textures', old + '.webp')).convert('RGB')).astype(np.float64) / 255; save(new, Q.tone(new, a)); print(new, 'from', old, flush=True)
def reg():
    """The plain: angular bits of white limestone and dark flint lie close together on dust, now and then one as big as a hand."""
    r = np.random.default_rng(4211); col, H_ = dust(4212); col, H_ = lay(col, H_, r, ((9000, 1.6, 3.6, .10), (5200, 3.4, 7, .20), (900, 7, 13, .36), (90, 13, 22, .50), (9, 22, 34, .60)), 4215); done('e_reg', col, H_, 6., .85)
def bed():
    """Broken stone below the ridges and round the quarry: lumps with sharp edges, white dust between them."""
    r = np.random.default_rng(4261); col, H_ = dust(4262); n1, n2 = norm01(fnoise(N, 1.5, 4263, lo=14)), norm01(fnoise(N, 1.0, 4264, lo=60)); W = [norm01(ndi.gaussian_filter(fnoise(256, 2.0, 4266 + q, lo=3), 2.5, mode='wrap')) - .5 for q in range(6)]
    for cnt, lo, hi, up in ((3400, 3, 8, .12), (1700, 8, 18, .26), (480, 18, 36, .46), (110, 34, 64, .70), (18, 60, 92, .95)):
        for q in range(cnt):
            a = r.uniform(lo, hi); b = a * r.uniform(.5, .95); t = r.uniform(0, 6.283); m = int(a * 1.5) + 4; g = np.arange(-m, m + 1); X, Y = np.meshgrid(g, g); ix = np.ix_((r.integers(0, N) + g) % N, (r.integers(0, N) + g) % N); u, v = X * math.cos(t) + Y * math.sin(t), (-X * math.sin(t) + Y * math.cos(t)) * a / b; w = W[q % 6][np.ix_((g + r.integers(0, 256)) % 256, (g + r.integers(0, 256)) % 256)]
            P = [(math.cos(z), math.sin(z), a * r.uniform(.72, 1.0)) for z in np.linspace(0, 6.283, r.integers(5, 8), endpoint=False) + r.uniform(-.35, .35)]
            d = np.min([k - u * i - v * j for i, j, k in P], 0) * b / a + w * min(a * .16, 4) + (n2[ix] - .5) * .5; on = smooth(-.5, .8, d); dome = np.sqrt(np.clip(1 - (1 - np.clip(d / max(2.4, a * .30), 0, 1)) ** 2, 0, 1)); tx, ty = r.normal(0, .5, 2); hh = up * r.uniform(.75, 1.15) * (dome * (.85 + tx * u / a + ty * v / a) + w * .30); sh = smooth(-a * .24 - 2.5, 0, d) * (1 - on); col[ix] *= (1 - .48 * sh)[..., None]
            c = TONES[r.integers(0, 8)] * r.uniform(.86, 1.08); c = c * (.80 + .22 * n2[ix] + .18 * n1[ix] + .12 * w)[..., None]; c = c * (.72 + .28 * smooth(0, .6, dome))[..., None]; c = c * (.88 + .20 * (.5 + .5 * np.clip((tx * u + ty * v) / a, -1, 1)))[..., None]; col[ix] = col[ix] * (1 - on)[..., None] + c * on[..., None]; H_[ix] = H_[ix] * (1 - on) + np.maximum(hh + H_[ix] * .32, H_[ix] * .6) * on
    low = smooth(.30, .12, GF(H_, 2)); d2, _ = dust(4275); col = mix(col, d2, low * .6); done('e_bed', np.clip(col, 0, 1), H_, 7.)
def cut():
    """Limestone where blocks were taken out: courses as high as a block, in every course the strokes of the pick lean another way; upright joints, rusty runs of water, broken corners. One picture is three metres."""
    r = np.random.default_rng(4301); Y, X = np.mgrid[0:N, 0:N] / N; n1, n2, n3 = norm01(fnoise(N, 1.9, 4302, lo=3)), norm01(fnoise(N, 1.1, 4303, lo=50)), norm01(fnoise(N, 2.4, 4304, lo=1)); K = 6; edge = np.zeros((N, N)); h = np.zeros((N, N)); tone_ = np.zeros((N, N)); y = Y * K + (n3 - .5) * .10; row = np.floor(y).astype(int) % K; fy = y - np.floor(y)
    for k in range(K):
        m = row == k; lean = (-1) ** k * r.uniform(.55, .95); q = (X * 46 + lean * fy * 46 / K + (n1 - .5) * 1.6 + r.random() * 9); q = q - np.floor(q); groove = np.minimum(q / .72, (1 - q) / .28); h = np.where(m, groove * (.55 + .45 * n1) * r.uniform(.6, 1.1), h); J = np.sort(r.uniform(0, 1, 2)); up = np.min([np.abs((X - j + (n1 - .5) * .012 + .5) % 1 - .5) for j in J], 0); edge = np.where(m, smooth(.0030, .0008, up) * smooth(.25, .6, n2) * .8, edge); which = (X > J[0]).astype(int) + (X > J[1]).astype(int); tone_ = np.where(m, np.array([r.uniform(-1, 1), r.uniform(-1, 1), 0])[which % 3] * (which % 3 < 2) + 0, tone_)
    bed_ = np.maximum(smooth(.030, .006, fy), smooth(.985, .997, fy)) * (.35 + .65 * smooth(.3, .6, n3)); edge = np.maximum(edge, bed_); chip = smooth(.70, .84, n1) * smooth(.35, .75, n2); H_ = .55 + .20 * (h - .5) + .10 * (n1 - .5) + .05 * (n2 - .5) - .20 * edge - .22 * chip; runs = smooth(.60, .86, norm01(GF(fnoise(N, 1.6, 4306, lo=6), (90, 1.2)) + .25 * GF(fnoise(N, 1.4, 4307, lo=6), 2))) * smooth(.3, .7, n3)
    c = mix(C(196, 184, 158), C(236, 228, 206), np.clip(.45 + .34 * (h - .5) + .30 * (n1 - .5) + .22 * (n2 - .5) + .16 * tone_, 0, 1)); c = mix(c, C(226, 216, 190), chip * .5); c = mix(c, C(166, 134, 96), runs * .30); c = c * (1 - .24 * edge)[..., None]; H_ = np.clip(H_, 0, 1); Q.TONE['e_cut'] = (H(45, .10, .93), H(37, .19, .66), 1.0); Q.KEEP['e_cut'] = .8; done('e_cut', c, H_, 11., .8)
if __name__ == '__main__':
    F = dict(reg=reg, bed=bed, cut=cut, **{k: (lambda k=k, o=o: again('e_' + k, o)) for k, o in (('rock', 'sandrock'), ('sand', 'd_sand'), ('track', 'd_track'), ('soil', 'd_soil'), ('earth', 'd_earth'), ('clay', 'd_clay'))})
    for q in sys.argv[1:] or F: F[q]()
