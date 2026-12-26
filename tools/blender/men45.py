"""Soldiers of the Pacific, 1942: United States Marines and the Japanese Army. The cutter (jacket, cap, pouches) takes any cloth and any shape, so later armies can use it too.
blender -b --factory-startup -P tools/blender/men45.py -- us|jp head|body|bake [class], and after a bake: python tools/blender/mentint.py jp us"""
import sys, os, time; sys.path.insert(0, os.path.dirname(__file__))
import men44; from men44 import *
import men
SAGE = (.146, .170, .104); SAGE2 = (.130, .153, .092); WEB = (.300, .245, .130); LEGGING = (.345, .285, .165); OD = (.070, .076, .038); RUSSET = (.120, .056, .024)
TAN = (.300, .222, .092); TAN2 = (.262, .190, .078); WOOL = (.215, .165, .078); JHELM = (.155, .118, .050); JLEATHER = (.135, .060, .022); HIDE = (.100, .052, .026); YELLOW = (.52, .36, .05); CRIMSON = (.30, .020, .020)
HAIR.update(us=(.085, .052, .027), jp=(.012, .010, .009)); BROWN_EYE = (.050, .024, .012)
T_US = [(1.543, .062, .064, -.018), (1.50, .088, .078, -.018), (1.465, .141, .098, -.014), (1.42, .180, .118, -.010), (1.36, .195, .134, -.004), (1.27, .197, .143, .000), (1.17, .189, .141, .003), (1.08, .180, .135, .004), (1.025, .170, .129, .004), (.985, .177, .136, .003), (.90, .194, .154, .000), (.78, .207, .169, -.002)]
T_JP = [(1.545, .0615, .0635, -.018), (1.50, .086, .077, -.018), (1.465, .137, .095, -.014), (1.42, .174, .114, -.010), (1.36, .186, .127, -.004), (1.27, .187, .134, .000), (1.17, .178, .131, .003), (1.08, .170, .125, .004), (1.025, .162, .121, .004), (.985, .168, .127, .003), (.90, .188, .148, .000), (.80, .203, .165, -.002)]
RS['us'] = [(0, .065), (.05, .071), (.15, .070), (.285, .064), (.40, .056), (.47, .050), (.505, .0455), (.511, .0475), (.545, .0465), (.550, .0440)]; RS['jp'] = [(0, .063), (.05, .068), (.15, .065), (.285, .060), (.40, .052), (.458, .0465), (.468, .0500), (.536, .0470), (.545, .0445)]
ROWS.update(us=T_US, jp=T_JP); HEMS = {'us': .775, 'jp': .80}
def jacket(m, rows, rs, hem, col, fade, pk=(), fl=(), bt=(), bt2=(), metal=TIN, bx=.004, lap=.0034, gather=1.0, cuff=None, weave=560, big=1.0, name='coat', seam=None, dirt=(.13, .11, .075), loose=1.0, paint=None):
    """Any jacket. pk: patch pockets (x, z, width, height), fl: their flaps (x, top, width, height), bt: buttons down the front, bt2: on the pockets. x is signed: minus is the wearer's left."""
    g = C.Clay((-.68, -.25, hem - .03), (.68, .25, 1.575), .0038); shape = lambda P: smin(torso(P, rows, hem), arms(P, rs), .05); end = rs[-1][0]
    def fold(Q):
        x, y, z = Q; ax = np.abs(x); t = theta(x, y); u, r, e = along(sx(Q)); arm = ss(.02, .10, u) * ss(.155, .20, ax) * (z > .95) * ss(.12, .10, r); bd = 1 - arm; front = ss(.0, .04, y); w = fbm(x * 7, y * 7, z * 7, 202, 2)
        G = .0066 * gather * np.exp(-((z - 1.02) / .075) ** 2) * (1 - np.exp(-((z - 1.02) / .030) ** 4)) * np.sin(t * 17 + 4 * w); skirt = .0085 * loose * ss(1.0, .80, z) * np.sin(t * 7 + 3 * noise(x * 4, y * 4, z * 2, 207)); B = .0068 * big * ridge(x * 6 + z * 3, y * 7, z * 8 + ax * 8, 201); fine = .0024 * ridge(x * 19, y * 19, z * 24, 204)
        a = np.arctan2(e[1], e[2]); ring = ridge(np.cos(a) * 1.3 + 9, np.sin(a) * 1.3, u * 22 + .8 * np.sin(a), 209); near = .34 + 1.0 * np.exp(-((u - .285) / .080) ** 2) + .30 * loose * np.exp(-((u - .44) / .045) ** 2); lim = (cuff or end) - .01; sleeve = .0082 * big * ring * near * ss(lim, lim - .015, u) + .0023 * ridge(x * 21, y * 21, z * 21, 205); neck = ss(1.53, 1.46, z)
        out = sum((.0042 * patch(x, z, *p) for p in pk), 0 * x) + sum((.0036 * flap(x, z, *p)[0] for p in fl), 0 * x); calm = 1 - .6 * front * np.clip(sum((patch(x, z, *p) for p in pk), 0 * x), 0, 1); L = lap * ss(bx + .015, bx + .011, x) * ss(-.05, -.02, x) * ss(1.505, 1.480, z); dots = sum((.0040 * ss(.0085, .0050, np.hypot(x - bx, z - q)) for q in bt), 0 * x) + sum((.0040 * ss(.0075, .0045, np.hypot(x - p, z - q)) for p, q in bt2), 0 * x)
        yoke = -.0018 * np.exp(-((z - seam) / .003) ** 2) * (ax < .16) if seam else 0
        return bd * (G + (skirt + (B + fine) * calm) * neck * (1 - np.exp(-((z - 1.02) / .035) ** 2))) + arm * sleeve + bd * (front * (out + L + dots) + yoke)
    def c(Q):
        x, y, z = Q; q = paint(Q) if paint else tone(Q, col, .13, low=1.0, dirt=dirt); f = (y > .03) & (np.abs(x) < .20); s = np.zeros_like(x)
        for p in pk: s = np.maximum(s, edge(x, z, *p) * .5)
        for p in fl: s = np.maximum(s, flap(x, z, *p)[1] * .9)
        s = np.maximum(s, np.exp(-((x - bx - .015) / .0022) ** 2) * .8); q *= (1 - .45 * s * f)[:, None]; k = np.clip(ss(1.36, 1.46, z) * .26 + .16 * fbm(x * 9, y * 9, z * 9, 231), 0, .36)[:, None]; q = q * (1 - k) + np.array(fade, np.float32) * k
        sweat = np.clip(.75 * np.exp(-((np.abs(x) - .155) / .035) ** 2 - ((z - 1.335) / .055) ** 2) + .55 * np.exp(-(x / .055) ** 2 - ((z - 1.36) / .085) ** 2) * (y < 0) + .35 * np.exp(-(x / .04) ** 2 - ((z - 1.42) / .05) ** 2) * (y > 0) + .35 * fbm(x * 14, y * 14, z * 14, 233) * ss(1.2, 1.35, z), 0, .6)[:, None]; q = q * (1 - .42 * sweat)
        for z_ in bt: q[f & (np.hypot(x - bx, z - z_) < .0074)] = metal
        for p, z_ in bt2: q[f & (np.hypot(x - p, z - z_) < .0064)] = metal
        u, r, e = along(sx(Q))
        if cuff: q[(np.abs(u - cuff) < .0022) & (np.abs(x) > .3)] *= .6
        return q
    m.add(name, g.shape(shape, fold, hollow(hem)), c, 2900, skin='coat', weave=weave)
def collar45(m, col, R0=.0775, h=.025, point=.014, gap=.005, tabs=None, weave=560):
    def f(P):
        q = turn_(P, (0, -.014, 1.512), (-14, 0, 0)); e = np.sqrt(q[0] ** 2 + (q[1] / .95) ** 2); R = R0 - .36 * q[2]; tip = point * ss(.03, .085, q[1]); d = np.maximum(np.abs(e - R) - .0052, np.maximum(q[2] - h, -h - .002 - tip - q[2])); return smax(d, gap + .62 * np.clip(.022 - q[2], 0, 1) - np.where(q[1] > 0, np.abs(q[0]), 1.0), .005)
    def c(Q):
        k = tone(Q, col, .1); q = turn_(Q, (0, -.014, 1.512), (-14, 0, 0)); ax = np.abs(q[0]); s = np.exp(-((q[2] + h - .001 + point * ss(.03, .085, q[1])) / .0016) ** 2) * .4; k = k * (1 - s)[:, None]
        if tabs: u = q[2] - .0095; t = (q[1] > .025) & (ax > .016) & (ax < .050) & (np.abs(u) < .0088); k[t] = tabs; k[t & (np.hypot(ax - .033, u) < .0040)] = YELLOW; k[t & (np.abs(u) < .0013) & (np.abs(ax - .033) > .005)] = YELLOW
        return k
    m.add('collar', C.Clay((-.135, -.135, 1.43), (.135, .125, 1.575), .0024).shape(f), c, 340, skin='collar', weave=weave)
def shoes(m, colour, h=.150, sole=(.030, .022, .016)):
    """Laced ankle boots."""
    base = lambda P: foot(P, h, .049, .055, .038)
    def f(P): d = base(P); x, y, z = sx(P); return np.minimum(np.minimum(d, np.maximum(d - .0050, z - .015)), np.maximum(d - .003, np.maximum(z - .028, y + .012)))
    lace = lambda Q: (np.abs(np.abs(Q[0]) - .108) < .016) * (Q[1] > .0) * ss(.06, .075, Q[2])
    fold = lambda Q: .0040 * ridge(np.arctan2(np.abs(Q[0]) - .108, Q[1]) * 1.2, 0 * Q[0], Q[2] * 24, 251) * np.exp(-((Q[2] - .10) / .05) ** 2) + .0016 * np.sin(Q[2] * 420) * lace(Q) + .0018 * ridge(Q[0] * 30, Q[1] * 30, Q[2] * 30, 253)
    def c(Q): k = tone(Q, colour, .2); k[Q[2] < .014] = sole; k[(lace(Q) > .5) & (np.sin(Q[2] * 420) > .2)] = np.array(colour) * 1.7; mud = np.clip(.9 * fbm(Q[0] * 22, Q[1] * 22, Q[2] * 22, 255) + 1.25 * ss(.13, .010, Q[2]) - .40, 0, .8)[:, None]; return k * (1 - mud) + np.array((.105, .072, .042), np.float32) * mud
    m.add('boots', C.Clay((-.20, -.13, 0), (.20, .22, h + .02), .0030).shape(f, fold), c, 560, 'leather', 'legs', r=.72)
def shin(P, rs, off=0.0):
    """Lower leg as a tube: rows of (height, radius)."""
    x, y, z = sx(P); cx = np.interp(z, (.1, .505), (.106, .101)).astype(np.float32); cy = np.interp(z, (.1, .505), (-.026, .006)).astype(np.float32); R = np.interp(z, [a for a, _ in rs], [b for _, b in rs]).astype(np.float32); return np.sqrt((x - cx) ** 2 + ((y - cy) / 1.05) ** 2) - R + off
LR = [(.085, .066), (.13, .0660), (.18, .0665), (.22, .0670), (.29, .0735), (.375, .0740)]
def leggings(m):
    """Canvas leggings: laced on the outside, a strap under the boot."""
    def f(P):
        x, y, z = sx(P); d = smin(shin(P, LR), cap((x - .108, y, z), (0, .0, .095), (.002, .058, .084), .056, .049), .03); d = np.maximum(d, np.maximum(z - .378, .068 + .30 * np.clip(y - .02, -.05, .1) - z)); X = (x - .108, y, z); under = np.maximum(np.abs(np.hypot(X[0], z - .045) - .052) - .0030, np.maximum(np.abs(y + .010) - .010, z - .085)); return np.minimum(d, under)
    side = lambda Q: ss(.030, .040, np.abs(Q[0]) - .108)
    fold = lambda Q: .0028 * ridge(Q[0] * 12, Q[1] * 12, Q[2] * 20, 261) - .0028 * np.exp(-((Q[1] + .012) / .0035) ** 2) * side(Q) + .0028 * ss(.0065, .004, np.hypot(np.abs(Q[1] + .012) - .011, (Q[2] % .030) - .015)) * side(Q) + .0026 * ss(.366, .370, Q[2])
    def c(Q):
        k = tone(Q, LEGGING, .16, low=.36, dirt=(.12, .08, .045)); s = side(Q) > .5; k[s & (np.hypot(np.abs(Q[1] + .012) - .011, (Q[2] % .030) - .015) < .0045)] = (.16, .115, .05); k[s & (np.abs(Q[1] + .012) < .010) & (np.abs((Q[2] % .030) - .015) < .0022)] = (.12, .092, .050); mud = np.clip(.8 * fbm(Q[0] * 18, Q[1] * 18, Q[2] * 18, 263) + 1.1 * ss(.24, .06, Q[2]) - .42, 0, .75)[:, None]; return k * (1 - mud) + np.array((.105, .072, .042), np.float32) * mud
    m.add('leggings', C.Clay((-.20, -.11, .0), (.20, .12, .40), .0030).shape(f, fold), c, 460, 'cloth', 'legs', weave=430)
def puttees(m):
    """Strips of wool wound from the ankle to the knee, held by crossing tapes."""
    P_ = [(.10, .0540), (.15, .0535), (.22, .0600), (.30, .0690), (.390, .0700)]; a = lambda Q: np.arctan2(np.abs(Q[0]) - .104, Q[1] + .01) / 6.2832; turns = lambda Q: ((Q[2] / .031) + a(Q) * np.sign(Q[0])) % 1; tape = lambda Q: np.minimum(np.abs(((Q[2] - .13) / .17 + a(Q)) % .5 - .25), np.abs(((Q[2] - .13) / .17 - a(Q)) % .5 - .25)) / .5 * .17
    f = lambda P: np.maximum(shin(P, P_), np.maximum(P[2] - .392, .105 - P[2]))
    def fold(Q): t = tape(Q); return .0040 * (turns(Q) - .5) - .002 * np.exp(-((turns(Q) - .02) / .06) ** 2) + .0030 * ss(.0075, .0050, t) * (Q[2] > .15) * (Q[2] < .36) + .0016 * ridge(Q[0] * 14, Q[1] * 14, Q[2] * 22, 265)
    def c(Q): k = tone(Q, WOOL, .16, low=.36, dirt=(.10, .07, .04)); k *= (1 - .55 * np.exp(-((turns(Q) - .02) / .07) ** 2))[:, None]; k[(tape(Q) < .0058) & (Q[2] > .15) & (Q[2] < .36)] = TAN; mud = np.clip(.8 * fbm(Q[0] * 18, Q[1] * 18, Q[2] * 18, 267) + 1.1 * ss(.24, .08, Q[2]) - .42, 0, .75)[:, None]; return k * (1 - mud) + np.array((.105, .072, .042), np.float32) * mud
    m.add('leggings', C.Clay((-.20, -.11, .09), (.20, .11, .41), .0028).shape(f, fold), c, 460, 'cloth', 'legs', weave=380, bump=.7)
def face45(m):
    add = m.add
    class Dusty:  # the shared head with a little jungle dirt on it
        side = m.side
        def add(s, name, pq, colour, *a, **k):
            def c(Q): q = colour(Q); x, y, z = Q; dirt = np.clip(.45 * fbm(x * 30, y * 30, z * 30, 271) + .06, 0, .26)[:, None] * (y < .085)[:, None]; return q * (1 - dirt) + np.array((.17, .10, .06), np.float32) * dirt
            return add(name, pq, c, *a, **k)
    face44(Dusty())
def m1helmet(m):
    def f(P):
        x, y, z = P; d = ell(P, (0, -.012, 1.7040), (.1130, .1350, .1175)); d = np.where(z < 1.704, ell((x, y, np.maximum(z, 1.704)), (0, -.012, 1.7040), (.1130, .1350, .1175)), d) - .0040 * ss(1.676, 1.655, z) - .0170 * ss(1.722, 1.692, z) * ss(.055, .115, y); low = 1.6625 - .010 * np.exp(-((y - .005) / .045) ** 2) + .0270 * ss(.055, .118, y); return smax(np.maximum(d, -(d + .0055)), low - z, .003)
    m.add('helmet', C.Clay((-.15, -.17, 1.64), (.15, .18, 1.84), .0026).shape(f), lambda Q: tone(Q, OD, .22, low=1.75, dirt=(.13, .095, .055)), 700, 'paint', 'head', r=.78, weight=1.2, bump=.45)
    def strap(P): d = np.minimum(np.abs(face_field(P) - .0060), 1) - .0018; s = np.abs(P[1] - .025 - .30 * np.clip(1.64 - P[2], 0, .1)) - .0085; return np.maximum(np.maximum(d, s), P[2] - 1.715)
    m.add('chin', C.Clay((-.11, -.03, 1.52), (.11, .10, 1.725), .0022).shape(strap), WEB, 170, 'cloth', 'head', r=.8)
def jhelmet(m):
    """Bowl-shaped helmet under a string net, tied with cloth tapes."""
    d0 = lambda P: ell((P[0], P[1], np.maximum(P[2], 1.712)), (0, -.014, 1.7120), (.1160, .1350, .1110)) - .0120 * ss(1.704, 1.668, P[2]) * (.55 + .45 * ss(.03, -.09, P[1]))
    net = lambda Q: (lambda a, z: np.minimum(np.abs((a * 6.5 + z / .024) % 1 - .5), np.abs((a * 6.5 - z / .024) % 1 - .5)))(np.arctan2(Q[0], Q[1] + .014), np.minimum(Q[2], 1.80) + .25 * np.hypot(Q[0], Q[1] + .014))
    f = lambda P: (lambda d: smax(np.maximum(d, -(d + .0060)), 1.6670 + .0200 * ss(.055, .115, P[1]) - P[2], .003))(d0(P)); fold = lambda Q: .0026 * ss(.13, .05, net(Q)) + .0008 * ridge(Q[0] * 30, Q[1] * 30, Q[2] * 30, 281)
    def c(Q): k = tone(Q, JHELM, .2, low=1.75, dirt=(.12, .085, .05)); w = ss(.13, .07, net(Q))[:, None] * .8; k = k * (1 - w) + np.array((.150, .135, .058), np.float32) * w; return star(k, Q, 1.742, .0145, .06, YELLOW, (.05, .04, .02))
    m.add('helmet', C.Clay((-.155, -.175, 1.64), (.155, .165, 1.84), .0025).shape(f, fold), c, 760, 'paint', 'head', r=.88, weight=1.35, bump=.5)
    def strap(P): x, y, z = P; F = face_field(P); d = np.abs(F - .0060) - .0022; s = np.minimum(np.abs(y - .030 - .34 * np.clip(1.64 - z, 0, .1)) - .0060, np.abs(y + .022 - .95 * np.clip(1.66 - z, 0, .1)) - .0060); knot = ell(P, (0, .078, 1.562), (.012, .009, .010)); return np.minimum(np.maximum(np.maximum(d, s), z - 1.712), knot)
    m.add('chin', C.Clay((-.11, -.05, 1.52), (.11, .11, 1.725), .0022).shape(strap), TAN2, 220, 'cloth', 'head', r=.9)
def softcap(m, name, rows, col, peak=(.070, .058, -24, 1.712), badge=None, pleat=0, seam=0, band_=1.735, weave=560):
    """Cloth cap with a peak."""
    w, L, tilt, z0 = peak; f = lambda P: loft(P, rows)
    def fold(Q): x, y, z = Q; a = np.arctan2(x, y + .015); return .0026 * ridge(x * 14, y * 14, z * 15, 291) * ss(band_, band_ + .03, z) + .0022 * ss(band_ + .002, band_ - .002, z) + pleat * .0026 * np.sin(a * 34) * ss(band_, band_ + .01, z) * ss(1.805, 1.785, z) + seam * .0032 * np.exp(-(x / .003) ** 2) * (z > band_)
    def post(P, d): q = turn_(P, (0, .086, z0), (tilt, 0, 0)); vis = np.maximum(np.maximum(np.sqrt((P[0] / w) ** 2 + ((q[1] + .008) / L) ** 2) * L - L, np.abs(q[2] + 2.0 * P[0] ** 2) - .0032), -.020 - q[1]); shell = np.maximum(np.maximum(d, -(d + .006)), 1.706 - P[2]); return np.minimum(shell, smin(vis.astype(np.float32), shell, .005))
    def c(Q): k = tone(Q, col, .12); s = np.exp(-((Q[2] - band_) / .0022) ** 2) * .4; k = k * (1 - s)[:, None]; return star(k, Q, 1.760, .0115, .06, *badge) if badge else k
    m.add(name, C.Clay((-.115, -.145, 1.66), (.115, .165, 1.835), .0025).shape(f, fold, post), c, 780, 'cloth', 'head', weave=weave, weight=1.5)
def neckflaps(m):
    """Four strips of cloth behind the cap that keep the sun off the neck."""
    def f(P): x, y, z = P; t = np.clip((1.725 - z) / .19, 0, 1); wav = .0085 * np.sin(np.arctan2(x, -y) * 5 + z * 26) + .004 * np.sin(np.arctan2(x, -y) * 13 - z * 40); rx, ry = .0935 + .006 * np.sin(t * 3.1) + .012 * t, .1125 - .010 * np.sin(t * 3.1) + .004 * t; r = np.sqrt((x / rx) ** 2 + ((y + .016) / ry) ** 2); d = np.abs((r - 1) * .10 - wav * t) - .0026; a = np.abs(np.arctan2(x, -(y + .016))); gap = np.minimum(np.abs(a), np.abs(a - .82)); d = np.maximum(d, (.0012 + .0050 * t * t) - gap * .10); return np.maximum(d, np.maximum(np.maximum(a - 1.68, 1.545 + .010 * np.sin(a * 5) - z), z - 1.730))
    m.add('flaps', C.Clay((-.15, -.17, 1.52), (.15, .06, 1.74), .0026).shape(f), lambda Q: tone(Q, TAN, .12), 330, 'cloth', 'collar', weave=560)
def webbelt(m, rows, col, tall=.034, wide=.047, thick=.0115, first=.30, name='pouches', closed=TIN, kind='cloth'):
    """Belt with pockets all the way round."""
    P0 = lambda Q: np.abs(theta(Q[0], Q[1])) * .160; cell = lambda Q: np.abs(((P0(Q) - first * .16) % wide) - wide / 2) - wide / 2 + .0035
    def f(P): d = loft(P, rows); z = P[2] - 1.012; body_ = np.maximum(np.maximum(np.abs(d - .012 - thick) - thick, np.abs(z) - tall), cell(P)); lid = np.maximum(np.maximum(np.abs(d - .0135 - thick) - thick - .0012, np.abs(z - tall * .52) - tall * .5), cell(P) - .0012); k = np.minimum(body_, lid); return smax(np.where(np.abs(theta(P[0], P[1])) < first, .05, k).astype(np.float32), -.001 + 0 * d, .001)
    def c(Q): k = tone(Q, col, .14); w = (P0(Q) - first * .16) % wide - wide / 2; k[(np.hypot(w, Q[2] - 1.002) < .0050) & (loft(Q, rows) > .025)] = closed; return k
    m.add(name, C.Clay((-.25, -.21, .955), (.25, .23, 1.065), .0027).shape(f), c, 760, kind, 'body', weave=760, r=.55)
def ammobox(m, col=JLEATHER):
    """Two leather boxes in front and a big one behind."""
    def f(P): X = sx(P); q = turn_(X, (.088, .136, .996), (4, 0, -17)); d = np.minimum(box(q, (0, .016, -.004), (.045, .020, .034), .005), box(q, (0, .018, .024), (.047, .022, .013), .005)); b = turn_(P, (0, -.138, .992), (0, 0, 0)); return np.minimum(d, np.minimum(box(b, (0, -.018, -.004), (.070, .022, .040), .005), box(b, (0, -.020, .028), (.072, .024, .014), .005)))
    def c(Q): k = tone(Q, col, .22); x, y, z = Q; k[(np.abs(np.abs(x) - .094) < .006) & (z < 1.012) & (z > .975) & (y > 0)] *= .55; return k
    m.add('pouches', C.Clay((-.20, -.20, .94), (.20, .21, 1.05), .0026).shape(f), c, 520, 'leather', 'body', r=.46)
def haversack(m, col=WEB):
    """Marine pack: a square canvas pack with a flap, straps and a rolled poncho on top."""
    def f(P):
        x, y, z = P; d = box(P, (0, -.186, 1.235), (.122, .048, .150), .022); lid = box(P, (0, -.192, 1.325), (.128, .052, .062), .018); roll_ = np.maximum(np.hypot(y + .190, z - 1.415) - .043, np.abs(x) - .150); st = np.maximum(np.minimum(box(P, (0, -.189, 1.235), (.124, .0515, .152), .022), np.hypot(y + .190, z - 1.415) - .046), np.abs(np.abs(x) - .066) - .010); return np.minimum(np.minimum(smin(d, lid, .006), roll_), st)
    def c(Q): x, y, z = Q; k = tone(Q, col, .16); r = np.hypot(y + .190, z - 1.415) < .0475; k[r] = tone(Q, (.115, .125, .062), .2)[r]; s = np.abs(np.abs(x) - .066) < .010; k[s] = np.array(WEB) * 1.12; return k
    m.add('sack', C.Clay((-.17, -.26, 1.05), (.17, -.11, 1.48), .0036).shape(f, lambda Q: .0052 * ridge(Q[0] * 9, Q[1] * 9, Q[2] * 10, 297)), c, 460, 'cloth', 'chest', weave=600)
def straps45(m, rows, col=CANVAS):
    """Shoulder straps that go on under the arms and back to the pack."""
    def f(P): X = sx(P); d = np.abs(smin(loft(P, rows), arms(P, [(0, .075), (.2, .073)]), .05) - .007) - .0035; k = np.maximum(np.abs(X[0] - .112 - .9 * np.clip(1.33 - P[2], 0, .3) ** 1.5) - .016, np.maximum(1.118 - P[2], -.045 - P[1])); back = np.maximum(np.abs(X[0] - .112 + .070 * ss(1.50, 1.35, P[2])) - .016, np.maximum(1.325 - P[2], P[1] + .040)); k = np.minimum(k, back); under = np.maximum(np.abs(P[2] - 1.122) - .0135, np.maximum(P[1] - .055, .085 - X[0])); return np.maximum(d, np.minimum(k, under))
    m.add('packstraps', C.Clay((-.23, -.20, 1.09), (.23, .18, 1.55), .0034).shape(f), col, 520, 'cloth', 'body', weave=800)
def leaves(m, name, spots, skin, seed, cols=((.050, .105, .020), (.085, .150, .030), (.150, .165, .045), (.120, .085, .035)), L=.085, W=.017):
    """Leaves and grass pushed under a net: thin curved blades."""
    r = np.random.default_rng(seed); p, q, col = [], [], []
    for at, out, n, size in spots:
        at, out = np.array(at, float), np.array(out, float); out /= np.linalg.norm(out)
        for _ in range(n):
            d = out + r.normal(0, .55, 3); d /= np.linalg.norm(d); s = np.cross(d, r.normal(0, 1, 3)); s /= np.linalg.norm(s); u = np.cross(s, d); o = at + r.normal(0, .010, 3); l = L * size * r.uniform(.65, 1.3); w = W * size * r.uniform(.7, 1.3); c = np.array(cols[r.integers(len(cols))]) * r.uniform(.75, 1.25); k = len(p); prof = (.35, .95, 1.0, .62, .06)
            for i, f in enumerate(prof):
                t = i / 4; mid = o + d * l * t + np.array((0, 0, -1.)) * l * .38 * t * t; p += [mid - s * w * f + u * w * f * .45, mid, mid + s * w * f + u * w * f * .45]; col += [c * (.8 + .3 * t), c * (1.05 + .3 * t), c * (.8 + .3 * t)]
            for i in range(4): a = k + i * 3; q += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
    P, K = np.array(p, np.float32), np.array(col, np.float32); m.add(name, (P, np.array(q, np.int32)), lambda Q: K[:len(Q[0])], len(q) * 2, 'cloth', skin, weave=300, bump=.3, weight=.8)
def ring_spots(z, rx, ry, cy, n, seed, k, size, lift=.6, lo=0, hi=6.283): r = np.random.default_rng(seed); return [((math.sin(a) * rx, cy + math.cos(a) * ry, z + r.normal(0, .008)), (math.sin(a), math.cos(a), lift), k, size * r.uniform(.8, 1.2)) for a in np.linspace(lo, hi, n + 1)[:-1] + r.uniform(0, .5, n)]
def spots_of(P): X = P; n = noise(X[0] * 8, X[1] * 8, X[2] * 6, 299); return n
A_, J_ = ['coat', 'collar', 'legs', 'leggings', 'boots', 'belt', 'face', 'handR', 'handL'], ['coat', 'collar', 'legs', 'leggings', 'boots', 'belt', 'face', 'handR', 'handL']
WEAR['us'] = {'rifle': A_ + ['helmet', 'chin', 'pouches', 'sack', 'packstraps', 'flask'], 'smg': A_ + ['helmet', 'chin', 'drum', 'satchel', 'strap', 'flask'], 'mg': A_ + ['helmet', 'chin', 'bigpouch', 'flask', 'bag'], 'sniper': A_ + ['cap', 'pouches', 'flask', 'bag']}
WEAR['jp'] = {'rifle': J_ + ['cap', 'flaps', 'pouches', 'bag', 'flask', 'strap'], 'smg': J_ + ['helmet', 'chin', 'drum', 'satchel', 'strap', 'flask'], 'mg': J_ + ['helmet', 'chin', 'pouches', 'sack', 'packstraps', 'bag'], 'sniper': J_ + ['helmet', 'chin', 'twigs', 'cape', 'pouches', 'flask']}
OVER.update({'flaps', 'twigs', 'cape', 'bigpouch', 'leggings'})
def sculpt45(side, only_=None):
    m = Man(side); want = lambda *n: only_ is None or any(x in only_ for x in n); rows, us = ROWS[side], side == 'us'
    if us:
        if want('coat'): jacket(m, T_US, RS['us'], .775, SAGE, (.215, .245, .160), pk=[(-.092, 1.305, .112, .128), (.104, .885, .150, .150), (-.104, .885, .150, .150)], bt=(1.440, 1.325, 1.205, 1.090), metal=(.085, .080, .070), gather=.9, big=1.15, loose=1.25, weave=440, seam=None)
        if want('collar'): collar45(m, SAGE, .0790, .025, .020, .012, weave=440)
        if want('legs'): legs(m, SAGE2, top=.95, boot=.355, baggy=1.06, weave=440)
        if want('leggings'): leggings(m)
        if want('boots'): shoes(m, RUSSET, .118)
        if want('belt'): straps(m, rows, 1.0, WEB)
        if want('helmet'): m1helmet(m)
        if want('cap'): softcap(m, 'cap', [(1.822, .072, .090, -.014), (1.812, .084, .103, -.014), (1.775, .0900, .1110, -.015), (1.704, .0905, .1120, -.015)], SAGE, (.074, .070, -20, 1.714), pleat=1, weave=440)
        if want('pouches'): webbelt(m, rows, WEB)
        if want('bigpouch'): webbelt(m, rows, WEB, .056, .076, .0185, .20, 'bigpouch')
        if want('sack'): haversack(m); straps45(m, rows, WEB)
        if want('drum'): webbelt(m, rows, WEB, .060, .040, .0120, .36, 'drum')
        if want('satchel'): satchel(m)
        if want('strap'): slung(m, rows, .93, 0, WEB)
        if want('bag'): hipbag(m, -.215, WEB)
        if want('flask'): hipbag(m, .208, (.255, .225, .115), (.034, .052, .080), .905, -.070, 'flask')
    else:
        if want('coat'): jacket(m, T_JP, RS['jp'], .80, TAN, (.40, .315, .165), pk=[(.088, 1.300, .108, .122), (-.088, 1.300, .108, .122)], fl=[(.088, 1.366, .116, .040), (-.088, 1.366, .116, .040), (.110, .950, .132, .044), (-.110, .950, .132, .044)], bt=(1.462, 1.375, 1.285, 1.195, 1.105), bt2=((.088, 1.336), (-.088, 1.336)), metal=(.30, .215, .085), gather=1.0, cuff=.463, weave=600, dirt=(.14, .10, .055))
        if want('collar'): collar45(m, TAN, .0790, .027, .008, .004, CRIMSON, weave=600)
        if want('legs'): legs(m, TAN2, top=.95, boot=.375, baggy=1.02, weave=600)
        if want('leggings'): puttees(m)
        if want('boots'): shoes(m, HIDE)
        if want('belt'): straps(m, rows, 1.0, JLEATHER)
        if want('helmet'): jhelmet(m)
        if want('cap'): softcap(m, 'cap', [(1.818, .050, .066, -.016), (1.808, .073, .091, -.016), (1.772, .0880, .1085, -.016), (1.704, .0905, .1120, -.016)], TAN, (.068, .056, -24, 1.712), badge=(YELLOW, (.16, .10, .03)), seam=1, weave=600)
        if want('flaps'): neckflaps(m)
        if want('pouches'): ammobox(m)
        if want('sack'): sack(m, (.235, .185, .085)); straps45(m, rows, TAN2)
        if want('drum'): hipbag(m, .150, TAN2, (.038, .060, .078), .955, .075, 'drum', -50)
        if want('satchel'): satchel(m)
        if want('strap'): slung(m, rows, .93, 0, TAN2)
        if want('bag'): hipbag(m, -.200, (.265, .200, .090))
        if want('flask'): hipbag(m, .196, (.125, .100, .045), (.036, .050, .078), .905, -.065, 'flask')
        if want('twigs'): leaves(m, 'twigs', ring_spots(1.725, .120, .140, -.014, 9, 3, 3, .85, .9) + ring_spots(1.775, .088, .104, -.014, 6, 5, 3, .75, 1.6) + [((0, -.01, 1.822), (0, .1, 1), 4, .7)], 'head', 7)
        if want('cape'): leaves(m, 'cape', [((x, y, z), (x * 3, y * 4, .1), 3, 1.25) for x, y, z in ((.165, -.055, 1.445), (-.165, -.055, 1.445), (.10, -.105, 1.440), (-.10, -.105, 1.440), (0, -.118, 1.440), (.135, -.120, 1.345), (-.135, -.120, 1.345), (.05, -.138, 1.340), (-.05, -.138, 1.340), (.175, .010, 1.452), (-.175, .010, 1.452), (.09, -.142, 1.235), (-.09, -.142, 1.235), (0, -.146, 1.230))], 'chest', 11)
    if want('face'): face45(m)
    if want('handR', 'handL'): hands44(m)
    return m
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; side = A[0]; t0 = time.time()
    if A[1] == 'head': m = sculpt45(side, set(WEAR[side][A[2]]) - {'legs', 'boots', 'leggings', 'handR', 'handL', 'bag', 'flask', 'satchel', 'belt', 'pouches', 'drum', 'bigpouch'}); look(m, f'{side}_head_{A[2]}', HEAD, WEAR[side][A[2]], (560, 620), 75)
    elif A[1] == 'body': m = sculpt45(side, set(WEAR[side][A[2]])); look(m, f'{side}_body_{A[2]}', BODY, WEAR[side][A[2]])
    elif A[1] == 'bake': bake(sculpt45(side))
    print('took', round(time.time() - t0))
