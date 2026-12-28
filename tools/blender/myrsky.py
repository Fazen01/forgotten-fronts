"""Things of the storm map: board fences, walls of snow blocks, ice, a barge frozen in, a crashed Junkers, a cargo glider, the broken bridge, signs. Pack: tools/blender/build.sh myrsky.py <names>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from koneet import *
HK = {'cholm': (0, 0, 512, 160), 'holm': (512, 0, 1024, 160), 'platz': (0, 160, 512, 240), 'bruecke': (512, 160, 1024, 240), 'gef': (0, 240, 512, 320), 'stand': (512, 240, 1024, 320), 'achtung': (0, 320, 512, 448), 'miny': (512, 320, 1024, 448), 'zerno': (0, 448, 768, 576), 'magazin': (768, 448, 1024, 576), 'kolhoz': (0, 576, 768, 704), 'days': (768, 576, 1024, 704), 'okt': (0, 704, 512, 768), 'nab': (512, 704, 1024, 768), 'can': (0, 768, 512, 1024), 'chalk': (512, 768, 768, 1024), 'plan': (768, 768, 1024, 1024)}
def hk(b, k, c, w, h, M=None): sign(b, HK[k], c, w, h, M, 'holmk')
def frost(b, x0, x1, y0, y1, z, th=.07, M=None, seed=0):
    """Snow on a narrow edge: five faces only."""
    if SUMMER: return
    a = .5 + .5 * nz(x0 * 2 + seed, y0 * 3); q = th * (.75 + .5 * a); e = .012; P = [(x0 - e, y0 - e, z - .01), (x1 + e, y0 - e, z - .01), (x1 + e, y1 + e, z - .01), (x0 - e, y1 + e, z - .01)]; i = min(x1 - x0, y1 - y0) * .22; Q = [(x0 + i, y0 + i, z + q), (x1 - i, y0 + i, z + q), (x1 - i, y1 - i, z + q), (x0 + i, y1 - i, z + q)]; F_ = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]; v = P + Q; b.add(v, F_, [[(v[k][0], v[k][1] + v[k][2]) for k in f] for f in F_], 'snowcap', True, M)
def snowover(b, base, t, x0, x1, y0, y1, step=.36, M=None, mat='snowcap'):
    """Patches of snow on a surface: base(x, y) = its height, t(x, y) = how thick the snow lies, none where it is below zero. The edge follows the line where it runs out."""
    if SUMMER and mat == 'snowcap': return
    nx, ny = max(2, round((x1 - x0) / step)), max(2, round((y1 - y0) / step)); X = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]; Y = [y0 + (y1 - y0) * j / ny for j in range(ny + 1)]; K = [[t(x, y) for y in Y] for x in X]; v, F_, at = [], [], {}
    def vert(key, x, y, h):
        if key not in at: at[key] = len(v); v.append((x, y, base(x, y) + max(.006, h)))
        return at[key]
    for i in range(nx):
        for j in range(ny):
            c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; f = []
            for q in range(4):
                (a, e), (c_, d) = c[q], c[(q + 1) % 4]; h0, h1 = K[a][e], K[c_][d]
                if h0 > 0: f.append(vert((a, e), X[a], Y[e], h0))
                if (h0 > 0) != (h1 > 0): u = h0 / (h0 - h1); u = min(.97, max(.03, u)); f.append(vert(tuple(sorted(((a, e), (c_, d)))), X[a] + (X[c_] - X[a]) * u, Y[e] + (Y[d] - Y[e]) * u, 0))
            if len(f) > 2: F_.append(tuple(f))
    F_ and b.add(v, F_, [[(v[k][0], v[k][1]) for k in f] for f in F_], mat, True, M)
def slab(b, pts, z0, z1, mat, M=None, under=None):
    """Upright board from its outline: front, back and all edges. pts = (x, z) round the outline, y from z0 to z1."""
    n = len(pts); v = [(x, z0, z) for x, z in pts] + [(x, z1, z) for x, z in pts]; F_ = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]; b.add(v, F_, [[(p[2], p[0]) for p in pp] if k < 2 else [(0, 0), (0, .04), (.3, .04), (.3, 0)] for k, pp in ((k, [v[q] for q in f]) for k, f in enumerate(F_))], mat, False, M)
# ------------------------------------------------------------------ board fence, 3 m
def zab(name, seed, gone=(), broken=(), lean=0):
    """Boards on two rails, higher than a man, weathered grey, no two of the same height."""
    s = Set(name); q = random.Random(seed); n = 17; L = 3.0; w = L / n; M = T(0, 0, 0, rx=lean)
    for part in range(3):
        b = MB(); ks = [k for k in range(n) if int(k * 3 / n) == part and k not in gone]
        for k in ks:
            x = -L / 2 + (k + .5) * w; h = 1.92 + q.uniform(-.07, .06); a = q.uniform(-.006, .006); g = w / 2 - .007
            if k in broken: h = q.uniform(.5, 1.2); top = [(x + g, h), (x + g * .3, h + q.uniform(.08, .25)), (x - g * .4, h - .06), (x - g, h + q.uniform(.02, .16))]
            else: top = [(x + g + a, h), (x - g + a, h + q.uniform(-.015, .015))]
            slab(b, [(x - g, -.25), (x + g, -.25), *top], -.013 + q.uniform(-.006, .006), .013, 'oldcut' if k % 5 else 'greyv', M); k in broken or frost(b, x - g, x + g, -.018, .018, h, .035, M, k)
        x0, x1 = -L / 2 + part * L / 3, -L / 2 + (part + 1) * L / 3; e = -L / 2 + ((ks[-1] + 1) if ks else 0) * w; [b.box(((x0 + x1) / 2, .045, z), (x1 - x0 + .02, .05, .1), 'oldcut', ch=.0, grain=0, M=M) for z in (.42, 1.5)]; frost(b, x0, x1, .02, .07, 1.55, .04, M, part); hh = 1.0 if len([k for k in ks if k not in broken]) > 2 else .45
        s.put(b, f'p{part}', 'panel', 'wood', [mbox(M, ((x0 + x1) / 2, 0, hh - .05), (L / 6, .04, hh))], hp=26)
    b = MB(); [log(b, 'x', -.4, 1.72 + q.uniform(-.1, .1), (0, 0), .062, seed + i, mat='oldlog', seg=6, M=M @ T(x, .12, 0, ry=-90)) for i, x in enumerate((-1.02, .52))]; s.put(b, 'posts', 'panel', 'log', [mbox(M, (x, .12, .85), (.06, .06, .85)) for x in (-1.02, .52)], hp=90)
    b = MB(); drift(b, [(-1.5 + .3 * i, .02, 0, -1) for i in range(11)], .85, .26, seed); drift(b, [(1.5 - .3 * i, .0, 0, 1) for i in range(11)], .7, .2, seed + 3); s.put(b, 'snow', 'fixed', 'snow', [box(0, 0, .02, .1, .1, .02)], ghost=True); return s
def zabor(): return zab('zabor', 1)
def zabor_b(): return zab('zabor_b', 2, gone=(3, 9, 10), broken=(4, 14), lean=-2)
def zabor_c(): return zab('zabor_c', 3, gone=(7,), broken=(5, 6, 8, 9, 10, 11), lean=3)
# ------------------------------------------------------------------ walls of snow blocks
def snowblock(b, x, y, z, w, d, h, q, r=.06):
    """Block cut with a spade: edges worn round, faces not quite flat. The streaks in the snow lie level."""
    k = lambda: q.uniform(-.018, .018); rings = []
    for zz, o in ((0, r * .5), (r, 0), (h - r, 0), (h, r)):
        hw, hd = w / 2 - o, d / 2 - o; c = r if o == 0 else r * .6; rings.append([(x + sx * (hw - (c if m == s_ else 0)) + k() * .6, y + sy * (hd - (0 if m == s_ else c)) + k() * .6, z + zz + k() * .5) for sx, sy, s_ in ((-1, -1, 1), (1, -1, 0), (1, 1, 1), (-1, 1, 0)) for m in (0, 1)])
    v = [p for R_ in rings for p in R_]; n = 8; F_ = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [tuple(range(3 * n, 4 * n))]; b.add(v, F_, [[(v[i][2], v[i][0] + v[i][1]) if len(f) == 4 else (v[i][1], v[i][0]) for i in f] for f in F_], 'lumi', True)
def bank(name, H, seed, L=3.2, port=None):
    """A winter position: blocks cut with a spade and stacked, snow shovelled against them and over them, wetted and frozen into one thick rough bank. The blocks show only where the snow has come off. Glazed where water ran down, drifts against the foot. All one skin, worked out on a fine net. port: x of a hole to shoot through, under old boards."""
    s = Set(name); s.bare = lambda p, n: abs(p[0]) < .24 and n[0] * p[0] < -.02 and abs(n[0]) > .35 or abs(p[0]) < .03; q = random.Random(seed); rows = max(2, round(H / .43)); sm = lambda a, e, t: (lambda c: c * c * (3 - 2 * c))(min(1, max(0, (t - a) / (e - a)))); PX = (port - .36, port + .36) if port else (9, 9); PZ = (.88, 1.26); low = -.14
    n2 = lambda x, z, o: .6 * nz(x * 1.25 + o, z * 1.5 - o) + .4 * nz(x * 2.7 - o, z * 3.1 + o * 2)
    lay = {}  # joints between the blocks, for either side and every row; how far each block stands out
    for side in (-1, 1):
        for r in range(rows + 2):
            x = -L / 2 - q.uniform(.1, .6); c = [x]
            while x < L / 2 + .3: x += q.uniform(.52, .86); c.append(x)
            lay[side, r] = c, [q.uniform(-.015, .06) for _ in c]
    end = lambda x: math.sqrt(max(0, 1 - max(0, (abs(x) - L / 2 + .42) / .42) ** 2))  # 1 along the bank, 0 where it runs out
    def crest(x):
        c, h = lay[1, rows + 1]; k = max(g for g in range(len(c)) if c[g] <= x); e = min(x - c[k], c[k + 1] - x); return (H + .045 * nz(x * 1.5 + seed, 1) + .03 * nz(x * 5, seed) + (3.2 * h[k] - .10) * sm(.0, .1, e)) * (.42 + .58 * end(x) ** .75)
    def face(x, z, side):
        """How far the skin lies from the middle, and how much it is plain snow there (0 = a block shows)."""
        t = min(1, max(0, z / H)); w = .33 + (.42 * (1 - t) ** 1.7 if side < 0 else .09 * (1 - t)); zz = z + .03 * nz(x * 1.7 + side, seed); r = max(0, int(zz / .43)); c, h = lay[side, r]; k = max(g for g in range(len(c)) if c[g] <= x); e = min(x - c[k], c[k + 1] - x, zz - r * .43 if r else 1, (r + 1) * .43 - zz)
        cover = sm(-.12, .16, n2(x, z, seed + side * 3.3) + (.22 * (1 - 1.6 * t) if side < 0 else -.24 + .35 * max(0, .3 - t))); blk = 1.25 * h[k] * sm(.0, .06, e) - .075 * (1 - sm(.0, .06, e)); snow = .06 + .06 * n2(x * 1.3, z * 1.3, seed + 7) + .028 * nz(x * 7, z * 7)
        return w + blk * (1 - cover) + snow * cover + .012 * nz(x * 11, z * 9 + side), cover
    def lines(a, e, step, fix=()):
        out = [a]
        for g in [v for v in fix if a < v < e] + [e]: n = max(1, round((g - out[-1]) / step)); out += [out[-1] + (g - out[-1]) * (k + 1) / n for k in range(n - 1)] + [g]
        return out
    top = [(-.9, .35), (-.62, .78), (-.2, 1), (.2, 1.02), (.62, .8), (.9, .33)]
    for part in range(2):
        a, e = (-L / 2, 0) if part == 0 else (0, L / 2); b = MB(); hole = bool(port) and a <= port < e; X = lines(a, e, .13, [*PX, -L / 2 + .02, -L / 2 + .08, L / 2 - .08, L / 2 - .02]); Z = lines(low, H - .1, .125, [0, *PZ] if port else [0]); nzl = len(Z); G = []
        for x in X:
            k = (crest(x) - .1 - low) / (H - .1 - low); wob = -.03 * math.sin(x * 1.9 + seed); th = end(x) ** .7; col = []
            for side in (-1, 1):
                l = [(x, side * face(x, low + (z - low) * k, side)[0] * th + wob, low + (z - low) * k) for z in Z]; col.append(l if side < 0 else l[::-1])
            wt = (abs(col[0][-1][1] - wob), abs(col[1][0][1] - wob)); G.append(col[0] + [(x, f * wt[f > 0] + wob, crest(x) - .1 + .1 * u * (1 if th > .1 else 0)) for f, u in top] + col[1])
        n = len(G[0]); inside = lambda i, g: hole and PX[0] - .01 < (X[i] + X[i + 1]) / 2 < PX[1] + .01 and any(PZ[0] - .01 < (Z[k] + Z[k + 1]) / 2 < PZ[1] + .01 for k in [g if g < nzl - 1 else n - 2 - g if g > n - nzl - 1 else -1] if k >= 0)
        F_ = [(i * n + g, (i + 1) * n + g, (i + 1) * n + g + 1, i * n + g + 1) for i in range(len(X) - 1) for g in range(n - 1) if not inside(i, g)]; v = [p for c in G for p in c]; arc = []
        for c in G:
            l = [0.]
            for g in range(1, n): l.append(l[-1] + math.dist(c[g - 1], c[g]))
            arc += l
        uv = lambda F_, v: [[(v[g][0], arc[g] if g < len(arc) else v[g][1] + v[g][2]) for g in f] for f in F_]
        if hole:  # the walls of the hole
            i0, i1 = X.index(PX[0]), X.index(PX[1]); g0, g1 = Z.index(PZ[0]), Z.index(PZ[1]); m = len(v); mid = lambda i, g: tuple((G[i][g][c] + G[i][n - 1 - g][c]) / 2 + (0, 0, -.015)[c] for c in range(3)); loop = [(i, g0) for i in range(i0, i1)] + [(i1, g) for g in range(g0, g1)] + [(i, g1) for i in range(i1, i0, -1)] + [(i0, g) for g in range(g1, g0, -1)]; v += [mid(*w) for w in loop]
            for w, (i, g) in enumerate(loop): i_, g_ = loop[(w + 1) % len(loop)]; w_ = m + (w + 1) % len(loop); F_ += [(i * n + g, i_ * n + g_, w_, m + w), (m + w, w_, i_ * n + n - 1 - g_, i * n + n - 1 - g)]
        b.add(v, F_, uv(F_, v), 'lumi', True)
        i, o = (len(X) - 1, -1) if part == 0 else (0, 1); c = [(x, y, z) for x, y, z in G[i]]; m = sum(p[1] for p in c) / n  # what one sees when the other half has been shot away: an own skin, so that the seam is not shaded as an edge
        v = c + [(o * (.16 + .04 * nz(g * .7, seed)), m + (y - m) * .55, H * .45 + (z - H * .45) * .8) for g, (_, y, z) in enumerate(c)] + [(o * .12, m, H * .5)]; F_ = [f for g in range(n) for h in [(g + 1) % n] for f in ((g, h, n + h, n + g), (n + g, n + h, 2 * n))]; F_ = [f[::o] for f in F_]; b.add(v, F_, [[(v[g][1], v[g][2]) for g in f] for f in F_], 'lumi', True)
        for side in (-1, 1):  # ice: the same net, lying on the snow where water ran and under it elsewhere
            if (part + (side > 0) + seed) % 2: continue
            c, z0, w = q.uniform(a + .45, e - .45), q.uniform(.62, .8) * H, q.uniform(.34, .5); wet = lambda x, z: 1 - ((x - c) / w) ** 2 - (max(0, z - z0) / .22) ** 2 - (max(0, z0 - z) / (.75 * H * (.62 + .38 * math.sin(x * 9 + seed)))) ** 2 + .30 * nz(x * 5 + seed, z * 1.6)
            K = {}; vi = []; fi = []
            for i in range(len(X) - 1):
                for g in (range(nzl - 1) if side < 0 else range(n - nzl, n - 1)):
                    if inside(i, g): continue
                    cs = [(i, g), (i + 1, g), (i + 1, g + 1), (i, g + 1)]; ws = [wet(G[a_][g_][0], G[a_][g_][2]) for a_, g_ in cs]
                    if max(ws) <= 0: continue
                    for k_, u in zip(cs, ws):
                        if k_ not in K: P = G[k_[0]][k_[1]]; K[k_] = len(vi); vi.append((P[0], P[1] + side * max(-.02, min(.012, u * .05 - .002)), P[2]))
                    fi.append(tuple(K[k_] for k_ in cs))
            fi and b.add(vi, fi, [[(vi[g][0], vi[g][2]) for g in f] for f in fi], 'glaze', True)
        if hole:
            for k, (y, r) in enumerate(((-.33, 2.0), (-.15, -1.5), (.04, 1.0), (.22, -2.0))): b.box((port + .03 * (k % 2), y, PZ[1] + .012), (PX[1] - PX[0] + .34 + .09 * (k % 3), .175, .045), 'oldcut', (0, r * .5, r), ch=.006, grain=0)
        sg = 1 if part else -1; s.put(b, f'p{part}', 'panel', 'snow', [box(sg * L / 4, 0, H / 2, L / 4, .36, H / 2 + .02)], hp=130)
        b = MB(); r = random.Random(seed + part + 7); [rock(b, (sg * L / 4 + r.uniform(-.7, .7), y, (.66 if H > 1 else .46) * (1 - (y / .8) ** 2) * .9), r.uniform(.12, .24), k, (1.2, 1, .8), 'lumi', 6, 4) for k in range(8) for y in [r.uniform(-.72, .72)]]; grid(b, *((-.02, L / 2 + .15) if part else (-L / 2 - .15, .02)), -.82, .82, lambda X, Y: max(-.04, (.66 if H > 1 else .46) * (1 - ((abs(X) - .1) / 1.72) ** 4 if abs(X) > .1 else 1) * (1 - (Y / .8) ** 2) * (1 + .16 * nz(X * 2.3 + seed, Y * 2))) + .03 * nz(X * 6, Y * 6), 'lumi', 9, 8); s.put(b, f'h{part}', 'rubble', 'snow', [box(sg * L / 4, 0, .08, .7, .5, .12)])
    b = MB(); hi = .6 if H > 1 else .42; n = 24; ring = []
    for i in range(n): a = 2 * math.pi * i / n; c, d = math.cos(a), math.sin(a); k = lambda v, e: math.copysign(abs(v) ** e, v); g = (k(c, 1.35) / (L / 2), k(d, 1.35) / .5); l = math.hypot(*g) or 1; ring.append((k(c, .65) * (L / 2 - .2), k(d, .65) * (.30 if d > 0 else .46), g[0] / l, g[1] / l))
    drift(b, ring + ring[:1], 1.0, hi, seed, .55); s.put(b, 'snow', 'fixed', 'snow', [box(0, 0, .02, .1, .1, .02)], ghost=True); return s
def lumimuuri(): return bank('lumimuuri', 1.72, 11)
def lumimuuri_c(): return bank('lumimuuri_c', 1.72, 14, port=.62)
def lumimuuri_b(): return bank('lumimuuri_b', .86, 12)
# ------------------------------------------------------------------ ice pushed up by the frost
def ice(name, seed, parts):
    s = Set(name); q = random.Random(seed); b = MB(); B = []
    for x, y, rz, lean, w, h in parts:
        M = T(x, y, -.25, rz=rz) @ T(rx=-lean); t = .3; P = [(-w / 2, 0), (w / 2, 0), (w / 2 + q.uniform(-.2, .1), h * q.uniform(.6, .9)), (w * q.uniform(.0, .25), h + .25), (-w / 2 + q.uniform(-.05, .25), h * q.uniform(.65, .95))]; n = len(P); v = [(a, 0, c) for a, c in P] + [(a * .97, t, c * .97 + .02) for a, c in P]; F_ = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]; b.add(v, F_, [[(v[k][0] + v[k][1], v[k][2]) for k in f] for f in F_], 'jaa', False, M); B.append(mbox(M, (0, t / 2, h * .46), (w / 2 - .08, t / 2, h * .46))); m = M.to_3x3() @ V((0, 0, 1))
        for p0, p1 in ((P[4], P[3]), (P[3], P[2])):
            m_ = 4; L_ = [(p0[0] + (p1[0] - p0[0]) * k / m_, p0[1] + (p1[1] - p0[1]) * k / m_) for k in range(m_ + 1)]; w_ = [c_ for k, (u, z_) in enumerate(L_) for c_ in ((u, -.03, z_ - .05), (u, .02, z_ + .05 + .03 * (k % 2)), (u * .98, t - .02, z_ + .07 + .03 * (k % 2)), (u * .97, t + .04, z_ - .04))]; F2 = [(k * 4 + i, (k + 1) * 4 + i, (k + 1) * 4 + i + 1, k * 4 + i + 1) for k in range(m_) for i in range(3)]; b.add(w_, F2, [[(w_[g][0], w_[g][1] + w_[g][2]) for g in f] for f in F2], 'snowcap', True, M)
    r = random.Random(seed + 1); [rock(b, (r.uniform(-1.6, 1.6), r.uniform(-1, 1), .02), r.uniform(.1, .3), k, (1.3, 1, .6), 'jaa' if k % 2 else 'lumi', 6, 4) for k in range(9)]
    grid(b, -2.2, 2.2, -1.5, 1.5, lambda X, Y: -.05 + .38 * max(0, 1 - (X / 2.1) ** 2) * max(0, 1 - (Y / 1.4) ** 2) * (1 + .4 * nz(X * 2 + seed, Y * 2)), 'snowcap', 13, 10); s.put(b, 'p', 'fixed', 'ice', B); return s
def jaat(): return ice('jaat', 21, [(-1.0, .1, 8, 24, 1.7, 1.25), (.55, -.15, -14, 32, 1.8, 1.05), (1.5, .4, 30, 18, 1.1, .9), (-.2, .75, 175, 38, 1.5, .85)])
def jaat_b(): return ice('jaat_b', 22, [(-.7, 0, -10, 12, 2.0, 1.75), (.9, .1, 16, 20, 1.6, 1.45), (.1, .8, 190, 40, 1.8, .8)])
# ------------------------------------------------------------------ way marks and signs
def viitta():
    """Pole with a wisp of straw: in a snowstorm these show where the road is."""
    s = Set('viitta'); b = MB(); log(b, 'x', -.5, 2.15, (0, 0), .032, 5, mat='birch', seg=6, M=T(0, 0, 0, ry=-87)); q = random.Random(4); M = T(.093, 0, 1.78)
    for i in range(34):  # straw tied to the pole itself, not beside it: a fan above the string and a shorter one below
        a = i * 2.4 + q.uniform(-.3, .3); down = i % 3 == 0; r, l, w = q.uniform(.05, .17), q.uniform(.2, .34) * (-.75 if down else 1), .016; c, d = math.cos(a), math.sin(a); v = [(c * .035 - d * w, d * .035 + c * w, 0), (c * .035 + d * w, d * .035 - c * w, 0), (c * (r * .55 + .03) + d * w * .8, d * (r * .55 + .03) - c * w * .8, l * .6), (c * (r * .55 + .03) - d * w * .8, d * (r * .55 + .03) + c * w * .8, l * .6), (c * r * 1.15, d * r * 1.15, l * q.uniform(.8, 1))]; F_ = [(0, 1, 2, 3), (3, 2, 4), (3, 2, 1, 0), (4, 2, 3)]; b.add(v, F_, [[(v[g][2] * .4, g * .03) for g in f] for f in F_], 'hay', False, M)
    b.lathe([(.045, -.03), (.055, 0), (.045, .03)], 'burlap', 8, M=M); drift(b, [(.14 * math.cos(a), .14 * math.sin(a), math.cos(a), math.sin(a)) for a in np.linspace(0, 6.283, 9)], .35, .16, 2); s.put(b, 'p', 'panel', 'wood', [box(.055, 0, 1.05, .035, .035, 1.05)], hp=18); return s
def board(s, id, k, x, z, w, h, M=None, back='oldcut', y=-.075, hp=22): b = MB(); M = M or I4; b.box((x, y + .02, z), (w + .04, .03, h + .04), back, ch=.004, grain=0, M=M); hk(b, k, (x, y, z), w, h, M); frost(b, x - w / 2 - .02, x + w / 2 + .02, y, y + .04, z + h / 2 + .02, .06, M, z); s.put(b, id, 'panel', 'wood', [mbox(M, (x, y + .02, z), (w / 2, .03, h / 2))], hp=hp)
def post(s, id, x, h=2.4, r=.055, y=0, lean=0): b = MB(); log(b, 'x', -.5, h, (0, 0), r, int(x * 10) + 3, mat='oldlog', seg=7, M=T(x, y, 0, ry=-90 + lean)); frost(b, x - r, x + r, y - r, y + r, h, .08, None, x); drift(b, [(x + .1 * math.cos(a), y + .1 * math.sin(a), math.cos(a), math.sin(a)) for a in np.linspace(0, 6.283, 9)], .45, .2, 1); s.put(b, id, 'panel', 'log', [box(x, y, h / 2, r, r, h / 2)], hp=80)
def opaste_a(): s = Set('opaste_a'); [post(s, f'p{i}', x, 2.25) for i, x in enumerate((-.75, .75))]; board(s, 'b', 'cholm', 0, 1.8, 2.0, .625); return s
def opaste_b(): s = Set('opaste_b'); post(s, 'p', 0, 2.5, lean=3); [board(s, f'b{i}', k, x, z, 1.35, .21, T(0, 0, 0, rz=r)) for i, (k, x, z, r) in enumerate((('platz', .3, 2.2, 6), ('gef', .28, 1.92, -14), ('bruecke', -.3, 1.64, 10), ('stand', -.25, 1.36, -5)))]; return s
def opaste_c(): s = Set('opaste_c'); [post(s, f'p{i}', x, 2.25) for i, x in enumerate((-.75, .75))]; board(s, 'b', 'holm', 0, 1.8, 2.0, .625); return s
def opaste_d(): s = Set('opaste_d'); post(s, 'p', 0, 1.5); board(s, 'b', 'achtung', 0, 1.25, 1.1, .275); return s
def opaste_e(): s = Set('opaste_e'); post(s, 'p', 0, 1.4, lean=-5); board(s, 'b', 'miny', 0, 1.15, .95, .24); return s
def portti():
    """Gate of the collective farm: two tall posts and a board over the road."""
    s = Set('portti'); [post(s, f'p{i}', x, 4.3, .11) for i, x in enumerate((-3.4, 3.4))]; b = MB(); log(b, 'x', -3.9, 3.9, (0, 0), .09, 8, mat='oldlog', seg=7, M=T(0, 0, 4.22)); [strut(b, (sx * 3.4, 0, 3.3), (sx * 2.5, 0, 4.2), .09, .09, 'oldcut') for sx in (-1, 1)]; frost(b, -3.9, 3.9, -.09, .09, 4.3, .1); s.put(b, 'beam', 'beam', 'log', [box(0, 0, 4.22, 3.9, .09, .09)], hp=120); board(s, 'b', 'kolhoz', 0, 3.72, 4.6, .767, hp=60, y=-.1); [icicles(s, f'i{i}', x, 0, 4.12, 1.4, 5, i) for i, x in enumerate((-2.9, 2.9))]; return s
def icicles(s, id, x, y, z, L, n, seed, M=None, b=None):
    q = random.Random(seed); own = b is None; b = b or MB()
    for i in range(n): a = x + (q.random() - .5) * L; l = q.uniform(.12, .42); b.tube([(a, y, z + .02), (a + q.uniform(-.01, .01), y, z - l * .55), (a + q.uniform(-.015, .015), y, z - l)], [q.uniform(.014, .024), .009, .001], 'jaa', 5, caps=False, M=M)
    own and s.put(b, id, 'window', 'ice', [box(x, y, z - .15, L / 2, .03, .15)], ghost=True, hp=2)
def pylvas():
    """Street lamp on a wooden post. It has not burned since the summer."""
    s = Set('pylvas'); post(s, 'p', 0, 4.6, .085); b = MB(); b.tube([(0, 0, 4.35), (.5, 0, 4.62), (.95, 0, 4.58), (1.02, 0, 4.42)], .018, 'iron', 6); b.lathe([(.05, .02), (.09, -.02), (.26, -.12), (.255, -.13), (.05, -.04)], 'enamel', 12, M=T(1.02, 0, 4.42)); b.lathe([(.05, -.1), (.045, -.18), (0, -.2)], 'glass', 8, M=T(1.02, 0, 4.42)); pillow(b, .84, 1.2, -.16, .16, 4.39, .06); icicles(s, 'x', 1.02, 0, 4.3, .4, 4, 2, b=b); s.put(b, 'arm', 'panel', 'steel', [box(.6, 0, 4.5, .5, .06, .14)], hp=14); return s
# ------------------------------------------------------------------ supplies from the air
def cloth(b, x0, x1, y0, y1, f, mat, nx, ny, M=None, up=True): grid(b, x0, x1, y0, y1, f, mat, nx, ny, M=M); grid(b, x0, x1, y0, y1, lambda X, Y: f(X, Y) - .012, mat, nx, ny, flip=True, M=M)
def pommi(name, seed, shute=True):
    """Supply container with its parachute lying over the snow."""
    s = Set(name); q = random.Random(seed); M = T(0, 0, .2, rz=12) @ T(ry=84); b = MB(); r = .23; n = 14; R_ = [(r * .55, -.86), (r * .92, -.8), (r, -.7), (r, .62), (r * .9, .74), (r * .5, .8)]
    u0, v0 = 0, 0; v = [(a * math.cos(2 * math.pi * i / n), a * math.sin(2 * math.pi * i / n), z) for a, z in R_ for i in range(n)]; F_ = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(R_) - 1) for i in range(n)]; b.add(v, F_, [[((i + d) / n * .5, .25 * (1 - (R_[j + e][1] + .86) / 1.66)) for d, e in ((0, 0), (1, 0), (1, 1), (0, 1))] for j in range(len(R_) - 1) for i in range(n)], 'holmk', True, M); b.add([(r * .55 * math.cos(2 * math.pi * i / n), r * .55 * math.sin(2 * math.pi * i / n), -.86) for i in range(n)], [tuple(range(n))[::-1]], [[(math.cos(i), math.sin(i)) for i in range(n)]], 'iron', False, M); b.add([(r * .5 * math.cos(2 * math.pi * i / n), r * .5 * math.sin(2 * math.pi * i / n), .8) for i in range(n)], [tuple(range(n))], [[(math.cos(i), math.sin(i)) for i in range(n)]], 'iron', False, M); pillow(b, -.6, .55, -.12, .14, .4, .07, T(0, 0, 0, rz=12))
    s.put(b, 'can', 'panel', 'tin', [mbox(M, (0, 0, 0), (.2, .2, .8))], hp=160)
    if shute:
        b = MB(); f = lambda X, Y: .03 + max(0, .34 * math.exp(-((X - 2.6) ** 2 / 2.2 + (Y - .4) ** 2 / 1.6)) + .17 * nz(X * 1.6 + seed, Y * 1.6) * math.exp(-((X - 2.6) ** 2 + (Y - .4) ** 2) / 5) + .07 * math.sin(math.atan2(Y - .4, X - 2.6) * 9) * min(1, math.hypot(X - 2.6, Y - .4) / 1.6)); nx = 26; g = lambda i, j: (2.6 + math.cos(6.2832 * i / nx) * (.05 + 2.2 * j / 7) * (1 + .13 * math.sin(i * 2.4 + seed)), .4 + math.sin(6.2832 * i / nx) * (.05 + 1.85 * j / 7) * (1 + .13 * math.sin(i * 2.4 + seed)))
        v = [(*g(i, j), f(*g(i, j)) * (1 if j < 7 else .3)) for j in range(8) for i in range(nx)]; F_ = [(j * nx + i, (j + 1) * nx + i, (j + 1) * nx + (i + 1) % nx, j * nx + (i + 1) % nx) for j in range(7) for i in range(nx)]; b.add(v, F_, [[(v[k][0], v[k][1]) for k in f_] for f_ in F_], 'linen', True)
        [wire(b, (.75, .16, .22), (2.6 - 2.0 * math.cos(a), .4 + 1.6 * math.sin(a), .1), .06, .005, 5, 'linen') for a in np.linspace(-.9, .9, 7)]; s.put(b, 'silk', 'fixed', 'cloth', [box(2.6, .4, .05, .3, .3, .05)], ghost=True)
    return s
def sailio(): return pommi('sailio', 3)
def sailio_b(): return pommi('sailio_b', 6, False)
# ------------------------------------------------------------------ barge, frozen in for the winter
def proomu():
    """Wooden river barge, 16 m, open hold. The ice has broken both sides in the same place: one walks straight through."""
    s = Set('proomu'); q = random.Random(5); W, H = 2.45, 1.62; X0, X1 = -8.5, 7.2; hw = lambda x: W * (1 if x > -5.6 else max(.52, 1 - ((-5.6 - x) / 2.9) ** 2 * .48)); sides_ = []
    planks = 6
    for sy in (-1, 1):
        for i, (a, e) in enumerate(((-8.5, -6.6), (-6.6, -4.4), (-4.4, -2.0), (-2.0, .35), (.35, 2.55), (4.0, 5.6), (5.6, 7.2))):
            b = MB(); n = 3 if a < -5 else 1; xs = [a + (e - a) * k / n for k in range(n + 1)]; rag = (i == 4, i == 5)
            for j in range(planks):
                z0, z1 = -.25 + (H + .25) * j / planks, -.25 + (H + .25) * (j + 1) / planks - .012; l, r_ = (q.uniform(-.05, .5) if rag[1] else 0), (q.uniform(-.5, .3) if rag[0] else 0)
                for k in range(n):
                    x0, x1 = xs[k] + (l if k == 0 else 0), xs[k + 1] + (r_ if k == n - 1 else 0); p = lambda x, z, o=0: (x, sy * (hw(x) + .16 * (z / H) - o + (.012 if j % 2 else 0)), z); f = [p(x0, z0), p(x1, z0), p(x1, z1), p(x0, z1)]; g = [p(x0, z0, .11), p(x1, z0, .11), p(x1, z1, .11), p(x0, z1, .11)]; uv = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; o = sy > 0; quad(b, f[::-1] if o else f, 'tar2', None, uv[::-1] if o else uv, .8); quad(b, g if o else g[::-1], 'oldcut', None, uv if o else uv[::-1], .8); (j == planks - 1) and quad(b, [f[3], f[2], g[2], g[3]] if not o else [g[3], g[2], f[2], f[3]], 'oldcut', None, [(0, 0), (1, 0), (1, .1), (0, .1)], 1); [quad(b, c if sg * sy > 0 else c[::-1], 'splinter', None, [(0, 0), (.1, 0), (.1, .2), (0, .2)], 1) for sg, c, on in ((1, [f[1], g[1], g[2], f[2]], rag[0] and k == n - 1), (-1, [g[0], f[0], f[3], g[3]], rag[1] and k == 0)) if on]
            x = (a + e) / 2; [strut(b, (x_, sy * (hw(x_) - .16), .05), (x_, sy * (hw(x_) + .02), H + .06), .13, .1, 'oldcut') for x_ in ((a + .25, x + .35) if e - a > 1.7 else (x,))]; M = along((a, sy * (hw(a) + .02), H / 2), (e, sy * (hw(e) + .02), H / 2)); L = math.dist((a, hw(a)), (e, hw(e))); strut(b, (a, sy * (hw(a) + .1), H + .06), (e, sy * (hw(e) + .1), H + .06), .26, .09, 'oldcut'); T1 = along((a, sy * (hw(a) + .1), H + .1), (e, sy * (hw(e) + .1), H + .1)); frost(b, .0, L, -.13, .13, 0, .1, T1, i); s.put(b, f's{"ab"[sy > 0]}{i}', 'panel', 'log', [mbox(M, (L / 2, 0, 0), (L / 2, .13, H / 2 + .08))], hp=300)
    # bow (closed on one side), stern open; floor and beams
    b = MB(); n = 5; w0 = hw(X0)
    for j in range(planks): z0, z1 = -.25 + (H + .25) * j / planks, -.25 + (H + .25) * (j + 1) / planks - .012; b.box((X0 - .05, 0, (z0 + z1) / 2), (.1, 2 * w0 + .1, z1 - z0), 'tar2', grain=1)
    b.box((X0 - .05, 0, H + .08), (.3, 2 * w0 + .4, .1), 'oldcut', grain=1); log(b, 'x', -.3, 2.5, (0, 0), .12, 4, mat='oldlog', seg=8, M=T(X0 + .1, 0, 0, ry=-78)); s.put(b, 'bow', 'panel', 'log', [box(X0 - .05, 0, H / 2, .12, w0 + .05, H / 2 + .1)], hp=300)
    b = MB(); dk = 1.55
    for k in range(9): x = X0 + .15 + k * .3; b.box((x, 0, dk), (.285, 2 * hw(x) - .1, .06), 'oldcut', grain=1)
    pillow(b, X0 + .15, X0 + 2.7, -1.15, 1.2, dk + .02, .16, seed=4); b.lathe([(.16, 0), (.12, .06), (.1, .3), (.17, .36), (.17, .42), (0, .44)], 'iron', 10, M=T(X0 + .8, 0, dk + .03)); s.put(b, 'deck', 'panel', 'wood', [box(X0 + 1.4, 0, dk - .02, 1.3, hw(X0 + 1.4) - .15, .06)], hp=140)
    b = MB(); [b.box((x, 0, .02), (.24, 2 * hw(x) - .2, .16), 'oldcut', grain=1) for x in np.arange(-5.2, 7.2, 1.6)]
    for j in range(9): y = -2.1 + j * .525; e = 7.1 - (j * 37 % 5) * .3; quad(b, [(-7.2 if abs(y) < 1.2 else -5.4, y - .25, .12), (e, y - .25, .12), (e, y + .25, .12), (-7.2 if abs(y) < 1.2 else -5.4, y + .25, .12)], 'planks', None, [(-7, 0), (e, 0), (e, .5), (-7, .5)], .6)
    snowover(b, lambda X, Y: .12, lambda X, Y: -.05 + .3 * max(0, nz(X * .5 + 2, Y * .7 + 1)) + .5 * max(0, (abs(Y) - 1.5) / .85) ** 2 * (1 if not 2.4 < X < 4.1 else .1), -5.3, 7.3, -2.35, 2.35, .4); s.put(b, 'floor', 'fixed', 'wood', [box(-.2, 0, .02, 7.2, 2.3, .1)])
    b = MB(); [(b.box((x, 0, H - .06), (.2, 2 * W - .1, .16), 'oldcut', ch=.01, grain=1), frost(b, x - .1, x + .1, -W + .2, W - .2, H + .02, .08, None, x)) for x in (-4.4, 5.9)]; s.put(b, 'beams', 'beam', 'log', [box(x, 0, H - .06, .1, W - .1, .08) for x in (-4.4, 5.9)], hp=200)
    crates(s, 'cr', [(-3.6, 1.5, .1, 8, 0, 1.05), (-3.5, 1.45, .1 + .56, -14, 1, .8), (-.9, -1.55, .1, -5, 2, 1.0)] if False else []); b = MB(); [log(b, 'x', -1.3, 1.3 + .2 * (k % 3), (0, 0), .11, 30 + k, mat='pinebark', seg=7, M=T(-1.2, 1.35 + (k % 3) * .23 + (.11 if k > 2 else 0), .24 + (.2 if k > 2 else 0))) for k in range(5)]; pillow(b, -2.4, .1, 1.3, 2.0, .52, .1); s.put(b, 'logs', 'panel', 'log', [box(-1.2, 1.6, .3, 1.3, .4, .28)], hp=260); b = MB(); [sack(b, 1.0 + (k % 2) * .5, -1.7 + (k // 2) * .34, .1 + (.24 if k > 3 else 0), k, lie=True, rz=80 + 9 * k) for k in range(5)]; s.put(b, 'sacks', 'panel', 'sandbag', [box(1.25, -1.45, .3, .5, .45, .25)], hp=120)
    b = MB(); O = [(X0 + .2 + i * .5, -hw(X0 + .2 + i * .5) - .1, 0, -1) for i in range(22)]; drift(b, O, 1.3, .75, 4); drift(b, [(x, -y, 0, 1) for x, y, _, _ in O][::-1], 1.0, .5, 9); s.put(b, 'snow', 'fixed', 'snow', [box(0, 0, .02, .1, .1, .02)], ghost=True); return s
# ------------------------------------------------------------------ Junkers Ju 52, broken in two on the ice
JU = [(8.1, 1.00, .34, .36, .36, 1.0), (7.9, 1.0, .52, .52, .52, .95), (7.0, 1.02, .60, .60, .62, .8), (6.7, 1.05, .70, .70, .75, .62), (5.6, 1.1, .92, 1.06, .98, .5), (4.4, 1.12, .97, 1.05, 1.0, .42), (0, 1.12, .97, 1.05, 1.0, .42), (-3.6, 1.15, .93, 1.0, .96, .45), (-6.4, 1.32, .66, .74, .70, .55), (-9.2, 1.55, .32, .40, .36, .7), (-10.4, 1.62, .12, .2, .2, .8)]
def tube_(s, id, S, ya, ye, hole=None, torn=(0, 0), m=24, step=.45, M=None, floor=.14, ribs=.9, seed=0, hp=None):
    """Corrugated fuselage one can walk through: skin outside, frames and lining inside. hole = (side, y0, y1, top): the cargo door. torn: length of the teeth at both ends."""
    q = random.Random(seed); b = MB(); n = max(1, round((ya - ye) / step)); Y = [ya + (ye - ya) * i / n for i in range(n + 1)]
    if hole:
        for y in hole[1:3]: k = min(range(n + 1), key=lambda i: abs(Y[i] - y)); Y[k] = y
    R_ = []
    for i, y in enumerate(Y):
        r = ring(between(S, y), m)
        if i == 0 and torn[0]: r = [(x, yy + torn[0] * q.uniform(-.8, .35), z) for x, yy, z in r]
        if i == n and torn[1]: r = [(x, yy + torn[1] * q.uniform(-.35, .8), z) for x, yy, z in r]
        R_.append([(x, yy, max(z, .02)) for x, yy, z in r])
    I = [[(p[0] * .95, p[1], (p[2] - 1.12) * .95 + 1.12) for p in r] for r in R_]; v = [p for r in R_ for p in r]; w = [p for r in I for p in r]; Fo = {'corru': [], 'corrub': []}; Uo = {'corru': [], 'corrub': []}; Fi, Ui, Fe, Ue = [], [], [], []; per = 6.4
    def out(j, i): c = [(R_[j][i][k] + R_[j + 1][(i + 1) % m][k]) / 2 for k in range(3)]; return hole and c[0] * hole[0] > .55 and hole[1] > c[1] > hole[2] and floor < c[2] < hole[3]
    for j in range(n):
        for i in range(m):
            if out(j, i): continue
            i2 = (i + 1) % m; g = (j * m + i, (j + 1) * m + i, (j + 1) * m + i2, j * m + i2)[::-1]; a = 2 * math.pi * (i + .5) / m; mt = 'corru' if math.sin(a) > -.45 else 'corrub'; U = lambda g: [(-v[k][1], ((k % m) if not (i == m - 1 and k % m == 0) else m) / m * per) for k in g]; Fo[mt].append(g); Uo[mt].append(U(g)); Fi.append(g[::-1]); Ui.append(U(g[::-1]))
            for (jj, ii), e in (((j, i - 1), (0, 1)), ((j, i2), (3, 2)), ((j - 1, i), (0, 3)), ((j + 1, i), (1, 2))):
                on = (jj < 0 or jj >= n) or out(jj, ii % m)
                if on: A_, B_ = [(j * m + i, (j + 1) * m + i, (j + 1) * m + i2, j * m + i2)[k] for k in e]; Fe += [(A_, B_, B_ + len(v), A_ + len(v)), (A_, A_ + len(v), B_ + len(v), B_)]; Ue += [[(0, 0), (.4, 0), (.4, .05), (0, .05)]] * 2
    [Fo[k] and b.add(v, Fo[k], Uo[k], k, True, M) for k in Fo]; b.add(w, Fi, Ui, 'primer', True, M); b.add(v + w, Fe, Ue, 'alu', False, M)
    y = ya - .5  # frames
    while y > ye + .3:
        if not (hole and hole[1] + .05 > y > hole[2] - .05): P = [(x * .945, yy, max(floor, (z - 1.12) * .945 + 1.12)) for x, yy, z in ring(between(S, y), m)]; b.tube(P + [P[0]], .028, 'primer', 4, caps=False, M=M)
        y -= ribs
    [b.tube([(sx * between(S, y_)[2] * .93, y_, 1.55) for y_ in (ya - .3, (ya + ye) / 2, ye + .3)], .02, 'primer', 4, caps=False, M=M) for sx in (-1, 1) if not hole or hole[0] != sx]
    for k in range(5): x = -.72 + k * .36; quad(b, [(x - .17, ye + q.uniform(-.2, .3), floor), (x + .17, ye + q.uniform(-.2, .3), floor), (x + .17, ya - .1, floor), (x - .17, ya - .1, floor)], 'planks', M, [(0, 0), (0, .34), (ya - ye, .34), (ya - ye, 0)], .7)
    bx = [mbox(M or I4, (0, (ya + ye) / 2, floor / 2 - .06), (.86, (ya - ye) / 2, floor / 2 + .06)), mbox(M or I4, (0, (ya + ye) / 2, 2.17), (.8, (ya - ye) / 2, .05))]
    for sx in (-1, 1):
        runs = [(ya, hole[1]), (hole[2], ye)] if hole and hole[0] == sx else [(ya, ye)]
        for a, e in runs:
            for k in range(max(1, round((a - e) / 1.6))): c0 = a + (e - a) * k / max(1, round((a - e) / 1.6)); c1 = a + (e - a) * (k + 1) / max(1, round((a - e) / 1.6)); bx.append(mbox(M or I4, (sx * (between(S, (c0 + c1) / 2)[2] - .03), (c0 + c1) / 2, 1.15), (.05, abs(c0 - c1) / 2, 1.05)))
    s.put(b, id, 'fixed', 'tin', bx); return R_
def snowline(b, S, ya, ye, M=None, w=.55, th=.14, seed=0):
    """Snow along the top of the fuselage."""
    n = max(4, round((ya - ye) / .5)); v = []; c = 7
    for i in range(n + 1):
        y = ya + (ye - ya) * i / n; s_ = between(S, y); e = min(1, min(i, n - i) / 1.5 + .12)
        for k in range(c): t = -1 + 2 * k / (c - 1); x = t * w * s_[2] / .95 * (.7 + .3 * e) + .03 * nz(y * 3 + k, seed); z0 = s_[1] + s_[3] * max(0, 1 - min(1, abs(x) / s_[2]) ** (2 / s_[5])) ** (s_[5] / 2); v.append((x, y, z0 - .015 + th * e * max(0, 1 - t * t) ** .6 * (1 + .4 * nz(y * 1.7 + seed, x * 3))))
    F_ = [(i * c + k, (i + 1) * c + k, (i + 1) * c + k + 1, i * c + k + 1) for i in range(n) for k in range(c - 1)]; b.add(v, F_, [[(v[k][0], v[k][1]) for k in f] for f in F_], 'snowcap', True, M)
def cross(b, f, c, r, M=None):
    """The army's straight cross, black with a white edge. f(u, v) = place on the skin."""
    for (hw, hl), m, o in (((.30, 1.0), 'linen', .010), ((.17, 1.0), 'dark', .016)):
        for t in (0, 1):
            for a, e in ((-1, 0), (0, 1)):
                w0, w1 = -hw * r, hw * r; l0, l1 = a * hl * r, e * hl * r; P = [(w0, l0), (w1, l0), (w1, l1), (w0, l1)] if t else [(l0, w0), (l1, w0), (l1, w1), (l0, w1)]; v = [f(c[0] + u, c[1] + v_, o + .001 * t) for u, v_ in P]; b.add(v, [(0, 1, 2, 3), (3, 2, 1, 0)], [[(0, 0), (.2, 0), (.2, .2), (0, .2)]] * 2, m, False, M)
def nacelle(b, c, M=None, turn=20, bent=(0, .4, -.3), r=.62, L=2.4, prop_=True):
    A_ = (M or I4) @ T(*c); S = [(.55, 0, r * .92, r * .92, r * .92), (.4, 0, r, r, r), (-.5, 0, r, r, r), (-.62, 0, r * .8, r * .85, r * .85), (-L, .06, r * .35, r * .35, r * .3)]; fuselage(b, S, 'corru', 'corrub', A_, 16, -.4, (False, True)); b.add([p for q in (ring(S[0], 16), ring((.3, 0, r * .8, r * .8, r * .8), 16)) for p in q], [(16 + i, i, (i + 1) % 16, 16 + (i + 1) % 16)[::-1] for i in range(16)], [[(0, 0), (.1, 0), (.1, .1), (0, .1)]] * 16, 'zerok', True, A_); radial(b, .28, r * .78, A_); prop_ and prop(b, .78, 1.42, A_, turn=turn, bent=bent, mat='zerok')
def junkers_a():
    """Front half. It came down on the frozen river with supplies and broke behind the wing: in through the torn end, out through the cargo door."""
    s = Set('junkers_a'); s.sky = .82; Q = T(0, 0, 0, rz=90); q = random.Random(12)
    tube_(s, 'runko', JU, 4.45, -4.45, (1, .7, -.72, 2.02), (0, .55), M=Q, seed=2)
    # nose: engine, windscreen, bulkhead
    b = MB(); front = [x for x in JU if x[0] >= 4.4]; fuselage(b, front, 'corru', 'corrub', Q, 24, -.45, (False, False)); nacelle(b, (0, 7.75, 1.0), Q, 35, (.5, .15, -.55), .6, .9)
    for sx in (-1, 1): P = [(sx * .1, 6.62, 1.86), (sx * .1, 6.05, 2.24), (sx * .62, 5.95, 2.2), (sx * .72, 6.4, 1.8)]; quad(b, P if sx < 0 else P[::-1], 'dark', Q, cell=9); P = [(sx * .80, 6.3, 1.72), (sx * .78, 5.9, 2.12), (sx * .92, 5.0, 2.12), (sx * .97, 5.0, 1.72)]; P = [(x * 1.02, y, z) for x, y, z in P]; quad(b, P if sx < 0 else P[::-1], 'dark', Q, cell=9); [b.tube([(sx * a * 1.02, y0, z0), (sx * c * 1.02, y1, z1)], .022, 'corru', 4, caps=False, M=Q) for a, y0, z0, c, y1, z1 in ((.80, 6.3, 1.72, .78, 5.9, 2.12), (.95, 5.45, 1.72, .87, 5.45, 2.12), (.1, 6.62, 1.86, .1, 6.05, 2.26), (.72, 6.4, 1.8, .62, 5.95, 2.22))]
    s.put(b, 'nokka', 'fixed', 'tin', [mbox(Q, (0, 5.4, 1.15), (.9, .95, 1.05)), mbox(Q, (0, 7.3, 1.0), (.58, 1.0, .6))])
    # wings: the left one whole and bent up a little, the right one torn off outside the engine
    b = MB(); P = []
    for sd, to, bend in ((1, 1.0, .35), (-1, .74, -.7)): P.append(wing(b, sd, 3.1, .62, .9, 12.2, 4.7, 2.2, (.17, .10), 4, .35, .03, 'corru', 'corrub', Q, to=to, torn=.8 if to < 1 else 0, seed=5 + sd, bend=bend, n=9))
    for sd, L in ((1, 12.0), (-1, 8.8)):  # the second narrow wing behind it, typical of this aeroplane
        n = 6; tw = [(sd * (1.6 + (L - 1.6) * k / n)) for k in range(n + 1)]; z = lambda x: .62 + (abs(x) - .9) * math.tan(rad(4)) - .1; yb = lambda x: 3.1 - .35 * (abs(x) - .9) / 11.3 - (4.7 - 2.5 * (abs(x) - .9) / 11.3) - .12; v = [p for x in tw for p in ((x, yb(x), z(x) + .05), (x, yb(x) - .52, z(x) - .1), (x, yb(x) - .1, z(x) - .04))]; F_ = [f for k in range(n) for f in ((k * 3, (k + 1) * 3, (k + 1) * 3 + 1, k * 3 + 1), (k * 3 + 1, (k + 1) * 3 + 1, (k + 1) * 3 + 2, k * 3 + 2), (k * 3 + 2, (k + 1) * 3 + 2, (k + 1) * 3, k * 3))]; F_ = [f[::-1] for f in F_] if sd > 0 else F_; b.add(v, F_, [[(-v[k][1], v[k][0]) for k in f] for f in F_], 'corru', False, Q)
    nacelle(b, (4.6, 3.6, .92), Q, 10, (-.2, .5, .5)); cr = lambda p, sd: (lambda u, v_, o: (u, v_, onwing(p, sd, u, v_) + o)); cross(b, cr(P[0], 1), (9.4, 1.35), .75, Q)
    n0 = [(sd * x, y) for sd in (1,) for x in np.linspace(1.2, 11.6, 12) for y in (0,)]
    for sd, x0, x1, p in ((1, 1.3, 3.8, P[0]), (1, 5.5, 8.4, P[0]), (-1, 1.3, 5.2, P[1])):  # snow lies on the wings
        nx, ny = max(3, round((x1 - x0) / .5)), 6; v = []
        for i in range(nx + 1):
            for j in range(ny + 1): x = x0 + (x1 - x0) * i / nx; c = 4.7 - 2.5 * (x - .9) / 11.3; y = 3.1 - .35 * (x - .9) / 11.3 - c * (.10 + .80 * j / ny) + .08 * nz(x * 2, j); e = min(i, nx - i, j, ny - j); v.append((sd * x, y, onwing(p, sd, sd * x, y) + (-.02 if e == 0 else .07 + .06 * nz(x * 1.4 + sd, y * 1.8))))
        F_ = [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)]; F_ = [f[::-1] for f in F_] if sd > 0 else F_; b.add(v, F_, [[(v[k][0], v[k][1]) for k in f] for f in F_], 'snowcap', True, Q)
    s.put(b, 'siivet', 'fixed', 'tin', [mbox(Q @ T(sd * .9, 0, .62, ry=-4 * sd), (sd * (x0 + x1) / 2, 1.0 + .1, .1), ((x1 - x0) / 2, hy, .24)) for sd, x0, x1, hy in ((1, 0, 5.4, 2.0), (1, 5.4, 11.2, 1.35), (-1, 0, 4.2, 2.0), (-1, 4.2, 7.9, 1.5))] + [mbox(Q, (4.6, 3.3, .92), (.55, 1.0, .55))])
    # the torn-off engine, cargo, snow
    b = MB(); nacelle(b, (0, 0, 0), T(4.2, -8.2, .45) @ T(rz=50, rx=-12), 70, (.6, -.2, .3)); s.put(b, 'moottori', 'fixed', 'steel', [box(4.2, -8.2, .45, .8, .7, .5)]); b = MB(); snowline(b, JU, 6.0, -3.9, Q, .6, .15, 2); s.put(b, 'lumi', 'fixed', 'snow', [box(0, 0, 2.2, .1, .1, .02)], ghost=True)
    b = MB(); side = lambda u, v_, o: (-(between(JU, u)[2] + o), u, v_); s_ = lambda u, v_, o: side(u, v_, o); cross(b, s_, (-2.4, 1.2), .52, Q); s.put(b, 'risti', 'fixed', 'tin', [box(0, 0, 1, .02, .02, .02)], ghost=True)
    crates(s, 'cr', [(-3.2, .5, .14, 6, 0, .85), (-3.25, .45, .14 + .46, -12, 1, .7)]); b = MB(); [bagz(b, x, y, z, k) for k, (x, y, z) in enumerate(((2.0, .55, .14), (2.7, .5, .14), (2.3, .5, .38)))]; s.put(b, 'sakit', 'panel', 'sandbag', [box(2.35, .52, .32, .62, .26, .2)], hp=90)
    b = MB(); O = [(-4.5 + i * .5, -.9, 0, -1) for i in range(8)]; drift(b, O, .9, .5, 2); drift(b, [(4.6 - i * .5, .92, 0, 1) for i in range(19)], 1.0, .6, 5); drift(b, [(1.0 + i * .5, -.9, 0, -1) for i in range(7)], .9, .45, 7); s.put(b, 'kinos', 'fixed', 'snow', [box(0, 0, .02, .1, .1, .02)], ghost=True); return s
def bagz(b, x, y, z, k): b.sphere((x, y, z + .13), .3, 'burlap', 9, 6, T(0, 0, 0), (1.15, .8, .48)) if False else sack(b, x, y, z, k, lie=True, rz=85 + 8 * k)
def junkers_b():
    """Tail, twelve metres further on, with the last of the load."""
    s = Set('junkers_b'); s.sky = .82; Q = T(-5.6, 0, 0, rz=90); tube_(s, 'runko', JU, -2.0, -8.9, (1, -2.6, -4.0, 1.95), (.6, 0), M=Q, seed=8, ribs=1.0)
    b = MB(); fuselage(b, [x for x in [between(JU, -8.9)] + JU if x[0] <= -8.9], 'corru', 'corrub', Q, 24, -.45, (False, True)); fin(b, 0, [(-8.0, 1.95), (-8.9, 2.9), (-9.5, 3.55), (-10.2, 3.6), (-10.9, 3.45), (-11.1, 2.4), (-10.9, 1.35), (-10.2, 1.5), (-9.2, 1.75)], .16, 'corru', Q); [fin(b, 1.78, [(-8.7, sd * .25), (-9.1, sd * 3.2), (-9.5, sd * 3.55), (-10.4, sd * 3.6), (-10.6, sd * 3.3), (-10.7, sd * .3)][::1 if sd > 0 else -1], .15, 'corru', Q, True) for sd in (-1, 1)]; snowline(b, JU, -2.6, -8.6, Q, .6, .13, 4)
    for sd in (-1, 1): pillow(b, *sorted((sd * .5, sd * 3.3)), -10.5, -9.0, 1.86, .12, Q)
    b.tube([(0, -9.6, 1.3), (0, -10.0, .5)], .05, 'steel', 6, M=Q); s.put(b, 'pyrsto', 'fixed', 'tin', [mbox(Q, (0, -9.7, 1.6), (.16, 1.0, .3)), mbox(Q, (0, -10.0, 2.7), (.07, .8, .85)), mbox(Q, (0, -9.7, 1.78), (3.45, .85, .1))])
    b = MB(); sd_ = lambda u, v_, o: (-(between(JU, u)[2] * .99 + o), u, v_); cross(b, sd_, (-5.3, 1.25), .42, Q); s.put(b, 'risti', 'fixed', 'tin', [box(0, 0, 1, .02, .02, .02)], ghost=True); crates(s, 'cr', [(.6, .35, .14, 4, 2, .8)]); b = MB(); r = random.Random(5)
    for _ in range(12): a = r.uniform(0, 6.28); d = r.uniform(3.8, 6.0); w = r.uniform(.25, .8); b.box((math.cos(a) * d - 3, math.sin(a) * d * .8, .05), (w, w * .6, .015), 'corru', (r.uniform(-12, 12), r.uniform(-12, 12), r.uniform(0, 180)))
    drift(b, [(-3.6 + i * .5, .9, 0, 1) for i in range(1, 15)][::-1], .9, .5, 5); s.put(b, 'bits', 'fixed', 'tin', [box(0, 0, .02, .1, .1, .01)], ghost=True); return s
# ------------------------------------------------------------------ cargo glider with two tail booms
def liitokone():
    """Big cargo glider that landed in the snow: hold open at the back, a door in the side. Steel tubes under canvas."""
    s = Set('liitokone'); s.sky = .85; W, H, Z = 1.18, 2.3, .22; N = [(-5.0, 1, 0), (-1.0, 1, 0), (3.2, 1, 0), (4.3, .94, .18), (5.2, .74, .55), (5.9, .38, .85)]
    sec = lambda k: [(N[k][0], sy * (W * N[k][1]), z) for sy, z in ((-1, Z + N[k][2] * .4), (1, Z + N[k][2] * .4), (1, Z + H - N[k][2]), (-1, Z + H - N[k][2]))]
    X = [-5.0, -3.4, -1.8, -.2, 1.8]; tubes = MB()
    def side(id, sy, a, e, hp=22):
        b = MB(); P = [(a, sy * W, Z), (e, sy * W, Z), (e, sy * W, Z + H), (a, sy * W, Z + H)]; o = P if sy < 0 else P[::-1]; I_ = [(x, y - sy * .05, z) for x, y, z in P]; i_ = I_[::-1] if sy < 0 else I_; quad(b, o, 'kangasv', None, None, 1.2); quad(b, i_, 'kangasi', None, None, 1.2)
        for p, q in (((a, Z), (a, Z + H)), ((a, Z), (e, Z + H)), ((e, Z), (e, Z + H)), ((a, Z + H * .5), (e, Z + H * .5))): b.tube([(p[0], sy * (W - .08), p[1]), (q[0], sy * (W - .08), q[1])], .024, 'primer', 5, caps=False)
        s.put(b, id, 'panel', 'canvas', [box((a + e) / 2, sy * W, Z + H / 2, (e - a) / 2, .05, H / 2)], hp=hp)
    for i in range(4): side(f'a{i}', 1, X[i], X[i + 1])
    side('a4', 1, 1.8, 3.6); [side(f'b{i}', -1, X[i], X[i + 1]) for i in range(4)]
    # nose with the pilots' windows
    b = MB(); L = [[(x, y, z) for x, y, z in sec(k)] for k in range(2, 6)]; L[0] = [(3.6 if False else 3.2, y, z) for _, y, z in L[0]]
    for A_, B_ in zip(L, L[1:]):
        for i in range(4): f = [A_[i], B_[i], B_[(i + 1) % 4], A_[(i + 1) % 4]]; quad(b, f, 'kangasv' if i != 0 else 'kangasi', None, None, 1.2)
    quad(b, L[-1][::1], 'kangasv', None, None, 1.2); [quad(b, [(4.45, sy * W * .925, Z + H - .95), (5.15, sy * W * .77, Z + H - 1.0), (5.1, sy * W * .78, Z + H - .6), (4.45, sy * W * .925, Z + H - .3)][::1 if sy < 0 else -1], 'dark', None, None, 9) for sy in (-1, 1)]; quad(b, [(5.24, -W * .7, 1.5), (5.24, W * .7, 1.5), (4.62, W * .84, 2.18), (4.62, -W * .84, 2.18)], 'dark', None, None, 9); [b.tube([(5.24, y, 1.5), (4.6, y * 1.15, 2.2)], .025, 'kangasv', 5, caps=False) for y in (-.8, -.27, .27, .8)]
    s.put(b, 'nokka', 'fixed', 'tin', [box(4.7, 0, 1.2, .9, .95, .95)])
    # roof, floor, ramp
    b = MB(); quad(b, [(-5, -W, Z + H), (3.6, -W, Z + H), (3.6, W, Z + H), (-5, W, Z + H)], 'kangasv', None, None, 1.2); quad(b, [(-5, W, Z + H - .05), (3.6, W, Z + H - .05), (3.6, -W, Z + H - .05), (-5, -W, Z + H - .05)], 'kangasi', None, None, 1.2); [b.tube([(x, -W + .05, Z + H - .08), (x, W - .05, Z + H - .08)], .024, 'primer', 5, caps=False) for x in (*X, 3.4)]; pillow(b, -4.8, -1.5, -W + .05, W - .05, Z + H, .13, seed=2); pillow(b, 1.3, 3.5, -W + .05, W - .05, Z + H, .12, seed=4); s.put(b, 'katto', 'roof', 'canvas', [box(-.7, 0, Z + H, 4.3, W, .05)], hp=60)
    b = MB(); b.box((-.8, 0, Z - .06), (8.6, 2 * W, .12), 'planks', grain=0); [b.tube([(3.9, sy * .7, -.02), (-3.6, sy * .7, -.02)], .07, 'oldcut', 6) for sy in (-1, 1)]; [b.box((-5.5, sy * .62, Z * .45), (1.3, .42, .05), 'planks', (0, -11, 0), grain=0) for sy in (-1, 1)]; quad(b, [(-5, -W, 0), (3.6, -W, 0), (3.6, -W, Z), (-5, -W, Z)], 'kangasv', None, None, 1.2); quad(b, [(3.6, W, 0), (-5, W, 0), (-5, W, Z), (3.6, W, Z)], 'kangasv', None, None, 1.2); s.put(b, 'pohja', 'fixed', 'wood', [box(-.8, 0, Z / 2, 4.4, W, Z / 2), box(-5.5, 0, .06, .65, .85, .07)])
    # wing with the booms and the tail; the hold's back end is swung up
    Q = T(0, 0, 0, rz=-90); b = MB(); P = [wing(b, sd, 1.35, Z + H + .12, 0, 9.6, 2.7, 1.5, (.15, .11), 1.5, .2, .06, 'kangasv', 'kangass', Q, n=6) for sd in (1, -1)]
    for sd, p in ((1, P[0]), (-1, P[1])): cross(b, (lambda u, v_, o, p=p, sd=sd: (u, v_, onwing(p, sd, u, v_) + o)), (sd * 7.2, .35), .6, Q); x0, x1 = sd * 1.4, sd * 6.0
    for sd, p in ((1, P[0]), (-1, P[1])):
        nx, ny = 9, 5; v = [(sd * (.9 + 5 * i / nx), 1.15 - 2.2 * (.05 + .9 * j / ny) + .06 * nz(i, j * 2), onwing(p, sd, sd * (.9 + 5 * i / nx), 1.15 - 2.2 * (.05 + .9 * j / ny)) + (-.02 if min(i, nx - i, j, ny - j) == 0 else .09 + .04 * nz(i * .8, j * 1.3))) for i in range(nx + 1) for j in range(ny + 1)]; F_ = [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)]; F_ = [f[::-1] for f in F_] if sd > 0 else F_; b.add(v, F_, [[(v[k][0], v[k][1]) for k in f] for f in F_], 'snowcap', True, Q)
    for sy in (-1, 1):
        S = [(.4, 0, .2, .24, .24), (-1.4, 0, .22, .27, .27), (-8.6, .1, .11, .16, .14)]; fuselage(b, S, 'kangasv', 'kangass', T(0, sy * 2.75, Z + H + .1) @ T(rz=-90), 10, -.3); fin(b, 0, [(-7.6, .2), (-8.2, 1.35), (-8.9, 1.5), (-9.3, 1.2), (-9.35, -.2), (-8.8, -.35)], .1, 'kangasv', T(0, sy * 2.75, Z + H + .1) @ T(rz=-90))
    b.box((-8.55, 0, Z + H + .32), (1.1, 5.4, .1), 'kangasv', ch=.04); frost(b, -9.0, -8.1, -2.6, 2.6, Z + H + .37, .1); [b.tube([(-8.2, sy * 2.75, Z + H - .0), (-8.2 - .3, sy * 2.95, -.05)], .045, 'oldlog', 6) for sy in (-1, 1)]
    s.put(b, 'siivet', 'fixed', 'canvas', [mbox(Q @ T(0, 0, Z + H + .12, ry=-1.5 * sd), (sd * 4.8, .15, .06), (4.8, 1.15, .12)) for sd in (1, -1)] + [box(-4.2, sy * 2.75, Z + H + .1, 4.4, .15, .18) for sy in (-1, 1)] + [box(-8.55, 0, Z + H + .32, .55, 2.7, .05)])
    b = MB(); A_ = T(-5.0, 0, Z + H) @ T(ry=38); R2 = [[(0, -W, 0), (0, W, 0), (0, W, -1.5), (0, -W, -1.5)], [(-2.2, -.5, -.05), (-2.2, .5, -.05), (-2.2, .5, -.7), (-2.2, -.5, -.7)]]; [quad(b, f, 'kangasv', A_, None, 1.2) for i in range(4) for f in ([R2[0][i], R2[0][(i + 1) % 4], R2[1][(i + 1) % 4], R2[1][i]], [R2[1][i], R2[1][(i + 1) % 4], R2[0][(i + 1) % 4], R2[0][i]])]; quad(b, R2[1], 'kangasv', A_, None, 1.2); quad(b, R2[1][::-1], 'kangasv', A_, None, 1.2); s.put(b, 'pera', 'fixed', 'canvas', [mbox(A_, (-1.1, 0, -.4), (1.0, .8, .3))], ghost=True)
    crates(s, 'cr', [(-.6, .62, Z, 5, 0, .9), (.35, .66, Z, -4, 2, .8), (-.55, .6, Z + .5, -14, 1, .75)]); bench(s, 'penkki', -3.2, .85, Z, 1.8, 0, 'oldcut'); b = MB(); drift(b, [(3.4 - i * .5, W + .02, 0, 1) for i in range(17)], 1.1, .7, 3); drift(b, [(-4.9 + i * .5, -W - .02, 0, -1) for i in range(13)], .8, .4, 6); s.put(b, 'kinos', 'fixed', 'snow', [box(0, 0, .02, .1, .1, .02)], ghost=True); return s
# ------------------------------------------------------------------ the broken bridge
def silta():
    """End of the timber bridge: deck on piles at the bank, and the span that fell with one end on the ice. One can walk up it."""
    s = Set('silta'); q = random.Random(7); ZD, W = 4.72, 2.6; a = .46; ca, sa = math.cos(a), math.sin(a); y0, y1 = 4.55, 12.7
    # level part: three rows of piles, cross beams, stringers, planks
    for r, y in enumerate((5.35, 9.0, 12.2)):
        b = MB(); zt = ZD - .52; [log(b, 'x', -.9, zt, (0, 0), .15, 10 * r + k, mat='oldlog', seg=8, M=T(x, y, 0, ry=-90 + (x * 1.6))) for k, x in enumerate((-2.1, -.7, .7, 2.1))]; log(b, 'x', -2.75, 2.75, (0, 0), .15, 60 + r, mat='oldlog', seg=8, M=T(0, y, zt + .1)); [strut(b, (-2.1 * sg, y - .2 * sg, .5), (2.1 * sg, y - .2 * sg, zt - .3), .08, .2, 'oldcut') for sg in (-1, 1) if r < 2]; [frost(b, x - .15, x + .15, y - .15, y + .15, zt + .22, .08) for x in (-2.65, 2.65)]; icicles(s, f'jp{r}', 0, y - .13, zt - .02, 4.6, 12, r); s.put(b, f'paalut{r}', 'fixed', 'log', [box(x, y, zt / 2 - .3, .15, .15, zt / 2 + .4) for x in (-2.1, -.7, .7, 2.1)] + [box(0, y, zt + .1, 2.75, .15, .15)])
    b = MB(); [log(b, 'x', y0 - .1 - .4 * (k % 2), y1, (0, 0), .14, 80 + k, mat='oldlog', seg=7, M=T(x, 0, ZD - .2, rz=90)) for k, x in enumerate((-2.1, -.7, .7, 2.1))]; n = 34
    for k in range(n): y = y0 + (k + .5) * (y1 - y0) / n; k in (1, 11) or b.box((q.uniform(-.05, .05), y, ZD - .03), (2 * W + q.uniform(-.12, .1), (y1 - y0) / n - .015, .07), 'oldcut' if k % 4 else 'planks', (0, 0, q.uniform(-.6, .6)), grain=0)
    snowover(b, lambda X, Y: ZD + .006, lambda X, Y: -.02 + .09 * (nz(X * 1.1, Y * .6) + .2) + .2 * max(0, abs(X) - 1.6) ** 1.3 * (1 if Y > y0 + 1 else .2), -W + .1, W - .1, y0 + .3, y1); s.put(b, 'kansi', 'fixed', 'wood', [box(0, (y0 + y1) / 2, ZD - .08, W, (y1 - y0) / 2, .09)])
    def rail_(id, P, e0, e1, sx):
        b = MB(); L = e1 - e0; m = max(1, round(L / 1.9)); [b.box((sx * (W - .08), e0 + L * i / m, .5), (.12, .12, 1.12), 'oldcut', (0, q.uniform(-4, 4), 0), grain=2, M=P) for i in range(m + 1)]; [b.box((sx * (W - .08), (e0 + e1) / 2, z), (.09, L + .2, .12), 'oldcut', (q.uniform(-1.2, 1.2), 0, 0), grain=1, M=P) for z in (.55, 1.05)]; frost(b, sx * (W - .08) - .045, sx * (W - .08) + .045, e0, e1, 1.11, .08, P); s.put(b, id, 'panel', 'wood', [mbox(P, (sx * (W - .08), (e0 + e1) / 2, .55), (.05, L / 2, .55))], hp=60)
    D = T(0, 0, ZD); rail_('ka', D, 5.0, 8.7, 1); rail_('kb', D, 8.9, 12.6, 1); rail_('kc', D, 5.9, 9.2, -1); rail_('kd', D, 9.4, 12.6, -1)
    # fallen span
    N = T(0, -.2, 2.35) @ T(rx=math.degrees(a)); b = MB(); [log(b, 'x', -5.2 - .3 * (k % 2), 5.1 + .2 * (k % 3), (0, 0), .14, 90 + k, mat='oldlog', seg=7, M=N @ T(x, 0, -.2, rz=90)) for k, x in enumerate((-2.1, -.7, .7, 2.1))]; n = 42; miss = {3, 4, 17, 28, 29, 40}
    for k in range(n):
        y = -5.2 + (k + .5) * 10.4 / n
        if k in miss: b.box((-1.7 * (1 if k % 2 else -1), y, -.03), (1.7, .22, .06), 'oldcut', (0, 0, q.uniform(-6, 6)), grain=0, M=N); continue
        b.box((q.uniform(-.1, .1), y, -.03), (2 * W + q.uniform(-.3, .1), 10.4 / n - .016, .06), 'oldcut' if k % 4 else 'planks', (0, 0, q.uniform(-1.4, 1.4)), grain=0, M=N)
    snowover(b, lambda X, Y: .004, lambda X, Y: -.02 + .09 * (nz(X * 1.2 + 3, Y * .7) + .1) + .22 * max(0, abs(X) - 1.5) ** 1.4, -W + .15, W - .15, -5.0, 4.8, .36, N); [b.box((x, -5.2 + k * .8 + .3, .02), (1.0, .07, .05), 'oldcut', grain=0, M=N) for k in range(13) for x in (-.4, .9)] if False else None; s.put(b, 'ramppi', 'fixed', 'wood', [mbox(N, (0, 0, -.08), (W, 5.3, .09))])
    rail_('ke', N, -2.0, 1.6, 1); rail_('kf', N, 1.8, 4.6, 1); rail_('kg', N, -.4, 3.0, -1); b = MB(); O = [(2.7 * math.cos(t) * 1.0, -5.0 + 1.0 * math.sin(t), math.cos(t), math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 13)]; drift(b, O, .9, .3, 4)
    for x, y, rz, L, h in ((-3.3, -2.8, 40, 2.6, .2), (3.4, -.6, 100, 3.0, .18), (3.0, -4.2, 15, 2.2, .14)): log(b, 'x', -L / 2, L / 2, (0, 0), .13, int(L * 9), mat='oldlog', seg=7, M=T(x, y, h, rz=rz, ry=5)); pillow(b, -L / 2 + .1, L / 2 - .1, -.09, .09, .1, .07, T(x, y, h, rz=rz, ry=5))
    s.put(b, 'romu', 'fixed', 'log', [box(0, -5.6, .02, 1, .2, .03)], ghost=True); return s
def paalut():
    """Row of broken bridge piles standing in the ice."""
    s = Set('paalut'); q = random.Random(9); b = MB(); B = []
    for k, (x, h) in enumerate(((-2.1, 1.7), (-.7, .75), (.75, 2.3), (2.1, 1.15))): M = T(x, q.uniform(-.1, .1), 0, ry=-90 + q.uniform(-7, 7), rx=0); log(b, 'x', -.5, h, (0, 0), .16, 70 + k, 'cut', 'cut', mat='oldlog', seg=9, M=M); [b.box((x + q.uniform(-.08, .08), q.uniform(-.09, .09), h + .1), (.05, .06, q.uniform(.2, .5)), 'splinter', (q.uniform(-8, 8), q.uniform(-8, 8), 0), grain=2) for _ in range(4)]; frost(b, x - .14, x + .14, -.14, .14, h, .09); B.append(box(x, 0, h / 2, .16, .16, h / 2)); drift(b, [(x + .15 * math.cos(a), .15 * math.sin(a), math.cos(a), math.sin(a)) for a in np.linspace(0, 6.283, 9)], .5, .28, k)
    strut(b, (-2.2, .16, .3), (.9, .16, 1.75), .07, .2, 'oldcut'); s.put(b, 'p', 'fixed', 'log', B + [box(-.65, .1, 1.0, 1.4, .06, .5)] if False else B); return s
if __name__ == '__main__': main('myrsky', [zabor, zabor_b, zabor_c, lumimuuri, lumimuuri_b, lumimuuri_c, jaat, jaat_b, viitta, opaste_a, opaste_b, opaste_c, opaste_d, opaste_e, portti, pylvas, sailio, sailio_b, proomu, junkers_a, junkers_b, liitokone, silta, paalut])
