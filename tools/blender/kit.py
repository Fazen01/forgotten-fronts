"""Building kit: walls, roofs, windows, stairs and snow made in pieces that can break, plus the packer that writes .ffm files.
Local frames: x = along, y = depth (negative = outside), z = up. Run a script such as houses.py through Blender in the background."""
import sys, os, json, struct, random; sys.path.insert(0, os.path.dirname(__file__))
from common import *
from mathutils.bvhtree import BVHTree
R = random.Random(4); V = Vector; I4 = Matrix.Identity(4)
SUMMER = bool(os.environ.get('FF_SUMMER'))  # the same buildings without snow, written to <name>_s.ffm
def cap(m='turf'): return m if SUMMER else 'snowcap'  # what lies on top of heaps and earthworks
def nz(x, y): return .5 * math.sin(x * 2.1 + 1.3 * math.sin(y * 1.7)) + .3 * math.sin(y * 3.3 + x * .9) + .2 * math.sin(x * 5.1 - y * 4.3)
AX = {'x': (V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))), 'y': (V((0, 1, 0)), V((-1, 0, 0)), V((0, 0, 1)))}
def log(b, ax, a, e, c, r, seed, ea='cut', ee='cut', mat='log', seg=8, M=None, room=(1, 1)):
    """Log from a to e along an axis; c = the other two coordinates (offset, height). 'seam' ends hide a splintered stub inside the neighbour; room = how much of it fits there."""
    d, s, u = AX[ax]; o = s * (c[0] if ax == 'x' else -c[0]) + u * c[1]; rr = random.Random(seed); w = [r * rr.uniform(.93, 1.04) for _ in range(seg)]; ph = seed * .37 % 1
    P = lambda t, k, m=1: (o + d * t + (s * math.cos(k * 2 * math.pi / seg) + u * math.sin(k * 2 * math.pi / seg)) * w[k % seg] * m)[:]
    n = max(1, int(abs(e - a) / 1.1)); ts = [a + (e - a) * i / n for i in range(n + 1)]; v = [P(t, k) for t in ts for k in range(seg)]; f, uv = [], []; arc = 2 * math.pi * r / seg
    for i in range(n):
        for k in range(seg): k2 = (k + 1) % seg; A = i * seg; f.append((A + k, A + k2, A + seg + k2, A + seg + k)); uv.append([(ts[i] + ph, k * arc), (ts[i] + ph, (k + 1) * arc), (ts[i + 1] + ph, (k + 1) * arc), (ts[i + 1] + ph, k * arc)])
    b.add(v, f, uv, mat, True, M)
    for t, kind, sg in ((a, ea, -1), (e, ee, 1)):
        q = random.Random(seed * 7 + sg)
        if kind == 'none': continue
        if kind == 'cut': v = [P(t, k) for k in range(seg)]; i = list(range(seg)); i = i if sg > 0 else i[::-1]; b.add(v, [i], [[(math.cos(k * 6.283 / seg) * r + ph, math.sin(k * 6.283 / seg) * r) for k in i]], 'oldcut' if SUMMER and mat == 'oldlog' else 'cutwood', False, M)
        else:
            L = [(q.uniform(.015, .07) if k % 2 else q.uniform(.06, .24)) * room[sg > 0] for k in range(seg)]; v = [P(t, k, .93) for k in range(seg)] + [P(t + sg * L[k], k, q.uniform(.55, .85)) for k in range(seg)] + [(o + d * (t + sg * q.uniform(.0, .06)))[:]]; f, uv = [], []
            for k in range(seg): k2 = (k + 1) % seg; A = (k, k2, seg + k2, seg + k); B = (seg + k, seg + k2, 2 * seg); A, B = (A, B) if sg > 0 else (A[::-1], B[::-1]); f += [A, B]; uv += [[(v[i][0] + v[i][1], i * .021) for i in A], [(v[i][0] + v[i][1], i * .021) for i in B]]
            b.add(v, f, uv, 'splinter', False, M)
def grid(b, x0, x1, y0, y1, zf, mat, nx, ny, flip=False, M=None, smooth=True, skirt=None):
    if mat is None: return
    if skirt is not None:  # close the sides down to this height
        P = [(x0 + (x1 - x0) * i / nx, y0) for i in range(nx + 1)] + [(x1, y0 + (y1 - y0) * j / ny) for j in range(1, ny + 1)] + [(x1 - (x1 - x0) * i / nx, y1) for i in range(1, nx + 1)] + [(x0, y1 - (y1 - y0) * j / ny) for j in range(1, ny + 1)]; S = [(x, y, z) for x, y in P for z in (skirt, max(skirt, zf(x, y)))]; F = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(len(P) - 1)]; b.add(S, F, [[(S[i][0] + S[i][1], S[i][2]) for i in q] for q in F], mat, False, M)
    v = [(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny) for j in range(ny + 1) for i in range(nx + 1)]; v = [(x, y, zf(x, y)) for x, y in v]; f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; f = [q[::-1] for q in f] if flip else f; b.add(v, f, [[(v[i][0], v[i][1]) for i in q] for q in f], mat, smooth, M)
VERT = {'redv', 'barnv', 'bluev', 'palev', 'sagev', 'creamv', 'tealv', 'wagon', 'greyv'}  # boards standing upright
def quad(b, p, mat, M=None, uv=None, cell=.7):
    """Flat 4-corner face (counter-clockwise seen from outside), split up so shading can vary across it. uv: 4 corner coordinates."""
    P = [V(q) for q in p]; nx = max(1, round(max((P[1] - P[0]).length, (P[2] - P[3]).length) / cell)); ny = max(1, round(max((P[3] - P[0]).length, (P[2] - P[1]).length) / cell)); U = [V((*q, 0)) for q in uv] if uv else None; v, t = [], []; nn = (P[1] - P[0]).cross(P[3] - P[0]); ax = max(range(3), key=lambda k: abs(nn[k])); h_ = 1 if ax == 0 else 0; w_ = 1 if ax == 2 else 2  # the picture lies flat on the face, whichever way it looks
    for j in range(ny + 1):
        for i in range(nx + 1): s, r = i / nx, j / ny; w = ((1 - s) * (1 - r), s * (1 - r), s * r, (1 - s) * r); v.append(sum((P[k] * w[k] for k in range(4)), V((0, 0, 0)))[:]); t.append(sum((U[k] * w[k] for k in range(4)), V((0, 0, 0)))[:2] if U else ((v[-1][w_], v[-1][h_]) if mat in VERT else (v[-1][h_], v[-1][w_])))
    f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; b.add(v, f, [[t[i] for i in q] for q in f], mat, False, M)
def pillow(b, x0, x1, y0, y1, z, th, M=None, n=5, seed=0, mat='snowcap'):
    """Soft cap of snow lying on something."""
    if SUMMER and mat == 'snowcap': return
    W, D = x1 - x0, y1 - y0; m = min(W, D); e, i0, rc, jit = min(.14, m * .22), min(.045, m * .15), min(.16, m * .3), min(.02, m * .05)
    def cuts(a, c): n = max(5, min(15, int((c - a) / .24) + 3)); return [a + i0, a] + [a + e + (c - a - 2 * e) * k / (n - 4) for k in range(n - 3)] + [c, c - i0]
    X, Y = cuts(x0, x1), cuts(y0, y1); nx, ny = len(X) - 1, len(Y) - 1; v = []
    for j, y in enumerate(Y):
        for i, x in enumerate(X):
            k = min(i, nx - i, j, ny - j); u, w = max(x0 + rc - x, 0) - max(x - x1 + rc, 0), max(y0 + rc - y, 0) - max(y - y1 + rc, 0); r = max(abs(u), abs(w)) / math.hypot(u, w) if u and w else 1; q = nz(x * 1.7 + seed, y * 1.7 + seed * 2); g = jit * nz(x * 4 + seed, y * 4 + 7) if k < 2 else 0
            v.append((x + u * (1 - r) + g, y + w * (1 - r) + g, z - .012 - min(.03, th * .4) if k == 0 else z + th * (.42 + .12 * q) if k == 1 else z - .012 + th * (.8 + .3 * q) * (.92 if k == 2 else 1.04)))
    f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; b.add(v, f, [[(v[i][0], v[i][1] + v[i][2]) for i in q] for q in f], mat, True, M)
def capline(b, pts, hw, z, th, tuck=.06, seed=0, ends=(True, True), step=.24, span=(0, 1)):
    """Snow lying along the top of a wall: thick, rounded at the sides and sunk in between the stones or bags. ends: which ends are rounded off, the others meet the next piece. span: only this part of the line, 0..1."""
    if SUMMER: return
    P = [V((*p, 0)) for p in pts]; L = [(q - p).length for p, q in zip(P, P[1:])]; tot = sum(L); a0, a1 = tot * span[0], tot * span[1]; n = max(2, round((a1 - a0) / step)); ts = [(a0 + (a1 - a0) * i / n, 1, 1) for i in range(n + 1)]; rings = []
    if ends[0]: ts[0:1] = [(a0, .66, .06), (a0 + .035, .86, .62), (a0 + .1, .97, .92)]
    if ends[1]: ts[-1:] = [(a1 - .1, .97, .92), (a1 - .035, .86, .62), (a1, .66, .06)]
    for t, s, high in ts:
        k = 0; u = t
        while k < len(L) - 1 and u > L[k]: u -= L[k]; k += 1
        d0 = (P[k + 1] - P[k]).normalized(); c = P[k] + d0 * u; near = k + 1 if u > L[k] * .5 else k; d = d0
        if 0 < near < len(P) - 1: d2 = (P[near + 1] - P[near]).normalized() if near > k else (P[near] - P[near - 1]).normalized(); g = min(1, abs(u - (L[k] if near > k else 0)) / (L[k] * .5)); d = (d0 * (.5 + .5 * g) + d2 * (.5 - .5 * g)).normalized()
        o = V((-d.y, d.x, 0)); ring = []
        for y, h in ((.74, -tuck), (1.0, .4 * th), (.5, th), (-.5, th), (-1.0, .4 * th), (-.74, -tuck)):
            p = c + o * (y * hw * s); q = nz(p.x * 1.9 + seed, p.y * 1.9 + seed * 2); p += o * (math.copysign(.03, y) * nz(p.x * 3.1 + seed, y * 5)) if h < th else V((0, 0, 0)); ring.append((p.x, p.y, z + (h * (.85 + .35 * q) * high if h > 0 else h)))
        rings.append(ring)
    c = 6; v = [p for r in rings for p in r]; f = [(i * c + k, i * c + k + 1, (i + 1) * c + k + 1, (i + 1) * c + k) for i in range(len(rings) - 1) for k in range(c - 1)]; b.add(v, f, [[(v[i][0], v[i][1] + v[i][2]) for i in q] for q in f], 'snowcap', True); a = [V(v[k]) for k in f[0]]
    for r, o in ((rings[0], 1), (rings[-1], -1)): q = list(range(c))[::o]; b.add(r, [q], [[(r[i][0] + r[i][1], r[i][2]) for i in q]], 'snowcap', False)
def drift(b, pts, w0, h0, seed=0, f0=.8):
    """Snow blown up against a wall. pts: outline (x, y, nx, ny) with outward normals; f0 = how much the shape changes from point to point."""
    if SUMMER: return
    n = 6; v = []; f = []
    for i, (x, y, a, c) in enumerate(pts):
        k = .65 + .45 * nz((0 if i and pts[i] == pts[0] else i) * f0 + seed, seed * 3.1); w, h = w0 * k, h0 * max(.25, k)
        if len(pts) > 4 and pts[0] != pts[-1]: e = float(np.interp(min(i, len(pts) - 1 - i) * f0 / .8, (0, 1, 2, 3), (.1, .6, .92, 1))); w, h = w * (.35 + .65 * e), h * e - .05 * (1 - e)  # runs out instead of being cut off
        for j in range(n): t = j / (n - 1); v.append((x + a * (w * t - .12), y + c * (w * t - .12), h * (1 - t) ** 1.7 - .06 * t - .02))
    for i in range(len(pts) - 1):
        for j in range(n - 1): q = (i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j); f.append(q)
    p = [V(v[k]) for k in f[0]]; f = [q[::-1] for q in f] if (p[1] - p[0]).cross(p[2] - p[0]).z < 0 else f; b.add(v, f, [[(v[k][0], v[k][1]) for k in q] for q in f], 'snowcap', True)
def outline(W, D, step=.8, gaps=()):
    """Points round a W x D rectangle with outward normals. gaps: (side, from, to), side = s/n/w/e."""
    o = []; run = []
    for side, a, e, F in (('s', -W / 2, W / 2, lambda t: (t, -D / 2, 0, -1)), ('e', -D / 2, D / 2, lambda t: (W / 2, t, 1, 0)), ('n', W / 2, -W / 2, lambda t: (t, D / 2, 0, 1)), ('w', D / 2, -D / 2, lambda t: (-W / 2, t, -1, 0))):
        m = max(2, int(abs(e - a) / step))
        for i in range(m + 1):
            t = a + (e - a) * i / m
            if any(g[0] == side and g[1] < t < g[2] for g in gaps):
                if len(run) > 1: o.append(run)
                run = []
            else: run.append(F(t))
    if len(run) > 1: o.append(run)
    if o and o[0][0][:2] == o[-1][-1][:2]: # the round starts and ends at the same corner: join it
        if len(o) > 1: o[0] = o.pop() + o[0]
        else: o[0].append(o[0][0])
    return o
def autouv(v, f):
    out = []
    for g in f:
        n = (V(v[g[1]]) - V(v[g[0]])).cross(V(v[g[2]]) - V(v[g[0]])); k = max(range(3), key=lambda i: abs(n[i])); a, c = [(1, 2), (0, 2), (0, 1)][k]; out.append([(v[q][a], v[q][c]) for q in g])
    return out
def rock(b, c, r, seed, scale=(1, 1, 1), mat='rock', seg=9, rings=6, flat=0, M=None):
    q = random.Random(seed); off = [q.uniform(0, 9) for _ in range(3)]; v, f = [], []
    for j in range(rings + 1):
        th = math.pi * j / rings
        for i in range(seg): a = 2 * math.pi * i / seg; d = V((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th))); k = 1 + .22 * nz(d.x * 1.9 + off[0] + d.z, d.y * 1.9 + off[1] - d.z * .7) + .06 * nz(d.x * 6 + off[2], d.y * 6 + d.z * 5); p = [d.x * k * r * scale[0], d.y * k * r * scale[1], d.z * k * r * scale[2]]; p[2] = max(p[2], -flat) if flat else p[2]; v.append((c[0] + p[0], c[1] + p[1], c[2] + p[2]))
    for j in range(rings):
        for i in range(seg): i2 = (i + 1) % seg; f.append((j * seg + i, (j + 1) * seg + i, (j + 1) * seg + i2, j * seg + i2))
    b.add(v, f, autouv(v, f), mat, True, M)
def sign(b, r, c, w, h, M=None, mat='signs'):
    """Picture from the sign sheet. r = (x0, y0, x1, y1) in pixels of the 1024 sheet; faces -y."""
    u0, u1, v0, v1 = r[0] / 1024, r[2] / 1024, 1 - r[3] / 1024, 1 - r[1] / 1024; quad(b, [(c[0] - w / 2, c[1], c[2] - h / 2), (c[0] + w / 2, c[1], c[2] - h / 2), (c[0] + w / 2, c[1], c[2] + h / 2), (c[0] - w / 2, c[1], c[2] + h / 2)], mat, M, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 9)
SIGN = {'shop': (0, 0, 1024, 128), 'kirkko': (0, 128, 512, 224), 'village': (512, 128, 1024, 224), 'saha': (0, 224, 512, 320), 'viipuri': (512, 224, 1024, 320), 'ammo_fi': (0, 320, 384, 496), 'ammo_su': (384, 320, 768, 496), 'gren_fi': (768, 320, 1024, 496), 'gren_su': (0, 496, 384, 672), 'supply': (384, 496, 768, 672), 'map': (768, 496, 1024, 752), 'clock': (0, 672, 256, 928), 'notice': (256, 672, 448, 928), 'goods': (452, 680, 764, 802), 'books': (452, 804, 1020, 930), 'stall': (256, 932, 512, 1024), 'post': (512, 932, 768, 1024)}
def bquat(m3): q = m3.to_quaternion(); return [q.x, q.z, -q.y, q.w]
def mbox(M, c, h):
    """Collision box c, half size h in the frame M, stored in three.js axes (half sizes stay x, z, y)."""
    p = M @ V(c); return [p.x, p.z, -p.y, h[0], h[2], h[1], *bquat(M.to_3x3().normalized())]
def box(cx, cy, cz, hx, hy, hz, rx=0): return [cx, cz, -cy, hx, hz, hy, math.sin(rx / 2), 0.0, 0.0, math.cos(rx / 2)]

# ------------------------------------------------------------------ structures
DIRS = [V((math.cos(i * 2.39996) * math.sqrt(1 - z * z), math.sin(i * 2.39996) * math.sqrt(1 - z * z), z)) for i in range(30) for z in [1 - 2 * (i + .5) / 30]]
UPS = [V((math.cos(a) * math.sin(t), math.sin(a) * math.sin(t), math.cos(t))) for t, n, o in ((.12, 1, 0), (.55, 4, .4), (1.0, 5, .1)) for a in [o + 6.283 * i / n for i in range(n)]]; CONE = [V((0, 0, 1))] + [V((math.cos(a) * .36, math.sin(a) * .36, .93)) for a in (.3, 1.9, 3.4, 5.0)]
class Set:
    """One structure. put() adds a piece; pieces with the same id share collision and strength."""
    def __init__(s, name, ground=True): s.name = name; s.pieces = {}; s.recs = []; s.marks = {}; s.tri = 0; s.ground = ground; s.G = I4; s.pre = ''
    def at(s, M, pre=''):
        """Everything put inside 'with s.at(M, prefix)' is moved by M."""
        class C:
            def __enter__(c): c.o = (s.G, s.pre); s.G = s.G @ M; s.pre = s.pre + pre
            def __exit__(c, *a): s.G, s.pre = c.o
        return C()
    def mark(s, k, *p): p = (*(s.G @ V(p[:3])), *p[3:]); s.marks.setdefault(k, []).append([p[0], p[2], -p[1], *p[3:]])
    def put(s, b, id, kind='panel', mat='wood', boxes=(), state='both', inner=False, hp=None, ghost=False, sharp=38, **_):
        id = s.pre + id
        if s.G != I4:
            b.v = [(s.G @ V(v))[:] for v in b.v]; g = s.G.to_3x3().to_quaternion(); from mathutils import Quaternion as Q; nb = []
            for k in boxes: c = s.G @ V((k[0], -k[2], k[1])); q = g @ Q((k[9], k[6], -k[8], k[7])); nb.append([c.x, c.z, -c.y, *k[3:6], q.x, q.z, -q.y, q.w])
            boxes = nb
        p = s.pieces.setdefault(id, {'id': id, 'kind': kind, 'material': mat, 'boxes': []})
        if boxes and not p['boxes']: p['boxes'] = [[round(float(x), 4) for x in q] for q in boxes]
        if hp: p['hp'] = float(hp)
        if ghost: p['ghost'] = True
        if not b.f: return
        ob = b.obj('tmp', sharp); me = ob.data; me.calc_loop_triangles(); L = len(me.loops); vi = np.zeros(L, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[vi]
        no = np.array([c.vector[:] for c in me.corner_normals], np.float32); uv = np.zeros(L * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); tl = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); mi = np.zeros(L, np.int32); ctr = np.zeros((L, 3), np.float32); fn = np.zeros((L, 3), np.float32)
        for q in me.polygons: a, z = q.loop_start, q.loop_start + q.loop_total; mi[a:z] = q.material_index; ctr[a:z] = q.center; fn[a:z] = q.normal
        s.recs.append({'id': id, 'state': state, 'inner': inner, 'kind': kind, 'co': co, 'no': no, 'uv': uv.reshape(-1, 2), 'tri': tl.reshape(-1, 3), 'mat': [b.names[k] for k in range(len(b.names))], 'mi': mi, 'c': ctr, 'fn': fn}); s.tri += len(tl) // 3 if state != 'hurt' else 0; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    def bake(s, sky=None):
        sky = sky or getattr(s, 'sky', .48)
        """Shadowing in corners, darkness under roofs, where snow can land, and lamp light."""
        def tree(ok, tr=True):
            v, f, o = [], [], []; n = 0
            for r in s.recs:
                if ok(r) and not (tr and r['mat'] in (['glass'], ['snowcap'])): v += [V(p) for p in r['co']]; f += [tuple(int(k) + n for k in t) for t in r['tri']]; o += [r['id']] * len(r['tri']); n += len(r['co'])
            if s.ground: v += [V((-60, -60, 0)), V((60, -60, 0)), V((60, 60, 0)), V((-60, 60, 0))]; f += [(n, n + 1, n + 2), (n, n + 2, n + 3)]
            own[id(t := BVHTree.FromPolygons(v, f, all_triangles=True))] = o; return t
        own = {}; T0 = tree(lambda r: r['state'] != 'hurt' and r['kind'] not in ('rubble', 'window', 'door', 'glass')); TL = tree(lambda r: r['state'] != 'hurt' and r['kind'] not in ('rubble', 'window', 'glass') and not r['inner']); T1 = tree(lambda r: r['state'] != 'ok' and r['kind'] not in ('rubble', 'window', 'door', 'glass')) if any(r['state'] == 'hurt' for r in s.recs) else T0; lamps = [V((l[0], -l[2], l[1])) for l in s.marks.get('lamp', [])]
        for r in s.recs:
            n = len(r['co']); surf = np.zeros((n, 3), np.float32); bv = T1 if r['state'] == 'hurt' else T0; rub = r['kind'] == 'rubble'; memo = {}; ow = own[id(bv)]; torn = {k for k, m in enumerate(r['mat']) if m == 'splinter'}; round_ = {k for k, m in enumerate(r['mat']) if m in ('log', 'oldlog', 'char', 'tarlog', 'punalog')}; d = r['c'] - r['co']; l = np.linalg.norm(d, axis=1, keepdims=True) + 1e-6; pos = r['co'] + d / l * np.minimum(.035, l * .25)
            for i in range(n):
                N = r['no'][i]; key = (int(r['mi'][i]), *[round(q * 20) for q in pos[i].tolist()], *[round(q * 4) for q in N.tolist()]); hit = memo.get(key)
                if hit is None:
                    nv = V(N); p = V(pos[i]) + V(r['fn'][i]) * .014
                    if s.pieces[r['id']]['material'] == 'thick' and bv.ray_cast(p, nv, .3)[0] is not None: p = p + nv * .34  # a corner of the wall that lies under a moulding: nobody sees it, but its darkness would spread over the wall
                    if rub: hit = (.62 + .38 * max(0, nv.z), 1 if nv.z > -.1 else 0, 0)
                    else:
                        occ = w = 0
                        for d in DIRS:
                            k = nv.dot(d)
                            if k < .2: continue
                            w += k; h = bv.ray_cast(p, d, 1.2)[3]
                            if h is not None: occ += k * (1 - h / 1.2) ** .8
                        op = sum(bv.ray_cast(p, d, 25)[0] is None for d in UPS) / len(UPS); sk = sky(pos[i]) if callable(sky) else sky; sh = (1 - .8 * occ / max(w, .01)) * (sk + (1 - sk) * min(1, op * 1.5)); sn = sum(bv.ray_cast(p, d, 25)[0] is None for d in CONE) / 5 if nv.z > -.25 else 0; la = 0
                        for l in lamps:
                            q = l - p; D = q.length
                            if D < .16: la += .55; continue
                            c = max(0, nv.dot(q) / D) * .85 + .15
                            if D < 7 and TL.ray_cast(p, q / D, D - .16)[0] is None: la += c * 1.25 / (1 + (D / 1.5) ** 2)
                        near = bv.ray_cast(p, V(r['fn'][i]), .02) if r['kind'] in ('wall', 'roof', 'beam') and key[0] not in round_ else (None,) * 4; hid = near[2] is not None and near[2] < len(ow) and ow[near[2]] != r['id']
                        if hid or key[0] in torn: sh, sn = max(sh, .56 + .22 * max(0, nv.z) if key[0] in torn else .5), 0  # light it as it looks when the neighbour has been blown away
                        if getattr(s, 'smoke', None) and r['mat'][key[0]].startswith(('palo', 'laiva')): la = s.smoke(p, nv)  # a burnt house has no lamps: here it says how sooty the wall is
                        hit = (sh, sn, min(1, la))
                    memo[key] = hit
                surf[i] = hit
            r['surf'] = surf
def pack(name, sets):
    """Write structures to public/assets/models/<name>.ffm: JSON header, then vertex and index data."""
    mats, blob, out = [], bytearray(), []
    def put(a): o = len(blob); blob.extend(a.tobytes()); blob.extend(b'\0' * (-len(blob) % 4)); return o
    for s in sets:
        for p in s.pieces.values(): assert p['boxes'], f'{s.name}: {p["id"]} has no box'
        s.bake(); ids = {k: i for i, k in enumerate(s.pieces)}; meshes = []
        for grp in ('shell', 'inner', 'glass'):
            P, N, U, S, X, ranges = [], [], [], [], [], []; base = at = 0
            for r in s.recs:
                isg = np.array([m == 'glass' for m in r['mat']])[r['mi']]; t = r['tri']; tg = isg[t[:, 0]]; t = t[tg] if grp == 'glass' else (t[~tg] if (grp == 'inner') == bool(r['inner']) else t[:0])
                if not len(t): continue
                for m in r['mat']:
                    if m not in mats: mats.append(m)
                far = np.abs(r['uv'][t]).max((1, 2)) > 31
                if far.any():  # pictures repeat, so a triangle far out may just as well use the same place closer in: the file holds no more than 31
                    w = t[far].ravel(); sh = np.repeat(np.round(r['uv'][t[far]].mean(1)), 3, 0); n0 = len(r['co']); r = {**r, **{k: np.concatenate([r[k], r[k][w]]) for k in ('co', 'no', 'surf', 'mi')}, 'uv': np.concatenate([r['uv'], r['uv'][w] - sh])}; t = t.copy(); t[far] = np.arange(n0, n0 + len(w)).reshape(-1, 3)
                lay = np.array([mats.index(m) for m in r['mat']])[r['mi']]; use = np.unique(t); rec = np.zeros(len(use), [('p', '<i2', 3), ('n', 'i1', 3), ('u', '<i2', 2), ('s', 'u1', 4)]); c = r['co'][use]; o = r['no'][use]; uv = r['uv'][use]; rec['p'] = np.round(np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) * 1000).astype(np.int16); rec['n'] = np.round(np.stack([o[:, 0], o[:, 2], -o[:, 1]], 1) * 127).astype(np.int8); rec['u'] = np.round(np.clip(uv, -31, 31) * 1024).astype(np.int16); rec['s'][:, 0] = lay[use]; rec['s'][:, 1:] = np.round(np.clip(r['surf'][use], 0, 1) * 255).astype(np.uint8)
                q, inv = np.unique(rec, return_inverse=True); remap = np.zeros(len(r['co']), np.int64); remap[use] = inv.ravel(); x = remap[t].ravel() + base; P.append(q['p']); N.append(q['n']); U.append(q['u']); S.append(q['s']); X.append(x); base += len(q); rg = [ids[r['id']], ('both', 'ok', 'hurt').index(r['state']), at, len(x)]; at += len(x)
                if ranges and ranges[-1][:2] == rg[:2]: ranges[-1][3] += rg[3]
                else: ranges.append(rg)
            if base: big = base > 65535; n4 = np.concatenate(N); n4 = np.concatenate([n4, np.zeros((len(n4), 1), np.int8)], 1); meshes.append({'set': grp, 'verts': base, 'count': at, 'big': big, 'p': put(np.concatenate(P)), 'n': put(n4), 'u': put(np.concatenate(U)), 's': put(np.concatenate(S)), 'x': put(np.concatenate(X).astype(np.uint32 if big else np.uint16)), 'ranges': ranges})
        out.append({'name': s.name, 'marks': s.marks, 'pieces': list(s.pieces.values()), 'meshes': meshes})
    js = json.dumps({'mats': mats, 'structures': out}, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); p = os.path.join(MODELS, name + ('_s' if SUMMER else '') + '.ffm'); open(p, 'wb').write(struct.pack('<4sI', b'FFM1', len(js)) + js + bytes(blob)); print('PACK', name, os.path.getsize(p) // 1024, 'KB', ' '.join(f'{s.name}:{s.tri}' for s in sets))
def main(name, makers):
    """Without arguments: everything into <name>.ffm. With names after --: only those, each into its own file (so several can be built at once)."""
    want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; reset(); L = []
    for f in makers:
        if want and f.__name__ not in want: continue
        r = f(); r = r if isinstance(r, list) else [r]; L += r
        if want: pack(f.__name__, r)
    if not want: pack(name, L)

# ------------------------------------------------------------------ boarded walls
def cutrect(x0, x1, z0, top, holes):
    """Split a wall section into plain quads around its openings. top(x) = height of the upper edge."""
    xs = sorted({x0, x1, *[min(x1, max(x0, h[k])) for h in holes for k in (0, 1)]}); out = []
    for a, e in list(zip(xs, xs[1:])):  # a peak inside a section gets a cut of its own
        d, m = max((abs(top(a + (e - a) * i / 64) - top(a) - (top(e) - top(a)) * i / 64), a + (e - a) * i / 64) for i in range(65))
        if d > .03: xs.append(m)
    xs.sort()
    for a, e in zip(xs, xs[1:]):
        if e - a < .015: continue
        m = (a + e) / 2; z = z0
        for h in sorted((h for h in holes if h[0] < m < h[1]), key=lambda h: h[2]):
            t = min(top(a), top(e))
            if h[2] > z + .015 and z < t: out.append((a, e, z, z, min(h[2], t), min(h[2], t)) if h[2] < t else (a, e, z, z, top(a), top(e)))
            z = max(z, h[3])
        if max(top(a), top(e)) > z + .015: out.append((a, e, z, z, max(z, top(a)), max(z, top(e))))
    return out
def panel(s, id, M, x0, x1, z0, top, holes, out, inn, th=.16, kind='wall', mat='log', hp=None, ends=(False, False), seed=0, trim='white', core='wood', ustep=.155, inner_too=True, dirt=True):
    """Boarded wall section with a broken version: boards torn away in a ragged hole."""
    q = random.Random(seed); f = top if callable(top) else (lambda x: top); h = th / 2; ok, hurt, both = MB(), MB(), MB(); hs = [(a - .0, b_, c, d) for a, b_, c, d in holes if b_ > x0 and a < x1]; parts = cutrect(x0, x1, z0, f, hs); bx = []
    for a, e, za, ze, ta, te in parts:
        fine = lambda m: .38 if m in ('plaster', 'wallpaper', 'wallpaper2', 'whitewall') else .7  # smooth indoor walls show every step in the baked light
        quad(ok, [(a, -h, za), (e, -h, ze), (e, -h, te), (a, -h, ta)], out, M, cell=fine(out)); quad(ok, [(e, h, ze), (a, h, za), (a, h, ta), (e, h, te)], inn, M, cell=fine(inn))
        zt = (ta + te) / 2; bx.append(mbox(M, ((a + e) / 2, 0, (za + zt) / 2), ((e - a) / 2, h, max(.03, (zt - za) / 2))))
    def rim(b, y0=-h, y1=h):  # cut faces round the section and its openings
        for a, e, za, ze, ta, te in parts:
            for x, s_ in ((a, -1), (e, 1)):
                if abs(x - (x0 if s_ < 0 else x1)) < .01 or any(abs(x - (g[1] if s_ < 0 else g[0])) < .01 for g in hs): z_, t_ = (za, ta) if s_ < 0 else (ze, te); c = [(x, y0, z_), (x, y1, z_), (x, y1, t_), (x, y0, t_)]; quad(b, c if s_ > 0 else c[::-1], core, M, [(0, z_), (th, z_), (th, t_), (0, t_)] if s_ > 0 else [(0, t_), (th, t_), (th, z_), (0, z_)])
            quad(b, [(a, y0, ta), (e, y0, te), (e, y1, te), (a, y1, ta)], core, M, [(a, 0), (e, 0), (e, th), (a, th)]); quad(b, [(e, y0, ze), (a, y0, za), (a, y1, za), (e, y1, ze)], core, M, [(e, 0), (a, 0), (a, th), (e, th)])
    rim(ok)
    for sd, isend in ((-1, ends[0]), (1, ends[1])):  # torn board ends hidden inside the next section
        if isend: continue
        X = x0 if sd < 0 else x1; z = z0 + .02
        while z + .12 < f(X):
            if not any(g[0] - .3 < X + sd * .1 < g[1] + .3 and g[2] < z + .14 and g[3] > z for g in holes):
                L = q.uniform(.08, .36); yy = q.choice((-h + .026, -h + .026, h * .3)); Q = [(0, 0), (0, .13), (L * q.uniform(.45, .8), .13), (L, q.uniform(.05, .12)), (L * q.uniform(.3, .7), q.uniform(.02, .05)), (L * q.uniform(.4, .75), 0)]; v = [(X + sd * a, yy + w, z + c) for w in (-.012, .012) for a, c in Q]; n = len(Q); fl = lambda g: g if sd > 0 else g[::-1]; uv = [(a, c) for a, c in Q]
                both.add(v, [fl(list(range(n))[::-1])], [fl(uv[::-1])], out if yy < 0 else 'wood', False, M); both.add(v, [fl(list(range(n, 2 * n)))] + [fl((k, k + 1, k + 1 + n, k + n)) for k in range(1, n - 1)], [fl(uv)] + [fl([(0, k * .05), (.05, k * .05), (.05, k * .05 + .02), (0, k * .05 + .02)]) for k in range(1, n - 1)], 'splinter', False, M)
            z += q.uniform(.15, .4)
    # broken version
    zc = z0 + (f((x0 + x1) / 2) - z0) * q.uniform(.4, .62); xc = x0 + (x1 - x0) * q.uniform(.4, .6); rx = min(.62, (x1 - x0) * .36); rz = min(.72, (f(xc) - z0) * .4)
    hx0, hx1, hz0 = max(x0, xc - rx * 1.3 - .16), min(x1, xc + rx * 1.3 + .16), max(z0, zc - rz); n0 = max(2, round(2 * rz / ustep)); dz = 2 * rz / n0; hz1 = hz0 + n0 * dz; big = (hx0, hx1, hz0, hz1)
    for a, e, za, ze, ta, te in ([] if any(g[0] < hx1 and g[1] > hx0 and g[2] < hz1 and g[3] > hz0 for g in hs) else cutrect(x0, x1, z0, f, hs + [big])): quad(hurt, [(a, -h, za), (e, -h, ze), (e, -h, te), (a, -h, ta)], out, M); quad(hurt, [(e, h, ze), (a, h, za), (a, h, ta), (e, h, te)], inn, M)
    clash = any(g[0] < hx1 and g[1] > hx0 and g[2] < hz1 and g[3] > hz0 for g in hs)
    if clash: hx0, hx1, hz0 = x0, x1, z0; n0 = max(1, round((max(f(x0), f(x1)) - z0) / ustep)); dz = (max(f(x0), f(x1)) - z0) / n0
    tq = random.Random(seed + 991)
    for face, y, mt in ((-1, -h, out), (1, h, inn)):
        for i in range(n0):
            zl, zh = hz0 + i * dz, hz0 + (i + 1) * dz; m = (zl + zh) / 2; k = 1 - ((m - zc) / rz) ** 2; w = rx * math.sqrt(k) * q.uniform(.72, 1.2) if k > 0 else 0; o = q.uniform(-.09, .09); spans = [(hx0, hx1, 0, 0)] if w < .05 else [(hx0, xc - w + o, 0, 1), (xc + w + o, hx1, 1, 0)]
            for a, e, ja, je in spans:
                if e - a < .04: continue
                for a2, e2, za, ze, ta, te in cutrect(a, e, zl, lambda x: min(zh, f(x)), hs):
                    if max(ta, te) - za < .02: continue
                    sl = q.uniform(-.07, .07); A = a2 + (sl if ja and a2 == a else 0); A2 = a2 - (sl if ja and a2 == a else 0); E = e2 + (sl if je and e2 == e else 0); E2 = e2 - (sl if je and e2 == e else 0); tk = .024 * -face; P = [(A, y, za), (E, y, ze), (E2, y, te), (A2, y, ta)]; B = [(p[0], y + tk, p[2]) for p in P]; quad(hurt, P if face < 0 else P[::-1], mt, M); quad(hurt, B[::-1] if face < 0 else B, 'wood', M)
                    for on, u, v_ in ((je and e2 == e, 1, 2), (ja and a2 == a, 3, 0)):
                        if on:
                            w_ = tq.uniform(.25, .75); o_ = (1 if u == 1 else -1) * min(tq.uniform(.03, .17), (e2 - a2) * .6); tp = tuple(P[u][k] + (P[v_][k] - P[u][k]) * w_ + (o_ if k == 0 else 0) for k in range(3)); tb = (tp[0], tp[1] + tk, tp[2]); up_ = [(p[0], p[2]) for p in (P[u], tp, P[v_])]; fc = face < 0; fw = lambda g: g if fc else g[::-1]
                            hurt.add([P[u], tp, P[v_]], [fw((0, 1, 2))], [fw(up_)], mt, False, M); hurt.add([B[u], tb, B[v_]], [fw((2, 1, 0))], [fw(up_[::-1])], 'splinter', False, M)
                            for g0, g1, b0, b1 in ((P[v_], tp, tb, B[v_]), (tp, P[u], B[u], tb)): hurt.add([g0, g1, b0, b1], [fw((0, 1, 2, 3))], [fw([(0, 0), (.1, 0), (.1, .02), (0, .02)])], 'splinter', False, M)
    for k in range(2):  # studs seen through the hole
        x = xc + (k - .5) * rx * 1.1; t = f(x) - .03
        if not any(g[0] - .06 < x < g[1] + .06 for g in hs): hurt.box((x, 0, (z0 + t) / 2), (.07, th - .06, t - z0 - .02), 'wood', M=M)
    for k in range(7): a = q.uniform(0, 6.28); L = q.uniform(.14, .4); hurt.box((xc + math.cos(a) * rx * .85, q.uniform(-h, h) * .5, zc + math.sin(a) * rz * .8), (L, .02, .03), 'splinter', (q.uniform(-20, 20), math.degrees(-a) + q.uniform(-40, 40), q.uniform(-20, 20)), M=M)
    s.put(ok, id, kind, mat, bx, 'ok', hp=hp); s.put(hurt, id, kind, mat, bx, 'hurt', hp=hp); s.put(both, id, kind, mat, bx, 'both', hp=hp)
def window(s, id, M, x, w, z0, z1, th, trim='white', panes=(2, 3), casing=.1, sill=True, inside=True, snow=True):
    """Frame and glass for an opening. The frame is only for looks; the glass shatters."""
    f, g = MB(), MB(); h = th / 2; c = casing; H = z1 - z0; zc = (z0 + z1) / 2
    for y, on in ((-h - .012, True), (h + .012, inside)):
        if not on: continue
        for sx in (-1, 1): f.box((x + sx * (w / 2 + c / 2 - .01), y, zc), (c, .028, H + .04), trim, ch=.005, M=M)
        f.box((x, y, z1 + c / 2 - .01), (w + 2 * c + .04, .036, c), trim, ch=.005, M=M); f.box((x, y, z0 - c / 2 + .01), (w + 2 * c, .028, c), trim, ch=.005, M=M)
    if sill: f.box((x, -h - .05, z0 + .0), (w + 2 * c + .04, .12, .03), trim, ch=.005, M=M)
    if sill and snow: pillow(f, x - w / 2 - c, x + w / 2 + c, -h - .115, -h - .005, z0 + .015, .05, M=M, seed=x)
    for sx in (-1, 1): f.box((x + sx * (w / 2 - .01), 0, zc), (.08, th - .004, H), trim, M=M)  # as deep as the wall and a little into it, so no light slips past
    for sz, z in ((-1, z0), (1, z1)): f.box((x, 0, z - sz * .01), (w + .06, th - .006, .08), trim, M=M)
    for i in range(1, panes[0]): f.box((x - w / 2 + w * i / panes[0], 0, zc), (.045 if panes[0] == 2 else .03, .045, H - .08), trim, M=M)
    for i in range(1, panes[1]): f.box((x, 0, z0 + H * i / panes[1]), (w - .08, .035, .028), trim, M=M)
    s.put(f, id + 'f', 'window', 'wood', [mbox(M, (x, 0, zc), (w / 2, h, H / 2))], ghost=True); bx = []
    for j in range(panes[1]):  # every pane is its own box, so each one cracks and breaks by itself
        for i in range(panes[0]):
            a, e = x - w / 2 + max(.035, w * i / panes[0] + .005), x - w / 2 + min(w - .035, w * (i + 1) / panes[0] - .005); k, t = z0 + max(.035, H * j / panes[1] + .005), z0 + min(H - .035, H * (j + 1) / panes[1] - .005); bx.append(mbox(M, ((a + e) / 2, .004, (k + t) / 2), ((e - a) / 2, .012, (t - k) / 2)))
            quad(g, [(a, -.001, k), (e, -.001, k), (e, -.001, t), (a, -.001, t)], 'glass', M); quad(g, [(e, .009, k), (a, .009, k), (a, .009, t), (e, .009, t)], 'glass', M)
    s.put(g, id + 'g', 'glass', 'glass', bx)
def door(s, id, M, x, w, h, th, mat='door', open_=105, hinge=-1, z0=0, trim='white', casing=.1, planks=True, out=-1):
    """Door hanging open plus its frame. out = -1 opens outward."""
    leaf(s, id, M, x, w, h, th, mat, open_, hinge, z0, out); doorframe(s, id + 'fr', M, x, w, h, th, z0, trim, casing)
def doubledoor(s, id, M, x, w, h, th, mat='door', open_=100, z0=0, trim='white', casing=.1, out=-1):
    """Two leaves in one wide frame, with nothing in the middle when they stand open."""
    for i, q in enumerate((-1, 1)): leaf(s, f'{id}{i}', M, x + q * w / 4, w / 2, h, th, mat, open_, q, z0, out)
    doorframe(s, id + 'fr', M, x, w, h, th, z0, trim, casing)
def leaf(s, id, M, x, w, h, th, mat, open_, hinge, z0, out):
    d = MB(); L = M @ T(x + hinge * (w / 2 + .025), out * (th / 2 + .02), z0) @ T(rz=open_ * hinge * (1 if out > 0 else -1) * -1) @ T(-hinge * w / 2, 0, h / 2); d.box((0, 0, 0), (w - .04, .045, h - .04), mat, ch=.008, grain=2, M=L)
    for z in (-h * .32, h * .3): d.box((0, -.03, z), (w - .1, .025, .12), mat, ch=.005, M=L); d.box((0, .03, z), (w - .1, .025, .12), mat, ch=.005, M=L)
    for sy in (-1, 1): d.box((-hinge * (w / 2 - .1), sy * .045, 0), (.03, .05, .13), 'iron', ch=.006, M=L)
    s.put(d, id, 'door', 'wood', [mbox(L, (0, 0, 0), (w / 2 - .02, .03, h / 2 - .02))])
def doorframe(s, id, M, x, w, h, th, z0, trim, casing):
    f = MB()
    for y in (-th / 2 - .012, th / 2 + .012):
        for sx in (-1, 1): f.box((x + sx * (w / 2 + casing / 2 - .01), y, z0 + h / 2 + .02), (casing, .03, h + .04), trim, ch=.005, M=M)
        f.box((x, y, z0 + h + casing / 2), (w + 2 * casing + .04, .036, casing), trim, ch=.005, M=M)
    for sx in (-1, 1): f.box((x + sx * (w / 2 + .005), 0, z0 + h / 2), (.1, th - .004, h), trim, M=M)  # reaches into the wall, so no light slips past
    f.box((x, 0, z0 + h + .005), (w + .1, th - .006, .1), trim, M=M); s.put(f, id, 'window', 'wood', [mbox(M, (x, 0, z0 + h / 2), (w / 2, th / 2, h / 2))], ghost=True)
def wall(s, id, M, L, z0, z1, wins=(), doors=(), out='red', inn='plaster', th=.16, step=1.3, levels=2, top=None, corner=(True, True), trim='white', seed=0, hp=None, mat='log', winkw={}, frames=True, make=None, core='wood', zs=None, cuts=()):
    """Whole wall from x = 0 to L in sections. wins: (centre, width, z0, z1); doors: (centre, width, height)."""
    holes = [(c - w / 2, c + w / 2, a, b_) for c, w, a, b_ in wins] + [(c - w / 2, c + w / 2, z0 - .01, z0 + h) for c, w, h in doors]; n = max(1, round(L / step)); xs = [L * i / n for i in range(n + 1)]
    for i in range(1, n):  # keep section edges out of openings
        for a, e, *_ in holes:
            if a - .08 < xs[i] < e + .08: xs[i] = a - .1 if xs[i] - a < e - xs[i] else e + .1
    for c in cuts:  # section edges where an inner wall meets this one, so that every room has its own wallpaper
        i = min(range(1, n), key=lambda i: abs(xs[i] - c)); xs[i] = c
    t = top or (lambda x: z1); zs = zs or [z0 + (z1 - z0) * k / levels for k in range(levels + 1)]; levels = len(zs) - 1; at_ = lambda m, k, x: at_(m(x), k, x) if callable(m) else at_(m[k], k, x) if isinstance(m, (list, tuple)) else m  # out and inn may differ from level to level, or along the wall
    for i in range(n):
        for k in range(levels):
            f = (lambda x: t(x)) if k == levels - 1 else (lambda x, z=zs[k + 1]: z)
            if xs[i + 1] - xs[i] < .06: continue
            (make or panel)(s, f'{id}{i}{k}', M, xs[i], xs[i + 1], zs[k], f, holes, at_(out, k, (xs[i] + xs[i + 1]) / 2), at_(inn, k, (xs[i] + xs[i + 1]) / 2), th, ends=(i == 0, i == n - 1), seed=seed * 97 + i * 7 + k, hp=hp, mat=mat, core=core)
    if trim:
        for on, x in ((corner[0], 0), (corner[1], L)):
            if on:
                sx = 1 if x == 0 else -1
                for k in range(levels): za, zb = zs[k], t(x) if k == levels - 1 else zs[k + 1]; b = MB(); b.box((x + sx * .045, -th / 2 - .014, (za + zb) / 2), (.15, .03, zb - za), trim, M=M); s.put(b, f'{id}c{int(x > 0)}{k}', 'window', 'wood', [mbox(M, (x + sx * .3, 0, (za + zb) / 2), (.2, th / 2, (zb - za) / 2 - .02))], ghost=True)
    if frames:
        for i, (c, w, a, b_) in enumerate(wins): window(s, f'{id}w{i}', M, c, w, a, b_, th, trim or 'wood', **winkw)
    return holes
def trims(s, id, M, L, y, z, d, h, step=1.9, mat='white', over=.03):
    """A long board along a wall, in sections that fall together with the wall behind them."""
    n = max(1, round(L / step))
    for i in range(n): a, e = L * i / n - (over if i == 0 else 0), L * (i + 1) / n + (over if i == n - 1 else 0); b = MB(); b.box(((a + e) / 2, y, z), (e - a, d, h), mat, M=M); s.put(b, f'{id}{i}', 'window', 'wood', [mbox(M, ((a + e) / 2, 0, z - .1), ((e - a) / 2 - .05, .1, .3))], ghost=True)
def sides(W, D):
    """Frames for the four walls of a W x D house, seen from outside left to right: south, east, north, west."""
    return T(-W / 2, -D / 2), T(W / 2, -D / 2, rz=90), T(W / 2, D / 2, rz=180), T(-W / 2, D / 2, rz=270)

# ------------------------------------------------------------------ roofs, floors, stairs
def slope(s, id, M, X0, X1, L, nx, nj, snow=.2, under='planks', cover=None, bare=None, edge=(1, 1), hp=70, mat='wood', rafter=1.1, seed=0, eave='white', tight=(0, 0)):
    """One roof slope in sections. M: x along the ridge, y up the slope, z out of the roof. bare(x, y) > 0 = snow has slid off."""
    sn = 0 if SUMMER else snow; cover = cover or ('shingle' if SUMMER else None)
    def top(x, y): ed = min(1, max(0, (y + .1) / .32)) * min(1, max(0, (x - X0 + .1) / .3) if edge[0] else 1) * min(1, max(0, (X1 + .1 - x) / .3) if edge[1] else 1); q = (sn + sn * .28 * nz(x * .9 + seed, y * .9)) * math.sqrt(max(0, ed)); k = bare(x, y) if bare else 0; return .062 + q * max(0, 1 - max(0, k) * 1.6) - (.05 if k > .6 else 0)
    for i in range(nx):
        a, e = X0 + (X1 - X0) * i / nx, X0 + (X1 - X0) * (i + 1) / nx
        for j in range(nj):
            t0, t1 = L * j / nj, L * (j + 1) / nj; b = MB(); m = (t0 + t1) / 2; nb = max(2, round((t1 - t0) / .2))
            for k in range(nb): y = t0 + (t1 - t0) * (k + .5) / nb; b.box(((a + e) / 2, y, .03), (e - a - .004, (t1 - t0) / nb - .012, .035), under, grain=0, M=M)
            quad(b, [(a, t1, .049), (e, t1, .049), (e, t0, .049), (a, t0, .049)], 'dark', M, cell=9)
            nr = max(1, round((e - a) / rafter))
            for k in range(nr): b.box((a + (e - a) * (k + .5) / nr, m, -.05), (.08, t1 - t0, .12), 'wood', grain=1, M=M)
            if cover: quad(b, [(a, t0 - (.05 if j == 0 else 0), .066), (e, t0 - (.05 if j == 0 else 0), .066), (e, t1, .066), (a, t1, .066)], cover, M, [(a, t0), (e, t0), (e, t1), (a, t1)])
            if sn: # snow with closed edges
                xa, xe = a - (.1 if i == 0 and edge[0] else 0), e + (.1 if i == nx - 1 and edge[1] else 0); ya, ye = t0 - (.1 if j == 0 else 0), t1 + (.02 if j == nj - 1 else 0); gx, gy = max(4, round((xe - xa) / .3)), max(4, round((ye - ya) / .3)); grid(b, xa, xe, ya, ye, top, 'snowcap', gx, gy, M=M)
                for x, fl in ((xa, True), (xe, False)): v = [(x, ya + (ye - ya) * q / gy, z) for q in range(gy + 1) for z in (.05, max(.05, top(x, ya + (ye - ya) * q / gy)))]; f = [(2 * q, 2 * q + 2, 2 * q + 3, 2 * q + 1) for q in range(gy)]; f = [z[::-1] for z in f] if fl else f; b.add(v, f, [[(v[z][1], v[z][2]) for z in q] for q in f], 'snowcap', False, M)
                for y, fl in ((ya, False), (ye, True)): v = [(xa + (xe - xa) * q / gx, y, z) for q in range(gx + 1) for z in (.05, max(.05, top(xa + (xe - xa) * q / gx, y)))]; f = [(2 * q, 2 * q + 2, 2 * q + 3, 2 * q + 1) for q in range(gx)]; f = [z[::-1] for z in f] if fl else f; b.add(v, f, [[(v[z][0], v[z][2]) for z in q] for q in f], 'snowcap', False, M)
            if eave and j == 0: b.box(((a + e) / 2, t0 - .02, -.02), (e - a, .028, .17), eave, grain=0, M=M)
            for on, x in ((i == 0 and edge[0], a - .02), (i == nx - 1 and edge[1], e + .02)):
                if on and eave: b.box((x, m, -.02), (.028, t1 - t0 + .02, .18), eave, grain=1, M=M)
            s.put(b, f'{id}{i}{j}', 'roof', mat, [mbox(M, ((a + e) / 2, m, .08), ((e - a) / 2, (t1 - t0) / 2, .09))], hp=hp)
def slopeM(side, D, top, pitch, ov):
    """Frame of a slope on the south (-1) or north (1) side of a ridge along x."""
    t = math.tan(rad(pitch)); return Matrix.Translation((0, side * (D / 2 + ov), top - ov * t + .06)) @ Matrix.Rotation(rad(180 if side > 0 else 0), 4, 'Z') @ Matrix.Rotation(rad(pitch), 4, 'X')
def gable_roof(s, W, D, top, pitch, ov=.5, ovx=.45, nx=4, nj=2, x0=None, x1=None, ridge=True, **k):
    X0, X1 = (x0 if x0 is not None else -W / 2 - ovx), (x1 if x1 is not None else W / 2 + ovx); L = (D / 2 + ov) / math.cos(rad(pitch)); ex = k.pop('edge', (1, 1)); bare = k.pop('bare', None)
    for side in (-1, 1): a, e = (X0, X1) if side < 0 else (-X1, -X0); slope(s, f'r{"ab"[side > 0]}', slopeM(side, D, top, pitch, ov), a, e, L, nx, nj, edge=ex if side < 0 else ex[::-1], seed=side * 3, bare=(lambda x, y, sd=side: bare(x if sd < 0 else -x, y, sd)) if bare else None, **k)
    zr = top + D / 2 * math.tan(rad(pitch))
    if ridge:
        n = max(1, round((X1 - X0) / 2.6))
        for i in range(n): a, e = X0 + .05 + (X1 - X0 - .1) * i / n, X0 + .05 + (X1 - X0 - .1) * (i + 1) / n; b = MB(); b.box(((a + e) / 2, 0, zr - .12), (e - a, .11, .2), 'wood', ch=.008); b.box(((a + e) / 2, 0, zr + .025), (e - a, .1, .02), 'dark'); SUMMER and [b.box(((a + e) / 2, sy * .085, zr + .085 - .085 * math.tan(rad(pitch))), (e - a + .02, .2, .026), 'planks', (-sy * pitch, 0, 0), grain=1) for sy in (-1, 1)]; s.put(b, f'ridge{i}', 'beam', 'wood', [box((a + e) / 2, 0, zr - .12, (e - a) / 2, .08, .1)], hp=90)
    return zr
def gable(s, id, M, D, z0, pitch, out, inn, th=.16, cols=4, wins=(), trim='white', drop=.0, seed=0, hp=None, winkw={}):
    """Triangle above an end wall; M as for the wall below it, x from 0 to D."""
    t = math.tan(rad(pitch)); f = lambda x: z0 + max(.02, min(x, D - x) * t - drop); holes = [(c - w / 2, c + w / 2, a, b_) for c, w, a, b_ in wins]; xs = [D * i / cols for i in range(cols + 1)]
    for i in range(cols): panel(s, f'{id}{i}', M, xs[i], xs[i + 1], z0, f, holes, out, inn, th, ends=(i == 0, i == cols - 1), seed=seed + i * 5, hp=hp)
    for i, (c, w, a, b_) in enumerate(wins): window(s, f'{id}w{i}', M, c, w, a, b_, th, trim or 'wood', **winkw)
def floor(s, id, x0, x1, y0, y1, z, nx=1, ny=1, th=.05, mat='floor', joist=True, kind='fixed', hole=None, inner=False, hp=80, ceiling=None, board=.17):
    """Floor boards running along y, with joists. Upper floors use kind='beam' so they can fall. hole = (x0, x1, y0, y1) for stairs."""
    for i in range(nx):
        for j in range(ny):
            a, e, c, d = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny; b = MB(); bx = []; n = max(1, round((e - a) / board)); R4 = [(a, e, c, d)]
            if hole and hole[0] < e - .01 and hole[1] > a + .01 and hole[2] < d - .01 and hole[3] > c + .01: h = (max(a, hole[0]), min(e, hole[1]), max(c, hole[2]), min(d, hole[3])); R4 = [r for r in ((a, h[0], c, d), (h[1], e, c, d), (h[0], h[1], c, h[2]), (h[0], h[1], h[3], d)) if r[1] - r[0] > .03 and r[3] - r[2] > .03]
            if kind == 'fixed': quad(b, [(a, c, z - th - .02), (e, c, z - th - .02), (e, d, z - th - .02), (a, d, z - th - .02)], 'dark', cell=9)
            for p, q, u, w in R4:
                m = max(1, round((q - p) / board)); bx.append(box((p + q) / 2, (u + w) / 2, z - .05, (q - p) / 2, (w - u) / 2, .05))
                for k in range(m): b.box((p + (q - p) * (k + .5) / m, (u + w) / 2, z - th / 2), ((q - p) / m, w - u, th), mat, grain=1)
                if w - u > 1.1:  # walking surface with light sampled along the boards, not only at their ends
                    for k in range(m): xa, xb = p + (q - p) * k / m, p + (q - p) * (k + 1) / m; o, g = (k * .618 + i * .3) % 1 * 2.4, .004; quad(b, [(xa + g, u, z + .0015), (xb - g, u, z + .0015), (xb - g, w, z + .0015), (xa + g, w, z + .0015)], mat, None, [(u + o, xa + o), (u + o, xb + o), (w + o, xb + o), (w + o, xa + o)], .6)
                if ceiling: zc = z - max(.1, th + .015); quad(b, [(p, w, zc), (q, w, zc), (q, u, zc), (p, u, zc)], ceiling, None, [(p, w), (q, w), (q, u), (p, u)])
                elif joist:
                    for k in range(max(1, round((w - u) / .7))): b.box(((p + q) / 2, u + (w - u) * (k + .5) / max(1, round((w - u) / .7)), z - th - .06), (q - p, .07, .12), 'wood', grain=0)
            s.put(b, f'{id}{i}{j}', kind, 'wood', bx, inner=inner, hp=hp if kind != 'fixed' else None)
def stairs(s, id, M, w, rise, n, run=.25, rail=0, mat='floor', kind='panel', hp=140, skirt=True):
    """Straight flight climbing along +y from z = 0; x is centred. rail = -1, 1 or 0 for none, 2 for both."""
    b = MB(); bx = []; h = rise / n
    for i in range(n): b.box((0, (i + .5) * run, (i + 1) * h - .022), (w, run + .03, .045), mat, ch=.006, grain=0, M=M); b.box((0, i * run + .012, (i + .5) * h), (w - .04, .02, h), mat, grain=0, M=M); bx.append(mbox(M, (0, (i + .5) * run, (i + .5) * h + .5 * h - .06), (w / 2, run / 2 + .01, .06)))
    a = math.atan2(rise, n * run); L = math.hypot(rise, n * run)
    for sx in (-1, 1): b.box((sx * (w / 2 + .01), n * run / 2, rise / 2 - .06), (.045, L, .26), 'wood', (math.degrees(a), 0, 0), M=M)
    for sx in ((-1, 1) if rail == 2 else (rail,) if rail else ()):
        for i in range(0, n + 1, 3): b.box((sx * (w / 2 - .01), min(i, n - .5) * run, min(i, n - .5) * h + .45), (.05, .05, .9), 'wood', M=M)
        b.box((sx * (w / 2 - .01), n * run / 2, rise / 2 + .93), (.06, L, .05), 'wood', (math.degrees(a), 0, 0), ch=.01, M=M)
    s.put(b, id, kind, 'wood', bx, hp=hp)
def tornboard(b, at, size, mat, turn, q):
    """Loose board, both ends broken off in points."""
    L, W, t = size[0] / 2, size[1] / 2, size[2] / 2; M = T(*at, *turn); e = lambda s_: [(s_ * L * q.uniform(.8, 1), -W), (s_ * L * q.uniform(.86, 1.08), -W * q.uniform(.2, .6)), (s_ * L * q.uniform(.7, .88), W * q.uniform(-.1, .3)), (s_ * L * q.uniform(.85, 1.05), W)]
    Q = e(1) + e(-1)[::-1]; n = 8; v = [(x, y, z) for z in (-t, t) for x, y in Q]; b.add(v, [list(range(n, 2 * n)), list(range(n))[::-1], (7, 0, n, n + 7), (3, 4, n + 4, n + 3)], [Q, Q[::-1], [(-L, 0), (L, 0), (L, 2 * t), (-L, 2 * t)], [(L, 0), (-L, 0), (-L, 2 * t), (L, 2 * t)]], mat, False, M)
    ed = [0, 1, 2, 4, 5, 6]; b.add(v, [(k, k + 1, k + 1 + n, k + n) for k in ed], [[(0, 0), (.07, 0), (.07, .03), (0, .03)]] * 6, 'splinter', False, M)
def rubble(s, id, x, y, w, d, h=.5, mats=('red', 'white', 'planks'), z=.1, n=16, seed=0, logs=0):
    """Heap that appears when what stood there has come down."""
    q = random.Random(seed + 77); b = MB(); grid(b, x - w / 2, x + w / 2, y - d / 2, y + d / 2, lambda X, Y: z + max(0, 1 - ((X - x) / w * 2) ** 2) * max(0, 1 - ((Y - y) / d * 2) ** 2) * h * (.8 + .4 * nz(X * 2.6 + seed, Y * 2.6) + .16 * nz(X * 9 + seed, Y * 9)), 'debris', max(6, int(w / .3)), max(6, int(d / .3)))
    for k in range(n): p, r = q.uniform(-.44, .44), q.uniform(-.44, .44); tornboard(b, (x + p * w, y + r * d, z + h * (1 - (2 * p) ** 2) * (1 - (2 * r) ** 2) + q.uniform(-.02, .16)), (q.uniform(.5, 1.7), q.uniform(.12, .2), .028), q.choice(mats), (q.uniform(-24, 24), q.uniform(-30, 30), q.uniform(0, 180)), q)
    for k in range(logs): p, r = q.uniform(-.3, .3), q.uniform(-.34, .34); le = q.uniform(.5, 1.2); log(b, 'x', -le, le, (0, 0), .11, seed + k, 'seam', 'seam', M=T(x + p * w, y + r * d, z + h * .7 + q.uniform(-.05, .12), q.uniform(-8, 8), q.uniform(-22, 22), q.uniform(0, 180)))
    s.put(b, id, 'rubble', 'wood', [box(x, y, z + h * .2, w * .42, d * .42, h * .28)])
def chimney(s, x, y, z0, zs, w=.62, base=None, hearth=None, stone='brick'):
    """Brick stack in sections up through the roof. zs: heights of the section joints."""
    z = z0
    for i, t in enumerate(zs):
        b = MB(); W = base if base and i == 0 else (w, w); b.box((x, y, (z + t) / 2), (W[0], W[1], t - z), stone, ch=.012, grain=0); last = i == len(zs) - 1
        if last: b.box((x, y, t + .03), (W[0] + .12, W[1] + .12, .09), 'concrete', ch=.015); b.box((x, y, t + .1), (W[0] - .1, W[1] - .1, .1), stone); pillow(b, x - W[0] / 2 - .05, x + W[0] / 2 + .05, y - W[1] / 2 - .05, y + W[1] / 2 + .05, t + .075, .1); s.mark('smoke', x, y, t + .25)
        s.put(b, f'chim{i}', 'chimney', 'brick', [box(x, y, (z + t) / 2, W[0] / 2, W[1] / 2, (t - z) / 2)], hp=700 if i == 0 else 260); z = t
def lamp(s, x, y, z, id='lamp', drop=True):
    """Oil lamp on a rod from whatever is above it (beam, ceiling, landing); its light is baked into the room."""
    v, f = [], []
    for r in s.recs:
        if r['state'] == 'hurt' or r['kind'] in ('rubble', 'glass', 'door'): continue
        n = len(v); v += [V(p) for p in r['co']]; f += [tuple(int(q) + n for q in t) for t in r['tri']]
    top = BVHTree.FromPolygons(v, f, all_triangles=True).ray_cast(s.G @ V((x, y, z + .2)), V((0, 0, 1)))[0]; assert top, f'{s.name}: nothing above {id}'; hang = top.z - (s.G @ V((x, y, z))).z; print('LAMP', s.name, id, 'rod', round(hang, 2)); b = MB(); b.lathe([(0, hang - .05), (.035, hang - .045), (.045, hang + .01)], 'iron', 10, M=T(x, y, z)); b.tube([(x, y, z + hang), (x, y, z + .16)], .006, 'iron', 5); b.lathe([(.16, .07), (.03, .17), (.027, .163), (.152, .068), (.16, .07)], 'tinwhite', 12, M=T(x, y, z)); b.lathe([(.026, -.02), (.045, .02), (.045, .07), (.022, .13)], 'flame', 10, M=T(x, y, z)); b.lathe([(.0, -.1), (.05, -.1), (.06, -.05), (.03, -.02)], 'brass', 10, M=T(x, y, z)); s.put(b, id, 'window', 'steel', [box(x, y, z + .1, .1, .1, .2)], inner=True, ghost=True, hp=8); s.mark('lamp', x, y, z + .02)

# ------------------------------------------------------------------ log walls
def logwall(s, id, M, L, z0, n, step=.2, r=.115, cut=1.25, wins=(), doors=(), lift=0, mat='log', cross=.24, group=6, seed=0, first=None, last=None, frames=True, trim='wood', hp=None, snowmat='log', winkw={}, sill=False):
    """Wall of n logs from x = 0 to L. wins: (centre, width, z0, z1), doors: (centre, width, height), heights from z0. sill: squared beam at the bottom, so no daylight slips in between floor and round logs."""
    holes = [(c - w / 2, c + w / 2, z0 + a, z0 + b_) for c, w, a, b_ in wins] + [(c - w / 2, c + w / 2, z0 - 1, z0 + h) for c, w, h in doors]; m = max(1, round(L / cut)); xs = [L * i / m for i in range(m + 1)]
    for i in range(1, m):
        for a, e, *_ in holes:
            if a - .1 < xs[i] < e + .1: xs[i] = a - .12 if xs[i] - a < e - xs[i] else e + .12
    lv = max(1, round(n / group)); per = [n * k // lv for k in range(lv + 1)]
    for i in range(m):
        a, e = xs[i], xs[i + 1]
        if e - a < .06: continue
        fi, la = i == 0 and first is None, i == m - 1 and last is None
        for k in range(lv):
            both, ok, hurt = MB(), MB(), MB(); cs = range(per[k], per[k + 1]); q = random.Random(seed * 31 + i * 7 + k); pick = q.sample(list(cs), min(2, len(cs))); any_ = False
            for c in cs:
                z = z0 + lift + r + c * step; sd = c * 13 + seed * 101; hs = [h for h in holes if h[2] - .02 < z < h[3] + .02 and h[1] > a and h[0] < e]; A, E = a - (cross if fi else 0), e + (cross if la else 0); iv = [(A, E)]
                for h in hs: iv = [t for p in iv for t in ((p[0], min(p[1], h[0])), (max(p[0], h[1]), p[1])) if t[1] - t[0] > .03]
                for u, w in iv:
                    ea = 'cut' if (u == A and (i == 0)) or any(abs(u - h[1]) < .01 for h in hs) else 'seam'; ee = 'cut' if (w == E and i == m - 1) or any(abs(w - h[0]) < .01 for h in hs) else 'seam'; any_ = True; near = [h for h in holes if h[2] - .02 < z < h[3] + .02]; fit = lambda t: max(.05, min(1, t / .26)); room = (fit(min([u - h[1] for h in near if h[1] <= u + .001] + [1])), fit(min([h[0] - w for h in near if h[0] >= w - .001] + [1])))
                    if c in pick and not hs: log(ok, 'x', u, w, (0, z), r, sd, ea, ee, mat, M=M, room=room); g = q.uniform(.12, .3); x = u + (w - u) * q.uniform(.38, .62); log(hurt, 'x', u, x - g, (0, z), r, sd, ea, 'seam', mat, M=M); log(hurt, 'x', x + g, w, (0, z), r, sd, 'seam', ee, mat, M=M)
                    else: log(both, 'x', u, w, (0, z), r, sd, ea, ee, mat, M=M, room=room)
            if sill and k == 0:
                iv = [(a, e)]
                for c, w, _ in doors: iv = [t for p in iv for t in ((p[0], min(p[1], c - w / 2)), (max(p[0], c + w / 2), p[1])) if t[1] - t[0] > .03]
                for u, w in iv: both.box(((u + w) / 2, 0, z0 + lift / 2 - .005), (w - u, r * 1.6, lift + .11), mat, grain=0, M=M); any_ = True
            if not any_: continue
            za, zb = z0 + lift + per[k] * step, z0 + lift + per[k + 1] * step + .02; bx = [mbox(M, ((p + t) / 2, 0, (u + w) / 2), ((t - p) / 2, r * .85, (w - u) / 2)) for p, t, u, _, w, _ in cutrect(a, e, za, lambda x: zb, holes)]
            for b, st in ((both, 'both'), (ok, 'ok'), (hurt, 'hurt')): s.put(b, f'{id}{i}{k}', 'wall', 'log', bx, st, hp=hp)
    if frames:
        for i, (c, w, a, b_) in enumerate(wins): window(s, f'{id}w{i}', M, c, w, z0 + a, z0 + b_, r * 2 + .06, trim, **{'casing': .09, 'panes': (2, 2), **winkw})
def loggable(s, id, M, D, z0, pitch, step=.2, r=.115, mat='log', seed=0, drop=0, hatch=None):
    """hatch = (width, from, to) above z0: a hole in the middle."""
    t = math.tan(rad(pitch)); H = D / 2 * t
    for h in (0, 1):
        b = MB(); k = 0
        while True:
            z = r + k * step; y = D / 2 - (z + r * .6 + drop) / t; k += 1
            if y < .12: break
            g = hatch[0] / 2 if hatch and hatch[1] < z < hatch[2] else 0
            if y > g + .1: log(b, 'x', *((D / 2 - y, D / 2 - g) if h == 0 else (D / 2 + g, D / 2 + y)), (0, z0 + z), r, k * 13 + seed * 31 + 400, 'cut' if h == 0 or g else 'seam', 'seam' if h == 0 and not g else 'cut', mat, M=M)
        c = D / 4 if h == 0 else D * 3 / 4; sg = 1 if h == 0 else -1; w_ = (D * .38 - hatch[0] / 2) / 2 if hatch else 0; s.put(b, f'{id}{h}', 'wall', 'log', [mbox(M, (c + sg * D * .06, 0, z0 + hatch[1] / 2), (D * .19, r * .85, hatch[1] / 2)), mbox(M, (D / 2 - sg * (hatch[0] / 2 + w_), 0, z0 + (hatch[1] + H * .52) / 2), (w_, r * .85, (H * .52 - hatch[1]) / 2)), mbox(M, (D / 2 - sg * (hatch[0] / 2 + .42), 0, z0 + (H * .52 + hatch[2]) / 2), (.42, r * .85, (hatch[2] - H * .52) / 2)), mbox(M, (c + sg * D * .16, 0, z0 + (hatch[2] + H * .86) / 2), (D * .09, r * .85, (H * .86 - hatch[2]) / 2))] if hatch else [mbox(M, (c + sg * D * .06, 0, z0 + H * .26), (D * .19, r * .85, H * .26)), mbox(M, (c + sg * D * .16, 0, z0 + H * .68), (D * .09, r * .85, H * .17))])
