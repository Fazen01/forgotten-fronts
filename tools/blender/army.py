"""Camp and supply things for both armies. Pack: army.ffm"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
from village import pole
from forts import bag
def ring(b, pr, mat, n, gap=None, M=None, back=None, wob=.0, uvk=1):
    """Surface turned round the z axis from (radius, height) points; gap = angle range left open."""
    v = [(math.cos(6.283 * i / n) * r * (1 + (wob if i % 2 else -wob)), math.sin(6.283 * i / n) * r * (1 + (wob if i % 2 else -wob)), z) for r, z in pr for i in range(n)]; f = []
    for j in range(len(pr) - 1):
        for i in range(n):
            if gap and j < gap[2] and gap[0] <= i < gap[1]: continue
            i2 = (i + 1) % n; f.append((j * n + i, j * n + i2, (j + 1) * n + i2, (j + 1) * n + i))
    uv = [[((g[c] % n + (n if c in (1, 2) and g[c] % n == 0 else 0)) * 6.283 * pr[0][0] / n * uvk, pr[g[c] // n][1] * 1.2) for c in range(4)] for g in f]; b.add(v, f, uv, mat, True, M)
    if back: b.add([(p[0] * .985, p[1] * .985, p[2] - .01) for p in v], [g[::-1] for g in f], [u[::-1] for u in uv], back, True, M)
def tent_fi():
    """Finnish half-platoon tent: round, with a stove in the middle."""
    s = Set('tent_fi'); n = 16; pr = [(2.75, -.05), (2.7, .95), (1.4, 1.95), (.22, 2.72)]
    for k in range(4):
        b = MB(); a0, a1 = k * n // 4, (k + 1) * n // 4; keep = lambda i: a0 <= i < a1; v = []; f = []
        prs = [(2.75, -.05), (2.72, .45), (2.7, .95), (2.05, 1.42), (1.4, 1.95), (.8, 2.36), (.2, 2.74)]
        for j, (r, z) in enumerate(prs):
            for i in range(a0 * 2, a1 * 2 + 1): a = 6.283 * i / (2 * n); w = r * (1 - (.035 if i % 2 else 0) * (1 if 0 < j < 6 else .3)); v.append((math.cos(a) * w, math.sin(a) * w, z - (.05 if i % 2 and j else 0)))
        m = 2 * (a1 - a0) + 1
        for j in range(len(prs) - 1):
            for i in range(m - 1):
                if k == 3 and j < 3 and m - 5 + (j > 1) <= i < m - 1 - (j > 1): continue  # opening towards the front
                f.append((j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i))
        uv = [[((c % m + a0 * 2) * .54, prs[c // m][1] * 1.3) for c in g] for g in f]; b.add(v, f, uv, 'tent_fi', True); b.add([(p[0] * .985, p[1] * .985, p[2] - .012) for p in v], [g[::-1] for g in f], [u[::-1] for u in uv], 'canvas', True)
        for i in range(a0 * 2, a1 * 2, 3): a = 6.283 * i / (2 * n); b.tube([(math.cos(a) * 2.7, math.sin(a) * 2.7, .95), (math.cos(a) * 3.9, math.sin(a) * 3.9, .02)], .009, 'burlap', 4); pole(b, (math.cos(a) * 3.92, math.sin(a) * 3.92, .2), (math.cos(a) * 3.85, math.sin(a) * 3.85, -.1), .02)
        q = [mbox(T(math.cos(a) * 2.68, math.sin(a) * 2.68, .45, rz=math.degrees(a)), (0, 0, 0), (.04, .5, .5)) for i in range(a0, a1) for a in [6.283 * (i + .5) / n] if not (k == 3 and i >= a1 - 2)] + [mbox(T(math.cos(a) * 1.55, math.sin(a) * 1.55, 1.85, rz=math.degrees(a), ry=37), (0, 0, 0), (1.35, .9, .03)) for a in [6.283 * (k + .5) / 4]]; s.put(b, f'c{k}', 'panel', 'canvas', q, hp=14)
    with s.at(T(0, 0, 0, rz=0)):
        b = MB(); pole(b, (.35, 0, 0), (.1, 0, 2.7), .045); b.lathe([(0, .12), (.24, .12), (.27, .2), (.25, .75), (.16, .86), (0, .86)], 'iron', 14); b.tube([(0, 0, .86), (0, 0, 3.4)], .06, 'iron', 8); b.box((.2, -.17, .45), (.16, .16, .16), 'ember', (0, 0, 45)); s.put(b, 'stove', 'panel', 'steel', [box(0, 0, .5, .24, .24, .5)], hp=120); s.mark('smoke', 0, 0, 3.6); s.mark('lamp', .75, -.75, .6); b = MB(); grid(b, -2.4, 2.4, -2.4, 2.4, lambda x, y: (.13 + .05 * nz(x * 4, y * 4)) if .7 < math.hypot(x, y) < 2.6 else -.06, 'hay', 16, 16); s.put(b, 'straw', 'fixed', 'hay', [box(0, 0, -.05, 2.2, 2.2, .1)]); b = MB(); q = random.Random(4)
        for k, a in enumerate((40, 80, 130, 175, 215)): M = T(rz=a) @ T(1.7, 0, .1); grid(b, -.75, .75, -.3, .3, lambda x, y: .02 + .12 * max(0, 1 - (y / .31) ** 2) ** .5 + .012 * nz(x * 8 + k, y * 8), 'blanket' if k % 2 else 'tent_su', 10, 5, M=M); b.box((.72, 0, .14), (.24, .38, .22), 'canvas', (0, 10, 0), ch=.05, M=M)
        s.put(b, 'gear', 'panel', 'canvas', [box(0, 1.4, .1, 1.4, .5, .1)], inner=True, hp=10); b = MB(); drift(b, [(math.cos(a) * 2.75, math.sin(a) * 2.75, math.cos(a), math.sin(a)) for a in np.linspace(-.35, 4.35, 16)], .8, .4, 2); s.put(b, 'snow', 'fixed', 'snow', [box(0, 3.0, .05, 1.5, .3, .1)]); return s
def tent_su():
    """Soviet ridge tent."""
    s = Set('tent_su'); W, D, H, e = 4.6, 3.4, 2.3, .75
    for k, sy in enumerate((-1, 1)):
        for i, (a, c) in enumerate(((-W / 2, 0), (0, W / 2))):
            b = MB(); n = 5; P = [(sy * (D / 2 + .12), 0), (sy * D / 2, e), (sy * D * .27, e + .72), (0, H)]; v = []; f = []
            for j, (y, z) in enumerate(P):
                for g in range(n + 1): x = a + (c - a) * g / n; sag = .05 * math.sin(math.pi * ((x + W / 2) / W * 3 % 1)) * (1 if 0 < j < 3 else .4); v.append((x, y - sy * sag * .5, z - sag))
            for j in range(3):
                for g in range(n): f.append((j * (n + 1) + g, j * (n + 1) + g + 1, (j + 1) * (n + 1) + g + 1, (j + 1) * (n + 1) + g))
            f = f if sy < 0 else [g[::-1] for g in f]; uv = [[(v[t][0], (t // (n + 1)) * .8) for t in g] for g in f]; b.add(v, f, uv, 'tent_su', True); b.add([(p[0], p[1] * .985, p[2] - .012) for p in v], [g[::-1] for g in f], [u[::-1] for u in uv], 'tent_su', True)
            [(b.tube([(x, sy * D / 2, e), (x, sy * (D / 2 + 1.1), .02)], .009, 'burlap', 4), pole(b, (x, sy * (D / 2 + 1.12), .2), (x, sy * (D / 2 + 1.05), -.1), .02)) for x in ((a, (a + c) / 2) if i == 0 else ((a + c) / 2, c))]; m = (a + c) / 2; ang = math.degrees(math.atan2(H - e, D / 2)); s.put(b, f't{k}{i}', 'panel', 'canvas', [box(m, sy * (D / 2 + .04), e / 2, W / 4, .04, e / 2), mbox(T(m, sy * D / 4, (H + e) / 2, rx=-sy * ang), (0, 0, 0), (W / 4, math.hypot(D / 2, H - e) / 2, .03))], hp=14)
    for i, sx in enumerate((-1, 1)):
        b = MB(); x = sx * W / 2; pole(b, (x * .985, 0, 0), (x * .985, 0, H + .12), .04)
        for sy in (-1, 1):
            if sx < 0 and False: continue
            y0 = .45 if sx < 0 else 0; P = [(x, sy * (D / 2 + .1), 0), (x, sy * y0 * 1.3, 0), (x, sy * y0 * .3, H - .15), (x, 0, H), (x, sy * D / 2, e)]; f = (0, 1, 2, 3, 4); f = f if (sx * sy > 0) else f[::-1]; uv = [(P[t][1], P[t][2]) for t in f]; b.add(P, [f], [uv], 'tent_su', False); b.add([(p[0] - sx * .012, *p[1:]) for p in P], [f[::-1]], [uv[::-1]], 'tent_su', False)
        s.put(b, f'e{i}', 'panel', 'canvas', [box(x, sy * (D / 4 + .25), .7, .03, D / 4 - .2, .7) for sy in (-1, 1)] if sx < 0 else [box(x, 0, .8, .03, D / 2, .8)], hp=12)
    b = MB(); [(b.box((x, y, .38), (1.95, .72, .05), 'tent_su', ch=.01), [b.box((x + g * .8, y, .18), (.04, .7, .4), 'wood', (0, 30 * g, 0)) for g in (-1, 1)], b.box((x + .75, y, .47), (.34, .5, .12), 'canvas', ch=.04), grid(b, x - .95, x + .5, y - .37, y + .37, lambda X, Y: .43 + .03 * nz(X * 7, Y * 7), 'blanket', 8, 5)) for x, y in ((.6, 1.05), (.6, -1.05))]; s.put(b, 'cots', 'panel', 'wood', [box(.6, sy * 1.05, .22, 1, .36, .22) for sy in (-1, 1)], inner=True, hp=14); b = MB(); [drift(b, [(x, sy * (D / 2 + .1), 0, sy) for x in np.linspace(-W / 2, W / 2, 7)], .7, .35, 3 + sy) for sy in (-1, 1)]; s.put(b, 'snow', 'fixed', 'snow', [box(0, 0, -.05, W / 2, D / 2, .06)]); lamp(s, 0, 0, 1.6); return s

# ------------------------------------------------------------------ crates, barrels
def cratebody(b, M, w, d, h, pic=None, mat='olive', lid=True):
    b.box((0, 0, h / 2), (w, d, h), mat, ch=.008, grain=0, M=M); [b.box((sx * (w / 2 - .09), sy * (d / 2 + .008), h / 2), (.07, .02, h + .004), mat, ch=.004, grain=2, M=M) for sx in (-1, 1) for sy in (-1, 1)]; b.box((0, 0, h - .045), (w + .012, d + .012, .012), 'dark', M=M); [(b.box((sx * (w / 2 + .012), 0, h * .6), (.022, d * .55, .05), 'wood', M=M)) for sx in (-1, 1)]; [b.box((x, -d / 2 - .02, h - .05), (.05, .02, .08), 'iron', ch=.004, M=M) for x in (-w * .22, w * .22)]
    if pic: r = SIGN[pic]; a = (r[2] - r[0]) / (r[3] - r[1]); H = min(h * .72, (w - .24) / a); [sign(b, r, (0, -d / 2 - .003, h * .47), H * a, H, M @ T(rz=z)) for z in (0, 180)]
def crates():
    out = []
    for nm, pic, w, d, h, mat, m in (('crate_ammo_fi', 'ammo_fi', .92, .44, .4, 'painted', 'wood'), ('crate_ammo_su', 'ammo_su', .92, .44, .4, 'olive', 'wood'), ('crate_gren_fi', 'gren_fi', .62, .42, .42, 'painted', 'wood'), ('crate_gren_su', 'gren_su', .8, .42, .36, 'olive', 'wood'), ('crate_supply', 'supply', 1.05, .72, .72, 'planks', 'wood')): s = Set(nm); b = MB(); cratebody(b, I4, w, d, h, pic, mat); pillow(b, -w / 2, w / 2, -d / 2, d / 2, h, .05); s.put(b, 'c', 'panel', m, [box(0, 0, h / 2, w / 2, d / 2, h / 2)], hp=38); out.append(s)
    for nm, pics, mat in (('ammo_fi', ('ammo_fi', 'gren_fi'), 'painted'), ('ammo_su', ('ammo_su', 'gren_su'), 'olive')):  # supply dump where soldiers refill
        s = Set(nm); q = random.Random(3); k = 0
        for i, (x, y, z, r) in enumerate(((-.5, 0, 0, 2), (.5, .03, 0, -3), (0, .62, 0, 1), (-.05, .05, .42, 5), (1.45, .2, 0, 82), (-1.35, .35, 0, -20))): b = MB(); cratebody(b, T(x, y, z, rz=r), .92, .44, .4, pics[i % 2 if i > 2 else 0], mat); i in (3, 4, 5, 2) and pillow(b, x - .3, x + .3, y - .2, y + .2, z + .4, .06); s.put(b, f'c{i}', 'panel', 'wood', [mbox(T(x, y, z, rz=r), (0, 0, .2), (.46, .22, .2))], hp=38)
        b = MB(); M = T(-.55, -1.0, 0, rz=8); b.box((0, 0, .2), (.92, .44, .02), 'dark', M=M); [b.box(c, z, mat, M=M) for c, z in (((0, -.21, .2), (.92, .025, .4)), ((0, .21, .2), (.92, .025, .4)), ((-.45, 0, .2), (.025, .42, .4)), ((.45, 0, .2), (.025, .42, .4)))]; [b.lathe([(0, 0), (.02, 0), (.02, .13), (.011, .16), (.008, .2), (0, .21)], 'brass', 7, M=M @ T(-.38 + g * .063, -.12 + h * .08, .19)) for g in range(13) for h in range(4)]; b.box((.05, .33, .22), (.92, .03, .44), mat, (24, 0, 0), M=M); s.put(b, 'open', 'panel', 'wood', [mbox(M, (0, 0, .2), (.46, .22, .2))], hp=38); out.append(s)
    return out
def barrel(b, M, mat, snow=True):
    b.lathe([(0, 0), (.285, 0), (.3, .015), (.29, .04), (.29, .28), (.305, .3), (.29, .32), (.29, .56), (.305, .58), (.29, .6), (.29, .84), (.3, .865), (.285, .88), (.275, .86), (0, .86)], mat, 20, M=M); b.lathe([(0, .86), (.04, .86), (.04, .885), (0, .885)], 'iron', 8, M=M @ T(.18, 0, 0)); snow and pillow(b, -.24, .24, -.24, .24, .865, .07, M=M)
def barrels():
    out = []
    for nm, mat, m in (('drum', 'drum', 'steel'), ('fueldrum', 'fuel', 'fuel')): s = Set(nm); b = MB(); barrel(b, I4, mat); s.put(b, 'd', 'panel', m, [box(0, 0, .44, .27, .27, .44)], hp=24 if m == 'fuel' else 110); out.append(s)
    s = Set('drums')
    for i, (x, y, rz) in enumerate(((0, 0, 0), (.64, .08, 30), (.28, .6, 70), (-.62, .3, 0))): b = MB(); barrel(b, T(x, y, 0, rz=rz), 'fuel' if i % 2 else 'drum'); s.put(b, f'd{i}', 'panel', 'fuel' if i % 2 else 'steel', [box(x, y, .44, .27, .27, .44)], hp=24 if i % 2 else 110)
    b = MB(); M = T(-.1, -.95, .29, 0, 90, 14); barrel(b, M, 'drum', False); s.put(b, 'lying', 'panel', 'steel', [mbox(M, (0, 0, .44), (.26, .26, .44))], hp=110); out.append(s); return out
def cans():
    s = Set('cans'); b = MB(); [(b.box((x, y, .22), (.17, .34, .42), 'olive', (0, 0, r), ch=.02), b.box((x, y, .46), (.03, .22, .025), 'olive', (0, 0, r)), b.lathe([(0, .42), (.03, .42), (.03, .48), (0, .48)], 'iron', 8, M=T(x, y - .1))) for x, y, r in ((0, 0, 4), (.24, .03, -3), (.5, -.02, 8))]; s.put(b, 'c', 'panel', 'fuel', [box(.25, 0, .23, .36, .18, .23)], hp=16); return s
def wheel(b, M, r=.42, w=.17, spokes=True, tyre='rubber'):
    b.lathe([(r * .74, -w / 2), (r * .97, -w / 2), (r, -w / 4), (r, w / 4), (r * .97, w / 2), (r * .74, w / 2), (r * .74, -w / 2)], tyre, 22, M=M @ T(rx=90)); b.lathe([(0, -w * .4), (.1, -w * .4), (.13, -w * .1), (r * .76, -w * .15), (r * .76, w * .15), (.13, w * .1), (.1, w * .4), (0, w * .4)], 'olive', 16, M=M @ T(rx=90)); [b.lathe([(0, -w * .43), (.018, -w * .43), (.018, -w * .3)], 'iron', 6, M=M @ T(rx=90) @ T(math.cos(a) * .075, math.sin(a) * .075, 0)) for a in np.linspace(0, 6.283, 6)[:-1]]
def truckbody(b, wreck=False):
    ol, wd, gl = ('soot', 'soot', None) if wreck else ('olive', 'olive', 'glass'); tilt = T(0, 0, -.12, 2, 1.5, 0) if wreck else I4; B = lambda c, d, mat=ol, r=(0, 0, 0), ch=.02, M=tilt: b.box(c, d, 'rust' if wreck and random.Random(int(c[0] * 97 + c[2] * 31)).random() < .45 else mat, r, ch=ch, M=M)
    for sy in (-1, 1): B((0, sy * .42, .62), (5.0, .09, .15), 'iron' if not wreck else 'rust')
    for x in (-1.7, 0, 1.9): B((x, 0, .62), (.1, .9, .12), 'iron' if not wreck else 'rust')
    # bonnet, wings, cab (front is +x)
    v, f = [], []; pr = [(1.35, .5, .56, 1.42), (2.3, .33, .5, 1.3)]
    for x, w, z0, z1 in pr: v += [(x, -w, z0 + .2), (x, -w, z1 - .14), (x, -w * .72, z1), (x, w * .72, z1), (x, w, z1 - .14), (x, w, z0 + .2)]
    f = [(k, k + 6, k + 7, k + 1)[::-1] for k in range(5)] + [tuple(range(6, 12))]; b.add(v, f, [[(v[k][0], v[k][1] + v[k][2]) for k in g] for g in f], ol if not wreck else 'rust', False, tilt); B((2.33, 0, 1.0), (.06, .62, .62), 'iron', ch=.03); [B((2.37, -.24 + k * .08, 1.0), (.02, .02, .52), 'steel' if not wreck else 'rust', ch=0) for k in range(7)]; [B((1.82, sy * .43, 1.0 + k * .06), (.6, .02, .02), 'dark', (0, 5, 0), 0) for sy in (-1, 1) for k in range(4)]
    for sy in (-1, 1):
        a = np.linspace(-.15, 3.3, 9); P = [(1.95 + math.cos(t) * .56, .44 + math.sin(t) * .56) for t in a]; vv = [(p[0], sy * y, p[1] + (.03 if y > .6 else 0)) for p in P for y in (.5, .84)]; ff = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(8)]; ff = ff if sy < 0 else [g[::-1] for g in ff]; uv = [[(vv[k][0], vv[k][2]) for k in g] for g in ff]; b.add(vv, ff, uv, ol, True, tilt); b.add([(p[0], p[1], p[2] - .015) for p in vv], [g[::-1] for g in ff], [u[::-1] for u in uv], ol, True, tilt); B((.55, sy * .68, .5), (1.75, .3, .04), ol)
        b.lathe([(0, -.1), (.07, -.09), (.115, 0), (.115, .03), (.1, .035)], 'olive' if not wreck else 'rust', 14, M=tilt @ T(2.42, sy * .5, 1.08, ry=90)); not wreck and b.lathe([(0, .02), (.1, .028)][::-1], 'tinwhite', 14, M=tilt @ T(2.42, sy * .5, 1.08, ry=90))
    B((.72, 0, .98), (1.3, 1.36, .75)); B((.12, 0, 1.75), (.05, 1.34, .85)); B((.65, 0, 2.16), (1.2, 1.42, .06), ch=.025)
    for sy in (-1, 1): B((1.28, sy * .64, 1.72), (.06, .06, .86), ol, (0, -7, 0)); B((.72, sy * .69, 1.02), (.9, .03, .68), ol, ch=.02); B((.42, sy * .72, 1.18), (.1, .03, .025), 'steel', ch=0)
    B((.95, 0, .95), (.05, .05, .9), 'iron', (0, -40, 0)) if not wreck else None
    if not wreck: b.box((1.29, 0, 1.76), (.012, 1.24, .74), 'glass', (0, -7, 0), M=tilt); b.lathe([(.17, -.012), (.19, 0), (.17, .012), (.155, 0), (.17, -.012)], 'iron', 16, M=tilt @ T(.92, -.33, 1.5, ry=-50)); b.box((.5, 0, 1.28), (.5, 1.2, .12), 'leather', ch=.03, M=tilt); b.box((.2, 0, 1.55), (.1, 1.2, .45), 'leather', (0, -8, 0), ch=.03, M=tilt)
    # wooden bed
    if not wreck:
        [b.box((-1.3, -.86 + k * .19, .96), (2.7, .18, .04), 'planks', grain=0) for k in range(10)]; [b.box((x, 0, .84), (.1, 1.8, .16), 'wood') for x in (-2.4, -1.3, -.2)]
        for z in (1.08, 1.26, 1.44): [b.box((-1.3, sy * .96, z), (2.74, .03, .165), 'olive', grain=0) for sy in (-1, 1)]; [b.box((x, 0, z), (.03, 1.94, .165), 'olive', grain=1) for x in (-2.66, .06)]
        [b.box((x, sy * .985, 1.2), (.06, .03, .62), 'iron') for sy in (-1, 1) for x in (-2.3, -1.3, -.3)]; pillow(b, -2.6, .0, -.9, .9, 1.0, .12); pillow(b, .1, 1.2, -.68, .68, 2.19, .12); pillow(b, 1.4, 2.25, -.33, .33, 1.31, .07)
    else: [B((x, sy * .9, 1.0), (.06, .04, .5), 'rust', (sy * 9, 6 * x, 0)) for sy in (-1, 1) for x in (-2.3, -1.3, -.3)]; [B((-2.2 + k * .55, .1, .82), (.1, 1.7, .05), 'soot', (4, 3, k * 5)) for k in range(5)]
    for x in (1.95, -1.55):
        for sy in (-1, 1):
            for o in ((0,) if x > 0 else (-.0, -.2)): wheel(b, T(x, sy * (.72 + o), .4 if not wreck else .25, 0 if not wreck else sy * 8, 0, 0), .41, .16, tyre='rubber' if not wreck else 'rust') if not wreck or x > 0 or o == 0 else None
        b.tube([(x, -.7, .4), (x, .7, .4)], .05, 'iron', 8)
def truck():
    s = Set('truck'); b = MB()
    with s.at(T(rz=-90)): truckbody(b); s.put(b, 'body', 'panel', 'steel', [box(1.75, 0, .95, .7, .75, .45), box(.65, 0, 1.25, .62, .7, .9), box(-1.3, 0, .8, 1.36, .97, .2), *[box(-1.3, sy * .95, 1.25, 1.36, .04, .28) for sy in (-1, 1)], box(-2.65, 0, 1.25, .04, .95, .28)], hp=230); w = MB(); truckbody(w, True); s.put(w, 'wreck', 'rubble', 'steel', [box(1.75, 0, .8, .7, .75, .45), box(.65, 0, 1.1, .62, .7, .9), box(-1.3, 0, .65, 1.36, .9, .2)])
    return s
def fieldkitchen():
    s = Set('fieldkitchen'); b = MB(); [wheel(b, T(.1, sy * .72, .5), .5, .09, tyre='iron') for sy in (-1, 1)]; b.tube([(.1, -.72, .5), (.1, .72, .5)], .035, 'iron', 8); b.box((0, 0, .62), (1.5, .9, .08), 'iron', ch=.01); b.box((.05, 0, .92), (1.3, .86, .56), 'olive', ch=.05); [b.lathe([(0, 0), (.3, 0), (.32, .05), (.3, .09), (.18, .14), (0, .16)], 'steel', 20, M=T(x, 0, 1.2)) for x in (-.28, .4)]; [b.tube([(x - .1, 0, 1.38), (x, 0, 1.42), (x + .1, 0, 1.38)], .012, 'iron', 5) for x in (-.28, .4)]; b.tube([(-.72, 0, .95), (-.72, 0, 2.5)], .085, 'iron', 12); b.lathe([(.14, 2.5), (.02, 2.62)], 'iron', 12, M=T(-.72, 0)); b.box((.05, -.44, .8), (.4, .02, .2), 'iron', ch=.004); b.box((.05, -.45, .78), (.3, .01, .05), 'ember'); pole(b, (.75, 0, .6), (2.5, 0, .5), .05); b.box((-.6, .2, .3), (.05, .05, .6), 'wood'); s.put(b, 'k', 'panel', 'steel', [box(.02, 0, .85, .75, .46, .45), *[box(.1, sy * .72, .5, .45, .05, .5) for sy in (-1, 1)]], hp=240); s.mark('smoke', -.72, 0, 2.75); b = MB(); [log(b, 'x', x, x + .5, (.95 + k * .12, .08), .06, int(x * 9) + k, mat='birch', seg=6) for x in (-.6, 0) for k in range(4)]; s.put(b, 'wood', 'panel', 'wood', [box(-.05, 1.13, .08, .5, .3, .08)], hp=10); return s
def campfire():
    s = Set('campfire'); b = MB(); [rock(b, (math.cos(a) * .52, math.sin(a) * .52, .05), .15, int(a * 9), seg=7, rings=4) for a in np.linspace(0, 6.283, 10)[:-1]]; [b.tube([(math.cos(a) * .42, math.sin(a) * .42, .04), (math.cos(a + .3) * .06, math.sin(a + .3) * .06, .3)], .05, 'soot', 7) for a in np.linspace(0, 6.283, 7)[:-1]]; [b.box((R.uniform(-.2, .2), R.uniform(-.2, .2), .06), (.12, .09, .06), 'ember', (R.uniform(0, 90),) * 3) for _ in range(9)]; grid(b, -1.2, 1.2, -1.2, 1.2, lambda x, y: .015 - .05 * max(0, math.hypot(x, y) - .8), 'soot', 8, 8); s.put(b, 'f', 'fixed', 'rock', [box(0, 0, .08, .4, .4, .1)]); s.mark('fire', 0, 0, .2); b = MB(); [log(b, 'x', -.8, .8, (y, .2), .17, int(y * 5) + 9, mat='pinebark', seg=9, M=T(rz=r)) for y, r in ((-1.45, 0), (1.45, 12), (-1.5, 95))]; s.put(b, 'seats', 'panel', 'log', [mbox(T(rz=r), (0, y, .2), (.8, .16, .18)) for y, r in ((-1.45, 0), (1.45, 12), (-1.5, 95))], hp=140); s.mark('lamp', 0, 0, .55); return s
def flagpole():
    s = Set('flagpole'); b = MB(); b.lathe([(.075, -.4), (.07, 1), (.04, 8.4), (0, 8.42)], 'white', 10); b.lathe([(0, 8.4), (.07, 8.45), (.09, 8.52), (.07, 8.6), (0, 8.64)], 'brass', 12); b.tube([(.075, 0, .9), (.06, 0, 8.3)], .006, 'burlap', 4); [rock(b, (math.cos(a) * .42, math.sin(a) * .42, .08), .26, int(a * 7), (1, 1, .8), seg=8, rings=5) for a in np.linspace(0, 6.283, 8)[:-1]]; pillow(b, -.5, .5, -.5, .5, .1, .14); s.put(b, 'p', 'fixed', 'wood', [box(0, 0, 4, .06, .06, 4.4), box(0, 0, .1, .5, .5, .18)]); s.mark('flag', 0, 0, 8.2); return s
def maptable():
    s = Set('maptable'); b = MB(); b.box((0, 0, .82), (1.7, 1.05, .05), 'planks', ch=.008, grain=0); [b.box((sx * .65, sy * .3, .4), (.07, .07, .86), 'wood', (sy * 14, 0, 0)) for sx in (-1, 1) for sy in (-1, 1)]; sign(b, SIGN['map'], (0, 0, 0), .95, .95, T(-.25, 0, .85, rx=-90)); b.box((.6, .15, 1.0), (.4, .28, .32), 'olive', ch=.015); [b.lathe([(.03, 0), (.03, .015), (0, .018)], 'tinwhite', 10, M=T(.5 + k * .1, .008, 1.05, rx=90)) for k in range(3)]; b.box((.6, .008, .93), (.28, .006, .1), 'dark'); b.tube([(.74, .2, 1.16), (.75, .2, 2.7)], .006, 'iron', 4); b.box((.42, -.25, .9), (.09, .2, .1), 'leather', ch=.02); b.lathe([(0, 0), (.035, 0), (.04, .08), (.036, .078), (.031, .008), (0, .008)], 'enamel', 10, M=T(-.7, -.4, .845)); b.box((.15, -.3, .855), (.2, .03, .01), 'red'); s.put(b, 't', 'panel', 'wood', [box(0, 0, .43, .85, .52, .43)], hp=26); return s
def hedgehog():
    s = Set('hedgehog'); b = MB(); 
    for M in (T(0, 0, .62, 35, 45, 0), T(0, 0, .62, 35, -45, 0), T(0, 0, .62, -55, 0, 0)): [b.box(c, z, 'rust', M=M) for c, z in (((0, 0, 0), (.02, .13, 1.75)), ((-.05, 0, 0), (.09, .02, 1.75)) if False else ((0, .065, 0), (.13, .02, 1.75)), ((0, -.065, 0), (.13, .02, 1.75)))]
    s.put(b, 'h', 'fixed', 'steel', [mbox(M, (0, 0, 0), (.07, .08, .87)) for M in (T(0, 0, .62, 35, 45, 0), T(0, 0, .62, 35, -45, 0), T(0, 0, .62, -55, 0, 0))]); return s
def bags(): s = Set('bagpile'); q = random.Random(7); b = MB(); [bag(b, x, y, z, r, q) for x, y, z, r in ((0, 0, .08, 5), (.55, .1, .08, -8), (.25, .3, .08, 80), (.2, .1, .22, 20), (-.4, .3, .08, 60))]; pillow(b, -.2, .6, -.1, .35, .28, .07); s.put(b, 'b', 'panel', 'sandbag', [box(.15, .15, .14, .5, .3, .14)], hp=120); return s
if __name__ == '__main__': main('army', [tent_fi, tent_su, crates, barrels, cans, truck, fieldkitchen, campfire, flagpole, maptable, hedgehog, bags])
