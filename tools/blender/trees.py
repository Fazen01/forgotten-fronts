import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
OUT = sys.argv[sys.argv.index('--') + 1]; SUMMER = 'summer' in sys.argv
CELL = {n: (i % 4 * .25, .5 if i < 4 else 0.) for i, n in enumerate(['spruce_snow', 'spruce_bare', 'pine_snow', 'pine_bare', 'birch', 'tip', 'grass', 'shrub'])}
VH = 1.
if SUMMER: VH = .8; CELL = {n: (i % 4 * .25, .6 if i < 4 else .2) for i, n in enumerate(['spruce_snow', 'birch', 'pine_snow', 'alder', 'tip', 'juniper', 'shrub', 'willow'])}
PUFF = {'birch': 0., 'apple': .25, 'lilac': .5, 'currant': .75}
class Tree:
    def __init__(s, seed): s.b = MB(); s.R = np.random.default_rng(seed); s.nrm = {}; s.col = {}
    def trunk(s, h, r0, mat, seg=9, lean=.02, top=.02, steps=7, z0=-.4):
        d = s.R.normal(0, lean, 2); pts = [(d[0] * z * z / h, d[1] * z * z / h, z) for z in np.linspace(z0, h, steps)]; s.b.tube(pts, [r0 * (1.35 if i == 0 else 1.12 if i == 1 and h > 5 else 1) * (1 - max(0, p[2]) / h) ** .8 + top for i, p in enumerate(pts)], mat, seg, False); s.axis = lambda z: Vector((d[0] * z * z / h, d[1] * z * z / h, z)); return pts
    def card(s, base, yaw, pitch, L, cell, rows=2, bend=.25, fold=.22, wk=1.0, roll=0.0, up=.75, flat=False, centre=None, sway=1.0, cols=2):
        """Bent, folded foliage card. Vertex colour: r=AO, g=wind sway."""
        W = L * .5 * wk; ux, uy = CELL[cell]; dr = Vector((math.sin(yaw), math.cos(yaw), 0)); sd = Vector((math.cos(yaw), -math.sin(yaw), 0)); i0 = s.b.n; v = []; p = Vector(base); pt = pitch; xs = [-1, 0, 1] if cols == 2 else [-1, 1]
        for i in range(rows + 1):
            t = i / rows; upv = (Vector((0, 0, 1)) * math.cos(pt) - dr * math.sin(pt)); sdr = sd * math.cos(roll) + upv * math.sin(roll); upr = upv * math.cos(roll) - sd * math.sin(roll)
            for x in xs: v.append((p + sdr * x * W * .5 - upr * abs(x) * W * .5 * fold)[:])
            p = p + (dr * math.cos(pt) + Vector((0, 0, 1)) * math.sin(pt)) * L / rows; pt -= bend / rows
        n = len(xs); f, uv = [], []
        for i in range(rows):
            for k in range(n - 1):
                f.append((i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k)); uc = lambda a, b: (ux + .003 + .244 * a / (n - 1), uy + (.004 + .492 * b / rows) * VH); uv.append([uc(k, i), uc(k + 1, i), uc(k + 1, i + 1), uc(k, i + 1)])
        s.b.add(v, f, uv, 'foliage', True)
        for j, q in enumerate(v):
            q = Vector(q); c = centre or Vector((base[0] * .0, base[1] * .0, base[2] - .4)); o = q - Vector(c); o.normalize(); nn = (o * (1 - up) + Vector((0, 0, 1)) * up).normalized(); t = (j // n) / rows; s.nrm[i0 + j] = nn; s.col[i0 + j] = (.42 + .58 * t, sway * (.25 + .75 * t), 0, 1)
    def puff(s, p, r, cell, c0, n=3, up=.3, ao=1., sway=.5, hang=False):
        """A round clump of leaves: flat pictures crossing in its middle, all facing away from the heart of the crown `c0`."""
        p, c0 = Vector(p), Vector(c0); o = (p - c0).normalized() if (p - c0).length > .01 else Vector((0, 0, 1)); ux = PUFF[cell]; a0 = s.R.random() * 6.28
        for k in range(n):
            if hang: a = a0 + k * math.pi / n; nn = Vector((math.cos(a), math.sin(a), s.R.normal(0, .22)))
            else: q = Vector(s.R.normal(0, 1, 3)); nn = o + q * .3 if k == 0 else (q - o * q.dot(o)).normalized() + o * .3
            nn.normalize(); nn = -nn if nn.dot(o) < 0 else nn; w = Vector((0, 0, 1)) if hang or abs(nn.z) < .8 else Vector((math.cos(a0), math.sin(a0), 0)); u = w.cross(nn).normalized(); v = nn.cross(u); t = s.R.normal(0, .2) if hang else s.R.random() * 6.28; u, v = u * math.cos(t) + v * math.sin(t), v * math.cos(t) - u * math.sin(t); i0 = s.b.n; vs = [p - u * r - v * r, p + u * r - v * r, p + u * r + v * r, p - u * r + v * r]
            s.b.add([q[:] for q in vs], [(0, 1, 2, 3)], [[(ux + .002, .002), (ux + .248, .002), (ux + .248, .198), (ux + .002, .198)]], 'foliage', True)
            for j, q in enumerate(vs): d = (q - c0).normalized(); s.nrm[i0 + j] = (d * (1 - up) + Vector((0, 0, 1)) * up).normalized(); s.col[i0 + j] = (max(0, min(1, ao)), sway, 0, 1)
    def obj(s, name):
        o = s.b.obj(name, None); me = o.data; vn = [v.normal[:] for v in me.vertices]
        for i, n in s.nrm.items(): vn[i] = n[:]
        me.normals_split_custom_set_from_vertices(vn); at = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); lv = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', lv); at.data.foreach_set('color', np.array([s.col.get(i, (1, 0, 0, 1)) for i in lv], np.float32).ravel()); me.color_attributes.active_color = at; me.color_attributes.render_color_index = 0; return o
def spruce(name, h, seed, z0, rmax, lod):
    t = Tree(seed); t.trunk(h, .0105 * h + .03, 'bark_spruce', 8 if lod == 0 else 5, steps=6 if lod == 0 else 3); z = z0; k = 0; dz = (.031 if h > 5 else .05) * h if lod == 0 else .06 * h
    while z < h * .93:
        q = z / h; r = rmax * (1 - q) ** .78 + .16; n = (6 if q < .6 else 5) if lod == 0 else 4; pitch = -.42 + .75 * q
        for i in range(n): a = i * 6.283 / n + k * .9 + t.R.normal(0, .16); L = r * t.R.uniform(.84, 1.16) * 1.06; t.card(t.axis(z + t.R.normal(0, .06)), a, pitch + t.R.normal(0, .08), L, 'spruce_snow', 2 if lod == 0 else 1, .4, .38, 1.35 if lod == 0 else 1.9, sway=.5 + q * .5)
        z += dz * (1 - .35 * q); k += 1
    top = t.axis(h * .86)
    for i in range(3 if lod == 0 else 2): t.card(top, i * 1.05 if lod == 0 else i * 1.57, 1.5, h * .17, 'tip', 1, 0, 0, 1, centre=top - Vector((0, 0, 1)), up=.3)
    return t.obj(f'{name}_{lod}')
def pine(name, h, seed, lod):
    t = Tree(seed); t.trunk(h, .0095 * h + .04, 'bark_pine', 9 if lod == 0 else 5, .035, .03, 7 if lod == 0 else 4); cz = h * .8
    for i in range(24 if lod == 0 else 15):
        q = (i + .5) / (24 if lod == 0 else 15); z = h * (.52 + .46 * q); a = i * 2.399 + t.R.normal(0, .2); r = (1.9 * math.sin(min(1, q * 1.3 + .25) * 2.6) + .5) * h / 15; p0 = t.axis(z); pt = -.12 + .75 * q; e = p0 + Vector((math.sin(a) * math.cos(pt), math.cos(a) * math.cos(pt), math.sin(pt))) * r * .62
        if lod == 0: t.b.tube([p0, (p0 + e) * .5 + Vector((0, 0, -.08)), e], [.05 * (1 - q) + .025, .03, .015], 'bark_pine', 4, False)
        for j in range(3 if lod == 0 else 2): t.card(p0.lerp(e, .55 + .2 * j) + Vector((0, 0, .06 * j)), a + (j - 1) * .75 + t.R.normal(0, .2), pt + .1 + t.R.normal(0, .16), r * t.R.uniform(.72, .95) * (1.1 if lod == 0 else 1.3), 'pine_snow', 2 if lod == 0 else 1, .25, .25, 1.25 if lod == 0 else 1.6, t.R.normal(0, .25), .6, centre=t.axis(cz) - Vector((0, 0, 1)))
    for i in range(3 if lod == 0 else 2): t.card(t.axis(h * .9), i * 1.05, 1.35, h * .13, 'pine_snow', 1, 0, 0, 1.4, centre=t.axis(cz), up=.4)
    if lod == 0:
        for i in range(7): a = t.R.random() * 6.28; p = t.axis(h * t.R.uniform(.2, .5)); L = t.R.uniform(.35, 1.1); t.b.tube([p, p + Vector((math.sin(a) * L, math.cos(a) * L, -.12 * L))], [.028, .008], 'bark_pine', 4, False)
    return t.obj(f'{name}_{lod}')
def birch(name, h, seed, lod):
    t = Tree(seed); t.trunk(h, .009 * h + .03, 'bark_birch', 8 if lod == 0 else 5, .05, .012, 7 if lod == 0 else 4); n = 17 if lod == 0 else 8
    for i in range(n):
        q = (i + .5) / n; z = h * (.26 + .66 * q); a = i * 2.399 + t.R.normal(0, .3); pt = .72 + .35 * q; r = (.2 * (1 - q) + .055) * h; p0 = t.axis(z); d = Vector((math.sin(a) * math.cos(pt), math.cos(a) * math.cos(pt), math.sin(pt))); m = p0 + d * r * .5
        if lod == 0: t.b.tube([p0, m, m + d * r * .4], [.032 * (1 - q) + .014, .02 * (1 - q) + .008, .005], 'bark_birch', 4, False)
        for j in range(2): t.card(p0 + d * r * (.18 + .3 * j), a + (j * 2 - 1) * .4, pt - .1 - .2 * j, r * 1.12, 'birch', 2 if lod == 0 else 1, .55, .0, 1.15 if lod == 0 else 1.5, j * 1.3 + t.R.normal(0, .3), .5, centre=t.axis(h * .55))
    t.card(t.axis(h * .8), 0, 1.5, h * .22, 'birch', 1, 0, 0, 1.2); t.card(t.axis(h * .8), 1.57, 1.5, h * .22, 'birch', 1, 0, 0, 1.2); return t.obj(f'{name}_{lod}')
def cross(name, cell, h, seed, n=3, wk=1.0, lean=.12):
    t = Tree(seed)
    for i in range(n): a = i * 3.1416 / n + t.R.normal(0, .15); L = h * t.R.uniform(.85, 1.1); t.card((t.R.normal(0, .08) * h, t.R.normal(0, .08) * h, -.03), a, 1.57 - t.R.uniform(0, lean), L, cell, 1, .1, 0, wk, centre=Vector((0, 0, -.6)), up=.8, cols=1)
    return t.obj(name)
def dead(name, h, seed, broken):
    t = Tree(seed); r0 = .02 * h + .06; pts = t.trunk(h, r0, 'bark_spruce', 8, .05, .06 if broken else .015, 5); R = t.R
    if broken:
        tp = Vector(pts[-1])
        for i in range(7): a = i * .9; q = tp + Vector((math.cos(a), math.sin(a), 0)) * .06; t.b.tube([q - Vector((0, 0, .25)), q + Vector((R.normal(0, .05), R.normal(0, .05), R.uniform(.12, .55)))], [.045, .004], 'splinter', 4, False, False)
    for i in range(int(h * 2.2)): z = h * R.uniform(.18, .93); a = R.random() * 6.28; L = R.uniform(.25, 1.0) * (1.1 - z / h) + .12; p = t.axis(z); m = p + Vector((math.sin(a), math.cos(a), -.18)) * L * .5; t.b.tube([p, m, m + Vector((math.sin(a + .3), math.cos(a + .3), .1)) * L * .5], [.026, .016, .005], 'bark_spruce', 4, False)
    return t.obj(name)
def rock(name, seed, s, sq=.72, tank=False):
    import bmesh; from mathutils import noise
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3 if not tank else 2, radius=1); R = np.random.default_rng(seed); o = Vector(R.random(3) * 50); pl = [Vector(R.normal(0, 1, 3)).normalized() for _ in range(9)]
    for v in bm.verts:
        d = v.co.normalized(); r = 1 + .32 * noise.noise(d * 1.1 + o) + .12 * noise.noise(d * 3 + o)
        for p in pl: c = d.dot(p); r = min(r, .86 / c) if c > .55 else r
        v.co = Vector((d.x * r * s, d.y * r * s * (.85 if not tank else .7), d.z * r * s * sq))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(material('rock')); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); only(ob); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=1.0, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=rad(32)); return ob
def leafy(name, h, seed, lod, bark='bark_birch', cell='birch', thick=.009, z0=.24, wide=.24, droop=.8, n0=42, lean=.05, wk=1.25, pr=.027):
    """A tree full of leaves: many short branches, each carrying a few bent cards."""
    t = Tree(seed); t.trunk(h, thick * h + .03, bark, 8 if lod == 0 else 5, lean, .012, 7 if lod == 0 else 4); n = n0 if lod == 0 else max(7, n0 // 3); c0 = t.axis(h * .6)
    for i in range(n):
        q = (i + .5) / n; z = h * (z0 + (.87 - z0) * q); a = i * 2.399 + t.R.normal(0, .3); pt = .35 + .75 * q; r = (wide * math.sin(min(1, .35 + q * 1.1) * 1.75) * (1.12 - q * .75) + .05) * h * t.R.uniform(.8, 1.1); p0 = t.axis(z); d = Vector((math.sin(a) * math.cos(pt), math.cos(a) * math.cos(pt), math.sin(pt))); m = p0 + d * r * .55
        if lod == 0: t.b.tube([p0, m, m + d * r * .35], [.030 * (1 - q) + .014, .018 * (1 - q) + .008, .005], bark, 4, False)
        big = lod == 1; rp = (pr * h + .17 * r) * (1.85 if big else 1.); ax = t.axis(z)
        for j in range(1 if big else 3 if r > .1 * h else 2): g = .97 - .36 * j if not big else .72; e = p0 + d * r * g + Vector((t.R.normal(0, .12), t.R.normal(0, .12), -.10 * droop * r * g)) * (.0 if big else 1.); t.puff(e, rp * (1.06 - .12 * j) * t.R.uniform(.85, 1.15), 'birch' if cell == 'birch' else 'apple', ax * .6 + c0 * .4 - Vector((0, 0, h * .06)), 2 if big else 3, .35, .60 + .30 * q + .14 * (g - .6), .7, cell == 'birch')
    for i in range(3): t.puff(t.axis(h * (.90 + .035 * i)), h * (.062 - .010 * i), 'birch' if cell == 'birch' else 'apple', c0, 2, .35, 1., .8, cell == 'birch')
    return t.obj(f'{name}_{lod}')
def bush(name, h, seed, cell, n=7, wk=1.1, spread=.5):
    t = Tree(seed)
    for i in range(n): a = i * 2.399 + t.R.normal(0, .2); q = (i / n) ** .5 * spread; L = h * t.R.uniform(.8, 1.12) * (1.05 - q * .4); t.card((math.sin(a) * q * h * .35, math.cos(a) * q * h * .35, -.06), a, 1.5 - q * t.R.uniform(.7, 1.1), L, cell, 2, .3, .18, wk, t.R.normal(0, .2), centre=Vector((0, 0, -.3)), up=.6, sway=.6)
    return t.obj(name)
def leaves(t, c, rx, rz, n, L, cell, low=-.55, dark=None):
    """Round crown: cards that start inside and end on the outside, spread evenly over a ball."""
    c = Vector(c)
    for i in range(n):
        z = 1 - (1 - low) * (i + .5) / n; a = i * 2.39996 + t.R.normal(0, .15); q = math.sqrt(max(0, 1 - z * z)); d = Vector((math.sin(a) * q, math.cos(a) * q, z)); e = Vector((d.x * rx, d.y * rx, d.z * rz)) * t.R.uniform(.86, 1.12); l = L * t.R.uniform(.85, 1.15); up = Vector((d.x, d.y, d.z * .75 + .28)).normalized(); s = c + e - up * l * .92; t.card(s, a, math.asin(max(-1, min(1, up.z))) + t.R.normal(0, .12), l, cell, 2, .35, .16, 1.45, t.R.normal(0, .6), centre=c - Vector((0, 0, rz * .4)), up=.3, sway=.45)
def crown(t, c, rx, rz, n, r, cell, low=-.5, c0=None, k=3, sway=.45):
    """Clumps spread evenly over a ball, a little uneven, darker underneath."""
    c = Vector(c); c0 = Vector(c0 or c)
    for i in range(n): z = 1 - (1 - low) * (i + .5) / n; a = i * 2.39996 + t.R.normal(0, .25); q = math.sqrt(max(0, 1 - z * z)); f = t.R.uniform(.74, 1.02); t.puff(c + Vector((math.sin(a) * q * rx, math.cos(a) * q * rx, z * rz)) * f, r * t.R.uniform(.82, 1.18), cell, c0 - Vector((0, 0, rz * .35)), k, .3, .52 + .36 * (z + .5) / 1.5 + .12 * (f - .74) / .28, sway)
def dome(name, seed, h, w, n, r, cell, stems=9):
    """Round garden bush with many stems."""
    t = Tree(seed)
    for i in range(stems): a = i * 2.39996; q = ((i + .5) / stems) ** .5; e = Vector((math.sin(a) * q * w * .62, math.cos(a) * q * w * .62, h * (.8 - .3 * q))); t.b.tube([(e.x * .16, e.y * .16, -.1), (e.x * .5, e.y * .5, e.z * .55), e[:]], [.013 * h + .004, .010 * h, .003], 'bark_spruce', 5, False)
    crown(t, (0, 0, h * .54), w - r * .55, h * .46 - r * .3, n, r, cell, -.85); crown(t, (0, 0, h * .5), w * .4, h * .2, n // 4, r, cell, -.4, (0, 0, h * .3)); return t.obj(name)
def orchard(name, seed):
    """Old apple tree: short crooked trunk, wide round crown."""
    t = Tree(seed); b = t.b; f = Vector((.10, .05, 1.25)); b.tube([(0, 0, -.3), (.03, .0, .1), (.12, -.02, .7), f[:]], [.21, .165, .135, .13], 'bark_spruce', 9, False)
    for i in range(5):
        a = i * 1.2566 + t.R.normal(0, .2); o = Vector((math.sin(a), math.cos(a), 0)); e = f + o * t.R.uniform(1.0, 1.35) + Vector((0, 0, t.R.uniform(.75, 1.25))); m = f + o * .62 + Vector((0, 0, .32 + t.R.uniform(0, .2))); b.tube([(f - Vector((0, 0, .1)))[:], m[:], e[:]], [.088, .058, .024], 'bark_spruce', 6, False)
        for j in range(3): g = a + (j - 1) * .8 + t.R.normal(0, .15); q = m.lerp(e, .45 + .25 * j); b.tube([q[:], (q + Vector((math.sin(g) * .55, math.cos(g) * .55, .28)))[:]], [.03, .007], 'bark_spruce', 4, False)
        crown(t, e + Vector((0, 0, .12)), .92, .66, 8, .60 * t.R.uniform(.92, 1.1), 'apple', -.7, (.1, .05, 2.1))
    e = f + Vector((-.12, .1, 1.75)); b.tube([(f - Vector((0, 0, .1)))[:], (f + Vector((.08, -.05, .8)))[:], e[:]], [.09, .055, .02], 'bark_spruce', 6, False); crown(t, e, 1.05, .7, 10, .64, 'apple', -.6, (.1, .05, 2.1)); return t.obj(name)
    for i in range(6): a = i * 1.047 + t.R.normal(0, .2); o = Vector((math.sin(a), math.cos(a), 0)); m = f + o * .65 + Vector((0, 0, .5 + t.R.uniform(0, .25))); e = f + o * t.R.uniform(1.35, 1.7) + Vector((0, 0, 1.15 + t.R.uniform(-.2, .6))); b.tube([(f - Vector((0, 0, .1)))[:], m[:], e[:]], [.085, .055, .02], 'bark_pine', 6, False)
    leaves(t, (.1, .05, 2.65), 2.05, 1.45, 74, 1.35, 'alder', -.6); leaves(t, (.1, .05, 2.6), 1.15, .95, 22, 1.2, 'alder', -.4); return t.obj(name)
reset(); objs = []
if SUMMER:
    SP = [('spruceA', lambda l: spruce('spruceA', 14.5, 3, .9, 2.55, l)), ('spruceB', lambda l: spruce('spruceB', 9.5, 8, .5, 2.05, l)), ('pineA', lambda l: pine('pineA', 15.5, 5, l)), ('birchA', lambda l: leafy('birchA', 11.5, 6, l, n0=36, wide=.19)), ('pineB', lambda l: pine('pineB', 19.5, 15, l)), ('birchB', lambda l: leafy('birchB', 6.8, 9, l, n0=38, z0=.18, wide=.145, lean=.05, pr=.038)), ('alderA', lambda l: leafy('alderA', 5.6, 12, l, 'bark_spruce', 'alder', .012, .14, .15, .5, 40, .06, 1.35, pr=.040)), ('limeA', lambda l: leafy('limeA', 9.4, 23, l, 'bark_spruce', 'alder', .017, .27, .27, .35, 74, .015, 1.35, pr=.047))]
    for n, fn in SP: objs += [fn(0), fn(1)]
    objs += [spruce('spruceC', 3.1, 12, .15, .95, 0), spruce('spruceC', 3.1, 12, .15, .95, 1), bush('shrub', 1.9, 2, 'shrub', 7), bush('willow', 2.7, 5, 'willow', 9, 1.15, .7), bush('juniper', 1.9, 7, 'juniper', 6, .9, .25), orchard('apple', 31), dome('lilac', 17, 3.0, 1.45, 44, .52, 'lilac'), dome('currant', 23, 1.15, .82, 22, .30, 'currant'), dead('snagA', 6.5, 1, True), dead('snagB', 8.5, 2, False), dead('snagC', 2.6, 3, True), dead('snagD', 9.6, 14, True), dead('snagE', 4.4, 21, True)]
SP = SP if SUMMER else [('spruceA', lambda l: spruce('spruceA', 14.5, 3, .9, 2.55, l)), ('spruceB', lambda l: spruce('spruceB', 9.5, 8, .5, 2.05, l)), ('pineA', lambda l: pine('pineA', 15.5, 5, l)), ('birchA', lambda l: birch('birchA', 11.5, 6, l))]
for n, fn in SP if not SUMMER else []: objs += [fn(0), fn(1)]
if not SUMMER: objs += [spruce('spruceC', 3.1, 12, .15, .95, 0), spruce('spruceC', 3.1, 12, .15, .95, 1), cross('shrub', 'shrub', 1.5, 2, 3, 1.1, .3), cross('grass', 'grass', 1.0, 4, 3, 1.3), dead('snagA', 6.5, 1, True), dead('snagB', 8.5, 2, False), dead('snagC', 2.6, 3, True)]
b = MB(); b.tube([(0, 0, -.3), (0, 0, .15), (0, 0, .42)], [.33, .25, .23], 'bark_spruce', 11, True, endmat='cutwood'); objs.append(b.obj('stump')); b = MB(); b.tube([(-3.2, 0, .16), (0, .06, .2), (3.0, 0, .15)], [.24, .2, .13], 'bark_spruce', 9, True, endmat='cutwood')
for i in range(8): x = -2.4 + i * .62; b.tube([(x, 0, .2), (x + .15, (.55 if i % 2 else -.5), .35 + .1 * (i % 3))], [.035, .008], 'bark_spruce', 4, False)
objs.append(b.obj('log')); objs += [rock('rockA', 1, 1.0), rock('rockB', 2, .62, .8), rock('rockC', 3, 1.9, .66), rock('tankstone', 4, .62, 1.35, True)]
ao(objs[-6:], .8, 24, .35)
export('nature_s' if SUMMER else 'nature', objs)
# impostors + preview
S = lambda n, k=1, r=.9, me=0, c=(1, 1, 1): (n, c, k, r, me)
preview_mats({'foliage': S('foliage_s' if SUMMER else 'foliage'), 'bark_spruce': S('bark_spruce', .8), 'bark_pine': S('bark_pine', .8), 'bark_birch': S('bark_birch', .8), 'rock': S('rock', .5), 'cutwood': S('wood', 1, c=(1.2, 1, .7)), 'splinter': S('wood', 1, c=(1.3, 1.1, .8))}, True)
for o in objs: o.hide_render = True
for i, (n, h) in enumerate((('spruceA', 14.5), ('spruceB', 9.5), ('pineA', 15.5), ('birchA', 11.5)) + ((('pineB', 19.5), ('birchB', 6.8), ('alderA', 5.6), ('limeA', 9.4)) if SUMMER else ())):
    o = bpy.data.objects[n + '_0']; o.hide_render = False; H = h * 1.06; shot(os.path.join(OUT, f'imp{i}.png'), (0, -40, H / 2 - .1), (0, 0, H / 2 - .1), (512, 1024), ortho=H, samples=14, sky=.95, sun=1.1, sunrot=(50, 0, 20), transparent=True, bg=(1, 1, 1), std=True); o.hide_render = True
x = 0
for n, dx in (('spruceA_0', 0), ('spruceB_0', 5), ('pineA_0', 10), ('birchA_0', 15), ('spruceA_1', 20.5), ('spruceC_0', 24), ('snagA', 26.5), ('snagC', 29), ('shrub', 23.8), ('grass', 21.7), ('rockC', 31), ('stump', 18), ('log', 11.5)) + ((('birchB_0', 19), ('alderA_0', 27), ('pineB_0', -6), ('willow', 5), ('juniper', 13), ('snagD', 33), ('limeA_0', 40), ('limeA_1', 49)) if SUMMER else ()):
    if n not in bpy.data.objects: continue
    o = bpy.data.objects[n]; o.hide_render = False; o.location = (dx, -3 if n in ('shrub', 'grass', 'stump', 'log') else 0, 0)
g = MB(); g.box((15, 0, -.55), (200, 200, 1), 'ggrass' if SUMMER else 'gsnow'); g.obj('gg', None); shot(os.path.join(OUT, 'trees.png'), (21, -44, 4.5), (21, 0, 6.3), (1200, 620), lens=34, samples=10) if 'preview' in sys.argv else None
