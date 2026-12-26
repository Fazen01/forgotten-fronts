"""The broken ship of the Guadalcanal map: a cargo steamer that ran onto a sandbar and broke in two. Invented, in the style of the Japanese cargo ships of the 1930s.
Run: FF_SUMMER=1 blender -b --factory-startup -P tools/blender/laiva.py            (then python tools/blender/apart.py laiva_s)
Everything is built upright, in the ship's own measures: X along the ship (+ = bow), Y to port, Z up from the keel, main deck at D. frame() then puts each half where it lies: stern low in the sea and leaning to starboard, bow up on the sand and leaning to port.
In the finished models z = 0 is the surface of the sea, and the sand has to lie as bar() says; src/maps/Wreck.ts holds the same numbers. Three models: laiva_a (stern half), laiva_b (bow half), laiva_c (what lies in the gap between them)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitcity import *
from kit44 import goods, strut, along, sack
from mathutils.geometry import delaunay_2d_cdt
D = 8.2; LOAD = 5.0  # height of the main deck above the keel; up to LOAD the hull is painted red
class Half:
    def __init__(h, name, O, px, pz, pitch, roll): h.name, h.O, h.px, h.pz = name, O, px, pz; h.M = T(px - O, 0, pz, rx=roll, ry=-pitch) @ T(-px, 0, -D); h.I = h.M.inverted()
    def at(h, X, Y, Z): return h.M @ V((X, Y, Z))
    def soil(h, X, Y):
        """Height (ship's own) at which the sand lies here."""
        Z = D - 5
        for _ in range(4): p = h.at(X, Y, Z); Z += bar(p.x + h.O) - p.z
        return Z
A = Half('laiva_a', -25, -5.5, 6.2, 3, 6); B_ = Half('laiva_b', 13.5, 5.5, 4.7, 3, -8); C_ = Half('laiva_c', 0, 0, D, 0, 0)
def bar(v): return float(np.interp(v, (-60, -48, -44, -36, -28, -20, -14.5, -5.5, 0, 5.5, 14, 24, 32), (-4.0, -3.0, -2.6, -1.35, -.62, .02, .4, .85, 1.0, 1.05, 1.12, 1.15, 1.0)))
def wide(X, Z):
    """Half the width of the hull."""
    if X < 0:
        t = (-35 - X) / (9.2 - .33 * (D - min(Z, D))); return 6.2 if t <= 0 else 6.2 * math.sqrt(max(0, 1 - min(1, t) ** 2.3))
    t = (X - 8) / (stem(Z) - 8); return 6.0 if t <= 0 else 6.0 * (1 - min(1, t) ** (1.5 + .1 * Z))
def stem(Z): return 19.6 + .30 * (Z - 4)
# ------------------------------------------------------------------ plates with holes and torn edges
def dense(P, step, closed=True):
    o = []
    for p, q in zip(P, P[1:] + (P[:1] if closed else [])): n = max(1, math.ceil(math.dist(p, q) / step - 1e-6)); o += [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(n)]
    return o + ([] if closed else [P[-1]])
def isin(p, poly):
    x, y = p; c = False
    for (a, b), (d, e) in zip(poly, poly[1:] + poly[:1]):
        if (b > y) != (e > y) and x < (d - a) * (y - b) / (e - b) + a: c = not c
    return c
def away(p, line, closed=True):
    """Distance from a point to a line of points."""
    d = 1e9
    for a, b in zip(line, line[1:] + (line[:1] if closed else [])): u, w = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * u + (p[1] - a[1]) * w) / (u * u + w * w + 1e-12))); d = min(d, math.hypot(p[0] - a[0] - u * t, p[1] - a[1] - w * t))
    return d
def tear(cx, cz, rx, rz, seed, n=13, rough=.26):
    """Ragged outline of a hole."""
    q = random.Random(seed); return [(cx + math.cos(a) * rx * k, cz + math.sin(a) * rz * k) for i in range(n) for a, k in [((i + q.uniform(-.38, .38)) * 6.2832 / n, 1 + rough * ((.75 if i % 2 else -.75) * q.random() + .8 * q.uniform(-1, 1)))]]
def ragged(pts, seed, amp=.5, step=.42):
    """The torn end of a plate: a line through pts with teeth."""
    q = random.Random(seed); L = dense(pts, step, False); return [L[0]] + [(x + q.uniform(-amp, amp) * (1 if i % 2 else .55), y + q.uniform(-.1, .1)) for i, (x, y) in enumerate(L[1:-1])] + [L[-1]]
def plate(b, S, flip, poly, holes=(), step=.95, out='laivam', inn='laivai', th=.03, torn=(), curl=(), lines=(), seed=0):
    """Skin of steel over the outline poly in (u, w), with holes. S(u, w) = place in the ship. torn: lines along which it was ripped. curl: (line, closed, how far it bends out, reach). out: surface, or function of (u, w)."""
    P = dense(poly, step); E = [(i, (i + 1) % len(P)) for i in range(len(P))]; H = [dense(h, step) for h in holes]
    for h in H: n = len(P); P = P + h; E += [(n + i, n + (i + 1) % len(h)) for i in range(len(h))]
    ok = lambda p: isin(p, poly) and not any(isin(p, h) for h in holes); u0, u1, w0, w1 = min(p[0] for p in poly), max(p[0] for p in poly), min(p[1] for p in poly), max(p[1] for p in poly); edge = list(P); q = random.Random(seed)
    far = lambda p, r: min(math.dist(p, e) for e in edge) > r
    for w in lines:
        k = max(2, round((u1 - u0) / step)); prev = -1
        for i in range(k + 1):
            p = (u0 + (u1 - u0) * i / k, w)
            if ok(p) and far(p, .12): P.append(p); (prev >= 0) and E.append((prev, len(P) - 1)); prev = len(P) - 1
            else: prev = -1
    nu, nw = max(1, round((u1 - u0) / step)), max(1, round((w1 - w0) / step))
    for i in range(nu + 1):
        for j in range(nw + 1):
            p = (u0 + (u1 - u0) * i / nu + (step * .5 if j % 2 else 0), w0 + (w1 - w0) * j / nw)
            if ok(p) and far(p, step * .42) and all(abs(p[1] - w) > step * .3 for w in lines): P.append(p)
    # close to a rip the plate needs more corners to bend
    for line, closed, amp, reach in curl:
        for r in (.3 * reach, .62 * reach):
            for a, c in zip(line, line[1:] + (line[:1] if closed else [])):
                m = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2); l = math.dist(a, c) + 1e-9; nx, ny = (c[1] - a[1]) / l, -(c[0] - a[0]) / l
                for sg in (-1, 1):
                    p = (m[0] + nx * r * sg, m[1] + ny * r * sg)
                    if ok(p) and min(math.dist(p, e) for e in P) > .3 * reach: P.append(p)
    vs, _, fs, *_ = delaunay_2d_cdt([V(p) for p in P], E, [], 0, 1e-5); F = [tuple(f) for f in fs if ok((sum(vs[i].x for i in f) / 3, sum(vs[i].y for i in f) / 3))]
    use = sorted({i for f in F for i in f}); at = {k: i for i, k in enumerate(use)}; F = [tuple(at[i] for i in f) for f in F]; U = [(vs[k].x, vs[k].y) for k in use]; O_, I_ = [], []; e = .02; mu = round((u0 + u1) / 2); G_ = [(u - mu, w) for u, w in U]  # the file can only hold picture coordinates up to 31
    for u, w in U:
        p = V(S(u, w)); du, dw = V(S(u + e, w)) - V(S(u - e, w)), V(S(u, w + e)) - V(S(u, w - e)); n = du.cross(dw).normalized() * (-1 if flip else 1); d = 0
        for line, closed, amp, reach in curl:
            r = away((u, w), line, closed)
            if r < reach: d += amp * (1 - r / reach) ** 2 * (.62 + .5 * nz(u * 2.3 + seed, w * 2.9 + amp))
        O_.append((p + n * d)[:]); I_.append((p + n * (d - th))[:])
    groups = {}
    for f in F: c = (sum(U[i][0] for i in f) / 3, sum(U[i][1] for i in f) / 3); groups.setdefault(out(*c) if callable(out) else out, []).append(f)
    o = (lambda f: f[::-1]) if flip else (lambda f: f)
    for m, fs in groups.items(): b.add(O_, [o(f) for f in fs], [[G_[i] for i in o(f)] for f in fs], m, True)
    if inn: b.add(I_, [o(f)[::-1] for f in F], [[G_[i] for i in o(f)[::-1]] for f in F], inn, True)
    cnt = {}
    for f in F:
        for a, c in zip(f, f[1:] + f[:1]): cnt[(a, c)] = 1
    rim = []
    for a, c in cnt:
        if (c, a) in cnt: continue
        m = ((U[a][0] + U[c][0]) / 2, (U[a][1] + U[c][1]) / 2)
        if any(away(m, h) < .03 for h in holes) or any(away(m, t, False) < .03 for t in torn): rim.append((a, c))
    if rim: b.add([p for a, c in rim for p in (O_[a], O_[c], I_[c], I_[a])], [((4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) if flip else (4 * i + 3, 4 * i + 2, 4 * i + 1, 4 * i)) for i in range(len(rim))], [[(0, 0), (.3, 0), (.3, .05), (0, .05)]] * len(rim), 'rust', False)
def face(b, p, mat, n, cell=.9, M=None):
    """Flat face that looks towards n."""
    P = [V(q) for q in p]; b_ = (P[1] - P[0]).cross(P[-1] - P[0]).dot(V(n)) > 0; quad(b, p if b_ else p[::-1], mat, M, None, cell)
def wallbox(S, a, e, k, t, th=.05):
    """Collision box behind a stretch of the hull: u from a to e, w from k to t."""
    m = (k + t) / 2; p, q = V(S(a, m)), V(S(e, m)); c = V(S((a + e) / 2, m)); x = (q - p).normalized(); z = (V(S((a + e) / 2, t)) - V(S((a + e) / 2, k))).normalized(); y = z.cross(x).normalized(); z = x.cross(y); M = Matrix(((x.x, y.x, z.x, c.x), (x.y, y.y, z.y, c.y), (x.z, y.z, z.z, c.z), (0, 0, 0, 1))); return mbox(M, (0, 0, 0), ((q - p).length / 2 + .015, th, (t - k) / 2))
def hullboxes(S, u0, u1, w0, top, holes, part=2.3):
    """Boxes for a side of the hull, leaving the holes (u0, u1, w0, w1) open."""
    o = []; n = max(1, round((u1 - u0) / part)); cuts = [u0 + (u1 - u0) * i / n for i in range(n + 1)]
    for a, e in zip(cuts, cuts[1:]):
        for p, q, za, _, ta, te in cutrect(a, e, w0, top, [h for h in holes if h[1] > a and h[0] < e]):
            if q - p > .04 and min(ta, te) - za > .04: o.append(wallbox(S, p, q, za, min(ta, te)))
    return o
def clear(h, k=.8):
    """The part of a ragged hole that is open for people and bullets."""
    x = [p[0] for p in h]; z = [p[1] for p in h]; cx, cz = (min(x) + max(x)) / 2, (min(z) + max(z)) / 2; return cx - (max(x) - min(x)) / 2 * k, cx + (max(x) - min(x)) / 2 * k, cz - (max(z) - min(z)) / 2 * k, cz + (max(z) - min(z)) / 2 * k
def swall(b, B, p, q, z0, z1, holes=(), out='laivav', inn='laivav', th=.05, cell=.9, top=True):
    """Straight steel wall from p to q, seen from outside left to right. holes: (from, to, bottom, top) along it."""
    L = math.dist(p, q); M = T(p[0], p[1], 0, rz=math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))); h = th / 2
    for a, e, za, ze, ta, te in cutrect(0, L, z0, lambda x: z1, list(holes)):
        c_ = .28 if e - a < .5 and ta - za < 1.6 else cell; quad(b, [(a, -h, za), (e, -h, ze), (e, -h, te), (a, -h, ta)], out, M, cell=c_); quad(b, [(e, h, ze), (a, h, za), (a, h, ta), (e, h, te)], inn, M, cell=c_); B.append(mbox(M, ((a + e) / 2, 0, (za + ta) / 2), ((e - a) / 2, max(h, .04), (ta - za) / 2)))
    for a, e, k, t in holes:
        for x, sg in ((a, 1), (e, -1)): quad(b, [(x, -h, k), (x, h, k), (x, h, t), (x, -h, t)][::sg], 'laivav', M, cell=9)
        for z, sg in ((k, 1), (t, -1)): quad(b, [(a, -h, z), (e, -h, z), (e, h, z), (a, h, z)][::sg], 'laivav', M, cell=9)
    if top: quad(b, [(0, -h, z1), (L, -h, z1), (L, h, z1), (0, h, z1)], out, M, cell=3)
    for x, sg in ((0, -1), (L, 1)): quad(b, [(x, -h, z0), (x, h, z0), (x, h, z1), (x, -h, z1)][::sg], out, M, cell=9)
    return M
def port(s, b, id, M, x, z, th=.05, r=.17, glass=0):
    """Round window: the square hole in the wall is .42 wide, the ring covers its corners. glass: 0 = gone, 1 = there."""
    n = 14; h = th / 2
    for sg in (-1, 1):
        y = sg * (h + .006); R = [[(x + math.cos(a) * q, sg * (h + w), z + math.sin(a) * q) for a in np.linspace(0, 6.2832, n + 1)[:-1]] for q, w in ((.335, .004), (.30, .03), (.21, .035), (r, .0))]
        v = [p for k in R for p in k]; f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(3) for k in range(n)]; b.add(v, [g if sg < 0 else g[::-1] for g in f], [[(v[j][0], v[j][2]) for j in (g if sg < 0 else g[::-1])] for g in f], 'laivab', True, M)
    a = np.linspace(0, 6.2832, n + 1); v = [(x + math.cos(t) * r, y, z + math.sin(t) * r) for y in (-h, h) for t in a[:-1]]; f = [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)]; b.add(v, f, [[(v[j][0], v[j][1]) for j in g] for g in f], 'brass', True, M)
    if glass: glasspanes(s, id, M, 0, [(x - r, x + r, z - r, z + r)])
def steeldoor(s, id, M, x, w, h, z0, open_=100, hinge=-1, out=1, mat='laivav'):
    """Steel door standing open, with its frame. out = 1: opens to the inside (+y of the wall)."""
    f = MB()
    for sg in (-1, 1): ybox(f, x + sg * (w / 2 - .005), x + sg * (w / 2 + .06), -.045, .045, z0, z0 + h + .06, mat, M)
    ybox(f, x - w / 2 - .06, x + w / 2 + .06, -.045, .045, z0 + h, z0 + h + .06, mat, M); s.put(f, id + 'fr', 'window', 'steel', [mbox(M, (x, 0, z0 + h / 2), (w / 2, .04, h / 2))], ghost=True)
    d = MB(); L = M @ T(x + hinge * (w / 2 - .02), out * .06, z0 + .02) @ T(rz=-hinge * open_ * out) @ T(-hinge * w / 2, 0, h / 2); d.box((0, 0, 0), (w - .03, .04, h - .04), mat, ch=.006, grain=2, M=L); d.box((0, 0, 0), (w - .2, .056, h - .22), mat, ch=.012, grain=2, M=L)
    for z in (-.55, 0, .55): [d.tube([(-hinge * (w / 2 - .02), sy * .03, z), (-hinge * (w / 2 - .16), sy * .06, z + .05)], .013, 'iron', 5, M=L) for sy in (-1, 1)]
    s.put(d, id, 'door', 'steel', [mbox(L, (0, 0, 0), (w / 2 - .02, .03, h / 2 - .02))], hp=90)
def stairs(s, id, M, w, rise, n, run=.25, rails=(-1, 1), mat='laivah', depth=None):
    """Open steel stairs climbing along +x from the origin of M. rails: sides (y) with a handrail."""
    b = MB(); B = []; h = rise / n; L = n * run; an = math.degrees(math.atan2(rise, L))
    for i in range(n): x, z = (i + .5) * run, (i + 1) * h; b.box((x, 0, z - .02), (run + .02, w - .05, .035), mat, M=M, grain=1); B.append(mbox(M, (x, 0, z - .06), (run / 2 + .02, w / 2, .06)))
    for sg in (-1, 1): strut(b, (-.02, sg * (w / 2 - .02), .02), (L + .02, sg * (w / 2 - .02), rise + .02 - h), .03, .22, 'laivav', M)
    for sg in rails:
        y = sg * (w / 2 - .02); b.tube([(-.02, y, 0), (.02, y, .92), (L, y, rise + .9), (L + .02, y, rise)], .021, 'laivav', 6, M=M); b.tube([(.02, y, .5), (L, y, rise + .48)], .013, 'laivav', 5, M=M); [b.tube([(L * t, y, rise * t), (L * t, y, rise * t + .92)], .016, 'laivav', 5, M=M) for t in (.33, .67)]
        B += [[*mbox(M @ T(L / 2, y, rise / 2 + e) @ T(ry=-an), (0, 0, 0), (L / 2 / math.cos(math.radians(an)) - .12, .03, .03))] for e in (.9, .49)]
    s.put(b, id, 'fixed', 'steel', B)
def rails(s, id, pts, z, h=1.0, gone=(), post=1.5, hp=40, mat='laivav', bent=0):
    """Ship's railing: posts and three bars along (x, y). gone: stretches (0..1 of the whole length) that were torn away."""
    seg = []; tot = sum(math.dist(p, q) for p, q in zip(pts, pts[1:])); at = 0; q_ = random.Random(len(pts) * 7 + int(z * 10))
    for p, q in zip(pts, pts[1:]):
        L = math.dist(p, q); n = max(1, round(L / post))
        for i in range(n):
            t = (at + L * (i + .5) / n) / tot
            if not any(a < t < e for a, e in gone): seg.append((tuple(p[k] + (q[k] - p[k]) * i / n for k in (0, 1)), tuple(p[k] + (q[k] - p[k]) * (i + 1) / n for k in (0, 1))))
        at += L
    runs = []
    for g in seg:
        if runs and math.dist(runs[-1][-1], g[0]) < .01 and len(runs[-1]) < 6: runs[-1].append(g[1])
        else: runs.append([g[0], g[1]])
    for j, r in enumerate(runs):
        b = MB(); lean = [q_.uniform(-bent, bent) for _ in r]; up = lambda i, k: (r[i][0] + lean[i] * k * .3, r[i][1] + lean[i] * k * .3, z + k * h * (1 - abs(lean[i]) * .15))
        for i in range(len(r)): b.tube([up(i, 0), up(i, 1)], .022, mat, 5)
        for k, w in ((1, .02), (.67, .012), (.35, .012)): b.tube([up(i, k) for i in range(len(r))], w, mat, 5)
        s.put(b, f'{id}{j}', 'panel', 'steel', [mbox(along((*p, z + h * k), (*q, z + h * k)), (math.dist(p, q) / 2, 0, 0), (math.dist(p, q) / 2, .03, .03)) for p, q in zip(r, r[1:]) for k in (1, .67, .35)], hp=hp)
def deckboxes(poly_w, x0, x1, z, holes, th=.05, part=1.9):
    """Boxes under a deck that reaches poly_w(x) to both sides. holes: (x0, x1, y0, y1)."""
    n = max(1, round((x1 - x0) / part)); cuts = sorted({x0 + (x1 - x0) * i / n for i in range(n + 1)} | {min(x1, max(x0, h[k])) for h in holes for k in (0, 1)}); o = []
    for a, e in zip(cuts, cuts[1:]):
        if e - a < .03: continue
        w = min(poly_w(a), poly_w(e)) * .5 + poly_w((a + e) / 2) * .5; m = (a + e) / 2; ys = [-w]; H = sorted((h[2], h[3]) for h in holes if h[0] < m < h[1])
        for c, d in H: ys += [c, d]
        ys.append(w)
        for c, d in zip(ys[::2], ys[1::2]):
            if d - c > .03: o.append(box(m, (c + d) / 2, z - th, (e - a) / 2 + .004, (d - c) / 2, th))
    return o
def words(b, txt, place, size, mat='laivat', font='C:/Windows/Fonts/YuGothB.ttc', gap=1.05, res=1):
    """Letters of paint on the hull. place(u, w) = the spot u metres to the reader's right and w up."""
    f = bpy.data.fonts.load(font, check_existing=True); x = 0
    for ch in txt:
        if ch == ' ': x += size * .45; continue
        c = bpy.data.curves.new('t', 'FONT'); c.body = ch; c.font = f; c.size = 1; c.resolution_u = res; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); me = o.to_mesh(); me.calc_loop_triangles(); P = [(v.co.x, v.co.y) for v in me.vertices]; F = [tuple(t.vertices) for t in me.loop_triangles]; x0, x1 = min(p[0] for p in P), max(p[0] for p in P)
        W = [(x + (p[0] - x0) * size, p[1] * size) for p in P]; b.add([place(*p) for p in W], F, [[W[i] for i in t] for t in F], mat, False); x += (x1 - x0) * size + size * .13 * gap; o.to_mesh_clear(); bpy.data.objects.remove(o)
    return x
def ladder(s, id, x, y, z0, z1, nx, ny, w=.42, mat='rust', wall=.16):
    """Upright iron ladder in the finished model's own measures. n = towards whoever climbs. The piece's name ends in ladder, which makes it one."""
    b = MB(); sx, sy = -ny, nx
    for sg in (-1, 1): b.tube([(x + sx * sg * w / 2, y + sy * sg * w / 2, z0), (x + sx * sg * w / 2, y + sy * sg * w / 2, z1)], .02, mat, 5)
    n = round((z1 - z0) / .3); [b.tube([(x - sx * w / 2, y - sy * w / 2, z0 + (k + .5) * (z1 - z0) / n), (x + sx * w / 2, y + sy * w / 2, z0 + (k + .5) * (z1 - z0) / n)], .012, mat, 4, caps=False) for k in range(n)]
    for z in np.arange(z0 + .5, z1, 1.7): [b.tube([(x + sx * sg * w / 2, y + sy * sg * w / 2, z), (x + sx * sg * w / 2 - nx * wall, y + sy * sg * w / 2 - ny * wall, z)], .012, mat, 4) for sg in (-1, 1) if wall]
    hx, hy = (.018, w / 2) if abs(nx) > .5 else (w / 2, .018); s.put(b, id + 'ladder', 'fixed', 'steel', [box(x, y, (z0 + z1) / 2, hx, hy, (z1 - z0) / 2)], ghost=True)
def net(s, id, P, sgn, z0, z1, hang=True, w=2.4):
    """Cargo net over the ship's side: three ladders next to each other. P(u, z) = place of the net u metres along the ship at height z."""
    b = MB(); q = random.Random(int(z1 * 100)); nx, nz_ = 8, max(6, round((z1 - z0) / .36)); G = [[None] * (nx + 1) for _ in range(nz_ + 1)]
    for j in range(nz_ + 1):
        for i in range(nx + 1): u = -w / 2 + w * i / nx; z = z0 + (z1 - z0) * j / nz_ - (.05 * math.sin(i / nx * math.pi) if j else .12 * abs(math.sin(i * 1.7))); G[j][i] = P(u * (1 + .04 * math.sin(j * .9)), z, .02 * math.sin(i * 2.1 + j * 1.3))
    for i in range(nx + 1): b.tube([G[j][i] for j in range(nz_ + 1)], .018 if i in (0, nx) else .013, 'burlap', 3, caps=False)
    for j in range(nz_ + 1): b.tube(G[j], .022 if j == nz_ else .014, 'burlap', 3, caps=False)
    s.put(b, id, 'window', 'cloth', [mbox(along(P(-w / 2, z0, 0), P(w / 2, z0, 0)), (w / 2, 0, (z1 - z0) / 2), (w / 2, .02, (z1 - z0) / 2))], ghost=True, hp=4000, inner=True)
    for k in range(3):
        u = (k - 1) * w / 3; a, e = V(P(u, z0, 0)), V(P(u, z1, 0)); up = (e - a).normalized(); side = (V(P(u + .1, z0, 0)) - a).normalized(); n = side.cross(up); c = (a + e) / 2; M = Matrix(((side.x, n.x, up.x, c.x), (side.y, n.y, up.y, c.y), (side.z, n.z, up.z, c.z), (0, 0, 0, 1))); s.put(MB(), f'{id}{k}ladder', 'fixed', 'cloth', [mbox(M, (0, 0, 0), (w / 6, .018, (e - a).length / 2))], ghost=True)
# ------------------------------------------------------------------ things on deck
def winch(s, id, x, y, z, rz=0):
    b = MB(); M = T(x, y, z, rz=rz); ybox(b, -.75, .75, -.45, .45, 0, .1, 'laivah', M); b.tube([(-.42, 0, .5), (.42, 0, .5)], .2, 'rust', 12, M=M); [b.lathe([(.05, -.03), (.36, -.03), (.36, .03), (.05, .03)], 'laivah', 14, M=M @ T(sx * .42, 0, .5, ry=90)) for sx in (-1, 1)]; [b.lathe([(.05, 0), (.15, 0), (.1, .1), (.14, .22), (.0, .22)], 'rust', 10, M=M @ T(sx * .62, 0, .5, ry=90 * sx)) for sx in (-1, 1)]
    for sx in (-1, 1): b.prism([(-.4, .1), (.4, .1), (.14, .72), (-.14, .72)], .06, 'laivah', M @ T(sx * .56, 0, 0), ch=.01); b.tube([(sx * .3, .5, .3), (sx * .3, .28, .62)], .1, 'laivah', 8, M=M)
    s.put(b, id, 'fixed', 'steel', [mbox(M, (0, 0, .42), (.72, .42, .42))])
def cowl(s, id, x, y, z, h=1.7, rz=0, r=.3, mat='laivav'):
    """Ventilator with a big round mouth."""
    b = MB(); M = T(x, y, z, rz=rz); b.tube([(0, 0, 0), (0, 0, h * .72), (.06, 0, h * .9), (.22, 0, h * 1.02), (.46, 0, h * 1.05)], [r * .72, r * .72, r * .85, r * 1.1, r * 1.35], mat, 12, caps=False, M=M); b.tube([(.45, 0, h * 1.05), (.2, 0, h * 1.01), (.04, 0, h * .88)], [r * 1.3, r * 1.02, r * .7], 'laivap', 12, caps=False, M=M); b.lathe([(r * 1.36, -.02), (r * 1.42, 0), (r * 1.36, .02), (r * 1.28, 0), (r * 1.36, -.02)], mat, 12, M=M @ T(.46, 0, h * 1.05, ry=90)); b.lathe([(r * .9, 0), (r * .9, .06), (r * .7, .08)], mat, 12, M=M)
    b.sphere((.1, 0, h * .84), r * .62, 'dark', 8, 5, M); s.put(b, id, 'fixed', 'steel', [mbox(M, (.05, 0, h * .5), (r * .72, r * .72, h * .5)), mbox(M, (.25, 0, h * 1.0), (.25, r, r))])
def bitts(s, id, x, y, z, rz=0):
    b = MB(); M = T(x, y, z, rz=rz); ybox(b, -.42, .42, -.16, .16, 0, .05, 'laivah', M); [b.tube([(sx * .26, 0, 0), (sx * .26, 0, .46), (sx * .26, 0, .5)], [.1, .1, .125], 'rust', 10, M=M) for sx in (-1, 1)]; s.put(b, id, 'fixed', 'steel', [mbox(M, (0, 0, .25), (.38, .12, .25))])
def mast(s, id, x, y, z, top, r=.27, table=None, booms=(), mat='laivav'):
    """Mast with a table for the booms. booms: (foot x, foot y, foot z, end x, y, z)."""
    b = MB(); n = 7; b.tube([(x, y, z + (top - z) * i / n) for i in range(n + 1)], [r * (1 - .55 * (i / n) ** 1.5) for i in range(n + 1)], mat, 10); b.lathe([(r * 1.3, 0), (r * 1.3, .1), (r, .14)], mat, 10, M=T(x, y, z)); B = [box(x, y, (z + top) / 2, r * .85, r * .85, (top - z) / 2)]
    if table: ybox(b, x - .5, x + .5, y - 1.5, y + 1.5, table - .06, table, mat); [strut(b, (x, y + sg * .2, table - .7), (x, y + sg * 1.3, table - .06), .08, .08, mat) for sg in (-1, 1)]
    for k in range(int((top - z) / .4) - 4): zz = z + 2.6 + k * .4; (zz < top - 1) and b.tube([(x - .17, y - r * 1.15, zz), (x + .17, y - r * 1.15, zz)], .012, 'rust', 4, caps=False)
    for fx, fy, fz, ex, ey, ez in booms: b.tube([(fx, fy, fz), ((fx + ex) / 2, (fy + ey) / 2, (fz + ez) / 2), (ex, ey, ez)], [.1, .14, .09], mat, 8); M = along((fx, fy, fz), (ex, ey, ez)); L = math.dist((fx, fy, fz), (ex, ey, ez)); B.append(mbox(M, (L / 2, 0, 0), (L / 2, .1, .1)))
    s.put(b, id, 'fixed', 'steel', B)
def wire(b, p, q, sag=.3, r=.014, n=8, mat='iron'): b.tube([(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t - sag * (1 - (2 * t - 1) ** 2)) for t in np.linspace(0, 1, n)], r, mat, 4, caps=False)
def bag(b, M, seed=0, L=.78, W=.47, H=.33):
    """Full rice bag lying down, printed on both sides."""
    q = random.Random(seed); R, U = [], []; m = 8; x0, y0, x1, y1 = (768, 512, 1024, 896); flip = q.random() < .5
    for t, w, h in ((0, .93, .16), (.07, .92, .62), (.28, 1.04, 1.02), (.72, 1.03, 1.04), (.93, .92, .60), (1, .94, .15)):
        for k in range(m + 1):
            a = -math.pi / 2 + k * 2 * math.pi / m; c, d = math.sin(a), math.cos(a); y = math.copysign(abs(c) ** .8, c) * W / 2 * w; z = H / 2 + math.copysign(abs(d) ** .75, d) * H / 2 * h * (1.04 + .05 * math.sin(seed + t * 7 + k)); z -= .035 * (1 - abs(2 * t - 1)) * (d > .5)
            R.append(((t - .5) * L, y, max(z, .0))); g = abs(k / m * 2 - 1) if k <= m else 0; u = 1 - g; u = u if k * 2 <= m else u; e = 1 - t if flip else t; U.append((((x0 + 6) + (x1 - x0 - 12) * (k % (m / 2) / (m / 2) if k not in (m // 2, m) else 1)) / 1024, 1 - ((y0 + 8) + (y1 - y0 - 16) * e) / 1024))
    f = []; uv = []
    for i in range(5):
        for k in range(m):
            g = (i * (m + 1) + k, (i + 1) * (m + 1) + k, (i + 1) * (m + 1) + k + 1, i * (m + 1) + k + 1); f.append(g); w = [U[j] for j in g]; lo = (x0 + 6) / 1024
            if k == m // 2: w[0] = (lo, w[0][1]); w[1] = (lo, w[1][1])  # the print starts again on the other side
            uv.append(w)
    for i, sg in ((0, 1), (5, -1)): g = [i * (m + 1) + k for k in range(m)][::sg]; f.append(tuple(g)); uv.append([(U[j][0], U[j][1]) for j in g])
    b.add(R, f, uv, 'kyltit', True, M)
def sacks(s, id, x, y, z, nx=4, ny=2, nz_=3, rz=0, seed=1, inner=False, M=None):
    """Wall of rice sacks: something to kneel behind."""
    q = random.Random(seed); b = MB(); F = (M or I4) @ T(x, y, z, rz=rz); W = .74; Hh = .3; k = 0
    for j in range(nz_):
        for i in range(nx - (j % 2)):
            for l in range(ny if j < nz_ - 1 else 1): k += 1; bag(b, F @ T((i - (nx - 1 - (j % 2)) / 2) * W, (l - (ny - 1) / 2) * .44, j * Hh, rz=q.uniform(-6, 6) + 180 * (k % 2)), seed * 31 + k)
    s.put(b, id, 'panel', 'sandbag', [mbox(F, (0, 0, Hh * nz_ / 2), (nx * W / 2 - .06, ny * .22, Hh * nz_ / 2))], inner=inner, hp=170)
def crates(s, id, items, inner=False, M=None):
    """Boxes with Japanese writing: (x, y, z, turned, which, size)."""
    for i, (x, y, z, rz, k, w) in enumerate(items):
        b = MB(); F = (M or I4) @ T(x, y, z, rz=rz); d, h = w * .74, w * .7; b.box((0, 0, h / 2), (w, d, h), 'lumber', ch=.008, M=F, grain=0); [b.box((sx * (w / 2 - .05), sy * (d / 2 + .008), h / 2), (.09, .022, h), 'wood', M=F) for sx in (-1, 1) for sy in (-1, 1)]; [b.box((sx * (w / 2 + .008), 0, h - .07), (.022, d, .09), 'wood', M=F) for sx in (-1, 1)]
        for sg in (0, 180): kyltti(b, f'crate{k}', (0, -d / 2 - .004, h / 2), w - .2, min(h * .8, (w - .2) / 2), F @ T(rz=sg))
        s.put(b, f'{id}{i}', 'panel', 'wood', [mbox(F, (0, 0, h / 2), (w / 2, d / 2, h / 2))], inner=inner, hp=26)
def drums(s, id, items, inner=False, M=None):
    for i, (x, y, z, lie, rz, mat) in enumerate(items):
        b = MB(); F = (M or I4) @ T(x, y, z, rz=rz) @ (T(0, 0, .29, ry=90) @ T(0, 0, -.44) if lie else I4); b.lathe([(0, 0), (.29, 0), (.29, .27), (.305, .3), (.29, .33), (.29, .56), (.305, .59), (.29, .62), (.29, .88), (.27, .88), (.26, .85), (0, .85)], mat, 12, M=F); b.lathe([(0, 0), (.04, 0), (.04, .02), (0, .02)], 'iron', 8, M=F @ T(.17, 0, .85)); s.put(b, f'{id}{i}', 'panel', 'steel', [mbox(F, (0, 0, .44), (.26, .26, .44))], inner=inner, hp=70)
K = {'chart': (0, 0, 512, 384), 'g0': (0, 384, 128, 512), 'g1': (128, 384, 256, 512), 'g2': (256, 384, 384, 512), 'g3': (384, 384, 512, 512), 'tele': (512, 0, 768, 256), 'rose': (768, 0, 1024, 256), 'fire': (512, 256, 768, 320), 'engine': (768, 256, 1024, 320), 'wheel': (512, 320, 768, 384), 'out': (768, 320, 1024, 384), 'boat': (512, 384, 768, 448), 'galley': (768, 384, 1024, 448), 'radio': (512, 448, 768, 512), 'mess': (768, 448, 1024, 512), 'cal': (0, 512, 192, 768), 'plan': (192, 512, 512, 640), 'photo': (192, 640, 352, 768), 'letter': (352, 640, 512, 768), 'crate0': (512, 512, 768, 640), 'crate1': (512, 640, 768, 768), 'crate2': (512, 768, 768, 896), 'line': (0, 768, 256, 896), 'books': (256, 768, 512, 896)}
def kyltti(b, k, c, w, h, M=None): sign(b, K[k], c, w, h, M, 'kyltit')
def gauge(b, k, x, y, z, r, M=None): b.lathe([(r * .9, 0), (r, .01), (r, .05), (r * .92, .06)], 'brass', 12, M=(M or I4) @ T(x, y, z, rx=90)); kyltti(b, f'g{k % 4}', (x, y - .052, z), r * 1.5, r * 1.5, M)
# ------------------------------------------------------------------ rust and soot
def stains(h, holes, fire=None):
    """How rusty (0 to .65) or sooty (.75 to 1) the paint is at a place of the finished model: worst at rips, near the water and under the edge of the deck."""
    P = [(V((X, Y, Z)), r) for X, Y, Z, r in holes]
    def f(p, n):
        q = h.I @ p; k = .10 + .12 * nz(q.x * .33 + 3, q.z * .5 + q.y * .3); k += .36 * max(0, 1 - abs(p.z - .25) / 1.1) + .16 * max(0, 1 - abs(q.z - D) / 1.4)
        for c, r in P: d = (q - c).length; k = max(k, .62 * max(0, 1 - max(0, d - r * .7) / (r * .9 + .5)))
        if fire: a = fire(q, n); k = max(min(k, .66), .72 + .28 * a) if a > .12 else min(k, .66)
        return max(0, min(1, k if fire else min(k, .66)))
    return f
def light(h):
    """How bright it is under a roof: rooms with windows are easy to see in, holds and the engine room are dim."""
    def f(p): q = h.I @ V(p); return 1.05 if q.z > D and q.x < -28.5 else .95 if q.z > D else .66 if q.x < -28 else .62
    return f
# ------------------------------------------------------------------ the stern half
def hole_at(h, X, sg, w=1.25, up=2.6, seed=1):
    """Ragged way in at the height of the sand; returns the outline in (X, Z)."""
    z = h.soil(X, sg * 6); return tear(X, z + up / 2 - .55, w, up / 2 + .62, seed, 15, .17)
def ribs(b, h, sides, X0, X1, zt, holes=(), step=1.12, deep=.2, low=1.2, bent=None, skip=()):
    """Frames of the hull, with the beams they carry left to beams()."""
    n = round((X1 - X0) / step)
    for i in range(n + 1):
        X = X0 + (X1 - X0) * i / n
        for sg in sides:
            z0 = h.soil(X, sg * 6) - low; Zs = [z0 + (zt - z0) * k / 4 for k in range(5)]
            for za, ze in zip(Zs, Zs[1:]):
                if any(a - .12 < X < e + .12 and za < t and ze > k for a, e, k, t in holes.get(sg, ())): continue
                P = lambda Z, d, o=0: (X + o, sg * (wide(X, Z) - .07 - d), Z)
                for o, nx in ((-.012, -1), (.012, 1)): face(b, [P(za, 0, o), P(za, deep, o), P(ze, deep, o), P(ze, 0, o)], 'laivai', (nx, 0, 0), 9)
                face(b, [P(za, deep, -.05), P(za, deep, .05), P(ze, deep, .05), P(ze, deep, -.05)], 'laivai', (0, -sg, 0), 9)
def beams(b, X0, X1, z, holes, step=1.12, deep=.27, half=None):
    n = round((X1 - X0) / step)
    for i in range(n + 1):
        X = X0 + (X1 - X0) * i / n; w = half or wide(X, z) - .1; ys = [(-w, w)]
        for a, e, c, d in holes:
            if a - .05 < X < e + .05: ys = [(p, q) for y0, y1 in ys for p, q in ((y0, min(y1, c)), (max(y0, d), y1)) if q - p > .1]
        for p, q in ys:
            for o, nx in ((-.01, -1), (.01, 1)): face(b, [(X + o, p, z - .085), (X + o, q, z - .085), (X + o, q, z - deep), (X + o, p, z - deep)], 'laivai', (nx, 0, 0), 2.2)
            face(b, [(X - .05, p, z - deep), (X + .05, p, z - deep), (X + .05, q, z - deep), (X - .05, q, z - deep)], 'laivai', (0, 0, -1), 2.2)
def coaming(b, B, x0, x1, y1, z, h=.72):
    for sg in (-1, 1): y0 = sg * (y1 - .008); face(b, [(x0, y0, z - .3), (x1, y0, z - .3), (x1, y0, z + h), (x0, y0, z + h)], 'laivai', (0, -sg, 0)); face(b, [(x0 - .06, sg * (y1 + .06), z), (x1 + .06, sg * (y1 + .06), z), (x1 + .06, sg * (y1 + .06), z + h), (x0 - .06, sg * (y1 + .06), z + h)], 'laivah', (0, sg, 0)); ybox(b, x0 - .1, x1 + .1, sg * (y1 - .02), sg * (y1 + .12), z + h - .03, z + h + .03, 'laivah'); B.append(box((x0 + x1) / 2, sg * (y1 + .03), z + h / 2 - .1, (x1 - x0) / 2 + .06, .04, h / 2 + .1))
    for x, nx in ((x0, 1), (x1, -1)): xi = x + nx * .008; face(b, [(xi, -y1, z - .3), (xi, y1, z - .3), (xi, y1, z + h), (xi, -y1, z + h)], 'laivai', (nx, 0, 0)); face(b, [(x - nx * .06, -y1 - .06, z), (x - nx * .06, y1 + .06, z), (x - nx * .06, y1 + .06, z + h), (x - nx * .06, -y1 - .06, z + h)], 'laivah', (-nx, 0, 0)); ybox(b, x - .05 - nx * .05, x + .05 - nx * .05, -y1, y1, z + h - .03, z + h + .03, 'laivah'); B.append(box(x - nx * .03, 0, z + h / 2 - .1, .04, y1 + .06, h / 2 + .1))
    [strut(b, (x, sg * (y1 + .34), z), (x, sg * (y1 + .07), z + h - .05), .03, .06, 'laivah') for x in np.arange(x0 + .5, x1, 1.6) for sg in (-1, 1)]
def boards(s, id, x0, x1, y1, z, rows, seed=0):
    """Hatch boards that are still in place: one can walk on them, until they break."""
    q = random.Random(seed)
    for k in rows:
        n = 4; w = (x1 - x0) / n; b = MB(); a = x0 + k * w; m = 7; [b.box((a + w / 2, -y1 + (i + .5) * 2 * y1 / m + q.uniform(-.01, .01), z + .02 + q.uniform(-.006, .006)), (w - .03, 2 * y1 / m - .025, .06), 'oldcut', (0, 0, q.uniform(-.6, .6)), grain=0) for i in range(m)]; ybox(b, a - .05, a + .05, -y1, y1, z - .22, z - .01, 'rust'); s.put(b, f'{id}{k}', 'panel', 'wood', [box(a + w / 2, 0, z, w / 2, y1, .05)], hp=70)
def ropecoil(b, x, y, z, r=.34, M=None): [b.tube([(x + math.cos(a) * (r - k * .02), y + math.sin(a) * (r - k * .02), z + .03 + k * .05) for a in np.linspace(0, 6.283, 12)], .03, 'burlap', 4, caps=False, M=M) for k in range(3)]
def blind(b, S, X, Z, r=.15):
    """Porthole in the side of the hull, dark behind its glass."""
    p = V(S(X, Z)); u, w = V(S(X + .1, Z)) - V(S(X - .1, Z)), V(S(X, Z + .1)) - V(S(X, Z - .1)); x = u.normalized(); y = w.cross(u).normalized(); y = y if y.y * p.y > 0 else -y; z = x.cross(y); M = Matrix(((x.x, y.x, z.x, p.x), (x.y, y.y, z.y, p.y), (x.z, y.z, z.z, p.z), (0, 0, 0, 1))); n = 12
    R = [[(math.cos(a) * q, h, math.sin(a) * q) for a in np.linspace(0, 6.2832, n + 1)[:-1]] for q, h in ((r + .08, .004), (r + .07, .035), (r + .01, .035), (r, .012))]; v = [q for k in R for q in k]; f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(3) for k in range(n)]
    out = V((0, 1, 0)); g0 = [V(v[i]) for i in f[n]]; ok = (g0[1] - g0[0]).cross(g0[2] - g0[0]).dot(out) > 0; f = [q if ok else q[::-1] for q in f]; b.add(v, f, [[(v[j][0], v[j][2]) for j in q] for q in f], 'brass', True, M); d = tuple(range(n)); b.add(R[3], [d if ok else d[::-1]], [[(R[3][j][0], R[3][j][2]) for j in (d if ok else d[::-1])]], 'dark', False, M)
def laiva_a():
    """Stern half: two holds, engine room, house with the bridge, funnel, mast."""
    h = A; s = town('laiva_a'); s.ground = False; s.sky = light(h); Xe = -5.5; side = lambda sg: (lambda X, Z: (X, sg * wide(X, Z), Z))
    way = {-1: [hole_at(h, -18.0, -1, seed=3)], 1: [hole_at(h, -23.6, 1, seed=8)]}
    shot = {-1: [tear(-12.4, 6.0, .5, .42, 21), tear(-9.9, 7.35, .3, .3, 22, 9), tear(-33.2, 6.3, .62, .5, 23)], 1: [tear(-15.6, 6.2, .42, .5, 24), tear(-20.2, 7.1, .28, .26, 25, 9), tear(-9.6, 5.6, .7, .55, 26), tear(-31.0, 6.5, .45, .4, 27)]}
    H1, H2 = (-13.0, -8.4, -2.6, 2.6), (-26.0, -18.6, -2.6, 2.6); TR = (-16.75, -15.75, .75, 1.85); WELL = (-34.6, -31.0, -4.25, -3.15); RIM = D + 1.05
    s.smoke = stains(h, [(p[0][0] + 1, sg * 6, 3.5, 1.6) for sg in (-1, 1) for p in way[sg]] + [(sum(q[0] for q in p) / len(p), sg * 6.1, sum(q[1] for q in p) / len(p), .6) for sg in (-1, 1) for p in shot[sg]] + [(-5.4, y, z, 2.0) for y in (-6, 0, 6) for z in (3, 5, 7, 8.5)],
        lambda q, n: max(0, min(1, (1.0 - math.hypot((q.x + 28.6) / 3.0, (q.y + 1.7) / 3.6, max(0, abs(q.z - 11.6) - 1.4) / 2.6)) * 1.5 + .22 * nz(q.x * .9, q.z * 1.1 + q.y))) * (1 if q.z > D + .3 else 0) if -33 < q.x < -27.5 else 0)
    with s.at(h.M):
        # ---- outside
        for sg in (-1, 1):
            q = random.Random(40 + sg); end = []; z = .6; e = Xe
            for row in range(8): e = Xe + q.uniform(-1.5, .9) - .10 * (z - 3) * (row % 2); end += [(e + q.uniform(-.25, .25), z), (e + q.uniform(-.3, .5), min(z + 1.18, RIM))]; z += 1.2  # every row of plates ripped at another place
            end = [p for p in end if p[1] < RIM - .05] + [(e, RIM)]; rip = [end[0]] + ragged(end, 50 + sg, .22, .4)[1:-1] + [end[-1]]
            low = [(-35, .6)]; gap_ = ((-24.1, -21.9) if sg < 0 else (-19.9, -17.7)); top = [(gap_[1], RIM), (gap_[1], D + .02), (gap_[0], D + .02), (gap_[0], RIM), (-28.2, RIM), (-28.5, D + .02), (-35, D + .02)]; poly = low + rip + top; hs = way[sg] + shot[sg]
            b = MB(); plate(b, side(sg), sg > 0, poly, hs, 1.0, lambda u, w: 'laivap' if w < LOAD else 'laivam', 'laivai', .07, [rip], [(rip, False, .55 * (1 if sg > 0 else -.7), 1.5)] + [(way[sg][0], True, -.42, .95)] + [(p, True, -.16, .5) for p in shot[sg]], (LOAD, D), 60 + sg)
            tp = lambda X: RIM if (X > gap_[1] or X < gap_[0]) and X > -28.3 else D; o = [clear(p, .78) for p in shot[sg]] + [clear(way[sg][0], .84)]; B = []
            for a, e2 in ((-35, -28.3), (-28.3, gap_[0]), (gap_[0], gap_[1]), (gap_[1], -5.9)): B += hullboxes(side(sg), a, e2, 0, lambda X, t=tp((a + e2) / 2): t, o)
            [b.tube([(X, sg * (wide(X, RIM) + .005), RIM + .02) for X in np.linspace(*r, 8)], .055, 'laivah', 6) for r in ((-28.2, gap_[0]), (gap_[1], -7.2))]; b.tube([(X, sg * (wide(X, D) + .02), D - .12) for X in np.linspace(-35, -7.4, 16)], .06, 'laivam', 5, caps=False)  # rubbing strake
            for X in np.arange(-27.2, -6.4, 1.7):
                if not gap_[0] - .2 < X < gap_[1] + .2: b.prism([(0, 0), (0, .95), (-.06, .95), (-.42, 0)], .02, 'laivah', T(X, sg * 6.16, D, rz=0 if sg > 0 else 180))
            [blind(b, side(sg), X, 7.05) for X in (-29.4, -31.9, -34.2) if not (sg < 0 and X < -31)]
            s.put(b, 'hull' + 'pas'[sg + 1], 'fixed', 'steel', B)
        # round stern, down to the keel, with rudder and propeller
        b = MB(); B = []; rows = [.6, 2.1, 3.6, LOAD, 6.2, 7.3, D]; m = 13; rnd = lambda a, Z: (-35 - (9.2 - .33 * (D - Z)) * abs(math.sin(a)) ** (2 / 2.3), 6.2 * math.copysign(abs(math.cos(a)) ** (2 / 2), math.cos(a)), Z); an = [math.pi * k / (2 * m - 2) for k in range(2 * m - 1)]
        for Z, Z2 in zip(rows, rows[1:]):
            for k in range(len(an) - 1):
                p = [rnd(an[k], Z), rnd(an[k + 1], Z), rnd(an[k + 1], Z2), rnd(an[k], Z2)]; L0, L1 = k * .75, (k + 1) * .75; uv = [(L0, Z), (L1, Z), (L1, Z2), (L0, Z2)]; b.add(p, [(0, 1, 2, 3)], [uv], 'laivap' if Z < LOAD else 'laivam', True); r = [(x * .998 + -35 * .002, y * .994, z) for x, y, z in p]; b.add(r, [(3, 2, 1, 0)], [uv[::-1]], 'laivai', True)
        for k in range(0, len(an) - 1, 2): p, q = V(rnd(an[k], D)), V(rnd(an[min(k + 2, len(an) - 1)], D)); M = along(p[:], q[:]); B.append(mbox(M, ((q - p).length / 2, 0, -D / 2), ((q - p).length / 2 + .03, .06, D / 2)))
        [ybox(b, -35.17, -34.85, sg * 6.07, sg * 6.15, .6, D - .1, 'laivai') for sg in (-1, 1)]  # a strap over the seam between side and stern: no light shines through
        ybox(b, -43.9, -42.3, -.09, .09, .2, 4.3, 'laivap'); ybox(b, -43.2, -42.4, -.14, .14, 4.2, 5.4, 'laivap'); [b.box((-42.4, math.cos(a) * .95, 2.3 + math.sin(a) * .95), (.09, .62, 1.5), 'brass', (math.degrees(a) - 90, 0, 24), ch=.03) for a in (.5, 2.0, 3.6, 5.2)]; b.tube([(-43.0, 0, 2.3), (-41, 0, 2.3)], .24, 'rust', 10); s.put(b, 'stern', 'fixed', 'steel', B)
        # ---- decks
        b = MB(); dw = lambda X: wide(X, D); rip = ragged([(Xe - .2, -dw(-6)), (Xe - .9, -3.2), (Xe - .3, -1.4), (Xe - .3, 1.4), (Xe - 1.2, 3.6), (Xe + .1, dw(-6))], 71, .3, .5); outl = [(X, -dw(X)) for X in np.linspace(-43.9, -35, 9)] + rip + [(X, dw(X)) for X in np.linspace(-35, -43.9, 9)]; rc = lambda r: [(r[0], r[2]), (r[1], r[2]), (r[1], r[3]), (r[0], r[3])]; hd = tear(-24.6, 4.4, .55, .5, 72)
        plate(b, lambda x, y: (x, y, D), False, outl, [rc(H1), rc(H2), rc(TR), rc(WELL), hd], 1.15, 'laivah', 'laivai', .09, [rip], [(rip, False, -.45, 1.0), (hd, True, -.2, .5)], (), 73); beams(b, -39, -7.2, D, [H1, H2, TR, WELL]); B = deckboxes(dw, -43.6, -5.9, D, [H1, H2, TR, WELL, clear(hd, .7)])
        coaming(b, B, *H1[:2], H1[3], D); coaming(b, B, *H2[:2], H2[3], D); ribs(b, h, (-1, 1), -39, -7.4, D, {sg: [clear(p, .95) for p in way[sg] + shot[sg]] for sg in (-1, 1)}); s.put(b, 'deck', 'fixed', 'steel', B)
        boards(s, 'hb', *H2[:2], H2[3], D + .72, (0,), 3); boards(s, 'hc', *H1[:2], H1[3], D + .72, (3,), 4)
        # ---- bulkheads: the first is ripped open, the second has a door and a rip below, the third is whole
        b = MB(); B = []; S1 = lambda X: (lambda y, z: (X, y, z)); z0 = h.soil(-14.5, 0) - .9; g1 = tear(2.9, h.soil(-14.5, 3) + 1.0, 1.35, 1.75, 81, 15, .16); W1 = 6.18
        def bulk(X, holes, open_, thz=.05): plate(b, S1(X), False, [(-W1, z0), (W1, z0), (W1, D - .03), (-W1, D - .03)], holes, 1.15, 'laivai', 'laivai', .03, (), [(p, True, .3 * (1 if i % 2 else -1), .8) for i, p in enumerate(holes) if len(p) > 5], (), int(-X)); [B.append(box(X, (a + e) / 2, (za + ta) / 2, thz, (e - a) / 2, (ta - za) / 2)) for a, e, za, _, ta, _ in cutrect(-W1, W1, z0, lambda y: D, open_)]; [strut(b, (X + sg * .07, y, z0), (X + sg * .07, y, D - .1), .02, .14, 'laivai') for y in np.arange(-5.2, 5.3, 1.3) for sg in (1,) if not any(a - .1 < y < e + .1 for a, e, _, _ in open_)]
        bulk(-14.5, [g1], [clear(g1, .84)]); PZ = D - 4.15; z0 = h.soil(-28, 0) - .9; dr = (-3.75, -2.55, PZ + .02, PZ + 2.15); g2 = tear(3.4, h.soil(-28, 3.4) + 1.0, 1.15, 1.6, 84, 13, .17); bulk(-28, [rc(dr), g2], [dr, clear(g2, .84)]); z0 = h.soil(-39.4, 0) - .5; bulk(-39.4, [], []); s.put(b, 'bulk', 'fixed', 'steel', B)
        steeldoor(s, 'ed', T(-28, -3.15, 0, rz=90), 0, 1.2, 2.13, PZ + .02, 96, 1, 1, 'laivai'); b = MB(); kyltti(b, 'engine', (0, -.05, PZ + 2.45), .8, .2, T(-28, -3.15, 0, rz=90)); kyltti(b, 'fire', (0, -.05, PZ + 1.6), .7, .175, T(-28, -1.6, 0, rz=90)); s.put(b, 'esign', 'window', 'steel', [box(-28, -3.1, PZ + 2.4, .02, .4, .1)], ghost=True, inner=True)
        # ---- engine room: platform above the water, stairs from the hold and up into the house
        b = MB(); B = []; px0, px1, py0, py1 = -38.9, -28.05, -5.55, -1.75; ybox(b, px0, px1, py0, py1, PZ - .05, PZ, 'laivah'); B.append(box((px0 + px1) / 2, (py0 + py1) / 2, PZ - .05, (px1 - px0) / 2, (py1 - py0) / 2, .05)); [b.tube([(x, y, PZ - .05), (x, y, PZ - 2.6)], .06, 'laivai', 6) for x in (-38.4, -34.8, -31.4, -28.6) for y in (py0 + .1, py1 - .1)]; [strut(b, (px0, y, PZ - .12), (px1, y, PZ - .12), .06, .14, 'laivai') for y in (py0 + .1, py1 - .1)]; s.put(b, 'plat', 'fixed', 'steel', B)
        rails(s, 'pr', [(px0, py1), (px1, py1)], PZ, 1.0, ((.30, .42),), 1.6); zs = h.soil(-26.3, -3.1); n = 7; stairs(s, 'est', T(-28.05 + n * .26, -3.15, PZ - n * .22, rz=180), 1.2, n * .22, n, .26, (-1, 1)); stairs(s, 'up', T(-29.6, -3.7, PZ, rz=180), .92, D - PZ, 20, .25, (1,)); n = 6; stairs(s, 'dn', T(-34.6, py1 + n * .26, PZ - n * .23, rz=-90), 1.1, n * .23, n, .26, ())
        # main engine
        b = MB(); ex0, ex1, ey, ew = -37.6, -31.2, .75, .85; z = PZ - 2.4; ybox(b, ex0 - .3, ex1 + .3, ey - ew - .15, ey + ew + .15, z, z + 1.2, 'laivae', ch=.03); ybox(b, ex0, ex1, ey - ew, ey + ew, z + 1.2, z + 2.7, 'laivae', ch=.05); ybox(b, ex0 + .1, ex1 - .1, ey - .55, ey + .55, z + 2.7, z + 3.3, 'laivae', ch=.06); B = [box((ex0 + ex1) / 2, ey, z + 1.35, (ex1 - ex0) / 2 + .15, ew + .05, 1.35), box((ex0 + ex1) / 2, ey, z + 3.0, (ex1 - ex0) / 2 - .1, .55, .32)]
        for i in range(6):
            x = ex0 + .6 + i * 1.04; ybox(b, x - .38, x + .38, ey - .42, ey + .42, z + 3.3, z + 3.62, 'iron', ch=.05); b.tube([(x, ey + .3, z + 3.5), (x, ey + .85, z + 3.55), (x, ey + .95, z + 3.1)], .1, 'rust', 8); ybox(b, x - .3, x + .3, ey - ew - .03, ey - ew, z + 1.5, z + 2.4, 'iron', ch=.03); [b.tube([(x + d, ey - .44, z + 3.4), (x + d, ey - .72, z + 3.2), (x + d, ey - .78, z + 2.5)], .02, 'brass', 5) for d in (-.12, .12)]
        b.tube([(ex0 + .3, ey + .95, z + 3.1), (ex1 - .3, ey + .95, z + 3.1)], .2, 'rust', 10); b.tube([(ex0 + .4, ey + .95, z + 3.1), (ex0 + .2, ey + .6, z + 4.6), (ex0 + .2, .3, D - .1)], .2, 'rust', 10); b.lathe([(.1, -.18), (1.05, -.18), (1.05, .18), (.1, .18)], 'iron', 20, M=T(ex1 + .55, ey, z + 1.4, ry=90)); b.tube([(ex0 + .2, ey - ew - .12, z + 2.55), (ex1 - .2, ey - ew - .12, z + 2.55)], .035, 'brass', 6); s.put(b, 'engine', 'fixed', 'steel', B + [box(ex1 + .55, ey, z + 1.4, .18, .95, 1.0)], inner=True)
        b = MB(); M = T(-30.0, py1 - .45, PZ, rz=0); ybox(b, -.75, .75, .1, .3, 0, 1.75, 'laivae', M, ch=.02); [gauge(b, i + j, -.5 + i * .33, .1, 1.5 - j * .36, .14, M) for i in range(4) for j in range(2)]; [(b.lathe([(.12, -.015), (.15, 0), (.12, .015), (.12, -.015)], 'starred' if i % 2 else 'brass', 12, M=M @ T(-.45 + i * .3, -.02, .75, rx=90)), b.tube([(-.45 + i * .3 - .12, -.02, .75), (-.45 + i * .3 + .12, -.02, .75)], .012, 'brass', 4, M=M), b.tube([(-.45 + i * .3, .1, .75), (-.45 + i * .3, -.02, .75)], .014, 'iron', 5, M=M)) for i in range(4)]; s.put(b, 'board', 'fixed', 'steel', [mbox(M, (0, .2, .87), (.75, .1, .87))], inner=True)
        b = MB(); [b.tube([(-38.8, y, z), (-33, y, z + .02), (-28.1, y, z)], r, m, 7) for y, z, r, m in ((5.4, D - .55, .09, 'rust'), (5.1, D - .5, .05, 'laivav'), (-5.7, D - .7, .07, 'rust'), (-5.65, D - 1.0, .04, 'brass'))]; b.tube([(-38.2, 4.6, PZ - 2.6), (-38.2, 4.6, D - .4), (-37.0, 5.4, D - .5)], .1, 'rust', 8); b.tube([(-36.6, 4.4, PZ - 2.4), (-36.6, 4.4, PZ + .7)], .75, 'laivav', 14); s.put(b, 'pipes', 'fixed', 'steel', [box(-36.6, 4.4, PZ - .9, .62, .62, 1.6)], inner=True)
        # ---- mast house with the ladder from the hold
        b = MB(); B = []; mx0, mx1, my, mz = -17.5, -13.9, 1.95, 2.3; M = swall(b, B, (mx0, -my), (mx1, -my), D, D + mz, [(2.35, 3.3, D + .1, D + 2.1)]); M2 = swall(b, B, (mx1, my), (mx0, my), D, D + mz, [(.3, 1.25, D + .1, D + 2.1)]); swall(b, B, (mx1, -my), (mx1, my), D, D + mz); swall(b, B, (mx0, my), (mx0, -my), D, D + mz, [(2.2, 2.62, D + 1.3, D + 1.72)]); M3 = T(mx0, my, 0, rz=-90); port(s, b, 'mhg', M3, 2.41, D + 1.51)
        face(b, [(mx0 - .12, -my - .12, D + mz + .05), (mx1 + .12, -my - .12, D + mz + .05), (mx1 + .12, my + .12, D + mz + .05), (mx0 - .12, my + .12, D + mz + .05)], 'laivah', (0, 0, 1)); face(b, [(mx0 - .12, -my - .12, D + mz), (mx1 + .12, -my - .12, D + mz), (mx1 + .12, my + .12, D + mz), (mx0 - .12, my + .12, D + mz)], 'laivav', (0, 0, -1)); [ybox(b, *q, D + mz, D + mz + .05, 'laivav') for q in ((mx0 - .13, mx1 + .13, -my - .13, -my - .1), (mx0 - .13, mx1 + .13, my + .1, my + .13), (mx0 - .13, mx0 - .1, -my - .1, my + .1), (mx1 + .1, mx1 + .13, -my - .1, my + .1))]; B.append(box((mx0 + mx1) / 2, 0, D + mz + .02, (mx1 - mx0) / 2 + .12, my + .12, .04)); s.put(b, 'mh', 'fixed', 'steel', B)
        steeldoor(s, 'md', M, 2.825, .95, 2.0, D + .1, 171, -1, -1); steeldoor(s, 'me', M2, .775, .95, 2.0, D + .1, 168, 1, -1); rails(s, 'mr', [(TR[1], TR[2]), (TR[0], TR[2])], D, .95); b = MB(); ropecoil(b, -14.6, -.9, D); [b.tube([(mx0 + .05, y, D + 1.5), (mx0 + .18, y, D + 1.45), (mx0 + .2, y, D + 1.55)], .012, 'iron', 4) for y in (-1.2, -.8)]; ropecoil(b, mx0 + .25, -1.2, D + 1.0, .16); s.put(b, 'mrope', 'panel', 'cloth', [box(-14.6, -.9, D + .1, .3, .3, .1)], inner=True, hp=20)
        mast(s, 'mast', -15.4, 0, D + mz + .05, 25.4, .3, D + 7.4, ((-14.6, 1.1, D + mz + .3, -9.0, 4.7, D + 7.8), (-16.4, -1.1, D + mz + .3, -25.6, -4.2, D + 8.6))); b = MB()
        for p, q, g in (((-15.4, 0, 24.6), (-28.6, 0, 16.6), .5), ((-15.4, 0, 23.2), (-24.6, 6.1, D + 1.0), .15), ((-15.4, 0, 23.2), (-24.8, -6.1, D + 1.0), .15), ((-15.4, 0, 23.2), (-9.0, 6.1, D + 1.0), .15), ((-15.4, 0, 23.2), (-9.6, -6.1, D + 1.0), .15), ((-15.4, 0, 19), (-9.0, 4.7, D + 7.8), .1), ((-15.4, 0, 19.4), (-25.6, -4.2, D + 8.6), .1), ((-9.0, 4.7, D + 7.8), (-9.0, 4.72, D + 3.2), 0)): wire(b, p, q, g)
        b.lathe([(0, 0), (.09, .05), (.1, .16), (.04, .24), (0, .25)], 'iron', 10, M=T(-9.0, 4.72, D + 2.96)); s.put(b, 'wires', 'fixed', 'steel', [box(-15.4, 0, 24, .1, .1, .5)], ghost=True)
        winch(s, 'wa', -17.9 - .5, 0, D, 90) if False else None; winch(s, 'wb', -13.45, 3.6, D, 12); winch(s, 'wc', -17.0, -3.4, D, 90); cowl(s, 'ca', -27.2, 3.6, D, 1.9, 20); cowl(s, 'cb', -27.2, -3.7, D, 1.9, -30); cowl(s, 'cc', -7.6, -4.9, D, 1.6, 160); bitts(s, 'ba', -10.4, 5.3, D); bitts(s, 'bb', -26.2, -5.3, D); bitts(s, 'bc', -41.5, 2.6, D, 60); bitts(s, 'bd', -41.5, -2.6, D, -60)
        # ---- the house: mess, galley and stairs
        X0, X1, Y1, Z1 = -39.4, -28.6, 4.3, D + 2.55; b = MB(); B = []; top_ = Z1 - .06; pz = D + 1.45; pw = lambda c: (c - .21, c + .21, pz - .21, pz + .21); boom = tear(2.6 + Y1, D + 1.2, .86, 1.2, 91, 13, .17)
        M = swall(b, B, (X0, -Y1), (X1, -Y1), D, top_, [(1.2, 2.25, D + .1, D + 2.1), pw(4.0), pw(6.0), pw(8.2)]); [port(s, b, f'pa{i}', M, x, pz, glass=g) for i, (x, g) in enumerate(((4.0, 1), (6.0, 0), (8.2, 1)))]; steeldoor(s, 'da', M, 1.725, 1.05, 2.0, D + .1, 170, -1, -1)
        M = swall(b, B, (X1, Y1), (X0, Y1), D, top_, [(1.9, 2.95, D + .1, D + 2.1), pw(4.4), pw(6.3), pw(8.6)]); [port(s, b, f'pb{i}', M, x, pz, glass=g) for i, (x, g) in enumerate(((4.4, 0), (6.3, 1), (8.6, 0)))]; steeldoor(s, 'db', M, 2.425, 1.05, 2.0, D + .1, 168, -1, -1)
        plate(b, lambda y, z: (X1, y - Y1, z), False, [(0, D), (2 * Y1, D), (2 * Y1, top_), (0, top_)], [boom] + [[(c - .21, pz - .21), (c + .21, pz - .21), (c + .21, pz + .21), (c - .21, pz + .21)] for c in (1.5, 3.6)], .95, 'laivav', 'laivav', .04, (), [(boom, True, -.35, .8)], (), 92); M = T(X1 - .02, -Y1, 0, rz=90); [port(s, b, f'pc{i}', M, x, pz, .04) for i, x in enumerate((1.5, 3.6))]; [B.append(box(X1 - .02, (a + e) / 2 - Y1, (za + ta) / 2, .04, (e - a) / 2, (ta - za) / 2)) for a, e, za, _, ta, _ in cutrect(0, 2 * Y1, D, lambda y: top_, [clear(boom, .84), pw(1.5), pw(3.6)])]
        M = swall(b, B, (X0, Y1), (X0, -Y1), D, top_, [(.7, 1.75, D + .1, D + 2.1), pw(6.4)]); port(s, b, 'pd', M, 6.4, pz); steeldoor(s, 'dc', M, 1.225, 1.05, 2.0, D + .1, 172, 1, -1)
        cx0, cx1, cy = -39.0, -35.7, 1.3; swall(b, B, (cx0, -cy), (cx1, -cy), D, top_, top=False); swall(b, B, (cx1, cy), (cx0, cy), D, top_, top=False); swall(b, B, (cx1, -cy), (cx1, cy), D, top_, top=False); swall(b, B, (cx0, cy), (cx0, -cy), D, top_, top=False); M = swall(b, B, (cx1, -1.0), (X1 - .05, -1.0), D, top_, [(5.6, 6.65, D + .06, D + 2.1)], top=False); steeldoor(s, 'de', M, 6.125, 1.05, 2.04, D + .06, 170, -1, 1); s.put(b, 'house', 'fixed', 'steel', B)
        rails(s, 'wr', [(WELL[1] + .02, WELL[2] + .1), (WELL[1] + .02, WELL[3]), (WELL[0], WELL[3])], D, .95, (), 1.4); stairs(s, 'st', T(-33.6, -1.5, D), .9, Z1 - D, 12, .25, (-1,))
        # inside the mess and the galley
        b = MB(); steel_table = lambda M: (ybox(b, -.95, .95, -.36, .36, .72, .76, 'planks', M), [b.tube([(sx * .8, sy * .28, 0), (sx * .8, sy * .28, .72)], .022, 'laivav', 5, M=M) for sx in (-1, 1) for sy in (-1, 1)])
        for i, (x, y, rz) in enumerate(((-31.6, 2.6, 0), (-33.9, .9, 0))): b = MB(); M = T(x, y, D, rz=rz); steel_table(M); [b.lathe([(0, 0), (.06, 0), (.085, .06), (.078, .06), (.05, .012), (0, .012)], 'tinwhite', 10, M=M @ T(*p, .76)) for p in ((-.4, .1), (.3, -.12), (.62, .15))][:2 + i]; s.put(b, f'tb{i}', 'panel', 'wood', [mbox(M, (0, 0, .38), (.95, .36, .38))], inner=True, hp=26); [bench(s, f'tn{i}{k}', x, y + sg * .62, D, 1.7, 0, 'planks') for k, sg in enumerate((-1, 1)) if (i, sg) != (1, -1)]
        b = MB(); M = T(-38.7, 3.05, D, rz=90) @ T(0, 0, 0); M = T(-37.4, 3.95, D); ybox(b, -.8, .8, -.35, .3, 0, .86, 'iron', M, ch=.02); ybox(b, -.84, .84, -.38, .33, .86, .9, 'iron', M); [ybox(b, x - .28, x + .28, -.37, -.35, .2, .68, 'laivah', M) for x in (-.4, .4)]; b.tube([(.5, .15, .9), (.5, .15, 2.45)], .08, 'rust', 8, M=M); b.lathe([(0, 0), (.24, 0), (.24, .3), (.22, .3), (.22, .02), (0, .02)], 'tin', 14, M=M @ T(-.35, -.05, .9)); b.lathe([(0, 0), (.14, .0), (.15, .14), (.13, .14), (.13, .01), (0, .01)], 'tin', 12, M=M @ T(.15, -.1, .9)); kyltti(b, 'galley', (0, .28, 1.75), .7, .175, M); s.put(b, 'galley', 'fixed', 'steel', [mbox(M, (0, -.03, .45), (.82, .34, .45))], inner=True)
        shelf(s, 'sh', -33.6, 4.08, D, 1.2, 1.9, 0)
        b = MB(); M = T(-29.4, Y1 - .04, 0); kyltti(b, 'mess', (0, 0, D + 1.95), .8, .2, M) ; kyltti(b, 'cal', (-2.35, 0, D + 1.45), .33, .44, M) if False else None; kyltti(b, 'cal', (-3.3, 0, D + 1.5), .33, .44, M); M = T(cx1 + .035, 0, 0, rz=-90 + 180); kyltti(b, 'photo', (.6, 0, D + 1.55), .3, .24, M); kyltti(b, 'plan', (-.35, 0, D + 1.55), .8, .32, M); s.put(b, 'pics', 'window', 'cloth', [box(-32.7, Y1 - .05, D + 1.5, .17, .01, .22)], ghost=True, inner=True, hp=6)
        # ---- bridge deck
        b = MB(); B = []; bw = lambda X: 6.25 if X > -31.7 else 4.6; SW = (-33.65, -30.6, -1.98, -1.02); outl = [(X0 - .1, -4.6), (-31.7, -4.6), (-31.7, -6.25), (-28.2, -6.25), (-28.2, 6.25), (-31.7, 6.25), (-31.7, 4.6), (X0 - .1, 4.6)]; hb = tear(-36.6, -3.2, .5, .45, 95); plate(b, lambda x, y: (x, y, Z1), False, outl, [rc(SW), hb], 1.1, 'kansi', 'laivav', .06, (), [(hb, True, -.12, .4)], (), 94); B += deckboxes(bw, X0 - .1, -31.7, Z1, [SW]) + deckboxes(bw, -31.7, -28.2, Z1, [SW])
        for p, q in zip(outl, outl[1:] + outl[:1]): strut(b, (*p, Z1 - .05), (*q, Z1 - .05), .03, .13, 'laivav')
        [b.tube([(x, sg * 6.05, D), (x, sg * 6.05, Z1 - .06)], .05, 'laivav', 7) for sg in (-1, 1) for x in (-31.4, -28.5)]; B += [box(x, sg * 6.05, (D + Z1) / 2, .05, .05, (Z1 - D) / 2) for sg in (-1, 1) for x in (-31.4, -28.5)]; s.put(b, 'bdeck', 'fixed', 'steel', B)
        W = 1.02; b = MB(); B = []; swall(b, B, (-28.25, -6.2), (-28.25, 6.2), Z1, Z1 + W, [(8.9, 10.1, Z1 + .3, Z1 + W + .1)], th=.04); [swall(b, B, (-31.65, sg * 6.2), (-28.25, sg * 6.2), Z1, Z1 + W, th=.04) if sg < 0 else swall(b, B, (-28.25, 6.2), (-31.65, 6.2), Z1, Z1 + W, th=.04) for sg in (-1, 1)]; [b.tube([(-31.65, sg * 6.2, Z1 + W + .02), (-28.25, sg * 6.2, Z1 + W + .02), (-28.25, sg * (3.95 if sg > 0 else 0), Z1 + W + .02)], .035, 'wood', 6) for sg in (-1, 1)]; s.put(b, 'wing', 'fixed', 'steel', B)
        rails(s, 'br', [(-31.7, 4.55), (X0 - .05, 4.55), (X0 - .05, -4.55), (-31.7, -4.55)], Z1, 1.0, ((.14, .30), (.78, .84)), 1.5, bent=.5); [rails(s, 'bx' + 'as'[sg > 0], [(-31.65, sg * 6.15), (-31.65, sg * 4.55)], Z1, 1.0, (), 1.6) for sg in (-1, 1)]
        # wheelhouse
        w0, w1, wy, Z2 = -34.6, -28.9, 2.9, Z1 + 2.42; b = MB(); B = []; t2 = Z2 - .06; wz0, wz1 = Z1 + 1.0, Z1 + 1.95; fr = [(.22 + i * 1.12, 1.16 + i * 1.12, wz0, wz1) for i in range(5)]
        M = swall(b, B, (w1, -wy), (w1, wy), Z1, t2, fr); glasspanes(s, 'wf', M, 0, [(a, e, k, t) for i, (a, e, k, t) in enumerate(fr) if i in (0, 3)]); [[ybox(b, x - .03, x + .03, -.05, .05, wz0, wz1, 'wood', M) for x in (a, e)] for a, e, _, _ in fr]; [ybox(b, .2, 5.7, -.06, .06, z - .03, z + .03, 'wood', M) for z in (wz0, wz1)]
        M = swall(b, B, (w0, -wy), (w1, -wy), Z1, t2, [(4.35, 5.4, Z1 + .08, Z1 + 2.05), (2.1, 3.1, wz0, wz1)]); steeldoor(s, 'wd', M, 4.875, 1.05, 1.97, Z1 + .08, 171, -1, -1, 'laivat'); M = swall(b, B, (w1, wy), (w0, wy), Z1, t2, [(.3, 1.35, Z1 + .08, Z1 + 2.05), (2.6, 3.6, wz0, wz1)]); steeldoor(s, 'we', M, .825, 1.05, 1.97, Z1 + .08, 169, 1, -1, 'laivat'); glasspanes(s, 'wg', M, 0, [(2.6, 3.6, wz0, wz1)])
        M = swall(b, B, (w0, wy), (w0, -wy), Z1, t2, [(.7, 1.75, Z1 + .08, Z1 + 2.05), pw2 := (3.6, 4.02, Z1 + 1.24, Z1 + 1.66)]); port(s, b, 'wp', M, 3.81, Z1 + 1.45, glass=1); steeldoor(s, 'wh', M, 1.225, 1.05, 1.97, Z1 + .08, 172, 1, -1, 'laivat'); swall(b, B, (-32.35, wy - .03), (-32.35, .85), Z1, t2, top=False, out='wood', inn='wood'); s.put(b, 'whouse', 'fixed', 'steel', B)
        rails(s, 'sr', [(SW[0], SW[3] - .02), (SW[1], SW[3] - .02)], Z1, .95, (), 1.4); rails(s, 'ss', [(SW[0], SW[2] - .04), (SW[0], SW[3] - .02)], Z1, .95, (), 1.4)
        b = MB(); M = T(-30.35, .35, Z1); b.lathe([(.16, 0), (.16, .06), (.1, .12), (.09, .95), (.13, 1.0), (.0, 1.0)], 'wood', 12, M=M); W_ = M @ T(-.2, 0, .98, ry=90); b.lathe([(.42, -.025), (.47, 0), (.42, .025), (.38, 0), (.42, -.025)], 'darkwood', 20, M=W_); [b.tube([(0, 0, 0), (math.cos(a) * .6, math.sin(a) * .6, 0)], .018, 'darkwood', 5, M=W_) for a in np.arange(8) * math.pi / 4]; b.lathe([(0, -.05), (.09, -.04), (.09, .04), (0, .05)], 'brass', 10, M=W_); b.tube([(-.2, 0, .98), (0, 0, .98)], .035, 'brass', 7, M=M); s.put(b, 'helm', 'fixed', 'wood', [mbox(M, (-.05, 0, .6), (.16, .16, .6))], inner=True)
        b = MB(); M = T(-29.7, .35, Z1); b.lathe([(.24, 0), (.24, .06), (.17, .1), (.17, .85), (.22, .9), (.22, 1.0), (.14, 1.08), (0, 1.1)], 'wood', 12, M=M); [b.sphere((0, sy * .3, .85), .1, 'laivap', 8, 6, M) for sy in (-1, 1)]; kyltti(b, 'rose', (0, 0, 0), .36, .36, M @ T(0, 0, 1.112, rx=-90)); s.put(b, 'compass', 'fixed', 'wood', [mbox(M, (0, 0, .55), (.2, .2, .55))], inner=True)
        b = MB(); M = T(-29.6, -.85, Z1); b.lathe([(.15, 0), (.13, .05), (.06, .1), (.055, .85), (.1, .9)], 'brass', 10, M=M); b.lathe([(0, -.09), (.2, -.09), (.22, -.07), (.22, .07), (.2, .09), (0, .09)], 'brass', 16, M=M @ T(0, 0, 1.08, ry=90)); kyltti(b, 'tele', (0, 0, 0), .33, .33, M @ T(-.094, 0, 1.08, rz=-90)); b.tube([(-.03, .23, 1.08), (-.03, .26, 1.3), (-.03, .26, 1.36)], [.012, .012, .03], 'darkwood', 6, M=M); s.put(b, 'telegraph', 'fixed', 'steel', [mbox(M, (0, 0, .6), (.12, .2, .6))], inner=True)
        b = MB(); M = T(-33.45, 2.2, Z1); ybox(b, -.98, .98, -.6, .6, .84, .9, 'darkwood', M, ch=.01); ybox(b, -.92, .92, -.5, .55, 0, .84, 'wood', M); [ybox(b, -.86, .86, -.52, -.5, .12 + i * .24, .32 + i * .24, 'darkwood', M, ch=.006) for i in range(3)]; [b.sphere((x, -.53, .22 + i * .24), .018, 'brass', 6, 4, M) for x in (-.4, .4) for i in range(3)]; kyltti(b, 'chart', (0, 0, 0), 1.28, .96, M @ T(-.12, -.03, .906, rx=-90, rz=0)); b.tube([(.62, -.3, .92), (.8, .15, .92)], .014, 'brass', 5, M=M); s.put(b, 'charts', 'panel', 'wood', [mbox(M, (0, 0, .45), (.98, .58, .45))], inner=True, hp=60)
        b = MB(); M = T(-34.53, -1.75, Z1, rz=-90 + 180); ybox(b, -.55, .55, .0, -.45, .74, .78, 'wood', M); [ybox(b, x - .02, x + .02, -.43, 0, 0, .74, 'wood', M) for x in (-.53, .53)]; ybox(b, -.42, .3, -.36, -.04, .78, 1.3, 'iron', M, ch=.015); [gauge(b, i, -.27 + i * .22, -.36, 1.15, .075, M) for i in range(3)]; [b.lathe([(0, 0), (.035, 0), (.03, .03), (0, .03)], 'dark', 8, M=M @ T(-.3 + i * .16, -.36, .92, rx=90)) for i in range(4)]; kyltti(b, 'radio', (0, -.01, 1.85), .7, .175, M); s.put(b, 'radio', 'panel', 'steel', [mbox(M, (0, -.22, .62), (.55, .2, .62))], inner=True, hp=40)
        b = MB(); M = T(-32.32, 1.9, 0, rz=90); kyltti(b, 'line', (0, 0, Z1 + 1.55), .9, .45, M @ T(0, -.01, 0)); s.put(b, 'flag', 'window', 'cloth', [box(-32.3, 1.9, Z1 + 1.55, .01, .45, .22)], ghost=True, inner=True, hp=6)
        # roof of the wheelhouse: the highest place one can stand
        b = MB(); B = []; r0, r1, ry = w0 - .3, w1 + .3, wy + .25; face(b, [(r0, -ry, Z2), (r1, -ry, Z2), (r1, ry, Z2), (r0, ry, Z2)], 'kansi', (0, 0, 1)); face(b, [(r0, -ry, Z2 - .06), (r1, -ry, Z2 - .06), (r1, ry, Z2 - .06), (r0, ry, Z2 - .06)], 'laivav', (0, 0, -1)); B.append(box((r0 + r1) / 2, 0, Z2 - .04, (r1 - r0) / 2, ry, .04)); wt = Z2 + .98
        swall(b, B, (r1, -ry), (r1, ry), Z2 - .06, wt, th=.04); swall(b, B, (r0, -ry), (r1, -ry), Z2 - .06, wt, th=.04); swall(b, B, (r1, ry), (r0, ry), Z2 - .06, wt, [(3.6, 4.5, Z2 + .35, wt + .1)], th=.04); swall(b, B, (r0, ry), (r0, -ry), Z2 - .06, wt, [(3.55, 4.75, Z2, wt + .1)], th=.04); b.tube([(r1, -ry, wt + .02), (r1, ry, wt + .02)], .035, 'wood', 6)
        b.lathe([(.2, 0), (.2, .05), (.12, .1), (.11, .85), (.17, .95), (.12, 1.1), (0, 1.12)], 'brass', 12, M=T(-31.4, 0, Z2)); B.append(box(-31.4, 0, Z2 + .55, .15, .15, .55)); M = T(-29.4, 1.9, Z2, rz=35); b.tube([(0, 0, 0), (0, 0, .95)], .05, 'laivav', 7, M=M); b.tube([(-.2, 0, 1.15), (.24, 0, 1.28)], .26, 'laivav', 14, M=M); b.tube([(.24, 0, 1.28), (.25, 0, 1.284)], .235, 'brass', 14, M=M); B.append(mbox(M, (0, 0, .7), (.2, .2, .7))); s.put(b, 'top', 'fixed', 'steel', B)
        # ---- funnel, boats, ventilators
        b = MB(); fx, fz, fh = -37.3, Z1, 8.3; n = 22; El = lambda t, a, k=1: (fx - .07 * t * fh + math.cos(a) * 1.5 * k, math.sin(a) * 1.08 * k, fz + t * fh); hs = [tear(1.1, .44, .32, .052, 97, 11, .2), tear(4.3, .63, .5, .07, 98, 13, .2), tear(2.8, .27, .2, .03, 99, 9)]
        band = lambda u, w: 'laivab' if .70 < w < .86 else 'laivav' if .67 < w < .89 else 'laivaf'; plate(b, lambda u, w: El(w, u / 1.3), False, [(0, 0), (8.168, 0), (8.168, 1), (0, 1)], hs, .55, band, 'dark', .03, (), [(p, True, -.12 if i else .1, .3) for i, p in enumerate(hs)], (.67, .70, .86, .89), 96) if False else None
        rings = [0, .13, .27, .42, .55, .67, .70, .86, .89, 1.0]; hole_ = {(2, 5), (2, 6), (3, 5), (6, 14), (6, 15), (5, 14)}
        for i, (t, t2_) in enumerate(zip(rings, rings[1:])):
            for k in range(n):
                if (i, k) in hole_: continue
                a, c = k * 6.28318 / n, (k + 1) * 6.28318 / n; m = band(0, (t + t2_) / 2); p = [El(t, a), El(t, c), El(t2_, c), El(t2_, a)]; uv = [(a * 1.3, t * fh), (c * 1.3, t * fh), (c * 1.3, t2_ * fh), (a * 1.3, t2_ * fh)]; b.add(p, [(0, 1, 2, 3)], [uv], m, True); q = [El(t, a, .97), El(t, c, .97), El(t2_, c, .97), El(t2_, a, .97)]; b.add(q, [(3, 2, 1, 0)], [uv[::-1]], 'dark', True)
        for (i, k) in hole_:  # ragged corners in the shot holes
            q_ = random.Random(i * 50 + k); a, c, t, t2_ = k * 6.28318 / n, (k + 1) * 6.28318 / n, rings[i], rings[i + 1]
            for P3 in (((a, t), (c, t), (a + (c - a) * q_.uniform(.2, .8), t + (t2_ - t) * q_.uniform(.2, .5))), ((c, t2_), (a, t2_), (a + (c - a) * q_.uniform(.2, .8), t2_ - (t2_ - t) * q_.uniform(.2, .5)))):
                if ((i - 1, k) if P3[0][1] == t else (i + 1, k)) in hole_: continue
                v = [El(w, u, 1 - .1 * (j == 2)) for j, (u, w) in enumerate(P3)]; b.add(v, [(0, 1, 2)], [[(u * 1.3, w * fh) for u, w in P3]], band(0, (t + t2_) / 2), False); b.add(v, [(2, 1, 0)], [[(0, 0), (.1, 0), (.1, .1)]], 'rust', False)
        L_ = [El(1.0, a) for a in np.linspace(0, 6.28318, n + 1)]; b.tube(L_, .06, 'laivaf', 6, caps=False); L_ = [El(.02, a, 1.02) for a in np.linspace(0, 6.28318, n + 1)]; b.tube(L_, .06, 'laivav', 6, caps=False); b.tube([El(0, 0, 1.12), El(.97, 0, 1.1), El(1.0, 0, 1.0)], .06, 'brass', 7); b.lathe([(0, 0), (.09, 0), (.09, .3), (.05, .36), (0, .36)], 'brass', 10, M=T(*El(.8, 0, 1.12)))
        s.put(b, 'funnel', 'fixed', 'steel', [mbox(T(fx, 0, fz) @ T(ry=-4), (0, 0, fh * t), (1.32, .85, fh / 8)) for t in (.125, .375, .625, .875)]); b = MB(); [wire(b, El(.93, a, 1.0), (x, y, Z1), .1) for a, x, y in ((.7, -33.2, 4.4), (-.7, -33.2, -4.4), (2.4, -39.3, 4.4), (-2.4, -39.3, -4.4))]; s.put(b, 'stay', 'fixed', 'steel', [box(fx, 0, Z1 + 1, .1, .1, .1)], ghost=True)
        cowl(s, 'cd', -35.0, 3.0, Z1, 1.6, 0, .34); cowl(s, 'ce', -39.0, -2.9, Z1, 1.6, 200, .3) if False else None
        def davit(b, x, y, sg, out=1.0): b.tube([(x, y, Z1 - .02), (x, y, Z1 + 1.3), (x, y + sg * .25, Z1 + 1.95), (x, y + sg * .75 * out, Z1 + 2.2), (x, y + sg * 1.25 * out, Z1 + 2.1)], [.09, .09, .08, .06, .05], 'laivav', 8)
        b = MB(); [davit(b, x, sg * 4.4, sg, 1.28) for x in (-38.6, -34.4) for sg in (-1, 1)]; s.put(b, 'davits', 'fixed', 'steel', [box(x, sg * 4.4, Z1 + .8, .08, .08, .8) for x in (-38.6, -34.4) for sg in (-1, 1)])
        from village import hull; b = MB(); M = T(-36.7, 5.95, Z1 - 1.5, rx=14, ry=-24, rz=2); hull(b, 5.6, 1.7, .85, 'laivat', 'wood', M); [b.box((x, 0, .6), (.24, 1.3, .035), 'planks', M=M, grain=1) for x in (-1.6, -.2, 1.3)]; b.tube([(-2.7, 0, .85), (-2.0, -.75, .86), (0, -.86, .86), (2.0, -.75, .86), (2.7, 0, .85)], .035, 'wood', 5, M=M); b.tube([(-2.7, 0, .85), (-2.0, .75, .86), (0, .86, .86), (2.0, .75, .86), (2.7, 0, .85)], .035, 'wood', 5, M=M); kyltti(b, 'boat', (.9, -.84, .55), .7, .175, M); wire(b, (-38.6, 6.0, Z1 + 2.1), (M @ V((-2.3, 0, .85)))[:], 0, .015); wire(b, (-34.4, 6.0, Z1 + 2.1), (M @ V((2.3, 0, .85)))[:], 0, .015); s.put(b, 'boat', 'panel', 'wood', [mbox(M, (0, 0, .4), (2.2, .62, .35))], hp=60)
        # stern deck
        rails(s, 'ar', [(X, -wide(X, D) + .12) for X in (-35, -38, -40.5, -42.4, -43.5, -44.0)] + [(X, wide(X, D) - .12) for X in (-44.0, -43.5, -42.4, -40.5, -38, -35)], D, 1.0, ((.40, .47), (.70, .76)), 1.6, bent=.4); [rails(s, 'as' + 'as'[sg > 0], [(-35, sg * 6.08), (-28.6, sg * 6.08)], D, 1.0, ((.35, .55),) if sg > 0 else (), 1.6, bent=.3) for sg in (-1, 1)]; b = MB(); b.lathe([(.4, 0), (.4, .08), (.22, .16), (.2, .6), (.32, .78), (.32, .86), (0, .9)], 'rust', 14, M=T(-41.4, 0, D)); b.tube([(-43.6, 0, D), (-44.6, 0, D + 3.4)], .035, 'wood', 6); s.put(b, 'capstan', 'fixed', 'steel', [box(-41.4, 0, D + .45, .3, .3, .45)])
        b = MB(); fl = lambda i, j: (-44.45 - .17 * i + .02 * j, .10 * math.sin(i * 1.1 + j * .5) * min(1, i / 2), D + 2.3 + j * .24 - .05 * i - .012 * i * i)
        for i in range(8):
            for j in range(4):
                if (i, j) in ((7, 0), (7, 2), (6, 0)): continue
                for sg in (0, 1): g = [fl(i, j), fl(i + 1, j), fl(i + 1, j + 1), fl(i, j + 1)]; w = [((4 + 248 * (i + a) / 8) / 1024, 1 - (1020 - 120 * (j + c) / 4) / 1024) for a, c in ((0, 0), (1, 0), (1, 1), (0, 1))]; b.add(g[::-1] if sg else g, [(0, 1, 2, 3)], [w[::-1] if sg else w], 'kyltit', True)
        s.put(b, 'ensign', 'window', 'cloth', [box(-44.6, 0, D + 2.4, .5, .02, .5)], ghost=True, hp=6)
        # name and home port, draught marks
        b = MB(); [words(b, '夕日丸', lambda u, w, sg=sg: (-41.9 + 0 * u, 0, 0), .1) for sg in ()]; st = lambda u, w: (lambda a: (lambda p, q: (p[0] + (q[0] - p[0]) * .015, p[1] * 1.012, p[2]))(rnd(a, w), (-90, 0, 0)))(math.pi / 2 - u / 6.0); words(b, '丸日夕', lambda u, w: st(u - 1.55, 7.0 + w), .95); words(b, '戸神', lambda u, w: st(u - .62, 6.2 + w), .55); s.put(b, 'name', 'fixed', 'steel', [box(-43, 0, 7, .1, .1, .1)], ghost=True)
        # ---- cargo in the holds
        sacks(s, 'sa', -10.9, -3.1, h.soil(-10.9, -3.1) - .05, 4, 2, 4, 14, 5); sacks(s, 'sb', -12.2, 1.9, h.soil(-12.2, 1.9) - .05, 3, 2, 3, 80, 6); z = h.soil(-22.4, 0) - .06; crates(s, 'cr', [(-22.9, -.7, z, 6, 0, 1.25), (-21.5, -.5, z, -9, 2, 1.25), (-22.7, .5, z, 3, 1, 1.25), (-22.2, -.1, z + .875, 20, 0, 1.25), (-25.2, -3.9, h.soil(-25.2, -3.9) - .05, 30, 1, 1.0), (-17.6, 5.0, h.soil(-17.6, 5.0) - .05, -20, 2, 1.0)]); sacks(s, 'sc', -20.6, 1.4, h.soil(-20.6, 1.4) - .06, 4, 2, 4, 95, 7); drums(s, 'dr', [(-16.4, -4.6, h.soil(-16.4, -4.6) - .04, 0, 0, 'drum'), (-15.7, -4.4, h.soil(-15.7, -4.4) - .04, 0, 40, 'fuel'), (-16.2, -3.8, h.soil(-16.2, -3.8) - .04, 1, 70, 'rust'), (-26.6, 1.4, h.soil(-26.6, 1.4) - .08, 1, 20, 'drum'), (-8.0, 4.5, h.soil(-8, 4.5) - .04, 0, 0, 'rust')])
        nw = lambda sg, X: (lambda u, Z, o: (X + u, sg * (wide(X + u, min(Z, D)) + .07 + o + (.02 if Z > D - .2 else 0)), Z)); net(s, 'np', nw(1, -18.8), 1, h.soil(-18.8, 6.2) + .1, D - .02)
    # ---- hanging straight down, whatever the ship does
    p = h.at(-23.0, -6.24, D); g = bar(p.x + h.O); net(s, 'ns', lambda u, z, o: (p.x - u, p.y - .06 - o + 0 * z, z), -1, g + .1, p.z - .02); l = h.at(-15.95, 1.3, D); g = bar(l.x + h.O); ladder(s, 'h', l.x + .02, l.y, g + .05, l.z - .02, -1, 0, .46); zt = D + 2.55 + 2.42; l = h.at(-34.9 - .12, -1.2 - .0, zt); f = h.at(-35.1, -1.25, D + 2.55); ladder(s, 't', l.x, l.y, f.z + .04, l.z - .02, -1, 0, .46, 'laivav', .1)
    # ---- the deck that folded down when she broke: a ramp from the sand up to the deck
    b = MB(); B = []; P0, Pm = h.at(-6.1, 0, D), None; n = 8; top_ = [(h.at(-6.1, y, D)) for y in (-1.35, 1.35)]; low = [V((27.2, y, bar(2.2) + .02)) for y in (-1.25, 1.3)]; R_ = []
    for i in range(n + 1):
        t = i / n; k = t * t * (3 - 2 * t) * .3 + t * .7; R_.append([top_[j] * (1 - t) + low[j] * t + V((0, .05 * math.sin(i * 2.1 + j * 3), 0)) for j in (0, 1)]); [setattr(v, 'z', top_[j].z + (low[j].z - top_[j].z) * k + .05 * math.sin(i * 1.9 + j)) for j, v in enumerate(R_[-1])]
    for i in range(n):
        a, c = R_[i], R_[i + 1]; face(b, [a[0][:], c[0][:], c[1][:], a[1][:]], 'laivah', (0, 0, 1), .8); dn = V((0, 0, -.05)); face(b, [(v + dn)[:] for v in (a[0], c[0], c[1], a[1])], 'laivai', (0, 0, -1), .8); [face(b, [v[:] for v in (a[j], c[j], c[j] + dn, a[j] + dn)], 'rust', (0, -1 if j == 0 else 1, 0), 9) for j in (0, 1)]; x = (c[0] + c[1]) / 2 - (a[0] + a[1]) / 2; m = (a[0] + a[1] + c[0] + c[1]) / 4; y = (a[1] - a[0]).normalized(); x.normalize(); z = x.cross(y).normalized(); M = Matrix(((x.x, y.x, z.x, m.x), (x.y, y.y, z.y, m.y), (x.z, y.z, z.z, m.z), (0, 0, 0, 1))); B.append(mbox(M, (0, 0, -.06), (((c[0] - a[0]).length) / 2 + .02, 1.3, .06)))
        [b.box(((k - .5) * .5, 0, .025), (.07, 2.3, .05), 'oldcut', M=M, grain=1) for k in (0, 1)]; i < 6 and b.box((0, 0, -.16), (.1, 2.5, .2), 'laivai', M=M)
    s.put(b, 'ramp', 'fixed', 'steel', B); return s
# ------------------------------------------------------------------ the bow half
def laiva_b():
    """Bow half: a hold, the store under the raised foredeck, a gun, anchors, mast."""
    h = B_; s = town('laiva_b'); s.ground = False; s.sky = light(h); Xe = 5.5; side = lambda sg: (lambda X, Z: (X, sg * wide(X, Z), Z)); F = D + 2.35; FX = 13.9; RIM = D + 1.05; FR = F + .95
    way = {-1: [hole_at(h, 9.3, -1, seed=13)], 1: [hole_at(h, 11.4, 1, seed=18)]}; shot = {-1: [tear(13.0, 7.2, .5, .42, 121), tear(16.0, 9.3, .42, .36, 122)], 1: [tear(7.6, 7.0, .36, .4, 123), tear(15.4, 9.2, .6, .42, 124)]}; H = (7.4, 11.3, -2.4, 2.4); TR = (13.98, 14.86, -1.75, -.65)
    s.smoke = stains(h, [(p[0][0] - .8, sg * 5.8, 5.6, 1.5) for sg in (-1, 1) for p in way[sg]] + [(sum(q[0] for q in p) / len(p), sg * 5, sum(q[1] for q in p) / len(p), .6) for sg in (-1, 1) for p in shot[sg]] + [(5.6, y, z, 1.9) for y in (-6, 0, 6) for z in (4, 6, 8)])
    with s.at(h.M):
        for sg in (-1, 1):
            q = random.Random(140 + sg); end = []; z = RIM; low = 1.6
            for row in range(7): e = Xe + q.uniform(-.8, 1.4); end += [(e + q.uniform(-.3, .3), z), (e + q.uniform(-.5, .3), max(low, z - 1.18))]; z -= 1.2
            end = [p for p in end if p[1] > low + .05] + [(e, low)]; rip = [end[0]] + ragged(end, 150 + sg, .22, .4)[1:-1] + [end[-1]]; gap_ = (6.9, 9.1) if sg < 0 else (8.4, 10.6); st = [(stem(z) - .01, z) for z in np.linspace(low, FR, 8)]; top = [(FX, FR), (FX, RIM), (gap_[1], RIM), (gap_[1], D + .02), (gap_[0], D + .02), (gap_[0], RIM)]; poly = rip + st + top; hs = way[sg] + shot[sg]
            b = MB(); plate(b, side(sg), sg > 0, poly, hs, .95, lambda u, w: 'laivap' if w < LOAD else 'laivam', 'laivai', .07, [rip], [(rip, False, .5 * (1 if sg < 0 else -.6), 1.4), (way[sg][0], True, -.4, .9)] + [(p, True, -.15, .5) for p in shot[sg]], (LOAD, D), 160 + sg); o = [clear(p, .78) for p in shot[sg]] + [clear(way[sg][0], .84)]; B = []
            for a, e2, t in ((5.8, gap_[0], RIM), (gap_[0], gap_[1], D), (gap_[1], FX, RIM), (FX, 20.6, FR)): B += hullboxes(side(sg), a, e2, 0, lambda X, t=t: t, o, 1.6)
            [b.tube([(X, sg * (wide(X, z) + .005), z + .02) for X in np.linspace(a, e2, 9)], .055, 'laivah', 6) for a, e2, z in ((6.4, gap_[0], RIM), (gap_[1], FX, RIM), (FX, stem(FR) - .05, FR))]; b.tube([(X, sg * (wide(X, D) + .02), D - .12) for X in np.linspace(7, stem(D) - .1, 14)], .06, 'laivam', 5, caps=False)
            for X in np.arange(6.4, 13.4, 1.6):
                if not gap_[0] - .2 < X < gap_[1] + .2: b.prism([(0, 0), (0, .95), (-.06, .95), (-.42, 0)], .02, 'laivah', T(X, sg * (wide(X, D) - .04), D, rz=0 if sg > 0 else 180))
            [blind(b, side(sg), X, F - .95) for X in ((14.7, 17.0) if sg > 0 else (14.6, 17.9))]
            # hawse pipe and anchor
            p = side(sg)(17.6, F - 1.3); b.lathe([(.2, 0), (.34, .02), (.36, .07), (.2, .1)], 'rust', 14, M=T(p[0], p[1], p[2], rz=(38 if sg > 0 else -38)) @ T(rx=-90 * sg)); s.put(b, 'hull' + 'pas'[sg + 1], 'fixed', 'steel', B)
        b = MB(); b.tube([(stem(z) + .02, 0, z) for z in np.linspace(1.6, FR + .05, 9)], .07, 'laivam', 7); p = side(-1)(17.6, F - 1.3); M = T(p[0] + .1, p[1] - .16, p[2] - .3, rz=-128 + 180, rx=6); b.tube([(0, 0, .3), (0, 0, -.95)], .07, 'rust', 8, M=M); b.tube([(-.55, 0, -.45), (-.5, 0, -.8), (-.2, 0, -1.02), (.2, 0, -1.02), (.5, 0, -.8), (.55, 0, -.45)], [.02, .09, .1, .1, .09, .02], 'rust', 7, M=M); b.tube([(-.42, 0, .22), (.42, 0, .22)], .04, 'rust', 6, M=M); s.put(b, 'stem', 'fixed', 'steel', [box(stem(z) - .25, 0, z, .3, .3, .6) for z in np.arange(3.2, FR, 1.1)])
        # the other anchor was let go: its chain runs down to the sand, lies on it and goes into it
        p = V(side(1)(17.6, F - 1.3)); on = lambda X, Y, up: h.I @ V((X - h.O, Y, bar(X) + up)); e = on(20.9, 6.3, .03); m = V((p.x + .15, p.y + .5, (p.z + e.z) / 2 - .6)); b = MB(); C = [p.lerp(m, t) if t < 1 else m.lerp(e, t - 1) for t in np.linspace(0, 2, 28)]; C = [(C[max(0, i - 2)] + C[i] * 2 + C[min(27, i + 2)]) / 4 for i in range(28)] + [on(20.9 + 2.6 * t, 6.3 + 1.5 * t + .25 * math.sin(t * 5), .05 - .22 * max(0, t - .75) / .25) for t in np.linspace(0, 1, 12)[1:]]
        for i, (a, c) in enumerate(zip(C, C[1:])): M = along(a[:], c[:]) @ T(rx=90 * (i % 2)); l = (c - a).length * .68; b.tube([(-l * .15 + l, 0, 0), (l * .7, .06, 0), (0, .06, 0), (-l * .15, 0, 0), (0, -.06, 0), (l * .7, -.06, 0), (-l * .15 + l, 0, 0)], .028, 'rust', 3, caps=False, M=M)
        s.put(b, 'chain', 'fixed', 'steel', [box(p.x, p.y, p.z, .1, .1, .1)], ghost=True)
        # deck, bulkhead, frames
        b = MB(); dw = lambda X: wide(X, D); rip = ragged([(Xe + .5, dw(6)), (Xe + 1.0, 3.4), (Xe + .1, 1.2), (Xe + .7, -1.4), (Xe + .2, -3.8), (Xe + .8, -dw(6))], 171, .3, .5); outl = rip + [(X, -dw(X)) for X in np.linspace(8, stem(D) - .02, 12)] + [(X, dw(X)) for X in np.linspace(stem(D) - .3, 8, 11)]; rc = lambda r: [(r[0], r[2]), (r[1], r[2]), (r[1], r[3]), (r[0], r[3])]
        plate(b, lambda x, y: (x, y, D), False, outl, [rc(H), rc(TR)], 1.05, 'laivah', 'laivai', .09, [rip], [(rip, False, -.4, .9)], (), 173); beams(b, 6.9, 18.0, D, [H, TR]); B = deckboxes(dw, 6.1, 19.9, D, [H, TR]); coaming(b, B, *H[:2], H[3], D); ribs(b, h, (-1, 1), 6.9, 14.8, D, {sg: [clear(p, .95) for p in way[sg] + shot[sg]] for sg in (-1, 1)}); s.put(b, 'deck', 'fixed', 'steel', B); boards(s, 'hb', *H[:2], H[3], D + .72, (0, 3), 5)
        b = MB(); B = []; X = 15.0; z0 = h.soil(X, 0) - .9; w = wide(X, 6) - .02; plate(b, lambda y, z: (X, y, z), False, [(-w, z0), (w, z0), (wide(X, D) - .03, D - .03), (-wide(X, D) + .03, D - .03)], (), 1.1, 'laivai', 'laivai', .03, (), (), (), 175); B.append(box(X, 0, (z0 + D) / 2, .05, w + .1, (D - z0) / 2)); B.append(box(X + 2.2, 0, (z0 + D) / 2 - .1, 2.1, 2.4, (D - z0) / 2 - .1)); # nobody can end up in the shut space behind it
        [strut(b, (X - .07, y, z0), (X - .07, y, D - .1), .02, .14, 'laivai') for y in np.arange(-3.9, 4, 1.3) if abs(y + 1.3) > .3]; s.put(b, 'bulk', 'fixed', 'steel', B)
        # raised foredeck and the store below it
        b = MB(); fw = lambda X: wide(X, F); outl = [(X, -fw(X)) for X in np.linspace(FX, stem(F) - .02, 11)] + [(X, fw(X)) for X in np.linspace(stem(F) - .3, FX, 10)]; plate(b, lambda x, y: (x, y, F), False, outl, (), 1.05, 'laivah', 'laivai', .09, (), (), (), 176); beams(b, 14.6, 19.0, F, []); B = deckboxes(fw, FX, 20.6, F, []); w = wide(FX, D + 1) - .03; pz = D + 1.5; pw = lambda c: (c - .21, c + .21, pz - .21, pz + .21); M = swall(b, B, (FX, w), (FX, -w), D, F - .02, [(w - .55, w + .5, D + .1, D + 2.1), pw(1.55), pw(2 * w - 1.55)], 'laivav', 'laivai', top=False); [port(s, b, f'pa{i}', M, x, pz, glass=i) for i, x in enumerate((1.55, 2 * w - 1.55))]; ribs(b, h, (-1, 1), 14.9, 18.4, F, {sg: [clear(p, .95) for p in shot[sg]] for sg in (-1, 1)}, low=-(D - 5) - 9) if False else None; strut(b, (FX - .03, -w - .1, F - .06), (FX - .03, w + .1, F - .06), .06, .16, 'laivav'); s.put(b, 'fore', 'fixed', 'steel', B); steeldoor(s, 'fd', M, w - .025, 1.05, 2.0, D + .1, 170, -1, -1)
        for i, sg in enumerate((-1, 1)): stairs(s, f'fs{i}', T(FX - 11 * .23, sg * 4.45, D), .85, F - D, 11, .23, (-sg,))
        rails(s, 'fr', [(FX + .05, -3.95), (FX + .05, 3.95)], F, 1.0, ((.62, .8),), 1.4, bent=.4); [rails(s, 'fg' + 'as'[sg > 0], [(FX + .05, sg * 4.95), (FX + .05, sg * (fw(FX) - .05))], F, 1.0, (), 1.2) for sg in (-1, 1)]
        # store: ropes, paint, lamps
        rails(s, 'tr', [(TR[0] + .1, TR[2] - .03), (TR[1], TR[2] - .03)], D, .95); b = MB(); [ropecoil(b, x, y, D, r) for x, y, r in ((16.4, 1.7, .4), (17.2, 1.2, .32))]; b.tube([(16.0, -2.3, D + .35), (16.0, -1.4, D + .35)], .32, 'burlap', 12); [b.lathe([(.05, -.03), (.44, -.03), (.44, .03), (.05, .03)], 'planks', 14, M=T(16.0, y, D + .44, rx=90)) for y in (-2.35, -1.35)]; s.put(b, 'ropes', 'panel', 'wood', [box(16.0, -1.85, D + .4, .42, .5, .4), box(16.4, 1.7, D + .1, .35, .35, .1)], inner=True, hp=50); b = MB(); [ybox(b, 14.0, 14.4, 2.2, 3.9, z, z + .03, 'planks') for z in (D + .5, D + 1.05, D + 1.6)]; [ybox(b, 14.0, 14.4, y, y + .04, D, D + 1.65, 'wood') for y in (2.16, 3.9)]; q = random.Random(9); [b.lathe([(0, 0), (.08, 0), (.085, .17), (.07, .18), (0, .18)], q.choice(('laivap', 'laivat', 'tin', 'laivam')), 9, M=T(14.2, 2.4 + i * .2, z)) for z in (D + .53, D + 1.08, D + 1.63) for i in range(7) if q.random() < .72]; s.put(b, 'paint', 'panel', 'wood', [box(14.2, 3.05, D + .82, .2, .87, .82)], inner=True, hp=30); b = MB(); M = T(15.05, 0, 0, rz=0); kyltti(b, 'fire', (w * 0 + 1.6, .0, D + 1.7), .7, .175, T(FX + .04, 0, 0, rz=90)); s.put(b, 'fsign', 'window', 'steel', [box(FX + .05, 1.6, D + 1.7, .01, .35, .08)], ghost=True, inner=True)
        # mast, winches
        mast(s, 'mast', 12.72, 0, D, 22.2, .28, D + 6.2, ((12.35, -.6, D + .5, 6.2, -5.4, D + 5.4),)); b = MB(); [wire(b, p, q, g) for p, q, g in (((12.72, 0, 21), (stem(FR) - .2, 0, FR), .3), ((12.72, 0, 19.5), (10.2, 5.9, RIM), .1), ((12.72, 0, 19.5), (10.2, -5.9, RIM), .1), ((12.72, 0, 16.5), (6.2, -5.4, D + 5.4), .1), ((12.72, 0, 21.4), (10.9, 1.4, 13.2), -.6), ((6.2, -5.4, D + 5.4), (6.25, -5.42, D + 2.0), 0))]; s.put(b, 'wires', 'fixed', 'steel', [box(13, 0, 21, .1, .1, .5)], ghost=True); winch(s, 'wa', 13.3, 2.4, D, 90); winch(s, 'wb', 13.3, -2.4, D, 86); bitts(s, 'ba', 9.9, -4.95, D); bitts(s, 'bb', 6.9, -3.6, D, 20) if False else None; cowl(s, 'ca', 6.9, 4.6, D, 1.6, 200)
        # foredeck: windlass and the gun
        b = MB(); M = T(18.3, 0, F); ybox(b, -.5, .5, -1.1, 1.1, 0, .12, 'laivah', M); b.tube([(0, -1.0, .55), (0, 1.0, .55)], .13, 'rust', 10, M=M); [b.lathe([(.05, -.12), (.36, -.12), (.26, 0), (.36, .12), (.05, .12)], 'rust', 14, M=M @ T(0, y, .55, rx=90)) for y in (-.5, .5)]; [b.prism([(-.45, .1), (.45, .1), (.2, .8), (-.2, .8)], .1, 'laivah', M @ T(0, y, 0, rz=90), ch=.015) for y in ()]; [ybox(b, -.3, .3, y - .06, y + .06, .1, .8, 'laivah', M, ch=.02) for y in (-.85, 0, .85)]; [b.tube([(.1, y, .92 - .01), (1.0, y * 1.3, .12), (1.25, y * 1.4, .06)], .05, 'rust', 6, M=M) for y in (-.5, .5)]; s.put(b, 'windlass', 'fixed', 'steel', [mbox(M, (0, 0, .42), (.48, 1.05, .42))])
        b = MB(); M = T(15.9, 0, F); b.lathe([(1.45, 0), (1.45, .14), (0, .14)], 'laivah', 20, M=M); b.lathe([(.62, .14), (.62, .2), (.42, .24), (.3, .5), (.27, .86), (.4, .92), (.4, 1.02), (0, 1.02)], 'jgreen', 16, M=M); [b.lathe([(.035, 0), (.035, .05), (0, .055)], 'rust', 6, M=M @ T(math.cos(a) * .52, math.sin(a) * .52, .2)) for a in np.arange(8) * math.pi / 4]
        Y_ = M @ T(0, 0, 1.0, rz=38); G = Y_ @ T(0, 0, .68) @ T(ry=-34); [b.prism([(-.42, 0), (.42, 0), (.2, .82), (-.16, .82)], .07, 'jgreen', Y_ @ T(0, sg * .3, 0), ch=.012) for sg in (-1, 1)]; [b.lathe([(0, -.03), (.13, -.03), (.13, .03), (0, .03)], 'iron', 12, M=G @ T(0, sg * .35, 0, rx=90)) for sg in (-1, 1)]
        ybox(b, -.55, .95, -.17, .17, -.2, .1, 'jgreen', G, ch=.05); b.tube([(-.5, 0, .1), (.55, 0, .1), (.56, 0, .1), (1.7, 0, .1), (1.72, 0, .1), (3.3, 0, .1), (3.32, 0, .1), (3.52, 0, .1)], [.15, .14, .115, .1, .085, .066, .095, .09], 'jgreen', 12, M=G, endmat='dark'); [b.tube([(-.35, sg * .1, .3), (1.25, sg * .1, .3)], .052, 'jgreen', 8, M=G) for sg in (-1, 1)]; ybox(b, 1.1, 1.22, -.17, .17, -.04, .36, 'jgreen', G, ch=.02)
        ybox(b, -.98, -.5, -.2, .2, -.12, .32, 'jgreen', G, ch=.05); ybox(b, -.92, -.62, .19, .24, -.02, .22, 'steel', G, ch=.02); b.tube([(-.78, .24, .1), (-.78, .4, .16), (-.82, .42, .3)], .018, 'steel', 6, M=G); b.lathe([(.05, 0), (.13, 0), (.13, .02), (.05, .02)], 'dark', 12, M=G @ T(-.985, 0, .1, ry=-90))
        for sg, x, z, q in ((1, .05, .22, .2), (-1, -.12, .36, .17)):
            W_ = Y_ @ T(x, sg * .52, z, rx=90); b.tube([(math.cos(a) * q, math.sin(a) * q, 0) for a in np.linspace(0, 6.2832, 15)], .014, 'iron', 5, caps=False, M=W_); [b.tube([(0, 0, 0), (math.cos(a) * q, math.sin(a) * q, 0)], .009, 'iron', 4, M=W_) for a in (0, 2.1, 4.2)]; b.tube([(x, sg * .3, z), (x, sg * .52, z)], .022, 'iron', 6, M=Y_)
            b.tube([(-.1, sg * .3, .05), (-.5, sg * .62, -.12), (-.62, sg * .66, .02)], .026, 'jgreen', 6, M=Y_); b.lathe([(0, 0), (.17, 0), (.19, .05), (.15, .03), (0, .015)], 'laivah', 10, M=Y_ @ T(-.64, sg * .66, .02)); ybox(b, -.1, .3, sg * .62 - .12, sg * .62 + .12, -.55, -.52, 'laivah', Y_); b.tube([(-.05, sg * .3, -.02), (.1, sg * .62, -.52)], .02, 'jgreen', 5, M=Y_)
        b.tube([(-.1, .3, .22), (-.1, .36, .5)], .02, 'iron', 6, M=G); b.tube([(-.38, .36, .5), (.2, .36, .5), (.21, .36, .5), (.34, .36, .5)], [.028, .028, .042, .042], 'iron', 8, M=G, endmat='dark')
        s.put(b, 'gun', 'fixed', 'steel', [mbox(M, (0, 0, .07), (1.25, 1.25, .07)), mbox(M, (0, 0, .55), (.32, .32, .45)), mbox(Y_, (0, 0, .42), (.4, .38, .42)), mbox(G, (0, 0, .06), (.95, .2, .22)), mbox(G, (2.2, 0, .1), (1.3, .09, .09))])
        M = T(15.9, 0, F); sacks(s, 'gs', 16.25, -2.02, F, 3, 2, 3, 14, 11); sacks(s, 'gt', 16.25, 2.02, F, 3, 2, 3, -16, 12); crates(s, 'ga', [(17.2, -.44, F, 84, 1, .8), (17.24, .42, F, -87, 1, .8)]); b = MB(); q = random.Random(3); [b.tube([(x, y, F + .05), (x + math.cos(a) * .5, y + math.sin(a) * .5, F + .05)], [.05, .042], 'brass', 8) for x, y, a in ((16.2, 1.6, .4), (16.0, 1.8, .9), (15.0, -1.4, 2.0), (17.4, .9, 1.2))]; s.put(b, 'shells', 'window', 'steel', [box(16, 1.6, F + .05, .2, .2, .04)], ghost=True, hp=20)
        # name on both sides of the bow, and how deep she lies
        b = MB(); [words(b, '夕日丸' if sg > 0 else '丸日夕', lambda u, w, sg=sg: (lambda X, Z: (X, sg * (wide(X, Z) + .022), Z))((19.1 - u) if sg > 0 else (15.6 + u), 8.75 + w), 1.02) for sg in (-1, 1)]; [words(b, str(k), lambda u, w, sg=sg, k=k: (lambda X, Z: (X, sg * (wide(X, Z) + .02), Z))(stem(4 + (k - 12) * .15) - .55 - (u if sg > 0 else -u + .28), 4 + (k - 12) * .15 + w), .17, 'laivat', gap=.8, res=1) for sg in (-1, 1) for k in range(14, 40, 4)]; s.put(b, 'name', 'fixed', 'steel', [box(17, 0, 9, .1, .1, .1)], ghost=True)
        sacks(s, 'sa', 12.6, 2.2, h.soil(12.6, 2.2) - .05, 4, 2, 3, 84, 15); crates(s, 'cr', [(8.4, -3.9, h.soil(8.4, -3.9) - .05, 18, 2, 1.15), (13.4, -3.9, h.soil(13.4, -3.9) - .05, -12, 0, 1.15), (10.2, .2, h.soil(10.2, .2) - .05, 35, 1, 1.15)]); drums(s, 'dr', [(7.4, 4.6, h.soil(7.4, 4.6) - .04, 0, 0, 'drum'), (7.9, 4.2, h.soil(7.9, 4.2) - .04, 0, 0, 'rust'), (11.6, -4.5, h.soil(11.6, -4.5) - .04, 1, 60, 'fuel')])
        X = 8.0; net(s, 'ns', lambda u, Z, o: (X - u, -(wide(X, min(Z, D)) + .07 + o), Z), -1, h.soil(X, -6.05) + .1, D - .02)
    p = h.at(9.5, 6.04, D); g = bar(p.x + h.O); net(s, 'np', lambda u, z, o: (p.x + u, p.y + .06 + o, z), 1, g + .1, p.z - .02); l = h.at(14.86, -1.2, D); g = bar(l.x + h.O); ladder(s, 'h', l.x - .05, l.y, g + .05, l.z - .02, -1, 0, .46); return s
# ------------------------------------------------------------------ what lies in the gap
def laiva_c():
    """Between the halves: bare ribs, the fallen boom one can balance over, plates and cargo."""
    h = C_; s = town('laiva_c'); s.ground = False; s.smoke = lambda p, n: min(.66, .3 + .3 * nz(p.x, p.y + p.z)); G = lambda x, y=0: bar(x)
    R_ = {}
    for i, (x, sg, top, lean, tw) in enumerate(((-3.7, 1, 5.2, .5, 4), (-2.6, 1, 4.3, .8, -8), (-1.5, 1, 2.4, 1.0, 10), (3.1, 1, 3.4, .7, 6), (4.3, 1, 4.9, .3, -5), (-3.9, -1, 3.4, .7, 8), (-2.8, -1, 1.7, .9, -6), (2.0, -1, 2.0, 1.1, 10), (3.1, -1, 4.0, .9, -6), (4.2, -1, 5.6, .5, 5))):
        b = MB(); P = [(x + .06 * k * (tw / 8), sg * (6.0 - 1.5 * max(0, 1 - k / 2.4) ** 2 - lean * (max(0, k - 3) / 3) ** 2), G(x) - .75 + (top + .75) * k / 6) for k in range(7)]; B = []; R_[x, sg] = P
        for a, c in zip(P, P[1:]): M = along(a, c); l = math.dist(a, c); b.box((l / 2, 0, 0), (l + .03, .035, .26), 'laivai', M=M @ T(rx=90 + tw), grain=0); b.box((l / 2, 0, .12), (l + .03, .13, .03), 'laivai', M=M @ T(rx=90 + tw), grain=0); B.append(mbox(M, (l / 2, 0, 0), (l / 2, .11, .08)))
        s.put(b, f'rib{i}', 'fixed', 'steel', B)
    b = MB(); B = []
    for sg, xs, k in ((1, (-3.7, -2.6, -1.5), 3), (1, (-3.7, -2.6), 5), (1, (3.1, 4.3), 4), (-1, (-3.9, -2.8), 4), (-1, (2.0, 3.1, 4.2), 3), (-1, (3.1, 4.2), 5)):
        for a, c in zip(xs, xs[1:]): p, q = R_[a, sg][k], R_[c, sg][k]; strut(b, p, q, .04, .12, 'laivai'); B.append(mbox(along(p, q), (math.dist(p, q) / 2, 0, 0), (math.dist(p, q) / 2, .04, .06)))
    s.put(b, 'string', 'fixed', 'steel', B)
    # a piece of the hull that still hangs on the ribs
    for i, (sg, xs, lo, hi) in enumerate(((1, (-3.7, -2.6, -1.5), 0, 3), (-1, (2.0, 3.1, 4.2), 0, 3))):
        b = MB(); X0, X1 = xs[0] - .5, xs[-1] + .35
        def on(u, w, sg=sg, xs=xs):
            k = max(0, min(5.99, w)); f = k - int(k); g = lambda x: [R_[x, sg][int(k)][c] * (1 - f) + R_[x, sg][int(k) + 1][c] * f for c in (1, 2)]; n = min(range(len(xs) - 1), key=lambda n: abs((xs[n] + xs[n + 1]) / 2 - u)); a, c = g(xs[n]), g(xs[n + 1]); t = (u - xs[n]) / (xs[n + 1] - xs[n]); return (u, a[0] * (1 - t) + c[0] * t + sg * .07, a[1] * (1 - t) + c[1] * t)
        edge = ragged([(X1, lo), (X1 - .1, hi * .72), (sum(xs) / 3, hi), (X0 + .2, hi * .86), (X0, lo)], 230 + i, .2, .4); plate(b, on, sg > 0, edge, [tear((X0 + X1) / 2 + .3, 1.5, .28, .28, 240 + i, 9)], .7, 'laivap', 'laivai', .03, [edge], [(edge, False, .22, .7)], (), 235 + i); s.put(b, f'skin{i}', 'fixed', 'steel', [mbox(along(on(X0 + .3, 1), on(X1 - .3, 1)), ((X1 - X0) / 2 - .3, 0, .1), ((X1 - X0) / 2 - .25, .05, .75))])
    # the fallen boom, with planks lashed to it: narrow, but it carries
    a, e = A.at(-9.6, -3.9, D), B_.at(8.7, -3.7, D); a = (a.x + A.O, a.y, a.z + .17); e = (e.x + B_.O, e.y, e.z + .2); M = along(a, e); L = math.dist(a, e); b = MB(); q = random.Random(6); [b.tube([(x, sg * .17, 0) for x in np.linspace(-.3, L + .4, 9)], [.1, .12, .13, .14, .14, .14, .13, .12, .1], 'laivav', 8, M=M) for sg in (-1, 1)]; [b.box((L * (k + .5) / 7 + q.uniform(-.05, .05), 0, .155), (L / 7 - .05, .3 + q.uniform(-.04, .03), .04), 'oldcut', (0, 0, q.uniform(-1.5, 1.5)), M=M, grain=0) for k in range(7)]; [[b.tube([(L * (k + t) / 7, math.cos(w) * .34, math.sin(w) * .16 + .01) for w in np.linspace(0, 6.283, 9)], .012, 'burlap', 4, caps=False, M=M) for t in (.1, .14)] for k in range(1, 7)]; s.put(b, 'boom', 'fixed', 'steel', [mbox(M, (L / 2, 0, .04), (L / 2 + .3, .25, .13))])
    # plates half in the sand
    for i, (x, y, rz, lean, w, hh) in enumerate(((-3.4, -3.3, 24, 38, 2.6, 1.7), (3.8, 2.9, -30, 30, 2.3, 1.5), (-3.6, 9.0, 14, 30, 2.8, 1.5), (4.0, -9.0, 196, 32, 2.6, 1.4))):
        b = MB(); M = T(x, y, G(x) - .35, rz=rz) @ T(rx=-lean); poly = [(-w / 2, 0), (w / 2, 0)] + ragged([(w / 2, 0), (w / 2 - .1, hh * .8), (w * .2, hh), (-w * .3, hh * .85), (-w / 2, hh * .5), (-w / 2, 0)], 200 + i, .12, .4)[1:-1]; plate(b, lambda u, w_: (M @ V((u, .22 * math.sin(u * 1.1 + i) * w_ / hh, w_)))[:], False, poly, (), .6, 'laivam' if i % 2 else 'laivap', 'laivai', .03, [poly[1:]], (), (), 210 + i); s.put(b, f'pl{i}', 'fixed', 'steel', [mbox(M, (0, .08, hh * .42), (w / 2 - .12, .14, hh * .44))])
    sacks(s, 'sa', -2.9, 3.6, G(-2.9) - .05, 4, 2, 3, 38, 21); sacks(s, 'sb', 3.4, -4.6, G(3.4) - .05, 4, 2, 3, 24, 22); crates(s, 'cr', [(-4.2, -1.9, G(-4.2) - .06, 15, 0, 1.2), (6.3, -1.0, G(6) - .06, -22, 2, 1.2), (6.2, .25, G(6) - .06, 8, 1, 1.0), (-3.4, -7.8, G(-3) - .08, 40, 1, 1.1), (3.6, 7.9, G(3) - .08, -15, 0, 1.1)]); drums(s, 'dr', [(4.4, 4.9, G(4) - .05, 0, 0, 'rust'), (-3.0, -4.8, G(-3) - .07, 1, 35, 'drum'), (2.7, 4.5, G(2.7) - .07, 1, -50, 'fuel')]); return s
if __name__ == '__main__': main('laiva', [laiva_a, laiva_b, laiva_c])
