"""The harbour town of Rhodes. Every house stands in a row on a terrace: in front (south) one walks in from the lane below, behind (north) one walks out of the upper floor into the next lane, 2.9 m higher.
Run: FF_SUMMER=1 tools/blender/build.sh rodos.py (packs: rodos = town, rodoslinna = castle, monastery, hills)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wadi import *
from houses import table, chair, bed, bench
STEP = 2.9; F0 = .12; U0 = STEP + F0  # height from lane to lane; floors
PIC = {'lou': (0, 0, 256, 512), 'loup': (256, 0, 512, 512), 'plank': (512, 0, 768, 512), 'panel': (768, 0, 1024, 512), 'sash': (0, 512, 256, 1024), 'gate': (256, 512, 512, 1024), 'bv': (512, 512, 768, 1024), 'bh': (768, 512, 1024, 1024)}
W_, IN, PV, RF, BL = 'limew', 'limein', 'pavew', 'roofw', 'gblue'
LEAF = [False]; PLAIN = {'gblue': 'pblue', 'ggreen': 'pgreen', 'gbrown': 'pbrown', 'gwhitew': 'pwhitew', 'gred': 'pred', 'whitel': 'limein'}; _add = MB.add
def _plain(s, v, f, uv, mat, smooth=False, M=None):
    """The picture of the g-woods is a sheet of doors and shutters; everything that is not a leaf gets plain painted wood instead."""
    _add(s, v, f, uv, mat if LEAF[0] else PLAIN.get(mat, mat), smooth, M)
MB.add = _plain
def leafw(b, M, w, h, pic, mat=BL, t=.045): LEAF[0] = True; leaf_(b, M, w, h, pic, mat, t); LEAF[0] = False
def leaf_(b, M, w, h, pic, mat=BL, t=.045):
    """One leaf of a shutter or door: middle of its lower edge at the origin, seen from both sides."""
    [sign(b, PIC[pic], (0, -t / 2, 0), w, h, M @ T(0, 0, h / 2, rz=r), mat) for r in (0, 180)]
    for x, r in ((w / 2, 90), (-w / 2, -90)): quad(b, [(-t / 2, 0, 0), (t / 2, 0, 0), (t / 2, 0, h), (-t / 2, 0, h)], mat, M @ T(x, 0, 0, rz=r), [(.01, 0), (.03, 0), (.03, 1), (.01, 1)], 9)
    quad(b, [(-w / 2, -t / 2, h), (w / 2, -t / 2, h), (w / 2, t / 2, h), (-w / 2, t / 2, h)], mat, M, [(.0, .97), (.2, .97), (.2, .99), (0, .99)], 9); quad(b, [(-w / 2, t / 2, 0), (w / 2, t / 2, 0), (w / 2, -t / 2, 0), (-w / 2, -t / 2, 0)], mat, M, [(.0, .97), (.2, .97), (.2, .99), (0, .99)], 9)
def bandw(b, M, x, w, z0, z1, y, t=.12, mat=W_, out=.03, sill=True, head=0):
    """Raised plaster band round an opening."""
    for sg in (-1, 1): b.box((x + sg * (w / 2 + t / 2), y - out / 2, (z0 + z1) / 2), (t, out, z1 - z0), mat, ch=0, grain=0, M=M)
    b.box((x, y - out / 2, z1 + t / 2), (w + 2 * t, out, t), mat, ch=0, grain=0, M=M)
    if sill: b.box((x, y - .05, z0 - .04), (w + 2 * t + .06, .14, .08), mat, ch=.012, grain=0, M=M)
    if head: b.prism([(-w / 2 - t - .06, 0), (w / 2 + t + .06, 0), (0, head)], .09, mat, M @ T(x, y - .02, z1 + t, rz=0) @ T(rz=90) if False else M @ T(x, y - .02, z1 + t), axis='Y')
def gwin(s, id, M, x, w, z0, z1, th, open_=(172, 166), mat=BL, pic='lou', band=W_, grille=False, head=0, bt=.11):
    """Window without glass: frame, sill, two louvred shutters folded back against the wall (open_ = degrees; 0 = closed)."""
    b = MB(); H = z1 - z0
    if band: bandw(b, M, x, w, z0, z1, -th / 2, bt, band, head=head)
    else: b.box((x, -th / 2 - .03, z0 - .035), (w + .24, .12, .07), W_, ch=.012, grain=0, M=M)
    for sg in (-1, 1): b.box((x + sg * (w / 2 - .025), .03, z0 + H / 2), (.05, .07, H), mat, ch=0, M=M)
    b.box((x, .03, z1 - .025), (w - .1, .07, .05), mat, ch=0, M=M); b.box((x, .03, z0 + .025), (w - .1, .07, .05), mat, ch=0, M=M)
    if grille: [b.box((x - w / 2 + w * (i + 1) / 5, .03, z0 + H / 2), (.018, .018, H - .1), 'iron', ch=0, M=M) for i in range(4)]
    s.put(b, id, 'window', 'wood', [mbox(M, (x, 0, z0 + H / 2), (w / 2, th / 2, H / 2))], ghost=True, hp=12); t = bt + .02 if band else .02
    for i, sg in enumerate((-1, 1)):
        a = open_[i]
        if a is None: continue
        b = MB(); L = M @ T(x + sg * (w / 2 + .0), -th / 2 - .045, z0 + .01) @ T(rz=sg * a) @ T(-sg * w / 4, 0, 0); leafw(b, L, w / 2 - .012, H - .02, pic, mat, .034); s.put(b, f'{id}l{i}', 'window', 'wood', [mbox(L, (0, 0, H / 2), (w / 4, .025, H / 2))], hp=9)
def gdoor(s, id, M, x, w, h, z0, th, open_=(98, 104), leaves=2, mat=BL, pic='panel', band=W_, light=0, out=False, head=0, bt=.13):
    """Door standing open into the house (out: outwards). light: height of a pane above the leaves."""
    b = MB(); H = h - light - .06
    if band: bandw(b, M, x, w, z0, z0 + h, -th / 2, bt, band, sill=False, head=head)
    for sg in (-1, 1): b.box((x + sg * (w / 2 - .03), 0, z0 + h / 2), (.06, .12, h), mat, ch=0, M=M)
    b.box((x, 0, z0 + h - .03), (w - .12, .12, .06), mat, ch=0, M=M)
    if light: b.box((x, 0, z0 + h - light - .03), (w - .12, .10, .06), mat, ch=0, M=M); [b.box((x + (w - .12) * (k - 1.5) / 3 * (1 if k in (1, 2) else 0), 0, z0 + h - light / 2), (.03, .04, light), mat, ch=0, M=M) for k in (1, 2)]
    s.put(b, id + 'f', 'window', 'wood', [mbox(M, (x + sg * (w / 2 - .03), 0, z0 + h / 2), (.03, .06, h / 2)) for sg in (-1, 1)], ghost=True, hp=40); ww = (w - .13) / leaves; k = -1 if out else 1
    for i, sg in enumerate((-1, 1)[:leaves]):
        b = MB(); L = M @ T(x + sg * (w / 2 - .065), .04 * k, z0 + .02) @ T(rz=-sg * open_[i] * k) @ T(-sg * ww / 2, 0, 0); leafw(b, L, ww, H - .04, pic, mat, .05); b.lathe([(0, 0), (.028, .0), (.03, .03), (0, .045)], 'brass', 7, M=L @ T(-sg * (ww / 2 - .09), -.025, 1.0, rx=90)); b.lathe([(0, 0), (.028, .0), (.03, .03), (0, .045)], 'brass', 7, M=L @ T(-sg * (ww / 2 - .09), .025, 1.0, rx=-90)); s.put(b, f'{id}{i}', 'door', 'wood', [mbox(L, (0, 0, H / 2), (ww / 2, .04, H / 2))], hp=38)
def opens(s, o, k, z0, z1, out, inn, wins, doors, seed=0, th=None, wkw={}, dkw={}, step=None, skip='', zs=None):
    """One storey with its windows and doors. wins[side] = [(place, width, bottom, top, options)], doors[side] = [(place, width, height, options)]"""
    ws = {d: [(*q[:4], {'open': 1}) for q in L] for d, L in wins.items()}; o.storey(k, z0, z1, out, inn, ws, {d: [q[:3] for q in L] for d, L in doors.items()}, seed, core=CO, make=mpanel, step=step, skip=skip, zs=zs)
    for d in 'seno':
        for i, q in enumerate(wins.get(d, ())): kw = {**wkw, **(q[4] if len(q) > 4 else {})}; kw.pop('none', 0) or gwin(s, f'w{d}{k}{i}', o.F[d], o.u(d, q[0]), *q[1:4], o.th, **{'open_': (172 - 5 * ((i + seed) % 3), 168 - 7 * ((i * 2 + seed) % 3)), **kw})
        for i, q in enumerate(doors.get(d, ())): kw = {**dkw, **(q[3] if len(q) > 3 else {})}; kw.pop('none', 0) or gdoor(s, f'd{d}{k}{i}', o.F[d], o.u(d, q[0]), q[1], q[2], z0, o.th, **{'leaves': 2 if q[1] > 1.15 else 1, **kw})
def roofdeck(s, id, x0, x1, y0, y1, z, nx=3, ny=3, hole=None, top=RF, beam=True, inn=IN):
    deck(s, id, x0, x1, y0, y1, z, top, nx, ny, 'beam', hole, inn, 130, .16)
    if beam:
        n = max(1, round((x1 - x0) / 1.15)); X = [x0 + (x1 - x0) * (i + .5) / n for i in range(n)]; X = [x for x in X if not hole or x < hole[0] - .08 or x > hole[1] + .08]; b = MB(); B = []; [(b.box((x, (y0 + y1) / 2, z - .22), (.11, y1 - y0, .13), 'oldcut', ch=0, grain=1), B.append(box(x, (y0 + y1) / 2, z - .22, .055, (y1 - y0) / 2, .065))) for x in X]; s.put(b, id + 'b', 'beam', 'wood', B, hp=170)
def handrail(s, id, pts, z, mat=BL, h=.92, gap=.5):
    """Simple wooden railing: posts, a handrail, two rails."""
    b = MB(); B = []
    for p, q in zip(pts, pts[1:]):
        L = math.dist(p, q); n = max(1, round(L / gap)); strut(b, (*p, z + h), (*q, z + h), .07, .05, mat); [strut(b, (*p, z + g), (*q, z + g), .035, .05, mat) for g in (.32, .62)]; [b.box((p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, z + h / 2), (.055, .055, h), mat, ch=0) for i in range(n + 1)]; M = along((*p, z + h / 2), (*q, z + h / 2)); B.append(mbox(M, (L / 2, 0, 0), (L / 2, .03, h / 2)))
    s.put(b, id, 'panel', 'wood', B, hp=26)
def cornice(s, id, W, D, z, mat=W_, d=.12, h=.12, on='seno'):
    b = MB(); B = []; [b.box((0, sy * (D / 2 + d / 2 - .02), z), (W + 2 * d, d + .04, h), mat, ch=.02, grain=0) for sy, k in ((-1, 's'), (1, 'n')) if k in on]; [b.box((sx * (W / 2 + d / 2 - .02), 0, z), (d + .04, D, h), mat, ch=.02, grain=1) for sx, k in ((-1, 'o'), (1, 'e')) if k in on]; s.put(b, id, 'window', 'brick', [box(0, sy * (D / 2 + d / 2), z, W / 2, d / 2, h / 2) for sy, k in ((-1, 's'), (1, 'n')) if k in on] + [box(sx * (W / 2 + d / 2), 0, z, d / 2, D / 2, h / 2) for sx, k in ((-1, 'o'), (1, 'e')) if k in on], ghost=True, hp=260)
def paras(s, o, z, h=.7, t=.28, skip={}, mat=W_, step=2.3):
    """Low wall round the roof. skip[side] = [(from, to)] in places of the side."""
    for d in 'seno':
        cuts = sorted(tuple(sorted((o.u(d, a), o.u(d, e)))) for a, e in skip.get(d, ())); E = [0, *[v for c in cuts for v in c], o.L[d]]; [para(s, f'p{d}{i}', o.F[d], a, e, z, h, t, mat, step) for i, (a, e) in enumerate(zip(E[::2], E[1::2])) if e - a > .12]
def chimneyw(s, id, x, y, z, h=1.0, w=.55): b = MB(); b.box((x, y, z + h / 2 - .1), (w, w, h + .2), W_, ch=.03, grain=0); b.box((x, y, z + h), (w + .12, w + .12, .1), W_, ch=.02, grain=0); [b.box((x + sx * (w / 2 - .06), y + sy * (w / 2 - .06), z + h + .14), (.12, .12, .2), W_, ch=0, grain=0) for sx in (-1, 1) for sy in (-1, 1)]; b.box((x, y, z + h + .27), (w + .06, w + .06, .07), W_, ch=.02, grain=0); s.put(b, id, 'wall', 'brick', [box(x, y, z + h / 2 + .1, w / 2, w / 2, h / 2 + .2)], hp=90)
def bedw(s, id, x, y, z, rz=0): bed(s, id, x, y, z, rz, 'gbrown')
def inwell(s, id, x0, x1, y0, y1, F, z, n=13, sg=1, mat='limefloor'):
    """Solid stairs with whitewashed cheeks inside the house, from floor F up to z, along y."""
    run = (y1 - y0) / n; b = MB(); B = []; h = (z - F) / n; w = x1 - x0; x = (x0 + x1) / 2; a0 = y0 if sg > 0 else y1
    for i in range(n):
        a = a0 + sg * i * run; e = a + sg * run; t = F + (i + 1) * h; lo, hi = min(a, e), max(a, e); quad(b, [(x0, lo, t), (x1, lo, t), (x1, hi, t), (x0, hi, t)], mat, cell=.8); f = [(x0, a, t - h), (x1, a, t - h), (x1, a, t), (x0, a, t)]; quad(b, f if sg > 0 else f[::-1], W_, cell=.8); quad(b, [(x1, lo, F), (x1, hi, F), (x1, hi, t), (x1, lo, t)], IN, cell=.8); quad(b, [(x0, hi, F), (x0, lo, F), (x0, lo, t), (x0, hi, t)], IN, cell=.8); B.append(box(x, (lo + hi) / 2, (t + F) / 2, w / 2, run / 2 + .01, (t - F) / 2))
    f = [(x0, a0 + sg * (y1 - y0), F), (x1, a0 + sg * (y1 - y0), F), (x1, a0 + sg * (y1 - y0), z), (x0, a0 + sg * (y1 - y0), z)]; quad(b, f[::-1] if sg > 0 else f, IN, cell=.8); s.put(b, id, 'fixed', 'brick', B)
def tins(s, id, P, z=0, hp=6):
    """Olive oil tins; the geraniums in them are plants of the map (marks 'ger')."""
    b = MB(); B = []
    for i, (x, y) in enumerate(P):
        q = random.Random(i + int(x * 31)); M = T(x, y, z, rz=q.uniform(-20, 20)); m = ('tinwhite', 'gblue', 'terrap', 'gochre')[(i + int(abs(x) * 7)) % 4]; b.box((0, 0, .15), (.24, .24, .30), m, ch=0, grain=0, M=M); b.box((0, 0, .296), (.21, .21, .01), 'gsoil', ch=0, grain=0, M=M); B.append(mbox(M, (0, 0, .15), (.12, .12, .15))); s.mark('ger', x, y, z + .28)
    s.put(b, id, 'panel', 'glass', B, ghost=True, hp=hp)
# ------------------------------------------------------------------ the houses of the rows
def talo_ra():
    """White cube with two rooms on each floor and a roof terrace; stairs inside all the way up."""
    s = town('r_talo_a'); W, D, th = 8.4, 8.4, .42; F, U, Z = F0, U0, 5.85; o = Shell(s, W, D, th, 2.1); x0, x1, y0, y1 = inner(o); g, gu = (F + .95, F + 2.0), (U + .85, U + 2.0); sx = x1 - 1.12
    opens(s, o, 0, F, U, W_, IN, {'s': [(-3.0, .85, *g), (1.35, .85, *g)], 'o': [(-1.9, .75, F + 1.2, F + 2.0, {'grille': True, 'open_': (None, None)})]}, {'s': [(-.95, 1.25, 2.25)]}, 3)
    opens(s, o, 1, U, Z, W_, IN, {'s': [(-2.7, .85, *gu), (2.55, .85, *gu)], 'o': [(-1.0, .85, *gu)], 'e': [(-1.6, .85, *gu)], 'n': [(2.6, .75, *gu, {'grille': True})]}, {'s': [(0, 1.15, 2.2, {'leaves': 2})], 'n': [(-.6, 1.05, 2.15)]}, 11)
    ys = 1.45; iwl(s, 'i', T(x0, ys, 0), sx - x0 - .1, F, U - .16, [(2.5, 1.2, 2.15)], IN, IN, .24, 5, 2.2); hole = (sx - .05, x1 + .05, -1.55, 1.30 + .06); inwell(s, 'st', sx, x1, -2.2, 1.30, F, U); simpledeck(s, 'fl', o, F, PV, 2, 2, kind='fixed'); roofdeck(s, 'u', x0 - .1, x1 + .1, y0 - .1, y1 + .1, U, 3, 3, hole, 'floor'); handrail(s, 'hr', [(sx - .08, 1.2), (sx - .08, -1.6), (x1 - .05, -1.6)], U)
    # the way up to the roof along the west wall
    wx = x0 + 1.05; rh = (x0 - .05, wx + .06, -2.0, 1.1); inwell(s, 'sr', x0, wx, -2.0, 1.5, U, Z, 13, -1); roofdeck(s, 'r', x0 - .1, x1 + .1, y0 - .1, y1 + .1, Z, 3, 3, rh); iwl(s, 'j', T(wx + .55, y1 - 2.2, 0), x1 - wx - .55, U, Z - .16, [(2.6, 1.1, 2.1)], IN, IN, .2, 8, 2.3); ground(s, W, D, F)
    paras(s, o, Z, .72); [para(s, f'ph{i}', M, a, e, Z, .62, .2) for i, (M, a, e) in enumerate(((T(wx + .16, 0, 0, rz=90), -1.95, 1.3), (T(0, 1.22, 0), x0 + .02, wx + .06)))]; chimneyw(s, 'ch', x1 - .5, y1 - .55, Z, .95)
    b = MB(); M = o.F['s'] @ T(W / 2, -th / 2); b.box((0, -.42, U - .10), (2.3, .9, .14), W_, ch=.02, grain=0, M=M); [b.box((sg * .8, -.3, U - .28), (.16, .6, .24), W_, ch=.03, grain=0, M=M) for sg in (-1, 1)]; s.put(b, 'bal', 'beam', 'brick', [mbox(M, (0, -.42, U - .1), (1.15, .45, .07))], hp=160); 
    b = MB(); Y = -.84; [b.box((0, Y, U - .03 + g_), (2.24, .03, .03), 'iron', ch=0, M=M) for g_ in (.08, .92)]; [b.box((sg * 1.11, Y / 2 - .02, U - .03 + g_), (.03, -Y, .03), 'iron', ch=0, M=M) for sg in (-1, 1) for g_ in (.08, .92)]; [b.box((-1.11 + 2.22 * i / 12, Y, U + .47), (.014, .014, .86), 'iron', ch=0, M=M) for i in range(13)]; [b.box((sg * 1.11, Y * f, U + .47), (.014, .014, .86), 'iron', ch=0, M=M) for sg in (-1, 1) for f in (.3, .55, .78)]; s.put(b, 'br', 'panel', 'steel', [mbox(M, (0, Y, U + .45), (1.12, .025, .46)), mbox(M, (-1.11, Y / 2, U + .45), (.025, .42, .46)), mbox(M, (1.11, Y / 2, U + .45), (.025, .42, .46))], hp=24)
    # things
    table(s, 'ta', -1.6, -1.2, F, 1.5, .8, 0, mat='gbrown'); [chair(s, f'c{i}', *p, F, r, mat='gblue') for i, (p, r) in enumerate((((-1.95, -1.95), 180), ((-1.2, -.45), 0), ((-2.75, -1.1), 95)))]; divan(s, 'dv', x0 + .02, x0 + .72, -.6, ys - .15, F, 2); shelf(s, 'sh', T(x0, 0, 0, rz=90), -2.7, F + 1.55, 1.0, 4, 3); lyhty(s, -1.5, -1.0, F + 2.05, U - .3)
    jars(s, 'ja', [(x0 + .4, y1 - .4, .3, .85, 'terrap'), (x0 + 1.05, y1 - .38, .28, .78, 'terrap'), (x0 + .4, y1 - 1.05, .22, .6, 'quarry'), (x0 + 1.75, y1 - .34, .2, .5, 'quarry')], F); barrels(s, 'ba', [(1.7, y1 - .42), (2.35, y1 - .42)], F); lyhty(s, .3, 2.6, F + 2.0, U - .3, 'lamp2')
    bedw(s, 'be', 1.6, 2.72, U, 90); chest(s, 'cs', x1 - .32, y0 + .8, U, 90); rug(s, 'rg', .4, -1.5, U, 1.4, 2.7, 90, 'kilim2'); lyhty(s, .2, -.6, U + 2.0, Z - .3, 'lamp3'); tins(s, 'ti', [(-1.95, -4.42), (.05, -4.45), (.38, -4.42)]); s.mark('door', -.95, -D / 2 - 1.2, 0); return s
def barrels(s, id, P, F, r=.3, h=.85):
    b = MB(); B = []
    for x, y in P: b.lathe([(0, 0), (r * .84, 0), (r * .97, h * .28), (r, h * .5), (r * .97, h * .72), (r * .84, h), (r * .78, h - .03), (0, h - .03)], 'oldcut', 12, T(x, y, F)); [b.lathe([(r * k, h * f - .025), (r * k + .008, h * f - .02), (r * k + .008, h * f + .02), (r * k, h * f + .025)], 'iron', 12, T(x, y, F)) for f, k in ((.12, .92), (.36, .995), (.64, .995), (.88, .92))]; B.append(box(x, y, F + h / 2, r * .9, r * .9, h / 2))
    s.put(b, id, 'panel', 'wood', B, inner=True, hp=30)
def talo_rb():
    """Captain's house: a long vaulted room above with a round-headed front, and an open terrace over the lane with a vine."""
    s = town('r_talo_b'); W, D, th = 7.4, 8.4, .42; F, U = F0, U0; o = Shell(s, W, D, th, 2.1); x0, x1, y0, y1 = inner(o); g, gu = (F + .95, F + 1.95), (U + .9, U + 1.95); uw = 4.5; ux = -W / 2 + uw / 2; ZS = U + 1.75
    opens(s, o, 0, F, U, W_, IN, {'s': [(-2.4, .85, *g), (2.75, .7, *g)]}, {'s': [(.7, 1.35, 2.25)]}, 5, dkw={'pic': 'plank'}); simpledeck(s, 'fl', o, F, 'mosaicw', 2, 2, kind='fixed'); ground(s, W, D, F)
    sx = x1 - 1.1; inwell(s, 'st', sx, x1, .1, 3.6 - .0, F, U, 13, -1); hole = (sx - .05, x1 + .05, .05, 2.95)
    iwl(s, 'i', T(x0, 1.0, 0), sx - x0 - .1, F, U - .16, [(3.4, 1.2, 2.15)], IN, IN, .24, 5, 2.2); roofdeck(s, 'u', x0 - .1, x1 + .1, y0 - .1, y1 + .1, U, 3, 3, hole, lambda x, y: 'floor' if x < .9 else RF)
    # upper room: walls along the sides, round ends
    yf = -1.6; ud = D / 2 - yf; uy = (yf + D / 2) / 2; u = Shell(s, uw, ud, .38, 2.2); R = 1.42
    with s.at(T(ux, uy, 0), 'u'):
        opens(s, u, 1, U, ZS, W_, IN, {'o': [(1.0, .75, U + .8, U + 1.6)]}, {'e': []}, 9, skip='sne'); E = u.F['e']; mpan(s, 'ue', E, u.L['e'], U, ZS + .0, [(u.u('e', -1.7), 1.05, 1.72)], 31); gdoor(s, 'ed', E, u.u('e', -1.7), 1.05, 1.70, U, .38, leaves=1, band=None)
        f = lambda x: ZS + (R + .13) * math.sqrt(max(0, 1 - ((x - uw / 2) / (uw / 2)) ** 2))
        for d, M, hs in (('s', u.F['s'], [(uw / 2 - .55, uw / 2 + .55, U - .01, U + 2.15), (uw / 2 - 1.75, uw / 2 - 1.05, U + .9, U + 1.75), (uw / 2 + 1.05, uw / 2 + 1.75, U + .9, U + 1.75)]), ('n', u.F['n'], [(uw / 2 - .5, uw / 2 + .5, U - .01, U + 2.1)])):
            n = 6; [mpanel(s, f'{d}{k}', M, uw * k / n, uw * (k + 1) / n, U, f, hs, W_, IN, .38, seed=k * 3 + ord(d), ends=(k == 0, k == n - 1), core=CO) for k in range(n)]
            b = MB(); rim(b, [(uw / 2 - uw / 2 * math.cos(math.pi * q / 14), ZS + (R + .13) * math.sin(math.pi * q / 14)) for q in range(15)], .38, M); s.put(b, f'rm{d}', 'beam', 'brick', [mbox(M, (uw / 2 + k, 0, f(uw / 2 + k)), (.6, .19, .06)) for k in (-.7, .7)], hp=60, ghost=True)
        gdoor(s, 'sd', u.F['s'], uw / 2, 1.1, 2.15, U, .38, leaves=2, light=.3, pic='sash'); [gwin(s, f'sw{i}', u.F['s'], uw / 2 + sg * 1.4, .7, U + .9, U + 1.75, .38, (170, None) if sg < 0 else (None, 168)) for i, sg in enumerate((-1, 1))]; gdoor(s, 'nd', u.F['n'], uw / 2, 1.0, 2.1, U, .38, leaves=1)
        barrel(s, 'v', -uw / 2, uw / 2, -ud / 2 + .38, ud / 2 - .38, ZS, R, .2, 3, W_, IN); bedw(s, 'be', -1.25, 1.4, U, 0); chest(s, 'cs', 1.3, 2.2, U); rug(s, 'rg', .1, -.6, U, 1.3, 2.6); lyhty(s, 0, .4, U + 2.1, ZS + R - .25); table(s, 'ta', -1.2, -1.3, U, .7, .7, 0, mat='gbrown'); chair(s, 'ch', -1.2, -.6, U, 0, mat='gblue')
    xe = -W / 2 + uw; pts = {'s': [], 'e': [], 'n': [(xe - .1 + (0), -W / 2)]}; para(s, 'ps', o.F['s'], 0, W, U, .78, .3); para(s, 'pe', o.F['e'], 0, o.L['e'], U, .78, .3); para(s, 'pw', o.F['o'], ud - th + .1, o.L['o'], U, .78, .3); para(s, 'pn', o.F['n'], .0, .9, U, .78, .3)
    handrail(s, 'hr', [(sx - .08, .0), (sx - .08, 2.95), (x1 - .05, 2.95)][::1], U); pergola_(s, 'pg', -W / 2 + .5, W / 2 - .45, -D / 2 + .35, yf - .15, U, 2.35)
    table(s, 'tt', 1.6, -2.9, U, 1.2, .75, 10, mat='gblue'); [chair(s, f'tc{i}', *p, U, r, mat='gblue') for i, (p, r) in enumerate((((1.2, -3.55), 170), ((2.0, -2.2), 12)))]; jars(s, 'jt', [(x1 - .25, -.7, .26, .72, 'terrap')], U)
    divan(s, 'dv', x0 + .02, x0 + .72, -2.9, .5, F, 3); table(s, 'tg', -1.7, -1.5, F, 1.3, .75, 90, mat='gbrown'); [chair(s, f'gc{i}', *p, F, r, mat='gbrown') for i, (p, r) in enumerate((((-1.0, -1.9), 270), ((-1.05, -1.0), 262)))]; shelf(s, 'sh', T(x0, 0, 0, rz=90), -.6, F + 1.6, 1.2, 4, 9); jars(s, 'ja', [(x0 + .4, y1 - .4, .3, .85, 'terrap'), (x0 + 1.05, y1 - .4, .26, .7, 'quarry')], F); nets(s, 'ne', -.3, y1 - .7, F, 1.1, .7, 4); lyhty(s, -1.6, -1.2, F + 2.0, U - .3, 'lamp2'); lyhty(s, -1.4, 2.4, F + 2.0, U - .3, 'lamp3'); tins(s, 'ti', [(-.35, -4.42), (1.75, -4.42)]); s.mark('door', .7, -D / 2 - 1.2, 0); return s
def mpan(s, id, M, L, z0, z1, doors, seed=0, wins=(), th=.38, out=W_, inn=IN, step=2.1): wall(s, id, M, L, z0, z1, wins, doors, out, inn, th=th, step=step, zs=[z0, z1], corner=(0, 0), trim=None, frames=False, make=mpanel, mat='brick', core=CO, seed=seed)
def nets(s, id, x, y, F, w=1.2, d=.8, n=4, seed=0):
    """A heap of fishing nets with cork floats."""
    b = MB(); q = random.Random(seed + int(x * 10)); [pillow(b, x - w / 2 * k + q.uniform(-.08, .08), x + w / 2 * k + q.uniform(-.08, .08), y - d / 2 * k, y + d / 2 * k, F + .10 * i - .02, .16, seed=i + seed, mat=('netb', 'nety')[(i + seed) % 2], n=6) for i, k in enumerate((1, .86, .66)[:max(1, n - 1)])]; [b.sphere((x + q.uniform(-.45, .45) * w, y + q.uniform(-.45, .45) * d, F + .26 + q.uniform(-.06, .08)), .055, 'orangef' if i % 2 else 'oldcut', 6, 4) for i in range(8)]; s.put(b, id, 'panel', 'canvas', [box(x, y, F + .14, w / 2, d / 2, .14)], hp=20)
def pergola_(s, id, x0, x1, y0, y1, z, h, vine=True):
    """Posts and laths with a vine over them."""
    b = MB(); P = [(x, y) for x in (x0, x1) for y in (y0, y1)]; [b.box((x, y, z + h / 2), (.09, .09, h), 'gwhitew', ch=0) for x, y in P]; [b.box(((x0 + x1) / 2, y, z + h + .04), (x1 - x0 + .5, .07, .1), 'gwhitew', ch=0) for y in (y0, y1)]; n = max(2, round((x1 - x0) / .62)); [b.box((x0 + (x1 - x0) * i / n, (y0 + y1) / 2, z + h + .12), (.05, y1 - y0 + .6, .06), 'gwhitew', ch=0, grain=1) for i in range(n + 1)]; s.put(b, id, 'panel', 'wood', [box(x, y, z + h / 2, .045, .045, h / 2) for x, y in P] + [box((x0 + x1) / 2, y, z + h + .05, (x1 - x0) / 2 + .2, .04, .05) for y in (y0, y1)], hp=60)
    if vine:
        nx, ny = max(1, round((x1 - x0) / 1.55)), max(1, round((y1 - y0) / 1.55)); [s.mark('vine', x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny, z + h + .16) for i in range(nx) for j in range(ny)]
def talo_rc():
    """House of a merchant: a coloured front with white pilasters, a pediment towards the sea, a tiled roof, high rooms."""
    s = town('r_talo_c'); W, D, th = 9.0, 8.4, .44; F, U, Z = F0, U0, 6.0; o = Shell(s, W, D, th, 2.1); x0, x1, y0, y1 = inner(o); g, gu = (F + .8, F + 2.2), (U + .75, U + 2.25); col = 'ffront'; oc = lambda d, x: col; wk = {'mat': 'ggreen', 'pic': 'lou', 'bt': .13}; dk = {'mat': 'ggreen', 'bt': .16}
    opens(s, o, 0, F, U, oc, IN, {'s': [(-2.75, .95, *g), (2.75, .95, *g)], 'e': [(-1.8, .8, *g)], 'o': [(-1.8, .8, *g)]}, {'s': [(0, 1.45, 2.5, {'light': .42})]}, 5, wkw=wk, dkw=dk); opens(s, o, 1, U, Z, oc, 'rosein', {'s': [(-2.75, .95, *gu, {'head': .26}), (2.75, .95, *gu, {'head': .26})], 'e': [(-1.8, .8, *gu)], 'o': [(-1.8, .8, *gu)], 'n': [(-2.6, .8, *gu)]}, {'s': [(0, 1.15, 2.35, {'light': .35, 'pic': 'sash', 'head': .28})], 'n': [(1.2, 1.1, 2.2)]}, 17, wkw=wk, dkw=dk)
    simpledeck(s, 'fl', o, F, 'mosaicw', 2, 2, kind='fixed'); ground(s, W, D, F); sx = x0 + 1.15; inwell(s, 'st', x0, sx, -.35, 3.15, F, U, 13, 1); hole = (x0 - .05, sx + .05, .25, 3.2); roofdeck(s, 'u', x0 - .1, x1 + .1, y0 - .1, y1 + .1, U, 3, 3, hole, 'floor'); handrail(s, 'hr', [(sx + .08, 3.05), (sx + .08, .2), (x0 + .05, .2)], U, 'ggreen')
    iwl(s, 'i', T(sx + .12, .6, 0), x1 - sx - .12, F, U - .16, [(1.3, 1.3, 2.25)], IN, IN, .24, 5, 2.2); iwl(s, 'j', T(1.9, y0, 0, rz=90), 3.4, U, Z - .16, [(2.4, 1.1, 2.15)], 'rosein', 'rosein', .2, 6, 2.2); roofdeck(s, 'c', x0 - .1, x1 + .1, y0 - .1, y1 + .1, Z, 3, 3, None, 'planks', False, 'whitel')
    # pilasters, bands, pediment, roof with its ridge towards the sea
    b = MB(); [ybox(b, sg * W / 2 - (.36 if sg > 0 else .05), sg * W / 2 + (.05 if sg > 0 else .36), -D / 2 - .05, -D / 2 + .02, F, Z, W_, ch=.012) for sg in (-1, 1)]; [ybox(b, sg * W / 2 - (.43 if sg > 0 else .09), sg * W / 2 + (.09 if sg > 0 else .43), -D / 2 - .09, -D / 2 + .02, z, z + .16, W_, ch=.012) for sg in (-1, 1) for z in (F + .02, U - .18, Z - .16)]; ybox(b, -W / 2 - .02, W / 2 + .02, -D / 2 - .07, -D / 2 + .02, U - .16, U - .04, W_, ch=.012); s.put(b, 'pi', 'window', 'brick', [box(sg * (W / 2 - .16), -D / 2 - .03, Z / 2, .2, .04, Z / 2) for sg in (-1, 1)], ghost=True, hp=300); cornice(s, 'co', W, D, Z - .02, W_, .16, .16)
    P = 24; t = math.tan(rad(P)); h = W / 2 * t
    for k, yy, M in (('s', -D / 2, T(-W / 2, -D / 2 + .22)), ('n', D / 2, T(W / 2, D / 2 - .22, 0, rz=180))): gable2(s, 'g' + k, M, W, Z + .06, P, col if k == 's' else W_, 'planks', .32, 4, (), (), None, make=mpanel, mat='brick', core=CO)
    b = MB(); M = T(0, -D / 2); L = math.hypot(W / 2 + .2, h); [b.box((sg * (W / 4 + .05), -.08, Z + h / 2 + .12), (L + .15, .30, .15), W_, (0, sg * P, 0), ch=.02, grain=0, M=M) for sg in (-1, 1)]; b.lathe([(.30, 0), (.30, .06), (.22, .10), (.0, .11)], W_, 14, M @ T(0, .06, Z + h * .42, rx=90)); [b.prism([(-.20, 0), (.20, 0), (.12, .22), (.16, .38), (0, .60), (-.16, .38), (-.12, .22)], .10, 'terrap', M @ T(x, -.06, z), axis='Y') for x, z in ((0, Z + h + .22), (-W / 2 - .02, Z + .10), (W / 2 + .02, Z + .10))]; s.put(b, 'pd', 'window', 'brick', [mbox(M, (sg * W / 4, -.08, Z + h / 2 + .1), (W / 4, .15, .3)) for sg in (-1, 1)], ghost=True, hp=200)
    with s.at(T(rz=90), 't'): tile_roof(s, D, W, Z + .02, P, .30, .10, 3, 2, 'terra', 'planks', None)
    b = MB(); M = o.F['s'] @ T(W / 2, -th / 2); bw = 1.9; ybox(b, -bw / 2, bw / 2, -.85, .02, U - .14, U, 'marmor', M, ch=.02); [b.prism([(0, -.62), (-.14, -.58), (-.2, -.36), (-.62, -.14), (0, -.14)], .16, W_, M @ T(sg * .72, 0, U), ch=.012) for sg in (-1, 1)]; s.put(b, 'bal', 'beam', 'stone', [mbox(M, (0, -.42, U - .08), (bw / 2, .43, .08))], hp=170)
    b = MB(); [b.box((0, -.80, U + g_), (bw - .06, .03, .03), 'iron', ch=0, M=M) for g_ in (.08, .5, .95)]; [b.box((sg * (bw / 2 - .04), -.40, U + g_), (.03, .8, .03), 'iron', ch=0, M=M) for sg in (-1, 1) for g_ in (.08, .95)]; [b.box((-bw / 2 + .04 + (bw - .08) * i / 12, -.80, U + .5), (.014, .014, .9), 'iron', ch=0, M=M) for i in range(13)]; [b.box((sg * (bw / 2 - .04), -.8 * f, U + .5), (.014, .014, .9), 'iron', ch=0, M=M) for sg in (-1, 1) for f in (.25, .5, .75)]; s.put(b, 'br', 'panel', 'steel', [mbox(M, (0, -.8, U + .48), (bw / 2, .025, .48)), *[mbox(M, (sg * (bw / 2 - .04), -.4, U + .48), (.025, .4, .48)) for sg in (-1, 1)]], hp=24)
    table(s, 'ta', 1.6, -1.6, F, 1.7, .9, 8, mat='darkwood'); [chair(s, f'c{i}', *p, F, r, mat='darkwood') for i, (p, r) in enumerate((((1.2, -2.45), 172), ((2.1, -.75), 8), ((.35, -1.7), 100)))]; rug(s, 'rg', 1.6, -1.6, F, 1.8, 3.2, 90, 'kilim'); chest(s, 'cs', x1 - .32, -.4, F, 90); hangrug(s, 'hr2', T(x1, 0, 0, rz=-90), -.8 + .8, F + 1.6, .9, 1.5, 'kilim2'); lyhty(s, 1.5, -1.6, F + 2.05, U - .3); jars(s, 'ja', [(x1 - .4, y1 - .4, .3, .85, 'terrap'), (x1 - 1.05, y1 - .4, .28, .8, 'terrap'), (x1 - 1.7, y1 - .36, .22, .6, 'quarry')], F); barrels(s, 'ba', [(.5, y1 - .42), (-.2, y1 - .42)], F); lyhty(s, 1.2, 2.4, F + 2.0, U - .3, 'lamp2')
    bedw(s, 'be', 3.0, -1.5, U, 0); rug(s, 'rg2', -1.2, -1.8, U, 1.5, 2.9, 90, 'kilim2'); divan(s, 'dv', x0 + .02, x0 + .7, -3.6, -1.9 + .6, U, 5) if False else None; table(s, 'tb', -1.3, -1.8, U, 1.1, .7, 0, mat='darkwood'); chair(s, 'cb', -1.3, -1.1, U, 0, mat='darkwood'); shelf(s, 'sh', T(x1, 0, 0, rz=-90), -2.4, U + 1.6, 1.2, 5, 4); lyhty(s, -.6, -.8, U + 2.1, Z - .2, 'lamp3'); tins(s, 'ti', [(-1.05, -4.45), (1.05, -4.45)]); s.mark('door', 0, -D / 2 - 1.2, 0); return s
TOWN = [talo_ra, talo_rb, talo_rc]
if __name__ == '__main__': main('rodos', TOWN)
