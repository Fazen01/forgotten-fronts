"""Render one foliage card (needles, twigs, snow) per call to a transparent PNG.
blender -b --factory-startup -P foliage_atlas.py -- <cell> <out.png>"""
import bpy, sys, numpy as np, math
cell, out = sys.argv[sys.argv.index('--') + 1:][:2]
R = np.random.default_rng(abs(hash(cell.split('_')[0])) % 1000 if False else sum(map(ord, cell.split('_')[0])))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, cols, rough=.8, scale=9.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); d = nt.nodes.new('ShaderNodeBsdfDiffuse'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7
    for e, c in zip(r.color_ramp.elements, cols): e.color = (*c, 1)
    nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], d.inputs[0]); nt.links.new(d.outputs[0], o.inputs[0]); return m
def mesh(name, v, f, m):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v).tolist(), [], [tuple(int(i) for i in q) for q in f]); me.materials.append(m); ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); return ob
SUBL = .40 if cell.startswith('spruce') else .52
V, F = [], []           # needles
TV, TF = [], []         # twigs
def quad(vs, fs, a, b, w, nrm=(0, 0, 1)):
    d = b - a; s = np.cross(d, nrm); L = np.linalg.norm(s); s = s / (L + 1e-9) * w * .5; i = len(vs); vs += [a - s, a + s, b + s * .35, b - s * .35]; fs.append((i, i + 1, i + 2, i + 3))
def tube(a, b, ra, rb):
    d = b - a; d = d / (np.linalg.norm(d) + 1e-9); u = np.cross(d, (0, 0, 1.)); u /= np.linalg.norm(u) + 1e-9; w = np.cross(d, u); i = len(TV)
    for p, r in ((a, ra), (b, rb)):
        for k in range(5): t = k * 2 * math.pi / 5; TV.append(p + (u * math.cos(t) + w * math.sin(t)) * r)
    for k in range(5): TF.append((i + k, i + (k + 1) % 5, i + 5 + (k + 1) % 5, i + 5 + k))
def needles(a, b, ln, dens, w=.0032, spread=55):
    d = b - a; L = np.linalg.norm(d); d = d / L; s = np.cross(d, (0, 0, 1.)); s /= np.linalg.norm(s) + 1e-9
    for _ in range(int(L * dens)):
        t = R.random(); p = a + d * L * t; th = R.uniform(0, 2 * math.pi); an = math.radians(R.normal(spread, 13)); side = s * math.cos(th) + np.array((0, 0, 1.)) * math.sin(th) * .8
        q = p + (d * math.cos(an) + side * math.sin(an)) * ln * R.uniform(.7, 1.15); quad(V, F, p, q, w)
blobs = []
SNOWK = {'spruce': .30, 'pine': .40, 'tip': .30, 'birch': .55, 'shrub': .6, 'grass': .9}.get(cell.split('_')[0], .3)
def branch(a, ang, L, depth, ln, dens, r=.008, sub=.085, split=52, droop=0.0, snow=.0):
    n = max(3, int(L / .06)); p = a.copy(); th = ang; pts = [p.copy()]
    for i in range(n):
        th += R.normal(0, .035) - (.25 * (th - ang) if depth == 2 else 0) - (.12 * p[0] if depth == 2 else 0); p = p + np.array((math.sin(th), math.cos(th), 0)) * L / n; p[2] -= droop * L / n * (i / n); pts.append(p.copy())
    for i in range(n):
        tube(pts[i], pts[i + 1], r * (1 - i / n * .75), r * (1 - (i + 1) / n * .75)); needles(pts[i], pts[i + 1], ln, dens)
        if snow > 0 and R.random() < snow: blobs.append((pts[i] * .5 + pts[i + 1] * .5, R.uniform(.03, .05) * (1.25 if depth else 1.0) * (1 - .45 * i / n), th))
    if depth > 0:
        c = max(2, int(L / sub))
        for i in range(c):
            t = (i + .6) / (c + .3); k = min(n - 1, int(t * n)); prof = math.sin(min(1, t * 1.5 + .28) * math.pi * .5) * (1 - t) ** .75 + .12
            for sg in (-1, 1): branch(pts[k].copy(), th * .3 + ang * .7 + sg * math.radians(split + R.normal(0, 6)), L * SUBL * prof * R.uniform(.8, 1.12), depth - 1, ln, dens, r * .55, sub, split, droop, snow)
    return pts
def snowobj(k=SNOWK):
    """Snow clumps as many small squashed, lumpy spheres (keeps gaps between twigs)."""
    if not blobs: return
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); sv = np.array([v.co[:] for v in bm.verts]); sf = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    vs, fs = [], []
    for i, bl in enumerate(blobs):
        p, r = bl[:2]; th = bl[2] if len(bl) > 2 else R.random() * 6.28; ct, st = math.cos(th), math.sin(th); el = 2.0 if len(bl) > 2 else 1.25
        for j in range(3):
            u, w = R.normal(0, r * .28), R.normal(0, r * .8); c = np.array(p) + np.array((u * ct + w * st, -u * st + w * ct, .012 + r * .12)); q = r * k * R.uniform(.55, 1.1); a = R.random() * 6.28; lump = 1 + .16 * np.sin(sv @ R.normal(0, 3.2, 3) + a)
            v = sv * lump[:, None] * np.array((R.uniform(.7, 1.1), R.uniform(.9, 1.3) * el, .55)) * q; v = np.stack([v[:, 0] * ct + v[:, 1] * st, -v[:, 0] * st + v[:, 1] * ct, v[:, 2]], 1); fs.append(sf + len(vs) * len(sv)); vs.append(v + c)
    ob = mesh('snow', np.concatenate(vs), np.concatenate(fs), mat('snow', ((.80, .85, .93), (.95, .97, 1.0)), scale=14)); ob.data.polygons.foreach_set('use_smooth', [True] * len(ob.data.polygons))
GREEN = ((.018, .042, .022), (.060, .098, .045)); PINEG = ((.028, .055, .030), (.085, .125, .062)); BARK = ((.07, .045, .03), (.16, .10, .065))
bare = cell.endswith('_bare') or cell.startswith('s_'); W, H = 1.0, 2.0
PLANTS = ('s_rye', 's_seed', 's_daisy', 's_fireweed', 's_parsley', 's_bilberry', 's_fern', 's_reed')  # square pictures of things that grow on the ground
PUFFS = {'s_pbirch': ('leaf', .025, .0185, 120), 's_papple': ('leaf2', .052, .031, 92), 's_plilac': ('leaf2', .056, .043, 74), 's_pcurrant': ('leaf2', .062, .058, 66)}  # leaf colour, length, width, twigs
parts = {}  # name -> (vertices, faces, colours) for summer plants
def put(kind, vs, f=None):
    v, fs = parts.setdefault(kind, ([], [])); i = len(v); v += vs; fs.append(tuple(i + k for k in (f or range(len(vs)))))
def leaf(kind, p, ang, ln, w, lift=0., fold=.25, n=1):
    """A pointed leaf lying roughly in the picture; lift tips it toward or away from the camera."""
    d = np.array((math.sin(ang), math.cos(ang), lift)); d /= np.linalg.norm(d); s = np.cross(d, (0, 0, 1.)); s /= np.linalg.norm(s) + 1e-9; s = s + np.array((0, 0, 1.)) * R.normal(0, .5); s /= np.linalg.norm(s); m = p + d * ln * .34; t = p + d * ln * .7; z = np.array((0, 0, w * fold)); put(kind, [p, m + s * w * .5 + z, t + s * w * .36 + z, p + d * ln, t - s * w * .36 + z, m - s * w * .5 + z] if ln > .035 and w > .012 else [p, m + s * w * .5 + z, p + d * ln, m - s * w * .5 + z])
def stalk(kind, a, ang, L, r, n=8, bend=0., wob=.03):
    pts = [np.array(a, float)]
    for i in range(n): ang += bend / n + R.normal(0, wob); pts.append(pts[-1] + np.array((math.sin(ang), math.cos(ang), 0)) * L / n)
    for i in range(n): w = r * (1 - .6 * i / n); d = pts[i + 1] - pts[i]; s = np.array((d[1], -d[0], 0)); s /= np.linalg.norm(s) + 1e-9; put(kind, [pts[i] - s * w, pts[i] + s * w, pts[i + 1] + s * w * .9, pts[i + 1] - s * w * .9])
    return pts, ang
def blob(kind, p, r, n=7, sq=1.):
    p = p + np.array((0, 0, R.uniform(0, .02)))
    c = [p + np.array((math.cos(k * 6.2832 / n) * r, math.sin(k * 6.2832 / n) * r * sq, 0)) for k in range(n)]; put(kind, c)
COL = dict(leaf=((.050, .105, .016), (.150, .250, .045)), leaf2=((.045, .085, .030), (.120, .185, .070)), pale=((.10, .15, .05), (.22, .28, .11)), straw=((.26, .20, .07), (.56, .43, .19)), green=((.055, .10, .022), (.14, .21, .055)), white=((.68, .68, .62), (.92, .92, .88)), yellow=((.70, .42, .02), (.90, .62, .06)), pink=((.40, .05, .24), (.72, .16, .46)), blue=((.10, .10, .42), (.24, .22, .66)), brown=((.10, .06, .035), (.24, .15, .09)), seed=((.20, .13, .08), (.42, .30, .18)), berry=((.02, .03, .10), (.05, .07, .20)), red=((.10, .03, .02), (.20, .08, .05)), lilac=((.26, .11, .40), (.60, .40, .74)), currant=((.36, .01, .01), (.62, .04, .03)), fern=((.040, .095, .014), (.120, .230, .040)))
def summer():
    global W, H, ncol
    if cell in PLANTS or cell in PUFFS: H = 1.0
    if cell in PUFFS:  # a round clump of leaves seen from outside: crowns are built of these, so nothing in them may point in one direction (birch hangs)
        lk, ll, lw, nt = PUFFS[cell]; hang = cell == 's_pbirch'
        def tw(p, ang, L, r, z, sub):
            n = max(3, int(L / .035)); pts = [p]
            for i in range(n): ang += R.normal(0, .12) + ((math.pi * np.sign(math.sin(ang) + 1e-6) - ang) * .10 if hang else 0); p = p + np.array((math.sin(ang), math.cos(ang), 0)) * L / n; pts.append(p)
            for i in range(n):
                tube(pts[i], pts[i + 1], r * (1 - i / n * .6), r * (1 - (i + 1) / n * .6))
                for _ in range(4 if hang else 3): q = pts[i] + (pts[i + 1] - pts[i]) * R.random() + np.array((R.normal(0, .008), R.normal(0, .008), R.normal(0, .02))); leaf(lk, q, ang + R.choice((-1, 1)) * R.uniform(.3, 1.6), ll * R.uniform(.75, 1.2), lw * R.uniform(.8, 1.15), R.normal(0, .55))
                if sub and R.random() < .6: tw(pts[i + 1], ang + R.choice((-1, 1)) * R.uniform(.4, 1.1), L * R.uniform(.25, .5), r * .6, z, 0)
            return pts[-1], ang
        for i in range(nt):
            a = i * 2.39996; f = math.sqrt((i + .5) / nt); z = (1 - f) * .28 - .1 + R.normal(0, .05); q = np.array((math.sin(a) * f * .27, .5 + (.10 if hang else 0) + math.cos(a) * f * .26, z)); e, an = tw(q - np.array((math.sin(a), math.cos(a), 0)) * .05, a + R.normal(0, .5 if f > .45 else 2.), R.uniform(.10, .19) * (1.25 if hang else 1), .0032, z, 1)
            if cell == 's_plilac' and R.random() < .42 and f > .25:  # flowers in long loose cones at the tips
                an = an * .5; m = 130
                for k in range(m): t = k / m; w = .042 * (1 - t) ** .7 + .005; b = e + np.array((math.sin(an), math.cos(an), 0)) * .125 * t + np.array((R.normal(0, w * .5), R.normal(0, w * .4), .05 + R.uniform(0, .02))); [leaf('lilac', b, R.uniform(0, 6.28), .0105, .0095, 0, 0) for _ in range(2)]
            if cell == 's_pcurrant' and R.random() < .17:
                for k in range(7): blob('currant', e + np.array((R.normal(0, .006), -.013 * k, .06)), .0068, 7)
    elif cell in ('s_birch', 's_alder', 's_shrub'):
        big = cell != 's_birch'; lk = 'leaf' if cell == 's_birch' else 'leaf2'
        def tw(a, ang, L, d, r):
            n = max(3, int(L / .05)); p = np.array(a, float); pts = [p]
            for i in range(n): ang += R.normal(0, .07) - (.10 * ang if d > 1 else 0) + (.022 * np.sign(math.sin(ang)) if cell == 's_birch' and d < 2 else 0); p = p + np.array((math.sin(ang), math.cos(ang), 0)) * L / n; pts.append(p)
            for i in range(n):
                tube(pts[i], pts[i + 1], r * (1 - i / n * .6), r * (1 - (i + 1) / n * .6))
                if d <= 1 or i > n * .45:
                    for _ in range(3 if big else 5): q = pts[i] + (pts[i + 1] - pts[i]) * R.random() + np.array((0, 0, R.normal(0, .05))); leaf(lk, q, ang + R.choice((-1, 1)) * R.uniform(.3, 1.5), R.uniform(.055, .095) * (.95 if big else .62), R.uniform(.036, .058) * (1.0 if big else .72), R.normal(0, .5))
            if d:
                for i in range(int(L / .085)): k = R.integers(1, n + 1); tw(pts[k], ang + R.choice((-1, 1)) * math.radians(R.uniform(18, 52)), L * R.uniform(.3, .58) * (1.15 - k / n * .6), d - 1, r * .58)
        if cell == 's_shrub':
            for i in range(9): tw((R.normal(0, .05), 0, R.normal(0, .05)), R.normal(0, .3), R.uniform(.9, 1.65), 1, .010)
        else: tw((0, .02, 0.), 0, 1.55 if big else 1.7, 3, .013)
    elif cell == 's_juniper':
        for i in range(15): branch(np.array((R.normal(0, .06), 0., R.normal(0, .06))), R.normal(0, .22), R.uniform(1.0, 1.75), 1, .030, 620, .007, .075, 26, 0)
        ncol = ((.022, .050, .030), (.075, .120, .070))
    elif cell == 's_rye':
        for i in range(46):
            x = R.uniform(-.44, .44); pts, a = stalk('straw', (x, 0, R.normal(0, .1)), R.normal(0, .035), R.uniform(.62, .82), .0036, 7, R.normal(0, .06), .012); p = pts[-1]; a += R.normal(0, .25)
            for k in range(13): q = p + np.array((math.sin(a), math.cos(a), 0)) * .0095 * k; [leaf('straw', q, a + sg * .42, .019, .0085, R.normal(0, .3)) for sg in (-1, 1)]; (k % 2 == 0) and leaf('straw', q, a + R.choice((-1, 1)) * R.uniform(.12, .4), R.uniform(.05, .085), .0014)
            if R.random() < .8: k = R.integers(1, 5); sg = R.choice((-1, 1)); q = pts[k]; stalk('straw' if R.random() < .6 else 'pale', q, sg * R.uniform(.35, .8), R.uniform(.12, .26), .0042, 5, sg * R.uniform(.6, 1.6))
    elif cell == 's_seed':
        for i in range(120): x = R.normal(0, .14); stalk('green' if R.random() < .7 else 'pale', (x, 0, R.normal(0, .1)), x * 1.2 + R.normal(0, .12), R.uniform(.25, .62), .0042, 6, R.normal(0, .5) + x * 1.5)
        for i in range(30):
            x = R.normal(0, .12); pts, a = stalk('pale', (x, 0, R.normal(0, .1)), x * .8 + R.normal(0, .07), R.uniform(.55, .82), .0022, 7, x * .5); p = pts[-1]
            for k in range(26): t = k / 26; q = p + np.array((math.sin(a), math.cos(a), 0)) * .11 * t; leaf('seed', q, a + R.choice((-1, 1)) * R.uniform(.3, .9), .022 * (1.2 - t), .006, R.normal(0, .3))
    elif cell == 's_daisy':
        for i in range(90): x = R.normal(0, .17); stalk('green', (x, 0, R.normal(0, .1)), x + R.normal(0, .15), R.uniform(.12, .42), .0042, 5, R.normal(0, .5))
        for i in range(26):
            x = R.uniform(-.34, .34); pts, a = stalk('green', (x * .75, 0, .05), x * .5 + R.normal(0, .06), R.uniform(.34, .74), .0024, 6, x * .3); p = pts[-1] + np.array((0, 0, .04)); u = R.random()
            if u < .52:
                for k in range(13): t = k * 6.2832 / 13; leaf('white', p, t, .036, .013, 0, 0)
                blob('yellow', p + np.array((0, 0, .012)), .0115, 9, .85)
            elif u < .8: [leaf('yellow', p, k * 1.2566 + .3, .021, .021, 0, 0) for k in range(5)]
            else: [leaf('blue', p + np.array((R.normal(0, .02), -.02 * k, 0)), 3.14 + R.normal(0, .5), .030, .018) for k in range(4)]
            for k in range(3): leaf('green', pts[R.integers(1, 5)], a + R.choice((-1, 1)) * R.uniform(.5, 1.1), .06, .012)
    elif cell == 's_fireweed':
        for i in range(15):
            x = R.uniform(-.3, .3); L = R.uniform(.62, .9); pts, a = stalk('red', (x * .7, 0, R.normal(0, .05)), x * .3 + R.normal(0, .04), L, .0042, 16, 0, .012)
            for k, p in enumerate(pts):
                t = k / 16
                if t < .62: [leaf('leaf2', p, a + sg * R.uniform(.8, 1.35), .115 * (1.1 - t), .017, R.normal(0, .3)) for sg in (-1, 1) for _ in range(2)]
                else:
                    for _ in range(int(9 * (1.12 - t))): q = p + np.array((R.normal(0, .026) * (1.25 - t), R.uniform(-.02, .03), R.uniform(0, .04))); s = .021 * (1.3 - t); [leaf('pink', q, R.uniform(0, 6.28), s, s * .85, 0, 0) for _ in range(3)]
    elif cell == 's_parsley':
        for i in range(80): x = R.normal(0, .16); stalk('green', (x, 0, R.normal(0, .1)), x + R.normal(0, .2), R.uniform(.15, .45), .0042, 5, R.normal(0, .7))
        for i in range(9):
            x = R.uniform(-.24, .24); pts, a = stalk('green', (x * .5, 0, 0), x * .8, R.uniform(.45, .72), .0044, 8, 0)
            for j in range(3): k = R.integers(2, 6); [leaf('leaf', pts[k] + np.array((R.normal(0, .05), R.normal(0, .03), 0)), R.uniform(-1.6, 1.6), .055, .022) for _ in range(9)]
            for s0 in range(3):
                q, _ = stalk('green', pts[-1 - s0], a + (s0 - 1) * .5 + R.normal(0, .1), R.uniform(.09, .2), .0026, 3)
                for k in range(10):
                    b = q[-1] + np.array((R.uniform(-1, 1) * .068, R.uniform(.035, .06), 0)); stalk('green', q[-1], math.atan2(b[0] - q[-1][0], b[1] - q[-1][1]), np.linalg.norm(b - q[-1]), .0011, 1); [blob('white', b + np.array((R.normal(0, .010), R.normal(0, .006), .01)), .0056, 5) for _ in range(7)]
    elif cell == 's_bilberry':
        for i in range(34):
            x = R.normal(0, .19); pts, a = stalk('green', (x, 0, R.normal(0, .12)), x * 1.6 + R.normal(0, .3), R.uniform(.16, .44), .0034, 6, R.normal(0, .4))
            for j in range(4):
                q, b = stalk('green', pts[R.integers(1, 6)], a + R.choice((-1, 1)) * R.uniform(.3, 1.0), R.uniform(.07, .2), .002, 4)
                for k in range(11): p = q[R.integers(0, 5)] + np.array((R.normal(0, .02), R.normal(0, .02), R.normal(0, .03))); leaf('leaf', p, b + R.choice((-1, 1)) * R.uniform(.3, 1.3), R.uniform(.030, .046), R.uniform(.018, .026), R.normal(0, .5))
                if R.random() < .5: blob('berry', q[-1] + np.array((0, -.01, .05)), .008)
    elif cell == 's_fern':
        for i in range(13):
            sd = (i / 12 - .5) * 2; pts, a = stalk('fern', (sd * .03, 0, R.normal(0, .05)), sd * .85 + R.normal(0, .08), R.uniform(.5, .76), .0042, 22, sd * .85, .01)
            for k in range(2, 22):
                t = k / 22; an = math.atan2(pts[k + 0][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]); L = .15 * math.sin(min(1, t * 1.7 + .12) * 1.57) * (1 - t) ** .7 + .012
                for sg in (-1, 1):
                    m = max(3, int(L / .011)); q0 = pts[k]; b = an + sg * 1.18
                    for j in range(m): u = j / m; q = q0 + np.array((math.sin(b), math.cos(b), 0)) * L * u; leaf('fern', q, b + .9, .024 * (1 - u) + .006, .009, R.normal(0, .2)); leaf('fern', q, b - .9, .024 * (1 - u) + .006, .009, R.normal(0, .2))
    elif cell == 's_reed':
        for i in range(34):
            x = R.normal(0, .15); pts, a = stalk('green', (x, 0, R.normal(0, .1)), x * .4 + R.normal(0, .04), R.uniform(.6, .9), .0042, 9, 0, .012)
            for k in range(2, 8): sg = R.choice((-1, 1)); stalk('green' if R.random() < .75 else 'pale', pts[k], a + sg * R.uniform(.2, .5), R.uniform(.16, .32), .0062, 6, sg * R.uniform(.3, 1.3))
            if R.random() < .4: [leaf('brown', pts[-1] + np.array((R.normal(0, .006), -.012 * k + .05, 0)), a + R.choice((-1, 1)) * R.uniform(.15, .5), .06, .009) for k in range(16)]
if cell.startswith('s_'): ncol = GREEN; summer()
elif cell.startswith('spruce'):
    branch(np.array((0, .03, 0.)), 0, 1.86, 2, .036, 520, .013, .1, 46, .05, 0 if bare else .8)
    if not bare:
        for k in range(26): t = R.random(); blobs.append((np.array((R.normal(0, .035), .1 + t * 1.55, .01)), R.uniform(.04, .07) * (1.1 - t * .5), 0.))
    ncol = GREEN
elif cell.startswith('pine'):
    ncol = PINEG
    pts = branch(np.array((0, .02, 0.)), 0, 1.35, 0, .001, 0, .02, snow=0)
    for i, b in enumerate(pts[2:]):
        for sg in (-1, 1):
            if R.random() < .85:
                L = R.uniform(.16, .44) * (1 - abs(i / len(pts) - .5) * .5); an = sg * math.radians(R.uniform(28, 74)); q = branch(b.copy(), an, L, 0, .001, 0, .009)
                for e in (q[-1], q[len(q) // 2]):
                    for _ in range(150): t = an * .6 + R.normal(0, 1.0); l = R.uniform(.07, .125); a = e + R.normal(0, .02, 3); quad(V, F, a, a + np.array((math.sin(t) * l, math.cos(t) * l, R.uniform(-.02, .06))), .004)
                    if not bare and R.random() < .85: blobs.append((e + np.array((math.sin(an) * .03, .045, .03)), R.uniform(.05, .085)))
    for _ in range(900): t = R.normal(0, .8); l = R.uniform(.08, .13); a = pts[-1] + R.normal(0, .03, 3) + np.array((0, R.uniform(-.1, .2), 0)); quad(V, F, a, a + np.array((math.sin(t) * l, math.cos(t) * l, .03)), .004)
    if not bare:
        for k in range(9): blobs.append((pts[-1] + np.array((R.normal(0, .07), R.uniform(-.05, .24), .02)), R.uniform(.05, .08)))
elif cell == 'birch':
    ncol = ((.10, .065, .055), (.2, .14, .12))
    def tw(a, ang, L, d, r):
        n = max(3, int(L / .05)); p = a; pts = [p]
        for i in range(n): ang += R.normal(0, .09); p = p + np.array((math.sin(ang), math.cos(ang), 0)) * L / n; pts.append(p)
        for i in range(n): tube(pts[i], pts[i + 1], r * (1 - i / n * .6), r * (1 - (i + 1) / n * .6)); (R.random() < .55) and blobs.append((pts[i] + np.array((0, .004, .004)), max(.009, r * 1.5)))
        if d:
            for i in range(int(L / .085)): k = R.integers(1, n + 1); tw(pts[k], ang + R.choice((-1, 1)) * math.radians(R.uniform(18, 46)), L * R.uniform(.3, .58) * (1.15 - k / n * .6), d - 1, r * .58)
    tw(np.array((0, .02, 0.)), 0, 1.7, 3, .013)
elif cell in ('tip', 'tip_bare'):
    pts = branch(np.array((0, .02, 0.)), 0, 1.9, 0, .034, 900, .016)
    for i in range(3, len(pts) - 3, 3):
        t = i / len(pts)
        for sg in (-1, 1): branch(pts[i].copy(), sg * math.radians(68 - 22 * t), .44 * (1 - t) ** .8 + .06, 1, .034, 560, .008, .08, 48, 0, .55)
    for k in range(16): t = R.random(); blobs.append((np.array((R.normal(0, .02), .1 + 1.6 * t, .02)), R.uniform(.03, .06)))
    ncol = GREEN
elif cell == 'grass':
    ncol = ((.30, .22, .11), (.56, .44, .25))
    for _ in range(230):  # a loose clump that never touches the edges of the picture, so it keeps its shape far away
        x = R.normal(0, .055); a = np.array((x, 0, R.normal(0, .05))); l = (.55 + 1.3 * R.random() ** 1.5) * math.exp(-(x / .2) ** 2); t = x * 1.5 + R.normal(0, .075)
        for i in range(8): b = a + np.array((math.sin(t), math.cos(t), 0)) * l / 8; quad(V, F, a, b, .0095 * (1 - i / 11)); a = b; t += R.normal(.02 * np.sign(x), .06)
        if R.random() < .4:
            for _ in range(9): quad(V, F, a, a + np.array((R.normal(0, .03), R.uniform(.02, .08), 0)), .008)
    for _ in range(18): blobs.append((np.array((R.normal(0, .08), R.uniform(0, .09), .03)), R.uniform(.05, .09)))
elif cell == 'shrub':
    ncol = ((.12, .07, .045), (.24, .15, .10))
    for _ in range(17):
        a = np.array((R.normal(0, .06), 0, 0.)); t = R.normal(0, .3); l = R.uniform(.9, 1.85); r = .009
        for i in range(14):
            b = a + np.array((math.sin(t), math.cos(t), 0)) * l / 14; tube(a, b, r, r * .93); r *= .93
            if i > 2 and R.random() < .8:
                tt = t + R.choice((-1, 1)) * R.uniform(.3, .75); c = a
                for j in range(5): dd = c + np.array((math.sin(tt), math.cos(tt), 0)) * R.uniform(.03, .065); tube(c, dd, r * .55, r * .45); (R.random() < .5) and blobs.append((dd, .013)); c = dd; tt += R.normal(0, .15)
            a = b; t += R.normal(0, .07); (R.random() < .5) and blobs.append((b, .018))
if F: mesh('needles', V, F, mat('needle', ncol, scale=5))
if TF: mesh('twigs', TV, TF, mat('bark', ((.42, .38, .35), (.62, .58, .55)) if False else BARK))
if not bare: snowobj()
if cell in PUFFS:  # fit the clump into the picture
    al = np.array([q for v, _ in parts.values() for q in v]); c = (al.min(0) + al.max(0)) / 2; k = .485 / max(np.abs(al - c)[:, 0].max(), np.abs(al - c)[:, 1].max()); print('FIT', k)
    for l in [TV] + [v for v, _ in parts.values()]: l[:] = [np.array(((q[0] - c[0]) * k, (q[1] - c[1]) * k + .5, q[2] * k)) for q in l]
    for o in list(sc.collection.objects): o.scale = (k, k, k); o.location = (-c[0] * k, .5 - c[1] * k, 0)
if cell in ('s_birch', 's_alder', 's_shrub', 's_juniper'):  # keep everything inside the picture
    allp = np.array(V + TV + [q for v, _ in parts.values() for q in v]); sx = min(1, .47 / np.abs(allp[:, 0]).max()); sy = min(1.25, 1.95 / allp[:, 1].max()); k = np.array((max(sx, .55), sy, 1.))
    for l in [V, TV] + [v for v, _ in parts.values()]: l[:] = [q * k for q in l]
    for o in list(sc.collection.objects):
        if o.name in ('needles', 'twigs'): o.scale = k
for k, (v, fs) in parts.items(): mesh(k, v, fs, mat(k, COL[k], scale=16))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .92
sun = bpy.data.lights.new('s', 'SUN'); sun.energy = .75; so = bpy.data.objects.new('s', sun); so.rotation_euler = (math.radians(38), math.radians(-28), 0); sc.collection.objects.link(so)
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = H; co = bpy.data.objects.new('c', cam); co.location = (0, H / 2, 5); sc.collection.objects.link(co); sc.camera = co
import addon_utils; addon_utils.enable('cycles'); sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 20; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 3; sc.render.threads_mode = 'FIXED'; sc.render.threads = 3
sc.render.film_transparent = True; sc.render.resolution_x = 512; sc.render.resolution_y = 512 if cell in PLANTS or cell in PUFFS else 1024; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('CELL', cell, len(F), len(TF), len(blobs))
