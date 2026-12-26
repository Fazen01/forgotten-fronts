"""Gloved hands with finger joints, sleeves, and a solver that closes the fingers round whatever they hold.
Right hand at rest: wrist at the origin, fingers along +Y, palm facing -Z, thumb towards -X. The left hand is the mirror image.
Run: blender -b --factory-startup -P tools/blender/hands.py -- arms_fi|arms_su"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from gunkit import *
from mathutils import noise
PALM = .055; THICK = .0165
def nz(x, y=0.0, z=0.0): return noise.noise(V((x, y, z)))
FINGERS = [  # joint position, lengths, radii, sideways spread at rest (degrees)
    ((-.0325, .0900, .0005), (.0440, .0270, .0230), (.0118, .0108, .0098), 4), ((-.0105, .0950, .0020), (.0490, .0310, .0240), (.0121, .0111, .0100), 1), ((.0115, .0900, .0010), (.0450, .0290, .0230), (.0117, .0107, .0097), -2), ((.0320, .0810, -.0020), (.0360, .0220, .0200), (.0106, .0097, .0089), -6)]
TB = V((-.0240, .0200, -.0080)); TD = V((-.66, .70, -.27)).normalized(); TL = (.0430, .0350, .0290); TR = (.0150, .0132, .0118); TM = V((.62, .10, -.78)); TM = (TM - TD * TM.dot(TD)).normalized(); TX = TD.cross(-TM).normalized(); TZ = -TM  # thumb: base, direction, lengths, radii, way it bends, axes
NAMES = ['hand'] + [f'{f}{i}' for f in 'imrp' for i in (1, 2, 3)] + ['t1', 't2', 't3', 'fore', 'upper']; ELBOW = V((0, -.275, 0)); SHOULDER = V((0, -.56, 0))
def rest():
    """Joint name -> (parent, start, end, radius)."""
    J = {'hand': (None, V((0, 0, 0)), V((0, .06, 0)), .03)}
    for f, (p, L, r, sp) in zip('imrp', FINGERS):
        d = V((-math.sin(rad(sp)), math.cos(rad(sp)), 0)); a = V(p); par = 'hand'
        for i in range(3): e = a + d * L[i]; J[f'{f}{i + 1}'] = (par, a, e, r[i]); par = f'{f}{i + 1}'; a = e
    a = TB; par = 'hand'
    for i in range(3): e = a + TD * TL[i]; J[f't{i + 1}'] = (par, a, e, TR[i]); par = f't{i + 1}'; a = e
    J['fore'] = ('hand', V((0, -.02, 0)), ELBOW, .045); J['upper'] = ('fore', ELBOW, SHOULDER, .06); return J
REST = rest()
def rot(axis, deg): return Matrix.Rotation(rad(deg), 4, axis)
def pose_mats(pose):
    """20 angles: index, middle, ring, little = (bend 1, 2, 3, spread); thumb = (bend 1, swing, bend 2, bend 3). Right hand space."""
    M = {'hand': I4()}; k = 0
    for f in 'imrp':
        a, b, c, s = pose[k:k + 4]; k += 4
        for i, q in enumerate((a, b, c)): par, st, *_ = REST[f'{f}{i + 1}']; R_ = rot(V((1, 0, 0)), -q); R_ = rot(V((0, 0, 1)), s) @ R_ if i == 0 else R_; M[f'{f}{i + 1}'] = M[par] @ Matrix.Translation(st) @ R_ @ Matrix.Translation(-st)
    a, sw, b, c = pose[16:20]
    for i, q in enumerate((a, b, c)): par, st, *_ = REST[f't{i + 1}']; R_ = rot(TX, -q); R_ = rot(TZ, sw) @ R_ if i == 0 else R_; M[f't{i + 1}'] = M[par] @ Matrix.Translation(st) @ R_ @ Matrix.Translation(-st)
    M['fore'] = M['upper'] = I4(); return M
def I4(): return Matrix.Identity(4)
MIR = Matrix.Diagonal((-1, 1, 1, 1))
def frame(side, C, F, N):
    """Hand matrix from the touching point, the way the fingers point and the way the palm faces."""
    y = V(F).normalized(); z = -V(N); z = (z - y * z.dot(y)).normalized(); x = y.cross(z); o = V(C) - y * PALM + z * THICK; return Matrix(((x.x, y.x, z.x, o.x), (x.y, y.y, z.y, o.y), (x.z, y.z, z.z, o.z), (0, 0, 0, 1)))
def tree(obs):
    v, f = [], []
    for o in obs: n = len(v); M = o.matrix_world; v += [M @ p.co for p in o.data.vertices]; f += [tuple(i + n for i in q.vertices) for q in o.data.polygons]
    return BVHTree.FromPolygons(v, f)
def solve(bvh, H, side, tight=.86, maxes=(82, 100, 62), index=None, thumb=None, spread=(0, 0, 0, 0), swing=0, curl=None):
    """Close each finger until it touches. index or thumb: fixed angles instead."""
    S = H @ (MIR if side == 'L' else I4()); pose = [8, 8, 5, spread[0], 8, 8, 5, spread[1], 8, 8, 5, spread[2], 8, 8, 5, spread[3], 5, swing, 5, 5]
    def hit(names, k=tight):
        M = pose_mats(pose)
        for n in names:
            _, a, b, r = REST[n]
            for t in (.25, .5, .75, 1.0):
                p = S @ M[n] @ (a + (b - a) * t); q = bvh.find_nearest(p, r * 3)
                if q[0] is not None and (q[3] < r * k or (p - q[0]).dot(q[1]) < 0): return True
        return False
    for k, f in enumerate('imrp'):
        if f == 'i' and index: pose[0:3] = index; continue
        for j in range(3):
            i = k * 4 + j; lim = maxes[j] if not curl else curl[j]
            while pose[i] < lim and not hit([f'{f}{q}' for q in range(j + 1, 4)] if j < 2 else [f'{f}3']): pose[i] += 3
            if pose[i] > 8: pose[i] -= 2
        pose[k * 4 + 2] = max(pose[k * 4 + 2], pose[k * 4 + 1] * .35)
    if thumb: pose[16:20] = thumb
    else:
        for i, lim, names in ((16, 45, ('t1', 't2', 't3')), (18, 50, ('t2', 't3')), (19, 60, ('t3',))):
            while pose[i] < lim and not hit(names): pose[i] += 3
    return [round(x, 1) for x in pose]
def weights(P):
    """Which joints move each point, up to four."""
    n = len(P); D = np.zeros((n, len(NAMES)))
    for j, name in enumerate(NAMES):
        _, a, b, r = REST[name]; a, b = np.array(a), np.array(b)
        if name == 'hand': a, b = np.array((0, .0, 0)), np.array((0, .078, 0)); r = .040
        ab = b - a; t = np.clip((P - a) @ ab / (ab @ ab), 0, 1); d = np.linalg.norm(P - (a + t[:, None] * ab), axis=1) / (r * 1.0); D[:, j] = 1 / np.maximum(d, .15) ** 7
    y = P[:, 1]; hand = [i for i, q in enumerate(NAMES) if q not in ('fore', 'upper')]; D[np.ix_(y < -.03, hand)] = 0; D[y > .03, NAMES.index('fore')] = 0; D[y > -.1, NAMES.index('upper')] = 0
    k = np.clip((.012 - y) / .05, 0, 1); near = (y > -.045) & (y < .02); D[near] = 0; D[near, 0] = 1 - k[near]; D[near, NAMES.index('fore')] = k[near]; e = np.abs(y - ELBOW.y) < .07; t = np.clip((ELBOW.y + .07 - y) / .14, 0, 1); D[e] = 0; D[e, NAMES.index('fore')] = 1 - t[e]; D[e, NAMES.index('upper')] = t[e]; lo = y < ELBOW.y - .07; D[lo] = 0; D[lo, NAMES.index('upper')] = 1; mid = (y <= -.045) & (y >= ELBOW.y + .07); D[mid] = 0; D[mid, NAMES.index('fore')] = 1
    I = np.argsort(-D, axis=1)[:, :4]; W = np.take_along_axis(D, I, 1); W /= W.sum(1, keepdims=True); W[W < .03] = 0; W /= W.sum(1, keepdims=True); return I, W
def glove():
    """One soft shape grown together from palm, finger and thumb pieces."""
    b = MB(); q = lambda y, zt, zb, w, x=0: [(x + abs(math.cos(a)) ** .8 * math.copysign(1, math.cos(a)) * w, y, (zt + zb) / 2 + abs(math.sin(a)) ** .85 * math.copysign(1, math.sin(a)) * (zt - zb) / 2) for a in np.linspace(0, 6.283, 25)[:-1]]
    b.loft([q(-.045, .026, -.026, .034), q(-.02, .0235, -.0235, .0315), q(.0, .0215, -.0215, .0325), q(.03, .0195, -.0205, .0385), q(.06, .0175, -.0175, .0425), q(.085, .0150, -.0145, .0425, -.0005), q(.098, .0115, -.0105, .0365, -.001)], 'g')
    b.sphere((-.0215, .034, -.0130), .0205, 'g', 16, 10, scale=(1, 1.45, .85)); b.sphere((.0235, .030, -.0105), .0180, 'g', 16, 10, scale=(1, 1.6, .85))
    for n, (par, a, e, r) in REST.items():
        if n in ('hand', 'fore', 'upper'): continue
        L = (e - a); r2 = {'1': r * .95, '2': r * .94, '3': r * .84}[n[1]]; b.tube([(a + L * t)[:] for t in (0, .5, 1)], [r, (r + r2) / 2 * .97, r2], 'g', 14); b.sphere(a[:], r * 1.05, 'g', 14, 10); b.sphere(e[:], r2 * (1.0 if n[1] == '3' else 1.02), 'g', 14, 10)
    for i in range(3): p, s = V(FINGERS[i][0]), V(FINGERS[i + 1][0]); b.sphere(((p + s) / 2 + V((0, .002, 0)))[:], .0105, 'g', 12, 8)
    o = b.obj('hand', None); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .0015; m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 7; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = .115; only(o)
    for k in 'rsd': bpy.ops.object.modifier_apply(modifier=k)
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o
def bare(level=1):
    """The same hand without a glove: slimmer, with knuckles, creases in the palm and nails."""
    o = glove(); d = o.modifiers.new('s', 'SUBSURF'); d.levels = max(1, level); only(o); (bpy.ops.object.modifier_apply(modifier='s') if level else o.modifiers.remove(d)); n = len(o.data.vertices); P = np.zeros(n * 3, np.float32); o.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3); N = np.zeros(n * 3, np.float32); o.data.vertices.foreach_get('normal', N); N = N.reshape(-1, 3); k = np.full(n, -.0013, np.float32); col = np.ones((n, 4), np.float32); col[:, :3] = BARE; up = N[:, 2]
    def near(p, r): return np.exp(-np.sum((P - np.array(p)) ** 2, 1) / r ** 2)
    def mix(c, w): w = np.clip(w, 0, 1)[:, None]; col[:, :3] = col[:, :3] * (1 - w) + np.array(c) * w
    mix((.50, .205, .150), .55 * np.clip(-up, 0, 1) * (P[:, 1] > .0)); wr = np.clip((.02 - P[:, 1]) / .05, 0, 1); k -= .0016 * wr
    for f in 'imrpt':
        for i in (1, 2, 3):
            _, a, b, r = REST[f'{f}{i}']; a, b = np.array(a), np.array(b); ax = (b - a) / np.linalg.norm(b - a); back = np.array((0, 0, 1.)) if f != 't' else np.array(TZ); w = near(a + back * r * .7, r * .9); k += w * (.0011 if i == 1 else .0008) * (up > -.2 if f != 't' else 1); mix((.46, .165, .115), w * .55)
            if i > 1 or f == 't': s = (P - a) @ ax; m = np.linalg.norm(P - a, axis=1) < r * 1.7; under = (N @ back) < -.1; k -= .0009 * np.exp(-(s / .0011) ** 2) * m * under; mix((.30, .105, .075), .55 * np.exp(-(s / .0014) ** 2) * m * under); mix((.33, .125, .090), .4 * (np.exp(-((s - .002) / .0008) ** 2) + np.exp(-((s + .002) / .0008) ** 2)) * m * ((N @ back) > .45))
        _, a, b, r = REST[f'{f}3']; a, b = np.array(a), np.array(b); ax = (b - a) / np.linalg.norm(b - a); back = np.array((0, 0, 1.)) if f != 't' else np.array(TZ); side = np.cross(ax, back); s = (P - b) @ ax; t = (P - b) @ side; nail = (np.abs(t) < r * .62) & (s > -r * .55) & (s < r * .78) & ((N @ back) > .35); rim = (np.abs(t) < r * .74) & (s > -r * .72) & (s < r * .92) & ((N @ back) > .25) & ~nail; mix((.58, .36, .29), nail * .9); mix((.27, .115, .085), rim * .45); k -= nail * .0004
    for a, b in (((-.034, .058, -.02), (.018, .072, -.02)), ((-.030, .050, -.02), (.024, .040, -.02)), ((-.012, .015, -.025), (-.004, .058, -.02))):
        a, b = np.array(a), np.array(b); t = np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); q = (P - a - t[:, None] * (b - a)); w = np.exp(-(np.hypot(q[:, 0], q[:, 1]) / .0014) ** 2) * (up < -.3); k -= .0009 * w; mix((.30, .11, .08), .5 * w)
    for q in range(4): p = FINGERS[q][0]; t = np.clip((P[:, 1] - .015) / (p[1] - .015), 0, 1); w = np.exp(-((P[:, 0] - p[0] * (.55 + .45 * t)) / .0028) ** 2) * (up > .5) * (P[:, 1] > .02) * (P[:, 1] < .088); k += .0007 * w
    n1 = np.array([nz(*(p * 55)) for p in P]); mix((.52, .20, .145), .28 * np.clip(n1, 0, 1)); mix((.085, .062, .045), .30 * np.clip(np.array([nz(*(p * 34 + 5)) for p in P]) - .15, 0, 1) * 2); P += N * k[:, None]; o.data.vertices.foreach_set('co', P.ravel()); a = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', col.ravel()); o.data.update(); return o
BARE = (.43, .235, .160)
def skin(o):
    """Paint for the fine hand: its own colours, pores and small lines, warmer in the folds."""
    m = bpy.data.materials.new('bareskin'); b = NB(m); P = b.n('NewGeometry').outputs['Position']; col = b.n('VertexColor', {'layer_name': 'Col'}).outputs[0]; ao = b.n('AmbientOcclusion', {'samples': 12, 'only_local': True}, Distance=.012).outputs[1]; n1 = b.noise(P, 120, 4); pore = b.noise(P, 1600, 2); vo = b.step(b.n('TexVoronoi', {'feature': 'DISTANCE_TO_EDGE'}, Vector=b.n('Mapping', None, Vector=P, Scale=(1, .55, 1)), Scale=700).outputs[0], 0, .10); hair = b.step(b.noise(P, 420, 2, scale=(1, .18, 1)), .66, .72)
    col = b.mix(1.0, col, b.mix(n1, (.80, .75, .72), (1.18, 1.18, 1.17)), 'MULTIPLY'); col = b.mix(b.m('MULTIPLY', b.m('SUBTRACT', 1.0, b.step(ao, .35, .95)), .75), col, (.20, .062, .042)); col = b.mix(b.m('MULTIPLY', b.m('SUBTRACT', 1.0, vo), .13), col, (.22, .09, .06)); col = b.mix(b.m('MULTIPLY', hair, .10), col, (.14, .08, .05)); H_ = b.m('ADD', b.m('MULTIPLY', vo, .55), b.m('MULTIPLY', pore, .4)); nrm = b.n('Bump', None, Strength=.38, Distance=.0005, Height=H_); em = b.n('Emission'); b.n('OutputMaterial', None, Surface=em); orm = b.n('CombineColor', None, i0=b.step(ao, -.15, .95), i1=b.m('ADD', .50, b.m('MULTIPLY', b.m('SUBTRACT', pore, .5), .25)), i2=0.0); lk = b.t.links
    def use(what):
        if what == 'normal': p = b.t.nodes.get('pp') or b.n('BsdfPrincipled', {'name': 'pp'}); lk.new(nrm.outputs[0], p.inputs['Normal']); lk.new(p.outputs[0], b.t.nodes['Material Output'].inputs[0])
        else: lk.new(col if what == 'color' else orm.outputs[0], em.inputs[0]); lk.new(em.outputs[0], b.t.nodes['Material Output'].inputs[0])
    o.data.materials.clear(); o.data.materials.append(m); return use
def onto(g, hi, lo):
    """Lay the fine hand's colours and bumps over the light hand's part of the finished textures."""
    use = skin(hi); sc = bpy.context.scene; sc.render.bake.margin = 6; tm = bpy.data.materials.new('target'); tm.use_nodes = True; tn = tm.node_tree.nodes.new('ShaderNodeTexImage'); tm.node_tree.nodes.active = tn; was = lo.material_slots[0].material; lo.material_slots[0].material = tm
    for q in g.meshes(): q.hide_render = q != lo
    for what in ('color', 'orm', 'normal'): im = g.info[what]; tn.image = im; use(what); only([hi, lo]); bpy.context.view_layer.objects.active = lo; bpy.ops.object.bake(type='NORMAL' if what == 'normal' else 'EMIT', use_selected_to_active=True, cage_extrusion=.0016, max_ray_distance=.0040, margin=6, use_clear=False); im.save()
    lo.material_slots[0].material = was; hi.hide_render = True
    for q in g.meshes(): q.hide_render = False
def sleeve(kind):
    """Forearm and upper arm in one cloth tube with folds, open end tucked under the cuff."""
    b = MB(); ys = [-.006, -.010, -.014, -.030, -.040] + list(np.arange(-.055, -.57, -.013)); R_ = []; seg = 36
    for i, y in enumerate(ys):
        t = -y; base = .0385 + .020 * min(1, t / .16) + .012 * min(1, max(0, t - .16) / .15); base *= {0: .86, 1: .97, 2: 1.0}.get(i, 1); ring = []
        for k in range(seg):
            a = 6.283 * k / seg; fold = nz(a * 1.0 + 1.3 * math.sin(t * 9), t * 26) * .0042 * min(1, t / .05) + nz(math.cos(a) * 3.1, t * 60 + math.sin(a) * 2) * .0022
            if kind == 'fi44': base2 = base * (.90 + .05 * min(1, t / .1)) + (.0030 if t < .088 else 0) - .0025 * math.exp(-((t - .0885) / .003) ** 2); fold = fold * (.45 if t < .088 else 1.15)
            elif kind == 'su44': base2 = base * (.86 if t < .050 else .86 + .20 * min(1, (t - .050) / .035)); fold = fold * (.3 if t < .050 else 1.3) + .0026 * math.sin(a * 13) * math.exp(-((t - .066) / .016) ** 2) * (t > .050) - .002 * math.exp(-((t - .052) / .003) ** 2)
            elif kind in SLEEVES:  # cuff: where it is sewn, how wide, how loose above it
                at, wide, loose, gath = SLEEVES[kind]; base2 = base * (wide if t < at else wide + loose * min(1, (t - at) / .04)) + (.0028 if t < at else 0) - .0025 * math.exp(-((t - at) / .003) ** 2); fold = fold * (.4 if t < at else 1.3) + gath * math.sin(a * 13) * math.exp(-((t - at - .015) / .016) ** 2) * (t > at)
            elif kind == 'smock': fold += .0022 * math.sin(a * 11) * math.exp(-((t - .035) / .03) ** 2); base2 = base * (1 + .10 * math.exp(-((t - .075) / .035) ** 2)) * (.93 if .012 < t < .035 else 1)
            else: fold = fold * .7 + .0040 * abs(math.sin(a * 4.5)) ** .6 - .0022; base2 = base * 1.04 * (.95 if .034 < t < .045 else 1)
            r = base2 + fold; ring.append((math.cos(a) * r, y, math.sin(a) * r * .92))
        R_.append(ring)
    b.loft(R_, 'cloth_' + kind, True, False); return b
# sleeves of the later armies: cuff seam, width, looseness above it, gathers
SLEEVES = {'us': (.030, .98, .10, .0008), 'jp': (.075, .90, .12, .0020)}; SKINS = {'jp': (.420, .238, .150)}
PAINT.update(hand_us=dict(k='flat', c=BARE, r=.5, w=0), hand_jp=dict(k='flat', c=SKINS['jp'], r=.5, w=0), cloth_us=dict(k='cloth', c=(.146, .170, .104), r=.95, s=470, w=0), cloth_jp=dict(k='cloth', c=(.300, .222, .092), r=.95, s=620, w=0))
PAINT.update(hand_fi44=dict(k='flat', c=BARE, r=.5, w=0), hand_su44=dict(k='flat', c=BARE, r=.5, w=0), cloth_fi44=dict(k='cloth', c=(.150, .158, .142), r=.95, s=560, w=0), cloth_su44=dict(k='cloth', c=(.190, .158, .080), r=.95, s=640, w=0), glove_fi=dict(k='knit', c=(.150, .150, .152), r=.96, w=0), glove_su=dict(k='leather', c=(.085, .047, .026), r=.6, w=.5), cloth_smock=dict(k='cloth', c=(.72, .73, .74), r=.95, s=620, w=0), cloth_quilt=dict(k='cloth', c=(.205, .175, .095), r=.96, s=560, w=0))
def posed(ob, pose, H, side, name='posed'):
    """Copy of the glove bent into a pose, for pictures."""
    n = len(ob.data.vertices); P = np.zeros(n * 3, np.float32); ob.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3); I, W = weights(P); M = pose_mats(pose); A = np.array([np.array((H @ (MIR if side == 'L' else I4())) @ M[k]) for k in NAMES]); Q = np.concatenate([P, np.ones((n, 1))], 1); O = np.einsum('nk,nkij,nj->ni', W, A[I], Q)[:, :3]; q = ob.copy(); q.data = ob.data.copy(); q.name = name; q.data.vertices.foreach_set('co', O.astype(np.float32).ravel()); q.matrix_world = I4(); bpy.context.scene.collection.objects.link(q)
    if side == 'L': q.data.flip_normals()
    q.data.update(); return q
if __name__ == '__main__':
    k = sys.argv[sys.argv.index('--') + 1]; g = Gun(k, 1024); s44 = k.endswith('44') or k[5:] in SLEEVES; BARE = SKINS.get(k[5:], BARE); o = bare(0) if s44 else glove(); o.name = 'hand'; [o.data.color_attributes.remove(q) for q in list(o.data.color_attributes)]; o.data.materials.clear(); o.data.materials.append(material('hand_' + k[5:] if s44 else 'glove_' + k[5:])); g.obs['hand'] = o; g.weight['hand'] = 1.5; g.part('sleeve', sleeve(k[5:] if s44 else 'smock' if k == 'arms_fi' else 'quilt'), weight=1.0)
    for ob in g.meshes():
        n = len(ob.data.vertices); P = np.zeros(n * 3, np.float32); ob.data.vertices.foreach_get('co', P); I, W = weights(P.reshape(-1, 3))
        for nm, arr in (('_ji', I), ('_jw', W)): a = ob.data.attributes.new(nm, 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', arr.astype(np.float32).ravel())
    conv = lambda p: [round(p.x, 5), round(p.z, 5), round(-p.y, 5)]; o['rig'] = json.dumps({'names': NAMES, 'parents': [NAMES.index(REST[n][0]) if REST[n][0] else -1 for n in NAMES], 'at': [conv(REST[n][1]) for n in NAMES], 'thumbX': conv(TX), 'thumbZ': conv(TZ), 'elbow': conv(ELBOW), 'shoulder': conv(SHOULDER)})
    print('hand verts', len(o.data.vertices)); 
    if FAST: [setattr(x, 'hide_render', True) for x in ()]; g.preview([((.25, .35, .35), (0, .02, 0), 50, (900, 700)), ((-.3, .30, -.3), (0, .02, 0), 50, (900, 700))]); sys.exit()
    g.bake()
    if s44: hi = bare(2); hi.name = 'fine'; onto(g, hi, o)
    g.preview([((.25, .35, .35), (0, .02, 0), 50, (900, 700)), ((-.3, .30, -.3), (0, .02, 0), 50, (900, 700))])
    only(g.meshes()); bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, k + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_materials='NONE', export_extras=True, export_vertex_color='NONE', export_attributes=True); print('wrote', k)
