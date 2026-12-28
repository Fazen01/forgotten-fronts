"""The arms you see in first person, second generation: the hand from hand2.py and a sleeve that was really pushed together as cloth.
Run: blender -b --factory-startup -P tools/blender/arms2.py -- us [look]   look = only pictures, no textures"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from hand2 import *
NEW = os.path.join(ROOT, 'public', 'assets', 'guns_new'); os.makedirs(NEW, exist_ok=True)
# cloth: c colour, weave = lines per metre of the weave, twill, stiff = how it folds, long = how much too long the sleeve is; cuff: at = its width, wide = half its width across, band
KIT = {
    'us': dict(tone='light', c=(.140, .160, .098), weave=900, twill=2, stiff=130, long=1.2, twist=10, cuff=dict(at=.034, wide=.0365, thick=.0016, button=(.045, .060, .036)), seed=1),
    'jp': dict(tone='east', c=(.285, .222, .102), weave=1000, twill=0, stiff=75, long=1.24, twist=-13, cuff=dict(at=.040, wide=.0355, thick=.0014, button=(.16, .115, .055)), seed=2),
    'fi44': dict(tone='light', c=(.158, .162, .143), weave=850, twill=1, stiff=170, long=1.19, twist=9, cuff=dict(at=.045, wide=.0360, thick=.0017, button=(.10, .10, .095)), seed=3),
    'su44': dict(tone='light', c=(.205, .168, .088), weave=950, twill=0, stiff=85, long=1.24, twist=-12, cuff=dict(at=.048, wide=.0345, thick=.0014, button=(.075, .070, .036)), seed=4),
    # winter 1939: grey knitted gloves under a white smock; leather gloves under a quilted jacket
    'fi': dict(glove='knit', fat=.0019, c=(.66, .67, .69), weave=900, twill=0, stiff=80, long=1.22, twist=11, cuff=dict(at=.020, back=.026, wide=.0375, thick=.0015, button=(.62, .62, .60)), seed=5),
    'su': dict(glove='leather', fat=.0011, c=(.215, .185, .105), weave=800, twill=0, stiff=210, long=1.13, twist=8, quilt=9, cuff=dict(at=.030, back=.014, wide=.0385, thick=.0028, button=(.05, .045, .035)), seed=6),
    # Germany, winter 1942: wool gloves under the wide sleeve of a greatcoat; autumn 1944: bare hands and a field-grey tunic; USA 1944: the olive field jacket
    'de': dict(glove='knit', wool=(.112, .122, .112), fat=.0019, c=(.128, .142, .118), weave=700, twill=1, stiff=230, long=1.14, twist=7, cuff=dict(at=.062, back=.012, wide=.0420, thick=.0030, button=(.11, .11, .10)), seed=7),
    'de44': dict(tone='light', c=(.120, .134, .108), weave=850, twill=1, stiff=165, long=1.19, twist=-10, cuff=dict(at=.046, wide=.0362, thick=.0018, button=(.085, .09, .08)), seed=8),
    'cn': dict(tone='east', c=(.150, .180, .208), weave=1000, twill=0, stiff=80, long=1.25, twist=12, cuff=dict(at=.036, wide=.0350, thick=.0014, button=(.040, .046, .055)), seed=10),  # China 1937: blue-grey cotton
    # Tunisia 1943: British shirt rolled up above the elbow, so the whole forearm is bare; Italian desert jacket
    'uk': dict(bare=True, tone='sun', c=(.330, .250, .130), weave=900, twill=1, stiff=120, long=1.16, twist=6, cuff=dict(at=.050, back=.330, wide=.0560, thick=.0048), seed=11),
    # the far north, 1944: a long sleeve of thick brown wool with a wide cuff
    'ukn': dict(tone='light', c=(.128, .100, .055), weave=620, twill=1, stiff=190, long=1.18, twist=8, cuff=dict(at=.046, wide=.0368, thick=.0021, button=(.060, .045, .028)), seed=14),
    'it': dict(tone='sun', c=(.262, .228, .132), weave=900, twill=1, stiff=130, long=1.21, twist=-11, cuff=dict(at=.044, wide=.0362, thick=.0017, button=(.11, .085, .05)), seed=12),
    # Egypt 1942: olive cotton bleached by the sun
    'de42': dict(tone='sun', c=(.268, .262, .152), weave=950, twill=1, stiff=125, long=1.21, twist=10, cuff=dict(at=.045, wide=.0362, thick=.0018, button=(.13, .12, .08)), seed=13),
    'uk45': dict(tone='light', c=(.158, .121, .067), weave=620, twill=1, stiff=190, long=1.18, twist=8, cuff=dict(at=.040, wide=.0364, thick=.0022, button=(.085, .062, .034)), seed=13),  # Holland 1945: rough brown wool
    'us44': dict(tone='light', c=(.120, .124, .066), weave=1000, twill=0, stiff=120, long=1.20, twist=9, cuff=dict(at=.030, wide=.0360, thick=.0015, button=(.060, .052, .030)), seed=9),
}
def noise1(a, b, c=0.0): return noise.noise(V((a, b, c)))
def garment(k, rows=104, seg=64, frames=46):
    """A cloth tube, too long for the arm, pushed up it until it folds by itself. Returns the points as a grid, rows from the cuff to the shoulder."""
    d = KIT[k]; cf = d['cuff']; sc = bpy.context.scene; random.seed(d['seed']); y0, y1 = -.012 - cf.get('back', 0) - cf['at'] + .004, -.585; L = (y0 - y1) * d['long']
    rad_ = spl([0, .03, .10, .30], [cf['wide'] * 1000 + 2, cf['wide'] * 1000 + 6, 66, 78]) if d.get('bare') else spl([0, .015, .06, .16, .26, .36, .56], [cf['wide'] * 1000 * .985, cf['wide'] * 1000 + 3.5, cf['wide'] * 1000 + 11, 57, 60, 66, 78]); P = []
    for i in range(rows):
        s = L * i / (rows - 1); r = float(rad_(s / d['long'])) * mm
        for j in range(seg): a = 2 * math.pi * j / seg; q = r * (1 + .035 * noise1(math.cos(a) * 1.3 + d['seed'] * 7, s * 16, math.sin(a) * 1.3)); P.append((math.cos(a) * q, y0 - s, math.sin(a) * q * .93))
    F_ = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(rows - 1) for j in range(seg)]; me = bpy.data.meshes.new('cloth'); me.from_pydata(P, [], F_); me.update(); o = bpy.data.objects.new('cloth', me); sc.collection.objects.link(o); o.shape_key_add(name='Basis'); sk = o.shape_key_add(name='push'); tw = rad(d['twist'])
    for i in range(rows):
        t = i / (rows - 1); c_, s_ = math.cos(tw * t), math.sin(tw * t)
        for j in range(seg): x, y, z = P[i * seg + j]; sk.data[i * seg + j].co = (x * c_ - z * s_, y0 - (y0 - y1) * t, x * s_ + z * c_)
    sk.value = 0; sk.keyframe_insert('value', frame=1); sk.value = 1; sk.keyframe_insert('value', frame=frames - 12)
    g = o.vertex_groups.new(name='pin'); g.add(list(range(seg * 2)) + list(range((rows - 2) * seg, rows * seg)), 1.0, 'REPLACE'); m = o.modifiers.new('cl', 'CLOTH'); s = m.settings; s.quality = 7; s.mass = .25; s.tension_stiffness = s.compression_stiffness = 22; s.shear_stiffness = 6; s.bending_stiffness = d['stiff']; s.bending_model = 'ANGULAR'; s.tension_damping = s.compression_damping = 8; s.bending_damping = 2.0; s.air_damping = 3; s.vertex_group_mass = 'pin'; m.collision_settings.collision_quality = 3; m.collision_settings.distance_min = .0018; m.collision_settings.use_self_collision = True; m.collision_settings.self_distance_min = .0016; m.point_cache.frame_start = 1; m.point_cache.frame_end = frames
    b = MB(); aw = spl([-.62, -.45, -.31, -.27, -.2, -.12, -.06, -.02], [60, 55, 45, 44, 44.5, 38.5, 32, 29]); b.loft([[(math.cos(a) * float(aw(y)) * mm, y, math.sin(a) * float(aw(y)) * mm * .92) for a in np.linspace(0, 2 * math.pi, 41)[:-1]] for y in np.linspace(-.02, -.64, 50)], 'g'); arm = b.obj('arm', None); arm.modifiers.new('c', 'COLLISION'); arm.collision.thickness_outer = .0015; arm.collision.cloth_friction = 12
    sc.gravity = (0, 0, -3.0); sc.frame_start = 1; sc.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = np.array([v.co[:] for v in e.data.vertices], np.float32); bpy.data.objects.remove(o); bpy.data.objects.remove(arm); G = q.reshape(rows, seg, 3); K_ = G.copy(); K_[1:-1] = (G[:-2] + 2 * G[1:-1] + G[2:]) / 4; return (np.roll(K_, 1, 1) + 2 * K_ + np.roll(K_, -1, 1)) / 4  # the threads of the grid itself must not show
def tube(name, G, inner=None):
    """Grid of rings to a mesh; uv = along and round, so the weave can follow the cloth."""
    r, s = G.shape[:2]; me = bpy.data.meshes.new(name); me.from_pydata(G.reshape(-1, 3).tolist(), [], [(i * s + j, i * s + (j + 1) % s, (i + 1) * s + (j + 1) % s, (i + 1) * s + j) for i in range(r - 1) for j in range(s)]); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if sum(p.normal.dot(V((p.center.x, 0, p.center.z))) * p.area for p in me.polygons) < 0: me.flip_normals()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return o
def finer(G, k):
    """In between the rows and round the ring, softly."""
    def up(A, wrap):
        n = len(A); t = np.arange((n if wrap else n - 1) * k + (0 if wrap else 1)) / k; i = t.astype(int); f = (t - i)[:, None, None]; g = lambda j: A[(i + j) % n] if wrap else A[np.clip(i + j, 0, n - 1)]; a, b, c, d = g(-1), g(0), g(1), g(2); return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
    return up(up(G, False).transpose(1, 0, 2), True).transpose(1, 0, 2).astype(np.float32)
def put(o, name, vals):
    a = o.data.color_attributes.new(name, 'FLOAT_COLOR', 'POINT'); v = np.ones((len(vals[0]), 4), np.float32)
    for i, q in enumerate(vals): v[:, i] = q
    a.data.foreach_set('color', v.ravel())
def dress(k):
    """Fine and light cloth of one arm: sleeve and cuff."""
    d = KIT[k]; cf = d['cuff']; f = os.path.join(PREV, f'cloth_{k}.npy'); G = np.load(f) if os.path.exists(f) and 'again' not in sys.argv else garment(k); np.save(f, G); rows, seg = G.shape[:2]
    if d.get('quilt'):  # cotton wool sewn in between two layers: fat channels along the arm
        c = G.mean(1, keepdims=True); o_ = unit(G - c); a_ = np.arange(seg) / seg; along = np.clip(np.arange(rows) / 5, 0, 1)[:, None]; G = G + o_ * ((np.abs(np.sin(a_ * math.pi * d['quilt'])) ** .55)[None, :] * along * .0065)[:, :, None]
    H = finer(G, 4); r, s = H.shape[:2]; hi = tube('sleeve_hi', H); a = np.tile(np.arange(s) / s, (r, 1)); st = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(H.mean(1), axis=0), axis=1))])[:, None] * d['long'] * np.ones((1, s)); per = np.linalg.norm(np.roll(H, -1, 1) - H, axis=2).sum(1)[:, None]; seam = np.abs(((a - .30 + .5) % 1) - .5) * per; seam = np.abs(((a * d['quilt'] + .5) % 1) - .5) / d['quilt'] * per if d.get('quilt') else seam
    put(hi, 'W', [st.ravel(), (a * .36).ravel(), np.clip(seam / .02, 0, 1).ravel()]); cut = int(rows * .50); step = 2; bare = d.get('bare'); lo1 = None if bare else tube('sleeve', G[:cut + 1:step][:, ::2]); lo2 = tube('upper', G[::4][:, ::2] if bare else G[(len(G[:cut + 1:step]) - 1) * step::4][:, ::4])
    # the cuff: a doubled band round the wrist with a button, not quite round
    def band(n, m, fat, inside=True):
        bk = cf.get('back', 0); t0, t1 = -.0085 - bk, -.012 - bk - cf['at']; R_ = []; prof = [(t0 - .006, -.0022), (t0 - .001, -.0018), (t0, -.0006), (t0 - .0006, .0004)] + [(t0 + (t1 - t0) * q, 0.0) for q in np.linspace(.05, .95, n)] + [(t1 + .0006, .0003), (t1, -.0006), (t1 + .001, -.0022)]
        if d.get('bare'): prof = [(t0 - .024, -.0150), (t0 - .010, -.0088), (t0 - .0030, -.0052), (t0 - .0004, -.0030), (t0 + .0006, -.0012), (t0 - .0004, .0)] + [(t0 + (t1 - t0) * q, .0006 * math.sin(q * 9.4)) for q in np.linspace(.05, .95, n)] + [(t1 - .0004, -.0004), (t1 + .0006, -.0020), (t1 + .004, -.0060)]  # rolled up in several turns, closed towards the arm
        for y, off in prof:
            ring = []
            for j in range(m):
                A = 2 * math.pi * j / m; lap = ((j / m - .62) % 1); over = .0011 * float(np.clip(lap / .006, 0, 1) * np.clip((.16 - lap) / .006, 0, 1)); wob = .0016 * noise1(math.cos(A) * 1.6 + d['seed'], y * 40, math.sin(A) * 1.6) + .0007 * noise1(math.cos(A) * 5, y * 150, math.sin(A) * 5); q = cf['wide'] + cf['thick'] + off + wob + over; ring.append((math.cos(A) * q, y, math.sin(A) * q * .93))
            R_.append(ring)
        return np.array(R_, np.float32)
    hb = band(44, 512, 1); hc = tube('cuff_hi', hb); r2, s2 = hb.shape[:2]; a2 = np.tile(np.arange(s2) / s2, (r2, 1)); y2 = hb[:, :, 1]; bk = cf.get('back', 0); e1 = np.abs(y2 + bk + .0085 + .0042); e2 = np.abs(y2 + bk + .012 + cf['at'] - .0042); e3 = np.abs((a2 - .62) % 1 - .012) * .235; stitch = np.minimum(np.minimum(e1, e2), e3)
    put(hc, 'W', [(y2 * -1).ravel(), (a2 * .235).ravel(), np.clip(stitch / .02, 0, 1).ravel()]); lb = band(5, 36, 1); lc = tube('cuff', lb)
    if d.get('bare'): return dict(hi=[(hi, [lo2]), (hc, [lc])], lo=[None, lo2, lc], button=None)
    bm = MB(); A = 2 * math.pi * .655; n = V((math.cos(A), 0, math.sin(A) / .93)).normalized(); yb = -.0085 - bk - cf['at'] * .52; d2 = np.linalg.norm(hb - np.array((math.cos(A) * .037, yb, math.sin(A) * .0345), np.float32), axis=2); near = hb[d2 < .0105]; c = V((math.cos(A) * .037, yb, math.sin(A) * .0345)); c += n * (max(V(p_.tolist()).dot(n) for p_ in near) - c.dot(n) + .0004);  # on top of the cloth, wherever that is
    Mx = Matrix.Translation(c) @ n.to_track_quat('Y', 'Z').to_matrix().to_4x4(); bm.lathe([(1e-5, .0010), (.0030, .0011), (.0046, .0019), (.0060, .0024), (.0067, .0019), (.0069, .0008), (.0067, -.0010)], 'button', 18, Mx, True, 'Y'); bt = bm.obj('button', None)
    return dict(hi=[(hi, [lo1, lo2]), (hc, [lc])], lo=[lo1, lo2, lc], button=bt)
def slices(base, n=96):
    """How far the skin is from the middle of the arm, all round, a slice every two millimetres; then the end of the hand dips under the forearm at a flat angle, so no edge shows."""
    P = arr(base); A = np.linspace(-math.pi, math.pi, n + 1)[:-1]; ys = np.arange(-.050, -.0701, -.002); out = []
    for y in ys:
        w = P[np.abs(P[:, 1] - y) < .0022]; a_ = np.arctan2(w[:, 2], w[:, 0]); r_ = np.hypot(w[:, 0], w[:, 2]); R = np.array([np.median(r_[np.abs(np.angle(np.exp(1j * (a_ - x)))) < .07]) for x in A])
        for _ in range(4): R = (np.roll(R, 1) + 2 * R + np.roll(R, -1)) / 4
        out.append(R)
    q = np.clip((-.050 - P[:, 1]) / .026, 0, 1); k = 1 - .0026 * q * q / np.maximum(np.hypot(P[:, 0], P[:, 2]), .01); P[:, 0] *= k; P[:, 2] *= k; base.data.vertices.foreach_set('co', P.astype(np.float32).ravel()); base.data.update(); return ys, np.array(out)
def forearm(base, tone, cut):
    """Bare forearm that goes on where the wrist of the hand ends: fine and light, with sunburn, dust and small hairs."""
    n = 96; A = np.linspace(-math.pi, math.pi, n + 1)[:-1]; ry, RR = cut
    ys = np.concatenate([np.linspace(-.050, -.078, 12), np.linspace(-.081, -.405, 100)]); aw = spl([-.62, -.45, -.36, -.30, -.27, -.23, -.17, -.12, -.075], [58, 53, 48, 45.5, 45.5, 46.0, 41.5, 35.5, 30.5]); G = np.zeros((len(ys), n, 3), np.float32)
    for i, y in enumerate(ys):
        R = np.array([np.interp(y, ry[::-1], RR[::-1, j]) for j in range(n)]); t = float(np.clip((-.062 - y) / .080, 0, 1)); t = t * t * (3 - 2 * t); f = float(aw(y)) * mm; x_ = f * (1 + .05 * np.cos(2 * A) + .030 * np.cos(A - .5) * math.exp(-((y + .22) / .07) ** 2)) * (1 - .045 * (1 + np.sin(A)) * math.exp(-((y + .285) / .03) ** 2)); r = R * (1 - t) + x_ * t - .0010 * float(np.clip((y + .060) / .010, 0, 1)); G[i] = np.stack([np.cos(A) * r, np.full(n, y), np.sin(A) * r], 1)
    hi = tube('fore_hi', finer(G, 3)); lo = tube('sleeve', G[::4][:, ::3]); P = arr(hi); T_ = TONES[tone]; col = np.ones((len(P), 4), np.float32); col[:, :3] = T_['c']; n1, n2, n3 = noises(P, 60), noises(P, 170, 9.), noises(P, 1500, 5., (1, .09, 1))
    def mix(c, w): w = np.clip(w, 0, 1)[:, None]; col[:, :3] = col[:, :3] * (1 - w) + np.array(c, np.float32) * w
    mix(T_['red'], .22 * np.clip(n1 + .1, 0, 1)); mix(T_['pale'], .25 * np.clip(-n1, 0, 1)); up = P[:, 2] / np.maximum(np.hypot(P[:, 0], P[:, 2]), 1e-4); y = P[:, 1]
    for x0, x1, amp in ((-.012, -.024, .5), (.013, .020, .4)): q = x0 + (x1 - x0) * np.clip((-.05 - y) / .17, 0, 1) + .0045 * np.sin(y * 52 + x0 * 90); mix(T_['vein'], amp * np.exp(-((P[:, 0] - q) / .0016) ** 2) * (up > .3) * np.clip((y + .26) / .06, 0, 1))
    mix((.150, .085, .045), .26 * np.clip((n3 - .34) * 4, 0, 1) * np.clip(up + .65, 0, 1) * np.clip((-.06 - y) / .05, 0, 1)); mix((.115, .080, .055), .25 * np.clip(n1 * 1.3 + n2 * .8 - .12, 0, 1)); mix((.400, .290, .175), .30 * np.clip(noises(P, 34, 21.) * 1.5 + .15, 0, 1)); col[:, 3] = 0
    a = hi.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', col.ravel()); return hi, lo
def fabric(k):
    """Cloth paint: weave that follows the thread, seams, stitches, fading on the folds and dirt in them."""
    d = KIT[k]; m = bpy.data.materials.new('cloth2'); b = NB(m); g = b.n('NewGeometry'); P = g.outputs['Position']; W = b.n('SeparateColor', None, i0=b.n('VertexColor', {'layer_name': 'W'}).outputs[0]).outputs; u, v, seam = W[0], W[1], W[2]; ao = b.n('AmbientOcclusion', {'samples': 16, 'only_local': False}, Distance=.022).outputs[1]; n1 = b.noise(P, 42, 4); n2 = b.noise(P, 520, 3); n3 = b.noise(P, 11, 3)
    f = d['weave'] * 6.283 / 1.6; A, B = b.m('MULTIPLY', u, f), b.m('MULTIPLY', v, f); s1 = b.m('SINE', b.m('ADD', A, b.m('MULTIPLY', n2, 1.2))); s2 = b.m('SINE', B)
    if d['twill']: zig = b.m('PINGPONG', b.m('MULTIPLY', v, 1.0), .0062) if d['twill'] == 2 else v; we = b.m('SINE', b.m('MULTIPLY', b.m('ADD', u, zig), f * .55)); H = b.m('ADD', b.m('MULTIPLY', we, .55), b.m('MULTIPLY', b.m('MULTIPLY', s1, s2), .25))
    else: H = b.m('MULTIPLY', b.m('MULTIPLY', s1, s2), .6)
    dist = b.m('MULTIPLY', seam, .02); dash = b.step(b.m('SINE', b.m('MULTIPLY', b.m('ADD', u, v), 2300)), -.2, .3); thread = b.m('MULTIPLY', b.m('SUBTRACT', 1.0, b.step(dist, .00025, .00055)), dash); ditch = b.m('SUBTRACT', 1.0, b.step(dist, .0002, .0022)); H = b.m('ADD', b.m('ADD', b.m('MULTIPLY', H, .5), b.m('MULTIPLY', n2, .45)), b.m('ADD', b.m('MULTIPLY', ditch, -1.6), b.m('MULTIPLY', thread, 1.8)))
    c = d['c']; curv = b.n('NewGeometry').outputs['Pointiness']; hi_ = b.step(curv, .505, .56); lo_ = b.m('SUBTRACT', 1.0, b.step(ao, .30, .90)); col = b.mix(b.m('ADD', b.m('MULTIPLY', n1, .55), b.m('MULTIPLY', n2, .45)), tuple(x * .70 for x in c), tuple(x * 1.28 for x in c)); col = b.mix(b.m('MULTIPLY', b.step(n3, .42, .70), .30), col, tuple(x * 1.35 + .012 for x in c)); col = b.mix(b.m('MULTIPLY', hi_, .38), col, tuple(x * 1.55 + .015 for x in c)); col = b.mix(b.m('MULTIPLY', lo_, .60), col, tuple(x * .30 for x in c)); col = b.mix(b.m('MULTIPLY', b.m('MULTIPLY', b.step(n1, .52, .72), b.step(n3, .40, .62)), .45), col, (.085, .062, .040)); col = b.mix(b.m('MULTIPLY', ditch, .35), col, tuple(x * .45 for x in c)); col = b.mix(b.m('MULTIPLY', thread, .55), col, tuple(x * 1.5 + .01 for x in c))
    nrm = b.n('Bump', None, Strength=.55, Distance=.0006, Height=H); em = b.n('Emission'); b.n('OutputMaterial', None, Surface=em); orm = b.n('CombineColor', None, i0=b.step(ao, 0.0, .95), i1=b.m('ADD', .90, b.m('MULTIPLY', b.m('SUBTRACT', n1, .5), .12)), i2=0.0); lk = b.t.links
    def use(what):
        if what in ('normal', 'preview'):
            p = b.t.nodes.get('pp') or b.n('BsdfPrincipled', {'name': 'pp'}); lk.new(nrm.outputs[0], p.inputs['Normal']); lk.new(p.outputs[0], b.t.nodes['Material Output'].inputs[0])
            if what == 'preview': b.set(p, 'Base Color', col); b.set(p, 'Roughness', .92); p.inputs['Sheen Weight'].default_value = .25
        else: lk.new(col if what == 'color' else orm.outputs[0], em.inputs[0]); lk.new(em.outputs[0], b.t.nodes['Material Output'].inputs[0])
    return m, use
if __name__ == '__main__':
    k = sys.argv[sys.argv.index('--') + 1]; look = 'look' in sys.argv; t0 = time.time(); g = Gun('arms_' + k, 2048); d = KIT[k]; PAINT['button'] = dict(k='flat', c=d['cuff'].get('button', (.1, .1, .1)), r=.45, w=.3); S = dress(k); print('cloth', round(time.time() - t0, 1)); fm, fu = fabric(k)
    for hi, _ in S['hi']: hi.data.materials.append(fm)
    gl = d.get('glove'); base = grow(.0007 if look else .0005, fat=d.get('fat', 0)).mesh('fine'); cut = slices(base) if d.get('bare') else None; lo = light(base, 8200); lo.name = 'hand'; gloves(base, gl, d.get('wool')) if gl else detail(base, d['tone']); hu = skin3(base, gl) if gl else skin2(base); extra = []
    if d.get('bare'): fh, fl = forearm(base, d['tone'], cut); S['lo'][0] = fl; extra = [(fh, [fl], skin2(fh))]
    print('hand', len(base.data.vertices), 'light', len(lo.data.vertices), round(time.time() - t0, 1))
    if look:
        hu('preview'); fu('preview'); [u('preview') for *_, u in extra]
        for q in [lo] + S['lo']: q.hide_render = True
        base.hide_render = True; B = [55, 60, 30, 0, 60, 62, 34, 0, 62, 60, 34, 0, 60, 58, 34, 0, 18, 6, 22, 24]; q = posed(base, B, I4(), 'R', 'b'); q.hide_render = False; out = os.path.join(PREV, 'arms2_' + k); picture(out + '_0.png', (-.34, .10, .34), (0, -.06, 0), 50, (1000, 700), 40); picture(out + '_1.png', (.30, .06, .34), (0, -.10, 0), 50, (1000, 700), 40); print('done', round(time.time() - t0, 1)); sys.exit()
    for q in list(lo.data.color_attributes): lo.data.color_attributes.remove(q)
    bm = material('button'); S['button'] and (S['button'].data.materials.clear(), S['button'].data.materials.append(bm))
    plain = bpy.data.materials.new('white'); PAINT['white2'] = dict(k='flat', c=(.5, .5, .5), r=.9, w=0)
    for o, w in ((lo, 1.55), (S['lo'][0], .95), (S['lo'][1], .30), (S['lo'][2], 1.5), (S['button'], 1.4)):
        if o is None: continue
        if o is not S['button']: o.data.materials.clear(); o.data.materials.append(material('white2'))
        g.obs[o.name] = o; g.weight[o.name] = w
    for hi, _ in S['hi'] + [(base, 0)] + [(q[0], 0) for q in extra]: hi.hide_render = True
    g.bake(); print('atlas', round(time.time() - t0, 1)); sc = bpy.context.scene; tm = bpy.data.materials.new('target'); tm.use_nodes = True; tn = tm.node_tree.nodes.new('ShaderNodeTexImage'); tm.node_tree.nodes.active = tn
    for his, los, use in [(S['hi'][0][0], S['hi'][0][1], fu), (S['hi'][1][0], S['hi'][1][1], fu), (base, [lo], hu)] + extra:
        for q in g.meshes(): q.hide_render = True
        his.hide_render = False
        for l in los:
            l.hide_render = False; was = l.material_slots[0].material; l.material_slots[0].material = tm
            for what in ('color', 'orm', 'normal'): im = g.info[what]; tn.image = im; use(what); sc.cycles.samples = 8; only([his, l]); bpy.context.view_layer.objects.active = l; bpy.ops.object.bake(type='NORMAL' if what == 'normal' else 'EMIT', use_selected_to_active=True, cage_extrusion=.0026, max_ray_distance=.0066, margin=max(2, int(im.size[0] * .004) - 1), use_clear=False); im.save()
            l.material_slots[0].material = was; l.hide_render = True
        his.hide_render = True
    for q in g.meshes(): q.hide_render = False
    print('baked', round(time.time() - t0, 1))
    for ob in g.meshes():
        n = len(ob.data.vertices); P = np.zeros(n * 3, np.float32); ob.data.vertices.foreach_get('co', P); I, W = weights(P.reshape(-1, 3))
        for nm, a_ in (('_ji', I), ('_jw', W)): a = ob.data.attributes.new(nm, 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', a_.astype(np.float32).ravel())
    conv = lambda p: [round(p.x, 5), round(p.z, 5), round(-p.y, 5)]; lo['rig'] = json.dumps({'names': NAMES, 'parents': [NAMES.index(REST[n][0]) if REST[n][0] else -1 for n in NAMES], 'at': [conv(REST[n][1]) for n in NAMES], 'thumbX': conv(TX), 'thumbZ': conv(TZ), 'elbow': conv(ELBOW), 'shoulder': conv(SHOULDER)})
    only(g.meshes()); bpy.ops.export_scene.gltf(filepath=os.path.join(NEW, 'arms_' + k + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_materials='NONE', export_extras=True, export_vertex_color='NONE', export_attributes=True); print('wrote', k, sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in g.meshes()), 'triangles', round(time.time() - t0, 1))
