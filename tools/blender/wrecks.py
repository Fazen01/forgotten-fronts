"""Broken trucks for Honkajärvi: decoration and cover, plainly not for driving. The whole truck (army.py) is kept for maps where it drives. Pack: wrecks.ffm"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
from army import wheel, truckbody
from forts import bag
FRONT, REAR = 1.95, -1.55
def hole(b, x, z, sy, y, r=.015):
    """Bullet hole in the side of the truck: dark inside, bright bent edge."""
    M = T(x, sy * (y + .004), z, rx=-90 * sy); b.lathe([(r * 2.3, 0), (r, .005)], 'steel', 7, M=M); b.lathe([(r, .005), (0, .001)], 'dark', 7, M=M)
def hulk(b, burnt=False, hood='shut', wheels={}, doors=('shut', 'shut'), screen='smashed', bed='full', roof=True, engine=True, lamps=(True, True), seed=1):
    """A truck built from its parts, so that any of them can be broken or missing. Front is +x. wheels: (x, side) -> ok, flat, rim, hub or gone. doors: right (-y), left (+y)."""
    q = random.Random(seed); ol = 'olive'; ir = 'rust' if burnt else 'iron'
    def B(c, d, mat='olive', r=(0, 0, 0), ch=.015, M=None, g=None): b.box(c, d, ('rust' if q.random() < .55 else 'soot') if burnt else mat, r, ch=ch, M=M, grain=g)
    # frame, engine, axles and what hangs under the floor
    for sy in (-1, 1): B((-.1, sy * .42, .62), (4.9, .09, .15), 'iron')
    for x in (-2.4, -1.7, -.6, .3, 1.2, 2.1): B((x, 0, .62), (.1, .8, .12), 'iron')
    if engine:
        b.box((1.8, 0, .92), (.64, .24, .34), ir, ch=.02); b.box((1.8, 0, 1.11), (.62, .2, .06), 'rust' if burnt else 'steel', ch=.01); b.box((1.8, 0, .68), (.5, .22, .18), ir, ch=.03); b.tube([(1.55, .16, 1.0), (1.8, .19, 1.02), (2.05, .16, 1.0)], .035, 'rust', 7); b.tube([(1.8, .18, 1.0), (1.7, .24, .8), (1.2, .28, .55)], .025, 'rust', 6)
        [b.lathe([(.016, 0), (.016, .05), (.007, .055), (.007, .09), (0, .09)], 'rust' if burnt else 'tinwhite', 6, M=T(1.58 + k * .145, .02, 1.14)) for k in range(4)]; b.tube([(2.08, 0, 1.12), (2.17, 0, 1.2), (2.29, 0, 1.2)], .03, 'rust' if burnt else 'rubber', 7); b.lathe([(0, -.012), (.05, -.012), (.05, .012), (0, .012)], ir, 10, M=T(2.2, 0, .98, ry=90)); [b.box((2.2, math.cos(a) * .13, .98 + math.sin(a) * .13), (.012, .19, .055), ir, (math.degrees(a), 0, 0), M=None) for a in (.6, 2.17, 3.74, 5.31)]
        if not burnt: b.lathe([(0, 0), (.075, 0), (.08, .02), (.08, .1), (.05, .13), (0, .135)], 'olive', 12, M=T(1.68, -.2, 1.02)); b.tube([(1.62, .03, 1.24), (1.8, -.09, 1.27), (2.0, -.12, 1.05)], .008, 'rubber', 5)
    B((1.25, 0, .72), (.45, .22, .24), 'iron', ch=.04); b.tube([(1.05, 0, .66), (REAR, 0, .42)], .035, ir, 7)
    for x in (FRONT, REAR): b.tube([(x, -.68, .4), (x, .68, .4)], .045 if x > 0 else .06, ir, 8); [b.tube([(x - .55, sy * .42, .56), (x, sy * .42, .47), (x + .55, sy * .42, .56)], .03, ir, 5) for sy in (-1, 1)]
    b.lathe([(0, -.17), (.09, -.16), (.17, -.05), (.17, .05), (.09, .16), (0, .17)], ir, 12, M=T(REAR, 0, .4, rx=90)); b.tube([(1.2, .28, .55), (-.4, .3, .5), (-1.1, .34, .5)], .028, 'rust', 6); b.lathe([(0, -.32), (.15, -.31), (.16, -.28), (.16, .28), (.15, .31), (0, .32)], ir, 12, M=T(-.35, -.64, .62, ry=90))
    # radiator, bonnet, wings, lamps
    B((2.33, 0, 1.0), (.06, .62, .62), 'iron', ch=.03); [B((2.37, -.24 + k * .08, 1.0), (.02, .02, .52), 'steel', ch=0) for k in range(7) if not (burnt and k in (2, 5))]; b.box((2.42, 0, .55), (.05, 1.35, .1), ir, (0, 0, 4 if burnt else 0), ch=.01)
    for sy in (-1, 1): B((1.82, sy * .43, .76), (.95, .02, .22), ol, (0, 0, -9 * sy))
    if hood == 'shut':
        v = []
        for x, w, z0, z1 in [(1.35, .5, .56, 1.42), (2.3, .33, .5, 1.3)]: v += [(x, -w, z0 + .2), (x, -w, z1 - .14), (x, -w * .72, z1), (x, w * .72, z1), (x, w, z1 - .14), (x, w, z0 + .2)]
        f = [(k, k + 6, k + 7, k + 1)[::-1] for k in range(5)] + [tuple(range(6, 12))]; b.add(v, f, [[(v[k][0], v[k][1] + v[k][2]) for k in g] for g in f], ol, False); [B((1.82, sy * .43, 1.0 + k * .06), (.6, .02, .02), 'dark', (0, 5, 0), 0) for sy in (-1, 1) for k in range(4)]
    elif hood == 'open':  # hinged along the middle: the left half stands up on its rod, the right half is shut
        b.tube([(1.35, 0, 1.405), (2.31, 0, 1.3)], .014, 'steel', 6)
        for sy, a in ((-1, 16), (1, 104)):
            M = T(1.82, 0, 1.352, 0, 6.2, 0) @ T(rx=sy * a if sy > 0 else a); b.box((0, sy * .24, 0), (.96, .46, .018), ol, ch=.006, M=M); b.box((0, sy * .47, -.07 if sy < 0 else .0), (.95, .016, .15 if sy < 0 else .03), ol, ch=.005, M=M); [b.box((0, sy * (.12 + k * .08), -.011 if sy > 0 else .011), (.6, .02, .01), 'dark', ch=0, M=M) for k in range(4)]
        b.tube([(2.2, .3, 1.18), (2.18, -.06, 1.7)], .007, 'steel', 5)
    for sy in (-1, 1):
        a = np.linspace(-.15, 3.3, 9); P = [(FRONT + math.cos(t) * .56, .44 + math.sin(t) * .56) for t in a]; bend = lambda p, y: .10 * max(0, (p[0] - 2.1) * 2) * (y > .6) * (burnt or (wheels.get((FRONT, sy)) == 'hub')); vv = [(p[0], sy * y, p[1] + (.03 if y > .6 else 0) - bend(p, y)) for p in P for y in (.5, .84)]; ff = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(8)]; ff = ff if sy < 0 else [g[::-1] for g in ff]; uv = [[(vv[k][0], vv[k][2]) for k in g] for g in ff]; mt = 'rust' if burnt else ol
        b.add(vv, ff, uv, mt, True); b.add([(p[0], p[1], p[2] - .015) for p in vv], [g[::-1] for g in ff], [u[::-1] for u in uv], mt, True); B((.55, sy * .68, .5), (1.75, .3, .04), ol, (0, 3 if burnt and sy > 0 else 0, 0))
        if lamps[sy > 0]: b.lathe([(0, -.1), (.07, -.09), (.115, 0), (.115, .03), (.1, .035)], 'rust' if burnt else ol, 14, M=T(2.42, sy * .5, 1.08, ry=90)); b.lathe([(.1, .03), (0, -.05)], 'dark' if burnt or screen != 'whole' and sy > 0 else 'tinwhite', 14, M=T(2.42, sy * .5, 1.08, ry=90))
        else: b.tube([(2.36, sy * .4, 1.02), (2.41, sy * .5, .98), (2.43, sy * .53, .86)], .009, 'iron', 5)
    # cab: open inside, so a missing door shows the seat and the wheel
    B((.72, 0, .64), (1.3, 1.36, .05)); B((1.35, 0, .99), (.05, 1.3, .76)); B((.09, 0, .99), (.05, 1.36, .76)); B((.12, 0, 1.75), (.05, 1.34, .8)); b.box((1.27, 0, 1.3), (.12, 1.24, .13), 'soot' if burnt else 'dark', ch=.03)
    for i, sy in enumerate((-1, 1)):
        B((1.24, sy * .66, 1.0), (.17, .05, .74)); B((.17, sy * .66, 1.0), (.17, .05, .74)); B((1.28, sy * .64, 1.72), (.06, .06, .86), ol, (0, -7, 0)); B((.14, sy * .64, 1.75), (.06, .06, .86))
        k = doors[i]; M = T(1.17, sy * .69, 1.0) if k == 'shut' else T(1.17, sy * .71, .97, rz=sy * -68, rx=sy * 5)
        if k != 'gone': b.box((-.45, 0, 0), (.9, .03, .7), 'rust' if burnt else ol, ch=.012, M=M); b.box((-.76, sy * .03, .16), (.1, .03, .025), 'steel', ch=0, M=M); b.box((-.45, -sy * .017, 0), (.74, .01, .5), 'dark', ch=0, M=M)
    if roof: B((.65, 0, 2.16), (1.2, 1.42, .06), ol, ch=.025)
    else: [B((x, 0, 2.15 - k * .05), (.05, 1.36, .05), 'iron', (3, 0, 0)) for k, x in enumerate((.12, 1.2))]; [B((.65, sy * .64, 2.13), (1.12, .05, .05), 'iron', (0, 3, 0)) for sy in (-1, 1)]
    b.tube([(1.3, -.33, 1.0), (.93, -.33, 1.48)], .02, ir, 6); b.lathe([(.17, -.012), (.19, 0), (.17, .012), (.155, 0), (.17, -.012)], ir, 16, M=T(.92, -.33, 1.5, ry=-50)); [b.box((0, 0, 0), (.31, .018, .012), ir, (0, 0, a), ch=0, M=T(.92, -.33, 1.5, ry=-50)) for a in (30, 90, 150)]
    if burnt: [b.tube([(.2 + i * .11, -.55, 1.12 + .03 * (i % 2)), (.2 + i * .11, .55, 1.1)], .012, 'rust', 5) for i in range(6)]; [b.tube([(.14, y, 1.12), (.14, y + .03, 1.55)], .012, 'rust', 5) for y in np.linspace(-.5, .5, 6)]; B((.42, 0, .85), (.5, 1.1, .4), 'dark')
    else: b.box((.42, 0, .92), (.52, 1.2, .5), 'dark', ch=.02); b.box((.45, 0, 1.23), (.52, 1.2, .13), 'leather', ch=.03); b.box((.2, 0, 1.55), (.1, 1.2, .45), 'leather', (0, -8, 0), ch=.03)
    if screen == 'smashed':
        for p in ([(-.62, -.37), (-.2, -.37), (-.62, .1)], [(-.2, -.37), (.12, -.37), (-.05, -.12)], [(.62, -.37), (.62, .2), (.33, -.37)], [(.62, .37), (.62, .12), (.18, .37)], [(-.62, .37), (-.35, .37), (-.62, .16)], [(.12, -.37), (.33, -.37), (.27, -.22)]):
            v = [(0, y, z) for y, z in p]; b.add(v, [(0, 1, 2), (2, 1, 0)], [[(v[k][1], v[k][2]) for k in g] for g in ((0, 1, 2), (2, 1, 0))], 'glass', False, T(1.29, 0, 1.76, ry=-7))
    elif screen == 'whole': b.box((1.29, 0, 1.76), (.012, 1.24, .74), 'glass', (0, -7, 0))
    # bed
    if bed == 'frame':
        [B((x, 0, .84), (.09, 1.8, .12), 'iron') for x in (-2.4, -1.3, -.2)]; [B((x, sy * .95, 1.05), (.05, .035, .55), 'iron', (sy * -q.uniform(-4, 14), q.uniform(-9, 9), 0)) for sy in (-1, 1) for x in (-2.55, -1.75, -.95, -.15)]; [B((-1.3, sy * .93, .92), (2.7, .04, .05), 'iron', (0, 1.5 * sy, 0)) for sy in (-1, 1)]
        for k, (y, l, x) in enumerate(((-.8, 1.7, -1.7), (-.6, .8, -.6), (-.05, 2.2, -1.2), (.3, .7, -2.2), (.55, 1.4, -.9), (.82, 1.0, -1.9))): b.box((x, y, .925), (l, .17, .035), 'soot', (q.uniform(-3, 3), q.uniform(-1.5, 1.5), q.uniform(-3, 3)), grain=0)
    else:
        for k in range(10):
            if bed == 'broken' and k in (7, 8): b.box((-2.2 + (k - 7) * .2, -.86 + k * .19, .95), (.9 - (k - 7) * .3, .18, .04), 'planks', grain=0); continue
            b.box((-1.3, -.86 + k * .19, .96), (2.7, .18, .04), 'planks', grain=0)
        [b.box((x, 0, .84), (.1, 1.8, .16), 'wood') for x in (-2.4, -1.3, -.2)]; [b.box((x, sy * .985, 1.2), (.06, .03, .62), 'iron') for sy in (-1, 1) for x in (-2.3, -1.3, -.3)]
        for i, z in enumerate((1.08, 1.26, 1.44)):
            b.box((-1.3, -.96, z), (2.74, .03, .165), ol, grain=0); b.box((.06, 0, z), (.03, 1.94, .165), ol, grain=1)
            if bed == 'broken': l = (2.74, 1.5, .8)[i]; b.box((-2.67 + l / 2, .96, z - .01 * i), (l, .03, .165), ol, (0, (0, 1.2, 3)[i], 0), grain=0)
            else: b.box((-1.3, .96, z), (2.74, .03, .165), ol, grain=0); b.box((-2.66, 0, z), (.03, 1.94, .165), ol, grain=1)
        if bed == 'broken': [b.box((0, 0, -.09 - .18 * i), (.03, 1.9, .165), ol, grain=1, M=T(-2.68, 0, .98, ry=8)) for i in range(3)]  # the tailgate hangs down
    for x in (FRONT, REAR):
        for sy in (-1, 1):
            k = wheels.get((x, sy), 'ok'); M = T(x, sy * .74, .4, 0, 0, sy * 14 if x > 0 and k != 'ok' else 0)
            if k in ('ok', 'flat'):
                for o in ((0,) if x > 0 else (0, -.2)):
                    n = len(b.v); wheel(b, T(0, sy * o, 0) @ M, .41, .16)
                    if k == 'flat':
                        for i in range(n, len(b.v)): p = b.v[i]; d = max(0, .1 - p[2]); b.v[i] = (p[0] * 1 + (p[0] - x) * d * 1.2, p[1] + (p[1] - sy * (.74 + o)) * d * 7, max(p[2], .1 - d * .12))
            elif k == 'rim': b.lathe([(.27, -.07), (.31, -.075), (.31, -.055), (.275, -.04), (.275, .04), (.31, .055), (.31, .075), (.27, .07), (.27, -.07)], 'rust', 20, M=M @ T(rx=90)); b.lathe([(0, -.06), (.1, -.06), (.13, -.02), (.272, -.02), (.272, .02), (.13, .02), (.1, .06), (0, .06)], 'rust', 14, M=M @ T(rx=90))
            if k in ('hub', 'rim'): b.lathe([(0, -.05), (.15, -.05), (.16, .0), (.16, .05), (.05, .07), (.045, .12), (0, .125)], ir if k == 'hub' else 'rust', 14, M=T(x, sy * .68, .4, rx=-90 * sy))
            if k == 'hub': [b.lathe([(.013, 0), (.013, .045), (0, .046)], 'steel', 6, M=T(x + math.cos(a) * .1, sy * .73, .4 + math.sin(a) * .1, rx=-90 * sy)) for a in np.linspace(0, 6.283, 6)[:-1]]
BOX = lambda: [box(1.75, 0, .95, .7, .75, .45), box(.65, 0, 1.25, .62, .7, .9), box(-1.3, 0, .8, 1.36, .97, .2)]
SIDES = lambda: [*[box(-1.3, sy * .95, 1.25, 1.36, .04, .28) for sy in (-1, 1)], box(-2.65, 0, 1.25, .04, .95, .28)]
def finish(s, b, M, boxes):
    """Put the truck down leaning as M says; what is left when it is blown up lies the same way."""
    with s.at(T(rz=-90) @ M): s.put(b, 'body', 'panel', 'steel', boxes, hp=230); w = MB(); truckbody(w, True); s.put(w, 'wreck', 'rubble', 'steel', [box(1.75, 0, .8, .7, .75, .45), box(.65, 0, 1.1, .62, .7, .9), box(-1.3, 0, .65, 1.36, .9, .2)])
def loose(s, b, snow=False, boxes=None, id='loose', mat='steel', hp=60):
    with s.at(T(rz=-90)): s.put(b, id, 'fixed' if snow else 'panel', 'snow' if snow else mat, boxes, hp=None if snow else hp)
def bank(b, x0, x1, y0, y1, h, seed=0, clear=(), w=.8):
    """Snow blown up round something standing at x0..x1, y0..y1: one soft heap, higher in some places. clear: (x, y, r) where it has been dug away."""
    def z(x, y):
        d = math.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1)); k = h * (.74 + .42 * nz(x * .62 + seed, y * .8 + seed * 1.7)) * math.exp(-(d / w) ** 2)
        for a, c, q in clear: t = min(1, max(0, (math.hypot(x - a, y - c) / q - .55) / .45)); k *= t * t * (3 - 2 * t)
        return k - .03 - .16 * min(1, d / (w * 1.9)) + .015 * nz(x * 3, y * 3 + seed)
    m = w * 1.9; SUMMER or grid(b, x0 - m, x1 + m, y0 - m, y1 + m, z, 'snowcap', 30, 18)
def snowcaps(b, bed=.12, cab=.12, hood=.07, z=1.0):
    if bed: pillow(b, -2.6, .0, -.9, .9, z, bed)
    if cab: pillow(b, .1, 1.2, -.68, .68, 2.19, cab)
    if hood: pillow(b, 1.4, 2.25, -.33, .33, 1.31, hood)
def truck_burnt():
    s = Set('truck_burnt'); b = MB(); hulk(b, burnt=True, hood='gone', wheels={(FRONT, -1): 'rim', (FRONT, 1): 'rim', (REAR, -1): 'rim', (REAR, 1): 'hub'}, doors=('gone', 'open'), screen='gone', bed='frame', roof=False, lamps=(True, False), seed=5)
    finish(s, b, T(0, 0, -.2, -4, -1.5, 0), BOX()); b = MB(); [b.box((x, y, .06), (l, .15, .035), 'soot', (0, 0, a), grain=0) for x, y, l, a in ((-2.3, 1.5, .9, 25), (-3.1, -.5, .7, 80), (.4, -1.5, .5, 10))]; loose(s, b, boxes=[box(-2.3, 1.5, .03, .3, .1, .04)], mat='wood', hp=20); return s
def truck_shot():
    s = Set('truck_shot'); b = MB(); hulk(b, wheels={(FRONT, -1): 'hub', (FRONT, 1): 'flat', (REAR, -1): 'flat', (REAR, 1): 'flat'}, doors=('shut', 'open'), bed='broken', lamps=(False, True), seed=2); q = random.Random(9)
    for x, z in [(.5, 1.12), (.62, 1.2), (.86, 1.05), (.98, .93), (.36, .95), (1.02, 1.21)]: hole(b, x + q.uniform(-.03, .03), z, -1, .705)
    [hole(b, x, z, -1, .975) for x, z in [(-.4, 1.1), (-.75, 1.27), (-1.2, 1.12), (-1.55, 1.4), (-2.1, 1.25)]]; [hole(b, x, z, -1, .47 - (x - 1.35) * .18, .013) for x, z in [(1.5, 1.2), (1.66, 1.02), (2.0, 1.12)]]; [b.lathe([(.034, 0), (.014, .005), (0, .001)], 'dark', 7, M=T(.095 - .002, y, z, ry=-90)) for y, z in [(-.3, 1.7), (.05, 1.85), (.32, 1.62)]]
    snowcaps(b, .11, .13, .06); finish(s, b, T(0, 0, -.18, 5, 4, 0), BOX() + SIDES()); b = MB(); wheel(b, T(2.35, -1.75, .1, 86, 9, 0), .41, .16); pillow(b, 2.12, 2.58, -1.98, -1.52, .19, .05); loose(s, b, boxes=[box(2.35, -1.75, .1, .38, .38, .1)]); b = MB(); [b.box((x, y, .05), (l, .16, .03), 'olive', (2, 3, a), grain=0) for x, y, l, a in ((-.7, 1.75, 1.2, 14), (-1.6, 1.55, .8, -30))]; loose(s, b, boxes=[box(-.7, 1.75, .04, .55, .14, .04)], id='boards', mat='wood', hp=15); return s
def truck_tipped():
    s = Set('truck_tipped'); b = MB(); hulk(b, wheels={(FRONT, -1): 'flat', (FRONT, 1): 'gone'}, doors=('shut', 'shut'), lamps=(True, False), seed=3); R0 = T(rx=-103); low = min((R0 @ V(p)).z for p in b.v); M = T(0, -1.12, -low - .13, rx=-103)
    side = T(rx=90); [hole(b, x, z, -1, .705) for x, z in [(.45, 1.02), (.8, 1.16), (.95, .98)]]; pillow(b, .2, 1.15, .72, 1.3, .705, .08, M=side); pillow(b, -2.6, .0, 1.02, 1.5, .975, .1, M=side); pillow(b, 1.5, 2.35, .85, 1.02, .84, .07, M=side)
    finish(s, b, M, BOX() + SIDES()); b = MB(); bank(b, -2.5, 2.1, -.9, .75, .34, 3, w=.62); loose(s, b, True, [box(-.2, 1.25, .08, 2.2, .3, .1)], 'snow')
    b = MB(); w = random.Random(3); [bag(b, x, y, z, r, w) for x, y, z, r in ((-1.5, 1.75, .07, 20), (-.8, 1.95, .07, -35), (-1.15, 1.5, .1, 80))]; loose(s, b, boxes=[box(-1.15, 1.75, .08, .55, .3, .1)], id='bags', mat='sandbag', hp=60); return s
def truck_repair():
    s = Set('truck_repair'); b = MB(); hulk(b, hood='open', wheels={(FRONT, 1): 'hub', (FRONT, -1): 'ok', (REAR, 1): 'flat', (REAR, -1): 'flat'}, doors=('shut', 'open'), screen='whole', lamps=(True, False), seed=4); snowcaps(b, .3, .2, 0); finish(s, b, T(0, 0, -.05, 0, 1.2, 0), BOX() + SIDES()); b = MB()
    for k in range(3): [log(b, 'xyx'[k], -.3, .3, (o, 0), .065, k * 7 + i, seg=7, mat='oldlog', M=T(FRONT, .5, .06 + k * .11)) for i, o in enumerate((-.17, .17))]
    n = len(b.v); wheel(b, T(.75, 1.02, .38, -13, 0, 0), .41, .16); b.box((2.5, 1.35, .1), (.5, .24, .2), 'olive', (0, 0, 24), ch=.01); b.box((2.44, 1.49, .26), (.5, .02, .2), 'olive', (-15, 0, 24), ch=.005); [b.tube([(2.36 + k * .09, 1.3 + k * .04, .21), (2.45 + k * .1, 1.36 + k * .05, .235)], .013, 'steel', 6) for k in range(3)]; b.box((1.75, 1.5, .02), (1.0, .62, .02), 'canvas', (0, 0, -8), ch=.004); b.box((1.6, 1.45, .06), (.3, .05, .03), 'steel', (0, 0, 30), ch=.005); b.lathe([(0, 0), (.1, 0), (.1, .02), (.085, .05), (0, .05)], 'iron', 12, M=T(1.95, 1.6, .03)); b.lathe([(0, 0), (.07, 0), (.07, .16), (.02, .19), (0, .19)], 'rust', 10, M=T(1.35, 1.72, .03))
    loose(s, b, boxes=[box(FRONT, .5, .17, .3, .24, .17), box(.75, 1.02, .38, .4, .1, .38), box(2.5, 1.35, .1, .25, .14, .1)], id='tools', mat='wood', hp=50); b = MB(); bank(b, -2.5, 1.9, -.75, .75, .46, 2, [(2.0, .9, 2.3)]); loose(s, b, True, [box(-.8, -1.3, .1, 1.8, .3, .14), box(-1.6, 1.3, .1, 1.0, .3, .14), box(-3.05, 0, .1, .3, .9, .14)], 'snow'); return s
def truck_snowed():
    s = Set('truck_snowed'); b = MB(); hulk(b, hood='gone', engine=False, wheels={(FRONT, 1): 'hub', (FRONT, -1): 'hub', (REAR, 1): 'flat', (REAR, -1): 'flat'}, doors=('gone', 'shut'), lamps=(False, False), seed=6); snowcaps(b, .5, .3, 0); pillow(b, 1.4, 2.26, -.38, .38, .84, .16, seed=3); pillow(b, .25, 1.2, -.6, .6, 1.29, .12, seed=5); pillow(b, 1.65, 2.3, -.82, -.52, .97, .12, seed=2); pillow(b, 1.65, 2.3, .52, .82, .97, .12, seed=7)
    finish(s, b, T(0, 0, -.2, 2, 3.2, 0), BOX() + SIDES()); b = MB(); bank(b, -2.55, 2.3, -.8, .8, .62, 1, w=.95); loose(s, b, True, [*[box(-.2, sy * 1.3, .16, 2.4, .32, .22) for sy in (-1, 1)], box(-3.05, 0, .16, .3, 1.0, .22), box(2.75, 0, .14, .3, 1.0, .2)], 'snow'); return s
if __name__ == '__main__': main('wrecks', [truck_burnt, truck_shot, truck_tipped, truck_repair, truck_snowed])
