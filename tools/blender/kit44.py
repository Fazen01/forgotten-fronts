"""More for the building kit, used by the houses of the summer map: roofs of any outline, walls of stone and brick, gables with doors, furniture."""
from kit import *
S2 = {'station': (0, 0, 1024, 128), 'dist': (0, 128, 512, 192), 'school': (512, 128, 1024, 192), 'dairy': (0, 192, 512, 288), 'shed': (512, 192, 1024, 288), 'ihantala': (0, 288, 512, 368), 'viipuri': (512, 288, 1024, 368), 'tali': (0, 368, 512, 448), 'asema': (512, 368, 1024, 448), 'board': (0, 448, 512, 768), 'kannas': (512, 448, 768, 768), 'times': (768, 448, 960, 704), 'poster': (768, 704, 960, 960), 'train': (0, 768, 256, 896), 'volt': (256, 768, 384, 896), 'vyborg': (384, 768, 768, 848), 'miny': (384, 848, 576, 928), 'miinoja': (576, 848, 768, 928), 'wagon': (0, 896, 384, 1024), 'sack': (384, 928, 768, 1024), 'plate': (768, 960, 960, 1024), 'star': (960, 448, 1024, 512), 'n1': (960, 512, 1024, 608), 'n7': (960, 608, 1024, 704), 'n4': (960, 704, 1024, 800), 'kauppa': (960, 800, 1024, 1024)}
def sign2(b, r, c, w, h, M=None): sign(b, S2[r], c, w, h, M, 'signs2')
# ------------------------------------------------------------------ roofs
def clip(P, a, c, d):
    """Part of a convex outline where a*x + c*y <= d."""
    out = []
    for i in range(len(P)):
        p, q = P[i], P[(i + 1) % len(P)]; u, w = a * p[0] + c * p[1] - d, a * q[0] + c * q[1] - d
        if u <= 1e-6: out.append(p)
        if (u < -1e-6 and w > 1e-6) or (u > 1e-6 and w < -1e-6): t = u / (u - w); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out
def area(P): return abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))) / 2
def across(P, y):
    """Leftmost and rightmost x of a convex outline at height y."""
    X = [p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]) for p, q in zip(P, P[1:] + P[:1]) if abs(q[1] - p[1]) > 1e-9 and min(p[1], q[1]) - 1e-9 <= y <= max(p[1], q[1]) + 1e-9]; return (min(X), max(X)) if X else (0, 0)
def snowsheet(b, M, P, poly, free, thick=.21, seed=0):
    """Snow on one piece P of a roof slope: rounded along the free edges of the whole slope, closed at the sides, a little blown over the eave."""
    y0, y1 = min(p[1] for p in P), max(p[1] for p in P); w = max(p[0] for p in P) - min(p[0] for p in P); gx, gy = max(3, round(w / .34)), max(3, round((y1 - y0) / .34)); E = []
    for t in free: u, q = poly[t], poly[(t + 1) % len(poly)]; L = math.dist(u, q); E.append((u, ((q[1] - u[1]) / L, -(q[0] - u[0]) / L)))
    def off(x, y): return min([-(x - u[0]) * n[0] - (y - u[1]) * n[1] for u, n in E] or [9])
    def top(x, y): e = min(1, max(0, off(x, y) + .1) / .34); return .070 + thick * (1 + .27 * nz(x * .9 + seed, y * .9) + .10 * nz(x * 2.7, y * 2.3 + seed)) * math.sqrt(e)
    def push(x, y):  # the edge hangs over the eave
        for u, n in E:
            d = -(x - u[0]) * n[0] - (y - u[1]) * n[1]
            if d < .03: x += n[0] * .1; y += n[1] * .1
        return x, y
    G = []
    for j in range(gy + 1):
        y = y0 + (y1 - y0) * min(.9999, max(.0001, j / gy)); xa, xe = across(P, y); G.append([push(xa + (xe - xa) * i / gx, y) for i in range(gx + 1)])
    c = gx + 1; v = [(x, y, top(x, y)) for r in G for x, y in r]; f = [(j * c + i, j * c + i + 1, (j + 1) * c + i + 1, (j + 1) * c + i) for j in range(gy) for i in range(gx)]; b.add(v, f, [[(v[k][0], v[k][1]) for k in q] for q in f], 'snowcap', True, M)
    for line in (G[0], [r[-1] for r in G], G[-1][::-1], [r[0] for r in G][::-1]):
        v = [(x, y, z) for x, y in line for z in (.056, max(.057, top(x, y)))]; f = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(len(line) - 1) if math.dist(line[k], line[k + 1]) > .004]; f and b.add(v, f, [[(v[k][0] + v[k][1], v[k][2]) for k in q] for q in f], 'snowcap', False, M)
def pslope(s, id, M, poly, nx, nj, cover='tiles', under='planks', trim=(0,), eave='white', hp=70, rafter=.95, mat='wood', lip=True, beams=True):
    """One roof slope of any convex outline (counter-clockwise). M: x along the eave, y up the slope, z out of the roof. trim: which edges of the outline get a board; edge 0 is the eave."""
    X0, X1, Y0, Y1 = min(p[0] for p in poly), max(p[0] for p in poly), min(p[1] for p in poly), max(p[1] for p in poly); k = 0
    for i in range(nx):
        for j in range(nj):
            a, e, c, d = X0 + (X1 - X0) * i / nx, X0 + (X1 - X0) * (i + 1) / nx, Y0 + (Y1 - Y0) * j / nj, Y0 + (Y1 - Y0) * (j + 1) / nj; P = clip(clip(clip(clip(list(poly), -1, 0, -a), 1, 0, e), 0, -1, -c), 0, 1, d); P = [p for q, p in enumerate(P) if math.dist(p, P[q - 1]) > .004]
            if len(P) < 3 or area(P) < .02: continue
            b = MB(); n = len(P)
            if n == 4 and all(abs(P[q][0] - P[(q + 1) % 4][0]) < 1e-6 or abs(P[q][1] - P[(q + 1) % 4][1]) < 1e-6 for q in range(4)): xa, xe, ya, ye = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P); quad(b, [(xa, ya, .066), (xe, ya, .066), (xe, ye, .066), (xa, ye, .066)], cover, M, [(xa, ya), (xe, ya), (xe, ye), (xa, ye)], 1.1); quad(b, [(xa, ye, .01), (xe, ye, .01), (xe, ya, .01), (xa, ya, .01)], under, M, [(xa, ye), (xe, ye), (xe, ya), (xa, ya)], 1.1)
            else: b.add([(*p, .066) for p in P], [tuple(range(n))], [P], cover, False, M); b.add([(*p, .01) for p in P], [tuple(range(n))[::-1]], [P[::-1]], under, False, M)
            for q in range(n):
                p, r = P[q], P[(q + 1) % n]; b.add([(*p, .01), (*r, .01), (*r, .066), (*p, .066)], [(0, 1, 2, 3)], [[(0, 0), (.4, 0), (.4, .05), (0, .05)]], 'wood', False, M)
                for t in trim:
                    u, w = poly[t], poly[(t + 1) % len(poly)]; L = math.dist(u, w); off = lambda z: abs((w[0] - u[0]) * (z[1] - u[1]) - (w[1] - u[1]) * (z[0] - u[0])) / L
                    if off(p) > .004 or off(r) > .004: continue
                    l = math.dist(p, r); an = math.atan2(r[1] - p[1], r[0] - p[0]); nx_, ny_ = math.sin(an), -math.cos(an)
                    if eave: b.box(((p[0] + r[0]) / 2 + nx_ * .012, (p[1] + r[1]) / 2 + ny_ * .012, -.025), (l + .004, .028, .18), eave, (0, 0, math.degrees(an)), grain=0, M=M)
                    if t == 0 and lip and cover == 'tongwa':  # round ends of the tile rows, 24 cm apart like in the picture
                        for g in range(math.ceil(p[0] / .24 - .24), math.floor(r[0] / .24 - .24 - .5) + 1):
                            c_ = (g + .5) * .24; A_ = [(c_ + .072 * math.cos(w_), .05 + .078 * math.sin(w_)) for w_ in (0, .8, 1.571, 2.342, 3.1416)]; b.add([(x, p[1] - .07, z) for x, z in A_], [(0, 1, 2, 3, 4)], [[(x * .4, z) for x, z in A_]], cover, False, M); b.add([(x, y, z) for x, z in A_ for y in (p[1] - .07, p[1] + .16)], [(2 * h, 2 * h + 1, 2 * h + 3, 2 * h + 2) for h in range(4)], [[(c_ - .06 + .03 * h, 0), (c_ - .06 + .03 * h, .23), (c_ - .03 + .03 * h, .23), (c_ - .03 + .03 * h, 0)] for h in range(4)], cover, True, M)
                    if t == 0 and lip and cover == 'tiles':  # wavy lower edge of the tiles
                        m = max(3, round(l / .0833)); xs = [p[0] + (r[0] - p[0]) * h / m for h in range(m + 1)]; zf = lambda x: .072 + .045 * math.exp(-(((x / .25) % 1 - .24) / .19) ** 2); v = [w_ for x in xs for w_ in ((x, p[1] - .055, .05), (x, p[1] - .055, zf(x)), (x, p[1] + .05, .068))]; b.add(v, [g for h in range(m) for g in ((3 * h, 3 * h + 3, 3 * h + 4, 3 * h + 1), (3 * h + 1, 3 * h + 4, 3 * h + 5, 3 * h + 2))], [g for h in range(m) for g in ([(xs[h], .27), (xs[h + 1], .27), (xs[h + 1], .29), (xs[h], .29)], [(xs[h], .02), (xs[h + 1], .02), (xs[h + 1], .1), (xs[h], .1)])], cover, True, M)
            if beams:
                m = max(1, round((e - a) / rafter))
                for q in range(m):
                    x = a + (e - a) * (q + .5) / m; ya, ye = across([(p[1], p[0]) for p in P], x)
                    if ye - ya > .12: b.box((x, (ya + ye) / 2, -.05), (.08, ye - ya, .12), 'wood', grain=1, M=M)
            if not SUMMER: snowsheet(b, M, P, poly, trim, seed=len(id) * 1.7 + ord(id[-1]))
            y0, y1 = min(p[1] for p in P), max(p[1] for p in P); h = 1 if n == 4 and abs(area(P) - (y1 - y0) * (max(p[0] for p in P) - min(p[0] for p in P))) < .01 else 3; bx = []
            for q in range(h):
                ym = y0 + (y1 - y0) * (q + .5) / h; u, w = across(P, ym)
                if w - u > .05: bx.append(mbox(M, ((u + w) / 2, ym, .03), ((w - u) / 2, (y1 - y0) / h / 2, .055)))
            s.put(b, f'{id}{i}{j}', 'roof', mat, bx, hp=hp); k += 1
def along(p, q):
    """Frame whose x axis runs from p to q, z as much up as possible."""
    p, q = V(p), V(q); x = (q - p).normalized(); y = V((0, 0, 1)).cross(x).normalized(); z = x.cross(y); return Matrix(((x.x, y.x, z.x, p.x), (x.y, y.y, z.y, p.y), (x.z, y.z, z.z, p.z), (0, 0, 0, 1)))
def strut(b, p, q, w=.1, h=.1, mat='wood', M=None):
    """Straight timber from p to q."""
    b.box((math.dist(p, q) / 2, 0, 0), (math.dist(p, q), w, h), mat, grain=0, M=(M or I4) @ along(p, q))
def ridgecap(s, id, p, q, mat='tiles', beam=True, part=2.4, valley=False):
    """What covers a ridge or hip: half-round clay tiles, or folded tin."""
    M = along(p, q); L = math.dist(p, q); n = max(1, round(L / part))
    for i in range(n):
        a, e = L * i / n, L * (i + 1) / n; b = MB()
        if not SUMMER: m = max(2, round((e - a) / .5)); b.tube([(a + (e - a) * k / m, 0, .02 + .025 * nz(p[0] + p[1] + (a + (e - a) * k / m) * 1.7, p[2])) for k in range(m + 1)], .27, 'snowcap', 9, caps=True, M=M @ Matrix.Diagonal((1, 1, .62, 1)))
        elif mat == 'tiles':
            m = max(1, round((e - a) / .4))
            for k in range(m): x0, x1 = a + (e - a) * k / m, a + (e - a) * (k + 1) / m; b.tube([(x0 - .02, 0, .035), (x1 + .02, 0, .055)], .115, 'tiles', 10, M=M)
        else: b.tube([(a, 0, .05), (e, 0, .05)], .05, mat, 6, caps=i in (0, n - 1), M=M); [b.box(((a + e) / 2, sy * .11, .035), (e - a, .2, .012), mat, (sy * 24 if valley else -sy * 24, 0, 0), M=M) for sy in (-1, 1)]
        if valley: b.box(((a + e) / 2, 0, -.08), (e - a, .3, .24), 'wood', grain=0, M=M)
        elif beam: b.box(((a + e) / 2, 0, -.13), (e - a, .1, .18), 'wood', grain=0, M=M)
        s.put(b, f'{id}{i}', 'beam', 'wood', [mbox(M, ((a + e) / 2, 0, -.04), ((e - a) / 2, .08, .13))], hp=90)
def slopeN(side, W, D, top, pitch, ov):
    """Slope frame on the south, north, east or west side of a W x D house: x along the eave seen from outside, starting at the middle of that wall."""
    rz, x, y = {'s': (0, 0, -D / 2 - ov), 'n': (180, 0, D / 2 + ov), 'e': (90, W / 2 + ov, 0), 'w': (270, -W / 2 - ov, 0)}[side]; return Matrix.Translation((x, y, top - ov * math.tan(rad(pitch)) + .06)) @ Matrix.Rotation(rad(rz), 4, 'Z') @ Matrix.Rotation(rad(pitch), 4, 'X')
def hip_roof(s, W, D, top, pitch, ov=.5, nx=4, nj=2, cover='tiles', under='planks', eave='white', hp=70, id='r'):
    """Roof with four slopes; the ridge runs along x."""
    c, t = math.cos(rad(pitch)), math.tan(rad(pitch)); X, Y = W / 2 + ov, D / 2 + ov; L = Y / c; zr = top + D / 2 * t + .06; z0 = top - ov * t + .06
    for d in 'sn': pslope(s, id + d, slopeN(d, W, D, top, pitch, ov), [(-X, 0), (X, 0), (X - Y, L), (Y - X, L)], nx, nj, cover, under, (0,), eave, hp)
    for d in 'ew': pslope(s, id + d, slopeN(d, W, D, top, pitch, ov), [(-Y, 0), (Y, 0), (0, L)], max(2, nx // 2), nj, cover, under, (0,), eave, hp)
    ridgecap(s, id + 'top', (Y - X, 0, zr + .05), (X - Y, 0, zr + .05), cover)
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): ridgecap(s, f'{id}hip{i}', (sx * X, sy * Y, z0 + .05), (sx * (X - Y), 0, zr + .05), cover)
    return zr
def tile_roof(s, W, D, top, pitch, ov=.5, ovx=.45, nx=4, nj=2, cover='tiles', under='planks', eave='white', hp=70, id='r', south=None, x0=None, x1=None):
    """Gable roof along x. south: other outlines instead of the whole south slope, as lists of (x, height above the eave line of the wall)."""
    c, t, sn = math.cos(rad(pitch)), math.tan(rad(pitch)), math.sin(rad(pitch)); X0, X1 = (x0 if x0 is not None else -W / 2 - ovx), (x1 if x1 is not None else W / 2 + ovx); L = (D / 2 + ov) / c; zr = top + D / 2 * t + .06
    for d in 'sn':
        a, e = (X0, X1) if d == 's' else (-X1, -X0); M = slopeN(d, W, D, top, pitch, ov)
        if d == 's' and south:
            for k, (P, n, tr) in enumerate(south): pslope(s, f'{id}s{"abcdef"[k]}', M, [(x, (min(z, D / 2 * t) + ov * t) / sn) for x, z in P], *n, cover, under, tr, eave, hp)
        else: pslope(s, id + d, M, [(a, 0), (e, 0), (e, L), (a, L)], nx, nj, cover, under, (0, 1, 3), eave, hp)
    ridgecap(s, id + 'top', (X0 + .02, 0, zr + .05), (X1 - .02, 0, zr + .05), cover); return zr
# ------------------------------------------------------------------ stone and brick
def mpanel(s, id, M, x0, x1, z0, top, holes, out, inn, th=.4, kind='wall', mat='brick', hp=None, ends=(False, False), seed=0, trim=None, core='brick', cell=None, reveal=None, **_):
    """Section of a stone or brick wall. The broken version has a hole with toothed edges, and plaster fallen off round it."""
    q = random.Random(seed); f = top if callable(top) else (lambda x: top); h = th / 2; ok, hurt = MB(), MB(); hs = [g for g in holes if g[1] > x0 and g[0] < x1]; bx = []; cw, ch = cell or ((.36, .27) if 'stone' in core else (.25, .16)); face = lambda b, a, e, za, ze, ta, te, mo, mi, k=.7: (quad(b, [(a, -h, za), (e, -h, ze), (e, -h, te), (a, -h, ta)], mo, M, cell=k), quad(b, [(e, h, ze), (a, h, za), (a, h, ta), (e, h, te)], mi, M, cell=k))
    for a, e, za, ze, ta, te in cutrect(x0, x1, z0, f, hs):
        face(ok, a, e, za, ze, ta, te, out, inn, .5); zt = (ta + te) / 2; bx.append(mbox(M, ((a + e) / 2, 0, (za + zt) / 2), ((e - a) / 2, h, max(.03, (zt - za) / 2))))
        for x, sg in ((a, -1), (e, 1)):
            if abs(x - (x0 if sg < 0 else x1)) < .01 or any(abs(x - (g[1] if sg < 0 else g[0])) < .01 for g in hs): z_, t_ = (za, ta) if sg < 0 else (ze, te); c = [(x, -h, z_), (x, h, z_), (x, h, t_), (x, -h, t_)]; quad(ok, c if sg > 0 else c[::-1], out if (sg < 0 and ends[0] and abs(x - x0) < .01) or (sg > 0 and ends[1] and abs(x - x1) < .01) else reveal or core, M, [(0, z_), (th, z_), (th, t_), (0, t_)] if sg > 0 else [(0, t_), (th, t_), (th, z_), (0, z_)])
        quad(ok, [(a, -h, ta), (e, -h, te), (e, h, te), (a, h, ta)], reveal or core, M, [(a, 0), (e, 0), (e, th), (a, th)]); quad(ok, [(e, -h, ze), (a, -h, za), (a, h, za), (e, h, ze)], reveal or core, M, [(e, 0), (a, 0), (a, th), (e, th)])
    xm = (x0 + x1) / 2; H = f(xm) - z0; xc, zc = x0 + (x1 - x0) * q.uniform(.42, .58), z0 + H * q.uniform(.42, .6); rx, rz = min(.78, (x1 - x0) * .4), min(.85, H * .4); wob = [q.uniform(.78, 1.18) for _ in range(9)]
    def cuts(a, e, st, keep):
        n = max(2, round((e - a) / st)); L = sorted({a, e, *[k for k in keep if a < k < e]}); return sorted(L + [v for v in (a + (e - a) * i / n for i in range(1, n)) if min(abs(v - k) for k in L) > st * .4])
    tmax = max(f(x0), f(x1), f(xm)); xs, zs = cuts(x0, x1, cw, [g[k] for g in hs for k in (0, 1)]), cuts(z0, tmax, ch, [g[k] for g in hs for k in (2, 3)]); st = {}
    for j in range(len(zs) - 1):
        for i in range(len(xs) - 1):
            x, z = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2; a = math.atan2((z - zc) / rz, (x - xc) / rx) / 6.2832 * 9 % 9; k = int(a); r = math.hypot((x - xc) / rx, (z - zc) / rz) / (wob[k] + (wob[(k + 1) % 9] - wob[k]) * (a - k)) + ((i * 7 + j * 13 + seed) % 5 - 2) * .05; st[i, j] = 'open' if any(g[0] < x < g[1] and g[2] < z < g[3] for g in hs) or z > f(x) + ch * .5 else 'gone' if r < 1 else 'bare' if r < 1.45 else 'ok'
    for j in range(len(zs) - 1):
        i = 0
        while i < len(xs) - 1:
            k = st[i, j]; m = i + 1
            while m < len(xs) - 1 and st[m, j] == k: m += 1
            if k in ('ok', 'bare'):
                a, e = xs[i], xs[m]; ta, te = min(zs[j + 1], f(a)), min(zs[j + 1], f(e))
                if max(ta, te) > zs[j] + .01: mo, mi = (out, inn) if k == 'ok' else (core, core); face(hurt, a, e, zs[j], zs[j], max(zs[j], ta), max(zs[j], te), mo, mi, 1.6)
            i = m
    solid = lambda i, j: st.get((i, j)) in ('ok', 'bare')
    for (i, j), k in st.items():
        if not solid(i, j): continue
        a, e, z, t = xs[i], xs[i + 1], zs[j], zs[j + 1]
        for (di, dj), c, u in (((-1, 0), [(a, h, z), (a, -h, z), (a, -h, t), (a, h, t)], t - z), ((1, 0), [(e, -h, z), (e, h, z), (e, h, t), (e, -h, t)], t - z), ((0, 1), [(a, -h, t), (e, -h, t), (e, h, t), (a, h, t)], 0), ((0, -1), [(a, h, z), (e, h, z), (e, -h, z), (a, -h, z)], 0)):
            if not solid(i + di, j + dj) and max(p[2] for p in c) <= f((a + e) / 2) + .05: quad(hurt, c, core, M, [(0, z), (th, z), (th, t), (0, t)] if u else [(a, 0), (e, 0), (e, th), (a, th)], 9)
    if 'stone' in core:
        for k in range(7): a = q.uniform(0, 6.28); rock(hurt, (xc + math.cos(a) * rx * 1.02, q.uniform(-h, h) * .6, zc + math.sin(a) * rz), q.uniform(.12, .19), seed + k, (1.1, .9, .8), core, 7, 4, M=M)
    s.put(ok, id, kind, mat, bx, 'ok', hp=hp); s.put(hurt, id, kind, mat, bx, 'hurt', hp=hp)
def gable2(s, id, M, D, z0, pitch, out, inn, th=.16, cols=4, wins=(), doors=(), trim='white', seed=0, hp=None, winkw={}, make=None, mat='log', core='wood', drop=0):
    """Triangle above an end wall with windows and open doorways. doors: (centre, width, bottom, top)."""
    t = math.tan(rad(pitch)); f = lambda x: z0 + max(.02, min(x, D - x) * t - drop); holes = [(c - w / 2, c + w / 2, a, e) for c, w, a, e in (*wins, *doors)]; xs = [D * i / cols for i in range(cols + 1)]
    for i in range(1, cols):
        for a, e, *_ in holes:
            if a - .06 < xs[i] < e + .06 and abs(xs[i] - D / 2) > .01: xs[i] = a - .1 if xs[i] - a < e - xs[i] else e + .1
    for i in range(cols):
        if xs[i + 1] - xs[i] > .06: (make or panel)(s, f'{id}{i}', M, xs[i], xs[i + 1], z0, f, holes, out, inn, th, ends=(i == 0, i == cols - 1), seed=seed + i * 5, hp=hp, mat=mat, core=core)
    for i, (c, w, a, e) in enumerate(wins): window(s, f'{id}w{i}', M, c, w, a, e, th, trim or 'wood', **winkw)
    for i, (c, w, a, e) in enumerate(doors): opening(s, f'{id}d{i}', M, c, w, a, e, th, trim or 'wood', a <= z0 + .02)
def opening(s, id, M, x, w, z0, z1, th, trim='white', door=True):
    """Lined opening without glass or door."""
    f = MB(); H = z1 - z0
    for y in (-th / 2 - .012, th / 2 + .012):
        for sx in (-1, 1): f.box((x + sx * (w / 2 + .05), y, z0 + H / 2), (.12, .03, H + .02), trim, ch=.005, M=M)
        f.box((x, y, z1 + .05), (w + .24, .034, .12), trim, ch=.005, M=M)
        if not door: f.box((x, y, z0 - .04), (w + .24, .034, .1), trim, ch=.005, M=M)
    for sx in (-1, 1): f.box((x + sx * (w / 2 + .005), 0, z0 + H / 2), (.05, th - .004, H), trim, M=M)
    f.box((x, 0, z1 + .005), (w + .06, th - .006, .05), trim, M=M)
    if not door: f.box((x, 0, z0 - .005), (w + .06, th - .006, .05), trim, M=M)
    s.put(f, id, 'window', 'wood', [mbox(M, (x, 0, z0 + H / 2), (w / 2, th / 2, H / 2))], ghost=True)
# ------------------------------------------------------------------ what a house stands on
def foot(b, x0, x1, y0, y1, F, mat='fieldstone', out=.07, deep=.9, ledge=.16):
    """Stone foot round a rectangle; returns its collision box."""
    P = [(x0 - out, y0 - out), (x1 + out, y0 - out), (x1 + out, y1 + out), (x0 - out, y1 + out)]; Q = [(x0 + ledge, y0 + ledge), (x1 - ledge, y0 + ledge), (x1 - ledge, y1 - ledge), (x0 + ledge, y1 - ledge)]
    for i in range(4): p, q, r, t = P[i], P[(i + 1) % 4], Q[(i + 1) % 4], Q[i]; l = math.dist(p, q); quad(b, [(*p, -deep), (*q, -deep), (*q, F), (*p, F)], mat, None, [(0, -deep), (l, -deep), (l, F), (0, F)]); quad(b, [(*p, F), (*q, F), (*r, F), (*t, F)], mat, None, [(0, 0), (l, 0), (l, .2), (0, .2)])
    return box((x0 + x1) / 2, (y0 + y1) / 2, (F - deep) / 2 - .005, (x1 - x0) / 2 + out, (y1 - y0) / 2 + out, (F + deep) / 2 - .005)
def steps(b, M, x, w, F, n, mat='granite', y=0, run=.3, under=.35):
    """Outside steps down from height F in front of a doorway (M = frame of the wall, outside is -y). Returns collision boxes."""
    B = []
    for i in range(n): h = F * (n - i) / (n + 1); b.box((x, y - run * (i + .5), (h - under) / 2), (w, run + .02, h + under), mat, ch=.014, grain=0, M=M); B.append(mbox(M, (x, y - run * (i + .5), (h - under) / 2), (w / 2, run / 2 + .01, (h + under) / 2)))
    return B
def lace(b, M, L, z, pitch, side, mat='white', size=.15):
    """Carved edge hanging under a sloping gable board: a row of pointed boards. M: x along the wall."""
    t = math.tan(rad(pitch)); n = int(L / size)
    for i in range(n):
        x = (i + .5) * L / n; Z = z + x * t; X = x if side > 0 else -x; w = size * .43; v = [(X - w, 0, Z + .02), (X + w, 0, Z + .02), (X + w, 0, Z - .07), (X, 0, Z - .17), (X - w, 0, Z - .07)]; b.add(v + [(p[0], .02, p[2]) for p in v], [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)], [[(p[2], p[0]) for p in v[::-1]], [(p[2], p[0]) for p in v]], mat, False, M)
def crown(b, M, x, w, z, th, mat='white', style=0):
    """Carved head above a window, on the outside."""
    y = -th / 2 - .03; b.box((x, y - .02, z + .12), (w + .34, .1, .05), mat, ch=.01, M=M)
    if style == 0: b.add([(x - w / 2 - .14, y, z + .14), (x + w / 2 + .14, y, z + .14), (x, y, z + .4)], [(0, 1, 2)], [[(0, 0), (w, 0), (w / 2, .3)]], mat, False, M); [b.box((x + sg * (w / 4 + .07), y - .012, z + .275), (math.hypot(w / 2 + .16, .28), .05, .05), mat, (0, -sg * -math.degrees(math.atan2(.27, w / 2 + .14)), 0), M=M) for sg in (-1, 1)]
    else: b.box((x, y, z + .2), (w + .1, .03, .12), mat, M=M); [b.box((x + (k - 2) * w / 4.6, y - .012, z + .2), (.07, .03, .07), mat, (0, 45, 0), M=M) for k in range(5)]
# ------------------------------------------------------------------ furniture
def curtains(s, id, M, th, wins, mat='linen'):
    """Drawn aside, on the inside of windows (centre, width, z0, z1)."""
    for i, (c, w, a, e) in enumerate(wins):
        b = MB(); y = th / 2 + .07; b.tube([(c - w / 2 - .2, y, e + .1), (c + w / 2 + .2, y, e + .1)], .011, 'brass', 6, M=M)
        for sg in (-1, 1):
            x0 = c + sg * (w / 2 + .14); v = [(x0 - sg * k * .055 * (1 + .25 * math.sin(r * 1.4)), y + (.028 if k % 2 else -.012), e + .1 - (e - a + .22) * r / 4) for r in range(5) for k in range(8)]; F = [(r * 8 + k, r * 8 + k + 1, r * 8 + 9 + k, r * 8 + 8 + k) for r in range(4) for k in range(7)]
            for g in (F, [q[::-1] for q in F]): b.add(v, g, [[(p % 8 * .06, p // 8 * .3) for p in q] for q in g], mat, True, M)
        s.put(b, f'{id}{i}', 'window', 'canvas', [mbox(M, (c, 0, (a + e) / 2), (w / 2, th / 2, (e - a) / 2))], inner=True, ghost=True)
def cupboard(s, id, x, y, z, rz=0, w=1.1, h=2.0, mat='tealv', hang=0):
    b = MB(); M = T(x, y, z, rz=rz); b.box((0, 0, h * .22 + .04), (w, .46, h * .44), mat, ch=.008, grain=2, M=M); b.box((0, .06, h * .72), (w - .04, .32, h * .52), mat, ch=.008, grain=2, M=M); b.box((0, -.01, h * .45 + .03), (w + .05, .5, .035), 'darkwood', ch=.008, M=M); b.box((0, .05, h - .0), (w + .06, .4, .06), mat, ch=.012, M=M)
    for sg in (-1, 1):
        b.box((sg * w / 4, -.236, h * .22 + .04), (w / 2 - .06, .016, h * .36), mat, ch=.006, grain=2, M=M); b.box((sg * w / 4, -.105, h * .72), (w / 2 - .06, .016, h * .44), mat, ch=.006, grain=2, M=M); b.sphere((sg * .05, -.255, h * .24), .016, 'brass', 8, 6, M=M); b.sphere((sg * .05, -.125, h * .7), .016, 'brass', 8, 6, M=M)
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, .02, h / 2), (w / 2, .22, h / 2))], inner=True, hp=30)
def dresser(s, id, x, y, z, rz=0, w=1.1, mat='darkwood'):
    b = MB(); M = T(x, y, z, rz=rz); b.box((0, 0, .45), (w, .46, .8), mat, ch=.01, M=M); b.box((0, 0, .87), (w + .06, .5, .035), mat, ch=.01, M=M)
    for k in range(3): b.box((0, -.235, .22 + k * .245), (w - .08, .02, .215), mat, ch=.008, M=M); [b.sphere((sg * w * .28, -.255, .22 + k * .245), .018, 'brass', 8, 6, M=M) for sg in (-1, 1)]
    for sx in (-1, 1): b.box((sx * (w / 2 - .06), 0, .03), (.07, .4, .06), mat, M=M)
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .44), (w / 2, .24, .44))], inner=True, hp=26)
def rocker(s, id, x, y, z, rz=0):
    b = MB(); M = T(x, y, z, rz=rz); m = 'darkwood'
    for sx in (-1, 1): b.tube([(sx * .27, -.55, .1), (sx * .27, -.25, .025), (sx * .27, .15, .02), (sx * .27, .5, .07), (sx * .27, .72, .17)], .022, m, 6, M=M); [b.tube([(sx * .27, y0, .04), (sx * .25, y1, z1)], .018, m, 6, M=M) for y0, y1, z1 in ((-.26, -.22, .66), (.22, .24, .44))]; b.tube([(sx * .25, .22, .42), (sx * .25, .46, 1.18)], .02, m, 6, M=M); b.tube([(sx * .26, -.26, .66), (sx * .26, .28, .68)], .022, m, 6, M=M)
    b.box((0, 0, .42), (.52, .48, .035), m, (4, 0, 0), ch=.01, M=M); b.box((0, .455, 1.16), (.56, .03, .12), m, (-17, 0, 0), ch=.01, M=M); [b.tube([(k * .085, .235, .44), (k * .085, .44, 1.12)], .011, m, 5, M=M) for k in range(-2, 3)]
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, .05, .35), (.28, .35, .33))], inner=True, hp=8)
def tallclock(s, id, x, y, z, rz=0):
    b = MB(); M = T(x, y, z, rz=rz); m = 'darkwood'; b.box((0, 0, .3), (.44, .28, .6), m, ch=.012, M=M); b.box((0, .02, 1.05), (.32, .22, .95), m, ch=.01, M=M); b.box((0, 0, 1.75), (.44, .28, .48), m, ch=.012, M=M); b.box((0, 0, 2.02), (.5, .32, .06), m, ch=.02, M=M); sign(b, SIGN['clock'], (0, -.143, 1.75), .34, .34, M); b.box((0, -.095, 1.05), (.2, .01, .7), 'dark', M=M); b.tube([(0, -.105, 1.3), (0, -.105, .95)], .005, 'brass', 5, M=M); b.lathe([(0, 0), (.045, .004), (0, .012)], 'brass', 12, M=M @ T(0, -.104, .93, rx=90)); s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, 1.02), (.22, .14, 1.02))], inner=True, hp=16)
def sofa(s, id, x, y, z, rz=0, w=1.8, mat='cloth'):
    b = MB(); M = T(x, y, z, rz=rz); b.box((0, 0, .3), (w, .66, .16), mat, ch=.05, M=M); b.box((0, .3, .66), (w, .14, .62), mat, (-7, 0, 0), ch=.05, M=M); b.box((0, .37, .98), (w + .04, .06, .08), 'darkwood', ch=.02, M=M)
    for sx in (-1, 1): b.box((sx * (w / 2 + .03), 0, .42), (.09, .7, .4), 'darkwood', ch=.02, M=M); [b.box((sx * (w / 2 - .02), k * .28, .11), (.06, .06, .22), 'darkwood', M=M) for k in (-1, 1)]
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .2), (w / 2 + .05, .34, .2)), mbox(M, (0, .3, .65), (w / 2, .07, .33))], inner=True, hp=24)
def roundstove(s, id, x, y, z, h, r=.36, face=0, mat='tinwhite'):
    """Round iron-clad stove that reaches up to the ceiling."""
    b = MB(); M = T(x, y, z, rz=face); b.lathe([(r + .05, 0), (r + .05, .1), (r, .13), (r, h - .16), (r + .045, h - .12), (r + .045, h - .04), (r - .02, h)], mat, 22, M=M); [b.lathe([(r + .002, k), (r + .014, k + .012), (r + .002, k + .024)], 'brass', 22, M=M) for k in (h * .33, h * .62)]
    b.box((0, -r - .0, .42), (.3, .07, .26), 'iron', ch=.012, M=M); b.box((0, -r - .0, .2), (.26, .06, .1), 'iron', ch=.01, M=M); b.sphere((.1, -r - .05, .42), .016, 'brass', 8, 6, M=M); s.put(b, id, 'chimney', 'brick', [mbox(M, (0, 0, h / 2), (r * .86, r * .86, h / 2))], hp=420)
def loom(s, id, x, y, z, rz=0):
    b = MB(); M = T(x, y, z, rz=rz); m = 'furniture'
    for sx in (-1, 1): [b.box((sx * .75, sy * .62, .78), (.08, .08, 1.56), m, M=M) for sy in (-1, 1)]; b.box((sx * .75, 0, 1.52), (.07, 1.3, .08), m, M=M); b.box((sx * .75, 0, .35), (.06, 1.24, .08), m, M=M)
    for y0, z0, r in ((-.62, .74, .05), (.62, .82, .06), (-.3, .3, .05)): b.tube([(-.75, y0, z0), (.75, y0, z0)], r, m, 8, M=M)
    quad(b, [(-.5, -.62, .795), (.5, -.62, .795), (.5, -.1, .81), (-.5, -.1, .81)], 'rug', M, [(0, 0), (0, 1), (.5, 1), (.5, 0)]); quad(b, [(-.5, -.1, .8), (-.5, -.62, .785), (.5, -.62, .785), (.5, -.1, .8)], 'rug', M); quad(b, [(-.5, -.1, .81), (.5, -.1, .81), (.5, .62, .88), (-.5, .62, .88)], 'linen', M); quad(b, [(-.5, .62, .87), (.5, .62, .87), (.5, -.1, .8), (-.5, -.1, .8)], 'linen', M)
    for k in (0, 1): b.box((0, .1 + k * .1, .95), (1.1, .02, .36), 'linen', M=M); b.box((0, .1 + k * .1, 1.14), (1.2, .03, .03), m, M=M)
    b.box((0, -.12, .98), (1.25, .05, .12), m, M=M); b.box((0, -.12, 1.5), (1.45, .05, .06), m, M=M); b.box((0, -1.0, .5), (1.2, .26, .04), m, M=M); [b.box((sx * .5, -1.0, .25), (.05, .24, .48), m, M=M) for sx in (-1, 1)]
    s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .6), (.79, .66, .6))], inner=True, hp=34)
def sack(b, x, y, z, seed=0, h=.72, r=.24, rz=0, lie=False, M=None, mat='burlap', print_=False):
    """Full grain sack, standing or lying."""
    q = random.Random(seed); A = (M or I4) @ (T(x, y, z, rz=rz) if not lie else T(x, y, z + r * .72, ry=90, rz=rz) @ T(0, 0, -h / 2)); R = []
    for t, k in ((0, .72), (.06, .96), (.3, 1.06), (.6, 1.0), (.82, .84), (.9, .3), (.94, .24), (1.02, .42)): R.append([((abs(math.cos(a)) ** .75 * (1 if math.cos(a) > 0 else -1)) * r * k * (1.12 + .04 * math.sin(a * 3 + seed + t * 5)), (abs(math.sin(a)) ** .75 * (1 if math.sin(a) > 0 else -1)) * r * k * (.8 + .05 * math.sin(a * 2 + seed)), t * h) for a in np.linspace(0, 6.2832, 13)[:-1]])
    b.loft(R, mat, True, True, A); b.lathe([(r * .3, 0), (r * .33, .012), (r * .3, .024)], 'wood', 8, M=A @ T(0, 0, h * .895))
    if print_: sign2(b, 'sack', (0, -r * .895, h * .46), r * 1.3, r * .36, A)
def milkcan(b, M, h=.62, mat='tinwhite'):
    b.lathe([(0, 0), (.16, 0), (.17, .02), (.17, h * .62), (.1, h * .8), (.095, h * .9), (.12, h * .93), (.12, h * .97), (.03, h), (0, h)], mat, 16, M=M); [b.tube([(sx * .15, 0, h * .66), (sx * .2, 0, h * .7), (sx * .2, 0, h * .8), (sx * .11, 0, h * .84)], .011, mat, 5, M=M) for sx in (-1, 1)]
def trunk(s, id, x, y, z, rz=0, w=1.0, mat='brown', hp=24):
    b = MB(); M = T(x, y, z, rz=rz); b.box((0, 0, .23), (w, .52, .46), mat, ch=.012, M=M); b.loft([[(sx * w / 2, math.cos(a) * -.27, .46 + math.sin(a) * .14) for a in np.linspace(0, math.pi, 7)] for sx in (-1, 1)], mat, True, True, M, closed=False); [b.box((k * w * .36, -.266, .3), (.05, .012, .42), 'iron', M=M) for k in (-1, 1)]; b.box((0, -.272, .4), (.1, .02, .12), 'iron', ch=.004, M=M); s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, .28), (w / 2, .26, .29))], inner=True, hp=hp)
def goods(s, id, items, inner=True, hp=30):
    """Sacks, barrels and boxes standing together: (kind, x, y, z, seed)."""
    b = MB(); B = []
    for k, x, y, z, q in items:
        if k == 'sack': sack(b, x, y, z, q, rz=q * 40, print_=q % 2 == 0); B.append(box(x, y, z + .32, .24, .2, .32))
        elif k == 'lay': sack(b, x, y, z, q, lie=True, rz=q * 7 % 20 - 10); B.append(box(x, y, z + .17, .34, .2, .17))
        elif k == 'can': milkcan(b, T(x, y, z)); B.append(box(x, y, z + .31, .15, .15, .31))
        elif k == 'tub': b.lathe([(0, 0), (.24, 0), (.3, .32), (.25, .64), (.23, .61), (0, .61)], 'lumber', 14, M=T(x, y, z)); [b.lathe([(.27, 0), (.292, .02), (.28, .05)], 'iron', 14, M=T(x, y, z + .64 * e)) for e in (.15, .74)]; B.append(box(x, y, z + .32, .24, .24, .32))
        elif k == 'barrel':  # full-sized cask with iron hoops
            b.lathe([(0, .03), (.24, .03), (.25, 0), (.27, 0), (.315, .28), (.325, .45), (.315, .62), (.27, .9), (.25, .9), (.24, .86), (0, .86)], 'oldcut', 16, M=T(x, y, z, rz=q * 31)); [b.lathe([(r - .01, h), (r + .008, h + .01), (r + .008, h + .05), (r - .01, h + .06)], 'iron', 16, M=T(x, y, z)) for h, r in ((.08, .287), (.24, .31), (.6, .317), (.76, .296))]; B.append(box(x, y, z + .45, .27, .27, .45))
        elif k == 'crate':  # big transport box
            M = T(x, y, z, rz=q * 13 % 16 - 8); b.box((0, 0, .42), (1.05, .8, .8), 'lumber', ch=.008, M=M); [b.box((sx * .47, sy * .405, .42), (.1, .03, .84), 'wood', M=M) for sx in (-1, 1) for sy in (-1, 1)]; [b.box((0, sy * .407, h), (1.06, .03, .1), 'wood', M=M) for sy in (-1, 1) for h in (.06, .78)]; B.append(mbox(M, (0, 0, .42), (.53, .41, .42)))
        elif k == 'box': M = T(x, y, z, rz=q * 17 % 30 - 15); b.box((0, 0, .24), (.7, .46, .48), 'cutwood', ch=.008, M=M); [b.box((sx * .27, 0, .24), (.07, .48, .5), 'wood', M=M) for sx in (-1, 1)]; B.append(mbox(M, (0, 0, .24), (.35, .23, .24)))
    s.put(b, id, 'panel', 'wood', B, inner=inner, hp=hp)
def knee(s, id, D, fl, z, pitch, runs, h=.2, n=3.1, mat='planks'):
    """Low boards along the eaves of an attic, from the floor `fl` up into the roof that starts at height `z`: they close the last sharp corner, where sunlight creeps in. runs: (side −1/1, x0, x1)."""
    t = math.tan(rad(pitch)); y = D / 2 - (fl + h - z - .075) / t; k = 0
    for sy, x0, x1 in runs:
        m = max(1, round((x1 - x0) / n)); w = (x1 - x0) / m
        for i in range(m): b = MB(); b.box((x0 + w * (i + .5), sy * (y + .012), fl + h / 2 + .01), (w - .004, .024, h + .05), mat, grain=0); s.put(b, f'{id}{k}', 'panel', 'wood', [box(x0 + w * (i + .5), sy * (y + .012), fl + h / 2, w / 2, .02, h / 2)], inner=True, hp=25); k += 1


def hoops(s, b, id, mat='wood', step=2.4, kind='window', hp=None, ghost=True):
    """Bands, eaves and window heads that run round a whole house, cut into short pieces so each one falls with the wall that carries it."""
    par = list(range(len(b.v)))
    def root(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for f in b.f: [par.__setitem__(root(i), root(f[0])) for i in f[1:]]
    ext = {}
    for i, v in enumerate(b.v): e = ext.setdefault(root(i), [list(v), list(v)]); e[0] = [min(p, q) for p, q in zip(e[0], v)]; e[1] = [max(p, q) for p, q in zip(e[1], v)]
    def cut(poly, ax, at, sgn):
        o = []
        for i, (p, t) in enumerate(poly):
            q, u = poly[(i + 1) % len(poly)]; d, g = (p[ax] - at) * sgn, (q[ax] - at) * sgn
            if d >= 0: o.append((p, t))
            if d * g < 0: k = d / (d - g); o.append((tuple(x + (y - x) * k for x, y in zip(p, q)), tuple(x + (y - x) * k for x, y in zip(t, u))))
        return o
    cells = {}
    for f, uv, m, sm in zip(b.f, b.uv, b.m, b.sm):
        lo, hi = ext[root(f[0])]; parts = [([(tuple(b.v[i]), tuple(t)) for i, t in zip(f, uv)], ())]
        for ax in (0, 1):
            n = max(1, round((hi[ax] - lo[ax]) / step)); new = []
            for poly, key in parts:
                for k in range(n):
                    q = poly
                    if k > 0: q = cut(q, ax, lo[ax] + (hi[ax] - lo[ax]) * k / n, 1)
                    if k < n - 1 and len(q) > 2: q = cut(q, ax, lo[ax] + (hi[ax] - lo[ax]) * (k + 1) / n, -1)
                    if len(q) > 2: new.append((q, (*key, k, round(lo[ax] + (hi[ax] - lo[ax]) * (k + .5) / n, 1))))
            parts = new
        for poly, key in parts: cells.setdefault((*key, round((lo[2] + hi[2]) / 2, 1)), MB()).add([p for p, _ in poly], [tuple(range(len(poly)))], [[t for _, t in poly]], b.names[m], sm)
    for i, (key, c) in enumerate(sorted(cells.items())): lo = [min(v[a] for v in c.v) for a in range(3)]; hi = [max(v[a] for v in c.v) for a in range(3)]; s.put(c, f'{id}{i}', kind, mat, [box(*[(p + q) / 2 for p, q in zip(lo, hi)], *[max(.02, (q - p) / 2) for p, q in zip(lo, hi)])], ghost=ghost, hp=hp)
