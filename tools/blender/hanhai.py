"""The villages under the Great Wall: halls, side houses, courtyard walls and gates, the station, a pavilion. Run: FF_SUMMER=1 tools/blender/build.sh hanhai.py tang xiang ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eifel import *
HN = {'gate': (0, 0, 512, 224), 'station': (512, 0, 1024, 224), 'beam': (0, 224, 1024, 320), 'beam2': (0, 320, 1024, 368), 'win': (0, 368, 256, 624), 'torn': (256, 368, 512, 624), 'leaf': (512, 368, 704, 752), 'leaf2': (704, 368, 896, 752), 'cpl': (896, 368, 960, 752), 'cpr': (960, 368, 1024, 752), 'slogan': (0, 624, 512, 752), 'tea': (0, 752, 96, 1024), 'wine': (96, 752, 192, 1024), 'drug': (192, 752, 288, 1024), 'inn': (288, 752, 384, 1024), 'grain': (384, 752, 480, 1024), 'innb': (480, 752, 768, 848), 'shop': (480, 848, 768, 944), 'fu': (768, 752, 896, 880), 'time': (896, 752, 1024, 944), 'shou': (768, 880, 896, 1008), 'km': (480, 944, 624, 1024), 'care': (624, 944, 768, 1024), 'crate': (896, 944, 1024, 1024)}
def hn(b, k, c, w, h, M=None): sign(b, HN[k], c, w, h, M, 'hank')
def both(b, k, M, w, h, t=.012):
    """The same picture on either side of a thin panel."""
    hn(b, k, (0, -t, 0), w, h, M); hn(b, k, (0, -t, 0), w, h, M @ T(rz=180))
def pan(s, id, M, x, w, z0, z1, k='win', y=0, hp=7):
    """Wooden lattice with paper: nobody sees through it, everything flies through it."""
    b = MB(); both(b, k, M @ T(x, y, (z0 + z1) / 2), w, z1 - z0); [b.box((x + sg * (w / 2 - .02), y, (z0 + z1) / 2), (.05, .06, z1 - z0), 'lack', ch=0, M=M) for sg in (-1, 1)]; [b.box((x, y, z), (w, .06, .05), 'lack', ch=0, M=M) for z in (z0 + .02, z1 - .02)]; s.put(b, id, 'window', 'wood', [mbox(M, (x, y, (z0 + z1) / 2), (w / 2, .02, (z1 - z0) / 2))], hp=hp)
def wing(s, id, M, x, w, h, z0, hinge, open_=100, y=0, k='leaf2'):
    """Door leaf, standing open to the inside."""
    b = MB(); L = M @ T(x + hinge * w / 2, y, z0) @ T(rz=-hinge * open_) @ T(-hinge * w / 2, 0, h / 2); both(b, k, L, w - .02, h - .02, .024); b.box((0, 0, 0), (w - .02, .045, h - .02), 'lack', ch=0, grain=2, M=L); s.put(b, id, 'door', 'wood', [mbox(L, (0, 0, 0), (w / 2 - .02, .03, h / 2 - .02))], hp=34)
def pillar(b, x, y, z0, z1, r=.13, mat='lack', M=None, stone=True):
    b.tube([(x, y, z0), (x, y, z1)], r, mat, 10, M=M); stone and b.lathe([(0, .16), (r + .03, .16), (r + .09, .09), (r + .07, 0), (0, 0)][::-1], 'trimstone', 10, M=(M or I4) @ T(x, y, z0))
def crest(s, id, x0, x1, z, h=.3, lift=.2, y=0):
    """Ridge of brick and tiles whose ends curl up."""
    n = max(2, round((x1 - x0) / 1.3)); xm, L = (x0 + x1) / 2, (x1 - x0) / 2; zf = lambda x: z + lift * abs((x - xm) / L) ** 5
    for i in range(n):
        a, e = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; b = MB(); m = 2
        for k in range(m):
            p, q = a + (e - a) * k / m, a + (e - a) * (k + 1) / m; zp, zq = zf(p), zf(q)
            for sg in (-1, 1): f = [(p, y + sg * .1, zp - .12), (q, y + sg * .1, zq - .12), (q, y + sg * .1, zq + h), (p, y + sg * .1, zp + h)]; quad(b, f if sg < 0 else f[::-1], 'wallbrick', cell=2)
            b.tube([(p - .01, y, zp + h), (q + .01, y, zq + h)], .115, 'tongwa', 8); b.tube([(p, y - .11, zp + .04), (q, y - .11, zq + .04)], .05, 'tongwa', 5); b.tube([(p, y + .11, zp + .04), (q, y + .11, zq + .04)], .05, 'tongwa', 5)
        for end, x, sg in ((i == 0, x0, -1), (i == n - 1, x1, 1)):
            if end: b.box((x, y, zf(x) + h / 2 - .06), (.03, .2, h + .12), 'wallbrick', ch=0); b.tube([(x - sg * .3, y, zf(x) + h + .02), (x, y, zf(x) + h + .1), (x + sg * .16, y, zf(x) + h + .26), (x + sg * .13, y, zf(x) + h + .42)], .07, 'wallbrick', 7, caps=True)
        s.put(b, f'{id}{i}', 'beam', 'brick', [box((a + e) / 2, y, (zf(a) + zf(e)) / 2 + h / 2, (e - a) / 2, .1, h / 2 + .08)], hp=70)
def verge(s, id, W, D, Z, P, ov, th):
    """Coping of the gable walls: they stand a hand's width above the tiles."""
    t = math.tan(rad(P)); c = math.cos(rad(P))
    for sx in (-1, 1):
        for sy in (-1, 1): b = MB(); L = (D / 2 + ov * .55) / c; M = Matrix.Translation((sx * (W / 2 - th / 2 + .03), 0, Z + D / 2 * t + .06)) @ Matrix.Rotation(rad(-90 if sy < 0 else 90), 4, 'Z') @ Matrix.Rotation(rad(P), 4, 'Y'); b.box((L / 2, 0, .06), (L, th + .06, .2), 'wallbrick', ch=0, grain=0, M=M); b.tube([(0, 0, .16), (L + .03, 0, .16)], .1, 'tongwa', 8, caps=True, M=M); s.put(b, f'{id}{sx}{sy}', 'roof', 'brick', [mbox(M, (L / 2, 0, .06), (L / 2, th / 2, .1))], hp=80)
def jar(b, x, y, z, r=.34, h=.75, M=None, mat='quarry'): b.lathe([(0, .01), (r * .6, 0), (r * .8, h * .2), (r, h * .6), (r * .92, h * .88), (r * .98, h * .96), (r * .94, h), (r * .8, h * .96), (r * .78, h * .8), (0, h * .7)], mat, 14, M=(M or I4) @ T(x, y, z))
def kang(s, id, x0, x1, y0, y1, F, seed=0):
    """The brick bed that is heated from the stove, with mats, quilts and a low table."""
    q = random.Random(seed); b = MB(); h = .56; b.box(((x0 + x1) / 2, (y0 + y1) / 2, F + h / 2), (x1 - x0, y1 - y0, h), 'loess', ch=.03, grain=0); mat_(b, (x0 + x1) / 2, (y0 + y1) / 2, F + h, x1 - x0 - .08, y1 - y0 - .08); b.box((x0 + .02 if x0 > 0 else x1 - .02, (y0 + y1) / 2, F + h), (.07, y1 - y0, .07), 'lack', ch=.01)
    s.put(b, id, 'fixed', 'brick', [box((x0 + x1) / 2, (y0 + y1) / 2, F + h / 2, (x1 - x0) / 2, (y1 - y0) / 2, h / 2)], inner=True); b = MB(); X = (x1 - .42) if x0 > 0 else (x0 + .42)
    for i, m in enumerate(('kangas', 'kangasb', 'kangasg')): pillow(b, X - .34, X + .34, y0 + .12, y0 + 1.1, F + h + .02 + i * .12, .13, seed=i + seed, mat=m, n=4)
    s.put(b, id + 'q', 'panel', 'wood', [box(X, y0 + .6, F + h + .2, .34, .5, .19)], inner=True, hp=14); b = MB(); C = ((x0 + x1) / 2 - .1, y0 + (y1 - y0) * .62); b.box((*C, F + h + .27), (.62, .42, .035), 'lack', ch=.008); [b.box((C[0] + sx * .27, C[1] + sy * .17, F + h + .13), (.045, .045, .25), 'lack', ch=0) for sx in (-1, 1) for sy in (-1, 1)]
    b.lathe([(0, 0), (.05, 0), (.085, .06), (.06, .12), (.03, .13), (0, .15)], 'quarry', 9, M=T(C[0] - .1, C[1], F + h + .29)); [b.lathe([(0, 0), (.02, 0), (.04, .05), (.032, .045), (0, .02)], 'enamel', 8, M=T(C[0] + dx, C[1] + dy, F + h + .29)) for dx, dy in ((.12, .08), (.16, -.09))]; s.put(b, id + 't', 'panel', 'wood', [box(*C, F + h + .16, .3, .2, .15)], inner=True, hp=12)
def zao(s, id, x, y, F, rz=0):
    """Cooking stove of clay with two big iron pans."""
    M = T(x, y, F, rz=rz); b = MB(); b.box((0, 0, .38), (1.5, .75, .76), 'loess', ch=.04, grain=0, M=M); [b.lathe([(0, .02), (.12, .03), (.26, .1), (.31, .14), (.33, .14), (.33, .12)], 'iron', 14, M=M @ T(sx * .37, .02, .7)) for sx in (-1, 1)]; [b.box((sx * .37, -.38, .22), (.24, .02, .22), 'dark', ch=0, M=M) for sx in (-1, 1)]; b.lathe([(0, .1), (.3, .02), (.31, .0), (0, .05)], 'planks', 12, M=M @ T(.37, .02, .84)); s.put(b, id, 'fixed', 'brick', [mbox(M, (0, 0, .4), (.75, .38, .4))], inner=True)
def lantern(s, x, y, z, id='lamp'):
    """Paper lantern hanging from the roof."""
    b = MB(); b.lathe([(.07, -.19), (.15, -.12), (.18, 0), (.15, .12), (.07, .19)], 'lantern', 12, M=T(x, y, z)); [b.lathe([(0, dz - .015), (.08, dz - .015), (.08, dz + .015), (0, dz + .015)], 'lack', 10, M=T(x, y, z)) for dz in (-.2, .2)]; b.tube([(x, y, z + .2), (x, y, z + .75)], .006, 'iron', 4); s.put(b, id, 'window', 'glass', [box(x, y, z, .15, .15, .2)], inner=True, ghost=True, hp=3); s.mark('lamp', x, y, z)
def fang(name, W, D, F, Z, P, out, front, back, nwin=(), ov=.62, seed=0, brick=True):
    """House with solid end walls and a front of timber and paper. front: one letter for every bay from the west: w = window, d = door in the middle of the bay, b = blank. back: doors in the rear wall (place, width, height), nwin: windows there."""
    s = town(name); th = .36; o = Shell(s, W, D, th, 1.9); inn = 'whitel' if brick else 'loess'; g = (F + 1.45, F + 2.25); o.storey(0, F, Z, out, inn, {'n': [(p, .9, *g, {'open': True}) for p in nwin]}, {'n': back}, seed, skip='s', core='wallbrick'); N = o.F['n']
    for i, p in enumerate(nwin): pan(s, f'nw{i}', N, o.u('n', p), .9, *g, 'win' if (i + seed) % 3 else 'torn', .02)
    for i, q in enumerate(back): wing(s, f'nd{i}', N, o.u('n', q[0]), q[1] - .06, q[2] - .02, F, -1 if i % 2 else 1, 98, th / 2 + .0, 'leaf2')
    for d, k in (('e', 1), ('o', 3)): gable2(s, 'g' + d, sides(W, D)[k], D, Z, P, out, inn, th, 4, (), make=mpanel, mat='brick', core='wallbrick', trim=None, seed=seed + k)
    n = len(front); bw = (W - .44) / n; M = T(0, -D / 2 + .2, 0); zs, zh = F + .92, F + 2.28; b = MB(); X = [-W / 2 + .22 + bw * i for i in range(n + 1)]; B = []
    for x in X: xx = max(-W / 2 + .3, min(W / 2 - .3, x)); pillar(b, xx, -D / 2 + .2, F - .1, Z - .02); B.append(box(xx, -D / 2 + .2, (F + Z) / 2, .12, .12, (Z - F) / 2))
    s.put(b, 'post', 'beam', 'wood', B, hp=420)
    b = MB(); b.box((0, -D / 2 + .2, Z - .15), (W - .3, .2, .3), 'lack', ch=0, grain=0); m = max(1, round((W - .3) / 3.0)); [hn(b, 'beam', (-W / 2 + .15 + (W - .3) * (i + .5) / m, -D / 2 + .095, Z - .15), (W - .3) / m, .27) for i in range(m)]; b.box((0, -D / 2 + .2, zh + .05), (W - .4, .12, .1), 'lack', ch=0, grain=0); s.put(b, 'lintel', 'beam', 'wood', [box(0, -D / 2 + .2, Z - .15, W / 2 - .15, .1, .15), box(0, -D / 2 + .2, zh + .05, W / 2 - .2, .06, .05)], hp=260)
    for i, c in enumerate(front):
        a, e = X[i] + .12, X[i + 1] - .12; xm = (a + e) / 2; [pan(s, f'top{i}{k}', M, a + (e - a) * (k + .5) / 2, (e - a) / 2 - .01, zh + .1, Z - .3, 'win' if (i + k + seed) % 4 else 'torn') for k in range(2)] if Z - .3 - zh > .25 else None
        if c == 'w': mpanel(s, f'sill{i}', M, a, e, F, zs, [], out, inn, .3, seed=seed + i, mat='brick', hp=150, core='wallbrick'); b = MB(); b.box((xm, -D / 2 + .2, zs + .025), (e - a, .36, .06), 'lack', ch=.006, grain=0); s.put(b, f'ledge{i}', 'window', 'wood', [box(xm, -D / 2 + .2, zs + .025, (e - a) / 2, .17, .03)], hp=40); [pan(s, f'win{i}{k}', M, a + (e - a) * (k + .5) / 2, (e - a) / 2 - .01, zs + .06, zh, 'torn' if (i * 2 + k + seed) % 3 == 0 else 'win') for k in range(2)]
        elif c == 'b': mpanel(s, f'sill{i}', M, a, e, F, zh, [], out, inn, .3, seed=seed + i, mat='brick', core='wallbrick')
        else:
            dw = 1.56; sidew = (e - a - dw) / 2
            for sg in (-1, 1):
                if sidew > .2: x = xm + sg * (dw + sidew) / 2; mpanel(s, f'sd{i}{sg}', M, x - sidew / 2, x + sidew / 2, F, zs, [], out, inn, .3, seed=seed + i + sg, mat='brick', hp=150, core='wallbrick'); pan(s, f'sp{i}{sg}', M, x, sidew - .01, zs, zh)
                wing(s, f'dl{i}{sg}', M, xm + sg * dw / 4, dw / 2 - .02, zh - F - .02, F, sg, 104, .08)
            b = MB(); b.box((xm, -D / 2 + .2, F + .03), (dw, .16, .06), 'lack', ch=.01, grain=0); [hn(b, k, (xm + sg * (dw / 2 + min(sidew, .5) / 2 + .02), -D / 2 + .03, F + 1.52), .2, 1.2) for k, sg in (('cpr', 1), ('cpl', -1))]; s.put(b, f'thr{i}', 'window', 'wood', [box(xm, -D / 2 + .2, F + .03, dw / 2, .08, .03)], ghost=True, hp=20); s.mark('door', xm, -D / 2 - 1.4, 0)
    simpledeck(s, 'fl', o, F, 'paving', 3, 2, kind='fixed'); collar(s, 'co', W, D, Z, P, n + 1, 1.15); wa(s, W, D, Z, P, ov, seed); verge(s, 've', W, D, Z, P, ov, th)
    b = MB(); B = [foot(b, -W / 2 - .25, W / 2 + .25, -D / 2 - .75, D / 2 + .2, F, 'wallstone')]; [B.extend(steps(b, sides(W, D)[0] @ T(0, -.75, 0), W / 2 + (X[i] + X[i + 1]) / 2, 1.9, F, 2, 'wallstone', run=.34)) for i, c in enumerate(front) if c == 'd']; [B.extend(steps(b, sides(W, D)[2], o.u('n', q[0]), 1.5, F, 2, 'wallstone', run=.34)) for q in back]; s.put(b, 'base', 'fixed', 'rock', B); return s, o, X
def wa(s, W, D, Z, P, ov, seed=0):
    z = tile_roof(s, W, D, Z, P, ov, .02, max(3, round(W / 2.4)), 2, 'tongwa', 'planks', None, 60); crest(s, 'cr', -W / 2 + .02, W / 2 - .02, z + .02); return z
def table8(s, id, x, y, F, rz=0): table(s, id, x, y, F, 1.0, 1.0, rz, .82, 'lack')
def scroll(s, id, M, x, z, k='fu', w=.62, h=1.35):
    b = MB(); b.box((x, 0, z), (w, .012, h), 'linen', ch=0, M=M); hn(b, k, (x, -.009, z + .1), w * .8, w * .8 * (1 if k in ('fu', 'shou') else 2.8), M); [b.tube([(x - w / 2 - .05, 0, z + sg * h / 2), (x + w / 2 + .05, 0, z + sg * h / 2)], .02, 'lack', 6, True, M=M) for sg in (-1, 1)]; s.put(b, id, 'window', 'wood', [mbox(M, (x, 0, z), (w / 2, .02, h / 2))], inner=True, ghost=True, hp=5)
def tang():
    """Main hall of a courtyard: three wide bays, a back door into the lane."""
    F = .36; s, o, X = fang('tang', 10.8, 6.2, F, 3.35, 31, 'wallbrick', 'wdw', [(3.3, 1.12, 2.12)], (-3.4, .1), seed=1); x0, x1, y0, y1 = inner(o); N = T(0, y1 - .03, 0)
    kang(s, 'k', x0, x0 + 2.1, y0 + 1.5, y1, F, 2); table8(s, 't', 0, y1 - .75, F); chair(s, 'c0', -.95, y1 - .7, F, 90, mat='lack'); chair(s, 'c1', .95, y1 - .7, F, -90, mat='lack'); scroll(s, 'sc', N, 0, F + 1.75 + .55, 'shou', .7, 1.0); cupboard(s, 'cu', 1.85 + .1, y1 - .28, F, 0, 1.0, 1.9, mat='lack'); b = MB(); jar(b, x1 - .5, y0 + 1.0, F, .36, .8); jar(b, x1 - .45, y0 + 1.85, F, .3, .65); s.put(b, 'jar', 'panel', 'glass', [box(x1 - .48, y0 + 1.4, F + .35, .34, .8, .35)], inner=True, hp=16)
    goods(s, 'g', [('sack', x1 - .5, .5, F, 1), ('sack', x1 - .9, .75, F, 3)]); lantern(s, 0, 0, F + 2.45); lantern(s, -3.2, .3, F + 2.5, 'lamp2'); return s
def xiang():
    """Side house: a room with a stove and a kang, one for tools."""
    F = .24; s, o, X = fang('xiang', 7.4, 4.7, F, 2.95, 29, 'loess', 'dw', [(1.9, 1.05, 2.05)], (-1.6,), .55, 7, False); x0, x1, y0, y1 = inner(o)
    zao(s, 'z', x0 + .5, y1 - 1.25, F, 90); table8(s, 't', 1.6, -.6, F, 8); bench(s, 'b0', 1.6, -1.35, F, 1.0, 4, mat='lack'); bench(s, 'b1', 2.45, -.5, F, 1.0, 92, mat='lack'); b = MB(); jar(b, x0 + .45, y0 + 1.0, F, .34, .75); [pot(b, x1 - .3, y1 - .4 - i * .45, F, .16) for i in range(2)]; s.put(b, 'jar', 'panel', 'glass', [box(x0 + .45, y0 + 1.0, F + .35, .32, .32, .35)], inner=True, hp=16)
    lantern(s, .4, 0, F + 2.1); return s
def dian():
    """Shop and tea house by the road: open front, counter, tables, room behind for the owner."""
    F = .3; s, o, X = fang('dian', 9.0, 6.6, F, 3.2, 30, 'wallbrick', 'ddw', [(-2.9, 1.1, 2.1), (2.9, 1.1, 2.1)], (0,), .75, 4); x0, x1, y0, y1 = inner(o);
    for i, (k, x) in enumerate((('tea', X[1]), ('wine', X[2]))): b = MB(); y = -3.3 - .42; b.box((x, y, 2.86), (.05, .75, .05), 'lack', ch=0); both(b, k, T(x, y - .1, 2.32, rz=90), .38, 1.0); s.put(b, f'sg{i}', 'window', 'wood', [box(x, y, 2.4, .02, .38, .5)], ghost=True, hp=8)
    counter(s, 'co_', T(x1 - 2.3, .7, F, rz=0), 2.2, 1.0, .5, 'lack', 'planks', True, 60); cupboard(s, 'sh', 1.35, y1 - .28, F, 0, 1.1, 1.9, mat='lack')
    for i, (x, y) in enumerate(((-2.6, -1.3), (-2.7, 1.0), (.4, -1.4))): table8(s, f't{i}', x, y, F, 5 * i); bench(s, f'b{i}a', x, y - .82, F, 1.0, 3 - 4 * i, mat='lack'); bench(s, f'b{i}b', x + .02, y + .84, F, 1.0, 2 * i, mat='lack')
    b = MB(); [jar(b, x1 - .42, y0 + .8 + i * .72, F, .3, .7) for i in range(3)]; s.put(b, 'jar', 'panel', 'glass', [box(x1 - .42, y0 + 1.5, F + .33, .3, 1.0, .33)], inner=True, hp=18); lantern(s, -2.6, -.2, F + 2.3); lantern(s, 1.6, -.6, F + 2.3, 'lamp2'); return s
def cope(b, x0, x1, z, M=None, th=.3):
    """Little tiled roof on top of a wall."""
    n = max(1, round((x1 - x0) / 2)); t = .2
    for i in range(n):
        a, e = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; w = th / 2 + .12
        for sg in (-1, 1): f = [(a, sg * w, z), (e, sg * w, z), (e, 0, z + t), (a, 0, z + t)]; uv = [(a, 0), (e, 0), (e, w * 1.3), (a, w * 1.3)]; quad(b, f if sg < 0 else f[::-1], 'tongwa', M, uv if sg < 0 else uv[::-1], 9); g = [(a, sg * w, z - .06), (e, sg * w, z - .06), (e, sg * w, z), (a, sg * w, z)]; quad(b, g if sg < 0 else g[::-1], 'tongwa', M, [(a, 0), (e, 0), (e, .06), (a, .06)], 9); u = [(a, sg * w, z - .06), (a, 0, z - .06), (e, 0, z - .06), (e, sg * w, z - .06)]; quad(b, u if sg < 0 else u[::-1], 'wallbrick', M, cell=9)
        b.tube([(a, 0, z + t + .01), (e, 0, z + t + .01)], .07, 'tongwa', 6, M=M)
def qiang(name, L=4.0, h=2.15, out='loess', gap=None, seed=0, moon=False, low=None):
    """Wall round a courtyard: brick foot, clay above, tiles on top. moon: a round gate. low: height at each end where it has fallen."""
    s = Set(name); th = .34; n = max(1, round(L / 2)); M = T(-L / 2, 0, 0); top = (lambda x: h) if not low else (lambda x: low[0] + (low[1] - low[0]) * x / L + .16 * nz(x * 2.3, seed))
    if moon:
        R = 1.12; c = 1.22; b = MB(); m = 24; P = [(L / 2 + R * math.sin(k / m * 6.2832), c + R * math.cos(k / m * 6.2832)) for k in range(m + 1)]
        def rim(x, z): d = (x - L / 2, z - c); f = min((L / 2) / abs(d[0]) if abs(d[0]) > 1e-6 else 9, ((h - c) if d[1] > 0 else c + .3) / abs(d[1]) if abs(d[1]) > 1e-6 else 9); return (L / 2 + d[0] * f, c + d[1] * f)
        for k in range(m):
            p, q = P[k], P[k + 1]; a, e = rim(*p), rim(*q); F4 = [p, q, e, a]
            for sg in (-1, 1): f = [(x, sg * th / 2, z) for x, z in F4]; quad(b, f if sg < 0 else f[::-1], out, M, cell=9)
            if abs(a[0] - e[0]) > .01 and abs(a[1] - e[1]) > .01: K = (0 if a[0] < L / 2 else L, h if a[1] > c else -.3); [b.add([(a[0], sg * th / 2, a[1]), (K[0], sg * th / 2, K[1]), (e[0], sg * th / 2, e[1])], [(0, 1, 2) if (sg < 0) == ((K[0] - a[0]) * (e[1] - a[1]) - (K[1] - a[1]) * (e[0] - a[0]) > 0) else (2, 1, 0)], [[(a[0], a[1]), (K[0], K[1]), (e[0], e[1])][:: 1 if (sg < 0) == ((K[0] - a[0]) * (e[1] - a[1]) - (K[1] - a[1]) * (e[0] - a[0]) > 0) else -1]], out, False, M) for sg in (-1, 1)]
            g = lambda r, y: [(L / 2 + r * math.sin(t / m * 6.2832), y, c + r * math.cos(t / m * 6.2832)) for t in (k, k + 1)]; quad(b, (g(R - .02, -th / 2 - .055) + g(R - .02, th / 2 + .055)[::-1])[::-1], 'wallstone', M, [(k * .29, 0), (k * .29 + .29, 0), (k * .29 + .29, .4), (k * .29, .4)][::-1], 9)
            for sg in (-1, 1):
                i0, i1 = g(R - .02, sg * (th / 2 + .055)); o0, o1 = g(R + .14, sg * (th / 2 + .055)); f = [i0, i1, o1, o0]; uv = [(k * .29, 0), (k * .29 + .29, 0), (k * .29 + .29, .16), (k * .29, .16)]; quad(b, f if sg < 0 else f[::-1], 'wallstone', M, uv if sg < 0 else uv[::-1], 9)
                w0, w1 = g(R + .14, sg * th / 2); f = [o0, o1, w1, w0]; quad(b, f if sg < 0 else f[::-1], 'wallstone', M, uv if sg < 0 else uv[::-1], 9)  # the ring stands out from the wall
        zs = [-.3, c - R, c - R + .06, c - R + .16, c - R + .28, .5]; ins = lambda z: L / 2 - math.sqrt(max(0, (R + .05) ** 2 - (c - z) ** 2)) if z > c - R - .05 else L / 2
        for z0, z1 in zip(zs, zs[1:]):  # a foot of brick, like the walls on either side
            for sg in (-1, 1):
                y = sg * (th / 2 + .03); l = [(0, y, z0), (ins(z0), y, z0), (ins(z1), y, z1), (0, y, z1)]; r = [(L - ins(z0), y, z0), (L, y, z0), (L, y, z1), (L - ins(z1), y, z1)]
                for f in (l, r): quad(b, f if sg < 0 else f[::-1], 'wallbrick', M, cell=1)
        for sg in (-1, 1):
            for x0, x1 in ((0, ins(.5)), (L - ins(.5), L)): f = [(x0, sg * (th / 2 + .03), .5), (x1, sg * (th / 2 + .03), .5), (x1, sg * th / 2, .5), (x0, sg * th / 2, .5)]; quad(b, f if sg < 0 else f[::-1], 'wallbrick', M, cell=9)
            for x, e in ((0, -1), (L, 1)): f = [(x, sg * (th / 2 + .03), -.3), (x, sg * th / 2, -.3), (x, sg * th / 2, .5), (x, sg * (th / 2 + .03), .5)]; quad(b, f if sg * e > 0 else f[::-1], 'wallbrick', M, cell=9)
        [quad(b, [(x, sg * th / 2, -.3), (x, -sg * th / 2, -.3), (x, -sg * th / 2, h), (x, sg * th / 2, h)], out, M) for x, sg in ((0, 1), (L, -1))]; cope(b, 0, L, h, M, th); B = []
        for sg in (-1, 1): e = L / 2 + sg * L / 2; w = (L / 2 - .92) / 2; B += [mbox(M, (e - sg * w, 0, h / 2), (w, th / 2, h / 2 + .1)), mbox(M, (L / 2 + sg * .75, 0, h - .06), (.22, th / 2, .24))]
        B.append(mbox(M, (L / 2, 0, h + .1), (L / 2, th / 2, .1))); s.put(b, 'w', 'fixed', 'brick', B); return s
    for i in range(n):
        a, e = L * i / n, L * (i + 1) / n; mpanel(s, f'f{i}', M, a, e, -.4, .5, [], 'wallbrick', 'wallbrick', th + .06, seed=seed + i, mat='brick', hp=200, ends=(i == 0, i == n - 1), core='wallbrick'); mpanel(s, f'w{i}', M, a, e, .5, top, [], out, out, th, seed=seed + i * 3, mat='brick', hp=110, ends=(i == 0, i == n - 1), core='wallbrick')
        if not low: b = MB(); cope(b, a, e, h, M, th); s.put(b, f'c{i}', 'roof', 'brick', [mbox(M, ((a + e) / 2, 0, h + .07), ((e - a) / 2, th / 2, .1))], hp=40)
    return s
def qiang_a(): return qiang('qiang_a')
def qiang_b(): return qiang('qiang_b', 2.0, seed=3)
def qiang_c(): return qiang('qiang_c', 4.0, low=(1.9, .75), seed=6)
def yuemen(): return qiang('yuemen', 4.0, 2.75, moon=True)
def menlou():
    """Gate of a courtyard: two pillars of brick, a roof, two heavy leaves standing open."""
    s = Set('menlou'); W, D, F, Z, P = 3.3, 1.7, .16, 2.75, 32; b = MB(); B = []; 
    for sg in (-1, 1): b.box((sg * (W / 2 - .3), 0, (Z - .4) / 2), (.6, D - .3, Z + .4), 'wallbrick', ch=0, grain=0); B.append(box(sg * (W / 2 - .3), 0, Z / 2, .3, D / 2 - .15, Z / 2)); b.box((sg * (W / 2 - .3), 0, .1), (.7, D - .2, .5), 'wallstone', ch=.02, grain=0)
    b.box((0, 0, F / 2 - .1), (W - 1.1, D + .2, F + .2), 'wallstone', ch=.015, grain=0); B.append(box(0, 0, F / 2 - .1, W / 2 - .55, D / 2 + .1, F / 2 + .1)); s.put(b, 'p', 'fixed', 'brick', B)
    b = MB(); b.box((0, 0, Z - .16), (W - 1.0, .22, .32), 'lack', ch=0, grain=0); hn(b, 'beam2', (0, -.115, Z - .16), W - 1.2, .28); hn(b, 'beam2', (0, -.115, Z - .16), W - 1.2, .28, T(rz=180)); s.put(b, 'l', 'beam', 'wood', [box(0, 0, Z - .16, W / 2 - .5, .11, .16)], hp=160); [wing(s, f'd{sg}', T(0, 0, 0), sg * .52, 1.0, Z - .4 - F, F, sg, 96, .05, 'leaf') for sg in (-1, 1)]
    z = tile_roof(s, W, D, Z, P, .42, .22, 2, 1, 'tongwa', 'planks', None, 60); crest(s, 'cr', -W / 2 - .2, W / 2 + .2, z + .02, .24, .16); [gable2(s, f'g{k}', sides(W, D)[k], D, Z, P, 'wallbrick', 'wallbrick', .2, 2, (), make=mpanel, mat='brick', core='wallbrick', trim=None) for k in (1, 3)]; b = MB(); [hn(b, k, (sg * (W / 2 - .3), -(D / 2 - .15) - .008, 1.45), .24, 1.44) for k, sg in (('cpr', 1), ('cpl', -1))]; s.put(b, 'cp', 'window', 'wood', [box(sg * (W / 2 - .3), -(D / 2 - .14), 1.45, .12, .01, .7) for sg in (-1, 1)], ghost=True, hp=5); return s
def ting():
    """Pavilion: four red pillars, painted beams, a roof whose corners swing up."""
    s = Set('ting'); W = 3.5; Z = 2.75; P = 33; ov = .75; a = W / 2 - .18
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): b = MB(); pillar(b, sx * a, sy * a, 0, Z, .13); s.put(b, f'p{i}', 'beam', 'wood', [box(sx * a, sy * a, Z / 2, .12, .12, Z / 2)], hp=340)
    b = MB(); B = []
    for k in range(4): M = T(rz=90 * k); b.box((0, -a, Z - .13), (2 * a, .16, .26), 'lack', ch=0, grain=0, M=M); hn(b, 'beam', (0, -a - .085, Z - .13), 2 * a - .24, .25, M); hn(b, 'beam', (0, -a - .085, Z - .13), 2 * a - .24, .25, M @ T(0, -2 * a, 0) @ T(rz=180)); B.append(mbox(M, (0, -a, Z - .13), (a, .08, .13)))
    s.put(b, 'l', 'beam', 'wood', B, hp=260); X = W / 2 + ov; t = math.tan(rad(P)); zt = Z + (W / 2) * t + .1; n, m = 8, 6
    def zf(x, r): u = abs(x) / max(1e-6, r); return zt - (zt - (Z - ov * t * .55)) * (r / X) ** .82 + .42 * u ** 4 * (r / X) ** 3
    for k in range(4):
        M = T(rz=90 * k); b = MB(); v = []; uv = []
        for j in range(m + 1):
            r = .12 + (X - .12) * j / m
            for i in range(n + 1): x = r * (-1 + 2 * i / n); v.append((x, -r, zf(x, r))); uv.append((x, -r * 1.22))
        f = [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(m) for i in range(n)]; b.add(v, f, [[uv[q] for q in g] for g in f], 'tongwa', True, M); b.add([(x, y, z - .07) for x, y, z in v], [g[::-1] for g in f], [[uv[q] for q in g[::-1]] for g in f], 'planks', True, M); e = v[-(n + 1):]
        for i in range(n): p, q = e[i], e[i + 1]; quad(b, [(p[0], p[1], p[2] - .09), (q[0], q[1], q[2] - .09), (q[0], q[1], q[2] + .04), (p[0], p[1], p[2] + .04)], 'tongwa', M, [(p[0], 0), (q[0], 0), (q[0], .1), (p[0], .1)], 9)
        b.tube([(r_ + (.1 if j == m else 0), -r_ - (.1 if j == m else 0), zf(r_, r_) + .06 + (.08 if j == m else 0)) for j in range(m + 1) for r_ in [.12 + (X - .12) * j / m]], .085, 'tongwa', 7, caps=True, M=M); bx = [mbox(M, (0, -X * (j + .5) / 3, (zf(0, X * (j + .02) / 3) + zf(0, X * (j + 1) / 3)) / 2 - .02), (X * (j + .7) / 3, X / 6, .1)) for j in range(3)]; s.put(b, f'r{k}', 'roof', 'brick', bx, hp=90)
    b = MB(); b.lathe([(0, -.1), (.22, -.08), (.24, .04), (.12, .1), (.2, .24), (.22, .34), (.14, .46), (.05, .52), (.03, .66), (0, .68)], 'wallstone', 12, M=T(0, 0, zt)); s.put(b, 'knob', 'beam', 'brick', [box(0, 0, zt + .25, .2, .2, .35)], hp=60); return s
def chezhan():
    """The little station of 1908: grey brick, white bands round arched windows, waiting room, ticket office and a room for the stationmaster."""
    s = town('chezhan'); W, D, F, Z, P = 14.4, 7.0, .5, 4.1, 31; o = Shell(s, W, D, .4, 1.8); x0, x1, y0, y1 = inner(o); K = dict(rev='whitel', frame='greentrim', kind='T', style='key', orn='whitel', sill='trimstone', arch=.22); g = (F + .95, F + 2.75)
    w = {'s': [(-5.4, 1.1, *g, K), (-2.4, 1.1, *g, K), (2.4, 1.1, *g, K), (5.4, 1.1, *g, K)], 'n': [(-5.4, 1.1, *g, K), (-1.6, 1.1, *g, K), (1.6, 1.1, *g, K)], 'e': [(0, 1.1, *g, K)], 'o': [(0, 1.1, *g, K)]}; d = {'s': [(0, 1.7, 2.6)], 'n': [(4.4, 1.15, 2.3), (-3.6, 1.15, 2.3)]}
    o.storey(0, F, Z, 'wallbrick', 'whitel', w, d, 3, core='wallbrick'); cdoor(s, 'ds', o.F['s'], o.u('s', 0), 1.7, 2.6, .4, F, 'greentrim', 94, double=True, light=.5); cdoor(s, 'dn', o.F['n'], o.u('n', 4.4), 1.15, 2.3, .4, F, 'greentrim', 94); cdoor(s, 'dm', o.F['n'], o.u('n', -3.6), 1.15, 2.3, .4, F, 'greentrim', 94, hinge=1)
    for dd, k in (('e', 1), ('o', 3)): gable2(s, 'g' + dd, sides(W, D)[k], D, Z, P, 'wallbrick', 'planks', .4, 4, (), make=mpanel, mat='brick', core='wallbrick', trim=None, seed=k)
    inwall(s, 'i0', T(-3.0, y0, rz=90), y1 - y0, F, Z, [(3.1, 1.1, 2.15)], 'whitel', 'whitel', .18, 3); inwall(s, 'i1', T(3.3, y0, rz=90), y1 - y0, F, Z, [(2.2, 1.1, 2.15)], 'whitel', 'whitel', .18, 4); simpledeck(s, 'fl', o, F, 'paving', 4, 2, kind='fixed'); simpledeck(s, 'ce', o, Z, 'planks', 4, 2, ceiling='whitel', hp=80); z = tile_roof(s, W, D, Z, P, .55, .02, 6, 2, 'tongwa', 'planks', None, 60); crest(s, 'cr', -W / 2, W / 2, z + .02, .3, .12); verge(s, 've', W, D, Z, P, .55, .4); stack(s, 'ka', 4.8, 1.0, Z, Z + 2.9, .6, .5, 'wallbrick', 1)
    b = MB(); sh = o; moulding(b, sh, Z - .28, [(0, .06, .05), (.06, .2, .09), (.2, .26, .04)], 'whitel', 'sn'); moulding(b, sh, F + .5, [(0, .13, .04)], 'whitel', 'seno', {q: [(o.u(q, x) - w2 / 2 - .1, o.u(q, x) + w2 / 2 + .1) for x, w2, _ in d[q]] for q in d}); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, 'wallstone')] + steps(b, sides(W, D)[0], o.u('s', 0), 2.6, F, 3, 'wallstone', run=.34) + steps(b, sides(W, D)[2], o.u('n', 4.4), 1.7, F, 3, 'wallstone', run=.34) + steps(b, sides(W, D)[2], o.u('n', -3.6), 1.7, F, 3, 'wallstone', run=.34); s.put(b, 'base', 'fixed', 'rock', B)
    b = MB(); hn(b, 'station', (0, -D / 2 - .07, F + 3.05), 1.75, .62); b.box((0, -D / 2 - .035, F + 3.05), (1.85, .06, .7), 'greentrim', ch=.008, grain=0); s.put(b, 'sign', 'window', 'wood', [box(0, -D / 2 - .04, F + 3.05, .9, .04, .35)], ghost=True, hp=14)
    bench(s, 'b0', -1.6, y1 - .3, F, 2.0, 0, mat='greentrim'); bench(s, 'b1', 1.4, y1 - .3, F, 2.0, 0, mat='greentrim'); desk(s, 'dk', 5.6, -1.6, F, 1.5, .75, 90); chair(s, 'c0', 4.7, -1.5, F, -90, mat='greentrim'); cupboard(s, 'cu', 6.0, y1 - .3, F, 0, 1.0, 2.0, mat='greentrim'); desk(s, 'dk2', -5.2, -2.0, F, 1.5, .75, 0); chair(s, 'c1', -5.2, -1.2, F, 180, mat='greentrim'); bed(s, 'bd', x0 + .6, 1.6, F, 0); roundstove(s, 'of', -2.6, 2.6, F, Z - F - .05, .26, 200)
    M = T(0, y1 - .04, 0); b = MB(); hn(b, 'time', (0, 0, F + 1.75), .7, 1.05, M); s.put(b, 'tt', 'window', 'wood', [mbox(M, (0, 0, F + 1.75), (.35, .01, .52))], inner=True, ghost=True, hp=4); bulb(s, 0, 0, F + 2.7, 'lamp'); bulb(s, 5.2, 0, F + 2.7, 'lamp2'); bulb(s, -5.2, 0, F + 2.7, 'lamp3'); s.mark('door', 0, -D / 2 - 1.8, 0); return s
if __name__ == '__main__': main('hanhai', [tang, xiang, dian, qiang_a, qiang_b, qiang_c, yuemen, menlou, ting, chezhan])
