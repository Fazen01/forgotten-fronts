"""The Red Gorge: a stone windmill one can climb, and the kiln with its tall chimney where the ochre was burnt (packs of their own).
Run: FF_SUMMER=1 tools/blender/build.sh provence.py pr_mylly pr_uuni"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eifel import *
import cangku as ck
from teras import strut, along
from kitcity import rail, bulb
N = 12
def ring(r, k): return T(0, 0, 0, rz=k * 360 / N) @ T(-r * math.tan(math.pi / N), -r)
def tower(b, B, ro, ri, z0, z1, holes, out='fieldstone', inn='whitel'):
    """Round wall out of twelve flat pieces. holes: {piece: [(middle, width, z0, z1)]}."""
    L, l = 2 * ro * math.tan(math.pi / N), 2 * ri * math.tan(math.pi / N); th = ro - ri; e = (L - l) / 2
    for k in range(N):
        M = ring(ro, k); hs = [(L / 2 + m - w / 2, L / 2 + m + w / 2, c, d) for m, w, c, d in holes.get(k, [])]; ck.wallh(b, [], M, L, z0, z1, hs, out, None, th, 1.6, 'whitel'); M2 = M @ T(0, 0); ck.wallh(b, [], M2, L, z0, z1, hs, None, inn, th, 1.6, 'whitel'); ck.wallh(MB(), B, M @ T(e * .5, 0), L - e, z0, z1, [(a - e * .5, f - e * .5, c, d) for a, f, c, d in hs], out, inn, th)
def pr_mylly():
    """Windmill: a room with two doors below, a stair along the wall, a room with a window to each side above; the sails stand still since the war came, one of them is broken."""
    s = Set('pr_mylly'); s.sky = .75; F, U, Z, RO, RI = .22, 3.2, 5.9, 4.8, 4.0; b = MB(); B = []
    door, win = lambda z: (0, 1.2, z, z + 2.15), lambda z, w=.95: (0, w, z + .85, z + 1.95)
    tower(b, B, RO, RI, -1.0, U - .1, {0: [door(F)], 5: [door(F)], 2: [win(F, .7)], 7: [win(F, .7)]}); tower(b, B, RO - .12, RI, U - .1, Z, {k: [win(U)] for k in (0, 2, 4, 6, 8, 10)}); s.put(b, 'w', 'fixed', 'stone', B)
    # floors: strips of planks, below of brick
    def disc(id, z, mat, under, hole=None, th=.16):
        b = MB(); B = []; n = 12; R = RI + .25; Y = sorted([-R + 2 * R * i / n for i in range(n + 1)] + (list(hole[2:]) if hole else []))
        for y0, y1 in zip(Y, Y[1:]):
            if y1 - y0 < .02: continue
            x = math.sqrt(max(.3, R * R - (abs(y0 + y1) / 2) ** 2)); runs = [(-x, x)]
            if hole and y0 < hole[3] - .01 and y1 > hole[2] + .01: runs = [(-x, hole[0]), (hole[1], x)]
            for a, e in runs:
                if e - a > .05: b.box(((a + e) / 2, (y0 + y1) / 2, z - th / 2), (e - a, y1 - y0, th), mat, grain=0); B.append(box((a + e) / 2, (y0 + y1) / 2, z - th / 2, (e - a) / 2, (y1 - y0) / 2, th / 2))
        s.put(b, id, 'fixed', 'wood' if under else 'stone', B)
    disc('fl', F, 'quarry', 0, None, .5); hole = (-3.4, -2.0, -1.45, 1.72); disc('f1', U, 'oldcut', 1, hole)
    n, run = 13, .30; stairs(s, 's1', T(-2.64, hole[3] - n * run - .02, F), 1.16, U - F, n, run, 1, 'oldcut', 'fixed'); rail(s, 'g1', [(-2.0, hole[3]), (-2.0, hole[2] - .02), (-3.3, hole[2] - .02)], U, .95, 'oldcut', 60, .5)
    # the cap
    b = MB(); b.lathe([(RO + .35, Z - .12), (RO + .3, Z + .06), (RO * .52, Z + 2.0), (.0, Z + 3.5)], 'tiles', 24); b.lathe([(0, Z + 3.35), (RO * .52, Z + 1.86), (RO + .3, Z - .06)], 'planks', 24); b.lathe([(RO - .05, Z - .02), (RO + .35, Z - .12)], 'planks', 24); b.lathe([(.1, Z + 3.45), (.16, Z + 3.6), (.05, Z + 3.8), (0, Z + 4.1)], 'iron', 8)
    H = Z + 1.15; b.lathe([(0, 0), (.16, 0), (.2, .1), (.2, 6.4), (.27, 6.45), (.27, 7.0), (.12, 7.2), (0, 7.2)], 'oldcut', 12, M=T(0, 1.0, H, rx=90 + 6)); Bx = [mbox(T(0, -2.6, H + .28, rx=6), (0, 0, 0), (.2, 3.6, .2)), box(0, 0, Z + .75, 3.0, 3.0, .8), box(0, 0, Z + 1.9, 1.6, 1.6, .7), box(0, 0, Z + .2, 4.4, 2.0, .25), box(0, 0, Z + .2, 2.0, 4.4, .25)]
    # a small dormer where the axle comes out, the millstone and the great wheel inside
    b.lathe([(1.05, -.1), (1.05, .1), (.9, .1), (.9, -.1), (1.05, -.1)], 'oldcut', 20, M=T(0, -.6, H + .07, rx=96)); [b.box((0, 0, 0), (1.9, .12, .1), 'oldcut', M=T(0, -.6, H + .07, rx=6) @ T(0, 0, 0, ry=a)) for a in (0, 90)]
    s.put(b, 'cap', 'fixed', 'wood', Bx); b = MB(); C = T(0, -5.75, H + .62, rx=6)
    for i in range(4):
        A = C @ T(0, 0, 0, ry=45 + 90 * i); L = 5.6 if i != 2 else 2.5; b.box((0, 0, L / 2), (.17, .15, L), 'oldcut', M=A, grain=2)
        for x in (.45, .95): b.box((x, .02, (1.2 + L) / 2), (.05, .05, L - 1.2), 'planks', M=A, grain=2)
        for k in range(int((L - 1.2) / .42) + 1): b.box((.42, .02, 1.25 + k * .42), (1.15, .05, .06), 'planks', M=A)
        if i in (0, 3): m = i == 3; b.add([(.05, -.03, 1.4 if not m else 3.0), (.95, -.03, 1.4 if not m else 3.3), (.95, -.05, L - .15), (.05, -.05, L - .15)], [(0, 1, 2, 3), (3, 2, 1, 0)], [[(0, 0), (.9, 0), (.9, L), (0, L)], [(0, L), (.9, L), (.9, 0), (0, 0)]], 'linen', M=A)
    s.put(b, 'sails', 'fixed', 'wood', [mbox(C, (0, 0, 0), (.3, .12, .3))])
    b = MB(); b.lathe([(.1, 0), (.72, 0), (.74, .05), (.74, .3), (.7, .34), (.1, .34), (.1, .0)], 'granite', 20, M=T(.9, .5, U)); b.lathe([(.1, .36), (.7, .36), (.72, .4), (.72, .62), (.68, .66), (.1, .66)], 'granite', 20, M=T(.9, .5, U)); b.tube([(.9, .5, U + .6), (.9, .5, Z + .3)], .07, 'iron', 8); b.box((.9, .5, U + 1.25), (.75, .75, .5), 'planks'); s.put(b, 'stones', 'fixed', 'stone', [box(.9, .5, U + .33, .66, .66, .34), box(.9, .5, U + 1.0, .38, .38, .5)])
    goods(s, 'g0', [('barrel', 2.9, 1.5, F, 4), ('barrel', 2.4, 2.2, F, 2), ('box', 2.8, -1.9, F, 5)]); bulb(s, .4, 0, F + 2.35, 'l0'); s.mark('door', 0, -RO - 1.4, 0); return s
def pr_uuni():
    """The kiln: a vault of brick one can walk through from mouth to mouth, a stoking floor on its roof with a stair up the side, and a chimney that is seen from everywhere."""
    s = Set('pr_uuni'); s.sky = .7; W, D, Z = 6.4, 7.6, 3.0; b = MB(); B = []; S = dict(zip('seno', sides(W, D))); H = [(W / 2 - .85, W / 2 + .85, 0, 2.15)]
    for d in 'sn': ck.wallh(b, B, S[d], W, -1.0, Z, H, 'brick', 'brick', .6, 1.6, 'brick')
    for d in 'eo': ck.wallh(b, [], S[d], D, -1.0, Z, [], 'brick', None, .6, 1.6)
    for sg in (-1, 1): quad(b, [(sg * .85, -D / 2, 0), (sg * .85, D / 2, 0), (sg * .85, D / 2, 2.15), (sg * .85, -D / 2, 2.15)][::-sg], 'brick', cell=1.6); B.append(box(sg * (W / 4 + .425), 0, Z / 2 - .5, (W / 2 - .85) / 2, D / 2, Z / 2 + .5))
    quad(b, [(-.85, -D / 2, 2.15), (-.85, D / 2, 2.15), (.85, D / 2, 2.15), (.85, -D / 2, 2.15)], 'dark', cell=1.6); quad(b, [(-W / 2, -D / 2, Z), (W / 2, -D / 2, Z), (W / 2, D / 2, Z), (-W / 2, D / 2, Z)], 'brick', cell=1.6); B.append(box(0, 0, Z - .42, 1.0, D / 2, .42)); quad(b, [(-.85, -D / 2, .02), (.85, -D / 2, .02), (.85, D / 2, .02), (-.85, D / 2, .02)], 'quarry', cell=1.6); B.append(box(0, 0, -.48, 1.0, D / 2, .5))
    for x in (-W / 2 + .1, W / 2 - .1): b.box((x, 0, Z / 2), (.1, .1, Z + .5), 'iron'); [b.box((x, y, Z / 2 - .1), (.12, .12, Z + .3), 'iron') for y in (-D / 2 + .5, D / 2 - .5)]
    # low walls round the stoking floor, open where the stair comes up
    for (x0, x1, y0, y1) in ((-W / 2, W / 2, -D / 2, -D / 2 + .4), (-W / 2, -W / 2 + .4, -D / 2 + .4, D / 2 - .4), (W / 2 - .4, W / 2, -D / 2 + .4, D / 2 - 2.6), (-W / 2, W / 2, D / 2 - .4, D / 2)): b.box(((x0 + x1) / 2, (y0 + y1) / 2, Z + .42), (x1 - x0, y1 - y0, .84), 'brick'); B.append(box((x0 + x1) / 2, (y0 + y1) / 2, Z + .42, (x1 - x0) / 2, (y1 - y0) / 2, .42))
    s.put(b, 'k', 'fixed', 'stone', B); n, run = 14, .32; b = MB(); B = []; y0 = D / 2 - .8 - n * run
    for i in range(n): h = (i + 1) * Z / n; b.box((W / 2 + .62, y0 + (i + .5) * run, h / 2 - .4), (1.24, run + .004, h + .8), 'brick', grain=0); B.append(box(W / 2 + .62, y0 + (i + .5) * run, h / 2 - .4, .62, run / 2, h / 2 + .4))
    b.box((W / 2 + .62, D / 2 - .4 - .8 + .0, Z / 2 - .4), (1.24, 1.6, Z + .8), 'brick'); B.append(box(W / 2 + .62, D / 2 - 1.2 + .0, Z / 2 - .4, .62, .8, Z / 2 + .4)); s.put(b, 'st', 'fixed', 'stone', B)
    x, y = -1.6, 1.9; b = MB(); b.box((x, y, Z + .9), (1.9, 1.9, 1.8), 'brick'); b.box((x, y, Z + 1.86), (2.1, 2.1, .16), 'brick'); b.lathe([(.86, Z + 1.9), (.60, Z + 12.0), (.74, Z + 12.1), (.74, Z + 12.6), (.62, Z + 12.7), (.45, Z + 12.7), (.45, Z + 11.0)], 'brick', 12); None
    b = MB(); A = T(x, y); b.box((x, y, Z + .9), (1.9, 1.9, 1.8), 'brick'); b.box((x, y, Z + 1.86), (2.1, 2.1, .16), 'brick'); b.lathe([(.88, Z + 1.9), (.60, Z + 12.0), (.76, Z + 12.12), (.76, Z + 12.6), (.64, Z + 12.72), (.44, Z + 12.72), (.44, Z + 11.0)], 'brick', 12, M=A); [b.lathe([(r + .03, z - .05), (r + .03, z + .05)], 'iron', 12, M=A) for z, r in ((Z + 4, .82), (Z + 7, .74), (Z + 10, .66))]
    s.put(b, 'ch', 'fixed', 'stone', [box(x, y, Z + .95, .95, .95, .95), box(x, y, Z + 7.2, .66, .66, 5.5)]); s.mark('door', 0, -D / 2 - 1.5, 0); return s
if __name__ == '__main__': main('provence', [pr_mylly, pr_uuni])
