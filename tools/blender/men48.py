"""Soldiers of Tunisia in the spring of 1943: the British Eighth Army (uk: shirt with rolled sleeves, shorts, long socks, dish-shaped helmet) and the Italian Army (it: desert jacket, wound puttees, round helmet, black feathers of the Bersaglieri, sun helmet).
blender -b --factory-startup -P tools/blender/men48.py -- uk|it body|bake [class|all]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(__file__))
import men, men44, men45, heads, men46; from men46 import *
SAND = (.330, .248, .126); SANDP = (.440, .350, .205); DRILL = (.318, .240, .126); BLANCO = (.300, .262, .150); HOSE = (.215, .170, .095); BOOTB = (.036, .026, .019); DISH = (.330, .262, .150); BRASSY = (.36, .25, .085); FELTH = (.215, .160, .088); PUGG = (.330, .255, .135); BRONZED = (.400, .212, .134)
SAHARA = (.222, .196, .114); SAHARP = (.318, .286, .180); GRIGIO = (.142, .150, .102); FASCIA = (.158, .164, .114); GREENLEATHER = (.092, .088, .048); M33 = (.172, .165, .104); PITH = (.330, .262, .145); HOBNAIL = (.060, .036, .022); PLUME = ((.010, .014, .014), (.014, .024, .022), (.022, .030, .026), (.012, .016, .020))
HAIR.update(uk=heads.KIND['uk']['hair'], it=heads.KIND['it']['hair'])
T_UK = [(1.545, .0615, .0635, -.018), (1.50, .086, .077, -.018), (1.465, .138, .096, -.014), (1.42, .177, .116, -.010), (1.36, .190, .130, -.004), (1.27, .191, .138, .000), (1.17, .183, .135, .003), (1.08, .174, .129, .004), (1.025, .160, .120, .004), (.985, .152, .114, .003), (.93, .142, .108, .000)]
T_IT = [(1.545, .0615, .0635, -.018), (1.50, .087, .078, -.018), (1.465, .139, .096, -.014), (1.42, .177, .116, -.010), (1.36, .191, .131, -.004), (1.27, .193, .139, .000), (1.17, .185, .136, .003), (1.08, .174, .129, .004), (1.025, .162, .122, .004), (.985, .176, .135, .003), (.90, .209, .162, .000), (.79, .224, .181, -.002)]
RS.update(uk=[(0, .064), (.05, .069), (.13, .066), (.170, .0615), (.178, .0660), (.232, .0650), (.240, .0610)], it=[(0, .064), (.05, .069), (.15, .067), (.285, .062), (.40, .054), (.470, .0485), (.480, .0510), (.538, .0480), (.546, .0455)]); ROWS.update(uk=T_UK, it=T_IT)
def bare(Q, dust=.0):
    """Sunburnt skin, with dust on it."""
    k = tone(Q, BRONZED, .10); h = np.clip(.5 * noise(Q[0] * 160, Q[1] * 160, Q[2] * 160, 431), 0, .3)[:, None]; k = k * (1 - .35 * h); d = np.clip(.55 * fbm(Q[0] * 16, Q[1] * 16, Q[2] * 16, 433) + dust, 0, .55)[:, None]; return k * (1 - d) + np.array((.330, .225, .130), np.float32) * d
def forearms(m):
    """Bare arms from the rolled sleeve to the wrist."""
    A_ = [(.15, .0470), (.22, .0480), (.270, .0445), (.300, .0450), (.340, .0470), (.40, .0425), (.46, .0350), (.515, .0300), (.56, .0290)]
    def f(P): d = arms(P, A_); u, r, e = along(sx(P)); d = smin(d, cap(sx(P), tuple(EL + np.array((.004, -.010, .004))), tuple(EL + np.array((.012, -.018, -.010))), .030, .026), .02); return np.maximum(d, .16 - u)
    m.add('arms', C.Clay((-.68, -.14, .92), (.68, .22, 1.42), .0030).shape(f, lambda Q: .0011 * ridge(Q[0] * 26, Q[1] * 26, Q[2] * 26, 435)), lambda Q: bare(Q, .02), 420, 'skin', 'coat', r=.6, bump=.35)
def shorts(m, colour):
    """Wide khaki shorts down to the knee."""
    rs = [(.53, .1010), (.565, .1005), (.65, .1020), (.75, .1080), (.88, .1130)]; low = .560
    def f(P):
        x, y, z = sx(P); cx = np.interp(z, (.505, .93), (.104, .097)).astype(np.float32); cy = np.interp(z, (.505, .93), (.006, -.004)).astype(np.float32); R = np.interp(z, [a for a, _ in rs], [b for _, b in rs]).astype(np.float32); d = np.sqrt((x - cx) ** 2 + ((y - cy) / 1.07) ** 2) - R; d = np.maximum(smin(np.maximum(d, z - .95), loft(P, [(1.0, .163, .123, .003), (.95, .179, .133, .000), (.90, .176, .122, -.003), (.84, .140, .102, -.005), (.76, .070, .060, 0)]), .07), z - .995); return smax(d, .0095 - np.abs(P[0]) - np.maximum(0, z - .775) * .9, .012)
    def fold(Q):
        x, y, z = Q; a = np.arctan2(np.abs(x) - .1, y); s = np.sign(x); down = np.sin(a * 5 + 1.7 * s + 2.2 * noise(x * 5, y * 5, z * 3, 441)); calm = 1 - (1 - ss(.004, .032, np.abs(x))) * ss(.84, .78, z); crease = np.exp(-((a - .0) / .10) ** 2) * (y > 0); return (.0050 * down * ss(.90, .60, z) + .0058 * ridge(x * 9, y * 9, z * 9, 443) + .0036 * crease * ss(.90, .80, z)) * calm + .0026 * ss(low + .040, low + .036, z)
    post = lambda P, d: smax(np.maximum(d, np.where((P[2] < .70), -(d + .0075), -1).astype(np.float32)), low + .006 * np.sin(np.arctan2(np.abs(P[0]) - .1, P[1]) * 2) - P[2], .003)
    def c(Q): k = tone(Q, colour, .13, low=.72, dirt=(.23, .155, .080)); s = np.exp(-((Q[2] - low - .038) / .0022) ** 2) * .5 + np.exp(-(np.abs(np.abs(np.arctan2(np.abs(Q[0]) - .1, Q[1])) - 1.57) / .02) ** 2) * .35 * (np.abs(Q[0]) > .15); return k * (1 - s)[:, None]
    m.add('legs', C.Clay((-.27, -.19, .52), (.27, .19, 1.01), .0040).shape(f, fold, post), c, 900, skin='legs', weave=600)
def knees(m):
    """Bare knees between the shorts and the socks."""
    R_ = [(.33, .0600), (.37, .0590), (.41, .0555), (.455, .0530), (.505, .0565), (.56, .0600), (.62, .0680), (.70, .0760)]
    f = lambda P: np.maximum(smin(shin(P, R_), ell(sx(P), (.101, .052, .498), (.030, .018, .036)), .024), np.maximum(P[2] - .68, .36 - P[2]))
    fold = lambda Q: .0016 * ridge(Q[0] * 22, Q[1] * 22, Q[2] * 26, 445) - .0022 * np.exp(-((Q[2] - .463) / .006) ** 2) * (Q[1] > .02)
    m.add('knees', C.Clay((-.20, -.12, .35), (.20, .13, .70), .0030).shape(f, fold), lambda Q: bare(Q, .30 * np.exp(-((Q[2] - .49) / .05) ** 2) * (Q[1] > .02)), 380, 'skin', 'legs', r=.62, bump=.35)
def hose(m):
    """Long knitted socks, turned over below the knee."""
    L_ = [(.09, .0480), (.15, .0500), (.21, .0560), (.29, .0650), (.345, .0655), (.40, .0612)]
    f = lambda P: np.maximum(shin(P, L_), np.maximum(P[2] - .402, .085 - P[2])); fold = lambda Q: .0058 * ss(.337, .341, Q[2]) + .0016 * ridge(Q[0] * 16, Q[1] * 16, Q[2] * 15, 447) * ss(.34, .30, Q[2])
    def c(Q): k = tone(Q, HOSE, .12, low=.34, dirt=(.23, .16, .085)); rib = (np.sin(np.arctan2(np.abs(Q[0]) - .104, Q[1]) * 46) > .1) & (Q[2] < .336); k[rib] *= .84; k *= (1 - .5 * np.exp(-((Q[2] - .338) / .0026) ** 2))[:, None]; return k
    m.add('socks', C.Clay((-.20, -.12, .07), (.20, .10, .42), .0030).shape(f, fold), c, 380, 'cloth', 'legs', weave=520, bump=.6)
def anklets(m):
    """Short canvas gaiters with two straps."""
    A_ = [(.090, .0600), (.13, .0590), (.205, .0632)]
    f = lambda P: np.maximum(smin(shin(P, A_), cap((sx(P)[0] - .108, P[1], P[2]), (0, .0, .092), (.002, .046, .084), .056, .050), .02), np.maximum(P[2] - .206, .080 + .30 * np.clip(P[1] - .02, -.05, .1) - P[2])); side = lambda Q: ss(.022, .032, np.abs(Q[0]) - .108); strap_ = lambda Q: np.minimum(np.abs(Q[2] - .120), np.abs(Q[2] - .172))
    fold = lambda Q: .0026 * ss(.0085, .0065, strap_(Q)) * side(Q) + .0020 * ss(.198, .202, Q[2]) + .0016 * ridge(Q[0] * 14, Q[1] * 14, Q[2] * 20, 449)
    def c(Q): k = tone(Q, BLANCO, .15, low=.17, dirt=(.24, .165, .088)); s = (side(Q) > .5); k[s & (strap_(Q) > .0068) & (strap_(Q) < .0092)] *= .6; k[s & (strap_(Q) < .0075) & (np.abs(Q[1] + .012) < .0075)] = BRASSY; return k
    m.add('leggings', C.Clay((-.20, -.11, .05), (.20, .12, .23), .0028).shape(f, fold), c, 260, 'cloth', 'legs', weave=700)
def dustyshoes(m, colour, h=.150): shoes(As(m, {'boots': 'boots'}, lambda Q: (lambda k, d: k * (1 - d) + np.array((.300, .205, .115), np.float32) * d)(tone(Q, colour, .2) * np.where(Q[2] < .014, .6, 1)[:, None], np.clip(.9 * fbm(Q[0] * 22, Q[1] * 22, Q[2] * 22, 255) + .95 * ss(.13, .010, Q[2]) - .28, 0, .72)[:, None])), colour, h)
def bren_pouches(m, rows):
    """Two big canvas pouches on the front of the belt."""
    def one(P): X = sx(P); q = turn_(X, (.094, .152, 1.050), (5, 0, -24)); return np.minimum(box(q, (0, .004, -.004), (.0390, .0270, .0720), .008), box(q, (0, .0065, .050), (.0408, .0290, .0215), .006))
    def c(Q): k = tone(Q, BLANCO, .14, dirt=(.24, .165, .088)); q = turn_(sx(Q), (.094, .152, 1.050), (5, 0, -24)); f_ = q[1] > .024; k[f_ & (np.hypot(np.abs(q[0]) - .015, q[2] - .038) < .0050)] = BRASSY; k[f_ & (np.abs(q[2] - .0275) < .0022)] *= .5; return k
    m.add('pouches', C.Clay((-.19, .06, .95), (.19, .24, 1.15), .0027).shape(one, lambda Q: .0014 * ridge(Q[0] * 18, Q[1] * 18, Q[2] * 18, 451)), c, 420, 'cloth', 'body', weave=760)
def braces(m, rows): yoke(As(m, {'yoke': 'yoke'}, lambda Q: np.where(((np.abs(Q[2] - 1.115) < .008) & (Q[1] > .05))[:, None], np.array(BRASSY, np.float32), tone(Q, BLANCO, .12))), rows)
def dish(m, paint, net=False):
    """British helmet: a flat dish with a wide brim all round."""
    q_ = lambda P: turn_(P, (0, -.012, 1.742), (3.5, 0, 0))
    def f(P):
        x, y, z = q_(P); rr = np.hypot(x * 1.06, y * .90); zb = -.006 - .20 * np.clip(rr - .104, 0, 1); e = np.sqrt((x / .1465) ** 2 + (y / .1640) ** 2); dome = ell((x, y, np.maximum(z, -.002)), (0, 0, -.002), (.1035, .1225, .0815)); shell = np.maximum(np.maximum(dome, -(dome + .0052)), zb - .0026 - z); brim = np.maximum(np.maximum(np.abs(z - zb) - .0026, (e - 1) * .150), -(dome + .0052)); bead = np.hypot((e - 1) * .150, z - zb) - .0036; return np.minimum(smin(shell, brim, .012), bead)
    m.add('helmet', C.Clay((-.165, -.195, 1.66), (.165, .175, 1.845), .0026).shape(f), paint, 760, 'paint', 'head', r=.88 if net else .74, weight=1.3, bump=.6 if net else .45)
    def strap(P): d = np.minimum(np.abs(face_field(P) - .0060), 1) - .0018; s = np.abs(P[1] - .022 - .30 * np.clip(1.64 - P[2], 0, .1)) - .0085; return np.maximum(np.maximum(d, s), P[2] - 1.722)
    m.add('chin', C.Clay((-.11, -.03, 1.52), (.11, .10, 1.735), .0022).shape(strap), BLANCO, 170, 'cloth', 'head', r=.55)
def sandpaint(Q):
    k = tone(Q, DISH, .16, low=1.76, dirt=(.24, .165, .090)); chip = ss(.40, .52, fbm(Q[0] * 42, Q[1] * 42, Q[2] * 42, 455) * .9 + .30 * ss(.13, .165, np.hypot(Q[0], Q[1] + .012)))[:, None]; return k * (1 - chip) + np.array((.078, .080, .046), np.float32) * chip
def netpaint(Q):
    net = (lambda a, z: np.minimum(np.abs((a * 7 + z / .021) % 1 - .5), np.abs((a * 7 - z / .021) % 1 - .5)))(np.arctan2(Q[0], Q[1] + .012), Q[2] + .55 * np.hypot(Q[0], Q[1] + .012)); k = tone(Q, DISH, .18, low=1.76, dirt=(.24, .165, .090)); w = ss(.14, .06, net)[:, None] * .85; return k * (1 - w) + np.array((.130, .110, .055), np.float32) * w
def scrim(m): leaves(m, 'twigs', ring_spots(1.758, .108, .126, -.012, 13, 21, 4, .75, .10) + ring_spots(1.795, .072, .086, -.012, 8, 23, 4, .72, .5) + [((0, -.01, 1.822), (0, .1, 1), 3, .6)], 'head', 25, cols=((.300, .225, .110), (.205, .150, .072), (.150, .130, .062), (.360, .285, .155)), L=.070, W=.0125)
def goggles(m):
    """Dust goggles pushed up on the helmet."""
    q_ = lambda P: turn_(P, (0, -.012, 1.742), (3.5, 0, 0)); sh = lambda P: (lambda x, y, z: ell((x, y, z), (0, 0, -.002), (.1035, .1225, .0815)))(*q_(P)); L_ = lambda P: turn_(sx(P), (.034, .103, 1.783), (38, 0, -12))
    def f(P): x, y, z = L_(P); lens = np.maximum(np.sqrt((x / .0290) ** 2 + (z / .0205) ** 2) * .0225 - .0225, np.abs(y) - .0100); band_ = np.maximum(np.maximum(np.abs(sh(P) - .0032) - .0026, np.abs(P[2] - 1.779 + .06 * (P[1] - .1)) - .0095), P[1] - .098); nose = cap(P, (-.010, .1125, 1.776), (.010, .1125, 1.776), .0048, .0048); return np.minimum(np.minimum(lens, band_), nose)
    def c(Q): k = tone(Q, (.085, .060, .036), .2); x, y, z = L_(Q); g = (np.sqrt((x / .0290) ** 2 + (z / .0205) ** 2) < .80) & (y > .006); k[g] = (.050, .066, .064); b = (Q[1] < .092); k[b] = tone(Q, (.150, .125, .070), .1)[b]; return k
    m.add('goggles', C.Clay((-.125, -.155, 1.73), (.125, .145, 1.83), .0023).shape(f), c, 300, 'leather', 'head', r=.35, bump=.2)
def slouch(m):
    """Felt hat with a wide brim and a folded cloth round it."""
    q_ = lambda P: turn_(P, (0, -.012, 1.740), (4, 0, 0)); rows = [(.124, .030, .052, .000), (.114, .060, .084, .000), (.070, .0860, .1070, .000), (.002, .0935, .1155, .000), (-.02, .0935, .1155, .000)]
    def zb(x, y): return .006 + 5.5 * np.clip(np.abs(x) - .100, 0, 1) ** 2 * 1.6 - .24 * np.clip(np.abs(y) - .118, 0, 1)
    def f(P): x, y, z = q_(P); d = loft((x, y, z), rows) + .020 * np.exp(-(x / .020) ** 2) * ss(.085, .115, z) + .010 * np.exp(-((np.abs(x) - .040) / .016) ** 2 - ((y - .075) / .035) ** 2) * ss(.05, .10, z); crown = np.maximum(np.maximum(d, -(d + .006)), .002 - z); e = np.sqrt((x / .1660) ** 2 + (y / .1870) ** 2); brim = np.maximum(smax(np.abs(z - zb(x, y)) * .86 - .0034, (e - 1) * .17, .004), -(d + .006)); return smin(crown, brim, .006)
    def fold(Q): x, y, z = q_(Q); return .0046 * (np.hypot(x / .0935, y / .1155) < 1.13) * ss(.010, .013, z) * ss(.044, .041, z) * (1 + .4 * np.sin(z * 620 + .8 * np.sin(np.arctan2(x, y) * 3))) + .0012 * ridge(x * 12, y * 12, z * 12, 457)
    def c(Q): x, y, z = q_(Q); k = tone(Q, FELTH, .14, dirt=(.25, .175, .095)); b = (z > .010) & (z < .0435) & (np.hypot(x / .0935, y / .1155) < 1.16); k[b] = tone(Q, PUGG, .12)[b] * (1 - .35 * (np.sin(z[b] * 620) < -.4))[:, None]; sweat = np.clip(.5 * fbm(x * 14, y * 14, z * 14, 459) + .5 * ss(.07, .045, z) * (z > .044), 0, .45)[:, None]; return k * (1 - .4 * sweat)
    m.add('hat', C.Clay((-.185, -.215, 1.70), (.185, .190, 1.885), .0024).shape(f, fold), c, 820, 'cloth', 'head', r=.95, weave=300, weight=1.4, bump=.5)
def bottle37(m): hipbag(m, .200, (.225, .195, .110), (.036, .060, .080), .905, -.070, 'flask')
# ------------------------------------------------------------------ Italy
def m33(m, paint):
    """Italian helmet: a smooth round bowl that comes down a little lower at the back, with three rivets."""
    low = lambda P: 1.7000 - .0230 * ss(.050, -.030, P[1]); O = (0, -.012, 1.7120)
    def f(P): d = ell((P[0], P[1], np.maximum(P[2], O[2])), O, (.1135, .1355, .1100)); L = low(P); d = d - .0085 * ss(L + .040, L, P[2]) * (.55 + .45 * ss(.03, -.09, P[1])) - .0015 * ss(L + .0045, L + .0020, P[2]); X = sx(P); d = np.minimum(d, ell(X, (.1005, .038, 1.7560), (.0050, .0050, .0050))); d = np.minimum(d, ell(P, (0, -.1345, 1.7560), (.0050, .0050, .0050))); return smax(np.maximum(d, -(d + .0055)), L - P[2], .003)
    m.add('helmet', C.Clay((-.15, -.175, 1.65), (.15, .155, 1.835), .0025).shape(f), paint, 720, 'paint', 'head', r=.72, weight=1.3, bump=.4)
    def strap(P): d = np.minimum(np.abs(face_field(P) - .0060), 1) - .0018; s = np.abs(P[1] - .022 - .30 * np.clip(1.64 - P[2], 0, .1)) - .0080; return np.maximum(np.maximum(d, s), P[2] - 1.708)
    m.add('chin', C.Clay((-.11, -.03, 1.52), (.11, .10, 1.725), .0022).shape(strap), GREENLEATHER, 170, 'leather', 'head', r=.55)
def m33paint(Q):
    k = tone(Q, M33, .18, low=1.75, dirt=(.24, .165, .090)); w = np.clip(1.25 * fbm(Q[0] * 24, Q[1] * 24, Q[2] * 24, 461) + .10, 0, .72)[:, None]; return k * (1 - w) + np.array((.310, .235, .130), np.float32) * w
def feathers(m, at=(.112, -.004, 1.752)):
    """Black cock's feathers on the right side of the helmet, sweeping back."""
    r = np.random.default_rng(31); p, q, col = [], [], []; W_ = (.30, .75, 1.0, .95, .70, .10)
    for i in range(34):
        o = np.array(at) + (0, .016 * r.normal(), .008 * r.normal()); d = np.array((.55 + .30 * r.normal(), -.75 + .35 * r.normal(), .60 + .30 * r.normal())); d[0] = max(d[0], .15); d /= np.linalg.norm(d); l = .165 * r.uniform(.65, 1.15); w = .0062 * r.uniform(.8, 1.3); s_ = np.cross(d, (0, 0, 1)); s_ = s_ / np.linalg.norm(s_) + r.normal(0, .25, 3); c = np.array(PLUME[i % 4]) * r.uniform(.7, 1.5); k = len(p)
        for j, f_ in enumerate(W_): t = j / 5; c0 = o + d * l * t * (1 - .30 * t) + np.array((0, -.10, -1.)) * l * .62 * t * t; p += [c0 - s_ * w * f_, c0 + s_ * w * f_]; col += [c * (.8 + .5 * t), c * (1.1 + .5 * t)]
        for j in range(5): q.append((k + j * 2, k + j * 2 + 1, k + j * 2 + 3, k + j * 2 + 2))
    K = np.array(col, np.float32); m.add('plume', (np.array(p, np.float32), np.array(q, np.int32)), lambda Q: K[:len(Q[0])], len(q) * 2, 'cloth', 'head', weave=300, bump=.3, weight=.9, r=.6)
def sunhat(m):
    """Cloth-covered cork helmet with a sloping brim and the tricolour cockade."""
    q_ = lambda P: turn_(P, (0, -.012, 1.738), (3, 0, 0))
    def f(P): x, y, z = q_(P); d = ell((x, y, np.maximum(z, 0)), (0, 0, 0), (.1110, .1360, .1150)); rr = np.hypot(x, y * .84); zb = -.002 - .42 * np.clip(rr - .108, 0, 1) - .6 * np.clip(np.abs(y) - .16, 0, 1); e = np.sqrt((x / .1580) ** 2 + (y / .2020) ** 2); shell = np.maximum(np.maximum(d, -(d + .008)), zb - .003 - z); brim = np.maximum(smax(np.abs(z - zb) * .88 - .0042, (e - 1) * .170, .005), -(d + .008)); knob = ell((x, y, z), (0, 0, .1150), (.0130, .0130, .0070)); return np.minimum(smin(shell, brim, .008), knob)
    fold = lambda Q: (lambda x, y, z: .0030 * ss(.006, .009, z) * ss(.034, .031, z) - .0014 * np.exp(-((np.abs(np.sin(np.arctan2(x, y) * 3)) * np.hypot(x, y)) / .0022) ** 2) * (z > .036))(*q_(Q))
    def c(Q):
        x, y, z = q_(Q); k = tone(Q, PITH, .13, dirt=(.25, .175, .095)); b = (z > .007) & (z < .0325) & (np.hypot(x / .111, y / .136) < 1.10); k[b] = tone(Q, (.215, .190, .105), .1)[b]; f_ = y > .05; r_ = np.hypot(x, z - .050); k[f_ & (r_ < .0165)] = (.42, .030, .024); k[f_ & (r_ < .0115)] = (.62, .61, .56); k[f_ & (r_ < .0062)] = (.020, .150, .050); return k
    m.add('hat', C.Clay((-.175, -.230, 1.62), (.175, .205, 1.875), .0024).shape(f, fold), c, 840, 'cloth', 'head', r=.93, weave=520, weight=1.4)
def bustina(m): pilotka(As(m, {'pilotka': 'cap'}, lambda Q: tone(Q, GRIGIO, .12) * (1 - .5 * np.exp(-((turn_(Q, (0, -.014, 1.750), (0, 9, 0))[2] + 1.750 - 1.7620 - 1.3 * (Q[1] + .014) ** 2) / .0022) ** 2))[:, None]))
def twinbox(m, rows, col=GREENLEATHER):
    """Two leather boxes side by side on the belt, held up by a strap round the neck."""
    def f(P): X = sx(P); q = turn_(X, (.052, .150, .996), (4, 0, -9)); b = np.minimum(box(q, (0, .014, -.004), (.0440, .0190, .0360), .005), box(q, (0, .0165, .024), (.0458, .0210, .0140), .005)); return b
    def c(Q): k = tone(Q, col, .22); q = turn_(sx(Q), (.052, .150, .996), (4, 0, -9)); k[(np.abs(q[0]) < .0060) & (q[2] < .012) & (q[2] > -.022) & (q[1] > .025)] *= .55; k[(np.hypot(q[0], q[2] + .018) < .0036) & (q[1] > .025)] = BRASSY; return k
    m.add('pouches', C.Clay((-.13, .11, .94), (.13, .22, 1.05), .0025).shape(f), c, 380, 'leather', 'body', r=.5)
def magvest(m, rows):
    """Canvas vest with five long pockets for submachine gun magazines across the chest."""
    def one(P, i): a = i * .262; q = turn_(P, (.180 * math.sin(a), .004 + .158 * math.cos(a), 1.205), (0, 0, -math.degrees(a))); return np.minimum(box(q, (0, .002, -.004), (.0165, .0145, .0960), .006), box(q, (0, .0050, .068), (.0180, .0165, .0290), .006))
    base = lambda P: smin(loft(P, rows), arms(P, [(0, .075), (.2, .073)]), .05); f = lambda P: np.minimum(np.minimum.reduce([one(P, i) for i in range(-2, 3)]), np.maximum(np.maximum(np.abs(base(P) - .0095) - .0040, np.abs(P[2] - 1.200) - .0860), .088 - P[1]))
    def c(Q): k = tone(Q, BLANCO, .15, dirt=(.24, .165, .088)); k *= (1 - .45 * np.exp(-((Q[2] - 1.2440) / .0026) ** 2))[:, None]; return k
    m.add('drum', C.Clay((-.22, .03, 1.085), (.22, .20, 1.32), .0030).shape(f), c, 640, 'cloth', 'body', weave=700)
def wraps(m):
    """Puttees in grey-green, wound from the ankle to the knee."""
    P_ = [(.085, .0510), (.13, .0520), (.20, .0590), (.30, .0695), (.390, .0705)]; a = lambda Q: np.arctan2(np.abs(Q[0]) - .104, Q[1] + .01) / 6.2832; turns = lambda Q: ((Q[2] / .036) + a(Q) * np.sign(Q[0]) + .10 * noise(Q[0] * 9, Q[1] * 9, Q[2] * 9, 465)) % 1
    f = lambda P: np.maximum(shin(P, P_), np.maximum(P[2] - .394, .080 - P[2])); fold = lambda Q: .0046 * (turns(Q) - .5) - .0022 * np.exp(-((turns(Q) - .02) / .06) ** 2) + .0018 * ridge(Q[0] * 14, Q[1] * 14, Q[2] * 22, 467)
    def c(Q): k = tone(Q, FASCIA, .16, low=.36, dirt=(.24, .165, .088)); k *= (1 - .55 * np.exp(-((turns(Q) - .02) / .07) ** 2))[:, None]; d = np.clip(.8 * fbm(Q[0] * 18, Q[1] * 18, Q[2] * 18, 469) + .9 * ss(.24, .08, Q[2]) - .38, 0, .62)[:, None]; return k * (1 - d) + np.array((.300, .210, .118), np.float32) * d
    m.add('leggings', C.Clay((-.20, -.11, .07), (.20, .11, .41), .0028).shape(f, fold), c, 460, 'cloth', 'legs', weave=430, bump=.7)
class Starred:
    """Small white stars on the points of the collar."""
    def __init__(s, m): s.m, s.side = m, m.side
    def add(s, name, pq, colour, *a, **k):
        def c(Q):
            q = colour(Q); p = turn_(Q, (0, -.014, 1.512), (-14, 0, 0)); u, v = np.abs(p[0]) - .034, p[2] + .012; r = np.hypot(u, v); an = np.arctan2(u, v); w = np.abs(((an * 5 / 6.28318) % 1) - .5) * 2; q[(p[1] > .03) & (r < .0092 * (.42 + .58 * w ** 1.4))] = (.56, .55, .50); return q
        s.m.add(name, pq, c if name == 'collar' else colour, *a, **k)
B8 = ['coat', 'collar', 'legs', 'leggings', 'boots', 'belt', 'face', 'handR', 'handL']; E_ = B8 + ['arms', 'knees', 'socks', 'boards']
WEAR['uk'] = {'rifle': E_ + ['helmet', 'chin', 'twigs', 'pouches', 'yoke', 'sack', 'flask'], 'smg': E_ + ['helmet', 'chin', 'goggles', 'pouches', 'yoke', 'scarf', 'flask'], 'mg': E_ + ['helmet', 'chin', 'pouches', 'yoke', 'satchel', 'bag'], 'sniper': E_ + ['hat', 'scarf', 'pouches', 'yoke', 'bag', 'flask']}
WEAR['it'] = {'rifle': B8 + ['helmet', 'chin', 'pouches', 'bag', 'flask', 'strap'], 'smg': B8 + ['helmet', 'chin', 'plume', 'drum', 'yoke', 'flask', 'bag'], 'mg': B8 + ['hat', 'bigpouch', 'yoke', 'flask', 'satchel'], 'sniper': B8 + ['cap', 'scarf', 'pouches', 'bag', 'flask']}
OVER.update({'hat', 'plume', 'goggles', 'twigs', 'arms', 'socks', 'knees', 'leggings'})
def sculpt48(side, only_=None):
    m = Man(side); want = lambda *n: only_ is None or any(x in only_ for x in n); rows = ROWS[side]
    if side == 'uk':
        if want('coat'): jacket(m, T_UK, RS['uk'], .935, SAND, SANDP, pk=[(s * .088, 1.300, .108, .122) for s in (1, -1)], fl=[(s * .088, 1.366, .116, .042) for s in (1, -1)], bt=(1.452, 1.372, 1.292, 1.212, 1.132), bt2=[(s * .088, 1.334) for s in (1, -1)], metal=(.20, .145, .075), gather=1.25, big=1.15, loose=.4, weave=640, dirt=(.24, .165, .088))
        if want('collar'): collar45(m, SAND, .0805, .027, .022, .014, weave=640)
        if want('boards'): boards46(m, rows, SAND, tuple(np.array(SAND) * .78))
        if want('arms'): forearms(m)
        if want('legs'): shorts(m, DRILL)
        if want('knees'): knees(m)
        if want('socks'): hose(m)
        if want('leggings'): anklets(m)
        if want('boots'): dustyshoes(m, BOOTB, .108)
        if want('belt'): straps(m, rows, 1.0, BLANCO)
        if want('helmet'): dish(m, sandpaint)
        if want('twigs'): scrim(m)
        if want('goggles'): goggles(m)
        if want('hat'): slouch(m)
        if want('pouches'): bren_pouches(m, rows)
        if want('yoke'): braces(m, rows)
        if want('sack'): haversack(As(m, {'sack': 'sack'}, lambda Q: (lambda k, r, s: np.where(r[:, None], tone(Q, (.155, .135, .070), .2), np.where(s[:, None], np.array(BLANCO, np.float32) * 1.15, k)))(tone(Q, BLANCO, .16, dirt=(.24, .165, .088)), np.hypot(Q[1] + .190, Q[2] - 1.415) < .0475, np.abs(np.abs(Q[0]) - .066) < .010)))
        if want('satchel'): satchel(As(m, {'satchel': 'satchel'}, lambda Q: tone(Q, BLANCO, .15)))
        if want('scarf'): scarf(m, (.300, .262, .170))
        if want('bag'): hipbag(m, -.200, BLANCO, (.026, .095, .090), .915, -.030)
        if want('flask'): bottle37(m)
    else:
        if want('coat'): jacket(m, T_IT, RS['it'], .79, SAHARA, SAHARP, pk=[(s * .090, 1.285, .118, .130) for s in (1, -1)] + [(s * .112, .895, .146, .150) for s in (1, -1)], fl=[(s * .092, 1.392, .150, .072) for s in (1, -1)] + [(s * .112, .978, .152, .046) for s in (1, -1)], bt=(1.440, 1.345, 1.250, 1.155), bt2=[(s * .092, 1.334) for s in (1, -1)] + [(s * .112, .944) for s in (1, -1)], metal=(.115, .088, .046), cuff=.475, gather=1.15, big=1.1, loose=1.1, weave=600, seam=1.395, dirt=(.24, .165, .088))
        if want('collar'): collar45(Starred(m), SAHARA, .0800, .028, .022, .012, weave=600)
        if want('legs'): legs(As(m, {'legs': 'legs'}, lambda Q: tone(Q, GRIGIO, .13, low=.72, dirt=(.24, .165, .088))), GRIGIO, top=.95, boot=.375, baggy=1.16, weave=500)
        if want('leggings'): wraps(m)
        if want('boots'): dustyshoes(m, HOBNAIL)
        if want('belt'): straps(m, rows, 1.0, GREENLEATHER)
        if want('helmet'): m33(m, m33paint)
        if want('plume'): feathers(m)
        if want('hat'): sunhat(m)
        if want('cap'): bustina(m)
        if want('pouches'): twinbox(m, rows)
        if want('bigpouch'): webbelt(m, rows, GREENLEATHER, .040, .080, .0165, .20, 'bigpouch', BRASSY, 'leather')
        if want('drum'): magvest(m, rows)
        if want('yoke'): yoke(m, rows, GREENLEATHER)
        if want('satchel'): satchel(As(m, {'satchel': 'satchel'}, lambda Q: tone(Q, (.180, .172, .105), .15)))
        if want('strap'): slung(m, rows, .93, 0, (.215, .190, .110))
        if want('scarf'): scarf(m, (.170, .180, .120))
        if want('bag'): hipbag(m, -.200, (.230, .205, .120), (.030, .100, .088), .915, -.030)
        if want('flask'): hipbag(m, .198, (.135, .140, .098), (.034, .054, .076), .905, -.065, 'flask')
    if want('face'): face44(m)
    if want('handR', 'handL'): hands44(As(m, {'handR': 'handR', 'handL': 'handL'}, lambda Q: bare(Q, -.05)))
    return m
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; side = A[0]; t0 = time.time()
    if A[1] == 'body':
        m = sculpt48(side, None if A[2] == 'all' else set(WEAR[side][A[2]]))
        for c in WEAR[side] if A[2] == 'all' else A[2:]: look(m, f'{side}_body_{c}', BODY, WEAR[side][c]); look(m, f'{side}_head_{c}', HEAD[:1], WEAR[side][c], (560, 620), 75)
    elif A[1] == 'bake': bake(sculpt48(side))
    print('took', round(time.time() - t0))
