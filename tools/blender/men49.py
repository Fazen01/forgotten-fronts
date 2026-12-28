"""The German Army in Egypt, 1942 (de42): olive cotton faded by the sun, long trousers in laced canvas boots, sand-painted steel helmet or a cap with a long peak, dust goggles, web gear instead of black leather.
blender -b --factory-startup -P tools/blender/men49.py -- de42 body|bake [class|all]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(__file__))
import men, men44, men45, heads, men46, men48; from men48 import *
OLIV = (.232, .232, .128); OLIVF = (.375, .365, .222); HEMD = (.330, .318, .205); HEMDF = (.440, .420, .290); HOSE42 = (.262, .252, .146); GURT = (.190, .178, .092); BRAUN = (.105, .058, .030); LEINEN = (.235, .218, .118); OCKER = (.390, .285, .125); DUST = np.array((.330, .245, .140), np.float32)
heads.kind('de42', **{**heads.KIND['de'], 'skin': (.405, .232, .150)}); HAIR['de42'] = (.175, .118, .055)
T_42 = [(1.545, .0615, .0635, -.018), (1.50, .087, .078, -.018), (1.465, .139, .096, -.014), (1.42, .177, .116, -.010), (1.36, .191, .131, -.004), (1.27, .193, .139, .000), (1.17, .185, .136, .003), (1.08, .174, .129, .004), (1.025, .162, .122, .004), (.985, .175, .134, .003), (.90, .207, .160, .000), (.79, .222, .179, -.002)]
RS.update(de42=[(0, .064), (.05, .069), (.15, .067), (.285, .062), (.40, .055), (.455, .0510), (.530, .0495), (.542, .0475)]); ROWS.update(de42=T_42)
R_HEMD = [(0, .064), (.05, .069), (.13, .066), (.185, .0615), (.193, .0665), (.250, .0655), (.258, .0610)]
def dusty(fn, much=.9, up=.30):
    """More dust the closer to the ground."""
    def c(Q): k = fn(Q); d = np.clip(much * fbm(Q[0] * 20, Q[1] * 20, Q[2] * 20, 501) + .8 * ss(up, .02, Q[2]) - .34, 0, .66)[:, None]; return k * (1 - d) + DUST * d
    return c
class Tint:
    """Same part, its leather in another colour."""
    def __init__(s, m, f): s.m, s.f, s.side = m, np.array(f, np.float32), m.side
    def add(s, name, pq, colour, *a, **k): fn = colour if callable(colour) else (lambda Q: np.tile(np.array(colour, np.float32), (len(Q[0]), 1))); s.m.add(name, pq, lambda Q: np.where(fn(Q).max(1, keepdims=True) < .11, fn(Q) * s.f, fn(Q)), *a, **k)
def laced(m, h=.335):
    """High boots of canvas with leather feet and laces up the front."""
    def c(Q):
        x, y, z = Q; cvs = tone(Q, LEINEN, .16); lea = tone(Q, BRAUN, .22); a = np.abs(x) - .106; k = np.where(((z < .088) | ((z < .150) & (y < -.045)) | (np.abs(a) < .0055) & (y < -.02))[:, None], lea, cvs); fr = (y > .0) & (z > .105) & (z < h - .02); k[fr & (np.abs(a) < .017)] *= .62; lace = np.abs(((z / .019) % 1) - .5) < .17; k[fr & (np.abs(a) < .015) & lace] = (.075, .058, .036); eye_ = fr & (np.hypot(np.abs(a) - .0185, ((z / .019) % 1 - .5) * .019) < .0030); k[eye_] = (.10, .085, .05); k *= np.where(z < .014, .55, 1)[:, None]; return k
    boots44(As(m, {'boots': 'boots'}, dusty(c, .9, .20)), h, BRAUN)
def ochre(Q):
    """Sand paint brushed over the old grey-green; it has worn off at the edge."""
    k = tone(Q, OCKER, .17, low=1.76, dirt=(.25, .175, .095)); br = .5 + .5 * np.sin(Q[0] * 210 + 9 * noise(Q[0] * 9, Q[1] * 9, Q[2] * 9, 503)); k *= (1 - .10 * br)[:, None]; chip = ss(.40, .52, fbm(Q[0] * 44, Q[1] * 44, Q[2] * 44, 505) * .9 + .40 * ss(1.70, 1.665, Q[2]) + .22 * ss(1.80, 1.825, Q[2]))[:, None]; return k * (1 - chip) + np.array((.062, .072, .056), np.float32) * chip
def goggles42(m):
    """Dust goggles on the helmet, above the peak."""
    sh = lambda P: ell(P, (0, -.012, 1.7160), (.1140, .1385, .1080)); L_ = lambda P: turn_(sx(P), (.034, .1135, 1.768), (33, 0, -11))
    def f(P): x, y, z = L_(P); lens = np.maximum(np.sqrt((x / .0290) ** 2 + (z / .0205) ** 2) * .0225 - .0225, np.abs(y) - .0100); band_ = np.maximum(np.maximum(np.abs(sh(P) - .0032) - .0026, np.abs(P[2] - 1.764 + .06 * (P[1] - .1)) - .0095), P[1] - .106); nose = cap(P, (-.010, .1215, 1.763), (.010, .1215, 1.763), .0048, .0048); return np.minimum(np.minimum(lens, band_), nose)
    def c(Q): k = tone(Q, (.075, .055, .036), .2); x, y, z = L_(Q); g = (np.sqrt((x / .0290) ** 2 + (z / .0205) ** 2) < .80) & (y > .006); k[g] = (.150, .092, .030); b = (Q[1] < .100); k[b] = tone(Q, (.105, .098, .070), .1)[b]; return k
    m.add('goggles', C.Clay((-.135, -.17, 1.715), (.135, .155, 1.82), .0023).shape(f), c, 300, 'leather', 'head', r=.35, bump=.2)
G9 = ['belt', 'face', 'handR', 'handL']; L9 = ['legs', 'boots'] + G9; K9 = ['shorts', 'knees', 'socks', 'shoes'] + G9; T9 = ['coat', 'collar', 'boards']
WEAR['de42'] = {'rifle': T9 + L9 + ['helmet', 'chin', 'pouches', 'yoke', 'can', 'bag', 'flask'], 'smg': T9 + L9 + ['helmet', 'chin', 'goggles', 'drum', 'yoke', 'can', 'flask'], 'mg': ['camo', 'collar', 'boards', 'arms'] + L9 + ['helmet', 'chin', 'ammo', 'scarf', 'can', 'satchel'], 'sniper': T9 + K9 + ['cap', 'scarf', 'pouches', 'bag', 'flask'], 'at': ['camo', 'collar', 'boards', 'arms'] + K9 + ['cap', 'pouches', 'yoke', 'satchel', 'strap', 'flask']}
OVER.update({'shorts', 'shoes'})
def sculpt49(side, only_=None):
    m = Man(side); want = lambda *n: only_ is None or any(x in only_ for x in n); rows = ROWS[side]; dirt = (.29, .215, .122)
    pk = [(s * .088, 1.295, .112, .128) for s in (1, -1)] + [(s * .112, .895, .142, .150) for s in (1, -1)]; fl = [(s * .088, 1.364, .120, .042) for s in (1, -1)] + [(s * .112, .976, .150, .046) for s in (1, -1)]
    if want('coat'): jacket(m, T_42, RS[side], .79, OLIV, OLIVF, pk=pk, fl=fl, bt=(1.440, 1.345, 1.250, 1.155, 1.060), bt2=[(s * .088, 1.334) for s in (1, -1)] + [(s * .112, .944) for s in (1, -1)], metal=(.15, .135, .085), cuff=.460, gather=1.15, big=1.1, loose=1.0, weave=600, dirt=dirt)
    if want('camo'): jacket(As(m, {'coat': 'camo'}), T_UK, R_HEMD, .935, HEMD, HEMDF, pk=[(s * .088, 1.300, .108, .122) for s in (1, -1)], fl=[(s * .088, 1.366, .116, .042) for s in (1, -1)], bt=(1.452, 1.372, 1.292, 1.212, 1.132), bt2=[(s * .088, 1.334) for s in (1, -1)], metal=(.17, .15, .09), gather=1.2, big=1.1, loose=.5, weave=640, dirt=dirt)
    if want('arms'): forearms(m)
    if want('collar'): collar45(m, OLIV, .0800, .028, .022, .013, weave=600)
    if want('boards'): boards46(m, rows, (.150, .152, .090))
    if want('legs'): legs(As(m, {'legs': 'legs'}, dusty(lambda Q: tone(Q, HOSE42, .14, low=.72, dirt=dirt), .8, .55)), HOSE42, top=.95, boot=.335, baggy=1.18, weave=520)
    if want('shorts'): shorts(As(m, {'legs': 'shorts'}), HOSE42)
    if want('knees'): knees(m)
    if want('socks'): hose(As(m, {'socks': 'socks'}, dusty(lambda Q: (lambda k: k * (1 - .5 * np.exp(-((Q[2] - .338) / .0026) ** 2))[:, None])(tone(Q, (.190, .186, .118), .12)), .8, .25)))
    if want('boots'): laced(m)
    if want('shoes'): dustyshoes(As(m, {'boots': 'shoes'}), BRAUN, .135)
    if want('belt'): straps(m, rows, 1.0, GURT)
    if want('helmet'): stahlhelm(Tint(m, (2.2, 1.35, .8)), ochre)
    if want('goggles'): goggles42(m)
    if want('cap'): softcap(m, 'cap', [(1.822, .062, .080, -.014), (1.810, .082, .102, -.014), (1.772, .0905, .1120, -.015), (1.704, .0915, .1130, -.015)], (.285, .275, .165), (.075, .082, -18, 1.716), weave=560)
    if want('pouches'): pouches_de(Tint(m, (4.0, 2.2, 1.2)), rows)
    if want('yoke'): yoke(m, rows, GURT)
    if want('drum'): tubes(m, rows, (.215, .198, .108))
    if want('ammo'): cartridges(m, rows)
    if want('scarf'): scarf(m, (.300, .262, .170))
    if want('can'): can(m, col=(.330, .245, .115))
    if want('bag'): hipbag(m, .205, (.225, .208, .118), (.024, .092, .085), .915, -.030, 'bag')
    if want('satchel'): satchel(As(m, {'satchel': 'satchel'}, lambda Q: tone(Q, (.215, .198, .110), .15)))
    if want('strap'): slung(m, rows, .93, 0, (.215, .198, .110))
    if want('flask'): bottle(m, -.165, (.155, .098, .048))
    if want('face'): face44(m)
    if want('handR', 'handL'): hands44(As(m, {'handR': 'handR', 'handL': 'handL'}, lambda Q: bare(Q, -.05)))
    return m
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; side = A[0]; t0 = time.time()
    if A[1] == 'body':
        m = sculpt49(side, None if A[2] == 'all' else set(WEAR[side][A[2]]))
        for c in WEAR[side] if A[2] == 'all' else A[2:]: look(m, f'{side}_body_{c}', BODY, WEAR[side][c]); look(m, f'{side}_head_{c}', HEAD[:1], WEAR[side][c], (560, 620), 75)
    elif A[1] == 'bake': bake(sculpt49(side))
    print('took', round(time.time() - t0))
