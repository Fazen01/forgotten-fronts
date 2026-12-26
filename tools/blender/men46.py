"""Germans in the winter of 1942 (de) and in the autumn of 1944 (de44), Americans in the autumn of 1944 (us44).
blender -b --factory-startup -P tools/blender/men46.py -- de|de44|us44 head|body|bake [class]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(__file__))
import men, men44, heads; import men45; from men45 import *
FELD = (.112, .124, .096); FELD2 = (.128, .134, .108); STONE = (.120, .126, .114); GREEN = (.050, .070, .052); SCHWARZ = (.030, .025, .021); GREYCAN = (.098, .108, .086); STAHL = (.072, .080, .066); GREYWOOL = (.135, .140, .128); LITZE = (.255, .270, .235)
OD43 = (.098, .100, .050); MUSTARD = (.165, .124, .064); WOOLOD = (.150, .118, .062); HERRING = (.150, .140, .085)
heads.kind('de44', **heads.KIND['de']); heads.kind('us44', **heads.KIND['us']); HAIR.update(de=heads.KIND['de']['hair'], de44=heads.KIND['de']['hair'], us44=HAIR['us'])
T_DE = [(1.545, .063, .065, -.018), (1.50, .090, .079, -.018), (1.465, .141, .097, -.014), (1.42, .179, .116, -.010), (1.36, .192, .131, -.004), (1.27, .193, .138, .000), (1.17, .183, .134, .003), (1.08, .172, .128, .004), (1.025, .164, .123, .004), (.985, .171, .130, .003), (.90, .191, .151, .000), (.80, .206, .168, -.002)]
T_US44 = [(1.543, .064, .066, -.018), (1.50, .092, .081, -.018), (1.465, .145, .101, -.014), (1.42, .185, .122, -.010), (1.36, .201, .139, -.004), (1.27, .203, .148, .000), (1.17, .194, .145, .003), (1.08, .183, .138, .004), (1.025, .171, .130, .004), (.985, .181, .139, .003), (.90, .201, .160, .000), (.78, .214, .175, -.002)]
RS.update(de=[(0, .068), (.05, .074), (.15, .073), (.285, .068), (.42, .061), (.436, .061), (.440, .068), (.53, .068), (.548, .065)], de44=[(0, .065), (.05, .070), (.15, .068), (.285, .063), (.40, .056), (.455, .052), (.530, .0500), (.542, .048)], us44=[(0, .067), (.05, .073), (.15, .072), (.285, .067), (.40, .059), (.47, .053), (.505, .0480), (.511, .0500), (.545, .0490), (.550, .0460)])
ROWS.update(de=GREAT, de44=T_DE, us44=T_US44)
class Snowed:
    """Same part with snow caked on it, most near the ground or on top."""
    def __init__(s, m, how): s.m, s.how, s.side = m, how, m.side
    def add(s, name, pq, colour, *a, **k):
        fn = colour if callable(colour) else (lambda Q: np.tile(np.array(colour, np.float32), (len(Q[0]), 1)))
        def c(Q): q = fn(Q); w = np.clip(s.how(Q), 0, .92)[:, None]; return q * (1 - w) + np.array((.63, .66, .71), np.float32) * w
        s.m.add(name, pq, c, *a, **k)
low_snow = lambda Q: 1.1 * fbm(Q[0] * 24, Q[1] * 24, Q[2] * 24, 357) + 1.3 * ss(.22, .02, Q[2]) - .50
def splinter(Q):
    """Hard-edged brown and green pieces on a grey-green ground, with short dashes like rain."""
    x, y, z = Q; a = np.where(np.abs(x) > .24, z * .8 + np.abs(x) * .9, z); s = lambda u: np.abs((u % 1) - .5) * 2; k = tone(Q, (.205, .200, .130), .08, low=.95, dirt=(.13, .10, .06)); n1 = s(x * 3.1 + a * 4.3) + s(-x * 4.4 + a * 2.7 + y * 2 + .31) + .8 * s(y * 5.1 + a * 5.9 + .17); n2 = s(x * 3.7 - a * 3.6 + .43) + s(x * 2.6 + a * 5.1 + y * 3 + .71) + .8 * s(y * 4.3 - a * 6.7 + .59); g = (n2 > 1.62)[:, None]; b = (n1 > 1.72)[:, None]; k = np.where(g, np.array((.062, .088, .044), np.float32) * (k.mean(1, keepdims=True) / .178), k); k = np.where(b, np.array((.090, .052, .030), np.float32) * (k.mean(1, keepdims=True) / .12).clip(.7, 1.3), k); r = (np.abs((x * 62 + 9 * np.floor(a * 21)) % 1 - .5) < .055) & ((a * 21) % 1 < .55) & (noise(x * 14, y * 14, a * 10, 361) > -.1); k[r] *= .62; return k
def greatcoat(m, colour, dark):
    """Long coat with two rows of buttons, dark collar and turned-back sleeves."""
    g = C.Clay((-.68, -.27, .47), (.68, .26, 1.57), .0045); rs = RS['de']; front_ = lambda x, y: ss(.0, .04, y); X = lambda z: .072 + .10 * np.clip(z - 1.22, 0, .3); BT = [1.40, 1.31, 1.215, 1.12, .955, .86]
    def f(P): return smin(torso(P, GREAT, .50), arms(P, rs), .05)
    dots = lambda Q, r: sum((np.hypot(np.abs(Q[0]) - X(np.float32(b)), Q[2] - b) < r) for b in BT) > 0
    def fold(Q):
        x, y, z = Q; t = theta(x, y); u, r, e = along(sx(Q)); arm = ss(.02, .10, u) * ss(.155, .20, np.abs(x)) * (z > .95) * ss(.12, .10, r); body_ = 1 - arm; w = fbm(x * 6, y * 6, z * 6, 322, 2); belt = .006 * np.exp(-((z - 1.0) / .07) ** 2) * (1 - np.exp(-((z - 1.02) / .030) ** 4)) * np.sin(t * 13 + 3 * w); skirt = .015 * ss(1.0, .55, z) * np.sin(t * 7 + 2.6 * noise(x * 3, y * 3, z * 1.6, 327)); big = .0070 * ridge(x * 6 + z * 2, y * 6, z * 8 + np.abs(x) * 5, 321); a = np.arctan2(e[1], e[2])
        ring = ridge(np.cos(a) * 1.2 + 9, np.sin(a) * 1.2, u * 20 + .7 * np.sin(a), 329); near = .30 + 1.0 * np.exp(-((u - .285) / .08) ** 2); sleeve = .0080 * ring * near * ss(.44, .42, u); lap = .0045 * ss(.004, -.002, x - X(z) - .022) * (y > .02) * (z < 1.475) * ss(-.10, -.07, x); slit = -.010 * np.exp(-(x / .005) ** 2) * (y < 0) * ss(.80, .74, z); neck = ss(1.53, 1.46, z); bt = .0040 * dots(Q, .0098) * (y > .02); pk = .0040 * sum(ss(.080, .076, np.abs(np.abs(x) - .128)) * ss(.026, .022, np.abs(z - .905 - .10 * (np.abs(x) - .128))) for _ in (0,)) * (y > -.02) * (np.abs(x) > .05)
        return body_ * (belt + (skirt + big) * neck * (1 - np.exp(-((z - 1.02) / .035) ** 2)) + lap + slit + bt + pk) + arm * sleeve
    def c(Q):
        x, y, z = Q; k = tone(Q, colour, .13, low=.8, dirt=(.10, .09, .07)); f_ = y > .02; s = np.exp(-((x - X(z) - .022) / .0024) ** 2) * (z < 1.47) * .75; k *= (1 - .5 * s * f_)[:, None]; k[dots(Q, .0088) & f_] = (.20, .205, .20); snow = np.clip(.9 * fbm(x * 15, y * 15, z * 15, 331) + .8 * ss(.72, .50, z) + .45 * ss(.14, .20, np.abs(x)) * ss(1.44, 1.50, z) - .42, 0, .8)[:, None]; return k * (1 - snow) + np.array((.60, .63, .68), np.float32) * snow
    m.add('coat', g.shape(f, fold, hollow(.50)), c, 3000, skin='coat', weave=430, bump=.6)
    def col(P): q = turn_(P, (0, -.012, 1.505), (-14, 0, 0)); e = np.sqrt(q[0] ** 2 + (q[1] / .93) ** 2); R = .088 - .34 * q[2]; tip = .016 * ss(.03, .09, q[1]); d = np.maximum(np.abs(e - R) - .0065, np.maximum(q[2] - .032, -.036 - tip - q[2])); return smax(d, .010 + .3 * np.clip(.02 - q[2], 0, 1) - np.where(q[1] > 0, np.abs(q[0]), 1.0), .006)
    m.add('collar', C.Clay((-.15, -.15, 1.42), (.15, .14, 1.58), .0026).shape(col), lambda Q: tone(Q, dark, .12), 320, skin='collar', weave=430)
def boards46(m, rows, colour, edge_=(.36, .38, .38)):
    """Shoulder straps with a pale edge and one button."""
    base = lambda P: smin(torso(P, rows, .50), arms(P, RS[m.side]), .05); f = lambda P: np.maximum(np.maximum(np.abs(base(P) - .0045) - .0032, np.abs(P[1] + .013) - .0220), np.maximum(np.maximum(.090 - np.abs(P[0]), np.abs(P[0]) - .186), 1.43 - P[2]))
    def c(Q): k = tone(Q, colour, .08); e = (np.abs(Q[1] + .013) > .0186) | (np.abs(Q[0]) > .1828); k[e] = edge_; k[(np.hypot(np.abs(Q[0]) - .104, Q[1] + .013) < .0066)] = (.22, .225, .22); return k
    m.add('boards', C.Clay((-.20, -.05, 1.42), (.20, .03, 1.55), .0022).shape(f), c, 240, skin='coat', weave=700)
def yoke(m, rows, col=SCHWARZ, out=.009):
    """Leather straps from the belt over both shoulders, meeting at the back."""
    def f(P): X = sx(P); x, y, z = X; d = np.abs(smin(loft(P, rows), arms(P, [(0, .075), (.2, .073)]), .05) - out) - .0032; cf = .094 + .012 * ss(1.05, 1.40, z); cb = .010 + .100 * ss(1.22, 1.50, z); w = np.abs(x - np.where(y > -.03, cf, cb)); k = np.maximum(w - .0125, 1.035 - z); ring_ = np.maximum(np.hypot(P[0], z - 1.235) - .020, y + .02); return np.maximum(d, np.minimum(k, ring_))
    m.add('yoke', C.Clay((-.23, -.21, 1.02), (.23, .20, 1.56), .0032).shape(f), lambda Q: np.where(((np.abs(Q[2] - 1.33) < .010) & (Q[1] > .05))[:, None], np.array((.20, .20, .19), np.float32), tone(Q, col, .2)), 460, 'leather', 'body', r=.5)
def pouches_de(m, rows):
    """Three small leather boxes on each side of the buckle."""
    P0 = lambda Q: np.abs(theta(Q[0], Q[1])) * .155; first, wide = .062, .0345
    def f(P): d = loft(P, rows); u = P0(P) - first; cell = np.abs(u % wide - wide / 2) - wide / 2 + .0022; rng = np.maximum(-u, u - 3 * wide); z = P[2] - 1.008; b = np.maximum(np.maximum(np.abs(d - .0245) - .0135, np.abs(z) - .0360), cell); lid = np.maximum(np.maximum(np.abs(d - .0255) - .0155, np.abs(z - .0215) - .0170), cell - .0010); return np.maximum(np.maximum(np.minimum(b, lid), rng), -.0 - P[1]).astype(np.float32)
    def c(Q): k = tone(Q, SCHWARZ, .25); u = (P0(Q) - first) % wide - wide / 2; k[(np.abs(u) < .0042) & (Q[2] < 1.024) & (Q[2] > .985)] *= .55; k[(np.hypot(u, Q[2] - .989) < .0032)] = (.24, .24, .23); return k
    m.add('pouches', C.Clay((-.23, .0, .955), (.23, .21, 1.055), .0024).shape(f), c, 560, 'leather', 'body', r=.45)
def tubes(m, rows, col=HERRING):
    """Long pockets for submachine gun magazines, three on each side."""
    def one(P, i, s): q = turn_(P, (s * (.066 + .036 * i), .158 - .008 * i - .010 * i * i, .965), (3, 0, -s * (13 + 15 * i))); return np.minimum(box(q, (0, .000, 0), (.0150, .0140, .0880), .006), box(q, (0, .0030, .060), (.0165, .0160, .0300), .006))
    f = lambda P: np.minimum.reduce([one(P, i, s) for i in range(3) for s in (-1, 1)])
    def c(Q): k = tone(Q, col, .15); k[(np.abs(Q[2] - .993) < .0045)] *= .55; k[(np.abs(Q[2] - .985) < .0050) & (Q[1] > .10)] *= .8; return k
    m.add('drum', C.Clay((-.21, .06, .86), (.21, .21, 1.075), .0027).shape(f), c, 460, 'cloth', 'body', weave=700)
def can(m, x=-.075, col=GREYCAN):
    """Ribbed tin can for the gas mask, across the small of the back."""
    def f(P): q = turn_(P, (x, -.196, .985), (0, 24 if x < 0 else -24, 0)); r = np.hypot(q[1], q[2]); ribs = .0022 * np.cos(np.arctan2(q[1], q[2]) * 14) * (np.abs(q[0]) < .085); d = np.maximum(r - .0560 - ribs, np.abs(q[0]) - .128); lid = np.maximum(r - .0600, np.abs(q[0] - .108) - .022); return np.minimum(d, lid)
    m.add('can', C.Clay((x - .16, -.28, .87), (x + .16, -.11, 1.10), .0028).shape(f), lambda Q: tone(Q, col, .2, dirt=(.13, .10, .06)), 420, 'paint', 'body', r=.7, bump=.4)
def bottle(m, x=.150, col=(.120, .078, .040)):
    """Felt-covered bottle with a black cup."""
    def f(P): q = turn_(P, (x, -.122, .905), (0, 0, -34 if x > 0 else 34)); b = ell(q, (0, 0, -.010), (.062, .036, .085)); cup = np.maximum(ell(q, (0, 0, .055), (.052, .036, .070)), .052 - q[2]); return np.minimum(b, cup)
    m.add('flask', C.Clay((x - .10, -.22, .79), (x + .10, -.03, 1.05), .003).shape(f), lambda Q: np.where((Q[2] > .958)[:, None], np.array((.030, .030, .030), np.float32), tone(Q, col, .2)), 200, 'cloth', 'body', weave=600)
def stahlhelm(m, paint, net_=False):
    """German steel helmet: a short peak in front, a skirt that comes down over the ears and the neck."""
    ang = lambda P: np.abs(np.arctan2(P[0], P[1] + .012)); low = lambda a: 1.7010 - .0440 * ss(.72, 1.18, a) - .0040 * ss(1.6, 2.6, a)
    def f(P):
        a = ang(P); d = ell((P[0], P[1], np.maximum(P[2], 1.716)), (0, -.012, 1.7160), (.1140, .1385, .1080)); L = low(a); fl = .0215 * ss(.80, .30, a) + (.0095 + .0135 * ss(1.7, 2.9, a)) * ss(.85, 1.30, a) + .0035; d = d - fl * ss(L + .036, L - .001, P[2]) ** 1.35 - .0016 * ss(L + .0050, L + .0020, P[2]); d = smin(d, ell(sx(P), (.1000, .040, 1.7440), (.0085, .0065, .0065)), .004); return smax(np.maximum(d, -(d + .0055)), L - P[2], .003)
    m.add('helmet', C.Clay((-.16, -.19, 1.640), (.16, .18, 1.835), .0025).shape(f), paint, 820, 'paint', 'head', r=.72, weight=1.3, bump=.35)
    def strap(P): d = np.minimum(np.abs(face_field(P) - (.0130 if m.side == 'de' else .0060)), 1) - .0018; s = np.abs(P[1] - .020 - .32 * np.clip(1.64 - P[2], 0, .1)) - .0080; return np.maximum(np.maximum(d, s), P[2] - 1.705)
    m.add('chin', C.Clay((-.115, -.03, 1.51), (.115, .11, 1.72), .0022).shape(strap), SCHWARZ, 170, 'leather', 'head', r=.55)
def white_paint(Q): k = ss(.34, .60, fbm(Q[0] * 34, Q[1] * 34, Q[2] * 34, 391) * .9 + .42 * ss(1.735, 1.685, Q[2]))[:, None]; return np.array(STAHL, np.float32) * k + np.array((.53, .545, .56), np.float32) * (1 - k)
def mud_paint(Q): k = tone(Q, STAHL, .20, low=1.76, dirt=(.15, .115, .07)); w = np.clip(1.3 * fbm(Q[0] * 26, Q[1] * 26, Q[2] * 26, 393) + .10, 0, .75)[:, None]; return k * (1 - w) + np.array((.150, .112, .066), np.float32) * w
def scarf(m, colour): collar_roll(As(m, {'roll': 'scarf'}, lambda Q: tone(Q, colour, .15)))
def cartridges(m, rows):
    """Belt of machine gun rounds round the neck and across the chest."""
    # it lies between the neck and the shoulder joint: further out the arm swallows it as soon as it is raised
    n = np.array((.876, 0, .482)); X = lambda P: P[0] - .046; at = lambda P: X(P) * n[0] + (P[2] - 1.24) * n[2]; ln = lambda P: np.arctan2(P[1], X(P) * n[2] - (P[2] - 1.24) * n[0]) * .20
    def f(P): d = np.abs(smin(loft(P, rows), arms(P, [(0, .075), (.2, .073)]), .05) - .0155); u = ln(P) % .0135 - .00675; rnd = np.sqrt(u * u + d * d) - .0056 * (1 - .75 * ss(.014, .040, at(P))); return np.maximum(np.maximum(rnd, np.abs(at(P)) - .040), .985 - P[2])
    def band(P): d = np.abs(smin(loft(P, rows), arms(P, [(0, .075), (.2, .073)]), .05) - .0155); return np.maximum(np.maximum(d - .0056 * (1 - .60 * ss(.014, .040, at(P))), np.abs(at(P)) - .040), .985 - P[2])
    m.plain = {'ammo': C.Clay((-.30, -.20, .98), (.30, .22, 1.57), .004).shape(band)}
    m.add('ammo', C.Clay((-.30, -.20, .98), (.30, .22, 1.57), .0027).shape(f), lambda Q: np.where((at(Q) > .013)[:, None], np.array((.24, .115, .060), np.float32), np.array((.34, .24, .085), np.float32)) * (1 - .55 * (np.abs(at(Q) + .004) < .004))[:, None], 900, 'metal', 'body', r=.42)
def m1net(m):
    """Helmet under a net with small mesh and bits of cloth."""
    net = lambda Q: (lambda a, z: np.minimum(np.abs((a * 9 + z / .017) % 1 - .5), np.abs((a * 9 - z / .017) % 1 - .5)))(np.arctan2(Q[0], Q[1] + .012), np.minimum(Q[2], 1.795) + .28 * np.hypot(Q[0], Q[1] + .012))
    class Net:
        side = m.side
        def add(s, name, pq, colour, *a, **k):
            if name != 'helmet': return m.add(name, pq, colour, *a, **k)
            def c(Q): q = tone(Q, OD, .2, low=1.75, dirt=(.13, .095, .055)); w = ss(.15, .07, net(Q))[:, None] * .85; q = q * (1 - w) + np.array((.135, .120, .062), np.float32) * w; r = (noise(Q[0] * 40, Q[1] * 40, Q[2] * 40, 395) > .34)[:, None]; return np.where(r, np.array((.115, .095, .050), np.float32) * (.8 + .4 * w), q)
            m.add(name, pq, c, *a, **{**k, 'r': .9, 'bump': .6})
    m1helmet(Net())
G_, U_ = ['legs', 'boots', 'belt', 'face', 'handR', 'handL'], ['coat', 'collar', 'legs', 'leggings', 'boots', 'belt', 'face', 'handR', 'handL']
D1 = ['coat', 'collar', 'boards'] + G_; D4 = ['coat', 'collar', 'boards'] + G_
WEAR['de'] = {'rifle': D1 + ['wool', 'helmet', 'chin', 'pouches', 'yoke', 'can', 'flask'], 'smg': ['camo', 'roll', 'wool', 'helmet', 'chin', 'drum', 'can', 'flask'] + G_, 'mg': D1 + ['wool', 'helmet', 'chin', 'ammo', 'can', 'satchel'], 'sniper': ['camo', 'hood', 'furcap', 'mask', 'pouches', 'flask'] + G_}
WEAR['de44'] = {'rifle': D4 + ['helmet', 'chin', 'pouches', 'yoke', 'can', 'bag', 'flask'], 'smg': ['camo', 'helmet', 'chin', 'drum', 'can', 'flask'] + G_, 'mg': D4 + ['helmet', 'chin', 'ammo', 'can', 'bag', 'satchel'], 'sniper': ['camo', 'cap', 'scarf', 'pouches', 'bag', 'flask'] + G_, 'at': D4 + ['helmet', 'chin', 'pouches', 'yoke', 'satchel', 'strap']}
WEAR['us44'] = {'rifle': U_ + ['helmet', 'chin', 'pouches', 'sack', 'packstraps', 'flask'], 'smg': U_ + ['helmet', 'chin', 'scarf', 'drum', 'satchel', 'strap', 'flask'], 'mg': U_ + ['helmet', 'chin', 'scarf', 'bigpouch', 'flask', 'bag'], 'sniper': U_ + ['cap', 'scarf', 'pouches', 'flask', 'bag'], 'at': U_ + ['helmet', 'chin', 'pouches', 'satchel', 'strap', 'flask']}
OVER.update({'yoke', 'ammo', 'boards', 'scarf', 'can'})
def sculpt46(side, only_=None):
    m = Man(side); want = lambda *n: only_ is None or any(x in only_ for x in n); rows = ROWS[side]
    if side == 'de':
        if want('coat', 'collar'): greatcoat(m, FELD, GREEN)
        if want('boards'): boards46(m, GREAT, FELD)
        if want('camo'): coat_fi(As(m, {'coat': 'camo'}, lambda Q: tone(Q, WHITE, .16, low=1.05, dirt=(.20, .185, .15))))
        if want('legs'): legs(m, STONE, top=.90, boot=.345, baggy=1.0)
        if want('boots'): boots44(Snowed(m, low_snow), .36, SCHWARZ)
        if want('belt'): straps(m, GREAT, 1.0, SCHWARZ)
        if want('wool'): balaclava(m, GREYWOOL)
        if want('helmet'): stahlhelm(m, white_paint)
        if want('roll'): collar_roll(m)
        if want('hood'): hood(As(m, {'hood': 'hood', 'furcap': 'furcap'}, None))
        if want('mask'): cloth_mask(As(m, {'mask': 'mask'}, lambda Q: tone(Q, GREYWOOL, .15)))
        if want('can'): can(m)
        if want('face'): men.WHO[0] = side; face(m)
        if want('handR'): hands_(m)
    if side == 'de44':
        if want('coat'): jacket(m, T_DE, RS['de44'], .80, FELD2, (.215, .220, .185), pk=[(s * .088, 1.300, .108, .125) for s in (1, -1)] + [(s * .112, .900, .138, .150) for s in (1, -1)], fl=[(s * .088, 1.366, .116, .040) for s in (1, -1)] + [(s * .112, .980, .146, .046) for s in (1, -1)], bt=(1.460, 1.385, 1.300, 1.215, 1.130, 1.055), bt2=[(s * .088, 1.336) for s in (1, -1)] + [(s * .112, .945) for s in (1, -1)], metal=(.17, .175, .165), cuff=.455, weave=500, dirt=(.13, .10, .062))
        if want('collar'): collar45(m, GREEN, .0785, .027, .016, .005, weave=500)
        if want('boards'): boards46(m, T_DE, FELD2)
        if want('camo'): jacket(As(m, {'coat': 'camo'}, splinter), SMOCK, [(0, .066), (.05, .072), (.15, .071), (.285, .066), (.40, .061), (.50, .055), (.520, .047), (.535, .051), (.552, .050)], .76, FELD2, FELD2, gather=1.25, big=1.25, loose=1.3, weave=620, bx=.0)
        if want('legs'): legs(m, STONE, top=.95, boot=.35, baggy=1.0)
        if want('boots'): boots44(m, .365, (.040, .031, .024))
        if want('belt'): straps(m, rows, 1.0, SCHWARZ)
        if want('helmet'): stahlhelm(m, mud_paint)
        if want('cap'): softcap(m, 'cap', [(1.818, .060, .076, -.014), (1.806, .080, .098, -.014), (1.772, .0900, .1110, -.015), (1.704, .0915, .1130, -.015)], FELD2, (.072, .068, -22, 1.714), weave=500)
        if want('scarf'): scarf(m, (.070, .088, .050))
        if want('can'): can(m)
        if want('bag'): hipbag(m, .205, (.150, .150, .105), (.024, .092, .085), .915, -.030, 'bag')
        if want('strap'): slung(m, rows, .93, 0, HERRING)
        if want('face'): face44(m)
        if want('handR'): hands44(m)
    if side in ('de', 'de44'):
        if want('yoke'): yoke(m, rows)
        if want('pouches'): pouches_de(m, SMOCK if False else rows)
        if want('drum'): tubes(m, rows)
        if want('ammo'): cartridges(m, rows)
        if want('flask'): bottle(m, .165 if side == 'de' else -.165)
        if want('satchel'): satchel(As(m, {'satchel': 'satchel'}, lambda Q: tone(Q, HERRING, .15)))
    if side == 'us44':
        if want('coat'): jacket(m, T_US44, RS['us44'], .775, OD43, (.170, .165, .092), pk=[(s * .092, 1.300, .124, .140) for s in (1, -1)] + [(s * .112, .895, .155, .165) for s in (1, -1)], fl=[(s * .092, 1.374, .130, .046) for s in (1, -1)] + [(s * .112, .985, .160, .052) for s in (1, -1)], bt=(), metal=(.060, .058, .045), gather=1.25, big=1.2, loose=1.3, cuff=.505, weave=620, dirt=(.13, .10, .060))
        if want('collar'): collar45(m, OD43, .0800, .029, .020, .008, weave=620)
        if want('legs'): legs(m, MUSTARD, top=.95, boot=.355, baggy=1.05, weave=460)
        if want('leggings'): leggings(m)
        if want('boots'): shoes(m, RUSSET, .118)
        if want('belt'): straps(m, rows, 1.0, WEB)
        if want('helmet'): m1net(m)
        if want('cap'): softcap(m, 'cap', [(1.826, .052, .066, -.012), (1.816, .078, .096, -.013), (1.775, .0905, .1115, -.015), (1.704, .0905, .1120, -.015)], WOOLOD, (.066, .044, -14, 1.722), weave=360, band_=1.748)
        if want('scarf'): scarf(m, (.115, .098, .058))
        if want('pouches'): webbelt(m, rows, WEB)
        if want('bigpouch'): webbelt(m, rows, WEB, .056, .076, .0185, .20, 'bigpouch')
        if want('sack'): haversack(m); straps45(m, rows, WEB)
        if want('drum'): webbelt(m, rows, WEB, .060, .040, .0120, .36, 'drum')
        if want('satchel'): satchel(m)
        if want('strap'): slung(m, rows, .93, 0, WEB)
        if want('bag'): hipbag(m, -.215, (.200, .175, .100))
        if want('flask'): hipbag(m, .208, (.220, .195, .105), (.034, .052, .080), .905, -.070, 'flask')
        if want('face'): face44(m)
        if want('handR'): hands44(m)
    return m
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; side = A[0]; t0 = time.time()
    if A[1] == 'head': m = sculpt46(side, set(WEAR[side][A[2]]) - {'legs', 'boots', 'leggings', 'handR', 'handL', 'bag', 'flask', 'satchel', 'belt', 'pouches', 'drum', 'bigpouch', 'can'}); look(m, f'{side}_head_{A[2]}', HEAD, WEAR[side][A[2]], (560, 620), 75)
    elif A[1] == 'body':
        m = sculpt46(side, None if A[2] == 'all' else set(WEAR[side][A[2]]))
        for c in WEAR[side] if A[2] == 'all' else A[2:]: look(m, f'{side}_body_{c}', BODY, WEAR[side][c]); look(m, f'{side}_head_{c}', HEAD[:1], WEAR[side][c], (560, 620), 75)
    elif A[1] == 'bake': bake(sculpt46(side))
    print('took', round(time.time() - t0))
