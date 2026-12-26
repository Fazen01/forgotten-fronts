"""Things on and in the watch towers of the Great Wall: the ladder up through the roof, and the beacon. Run: FF_SUMMER=1 "$BLENDER" -b --factory-startup -P tools/blender/hantorni.py -- ; python tools/blender/apart.py hantorni_s"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hanpiha import *
def tornitikas():
    """Ladder of two poles from the room of a tower (floor at 0) up through the hatch onto its roof (4.83). Its foot is at y = 0, it leans towards +y."""
    s = Set('tornitikas'); b = MB(); M = T(rx=-10); [b.tube([(sx * .27, 0, -.04), (sx * .235, 0, 5.82)], .045, 'planks', 7, True, M=M) for sx in (-1, 1)]; [b.tube([(-.3, 0, .3 + k * .3), (.3, 0, .3 + k * .3)], .026, 'planks', 6, True, M=M) for k in range(18)]
    s.put(b, 'ladder', 'fixed', 'wood', [mbox(M, (0, 0, 2.9), (.25, .03, 2.92))]); return s
def merkkituli():
    """Beacon: a ring of stone, on it poles set up like a tent and stuffed with straw and brushwood, dry and ready. Nobody has lit it."""
    s = Set('merkkituli'); q = random.Random(9); b = MB(); b.lathe([(1.22, 0), (1.2, .46), (1.02, .5), (.96, .3), (0, .3)], 'wallstone', 16); [b.tube([(1.0 * math.cos(a), 1.0 * math.sin(a), .3), (.1 * math.cos(a + 2.6), .1 * math.sin(a + 2.6), 2.55 + q.uniform(-.2, .25))], .05, 'planks', 6, True) for a in [k * 6.2832 / 9 + q.uniform(-.1, .1) for k in range(9)]]
    b.lathe([(.86, .3), (.83, .7), (.6, 1.25), (.34, 1.8), (.1, 2.2), (0, 2.25)], 'olki', 12); [b.tube([(r * math.cos(a), r * math.sin(a), z), (r * .8 * math.cos(a + 1.0), r * .8 * math.sin(a + 1.0), z + .25)], .035, 'planks', 5, True) for a, z, r in [(q.uniform(0, 6.28), q.uniform(.4, 1.3), 0) for _ in range(0)]]
    for k in range(3): z = .75 + k * .55; r = .9 - k * .25; b.tube([(r * math.cos(t / 12 * 6.2832), r * math.sin(t / 12 * 6.2832), z) for t in range(13)], .022, 'linen', 5)
    s.put(b, 'a', 'fixed', 'rock', [box(0, 0, .25, .95, .95, .25), box(0, 0, 1.1, .6, .6, .65), box(0, 0, 2.1, .2, .2, .4)]); return s
def kavelysilta():
    """Foot bridge over the railway cutting, 11 m long and sloping from its northern end (-x, 3.52 above the track bed) to the southern one (2.27)."""
    s = Set('kavelysilta'); q = random.Random(12); L, W, a0, a1 = 11.0, .85, 3.52, 2.27; Z = lambda x: a0 + (a1 - a0) * (x + L / 2) / L; tilt = math.degrees(math.atan2(a0 - a1, L)); b = MB()
    for y in (-.56, .56): b.tube([(-L / 2 - .5, y, Z(-L / 2 - .5) - .26), (0, y, Z(0) - .28), (L / 2 + .5, y, Z(L / 2 + .5) - .26)], .13, 'oldlog', 9, endmat='cutwood')
    n = 52
    for k in range(n): x = -L / 2 + (k + .5) * L / n; k == 31 or b.box((x, q.uniform(-.03, .03), Z(x) - .07 + q.uniform(-.006, .006)), (L / n - .016, 2 * W + q.uniform(-.1, .08), .06), 'planks', (q.uniform(-.5, .5), tilt + q.uniform(-.8, .8), q.uniform(-1.2, 1.2)), grain=1)
    P = [box(0, 0, Z(0) - .14, math.hypot(L, a0 - a1) / 2, W, .1)]; P[0] = mbox(T(0, 0, Z(0) - .14, ry=tilt), (0, 0, 0), (math.hypot(L, a0 - a1) / 2, W, .1))
    for x in (-2.55, 2.55):
        z = Z(x) - .4
        for sy in (-1, 1): b.tube([(x, sy * 1.02, -.25), (x, sy * .62, z)], [.13, .11], 'oldlog', 8, endmat='cutwood'); P.append(box(x, sy * .82, z / 2, .14, .22, z / 2))
        b.tube([(x, -1.0, z), (x, 1.0, z)], .11, 'oldlog', 8, endmat='cutwood'); strut(b, (x + .14, -.95, .35), (x + .14, .62, z - .15), .05, .13, 'planks'); strut(b, (x - .14, .95, .35), (x - .14, -.62, z - .15), .05, .13, 'planks')
    s.put(b, 'deck', 'fixed', 'log', P)
    for sy in (-1, 1):
        for i in range(4):
            x0, x1 = -L / 2 + .15 + i * (L - .3) / 4, -L / 2 + .15 + (i + 1) * (L - .3) / 4; b = MB(); y = sy * (W + .02); X = (x0, (x0 + x1) / 2) + ((x1,) if i == 3 else ())
            for x in X: b.box((x, y, Z(x) + .36), (.075, .075, 1.02), 'planks', (0, 0, q.uniform(-3, 3)), ch=.008); b.box((x, y, Z(x) + .9), (.1, .1, .05), 'planks', ch=.012)
            strut(b, (x0, y, Z(x0) + .8), (x1, y, Z(x1) + .8), .05, .085, 'planks'); strut(b, (x0, y, Z(x0) + .42), (x1, y, Z(x1) + .42), .035, .07, 'planks'); s.put(b, f'rail{"ab"[sy > 0]}{i}', 'panel', 'wood', [mbox(T((x0 + x1) / 2, y, Z((x0 + x1) / 2) + .5, ry=tilt), (0, 0, 0), ((x1 - x0) / 2, .03, .36))], hp=16)
    return s
def vartiopaikka():
    """Where the watch of a tower sleeps and eats: straw mats, quilts, a tray with a teapot and bowls, hats on the wall side (+y)."""
    s = Set('vartiopaikka'); q = random.Random(5); b = MB()
    for k, x in enumerate((-1.05, 0, 1.05)): M = T(x, .1, 0, rz=q.uniform(-5, 5)); b.box((0, 0, .02), (.92, 1.86, .035), 'punos', ch=0, M=M); pillow(b, x - .36, x + .36, .72, .98, .035, .1, seed=k, mat='kangasb', n=4)
    pillow(b, -1.42, -.7, -.62, .5, .035, .12, seed=4, mat='kangas', n=6); pillow(b, .72, 1.4, -.3, .62, .035, .16, seed=6, mat='kangasg', n=6); s.put(b, 'mats', 'panel', 'wood', [box(0, .1, .04, 1.5, .93, .04)], hp=8, ghost=True); b = MB()
    M = T(.12, -.55, .04, rz=9); b.box((0, 0, .11), (.62, .42, .03), 'lack', ch=.006, M=M); [b.box((sx * .26, sy * .16, .05), (.04, .04, .1), 'lack', ch=0, M=M) for sx in (-1, 1) for sy in (-1, 1)]; b.lathe([(0, 0), (.05, 0), (.085, .06), (.06, .12), (.03, .13), (0, .15)], 'quarry', 10, M=M @ T(-.12, .02, .125)); [b.lathe([(0, 0), (.022, 0), (.045, .045), (.038, .042), (0, .015)], 'enamel', 8, M=M @ T(x, y, .125)) for x, y in ((.1, .1), (.18, -.07), (.04, -.12))]; b.tube([(.16, .1, .172), (.38, .16, .15)], .005, 'planks', 4, M=M)
    s.put(b, 'tray', 'panel', 'wood', [mbox(M, (0, 0, .13), (.32, .22, .13))], hp=8, ghost=True); return s
def tulikori():
    """Fire basket of iron on three legs, filled with split wood and straw."""
    b = MB(); q = random.Random(3); A = [k * 6.2832 / 12 for k in range(12)]
    for z, r in ((.72, .24), (.92, .33), (1.14, .37)): b.tube([(r * math.cos(t / 14 * 6.2832), r * math.sin(t / 14 * 6.2832), z) for t in range(15)], .014, 'iron', 5, caps=False)
    [b.tube([(.05 * math.cos(a), .05 * math.sin(a), .66), (.24 * math.cos(a), .24 * math.sin(a), .72), (.33 * math.cos(a), .33 * math.sin(a), .92), (.38 * math.cos(a), .38 * math.sin(a), 1.2)], .01, 'iron', 4) for a in A]; [b.tube([(.42 * math.cos(a), .42 * math.sin(a), 0), (.16 * math.cos(a), .16 * math.sin(a), .7)], .018, 'iron', 6) for a in (.3, 2.4, 4.5)]
    b.lathe([(.2, .72), (.31, .95), (.3, 1.08), (.12, 1.2), (0, 1.22)], 'olki', 10); [b.tube([(.26 * math.cos(a), .26 * math.sin(a), .82), (.1 * math.cos(a + 2.2), .1 * math.sin(a + 2.2), 1.42 + q.uniform(-.08, .1))], .034, 'planks', 5) for a in A[::2]]
    return ONE_('tulikori', b, 'rock', [box(0, 0, .5, .2, .2, .5), box(0, 0, 1.05, .32, .32, .25)], kind='fixed')
if __name__ == '__main__': main('hantorni', [tornitikas, merkkituli, kavelysilta, vartiopaikka, tulikori])
