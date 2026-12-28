"""The monastery and the coal pit of the big Great Wall map. Run: FF_SUMMER=1 tools/blender/build.sh shanmen.py paahalli pagodi ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hanpiha import *
# ---------------------------------------------------------------- the monastery
def paahalli():
    """The great hall: five bays wide, doors in front and behind, so that one can fight through it; an altar in the middle that hides whoever stands behind."""
    F = .8; s = town('paahalli'); W, D, Z, P, th = 17.0, 9.6, 4.9, 31, .4; o = Shell(s, W, D, th, 2.0); x0, x1, y0, y1 = inner(o)
    back = [(0, 2.4, 2.9), (-5.9, 1.2, 2.3), (5.9, 1.2, 2.3)]; o.storey(0, F, Z, 'wallbrick', 'whitel', {}, {'n': back}, 5, skip='s', core='wallbrick'); N = o.F['n']
    for i, q in enumerate(back): [wing(s, f'nd{i}{k}', N, o.u('n', q[0]) + k * q[1] / 4, q[1] / 2 - .03, q[2] - .02, F, k, 98, th / 2 + .02, 'leaf2') for k in (-1, 1)]
    for d, k in (('e', 1), ('o', 3)): gable2(s, 'g' + d, sides(W, D)[k], D, Z, P, 'wallbrick', 'whitel', th, 4, (), make=mpanel, mat='brick', core='wallbrick', trim=None, seed=k)
    n = 5; bw = (W - .5) / n; X = [-W / 2 + .25 + bw * i for i in range(n + 1)]; M = T(0, -D / 2 + .25, 0); zh = F + 2.9
    for i, x in enumerate(X): b = MB(); pillar(b, x, -D / 2 + .25, F - .1, Z - .02, .19); s.put(b, f'po{i}', 'beam', 'wood', [box(x, -D / 2 + .25, (F + Z) / 2, .17, .17, (Z - F) / 2)], hp=700)
    b = MB(); b.box((0, -D / 2 + .25, Z - .2), (W - .3, .26, .4), 'lack', ch=0, grain=0); m = 6; [hn(b, 'beam', (-W / 2 + .15 + (W - .3) * (i + .5) / m, -D / 2 + .115, Z - .2), (W - .3) / m, .36) for i in range(m)]; b.box((0, -D / 2 + .25, zh + .06), (W - .5, .14, .12), 'lack', ch=0, grain=0); s.put(b, 'li', 'beam', 'wood', [box(0, -D / 2 + .25, Z - .2, W / 2 - .15, .13, .2)], hp=420)
    for i in range(n):
        a, e = X[i] + .2, X[i + 1] - .2; c = (a + e) / 2; pan(s, f'to{i}', M, c, e - a, zh + .12, Z - .42, 'win')
        if i in (0, 4): b = MB(); b.box((c, -D / 2 + .25, F + .45), (e - a, .3, .9), 'wallbrick', ch=0, grain=0); s.put(b, f'si{i}', 'wall', 'brick', [box(c, -D / 2 + .25, F + .45, (e - a) / 2, .15, .45)], hp=160); [pan(s, f'wi{i}{k}', M, a + (e - a) * (k + .5) / 2, (e - a) / 2, F + .92, zh, 'win' if (i + k) % 3 else 'torn') for k in range(2)]
        else: [wing(s, f'fd{i}{k}', M, c + k * (e - a) / 4, (e - a) / 2 - .04, zh - F, F, k, (96, 78, 104)[i - 1] + 6 * k, 0, 'leaf2') for k in (-1, 1)]
    simpledeck(s, 'fl', o, F, 'paving', 4, 2, kind='fixed'); z = tile_roof(s, W, D, Z, P, 1.05, .1, 7, 2, 'tongwa', 'planks', None, 70); crest(s, 'cr', -W / 2, W / 2, z + .02, .55, .5); verge(s, 've', W, D, Z, P, 1.05, th)
    for i, (sx, y) in enumerate(((-1, -1.1), (1, -1.1), (-1, 2.0), (1, 2.0))): b = MB(); pillar(b, sx * bw / 2 * 1.02 if y < 0 else sx * bw * 1.5, y, F, Z + .9, .2); s.put(b, f'ip{i}', 'beam', 'wood', [box(sx * bw / 2 * 1.02 if y < 0 else sx * bw * 1.5, y, (F + Z) / 2 + .4, .18, .18, (Z - F) / 2 + .45)], inner=True, hp=700)
    # the altar: a table of stone before a screen, bronze vessels, cushions
    b = MB(); b.box((0, 1.2, F + .55), (3.6, 1.1, 1.1), 'wallstone', ch=.04, grain=0); b.box((0, 1.2, F + 1.14), (3.9, 1.3, .12), 'wallstone', ch=.03, grain=0); s.put(b, 'al', 'fixed', 'rock', [box(0, 1.2, F + .6, 1.9, .6, .6)], inner=True); b = MB(); b.box((0, 2.05, F + 1.75), (3.7, .1, 3.5), 'lack', ch=0, grain=2); [hn(b, 'leaf2', (x, 1.99, F + 1.75), .86, 3.2) for x in (-1.32, -.44, .44, 1.32)]; s.put(b, 'sc', 'panel', 'wood', [box(0, 2.05, F + 1.75, 1.85, .05, 1.75)], inner=True, hp=90)
    b = MB(); [b.lathe([(0, 0), (.09, 0), (.05, .06), (.04, .22), (.13, .3), (.12, .33), (0, .3)], 'brass', 12, M=T(x, 1.0, F + 1.2)) for x in (-1.2, 1.2)]; b.lathe([(0, 0), (.16, .02), (.26, .14), (.28, .26), (.23, .32), (.22, .3), (0, .24)], 'brass', 16, M=T(0, 1.0, F + 1.2)); s.put(b, 've_', 'panel', 'glass', [box(0, 1.0, F + 1.36, 1.3, .15, .18)], inner=True, ghost=True, hp=8)
    b = MB(); [pillow(b, x - .3, x + .3, y - .3, y + .3, F + .01, .16, seed=i, mat='kangasb' if i % 2 else 'kangas', n=4) for i, (x, y) in enumerate(((-1.6, -.4), (0, -.5), (1.5, -.4), (.8, -1.7), (-.9, -1.8)))]; s.put(b, 'cu', 'panel', 'wood', [box(0, -.8, F + .06, 1.6, .9, .06)], inner=True, ghost=True, hp=10)
    for sx in (-1, 1): goods(s, f'gx{sx}', [('sack', sx * 7.4, y1 - .6, F, 1), ('sack', sx * 7.0, y1 - .5, F, 3), ('crate', sx * 7.5, y1 - 1.5, F, 5)]); bench(s, f'be{sx}', sx * 7.0, -1.0, F, 1.6, 90, mat='lack'); lantern(s, sx * 4.6, -.4, F + 3.0, 'lamp' if sx < 0 else 'lamp2')
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'wallstone')] + steps(b, sides(W, D)[0], o.u('s', 0), 3 * bw - .6, F, 5, 'wallstone', run=.32) + sum((steps(b, sides(W, D)[2], o.u('n', x), w + .5, F, 5, 'wallstone', run=.32) for x, w, _ in back), []); s.put(b, 'base', 'fixed', 'rock', B); s.mark('door', 0, -D / 2 - 2.6, 0); return s
def eaves(b, n, R, z, h, mat='wallbrick', lip=.3):
    """A narrow roof round a tower: three courses of brick stepping out, tiles above."""
    for k, (r, dz) in enumerate(((R + .1, 0), (R + .22, .12), (R + lip + .06, .24))): b.lathe([(R - .15, z + dz), (r, z + dz), (r, z + dz + .11), (R - .15, z + dz + .11)], mat, n, M=T(rz=180 / n), smooth=False)
    b.lathe([(R + lip + .16, z + .34), (R + lip + .16, z + .41), (R - .12, z + .41 + h), (R - .15, z + .34)], 'tongwa', n, M=T(rz=180 / n), smooth=False)
def pagodi():
    """The pagoda: eight sides, seven storeys of brick, twenty-four metres. One can go into its foot: two doors, and slits to look out of."""
    s = Set('pagodi'); n = 8; R = 4.1; th = 1.15; F = .7; b = MB(); a = R * math.cos(math.pi / n)
    # base
    for r, z0, z1 in ((R + 1.5, -.9, .35), (R + 1.0, .3, F)): b.lathe([(0, z0), (r, z0), (r, z1), (0, z1)], 'wallstone', n, M=T(rz=180 / n), smooth=False)
    q = 1.5 * R; B = [mbox(T(rz=45 * k), (0, 0, F / 2 - .3), (R + .92, (R + .92) * .414, F / 2 + .3)) for k in range(4)]; s.put(b, 'base', 'fixed', 'rock', B)
    # the room in the foot: every second side has an opening
    for k in range(n):
        M = T(rz=45 * k) @ T(0, -a, 0); L = 2 * R * math.sin(math.pi / n); w = .6 if k % 4 == 0 else .22 if k % 2 else .3; hole = [(L / 2 - w, L / 2 + w, *((F, F + 2.3) if k % 4 == 0 else (F + 1.1, F + 1.95)))]
        mpanel(s, f'w{k}', M @ T(-L / 2, th / 2, 0), 0, L, F - .1, F + 4.1, hole, 'wallbrick', 'whitel', th, seed=k, mat='brick', hp=900, core='wallbrick')
    b = MB(); b.lathe([(0, F), (R - .3, F), (R - .3, F + .02), (0, F + .02)], 'paving', n, M=T(rz=180 / n), smooth=False); s.put(b, 'fl', 'fixed', 'rock', [box(0, 0, F - .1, R - 1, R - 1, .11)], inner=True); b = MB(); b.lathe([(R - th - .1, F + 3.55), (R - th - .1, F + 3.7), (0, F + 3.75), (0, F + 3.6)][::-1], 'planks', n, M=T(rz=180 / n), smooth=False); s.put(b, 'ce', 'fixed', 'wood', [box(0, 0, F + 3.7, R - 1.1, R - 1.1, .1)], inner=True)
    # the solid storeys above, each a little narrower
    z = F + 4.0; r = R; b = MB(); B = []; eaves(b, n, r, z - .2, .28)
    for k in range(6):
        r *= .905; h = 2.75 - .17 * k; z0 = z + .3; b.lathe([(0, z0 - .4), (r + .16, z0 - .4), (r + .16, z0 - .05), (r, z0), (r, z0 + h - .5), (0, z0 + h - .5)], 'wallbrick', n, M=T(rz=180 / n), smooth=False); [mb_window(b, T(rz=45 * j) @ T(0, -r * math.cos(math.pi / n) - .012, z0 + (h - .5) * .5), r * .36, (h - .5) * .56, j % 2 == k % 2) for j in range(n)]; eaves(b, n, r, z0 + h - .62, .24, lip=.26); B += [mbox(T(rz=45 * j), (0, 0, z0 + h / 2 - .35), (r * .92, r * .38, h / 2)) for j in range(4)]; z = z0 + h - .3
    t = z + .35; b.lathe([(r + .2, t - .3), (r * .5, t + .45), (.42, t + .95), (0, t + .95)], 'tongwa', n, M=T(rz=180 / n), smooth=False); b.lathe([(0, t + .8), (.5, t + .85), (.55, t + 1.0), (.3, t + 1.1), (.44, t + 1.35), (.5, t + 1.55), (.34, t + 1.8), (.14, t + 1.95), (.2, t + 2.15), (.12, t + 2.4), (.05, t + 2.9), (0, t + 3.0)], 'wallstone', 12); s.put(b, 'up', 'fixed', 'brick', B); lantern(s, 0, 0, F + 2.6); s.mark('door', 0, -R - 2.6, 0); return s
def mb_window(b, M, w, h, door):
    """Blind window of brick, an arch of dark shadow in a stone frame."""
    w = min(w, .9); f = [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h * .25), (0, 0, h / 2), (-w / 2, 0, h * .25)]; b.add(f, [(0, 1, 2, 3, 4)], [[(x, z) for x, _, z in f]], 'tunnelstone' if door else 'whitel', False, M)
    for p, q in zip(f, f[1:] + f[:1]): d = math.dist(p, q); A = math.degrees(math.atan2(q[2] - p[2], q[0] - p[0])); b.box(((p[0] + q[0]) / 2, -.01, (p[2] + q[2]) / 2), (d + .08, .07, .09), 'wallstone', (0, -A, 0), ch=0, grain=0, M=M)
def stupa(name, k, H, R, n, seed):
    """Grave of an abbot: a foot of stone, one to three storeys of brick with narrow roofs, a stone jewel on top."""
    b = MB(); z = 0; q = random.Random(seed); rz = 180 / n; b.lathe([(0, -.4), (R * 1.35, -.4), (R * 1.35, H * .05), (R * 1.18, H * .06), (R * 1.18, H * .11), (0, H * .11)], 'wallstone', n, M=T(rz=rz), smooth=False); z = H * .11; r = R
    for i in range(k):
        h = H * .62 / k * (1.18 - .18 * i); b.lathe([(0, z), (r, z), (r, z + h * .74), (0, z + h * .74)], 'wallbrick', n, M=T(rz=rz), smooth=False); i or mb_window(b, T(0, -r * math.cos(math.pi / n) - .012, z + h * .38), r * .8, h * .5, True); eaves(b, n, r, z + h * .66, h * .12, lip=.1 + .06 * R); z += h; r *= .8
    b.lathe([(0, z - .05), (r * 1.1, z - .02), (r * .95, z + H * .06), (r * .5, z + H * .1), (r * .72, z + H * .15), (r * .6, z + H * .2), (r * .2, z + H * .25), (0, z + H * .27)], 'wallstone', 10); return ONE_(name, b, 'rock', [box(0, 0, H * .3, R * .92, R * .92, H * .3 + .1), box(0, 0, H * .72, R * .6, R * .6, H * .2)], kind='fixed')
def stupa_a(): return stupa('stupa_a', 2, 4.2, .92, 6, 1)
def stupa_b(): return stupa('stupa_b', 3, 5.6, 1.05, 4, 2)
def stupa_c(): return stupa('stupa_c', 1, 2.7, .78, 8, 3)
def paifang():
    """Gate of honour before the stairs: four pillars of stone, beams, three little roofs."""
    s = Set('paifang'); b = MB(); B = []; X = (-3.7, -1.55, 1.55, 3.7); Hh = (3.3, 4.5, 4.5, 3.3)
    for x, h in zip(X, Hh): b.box((x, 0, h / 2 - .2), (.42, .42, h + .4), 'wallstone', ch=.03, grain=2); B.append(box(x, 0, h / 2, .21, .21, h / 2)); [b.box((x, sy * .42, .45), (.3, .5, .95), 'wallstone', ch=.05, grain=2) for sy in (-1, 1)]; B.append(box(x, 0, .45, .15, .66, .47))
    s.put(b, 'p', 'fixed', 'rock', B); b = MB(); B = []
    for x0, x1, z, k in ((-3.7, -1.55, 3.0, 'beam2'), (-1.55, 1.55, 4.1, 'beam'), (1.55, 3.7, 3.0, 'beam2')): c, w = (x0 + x1) / 2, x1 - x0; b.box((c, 0, z), (w + .3, .3, .42), 'lack', ch=0, grain=0); [hn(b, k, (0, -.155, 0), w - .3, .36, T(c, 0, z, rz=r)) for r in (0, 180)]; b.box((c, 0, z - .5), (w, .16, .16), 'lack', ch=0, grain=0); B.append(box(c, 0, z - .1, w / 2, .15, .5)); b.box((c, 0, z + .3), (w + .5, .5, .16), 'planks', ch=0, grain=0); cope(b, c - w / 2 - .45, c + w / 2 + .45, z + .4, None, .75)
    s.put(b, 'l', 'beam', 'wood', B, hp=420); return s
def kello_ting():
    """The great bell hanging in its frame, to be put under a pavilion."""
    b = MB(); [b.box((sx * .95, 0, 1.0), (.2, .24, 2.1), 'lack', ch=.01, grain=2) for sx in (-1, 1)]; b.box((0, 0, 2.05), (2.3, .26, .24), 'lack', ch=.01, grain=0); b.lathe([(.56, 0), (.6, .03), (.56, .16), (.5, .5), (.46, .85), (.36, 1.08), (.16, 1.18), (0, 1.19)], 'brass', 20, M=T(0, 0, .55)); b.lathe([(.5, .02), (.45, .5), (.4, .85), (0, 1.1)][::-1], 'iron', 16, M=T(0, 0, .55)); [b.lathe([(.5 * k + .03, z), (.5 * k + .055, z + .02), (.5 * k + .03, z + .04)], 'brass', 20, M=T(0, 0, .55)) for z, k in ((.3, 1.05), (.7, .97))]; b.tube([(0, 0, 1.7), (0, 0, 1.95)], .05, 'iron', 8); return ONE_('temppelikello', b, 'steel', [box(0, 0, 1.15, .5, .5, .6), box(-.95, 0, 1.0, .1, .12, 1.05), box(.95, 0, 1.0, .1, .12, 1.05)], kind='fixed')
def suitsuke():
    """Bronze vessel for incense, on three feet, as high as a man."""
    b = MB(); [b.tube([(math.cos(a) * .52, math.sin(a) * .52, -.05), (math.cos(a) * .4, math.sin(a) * .4, .3), (math.cos(a) * .42, math.sin(a) * .42, .55)], .09, 'brass', 8) for a in (.5, 2.6, 4.7)]; b.lathe([(0, .45), (.4, .48), (.62, .68), (.68, .95), (.6, 1.12), (.66, 1.2), (.7, 1.26), (.6, 1.26), (.55, 1.12), (0, 1.02)], 'brass', 20); b.lathe([(0, 1.04), (.54, 1.1), (0, 1.16)], 'ash', 14); [b.tube([(sx * .62, 0, 1.1), (sx * .9, 0, 1.3), (sx * .86, 0, 1.6)], .045, 'brass', 8, caps=True) for sx in (-1, 1)]; b.lathe([(0, -.3), (.95, -.3), (.95, .02), (0, .02)], 'wallstone', 8, smooth=False); return ONE_('suitsuke', b, 'steel', [box(0, 0, .65, .55, .55, .62)], kind='fixed')
def treppe(name, run, rise, W):
    """Flight of stone stairs that lies on the ground, with a low wall on each side. Its foot is at the front."""
    s = Set(name, ground=False); b = MB(); n = round(rise / .17); d = run / n; h = rise / n; q = random.Random(n)
    for i in range(n):
        y = -run / 2 + d * i; x = -W / 2
        while x < W / 2 - .05: l = min(q.uniform(1.1, 1.9), W / 2 - x); l = W / 2 - x if W / 2 - x - l < .5 else l; b.box((x + l / 2, y + d / 2 + .06 + q.uniform(-.012, .012), h * i + h / 2 - .14 + q.uniform(-.008, .008)), (l - .012, d + .12, h + .28), 'wallstone', ch=0, grain=0); x += l
    s.put(b, 'st', 'fixed', 'rock', [box(0, 0, -.4, W / 2, .3, .1)], ghost=True); b = MB(); B = []; a = math.degrees(math.atan2(rise, run)); L = math.hypot(run, rise)
    for sx in (-1, 1): M = T(sx * (W / 2 + .2), 0, rise / 2, rx=a); b.box((0, 0, .02), (.4, L + .3, 1.3), 'wallbrick', ch=0, grain=1, M=M); b.box((0, 0, .72), (.5, L + .5, .14), 'wallstone', ch=.02, grain=1, M=M); B.append(mbox(M, (0, 0, .1), (.22, L / 2 + .15, .68))); [b.box((sx * (W / 2 + .2), y, z + .35), (.56, .56, 1.7), 'wallstone', ch=.03, grain=2) for y, z in ((-run / 2 - .2, 0), (run / 2 + .2, rise))]; B += [box(sx * (W / 2 + .2), y, z + .4, .27, .27, .8) for y, z in ((-run / 2 - .2, 0), (run / 2 + .2, rise))]
    s.put(b, 'w', 'fixed', 'brick', B); return s
def treppe_a(): return treppe('treppe_a', 10.0, 4.4, 6.8)
def treppe_b(): return treppe('treppe_b', 9.8, 4.8, 3.8)
def treppe_c(): return treppe('treppe_c', 8.8, 4.2, 5.2)
def laatat():
    """Eight by eight metres of old paving; at the rim slabs are missing, and there the grass grows."""
    s = Set('laatat', ground=False); b = MB(); q = random.Random(9); n = 8; h = .05
    for i in range(n):
        for j in range(n):
            e = min(i, j, n - 1 - i, n - 1 - j)
            if q.random() < (.42 if e == 0 else .12 if e == 1 else .03): continue
            x, y, z = i - n / 2, j - n / 2, h + q.uniform(-.012, .012); a = [q.uniform(-.014, .014) for _ in range(4)]; f = [(x + .012, y + .012, z + a[0]), (x + .988, y + .012, z + a[1]), (x + .988, y + .988, z + a[2]), (x + .012, y + .988, z + a[3])]; u = q.randint(0, 3); quad(b, f, 'paving', None, [(p[0] + u * .8, p[1] + u * 1.6) for p in f])
            for k in range(4): p, r = f[k], f[(k + 1) % 4]; quad(b, [(p[0], p[1], -.03), (r[0], r[1], -.03), r, p], 'paving')
    s.put(b, 'a', 'panel', 'rock', [box(0, 0, .01, 4, 4, .02)], ghost=True, hp=9000); return s
def tukimuuri(name, L, H, seed=0):
    """Wall that holds up a terrace: big squared stones below, a parapet of brick on top. Its foot is H under the terrace, whose height is 0 here; the earth lies behind it."""
    s = Set(name, ground=False); b = MB(); q = random.Random(seed); z = -H - .6; i = 0
    while z < -.02:
        h = min(q.uniform(.42, .58), -z); h = -z if -z - h < .2 else h; x = -L / 2 - (0 if i % 2 else .001); lean = .06 * -z
        while x < L / 2 - .02: l = min(q.uniform(.7, 1.3), L / 2 - x); l = L / 2 - x if L / 2 - x - l < .4 else l; o = q.uniform(-.03, .03); f = [(x, -.3 - lean - o, z), (x + l, -.3 - lean - o, z), (x + l, -.3 - lean - o + .06 * h, z + h), (x, -.3 - lean - o + .06 * h, z + h)]; quad(b, f, 'wallstone', None, [(x + i * .7, z), (x + l + i * .7, z), (x + l + i * .7, z + h), (x + i * .7, z + h)], 1.2); quad(b, [f[3], f[2], (x + l, .1, z + h), (x, .1, z + h)], 'wallstone', None, None, 9); x += l
        z += h; i += 1
    b.box((0, 0, .36), (L + .002, .42, .78), 'wallbrick', ch=0, grain=0); b.box((0, 0, .8), (L + .004, .56, .13), 'wallstone', ch=0, grain=0); s.put(b, 'a', 'fixed', 'brick', [box(0, -.05, -H / 2, L / 2, .36, H / 2 + .4), box(0, 0, .43, L / 2, .22, .44)]); return s
def tukimuuri_a(): return tukimuuri('tukimuuri_a', 4.0, 5.0, 1)
def tukimuuri_b(): return tukimuuri('tukimuuri_b', 2.0, 5.0, 2)
# ---------------------------------------------------------------- the coal pit
def girder(b, p, q, w=.24, mat='creosote'):
    M = along(p, q); b.box((math.dist(p, q) / 2, 0, 0), (math.dist(p, q), w, w), mat, ch=.012, grain=0, M=M)
def nostotorni():
    """The headframe over the shaft: four legs of timber, a landing half way up with a ladder, two wheels on top that one sees from everywhere."""
    s = Set('nostotorni'); H = 13.0; b = MB(); B = []; f = lambda sx, sy, z: (sx * (2.6 - 1.6 * z / H), sy * (2.6 - 1.6 * z / H), z)
    for sx in (-1, 1):
        for sy in (-1, 1): girder(b, f(sx, sy, -.3), f(sx, sy, H), .34); n = 5; B += [box(*(lambda p: (p[0], p[1], p[2]))(f(sx, sy, H * (k + .5) / n)), .24, .24, H / n / 2) for k in range(n)]
        girder(b, (sx * 1.0, 1.0, H - .4), (sx * 1.0, 8.6, -.3), .3); B += [box(sx * 1.0, 1.0 + 7.6 * (k + .5) / 6, (H - .4) * (1 - (k + .5) / 6), .17, .75, 1.15) for k in range(6)]
    for z in (3.4, 6.8, 10.0):
        for k in range(4): c = ((-1, -1), (1, -1), (1, 1), (-1, 1)); p, q = c[k], c[(k + 1) % 4]; girder(b, f(*p, z), f(*q, z), .22)
    for z0, z1 in ((3.4, 6.8), (6.8, 10.0), (10.0, 12.8)):
        for k in range(4): c = ((-1, -1), (1, -1), (1, 1), (-1, 1)); p, q = c[k], c[(k + 1) % 4]; girder(b, f(*p, z0), f(*q, z1), .15) if k % 2 else girder(b, f(*q, z0), f(*p, z1), .15)
    s.put(b, 'f', 'fixed', 'wood', B); b = MB(); [b.box((0, -1.75 + .29 * i, 6.95), (3.7, .27, .06), 'planks', ch=0, grain=0) for i in range(13) if not 1 < i < 5]; [b.box((-1.05, -1.75 + .29 * i, 6.95), (1.6, .27, .06), 'planks', ch=0, grain=0) for i in range(2, 5)]; s.put(b, 'd', 'fixed', 'wood', [box(0, .65, 6.92, 1.85, 1.3, .08), box(-1.05, -.85, 6.92, .8, .5, .08)])
    b = MB(); [b.box((0, -1.0 + .5 * i, H + .05), (2.6, .16, .2), 'creosote', ch=.01, grain=0) for i in range(5)]; girder(b, (0, -.2, H + .1), (0, -.2, H + 1.7), .2) if 0 else None
    for sx in (-1, 1):
        [girder(b, (sx * .75 + d, -1.0, H + .1), (sx * .75 + d, 0, H + 1.15), .14) for d in (-.3, .3)]; [girder(b, (sx * .75 + d, 1.0, H + .1), (sx * .75 + d, 0, H + 1.15), .14) for d in (-.3, .3)]; M = T(sx * .75, 0, H + 1.2, ry=90); ring = lambda r, w: b.tube([(r * math.cos(t / 20 * 6.2832), r * math.sin(t / 20 * 6.2832), 0) for t in range(21)], w, 'rust', 6, M=M); ring(1.12, .055); [b.tube([(0, 0, 0), (1.12 * math.cos(a), 1.12 * math.sin(a), 0)], .025, 'rust', 5, M=M) for a in (k * 1.0472 for k in range(6))]; b.tube([(sx * .75 - .35, 0, H + 1.2), (sx * .75 + .35, 0, H + 1.2)], .06, 'iron', 8)
        b.tube([(sx * .75, -1.12, H + 1.2), (sx * .75, -1.12, -.2)], .018, 'iron', 4); b.tube([(sx * .75, 1.0, H + 1.72), (sx * .75, 12.4, 2.6)], .018, 'iron', 4)
    s.put(b, 'w', 'fixed', 'steel', [box(0, 0, H + 1.1, 1.2, 1.1, 1.2)]); b = MB(); [b.box((sx * 1.35, -1.12, .45), (.12, 2.2, 1.0), 'planks', ch=0, grain=1) for sx in (-1, 1)]; [b.box((0, sy * 1.1 - 1.12, .45), (2.7, .12, 1.0), 'planks', ch=0, grain=0) for sy in (-1, 1)]; b.box((0, -1.12, -.08), (2.6, 2.1, .1), 'dark', ch=0); s.put(b, 'sh', 'fixed', 'wood', [box(0, -1.12, .4, 1.4, 1.15, .55)]); return s
def konehuone():
    """The engine house: a long room of grey brick with tall windows, the winding drum inside, and a chimney beside it."""
    s = town('konehuone'); W, D, F, Z, P = 10.4, 7.2, .3, 4.6, 30; o = Shell(s, W, D, .4, 1.8); x0, x1, y0, y1 = inner(o); K = dict(rev='wallbrick', frame='iron', kind='T', sill='trimstone', arch=.2); g = (F + 1.1, F + 3.1); w = {'s': [(-3.4, 1.2, *g, K), (3.4, 1.2, *g, K)], 'n': [(-3.4, 1.2, *g, K), (0, 1.2, *g, K)], 'e': [(0, 1.2, *g, K)], 'o': [(-1.6, 1.2, *g, K)]}; d = {'s': [(0, 2.2, 2.8)], 'n': [(3.4, 1.2, 2.2)], 'o': [(1.8, 1.1, 2.2)]}
    o.storey(0, F, Z, 'wallbrick', 'whitel', w, d, 3, core='wallbrick'); cdoor(s, 'ds', o.F['s'], o.u('s', 0), 2.2, 2.8, .4, F, 'planks', 96, double=True); cdoor(s, 'dn', o.F['n'], o.u('n', 3.4), 1.2, 2.2, .4, F, 'planks', 94); cdoor(s, 'do', o.F['o'], o.u('o', 1.8), 1.1, 2.2, .4, F, 'planks', 94)
    for dd, k in (('e', 1), ('o', 3)): gable2(s, 'g' + dd, sides(W, D)[k], D, Z, P, 'wallbrick', 'planks', .4, 4, (), make=mpanel, mat='brick', core='wallbrick', trim=None, seed=k)
    simpledeck(s, 'fl', o, F, 'paving', 3, 2, kind='fixed'); tile_roof(s, W, D, Z, P, .5, .3, 4, 2, 'tongwa', 'planks', None, 60)
    b = MB(); M = T(1.6, .7, F + 1.15, ry=90); b.lathe([(0, -1.1), (.95, -1.1), (.95, -1.0), (.62, -1.0), (.62, 1.0), (.95, 1.0), (.95, 1.1), (0, 1.1)], 'iron', 22, M=M); [b.lathe([(.62, z), (.66, z + .03), (.62, z + .06)], 'rust', 18, M=M) for z in [-.95 + .075 * i for i in range(24)]]; b.box((1.6, .7, F + .1), (3.0, 1.8, .3), 'wallstone', ch=.02); [b.box((1.6 + sx * 1.35, .7, F + .65), (.18, .5, 1.1), 'iron', ch=.01, grain=2) for sx in (-1, 1)]; M = T(3.35, .7, F + 1.15, ry=90); b.tube([(1.2 * math.cos(t / 20 * 6.2832), 1.2 * math.sin(t / 20 * 6.2832), 0) for t in range(21)], .07, 'iron', 6, M=M); [b.tube([(0, 0, 0), (1.2 * math.cos(a), 1.2 * math.sin(a), 0)], .035, 'iron', 5, M=M) for a in (k * 1.0472 for k in range(6))]; s.put(b, 'dr', 'fixed', 'steel', [box(1.6, .7, F + 1.05, 1.15, .95, 1.05), box(3.35, .7, F + 1.15, .1, 1.2, 1.2)], inner=True)
    b = MB(); b.lathe([(0, -1.5), (.75, -1.5), (.8, -1.4), (.8, 1.4), (.75, 1.5), (0, 1.5)], 'rust', 18, M=T(-2.9, .9, F + .95, rx=90)); b.box((-2.9, .9, F + .2), (1.5, 2.9, .5), 'wallbrick', ch=0); b.tube([(-2.9, 1.9, F + 1.6), (-2.9, 1.9, F + 3.0), (-2.9, D / 2 + .7, F + 3.4)], .16, 'rust', 10); s.put(b, 'bo', 'fixed', 'steel', [box(-2.9, .9, F + .9, .8, 1.5, .95)], inner=True); goods(s, 'g', [('crate', x1 - .6, y0 + .6, F, 1), ('sack', x0 + .5, y0 + .7, F, 2)]); bulb(s, 0, 0, F + 3.4, 'lamp')
    b = MB(); X, Y, Hc = -2.9, D / 2 + 1.7, 15.5; [b.lathe([(0, z0), (r0, z0), (r1, z1), (0, z1)], 'wallbrick', 10, M=T(X, Y, 0), smooth=False) for z0, z1, r0, r1 in ((-.6, 1.6, 1.15, 1.12), (1.6, Hc, .92, .58))]; b.lathe([(.5, Hc - .1), (.74, Hc - .1), (.76, Hc + .22), (.5, Hc + .22)], 'wallbrick', 10, M=T(X, Y, 0), smooth=False); b.lathe([(0, Hc + .05), (.52, Hc + .05)], 'dark', 10, M=T(X, Y, 0)); [b.lathe([(r, z), (r + .03, z), (r + .03, z + .07), (r, z + .07)], 'rust', 12, M=T(X, Y, 0)) for z, r in ((4.5, .86), (8.0, .78), (11.5, .7))]; s.put(b, 'ch', 'fixed', 'brick', [box(X, Y, .5, 1.05, 1.05, 1.1), box(X, Y, 5, .8, .8, 3.5), box(X, Y, 12, .62, .62, 3.6)])
    b = MB(); s.put_ = None; B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'wallstone')] + steps(b, sides(W, D)[0], o.u('s', 0), 3.0, F, 2, 'wallstone', run=.34) + steps(b, sides(W, D)[2], o.u('n', 3.4), 1.8, F, 2, 'wallstone', run=.34) + steps(b, sides(W, D)[3], o.u('o', 1.8), 1.7, F, 2, 'wallstone', run=.34); s.put(b, 'base', 'fixed', 'rock', B); s.mark('door', 0, -D / 2 - 1.8, 0); return s
def lastaus():
    """The loading stage: a bunker on legs of timber, under which the little waggons are filled, with a shoot and a stair behind."""
    s = Set('lastaus'); b = MB(); B = []; H = 3.0
    for x in (-2.3, 0, 2.3):
        for y in (-1.6, 1.6): girder(b, (x, y, -.3), (x, y, H), .3); B.append(box(x, y, H / 2, .15, .15, H / 2))
        girder(b, (x, -1.9, H + .1), (x, 1.9, H + .1), .26); girder(b, (x, -1.6, .5), (x, 1.6, H - .2), .14) if x else None
    for y in (-1.6, 1.6): girder(b, (-2.7, y, H - .15), (2.7, y, H - .15), .24)
    s.put(b, 'l', 'fixed', 'wood', B); b = MB(); t = 2.5
    for sy in (-1, 1): [b.box((0, sy * (1.0 + .72 * i / 8), H + .3 + .26 * i), (5.2, .07, .25), 'planks', ch=0, grain=0) for i in range(9)]; [girder(b, (x, sy * 1.02, H + .1), (x, sy * 1.82, H + t + .1), .14) for x in (-2.5, 0, 2.5)]
    for sx in (-1, 1): [b.box((sx * 2.6, 0, H + .3 + .26 * i), (.07, 2 * (1.0 + .72 * i / 8), .25), 'planks', ch=0, grain=1) for i in range(9)]
    b.box((0, 0, H + .22), (5.2, 2.2, .08), 'planks', ch=0, grain=0); grid(b, -2.5, 2.5, -1.7, 1.7, lambda x, y: H + 1.9 + .55 * max(0, 1 - (x / 2.6) ** 2 - (y / 1.8) ** 2) + .1 * nz(x * 3, y * 3), 'coal', 12, 9); s.put(b, 'b', 'fixed', 'wood', [box(0, 0, H + 1.2, 2.65, 1.5, 1.2)])
    b = MB(); [b.box((x, 0, H - .1), (.9, 1.0, .5), 'rust', ch=.01) for x in (-1.15, 1.15)]; s.put(b, 'c', 'fixed', 'steel', [box(x, 0, H - .1, .45, .5, .25) for x in (-1.15, 1.15)]); return s
def kaivostuki():
    """One set of the timbering in a gallery: two posts and a cap, boards behind."""
    s = Set('kaivostuki', ground=False); b = MB(); q = random.Random(4); [b.tube([(sx * 1.32, q.uniform(-.04, .04), -.1), (sx * 1.16, q.uniform(-.04, .04), 2.3)], .11, 'oldlog', 8, True) for sx in (-1, 1)]; b.tube([(-1.36, 0, 2.38), (1.36, .03, 2.36)], .12, 'oldlog', 8, True); [b.box((x, 0, 2.52), (.24, 1.5, .04), 'planks', (0, q.uniform(-3, 3), q.uniform(-4, 4)), ch=0, grain=1) for x in (-.75, -.25, .3, .8)]; s.put(b, 'a', 'fixed', 'wood', [box(sx * 1.25, 0, 1.15, .1, .1, 1.2) for sx in (-1, 1)] + [box(0, 0, 2.42, 1.3, .12, .12)]); return s
def kaivossuu():
    """Mouth of a gallery: heavy timbers and a wall of squared stone that holds the hillside back."""
    s = Set('kaivossuu', ground=False); b = MB(); B = []
    for sx in (-1, 1): b.box((sx * 1.55, 0, 1.2), (.34, .36, 3.0), 'creosote', ch=.015, grain=2); B.append(box(sx * 1.55, 0, 1.2, .17, .18, 1.5)); [b.box((sx * (2.55 + .05 * (i % 2)), .1, -.05 + .42 * i), (1.7 - .1 * (i % 2), .7, .41), 'wallstone', ch=.02, grain=0) for i in range(8 - 1)]; B.append(box(sx * 2.55, .1, 1.2, .85, .35, 1.6))
    b.box((0, 0, 2.86), (4.4, .4, .36), 'creosote', ch=.015, grain=0); [b.box((0, .12, 3.18 + .27 * i), (5.6 - .9 * i, .12, .26), 'planks', ch=0, grain=0) for i in range(2)]; B.append(box(0, .05, 3.05, 2.3, .22, .42)); s.put(b, 'a', 'fixed', 'wood', B); return s
RT2 = .17
def kapearata():
    """Four metres of the narrow railway: thin sleepers, light rails."""
    s = Set('kapearata', ground=False); b = MB(); q = random.Random(2); [b.box((-2 + .33 + .667 * i, q.uniform(-.03, .03), .03), (.16, 1.05, .1), 'creosote', (0, 0, q.uniform(-3, 3)), ch=0, grain=1) for i in range(6)]
    for sy in (-1, 1): b.box((0, sy * .31, .125), (4.02, .035, .09), 'rust', ch=0, grain=0); b.box((0, sy * .31, RT2 - .012), (4.02, .05, .025), 'steel', ch=0, grain=0)
    s.put(b, 'a', 'panel', 'steel', [box(0, 0, .05, 2, .5, .05)], ghost=True, hp=900); return s
def tub(b, M=None, full=True, seed=0):
    f = lambda z: (.62 + .12 * z, .40 + .14 * z)
    for sg in (-1, 1): a0, c0 = f(0); a1, c1 = f(.75); z0, z1 = .42, 1.12; quad(b, [(-a0, sg * c0, z0), (a0, sg * c0, z0), (a1, sg * c1, z1), (-a1, sg * c1, z1)][::-sg], 'rust', M); quad(b, [(sg * a0, -c0, z0), (sg * a0, c0, z0), (sg * a1, c1, z1), (sg * a1, -c1, z1)][::sg], 'rust', M); quad(b, [(-a0 + .02, sg * (c0 - .02), z0), (a0 - .02, sg * (c0 - .02), z0), (a1 - .02, sg * (c1 - .02), z1), (-a1 + .02, sg * (c1 - .02), z1)][::sg], 'iron', M); quad(b, [(sg * (a0 - .02), -c0, z0), (sg * (a0 - .02), c0, z0), (sg * (a1 - .02), c1, z1), (sg * (a1 - .02), -c1, z1)][::-sg], 'iron', M); b.box((0, sg * c1, z1), (2 * a1 + .06, .05, .05), 'iron', ch=0, grain=0, M=M); b.box((sg * a1, 0, z1), (.05, 2 * c1, .05), 'iron', ch=0, grain=1, M=M); b.box((0, sg * .3, .36), (1.5, .08, .12), 'iron', ch=0, grain=0, M=M); [b.lathe([(0, -.04), (.17, -.04), (.17, .02), (.2, .02), (.2, .045), (0, .045)], 'iron', 12, M=(M or I4) @ T(x, sg * .33, .2 + RT2 - .17 + .17, rx=90 * sg)) for x in (-.42, .42)]
    b.box((0, 0, .42), (1.2, .8, .04), 'iron', ch=0, M=M); full and grid(b, -.68, .68, -.45, .45, lambda x, y: .98 + .22 * max(0, 1 - (x / .7) ** 2 - (y / .5) ** 2) + .05 * nz(x * 9 + seed, y * 9), 'coal', 9, 6, M=M)
def kippo_a(): s = Set('kippo_a', ground=False); b = MB(); tub(b, full=True); s.put(b, 'a', 'fixed', 'steel', [box(0, 0, .72, .72, .5, .5)]); return s
def kippo_b():
    """The same, tipped over beside the track with its coal spilt."""
    s = Set('kippo_b'); b = MB(); M = T(0, 0, .5, rx=98) @ T(0, 0, -.45); tub(b, M, False); grid(b, -1.0, 1.0, -2.0, -.3, lambda x, y: .42 * max(0, 1 - (x / 1.0) ** 2 - ((y + 1.0) / .95) ** 2) - .06 + .05 * nz(x * 7, y * 7), 'coal', 9, 8); s.put(b, 'a', 'fixed', 'steel', [mbox(M, (0, 0, .72), (.72, .5, .5)), box(0, -1.0, .08, .6, .5, .12)]); return s
def hiilikasa():
    """Heap of coal as high as a man's chest, with shovels in it."""
    s = Set('hiilikasa'); b = MB(); grid(b, -2.5, 2.5, -1.9, 1.9, lambda x, y: (lambda r: 1.35 * max(0, 1 - r) + .10 * nz(x * 3 + 2, y * 3) * max(0, 1.1 - r) - 1.2 * max(0, r - .9) - .05)(math.hypot(x / 2.2, y / 1.6)), 'coal', 18, 14); q = random.Random(7); [rock(b, (q.uniform(-2.2, 2.2), q.uniform(-1.6, 1.6), .06), q.uniform(.08, .17), i, mat='coal', seg=6, rings=4) for i in range(12)]; [b.tube([(x, y, .5), (x + .3, y - .4, 1.75)], .02, 'oldlog', 6) for x, y in ((.6, -.7), (-.8, -.6))]; s.put(b, 'a', 'fixed', 'rock', [box(0, 0, .3, 1.55, 1.05, .32), box(0, 0, .75, .9, .6, .35)]); return s
def vinssi():
    """The winch that pulled the waggons up the slope."""
    b = MB(); [b.box((0, sy * .62, .32), (2.2, .2, .22), 'creosote', ch=.01, grain=0) for sy in (-1, 1)]; [b.box((x, 0, .1), (.22, 1.7, .22), 'creosote', ch=.01, grain=1) for x in (-.8, .8)]; b.lathe([(0, -.5), (.42, -.5), (.42, -.45), (.22, -.45), (.22, .45), (.42, .45), (.42, .5), (0, .5)], 'iron', 16, M=T(0, 0, .82, rx=90)); [b.lathe([(.22, z), (.25, z + .025), (.22, z + .05)], 'rust', 14, M=T(0, 0, .82, rx=90)) for z in [-.42 + .06 * i for i in range(14)]]; [b.box((0, sy * .62, .62), (.16, .1, .6), 'iron', ch=0, grain=2) for sy in (-1, 1)]; b.tube([(0, .7, .82), (0, .95, .82), (.4, .95, .82), (.4, 1.25, .82)], .025, 'iron', 6); return ONE_('vinssi', b, 'steel', [box(0, 0, .55, .95, .7, .6)], kind='fixed')
if __name__ == '__main__': main('shanmen', [paahalli, pagodi, stupa_a, stupa_b, stupa_c, paifang, kello_ting, suitsuke, treppe_a, treppe_b, treppe_c, laatat, tukimuuri_a, tukimuuri_b, nostotorni, konehuone, lastaus, kaivostuki, kaivossuu, kapearata, kippo_a, kippo_b, hiilikasa, vinssi])
