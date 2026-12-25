"""Town houses one cannot enter: thick walls, real window frames, painted rooms behind the glass. Run: FF_SUMMER=1 tools/blender/build.sh kulissit.py talo_a talo_b ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitcity import *
from viipuri import inner
CORNER = False  # a house on a street corner: its sides are seen, so they get windows and mouldings as well
def corner(f):
    """The same house for a street corner; its name ends in 2."""
    def g():
        global CORNER; CORNER = True
        try: return f()
        finally: CORNER = False
    g.__name__ = f.__name__ + '2'; return g
nm = lambda n: n + '2' if CORNER else n
on = lambda o: 'seno' if CORNER else o
def attic(s, W, D, z, w=.8, h=1.2, off=1.15, orn='whitel', frame='white'):
    """Two small windows in each gable of a corner house."""
    if not CORNER: return
    b = MB()
    for d in (1, 3):
        M = sides(W, D)[d]
        for p in (D / 2 - off, D / 2 + off): ybox(b, p - w / 2, p + w / 2, -.02, .02, z, z + h, 'dark', M); [ybox(b, p + sg * (w / 2 + .06) - .06, p + sg * (w / 2 + .06) + .06, -.07, .02, z - .02, z + h + .12, orn, M) for sg in (-1, 1)]; ybox(b, p - w / 2 - .12, p + w / 2 + .12, -.09, .02, z + h, z + h + .13, orn, M); ybox(b, p - w / 2 - .14, p + w / 2 + .14, -.13, .02, z - .09, z, 'trimstone', M); ybox(b, p - .03, p + .03, -.045, .0, z, z + h, frame, M); ybox(b, p - w / 2, p + w / 2, -.045, .0, z + h * .62, z + h * .62 + .055, frame, M)
    s.put(b, 'attic', 'fixed', 'concrete', [mbox(sides(W, D)[d], (D / 2, 0, z + h / 2), (off + w / 2, .05, h / 2)) for d in (1, 3)])
def walls(s, W, D, L, outs, south, north, secs=3, side=None, flank=None, **k):
    """All four walls, storey by storey. south, north(i, z) -> windows as (place from the middle, width, bottom, top[, options])."""
    S, E, N, O = sides(W, D)
    for i, (z0, z1) in enumerate(zip(L, L[1:])):
        o = outs[min(i, len(outs) - 1)]; st = k.get('styles', ['band'])[min(i, len(k.get('styles', ['band'])) - 1)]; kw = dict(frame=k.get('frame', 'white'), orn=k.get('orn', 'whitel'), sill='trimstone')
        mock(s, f's{i}', S, W, z0, z1, [(w[0] + W / 2, *w[1:]) for w in south(i, z0)], o, secs, style=st, seed=i * 7 + 1, **kw); mock(s, f'n{i}', N, W, z0, z1, [(W / 2 - w[0], *w[1:]) for w in north(i, z0)], o, secs, style='none', seed=i * 7 + 3, **kw)
        for d, M in (('e', E), ('o', O)): mock(s, f'{d}{i}', M, D, z0, z1, [(w[0] + D / 2, *w[1:]) for w in (side or flank)(i, z0)] if side or (CORNER and flank) else [], o, 2, style=st if CORNER and flank else 'none', seed=i * 7 + 5, **kw)
def foots(s, W, D, F, mat='ashlar', portals=()):
    """Stone foot, and closed doors: (side, place, width, height, colour)."""
    b = MB(); s.put(b, 'base', 'fixed', 'rock', [foot(b, -W / 2, W / 2, -D / 2, D / 2, F, mat, .05)])
def portal(s, id, M, x, w, h, z, mat='brown', orn='trimstone', ped=True):
    """Stone frame round a closed door."""
    b = MB(); [ybox(b, x + sg * (w / 2 + .02), x + sg * (w / 2 + .3), -.13, .03, z - .25, z + h + .02, orn, M, ch=.015) for sg in (-1, 1)]; ybox(b, x - w / 2 - .42, x + w / 2 + .42, -.2, .03, z + h, z + h + .2, orn, M, ch=.015); ybox(b, x - w / 2 - .3, x + w / 2 + .3, -.5, .02, z - .35, z - .02, 'granite', M, ch=.02); B = [mbox(M, (x, -.24, z - .18), (w / 2 + .3, .26, .17))]
    if ped: b.prism([(-w / 2 - .42, 0), (w / 2 + .42, 0), (0, .55)], .22, orn, M @ T(x, -.09, z + h + .2, rz=90), ch=.015)
    [b.sphere((x + sg * .1, .04, z + 1.05), .035, 'brass', 8, 6, M=M) for sg in (-1, 1)]; s.put(b, id, 'fixed', 'rock', B)
ax = lambda n, step, c=0: [c + (i - (n - 1) / 2) * step for i in range(n)]
def talo_a():
    """Four floors, new renaissance: cut stone below, gables over the windows, a heavy cornice."""
    s = town(nm('talo_a')); W, D, L = 14.0, 11.0, [.3, 4.3, 8.0, 11.4, 14.5]; X = ax(6, 2.28); sh = Shell(s, W, D); dr = X[1]
    front = lambda i, z: [(p, 1.2, z + .95, z + 2.95, dict(board=1) if (k + i) % 3 else {'board': 1}) for k, p in enumerate(X) if p != dr] + [(dr, 1.5, z, z + 2.7, dict(shut='brown', style='none'))] if i == 0 else [(p, 1.15, z + .75, z + (2.75, 2.6, 2.3)[i - 1]) for p in X]
    walls(s, W, D, L, ['ashlar', 'ochrel'], front, lambda i, z: [(p, 1.05, z + .95, z + 2.5, dict(board=1) if i == 0 else {}) for p in ax(4, 3.3)], styles=['key', 'ped', 'head', 'band'], flank=lambda i, z: [(p, 1.15, z + .95, z + 2.95, dict(board=1)) if i == 0 else (p, 1.1, z + .75, z + (2.75, 2.6, 2.3)[i - 1]) for p in ax(3, 3.1)]); portal(s, 'por', sides(W, D)[0], dr + W / 2, 1.5, 2.7, L[0]); b = MB(); moulding(b, sh, L[1] - .3, [(0, .16, .1), (.16, .32, .2)], 'trimstone', 'seno'); moulding(b, sh, L[2] - .16, [(0, .14, .08)], 'whitel', on('sn')); moulding(b, sh, L[4] - .5, [(0, .14, .08), (.14, .3, .22), (.3, .42, .42), (.42, .5, .5)], 'whitel', on('sn')); dentils(b, sh, L[4] - .36, 'whitel', 's', .16, .44, .34, .16); quoins(b, sh, L[1] + .04, L[4] - .52, 'whitel', ('se', 'so', 'ne', 'no') if CORNER else ('se', 'so'), .42); hoops(s, b, 'band', 'stone')
    zr = fixedroof(s, 'roof', W, D, L[4], 24, .3, 'tinred', 'trimstone', False, hatch=((3.4, -1, .5),)); stacks(s, 'ch', [(-4.0, 1.2, L[4] + 1.4, zr + 1.3, 1.5, .6), (4.4, 1.2, L[4] + 1.4, zr + 1.3, 1.5, .6)], pots=3); pipe(s, 'rp', -W / 2 + .3, -D / 2, .1, L[4] - .5); foots(s, W, D, L[0]); return s
def talo_b():
    """Three floors, about 1905: rough stone below, light plaster, a round bay with its own roof and a curved gable."""
    s = town(nm('talo_b')); W, D, L = 12.6, 10.4, [.3, 4.2, 7.7, 11.0]; sh = Shell(s, W, D); c = -2.9
    front = lambda i, z: [(-4.9, 1.0, z + .95, z + 2.7, dict(board=1)), (-2.9, 1.9, z + .8, z + 2.9, dict(board=1)), (3.0, 1.9, z + .8, z + 2.9, dict(board=1)), (5.1, 1.0, z + .95, z + 2.7, dict(board=1)), (.2, 1.6, z, z + 2.8, dict(shut='greentrim', style='none'))] if i == 0 else [(-5.4, .7, z + .9, z + 2.5), (0, .95, z + .85, z + 2.6), (2.2, .95, z + .85, z + 2.6), (3.35, .95, z + .85, z + 2.6), (5.3, .8, z + .85, z + 2.6)]
    walls(s, W, D, L, ['boulder', 'whitel'], front, lambda i, z: [(p, 1.05, z + .95, z + 2.5, dict(board=1) if i == 0 else {}) for p in ax(3, 3.8)], styles=['rough', 'key', 'band'], orn='greyl', frame='greentrim', flank=lambda i, z: [(p, 1.0, z + .95, z + 2.7, dict(board=1)) if i == 0 else (p, .95, z + .85, z + 2.6) for p in ax(3, 3.0)]); attic(s, W, D, L[3] + .75, orn='greyl', frame='greentrim'); portal(s, 'por', sides(W, D)[0], .2 + W / 2, 1.6, 2.8, L[0], orn='granite', ped=False); C = (c, -D / 2 + .3); dg = [180 + 45 * k for k in range(5)]; oriel(s, 'or', C, 1.65, dg, [L[1], L[2], L[3] + .3], 'whitel', mat='thick', hp=None, orn='greyl', frame='greentrim', win=(.78, .85, 2.6)); spire(s, 'sp', C, [(1.95, L[3] + .25), (1.97, L[3] + .36), (1.75, L[3] + .9), (1.2, L[3] + 1.6), (.95, L[3] + 2.4), (.3, L[3] + 3.6), (.05, L[3] + 4.5)], 'tingreen')
    b = MB(); moulding(b, sh, L[1] - .2, [(0, .2, .1)], 'granite', on('sn')); moulding(b, sh, L[3] - .3, [(0, .14, .1), (.14, .3, .26)], 'greyl', on('sn')); hoops(s, b, 'band', 'stone'); zr = fixedroof(s, 'roof', W, D, L[3], 38, .35, 'tiles', 'trimstone', False); showgable(s, 'sg', 2.8, -D / 2, L[3], [(2.2, 0), (2.2, .9), (1.8, 1.05), (1.55, 1.9), (1.0, 2.5), (.5, 2.75), (0, 2.8)], .4, 'whitel', 'greyl', 'tiles', 38); stacks(s, 'ch', [(-4.6, 1.4, L[3] + 2.2, zr + .9, 1.1, .6), (4.6, .9, L[3] + 2.6, zr + .9, 1.1, .6)]); pipe(s, 'rp', W / 2 - .3, -D / 2, .1, L[3] - .35); foots(s, W, D, L[0], 'granite'); return s
def talo_c():
    """Two long, calm floors from the time of the emperors: white pilasters and a flat gable in the middle."""
    s = town('talo_c'); W, D, L = 16.4, 10.0, [.5, 4.1, 7.5]; X = ax(7, 2.25); sh = Shell(s, W, D); SO = sides(W, D)[0]
    front = lambda i, z: [(p, 1.15, z + .85, z + 2.6, dict(board=1)) for p in X if p != 0] + [(0, 1.5, z, z + 2.7, dict(shut='tealv', style='none'))] if i == 0 else [(p, 1.15, z + .75, z + 2.65) for p in X]
    walls(s, W, D, L, ['ochrel'], front, lambda i, z: [(p, 1.1, z + .9, z + 2.5, dict(board=1) if i == 0 else {}) for p in ax(5, 3.1)], styles=['band', 'head'], side=lambda i, z: [(p, 1.1, z + .9, z + 2.5, dict(board=1) if i == 0 else {}) for p in (-2.4, 2.4)]); portal(s, 'por', SO, W / 2, 1.5, 2.7, L[0]); b = MB(); moulding(b, sh, L[1] - .14, [(0, .16, .07)], 'whitel', 'seno'); moulding(b, sh, L[2] - .44, CORNICE, 'whitel', 'seno'); [ybox(b, W / 2 + p - .24, W / 2 + p + .24, -.1, .02, L[1] + .02, L[2] - .44, 'whitel', SO) for p in (-3.38, -1.12, 1.12, 3.38)]; quoins(b, sh, L[0], L[2] - .46, 'whitel', ('se', 'so', 'ne', 'no'), .42); hoops(s, b, 'band', 'stone')
    zr = fixedroof(s, 'roof', W, D, L[2], 29, .4, 'tinred', 'trimstone', True, hatch=((-4.4, -1, .45), (4.4, -1, .45))); b = MB(); a = 3.75; h = 1.55; V = [(-a, -D / 2 - .1, L[2]), (a, -D / 2 - .1, L[2]), (0, -D / 2 - .1, L[2] + h)]; b.add(V, [(0, 1, 2)], [[(p[0], p[2]) for p in V]], 'ochrel', False); [strut(b, (sg * (a + .35), -D / 2 - .16, L[2] + .02), (0, -D / 2 - .16, L[2] + h + .1), .3, .16, 'whitel') for sg in (-1, 1)]; ybox(b, -a - .4, a + .4, -D / 2 - .34, -D / 2 + .1, L[2] - .06, L[2] + .08, 'whitel'); b.lathe([(.42, 0), (.46, .07), (.36, .09), (.36, .02), (0, .02)], 'whitel', 18, M=T(0, -D / 2 - .1, L[2] + .6, rx=90))
    for sg in (-1, 1): q = [(sg * (a + .4), -D / 2 - .3, L[2] + .06), (0, -D / 2 - .3, L[2] + h + .2), (0, -D / 2 + (h + .2) / math.tan(rad(29)), L[2] + h + .2), (sg * (a + .4), -D / 2 + .1, L[2] + .06)]; uv = [(0, 0), (0, 4), (3, 4), (.4, 0)]; b.add(q, [(0, 1, 2, 3) if sg < 0 else (3, 2, 1, 0)], [uv if sg < 0 else uv[::-1]], 'tinred', False)
    s.put(b, 'ped', 'fixed', 'concrete', [box(0, -D / 2 + .7, L[2] + .5, 2.2, .8, .5)]); stacks(s, 'ch', [(p, .5, L[2] + 1.8, zr + .8, 1.2, .6) for p in (-2.6, 2.6)]); pipe(s, 'rp', -W / 2 + .7, -D / 2, .1, L[2] - .45); pipe(s, 'rp2', W / 2 - .7, -D / 2, .1, L[2] - .45); foots(s, W, D, L[0], 'granite'); return s
def ironbalcony(b, M, x, z, w=2.5, d=.95):
    """Stone slab on two brackets with a wrought iron railing."""
    ybox(b, x - w / 2, x + w / 2, -d, .05, z - .15, z, 'trimstone', M, ch=.025); a, e, y = x - w / 2 + .06, x + w / 2 - .06, -d + .06
    for sg in (-1, 1): c = x + sg * (w / 2 - .38); ybox(b, c - .09, c + .09, -d * .72, .02, z - .34, z - .15, 'trimstone', M, ch=.02); ybox(b, c - .08, c + .08, -d * .38, .02, z - .62, z - .34, 'trimstone', M, ch=.02)
    for h in (.08, .92): ybox(b, a, e, y - .018, y + .018, z + h, z + h + .035, 'iron', M); [ybox(b, c - .018, c + .018, y, .02, z + h, z + h + .035, 'iron', M) for c in (a, e)]
    n = round((e - a) / .15); [ybox(b, c - .009, c + .009, y - .009, y + .009, z, z + .92, 'iron', M) for c in np.linspace(a, e, n + 1)]; [ybox(b, c - .009, c + .009, k - .009, k + .009, z, z + .92, 'iron', M) for c in (a, e) for k in np.linspace(y + .15, -.1, 5)]
    return [mbox(M, (x, -d / 2, z - .08), (w / 2, d / 2, .08)), mbox(M, (x, y, z + .48), (w / 2, .03, .48))] + [mbox(M, (c, -d / 2, z + .48), (.03, d / 2, .48)) for c in (a, e)]
def talo_d():
    """Four calm floors from about 1910: cut stone below, soft plaster, framed windows, iron balconies and a hipped roof of tiles with small windows in it."""
    s = town(nm('talo_d')); W, D, L = 13.0, 10.6, [.3, 4.2, 7.7, 11.0, 14.0]; sh = Shell(s, W, D); SO, EA, NO, WE = sides(W, D); X = (-4.9, -2.65, 0, 2.65, 4.9); top = lambda i: (2.75, 2.6, 2.25)[i - 1]; french = dict(panes=(2, 4))
    front = lambda i, z: [(p, 1.2, z + .95, z + 2.9, dict(board=1)) for p in X if p] + [(0, 1.6, z, z + 2.75, dict(shut='brown', style='none'))] if i == 0 else [(p, 1.15, z + (.06 if p == 0 and i < 3 else .8), z + top(i), french if p == 0 and i < 3 else {}) for p in X]
    walls(s, W, D, L, ['ashlar', 'rosel'], front, lambda i, z: [(p, 1.1, z + .95, z + 2.5, dict(board=1) if i == 0 else {}) for p in ax(4, 3.0)], styles=['key', 'head', 'band', 'band'], flank=lambda i, z: [(-3.15, 2.2, z + .65, z + 2.95, dict(style='none')), (0, 1.4, z, z + 2.6, dict(shut='greentrim', style='none')), (3.15, 1.3, z + .95, z + 2.9, dict(board=1))] if i == 0 else [(p, 1.15, z + (.06 if p == 0 and i == 1 else .8), z + top(i), french if p == 0 and i == 1 else {}) for p in ax(3, 3.15)])
    portal(s, 'por', SO, W / 2, 1.6, 2.75, L[0]); b = MB(); moulding(b, sh, L[1] - .3, [(0, .16, .1), (.16, .32, .2)], 'trimstone', 'seno'); moulding(b, sh, L[3] - .12, [(0, .14, .07)], 'whitel', on('sn')); moulding(b, sh, L[4] - .44, CORNICE, 'whitel', 'seno'); dentils(b, sh, L[4] - .52, 'whitel', on('sn'), .13, .4, .1, .14); quoins(b, sh, L[1] + .04, L[4] - .5, 'whitel', ('se', 'so', 'ne', 'no'), .42); hoops(s, b, 'band', 'stone')
    b = MB(); B = [q for z in L[1:3] for q in ironbalcony(b, SO, W / 2, z)]
    if CORNER:
        for k, M in (('e', EA), ('o', WE)): portal(s, 'por' + k, M, D / 2, 1.4, 2.6, L[0], 'greentrim', ped=False); flag_awning(s, 'aw' + k, M, D / 2 - 3.15, 2.4, L[0] + 3.1, 1.1, .5, ('greentrim', 'linen')); B += ironbalcony(b, M, D / 2, L[1])
    s.put(b, 'balc', 'fixed', 'stone', B); zr = fixedroof(s, 'roof', W, D, L[4], 38, .4, 'tiles', 'trimstone', True)
    for i, x in enumerate((-2.7, 0, 2.7)): dormer(s, f'd{i}', x, -D / 2 + 1.0, L[4] + .9, 1.15, 1.2, 38, 'tiles', 'whitel', -1, 38)
    stacks(s, 'ch', [(-1.6, .9, L[4] + 2.4, zr + .9, 1.4, .6), (1.7, .9, L[4] + 2.4, zr + .9, 1.1, .6)], pots=3); pipe(s, 'rp', -W / 2 + .3, -D / 2, .1, L[4] - .46); pipe(s, 'rp2', W / 2 - .3, -D / 2, .1, L[4] - .46); foots(s, W, D, L[0], 'granite'); return s
def talo_e():
    """Narrow old house with its gable to the street (east)."""
    s = town(nm('talo_e')); W, D, L, PI = 12.0, 8.2, [.3, 3.9, 7.1, 10.0], 50; S, E, N, O = sides(W, D); t = math.tan(rad(PI)); Z = L[-1]; sh = Shell(s, W, D)
    for i, (z0, z1) in enumerate(zip(L, L[1:])):
        o = 'greyl' if i == 0 else 'rosel'; kw = dict(orn='whitel', frame='white'); ws = [(D / 2 - 2.5, 1.2, z0 + .9, z0 + 2.7, dict(board=1)), (D / 2 + .1, 1.4, z0, z0 + 2.6, dict(shut='greentrim', style='none')), (D / 2 + 2.6, 1.2, z0 + .9, z0 + 2.7, dict(board=1))] if i == 0 else [(D / 2 + p, 1.1, z0 + .8, z0 + 2.45) for p in (-2.6, 0, 2.6)]
        mock(s, f'e{i}', E, D, z0, z1, ws, o, 2, style=('band', 'ped', 'band')[i], seed=i + 1, **kw); mock(s, f'o{i}', O, D, z0, z1, [(D / 2 + p, 1.0, z0 + .9, z0 + 2.4, dict(board=1) if i == 0 else {}) for p in (-1.9, 1.9)], o, 2, style='none', seed=i + 9, **kw); [mock(s, f'{d}{i}', M, W, z0, z1, [(W / 2 + p, 1.05, z0 + .9, z0 + 2.6, dict(board=1)) if i == 0 else (W / 2 + p, 1.0, z0 + .8, z0 + 2.35) for p in ax(4, 2.75)] if CORNER else [], o, 3, style='band', seed=i + q, **kw) for d, M, q in (('s', S, 21), ('n', N, 31))]
    portal(s, 'por', E, D / 2 + .1, 1.4, 2.6, L[0], ped=False); h = D / 2 * t
    for d, M in (('e', E), ('o', O)):
        b = MB(); B = [mbox(M, (D / 2, .25, Z + h * .22), (D * .37, .25, h * .22)), mbox(M, (D / 2, .25, Z + h * .6), (D * .18, .25, h * .2))]; wx, wz0, wz1 = (.5, Z + .7, Z + 2.1); xs = [0, D / 2 - wx, D / 2 + wx, D]; f = lambda x: Z + min(x, D - x) * t
        for a, e in zip(xs, xs[1:]):
            for lo in ([wz0] if 0 else [Z]):
                pts = [(a, lo), (e, lo)] + ([(e, f(e))] if f(e) > lo + .01 else []) + ([(D / 2, f(D / 2))] if a < D / 2 < e else []) + ([(a, f(a))] if f(a) > lo + .01 else [])
                if a < D / 2 < e: pts = [(a, wz1), (e, wz1), (e, f(e)), (D / 2, f(D / 2)), (a, f(a))]; quad(b, [(a, 0, Z), (e, 0, Z), (e, 0, wz0), (a, 0, wz0)], 'rosel', M, cell=9)
                b.add([(x, 0, z) for x, z in pts], [tuple(range(len(pts)))], [[(x, z) for x, z in pts]], 'rosel', False, M)
        W2 = D / 2; [quad(b, q, 'rosel', M, cell=9) for q in ([(W2 - wx, 0, wz0), (W2 - wx, .2, wz0), (W2 - wx, .2, wz1), (W2 - wx, 0, wz1)][::-1], [(W2 + wx, .2, wz0), (W2 + wx, 0, wz0), (W2 + wx, 0, wz1), (W2 + wx, .2, wz1)][::-1])]; quad(b, [(W2 - wx, .2, wz0), (W2 + wx, .2, wz0), (W2 + wx, .2, wz1), (W2 - wx, .2, wz1)], 'dark', M, cell=9); [ybox(b, x - .035, x + .035, .1, .18, wz0, wz1, 'white', M) for x in (W2 - wx + .035, W2, W2 + wx - .035)]; [ybox(b, W2 - wx, W2 + wx, .1, .18, z - .035, z + .035, 'white', M) for z in (wz0 + .035, wz0 + .95, wz1 - .035)]; ybox(b, W2 - wx - .1, W2 + wx + .1, -.12, .1, wz0 - .06, wz0, 'trimstone', M)
        [strut(b, (W2 + sg * (D / 2 + .1), -.08, Z - .05), (W2, -.08, Z + h + .05), .2, .22, 'whitel', M) for sg in (-1, 1)]; s.put(b, 'gab' + d, 'fixed', 'concrete', B)
    b = MB(); zr = Z + h; bx = []
    for sg in (-1, 1): M = T(rz=0 if sg < 0 else 180); a = D / 2 + .35; q = [(-W / 2 - .15, -a, Z - .35 * t + .06), (W / 2 + .15, -a, Z - .35 * t + .06), (W / 2 + .15, 0, zr + .06), (-W / 2 - .15, 0, zr + .06)]; l = a / math.cos(rad(PI)); b.add(q, [(0, 1, 2, 3)], [[(0, 0), (W + .3, 0), (W + .3, l), (0, l)]], 'tiles', False, M); b.add([(x, y, z - .1) for x, y, z in q], [(3, 2, 1, 0)], [[(0, 0), (0, l), (W + .3, l), (W + .3, 0)]], 'planks', False, M); quad(b, [(-W / 2 - .15, -a, Z - .35 * t - .04), (W / 2 + .15, -a, Z - .35 * t - .04), (W / 2 + .15, -a, Z - .35 * t + .06), (-W / 2 - .15, -a, Z - .35 * t + .06)], 'trimstone', M, cell=9); bx.append(mbox(M @ T(0, -a, Z - .35 * t) @ T(rx=PI), (0, l / 2, 0), (W / 2, l / 2, .06)))
    strut(b, (-W / 2 - .15, 0, zr + .08), (W / 2 + .15, 0, zr + .08), .22, .1, 'tiles'); s.put(b, 'roof', 'fixed', 'concrete', bx); b = MB(); moulding(b, sh, L[1] - .12, [(0, .16, .07)], 'whitel', on('eo')); moulding(b, sh, Z - .2, [(0, .14, .1)], 'whitel', on('eo')); hoops(s, b, 'band', 'stone'); stacks(s, 'ch', [(-1.6, .9, zr - 1.8, zr + .8, .9, .6)]); foots(s, W, D, L[0]); return s
def raunio():
    """Burnt-out house: only walls are left, one can walk through it and climb to what remains of the first floor."""
    s = town('raunio'); s.sky = .85; W, D, L = 13.4, 10.2, [.36, 4.1, 7.6]; sh = Shell(s, W, D, .5, 2.2); x0, x1, y0, y1 = inner(sh); op = dict(open=True, rev='palot'); X = (-5.0, -2.5, 2.5, 5.0); out = 'palo'; inn = lambda d, p: 'palor' if p < -1.6 or d == 'o' else 'palog'
    holes = [(d, p, 1.2, L[i] + (.85 if i == 0 else .8), L[i] + (2.75 if i == 0 else 2.6)) for d, i, P in (('s', 0, X), ('s', 1, (*X, 0)), ('n', 0, (-4.4, 0, 4.4)), ('n', 1, (-4.4, 0)), ('e', 0, (0,))) for p in P] + [('s', 0, 1.7, L[0], L[0] + 2.9), ('n', 2.2, 1.4, L[0], L[0] + 2.4)]
    def smoke(p, N):
        """How sooty the wall is here: black tongues above every opening, thinning out upwards; inside darkest under the ceiling."""
        x, y, z = p; d = 's' if y < -D / 2 + .1 else 'n' if y > D / 2 - .1 else 'e' if x > W / 2 - .1 else 'o' if x < -W / 2 + .1 else None
        if d is None: return .42 + .5 * min(1, max(0, (z - L[0]) % 3.75 - .4) / 2.6)
        u = x if d in 'sn' else y; m = .06 + .16 * max(0, min(1, (z - L[2] + .5) / 1.2))
        for f, c, w, z0, z1 in holes:
            if f != d: continue
            du, dz = abs(u - c) - w / 2, z - z1
            if dz > -.3: m = max(m, max(0, 1.04 - max(0, dz) / 2.5) * math.exp(-(max(0, du - .04 - .13 * max(0, dz)) / .36) ** 2))
            elif z > z0 - .05: m = max(m, (.3 + .5 * (z - z0) / (z1 - z0)) * math.exp(-(max(0, du) / .24) ** 2))
        return min(1, m)
    s.smoke = smoke
    sh.storey(0, L[0], L[1], out, inn, {'s': [(p, 1.2, L[0] + .85, L[0] + 2.75) for p in X], 'n': [(p, 1.2, L[0] + .85, L[0] + 2.75) for p in (-4.4, 0, 4.4)], 'e': [(0, 1.2, L[0] + .85, L[0] + 2.75)], 'o': []}, {'s': [(0, 1.7, 2.9)], 'n': [(2.2, 1.4, 2.4)]}, 161, op); sh.storey(1, L[1], L[2], out, inn, {'s': [(p, 1.2, L[1] + .8, L[1] + 2.6) for p in (*X, 0)], 'n': [(p, 1.2, L[1] + .8, L[1] + 2.6) for p in (-4.4, 0)]}, {}, 163, op, skip='e')
    b = MB(); q = random.Random(9); Bz = []
    for d, ps in (('s', X), ('n', (-4.4, 0, 4.4))):
        for i, p in enumerate((*ps, 0) if d == 's' else ps):
            for z in ((L[0], L[1]) if not (d == 'n' and p == 4.4) else (L[0],)):
                if z == L[0] and p == 0 and d == 's': continue
                M = sides(W, D)['seno'.index(d)]; u = sh.u(d, p); surround(b, M, u, 1.2, z + (.85 if z == L[0] else .8), z + (2.75 if z == L[0] else 2.6), 0, 'band', 'palot')
                for k in range(q.randint(1, 3)): a = q.uniform(-.5, .5); b.box((u + a, .2, z + q.uniform(1.0, 2.4)), (q.uniform(.4, .9), .05, .06), 'char', (q.uniform(-20, 20), q.uniform(-60, 60), 0), M=M)
    moulding(b, sh, L[1] - .16, [(0, .16, .08)], 'palot', 'sno'); hoops(s, b, 'band', 'brick')
    # broken upper edge
    G = lambda x, c, w: math.exp(-((x - c) / w) ** 2)
    torn(s, 'tops', sides(W, D)[0], W, L[2], lambda x: .1 + 1.75 * G(x, 5.4, 1.5) + .95 * G(x, 12.6, 1.3) + .5 * G(x, .2, 1.0), out, 'palor', .5, 9, 3); torn(s, 'topn', sides(W, D)[2], W * .62, L[2], lambda x: 1.3 * G(x, 1.2, 1.4) + .5 * G(x, 5.2, 1.2), out, 'palog', .5, 5, 5); torn(s, 'topo', sides(W, D)[3], D, L[2], lambda x: .15 + 1.0 * G(x, 2.4, 1.9) + 1.6 * G(x, 10.0, 1.2), out, 'palor', .5, 7, 7)
    torn(s, 'te', sides(W, D)[1], D, L[1], lambda x: 3.0 * G(x, -.3, 1.7) + .35 * G(x, 4.2, 1.0) + 2.3 * G(x, 10.5, 1.5), out, 'palog', .5, 6, 11)
    simpledeck(s, 'fl', sh, L[0], 'sora', 4, 3, kind='fixed'); deck(s, 'u', x0 - .1, -1.6, y0 - .1, y1 + .1, L[1], 'char', 3, 4, th=.16, ceiling='soot'); inwall(s, 'p', T(-1.6, y0, rz=90), y1 - y0, L[0], L[1] - .16, [(2.0, 1.2, 2.3), (7.2, 1.2, 2.3)], 'palor', 'palog', .24, 165, trim='char')
    # floor beams that came down make a way up
    b = MB(); B = []; [strut(b, (3.9, y, L[0] + .1), (-1.7, y + .15, L[1] - .02), .2, .22, 'char') for y in (-2.6, -1.9)]; [b.box((3.6 - k * .56, -2.2, L[0] + .32 + k * .372), (.34, 1.15, .05), 'planks' if k % 3 else 'char', (q.uniform(-3, 3), -4, q.uniform(-5, 5)), grain=1) for k in range(10)]; n = 14
    for k in range(n): x = 3.9 - (k + .5) * 5.5 / n; h = (k + 1) * (L[1] - L[0]) / n; B.append(box(x, -2.2, L[0] + h - .13, 5.5 / n / 2 + .02, .62, .13))
    s.put(b, 'ramp', 'fixed', 'wood', B); b = MB(); B = []
    for i in range(64): a, r_ = q.uniform(0, 6.28), abs(q.gauss(0, 1.1)); x, y = 3.6 + math.cos(a) * r_ * 1.3, 2.3 + math.sin(a) * r_; sz = [q.uniform(.1, .42 if i % 4 else .7) for _ in range(3)]; b.box((x, y, L[0] + max(.05, .55 - r_ * .3)), sz, q.choice(['brick', 'greyl', 'brick', 'char', 'soot']), (q.uniform(-40, 40), q.uniform(-40, 40), q.uniform(0, 180)), ch=.02)
    grid(b, 1.4, 5.6, .4, 4.2, lambda x, y: L[0] + .02 + max(0, .62 - .16 * ((x - 3.6) ** 2 / 1.6 + (y - 2.3) ** 2)) + .05 * nz(x * 3, y * 3), 'sora', 12, 10); B += [box(3.6, 2.3, L[0] + .15, 1.7, 1.3, .16), box(3.6, 2.3, L[0] + .35, 1.0, .8, .2)]; [strut(b, (x, y1 - .1, L[0] + .5), (x + dx, 1.0, L[0] + 2.4), .18, .2, 'char') for x, dx in ((4.9, -.6), (3.2, .5))]; s.put(b, 'heap', 'fixed', 'rock', B)
    b = MB(); [strut(b, (x, y0 - .2, L[1] - .1), (x + .1, y0 + q.uniform(.8, 2.2), L[1] - .1 - q.uniform(0, .3)), .18, .2, 'char') for x in (.2, 1.6, 3.0, 4.6)]; s.put(b, 'stubs', 'beam', 'wood', [box(2.4, y0 + .3, L[1] - .1, 2.4, .5, .1)], hp=60, ghost=True); b = MB(); ybox(b, -5.6, -4.6, y1 - .75, y1, L[0], L[2] + 2.2, 'brick'); ybox(b, -5.7, -4.5, y1 - .85, y1 + .0, L[2] + 2.0, L[2] + 2.14, 'brick'); s.put(b, 'chim', 'chimney', 'brick', [box(-5.1, y1 - .38, (L[0] + L[2] + 2.2) / 2, .5, .38, (L[2] + 2.2 - L[0]) / 2)], hp=700)
    b = MB(); B = [foot(b, -W / 2, W / 2, -D / 2, D / 2, L[0], 'granite', .05)]; B += steps(b, sides(W, D)[0], W / 2, 2.2, L[0], 1, 'granite', run=.42) + steps(b, sides(W, D)[2], sh.u('n', 2.2), 1.9, L[0], 1, 'granite', run=.42); s.put(b, 'base', 'fixed', 'rock', B); return s
MAKERS = [talo_a, talo_b, talo_c, talo_d, talo_e, raunio, corner(talo_a), corner(talo_b), corner(talo_d), corner(talo_e)]
if __name__ == '__main__': main('kulissit', MAKERS)
