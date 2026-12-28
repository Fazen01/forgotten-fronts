"""Walls of burnt-out houses for the Stalingrad map: plaster round one window, 3 m wide and one storey (3.2 m) high, with the soot that came out of it, holes from splinters and bare brick where the plaster has gone. Four of them; their sides fit to each other, also mirrored. In a and b the soot goes on into the storey above, so there the same one has to stand; c and d end below it, d never burnt. Same helpers as textures.py.
Run: python tools/gen/soot.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ice import *
W, H = 3.0, 3.2; X = XX / n * W; Z = H - (YY + .5) / n * H
even = lambda a: (lambda e: a * (1 - e) + (a + a[:, ::-1]) / 2 * e)(smooth(.42, .06, np.minimum(X, W - X)))  # the same at both sides, so that every storey fits to every other, also mirrored
def bricks(seed):
    """Running bond with thick, crumbled joints: colour and height."""
    r = np.random.default_rng(seed); bh, bw = H / 40, W / 12; row = np.floor(Z / bh).astype(int) % 40; off = (row % 2) * bw / 2; col = np.floor((X + off) / bw).astype(int) % 12; fz = (Z / bh) % 1; fx = ((X + off) / bw) % 1; ed = np.minimum(np.minimum(fx, 1 - fx) * bw, np.minimum(fz, 1 - fz) * bh); k = smooth(.003, .010, ed); tone = r.uniform(0, 1, (40, 12))[row, col]; dark = (r.uniform(0, 1, (40, 12)) < .12)[row, col]
    c = mix(C(126, 66, 48), C(172, 98, 70), tone); c = np.where(dark[..., None], C(84, 52, 46), c); c = mix(C(150, 140, 126), c, k); return c * (.86 + .22 * soft(1.4, seed + 1, 60))[..., None], k * (.7 + .3 * tone)
def noki(name, seed, tongue, patches, pocks, lean):
    r = np.random.default_rng(seed); base = even(soft(2.2, 700, 9)); fine = even(norm01(fnoise(n, 1.2, 701, lo=30))); streak = even(soft(1.8, 702, 40, ax=.35, ay=3.2)); calm = smooth(.05, .5, np.minimum(X, W - X))
    c = mix(C(206, 200, 190), C(232, 227, 217), base); c = mix(c, C(178, 170, 160), smooth(.55, .95, streak) * .35); h = base * .35 + fine * .12; crackle = cracks(16, 710 + seed, 26, 1.0) * calm; c = mix(c, C(120, 112, 104), crackle * .6); h -= crackle * .3
    # plaster gone: big flakes with a clear edge, bricks behind them
    w = fnoise(n, 2.0, 720 + seed, hi=26) * .16 + fnoise(n, 1.7, 730 + seed, lo=14) * .03; m = np.zeros((n, n))
    for x, z, rx, rz in patches: dz = (Z - z + H / 2) % H - H / 2; m = np.maximum(m, 1 - np.hypot((X - x) / rx, dz / rz) + w)
    gone = smooth(.0, .012, m) * calm; lip = smooth(-.05, -.0, m) * (1 - gone) * calm; bc, bh = bricks(740 + seed); c = mix(c, C(236, 231, 222), lip * .55); c = mix(c, bc, gone); h = h * (1 - gone) + (bh * .22 - .75) * gone
    # splinter holes: a small dark pit, pale broken plaster round it
    for _ in range(pocks):
        x, z, q = r.uniform(.12, W - .12), r.uniform(0, H), r.uniform(.012, .05) ** 1; d = np.hypot((X - x) * (1 + .2 * r.uniform(-1, 1)), ((Z - z + H / 2) % H - H / 2)) + (fine - .5) * q * .9; ring = smooth(q * 2.0, q * 1.5, d); pit = smooth(q * 1.05, q * .6, d); c = mix(c, mix(C(214, 206, 194), C(168, 104, 80), .35), ring * .7); c = mix(c, C(70, 58, 50), pit * .75); h -= ring * .28 + pit * .5
    # soot: thickest over the lintel, licking upward, a little to one side, into the storey above
    up = (Z - 2.28) % H; wv = fnoise(n, 2.1, 760 + seed, hi=8, ax=.8, ay=1.3) * .22 + fnoise(n, 1.8, 765 + seed, lo=8, hi=50, ax=.6, ay=2) * .06; half = .62 + .12 * up - .16 * up ** 2; s = smooth(.30, -.34 if tongue else -9, np.abs(X - W / 2 - lean * up * .3 + wv) - half) * smooth(tongue + .01, tongue * .22, up + wv * (.8 if tongue > 1 else .3)) * (up < 2.4); inside = smooth(.02, -.10, np.maximum(np.abs(X - W / 2) - .65, np.abs(Z - 1.65) - .75)); s = np.maximum(s, inside); rim = smooth(.26, -.02, np.maximum(np.abs(X - W / 2) - .65, np.abs(Z - 1.62) - .78) + wv * .5) * (.55 if tongue else .12); s = np.clip(np.maximum(s, rim) * calm, 0, 1); c = mix(c, C(34, 30, 28), s * (.80 + .14 * streak)); c = mix(c, C(92, 74, 62), smooth(.05, .3, s) * smooth(.6, .3, s) * .35)
    # water has washed the soot down below the sill
    dr = (Z < .9) * smooth(.0, .75, Z) * smooth(.78, .5, np.abs(X - W / 2)) * smooth(.45, .8, soft(1.6, 780 + seed, 60, ax=.3, ay=5)); c = mix(c, C(96, 88, 80), dr * .5)
    c = c * (.95 + .07 * fine)[..., None]; save(name, c); h = ndi.gaussian_filter(h, .8, mode='wrap'); nrm(name, h, 3.2); light(name, 72); light(name + '_n', 80)
if __name__ == '__main__':
    noki('noki_a', 3, 1.7, [(.58, .5, .26, .46)], 14, .5)
    noki('noki_c', 5, .62, [(2.44, 1.2, .22, .7), (2.3, 1.9, .16, .3)], 20, .2)
    noki('noki_d', 8, 0, [], 9, 0)
    noki('noki_b', 11, 1.1, [(2.36, .62, .28, .4), (.56, 2.35, .22, .42)], 26, -.4)
