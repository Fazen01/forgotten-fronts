"""Furniture of the town houses. Same names, places and collision boxes as in houses.py / kit44.py / kitcity.py, but the carving, drawers, buttons and
patterns come from the two sheets of tools/gen/home.py, so each piece costs fewer triangles than the plain one it replaces."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gen')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitcity import *
import kitcity as old, houses as oldh
import ast
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gen', 'home.py'), encoding='utf8').read().split('\n')
R = {k: v for l in _src if l[:4] in ('A = ', 'B = ') for k, v in ast.literal_eval(l[4:]).items()}  # where each picture lies on its sheet
WOOD = {'darkwood': 'kalu', 'furniture': 'kalut', 'tealv': 'kalup', 'brown': 'kaluw', 'oldcut': 'kaluo', 'planks': 'kalut', 'greentrim': 'kalup', 'wood': 'kalut', 'white': 'kaluc'}
wd = lambda m: WOOD.get(m, m)
HOME = {k for k in R if k in ('tile', 'frieze', 'fire', 'iron', 'button', 'seat', 'raanu', 'sheet', 'pillow', 'linen', 'cloth', 'castle', 'man', 'pleat', 'lake', 'flowers', 'rug', 'ryijy', 'curtain', 'register', 'hella', 'mirror', 'press', 'typer', 'china', 'apple', 'potato', 'cabbage', 'onion', 'egg', 'fish', 'drum', 'lamph', 'mech')}
def uvs(r, part=(0, 0, 1, 1)):
    x0, y0, x1, y1 = R[r] if isinstance(r, str) else r; w, h = x1 - x0, y1 - y0; a, c, e, g = part; X0, X1, Y0, Y1 = round(x0 + 1 + a * (w - 2)), round(x0 + 1 + e * (w - 2)), round(y1 - 1 - c * (h - 2)), round(y1 - 1 - g * (h - 2)); return [(X0 / 1024, 1 - Y0 / 1024), (X1 / 1024, 1 - Y0 / 1024), (X1 / 1024, 1 - Y1 / 1024), (X0 / 1024, 1 - Y1 / 1024)]
def pic(b, p, r, mat, M=None, part=(0, 0, 1, 1), turn=0):
    """One flat face showing a picture: corners counter-clockwise from the lower left, seen from outside."""
    u = uvs(r, part); u = u[turn:] + u[:turn]; b.add(p, [(0, 1, 2, 3)], [u], mat, False, M)
def grainuv(b, L, H, up=False, k=0):
    q = random.Random(b.n * 7 + k); w, h = min(506, max(8, L * 290)), min(250, max(6, H * 290)); x, y = q.uniform(2, 508 - w), q.uniform(2, 253 - h); U = lambda a, c: (round(x + a * w) / 1024, 1 - round(y + c * h) / 1024); return [U(0, 0), U(1, 0), U(1, 1), U(0, 1)] if not up else [U(0, 0), U(0, 1), U(1, 1), U(1, 0)]
def plank(b, p, mat, M=None, up=False):
    """Flat face of polished wood; up = the grain runs from bottom to top."""
    P = [V(q) for q in p]; L, H = max((P[1] - P[0]).length, (P[2] - P[3]).length), max((P[3] - P[0]).length, (P[2] - P[1]).length); b.add(p, [(0, 1, 2, 3)], [grainuv(b, H if up else L, L if up else H, up)], mat, False, M)
def faces(x0, x1, y0, y1, z0, z1): return {'f': [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], 'b': [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], 'l': [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], 'r': [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], 't': [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], 'u': [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)]}
def cbox(b, x0, x1, y0, y1, z0, z1, mat, M=None, skip='u', up=False, pics={}, pmat=None):
    """Box without the faces nobody sees; pics = {face: picture or (picture, part)}."""
    for k, p in faces(x0, x1, y0, y1, z0, z1).items():
        if k in skip: continue
        if k in pics: q = pics[k]; q = q if isinstance(q, tuple) and isinstance(q[1], tuple) else (q, (0, 0, 1, 1)); pic(b, p, q[0], pmat or mat, M, q[1])
        else: plank(b, p, mat, M, up and k in 'fblr')
def slab(b, x0, x1, y0, y1, z, th, mat, M=None, top=None, low=False, k=.012, front=None):
    """Table top or cornice with a moulded edge; z = height of the top."""
    ring = lambda d, h: [(x0 + d, y0 + d, h), (x1 - d, y0 + d, h), (x1 - d, y1 - d, h), (x0 + d, y1 - d, h)]; A_, B_, C_ = ring(k * 1.6, z - th), ring(0, z - th * .45), ring(k * .6, z)
    for P, Q in ((A_, B_), (B_, C_)):
        for i in range(4): j = (i + 1) % 4; plank(b, [P[i], P[j], Q[j], Q[i]], mat, M)
    if top: pic(b, C_, top, mat if top in ('top', 'cane') else 'kodin', M)
    else: plank(b, C_, mat, M)
    if low: plank(b, [A_[3], A_[2], A_[1], A_[0]], mat, M)
def bar(b, rings, mat, M=None, smooth=False, caps=''):
    """Skin over rings of points; the wood grain follows the length. caps: 'a' first end, 'z' last end."""
    c = len(rings[0]); C0 = [sum((V(p) for p in r), V((0, 0, 0))) / c for r in rings]; Ls = [0.0]
    for i in range(1, len(rings)): Ls.append(Ls[-1] + (C0[i] - C0[i - 1]).length)
    tot = max(Ls[-1], .02); per = max(sum((V(r[(k + 1) % c]) - V(r[k])).length for k in range(c)) for r in rings); q = random.Random(b.n); w, h = min(500, tot * 290), min(248, per * 290); x, y = q.uniform(2, 508 - w), q.uniform(2, 253 - h); U = lambda i, k: (round(x + Ls[i] / tot * w) / 1024, 1 - round(y + k / c * h) / 1024); v = [tuple(p) for r in rings for p in r]; f, u = [], []
    for i in range(len(rings) - 1):
        for k in range(c): n = (k + 1) % c; f.append((i * c + k, i * c + n, (i + 1) * c + n, (i + 1) * c + k)); u.append([U(i, k), U(i, k + 1), U(i + 1, k + 1), U(i + 1, k)])
    if 'z' in caps: f.append(tuple((len(rings) - 1) * c + k for k in range(c))); u.append([U(0, k) for k in range(c)])
    if 'a' in caps: f.append(tuple(range(c))[::-1]); u.append([U(0, k) for k in range(c)][::-1])
    b.add(v, f, u, mat, smooth, M)
sq = lambda x, y, z, w, d=None: [(x - w / 2, y - (d or w) / 2, z), (x + w / 2, y - (d or w) / 2, z), (x + w / 2, y + (d or w) / 2, z), (x - w / 2, y + (d or w) / 2, z)]
def leg(b, x, y, zs, mat, M=None, caps=''): bar(b, [sq(x + (q[2] if len(q) > 2 else 0), y + (q[3] if len(q) > 3 else 0), z, q[1]) for q in zs for z in (q[0],)], mat, M, caps=caps)
def turned(b, x, y, prof, mat, M=None, seg=6, r=None):
    """Turned wood or metal: [(radius, height)]. r = small flat area of a sheet to take the colour from."""
    ring = [[(x + math.cos(a) * p, y + math.sin(a) * p, z) for a in np.linspace(0, 2 * math.pi, seg + 1)[:-1]] for p, z in prof]
    if not r: bar(b, ring, mat, M, True); return
    x0, y0, x1, y1 = R[r] if isinstance(r, str) else r; c = seg; tot = prof[-1][1] - prof[0][1] or 1; hi = max(p for p, _ in prof); acc = [0.]
    for i in range(1, len(prof)): acc.append(acc[-1] + math.dist(prof[i], prof[i - 1]))
    U = lambda i, k: (round(x0 + 2 + k / c * (x1 - x0 - 4)) / 1024, 1 - round(y1 - 2 - acc[i] / acc[-1] * (y1 - y0 - 4)) / 1024); f, u = [], []
    for i in range(len(prof) - 1):
        for k in range(c): n = (k + 1) % c; f.append((i * c + k, i * c + n, (i + 1) * c + n, (i + 1) * c + k)); u.append([U(i, k), U(i, k + 1), U(i + 1, k + 1), U(i + 1, k)])
    b.add([p for q in ring for p in q], f, u, mat, True, M)
def outline(b, pts, y0, y1, mat, M=None, r=None, box_=None, back=True, rim=None):
    """Board cut to shape: pts (x, z) counter-clockwise seen from the front (-y). r = picture spread over box_ = (x0, z0, x1, z1)."""
    n = len(pts); X0, Z0, X1, Z1 = box_ or (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)); q = uvs(r or 'veneer', (0, 0, 1, 1) if r else (.1, .1, min(.95, .1 + (X1 - X0) * .57), min(.95, .1 + (Z1 - Z0) * 1.1))); U = lambda p: (round((q[0][0] + (q[1][0] - q[0][0]) * (p[0] - X0) / (X1 - X0)) * 1024) / 1024, round((q[0][1] + (q[3][1] - q[0][1]) * (p[1] - Z0) / (Z1 - Z0)) * 1024) / 1024)
    b.add([(x, y0, z) for x, z in pts], [tuple(range(n))], [[U(p) for p in pts]], mat, False, M)
    if back: b.add([(x, y1, z) for x, z in pts], [tuple(range(n))[::-1]], [[U(p) for p in pts[::-1]]], mat, False, M)
    for i in range(n):
        j = (i + 1) % n; a, e = pts[i], pts[j]
        if a[1] == e[1] == Z0: continue
        plank(b, [(a[0], y1, a[1]), (a[0], y0, a[1]), (e[0], y0, e[1]), (e[0], y1, e[1])][::-1], rim or mat, M)
arc = lambda x0, x1, z, rise, n=6: [(x0 + (x1 - x0) * i / n, z + rise * math.sin(math.pi * i / n)) for i in range(n + 1)]
FRONTS = []
def front(s, id, M, d, h): FRONTS.append((s, id, s.G @ M, d, h))
_bake = Set.bake
def _checked(s, *a, **k):
    """Before the light is worked out: does any cupboard, dresser, sofa or stove stand with its face to a wall?"""
    v, f = [], []
    for r in s.recs:
        if r['state'] == 'hurt' or r['kind'] in ('rubble', 'glass', 'door', 'chimney') or r['inner']: continue
        n = len(v); v += [V(p) for p in r['co']]; f += [tuple(int(q) + n for q in t) for t in r['tri']]
    mine = [q for q in FRONTS if q[0] is s]
    if mine:
        t = BVHTree.FromPolygons(v, f, all_triangles=True)
        for _, id, M, d, h in mine: hit = t.ray_cast(M @ V((0, -d - .02, h)), M.to_3x3() @ V((0, -1, 0)), .55)[0]; print(f'FACES A WALL {s.name}: {id}') if hit else None
    return _bake(s, *a, **k)
Set.bake = _checked
# ------------------------------------------------------------------ small things that stand on something: M = the spot, front towards -y
def typewriter(b, M):
    pic(b, [(-.17, -.17, .03), (.17, -.17, .03), (.15, .1, .16), (-.15, .1, .16)], 'typer', 'kiilto', M, (.02, .02, .98, .8)); k = {'pmat': 'kiilto'}
    for sg in (-1, 1): p = [(sg * .17, .17, 0), (sg * .17, -.17, 0), (sg * .17, -.17, .03), (sg * .15, .1, .16), (sg * .15, .17, .15)]; b.add(p if sg < 0 else p[::-1], [tuple(range(5))], [[(460 / 1024, 1 - 200 / 1024), (480 / 1024, 1 - 200 / 1024), (480 / 1024, 1 - 180 / 1024), (470 / 1024, 1 - 150 / 1024), (460 / 1024, 1 - 150 / 1024)]], 'kiilto', False, M)
    cbox(b, -.21, .21, .09, .14, .145, .195, 'kiilto', M, 'u', pics={c: 'iron' for c in 'fblrt'}); pic(b, [(-.11, .115, .17), (.11, .115, .17), (.11, .16, .36), (-.11, .16, .36)], 'linen', 'kodin', M); pic(b, [(.11, .118, .17), (-.11, .118, .17), (-.11, .163, .36), (.11, .163, .36)], 'linen', 'kodin', M); pic(b, [(.17, .17, 0), (-.17, .17, 0), (-.15, .17, .15), (.15, .17, .15)], 'iron', 'kiilto', M)
def tablelamp(b, M): turned(b, 0, 0, [(.085, 0), (.08, .02), (.02, .045), (.03, .12), (.012, .2), (.012, .3)], 'kiilto', M, 6, 'fire'); turned(b, 0, 0, [(.17, .27), (.09, .47)], 'kodin', M, 10, 'pleat'); turned(b, 0, 0, [(.088, .47), (.166, .272)], 'kodin', M, 10, 'linen')
def radio(b, M): outline(b, [(-.2, 0), (.2, 0), (.2, .3)] + [(x, z) for x, z in arc(.2, -.2, .3, .07, 5)[1:-1]] + [(-.2, .3)], -.11, .11, 'kalu', M, 'radio', (-.2, 0, .2, .38), back=False)
def books(b, M, w=.24, h=.2, d=.15): cbox(b, -w / 2, w / 2, -d / 2, d / 2, 0, h, 'kalu', M, 'ub', pics={'f': ('books', (0, 0, min(1, w * 1.05), 1)), 't': ('books', (.1, .05, .2, .3)), 'l': ('books', (.02, .05, .05, .5)), 'r': ('books', (.02, .05, .05, .5))}, pmat='kaluk')
def register(b, M):
    pic(b, [(-.2, -.2, .02), (.2, -.2, .02), (.19, .02, .42), (-.19, .02, .42)], 'register', 'kiilto', M)
    for sg in (-1, 1): p = [(sg * .2, .2, 0), (sg * .2, -.2, .02), (sg * .19, .02, .42), (sg * .19, .2, .42)]; b.add(p if sg < 0 else p[::-1], [(0, 1, 2, 3)], [uvs('fire', (.05, .05, .4, .4))], 'kiilto', False, M)
    pic(b, [(-.19, .02, .42), (.19, .02, .42), (.19, .2, .42), (-.19, .2, .42)], 'fire', 'kiilto', M, (0, .9, 1, 1)); pic(b, [(.2, .2, 0), (-.2, .2, 0), (-.19, .2, .42), (.19, .2, .42)], 'fire', 'kiilto', M); bar(b, [sq(.215, -.02, .1, .03), sq(.215, -.02, .3, .02)], 'kalu', M, caps='z')
def clothover(b, x0, x1, y0, y1, z, M, r='cloth', drop=.2):
    """Table cloth hanging over the edge."""
    e = .012; k = .14; A_ = [(x0 - e, y0 - e, z), (x1 + e, y0 - e, z), (x1 + e, y1 + e, z), (x0 - e, y1 + e, z)]; pic(b, A_, r, 'kodin', M, (k, k, 1 - k, 1 - k)); m = .02
    for i, (a, c, pt) in enumerate(((0, 1, (k, 0, 1 - k, k)), (1, 2, (k, 0, 1 - k, k)), (2, 3, (k, 0, 1 - k, k)), (3, 0, (k, 0, 1 - k, k)))): P, Q = A_[a], A_[c]; o = ((0, -m), (m, 0), (0, m), (-m, 0))[i]; pic(b, [(P[0] + o[0], P[1] + o[1], z - drop), (Q[0] + o[0], Q[1] + o[1], z - drop), Q, P], r, 'kodin', M, pt)
ON = {'type': typewriter, 'lamp': tablelamp, 'radio': radio, 'books': books, 'till': register}
def put_on(b, M, things):
    for t in things: k, x, y = t[:3]; ON[k](b, M @ T(x, y, 0, rz=t[3] if len(t) > 3 else 0))
# ------------------------------------------------------------------ furniture
def table(s, id, x, y, z, w=1.5, d=.8, rz=0, h=.76, mat='furniture', extra=None, cloth=None, on=()):
    b = MB(); M = T(x, y, z, rz=rz); m = wd(mat); slab(b, -w / 2, w / 2, -d / 2, d / 2, h, .045, m, M, 'top'); a, c = w / 2 - .09, d / 2 - .09
    for i, (p, q) in enumerate((((-a, -c), (a, -c)), ((a, -c), (a, c)), ((a, c), (-a, c)), ((-a, c), (-a, -c)))): P = [(*p, h - .16), (*q, h - .16), (*q, h - .04), (*p, h - .04)]; pic(b, P, 'drawer', m, M) if i in (0, 2) and w < 2 else plank(b, P, m, M)
    for sx in (-1, 1): [leg(b, sx * (w / 2 - .09), sy * (d / 2 - .09), [(0, .035), (h - .17, .06), (h - .04, .07)], m, M) for sy in (-1, 1)]
    if cloth: clothover(b, -w / 2, w / 2, -d / 2, d / 2, h + .004, M, cloth)
    put_on(b, M @ T(0, 0, h), on)
    if extra: extra(b, M @ T(0, 0, h))
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, h / 2), (w / 2, d / 2, h / 2))], inner=True, hp=22)
def desk(s, id, x, y, z, w=1.6, d=.8, rz=0, h=.76, mat='darkwood', on=()):
    """Writing desk: drawers towards the chair (+y), carved panels towards the visitor (-y)."""
    b = MB(); M = T(x, y, z, rz=rz); m = wd(mat); slab(b, -w / 2, w / 2, -d / 2, d / 2, h, .045, m, M, 'top'); a, c = w / 2 - .04, d / 2 - .04; f = faces(-a, a, -c, c, 0, h - .04); pic(b, f['b'], 'desk', m, M); n = 3
    for i in range(n): pic(b, [(-a + 2 * a * i / n, -c, 0), (-a + 2 * a * (i + 1) / n, -c, 0), (-a + 2 * a * (i + 1) / n, -c, h - .04), (-a + 2 * a * i / n, -c, h - .04)], 'panel', m, M)
    for k in 'lr': pic(b, f[k], 'panel', m, M)
    put_on(b, M @ T(0, 0, h), on); front(s, id, M, -d / 2 - .02, 1.0); s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, h / 2), (w / 2, d / 2, h / 2))], inner=True, hp=22)
def bench(s, id, x, y, z, w=1.4, rz=0, mat='furniture', h=.45, d=.28):
    b = MB(); M = T(x, y, z, rz=rz); m = wd(mat); slab(b, -w / 2, w / 2, -d / 2, d / 2, h, .04, m, M)
    for sx in (-1, 1): X = sx * (w / 2 - .16); [plank(b, p, m, M, True) for p in ([(X - .02, d / 2 - .01, 0), (X - .02, -d / 2 + .01, 0), (X - .02, -d / 2 + .05, h - .03), (X - .02, d / 2 - .05, h - .03)], [(X + .02, -d / 2 + .01, 0), (X + .02, d / 2 - .01, 0), (X + .02, d / 2 - .05, h - .03), (X + .02, -d / 2 + .05, h - .03)], [(X - .02, -d / 2 + .01, 0), (X + .02, -d / 2 + .01, 0), (X + .02, -d / 2 + .05, h - .03), (X - .02, -d / 2 + .05, h - .03)], [(X + .02, d / 2 - .01, 0), (X - .02, d / 2 - .01, 0), (X - .02, d / 2 - .05, h - .03), (X + .02, d / 2 - .05, h - .03)])]
    for sy in (-1, 1): plank(b, [(-sy * -(w / 2 - .16), sy * (d / 2 - .05), h - .12), (-sy * (w / 2 - .16), sy * (d / 2 - .05), h - .12), (-sy * (w / 2 - .16), sy * (d / 2 - .05), h - .035), (-sy * -(w / 2 - .16), sy * (d / 2 - .05), h - .035)], m, M)
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, h / 2), (w / 2, d / 2, h / 2))], inner=True, hp=12)
def chair(s, id, x, y, z, rz=0, tip=0, mat='furniture', seat=None):
    """Turn-of-the-century chair: bowed back with a carved middle board, cane or cushioned seat."""
    b = MB(); M = T(x, y, z + (.02 if not tip else .2), rz=rz) @ T(rx=tip); m = wd(mat); f, k = .215, .175; S0 = [(-f, -.21, .45), (f, -.21, .45), (k, .17, .45), (-k, .17, .45)]; lo = [(p[0], p[1], .4) for p in S0]; soft = seat or ('kangas' if m == 'kalu' else None)
    if soft: pic(b, S0, 'seat', soft, M)
    else: pic(b, S0, 'cane', m, M)
    [plank(b, [lo[i], lo[(i + 1) % 4], S0[(i + 1) % 4], S0[i]], m, M) for i in range(4)]; plank(b, lo[::-1], m, M)
    for sx in (-1, 1):
        leg(b, sx * (f - .025), -.185, [(0, .03), (.41, .042)], m, M); bar(b, [sq(sx * (k - .005), .235, 0, .034), sq(sx * (k - .005), .16, .42, .04), sq(sx * (k - .0), .19, .7, .034), sq(sx * (k + .01), .255, .96, .028)], m, M, caps='z'); bar(b, [[(sx * .185 + a, yy, .17 + c) for a, c in ((-.01, -.014), (.01, -.014), (.01, .014), (-.01, .014))][::-1] for yy in (-.17, .2)], m, M)
    c = [(-k - .01, .245, .86), (0, .285, .87), (k + .01, .245, .86)]; bar(b, [[(p[0], p[1] - .012, p[2]), (p[0], p[1] + .012, p[2]), (p[0], p[1] + .02, p[2] + h), (p[0], p[1] + .002, p[2] + h)] for p, h in zip(c, (.09, .135, .09))], m, M)
    for q in ([(-.065, .172, .45), (.065, .172, .45), (.075, .272, .88), (-.075, .272, .88)], [(.065, .184, .45), (-.065, .184, .45), (-.075, .284, .88), (.075, .284, .88)]): pic(b, q, 'splat', m, M)
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .25), (.19, .19, .25))], inner=True, hp=6)
def bed(s, id, x, y, z, rz=0, mat='darkwood', two=False, sheet='bedding'):
    if two: return oldh.bed(s, id, x, y, z, rz, mat, two, sheet)
    b = MB(); M = T(x, y, z, rz=rz); m = wd(mat); n = 6
    for y0, y1, h, r in ((.965, 1.0, .82, .2), (-1.0, -.965, .5, .12)): outline(b, [(-.43, .16), (.43, .16)] + arc(.43, -.43, h, r, n), y0, y1, m, M, 'head')
    for sx in (-1, 1):
        for sy, h in ((1, .92), (-1, .6)): leg(b, sx * .45, sy * .98, [(0, .04), (.16, .065), (h, .06)], m, M); turned(b, sx * .45, sy * .98, [(.02, h - .002), (.045, h + .03), (.034, h + .065), (.0, h + .078)], m, M, 6)
        P = faces(-.45, .45, -.96, .96, .22, .36)['l' if sx < 0 else 'r']; plank(b, P, m, M)
    X = [(-.475, .24), (-.468, .42), (-.4, .52), (-.2, .545), (0, .55), (.2, .545), (.4, .52), (.468, .42), (.475, .24)]; q = random.Random(int(x * 31 + y * 17)); rows = np.linspace(-.955, .46, 6)
    def cover(ys, up, r, part, wob):
        v = [(px + (.012 * wob * math.sin(yy * 9 + pz * 7 + q.random())), yy, pz + up + (.018 * wob * math.sin(yy * 6.5 + i * 1.3) if .3 < pz else 0) - (.05 if yy < -.94 and pz > .3 else 0)) for yy in ys for i, (px, pz) in enumerate(X)]; c = len(X); f, u = [], []; Q = uvs(r, part)
        W = [0.]
        for i in range(1, c): W.append(W[-1] + math.dist(X[i], X[i - 1]))
        U = lambda i, j: (round((Q[0][0] + (Q[1][0] - Q[0][0]) * W[i] / W[-1]) * 1024) / 1024, round((Q[0][1] + (Q[3][1] - Q[0][1]) * (ys[j] - ys[0]) / (ys[-1] - ys[0])) * 1024) / 1024)
        for j in range(len(ys) - 1): [(f.append((j * c + i, j * c + i + 1, (j + 1) * c + i + 1, (j + 1) * c + i)), u.append([U(i, j), U(i + 1, j), U(i + 1, j + 1), U(i, j + 1)])) for i in range(c - 1)]
        b.add(v, f, u, 'kodin', True, M)
    cover(rows, 0, 'raanu', (0, 0, 1, 1), 1); cover([.3, .56], .014, 'sheet', (0, 0, 1, 1), 0)
    pic(b, [(-.44, .5, .47), (.44, .5, .47), (.44, .96, .47), (-.44, .96, .47)], 'linen', 'kodin', M); [pic(b, faces(-.44, .44, .4, .96, .3, .47)[k], 'linen', 'kodin', M) for k in 'lr']
    c, r_ = 5, 4; v = [(-.34 + .68 * i / c, .53 + .4 * j / r_, .475 + .14 * (max(0, math.sin(math.pi * i / c)) ** .45) * (max(0, math.sin(math.pi * j / r_)) ** .5) + .02 * j / r_) for j in range(r_ + 1) for i in range(c + 1)]; Q = uvs('pillow'); U = lambda i, j: (round((Q[0][0] + (Q[1][0] - Q[0][0]) * i / c) * 1024) / 1024, round((Q[0][1] + (Q[3][1] - Q[0][1]) * j / r_) * 1024) / 1024); c1 = c + 1; b.add(v, [(j * c1 + i, j * c1 + i + 1, (j + 1) * c1 + i + 1, (j + 1) * c1 + i) for j in range(r_) for i in range(c)], [[U(i, j), U(i + 1, j), U(i + 1, j + 1), U(i, j + 1)] for j in range(r_) for i in range(c)], 'kodin', True, M)
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .28), (.45, 1, .28))], inner=True, hp=30)
def sofa(s, id, x, y, z, rz=0, w=1.8, mat='cloth'):
    """Sofa with a bowed, buttoned back and rolled arms."""
    b = MB(); M = T(x, y, z, rz=rz); m = 'kalu'; f = mat if mat.startswith('kangas') else 'kangas'; W = w / 2
    cbox(b, -W, W, -.32, .3, .14, .27, m, M, 'ut', pics={'f': 'crest'}); [leg(b, sx * (W - .05), sy * .27, [(0, .035), (.15, .06)], m, M) for sx in (-1, 1) for sy in (-1, 1)]; n = 2
    P = [(-.33, .27), (-.35, .36), (-.30, .43), (.2, .41)]
    for i in range(n): X0, X1 = -W + .06 + (w - .12) * i / n, -W + .06 + (w - .12) * (i + 1) / n; [pic(b, [(X0, P[j][0], P[j][1]), (X1, P[j][0], P[j][1]), (X1, P[j + 1][0], P[j + 1][1]), (X0, P[j + 1][0], P[j + 1][1])], 'seat', f, M, ((0, 0, 1, .12), (0, .12, 1, .24), (0, .24, 1, 1))[j]) for j in range(3)]
    c = 8; top_ = lambda i: .86 + .13 * math.sin(math.pi * i / c); X = lambda i: -W + .02 + (w - .04) * i / c; bow = lambda i: .04 * (2 * i / c - 1) ** 2
    for i in range(c):
        k = i % 2; pts = lambda g: [(X(g), .2 - bow(g), .4), (X(g), .17 - bow(g), .64), (X(g), .26 - bow(g), top_(g)), (X(g), .33, top_(g) - .02), (X(g), .33, .2)]; A_, B_ = pts(i), pts(i + 1)
        for j, pt in enumerate(((.5 * k, 0, .5 + .5 * k, .5), (.5 * k, .5, .5 + .5 * k, 1))): pic(b, [A_[j], B_[j], B_[j + 1], A_[j + 1]], 'button', f, M, pt)
        plank(b, [A_[2], B_[2], B_[3], A_[3]], m, M)
        if i % 2 == 0: C_ = pts(i + 2); pic(b, [C_[4], A_[4], A_[3], C_[3]], 'seat', f, M, (.1, .1, .9, .9))
    for sg in (-1, 1):
        Z = [(.04, .27), (.04, .5), (.08, .57), (.05, .65), (-.03, .66), (-.07, .6), (-.05, .52), (-.05, .27)]; Q = [(sg * (W + .0) + sg * a, h) for a, h in Z]; Q = Q if sg > 0 else Q[::-1]; k = len(Q); L_ = [0.]
        for i in range(k - 1): a, e = Q[i], Q[i + 1]; pic(b, [(a[0], -.34, a[1]), (a[0], .3, a[1]), (e[0], .3, e[1]), (e[0], -.34, e[1])], 'seat', f, M, (.1 + i * .1, .1, .2 + i * .1, .9), 1)
        b.add([(a, -.34, h) for a, h in Q], [tuple(range(k))], [[(round(60 + 300 * (a - sg * W)) / 1024, 1 - round(60 + 160 * h) / 1024) for a, h in Q]], m, False, M)
    front(s, id, M, .36, .9); s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .2), (w / 2 + .05, .34, .2)), mbox(M, (0, .3, .65), (w / 2, .07, .33))], inner=True, hp=24)
def cupboard(s, id, x, y, z, rz=0, w=1.1, h=2.0, mat='tealv', hang=0, glass=None):
    """Two-part cupboard with a cornice; glass = glazed doors with china above."""
    b = MB(); M = T(x, y, z, rz=rz); m = wd(mat); lo = h * .43; glass = (id[-1] in '13579' or m == 'kalu') if glass is None else glass; W = w / 2
    cbox(b, -W, W, -.23, .23, .07, lo, m, M, 'ut', True, {'f': 'doorL', 'l': 'panel', 'r': 'panel'}); [leg(b, sx * (W - .05), sy * .18, [(0, .045), (.07, .08)], m, M) for sx in (-1, 1) for sy in (-1, 1)]; slab(b, -W - .025, W + .025, -.25, .23, lo + .035, .04, m, M)
    cbox(b, -W + .03, W - .03, -.1, .23, lo + .035, h - .06, m, M, 'ut', True, {'f': 'vitrine' if glass else 'doorU'})
    for sx in (-1, 1): turned(b, sx * (W - .035), -.115, [(.03, lo + .036), (.03, lo + .1), (.017, lo + .13), (.024, (lo + h) / 2), (.017, h - .15), (.03, h - .12), (.03, h - .06)], m, M, 6)
    y0, y1 = -.155, .23; pic(b, [(-W + .0, y0 + .03, h - .06), (W - .0, y0 + .03, h - .06), (W + .04, y0 - .02, h + .05), (-W - .04, y0 - .02, h + .05)], 'crest', m, M); [plank(b, p, m, M) for p in ([(W, y0 + .03, h - .06), (W, y1, h - .06), (W + .04, y1, h + .05), (W + .04, y0 - .02, h + .05)], [(-W, y1, h - .06), (-W, y0 + .03, h - .06), (-W - .04, y0 - .02, h + .05), (-W - .04, y1, h + .05)], [(-W - .04, y0 - .02, h + .05), (W + .04, y0 - .02, h + .05), (W + .04, y1, h + .05), (-W - .04, y1, h + .05)], [(-W, y1, h - .06), (W, y1, h - .06), (W, y0 + .03, h - .06), (-W, y0 + .03, h - .06)])]
    outline(b, [(-W * .7, h + .05), (W * .7, h + .05)] + arc(W * .7, -W * .7, h + .06, .13, 6), y0, y0 + .03, m, M, 'head', (-W * .75, h - .16, W * .75, h + .2)); front(s, id, M, .25, 1.2); s.put(b, id, 'panel', 'wood', [mbox(M, (0, .02, h / 2), (w / 2, .22, h / 2))], inner=True, hp=30)
def dresser(s, id, x, y, z, rz=0, w=1.1, mat='darkwood', mirror=False, on=()):
    b = MB(); M = T(x, y, z, rz=rz); m = wd(mat); W = w / 2; slab(b, -W - .03, W + .03, -.25, .24, .89, .045, m, M, 'top'); cbox(b, -W, W, -.22, .23, .1, .86, m, M, 'utf', True, {'l': 'panel', 'r': 'panel'}); plank(b, faces(-W, W, -.22, .23, .1, .86)['f'], m, M)
    for k in range(3): z0 = .115 + k * .247; cbox(b, -W + .03, W - .03, -.238, -.22, z0, z0 + .232, m, M, 'b', pics={'f': 'drawer'})
    for sx in (-1, 1): [leg(b, sx * (W - .05), sy * .18, [(0, .04), (.1, .09)], m, M) for sy in (-1, 1)]
    if mirror:
        c = T(0, .19, .9, rx=-6); outline(b, [(-.27, 0), (.27, 0), (.27, .62)] + arc(.27, -.27, .62, .1, 6)[1:-1] + [(-.27, .62)], -.015, .015, 'kiilto', M @ c, 'mirror', (-.27, -.02, .27, .73), back=False, rim=m); [leg(b, sx * .31, .19, [(.89, .05), (1.5, .03)], m, M, 'z') for sx in (-1, 1)]
    pic(b, [(-W * .8, -.2, .894), (W * .8, -.2, .894), (W * .8, .1, .894), (-W * .8, .1, .894)], 'sheet', 'kodin', M, (0, 0, 1, .8)); put_on(b, M @ T(0, 0, .895), on); front(s, id, M, .25, .7); s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .44), (w / 2, .24, .44))], inner=True, hp=26)
def tilestove(s, id, x, y, z, h, rz=0, w=.95, d=.66, mat='kaakeli', to=None):
    """Tall tiled stove: relief tiles, a frieze, a crown and brass doors."""
    b = MB(); M = T(x, y, z, rz=rz); m = 'kaakelg' if mat == 'kaakeli' else 'kaakelv'; W, D0, D1 = w / 2, -d / 2, d / 2
    def body(x0, x1, y0, z0, z1, n):
        nx = max(1, round((x1 - x0) / .46)); ny = max(1, round((D1 - y0) / .46)); nz = max(1, round((z1 - z0) / .46))
        for j in range(nz):
            a, e = z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz; [pic(b, [(x0 + (x1 - x0) * i / nx, y0, a), (x0 + (x1 - x0) * (i + 1) / nx, y0, a), (x0 + (x1 - x0) * (i + 1) / nx, y0, e), (x0 + (x1 - x0) * i / nx, y0, e)], 'tile', m, M) for i in range(nx)]
            for i in range(ny): p, q = y0 + (D1 - y0) * i / ny, y0 + (D1 - y0) * (i + 1) / ny; pic(b, [(x1, p, a), (x1, q, a), (x1, q, e), (x1, p, e)], 'tile', m, M); pic(b, [(x0, q, a), (x0, p, a), (x0, p, e), (x0, q, e)], 'tile', m, M)
    def band(z0, z1, o0, o1, r='frieze', part=(0, 0, 1, 1)):
        P, Q = [[(-W - o, D1, k), (-W - o, D0 - o, k), (W + o, D0 - o, k), (W + o, D1, k)] for o, k in ((o0, z0), (o1, z1))]; [pic(b, [P[i], P[i + 1], Q[i + 1], Q[i]], r, m, M, part) for i in range(3)]
    flat = (.02, .02, .98, .16); band(0, .2, .05, .05, 'frieze', (0, .5, 1, 1)); band(.2, .24, .05, 0, 'frieze', flat); body(-W, W, D0, .24, 1.12, 0); band(1.12, 1.16, 0, .03, 'frieze', flat); band(1.16, 1.2, .03, -.03, 'frieze', flat); body(-W + .03, W - .03, D0 + .03, 1.2, h - .42, 0); band(h - .42, h - .2, -.03, 0); band(h - .2, h - .1, 0, .08, 'frieze', (0, .7, 1, 1)); band(h - .1, h - .05, .08, .06, 'frieze', flat); pic(b, [(-W - .06, D0 - .06, h - .05), (W + .06, D0 - .06, h - .05), (W + .06, D1, h - .05), (-W - .06, D1, h - .05)], 'linen', m, M)
    k = h - .05; [outline(b, q, D0 - .03, D0 + .02, m, M, 'frieze', (-W * .6, k - .09, W * .6, k + .17)) for q in ([(-W * .62, k), (W * .62, k)] + arc(W * .62, -W * .62, k + .02, .02, 4),)]
    cbox(b, -.26, .26, D0 - .035, D0, .45, .89, 'kiilto', M, 'b', pics={'f': 'fire', **{c: ('fire', (0, .05, .05, .9)) for c in 'lrtu'}}); front(s, id, M, d / 2, .8); s.put(b, id, 'chimney', 'brick', [mbox(M, (0, 0, h / 2), (w / 2, d / 2, h / 2))], hp=420)
def cafetable(s, id, x, y, z, r=.36, top='marble', cups=True):
    b = MB(); M = T(x, y, z); n = 18
    if top == 'marble': b.lathe([(r - .02, .7), (r, .712), (r, .725), (r - .008, .735), (0, .735)], top, n, smooth=False, M=M)
    else:
        m = wd(top); ring = [[(math.cos(a) * q, math.sin(a) * q, k) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]] for q, k in ((r - .02, .69), (r, .705), (r - .006, .735))]; bar(b, ring, m, M); c = [(math.cos(a) * r, math.sin(a) * r, .735) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]; Q = R['top']; b.add(c, [tuple(range(n))], [[(round(864 + p[0] / r * 66) / 1024, 1 - round(928 + p[1] / r * 66) / 1024) for p in c]], m, False, M)
    turned(b, 0, 0, [(.06, .1), (.075, .16), (.035, .22), (.05, .32), (.026, .4), (.026, .6), (.05, .66), (.12, .7)], 'kiilto' if top == 'marble' else wd(top), M, 8, 'iron' if top == 'marble' else None)
    for a in (.4, 2.5, 4.6): c, q = math.cos(a), math.sin(a); P = lambda e, k, t: [(c * e - q * t, q * e + c * t, k), (c * e + q * t, q * e - c * t, k), (c * e + q * t, q * e - c * t, k + .035), (c * e - q * t, q * e + c * t, k + .035)]; bar(b, [P(.03, .13, .016)[::-1], P(.16, .11, .016)[::-1], P(.26, .0, .012)[::-1]], 'kaluo' if top == 'marble' else wd(top), M, caps='z')
    if cups: b.lathe([(.026, .737), (.036, .755), (.042, .795), (.036, .79), (0, .765)], 'enamel', 8, M=M @ T(.12, .08)); b.lathe([(.05, .737), (.075, .748), (0, .741)], 'enamel', 10, M=M @ T(.12, .08))
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .36), (r * .75, r * .75, .36))], inner=True, hp=18)
def counter(s, id, M, L, h=1.05, d=.6, mat='darkwood', top='marble', panels=True, hp=90, on=()):
    b = MB(); m = wd(mat); W = L / 2; y0, y1 = -d / 2 + .04, d / 2 - .04; n = max(1, round(L / .72)); tile = mat == 'ceramic'
    if tile:
        n = max(1, round(L / .5)); [pic(b, [(-W + L * (i + q) / n, y0, z0) for q in (0, 1)] + [(-W + L * (i + q) / n, y0, z1) for q in (1, 0)], 'tile', 'kaakelv', M) for i in range(n) for z0, z1 in ((.1, .575), (.575, h - .04))]; [pic(b, faces(-W, W, y0, y1, .1, h - .04)[k], 'tile', 'kaakelv', M) for k in 'lr']; ybox(b, -W, W, y1 - .03, y1, .08, h - .04, 'lumber', M)
    else:
        for i in range(n): X0, X1 = -W + L * i / n, -W + L * (i + 1) / n; pic(b, [(X0, y0, .1), (X1, y0, .1), (X1, y0, h - .05), (X0, y0, h - .05)], 'panel', m, M)
        [pic(b, faces(-W, W, y0, y1, .1, h - .05)[k], 'panel', m, M) for k in 'lr']; plank(b, faces(-W, W, y0, y1, .1, h - .05)['b'], m, M)
        for i in range(n + 1): X = -W + L * i / n + (.04 if i == 0 else -.04 if i == n else 0); cbox(b, X - .035, X + .035, y0 - .035, y0, .1, h - .16, m, M, 'btu', True); cbox(b, X - .05, X + .05, y0 - .055, y0, h - .16, h - .05, m, M, 'bt')
    k = 'dark' if tile else m; cbox(b, -W - (.0 if tile else .02), W + (.0 if tile else .02), y0 + (.04 if tile else -.05), y1, 0, .1, k, M, 'ub')
    if top == 'marble': ybox(b, -W - .05, W + .05, -d / 2 - .05, d / 2 + .02, h - .045, h, top, M, ch=.012)
    else: slab(b, -W - .05, W + .05, -d / 2 - .05, d / 2 + .02, h, .05, wd(top), M, low=True)
    put_on(b, M @ T(0, 0, h), on); s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, h / 2), (L / 2, d / 2, h / 2))], inner=True, hp=hp)
def shelves(s, id, M, L, h=2.2, d=.34, rows=5, pic_='purkit', mat='darkwood', kh=.72, base=.0, hp=40, ppm=300, **kw):
    """Shop shelves full of goods, with drawers below and a carved cornice above."""
    b = MB(); m = wd(mat); pn = kw.get('pic', pic_); n = max(1, round(L / 1.1)); W = L / 2; z0 = base or .08; R_ = S3[pn]; plank(b, faces(-W, W, d / 2 - .06, d / 2, 0, h)['f'], m, M); plank(b, faces(-W, W, 0, d / 2, 0, h)['b'], m, M)
    for i in range(n + 1): X = -W + L * i / n; e = .02; X += e if i == 0 else -e if i == n else 0; cbox(b, X - e, X + e, -d / 2, d / 2 - .05, z0, h, m, M, 'btu', True); turned(b, X, -d / 2 - .012, [(.024, z0 + .01), (.024, z0 + .08), (.014, z0 + .11), (.018, (z0 + h) / 2), (.014, h - .1), (.024, h - .07), (.024, h)], m, M, 5)
    if base:
        for i in range(n): X0, X1 = -W + L * i / n, -W + L * (i + 1) / n; k = base * .62; pic(b, [(X0, -d / 2 - .06, .06), (X1, -d / 2 - .06, .06), (X1, -d / 2 - .06, k), (X0, -d / 2 - .06, k)], 'doorL', m, M); [pic(b, [(a, -d / 2 - .06, k), (e, -d / 2 - .06, k), (e, -d / 2 - .06, base - .03), (a, -d / 2 - .06, base - .03)], 'drawer', m, M) for a, e in ((X0, X1),)]
        cbox(b, -W, W, -d / 2 - .06, d / 2, .0, base - .03, m, M, 'fbtu', True); plank(b, faces(-W, W, -d / 2 - .04, 0, 0, .06)['f'], m, M); slab(b, -W - .02, W + .02, -d / 2 - .08, d / 2, base, .035, m, M)
    else: plank(b, faces(-W, W, -d / 2 + .02, 0, 0, .08)['f'], m, M)
    rh = (h - z0 - .03) / rows
    for r in range(rows + 1): z = z0 + rh * r; cbox(b, -W, W, -d / 2 + .01, d / 2 - .05, z - .012, z + .012, m, M, 'blr')
    y0 = -d / 2 - .03; a, e = h, h + .16; [pic(b, [(-W + L * i / n - (.04 if i == 0 else 0) * k, y0 - .05 * k, a if k == 0 else e) for i, k in ((q, 0), (q + 1, 0))] + [(-W + L * (q + 1) / n + (.05 if q == n - 1 else 0), y0 - .06, e), (-W + L * q / n - (.05 if q == 0 else 0), y0 - .06, e)], 'crest', m, M) for q in range(n)]; [plank(b, p, m, M) for p in ([(W, y0, a), (W, d / 2, a), (W + .05, d / 2, e), (W + .05, y0 - .06, e)], [(-W, d / 2, a), (-W, y0, a), (-W - .05, y0 - .06, e), (-W - .05, d / 2, e)], [(-W - .05, y0 - .06, e), (W + .05, y0 - .06, e), (W + .05, d / 2, e), (-W - .05, d / 2, e)], [(-W, 0, a), (W, 0, a), (W, y0, a), (-W, y0, a)])]
    for r in range(rows):
        for i in range(n): w = L / n - .06; full = R_[2] - R_[0]; k = min(full, w * ppm); u = (r * 97 + i * 151 + int(M[0][3] * 40)) % max(1, int(full - k + 1)); sign(b, (R_[0] + u, R_[1], R_[0] + u + k, R_[3]), (-L / 2 + L * (i + .5) / n, -d / 2 + .1, z0 + rh * r + .013 + rh * kh / 2), w, rh * kh, M, 'signs3')
    front(s, id, M, d / 2, 1.0); s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, h / 2), (L / 2, d / 2, h / 2))], inner=True, hp=hp)
def shelf(s, id, x, y, z, w=1.2, h=1.9, rz=0, rows=4, pic='goods', mat='furniture'):
    """Bookcase, or an open cupboard with china and tins."""
    b = MB(); M = T(x, y, z, rz=rz); m = wd(mat); W = w / 2; b_ = pic == 'books'; plank(b, faces(-W, W, .12, .15, 0, h)['f'], m, M); plank(b, faces(-W, W, .12, .15, 0, h)['b'], m, M); rh = (h - .16) / rows
    for sx in (-1, 1): cbox(b, sx * (W - .02) - .02, sx * (W - .02) + .02, -.15, .15, 0, h, m, M, 'btu', True)
    for i in range(rows + 1): zz = .1 + rh * i; cbox(b, -W + .04, W - .04, -.14, .12, zz - .025, zz, m, M, 'blr')
    plank(b, faces(-W, W, -.13, 0, 0, .08)['f'], m, M); n = 2 if b_ else 1; X0, L = -W + .05, w - .1
    for i in range(rows):
        for k in range(n): q = (i * 37 + k * 53) % 24 / 100; a, e = X0 + L * k / n, X0 + L * (k + 1) / n; e -= (.12 if b_ and (i + k) % 3 == 1 else 0); zz = .1 + rh * i; hh = min(rh - .06, .27); pic_(b, a, e, zz, hh, 'books' if b_ else 'china', 'kaluk' if b_ else 'kodin', M, (q, 0, min(1, q + .76), 1))
    slab(b, -W - .04, W + .04, -.19, .15, h + .06, .06, m, M); front(s, id, M, .16, 1.0); s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, h / 2), (w / 2, .16, h / 2))], inner=True, hp=26)
def pic_(b, a, e, z, h, r, mat, M, part): pic(b, [(a, -.07, z), (e, -.07, z), (e, -.07, z + h), (a, -.07, z + h)], r, mat, M, part); plank(b, [(a, -.07, z + h), (e, -.07, z + h), (e, .12, z + h), (a, .12, z + h)], 'kaluo', M) if r == 'books' else None
def trunk(s, id, x, y, z, rz=0, w=1.0, mat='brown', hp=24):
    b = MB(); M = T(x, y, z, rz=rz); W = w / 2; cbox(b, -W, W, -.26, .26, 0, .44, 'kalut', M, 'ut', pics={'f': 'trunk', 'b': 'trunk', 'l': ('trunk', (0, 0, .5, 1)), 'r': ('trunk', (.5, 0, 1, 1))}); A_ = [(math.cos(a) * -.27, .44 + math.sin(a) * .15) for a in np.linspace(0, math.pi, 7)]
    for i in range(6): (p, q), (u, v) = A_[i], A_[i + 1]; pic(b, [(-W, p, q), (W, p, q), (W, u, v), (-W, u, v)], 'trunk', 'kalut', M, (0, .06, 1, .3) if 0 < i < 5 else (0, 0, 1, .2))
    for sg in (-1, 1): P = [(sg * W, p, q) for p, q in A_]; P = P if sg > 0 else P[::-1]; b.add(P, [tuple(range(7))], [[(round(860 + 120 * (p[1] + .27)) / 1024, 1 - round(740 - 200 * (p[2] - .44)) / 1024) for p in P]], 'kalut', False, M)
    front(s, id, M, .27, .3); s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .28), (w / 2, .26, .29))], inner=True, hp=hp)
def tallclock(s, id, x, y, z, rz=0):
    b = MB(); M = T(x, y, z, rz=rz); m = 'kalu'
    for a, w, d, z0, z1, pt in ((0, .44, .28, 0, .52, (0, 0, 1, .21)), (1, .33, .22, .56, 1.42, (.08, .22, .92, .59)), (2, .44, .28, 1.46, 2.0, (0, .6, 1, 1))): cbox(b, -w / 2, w / 2, .14 - d, .14, z0, z1, m, M, 'ubt', True, {'f': ('clock', pt)})
    for zz, w, y0 in ((.56, .47, -.155), (1.46, .47, -.155), (2.04, .5, -.17)): slab(b, -w / 2, w / 2, y0, .14, zz, .045, m, M, low=zz > 1)
    outline(b, [(-.23, 2.04), (.23, 2.04)] + arc(.23, -.23, 2.05, .16, 8), -.15, -.12, m, M, 'head', (-.25, 1.86, .25, 2.26)); [turned(b, a, -.135, [(.012, q), (.03, q + .03), (.012, q + .06), (.02, q + .08), (0, q + .13)], 'kiilto', M, 6, 'fire') for a, q in ((-.21, 2.04), (.21, 2.04), (0, 2.2))]; front(s, id, M, .16, 1.2); s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, 1.02), (.22, .14, 1.02))], inner=True, hp=16)
def curtains(s, id, M, th, wins, mat='linen'):
    """Flowered curtains with a lace hem, drawn aside on the inside of windows (centre, width, z0, z1)."""
    for i, (c, w, a, e) in enumerate(wins):
        b = MB(); y = th / 2 + .07; b.tube([(c - w / 2 - .22, y, e + .1), (c + w / 2 + .22, y, e + .1)], .012, 'brass', 4, M=M); C0 = R['curtain']; rows = [0, .3, .5, .5, .78, 1.0]; px = [0, 103, 172, 84, 180, 255]
        for sg in (-1, 1):
            x0 = c + sg * (w / 2 + .14); K = 7; v = [(x0 - sg * k * .062 * (1 + .25 * math.sin(r * 4.2)), y + (.03 if k % 2 else -.012), e + .1 - (e - a + .22) * r) for r in rows for k in range(K + 1)]; F = [(r * 8 + k, r * 8 + k + 1, r * 8 + 9 + k, r * 8 + 8 + k) for r in (0, 1, 3, 4) for k in range(K)]
            for g in (F, [q[::-1] for q in F]): b.add(v, g, [[((C0[0] + 1 + round(p % 8 * 27)) / 1024, 1 - (C0[1] + px[p // 8]) / 1024) for p in q] for q in g], 'kodin', True, M)
        s.put(b, f'{id}{i}', 'window', 'canvas', [mbox(M, (c, 0, (a + e) / 2), (w / 2, th / 2, (e - a) / 2))], inner=True, ghost=True)
def painting(b, M, x, z, w, h, pic_=None):
    """Oil painting in a gilt frame, or a poster behind glass."""
    if pic_ in R: x0, y0, x1, y1 = R[pic_]; k = (x1 - x0) / (y1 - y0); w, h = (w, w / k) if k < 1 else (max(w, h) * 1.05, max(w, h) * 1.05 / k); cbox(b, x - w / 2, x + w / 2, -.045, 0, z - h / 2, z + h / 2, 'kodin', M, 'b', pics={'f': pic_, **{c: (pic_, (0, .1, .03, .9)) for c in 'lrtu'}}); return
    cbox(b, x - w / 2 - .04, x + w / 2 + .04, -.035, 0, z - h / 2 - .04, z + h / 2 + .04, 'kalu', M, 'b'); sign3(b, pic_ or 'p2', (x, -.038, z), w, h, M)
def goods(s, id, items, inner=True, hp=30):
    """Sacks, casks and boxes standing together: (kind, x, y, z, seed)."""
    b = MB(); B = []
    for k, x, y, z, q in items:
        if k == 'sack': sack(b, x, y, z, q, rz=q * 40, print_=q % 2 == 0); B.append(box(x, y, z + .32, .24, .2, .32))
        elif k == 'lay': sack(b, x, y, z, q, lie=True, rz=q * 7 % 20 - 10); B.append(box(x, y, z + .17, .34, .2, .17))
        elif k == 'can': milkcan(b, T(x, y, z)); B.append(box(x, y, z + .31, .15, .15, .31))
        elif k in ('tub', 'barrel'):
            big = k == 'barrel'; M = T(x, y, z, rz=q * 31); P = [(.262, 0), (.3, .2), (.322, .44), (.3, .7), (.265, .9)] if big else [(.24, 0), (.29, .32), (.25, .64)]; turned(b, 0, 0, P, 'kalut', M, 14, 'staves'); H = P[-1][1]; c = [(math.cos(a) * (P[-1][0] - .02), math.sin(a) * (P[-1][0] - .02), H - .03) for a in np.linspace(0, 2 * math.pi, 15)[:-1]]; r_ = P[-1][0] - .02; Q = R['lid']; b.add(c, [tuple(range(14))], [[(round(608 + p[0] / r_ * 88) / 1024, 1 - round(928 + p[1] / r_ * 88) / 1024) for p in c]], 'kalut', False, M)
            bar(b, [[(p[0], p[1], H - .03) for p in c][::-1], [(p[0] * 1.08, p[1] * 1.08, H) for p in c][::-1]], 'kaluo', M); B.append(box(x, y, z + (.45 if big else .32), .27 if big else .24, .27 if big else .24, .45 if big else .32))
        elif k == 'crate': M = T(x, y, z, rz=q * 13 % 16 - 8); t = ('crate', 'crate2')[q % 2]; cbox(b, -.525, .525, -.4, .4, 0, .82, 'kalut', M, 'ut', pics={c: t for c in 'fblr'}); slab(b, -.54, .54, -.415, .415, .85, .035, 'kalut', M); pic(b, [(-.52, -.4, .852), (.52, -.4, .852), (.52, .4, .852), (-.52, .4, .852)], 'crate2', 'kalut', M, (.11, .15, .89, .5)); B.append(mbox(M, (0, 0, .42), (.53, .41, .42)))
        elif k == 'box': M = T(x, y, z, rz=q * 17 % 30 - 15); cbox(b, -.35, .35, -.23, .23, 0, .48, 'kalut', M, 'u', pics={'f': ('crate', 'crate2')[(q + 1) % 2], 'b': 'crate2', 'l': ('crate2', (0, 0, .7, 1)), 'r': ('crate2', (.3, 0, 1, 1)), 't': ('crate2', (.11, .15, .89, .5))}); B.append(mbox(M, (0, 0, .24), (.35, .23, .24)))
    s.put(b, id, 'panel', 'wood', B, inner=inner, hp=hp)
def stall(s, id, x, y, z, rz=0, w=2.4, kind=0):
    """Market stall: carved front, crates heaped with fruit, four posts and a striped cloth roof."""
    M = T(x, y, z, rz=rz); b = MB(); m = ('kalup', 'kaluc', 'kaluw')[kind % 3]; slab(b, -w / 2, w / 2, -.47, .45, .84, .05, 'kalut', M, low=True); n = 4
    for i in range(n): a, e = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n; pic(b, [(a, -.42, .06), (e, -.42, .06), (e, -.42, .79), (a, -.42, .79)], 'panel', m, M); plank(b, [(e, -.39, .06), (a, -.39, .06), (a, -.39, .79), (e, -.39, .79)], 'kalut', M, True)
    [leg(b, sx * (w / 2 - .05), sy * .4, [(0, .07), (2.35, .055)], 'kalut', M) for sx in (-1, 1) for sy in (-1, 1)]; cbox(b, -w / 2 + .05, w / 2 - .05, .1, .42, .3, .34, 'kalut', M, 'lr'); s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .42), (w / 2, .45, .42))], inner=True, hp=60); q = random.Random(kind * 7 + int(x * 3)); b = MB(); F_ = ('apple', 'cabbage', 'potato', 'fish', 'onion', 'egg'); COL = {'apple': .068, 'cabbage': .1, 'potato': .06, 'fish': 0, 'onion': .055, 'egg': .045}
    for i in range(3):
        cx = -w / 3 + i * w / 3; k = F_[(kind * 2 + i) % 6]; O = M @ T(cx, 0, .84) @ T(rx=7); cbox(b, -.34, .34, -.32, .3, 0, .15, 'kalut', O, 'ut', pics={c: ('crate2', (0, .62, 1, 1)) for c in 'fb'} | {c: ('crate2', (0, .62, .9, 1)) for c in 'lr'}); nx, ny = 4, 3; H = lambda a, c: .13 + (.07 if k != 'fish' else .03) * math.sin(math.pi * a / nx) ** .5 * math.sin(math.pi * c / ny) ** .5 + q.uniform(0, .012); v = [(-.32 + .64 * a / nx, -.30 + .58 * c / ny, H(a, c)) for c in range(ny + 1) for a in range(nx + 1)]; R_ = R[k]; U = lambda a, c: ((R_[0] + 1 + round(62 * a / nx)) / 1024, 1 - (R_[3] - 1 - round(62 * c / ny)) / 1024)
        b.add(v, [(c * 5 + a, c * 5 + a + 1, c * 5 + a + 6, c * 5 + a + 5) for c in range(ny) for a in range(nx)], [[U(a, c), U(a + 1, c), U(a + 1, c + 1), U(a, c + 1)] for c in range(ny) for a in range(nx)], 'kodin', True, O)
        if COL[k]:
            for j in range(5): a, r_ = j * 2.4 + i, COL[k] * q.uniform(.9, 1.1); px, py = math.cos(a) * (.05 + .036 * j), math.sin(a) * (.05 + .034 * j); turned(b, px, py, [(0, .17), (r_ * .95, .17 + r_ * .7), (r_ * .8, .17 + r_ * 1.45), (0, .17 + r_ * 1.85)], 'kodin', O, 6, k)
    s.put(b, id + 'g', 'window', 'wood', [mbox(M, (0, 0, .95), (w / 2 - .1, .32, .1))], inner=True, ghost=True, hp=8); flag_awning(s, id + 'a', M @ T(0, .5, 0), 0, w + .1, 2.42, 1.15, .28, (('cloth', 'linen'), ('greentrim', 'linen'), ('bluetrim', 'linen'))[kind % 3])
def seats(s, id, M, n, mat='cloth'):
    """Row of folding cinema seats with cast sides, facing -y."""
    b = MB(); w = .54; m = 'kalu'
    for i in range(n + 1):
        X = i * w; P = [(.14, 0), (.1, .32), (.13, .6), (-.36, .6), (-.36, .52), (-.12, .4), (-.2, 0)]
        for sg in (-1, 1): Q = [(X + sg * .02, a, h) for a, h in (P if sg < 0 else P[::-1])]; b.add(Q[::-1] if sg > 0 else Q[::-1], [tuple(range(7))], [[(round(455 + 40 * (p[1] + .4)) / 1024, 1 - round(240 - 160 * p[2]) / 1024) for p in (Q[::-1])]], 'kiilto', False, M)
        pic(b, [(X - .02, -.2, 0), (X + .02, -.2, 0), (X + .02, -.12, .4), (X - .02, -.12, .4)], 'iron', 'kiilto', M); cbox(b, X - .035, X + .035, -.39, .12, .6, .64, m, M, '')
    for i in range(n):
        c = (i + .5) * w; h = w / 2 - .045; up = (i * 7 + int(M[1][3] * 3)) % 3
        for q in (0, 1):  # bowed back, two halves
            a, e = (-h, 0) if q == 0 else (0, h); y0, y1 = (.02, .06) if q == 0 else (.06, .02); za, ze = (.9, .97) if q == 0 else (.97, .9); pic(b, [(c + a, y0, .44), (c + e, y1, .44), (c + e, y1 + .11, ze), (c + a, y0 + .11, za)], 'seat', 'kangas', M, (.5 * q, 0, .5 + .5 * q, 1)); plank(b, [(c + a, y0 + .11, za), (c + e, y1 + .11, ze), (c + e, y1 + .14, ze), (c + a, y0 + .14, za)], m, M)
        b.add([(c + h, .06, .42), (c - h, .06, .42), (c - h, .16, .9), (c, .2, .97), (c + h, .16, .9)], [(0, 1, 2, 3, 4)], [[(p[0] / 1024, 1 - p[1] / 1024) for p in ((20, 160), (150, 160), (150, 30), (85, 10), (20, 30))]], m, False, M)
        N_ = M @ T(c, .02, .44) @ T(rx=-80 if up else 3); cbox(b, -h, h, -.4, 0, -.04, .04, m, N_, 'b', pics={'t': 'seat', 'f': ('seat', (0, 0, 1, .12))}, pmat='kangas')
    s.put(b, id, 'panel', 'wood', [mbox(M, (n * w / 2, .02, .45), (n * w / 2, .16, .45))], inner=True, hp=22)
def projector(s, id, x, y, z, rz, up):
    """Film projector for the big screen: lamp house with a chimney to the ceiling (up metres above the floor), the works, a film drum above and one below, and a brass lens towards -y."""
    M = T(x, y, z, rz=rz); b = MB(); E, PL = 'kiilto', (.0, .0, .07, .07)
    turned(b, 0, .26, [(.3, 0), (.29, .05), (.1, .13), (.075, .8)], E, M, 10, (769, 181, 779, 191)); en = {c: ('drum', PL) for c in 'fblrtu'}
    cbox(b, -.1, .1, .02, .58, .8, .9, E, M, '', pics=en); cbox(b, -.085, .085, .0, .1, .9, 1.6, E, M, 'ut', pics=en)
    # lamp house with a hood
    cbox(b, -.17, .17, .1, .6, .9, 1.58, E, M, 'ut', pics={'l': 'lamph', 'r': 'lamph', 'b': ('lamph', (.1, .02, .9, 1)), 'f': ('drum', PL)}); q0, q1, q2 = [[(-w, a, h), (w, a, h), (w, c, h), (-w, c, h)] for w, a, c, h in ((.19, .08, .62, 1.58), (.19, .08, .62, 1.62), (.06, .29, .41, 1.76))]
    [pic(b, [P[i], P[(i + 1) % 4], Q[(i + 1) % 4], Q[i]], 'drum', E, M, PL) for P, Q in ((q0, q1), (q1, q2)) for i in range(4)]; turned(b, 0, .35, [(.055, 1.74), (.055, up - .05), (.1, up - .045), (.1, up + .02)], E, M, 8, (769, 181, 779, 191))
    # works, lens
    cbox(b, -.11, .11, -.24, .02, 1.16, 1.66, E, M, '', pics={'l': 'mech', 'r': 'mech', 'f': ('drum', PL), 'b': ('drum', PL), 't': ('drum', PL), 'u': ('drum', PL)}); b.lathe([(.075, 0), (.075, .06), (.05, .07), (.05, .2), (.062, .21), (.062, .26), (.048, .26), (.044, .225)], 'brass', 10, M=M @ T(0, -.24, 1.42, rx=90)); b.lathe([(.046, .228), (0, .238)], 'dark', 10, M=M @ T(0, -.24, 1.42, rx=90))
    for cy, cz, r, t in ((-.1, 1.93, .25, .055), (-.2, .93, .21, .05)):
        n = 14; A_ = [2 * math.pi * k / n + math.pi / n for k in range(n)]; P = [(cy + math.cos(a) * r, cz + math.sin(a) * r) for a in A_]; x0, y0, x1, y1 = R['drum']; U = lambda a: (round(x0 + 48 + 47 * math.cos(a)) / 1024, 1 - round(y0 + 48 - 47 * math.sin(a)) / 1024)
        b.add([(t, p, h) for p, h in P], [tuple(range(n))], [[U(a) for a in A_]], E, False, M); b.add([(-t, p, h) for p, h in P[::-1]], [tuple(range(n))], [[U(math.pi - a) for a in A_[::-1]]], E, False, M)
        [pic(b, [(t, *P[i]), (-t, *P[i]), (-t, *P[(i + 1) % n]), (t, *P[(i + 1) % n])], 'drum', E, M, PL) for i in range(n)]
    # crank with a wooden grip on the side
    b.tube([(.11, -.11, 1.24), (.17, -.11, 1.24), (.17, -.11, 1.1)], .011, 'steel', 5, M=M); b.tube([(.165, -.11, 1.1), (.25, -.11, 1.1)], .017, 'darkwood', 6, M=M)
    s.put(b, id, 'panel', 'steel', [mbox(M, (0, .1, .95), (.2, .5, .95))], inner=True, hp=60)
def press(s, id, x, y, z, rz=0):
    """Printing press in dark green enamel: gears on the sides, cylinders, feed board, delivery table and a flywheel."""
    M = T(x, y, z, rz=rz); b = MB(); P = [(-1.15, 0), (1.15, 0), (1.15, .5), (.75, .62), (.55, 1.25), (-.3, 1.3), (-.5, .95), (-1.15, .8)]; Q = uvs('press', (.03, .04, .97, .96)); U = lambda p: (round((Q[0][0] + (Q[1][0] - Q[0][0]) * (p[0] + 1.15) / 2.3) * 1024) / 1024, round((Q[0][1] + (Q[3][1] - Q[0][1]) * p[1] / 1.3) * 1024) / 1024)
    for sg in (-1, 1):
        for o in (-.035, .035): X = sg * .72 + o; q = [(X, a, h) for a, h in P]; q = q if o > 0 else q[::-1]; b.add(q, [tuple(range(8))], [[U((p[1], p[2])) for p in q]], 'kiilto', False, M)
        for i in range(8): a, e = P[i], P[(i + 1) % 8]; pic(b, [(sg * .72 - .035, a[0], a[1]), (sg * .72 + .035, a[0], a[1]), (sg * .72 + .035, e[0], e[1]), (sg * .72 - .035, e[0], e[1])], 'press', 'kiilto', M, (.1, .01, .9, .06)) if i else None
    cyl = lambda y, z, r, m, L=1.36, seg=16: b.lathe([(r, -L / 2), (r, L / 2)], m, seg, M=M @ T(0, y, z, ry=90)); cyl(.12, .82, .4, 'steel', seg=20); cyl(-.42, .62, .16, 'dark', seg=12); cyl(.62, .72, .13, 'dark', seg=12); cyl(.28, 1.3, .07, 'brass', seg=8)
    cbox(b, -.68, .68, -1.75, -.3, .86, .9, 'kalut', M, '', pics={'t': 'top'}); cbox(b, -.55, .55, -1.68, -1.05, .9, 1.02, 'linen', M, 'ut'); pic(b, [(-.55, -1.68, 1.02), (.55, -1.68, 1.02), (.55, -1.05, 1.02), (-.55, -1.05, 1.02)], 'linen', 'kodin', M); N_ = M @ T(0, .75, 1.35, rx=-22); cbox(b, -.65, .65, -.5, .5, -.02, .02, 'kalut', N_, ''); sign3(b, 'lehti', (0, 0, 0), .55, .8, N_ @ T(.3, .05, .05, rx=-90)); sign3(b, 'lehti', (0, 0, 0), .55, .8, N_ @ T(-.3, .02, .045, rx=-90, rz=3)); [ybox(b, sg * .6 - .03, sg * .6 + .03, -1.68, -1.62, 0, .86, 'iron', M) for sg in (-1, 1)]; ybox(b, -.68, .68, -.9, .9, .1, .22, 'iron', M)
    W = M @ T(.86, .1, .72, ry=90); b.tube([(math.cos(a) * .56, math.sin(a) * .56, 0) for a in np.linspace(0, 6.283, 21)], .035, 'iron', 5, M=W); [b.tube([(0, 0, 0), (math.cos(a) * .55, math.sin(a) * .55, 0)], .02, 'iron', 4, caps=False, M=W) for a in np.linspace(0, 6.283, 7)[:-1]]; b.tube([(0, 0, -.2), (0, 0, .06)], .05, 'brass', 8, M=W); s.put(b, id, 'panel', 'steel', [mbox(M, (0, .1, .6), (.78, .95, .6)), mbox(M, (0, -1.25, .5), (.68, .45, .5))], inner=True, hp=500)
def typecase(s, id, x, y, z, rz=0, w=1.6):
    """Slanting type cases on a cabinet of flat drawers."""
    M = T(x, y, z, rz=rz); b = MB(); m = 'kaluw'; W = w / 2; cbox(b, -W, W, -.27, .28, 0, .95, m, M, 'u', True, {'l': 'panel', 'r': 'panel'})
    for c in (0, 1): [cbox(b, -W + .03 + c * W, -.03 + c * W, -.29, -.27, .06 + k * .147, .195 + k * .147, m, M, 'b', pics={'f': 'drawer'}) for k in range(6)]
    C_ = M @ T(0, 0, 1.16, rx=28); cbox(b, -W, W, -.34, .34, -.03, .05, m, C_, 't'); [sign3(b, 'kirjasin', (0, 0, 0), W - .03, .62, C_ @ T(sg * W / 2, 0, .03, rx=-90)) for sg in (-1, 1)]; [cbox(b, a, e, p, q, .03, .06, m, C_, 'u') for a, e, p, q in ((-W, W, -.34, -.31), (-W, W, .31, .34), (-.02, .02, -.31, .31), (-W, -W + .03, -.31, .31), (W - .03, W, -.31, .31))]; cbox(b, -W, W, .2, .28, .95, 1.3, m, M, 'u'); front(s, id, M, .36, 1.1); s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .62), (w / 2, .28, .62))], inner=True, hp=60)
def bulb(s, x, y, z, id='lamp', shade='enamel'):
    """Lamp on a cord from the ceiling: enamel or brass shade, or pleated cloth with a fringe in the homes ('home')."""
    v, f = [], []
    for r in s.recs:
        if r['state'] == 'hurt' or r['kind'] in ('rubble', 'glass', 'door'): continue
        n = len(v); v += [V(p) for p in r['co']]; f += [tuple(int(q) + n for q in t) for t in r['tri']]
    top = BVHTree.FromPolygons(v, f, all_triangles=True).ray_cast(s.G @ V((x, y, z + .2)), V((0, 0, 1)))[0]; assert top, f'{s.name}: nothing above {id}'; hang = top.z - (s.G @ V((x, y, z))).z; assert hang < 3.6, f'{s.name} {id}: cord {hang:.1f} m'; b = MB(); C = T(x, y, z); b.lathe([(.06, hang + .01), (.05, hang - .035), (0, hang - .05)][::-1], 'brass', 8, M=C); b.tube([(x, y, z + hang), (x, y, z + .17)], .007, 'iron', 4, caps=False)
    if shade == 'home': turned(b, x, y, [(.27, z - .07), (.235, z + .02), (.1, z + .21)], 'kodin', None, 14, 'pleat'); turned(b, x, y, [(.095, z + .205), (.228, z + .02), (.262, z - .04)], 'kodin', None, 14, 'linen'); turned(b, x, y, [(.1, z + .205), (.03, z + .25), (.0, z + .26)], 'kiilto', None, 8, 'fire')
    else: b.lathe([(.2, .02), (.17, .07), (.06, .13), (.035, .19), (0, .2)], shade, 14, M=C); b.lathe([(.055, .125), (.165, .062), (.193, .02), (.2, .02)], 'tinwhite', 14, M=C)
    b.lathe([(0, -.05), (.035, -.035), (.045, 0), (.03, .055), (0, .1)], 'flame', 8, M=C); s.put(b, id, 'window', 'steel', [box(x, y, z + .1, .1, .1, .2)], inner=True, ghost=True, hp=8); s.mark('lamp', x, y, z + .02)
# ------------------------------------------------------------------ new things: no collision, so nobody bumps into them
def carpet(s, id, x, y, z, w, d, rz=0, r='rug'): b = MB(); M = T(x, y, z, rz=rz); pic(b, [(-w / 2, -d / 2, .009), (w / 2, -d / 2, .009), (w / 2, d / 2, .009), (-w / 2, d / 2, .009)], r, 'kodin', M); s.put(b, id, 'window', 'cloth', [mbox(M, (0, 0, .02), (w / 2, d / 2, .02))], inner=True, ghost=True, hp=20)
def wallshelf_(b, M, x, z, w=1.5):
    """Two boards with china on the wall; y = 0 is the wall, front towards -y."""
    for k in (0, 1): zz = z + k * .36; cbox(b, x - w / 2, x + w / 2, -.2, 0, zz - .025, zz, 'kalut', M, 'b'); pic(b, [(x - w / 2 + .04, -.1, zz), (x + w / 2 - .04, -.1, zz), (x + w / 2 - .04, -.1, zz + .3), (x - w / 2 + .04, -.1, zz + .3)], 'china', 'kodin', M, (0 if k else .1, 0, .9 if k else 1, 1))
    for sg in (-1, 1): X = x + sg * (w / 2 - .01); cbox(b, X - .012, X + .012, -.17, 0, z - .16, z + .74, 'kalut', M, 'bu', True)
def mirror(b, M, x, z, w=.5, h=1.0): outline(b, [(x - w / 2, z - h / 2), (x + w / 2, z - h / 2)] + arc(x + w / 2, x - w / 2, z + h / 2 - .09, .09, 6), -.04, 0, 'kiilto', M, 'mirror', back=False, rim='kalu')
