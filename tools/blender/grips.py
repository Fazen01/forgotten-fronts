"""Where the hands hold every weapon. Closes the fingers round the real shape and writes the result for the game.
Run: blender -b --factory-startup -P tools/blender/grips.py -- name [pose names to picture]
Needs the saved shapes (gun.sh guns.py shape name). Directions: +X right, +Y towards the muzzle, +Z up."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from hands import *
import itertools
CV = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))  # Blender -> game axes
def tip(pose, f, H, side, t=.62):
    """Where the pad of a finger is."""
    M = pose_mats(pose); n = f'{f}3'; _, a, b, r = REST[n]; S = H @ (MIR if side == 'L' else I4()); up = V((0, 0, -1)) if f != 't' else TM; return S @ M[n] @ (a + (b - a) * t + up * r * .95)
def reach(H, side, f, target, start=None, away=None, lim=None):
    """Angles that bring one finger's pad to a point."""
    base = list(start or [12, 14, 8, 0] * 4 + [8, 0, 10, 10]); k = 'imrp'.index(f) * 4 if f != 't' else 16; order = (0, 1, 2, 3) if f != 't' else (0, 2, 3, 1); L = lim or ([(-15, 85), (0, 105), (0, 60), (-14, 14)] if f != 't' else [(-25, 50), (0, 60), (0, 75), (-45, 45)]); best = None; T_ = V(target)
    def cost(q): p = list(base); [p.__setitem__(k + o, x) for o, x in zip(order, q)]; e = (tip(p, f, H, side) - T_).length; return e + .00006 * abs(q[2] - q[1] * .55) + .00004 * abs(q[3]), p
    for q in itertools.product(*[np.linspace(a, b, n) for (a, b), n in zip(L, (6, 6, 4, 5))]):
        c = cost(q)
        if best is None or c[0] < best[0]: best = (*c, q)
    st = [12, 14, 10, 6]
    for _ in range(26):
        for i in range(4):
            for sg in (-1, 1):
                q = list(best[2]); q[i] = min(L[i][1], max(L[i][0], q[i] + sg * st[i])); c = cost(q)
                if c[0] < best[0]: best = (*c, q)
        st = [x * .8 for x in st]
    return [round(x, 1) for x in best[1]], best[0]
PINCHP = V((-.040, .112, -.052)); RELAX = [0, 0, 0, 0, 34, 42, 22, 0, 42, 48, 24, 0, 48, 50, 26, 0, 10, 0, 10, 10]
def pinch(side, at, F, N, thick=.012, slide=(0, 0, 0), curl=None):
    """Hold something small between thumb and first finger."""
    S = MIR if side == 'L' else I4(); y = V(F).normalized(); z = -V(N); z = (z - y * z.dot(y)).normalized(); x = y.cross(z); R_ = Matrix(((x.x, y.x, z.x, 0), (x.y, y.y, z.y, 0), (x.z, y.z, z.z, 0), (0, 0, 0, 1))); H = Matrix.Translation(V(at) - (R_ @ (S @ (PINCHP + V(slide))))) @ R_; n = V((.15, .55, .82)).normalized(); W = H @ S; a = W @ (PINCHP + V(slide) + n * thick / 2); b = W @ (PINCHP + V(slide) - n * thick / 2); p = list(RELAX)
    if curl: p[4:16] = list(curl) * 3
    p, e1 = reach(H, side, 'i', a, p); p, e2 = reach(H, side, 't', b, p)
    if curl is None: p[4] = max(p[4], p[0] + 4); p[5] = max(p[5], p[1])
    if e1 + e2 > .012: print('  pinch misses by', round(e1 * 1000), round(e2 * 1000), 'mm')
    return H, p
class Work:
    def __init__(s, name):
        bpy.ops.wm.open_mainfile(filepath=os.path.join(PREV, name + '.blend')); bpy.context.view_layer.update(); s.name = name; s.ob = {o.name: o for o in bpy.context.scene.objects}; s.out = {}; s.hands = {}; s.trees = {}
    def bvh(s, skip=('sling', 'clip', 'round'), extra=()):
        key = (tuple(skip), tuple(extra))
        if key not in s.trees: s.trees[key] = tree([o for n, o in s.ob.items() if o.type == 'MESH' and n not in skip and n not in ('glass',)] + [posed(glove_ob(), *s.hands[e][1:], s.hands[e][0]) if False else s.show(e, True) for e in extra])
        return s.trees[key]
    def show(s, e, tmp=False): side, H, pose = s.hands[e]; o = posed(glove_ob(), pose, H, side, 'h_' + e); o.hide_render = tmp; return o
    def put(s, name, side, H, pose, on=''):
        s.hands[name] = (side, H, pose); P = s.ob[on].matrix_world if on else I4(); M = CV @ (P.inverted() @ H) @ CV.inverted(); q = M.to_quaternion(); p = M.translation; s.out[name] = {'side': side, 'on': on, 'p': [round(x, 5) for x in p], 'q': [round(x, 5) for x in (q.x, q.y, q.z, q.w)], 'pose': pose}
    def hold(s, name, side, C, F, N, on='', skip=('sling', 'clip', 'round'), extra=(), trig=None, **k):
        H = frame(side, C, F, N); idx = None
        if trig: p, e = reach(H, side, 'i', trig); idx = p[:3]; sp = p[3]; print('  trigger finger off by', round(e * 1000, 1), 'mm')
        pose = solve(s.bvh(skip, extra), H, side, index=idx, spread=(sp if trig else 3, 1, -1, -3), **k); s.put(name, side, H, pose, on)
    def pin(s, name, side, at, F, N, thick, on='', **k): H, p = pinch(side, at, F, N, thick, **k); s.put(name, side, H, p, on)
_G = []
def glove_ob():
    if _G and _G[0].name in bpy.data.objects: return _G[0]
    f = os.path.join(PREV, 'glove.npz'); me = bpy.data.meshes.new('glove')
    if os.path.exists(f): d = np.load(f); me.from_pydata(d['v'].tolist(), [], [list(q) for q in d['f'].tolist()]); o = bpy.data.objects.new('glove', me); bpy.context.scene.collection.objects.link(o)
    else: o = glove(); me = o.data; me.calc_loop_triangles(); np.savez(f, v=np.array([v.co[:] for v in me.vertices]), f=np.array([t.vertices[:] for t in me.loop_triangles]))
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.materials.clear(); o.data.materials.append(material('glove_fi')); o.hide_render = True; _G[:] = [o]; return o
# ------------------------------------------------------------------ every weapon
def rifle_hold(w, y=-.074, z=-.046, x=.0195, trig=(0, .011, -.066), F=(-.10, .80, -.58), N=(-.96, .02, .22)): w.hold('hold', 'R', (x, y, z), F, N, trig=trig)
def fore_hold(w, y, z, F=(.72, .66, .20), N=(.12, -.10, .98), x=-.003, **k): w.hold('fore', 'L', (x, y, z), F, N, **k)
def g_mosin(w, bent=False):
    rifle_hold(w); fore_hold(w, .285, -.0445); k = (.041, .042, -.050) if bent else (.050, .050, -.0025)
    w.pin('bolt', 'R', k, (-.30, .93, .05) if not bent else (-.40, .85, .30), (-.60, -.15, -.78) if not bent else (-.80, -.20, -.30), .0185, 'bolt')
    if 'clip' in w.ob: c = w.ob['clip'].matrix_world.translation; w.pin('clip', 'R', (c.x, c.y + .004, c.z - .016), (-.50, .84, -.12), (-.50, -.18, -.85), .022, 'clip'); c = w.ob['round'].matrix_world.translation; w.pin('round', 'R', (c.x, c.y + .022, c.z), (-.50, .84, -.12), (-.50, -.18, -.85), .013, 'round')
def g_smg(w, dy, dz, r, half, top):
    rifle_hold(w, -.078, -.052, .0195, (0, .011, -.066)); a = rad(222); w.hold('mag', 'L', (math.cos(a) * r, dy - .004, dz + math.sin(a) * r), (.05, 1, .05), (-math.cos(a), 0, -math.sin(a)), 'mag'); w.hold('fore', 'L', (math.cos(a) * r, dy - .004, dz + math.sin(a) * r), (.05, 1, .05), (-math.cos(a), 0, -math.sin(a)))
    k = (.039, -.101, -.030) if w.name == 'suomi' else (.043, .061, .0035 if w.name == 'ppsh' else 0); w.pin('bolt', 'R', k, (-.45, .85, -.10), (-.60, -.10, -.78), .0150, 'bolt')
WEAPONS = {
    'm2830': g_mosin, 'm9130': g_mosin, 'm27pe': lambda w: g_mosin(w, True), 'm9130pe': lambda w: g_mosin(w, True),
    'suomi': lambda w: g_smg(w, .1035, -.128, .0795, .03, .0195), 'ppd': lambda w: g_smg(w, .1005, -.1395, .076, .031, .0185),
    'ls26': lambda w: (rifle_hold(w, -.075, -.046, .0195, (0, .011, -.050)), fore_hold(w, .245, -.0505), w.hold('mag', 'L', (-.0130, .085, -.110), (0, 1, .10), (1, 0, 0), 'mag'), w.pin('bolt', 'R', (.044, .060, .012), (-.45, .85, -.10), (-.60, -.10, -.78), .0150, 'bolt')),
    'dp27': lambda w: (rifle_hold(w, -.092, -.052, .0200, (0, .011, -.050)), w.hold('fore', 'L', (-.004, .30, -.041), (.72, .66, .20), (.12, -.10, .98)), w.hold('mag', 'L', (-.118, .105, .0665), (.93, .35, -.10), (.22, 0, -.97), 'mag'), w.pin('bolt', 'R', (.042, .108, -.014), (-.45, .85, -.10), (-.60, -.10, -.78), .0148, 'bolt')),
    'svt38': lambda w: (rifle_hold(w, -.076, -.048, .0195, (0, .011, -.068)), fore_hold(w, .28, -.0465), w.hold('mag', 'L', (-.0092, .083, -.112), (0, 1, .12), (1, 0, 0), 'mag'), w.pin('bolt', 'R', (.042, .1215, .011), (-.45, .85, -.10), (-.60, -.10, -.78), .0132, 'bolt')),
    'l39': lambda w: (w.hold('hold', 'R', (.0165, -.066, -.094), (.10, .97, -.20), (-.97, .16, 0), trig=(0, .013, -.071)), fore_hold(w, .215, -.0585), w.hold('mag', 'L', (-.0215, .125, .175), (0, .92, .38), (1, 0, 0), 'mag'), w.hold('crank', 'R', (.075, .019, -.0840), (0, .90, .30), (0, .30, -.95), 'crank')),
    'ppsh': lambda w: g_smg(w, .1035, -.133, .076, .031, .0185),
    'ptrd': lambda w: (w.hold('hold', 'R', (.0165, -.082, -.082), (.10, .97, -.20), (-.97, .16, 0), trig=(0, .010, -.056)), fore_hold(w, .245, -.0255), w.pin('round', 'R', (0, .040, -.002), (-.50, .84, -.12), (-.50, -.18, -.85), .022, 'round'), w.pin('bolt', 'R', (.070, .037, .009), (-.45, .85, -.10), (-.60, -.10, -.78), .0215, 'bolt')),
    'faust': lambda w: (w.hold('hold', 'R', (.003, -.050, -.0262), (-.72, .66, .20), (-.12, -.10, .98)), fore_hold(w, .235, -.0270), w.hold('mag', 'L', (-.004, .30, -.030), (.72, .66, .20), (.12, -.10, .98))),
    'l35': lambda w: pistol(w, (.0125, -.056, -.056), (0, .011, -.030), (0, -.0865, -.112), (0, -.076, .0125), .031), 'tt33': lambda w: pistol(w, (.0125, -.046, -.052), (0, .014, -.027), (0, -.046, -.107), (0, -.045, .012), .022),
}
def pistol(w, C, trig, mag, slide, wide):
    w.hold('hold', 'R', C, (.42, .87, -.22), (-.87, .47, 0), trig=trig); w.hold('fore', 'L', (-.040, C[1] + .030, C[2] - .004), (.52, .78, -.34), (.80, -.50, .10), extra=('hold',), tight=.8); w.pin('mag', 'L', mag, (.45, .55, .70), (.62, .30, -.60), .020, 'mag'); w.pin('bolt', 'L', slide, (.70, .62, .10), (.35, -.10, -.93), wide, 'bolt')
THROW = {  # right hand hold, then what the left hand pulls: point, thickness
    'm32': ((.0125, .015, 0), (0, -.088, 0), .029), 'rgd33': ((.0135, -.030, 0), (0, .112, 0), .054), 'f1': ((.0290, .002, 0), (-.022, .049, 0), .006), 'molotov': ((.0310, -.030, 0), (-.0325, .022, 0), .010), 'rpg43': ((.0150, -.055, 0), (0, .030, .026), .006), 'kasapanos': ((.0155, -.045, 0), (.014, .024, .022), .008)}
def throwables(w):
    for n, (C, P, th) in THROW.items():
        o = w.ob[n]; at = o.matrix_world.translation; keep = [q for q in w.ob if q != n]; w.hold(n, 'R', V(C) + at, (0, .08, -1), (-1, 0, 0), n, skip=tuple(keep)); w.pin(n + '_pin', 'L', V(P) + at, (.75, .60, -.25), (.30, .25, -.92), th, n)
    n = 'satchel'; at = w.ob[n].matrix_world.translation; w.hold(n, 'R', V((0, -.010, .0945)) + at, (0, 1, .12), (0, .12, -1), n, skip=tuple(q for q in w.ob if q != n)); w.pin(n + '_pin', 'L', V((.05, .21, .03)) + at, (.75, .60, -.25), (.30, .25, -.92), .008, n)
WEAPONS['throwables'] = throwables
def mines(w):
    """Carried flat in front with both hands on the rim, fingers hooked underneath."""
    for n, r, z in (('m36', .1535, -.010), ('tm35', .1665, -.012)):
        at = w.ob[n].matrix_world.translation; skip = tuple(q for q in w.ob if q != n)
        for e, side, sg in ((n, 'R', 1), (n + '_fore', 'L', -1)): w.hold(e, side, V((sg * r, -.012, z)) + at, (-sg * .10, .84, -.54), (-sg * .97, 0, -.10), n, skip=skip)
WEAPONS['mines'] = mines
# ------------------------------------------------------------------ pictures from the soldier's eyes
EYE = {'pistol': (.055, .34, -.115), 'rifle': (.085, .27, -.135), 'smg': (.085, .27, -.135), 'lmg': (.095, .24, -.150), 'l39': (.10, .20, -.17)}
def arm(side, H, cam, ob):
    """Sleeve from the shoulder to the wrist."""
    sg = 1 if side == 'R' else -1; S = cam @ V((sg * .17, .08 if side == 'L' else -.08, -.25)); W = H @ V((0, -.02, 0)); L1, L2 = .285, .255; d = W - S
    if d.length > (L1 + L2) * .985: S = W - d.normalized() * (L1 + L2) * .985; d = W - S
    D = d.length; u = d / D; pole = cam.to_3x3() @ V((sg * .55, -.15, -1)); pole = (pole - u * pole.dot(u)).normalized(); x = (L1 * L1 - L2 * L2 + D * D) / (2 * D); E = S + u * x + pole * math.sqrt(max(0, L1 * L1 - x * x)); return S, E, W
def look(w, names, out, kind, aim=False, res=(640, 400)):
    sc = bpy.context.scene; cam = I4()
    if aim: e = w.ob['m_eye'].matrix_world.translation; f = w.ob['m_front'].matrix_world.translation; y = (f - e).normalized(); x = y.cross(V((0, 0, 1))).normalized(); z = x.cross(y); o = e - y * .25; cam = Matrix(((x.x, y.x, z.x, o.x), (x.y, y.y, z.y, o.y), (x.z, y.z, z.z, o.z), (0, 0, 0, 1)))
    else: cam = (Matrix.Translation(EYE[kind]) @ Euler((rad(1), 0, rad(1.5))).to_matrix().to_4x4()).inverted()
    shown = []
    for q in ('clip', 'round'):
        if q in w.ob: w.ob[q].hide_render = q not in names
    for n in names:
        shown.append(w.show(n)); side, H, _ = w.hands[n]; S, E, W = arm(side, H, cam, None); b = MB(); b.tube([S[:], E[:], (E + (W - E) * .5)[:], W[:]], [.058, .052, .047, .037], 'cloth_smock', 20); shown.append(b.obj('sl', None))
    for m in bpy.data.materials:
        nm = m.name.split('.')[0]
        if nm in PAINT: m.use_nodes = True; p = m.node_tree.nodes.get('Principled BSDF'); d = PAINT[nm]; p and (setattr(p.inputs['Base Color'], 'default_value', (*d['c'], 1)), setattr(p.inputs['Metallic'], 'default_value', 1.0 if d['k'] == 'metal' else 0), setattr(p.inputs['Roughness'], 'default_value', d['r']))
    E_ = cam.translation; t = cam @ V((0, 1, 0)); lens = 21.6 if not aim else 30
    if out.endswith('s.png'): c = sum((w.hands[n][1].translation for n in names), V((0, 0, 0))) / len(names); E_ = c + V((-.55, .25, .12)) if names[-1] in ('fore', 'mag') else c + V((.5, .3, .15)); t = c; lens = 45
    shot(out, E_[:], t[:], res, lens, samples=6, sky=1.0, sun=3, sunrot=(50, 0, -40)); [bpy.data.objects.remove(o) for o in shown]
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; k = a[0]; w = Work(k); WEAPONS[k](w); json.dump(w.out, open(os.path.join(PREV, f'grips_{k}.json'), 'w'))
    kind = 'pistol' if k in ('l35', 'tt33') else 'l39' if k in ('l39', 'ptrd') else 'lmg' if k in ('ls26', 'dp27') else 'smg' if k in ('suomi', 'ppd', 'ppsh') else 'rifle'
    for i, v in enumerate(a[1:]): n = v.split('+'); look(w, [q for q in n if q not in ('aim', 'side')], os.path.join(PREV, f'hold_{k}_{i}' + ('s' if 'side' in n else '') + '.png'), kind, 'aim' in n)
