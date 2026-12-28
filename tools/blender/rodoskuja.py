"""The Greek harbour town, second part: quay, terrace walls with the lanes on top, stairs, what stands between the houses, boat stores, customs house, coffee house, church, mills and the things in the lanes."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rodos import *
from alamein import letters, STROKES
from village import hull
STROKES.update({'D': [(0, 0, 0, 1), (0, 1, .35, 1), (.35, 1, .6, .78), (.6, .78, .6, .22), (.6, .22, .35, 0), (.35, 0, 0, 0)], 'O': [(.18, 0, .48, 0), (.48, 0, .66, .2), (.66, .2, .66, .8), (.66, .8, .48, 1), (.48, 1, .18, 1), (.18, 1, 0, .8), (0, .8, 0, .2), (0, .2, .18, 0)], 'G': [(.62, .8, .46, 1), (.46, 1, .18, 1), (.18, 1, 0, .8), (0, .8, 0, .2), (0, .2, .18, 0), (.18, 0, .46, 0), (.46, 0, .62, .2), (.62, .2, .62, .46), (.62, .46, .36, .46)], 'C': [(.62, .8, .46, 1), (.46, 1, .18, 1), (.18, 1, 0, .8), (0, .8, 0, .2), (0, .2, .18, 0), (.18, 0, .46, 0), (.46, 0, .62, .2)], 'F': [(0, 0, 0, 1), (0, 1, .6, 1), (0, .52, .48, .52)], 'K': [(0, 0, 0, 1), (0, .42, .6, 1), (.2, .6, .62, 0)], 'P': [(0, 0, 0, 1), (0, 1, .45, 1), (.45, 1, .6, .87), (.6, .87, .6, .62), (.6, .62, .45, .48), (.45, .48, 0, .48)]})
WA, BK = 'dryw', 'blockw'
FR = 8.6  # the front of a house lies this far in front of the wall behind it
def slab(s, id, b, B, hp=None): s.put(b, id, 'fixed' if hp is None else 'wall', 'rock', B, hp=hp)
# ------------------------------------------------------------------ rings round the bay
def ring(name, R, deg, n, low, out, face=WA, top=PV, nose=.25, steps_=False, edge=W_, scale=(.42, .34)):
    """A piece of a terrace: the wall that holds it (at the distance R from the middle of the bay, looking at it) and the lane on top. The origin lies on the edge, the top is at height 0."""
    s = Set(name, ground=False); s.sky = .62; b = MB(); B = []; A = [-rad(deg) / 2 + rad(deg) * i / n for i in range(n + 1)]; p = lambda r, t, z: (r * math.sin(t), r * math.cos(t) - R, z); arc = R * rad(deg); k = [max(1, round(arc * q)) / (arc * q) for q in scale]
    for t0, t1 in zip(A, A[1:]):
        u0, u1 = R * t0 * k[0], R * t1 * k[0]; quad(b, [p(R, t0, low), p(R, t1, low), p(R, t1, -.10), p(R, t0, -.10)], face, None, [(u0, low), (u1, low), (u1, -.1), (u0, -.1)], 1.3); v0, v1 = R * t0 * k[1], R * t1 * k[1]
        q = R - nose; quad(b, [p(q, t0, -.13), p(q, t1, -.13), p(q, t1, .02), p(q, t0, .02)], edge, None, [(u0, 0), (u1, 0), (u1, .15), (u0, .15)], 3); quad(b, [p(R + .02, t0, -.13), p(R + .02, t1, -.13), p(q, t1, -.13), p(q, t0, -.13)], edge, None, [(u0, 0), (u1, 0), (u1, .25), (u0, .25)], 3)
        e = R + .16; quad(b, [p(q, t0, .02), p(q, t1, .02), p(e, t1, .02), p(e, t0, .02)], edge, None, [(u0, 0), (u1, 0), (u1, .4), (u0, .4)], 3); h = R + out - .45; quad(b, [p(e, t0, .02), p(e, t1, .02), p(h, t1, .02), p(h, t0, .02)], top, None, [(v0, e), (v1, e), (v1, h), (v0, h)], 1.5); quad(b, [p(h, t0, .02), p(h, t1, .02), p(R + out, t1, -.09), p(R + out, t0, -.09)], top, None, [(v0, h), (v1, h), (v1, h + .45), (v0, h + .45)], 3)
        m = (t0 + t1) / 2; M = T(*p(R, m, 0), rz=-math.degrees(m)); L = R * (t1 - t0) / 2; g = (R + out) / R; B += [mbox(M, (0, .42, (low - .02) / 2 - .0), (L + .02, .42, -low / 2 - .0)), mbox(M, (0, (out - .45 + 0) / 2, -.16), (L * g, (out - .45) / 2, .18)), mbox(M, (0, -nose / 2, -.055), (L, nose / 2, .075))]
    if steps_:  # stairs along the wall down into the water
        h = -low - .75; m = 13; run = .30; w = 1.5; x0 = -m * run / 2; y = -w / 2 + .3 - .12
        for i in range(m):
            z = -h / m * (i + 1) + .02; a, e = x0 + i * run, x0 + (i + 1) * run; quad(b, [(a, y - w / 2, z), (e, y - w / 2, z), (e, y + w / 2, z), (a, y + w / 2, z)], BK, cell=1.2); quad(b, [(e, y - w / 2, z - h / m), (e, y + w / 2, z - h / m), (e, y + w / 2, z), (e, y - w / 2, z)], BK, cell=1.2); quad(b, [(a, y - w / 2, low), (e, y - w / 2, low), (e, y - w / 2, z), (a, y - w / 2, z)], BK, cell=1.2); B.append(box((a + e) / 2, y, (z + low) / 2, run / 2 + .01, w / 2, (z - low) / 2))
        a = x0 - 1.3; z = .02; quad(b, [(a, y - w / 2, z), (x0, y - w / 2, z), (x0, y + w / 2, z), (a, y + w / 2, z)], BK, cell=1.2); quad(b, [(a, y - w / 2, low), (x0, y - w / 2, low), (x0, y - w / 2, z), (a, y - w / 2, z)], BK, cell=1.2); quad(b, [(a, y + w / 2, low), (a, y - w / 2, low), (a, y - w / 2, z), (a, y + w / 2, z)], BK, cell=1.2); quad(b, [(x0, y - w / 2, z - h / m), (x0, y + w / 2, z - h / m), (x0, y + w / 2, z), (x0, y - w / 2, z)], BK, cell=1.2); B.append(box((a + x0) / 2, y, (z + low) / 2, .65, w / 2, (z - low) / 2))
    slab(s, 'a', b, B); return s
def ranta_a(): return ring('ranta_a', 46, 15, 4, -3.4, 3.0, BK, PV, .3, scale=(.33, .34))
def ranta_p(): return ring('ranta_p', 46, 15, 4, -3.4, 3.0, BK, PV, .3, True, scale=(.33, .34))
def kaari_1(): return ring('kaari_1', 66, 10, 4, -3.3, 3.0)
def kaari_2(): return ring('kaari_2', 78.6, 9, 4, -3.3, 3.0)
def kaari_3(): return ring('kaari_3', 91.2, 7.5, 4, -3.3, 3.0)
def kaari_4(): return ring('kaari_4', 103.8, 7.5, 4, -3.3, 3.0)
def suora(name, L, low, steps_=False, two=False, W=4.4):
    """Straight quay; two: a mole with water on both sides, with a low wall towards the open sea."""
    s = Set(name, ground=False); s.sky = .62; b = MB(); B = []; n = round(L / 2); X = [-L / 2 + L * i / n for i in range(n + 1)]
    for a, e in zip(X, X[1:]):
        for sg in ((1, -1) if two else (1,)):
            M = I4 if sg > 0 else T(0, W, 0, rz=180); p, q = (a, e) if sg > 0 else (-e, -a); quad(b, [(p, 0, low), (q, 0, low), (q, 0, -.1), (p, 0, -.1)], BK, M, cell=1.3); quad(b, [(p, -.3, -.13), (q, -.3, -.13), (q, -.3, .02), (p, -.3, .02)], W_, M, cell=3); quad(b, [(p, .02, -.13), (q, .02, -.13), (q, -.3, -.13), (p, -.3, -.13)], W_, M, cell=3); quad(b, [(p, -.3, .02), (q, -.3, .02), (q, .16, .02), (p, .16, .02)], W_, M, cell=3)
        h = W - .16 if two else 2.55; quad(b, [(a, .16, .02), (e, .16, .02), (e, h, .02), (a, h, .02)], PV, cell=1.5); two or quad(b, [(a, h, .02), (e, h, .02), (e, 3.0, -.09), (a, 3.0, -.09)], PV, cell=3)
    for sg in (-1, 1): f = [(sg * L / 2, 0, low), (sg * L / 2, W if two else 3, low), (sg * L / 2, W if two else 3, -.02 if two else -.1), (sg * L / 2, 0, -.02 if two else 0)]; quad(b, f if sg > 0 else f[::-1], BK, cell=1.4)
    y1 = W if two else 2.55; B += [box(0, y1 / 2, low / 2 + .01, L / 2, y1 / 2, -low / 2 + .01), box(0, (y1 - (0 if two else .3)) / 2 if two else (y1 - .3) / 2, -.055, L / 2, (y1 + (.6 if two else .3)) / 2, .075)]; slab(s, 'a', b, B)
    if two: para(s, 'w', T(0, W - .35), -L / 2, L / 2, .02, 1.0, .5, W_, 2.0, hp=160)
    return s
def ranta_s(): return suora('ranta_s', 6.0, -3.4)
def aallonmurtaja(): return suora('aallonmurtaja', 6.0, -4.6, two=True)
def karki():
    """Round head of the mole with the harbour light."""
    s = Set('karki', ground=False); s.sky = .66; b = MB(); b.lathe([(3.4, -4.6), (3.3, -.13), (3.55, -.13), (3.55, .02), (0, .02)], BK, 20); B = [mbox(T(rz=a), (0, 0, -2.29), (3.3 * math.cos(rad(22.5)), 3.3 * math.sin(rad(22.5)), 2.31)) for a in (0, 45, 90, 135)]; slab(s, 'a', b, B)
    b = MB(); b.lathe([(1.25, 0), (1.2, .5), (1.02, .62), (.80, 4.2), (1.15, 4.35), (1.15, 4.5), (0, 4.5)], W_, 14); [b.lathe([(r0 + .012, z0), (r1 + .012, z1)], 'gred', 14) for r0, r1, z0, z1 in ((.957, .91, 1.62, 2.4),)]; s.put(b, 'tor', 'wall', 'brick', [box(0, 0, 2.25, .9, .9, 2.25)], hp=400)
    b = MB(); [b.box((math.cos(a) * 1.08, math.sin(a) * 1.08, 4.95), (.03, .03, .9), 'iron', ch=0) for a in np.linspace(0, 6.2832, 9)[:-1]]; [b.tube([(math.cos(a) * 1.08, math.sin(a) * 1.08, z) for a in np.linspace(0, 6.2832, 13)], .02, 'iron', 5, False) for z in (5.0, 5.4)]; b.lathe([(.42, 4.5), (.42, 4.75)], 'gred', 8); b.lathe([(.36, 4.75), (.36, 5.5)], 'lantern', 8); b.lathe([(.56, 5.48), (.5, 5.6), (.16, 6.0), (.08, 6.05), (.09, 6.2), (0, 6.26)], 'gred', 10); s.put(b, 'val', 'panel', 'glass', [box(0, 0, 5.3, .45, .45, .8)], hp=20); s.mark('lamp', 0, 0, 5.1); return s
def porras(name, R, g, W=8.4, n=17, run=.40, wide=0):
    """Stairs between two houses of a row, wider at the top than at the bottom; every step has a white painted edge. The origin lies on the edge of the lane above."""
    s = Set(name, ground=False); s.sky = .6; rf = R - FR; half = math.atan(W / 2 / rf) + g / 2 / math.hypot(rf, W / 2); t = math.tan(half); hw = (lambda y: g / 2 + (y + FR) * t + .13) if not wide else (lambda y: wide / 2); h = STEP / n; y0 = -.30 - n * run; b = MB(); B = []
    for i in range(n):
        a, e, z = y0 + i * run, y0 + (i + 1) * run, .02 - STEP + (i + 1) * h; w0, w1 = hw(a), hw(e); c = a + .07; wc = hw(c); quad(b, [(-w0, a, z), (w0, a, z), (wc, c, z), (-wc, c, z)], W_, cell=3); quad(b, [(-wc, c, z), (wc, c, z), (w1, e, z), (-w1, e, z)], PV, cell=1.4); quad(b, [(-w0, a, z - h), (w0, a, z - h), (w0, a, z), (-w0, a, z)], W_, cell=1.4)
        for sg in (-1, 1): f = [(sg * w0, a, -STEP - .5), (sg * w1, e, -STEP - .5), (sg * w1, e, z), (sg * w0, a, z)]; quad(b, f if sg > 0 else f[::-1], W_, cell=1.6)
        B.append(box(0, (a + e) / 2, (z - STEP - .5) / 2, (w0 + w1) / 2, run / 2 + .01, (z + STEP + .5) / 2))
    slab(s, 'a', b, B)
    if wide: [para(s, f'c{i}', M, 0, 7.1, 0, 1, .34, W_, 2.4, 0, 160, lambda u, k=k: (-STEP + 1.0 + (u - .0) / 7.1 * STEP) if k > 0 else (-STEP + 1.0 + (7.1 - u) / 7.1 * STEP)) for i, (M, k) in enumerate(((T(-wide / 2 - .1, y0 - .1, 0, rz=90), 1), (T(wide / 2 + .1, y0 + 7.0, 0, rz=-90), -1)))] if False else None
    return s
def portaat_1(): return porras('portaat_1', 66, 2.7)
def portaat_2(): return porras('portaat_2', 78.6, 2.7)
def portaat_3(): return porras('portaat_3', 91.2, 2.7)
def portaat_4(): return porras('portaat_4', 103.8, 2.7)
def poski(name, up):
    """Whitewashed cheek beside open stairs: follows them up."""
    s = Set(name, ground=False); L = 7.3; y0 = -7.35; f = (lambda u: .55 + max(0, min(1, (u - .4) / 6.8)) * STEP); b = MB(); n = 6; R = []
    for k in range(n + 1): u = L * k / n; z = -STEP + f(u); q = .17; R.append([(-q, y0 + u, -STEP - .5), (-q, y0 + u, z - .08), (-q * .6, y0 + u, z), (q * .6, y0 + u, z), (q, y0 + u, z - .08), (q, y0 + u, -STEP - .5)])
    b.loft(R, W_, True, True); s.put(b, 'a', 'wall', 'brick', [box(0, y0 + L * (k + .5) / 6, (-STEP - .5 - STEP + f(L * (k + .5) / 6)) / 2, .17, L / 12, (f(L * (k + .5) / 6) + .5) / 2) for k in range(6)], hp=260); return s
def poski_(): return poski('poski', 1)
def kiila(name, R, g=.5, W=8.4, H=2.72, seed=0):
    """Fills the narrow gap between two houses that stand side by side."""
    s = Set(name, ground=False); s.sky = .62; rf = R - FR; t = math.tan(math.atan(W / 2 / rf) + g / 2 / math.hypot(rf, W / 2)); hw = lambda y: g / 2 + (y + FR) * t + .12; b = MB(); a, e = -8.25, -.45; lo = -STEP - .5; w0, w1 = hw(a), hw(e)
    quad(b, [(-w0, a, lo), (w0, a, lo), (w0, a, H), (-w0, a, H)], W_, cell=1.0); quad(b, [(w1, e, -.3), (-w1, e, -.3), (-w1, e, H), (w1, e, H)], W_, cell=.9); quad(b, [(-w0, a, H), (w0, a, H), (w1, e, H), (-w1, e, H)], RF, cell=1.0)
    for y, w, sg in ((a, w0, 1), (e, w1, -1)): b.box((0, y + sg * .08, H + .16), (2 * w, .22, .36), W_, ch=.03, grain=0)
    # behind: a closed blue hatch and a gutter
    M = T(0, e, 0, rz=180); bandw(b, M, 0, .62, .9, 1.75, 0, .08); leafw(b, M @ T(0, -.02, .9), .6, .84, 'plank', BL, .03)
    B = [box(0, a + (e - a) * (k + .5) / 3, (H + lo) / 2, hw(a + (e - a) * (k + .5) / 3), (e - a) / 6, (H - lo) / 2) for k in range(3)] + [box(0, y + sg * .08, H + .16, w, .11, .18) for y, w, sg in ((a, w0, 1), (e, w1, -1))]; slab(s, 'a', b, B); return s
def kiila_1(): return kiila('kiila_1', 66)
def kiila_2(): return kiila('kiila_2', 78.6)
def kiila_3(): return kiila('kiila_3', 91.2)
def kiila_4(): return kiila('kiila_4', 103.8)
def kaide_(name, L):
    """Low white wall along the edge of a lane."""
    s = Set(name, ground=False); para(s, 'w', I4, -L / 2, L / 2, 0, .92, .32, W_, L, hp=90); return s
def reuna_a(): return kaide_('reuna_a', 2.4)
def reuna_b(): return kaide_('reuna_b', 1.2)
# ------------------------------------------------------------------ houses one cannot enter
def umpi(name, W, D, Z, seed, wins, door, back, mat=BL, tiled=False, step2=False):
    """A locked house: thick walls, closed shutters and doors."""
    s = town(name); q = random.Random(seed); M4 = {'s': (T(-W / 2, -D / 2), W), 'n': (T(W / 2, D / 2, 0, rz=180), W), 'e': (T(W / 2, -D / 2, 0, rz=90), D), 'o': (T(-W / 2, D / 2, 0, rz=-90), D)}; F = .12
    for d, (M, L) in M4.items():
        b = MB(); n = 2 if L > 6 else 1; [quad(b, [(L * i / n, 0, -1.2), (L * (i + 1) / n, 0, -1.2), (L * (i + 1) / n, 0, Z), (L * i / n, 0, Z)], W_, M, cell=1.05) for i in range(n)]
        for x, w, z0, z1 in wins.get(d, ()): bandw(b, M, x, w, z0, z1, 0, .10); [leafw(b, M @ T(x + sg * w / 4, -.03, z0 + .01), w / 2 - .01, z1 - z0 - .02, 'lou', mat, .035) for sg in (-1, 1)]
        for x, w, z, h in ([door] if d == 's' else [back] if d == 'n' else []): bandw(b, M, x, w, z, z + h, 0, .13, sill=False); [leafw(b, M @ T(x + sg * w / 4, -.03, z + .02), w / 2 - .01, h - .04, 'panel', mat, .04) for sg in (-1, 1)]; b.box((x, -.18, z - .06), (w + .5, .4, .14), 'marmor', ch=.015, grain=0, M=M)
        s.put(b, f'{d}0', 'wall', 'thick', [mbox(M, (L / 2, .25, (Z - 1.2) / 2), (L / 2, .25, (Z + 1.2) / 2))])
    if tiled: P = 22; tile = T(rz=90); 
    b = MB(); quad(b, [(-W / 2, -D / 2, Z), (W / 2, -D / 2, Z), (W / 2, D / 2, Z), (-W / 2, D / 2, Z)], RF, cell=1.4); s.put(b, 'base', 'fixed', 'brick', [box(0, 0, Z / 2 - .6, W / 2 - .02, D / 2 - .02, Z / 2 + .6 - .01)])
    if not tiled: [para(s, 'p' + d, M @ T(0, .15), 0 if d in 'sn' else .3, L if d in 'sn' else L - .3, Z, .6, .3, W_, 9, hp=140) for d, (M, L) in M4.items()]; chimneyw(s, 'ch', W / 2 - .9, D / 2 - .8, Z, .9)
    else: cornice(s, 'co', W, D, Z - .02, W_, .16, .16)
    return s
def talo_ga(): return umpi('talo_ga', 8.4, 8.4, 5.8, 1, {'s': [(1.6, .85, 1.1, 2.1), (1.9, .85, 3.9, 5.0), (6.4, .85, 3.9, 5.0)], 'e': [(4, .8, 3.9, 4.9)], 'o': [(5, .8, 3.9, 4.9)], 'n': [(2.0, .8, 3.9, 4.9)]}, (4.9, 1.2, .12, 2.2), (5.6, 1.1, 3.02, 2.1))
def talo_gb(): return umpi('talo_gb', 7.4, 8.4, 5.2, 2, {'s': [(5.6, .8, 1.1, 2.0), (2.0, .8, 3.8, 4.7), (4.4, .8, 3.8, 4.7)], 'e': [(3, .7, 3.8, 4.6)], 'o': [(5, .7, 1.2, 2.0)], 'n': [(5.4, .7, 3.9, 4.7)]}, (2.6, 1.15, .12, 2.15), (2.4, 1.1, 3.02, 2.0), 'gbrown')
def tupa_r():
    """Small house of a miller or a shepherd: one room, doors on two sides, stairs outside up to the flat roof."""
    s = town('tupa_r'); W, D, th, F, Z = 6.4, 5.2, .46, .12, 3.05; o = Shell(s, W, D, th, 2.1); x0, x1, y0, y1 = inner(o); g = (F + 1.0, F + 1.85)
    opens(s, o, 0, F, Z, W_, IN, {'s': [(1.6, .8, *g)], 'e': [(.2, .75, *g)], 'n': [(-1.7, .7, *g, {'grille': True})]}, {'s': [(-.9, 1.15, 2.15)], 'n': [(1.0, 1.05, 2.1)]}, 7, dkw={'pic': 'plank'}); simpledeck(s, 'fl', o, F, PV, 2, 2, kind='fixed'); ground(s, W, D, F); roofdeck(s, 'r', x0 - .1, x1 + .1, y0 - .1, y1 + .1, Z, 3, 2)
    paras(s, o, Z, .5, .28, {'o': [(-1.3, .1)]}); massive(s, 'st', -W / 2 - .62, 2.45 - .0 - 0, 1.24, Z, 14, .27, 1.3, sg=-1, mat=W_, tread=PV) ; chimneyw(s, 'ch', x1 - .3, y1 - .3, Z, .9)
    divan(s, 'dv', x1 - .72, x1 - .02, y0 + .1, .9 - .8, F, 4); table(s, 'ta', .9, -.6, F, 1.2, .75, 0, mat='gbrown'); [chair(s, f'c{i}', *p, F, r, mat='gbrown') for i, (p, r) in enumerate((((.7, -1.35), 176), ((1.1, .15), 5)))]; shelf(s, 'sh', T(x0, 0, 0, rz=90), -.6, F + 1.6, 1.1, 4, 6); jars(s, 'ja', [(x0 + .4, y1 - .4, .3, .85, 'terrap'), (x0 + 1.0, y1 - .36, .24, .62, 'quarry')], F); bedw(s, 'be', x0 + .55, -.9, F, 0); lyhty(s, .5, .2, F + 2.0, Z - .3); tins(s, 'ti', [(-.1, -2.85), (.25, -2.82)]); s.mark('door', -.9, -D / 2 - 1.2, 0); return s
# ------------------------------------------------------------------ boat stores under a long house
def holvit():
    """Three vaulted boat stores side by side, joined by low doors, with a dwelling and a terrace on top."""
    s = town('holvit'); W, D, th = 17.4, 8.4, .46; F, U, Z = F0, U0, 5.95; o = Shell(s, W, D, th, 2.2); x0, x1, y0, y1 = inner(o); X = (-5.75, 0, 5.75); aw = 3.9; oc = lambda d, x: 'ffrose' if d == 's' else W_
    o.storey(0, F, U, W_, IN, {'n': []}, {'s': [(x, aw, 2.55) for x in X]}, 3, core=CO, make=mpanel); [archtop(s, f'a{i}', o.F['s'], o.u('s', x), aw - .02, F + 2.55, 1.3, th, W_, IN) for i, x in enumerate(X)]
    for i, xw in enumerate((-2.875, 2.875)): iwl(s, f'i{i}', T(xw, y0, 0, rz=90), y1 - y0, F, U - .16, [(5.6 if i else 4.9, 1.3, 2.05)], IN, IN, .42, 5 + i, 2.3)
    E = [x0, -2.875 - .21, -2.875 + .21, 2.875 - .21, 2.875 + .21, x1]
    for i in range(3): barrel(s, f'v{i}', E[2 * i], E[2 * i + 1], y0, y1, F + 1.42, 1.36, .10, 2, IN, IN)
    simpledeck(s, 'fl', o, F, 'blockw', 3, 2, kind='fixed'); ground(s, W, D, F); uw = 10.6; ux = -W / 2 + uw / 2; deck(s, 'u', x0 - .1, x1 + .1, y0 - .1, y1 + .1, U, lambda x, y: 'floor' if x < -W / 2 + uw else RF, 6, 3, 'beam', None, IN, 170, .16)
    u = Shell(s, uw, D, .42, 2.1); g = (U + .85, U + 2.1)
    with s.at(T(ux, 0, 0), 'u'):
        opens(s, u, 1, U, Z, oc, 'rosein', {'s': [(-3.7, .9, *g), (-1.2, .9, *g), (3.9, .9, *g)], 'o': [(-1.4, .85, *g)], 'n': [(3.6, .8, *g)]}, {'s': [(1.35, 1.15, 2.25, {'light': .3, 'pic': 'sash'})], 'n': [(-2.6, 1.1, 2.15)], 'e': [(1.2, 1.1, 2.15)]}, 21); ix0, ix1, iy0, iy1 = inner(u); roofdeck(s, 'r', ix0 - .1, ix1 + .1, iy0 - .1, iy1 + .1, Z, 4, 3); paras(s, u, Z, .6); chimneyw(s, 'ch', ix0 + .5, iy1 - .6, Z, 1.0); cornice(s, 'co', uw, D, U - .02, W_, .07, .14, 's')
        iwl(s, 'j', T(.2, iy0, 0, rz=90), iy1 - iy0, U, Z - .16, [(4.6, 1.15, 2.15)], 'rosein', 'rosein', .22, 8, 2.3); bedw(s, 'be', -3.9, 2.3, U, 0); rug(s, 'rg', -2.4, -.8, U, 1.5, 2.9, 90, 'kilim2'); chest(s, 'cs', -4.55, -.2, U, 90); table(s, 'ta', 2.6, .4, U, 1.6, .85, 0, mat='gbrown'); [chair(s, f'c{i}', *p, U, r, mat='gblue') for i, (p, r) in enumerate((((2.2, -.4), 178), ((3.0, 1.2), 3), ((1.4, .5), 92)))]; lyhty(s, 2.6, .4, U + 2.05, Z - .3); lyhty(s, -2.4, .6, U + 2.05, Z - .3, 'lamp2'); shelf(s, 'sh', T(4.88, 0, 0, rz=-90), 2.4, U + 1.6, 1.2, 4, 2)
    tx = -W / 2 + uw; para(s, 'ps', o.F['s'], uw, W, U, .85, .3); para(s, 'pe', o.F['e'], 0, o.L['e'], U, .85, .3); para(s, 'pn', o.F['n'], 0, 2.6, U, .85, .3); para(s, 'pm', o.F['n'], 4.2, W - uw, U, .85, .3); pergola_(s, 'pg', tx + .9, W / 2 - .5, -D / 2 + .5, .4, U, 2.35); table(s, 'tt', 5.4, -2.0, U, 1.4, .8, 12, mat='gblue'); [chair(s, f'tc{i}', *p, U, r, mat='gblue') for i, (p, r) in enumerate((((5.0, -2.9), 170), ((5.9, -1.2), 14), ((4.3, -1.7), 96)))]; tins(s, 'tt2', [(3.0, -3.75), (7.9, 3.4), (8.0, 2.9)], U)
    # in the stores: a boat on rollers, nets, barrels, oars
    b = MB(); M = T(-5.75, .9, F + .16, rz=90); hull(b, 4.4, 1.55, .66, 'boatblue', 'gwhitew', M); [b.box((x, 0, .42), (.22, 1.2, .035), 'gwhitew', M=M, grain=1) for x in (-1.0, .1, 1.1)]; [b.tube([(-6.6, y, F + .08), (-4.9, y, F + .08)], .08, 'oldcut', 8) for y in (-.6, .9, 2.3)]; s.put(b, 'bo', 'panel', 'wood', [box(-5.75, .9, F + .42, .72, 2.1, .4)], hp=60, inner=True)
    nets(s, 'ne', 1.2, 2.9, F, 1.6, 1.1, 4); nets(s, 'nf', -1.5, 1.4, F, 1.2, .9, 3, 5); barrels(s, 'ba', [(8.0, 3.2), (8.0, 2.5), (7.35, 3.25)], F); barrels(s, 'bb', [(-2.2, 3.3), (-1.55, 3.35)], F); jars(s, 'ja', [(3.5, 3.4, .32, .9, 'terrap'), (4.15, 3.45, .3, .85, 'terrap'), (4.8, 3.4, .28, .8, 'terrap'), (3.5, 2.75, .26, .7, 'quarry')], F); lyhty(s, 0, .3, F + 1.95, F + 2.7, 'lamp3'); lyhty(s, 5.75, .2, F + 1.95, F + 2.7, 'lamp4'); lyhty(s, -5.75, -.9, F + 1.95, F + 2.7, 'lamp5')
    b = MB(); [(b.tube([(x, y1 - .06, F + .05), (x + .15, y1 - .10, F + 2.3)], .024, 'gwhitew', 6), b.box((x + .16, y1 - .10, F + 2.35), (.14, .03, .55), 'gwhitew', ch=.01)) for x in (.0, .25, .5)]; s.put(b, 'oa', 'panel', 'wood', [box(.3, y1 - .1, F + 1.2, .4, .06, 1.2)], hp=9, inner=True, ghost=True); s.mark('door', 0, -D / 2 - 1.4, 0); return s
# ------------------------------------------------------------------ houses with a name
def board(s, id, M, x, z, w, h, text, th=.34, mat=BL, ink='gwhitew'): b = MB(); b.box((x, -.045, z), (w, .05, h), mat, ch=0, grain=0, M=M); [b.box((x, -.08, z + sg * (h / 2 - .025)), (w, .03, .05), ink, ch=0, M=M) for sg in (-1, 1)]; [b.box((x + sg * (w / 2 - .025), -.08, z), (.05, .03, h), ink, ch=0, M=M) for sg in (-1, 1)]; letters(b, text, M @ T(x, -.072, z), th, ink); s.put(b, id, 'window', 'wood', [mbox(M, (x, -.05, z), (w / 2, .05, h / 2))], ghost=True, hp=16)
def column_(b, x, y, z0, z1, r=.2, mat='marmor'): ybox(b, x - r * 1.4, x + r * 1.4, y - r * 1.4, y + r * 1.4, z0, z0 + .14, mat, ch=.01); b.lathe([(r * 1.2, z0 + .14), (r * 1.22, z0 + .2), (r, z0 + .28), (r * .88, z1 - .34), (r * .92, z1 - .3), (r * 1.25, z1 - .14)], mat, 14, M=T(x, y)); ybox(b, x - r * 1.45, x + r * 1.45, y - r * 1.45, y + r * 1.45, z1 - .14, z1, mat, ch=.01)
def arcade(s, id, M, X, z0, zc, z1, th, out, inn, r=.2, half=(1, 1)):
    """Round arches on columns. X: places of the columns along the frame M (y = 0 the middle of the wall); between them the arches spring at zc; the wall above goes up to z1."""
    for i, (a, e) in enumerate(zip(X, X[1:])):
        b = MB(); w = e - a; W = w / 2 - .06; n = 12; c = (a + e) / 2; R_ = min(W, z1 - zc - .22); P = [(c - W * math.cos(math.pi * k / n), zc + R_ * math.sin(math.pi * k / n)) for k in range(n + 1)]; P = [(a, zc), *P, (e, zc)]; h = th / 2
        for y, m, fl in ((-h, out, False), (h, inn, True)):
            for (p, zp), (q, zq) in zip(P, P[1:]): f = [(p, y, zp), (q, y, zq), (q, y, z1), (p, y, z1)]; quad(b, f[::-1] if fl else f, m, M, cell=1.2)
        b.add([(p, y, z) for p, z in P for y in (-h, h)], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(P) - 1)], [[(0, k * .2), (th, k * .2), (th, k * .2 + .2), (0, k * .2 + .2)] for k in range(len(P) - 1)], W_, True, M)
        [quad(b, [(p, -h - .02, zp), (q, -h - .02, zq), (c + (q - c) * 1.09, -h - .02, zc + (zq - zc) * 1.09), (c + (p - c) * 1.09, -h - .02, zc + (zp - zc) * 1.09)], W_, M, cell=3) for (p, zp), (q, zq) in zip(P[1:-1], P[2:-1])] if out != W_ else None
        for x, fl in ((a, True), (e, False)): f = [(x, -h, zc), (x, h, zc), (x, h, z1), (x, -h, z1)]; quad(b, f[::-1] if fl else f, CO, M, cell=9)
        s.put(b, f'{id}{i}', 'wall', 'brick', [mbox(M, (c, 0, (zc + R_ * .75 + z1) / 2), (w / 2, h, (z1 - zc - R_ * .75) / 2)), *[mbox(M, (c + sg * w * .43, 0, (zc + z1) / 2), (w * .07, h, (z1 - zc) / 2)) for sg in (-1, 1)]], hp=150)
    for i, x in enumerate(X): b = MB(); p = M @ V((x, 0, 0)); column_(b, p.x, p.y, z0, zc, r); s.put(b, f'{id}c{i}', 'wall', 'stone', [box(p.x, p.y, (z0 + zc) / 2, r, r, (zc - z0) / 2)], hp=420)
def tulli_r():
    """Customs house on the quay: an arcade of four arches, a big hall behind it, offices above, a hipped tile roof."""
    s = town('tulli_r'); W, D, th = 13.2, 8.4, .46; F, U, Z = F0, U0 + .0, 6.35; o = Shell(s, W, D, th, 2.2); x0, x1, y0, y1 = inner(o); col = 'ffront'; ya = -D / 2 + 2.3; yw = ya - (-D / 2); g, gu = (F + .9, F + 2.2), (U + .8, U + 2.3); wk = {'mat': 'ggreen', 'bt': .13}; dk = {'mat': 'ggreen', 'bt': .15}; oc = lambda d, x: col
    # ground floor: the front wall of the hall stands back behind the arcade
    h = Shell(s, W, D - yw, th, 2.2); hy = yw / 2
    with s.at(T(0, hy, 0), 'h'): opens(s, h, 0, F, U, oc, IN, {'s': [(-4.6, .95, *g), (4.6, .95, *g)], 'e': [(.6, .85, *g)], 'n': []}, {'s': [(-1.9, 1.4, 2.45), (1.9, 1.4, 2.45)], 'o': [(-.4, 1.15, 2.25)]}, 5, wkw=wk, dkw=dk)
    arcade(s, 'ar', T(0, -D / 2 + .22), [-W / 2 + .3 + (W - .6) * i / 4 for i in range(5)], F, F + 1.55, U, .40, col, W_, .19)
    for i, (xx, r) in enumerate(((-W / 2 + .2, -90), (W / 2 - .2, 90))): b = MB(); M = T(xx, -D / 2 + .42, 0); ybox(b, -.2, .2, 0, yw - .4, U - .55, U - .0, col, M, ch=0); s.put(b, f'ae{i}', 'wall', 'brick', [mbox(M, (0, (yw - .4) / 2, U - .28), (.2, (yw - .4) / 2, .28))], hp=150)
    b = MB(); bx = [foot(b, -W / 2 - .04, W / 2 + .04, -D / 2 - .1, D / 2 + .04, F, 'marmor', out=.05, deep=1.4, ledge=.05)]; s.put(b, 'base', 'fixed', 'rock', bx); deck(s, 'fl', x0, x1, -D / 2 + .02, y1, F, lambda x, y: PV if y < ya else 'mosaicw', 3, 3, 'fixed', None)
    opens(s, o, 1, U, Z, oc, 'rosein', {'s': [(x, .95, *gu, {'head': .24}) for x in (-4.7, -1.6, 1.6, 4.7)], 'e': [(-1.6, .85, *gu), (1.8, .85, *gu)], 'o': [(-1.6, .85, *gu)], 'n': [(-4.4, .85, *gu), (4.4, .85, *gu)]}, {'n': [(1.4, 1.2, 2.3)]}, 17, wkw=wk, dkw=dk); sx = x1 - 1.2; inwell(s, 'st', sx, x1, -.35, 3.15, F, U, 13, 1); hole = (sx - .05, x1 + .05, .25, 3.2); deck(s, 'u', x0 - .1, x1 + .1, -D / 2 + .3, y1 + .1, U, 'floor', 5, 4, 'beam', hole, IN, 150, .16); handrail(s, 'hr', [(sx - .08, 3.05), (sx - .08, .2), (x1 - .05, .2)], U, 'ggreen'); roofdeck(s, 'c', x0 - .1, x1 + .1, y0 - .1, y1 + .1, Z, 4, 3, None, 'planks', False, 'whitel'); iwl(s, 'j', T(1.1 - 1.6, y0, 0, rz=90), y1 - y0, U, Z - .16, [(4.4, 1.15, 2.2)], 'rosein', 'rosein', .22, 6, 2.2)
    b = MB(); ybox(b, -W / 2 - .02, W / 2 + .02, -D / 2 - .06, -D / 2 + .02, U - .02, U + .14, W_, ch=.012); [ybox(b, sg * W / 2 - (.36 if sg > 0 else .05), sg * W / 2 + (.05 if sg > 0 else .36), -D / 2 - .05, -D / 2 + .02, U + .1, Z, W_, ch=.012) for sg in (-1, 1)]; s.put(b, 'pi', 'window', 'brick', [box(0, -D / 2 - .03, U + .06, W / 2, .04, .08)], ghost=True, hp=300); cornice(s, 'co', W, D, Z - .02, W_, .18, .18)
    # hipped roof
    P = 22; t = math.tan(rad(P)); ov = .42; A, C = W / 2 + ov, D / 2 + ov; zt = Z + .06; hz = C * t; rx = A - C
    for i, f in enumerate(([(-A, -C, 0), (A, -C, 0), (rx, 0, hz), (-rx, 0, hz)], [(A, C, 0), (-A, C, 0), (-rx, 0, hz), (rx, 0, hz)], [(A, -C, 0), (A, C, 0), (rx, 0, hz)], [(-A, C, 0), (-A, -C, 0), (-rx, 0, hz)])):
        b = MB(); f = [(x, y, z + zt) for x, y, z in f]; k = 1 / math.cos(rad(P)); uv = (lambda p: (p[0] * (1 if i == 0 else -1), (C + (p[1] if i == 0 else -p[1])) * k)) if i < 2 else (lambda p: (p[1] * (1 if i == 2 else -1), (A + (-p[0] if i == 2 else p[0])) * k)); b.add(f, [tuple(range(len(f)))], [[uv(p) for p in f]], 'terra', False); L = 2 * (A if i < 2 else C); M = [T(-A, -C, zt), T(A, C, zt, rz=180), T(A, -C, zt, rz=90), T(-A, C, zt, rz=-90)][i]; n = round(L / .34); [b.lathe([(.085, 0), (.085, .16)], 'terra', 6, M @ T(L * (q + .5) / n, .0, .02, rx=-90), arc=(0, .5)) for q in range(n)]; ybox(b, 0, L, -.02, .10, -.14, .0, W_, M, ch=0)
        c = [sum(p[a] for p in f) / len(f) for a in range(3)]; B = []
        for q in range(4): r0, r1 = q / 4, (q + 1) / 4; m = (r0 + r1) / 2; hw = (A - C * m) if i < 2 else C * (1 - m); y = C * m; B.append(mbox(M, (L / 2, y, y * t - .05), (hw, C / 8 + .02, .12)))
        s.put(b, f't{i}', 'roof', 'tiles' if False else 'wood', B, hp=140)
    b = MB(); H = zt + hz; b.tube([(-rx - .1, 0, H), (rx + .1, 0, H)], .11, 'terra', 8); [b.tube([(sx_ * rx, 0, H), (sx_ * A, sy * C, zt + .03)], .10, 'terra', 8) for sx_ in (-1, 1) for sy in (-1, 1)]; s.put(b, 'rd', 'roof', 'wood', [box(0, 0, H, rx, .12, .1)], hp=120, ghost=True)
    board(s, 'bo', o.F['s'] @ T(W / 2, -th / 2 - .01), 0, U + .42, 3.1, .46, 'DOGANA', .32, 'ggreen')
    # hall: counter, scales, crates
    counter(s, 'ct', T(-2.2, 1.6, F), 3.4, 1.05, .6, 'gbrown', 'marmor'); [case_(s, f'k{i}', *p) for i, p in enumerate(((3.3, 3.3, F, .9, .7, .62, 8), (3.2, 3.2, F + .62, .75, .6, .5, -10), (2.2, 3.4, F, .8, .65, .7, 0), (-5.6, .1, F, .9, .9, .8, 4), (-5.5, 1.2, F, .8, .7, .6, -6), (-5.6, .15, F + .8, .7, .7, .5, 12)))]; barrels(s, 'ba', [(5.7, -.9), (5.65, -1.55)], F); jars(s, 'ja', [(-5.8, 3.3, .32, .9, 'terrap'), (-5.1, 3.4, .3, .85, 'terrap')], F); lyhty(s, 0, 1.0, F + 2.0, U - .3); lyhty(s, 0, -3.0, F + 2.0, U - .2, 'lamp2')
    table(s, 'tb', -3.4, -1.2, U, 1.6, .85, 0, mat='darkwood'); [chair(s, f'c{i}', *p, U, r, mat='darkwood') for i, (p, r) in enumerate((((-3.4, -.4), 0), ((-3.0, -2.1), 178), ((2.6, -.6), 60)))]; shelves(s, 'sv', T(-3.2, y1, U), 2.4, 2.0, .34, 5, 'purkit', 'darkwood') if False else chest(s, 'cv', -5.2, y1 - .5, U); rug(s, 'rg', -3.4, -1.3, U, 1.8, 3.2, 90, 'kilim'); bedw(s, 'be', 3.0, -2.7, U, 90); lyhty(s, -3.4, -1.2, U + 2.2, Z - .2, 'lamp3'); s.mark('door', -1.9, -D / 2 - 1.3, 0); return s
def case_(s, id, x, y, z, w, d, h, rz=0, mat='palmw'):
    """Wooden crate."""
    b = MB(); M = T(x, y, z, rz=rz); b.box((0, 0, h / 2), (w - .04, d - .04, h - .02), mat, ch=0, grain=0, M=M); [b.box((sx * (w / 2 - .04), sy * (d / 2 - .01), h / 2), (.08, .03, h), mat, ch=0, grain=2, M=M) for sx in (-1, 1) for sy in (-1, 1)]; [b.box((0, sy * (d / 2 - .01), k), (w, .035, .07), mat, ch=0, grain=0, M=M) for sy in (-1, 1) for k in (.05, h - .05)]; s.put(b, id, 'panel', 'wood', [mbox(M, (0, 0, h / 2), (w / 2, d / 2, h / 2))], hp=30)
def kahvio():
    """Coffee house: one high room open to the square on its right through three arches; its roof is a terrace level with the lane behind."""
    s = town('kahvio'); W, D, th = 8.4, 8.4, .44; F, U = F0, U0; o = Shell(s, W, D, th, 2.1); x0, x1, y0, y1 = inner(o); g = (F + .85, F + 2.0)
    opens(s, o, 0, F, U, W_, IN, {'s': [(-2.7, .95, *g), (2.7, .95, *g)], 'o': [(-1.5, .85, *g)]}, {'s': [(0, 1.5, 2.35)]}, 5, skip='e'); E = o.F['e']; L = o.L['e']; X = [.0 + .5, 2.72, 4.94, L - .4]; arcade(s, 'ar', E, X, F, F + 1.5, U - .0, .42, W_, IN, .17)
    for i, (a, e) in enumerate(((0, .5), (L - .4, L))): b = MB(); ybox(b, a, e, -th / 2, th / 2, F, U, W_, E, ch=0); s.put(b, f'ep{i}', 'wall', 'brick', [mbox(E, ((a + e) / 2, 0, (F + U) / 2), ((e - a) / 2, th / 2, (U - F) / 2))], hp=240)
    simpledeck(s, 'fl', o, F, 'mosaicw', 2, 2, kind='fixed'); b = MB(); s.put(b, 'base', 'fixed', 'rock', [foot(b, -W / 2 - .04, W / 2 + .04, -D / 2 - .04, D / 2 + .04, F, CO, out=.05, deep=1.4, ledge=.05)]); roofdeck(s, 'r', x0 - .1, x1 + .1, y0 - .1, y1 + .1, U, 3, 3); para(s, 'ps', o.F['s'], 0, W, U, .85, .3); para(s, 'pe', E, 0, L, U, .85, .3); para(s, 'pw', o.F['o'], 0, L, U, .85, .3); para(s, 'pn', o.F['n'], 0, 2.4, U, .85, .3); para(s, 'pm', o.F['n'], 5.4, W, U, .85, .3); pergola_(s, 'pg', x0 + .5, x1 - .5, y0 + .4, 1.4, U, 2.4)
    board(s, 'bo', o.F['s'] @ T(W / 2, -th / 2 - .01), 0, F + 2.62, 3.0, .42, 'KAFENEION', .27)
    counter(s, 'ct', T(-1.6, 2.5, F), 3.6, 1.08, .6, 'gblue', 'marmor'); shelf(s, 'sh', T(0, y1, 0), -2.4, F + 1.5, 1.6, 6, 3); shelf(s, 'si', T(0, y1, 0), -.6, F + 1.5, 1.4, 5, 8); shelf(s, 'sj', T(0, y1, 0), -1.6, F + 2.0, 2.4, 8, 4); barrels(s, 'ba', [(2.9, 3.35), (2.25, 3.4)], F); oven_(s, 'ov', x0 + .55, y1 - .55, F)
    for i, (x, y) in enumerate(((-2.4, -2.2), (-.1, -1.4), (2.1, -2.3), (1.9, .6), (-2.6, .3))): cafe(s, f't{i}', x, y, F, i)
    for i, (x, y) in enumerate(((-2.2, -2.4), (.6, -2.0), (2.6, -.4))): cafe(s, f'u{i}', x, y, U, i + 4)
    lyhty(s, 0, -1.4, F + 2.1, U - .3); lyhty(s, 0, 1.7, F + 2.1, U - .3, 'lamp2'); tins(s, 'ti', [(-.95, -4.45), (1.0, -4.42), (1.3, -4.45)]); tins(s, 'tj', [(-3.3, 3.2), (-3.35, 2.75), (3.4, 3.3)], U); s.mark('door', 0, -D / 2 - 1.2, 0); return s
def oven_(s, id, x, y, F): b = MB(); b.box((x, y, F + .45), (.9, .9, .9), W_, ch=.03, grain=0); b.box((x, y, F + .92), (.98, .98, .06), 'marmor', ch=.01, grain=0); b.box((x, y + .1, F + 1.75), (.6, .6, 1.6), W_, ch=.03, grain=0); b.box((x, y - .456, F + .42), (.36, .02, .34), 'iron', ch=0); [b.lathe([(0, 0), (.05, 0), (.035, .07), (.05, .09), (0, .09)], 'brass', 8, T(x + a, y - .2, F + .95)) for a in (-.25, 0, .24)]; s.put(b, id, 'fixed', 'brick', [box(x, y, F + 1.2, .45, .45, 1.2)], inner=True)
def cafe(s, id, x, y, z, k=0, inner=True, n=2):
    """Small round table with a marble top, two chairs with seats of plaited rush, cups."""
    b = MB(); M = T(x, y, z, rz=k * 37); b.lathe([(.24, 0), (.22, .03), (.04, .07), (.035, .68), (.12, .70)], 'iron', 10, M); b.lathe([(0, .74), (.33, .74), (.335, .72), (.33, .70), (0, .70)][::-1], 'marmor', 18, M); [b.lathe([(0, 0), (.028, 0), (.034, .05), (.03, .05), (0, .01)], 'gwhitew', 7, M @ T(a, c, .742)) for a, c in ((.12, .1), (-.14, -.08))]; b.lathe([(0, 0), (.03, 0), (.03, .11), (.012, .15), (.012, .2), (0, .2)], 'lantern', 7, M @ T(-.02, .13, .742)); s.put(b, id + 't', 'panel', 'wood', [mbox(M, (0, 0, .37), (.26, .26, .37))], inner=inner, hp=16)
    for i, (a, r) in enumerate(((0, 0), (170, 12), (85, -8))[:n]):
        b = MB(); C = M @ T(rz=a + r) @ T(0, .56, 0); [b.box((sx * .18, sy * .17, .22 if sy < 0 else .44), (.035, .035, .44 if sy < 0 else .88), BL, ch=0, M=C) for sx in (-1, 1) for sy in (-1, 1)]; b.box((0, 0, .44), (.40, .38, .035), 'wicker', ch=0, M=C); [b.box((0, .17, h), (.34, .02, .06), BL, ch=0, M=C) for h in (.60, .74, .86)]; [b.box((sx * .18, 0, .16), (.02, .32, .025), BL, ch=0, M=C) for sx in (-1, 1)]; b.box((0, -.17, .2), (.34, .02, .025), BL, ch=0, M=C); s.put(b, f'{id}c{i}', 'panel', 'wood', [mbox(C, (0, 0, .22), (.2, .19, .23)), mbox(C, (0, .17, .66), (.19, .025, .22))], inner=inner, hp=9)
def kirkko_r():
    """White church with a blue dome on a drum with windows, barrel vaults, a gable with two bells over the door."""
    s = town('kirkko_r'); W, D, th, F, Z, R = 7.6, 11.6, .56, .30, 4.35, 1.9; o = Shell(s, W, D, th, 2.1); x0, x1, y0, y1 = inner(o); g = (F + 2.0, F + 3.2); yc = .9; q = 2.05
    opens(s, o, 0, F, Z, W_, IN, {'e': [(-3.2, .6, *g), (yc, .7, *g)], 'o': [(-3.2, .6, *g), (yc, .7, *g)], 's': [(-2.35, .6, *g), (2.35, .6, *g)]}, {'s': [(0, 1.7, 2.75)], 'e': [(-1.3 - .2, 1.15, 2.2)]}, 5, wkw={'none': 1})
    for d, L in (('e', (-3.2, yc)), ('o', (-3.2, yc)), ('s', (-2.35, 2.35))):
        for i, x in enumerate(L):
            M = o.F[d]; u = o.u(d, x); w = .7 if x == yc else .6; archtop(s, f'at{d}{i}', M, u, w - .01, g[1], w / 2, th, W_, IN); b = MB(); border_(b, M, u, w, g[0], g[1], -th / 2); [b.box((u, .05, z), (w, .03, .03), 'iron', ch=0, M=M) for z in (g[0] + .4, g[0] + .8)]; b.box((u, .05, (g[0] + g[1]) / 2), (.03, .03, g[1] - g[0] - .1), 'iron', ch=0, M=M); s.put(b, f'gr{d}{i}', 'window', 'steel', [mbox(M, (u, 0, (g[0] + g[1]) / 2), (w / 2, th / 2, .6))], ghost=True, hp=18)
    simpledeck(s, 'fl', o, F, 'mosaicw', 2, 3, kind='fixed'); b = MB(); B = [foot(b, -W / 2 - .3, W / 2 + .3, -D / 2 - .3, D / 2 + .3, F, 'marmor', out=.05, deep=1.4, ledge=.05)]; B.extend(steps(b, sides(W, D)[0] @ T(0, -.3, 0), W / 2, 3.2, F, 2, 'marmor', run=.34)); B.extend(steps(b, sides(W, D)[1] @ T(0, -.3, 0), D / 2 - 1.5, 1.9, F, 2, 'marmor', run=.34)) ; s.put(b, 'base', 'fixed', 'rock', B)
    # roofs: a vault in front, a vault behind, between them the raised square under the dome
    a0, a1 = yc - q, yc + q; barrel(s, 'v', x0 - .3, x1 + .3, -D / 2 + .2, a0, Z - .02, 1.9, .24, 2, W_, IN); barrel(s, 'w', x0 - .3, x1 + .3, a1, D / 2 - .2, Z - .02, 1.9, .24, 1, W_, IN); H = Z + 2.35
    for k, (M, L) in enumerate(((T(-W / 2 + .3, a0 + .2), W - .6), (T(W / 2 - .3, a1 - .2, 0, rz=180), W - .6))): f = lambda x, L=L: H; e = 1.8; mpanel(s, f'c{k}', M, 0, L, Z + (0), f, [(L / 2 - 2.35, L / 2 + 2.35, Z - .01, Z + 1.75)], W_, IN, .4, seed=k, ends=(True, True), core=CO); archtop(s, f'cb{k}', M, L / 2, 4.68, Z + 1.75, 1.3, .4, W_, IN)
    for k, (M, L) in enumerate(((T(W / 2 - .5, a0 + .4, 0, rz=90), 2 * q - .8), (T(-W / 2 + .5, a1 - .4, 0, rz=-90), 2 * q - .8))): f = lambda x: H; mpanel(s, f'd{k}', M, 0, L, Z, f, [(L / 2 - .4, L / 2 + .4, Z + .5, Z + 1.5)], W_, IN, .4, seed=k + 4, core=CO); archtop(s, f'da{k}', M, L / 2, .79, Z + 1.5, .39, .4, W_, IN)
    deck(s, 'sq', -W / 2 + .3, W / 2 - .3, a0, a1, H + .14, RF, 3, 3, 'beam', (-1.55, 1.55, yc - 1.55, yc + 1.55), IN, 170, .16); b = MB(); [b.box((0, y, H + .06), (W - .3, .22, .2), W_, ch=.02, grain=0) for y in (a0 - .03, a1 + .03)]; [b.box((sg * (W / 2 - .22), yc, H + .06), (.22, 2 * q, .2), W_, ch=.02, grain=1) for sg in (-1, 1)]; s.put(b, 'ck', 'window', 'brick', [box(0, y, H + .06, W / 2, .12, .1) for y in (a0, a1)], ghost=True, hp=200)
    with s.at(T(0, yc, 0), 'dr'):
        n = 8; p = Poly(s, n, R + .16, .36); z0, z1 = H + .12, H + 1.55; p.storey(0, z0, z1, W_, IN, {d: (.55, z0 + .35, z0 + 1.15, {'open': 1}) for d in (45, 90, 135, 180, 225, 270, 315, 360)}, seed=3, core=CO); [archtop(s, f'da{k}', p.F[k], p.L / 2, .54, z0 + 1.15, .26, .36, W_, IN) for k in range(n)]; b = MB(); p.band(b, z1 - .10, .14, .10, W_); s.put(b, 'bd', 'window', 'brick', [box(0, 0, z1, R + .2, R + .2, .06)], ghost=True, hp=200); dome(s, 'do', 0, 0, z1, R + .06, R * .98, .10, .16, 'domeb', 8, False)
        b = MB(); T0 = z1 + .14 + R * .98; b.sphere((0, 0, T0 + .16), .15, 'brass', 10, 7); b.box((0, 0, T0 + .72), (.05, .05, .9), 'gwhitew', ch=0); b.box((0, 0, T0 + .86), (.46, .05, .05), 'gwhitew', ch=0); s.put(b, 'cr', 'window', 'wood', [box(0, 0, T0 + .7, .2, .05, .5)], ghost=True, hp=20)
    # the round end behind the altar
    b = MB(); M = T(0, D / 2 - .1); b.lathe([(1.55, -1.0), (1.55, 3.1), (1.62, 3.12), (1.62, 3.26), (1.5, 3.3), (1.32, 3.85), (.85, 4.3), (0, 4.5)], W_, 10, M, arc=(0, .5)); s.put(b, 'ap', 'fixed', 'brick', [mbox(M, (0, .6, 1.6), (1.35, .75, 2.6))])
    # gables: round ends of the vaults, and over the door the wall with the bells
    lune(s, 'ln', T(W / 2, D / 2 - .28, 0, rz=180), .28, W - .28, Z - .02, 1.9, th, W_, IN, .1); M = o.F['s']; Lw = W; top = lambda x: Z + 2.05 * math.sqrt(max(0, 1 - ((x - Lw / 2) / (Lw / 2)) ** 2)) + .02; n = 6; [mpanel(s, f'g{k}', M, Lw * k / n, Lw * (k + 1) / n, Z, top, [], W_, IN, th, seed=k, ends=(k == 0, k == n - 1), core=CO) for k in range(n)]; b = MB(); rim(b, [(Lw / 2 - Lw / 2 * math.cos(math.pi * k / 16), Z + 2.05 * math.sin(math.pi * k / 16)) for k in range(17)], th, M); s.put(b, 'rm', 'window', 'brick', [mbox(M, (Lw / 2, 0, Z + 2), (1.5, .3, .08))], ghost=True, hp=100)
    BZ = Z + 1.75; bw = 3.0; M2 = M @ T(W / 2, 0); f = lambda x: BZ + 2.5 + (0 if abs(x) > .95 else .45); mpanel(s, 'bg', M2, -bw / 2, bw / 2, BZ, lambda x: BZ + 2.35, [(-1.12, -.22, BZ + .5, BZ + 1.75), (.22, 1.12, BZ + .5, BZ + 1.75)], W_, W_, .5, seed=8, ends=(True, True), core=CO); [archtop(s, f'bh{i}', M2, x, .89, BZ + 1.75, .44, .5, W_, W_) for i, x in enumerate((-.67, .67))]; b = MB(); [ybox(b, -bw / 2 - .08, bw / 2 + .08, -.33, .33, z, z + .1, W_, M2, ch=.015) for z in (BZ + .36, BZ + 2.33)]; b.prism([(-1.2, 0), (1.2, 0), (.55, .45), (0, .72), (-.55, .45)], .42, W_, M2 @ T(0, .0, BZ + 2.43), axis='Y'); b.box((0, 0, BZ + 3.5), (.05, .05, .75), 'gwhitew', ch=0, M=M2); b.box((0, 0, BZ + 3.62), (.38, .05, .05), 'gwhitew', ch=0, M=M2); s.put(b, 'bk', 'window', 'brick', [mbox(M2, (0, 0, BZ + 2.6), (1.0, .2, .3))], ghost=True, hp=120)
    b = MB(); P = [M2 @ V((x, 0, 0)) for x in (-.67, .67)]; [bell(b, p.x, p.y, BZ + 1.62, .27) for p in P]; [b.tube([(p.x, p.y, BZ + 1.1), (p.x * .8, p.y - .32, BZ + .3), (p.x * .8, p.y - .34, F + 1.7)], .012, 'burlap', 4, False) for p in P]; s.put(b, 'bl', 'panel', 'steel', [box(p.x, p.y, BZ + 1.3, .22, .22, .3) for p in P], ghost=True, hp=40); gdoor(s, 'dm', M, W / 2, 1.7, 2.75, F, th, leaves=2, light=.0, head=0, bt=.18); gdoor(s, 'de', o.F['e'], o.u('e', -1.5), 1.15, 2.2, F, th, leaves=1)
    # inside: the wooden screen before the altar, stalls, a chandelier, a stand with candles
    b = MB(); ys = 3.3; X = [x0, -1.9, -.75, .75, 1.9, x1]; [b.box((x, ys, F + 1.4), (.14, .16, 2.8), 'gbrown', ch=.012) for x in X[1:-1]]; [b.box(((a + e) / 2, ys, F + .55), (e - a - .1, .08, 1.1), 'gbrown', ch=0) for a, e in ((x0, -1.9), (-1.9, -.75), (.75, 1.9), (1.9, x1))]; [b.box(((a + e) / 2, ys - .045, F + 1.75), (e - a - .24, .02, 1.05), 'brass', ch=0) for a, e in ((x0, -1.9), (-1.9, -.75), (.75, 1.9), (1.9, x1))]; [b.box(((a + e) / 2, ys, F + 1.75), (e - a - .1, .06, 1.2), 'darkwood', ch=0) for a, e in ((x0, -1.9), (-1.9, -.75), (.75, 1.9), (1.9, x1))]; b.box((0, ys, F + 2.85), (x1 - x0, .22, .16), 'gbrown', ch=.02); b.box((0, ys, F + 2.6), (x1 - x0, .12, .36), 'gblue', ch=0); s.put(b, 'ik', 'panel', 'wood', [box((a + e) / 2, ys, F + 1.45, (e - a) / 2, .08, 1.45) for a, e in ((x0, -.75), (.75, x1))] + [box(0, ys, F + 2.7, .75, .08, .25)], hp=90, inner=True)
    b = MB(); [(b.box((sg * (x1 - .28), y, F + .5), (.5, .06, 1.0), 'gbrown', ch=.01), b.box((sg * (x1 - .28), y + .32, F + .5), (.46, .56, .05), 'gbrown', ch=0), b.box((sg * (x1 - .05), y + .3, F + .75), (.05, .6, 1.3), 'gbrown', ch=0)) for sg in (-1, 1) for y in (-3.9, -3.25, -2.6)]; s.put(b, 'sl', 'panel', 'wood', [box(sg * (x1 - .28), -3.0, F + .5, .26, 1.05, .5) for sg in (-1, 1)], hp=40, inner=True); b = MB(); b.lathe([(.28, 0), (.26, .05), (.05, .1), (.05, .85), (.34, .9), (.36, .98), (.33, .98), (.3, .93), (0, .93)], 'brass', 14, T(1.7, -3.6, F)); [b.tube([(1.7 + .22 * math.cos(a), -3.6 + .22 * math.sin(a), F + .93), (1.7 + .22 * math.cos(a), -3.6 + .22 * math.sin(a), F + 1.12 + .03 * (i % 3))], .008, 'linen', 4) for i, a in enumerate(np.linspace(0, 6, 9))]; s.put(b, 'kn', 'panel', 'steel', [box(1.7, -3.6, F + .5, .28, .28, .5)], hp=14, inner=True)
    b = MB(); zc = F + 3.1; [b.tube([(math.cos(a) * r, yc + math.sin(a) * r, z) for a in np.linspace(0, 6.2832, 17)], .022, 'brass', 5, False) for r, z in ((.85, zc), (.45, zc + .28))]; [b.tube([(math.cos(a) * .85, yc + math.sin(a) * .85, zc), (math.cos(a) * .45, yc + math.sin(a) * .45, zc + .28), (0, yc, zc + 1.0)], .008, 'brass', 4, False) for a in np.linspace(0, 6.2832, 7)[:-1]]; [b.tube([(math.cos(a) * .85, yc + math.sin(a) * .85, zc + .01), (math.cos(a) * .85, yc + math.sin(a) * .85, zc + .16)], .014, 'linen', 5) for a in np.linspace(0, 6.2832, 11)[:-1]]; b.tube([(0, yc, zc + .9), (0, yc, H + 1.4)], .009, 'iron', 4); s.put(b, 'kr', 'window', 'steel', [box(0, yc, zc + .1, .8, .8, .2)], ghost=True, hp=12, inner=True); s.mark('lamp', 0, yc, zc + .1); s.mark('door', 0, -D / 2 - 1.8, 0); return s
def border_(b, M, x, w, z0, z1, y, t=.12, mat=W_, out=.035):
    """Raised band round an opening with a round head."""
    r = w / 2; zc = z1 - r; P = [(x - r, z0)] + [(x - r * math.cos(math.pi * k / 10), zc + r * math.sin(math.pi * k / 10)) for k in range(11)] + [(x + r, z0)]; Q = [(x - r - t, z0)] + [(x - (r + t) * math.cos(math.pi * k / 10), zc + (r + t) * math.sin(math.pi * k / 10)) for k in range(11)] + [(x + r + t, z0)]
    for i in range(len(P) - 1): quad(b, [(P[i][0], y - out, P[i][1]), (P[i + 1][0], y - out, P[i + 1][1]), (Q[i + 1][0], y - out, Q[i + 1][1]), (Q[i][0], y - out, Q[i][1])], mat, M, cell=9); quad(b, [(Q[i][0], y - out, Q[i][1]), (Q[i + 1][0], y - out, Q[i + 1][1]), (Q[i + 1][0], y, Q[i + 1][1]), (Q[i][0], y, Q[i][1])], mat, M, cell=9); quad(b, [(P[i][0], y, P[i][1]), (P[i + 1][0], y, P[i + 1][1]), (P[i + 1][0], y - out, P[i + 1][1]), (P[i][0], y - out, P[i][1])], mat, M, cell=9)
    b.box((x, y - .05, z0 - .04), (w + 2 * t + .06, .14, .08), mat, ch=.012, grain=0, M=M)
# ------------------------------------------------------------------ windmills
def sails(s, id, y, z, R=4.3, cloth=(0, 2, 3, 5, 6, 8), n=10):
    """The wheel of a Greek mill: ten thin spars, a rope from tip to tip, small three-cornered sails."""
    b = MB(); C = V((0, y, z)); P = [V((R * math.cos(6.2832 * i / n + .2), 0, R * math.sin(6.2832 * i / n + .2))) for i in range(n)]; b.tube([(0, y + 2.4, z - .05), (0, y - 1.1, z)], .11, 'oldcut', 8); [b.tube([C[:], (C + p)[:]], [.05, .028], 'oldcut', 5) for p in P]; tip = (0, y - 1.05, z)
    for i, p in enumerate(P):
        q = P[(i + 1) % n]; b.tube([(C + p)[:], (C + q)[:]], .010, 'burlap', 4, False); b.tube([(C + p)[:], tip], .008, 'burlap', 4, False)
        if i in cloth:
            a, e = C + p * .22, C + p * .97; f = C + p * .55 + (q - p) * .36 + V((0, -.16, 0)); g = lambda u, w: (a + (e - a) * u) * (1 - w) + f * w + V((0, -.22 * w * (1 - w) * math.sin(math.pi * u), 0)); m = 4
            for j in range(m):
                for k in range(2): T4 = [g(j / m, k / 2), g((j + 1) / m, k / 2), g((j + 1) / m, (k + 1) / 2), g(j / m, (k + 1) / 2)]; uv = [(j / m * 3, k / 2 * 1.5), ((j + 1) / m * 3, k / 2 * 1.5), ((j + 1) / m * 3, (k + 1) / 2 * 1.5), (j / m * 3, (k + 1) / 2 * 1.5)]; quad(b, [t[:] for t in T4], 'linen', None, uv, 9); quad(b, [t[:] for t in T4[::-1]], 'linen', None, uv[::-1], 9)
    s.put(b, id, 'window', 'wood', [box(0, y, z, .3, .5, .3)], ghost=True, hp=60)
def mylly_r():
    """Round windmill: door on two sides, stairs along the wall, millstones above under the thatched cap."""
    s = town('mylly_r'); F, U, Z = .14, 2.86, 5.7; n = 14; R = 3.05; o = Poly(s, n, R, .56); D0 = 270; dn = 90
    o.storey(0, F, U, W_, IN, {180: (.55, F + 1.1, F + 1.8, {'open': 1})}, {270: (1.15, 2.1), 90: (1.1, 2.05)}, 3, core=CO); o.storey(1, U, Z, W_, IN, {k: (.6, U + .95, U + 1.7, {'open': 1}) for k in (270, 0, 180, 90)}, {}, 9, core=CO)
    for k, d in ((o.side(270), 0), (o.side(90), 1)): gdoor(s, f'd{d}', o.F[k], o.L / 2, 1.15 if d == 0 else 1.1, 2.1 if d == 0 else 2.05, F, .56, leaves=1, bt=.10)
    for i, a in enumerate((270, 0, 180, 90)): b = MB(); k = o.side(a); bandw(b, o.F[k], o.L / 2, .6, U + .95, U + 1.7, -.28, .10); s.put(b, f'wb{i}', 'window', 'brick', [mbox(o.F[k], (o.L / 2, 0, U + 1.3), (.35, .28, .4))], ghost=True, hp=60)
    b = MB(); b.lathe([(R + .22, -1.2), (R + .20, .10), (R + .02, .14)], W_, n, T(rz=0)); b.lathe([(R + .02, .14), (0, .14)], PV, n); s.put(b, 'base', 'fixed', 'rock', [mbox(T(rz=a), (0, 0, -.53), (R * math.cos(rad(22.5)), R * math.sin(rad(22.5)), .67)) for a in (0, 45, 90, 135)])
    hole = (1.05, 2.4, -1.45, 1.05); inwell(s, 'st', 1.08, 1.98, -1.5, 1.3, F, U, 12, -1) ; o.deck('u', U, 'floor', 4, 'beam', hole, 'planks', .16, 170); handrail(s, 'hr', [(1.0, 1.1), (1.0, -1.4)], U, 'gbrown')
    b = MB(); o.band(b, Z - .06, .16, .08, W_); s.put(b, 'bd', 'window', 'brick', [box(0, 0, Z, R, R, .08)], ghost=True, hp=200); o.cone('co', Z + .04, 38, .42, 2, 'thatch', 'planks', 90); sails(s, 'sa', -R - .75, Z + .75)
    b = MB(); b.lathe([(.62, .0), (.62, .55), (0, .55)], 'oldcut', 14, T(-.55, 0, U)); b.lathe([(.56, .55), (.58, .57), (.58, .82), (.55, .84), (.1, .84), (.1, .78), (0, .78)], 'marmor', 18, T(-.55, 0, U)); b.tube([(-.55, 0, U + .8), (-.55, 0, U + 2.9)], .07, 'oldcut', 7); b.lathe([(.62, 0), (.66, .05), (.62, .1), (0, .1)], 'gbrown', 14, T(-.55, 0, U + 2.35)); s.put(b, 'ki', 'panel', 'stone', [box(-.55, 0, U + .42, .58, .58, .42)], hp=160)
    b = MB(); [sack(b, x, y, F, i, .66, .23) for i, (x, y) in enumerate(((-1.7, .9), (-1.75, .3), (-1.35, 1.35)))]; s.put(b, 'sk', 'panel', 'canvas', [box(-1.6, .8, F + .3, .36, .75, .32)], inner=True, hp=30); jars(s, 'ja', [(-1.4, -1.4, .28, .8, 'terrap')], F); lyhty(s, -.2, .2, F + 1.95, U - .2); lyhty(s, .6, .7, U + 1.9, Z + .6, 'lamp2'); s.mark('door', 0, -R - 1.2, 0); return s
def mylly_rb():
    """An old mill without a roof, broken off at the top."""
    s = town('mylly_rb'); F, U = .14, 2.86; n = 14; R = 3.05; o = Poly(s, n, R, .56); top = lambda a: 3.9 + 1.5 * math.sin(a * 1.0 + .7) + .35 * math.sin(a * 5 + 1) + .2 * math.sin(a * 11)
    o.storey(0, F, 1.9, 'dryw', 'dryw', {}, {270: (1.15, 1.9), 90: (1.1, 1.9)}, 3, core='blockd') if False else None
    for k in range(n):
        d = (k == o.side(270)) or (k == o.side(90)); a0 = 6.2832 * (k + .5) / n; f = lambda x, k=k: top(6.2832 * (k + .5 + x / o.L) / n); w = 1.12; hs = [(o.L / 2 - w / 2, o.L / 2 + w / 2, F - .01, F + 2.05)] if d else []; mpanel(s, f'w{k:02d}', o.F[k], 0, o.L, F - .5, f, hs, W_ if k % 5 else 'dryw', 'dryw', .56, seed=k, core='blockd')
    b = MB(); b.lathe([(R + .22, -1.2), (R + .20, .10), (0, .14)], PV, n); s.put(b, 'base', 'fixed', 'rock', [mbox(T(rz=a), (0, 0, -.53), (R * math.cos(rad(22.5)), R * math.sin(rad(22.5)), .67)) for a in (0, 45, 90, 135)])
    b = MB(); [rock(b, (math.cos(a) * r, math.sin(a) * r, .2), q, i, (1.2, 1, .7), 'whiterock' if False else 'greyrock', 7, 5) for i, (a, r, q) in enumerate(((.4, 1.6, .34), (.9, 1.9, .26), (2.6, 1.7, .4), (3.1, 1.95, .28), (5.6, 1.9, .3)))]; b.lathe([(.56, 0), (.58, .02), (.58, .24), (.1, .26), (0, .2)], 'marmor', 18, T(-.6, -.1, .14, ry=6)); s.put(b, 'ki', 'panel', 'stone', [box(-.6, -.1, .27, .5, .5, .13)], hp=160); s.mark('door', 0, -R - 1.2, 0); return s
# ------------------------------------------------------------------ boats
def kaiki(name, mat, trim, half=False):
    """Fishing boat of eight metres with a mast, a little house and nets."""
    s = Set(name, ground=False); s.sky = .62; b = MB(); L, W, H = 8.2, 2.7, 1.35; hull(b, L, W, H, mat, 'gbrown', T(0, 0, -.62)); n = 12
    def edge(t, k=1.0): return W / 2 * (1 - abs(t) ** 2.6) ** .75 * k if abs(t) < 1 else .02
    up = lambda t: .22 * H * abs(t) ** 2.5
    for sg in (-1, 1):
        P = [(t * L / 2, sg * (max(.03, edge(t)) * 1.03 + .02), H - .62 + up(t) + .02) for t in np.linspace(-1, 1, 13)]; b.tube(P, .065, trim, 6)
    v = [(t * L / 2, y * max(.02, edge(t)) * .97, H - .62 + up(t) * .8 - .26) for t in np.linspace(-.96, .96, 11) for y in (-1, 1)]; f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(10)]; b.add(v, f, [[(v[k][1], v[k][0]) for k in q] for q in f], 'floor', False)
    for sg in (-1, 1): b.prism([(0, 0), (.14, 0), (.20, .72), (.06, .8)], .12, trim, T(sg * (L / 2 - .05), 0, H - .62 - .12, rz=0 if sg > 0 else 180), axis='Y')
    s.put(b, 'a', 'fixed', 'wood', [box(0, 0, -.02, 2.0, 1.22, .56), box(2.7, 0, .1, .8, .85, .5), box(-2.7, 0, .1, .8, .85, .5), box(3.6, 0, .3, .35, .3, .5), box(-3.6, 0, .3, .35, .3, .5)] + [box(x, sg * y, .66, h, .06, .16) for x, y, h in ((0, 1.32, 1.6),) for sg in (-1, 1)])
    b = MB(); z = H - .62 - .24; b.box((-1.9, 0, z + .55), (1.5, 1.35, 1.1), 'gwhitew', ch=.02, grain=0); b.box((-1.9, 0, z + 1.14), (1.75, 1.6, .08), trim, ch=.02, grain=0); [b.box((-1.9 + sx * .76, 0, z + .72), (.02, .5, .36), 'black' if False else 'iron', ch=0) for sx in (-1, 1)]; [b.box((-1.9, sy * .685, z + .72), (.7, .02, .32), 'iron', ch=0) for sy in (-1, 1)]; s.put(b, 'ka', 'panel', 'wood', [box(-1.9, 0, z + .58, .78, .7, .6)], hp=70)
    b = MB(); b.tube([(.7, 0, z), (.78, 0, 4.6)], [.075, .045], 'oldcut', 8); b.tube([(.76, 0, 1.45), (-1.9, 0, 1.75)], .05, 'oldcut', 6); b.tube([(-1.95, .02, 1.88), (-.6, .03, 1.78), (.7, 0, 1.62)], [.05, .13, .09], 'linen', 8); [b.tube([p, (.78, 0, 4.4)], .010, 'burlap', 4, False) for p in ((L / 2 - .1, 0, 1.2), (-L / 2 + .1, 0, 1.2), (.5, 1.25, .75), (.5, -1.25, .75))]; s.put(b, 'ma', 'window', 'wood', [box(.75, 0, 2.4, .08, .08, 2.2)], ghost=False, hp=60)
    b = MB(); q = random.Random(4); pillow(b, 1.4, 2.7, -.55, .55, z + .02, .34, seed=3, mat='nety', n=5); [b.sphere((q.uniform(1.5, 2.6), q.uniform(-.5, .5), z + .33), .06, 'orangef', 6, 4) for _ in range(7)]; [b.lathe([(.24, 0), (.26, .3), (.24, .32), (0, .3)], 'wicker', 10, T(x, y, z)) for x, y in ((.1, .7), (.1, -.7))]; b.tube([(L / 2 - .5 + .1 * math.cos(a), .16 * math.sin(a), .95 + .012 * a) for a in np.linspace(0, 12, 22)], .02, 'burlap', 4); s.put(b, 'ne', 'panel', 'canvas', [box(2.0, 0, z + .18, .65, .55, .2)], hp=20); return s
def kaiki_a(): return kaiki('kaiki_a', 'boatblue', 'gwhitew')
def kaiki_b(): return kaiki('kaiki_b', 'gwhitew', 'boatred')
def soutuvene():
    """Rowing boat afloat."""
    s = Set('soutuvene', ground=False); s.sky = .62; b = MB(); hull(b, 4.2, 1.5, .70, 'boatyel', 'gwhitew', T(0, 0, -.28)); [b.box((x, 0, .20), (.24, 1.2, .035), 'gwhitew', grain=1) for x in (-1.0, .1, 1.15)]; [b.tube([(-.9, sg * .3, .26), (1.3, sg * .42, .30)], .025, 'oldcut', 6) for sg in (-1, 1)]; [b.box((1.5, sg * .43, .31), (.5, .13, .025), 'oldcut', ch=0) for sg in (-1, 1)]; s.put(b, 'b', 'panel', 'wood', [box(0, 0, .02, 1.6, .62, .28)], hp=60); return s
def pukkivene():
    """Boat hauled out on trestles, half painted."""
    s = Set('pukkivene'); b = MB(); hull(b, 5.4, 1.9, .95, 'boatred', 'gbrown', T(0, 0, .62)); [b.box((x, 0, 1.38), (.26, 1.5, .04), 'gbrown', grain=1) for x in (-1.3, .2, 1.4)]; b.tube([(-2.6, 0, .66), (0, 0, .58), (2.6, 0, .66)], .05, 'oldcut', 6)
    for x in (-1.35, 1.35): b.box((x, 0, .52), (.14, 1.9, .14), 'oldcut', ch=.01, grain=1); [strut(b, (x + sx * .3, sy * .8, 0), (x, sy * .62, .5), .09, .07, 'oldcut') for sx in (-1, 1) for sy in (-1, 1)]; [strut(b, (x, sy * .92, .5), (x, sy * .80, 1.15), .09, .07, 'oldcut') for sy in (-1, 1)]
    s.put(b, 'b', 'panel', 'wood', [box(0, 0, 1.08, 2.0, .8, .45), *[box(x, 0, .3, .12, .8, .3) for x in (-1.35, 1.35)]], hp=80); b = MB(); [b.lathe([(.11, 0), (.12, .24), (.1, .24), (.1, .2), (0, .2)], m, 10, T(x, y, 0)) for x, y, m in ((2.2, -1.2, 'boatred'), (1.85, -1.35, 'gwhitew'))]; s.put(b, 'po', 'panel', 'steel', [box(2.0, -1.28, .12, .3, .2, .13)], hp=5); return s
# ------------------------------------------------------------------ things in the lanes
def solo(name, f, kind='panel', mat='wood', boxes=(), hp=20, ground=True, ghost=False): s = Set(name, ground=ground); b = MB(); f(b); s.put(b, 'a', kind, mat, boxes, hp=hp if kind != 'fixed' else None, ghost=ghost); return s
def kahvipoyta(): s = Set('kahvipoyta'); cafe(s, 't', 0, 0, 0, 1, False, 3); return s
def lahde():
    """Fountain in the square: a round basin, a pillar with four spouts."""
    s = Set('lahde'); b = MB(); b.lathe([(1.95, -.4), (1.95, .16), (1.70, .16), (1.70, .20), (1.62, .24), (1.62, .72), (1.74, .78), (1.74, .88), (1.36, .88), (1.36, .30), (0, .30)], 'marmor', 24); b.lathe([(1.36, .70), (0, .70)], 'waterdark' if False else 'gblue', 24) if False else None; b.lathe([(.42, .3), (.42, .5), (.30, .58), (.28, 1.55), (.40, 1.68), (.40, 1.8), (.14, 2.0), (.10, 2.2), (.16, 2.32), (.10, 2.46), (0, 2.5)], 'marmor', 16); [b.tube([(math.cos(a) * .26, math.sin(a) * .26, 1.3), (math.cos(a) * .48, math.sin(a) * .48, 1.32), (math.cos(a) * .54, math.sin(a) * .54, 1.24)], .028, 'brass', 6) for a in (0, 1.5708, 3.1416, 4.7124)]; s.put(b, 'a', 'fixed', 'stone', [mbox(T(rz=a), (0, 0, .44), (1.70 * math.cos(rad(22.5)), 1.70 * math.sin(rad(22.5)), .44)) for a in (0, 45, 90, 135)] + [box(0, 0, 1.4, .34, .34, 1.1), box(0, 0, -.1, 1.7, 1.7, .26)]); s.mark('water', 0, 0, .74); return s
def kaivo_r():
    """Village well: a round white wall with a marble rim, a wooden beam with a wheel."""
    s = Set('kaivo_r'); b = MB(); b.lathe([(.86, -.3), (.84, .70), (.90, .72), (.90, .86), (.58, .86), (.58, -.2)], W_, 18); b.lathe([(.58, .30), (0, .30)], 'iron', 14); s.put(b, 'a', 'fixed', 'stone', [mbox(T(rz=a), (0, 0, .28), (.84 * math.cos(rad(22.5)), .84 * math.sin(rad(22.5)), .58)) for a in (0, 45, 90, 135)]); b = MB(); [b.box((sg * .95, 0, 1.0), (.12, .14, 2.1), 'oldcut', ch=.01) for sg in (-1, 1)]; b.box((0, 0, 2.08), (2.2, .14, .14), 'oldcut', ch=.01, grain=0); b.lathe([(.16, -.03), (.12, 0), (.16, .03)], 'iron', 12, T(0, 0, 1.86, rx=90)); b.tube([(.13, 0, 1.86), (.13, 0, 1.12)], .012, 'burlap', 4); b.lathe([(.12, 0), (.15, .26), (.13, .26), (.11, .02), (0, .02)], 'tinwhite', 10, T(.13, 0, .87)); s.put(b, 'b', 'panel', 'wood', [box(sg * .95, 0, 1.0, .06, .07, 1.05) for sg in (-1, 1)] + [box(0, 0, 2.08, 1.1, .07, .07)], hp=40); return s
def pyykki_r():
    """Washing on a line between two poles."""
    s = Set('pyykki_r'); b = MB(); [b.tube([(sg * 2.3, 0, -.3), (sg * 2.28, 0, 2.25)], .045, 'gwhitew', 6) for sg in (-1, 1)]; z = lambda x: 2.12 - .16 * (1 - (x / 2.3) ** 2); b.tube([(x, 0, z(x)) for x in np.linspace(-2.28, 2.28, 9)], .008, 'burlap', 4, False); s.put(b, 'p', 'panel', 'wood', [box(sg * 2.29, 0, 1.0, .05, .05, 1.25) for sg in (-1, 1)], hp=22); b = MB()
    for i, (x, w, h, m) in enumerate(((-1.6, .9, 1.05, 'linen'), (-.62, .55, .62, 'gwhitew'), (.05, .48, .7, 'cloth'), (.75, .62, .6, 'linen'), (1.55, .8, 1.15, 'linen'))):
        m = 'linen' if m == 'gwhitew' else m
        for a in range(3):
            xa, xe = x - w / 2 + w * a / 3, x - w / 2 + w * (a + 1) / 3
            for c in range(2):
                y = lambda u, v: .05 * math.sin(u * 9 + i) * v + .03 * v; za, ze = c / 2, (c + 1) / 2; P = [(xa, y(xa, ze), z(xa) - h * ze), (xe, y(xe, ze), z(xe) - h * ze), (xe, y(xe, za), z(xe) - h * za), (xa, y(xa, za), z(xa) - h * za)]; uv = [(xa, h * (1 - ze)), (xe, h * (1 - ze)), (xe, h * (1 - za)), (xa, h * (1 - za))]; quad(b, P, m, None, uv, 9); quad(b, P[::-1], m, None, uv[::-1], 9)
    s.put(b, 'v', 'window', 'canvas', [box(0, .03, 1.5, 1.9, .06, .5)], ghost=True, hp=8); return s
def verkkoteline():
    """Nets hung up to dry over a rail."""
    s = Set('verkkoteline'); b = MB(); [b.tube([(x, sy * .45, 0), (x, 0, 1.62)], .04, 'oldcut', 6) for x in (-1.7, 1.7) for sy in (-1, 1)]; b.tube([(-1.95, 0, 1.6), (1.95, 0, 1.6)], .045, 'oldcut', 7); s.put(b, 'p', 'panel', 'wood', [box(0, 0, 1.6, 1.9, .05, .05), *[box(x, 0, .8, .05, .35, .8) for x in (-1.7, 1.7)]], hp=30); b = MB(); q = random.Random(2)
    for i, (xa, xe, m, h) in enumerate(((-1.5, -.1, 'nety', 1.2), (.05, 1.45, 'netb', 1.05))):
        n = 5
        for sy in (-1, 1):
            for a in range(n):
                x0, x1 = xa + (xe - xa) * a / n, xa + (xe - xa) * (a + 1) / n; g = lambda x, v: (x, sy * (.05 + .10 * v + .03 * math.sin(x * 11 + sy) * v), 1.66 - h * v * (1 + .08 * math.sin(x * 5))); 
                for c in range(2): P = [g(x0, (c + 1) / 2), g(x1, (c + 1) / 2), g(x1, c / 2), g(x0, c / 2)]; P = P if sy < 0 else P[::-1]; quad(b, P, m, None, None, 9); quad(b, P[::-1], m, None, None, 9)
        [b.sphere((q.uniform(xa, xe), -.17, 1.66 - h * q.uniform(.6, 1)), .05, 'orangef', 6, 4) for _ in range(5)]
    s.put(b, 'v', 'window', 'canvas', [box(0, 0, 1.1, 1.5, .16, .55)], ghost=True, hp=14); return s
def ruukut_r(): s = Set('ruukut_r'); b = MB(); L = ((0, 0, .34, .95, 'terrap'), (.72, .12, .30, .85, 'terrap'), (.36, -.52, .24, .62, 'quarry'), (-.55, -.3, .22, .56, 'terrap')); [pot(b, x, y, 0, r, h, m) for x, y, r, h, m in L]; s.put(b, 'a', 'panel', 'glass', [box(x, y, h / 2, r * .8, r * .8, h / 2) for x, y, r, h, m in L], hp=9); return s
def iso_ruukku(): s = Set('iso_ruukku'); b = MB(); b.lathe([(.22, 0), (.34, .1), (.46, .42), (.44, .62), (.34, .76), (.40, .80), (.40, .87), (.32, .87), (.30, .80), (0, .78)], 'terrap', 16); b.lathe([(.31, .80), (0, .82)], 'gsoil', 12); s.put(b, 'a', 'wall', 'glass', [box(0, 0, .43, .36, .36, .43)], hp=20); s.mark('ger', 0, 0, .8); return s
def tinarivi(): s = Set('tinarivi'); tins(s, 'a', [(-.55, 0), (-.2, .03), (.16, -.02), (.52, .02)]); return s
def kalalaatikot():
    """Fish boxes, baskets, a coil of rope."""
    s = Set('kalalaatikot'); [case_(s, f'k{i}', *p, mat='gwhitew') for i, p in enumerate(((0, 0, 0, .8, .5, .26, 4), (.02, .02, .26, .8, .5, .26, -5), (.0, 0, .52, .8, .5, .26, 7), (.86, .1, 0, .8, .5, .26, -12)))]; b = MB(); kori(b, -.75, .05, 0, .28, .32, 's1'); kori(b, .9, .12, .26, .26, .26, 's2'); b.tube([(-.55 + .24 * math.cos(a), -.55 + .24 * math.sin(a), .03 + .008 * a) for a in np.linspace(0, 18.8, 34)], .028, 'burlap', 5); s.put(b, 'ko', 'panel', 'wood', [box(-.75, .05, .16, .25, .25, .16)], hp=9); return s
def penkki_r(): s = Set('penkki_r'); b = MB(); b.box((0, 0, .41), (1.9, .46, .12), 'marmor', ch=.02, grain=0); [b.box((x, 0, .17), (.26, .40, .36), W_, ch=.02, grain=0) for x in (-.7, .7)]; s.put(b, 'a', 'wall', 'stone', [box(0, 0, .41, .95, .23, .06), *[box(x, 0, .17, .13, .2, .18) for x in (-.7, .7)]], hp=120); return s
def lyhtypylvas():
    """Iron lamp post of the harbour."""
    s = Set('lyhtypylvas'); b = MB(); b.lathe([(.20, 0), (.20, .12), (.13, .2), (.10, .75), (.12, .8), (.055, .95), (.045, 2.9), (.08, 2.95), (.05, 3.02)], 'ggreen', 10); b.lathe([(.10, 3.02), (.19, 3.45), (.17, 3.46)], 'lantern', 6); b.lathe([(.23, 3.45), (.20, 3.52), (.08, 3.66), (.03, 3.76), (0, 3.78)], 'ggreen', 6); s.put(b, 'a', 'fixed', 'steel', [box(0, 0, 1.75, .09, .09, 1.75)]); s.mark('lamp', 0, 0, 3.25); return s
def pollari_r(): s = Set('pollari_r'); b = MB(); b.lathe([(.22, -.05), (.20, .06), (.15, .14), (.14, .42), (.22, .50), (.22, .58), (.12, .64), (0, .65)], 'iron', 12); b.tube([(.17 * math.cos(a), .17 * math.sin(a), .2 + .012 * a) for a in np.linspace(0, 12.5, 20)], .025, 'burlap', 5); s.put(b, 'a', 'fixed', 'steel', [box(0, 0, .3, .17, .17, .33)]); return s
def karryt():
    """Two-wheeled handcart with baskets of lemons and tomatoes."""
    s = Set('karryt'); b = MB(); ybox(b, -.95, .95, -.55, .55, .62, .68, 'gblue'); [ybox(b, -.95, .95, sy * .55 - .02, sy * .55 + .02, .68, .92, 'gblue') for sy in (-1, 1)]; [ybox(b, sx * .95 - .02, sx * .95 + .02, -.55, .55, .68, .92, 'gblue') for sx in (-1, 1)]; [b.tube([(-.9, sy * .45, .60), (-2.0, sy * .38, .72)], .035, 'gbrown', 6) for sy in (-1, 1)]; b.box((-1.2, .42, .3), (.07, .07, .62), 'gbrown', ch=0)
    for sy in (-1, 1): M = T(.2, sy * .68, .48, rx=90); b.tube([(.46 * math.cos(a), .46 * math.sin(a), 0) for a in np.linspace(0, 6.2832, 19)], .035, 'gbrown', 6, False, M=M); [b.tube([(0, 0, 0), (.45 * math.cos(a), .45 * math.sin(a), 0)], .02, 'gred', 5, False, M=M) for a in np.linspace(0, 6.2832, 9)[:-1]]; b.lathe([(.07, -.06), (.07, .06), (0, .06)], 'iron', 8, M)
    [kori(b, x, y, .68, .25, .24, k) for x, y, k in ((-.62, .22, 'orangef'), (-.62, -.26, 's0'), (-.05, .24, 's2'), (-.02, -.25, 'orangef'), (.55, 0, 's1'))]; s.put(b, 'a', 'panel', 'wood', [box(0, 0, .76, .95, .56, .16), box(.2, 0, .48, .1, .7, .1), *[box(.2, sy * .68, .48, .42, .04, .42) for sy in (-1, 1)]], hp=40); return s
def lipputanko():
    """Flag pole on a white stepped foot."""
    s = Set('lipputanko'); b = MB(); b.lathe([(.075, 0), (.07, 1), (.04, 8.4), (0, 8.42)], 'gwhitew', 10); b.lathe([(0, 8.4), (.07, 8.45), (.09, 8.52), (.07, 8.6), (0, 8.64)], 'brass', 12); b.tube([(.075, 0, .9), (.06, 0, 8.3)], .006, 'burlap', 4); [b.lathe([(r, z0), (r, z1 - .03), (r - .03, z1), (0, z1)], W_, 12) for r, z0, z1 in ((.62, -.35, .18), (.40, .18, .36))]; s.put(b, 'p', 'fixed', 'stone', [box(0, 0, 4, .06, .06, 4.4), box(0, 0, 0, .52, .52, .18), box(0, 0, .27, .34, .34, .09)]); s.mark('flag', 0, 0, 8.2); return s
def aurinkokatos():
    """Awning of white canvas on four blue poles, for the tables on the quay."""
    s = Set('aurinkokatos'); b = MB(); P = [(x, y, 2.5 if y > 0 else 2.2) for x in (-1.9, 1.9) for y in (-1.3, 1.3)]; [b.tube([(x, y, -.1), (x, y, z)], .04, 'gblue', 7) for x, y, z in P]; [b.tube([(-1.9, y, z), (1.9, y, z)], .03, 'gblue', 6) for y, z in ((-1.3, 2.2), (1.3, 2.5))]; s.put(b, 'p', 'panel', 'wood', [box(x, y, z / 2, .045, .045, z / 2) for x, y, z in P], hp=30); b = MB(); n, m = 6, 4; g = lambda i, j: (-2.05 + 4.1 * i / n, -1.5 + 3.0 * j / m, 2.17 + .39 * j / m - .10 * math.sin(math.pi * j / m) * (.6 + .4 * math.sin(math.pi * i / n)))
    for i in range(n):
        for j in range(m): Q = [g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)]; k = 'linen' if i % 2 else 'cloth'; quad(b, Q, k, None, None, 9); quad(b, Q[::-1], k, None, None, 9)
        for sg in (0,): a, e = g(i, 0), g(i + 1, 0); k = 'linen' if i % 2 else 'cloth'; Q = [(a[0], a[1] - .02, a[2] - .24), (e[0], e[1] - .02, e[2] - .24), e, a]; quad(b, Q, k, None, None, 9); quad(b, Q[::-1], k, None, None, 9)
    s.put(b, 'v', 'window', 'canvas', [box(0, 0, 2.36, 2.0, 1.45, .12)], ghost=True, hp=10); return s
MORE = [ranta_a, ranta_p, ranta_s, aallonmurtaja, karki, kaari_1, kaari_2, kaari_3, kaari_4, portaat_1, portaat_2, portaat_3, portaat_4, poski_, kiila_1, kiila_2, kiila_3, kiila_4, reuna_a, reuna_b, talo_ga, talo_gb, tupa_r, holvit, tulli_r, kahvio, kirkko_r, mylly_r, mylly_rb, kaiki_a, kaiki_b, soutuvene, pukkivene, kahvipoyta, lahde, kaivo_r, pyykki_r, verkkoteline, ruukut_r, iso_ruukku, tinarivi, kalalaatikot, penkki_r, lyhtypylvas, pollari_r, karryt, lipputanko, aurinkokatos]
if __name__ == '__main__': main('rodos', TOWN + MORE)
