"""Building kit for the Dutch canal town: narrow houses with the ridge from front to back, stepped, neck, bell and spout gables, painted shutters, stoops. Yaw 0: the front looks south (-y)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shkit import *
# places on the sign sheet (pixels from the top left), the same list as in tools/gen/holland_wall.py
HS = {**{k: ((i % 2) * 512, i // 2 * 96, (i % 2) * 512 + 512, i // 2 * 96 + 96) for i, k in enumerate(('bakker', 'slager', 'zwaan', 'kruid', 'hotel', 'smid', 'werf', 'boek'))}, 'steen': (0, 384, 1024, 496), 'dorp': (0, 496, 512, 624), 'gracht': (512, 496, 1024, 560), 'markt': (512, 560, 1024, 624), 'brug': (0, 624, 512, 752), 'melk': (512, 624, 1024, 752), **{f'n{i}': (i * 128, 752, i * 128 + 128, 848) for i in range(8)}, 'kaas': (0, 848, 256, 1024), 'circus': (256, 848, 512, 1024), 'molen': (512, 848, 1024, 1024)}
def hsign(b, k, c, w, h, M=None): sign(b, HS[k], c, w, h, M, 'hlsign')
def nameboard(s, id, M, k, x, z, w=3.4, h=.62, y=-.07, frame='hlcream', hp=30):
    b = MB(); ybox(b, x - w / 2 - .05, x + w / 2 + .05, y, .02, z - h / 2 - .05, z + h / 2 + .05, frame, M, ch=.01); hsign(b, k, (x, y - .005, z), w, h, M); s.put(b, id, 'panel', 'wood', [mbox(M, (x, y / 2, z), (w / 2, .05, h / 2))], hp=hp)
PANES = dict(panes=(3, 4))
def luik(s, id, M, x, w, a, e, mat='hlgreen', accent='hlcream', hp=16):
    """Open shutters flat on the wall beside a window, with the old hourglass painted on them."""
    b = MB(); bx = []; l = w / 2 - .02
    for sg in (-1, 1):
        c = x + sg * (w / 2 + .09 + l / 2); b.box((c, -.045, (a + e) / 2), (l, .045, e - a), mat, grain=2, M=M); m = (a + e) / 2; g = l / 2 - .06; h = (e - a) / 2 - .10
        for P in ([(c - g, m - h), (c + g, m - h), (c, m)], [(c + g, m + h), (c - g, m + h), (c, m)]): b.add([(px, -.071, pz) for px, pz in P], [(0, 1, 2)], [[(px, pz) for px, pz in P]], accent, False, M)
        [ybox(b, c - sg * (l / 2 + .05) - .03, c - sg * (l / 2 - .22) + .03, -.085, -.066, z - .022, z + .022, 'iron', M) for z in (a + .2, e - .2)]; bx.append(mbox(M, (c, -.045, m), (l / 2, .03, (e - a) / 2)))
    s.put(b, id, 'window', 'wood', bx, ghost=True, hp=hp)
def ties(b, M, L, z):
    """Wall ties of iron: small bars and curls that hold the floors to the front."""
    for x in L: ybox(b, x - .022, x + .022, -.035, .0, z - .26, z + .26, 'iron', M); ybox(b, x - .07, x + .07, -.03, .0, z - .02, z + .02, 'iron', M)
# right half of the outline (x, height) from the bottom up
def trap(w, H, n=6, top=.55):
    """Stepped gable."""
    P = []; dx = (w - top) / (n - 1); dz = H / n
    for i in range(n): x = w - dx * i; P += [(x, dz * i + (.62 if i == 0 else .30)), (x - (dx if i < n - 1 else 0), dz * i + (.62 if i == 0 else .30))] if i < n - 1 else [(x, dz * i + .30), (x, H + .34), (0, H + .34)]
    return [(w, 0)] + P
def hals(w, H):
    """Neck gable: a tall middle with scrolls of stone at its foot and a rounded top."""
    n = w * .46; return [(w, 0), (w, .35), (w * .93, .55), (w * .80, .66), (w * .66, .95), (n + .14, 1.45), (n + .05, H * .52), (n, H * .60), (n, H * .84), (n + .16, H * .86), (n + .12, H * .92), (n * .62, H * 1.0), (n * .30, H * 1.05), (0, H * 1.07)]
def klok(w, H):
    """Bell gable: one soft curve on each side."""
    return [(w, 0), (w, .30), (w * .97, .52), (w * .84, .80), (w * .70, H * .34), (w * .58, H * .54), (w * .48, H * .74), (w * .42, H * .84), (w * .40, H * .92), (w * .20, H * 1.02), (0, H * 1.05)]
def tuit(w, H):
    """Spout gable: straight sides, a short chimney-like top."""
    n = .42; return [(w, 0), (w, .42), (w - .30, .42), (n, H - .20), (n, H + .42), (0, H + .42)]
def gevel(s, id, W, y, z, prof, out, kind, orn='trimstone', wins=(), th=.34, hp=260, shut=None, hoist=None, frame='hlcream', cell=.8):
    """Front gable: a plate standing on the front wall. wins: (x, width, bottom, top) above z. hoist: height of the beam for the pulley."""
    P = [(-a, h) for a, h in prof] + [(a, h) for a, h in prof[::-1]]; P = [p for i, p in enumerate(P) if i == 0 or math.dist(p, P[i - 1]) > .01]; b = MB(); step = kind in ('trap', 'tuit')
    f = lambda x: next((p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) for p, q in zip(P, P[1:]) if q[0] - p[0] > .001 and p[0] - 1e-6 <= x <= q[0] + 1e-6), 0.)
    for p, q in zip(P, P[1:]):
        if q[0] - p[0] > .001:
            for y0, back in ((y, 0), (y + th, 1)): v = [(p[0], y0, z), (q[0], y0, z), (q[0], y0, z + q[1]), (p[0], y0, z + p[1])]; quad(b, v[::-1] if back else v, out, None, [(c[0], c[2]) for c in (v[::-1] if back else v)], cell)
        if step and abs(q[0] - p[0]) < .001: v = [(p[0], y, z + min(p[1], q[1])), (p[0], y + th, z + min(p[1], q[1])), (p[0], y + th, z + max(p[1], q[1])), (p[0], y, z + max(p[1], q[1]))]; v = v if p[0] > 0 else v[::-1]; quad(b, v, out, None, [(c[1], c[2]) for c in v], 9)
        if p[1] == q[1] == 0 or (step and abs(q[0] - p[0]) < .001): continue
        L = math.dist(p, q); an = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])); t = .07 if step else .085; b.box(((p[0] + q[0]) / 2, y + th / 2, z + (p[1] + q[1]) / 2 + .02), (L + (.10 if step else .05), th + .12, t), orn, (0, -an, 0))
    if kind == 'hals':  # scrolls, and flowers of stone in the bend
        n = prof[0][0] * .46
        for sg in (-1, 1): cx, cz = sg * (n + .62), z + .92; b.lathe([(.34, 0), (.36, .05), (.24, .07), (.2, .03), (.1, .06), (0, .08)], orn, 14, M=T(cx, y, cz, rx=90)); strut(b, (cx, y - .03, cz + .3), (sg * (n + .10), y - .03, z + prof[7][1]), .16, .08, orn); strut(b, (cx + sg * .28, y - .03, cz - .12), (sg * prof[0][0] * .97, y - .03, z + .34), .16, .08, orn)
    if kind in ('hals', 'klok'): H = prof[-1][1]; b.lathe([(0, 0), (.12, .02), (.16, .12), (.1, .2), (.05, .24), (.12, .34), (.13, .42), (.06, .52), (0, .56)], orn, 12, M=T(0, y + th / 2, z + H + .02))
    if kind == 'trap': H = prof[-1][1]; ybox(b, -.17, .17, y + th / 2 - .15, y + th / 2 + .15, z + H, z + H + .5, orn, ch=.02); b.sphere((0, y + th / 2, z + H + .62), .14, orn, 10, 8)
    M = T(0, y)
    for k, (x, w, a, e, *o) in enumerate(wins):
        door = o and o[0] == 'door'; a, e = z + a, z + e
        if door: b.box((x, -.02, (a + e) / 2), (w, .05, e - a), shut or 'hlgreen', grain=2, M=M); [b.box((x, -.05, a + (e - a) * q), (w - .1, .025, .09), shut or 'hlgreen', M=M) for q in (.14, .5, .86)]
        else: ybox(b, x - w / 2, x + w / 2, -.012, .02, a, e, 'dark', M); [ybox(b, x + u - .022, x + u + .022, -.045, 0, a, e, frame, M) for u in (0,)]; [ybox(b, x - w / 2, x + w / 2, -.045, 0, v - .02, v + .02, frame, M) for v in (a + (e - a) / 3, a + (e - a) * 2 / 3)]
        [ybox(b, x + sg * (w / 2 + .035) - .045, x + sg * (w / 2 + .035) + .045, -.07, .02, a - .03, e + .06, frame, M) for sg in (-1, 1)]; ybox(b, x - w / 2 - .08, x + w / 2 + .08, -.075, .02, e, e + .08, frame, M); ybox(b, x - w / 2 - .12, x + w / 2 + .12, -.12, .02, a - .09, a - .01, orn, M)
        if kind != 'trap': continue  # stepped gables have an arch of white stones over each window
        n = 7; [b.box((x + math.cos(t) * (w / 2 + .16), -.012, e + .02 + math.sin(t) * (w / 2 + .10)), (.17, .05, .16), orn if i % 2 == 0 else out, (0, 90 - math.degrees(t) if t < 9 else 0, 0), M=M) for i, t in enumerate(np.linspace(.15, math.pi - .15, n))]
    if hoist: hz = z + hoist; ybox(b, -.07, .07, -.95, .1, hz, hz + .16, 'hlcream', M, ch=.01); b.tube([(0, -.82, hz), (0, -.82, hz - .14)], .02, 'iron', 6, M=M); b.lathe([(.10, -.03), (.10, .03), (.07, 0)], 'iron', 12, M=M @ T(0, -.82, hz - .24, ry=90)); b.lathe([(0, -.032), (.1, -.03), (.1, .03), (0, .032)], 'iron', 12, M=M @ T(0, -.82, hz - .24, ry=90))
    Wd = prof[0][0]; H = prof[-1][1]; Q = [(0, .34), (.34, .67), (.67, 1.)]; s.put(b, id, 'wall', 'brick', [box(0, y + th / 2, z + H * (a + e) / 2, max(.2, min(next((p[0] for p in prof if p[1] >= H * (a + e) / 2), .3), Wd)), th / 2, H * (e - a) / 2) for a, e in Q], hp=hp)
def longroof(s, id, W, y0, y1, z, pitch, cover='hltile', gable='hlred', ov=.08, eave='hlcream'):
    """Closed roof whose ridge runs from front (y0) to back (y1); the back ends in a brick triangle. It never breaks."""
    sv = s.G.copy(); s.G = sv @ T(0, (y0 + y1) / 2, 0, rz=90); zr = fixedroof(s, id, y1 - y0, W, z, pitch, ov, cover, gable, False); s.G = sv; return zr
def talo(name, W, D, L, out, gab, front, back=None, orn='trimstone', shut='hlgreen', acc='hlcream', pitch=None, cover='hltile', H=None, style='none', gwins=(), hoist=None, foot_='granite', kw={}, side=None, sidew=None, secs=2, ties_=True, band=True, chim=((1.0, .62),), bw=1.0, lu=(0, 1), seed=0):
    """House one cannot enter. L: heights of the floors. front(i, z) and back(i, z): windows as (place, width, bottom, top[, options])."""
    s = town(name); sh = Shell(s, W, D); S_, E_, N_, O_ = sides(W, D); side = side or out; n = len(L) - 1; Z = L[-1]; pitch = pitch or 52; H = H or W / 2 * math.tan(rad(pitch)) + .55
    back = back or (lambda i, z: [(p, bw, z + .9, z + min(2.4, L[i + 1] - z - .35), PANES) for p in (-W * .24, W * .24)])
    for i, (a, e) in enumerate(zip(L, L[1:])):
        f = front(i, a); mock(s, f's{i}', S_, W, a, e, [(w[0] + W / 2, *w[1:]) for w in f], out, secs, style=style, frame='hlcream', orn=orn, sill=orn, seed=seed + i * 7 + 1, **kw); mock(s, f'n{i}', N_, W, a, e, [(W / 2 - w[0], *w[1:]) for w in back(i, a)], side, 1, style='none', frame='hlcream', orn=orn, seed=seed + i * 7 + 3)
        for d, M in (('e', E_), ('o', O_)): mock(s, f'{d}{i}', M, D, a, e, [(w[0] + D / 2, *w[1:]) for w in sidew(i, a, d)] if sidew else [], side, 2, style='none', frame='hlcream', orn=orn, seed=seed + i * 7 + 5)
        if i in lu and shut: [luik(s, f'lu{i}{k}', S_, w[0] + W / 2, w[1], w[2], w[3], shut, acc) for k, w in enumerate(w for w in f if not (len(w) > 4 and ('shut' in w[4] or w[4].get('plain'))))]
    b = MB(); M = S_
    if band: [moulding(b, sh, z - .16, [(0, .10, .05), (.10, .2, .09)], orn, 's') for z in L[1:]]
    if ties_: [ties(b, M, [W * k for k in (.06, .35, .65, .94)], z + .12) for z in L[1:-1]]
    hoops(s, b, 'band', 'stone')
    if gab: P = {'trap': trap, 'hals': hals, 'klok': klok, 'tuit': tuit}[gab](W / 2, H); gevel(s, 'gev', W, -D / 2, Z, P, out, gab, orn, gwins, shut=shut, hoist=hoist); zr = longroof(s, 'roof', W, -D / 2 + .30, D / 2, Z, pitch, cover, side)
    if chim: stacks(s, 'ch', [(W * .5 * (1 - k) * (1 if j % 2 == 0 else -1), D * (y - .5), Z + .4, zr + .75, .62, .8) for j, (y, k) in enumerate(chim)], out, 2)
    foots(s, W, D, L[0], foot_); return s, sh, zr if gab else 0
from kulissit import foots
def frontdoor(s, id, M, x, w, h, z, mat='hlgreen', orn='trimstone', steps=0, light=True):
    """Closed front door of a town house: panels, a light with bars above it, a stone frame and a stoop."""
    b = MB(); [ybox(b, x + sg * (w / 2 + .09) - .09, x + sg * (w / 2 + .09) + .09, -.09, .03, z - .05, z + h + .02, orn, M, ch=.012) for sg in (-1, 1)]; ybox(b, x - w / 2 - .26, x + w / 2 + .26, -.17, .03, z + h, z + h + .17, orn, M, ch=.015); ybox(b, x - w / 2, x + w / 2, .02, .07, z, z + h - (.55 if light else 0), mat, M)
    [b.box((x + sg * w * .235, .012, z + c), (w * .36, .03, hh), mat, ch=.01, M=M) for sg in (-1, 1) for c, hh in ((.42, .56), (1.28, .9))]; b.sphere((x + .06, -.03, z + 1.02), .035, 'brass', 8, 6, M=M)
    if light: ybox(b, x - w / 2, x + w / 2, .035, .05, z + h - .5, z + h, 'dark', M); [b.tube([(x, .02, z + h - .5), (x + math.cos(t) * w * .46, .02, z + h - .5 + math.sin(t) * .46)], .014, 'hlcream', 5, M=M) for t in (.45, 1.0, 1.57, 2.14, 2.69)]; ybox(b, x - w / 2, x + w / 2, .0, .06, z + h - .55, z + h - .49, 'hlcream', M)
    n = max(1, round((z + .02) / .17)); B = []
    for i in range(n): d = .42 + .27 * (n - 1 - i) ; ybox(b, x - w / 2 - .34, x + w / 2 + .34, -d, .02, (z - .02) * i / n if i else -.3, (z - .02) * (i + 1) / n, 'granite', M, ch=.02); B.append(mbox(M, (x, -d / 2, (z - .02) * (i + .5) / n), (w / 2 + .34, d / 2, (z - .02) / n / 2)))
    s.put(b, id, 'fixed', 'rock', B)
def lantern(s, id, M, x, z):
    """Street lamp of iron and glass on a bracket at the wall."""
    b = MB(); b.tube([(x, .02, z + .1), (x, -.4, z + .34), (x, -.62, z + .28)], .02, 'iron', 6, M=M); C = M @ T(x, -.62, z); b.lathe([(.05, .26), (.17, .14), (.16, .12)], 'iron', 4, M=C, smooth=False); b.lathe([(.14, .12), (.09, -.2)], 'hlglow', 4, M=C, smooth=False); b.lathe([(.1, -.2), (.06, -.24), (0, -.25)], 'iron', 4, M=C, smooth=False); s.put(b, id, 'window', 'steel', [mbox(M, (x, -.6, z), (.17, .17, .26))], ghost=True, hp=10)
