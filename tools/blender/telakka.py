"""Dockyard Island: three dry docks cut into granite, side by side, with their quays, gates, stairs and the culverts under the quays. Each of the three rows is two models (west, east), because a model may reach 32 m from its middle at most.
Run: FF_SUMMER=1 tools/blender/build.sh telakka.py tk_1w tk_1e ...
Everything is written in the measures of the map: x = east, y = NORTH (-z of the game), z = height over the sea. src/maps/telakkaplan.ts holds the same numbers."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eifel import *
from kitcity import rail, ybox, bulb
from laiva import face, swall, port, steeldoor, stairs as steps, rails, deckboxes, winch, cowl, bitts, mast, coaming, wire, cutrect
Q, F = 2.2, -5.8  # quay, floor of the docks
LV, RUN = (-2.6, -1.4, -.2, 1.0, Q), .8  # the steps in the walls ("altars"): their heights, how deep each is
WEST, MID, EAST = -84.0, -20.0, 44.0
DOCK = {1: (52, 8, 14), 2: (0, 12, 30), 3: (-52, 8, 14)}  # middle, half width of the floor, inner end
STAIR = {1: ((1, -68, 1), (-1, 6, -1)), 2: ((1, 22, -1), (-1, -68, 1)), 3: ((1, -66, 1), (-1, 4, -1))}  # side (1 = north wall), x of the top, direction in which it goes down
SW_, SL, SN, ST = 2.0, 15.5, 42, .28  # stairs: width, length of the bay with a landing at the top and room at the foot, steps, tread
HEAD, HT = 2.6, .3  # the wide stair at the inner end: half width, tread
CULV = {'n': (-46, 12, 44), 's': (4, -27.4, -12)}; CW, CH = 1.3, 2.45  # culverts: x of the middle, from y to y; half width, height
WELL = {'n': (-44.4, -42.2, 19.6, 33.0), 's': (.2, 2.4, -37.2, -23.8)}  # shafts with the stair of the two pump houses: x0, x1, y0, y1
OVER = {'n': (-50, -40, 17.4, 38.6), 's': (-2, 8, -38.6, -17.4)}  # paved over the culverts and round the shafts
def prof(k, t):
    """Height of the dock wall t metres from the middle, where no stair is."""
    a = DOCK[k][1]
    if t < a: return F
    for i, z in enumerate(LV):
        if t < a + RUN * (i + 1) - 1e-6 or i == 4: return z
class B2:
    """A bag for faces and boxes of one piece."""
    def __init__(o): o.b = MB(); o.B = []
    def put(o, s, id, kind='fixed', mat='stone', **k): s.put(o.b, id, kind, mat, o.B, **k)
def block_(o, x0, x1, y0, y1, z0, z1): o.B.append(box((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2))
WALL, TREAD, PAVE, EDGE = 'ashlar', 'granite', 'cobble', 'granite'
def riser(o, x0, x1, y, z0, z1, sg, holes=(), mat=WALL):
    """Upright face along x at y, looking to the middle of the dock (sg = side of the wall). holes: (x0, x1, height)."""
    cuts = [x0]
    for a, e, h in sorted(holes):
        if e <= x0 or a >= x1: continue
        cuts += [max(a, x0), min(e, x1)]; face(o.b, [(max(a, x0), y, z0 + h), (min(e, x1), y, z0 + h), (min(e, x1), y, z1), (max(a, x0), y, z1)], mat, (0, -sg, 0), 2.6)
    cuts.append(x1)
    for a, e in zip(cuts[::2], cuts[1::2]):
        if e - a > .02: face(o.b, [(a, y, z0), (e, y, z0), (e, y, z1), (a, y, z1)], mat, (0, -sg, 0), 2.6)
def flatz(o, x0, x1, y0, y1, z, mat, cell=2.6): face(o.b, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, (0, 0, 1), cell)
def endcap(o, x, nx, k, sg, za, ts):
    """Closes the step at x between a high part (height za(t)) and the altars beside it; nx = towards the low part."""
    c = DOCK[k][0]
    for a, e in zip(ts, ts[1:]):
        m = (a + e) / 2; hi, lo = za(m), prof(k, m)
        if abs(hi - lo) > .02: face(o.b, [(x, c + sg * a, min(hi, lo)), (x, c + sg * e, min(hi, lo)), (x, c + sg * e, max(hi, lo)), (x, c + sg * a, max(hi, lo))], WALL, (nx if hi > lo else -nx, 0, 0), 2.0)
def sub(r, c):
    """Rectangle r without rectangle c (both x0, x1, y0, y1)."""
    x0, x1, y0, y1 = r; a, e, p, q = max(c[0], x0), min(c[1], x1), max(c[2], y0), min(c[3], y1)
    return [r] if a >= e or p >= q else [t for t in ((x0, a, y0, y1), (e, x1, y0, y1), (a, e, y0, p), (a, e, q, y1)) if t[1] - t[0] > .02 and t[3] - t[2] > .02]
def altars(s, k, sg, x0, x1, id, holes=()):
    """A stretch of dock wall with its steps."""
    o = B2(); c, a, _ = DOCK[k]; z = F
    for i, t in enumerate(LV):
        y = a + RUN * i; riser(o, x0, x1, c + sg * y, z, t, sg, holes if i == 0 else ()); y0, y1 = sorted((c + sg * y, c + sg * (y + RUN)))
        if i < 4: flatz(o, x0, x1, y0, y1, t, TREAD); block_(o, *((x0, x1) if i or not holes else (x0, x1)), *sorted((c + sg * y, c + sg * (a + RUN * 4))), z - (.4 if i == 0 else 0), t) if i or not holes else [block_(o, p, q, *sorted((c + sg * y, c + sg * (a + RUN * 4))), z - .4, t) for p, q in gaps(x0, x1, holes)] + [block_(o, h[0], h[1], *sorted((c + sg * y, c + sg * (a + RUN * 4))), F + h[2], t) for h in holes if h[0] >= x0 and h[1] <= x1]
        z = t
    o.put(s, id)
def gaps(x0, x1, holes):
    c = [x0]
    for h in sorted(holes):
        if h[0] >= x0 and h[1] <= x1: c += [h[0], h[1]]
    c.append(x1); return [(p, q) for p, q in zip(c[::2], c[1::2]) if q - p > .02]
def slide(o, x0, z0, x1, z1, y0, y1, th=.5):
    """Sloping box under a flight of stairs from (x0, z0) to (x1, z1)."""
    if x1 < x0: x0, z0, x1, z1 = x1, z1, x0, z0
    L = math.hypot(x1 - x0, z1 - z0); M = T((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, ry=-math.degrees(math.atan2(z1 - z0, x1 - x0))); o.B.append(mbox(M, (0, 0, -th / 2), (L / 2, (y1 - y0) / 2, th / 2)))
def stairbay(s, k, sg, xt, d, id):
    """Stair along the wall: from the quay at xt down to the floor in direction d, cut into the altars."""
    o = B2(); c, a, _ = DOCK[k]; Y = lambda t: c + sg * t; top = a + RUN * 4; h = (Q - F) / SN; x0, x1 = sorted((xt, xt + d * SL)); land = 1.5; w = a + SW_
    riser(o, x0, x1, Y(w), F, Q, sg); y0, y1 = sorted((Y(w), Y(top))); flatz(o, x0, x1, y0, y1, Q, EDGE, 1.4); block_(o, x0, x1, y0, y1, F - .4, Q)
    ya, yb = sorted((Y(a), Y(w))); la, lb = sorted((xt, xt + d * land)); flatz(o, la, lb, ya, yb, Q, EDGE, 1.4); riser(o, la, lb, Y(a), F, Q, sg); block_(o, la, lb, ya, yb, F - .4, Q); xs = xt + d * land
    for i in range(SN):
        z = Q - (i + 1) * h; p, q = xs + d * i * ST, xs + d * (i + 1) * ST; u, v = sorted((p, q)); face(o.b, [(p, ya, z), (p, yb, z), (p, yb, z + h), (p, ya, z + h)], TREAD, (d, 0, 0), 3)
        if i < SN - 1: flatz(o, u, v, ya, yb, z, TREAD, 3); face(o.b, [(u, Y(a), F), (v, Y(a), F), (v, Y(a), z), (u, Y(a), z)], WALL, (0, -sg, 0), 3)
    slide(o, xs, Q, xs + d * SN * ST, F, ya, yb, .8); under(o, xs + d * SN * ST, F, xs, Q, ya, yb, F - .8); ts = [a] + sorted({a + RUN * i for i in range(1, 5)} | {w}); fa, fb = sorted((xs + d * SN * ST, xt + d * SL)); flatz(o, fa, fb, ya, yb, F, 'concrete', 2); block_(o, fa, fb, ya, yb, F - .6, F); q0, q1 = sorted((xs + d * .35, xt + d * SL)); wy = Y(w + .2); k_ = max(1, round((q1 - q0) / 1.7)); [o.b.box((q0 + (q1 - q0) * (i + .5) / k_, wy, Q + .4), ((q1 - q0) / k_ - .02, .34, .84), EDGE, ch=.02) for i in range(k_)]; block_(o, q0, q1, wy - .17, wy + .17, Q - .1, Q + .82); endcap(o, xt, -d, k, sg, lambda t: Q, ts); endcap(o, xt + d * SL, d, k, sg, lambda t: F if t < w else Q, ts); o.put(s, id)
    an = math.degrees(math.atan2(Q - F, SN * ST)); L = math.hypot(Q - F, SN * ST); y = Y(a + .1)
    with s.at(T(xs, y, Q, rz=0 if d > 0 else 180, ry=0) @ T(ry=an), id + 'r'): rail(s, '', [(.2, 0), (L * .5, 0)], .02, .95, hp=60); rail(s, 'b', [(L * .5, 0), (L * .93, 0)], .02, .95, hp=60)
def under(o, a, za, e, ze, c0, c1, z0, along_x=True, n=9):
    """Fills the space under a flight of stairs that rises evenly from (a, za) to (e, ze), so that nobody gets in below it."""
    for i in range(n): p, q = a + (e - a) * i / n, a + (e - a) * (i + 1) / n; t = za + (ze - za) * i / n - .06; t > z0 + .05 and block_(o, *((*sorted((p, q)), c0, c1) if along_x else (c0, c1, *sorted((p, q)))), z0, t)
def headwall(s, k, id):
    """The inner end of a dock: upright wall with a wide stair in its middle, cut back into the ground."""
    o = B2(); c, a, x = DOCK[k]; top = a + RUN * 4; ts = [HEAD] + [a + RUN * i for i in range(5)]
    for sg in (-1, 1):
        for p, q in zip(ts, ts[1:]): z = prof(k, (p + q) / 2); y0, y1 = sorted((c + sg * p, c + sg * q)); face(o.b, [(x, y0, z), (x, y1, z), (x, y1, Q), (x, y0, Q)], WALL, (-1, 0, 0), 2.6)
    h = (Q - F) / SN; L = SN * HT; y0, y1 = c - HEAD, c + HEAD
    for i in range(SN):
        z = F + (i + 1) * h; p = x + i * HT; face(o.b, [(p, y0, z - h), (p, y1, z - h), (p, y1, z), (p, y0, z)], TREAD, (-1, 0, 0), 3); flatz(o, p, p + HT, y0, y1, z, TREAD, 3)
        [face(o.b, [(p, y, z), (p + HT, y, z), (p + HT, y, Q), (p, y, Q)], WALL, (0, -g, 0), 3) for y, g in ((y0, -1), (y1, 1)) if Q - z > .01]
    slide(o, x, F, x + L, Q, y0, y1, .8); under(o, x, F, x + L, Q, y0, y1, F - .8); o.put(s, id); an = math.degrees(math.atan2(Q - F, L)); D = math.hypot(Q - F, L)
    for y, g in ((y0 - .12, 'a'), (y1 + .12, 'b')): rail(s, id + 'q' + g, [(x + .3, y), (x + L * .8, y)], Q, .95, hp=60)
def floor_(s, k, x0, x1, id):
    o = B2(); c, a, x = DOCK[k]; x1 = min(x1, x)
    flatz(o, x0, x1, c - a, c - a + .7, F - .0, 'granite', 3); flatz(o, x0, x1, c - a + .7, c + a - .7, F, 'concrete', 3.2); flatz(o, x0, x1, c + a - .7, c + a, F, 'granite', 3); block_(o, x0, x1, c - a - .5, c + a + .5, F - .6, F); o.put(s, id)
def pave(s, id, rects, cuts=()):
    """Strips of cobbles along the edges, solid down to the floor of the docks; the rest of the quays is the ground of the map. cuts: hollows (x0, x1, y0, y1, z0, z1); those that reach up to Q are open to the sky."""
    o = B2()
    for r0 in rects:
        parts = [r0]
        for a, e, c, d, z0, z1 in cuts:
            if z1 >= Q - .01: parts = [r for p in parts for r in sub(p, (a, e, c, d))]
        for r in parts: flatz(o, *r, Q, PAVE, 3.0)
        solid = [r0]; x0, x1, y0, y1 = r0
        for a, e, c, d, z0, z1 in cuts: solid = [r for p in solid for r in sub(p, (a, e, c, d))]
        for r in solid: block_(o, *r, F - .5, Q)
        for a, e, c, d, z0, z1 in cuts:
            if z1 < Q - .01 and a < x1 and e > x0 and c < y1 and d > y0: block_(o, max(a, x0), min(e, x1), max(c, y0), min(d, y1), z1, Q)
    o.put(s, id)
def coping(s, k, sg, x0, x1, id):
    """Row of big cut stones along the edge of the dock."""
    b = MB(); c, a, _ = DOCK[k]; y = c + sg * (a + RUN * 4 + .5); n = round((x1 - x0) / 2.1)
    for i in range(n): p = x0 + (x1 - x0) * i / n; b.box((p + (x1 - x0) / n / 2, y, Q - .01), ((x1 - x0) / n - .03, 1.0, .07), EDGE, ch=.015)
    s.put(b, id, 'fixed', 'stone', [box((x0 + x1) / 2, y, Q - .06, (x1 - x0) / 2, .5, .06)])
def caisson(s, k):
    """The gate that shuts out the sea: a hollow box of riveted steel with a walk on its top."""
    c, a, _ = DOCK[k]; w = a + RUN * 4; x0, x1 = -82.6, -79.2; b = MB(); B = []
    for i, z in enumerate(LV):
        t = a + RUN * i + .05; z0 = F if i == 0 else LV[i - 1]
        face(b, [(x1, c - t, z0), (x1, c + t, z0), (x1, c + t, z), (x1, c - t, z)], 'laivap' if i < 2 else 'laivam', (1, 0, 0), 1.6); face(b, [(x0, c - t, z0), (x0, c + t, z0), (x0, c + t, z), (x0, c - t, z)], 'laivap' if i < 2 else 'laivam', (-1, 0, 0), 1.6)
    n = round(w * 2 / 2.4)
    for i in range(n + 1):
        y = c - w + .3 + (2 * w - .6) * i / n; t = abs(y - c); z0 = next((F if j == 0 else LV[j - 1] for j in range(5) if t <= a + RUN * j), 1.0); b.box((x1 + .09, y, (z0 + Q) / 2), (.18, .12, Q - z0), 'laivam')
    for z in (-3.6, -1.4, .6): t = next(a + RUN * j for j, l in enumerate(LV) if z <= l); b.box((x1 + .1, c, z), (.2, 2 * t - .2, .16), 'laivam')
    face(b, [(x0 - .15, c - w, Q + .06), (x1 + .15, c - w, Q + .06), (x1 + .15, c + w, Q + .06), (x0 - .15, c + w, Q + .06)], 'laivah', (0, 0, 1), 1.4); b.box(((x0 + x1) / 2, c, Q - .02), (x1 - x0 + .3, 2 * w, .12), 'laivah'); s.put(b, f'gate{k}', 'fixed', 'steel', [box((x0 + x1) / 2, c, (F + Q) / 2, (x1 - x0) / 2 + .1, w, (Q - F) / 2 + .05)])
    for x, g in ((x0, 'a'), (x1, 'b')): rail(s, f'gr{k}{g}', [(x, c - w + .4), (x, c - 1.4)], Q + .06, 1.0, hp=70); rail(s, f'gs{k}{g}', [(x, c + 1.4), (x, c + w - .4)], Q + .06, 1.0, hp=70)
    # hand wheel and sluice box in the middle: something to kneel behind
    b = MB(); b.box(((x0 + x1) / 2 - .5, c, Q + .55), (1.3, 1.5, 1.0), 'laivam', ch=.04); b.lathe([(.42, -.03), (.48, -.03), (.48, .03), (.42, .03)], 'iron', 16, M=T((x0 + x1) / 2 + .5, c, Q + 1.05, ry=90)); b.tube([((x0 + x1) / 2 + .1, c, Q + 1.05), ((x0 + x1) / 2 + .52, c, Q + 1.05)], .04, 'iron', 6); s.put(b, f'gw{k}', 'fixed', 'steel', [box((x0 + x1) / 2 - .5, c, Q + .55, .65, .75, .5)])
def seawall(s, id, spans):
    """Outer face of the quays towards the sea."""
    o = B2()
    for y0, y1 in spans: face(o.b, [(WEST, y0, F - 1.2), (WEST, y1, F - 1.2), (WEST, y1, Q), (WEST, y0, Q)], WALL, (-1, 0, 0), 2.6); block_(o, WEST, WEST + .5, y0, y1, F - 1.4, Q)
    o.put(s, id)
def jamb(s, k, id):
    """Upright sides of the opening in which the gate stands."""
    o = B2(); c, a, _ = DOCK[k]; w = a + RUN * 4
    for sg in (-1, 1): riser(o, WEST, -79, c + sg * w, F - 1, Q, sg); ts = [a + RUN * i for i in range(5)]; [face(o.b, [(-79, c + sg * p, F), (-79, c + sg * q, F), (-79, c + sg * q, prof(k, (p + q) / 2)), (-79, c + sg * p, prof(k, (p + q) / 2))], WALL, (-1, 0, 0), 2) for p, q in zip(ts, ts[1:])]
    o.put(s, id) if o.B else (block_(o, WEST, -79, c - w, c + w, F - 1.6, F - .6), o.put(s, id))
def tunnel(s, g):
    """Culvert lined with brick between two docks (or from a dock to the pump house), and the shaft with its stair."""
    x, y0, y1 = CULV[g]; o = B2(); a0, a1, w0, w1 = WELL[g]; dr = (30.8, 32.95) if g == 'n' else (-26.0, -23.85)  # doorway between shaft and culvert
    side = 1 if a0 > x else -1; sp = F + 1.5; n = 7; arc = [(math.cos(math.pi * i / n) * CW, sp + math.sin(math.pi * i / n) * (CH - 1.5)) for i in range(n + 1)]; m = max(1, round((y1 - y0) / 3)); ys = sorted({y0 + (y1 - y0) * i / m for i in range(m + 1)} | set(dr))
    for p, q in zip(ys, ys[1:]):
        door_ = dr[0] - .01 <= p and q <= dr[1] + .01
        for sg in (-1, 1):
            if not (door_ and sg == side): face(o.b, [(x + sg * CW, p, F), (x + sg * CW, q, F), (x + sg * CW, q, sp), (x + sg * CW, p, sp)], 'brick', (-sg, 0, 0), 1.5)
        for (u0, v0), (u1, v1) in zip(arc, arc[1:]): face(o.b, [(x + u0, p, v0), (x + u0, q, v0), (x + u1, q, v1), (x + u1, p, v1)], 'brick', (-(u0 + u1), 0, -(v0 + v1 - 2 * sp) - .1), 1.5)
        flatz(o, x - CW, x + CW, p, q, F, 'concrete', 1.6)
    if g == 's': face(o.b, [(x - CW, y0, F), (x + CW, y0, F), (x + CW, y0, F + CH), (x - CW, y0, F + CH)], 'brick', (0, 1, 0), 1.5)
    block_(o, x - CW - .4, x + CW + .4, y0, y1, F - .5, F)
    # the shaft: stair from the pump house down to the doorway
    up, dn = (w0, w1) if g == 'n' else (w0, w1); h = (Q - F) / SN; run = .27; ys0 = w0 + .9; e = ys0 + SN * run  # goes down towards the north on both
    for i in range(SN):
        z = Q - (i + 1) * h; p = ys0 + i * run; face(o.b, [(a0, p, z), (a1, p, z), (a1, p, z + h), (a0, p, z + h)], TREAD, (0, 1, 0), 3)
        if i < SN - 1: flatz(o, a0, a1, p, p + run, z, TREAD, 3)
    flatz(o, a0, a1, w0, ys0, Q, TREAD, 2); block_(o, a0, a1, w0, ys0, F, Q); flatz(o, a0, a1, e - run, w1, F, 'concrete', 2); block_(o, a0, a1, e - run, w1, F - .5, F); L = math.hypot(e - ys0, Q - F); M = T((a0 + a1) / 2, (ys0 + e) / 2, (Q + F) / 2, rx=-math.degrees(math.atan2(Q - F, e - ys0))); o.B.append(mbox(M, (0, 0, -.35), ((a1 - a0) / 2, L / 2, .35))); under(o, e, F, ys0, Q, a0, a1, F - .8, False)
    inner_, outer = (a0, a1) if side > 0 else (a1, a0); face(o.b, [(outer, w0, F), (outer, w1, F), (outer, w1, Q), (outer, w0, Q)], 'brick', (-side, 0, 0), 1.5)
    for p, q in ((w0, dr[0]), (dr[0], dr[1]), (dr[1], w1)):
        if q - p > .02: face(o.b, [(inner_, p, F + (2.2 if p == dr[0] else 0)), (inner_, q, F + (2.2 if p == dr[0] else 0)), (inner_, q, Q), (inner_, p, Q)], 'brick', (side, 0, 0), 1.5)
    face(o.b, [(a0, w1, F), (a1, w1, F), (a1, w1, Q), (a0, w1, Q)], 'brick', (0, -1, 0), 1.5); i0, i1 = sorted((x + side * CW, inner_))
    if i1 - i0 > .02: flatz(o, i0, i1, dr[0], dr[1], F, 'concrete', 2); face(o.b, [(i0, dr[0], F), (i1, dr[0], F), (i1, dr[0], F + 2.2), (i0, dr[0], F + 2.2)], 'brick', (0, 1, 0), 2); face(o.b, [(i0, dr[1], F), (i1, dr[1], F), (i1, dr[1], F + 2.2), (i0, dr[1], F + 2.2)], 'brick', (0, -1, 0), 2); face(o.b, [(i0, dr[0], F + 2.2), (i1, dr[0], F + 2.2), (i1, dr[1], F + 2.2), (i0, dr[1], F + 2.2)], 'brick', (0, 0, -1), 2); block_(o, i0, i1, *dr, F - .5, F)
    o.put(s, 'kulvertti', kind='fixed'); s.dark = True
def cutsof(g):
    x, y0, y1 = CULV[g]; a0, a1, w0, w1 = WELL[g]; dr = (30.8, 32.95) if g == 'n' else (-26.0, -23.85); side = 1 if a0 > x else -1; i0, i1 = sorted((x + side * CW, a0 if side > 0 else a1)); return [(x - CW, x + CW, y0, y1, F, F + CH), (i0, i1, *dr, F, F + 2.2), (a0, a1, w0, w1, F, Q)]
def half(name, k, west):
    """One model: a dock with the quays on both sides of it, its western or eastern half."""
    s = Set(name); s.ground = False; s.sky = .5; x0, x1 = (WEST, MID) if west else (MID, EAST); c, a, xe = DOCK[k]; top = a + RUN * 4; N, S = {1: (75, 28), 2: (28, -28), 3: (-28, -75)}[k]; ox, oy = (x0 + x1) / 2 + (0 if west else .4), (N + S) / 2
    with s.at(T(-ox, -oy, 0)):
        floor_(s, k, max(x0, -83.5), x1, 'fl'); w0 = -79 if west else x0; w1 = min(x1, xe); cut = cutsof('n') if west and k < 3 else cutsof('s') if not west and k > 1 else []
        for sg in (1, -1):
            bays = [(xt, d) for g, xt, d in STAIR[k] if g == sg and x0 <= min(xt, xt + d * SL) and max(xt, xt + d * SL) <= x1]; at = w0; hol = [(q[0] - CW, q[0] + CW, CH) for g, q in CULV.items() if (g == 'n' and ((k == 1 and sg < 0) or (k == 2 and sg > 0))) or (g == 's' and k == 2 and sg < 0)]; hol = [h for h in hol if h[0] >= x0 and h[1] <= x1]
            for i, (xt, d) in enumerate(sorted(bays, key=lambda q: min(q[0], q[0] + q[1] * SL))):
                p, q = sorted((xt, xt + d * SL)); stairbay(s, k, sg, xt, d, f'st{sg}{i}'); altars(s, k, sg, at, p, f'al{sg}{i}', hol) if p - at > .02 else None; at = q
            if w1 - at > .02: altars(s, k, sg, at, w1, f'al{sg}z', hol)
            coping(s, k, sg, x0, w1 if not west else x1, f'co{sg}')
        if west: jamb(s, k, 'jamb')
        else: headwall(s, k, 'head')
        e = c + a + RUN * 4; w_ = c - a - RUN * 4; xr = x1 if west else xe; R = [(x0, xr, e, e + 2.2), (x0, xr, w_ - 2.2, w_)]
        if not west: h = xe + SN * HT; R += [(xe, xe + 2.2, c + HEAD, e + 2.2), (xe, xe + 2.2, w_ - 2.2, c - HEAD), (xe + 2.2, h + 2.2, c + HEAD, c + HEAD + 2.7), (xe + 2.2, h + 2.2, c - HEAD - 2.7, c - HEAD), (h, h + 2.2, c - HEAD, c + HEAD)]
        else: R += [(x0, x0 + 2.2, e + 2.2, N), (x0, x0 + 2.2, S, w_ - 2.2)]
        for g, (cx0, cx1, cy0, cy1) in OVER.items():
            if x0 <= cx0 and cx1 <= x1 and cy0 < N and cy1 > S: R.append((cx0, cx1, max(cy0, S, *(q for q in (e + 2.2,) if cy0 > c)), min(cy1, N, *(q for q in (w_ - 2.2,) if cy1 < c))))
        pave(s, 'top', R, cut)
        if west: seawall(s, 'sea', [(c + top, N), (S, c - top)])
        if west and k < 3: caisson(s, k)
        if k == 2: tunnel(s, 'n' if west else 's')
    s.pieces = {k_: p for k_, p in s.pieces.items()}; return s
def tk_1w(): return half('tk_1w', 1, True)
def tk_1e(): return half('tk_1e', 1, False)
def tk_2w(): return half('tk_2w', 2, True)
def tk_2e(): return half('tk_2e', 2, False)
def tk_3w(): return half('tk_3w', 3, True)
def tk_3e(): return half('tk_3e', 3, False)
# ------------------------------------------------------------------ the ship
# Her own measures: X along the ship (+ = bow), Y to port (north), Z up from the keel. She stands on blocks: keel at KEEL over the sea, main deck at KEEL + DK. The yard took plates out of her sides at the floor of the dock; there one walks in.
KEEL, DK, TANK, LX, BM = -4.6, 9.0, 1.2, 46.0, 6.8
SPLIT, OXA, OXF = 4.0, -21.0, 25.0
BOAT, TOP_ = DK + 2.6, DK + 5.2  # boat deck, roof of the bridge
HATCH2, HATCH3 = (6.4, 13.6, -2.6, 2.6), (-26.4, -17.6, -2.6, 2.6)
OPEN2 = {1: (8.0, 11.0), -1: (15.0, 18.0)}; OPEN3 = {1: (-27.4, -24.4), -1: (-20.0, -17.0)}  # where plates are missing: X from, to; side 1 = port
GANG = {1: ((16.8, 19.2), (-23.2, -20.8)), -1: ((18.8, 21.2), (-17.2, -14.8))}  # gaps in the bulwark for the gangways
def beam(X, Z):
    """Half the width of the hull at X, Z."""
    if X > 22: st = 41.6 + .49 * max(0, Z - .4) ** .97; t = (X - 22) / (st - 22); w = 0 if t >= 1 else BM * (1 - t ** (1.75 + .13 * Z))
    elif X < -24: e = -40.0 - 6.0 * min(1, max(0, (Z - 2.6) / 5.2)) ** .8; t = (-24 - X) / (-24 - e); w = 0 if t >= 1 else BM * (1 - t ** (1.5 + .2 * Z)) ** .85
    else: w = BM
    bilge = min(1, .80 + .2 * math.sqrt(min(1, max(0, Z) / 1.5))); return max(0, w * bilge)
def skin(b, B, X0, X1, sg, z1, holes=(), out='laivam'):
    """Side of the hull from the keel to z1 (a number or a function of X), with straight cut openings (X0, X1, z0, z1)."""
    xs = sorted({round(X0 + (X1 - X0) * i / max(1, round((X1 - X0) / 1.7)), 3) for i in range(max(1, round((X1 - X0) / 1.7)) + 1)} | {h[k] for h in holes for k in (0, 1) if X0 <= h[k] <= X1}); top = z1 if callable(z1) else (lambda X: z1)
    for a, e in zip(xs, xs[1:]):
        m = (a + e) / 2; zs = sorted({0, .5, 1.5, 2.6, 4.2, 5.0, 6.4, DK, top(m)} | {h[k] for h in holes for k in (2, 3) if h[0] < m < h[1]}); zs = [z for z in zs if z <= top(m) + 1e-6]
        for p, q in zip(zs, zs[1:]):
            if any(h[0] < m < h[1] and h[2] - .01 <= p and q <= h[3] + .01 for h in holes): continue
            P = [(X, sg * beam(X, z), z) for X, z in ((a, p), (e, p), (e, q), (a, q))]
            if max(abs(v[1]) for v in P) < .02: continue
            uv = [(v[0] * .6, v[2] * .6) for v in P]; mat = 'laivap' if q <= 5.01 else out; o = (0, 1, 2, 3) if sg < 0 else (3, 2, 1, 0); b.add(P, [o], [[uv[i] for i in o]], mat, True); R = [(x, y - sg * min(.05, abs(y)), z) for x, y, z in P]; o = o[::-1]; b.add(R, [o], [[uv[i] for i in o]], 'laivai', True)
    n = max(1, round((X1 - X0) / 2.6)); cx = sorted({X0 + (X1 - X0) * i / n for i in range(n + 1)} | {h[k] for h in holes for k in (0, 1) if X0 <= h[k] <= X1})
    for a, e in zip(cx, cx[1:]):
        m = (a + e) / 2; cz = sorted({0, 1.3, 4.6, DK, top(m)} | {h[k] for h in holes for k in (2, 3) if h[0] < m < h[1]})
        for p, q in zip(cz, cz[1:]):
            if q > top(m) + .01 or any(h[0] < m < h[1] and h[2] - .01 <= p and q <= h[3] + .01 for h in holes): continue
            z = (p + q) / 2; A_, E_ = V((a, sg * beam(a, z), 0)), V((e, sg * beam(e, z), 0))
            if min(abs(A_.y), abs(E_.y)) < .05 and max(abs(A_.y), abs(E_.y)) < .3: continue
            M = T((A_.x + E_.x) / 2, (A_.y + E_.y) / 2 - sg * .04, z, rz=math.degrees(math.atan2(E_.y - A_.y, E_.x - A_.x))); B.append(mbox(M, (0, 0, 0), ((E_ - A_).length / 2 + .02, .07, (q - p) / 2)))
    for h in holes:  # thickness of the plates round an opening
        if not X0 <= h[0] < X1: continue
        for X, nx in ((h[0], 1), (h[1], -1)): y = sg * BM; face(b, [(X, y, h[2]), (X, y - sg * .22, h[2]), (X, y - sg * .22, h[3]), (X, y, h[3])], 'laivai', (nx, 0, 0), 2)
        y = sg * BM; face(b, [(h[0], y, h[3]), (h[1], y, h[3]), (h[1], y - sg * .22, h[3]), (h[0], y - sg * .22, h[3])], 'laivai', (0, 0, -1), 2)
def keelplate(b, B, X0, X1):
    n = round((X1 - X0) / 3)
    for i in range(n):
        a, e = X0 + (X1 - X0) * i / n, X0 + (X1 - X0) * (i + 1) / n; wa, we = beam(a, 0), beam(e, 0)
        if max(wa, we) < .1: continue
        b.add([(a, -wa, 0), (e, -we, 0), (e, we, 0), (a, wa, 0)], [(3, 2, 1, 0)], [[(a, wa), (e, we), (e, -we), (a, -wa)]], 'laivap'); B.append(box((a + e) / 2, 0, .2, (e - a) / 2, (wa + we) / 2, .2)); w2 = (beam(a, .55) + beam(e, .55)) / 2; B.append(box((a + e) / 2, 0, .74, (e - a) / 2, w2, .34))  # solid up to the floor of the holds: nobody crawls about in there
def deckof(s, b, B, X0, X1, z, holes, mat='laivah', w=None):
    """Deck between the sides with holes (X0, X1, y0, y1)."""
    W = w or (lambda X: max(.0, beam(X, z) - .03)); xs = sorted({X0 + (X1 - X0) * i / max(1, round((X1 - X0) / 2.2)) for i in range(max(1, round((X1 - X0) / 2.2)) + 1)} | {h[k] for h in holes for k in (0, 1) if X0 < h[k] < X1})
    for a, e in zip(xs, xs[1:]):
        m = (a + e) / 2; H = sorted((h[2], h[3]) for h in holes if h[0] < m < h[1]); ed = [None] + [v for h in H for v in h] + [None]
        for p, q in zip(ed[::2], ed[1::2]):
            y0, y1 = [(-W(X) if p is None else p) for X in (a, e)], [(W(X) if q is None else q) for X in (a, e)]
            for zz, up in ((z, 1), (z - .1, -1)): o = (0, 1, 2, 3)[::up]; P = [(a, y0[0], zz), (e, y0[1], zz), (e, y1[1], zz), (a, y1[0], zz)]; n = max(1, round((y1[0] - y0[0]) / 2.4)); [b.add([(X, l[0] + (h_[0] - l[0]) * j, zz) for X, l, h_, j in ((a, (y0[0],), (y1[0],), k / n), (e, (y0[1],), (y1[1],), k / n), (e, (y0[1],), (y1[1],), (k + 1) / n), (a, (y0[0],), (y1[0],), (k + 1) / n))], [o], [[((a, e, e, a)[i] * .8, (y0[0] + (y1[0] - y0[0]) * ((k, k, k + 1, k + 1)[i] / n)) * .8) for i in o]], mat if up > 0 else 'laivai') for k in range(n)]
    B += deckboxes(W, X0, X1, z, holes, .06, 2.4)
def bulkhead(b, B, X, z0, z1, doors=()):
    """Wall across the ship. doors: (y0, y1, bottom, top)."""
    w = BM - .06
    for nx in (-1, 1):
        for a, e, za, _, ta, _ in cutrect(-w, w, z0, lambda y: z1, list(doors)): face(b, [(X + nx * .04, a, za), (X + nx * .04, e, za), (X + nx * .04, e, ta), (X + nx * .04, a, ta)], 'laivai', (nx, 0, 0), 1.8)
    for a, e, za, _, ta, _ in cutrect(-w, w, z0, lambda y: z1, list(doors)): B.append(box(X, (a + e) / 2, (za + ta) / 2, .05, (e - a) / 2, (ta - za) / 2))
    for a, e, k, t in doors: [face(b, [(X - .04, y, k), (X + .04, y, k), (X + .04, y, t), (X - .04, y, t)], 'laivav', (0, n, 0), 3) for y, n in ((a, 1), (e, -1))]; face(b, [(X - .04, a, t), (X + .04, a, t), (X + .04, e, t), (X - .04, e, t)], 'laivav', (0, 0, -1), 3)
def bulwark(s, X0, X1, sg, z, gaps_, id, h=1.05):
    """Plates that stand up round the deck, with gaps for the gangways."""
    b = MB(); B = []; c = [X0]
    for g in sorted(gaps_):
        if X0 < g[0] and g[1] < X1: c += [g[0], g[1]]
    c.append(X1)
    for a, e in zip(c[::2], c[1::2]):
        n = max(1, round((e - a) / 2.0)); xs = [a + (e - a) * i / n for i in range(n + 1)]
        for p, q in zip(xs, xs[1:]):
            A_, E_ = (p, sg * (beam(p, z) - .02)), (q, sg * (beam(q, z) - .02))
            if math.dist(A_, E_) < .05: continue
            l, r = (A_, E_) if sg < 0 else (E_, A_); swall(b, B, l, r, z, z + h, out='laivam' if z < DK + 1 else 'laivav', inn='laivav', th=.05, cell=2.2)
        b.tube([(X, sg * (beam(X, z) - .02), z + h + .02) for X in xs], .05, 'laivah', 5)
    s.put(b, id, 'fixed', 'steel', B)
def upstairs(s, id, M, w, rise, n, run, sides=(-1, 1)):
    """Steel stairs that no blast takes away, on one sloping box."""
    steps(s, id, M, w, rise, n, run, sides); L = n * run
def cradle(s, id, xs, e0, e1, ends=()):
    """Blocks of oak under the keel and shores against the bilge."""
    b = MB(); B = []; h = KEEL - F
    for X in xs: [b.box((X, 0, -h + (k + .5) * h / 3), (.9 if k % 2 else .5, 1.3 if k % 2 else 1.6, h / 3 - .02), 'oldcut', ch=.02) for k in range(3)]; B.append(box(X, 0, -h / 2, .45, .8, h / 2)); [(b.box((X, sg * 4.6, -h / 2 + .1), (.6, .9, h + .1), 'oldcut', ch=.02), B.append(box(X, sg * 4.6, -h / 2, .3, .45, h / 2 + .1))) for sg in (-1, 1)]
    # a wall of baulks along the bilge on both sides and across the ends: nobody creeps in under the ship
    half_ = lambda X: max(.5, beam(X, .25) - .12); n = max(2, round((e1 - e0) / 2.4)); P = [e0 + (e1 - e0) * i / n for i in range(n + 1)]
    for p, q in zip(P, P[1:]):
        for sg in (-1, 1): m = along((p, sg * half_(p), 0), (q, sg * half_(q), 0)); l = math.dist((p, half_(p)), (q, half_(q))); [b.box((l / 2, 0, -h + .24 + k * .44), (l - .02, .3, .4), 'oldcut', M=m, ch=.02) for k in range(3)]; B.append(mbox(m, (l / 2, 0, -h / 2 + .1), (l / 2 + .03, .16, h / 2 + .1)))
    for X in ends: w_ = half_(X); [b.box((X, 0, -h + .24 + k * .44), (.3, 2 * w_, .4), 'oldcut', ch=.02) for k in range(3)]; B.append(box(X, 0, -h / 2 + .1, .16, w_, h / 2 + .1))
    s.put(b, id, 'fixed', 'wood', B)
def trestle(s, id, X0, X1, sg, d):
    """Steps of timber from the floor of the dock up to an opening in the side: a landing in front of the opening and a flight along the hull in direction d, so that there is room to pass by. Closed with boards below: nobody crawls in under it."""
    b = MB(); B = []; h0 = F - KEEL; rise = TANK - h0; n = 13; run = .3; ya, yb = BM, BM + 2.05; y0, y1 = sorted((sg * ya, sg * yb)); m = (X0 + X1) / 2; xs = X1 + .2 if d > 0 else X0 - .2; ybox(b, X0 - .2, X1 + .2, y0, y1, TANK - .08, TANK, 'planks'); B.append(box(m, (y0 + y1) / 2, (h0 + TANK) / 2, (X1 - X0) / 2 + .2, (y1 - y0) / 2, (TANK - h0) / 2))
    face(b, [(X0 - .2, sg * yb, h0), (X1 + .2, sg * yb, h0), (X1 + .2, sg * yb, TANK - .08), (X0 - .2, sg * yb, TANK - .08)], 'oldcut', (0, sg, 0), 1.2); e = X0 - .2 if d > 0 else X1 + .2; face(b, [(e, y0, h0), (e, y1, h0), (e, y1, TANK - .08), (e, y0, TANK - .08)], 'oldcut', (-d, 0, 0), 1.2)
    for i in range(n):
        z = TANK - (i + 1) * rise / n; x = xs + d * (i + .5) * run; q = xs + d * i * run; face(b, [(q, y0, z), (q, y1, z), (q, y1, z + rise / n - .05), (q, y0, z + rise / n - .05)], 'oldcut', (d, 0, 0), 2)
        if z > h0 + .02: ybox(b, x - run / 2 - .02, x + run / 2 + .02, y0, y1, z - .06, z, 'planks'); face(b, [(x - run / 2, sg * yb, h0), (x + run / 2, sg * yb, h0), (x + run / 2, sg * yb, z), (x - run / 2, sg * yb, z)], 'oldcut', (0, sg, 0), 2)
    L = n * run; o = B2(); under(o, xs + d * L, h0, xs, TANK, y0, y1, h0 - .3, True, 7); B += o.B; an = math.degrees(math.atan2(rise, L)); M = T(xs, (y0 + y1) / 2, TANK) @ T(ry=an * d); B.append(mbox(M, (d * math.hypot(L, rise) / 2, 0, -.06), (math.hypot(L, rise) / 2, (y1 - y0) / 2, .06)))
    strut(b, (xs, sg * (yb + .02), TANK - .12), (xs + d * L, sg * (yb + .02), h0 - .02), .06, .24, 'oldcut'); s.put(b, id, 'fixed', 'wood', B)
    rail(s, id + 'r', [(X0 - .1, sg * (yb - .06)), (X1 + .1, sg * (yb - .06))], TANK, .95, hp=50)
def lightship(p):
    x, y, z = p; return .55 if z < DK - .2 else .92
def tk_laiva_f():
    """Fore half: hold 2 with its stair, the workshop deck above it, forecastle."""
    s = Set('tk_laiva_f'); s.ground = False; s.sky = lambda p: lightship((p[0] + OXF, p[1], p[2] - KEEL)); X0 = SPLIT
    with s.at(T(-OXF, 0, KEEL)):
        TR = (15.2, 20.6, -5.9, -4.3); hol = {sg: [(*OPEN2[sg], TANK, TANK + 2.9)] for sg in (1, -1)}; up = lambda X: DK + 2.2 if X > 29.99 else DK
        for sg in (1, -1): b = MB(); B = []; skin(b, B, X0, 30, sg, DK, hol[sg]); skin(b, B, 30, 47.2, sg, DK + 2.2); s.put(b, 'side' + 'ps'[sg < 0], 'fixed', 'steel', B)
        b = MB(); B = []; keelplate(b, B, X0, 43); deckof(s, b, B, X0, 24, TANK, [], 'laivai', lambda X: beam(X, TANK) - .02); s.put(b, 'tank', 'fixed', 'steel', B)
        b = MB(); B = []; deckof(s, b, B, X0, 30, DK, [HATCH2, TR]); deckof(s, b, B, 30, 46.6, DK + 2.2, []); s.put(b, 'deck', 'fixed', 'steel', B)
        b = MB(); B = []; bulkhead(b, B, 24, TANK, DK - .1); coaming(b, B, *HATCH2[:2], HATCH2[3], DK, .8); w = BM - .05; swall(b, B, (30, w), (30, -w), DK, DK + 2.2, out='laivav', cell=2.0); s.put(b, 'bulk', 'fixed', 'steel', B)
        # stair in the hold: along the starboard side, up through its own hatch
        n = 37; run = .28; rise = DK - TANK; upstairs(s, 'hst', T(20.4 - n * run, -5.1, TANK), 1.4, rise, n, run, (1,)); rails(s, 'tr', [(TR[1], TR[3] + .05), (TR[0], TR[3] + .05), (TR[0], TR[2] - .05)], DK, 1.0)
        # stairs to the forecastle
        for sg in (1, -1): upstairs(s, f'fc{sg}', T(30 - 9 * .28, sg * 4.6, DK), 1.3, 2.2, 9, .28, (-sg,))
        bulwark(s, X0, 30, 1, DK, GANG[1], 'bwp'); bulwark(s, X0, 30, -1, DK, GANG[-1], 'bws'); bulwark(s, 30, 46.2, 1, DK + 2.2, (), 'bfp', .9); bulwark(s, 30, 46.2, -1, DK + 2.2, (), 'bfs', .9)
        rails(s, 'fr', [(30.05, 3.9), (30.05, -3.9)], DK + 2.2, 1.0)
        winch(s, 'wi', 24.6, 0, DK, 90); winch(s, 'wa', 35, 0, DK + 2.2, 0); cowl(s, 'c1', 22.6, 3.6, DK, 1.8, 30); cowl(s, 'c2', 5.4, 4.6, DK, 1.7, 150); bitts(s, 'b1', 38.4, 2.2, DK + 2.2, 20); bitts(s, 'b2', 38.4, -2.2, DK + 2.2, -20)
        mast(s, 'mast', 22.0, 0, DK, DK + 14, .28, DK + 6.4, ((21.6, 1.2, DK + 1.2, 8, 3.4, DK + 8.4), (21.6, -1.2, DK + 1.2, 13, -3.8, DK + 9.4)))
        # hatch boards half in place, sacks and crates in the hold
        b = MB(); q = random.Random(4); [b.box((HATCH2[0] + .45 + k * .9, 0, DK + .84), (.86, 5.5, .07), 'oldcut', (0, 0, q.uniform(-.8, .8))) for k in range(3)]; s.put(b, 'boards', 'panel', 'wood', [box(HATCH2[0] + 1.35, 0, DK + .84, 1.35, 2.75, .05)], hp=80)
        for i, (x, y, w_, d, h) in enumerate(((12.2, 3.6, 1.7, 1.5, 1.5), (13.0, -1.0, 1.4, 1.4, 1.2), (20.6, 2.4, 2.4, 1.6, 2.0), (21.8, -1.6, 1.4, 2.0, 1.4), (6.2, -3.4, 1.5, 1.3, 1.3), (5.6, 4.6, 1.3, 1.6, 1.8))): b = MB(); crate_(b, x, y, TANK, w_, d, h, i); s.put(b, f'cr{i}', 'fixed', 'wood', [box(x, y, TANK + h / 2, w_ / 2, d / 2, h / 2)], inner=True)
        cradle(s, 'cr', [7, 10.5, 14, 17.5, 21, 24.5, 28, 31.5, 35, 38.5], 4.2, 40, (40,)); [trestle(s, f'tre{sg}', *OPEN2[sg], sg, 1) for sg in (1, -1)]
    return s
def crate_(b, x, y, z, w, d, h, k=0):
    M = T(x, y, z, rz=[4, -7, 0, 9, -3, 6][k % 6]); ybox(b, -w / 2 + .03, w / 2 - .03, -d / 2 + .03, d / 2 - .03, 0, h - .02, 'planks', M)
    for sx in (-1, 1): [ybox(b, sx * (w / 2) - .05, sx * (w / 2) + .05, sy * (d / 2) - .05, sy * (d / 2) + .05, 0, h, 'oldcut', M) for sy in (-1, 1)]
    for zz in (.06, h - .06): [ybox(b, -w / 2, w / 2, sy * d / 2 - .03, sy * d / 2 + .03, zz - .06, zz + .06, 'oldcut', M) for sy in (-1, 1)]; [ybox(b, sx * w / 2 - .03, sx * w / 2 + .03, -d / 2, d / 2, zz - .06, zz + .06, 'oldcut', M) for sx in (-1, 1)]
def tk_laiva_a():
    """Aft half: hold 3, the engine room under the house, bridge, poop."""
    s = Set('tk_laiva_a'); s.ground = False; s.sky = lambda p: lightship((p[0] + OXA, p[1], p[2] - KEEL)); H0, H1, HY = -12.0, 4.0, 5.1
    with s.at(T(-OXA, 0, KEEL)):
        TR = (-16.6, -11.2, 4.3, 5.9); WELL_ = (-3.6, 1.4, -4.9, -3.5); hol = {sg: [(*OPEN3[sg], TANK, TANK + 2.9)] for sg in (1, -1)}
        for sg in (1, -1): b = MB(); B = []; skin(b, B, -30, SPLIT, sg, DK, hol[sg]); skin(b, B, -46.4, -30, sg, DK + 2.2); s.put(b, 'side' + 'ps'[sg < 0], 'fixed', 'steel', B)
        b = MB(); B = []; keelplate(b, B, -40, SPLIT); deckof(s, b, B, -30, SPLIT, TANK, [], 'laivai', lambda X: beam(X, TANK) - .02); s.put(b, 'tank', 'fixed', 'steel', B)
        b = MB(); B = []; deckof(s, b, B, -30, SPLIT, DK, [HATCH3, TR, WELL_]); deckof(s, b, B, -46, -30, DK + 2.2, []); s.put(b, 'deck', 'fixed', 'steel', B)
        d1, d2 = (-1.0, .5, TANK, TANK + 2.2), (.6, 2.1, TANK, TANK + 2.2)
        b = MB(); B = []; bulkhead(b, B, -30, TANK, DK - .1); bulkhead(b, B, H0, TANK, DK - .1, [d1, (3.0, 4.2, TANK, TANK + 2.2)]); bulkhead(b, B, H1, TANK, DK - .1, [d2, (-4.6, -3.2, TANK, TANK + 2.2)]); coaming(b, B, *HATCH3[:2], HATCH3[3], DK, .8); w = BM - .05; swall(b, B, (-30, -w), (-30, w), DK, DK + 2.2, out='laivav', cell=2.0); s.put(b, 'bulk', 'fixed', 'steel', B)
        # stairs: hold 3 to the deck, engine room to the house, deck to the poop
        n = 37; run = .28; rise = DK - TANK; upstairs(s, 'hst', T(-11.4 - n * run, 5.1, TANK), 1.4, rise, n, run, (-1,)); rails(s, 'tr', [(TR[1], TR[2] - .05), (TR[0], TR[2] - .05), (TR[0], TR[3] + .05)], DK, 1.0)
        n = 34; run = .28; upstairs(s, 'est', T(1.2 - n * run, -4.2, TANK), 1.25, rise, n, run, (1,)); rails(s, 'er', [(WELL_[1], WELL_[3] + .04), (WELL_[0], WELL_[3] + .04), (WELL_[0], WELL_[2])], DK, 1.0)
        for sg in (1, -1): upstairs(s, f'pp{sg}', T(-30 + 9 * .28, sg * 4.6, DK, rz=180), 1.3, 2.2, 9, .28, (sg,))
        bulwark(s, -30, SPLIT, 1, DK, GANG[1], 'bwp'); bulwark(s, -30, SPLIT, -1, DK, GANG[-1], 'bws'); bulwark(s, -45.4, -30, 1, DK + 2.2, (), 'bpp', .9); bulwark(s, -45.4, -30, -1, DK + 2.2, (), 'bps', .9); rails(s, 'pr', [(-30.05, -3.9), (-30.05, 3.9)], DK + 2.2, 1.0); rails(s, 'pq', [(-45.4, -beam(-45.4, DK + 2.2)), (-45.4, beam(-45.4, DK + 2.2))], DK + 2.2, 1.0)
        # the house on the main deck: a room with the stair from below, doors to all sides
        b = MB(); B = []; z0, z1 = DK, BOAT - .06; pw = lambda c: (c - .21, c + .21, DK + 1.3, DK + 1.72); L = H1 - H0; dz = (DK + .03, DK + 2.12)
        M1 = swall(b, B, (H0, -HY), (H1, -HY), z0, z1, [(2.0, 3.3, *dz), pw(5.4), pw(7.4), (9.6, 10.9, *dz), pw(13.2)]); M2 = swall(b, B, (H1, HY), (H0, HY), z0, z1, [(2.4, 3.7, *dz), pw(6.0), pw(8.4), (11.4, 12.7, *dz), pw(14.6)])
        M3 = swall(b, B, (H1, -HY), (H1, HY), z0, z1, [(4.4, 5.8, *dz), pw(1.4), pw(8.6)]); M4 = swall(b, B, (H0, HY), (H0, -HY), z0, z1, [(4.4, 5.8, *dz), pw(1.6), pw(8.4)]); swall(b, B, (-4.4, HY - .05), (-4.4, -HY + .05), z0, z1, [(3.2, 4.6, *dz), (8.4, 9.7, *dz)], top=False); s.put(b, 'house', 'fixed', 'steel', B)
        for M, xs in ((M1, (5.4, 7.4, 13.2)), (M2, (6.0, 8.4, 14.6)), (M3, (1.4, 8.6)), (M4, (1.6, 8.4))): b = MB(); [port(s, b, f'po{i}{abs(hash((round(M[0][3]), round(M[1][3])))) % 97}', M, x, DK + 1.51) for i, x in enumerate(xs)]; s.put(b, f'ports{round(M[0][3])}{round(M[1][3])}', 'window', 'steel', [mbox(M, (xs[0], 0, DK + 1.5), (.2, .02, .2))], ghost=True)
        # boat deck reaches out over the side decks; two stairs up from the main deck
        SW = {1: (H0 - 4.0, H0 - .1), -1: (H1 - 5.2, H1 - .6)}; b = MB(); B = []; bw = lambda X: BM - .1; deckof(s, b, B, H0 - .2, H1 + .2, BOAT, [(H1 - 5.0, H1 - 1.0, -BM, -HY - .15)], 'kansi', bw)
        for X in (H0, -6.6, -1.2, H1): [b.tube([(X, sg * (BM - .16), DK), (X, sg * (BM - .16), BOAT - .08)], .05, 'laivav', 6) for sg in (-1, 1)]
        s.put(b, 'bdeck', 'fixed', 'steel', B); upstairs(s, 'bst', T(H1 - 1.0 - 11 * .28 - .6, -5.95, DK), 1.3, BOAT - DK, 11, .28, ()); upstairs(s, 'bsu', T(H0 - .2 - 11 * .28, 0, DK), 1.4, BOAT - DK, 11, .28)
        w = BM - .16; rails(s, 'br1', [(H1 + .15, -HY - .2), (H1 + .15, w), (H0 - .15, w), (H0 - .15, .9)], BOAT, 1.0); rails(s, 'br2', [(H0 - .15, -.9), (H0 - .15, -w), (H1 - 5.0, -w)], BOAT, 1.0); rails(s, 'br3', [(H1 - 5.0, -HY - .1), (H1 - 1.0, -HY - .1)], BOAT, 1.0)
        # the bridge: a wheelhouse with windows all round and a roof one can fight from
        W0, W1, WY = -3.4, 3.0, 4.0; zt = TOP_ - .06; fr = [(.35 + i * 1.5, 1.55 + i * 1.5, BOAT + 1.0, BOAT + 1.95) for i in range(5)]; b = MB(); B = []; swall(b, B, (W1, -WY), (W1, WY), BOAT, zt, fr); swall(b, B, (W0, -WY), (W1, -WY), BOAT, zt, [(.8, 2.1, BOAT + .03, BOAT + 2.12), (3.4, 5.6, BOAT + 1.0, BOAT + 1.95)]); swall(b, B, (W1, WY), (W0, WY), BOAT, zt, [(.8, 3.0, BOAT + 1.0, BOAT + 1.95), (4.3, 5.6, BOAT + .03, BOAT + 2.12)]); swall(b, B, (W0, WY), (W0, -WY), BOAT, zt, [(3.4, 4.7, BOAT + .03, BOAT + 2.12)]); s.put(b, 'wheel', 'fixed', 'steel', B)
        b = MB(); B = []; r0, r1, ry = W0 - .3, W1 + .3, WY + .3; face(b, [(r0, -ry, TOP_), (r1, -ry, TOP_), (r1, ry, TOP_), (r0, ry, TOP_)], 'kansi', (0, 0, 1), 2); face(b, [(r0, -ry, TOP_ - .08), (r1, -ry, TOP_ - .08), (r1, ry, TOP_ - .08), (r0, ry, TOP_ - .08)], 'laivav', (0, 0, -1), 2); B.append(box((r0 + r1) / 2, 0, TOP_ - .05, (r1 - r0) / 2, ry, .05)); t = TOP_ + 1.0; swall(b, B, (r1, -ry), (r1, ry), TOP_ - .08, t); swall(b, B, (r0, -ry), (r1, -ry), TOP_ - .08, t); swall(b, B, (r1, ry), (r0, ry), TOP_ - .08, t); swall(b, B, (r0, ry), (r0, -ry), TOP_ - .08, t, [(1.0, 2.4, TOP_, t + .1)]); s.put(b, 'roof', 'fixed', 'steel', B)
        upstairs(s, 'rst', T(r0 - 11 * .28 - .05, ry - 1.7, BOAT), 1.3, TOP_ - BOAT, 11, .28)
        # funnel, boats, engine, winches
        b = MB(); b.lathe([(1.5, 0), (1.5, 5.6), (1.36, 5.6), (1.36, 4.6), (0, 4.6)], 'laivah', 20, M=T(-8.6, -2.4, BOAT)); b.lathe([(1.52, 3.9), (1.52, 4.8)], 'punatiili', 20, M=T(-8.6, -2.4, BOAT)); s.put(b, 'funnel', 'fixed', 'steel', [box(-8.6, -2.4, BOAT + 2.8, 1.3, 1.3, 2.8)])
        for i, (x, y) in enumerate(((-9.0, 5.2), (-9.0, -5.4))): b = MB(); boat_(b, x, y, BOAT + .45); s.put(b, f'boat{i}', 'fixed', 'wood', [box(x, y, BOAT + .75, 2.6, .8, .6)])
        b = MB(); B = []; ybox(b, -9.6, -4.6, .9, 2.7, TANK, TANK + 1.3, 'laivae', ch=.04); ybox(b, -9.4, -4.8, 1.1, 2.5, TANK + 1.3, TANK + 3.0, 'laivae', ch=.05); [ybox(b, -9.1 + i * 1.1, -8.4 + i * 1.1, 1.3, 2.3, TANK + 3.0, TANK + 3.5, 'iron', ch=.04) for i in range(4)]; b.tube([(-9.2, 2.6, TANK + 2.9), (-4.9, 2.6, TANK + 2.9)], .16, 'rust', 8); B.append(box(-7.1, 1.8, TANK + 1.7, 2.5, .9, 1.7)); b.tube([(-1.6, 3.6, TANK + 1.25), (2.6, 3.6, TANK + 1.25)], 1.2, 'rust', 16); B.append(box(.5, 3.6, TANK + 1.25, 2.1, 1.15, 1.25)); s.put(b, 'engine', 'fixed', 'steel', B, inner=True)
        for i, (x, y, w_, d, h) in enumerate(((-23, -4.6, 1.8, 1.6, 1.6), (-15.6, -2.6, 1.5, 1.5, 1.3), (-28.4, 1.2, 1.6, 2.2, 1.9), (-21.6, 3.0, 1.4, 1.4, 1.2))): b = MB(); crate_(b, x, y, TANK, w_, d, h, i); s.put(b, f'cr{i}', 'fixed', 'wood', [box(x, y, TANK + h / 2, w_ / 2, d / 2, h / 2)], inner=True)
        winch(s, 'wi', -28.6, 0, DK, 90); cowl(s, 'c1', -28.4, 3.4, DK, 1.8, 200); cowl(s, 'c2', -13.4, -4.6, DK, 1.8, -20); bitts(s, 'b1', -39.4, 3.2, DK + 2.2, 30); bitts(s, 'b2', -39.4, -3.2, DK + 2.2, -30); mast(s, 'mast', -29.0, 0 if False else -1.9, DK, DK + 12, .26, DK + 6.2, ((-28.6, -1.0, DK + 1.2, -18, 3.2, DK + 8.2),))
        cradle(s, 'cr', [-37, -33.5, -30, -26.5, -23, -19.5, -16, -12.5, -9, -5.5, -2, 1.5], -38.6, 4.2, (-38.6,)); [trestle(s, f'tre{sg}', *OPEN3[sg], sg, -1) for sg in (1, -1)]
        b = MB(); ybox(b, -45.4, -43.4, -.12, .12, .3, 6.2, 'laivap'); [b.box((-42.6, math.cos(a) * 1.0, 2.4 + math.sin(a) * 1.0), (.1, .7, 1.7), 'brass', (math.degrees(a) - 90, 0, 24), ch=.03) for a in (.5, 2.0, 3.6, 5.2)]; b.tube([(-43.2, 0, 2.4), (-40, 0, 2.4)], .26, 'rust', 10); s.put(b, 'rudder', 'fixed', 'steel', [box(-44.2, 0, 3.2, 1.0, .1, 3)])
    return s
def boat_(b, x, y, z):
    """Ship's boat under a cover."""
    n = 8
    for i in range(n):
        a, e = -2.7 + 5.4 * i / n, -2.7 + 5.4 * (i + 1) / n; w = lambda t: .85 * (1 - abs(t / 2.75) ** 2.6)
        for sg in (-1, 1): face(b, [(x + a, y + sg * w(a), z + .55), (x + e, y + sg * w(e), z + .55), (x + e, y + sg * w(e) * .55, z - .1), (x + a, y + sg * w(a) * .55, z - .1)], 'laivav', (0, sg, -.2), 3); face(b, [(x + a, y + sg * w(a), z + .55), (x + e, y + sg * w(e), z + .55), (x + e, y, z + .85), (x + a, y, z + .85)], 'canvas', (0, sg * .3, 1), 3)
        face(b, [(x + a, y - w(a) * .55, z - .1), (x + e, y - w(e) * .55, z - .1), (x + e, y + w(e) * .55, z - .1), (x + a, y + w(a) * .55, z - .1)], 'laivav', (0, 0, -1), 3)
    [ybox(b, x + d - .08, x + d + .08, y - .6, y + .6, z - .45, z + .02, 'oldcut') for d in (-1.5, 1.5)]
def tk_silta():
    """Gangway from the quay to the ship: 8.6 m long, climbs 2.2 m. Origin at the quay, goes along +y (blender), so towards -z of the game."""
    s = Set('tk_silta'); s.ground = False; b = MB(); L, up, w = 8.8, 2.24, 1.8; an = math.degrees(math.atan2(up, L)); D_ = math.hypot(L, up); M = T(0, -.35, .03, rx=an); n = 22; [b.box((0, (i + .5) * D_ / n, 0), (w, D_ / n - .03, .05), 'planks', M=M, grain=0) for i in range(n)]
    for sg in (-1, 1): b.box((sg * (w / 2 - .08), D_ / 2, -.13), (.1, D_, .2), 'oldcut', M=M, grain=1)
    [b.box((0, (i + .5) * .6, .04), (w - .2, .05, .03), 'oldcut', M=M) for i in range(15)]; s.put(b, 'plank', 'fixed', 'wood', [mbox(M, (0, D_ / 2, -.08), (w / 2, D_ / 2 + .05, .1))])
    for sg, g in ((-1, 'a'), (1, 'b')):
        with s.at(M @ T(sg * (w / 2 - .04), 0, 0, rz=90), 'r' + g): rail(s, '', [(.5, 0), (D_ - .4, 0)], .02, .95, hp=50)
    return s
# ------------------------------------------------------------------ what else belongs to the yard
def tk_sukellusvene():
    """Submarine on her blocks in the northern dock, 60 m along x. One crosses the dock over her deck, or walks through under her belly. Origin: sea level."""
    s = Set('tk_sukellusvene'); s.ground = False; b = MB(); B = []; zc, R = -1.7, 2.2; r_ = lambda x: R * max(.03, (1 - max(0, (x - 14) / 16.2) ** 2.4)) ** .6 if x > 14 else R * max(.03, 1 - max(0, (-12 - x) / 18.2) ** 2) ** .75; zz = lambda x: zc + (R - r_(x)) * (.55 if x < 0 else .2)
    xs = list(np.linspace(-30, 30, 31)); n = 14
    for a, e in zip(xs, xs[1:]):
        for k in range(n):
            P = [(x, math.cos(t) * r_(x), zz(x) + math.sin(t) * r_(x)) for x, t in ((a, 6.2832 * k / n), (e, 6.2832 * k / n), (e, 6.2832 * (k + 1) / n), (a, 6.2832 * (k + 1) / n))]; m = V(P[0]) + V(P[2]); up = math.sin(6.2832 * (k + .5) / n); b.add(P, [(0, 3, 2, 1)] if False else [(0, 1, 2, 3)], [[(a * .6, k * .55), (e * .6, k * .55), (e * .6, (k + 1) * .55), (a * .6, (k + 1) * .55)]], 'laivap' if up < -.1 else 'laivam', True)
    for a, e in zip(xs[::3], xs[3::3]): m = (a + e) / 2; q = r_(m); B.append(box(m, 0, zz(m), (e - a) / 2, q * .92, q * .7)); B.append(box(m, 0, zz(m), (e - a) / 2, q * .6, q * .96))
    s.put(b, 'hull', 'fixed', 'steel', B); b = MB(); B = []; w = lambda x: 1.45 * max(.12, 1 - max(0, (abs(x + .5) - 13) / 15.5) ** 2.2); xs = list(np.linspace(-28, 27, 23))
    for a, e in zip(xs, xs[1:]):
        face(b, [(a, -w(a), .7), (e, -w(e), .7), (e, w(e), .7), (a, w(a), .7)], 'kansi', (0, 0, 1), 1.6); [face(b, [(a, g * w(a), .7), (e, g * w(e), .7), (e, g * (w(e) + .3), -.4), (a, g * (w(a) + .3), -.4)], 'laivam', (0, g, .2), 2) for g in (-1, 1)]; B.append(box((a + e) / 2, 0, .45, (e - a) / 2, max(w(a), w(e)), .25))
    s.put(b, 'deck', 'fixed', 'steel', B)
    # tower with its platform, gun, rudders, screws
    b = MB(); B = []; P = [(-2.2, 0), (-1.6, .95), (2.6, 1.0), (4.2, .5), (4.6, 0), (4.2, -.5), (2.6, -1.0), (-1.6, -.95)]
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]): face(b, [(x0, y0, .7), (x1, y1, .7), (x1, y1, 3.3), (x0, y0, 3.3)], 'laivam', (y0 + y1 and (y1 - y0) or (x0 + x1 - 2.4), (y0 + y1), 0), 1.4); face(b, [(x0 * .97, y0 * .97, 2.4), (x1 * .97, y1 * .97, 2.4), (x1 * .97, y1 * .97, 3.3), (x0 * .97, y0 * .97, 3.3)], 'laivam', (-(x0 + x1 - 2.4), -(y0 + y1), 0), 1.4)
    [tri(b, [(1.2, 0, 2.4), (*p, 2.4), (*q, 2.4)], 'kansi', (0, 0, 1)) for p, q in zip(P, P[1:] + P[:1])]; [b.tube([(1.6 + d, 0, 2.4), (1.6 + d, 0, 6.6 - d)], .09, 'iron', 8) for d in (0, .9)]; B += [box(1.0, 0, 2.0, 2.7, .92, 1.3), box(3.9, 0, 2.0, .5, .5, 1.3)]; s.put(b, 'tower', 'fixed', 'steel', B)
    b = MB(); b.lathe([(.5, 0), (.42, .5), (.3, .8), (0, .8)], 'laivam', 12, M=T(9.5, 0, .7)); b.tube([(9.1, 0, 1.75), (12.6, 0, 1.95)], [.13, .06], 'laivam', 10); ybox(b, 8.6, 9.7, -.3, .3, 1.5, 2.0, 'laivam'); s.put(b, 'gun', 'fixed', 'steel', [box(9.5, 0, 1.4, .8, .4, .7), box(11.4, 0, 1.85, 1.3, .1, .12)])
    b = MB(); [ybox(b, -28.6, -26.6, g * .5 - .08, g * .5 + .08, -3.7, -1.0, 'laivap') for g in (-1, 1)]; [ybox(b, -26.0, -24.6, min(g * 1.0, g * 2.8), max(g * 1.0, g * 2.8), -2.0, -1.9, 'laivap') for g in (-1, 1)]; [[b.box((-25.6, g * 1.2 + math.cos(t) * .42, -2.9 + math.sin(t) * .42), (.06, .34, .75), 'brass', (math.degrees(t) - 90, 0, 24), ch=.015) for t in (.5, 2.6, 4.7)] for g in (-1, 1)]; s.put(b, 'tail', 'fixed', 'steel', [box(-27.6, 0, -2.4, 1, .6, 1.3)])
    b = MB(); B = []
    for x in range(-24, 27, 6): b.box((x, 0, -5.35), (.6, 3.4, .86), 'oldcut', ch=.02); b.box((x, 0, -4.5), (.5, 2.6, .8), 'oldcut', ch=.02); [b.box((x, g * 1.7, -3.9), (.45, .7, 1.1), 'oldcut', (0, 0, 0), ch=.02) for g in (-1, 1)]; B += [box(x, 0, -4.85, .3, 1.6, .95), *[box(x, g * 1.7, -4.1, .24, .35, .8) for g in (-1, 1)]]
    s.put(b, 'blocks', 'fixed', 'wood', B)
    # planks from both quays
    for X, g in ((12.0, 1), (-12.0, -1)):
        L = 10.2; dz = 1.5; D_ = math.hypot(L, dz); an = math.degrees(math.atan2(dz, L)); M = T(X, g * 1.15, .74, rz=0 if g > 0 else 180) @ T(rx=an); b = MB(); [b.box((k, D_ / 2, 0), (.36, D_, .06), 'planks', M=M, grain=1) for k in (-.57, -.19, .19, .57)]; [b.box((0, .3 + k * .62, .045), (1.45, .05, .035), 'oldcut', M=M) for k in range(16)]; s.put(b, f'pl{g}', 'fixed', 'wood', [mbox(M, (0, D_ / 2, -.05), (.78, D_ / 2 + .1, .08))])
        with s.at(M @ T(.74, 0, 0, rz=90), f'pr{g}'): rail(s, '', [(.6, 0), (D_ - .6, 0)], .02, .9, hp=40)
        with s.at(M @ T(-.74, 0, 0, rz=90), f'ps{g}'): rail(s, '', [(.6, 0), (D_ - .6, 0)], .02, .9, hp=40)
    return s
def tk_ponttoni():
    """Pontoon bridge across the flooded dock: rafts on iron tanks, 23 m along y, with a ramp as wide as itself up to the quay at both ends. Origin: middle of the dock, sea level."""
    s = Set('tk_ponttoni'); s.ground = False; b = MB(); B = []; W, Z = 2.3, .62
    for k in range(5): y = -6 + k * 3.0; [b.tube([(sx * 1.25 - .9, y, -.02), (sx * 1.25 + .9, y, -.02)], .56, 'rust', 12) for sx in (-1, 1)]
    for x in (-1.7, -.6, .6, 1.7): ybox(b, x - .09, x + .09, -7.3, 7.3, Z - .22, Z - .05, 'oldcut')
    n = 56; q = random.Random(5); [b.box((0, -7.3 + (i + .5) * 14.6 / n, Z - .025), (2 * W + q.uniform(-.08, .08), 14.6 / n - .02, .05), 'planks', grain=0) for i in range(n)]; B.append(box(0, 0, Z - .3, W, 7.35, .3)); s.put(b, 'raft', 'fixed', 'wood', B)
    for g in (-1, 1):
        L = 5.0; dz = Q - Z + .04; D_ = math.hypot(L, dz); an = math.degrees(math.atan2(dz, L)); M = T(0, g * 7.1, Z + .01, rz=0 if g > 0 else 180) @ T(rx=an); b = MB(); [b.box((-2.112 + k * .352, D_ / 2, 0), (.33, D_, .06), 'planks', M=M, grain=1) for k in range(13)]; [b.box((0, .25 + k * .5, .045), (4.4, .05, .035), 'oldcut', M=M) for k in range(10)]; o = B2(); o.b = b; ya, ye = g * 7.36, g * (7.1 + L)  # a crib of timber fills the space below: nobody swims in under it
        for x in (-2.24, 2.24): face(b, [(x, ya, -1.7), (x, ye, -1.7), (x, ye, Q - .06), (x, ya, Z - .02)], 'oldcut', (x, 0, 0), 1.3); [ybox(b, x - .07, x + .07, min(y, y + g * .14), max(y, y + g * .14), -1.7, Z + (Q - Z) * (abs(y) - 7.1) / L - .02, 'creosote') for y in (g * 8.4, g * 10.0, g * 11.6)]
        under(o, ya, Z, ye, Q, -2.26, 2.26, -1.9, False, 6); s.put(b, f'ramp{g}', 'fixed', 'wood', [mbox(M, (0, D_ / 2, -.05), (2.29, D_ / 2 + .12, .08))] + o.B)
    for i, (x, y, w, d, h) in enumerate(((-1.4, -3.6, 1.2, 1.5, 1.0), (1.5, .4, 1.1, 1.6, 1.15), (-1.5, 4.0, 1.1, 1.2, .95))): b = MB(); crate_(b, x, y, Z, w, d, h, i); s.put(b, f'cr{i}', 'fixed', 'wood', [box(x, y, Z + h / 2, w / 2, d / 2, h / 2)])
    # on one side a landing of boards slopes down into the water: whoever fell in climbs out here
    X, L, y0, an = W - .04, 3.1, -4.2, 35.5; D_ = L / math.cos(math.radians(an)); M = T(X, y0, Z - .02) @ T(ry=an); b = MB(); [b.box((D_ / 2, -1.19 + k * .34, 0), (D_, .32, .06), 'planks', M=M, grain=0) for k in range(8)]; [b.box((.3 + k * .46, 0, .045), (.05, 2.6, .035), 'oldcut', M=M) for k in range(8)]; [b.box((D_ / 2, y, -.1), (D_, .12, .16), 'creosote', M=M) for y in (-1.1, 1.1)]; s.put(b, 'landing', 'fixed', 'wood', [mbox(M, (D_ / 2, 0, -.05), (D_ / 2 + .06, 1.36, .08))])
    return s
def tk_lotja():
    """Iron lighter made fast beside a pontoon: flat deck, upright sides, an open hold with crates to climb out over. 14.6 m along y like the pontoon. Origin: sea level."""
    s = Set('tk_lotja'); s.ground = False; b = MB(); B = []; W, L, Z = 2.2, 7.3, .62; hw, hl, zf = 1.35, 4.2, -.62
    for x in (-W, W): face(b, [(x, -L, -1.0), (x, L, -1.0), (x, L, Z), (x, -L, Z)], 'rust', (x, 0, 0), 1.6); ybox(b, x - .07, x + .07, -L, L, Z - .16, Z + .04, 'laivam')
    for y in (-L, L): face(b, [(-W, y, -1.0), (W, y, -1.0), (W, y, Z), (-W, y, Z)], 'rust', (0, y, 0), 1.6)
    for r in ((-W, W, -L, -hl), (-W, W, hl, L), (-W, -hw, -hl, hl), (hw, W, -hl, hl)): flatz_(b, r, Z, 'kansi'); B.append(box((r[0] + r[1]) / 2, (r[2] + r[3]) / 2, (Z - 1.0) / 2, (r[1] - r[0]) / 2, (r[3] - r[2]) / 2, (Z + 1.0) / 2))
    flatz_(b, (-hw, hw, -hl, hl), zf, 'planks'); B.append(box(0, 0, zf - .2, hw, hl, .2)); [face(b, [(x, -hl, zf), (x, hl, zf), (x, hl, Z), (x, -hl, Z)], 'rust', (-x, 0, 0), 1.6) for x in (-hw, hw)]; [face(b, [(-hw, y, zf), (hw, y, zf), (hw, y, Z), (-hw, y, Z)], 'rust', (0, -y, 0), 1.6) for y in (-hl, hl)]
    s.put(b, 'hull', 'fixed', 'steel', B); b = MB(); B = []  # coaming with gaps at both ends, where the steps are
    for x in (-hw, hw): ybox(b, x - .05, x + .05, -hl + 1.5, hl - 1.5, Z, Z + .45, 'laivam'); B.append(box(x, 0, Z + .22, .06, hl - 1.5, .23))
    for i, (g, h) in enumerate(((-1, .42), (-1, .84), (1, .42), (1, .84))): y0, y1 = sorted((g * (hl - (.65 if h > .5 else 1.35)), g * (hl - (0 if h > .5 else .65)))); ybox(b, -hw + .05, hw - .05, y0, y1, zf, zf + h, 'oldcut'); B.append(box(0, (y0 + y1) / 2, zf + h / 2, hw - .05, (y1 - y0) / 2, h / 2))
    for x, y, w, d, h in ((-.6, .9, 1.2, 1.3, 1.5), (.7, -1.3, 1.1, 1.0, 1.1)): crate_(b, x, y, zf, w, d, h, 1); B.append(box(x, y, zf + h / 2, w / 2, d / 2, h / 2))
    for g in (-1, 1): b.lathe([(.1, 0), (.1, .4), (.16, .42), (.16, .5), (0, .5)], 'iron', 10, M=T(-1.6, g * 6.3, Z)); B.append(box(-1.6, g * 6.3, Z + .25, .12, .12, .25))
    s.put(b, 'hold', 'fixed', 'wood', B); return s
def tk_lattia():
    """The floor of the works hall: a street of clinker down the middle, slabs of concrete on both sides, some broken or gone. 39.4 m along x, 27.2 m along y. Origin: the quay."""
    s = Set('tk_lattia'); s.ground = False; b = MB(); q = random.Random(12); X, Y, z = 19.7, 13.6, .05; nx, ny = 14, 4; c0, c1 = -1.7, 1.7
    face(b, [(-X, c0, z), (X, c0, z), (X, c1, z), (-X, c1, z)], 'clinker', (0, 0, 1), 1)
    for a, e in ((-Y, c0), (c1, Y)):
        for i in range(nx):
            for j in range(ny):
                if q.random() < .10: continue
                x0, x1 = -X + 2 * X * i / nx + .03, -X + 2 * X * (i + 1) / nx - .03; y0, y1 = a + (e - a) * j / ny + .03, a + (e - a) * (j + 1) / ny - .03; h = z + q.uniform(-.012, .012); face(b, [(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], 'concrete', (0, 0, 1), 2.4)
    for y in (c0, c1): ybox(b, -X, X, y - .08, y + .08, -.1, z + .02, 'granite')
    s.put(b, 'floor', 'fixed', 'stone', [box(0, 0, -.1, X, Y, z + .09)]); return s
def tk_pumppu():
    """Pump house of brick over a stair shaft: 14.6 m along y, the door in the southern end. Origin: level of the quay."""
    s = Set('tk_pumppu'); s.ground = False; s.sky = lambda p: .62; b = MB(); B = []; w, y0, y1, h = 1.42, -7.3, 7.3, 2.6; win = lambda *c: [(a - .35, a + .35, 1.2, 2.0) for a in c]
    swall(b, B, (-w, y1), (-w, y0), 0, h, win(3, 7.3, 11.6), 'brick', 'brick', .3, 2.0); swall(b, B, (w, y0), (w, y1), 0, h, win(3, 7.3, 11.6), 'brick', 'brick', .3, 2.0); swall(b, B, (-w, y0), (w, y0), 0, h, [(w - .72, w + .72, 0, 2.15)], 'brick', 'brick', .3, 2.0); swall(b, B, (w, y1), (-w, y1), 0, h, (), 'brick', 'brick', .3, 2.0); s.put(b, 'walls', 'fixed', 'stone', B)
    b = MB(); B = []; e, t = w + .45, h + .95
    for g in (-1, 1): quad(b, [(g * e, y0 - .4, h - .12), (g * e, y1 + .4, h - .12), (0, y1 + .4, t), (0, y0 - .4, t)][::g], 'punatiili', None, None, 2.4); quad(b, [(g * e, y0 - .4, h - .2), (g * e, y1 + .4, h - .2), (0, y1 + .4, t - .08), (0, y0 - .4, t - .08)][::-g], 'planks', None, None, 2.4); M = T(g * e / 2, 0, (h + t) / 2 - .1, ry=g * math.degrees(math.atan2(t - h + .12, e))); B.append(mbox(M, (0, 0, 0), (math.hypot(e, t - h) / 2, (y1 - y0) / 2 + .4, .05)))
    for y, sg in ((y0, -1), (y1, 1)): tri(b, [(-w - .15, y + sg * .15, h - .02), (w + .15, y + sg * .15, h - .02), (0, y + sg * .15, t - .15)], 'brick', (0, sg, 0)); tri(b, [(-w - .15, y - sg * .15, h - .02), (w + .15, y - sg * .15, h - .02), (0, y - sg * .15, t - .15)], 'brick', (0, -sg, 0)); B.append(box(0, y, h + .3, w * .6, .15, .32))
    s.put(b, 'roof', 'fixed', 'wood', B); b = MB(); [ybox(b, x - .1, x + .1, y0 - .17, y0 + .17, 0, 2.25, 'oldcut') for x in (-.8, .8)]; ybox(b, -.9, .9, y0 - .17, y0 + .17, 2.15, 2.35, 'oldcut'); s.put(b, 'frame', 'fixed', 'wood', [box(-.8, y0, 1.1, .1, .17, 1.1), box(.8, y0, 1.1, .1, .17, 1.1)]); bulb(s, 'l', 0, -5.6, 2.35) if False else None; return s
def tk_nosturi():
    """The big crane of the yard, a landmark one sees from everywhere: a portal on four legs, a turning house, a long arm over the dock. Origin: level of the quay."""
    s = Set('tk_nosturi'); s.ground = False; b = MB(); B = []; g_ = 3.5; H_ = 11.0
    for sx in (-1, 1):
        for sy in (-1, 1): b.box((sx * g_, sy * g_, .35), (1.5, .8, .7), 'laivam', ch=.04); strut(b, (sx * g_, sy * g_, .6), (sx * 2.2, sy * 2.2, H_), .42, .42, 'girder'); B += [box(sx * g_, sy * g_, .35, .75, .4, .35), box(sx * 3.1, sy * 3.1, 3.2, .38, .38, 3.0), box(sx * 2.5, sy * 2.5, 8.2, .35, .35, 2.8)]
        for z0, z1 in ((3.6, 7.2), (7.2, 10.6)):
            k = lambda z: g_ - (g_ - 2.2) * (z - .6) / (H_ - .6)
            for c in ((lambda a, z: (sx * k(z), a * k(z), z)), (lambda a, z: (a * k(z), sx * k(z), z))): strut(b, c(-1, z0), c(1, z1), .1, .1, 'girder'); strut(b, c(1, z0), c(-1, z1), .1, .1, 'girder'); strut(b, c(-1, z0), c(1, z0), .16, .16, 'girder')
    ybox(b, -2.7, 2.7, -2.7, 2.7, H_, H_ + .3, 'laivah'); b.lathe([(1.7, 0), (1.7, .7), (0, .7)], 'laivam', 18, M=T(0, 0, H_ + .3)); B.append(box(0, 0, H_ + .5, 2.7, 2.7, .5)); s.put(b, 'portal', 'fixed', 'steel', B)
    b = MB(); B = []; z = H_ + 1.0; ybox(b, -6.4, 2.6, -1.7, 1.7, z, z + .3, 'girder'); ybox(b, -5.2, .4, -1.6, 1.6, z + .3, z + 3.0, 'aalto'); ybox(b, -5.5, .7, -1.8, 1.8, z + 3.0, z + 3.15, 'laivah'); ybox(b, -7.4, -5.4, -1.5, 1.5, z - .9, z + 1.2, 'concrete'); ybox(b, .5, 2.4, -1.5, .1, z + .3, z + 2.6, 'laivav'); B += [box(-2.4, 0, z + 1.6, 3.0, 1.7, 1.6), box(-6.4, 0, z + .2, 1, 1.5, 1.05), box(1.4, -.6, z + 1.4, 1, .8, 1.2)]
    tip = (24, 0, z + 11.0)
    for sy in (-1, 1): p = (1.8, sy * 1.2, z + .3); strut(b, p, (tip[0], sy * .25, tip[2]), .2, .2, 'girder'); p2 = (-.4, sy * 1.0, z + 3.1); strut(b, p2, (13.4, sy * .6, z + 7.6), .14, .14, 'girder')
    for i in range(12):
        t0, t1 = i / 12, (i + 1) / 12; f = lambda t, sy: (1.8 + (tip[0] - 1.8) * t, sy * (1.2 - .95 * t), z + .3 + (tip[2] - z - .3) * t); strut(b, f(t0, -1), f(t1, 1), .07, .07, 'girder'); strut(b, f(t0, 1), f(t0, -1), .09, .09, 'girder')
    strut(b, (-1.6, 0, z + 3), (-1.6, 0, z + 7.4), .24, .24, 'girder'); wire(b, (-1.6, 0, z + 7.4), tip, .3, .025); wire(b, (-1.6, 0, z + 7.4), (-6.2, 0, z + 1.2), .1, .025); wire(b, tip, (tip[0], 0, z - 3.0), 0, .02); b.lathe([(0, 0), (.22, .1), (.24, .5), (.08, .7)], 'iron', 10, M=T(tip[0], 0, z - 3.7)); B.append(mbox(along((1.8, 0, z + .3), tip), (12.3, 0, 0), (12.3, .5, .12))); s.put(b, 'arm', 'fixed', 'steel', B); return s
def tk_majakka():
    """The lighthouse: a square house of stone with a stair along its walls, a terrace with a wall round it, and on that the round tower with the lamp. Front = -y (blender). Origin: ground."""
    s = Set('tk_majakka'); s.sky = lambda p: .8; W, t, F1, F2 = 3.9, .45, 3.1, 6.2; i_ = W - t; mat, inn = 'kalkki', 'kalkki'; b = MB(); B = []; win = lambda *c: [(a - .42, a + .42, z + .95, z + 2.1) for a in c for z in (0, F1)]; hd = t / 2
    swall(b, B, (-W + hd, -W + hd), (W - hd, -W + hd), -.6, F2 + .95, [(2.75, 4.15, 0, 2.2), (3.0, 3.9, F1 + .95, F1 + 2.1), (1.0, 1.7, F1 + .95, F1 + 2.1)], mat, inn, t, 2.2); swall(b, B, (W - hd, -W + hd), (W - hd, W - hd), -.6, F2 + .95, [(3.2, 4.0, F1 + .95, F1 + 2.1), (1.4, 2.2, .95, 2.1)], mat, inn, t, 2.2)
    swall(b, B, (W - hd, W - hd), (-W + hd, W - hd), -.6, F2 + .95, [(3.0, 4.3, 0, 2.2), (3.2, 4.0, F1 + .95, F1 + 2.1)], mat, inn, t, 2.2); swall(b, B, (-W + hd, W - hd), (-W + hd, -W + hd), -.6, F2 + .95, [(3.2, 4.0, F1 + .95, F1 + 2.1), (5.0, 5.8, .95, 2.1)], mat, inn, t, 2.2); s.put(b, 'walls', 'fixed', 'stone', B)
    b = MB(); [ybox(b, sx * W - .06, sx * W + .06, sy * W - .4, sy * W + .4, -.6, F2 + .9, 'granite') for sx in (-1, 1) for sy in (-1, 1)]; [ybox(b, sx * W - .4, sx * W + .4, sy * W - .06, sy * W + .06, -.6, F2 + .9, 'granite') for sx in (-1, 1) for sy in (-1, 1)]
    for a0, a1, c0, c1 in ((-W, W, -W - .06, -W + .06), (-W, W, W - .06, W + .06)): ybox(b, a0, a1, c0, c1, F1 - .1, F1 + .12, 'granite')
    for a0, a1, c0, c1 in ((-W - .06, -W + .06, -W, W), (W - .06, W + .06, -W, W)): ybox(b, a0, a1, c0, c1, F1 - .1, F1 + .12, 'granite')
    for q in ((-W - .08, W + .08, -W - .08, -W + t + .08), (-W - .08, W + .08, W - t - .08, W + .08), (-W - .08, -W + t + .08, -W + t, W - t), (W - t - .08, W + .08, -W + t, W - t)): ybox(b, *q, F2 + .95, F2 + 1.07, 'granite')
    s.put(b, 'stone', 'fixed', 'stone', [])  if False else s.put(b, 'stone', 'fixed', 'stone', [box(W, W, 1, .06, .06, 1)])
    # both flights lie on the lines on which the bots think (a yaw of a quarter turn, middle of the house on 0.75 m): 2.625 m from the middle; the floor above is open over them
    n = 17; run = .26; L = n * run; xm, sw = 2.625, .73; h1 = (-i_, -xm + .8, -1.3, L / 2); h2 = (xm - .8, i_, -L / 2, 1.3); b = MB(); B = []
    for z, H_, m in ((F1, h1, 'planks'), (F2, h2, 'granite')):
        for r in sub((-i_, i_, -i_, i_), H_): flatz_(b, r, z, m); flatz_(b, r, z - .22, 'planks', -1); B.append(box((r[0] + r[1]) / 2, (r[2] + r[3]) / 2, z - .11, (r[1] - r[0]) / 2, (r[3] - r[2]) / 2, .11))
        x0, x1, y0, y1 = H_; xi = x1 if x0 < 0 else x0; face(b, [(xi, y0, z - .22), (xi, y1, z - .22), (xi, y1, z), (xi, y0, z)], 'oldcut', (-1 if x0 < 0 else 1, 0, 0), 2); face(b, [(x0, y0, z - .22), (x1, y0, z - .22), (x1, y0, z), (x0, y0, z)], 'oldcut', (0, 1, 0), 2); face(b, [(x0, y1, z - .22), (x1, y1, z - .22), (x1, y1, z), (x0, y1, z)], 'oldcut', (0, -1, 0), 2)
    flatz_(b, (-i_, i_, -i_, i_), .02, 'granite'); B.append(box(0, 0, -.1, i_, i_, .12)); s.put(b, 'floors', 'fixed', 'wood', B)
    for k, (x, y, z, d, rz) in enumerate(((-xm, -L / 2, .02, F1 - .02, 90), (xm, L / 2, F1, F2 - F1, -90))):
        M = T(x, y, z, rz=rz); b = MB(); [b.box(((j + .5) * run, 0, (j + 1) * d / n - .03), (run + .02, 2 * sw, .06), 'planks', M=M, grain=1) for j in range(n)]; [strut(b, (0, sy * (sw - .04), -.05), (L, sy * (sw - .04), d - .05), .06, .24, 'oldcut', M) for sy in (-1, 1)]; an = math.degrees(math.atan2(d, L)); s.put(b, f'st{k}', 'fixed', 'wood', [mbox(M @ T(L / 2, 0, d / 2 + .02) @ T(ry=-an), (0, 0, -.06), (math.hypot(L, d) / 2 + .05, sw, .08))])
    e = .06; rail(s, 'r1', [(h1[1] + e, h1[3] - .6), (h1[1] + e, h1[2] - e), (h1[0] + .1, h1[2] - e)], F1, .95, hp=90); rail(s, 'r2', [(h2[0] - e, h2[2] + .6), (h2[0] - e, h2[3] + e), (h2[1] - .1, h2[3] + e)], F2, .95, hp=90)
    # the round tower with the lamp
    b = MB(); z = F2; rr = lambda q: 1.55 - .035 * (q - z); zs = [z, z + 2.2, z + 4.4, z + 6.6, z + 8.2]
    for i, (a, e) in enumerate(zip(zs, zs[1:])): b.lathe([(rr(a), a), (rr(e), e)], 'punatiili' if i % 2 else 'kalkki', 20)
    t = zs[-1]; b.lathe([(rr(t), t - .3), (2.05, t), (2.05, t + .14), (0, t + .14)], 'granite', 20); [b.tube([(math.cos(a) * 1.95, math.sin(a) * 1.95, t + .14), (math.cos(a) * 1.95, math.sin(a) * 1.95, t + 1.1)], .025, 'iron', 5) for a in np.arange(12) * math.pi / 6]; [b.tube([(math.cos(a) * 1.95, math.sin(a) * 1.95, t + q) for a in np.linspace(0, 6.2832, 25)], .025, 'iron', 5) for q in (.62, 1.1)]
    b.lathe([(1.0, t + .14), (1.0, t + .6)], 'laivah', 12); b.lathe([(.4, t + .6), (.5, t + 1.2), (.4, t + 1.9)], 'brass', 12); [b.tube([(math.cos(a) * 1.0, math.sin(a) * 1.0, t + .6), (math.cos(a) * 1.0, math.sin(a) * 1.0, t + 2.1)], .035, 'iron', 5) for a in np.arange(8) * math.pi / 4]; b.lathe([(1.25, t + 2.1), (.9, t + 2.6), (.2, t + 3.0), (.18, t + 3.3), (0, t + 3.4)], 'punatiili', 16); s.put(b, 'lamp', 'fixed', 'stone', [box(0, 0, z + 4, 1.1, 1.1, 4), box(0, 0, z + 4, 1.45, .6, 4), box(0, 0, z + 4, .6, 1.45, 4), box(0, 0, t + .07, 1.6, 1.6, .1), box(0, 0, t + 1.6, .8, .8, 1.6)]); return s
def tri(b, p, mat, n, sc=.8):
    P = [V(q) for q in p]; o = (0, 1, 2) if (P[1] - P[0]).cross(P[2] - P[0]).dot(V(n)) > 0 else (2, 1, 0); h = (lambda q: (q.x, q.y)) if abs(n[2]) > .5 else (lambda q: (q.x + q.y, q.z)); b.add(p, [o], [[tuple(c * sc for c in h(P[i])) for i in o]], mat)
def flatz_(b, r, z, mat, up=1): face(b, [(r[0], r[2], z), (r[1], r[2], z), (r[1], r[3], z), (r[0], r[3], z)], mat, (0, 0, up), 2.2)
def tk_runko():
    """A wooden ship on the slip, half built: keel, ribs, the first planks. One walks through her as through a hall without walls. 18 m along x, bow at +x. Origin: ground."""
    s = Set('tk_runko'); b = MB(); B = []; L = 8.6; hw = lambda x, z: 2.75 * max(0, 1 - max(0, (x - 1) / (7.4 + .34 * z)) ** 2.1 - .35 * max(0, (-3 - x) / 5.6) ** 2) * min(1, (.30 + .70 * min(1, z / 1.9) ** .55)); top = lambda x: 3.5 + .05 * max(0, x) ** 1.5 * .35 + .02 * max(0, -x) ** 1.4; ybox(b, -8.6, 8.0, -.16, .16, .12, .34, 'oldcut'); [ybox(b, x - .3, x + .3, -.6, .6, 0, .14, 'oldcut') for x in range(-8, 9, 2)]
    strut(b, (7.9, 0, .2), (9.9, 0, 4.3), .3, .3, 'oldcut'); strut(b, (-8.5, 0, .2), (-9.1, 0, 3.9), .3, .3, 'oldcut'); B += [mbox(along((7.9, 0, .2), (9.9, 0, 4.3)), (2.2, 0, 0), (2.2, .15, .15)), mbox(along((-8.5, 0, .2), (-9.1, 0, 3.9)), (1.8, 0, 0), (1.8, .15, .15))]; xs = np.arange(-7.8, 8.0, 1.05)
    for x in xs:
        zt = top(x)
        for sg in (-1, 1):
            zs = [.24, .5, 1.0, 1.7, 2.5, zt]; pts = [(x, sg * (hw(x, z) if z > .24 else .1), z) for z in zs]; [strut(b, p, q, .13, .17, 'planks') for p, q in zip(pts, pts[1:])]; m = max(hw(x, 1.7), .1); B.append(box(x, sg * (hw(x, 2.6) - .02), 2.5, .07, .1, 1.0)); B.append(box(x, sg * m * .97, 1.1, .07, .12, .6))
    gap = {1: (-2.4, .2), -1: (1.6, 4.2)}  # ways in through the sides
    for sg in (-1, 1):
        for z in (.55, .78, 1.01, 1.24, 1.47, 1.7, 3.2, 3.42):
            for a, e in zip(xs, xs[1:]):
                if z < 2 and gap[sg][0] < (a + e) / 2 < gap[sg][1]: continue
                p, q = (a, sg * (hw(a, z) + .1), z), (e, sg * (hw(e, z) + .1), z); strut(b, p, q, .06, .215, 'planks')
        for a, e in zip(xs[::2], [*xs[2::2]]):
            for lo, hi in ((.45, 1.82), (3.05, 3.55)):
                if lo < 2 and gap[sg][0] - .6 < (a + e) / 2 < gap[sg][1] + .6: continue
                z = (lo + hi) / 2; M = along((a, sg * (hw(a, z) + .08), z), (e, sg * (hw(e, z) + .08), z)); l = math.dist((a, hw(a, z)), (e, hw(e, z))); B.append(mbox(M, (l / 2, 0, 0), (l / 2, .07, (hi - lo) / 2)))
    for x in xs[1::3]: w = hw(x, 3.3); strut(b, (x, -w, 3.3), (x, w, 3.3), .16, .2, 'oldcut')
    for sg in (-1, 1):  # shores against the sides, and a walk of planks on trestles
        for x in (-6, -1.5 if sg < 0 else 2.2, 5.4): strut(b, (x, sg * (hw(x, 3) + .1), 2.9), (x, sg * (hw(x, 3) + 2.0), .02), .13, .13, 'oldcut')
    s.put(b, 'frame', 'fixed', 'wood', B); return s
def tapuli(name, W, D, H, seed, open_=False):
    """Stack of boards put up to dry, with air between them and a little roof: as high as a hut, one cannot see over it. Lies on sleepers on blocks of stone, so one may look under it when lying down. Boards along x."""
    s = Set(name); b = MB(); q = random.Random(seed); [b.box((x, y, .12), (.42, .42, .3), 'granite', ch=.03) for x in (-W / 2 + .4, 0, W / 2 - .4) for y in (-D / 2 + .4, D / 2 - .4)]; [ybox(b, x - .1, x + .1, -D / 2, D / 2, .25, .43, 'oldcut') for x in (-W / 2 + .4, 0, W / 2 - .4)]; z = .43; k = 0
    while z < H:
        t = .19; j = q.uniform(-.05, .05); ybox(b, -W / 2 + q.uniform(0, .14), W / 2 - q.uniform(0, .14), -D / 2 + .02 + j, D / 2 - .02 + j, z, z + t - .035, 'oldcut' if k % 5 == 2 else 'planks', grain=0) if False else [ybox(b, -W / 2 + q.uniform(0, .16), W / 2 - q.uniform(0, .16), y0, y0 + D / 3 - .05, z, z + t - .035, 'oldcut' if (k + i) % 4 == 2 else 'planks') for i, y0 in enumerate((-D / 2, -D / 6, D / 6))]; [ybox(b, x - .05, x + .05, -D / 2 - .03, D / 2 + .03, z + t - .035, z + t, 'oldcut') for x in (-W / 2 + .4, W / 2 - .4)]; z += t; k += 1
    e = .35; quad(b, [(-W / 2 - e, -D / 2 - e, z + .12), (W / 2 + e, -D / 2 - e, z + .12), (W / 2 + e, D / 2 + e, z + .5), (-W / 2 - e, D / 2 + e, z + .5)], 'planks', None, None, 1.4); quad(b, [(-W / 2 - e, D / 2 + e, z + .46), (W / 2 + e, D / 2 + e, z + .46), (W / 2 + e, -D / 2 - e, z + .08), (-W / 2 - e, -D / 2 - e, z + .08)], 'oldcut', None, None, 1.4); [ybox(b, x - .05, x + .05, D / 2 - .5, D / 2 - .4, z, z + .4, 'oldcut') for x in (-W / 2 + .3, W / 2 - .3)]; [face(b, [(-W / 2 - e, g * (D / 2 + e), z + (.08 if g < 0 else .46)), (W / 2 + e, g * (D / 2 + e), z + (.08 if g < 0 else .46)), (W / 2 + e, g * (D / 2 + e), z + (.13 if g < 0 else .51)), (-W / 2 - e, g * (D / 2 + e), z + (.13 if g < 0 else .51))], 'oldcut', (0, g, 0), 2) for g in (-1, 1)]
    s.put(b, 'stack', 'fixed', 'wood', [box(0, 0, (z + .25) / 2, W / 2, D / 2, (z - .25) / 2)]); return s
def tk_tapuli_a(): return tapuli('tk_tapuli_a', 5.6, 1.9, 3.3, 3)
def tk_tapuli_b(): return tapuli('tk_tapuli_b', 4.6, 1.9, 2.5, 8)
def tk_lohko():
    """A slice of a ship's hull on blocks, waiting to be put in: frames and plates, open at both ends, 8 m along x. One walks through it as through a tunnel, and there is a hole for the pipes in one side."""
    s = Set('tk_lohko'); b = MB(); B = []; L, W, R, Z = 4.0, 2.7, .9, .0; H = 4.1; P = [(-W, H), (-W, 1.3)] + [(-W + R - math.cos(t) * R, .28 + R - math.sin(t) * R) for t in (.35, .8, 1.25)] + [(-1.5, .28), (1.5, .28)] + [(W - R + math.sin(t) * R, .28 + R - math.cos(t) * R) for t in (.32, .77, 1.22)] + [(W, 1.3), (W, H)]; P = [(x, z) for x, z in P]
    for (y0, z0), (y1, z1) in zip(P, P[1:]):
        n = (z1 - z0 and 0, -(y1 - y0) if False else 0, 0); nx = V((0, z1 - z0, -(y1 - y0))); nx = nx if nx.dot(V((0, (y0 + y1) / 2, (z0 + z1) / 2 - 2))) > 0 else -nx; hole = z0 > 1.2 and z1 > 1.2 and y0 > 0 and y1 > 0
        for x0, x1 in (((-L, -.2), (1.2, L)) if hole else ((-L, 0), (0, L))): face(b, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], 'rust' if x0 > -1 and not hole else 'laivap', nx, 1.6); face(b, [(x0, y0 * .985, z0 + .02), (x1, y0 * .985, z0 + .02), (x1, y1 * .985, z1 + .02), (x0, y1 * .985, z1 + .02)], 'rust', -nx, 1.6)
        if hole: [face(b, [(-.2, y0, a), (1.2, y0, a), (1.2, y0, e), (-.2, y0, e)], 'laivap', (g, 0, 0) if False else (0, g, 0), 2) for a, e in ((1.3, 1.5), (2.9, H)) for g in (-1, 1)]
    for x in np.arange(-L + .1, L, .78):
        for (y0, z0), (y1, z1) in zip(P, P[1:]): strut(b, (x, y0 * .95, max(.36, z0 + .03)), (x, y1 * .95, max(.36, z1 + .03)), .05, .2, 'laivam')
    for x in np.arange(-L + .1, L, 1.56): strut(b, (x, -W * .95, H - .1), (x, W * .95, H - .1), .1, .22, 'laivam')
    for g in (-1, 1): strut(b, (-L, g * W, H - .06), (L, g * W, H - .06), .12, .12, 'laivam'); [strut(b, (x, g * (W + .1), 2.6), (x, g * (W + 1.5), .02), .14, .14, 'oldcut') for x in (-2.8, 2.8)]
    ybox(b, -L, L, -1.55, 1.55, .36, .42, 'planks'); [ybox(b, x - .2, x + .2, -1.6, 1.6, 0, .27, 'oldcut') for x in (-3, 0, 3)]
    for g in (-1, 1): X = g * (L + .55); M = T(X, 0, .2, ry=g * 20.5); b.box((0, 0, 0), (1.25, 2.2, .06), 'planks', M=M); B.append(mbox(M, (0, 0, -.03), (.64, 1.1, .06)))
    B += [box(0, 0, .3, L, 1.6, .12), box(0, -W, 2.55, L, .06, 1.55), box(-2.1, W, 2.55, 1.9, .06, 1.55), box(2.6, W, 2.55, 1.4, .06, 1.55), box(.5, W, 1.25, .7, .06, .25), box(.5, W, 3.5, .7, .06, .6)] + [mbox(T(0, g * 2.15, .75, rx=g * 42), (0, 0, 0), (L, .75, .07)) for g in (-1, 1)]
    s.put(b, 'hull', 'fixed', 'steel', B); return s
def tk_levyt():
    """Rack with plates of steel standing on edge, 6.4 m along x: no bullet goes through it, but there is a gap to look through."""
    s = Set('tk_levyt'); b = MB(); B = []; q = random.Random(4); [[strut(b, (x, y, 0), (x, y, 2.3), .12, .12, 'girder') for y in (-.8, 0, .8)] for x in (-3.0, -1.0, 1.0, 3.0)]; [ybox(b, -3.2, 3.2, y - .07, y + .07, .08, .24, 'oldcut') for y in (-.8, 0, .8)]; [strut(b, (x, -.85, 1.2), (x, .85, 1.2), .08, .08, 'girder') for x in (-3, -1, 1, 3)]
    for x0, x1, y0, n, h in ((-3.2, -.3, -.72, 5, 2.5), (.35, 3.2, -.7, 6, 2.2), (-3.0, .2, .1, 4, 2.1), (.9, 3.1, .15, 5, 2.6)):
        for i in range(n): M = T((x0 + x1) / 2 + q.uniform(-.12, .12), y0 + i * .1, .24, rx=q.uniform(-1.5, 1.5)); ybox(b, -(x1 - x0) / 2, (x1 - x0) / 2, -.014, .014, 0, h - q.uniform(0, .4), 'rust' if (i + n) % 2 else 'laivap', M)
        B.append(box((x0 + x1) / 2, y0 + n * .05, .24 + (h - .2) / 2, (x1 - x0) / 2, n * .05, (h - .2) / 2))
    s.put(b, 'rack', 'fixed', 'steel', B); return s
if __name__ == '__main__': main('telakka', [tk_1w, tk_1e, tk_2w, tk_2e, tk_3w, tk_3e, tk_laiva_a, tk_laiva_f, tk_silta, tk_sukellusvene, tk_ponttoni, tk_pumppu, tk_nosturi, tk_majakka, tk_runko, tk_tapuli_a, tk_tapuli_b, tk_lohko, tk_levyt, tk_lotja, tk_lattia])
