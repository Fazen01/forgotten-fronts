"""The same soldiers in the summer of 1944: tunics, side caps, jackboots, bare hands and faces.
blender -b --factory-startup -P tools/blender/men44.py -- fi44|su44 head|body|bake [class]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(__file__))
import men; from men import *
FIELD = (.150, .158, .142); TROUS_FI = (.118, .124, .115); OLIVE = (.190, .158, .080); TROUS_SU = (.140, .116, .060); STEEL_FI = (.062, .070, .056); BRASS = (.30, .22, .085); TIN = (.24, .245, .25); HAIR = {'fi44': (.115, .078, .040), 'su44': (.050, .031, .018)}
men.NECK[:] = .0535, .0480
T_FI = [(1.545, .062, .064, -.018), (1.50, .088, .078, -.018), (1.465, .139, .096, -.014), (1.42, .177, .115, -.010), (1.36, .190, .129, -.004), (1.27, .191, .136, .000), (1.17, .181, .132, .003), (1.08, .171, .126, .004), (1.025, .163, .122, .004), (.985, .169, .128, .003), (.90, .189, .149, .000), (.80, .204, .166, -.002)]
T_SU = [(1.543, .0600, .0625, -.017), (1.505, .0625, .0660, -.017), (1.500, .0860, .0770, -.018), (1.465, .140, .097, -.014), (1.42, .179, .117, -.010), (1.36, .193, .131, -.004), (1.27, .195, .140, .000), (1.17, .187, .139, .003), (1.08, .180, .134, .004), (1.025, .164, .123, .004), (.985, .172, .131, .003), (.90, .196, .155, .000), (.80, .213, .173, -.002)]
RS = {'fi44': [(0, .064), (.05, .069), (.15, .067), (.285, .062), (.40, .057), (.455, .053), (.462, .0565), (.530, .0545), (.540, .052)], 'su44': [(0, .065), (.05, .071), (.15, .071), (.285, .067), (.40, .064), (.462, .057), (.470, .047), (.535, .0445), (.543, .042)]}
ROWS = {'fi44': T_FI, 'su44': T_SU}; HEM = .80
def body(P, side): return smin(torso(P, ROWS[side], HEM), arms(P, RS[side]), .05)
def patch(x, z, cx, cz, w, h, e=.0028): return ss(w / 2 + e, w / 2 - e, np.abs(x - cx)) * ss(h / 2 + e, h / 2 - e, np.abs(z - cz))
def edge(x, z, cx, cz, w, h): return np.exp(-((np.maximum(np.abs(x - cx) - w / 2, np.abs(z - cz) - h / 2)) / .0022) ** 2)
def flap(x, z, cx, top, w, h, e=.0026):
    """Pocket flap that comes to a soft point in the middle."""
    low = top - h - .010 * (1 - np.clip(np.abs(x - cx) / (w / 2), 0, 1)); return ss(w / 2 + e, w / 2 - e, np.abs(x - cx)) * ss(low - e, low + e, z) * ss(top + e, top - e, z), np.exp(-((z - low) / .0024) ** 2) * (np.abs(x - cx) < w / 2)
def tunic(m):
    fi = m.side == 'fi44'; g = C.Clay((-.68, -.24, .77), (.68, .24, 1.575), .0038)
    bt = [(0, z) for z in ((1.455, 1.375, 1.295, 1.215, 1.135, 1.062) if fi else (1.528, 1.440, 1.360, 1.285))]; pk = [(.088, 1.300, .108, .125)] + ([(.112, .900, .138, .150)] if fi else []); fl = [(.088, 1.366, .116, .040)] + ([(.112, .980, .146, .046)] if fi else []); bt2 = [(.088, 1.336)] + ([(.112, .945)] if fi else [])
    def fold(Q):
        x, y, z = Q; ax = np.abs(x); t = theta(x, y); u, r, e = along(sx(Q)); arm = ss(.02, .10, u) * ss(.155, .20, ax) * (z > .95) * ss(.12, .10, r); bd = 1 - arm; front = ss(.0, .04, y); w = fbm(x * 7, y * 7, z * 7, 102 if fi else 122, 2); k = 1.0 if fi else 1.25
        gather = .0062 * k * np.exp(-((z - 1.02) / .070) ** 2) * (1 - np.exp(-((z - 1.02) / .030) ** 4)) * np.sin(t * (15 if fi else 21) + 4 * w); skirt = .0075 * k * ss(1.0, .80, z) * np.sin(t * 7 + 3 * noise(x * 4, y * 4, z * 2, 107)); big = .0062 * k * ridge(x * 6 + z * 3, y * 7, z * 8 + ax * 8, 101 if fi else 121); fine = .0022 * ridge(x * 19, y * 19, z * 24, 104)
        a = np.arctan2(e[1], e[2]); ring = ridge(np.cos(a) * 1.3 + 9, np.sin(a) * 1.3, u * 22 + .8 * np.sin(a), 109 if fi else 129); near = .32 + 1.0 * np.exp(-((u - .285) / .080) ** 2) + (.0 if fi else .8) * np.exp(-((u - .43) / .04) ** 2); sleeve = .0078 * ring * near * ss(.465, .450, u) + .0022 * ridge(x * 21, y * 21, z * 21, 105); neck = ss(1.53, 1.46, z) if fi else ss(1.505, 1.46, z)
        out = sum(.0040 * patch(ax, z, *p) for p in pk) + sum(.0034 * flap(ax, z, *p)[0] for p in fl) + (sum(-.0022 * np.exp(-((ax - p[0]) / .010) ** 4) * patch(ax, z, *p) * (ax - p[0] < .010) for p in pk) if fi else 0); calm = 1 - .65 * front * np.clip(sum(patch(ax, z, *p) for p in pk), 0, 1)
        lap = .0040 * ss(.013, .009, x) * ss(-.020, -.015, x) if not fi else .0034 * ss(.019, .015, x) * ss(-.05, -.02, x); lap = lap * (z > (1.250 if not fi else .7)) * (z < 1.548); dots = sum(.0040 * ss(.0085, .0050, np.hypot(x - (0 if not fi else .004), z - q)) for _, q in bt) + sum(.0040 * ss(.0075, .0045, np.hypot(ax - p, z - q)) for p, q in bt2)
        split = 0 if fi else -.004 * np.exp(-(x / .003) ** 2) * (z > 1.50); seam = -.0016 * np.exp(-((np.abs(z - 1.418) if not fi else 9 + 0 * z) / .003) ** 2) * (ax < .16)
        return bd * (gather + (skirt + (big + fine) * calm) * neck * (1 - np.exp(-((z - 1.02) / .035) ** 2))) + arm * sleeve + bd * front * (out + lap + dots + split + seam)
    def c(Q):
        x, y, z = Q; ax = np.abs(x); q = tone(Q, FIELD if fi else OLIVE, .13, low=1.0, dirt=(.13, .115, .085)); f = (y > .03) & (ax < .20); s = np.zeros_like(x)
        for p in pk: s = np.maximum(s, edge(ax, z, *p) * .5)
        for p in fl: s = np.maximum(s, flap(ax, z, *p)[1] * .9)
        s = np.maximum(s, np.exp(-((x - (.019 if fi else .012)) / .0022) ** 2) * (z > (.7 if fi else 1.25)) * .8); q *= (1 - .45 * s * f)[:, None]; fade = np.clip(ss(1.36, 1.46, z) * .22 + .10 * fbm(x * 9, y * 9, z * 9, 131), 0, .3)[:, None]; q = q * (1 - fade) + np.array((.21, .215, .19) if fi else (.27, .235, .135), np.float32) * fade
        for p, zz in bt: q[f & (np.hypot(x - (.004 if fi else 0), z - zz) < .0074)] = TIN if fi else BRASS
        for p, zz in bt2: q[f & (np.hypot(ax - p, z - zz) < .0064)] = TIN if fi else BRASS
        u, r, e = along(sx(Q)); q[(np.abs(u - (.4585 if fi else .4665)) < .0022) & (ax > .3)] *= .6; return q
    m.add('coat', g.shape(lambda P: body(P, m.side), fold, hollow(HEM)), c, 2900, skin='coat', weave=520 if fi else 640)
def collar(m):
    """Turned-down collar with grey tabs."""
    def f(P):
        q = turn_(P, (0, -.014, 1.512), (-14, 0, 0)); e = np.sqrt(q[0] ** 2 + (q[1] / .95) ** 2); R = .0770 - .36 * q[2]; tip = .012 * ss(.03, .085, q[1]); d = np.maximum(np.abs(e - R) - .0052, np.maximum(q[2] - .025, -.027 - tip - q[2])); gap = .004 + .55 * np.clip(.022 - q[2], 0, 1); return smax(d, gap - np.where(q[1] > 0, np.abs(q[0]), 1.0), .005)
    def c(Q):
        k = tone(Q, FIELD, .1); q = turn_(Q, (0, -.014, 1.512), (-14, 0, 0)); ax = np.abs(q[0]); s = np.exp(-((q[2] + .024 + .012 * ss(.03, .085, q[1])) / .0016) ** 2) * .4; return k * (1 - s)[:, None]
    m.add('collar', C.Clay((-.13, -.13, 1.44), (.13, .12, 1.57), .0024).shape(f), c, 340, skin='collar', weave=520)
def boards(m):
    """Shoulder boards with a crimson edge."""
    f = lambda P: np.maximum(np.maximum(np.abs(body(P, 'su44') - .0045) - .0030, np.abs(P[1] + .013) - .0235), np.maximum(np.maximum(.094 - np.abs(P[0]), np.abs(P[0]) - .188), 1.43 - P[2]))
    def c(Q): k = tone(Q, (.175, .150, .078), .08); e = (np.abs(Q[1] + .013) > .0190) | (np.abs(Q[0]) > .1835); k[e] = (.27, .030, .040); k[(np.hypot(np.abs(Q[0]) - .104, Q[1] + .013) < .0062)] = BRASS; return k
    m.add('boards', C.Clay((-.20, -.05, 1.42), (.20, .03, 1.54), .0022).shape(f), c, 260, skin='coat', weave=700)
def boots44(m, h, colour, beak=False):
    g = C.Clay((-.20, -.13, 0), (.20, .22, h + .03), .0032); base = lambda P: foot(P, h, .049, .066 if h < .4 else .070, .037)
    def f(P):
        d = base(P); x, y, z = sx(P)
        if beak: d = smin(d, cap((x - .112, y, z), (0, .135, .042), (0, .164, .062), .024, .013), .025)
        heel = np.maximum(d - .003, np.maximum(z - .026, y + .012)); return np.minimum(np.minimum(d, np.maximum(d - .0045, z - .013)), heel)
    fold = lambda Q: .0052 * ridge(np.arctan2(np.abs(Q[0]) - .108, Q[1]) * 1.2, 0 * Q[0], Q[2] * 24, 151) * np.exp(-((Q[2] - .125) / .055) ** 2) + .0028 * ridge(Q[0] * 9, Q[1] * 9, Q[2] * 9, 153) * ss(.10, .2, Q[2]) + .0028 * ss(h - .030, h - .026, Q[2])
    def c(Q): k = tone(Q, colour, .2); k[Q[2] < .012] *= .6; dust = np.clip(.9 * fbm(Q[0] * 22, Q[1] * 22, Q[2] * 22, 155) + 1.15 * ss(.17, .015, Q[2]) - .45, 0, .75)[:, None]; return k * (1 - dust) + np.array((.165, .130, .085), np.float32) * dust
    m.add('boots', g.shape(f, fold), c, 760, 'leather', 'legs', r=.48)
# ------------------------------------------------------------------ head
LINE = ((-.10, -.045, -.020, .004, .030, .050, .075), (1.588, 1.600, 1.640, 1.672, 1.700, 1.738, 1.750))
def ears(P): X = sx(P); q = turn_(X, (.0815, -.020, 1.667), (12, 0, 21)); lobe = 1 - .22 * ss(0, -.03, q[2]); d = ell((q[0], q[1] / lobe, q[2]), (0, 0, 0), (.0060, .0165, .0285)); return smax(d, -ell(q, (.0080, .003, .004), (.0085, .0108, .0185)), .0025)
def head_field(P): return smin(face_field(P), ears(P), .005)
def face44(m, goal=1750):
    import men; men.WHO[0] = m.side; hair = HAIR[m.side]; line = lambda Q: Q[2] - np.interp(Q[1], *LINE).astype(np.float32) - .004 * noise(Q[0] * 60, Q[1] * 60, Q[2] * 60, 161)
    near = lambda Q: np.exp(-(ell(sx(Q), (.083, -.018, 1.667), (.013, .019, .031)) / .003).clip(0) ** 2)
    def fold(Q): h = ss(-.001, .007, line(Q)) * (1 - near(Q)); return h * (.0030 + .0011 * ridge(Q[0] * 95, Q[1] * 26, Q[2] * 26, 163))
    def c(Q): k = face_colour(Q); e = near(Q)[:, None] * .35; k = k * (1 - e) + np.array((.47, .19, .14), np.float32) * e; h = np.clip(ss(-.003, .006, line(Q)) * (1 - near(Q)) * (.92 + .25 * noise(Q[0] * 260, Q[1] * 90, Q[2] * 90, 165)), 0, .97)[:, None]; return k * (1 - h) + np.array(hair, np.float32) * (1 + .35 * noise(Q[0] * 300, Q[1] * 80, Q[2] * 80, 167))[:, None] * h
    m.add('face', C.Clay((-.106, -.128, 1.47), (.106, .128, 1.80), .0011).shape(head_field, fold), c, goal, 'skin', 'head', r=.55, weight=2.5, bump=.35)
def fieldcap(m):
    """Finnish field cap with a peak, two buttons and a blue and white cockade."""
    lean = lambda P: (P[0], P[1], P[2] - .11 * (P[1] + .015))
    f = lambda P: loft(lean(P), [(1.812, .062, .078, -.014), (1.802, .081, .099, -.014), (1.770, .0905, .1110, -.015), (1.704, .0915, .1130, -.015)])
    top = lambda x: 1.757 - .013 * ss(.036, .006, np.abs(x))
    def fold(Q): x, y, z = lean(Q); return .0046 * np.where(y > 0, ss(top(x) + .0025, top(x) - .0025, z), ss(1.7595, 1.7545, z)) + .0022 * ridge(x * 14, y * 14, z * 15, 171) * ss(1.76, 1.78, z) + (y > .05) * (sum(.0032 * ss(.0062, .0035, np.hypot(x - q, z - 1.728)) for q in (-.0135, .0135)) + .0024 * ss(.0100, .0085, np.hypot(x, z - 1.7745)))
    def post(P, d): q = turn_(P, (0, .086, 1.7125), (-26, 0, 0)); vis = np.maximum(np.maximum(np.sqrt((P[0] / .073) ** 2 + ((q[1] + .008) / .062) ** 2) * .062 - .062, np.abs(q[2] + 2.0 * P[0] ** 2) - .0032), -.020 - q[1]); L = lean(P); shell = np.maximum(np.maximum(d, -(d + .006)), 1.706 - L[2]); return np.minimum(shell, smin(vis.astype(np.float32), shell, .005))
    def c(Q):
        k = tone(Q, FIELD, .1); x, y, z = lean(Q); r = np.hypot(x, z - 1.7745); f_ = y > .05; k[f_ & (r < .0094)] = (.035, .085, .26); k[f_ & (r < .0068)] = (.62, .63, .64); k[f_ & (r < .0036)] = (.035, .085, .26)
        for q in (-.0135, .0135): k[f_ & (np.hypot(x - q, z - 1.728) < .0056)] = TIN
        s = np.exp(-((z - np.where(y > 0, top(x), 1.757)) / .0022) ** 2) * .45; return k * (1 - s)[:, None]
    m.add('cap', C.Clay((-.115, -.145, 1.66), (.115, .165, 1.835), .0025).shape(f, fold, post), c, 820, 'cloth', 'head', weave=560, weight=1.5)
def pilotka(m):
    """Soviet side cap, worn a little to the right."""
    T = lambda P: tuple(a + b for a, b in zip(turn_(P, (0, -.014, 1.750), (0, 9, 0)), (0, -.014, 1.750))); lip = lambda y: 1.7620 + 1.3 * (y + .014) ** 2
    f = lambda P: loft(T(P), [(1.824, .004, .088, -.012), (1.812, .020, .104, -.012), (1.784, .052, .117, -.012), (1.752, .080, .1190, -.012), (1.712, .0895, .1135, -.014)], 2.1)
    fold = lambda Q: (lambda x, y, z: .0048 * ss(lip(y) + .0025, lip(y) - .0025, z) + .0026 * ridge(x * 13, y * 9, z * 17, 175) - .003 * np.exp(-(x / .003) ** 2) * (z > 1.78))(*T(Q))
    post = lambda P, d: np.maximum(np.maximum(d, -(d + .0060)), 1.712 - T(P)[2])
    def c(Q): k = tone(Q, (.180, .148, .074), .1); q = T(Q); s = np.exp(-((q[2] - lip(q[1])) / .0022) ** 2) * .5; k = k * (1 - s)[:, None]; return star(k, q, 1.7430, .0125, .06, RED, (.30, .22, .085))
    m.add('pilotka', C.Clay((-.125, -.15, 1.67), (.125, .14, 1.865), .0024).shape(f, fold, post), c, 720, 'cloth', 'head', weave=640, weight=1.5)
def helmet44(m):
    fi = m.side == 'fi44'
    def f(P):
        x, y, z = P
        if fi: d = ell(P, (0, -.014, 1.713), (.1150, .1360, .1110)); k = 1.706 - .034 * ss(.045, -.015, y); d = d - .0155 * ss(k + .030, k - .016, z) * (.35 + .65 * ss(.0, .09, np.abs(y))); low = k - .018
        else: d = ell(P, (0, -.012, 1.708), (.1160, .1350, .1120)) - .010 * ss(1.720, 1.688, z); low = 1.692 - .010 * ss(.05, -.02, y) * ss(.0, .09, np.abs(x))
        return smax(np.maximum(d, -(d + .0055)), low - z, .003)
    m.add('helmet', C.Clay((-.15, -.17, 1.64), (.15, .16, 1.84), .0026).shape(f), lambda Q: tone(Q, STEEL_FI if fi else (.066, .074, .036), .22, low=1.76, dirt=(.15, .12, .08)), 700, 'paint', 'head', r=.66, weight=1.2, bump=.3)
    def strap(P): d = np.minimum(np.abs(face_field(P) - .0060), 1) - .0018; s = np.abs(P[1] - .025 - .30 * np.clip(1.64 - P[2], 0, .1)) - .0085; return np.maximum(np.maximum(d, s), P[2] - 1.715)
    m.add('chin', C.Clay((-.11, -.03, 1.52), (.11, .10, 1.725), .0022).shape(strap), LEATHER if fi else CANVAS, 170, 'leather' if fi else 'cloth', 'head', r=.55)
# ------------------------------------------------------------------ gear
def skatka(m):
    """Greatcoat rolled up and worn across the body, from the left shoulder to the right hip."""
    n = np.array((.84, 0, .54)); n /= np.linalg.norm(n); at = lambda P: (P[0] + .012) * n[0] + (P[2] - 1.255) * n[2]
    def f(P): s = smin(loft(P, T_SU), arms(P, [(0, .070), (.2, .068)]), .06); return np.sqrt((s - .029) ** 2 + (at(P) * 1.0) ** 2) - .036
    def fold(Q): x, y, z = Q; a = np.arctan2(y, z - 1.25); tie = sum(np.exp(-((a - q) / .035) ** 2) for q in (-2.5, .75, 2.35)); return .0045 * ridge(x * 9, y * 9, z * 9, 181) + .0030 * np.sin(at(Q) * 260 + 3 * noise(x * 6, y * 6, z * 6, 183)) - .008 * tie
    m.add('skatka', C.Clay((-.30, -.26, .88), (.32, .27, 1.62), .0042).shape(f, fold), lambda Q: tone(Q, COAT, .15), 760, skin='body', weave=430, bump=.6)
class As:
    """Lets a part from the winter set be made under another name, colour and cloth."""
    def __init__(s, m, names, colour=None, **k): s.m, s.names, s.colour, s.k, s.side = m, names, colour, k, m.side
    def add(s, name, pq, colour, goal, *a, **k):
        if name in s.names: s.m.add(s.names[name], pq, s.colour or colour, goal, *(('cloth', a[1]) if a and a[0] == 'fur' else a), **{**k, **s.k})
def blobs(Q):
    """Green with big brown shapes, like the Soviet scouts' suits."""
    x, y, z = Q; k = tone(Q, (.120, .138, .052), .12, low=.95, dirt=(.11, .095, .06)); w = noise(x * 9, y * 9, z * 9, 191) * .5; n = noise(x * 7.5 + w, y * 7.5, z * 5.5 + w, 193) + .45 * noise(x * 17, y * 17, z * 14, 195); q = ss(.13, .16, n)[:, None]; return k * (1 - q) + np.array((.050, .038, .022), np.float32) * q
def hands44(m):
    import json as J; G = J.load(open(os.path.join(ROOT, 'public', 'assets', 'guns', 'grips.json')))['m2830']; src = H.bare()
    for side, key in (('R', 'hold'), ('L', 'fore')):
        o = H.posed(src, G[key]['pose'], H.I4(), side, 'tmp' + side); d = o.modifiers.new('s', 'SUBSURF'); d.levels = 1; only(o); bpy.ops.object.modifier_apply(modifier='s'); n = len(o.data.vertices); p = np.zeros(n * 3, np.float32); o.data.vertices.foreach_get('co', p); q = np.zeros(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', q); m.add('hand' + side, (p.reshape(-1, 3), q.reshape(-1, 4)), (.43, .235, .160), 330, 'skin', 'hand' + side, r=.55, bump=.35); bpy.data.objects.remove(o)
    bpy.data.objects.remove(src)
B = ['legs', 'boots', 'belt', 'face', 'handR', 'handL']; F_, S_ = ['coat', 'collar'] + B, ['coat', 'boards'] + B
WEAR['fi44'] = {'rifle': F_ + ['cap', 'pouches', 'bag', 'flask'], 'smg': F_ + ['cap', 'drum', 'drum2', 'bag'], 'mg': F_ + ['helmet', 'chin', 'pouches', 'satchel'], 'sniper': F_ + ['cap', 'scarf', 'pouches', 'flask'], 'at': F_ + ['helmet', 'chin', 'bag', 'satchel', 'strap']}
WEAR['su44'] = {'rifle': S_ + ['pilotka', 'pouches', 'skatka', 'bag', 'flask'], 'smg': S_ + ['helmet', 'chin', 'drum', 'bag', 'strap'], 'mg': S_ + ['helmet', 'chin', 'pouches', 'sack', 'packstraps'], 'sniper': ['camo', 'camohood', 'camocap'] + B + ['pouches', 'bag'], 'at': S_ + ['pilotka', 'satchel', 'bag', 'strap']}
OVER.update({'boards', 'scarf', 'skatka', 'camohood', 'camocap', 'cap', 'pilotka', 'chin', 'helmet'})
def sculpt44(side, only_=None):
    m = Man(side); want = lambda *n: only_ is None or any(x in only_ for x in n); fi = side == 'fi44'; rows = ROWS[side]
    if want('coat'): tunic(m)
    if want('legs'): legs(m, TROUS_FI if fi else TROUS_SU, top=.95, boot=.36 if fi else .43, baggy=.96)
    if want('boots'): boots44(m, .37, (.046, .031, .021), True) if fi else boots44(m, .445, (.026, .022, .020))
    if want('belt'): straps(m, rows, 1.0)
    if want('face'): face44(m)
    if want('helmet'): helmet44(m)
    if want('satchel'): satchel(m)
    if want('strap'): slung(m, rows, .93, 0, CANVAS)
    if want('bag'): hipbag(m, -.205, (.175, .165, .120) if fi else CANVAS)
    if fi:
        if want('collar'): collar(m)
        if want('cap'): fieldcap(m)
        if want('scarf'): collar_roll(As(m, {'roll': 'scarf'}, lambda Q: tone(Q, (.075, .092, .045), .2)))
        if want('pouches'): pouches_fi(m)
        if want('drum'): drumbag(m, .150, LEATHER, .058); drumbag(m, -.150, LEATHER, .058, 'drum2')
        if want('flask'): hipbag(m, .198, (.085, .088, .070), (.026, .050, .070), .905, -.055, 'flask')
    else:
        if want('boards'): boards(m)
        if want('pilotka'): pilotka(m)
        if want('pouches'): pouches_su(m)
        if want('drum'): drumbag(m, .155, CANVAS, .070)
        if want('flask'): hipbag(m, .200, (.135, .118, .062), (.028, .052, .078), .900, -.055, 'flask')
        if want('skatka'): skatka(m)
        if want('sack'): sack(m, (.165, .145, .082)); packstraps(m, rows)
        if want('camo'): coat_fi(As(m, {'coat': 'camo'}, blobs, weave=640))
        if want('camohood'): hood(As(m, {'hood': 'camohood', 'furcap': 'camocap'}, blobs))
    if want('handR', 'handL'): hands44(m)
    return m
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; side = A[0]; t0 = time.time()
    if A[1] == 'head': m = sculpt44(side, set(WEAR[side][A[2]]) - {'legs', 'boots', 'handR', 'handL', 'bag', 'flask', 'satchel', 'belt', 'pouches', 'drum'}); look(m, f'{side}_head_{A[2]}', HEAD, WEAR[side][A[2]], (560, 620), 75)
    elif A[1] == 'body': m = sculpt44(side, set(WEAR[side][A[2]])); look(m, f'{side}_body_{A[2]}', BODY, WEAR[side][A[2]])
    elif A[1] == 'bake': bake(sculpt44(side))
    print('took', round(time.time() - t0))
