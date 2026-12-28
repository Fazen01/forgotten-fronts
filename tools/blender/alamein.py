"""El Alamein: the white railway halt with its water tower and goods shed, tanks and lorries of wood and cloth, what marks a minefield, the crane and the cut stone of the quarry, two camps. Run: FF_SUMMER=1 tools/blender/build.sh alamein.py pysakki_al ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wadi import *
from leiri import tarp, guy, cot
from forts import bag
from wadileiri import flimsy, case, lamp as headlamp
WHITE_, OCHRE, STONE, TRIM = 'limew', 'limeo', 'whitestone', 'greentrim'
def one(name, b, mat, boxes, hp=None, kind='panel', ghost=False, ground=True): s = Set(name, ground=ground); s.put(b, 'a', kind, mat, boxes, hp=hp, ghost=ghost); return s
# ------------------------------------------------------------------ letters made of straight strokes
STROKES = {'E': [(0, 0, 0, 1), (0, 1, .6, 1), (0, .5, .5, .5), (0, 0, .6, 0)], 'L': [(0, 0, 0, 1), (0, 0, .6, 0)], 'A': [(0, 0, .35, 1), (.35, 1, .7, 0), (.13, .36, .57, .36)], 'M': [(0, 0, 0, 1), (0, 1, .4, .35), (.4, .35, .8, 1), (.8, 1, .8, 0)], 'I': [(0, 0, 0, 1)], 'N': [(0, 0, 0, 1), (0, 1, .62, 0), (.62, 0, .62, 1)], 'S': [(.6, .88, .45, 1), (.45, 1, .15, 1), (.15, 1, 0, .86), (0, .86, 0, .66), (0, .66, .15, .52), (.15, .52, .45, .48), (.45, .48, .6, .34), (.6, .34, .6, .14), (.6, .14, .45, 0), (.45, 0, .15, 0), (.15, 0, 0, .12)], 'T': [(.35, 0, .35, 1), (0, 1, .7, 1)], 'H': [(0, 0, 0, 1), (.62, 0, .62, 1), (0, .5, .62, .5)], 'W': [(0, 1, .22, 0), (.22, 0, .44, .7), (.44, .7, .66, 0), (.66, 0, .88, 1)], 'R': [(0, 0, 0, 1), (0, 1, .45, 1), (.45, 1, .6, .87), (.6, .87, .6, .64), (.6, .64, .45, .5), (.45, .5, 0, .5), (.3, .5, .62, 0)]}
def letters(b, text, M, h, mat='black_', t=.16, gap=.30, thick=.006):
    """Text standing upright in the frame M (x to the right, z up, seen from -y), centred."""
    W = {c: max(max(q[0], q[2]) for q in STROKES[c]) for c in text if c != ' '}; L = sum((W[c] if c != ' ' else .35) + gap for c in text) - gap; x = -L / 2
    for c in text:
        for i, (x0, z0, x1, z1) in enumerate(STROKES.get(c, ())):
            p, q = ((x + x0) * h, (z0 - .5) * h * (1 - t)), ((x + x1) * h, (z1 - .5) * h * (1 - t)); l = math.hypot(q[0] - p[0], q[1] - p[1]) + t * h; b.box(((p[0] + q[0]) / 2, -thick / 2 - .0002 * i, (p[1] + q[1]) / 2), (l, thick, t * h), mat, (0, -math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])), 0), ch=0, grain=0, M=M)
        x += (W[c] if c != ' ' else .35) + gap
def shutters(s, id, M, x, w, z0, z1, th, open_=(165, 150), mat=TRIM):
    """Two louvred shutters and a white frame round a window that has lost its glass."""
    b = MB(); ybox(b, x - w / 2 - .10, x + w / 2 + .10, -th / 2 - .05, -th / 2 + .02, z0 - .10, z0 - .02, STONE, M, ch=.01); [b.box((x + sg * (w / 2 - .02), .02, (z0 + z1) / 2), (.05, .08, z1 - z0), mat, ch=0, M=M) for sg in (-1, 1)]; b.box((x, .02, z1 - .025), (w, .08, .05), mat, ch=0, M=M); b.box((x, .02, (z0 + z1) / 2), (.045, .05, z1 - z0), mat, ch=0, M=M); b.box((x, .02, z0 + (z1 - z0) * .66), (w, .045, .04), mat, ch=0, M=M); s.put(b, id, 'window', 'wood', [mbox(M, (x, 0, (z0 + z1) / 2), (w / 2, .05, (z1 - z0) / 2))], ghost=True, hp=10)
    for i, sg in enumerate((-1, 1)):
        b = MB(); H, ww = z1 - z0 - .02, w / 2 - .01; L = M @ T(x + sg * (w / 2 + .01), -th / 2 - .03, z0 + H / 2 + .01) @ T(rz=sg * (180 - open_[i])) @ T(sg * ww / 2, 0, 0); [b.box((k * (ww / 2 - .035), 0, 0), (.07, .035, H), mat, ch=0, M=L) for k in (-1, 1)]; [b.box((0, 0, z), (ww - .1, .035, .08), mat, ch=0, M=L) for z in (-H / 2 + .04, 0, H / 2 - .04)]; n = 5; [b.box((0, 0, sz * (.08 + (H / 2 - .16) * (k + .5) / n)), (ww - .1, .055, .012), mat, (32, 0, 0), ch=0, M=L) for sz in (-1, 1) for k in range(n)]; s.put(b, f'{id}s{i}', 'window', 'wood', [mbox(L, (0, 0, 0), (ww / 2, .03, H / 2))], hp=9)
def gdoor(s, id, M, x, w, h, z0, th, open_=(96, 101), leaves=2, mat=TRIM):
    b = MB(); [b.box((x + sg * (w / 2 - .03), 0, z0 + h / 2), (.07, th * .5, h), mat, ch=0, M=M) for sg in (-1, 1)]; b.box((x, 0, z0 + h - .03), (w, th * .5, .07), mat, ch=0, M=M); s.put(b, id + 'f', 'window', 'wood', [mbox(M, (x + sg * (w / 2 - .03), 0, z0 + h / 2), (.03, th * .25, h / 2)) for sg in (-1, 1)], ghost=True, hp=40)
    for i, sg in enumerate((-1, 1)[:leaves]):
        ww = (w - .16) / leaves; b = MB(); L = M @ T(x + sg * (w / 2 - .06), th * .25, z0) @ T(rz=-sg * open_[i]) @ T(-sg * ww / 2, 0, (h - .1) / 2); H = h - .12; b.box((0, 0, 0), (ww, .035, H), mat, ch=0, grain=2, M=L); [b.box((0, y, z), (ww - .02, .025, .10), mat, ch=0, grain=0, M=L) for y in (-.028, .028) for z in (-H / 2 + .1, 0, H / 2 - .1)]; [b.box((sx * (ww / 2 - .05), y, 0), (.09, .024, H - .02), mat, ch=0, grain=2, M=L) for y in (-.028, .028) for sx in (-1, 1)]; b.lathe([(0, 0), (.012, .0), (.012, .05), (.03, .06), (.026, .085), (0, .09)], 'brass', 8, M=L @ T(-sg * (ww / 2 - .08), -.04, 0, rx=90)); s.put(b, f'{id}{i}', 'door', 'wood', [mbox(L, (0, 0, 0), (ww / 2, .045, H / 2))], hp=40)
# ------------------------------------------------------------------ the halt (the rails are to the north, the yard to the south)
def pysakki_al():
    """The halt: a hall in the middle, a room on each side, an arcade towards the yard and a deep eave towards the platform; one storey more in the west, and stairs outside up to the roof."""
    s = town('pysakki_al'); W, D, th, F, Z = 15.0, 6.6, .42, .36, 4.0; AD = 2.6; o = Shell(s, W, D, th, 2.1); x0, x1, y0, y1 = inner(o); g = (F + .95, F + 2.25); out = lambda d, x: OCHRE; zs = [F, F + 1.05, Z]; oc, wh = [OCHRE, WHITE_], ['limeg', I]
    w = {'s': [(-6.1, 1.0, *g, {'open': 1}), (-3.7, 1.0, *g, {'open': 1}), (4.0, 1.0, *g, {'open': 1}), (6.3, 1.0, *g, {'open': 1})], 'n': [(-6.0, 1.0, *g, {'open': 1}), (-3.6, 1.0, *g, {'open': 1}), (6.2, 1.0, *g, {'open': 1})], 'o': [(.9, 1.0, *g, {'open': 1})], 'e': [(-1.2, 1.0, *g, {'open': 1})]}; d = {'s': [(0, 1.7, 2.6), (5.1, 1.0, 2.3)], 'n': [(0, 1.7, 2.6), (4.2, 1.0, 2.3)], 'o': [(-1.5, 1.0, 2.3)]}
    for k in 'seno':
        ws = [(o.u(k, q[0]), *q[1:4]) for q in w.get(k, ())]; ds = [(o.u(k, q[0]), *q[1:3]) for q in d.get(k, ())]; wall(s, k + '0', o.F[k], o.L[k], F, Z, ws, ds, oc, wh, th=th, step=2.1, zs=zs, corner=(0, 0), trim=None, frames=False, make=mpanel, mat='brick', core=CO, seed='seno'.index(k) * 5)
        [shutters(s, f'w{k}{i}', o.F[k], q[0], q[1], *g, th, (168, 140 + 9 * (i % 3))) for i, q in enumerate(ws)]; [gdoor(s, f'd{k}{i}', o.F[k], q[0], q[1], q[2], F, th, leaves=2 if q[1] > 1.2 else 1) for i, q in enumerate(ds)]
    for i, (x, dy) in enumerate(((-2.45, 1.3), (2.75, 4.2))): iwl(s, f'i{i}', T(x, y0, rz=90), y1 - y0, F, Z, [(dy, 1.05, 2.3)], I, I, .28, 6 + i, 2.0)
    simpledeck(s, 'fl', o, F, 'slabfl', 5, 2, kind='fixed'); ground(s, W, D, F)
    # the arcade: five arches on square piers, one at each end
    ya = -D / 2 - AD; S = T(-W / 2, ya + .19); n = 5; bay = W / n; aw, ah, rise = 2.1, 3.02, .82
    for i in range(n): c = bay * (i + .5); hole = [(c - aw / 2, c + aw / 2, F - .02, F + ah)]; [mpanel(s, f'ar{i}{k}', S, a, e, F, Z, hole, WHITE_, WHITE_, .38, seed=40 + i * 3 + k, ends=(i == 0 and k == 0, i == n - 1 and k == 1), core=CO) for k, (a, e) in enumerate(((c - bay / 2, c), (c, c + bay / 2)))]; archtop(s, f'aa{i}', S, c, aw, F + ah, rise, .38, WHITE_, WHITE_)
    for sg, M in ((-1, T(-W / 2 + .19, -D / 2, rz=270)), (1, T(W / 2 - .19, ya, rz=90))):
        q0, q1 = (.0, AD - .38) if sg < 0 else (.38, AD); c = (q0 + q1) / 2; hole = [(c - .8, c + .8, F - .02, F + ah)]; mpanel(s, f'ae{sg}', M, q0, q1, F, Z, hole, WHITE_, WHITE_, .38, seed=60 + sg, core=CO); archtop(s, f'ax{sg}', M, c, 1.6, F + ah, .72, .38, WHITE_, WHITE_)
    b = MB(); [b.box((-W / 2 + bay * i, ya + .19, F + 2.12), (bay - aw + .10 if 0 < i < n else (bay - aw) / 2 + .06, .48, .10), STONE, ch=.012, M=T((bay - aw) / 4 * (1 if i == 0 else -1 if i == n else 0))) for i in range(n + 1)]; s.put(b, 'imp', 'window', 'brick', [box(0, ya + .19, F + 2.12, W / 2, .2, .05)], ghost=True, hp=300)
    b = MB(); B = [foot(b, -W / 2 - .04, W / 2 + .04, ya - .04, -D / 2 + .1, F, CO, out=.05, deep=1.4, ledge=.05)]; quad(b, [(-W / 2, ya, F + .004), (W / 2, ya, F + .004), (W / 2, -D / 2 + .1, F + .004), (-W / 2, -D / 2 + .1, F + .004)], 'slabfl', cell=1.2); B += steps(b, T(0, ya - .08), 0, W * .62, F, 1, STONE, run=.36); s.put(b, 'arf', 'fixed', 'rock', B)
    # roof: over the house and the arcade; a walk behind a low wall, a cornice all round
    flat(s, 'r', x0 - .1, x1 + .1, y0 - .1, y1 + .1, Z, 5, 2, ends=(.25, .25)); flat(s, 'ra', -W / 2 + .3, W / 2 - .3, ya + .3, -D / 2 + .32, Z, 5, 1, skip=True)
    U, UW, UD, ZU = Z, 4.9, 5.2, 6.95; ux = -W / 2 + UW / 2; uy = D / 2 - UD / 2; ys, nst, R = ya + .4, 20, .285; ye = ys + nst * R; land = 1.5
    for k, M, L in (('s', T(-W / 2, ya), W), ('e', T(W / 2, ya, rz=90), D + AD), ('n', T(W / 2, D / 2, rz=180), W), ('o', T(-W / 2, D / 2, rz=270), D + AD)):
        spans = [(0, ye - ya), (ye + land - ya, L)] if k == 'e' else [(0, W - UW)] if k == 'n' else [(UD, L)] if k == 'o' else [(0, L)]; b = MB(); quads = ((-.14, .0, -.14), (-.14, .14, 0)); B = []
        for a, e in [(0, L)]: b.box(((a + e) / 2, -.07, Z - .02), (e - a + .28, .30, .16), STONE, ch=.02, grain=0, M=M); b.box(((a + e) / 2, -.03, Z - .16), (e - a + .12, .16, .12), STONE, ch=.015, grain=0, M=M); B.append(mbox(M, ((a + e) / 2, -.07, Z - .07), ((e - a) / 2 + .14, .15, .13)))
        s.put(b, 'co' + k, 'window', 'brick', B, hp=260); [para(s, f'pa{k}{i}', M, a, e, Z + .06, .82, .30, y=.15, step=1.9) for i, (a, e) in enumerate(spans) if e - a > .3]
    b = MB(); K = T(W / 2 + .78, 0); massive(s, 'st', W / 2 + .80, ys, 1.4, Z + .05, nst, R, land, low=-1.4, mat=WHITE_); s.mark('roof', W / 2 + .8, ys - .8, 0)
    para(s, 'sp', T(W / 2 + 1.36, ye, rz=90), 0, land, Z + .05, .82, .26)
    # the upper room in the west with windows on all sides, and a flat roof
    u = Shell(s, UW, UD, .36, 2.0); gu = (U + .95, U + 2.05)
    with s.at(T(ux, uy), 'u'):
        wu = {'s': [(-.9, 1.1, *gu, {'open': 1})], 'o': [(-1.1, 1.1, *gu, {'open': 1}), (1.1, 1.1, *gu, {'open': 1})], 'n': [(-1.1, 1.1, *gu, {'open': 1}), (1.1, 1.1, *gu, {'open': 1})], 'e': [(1.2, 1.1, *gu, {'open': 1})]}; du = {'e': [(-1.2, 1.05, 2.2)]}
        u.storey(1, U + .02, ZU, WHITE_, I, wu, du, 9, core=CO, make=mpanel); [shutters(s, f'w{k}{i}', u.F[k], u.u(k, q[0]), q[1], *gu, .36, (164, 146)) for k in wu for i, q in enumerate(wu[k])]; gdoor(s, 'de', u.F['e'], u.u('e', -1.2), 1.05, 2.2, U + .02, .36, leaves=1)
        a0, a1, b0, b1 = inner(u); flat(s, 'r', a0 - .08, a1 + .08, b0 - .08, b1 + .08, ZU, 2, 2, ends=(.4, .4)); b = MB(); [b.box((0, sy * (UD / 2 + .02), ZU), (UW + .36, .28, .15), STONE, ch=.02, grain=0) for sy in (-1, 1)]; [b.box((sx * (UW / 2 + .02), 0, ZU), (.28, UD + .08, .15), STONE, ch=.02, grain=1) for sx in (-1, 1)]; s.put(b, 'co', 'window', 'brick', [box(0, 0, ZU, UW / 2 + .15, UD / 2 + .15, .07)], ghost=True, hp=260); [para(s, f'p{k}', u.F[k], 0, u.L[k], ZU + .06, .34, .26) for k in 'seno']
        b = MB(); b.box((.2, 1.35, U + .77), (1.9, .75, .05), 'furniture', ch=.008); [b.box((.2 + sx * .85, 1.35 + sy * .3, U + .37), (.07, .07, .75), 'furniture') for sx in (-1, 1) for sy in (-1, 1)]; b.box((.55, 1.45, U + .86), (.34, .24, .14), 'darkwood', ch=.01); b.tube([(.46, 1.45, U + .93), (.46, 1.45, U + 1.0), (.64, 1.45, U + 1.0)], .012, 'brass', 5); s.put(b, 'ta', 'panel', 'wood', [box(.2, 1.35, U + .4, .95, .38, .4)], inner=True, hp=22)
    # a roof of boards over the platform, on brackets
    b = MB(); N = T(W / 2, D / 2, rz=180); [strut(b, (x, 0, Z - 1.55), (x, -1.75, Z - .62), .09, .11, TRIM, N) for x in (.6, 3.9, 6.2, 8.8, 11.1, 14.4)]; [strut(b, (x, .02, Z - .55), (x, -2.35, Z - .55), .09, .11, TRIM, N) for x in (.6, 3.9, 6.2, 8.8, 11.1, 14.4)]; s.put(b, 'br', 'beam', 'wood', [mbox(N, (x, -1.1, Z - .6), (.05, 1.1, .08)) for x in (.6, 3.9, 6.2, 8.8, 11.1, 14.4)], ghost=True, hp=70)
    for i in range(5):
        b = MB(); a, e = 3 * i - .15 * (i == 0), 3 * i + 3 + .15 * (i == 4); quad(b, [(a, -2.5, Z - .56), (e, -2.5, Z - .56), (e, .03, Z - .36), (a, .03, Z - .36)], 'planks', N, cell=1.2); quad(b, [(a, .03, Z - .40), (e, .03, Z - .40), (e, -2.5, Z - .60), (a, -2.5, Z - .60)], 'planks', N, cell=1.2); m = round((e - a) / .2); [b.prism([(-.1, 0), (.1, 0), (.1, -.14), (0, -.24), (-.1, -.14)], .025, WHITE_, N @ T(a + (e - a) * (k + .5) / m, -2.51, Z - .56, rz=90)) for k in range(m)]; s.put(b, f'pr{i}', 'roof', 'wood', [mbox(N @ T((a + e) / 2, -1.24, Z - .48, rx=4.4), (0, 0, 0), ((e - a) / 2, 1.27, .03))], hp=45)
    # name of the halt over the platform and on the upper room; a clock, benches, the counter
    b = MB(); Q = N @ T(W / 2 + .2, -.24, Z - .0); 
    M = T(ux, uy + UD / 2 + .03, U + 2.48, rz=180); b.box((0, .0, 0), (3.7, .06, .52), 'whiteb', ch=.01, M=M); [b.box((0, -.032, sz * .235), (3.6, .012, .03), 'black_', ch=0, M=M) for sz in (-1, 1)]; letters(b, 'EL ALAMEIN', M @ T(0, -.031, 0), .30); s.put(b, 'name', 'window', 'wood', [mbox(M, (0, 0, 0), (1.85, .04, .26))], ghost=True, hp=30)
    b = MB(); C = N @ T(W / 2 + 2.1, -.05, F + 2.75); b.lathe([(.30, .02), (.31, .07), (.27, .10), (.25, .07)], 'brass', 22, M=C @ T(rx=90)); b.lathe([(.26, .069), (0, .07)], 'enamel', 22, M=C @ T(rx=90)); [b.box((math.sin(a) * .205, -.074, math.cos(a) * .205), (.012, .006, .045), 'black_', (0, math.degrees(a), 0), ch=0, M=C) for a in np.linspace(0, 6.283, 13)[:-1]]; b.box((math.sin(.6) * .06, -.078, math.cos(.6) * .06), (.018, .006, .14), 'black_', (0, math.degrees(.6), 0), ch=0, M=C); b.box((math.sin(3.4) * .09, -.081, math.cos(3.4) * .09), (.012, .006, .20), 'black_', (0, math.degrees(3.4), 0), ch=0, M=C); s.put(b, 'clock', 'window', 'glass', [mbox(C, (0, -.05, 0), (.3, .05, .3))], ghost=True, hp=6)
    for i, (x, y, r) in enumerate(((-1.55, -.9, 90), (1.95, .1, 270), (-4.9, D / 2 + .5, 180), (1.9, D / 2 + .5, 180))): b = MB(); from station44 import longbench; longbench(b, T(x, y, F if i < 2 else .02, rz=r), 1.9, TRIM); s.put(b, f'be{i}', 'panel', 'wood', [mbox(T(x, y, F if i < 2 else 0, rz=r), (0, 0, .24), (.95, .2, .24)), mbox(T(x, y, F if i < 2 else 0, rz=r), (0, .24, .7), (.95, .03, .25))], hp=24)
    b = MB(); b.box((x0 + 1.5, -.55, F + .52), (2.6, .55, 1.0), 'furniture', ch=.01); b.box((x0 + 1.5, -.55, F + 1.05), (2.75, .68, .05), 'darkwood', ch=.01); s.put(b, 'cnt', 'panel', 'wood', [box(x0 + 1.5, -.55, F + .53, 1.35, .32, .53)], inner=True, hp=60)
    b = MB(); [case(b, T(x, y, z, rz=r), w_, d_, h_) for x, y, z, r, w_, d_, h_ in ((x1 - .6, y0 + .5, F, 4, .9, .6, .5), (x1 - .62, y0 + .5, F + .5, -8, .8, .55, .42), (x1 - 1.7, y0 + .45, F, 12, .8, .6, .5), (x1 - .5, y1 - 1.7, F, 88, 1.0, .6, .55))]; s.put(b, 'cs', 'panel', 'wood', [box(x1 - .6, y0 + .5, F + .46, .45, .32, .46), box(x1 - 1.7, y0 + .45, F + .25, .42, .32, .25), box(x1 - .5, y1 - 1.7, F + .28, .32, .5, .28)], inner=True, hp=30)
    lyhty(s, .1, .3, F + 2.6, Z - .3); lyhty(s, -5.0, .4, F + 2.6, Z - .3, 'lamp2'); s.mark('door', 0, ya - 1.6, 0); return s
def vesitorni_al():
    """Water tower for the engines: a white round tower with a riveted iron tank on top and a spout over the rails (to the north)."""
    s = town('vesitorni_al'); H = 5.6; b = MB(); b.lathe([(2.15, -1.0), (2.15, .35), (2.02, .42)], STONE, 22); s.put(b, 'foot', 'fixed', 'rock', [mbox(T(rz=a), (0, 0, -.3), (2.12, .88, .7)) for a in (0, 45, 90, 135)])
    for k in range(4):
        b = MB(); arc = (k / 4 + .125, (k + 1) / 4 + .125); b.lathe([(2.0, .40), (1.94, 1.5)], OCHRE, 6, arc=arc); b.lathe([(1.94, 1.5), (1.80, H - .5), (1.84, H - .38), (2.0, H - .22), (2.0, H)], WHITE_, 6, arc=arc); a = rad(90 * k + 90); R_ = T(rz=90 * k + 90)
        for z in (2.4, 4.2): b.box((1.87 - .035 * (z - 2.4), 0, z), (.10, .5, .78), 'dark', ch=0, M=R_); [b.box((1.93 - .035 * (z - 2.4), sy * .30, z), (.10, .10, .98), STONE, ch=.01, M=R_) for sy in (-1, 1)]; [b.box((1.93 - .035 * (z - 2.4), 0, z + sz * .44), (.12, .70, .10), STONE, ch=.01, M=R_) for sz in (-1, 1)]; b.box((1.925 - .035 * (z - 2.4), 0, z), (.03, .04, .78), TRIM, ch=0, M=R_)
        s.put(b, f'w{k}', 'wall', 'brick', [mbox(T(rz=90 * k + 90 + q), (1.35, 0, H / 2 + .2), (.52, .62, H / 2 - .2)) for q in (-30, 0, 30)], hp=420)
    b = MB(); [b.box((0, y, H + .11), (4.6, .16, .22), 'iron', ch=0) for y in (-1.2, 0, 1.2)]; r = 2.3; Z0, Z1 = H + .22, H + 2.75; b.lathe([(0, Z0), (r, Z0), (r, Z0 + .06)], 'tankred', 26); b.lathe([(r, Z0 + .06), (r, Z1)], 'tankred', 26); [b.lathe([(r, z - .05), (r + .025, z - .045), (r + .025, z + .045), (r, z + .05)], 'tankred', 26) for z in (Z0 + .08, (Z0 + Z1) / 2, Z1 - .06)]; [b.box((math.cos(a) * (r + .008), math.sin(a) * (r + .008), (Z0 + Z1) / 2), (.02, .09, Z1 - Z0 - .1), 'tankred', (0, 0, math.degrees(a)), ch=0) for a in np.linspace(.2, 6.483, 9)[:-1]]
    b.lathe([(r + .16, Z1 - .02), (r * .55, Z1 + .52), (.12, Z1 + .84), (0, Z1 + .86)], 'tinblack', 26); b.lathe([(0, Z1 + .02), (r + .16, Z1 - .02)], 'tinblack', 26); s.put(b, 'tank', 'panel', 'steel', [mbox(T(rz=a), (0, 0, (Z0 + Z1) / 2 + .1), (2.25, .92, 1.45)) for a in (0, 45, 90, 135)], hp=900)
    b = MB(); b.tube([(.5, 2.2, Z0 + .3), (.5, 2.75, Z0 + .3), (.5, 2.95, Z0 + .12), (.5, 2.95, 3.6), (.5, 3.1, 3.4), (.5, 4.15, 3.1), (.5, 4.3, 2.9), (.5, 4.3, 2.5)], .085, 'iron', 9); [b.tube([(.5, 1.86, z), (.5, 2.95, z)], .03, 'iron', 6) for z in (4.7, 3.75)]; b.tube([(.5, 2.6, 5.0), (.5, 4.0, 3.2)], .012, 'iron', 4); b.lathe([(.10, 0), (.12, -.10), (.11, -.45)], 'leather', 10, T(.5, 4.3, 2.5)); s.put(b, 'spout', 'panel', 'steel', [box(.5, 3.6, 3.2, .1, .75, .15), box(.5, 2.95, 4.5, .1, .1, 1.3)], ghost=True, hp=160)
    b = MB(); [b.box((sx * .22, -2.42, (Z1 + .1) / 2), (.05, .03, Z1 - .1), 'iron', ch=0) for sx in (-1, 1)]; [b.tube([(-.22, -2.42, .3 + .3 * k), (.22, -2.42, .3 + .3 * k)], .013, 'iron', 5) for k in range(27)]; [b.tube([(sx * .22, -2.42, z), (sx * .22, -1.9, z)], .014, 'iron', 4) for sx in (-1, 1) for z in (1.6, 3.6, 5.3)]; s.put(b, 'lad', 'window', 'steel', [box(0, -2.42, Z1 / 2, .22, .02, Z1 / 2)], ghost=True, hp=80); return s
def vaja_al():
    """Goods shed of the halt: corrugated iron on a timber frame, wide doors on both long sides, a floor as high as a wagon."""
    s = town('vaja_al'); W, D, F, Z, RZ = 9.6, 6.0, .55, 3.3, 4.75; b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, STONE, .05, 1.4, .05)]; quad(b, [(-W / 2, -D / 2, F + .004), (W / 2, -D / 2, F + .004), (W / 2, D / 2, F + .004), (-W / 2, D / 2, F + .004)], 'planks', cell=1.2)
    for sy in (-1, 1): M = T(0, sy * D / 2, rz=0 if sy < 0 else 180); b.box((0, -.62, F - .42), (3.6, 1.2, F + .84), STONE, ch=.03, M=M); B.append(mbox(M, (0, -.62, F - .42), (1.8, .6, F / 2 + .42))); B += [mbox(M @ T(sg * 2.55, -.62, F / 2 - .03, ry=sg * 20.5), (0, 0, -.12), (.84, .6, .12)) for sg in (-1, 1)]; [b.loft([[(sg * 1.79, -1.22, -.5), (sg * 1.79, -.02, -.5), (sg * 1.79, -.02, F), (sg * 1.79, -1.22, F)], [(sg * 3.35, -1.22, -.5), (sg * 3.35, -.02, -.5), (sg * 3.35, -.02, -.02), (sg * 3.35, -1.22, -.02)]][::sg], STONE, True, True, M=M) for sg in (-1, 1)]
    s.put(b, 'base', 'fixed', 'rock', B); k = dict(th=.10, step=1.2, trim=None, corner=(0, 0), frames=False, levels=1, core='wood', hp=26); S_, E_, N_2, O_ = sides(W, D)
    for id, M, L, ds, ws in (('s', S_, W, [(W / 2, 2.8, 2.45)], [(1.5, .9, F + 1.4, F + 2.0), (W - 1.5, .9, F + 1.4, F + 2.0)]), ('n', N_2, W, [(W / 2, 2.8, 2.45)], [(1.5, .9, F + 1.4, F + 2.0)]), ('e', E_, D, [], [(D / 2, 1.0, F + 1.3, F + 2.1)]), ('o', O_, D, [(D - 1.4, 1.0, 2.1)], [])): wall(s, id, M, L, F, Z, ws, ds, 'aaltoe', 'planks', mat='tin', seed='seno'.index(id), **k)
    b = MB(); B = []; X = [-W / 2 + .06 + (W - .12) * i / 4 for i in range(5)]; [(b.box((x, sy * (D / 2 - .13), (F + Z) / 2), (.13, .13, Z - F), 'oldcut', ch=0), B.append(box(x, sy * (D / 2 - .13), (F + Z) / 2, .065, .065, (Z - F) / 2))) for x in X for sy in (-1, 1)]; s.put(b, 'post', 'beam', 'wood', B, hp=150)
    b = MB(); [(strut(b, (x, -D / 2, Z - .08), (x, D / 2, Z - .08), .10, .14, 'oldcut'), [strut(b, (x, sy * (D / 2 + .3), Z - .10), (x, 0, RZ - .10), .08, .12, 'oldcut') for sy in (-1, 1)], strut(b, (x, 0, Z), (x, 0, RZ - .1), .09, .09, 'oldcut')) for x in X]; s.put(b, 'truss', 'beam', 'wood', [box(x, 0, Z - .08, .05, D / 2, .07) for x in X], hp=130)
    for t, (z_, m) in enumerate((('n', 1), ('s', -1))):
        for i in range(4):
            a, e = -W / 2 - .35 + (W + .7) * i / 4, -W / 2 - .35 + (W + .7) * (i + 1) / 4; b = MB(); P = [(a, m * (D / 2 + .45), Z - .16), (e, m * (D / 2 + .45), Z - .16), (e, 0, RZ), (a, 0, RZ)]; P = P if m < 0 else P[::-1]; uv = [(0, a), (0, e), (3.6, e), (3.6, a)] if m < 0 else [(3.6, a), (3.6, e), (0, e), (0, a)]; mt = 'aaltoe' if (i + t) % 3 else 'aalto'; quad(b, P, mt, None, uv, 1.4); quad(b, [(p[0], p[1], p[2] - .03) for p in P[::-1]], mt, None, uv[::-1], 1.4); an = math.degrees(math.atan2(RZ - Z + .16, D / 2 + .45)); s.put(b, f'r{z_}{i}', 'roof', 'steel', [mbox(T((a + e) / 2, m * (D / 4 + .22), (RZ + Z - .16) / 2, rx=-m * an), (0, 0, 0), ((e - a) / 2, (D / 2 + .45) / 2 / math.cos(rad(an)), .03))], hp=30)
    for sg, M in ((-1, O_), (1, E_)): b = MB(); P = [(0, 0, Z - .02), (D, 0, Z - .02), (D / 2, 0, RZ - .05)]; [b.add([(x, y, z) for x, _, z in P], [(0, 1, 2) if y < 0 else (2, 1, 0)], [[(p[0], p[2]) for p in (P if y < 0 else P[::-1])]], 'aaltoe' if y < 0 else 'planks', False, M) for y in (-.03, .03)]; s.put(b, f'g{sg}', 'wall', 'tin', [mbox(M, (D / 2, 0, Z + .5), (D / 4, .04, .5))], hp=30)
    for sy in (-1, 1):  # sliding doors, pushed aside
        for sg in (-1, 1): M = (S_ if sy < 0 else N_2) @ T(W / 2 + sg * (2.12 + .3 * (sg > 0)), -.13, F); b = MB(); b.box((0, 0, 1.22), (1.4, .05, 2.4), 'barnv', ch=0, grain=2, M=M); [b.box((0, -.035, z), (1.4, .03, .14), 'barnv', ch=0, grain=0, M=M) for z in (.2, 2.2)]; strut(b, (-.6, -.035, .3), (.6, -.035, 2.1), .03, .14, 'barnv', M); s.put(b, f'sd{sy}{sg}', 'panel', 'wood', [mbox(M, (0, 0, 1.22), (.7, .05, 1.2))], hp=34)
        b = MB(); M = S_ if sy < 0 else N_2; b.box((W / 2, -.13, F + 2.52), (6.4, .04, .07), 'iron', ch=0, M=M); s.put(b, f'rl{sy}', 'window', 'steel', [mbox(M, (W / 2, -.13, F + 2.52), (3.2, .03, .04))], ghost=True, hp=40)
    b = MB(); q = random.Random(5); [case(b, T(x, y, z, rz=q.uniform(-7, 7)), w_, d_, h_) for x, y, z, w_, d_, h_ in ((-3.9, 1.9, F, 1.1, .8, .7), (-3.85, 1.9, F + .7, .9, .7, .5), (-2.7, 2.1, F, .9, .7, .6), (-3.9, .8, F, 1.0, .7, .6), (3.8, -1.9, F, 1.1, .8, .7), (3.9, -.9, F, .9, .7, .55))]; s.put(b, 'cs', 'panel', 'wood', [box(-3.9, 1.9, F + .6, .55, .42, .6), box(-2.7, 2.1, F + .3, .46, .36, .3), box(-3.9, .8, F + .3, .5, .36, .3), box(3.8, -1.9, F + .35, .55, .42, .35), box(3.9, -.9, F + .28, .46, .36, .28)], hp=40)
    b = MB(); [sack(b, x, y, F, i, .62, .22, 20 * i, lie=i % 2 == 1) for i, (x, y) in enumerate(((3.9, 1.6), (3.4, 2.1), (4.0, 2.3), (2.9, 2.4)))]; s.put(b, 'sk', 'panel', 'canvas', [box(3.5, 2.05, F + .28, .75, .55, .28)], hp=60); s.mark('door', 0, -D / 2 - 2, 0); return s
def kyltti_al():
    """Board with the name of the place, readable from both sides."""
    b = MB(); [b.box((sx * 1.75, 0, 1.25), (.12, .12, 2.7), TRIM, ch=.012) for sx in (-1, 1)]; b.box((0, 0, 2.05), (3.6, .06, .66), 'whiteb', ch=.01); [b.box((0, sy * .034, 2.05 + sz * .30), (3.5, .012, .035), 'black_', ch=0) for sy in (-1, 1) for sz in (-1, 1)]
    for r in (0, 180): letters(b, 'EL ALAMEIN', T(0, 0, 2.05, rz=r) @ T(0, -.031, 0), .36)
    return one('kyltti_al', b, 'wood', [box(0, 0, 2.05, 1.8, .04, .33), *[box(sx * 1.75, 0, 1.1, .06, .06, 1.1) for sx in (-1, 1)]], hp=70)
# ------------------------------------------------------------------ tanks and lorries of wood and cloth
def frame_(b, P, r=.035, mat='lumber'): [strut(b, p, q, r * 2, r * 2, mat) for p, q in P]
def cloth(b, P, mat, sag=.03, nx=4, ny=3, back=True, M=None):
    """Canvas stretched between four corners, hanging in a little."""
    P = [V(p) for p in P]; nn = (P[1] - P[0]).cross(P[3] - P[0]).normalized(); v, uv = [], []
    for j in range(ny + 1):
        for i in range(nx + 1): u, w = i / nx, j / ny; p = (P[0] * (1 - u) + P[1] * u) * (1 - w) + (P[3] * (1 - u) + P[2] * u) * w - nn * sag * 16 * u * (1 - u) * w * (1 - w); v.append(p[:]); uv.append((u * (P[1] - P[0]).length, w * (P[3] - P[0]).length))
    f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; b.add(v, f, [[uv[k] for k in g] for g in f], mat, True, M)
    if back: b.add([(V(p) - nn * .006)[:] for p in v], [g[::-1] for g in f], [[uv[k] for k in g[::-1]] for g in f], mat, True, M)
def valetankki(name, half=False):
    """A tank that is none: laths, painted canvas, wheels drawn with a brush. half: still being built."""
    s = Set(name); W, L = 1.22, 2.65; c, dk = 'dummyc', 'dummyd'; b = MB(); H0, H1 = .92, 1.45
    low = [(sx * W, sy * L, 0) for sx in (-1, 1) for sy in (-1, 1)]; frame_(b, [((sx * W, y, 0), (sx * W, y, H1 if abs(y) < 2.0 else H0)) for sx in (-1, 1) for y in (-L, -.9, .9, L - .15)] + [((sx * W, -L, z), (sx * W, L - .15, z)) for sx in (-1, 1) for z in (.08, H0)] + [((-W, y, z), (W, y, z)) for y, z in ((-L, H0), (L - .15, H0), (-.9, H1), (.9, H1), (-L, .08), (L - .15, .08))] + [((sx * W, -.9, H1), (sx * W, .9, H1)) for sx in (-1, 1)] + [((sx * W, -L, .08), (sx * W, -.9, H0)) for sx in (-1, 1)], .03)
    s.put(b, 'fr', 'panel', 'wood', [box(sx * W, 0, .5, .05, L, .5) for sx in (-1, 1)] + [box(0, sy * L, .5, W, .05, .45) for sy in (-1, 1)], hp=60)
    def side(sx):
        M = T(sx * (W + .035), 0, 0, rz=90 * sx); b = MB(); u = 1 if sx > 0 else -1; cloth(b, [(-L, 0, .05), (L, 0, .05), (L, 0, H0), (-L, 0, H0)], c, .035, 8, 2, M=M)
        for k in range(6): x = -2.05 + .82 * k; b.lathe([(.355, .0), (.36, .006), (.27, .006), (.26, .0)], dk, 18, M=M @ T(x, -.012, .42, rx=90)); b.lathe([(.10, .0), (.10, .006), (0, .006)], dk, 12, M=M @ T(x, -.012, .42, rx=90))
        b.box((0, -.016, .075), (2 * L - .3, .006, .09), dk, ch=0, M=M); b.box((0, -.016, .84), (2 * L - .1, .006, .08), dk, ch=0, M=M); s.put(b, f'sd{sx}', 'panel', 'canvas', [mbox(M, (0, 0, .48), (L, .02, .44))], hp=16)
    side(1); half or side(-1)
    b = MB(); cloth(b, [(-W, -L - .03, .05), (W, -L - .03, .05), (W, -L - .03, H0), (-W, -L - .03, H0)], c, .03); cloth(b, [(W, L - .12, .05), (-W, L - .12, .05), (-W, L - .12, H0), (W, L - .12, H0)], c, .03); s.put(b, 'fa', 'panel', 'canvas', [box(0, sy * L, .48, W, .03, .44) for sy in (-1, 1)], hp=14)
    b = MB(); cloth(b, [(-W, -L, H0 + .03), (W, -L, H0 + .03), (W, -.9, H1 + .03), (-W, -.9, H1 + .03)], c, .04); half or cloth(b, [(-W, .9, H1 + .03), (W, .9, H1 + .03), (W, L - .15, H0 + .03), (-W, L - .15, H0 + .03)], c, .04); cloth(b, [(-W, -.9, H1 + .032), (W, -.9, H1 + .032), (W, .9, H1 + .032), (-W, .9, H1 + .032)], c, .03); [cloth(b, [(sx * (W + .02), -.9 * sx, H0), (sx * (W + .02), .9 * sx, H0), (sx * (W + .02), .9 * sx, H1 + .03), (sx * (W + .02), -.9 * sx, H1 + .03)], c, .02) for sx in ((1,) if half else (-1, 1))]; s.put(b, 'top', 'panel', 'canvas', [box(0, 0, H1 + .02, W, .9, .03), box(0, -1.75, (H0 + H1) / 2 + .02, W, .85, .05)] + ([] if half else [box(0, 1.7, (H0 + H1) / 2 + .02, W, .8, .05)]), hp=16)
    # the turret, and a drainpipe for a gun
    R = [(.62, -.75), (.80, -.2), (.74, .55), (.45, .85), (-.45, .85), (-.74, .55), (-.80, -.2), (-.62, -.75)]; Z0, Z1 = H1 + .05, H1 + .68; b = MB(); [strut(b, (x, y, Z0 - .02), (x * .86, y * .86, Z1 - .02), .045, .045, 'lumber') for x, y in R]; [strut(b, (R[i][0] * k, R[i][1] * k, z), (R[(i + 1) % 8][0] * k, R[(i + 1) % 8][1] * k, z), .045, .045, 'lumber') for i in range(8) for k, z in ((1, Z0), (.86, Z1 - .03))]
    if not half:
        for i in range(8): p, q = R[i], R[(i + 1) % 8]; cloth(b, [(p[0] * 1.03, p[1] * 1.03, Z0), (q[0] * 1.03, q[1] * 1.03, Z0), (q[0] * .89, q[1] * .89, Z1), (p[0] * .89, p[1] * .89, Z1)], c, .012, 2, 2)
        b.add([(x * .89, y * .89, Z1) for x, y in R], [tuple(range(8))], [[(x, y) for x, y in R]], c, False); b.add([(x * .89, y * .89, Z1 - .006) for x, y in R], [tuple(range(8))[::-1]], [[(x, y) for x, y in R[::-1]]], c, False); b.lathe([(.24, 0), (.24, .07), (0, .08)], c, 12, T(-.2, -.1, Z1))
    s.put(b, 'tu', 'panel', 'canvas', [box(0, .05, (Z0 + Z1) / 2, .72, .75, .31)], hp=24); b = MB(); b.tube([(0, .75, Z0 + .34), (.02, 1.7, Z0 + .35), (0, 2.75, Z0 + .31)], .06, dk, 10); b.lathe([(.052, 0), (0, .001)], 'dark', 10, T(0, 2.755, Z0 + .31, rx=-90)); half or s.put(b, 'gun', 'panel', 'wood', [box(0, 1.75, Z0 + .33, .06, 1.0, .06)], ghost=True, hp=9)
    if half: b = MB(); [b.box((1.9 + .16 * (i % 3), -.6 + .02 * i, .05 + .07 * (i // 3)), (.12, 3.0, .05), 'lumber', (0, 0, 3 * math.sin(i * 7)), ch=0, grain=1) for i in range(8)]; s.put(b, 'lm', 'panel', 'wood', [box(2.05, -.55, .11, .28, 1.5, .1)], hp=30); b = MB(); b.tube([(-2.0, -1.2, .16), (-2.1, .8, .16)], .16, c, 10); b.tube([(-2.3, -1.0, .14), (-2.42, .7, .14)], .14, 'tentsand', 10); s.put(b, 'rl', 'panel', 'canvas', [box(-2.2, -.2, .15, .34, 1.0, .15)], hp=30)
    return s
def valetankki_a(): return valetankki('valetankki_a')
def valetankki_b(): return valetankki('valetankki_b', True)
def valekuorma():
    """Cover in the shape of a lorry, open at the back: big enough to hide a tank from aeroplanes. The front is +y."""
    s = Set('valekuorma'); W, Y0, Y1, Y2, HB, HC, HF = 1.95, -3.5, 1.6, 4.1, 3.15, 2.75, 2.0; c, dk = 'dummyc', 'dummyd'
    X = (-W, W); b = MB(); frame_(b, [((x, y, 0), (x, y, h)) for x in X for y, h in ((Y0, HB), (-1.0, HB), (Y1, HB), (2.7, HF), (Y2, HF))] + [((-W, y, h), (W, y, h)) for y, h in ((Y0, HB), (-1.0, HB), (Y1, HB), (Y1, HF), (2.7, HC), (Y2, HF))] + [((x, Y0, z), (x, Y1, z)) for x in X for z in (.6, HB)] + [((x, Y1, .6), (x, Y2, .6)) for x in X] + [((x, Y1, HC), (x, 2.7, HC)) for x in X] + [((x, 2.7, HF), (x, 2.7, HC)) for x in X] + [((x, 2.7, HF), (x, Y2, HF)) for x in X] + [((x, Y0, .6), (x, -1.0, HB)) for x in X], .035); s.put(b, 'fr', 'panel', 'wood', [box(x, y, HB / 2, .05, .05, HB / 2) for x in X for y in (Y0, -1.0, Y1, Y2)], hp=70)
    for i, x in enumerate(X):
        sg = 1 if x > 0 else -1; o = x + sg * .04; F = lambda y0, y1, z0, z1: [(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)] if sg > 0 else [(o, y1, z0), (o, y0, z0), (o, y0, z1), (o, y1, z1)]; b = MB(); cloth(b, F(Y0, Y1, .30, HB), c, .06, 8, 4); M = T(x + sg * .05, 0, 0, rz=90 * sg); [b.lathe([(.50, 0), (.505, .006), (0, .007)], dk, 20, M=M @ T(sg * y, 0, .52, rx=90)) for y in (-2.4, -1.25)]; b.box((sg * (Y0 + Y1) / 2, -.012, 1.25), (Y1 - Y0, .008, .06), dk, ch=0, M=M); s.put(b, f'b{i}', 'panel', 'canvas', [box(o, (Y0 + Y1) / 2, (HB + .3) / 2, .03, (Y1 - Y0) / 2, (HB - .3) / 2)], hp=22)
        b = MB(); cloth(b, F(Y1, 2.7, .30, HC), c, .03, 3, 4); cloth(b, F(2.7, Y2, .30, HF), c, .03, 3, 3); b.box((sg * 2.15, -.012, 2.25), (.72, .008, .55), dk, ch=0, M=M); b.lathe([(.50, 0), (.505, .006), (0, .007)], dk, 20, M=M @ T(sg * 3.1, -.004, .52, rx=90)); s.put(b, f'c{i}', 'panel', 'canvas', [box(o, (Y1 + Y2) / 2, 1.2, .03, (Y2 - Y1) / 2, .9)], hp=18)
    b = MB(); cloth(b, [(-W, Y0, HB + .04), (W, Y0, HB + .04), (W, Y1, HB + .04), (-W, Y1, HB + .04)], c, .10, 5, 6); s.put(b, 'rf', 'roof', 'canvas', [box(0, (Y0 + Y1) / 2, HB, W, (Y1 - Y0) / 2, .04)], hp=20); b = MB(); cloth(b, [(-W, Y1, HC + .04), (W, Y1, HC + .04), (W, 2.7, HC + .04), (-W, 2.7, HC + .04)], c, .05); cloth(b, [(-W, 2.7, HF + .04), (W, 2.7, HF + .04), (W, Y2, HF + .04), (-W, Y2, HF + .04)], c, .05); cloth(b, [(W, 2.72, HF), (-W, 2.72, HF), (-W, 2.72, HC), (W, 2.72, HC)], c, .02); cloth(b, [(W, Y1 + .03, HC), (-W, Y1 + .03, HC), (-W, Y1 + .03, HB), (W, Y1 + .03, HB)], c, .02); [b.box((sg * .85, 2.735, 2.38), (1.3, .008, .52), dk, ch=0) for sg in (-1, 1)]; s.put(b, 'cf', 'roof', 'canvas', [box(0, 2.15, HC, W, .55, .04), box(0, 3.4, HF, W, .7, .04)], hp=18)
    b = MB(); cloth(b, [(W, Y2 + .04, .30), (-W, Y2 + .04, .30), (-W, Y2 + .04, HF), (W, Y2 + .04, HF)], c, .04, 5, 3); [b.lathe([(.18, 0), (.18, .01), (0, .012)], dk, 14, T(sg * 1.45, Y2 + .046, 1.35, rx=-90)) for sg in (-1, 1)]; [b.box((-.6 + .15 * k, Y2 + .052, 1.15), (.04, .008, 1.0), dk, ch=0) for k in range(9)]; s.put(b, 'ft', 'panel', 'canvas', [box(0, Y2 + .04, 1.15, W, .03, .85)], hp=18); [guy(b_ := MB(), (sg * W, y, HB - .1), (sg * (W + 1.1), y + .1, 0)) or s.put(b_, f'g{sg}{y}', 'window', 'canvas', [box(sg * (W + .5), y, 1.4, .4, .03, 1.2)], ghost=True, hp=6) for sg in (-1, 1) for y in (Y0, Y1)] if False else None; return s
def valevarasto():
    """Heap of petrol tins under a cloth: the first row is real, behind it is only air and a frame."""
    s = Set('valevarasto'); b = MB(); [flimsy(b, -1.5 + .27 * i, -.9, .36 * k, (i * 7 + k * 5) % 9 - 4) for i in range(12) for k in range(3) if not (k == 2 and i in (2, 3, 9))]; s.put(b, 'tn', 'panel', 'tin', [box(0, -.9, .54, 1.62, .13, .54)], hp=90); b = MB(); frame_(b, [((x, y, 0), (x, y, h)) for x in (-1.7, 1.7) for y, h in ((-.7, 1.35), (1.1, .9))] + [((-1.7, y, h), (1.7, y, h)) for y, h in ((-.7, 1.35), (1.1, .9))] + [((x, -.7, 1.35), (x, 1.1, .9)) for x in (-1.7, 0, 1.7)], .03); s.put(b, 'fr', 'panel', 'wood', [box(x, .2, .6, .04, .9, .5) for x in (-1.7, 1.7)], hp=30); b = MB(); cloth(b, [(-1.85, -1.12, 1.34), (1.85, -1.12, 1.34), (1.8, 1.15, .93), (-1.8, 1.15, .93)], 'tentsand', .10, 6, 4); cloth(b, [(1.8, 1.17, 0.02), (-1.8, 1.17, 0.02), (-1.8, 1.17, .92), (1.8, 1.17, .92)], 'tentsand', .05, 6, 2); s.put(b, 'cl', 'panel', 'canvas', [box(0, 0, 1.13, 1.8, 1.1, .05), box(0, 1.17, .46, 1.8, .03, .46)], hp=16); return s
def verkko_al():
    """Net with strips of sand-coloured cloth over a gun pit, on poles, 9 x 8 m."""
    s = Set('verkko_al', ground=False); q = random.Random(4); P = [(-4.2, -3.6, 1.2), (0, -4.0, 1.9), (4.2, -3.5, 1.2), (-4.4, 0, 1.8), (4.4, .1, 1.8), (-4.1, 3.7, 1.2), (.1, 4.0, 1.9), (4.2, 3.6, 1.2), (-1.4, 0, 3.0), (1.6, .3, 3.1)]
    zf = lambda x, y: sum((z + .0) / ((x - a) ** 2 + (y - c) ** 2 + .16) ** 1.5 for a, c, z in P) / sum(1 / ((x - a) ** 2 + (y - c) ** 2 + .16) ** 1.5 for a, c, z in P) - .06
    b = MB(); [b.tube([(a, c, -.6), (a * .99, c * .99, z)], .035, 'oldcut', 6) for a, c, z in P]; s.put(b, 'po', 'panel', 'wood', [box(a, c, z / 2, .04, .04, z / 2) for a, c, z in P], hp=40); b = MB(); n = 13; X = [-4.5 + 9 * i / n for i in range(n + 1)]; Y = [-4.1 + 8.2 * i / n for i in range(n + 1)]
    for u in X: b.tube([(u, y, zf(u, y)) for y in Y], .011, 'net', 3, caps=False, smooth=False)
    for y in Y: b.tube([(u, y, zf(u, y)) for u in X], .011, 'net', 3, caps=False, smooth=False)
    for i in range(330):  # rags knotted into the meshes
        x, y = q.uniform(-4.45, 4.45), q.uniform(-4.05, 4.05); z = zf(x, y) - .01; a = q.uniform(0, math.pi); l, w = q.uniform(.22, .52), q.uniform(.07, .14); dx, dy = math.cos(a) * l / 2, math.sin(a) * l / 2; ex, ey = -math.sin(a) * w / 2, math.cos(a) * w / 2; v = [(x - dx - ex, y - dy - ey, z - .05), (x + dx - ex, y + dy - ey, z - .07), (x + dx + ex, y + dy + ey, z - .06), (x - dx + ex, y - dy + ey, z - .05), (x - ex, y - ey, z + .02), (x + ex, y + ey, z + .02)]; f = [(0, 4, 5, 3), (4, 1, 2, 5)]; uv = [[(v[k][0], v[k][1]) for k in g] for g in f]; m = ('ragsand', 'ragbrown', 'ragsand', 'raggreen')[i % 4]; b.add(v, f, uv, m, False); b.add([(p[0], p[1], p[2] - .004) for p in v], [g[::-1] for g in f], [g[::-1] for g in uv], m, False)
    s.put(b, 'net', 'window', 'canvas', [box(0, 0, 2.0, 4.4, 4.0, .4)], ghost=True, hp=24); return s
# ------------------------------------------------------------------ minefields
def picket(b, x, y=0, h=1.05, lean=0): b.box((x, y, h / 2 - .2), (.045, .012, h + .4), 'rust', (0, lean, 0), ch=0); b.box((x, y + .02, h / 2 - .2), (.012, .04, h + .4), 'rust', (0, lean, 0), ch=0)
def tri(b, x, z, w=.30, y=0, mat='redtri', M=None):
    for sg in (-1, 1): P = [(x - w / 2, y + sg * .003, z), (x + w / 2, y + sg * .003, z), (x, y + sg * .003, z - w * .8)]; b.add(P, [(0, 2, 1) if sg < 0 else (0, 1, 2)], [[(0, 0), (.15, .24), (.3, 0)] if sg < 0 else [(0, 0), (.3, 0), (.15, .24)]], mat, False, M)
def miinalanka(name, signs=True, n=2):
    """Six metres of what marks a minefield: iron pickets and one strand of wire, red triangles hanging from it."""
    b = MB(); X = [-3, 0]; [picket(b, x, 0, .95, 3 * math.sin(x * 5 + n)) for x in X]
    for a in (-3, 0): b.tube([(a, 0, .84), (a + .75, .01, .78), (a + 1.5, 0, .755), (a + 2.25, -.01, .78), (a + 3, 0, .84)], .0035, 'iron', 3, caps=False, smooth=False); [b.box((a + .4 + .55 * k, 0, .80 - .035 * math.sin((.4 + .55 * k) / 3 * math.pi)), (.03, .03, .006), 'iron', (0, 45, 40 * k), ch=0) for k in range(5)]
    if signs: [tri(b, x, .77) for x in (-1.6, 1.3)]
    return one(name, b, 'steel', [box(x, 0, .45, .03, .03, .45) for x in X], hp=26)
def miinalanka_a(): return miinalanka('miinalanka_a')
def miinalanka_b(): return miinalanka('miinalanka_b', False, 5)
def nauha():
    """White tape on short irons: this far the ground is safe. Six metres."""
    b = MB(); X = [-3, -1, 1]; [b.tube([(x, 0, -.25), (x, .01, .42)], .008, 'rust', 5) for x in X]
    for a in X:
        for sg in (-1, 1): v = [(a + 2 * k / 4, sg * .001 + .012 * math.sin(k * 2.1 + a), .37 - .09 * math.sin(k / 4 * math.pi) + dz) for k in range(5) for dz in (0, .05)]; f = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1)[::-sg] for k in range(4)]; b.add(v, f, [[(v[q][0], v[q][2]) for q in g] for g in f], 'linen', True)
    return one('nauha', b, 'canvas', [box(0, 0, .3, 3, .02, .08)], hp=5, ghost=True)
def lyhtypaalu():
    """Post at the mouth of a gap: a petrol tin with a hole cut into it and a lamp inside, a white band."""
    b = MB(); b.box((0, 0, .75), (.08, .08, 2.0), 'oldcut', ch=.006); b.box((0, 0, 1.30), (.086, .086, .30), 'whiteb', ch=0); flimsy(b, 0, 0, 1.75, 8); b.lathe([(.07, 0), (.07, .004), (0, .005)], 'dark', 12, T(.02, -.121, 1.92, rx=90)); return one('lyhtypaalu', b, 'wood', [box(0, 0, 1.0, .08, .08, 1.1)], hp=26)
def mkyltti(name, text, mat, ink):
    b = MB(); b.box((0, .03, .62), (.07, .05, 1.7), 'oldcut', ch=.005); b.box((0, 0, 1.22), (.95, .03, .36), mat, (0, 2, 0), ch=.006, grain=0); [letters(b, text, T(0, .0, 1.22, ry=2, rz=r) @ T(0, -.0155 - (.05 if r else 0) * 0, 0), .21, ink, .17) for r in (0,)]; tri(b, .0, 1.02, .26, -.004); return one(name, b, 'wood', [box(0, 0, 1.2, .48, .03, .2), box(0, .03, .6, .04, .03, .6)], hp=16)
def miinakyltti_uk(): return mkyltti('miinakyltti_uk', 'MINES', 'whiteb', 'redpaint')
def miinakyltti_de(): return mkyltti('miinakyltti_de', 'MINEN', 'oldcut', 'black_')
def viitta_al():
    """Signpost where the tracks meet: boards with arrows, tins, a white-washed stone heap round its foot."""
    b = MB(); b.box((0, 0, 1.2), (.11, .11, 3.2), 'oldcut', ch=.008); q = random.Random(3)
    for i, (z, r, L, m) in enumerate(((2.55, 12, 1.15, 'whiteb'), (2.22, 196, .95, 'lumber'), (1.90, 74, 1.05, 'whiteb'), (1.60, -40, .85, 'lumber'))): K = T(0, 0, z, rz=r) @ T(L / 2 - .12, -.075, 0); [b.prism([(-L / 2, -.1), (L / 2 - .12, -.1), (L / 2, 0), (L / 2 - .12, .1), (-L / 2, .1)], .025, m, K @ T(rz=-90))]; [b.box((-L * .30 + L * .55 * k / 5, sg * .0145, 0), (.055 + .02 * ((i + k) % 3), .003, .07 - .02 * (k % 2)), 'black_', ch=0, M=K) for k in range(5) for sg in (-1, 1) if (k + i) % 4 != 3]
    for i in range(11): a = i * .571; rock(b, (math.cos(a) * .34, math.sin(a) * .34, .08), .17, i, (1.1, .9, .8), 'whiterock', 6, 4)
    return one('viitta_al', b, 'wood', [box(0, 0, 1.4, .07, .07, 1.4), box(0, 0, .1, .4, .4, .12)], hp=60)
# ------------------------------------------------------------------ the quarry
def cube(b, x, y, z, w, d, h, rz=0, seed=0, mat=STONE):
    """Sawn block with chipped corners and the grooves of wedges along one edge."""
    q = random.Random(seed); M = T(x, y, z, rz=rz); b.box((0, 0, h / 2), (w, d, h), mat, ch=.035, M=M); [b.box((-w / 2 + .12 + (w - .24) * k / 5, -d / 2 - .002, h - .06), (.045, .012, .12), 'whiterock', ch=0, M=M) for k in range(6) if q.random() < .75]; return mbox(M, (0, 0, h / 2), (w / 2, d / 2, h / 2))
def lohkot_a(): b = MB(); B = [cube(b, *p, i) for i, p in enumerate(((-.95, 0, 0, 1.7, 1.0, .9, 3), (.95, .1, 0, 1.6, 1.0, .85, -4), (0.0, .05, .9, 1.6, .95, .8, 7), (-.2, 1.35, 0, 1.3, .9, .7, 14)))]; return one('lohkot_a', b, 'rock', B, kind='fixed')
def lohkot_b(): b = MB(); B = [cube(b, *p, i + 9) for i, p in enumerate(((0, 0, .14, 2.1, 1.1, 1.0, 5),))]; [b.tube([(-.75, y, .07), (.75, y + .05, .07)], .07, 'oldcut', 8) for y in (-.35, .05, .4)]; b.tube([(1.2, .4, .02), (.5, .75, 1.0)], .025, 'iron', 6); B.append(cube(b, 1.75, -.5, 0, .7, .55, .5, 25, 14)); return one('lohkot_b', b, 'rock', B, kind='fixed')
def lohkot_c(): b = MB(); B = [cube(b, *p, i + 20) for i, p in enumerate(((0, 0, 0, 1.1, .8, .62, 9), (.75, .75, 0, .8, .6, .45, 50), (-.95, .5, 0, .6, .55, .4, -20)))]; [rock(b, (random.Random(i).uniform(-1.3, 1.3), random.Random(i + 50).uniform(-1.2, 1.2), .03), .13, i, (1.1, .9, .6), 'whiterock', 6, 4) for i in range(10)]; return one('lohkot_c', b, 'rock', B, kind='fixed')
def nosturi_al():
    """Wooden crane of the quarry: mast, jib, a winch with two cranks; a block hangs in its chain, just off the ground of the pit."""
    s = Set('nosturi_al'); b = MB(); m = 'oldcut'; H = 8.2; b.box((0, 0, H / 2 - .3), (.30, .30, H + .6), m, ch=.02); [b.box((0, 0, z), (.36, .36, .10), 'iron', ch=0) for z in (1.0, 4.2, H - .4)]; [strut(b, (sx * 1.6, sy * 1.6, .1), (0, 0, 2.6), .16, .16, m) for sx in (-1, 1) for sy in (-1, 1)]; [strut(b, (-1.9, sy * 1.6, .1), (1.9, sy * 1.6, .1), .2, .2, m) for sy in (-1, 1)]; [strut(b, (sx * 1.6, -1.9, .12), (sx * 1.6, 1.9, .12), .2, .2, m) for sx in (-1, 1)]
    s.put(b, 'mast', 'panel', 'wood', [box(0, 0, H / 2, .16, .16, H / 2), *[mbox(along((sx * 1.6, sy * 1.6, .1), (0, 0, 2.6)), (1.65, 0, 0), (1.65, .08, .08)) for sx in (-1, 1) for sy in (-1, 1)]], hp=420); J = (0, 5.4, 6.6); b = MB(); strut(b, (0, .2, 1.5), J, .22, .24, m); [b.box((0, 0, 0), (.27, .27, .10), 'iron', ch=0, M=T(*[(0, .2, 1.5)[k] + (J[k] - (0, .2, 1.5)[k]) * f for k in range(3)], rx=0)) for f in (.02, .98)]; b.lathe([(0, -.05), (.17, -.05), (.14, 0), (.17, .05), (0, .05)], 'iron', 14, T(0, J[1] + .06, J[2] - .02, ry=90)); s.put(b, 'jib', 'panel', 'wood', [mbox(along((0, .2, 1.5), J), (3.6, 0, 0), (3.6, .11, .12))], hp=260)
    b = MB(); top = (0, 0, H - .2); [b.tube([top, p], .012, 'iron', 4, caps=False) for p in ((0, J[1], J[2] + .1), (-4.6, -3.6, .05), (4.6, -3.6, .05))]; [b.box((sx * 4.6, -3.6, .1), (.5, .5, .5), 'whiterock', (0, 0, 20), ch=.05) for sx in (-1, 1)]; b.tube([(0, .35, 1.2), (0, J[1] - .1, J[2] + .12)], .010, 'iron', 4, caps=False); b.tube([(0, J[1] + .2, J[2] - .05), (0, J[1] + .2, 1.62)], .012, 'iron', 5, caps=False); s.put(b, 'rope', 'window', 'steel', [box(0, J[1] + .2, 4.2, .03, .03, 2.4)], ghost=True, hp=70)
    b = MB(); B = [cube(b, 0, J[1] + .2, .0, 1.3, .9, .8, 8, 3)]; [b.tube([(sx * .5, J[1] + .2 + sy * .36, .8), (0, J[1] + .2, 1.62)], .016, 'iron', 5) for sx in (-1, 1) for sy in (-1, 1)]; b.tube([(.05, J[1] + .2, 1.55), (.09, J[1] + .2, 1.64), (0, J[1] + .2, 1.72), (-.07, J[1] + .2, 1.64)], .022, 'iron', 6); s.put(b, 'blk', 'fixed', 'rock', B)
    b = MB(); [b.box((sx * .42, .0, 1.15), (.10, .8, .16), m) for sx in (-1, 1)]; b.tube([(-.5, .34, 1.15), (.5, .34, 1.15)], .13, m, 12); [b.lathe([(.30, -.03), (.32, 0), (.30, .03), (0, .03), (0, -.03)], 'iron', 18, T(sx * .56, .34, 1.15, ry=90)) for sx in (-1, 1)]; [b.tube([(sx * .6, .34, 1.15), (sx * .66, .34, 1.15), (sx * .66, .34 + sx * .30, 1.32), (sx * .92, .34 + sx * .30, 1.32)], .018, 'iron', 6) for sx in (-1, 1)]; s.put(b, 'win', 'panel', 'wood', [box(0, .3, 1.15, .6, .3, .3)], hp=120); return s
def kapearaide():
    """Narrow track of the quarry, 4 m."""
    b = MB(); [b.box((-2 + .33 + .667 * k, 0, .03), (.16, 1.0, .09), 'oldcut', (0, 0, 2 * math.sin(k * 3)), ch=.008, grain=1) for k in range(6)]; [b.box((0, sy * .30, .125), (4.0, .028, .09), 'rust', ch=0, grain=0) for sy in (-1, 1)]; [b.box((0, sy * .30, .083), (4.0, .07, .012), 'rust', ch=0, grain=0) for sy in (-1, 1)]; return one('kapearaide', b, 'steel', [box(0, 0, .06, 2, .45, .07)], hp=300, ghost=True)
def kippivaunu():
    """Tipper wagon for the narrow track, half full of white stone."""
    s = Set('kippivaunu'); b = MB(); [b.lathe([(.05, -.03), (.19, -.03), (.19, .02), (.225, .02), (.225, .04), (.05, .05)], 'iron', 16, T(x, sy * .30, .36, rx=-90 * sy)) for x in (-.42, .42) for sy in (-1, 1)]; [b.tube([(x, -.34, .36), (x, .34, .36)], .03, 'iron', 8) for x in (-.42, .42)]; [b.box((0, sy * .24, .52), (1.9, .07, .14), 'iron', ch=0) for sy in (-1, 1)]; [b.box((sx * .92, 0, .52), (.08, .62, .16), 'iron', ch=.01) for sx in (-1, 1)]; [strut(b, (sx * .72, sy * .24, .56), (sx * .72, 0, 1.0), .05, .05, 'iron') for sx in (-1, 1) for sy in (-1, 1)]
    P = [(-.72, 1.28), (-.62, 1.0), (-.28, .68), (.28, .68), (.62, 1.0), (.72, 1.28)]; 
    for (y0, z0), (y1, z1) in zip(P, P[1:]): q = [(-.62, y0, z0), (.62, y0, z0), (.62, y1, z1), (-.62, y1, z1)]; quad(b, q[::-1], 'tipred', cell=.8); quad(b, [(p[0] * .97, p[1] * .96, p[2] + .015) for p in q], 'tipred', cell=.8)
    for sx in (-1, 1): v = [(sx * .62, y, z) for y, z in P]; b.add(v, [tuple(range(6))[::sx]], [[(p[1], p[2]) for p in v[::sx]]], 'tipred', False); v2 = [(sx * .60, y * .97, z + .01) for y, z in P]; b.add(v2, [tuple(range(6))[::-sx]], [[(p[1], p[2]) for p in v2[::-sx]]], 'tipred', False)
    [b.tube([(-.64, sy * .72, 1.28), (.64, sy * .72, 1.28)], .02, 'iron', 6) for sy in (-1, 1)]; grid(b, -.58, .58, -.62, .62, lambda x, y: 1.12 + .10 * nz(x * 4, y * 4) - .12 * abs(y), 'whiterock', 8, 8); s.put(b, 'a', 'panel', 'steel', [box(0, 0, .5, .95, .32, .2), box(0, 0, 1.0, .64, .66, .3)], hp=260); return s
def louhosmaja():
    """Hut of the quarrymen on the rim: walls of loose white stone, a roof of palm wood and rush mats, open towards the pit."""
    s = Set('louhosmaja'); W, D, H = 4.6, 3.4, 2.15; k = 0
    def dry(M, L, h, id):
        n = max(1, round(L / 1.15))
        for i in range(n):
            a = L * i / n; l = L / n; b = MB(); q = random.Random(i * 7 + ord(id[0])); z = 0
            for c in range(6):
                hh = h / 6; x = a
                while x < a + l - .05: w = min(q.uniform(.28, .6), a + l - x); w = a + l - x if a + l - x - w < .18 else w; b.box((x + w / 2, q.uniform(-.02, .02), z + hh / 2), (w - .012, .42 + q.uniform(-.03, .05), hh - .008), ('whitestone', 'whiterock')[q.random() < .4], (0, 0, q.uniform(-2, 2)), ch=.03, M=M, off=(q.random(), q.random())); x += w
                z += hh
            s.put(b, f'{id}{i}', 'wall', 'rock', [mbox(M, (a + l / 2, 0, h / 2), (l / 2, .22, h / 2))], hp=150)
    dry(T(-W / 2, D / 2 - .2), W, H, 'n'); dry(T(-W / 2 + .2, -D / 2, rz=90), D - .4, H, 'o'); dry(T(W / 2 - .2, -D / 2, rz=90), D - .4, H, 'e'); dry(T(-W / 2 + .4, -D / 2 + .2), 1.1, 1.1, 's'); b = MB(); [b.tube([(-W / 2 - .3, y, H + .07), (W / 2 + .3, y, H + .07)], .07, 'palmlog', 7) for y in (-D / 2 + .2, -.5, .5, D / 2 - .2)]; b.tube([(.1, -D / 2 + .2, 0), (.1, -D / 2 + .2, H)], .07, 'palmlog', 7); s.put(b, 'bm', 'beam', 'wood', [box(0, y, H + .07, W / 2 + .3, .07, .07) for y in (-D / 2 + .2, D / 2 - .2)] + [box(.1, -D / 2 + .2, H / 2, .07, .07, H / 2)], hp=120)
    b = MB(); grid(b, -W / 2 - .3, W / 2 + .3, -D / 2 - .35, D / 2 + .15, lambda x, y: H + .20 + .02 * nz(x * 2, y * 2), 'telo', 8, 6); grid(b, -W / 2 - .3, W / 2 + .3, -D / 2 - .35, D / 2 + .15, lambda x, y: H + .145 + .02 * nz(x * 2, y * 2), 'telo', 8, 6, flip=True); [rock(b, (x, y, H + .27), .16, i, (1.1, .9, .6), 'whiterock', 6, 4) for i, (x, y) in enumerate(((-2.2, -1.5), (.2, -1.6), (2.2, -1.4), (-2.3, 1.2), (2.2, 1.3), (.1, .1)))]; s.put(b, 'rf', 'roof', 'wood', [box(0, -.1, H + .17, W / 2 + .3, D / 2 + .25, .05)], hp=45)
    b = MB(); b.box((-1.3, .9, .42), (1.5, .5, .06), 'palmw', ch=.01); [b.box((-1.3 + sx * .6, .9, .2), (.08, .42, .4), 'palmw') for sx in (-1, 1)]; [b.tube([(1.5 + .1 * i, 1.15, 0), (1.55 + .1 * i, 1.32, 1.5)], .018, 'iron' if i % 2 else 'oldcut', 6) for i in range(4)]; pot(b, 1.6, .2, 0, .2, .5); s.put(b, 'in', 'panel', 'wood', [box(-1.3, .9, .22, .75, .26, .22)], hp=22); return s
# ------------------------------------------------------------------ camps and the plain
def jerry(b, x, y, z, rz, mat='dksand', white=False, M=None):
    """The other side's petrol can: flat, with three handles."""
    K = (M or I4) @ T(x, y, z, rz=rz); b.box((0, 0, .20), (.165, .345, .40), mat, ch=.03, M=K); [b.box((sx * .0835, 0, .20), (.006, .02, .42), mat, (a, 0, 0), ch=0, M=K) for sx in (-1, 1) for a in (38, -38)]; [b.tube([(dx, -.07, .40), (dx, -.05, .46), (dx, .10, .46), (dx, .12, .40)], .011, mat, 5, M=K) for dx in (-.05, 0, .05)]; b.lathe([(.03, 0), (.03, .04), (0, .045)], 'iron', 8, M=K @ T(0, -.13, .39, rx=20))
    if white: [b.box((sx * .0855, 0, .20), (.004, .26 if a else .07, .07 if a else .30), 'whiteb', ch=0, M=K) for sx in (-1, 1) for a in (0, 1)]
def kanisterit(): b = MB(); q = random.Random(8); [jerry(b, -1.0 + .19 * i, -.2 + .38 * j, .42 * k, q.uniform(-3, 3), 'dksand' if (i + j) % 3 else 'tinsand', (i + k) % 5 == 0) for i in range(11) for j in range(2) for k in range(2) if not (k and i > 7)]; [jerry(b, 1.4, -.1, 0, 60), jerry(b, 1.55, .55, 0, 20, white=True)]; return one('kanisterit', b, 'tin', [box(-.05, 0, .21, 1.05, .37, .21), box(-.35, 0, .63, .78, .37, .21), box(1.45, .2, .2, .2, .5, .2)], hp=80)
def tynnyrit_al():
    b = MB(); D = lambda M, m: (b.lathe([(0, .02), (.27, .02), (.29, 0), (.29, .28), (.302, .29), (.302, .31), (.29, .32), (.29, .56), (.302, .57), (.302, .59), (.29, .60), (.29, .88), (.27, .86), (0, .86)], m, 16, M)); [D(T(x, y, 0, rz=r), m) for x, y, r, m in ((0, 0, 0, 'dksand'), (.66, .08, 40, 'uksand'), (.3, .62, 90, 'dksand'))]; D(T(-1.25, .1, .30, rx=90, rz=20) @ T(0, 0, -.43), 'rust'); D(T(1.55, .55, .30, rx=90, rz=75) @ T(0, 0, -.43), 'uksand'); return one('tynnyrit_al', b, 'steel', [box(.32, .28, .44, .62, .60, .44), box(-1.25, .1, .3, .32, .45, .3), box(1.55, .55, .3, .45, .34, .3)], hp=140)
def teltta_de():
    """Big square tent, sides rolled up in front."""
    s = Set('teltta_de'); W, D, H, R = 2.3, 1.9, 1.55, 2.75; c = 'telttade'; P = [(-W, -D), (W, -D), (W, D), (-W, D)]
    b = MB(); [b.tube([(x, y, 0), (x * .99, y * .99, H)], .03, 'oldcut', 6) for x, y in P + [(0, -D), (0, D)]]; b.tube([(-.9, 0, 0), (-.9, 0, R)], .04, 'oldcut', 7); b.tube([(.9, 0, 0), (.9, 0, R)], .04, 'oldcut', 7); s.put(b, 'po', 'panel', 'wood', [box(x, 0, R / 2, .05, .05, R / 2) for x in (-.9, .9)] + [box(x, y, H / 2, .04, .04, H / 2) for x, y in P], hp=60); b = MB(); A, E = (-.9, 0, R), (.9, 0, R); e = .22; Q = [(x + e * np.sign(x), y + e * np.sign(y), H - .06) for x, y in P]
    cloth(b, [Q[0], Q[1], E, A], c, .06, 6, 4); cloth(b, [Q[2], Q[3], A, E], c, .06, 6, 4)
    for p, q, t in ((Q[1], Q[2], E), (Q[3], Q[0], A)): cloth(b, [p, q, (t[0], t[1] + .001, t[2]), t], c, .05, 5, 4)
    n = 16; [cloth(b, [(-W - e + (2 * W + 2 * e) * i / n, sy * (D + e), H - .28 - .05 * (i % 2)), (-W - e + (2 * W + 2 * e) * (i + 1) / n, sy * (D + e), H - .28 - .05 * ((i + 1) % 2)), (-W - e + (2 * W + 2 * e) * (i + 1) / n, sy * (D + e), H - .06), (-W - e + (2 * W + 2 * e) * i / n, sy * (D + e), H - .06)][::1 if sy < 0 else -1], c, 0, 1, 1) for i in range(n) for sy in (-1, 1)]; s.put(b, 'rf', 'roof', 'canvas', [mbox(T(0, sy * (D / 2 + .1), (H + R) / 2, rx=-sy * 30), (0, 0, 0), (W * .8, D * .62, .03)) for sy in (-1, 1)], hp=40)
    b = MB(); cloth(b, [(W, D, 0), (-W, D, 0), (-W, D, H), (W, D, H)], c, .06, 6, 3); [cloth(b, [(sx * W, -sx * D, 0), (sx * W, sx * D, 0), (sx * W, sx * D, H), (sx * W, -sx * D, H)], c, .05, 5, 3) for sx in (-1, 1)]; [b.tube([(x0_, -D, H - .06), (x1_, -D, H - .06)], .07, c, 8) for x0_, x1_ in ((-W, -.05), (.05, W))]; s.put(b, 'wa', 'panel', 'canvas', [box(0, D, H / 2, W, .03, H / 2)] + [box(sx * W, 0, H / 2, .03, D, H / 2) for sx in (-1, 1)], hp=36); b = MB(); [guy(b, (x + e * np.sign(x), y + e * np.sign(y), H - .06), (x * 1.55, y * 1.65, 0)) for x, y in P]; s.put(b, 'gy', 'window', 'canvas', [box(0, 0, .8, W * 1.4, D * 1.4, .3)], ghost=True, hp=8)
    cot(s, 'cot', -1.5, .5, 0, 90); b = MB(); b.box((.7, 1.1, .72), (1.3, .65, .04), 'lumber', ch=.006); [b.tube([(.7 + sx * .55, 1.1 + sy * .25, .7), (.7 - sx * .45, 1.1 + sy * .25, 0)], .016, 'oldcut', 5) for sx in (-1, 1) for sy in (-1, 1)]; quad(b, [(.3, .9, .745), (1.1, .9, .745), (1.1, 1.3, .745), (.3, 1.3, .745)], 'linen', cell=9); s.put(b, 'in', 'panel', 'wood', [box(.7, 1.1, .4, .65, .33, .36)], hp=24); return s
def varasto_de():
    """Ammunition of the Germans: flat boxes with rope handles, wicker tubes for shells, helmets on top."""
    s = Set('varasto_de'); b = MB(); q = random.Random(9)
    for x, y, z, r in ((-.7, 0, 0, 2), (-.7, .02, .24, -4), (-.7, 0, .48, 3), (.3, .1, 0, -3), (.3, .12, .24, 5), (-.2, -.62, 0, 86)):
        K = T(x, y, z, rz=r); b.box((0, 0, .115), (.9, .42, .21), 'dgbox', ch=.008, grain=0, M=K); [b.box((sx * .3, 0, .115), (.05, .435, .222), 'iron', ch=0, M=K) for sx in (-1, 1)]; [b.tube([(sx * .45, -.1, .13), (sx * .50, -.06, .11), (sx * .50, .06, .11), (sx * .45, .1, .13)], .012, 'net', 5, M=K) for sx in (-1, 1)]; [b.box((-.12 + .12 * k, -.2115, .115), (.07, .003, .05), 'black_', ch=0, M=K) for k in range(3)]
    s.put(b, 'bx', 'panel', 'wood', [box(-.7, 0, .36, .46, .23, .36), box(.3, .1, .24, .46, .23, .24), box(-.2, -.62, .12, .22, .46, .12)], hp=60); b = MB(); [b.tube([(1.15 + .02 * i, -.45 + .19 * (i % 4), .09 + .17 * (i // 4)), (1.95 + .02 * i, -.42 + .19 * (i % 4), .09 + .17 * (i // 4))], .085, 'wicker', 9) for i in range(7)]; s.put(b, 'tb', 'panel', 'wood', [box(1.55, -.15, .17, .42, .4, .17)], hp=40); b = MB(); [b.lathe([(.165, 0), (.155, .03), (.135, .10), (.09, .16), (0, .185)], 'dksand', 12, T(x, y, z, rx=q.uniform(-6, 6))) for x, y, z in ((.15, .1, .47), (.52, .16, .47))]; s.put(b, 'hl', 'panel', 'steel', [box(.33, .13, .55, .36, .16, .08)], ghost=True, hp=6); s.mark('ammo', 0, 0, 0); return s
def sangar_al():
    """Breastwork of loose white stones, open at the back."""
    b = MB(); q = random.Random(3); B = []; r = 1.75
    for lay, (z, n, k) in enumerate(((.12, 15, .30), (.40, 14, .26), (.64, 12, .21))):
        for i in range(n): a = math.radians(-190 + 200 * (i + .3 * (lay % 2)) / (n - 1)); rr = r + q.uniform(-.08, .08); rock(b, (math.cos(a) * rr, math.sin(a) * rr, z), k * q.uniform(.88, 1.18), lay * 40 + i, (1.1, .95, .66), 'whiterock', 7, 4)
    for i in range(6): a = math.radians(-190 + 200 * (i + .5) / 6); B.append(mbox(T(math.cos(a) * r, math.sin(a) * r, 0, rz=math.degrees(a)), (0, 0, .36), (.24, .56, .40)))
    return one('sangar_al', b, 'rock', B, kind='fixed')
def korsu_al():
    """Shelter of railway sleepers and sandbags dug into the ground beside a trench: a slit in front, a way in behind. Its floor lies 1.35 m below the ground."""
    s = Set('korsu_al', ground=False); W, D, L, H = 4.4, 3.4, -1.35, .62; m = 'creosote'; b = MB(); q = random.Random(2)
    def stack(M, w, z0, z1, id, gap=None):
        b = MB(); n = round((z1 - z0) / .155); hh = (z1 - z0) / n; B = []
        for k in range(n):
            z = z0 + hh * (k + .5); parts = [(-w / 2, w / 2)] if not gap or not gap[2] < z < gap[3] else [(-w / 2, gap[0]), (gap[1], w / 2)]
            for a, e in parts:
                if e - a > .05: b.box(((a + e) / 2, .005 * ((k * 5) % 3 - 1), z), (e - a, .24, hh - .006), m, ch=.012, grain=0, M=M, off=(k * .31, k * .17))
        for a, e, za, ze in ([(-w / 2, w / 2, z0, z1)] if not gap else [(-w / 2, gap[0], z0, z1), (gap[1], w / 2, z0, z1), (gap[0], gap[1], z0, gap[2]), (gap[0], gap[1], gap[3], z1)]):
            if e - a > .05 and ze - za > .05: B.append(mbox(M, ((a + e) / 2, 0, (za + ze) / 2), ((e - a) / 2, .12, (ze - za) / 2)))
        s.put(b, id, 'panel', 'log', B, hp=700)
    stack(T(0, D / 2 - .12), W, L, H, 'f', (-1.3, 1.3, .12, .42)); stack(T(-W / 2 + .12, 0, rz=90), D - .5, L, H, 'l', (-.55, .55, .12, .42)); stack(T(W / 2 - .12, 0, rz=90), D - .5, L, H, 'r', (-.55, .55, .12, .42)); stack(T(0, -D / 2 + .12), W, L, H, 'b', (-.55, .55, L, .58))
    b = MB(); [b.box((-W / 2 - .2 + .24 * (k + .5), 0, H + .08), (.232, D + .5, .16), m, ch=.012, grain=1, off=(k * .41, k * .23)) for k in range(20)]; s.put(b, 'rf', 'beam', 'log', [box(0, 0, H + .08, W / 2 + .2, D / 2 + .25, .08)], hp=900); b = MB(); B = []
    for lay in range(3):
        z = H + .16 + .08 + lay * .145; ix, iy = W / 2 + .05 - lay * .28, D / 2 + .1 - lay * .28; nx, ny = max(1, round(2 * ix / .54)), max(1, round(2 * iy / .29)); [bag(b, -ix + 2 * ix * (i + .5 + .25 * (j % 2 - .5)) / nx, -iy + 2 * iy * (j + .5) / ny, z, q.uniform(-7, 7), q, mat='sakkis') for j in range(ny) for i in range(nx) if lay == 2 or i in (0, nx - 1) or j in (0, 1, ny - 2, ny - 1)]; B.append(box(0, 0, z, ix + .1, iy + .06, .075))
    s.put(b, 'bg', 'panel', 'sandbag', B, hp=800); b = MB(); [bag(b, x, D / 2 + .22 + .0, z, q.uniform(-5, 5), q, mat='sakkis') for z in (.08,) for x in np.arange(-1.9, 2.0, .54)]; [bag(b, sx * (W / 2 + .2), y, z, 90 + q.uniform(-5, 5), q, mat='sakkis') for sx in (-1, 1) for z in (.08,) for y in np.arange(-1.3, 1.4, .54)]; s.put(b, 'bs', 'panel', 'sandbag', [box(0, D / 2 + .22, .08, 2.1, .14, .08)] + [box(sx * (W / 2 + .2), 0, .08, .14, 1.5, .08) for sx in (-1, 1)], hp=300)
    b = MB(); B = []  # dug earth heaped against the walls: covers the hole round them
    for M, w in ((T(0, D / 2, rz=180), W), (T(-W / 2, 0, rz=270), D), (T(W / 2, 0, rz=90), D)): grid(b, -w / 2 - 1.5, w / 2 + 1.5, -1.6, .03, lambda x, y: .16 - .20 * min(1, max(0, -y, abs(x) - w / 2) / 1.5) ** 1.4 + .03 * nz(x * 2.3, y * 2.3 + w) * (y > -1.4), 'dugearth', 14, 5, M=M); B.append(mbox(M, (0, -.75, -.03), (w / 2 + .6, .75, .08)))
    s.put(b, 'ap', 'fixed', 'rock', B)
    b = MB(); quad(b, [(-W / 2 + .2, -D / 2 + .2, L + .015), (W / 2 - .2, -D / 2 + .2, L + .015), (W / 2 - .2, D / 2 - .2, L + .015), (-W / 2 + .2, D / 2 - .2, L + .015)], 'planks', cell=.8); s.put(b, 'fl', 'fixed', 'wood', [box(0, 0, L - .08, W / 2 - .15, D / 2 - .1, .09)]); b = MB(); b.box((0, D / 2 - .5, L + .28), (3.4, .5, .5), 'oldcut', ch=.01); [b.box((x, D / 2 - .5, L + .58), (.42, .26, .14), 'dgbox', ch=.006) for x in (-1.2, .9)]; s.put(b, 'st', 'panel', 'wood', [box(0, D / 2 - .5, L + .27, 1.7, .25, .26)], hp=120); lyhty(s, 1.3, -.6, .25, H - .02); return s
def outward(b, first):
    """Turns the faces added since `first` (a closed shape) so that they look away from its inside."""
    F = b.f[first:]; ids = {i for q in F for i in q}; c = np.mean([b.v[i] for i in ids], 0); vol = 0
    for q in F:
        p = [np.array(b.v[i]) - c for i in q]; vol += sum(np.dot(p[0], np.cross(p[i], p[i + 1])) for i in range(1, len(p) - 1))
    if vol < 0:
        for i in range(first, len(b.f)): b.f[i] = b.f[i][::-1]; b.uv[i] = b.uv[i][::-1]
def havittaja():
    """Fighter with the blue-white-red rings that came down on its belly: propeller bent back, one wing torn off and lying beside it, the hood pushed open."""
    s = Set('havittaja', ground=False); from war44 import ring; c, u_ = 'planesand', 'planeblue2'; M = T(0, 0, .42, 2.0, 4, 0); m = 14
    # width, height and middle of the body along its length (y: nose forward)
    B = [(4.35, .10, .10, .36), (4.2, .34, .36, .36), (3.7, .43, .52, .34), (2.6, .46, .60, .32), (1.6, .47, .66, .34), (.6, .47, .72, .38), (-.4, .46, .70, .42), (-1.6, .38, .58, .46), (-3.0, .26, .42, .52), (-4.2, .13, .26, .58), (-4.7, .03, .16, .60)]
    R = [[(math.cos(a) * w, y, z + math.sin(a) * h * (1 if math.sin(a) > 0 else .92)) for a in np.linspace(0, 2 * math.pi, m + 1)[:-1]] for y, w, h, z in B]; b = MB(); b.loft([r[::-1] for r in R], c, True, True, M=M); top = lambda y, w: 0
    quadc = lambda P, mat: (b.add(P, [(0, 1, 2, 3)], [[(p[0], p[1]) for p in P]], mat, True, M)); s.put(b, 'body', 'fixed', 'steel', [mbox(M, (0, y, z), (w * .85, l, h * .85)) for y, w, h, z, l in ((3.3, .42, .50, .34, 1.0), (1.2, .46, .64, .36, 1.2), (-1.2, .40, .60, .44, 1.2), (-3.4, .22, .36, .54, 1.2))])
    b = MB(); hood = [[(math.cos(a) * w, y, .98 + math.sin(a) * h) for a in np.linspace(0, math.pi, 8)] for y, w, h in ((1.25, .30, .02), (.75, .33, .30), (.1, .33, .36), (-.3, .32, .36))]; b.loft(hood[:3], 'dark', False, False, M=M); [b.tube([(p[0] * 1.01, p[1], p[2] + .004) for p in r], .014, c, 5, M=M) for r in hood[1:3]]; b.loft([[(math.cos(a) * w, y, .98 + math.sin(a) * h) for a in np.linspace(0, math.pi, 8)] for y, w, h in ((-.35, .33, .37), (-1.6, .22, .16), (-3.0, .06, .02))], c, False, True, M=M); s.put(b, 'hood', 'panel', 'steel', [mbox(M, (0, -.2, 1.15), (.28, 1.1, .16))], hp=90)
    def wing(b, sg, x0, x1, K, torn=False):
        P = []; n = 7; first = len(b.f)
        for i in range(n + 1): f = i / n; x = x0 + (x1 - x0) * f; t = (x - .4) / 5.4; c0, c1 = 2.15 - .55 * t - (.7 * max(0, t - .82) / .18 if t > .82 else 0), -.25 + .35 * t + (.6 * max(0, t - .82) / .18 if t > .82 else 0); j = .16 * math.sin(i * 9.1) if torn and i == 0 else 0; th = .17 * (1 - .72 * t); z = -.06 + .30 * t; L = c0 - c1; prof = [(0, 0), (.06, .55), (.25, 1), (.55, .75), (1, .04), (.55, -.45), (.25, -.55), (.06, -.38)]; P.append([(sg * (x + j), c0 - L * u, z + th * w) for u, w in prof])
        for a, e in zip(P, P[1:]):
            for k in range(8): k2 = (k + 1) % 8; q = [a[k], e[k], e[k2], a[k2]]; q = q if sg > 0 else q[::-1]; b.add(q, [(0, 1, 2, 3)], [[(p[0], p[1]) for p in q]], c if k < 4 else u_, True, K)
        for r, fl in ((P[0], 1), (P[-1], -1)): b.add(r, [tuple(range(8))[::fl * sg]], [[(p[1], p[2]) for p in r[::fl * sg]]], 'dark' if torn and fl == 1 else c, False, K)
        outward(b, first)
        cx, cy = sg * 3.9, .95
        for r_, r0, col, o in ((.62, .40, 'ringblue', .012), (.42, .20, 'whiteb', .014), (.22, 0, 'redpaint', .016)): t = (3.9 - .4) / 5.4; z = -.06 + .30 * t + .17 * (1 - .72 * t) * .98 + o; b.lathe([(r_, 0), (max(r0, .001), 0)], col, 20, K @ T(cx, cy, z, ry=-sg * 3.2))
    b = MB(); wing(b, 1, .4, 5.8, M); s.put(b, 'wr', 'fixed', 'steel', [mbox(M @ T(x, .95, -.02 + .055 * x, ry=-3.2), (0, 0, 0), (1.35, .95, .11)) for x in (1.75, 4.4)]); b = MB(); wing(b, -1, .4, 1.5, M); s.put(b, 'wl', 'fixed', 'steel', [mbox(M, (-1.0, .95, .02), (.6, 1.1, .15))]); K2 = T(-5.4, -2.4, .16, 3, -4, 62) @ T(3.4, -.9, 0); b = MB(); wing(b, -1, 1.7, 5.8, K2, True); s.put(b, 'wt', 'fixed', 'steel', [mbox(K2, (-3.6, .95, .16), (2.0, .9, .13))])
    b = MB(); fin = [(-3.7, .85), (-4.15, 1.85), (-4.55, 1.98), (-4.85, 1.75), (-4.85, .45), (-4.2, .55)]; b.prism([(y, z) for y, z in fin], .07, c, M @ T(0, 0, 0)); [b.box((0, -4.86 + .0, 0), (0, 0, 0), c) for _ in ()]; [b.box((.0375 * sx, -4.02 - .10 * k, 1.05), (.004, .10, .34), col, ch=0, M=M) for sx in (-1, 1) for k, col in enumerate(('redpaint', 'whiteb', 'ringblue'))]
    for sg in (-1, 1): v = [(sg * .1, -3.75, .72), (sg * 1.75, -4.15, .74), (sg * 1.75, -4.62, .74), (sg * .1, -4.75, .72)]; [b.add([(p[0], p[1], p[2] + dz) for p in v], [(0, 1, 2, 3)[::o]], [[(p[0], p[1]) for p in v[::o]]], m_, False, M) for dz, o, m_ in ((.03, -sg, c), (-.03, sg, u_))]; [b.add([(*v[i][:2], v[i][2] - .03), (*v[(i + 1) % 4][:2], v[(i + 1) % 4][2] - .03), (*v[(i + 1) % 4][:2], v[(i + 1) % 4][2] + .03), (*v[i][:2], v[i][2] + .03)], [(0, 1, 2, 3)[::sg * -1]], [[(0, 0), (1, 0), (1, .06), (0, .06)]], c, False, M) for i in range(4)]
    s.put(b, 'tail', 'panel', 'steel', [mbox(M, (0, -4.35, 1.3), (.05, .5, .6)), mbox(M, (0, -4.3, .73), (1.7, .4, .05))], hp=240)
    for sx in (-1, 1): 
        for r_, r0, col, o in ((.40, .29, 'ochrepaint', .0), (.30, .19, 'ringblue', .003), (.20, .11, 'whiteb', .006), (.12, 0, 'redpaint', .009)): b2 = MB(); b2.lathe([(r_, 0), (max(r0, .001), 0)], col, 18, M @ T(sx * (.335 + o), -2.15, .52, ry=90 * sx, rz=0)); s.put(b2, f'ro{sx}{col}', 'window', 'steel', [mbox(M, (sx * .34, -2.15, .5), (.02, .3, .3))], ghost=True, hp=900)
    b = MB(); b.lathe([(.30, 0), (.27, .16), (.18, .36), (0, .52)], 'redpaint', 16, M @ T(0, 4.3, .36, rx=-90))
    for k in range(3): a = rad(90 + 120 * k + 25); d = V((math.cos(a), 0, math.sin(a))); P = [V((0, 4.5, .36)) + d * r_ + V((0, -bend, 0)) for r_, bend in ((.22, 0), (.6, .05), (1.0, .32 + .12 * k), (1.28, .85 + .1 * k))]; b.tube([p[:] for p in P], [.05, .10, .10, .05], 'iron', 6, squash=.3, M=M)
    [b.tube([(sx * .46, 2.9 + .22 * k, .62), (sx * .56, 2.8 + .22 * k, .60)], .045, 'soot', 7, M=M) for sx in (-1, 1) for k in range(6)]; s.put(b, 'prop', 'panel', 'steel', [mbox(M, (0, 4.6, .36), (.3, .3, .3))], hp=300)
    # sand thrown up on both sides of the nose
    b = MB(); [pillow(b, sx * 1.0 - .75, sx * 1.0 + .75, 1.6, 5.4, -.12, .42, seed=int(sx + 3), mat='desandy', n=7) for sx in (-1, 1)]; pillow(b, -1.0, 1.0, 4.4, 6.0, -.12, .5, seed=9, mat='desandy', n=7); s.put(b, 'sand', 'fixed', 'rock', [box(0, 5.2, .1, .9, .6, .2)]); return s
# ------------------------------------------------------------------ trenches of the desert: tin and pale boards, sand bags along the edge
def kaide(name, L=2.0, tin=True, seed=0):
    """Wall of a trench in dry ground: corrugated iron or old boards behind iron pickets, a row of sand bags let into the edge. Same size as the wooden ones of the other maps (src/maps/Trench.ts)."""
    s = Set(name, ground=False); b = MB(); q = random.Random(seed)
    if tin:
        for z0, z1, dy, m in ((-1.76, -.86, .02, 'aaltoe' if seed % 2 else 'aalto'), (-.93, -.03, .0, 'aalto' if seed % 2 else 'aaltoe')):
            t = q.uniform(-.012, .012); x0, x1 = -L / 2 - .01, L / 2 + .01; p = [(x0, .06 + dy, z0 - t), (x1, .06 + dy, z0 + t), (x1, .06 + dy, z1 + t), (x0, .06 + dy, z1 - t)]; o = q.uniform(0, 1); b.add(p, [(0, 1, 2, 3)], [[(a[0] + o, a[2] - z1) for a in p]], m)
            b.add([(x0, .06 + dy, z1 - t), (x1, .06 + dy, z1 + t), (x1, .068 + dy, z1 + t), (x0, .068 + dy, z1 - t)], [(0, 1, 2, 3)], [[(x0, 0), (x1, 0), (x1, .01), (x0, .01)]], m)
    else: [b.box((q.uniform(-.01, .01), .075 + .012 * (k % 2), -1.62 + k * .186), (L + .03, .032, .176), 'kansi', (q.uniform(-1.5, 1.5), q.uniform(-.7, .7), 0)) for k in range(9)]
    for x in ((-L * .34, L * .34) if L > 1.5 else (0,)): b.box((x, .0, -.86), (.055, .05, 1.9), 'rust', (q.uniform(-1, 1), q.uniform(-1.5, 1.5), 0), ch=.004); b.box((x, .035, -.86), (.02, .05, 1.9), 'rust', ch=.003)
    n = round(L / .5); [bag(b, -L / 2 + (k + .5) * L / n, .235, -.045 + q.uniform(-.01, .012), 0, q, L=L / n + .05, W=.30, H=.19, mat='sakkis') for k in range(n)]
    s.put(b, 'w', 'fixed', 'rock', [box(0, .07, -.86, L / 2, .06, .82), box(0, .235, -.05, L / 2, .13, .08)]); return s
def kaide_a(): return kaide('kaide_a', 2.0, True, 1)
def kaide_b(): return kaide('kaide_b', 2.0, False, 2)
def kaide_as(): return kaide('kaide_as', 1.0, True, 4)
def kaide_bs(): return kaide('kaide_bs', 1.0, False, 5)
def kaidepylvas():
    s = Set('kaidepylvas', ground=False); b = MB(); q = random.Random(9); b.box((0, 0, -.86), (.13, .13, 1.96), 'kansi', (q.uniform(-1, 1), q.uniform(-1, 1), 12), ch=.012); s.put(b, 'p', 'fixed', 'wood', [box(0, 0, -.86, .065, .065, .96)]); return s
def valkosalko():
    """Flag pole between white stones."""
    s = Set('valkosalko'); b = MB(); b.lathe([(.075, -.4), (.07, 1), (.04, 8.4), (0, 8.42)], 'white', 10); b.lathe([(0, 8.4), (.07, 8.45), (.09, 8.52), (.07, 8.6), (0, 8.64)], 'brass', 12); b.tube([(.075, 0, .9), (.06, 0, 8.3)], .006, 'olki', 4)
    [rock(b, (math.cos(a) * .40, math.sin(a) * .40, .05), .27, int(a * 7), (1.1, .95, .7), 'whiterock', 8, 5) for a in np.linspace(0, 6.2832, 8)[:-1]]; [rock(b, (math.cos(a) * .17, math.sin(a) * .17, .22), .20, int(a * 9) + 3, (1, 1, .8), 'whiterock', 7, 5) for a in (.4, 2.5, 4.6)]
    s.put(b, 'p', 'fixed', 'wood', [box(0, 0, 4, .06, .06, 4.4), box(0, 0, .1, .5, .5, .18)]); s.mark('flag', 0, 0, 8.2); return s
def kivikasa():
    """Heap of white stones as high as a man with an empty tin on a stick: that is how the way is marked where there is nothing else."""
    s = Set('kivikasa'); b = MB(); q = random.Random(41); [rock(b, (math.cos(a) * r_, math.sin(a) * r_, z), k * q.uniform(.85, 1.15), int(a * 13 + z * 50), (1.15, .95, .75), 'whiterock', 8, 5) for r_, z, k, m in ((.62, .08, .34, 8), (.44, .36, .30, 6), (.26, .64, .26, 4), (.06, .92, .26, 2)) for a in np.linspace(0, 6.283, m + 1)[:-1] + z * 3]
    b.tube([(0, .02, .7), (.05, 0, 1.95)], .02, 'kansi', 6); b.lathe([(0, 0), (.055, 0), (.055, .13), (.05, .13), (.05, .01)], 'rust', 10, T(.05, 0, 1.9, 12, 8)); s.put(b, 'k', 'fixed', 'rock', [box(0, 0, .3, .66, .66, .42), box(0, 0, .85, .34, .34, .3)]); return s
# ------------------------------------------------------------------ what stands between the places
def rungs(s, id, x, y, z0, z1, ny=-1, w=.44):
    """Ladder of poles, upright, to be climbed from the side ny. The piece's name ends in ladder, which makes it one."""
    b = MB(); [b.tube([(x + sg * w / 2, y, z0), (x + sg * w / 2, y, z1)], .03, 'oldcut', 6) for sg in (-1, 1)]; n = round((z1 - z0) / .3); [b.tube([(x - w / 2 - .06, y + ny * .035, z0 + (k + .5) * (z1 - z0) / n), (x + w / 2 + .06, y + ny * .035, z0 + (k + .5) * (z1 - z0) / n)], .02, 'oldcut', 5) for k in range(n)]
    s.put(b, id + 'ladder', 'fixed', 'wood', [box(x, y, (z0 + z1) / 2, w / 2, .018, (z1 - z0) / 2)], ghost=True)
def raunio(name, W, D, seed, high):
    """Stone hut without a roof: whitewashed inside, shot to pieces, doorways to the south and in the back, windows one can shoot from. high(side, u) = how high the wall still stands, u from 0 to 1."""
    s = Set(name); q = random.Random(seed); TH = .46
    def side(id, M, L, holes):
        n = max(3, round(L / 1.0))
        for i in range(n):
            a, e = L * i / n, L * (i + 1) / n; b = MB(); B = []; z = 0.0; c = 0; rows = 11
            while c < rows:
                hh = .225; x = a; free = [h for h in holes if h[2] - .05 < z + hh / 2 < h[3] + .05]
                while x < e - .03:
                    w = min(q.uniform(.26, .58), e - x); w = e - x if e - x - w < .16 else w; m = x + w / 2; top = high(id, m / L)
                    if z + hh * .5 < top and not any(h[0] - .02 < m < h[1] + .02 for h in free): b.box((m, q.uniform(-.018, .018), z + hh / 2), (w - .012, TH + q.uniform(-.05, .03), hh - .008), ('whitestone', 'whiterock')[q.random() < .35], (q.uniform(-1, 1), 0, q.uniform(-1.6, 1.6)), ch=.03 if top - z < .5 or q.random() < .25 else 0, M=M, off=(q.random(), q.random()))
                    x += w
                z += hh; c += 1
            # solid boxes: below, above and beside the holes
            m = (a + e) / 2; top = min(high(id, (a + .15) / L), high(id, m / L), high(id, (e - .15) / L)) + .10; hs = [h for h in holes if h[0] < m < h[1]]
            if hs: h = hs[0]; [B.append(mbox(M, (m, 0, (u + v) / 2), ((e - a) / 2, TH / 2, (v - u) / 2))) for u, v in ((-.3, h[2]), (h[3], top)) if v - u > .12]
            elif top > .2: B.append(mbox(M, (m, 0, top / 2 - .15), ((e - a) / 2, TH / 2, top / 2 + .15)))
            if B: s.put(b, f'{id}{i}', 'wall', 'rock', B, hp=230)
    side('s', T(-W / 2, -D / 2), W, [(W * .42, W * .58, -1, 9), (W * .16, W * .28, .9, 1.62), (W * .74, W * .86, .9, 1.62)]); side('n', T(W / 2, D / 2, rz=180), W, [(W * .22, W * .36, -1, 9), (W * .62, W * .74, .9, 1.62)]); side('o', T(-W / 2, D / 2 - TH / 2, rz=-90), D - TH, [(D * .36, D * .52, .9, 1.62)]); side('e', T(W / 2, -D / 2 + TH / 2, rz=90), D - TH, [(D * .34, D * .50, .9, 1.62)])
    b = MB(); B = []  # stones that fell out, a roof beam, the lintels
    for k in range(34): a = q.uniform(0, 6.283); u, v = math.cos(a) * (W / 2 + q.uniform(-1.0, 1.2)), math.sin(a) * (D / 2 + q.uniform(-1.0, 1.2)); rock(b, (u, v, .04), q.uniform(.10, .24), k, (1.2, .95, .7), 'whiterock', 6, 4)
    for x, y, k in ((-W * .28, D * .22, 0), (W * .30, -D * .20, 1)):
        for i in range(9): a = q.uniform(0, 6.283); d = q.uniform(0, .75); rock(b, (x + math.cos(a) * d, y + math.sin(a) * d, .36 * (1 - d) + .02), q.uniform(.16, .30), 50 + i + 20 * k, (1.15, .95, .75), 'whiterock', 7, 4)
        B.append(box(x, y, .16, .55, .55, .26))
    b.tube([(-W * .30, D * .30, .52), (W * .06, -D * .05, .10)], .07, 'palmlog', 7); b.tube([(W * .10, D * .34, .09), (W * .34, -D * .30, .50)], .065, 'palmlog', 7); s.put(b, 'heap', 'fixed', 'rock', B[:1]); s.put(MB(), 'heab', 'fixed', 'rock', B[1:])
    b = MB(); [b.box((x, -D / 2, 1.70), (1.35, .30, .12), 'palmw', ch=.01) for x in (W * .22 - W / 2, W * .80 - W / 2) if high('s', (x + W / 2) / W) > 1.7]; s.put(b, 'lin', 'panel', 'wood', [box(x, -D / 2, 1.70, .66, .15, .06) for x in (W * .22 - W / 2, W * .80 - W / 2) if high('s', (x + W / 2) / W) > 1.7], hp=60) if b.v else None; return s
def kivitupa_a(): return raunio('kivitupa_a', 8.0, 5.8, 61, lambda i, u: {'s': 2.35 - 1.55 * smooth((u - .55) / .4), 'n': 1.15 + 1.2 * smooth((u - .5) / .3), 'o': 2.4 - .5 * u, 'e': .75 + .75 * u}[i] + .16 * math.sin(u * 23))
def kivitupa_b(): return raunio('kivitupa_b', 6.4, 5.0, 67, lambda i, u: {'s': 1.1 + 1.2 * smooth((u - .3) / .5), 'n': 2.3 - 1.4 * smooth((u - .5) / .3), 'o': .8 + .4 * u, 'e': 2.35 - .2 * u}[i] + .15 * math.sin(u * 19 + 1))
def smooth(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def tuulipumppu():
    """Wind pump over a well: a lattice mast of iron, a wheel with some of its blades shot away, a tail, a round trough of stone."""
    s = Set('tuulipumppu'); H = 8.2; b = MB(); leg = lambda sx, sy, z: (sx * (1.15 - .98 * z / H), sy * (1.15 - .98 * z / H), z); Z = [0, 1.9, 3.7, 5.3, 6.7, H]
    for sx in (-1, 1):
        for sy in (-1, 1): strut(b, leg(sx, sy, -.4), leg(sx, sy, H), .06, .06, 'rust')
    for k in range(5):
        for (a, c) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): strut(b, leg(*a, Z[k + 1]), leg(*c, Z[k + 1]), .035, .035, 'rust'); strut(b, leg(*(a if k % 2 else c), Z[k]), leg(*(c if k % 2 else a), Z[k + 1]), .022, .022, 'iron')
    b.tube([(0, 0, -.2), (0, 0, H + .1)], .025, 'iron', 6); s.put(b, 'mast', 'fixed', 'steel', [mbox(T(0, 0, 0), (sx * .72, sy * .72, 2.3), (.05, .05, 2.5)) for sx in (-1, 1) for sy in (-1, 1)] + [box(0, 0, 6.4, .3, .3, 1.8)])
    b = MB(); C = (0, -.55, H + .35); b.tube([(0, .5, H + .35), (0, -.62, H + .35)], .06, 'iron', 8); b.box((0, 0, H + .33), (.26, .5, .3), 'rust', ch=.03); n = 18
    for k in range(n):
        if k in (3, 4, 11): continue
        a = 6.2832 * k / n; ca, sa = math.cos(a), math.sin(a); t = .16; P = [(r_ * ca + sg * w * -sa, C[1] + sg * t * w * 2, C[2] + r_ * sa + sg * w * ca) for r_, w in ((.42, .07), (1.42, .19)) for sg in (-1, 1)]; v = [P[0], P[1], P[3], P[2]]; m = 'aaltoe' if k % 5 == 2 else 'tin'; b.add(v, [(0, 1, 2, 3)], [[(0, 0), (.1, 0), (.2, 1), (0, 1)]], m); b.add([(p[0], p[1] + .008, p[2]) for p in v], [(3, 2, 1, 0)], [[(0, 1), (.2, 1), (.1, 0), (0, 0)]], m)
    for r_ in (.55, 1.25): b.tube([(r_ * math.cos(a), C[1] + .03, C[2] + r_ * math.sin(a)) for a in np.linspace(0, 6.2832, 25)], .014, 'iron', 4)
    [b.tube([(0, C[1] + .02, C[2]), (1.25 * math.cos(a), C[1] + .03, C[2] + 1.25 * math.sin(a))], .014, 'iron', 4) for a in np.linspace(0, 6.2832, 7)[:-1]]; b.lathe([(0, 0), (.09, 0), (.09, .12), (0, .14)], 'rust', 10, T(0, C[1] + .05, C[2], rx=90))
    b.tube([(0, .4, H + .35), (0, 2.0, H + .42)], .03, 'iron', 6); v = [(0, 1.5, H + .1), (0, 2.75, H - .15), (0, 2.6, H + .5), (0, 2.8, H + 1.0), (0, 1.5, H + .72)]; [b.add([(p[0] + sg * .006, p[1], p[2]) for p in (v if sg > 0 else v[::-1])], [tuple(range(5))], [[(p[1], p[2]) for p in (v if sg > 0 else v[::-1])]], 'tin') for sg in (-1, 1)]
    s.put(b, 'wheel', 'panel', 'steel', [box(0, -.55, H + .35, 1.4, .08, 1.4), box(0, 2.1, H + .4, .03, .6, .4)], hp=240)
    b = MB(); q = random.Random(12); r = 1.75; cx, cy = 2.7, .3
    for lay in range(2):
        for i in range(17): a = 6.2832 * (i + .5 * lay) / 17; b.box((cx + math.cos(a) * r, cy + math.sin(a) * r, .14 + .29 * lay), (.36, .62, .28), ('whitestone', 'whiterock')[q.random() < .3], (0, 0, math.degrees(a) + q.uniform(-2, 2)), ch=.035, off=(q.random(), q.random()))
    grid(b, cx - 1.5, cx + 1.5, cy - 1.5, cy + 1.5, lambda x, y: .10 + .05 * nz(x * 2, y * 2) - (.4 if (x - cx) ** 2 + (y - cy) ** 2 > 2.4 else 0), 'dksand', 10, 10); b.tube([(0, 0, .75), (.9, .1, .75), (1.35, .16, .70), (1.42, .17, .5)], .035, 'rust', 7); s.put(b, 'trough', 'fixed', 'rock', [mbox(T(cx, cy, 0, rz=22.5 + 45 * i), (r, 0, .26), (.18, .72, .32)) for i in range(8)]); return s
def tahystorni():
    """Lookout of poles: from up there one sees over every ridge, and is seen from everywhere. Ladder at the back, sandbags round the platform."""
    s = Set('tahystorni'); H = 6.6; b = MB(); q = random.Random(17); leg = lambda sx, sy, z: (sx * (1.55 - .55 * z / H), sy * (1.55 - .55 * z / H), z)
    for sx in (-1, 1):
        for sy in (-1, 1): p, e = leg(sx, sy, -.6), leg(sx, sy, H + 1.0); b.tube([p, tuple((u + v) / 2 + .02 for u, v in zip(p, e)), e], .075, 'oldcut', 8)
    for z0, z1 in ((.5, 3.2), (3.4, 6.1)):
        for a, c in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((-1, 1), (-1, -1))): strut(b, leg(*a, z0), leg(*c, z1), .05, .05, 'oldcut'); strut(b, leg(*c, z0), leg(*a, z1), .05, .05, 'oldcut'); strut(b, leg(*a, z1 + .1), leg(*c, z1 + .1), .06, .06, 'oldcut')
    s.put(b, 'legs', 'fixed', 'wood', [mbox(T(sx * 1.28, sy * 1.28, 2.95), (0, 0, 0), (.08, .08, 3.62)) for sx in (-1, 1) for sy in (-1, 1)])
    b = MB(); [b.box((-1.12 + .28 * k, -.0, H + .04), (.265, 2.5, .05), 'kansi', (0, 0, q.uniform(-.6, .6))) for k in range(9)]; [b.tube([(x, -1.3, H - .06), (x, 1.3, H - .06)], .06, 'oldcut', 7) for x in (-.95, 0, .95)]; s.put(b, 'floor', 'beam', 'wood', [box(0, 0, H + .02, 1.25, 1.25, .06)], hp=160)
    for id, M, L in (('n', T(0, -1.12), 2.3), ('o', T(-1.12, 0, rz=-90), 2.3), ('e', T(1.12, 0, rz=90), 2.3)):
        b = MB(); [bag(b, -L / 2 + (i + .5 + .5 * (r_ % 2)) * .52, 0, H + .07 + .17 * r_, 0, q, M, .56, .32, .19, 'sakkis') for r_ in range(5) for i in range(4 if r_ % 2 == 0 else 3)]; s.put(b, 'b' + id, 'panel', 'sand', [mbox(M, (0, 0, H + .50), (L / 2, .15, .44))], hp=130)
    b = MB(); [b.tube([(sx * 1.05, sy * 1.05, H), (sx * 1.0, sy * 1.0, H + 2.35)], .045, 'oldcut', 6) for sx in (-1, 1) for sy in (-1, 1)]; grid(b, -1.35, 1.35, -1.35, 1.35, lambda x, y: H + 2.40 + .05 * nz(x * 2, y * 2) - .10 * (x * x + y * y) / 3, 'telo', 8, 8); grid(b, -1.35, 1.35, -1.35, 1.35, lambda x, y: H + 2.37 + .05 * nz(x * 2, y * 2) - .10 * (x * x + y * y) / 3, 'telo', 8, 8, flip=True); s.put(b, 'roof', 'roof', 'wood', [box(0, 0, H + 2.36, 1.3, 1.3, .05)], hp=40); rungs(s, 'a', 0, 1.42, -.1, H + .1, 1); b = MB(); [b.tube([(sx * .27, 1.36, H), (sx * .27, 1.36, H + 1.0)], .03, 'oldcut', 6) for sx in (-1, 1)]; s.put(b, 'grip', 'panel', 'wood', [box(sx * .7, 1.2, H + .5, .36, .03, .03) for sx in (-1, 1)], hp=30, ghost=True); return s
def lennatin(name, cut=None, lean=0):
    """Telegraph pole along the way; the wires are long gone."""
    s = Set(name); b = MB(); H = 6.6 if cut is None else cut; b.lathe([(.105, -.9), (.10, H * .5), (.08 if cut is None else .095, H), (0, H + .03)], 'oldcut', 9)
    def head(M):
        for z, w in ((-.35, .75), (-.85, .75)): b.box((0, -.11, z), (2 * w, .08, .09), 'oldcut', ch=.008, M=M); [b.lathe([(.012, 0), (.012, .08), (.04, .09), (.045, .15), (.03, .20), (0, .21)], 'whiteb', 8, M @ T(sx * d, -.11, z + .04)) for sx in (-1, 1) for d in (.30, .66)]
    if cut is None: head(T(0, 0, H)); b.tube([(-.66, -.11, H - .18), (-.9, -.2, H - .7), (-.86, -.22, H - 1.7), (-1.0, -.1, H - 2.1)], .006, 'iron', 4)
    else:
        M = T(.05, 0, cut - .05, ry=118); b.lathe([(.09, 0), (.085, 1.4), (.07, 3.9), (0, 3.92)], 'oldcut', 9, M); head(M @ T(0, 0, 3.9, rz=20)); [b.box((.03 * k - .06, .02 * k - .03, cut + .06), (.03, .03, .26), 'lumber', (12 * k - 20, 10 * k, 0), ch=0) for k in range(4)]
    s.put(b, 'p', 'fixed', 'wood', [box(0, 0, H / 2 - .3, .09, .09, H / 2 + .3)] + ([mbox(T(.05, 0, cut - .05, ry=118), (0, 0, 2.0), (.09, .09, 1.9))] if cut else [box(0, -.11, H - .6, .75, .05, .32)])); return s
def lennatin_a(): return lennatin('lennatin_a')
def lennatin_b(): return lennatin('lennatin_b', 2.35)
if __name__ == '__main__': main('alamein', [pysakki_al, vesitorni_al, vaja_al, kyltti_al, valetankki_a, valetankki_b, valekuorma, valevarasto, verkko_al, miinalanka_a, miinalanka_b, nauha, lyhtypaalu, miinakyltti_uk, miinakyltti_de, viitta_al, lohkot_a, lohkot_b, lohkot_c, nosturi_al, kapearaide, kippivaunu, louhosmaja, kanisterit, tynnyrit_al, teltta_de, varasto_de, sangar_al, korsu_al, havittaja, kaide_a, kaide_b, kaide_as, kaide_bs, kaidepylvas, valkosalko, kivikasa, kivitupa_a, kivitupa_b, tuulipumppu, tahystorni, lennatin_a, lennatin_b])
