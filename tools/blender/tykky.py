"""Spruces under a winter's load of snow (tykky): thin as candles, their boughs pressed down against the trunk. Near and middle version of each, and pictures of them for far away.
Run: "$BLENDER" -b --factory-startup -P tools/blender/tykky.py -- <folder for the pictures> ; python tools/gen/tykky_pack.py <folder>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'trees.py')).read(); exec(src[:src.index('\nreset(); objs')])
def wob(x, y): return math.sin(x * 1.7 + 1.3 * math.sin(y * 1.1)) * .5 + math.sin(y * 2.3 + x * .9) * .5
def lump(t, base, yaw, pitch, L, W, th, rows=3, cols=4, bend=.5):
    """Cushion of snow lying on a bough: round all over, open below, where the needles are."""
    dr = Vector((math.sin(yaw), math.cos(yaw), 0)); sd = Vector((math.cos(yaw), -math.sin(yaw), 0)); v = []; p = Vector(base); pt = pitch; sg = t.R.random() * 9
    for i in range(rows + 1):
        q = i / rows; up = Vector((0, 0, 1)) * math.cos(pt) - dr * math.sin(pt); g = (.6, 1.0, .88, .22)[i] if rows == 3 else (.6, 1, .4)[i]; w = W * g * (1 + .18 * wob(q * 4 + sg, sg)); hh = th * (.55, 1.0, .85, .0)[i] if rows == 3 else th * (.6, 1, .35)[i]
        for k in range(cols + 1): a = math.pi * k / cols; v.append((p - sd * (math.cos(a) * w * .5) + up * (hh * (math.sin(a) * 1.25 - .25) * (1 + .22 * wob(q * 5 + sg, k * 1.3))) - Vector((0, 0, 1)) * (.10 * w * abs(math.cos(a))))[:])
        p = p + (dr * math.cos(pt) + Vector((0, 0, 1)) * math.sin(pt)) * L / rows; pt -= bend / rows
    n = cols + 1; f = [(i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k)[::-1] for i in range(rows) for k in range(cols)]; f = [g[::-1] for g in f]; t.b.add(v, f, [[(v[j][0] + v[j][1], v[j][2]) for j in g] for g in f], 'tykkylumi', True)
def skirt(t, z, r, drop, seg, bow, seed):
    """A whole ring of loaded boughs as one lumpy umbrella, for trees further away."""
    v = []; c = t.axis(z) + bow(z)
    for j, (k, d) in enumerate(((.12, 0), (.70, .30), (1.0, 1.0))):
        for i in range(seg): a = i * 6.2832 / seg + seed; e = r * k * (1 + (0, .10, .24)[j] * (1 if i % 2 else -1) * (.7 + .5 * wob(i * 1.7, seed))); v.append((c + Vector((math.sin(a) * e, math.cos(a) * e, -drop * d * (1 + .22 * (i % 2)))))[:])
    f = [(j * seg + i, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg, j * seg + (i + 1) % seg) for j in range(2) for i in range(seg)]; f = [g[::-1] for g in f] if False else f; t.b.add(v, f, [[(v[k][0] + v[k][1], v[k][2]) for k in g] for g in f], 'tykkylumi', True)
def tykky(name, h, seed, z0, rmax, lod, crook=0.0, slim=.62):
    t = Tree(seed); t.trunk(h * .97, .0098 * h + .03, 'bark_spruce', 8 if lod == 0 else 5, .012, steps=6 if lod == 0 else 3); near = lod == 0; yaw = seed * 1.3; bow = lambda z: Vector((math.sin(yaw), math.cos(yaw), -.32)) * crook * max(0, z / h - .35) ** 2; z = z0; k = 0; dz = (.046 if h > 5 else .085) * h if near else (.125 if h > 5 else .2) * h; R = t.R
    if crook: # the stem bends with its load
        for i in range(len(t.b.v)): p = Vector(t.b.v[i]); t.b.v[i] = (p + bow(max(0, p.z)))[:]
    while z < h * .92:
        q = z / h; r = (rmax * (1 - q) ** slim + .16) * R.uniform(.82, 1.14); pitch = -.95 + .35 * q
        if near:
            n = 5 if q < .7 else 4
            for i in range(n): a = i * 6.283 / n + k * .77 + R.normal(0, .14); L = r * R.uniform(.86, 1.2); b0 = t.axis(z + R.normal(0, .05)) + bow(z); t.card(b0, a, pitch - .02, L * 1.72, 'spruce_bare', 1, .25, .45, 1.25, sway=.10 + q * .15); (R.random() < .9) and lump(t, b0 + Vector((math.sin(a), math.cos(a), 0)) * .10 * r + Vector((0, 0, .06)), a + R.normal(0, .1), pitch + .14, L * R.uniform(1.0, 1.25), L * R.uniform(.60, .84) + .06, .07 + .13 * r, 3 if h > 5 else 3)
        else:
            for i in range(4): a = i * 1.5708 + k * .8; t.card(t.axis(z) + bow(z), a, pitch, r * 2.05, 'spruce_bare', 1, .2, .5, 1.9, sway=.1)
            skirt(t, z + .14, r * .74, r * .86, 9, bow, seed + k * .9)
        z += dz * (1 - .3 * q); k += 1
    top = t.axis(h * .84) + bow(h * .84)
    for i in range(2): t.card(top, i * 1.57, 1.5, h * .15, 'tip', 1, 0, 0, .8, centre=top - Vector((0, 0, 1)), up=.3, sway=.2)
    # the crown is one crooked club of snow
    seg = 7 if near else 5; pr = [(.86, .22), (.90, .30), (.935, .20), (.965, .235), (1.0, .10), (1.02, .012)] if near else [(.86, .24), (.93, .27), (1.0, .10), (1.02, .012)]; s_ = min(1, .45 + h * .045); pts = [t.axis(h * a) + bow(h * a) + Vector((wob(a * 40, seed) * .06, wob(a * 31, seed + 4) * .06, 0)) for a, _ in pr]; t.b.tube([p[:] for p in pts], [r_ * s_ for _, r_ in pr], 'tykkylumi', seg, False); return t.obj(f'{name}_{lod}')
KINDS = [('tykkyA', 13.5, 41, 1.0, 1.32, 0, .62), ('tykkyB', 8.4, 47, .55, 1.12, 0, .66), ('tykkyC', 3.5, 53, .25, .74, 1.5, .5)]
reset(); objs = [tykky(n, h, s, z0, r, l, c, sl) for n, h, s, z0, r, c, sl in KINDS for l in (0, 1)]; [print('TREE', o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in objs]; export('nature_t', objs)
S = lambda n, k=1, r=.9, me=0, c=(1, 1, 1): (n, c, k, r, me)
preview_mats({'foliage': S('foliage'), 'bark_spruce': S('bark_spruce', .8), 'tykkylumi': S('snow', .7)}, True)
for o in objs: o.hide_render = True
for i, (n, h, *_) in enumerate(KINDS):
    o = bpy.data.objects[n + '_0']; o.hide_render = False; H = h * 1.06; shot(os.path.join(OUT, f'imp{i}.png'), (0, -40, H / 2 - .1), (0, 0, H / 2 - .1), (512, 1024), ortho=H, samples=14, sky=.95, sun=1.1, sunrot=(50, 0, 20), transparent=True, bg=(1, 1, 1), std=True); o.hide_render = True
