"""Finnish and Soviet soldiers: sculpted in clay, painted, then baked onto light models with joints.
Space: X right, Y forward (the way he looks), Z up, feet at 0. In the game Y becomes -Z.
blender -b --factory-startup -P tools/blender/men.py -- fi|su [shape] [part ...]"""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(__file__))
from gunkit import *
import clay as C
from clay import ss, noise, fbm, ridge, smin, smax, cap, ell, box, loft, rot as turn_
import hands as H
MEN = os.path.join(ROOT, 'public', 'assets', 'men'); PV = os.path.join(os.environ.get('TEMP', '/tmp'), 'fh', 'men'); os.makedirs(MEN, exist_ok=True); os.makedirs(PV, exist_ok=True)
# ------------------------------------------------------------------ joints
SH = np.array((.162, -.012, 1.424)); AD = np.array((.70, .10, -.707)); AD = AD / np.linalg.norm(AD); UP, LO = .285, .255; EL = SH + AD * UP; WR = EL + AD * LO
HIP = (.092, 0, .93); KN = (.100, .012, .505); AN = (.104, -.022, .095); TOE = (.112, .125, .03)
JOINTS = {'hips': (0, 0, .96), 'spine': (0, 0, 1.08), 'chest': (0, -.005, 1.25), 'head': (0, -.02, 1.545), 'uarmR': tuple(SH), 'farmR': tuple(EL), 'handR': tuple(WR), 'uarmL': (-SH[0], *SH[1:]), 'farmL': (-EL[0], *EL[1:]), 'handL': (-WR[0], *WR[1:]), 'thighR': HIP, 'shinR': KN, 'footR': AN, 'thighL': (-HIP[0], *HIP[1:]), 'shinL': (-KN[0], *KN[1:]), 'footL': (-AN[0], *AN[1:]), 'gun': (0, 0, 0)}
NAMES = list(JOINTS)
sx = lambda P: (np.abs(P[0]), P[1], P[2])  # both sides alike
theta = lambda x, y: np.arctan2(x, y)
# ------------------------------------------------------------------ colours (linear)
WHITE = (.60, .615, .64); COAT = (.122, .101, .073); KHAKI = (.135, .118, .062); GREY = (.115, .117, .122); FELT = (.135, .118, .098); LEATHER = (.105, .050, .022); BLACK = (.020, .017, .015); CANVAS = (.165, .140, .080); STEEL_SU = (.060, .066, .036); FUR_FI = (.17, .165, .16); FUR_SU = (.12, .092, .062); RED = (.36, .018, .016)
class Man:
    def __init__(s, side): s.side = side; s.hi = {}; s.goal = {}; s.kind = {}; reset()
    def add(s, name, pq, colour, goal, kind='cloth', skin='body', r=.93, weave=560, fuzz=0.0, weight=1.0, bump=.5):
        """A sculpted part. colour: one colour, or a function of the points. goal: triangles in the light model."""
        p, q = pq; me = bpy.data.meshes.new(name); me.from_pydata(p.tolist(), [], q.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); c = colour([p[:, 0], p[:, 1], p[:, 2]]) if callable(colour) else np.tile(np.array(colour, np.float32), (len(p), 1)); a = np.ones((len(p), 4), np.float32); a[:, :3] = c; at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', a.ravel()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); s.hi[name] = o; s.goal[name] = goal; s.kind[name] = dict(kind=kind, skin=skin, r=r, weave=weave, fuzz=fuzz, weight=weight, bump=bump); me.materials.append(s.paint(name)); print('  clay', name, len(p)); return o
    def paint(s, name):
        """Material: colour from the clay plus weave, wear and shade in the folds."""
        k = s.kind[name]; m = bpy.data.materials.new('man_' + name); b = NB(m); g = b.n('NewGeometry'); P = g.outputs['Position']; col = b.n('VertexColor', {'layer_name': 'Col'}).outputs[0]; ao = b.n('AmbientOcclusion', {'samples': 12, 'only_local': True}, Distance=.045).outputs[1]; ao2 = b.n('AmbientOcclusion', {'samples': 8}, Distance=.09).outputs[1]; n1 = b.noise(P, 38, 4); n2 = b.noise(P, 300, 3); n3 = b.noise(P, 9, 3); xyz = b.n('SeparateXYZ', None, Vector=P).outputs; metal = 0.0; rough = k['r']; occ = b.m('MULTIPLY', b.step(ao, 0, .95), b.step(ao2, -.4, .9))
        if k['kind'] == 'cloth':
            f = 6.28 * k['weave']; w = b.m('MULTIPLY', b.m('SINE', b.m('MULTIPLY', b.m('ADD', xyz[0], b.m('MULTIPLY', xyz[1], .7)), f)), b.m('SINE', b.m('MULTIPLY', xyz[2], f))); H_ = b.m('ADD', b.m('MULTIPLY', w, .13), b.m('MULTIPLY', n2, .60)); t = b.m('ADD', b.m('ADD', b.m('MULTIPLY', n1, .35), b.m('MULTIPLY', n2, .25)), b.m('MULTIPLY', n3, .4)); col = b.mix(1.0, col, b.mix(t, (.72, .72, .73), (1.22, 1.21, 1.2)), 'MULTIPLY')
        elif k['kind'] == 'fur':
            h = b.noise(P, 260, 4, .7, scale=(1, 1, .28), dist=1.2); H_ = b.m('MULTIPLY', h, 1.6); col = b.mix(1.0, col, b.mix(b.step(h, .32, .68), (.38, .37, .36), (1.55, 1.55, 1.55)), 'MULTIPLY')
        elif k['kind'] == 'knit':
            rib = b.m('ABSOLUTE', b.m('SINE', b.m('MULTIPLY', b.m('ARCTAN2', xyz[0], xyz[1]), 84))); row = b.m('ABSOLUTE', b.m('SINE', b.m('MULTIPLY', xyz[2], 1500))); H_ = b.m('ADD', b.m('MULTIPLY', b.m('MULTIPLY', rib, row), .9), b.m('MULTIPLY', n2, .4)); col = b.mix(1.0, col, b.mix(b.m('MULTIPLY', rib, row), (.72, .72, .72), (1.2, 1.2, 1.2)), 'MULTIPLY')
        elif k['kind'] == 'leather':
            H_ = b.m('ADD', b.m('MULTIPLY', n1, .5), b.m('MULTIPLY', b.step(b.n('TexVoronoi', {'feature': 'DISTANCE_TO_EDGE'}, Vector=P, Scale=360).outputs[0], 0, .12), .35)); col = b.mix(1.0, col, b.mix(n1, (.6, .6, .6), (1.5, 1.45, 1.4)), 'MULTIPLY'); rough = b.m('ADD', k['r'], b.m('MULTIPLY', b.m('SUBTRACT', n1, .5), .4))
        elif k['kind'] == 'skin':
            pore = b.noise(P, 900, 2); H_ = b.m('ADD', b.m('MULTIPLY', pore, .35), b.m('MULTIPLY', n2, .25)); col = b.mix(1.0, col, b.mix(b.m('ADD', b.m('MULTIPLY', n2, .5), b.m('MULTIPLY', n1, .5)), (.86, .82, .80), (1.13, 1.15, 1.16)), 'MULTIPLY'); rough = b.m('ADD', k['r'], b.m('MULTIPLY', b.m('SUBTRACT', pore, .5), .3))
        else:
            chip = b.step(b.m('ADD', b.m('MULTIPLY', n1, .6), b.m('MULTIPLY', n2, .5)), .66, .72); H_ = b.m('MULTIPLY', n2, .5); col = b.mix(1.0, col, b.mix(n3, (.75, .75, .75), (1.2, 1.2, 1.2)), 'MULTIPLY'); col = b.mix(b.m('MULTIPLY', chip, .55), col, (.10, .085, .07)); rough = b.m('ADD', k['r'], b.m('MULTIPLY', b.m('SUBTRACT', n1, .5), .25))
        if k['kind'] != 'skin': dirt = b.m('MULTIPLY', b.m('SUBTRACT', 1.0, b.step(ao, .35, .9)), b.step(n1, .35, .6)); col = b.mix(b.m('MULTIPLY', dirt, .35), col, (.045, .036, .028))
        col = b.mix(1.0, col, b.n('CombineColor', None, i0=(q := b.m('ADD', .42, b.m('MULTIPLY', occ, .58))), i1=q, i2=q), 'MULTIPLY'); nrm = b.n('Bump', None, Strength=k['bump'], Distance=.0011, Height=H_); em = b.n('Emission'); b.n('OutputMaterial', None, Surface=em); orm = b.n('CombineColor', None, i0=occ, i1=b.m('MAXIMUM', b.m('MINIMUM', rough, 1.0), .2), i2=metal); lk = b.t.links
        def use(what):
            if what in ('normal', 'preview'):
                p = b.t.nodes.get('pp') or b.n('BsdfPrincipled', {'name': 'pp'}); lk.new(nrm.outputs[0], p.inputs['Normal']); b.set(p, 'Base Color', col); b.set(p, 'Roughness', rough); lk.new(p.outputs[0], b.t.nodes['Output Material' if 'Output Material' in b.t.nodes else 'Material Output'].inputs[0])
            else: lk.new(col if what == 'color' else orm.outputs[0], em.inputs[0]); lk.new(em.outputs[0], b.t.nodes['Material Output'].inputs[0])
        k['use'] = use; use('preview'); return m
# ------------------------------------------------------------------ clothes
def along(P):
    """Distance along the arm from the shoulder, and away from its middle line."""
    x, y, z = P[0] - SH[0], P[1] - SH[1], P[2] - SH[2]; u = x * AD[0] + y * AD[1] + z * AD[2]; e = (x - u * AD[0], y - u * AD[1], z - u * AD[2]); return u, np.sqrt(e[0] ** 2 + e[1] ** 2 + e[2] ** 2), e
def arms(P, rs):
    """Sleeve: radius at given distances from the shoulder."""
    u, r, e = along(sx(P)); R = np.interp(u, [a for a, _ in rs], [b for _, b in rs]).astype(np.float32); r = np.where(u < 0, np.sqrt(r * r + u * u), r); return smax(r - R, u - rs[-1][0], .012)
SMOCK = [(1.545, .062, .064, -.018), (1.50, .092, .080, -.018), (1.465, .142, .098, -.014), (1.42, .180, .118, -.010), (1.36, .194, .133, -.004), (1.27, .196, .142, .000), (1.17, .188, .140, .003), (1.08, .180, .134, .004), (1.025, .168, .126, .004), (.985, .176, .134, .003), (.90, .206, .160, .000), (.80, .222, .176, -.002), (.715, .236, .188, -.004)]
GREAT = [(1.545, .064, .066, -.018), (1.50, .095, .082, -.018), (1.465, .146, .100, -.014), (1.42, .184, .120, -.010), (1.36, .197, .135, -.004), (1.27, .198, .144, .000), (1.17, .188, .140, .003), (1.08, .178, .133, .004), (1.025, .168, .127, .004), (.985, .175, .134, .003), (.90, .200, .158, .000), (.78, .216, .176, -.003), (.62, .232, .194, -.008), (.50, .246, .206, -.012)]
def torso(P, rows, hem): return loft(P, [(hem - .05, *rows[-1][1:])] + rows)
def hollow(hem, up=.15, t=.011):
    """Open the skirt from below, and cut it off at the hem."""
    return lambda P, d: smax(np.maximum(d, np.where((P[2] < hem + up) & (np.abs(P[0]) < .33), -(d + t), -1).astype(np.float32)), hem - P[2] + .004 * noise(P[0] * 14, P[1] * 14, 0 * P[2], 3), .008)
def coat_fi(m):
    g = C.Clay((-.68, -.26, .69), (.68, .26, 1.57), .0042); rs = [(0, .066), (.05, .072), (.15, .072), (.285, .068), (.40, .063), (.50, .056), (.515, .048), (.522, .047), (.532, .053), (.552, .052)]
    def f(P): d = smin(torso(P, SMOCK, .715), arms(P, rs), .055); return d
    def fold(Q):
        x, y, z = Q; t = theta(x, y); u, r, e = along(sx(Q)); arm = ss(.02, .10, u) * ss(.155, .20, np.abs(x)) * (z > .95) * ss(.12, .10, r); body = 1 - arm; w = fbm(x * 7, y * 7, z * 7, 2, 2)
        belt = .0085 * np.exp(-((z - 1.02) / .075) ** 2) * (1 - np.exp(-((z - 1.02) / .030) ** 4)) * np.sin(t * 19 + 4 * w); skirt = .012 * ss(1.0, .75, z) * np.sin(t * 8 + 3.2 * noise(x * 4, y * 4, z * 2, 7)); big = .0085 * ridge(x * 7 + z * 3, y * 7, z * 9 + np.abs(x) * 7, 1); fine = .0030 * ridge(x * 19, y * 19, z * 26, 4); blouse = .010 * np.exp(-((z - 1.09) / .045) ** 2)
        a = np.arctan2(e[1], e[2]); ring = ridge(np.cos(a) * 1.3 + 9, np.sin(a) * 1.3, u * 25 + .8 * np.sin(a), 9); near = .35 + 1.0 * np.exp(-((u - .285) / .085) ** 2) + .9 * np.exp(-((u - .47) / .045) ** 2); sleeve = .0088 * ring * near + .0028 * ridge(x * 21, y * 21, z * 21, 5); cuff = .0026 * np.sin(a * 13) * np.exp(-((u - .50) / .02) ** 2)
        neck = ss(1.53, 1.46, z); front = -.004 * np.exp(-(x / .0035) ** 2) * (y > 0) * (z > 1.18) * (z < 1.5); return (body * (belt + (skirt + big + fine) * neck * (1 - np.exp(-((z - 1.02) / .035) ** 2)) + blouse) + arm * (sleeve + cuff) + front * body)
    m.add('coat', g.shape(f, fold, hollow(.715)), lambda Q: tone(Q, WHITE, .10, low=.985), 2900, skin='coat', weave=520)
def tone(Q, c, k=.12, low=None, dirt=(.20, .17, .13)):
    """Uneven colour, a little dirtier further down."""
    x, y, z = Q; n = fbm(x * 5, y * 5, z * 5, 11); q = np.array(c, np.float32)[None] * (1 + k * n)[:, None]; g = np.clip(fbm(x * 11, y * 11, z * 9, 15) * .9 + (.25 if low else -.2) * ss(low or 1.0, (low or 1.0) - .5, z), 0, 1)[:, None] * .28; return q * (1 - g) + np.array(dirt, np.float32)[None] * np.array([min(1, max(c) * 1.8)]) * g
def coat_su(m):
    g = C.Clay((-.68, -.27, .47), (.68, .26, 1.57), .0045); rs = [(0, .068), (.05, .074), (.15, .073), (.285, .068), (.42, .063), (.436, .063), (.440, .069), (.53, .070), (.548, .067)]
    def f(P): return smin(torso(P, GREAT, .50), arms(P, rs), .05)
    def fold(Q):
        x, y, z = Q; t = theta(x, y); u, r, e = along(sx(Q)); arm = ss(.02, .10, u) * ss(.155, .20, np.abs(x)) * (z > .95) * ss(.12, .10, r); body = 1 - arm; w = fbm(x * 6, y * 6, z * 6, 22, 2); belt = .006 * np.exp(-((z - 1.0) / .07) ** 2) * (1 - np.exp(-((z - 1.02) / .030) ** 4)) * np.sin(t * 13 + 3 * w); skirt = .014 * ss(1.0, .55, z) * np.sin(t * 7 + 2.6 * noise(x * 3, y * 3, z * 1.6, 27)); big = .0072 * ridge(x * 6 + z * 2, y * 6, z * 8 + np.abs(x) * 5, 21); a = np.arctan2(e[1], e[2])
        ring = ridge(np.cos(a) * 1.2 + 9, np.sin(a) * 1.2, u * 20 + .7 * np.sin(a), 29); near = .30 + 1.0 * np.exp(-((u - .285) / .08) ** 2); sleeve = .0082 * ring * near * ss(.44, .42, u); lap = .005 * ss(.001, -.004, x - .058 + .10 * np.clip(1.40 - z, -.1, 0)) * (y > .02) * (z < 1.47) * ss(-.03, 0, x + .02); slit = -.010 * np.exp(-(x / .005) ** 2) * (y < 0) * ss(.80, .74, z); neck = ss(1.53, 1.46, z)
        return body * (belt + (skirt + big) * neck * (1 - np.exp(-((z - 1.02) / .035) ** 2)) + lap + slit) + arm * sleeve
    m.add('coat', g.shape(f, fold, hollow(.50)), lambda Q: tone(Q, COAT, .13, low=.8, dirt=(.10, .08, .055)), 3000, skin='coat', weave=430, bump=.6)
    # collar with its coloured tabs, and the buttons
    def col(P):
        q = turn_(P, (0, -.012, 1.505), (-14, 0, 0)); e = np.sqrt((q[0] / 1.0) ** 2 + (q[1] / .93) ** 2); R = .088 - .30 * q[2]; d = np.maximum(np.abs(e - R) - .0065, np.abs(q[2]) - .034); return smax(d, .012 - np.where(q[1] > 0, np.abs(q[0]), 1.0), .006)
    def cc(Q):
        c = np.tile(np.array(COAT, np.float32), (len(Q[0]), 1)) * .92; q = turn_(Q, (0, -.012, 1.505), (-14, 0, 0)); tab = (q[1] > .03) & (np.abs(q[0]) > .024) & (np.abs(q[0]) < .066) & (np.abs(q[2]) < .015); edge = tab & ((np.abs(q[2]) > .0115) | (np.abs(q[0]) < .0275) | (np.abs(q[0]) > .0625)); c[tab] = (.30, .022, .055); c[edge] = (.015, .014, .014); return c
    m.add('collar', C.Clay((-.14, -.14, 1.44), (.14, .13, 1.58), .0026).shape(col), cc, 300, skin='collar', weave=430)
def straps(m, rows, hem, colour=LEATHER):
    """Belt, and everything that hangs on it."""
    band = lambda P, z, h, out=.010, t=.0035: np.maximum(np.abs(loft(P, rows) - out) - t, np.abs(P[2] - z) - h); g = C.Clay((-.24, -.20, .96), (.24, .22, 1.09), .003); m.add('belt', g.shape(lambda P: smin(band(P, 1.022, .021), np.minimum(box(P, (0, .141, 1.022), (.030, .0045, .027), .003), 1), .002)), lambda Q: np.where(((np.abs(Q[0]) < .031) & (Q[1] > .135))[:, None], np.array((.16, .145, .115), np.float32), np.array(colour, np.float32)), 330, 'leather', 'body', r=.55)
def slung(m, rows, z0, bag, colour, side=-1):
    """Bag on the hip with a strap over the other shoulder."""
    n = np.array((side * .80, .0, .60)); n /= np.linalg.norm(n); c = np.array((side * .19, 0, z0 + .10)); g = C.Clay((-.30, -.20, .78), (.30, .20, 1.56), .004)
    def f(P): k = (P[0] - c[0]) * n[2] - (P[2] - c[2]) * n[0]; pl = (P[0] - 0) * n[0] * 1.0 + (P[2] - 1.24) * n[2]; d = np.maximum(np.abs(smin(loft(P, rows), arms(P, [(0, .075), (.2, .073)]), .05) - .008) - .0045, np.abs(pl) - .019); return np.maximum(d, .98 - P[2])
    m.add('strap', g.shape(f), colour, 440, 'cloth', 'body', weave=700)
# ------------------------------------------------------------------ legs and boots
def legs(m, colour, top=1.0, boot=.36, baggy=1.0, weave=520):
    """Loose trousers, tucked into the boots."""
    g = C.Clay((-.27, -.19, boot - .05), (.27, .19, top + .01), .0042); rs = [(boot - .03, .056), (boot, .066), (boot + .05, .086 * baggy), (.50, .083 * baggy), (.60, .090), (.75, .104), (.88, .112)]
    def f(P):
        x, y, z = sx(P); cx = np.interp(z, (.1, .505, .93), (.104, .100, .096)).astype(np.float32); cy = np.interp(z, (.1, .505, .93), (-.022, .010, -.004)).astype(np.float32); R = np.interp(z, [a for a, _ in rs], [b for _, b in rs]).astype(np.float32); d = np.sqrt((x - cx) ** 2 + ((y - cy) / 1.06) ** 2) - R; d = np.maximum(d, boot - .03 - z); d = np.maximum(smin(np.maximum(d, z - .95), loft(P, [(top, .15, .11, 0), (.93, .175, .130, -.004), (.84, .160, .125, -.006), (.80, .09, .09, 0)]), .05), z - top); return smax(d, .0095 - np.abs(P[0]) - np.maximum(0, z - .775) * .9, .012)  # the legs never grow together, or a web of cloth stretches between them when he walks
    def fold(Q):
        x, y, z = Q; a = np.arctan2(np.abs(x) - .1, y); ring = ridge(np.cos(a) * 1.1 + 4 * np.sign(x), np.sin(a) * 1.1, z * 17 + .8 * np.sin(a), 41); near = .35 + 1.1 * np.exp(-((z - .505) / .08) ** 2) + 1.1 * np.exp(-((z - boot - .05) / .05) ** 2); calm = 1 - (1 - ss(.004, .032, np.abs(x))) * ss(.84, .78, z); return (.0082 * ring * near + .0050 * ridge(x * 8, y * 8, z * 9, 43)) * calm
    m.add('legs', g.shape(f, fold), lambda Q: tone(Q, colour, .12, low=.75), 1150, skin='legs', weave=weave)
def foot(P, h, ankle, calf, toe, sole=.022):
    """Boot shape: shaft, instep, round toe."""
    x, y, z = sx(P); X = (x - .108, y, z); d = cap(X, (0, -.025, .10), (-.006, -.004, h), ankle, calf, 1.0); d = smin(d, cap(X, (0, -.045, .045), (0, .04, .062), .044, .046), .03); d = smin(d, cap(X, (0, .03, .050), (.004, .125, toe + .006), .046, .037), .03); return np.maximum(smax(d, .004 - z, .010), z - h)
def boots_fi(m):
    g = C.Clay((-.20, -.13, 0), (.20, .22, .40), .0032)
    def f(P): d = foot(P, .37, .050, .064, .036); x, y, z = sx(P); beak = cap((x - .112, y, z), (0, .14, .044), (0, .178, .082), .024, .010); d = smin(d, beak, .025); sole = np.maximum(foot(P, .37, .050, .064, .036) - .005, z - .020); return np.minimum(d, sole)
    fold = lambda Q: .0045 * ridge(np.arctan2(np.abs(Q[0]) - .108, Q[1]) * 1.2, 0 * Q[0], Q[2] * 26, 51) * ss(.36, .28, Q[2]) * ss(.06, .11, Q[2]) + .0020 * np.sin(Q[2] * 330) * ss(.29, .30, Q[2]) * ss(.345, .335, Q[2])
    def c(Q): k = np.tile(np.array((.055, .032, .020), np.float32), (len(Q[0]), 1)); wrap = (Q[2] > .295) & (Q[2] < .34); k[wrap] = (.21, .20, .19); snow = np.clip(1.1 * fbm(Q[0] * 26, Q[1] * 26, Q[2] * 26, 53) + 1.2 * ss(.17, .02, Q[2]) - .5, 0, .9)[:, None]; return k * (1 - snow) + np.array((.62, .65, .70), np.float32) * snow
    m.add('boots', g.shape(f, fold), c, 760, 'leather', 'legs', r=.62)
def boots_su(m):
    g = C.Clay((-.20, -.13, 0), (.20, .20, .47), .0034)
    def f(P): d = foot(P, .445, .060, .072, .040); return d
    fold = lambda Q: .0050 * ridge(np.arctan2(np.abs(Q[0]) - .108, Q[1]) * 1.1, 0 * Q[0], Q[2] * 16, 55) * ss(.42, .34, Q[2]) * ss(.05, .11, Q[2])
    def c(Q): k = tone(Q, FELT, .22); g_ = Q[2] < .034; k[g_] = (.030, .024, .020); snow = np.clip(1.1 * fbm(Q[0] * 24, Q[1] * 24, Q[2] * 24, 57) + 1.2 * ss(.20, .02, Q[2]) - .55, 0, .9)[:, None]; return k * (1 - snow) + np.array((.62, .65, .70), np.float32) * snow
    m.add('boots', g.shape(f, fold), c, 640, 'cloth', 'legs', weave=300, bump=.8)
# ------------------------------------------------------------------ face
import heads; NECK = heads.NECK
import heads
def face_field(P): return heads.field(P, WHO[0])
def face_colour(Q): return heads.colour(Q, WHO[0])
WHO = ['fi']  # whose face is being made
def face(m, goal=1450): WHO[0] = m.side; g = C.Clay((-.09, -.125, 1.47), (.09, .128, 1.80), .0011); m.add('face', g.shape(face_field), face_colour, goal, 'skin', 'head', r=.55, weight=2.6, bump=.35)
# ------------------------------------------------------------------ hats and hoods
def opening(P, w, zt, zb, soft=2.4): x, y, z = P; c, h = (zt + zb) / 2, (zt - zb) / 2; return ((np.abs(x) / w) ** soft + (np.abs(z - c) / h) ** soft) ** (1 / soft) - 1  # below 0 inside, seen from the front
def hood(m, mask=False):
    """White hood pulled over a fur cap, tied round the face."""
    g = C.Clay((-.19, -.19, 1.43), (.19, .15, 1.84), .0030); op = lambda P: opening(P, .062, 1.738, 1.560) * .062
    def f(P): d = smin(ell(P, (0, -.022, 1.703), (.106, .124, .122)), ell(P, (0, -.085, 1.735), (.055, .062, .055)), .06); return smin(d, loft(P, [(1.62, .090, .100, -.012), (1.56, .096, .100, -.012), (1.51, .122, .102, -.012), (1.47, .150, .108, -.014), (1.445, .162, .112, -.014)]), .05)
    def fold(Q): x, y, z = Q; o = op(Q); a = np.arctan2(x, z - 1.65); return .0062 * ridge(x * 11, y * 11, z * 13 + y * 5, 71) + .0024 * ridge(x * 27, y * 27, z * 27, 72) + .0040 * np.sin(a * 17 + 2 * noise(x * 9, y * 9, z * 9, 73)) * np.exp(-(o / .014) ** 2) * (y > 0) + .006 * ridge(x * 6, y * 6, z * 16, 74) * ss(1.60, 1.53, z)
    def post(P, d): shell = np.maximum(d, -(d + .0065)); o = np.where(P[1] > -.01, op(P), 1).astype(np.float32); shell = smax(shell, -o, .006); hem = np.sqrt(np.minimum(np.abs(o - .003), 9) ** 2 + (d + .002) ** 2) - .0058; shell = np.where(P[1] > .0, smin(shell, hem.astype(np.float32), .006), shell); return np.maximum(shell, 1.447 - P[2])
    m.add('hood', g.shape(f, fold, post), lambda Q: tone(Q, WHITE, .10), 1900, skin='collar', weave=520, weight=1.3)
    def cap_(P): d = ell(P, (0, -.016, 1.712), (.0935, .1120, .0880)); d = smax(np.maximum(d, -(d + .016)), 1.700 - P[2] - .10 * np.clip(-P[1], 0, 1), .006); return np.maximum(d, -.03 - P[1])
    m.add('furcap', C.Clay((-.11, -.05, 1.69), (.11, .12, 1.81), .0026).shape(cap_, lambda Q: .0045 * fbm(Q[0] * 60, Q[1] * 60, Q[2] * 45, 75)), FUR_FI, 260, 'fur', 'head', weight=1.3, bump=1.0)
    if mask: cloth_mask(m)
def cloth_mask(m):
    def f(P): return smin(face_field(P) - .007, ell(P, (0, .062, 1.612), (.045, .050, .050)), .02)
    def post(P, d): return np.maximum(np.maximum(d, -(d + .006)), np.maximum(np.maximum(P[2] - 1.656 - .10 * np.clip(P[1] - .06, 0, 1), 1.53 - P[2]), -P[1]))
    m.add('mask', C.Clay((-.095, -.01, 1.52), (.095, .14, 1.68), .0022).shape(f, lambda Q: .0022 * ridge(Q[0] * 16, Q[1] * 16, Q[2] * 30, 77), post), lambda Q: tone(Q, WHITE, .1), 300, skin='head', weave=600, weight=1.4)
def collar_roll(m, colour=WHITE):
    """The hood when it is down: a thick roll behind the neck."""
    def f(P): x, y, z = P; q = np.sqrt((x / 1.05) ** 2 + (y + .022) ** 2); R = .088; z0 = 1.500 - .16 * (y + .02) + .02 * ss(0, -.1, y); r = .026 + .016 * ss(.02, -.10, y); return np.sqrt((q - R) ** 2 + ((z - z0) / 1.15) ** 2) - r
    m.add('roll', C.Clay((-.16, -.18, 1.42), (.16, .12, 1.60), .0034).shape(f, lambda Q: .0070 * ridge(np.arctan2(Q[0], Q[1]) * 2.2, Q[2] * 16, Q[1] * 4, 81)), lambda Q: tone(Q, colour, .1), 620, skin='collar')
def balaclava(m, colour):
    op = lambda P: opening(P, .054, 1.712, 1.590, 2.2) * .054
    def f(P): return smin(ell(P, (0, -.017, 1.700), (.0855, .1060, .0940)), loft(P, [(1.62, .078, .092, -.004), (1.57, .070, .080, -.008), (1.50, .078, .078, -.018), (1.46, .10, .085, -.018)]), .04)
    def post(P, d): d = np.minimum(d, face_field(P) - .0055); shell = np.maximum(d, -(d + .0060)); o = np.where(P[1] > 0, op(P), 1).astype(np.float32); return smax(shell, -o, .004)
    m.add('wool', C.Clay((-.115, -.135, 1.455), (.115, .125, 1.81), .0028).shape(f, lambda Q: .0022 * ridge(Q[0] * 14, Q[1] * 14, Q[2] * 26, 83), post), lambda Q: tone(Q, colour, .14), 560, 'knit', 'collar', weight=1.3, bump=.9)
def helmet(m, side):
    """Finnish M/16 painted white, Soviet SSh-39 in green."""
    def f(P):
        x, y, z = P
        if side == 'fi': d = ell(P, (0, -.014, 1.712), (.1180, .1380, .1130)); k = 1.700 - .030 * ss(.03, -.04, y); rim = 1.0 * ss(k + .035, k - .02, z); d = d - .016 * rim * (.4 + .6 * ss(.02, .09, np.abs(y))); low = k - .022
        else: d = ell(P, (0, -.012, 1.708), (.1160, .1350, .1120)); k = 1.700; d = d - .010 * ss(k + .02, k - .012, z); low = k - .008 - .010 * ss(.05, -.02, y) * ss(.0, .09, np.abs(x))
        return smax(np.maximum(d, -(d + .0055)), low - z, .003)
    paint = (lambda Q: (lambda k: np.array((.085, .092, .080), np.float32) * k + np.array((.54, .555, .57), np.float32) * (1 - k))(ss(.38, .62, fbm(Q[0] * 34, Q[1] * 34, Q[2] * 34, 91) + .30 * ss(1.72, 1.69, Q[2]))[:, None])) if side == 'fi' else (lambda Q: star(tone(Q, STEEL_SU, .18), Q, 1.742, .0185, .02))
    m.add('helmet', C.Clay((-.15, -.17, 1.64), (.15, .16, 1.84), .0026).shape(f), paint, 700, 'paint', 'head', r=.58, weight=1.2, bump=.3)
    def strap(P): d = np.minimum(np.abs(face_field(P) - .013), 1) - .0016; s = np.abs(P[1] - .012 - .35 * np.clip(1.62 - P[2], 0, .1)) - .008; return np.maximum(np.maximum(d, s), P[2] - 1.70)
    m.add('chin', C.Clay((-.11, -.03, 1.52), (.11, .09, 1.71), .0022).shape(strap), LEATHER, 150, 'leather', 'head', r=.55)
def star(c, Q, z0, r, y0, colour=RED, edge=None):
    x, y, z = Q; a = np.arctan2(x, z - z0); d = np.hypot(x, z - z0); k = np.pi / 5; b = np.abs(((a + k) % (2 * k)) - k); R = r * .42 / np.maximum(.42 * np.cos(b) + 1e-6, 0 * b + 1e-6); w = r * np.sin(k) * .42 / (np.sin(b) * (1 - .42 * np.cos(k)) + .42 * np.sin(k) * np.cos(b) + 1e-9); m = (d < w) & (y > y0); c[m] = colour
    if edge is not None: c[(d >= w) & (d < w * 1.14) & (y > y0)] = edge
    return c
def budenovka(m):
    """Pointed cloth helmet of the Red Army, flaps buttoned under the chin."""
    op = lambda P: opening(P, .056, 1.722, 1.578, 2.3) * .056
    def f(P): d = ell(P, (0, -.016, 1.705), (.0945, .1140, .0980)); d = smin(d, cap(P, (0, -.018, 1.775), (0, -.022, 1.868), .046, .0095), .055); d = smin(d, ell(P, (0, -.022, 1.880), (.0095, .0095, .0095)), .004); return smin(d, loft(P, [(1.66, .0905, .108, -.010), (1.60, .0855, .100, -.004), (1.556, .078, .090, -.006), (1.51, .094, .090, -.016)]), .03)
    fold = lambda Q: .0022 * ridge(Q[0] * 12, Q[1] * 12, Q[2] * 14, 85) - .0022 * np.exp(-((((np.arctan2(Q[0], Q[1]) + .52) % 1.047) - .52) / .035) ** 2) * ss(1.74, 1.77, Q[2]) * ss(1.875, 1.85, Q[2]) + .0030 * ss(1.727, 1.731, Q[2]) * ss(1.757, 1.753, Q[2]) * (Q[1] < .03)
    def post(P, d):
        x, y, z = P; o = np.where(y > -.01, op(P), 1).astype(np.float32); d = np.minimum(d, np.where(z < 1.70, face_field(P) - .009, 9)); shell = smax(np.maximum(d, -(d + .0075)), -o, .005); q = turn_(P, (0, .088, 1.727), (-22, 0, 0)); vis = np.maximum(np.maximum(np.sqrt((x / .066) ** 2 + ((q[1] + .012) / .062) ** 2) * .062 - .062, np.abs(q[2] + 1.6 * x * x) - .0036), -.020 - q[1]); return np.minimum(shell, smin(vis.astype(np.float32), shell, .006))
    def c(Q): k = tone(Q, (.142, .108, .066), .12); return star(k, Q, 1.768, .0265, .03, RED, (.02, .016, .014))
    m.add('budenovka', C.Clay((-.125, -.145, 1.505), (.125, .165, 1.90), .0028).shape(f, fold, post), c, 1750, skin='collar', weave=420, weight=1.6, bump=.6)
def ushanka(m):
    op = lambda P: opening(P, .058, 1.722, 1.580, 2.4) * .058
    def f(P): x, y, z = P; crown = loft(P, [(1.822, .072, .090, -.016), (1.815, .083, .101, -.016), (1.76, .094, .112, -.016), (1.70, .096, .114, -.016)]); flap = np.maximum(ell(P, (0, -.012, 1.745), (.107, .127, .052)), -.0 - y - .02); side_ = np.maximum(ell(P, (0, -.022, 1.655), (.103, .100, .108)), z - 1.76); return smin(smin(crown, flap, .012), side_, .014)
    def post(P, d): o = np.where(P[1] > -.01, op(P), 1).astype(np.float32); return smax(np.maximum(d, -(d + .011)), -o, .008)
    def c(Q): k = tone(Q, FUR_SU, .22); top = (Q[2] > 1.785) & (np.hypot(Q[0] / .095, (Q[1] + .016) / .113) < .98); k[top] = np.array((.135, .115, .068)); return star(k, Q, 1.752, .0150, .08)
    m.add('ushanka', C.Clay((-.13, -.15, 1.54), (.13, .14, 1.84), .0028).shape(f, lambda Q: .0050 * fbm(Q[0] * 55, Q[1] * 55, Q[2] * 42, 87) * ss(1.80, 1.78, Q[2]), post), c, 1250, 'fur', 'collar', weight=1.3, bump=1.0)
# ------------------------------------------------------------------ gear on the belt and back
def pouches_fi(m):
    def f(P): X = sx(P); d = 9.0; q = [turn_(X, (.085 + i * .040, .134 - .011 * i - .010 * i * i, 1.000), (6, 0, -14 - 15 * i)) for i in (0, 1)]; k = [np.minimum(box(p, (0, .012, 0), (.0185, .016, .036), .006), box(p, (0, .017, .022), (.0200, .016, .018), .006)) for p in q]; return np.minimum(k[0], k[1])
    m.add('pouches', C.Clay((-.19, .06, .95), (.19, .20, 1.05), .0024).shape(f), LEATHER, 420, 'leather', 'body', r=.5)
def pouches_su(m):
    def f(P): X = sx(P); q = turn_(X, (.098, .132, 1.000), (5, 0, -20)); d = np.minimum(box(q, (0, .012, -.004), (.042, .017, .034), .005), box(q, (0, .016, .020), (.044, .017, .017), .005)); return np.maximum(d, -(np.maximum(np.abs(q[0]) - .0012, .022 - q[1])))
    m.add('pouches', C.Clay((-.19, .06, .95), (.19, .20, 1.05), .0024).shape(f), LEATHER, 420, 'leather', 'body', r=.5)
def drumbag(m, x=.155, colour=CANVAS, r=.062, name='drum'):
    def f(P): q = turn_(P, (x, .062, .970), (0, 0, -58 if x > 0 else 58)); return smax(np.sqrt(q[0] ** 2 + q[2] ** 2) - r, np.abs(q[1] - .020) - .026, .012)
    m.add(name, C.Clay((min(x - .1, x + .1), -.05, .88), (x + .1, .18, 1.06), .003).shape(f, lambda Q: .0016 * ridge(Q[0] * 22, Q[1] * 22, Q[2] * 22, 93)), lambda Q: tone(Q, colour, .12), 230, 'cloth', 'body', weave=700)
def hipbag(m, x, colour, h=(.022, .092, .095), z=.915, y=-.045, name='bag', turn=0):
    def f(P): q = turn_(P, (x, y, z), (0, 4 if x > 0 else -4, turn)); d = box(q, (0, 0, 0), h, .020); return np.minimum(d, box(q, (.004 * np.sign(x), 0, h[2] * .35), (h[0] + .004, h[1] + .003, h[2] * .66), .014))
    m.add(name, C.Clay((x - .09, y - .13, z - .14), (x + .09, y + .13, z + .14), .0034).shape(f, lambda Q: .0040 * ridge(Q[0] * 12, Q[1] * 12, Q[2] * 13, 95)), lambda Q: tone(Q, colour, .14), 260, 'cloth', 'body', weave=640)
def sack(m, colour, s=1.0):
    """Simple pack with a drawstring, on the back."""
    def f(P): x, y, z = P; d = smin(ell(P, (0, -.190, 1.215), (.150 * s, .088 * s, .150 * s)), ell(P, (0, -.185, 1.325), (.085 * s, .060 * s, .060 * s)), .06); return d
    g = C.Clay((-.19, -.31, 1.03), (.19, -.08, 1.43), .0040); m.add('sack', g.shape(f, lambda Q: .0095 * ridge(Q[0] * 8, Q[1] * 8, Q[2] * 9, 97) + .006 * np.sin(np.arctan2(Q[0], Q[1] + .19) * 15) * ss(1.27, 1.34, Q[2])), lambda Q: tone(Q, colour, .16), 420, 'cloth', 'chest', weave=520)
def packstraps(m, rows):
    def f(P): X = sx(P); d = np.abs(smin(loft(P, rows), arms(P, [(0, .075), (.2, .073)]), .05) - .007) - .0035; k = np.abs(X[0] - .112 - .9 * np.clip(1.33 - P[2], 0, .3) ** 1.5) - .016; return np.maximum(np.maximum(d, k), np.maximum(1.08 - P[2], -.06 - P[1] - 10 * (P[2] > 1.40)))
    m.add('packstraps', C.Clay((-.22, -.16, 1.07), (.22, .18, 1.55), .0034).shape(f), CANVAS, 460, 'cloth', 'body', weave=800)
def satchel(m): hipbag(m, .215, CANVAS, (.040, .115, .100), .88, -.02, 'satchel')
# ------------------------------------------------------------------ what each class wears
def hands_(m):
    """The gloves from the first-person arms, closed round a weapon: right on the grip, left under the barrel."""
    import json as J; G = J.load(open(os.path.join(ROOT, 'public', 'assets', 'guns', 'grips.json')))['m2830']; src = H.glove()
    for side, key in (('R', 'hold'), ('L', 'fore')):
        o = H.posed(src, G[key]['pose'], H.I4(), side, 'tmp' + side); d = o.modifiers.new('s', 'SUBSURF'); d.levels = 1; only(o); bpy.ops.object.modifier_apply(modifier='s'); n = len(o.data.vertices); p = np.zeros(n * 3, np.float32); o.data.vertices.foreach_get('co', p); q = np.zeros(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', q); m.add('hand' + side, (p.reshape(-1, 3), q.reshape(-1, 4)), (.150, .150, .152) if m.side == 'fi' else (.085, .047, .026), 330, 'leather', 'hand' + side, r=.8); bpy.data.objects.remove(o)
    bpy.data.objects.remove(src)
FI = {'rifle': ['coat', 'legs', 'boots', 'belt', 'face', 'hood', 'furcap', 'pouches', 'bag', 'handR', 'handL'], 'smg': ['coat', 'legs', 'boots', 'belt', 'face', 'hood', 'furcap', 'drum', 'drum2', 'bag', 'handR', 'handL'], 'mg': ['coat', 'legs', 'boots', 'belt', 'face', 'wool', 'helmet', 'chin', 'roll', 'pouches', 'satchel', 'handR', 'handL'], 'sniper': ['coat', 'legs', 'boots', 'belt', 'face', 'mask', 'hood', 'furcap', 'pouches', 'handR', 'handL'], 'at': ['coat', 'legs', 'boots', 'belt', 'face', 'wool', 'helmet', 'chin', 'roll', 'bag', 'satchel', 'strap', 'handR', 'handL']}
SU = {'rifle': ['coat', 'collar', 'legs', 'boots', 'belt', 'face', 'budenovka', 'pouches', 'sack', 'packstraps', 'handR', 'handL'], 'smg': ['coat', 'collar', 'legs', 'boots', 'belt', 'face', 'wool', 'helmet', 'chin', 'drum', 'bag', 'strap', 'handR', 'handL'], 'mg': ['coat', 'collar', 'legs', 'boots', 'belt', 'face', 'wool', 'helmet', 'chin', 'pouches', 'sack', 'packstraps', 'handR', 'handL'], 'sniper': ['coat', 'collar', 'legs', 'boots', 'belt', 'face', 'ushanka', 'pouches', 'bag', 'strap', 'handR', 'handL'], 'at': ['coat', 'collar', 'legs', 'boots', 'belt', 'face', 'ushanka', 'satchel', 'bag', 'strap', 'sack', 'packstraps', 'handR', 'handL']}
WEAR = {'fi': FI, 'su': SU}; OVER = {'hood', 'roll', 'mask', 'wool', 'budenovka', 'ushanka', 'strap', 'packstraps', 'sack', 'collar'}  # OVER: lies on the coat, must not colour it
def sculpt(side, only_=None):
    m = Man(side); want = lambda *n: only_ is None or any(x in only_ for x in n)
    if side == 'fi':
        if want('coat'): coat_fi(m)
        if want('legs'): legs(m, WHITE, top=.87)
        if want('boots'): boots_fi(m)
        if want('belt'): straps(m, SMOCK, 1.0)
        if want('face'): face(m)
        if want('hood'): hood(m)
        if want('mask'): cloth_mask(m)
        if want('wool'): balaclava(m, GREY)
        if want('helmet'): helmet(m, 'fi')
        if want('roll'): collar_roll(m)
        if want('pouches'): pouches_fi(m)
        if want('drum'): drumbag(m, .150, LEATHER, .058); drumbag(m, -.150, LEATHER, .058, 'drum2')
        if want('bag'): hipbag(m, -.205, (.23, .21, .17))
        if want('satchel'): satchel(m)
        if want('strap'): slung(m, SMOCK, .93, 0, CANVAS)
    else:
        if want('coat'): coat_su(m)
        if want('legs'): legs(m, KHAKI, top=.80, boot=.43, baggy=.98)
        if want('boots'): boots_su(m)
        if want('belt'): straps(m, GREAT, 1.0)
        if want('face'): face(m)
        if want('budenovka'): budenovka(m)
        if want('wool'): balaclava(m, (.115, .095, .072))
        if want('helmet'): helmet(m, 'su')
        if want('ushanka'): ushanka(m)
        if want('pouches'): pouches_su(m)
        if want('drum'): drumbag(m, .155, CANVAS, .070)
        if want('bag'): hipbag(m, -.210, CANVAS)
        if want('satchel'): satchel(m)
        if want('strap'): slung(m, GREAT, .93, 0, CANVAS)
        if want('sack'): sack(m, (.150, .135, .078)); packstraps(m, GREAT)
    if want('hands', 'handR'): hands_(m)
    return m
def look(m, name, views, parts=None, res=(700, 860), lens=60):
    for n, o in m.hi.items(): o.hide_render = parts is not None and n not in parts
    for n in ('handR', 'handL'):
        if n in m.hi: J = JOINTS[n]; R = 1 if n[-1] == 'R' else -1; d = V((AD[0] * R, AD[1], AD[2])); x = V((0, 1, 0)); z = d.cross(x).normalized(); x = d.cross(z).normalized() * 1; M = Matrix((x, d, x.cross(d))).transposed().to_4x4(); M.translation = V(J); m.hi[n].matrix_world = M
    for i, (loc, tgt) in enumerate(views): shot(os.path.join(PV, f'{name}_{i}.png'), loc, tgt, res, lens, samples=8, sky=.9, sun=3.5, sunrot=(50, 0, 150 if loc[1] > 0 else -50))
# ------------------------------------------------------------------ joints and light models
def pull(kind, p):
    """How much each joint moves each point."""
    n = len(p); W = np.zeros((n, len(NAMES)), np.float32); x, y, z = p[:, 0], p[:, 1], p[:, 2]; ix = NAMES.index; sr = ss(-.055, .055, x); chain = lambda: (1 - ss(.98, 1.12, z), ss(1.12, 1.29, z))
    if kind in ('head', 'chest', 'handR', 'handL'): W[:, ix(kind)] = 1; return W
    if kind == 'collar': k = ss(1.485, 1.590, z); W[:, ix('head')] = k; W[:, ix('chest')] = 1 - k; return W
    if kind == 'legs':
        hip = ss(.86, .98, z) * .8; shin = ss(.575, .435, z); foot_ = ss(.125, .070, z)
        for s, k in (('R', x > 0), ('L', x <= 0)): W[k, ix('thigh' + s)] = ((1 - hip) * (1 - shin))[k]; W[k, ix('shin' + s)] = ((1 - hip) * shin * (1 - foot_))[k]; W[k, ix('foot' + s)] = ((1 - hip) * shin * foot_)[k]
        W[:, ix('hips')] = hip; return W
    h, c = chain(); W[:, ix('hips')] = h; W[:, ix('chest')] = c; W[:, ix('spine')] = 1 - h - c
    if kind == 'coat':
        hd = ss(1.50, 1.56, z) * .5; W[:, ix('head')] = hd; W *= np.where(np.arange(len(NAMES)) == ix('head'), 1, (1 - hd)[:, None])
        th = ss(.97, .74, z) * .92; W *= (1 - th)[:, None]; W[:, ix('thighR')] += th * sr; W[:, ix('thighL')] += th * (1 - sr); u, r, e = along((np.abs(x), y, z)); t = np.clip(u, 0, UP + LO); da = r - np.interp(u, (0, .3, .55), (.076, .068, .052)); inside = loft((x, y, z), GREAT); arm = np.maximum(ss(-.075, .125, u) * ss(.055, -.004, da - np.maximum(inside, 0) * 1.2), ss(.20, .26, u) * ss(.06, .03, da)) * (z > .90); arm = np.where(np.abs(x) > .30, 1, arm); fore = ss(UP - .055, UP + .055, u); W *= (1 - arm)[:, None]
        for s, k in (('R', x > 0), ('L', x <= 0)): W[k, ix('uarm' + s)] += (arm * (1 - fore))[k]; W[k, ix('farm' + s)] += (arm * fore)[k]
    return W
def strip(m, lo):
    """Throw away surfaces nobody can ever see: insides of hats and sleeves, the skull under a hood, the coat behind a belt."""
    from mathutils.bvhtree import BVHTree; wear = WEAR[m.side]; g = (1 + 5 ** .5) / 2; D = np.array([(math.cos(6.2832 * i / g) * math.sqrt(1 - (1 - 2 * (i + .5) / 90) ** 2), math.sin(6.2832 * i / g) * math.sqrt(1 - (1 - 2 * (i + .5) / 90) ** 2), 1 - 2 * (i + .5) / 90) for i in range(90)]); seen = {n: np.zeros(len(o.data.polygons), bool) for n, o in lo.items()}; cen = {n: [(p.center.copy(), p.normal.copy()) for p in o.data.polygons] for n, o in lo.items()}
    for c, names in wear.items():
        v, f = [], []; names = [n for n in names if not n.startswith('hand')]
        for n in names: k = len(v); v += [p.co[:] for p in lo[n].data.vertices]; f += [tuple(i + k for i in p.vertices) for p in lo[n].data.polygons]
        T = BVHTree.FromPolygons(v, f)
        for n in names:
            for i, (p, nn) in enumerate(cen[n]):
                if seen[n][i]: continue
                o = p + nn * .003; hit = 0
                for d in D[(D @ np.array(nn)) > .12]:
                    if T.ray_cast(o, V(d), 1.1)[0] is None: hit += 1
                    if hit >= 2: seen[n][i] = True; break
    for n, o in lo.items():
        if n.startswith('hand'): continue
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); keep = {i for i in range(len(bm.faces)) if seen[n][i] or (n == 'legs' and .47 < bm.faces[i].calc_center_median().z < .83) or (n == 'face' and bm.faces[i].calc_center_median().y > .03 and 1.555 < bm.faces[i].calc_center_median().z < 1.70)}  # inner thighs, nostrils and corners of the mouth must never be holes
        for _ in range(3 if n in ('legs', 'coat', 'camo') else 1): keep |= {f.index for i in list(keep) for vv in bm.faces[i].verts for f in vv.link_faces if n in ('legs', 'coat', 'camo') or f.normal.dot(bm.faces[i].normal) > .2}
        k = len(bm.faces); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context='FACES'); print('   ', n, k, '->', len(bm.faces)); bm.to_mesh(o.data); bm.free()
# what lies on the cloth moves exactly as the cloth under it does, or the shoulder swallows it as soon as an arm comes forward
ON_COAT = {'ammo', 'yoke', 'boards', 'strap'}
def under(m, p):
    """The spots of the coat right under these points."""
    from mathutils.bvhtree import BVHTree; d = m.hi['coat'].data; T = BVHTree.FromPolygons([v.co[:] for v in d.vertices], [tuple(q.vertices) for q in d.polygons]); return np.array([T.find_nearest(V(q))[0][:] for q in p.tolist()], np.float32)
def lift(m, q, coat, W, Wc, gap):
    """The simple versions of belt and coat are cut up differently, so the coat comes through the belt here and there: push it out wherever that happens, standing straight and with both arms forward."""
    from mathutils.bvhtree import BVHTree; get = lambda d: (lambda a: (d.vertices.foreach_get('co', a), a.reshape(-1, 3))[1])(np.zeros(len(d.vertices) * 3, np.float32)); p, c = get(q.data), get(coat.data); F = np.array([f.vertices[:] for f in q.data.polygons]); G = [tuple(f.vertices) for f in coat.data.polygons]; first = None; T0 = BVHTree.FromPolygons([V(v) for v in c.tolist()], G)
    def pose(P, W, k):  # both arms swung forward by k
        o = P.copy(); ca, sa = np.cos(k), np.sin(k)
        for i, n in enumerate(NAMES):
            if n[:-1] in ('uarm', 'farm', 'hand'): d = P - np.array(JOINTS['uarm' + n[-1]], np.float32); o += W[:, i:i + 1] * (np.stack([d[:, 0], d[:, 1] * ca - d[:, 2] * sa, d[:, 1] * sa + d[:, 2] * ca], 1) - d)
        return o
    trees = {k: BVHTree.FromPolygons([V(v) for v in pose(c, Wc, k).tolist()], G) for k in (0., .75, 1.35)}
    for turn in range(8):
        worst = 0.
        for k, T in trees.items():
            Q = pose(p, W, k); push = np.zeros(len(p))
            for f in F:
                tri = Q[f]
                for s in (tri.mean(0), (tri[0] + tri[1]) / 2, (tri[1] + tri[2]) / 2, (tri[2] + tri[0]) / 2, *tri):
                    h, n, _, _ = T.find_nearest(V(s.tolist()), .06)
                    if h is not None: e = gap - (V(s.tolist()) - h).dot(n); push[f] = np.maximum(push[f], e)
            worst = max(worst, float(push.max()))
            for v in np.nonzero(push)[0]: p[v] += np.array(T0.find_nearest(V(p[v].tolist()))[1][:]) * min(push[v], .012)
        first = first or worst
    q.data.vertices.foreach_set('co', p.ravel()); q.data.update(); print('   ', q.name, 'lay up to %.1f mm too deep, now %.1f mm' % (first * 1000, worst * 1000))
def bake(m, size=2048, threads=6):
    """Light copies of every part share one set of textures; three levels of detail."""
    t0 = time.time(); lo = {}; sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = threads; wear = WEAR[m.side]
    for n, h in m.hi.items():
        o = h.copy(); o.data = h.data.copy(); o.name = 'lo_' + n; bpy.context.scene.collection.objects.link(o)
        if n in getattr(m, 'plain', {}):  # many small loose pieces crumble when they are simplified: start from one smooth shape instead, the pieces come with the pictures
            p, q = m.plain[n]; k = bpy.data.meshes.new('plain_' + n); k.from_pydata(p.tolist(), [], q.tolist()); k.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); o.data = k
        tri = sum(len(p.vertices) - 2 for p in o.data.polygons); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, m.goal[n] * (1 if n.startswith('hand') else 1.45) / tri); only(o); bpy.ops.object.modifier_apply(modifier='d'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.materials.clear(); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.attributes.remove(o.data.color_attributes['Col']); lo[n] = o
    at = lambda o: (lambda a: (o.data.vertices.foreach_get('co', a), a.reshape(-1, 3))[1])(np.zeros(len(o.data.vertices) * 3, np.float32))
    for n in ON_COAT & set(lo): lift(m, lo[n], lo['coat'], pull('coat', under(m, at(lo[n]))), pull(m.kind['coat']['skin'], at(lo['coat'])), .0045)  # first, or what still lies under the coat counts as hidden and is cut away
    strip(m, lo); print('  hidden sides cut away', round(time.time() - t0))
    for n, o in lo.items():
        k = len(o.data.polygons)
        if k > m.goal[n] * 1.05: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = m.goal[n] / k; only(o); bpy.ops.object.modifier_apply(modifier='d')
    obs = list(lo.values()); only(obs); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=rad(72), island_margin=0, area_weight=.5, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    # the face lies flat in one piece, seen from the front and rolled out to the sides
    F_ = lo['face'].data; span = lambda me: math.sqrt(sum(abs((b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y)) for p in me.polygons for a, b, c in [[me.uv_layers[0].data[i].uv for i in p.loop_indices[:3]]]) / max(1e-9, sum(2 * p.area for p in me.polygons))); k = span(F_)
    for p in F_.polygons:
        th = [math.atan2(F_.vertices[F_.loops[i].vertex_index].co.x, F_.vertices[F_.loops[i].vertex_index].co.y + .045) for i in p.loop_indices]
        if max(th) - min(th) > 3: th = [t if t > 0 else t + 6.2832 for t in th]
        for i, t in zip(p.loop_indices, th): F_.uv_layers[0].data[i].uv = (t * .105 * k, F_.vertices[F_.loops[i].vertex_index].co.z * k)
    for n, o in lo.items(): u = o.data.uv_layers[0].data; a = np.zeros(len(u) * 2, np.float32); u.foreach_get('uv', a); u.foreach_set('uv', a * m.kind[n]['weight'])
    only(obs); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, scale=True, margin_method='FRACTION', margin=.0035, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); print('  light models ready', round(time.time() - t0)); tm = bpy.data.materials.new('target'); tm.use_nodes = True; tn = tm.node_tree.nodes.new('ShaderNodeTexImage'); tm.node_tree.nodes.active = tn
    for o in obs: o.data.materials.append(tm)
    for what, res, cs, smp in (('color', size, 'sRGB', 4), ('normal', size, 'Non-Color', 4), ('orm', size // 2, 'Non-Color', 4)):
        im = bpy.data.images.new(what, res, res, alpha=True, float_buffer=False); im.colorspace_settings.name = cs; im.generated_color = (0, 0, 0, 0); tn.image = im; sc.cycles.samples = smp; b = sc.render.bake; b.use_selected_to_active = True; b.cage_extrusion = .010; b.max_ray_distance = .028; b.margin = 0; b.use_clear = False
        for n, o in lo.items():
            mates = {n} if n.startswith('hand') else {q for q in next(w for w in wear.values() if n in w) if not q.startswith('hand')} - (OVER if n in ('coat', 'camo') else set())
            for q, h in m.hi.items(): h.hide_render = q not in mates
            for q, l in lo.items(): l.hide_render = q != n
            m.kind[n]['use'](what); only([m.hi[n], o]); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='NORMAL' if what == 'normal' else 'EMIT', use_selected_to_active=True, cage_extrusion=.010, max_ray_distance=.028, margin=0, use_clear=False)
        px = np.zeros(res * res * 4, np.float32); im.pixels.foreach_get(px); np.save(os.path.join(PV, f'{m.side}_{what}.npy'), (np.clip(px, 0, 1).reshape(res, res, 4)[::-1] * 255 + .5).astype(np.uint8)); print('  baked', what, round(time.time() - t0), 's', flush=True)
    out = []
    for lod, k in enumerate((1.0, .36, .105)):
        late = []
        for n, o in lo.items():
            q = o.copy(); q.data = o.data.copy(); q.name = f'{n}_{lod}'; bpy.context.scene.collection.objects.link(q); q.hide_render = False; f = {'face': (1, .45, .10), 'handR': (1, .40, .12), 'handL': (1, .40, .12)}.get(n, (1, .34, .098))[lod]
            if lod: d = q.modifiers.new('d', 'DECIMATE'); d.ratio = f; only(q); bpy.ops.object.modifier_apply(modifier='d')
            q.data.materials.clear(); p = np.zeros(len(q.data.vertices) * 3, np.float32); q.data.vertices.foreach_get('co', p); W = pull('coat', under(m, p.reshape(-1, 3))) if n in ON_COAT else pull(m.kind[n]['skin'], p.reshape(-1, 3)); I = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, I, 1); w[w < .02] = 0; w /= w.sum(1, keepdims=True)
            if n == 'coat': coat_, Wc = q, W
            for nm, arr in (('_ji', I), ('_jw', w)): a = q.data.attributes.new(nm, 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', arr.astype(np.float32).ravel())
            out.append(q)
            if n in ON_COAT: late.append((q, W))
        for q, W in late: lift(m, q, coat_, W, Wc, (.0035, .006, .010)[lod])
        print('  level', lod, 'triangles per class', {c: sum(len(bpy.data.objects[f'{n}_{lod}'].data.polygons) for n in w_) for c, w_ in wear.items()})
    conv = lambda p: [round(float(p[0]), 5), round(float(p[2]), 5), round(-float(p[1]), 5)]; out[0]['rig'] = json.dumps({'names': NAMES, 'at': [conv(JOINTS[n]) for n in NAMES], 'wear': wear}); only(out); bpy.ops.export_scene.gltf(filepath=os.path.join(MEN, m.side + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_materials='NONE', export_extras=True, export_vertex_color='NONE', export_attributes=True); print('wrote', m.side, round(time.time() - t0), 's')
BODY = [((1.15, 3.3, 1.45), (0, 0, .93)), ((-2.2, -2.6, 1.5), (0, 0, .93))]; HEAD = [((.32, .92, 1.70), (0, 0, 1.655)), ((-.85, .42, 1.72), (0, 0, 1.655))]
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; side = A[0]; t0 = time.time()
    if A[1] == 'head': m = sculpt(side, {'face', 'hood', 'mask', 'wool', 'helmet', 'budenovka', 'ushanka', 'coat', 'roll'} if len(A) < 4 else set(A[3:])); look(m, f'{side}_head_{A[2]}', HEAD, WEAR[side][A[2]], (560, 620), 75)
    elif A[1] == 'body': m = sculpt(side, set(WEAR[side][A[2]])); look(m, f'{side}_body_{A[2]}', BODY, WEAR[side][A[2]])
    elif A[1] == 'bake': bake(sculpt(side))
    print('took', round(time.time() - t0))
