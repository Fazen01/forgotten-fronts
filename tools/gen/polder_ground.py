"""Ground of Holland behind the dikes: spring grass, the light sandy soil of the bulb fields, a farm track strewn with shells, brick paving, the sand and moss of the dunes. python tools/gen/polder_ground.py [grass bulb path brick dune]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hill_ground import *
from works_ground import finish, flat, lumps
PAL.update({'spring grass': (C3(.040, .096, .014), C3(.118, .212, .034), C3(.22, .32, .08)), 'young grass': (C3(.062, .125, .016), C3(.165, .262, .046), C3(.26, .36, .10)), 'clover': (C3(.034, .100, .022), C3(.090, .190, .042), C3(.18, .28, .09)), 'sand moss': (C3(.105, .118, .036), C3(.250, .262, .092), C3(.3, .3, .12)), 'marram dry': (C3(.210, .180, .110), C3(.470, .420, .290), C3(.45, .4, .28)), 'reed bit': (C3(.175, .135, .078), C3(.440, .365, .240), C3(.4, .33, .2)), 'lemon flower': (C3(.42, .30, .010), C3(.88, .70, .040), C3(.8, .6, .08)), 'daisy white': (C3(.55, .55, .52), C3(.90, .90, .86), C3(.8, .8, .75)), 'cockle': (C3(.44, .40, .34), C3(.80, .76, .69), C3(.7, .66, .58))})
def grass():
    """A meadow in April: short, thick and juicy, with clover, daisies and dandelions."""
    b, h = earth(4051, C(52, 46, 30), C(96, 84, 54)); c = bed(4052, b, h); R = c.R; g0 = norm01(fnoise(N, 2.1, 4053, lo=3)); g1 = norm01(fnoise(N, 2.4, 4054)); blades(c, 27000, np.clip(g0 + .30, 0, 1), g1, .05, (14, 44), ('spring grass', 'young grass', 'clover', 'dry'), (.46, 1.08), .6)
    for i in range(420):
        x, y = R.uniform(0, N), R.uniform(0, N); a = R.uniform(0, 6.28); L = R.uniform(8, 14); [c.leaf(x, y, a + k * 2.09, L, L * .95, 'oval', 'clover', R.random(), tuple(R.normal(0, .25, 2)), 0, .3, .2, (0, 0, 0), .1, .8, ao=.3, blur=2, dark=R.uniform(.8, 1.1), h=.55) for k in range(3)]
    for i in range(34):
        x, y = R.uniform(0, N), R.uniform(0, N); w = R.random() < .62; n = 13 if w else 15; L = R.uniform(7, 10); [c.leaf(x, y, k * 2 * math.pi / n, L, 3.4, 'oval', 'daisy white' if w else 'lemon flower', R.uniform(.6, 1), (0, 0), 0, .1, .3, (0, 0, 0), .01, .5, ao=.25, blur=2, h=.8) for k in range(n)]; [c.leaf(x - 3, y + R.normal(0, 1.2), 0, 6, 5.5, 'oval', 'lemon flower', R.uniform(.5, .9), (0, 0), 0, .1, .5, (0, 0, 0), .01, .2, ao=.1, h=.85) for _ in range(3)]
    cover(c, 'p_grass', h, .8, 4, 1.0)
def bulb():
    """Between the bulbs: fine grey sand, dug and raked, with rotted reed from the winter cover, a few weeds."""
    b, h = earth(4061, C(98, 82, 62), C(158, 136, 106), .8); c = bed(4062, b, h); R = c.R; pebbles(c, 90, 4, 9); straw_(c, 1500, (14, 46), ('reed bit', 'dry', 'reed bit', 'hay')); g0 = norm01(fnoise(N, 2.2, 4063)); g1 = norm01(fnoise(N, 2.4, 4064)); blades(c, 900, g0, g1, .55, (10, 24), ('young grass', 'spring grass'), (.6, 1.), .45); straw_(c, 420, (16, 50), ('reed bit', 'hay'), (.85, 1.25), .4); cover(c, 'p_bulb', h, .8, 6, 1.0)
def path():
    """A farm track: sand and clay beaten hard, strewn with crushed cockle shells."""
    b0, h0 = earth(4031, C(112, 98, 78), C(176, 160, 132), .5); soft = norm01(GF(fnoise(N, 2.1, 4032), 3)); fine = norm01(fnoise(N, .8, 4033, lo=60)); pr = GF(prints(4037, 14), 1.1); b = mix(C(124, 108, 86), C(182, 166, 138), np.clip(.25 + .5 * soft + .18 * fine, 0, 1)); b = mix(b, b0, .5 * smooth(.45, .7, norm01(fnoise(N, 2.3, 4038)))) * (1 + .08 * np.clip(pr, -1, 1))[..., None]; h = np.clip(.45 + .22 * soft + .05 * fine + pr * .10 + .1 * h0, 0, 1); c = bed(4039, b, h); R = c.R
    for _ in range(3300): L = R.uniform(3, 11); c.leaf(R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.28), L, L * R.uniform(.4, .9), 'oval', 'cockle' if R.random() < .75 else 'grey stone', R.random(), tuple(R.normal(0, .25, 2)), 0, 0, .8, (0, 0, 0), .001, .1, ao=.35, blur=1.8, dark=R.uniform(.7, 1.05), h=.35)
    for _ in range(150): c.leaf(R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.28), R.uniform(10, 26), R.uniform(1.6, 2.6), 'blade', 'young grass' if R.random() < .6 else 'hay', R.random(), tuple(R.normal(0, .2, 2)), R.normal(0, .4), .3, .1, (0, 0, 0), .1, .8, ao=.25, blur=1.6, dark=R.uniform(.7, 1), h=.3)
    cover(c, 'p_path', h, .7, 7, 1.0, .5)
def brick():
    """Paving of hard-burnt bricks set on edge, laid like the bones of a herring: yellow, red and violet, worn round, sand and moss in the joints. 2 metres of street."""
    K, n = 30, 3; s = N / K; i, j = (XX / s).astype(int), (YY / s).astype(int); t = (i - j) % (2 * n); hor = t < n; x0 = np.where(hor, i - t, i); y0 = np.where(hor, j, j - (2 * n - 1 - t)); num = ((x0 % K) * 64 + (y0 % K) * 2 + hor).astype(int); wob = lambda q: (norm01(GF(fnoise(N, 2.0, q, lo=4), 2.2)) - .5) * 2.4
    r = np.random.default_rng(4041); T = [r.random(4096) for _ in range(6)]; X, Y = XX + wob(4042), YY + wob(4043); L, W = np.where(hor, n * s, s), np.where(hor, s, n * s); u, v = (X - x0 * s) % N, (Y - y0 * s) % N; u = np.where(u > N / 2, u - N, u); v = np.where(v > N / 2, v - N, v); e = np.minimum(np.minimum(u, L - u), np.minimum(v, W - v)); a = T[0][num]; k = T[1][num]; fine = norm01(fnoise(N, .8, 4044, lo=50)); mid = norm01(fnoise(N, 1.7, 4045, lo=8)); big = norm01(fnoise(N, 2.2, 4046, lo=1))
    col = mix(C(138, 98, 78), C(166, 122, 96), a); col = np.where((k > .56)[..., None], mix(C(148, 120, 90), C(178, 148, 112), a), col); col = np.where((k > .86)[..., None], mix(C(110, 88, 82), C(136, 108, 98), a), col); col = col * (.80 + .22 * fine + .18 * mid)[..., None] * (.91 + .17 * T[2][num])[..., None]; on = smooth(.7, 2.6, e + (mid - .5) * 1.2); dome = smooth(0, 11, e); tilt = (u / L - .5) * (T[3][num] - .5) * .30 + (v / W - .5) * (T[4][num] - .5) * .30; h = on * (.50 + .24 * dome + tilt + (T[5][num] - .5) * .14 + .07 * mid) + (1 - on) * .16 * fine
    joint = mix(C(116, 100, 80), C(152, 136, 110), fine); joint = mix(joint, C(78, 92, 44), smooth(.50, .74, big * .6 + mid * .4)); col = mix(joint, col, on); col = mix(col, C(176, 164, 138), .22 * smooth(.55, .85, big)); finish('p_brick', np.clip(col, 0, 1), GF(h, .7), 6.5, .6)
def dune():
    """The grey dunes behind the first ridge: sand, cushions of moss, thin pale grass, small shells and rabbit droppings."""
    fine = norm01(fnoise(N, .4, 4071, lo=120)); soft = norm01(GF(fnoise(N, 2.2, 4072), 5)); b = mix(C(176, 156, 122), C(216, 198, 164), np.clip(soft * .8 + fine * .2, 0, 1)) * (.94 + .1 * fine)[..., None]; h = np.clip(.4 + .3 * soft + .04 * fine, 0, 1); c = bed(4073, b, h); R = c.R; g0 = norm01(fnoise(N, 2.1, 4074, lo=3)); g1 = norm01(fnoise(N, 2.4, 4075))
    for i in range(11000):
        x, y = R.uniform(0, N), R.uniform(0, N); g = g0[int(y), int(x)]
        if g > .52 + .10 * R.random(): c.leaf(x, y, R.uniform(0, 6.28), R.uniform(4, 9), R.uniform(2.4, 4.2), 'ovate', 'sand moss', R.random(), tuple(R.normal(0, .35, 2)), 0, .3, .3, (0, 0, 0), .05, .6, ao=.35, blur=2, dark=.55 + .5 * R.random(), h=.35)
    blades(c, 7600, g0, g1, .24, (14, 48), ('marram dry', 'spring grass', 'dry'), (.6, 1.1), .5)
    for _ in range(170): L = R.uniform(3, 8); c.leaf(R.uniform(0, N), R.uniform(0, N), R.uniform(0, 6.28), L, L * R.uniform(.5, .95), 'oval', 'cockle', R.random(), (0, 0), 0, 0, 1., (0, 0, 0), .01, 0, dark=R.uniform(.7, 1.1), ao=.32, blur=1.5, h=.25)
    cover(c, 'p_dune', h, .8, 4, 1.0)
if __name__ == '__main__':
    F = dict(grass=grass, bulb=bulb, path=path, brick=brick, dune=dune)
    for q in sys.argv[1:] or F: F[q]()
