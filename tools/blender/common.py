"""Small modelling kit used by every asset script. Units are metres; Blender +Y becomes three.js -Z (forward)."""
import bpy, math, os, sys, numpy as np
from mathutils import Matrix, Vector, Euler
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); MODELS = os.path.join(ROOT, 'public', 'assets', 'models'); TEX = os.path.join(ROOT, 'public', 'assets', 'textures')
rad = math.radians
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); import addon_utils; addon_utils.enable('cycles'); addon_utils.enable('io_scene_gltf2')
def material(name):
    m = bpy.data.materials.get(name)
    if not m: m = bpy.data.materials.new(name); m.use_nodes = True
    return m
def T(x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1): return Matrix.Translation((x, y, z)) @ Euler((rad(rx), rad(ry), rad(rz))).to_matrix().to_4x4() @ (Matrix.Diagonal((*((s,) * 3 if np.isscalar(s) else s), 1)))

class MB:
    """Mesh builder: gathers primitives with metre-scaled UVs, U running along the grain."""
    def __init__(s): s.v = []; s.f = []; s.uv = []; s.m = []; s.sm = []; s.names = []; s.M = Matrix.Identity(4); s.n = 0; s.nr = {}
    def mi(s, name):
        if name not in s.names: s.names.append(name)
        return s.names.index(name)
    def add(s, v, f, uv, mat, smooth=False, M=None):
        """uv: per-face list of per-corner uv tuples."""
        X = s.M @ M if M is not None else s.M; b = s.n; k = s.mi(mat); flip = X.to_3x3().determinant() < 0
        for p in v: s.v.append((X @ Vector(p))[:])
        s.n += len(v)
        for fi, q in enumerate(f):
            idx = [b + i for i in q]; u = list(uv[fi])
            if flip: idx.reverse(); u.reverse()
            s.f.append(idx); s.uv.append(u); s.m.append(k); s.sm.append(smooth)
    def box(s, c, d, mat, r=(0, 0, 0), ch=0.0, grain=None, M=None, off=None):
        """Chamfered box. c centre, d size, ch chamfer."""
        h = [x / 2 for x in d]; ch = min(ch, min(h) * .9); g = grain if grain is not None else int(np.argmax(d)); o = off if off is not None else ((s.n * .37) % 1, (s.n * .61) % 1)
        L = T(*c) @ Euler([rad(a) for a in r]).to_matrix().to_4x4()
        if M is not None: L = M @ L
        def uvof(p, ax):
            a = [i for i in range(3) if i != ax]
            if g in a: a = [g] + [i for i in a if i != g]
            return (p[a[0]] + o[0], p[a[1]] + o[1])
        if ch <= 0:
            v = [(sx * h[0], sy * h[1], sz * h[2]) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
            f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; ax = [0, 0, 1, 1, 2, 2]
            s.add(v, f, [[uvof(v[i], a) for i in q] for q, a in zip(f, ax)], mat, False, L); return
        v = []; id = {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    sg = (sx, sy, sz)
                    for a in range(3): id[(sg, a)] = len(v); v.append(tuple(sg[i] * (h[i] if i == a else h[i] - ch) for i in range(3)))
        f, ax = [], []
        def put(q, n, a):
            p = [Vector(v[i]) for i in q]
            if (p[1] - p[0]).cross(p[2] - p[0]).dot(Vector(n)) < 0: q = q[::-1]
            f.append(tuple(q)); ax.append(a)
        for a in range(3):
            b, c2 = [i for i in range(3) if i != a]
            for sa in (-1, 1):
                def sgn(x, y): t = [0, 0, 0]; t[a] = sa; t[b] = x; t[c2] = y; return tuple(t)
                n = [0, 0, 0]; n[a] = sa; put([id[(sgn(x, y), a)] for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], n, a)
        for a in range(3):
            b, c2 = [i for i in range(3) if i != a]
            for sb in (-1, 1):
                for sc in (-1, 1):
                    def sg2(x): t = [0, 0, 0]; t[a] = x; t[b] = sb; t[c2] = sc; return tuple(t)
                    n = [0, 0, 0]; n[b] = sb; n[c2] = sc; put([id[(sg2(-1), b)], id[(sg2(1), b)], id[(sg2(1), c2)], id[(sg2(-1), c2)]], n, b)
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1): put([id[((sx, sy, sz), a)] for a in range(3)], (sx, sy, sz), 0)
        s.add(v, f, [[uvof(v[i], a) for i in q] for q, a in zip(f, ax)], mat, False, L)
    def tube(s, pts, rs, mat, seg=8, caps=True, smooth=True, endmat=None, squash=1.0, uvk=1.0, M=None, twist=0.0):
        """Tube through points; rs radius or list. Also gives cylinders and cones."""
        P = [Vector(p) for p in pts]; n = len(P); rs = [rs] * n if np.isscalar(rs) else list(rs); v, f, uv = [], [], []; t0 = (P[1] - P[0]).normalized(); up = Vector((0, 0, 1)) if abs(t0.z) < .9 else Vector((0, 1, 0)); side = t0.cross(up).normalized(); L = 0; Ls = [0]; ou = (s.n * .37) % 1
        for i in range(n):
            t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); side = (side - t * side.dot(t)).normalized(); w = side.cross(t)
            if i: L += (P[i] - P[i - 1]).length; Ls.append(L)
            for k in range(seg): a = k * 2 * math.pi / seg + twist; v.append((P[i] + (side * math.cos(a) + w * math.sin(a) * squash) * rs[i])[:])
        rm = max(rs)
        for i in range(n - 1):
            for k in range(seg):
                k2 = (k + 1) % seg; f.append((i * seg + k, (i + 1) * seg + k, (i + 1) * seg + k2, i * seg + k2)); a, b = k / seg * 6.283 * rm * uvk, (k + 1) / seg * 6.283 * rm * uvk; uv.append([(Ls[i] + ou, a), (Ls[i + 1] + ou, a), (Ls[i + 1] + ou, b), (Ls[i] + ou, b)])
        s.add(v, f, uv, mat, smooth, M)
        if caps:
            for e, o in ((0, 1), (n - 1, -1)):
                if rs[e] < 1e-4: continue
                r = v[e * seg:(e + 1) * seg]; q = list(range(seg))[::o]; s.add(r, [q[::-1]], [[(math.cos(k * 6.283 / seg) * rs[e] + .5, math.sin(k * 6.283 / seg) * rs[e] + .5) for k in q[::-1]]], endmat or mat, False, M)
    def lathe(s, prof, mat, seg=16, M=None, smooth=True, axis='Z', arc=(0, 1)):
        """Revolve [(r,z)...] round Z (or Y)."""
        v, f, uv = [], [], []; full = arc == (0, 1); c = seg if full else seg + 1; L = [0]
        for i in range(1, len(prof)): L.append(L[-1] + math.dist(prof[i], prof[i - 1]))
        rm = max(p[0] for p in prof)
        for r, z in prof:
            for k in range(c): a = 2 * math.pi * (arc[0] + (arc[1] - arc[0]) * k / seg); v.append((r * math.cos(a), r * math.sin(a), z) if axis == 'Z' else (r * math.cos(a), z, -r * math.sin(a)))
        for i in range(len(prof) - 1):
            for k in range(seg): k2 = (k + 1) % c; f.append((i * c + k, i * c + k2, (i + 1) * c + k2, (i + 1) * c + k)); a, b = k / seg * 6.283 * rm, (k + 1) / seg * 6.283 * rm; uv.append([(a, L[i]), (b, L[i]), (b, L[i + 1]), (a, L[i + 1])])
        s.add(v, f, uv, mat, smooth, M)
    def loft(s, rings, mat, smooth=True, caps=True, M=None, closed=True):
        """Skin between equal-length point rings."""
        c = len(rings[0]); v = [tuple(p) for r in rings for p in r]; f, uv = [], []; Lu = [0]
        for i in range(1, len(rings)): Lu.append(Lu[-1] + (Vector(rings[i][0]) - Vector(rings[i - 1][0])).length)
        Lv = [0]
        for k in range(1, c + 1): Lv.append(Lv[-1] + max((Vector(r[k % c]) - Vector(r[k - 1])).length for r in rings))
        for i in range(len(rings) - 1):
            for k in range(c if closed else c - 1): k2 = (k + 1) % c; f.append((i * c + k, i * c + k2, (i + 1) * c + k2, (i + 1) * c + k)); uv.append([(Lu[i], Lv[k]), (Lu[i], Lv[k + 1]), (Lu[i + 1], Lv[k + 1]), (Lu[i + 1], Lv[k])])
        s.add(v, f, uv, mat, smooth, M)
        if caps:
            for r, o in ((rings[0], -1), (rings[-1], 1)): q = list(range(c))[::o]; s.add(r, [q], [[(r[i][0] + r[i][1], r[i][2] + r[i][1] * .3) for i in q]], mat, False, M)
    def prism(s, poly, thick, mat, M=None, ch=0.0, axis='X', smooth=False):
        """Extrude a 2D outline (y,z) symmetrically along X, with optional chamfer."""
        a = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
        if a < 0: poly = poly[::-1]
        h = thick / 2; n = len(poly)
        def inset(d):
            o = []
            for i in range(n):
                p0, p1, p2 = (Vector(poly[(i + j) % n]) for j in (-1, 0, 1)); e1 = (p1 - p0).normalized(); e2 = (p2 - p1).normalized(); n1 = Vector((-e1.y, e1.x)); n2 = Vector((-e2.y, e2.x)); b = n1 + n2; b = b / max(b.length_squared * .5, .35); o.append((p1 + b * d)[:])
            return o
        layers = [(-h, inset(ch)), (-h + ch, poly), (h - ch, poly), (h, inset(ch))] if ch > 0 else [(-h, poly), (h, poly)]
        rings = [[(x, p[0], p[1]) for p in q] for x, q in layers]; v = [p for r in rings for p in r]; f, uv = [], []
        for i in range(len(rings) - 1):
            for k in range(n):
                k2 = (k + 1) % n; q = (i * n + k, i * n + k2, (i + 1) * n + k2, (i + 1) * n + k); f.append(q); uv.append([(v[j][1], v[j][0] + v[j][2]) for j in q])
        s.add(v, f, uv, mat, smooth, M)
        for r, o in ((rings[0], -1), (rings[-1], 1)): q = list(range(n))[::o]; s.add(r, [q], [[(r[i][1], r[i][2]) for i in q]], mat, False, M)
    def sphere(s, c, r, mat, seg=12, rings=8, M=None, scale=(1, 1, 1)):
        s.lathe([(max(1e-5, math.sin(math.pi * i / rings)) * r, -math.cos(math.pi * i / rings) * r) for i in range(rings + 1)], mat, seg, (M or Matrix.Identity(4)) @ T(*c) @ Matrix.Diagonal((*scale, 1)))
    def obj(s, name, sharp=38, parent=None):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f)
        for n in s.names: me.materials.append(material(n))
        me.polygons.foreach_set('material_index', s.m); me.polygons.foreach_set('use_smooth', [bool(x) for x in s.sm]); ul = me.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv', [c for q in s.uv for p in q for c in p]); me.update(); me.validate()
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
        if parent: ob.parent = parent
        if sharp: me.set_sharp_from_angle(angle=rad(sharp))
        return ob

def empty(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); e.location = loc; e.rotation_euler = [rad(a) for a in rot]; bpy.context.scene.collection.objects.link(e); e.parent = parent; return e
def colbox(name, c, d, r=(0, 0, 0), parent=None):
    b = MB(); b.box((0, 0, 0), d, 'col'); o = b.obj(name + '-convcolonly', None, parent); o.location = c; o.rotation_euler = [rad(a) for a in r]; return o
def only(o):
    bpy.ops.object.select_all(action='DESELECT')
    for x in (o if isinstance(o, (list, tuple)) else [o]): x.select_set(True); bpy.context.view_layer.objects.active = x
def ao(objs, dist=.6, samples=32, floor=.25, ground=True, gamma=1.0):
    """Bake ambient occlusion into a colour attribute named Col."""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = 4
    if not sc.world: sc.world = bpy.data.worlds.new('w')
    sc.world.light_settings.distance = dist; g = None
    if ground: b = MB(); b.box((0, 0, -.51), (80, 80, 1), 'col'); g = b.obj('ground_tmp', None)
    for o in objs:
        me = o.data; at = me.color_attributes.get('Col') or me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); me.color_attributes.active_color = at; me.color_attributes.render_color_index = me.color_attributes.find('Col'); only(o); bpy.ops.object.bake(type='AO', target='VERTEX_COLORS'); a = np.zeros(len(at.data) * 4, np.float32); at.data.foreach_get('color', a); a = a.reshape(-1, 4); a[:, :3] = floor + (1 - floor) * np.clip(a[:, :3], 0, 1) ** gamma; a[:, 3] = 1; at.data.foreach_set('color', a.ravel())
    if g: bpy.data.objects.remove(g)
def export(name, objs=None, anim=False):
    os.makedirs(MODELS, exist_ok=True)
    if objs: only(objs)
    bpy.ops.export_scene.gltf(filepath=os.path.join(MODELS, name + '.glb'), export_format='GLB', use_selection=bool(objs), export_apply=not anim, export_animations=anim, export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_image_format='NONE', export_skins=anim, export_morph=False, **({'export_animation_mode': 'ACTIONS', 'export_force_sampling': True, 'export_def_bones': False, 'export_optimize_animation_size': True} if anim else {}))
    t = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in (objs or bpy.data.objects) if o.type == 'MESH'); print('EXPORT', name, 'tris', t, 'KB', os.path.getsize(os.path.join(MODELS, name + '.glb')) // 1024)
# ---- preview rendering -------------------------------------------------------------------
TX = {'wood': ('wood', 1, 1.0), 'planks': ('planks', 1, .55), 'stock': ('stock', 1, 3), 'steel': ('steel', 1, 2), 'armor': ('armor', 1, .6), 'olive': ('olive', 1, .6), 'concrete': ('concrete', 1, .35), 'rock': ('rock', 1, .5), 'brick': ('brick', 1, .9), 'cloth': ('cloth', 1, 3), 'fur': ('fur', 1, 6), 'leather': ('leather', 1, 6), 'burlap': ('burlap', 1, 2.4), 'skin': ('skin', 1, 5), 'bark_spruce': ('bark_spruce', 1, 1), 'bark_pine': ('bark_pine', 1, 1), 'bark_birch': ('bark_birch', 1, 1)}
def preview_mats(spec, red_only=False):
    """spec: material name -> (texture or None, tint rgb, uv scale, roughness, metallic)"""
    for m in bpy.data.materials:
        s = spec.get(m.name)
        if not s: continue
        nt = m.node_tree; b = nt.nodes.get('Principled BSDF'); tex, tint, k, ro, me = s; b.inputs['Roughness'].default_value = ro; b.inputs['Metallic'].default_value = me; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (*tint, 1)
        if tex:
            i = nt.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.join(TEX, tex + '.webp'), check_existing=True); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (k, k, k); uv = nt.nodes.new('ShaderNodeUVMap'); nt.links.new(uv.outputs[0], mp.inputs[0]); nt.links.new(mp.outputs[0], i.inputs[0]); nt.links.new(i.outputs[0], mx.inputs[6])
            if tex.startswith('foliage') or tex == 'impostors': nt.links.new(i.outputs[1], b.inputs['Alpha'])
        else: mx.inputs[6].default_value = (1, 1, 1, 1)
        a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'; m2.inputs[0].default_value = 1; nt.links.new(mx.outputs[2], m2.inputs[6]); sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(a.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[0] if red_only else a.outputs[0], m2.inputs[7]); nt.links.new(m2.outputs[2], b.inputs['Base Color'])
def shot(path, loc, target, res=(960, 600), lens=50, ortho=None, samples=16, sky=.75, sun=3.2, sunrot=(58, 0, 40), transparent=False, bg=(.42, .5, .62), std=False):
    sc = bpy.context.scene; c = bpy.data.objects.get('cam_') or bpy.data.objects.new('cam_', bpy.data.cameras.new('cam_'))
    if c.name not in sc.collection.objects: sc.collection.objects.link(c)
    c.location = loc; c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_start = .01; c.data.clip_end = 500; sc.camera = c; c.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho: c.data.ortho_scale = ortho
    l = bpy.data.objects.get('sun_') or bpy.data.objects.new('sun_', bpy.data.lights.new('sun_', 'SUN'))
    if l.name not in sc.collection.objects: sc.collection.objects.link(l)
    l.data.energy = sun; l.data.color = (1, .87, .7); l.data.angle = .02; l.rotation_euler = [rad(a) for a in sunrot]
    if not sc.world: sc.world = bpy.data.worlds.new('w')
    w = sc.world; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*bg, 1); w.node_tree.nodes['Background'].inputs[1].default_value = sky
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = not transparent; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 40; sc.render.threads_mode = 'FIXED'; sc.render.threads = 4; sc.render.film_transparent = transparent; sc.render.resolution_x, sc.render.resolution_y = res; sc.view_settings.view_transform = 'Standard' if std else 'AgX'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
