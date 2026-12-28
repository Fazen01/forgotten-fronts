"""The steel works by the Volga, third part: the gate, the pipe bridge over the ravine, the mouth of the drain, steps of logs, slag, barricades.
Run: FF_SUMMER=1 tools/blender/build.sh teras3.py kuilu"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from teras2 import *
# ------------------------------------------------------------------ the gate: letters cut out of iron on an arch
GLYPH = {'С': [[(.9, .82), (.7, .98), (.3, .98), (.08, .75), (.08, .25), (.3, .02), (.7, .02), (.9, .18)]], 'Т': [[(0, .97), (1, .97)], [(.5, .97), (.5, 0)]], 'А': [[(.02, 0), (.5, 1), (.98, 0)], [(.2, .34), (.8, .34)]], 'Л': [[(0, .02), (.16, .06), (.3, .98), (.92, .98), (.92, 0)]], 'Ь': [[(.12, 1), (.12, .03), (.62, .03), (.84, .15), (.84, .42), (.62, .55), (.12, .55)]]}
def portti_():
    s = Set('tehdasportti'); b = MB(); B = []; X = 4.6; q = random.Random(2)
    for sx in (-1, 1): b.box((sx * X, 0, 2.4), (1.1, 1.1, 5.4), 'palob', ch=.0); [b.box((sx * X, 0, z), (1.3, 1.3, .2), 'concrete', ch=.03) for z in (.35, 4.3, 5.15)]; b.lathe([(.0, 0), (.36, .02), (.42, .3), (.3, .62), (0, .74)], 'concrete', 12, M=T(sx * X, 0, 5.24)); B.append(box(sx * X, 0, 2.4, .56, .56, 2.75))
    s.put(b, 'p', 'fixed', 'brick', B); b = MB(); n = 14; arc = lambda t, d: (-X + .5 + (2 * X - 1) * t, 4.55 + d + 1.15 * math.sin(math.pi * t)); [[strut(b, (arc(i / n, d)[0], y, arc(i / n, d)[1]), (arc((i + 1) / n, d)[0], y, arc((i + 1) / n, d)[1]), .07, .09, 'rust') for i in range(n)] for d in (0, 1.15) for y in (0,)]; [strut(b, (arc(i / n, 0)[0], 0, arc(i / n, 0)[1]), (arc(i / n, 1.15)[0], 0, arc(i / n, 1.15)[1]), .04, .04, 'rust') for i in (0, 2, 12, 14)]
    for i, ch in enumerate('СТАЛЬ'):
        t = .24 + i * .13; (x, z), (x2, z2) = arc(t - .02, .1), arc(t + .02, .1); a = math.degrees(math.atan2(z2 - z, x2 - x)); (x, z) = arc(t, .1); M = T(x, -.06, z, 0, -a - (9 if i == 3 else 0), 0) @ T(-.34, 0, 0)
        for path in GLYPH[ch]: [strut(b, (p[0] * .68, 0, p[1] * .92 - (.12 if i == 3 else 0)), (r[0] * .68, 0, r[1] * .92 - (.12 if i == 3 else 0)), .05, .14, 'tinyel', M) for p, r in zip(path, path[1:])]
    s.put(b, 'a', 'fixed', 'steel', [box(0, 0, 5.7, X, .05, .5)], ghost=True)
    for i, (sx, an) in enumerate(((-1, 72), (1, -118))):  # two leaves of iron bars, one hangs crooked
        b = MB(); A = T(sx * (X - .6), -.1, 0, 0, 3 if sx > 0 else 0, an if sx < 0 else an + 180) if sx < 0 else T(X - .6, -.1, 0, 0, 0, 180 - 62); w = 3.8; [strut(b, (.03, 0, z), (w, 0, z), .05, .08, 'iron', A) for z in (.25, 1.5, 2.9)]; [strut(b, (.05 + k * (w - .1) / 14, 0, .12), (.05 + k * (w - .1) / 14, 0, 3.15 + .35 * math.sin(math.pi * k / 14)), .035, .035, 'iron', A) for k in range(15) if (k + i * 3) % 11 != 5]; b.box((w / 2, 0, .8), (w - .1, .012, 1.1), 'rust', M=A); s.put(b, f'l{i}', 'fixed', 'steel', [mbox(A, (w / 2, 0, .8), (w / 2, .04, .6)), mbox(A, (w / 2, 0, 2.9), (w / 2, .04, .05))])
    return s
# ------------------------------------------------------------------ pipe bridge: twelve metres, set one behind the other
def putkisilta(name, burst):
    """Two pipes as thick as a barrel on iron trestles, with a walkway of planks between them. z = 0 is the walkway."""
    s = Set(name, ground=False); q = random.Random(5 + burst); b = MB(); H, r = 6.0, .55; B = []
    for sy in (-1, 1):
        y = sy * 1.35; b.tube([(-H, y, -.1), (0 if not (burst and sy < 0) else -1.6, y, -.1), (H if not (burst and sy < 0) else -1.5, y, -.1)], r, 'putki', 16); [b.lathe([(r, -.06), (r + .12, -.06), (r + .12, .06), (r, .06)], 'rust', 16, M=T(x, y, -.1) @ T(ry=90)) for x in (-5.9, -2.0, 2.0, 5.9) if not (burst and sy < 0 and x > -2)]
        if burst and sy < 0: b.tube([(2.4, y, -.1), (H, y, -.1)], r, 'putki', 16); b.tube([(-1.4, y - .1, -.3), (1.0, y - .4, -1.5), (2.0, y - .6, -2.4)], [r, r, r * .96], 'putki', 14); [b.lathe([(r - .06, .0), (r - .02, 0), (r - .02, .5), (r - .06, .5), (r - .06, 0)], 'char', 14, M=T(x, y, -.1) @ T(ry=90)) for x in (-1.52, 2.4)]
        B.append(box(0 if not (burst and sy < 0) else -3.75, y, -.1, H if not (burst and sy < 0) else 2.25, r * .92, r * .92)); burst and sy < 0 and B.append(box(4.2, y, -.1, 1.8, r * .92, r * .92))
    s.put(b, 'p', 'fixed', 'steel', B); b = MB(); n = 40; [b.box((-H + (i + .5) * 2 * H / n, 0, -.03 + q.uniform(-.006, .006)), (2 * H / n - .02, 1.62, .05), q.choice(('planks', 'oldcut')), (0, q.uniform(-1.4, 1.4), q.uniform(-1, 1)), grain=1) for i in range(n) if i not in ((13, 27) if burst else (31,))]; [strut(b, (-H, sy * .6, -.12), (H, sy * .6, -.12), .08, .14, 'rust') for sy in (-1, 1)]; s.put(b, 'w', 'fixed', 'wood', [box(0, 0, -.08, H, .82, .08)])
    b = MB(); [b.tube([(x, sy * 1.98, -.1), (x, sy * 1.98, 1.05)], .024, 'rust', 5, caps=False) for x in np.linspace(-H + .3, H - .3, 7) for sy in (-1, 1) if not (burst and sy < 0 and abs(x) < 2.5)]; [b.tube([(x0, sy * 1.98, z), (x1, sy * 1.98, z)], .022, 'rust', 5, caps=False) for sy in (-1, 1) for x0, x1 in ([(-H, H)] if not (burst and sy < 0) else [(-H, -2.4), (2.4, H)]) for z in (.62, 1.05)]; s.put(b, 'r', 'fixed', 'steel', [box((x0 + x1) / 2, sy * 1.98, z, (x1 - x0) / 2, .025, .03) for sy in (-1, 1) for x0, x1 in ([(-H, H)] if not (burst and sy < 0) else [(-H, -2.4), (2.4, H)]) for z in (.62, 1.05)])
    return s
def pukki():
    """Trestle under the pipe bridge, fourteen metres high; what is too long stands in the ground."""
    s = Set('putkipukki', ground=False); b = MB(); L = 14.0; [lattice(b, (0, sy * 2.6, -L), (0, sy * 1.25, -.66), .4, .3, 12, bar=.05) for sy in (-1, 1)]; [strut(b, (0, -1.25 - 1.35 * u, -.66 - (L - .66) * u), (0, 1.25 + 1.35 * v, -.66 - (L - .66) * v), .07, .07, 'rust') for u, v in ((.02, .24), (.24, .02), (.26, .5), (.5, .26), (.52, .76), (.76, .52))]; b.box((0, 0, -.72), (.4, 3.9, .2), 'rust', grain=1); s.put(b, 't', 'fixed', 'steel', [mbox(along((0, sy * 2.6, -L), (0, sy * 1.25, -.66)), (L / 2, 0, 0), (L / 2, .18, .2)) for sy in (-1, 1)] + [box(0, 0, -.72, .2, 1.95, .1)]); return s
def viemari():
    """Mouth of the big drain in the side of the ravine; the drain comes from -x, its floor 2.7 m under the ground up there. Wing walls hold the earth."""
    s = Set('viemari', ground=False); b = MB(); B = []; n = 14; h0 = KF
    P = [(-KW * math.cos(math.pi * i / 10), -1.15 + .72 * math.sin(math.pi * i / 10)) for i in range(11)]; W = 3.6; top = .55; x = .3
    o = [(x, y, z) for y, z in P] + [(x, KW, h0 - .8), (x, W, h0 - .8), (x, W, top), (x, -W, top), (x, -W, h0 - .8), (x, -KW, h0 - .8)]; b.add([(x, -W, h0 - .8), (x, -KW, h0 - .8), (x, -KW, top), (x, -W, top)], [(0, 1, 2, 3)], [[(-W, 0), (-KW, 0), (-KW, 3), (-W, 3)]], 'concrete'); b.add([(x, KW, h0 - .8), (x, W, h0 - .8), (x, W, top), (x, KW, top)], [(0, 1, 2, 3)], [[(KW, 0), (W, 0), (W, 3), (KW, 3)]], 'concrete')
    for (y0, z0), (y1, z1) in zip(P, P[1:]): b.add([(x, y0, z0), (x, y1, z1), (x, y1, top), (x, y0, top)], [(0, 1, 2, 3)], [[(y0, z0), (y1, z1), (y1, top), (y0, top)]], 'concrete')
    b.box((x - .2, 0, top + .06), (.62, 2 * W + .1, .22), 'concrete', ch=.03); [b.add([(x, sy * KW, h0 - .3), (-.35, sy * KW, h0 - .3), (-.35, sy * KW, -1.15), (x, sy * KW, -1.15)][::sy], [(0, 1, 2, 3)], [[(0, 0), (.6, 0), (.6, 1.5), (0, 1.5)]], 'concrete') for sy in (-1, 1)]; v = [(xx, y, z) for xx in (-.35, x) for y, z in P]; b.add(v, [(i, i + 1, 12 + i, 11 + i)[::-1] for i in range(10)], [[(v[k][0], v[k][1]) for k in (i, i + 1, 12 + i, 11 + i)[::-1]] for i in range(10)], 'concrete')
    for sy in (-1, 1):  # the wings fall with the slope
        a0, a1 = (x - .02, sy * (W - .15)), (x + 3.4, sy * (W + .9)); M = along((*a0, 0), (*a1, 0)); L = math.dist(a0, a1); f = [(0, h0 - 1.2), (L, h0 - 1.2), (L, h0 + .2), (0, top)]; [b.add([(p[0], y, p[1]) for p in (f if y < 0 else f[::-1])], [(0, 1, 2, 3)], [[(p[0], p[1]) for p in (f if y < 0 else f[::-1])]], 'concrete', M=M) for y in (-.16, .16)]; b.add([(0, -.16, top), (L, -.16, h0 + .2), (L, .16, h0 + .2), (0, .16, top)], [(0, 1, 2, 3)], [[(0, 0), (L, 0), (L, .3), (0, .3)]], 'concrete', M=M); b.add([(L, -.16, h0 - 1.2), (L, .16, h0 - 1.2), (L, .16, h0 + .2), (L, -.16, h0 + .2)], [(0, 1, 2, 3)], [[(0, 0), (.3, 0), (.3, 1.4), (0, 1.4)]], 'concrete', M=M); B += [mbox(M, (L * (k + .5) / 3, 0, (h0 - 1.2 + top + (h0 + .2 - top) * (k + .5) / 3) / 2), (L / 6, .16, (top + (h0 + .2 - top) * (k + .5) / 3 - h0 + 1.2) / 2)) for k in range(3)]
    B += [box(x - .3, sy * (KW + W) / 2, (h0 - .8 + top) / 2, .3, (W - KW) / 2, (top - h0 + .8) / 2) for sy in (-1, 1)] + [box(x - .3, 0, .05, .3, KW, .5)]; s.put(b, 'w', 'fixed', 'concrete', B)
    b = MB(); [b.tube([(x + .06, y, -.52), (x + .06 + (.5 if y > .3 else 0), y + (.3 if y > .3 else 0), -1.6), (x + .06 + (.9 if y > .3 else 0), y + (.5 if y > .3 else 0), KF + .1 if y < -.6 else -1.9)], .03, 'rust', 5) for y in (-1.05, -.75, .5, .85, 1.1)]; s.put(b, 'g', 'fixed', 'steel', [box(x + .06, -.95, -1.5, .04, .22, 1.0)]); return s
def askelmat():
    """Steps of logs on a path up the bank, four metres long; it lies on the slope and only shows where to walk."""
    s = Set('askelmat', ground=False); b = MB(); q = random.Random(3)
    for i in range(9): x = -1.8 + i * .45; b.tube([(x + q.uniform(-.03, .03), -.95, .05), (x + q.uniform(-.03, .03), .95, .05 + q.uniform(-.01, .02))], .075, 'oldlog', 7, endmat='cutwood'); [b.tube([(x - .08, sy * .8, -.25), (x - .08, sy * .8, .14)], .03, 'oldlog', 5, endmat='cutwood') for sy in (-1, 1)]
    s.put(b, 's', 'fixed', 'wood', [box(0, 0, -.05, 2, .95, .06)], ghost=True); return s
def kuona(name, seed, S):
    """Lumps of slag, sharp and porous, violet black with rust on them."""
    s = Set(name); b = MB(); B = []; q = random.Random(seed)
    for x, y, r, sc in S: rock(b, (x, y, r * .45), r, q.randrange(999), sc, 'slag', 11, 7); B.append(box(x, y, r * .4, r * sc[0] * .72, r * sc[1] * .72, r * sc[2] * .74))
    for _ in range(12): a, d = q.uniform(0, 6.28), q.uniform(.8, 1.5) * max(o[2] for o in S); rock(b, (S[0][0] + math.cos(a) * d, S[0][1] + math.sin(a) * d, .06), q.uniform(.1, .24), q.randrange(999), (1, 1, .7), 'slag', 6, 4)
    s.put(b, 'k', 'fixed', 'rock', B); return s
def esterivi():
    """Barricade across a works road: wagon wheels, girders, a tipped tub, sandbags."""
    s = Set('teras_barrikadi'); b = MB(); q = random.Random(21); B = []
    for i, x in enumerate((-2.4, -1.3, 1.5, 2.5)): M = T(x, q.uniform(-.2, .2), .5) @ T(rx=q.uniform(-14, 14), rz=q.uniform(-24, 24)); b.lathe([(0, -.06), (.12, -.07), (.14, -.03), (.36, -.02), (.42, -.07), (.5, -.07), (.5, .07), (.42, .07), (.36, .03), (.14, .04), (.12, .08), (0, .08)], 'rust', 18, M=M @ T(rx=90))
    [ibeam(b, p, r, .3, .26, .028) for p, r in (((-3.2, .35, .15), (3.1, .2, .15)), ((-3.0, -.25, .42), (2.6, -.1, 1.05)), ((-1.8, .1, 1.05), (3.2, .3, .5)))]; K = T(.1, .25, .62, 78, 0, 12); b.lathe([(0, -.62), (.5, -.58), (.72, -.2), (.78, .55), (.86, .56), (.86, .64), (.72, .64), (.66, -.18), (0, -.5)], 'slagpot', 16, M=K); s.put(b, 'b', 'fixed', 'steel', [box(0, 0, .42, 3.1, .42, .44), box(.1, .2, .95, 1.5, .35, .2)]); return s
def kuilu(): return [portti_(), putkisilta('putkisilta', False), putkisilta('putkisilta_b', True), pukki(), viemari(), askelmat(), kuona('kuona_a', 4, [(0, 0, 1.15, (1.1, .8, .8)), (1.1, .5, .6, (1, 1, .9))]), kuona('kuona_b', 8, [(0, 0, .7, (1.2, .9, .8))]), kuona('kuona_c', 12, [(0, 0, 1.7, (.9, .8, 1.0)), (-1.3, .6, .9, (1, .9, .8)), (1.2, -.7, .7, (1, 1, .9))]), esterivi()]
TERAS3 = [kuilu]
if __name__ == '__main__': main('teras3', TERAS3)
