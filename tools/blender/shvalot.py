"""Neon signs, street lamps, strings of lanterns, tram and other things of the streets of Shanghai. Run: pk.sh shvalot shvalot
Signs hang on a wall whose outer face is y = 0; the street is on the side of -y."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shkit import *
TUBE = {'tee': 'tubered', 'silkki': 'tubeblue', 'laake': 'tubeteal', 'kuva': 'tubered', 'viini': 'tubegold', 'majatalo': 'tubepink', 'kirja': 'tubeteal', 'kello': 'tubegold'}
def blade(k, w=1.02, h=3.06, d=.2):
    """Tall sign standing out from the wall, readable from both ends of the street."""
    s = town('ne_' + k); y0 = -.42; b = MB(); C = T(0, y0 - w / 2, 0, rz=90); ybox(b, -w / 2 - .05, w / 2 + .05, -d / 2, d / 2, -h / 2 - .05, h / 2 + .05, 'iron', C, ch=.015); [neon(b, k, (0, -d / 2 - .012, 0), w, h, C @ T(rz=q)) for q in (0, 180)]
    P = [(-w / 2 - .06, -h / 2 - .06), (w / 2 + .06, -h / 2 - .06), (w / 2 + .06, h / 2 + .06), (-w / 2 - .06, h / 2 + .06)]; [tubes(b, [(p[0], 0, p[1]), (q[0], 0, q[1])], TUBE[k], .025, C) for p, q in zip(P, P[1:] + P[:1])]
    s.put(b, 'kyltti', 'panel', 'steel', [mbox(C, (0, 0, 0), (w / 2, d / 2, h / 2))], hp=34); b = MB()
    for z in (h / 2 - .35, -h / 2 + .35): b.tube([(0, .06, z), (0, y0 + .03, z)], .03, 'iron', 6); b.lathe([(.09, 0), (.09, .025), (.04, .04)], 'iron', 8, M=T(0, 0, z, rx=90))
    b.tube([(0, .05, h / 2 + .85), (0, y0 - w * .8, h / 2 + .06)], .014, 'iron', 5); s.put(b, 'varsi', 'window', 'steel', [box(0, -.2, z, .03, .22, .03) for z in (h / 2 - .35, -h / 2 + .35)], ghost=True, hp=60); return s
def flat(k, w=4.4, h=1.1, tube='tubered'):
    """Long sign flat on the wall."""
    s = town('ne_' + k); b = MB(); ybox(b, -w / 2 - .06, w / 2 + .06, -.2, -.05, -h / 2 - .06, h / 2 + .06, 'iron', ch=.015); neon(b, k, (0, -.212, 0), w, h); [ybox(b, x - .04, x + .04, -.06, .05, -h / 2 + .1, h / 2 - .1, 'iron') for x in (-w * .36, 0, w * .36)]; P = [(-w / 2 - .07, -h / 2 - .07), (w / 2 + .07, -h / 2 - .07), (w / 2 + .07, h / 2 + .07), (-w / 2 - .07, h / 2 + .07)]; [tubes(b, [(p[0], -.15, p[1]), (q[0], -.15, q[1])], tube, .024) for p, q in zip(P, P[1:] + P[:1])]
    s.put(b, 'kyltti', 'panel', 'steel', [box(0, -.12, 0, w / 2, .09, h / 2)], hp=34); return s
def small_(k, w=1.05):
    s = town('ne_' + k); b = MB(); C = T(0, -.4 - w / 2, 0, rz=90); b.lathe([(w / 2 + .05, -.08), (w / 2 + .08, 0), (w / 2 + .05, .08)], 'iron', 4, M=C @ T(rx=90) @ T(rz=45), smooth=False) if False else ybox(b, -w / 2 - .04, w / 2 + .04, -.08, .08, -w / 2 - .04, w / 2 + .04, 'iron', C, ch=.015); [neon(b, k, (0, -.092, 0), w, w, C @ T(rz=q)) for q in (0, 180)]; s.put(b, 'kyltti', 'panel', 'steel', [mbox(C, (0, 0, 0), (w / 2, .09, w / 2))], hp=24); b = MB(); b.tube([(0, .05, w / 2 + .2), (0, -.4 - w - .05, w / 2 + .2)], .026, 'iron', 6); [b.tube([(0, y, w / 2 + .2), (0, y, w / 2)], .01, 'iron', 4) for y in (-.6, -.3 - w * .9)]; s.put(b, 'varsi', 'window', 'steel', [box(0, -.4, w / 2 + .2, .03, .6, .03)], ghost=True, hp=60); return s
# ------------------------------------------------------------------ light in the streets
def sh_lyhty():
    """Street lamp: iron post, two arms with white globes."""
    s = town('sh_lyhty'); b = MB(); b.lathe([(.24, -.1), (.24, .14), (.18, .2), (.15, .85), (.19, .92), (.1, 1.05), (.07, 1.3), (.055, 4.3), (.1, 4.36), (.05, 4.44), (.04, 5.0), (.07, 5.05), (0, 5.2)], 'shdoor', 12)
    for g in (-1, 1): b.tube([(0, 0, 4.4), (g * .35, 0, 4.72), (g * .72, 0, 4.78), (g * .84, 0, 4.62)], .03, 'shdoor', 6); b.tube([(0, 0, 4.0), (g * .3, 0, 4.3), (g * .4, 0, 4.7)], .016, 'shdoor', 5)
    s.put(b, 'pylvas', 'fixed', 'steel', [box(0, 0, 2.6, .07, .07, 2.6), box(0, 0, .45, .18, .18, .5)])
    for i, g in enumerate((-1, 1)): b = MB(); C = T(g * .84, 0, 4.36); b.lathe([(0, -.2), (.13, -.16), (.2, -.02), (.17, .12), (.09, .2)], 'tubewhite', 12, M=C); b.lathe([(.1, .19), (.13, .2), (.12, .25), (.04, .3), (0, .3)], 'shdoor', 10, M=C); s.put(b, f'kupu{i}', 'window', 'glass', [mbox(C, (0, 0, 0), (.17, .17, .2))], hp=5)
    return s
def sh_seinalyhty():
    """Lamp under a wide enamel shade on an iron arm, for yards and lanes."""
    s = town('sh_seinalyhty'); b = MB(); b.tube([(0, .06, 0), (0, -.25, .28), (0, -.6, .34), (0, -.82, .2)], .022, 'iron', 6); b.lathe([(.08, 0), (.08, .025), (.03, .04)], 'iron', 8, M=T(0, .0, 0, rx=90)); s.put(b, 'varsi', 'window', 'steel', [box(0, -.4, .25, .03, .42, .08)], ghost=True, hp=40); b = MB(); C = T(0, -.82, .02); b.lathe([(.26, .0), (.2, .07), (.07, .14), (.04, .2), (0, .21)], 'glazeg', 14, M=C); b.lathe([(.06, .13), (.19, .06), (.25, .0), (.26, .0)], 'tinwhite', 14, M=C); b.sphere((0, 0, .02), .06, 'tubewhite', 10, 8, M=C); s.put(b, 'kupu', 'window', 'glass', [mbox(C, (0, 0, .06), (.2, .2, .1))], hp=5); return s
def string(name, L, n, white=0):
    """Lanterns on a wire from house to house, along x."""
    s = town(name); f = lambda x: -.9 * (1 - (2 * x / L) ** 2); b = MB(); b.tube([(x, 0, f(x)) for x in np.linspace(-L / 2, L / 2, 15)], .011, 'iron', 4, caps=False); s.put(b, 'lanka', 'window', 'steel', [box(0, 0, -.6, L / 2, .02, .1)], ghost=True, hp=9000)
    for i in range(n): x = L * ((i + .5) / n - .5); b = MB(); r = .24 if i % 2 else .2; lantern_(b, x, 0, f(x) - .2 - r * 1.1, r, r * 2.2, 'lanternw' if white and i % white == 0 else 'lanternr', .2); s.put(b, f'l{i}', 'window', 'glass', [box(x, 0, f(x) - .2 - r * 1.1, r * .8, r * .8, r)], ghost=True, hp=4)
    return s
def sh_lanka10(): return string('sh_lanka10', 10.6, 7)
def sh_lanka14(): return string('sh_lanka14', 14.6, 9, 3)
def sh_vaate():
    """Cloth with a slogan over the street, along x."""
    s = town('sh_vaate'); L = 14.6; b = MB(); f = lambda x: -.5 * (1 - (2 * x / L) ** 2); [b.tube([(x, 0, f(x) - z) for x in np.linspace(-L / 2, L / 2, 9)], .012, 'iron', 4, caps=False) for z in (0,)]; n = 10; W = 6.4; H = 1.2; g = lambda x: .1 * math.sin(x * 2.2); r = SG['kangas']
    for i in range(n):
        a, e = -W / 2 + W * i / n, -W / 2 + W * (i + 1) / n; u = lambda t: (r[0] + (r[2] - r[0]) * t) / 1024; v0, v1 = 1 - r[3] / 1024, 1 - r[1] / 1024; P = [(a, g(a), f(a) - H - .06), (e, g(e), f(e) - H - .06), (e, g(e) * .2, f(e) - .04), (a, g(a) * .2, f(a) - .04)]; b.add(P, [(0, 1, 2, 3)], [[(u(i / n), v0), (u((i + 1) / n), v0), (u((i + 1) / n), v1), (u(i / n), v1)]], 'shsign', False); Q = [(p[0], p[1] + .01, p[2]) for p in P]; j = n - 1 - i; b.add(Q, [(1, 0, 3, 2)], [[(u(j / n), v0), (u((j + 1) / n), v0), (u((j + 1) / n), v1), (u(j / n), v1)]], 'shsign', False)
    s.put(b, 'vaate', 'window', 'cloth', [box(0, 0, -1.1, W / 2, .03, H / 2)], ghost=True, hp=12); return s
# ------------------------------------------------------------------ tram, 11 m long, along x; lights still on inside
def tram(name, lit=True, wreck=False):
    s = town(name); L, W, F, H = 10.8, 2.36, .84, 3.12; X, Y = L / 2, W / 2; dx = 4.5; b = MB(); B = [box(0, 0, F - .09, X - .1, Y, .09)]; ybox(b, -X + .1, X - .1, -Y, Y, F - .14, F, 'planks'); ybox(b, -X + .3, X - .3, -Y + .1, Y - .1, F - .34, F - .14, 'iron')
    for wx in (-1.35, 1.35):
        for g in (-1, 1): b.lathe([(0, -.05), (.36, -.05), (.39, -.02), (.39, .03), (.33, .06), (.1, .05), (.1, .1), (0, .1)], 'steel', 16, M=T(wx, g * .74, .39, rx=-90 * g)); ybox(b, wx - .24, wx + .24, g * .86 - .05, g * .86 + .05, .3, .54, 'iron')
        b.tube([(wx, -.74, .39), (wx, .74, .39)], .05, 'iron', 8)
    [ybox(b, -2.0, 2.0, *sorted((g * .82, g * .92)), .42, .52, 'iron') for g in (-1, 1)]; [ybox(b, *sorted((g * (X - .1), g * (X + .16))), -.55, .55, .5, .62, 'iron') for g in (-1, 1)]
    for gx in (-1, 1): [(ybox(b, gx * dx - .5, gx * dx + .5, *sorted((g * Y, g * (Y + .28))), .42, .47, 'planks'), B.append(box(gx * dx, g * (Y + .14), .43, .5, .14, .04))) for g in (-1, 1)]
    B.append(box(0, 0, .3, 1.8, .85, .28)); s.put(b, 'alus', 'fixed', 'steel', B)
    for g in (-1, 1):
        M = T(rz=0 if g < 0 else 180); n = 6; a0, a1 = -dx + .54, dx - .54; w = (a1 - a0) / n
        for i in range(n):
            a, e = a0 + i * w, a0 + (i + 1) * w; b = MB(); ybox(b, a, e, -Y, -Y + .05, F - .12, F + .84, 'tramg', M); ybox(b, a, e, -Y - .015, -Y + .06, F + .8, F + .88, 'tramc', M); ybox(b, a, e, -Y - .012, -Y, F + .16, F + .2, 'goldp', M); ybox(b, a, e, -Y, -Y + .06, F + 1.8, H, 'tramc', M); [ybox(b, x - .05, x + .05, -Y - .005, -Y + .065, F + .86, F + 1.82, 'tramc', M) for x in (a + .05, e - .05)]; ybox(b, a + .1, e - .1, -Y + .01, -Y + .05, F + 1.5, F + 1.54, 'tramc', M)
            if i in (1, 4): pict(b, 't1', ((a + e) / 2, -Y - .013, F + .5), .42, .42, M)
            if i == 2: pict(b, 'j4', ((a + e) / 2 + w / 2, -Y - .012, F + 2.02), 1.0, .001 + .3, M) if False else None
            s.put(b, f'kylki{"ab"[g > 0]}{i}', 'wall', 'steel', [mbox(M, ((a + e) / 2, -Y + .03, F + .38), (w / 2, .04, .5)), mbox(M, ((a + e) / 2, -Y + .03, F + 2.05), (w / 2, .04, .24))], hp=160)
            if not (wreck and (i + (g > 0)) % 3): glasspanes(s, f'gl{"ab"[g > 0]}{i}', M, -Y + .03, [(a + .1, e - .1, F + .88, F + 1.8)])
        b = MB(); [ybox(b, x - .05, x + .05, -Y, -Y + .07, F - .1, H, 'tramc', M) for x in (-dx - .52, -dx + .5, dx - .5, dx + .52)]; [ybox(b, x - .5, x + .5, -Y, -Y + .06, F + 1.95, H, 'tramc', M) for x in (-dx, dx)]; [b.tube([(x, -Y - .03, F + .5), (x, -Y - .03, F + 1.4)], .014, 'brass', 6, M=M) for x in (-dx - .47, dx + .47)]; s.put(b, 'kehys' + 'ab'[g > 0], 'fixed', 'steel', [mbox(M, (x, -Y + .03, (F + H) / 2), (.05, .04, (H - F) / 2)) for x in (-dx - .52, -dx + .5, dx - .5, dx + .52)])
    for gx in (-1, 1):
        M = T(rz=90 if gx > 0 else -90); P = [(-Y, -(dx + .54)), (-Y * .82, -X + .1), (-Y * .38, -X), (Y * .38, -X), (Y * .82, -X + .1), (Y, -(dx + .54))]; b = MB(); B = []
        for i, (p, q) in enumerate(zip(P, P[1:])):
            K = M @ along((*p, 0), (*q, 0)); l = math.dist(p, q); ybox(b, 0, l, 0, .05, F - .14, F + .95, 'tramg', K); ybox(b, 0, l, -.015, .06, F + .93, F + 1.0, 'tramc', K); ybox(b, 0, l, 0, .06, F + 1.82, H, 'tramc', K); [ybox(b, x - .035, x + .035, -.005, .06, F + .98, F + 1.84, 'tramc', K) for x in (.035, l - .035)]; B += [mbox(K, (l / 2, .03, F + .42), (l / 2, .04, .55)), mbox(K, (l / 2, .03, F + 2.0), (l / 2, .04, .2))]
            wreck or glasspanes(s, f'ge{"ab"[gx > 0]}{i}', K, .03, [(.07, l - .07, F + 1.0, F + 1.82)])
        b.lathe([(0, 0), (.13, 0), (.15, .05), (.13, .1), (0, .1)], 'tubewhite' if lit else 'brass', 14, M=M @ T(0, -X + .02, F + .6, rx=90)); pict(b, 't1', (0, -X - .02, H - .22), .34, .34, M); s.put(b, 'paa' + 'ab'[gx > 0], 'wall', 'steel', B, hp=200); b = MB(); ybox(b, -.14, .14, -X + .26, -X + .54, F, F + 1.0, 'shbrown', M); b.tube([(0, -X + .4, F + 1.0), (0, -X + .4, F + 1.06), (.16, -X + .4, F + 1.08)], .014, 'brass', 6, M=M); s.put(b, 'ajo' + 'ab'[gx > 0], 'panel', 'wood', [mbox(M, (0, -X + .4, F + .5), (.14, .14, .5))], inner=True, hp=40)
    for i in range(3):
        a, e = -X + i * L / 3, -X + (i + 1) * L / 3; b = MB(); N = 7; Q = [(-Y - .06 + (W + .12) * k / N, H + .28 * math.sin(math.pi * k / N) ** .8) for k in range(N + 1)]; V = [(x, y, z + t) for t in (.05, 0) for x in (a, e) for y, z in Q]; m = N + 1; b.add(V[:2 * m], [(k, m + k, m + k + 1, k + 1) for k in range(N)], [[(a, k * .35), (e, k * .35), (e, k * .35 + .35), (a, k * .35 + .35)] for k in range(N)], 'tinblack', True); b.add(V[2 * m:], [(k + 1, m + k + 1, m + k, k) for k in range(N)], [[(a, k * .35 + .35), (e, k * .35 + .35), (e, k * .35), (a, k * .35)] for k in range(N)], 'planks', True); [ybox(b, a, e, g * (Y + .06) - .02, g * (Y + .06) + .02, H - .03, H + .07, 'tinblack') for g in (-1, 1)]
        if i != 1: x = a if i == 0 else e; b.add([(x, y, z + .03) for y, z in Q], [tuple(range(m))[::1 if i else -1]], [[(y, z) for y, z in (Q if i else Q[::-1])]], 'tinblack', False); 
        else: b.tube([(0, 0, H + .3), (.2, 0, H + .5), (3.6, .1, H + (1.0 if wreck else 1.9))], .025, 'iron', 6); ybox(b, -.4, .4, -.3, .3, H + .24, H + .34, 'iron')
        ybox(b, a + .6, e - .6, -.24, .24, H + .3, H + .5, 'tinblack') if i != 1 else None; s.put(b, f'katto{i}', 'roof', 'steel', [box((a + e) / 2, 0, H + .12, L / 6, Y, .13)], hp=160)
    for g in (-1, 1):
        for i, (a, e) in enumerate(((-3.6, -.15), (.15, 3.6))): b = MB(); [ybox(b, a, e, *sorted((g * (Y - .08 - k * .11) , g * (Y - .165 - k * .11))), F + .43, F + .46, 'wood') for k in range(4)]; ybox(b, a, e, *sorted((g * (Y - .07), g * (Y - .11))), F + .5, F + .82, 'wood'); [ybox(b, x - .03, x + .03, *sorted((g * (Y - .5), g * (Y - .08))), F, F + .43, 'iron') for x in (a + .15, (a + e) / 2, e - .15)]; s.put(b, f'penkki{"ab"[g > 0]}{i}', 'panel', 'wood', [box((a + e) / 2, g * (Y - .28), F + .24, (e - a) / 2, .2, .24)], inner=True, hp=45)
    b = MB(); [b.tube([(-3.8, g * .5, H - .2), (3.8, g * .5, H - .2)], .014, 'brass', 6) for g in (-1, 1)]; [(b.tube([(x, g * .5, H - .2), (x, g * .5, H - .42)], .009, 'leather', 4), b.tube([(x + math.sin(q) * .06, g * .5, H - .48 + math.cos(q) * .06) for q in np.linspace(0, 6.283, 9)], .009, 'leather', 4)) for g in (-1, 1) for x in np.linspace(-3.4, 3.4, 8)]; [b.lathe([(0, 0), (.09, .02), (.11, .1), (.05, .14)], 'tubewhite' if lit else 'enamel', 10, M=T(x, 0, H - .02)) for x in (-3.2, 0, 3.2)]; s.put(b, 'hihnat', 'window', 'steel', [box(0, 0, H - .2, 3.6, .6, .1)], inner=True, ghost=True, hp=20); return s
def sh_ratikka(): return tram('sh_ratikka')
def sh_ratikkaR(): return tram('sh_ratikkaR', False, True)
# ------------------------------------------------------------------ a car, a newspaper stand, a barrow, bicycles
def sh_auto():
    """Black saloon car of the thirties: long bonnet, round wings, spare wheel at the back. Along y, front = -y."""
    s = town('sh_auto'); b = MB(); C = 'black_'
    sec = lambda y, w, z0, z1, r: [(x * w, y, z) for x, z in ((-1, z0), (-1, z0 + (z1 - z0) * .55), (-.92, z1 - r), (-.72, z1), (0, z1 + r * .25), (.72, z1), (.92, z1 - r), (1, z0 + (z1 - z0) * .55), (1, z0))]
    b.loft([sec(-2.05, .34, .5, 1.02, .1), sec(-1.95, .38, .46, 1.08, .1), sec(-.75, .58, .42, 1.16, .12), sec(-.62, .68, .4, 1.16, .1), sec(.1, .74, .4, 1.18, .08), sec(1.2, .74, .4, 1.18, .08), sec(1.75, .66, .46, 1.12, .12), sec(1.98, .5, .55, 1.0, .12)], C, True, False, closed=False); b.loft([[(x * w, y, z) for x, z in ((-1, 1.14), (-.94, 1.55), (-.8, 1.68), (0, 1.74), (.8, 1.68), (.94, 1.55), (1, 1.14))] for y, w in ((-.42, .66), (.2, .7), (1.1, .68))], C, True, False, closed=False)
    b.loft([[(-.66, -.62, 1.15), (.66, -.62, 1.15)], [(-.6, -.42, 1.6), (.6, -.42, 1.6)]], 'dark', False, False, closed=False); b.loft([[(-.55, -.42, 1.68), (0, -.42, 1.74), (.55, -.42, 1.68)], [(-.6, -.42, 1.58), (0, -.42, 1.58), (.6, -.42, 1.58)]], C, False, False, closed=False); b.loft([[(-.68, 1.1, 1.14), (-.64, 1.1, 1.55), (0, 1.1, 1.74), (.64, 1.1, 1.55), (.68, 1.1, 1.14)], [(-.66, 1.55, 1.12), (-.4, 1.48, 1.3), (0, 1.46, 1.34), (.4, 1.48, 1.3), (.66, 1.55, 1.12)]], C, True, False, closed=False)
    for g in (-1, 1):
        [quad(b, [(g * .712, a, 1.2), (g * .712, e, 1.2), (g * .69, e, 1.55), (g * .69, a, 1.55)][::1 if g > 0 else -1], 'dark', cell=9) for a, e in ((-.3, .28), (.38, .96))]; [ybox(b, *sorted((g * .7, g * .75)), a - .02, a + .02, .5, 1.17, 'tinblack') for a in (-.36, .33, 1.02)]; ybox(b, *sorted((g * .6, g * .98)), -.75, .85, .36, .42, 'tinblack')
        for y, r0 in ((-1.42, 1.0), (1.32, 1.0)):
            W = T(g * .74, y, .34) @ T(ry=90); b.lathe([(0, -.08), (.2, -.09), (.22, -.07), (.34, -.07), (.35, 0), (.34, .07), (.22, .07), (.2, .05), (0, .06)], 'rubber', 16, M=W); b.lathe([(0, .1), (.12, .09), (.18, .06)], 'chromep', 12, M=W if g > 0 else T(g * .74, y, .34) @ T(ry=-90)); A = [(y - .56, .3), (y - .5, .56), (y - .3, .78), (y, .84), (y + .3, .74), (y + .52, .5), (y + .6, .36)]; b.loft([[(g * .56, p, z) for p, z in A], [(g * .78, p, z + .02) for p, z in A], [(g * .93, p, z - .06) for p, z in A]][:: 1 if g > 0 else -1], C, True, False, closed=False); b.loft([[(g * .93, p, z - .06) for p, z in A], [(g * .56, p, z - .02) for p, z in A]][:: 1 if g > 0 else -1], 'dark', True, False, closed=False)
        b.lathe([(0, -.1), (.08, -.08), (.12, .06), (.12, .08), (0, .09)], 'chromep', 12, M=T(g * .5, -1.92, .86, rx=90)); b.lathe([(0, .092), (.11, .092)], 'enamel', 12, M=T(g * .5, -1.92, .86, rx=90))
    ybox(b, -.3, .3, -2.1, -2.03, .5, 1.02, 'chromep', ch=.02); [ybox(b, x - .012, x + .012, -2.115, -2.1, .54, .98, 'dark') for x in np.linspace(-.24, .24, 9)]; [b.tube([(-.75, y, z), (.75, y, z)], .03, 'chromep', 6) for y, z in ((-2.25, .5), (2.12, .5))]; [b.tube([(g * .4, y0, .48), (g * .4, y1, .5)], .02, 'iron', 5) for g in (-1, 1) for y0, y1 in ((-1.9, -2.24), (1.8, 2.12))]; b.lathe([(0, -.06), (.18, -.07), (.34, -.06), (.34, .06), (.2, .07), (0, .06)], 'rubber', 16, M=T(0, 2.0, .86, rx=80)); s.put(b, 'auto', 'fixed', 'steel', [box(0, .3, .8, .74, 1.6, .4), box(0, -1.4, .75, .6, .65, .35), box(0, .4, 1.4, .68, .85, .32)]); return s
def sh_lehdet():
    """Newspaper stand against a wall."""
    s = town('sh_lehdet'); b = MB(); ybox(b, -1.1, 1.1, -.7, -.05, .7, .76, 'shdoor'); [ybox(b, x - .03, x + .03, y - .03, y + .03, 0, 2.2, 'shdoor') for x in (-1.06, 1.06) for y in (-.66, -.1)]; ybox(b, -1.1, 1.1, -.12, -.06, .7, 2.2, 'shdoor'); pict(b, 'lehdet', (0, -.13, 1.45), 2.1, .8 + .2); [b.box((x, -.42, .775), (.32, .42, .03), 'linen', (0, 0, r)) for x, r in ((-.8, 3), (-.4, -2), (0, 2), (.42, -4), (.8, 1))]; [pict(b, f'j{k}', (x, -.42, .793), .3, .4, T(0, 0, 0)) if False else None for k, x in ()]; P = [(-1.3, -1.1, 2.05), (1.3, -1.1, 2.05), (1.3, 0, 2.35), (-1.3, 0, 2.35)]; quad(b, P, 'velvet', cell=1); quad(b, [(x, y, z - .01) for x, y, z in P[::-1]], 'velvet', cell=1); s.put(b, 'kioski', 'panel', 'wood', [box(0, -.38, .4, 1.1, .33, .38), box(0, -.09, 1.45, 1.1, .04, .75)], hp=40); return s
def sh_julisteet():
    """Posters pasted on a wall."""
    s = town('sh_julisteet'); b = MB(); q = random.Random(4); [pict(b, f'j{k}', (-1.65 + i * 1.1 + q.uniform(-.04, .04), -.012 - i * .001, 1.55 + q.uniform(-.06, .06)), .92, 1.38, T(ry=q.uniform(-1.5, 1.5))) for i, k in enumerate((0, 5, 2, 7))]; s.put(b, 'julisteet', 'window', 'wood', [box(0, -.01, 1.55, 2.1, .012, .7)], ghost=True, hp=20); return s
def sh_julisteet2(): s = town('sh_julisteet2'); b = MB(); q = random.Random(9); [pict(b, f'j{k}', (-1.1 + i * 1.1 + q.uniform(-.04, .04), -.012 - i * .001, 1.55 + q.uniform(-.06, .06)), .92, 1.38, T(ry=q.uniform(-1.5, 1.5))) for i, k in enumerate((1, 6, 3))]; s.put(b, 'julisteet', 'window', 'wood', [box(0, -.01, 1.55, 1.5, .012, .7)], ghost=True, hp=20); return s
def sh_pyora():
    """Bicycle leaning against a wall."""
    s = town('sh_pyora'); b = MB(); L = T(0, -.22, 0, rx=-9)
    for x in (-.52, .52): W = L @ T(x, 0, .34) @ T(rx=90); b.tube([(math.cos(a) * .32, math.sin(a) * .32, 0) for a in np.linspace(0, 6.283, 21)], .018, 'rubber', 6, M=W); [b.tube([(0, 0, 0), (math.cos(a) * .31, math.sin(a) * .31, 0)], .004, 'chromep', 3, M=W, caps=False) for a in np.linspace(0, 6.283, 13)[:-1]]
    for p, q in (((-.52, .34), (-.1, .3)), ((-.1, .3), (-.2, .82)), ((-.52, .34), (-.2, .76)), ((-.18, .74), (.36, .8)), ((-.1, .3), (.38, .7)), ((.52, .34), (.34, .92))): b.tube([(p[0], 0, p[1]), (q[0], 0, q[1])], .015, 'black_', 5, M=L)
    b.tube([(.34, -.26, .98), (.36, -.1, .94), (.34, 0, .94), (.36, .1, .94), (.34, .26, .98)], .012, 'chromep', 5, M=L); b.box((-.21, 0, .86), (.24, .14, .06), 'leather', ch=.02, M=L); s.put(b, 'pyora', 'window', 'steel', [mbox(L, (0, 0, .45), (.8, .08, .42))], hp=20); return s
def sh_opaste():
    s = town('sh_opaste'); b = MB(); b.tube([(0, 0, -.1), (0, 0, 2.7)], .035, 'iron', 8)
    for z, k, r in ((2.5, 'katu0', 0), (2.26, 'katu3', 90)): [pict(b, k, (.42, -.014, z), .8, .2, T(rz=r) if q == 0 else T(rz=r) @ T(.84, 0, 0, rz=180)) for q in (0, 1)]; ybox(b, .02, .82, -.012, .012, z - .1, z + .1, 'iron', T(rz=r))
    s.put(b, 'tolppa', 'fixed', 'steel', [box(0, 0, 1.3, .04, .04, 1.35)]); return s
def sh_pysakki():
    """Stop of the tram: post with an enamel plate and a lamp."""
    s = town('sh_pysakki'); b = MB(); b.lathe([(.14, -.05), (.14, .06), (.05, .1), (.04, 2.9), (0, 2.94)], 'shdoor', 10); [pict(b, 't4', (0, -.05, 2.62), .46, .46, T(rz=r)) for r in (0, 180)]; ybox(b, -.24, .24, -.045, .045, 2.38, 2.86, 'iron'); [pict(b, k, (0, -.03, z), .28, .28, T(rz=r)) for r in (0, 180) for k, z in (('t1', 2.14), ('t2', 1.84))]; ybox(b, -.15, .15, -.026, .026, 1.68, 2.3, 'iron'); s.put(b, 'tolppa', 'fixed', 'steel', [box(0, 0, 1.45, .05, .05, 1.45)]); return s
if __name__ == '__main__':
    L = [(lambda k=k: blade(k)) for k in TUBE] + [(lambda k=k, t=t: flat(k, tube=t)) for k, t in (('hotelli', 'tubeblue'), ('kangas', 'tubered'), ('cafe', 'tubewhite'), ('hotel', 'tubeteal'), ('sekatavara', 'tubegold'), ('leivos', 'tubepink'))] + [(lambda k=k: small_(k)) for k in ('kuppi', 'kala', 'nuoli', 'sade', 'viuhka', 'kukka', 'taulu')]
    main('shvalot', L + [sh_lyhty, sh_seinalyhty, sh_lanka10, sh_lanka14, sh_vaate, sh_ratikka, sh_ratikkaR, sh_auto, sh_lehdet, sh_julisteet, sh_julisteet2, sh_pyora, sh_opaste, sh_pysakki])
