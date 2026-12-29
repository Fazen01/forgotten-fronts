"""The Marble Mountain: blocks of marble, the quarry crane, sledge, slabs, rails, terrace walls, fountain, wayside chapel, charcoal kiln (pack apuane); railway viaduct, marble saw mill, houses and church of San Rocco (packs of their own).
Run: FF_SUMMER=1 tools/blender/build.sh apuane.py apuane viadotto segheria casa_a casa_b casa_t pieve"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eifel import *
import cangku as ck
from teras import strut, along
from kitcity import rail, ybox, inwall, moulding, quoins, dogleg, bell
from polder44 import reling
def caps(b, S, W, z0, z1, th, mats, ds='sn'):
    """The ends of the two long walls, which a wall by itself leaves open."""
    for d in ds:
        for x, sg in ((0, 1), (W, -1)):
            for m, c, e in (mats(z0, z1) if callable(mats) else [(mats, z0, z1)]): P = [(x, th, c), (x, 0, c), (x, 0, e), (x, th, e)][::sg]; quad(b, P, m, S[d], [(p[1], p[2]) for p in P], 1.6)
SW = dict(style='none', sill='marmof', rev='whitel', frame='greentrim', deep=.14)
# ------------------------------------------------------------------ blocks of marble
def marble(b, c, d, seed=0, rz=0, M=None, top='marmof'):
    """One sawn block with the halves of drill holes along an edge and a corner knocked off."""
    q = random.Random(seed); w, l, h = d; A = (M or I4) @ T(*c, rz=rz); b.box((0, 0, 0), d, 'marmoc', ch=.035, M=A); quad(b, [(-w / 2 + .03, -l / 2 + .03, h / 2 + .004), (w / 2 - .03, -l / 2 + .03, h / 2 + .004), (w / 2 - .03, l / 2 - .03, h / 2 + .004), (-w / 2 + .03, l / 2 - .03, h / 2 + .004)], top, A, cell=1.0)
    n = int(w / .32)
    for i in range(n):
        if q.random() < .75: x = -w / 2 + .2 + i * (w - .4) / max(1, n - 1); b.box((x, -l / 2 - .003, h * .2), (.05, .02, h * .55), 'marmor', M=A)
def bearers(b, w, l, z=0): [b.box((x, 0, z + .06), (.2, l + .3, .13), 'oldcut', (0, 0, x * 3)) for x in (-w * .32, w * .32)]
def blocco(name, parts, box_):
    s = Set(name); b = MB(); bearers(b, parts[0][1][0], parts[0][1][1])
    for i, (c, d, rz) in enumerate(parts): marble(b, c, d, i + len(name) + int(c[2] * 10), rz)
    s.put(b, 'b', 'fixed', 'stone', box_); return s
def blocco_a(): return blocco('blocco_a', [((0, 0, .8), (2.9, 1.6, 1.36), 0)], [box(0, 0, .75, 1.45, .8, .75)])
def blocco_b(): return blocco('blocco_b', [((0, 0, .78), (3.0, 1.95, 1.30), 0), ((.12, -.05, 2.12), (2.6, 1.7, 1.22), 4)], [box(0, 0, .72, 1.5, .98, .72), box(.12, -.05, 2.08, 1.3, .85, .66, 0)])
def blocco_c(): return blocco('blocco_c', [((0, 0, 1.22), (4.2, 2.2, 2.2), 0)], [box(0, 0, 1.16, 2.1, 1.1, 1.16)])
def lastre():
    """Slabs leaning on a rack of beams: cover one can look past."""
    s = Set('lastre'); b = MB(); B = []; q = random.Random(4)
    for x in (-1.3, 1.3): b.box((x, 0, .09), (.18, 2.3, .18), 'oldcut'); b.box((x, 0, 1.0), (.14, .16, 1.9), 'oldcut'); [strut(b, (x, sg * 1.0, .15), (x, 0, 1.5), .09, .11, 'oldcut') for sg in (-1, 1)]
    b.box((0, 0, 1.9), (3.0, .14, .14), 'oldcut'); n = 0
    for sg in (-1, 1):
        for k in range(4 if sg > 0 else 3):
            w, h = 2.9 + q.uniform(-.25, .2), 1.65 + q.uniform(-.1, .12); A = T(q.uniform(-.08, .08), sg * (.24 + k * .10), .19) @ T(rx=sg * 9); b.box((0, 0, h / 2), (w, .055, h), 'marmof' if n % 3 else 'marmoc', M=A); n += 1
        B.append(box(0, sg * .42, .95, 1.45, .28, .9))
    s.put(b, 'l', 'fixed', 'stone', B); return s
def lizza():
    """The sledge on which blocks went down: two runners of oak, a block, ropes as thick as an arm."""
    s = Set('lizza'); b = MB(); [b.tube([(-2.3, y, .5), (-2.0, y, .2), (-1.7, y, .16), (2.2, y, .16)], .15, 'oldlog', 9) for y in (-.72, .72)]; [b.box((x, 0, .36), (.2, 1.9, .16), 'oldcut') for x in (-1.3, 0, 1.4)]; marble(b, (.05, 0, 1.25), (3.0, 1.75, 1.6), 31)
    for x in (-.8, .9): b.tube([(x, -.94, .35), (x, -.93, 1.9), (x + .05, -.8, 2.08), (x + .05, .8, 2.08), (x, .93, 1.9), (x, .94, .35)], .035, 'burlap', 6)
    b.tube([(1.55, 0, .5), (2.4, .15, .28), (3.4, .1, .06), (4.6, -.35, .05)], .035, 'burlap', 6); [b.box((-3.2 + i * 1.7, 0, .05), (.17, 2.6, .12), 'oldlog', (0, 0, (i % 3 - 1) * 3)) for i in range(5)]
    s.put(b, 'l', 'fixed', 'stone', [box(.05, 0, 1.04, 1.5, .9, 1.02), box(0, 0, .2, 2.2, .85, .2)]); return s
def track(b, L, seed=0):
    n = round(L / .68); q = random.Random(seed); [b.box((q.uniform(-.03, .03), -L / 2 + (i + .5) * L / n, .03), (1.75 + q.uniform(-.1, .1), .2, .12), 'creosote', (0, 0, q.uniform(-2, 2))) for i in range(n)]
    for sx in (-1, 1): b.box((sx * .5, 0, .115), (.11, L, .02), 'rust'); b.box((sx * .5, 0, .16), (.03, L, .08), 'rust'); b.box((sx * .5, 0, .205), (.06, L, .03), 'steel')
def binario(): s = Set('binario'); b = MB(); track(b, 6.0, 3); s.put(b, 'r', 'fixed', 'steel', [box(0, 0, -.05, .85, 3.0, .1)]); return s
def carrello():
    """Flat wagon with a block on it."""
    s = Set('carrello'); b = MB(); b.box((0, 0, .72), (1.7, 3.6, .16), 'oldcut', grain=1); [b.box((sx * .55, 0, .58), (.12, 3.5, .18), 'iron') for sx in (-1, 1)]
    for y in (-1.15, 1.15): [b.lathe([(0, -.06), (.31, -.06), (.31, .02), (.36, .02), (.36, .06), (0, .06)], 'iron', 16, M=T(sx * .5, y, .54, ry=90 * sx)) for sx in (-1, 1)]; b.tube([(-.6, y, .54), (.6, y, .54)], .05, 'iron', 8)
    [b.lathe([(0, 0), (.13, 0), (.13, .12), (.06, .12), (.06, .25), (0, .25)], 'iron', 10, M=T(0, sg * 1.8, .72, rx=-90 * sg)) for sg in (-1, 1)]; marble(b, (0, .05, 1.52), (1.6, 2.7, 1.4), 8); s.put(b, 'c', 'fixed', 'stone', [box(0, .05, 1.5, .8, 1.35, .72), box(0, 0, .5, .8, 1.8, .32)]); return s
def derrick():
    """Quarry crane: a mast held by wires, a boom, a block hanging in the air, the winch behind it. One sees it from everywhere."""
    s = Set('derrick'); H, L = 14.5, 11.5; b = MB(); b.box((0, 0, .2), (1.8, 1.8, .4), 'oldcut', ch=.02); q = lambda z: .24 - .1 * z / H; tip = (0, -L * math.cos(rad(42)), 1.6 + L * math.sin(rad(42)))
    b.tube([(0, 0, .3), (0, 0, H)], [.24, .14], 'oldlog', 12); [b.lathe([(q(z) + .01, z - .1), (q(z) + .05, z - .08), (q(z) + .05, z + .08), (q(z) + .01, z + .1)], 'iron', 12) for z in (1.4, 5, 9, H - .4)]
    b.tube([(0, -.3, 1.6), tip], [.2, .13], 'oldlog', 10); [b.tube([(sx * .07, 0, H - .3), (tip[0] + sx * .07, tip[1], tip[2])], .018, 'iron', 5, caps=False) for sx in (-1, 1)]; b.tube([(0, .1, H - .4), (0, 6.0, 1.0)], .016, 'iron', 5, caps=False)
    [b.tube([(0, 0, H - .1), (11 * math.cos(a), 11 * math.sin(a), .1)], .016, 'iron', 4, caps=False) for a in (rad(35), rad(145), rad(200), rad(-20))]; hz = 3.9; [b.tube([(tip[0], tip[1] + d, tip[2]), (tip[0], tip[1] + d, hz + 1.7)], .014, 'iron', 4, caps=False) for d in (-.06, .06)]; b.box((tip[0], tip[1], hz + 1.55), (.2, .14, .4), 'iron')
    [b.tube([(0, tip[1], hz + 1.4), (sx * 1.0, tip[1], hz + .5)], .02, 'iron', 5) for sx in (-1, 1)]; marble(b, (0, tip[1], hz - .1), (2.2, 1.4, 1.2), 17, 6); B = [box(0, 0, .2, .9, .9, .2), box(0, 0, H / 2, .2, .2, H / 2), box(0, tip[1], hz - .1, 1.1, .7, .6)]
    W = T(0, 6.4); [b.box((sx * .75, 0, .55), (.1, 1.9, .9), 'oldcut', M=W) for sx in (-1, 1)]; b.lathe([(.5, -.66), (.5, -.6), (.28, -.58), (.28, .58), (.5, .6), (.5, .66)], 'iron', 18, M=W @ T(0, -.3, .95, ry=90)); b.lathe([(.3, -.5), (.34, 0), (.3, .5)], 'burlap', 16, M=W @ T(0, -.3, .95, ry=90)); b.lathe([(.62, .7), (.62, .8), (.5, .8), (.5, .7)], 'rust', 24, M=W @ T(0, -.3, .95, ry=90)); b.box((0, .75, .7), (1.0, .8, 1.1), 'greentrim', ch=.03, M=W); b.tube([(.3, .75, 1.2), (.3, .75, 2.1)], .06, 'rust', 8, M=W)
    B.append(box(0, 6.4, .65, .85, 1.1, .65)); s.put(b, 'd', 'fixed', 'wood', B); return s
# ------------------------------------------------------------------ on the terraces and in the village
def drywall(b, L, h, w=.55, seed=0, wave=.10):
    q = random.Random(seed); n = round(L / .75); H = [h + q.uniform(-wave, wave) for _ in range(n + 1)]
    for sg in (-1, 1): [b.add([(x0, sg * (w / 2 + .06), -.6), (x1, sg * (w / 2 + .06), -.6), (x1, sg * w / 2, H[i + 1]), (x0, sg * w / 2, H[i])][::-sg], [(0, 1, 2, 3)], [[(x0, -.6), (x1, -.6), (x1, H[i + 1]), (x0, H[i])][::-sg]], 'fieldstone') for i, (x0, x1) in enumerate((-L / 2 + L * i / n, -L / 2 + L * (i + 1) / n) for i in range(n))]
    [b.box((-L / 2 + (i + .5) * L / n, 0, (H[i] + H[i + 1]) / 2 + .04), (L / n * .97, w + q.uniform(.02, .12), .13 + q.uniform(0, .05)), 'marmor' if q.random() < .4 else 'fieldstone', (q.uniform(-3, 3), math.degrees(-math.atan2(H[i + 1] - H[i], L / n)), q.uniform(-4, 4)), ch=.02) for i in range(n)]
    for sg in (-1, 1): e = 0 if sg < 0 else n; quad(b, [(sg * L / 2, -sg * (w / 2 + .06), -.6), (sg * L / 2, sg * (w / 2 + .06), -.6), (sg * L / 2, sg * w / 2, H[e]), (sg * L / 2, -sg * w / 2, H[e])], 'fieldstone', cell=.8)
def muro_a(): s = Set('muro_a'); b = MB(); drywall(b, 6.0, 1.55, .55, 3); s.put(b, 'm', 'fixed', 'stone', [box(0, 0, .55, 3.0, .28, 1.12)]); return s
def muro_b(): s = Set('muro_b'); b = MB(); drywall(b, 3.75, 1.5, .55, 9, .22); s.put(b, 'm', 'fixed', 'stone', [box(0, 0, .5, 1.87, .28, 1.08)]); return s
def scarto(name, segs, w=.78, seed=0):
    """A wall of sawn waste, stacked without mortar by the quarrymen. Where the top course is missing one can kneel and shoot over it."""
    s = Set(name); b = MB(); q = random.Random(seed); B = []; L = segs[-1][1]
    for x0, x1, h in segs:
        n = round(h / .52); c = h / n; B.append(box((x0 + x1) / 2 - L / 2, 0, h / 2, (x1 - x0) / 2, w / 2, h / 2))
        for k in range(n):
            x = x0
            while x < x1 - .05:
                l = q.uniform(.6, 1.35); l = x1 - x if x1 - x - l < .45 else l
                b.box((x + l / 2 - L / 2, q.uniform(-.05, .05), c * (k + .5) - (.05 if k == 0 else 0)), (l - .015, w * q.uniform(.86, 1.05), c - .012 + (.1 if k == 0 else 0)), 'marmor' if q.random() < .45 else 'marmoc', (0, 0, q.uniform(-3.5, 3.5)), ch=.03); x += l
    s.put(b, 'm', 'fixed', 'stone', B); return s
def scarto_a(): return scarto('scarto_a', [(0, 2.3, 1.62), (2.3, 3.8, 1.06), (3.8, 6.0, 1.6)], seed=5)
def scarto_b(): return scarto('scarto_b', [(0, 2.2, 1.58), (2.2, 3.8, 1.04)], seed=11)
def fontana():
    """The fountain on the square, cut from one block: a basin with a pillar and two iron spouts."""
    s = Set('fontana'); b = MB(); W = 1.5; b.box((0, 0, .08), (4.0, 4.0, .16), 'marmof', ch=.03)
    b.lathe([(W + .08, .16), (W + .14, .24), (W, .34), (W, .82), (W + .13, .92), (W + .13, 1.02), (W - .16, 1.02), (W - .16, .45), (0, .45)], 'marmoc', 8, smooth=False); b.lathe([(W - .15, .86), (0, .86)], 'glaze', 8, smooth=False)
    b.lathe([(.42, .45), (.42, .6), (.28, .7), (.24, 2.1), (.36, 2.2), (.4, 2.34), (.2, 2.42), (.3, 2.6), (.3, 2.78), (.12, 2.95), (0, 3.0)], 'marmoc', 12); [b.tube([(sg * .24, 0, 1.45), (sg * .55, 0, 1.47), (sg * .6, 0, 1.36)], .025, 'iron', 6) for sg in (-1, 1)]; s.put(b, 'f', 'fixed', 'stone', [box(0, 0, .08, 2.0, 2.0, .08), box(0, 0, .6, 1.55, 1.1, .43), box(0, 0, .6, 1.1, 1.55, .43), box(0, 0, 1.6, .3, .3, 1.3)]); return s
def edicola():
    """Wayside chapel of the quarrymen: a small roof over a niche, open in front, a bench along each side."""
    s = Set('edicola'); W, D, Z, th = 4.2, 3.6, 2.7, .42; b = MB(); B = []; S = dict(zip('seno', sides(W, D))); ck.wallh(b, B, S['n'], W, -.8, Z, [], 'fieldstone', 'whitel', th, 1.5); ck.wallh(b, B, S['s'], W, -.8, Z, [(W / 2 - .95, W / 2 + .95, .12, 2.25)], 'fieldstone', 'whitel', th, 1.5)
    for d in 'eo': ck.wallh(b, B, S[d] @ T(th, 0), D - 2 * th, -.8, Z, [(D / 2 - th - .45, D / 2 - th + .45, 1.0, 1.75)], 'fieldstone', 'whitel', th, 1.5)
    quad(b, [(-W / 2, -D / 2, .12), (W / 2, -D / 2, .12), (W / 2, D / 2, .12), (-W / 2, D / 2, .12)], 'marmof', cell=1); B.append(box(0, 0, 0, W / 2, D / 2, .12)); b.box((0, -D / 2 - .3, -.1), (2.4, .6, .3), 'marmof', ch=.03); B.append(box(0, -D / 2 - .3, -.1, 1.2, .3, .15))
    for d in 'sn':
        r = W / 2 * math.tan(rad(27)); b.add([tuple(S[d] @ V((0, 0, Z))), tuple(S[d] @ V((W, 0, Z))), tuple(S[d] @ V((W / 2, 0, Z + r)))], [(0, 1, 2)], [[(0, 0), (W, 0), (W / 2, r)]], 'fieldstone')
    b.box((0, D / 2 - th - .3, .62), (1.5, .55, 1.0), 'marmoc', ch=.02); B.append(box(0, D / 2 - th - .3, .62, .75, .27, .5)); b.box((0, D / 2 - th - .05, 1.72), (.9, .1, 1.0), 'marmoc', ch=.02); b.box((0, D / 2 - th - .12, 1.78), (.09, .06, .62), 'marmof'); b.box((0, D / 2 - th - .12, 1.9), (.36, .06, .09), 'marmof'); [b.lathe([(.05, 0), (.05, .22), (0, .24)], 'linen', 8, M=T(x, D / 2 - th - .3, 1.12)) for x in (-.5, -.36, .48)]
    caps(b, S, W, -.8, Z, th, 'fieldstone'); s.put(b, 'w', 'fixed', 'stone', B); fixedroof(s, 'r', D, W, Z, 27, .3, 'tiles', 'oldcut', False) if False else None; b = MB(); B = []; t = math.tan(rad(27))
    for sg in (-1, 1): R4 = [(sg * (W / 2 + .3), -D / 2 - .3, Z - .3 * t + .08), (sg * (W / 2 + .3), D / 2 + .3, Z - .3 * t + .08), (0, D / 2 + .3, Z + W / 2 * t + .08), (0, -D / 2 - .3, Z + W / 2 * t + .08)]; R4 = R4 if sg > 0 else R4[::-1]; uv = [(p[1], abs(p[0])) for p in R4]; b.add(R4, [(0, 1, 2, 3)], [uv], 'tiles'); lo = [(x, y, z - .09) for x, y, z in R4][::-1]; b.add(lo, [(0, 1, 2, 3)], [uv[::-1]], 'planks'); B.append(mbox(along((0, 0, Z + W / 2 * t), (sg * (W / 2 + .3), 0, Z - .3 * t)), (0, 0, 0), ((W / 2 + .3) / 2 / math.cos(rad(27)), D / 2 + .3, .05)))
    b.tube([(0, -D / 2 - .32, Z + W / 2 * t + .1), (0, D / 2 + .32, Z + W / 2 * t + .1)], .1, 'tiles', 8); b.box((0, -D / 2 - .1, Z + W / 2 * t + .55), (.08, .08, .8), 'iron'); b.box((0, -D / 2 - .1, Z + W / 2 * t + .68), (.42, .07, .07), 'iron'); s.put(b, 'r', 'fixed', 'wood', B); return s
def carbonaia():
    """Charcoal kiln: a dome of wood under earth and leaves, with a ladder and a smoking hole on top."""
    s = Set('carbonaia'); b = MB(); q = random.Random(8); R_, H = 2.9, 2.5; rings = []
    for k in range(9): a = k / 8 * math.pi / 2; r = R_ * math.cos(a) ** .8 if k < 8 else .22; z = H * math.sin(a); rings.append([((r + .09 * nz(i * 1.3, k * 1.7)) * math.cos(i / 24 * 6.2832), (r + .09 * nz(i * 1.3, k * 1.7)) * math.sin(i / 24 * 6.2832), z - (.25 if k == 0 else 0)) for i in range(24)])
    b.loft(rings, 'debris', caps=False); b.lathe([(.24, H - .06), (.0, H - .25)], 'char', 10)
    for i in range(26): a = q.uniform(0, 6.28); b.tube([(math.cos(a) * (R_ + .12), math.sin(a) * (R_ + .12), -.1), (math.cos(a) * (R_ - .15), math.sin(a) * (R_ - .15), q.uniform(.45, .8))], .055, 'oldlog', 6)
    A = T(0, -R_ - .25, 0) @ T(rx=-38 + 0); [b.tube([(sx * .22, 0, 0), (sx * .22, 0, 3.0)], .04, 'oldlog', 6, M=A) for sx in (-1, 1)]; [b.tube([(-.24, 0, .3 + i * .36), (.24, 0, .3 + i * .36)], .025, 'oldlog', 5, M=A) for i in range(8)]
    s.put(b, 'k', 'fixed', 'dirt', [box(0, 0, .45, 2.55, 1.5, .6), box(0, 0, .45, 1.5, 2.55, .6), box(0, 0, .45, 2.15, 2.15, .6), box(0, 0, 1.4, 1.75, 1.75, .4), box(0, 0, 2.0, 1.05, 1.05, .42)]); s.mark('smoke', 0, 0, H + .1); return s
def lampada():
    """Miner's lamp in an iron cage. It hangs on the ceiling of a tunnel at height 0."""
    b = MB(); b.lathe([(0, .06), (.10, .06), (.10, -.05), (.06, -.09), (0, -.09)][::-1], 'iron', 10); b.lathe([(0, -.27), (.055, -.23), (.06, -.15), (.035, -.09), (0, -.09)], 'flame', 9); [b.tube([(math.cos(a) * .055, math.sin(a) * .055, -.08), (math.cos(a) * .10, math.sin(a) * .10, -.19), (0, 0, -.32)], .006, 'iron', 4) for a in (0, 1.57, 3.14, 4.71)]
    s = Set('lampada', ground=False); s.put(b, 'a', 'window', 'glass', [box(0, 0, -.16, .09, .09, .16)], ghost=True, hp=3); s.mark('lamp', 0, 0, -.18); return s
def apuane(): return [f() for f in (lampada, blocco_a, blocco_b, blocco_c, lastre, lizza, binario, carrello, derrick, muro_a, muro_b, scarto_a, scarto_b, fontana, edicola, carbonaia)]
# ------------------------------------------------------------------ the viaduct of the marble railway
def viadotto():
    """Five arches of quarry stone, 56 metres long, the rails on top at height 0. Walls to hide behind, with gaps where shells have hit."""
    s = Set('viadotto'); s.sky = .9; L, W, n, pw, H = 56.3, 4.4, 5, 2.0, 9.6; bay = L / n; r = (bay - pw) / 2; top, spring = -.05, -.75 - r * .82; b = MB(); B = []; N = 10
    P = lambda i: [(-r * math.cos(math.pi * k / N), spring + r * .82 * math.sin(math.pi * k / N)) for k in range(N + 1)]
    for i in range(n):
        c = -L / 2 + (i + .5) * bay; Q = P(i)
        for sg in (-1, 1):
            x = sg * W / 2; f = lambda p: p if sg > 0 else p[::-1]
            for (a, za), (e, ze) in zip(Q, Q[1:]): V4 = [(x, c + a, za), (x, c + e, ze), (x, c + e, top), (x, c + a, top)]; b.add(f(V4), [(0, 1, 2, 3)], [f([(p[1], p[2]) for p in V4])], 'fieldstone')
            for a, e in ((-bay / 2, -r), (r, bay / 2)): V4 = [(x, c + a, -H), (x, c + e, -H), (x, c + e, top), (x, c + a, top)]; b.add(f(V4), [(0, 1, 2, 3)], [f([(p[1], p[2]) for p in V4])], 'fieldstone', False)
            for (a, za), (e, ze) in zip(Q, Q[1:]): m, k = math.hypot((a + e) / 2, ((za + ze) / 2 - spring) / .82), .24; o = lambda y, z: (y * (1 + .42 / r), spring + (z - spring) * (1 + .42 / r)); (a2, z2), (e2, z3) = o(a, za), o(e, ze); V4 = [(x + sg * .05, c + a, za), (x + sg * .05, c + e, ze), (x + sg * .05, c + e2, z3), (x + sg * .05, c + a2, z2)]; b.add(f(V4), [(0, 1, 2, 3)], [f([(p[1], p[2]) for p in V4])], 'marmor')
        for (a, za), (e, ze) in zip(Q, Q[1:]): V4 = [(-W / 2 - .05, c + a, za), (W / 2 + .05, c + a, za), (W / 2 + .05, c + e, ze), (-W / 2 - .05, c + e, ze)]; b.add(V4[::-1], [(0, 1, 2, 3)], [[(p[0], (a + e) / 2 + (e - a) * (j in (0, 1)) * -1) for j, p in enumerate(V4[::-1])]], 'fieldstone'); lo = min(za, ze); lo < top - .8 and B.append(box(0, c + (a + e) / 2, (lo + top) / 2, W / 2, (e - a) / 2, (top - lo) / 2))
        for a in (-r, r): V4 = [(-W / 2, c + a, -H), (W / 2, c + a, -H), (W / 2, c + a, spring), (-W / 2, c + a, spring)]; b.add(V4 if a > 0 else V4[::-1], [(0, 1, 2, 3)], [[(p[0], p[2]) for p in (V4 if a > 0 else V4[::-1])]], 'fieldstone')
        y = c - bay / 2; h2 = pw / 2 if i == 0 else pw; yy = y + (pw / 4 if i == 0 else 0); B.append(box(0, yy, (-H + top) / 2, W / 2, h2 / 2, (H + top) / 2)); b.box((0, yy, spring - .1), (W + .3, h2 + .14, .22), 'marmor', ch=.02)
    B.append(box(0, L / 2 - pw / 4, (-H + top) / 2, W / 2, pw / 4, (H + top) / 2)); B.append(box(0, 0, top - .35, W / 2, L / 2, .35)); [quad(b, [(sg * W / 2, sg2 * L / 2, -H), (-sg * W / 2, sg2 * L / 2, -H), (-sg * W / 2, sg2 * L / 2, top), (sg * W / 2, sg2 * L / 2, top)], 'fieldstone', cell=1) for sg, sg2 in ((1, 1), (-1, -1))]
    quad(b, [(-W / 2, -L / 2, top), (W / 2, -L / 2, top), (W / 2, L / 2, top), (-W / 2, L / 2, top)], 'ballast', cell=1.6); s.put(b, 'a', 'fixed', 'stone', B); b = MB(); track(b, L, 5); s.put(b, 'gleis', 'fixed', 'steel', [box(0, 0, -.06, .85, L / 2, .06)])
    gaps = {-1: [(-15.4, -12.2), (6.0, 9.6)], 1: [(-6.5, -3.0), (17.0, 20.5)]}; q = random.Random(12)
    for sg in (-1, 1):
        x = sg * (W / 2 - .17); ys = [-L / 2] + [v for g in gaps[sg] for v in g] + [L / 2]; b = MB(); B = []
        for a, e in zip(ys[::2], ys[1::2]):
            m = (a + e) / 2; b.box((x, m, .40), (.34, e - a, .95), 'fieldstone', grain=1); k = max(1, round((e - a) / 1.6)); [b.box((x, a + (i + .5) * (e - a) / k, .92), (.46, (e - a) / k - .03, .13), 'marmor', ch=.02) for i in range(k)]; B.append(box(x, m, .45, .18, (e - a) / 2, .5))
        for a, e in gaps[sg]: [b.box((x + q.uniform(-.2, .1) * sg, q.uniform(a + .3, e - .3), .05), (q.uniform(.2, .4), q.uniform(.25, .45), q.uniform(.12, .26)), 'fieldstone', (q.uniform(-20, 20), q.uniform(-20, 20), q.uniform(0, 90))) for _ in range(5)]
        s.put(b, 'p' + 'lr'[sg > 0], 'fixed', 'stone', B)
    return s
# ------------------------------------------------------------------ marble saw mill
def frame_saw(s, id, x, y, F, rz=0, seed=0, done=.5):
    """Gang saw: four posts, a swinging frame full of blades, a block cut into slabs under it."""
    b = MB(); A = T(x, y, F, rz=rz); [b.box((sx * 2.0, sy * 1.15, 1.75), (.26, .26, 3.5), 'oldcut', M=A) for sx in (-1, 1) for sy in (-1, 1)]; [b.box((0, sy * 1.15, 3.4), (4.6, .24, .26), 'oldcut', M=A) for sy in (-1, 1)]; [b.box((sx * 2.0, 0, 3.4), (.24, 2.5, .26), 'oldcut', M=A) for sx in (-1, 1)]; z = 1.95 - done; [b.box((0, sy * .95, z), (4.3, .12, .14), 'iron', M=A) for sy in (-1, 1)]; [b.box((sx * 2.1, 0, z), (.12, 2.0, .14), 'iron', M=A) for sx in (-1, 1)]
    [b.box((0, -.72 + i * .18, z - .05), (4.2, .015, .12), 'rust', M=A) for i in range(9)]; [b.tube([(sx * 1.8, sy * .95, z), (sx * 1.8, sy * 1.1, 3.35)], .03, 'iron', 6, M=A) for sx in (-1, 1) for sy in (-1, 1)]; b.box((0, 0, .12), (3.4, 1.9, .24), 'concrete', M=A); [b.box((0, -.72 + i * .18 + .09, .24 + .8), (2.7, .155, 1.6), 'marmof' if i % 2 else 'marmoc', M=A) for i in range(-1, 9)]
    b.tube([(-.7, 0, 3.55), (-.7, 0, 3.75), (.7, 0, 3.75), (.7, 0, 3.55)], .04, 'iron', 6, M=A); s.put(b, id, 'fixed', 'stone', [mbox(A, (0, 0, .92), (1.4, .9, .92)), *[mbox(A, (sx * 2.0, sy * 1.15, 1.75), (.13, .13, 1.75)) for sx in (-1, 1) for sy in (-1, 1)]])
def segheria():
    """Long hall on piers of stone: closed towards the water, half open towards the yard, three saws in a row, slabs, a drive shaft under the roof."""
    s = town('segheria'); s.sky = .8; W, D, F, Z, P, th = 28.0, 13.0, .15, 4.6, 23, .5; S = dict(zip('seno', sides(W, D))); t = math.tan(rad(P)); X = lambda x: x + W / 2; b = MB(); B = []; bay = 4.0; q = random.Random(2)
    # front: open bays, every other one with a low wall; back: wall with windows and two doors; both ends: a gate
    fs = [(bay * k + .55, bay * (k + 1) - .55 + (.55 if k == 6 else 0) - (.55 if k == 6 else 0), F if k in (0, 2, 4, 6) else 1.15, 3.75) for k in range(7)]; bk = [(bay * k + 1.1, bay * (k + 1) - 1.1, 1.35, 3.0) for k in (0, 2, 3, 5)] + [(bay * k + 1.1, bay * k + 2.9, F, 2.6) for k in (1, 4, 6)]
    ck.wallh(b, B, S['s'], W, -.9, Z, fs, 'fieldstone', 'whitel', th, 1.8, 'marmor'); ck.wallh(b, B, S['n'], W, -.9, Z, bk, 'fieldstone', 'whitel', th, 1.8, 'marmor')
    for d in 'eo':
        L = D - 2 * th; ck.wallh(b, B, S[d] @ T(th, 0), L, -.9, Z, [(L / 2 - 1.7, L / 2 + 1.7, F, 3.6), (1.0, 2.3, 1.35, 2.9)], 'fieldstone', 'whitel', th, 1.8, 'marmor'); G = MB(); r = D / 2 * t; M = S[d]
        for y, m, sgn in ((0, 'ochrel', 1), (th, 'whitel', -1)): V3 = [(0, y, Z), (D, y, Z), (D / 2 + .9, y, Z + r * .8), (D / 2 - .9, y, Z + r * .8)]; b.add([p for p in (V3 if sgn > 0 else V3[::-1])], [(0, 1, 2, 3)], [[(p[0], p[2]) for p in (V3 if sgn > 0 else V3[::-1])]], m, False, M)
        B += [mbox(M, (D / 2, th / 2, Z + r * .25), (D * .36, th / 2, r * .25)), mbox(M, (D / 2, th / 2, Z + r * .6), (D * .2, th / 2, r * .16))]
    for k in range(8): x = max(.35, min(W - .35, bay * k)); b.box((x, -.12, 1.9), (.75, .3, 5.4), 'marmor', M=S['s'], ch=.03); B.append(mbox(S['s'], (x, -.1, 1.9), (.37, .15, 2.7)))
    caps(b, S, W, -.9, Z, th, 'fieldstone'); s.put(b, 'w', 'fixed', 'stone', B); b = MB(); quad(b, [(-W / 2 + .1, -D / 2 + .1, F), (W / 2 - .1, -D / 2 + .1, F), (W / 2 - .1, D / 2 - .1, F), (-W / 2 + .1, D / 2 - .1, F)], 'marmof', cell=2.2); B = [box(0, 0, F - .5, W / 2, D / 2, .5)]; b.box((0, 0, F - .45), (W + .5, D + .5, .8), 'marmor'); s.put(b, 'fl', 'fixed', 'stone', B)
    tile_roof(s, W, D, Z, P, .6, .35, 7, 2, 'tiles', 'planks', 'oldcut'); zr = Z + D / 2 * t
    for i in range(6): x = -W / 2 + bay * (i + 1); b = MB(); b.box((x, 0, Z + .02), (.24, D - .3, .28), 'oldcut', grain=1); b.box((x, 0, Z + D * t / 4), (.2, .2, D / 2 * t), 'oldcut'); [strut(b, (x, sg * .1, Z + .2), (x, sg * D * .26, Z + D * .24 * t), .14, .16, 'oldcut') for sg in (-1, 1)]; [strut(b, (x, sg * (D / 2 - .3), Z + .15), (x, 0, zr - .25), .16, .2, 'oldcut') for sg in (-1, 1)]; s.put(b, f'tr{i}', 'beam', 'wood', [box(x, 0, Z + .02, .12, D / 2 - .15, .14)], hp=300)
    for i, x in enumerate((-9.0, 0, 9.0)): frame_saw(s, f'saw{i}', x, 2.2, F, 0, i, .2 + .35 * i)
    b = MB(); b.tube([(-W / 2 + .6, 4.6, 3.9), (W / 2 - .6, 4.6, 3.9)], .045, 'iron', 8); [b.lathe([(.36, -.07), (.4, -.07), (.4, .07), (.36, .07), (.05, .02), (.05, -.02)], 'iron', 18, M=T(x, 4.6, 3.9, ry=90)) for x in (-9, 0, 9)]; [b.box((x, 4.6 + sg * .36, 2.4), (.12, .015, 3.0), 'leather') for x in (-9, 0, 9) for sg in (-1, 1)]; s.put(b, 'shaft', 'window', 'steel', [box(0, 4.6, 3.9, W / 2 - .6, .1, .1)], ghost=True, inner=True)
    for i, (x, y, rz) in enumerate(((-4.6, -3.0, 90), (4.4, -3.2, 90), (12.0, -3.9, 0), (-12.0, -4.3, 0))):
        A = T(x, y, F, rz=rz); b = MB(); [b.box((sx * .9, 0, .08), (.16, 1.5, .16), 'oldcut', M=A) for sx in (-1, 1)]; [b.box((0, -.36 + k * .15, .16 + .72), (2.5 - .1 * (k % 3), .06, 1.42 - .08 * (k % 2)), 'marmof' if k % 2 else 'marmoc', M=A @ T(rx=0)) for k in range(6)]; s.put(b, f'sl{i}', 'fixed', 'stone', [mbox(A, (0, 0, .8), (1.25, .5, .8))])
    goods(s, 'g', [('barrel', -13.0, 5.2, F, 1), ('barrel', -12.3, 5.6, F, 2), ('box', 12.9, 5.4, F, 3), ('sack', 5.0, 5.6, F, 4), ('sack', 5.6, 5.5, F, 5)]); [bulb(s, x, 0, Z - .1, id=f'lamp{i}') for i, x in enumerate((-10, -2, 6))]; s.mark('door', 0, -D / 2 - 2, 0); return s
# ------------------------------------------------------------------ houses of San Rocco
def verdi(s, o, wins, k, shut={}):
    for d in 'seno': wins.get(d) and shutters(s, f'l{k}{d}', o.F[d], o.th, at(o, d, wins[d]), 'greentrim', shut=shut.get(d, ()))
def coppi(s, W, D, Z, P, nx=4, nj=2, ov=.55): return tile_roof(s, W, D, Z, P, ov, .4, nx, nj, 'tiles', 'planks', 'oldcut')
def casa_a():
    """Farmhouse on the terraces, two storeys: stable below, rooms above. A stone stair outside leads to the upper door, another one goes up inside."""
    s = town('casa_a'); W, D, F, U, Z, P = 10.6, 7.6, .25, 3.05, 5.75, 21; o = Shell(s, W, D, .42, 1.6); x0, x1, y0, y1 = inner(o); g = (F + .95, F + 2.0); u = (U + .85, U + 2.0); t = math.tan(rad(P))
    w0 = {'s': [(-3.9, .9, *g, SW), (3.4, .9, *g, SW)], 'n': [(3.2, .8, *g, SW), (-2.8, .8, *g, SW)], 'e': [(1.7, .8, *g, SW)], 'o': [(1.6, .8, *g, SW)]}; d0 = {'s': [(-1.2, 1.9, 2.2)], 'n': [(.4, 1.1, 2.1)]}; w1 = {'s': [(p, .9, *u, SW) for p in (-3.9, -1.2, 1.4, 3.9)], 'n': [(p, .85, *u, SW) for p in (-3.2, 3.0)], 'e': [(1.9, .85, *u, SW)], 'o': [(-1.8, .85, *u, SW), (1.6, .85, *u, SW)]}; d1 = {'e': [(-1.6, 1.1, 2.1)]}
    o.storey(0, F, U - .1, 'fieldstone', 'whitel', w0, d0, 1, core='fieldstone'); o.storey(1, U - .1, Z, 'ochrel', 'whitel', w1, {}, 2, core='fieldstone') if False else o.storey(1, U, Z, 'ochrel', 'whitel', w1, d1, 2, core='fieldstone'); b = MB(); moulding(b, o, U - .1, [(0, .1, .03)], 'fieldstone', 'seno'); s.put(b, 'gurt', 'fixed', 'stone', [box(0, 0, U - .05, .1, .1, .04)])
    verdi(s, o, w0, 0, {'n': (0,)}); verdi(s, o, w1, 1, {'s': (3,), 'o': (0,)}); [gable2(s, 'g' + d, sides(W, D)['seno'.index(d)], D, Z, P, 'ochrel', 'planks', .42, 4, [(D / 2, .6, Z + .35, Z + .95)], seed=m, make=mpanel, mat='brick', core='fieldstone', trim=None) for d, m in (('e', 5), ('o', 6))]
    doubledoor(s, 'df', o.F['s'], o.u('s', -1.2), 1.86, 2.16, o.th, 'greentrim', 105, F, 'oldcut'); door(s, 'db', o.F['n'], o.u('n', .4), 1.06, 2.06, o.th, 'brown', 97, 1, F, 'oldcut'); door(s, 'du', o.F['e'], o.u('e', -1.6), 1.06, 2.06, o.th, 'greentrim', 97, 1, U, 'oldcut')
    # the stair outside on the eastern wall, up to a landing
    b = MB(); B = []; n = 11; r = .29; h = (U - 0) / n; y_ = -1.6 + .7; X_ = W / 2
    for i in range(n): a = y_ + (n - 1 - i) * r; zt = (i + 1) * h; b.box((X_ + .62, a + r / 2, zt / 2 - .3), (1.2, r + .01, zt + .6), 'fieldstone'); b.box((X_ + .62, a + r / 2, zt - .03), (1.26, r + .05, .07), 'marmof'); B.append(box(X_ + .62, a + r / 2, zt / 2 - .3, .62, r / 2, zt / 2 + .3))
    b.box((X_ + .62, y_ - .8, U / 2 - .3), (1.24, 1.6, U + .6), 'fieldstone'); b.box((X_ + .62, y_ - .8, U - .035), (1.3, 1.66, .08), 'marmof'); B.append(box(X_ + .62, y_ - .8, U / 2 - .3, .62, .8, U / 2 + .3)); b.box((X_ + 1.16, y_ - .8, U + .42), (.16, 1.6, .86), 'fieldstone', ch=.03); b.box((X_ + .6, y_ - 1.55, U + .42), (1.2, .16, .86), 'fieldstone', ch=.03); B += [box(X_ + 1.16, y_ - .8, U + .42, .08, .8, .43), box(X_ + .6, y_ - 1.55, U + .42, .6, .08, .43)]; s.put(b, 'treppe', 'fixed', 'stone', B)
    inwall(s, 'i0', T(1.3, y0, rz=90), y1 - y0, F, U - .14, [(2.2, 1.1, 2.1)], 'whitel', 'whitel', .18, 7, trim='oldcut'); inwall(s, 'i1', T(.2, y0, rz=90), y1 - y0, U, Z, [(2.2, 1.1, 2.05)], 'greenl', 'rosel', .16, 8, trim='oldcut')
    simpledeck(s, 'fl', o, F, 'quarry', 3, 2, kind='fixed'); ys = -1.6; hole = (x0 - .1, x0 + 1.36, ys, ys + 3.5); simpledeck(s, 'up', o, U, 'quarry', 5, 3, hole=hole, ceiling='planks', hp=110, th=.16, kind='fixed'); stairs(s, 'st', T(x0 + .67, ys, F), 1.26, U - F, 13, .265, 1, 'oldcut', 'fixed'); guard(s, 'gd', [(x0 + 1.40, ys + 3.5), (x0 + 1.40, ys - .04), (x0 + .04, ys - .04)], U)
    b = MB(); [b.box((x, 0, Z + .02), (.2, D - .5, .2), 'oldcut', grain=1) for x in (-3.4, 0, 3.4)]; s.put(b, 'balken', 'beam', 'wood', [box(x, 0, Z + .02, .1, D / 2 - .3, .1) for x in (-3.4, 0, 3.4)], hp=150); coppi(s, W, D, Z, P); stack(s, 'ka', 2.0, 1.6, U - .1, Z + 2.3, .6, .5, 'fieldstone', 1); b = MB(); foot_ = foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'fieldstone', .1, .9); s.put(b, 'base', 'fixed', 'rock', [foot_])
    table(s, 't0', 3.4, -.8, F, 1.7, .85, 90); bench(s, 'be', 2.5, -.8, F, 1.6, 90); chair(s, 'c0', 4.2, -1.1, F, 260); goods(s, 'g0', [('barrel', -4.3, -2.9, F, 1), ('barrel', -3.6, -2.95, F, 2), ('sack', -1.7, 2.9, F, 3), ('box', -2.6, 2.9, F, 4)]); bed(s, 'b0', 4.2, 2.1, U, 180); cupboard(s, 'cu', .62, 2.2, U, 90, 1.0, mat='greentrim'); trunk(s, 'tr', -1.6, 2.9, U); table(s, 't1', -1.4, -2.4, U, 1.2, .7, 0); chair(s, 'c1', -1.4, -1.6, U, 10); bulb(s, 3.2, -.6, F + 2.2, 'l0'); bulb(s, -2, 0, U + 2.2, 'l1'); s.mark('door', -1.2, -D / 2 - 1.8, 0); return s
def casa_b():
    """Low house of bare stone with two rooms, doors on three sides and a store under the roof one climbs to by a steep stair."""
    s = town('casa_b'); W, D, F, Z, P = 9.0, 6.4, .22, 2.95, 23; o = Shell(s, W, D, .45, 1.5); x0, x1, y0, y1 = inner(o); g = (F + .95, F + 2.0)
    w0 = {'s': [(-3.0, .9, *g, SW), (2.9, .9, *g, SW)], 'n': [(-2.6, .8, *g, SW), (1.2, .8, *g, SW)], 'e': [(1.2, .8, *g, SW)], 'o': [(-1.3, .8, *g, SW)]}; d0 = {'s': [(.1, 1.15, 2.1)], 'n': [(3.0, 1.1, 2.05)], 'o': [(1.3, 1.1, 2.05)]}
    o.storey(0, F, Z, 'fieldstone', lambda d, p: 'whitel', w0, d0, 31, core='fieldstone'); verdi(s, o, w0, 0, {'e': (0,)}); [gable2(s, 'g' + d, sides(W, D)['seno'.index(d)], D, Z, P, 'fieldstone', 'planks', .45, 4, [(D / 2, .55, Z + .3, Z + .85)], seed=m, make=mpanel, mat='brick', core='fieldstone', trim=None) for d, m in (('e', 5), ('o', 6))]
    door(s, 'df', o.F['s'], o.u('s', .1), 1.1, 2.06, o.th, 'greentrim', 100, -1, F, 'oldcut'); door(s, 'db', o.F['n'], o.u('n', 3.0), 1.06, 2.02, o.th, 'brown', 97, 1, F, 'oldcut'); door(s, 'dw', o.F['o'], o.u('o', 1.3), 1.06, 2.02, o.th, 'brown', 97, 1, F, 'oldcut')
    inwall(s, 'i0', T(-1.0, y0, rz=90), y1 - y0, F, Z, [(3.3, 1.1, 2.05)], 'whitel', 'greenl', .2, 7, trim='oldcut'); simpledeck(s, 'fl', o, F, 'quarry', 3, 2, kind='fixed'); b = MB(); [b.box((x, 0, Z + .02), (.18, D - .5, .2), 'oldcut', grain=1) for x in (-2.9, .7, 2.6)]; s.put(b, 'balken', 'beam', 'wood', [box(x, 0, Z + .02, .09, D / 2 - .3, .1) for x in (-2.9, .7, 2.6)], hp=150); coppi(s, W, D, Z, P, 4, 2, .5); stack(s, 'ka', -1.4, 1.9, F, Z + 2.0, .9, .6, 'fieldstone', 1)
    b = MB(); q = foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'fieldstone', .1, .9); s.put(b, 'base', 'fixed', 'rock', [q]); table(s, 't0', 1.6, .5, F, 1.6, .8, 0); chair(s, 'c0', 1.3, -.4, F, 170); chair(s, 'c1', 2.6, .6, F, 280, 88); bed(s, 'b0', -3.3, 1.9, F, 0) if False else goods(s, 'g0', [('barrel', -3.5, .2, F, 1), ('sack', -3.6, -2.3, F, 2), ('sack', -3.0, -2.4, F, 3), ('box', -1.7, -2.3, F, 4)]); cupboard(s, 'cu', 3.7, -1.9, F, -90, 1.0, mat='greentrim'); bulb(s, 1.6, .3, F + 2.1, 'l0'); s.mark('door', .1, -D / 2 - 1.6, 0); return s
def casa_t():
    """Tower house on the square: one room on each of three floors, steep stairs along the back wall and then along the side, a loggia under the roof with a view over the whole valley."""
    s = town('casa_t'); W, D, F, P, th = 6.8, 6.8, .25, 21, .45; L = [F, 3.15, 6.0, 8.7]; o = Shell(s, W, D, th, 1.5); x0, x1, y0, y1 = inner(o); wn = lambda z, p, w=.9: (p, w, z + .9, z + 2.05, SW)
    w0 = {'s': [wn(F, 1.9, .8)], 'e': [wn(F, -1.2, .8)], 'o': [wn(F, -1.4, .8)]}; d0 = {'s': [(-.9, 1.25, 2.15)], 'e': [(1.5, 1.1, 2.1)]}; w1 = {'s': [wn(L[1], -1.5), wn(L[1], 1.5)], 'e': [wn(L[1], -1.0)], 'o': [wn(L[1], -1.0)]}; free = dict(open=True); w2 = {d: [(-1.35, 1.9, L[2] + .95, L[2] + 2.25, free), (1.35, 1.9, L[2] + .95, L[2] + 2.25, free)] for d in 'seo'}; w2['n'] = [(-1.35, 1.2, L[2] + .95, L[2] + 2.1, free)]
    o.storey(0, F, L[1] - .1, 'fieldstone', 'whitel', w0, d0, 1, core='fieldstone'); o.storey(1, L[1] - .1, L[2] - .1, 'rosel', 'rosel', w1, {}, 2, core='fieldstone'); o.storey(2, L[2] - .1, L[3], 'rosel', 'whitel', w2, {}, 3, core='fieldstone'); verdi(s, o, w0, 0); verdi(s, o, w1, 1, {'s': (1,)}); b = MB(); quoins(b, o, F, L[3], 'marmor', ('se', 'so')) ; hoops(s, b, 'ecken', 'brick')
    cdoor(s, 'df', o.F['s'], o.u('s', -.9), 1.25, 2.15, th, F, 'greentrim'); door(s, 'de', o.F['e'], o.u('e', 1.5), 1.06, 2.06, th, 'brown', 97, 1, F, 'oldcut'); simpledeck(s, 'fl', o, F, 'quarry', 2, 2, kind='fixed'); yb = y1 - .64
    h1 = (x0 - .1, x0 + 3.9, y1 - 1.32, y1 + .1); h2 = (x1 - 1.32, x1 + .1, y0 + .25, y0 + 3.86); simpledeck(s, 'f1', o, L[1], 'quarry', 3, 3, hole=h1, ceiling='planks', hp=120, th=.16, kind='fixed'); simpledeck(s, 'f2', o, L[2], 'quarry', 3, 3, hole=h2, ceiling='planks', hp=120, th=.16, kind='fixed')
    stairs(s, 's1', T(x0 + 3.7, yb, F, rz=90), 1.22, L[1] - F, 13, .265, -1, 'oldcut', 'fixed'); stairs(s, 's2', T(x1 - .64, y0 + .4, L[1]), 1.22, L[2] - L[1], 13, .265, -1, 'oldcut', 'fixed'); guard(s, 'g1', [(x0 + 3.92, y1 - .02), (x0 + 3.92, y1 - 1.36), (x0 + 1.25, y1 - 1.36)], L[1]); guard(s, 'g2', [(x1 - 1.36, y0 + 3.86), (x1 - 1.36, y0 + .21), (x1 - .04, y0 + .21)], L[2])
    hip_roof(s, W, D, L[3], P, .6, 2, 2, 'tiles', 'planks', 'oldcut'); b = MB(); q = foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'fieldstone', .1, .9); s.put(b, 'base', 'fixed', 'rock', [q] + steps(b, sides(W, D)[0], o.u('s', -.9), 1.8, F, 1, 'marmof', run=.4)); table(s, 't0', 1.2, -.6, F, 1.5, .8, 90); chair(s, 'c0', .3, -.8, F, 85); bed(s, 'b0', -.4, -1.7, L[1], 0); cupboard(s, 'cu', x0 + .3, -1.9 + .1, L[1], 90, 1.0, mat='greentrim'); goods(s, 'g', [('box', .4, -2.4, L[2], 1), ('box', -2.5, -2.5, L[2], 2)]); bulb(s, 0, 0, F + 2.4, 'l0'); s.mark('door', -.9, -D / 2 - 1.8, 0); return s
def pieve():
    """The church of San Rocco: front striped in white and grey marble, a plain nave one can walk through, a bell tower that is seen from every flag on this side of the mountain."""
    s = Set('pieve'); s.sky = .8; W, D, F, Z, P, th = 9.6, 19.0, .3, 6.6, 23, .6; S = dict(zip('seno', sides(W, D))); t = math.tan(rad(P)); r = W / 2 * t; b = MB(); B = []
    stripe = lambda c, d: [('marmoc' if i % 2 else 'greyl', max(c, .3 + i * .7), min(d, .3 + (i + 1) * .7)) for i in range(-1, 12) if min(d, .3 + (i + 1) * .7) - max(c, .3 + i * .7) > .01]
    ck.wallh(b, B, S['s'], W, -1.2, Z, [(W / 2 - 1.05, W / 2 + 1.05, F, 3.5)], stripe, 'whitel', th, 1.6, 'marmoc'); V3 = [(0, 0, Z), (W, 0, Z), (W / 2, 0, Z + r)]; b.add(V3, [(0, 1, 2)], [[(p[0], p[2]) for p in V3]], 'marmoc', False, S['s']); V3 = [(0, th, Z), (W / 2, th, Z + r), (W, th, Z)]; b.add(V3, [(0, 1, 2)], [[(p[0], p[2]) for p in V3]], 'whitel', False, S['s']); b.lathe([(.85, -.05), (.95, -.05), (.95, .08), (.7, .08), (.7, .02)], 'marmof', 24, S['s'] @ T(W / 2, 0, 5.2, rx=90)); b.lathe([(.72, 0), (0, 0)], 'dark', 24, S['s'] @ T(W / 2, -.02, 5.2, rx=90))
    for sg in (-1, 1): b.box((W / 2 + sg * 1.25, -.12, 1.95), (.34, .3, 3.4), 'marmof', M=S['s'], ch=.03)
    b.box((W / 2, -.14, 3.7), (3.2, .36, .34), 'marmof', M=S['s'], ch=.03); b.add([(W / 2 - 1.6, -.2, 3.87), (W / 2 + 1.6, -.2, 3.87), (W / 2, -.2, 4.55)], [(0, 1, 2)], [[(0, 0), (3.2, 0), (1.6, .7)]], 'marmof', False, S['s'])
    wi = [(3.0, 4.1, 3.6, 5.5), (7.4, 8.5, 3.6, 5.5), (14.4, 15.5, 3.6, 5.5)]; ln = D - 2 * th; ck.wallh(b, B, S['e'] @ T(th, 0), ln, -1.2, Z, wi + [(10.6, 12.0, F, 2.7)], 'whitel', 'whitel', th, 1.8, 'marmof'); ck.wallh(b, B, S['o'] @ T(th, 0), ln, -1.2, Z, [(ln - e, ln - a, c, d) for a, e, c, d in wi] + [(3.2, 4.6, F, 2.7)], 'whitel', 'whitel', th, 1.8, 'marmof'); ck.wallh(b, B, S['n'], W, -1.2, Z, [(W / 2 - .5, W / 2 + .5, 3.4, 5.2)], 'whitel', 'whitel', th, 1.8, 'marmof')
    for y, m, sg in ((0, 'whitel', 1), (th, 'whitel', -1)): V3 = [(0, y, Z), (W, y, Z), (W / 2, y, Z + r)][::sg]; b.add(V3, [(0, 1, 2)], [[(p[0], p[2]) for p in V3]], m, False, S['n'])
    B += [mbox(S[d], (W / 2, th / 2, Z + r * .3), (W * .3, th / 2, r * .3)) for d in 'sn']; caps(b, S, W, -1.2, Z, th, stripe, 's'); caps(b, S, W, -1.2, Z, th, 'whitel', 'n'); s.put(b, 'w', 'fixed', 'stone', B); b = MB(); B = []; ov = .4
    for sg in (-1, 1):
        X_ = W / 2 + ov; n = 5
        for k in range(n):
            ya, ye = -D / 2 - .12 + (D + .24) * k / n, -D / 2 - .12 + (D + .24) * (k + 1) / n; R4 = [(sg * X_, ya, Z - ov * t + .1), (sg * X_, ye, Z - ov * t + .1), (0, ye, Z + r + .1), (0, ya, Z + r + .1)]; uv = [(p[1], abs(p[0]) / math.cos(rad(P))) for p in R4]; f = (lambda l: l if sg > 0 else l[::-1]); b.add(f(R4), [(0, 1, 2, 3)], [f(uv)], 'tiles'); lo = [(x, y, z - .12) for x, y, z in R4]; b.add(f(lo)[::-1], [(0, 1, 2, 3)], [f(uv)[::-1]], 'planks')
        b.box((sg * X_, 0, Z - ov * t + .04), (.05, D + .24, .16), 'oldcut'); B.append(mbox(along((0, 0, Z + r), (sg * X_, 0, Z - ov * t)), (0, 0, 0), (X_ / 2 / math.cos(rad(P)), D / 2 + .1, .07)))
    b.tube([(0, -D / 2 - .15, Z + r + .12), (0, D / 2 + .15, Z + r + .12)], .12, 'tiles', 8)
    for k in range(5): y = -D / 2 + D * (k + 1) / 6; b.box((0, y, Z - .05), (W - .8, .24, .3), 'oldcut', grain=0); b.box((0, y, Z + r * .45), (.2, .2, r * .9), 'oldcut'); [strut(b, (sg * (W / 2 - .5), y, Z), (0, y, Z + r - .15), .18, .2, 'oldcut') for sg in (-1, 1)]; B.append(box(0, y, Z - .05, W / 2 - .4, .12, .15))
    s.put(b, 'dach', 'fixed', 'wood', B)
    # bell tower at the back, on the western side
    a = 3.8; cx, cy, H = -W / 2 - a / 2 + .3, D / 2 - a / 2 - 1.0, 16.5; S4 = [T(cx, cy) @ m for m in sides(a, a)]; b = MB(); B = [box(cx, cy, H / 2 - .6, a / 2, a / 2, H / 2 + .6)]
    for k in range(4):
        M = S4[k]; bel = [(a / 2 - 1.05, a / 2 - .15, 12.6, 15.2), (a / 2 + .15, a / 2 + 1.05, 12.6, 15.2)]; q = []; ck.wallh(b, q, M, a, -1.2, 11.6, [(a / 2 - .18, a / 2 + .18, z, z + 1.0) for z in (4.0, 8.0)], 'fieldstone', 'dark', .5, 1.6, 'marmor'); ck.wallh(b, q, M, a, 11.6, H, bel, 'marmor', 'whitel', .45, 1.6, 'marmof'); [b.box((a / 2, -.08, z), (a + .3, .24, .24), 'marmof', M=M) for z in (11.6, H)]
    b.lathe([(a / 2 * 1.52, H + .1), (a / 2 * 1.52, H + .22), (0, H + 2.5)], 'tiles', 4, T(cx, cy, rz=45), smooth=False); quad(b, [(cx - a / 2, cy - a / 2, 12.3), (cx + a / 2, cy - a / 2, 12.3), (cx + a / 2, cy + a / 2, 12.3), (cx - a / 2, cy + a / 2, 12.3)], 'planks'); bell(b, cx, cy, 13.2, .55); b.box((cx, cy, 14.6), (a - .6, .16, .18), 'oldcut'); b.box((cx, cy, H + 3.0), (.07, .07, 1.2), 'iron'); b.box((cx, cy, H + 3.2), (.5, .06, .07), 'iron'); s.put(b, 'turm', 'fixed', 'stone', B)
    # inside: floor in two colours, benches, altar
    b = MB(); B = [box(0, 0, F - .6, W / 2, D / 2, .6)]; n = 6
    for i in range(6):
        for j in range(12): xa, ya = -W / 2 + .3 + i * (W - .6) / 6, -D / 2 + .3 + j * (D - .6) / 12; quad(b, [(xa, ya, F), (xa + (W - .6) / 6, ya, F), (xa + (W - .6) / 6, ya + (D - .6) / 12, F), (xa, ya + (D - .6) / 12, F)], 'marmof' if (i + j) % 2 else 'granite', cell=1.2)
    b.box((0, 0, F - .55), (W + .3, D + .3, 1.0), 'marmor'); b.box((0, -D / 2 - .55, F - .33), (3.6, 1.1, .36), 'marmof', ch=.03); B.append(box(0, -D / 2 - .55, F - .33, 1.8, .55, .18)); b.box((0, D / 2 - 2.0, F + .1), (W - 1.4, 2.6, .2), 'marmof', ch=.02); B.append(box(0, D / 2 - 2.0, F + .1, W / 2 - .7, 1.3, .1)); b.box((0, D / 2 - 1.5, F + .72), (2.4, .9, 1.05), 'marmoc', ch=.03); B.append(box(0, D / 2 - 1.5, F + .7, 1.2, .45, .55)); s.put(b, 'boden', 'fixed', 'stone', B)
    b = MB(); B = []; q = random.Random(3)
    for k in range(6):
        for sg in (-1, 1):
            if (k, sg) == (4, 1): continue
            A = T(sg * 2.35, -5.6 + k * 1.7, F, rz=q.uniform(-3, 3)); b.box((0, 0, .45), (2.9, .4, .05), 'darkwood', M=A); b.box((0, -.2, .78), (2.9, .05, .5), 'darkwood', M=A); [b.box((e * 1.43, -.03, .48), (.06, .48, .96), 'darkwood', M=A) for e in (-1, 1)]; B.append(mbox(A, (0, -.03, .48), (1.46, .24, .48)))
    s.put(b, 'baenke', 'fixed', 'wood', B, inner=True); b = MB(); [quad(b, [(sg * .04, .32, F), (sg * 1.05, .32, F), (sg * 1.05, .32, 3.5), (sg * .04, .32, 3.5)], 'greentrim', S['s'] @ T(W / 2) , cell=1) for sg in ()]
    for sg in (-1, 1): A = S['s'] @ T(W / 2 + sg * 1.03, .5, F, rz=sg * -100 + (180 if sg > 0 else 0)); x_ = .5 if sg < 0 else -.5; A = S['s'] @ T(W / 2 + sg * 1.03, th, F, rz=-sg * 95); b.box((-sg * .5, 0, 1.55), (.98, .07, 3.05), 'greentrim', M=A, grain=2); B = [mbox(A, (-sg * .5, 0, 1.55), (.49, .035, 1.5))]; s.put(b, 'tor' + 'lr'[sg > 0], 'door', 'wood', B, hp=120); b = MB()
    s.mark('door', 0, -D / 2 - 2.4, 0); return s
if __name__ == '__main__': main('apuane', [apuane, viadotto, segheria, casa_a, casa_b, casa_t, pieve])
