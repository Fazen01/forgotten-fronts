"""What stands around the warehouse on the Suzhou Creek (cangku.py): its dock, balcony and fire escape, landing stages, the bank and what lies in the water.
Run: FF_SUMMER=1 tools/blender/build.sh suzhou.py cangku_ulko yinhang ..."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hanhai import *
import cangku as ck
from teras import strut, along, ibeam, lattice, heap, pane
from palotalot import knots, wallx, slab_, line, raggededge, band
from kitcity import bulb, Shell, cwin, cdoor, deck, rail, column, ybox, moulding, dentils, quoins, papersheap, inwall, counter, seats, dogleg
SK = {'pingan': (0, 0, 341, 160), 'tianfu': (341, 0, 682, 160), 'chunhua': (682, 0, 1024, 160), 'hotelli': (0, 160, 512, 256), 'riisi': (512, 160, 1024, 256), 'k_tee': (0, 256, 128, 640), 'k_hotelli': (128, 256, 256, 640), 'k_riisi': (256, 256, 384, 640), 'k_kangas': (384, 256, 512, 640), 'k_varasto': (512, 256, 640, 640), 'k_kulta': (640, 256, 768, 640), 'k_fu': (768, 256, 896, 640), 'k_kevat': (896, 256, 1024, 640), 'nro4': (0, 640, 256, 768), 'katu': (256, 640, 512, 768), 'kielto': (512, 640, 768, 768), 'silkki': (768, 640, 1024, 768), 'kuu': (0, 768, 256, 1024), 'pannu': (256, 768, 512, 1024), 'viuhka': (512, 768, 768, 1024), 'lokerot': (768, 768, 1024, 1024)}
def sk(b, k, c, w, h, M=None): sign(b, SK[k], c, w, h, M, 'shkyltti')
ST = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src', 'render', 'strokes.json'), encoding='utf8'))
def tubes(b, key, x, z, s, r, mat, M=None, y=0, flip=False):
    """A sign of the script bent out of tube, seen from -y; x, z = upper left corner, s = size."""
    for p in ST[key]: b.tube([(x + (10 - p[i] if flip else p[i]) / 10 * s, y, z - p[i + 1] / 10 * s) for i in range(0, len(p), 2)], r, mat, 5, caps=True, M=M)
def treads(s, id, x0, x1, ya, yb, z0, z1, n, mat='iron', M=None, rails=(-1, 1)):
    """Open iron stair from (ya, z0) up to (yb, z1): treads of plate between two stringers, a railing on the sides named."""
    b = MB(); B = []; h, r = (z1 - z0) / n, (yb - ya) / n; M = M or I4; L = math.hypot(yb - ya, z1 - z0)
    for i in range(n): c = (x0 + x1) / 2, ya + (i + .5) * r, z0 + (i + 1) * h - .02; b.box(c, (x1 - x0 - .06, abs(r) + .03, .035), mat, ch=0, M=M); B.append(mbox(M, (c[0], c[1], c[2] - .06), ((x1 - x0) / 2, abs(r) / 2 + .01, .075)))
    for x in (x0, x1): strut(b, tuple(M @ V((x, ya, z0 + .05))), tuple(M @ V((x, yb, z1 - .06))), .05, .24, 'rust')
    s.put(b, id, 'fixed', 'steel', B); runs = [[tuple(M @ V((x0 if k < 0 else x1, ya, z0 + h))), tuple(M @ V((x0 if k < 0 else x1, yb, z1)))] for k in rails]; runs and ck.railing(s, id + 'r', runs, 1.0)
def boards(b, x0, x1, y0, y1, z, w=.24, q=None, mat='oldcut', th=.05, miss=0, along_x=False):
    """Planks lying side by side, a little uneven; some may be missing."""
    q = q or random.Random(3); a, e = (y0, y1) if along_x else (x0, x1); n = max(1, round((e - a) / w)); w = (e - a) / n
    for i in range(n):
        if q.random() < miss: continue
        c = a + (i + .5) * w; k0, k1 = q.uniform(-.05, .05), q.uniform(-.05, .05); dz = q.uniform(-.008, .004)
        if along_x: b.box(((x0 + x1 + k0) / 2, c, z - th / 2 + dz), (x1 - x0 + k1, w - .015, th), mat, ch=0, grain=0)
        else: b.box((c, (y0 + y1 + k0) / 2, z - th / 2 + dz), (w - .015, y1 - y0 + k1, th), mat, ch=0, grain=1)
def walls(s, id, W, D, th, z0, z1, out, inn, wins={}, doors={}, glass=.35, cell=1.5, q=None, bars=(4, 5), frame=None, rev='greyl', skip=''):
    """Four solid outer walls of one storey in one piece. Places as in Shell: x along south and north, y along east and west. wins[d] = [(place, width, z0, z1)] with iron bars and what is left of the panes, doors[d] = [(place, width, height)] are open."""
    q = q or random.Random(7); b = MB(); B = []; S = dict(zip('seno', sides(W, D))); U = {'s': lambda p: p + W / 2, 'n': lambda p: W / 2 - p, 'e': lambda p: p + D / 2 - th, 'o': lambda p: D / 2 - th - p}; P = []
    for d in 'seno':
        if d in skip: continue
        M = S[d] if d in 'sn' else S[d] @ T(th, 0); L = W if d in 'sn' else D - 2 * th; w = [(U[d](p) - k / 2, U[d](p) + k / 2, a, e) for p, k, a, e in wins.get(d, ())]; o = [(U[d](p) - k / 2, U[d](p) + k / 2, z0, z0 + h) for p, k, h in doors.get(d, ())]; ck.wallh(b, B, M, L, z0, z1, w + o, out, inn, th, cell, rev); P += [(M, *g) for g in w]
        if frame:
            for a, e, c, f in w: ybox(b, a - .1, e + .1, -.07, .02, c - .14, c, frame, M); ybox(b, a - .12, e + .12, -.1, .02, f, f + .2, frame, M)
    s.put(b, id, 'fixed', 'brick', B)
    for i, (M, a, e, c, f) in enumerate(P): b = MB(); pane(b, a, e, c, f, *bars, q, glass, M, th * .6); s.put(b, f'{id}g{i}', 'window', 'glass', [mbox(M, ((a + e) / 2, th * .6, (c + f) / 2), ((e - a) / 2, .03, (f - c) / 2))], ghost=True, hp=12)
def cangku_ulko():
    """Stands on the same spot as the warehouse: loading dock with its roof in the north, iron balcony and landing stages over the water in the south, fire escape in the east, gangway to the bank in the west."""
    s = Set('cangku_ulko', ground=False); s.sky = .6; q = random.Random(41); HY, HX, ZH, Z1, Z2 = ck.HY, ck.HX, ck.ZH, ck.Z1, ck.Z2
    # ---- loading dock
    b = MB(); B = []; ck.floor_(b, B, -18, 18, HY, HY + 2.4, ZH, [], 'concrete', None, 1.0, 1.2)
    for i in range(24): x = -18 + i * 1.5; quad(b, [(x + 1.5, HY + 2.4, 0), (x, HY + 2.4, 0), (x, HY + 2.4, ZH), (x + 1.5, HY + 2.4, ZH)], 'concrete', cell=1.3)
    b.box((0, HY + 2.46, ZH - .16), (36, .16, .26), 'oldcut', ch=.02); [b.box((x, HY + 2.5, .48), (.24, .2, .96), 'oldcut', ch=.02) for x in range(-18, 19, 3)]
    for i in range(5): z = ZH - .2 * (i + 1); b.box((-18 - .16 - i * .32, HY + 1.2, z / 2 + .0), (.32, 2.4, z + .001), 'concrete', ch=.012); B.append(box(-18.16 - i * .32, HY + 1.2, z / 2, .165, 1.2, z / 2)) if z > .01 else None
    an = math.degrees(math.atan2(ZH, 4.6)); L = math.hypot(ZH, 4.6); A = T(18, HY + 1.2, ZH) @ T(ry=an); b.box((L / 2, 0, -.06), (L, 2.4, .12), 'oldcut', ch=.01, M=A); B.append(mbox(A, (L / 2, 0, -.06), (L / 2, 1.2, .06))); [b.box((x, 0, .012), (.05, 2.3, .03), 'oldcut', ch=0, M=A) for x in np.arange(.3, L, .4)]; b.add([(18, HY + 2.38, 0), (22.5, HY + 2.38, 0), (18, HY + 2.38, ZH - .1)], [(1, 0, 2)], [[(22, 0), (18, 0), (18, 1)]], 'oldcut'); s.put(b, 'dock', 'fixed', 'concrete', B)
    # its roof: girders on tie rods, corrugated sheets, some gone and one hanging
    b = MB(); B = []; zt = 5.05; out = 3.5; dz = .5; f = lambda y: zt - dz * (y - HY) / out
    for x in range(-18, 19, 6): ibeam(b, (x, HY + .02, zt - .12), (x, HY + out, zt - dz - .12), .2, .12); b.tube([(x, HY + .05, 5.62), (x, HY + out - .3, zt - dz + .05)], .016, 'iron', 5); B.append(mbox(along((x, HY, zt - .12), (x, HY + out, zt - dz - .12)), (out / 2, 0, 0), (out / 2, .06, .1)))
    for y in (HY + .3, HY + 1.7, HY + out - .1): strut(b, (-18.1, y, f(y) - .02), (18.1, y, f(y) - .02), .07, .09, 'rust')
    GONE = {5, 6, 15, 27, 28, 29, 33}; n = 40; w = 36.4 / n
    for i in range(n):
        x = -18.2 + i * w
        if i in GONE: continue
        e = HY + out + q.uniform(-.02, .1); P = [(x - .02, HY + .02, f(HY) + .04), (x + w + .02, HY + .02, f(HY) + .04), (x + w + .02, e, f(e) + .04), (x - .02, e, f(e) + .04)]; m = 'corru' if False else 'tin'; uv = [(x, 0), (x + w, 0), (x + w, 3.5), (x, 3.5)]; quad(b, P, m, None, uv, 1.2); quad(b, [(a, c, d - .012) for a, c, d in P[::-1]], 'rust', None, uv[::-1], 1.2); B.append(mbox(along((x + w / 2, HY, f(HY)), (x + w / 2, e, f(e))), (out / 2, 0, .02), (out / 2, w / 2, .02)))
    A = T(-18.2 + 15.5 * w, HY + out - .1, zt - dz) @ T(rx=-74, rz=8); quad(b, [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 2.0, 0), (-w / 2, 2.0, 0)], 'tin', A, cell=1); quad(b, [(-w / 2, 2.0, -.01), (w / 2, 2.0, -.01), (w / 2, 0, -.01), (-w / 2, 0, -.01)], 'rust', A, cell=1); s.put(b, 'roof', 'fixed', 'steel', B)
    b = MB(); [sk(b, k, (x, 0, z), w, h, T(0, HY + .1) @ T(rz=180)) for k, x, z, w, h in (('nro4', 6.0, 3.35, 1.7, .85), ('katu', -19.2, 3.0, 1.7, .85))]; s.put(b, 'plates', 'window', 'steel', [box(-6, HY + .1, 3.35, .85, .02, .42)], ghost=True, hp=20)
    # ---- balcony over the water, with stairs to the landing stages
    b = MB(); B = []; y0 = -HY - 2.0; boards(b, -14, 25.7, y0, -HY - .1, ZH, .22, q, 'oldcut', .05, .02); B.append(box(5.85, -HY - 1.05, ZH - .05, 19.85, .95, .05))
    for y in (y0 + .08, -HY - .3): ibeam(b, (-14, y, ZH - .16), (25.7, y, ZH - .16), .2, .12)
    for x in (-13.8, -8, -2, 4, 9.6, 14.6, 20, 25.4): b.tube([(x, y0 + .1, -5.6), (x, y0 + .1, ZH - .2)], .09, 'rust', 8); strut(b, (x, -HY, -.3), (x, y0 + .2, ZH - .3), .07, .07, 'rust'); strut(b, (x, y0 + .1, ZH - .2), (x, -HY, ZH - .2), .08, .14, 'rust'); B.append(box(x, y0 + .1, -2.4, .09, .09, 3.2))
    s.put(b, 'balc', 'fixed', 'wood', B); ck.railing(s, 'balcr', [[(-14, y0 + .05, ZH), (10.9, y0 + .05, ZH)], [(13.1, y0 + .05, ZH), (25.6, y0 + .05, ZH), (25.6, -HY + .9, ZH)], [(24.2, -HY + 2.2, ZH - .9), (24.2, -HY + 2.2, ZH - .8)]])
    b = MB(); B = []; boards(b, 24.1, 25.7, -HY - .1, -HY + .9, ZH, .22, q); B.append(box(24.9, -HY + .4, ZH - .05, .8, .5, .05))  # round the corner and down to the quay
    for i in range(4): z = ZH - .2 * (i + 1); y = -HY + .9 + (i + .5) * .32; b.box((24.9, y, z - .03), (1.6, .33, .06), 'oldcut', ch=0); B.append(box(24.9, y, z / 2, .8, .165, z / 2)); [b.box((x, y, z / 2 - .03), (.06, .3, z), 'rust', ch=0) for x in (24.2, 25.6)]
    s.put(b, 'corner', 'fixed', 'wood', B)
    treads(s, 'sa', 11.1, 12.9, -HY - 7.0, y0, -2.9, ZH, 20); treads(s, 'sb', -HY - 1.9, -HY - .35, 19.0, 14.0, -2.9, ZH, 20, M=T(rz=90), rails=(-1,))
    # ---- landing stages on piles
    b = MB(); B = []  # boarded up all round, so that nobody crawls in under them
    for x0, y0_, x1, y1_ in ((-9, -21, 14, -21), (-9, -21, -9, -15), (-9, -15, 6, -15), (6, -15, 6, -12), (14, -21, 14, -12), (-23.2, -14.3, -19, -14.3), (-23.2, -14.3, -23.2, -12), (-19, -14.3, -19, -12)):
        L = math.hypot(x1 - x0, y1_ - y0_); n = round(L / .3); lie = y0_ == y1_; g = .09 if (y0_ in (-21, -14.3) if lie else x0 in (-9, 6, -23.2)) else -.09
        for i in range(n): u = (i + .5) * L / n; c = (x0 + u, y0_ + g) if lie else (x0 + g, y0_ + u); top_ = -3.0 - (q.uniform(0, .05)); b.box((*c, (top_ - 5.2) / 2), (L / n - .012, .05, top_ + 5.2) if lie else (.05, L / n - .012, top_ + 5.2), 'oldcut' if q.random() < .8 else 'planks', ch=0)
        B.append(box((x0 + x1) / 2 + (0 if lie else g), (y0_ + y1_) / 2 + (g if lie else 0), -4.1, L / 2 if lie else .04, .04 if lie else L / 2, 1.1))
    s.put(b, 'skirt', 'fixed', 'wood', B)
    b = MB(); B = []; ZB = -2.9
    for x0, x1, a, e, wx in ((-9, 14.0, -HY - 9, -HY - 3.0, True), (6, 14.0, -HY - 3.0, -HY - .1, False), (-23.2, -19, -HY - 2.3, -HY - .1, False)):
        boards(b, x0, x1, a, e, ZB, .25, q, 'oldcut', .06, .015, wx); B.append(box((x0 + x1) / 2, (a + e) / 2, ZB - .06, (x1 - x0) / 2, (e - a) / 2, .06)); nx, ny = max(1, round((x1 - x0) / 3.8)), max(1, round((e - a) / 3))
        for i in range(nx + 1):
            for j in range(ny + 1): x, y = x0 + .12 + (x1 - x0 - .24) * i / nx, a + .1 + (e - a - .2) * j / ny; up = .75 if (j == 0 and i % 2 == 0 and wx) else -.08; b.tube([(x, y, -5.8), (x + q.uniform(-.03, .03), y, ZB + up)], .13, 'creosote', 8, caps=True); up > 0 and B.append(box(x, y, ZB + .37, .12, .12, .37))
        for j in range(ny + 1): y = a + .1 + (e - a - .2) * j / ny; strut(b, (x0, y, ZB - .17), (x1, y, ZB - .17), .14, .2, 'creosote')
        [b.lathe([(.17, -.13), (.26, -.1), (.26, .1), (.17, .13), (.17, -.13)], 'rubber', 12, M=T(x, a - .06, ZB - .1) @ T(rx=90)) for x in (np.arange(x0 + 1.5, x1 - 1, 3.4) if wx else ())]
    s.put(b, 'stage', 'fixed', 'wood', B)
    # ---- fire escape
    treads(s, 'f1', 24.2, 25.3, 2.2, -4.9, 0, Z1, 29); treads(s, 'f2', 25.45, 26.85, -4.9, .0, Z1, Z2, 20)
    b = MB(); B = []
    for a, e, z in ((-6.7, -4.9, Z1), (.0, 3.7, Z2)):
        for i in range(int((e - a) / .15) + 1): y = min(e, a + i * .15); b.box((25.5, y, z - .02), (2.8, .06, .035), 'iron', ch=0)
        for x in (24.1, 25.4, 26.9): strut(b, (x, a, z - .1), (x, e, z - .1), .06, .14, 'rust')
        B.append(box(25.5, (a + e) / 2, z - .05, 1.4, (e - a) / 2, .05)); [strut(b, (24.05, y, z - 1.9), (26.84, y, z - .12), .07, .07, 'rust') for y in (a + .1, e - .1)]
    [b.tube([(26.9, y, 0), (26.9, y, z)], .06, 'rust', 7) for y, z in ((-6.6, Z1), (3.6, Z2))]; [B.append(box(26.9, y, z / 2, .06, .06, z / 2)) for y, z in ((-6.6, Z1), (3.6, Z2))]; s.put(b, 'fe', 'fixed', 'steel', B)
    ck.railing(s, 'fer', [[(24.15, -6.68, Z1), (26.9, -6.68, Z1), (26.9, -4.9, Z1)], [(25.4, -4.88, Z1), (25.4, -4.88, Z1 + .01)], [(25.4, .02, Z2), (24.15, .02, Z2)], [(26.9, .0, Z2), (26.9, 3.68, Z2), (24.15, 3.68, Z2)]])
    # ---- iron stair in the west: from the gangway to the second storey
    treads(s, 'w1', -25.22, -24.03, 6.35, 1.35, Z1, Z2, 20, rails=(-1,)); b = MB(); B = []; a, e = -5.0, 1.35
    for i in range(int((e - a) / .15) + 1): y = min(e, a + i * .15); b.box((-24.66, y, Z2 - .02), (1.32, .06, .035), 'iron', ch=0)
    for x in (-24.1, -25.28): strut(b, (x, a, Z2 - .1), (x, e, Z2 - .1), .06, .14, 'rust')
    B.append(box(-24.66, (a + e) / 2, Z2 - .05, .66, (e - a) / 2, .05)); [strut(b, (-24.04, y, Z2 - 1.5), (-25.26, y, Z2 - .12), .07, .07, 'rust') for y in (a + .1, -1.9, e - .1)]; s.put(b, 'we', 'fixed', 'steel', B)
    ck.railing(s, 'wer', [[(-25.28, 1.3, Z2), (-25.28, a + .05, Z2), (-24.1, a + .05, Z2)]])
    # ---- gangway from the first storey to the bank, its sides boarded up to the chest
    b = MB(); B = []; y0, y1 = 6.4, 8.6; X0, X1 = -32.1, -HX + .02; boards(b, X0, X1, y0, y1, Z1, .23, q, 'oldcut', .05, .02); B.append(box((X0 + X1) / 2, 7.5, Z1 - .08, (X1 - X0) / 2, 1.1, .08))
    for y in (y0, y1):
        ibeam(b, (X0, y, Z1 - .2), (X1, y, Z1 - .2), .3, .14); lattice(b, (X0 + .05, y, Z1 - 1.2), (X1, y, Z1 - 1.2), .08, 1.0, 5, 'girder', None, .05) if False else None; Xe = -25.36 if y == y0 else X1; strut(b, (X0, y, Z1 + 1.12), (Xe, y, Z1 + 1.12), .07, .07, 'rust'); [strut(b, (x, y, Z1 - .1), (x, y, Z1 + 1.12), .06, .06, 'rust') for x in np.linspace(X0 + .05, Xe - .03, 6 if Xe == X1 else 5)]  # open where the iron stair begins
        for i in range(8):
            x = X0 + .55 + i * 1.0; w = .98; h = 1.0 - q.uniform(0, .1); m = 'tin' if q.random() < .7 else 'rust'; sg = -1 if y == y0 else 1
            if x + .4 > Xe: continue
            if x + .5 > Xe: x -= .1
            b.box((x, y + sg * .05, Z1 + h / 2), (w, .02, h), m, (q.uniform(-1.5, 1.5), 0, q.uniform(-1, 1)), ch=0)
        B.append(box((X0 + Xe) / 2, y, Z1 + .53, (Xe - X0) / 2, .05, .56)); B.append(box((X0 + X1) / 2, y, Z1 - .2, (X1 - X0) / 2, .07, .15))
    s.put(b, 'gang', 'fixed', 'steel', B); b = MB(); B = []
    for x in (X0 + .6, X1 - .6): strut(b, (x, y0, Z1 - .28), (x, y1, Z1 - .28), .1, .14, 'rust')
    s.put(b, 'gang', 'fixed', 'steel')
    # ---- lamps
    [bulb(s, x, HY + 1.8, 4.0, f'lamp{i}', 'enamel') for i, x in enumerate((-15.6, -3.5, 9.4))]
    b = MB(); [(b.tube([(x, -HY - .1, 3.9), (x, -HY - .5, 4.1), (x, -HY - .8, 4.0)], .02, 'iron', 5), b.lathe([(.2, 0), (.17, .05), (.05, .11), (0, .12)], 'enamel', 12, M=T(x, -HY - .8, 3.88)), b.lathe([(0, -.05), (.04, -.02), (.04, .03), (0, .06)], 'flame', 8, M=T(x, -HY - .8, 3.88))) for x in (-6.6, 12.4)]; s.put(b, 'arms', 'window', 'steel', [box(x, -HY - .6, 3.95, .15, .25, .1) for x in (-6.6, 12.4)], ghost=True, hp=8); [s.mark('lamp', x, -HY - .8, 3.8) for x in (-6.6, 12.4)]
    return s
def vesisailio():
    """Water tank of wooden staves on iron legs, on the roof."""
    s = Set('vesisailio'); s.sky = .7; q = random.Random(5); b = MB(); B = []; R, h, zb = 2.1, 3.0, 3.1
    for k in range(4): a = rad(45 + 90 * k); x, y = 1.75 * math.cos(a), 1.75 * math.sin(a); ibeam(b, (x, y, 0), (x, y, zb), .18, .16); B.append(box(x, y, zb / 2, .1, .1, zb / 2)); a2 = rad(135 + 90 * k); x2, y2 = 1.75 * math.cos(a2), 1.75 * math.sin(a2); strut(b, (x, y, .3), (x2, y2, zb - .2), .05, .05, 'rust'); strut(b, (x, y, zb - .1), (x2, y2, zb - .1), .12, .16, 'rust')
    n = 36
    for i in range(n): a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n - .012; r = R + q.uniform(-.012, .012); P = [(r * math.cos(a), r * math.sin(a)) for a in (a0, a1)]; quad(b, [(*P[0], zb), (*P[1], zb), (*P[1], zb + h), (*P[0], zb + h)], 'oldcut', None, [(zb, i * .37), (zb, i * .37 + .36), (zb + h, i * .37 + .36), (zb + h, i * .37)], 1.2)
    b.lathe([(R - .03, zb), (R - .03, zb + h)], 'dark', 24); b.lathe([(0, zb - .04), (R + .02, zb - .04), (R + .02, zb + .05)], 'oldcut', 24); [b.lathe([(R + .012, z - .035), (R + .035, z - .03), (R + .035, z + .03), (R + .012, z + .035)], 'rust', 28) for z in (zb + .25, zb + .8, zb + 1.5, zb + 2.3, zb + 2.85)]; b.lathe([(R + .22, zb + h - .02), (R + .2, zb + h + .03), (.1, zb + h + 1.0), (0, zb + h + 1.05)], 'tin', 24); b.lathe([(0, zb + h - .03), (R + .2, zb + h - .03)], 'oldcut', 24)
    b.tube([(.5, 0, 0), (.5, 0, zb)], .07, 'rust', 7); B += [box(0, 0, zb + h / 2, R * .92, R * .4, h / 2), box(0, 0, zb + h / 2, R * .4, R * .92, h / 2), mbox(T(0, 0, zb + h / 2, rz=45), (0, 0, 0), (R * .92, R * .4, h / 2)), mbox(T(0, 0, zb + h / 2, rz=-45), (0, 0, 0), (R * .92, R * .4, h / 2)), box(0, 0, zb + h + .3, R * .7, R * .7, .3)]; s.put(b, 't', 'fixed', 'wood', B); return s
def kattokyltti():
    """The two great signs on the roof, seen from the lanes: warehouse. Dead tubes on a sheet of iron, on a frame of angles."""
    s = Set('kattokyltti'); s.sky = .8; b = MB(); B = []; q = random.Random(8); S = 3.3; z0 = 1.5; X = [-3.9, .5]
    for x in np.linspace(-4.1, 4.1, 5): strut(b, (x, .1, 0), (x, .1, z0 + S + .5), .1, .1, 'rust'); strut(b, (x, 2.0, 0), (x, .15, z0 + S * .8), .07, .07, 'rust'); strut(b, (x, 1.1, 0), (x, .15, z0 + .3), .06, .06, 'rust'); B.append(box(x, .1, (z0 + S) / 2, .06, .06, (z0 + S) / 2)); B.append(mbox(along((x, 2.0, 0), (x, .15, z0 + S * .8)), (1.6, 0, 0), (1.6, .04, .04)))
    for z in (z0 - .1, z0 + S * .33, z0 + S * .67, z0 + S + .15): strut(b, (-4.3, .02, z), (4.3, .02, z), .06, .08, 'rust')
    for i, k in enumerate('庫倉'):
        for p in ST[k]:
            for a in range(0, len(p) - 2, 2): P, Q = [(X[i] + p[a + j] / 10 * S, -.06, z0 + S - p[a + j + 1] / 10 * S) for j in (0, 2)]; strut(b, P, Q, .28, .07, 'redv') if False else strut(b, P, Q, .07, .30, 'lack')
        tubes(b, k, X[i], z0 + S, S, .028, 'putkilasi', y=-.13); B.append(box(X[i] + S / 2, -.05, z0 + S / 2, S / 2, .06, S / 2))
    s.put(b, 'k', 'fixed', 'steel', B); return s
# ------------------------------------------------------------------ the bank
def yinhang():
    """The bank: a hall two storeys high under a glass roof that has come down, a gallery round it at the height of the warehouse's first storey, a vault with its steel door open and its back wall blown in. Front = the quay."""
    s = town('yinhang'); s.ground = True; W, D, F, Z1, Z2, TH_ = 24.0, 20.0, .3, 5.8, 10.3, .5; o = Shell(s, W, D, TH_, 2.4); q = random.Random(19); inn = lambda d, p: 'papers'; HALL = (-6.5, 6.5, -5.5, 3.5)
    low, up = (1.35, 4.5), (Z1 + 1.0, Z1 + 3.3); two_ = ck.two('marmoriv', 'papers', F + 1.2)
    walls(s, 'w', W, D, TH_, F, Z1, 'ashlar', two_, {'s': [(x, 1.7, *low) for x in (-8.2, -4.2, 4.2, 8.2)], 'e': [(-6.5, 1.5, *low), (.5, 1.5, *low)], 'o': [(-6.5, 1.5, *low), (-1.5, 1.5, *low), (7.5, 1.5, *low)], 'n': [(-9, 1.2, 1.9, 3.7)]}, {'s': [(0, 2.6, 3.6)], 'e': [(3.0, 1.6, 2.5)], 'o': [(3.2, 1.6, 2.5)], 'n': [(9.2, 1.5, 2.5), (-2.2, 1.5, 1.95)]}, .3, q=q, bars=(4, 6), frame='trimstone')
    walls(s, 'v', W, D, TH_, Z1, Z2, 'greyl', ck.two('marmoriv', 'papers', Z1 + 1.0), {'s': [(x, 1.5, *up) for x in (-8.2, -4.2, 0, 4.2, 8.2)], 'e': [(2.5, 1.4, *up), (7.2, 1.4, *up)], 'o': [(x, 1.4, *up) for x in (-7, 0, 7)], 'n': [(-8, 1.4, *up), (-2.5, 1.4, *up), (8, 1.4, *up)]}, {'e': [(-3.0, 2.2, 2.6)], 'n': [(2.4, 1.3, 2.3)]}, .3, q=q, bars=(4, 5), frame='trimstone')
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'granite', .1)]; S = sides(W, D); B += steps(b, S[0], W / 2, 5.0, F, 2, 'granite', run=.42); B += steps(b, S[1], 6.0 + D / 2, 2.2, F, 1, 'granite'); B += steps(b, S[3], D / 2 - 3.2, 2.2, F, 1, 'granite'); B += steps(b, S[2], W / 2 - 9.2, 2.2, F, 1, 'granite'); B += steps(b, S[2], W / 2 + 2.2, 1.8, F, 1, 'granite'); s.put(b, 'base', 'fixed', 'rock', B)
    # floor of marble squares with a border, the vault on bare concrete
    b = MB(); X0, X1, Y0, Y1 = -W / 2 + TH_, W / 2 - TH_, -D / 2 + TH_, D / 2 - TH_; nx, ny = 20, 16; dx, dy = (X1 - X0) / nx, (Y1 - Y0) / ny
    for i in range(nx):
        for j in range(ny): x, y = X0 + i * dx, Y0 + j * dy; vault = abs(x + dx / 2) < 4 and y + dy / 2 > 4.9; m = 'renderdark' if vault else 'marmorim' if (i + j) % 2 or i in (0, nx - 1) or j in (0, ny - 1) else 'marmori'; quad(b, [(x, y, F), (x + dx, y, F), (x + dx, y + dy, F), (x, y + dy, F)], m, cell=2)
    s.put(b, 'fl', 'fixed', 'concrete', [box(0, 0, F - .1, W / 2 - .4, D / 2 - .4, .1)])
    # gallery with its stairs in the west and the east
    b = MB(); B = []; H = [HALL, (-11.4, -9.5, 1.5, 5.1), (9.5, 11.4, 1.5, 5.1)]; ck.floor_(b, B, X0 - .1, X1 + .1, Y0 - .1, Y1 + .1, Z1, H, 'parquet', 'whitel', .3, 1.3); s.put(b, 'gal', 'fixed', 'concrete', B)
    b = MB(); B = []; [ck.steps(b, B, a, a + 1.8, 8.1, 1.49, F, Z1, 25, 'marmori', 'whitel') for a in (-11.35, 9.55)]; s.put(b, 'st', 'fixed', 'stone', B); ck.railing(s, 'str', [[(-9.5, 7.8, F + .2), (-9.5, 1.7, Z1)], [(-9.45, 1.5, Z1), (-9.45, 5.15, Z1), (-11.4, 5.15, Z1)], [(9.5, 7.8, F + .2), (9.5, 1.7, Z1)], [(9.45, 1.5, Z1), (9.45, 5.15, Z1), (11.4, 5.15, Z1)]])
    P = [(sx * 6.75, y) for sx in (-1, 1) for y in (-5.75, -1.0, 3.75)] + [(sx * 2.4, y) for sx in (-1, 1) for y in (-5.75, 3.75)]
    b = MB(); B = []
    for x, y in P:
        for z0, z1, r in ((F, Z1 - .3, .33), (Z1, Z2 - .3, .26)):
            M = T(x, y); b.box((x, y, z0 + .09), (r * 2.7, r * 2.7, .18), 'marmorim', ch=.015); b.lathe([(r * 1.3, z0 + .18), (r * 1.32, z0 + .26), (r * 1.05, z0 + .33)], 'brass', 14, M=M); b.lathe([(r, z0 + .3), (r, (z0 + z1) / 2), (r * .9, z1 - .45)], 'marmoriv', 14, M=M); b.lathe([(r * .95, z1 - .46), (r * 1.15, z1 - .4), (r * 1.1, z1 - .3), (r * 1.45, z1 - .14)], 'brass', 14, M=M); b.box((x, y, z1 - .07), (r * 3.1, r * 3.1, .14), 'whitel', ch=.01); B.append(box(x, y, (z0 + z1) / 2, r * .92, r * .92, (z1 - z0) / 2))
    s.put(b, 'col', 'fixed', 'stone', B)
    # beam under the edge, parapet of stone panels above it: two of them are gone
    b = MB(); B = []; h = HALL
    for x0, x1, y0, y1 in ((h[0] - .5, h[1] + .5, h[2] - .5, h[2]), (h[0] - .5, h[1] + .5, h[3], h[3] + .5), (h[0] - .5, h[0], h[2], h[3]), (h[1], h[1] + .5, h[2], h[3])): ybox(b, x0, x1, y0, y1, Z1 - .62, Z1 - .29, 'whitel'); ybox(b, x0 - .02, x1 + .02, y0 - .02, y1 + .02, Z1 - .44, Z1 - .38, 'brass'); B.append(box((x0 + x1) / 2, (y0 + y1) / 2, Z1 - .46, (x1 - x0) / 2, (y1 - y0) / 2, .16))
    s.put(b, 'edge', 'fixed', 'concrete', B)
    runs = [((-6.75, -5.75), (-2.4, -5.75)), ((-2.4, -5.75), (2.4, -5.75)), ((2.4, -5.75), (6.75, -5.75)), ((6.75, -5.75), (6.75, -1)), ((6.75, -1), (6.75, 3.75)), ((6.75, 3.75), (2.4, 3.75)), ((2.4, 3.75), (-2.4, 3.75)), ((-2.4, 3.75), (-6.75, 3.75)), ((-6.75, 3.75), (-6.75, -1)), ((-6.75, -1), (-6.75, -5.75))]
    for i, (p, r) in enumerate(runs):
        if i in (3, 7): continue
        A = along((*p, Z1), (*r, Z1)); L = math.dist(p, r); b = MB(); b.box((L / 2, 0, .06), (L - .6, .2, .12), 'marmorim', ch=.01, M=A); b.box((L / 2, 0, .5), (L - .6, .12, .78), 'marmori', ch=.01, M=A); b.box((L / 2, 0, .94), (L - .56, .24, .1), 'marmorim', ch=.015, M=A); [b.box((L * k, sg * .065, .5), (L * .2, .015, .5), 'brass', ch=0, M=A) for k in (.27, .5, .73) for sg in (-1, 1)]; s.put(b, f'bal{i}', 'panel', 'stone', [mbox(A, (L / 2, 0, .5), (L / 2 - .28, .07, .5))], hp=170)
    # roof: flat ring, iron bones of the glass over the hall
    b = MB(); B = []; ck.floor_(b, B, X0 - .1, X1 + .1, Y0 - .1, Y1 + .1, Z2, [(h[0] - .1, h[1] + .1, h[2] - .1, h[3] + .1)], 'renderdark', 'whitel', .3, 1.6)
    for x0, x1, y0, y1 in ((-7, 7, -6, -5.6), (-7, 7, 3.6, 4), (-7, -6.6, -5.6, 3.6), (6.6, 7, -5.6, 3.6)): ybox(b, x0, x1, y0, y1, Z2, Z2 + .7, 'greyl'); B.append(box((x0 + x1) / 2, (y0 + y1) / 2, Z2 + .35, (x1 - x0) / 2, (y1 - y0) / 2, .35))
    ym, zt = -1.0, Z2 + 2.6; n = 10
    for i in range(n + 1):
        x = -6.8 + 13.6 * i / n
        for y in (-5.8, 3.8):
            if i in (4, 5, 6) and y < 0: k = .35 if i != 5 else .2; strut(b, (x, y, Z2 + .7), (x + .1, y + (ym - y) * k, Z2 + .7 + 1.9 * k - .1), .05, .1, 'rust'); continue
            strut(b, (x, y, Z2 + .7), (x, ym, zt), .05, .1, 'rust')
    strut(b, (-6.8, ym, zt), (6.8, ym, zt), .09, .16, 'rust')
    for y in (-5.8, 3.8):
        for k in (.33, .67): z = Z2 + .7 + 1.9 * k; [strut(b, (a, y + (ym - y) * k, z), (e, y + (ym - y) * k, z), .04, .06, 'rust') for a, e in (((-6.8, -1.6), (1.6, 6.8)) if y < 0 else ((-6.8, 6.8),))]
    for i in range(n):
        for k in range(3):
            for y in (-5.8, 3.8):
                if q.random() > .3 or (y < 0 and 3 <= i <= 6): continue
                x0, x1 = -6.8 + 13.6 * i / n, -6.8 + 13.6 * (i + 1) / n; g = lambda c: (y + (ym - y) * c, Z2 + .72 + 1.9 * c); (ya, za), (yb, zb) = g(k / 3), g((k + 1) / 3); PP = [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)]; PP = PP if y < 0 else PP[::-1]; quad(b, PP, 'sootglass', cell=9); quad(b, [(a, c, d - .006) for a, c, d in PP[::-1]], 'sootglass', cell=9)
    s.put(b, 'rf', 'fixed', 'steel', B)
    # outside: columns of the front, beams, parapet, name
    b = MB(); B = []
    for x in (-10.4, -6.2, -2.2, 2.2, 6.2, 10.4): M = T(x, -D / 2 - .42); b.box((x, -D / 2 - .42, .55), (1.0, 1.0, 1.5), 'ashlar', ch=.02); b.lathe([(.46, 1.3), (.47, 1.42), (.38, 1.55), (.38, 4), (.33, 8.2)], 'greyl', 16, M=M); b.lathe([(.35, 8.2), (.42, 8.28), (.36, 8.36), (.5, 8.62)], 'trimstone', 16, M=M); b.box((x, -D / 2 - .42, 8.71), (1.05, 1.05, .18), 'trimstone', ch=.015); B += [box(x, -D / 2 - .42, .65, .5, .5, .65), box(x, -D / 2 - .42, 5.0, .35, .35, 3.7)]
    b.box((0, -D / 2 - .42, 9.15), (22.0, 1.0, .7), 'greyl', ch=.02); b.box((0, -D / 2 - .5, 9.62), (22.5, 1.35, .24), 'trimstone', ch=.03); [b.box((-10.8 + .6 * i, -D / 2 - 1.0, 9.42), (.28, .25, .16), 'trimstone', ch=0) for i in range(37)]; B.append(box(0, -D / 2 - .42, 9.25, 11.2, .55, .48)); s.put(b, 'front', 'fixed', 'rock', B)
    b = MB(); B = []
    for d, M, L in zip('seno', S, (W, D, W, D)): b.box((L / 2, .2, Z2 + .75), (L, .4, 1.5), 'greyl', off=None, M=M); b.box((L / 2, .16, Z2 + 1.56), (L + .16, .62, .14), 'trimstone', ch=.02, M=M); b.box((L / 2, -.04, Z2 + .1), (L + .1, .2, .22), 'trimstone', ch=.02, M=M); b.box((L / 2, -.02, Z1 - .02), (L + .06, .12, .3), 'trimstone', ch=.02, M=M) if d != 's' else None; B.append(mbox(M, (L / 2, .2, Z2 + .78), (L / 2, .22, .8)))
    b.box((0, -D / 2 - .1, Z2 + 2.0), (8.0, .7, 1.4), 'greyl', ch=.03); b.box((0, -D / 2 - .1, Z2 + 2.76), (8.4, .9, .16), 'trimstone', ch=.02); B.append(box(0, -D / 2 - .1, Z2 + 2.0, 4, .35, .8)); [tubes(b, c, -3.0 + 1.55 * i, Z2 + 2.55, 1.45, .055, 'brass', y=-D / 2 - .5) for i, c in enumerate('BANK')]; s.put(b, 'par', 'fixed', 'rock', B)
    for d, p, w, h_ in (('s', 0, 2.6, 3.6), ('e', 3.0, 1.6, 2.5), ('o', 3.2, 1.6, 2.5), ('n', 9.2, 1.5, 2.5)): cdoor(s, 'd' + d, o.F[d], o.u(d, p), w, h_, TH_, F, 'darkwood', 100, 1, d == 's', .9 if d == 's' else 0, 'greyl')
    # counters with a brass grille, room for the clerks behind them
    for i, (a, e) in enumerate(((-6.2, -1.0), (1.0, 6.2))):
        b = MB(); L = e - a; xm = (a + e) / 2; b.box((xm, 1.7, F + .52), (L, .62, 1.04), 'marmorim', ch=.015); b.box((xm, 1.7, F + 1.07), (L + .1, .8, .07), 'marmori', ch=.012); [b.box((a + .5 + k * .9, 1.37, F + .55), (.6, .03, .7), 'marmoriv', ch=.008) for k in range(int(L / .9))]; s.put(b, f'cnt{i}', 'panel', 'stone', [box(xm, 1.7, F + .55, L / 2, .33, .55)], hp=300)
        b = MB(); [b.tube([(a + .1 + k * .13, 1.75, F + 1.1), (a + .1 + k * .13, 1.75, F + 1.85)], .008, 'brass', 4, caps=False) for k in range(int(L / .13)) if (k // 6) % 3 != 1 or i]; [strut(b, (a, 1.75, z), (e, 1.75, z), .03, .035, 'brass') for z in (F + 1.13, F + 1.86)]; [b.box((a + (e - a) * k / 3, 1.75, F + 1.5), (.07, .07, .85), 'brass', ch=.008) for k in range(4)]; s.put(b, f'gr{i}', 'window', 'steel', [box(xm, 1.75, F + 1.5, L / 2, .02, .4)], ghost=True, hp=30)
    # the vault
    b = MB(); B = []; V0, V1 = 4.9, Y1; dark = 'marmorim'; ck.wallh(b, B, T(-4, V0), 8, F, Z1 - .3, [(3.15, 4.85, F, F + 2.25)], dark, 'steel', .55, 1.4, 'steel'); ck.wallh(b, B, T(4, V0 + .02, rz=90), V1 - V0 - .02, F, Z1 - .3, [], 'papers', 'steel', .5, 1.4); ck.wallh(b, B, T(-4, V1, rz=-90), V1 - V0 - .02, F, Z1 - .3, [], 'papers', 'steel', .5, 1.4); s.put(b, 'vault', 'fixed', 'concrete', B)
    b = MB(); [sk(b, 'lokerot', (x, 0, F + 1.45), 1.75, 2.3, M) for M, xs in ((T(-3.48, V0 + .1) @ T(rz=90), (1.6, 3.4)), (T(3.48, V1) @ T(rz=-90), (.95, 2.75))) for x in xs]; [b.box((x, 0, F + z), (.5, .5, .36), 'steel', ch=.01, M=T(0, 0) @ T(px, py)) for x, z, px, py in ()]; s.put(b, 'boxes', 'window', 'steel', [box(0, V1 - .3, F + .1, .1, .1, .05)], ghost=True)
    b = MB(); C = T(-.0, V0 - .02, F + 1.28); b.lathe([(1.02, 0), (1.32, 0), (1.32, .12), (1.02, .16)], 'steel', 28, M=C @ T(rx=90)); DM = T(-1.18, V0 - .32, F + 1.28) @ T(rz=-112) @ T(1.12, 0, 0) @ T(rx=90); b.lathe([(0, -.2), (.98, -.2), (1.0, -.02), (1.14, 0), (1.14, .2), (1.05, .24), (0, .24)], 'steel', 28, M=DM); b.lathe([(.62, .24), (.66, .27), (.7, .24)], 'brass', 24, M=DM); [b.tube([(.95 * math.cos(a), .95 * math.sin(a), -.1), (1.2 * math.cos(a), 1.2 * math.sin(a), -.1)], .045, 'brass', 7, caps=True, M=DM) for a in np.arange(12) * math.pi / 6]; b.lathe([(.28, .42), (.31, .44), (.28, .46), (.25, .44), (.28, .42)], 'brass', 20, M=DM); [b.tube([(0, 0, .44), (.28 * math.cos(a), .28 * math.sin(a), .44)], .014, 'brass', 5, M=DM) for a in np.arange(5) * math.tau / 5]; b.tube([(0, 0, .24), (0, 0, .46)], .05, 'brass', 8, caps=True, M=DM); s.put(b, 'vdoor', 'fixed', 'steel', [mbox(DM, (0, 0, .02), (.8, .8, .2)), mbox(DM, (0, 0, .02), (1.05, .45, .2)), mbox(DM, (0, 0, .02), (.45, 1.05, .2))])
    # the glass roof on the floor, the ring of lamps that hung under it, bricks at the hole in the vault
    b = MB(); B = []
    for k in range(46): a, r = q.uniform(0, 6.28), 4.2 * math.sqrt(q.random()); x, y = .4 + r * math.cos(a), -1.6 + .75 * r * math.sin(a); w = q.uniform(.12, .5); M = T(x, y, F + q.uniform(.01, .07), rx=q.uniform(-9, 9), ry=q.uniform(-9, 9), rz=q.uniform(0, 180)); P4 = [(-w, -w * .6, 0), (w * .8, -w * .4, 0), (w * .5, w * .6, 0), (-w * .4, w * .3, 0)]; quad(b, P4, 'sootglass', M, cell=9)
    for k in range(7): a = q.uniform(0, 3.14); x, y = q.uniform(-3, 3.4), q.uniform(-3.6, 0.2); L = q.uniform(1.2, 2.6); strut(b, (x - L / 2 * math.cos(a), y - L / 2 * math.sin(a), F + .06), (x + L / 2 * math.cos(a), y + L / 2 * math.sin(a), F + q.uniform(.08, .5)), .05, .1, 'rust')
    M = T(2.6, -3.0, F + .34, rx=16, ry=9); b.lathe([(1.15, -.05), (1.25, 0), (1.15, .05), (1.05, 0), (1.15, -.05)], 'brass', 28, M=M); [b.tube([(0, 0, .1), (1.15 * math.cos(a), 1.15 * math.sin(a), 0)], .018, 'brass', 5, M=M) for a in np.arange(6) * math.pi / 3]; [b.lathe([(0, -.13), (.1, -.08), (.13, 0), (.1, .08), (0, .13)], 'milk' if False else 'enamel', 10, M=M @ T(1.15 * math.cos(a), 1.15 * math.sin(a), -.12)) for a in np.arange(12) * math.pi / 6 if q.random() < .7]
    s.put(b, 'glass', 'fixed', 'steel', [box(2.6, -3.0, F + .2, .8, .8, .2)]); b = MB(); B = []; heap(b, B, -2.2, 9.3, 2.6, 2.6, .34, 9, ('brick', 'ashlar', 'brick'), 22, 'tiilimurska', F); s.put(b, 'rub', 'fixed', 'brick', B)
    papersheap(b := MB(), -1, -4.2, F, 4, n=16, r=1.6); papersheap(b, 1.5, 3.0, F, 5, n=14, r=1.2); papersheap(b, .6, 7.0, F, 6, n=18, r=1.3); s.put(b, 'paper', 'window', 'wood', [box(0, 3.0, F + .01, .3, .3, .01)], ghost=True)
    # rooms under the gallery: desks, shelves, benches for those who wait
    table(s, 'desk0', -9.6, -7.6, F, 1.7, .85, 90, .77, 'darkwood'); table(s, 'desk1', 9.4, -7.4, F, 1.7, .85, 8, .77, 'darkwood'); chair(s, 'ch0', -8.5, -7.4, F, 80); chair(s, 'ch1', 9.7, -6.4, F, 170, tip=1); shelf(s, 'sh0', -7.6, 9.2, F, 1.6, 2.1, 0, 5, mat='darkwood'); shelf(s, 'sh1', 7.4, 9.2, F, 1.6, 2.1, 0, 5, mat='darkwood'); bench(s, 'be0', -2.9, -8.9, F, 2.0, 0, 'darkwood'); bench(s, 'be1', 2.9, -8.9, F, 2.0, 0, 'darkwood'); table(s, 'desk2', 0, 7.4, Z1, 2.2, 1.0, 4, .78, 'darkwood'); shelf(s, 'sh2', -4.4, 9.2, Z1, 1.6, 2.1, 0, 5, mat='darkwood')
    # iron stair behind the house: street, landing at the height of the terraces, gallery
    R = T(rz=90); y0, y1 = D / 2 + .5, D / 2 + 1.7; treads(s, 'x1', y0, y1, -11.9, -7.7, 0, 3.4, 17, M=R, rails=(1,)); treads(s, 'x2', y0, y1, -6.3, -3.4, 3.4, Z1, 12, M=R, rails=(1,)); b = MB(); B = []
    for a, e, z, y2 in ((6.3, 7.7, 3.4, y1), (1.4, 3.4, Z1, y1)):
        [b.box((x, (D / 2 + .02 + y2) / 2, z - .02), (.06, y2 - D / 2 - .02, .035), 'iron', ch=0) for x in np.arange(a + .03, e, .14)]; [strut(b, (a, y, z - .1), (e, y, z - .1), .06, .14, 'rust') for y in (D / 2 + .06, y2)]; B.append(box((a + e) / 2, (D / 2 + y2) / 2, z - .05, (e - a) / 2, (y2 - D / 2) / 2, .05)); [b.tube([(x, y2, 0), (x, y2, z)], .05, 'rust', 7) for x in (a + .05, e - .05)]; [B.append(box(x, y2, z / 2, .05, .05, z / 2)) for x in (a + .05, e - .05)]
    s.put(b, 'xp', 'fixed', 'steel', B); ck.railing(s, 'xr', [[(3.4, y1, Z1), (1.4, y1, Z1), (1.4, D / 2 + .1, Z1)]])
    [bulb(s, x, y, F + 4.2, f'lamp{i}') for i, (x, y) in enumerate(((-9, -3.5), (9, -3.5), (0, 7.6), (-8.2, 6.4)))]; bulb(s, 9, -7.6, Z1 + 3.2, 'lampy'); bulb(s, -9, -2, Z1 + 3.2, 'lampz')
    s.mark('door', 0, -D / 2 - 1.6, 0); return s
# ------------------------------------------------------------------ the lanes
UW, UD, LF, LZ, LE = 5.0, 11.5, .15, 3.5, 6.3; YF, YM, YR, YB = -5.75, -2.6, 2.3, 5.75; BR, BRR = 'harmaatiili', 'punatiili'
def wx(b, B, M, L, z0, K, holes, th, out, inn, seed=0, rough=.32):
    """Wall whose upper edge follows the knots K = [(x, height)], ragged where it is broken. Outer face at y = 0."""
    A = M @ T(0, th / 2); top = knots(K, rough, seed)
    def face(sg, m):
        def f(b_, a, e, z, ua, ue):
            P = band(a, e, z, ua, ue, -9, 99)
            if P: P = P if sg < 0 else P[::-1]; b_.add([(x, sg * th / 2, z_) for x, z_ in P], [tuple(range(len(P)))], [[(x, z_) for x, z_ in P]], m, M=A)
        return f
    wallx(b, B, A, 0, L, z0, top, holes, th, face(-1, out), face(1, inn), cuts=[k * 1.5 for k in range(1, int(L / 1.5) + 1)])
def stonegate(b, B, x, w=1.36, h=2.62, M=None, name=None, z=0):
    """Frame of a lane house's gate: jambs and lintel of stone, a brick bow with a carved field above it."""
    M = M or I4
    for sg in (-1, 1): b.box((x + sg * (w / 2 + .15), -.03, z + h / 2), (.3, .42, h), 'trimstone', ch=.02, M=M); b.box((x + sg * (w / 2 + .42), -.05, z + 1.75), (.2, .16, 3.5), BRR, ch=0, M=M); B.append(mbox(M, (x + sg * (w / 2 + .15), 0, z + h / 2), (.15, .2, h / 2)))
    b.box((x, -.03, z + h + .16), (w + .6, .42, .32), 'trimstone', ch=.02, M=M); b.box((x, -.08, z + h + .4), (w + 1.1, .3, .12), 'trimstone', ch=.015, M=M); R = (w + 1.0) / 2; n = 10; c = z + h + .46; P = [(x + R * math.cos(math.pi * i / n), c + R * .72 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    b.add([(a, -.1, e) for a, e in P], [tuple(range(n + 1))[::-1]], [[(a, e) for a, e in P][::-1]], 'greyl', M=M); b.add([(a, .32, e) for a, e in P], [tuple(range(n + 1))], [[(a, e) for a, e in P]], BR, M=M)
    for (a, e), (f, g) in zip(P, P[1:]): b.add([(a, .32, e), (a, -.1, e), (f, -.1, g), (f, .32, g)], [(0, 1, 2, 3)], [[(0, 0), (.4, 0), (.4, .3), (0, .3)]], BRR, M=M); strut(b, (a, -.12, e), (f, -.12, g), .12, .14, 'trimstone', M)
    b.lathe([(0, .05), (.2, .05), (.26, 0), (.32, .03), (.34, 0)], 'trimstone', 12, M=M @ T(x, -.1, c + R * .3) @ T(rx=90)); B.append(mbox(M, (x, .1, z + h + .7), (w / 2 + .4, .2, .7)))
def gateleaf(s, id, M, x, w, h, z, open_, hinge):
    b = MB(); L = M @ T(x + hinge * w / 2, .2, z) @ T(rz=-hinge * open_) @ T(-hinge * w / 2, 0, h / 2); b.box((0, 0, 0), (w - .02, .06, h - .03), 'dark', ch=.006, grain=2, M=L); [b.box((0, -.035, k * h), (w - .06, .015, .07), 'darkwood', ch=0, M=L) for k in (-.42, 0, .42)]
    for sy in (-1, 1): b.lathe([(.05, 0), (.075, .012), (.05, .024)], 'brass', 10, M=L @ T(-hinge * (w / 2 - .14), sy * .05, 0) @ T(rx=90))
    s.put(b, id, 'door', 'wood', [mbox(L, (0, 0, 0), (w / 2 - .02, .035, h / 2 - .02))], hp=60)
def casement(b, M, x, w, z0, z1, q, y=0, paper=.0, open_=0, mat='lack', panes=3):
    """Lattice casement with glass: wooden frame, bars, some panes gone."""
    L = M @ T(x, y, 0); hw = w / 2
    if open_: L = M @ T(x - hw, y, 0) @ T(rz=open_) @ T(hw, 0, 0)
    for a in (-hw + .025, hw - .025): b.box((a, 0, (z0 + z1) / 2), (.05, .055, z1 - z0), mat, ch=0, M=L)
    for z in (z0 + .025, z1 - .025): b.box((0, 0, z), (w, .055, .05), mat, ch=0, M=L)
    b.box((0, 0, (z0 + z1) / 2), (.028, .035, z1 - z0), mat, ch=0, M=L); H = (z1 - z0) / panes; [b.box((0, 0, z0 + H * k), (w, .035, .028), mat, ch=0, M=L) for k in range(1, panes)]
    for k in range(panes):
        for sx in (-1, 1):
            if q.random() < paper: a, e = (0, hw) if sx > 0 else (-hw, 0); P = [(a, 0, z0 + H * k), (e, 0, z0 + H * k), (e, 0, z0 + H * (k + 1)), (a, 0, z0 + H * (k + 1))]; quad(b, P, 'sootglass', L, cell=9); quad(b, [(x_, .004, z_) for x_, _, z_ in P[::-1]], 'sootglass', L, cell=9)
def rivi(name, plan, seed=0, ends='gg', holes=(), stair=True):
    """A row of lane houses with stone gates. plan: one letter a house: o = open (yard, room, kitchen, stairs, terrace), k = shut, r = burnt out, x = burnt down. holes: numbers of the walls (1 = between the first two) that somebody has broken through."""
    s = town(name); s.sky = .62; q = random.Random(seed * 7 + 3); n = len(plan); W = n * UW; X = [-W / 2 + UW * i for i in range(n + 1)]; Q = 'ok'; whole = [c in Q for c in plan]; tall = lambda i: 0 <= i < n and whole[i]
    # ---- ground: foot, yard, rooms
    b = MB(); B = [foot(b, -W / 2, W / 2, YF, YB, LF, 'wallstone', .06)]
    for i, c in enumerate(plan):
        a, e = X[i], X[i + 1]
        for y0, y1, m in ((YF + .3, YM, 'paving'), (YM, YR, 'floor' if c == 'o' else 'sora'), (YR, YB - .2, 'paving')):
            if c == 'k' and m != 'paving': continue
            if c in 'rx': m = 'sora'
            nx, ny = 4, max(2, round((y1 - y0) / 1.25)); [quad(b, [(a + UW * u / nx, y0 + (y1 - y0) * v / ny, LF + .006), (a + UW * (u + 1) / nx, y0 + (y1 - y0) * v / ny, LF + .006), (a + UW * (u + 1) / nx, y0 + (y1 - y0) * (v + 1) / ny, LF + .006), (a + UW * u / nx, y0 + (y1 - y0) * (v + 1) / ny, LF + .006)], m, cell=1.25) for u in range(nx) for v in range(ny)]
    s.put(b, 'fl', 'fixed', 'rock', B)
    # ---- front wall with its gates, wall to the back lane
    b = MB(); B = []; g = [X[i] + UW / 2 for i in range(n)]; hf = 4.25; low = lambda i: {'o': hf, 'k': hf, 'r': 3.9, 'x': 1.0}[plan[i]]; Kf, Kb = [], []
    for i in range(n):
        for u in (.02, .5, .98): Kf.append((UW * (i + u), hf if whole[i] else (low(i) if u == .5 or plan[i] == 'r' else low(i) * .8) - q.uniform(0, .5))); Kb.append((UW * (n - 1 - i + u), 0))
    Kf[0], Kf[-1] = (0, Kf[0][1]), (W, Kf[-1][1]); gh = [(UW * i + UW / 2 - .68, UW * i + UW / 2 + .68, LF, LF + 2.62) for i in range(n)]; Mf = T(-W / 2, YF)
    if all(whole): ck.wallh(b, B, Mf, W, LF, hf, gh, BR, 'greyl', .3, 1.6, BR)
    else: wx(b, B, Mf, W, LF, Kf, gh, .3, BR, 'greyl' if 'o' in plan else BR, seed)
    [stonegate(b, B, UW * i + UW / 2, M=Mf @ T(0, .0), z=LF) for i in range(n)]
    for i in range(n):
        if whole[i]: a = X[i] - (0 if i else .02); b.box((X[i] + UW / 2, YF + .15, hf + .05), (UW, .52, .1), 'wallbrick', ch=0); b.tube([(X[i], YF + .15, hf + .14), (X[i + 1], YF + .15, hf + .14)], .12, 'tongwa', 7)
        if whole[i]: [b.box((X[i] + k, YF - .02, 3.35), (.9, .05, .18), BRR, ch=0) for k in (.45, UW - .45)]
    Mb = T(W / 2, YB, rz=180); bd = lambda i: UW * (n - 1 - i) + (UW / 2 + 1.35); hb = [(bd(i) - .48, bd(i) + .48, LF, LF + 2.1) for i in range(n)] + [(UW * (n - 1 - i) + 1.0, UW * (n - 1 - i) + 1.9, LF + 1.35, LF + 2.2) for i in range(n)]
    Kb = [(UW * (n - 1 - i + u), 4.4 if whole[i] else (2.7 if plan[i] == 'r' else .7) + q.uniform(-.3, .5)) for i in range(n)[::-1] for u in (.02, .5, .98)]; Kb[0], Kb[-1] = (0, Kb[0][1]), (W, Kb[-1][1])
    if all(whole): ck.wallh(b, B, Mb, W, LF, 4.4, hb, BR, 'greyl', .25, 1.6, BR)
    else: wx(b, B, Mb, W, LF, Kb, hb, .25, BR, 'palow', seed + 3)
    for i in range(n):
        if whole[i]: b.box((X[i] + UW / 2, YB - .125, 4.44), (UW, .36, .1), 'trimstone', ch=0)
    s.put(b, 'wa', 'fixed', 'brick', B)
    for i in range(n):
        c = plan[i]
        if c in 'ok': [gateleaf(s, f'gl{i}{j}', Mf, UW * (i + .5) + h * .34, .67, 2.6, LF, 100 if c == 'o' else 0, h) for j, h in enumerate((-1, 1))]
        if c in 'ok': gateleaf(s, f'bl{i}', Mb, bd(i), .94, 2.08, LF, 96 if c == 'o' else 0, 1); b = MB(); pane(b, UW * (n - 1 - i) + 1.0, UW * (n - 1 - i) + 1.9, LF + 1.35, LF + 2.2, 3, 2, q, .4, Mb, .12); s.put(b, f'bw{i}', 'window', 'glass', [mbox(Mb, (UW * (n - 1 - i) + 1.45, .12, LF + 1.77), (.45, .03, .42))], ghost=True, hp=10)
    # ---- walls between the houses, gables at the ends
    b = MB(); B = []; D3 = [(YF + .3, YM), (YM, YR), (YR, YB - .25)]; ym = (YM + YR) / 2
    for i in range(n + 1):
        end = i in (0, n); t = .3 if end else .24; x = X[i] + (0 if i == 0 else t / 2 if i < n else t); L_, R_ = tall(i - 1), tall(i); M = T(X[i] + (t if i == 0 else t / 2 if not end else 0), 0) @ T(rz=90); o, m = (('palow', 'palow') if not (L_ or R_) else ('papers', 'papers')); out, inn = (o, o)
        if i == 0: M = T(X[0], 0) @ T(rz=-90) @ T(0, 0); yy = lambda y: -y
        elif i == n: M = T(X[n], 0) @ T(rz=90); yy = lambda y: y
        else: M = T(X[i] + t / 2, 0) @ T(rz=90); yy = lambda y: y
        hol = [(yy(-.9) - .8, yy(-.9) + .8, LF, LF + 1.95)] if i in holes else []
        def seg(y0, y1, z1, h=(), a=None, c=None): a_, e_ = sorted((yy(y0), yy(y1))); ck.wallh(b, B, M @ T(a_, 0), e_ - a_, LF, z1, [(p - a_, r - a_, u, v) for p, r, u, v in h], a or (BR if end else o), c or o, t, 1.5, BR)
        if L_ or R_:
            if hol: qh = random.Random(seed * 7 + i); xm = X[i] + t / 2; [b.box((xm, -.9 + sg * (.8 - d / 2 + .01), LF + .13 + .15 * k), (t + .02, d, .14), BRR if qh.random() < .5 else BR, (0, 0, qh.uniform(-3, 3)), ch=.01) for sg in (-1, 1) for k in range(13) for d in (qh.uniform(.03, .2 if k > 1 else .3),)]; [b.box((xm, -.9 - .7 + .2 * k, LF + 1.95 - d / 2), (t + .02, .19, d), BRR if qh.random() < .5 else BR, (qh.uniform(-4, 4), 0, 0), ch=.01) for k in range(8) for d in (qh.uniform(.03, .17),)]  # torn edges
            seg(YF + .3, YM, 4.1, (), None, 'greyl'); seg(YR, YB - .25, 4.35 if end else 3.3, (), None, 'greyl'); seg(YM, YR, LE, hol)
            # stepped gable above the roof
            for y0, y1, z0, z1 in ((YM - .25, YR + .25, LE, LE + .55), (ym - 1.55, ym + 1.55, LE + .55, LE + 1.45), (ym - .6, ym + .6, LE + 1.45, LE + 2.1)):
                if not end and z0 > LE: z1 -= .15
                a_, e_ = sorted((yy(y0), yy(y1))); ck.wallh(b, B, M @ T(a_, 0), e_ - a_, z0, z1, [], 'greyl' if end else BR, 'whitel' if not end else 'papers', t, 1.6)
                for ya in ((y0, y1) if z0 == LE else (y0, y1)): v = [(ya, 0, z0), (ya, t, z0), (ya, t, z1), (ya, 0, z1)]; quad(b, [(yy(p), k, z) for p, k, z in v], BR, M, cell=2); quad(b, [(yy(p), k + .0, z) for p, k, z in v[::-1]], BR, M, cell=2)
                w0, w1 = (yy(y0 - .06), yy(y1 + .06)); b.box(((w0 + w1) / 2, t / 2, z1 + .04), (abs(w1 - w0), t + .22, .08), 'wallbrick', ch=0, M=M)
                spans = [(y0 - .06, y1 + .06)] if z1 > LE + 1.8 else ([(y0 - .06, ym - 1.5), (ym + 1.5, y1 + .06)] if z0 == LE else [(y0 - .06, ym - .55), (ym + .55, y1 + .06)])
                for p, r in spans: b.tube([(yy(p), t / 2, z1 + .1), (yy(r), t / 2, z1 + .1)], .11, 'tongwa', 7, caps=True, M=M)
        else:
            top = 3.4 if 'r' in (plan[i - 1:i] + plan[i:i + 1]) else 1.1; a0, a1 = sorted((yy(YF + .3), yy(YB - .25))); K = [(0, top * q.uniform(.6, .9)), (2.4, top * q.uniform(.6, 1)), (4.2, top * q.uniform(1.1, 1.7)), (6.5, top * q.uniform(.9, 1.5)), (8.4, top * q.uniform(.4, .8)), (a1 - a0, top * q.uniform(.5, .8))]; wx(b, B, M @ T(a0, 0), a1 - a0, LF, K, [(p - a0, r - a0, u, v) for p, r, u, v in hol], t, BR if end else 'palow', 'palow', seed + i * 3)
    s.put(b, 'pw', 'fixed', 'brick', B)
    # ---- the houses themselves
    for i, c in enumerate(plan):
        a, e = X[i], X[i + 1]; x = a + UW / 2; w = UW - .24
        if c in 'rx':
            b = MB(); B = []; heap(b, B, x + q.uniform(-.7, .7), q.uniform(-.8, .6), 4.4, 5.4, .75 if c == 'r' else .5, seed + i, ('brick', 'palob', 'char'), 34, 'tiilimurska', LF); heap(b, B, x + q.uniform(-1.2, 1.2), 4.0, 3.2, 2.6, .4, seed + i + 9, ('brick', 'tongwa', 'palob'), 16, 'sora', LF)
            for k in range(6 if c == 'r' else 3): u = q.uniform(-1.7, 1.7); ya, yb_ = q.uniform(-2.2, .2), q.uniform(.4, 2.2); za = LF + q.uniform(.1, .5); strut(b, (x + u, ya, za), (x + u + q.uniform(-1.4, 1.4), yb_, za + (q.uniform(.4, 2.3) if c == 'r' else q.uniform(.1, .5))), .14, .16, 'char')
            s.put(b, f'hp{i}', 'fixed', 'brick', B); continue
        # timber front, two storeys
        b = MB(); B = []; y = YM; Mx = T(x, y)
        for u in (-w / 2 + .09, -.72, .72, w / 2 - .09): b.box((x + u, y, (LF + LE) / 2), (.17, .17, LE - LF), 'lack', ch=0, grain=2); B.append(box(x + u, y, (LF + LE) / 2, .085, .085, (LE - LF) / 2))
        for z, h in ((LF + 2.45, .14), (LZ - .16, .3), (LZ + .86, .1), (LE - .1, .22)): b.box((x, y, z), (w, .15, h), 'lack', ch=0, grain=0); B.append(box(x, y, z, w / 2, .075, h / 2))
        for sg in (-1, 1): m = x + sg * (.72 + w / 2) / 2; ww = w / 2 - .72; b.box((m, y, LF + .42), (ww, .24, .84), BR, ch=0); B.append(box(m, y, LF + .42, ww / 2, .12, .42))
        b.box((x, y, LZ + .43), (w, .06, .86), 'lack', ch=0, grain=0); B.append(box(x, y, LZ + .43, w / 2, .04, .43)); s.put(b, f'tf{i}', 'fixed', 'wood', B)
        for j, (cx, ww, z0, z1) in enumerate([(sg * (.72 + w / 2) / 2 + k * .43, .83, LF + .86, LF + 2.38) for sg in (-1, 1) for k in (-.5, .5)] + [(-w / 2 + .18 + (w - .36) * (k + .5) / 6, (w - .36) / 6 - .02, LZ + .92, LE - .22) for k in range(6)]):
            b = MB(); casement(b, Mx, cx, ww, z0, z1, q, 0, .45 if c == 'o' else .85, (q.choice((0, 0, -70, 0)) if c == 'o' else 0), 'lack'); s.put(b, f'cs{i}{j}', 'window', 'wood', [mbox(Mx, (cx, 0, (z0 + z1) / 2), (ww / 2, .03, (z1 - z0) / 2))], hp=9, ghost=False)
        [pan(s, f'tp{i}{j}', Mx, sg * .36, .68, LF + 2.53, LZ - .32, 'win') for j, sg in enumerate((-1, 1))]
        [wing(s, f'dw{i}{j}', Mx, sg * .33, .64, 2.3, LF, sg, 98 if c == 'o' else 0, .0) for j, sg in enumerate((-1, 1))]
        # rear wall of the main house, with doors to the kitchen and out on the terrace
        b = MB(); B = []; U = lambda v: w / 2 - v; hol = [(U(1.8) - .46, U(1.8) + .46, LF, LF + 2.1), (U(-1.6) - .46, U(-1.6) + .46, LZ, LZ + 2.05), (U(.6) - .5, U(.6) + .5, LZ + .95, LZ + 2.05)] if c == 'o' else [(U(-1.6) - .46, U(-1.6) + .46, LZ, LZ + 2.05), (U(.6) - .5, U(.6) + .5, LZ + .95, LZ + 2.05)]; ck.wallh(b, B, T(x + w / 2, YR + .11, rz=180), w, LF, LE, hol, BR, 'papers', .22, 1.5, 'whitel')
        # floor of the upper storey, terrace over the kitchen
        ck.floor_(b, B, x - w / 2 - .02, x + w / 2 + .02, YM + .07, YR - .1, LZ, [(x - .9, x + 1.65, 1.05, YR - .1)] if c == 'o' else [], 'floor', 'planks', .16, 1.3); s.put(b, f'rw{i}', 'fixed', 'brick', B)
        b = MB(); B = []; ck.floor_(b, B, a - (.0 if i else -.28), e - (0 if i < n - 1 else .28), YR + .1, YB - .22, LZ, [], 'paving', 'whitel', .18, 1.3); s.put(b, f'te{i}', 'fixed', 'concrete', B)
        if c == 'o':
            b = MB(); B = []; k = 15; r, h = 3.0 / k, (LZ - LF) / k
            for j in range(k): b.box((x - 1.4 + r * (j + .5), 1.62, LF + h * (j + 1) - .02), (r + .03, 1.12, .04), 'darkwood', ch=0, grain=1); B.append(box(x - 1.4 + r * (j + .5), 1.62, LF + h * (j + 1) - .11, r / 2 + .01, .57, .11))
            [strut(b, (x - 1.4, yy_, LF + .1), (x + 1.6, yy_, LZ - .05), .05, .24, 'darkwood') for yy_ in (1.05, 2.17)]; s.put(b, f'st{i}', 'fixed', 'wood', B)
            rail(s, f'ra{i}', [(x + .4, .97), (x - .93, .97), (x - .93, YR - .12)], LZ, .9, 'darkwood')
            # what stands in the rooms
            v = (seed + i) % 3; table8(s, f'ta{i}', x + (-.9 if v else .8), -1.45 + .1 * v, LF, 6 + 30 * v); bench(s, f'be{i}', x + (-.9 if v else .8), -2.15 + .1 * v, LF, 1.1, 6 + 30 * v, 'lack'); zao(s, f'zo{i}', x + 1.35 - (1.0 if v == 1 else 0) - 2.6 * (v == 2), YB - .72, LF, 0); b = MB(); [jar(b, x - 2.0 + .62 * j, YB - .62 - .1 * j, LF, .26, .6) for j in range(2 if v == 2 else 0)]; jar(b, x - 1.95, YF + .75, LF, .36, .8); jar(b, x + 2.0, YM - .5, LF, .3, .5); s.put(b, f'ja{i}', 'panel', 'stone', [box(x - 1.95, YF + .75, LF + .4, .3, .3, .4), box(x + 2.0, YM - .5, LF + .25, .25, .25, .25)], hp=30)
            bed(s, f'bd{i}', x + 1.5, -1.45, LZ, 0, 'lack'); scroll(s, f'sc{i}', T(x - w / 2 + .03, -1.0, 0, rz=90), 0, LZ + 1.45, 'fu' if v else 'shou')
            lantern(s, x, -1.0, LF + 2.35, f'lamp{i}'); (v != 1) and lantern(s, x - .6, 0, LZ + 1.9, f'lampy{i}')
        # roof
        b = MB(); B = []; P = 27; t = math.tan(rad(P)); hd = (YR - YM) / 2 + .42; zt = LE + .1 + (YR - YM) / 2 * t
        for sg in (-1, 1):
            for j in range(2):
                y0, y1 = ym + sg * hd * (1 - j / 2), ym + sg * hd * (1 - (j + 1) / 2); f = lambda v: zt - abs(v - ym) * t; Pq = [(a, y0, f(y0)), (e, y0, f(y0)), (e, y1, f(y1)), (a, y1, f(y1))]; uv = [(a, 0), (e, 0), (e, 1.4), (a, 1.4)]; Pq, uv = (Pq, uv) if sg < 0 else (Pq[::-1], uv[::-1])
                for g0 in range(2): f0, f1 = g0 / 2, (g0 + 1) / 2; lx = lambda p, f_: (a + (e - a) * f_, p[1], p[2]); y_, zz = (y0, f(y0)), (y1, f(y1)); R4 = [(a + UW * f0, *y_), (a + UW * f1, *y_), (a + UW * f1, *zz), (a + UW * f0, *zz)]; uu = [(UW * f0, j * 1.4), (UW * f1, j * 1.4), (UW * f1, j * 1.4 + 1.4), (UW * f0, j * 1.4 + 1.4)]; quad(b, R4 if sg < 0 else R4[::-1], 'tongwa', None, uu if sg < 0 else uu[::-1], 1.2); under = [(p, r, z - .1) for p, r, z in R4[::-1]]; quad(b, under if sg < 0 else under[::-1], 'planks', cell=1.2)
            A = along((x, ym + sg * hd, zt - hd * t), (x, ym, zt)); B.append(mbox(A, (hd / math.cos(rad(P)) / 2, 0, -.05), (hd / math.cos(rad(P)) / 2, UW / 2, .06))); ye = ym + sg * hd; b.box((x, ye, zt - hd * t - .06), (UW - .02, .05, .16), 'lack', ch=0, grain=0)
        b.box((x, ym, zt + .06), (UW - .3, .2, .2), 'wallbrick', ch=0); b.tube([(a + .1, ym, zt + .2), (e - .1, ym, zt + .2)], .1, 'tongwa', 7); [strut(b, (a + .1, yy_, zt - abs(yy_ - ym) * t - .2), (e - .1, yy_, zt - abs(yy_ - ym) * t - .2), .13, .15, 'lack') for yy_ in (YM + .75, ym, YR - .75)]; s.put(b, f'ro{i}', 'fixed', 'wood', B)
        # poles with washing over the terrace
        if (seed + i) % 2 == 0:
            b = MB(); z = LZ + 2.1; [b.tube([(a + .5, yy_, LZ), (a + .5, yy_, z + .1)], .025, 'bambu', 5) for yy_ in (3.0, 5.2)]; [b.tube([(e - .5, yy_, LZ), (e - .5, yy_, z + .1)], .025, 'bambu', 5) for yy_ in (3.0, 5.2)]; [b.tube([(a + .2, yy_, z), (e - .2, yy_, z)], .02, 'bambu', 5) for yy_ in (3.0, 5.2)]; yy_ = 5.2 if q.random() < .5 else 3.0; xx = a + .9
            while xx < e - 1.3: ww = q.uniform(.5, .95); hh = q.uniform(.6, 1.1); m = q.choice(('kangasb', 'linen', 'kangasg', 'kangas', 'linen')); PQ = [(xx, yy_ - .02, z - hh), (xx + ww, yy_ - .02, z - hh * q.uniform(.92, 1)), (xx + ww, yy_, z + .01), (xx, yy_, z + .01)]; quad(b, PQ, m, cell=.6); quad(b, [(p, r + .012, zz) for p, r, zz in PQ[::-1]], m, cell=.6); xx += ww + q.uniform(.1, .4)
            s.put(b, f'wash{i}', 'window', 'wood', [box(x, yy_, z - .4, UW / 2 - .5, .02, .4)], ghost=True, hp=20)
    return s
def lilong_a(): return rivi('lilong_a', 'kook', 1, holes=(2,))
def lilong_b(): return rivi('lilong_b', 'okko', 2)
def lilong_c(): return rivi('lilong_c', 'oor', 4, holes=(1, 2))
def lilong_r(): return rivi('lilong_r', 'rrxr', 5, holes=(1,))
def lilong_x(): return rivi('lilong_x', 'xrxx', 6)
# ------------------------------------------------------------------ the tea house
def redlamp(s, x, y, z, id, r=.17, cord=.3):
    b = MB(); b.lathe([(r * .4, -r), (r * .85, -r * .62), (r, 0), (r * .85, r * .62), (r * .4, r)], 'punalyhty', 10, M=T(x, y, z)); [b.lathe([(0, dz - .015), (r * .45, dz - .015), (r * .45, dz + .015), (0, dz + .015)], 'brass', 8, M=T(x, y, z)) for dz in (-r - .01, r + .01)]; b.tube([(x, y, z + r), (x, y, z + r + cord)], .006, 'iron', 4); b.tube([(x, y, z - r - .2), (x, y, z - r)], .012, 'punalyhty', 4); s.put(b, id, 'window', 'glass', [box(x, y, z, r * .8, r * .8, r)], ghost=True, hp=3); s.mark('lamp', x, y, z)
def swing(b, B, X, Y, Lr, ze, zr, lift=.75, cover='tongwa', under='planks', n=12, m=5):
    """Hipped roof whose corners swing up like a bird about to fly. X, Y = half the eaves, Lr = length of the ridge."""
    for k in range(4):
        long = k % 2 == 0; M = T(rz=90 * k); A, C, R0 = (X, Y, Lr / 2) if long else (Y, X, 0); v, uv = [], []
        for j in range(m + 1):
            r = j / m; half = R0 + (A - R0) * r if long else A * r; off = C * r if long else Lr / 2 + (C - Lr / 2) * r
            for i in range(n + 1): t = -1 + 2 * i / n; x = t * max(half, .02); c = max(0, (abs(x) - A * .42) / (A * .58)); v.append((x, -off, zr - (zr - ze) * r ** .8 + lift * c ** 3 * r ** 3)); uv.append((x, -off * 1.18))
        f = [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(m) for i in range(n)]; b.add(v, f, [[uv[q] for q in g] for g in f], cover, True, M); b.add([(x, y, z - .09) for x, y, z in v], [g[::-1] for g in f], [[uv[q] for q in g[::-1]] for g in f], under, True, M); e = v[-(n + 1):]
        for i in range(n): p, q = e[i], e[i + 1]; quad(b, [(p[0], p[1], p[2] - .13), (q[0], q[1], q[2] - .13), (q[0], q[1], q[2] + .05), (p[0], p[1], p[2] + .05)], 'lack', M, [(p[0], 0), (q[0], 0), (q[0], .1), (p[0], .1)], 9)
        P = [v[j * (n + 1) + n] for j in range(m + 1)]; q0 = P[-1]; b.tube([(x, y, z + .08) for x, y, z in P] + [(q0[0] + .22, q0[1] - .22, q0[2] + .28)], .09, cover, 7, caps=True, M=M)
        for j in range(3): r0, r1 = j / 3, (j + 1) / 3; ha = R0 + (A - R0) * (r0 + r1) / 2 if long else A * (r0 + r1) / 2; o0, o1 = (C * r0, C * r1) if long else (Lr / 2 + (C - Lr / 2) * r0, Lr / 2 + (C - Lr / 2) * r1); g = lambda r: zr - (zr - ze) * r ** .8; B.append(mbox(M @ along((0, -o1, g(r1)), (0, -o0, g(r0))), (math.hypot(o1 - o0, g(r1) - g(r0)) / 2, 0, -.06), (math.hypot(o1 - o0, g(r1) - g(r0)) / 2 + .03, ha, .08)))
    h = .34; b.box((0, 0, zr + .1), (Lr + .3, .2, h), 'wallbrick', ch=0); b.tube([(-Lr / 2 - .3, 0, zr + .3), (Lr / 2 + .3, 0, zr + .3)], .12, cover, 8, caps=True)
    for sg in (-1, 1): b.tube([(sg * (Lr / 2 - .1), 0, zr + .3), (sg * (Lr / 2 + .25), 0, zr + .42), (sg * (Lr / 2 + .45), 0, zr + .75), (sg * (Lr / 2 + .3), 0, zr + 1.0), (sg * (Lr / 2 + .12), 0, zr + .9)], .075, 'wallbrick', 7, caps=True)
def chalou():
    """Two storeys of red lacquer on a foot of stone, a gallery all round the upper one, a roof with swinging corners. Both long sides stand open: front = the quay, back = the garden."""
    s = town('chalou'); s.sky = .7; q = random.Random(23); W, D, F, Z1, ZE = 14.0, 9.4, .6, 4.1, 7.0; IX, IY = 5.2, 2.95; CX = [-6.6, -4.4, -2.2, 0, 2.2, 4.4, 6.6]; CX = [-6.6, -4.3, -1.6, 1.6, 4.3, 6.6]; CY = [-4.3, -1.5, 1.5, 4.3]; S = sides(W, D)
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'wallstone', .08, .9, .3)]; B += steps(b, S[0], W / 2, 3.4, F, 3, 'trimstone', run=.34); B += steps(b, S[2], W / 2, 3.4, F, 3, 'trimstone', run=.34); B += steps(b, S[1], D / 2, 2.2, F, 3, 'trimstone', run=.34)
    nx, ny = 11, 8; [quad(b, [(-W / 2 + .3 + (W - .6) * i / nx, -D / 2 + .3 + (D - .6) * j / ny, F), (-W / 2 + .3 + (W - .6) * (i + 1) / nx, -D / 2 + .3 + (D - .6) * j / ny, F), (-W / 2 + .3 + (W - .6) * (i + 1) / nx, -D / 2 + .3 + (D - .6) * (j + 1) / ny, F), (-W / 2 + .3 + (W - .6) * i / nx, -D / 2 + .3 + (D - .6) * (j + 1) / ny, F)], 'paving', cell=1.3) for i in range(nx) for j in range(ny)]; s.put(b, 'foot', 'fixed', 'rock', B)
    # posts: an outer ring that carries the gallery and the eaves, an inner one round the rooms
    b = MB(); B = []; ring = [(x, y) for x in CX for y in (CY[0], CY[-1])] + [(x, y) for x in (CX[0], CX[-1]) for y in CY[1:-1]]; inner_ = [(x, y) for x in (-IX, -1.7, 1.7, IX) for y in (-IY, IY)]
    for x, y in ring: pillar(b, x, y, F, ZE + .15, .12); B.append(box(x, y, (F + ZE) / 2, .11, .11, (ZE - F) / 2))
    for x, y in inner_: pillar(b, x, y, F, ZE + .5, .14); B.append(box(x, y, (F + ZE) / 2, .13, .13, (ZE - F) / 2))
    s.put(b, 'post', 'fixed', 'wood', B)
    # painted beams under the gallery and under the eaves
    b = MB(); B = []
    for z, h in ((Z1 - .32, .34), (ZE - .12, .3)):
        for y, sg in ((CY[0], -1), (CY[-1], 1)): b.box((0, y, z), (13.2, .16, h), 'lack', ch=0, grain=0); [hn(b, 'beam', (0, -.09, 0), 2.6 if 0 else 4.35, h - .03, T(-4.4 + 4.4 * i, y, z) @ T(rz=0 if sg < 0 else 180)) for i in range(3)]; B.append(box(0, y, z, 6.6, .08, h / 2))
        for x, sg in ((CX[0], -1), (CX[-1], 1)): b.box((x, 0, z), (.16, 8.6, h), 'lack', ch=0, grain=1); [hn(b, 'beam', (0, -.09, 0), 4.25, h - .03, T(x, -2.15 + 4.3 * i, z) @ T(rz=-90 if sg < 0 else 90)) for i in range(2)]; B.append(box(x, 0, z, .08, 4.3, h / 2))
        for x, sg in ((-1.65, -1), (1.65, 1)):
            for y in (CY[0], CY[-1]): [b.box((x + d * sg, y, z - h / 2 - .06 * k - .03), (.5 - .16 * k, .06, .06), 'lack', ch=0) for k, d in ((0, -.3), (1, -.22))]
    s.put(b, 'beam', 'fixed', 'wood', B)
    # upper floor with two holes for the stairs, railing of the gallery
    b = MB(); B = []; ck.floor_(b, B, -W / 2 + .15, W / 2 - .15, -D / 2 + .15, D / 2 - .15, Z1, [(.45, 3.6, 1.55, IY - .15)], 'floor', 'planks', .15, 1.3); ck.floor_(b, B, -W / 2 - 1.15, -W / 2 + .15, -1.7, -.4, Z1, [], 'floor', 'planks', .15, 1.3); s.put(b, 'fl', 'fixed', 'wood', B)
    b = MB(); B = []; y0, y1, x0, x1 = -D / 2 + .22, D / 2 - .22, -W / 2 + .22, W / 2 - .22
    for p, r in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, -.35)), ((x0, -1.75), (x0, y0)), ((x0 - 1.3, -.4), (x0 - 1.3, -1.7)), ((x0 - 1.3, -1.7), (x0, -1.7))):
        A = along((*p, Z1), (*r, Z1)); L = math.dist(p, r); [b.box((L / 2, 0, z), (L, .07, .07), 'lack', ch=0, grain=0, M=A) for z in (.1, .62, .98)]; n = max(1, round(L / .3)); [b.box((L * (i + .5) / n, 0, .36), (.035, .035, .5), 'lack', ch=0, grain=2, M=A) for i in range(n)]; [b.box((L * (i + .5) / n, 0, .8), (.035, .035, .3), 'lack', ch=0, grain=2, M=A) for i in range(0, n, 2)]; B.append(mbox(A, (L / 2, 0, .8), (L / 2, .04, .2))); B.append(mbox(A, (L / 2, 0, .3), (L / 2, .03, .28)))
    s.put(b, 'rail', 'panel', 'wood', B, hp=90)
    # lattice walls of the rooms: many leaves stand open or are gone
    for z0, z1, f in ((F, Z1 - .2, 0), (Z1, ZE + .3, 1)):
        zt = z0 + 2.3; b = MB(); B = []
        for y in (-IY, IY): b.box((0, y, zt + .06), (2 * IX, .12, .12), 'lack', ch=0, grain=0); B.append(box(0, y, zt + .06, IX, .06, .06))
        for x in (-IX, IX): b.box((x, 0, zt + .06), (.12, 2 * IY, .12), 'lack', ch=0, grain=1); B.append(box(x, 0, zt + .06, .06, IY, .06))
        s.put(b, f'lt{f}', 'fixed', 'wood', B)
        for w_, (M, L) in enumerate(((T(-IX, -IY), 2 * IX), (T(IX, IY, rz=180), 2 * IX), (T(IX, -IY, rz=90), 2 * IY), (T(-IX, IY, rz=-90), 2 * IY))):
            n = 10 if w_ < 2 else 6; w = (L - .3) / n
            for i in range(n):
                x = .15 + w * (i + .5); mid = n // 2 - 1 <= i <= n // 2; pan(s, f'u{f}{w_}{i}', M, x, w - .02, zt + .13, z1 - (.18 if not f else .1), 'win' if q.random() < .7 else 'torn')
                if mid: i == n // 2 - 1 and wing(s, f'o{f}{w_}{i}', M, x - w * .5 + .02, w - .02, 2.24, z0, 1, -88 if w_ == 1 and not f else 88, 0); i == n // 2 and wing(s, f'o{f}{w_}{i}', M, x + w * .5 - .02, w - .02, 2.24, z0, -1, -88 if w_ == 1 and not f else 88, 0)
                elif q.random() < .72: k = q.random(); b = MB(); L_ = M @ T(x, 0, z0 + 1.13); both(b, 'leaf2', L_, w - .03, 2.22, .02); b.box((0, 0, 0), (w - .03, .036, 2.22), 'lack', ch=0, grain=2, M=L_); s.put(b, f'v{f}{w_}{i}', 'window', 'wood', [mbox(L_, (0, 0, 0), (w / 2 - .02, .02, 1.1))], hp=16, ghost=False)
    # stairs: one inside, one from the garden up to the gallery in the west
    b = MB(); B = []; k = 15; r, h = 3.9 / k, (Z1 - F) / k
    for j in range(k): b.box((-.3 + r * (j + .5), 2.2, F + h * (j + 1) - .02), (r + .03, 1.1, .04), 'darkwood', ch=0, grain=1); B.append(box(-.3 + r * (j + .5), 2.2, F + h * (j + 1) - .11, r / 2 + .01, .55, .11))
    [strut(b, (-.3, y, F + .1), (3.6, y, Z1 - .05), .05, .24, 'darkwood') for y in (1.64, 2.76)]; k = 20; r, h = 4.8 / k, Z1 / k
    for j in range(k): b.box((-7.65, 4.4 - r * (j + .5), h * (j + 1) - .02), (1.1, r + .03, .04), 'darkwood', ch=0, grain=0); B.append(box(-7.65, 4.4 - r * (j + .5), h * (j + 1) - .11, .55, r / 2 + .01, .11))
    [strut(b, (x, 4.4, .1), (x, -.4, Z1 - .05), .05, .24, 'darkwood') for x in (-8.18, -7.12)]; [b.box((-8.1, y, Z1 / 2), (.12, .12, Z1), 'lack', ch=0, grain=2) for y in (-.45, -1.65)]; B += [box(-8.1, y, Z1 / 2, .06, .06, Z1 / 2) for y in (-.45, -1.65)]; s.put(b, 'st', 'fixed', 'wood', B)
    rail(s, 'sr0', [(-.1, 1.5), (3.6, 1.5)], Z1, .9, 'darkwood') if False else rail(s, 'sr0', [(3.62, 1.5), (.45, 1.5), (.45, IY - .15)], Z1, .9, 'darkwood'); ck.railing(s, 'sr1', [[(-8.18, 4.2, .2), (-8.18, -.4, Z1)], [(-7.12, 4.2, .2), (-7.12, .6, Z1 - .85)]], 1.0, 'darkwood')
    b = MB(); B = []; swing(b, B, W / 2 + .75, D / 2 + .75, W - D + .8, ZE - .02, ZE + 2.7, .85); s.put(b, 'roof', 'fixed', 'wood', B)
    # name over both entrances, scrolls, tables, counter with jars
    b = MB(); [sk(b, 'k_tee', (0, -.03, 0), .8, 2.0, T(x, y, F + 2.0) @ T(rz=a)) for x, y, a in ((-2.35, -D / 2 + .28, 0), (2.35, D / 2 - .28, 180))]; [b.box((x, y, F + 2.0), (.86, .05, 2.06), 'darkwood', ch=0) for x, y in ((-2.35, -D / 2 + .3), (2.35, D / 2 - .3))]; [hn(b, 'innb', (0, -.05, 0), 2.6, .85, T(0, y, Z1 + .52) @ T(rz=a)) for y, a in ((-D / 2 + .18, 0), (D / 2 - .18, 180))]; s.put(b, 'signs', 'panel', 'wood', [box(-2.35, -D / 2 + .3, F + 2, .43, .03, 1.03), box(2.35, D / 2 - .3, F + 2, .43, .03, 1.03)], hp=40)
    for i, (x, y, z, a) in enumerate(((-3.6, -1.2, F, 10), (-3.4, 1.3, F, -14), (.2, -1.0, F, 4), (3.5, -1.4, F, 20), (-3.4, -.9, Z1, 8), (-2.9, 1.4, Z1, 32), (3.4, -1.2, Z1, -6))): table8(s, f'ta{i}', x, y, z, a); [bench(s, f'be{i}{k}', x + .0 * k, y + sg * .75, z, 1.0, a, 'lack') for k, sg in enumerate((-1, 1)) if (i + k) % 3]
    b = MB(); [jar(b, 4.55, -2.2 + .62 * j, F, .26, .6) for j in range(3)]; s.put(b, 'jars', 'panel', 'stone', [box(4.55, -1.58, F + .3, .26, .9, .3)], hp=30)
    # light: red lanterns under the eaves, paper ones inside
    [redlamp(s, x, y, Z1 - .95, f'r{i}{j}') for i, x in enumerate((-5.45, -2.95, 2.95, 5.45)) for j, y in enumerate((CY[0], CY[-1]))]; [redlamp(s, x, y, ZE - .8, f'rr{i}{j}') for i, x in enumerate((-5.45, 0, 5.45)) for j, y in enumerate((CY[0], CY[-1]))]; lantern(s, -2.2, 0, Z1 - .95, 'lampa'); lantern(s, 2.6, -.2, Z1 - .95, 'lampb'); lantern(s, 0, 0, ZE + .9, 'lampc')
    s.mark('door', 0, -D / 2 - 1.4, 0); return s
def kivet(name, seed, n, r):
    """Rocks round a garden pond: hollow limestone set on edge."""
    s = Set(name); q = random.Random(seed); b = MB(); B = []
    for i in range(n): a = i * math.tau / n + q.uniform(-.2, .2); x, y = r * .45 * math.cos(a) * q.uniform(.4, 1), r * .35 * math.sin(a) * q.uniform(.4, 1); h = q.uniform(.5, 1.0) * r * (.9 if i else 1.5); w = q.uniform(.35, .6) * r * .7; rock(b, (x, y, h * .38), w, seed + i, (1, .75, h / w * .62), 'ashlar', 9, 7); B.append(box(x, y, h * .4, w * .7, w * .55, h * .5))
    s.put(b, 'k', 'fixed', 'rock', B); return s
def silta_puisto():
    """Zigzag footbridge of stone over the garden pond, a hand above the water: evil spirits only walk straight."""
    s = Set('silta_puisto'); b = MB(); B = []; P = [(-6.4, -1.2), (-3.2, -1.2), (-3.2, 1.0), (.6, 1.0), (.6, -1.0), (4.0, -1.0), (4.0, .8), (6.6, .8)]; w = 1.3
    for i, (p, r) in enumerate(zip(P, P[1:])): dx, dy = r[0] - p[0], r[1] - p[1]; L = math.hypot(dx, dy) + w; c = ((p[0] + r[0]) / 2, (p[1] + r[1]) / 2); b.box((*c, .13 + .004 * i), (L if dx else w, L if dy else w, .16), 'trimstone', ch=.02); B.append(box(*c, .1, (L if dx else w) / 2, (L if dy else w) / 2, .11))
    for i, (p, r) in enumerate(zip(P, P[1:])):
        dx, dy = r[0] - p[0], r[1] - p[1]; L = math.hypot(dx, dy); u = (dx / L, dy / L); o = (-u[1] * (w / 2 - .06), u[0] * (w / 2 - .06))
        for sg in (-1, 1):
            a, e = (.7 if i else .1), L - (.7 if i < len(P) - 2 else .1)
            if e - a < .7: continue
            n = max(1, round((e - a) / 1.3)); Q = [(p[0] + u[0] * (a + (e - a) * k / n) + sg * o[0], p[1] + u[1] * (a + (e - a) * k / n) + sg * o[1]) for k in range(n + 1)]; [b.box((*c, .48), (.12, .12, .62), 'trimstone', ch=.012) for c in Q]; m = ((Q[0][0] + Q[-1][0]) / 2, (Q[0][1] + Q[-1][1]) / 2); LL = math.dist(Q[0], Q[-1]); b.box((*m, .6), (LL if dx else .07, LL if dy else .07, .08), 'trimstone', ch=0); B.append(box(*m, .5, (LL if dx else .1) / 2, (LL if dy else .1) / 2, .3))
    s.put(b, 'b', 'fixed', 'rock', B); return s
# ------------------------------------------------------------------ on the water
def hull(b, B, L, W, dz, h=1.0, rise=.28, mat='oldcut', deck='planks', n=10, seed=0, blunt=.55, inn=True):
    """Flat Chinese boat: broad blunt ends that rise, a plank deck. The waterline is z = 0, dz = height of the deck."""
    q = random.Random(seed); Sx = [-L / 2 + L * i / n for i in range(n + 1)]; wf = lambda x: W / 2 * (blunt + (1 - blunt) * (1 - abs(2 * x / L) ** 3.2)); up = lambda x: rise * abs(2 * x / L) ** 3; bot = lambda x: -h * (1 - abs(2 * x / L) ** 3 * 1.3)
    for x0, x1 in zip(Sx, Sx[1:]):
        g0, g1 = (wf(x0), wf(x1)); t0, t1 = dz + .16 + up(x0), dz + .16 + up(x1); b0, b1 = bot(x0), bot(x1); d0, d1 = dz + up(x0) * .8, dz + up(x1) * .8
        for sg in (-1, 1):
            P = [(x0, sg * g0 * .8, b0), (x1, sg * g1 * .8, b1), (x1, sg * g1, t1), (x0, sg * g0, t0)]; quad(b, P if sg < 0 else P[::-1], mat, None, [(x0, 0), (x1, 0), (x1, 1), (x0, 1)] if sg < 0 else [(x0, 1), (x1, 1), (x1, 0), (x0, 0)], 1.5); K = [(x0, sg * g0, t0), (x1, sg * g1, t1), (x1, sg * (g1 - .09), t1), (x0, sg * (g0 - .09), t0)]; quad(b, K if sg < 0 else K[::-1], 'wood', cell=3); I_ = [(x1, sg * (g1 - .09), d1), (x0, sg * (g0 - .09), d0), (x0, sg * (g0 - .09), t0), (x1, sg * (g1 - .09), t1)]; quad(b, I_ if sg < 0 else I_[::-1], mat, cell=3)
        quad(b, [(x0, -g0 + .09, d0), (x1, -g1 + .09, d1), (x1, g1 - .09, d1), (x0, g0 - .09, d0)], deck, None, [(-g0, x0), (-g1, x1), (g1, x1), (g0, x0)], 1.2); xm = (x0 + x1) / 2; B.append(box(xm, 0, (d0 + d1) / 2 - .16, (x1 - x0) / 2 + .01, wf(xm) - .02, .16))
    for x, sg in ((Sx[0], -1), (Sx[-1], 1)): g_ = wf(x); P = [(x, -g_ * .8, bot(x)), (x, g_ * .8, bot(x)), (x, g_, dz + .1 + rise), (x, -g_, dz + .1 + rise)]; quad(b, P if sg > 0 else P[::-1], mat, cell=2); b.box((x, 0, dz + .06 + rise), (.12, 2 * g_ + .1, .12), 'wood', ch=.01, grain=1); B.append(box(x, 0, dz + rise / 2, .06, g_, .1 + rise / 2))
def hood(b, B, x0, x1, r, z, h):
    """Hood of bamboo mats bent over the boat."""
    n = 8; F = lambda a: (-r * math.cos(a), z + h * math.sin(a) ** .8)
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n; (ya, za), (yb, zb) = F(a0), F(a1); P = [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)]; quad(b, P, 'punos', None, [(x0, i * .4), (x1, i * .4), (x1, i * .4 + .4), (x0, i * .4 + .4)], .8); quad(b, [(p, y * .97, zz - .03) for p, y, zz in P[::-1]], 'punos', None, [(x0, i * .4 + .4), (x1, i * .4 + .4), (x1, i * .4), (x0, i * .4)], .8); B.append(mbox(along(((x0 + x1) / 2, ya, za), ((x0 + x1) / 2, yb, zb)), (math.hypot(yb - ya, zb - za) / 2, 0, 0), (math.hypot(yb - ya, zb - za) / 2, (x1 - x0) / 2, .03)))
    for x in (x0, (x0 + x1) / 2, x1): b.tube([(x, F(math.pi * i / n)[0] * 1.015, F(math.pi * i / n)[1] + .02) for i in range(n + 1)], .025, 'bambu', 5)
def sampan_a():
    """Boat somebody lives in: a mat hood, a stove, a lantern."""
    s = Set('sampan_a', ground=False); s.sky = .7; b = MB(); B = []; hull(b, B, 7.4, 1.95, .5, seed=1); hood(b, B, -.6, 2.2, .86, .5, 1.25); b.box((.9, .5, .62), (1.9, .6, .12), 'kangasb', ch=.03); b.box((-1.6, .35, .68), (.45, .4, .34), 'loess', ch=.03); b.lathe([(0, 0), (.13, .02), (.18, .12), (.2, .12)], 'iron', 10, M=T(-1.6, .35, .85)); b.tube([(3.1, -.1, 1.15), (4.9, -.75, -.5)], .035, 'bambu', 6, caps=True); b.box((5.0, -.79, -.6), (.6, .04, .22), 'wood', (0, 42, 20), ch=0); jar(b, -2.3, -.4, .55, .2, .4); s.put(b, 'h', 'fixed', 'wood', B); redlamp(s, -.72, 0, 1.28, 'l', .13, .12); return s
def sampan_b():
    """Cargo boat with rice sacks and baskets, high enough to kneel behind."""
    s = Set('sampan_b', ground=False); s.sky = .75; q = random.Random(4); b = MB(); B = []; hull(b, B, 7.4, 1.95, .5, seed=2)
    for k in range(3):
        for j in range(4 - k): x = -.2 + (j - (3 - k) / 2) * .62; b.box((x, q.uniform(-.05, .05), .62 + .22 * k), (.6, 1.1, .24), 'sakki', (q.uniform(-3, 3), q.uniform(-3, 3), q.uniform(-6, 6)), ch=.09)
    B.append(box(-.2, 0, .85, 1.1, .5, .36)); [b.lathe([(0, 0), (.24, 0), (.32, .3), (.3, .3), (0, .22)], 'punos', 11, M=T(2.0 + .1 * i, y, .56)) for i, y in enumerate((-.42, .4))]; b.tube([(-3.4, .3, .9), (-.9, -.62, .62)], .03, 'bambu', 6, caps=True); s.put(b, 'h', 'fixed', 'wood', B); return s
def lankku():
    """Gangplank with cleats, 3.4 m."""
    s = Set('lankku', ground=False); s.sky = .8; b = MB(); [b.box((0, y, -.03), (3.4, .3, .06), 'planks', ch=.008, grain=0) for y in (-.31, 0, .31)]; [b.box((x, 0, .015), (.05, .9, .03), 'oldcut', ch=0) for x in np.arange(-1.4, 1.5, .4)]; s.put(b, 'l', 'fixed', 'wood', [box(0, 0, -.03, 1.7, .46, .03)]); return s
def lautta():
    """Raft of bamboo, half awash. It dips under a man, and whoever has fallen into the creek gets back up over it."""
    s = Set('lautta', ground=False); s.sky = .75; q = random.Random(9); b = MB()
    for k in range(9): y = -.6 + .15 * k; x0, x1 = -1.3 + q.uniform(-.12, .08), 1.3 + q.uniform(-.08, .14); b.tube([(x0, y, -.05), (0, y, -.075), (x1 - .35, y, -.05), (x1, y, .03)], .068, 'bambu', 7, caps=True)
    for x in (-.95, 0, .85): b.tube([(x, -.7, -.0), (x + .02, 0, .012), (x, .7, -.0)], .035, 'bambu', 6, caps=True); [b.tube([(x - .05, y, -.02), (x, y, .05), (x + .05, y, -.02)], .014, 'punos', 4) for y in np.arange(-.525, .6, .3)]
    s.put(b, 'l', 'fixed', 'wood', [box(0, 0, -.65, 1.3, .68, .56)]); return s
def lotja():
    """Lighter for bales and tea chests: 15 m of deck, half of its load still on board."""
    s = Set('lotja', ground=False); s.sky = .75; q = random.Random(9); b = MB(); B = []; hull(b, B, 15.0, 4.2, .75, 1.3, .1, seed=3, n=12, blunt=.72); b.box((.6, 0, .98), (6.4, 2.7, .34), 'oldcut', ch=.02); B.append(box(.6, 0, .95, 3.2, 1.35, .2)); s.put(b, 'h', 'fixed', 'wood', B); b = MB(); B = []
    for x, y, z, w, d, h, m in ((-1.6, -.6, 1.15, 1.1, .8, .72, 'sakki'), (-1.5, .55, 1.15, 1.2, .85, .7, 'sakki'), (-1.55, 0, 1.86, 1.1, .8, .66, 'sakki'), (.1, .5, 1.15, .62, .62, .6, 'planks'), (.15, -.25, 1.15, .62, .62, .6, 'planks'), (.12, .15, 1.75, .62, .62, .6, 'planks'), (2.6, -.5, 1.15, 1.2, .85, .72, 'sakki'), (2.7, .6, 1.15, .62, .62, .6, 'planks')): a = q.uniform(-7, 7); b.box((x, y, z + h / 2), (w, d, h), m, (0, 0, a), ch=.05 if m == 'sakki' else .01); [b.box((x + k * w * .27, y, z + h / 2), (.03, d + .02, h + .02), 'rope' if False else 'hay', (0, 0, a), ch=0) for k in (-1, 1) if m == 'sakki']; B.append(mbox(T(x, y, z + h / 2, rz=a), (0, 0, 0), (w / 2, d / 2, h / 2)))
    hood(b, B, 4.0, 6.2, .95, .8, 1.45); [b.lathe([(.09, 0), (.09, .4), (.14, .44), (.14, .5), (0, .52)], 'iron', 9, M=T(x, y, 1.0)) for x in (-6.6, 6.8) for y in (-.9, .9)]; s.put(b, 'c', 'fixed', 'wood', B); return s
def laituriporras():
    """Stone steps along the quay wall, from the street to a landing just over the water and on down into it, so that nobody who falls in stays there. The wall stands at y = 0, the water at -y; the steps go down along +x."""
    s = Set('laituriporras', ground=False); s.sky = .7; b = MB(); B = []; w = 1.9; x = 0; z = 0
    def st(x0, x1, z): b.box(((x0 + x1) / 2, -w / 2, (z - 5.6) / 2), (x1 - x0 + .01, w, z + 5.6), 'ashlar', ch=.012, grain=0); B.append(box((x0 + x1) / 2, -w / 2, (z - 5.6) / 2, (x1 - x0) / 2, w / 2, (z + 5.6) / 2))
    st(-1.4, 0, .0)
    for i in range(14): st(x, x + .3, -.2 * (i + 1)); x += .3
    st(x, x + 2.6, -2.9); x += 2.6
    for i in range(9): st(x, x + .3, -2.9 - .2 * (i + 1)); x += .3
    for x0, x1, h in ((6.78, 8.3, -2.2), (8.3, 9.6, -2.85)): b.box(((x0 + x1) / 2, -w - .13, (h - 5.6) / 2), (x1 - x0, .28, h + 5.6), 'ashlar', ch=.012, grain=0); B.append(box((x0 + x1) / 2, -w - .13, (h - 5.6) / 2, (x1 - x0) / 2, .14, (h + 5.6) / 2)); b.box(((x0 + x1) / 2, -w - .13, h + .04), (x1 - x0 + .06, .36, .1), 'concrete', ch=.02)  # cheek beside the lower steps: up out of the water only at their foot
    s.put(b, 's', 'fixed', 'rock', B); ck.railing(s, 'r', [[(-1.3, -w + .08, 0), (0, -w + .08, 0), (4.2, -w + .08, -2.8)]]); b = MB(); [b.tube([(4.6 + k * .9, -.04, -2.0), (4.6 + k * .9, -.12, -2.08), (4.75 + k * .9, -.12, -2.3), (4.6 + k * .9, -.1, -2.45)], .02, 'rust', 6) for k in range(2)]; s.put(b, 's', 'fixed', 'rock'); return s
def kellariporras():
    """Sunken stair in the alley to the cellar door of the warehouse. x = 0 is the wall of the house, y = 0 the middle of its door; the walls of the pit belong to the quay."""
    s = Set('kellariporras', ground=False); s.sky = .6; b = MB(); B = []; b.box((-1.45, 0, -2.95), (2.9, 2.8, .3), 'renderdark', off=None); B.append(box(-1.45, 0, -2.95, 1.45, 1.4, .15)); n = 14
    for i in range(n): y = 1.4 + (i + .5) * 4.2 / n; z = -2.8 + 2.8 * (i + 1) / n; b.box((-1.45, y, (z - 3.2) / 2), (2.9, 4.2 / n + .01, z + 3.2), 'ashlar', ch=.01, grain=0); B.append(box(-1.45, y, (z - 3.2) / 2, 1.45, 2.1 / n, (z + 3.2) / 2))
    s.put(b, 's', 'fixed', 'rock', B); ck.railing(s, 'r', [[(-3.0, 5.5, 0), (-3.0, -1.5, 0), (-.1, -1.5, 0)]]); return s
# ------------------------------------------------------------------ streets
def longtang(name='longtang', plate='pingan'):
    """Arch at the mouth of a lane, four metres wide between two houses: the name of the lane in stone above it."""
    s = Set(name); s.sky = .7; b = MB(); B = []; W = 4.0; H = 5.6; r = 1.35; zs = 2.1; n = 12; th = .55
    for sg in (-1, 1): x0, x1 = sg * r, sg * W / 2; P = [(min(x0, x1), 0), (max(x0, x1), 0), (max(x0, x1), H), (min(x0, x1), H)]; [quad(b, [(a, y, z) for a, z in (P if y < 0 else P[::-1])], BR, None, [(a, z) for a, z in (P if y < 0 else P[::-1])], 1.4) for y in (-th / 2, th / 2)]; B.append(box((x0 + x1) / 2, 0, H / 2, abs(x1 - x0) / 2, th / 2, H / 2)); quad(b, [(x0, -th / 2 * sg, 0), (x0, th / 2 * sg, 0), (x0, th / 2 * sg, zs), (x0, -th / 2 * sg, zs)], 'trimstone', cell=1)
    A = [(-r * math.cos(math.pi * i / n), zs + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (a, e), (c, f) in zip(A, A[1:]): P = [(a, e), (c, f), (c, H), (a, H)]; [quad(b, [(p, y, z) for p, z in (P if y < 0 else P[::-1])], BR, None, [(p, z) for p, z in (P if y < 0 else P[::-1])], 3) for y in (-th / 2, th / 2)]; quad(b, [(a, th / 2, e), (c, th / 2, f), (c, -th / 2, f), (a, -th / 2, e)], 'trimstone', cell=3); B.append(box((a + c) / 2, 0, ((e + f) / 2 + H) / 2, (c - a) / 2, th / 2, (H - (e + f) / 2) / 2)); [strut(b, (a, y, e), (c, y, f), .1, .2, 'trimstone') for y in (-th / 2 - .02, th / 2 + .02)]
    for y, a in ((-th / 2, 0), (th / 2, 180)): sk(b, plate, (0, 0, 4.25), 2.5, 1.0, T(0, y - .05 if a == 0 else y + .05) @ T(rz=a)); b.box((0, y, 4.25), (2.62, .08, 1.12), 'trimstone', ch=.01)
    [b.box((0, 0, z), (W, th + d, h), 'trimstone', ch=.015) for z, d, h in ((3.62, .12, .1), (5.0, .16, .14))]; b.box((0, 0, H + .06), (W + .1, th + .3, .14), 'wallbrick', ch=0); b.box((0, 0, H + .42), (2.6, th - .1, .7), BR, ch=0); b.box((0, 0, H + .82), (2.9, th + .2, .12), 'wallbrick', ch=0); b.tube([(-1.5, 0, H + .95), (1.5, 0, H + .95)], .12, 'tongwa', 8, caps=True); B.append(box(0, 0, H + .45, 1.3, .25, .5)); s.put(b, 'g', 'fixed', 'brick', B); return s
def longtang_b(): return longtang('longtang_b', 'tianfu')
def terassilta():
    """Steel bridge over the creek, 40 m long and 8 m wide, closed half way by whoever holds the other bank. The near end lies at y = 0, the far one at y = -40."""
    s = Set('terassilta', ground=False); s.sky = .7; b = MB(); B = []; L, HW_ = 40.0, 3.9; n = 10; p = L / n; up = lambda y: .35 * math.sin(math.pi * min(1, max(0, -y / L))); ht = lambda i: 0 if i in (0, n) else 3.4 + 1.2 * math.sin(math.pi * i / n)
    for i in range(n * 2): y0, y1 = -i * p / 2, -(i + 1) * p / 2; quad(b, [(-HW_ + .3, y1, up(y1)), (HW_ - .3, y1, up(y1)), (HW_ - .3, y0, up(y0)), (-HW_ + .3, y0, up(y0))], 'renderdark', cell=2.4); B.append(mbox(along((0, y0, up(y0)), (0, y1, up(y1))), (p / 4, 0, -.15), (p / 4 + .02, HW_, .15)))
    [ibeam(b, (-HW_, -i * p, up(-i * p) - .45), (HW_, -i * p, up(-i * p) - .45), .5, .2) for i in range(n + 1)]
    for x in (-HW_, HW_):
        for i in range(n):
            y0, y1 = -i * p, -(i + 1) * p; z0, z1 = up(y0), up(y1); ibeam(b, (x, y0, z0 - .1), (x, y1, z1 - .1), .46, .3); h0, h1 = ht(i), ht(i + 1); ibeam(b, (x, y0, z0 + h0), (x, y1, z1 + h1), .3, .3); i and strut(b, (x, y0, z0), (x, y0, z0 + h0), .2, .2, 'girder'); (0 < i < n - 1) and lattice(b, (x, y0, z0 + .2), (x, y1, z1 + h1 - .1), .22, .18, 3, 'girder', None, .05); B.append(mbox(along((x, y0, z0 + h0), (x, y1, z1 + h1)), (math.hypot(p, h1 - h0) / 2, 0, 0), (math.hypot(p, h1 - h0) / 2, .15, .15))); i and B.append(box(x, y0, z0 + h0 / 2, .1, .1, h0 / 2)); B.append(box(x, (y0 + y1) / 2, z0 + .02, .16, p / 2, .24)); [strut(b, (x * .97, y0, z0 + z), (x * .97, y1, z1 + z), .05, .05, 'girder') for z in (.6, 1.05)]; B.append(box(x * .97, (y0 + y1) / 2, z0 + .82, .04, p / 2, .26))
    for i in (3, 5, 7): y = -i * p; z = up(y) + ht(i); ibeam(b, (-HW_, y, z), (HW_, y, z), .34, .2); B.append(box(0, y, z, HW_, .1, .16))
    [b.box((x, y, -3.2), (1.0, 1.4, 6.0), 'ashlar', ch=.05) for x in (-3.4, 3.4) for y in (-13, -27)]; b.box((0, .2, -1.2), (8.6, 1.0, 2.2), 'ashlar', ch=.04); s.put(b, 't', 'fixed', 'steel', B); return s
def huangbaoche():
    """Rickshaw, left lying on its shafts."""
    s = Set('huangbaoche'); s.sky = .8; b = MB(); A = T(0, 0, .52) @ T(ry=17)
    for y in (-.48, .48):
        b.lathe([(.46, -.02), (.5, 0), (.46, .02), (.43, 0), (.46, -.02)], 'rubber', 20, M=T(0, y, .5) @ T(rx=90)); [b.tube([(0, y, .5), (.45 * math.cos(a), y, .5 + .45 * math.sin(a))], .008, 'steel', 4, caps=False) for a in np.arange(12) * math.pi / 6]
    b.tube([(0, -.55, .5), (0, .55, .5)], .025, 'iron', 6); [b.tube([(-.3, y, .1), (.5, y, .02), (1.9, y, -.02)], .025, 'darkwood', 6, caps=True, M=A) for y in (-.32, .32)]; b.tube([(1.8, -.32, -.02), (1.8, .32, -.02)], .022, 'darkwood', 6, M=A); b.box((-.05, 0, .32), (.6, .74, .1), 'cloth', ch=.03, M=A); b.box((-.36, 0, .62), (.1, .74, .6), 'cloth', (0, -10, 0), ch=.03, M=A); [b.box((-.05, y, .42), (.6, .05, .26), 'dark', ch=.02, M=A) for y in (-.38, .38)]; b.box((.38, 0, .06), (.4, .6, .04), 'dark', ch=.01, M=A)
    [b.tube([(-.42 + .1 * k, -.4, .9 + .05 * k), (-.5 + .16 * k, -.4, 1.1 + .08 * k), (-.5 + .16 * k, .4, 1.1 + .08 * k), (-.42 + .1 * k, .4, .9 + .05 * k)], .012, 'steel', 4, M=A) for k in range(3)]; s.put(b, 'r', 'panel', 'wood', [mbox(A, (-.05, 0, .4), (.38, .4, .34)), *[box(0, y, .5, .36, .035, .5) for y in (-.48, .48)]], hp=60); return s
def kyltit_():
    """Hanging shop signs on brackets, one model for every board."""
    o = []
    for i, k in enumerate(('k_tee', 'k_hotelli', 'k_riisi', 'k_kangas', 'k_varasto', 'k_kulta', 'k_fu', 'k_kevat')):
        s = Set(f'skyltti{i}', ground=False); s.sky = .85; b = MB(); w, h = .78, 2.34; [sk(b, k, (0, -.031, 0), w, h, T(.62, 0, -h / 2 - .1) @ T(rz=a)) for a in (0, 180)]; b.box((.62, 0, -h / 2 - .1), (w + .05, .055, h + .05), 'darkwood', ch=0); [b.tube([(0, 0, z), (1.05, 0, z)], .018, 'iron', 5) for z in (0, -h - .2)]; b.tube([(0, 0, .5), (1.0, 0, 0)], .01, 'iron', 4); s.put(b, 'k', 'window', 'wood', [box(.62, 0, -h / 2 - .1, w / 2, .03, h / 2)], ghost=True, hp=26); o.append(s)
    return o
def tausta(name, kind, seed):
    """Closed houses for the rim of the map: seen from outside only, cheap. kind 0 = backs of lane houses, 1 = shops with two storeys above, 2 = a burnt shell."""
    s = Set(name); s.sky = .7; q = random.Random(seed); b = MB(); B = []; W, D = 20.0, 8.0; H = {0: 6.4, 1: 9.6, 2: 7.5}[kind]; M = T(-W / 2, -D / 2); wall_ = {0: BR, 1: 'greyl', 2: 'palob'}[kind]
    if kind == 2:
        hol = [(1.0 + 2.5 * i, 2.1 + 2.5 * i, z, z + 1.8) for i in range(8) for z in (1.0, 4.6)]; wx(b, B, M, W, 0, [(0, 7.0), (4, H), (8, H), (9.5, 5.2), (12, 5.8), (13.5, 3.8), (16, 6.8), (20, 6.2)], hol, .4, wall_, 'palow', seed); [wx(b, B, T(x, -D / 2, rz=90), D, 0, [(0, 6.4), (3, 5.0), (5, 3.0), (8, 4.6)], [], .35, 'palow', 'palow', seed + i) for i, x in enumerate((-W / 2 + .35, -3, 4, W / 2))]; heap(b, B, -5, -1, 7, 5, 1.0, seed, ('brick', 'palob'), 26); heap(b, B, 5, -.5, 8, 5, .8, seed + 1, ('brick', 'char'), 26)
    else:
        wins = [(1.25 + 2.5 * i - .5, 1.25 + 2.5 * i + .5, z, z + 1.5) for i in range(8) for z in ((3.9,) if kind == 0 else (4.4, 7.4))]; low = [(1.25 + 2.5 * i - .45, 1.25 + 2.5 * i + .45, .1, 2.2) for i in range(0, 8, 2)] if kind == 0 else [(.4 + 5 * i, 4.6 + 5 * i, .1, 3.1) for i in range(4)]; ck.wallh(b, B, M, W, 0, H, wins + low, wall_, None, .22, 1.7, wall_)
        for a, e, c, f in wins + low: quad(b, [(a, .2, c), (e, .2, c), (e, .2, f), (a, .2, f)], 'dark' if c > 1 else ('darkwood' if kind == 0 else 'rust'), M, cell=2); [b.box(((a + e) / 2 + k * (e - a) / 2, .15, (c + f) / 2), (.05, .05, f - c), 'lack' if kind == 0 else 'white', ch=0, M=M) for k in (-.95, 0, .95)] if c > 1 else None; c > 1 and b.box(((a + e) / 2, .15, (c + f) / 2), (e - a, .05, .05), 'lack' if kind == 0 else 'white', ch=0, M=M)
        for x, sg in ((-W / 2, -1), (W / 2, 1)): P = [(x, D / 2 * sg, 0), (x, -D / 2 * sg, 0), (x, -D / 2 * sg, H), (x, D / 2 * sg, H)]; quad(b, P, wall_, cell=2.4); P2 = [(x, -D / 2 * sg, H), (x, 0, H + 2.0), (x, D / 2 * sg, H)]; b.add(P2, [(2, 0, 1)], [[(p[1], p[2]) for p in (P2[2], P2[0], P2[1])]], wall_)
        quad(b, [(W / 2, D / 2, 0), (-W / 2, D / 2, 0), (-W / 2, D / 2, H), (W / 2, D / 2, H)], wall_, cell=3); B.append(box(0, .2, H / 2 + .4, W / 2, D / 2 - .2, H / 2 + .4)); t = 2.0 / (D / 2)
        for sg in (-1, 1): e = D / 2 + .4; P = [(-W / 2 - .15, sg * e, H + .08 - .4 * t), (W / 2 + .15, sg * e, H + .08 - .4 * t), (W / 2 + .15, 0, H + 2.08), (-W / 2 - .15, 0, H + 2.08)]; quad(b, P if sg < 0 else P[::-1], 'tongwa', None, [(0, 0), (W, 0), (W, 5), (0, 5)] if sg < 0 else [(0, 5), (W, 5), (W, 0), (0, 0)], 1.8)
        b.tube([(-W / 2 - .1, 0, H + 2.15), (W / 2 + .1, 0, H + 2.15)], .14, 'tongwa', 7, caps=True); [b.box((-W / 2 + 5 * i, 0, H + 1.6), (.3, 1.6, 1.9), wall_, ch=0) for i in range(5)] if kind == 0 else [b.box((0, -D / 2 - .06, z), (W, .14, .26), 'trimstone', ch=0) for z in (3.5, 6.7, H - .1)]
        if kind == 1: [sk(b, k, (-W / 2 + 2.5 + 5 * i, -D / 2 - .13, 3.9 - .02), 3.4, .64) for i, k in enumerate(('riisi', 'hotelli', 'riisi', 'hotelli')) if i % 2 == seed % 2]
    s.put(b, 'h', 'fixed', 'brick', B); return s
def taustat(): return [tausta('tausta_a', 0, 1), tausta('tausta_b', 1, 2), tausta('tausta_c', 2, 3), tausta('tausta_d', 1, 5)]
# ------------------------------------------------------------------ goods to hide behind
def sack(b, x, y, z, a, q, L=.7, w=.44, h=.245, mat='sakki'): b.box((x, y, z + h / 2), (L * q.uniform(.96, 1.04), w * q.uniform(.95, 1.05), h * 1.04), mat, (q.uniform(-3, 3), q.uniform(-3, 3), a + q.uniform(-5, 5)), ch=.075)
def sacks(name, runs, rows, seed):
    """Wall of rice sacks, laid like bricks and a little slumped. runs = [(x0, y0, x1, y1)]"""
    s = Set(name); q = random.Random(seed); b = MB(); B = []
    for x0, y0, x1, y1 in runs:
        L = math.hypot(x1 - x0, y1 - y0); a = math.degrees(math.atan2(y1 - y0, x1 - x0)); u = ((x1 - x0) / L, (y1 - y0) / L); n = round(L / .6)
        for r in range(rows):
            m = n - (r % 2) - (r > 1); o = (L - m * .6) / 2
            for k in range(m): d = o + .6 * (k + .5); sack(b, x0 + u[0] * d + q.uniform(-.02, .02), y0 + u[1] * d + q.uniform(-.03, .03), .195 * r - .01, a, q, mat='sakki' if q.random() < .8 else 'linen')
        B.append(mbox(T((x0 + x1) / 2, (y0 + y1) / 2, rz=a), (0, 0, .195 * rows / 2), (L / 2 - .08, .17, .195 * rows / 2)))
    s.put(b, 'w', 'fixed', 'earth', B); return s
def bales(name, L, seed, mat='sakki'):
    s = Set(name); q = random.Random(seed); b = MB(); B = []
    for x, y, z, w, d, h, m in L:
        a = q.uniform(-4, 4); A = T(x, y, z + h / 2, rz=a); b.box((0, 0, 0), (w, d, h), m, M=A, ch=.05 if m != 'planks' else .008, grain=0)
        if m == 'planks': [b.box((k * (w / 2 - .02), 0, 0), (.05, d + .012, h + .012), 'tinwhite', M=A, ch=0) for k in (-1, 1)]
        else: [b.box((k * w * .28, 0, 0), (.035, d + .016, h + .016), 'rust', M=A, ch=0) for k in (-1, 0, 1)]
        B.append(mbox(A, (0, 0, 0), (w / 2, d / 2, h / 2)))
    s.put(b, 'b', 'fixed', 'wood', B); return s
def tavarat():
    c = (1.2, .8, .74); k = (.6, .6, .55)
    return [sacks('sakit_a', [(-1.5, 0, 1.5, 0)], 6, 1), sacks('sakit_b', [(-1.5, 0, 1.2, 0), (1.4, -.1, 1.4, 1.9)], 6, 2), sacks('sakit_c', [(-1.5, 0, 1.5, 0)], 4, 3), sacks('sakit_u', [(-1.3, -.1, -1.3, 1.6), (-1.1, 0, 1.1, 0), (1.3, -.1, 1.3, 1.6)], 6, 4),
        bales('paalit_a', [(-.62, 0, 0, *c, 'sakki'), (.64, .06, 0, *c, 'sakki'), (.02, .02, .74, *c, 'linen')], 5), bales('paalit_b', [(-1.24, 0, 0, *c, 'sakki'), (0, .04, 0, *c, 'linen'), (1.25, -.03, 0, *c, 'sakki'), (-1.2, .05, .74, *c, 'sakki'), (.05, 0, .74, *c, 'sakki'), (-.6, .02, 1.48, *c, 'linen'), (-1.2, .86, 0, *c, 'sakki'), (1.2, .85, 0, *c, 'sakki')], 6), bales('paalit_c', [(0, 0, 0, *c, 'sakki')], 7),
        bales('teet_a', [(-.62, 0, 0, *k, 'planks'), (0, .03, 0, *k, 'planks'), (.63, -.04, 0, *k, 'planks'), (-.3, .02, .55, *k, 'planks'), (.32, 0, .55, *k, 'planks'), (.0, .65, 0, *k, 'planks')], 8), bales('teet_b', [(-.62 + .62 * i, .62 * j, .55 * z, *k, 'planks') for i in range(3) for j in range(2) for z in range(3) if not (z == 2 and i == 2)], 9), bales('teet_c', [(-.32, 0, 0, *k, 'planks'), (.34, .1, 0, *k, 'planks')], 10)]
def katot(name, seed, burnt=.35):
    """A block of the dead quarter, 48 x 36 m, for the distance only: rows of roofs with stepped gables, walls without roofs, a chimney. Nobody comes near it."""
    s = Set(name); s.sky = .75; q = random.Random(seed); b = MB(); tri = lambda P, m: b.add(P, [(0, 1, 2)], [[(p[0] + p[1], p[2]) for p in P]], m)
    for r in range(3):
        y0 = -16 + 12.5 * r; x = -24 + q.uniform(0, 3); D = 7.6
        while x < 23:
            w = min(24 - x, q.choice((5, 9.6, 14.4, 19.2))); H = q.uniform(5.2, 6.6) + (3 if q.random() < .16 else 0); a, e, c, d = x, x + w, y0, y0 + D; m = q.choice(('greyl', BR, BR, 'palob')); dead = q.random() < burnt
            if dead:
                n = max(2, round(w / 4.8))
                for P0, P1 in (((a, c), (e, c)), ((e, c), (e, d)), ((e, d), (a, d)), ((a, d), (a, c))):
                    k = max(2, round(math.dist(P0, P1) / 2.2)); h = [H * q.uniform(.3, 1.05) for _ in range(k + 1)]
                    for i in range(k): u0, u1 = i / k, (i + 1) / k; A, B_ = [(P0[0] + (P1[0] - P0[0]) * u, P0[1] + (P1[1] - P0[1]) * u) for u in (u0, u1)]; F = [(*A, 0), (*B_, 0), (*B_, h[i + 1]), (*A, h[i])]; quad(b, F, 'palob', cell=9); quad(b, F[::-1], 'palow', cell=9)
                for i in range(1, n): X_ = a + w * i / n; h0, h1, h2 = (H * q.uniform(.4, 1.2) for _ in range(3)); F = [(X_, c, 0), (X_, d, 0), (X_, d, h2), (X_, (c + d) / 2, h1 + 1), (X_, c, h0)]; [b.add(G_, [tuple(range(5))], [[(p[1], p[2]) for p in G_]], 'palow') for G_ in (F, F[::-1])]
            else:
                t_ = 2.1; [quad(b, F, m, cell=9) for F in ([(a, c, 0), (e, c, 0), (e, c, H), (a, c, H)], [(e, d, 0), (a, d, 0), (a, d, H), (e, d, H)], [(e, c, 0), (e, d, 0), (e, d, H), (e, c, H)], [(a, d, 0), (a, c, 0), (a, c, H), (a, d, H)])]; mid = (c + d) / 2; quad(b, [(a - .2, c - .4, H - .15), (e + .2, c - .4, H - .15), (e + .2, mid, H + t_), (a - .2, mid, H + t_)], 'tongwa', None, [(a, 0), (e, 0), (e, 5), (a, 5)], 9); quad(b, [(e + .2, d + .4, H - .15), (a - .2, d + .4, H - .15), (a - .2, mid, H + t_), (e + .2, mid, H + t_)], 'tongwa', None, [(e, 0), (a, 0), (a, 5), (e, 5)], 9)
                n = max(1, round(w / 4.8))
                for i in range(n + 1): X_ = a + w * i / n; [b.box((X_, mid, z), (.3, l_, h_), m if m != 'palob' else BR, ch=0) for z, l_, h_ in ((H + .5, D * .72, 1.5), (H + 1.5, D * .36, 1.6))]
                for i in range(int(w / 2.4)):
                    if q.random() < .8: X_ = a + 1.2 + 2.4 * i; quad(b, [(X_ - .45, c - .02, H - 2.6), (X_ + .45, c - .02, H - 2.6), (X_ + .45, c - .02, H - 1.1), (X_ - .45, c - .02, H - 1.1)], 'dark', cell=9); quad(b, [(X_ + .45, d + .02, H - 2.6), (X_ - .45, d + .02, H - 2.6), (X_ - .45, d + .02, H - 1.1), (X_ + .45, d + .02, H - 1.1)], 'dark', cell=9)
            x += w + (0 if q.random() < .5 else q.uniform(1.5, 3.5))
    if seed % 2: b.lathe([(1.1, 0), (.75, 17), (.85, 17.2), (.85, 17.8), (.6, 17.8)], BRR, 12, M=T(19, -9))
    s.put(b, 'k', 'fixed', 'brick', [box(0, 0, 2, 22, 16, 2)]); return s
def suzhoutavara(): return [vesisailio(), kattokyltti(), kivet('puistokivi_a', 3, 3, 1.5), kivet('puistokivi_b', 8, 4, 1.1), silta_puisto(), sampan_a(), sampan_b(), lankku(), lautta(), lotja(), laituriporras(), kellariporras(), longtang(), longtang_b(), terassilta(), huangbaoche(), *kyltit_(), *taustat(), *tavarat(), katot('katot_a', 11), katot('katot_b', 12, .6), katot('katot_c', 13, .2)]
if __name__ == '__main__': main('suzhou', [cangku_ulko, suzhoutavara, yinhang, lilong_a, lilong_b, lilong_c, lilong_r, lilong_x, chalou])
