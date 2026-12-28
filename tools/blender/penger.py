"""The Railway Bank (Ardennes, winter): what is built into the bank. The passage under the halt with its cellar and two stairs, two kinds of small tunnel, the halt itself, stone steps, rails that hang over a gap, a chapel.
Run: tools/blender/build.sh penger.py pe_holvi pe_kaari pe_rumpu ...
Measures of the map: x = east, y = NORTH (-z of the game), z = height; the floor of the valley beside the bank is 0, the rails lie at TOP. src/maps/pengerplan.ts holds the same numbers."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from telakka import *
from kit44 import steps as treads
TOP, BH, ROCK, CAP = 7.0, 4.6, 'bruchstone', 'granite'  # height of the bank, half its width at the top
def arc(half, sp, rise, n=10): return [(-half * math.cos(math.pi * i / n), sp + rise * math.sin(math.pi * i / n)) for i in range(n + 1)]
def barrel(o, xc, half, sp, rise, y0, y1, holes=(), mat=ROCK, thick=.5):
    """Walls and vault of a passage along y. holes: (side, y0, y1, height) = doors in its walls."""
    P = arc(half, sp, rise)
    for sg in (-1, 1):
        hs = sorted((a, e, h) for g, a, e, h in holes if g == sg); cuts = [y0] + [v for a, e, _ in hs for v in (a, e)] + [y1]; x = xc + sg * half
        for a, e in zip(cuts[::2], cuts[1::2]):
            if e - a > .02: face(o.b, [(x, a, 0), (x, e, 0), (x, e, sp), (x, a, sp)], mat, (-sg, 0, 0), 2.2); block_(o, *sorted((x, x + sg * thick)), a, e, -.4, sp)
        for a, e, h in hs:
            if h < sp - .02: face(o.b, [(x, a, h), (x, e, h), (x, e, sp), (x, a, sp)], mat, (-sg, 0, 0), 2.2); block_(o, *sorted((x, x + sg * .5)), a, e, h, sp)
            [face(o.b, [(x, q, 0), (x + sg * .5, q, 0), (x + sg * .5, q, min(h, sp)), (x, q, min(h, sp))], CAP, (0, n, 0), 1.2) for q, n in ((a, 1), (e, -1))]; face(o.b, [(x, a, min(h, sp)), (x, e, min(h, sp)), (x + sg * .5, e, min(h, sp)), (x + sg * .5, a, min(h, sp))], CAP, (0, 0, -1), 1.2)
    [block_(o, *sorted((xc + sg * half, xc + sg * (half + thick))), y0, y1, sp, TOP - .3) for sg in (-1, 1)]; n = max(1, round((y1 - y0) / 2.4))
    for (a, za), (e, ze) in zip(P, P[1:]):
        for j in range(n): p, q = y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n; face(o.b, [(xc + a, p, za), (xc + e, p, ze), (xc + e, q, ze), (xc + a, q, za)], mat, (-(a + e) / 2, 0, -1), 2.2)
        block_(o, xc + a, xc + e, y0, y1, max(za, ze) - .02 if rise < .5 else (za + ze) / 2, TOP - .3)
    for q in range(1, round((y1 - y0) / 4.5)):  # ribs of hewn stone
        y = y0 + (y1 - y0) * q / round((y1 - y0) / 4.5)
        for (a, za), (e, ze) in zip(P, P[1:]): strut(o.b, (xc + a * .985, y, za * .99), (xc + e * .985, y, ze * .99), .42, .12, CAP)
def front(o, xc, half, sp, rise, y, ny, wide, top=TOP + .55, mat=ROCK):
    """The outer face of a tunnel with its arch, looking along ny (1 = north). Then the wings that hold back the bank."""
    P = arc(half, sp, rise); d = .7; yb = y - ny * d
    for (a, za), (e, ze) in zip(P, P[1:]): face(o.b, [(xc + a, y, za), (xc + e, y, ze), (xc + e, y, top), (xc + a, y, top)], mat, (0, ny, 0), 2.2)
    n = len(P) - 1
    for i in range(n):
        (a, za), (e, ze) = P[i], P[i + 1]; m = V(((a + e) / 2, 0, (za + ze) / 2)); r = math.degrees(math.atan2(ze - za, e - a)); o.b.box((xc + m.x * 1.06, y + ny * .06, sp + (m.z - sp) * 1.07 + .05), (math.hypot(e - a, ze - za) + .03, .3, .42), CAP, (0, -r, 0), ch=.02)
    for sg in (-1, 1):
        x0, x1 = sorted((xc + sg * half, xc + sg * (half + wide))); face(o.b, [(x0, y, 0), (x1, y, 0), (x1, y, top), (x0, y, top)], mat, (0, ny, 0), 2.2); [o.b.box((xc + sg * (half + .22), y + ny * .06, sp * (k + .5) / 4), (.44 + .1 * (k % 2), .3, sp / 4 - .02), CAP, ch=.02) for k in range(4)]
        block_(o, x0, x1, *sorted((y, yb)), -.4, top)
    x0, x1 = xc - half - wide, xc + half + wide; block_(o, x0, x1, *sorted((y, yb)), sp + rise, top); face(o.b, [(x0, yb, TOP - .3), (x1, yb, TOP - .3), (x1, yb, top), (x0, yb, top)], mat, (0, -ny, 0), 2.2)
    m = max(2, round((x1 - x0) / 1.3)); [o.b.box((x0 + (x1 - x0) * (i + .5) / m, (y + yb) / 2, top + .08), ((x1 - x0) / m - .02, d + .2, .18), CAP, ch=.02) for i in range(m)]; o.b.box(((x0 + x1) / 2, (y + yb) / 2, top + .2), (x1 - x0 - .1, d + .02, .08), 'snowcap', ch=.03)
def wings(o, xc, half, y, ny, run, wide, mat=ROCK):
    """Walls beside the way into a tunnel; they go down with the slope of the bank."""
    ye = y + ny * run; z0, z1 = TOP + .1, .55
    for sg in (-1, 1):
        a, e = xc + sg * half, xc + sg * (half + wide); face(o.b, [(a, y, 0), (a, ye, 0), (a, ye, z1), (a, y, z0)], mat, (-sg, 0, 0), 2.2); face(o.b, [(e, y, 0), (e, ye, 0), (e, ye, z1), (e, y, z0)], mat, (sg, 0, 0), 2.2); face(o.b, [(a, ye, 0), (e, ye, 0), (e, ye, z1), (a, ye, z1)], mat, (0, ny, 0), 2.2)
        N = 6
        for i in range(N):
            p, q = y + ny * run * i / N, y + ny * run * (i + 1) / N; za, zb = z0 + (z1 - z0) * i / N, z0 + (z1 - z0) * (i + 1) / N; block_(o, *sorted((a, e)), *sorted((p, q)), -.4, (za + zb) / 2)
        M = T((a + e) / 2, (y + ye) / 2, (z0 + z1) / 2, rx=math.degrees(math.atan2((z1 - z0), run)) * ny); L = math.hypot(run, z1 - z0); m = max(2, round(L / 1.1)); [o.b.box((0, -L / 2 + L * (i + .5) / m, .06), (wide + .14, L / m - .02, .2), CAP, M=M, ch=.02) for i in range(m)]; o.b.box((0, 0, .19), (wide, L, .1), 'snowcap', M=M, ch=.03)
def lid(o, rects, holes, z=TOP + .03, mat='snowcap', th=.3):
    """Ground over what is hollow, with openings for the stairs."""
    R = list(rects)
    for h in holes: R = [t for r in R for t in sub(r, h)]
    for x0, x1, y0, y1 in R: face(o.b, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, (0, 0, 1), 2.2); block_(o, x0, x1, y0, y1, z - th, z)
def ground(o, x0, x1, y0, y1, mat='cobble', z=.02): face(o.b, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, (0, 0, 1), 2.2); block_(o, x0, x1, y0, y1, z - .5, z)
def small(name, half, sp, rise):
    """A tunnel through the bank, wings at both ends. Origin: middle, floor of the valley."""
    s = Set(name); s.ground = False; s.sky = lambda p: .45 if abs(p[1]) < BH - .8 and p[2] < TOP - .6 else 1; o = B2(); y = BH; W = 1.3; barrel(o, 0, half, sp, rise, -y + .05, y - .05, thick=1.5); ground(o, -half - .3, half + .3, -y - 5.6, y + 5.6)
    for ny in (-1, 1): front(o, 0, half, sp, rise, ny * y, ny, W); wings(o, 0, half, ny * y, ny, 5.4, W)
    o.put(s, 'stein'); o = B2(); lid(o, [(-half - W - .9, half + W + .9, -y + .7, y - .7)], (), TOP + .03, 'snowcap'); o.put(s, 'deckel'); return s
def pe_kaari():
    s = small('pe_kaari', 2.25, 1.9, 1.75); b = MB(); [ybox(b, sx * 2.05 - .2, sx * 2.05 + .2, -BH - 1.2, -BH - .8, 0, .7, CAP) for sx in (-1, 1)]; s.put(b, 'prell', 'fixed', 'stone', [box(sx * 2.05, -BH - 1.0, .35, .2, .2, .35) for sx in (-1, 1)]); return s
def pe_rumpu(): return small('pe_rumpu', 1.3, 1.65, .85)
# ------------------------------------------------------------------ under the halt
HN, HS, PW = 20.6, -5.2, 2.6; EX, EY = (3.0, 14.9), (3.1, 5.2); WX, WY = (-20.1, -9.0), (11.35, 13.4); CE = (-9.0, -3.1, 9.2, 15.6); G_ = .68  # passage: north and south face, half width; the two flights; the cellar
def flight(o, xb, d, y0, y1, xt):
    """Stair from its foot at xb up to TOP at xt, between walls. Returns nothing; the hole above it is left by lid()."""
    n = 41; run = abs(xt - xb) / n; h = TOP / n
    for i in range(n): p, q = xb + d * i * run, xb + d * (i + 1) * run; u, v = sorted((p, q)); face(o.b, [(p, y0, i * h), (p, y1, i * h), (p, y1, (i + 1) * h), (p, y0, (i + 1) * h)], CAP, (-d, 0, 0), 3); face(o.b, [(u, y0, (i + 1) * h), (v, y0, (i + 1) * h), (v, y1, (i + 1) * h), (u, y1, (i + 1) * h)], CAP, (0, 0, 1), 3)
    slide(o, xb, 0, xt, TOP, y0, y1, .8); under(o, xb, 0, xt, TOP, y0, y1, -.4)
def pe_holvi():
    """The passage under the halt: a road tunnel from the fields to the forest, a cellar beside it, a stair up to the platform and one to the goods yard."""
    s = Set('pe_holvi'); s.ground = False; o = B2(); P = (PW, 2.0, 2.0); ew = (EX[1] - 10.2, EX[1]); ww = (WX[0], WX[0] + 10.2)
    well = lambda x, y: (EX[0] + 6.8 < x < EX[1] and EY[0] < y < EY[1]) or (WX[0] < x < WX[1] - 6.4 and WY[0] < y < WY[1])
    s.sky = lambda p: 1 if p[2] > TOP - .5 or p[1] > HN - .6 or p[1] < HS + .6 or well(p[0], p[1]) else .5
    barrel(o, 0, PW, 2.0, 2.0, HS + .05, HN - .05, [(1, EY[0], EY[1], 2.0), (-1, 11.4, 13.35, 2.0)]); ground(o, -PW - .3, PW + .3, HS - 5.8, HN + 5.8); front(o, 0, PW, 2.0, 2.0, HN, 1, 1.4); front(o, 0, PW, 2.0, 2.0, HS, -1, 1.4); wings(o, 0, PW, HN, 1, 5.4, 1.4); wings(o, 0, PW, HS, -1, 5.4, 1.4); o.put(s, 'holvi'); o = B2()
    # the stair to the platform
    x0, x1 = PW + .5, EX[1]; (y0, y1) = EY; ground(o, PW, 4.75, y0, y1, CAP); flight(o, 4.7, 1, y0, y1, 14.9); zc = lambda x: 2.75
    for y, n in ((y0, 1), (y1, -1)): face(o.b, [(PW + .5, y, 0), (x1, y, 0), (x1, y, TOP), (PW + .5, y, TOP)], ROCK, (0, n, 0), 2.2); block_(o, PW + .5, x1, *sorted((y, y - n * .4)), -.4, TOP)
    xo = EX[0] + 6.6; N = 5
    for i in range(N): a, e = PW + .5 + (xo - PW - .5) * i / N, PW + .5 + (xo - PW - .5) * (i + 1) / N; z = min(TOP - .35, 2.55 + max(0, e - 4.7) * G_); za = min(TOP - .35, 2.55 + max(0, a - 4.7) * G_); face(o.b, [(a, y0, z), (e, y0, z), (e, y1, z), (a, y1, z)], CAP, (0, 0, -1), 1.6); face(o.b, [(a, y0, za), (a, y1, za), (a, y1, z), (a, y0, z)], CAP, (1, 0, 0), 1.6) if z > za else 0; block_(o, a, e, y0, y1, z, TOP)
    o.put(s, 'treppe_o'); o = B2()
    # the cellar and the stair to the goods yard
    a, e, p, q = CE; ground(o, a, -PW, p, q, CAP); hw = 2.75
    for y, n in ((p, 1), (q, -1)): face(o.b, [(a, y, 0), (-PW - .5, y, 0), (-PW - .5, y, hw), (a, y, hw)], ROCK, (0, n, 0), 2.2); block_(o, a, -PW - .5, *sorted((y, y - n * .5)), -.4, TOP - .3)
    for y2, y3 in ((p, WY[0]), (WY[1], q)): face(o.b, [(a, y2, 0), (a, y3, 0), (a, y3, hw), (a, y2, hw)], ROCK, (1, 0, 0), 2.2); block_(o, a - .4, a, y2, y3, -.4, TOP - .3)
    for y2, y3 in ((p, 11.4), (13.35, q)): face(o.b, [(-PW - .5, y2, 0), (-PW - .5, y3, 0), (-PW - .5, y3, hw), (-PW - .5, y2, hw)], ROCK, (-1, 0, 0), 2.2)
    face(o.b, [(-PW - .5, 11.4, 2.0), (-PW - .5, 13.35, 2.0), (-PW - .5, 13.35, hw), (-PW - .5, 11.4, hw)], ROCK, (-1, 0, 0), 2.2); face(o.b, [(a, WY[0], 2.45), (a, WY[1], 2.45), (a, WY[1], hw), (a, WY[0], hw)], ROCK, (1, 0, 0), 2.2)
    face(o.b, [(a, p, hw), (-PW - .5, p, hw), (-PW - .5, q, hw), (a, q, hw)], 'planks', (0, 0, -1), 2.2); block_(o, a, -PW - .5, p, q, hw, TOP - .3); [o.b.box(((a - PW - .5) / 2, p + (q - p) * (k + .5) / 6, hw - .12), (-PW - .5 - a, .2, .24), 'balken') for k in range(6)]
    o.b.box((-6.2, 10.6, hw / 2), (.5, .5, hw), CAP, ch=.03); block_(o, -6.45, -5.95, 10.35, 10.85, 0, hw); (y0, y1) = WY; xb = a - .9; ground(o, xb, a, y0, y1, CAP); flight(o, xb, -1, y0, y1, WX[0])
    for y, n in ((y0, 1), (y1, -1)): face(o.b, [(WX[0], y, 0), (a, y, 0), (a, y, TOP), (WX[0], y, TOP)], ROCK, (0, n, 0), 2.2); block_(o, WX[0], a, *sorted((y, y - n * .4)), -.4, TOP)
    xo2 = a - 6.2
    for i in range(N): u, v = a + (xo2 - a) * i / N, a + (xo2 - a) * (i + 1) / N; z = min(TOP - .35, 2.45 + max(0, xb - v) * G_); za = min(TOP - .35, 2.45 + max(0, xb - u) * G_); face(o.b, [(v, y0, z), (u, y0, z), (u, y1, z), (v, y1, z)], CAP, (0, 0, -1), 1.6); face(o.b, [(u, y0, za), (u, y1, za), (u, y1, z), (u, y0, z)], CAP, (-1, 0, 0), 1.6) if z > za else 0; block_(o, *sorted((u, v)), y0, y1, z, TOP)
    o.put(s, 'keller'); o = B2()
    # what lies over all this
    lid(o, [(-PW - 2.2, PW + 2.2, HS + .7, HN - .7), (PW + 2.2, EX[1] + .4, EY[0] - 1.6, EY[1] + 1.95), (CE[0] - 1.15, -PW - 2.2, CE[2] - 1.45, CE[3] + 1.45), (WX[0] - .4, CE[0] - 1.15, WY[0] - 1.5, WY[1] + 1.65)], [(xo, EX[1], *EY), (WX[0], xo2, *WY)]); o.put(s, 'deckel')
    # walls round the two openings, a small roof over each
    for id, (xa, xe), (y0, y1), sg in (('o', (xo, EX[1]), EY, 1), ('w', (WX[0], xo2), WY, -1)):
        o = B2(); xk = xa if sg > 0 else xe
        for y in (y0 - .2, y1 + .2): ybox(o.b, xa, xe - .0, y - .2, y + .2, TOP - .3, TOP + .95, ROCK); ybox(o.b, xa - .04, xe + .04, y - .25, y + .25, TOP + .95, TOP + 1.07, CAP); block_(o, xa, xe, y - .2, y + .2, TOP - .3, TOP + 1.05)
        x2, x3 = sorted((xk, xk - sg * .4)); ybox(o.b, x2, x3, y0 - .4, y1 + .4, TOP - .3, TOP + .95, ROCK); ybox(o.b, x2 - .04, x3 + .04, y0 - .45, y1 + .45, TOP + .95, TOP + 1.07, CAP); block_(o, x2, x3, y0 - .4, y1 + .4, TOP - .3, TOP + 1.05); o.put(s, 'br' + id); b = MB(); B = []; H = TOP + 3.1; ym = (y0 + y1) / 2
        for x in (xa + .15, xe - .15):
            for y in (y0 - .2, y1 + .2): b.box((x, y, (TOP + 1 + H) / 2), (.16, .16, H - TOP - 1), 'balken'); B.append(box(x, y, (TOP + 1 + H) / 2, .08, .08, (H - TOP - 1) / 2))
        for y in (y0 - .2, y1 + .2): b.box(((xa + xe) / 2, y, H), (xe - xa + .5, .16, .18), 'balken')
        w = (y1 - y0) / 2 + .65; sl = math.degrees(math.atan2(.9, w)); [(b.box((0, 0, 0), (xe - xa + .9, math.hypot(w, .9) + .06, .07), 'planks', M=T((xa + xe) / 2, ym + g * w / 2, H + .5, rx=-g * sl)), b.box((0, 0, .1), (xe - xa + .94, math.hypot(w, .9) + .1, .16), 'snowcap', M=T((xa + xe) / 2, ym + g * w / 2, H + .5, rx=-g * sl), ch=.05), B.append(mbox(T((xa + xe) / 2, ym + g * w / 2, H + .54, rx=-g * sl), (0, 0, 0), ((xe - xa) / 2 + .45, math.hypot(w, .9) / 2, .1)))) for g in (-1, 1)]
        s.put(b, 'dach' + id, 'fixed', 'wood', B)
    # things to kneel behind: the passage is long
    for i, (x, y, w, d, h) in enumerate(((-1.7, 7.2, 1.5, 1.2, 1.3), (1.75, 15.4, 1.4, 1.2, 1.25), (1.8, 0.2, 1.4, 1.3, 1.3), (-8.2, 14.9, 1.4, 1.2, 1.2), (-4.2, 9.9, 1.3, 1.1, 1.0))): b = MB(); crate_(b, x, y, .02, w, d, h, i); s.put(b, f'ki{i}', 'fixed', 'wood', [box(x, y, h / 2, w / 2, d / 2, h / 2)], inner=True)
    bulb(s, 0, 8.5, 3.7, 'l1'); bulb(s, 0, 17, 3.7, 'l2'); bulb(s, 0, -1.5, 3.7, 'l3'); bulb(s, -5.2, 13.6, 2.3, 'l4'); bulb(s, -7.4, 11.0, 2.3, 'l6'); bulb(s, 6.4, 4.15, 3.2, 'l5'); return s
def pe_portaat():
    """Stone steps down the southern slope of the bank, on a wall of their own. Origin: top edge, floor of the valley below; they run to the south."""
    s = Set('pe_portaat'); o = B2(); n = 41; L = 10.3; run, h, w = L / n, TOP / n, .95; o_ = o.b
    for i in range(n):
        y = -.9 - i * run; z = TOP - i * h; face(o_, [(-w, y - run, z - h), (w, y - run, z - h), (w, y, z - h), (-w, y, z - h)], CAP, (0, 0, 1), 3); face(o_, [(-w, y, z - h), (w, y, z - h), (w, y, z), (-w, y, z)], CAP, (0, -1, 0), 3)
    face(o_, [(-w, -.9, TOP), (w, -.9, TOP), (w, .4, TOP), (-w, .4, TOP)], CAP, (0, 0, 1), 3); block_(o, -w - .35, w + .35, -.9, .4, -.4, TOP)
    M = T(0, -.9 - L / 2, TOP / 2, rx=math.degrees(math.atan2(TOP, L))); o.B.append(mbox(M, (0, 0, -.4), (w, math.hypot(L, TOP) / 2, .4))); under(o, -.9 - L, 0, -.9, TOP, -w, w, -.4, False)
    for sg in (-1, 1):
        a, e = sg * w, sg * (w + .36); N = 8
        for x, nx in ((a, -sg), (e, sg)): face(o_, [(x, -.9 - L, -.2), (x, .4, -.2), (x, .4, TOP + .55), (x, -.9, TOP + .55), ][:4], ROCK, (nx, 0, 0), 2.2) if False else [face(o_, [(x, -.9 - L + L * i / N, -.2), (x, -.9 - L + L * (i + 1) / N, -.2), (x, -.9 - L + L * (i + 1) / N, .55 + TOP * (i + 1) / N), (x, -.9 - L + L * i / N, .55 + TOP * i / N)], ROCK, (nx, 0, 0), 2.2) for i in range(N)]
        [block_(o, *sorted((a, e)), -.9 - L + L * i / N, -.9 - L + L * (i + 1) / N, -.4, .55 + TOP * (i + .5) / N) for i in range(N)]; face(o_, [(a, -.9 - L, -.2), (e, -.9 - L, -.2), (e, -.9 - L, .55), (a, -.9 - L, .55)], ROCK, (0, -1, 0), 2.2)
        M2 = T((a + e) / 2, -.9 - L / 2, TOP / 2 + .55, rx=math.degrees(math.atan2(TOP, L))); K = math.hypot(L, TOP); [o_.box((0, -K / 2 + K * (i + .5) / 11, .05), (.46, K / 11 - .02, .14), CAP, M=M2, ch=.02) for i in range(11)]; o_.box((0, 0, .15), (.4, K, .08), 'snowcap', M=M2, ch=.03)
    o.put(s, 'treppe'); return s
def pe_kappeli():
    """A small chapel on its hill: walls of quarry stone, slate, a turret with a bell and a spire that one sees from everywhere. A door in the west gable, one in the southern wall. Benches to kneel behind."""
    s = town('pe_kappeli'); W, D, F, Z, P = 9.4, 5.8, .36, 3.5, 50; o = Shell(s, W, D, .5, 1.6); x0, x1, y0, y1 = inner(o); g = (F + 1.0, F + 2.7); wk = dict(style='none', sill=None, rev='whitel', frame='balken', deep=.2)
    o.storey(0, F, Z, ROCK, 'whitel', {'s': [(-2.4, .8, *g, wk), (2.6, .8, *g, wk)], 'n': [(-2.6, .8, *g, wk), (0, .8, *g, wk), (2.6, .8, *g, wk)]}, {'o': [(0, 1.3, 2.3)], 's': [(.2, 1.1, 2.15)]}, 31, core=ROCK, mat='stone')
    for d, m in (('e', 32), ('o', 33)): slategable(s, 'g' + d, sides(W, D)['seno'.index(d)], D, Z, P, .4, [], m, out=ROCK)
    door(s, 'dw', o.F['o'], o.u('o', 0), 1.22, 2.26, o.th, 'laden', 100, 1, F, 'balken'); door(s, 'ds', o.F['s'], o.u('s', .2), 1.04, 2.1, o.th, 'laden', 98, -1, F, 'balken'); simpledeck(s, 'fl', o, F, 'granite', 2, 1, kind='fixed'); collar(s, 'co', W, D, Z, P, 4, 1.6); roof_(s, W, D, Z, P, 4, 2)
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, ROCK)] + treads(b, sides(W, D)[3], o.u('o', 0) + o.th, 2.0, F, 2, CAP, run=.36) + treads(b, sides(W, D)[0], o.u('s', .2), 1.7, F, 2, CAP, run=.36); [ybox(b, sx * (W / 2) - .28, sx * (W / 2) + .28, sy * (D / 2 + .3) - .32, sy * (D / 2 + .3) + .32, -.4, 2.5, ROCK) for sx in (-1, 1) for sy in (-1, 1)]; B += [box(sx * W / 2, sy * (D / 2 + .3), 1.05, .28, .32, 1.45) for sx in (-1, 1) for sy in (-1, 1)]; s.put(b, 'base', 'fixed', 'rock', B)
    # turret
    xt, hw, zb = -2.7, .85, Z + 2.1; b = MB(); [quad(b, p, 'schiefer', None, cell=1.0) for p in ([(xt - hw, -hw, zb), (xt + hw, -hw, zb), (xt + hw, -hw, zb + 2.0), (xt - hw, -hw, zb + 2.0)], [(xt + hw, -hw, zb), (xt + hw, hw, zb), (xt + hw, hw, zb + 2.0), (xt + hw, -hw, zb + 2.0)], [(xt + hw, hw, zb), (xt - hw, hw, zb), (xt - hw, hw, zb + 2.0), (xt + hw, hw, zb + 2.0)], [(xt - hw, hw, zb), (xt - hw, -hw, zb), (xt - hw, -hw, zb + 2.0), (xt - hw, hw, zb + 2.0)])]
    z2 = zb + 2.0; z3 = z2 + 1.35; [b.box((xt + sx * (hw - .09), sy * (hw - .09), (z2 + z3) / 2), (.18, .18, z3 - z2), 'balken') for sx in (-1, 1) for sy in (-1, 1)]; b.box((xt, 0, z2), (2 * hw + .16, 2 * hw + .16, .1), 'balken'); b.box((xt, 0, z3), (2 * hw + .3, 2 * hw + .3, .14), 'balken'); bell(b, xt, 0, z3 - .1, .36, 'brass'); e = hw + .28; zt = z3 + 4.6; c = [(xt - e, -e, z3 + .05), (xt + e, -e, z3 + .05), (xt + e, e, z3 + .05), (xt - e, e, z3 + .05)]
    [tri(b, [c[i], c[(i + 1) % 4], (xt, 0, zt)], 'schiefer', V(((c[i][0] + c[(i + 1) % 4][0]) / 2 - xt, (c[i][1] + c[(i + 1) % 4][1]) / 2, .3)), .8) for i in range(4)]; quad(b, c[::-1], 'planks', None, cell=2); [b.tube([(xt, 0, zt - .1), (xt, 0, zt + .9)], .03, 'iron', 6), b.sphere((xt, 0, zt + .3), .1, 'brass')]
    s.put(b, 'turm', 'fixed', 'wood', [box(xt, 0, (zb + z2) / 2, hw, hw, 1.0)] + [box(xt, 0, z3 + 4.6 * (k + .5) / 4, e * (1 - (k + .5) / 4), e * (1 - (k + .5) / 4), .57) for k in range(4)])
    # inside
    b = MB(); ybox(b, 3.2, 3.9, -.9, .9, F, F + 1.0, ROCK); ybox(b, 3.1, 4.0, -1.0, 1.0, F + 1.0, F + 1.1, CAP); s.put(b, 'altar', 'fixed', 'stone', [box(3.55, 0, F + .55, .45, 1.0, .55)]); [bench(s, f'b{i}', x, sy * 1.45, F, 1.7) for i, (x, sy) in enumerate(((1.6, 1), (.1, 1), (-1.4, 1), (2.1, -1)))]; bulb(s, 0, 0, Z + .2, 'l'); return s
def pe_kiskot():
    """The rails hang over the breach, with the sleepers that did not fall. Origin: middle of the breach, height of the rails."""
    s = Set('pe_kiskot'); s.ground = False; b = MB(); H = 17.0; q = random.Random(4); z = lambda x, k: -2.3 * (1 - (x / H) ** 2) ** 1.25 - (.25 * k * math.cos(x * .09) if abs(x) < H - 1 else 0)
    for k, y in enumerate((-.76, .76)):
        P = [(x, y + .12 * math.sin(x * .21 + k), .12 + z(x, k)) for x in np.linspace(-H, H, 19)]
        for a, e in zip(P, P[1:]): strut(b, a, e, .07, .14, 'steel')
    for i in range(52):
        x = -H + .4 + i * (2 * H - .8) / 51
        if q.random() < .45: continue
        a, e = z(x, 0), z(x, 1); b.box((x, 0, (a + e) / 2 - .03), (.24, 2.5, .15), 'darkwood', (math.degrees(math.atan2(e - a, 1.5)) + q.uniform(-6, 6), math.degrees(math.atan2(z(x - .2, 0) - z(x + .2, 0), .4)), q.uniform(-7, 7)), ch=0)
    s.put(b, 'a', 'fixed', 'steel', [box(sg * (2 + 4 * i), 0, z(2 + 4 * i, 0) + .05, 2, .9, .1) for sg in (-1, 1) for i in range(4)], ghost=True); return s
def cap_(b, L, w, z, th, seed, n=9):
    """Snow lying on a wall, thin at the ends."""
    R = []
    for i in range(n + 1): x = -L / 2 + L * i / n; k = .35 if i in (0, n) else 1; h = z(x) if callable(z) else z; q = .5 + .5 * nz(x * 1.3 + seed, 2); R.append([(x, -w, h - .06), (x, -w * .8, h + th * k * .7), (x, 0, h + th * k * (.9 + .3 * q)), (x, w * .8, h + th * k * .7), (x, w, h - .06)][::-1])
    b.loft(R, 'snowcap', True, False)
def pe_muuri():
    """Low wall of field stones with snow on it, four metres. Light, because it stands in long rows on the fields."""
    s = Set('pe_muuri'); b = MB(); L, t = 4.0, .29; q = random.Random(5); f = lambda x: .92 + .08 * nz(x * 2.1, 3); R = []
    for i in range(11): x = -L / 2 + L * i / 10; w = .05 * nz(x * 1.7, 1); R.append([(x, -t - .07 + w, -.45), (x, -t + w, f(x) * .5), (x, -t * .75 + w, f(x)), (x, t * .75 + w, f(x)), (x, t + w, f(x) * .5), (x, t + .07 + w, -.45)][::-1])
    b.loft(R, ROCK, True, True); [rock(b, (-L / 2 + L * (i + q.random()) / 7, (-1) ** i * .2, .25 + .5 * q.random()), q.uniform(.17, .25), i, (1.2, .8, .7), ROCK, 6, 4) for i in range(7)]; cap_(b, L, t * .95, f, .12, 1)
    s.put(b, 'a', 'panel', 'rock', [box(-L / 4 * sg, 0, .24, L / 4, t, .72) for sg in (-1, 1)]); return s
def pe_sakit():
    """Breastwork of sandbags, 3.4 m, light."""
    s = Set('pe_sakit'); b = MB(); L, q = 3.4, random.Random(3); n = 7
    for r in range(5):
        for k in range(n - (r == 4)):
            x = -L / 2 + L * (k + (.72 if r % 2 else .4)) / n + q.uniform(-.02, .02); l, w, h = .54, .27 - .012 * r, .1; z = .09 + r * .165; M = T(x, q.uniform(-.02, .02), z, rz=q.uniform(-5, 5), ry=q.uniform(-3, 3)); R = []
            for u, sc in ((-1, .45), (-.8, .92), (0, 1.05), (.8, .92), (1, .45)): R.append([M @ V((u * l / 2, w * sc * math.cos(a), h * sc * (.75 if math.sin(a) < 0 else 1) * math.sin(a))) for a in [math.pi / 3 * j + .5 for j in range(6)]])
            b.loft(R, 'burlap', True, True)
    cap_(b, L - .1, .24, 5 * .165, .1, 4); s.put(b, 'a', 'panel', 'sandbag', [box(-L / 4 * sg, 0, .42, L / 4, .26, .44) for sg in (-1, 1)], hp=190); return s
if __name__ == '__main__': main('penger', [pe_kiskot, pe_muuri, pe_sakit, pe_holvi, pe_kaari, pe_rumpu, pe_portaat, pe_kappeli])
