"""Ground of the Dutch river country in September: juicy meadow with clover, roads of hard burnt bricks laid in herringbone, grey-brown river clay. python tools/gen/veerdam_ground.py [grass road clay]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hill_ground import *
from burma_ground import blades as tufts, pebbles as stones
from lofoten_ground import nbed, cushions
PAL.update({
    'veertree': (C3(.038, .098, .020), C3(.120, .250, .050), C3(.25, .38, .12)), 'veertree pale': (C3(.110, .150, .040), C3(.300, .360, .120), C3(.40, .44, .20)), 'hay': (C3(.250, .205, .095), C3(.560, .480, .260), C3(.55, .48, .28)), 'clover': (C3(.030, .080, .028), C3(.085, .185, .060), C3(.18, .30, .12)),
    'veertree leaf': (C3(.330, .200, .030), C3(.640, .430, .070), C3(.6, .45, .14)), 'river stone': (C3(.180, .165, .145), C3(.420, .395, .350), C3(.4, .38, .34)),
})
def grass():
    """Meadow the cows have cropped: thick green grass, clover, a few dry blades and fallen poplar leaves."""
    c, h = nbed(8011, (52, 46, 30), (92, 82, 56)); tufts(c, 6200, (14, 34), (2.1, 3.7), ('veertree', 'veertree', 'veertree', 'veertree pale'), None, (.45, .95), (.1, .6)); cushions(c, 34, (18, 46), ('clover', 'clover', 'veertree'), (.7, 1.1), .5, (5, 9)); tufts(c, 3300, (16, 40), (2.0, 3.6), ('veertree', 'veertree', 'veertree pale', 'hay'), None, (.82, 1.15), (.5, .95), .5, 4); crumbs(c, 26, (12, 22), ('veertree leaf',), (.8, 1.1)); cover(c, 'hl_grass', h, .9, 4, 1.06)
def road():
    """Hard burnt bricks laid in herringbone: purple, brown and red ones mixed, sunk here and there, sand and moss in the joints, straw blown over it."""
    w = 32; n1, n2, n3, n4 = norm01(fnoise(N, 2.3, 8021)), norm01(fnoise(N, 1.6, 8022, lo=8)), norm01(fnoise(N, .8, 8023, lo=70)), norm01(fnoise(N, 2.1, 8024, lo=2)); wob = lambda s: (lambda v: v / v.std())(GF(fnoise(N, 2.0, s, lo=6), 3)) * 1.1
    x, y = (XX + wob(8025)) % N, (YY + wob(8026)) % N; i, j = np.floor(x / w).astype(int), np.floor(y / w).astype(int); m = (i - j) % 4; u, v = x - i * w, y - j * w; lay_ = m < 2; u = np.where(m == 1, u + w, u); v = np.where(m == 2, v + w, v); i0, j0 = np.where(m == 1, i - 1, i), np.where(m == 2, j - 1, j); W_, H_ = np.where(lay_, 2 * w, w), np.where(lay_, w, 2 * w)
    d = np.minimum(np.minimum(u, W_ - u), np.minimum(v, H_ - v)); r = np.random.default_rng(8027); K = ((i0 % 32) * 32 + (j0 % 32)) + 1024 * lay_; tone, hue, sink = r.random(4096)[K], r.random(4096)[K], r.normal(0, 1, 4096)[K]; tx, ty = r.normal(0, 1, 4096)[K], r.normal(0, 1, 4096)[K]
    e = smooth(1.2, 5.4, d + 1.2 * (n3 - .5)); face = np.where((hue < .34)[..., None], C(112, 82, 78), np.where((hue < .70)[..., None], C(128, 82, 62), np.where((hue < .90)[..., None], C(146, 92, 66), C(104, 92, 84)))); col = face * (.74 + .46 * tone)[..., None] * (.80 + .34 * n2)[..., None] * (.93 + .14 * n3)[..., None]; worn = smooth(.50, .82, n1); col = mix(col, C(150, 128, 108), worn * .30)
    joint = mix(C(74, 64, 48), C(128, 114, 86), n2); joint = mix(joint, C(62, 82, 34), smooth(.52, .74, n4) * .85); col = joint + (col - joint) * e[..., None]; sand = smooth(.66, .92, n4 * .6 + n1 * .4) * .42 * (1 - .5 * e); col = mix(col, C(168, 150, 116), sand)
    h = norm01(.62 * e + .05 * sink * e + e * ((u / W_ - .5) * tx + (v / H_ - .5) * ty) * .10 + .16 * n1 + .05 * n3); c = bed(8028, np.clip(col, 0, 1), h); stones(c, 160, (3, 7), ('river stone',), (.9, 1.25), .3); crumbs(c, 90, (6, 16), ('hay', 'veertree leaf'), (.75, 1.1)); tufts(c, 46, (8, 18), (1.8, 2.8), ('veertree',), tuft=4); cover(c, 'hl_road', h, .8, 9, 1.05, .45)
def clay():
    """River clay: grey-brown, smooth and wet, footprints of birds, pebbles, rotten leaves; also the bed of canals and ditches."""
    n1, n2 = norm01(fnoise(N, 2.2, 8041)), norm01(fnoise(N, 1.3, 8042, lo=14)); d, _ = worley(N, 90, 8043); crack = smooth(3.4, .8, GF(d[..., 1] - d[..., 0], 1.) + 3 * (n2 - .5)) * smooth(.42, .66, n1); h = norm01(n1 * .55 + n2 * .22 - crack * .25); c = bed(8044, mix(C(66, 58, 46), C(138, 124, 100), np.clip(h * .8 + n2 * .22 - .04, 0, 1)) * (1 - .4 * crack)[..., None], h); stones(c, 240, (4, 15), ('river stone', 'river stone'), (.65, 1.1), .35); crumbs(c, 320, (5, 16), ('hay', 'veertree leaf', 'dead'), (.45, .95)); tufts(c, 80, (12, 28), (2.0, 3.4), ('veertree', 'veertree pale'), tuft=4); cover(c, 'hl_clay', h, .8, 6, 1.0)
def grit():
    """Yard of the brickworks: orange brick dust trodden hard, chips and broken bricks, coal slag, puddle clay."""
    n1, n2, n3 = norm01(fnoise(N, 2.2, 8051)), norm01(fnoise(N, 1.4, 8052, lo=12)), norm01(fnoise(N, .8, 8053, lo=60)); h = norm01(.55 * n1 + .3 * n2 + .1 * n3); n4 = norm01(fnoise(N, 2.4, 8055, lo=2)); col = mix(C(94, 79, 68), C(148, 124, 104), np.clip(.2 + .8 * n2, 0, 1)); col = mix(col, C(152, 104, 78), smooth(.52, .80, n4) * .5); col = mix(col, C(66, 60, 55), smooth(.50, .76, n1) * .72); c = bed(8054, col * (.88 + .2 * n3)[..., None], h); stones(c, 1000, (4, 13), ('brick chip', 'brick chip', 'slag', 'river stone'), (.7, 1.2), .45); stones(c, 130, (14, 26), ('brick chip', 'brick pale'), (.8, 1.2), .4); crumbs(c, 90, (6, 16), ('hay', 'dead'), (.6, 1.0)); cover(c, 'hl_grit', h, .8, 8, 1.02)
def field():
    """Garden and arable land: dark crumbly river earth, stubble, straw, small weeds."""
    n1, n2, n3 = norm01(fnoise(N, 2.0, 8061)), norm01(fnoise(N, 1.2, 8062, lo=16)), norm01(fnoise(N, .7, 8063, lo=70)); h = norm01(.35 * n1 + .45 * n2 + .25 * n3); c = bed(8064, mix(C(54, 42, 31), C(112, 90, 66), np.clip(h * .9 + .05, 0, 1)), h); stones(c, 420, (5, 17), ('clod', 'clod', 'river stone'), (.65, 1.15), .5); crumbs(c, 420, (8, 24), ('hay', 'hay', 'dead'), (.65, 1.15)); tufts(c, 420, (12, 26), (1.9, 3.2), ('veertree', 'veertree pale', 'hay'), None, (.6, 1.05), (.2, .8), .5, 4); cover(c, 'hl_field', h, .85, 7, 1.0)
def cobble():
    """Quays and market: river cobbles as big as a child's head, set close in sand, polished by carts, grass in some joints. The picture covers six metres."""
    from scipy.spatial import cKDTree; from street import granite
    r = np.random.default_rng(8071); q, m = 38, 36; P = np.array([((i + .5 * (j % 2) + r.uniform(.22, .78)) / m, (j + r.uniform(.26, .74)) / q) for j in range(q) for i in range(m)]) % 1 * N; big = r.uniform(-3.4, 3.4, len(P)); w = fnoise(N, 2.2, 8072) * 1.2
    d, ix = cKDTree(np.concatenate([P + np.array([a, b]) * N for a in (-1, 0, 1) for b in (-1, 0, 1)])).query(np.stack([(XX + w).ravel(), (YY + np.roll(w, 99, 1)).ravel()], 1), k=4); ix = ix % len(P); dd = d - big[ix]; o = np.argsort(dd, 1); dd = np.take_along_axis(dd, o, 1); near = np.take_along_axis(ix, o, 1)[:, 0].reshape(N, N); e = (dd[:, 1] - dd[:, 0]).reshape(N, N); rn = r.random((len(P), 4))[near]
    st = smooth(2.2, 6.4, e); dome = 1 - (1 - smooth(1.5, 25, e)) ** 1.7; c, grain, spot = granite(rn, 8073, (C(122, 118, 114), C(172, 164, 152), C(158, 128, 112), C(92, 92, 97))); n1, n2, n3 = norm01(fnoise(N, 2.2, 8074)), norm01(fnoise(N, 1.3, 8075, lo=20)), norm01(fnoise(N, 2.3, 8076, lo=2)); c = c * (.66 + .40 * dome)[..., None] * (.88 + .24 * n1)[..., None]
    sand = mix(C(70, 62, 50), C(124, 112, 90), n2); sand = mix(sand, C(66, 88, 36), smooth(.56, .76, n3) * .8); col = mix(sand, c, st); h = norm01(st * (.4 + .6 * dome) + (rn[..., 0] - .5) * .2 * st + .05 * grain); k = bed(8077, np.clip(col, 0, 1), h); crumbs(k, 60, (5, 13), ('hay', 'veertree leaf'), (.75, 1.1)); tufts(k, 60, (7, 15), (1.6, 2.6), ('veertree',), tuft=4); cover(k, 'hl_cobble', h, .8, 7, 1.0, .45)
PAL.update({'brick chip': (C3(.230, .075, .035), C3(.620, .260, .130), C3(.5, .3, .2)), 'brick pale': (C3(.380, .220, .130), C3(.720, .500, .330), C3(.6, .45, .3)), 'slag': (C3(.035, .032, .032), C3(.150, .140, .135), C3(.1, .1, .1)), 'clod': (C3(.060, .040, .024), C3(.210, .150, .095), C3(.2, .15, .1))})
if __name__ == '__main__':
    G = {'grass': grass, 'road': road, 'clay': clay, 'grit': grit, 'field': field, 'cobble': cobble}
    for k in sys.argv[1:] or G: G[k]()
