"""An old salt works, April 1945: walls of blackthorn in timber frames over which salt water trickled, with a walk on top; gate, torn piece, stairs, narrow bridges for the brine, wind pump, pump house, boiling house, salt store, colonnade, music pavilion, stacks of thorn.
A piece of wall runs along y (north), eight metres; the walk on top is at z = 9. The walls have a passage inside.
Run: FF_SUMMER=1 python3 tools/blender/saline45.py   then faces.py -- saline45_s and apart.py saline45_s"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from teras import *
Z, HW, BAY = 9.0, 3.2, 8.0
THORN, WOOD, DARK, DECK = 'dorn', 'oldlog', 'barn', 'planks'
def flat(b, pts, mat, M=None, c=1.0): quad(b, pts, mat, M, None, c)
def rect(b, B, x0, x1, y0, y1, z0, z1, mat, sides='wesntb', M=I4, c=1.2):
    """A box with only the faces one can see."""
    P = {'w': [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], 'e': [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], 's': [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], 'n': [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], 't': [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], 'b': [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)]}
    [flat(b, P[k], mat, M, c) for k in sides]
    if B is not None: B.append(mbox(M, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)))
def outer(z): return 4.05 - .95 * max(0, z) / 8.3
def thorn(b, B, sx, y0, y1, z0, z1, seed, spikes=40, ends=''):
    """One of the two walls of thorn between y0 and y1: the outer face leans in and bulges in layers, the inner one is upright."""
    f = lambda y, z: outer(z) + .10 * math.sin((z - .1) * 2 * math.pi / 1.28) + .09 * nz(y * 1.1 + seed, z * 1.7) if z > .05 else outer(0)
    n, m = max(1, round((y1 - y0) / .9)), max(1, round((z1 - z0) / .64)); V_ = [(sx * f(y0 + (y1 - y0) * i / n, z0 + (z1 - z0) * j / m), y0 + (y1 - y0) * i / n, z0 + (z1 - z0) * j / m) for j in range(m + 1) for i in range(n + 1)]; F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]; F = F if sx > 0 else [q[::-1] for q in F]
    b.add(V_, F, [[(V_[k][1], V_[k][2]) for k in q] for q in F], THORN, True); p = [(sx * 1.55, y1, z0), (sx * 1.55, y0, z0), (sx * 1.55, y0, z1), (sx * 1.55, y1, z1)]; flat(b, p if sx > 0 else p[::-1], THORN, None, 1.6)
    p = [(sx * 1.55, y0, z1), (sx * f(y0, z1), y0, z1), (sx * f(y1, z1), y1, z1), (sx * 1.55, y1, z1)]; flat(b, p if sx > 0 else p[::-1], THORN, None, 1.2)
    if z0 > .1: p = [(sx * 1.55, y1, z0), (sx * f(y1, z0), y1, z0), (sx * f(y0, z0), y0, z0), (sx * 1.55, y0, z0)]; flat(b, p if sx > 0 else p[::-1], THORN, None, 1.2)
    for y, o in ((y0, -1), (y1, 1)):
        if ('s' if o < 0 else 'n') in ends: p = [(sx * 1.55, y, z0), (sx * f(y, z0), y, z0), (sx * f(y, z1), y, z1), (sx * 1.55, y, z1)]; flat(b, p if sx * o < 0 else p[::-1], THORN, None, 1.2)
    q = random.Random(seed * 13 + (sx > 0))
    for _ in range(int(spikes * (y1 - y0) * (z1 - z0) / 64)): y, z = q.uniform(y0 + .1, y1 - .1), q.uniform(z0 + .2, z1 - .1); x = f(y, z) - .04; e = (q.uniform(.18, .5), q.uniform(-.4, .4), q.uniform(-.3, .25)); r = .02; v = [(sx * x, y - r, z), (sx * x, y + r, z + r), (sx * (x + e[0]), y + e[1], z + e[2])]; b.add(v, [(0, 1, 2), (2, 1, 0)], [[(0, 0), (.05, 0), (.02, .3)]] * 2, THORN)
    B.append(box(sx * (1.55 + 3.72) / 2, (y0 + y1) / 2, (z0 + z1) / 2, (3.72 - 1.55) / 2, (y1 - y0) / 2, (z1 - z0) / 2))
def frame(b, B, y, low=True, rake=(-1, 1), top=Z):
    """Upright timbers, cross beams and the raking struts outside."""
    for sx in (-1, 1): b.box((sx * 1.42, y, top / 2 - .1), (.22, .24, top - .2), WOOD, grain=2)
    b.box((0, y, 3.55), (3.0, .16, .22), WOOD, grain=0); b.box((0, y, top - .32), (2 * HW + .2, .2, .26), WOOD, grain=0)
    for sx in rake: strut(b, (sx * 5.75, y, -.3), (sx * 3.2, y, top - .7), .2, .24, WOOD); b.box((sx * 4.6, y, 2.9), (1.0, .14, .16), WOOD, grain=0); B.append(mbox(T(sx * 4.98, y, 2.1, ry=-sx * 15.6), (0, 0, 0), (.11, .13, 2.5)))
def walk(b, B, y0, y1, trough=True, x0=-HW, x1=HW):
    rect(b, B, x0, x1, y0, y1, Z - .16, Z, DECK, 'wetb')
    if trough: t0, t1 = y0 + 1.3, y1 - 1.3; rect(b, B, -.38, .38, t0, t1, Z, Z + .82, DARK, 'wesn'); flat(b, [(-.32, t0, Z + .7), (.32, t0, Z + .7), (.32, t1, Z + .7), (-.32, t1, Z + .7)], 'lasi_s' if False else 'dark')
def boards(b, B, y0, y1, sides=(-1, 1)):
    """The board walk at the foot, where the guests used to breathe the salt air."""
    for sx in sides: a, e = sorted((sx * 3.7, sx * 5.4)); rect(b, B, a, e, y0, y1, -.3, .3, DECK, 't' + ('e' if sx > 0 else 'w') + 'sn')
def sa_wand(name='sa_wand', seed=1):
    s = Set(name, ground=False); s.sky = .62; h = BAY / 2; b, B = MB(), []; [thorn(b, B, sx, -h, h, 0, 8.3, seed + sx) for sx in (-1, 1)]; s.put(b, 'dorn', 'fixed', 'wood', B); b, B = MB(), []; [frame(b, B, y) for y in (-2, 2)]; [b.box((sx * 1.42, 0, 2.1), (.1, BAY, .16), WOOD, grain=1) for sx in (-1, 1)]; [b.box((sx * 3.1, 0, 8.52), (.2, BAY, .2), WOOD, grain=1) for sx in (-1, 1)]; flat(b, [(-1.5, -h, .06), (1.5, -h, .06), (1.5, h, .06), (-1.5, h, .06)], DECK); s.put(b, 'holz', 'fixed', 'wood', B)
    b, B = MB(), []; walk(b, B, -h, h); boards(b, B, -h, h); s.put(b, 'steg', 'fixed', 'wood', B); return s
def sa_wand_b(): return sa_wand('sa_wand_b', 9)
def sa_tor():
    """A gate straight through both walls of thorn; the passage inside crosses it."""
    s = Set('sa_tor', ground=False); s.sky = .62; h, g, t = BAY / 2, 1.75, 3.4; b, B = MB(), []
    for sx in (-1, 1): thorn(b, B, sx, -h, -g, 0, 8.3, 3 + sx); thorn(b, B, sx, g, h, 0, 8.3, 5 + sx); thorn(b, B, sx, -g, g, t, 8.3, 7 + sx)
    s.put(b, 'dorn', 'fixed', 'wood', B); b, B = MB(), []; [frame(b, B, y) for y in (-2.9, 2.9)]
    for sx in (-1, 1):
        for sy in (-1, 1): p = [(sx * 1.5, sy * g, 0), (sx * 4.5, sy * g, 0), (sx * 4.5, sy * g, t), (sx * 1.5, sy * g, t)]; flat(b, p if sy > 0 else p[::-1], DARK); p = [(sx * 4.5, sy * g, 0), (sx * 4.5, sy * (g + .4), 0), (sx * 4.5, sy * (g + .4), t + .3), (sx * 4.5, sy * g, t)]; flat(b, p if sx * sy > 0 else p[::-1], DARK); b.box((sx * 4.5, sy * (g + .12), t / 2), (.26, .26, t), WOOD, grain=2); B.append(box(sx * 4.1, sy * (g + .15), t / 2, .5, .15, t / 2))
        p = [(sx * 1.5, -g, t), (sx * 4.5, -g, t), (sx * 4.5, g, t), (sx * 1.5, g, t)]; flat(b, p[::-1] if sx > 0 else p, DARK); b.box((sx * 4.55, 0, t + .16), (.3, 2 * g + .9, .32), WOOD, grain=1); q = [(sx * 4.3, -g - .5, t + 1.3), (sx * 5.5, -g - .5, t + .55), (sx * 5.5, g + .5, t + .55), (sx * 4.3, g + .5, t + 1.3)]; q = q if sx > 0 else q[::-1]; flat(b, q, 'shingle'); flat(b, [(x, y, z - .07) for x, y, z in q][::-1], DECK); B.append(box(sx * 4.1, 0, t + .3, .5, g + .3, .28))
    [b.box((sx * 3.1, 0, 8.52), (.2, BAY, .2), WOOD, grain=1) for sx in (-1, 1)]; flat(b, [(-1.5, -h, .06), (1.5, -h, .06), (1.5, h, .06), (-1.5, h, .06)], DECK); s.put(b, 'holz', 'fixed', 'wood', B); b, B = MB(), []; walk(b, B, -h, h); boards(b, B, -h, -g - .5); boards(b, B, g + .5, h); s.put(b, 'steg', 'fixed', 'wood', B); return s
def sa_bruch():
    """The torn end beside the breach: the walk hangs down from nine metres to two and a half, and one comes out of the passage through a hole in the western wall. The breach is to the south."""
    s = Set('sa_bruch', ground=False); s.sky = .62; h = BAY / 2; q = random.Random(4); b, B = MB(), []; z1 = 2.35; zt = lambda y: z1 + (Z - z1) * (y + h) / BAY
    for sx in (-1, 1):
        for k, (y0, y1) in enumerate(((2.4, h), (.6, 2.4), (-1.4, .6), (-h, -1.4))):
            top = max(.8, zt(y0) - .45 - .1 * k)
            if sx < 0 and k in (1, 2): thorn(b, B, sx, y0, y1, 2.45, max(2.7, top), 11 + k + sx, ends='sn') if top > 3 else None
            else: thorn(b, B, sx, y0, y1, 0, top, 11 + k + sx, ends='sn')
    s.put(b, 'dorn', 'fixed', 'wood', B); b, B = MB(), []; A = math.degrees(math.atan2(Z - z1, BAY)); M = T(0, 0, (Z + z1) / 2, rx=A); L = math.hypot(BAY, Z - z1) / 2
    for i in range(9): x = -2.85 + i * .71; e = q.uniform(-.7, .25) if i not in (3, 4, 5) else 0; b.box((x, -e / 2, -.05), (.66, 2 * L + e, .1), DECK, (0, q.uniform(-2, 2), 0), grain=1, M=M)
    [b.box((sx * 2.4, 0, -.2), (.2, 2 * L, .22), WOOD, grain=1, M=M) for sx in (-1, 0, 1)]; s.put(b, 'steg', 'fixed', 'wood', [mbox(M, (0, 0, -.1), (HW, L + .1, .1))])
    b, B = MB(), []; frame(b, B, 3.2); [strut(b, (sx * 1.42, 0, -.2), (sx * 1.3 + q.uniform(-.2, .2), .2, 4.6), .22, .22, WOOD) for sx in (-1, 1)]; [strut(b, (q.uniform(-3, 3), -4 + q.uniform(-1, .6), .2), (q.uniform(-3, 3), -2 + q.uniform(-1, 1), q.uniform(1.4, 2.0)), .16, .2, WOOD) for _ in range(5)]; rect(b, B, -1.55, 1.55, -h + .2, -1.5, -.2, 1.9, THORN, 'nst'); boards(b, B, .8, h, (-1,)); boards(b, B, -h, h, (1,)); flat(b, [(-1.5, -1.5, .06), (1.5, -1.5, .06), (1.5, h, .06), (-1.5, h, .06)], DECK); s.put(b, 'holz', 'fixed', 'wood', B); return s
def sa_haufen():
    """The breach itself: thorn, beams and boards in a heap one can walk over, fourteen by nine metres."""
    s = Set('sa_haufen', ground=False); q = random.Random(8); H = 2.35; f = lambda x, y: H * max(0, 1 - (abs(x) / 7.4) ** 1.5) * min(1, max(0, (4.75 - abs(y)) / .5) + .55) * (1 - .42 * math.exp(-((y - .3) / 1.7) ** 2)); b, B = MB(), []
    grid(b, -7.4, 7.4, -4.7, 4.7, lambda x, y: f(x, y) + (.10 * nz(x * 1.3, y * 1.3) if abs(x) < 6.8 else 0) - .25 * (abs(x) > 7.2), THORN, 16, 11); 
    for _ in range(26): x, y = q.uniform(-5.6, 5.6), q.uniform(-4.2, 4.2); a = q.uniform(0, 6.28); L = q.uniform(1.2, 3.4); z = f(x, y); dx, dy = math.cos(a) * L / 2, math.sin(a) * L / 2; strut(b, (x - dx, y - dy, f(x - dx, y - dy) + .02), (x + dx, y + dy, f(x + dx, y + dy) + .06), .12, .16, q.choice((WOOD, DARK, DECK)))
    n, m = 9, 7
    for i in range(n):
        for j in range(m): x0, x1 = -7.4 + 14.8 * i / n, -7.4 + 14.8 * (i + 1) / n; y0, y1 = -4.7 + 9.4 * j / m, -4.7 + 9.4 * (j + 1) / m; xm, ym = (x0 + x1) / 2, (y0 + y1) / 2; gx, gy = (f(x1, ym) - f(x0, ym)) / (x1 - x0), (f(xm, y1) - f(xm, y0)) / (y1 - y0); zm = (f(x0, y0) + f(x1, y0) + f(x0, y1) + f(x1, y1)) / 4; N_ = V((-gx, -gy, 1)).normalized(); X_ = V((1, 0, gx)).normalized(); Y_ = N_.cross(X_); R_ = Matrix((X_, Y_, N_)).transposed().to_4x4(); B.append(mbox(T(xm, ym, zm) @ R_, (0, 0, -.25), ((x1 - x0) / 2 * math.hypot(1, gx) + .04, (y1 - y0) / 2 * math.hypot(1, gy) + .04, .25)))
    s.put(b, 'a', 'fixed', 'wood', B); return s
def rail(b, B, p, q_, zfun=None):
    """Posts with two bars between two points."""
    a, e = V(p), V(q_); L = (e - a).length; n = max(1, round(L / 2)); [b.box(tuple(a.lerp(e, k / n) + V((0, 0, .5))), (.09, .09, 1.06), WOOD, grain=2) for k in range(n + 1)]
    for z in (.52, 1.0): strut(b, tuple(a + V((0, 0, z))), tuple(e + V((0, 0, z))), .06, .11, DARK)
    d = (e - a); yaw = math.degrees(math.atan2(d.y, d.x)); pit = -math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))); m = (a + e) / 2
    for z in (.5, 1.0): B.append(mbox(T(m.x, m.y, m.z + z, rz=yaw) @ T(ry=pit), (0, 0, 0), (L / 2, .04, .07)))
def sa_gel():
    """Four metres of railing on the edge of the walk; stands on the eastern side."""
    s = Set('sa_gel', ground=False); b, B = MB(), []; rail(b, B, (HW - .08, -2, Z), (HW - .08, 2, Z)); s.put(b, 'a', 'fixed', 'wood', B); return s
def sa_gel_k():
    s = Set('sa_gel_k', ground=False); b, B = MB(), []; rail(b, B, (HW - .08, -.65, Z), (HW - .08, .65, Z)); s.put(b, 'a', 'fixed', 'wood', B); return s
def treads(s, id, M, w, rise, run, mat=DECK, sides=(-1, 1), rails=True, under=.3):
    """A flight that climbs along +y from the origin."""
    n = round(rise / .25); b, B = MB(), []; [b.box((0, (k + .5) * run / n, (k + 1) * rise / n - .03), (w, run / n + .04, .06), mat, grain=0, M=M) for k in range(n)]; [strut(b, (sx * (w / 2 + .04), -.05, -.1), (sx * (w / 2 + .04), run, rise - .12), .08, .3, WOOD, M) for sx in (-1, 1)]; L = math.hypot(rise, run); a = math.degrees(math.atan2(rise, run)); K = M @ T(0, run / 2, rise / 2, rx=a); B.append(mbox(K, (0, -.1, -.05), (w / 2, L / 2 + .15, .1)))
    if rails:
        for sx in sides:
            m = max(2, round(run / 2)); [b.box((sx * w / 2, run * k / m, rise * k / m + .5), (.08, .08, 1.0), WOOD, grain=2, M=M) for k in range(m + 1)]; strut(b, (sx * w / 2, 0, 1.0), (sx * w / 2, run, rise + 1.0), .06, .1, DARK, M); B.append(mbox(K, (sx * w / 2, 0, .72), (.04, L / 2, .06)))
    s.put(b, id, 'fixed', 'wood', B)
def sa_stiege():
    """Stair outside a wall, on its eastern side: it climbs toward the north and ends on a landing that reaches the walk. The landing is at y = 0."""
    s = Set('sa_stiege', ground=False); run = 11.6; treads(s, 'tr', T(7.05, -1.35 - run, 0), 2.2, Z, run); b, B = MB(), []; rect(b, B, HW - .02, 8.2, -1.4, 1.4, Z - .16, Z, DECK, 'wesntb'); [b.box((x, y, Z / 2 - .3), (.2, .2, Z), WOOD, grain=2) for x in (5.9, 8.1) for y in (-1.3, 1.3)]; [B.append(box(x, y, Z / 2, .11, .11, Z / 2)) for x in (5.9, 8.1) for y in (-1.3, 1.3)]; strut(b, (8.1, -1.3, .4), (8.1, 1.3, 5), .12, .16, WOOD); strut(b, (5.9, 1.3, 2.8), (8.1, 1.3, 7), .12, .16, WOOD)
    rail(b, B, (HW + .1, 1.35, Z), (8.15, 1.35, Z)); rail(b, B, (8.15, -1.35, Z), (8.15, 1.35, Z)); rail(b, B, (HW + .1, -1.35, Z), (5.9, -1.35, Z)); [b.box((sx, -7.2, 2.1), (.18, .18, 5.0), WOOD, grain=2) for sx in (5.9, 8.2)]; [B.append(box(x, -7.2, 2.1, .1, .1, 2.4)) for x in (5.9, 8.2)]; s.put(b, 'podest', 'fixed', 'wood', B); return s
def sa_ende():
    """The closed end of a wall, boarded, with a door to the passage; the end looks to the south (-y), its face is at y = 0."""
    s = Set('sa_ende', ground=False); b, B = MB(), []
    for x0, x1, z0 in ((-3.9, -.85, 0), (.85, 3.9, 0), (-.85, .85, 2.4)): w0, w1 = (outer(8.6) if abs(x0) > 3 else abs(x0)), (outer(8.6) if abs(x1) > 3 else abs(x1)); p = [(x0, -.12, z0), (x1, -.12, z0), (math.copysign(w1, x1), -.12, 8.84), (math.copysign(w0, x0), -.12, 8.84)]; flat(b, p, 'barnv'); flat(b, [(x, .02, z) for x, y, z in p][::-1], DARK); B.append(box((x0 + x1) / 2, -.05, (z0 + 8.8) / 2, (x1 - x0) / 2, .08, (8.8 - z0) / 2))
    [b.box((sx * .92, -.16, 1.2), (.16, .14, 2.5), WOOD, grain=2) for sx in (-1, 1)]; b.box((0, -.16, 2.46), (2.1, .14, .18), WOOD, grain=0); [strut(b, (sx * 4.0, -.17, 0), (sx * 3.15, -.17, 8.8), .14, .2, WOOD) for sx in (-1, 1)]; b.box((0, -.17, 8.7), (6.5, .12, .24), WOOD, grain=0); s.put(b, 'a', 'fixed', 'wood', B); return s
def sa_stiege_e():
    """Stair straight out of the end of a wall: it goes down toward the south from y = 0."""
    s = Set('sa_stiege_e', ground=False); run = 12.0; treads(s, 'tr', T(0, -run, 0), 2.6, Z, run); b, B = MB(), []; [b.box((sx * 1.35, y, z / 2 - .3), (.2, .2, z), WOOD, grain=2) for sx in (-1, 1) for y, z in ((-4, 5.8), (-8, 2.8), (-.5, 8.6))]; [B.append(box(sx * 1.35, y, z / 2, .11, .11, z / 2 - .2)) for sx in (-1, 1) for y, z in ((-4, 5.8), (-.5, 8.6))]; [strut(b, (-1.15, y, .5), (1.15, y, z - .6), .1, .14, WOOD) for y, z in ((-4, 5.8), (-.5, 8.6))]
    [rail(b, B, (sx * 1.4, -.06, Z), (sx * (HW - .08), -.06, Z)) for sx in (-1, 1)]; s.put(b, 'st', 'fixed', 'wood', B); return s
def sa_rohr(name='sa_rohr', legs=True):
    """Eight metres of the narrow bridge that carried the brine: a trough on one side, room for one man beside it. It runs along y."""
    s = Set(name, ground=False); h = BAY / 2; b, B = MB(), []; rect(b, B, -1.45, 1.45, -h, h, Z - .14, Z, DECK, 'wesntb'); rect(b, B, -1.42, -.8, -h + .3, h - .3, Z, Z + .8, DARK, 'wesnt'); [b.box((sx * 1.1, 0, Z - .3), (.2, BAY, .3), WOOD, grain=1) for sx in (-1, 1)]; rail(b, B, (1.4, -h, Z), (1.4, h, Z)); rail(b, B, (-1.4, -h, Z), (-1.4, h, Z)); s.put(b, 'steg', 'fixed', 'wood', B)
    if legs:
        b, B = MB(), []
        for sx in (-1, 1): strut(b, (sx * 2.5, 0, -.8), (sx * 1.1, 0, Z - .4), .24, .26, WOOD); B.append(mbox(T(sx * 1.78, 0, Z / 2 - .6, ry=-sx * 8.7), (0, 0, 0), (.13, .14, Z / 2)))
        [b.box((0, 0, z), (w, .14, .2), WOOD, grain=0) for z, w in ((3.4, 3.9), (6.2, 3.0))]; strut(b, (-1.9, .1, 3.4), (1.45, .1, 6.2), .1, .16, WOOD); strut(b, (1.9, -.1, 3.4), (-1.45, -.1, 6.2), .1, .16, WOOD); [strut(b, (sx * 1.15, 0, 6.6), (sx * 1.1, sy * 2.6, Z - .4), .12, .16, WOOD) for sx in (-1, 1) for sy in (-1, 1)]; s.put(b, 'bock', 'fixed', 'wood', B)
    return s
def wal(s, id, M, l, z0, z1, H, out, inn, th=.3, up=0, studs=0, kind='brick', bars=True):
    """A wall of a house from (0,0) along +x of M, its outside toward -y, with holes (x0, x1, from, to) that are windows (from > .5 over the floor) or doors; up: gable."""
    b = MB(); cut = sorted({0, l, *[c for h in H for c in h[:2]], *([l / 2] if up else [])}); B = []; t = lambda x: z1 + (up * (1 - abs(x - l / 2) / (l / 2)) if up else 0)
    for x0, x1 in zip(cut, cut[1:]):
        hs = sorted([h for h in H if h[0] <= x0 + 1e-6 and h[1] >= x1 - 1e-6], key=lambda h: h[2]); spans = []; a = z0
        for h in hs: spans.append((a, h[2])); a = h[3]
        spans.append((a, None))
        for a, e in spans:
            e0, e1 = (t(x0), t(x1)) if e is None else (e, e)
            if max(e0, e1) - a < .05: continue
            flat(b, [(x0, 0, a), (x1, 0, a), (x1, 0, e1), (x0, 0, e0)], out, M, 1.4); flat(b, [(x1, th, a), (x0, th, a), (x0, th, e0), (x1, th, e1)], inn, M, 1.4); B.append(mbox(M, ((x0 + x1) / 2, th / 2, (a + min(e0, e1)) / 2), ((x1 - x0) / 2, th / 2, (min(e0, e1) - a) / 2)))
            if e is None and abs(e0 - e1) > .4: B.append(mbox(M, ((x0 + x1) / 2 + (x1 - x0) / 4 * (1 if e1 > e0 else -1), th / 2, (min(e0, e1) + (e0 + e1) / 2) / 2), ((x1 - x0) / 4, th / 2, abs(e0 - e1) / 4)))
    for h in H: x0, x1, a, e = h; flat(b, [(x0, 0, a), (x1, 0, a), (x1, th, a), (x0, th, a)], DECK, M) if a > z0 + .05 else None; flat(b, [(x1, 0, e), (x0, 0, e), (x0, th, e), (x1, th, e)], WOOD, M); flat(b, [(x0, 0, a), (x0, th, a), (x0, th, e), (x0, 0, e)], WOOD, M); flat(b, [(x1, th, a), (x1, 0, a), (x1, 0, e), (x1, th, e)], WOOD, M)
    s.put(b, id, 'fixed', kind, B)
    if studs:
        b = MB(); n = max(2, round(l / studs))
        for k in range(n + 1):
            x = min(l - .1, max(.1, l * k / n))
            if any(h[0] - .1 < x < h[1] + .1 for h in H): continue
            b.box((x, -.03, (z0 + t(x)) / 2), (.2, .08, t(x) - z0), WOOD, M=M, grain=2)
        for z in np.arange(z0 + .12, z1, 1.55):
            xs = sorted([0, l, *[c for h in H if h[2] - .1 < z < h[3] + .1 for c in h[:2]]]); [b.box(((x0 + x1) / 2, -.03, z), (x1 - x0, .08, .18), WOOD, M=M, grain=0) for x0, x1 in zip(xs[::2], xs[1::2]) if x1 - x0 > .1]
        for h in H: x0, x1, a, e = h; [b.box((x, -.04, (a + e) / 2), (.16, .1, e - a + .16), WOOD, M=M, grain=2) for x in (x0 - .05, x1 + .05)]; b.box(((x0 + x1) / 2, -.04, e + .06), (x1 - x0 + .3, .1, .16), WOOD, M=M, grain=0)
        s.put(b, id + 'st', 'fixed', 'wood', [], ghost=True)
    if bars:
        b = MB(); w = [h for h in H if h[2] - z0 > .5]
        for h in w: x, z = (h[0] + h[1]) / 2, (h[2] + h[3]) / 2; b.box((x, th / 2, z), (.07, .06, h[3] - h[2]), 'whitew' if False else 'barn', M=M); b.box((x, th / 2, z + (h[3] - h[2]) * .16), (h[1] - h[0], .06, .06), 'barn', M=M)
        if w: s.put(b, id + 'f', 'window', 'wood', [], ghost=True)
def gable_roof(s, X, Y, z, zr, mat, over=.5, parts=4, holes=(), along='x'):
    """Roof whose ridge runs along x, in pieces that can be shot away."""
    for i, sy in enumerate((-1, 1)):
        for k in range(parts):
            if (i, k) in holes: continue
            x0, x1 = -X - over + k * 2 * (X + over) / parts, -X - over + (k + 1) * 2 * (X + over) / parts; dz = (zr - z) * over / Y; p = [(x0, sy * (Y + over), z - dz), (x1, sy * (Y + over), z - dz), (x1, 0, zr), (x0, 0, zr)]; b = MB(); flat(b, p if sy < 0 else p[::-1], mat); d = [(x, y, q - .12) for x, y, q in p]; flat(b, d[::-1] if sy < 0 else d, DECK); b.box(((x0 + x1) / 2, sy * (Y + over), z - dz - .06), (x1 - x0, .08, .2), DARK); s.put(b, f'd{i}{k}', 'roof', 'wood', [mbox(T((x0 + x1) / 2, sy * (Y + over) / 2, (z - dz + zr) / 2 - .06, rx=-sy * math.degrees(math.atan2(zr - z + dz, Y + over))), (0, 0, 0), ((x1 - x0) / 2, math.hypot(zr - z + dz, Y + over) / 2 + .1, .07))], hp=200)
def truss(s, xs, Y, z, zr):
    b = MB()
    for x in xs: [strut(b, (x, sy * Y, z - .05), (x, 0, zr - .22), .16, .2, WOOD) for sy in (-1, 1)]; strut(b, (x, -Y, z - .1), (x, Y, z - .1), .16, .22, WOOD); strut(b, (x, 0, z), (x, 0, zr - .3), .14, .16, WOOD)
    s.put(b, 'binder', 'fixed', 'wood', [], ghost=True)
def shell(s, L, W, z, zr, S_, N_, W_, E_, out, inn, th=.3, studs=0, kind='brick'):
    """Four walls, ridge along x."""
    X, Y = L / 2, W / 2; wal(s, 's', T(-X, -Y, 0), L, -.3, z, S_, out, inn, th, 0, studs, kind); wal(s, 'n', T(X, Y, 0, rz=180), L, -.3, z, N_, out, inn, th, 0, studs, kind); wal(s, 'w', T(-X, Y, 0, rz=-90), W, -.3, z, W_, out, inn, th, zr - z, studs, kind); wal(s, 'e', T(X, -Y, 0, rz=90), W, -.3, z, E_, out, inn, th, zr - z, studs, kind)
def floor(b, B, x0, x1, y0, y1, z, mat='clinker', t=.3): rect(b, B, x0, x1, y0, y1, z - t, z, mat, 'wesntb')
def sa_siede():
    """The boiling house: 28 by 15 metres, half-timbered. Two iron pans on brick hearths, steam hoods over them, a drying loft along the northern side with a stair at each end, two chimneys behind."""
    s = Set('sa_siede'); s.sky = .5; L, W, z, zr = 28.0, 15.0, 5.6, 9.6; X, Y = L / 2, W / 2; wi = lambda x, w=1.8: (x, x + w, 1.15, 2.7); door = lambda x, w=1.6: (x, x + w, -.3, 2.45)
    shell(s, L, W, z, zr, [wi(1.4), door(4.6, 2.2), wi(8.2), wi(11.4), wi(14.8), wi(18), door(21.4, 2.2), wi(24.8)], [wi(2.0), door(5.4), wi(9.0), wi(17.2), door(21), wi(24.2)], [(2.0, 3.6, 1.15, 2.7), (5.4, 9.2, -.3, 3.7), (6.4, 8.4, 5.2, 6.6)], [(5.8, 9.6, -.3, 3.7), (11.4, 13.0, 1.15, 2.7), (6.4, 8.4, 5.2, 6.6)], 'gefach', 'whitel', .28, 2.3, 'brick')
    b, B = MB(), []; floor(b, B, -X + .1, X - .1, -Y + .1, Y - .1, .02, 'clinker', .4); s.put(b, 'boden', 'fixed', 'brick', B); truss(s, (-9.3, -4.7, 0, 4.7, 9.3), Y, z, zr); gable_roof(s, X, Y, z, zr, 'schiefer', .6, 5, ((0, 3),))
    for i, cx in enumerate((-6.6, 6.0)):
        cy = -1.5; b, B = MB(), []; rect(b, B, cx - 4, cx + 4, cy - 2.3, cy + 2.3, -.2, .82, 'clinker', 'wesnt'); [b.box((cx + dx, cy + sy * 2.32, .3), (.7, .06, .5), 'dark') for dx in (-2.6, 0, 2.6) for sy in (-1, 1)]; s.put(b, f'herd{i}', 'fixed', 'brick', B); b, B = MB(), []
        for x0, x1, y0, y1 in ((cx - 4.1, cx + 4.1, cy - 2.4, cy - 2.32), (cx - 4.1, cx + 4.1, cy + 2.32, cy + 2.4), (cx - 4.1, cx - 4.02, cy - 2.4, cy + 2.4), (cx + 4.02, cx + 4.1, cy - 2.4, cy + 2.4)): rect(b, B, x0, x1, y0, y1, .8, 1.16, 'rust', 'wesnt')
        flat(b, [(cx - 4, cy - 2.3, .95), (cx + 4, cy - 2.3, .95), (cx + 4, cy + 2.3, .95), (cx - 4, cy + 2.3, .95)], 'whitel'); s.put(b, f'pfanne{i}', 'fixed', 'steel', B + [box(cx, cy, .88, 4, 2.3, .08)]); b, B = MB(), []
        lo, hi = [(cx - 3.9, cy - 2.2), (cx + 3.9, cy - 2.2), (cx + 3.9, cy + 2.2), (cx - 3.9, cy + 2.2)], [(cx - .8, cy - .4 + 1.0), (cx + .8, cy - .4 + 1.0), (cx + .8, cy + .8 + 1.0), (cx - .8, cy + .8 + 1.0)]
        for k in range(4): j = (k + 1) % 4; p = [(*lo[k], 3.3), (*lo[j], 3.3), (*hi[j], 6.6), (*hi[k], 6.6)]; flat(b, p, DARK); flat(b, p[::-1], DARK)
        [b.box((cx + sx * 3.9, cy + sy * 2.2, 1.65), (.16, .16, 3.3), WOOD, grain=2) for sx in (-1, 1) for sy in (-1, 1)]; s.put(b, f'haube{i}', 'fixed', 'wood', [box(cx, cy, 3.9, 3.4, 1.8, .5)] + [box(cx + sx * 3.9, cy + sy * 2.2, 1.65, .09, .09, 1.65) for sx in (-1, 1) for sy in (-1, 1)])
    g0, zg, GX = 4.1, 3.2, 8.4; b, B = MB(), []; floor(b, B, -GX, GX, g0, Y - .28, zg, DECK, .14); [(b.box((x, g0 + .1, zg / 2), (.18, .18, zg), WOOD, grain=2), B.append(box(x, g0 + .1, zg / 2, .1, .1, zg / 2))) for x in np.linspace(-8.2, 8.2, 5)]; rail(b, B, (-GX, g0 + .08, zg), (GX, g0 + .08, zg)); s.put(b, 'boden2', 'fixed', 'wood', B); [treads(s, f'tr{i}', T(sx * (GX + 4.2), 6.1, 0, rz=90 * sx), 1.5, zg, 4.2, rails=False) for i, sx in enumerate((-1, 1))]
    for i, cx in enumerate((-6.6, 6.0)): b = MB(); n = 8; [flat(b, [(cx + r0 * math.cos(a0), Y + 1.9 + r0 * math.sin(a0), z0), (cx + r0 * math.cos(a1), Y + 1.9 + r0 * math.sin(a1), z0), (cx + r1 * math.cos(a1), Y + 1.9 + r1 * math.sin(a1), z1), (cx + r1 * math.cos(a0), Y + 1.9 + r1 * math.sin(a0), z1)], 'clinker', None, 2.2) for k in range(n) for a0, a1 in ((2 * math.pi * k / n, 2 * math.pi * (k + 1) / n),) for z0, z1, r0, r1 in ((-.5, 2.2, 1.3, 1.3), (2.2, 21 if i else 15.5, 1.08, .7))]; b.box((cx, Y + .9, 1.0), (1.2, 1.8, 1.6), 'clinker'); s.put(b, f'schlot{i}', 'fixed', 'brick', [box(cx, Y + 1.9, 10 if i else 7.5, .95, .95, 10.5 if i else 8), box(cx, Y + .9, 1.0, .6, .9, .8)])
    return s
def tower(name, X, Y, wind):
    """A house at the end of a wall: ground floor with doors on every side, a stair in two flights, and a room nine metres up with a door to the walk (north)."""
    s = Set(name); s.sky = .55; th = .3; top = Z + (3.6 if wind else 3.2); base = 3.6; lo, up = ('bruchstone', 'barnv') if wind else ('bruchstone', 'gefach'); st = 0 if wind else 2.2; dW = (Y + 1.3, Y + 3.0) if wind else (Y + 1.4, Y + 3.6); q = lambda x, z0, w=1.1, h=1.25: (x - w / 2, x + w / 2, z0, z0 + h)
    sides = {'s': (T(-X, -Y, 0), 2 * X, [(X - .9, X + .9, -.3, 2.5)], [q(X - 1.8, 10.1), q(X + 1.0, 10.1), q(X - 1.8, 5.6)]), 'n': (T(X, Y, 0, rz=180), 2 * X, [(X - .85, X + .85, -.3, 2.4)], [(X - 1.2, X + 1.2, Z, Z + 2.2)]), 'w': (T(-X, Y, 0, rz=-90), 2 * Y, [(dW[0], dW[1], -.3, 2.5)], [q(Y - 1.6, 10.1), q(Y + 1.6, 10.1)]), 'e': (T(X, -Y, 0, rz=90), 2 * Y, [(Y - .1, Y + 1.7, -.3, 2.5)], [q(Y - 1.4, 10.1)])}
    for k, (M, l, H0, H1) in sides.items(): wal(s, k, M, l, -.4, base, H0, lo, 'whitel', th + .1, 0, 0, 'stone'); wal(s, k + 'o', M, l, base, top, H1, up, 'planks', th, 0, st, 'wood')
    x1, y1 = X - th - .12, Y - th - .12; w = 1.95; run = 2 * y1 - 2.9; b, B = MB(), []; floor(b, B, -x1 - .1, x1 + .1, -y1 - .1, y1 + .1, .02, 'clinker', .4); s.put(b, 'boden', 'fixed', 'brick', B)
    ra = run; treads(s, 'tr0', T(-x1 + w / 2, y1 - 1.3, 0, rz=180), w, 4.5, ra, sides=(-1,), rails=True); treads(s, 'tr1', T(x1 - w / 2, -y1 + 1.5, 4.5), w, 4.5, ra, sides=(-1,), rails=True)
    b, B = MB(), []; floor(b, B, -x1 - .1, x1 + .1, -y1 - .1, -y1 + 1.62, 4.5, DECK, .14); rail(b, B, (-x1 + w, -y1 + 1.56, 4.5), (x1 - w, -y1 + 1.56, 4.5)); s.put(b, 'podest', 'fixed', 'wood', B); b, B = MB(), []; ye = -y1 + 1.5 + ra; floor(b, B, -x1 - .1, x1 - w - .1, -y1 - .1, y1 + .1, Z, DECK, .16); floor(b, B, x1 - w - .1, x1 + .1, ye, y1 + .1, Z, DECK, .16); rail(b, B, (x1 - w - .14, -y1, Z), (x1 - w - .14, ye, Z)); s.put(b, 'stube', 'fixed', 'wood', B)
    if wind:
        b, B = MB(), []; r = lambda k: [(X + .35) * (1 - k), (Y + .35) * (1 - k)]; a, e = r(0), r(.42); lo_, hi_ = top - .1, top + 2.8
        for k in range(4): c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; i, j = c[k], c[(k + 1) % 4]; p = [(i[0] * a[0], i[1] * a[1], lo_), (j[0] * a[0], j[1] * a[1], lo_), (j[0] * e[0], j[1] * e[1], hi_), (i[0] * e[0], i[1] * e[1], hi_)]; flat(b, p, 'shingle'); flat(b, p[::-1], DECK)
        rect(b, B, -e[0], e[0], -e[1], e[1], hi_, hi_ + .2, 'shingle', 'wesnt'); B.append(box(0, 0, (lo_ + hi_) / 2, e[0] + .4, e[1] + .4, (hi_ - lo_) / 2)); s.put(b, 'haube', 'fixed', 'wood', B); b, B = MB(), []; hz = top + 4.0; b.tube([(0, 1.6, hz), (0, -Y - .9, hz - .3)], .22, WOOD, 8); b.box((0, 0, top + 3.4), (1.6, 3.0, 1.2), 'barn'); [b.box((sx * 1.05, 0, top + 4.5), (.1, 3.4, 2.4), 'shingle', (0, -sx * 40, 0)) for sx in (-1, 1)]; hub = V((0, -Y - .8, hz - .3))
        for k in range(4):
            K = T(*hub) @ T(ry=22 + 90 * k); L = 7.0 if k != 1 else 3.2; b.box((0, 0, L / 2), (.16, .12, L), WOOD, M=K, grain=2)
            for m in range(int((L - 1.2) / .62)): b.box((.55, -.05, 1.4 + m * .62), (1.3, .05, .07), DARK, M=K, grain=0)
            [b.box((x, -.05, (L + 1.3) / 2), (.05, .05, L - 1.3), DARK, M=K, grain=2) for x in (.62, 1.18)]
            if k in (0, 2): flat(b, [(.1, .0, 2.2), (1.2, .0, 2.2), (1.2, .0, L - 1.6), (.1, .0, L - .8)], 'canvas', K); flat(b, [(.1, .0, 2.2), (1.2, .0, 2.2), (1.2, .0, L - 1.6), (.1, .0, L - .8)][::-1], 'canvas', K)
        s.put(b, 'fluegel', 'fixed', 'wood', [], ghost=True); b, B = MB(), []; b.tube([(0, 0, 0), (0, 0, Z - .2)], .16, 'rust', 8); b.lathe([(0, .12), (1.1, .12), (1.1, -.12), (0, -.12)], WOOD, 14, M=T(0, 0, 3.0)); rect(b, B, -.75, .75, -.75, .75, -.2, 1.0, 'clinker', 'wesnt'); s.put(b, 'pumpe', 'fixed', 'wood', B + [box(0, 0, 4.5, .16, .16, 4.4)])
    else:
        with s.at(T(0, 0, 0)): gable_roof(s, X, Y, top, top + 3.4, 'schiefer', .5, 2)
        b = MB(); [flat(b, [(sx * X, -sx * Y, top), (sx * X, sx * Y, top), (sx * X, 0, top + 3.4)][::1] + [(sx * X, 0, top + 3.4)], 'barnv') if False else b.add([(sx * X, -sx * Y, top), (sx * X, sx * Y, top), (sx * X, 0, top + 3.4)], [(0, 1, 2), (2, 1, 0)], [[(0, 0), (2 * Y, 0), (Y, 3.4)], [(Y, 3.4), (2 * Y, 0), (0, 0)]], 'barnv') for sx in (-1, 1)]; s.put(b, 'giebel', 'fixed', 'wood', [box(sx * X, 0, top + 1.0, .1, Y * .6, 1.0) for sx in (-1, 1)])
        b, B = MB(), []; r = 2.5; C_ = T(X + 1.0, -1.6, 1.0, rz=90) # the water wheel on the eastern side
        for sy in (-.5, .5): [b.box((0, sy, 0), (.12, .08, 2 * r), WOOD, (0, a, 0), M=C_ ) for a in (0, 45, 90, 135)]; [strut(b, (r * math.cos(k * math.pi / 8), sy, r * math.sin(k * math.pi / 8)), (r * math.cos((k + 1) * math.pi / 8), sy, r * math.sin((k + 1) * math.pi / 8)), .08, .3, DARK, C_) for k in range(16)]
        [b.box((r * .95 * math.cos(k * math.pi / 8), 0, r * .95 * math.sin(k * math.pi / 8)), (.5, .95, .06), DARK, (0, -k * 22.5, 0), M=C_) for k in range(16)]; s.put(b, 'rad', 'fixed', 'wood', [mbox(C_, (0, 0, 0), (r * .8, .55, r * .8))]); b, B = MB(), []; b.lathe([(0, .14), (1.35, .14), (1.35, -.14), (0, -.14)], 'rust', 16, M=T(.4, -.4, 1.45, ry=90)); rect(b, B, -.9, 1.7, -1.0, .2, -.2, .9, 'clinker', 'wesnt'); [b.box((x, -.4, 1.6), (.3, .5, 1.6), 'iron') for x in (-.6, 1.3)]; s.put(b, 'pumpe', 'fixed', 'steel', B + [box(.4, -.4, 1.6, 1.0, .5, .9)])
    return s
def sa_windturm(): return tower('sa_windturm', 4.4, 4.9, True)
def sa_pumphaus(): return tower('sa_pumphaus', 4.8, 5.2, False)
def sa_magazin():
    """The salt store: 26 by 13 metres, stone below, timber above; heaps of salt, an upper floor with two stairs, a loading ramp to the upper gate at one end."""
    s = Set('sa_magazin'); s.sky = .5; L, W, z, zr, F = 26.0, 13.0, 6.6, 10.2, 3.5; X, Y = L / 2, W / 2; lw = lambda x: (x, x + 1.2, 1.3, 2.3); uw = lambda x: (x, x + 1.2, F + 1.0, F + 2.2)
    shell(s, L, W, z, zr, [lw(1.6), uw(1.6), (4.6, 7.4, -.3, 2.9), uw(5.4), lw(9.4), uw(9.4), (11.8, 14.2, F, F + 2.4), lw(15.4), uw(15.4), (18.4, 21.2, -.3, 2.9), uw(19.2), lw(23.2), uw(23.2)], [lw(2), uw(2), (6.0, 7.8, -.3, 2.5), uw(7), lw(10.4), uw(11.4), lw(14.4), uw(15.6), (18.2, 20.0, -.3, 2.5), uw(19), lw(23), uw(23)], [(5.1, 7.9, -.3, 2.9), (5.4, 7.6, F, F + 2.4)], [(5.1, 7.9, -.3, 2.9), (2.6, 3.8, F + 1, F + 2.2), (9.2, 10.4, F + 1, F + 2.2)], 'bruchstone', 'whitel', .4, 0, 'stone')
    b, B = MB(), []; floor(b, B, -X + .1, X - .1, -Y + .1, Y - .1, .02, 'clinker', .4); s.put(b, 'boden', 'fixed', 'brick', B); b, B = MB(), []; h0, h1 = -5.6, 5.6 # two holes for the stairs along the northern side
    floor(b, B, -X + .4, X - .4, -Y + .4, Y - 2.2, F, DECK, .16); floor(b, B, h0, h1, Y - 2.2, Y - .4, F, DECK, .16); floor(b, B, -X + .4, -X + 1.6, Y - 2.2, Y - .4, F, DECK, .16); floor(b, B, X - 1.6, X - .4, Y - 2.2, Y - .4, F, DECK, .16); [(b.box((x, 0, F / 2), (.28, .28, F), WOOD, grain=2), b.box((x, 0, F + 1.6), (.24, .24, 3.2), WOOD, grain=2), B.append(box(x, 0, F + .8 - .8, .15, .15, F + .9))) for x in (-8.6, -4.3, 0, 4.3, 8.6)]; b.box((0, 0, F - .28), (L - .8, .26, .26), WOOD, grain=0); [rail(b, B, (sx * 5.7, Y - 2.24, F), (sx * (X - 1.6), Y - 2.24, F)) for sx in (-1, 1)]; s.put(b, 'boden2', 'fixed', 'wood', B)
    [treads(s, f'tr{i}', T(sx * (h1 + 4.6), Y - 1.3, 0, rz=90 * sx), 1.6, F, 4.6, rails=False) for i, sx in enumerate((-1, 1))]; truss(s, (-8.6, 0, 8.6), Y, z, zr); gable_roof(s, X, Y, z, zr, 'pan' if False else 'schiefer', .6, 4, ((1, 1),))
    b, B = MB(), []; q = random.Random(3)
    for x, y, r, h in ((-9.2, -4.6, 2.0, 1.5), (0.6, -4.4, 2.4, 1.7), (9.6, -4.6, 1.9, 1.4), (2.6, 2.4, 1.7, 1.2)): n = 12; P = [(x + r * math.cos(6.283 * k / n) * q.uniform(.9, 1.08), y + r * math.sin(6.283 * k / n) * q.uniform(.9, 1.08), 0) for k in range(n)]; K = [(x + (p[0] - x) * .45, y + (p[1] - y) * .45, h * .8 * q.uniform(.92, 1.08)) for p in P]; b.add(P + K + [(x, y, h)], [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [(n + k, n + (k + 1) % n, 2 * n) for k in range(n)], [[(P[k][0], 0), (P[(k + 1) % n][0], 0), (P[(k + 1) % n][0], 1), (P[k][0], 1)] for k in range(n)] + [[(0, 0), (.5, 0), (.25, .5)]] * n, 'whitel', True); B += [box(x, y, h * .22, r * .7, r * .7, h * .22), box(x, y, h * .5, r * .48, r * .48, h * .42)]
    s.put(b, 'salz', 'fixed', 'dirt', B); b, B = MB(), []; R0, run = -X - .05, 8.6; rect(b, None, R0 - 1.6, R0, -1.5, 1.5, -.4, F, 'bruchstone', 'wsnt'); B.append(box(R0 - .8, 0, F / 2 - .2, .8, 1.5, F / 2 + .2)); p = [(R0 - 1.6 - run, -1.5, -.05), (R0 - 1.6, -1.5, F), (R0 - 1.6, 1.5, F), (R0 - 1.6 - run, 1.5, -.05)]; flat(b, p, 'clinker'); [b.add([(R0 - 1.6 - run, sy * 1.5, -.4), (R0 - 1.6, sy * 1.5, -.4), (R0 - 1.6, sy * 1.5, F)], [(0, 1, 2) if sy < 0 else (2, 1, 0)], [[(0, 0), (run, 0), (run, F)] if sy < 0 else [(run, F), (run, 0), (0, 0)]], 'bruchstone') for sy in (-1, 1)]; A = math.atan2(F, run); B.append(mbox(T(R0 - 1.6 - run / 2, 0, F / 2, ry=-math.degrees(A)), (0, 0, -.5), (math.hypot(run, F) / 2 + .1, 1.5, .5))); s.put(b, 'rampe', 'fixed', 'stone', B)
    b = MB(); b.box((0.0, -Y - .7, z + .2), (.18, 1.8, .22), WOOD, grain=1); b.lathe([(0, .06), (.28, .06), (.28, -.06), (0, -.06)], 'iron', 10, M=T(0, -Y - 1.4, z - .02, ry=90)); b.tube([(0, -Y - 1.66, z), (0, -Y - 1.66, 3.2)], .025, 'rope' if False else 'iron', 5); s.put(b, 'kran', 'fixed', 'wood', [], ghost=True); return s
def sa_halle():
    """The colonnade where guests drank the water: 32 by 9 metres, open to the south, columns, a counter with the spring in the middle."""
    s = Set('sa_halle'); s.sky = .7; L, W, z, zr = 32.0, 9.0, 4.6, 6.6; X, Y = L / 2, W / 2; b, B = MB(), []; rect(b, B, -X, X, -Y, Y, -.6, .3, 'granite', 'wesnt'); s.put(b, 'boden', 'fixed', 'stone', B); w = lambda x: (x, x + 1.8, 1.4, 3.4); d = lambda x: (x, x + 1.9, .3, 2.9)
    wal(s, 'n', T(X, Y, 0, rz=180), L, .3, z, [w(1.6), d(5.4), w(9.2), w(12.4), d(15.05), w(17.8), w(21), d(24.7), w(28.6)], 'palow', 'whitel', .3, 0, 0); wal(s, 'w', T(-X, Y, 0, rz=-90), W, .3, z, [(3.6, 5.6, .3, 2.9)], 'palow', 'whitel', .3, zr - z); wal(s, 'e', T(X, -Y, 0, rz=90), W, .3, z, [(3.6, 5.6, .3, 2.9)], 'palow', 'whitel', .3, zr - z)
    b, B = MB(), []; xs = np.linspace(-X + .5, X - .5, 11)
    for x in xs: b.tube([(x, -Y + .45, .3), (x, -Y + .45, z - .2)], .2, 'whitel', 10, caps=False); b.box((x, -Y + .45, .42), (.6, .6, .24), 'granite', ch=.03); b.box((x, -Y + .45, z - .25), (.6, .6, .2), 'whitel'); B.append(box(x, -Y + .45, z / 2, .2, .2, z / 2))
    b.box((0, -Y + .45, z - .02), (L, .5, .34), 'whitel'); s.put(b, 'saeulen', 'fixed', 'stone', B + [box(0, -Y + .45, z - .02, X, .25, .17)]); gable_roof(s, X, Y, z + .1, zr + .1, 'tingreen', .6, 5, ((0, 1),)); b, B = MB(), []
    for x0, x1 in ((-3.4, -.9), (.9, 3.4)): rect(b, B, x0, x1, .6, 1.4, .3, 1.35, 'granite', 'wesnt')
    b.lathe([(0, 1.9), (.16, 1.86), (.2, 1.4), (.9, 1.3), (.95, 1.1), (.35, .9), (.3, .3)][::-1], 'granite', 12, M=T(0, 1.0, 0)); B.append(box(0, 1.0, .85, .8, .8, .55)); [b.box((x, 3.6, .72), (2.2, .5, .09), 'barn', grain=0) for x in (-12.6, -5.2, 5.2, 12.6)]; [b.box((x + sx * .9, 3.6, .5), (.1, .45, .4), 'iron') for x in (-12.6, -5.2, 5.2, 12.6) for sx in (-1, 1)]; B += [box(x, 3.6, .53, 1.1, .26, .23) for x in (-12.6, -5.2, 5.2, 12.6)]; s.put(b, 'brunnen', 'fixed', 'stone', B); return s
def sa_pavillon():
    """The music pavilion: eight columns on a round platform, a curved wall behind the band, steps on three sides."""
    s = Set('sa_pavillon'); s.sky = .7; R, z0, z1, n = 5.2, .9, 4.6, 8; a = lambda k: math.pi / 8 + k * math.pi / 4; P = [(R * math.cos(a(k)), R * math.sin(a(k))) for k in range(n)]; b, B = MB(), []; b.add([(x, y, z0) for x, y in P], [tuple(range(n))], [P], DECK)
    for k in range(n): p, q = P[k], P[(k + 1) % n]; flat(b, [(*p, -.5), (*q, -.5), (*q, z0), (*p, z0)], 'palow')
    B += [box(0, 0, z0 / 2 - .2, R * math.cos(math.pi / 8), R * math.sin(math.pi / 8), z0 / 2 + .2), box(0, 0, z0 / 2 - .2, R * math.sin(math.pi / 8), R * math.cos(math.pi / 8), z0 / 2 + .2), mbox(T(rz=45), (0, 0, z0 / 2 - .2), (R * math.cos(math.pi / 8), R * math.sin(math.pi / 8), z0 / 2 + .2)), mbox(T(rz=-45), (0, 0, z0 / 2 - .2), (R * math.cos(math.pi / 8), R * math.sin(math.pi / 8), z0 / 2 + .2))]; s.put(b, 'podium', 'fixed', 'wood', B)
    b, B = MB(), []; ap = R * math.cos(math.pi / 8)
    for rz in (-90, 0, 180): 
        for j in range(3): h = z0 - .3 * (j); M = T(rz=rz); rect(b, B, ap + .34 * j, ap + .34 * (j + 1), -1.5, 1.5, -.4, h - .0 if j else z0 - .001, 'granite', 'esnt', M)
    s.put(b, 'stufen', 'fixed', 'stone', B); b, B = MB(), []
    for x, y in P: x, y = x * .93, y * .93; b.tube([(x, y, z0), (x, y, z1)], .13, 'whitel', 8, caps=False); B.append(box(x, y, (z0 + z1) / 2, .13, .13, (z1 - z0) / 2))
    s.put(b, 'saeulen', 'fixed', 'wood', B); b, B = MB(), []; N_ = 6; r = 4.4
    for k in range(N_): t0, t1 = [math.radians(35 + 110 * j / N_) for j in (k, k + 1)]; p, q = (r * math.cos(t0), r * math.sin(t0)), (r * math.cos(t1), r * math.sin(t1)); f = [(*q, z0), (*p, z0), (*p, z1 - .5), (*q, z1 - .5)]; flat(b, f, 'cream'); flat(b, f[::-1], 'cream'); m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); B.append(mbox(T(*m, 0, rz=math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))), (0, 0, (z0 + z1 - .5) / 2), (math.dist(p, q) / 2, .06, (z1 - .5 - z0) / 2)))
    s.put(b, 'muschel', 'fixed', 'wood', B); b = MB()
    for k in range(n): p, q = [(x * 1.12, y * 1.12, z1) for x, y in (P[k], P[(k + 1) % n])]; b.add([p, q, (0, 0, z1 + 2.3)], [(0, 1, 2)], [[(0, 0), (4, 0), (2, 5)]], 'tingreen'); b.add([(p[0], p[1], z1 - .02), (q[0], q[1], z1 - .02), (0, 0, z1 + .5)], [(2, 1, 0)], [[(2, 5), (4, 0), (0, 0)]], DECK); m = [(p[i] + q[i]) / 2 for i in range(3)]; b.box((m[0] * .985, m[1] * .985, z1 - .12), (.1, math.dist(p, q), .34), 'whitel', (0, 0, math.degrees(math.atan2(m[1], m[0]))), grain=1)
    b.lathe([(0, 1.0), (.09, .7), (.22, .45), (.1, .2), (.1, -.1)][::-1], 'granite', 8, M=T(0, 0, z1 + 2.3)); s.put(b, 'dach', 'fixed', 'tin', [box(0, 0, z1 + .5, 4.0, 4.0, .4), box(0, 0, z1 + 1.4, 1.8, 1.8, .5)]); return s
def stack(name, X, Y, H, seed, n):
    """Bundles of blackthorn piled up."""
    s = Set(name); q = random.Random(seed); b = MB(); rows = max(1, round(H / .62)); f = lambda x, y: H - .5 * max(0, abs(x) / X - .75) * 4 * .35 * H / 3 + .08 * nz(x * 2 + seed, y * 2)
    for sx, sy, M in ((0, -1, T()), (0, 1, T(rz=180)), (1, 0, T(rz=90)), (-1, 0, T(rz=-90))):
        a, e = (X, Y) if not sx else (Y, X); m = max(2, round(2 * a / .8)); r = rows * 2; V_ = [(-a + 2 * a * i / m, -e + .22 * j / r * H / 3 - .09 * abs(math.sin(math.pi * j / 2)) + .07 * nz(i + seed, j + sx * 3 + sy), H * j / r * (1 if j < r else .99)) for j in range(r + 1) for i in range(m + 1)]; F = [(j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i) for j in range(r) for i in range(m)]; b.add(V_, F, [[(V_[k][0], V_[k][2]) for k in p] for p in F], THORN, True, M)
    i = .22 * H / 3; grid(b, -X + i, X - i, -Y + i, Y - i, lambda x, y: H * .985 + .09 * nz(x * 2 + seed, y * 2), THORN, max(2, round(X * 2.2)), max(2, round(Y * 2.2)))
    for _ in range(n): x, y = q.uniform(-X, X), q.choice((-1, 1)) * Y; x, y = (x, y) if q.random() < X / (X + Y) else (q.choice((-1, 1)) * X, q.uniform(-Y, Y)); z = q.uniform(.2, H); o = V((x / X, y / Y, 0)); o = V((round(o.x), 0, 0)) if abs(o.x) > .999 else V((0, round(o.y), 0)); e = V((x, y, z)) + o * q.uniform(.15, .45) + V((q.uniform(-.3, .3), q.uniform(-.3, .3), q.uniform(-.2, .3))); c = V((x, y, z)) - o * .15; b.add([tuple(c), tuple(c + V((0, 0, .04))), tuple(e)], [(0, 1, 2), (2, 1, 0)], [[(0, 0), (.05, 0), (.02, .3)]] * 2, THORN)
    s.put(b, 'a', 'fixed', 'wood', [box(0, 0, H / 2, X - .06, Y - .06, H / 2)]); return s
def sa_stapel(): return stack('sa_stapel', 3.2, 1.9, 2.9, 2, 70)
def sa_stapel_b(): return stack('sa_stapel_b', 2.3, 1.7, 2.2, 5, 50)
def sa_stapel_n(): return stack('sa_stapel_n', 2.0, .8, 1.05, 7, 34)
def sa_buendel(): return stack('sa_buendel', .66, 1.0, 1.95, 11, 10)
def sa_hecke():
    """Four metres of clipped box hedge, waist-high."""
    s = Set('sa_hecke'); b = MB(); X, Y, H = 2.0, .42, 1.05
    for M, a, e in ((T(), X, Y), (T(rz=180), X, Y), (T(rz=90), Y, X), (T(rz=-90), Y, X)): m = max(2, round(2 * a / .5)); V_ = [(-a + 2 * a * i / m, -e + .05 * nz(i * 1.7, j * 2.1) + (.05 if j == 3 else 0), -.1 + (H + .1) * j / 3) for j in range(4) for i in range(m + 1)]; F = [(j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i) for j in range(3) for i in range(m)]; b.add(V_, F, [[(V_[k][0], V_[k][2]) for k in p] for p in F], 'buchs', True, M)
    grid(b, -X + .05, X - .05, -Y + .05, Y - .05, lambda x, y: H + .03 * nz(x * 4, y * 4), 'buchs', 8, 2); s.put(b, 'a', 'fixed', 'wood', [box(0, 0, H / 2, X, Y, H / 2)]); return s
def sa_bottich():
    """A brine tank: staves with iron hoops on a ring of stone, a lid of boards, a tap."""
    s = Set('sa_bottich'); b = MB(); R, H, n = 2.5, 2.5, 18
    for k in range(n): a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; p = lambda a, r, z: (r * math.cos(a), r * math.sin(a), z); flat(b, [p(a0, R + .12, -.4), p(a1, R + .12, -.4), p(a1, R + .12, .35), p(a0, R + .12, .35)], 'bruchstone', None, 2); flat(b, [p(a0, R, .35), p(a1, R, .35), p(a1, R * .94, H), p(a0, R * .94, H)], 'barnv', None, 2.6); b.add([p(a0, R + .12, .35), p(a1, R + .12, .35), p(a1, R, .35), p(a0, R, .35)], [(0, 1, 2, 3)], [[(0, 0), (.8, 0), (.8, .1), (0, .1)]], 'bruchstone'); b.add([p(a0, R * .94, H), p(a1, R * .94, H), (0, 0, H + .12)], [(0, 1, 2)], [[p(a0, R, 0)[:2], p(a1, R, 0)[:2], (0, 0)]], DECK); [flat(b, [p(a0, r, z), p(a1, r, z), p(a1, r, z + .1), p(a0, r, z + .1)], 'rust', None, 2) for r, z in ((R * 1.0 - .02, .8), (R * .975 - .0, 1.5), (R * .955, 2.15))]
    b.box((0, 0, H + .16), (.5, 4.5, .1), DARK, grain=1); b.tube([(0, -R + .1, .7), (0, -R - .35, .66)], .07, 'rust', 6); s.put(b, 'a', 'fixed', 'wood', [mbox(T(rz=a), (0, 0, H / 2), (R * .97, R * .4, H / 2)) for a in (0, 45, 90, 135)]); return s
def sa_brunnen():
    """The fountain of the round garden, dry since the war: a wide basin with a thick rim, a column with two bowls."""
    s = Set('sa_brunnen'); b = MB(); b.lathe([(3.3, -.4), (3.3, .72), (2.85, .8), (2.8, .15), (0, .12)][::-1], 'granite', 20); b.lathe([(.7, .1), (.55, .5), (.32, .8), (.3, 1.7), (1.35, 2.1), (1.4, 2.22), (.25, 2.1), (.2, 2.9), (.62, 3.15), (.66, 3.24), (.12, 3.2), (.1, 3.7), (0, 3.85)][::-1], 'granite', 12)
    s.put(b, 'a', 'fixed', 'stone', [mbox(T(rz=a), (0, 0, .18), (3.3 * .97, 3.3 * .42, .58)) for a in (0, 45, 90, 135)] + [box(0, 0, 1.9, .45, .45, 1.9)]); return s
ALL = [sa_brunnen, sa_bottich, sa_wand, sa_wand_b, sa_tor, sa_bruch, sa_haufen, sa_gel, sa_gel_k, sa_stiege, sa_ende, sa_stiege_e, sa_rohr, sa_siede, sa_windturm, sa_pumphaus, sa_magazin, sa_halle, sa_pavillon, sa_stapel, sa_stapel_b, sa_stapel_n, sa_buendel, sa_hecke]
def whole(f):
    """Parts nobody can bump into still need a place in the list of solid parts."""
    def g():
        s = f()
        for p in s.pieces.values():
            if not p['boxes']: p['boxes'] = [box(0, 0, 1.0, .1, .1, .1)]; p['ghost'] = True
        return s
    g.__name__ = f.__name__; return g
if __name__ == '__main__': main('saline45', [whole(f) for f in ALL])
