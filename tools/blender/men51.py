"""The British soldier in the north, May 1944 (ukn): brown wool battledress with long trousers in canvas anklets, green helmet under a net. The submachine gunner wears a knitted cap, the sniper a beret, the machine gunner a leather jerkin.
blender -b --factory-startup -P tools/blender/men51.py -- ukn body|bake [class|all]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(__file__))
import men, men44, men45, heads, men46, men48; from men48 import *
SERGE = (.112, .086, .046); SERGEF = (.178, .142, .082); WEBB = (.205, .196, .112); JERKIN = (.112, .060, .030); KNIT = (.128, .100, .054); BERET = (.026, .058, .034); HELM = (.062, .070, .038); BOOTN = (.030, .022, .017); WET = (.075, .062, .042)
heads.kind('ukn', **{**heads.KIND['uk'], 'skin': (.462, .275, .200)}); HAIR['ukn'] = (.120, .062, .028)
T_N = [(1.545, .0615, .0635, -.018), (1.50, .088, .079, -.018), (1.465, .141, .097, -.014), (1.42, .180, .118, -.010), (1.36, .194, .133, -.004), (1.27, .197, .142, .000), (1.17, .194, .142, .003), (1.08, .188, .138, .004), (1.045, .180, .131, .004), (1.028, .168, .124, .004), (1.000, .165, .122, .003), (.965, .166, .123, .002), (.94, .166, .123, .000)]
R_N = [(0, .066), (.05, .071), (.15, .069), (.285, .064), (.40, .057), (.470, .0525), (.492, .0485), (.500, .0465), (.545, .0450)]
RS.update(ukn=R_N); ROWS.update(ukn=T_N); MUD = (.105, .085, .058)
def soaked(fn, much=.9, up=.26):
    """Wet and dark below, with sand from the beach on it."""
    def c(Q): k = fn(Q); d = np.clip(much * fbm(Q[0] * 20, Q[1] * 20, Q[2] * 20, 521) + .8 * ss(up, .02, Q[2]) - .40, 0, .55)[:, None]; return k * (1 - d) + np.array(MUD, np.float32) * d
    return c
def trousers(m, colour, top=.985, boot=.190):
    """Wide wool trousers that hang over the anklets; a big pocket on the left thigh."""
    rs = [(boot - .025, .0620), (boot, .0700), (boot + .030, .0850), (.30, .0860), (.42, .0850), (.505, .0885), (.60, .0930), (.75, .1060), (.88, .1135)]
    def f(P):
        x, y, z = sx(P); cx = np.interp(z, (.1, .505, .93), (.105, .102, .097)).astype(np.float32); cy = np.interp(z, (.1, .32, .505, .93), (-.022, -.010, .008, -.004)).astype(np.float32); R = np.interp(z, [a for a, _ in rs], [b for _, b in rs]).astype(np.float32); d = np.sqrt((x - cx) ** 2 + ((y - cy) / 1.06) ** 2) - R; d = np.maximum(d, boot - .025 - z); d = np.maximum(smin(np.maximum(d, z - .95), loft(P, [(top, .152, .112, 0), (.93, .177, .132, -.004), (.84, .162, .127, -.006), (.80, .09, .09, 0)]), .05), z - top); return smax(d, .0095 - np.abs(P[0]) - np.maximum(0, z - .775) * .9, .012)
    pocket = lambda Q: (lambda s, z: (ss(.080, .076, np.abs(s)) * ss(.0, .004, .770 - z) * ss(.0, .004, z - .585) * (Q[0] < -.03), s, z))(np.arctan2(Q[1] - .0, np.abs(Q[0]) - .1) * .108 - .085, Q[2])
    def fold(Q):
        x, y, z = Q; a = np.arctan2(np.abs(x) - .1, y); ring = ridge(np.cos(a) * 1.1 + 4 * np.sign(x), np.sin(a) * 1.1, z * 15 + .8 * np.sin(a), 541); near = .30 + 1.0 * np.exp(-((z - .505) / .08) ** 2) + 1.5 * np.exp(-((z - boot - .035) / .050) ** 2); calm = 1 - (1 - ss(.004, .032, np.abs(x))) * ss(.84, .78, z); crease = np.exp(-(a / .09) ** 2) * (y > 0) * ss(.30, .40, z); k, s, h = pocket(Q); return (.0088 * ring * near * (1 - .5 * k) + .0054 * ridge(x * 8, y * 8, z * 9, 543) + .0030 * crease) * calm + .0052 * k + .0034 * k * ss(.700, .704, h)
    def c(Q):
        k = tone(Q, colour, .13, low=.55, dirt=MUD); p, s, h = pocket(Q); on = (Q[0] < -.03) & (np.abs(s) < .086) & (h > .578) & (h < .776); e = np.exp(-((np.abs(s) - .078) / .0022) ** 2) + np.exp(-((h - .702) / .0022) ** 2) + np.exp(-((h - .587) / .0022) ** 2); k *= (1 - .45 * np.clip(e, 0, 1) * on)[:, None]; k[on & (np.hypot(s, h - .716) < .0062)] = (.050, .040, .026); seam = np.exp(-((np.abs(np.arctan2(np.abs(Q[0]) - .1, Q[1])) - 1.57) / .018) ** 2) * (np.abs(Q[0]) > .15) * .3; return k * (1 - seam)[:, None]
    m.add('legs', C.Clay((-.27, -.19, boot - .04), (.27, .19, top + .01), .0040).shape(f, fold), soaked(c, .7, .42), 1200, skin='legs', weave=420)
def band_n(Q, k):
    """Waistband of the blouse, its buckle, and the cuffs."""
    x, y, z = Q; w = np.exp(-((z - 1.036) / .0022) ** 2) * .5 * (np.abs(x) < .21); k = k * (1 - w)[:, None]; b = (y > .08) & (np.hypot((x + .060) / 1.4, z - 1.006) < .0100) & (np.hypot((x + .060) / 1.4, z - 1.006) > .0058); k[b] = (.13, .12, .10); u, r, e = along(sx(Q)); k[(np.abs(u - .497) < .0022) & (np.abs(x) > .3)] *= .55; return k
def patchwork(Q): return band_n(Q, tone(Q, SERGE, .14, low=1.0, dirt=MUD))
def jerkinpaint(Q):
    """Leather waistcoat over the wool: worn pale on the seams, four big buttons."""
    x, y, z = Q; k = band_n(Q, tone(Q, SERGE, .14, low=1.0, dirt=MUD)); u, r, e = along(sx(Q)); hole = .034 + .012 * np.sin(np.arctan2(e[1], e[2]) * 2); on = ((u < hole) | (r > .100 + .02 * np.clip(1.30 - z, 0, 1))) & (z > .948); l = tone(Q, JERKIN, .26); worn = np.clip(.8 * fbm(x * 11, y * 11, z * 11, 551) + .7 * np.exp(-((np.hypot(np.abs(x) - .165, y + .012)) / .040) ** 2) * (z > 1.36) - .10, 0, .6)[:, None]; l = l * (1 - worn) + np.array((.205, .125, .066), np.float32) * worn; st = np.exp(-((z - 1.375) / .0022) ** 2) * (np.abs(x) < .17) + np.exp(-((x - .024) / .0024) ** 2) * (y > .03); l *= (1 - .55 * np.clip(st, 0, 1))[:, None]; l[(y > .03) & (np.abs(np.abs(x) - .118) < .050) & (np.abs(z - 1.135) < .0022)] *= .4
    for b in (1.405, 1.300, 1.195, 1.095): l[(y > .03) & (np.hypot(x - .010, z - b) < .0115)] = (.030, .020, .013)
    k[on] = l[on]; k[(np.abs(u - hole) < .0040) & (r < .100) & (np.abs(x) > .12) & (z > .95)] *= .35; return k
def netgreen(Q):
    """Green helmet under a string net with strips of cloth tied into it."""
    net = (lambda a, z: np.minimum(np.abs((a * 7 + z / .021) % 1 - .5), np.abs((a * 7 - z / .021) % 1 - .5)))(np.arctan2(Q[0], Q[1] + .012), Q[2] + .55 * np.hypot(Q[0], Q[1] + .012)); k = tone(Q, HELM, .22); w = ss(.13, .06, net)[:, None] * .9; return k * (1 - w) + np.array((.105, .088, .046), np.float32) * w
def rags(m): leaves(m, 'twigs', ring_spots(1.756, .106, .124, -.012, 15, 41, 3, .55, .02) + ring_spots(1.796, .070, .084, -.012, 9, 43, 3, .55, .30) + [((0, -.01, 1.822), (.3, .1, 1), 3, .5)], 'head', 45, cols=((.060, .062, .030), (.100, .072, .036), (.052, .040, .022), (.085, .090, .045)), L=.052, W=.0190)
def comforter(m):
    """Knitted wool cap, rolled up at the edge and folded flat at the crown."""
    rows = [(1.846, .030, .052, -.022), (1.836, .058, .084, -.020), (1.806, .0830, .1050, -.018), (1.765, .0920, .1140, -.016), (1.735, .0945, .1155, -.015), (1.690, .0945, .1150, -.014)]
    def f(P): d = loft(P, rows); shell = np.maximum(np.maximum(d, -(d + .0130)), 1.700 + .10 * np.clip(-P[1] - .02, 0, .1) * -1 - P[2]); roll_ = np.sqrt((d - .0040) ** 2 + ((P[2] - 1.722 + .16 * np.clip(-P[1], 0, .12)) * .42) ** 2) - .0085; return smin(shell, roll_, .004)
    fold = lambda Q: .0036 * ridge(Q[0] * 12, Q[1] * 12, Q[2] * 12, 561) * ss(1.735, 1.755, Q[2]) + .0030 * np.exp(-((Q[0] + .02 * np.sin(Q[1] * 30)) / .006) ** 2) * ss(1.80, 1.83, Q[2])
    def c(Q): k = tone(Q, KNIT, .16); rib = np.sin(np.arctan2(Q[0], Q[1] + .015) * 64) > .25; k[rib] *= .80; k *= (1 - .45 * np.exp(-((Q[2] - 1.744 + .16 * np.clip(-Q[1], 0, .12)) / .0035) ** 2))[:, None]; return k
    m.add('cap', C.Clay((-.13, -.16, 1.66), (.13, .13, 1.865), .0024).shape(f, fold), c, 620, 'knit', 'head', r=1.0, weight=1.3, bump=.8)
def beret(m):
    """Green beret: a leather band, the crown pulled down over the right ear."""
    q_ = lambda P: turn_(P, (.018, -.012, 1.768), (-6, 15, 0))
    def f(P): x, y, z = q_(P); crown = ell((x, y, z), (.012, -.004, .006), (.128, .136, .036)); d = loft(P, [(1.790, .088, .110, -.015), (1.745, .0935, .1150, -.015), (1.700, .0935, .1150, -.015)]); band_ = np.maximum(d, np.maximum(1.722 - P[2], P[2] - 1.775)); s = smin(crown, band_, .016); return np.maximum(np.maximum(s, -(s + .0060)), 1.722 - P[2]) if False else np.maximum(s, -np.minimum(np.maximum(d + .006, P[2] - 1.770), 9))
    fold = lambda Q: .0042 * ridge(Q[0] * 9, Q[1] * 9, Q[2] * 11, 571) * ss(1.735, 1.755, Q[2]) + .0016 * ss(1.735, 1.732, Q[2])
    def c(Q): k = tone(Q, BERET, .16); b = Q[2] < 1.7335; k[b] = (.016, .014, .012); pin = (Q[1] > .06) & (np.hypot(Q[0] + .034, (Q[2] - 1.757) * .8) < .0085); k[pin] = (.20, .17, .10); return k
    m.add('hat', C.Clay((-.17, -.17, 1.69), (.18, .15, 1.845), .0024).shape(f, fold), c, 560, 'cloth', 'head', r=1.0, weave=900, weight=1.3, bump=.5)
def web(m, name, new=None): return As(m, {name: new or name}, soaked(lambda Q: tone(Q, WEBB, .15), .5, .2))
N_ = ['collar', 'legs', 'leggings', 'boots', 'belt', 'face', 'handR', 'handL', 'boards']; NC = ['coat'] + N_
WEAR['ukn'] = {'rifle': NC + ['helmet', 'chin', 'twigs', 'pouches', 'yoke', 'sack', 'flask'], 'smg': NC + ['cap', 'scarf', 'pouches', 'yoke', 'bag', 'flask'], 'mg': ['camo'] + N_ + ['helmet', 'chin', 'pouches', 'yoke', 'satchel', 'bag'], 'sniper': NC + ['hat', 'scarf', 'pouches', 'yoke', 'bag', 'flask']}
OVER.update({'cap'})
def sculpt50(side, only_=None):
    m = Man(side); want = lambda *n: only_ is None or any(x in only_ for x in n); rows = ROWS[side]; pk = [(s * .092, 1.292, .118, .130) for s in (1, -1)]; fl = [(s * .092, 1.366, .124, .046) for s in (1, -1)]
    if want('coat'): jacket(As(m, {'coat': 'coat'}), T_N, R_N, .945, SERGE, SERGEF, pk=pk, fl=fl, gather=2.1, big=1.35, cuff=.497, loose=.3, weave=420, dirt=MUD, paint=patchwork)
    if want('camo'): jacket(As(m, {'coat': 'camo'}, jerkinpaint, r=.62), [(z, a + .002, b + .002, c) for z, a, b, c in T_N], R_N, .945, SERGE, SERGEF, gather=.7, big=1.0, cuff=.497, loose=.3, weave=420, dirt=MUD)
    if want('collar'): collar45(m, SERGE, .0815, .029, .024, .010, weave=420)
    if want('boards'): boards46(m, rows, SERGE, tuple(np.array(SERGE) * .7))
    if want('legs'): trousers(m, SERGE)
    if want('leggings'): anklets(web(m, 'leggings'))
    if want('boots'): shoes(As(m, {'boots': 'boots'}, soaked(lambda Q: tone(Q, BOOTN, .2) * np.where(Q[2] < .014, .6, 1)[:, None], .8, .10)), BOOTN, .108)
    if want('belt'): straps(m, rows, 1.0, WEBB)
    if want('helmet'): dish(As(m, {'helmet': 'helmet', 'chin': 'chin'}), netgreen, True)
    if want('twigs'): rags(m)
    if want('cap'): comforter(m)
    if want('hat'): beret(m)
    if want('pouches'): bren_pouches(web(m, 'pouches'), rows)
    if want('yoke'): yoke(web(m, 'yoke'), rows)
    if want('sack'): haversack(As(m, {'sack': 'sack'}, lambda Q: (lambda k, r, s: np.where(r[:, None], tone(Q, (.090, .098, .055), .2), np.where(s[:, None], np.array(WEBB, np.float32) * 1.15, k)))(tone(Q, WEBB, .16, dirt=MUD), np.hypot(Q[1] + .190, Q[2] - 1.415) < .0475, np.abs(np.abs(Q[0]) - .066) < .010)))
    if want('satchel'): satchel(web(m, 'satchel'))
    if want('scarf'): scarf(m, (.165, .150, .085))
    if want('bag'): hipbag(m, -.200, WEBB, (.026, .095, .090), .915, -.030)
    if want('flask'): hipbag(m, .200, (.110, .092, .050), (.036, .060, .080), .905, -.070, 'flask')
    if want('face'): face44(m)
    if want('handR', 'handL'): hands44(m)
    return m
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; side = A[0]; t0 = time.time()
    if A[1] == 'body':
        m = sculpt50(side, None if A[2] == 'all' else set(WEAR[side][A[2]]))
        for c in WEAR[side] if A[2] == 'all' else A[2:]: look(m, f'{side}_body_{c}', BODY, WEAR[side][c]); look(m, f'{side}_head_{c}', HEAD[:1], WEAR[side][c], (560, 620), 75)
    elif A[1] == 'bake': bake(sculpt50(side))
    print('took', round(time.time() - t0))
