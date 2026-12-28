"""British infantry in Holland in the spring of 1945 (uk44): battledress of rough brown wool, a short blouse with a waistband and wide trousers, canvas gaiters, the dish-shaped helmet under a net with strips of cloth; the sniper in a camouflaged smock with a face veil round his neck.
blender -b --factory-startup -P tools/blender/men49.py -- uk44 body|bake [class|all]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(__file__))
import men48; from men48 import *
SERGE = (.150, .114, .062); SERGEP = (.205, .162, .096); WEBG = (.196, .182, .098); VEIL = (.105, .110, .056); BLACKB = (.032, .026, .021)
men48.BLANCO = WEBG; men48.DISH = (.082, .092, .046)  # the same webbing and helmet as in the desert, but green
heads.kind('uk44', **heads.KIND['uk']); HAIR.update(uk44=heads.KIND['uk']['hair'])
T_BD = [(1.545, .063, .065, -.018), (1.50, .090, .080, -.018), (1.465, .142, .099, -.014), (1.42, .181, .119, -.010), (1.36, .196, .135, -.004), (1.27, .198, .144, .000), (1.17, .192, .142, .003), (1.08, .186, .139, .004), (1.025, .168, .128, .004), (.985, .166, .127, .003), (.93, .164, .124, .000)]
RS.update(uk44=[(0, .066), (.05, .072), (.15, .071), (.285, .067), (.40, .060), (.470, .0545), (.492, .0480), (.498, .0500), (.540, .0485), (.548, .0455)]); ROWS.update(uk44=T_BD)
def denison(Q):
    """Hand-painted smock: broad strokes of brown and green on sand-green."""
    x, y, z = Q; a = np.where(np.abs(x) > .24, z * .8 + np.abs(x) * .9, z); k = tone(Q, (.215, .205, .110), .10, low=.95, dirt=(.13, .10, .06)); br = noise(x * 34, y * 34, a * 34, 503) * .10; n1 = noise(x * 8.5 + a * 5.0, y * 8.5, a * 12 - x * 3.8, 505) + br; n2 = noise(x * 8.0 - a * 4.8, y * 8.0, a * 11 + x * 4.4, 507) + br; g = ss(.10, .15, n1)[:, None]; b = ss(.17, .22, n2)[:, None]; k = k * (1 - g) + np.array((.066, .092, .040), np.float32) * g; return k * (1 - b) + np.array((.096, .050, .026), np.float32) * b
def dressing(m):
    """Pocket for the map on the left thigh, sewn on, with a flap."""
    L_ = lambda P: turn_(P, (-.128, .092, .700), (3, 0, 30))
    def f(P): x, y, z = L_(P); return np.minimum(box((x, y, z), (0, .0, -.004), (.0560, .0135, .0760), .006), box((x, y, z), (0, .0024, .058), (.0585, .0150, .0220), .006))
    def c(Q): k = tone(Q, SERGE, .12, low=.75); x, y, z = L_(Q); e = np.exp(-((np.abs(x) - .0520) / .0018) ** 2) + np.exp(-((z - .0365) / .0018) ** 2) + np.exp(-((z + .0755) / .0018) ** 2); return k * (1 - .45 * np.clip(e, 0, 1))[:, None]
    m.add('mappocket', C.Clay((-.24, .0, .58), (-.02, .17, .80), .0028).shape(f, lambda Q: .0016 * ridge(Q[0] * 16, Q[1] * 16, Q[2] * 16, 509)), c, 130, 'cloth', 'legs', weave=460)
def strips(m): leaves(m, 'twigs', ring_spots(1.758, .108, .126, -.012, 15, 21, 4, .75, .10) + ring_spots(1.795, .072, .086, -.012, 9, 23, 4, .72, .5) + [((0, -.01, 1.822), (0, .1, 1), 3, .6)], 'head', 25, cols=((.082, .100, .040), (.150, .112, .058), (.060, .066, .030), (.112, .124, .056)), L=.062, W=.0130)
def rolled(m): haversack(As(m, {'sack': 'sack'}, lambda Q: (lambda k, r, s: np.where(r[:, None], tone(Q, (.120, .108, .056), .2), np.where(s[:, None], np.array(WEBG, np.float32) * 1.12, k)))(tone(Q, WEBG, .16, dirt=(.15, .12, .07)), np.hypot(Q[1] + .190, Q[2] - 1.415) < .0475, np.abs(np.abs(Q[0]) - .066) < .010)))
B9 = ['collar', 'legs', 'mappocket', 'leggings', 'boots', 'belt', 'face', 'handR', 'handL', 'pouches', 'yoke']; C9 = ['coat', 'boards'] + B9
WEAR['uk44'] = {'rifle': C9 + ['helmet', 'chin', 'twigs', 'sack', 'flask'], 'smg': C9 + ['helmet', 'chin', 'scarf', 'bag', 'flask'], 'mg': C9 + ['helmet', 'chin', 'twigs', 'satchel', 'bag'], 'sniper': ['camo'] + B9 + ['helmet', 'chin', 'twigs', 'scarf', 'bag', 'flask']}
OVER.update({'mappocket'})
def sculpt49(side, only_=None):
    m = Man(side); want = lambda *n: only_ is None or any(x in only_ for x in n); rows = ROWS[side]; d_ = (.13, .10, .06)
    if want('coat'): jacket(m, T_BD, RS[side], .950, SERGE, SERGEP, pk=[(s * .090, 1.292, .116, .132) for s in (1, -1)], fl=[(s * .090, 1.364, .124, .044) for s in (1, -1)], bt=(1.452, 1.376, 1.300, 1.224, 1.148), bt2=[(s * .090, 1.332) for s in (1, -1)], metal=(.085, .062, .034), gather=1.9, big=1.15, loose=.4, cuff=.492, weave=430, dirt=d_)
    if want('camo'): jacket(As(m, {'coat': 'camo'}, denison), SMOCK, [(0, .067), (.05, .073), (.15, .072), (.285, .067), (.40, .062), (.50, .056), (.520, .048), (.535, .052), (.552, .051)], .76, SERGE, SERGE, pk=[(s * .092, 1.290, .120, .130) for s in (1, -1)] + [(s * .112, .890, .150, .150) for s in (1, -1)], fl=[(s * .092, 1.362, .128, .044) for s in (1, -1)] + [(s * .112, .974, .156, .046) for s in (1, -1)], gather=1.25, big=1.25, loose=1.3, weave=620)
    if want('collar'): collar45(m, SERGE, .0805, .028, .019, .008, weave=430)
    if want('boards'): boards46(m, rows, SERGE, tuple(np.array(SERGE) * .72))
    if want('legs'): legs(m, SERGE, top=.95, boot=.235, baggy=1.12, weave=430)
    if want('mappocket'): dressing(m)
    if want('leggings'): anklets(m)
    if want('boots'): shoes(m, BLACKB, .112)
    if want('belt'): straps(m, rows, 1.0, WEBG)
    if want('helmet'): dish(m, men48.netpaint, True)
    if want('twigs'): strips(m)
    if want('pouches'): bren_pouches(m, rows)
    if want('yoke'): braces(m, rows)
    if want('sack'): rolled(m)
    if want('satchel'): satchel(As(m, {'satchel': 'satchel'}, lambda Q: tone(Q, WEBG, .15)))
    if want('scarf'): scarf(m, VEIL)
    if want('bag'): hipbag(m, -.206, WEBG, (.026, .095, .090), .915, -.030)
    if want('flask'): hipbag(m, .206, (.150, .126, .068), (.036, .060, .080), .905, -.070, 'flask')
    if want('face'): face44(m)
    if want('handR', 'handL'): hands44(m)
    return m
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; side = A[0]; t0 = time.time()
    if A[1] == 'body':
        m = sculpt49(side, None if A[2] == 'all' else set(WEAR[side][A[2]]))
        for c in WEAR[side] if A[2] == 'all' else A[2:]: look(m, f'{side}_body_{c}', BODY, WEAR[side][c]); look(m, f'{side}_head_{c}', HEAD[:1], WEAR[side][c], (560, 620), 75)
    elif A[1] == 'bake': bake(sculpt49(side))
    print('took', round(time.time() - t0))
