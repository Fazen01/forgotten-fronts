"""What the real city needs besides the houses from before: a corner house with a tower, a red brick shop house, an old merchant's house, yard walls and gates, a wooden bridge, the castle's great hall over a dark cellar, market stalls. Run: FF_SUMMER=1 tools/blender/build.sh kaupunki.py talo_k ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitcity import *
from sisustus import *
from viipuri import inner, base
from kulissit import walls, foots, portal, ax, corner, nm, on
from linna import block
def talo_k():
    """Corner house, about 1908: two fronts (south and east), a round tower hanging over the corner under a tall green spire, shops below."""
    s = town('talo_k'); W, D, L = 14.6, 14.6, [.3, 4.5, 8.1, 11.6, 14.9]; sh = Shell(s, W, D); S, E, N, O = sides(W, D); X = [-6.0, -3.75, -1.5, .75, 3.0]
    def front(i): return [(-5.7, 1.5, L[0] + .8, L[0] + 3.2, dict(board=1)), (-3.4, 1.5, L[0], L[0] + 2.9, dict(shut='brown', style='none')), (-.5, 2.3, L[0] + .7, L[0] + 3.2, dict(board=1)), (3.0, 2.3, L[0] + .7, L[0] + 3.2)] if i == 0 else [(p, 1.15, L[i] + .75, L[i] + (2.75, 2.6, 2.35)[i - 1]) for p in X]
    back = lambda i: [(p, 1.05, L[i] + .95, L[i] + 2.5, dict(board=1) if i == 0 else {}) for p in ax(4, 3.4)]
    for i, (z0, z1) in enumerate(zip(L, L[1:])):
        o = 'ashlar' if i == 0 else 'greenl'; kw = dict(orn='whitel', sill='trimstone', frame='white'); st = ('key', 'head', 'ped', 'band')[i]
        mock(s, f's{i}', S, W, z0, z1, [(w[0] + W / 2, *w[1:]) for w in front(i)], o, 3, style=st, seed=i * 7 + 1, **kw); mock(s, f'e{i}', E, D, z0, z1, [(D / 2 - w[0], *w[1:]) for w in front(i)], o, 3, style=st, seed=i * 7 + 2, **kw)
        for d, M in (('n', N), ('o', O)): mock(s, f'{d}{i}', M, W, z0, z1, [(W / 2 + w[0], *w[1:]) for w in back(i)], o, 2, style='none', seed=i * 7 + (3 if d == 'n' else 5), **kw)
    portal(s, 'por', S, W / 2 - 3.4, 1.5, 2.9, L[0]); portal(s, 'pore', E, D / 2 + 3.4, 1.5, 2.9, L[0]); C = (W / 2 - .15, -D / 2 + .15); dg = [180 + 45 * k for k in range(7)]
    oriel(s, 'or', C, 2.25, dg, L[1:] + [L[4] + 2.7], 'greenl', win=(.95, .85, 2.6), mat='thick', hp=None, orn='whitel', frame='white', base=1.3); b = MB(); b.loft([[(C[0] + r * math.cos(rad(a)), C[1] + r * math.sin(rad(a)), z) for a in dg] for r, z in ((.35, L[1] - 1.75), (.9, L[1] - 1.45), (1.6, L[1] - .8), (2.2, L[1] - .12), (2.3, L[1] + .02))], 'ashlar', False, False, closed=False); s.put(b, 'corb', 'fixed', 'concrete', [box(C[0], C[1], L[1] - .5, 1.3, 1.3, .5)])
    z = L[4] + 2.7; b = MB(); [quad(b, [(C[0], C[1], z), (C[0] + 2.25 * math.cos(rad(a)), C[1] + 2.25 * math.sin(rad(a)), z), (C[0] + 2.25 * math.cos(rad(a + 45)), C[1] + 2.25 * math.sin(rad(a + 45)), z), (C[0], C[1], z)][:4], 'dark', None, cell=9) for a in dg[:0]]
    for a, e in ((90, 135), (135, 180)): p, q = [(C[0] + 2.25 * math.cos(rad(t)), C[1] + 2.25 * math.sin(rad(t))) for t in (a, e)]; quad(b, [(*p, L[4] - .1), (*q, L[4] - .1), (*q, z), (*p, z)], 'greenl', None, cell=9)
    s.put(b, 'turb', 'fixed', 'concrete', [box(C[0], C[1], L[4] + 1.35, 1.6, 1.6, 1.35)]); spire(s, 'sp', C, [(2.6, z - .1), (2.62, z + .05), (2.3, z + .8), (1.75, z + 2.0), (1.5, z + 3.0), (.8, z + 5.2), (.3, z + 7.2), (.05, z + 8.6)], 'tingreen')
    b = MB(); moulding(b, sh, L[1] - .28, [(0, .16, .1), (.16, .3, .2)], 'trimstone'); moulding(b, sh, L[4] - .46, CORNICE, 'whitel'); dentils(b, sh, L[4] - .34, 'whitel', 'se', .15, .44, .26, .14); quoins(b, sh, L[1] + .04, L[4] - .5, 'whitel', ('so', 'ne'), .42); hoops(s, b, 'band', 'stone'); zr = fixedroof(s, 'roof', W, D, L[4], 33, .35, 'tiles', 'trimstone', True)
    dormer(s, 'd1', -2.9, -D / 2 + 1.1, L[4] + .75, 1.3, 1.3, 40, 'tiles', 'greenl', -1, 33); dormer(s, 'd2', .6, -D / 2 + 1.1, L[4] + .75, 1.3, 1.3, 40, 'tiles', 'greenl', -1, 33); stacks(s, 'ch', [(-3.2, 1.6, L[4] + 2.0, zr + .7, 1.4, .6), (3.0, 2.6, L[4] + 2.0, zr + .7, 1.4, .6)], pots=3); pipe(s, 'rp', -W / 2 + .3, -D / 2, .1, L[4] - .45); foots(s, W, D, L[0], 'granite'); return s
def talo_g():
    """Red brick shop house, about 1912: big panes under awnings, white stone round the windows, a stepped gable in the middle and dormers beside it."""
    s = town(nm('talo_g')); W, D, L = 18.0, 11.0, [.3, 4.4, 8.0, 11.5]; sh = Shell(s, W, D); S = sides(W, D)[0]; X = [-7.6, -5.4, -1.6, 0, 1.6, 5.4, 7.6]
    front = lambda i, z: [(-7.0, 2.5, z + .55, z + 3.1, dict(board=1)), (-3.7, 2.5, z + .55, z + 3.1), (3.7, 2.5, z + .55, z + 3.1, dict(board=1)), (7.0, 2.5, z + .55, z + 3.1, dict(board=1)), (0, 1.8, z, z + 2.9, dict(shut='greentrim', style='none'))] if i == 0 else [(p, 1.2, z + .8, z + (2.75, 2.5)[i - 1]) for p in X]
    walls(s, W, D, L, ['granite', 'clinker'], front, lambda i, z: [(p, 1.1, z + .95, z + 2.5, dict(board=1) if i == 0 else {}) for p in ax(5, 3.4)], styles=['key', 'head', 'key'], flank=lambda i, z: [(p, 1.35, z + .8, z + 3.1, dict(board=1)) if i == 0 else (p, 1.2, z + .8, z + (2.75, 2.5)[i - 1]) for p in ax(3, 3.1)]); portal(s, 'por', S, W / 2, 1.8, 2.9, L[0]); b = MB(); moulding(b, sh, L[1] - .3, [(0, .16, .1), (.16, .32, .2)], 'trimstone', 'seno'); moulding(b, sh, L[2] - .1, [(0, .16, .05)], 'whitel', on('sn')); moulding(b, sh, L[3] - .42, CORNICE, 'whitel', 'seno'); quoins(b, sh, L[1] + .04, L[3] - .46, 'whitel', ('se', 'so', 'ne', 'no'), .42); [ybox(b, W / 2 + p - .22, W / 2 + p + .22, -.09, .02, L[1] + .02, L[3] - .42, 'whitel', S) for p in (-3.5, 3.5)]; hoops(s, b, 'band', 'stone')
    for i, p in enumerate((-7.0, -3.7, 3.7, 7.0)):
        if i != 2: flag_awning(s, f'aw{i}', S @ T(0, 0, 0), W / 2 + p, 2.7, L[0] + 3.3, 1.1, .5, (('cloth', 'linen'), ('greentrim', 'linen'))[i % 2])
    zr = fixedroof(s, 'roof', W, D, L[3], 40, .35, 'tinblack', 'trimstone', True); showgable(s, 'sg', 0, -D / 2, L[3], [(3.4, 0), (3.4, 1.0), (2.7, 1.0), (2.7, 1.9), (1.9, 1.9), (1.9, 2.8), (1.1, 2.8), (1.1, 3.6), (0, 3.7)], .45, 'clinker', 'whitel', 'tinblack', 40)
    for i, x in enumerate((-6.6, -4.6, 4.6, 6.6)): dormer(s, f'd{i}', x, -D / 2 + 1.0, L[3] + .95, 1.2, 1.2, 40, 'tinblack', 'whitel', -1, 40)
    stacks(s, 'ch', [(-4.6, 1.2, L[3] + 2.6, zr + .8, 1.5, .6), (4.6, 1.2, L[3] + 2.6, zr + .8, 1.5, .6)], pots=3); pipe(s, 'rp', -W / 2 + .35, -D / 2, .1, L[3] - .45); pipe(s, 'rp2', W / 2 - .35, -D / 2, .1, L[3] - .45); foots(s, W, D, L[0], 'granite'); return s
def talo_h():
    """Merchant's house from the Middle Ages: thick stone, few small windows with shutters, a steep tiled roof with its gable to the street (south) and a beam to hoist sacks."""
    s = town('talo_h'); W, D, L = 9.4, 12.6, [.3, 3.6, 6.6]; PI = 54; S, E, N, O = sides(W, D); t = math.tan(rad(PI)); Z = L[-1]; sh = Shell(s, W, D); sh_ = dict(style='key', orn='granite', frame='brown')
    for i, (z0, z1) in enumerate(zip(L, L[1:])):
        o = 'boulder' if i == 0 else 'whitel'; k = dict(orn='granite', frame='brown', sill='granite', style='key')
        mock(s, f's{i}', S, W, z0, z1, [(2.0, .95, z0 + 1.1, z0 + 2.3, dict(board=1)), (W / 2 + .3, 1.5, z0, z0 + 2.45, dict(shut='oldcut', style='none')), (W - 1.7, .95, z0 + 1.1, z0 + 2.3, dict(board=1))] if i == 0 else [(p, .9, z0 + .85, z0 + 2.1) for p in (1.8, W / 2, W - 1.8)], o, 2, seed=i + 1, **k)
        mock(s, f'n{i}', N, W, z0, z1, [(p, .9, z0 + 1.0, z0 + 2.2, dict(board=1) if i == 0 else {}) for p in (2.6, W - 2.6)], o, 2, seed=i + 9, **k)
        for d, M, q in (('e', E, 21), ('o', O, 31)): mock(s, f'{d}{i}', M, D, z0, z1, [(p, .85, z0 + 1.0, z0 + 2.15, dict(board=1) if (i + int(p)) % 2 else {}) for p in (2.6, 6.3, 10.0)], o, 2, seed=i + q, **k)
    portal(s, 'por', S, W / 2 + .3, 1.5, 2.45, L[0], 'oldcut', 'granite', False); h = W / 2 * t
    for d, M in (('s', S), ('n', N)):  # stepped gables standing above the roof
        b = MB(); B = []; n = 6
        for j in range(n):
            a, e = j * W / 2 / n, (j + 1) * W / 2 / n; top = Z + e * t + .55
            for sg in (0, 1):
                x0, x1 = (a, e) if not sg else (W - e, W - a); quad(b, [(x0, 0, Z), (x1, 0, Z), (x1, 0, top), (x0, 0, top)], 'whitel', M, cell=2.2); quad(b, [(x1, .42, Z), (x0, .42, Z), (x0, .42, top), (x1, .42, top)], 'whitel', M, cell=9); ybox(b, x0 - .05, x1 + .05, -.07, .49, top, top + .1, 'tiles', M); X = x0 if not sg else x1; low = Z if j == 0 else Z + a * t + .55; q = [(X, .42, low), (X, 0, low), (X, 0, top), (X, .42, top)]; quad(b, q if not sg else q[::-1], 'whitel', M, cell=9); B.append(mbox(M, ((x0 + x1) / 2, .21, (Z + top) / 2), ((x1 - x0) / 2, .21, (top - Z) / 2)))
        for zz, w_, h_ in ((Z + .7, .95, 1.35), (Z + 3.2, .6, .8)): ybox(b, W / 2 - w_ / 2, W / 2 + w_ / 2, -.03, .01, zz, zz + h_, 'oldcut', M); [ybox(b, W / 2 + sg * (w_ / 2 + .07) - .07, W / 2 + sg * (w_ / 2 + .07) + .07, -.05, .01, zz - .06, zz + h_ + .08, 'granite', M) for sg in (-1, 1)]; ybox(b, W / 2 - w_ / 2 - .14, W / 2 + w_ / 2 + .14, -.06, .01, zz + h_, zz + h_ + .14, 'granite', M)
        if d == 's': strut(b, (W / 2, .1, Z + 4.45), (W / 2, -1.1, Z + 4.45), .16, .18, 'oldcut', M); b.tube([(W / 2, -.95, Z + 4.36), (W / 2, -.95, Z + 3.5)], .018, 'burlap', 5, M=M); b.tube([(W / 2, -.95 + math.sin(q) * .07, Z + 3.44 + math.cos(q) * .07) for q in np.linspace(0, 5, 8)], .016, 'iron', 5, M=M)
        s.put(b, 'gab' + d, 'fixed', 'concrete', B)
    b = MB(); zr = Z + h; bx = []
    for sg in (-1, 1): M = T(rz=90 if sg < 0 else -90); a = W / 2 + .3; e = D / 2 - .4; q = [(-e, -a, Z - .3 * t + .06), (e, -a, Z - .3 * t + .06), (e, 0, zr + .06), (-e, 0, zr + .06)]; l = a / math.cos(rad(PI)); b.add(q, [(0, 1, 2, 3)], [[(0, 0), (2 * e, 0), (2 * e, l), (0, l)]], 'tiles', False, M); quad(b, [(-e, -a, Z - .3 * t - .04), (e, -a, Z - .3 * t - .04), (e, -a, Z - .3 * t + .06), (-e, -a, Z - .3 * t + .06)], 'planks', M, cell=9); quad(b, [(-e, -W / 2 + .02, Z - .3 * t - .04), (e, -W / 2 + .02, Z - .3 * t - .04), (e, -a, Z - .3 * t - .04), (-e, -a, Z - .3 * t - .04)], 'planks', M, cell=9); bx.append(mbox(M @ T(0, -a, Z - .3 * t) @ T(rx=PI), (0, l / 2, 0), (e, l / 2, .06)))
    strut(b, (0, -D / 2 + .4, zr + .08), (0, D / 2 - .4, zr + .08), .2, .1, 'tiles'); s.put(b, 'roof', 'fixed', 'concrete', bx); stacks(s, 'ch', [(1.0, 1.6, zr - 2.4, zr + .9, .9, .7)]); b = MB(); moulding(b, sh, L[1] - .1, [(0, .14, .06)], 'granite'); hoops(s, b, 'band', 'stone'); foots(s, W, D, L[0], 'boulder'); return s
def yardwall(s, x0, x1, hts, out='greyl', th=.34, seed=0):
    """Plastered yard wall on a stone foot with tiles on top, in sections a charge can knock over."""
    n = max(1, round((x1 - x0) / 2)); w = (x1 - x0) / n; q = random.Random(seed)
    for i in range(n):
        a, e = x0 + i * w, x0 + (i + 1) * w; h = hts; b = MB(); y = th / 2; [quad(b, [(p, sg * y, .35), (r, sg * y, .35), (r, sg * y, h), (p, sg * y, h)], out, None, cell=1.0) for sg, p, r in ((-1, a, e), (1, e, a))]
        [quad(b, [(p, sg * (y + .05), -.6), (r, sg * (y + .05), -.6), (r, sg * (y + .05), .35), (p, sg * (y + .05), .35)], 'fieldstone', None, cell=1.2) for sg, p, r in ((-1, a, e), (1, e, a))]; [quad(b, [(p, sg * (y + .05), .35), (r, sg * (y + .05), .35), (r, sg * y, .35), (p, sg * y, .35)], 'fieldstone', None, cell=9) for sg, p, r in ((-1, a, e), (1, e, a))]
        for sg in (-1, 1): c = [(a, sg * (y + .12), h), (e, sg * (y + .12), h), (e, 0, h + .24), (a, 0, h + .24)]; quad(b, c if sg < 0 else [c[1], c[0], c[3], c[2]], 'tiles', None, cell=2.1); quad(b, [(e, sg * (y + .12), h), (a, sg * (y + .12), h), (a, 0, h), (e, 0, h)][::(1 if sg < 0 else -1)], 'brick', None, cell=9)
        for x, sg in ((a, -1), (e, 1)):
            v = [(x, -y - .05, -.6), (x, y + .05, -.6), (x, y + .05, .35), (x, -y - .05, .35)]; quad(b, v if sg > 0 else v[::-1], 'fieldstone', None, cell=9); v = [(x, -y, .35), (x, y, .35), (x, y, h), (x, -y, h)]; quad(b, v if sg > 0 else v[::-1], out if (x in (x0, x1)) else 'brick', None, cell=9); v = [(x, -y - .12, h), (x, y + .12, h), (x, 0, h + .24)]; b.add(v if sg > 0 else v[::-1], [(0, 1, 2)], [[(p[1], p[2]) for p in (v if sg > 0 else v[::-1])]], 'brick', False)
        s.put(b, f'w{seed}{i}', 'wall', 'brick', [box((a + e) / 2, 0, (h + .1 - .6) / 2, w / 2, y + .02, (h + .1 + .6) / 2)], hp=300)
def pihamuuri(): s = town('pihamuuri'); yardwall(s, -2, 2, 2.5, 'greyl', seed=1); return s
def pihamuuri2(): s = town('pihamuuri2'); yardwall(s, -1, 1, 2.5, 'greyl', seed=2); return s
def pihaportti():
    """Gateway to a yard, 4.4 m wide: two stone posts and wooden gates that stand open inwards (back)."""
    s = town('pihaportti'); b = MB(); B = []; P = 1.55
    for sg in (-1, 1): x = sg * (P + .32); ybox(b, x - .32, x + .32, -.3, .3, -.6, 2.95, 'ashlar', ch=.02); ybox(b, x - .4, x + .4, -.38, .38, 2.95, 3.1, 'trimstone', ch=.02); b.lathe([(.12, 3.1), (.1, 3.16), (.26, 3.3), (.28, 3.44), (.2, 3.58), (.05, 3.66), (0, 3.67)], 'trimstone', 12, M=T(x, 0)); B.append(box(x, 0, 1.3, .34, .32, 1.9))
    s.put(b, 'post', 'fixed', 'rock', B)
    for i, sg in enumerate((-1, 1)):
        b = MB(); M = T(sg * (P - .06), .32, 0, rz=90 - sg * 27); [ybox(b, k * .21 + .01, (k + 1) * .21 - .005, -.025, .025, .12, 2.25 + .22 * math.sin(k / 6 * math.pi / 2), 'greentrim', M) for k in range(7)]; [ybox(b, 0, 1.47, -sg * .025, -sg * .07, z, z + .12, 'greentrim', M) for z in (.4, 1.8)]; [ybox(b, 0, .5, -.035, -.03, z + .03, z + .09, 'iron', M) for z in (.4, 1.8)]; s.put(b, f'gate{i}', 'panel', 'wood', [mbox(M, (.74, 0, 1.2), (.73, .04, 1.1))], hp=70)
    return s
def puusilta():
    """Army footbridge of logs and planks along x, 12 m long and 2.6 m wide, on trestles in the water. z = 0 is the walking level."""
    s = town('puusilta'); s.ground = False; L, W = 12.0, 2.6; b = MB(); q = random.Random(3); X = L / 2
    for i in range(48): x = -X + (i + .5) * L / 48; b.box((x, q.uniform(-.03, .03), -.035 + q.uniform(-.006, .006)), (.235, W + q.uniform(-.06, .1), .07), 'planks', (0, 0, q.uniform(-.8, .8)))
    [strut(b, (-X, y, -.2), (X, y, -.2), .2, .24, 'oldcut') for y in (-.95, 0, .95)]; s.put(b, 'deck', 'fixed', 'wood', [box(0, 0, -.16, X, W / 2, .16)]); b = MB(); B = []
    for x in (-4.5, -1.5, 1.5, 4.5):
        [b.tube([(x, sg * 1.0, -.3), (x, sg * 1.25, -4.2)], .12, 'oldcut', 8) for sg in (-1, 1)]; strut(b, (x, -1.35, -.42), (x, 1.35, -.42), .2, .2, 'oldcut'); strut(b, (x + .12, -1.1, -.7), (x + .12, 1.2, -2.6), .14, .05, 'planks'); strut(b, (x - .12, 1.1, -.7), (x - .12, -1.2, -2.6), .14, .05, 'planks'); B += [box(x, sg * 1.1, -2.2, .14, .16, 2.0) for sg in (-1, 1)]
    s.put(b, 'legs', 'fixed', 'wood', B)
    for sg in (-1, 1):
        for i in range(2):
            a, e = -X + i * X, -X + (i + 1) * X; b = MB(); y = sg * (W / 2 - .06); [ybox(b, x - .05, x + .05, y - .05, y + .05, -.3, 1.0, 'wood') for x in np.linspace(a + .1, e - .1, 4)]; strut(b, (a + .02, y, .98), (e - .02, y, .98), .1, .07, 'wood'); strut(b, (a + .02, y, .5), (e - .02, y, .52), .1, .04, 'planks'); s.put(b, f'r{"ab"[sg > 0]}{i}', 'panel', 'wood', [box((a + e) / 2, y, .52, X / 2, .05, .5)], hp=60)
    return s
def linnanhalli():
    """The castle's great hall, built into the outer wall: a dark cellar with a door to the shore (south, ground 0), a stair up, and a hall whose doors open to the courtyard behind, 2.5 m higher."""
    s = town('linnanhalli'); W, D, th, L = 19.3, 9.4, 1.5, [.1, 2.62, 6.3]; sh = Shell(s, W, D, th, 2.7); x0, x1, y0, y1 = inner(sh); st = dict(kind='T', style='rough', rev='boulder', orn='granite', sill='granite', frame='brown', inn='whitel'); k = dict(core='boulder', mat='stone', hp=900)
    slit = lambda p: (p, .6, L[0] + 1.25, L[0] + 1.95, dict(kind='1')); sh.storey(0, L[0], L[1], 'boulder', 'boulder', {'s': [slit(-6.4), slit(2.4), slit(6.2)]}, {'s': [(-2.4, 1.5, 2.1)]}, 171, st, **k); out = lambda d, p: 'boulder'
    sh.storey(1, L[1], L[2], out, 'whitel', {'s': [(p, 1.1, L[1] + .95, L[1] + 2.6) for p in (-6.2, -2.1, 2.1, 6.2)], 'n': [(p, 1.15, L[1] + .95, L[1] + 2.7) for p in (-3.6, 1.0, 7.0)]}, {'n': [(-6.4, 1.5, 2.45), (-1.3, 1.5, 2.45)]}, 175, st, **k)
    cdoor(s, 'dw', sh.F['s'], sh.u('s', -2.4), 1.5, 2.1, th, L[0], 'oldcut', double=True, rev='boulder'); [cdoor(s, f'dy{i}', sh.F['n'], sh.u('n', p), 1.5, 2.45, th, L[1], 'brown', double=True, rev='boulder') for i, p in enumerate((-6.4, -1.3))]
    b = MB(); moulding(b, sh, L[1] - .12, [(0, .2, .08)], 'granite', 's'); moulding(b, sh, L[2] - .4, [(0, .18, .1), (.18, .4, .22)], 'granite', 'sn'); quoins(b, sh, L[0], L[2] - .45, 'granite', ('se', 'so', 'ne', 'no'), .5, .05); hoops(s, b, 'band', 'stone')
    simpledeck(s, 'fl', sh, L[0], 'stone', 4, 2, kind='fixed'); sx, sw, n, run = 2.6, 1.3, 13, .28; e = sx + n * run; yc = y1 - sw / 2 - .02; hole = (sx - .15, e, y1 - sw - .06, y1 + .1); simpledeck(s, 'u1', sh, L[1], 'planks', 5, 2, hole=hole, th=.18, ceiling='planks', hp=190); simpledeck(s, 'u2', sh, L[2], 'planks', 5, 2, th=.16, ceiling='planks', hp=170)
    flight(s, 'st', T(sx, yc, L[0]) @ T(rz=-90), sw, L[1] - L[0], n, run, 0, 'granite', 'boulder'); rail(s, 'rl', [(sx - .18, y1), (sx - .18, y1 - sw - .1), (e, y1 - sw - .1)], L[1])
    wall(s, 'cw', T(-4.6, y0, 0, rz=90), y1 - y0, L[0], L[1] - .18, (), [(2.1, 1.4, 2.0)], 'boulder', 'boulder', th=.5, step=2.2, zs=[L[0], L[1] - .18], corner=(0, 0), trim=None, frames=False, make=mpanel, mat='stone', core='boulder', hp=600, seed=5)
    for i, x in enumerate((-1.9, .9, 5.0)): column(s, f'co{i}', x, -.35, L[0], L[1] - .18, .3, 'granite', 'granite', 900)
    b = MB(); [strut(b, (x0 - .1, y, L[1] - .3), (x1 + .1, y, L[1] - .3), .28, .24, 'oldcut') for y in (-.35,)]; s.put(b, 'bm', 'beam', 'wood', [box(0, -.35, L[1] - .3, x1, .14, .12)], hp=500)
    for i, x in enumerate((-4.6, 0, 4.6)): b = MB(); strut(b, (x, y0 - .1, L[2] - .3), (x, y1 + .1, L[2] - .3), .26, .3, 'oldcut'); [strut(b, (x, sg * y1, L[2] - 1.3), (x, sg * (y1 - 1.0), L[2] - .42), .16, .18, 'oldcut') for sg in (-1, 1)]; s.put(b, f'bh{i}', 'beam', 'wood', [box(x, 0, L[2] - .3, .13, y1, .15)], hp=420)
    b = MB(); [ybox(b, -2.4 - .78 + k * .52 + .006, -2.4 - .78 + (k + 1) * .52 - .006, -D / 2 - .02, -D / 2 + th + .02, -.4, L[0] - .004 * (k % 2), 'granite') for k in range(3)]; s.put(b, 'sill', 'fixed', 'stone', [box(-2.4, -D / 2 + th / 2, (L[0] - .4) / 2, .78, th / 2 + .02, (L[0] + .4) / 2)])
    # cellar: barrels, sacks, a heap of old chests
    goods(s, 'c0', [('barrel', -7.4, -2.5, L[0], 1), ('barrel', -7.5, -1.7, L[0], 3), ('box', -7.3, 2.5, L[0], 4), ('box', -6.3, 2.6, L[0], 5), ('sack', -5.4, 2.6, L[0], 6), ('barrel', 7.5, -2.5, L[0], 7), ('barrel', 6.7, -2.6, L[0], 8), ('box', 7.4, 1.2, L[0], 9), ('box', 7.4, 2.2, L[0], 10), ('sack', 1.2, 2.6, L[0], 11), ('sack', .5, 2.7, L[0], 12), ('box', 3.6, -2.6, L[0], 13), ('box', -1.0, 2.6, L[0], 14)])
    # hall: a long table with benches, a tall stove, chests, a rack
    table(s, 'tb', -.6, -.7, L[1], 3.4, 1.0, 0, mat='darkwood'); bench(s, 'b1', -.6, -1.55, L[1], 2.6, 0, 'darkwood'); bench(s, 'b2', -.4, .15, L[1], 2.6, 0, 'darkwood'); trunk(s, 'tr', 7.4, -2.6, L[1], 180, 1.2, 'oldcut'); trunk(s, 'tr2', -7.5, -2.6, L[1], 180, 1.1, 'oldcut'); roundstove(s, 'os', -7.5, .4, L[1], 3.2, .42, 90); goods(s, 'g1', [('box', 4.3, -2.6, L[1], 21), ('box', 4.5, -1.7, L[1], 22), ('barrel', -4.4, -2.6, L[1], 23), ('sack', 7.5, -.6, L[1], 24)])
    bulb(s, -6.2, -.4, L[1] - .62, id='lamp0', shade='brass'); bulb(s, 6.4, .5, L[1] - .62, id='lamp1', shade='brass'); bulb(s, -2.4, .3, L[2] - 1.0, id='lamp2', shade='brass'); bulb(s, 4.4, .0, L[2] - 1.0, id='lamp3', shade='brass')
    zr = fixedroof(s, 'roof', W, D, L[2], 41, .3, 'tiles', 'trimstone', False); stacks(s, 'ch', [(-7.4, .5, L[2] + 2.6, zr + .9, .9, .8)]); base(s, sh, L[0], (('s', -2.4, 1.6),), 'boulder'); rubbles(s, ((-6.2, 0, 3, 6), (1.8, 0, 12, 6)), L[0], ('boulder', 'planks', 'oldcut')); return s
def kojut():
    """Market stalls, each by itself."""
    out = []
    for k in range(3): s = town(f'koju{k + 1}'); stall(s, 'st', 0, 0, 0, 0, (2.4, 2.0, 2.8)[k], k); out.append(s)
    return out
MAKERS = [talo_k, talo_g, corner(talo_g), talo_h, pihamuuri, pihamuuri2, pihaportti, puusilta, linnanhalli, kojut]
if __name__ == '__main__': main('kaupunki', MAKERS)
