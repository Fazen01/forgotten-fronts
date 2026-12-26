"""Paints every branch and leaf of the northern forest: spruce, beech, birch, pine, bracken, blueberry, moss, in autumn and in summer.
Same brushes as the jungle (jungle.py): each needle and leaf has its own shape, colour, slope and light that shines through.
python tools/gen/forest.py [cell ...]   without names: everything, then packs forest.webp + forest_n.webp (4096 x 2048)."""
import sys, os, numpy as np
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jungle as J
from jungle import Cell, C3, PAL, PROF, twig, fill, paint, fit, fern, f32
J.TMP = TMP = os.path.join(os.path.dirname(J.TMP), 'forest'); os.makedirs(TMP, exist_ok=True); pi = np.pi; up = -pi / 2
PAL.update({
    'spruce': (C3(.011, .030, .011), C3(.046, .086, .027), C3(.10, .14, .06)), 'spruce tip': (C3(.034, .072, .018), C3(.090, .145, .036), C3(.15, .2, .08)), 'pine': (C3(.026, .058, .022), C3(.085, .135, .050), C3(.15, .2, .1)), 'juniper': (C3(.024, .055, .028), C3(.080, .130, .068), C3(.15, .2, .13)),
    'gold': (C3(.21, .098, .016), C3(.44, .240, .034), C3(.48, .30, .09)), 'copper': (C3(.105, .036, .011), C3(.270, .102, .024), C3(.33, .155, .055)), 'lemon': (C3(.27, .190, .022), C3(.50, .370, .050), C3(.52, .41, .13)), 'green gold': (C3(.085, .110, .015), C3(.24, .235, .030), C3(.30, .28, .09)),
    'bracken': (C3(.080, .034, .013), C3(.230, .108, .040), C3(.20, .10, .04)), 'straw': (C3(.090, .064, .028), C3(.235, .172, .080), C3(.26, .20, .11)), 'summer': (C3(.050, .120, .016), C3(.130, .240, .034), C3(.22, .32, .09)), 'summer beech': (C3(.032, .092, .013), C3(.088, .185, .024), C3(.18, .28, .08)),
    'lichen': (C3(.145, .175, .125), C3(.34, .39, .29), C3(.3, .35, .25)), 'deadwood': (C3(.060, .050, .040), C3(.165, .142, .115), C3(.2, .17, .14)), 'berry': (C3(.030, .072, .015), C3(.092, .150, .030), C3(.17, .22, .07)), 'berry red': (C3(.150, .030, .014), C3(.330, .085, .028), C3(.36, .14, .06)), 'bark red': (C3(.075, .042, .026), C3(.170, .100, .062), C3(.2, .13, .09)),
})
def needles(c, pts, L, W, step, pal, k=.45, spread=.80, dark=1., tr=.40, bare=0., tip=1.):
    """A twig full of needles, from its foot to its end."""
    R = c.R; P = np.array(pts, float); seg = np.hypot(*np.diff(P, axis=0).T); S = np.concatenate([[0], np.cumsum(seg)]); n = max(2, int(S[-1] * (1 - bare) / step))
    c.stem(P, max(.8, W * .55), .6, 'bark red', .4, .15)
    for i in range(n):
        s = S[-1] * (bare + (1 - bare) * (i + R.random()) / n); q = s / S[-1]; j = min(len(seg) - 1, int(np.searchsorted(S, s, 'right') - 1)); d = P[j + 1] - P[j]; a = np.arctan2(d[1], d[0]); b = P[j] + d * (s - S[j]) / max(seg[j], 1e-6); sg = -1 if i % 2 else 1; an = a + sg * spread * R.uniform(.35, 1.25) * (1 - .55 * q ** 3)
        c.leaf(b[0], b[1], an, L * R.uniform(.75, 1.15) * (1 - .25 * q ** 4), W, 'pin', pal, np.clip(k + R.normal(0, .22) + .20 * q, 0, 1), (R.normal(0, .30), R.normal(0, .30)), 0, .35, .1, (0, 0, 0), .001, tr, dark=dark * R.uniform(.82, 1.12), ao=.16, blur=1.1)
    if tip: [c.leaf(P[-1][0], P[-1][1], a + o, L * .85, W, 'pin', 'spruce tip' if pal == 'spruce' else pal, .7, (0, 0), 0, .3, .1, (0, 0, 0), .001, tr, ao=.1, blur=1.) for o in (-.5, -.2, .15, .45)]
def bend(x, y, a, L, turn, n=6, wob=0., R=None):
    """Points of a twig that turns by `turn` on its way."""
    P = [np.array([x, y], float)]
    for i in range(n): b = a + turn * (i + .5) / n + (R.normal(0, wob) if wob else 0); P.append(P[-1] + np.array([np.cos(b), np.sin(b)]) * L / n)
    return P
def bough(seed, w=1024, h=512, n=27, cones=0, gaps=.0, lichen=0, k=.42, first=.05, tipk=1.):
    """A branch of a spruce from above: a stalk, twigs on both sides, smaller twigs on these, all full of needles."""
    c = Cell(w, h, seed); R = c.R; y0 = h / 2; env = lambda t: min(1, .30 + t * 4.2) * (1 - t) ** .80; layers = []
    for lay, (dark, share) in enumerate(((.50, .8), (.98, 1.))):
        for sg in (-1, 1):
            for i in range(n):
                t = first + (.985 - first) * (i + .5 * (sg > 0) + R.uniform(-.25, .25)) / n
                if R.random() > share or R.random() < gaps: continue
                a = 1.12 - .52 * t + R.normal(0, .08) + (.18 if lay == 0 else 0); L = min(h * .485 * env(t) / np.sin(a) * (R.uniform(.50, 1.08) if R.random() < .55 else R.uniform(.85, 1.08)), (w * .992 - w * .97 * t) / max(np.cos(a), .1)); L = max(L, 16); layers.append((lay + R.random() * .55 + t * .4, sg, w * .97 * t, a, L, dark))
    c.stem([(0, y0), (w * .3, y0 + 2), (w * .6, y0 - 2), (w * .95, y0)], 5.5, 1.4, 'bark red', .4, .2)
    for z, sg, x, a, L, dark in sorted(layers):
        y = y0 + np.interp(x / w, (0, .3, .6, .95), (0, 2, -2, 0)); turn = -sg * R.uniform(.05, .35); P = bend(x, y, sg * a, L, turn, 6, .04, R); m = int(L / 17); jobs = []
        for j in range(m):
            u = (j + .6) / (m + .3); q = P[int(u * 6)] + (P[min(6, int(u * 6) + 1)] - P[int(u * 6)]) * (u * 6 % 1); s2 = 1 if j % 2 else -1; b = sg * a + turn * u; l2 = min(L * .42 * (1 - u) ** .7 + 7, 62) * R.uniform(.7, 1.1)
            if R.random() < .12 + gaps: continue
            jobs.append((q, b + s2 * R.uniform(.55, .85), l2))
        for q, b, l2 in jobs: needles(c, bend(q[0], q[1], b, l2, -np.sign(np.sin(b)) * .12, 3), 10.5, 2.3, 2.5, 'spruce', k - .05, dark=dark * R.uniform(.80, 1.0))
        needles(c, P, 11., 2.4, 2.3, 'spruce', k + .05, dark=dark, tip=1.)
        if lichen and R.random() < lichen:
            for _ in range(14): u = R.uniform(.05, .6); q = P[int(u * 6)]; c.leaf(q[0] + R.normal(0, 4), q[1] + R.normal(0, 4), R.uniform(0, 6.3), R.uniform(9, 26), 1.7, 'pin', 'lichen', R.random(), (0, 0), R.normal(0, .4), .1, .1, (0, 0, 0), .001, .6, ao=.1, blur=1.)
    needles(c, [(w * .55, y0), (w * .8, y0), (w * .985, y0)], 11, 2.4, 2., 'spruce', .5, .7)
    for i in range(cones): x = w * R.uniform(.45, .8); y = y0 + (1 if i % 2 else -1) * h * R.uniform(.05, .20); a = R.normal(0, .5); cone(c, x, y, a)
    return fit(c)
def cone(c, x, y, a, L=62, W=21):
    R = c.R; c.leaf(x, y, a, L, W, 'oval', 'bracken', .35, (0, 0), 0, .3, 1.2, (0, 0, 0), .001, .05, ao=.5, blur=3)
    for r in range(11):
        u = (r + .5) / 11; hw = W * .5 * np.sqrt(max(0, 1 - (2 * u - 1) ** 2))
        for q in np.linspace(-.8, .8, 5): px, py = u * L, q * hw + (r % 2) * 1.6; c.leaf(x + px * np.cos(a) - py * np.sin(a), y + px * np.sin(a) + py * np.cos(a), a + q * .5, 8, 6, 'oval', 'bracken', np.clip(.55 + R.normal(0, .15), 0, 1), (.2 * q, .1), 0, .3, .5, (0, 0, 0), .001, .05, ao=.35, blur=1.2)
def deadbough(seed, w=1024, h=512):
    """The lower branches of a dark spruce wood: dead, bare, with grey lichen on them."""
    c = Cell(w, h, seed); R = c.R; y0 = h / 2; c.stem(bend(0, y0, 0, w * .96, .0, 9, .05, R), 5.2, 1.2, 'deadwood', .5, .2)
    for i in range(26):
        t = .10 + .86 * (i + R.random()) / 26; sg = 1 if i % 2 else -1; a = R.uniform(.55, 1.05); L = min(h * .46 * (1 - t) ** .6 * R.uniform(.35, 1.0) / np.sin(a), (w * .97 - w * t) / np.cos(a)); P = bend(w * .96 * t, y0, sg * a, max(L, 20), -sg * R.uniform(0, .5), 6, .09, R); c.stem(P, 2.4, .8, 'deadwood', R.uniform(.3, .8), .15)
        for j in range(int(L / 26)): u = R.uniform(.15, .95); q = P[int(u * 6)]; b = sg * a + R.choice([-1, 1]) * R.uniform(.5, 1.1); c.stem(bend(q[0], q[1], b, R.uniform(18, 70) * (1 - u * .5), R.normal(0, .3), 3, .08, R), 1.4, .6, 'deadwood', R.uniform(.3, .9), .1)
        for j in range(int(L / 7)): u = R.uniform(0, 1); q = P[min(5, int(u * 6))] + (P[min(6, int(u * 6) + 1)] - P[min(5, int(u * 6))]) * R.random(); [c.leaf(q[0], q[1], R.uniform(0, 6.3), R.uniform(5, 15), 1.7, 'pin', 'lichen', R.random(), (0, 0), R.normal(0, .5), .1, .1, (0, 0, 0), .001, .6, ao=.06, blur=1.) for _ in range(3)]
    return fit(c)
def leader(seed):
    """The top of a spruce."""
    c = Cell(512, 512, seed); R = c.R; ax = [(256, 510), (257, 380), (255, 200), (256, 14)]
    for lay in (.55, 1.):
        for i in range(13):
            t = i / 13; y = 490 - 440 * t
            for sg in (-1, 1): L = (205 * (1 - t) ** .9 + 26) * R.uniform(.8, 1.05); a = up + sg * (1.18 - .45 * t) + R.normal(0, .06); L = min(L, 246 / max(.2, abs(np.cos(a)))); P = bend(256, y, a, L, -sg * .30, 6, .03, R); [needles(c, bend(*P[j], a + s2 * .7, L * .30 * (1 - j / 7), 0, 3), 15, 3.1, 3.2, 'spruce', .45, dark=lay * .9) for j in range(1, 6) for s2 in (-1, 1)]; needles(c, P, 16, 3.2, 2.9, 'spruce', .5, dark=lay)
    needles(c, ax, 17, 3.3, 2.6, 'spruce', .55, .7); return fit(c)
def beech(seed, pal, w=1024, h=512, n=17, full=1., LL=47, LW=28):
    """A flat branch of a beech or birch from above, leaves left and right like tiles. pal: {colour: share}."""
    c = Cell(w, h, seed); R = c.R; y0 = h / 2; G = []; names, share = list(pal), np.array(list(pal.values()), float); share /= share.sum(); pick = lambda: names[int(R.choice(len(names), p=share))]
    st = lambda: dict(veins=(7, .85, .17), tr=.95, brown=.12, tilt=.30, fold=.30)
    G.append((.2, ([(-1, 'stem', bend(0, y0, 0, w * .95, 0, 10, .03, R), 4.6)] + [(R.random(), 'leaf', np.array([w * R.uniform(.12, .95), y0 + R.normal(0, 5)]), R.choice([-1, 1]) * R.uniform(.3, 1.2), LL * R.uniform(.7, 1.1), LW * R.uniform(.7, 1.1), R.random(), np.array([0, y0])) for _ in range(34)], dict(prof='ovate', pal=pick(), age=0., pet=0., **st()))))
    for i in range(n):
        for sg in (-1, 1):
            if R.random() > full: continue
            t = .05 + .88 * (i + .5 * (sg > 0) + R.uniform(-.2, .2)) / n; a = .92 - .25 * t + R.normal(0, .08); L = min(h * .40 * min(1, .45 + t * 3) * (1 - t) ** .55 / np.sin(a) * R.uniform(.8, 1.1), (w * .94 - w * .95 * t) / np.cos(a)); L = max(L, 30); G.append((R.random() * .8 + t * .3, twig(c, w * .95 * t, y0, sg * a, L, 2.0, max(4, int(L / 17 * full)), LL, LW, 'ovate', pick(), 1., .48, hang=0, **st())))
    paint(c, G); return fit(c, 9)
def spray(seed, pal, stems, L, leaves, LL, LW, prof='ovate', fan=.13, wide=4, r=2.2, veins=(7, .85, .17), droop=0., tr=.92, brown=.08):
    """The end of a branch, growing upward from the middle of the lower edge."""
    c = Cell(512, 512, seed); R = c.R; G = []; names, share = list(pal), np.array(list(pal.values()), float); share /= share.sum()
    for i in range(stems): o = i - (stems - 1) / 2; a = up + o * fan + R.normal(0, .07); G.append((R.uniform(0, 1.3), twig(c, 256 + o * wide, 508, a, R.uniform(*L) * (1 - .04 * abs(o)), r, leaves, LL, LW, prof, names[int(R.choice(len(names), p=share))], 1.05, .45, veins=veins, tr=tr, brown=brown, tilt=.32)))
    paint(c, fill(G)); return fit(c)
def pine(seed, tufts=11, L=62):
    """Ends of a pine branch: brushes of long needles."""
    c = Cell(512, 512, seed); R = c.R; T = []
    for i in range(tufts): o = i - (tufts - 1) / 2; a = up + o * .165 + R.normal(0, .08); l = R.uniform(210, 410) * (1 - .05 * abs(o)); T.append((R.random(), bend(256 + o * 3, 508, a, l, -np.sign(o) * R.uniform(.0, .5), 6, .05, R), a, l))
    for z, P, a, l in T: c.stem(P, 4.0, 2.2, 'bark red', .5, .2)
    for z, P, a, l in sorted(T, key=lambda q: q[0]):
        Q = P[3:]; needles(c, Q, L, 2.9, 1.0, 'pine', .45, .95, dark=.55 + .5 * z, tr=.5, tip=1.); s = 1 if R.random() < .5 else -1; needles(c, bend(*P[3], a + s * .8, l * .28, -s * .4, 4), L * .85, 2.8, 1.1, 'pine', .45, .95, dark=.5 + .5 * z, tr=.5)
    return fit(c, 9)
def juniper(seed):
    c = Cell(512, 512, seed); R = c.R
    for i in range(46): z = i / 46; x = 256 + R.normal(0, 70) * (.5 + z * .5); a = up + (x - 256) / 260 + R.normal(0, .16); L = R.uniform(170, 480) * (1 - abs(x - 256) / 420); P = bend(x * .5 + 128, 510, a, min(L, 485), 0, 6, .05, R); [needles(c, bend(*P[j], a + s * .55, L * .22, 0, 3), 15, 3., 2.8, 'juniper', .45, .8, dark=.45 + .6 * z) for j in range(1, 6) for s in (-1, 1)]; needles(c, P, 16, 3., 2.8, 'juniper', .5, .8, dark=.45 + .6 * z)
    return fit(c)
def grass(seed, pal, n=230, lo=150, hi=490, W=(4.5, 9), heads=0):
    """A tuft of forest grass; pal: {colour: share}."""
    c = Cell(512, 512, seed); R = c.R; names, share = list(pal), np.array(list(pal.values()), float); share /= share.sum()
    for i in range(n): x = 256 + R.normal(0, 24); a = up + (x - 256) / 70 + R.normal(0, .24); z = i / n; L = min(R.uniform(lo, hi), 480 / max(.4, abs(np.sin(a))), 245 / max(.05, abs(np.cos(a)))); c.leaf(x, 511, a, L, R.uniform(*W), 'blade', names[int(R.choice(len(names), p=share))], R.random(), (R.normal(0, .25), R.normal(0, .15)), np.sign(np.cos(a)) * R.uniform(0, .5) * (1 if R.random() < .85 else -.5), .3, .1, (0, 0, 0), .12, .85, dark=.55 + .45 * z, ao=.2, blur=2, brown=(R.random() < .3) * .3, stripe=1.2)
    for i in range(heads): x = 256 + R.normal(0, 30); a = up + (x - 256) / 85 + R.normal(0, .1); L = R.uniform(330, 470); P = bend(x, 511, a, L, np.sign(np.cos(a)) * .25, 6); c.stem(P, 1.6, .9, 'straw', .7, .1); [c.leaf(*(P[-1] + (P[-2] - P[-1]) * R.random()), a + R.normal(0, .5), R.uniform(12, 24), 3.4, 'lance', 'straw', R.random(), (0, 0), 0, .2, .2, (0, 0, 0), .01, .6, ao=.1, blur=1.) for _ in range(26)]
    return fit(c)
def bramble(seed):
    """Blackberry: long arched stems with leaves in threes, green and already red."""
    c = Cell(512, 512, seed); R = c.R; jobs = []
    for i in range(9):
        o = i - 4; P = bend(256 + o * 5, 510, up + o * .16, R.uniform(330, 520), np.sign(o or 1) * R.uniform(.5, 1.3), 8, .05, R); P = [np.clip(p, (14, 14), (498, 512)) for p in P]; jobs.append((-1, 'stem', P)); [jobs.append((R.random(), 'leaf', P[j], R.uniform(0, 6.28))) for j in range(1, 9) for _ in range(2)]
    for j in sorted(jobs, key=lambda q: q[0]):
        if j[1] == 'stem': c.stem(j[2], 2.6, 1.2, 'berry red', .5, .2); continue
        pal = R.choice(['deep', 'mid', 'berry red', 'copper'], p=[.40, .30, .16, .14]); z = R.uniform(.72, 1.1)
        for da, f in ((-1.15, .85), (1.15, .85), (0, 1.)): a = j[3] + da; q = j[2] + np.array([np.cos(j[3]), np.sin(j[3])]) * 12; c.leaf(q[0], q[1], a, 62 * z * f, 40 * z * f, 'ovate', pal, R.uniform(.2, .8), tuple(R.normal(0, .3, 2)), 0, .35, .3, (7, .8, .25), .06, .8, dark=.5 + .55 * j[0], ao=.45, blur=4, brown=(R.random() < .3) * .4)
    return fit(c, 9)
def bare(seed):
    """Twigs of a beech that has lost its leaves, a few still hanging on."""
    c = Cell(512, 512, seed); R = c.R; L = []
    def go(x, y, a, l, r, d):
        P = bend(x, y, a, l, R.normal(0, .25), 6, .10, R); c.stem(P, r, r * .55, 'deadwood', R.uniform(.3, .7), .15)
        if d: [go(*P[j], a + s * R.uniform(.35, .75), l * R.uniform(.35, .6), r * .55, d - 1) for j, s in zip(R.integers(1, 6, 5), (1, -1, 1, -1, 1))]
        elif R.random() < .16: L.append((P[-1], a))
    [go(256 + o * 4, 510, up + o * .24, R.uniform(230, 390), 3.4, 2) for o in (-2, -1, 0, 1, 2)]; [c.leaf(p[0], p[1], a + R.normal(0, .6), 38, 23, 'ovate', 'copper', R.random(), tuple(R.normal(0, .3, 2)), 0, .4, .3, (7, .85, .2), .05, .9, ao=.2, brown=.4) for p, a in L]; return fit(c, 10)
def flowers(seed, kinds):
    """A bunch of the meadow: grass with flowers on tall stems."""
    c = grass(seed, {'summer': .6, 'grass': .4}, 120, 120, 330); R = c.R
    for i in range(16):
        k = kinds[i % len(kinds)]; x = 256 + R.normal(0, 60); a = up + (x - 256) / 200 + R.normal(0, .08); P = bend(256 + (x - 256) * .4, 510, a, R.uniform(300, 470), 0, 6, .04, R); p = np.clip(P[-1], (34, 34), (478, 480)); c.stem(P[:-1] + [p], 1.7, 1.1, 'green stem', .6, .15)
        if k == 'daisy': [c.leaf(p[0], p[1], q * 2 * pi / 15, 25, 8, 'oval', 'white', .9, (0, 0), 0, .1, .3, (0, 0, 0), .01, .7, ao=.15, blur=2) for q in range(15)]; [c.leaf(p[0] - 7 + R.normal(0, 3), p[1] + R.normal(0, 4), 0, 10, 9, 'oval', 'lemon', 1., (0, 0), 0, 0, .6, (0, 0, 0), .01, .2, ao=.1) for _ in range(5)]
        if k == 'fire': [c.leaf(P[j][0] + (P[j + 1][0] - P[j][0]) * f, P[j][1] + (P[j + 1][1] - P[j][1]) * f, R.uniform(0, 6.3), 19 * (1.2 - .13 * j), 13 * (1.2 - .13 * j), 'ovate', 'pink', R.random(), tuple(R.normal(0, .2, 2)), 0, .3, .3, (4, .8, .15), .05, .9, ao=.3, blur=2) for j in (2, 3, 4, 5) for f in np.linspace(0, 1, 8)]
        if k == 'bell': [c.leaf(p[0], p[1], q * 2 * pi / 6 + .4, 21, 13, 'ovate', 'blue bell', R.random(), (0, 0), 0, .3, .4, (3, .8, .2), .05, .9, ao=.25, blur=2) for q in range(6)]
        if k == 'butter': [c.leaf(p[0], p[1], q * 2 * pi / 5, 15, 14, 'oval', 'lemon', .95, (0, 0), 0, .2, .4, (0, 0, 0), .01, .8, ao=.2, blur=2) for q in range(5)]
    return fit(c)
PAL['blue bell'] = (C3(.10, .09, .36), C3(.26, .24, .62), C3(.4, .38, .7))
def moss(seed, w=1024, h=256):
    """A fringe of moss with its little stalks, growing upward from the lower edge."""
    c = Cell(w, h, seed, 1); R = c.R
    for i in range(5200): z = i / 5200; x = R.uniform(0, w); y = h - R.uniform(0, 1) ** 2 * 70 * (1 - z * .5); L = R.uniform(14, 54) * (.7 + .6 * J.SOFT[int(x) % 1024, 3]); c.leaf(x, y + 6, up + R.normal(0, .5), L, R.uniform(3, 6), 'pin', 'moss', np.clip(R.normal(.35 + .4 * z, .2), 0, 1), tuple(R.normal(0, .25, 2)), R.normal(0, .3), .3, .1, (0, 0, 0), .001, .7, dark=.45 + .65 * z, ao=.14, blur=1.6)
    for i in range(60): x = R.uniform(0, w); P = bend(x, h - 20, up + R.normal(0, .2), R.uniform(70, 150), R.normal(0, .3), 4); c.stem(P, 1.1, .8, 'berry red', .6, .1); c.leaf(P[-1][0], P[-1][1], up + R.normal(0, .8), 13, 6, 'oval', 'bracken', .9, (0, 0), 0, .2, .4, (0, 0, 0), .01, .5, ao=.1)
    c.A[:3] = 0; return c
AUT = {'gold': .52, 'copper': .30, 'lemon': .08, 'green gold': .10}; COP = {'copper': .74, 'gold': .20, 'bracken': .06}; LEM = {'lemon': .62, 'gold': .22, 'green gold': .16}
CELLS = {  # name: (x, y, w, h, painter)
    'boughA': (0, 0, 1024, 512, lambda: bough(11, gaps=.13, k=.36)), 'boughB': (1024, 0, 1024, 512, lambda: bough(12, n=22, cones=3, gaps=.20, lichen=.35, k=.32)), 'boughD': (2048, 0, 1024, 512, lambda: deadbough(13)), 'bracken': (3072, 0, 1024, 512, lambda: fern(1024, 512, 14, 17, 21, 'bracken', L0=1.0, open_=1.25, lace=.17)),
    'fern': (0, 512, 1024, 256, lambda: fern(1024, 256, 25, 40, 11, L0=.98, open_=1.3)), 'moss': (0, 768, 1024, 256, lambda: moss(16)), 'beechG': (1024, 512, 1024, 512, lambda: beech(17, AUT, full=.86)), 'beechC': (2048, 512, 1024, 512, lambda: beech(18, COP, full=.70)), 'pineA': (3072, 512, 512, 512, lambda: pine(19)), 'pineB': (3584, 512, 512, 512, lambda: pine(20, 9, 56)),
    'goldA': (0, 1024, 512, 512, lambda: spray(21, AUT, 15, (190, 390), 10, 60, 36)), 'copperA': (512, 1024, 512, 512, lambda: spray(22, COP, 12, (190, 390), 8, 60, 36)), 'birchY': (1024, 1024, 512, 512, lambda: spray(23, LEM, 17, (240, 420), 11, 33, 25, fan=.10, r=1.4, veins=(5, .8, .16))), 'birchS': (1536, 1024, 512, 512, lambda: spray(24, {'summer': .8, 'mid': .2}, 19, (240, 420), 14, 35, 26, fan=.10, r=1.4, veins=(5, .8, .16))),
    'beechS': (2048, 1024, 512, 512, lambda: spray(25, {'summer beech': .75, 'summer': .25}, 17, (190, 390), 11, 60, 36)), 'berry': (2560, 1024, 512, 512, lambda: spray(26, {'berry': .72, 'berry red': .28}, 27, (200, 430), 13, 30, 18, 'oval', .085, 5, 1.5, (4, .8, .12), brown=.15)), 'bramble': (3072, 1024, 512, 512, lambda: bramble(27)), 'straw': (3584, 1024, 512, 512, lambda: grass(28, {'straw': .72, 'dry': .12, 'grass': .16}, heads=9)),
    'leader': (0, 1536, 512, 512, lambda: leader(31)), 'bare': (512, 1536, 512, 512, lambda: bare(32)), 'ivy': (1024, 1536, 1024, 512, lambda: J.climber(33)), 'juniper': (2048, 1536, 512, 512, lambda: juniper(34)), 'green': (2560, 1536, 512, 512, lambda: grass(35, {'summer': .55, 'grass': .33, 'straw': .12}, heads=7)), 'flowerA': (3072, 1536, 512, 512, lambda: flowers(36, ('daisy', 'butter', 'bell'))), 
    'flowerB': (3584, 1536, 256, 512, None), 'leafG': (3840, 1536, 256, 128, lambda: one(41, 'gold')), 'leafC': (3840, 1664, 256, 128, lambda: one(42, 'copper')), 'leafY': (3840, 1792, 256, 128, lambda: one(43, 'lemon')), 'leafB': (3840, 1920, 256, 128, lambda: one(44, 'dead')),
}
def one(seed, pal): c = Cell(256, 128, seed); c.leaf(6, 64, 0, 240, 112, 'ovate', pal, .55, (0, 0), .03, .35, .4, (7, .85, .3), .05, .8, ao=0, brown=.25); return c
def fire(seed):
    big = flowers(seed, ('fire',)); c = Cell(256, 512, seed)
    for a in ('C', 'A', 'NX', 'NY', 'T', 'H'): setattr(c, a, getattr(big, a)[:, 128:384].copy())
    return fit(c)
CELLS['flowerB'] = (3584, 1536, 256, 512, lambda: fire(37))
def do(n): CELLS[n][4]().save(n)
def pack():
    c = np.zeros((2048, 4096, 4), np.uint8); n = np.full((2048, 4096, 3), (128, 128, 0), np.uint8)
    for k, (x, y, w, h, _) in CELLS.items(): z = np.load(os.path.join(TMP, k + '.npz')); c[y:y + h, x:x + w, :3] = z['c']; c[y:y + h, x:x + w, 3] = z['a']; n[y:y + h, x:x + w] = z['n']
    Image.fromarray(c).save(os.path.join(J.T, 'forest.webp'), quality=88, exact=True, method=5); Image.fromarray(n).save(os.path.join(J.T, 'forest_n.webp'), quality=86, method=5); print('packed', *(os.path.getsize(os.path.join(J.T, f)) // 1024 for f in ('forest.webp', 'forest_n.webp')), 'kB')
if __name__ == '__main__':
    av = sys.argv[1:]
    if av and av[0] == 'look': J.look(av[2:], av[1], k=float(os.environ.get('K', 1))); sys.exit()
    if av and av[0] == 'pack': pack(); sys.exit()
    with Pool(4) as pool: pool.map(do, av or list(CELLS), chunksize=1)
    if not av: pack()
