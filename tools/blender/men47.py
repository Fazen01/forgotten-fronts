"""Soldiers of China in the summer of 1937 (cn): blue-grey cotton, puttees and cloth shoes; field caps with the white sun, German helmets, a straw hat or a big sword on the back.
blender -b --factory-startup -P tools/blender/men47.py -- cn head|body|bake [class|all]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(__file__))
import men, men44, men45, heads; import men46; from men46 import *
COTTON = (.118, .144, .170); COTTON2 = (.104, .128, .152); PALE = (.215, .240, .262); PUTTEE = (.150, .168, .182); SUNBLUE = (.030, .062, .240); SUNWHITE = (.62, .63, .62); SHOE = (.020, .020, .023); SEWN = (.34, .31, .24); STRAW = (.40, .285, .125); QUILT = (.185, .165, .120); DADAO = (.36, .020, .018); KIT = (.225, .195, .125)
HAIR.update(cn=heads.KIND['cn']['hair'])
T_CN = [(1.545, .0615, .0635, -.018), (1.50, .086, .077, -.018), (1.465, .137, .095, -.014), (1.42, .175, .115, -.010), (1.36, .188, .128, -.004), (1.27, .189, .136, .000), (1.17, .181, .133, .003), (1.08, .172, .127, .004), (1.025, .162, .121, .004), (.985, .169, .128, .003), (.90, .190, .150, .000), (.79, .206, .168, -.002)]
RS.update(cn=[(0, .064), (.05, .069), (.15, .067), (.285, .062), (.40, .055), (.500, .0505), (.530, .0480), (.541, .0455)]); ROWS.update(cn=T_CN)
def sun(c, u, v, r, on):
    """White sun with twelve rays on a blue disc; u, v = across and up from its middle."""
    d = np.hypot(u, v); a = np.arctan2(u, v); w = np.abs(((a * 12 / 6.28318) % 1) - .5) * 2; c[on & (d < r)] = SUNBLUE; c[on & (d < r * (.50 + .36 * w))] = SUNWHITE; c[on & (d < r * .46) & (d > r * .37)] = SUNBLUE; return c
def sunhelmet(m):
    """German helmet with the white sun on its left side."""
    def paint_(Q):
        x, y, z = Q; k = tone(Q, (.074, .084, .078), .20, low=1.76, dirt=(.17, .13, .080)); w = np.clip(1.1 * fbm(x * 26, y * 26, z * 26, 401) - .06, 0, .34)[:, None]; k = k * (1 - w) + np.array((.160, .130, .090), np.float32) * w; return sun(k, y - .002, z - 1.752, .0190, x < -.06)
    stahlhelm(m, paint_)
def suncap(m):
    """Field cap with a peak, flaps held by two buttons, and the white sun."""
    lean = lambda P: (P[0], P[1], P[2] - .11 * (P[1] + .015)); top = lambda x: 1.757 - .013 * ss(.036, .006, np.abs(x))
    def c(Q):
        k = tone(Q, COTTON, .12); x, y, z = lean(Q); f_ = y > .05; f = np.clip(ss(1.77, 1.80, z) * .35 + .12 * fbm(x * 12, y * 12, z * 12, 403), 0, .45)[:, None]; k = k * (1 - f) + np.array(PALE, np.float32) * f; sun(k, x, z - 1.7760, .0125, f_)
        for q in (-.0135, .0135): k[f_ & (np.hypot(x - q, z - 1.728) < .0056)] = (.050, .058, .070)
        s = np.exp(-((z - np.where(y > 0, top(x), 1.757)) / .0022) ** 2) * .45; return k * (1 - s)[:, None]
    fieldcap(As(m, {'cap': 'cap'}, c))
def windings(m):
    """Puttees: strips of cotton wound from the ankle to the knee, tied below it."""
    P_ = [(.085, .0510), (.13, .0520), (.20, .0585), (.30, .0690), (.390, .0705)]; a = lambda Q: np.arctan2(np.abs(Q[0]) - .104, Q[1] + .01) / 6.2832; turns = lambda Q: ((Q[2] / .034) + a(Q) * np.sign(Q[0]) + .10 * noise(Q[0] * 9, Q[1] * 9, Q[2] * 9, 405)) % 1; tie = lambda Q: np.exp(-((Q[2] - .372) / .0055) ** 2)
    f = lambda P: np.maximum(shin(P, P_), np.maximum(P[2] - .394, .080 - P[2])); fold = lambda Q: .0046 * (turns(Q) - .5) - .0022 * np.exp(-((turns(Q) - .02) / .06) ** 2) - .0030 * tie(Q) + .0018 * ridge(Q[0] * 14, Q[1] * 14, Q[2] * 22, 265)
    def c(Q): k = tone(Q, PUTTEE, .16, low=.36, dirt=(.15, .115, .070)); k *= (1 - .55 * np.exp(-((turns(Q) - .02) / .07) ** 2))[:, None]; mud = np.clip(.8 * fbm(Q[0] * 18, Q[1] * 18, Q[2] * 18, 267) + 1.1 * ss(.24, .08, Q[2]) - .45, 0, .7)[:, None]; return k * (1 - mud) + np.array((.190, .140, .085), np.float32) * mud
    m.add('leggings', C.Clay((-.20, -.11, .07), (.20, .11, .41), .0028).shape(f, fold), c, 460, 'cloth', 'legs', weave=430, bump=.7)
def clothshoes(m):
    """Black cloth shoes on a thick sole of sewn rags, with white socks."""
    base = lambda P: foot(P, .112, .047, .052, .036)
    def f(P): d = base(P); x, y, z = sx(P); return np.minimum(np.minimum(d, np.maximum(d - .0050, z - .019)), 1)
    sock = lambda Q: ss(-.0015, .0015, Q[2] - .058 - 1.1 * np.clip(Q[1] - .030, 0, .1))
    fold = lambda Q: -.0026 * sock(Q) + .0018 * ridge(Q[0] * 26, Q[1] * 26, Q[2] * 26, 407)
    def c(Q): k = tone(Q, SHOE, .25); s = sock(Q)[:, None]; k = k * (1 - s) + tone(Q, (.36, .35, .32), .15) * s; so = Q[2] < .018; k[so] = tone(Q, SEWN, .15)[so]; dust = np.clip(.8 * fbm(Q[0] * 22, Q[1] * 22, Q[2] * 22, 255) + .75 * ss(.10, .010, Q[2]) - .30, 0, .62)[:, None]; return k * (1 - dust) + np.array((.205, .150, .092), np.float32) * dust
    m.add('boots', C.Clay((-.20, -.13, 0), (.20, .22, .135), .0030).shape(f, fold), c, 560, 'cloth', 'legs', r=.9, weave=520)
def bandolier(m, rows):
    """Cotton belt with eight pockets for rifle clips, from the left shoulder to the right hip."""
    n = np.array((.866, 0, .50)); X = lambda P: P[0] - .040; at = lambda P: X(P) * n[0] + (P[2] - 1.24) * n[2]; ln = lambda P: np.arctan2(P[1], X(P) * n[2] - (P[2] - 1.24) * n[0]) * .20; near = lambda P: smin(loft(P, rows), arms(P, [(0, .075), (.2, .073)]), .05)
    cell = lambda P: np.abs(ln(P) % .074 - .037); full = lambda P: ss(.0345, .0260, cell(P)) * ss(.040, .030, np.abs(at(P)))
    def f(P): t = .0042 + .0095 * full(P); return smax(np.maximum(np.abs(near(P) - t) - t, np.abs(at(P)) - .040), .985 - P[2], .002)
    def c(Q): k = tone(Q, QUILT, .14, dirt=(.13, .10, .06)); l = (np.abs(at(Q) + .004 - .20 * cell(Q)) < .0020) & (cell(Q) < .031); k[l] *= .55; k[cell(Q) > .0345] *= .7; k[np.hypot(cell(Q), at(Q) + .010) < .0052] = (.050, .046, .040); return k
    m.plain = {**getattr(m, 'plain', {}), 'ammo': C.Clay((-.30, -.20, .98), (.30, .22, 1.57), .004).shape(lambda P: smax(np.maximum(np.abs(near(P) - .010) - .010, np.abs(at(P)) - .040), .985 - P[2], .002))}
    m.add('ammo', C.Clay((-.30, -.20, .98), (.30, .22, 1.57), .0030).shape(f), c, 900, 'cloth', 'body', weave=620)
def strawhat(m):
    """Wide straw hat hanging on the back by its string."""
    O = (0, -.150, 1.285); T_ = (13, 0, 0); q_ = lambda P: turn_(P, O, T_); R = .212
    def f(P): x, y, z = q_(P); r = np.hypot(x, z); h = -.094 * (1 - r / R) ** .92 * (r < R) - .012 * ss(R * .55, R, r) + .012; return np.maximum(np.abs(y - h.astype(np.float32)) * .80 - .0042, r - R)
    fold = lambda Q: (lambda x, y, z: .0014 * np.sin(np.hypot(x, z) * 300))(*q_(Q))
    def c(Q): x, y, z = q_(Q); r = np.hypot(x, z); a = np.arctan2(x, z); k = tone(Q, STRAW, .16, dirt=(.20, .14, .07)); k *= (.80 + .28 * (np.sin(r * 300) > 0) * (np.sin(a * 60 + 3.1 * np.floor(r * 95)) > -.2))[:, None]; k[(r > R - .009)] *= .55; k[np.abs(r - R * .40) < .008] = (.055, .062, .075); return k.astype(np.float32)
    m.add('hat', C.Clay((-.225, -.30, 1.05), (.225, -.07, 1.52), .0036).shape(f, fold), c, 420, 'cloth', 'chest', r=.85, weave=300, bump=.5)
def bigsword(m):
    """Broad sword on the back in a canvas sheath: long grip with red cloth and a ring at its end."""
    q_ = lambda P: turn_(P, (.0, -.166, 1.235), (0, 33, 0)); red = lambda x, z: (z > .218)
    def f(P):
        x, y, z = q_(P); w = .026 + .018 * ss(.10, -.30, z) - .030 * ss(-.29, -.345, z - .35 * x); blade = np.maximum(np.maximum(np.abs(x) - w, np.abs(y) - .0085), np.maximum(z - .185, -.345 - z)); hilt = np.maximum(np.hypot(x, y) - .0135 - .0012 * np.cos(z * 420), np.maximum(.170 - z, z - .385)); gd = np.maximum(np.maximum(np.abs(x + .3 * (z - .19)) - .046, np.abs(y) - .009), np.abs(z - .192) - .0055); ring_ = np.hypot(np.hypot(x, z - .408) - .0230, y) - .0050
        tail = np.minimum(cap((x, y, z), (0, -.004, .392), (.052, -.022, .285), .006, .013), cap((x, y, z), (0, -.004, .392), (.020, -.034, .262), .006, .012)); return np.minimum(np.minimum(np.minimum(blade, hilt), np.minimum(gd, ring_)), tail)
    def c(Q):
        x, y, z = q_(Q); k = tone(Q, KIT, .16); r = tone(Q, DADAO, .25); on = z > .200; k[on] = r[on]; ring_ = (np.abs(np.hypot(x, z - .408) - .0230) < .0062) & (np.abs(y) < .0062); k[ring_ | ((np.abs(z - .192) < .0075) & (np.abs(x) > .016))] = (.17, .165, .155)
        for q in (-.23, .02, .15): k[np.abs(z - q) < .0085] = (.085, .045, .022)
        return k
    m.add('sword', C.Clay((-.28, -.225, .92), (.34, -.115, 1.66), .0030).shape(f), c, 620, 'cloth', 'chest', weave=620)
def sticks(m):
    """Two stick grenades hung on the belt at the left hip."""
    def one(P, k): q = turn_(P, (-.186 + .012 * k, .052 - .074 * k, .985), (4 - 6 * k, 6, 0)); r = np.hypot(q[0], q[1]); return np.minimum(np.minimum(np.maximum(r - .0300, np.abs(q[2] - .062) - .043), np.maximum(r - .0335, np.abs(q[2] - .062) - .003)), np.maximum(r - .0112, np.maximum(q[2] - .03, -.150 - q[2])))
    f = lambda P: np.minimum(one(P, 0), one(P, 1))
    def c(Q): k = tone(Q, (.066, .072, .058), .2); w = Q[2] < 1.003; k[w] = tone(Q, (.34, .22, .115), .15)[w]; return k
    m.add('nades', C.Clay((-.25, -.07, .81), (-.13, .11, 1.11), .0026).shape(f), c, 420, 'paint', 'body', r=.6)
def nametag(paint_):
    """Strip of white cloth with a blue edge over the left pocket."""
    def c(Q): k = paint_(Q); x, y, z = Q; u, v = np.abs(x + .088) - .036, np.abs(z - 1.389) - .0155; f = y > .05; k[f & (u < 0) & (v < 0)] = SUNBLUE; k[f & (u < -.0035) & (v < -.0035)] = (.44, .43, .39); return k
    return c
class Tagged:
    def __init__(s, m): s.m, s.side = m, m.side
    def add(s, name, pq, colour, *a, **k): s.m.add(name, pq, nametag(colour) if name == 'coat' else colour, *a, **k)
K_ = ['coat', 'collar', 'legs', 'leggings', 'boots', 'belt', 'face', 'handR', 'handL']
WEAR['cn'] = {'rifle': K_ + ['cap', 'ammo', 'hat', 'bag', 'flask'], 'smg': K_ + ['helmet', 'chin', 'drum', 'sword', 'nades', 'strap'], 'mg': K_ + ['helmet', 'chin', 'skatka', 'bigpouch', 'flask'], 'sniper': K_ + ['cap', 'twigs', 'scarf', 'pouches', 'bag', 'flask']}
OVER.update({'hat', 'sword', 'nades'})
def sculpt47(side, only_=None):
    m = Man(side); want = lambda *n: only_ is None or any(x in only_ for x in n); rows = ROWS[side]
    if side == 'cn':
        if want('coat'): jacket(Tagged(m), T_CN, RS['cn'], .79, COTTON, PALE, pk=[(s * .088, 1.300, .108, .122) for s in (1, -1)] + [(s * .112, .895, .138, .145) for s in (1, -1)], fl=[(s * .088, 1.366, .116, .040) for s in (1, -1)] + [(s * .112, .972, .144, .044) for s in (1, -1)], bt=(1.460, 1.372, 1.284, 1.196, 1.108), bt2=((.088, 1.336), (-.088, 1.336)), metal=(.045, .052, .062), gather=1.1, big=1.05, loose=1.15, weave=600, dirt=(.170, .130, .085))
        if want('collar'): collar45(m, COTTON, .0790, .026, .010, .004, CRIMSON, weave=600)
        if want('legs'): legs(m, COTTON2, top=.95, boot=.375, baggy=1.05, weave=600)
        if want('leggings'): windings(m)
        if want('boots'): clothshoes(m)
        if want('belt'): straps(m, rows, 1.0, (.100, .052, .026))
        if want('helmet'): sunhelmet(m)
        if want('cap'): suncap(m)
        if want('ammo'): bandolier(m, rows)
        if want('hat'): strawhat(m)
        if want('sword'): bigsword(m)
        if want('nades'): sticks(m)
        if want('skatka'): skatka(As(m, {'skatka': 'skatka'}, lambda Q: tone(Q, (.150, .152, .145), .18)))
        if want('bigpouch'): webbelt(m, rows, KIT, .052, .078, .0180, .20, 'bigpouch')
        if want('drum'): tubes(m, rows, KIT)
        if want('pouches'): pouches_de(m, rows)
        if want('strap'): slung(m, rows, .93, 0, KIT, 1)
        if want('scarf'): scarf(m, (.150, .150, .120))
        if want('bag'): hipbag(m, -.200, (.190, .180, .135), (.024, .092, .085), .915, -.030)
        if want('flask'): hipbag(m, .194, (.080, .095, .110), (.034, .050, .078), .905, -.065, 'flask')
        if want('twigs'): leaves(m, 'twigs', ring_spots(1.752, .096, .116, -.014, 9, 13, 3, .62, .8), 'head', 17, cols=((.105, .130, .040), (.165, .160, .060), (.24, .20, .085), (.085, .110, .035)))
    if want('face'): face44(m)
    if want('handR', 'handL'): hands44(m)
    return m
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; side = A[0]; t0 = time.time()
    if A[1] == 'body':
        m = sculpt47(side, None if A[2] == 'all' else set(WEAR[side][A[2]]))
        for c in WEAR[side] if A[2] == 'all' else A[2:]: look(m, f'{side}_body_{c}', BODY, WEAR[side][c]); look(m, f'{side}_head_{c}', HEAD[:1], WEAR[side][c], (560, 620), 75)
    elif A[1] == 'bake': bake(sculpt47(side))
    print('took', round(time.time() - t0))
