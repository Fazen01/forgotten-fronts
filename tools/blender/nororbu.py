"""Lofoten: red cabins on stilts, boathouse, walks of planks, small quays. Run: pk.sh nororbu nororbu"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nokit import *
K = dict(th=.15, step=1.35, winkw={'panes': (2, 3)}, mat='wood')
def cabin(name, W, D, out='red', roof='schiefer', Z=2.72, P=40, seed=0, door_=-1.6, wins=(1.2, 2.6), loft=False, trim='white', inn='creamv', porch=1.7, back=True, up='redv', sideporch=0):
    """One room, or a room and a loft with a stair; a platform of planks on piles under it and in front of it."""
    s = town(name); s.ground = False; F = .16; S_, E_, N_, O_ = sides(W, D); X = lambda x: x + W / 2; Y = lambda y: y + D / 2; wn = lambda x, w=.95: (x, w, F + .82, F + 1.98)
    ws = [wn(X(x)) for x in wins]; we = [wn(D * .5)]; nn = [wn(W / 2 - x) for x in ((-W * .28, W * .2) if back else (W * .2,))]; k = {**K, 'inn': inn, 'trim': trim}; bd = [(W / 2 + W * .02, .92, 2.0)] if back else []
    wall(s, 's', S_, W, F, Z, ws, [(X(door_), .98, 2.02)], out=out, seed=seed + 1, **k); wall(s, 'e', E_, D, F, Z, we, (), out=out, seed=seed + 2, **k); wall(s, 'n', N_, W, F, Z, [w for w in nn if not any(abs(w[0] - d[0]) < 1.05 for d in bd)], bd, out=out, seed=seed + 3, **k); wall(s, 'o', O_, D, F, Z, [wn(D * .5)] if W > 7 else [], (), out=out, seed=seed + 4, **k)
    gw = [(D / 2, .85, Z + .55, Z + 1.55)]; gable2(s, 'ge', E_, D, Z, P, up, 'planks', .15, 4, gw, trim=trim, seed=seed + 5, winkw={'panes': (2, 2)}); gable2(s, 'go', O_, D, Z, P, up, 'planks', .15, 4, gw, trim=trim, seed=seed + 6, winkw={'panes': (2, 2)})
    door(s, 'ovi', S_, X(door_), .95, 2.0, .15, 'whitev' if out != 'white' else 'greentrim', 104, 1, F, trim); (door(s, 'taka', N_, bd[0][0], .9, 1.98, .15, 'whitev', 100, -1, F, trim) if back else None)
    slateroof(s, W, D, Z, P) if roof != 'turf' else turfroof(s, W, D, Z, P, seed=seed); th = .15; x0, x1, y0, y1 = -W / 2 + th / 2, W / 2 - th / 2, -D / 2 + th / 2, D / 2 - th / 2; floor(s, 'fl', x0, x1, y0, y1, F, 2, 1)
    if loft: h = (x1 - 1.02, x1 - .04, y0 + .5, y0 + 3.9); floor(s, 'up', x0, x1, y0, y1, Z + .02, 4, 2, kind='beam', mat='planks', hole=h, th=.08); stairs(s, 'st', T(x1 - .53, y0 + .55, F), .86, Z + .02 - F, 13, 3.3 / 13, -1, 'planks'); b = MB(); [ybox(b, h[0] - .1, h[0] - .03, y - .035, y + .035, Z, Z + .9, 'wood') for y in (y0 + .5, y0 + 2.2, y0 + 3.9)]; ybox(b, h[0] - .1, h[0] - .03, y0 + .45, y0 + 3.95, Z + .85, Z + .92, 'wood'); s.put(b, 'kaide', 'panel', 'wood', [box(h[0] - .065, y0 + 2.2, Z + .46, .04, 1.75, .45)], hp=25)
    else: b = MB(); [ybox(b, x - .07, x + .07, y0, y1, Z - .12, Z + .05, 'wood') for x in np.linspace(x0 + .5, x1 - .5, 4)]; s.put(b, 'orret', 'beam', 'wood', [box(0, 0, Z - .03, W / 2 - .3, D / 2 - .1, .06)], ghost=True, hp=80)
    # inside: stove, bunks, table, nets on the wall
    ironstove(s, 'liesi', x0 + .5, y1 - .55, F); pipe(s, x0 + .5, y1 - .55, F + .7, Z + (D / 2) * math.tan(rad(P)) + .55); bunk(s, 'bk', x0 + .5, y0 + 1.15 if D > 5 else y0 + 1.05, F, 0) if abs(door_) < W / 2 - 1.8 or door_ > 0 else bunk(s, 'bk', x0 + 1.75, y1 - .5, F, 90); table(s, 'tk', wins[0] + .2 if wins else 0, y0 + .75, F, 1.3, .75, 0, on=(('lamp', .3, .1),)); chair(s, 'c1', (wins[0] if wins else 0) + .2, y0 + 1.5, F, 6); chair(s, 'c2', (wins[0] if wins else 0) - .75, y0 + .75, F, -95)
    goods(s, 'tv', [('sack', x1 - (1.6 if loft else .5), y1 - .5, F, seed + 1), ('tub', x1 - (2.2 if loft else 1.1), y1 - .5, F, seed + 2)]); b = MB(); M = T(x1 - .02, .3, F, rz=90) if not loft else T(x0 + .02, .4, F, rz=-90); [b.tube([(u, -.05, 1.9), (u + .1, -.09, 1.2 + .1 * (j % 2)), (u + .28, -.05, 1.9)], .02, 'net_' if False else 'burlap', 5, M=M) for j, u in enumerate(np.linspace(-.8, .7, 6))]; [b.sphere((u, -.09, 1.45), .07, 'cork', 7, 5, M=M) for u in (-.6, -.1, .4)]; s.put(b, 'verkko', 'window', 'cloth', [mbox(M, (0, -.05, 1.55), (.9, .04, .4))], ghost=True, hp=8)
    bulb(s, .2 if loft else float(np.linspace(x0 + .5, x1 - .5, 4)[2]), 0, Z - .5); rubbles(s, ((0, 0, W * .8, D * .8),), F, (out, 'planks', 'white'))
    platform(s, 'la', -W / 2 - .25 - (sideporch if sideporch < 0 else 0) * -1, W / 2 + .25 + max(0, sideporch), -D / 2 - porch, D / 2 + (1.15 if back else .25), 'y', seed=seed); return s
def rubbles(s, L, F, mats): [rubble(s, f'rb{i}', x, y, w, d, .5, mats, F, 12, i) for i, (x, y, w, d) in enumerate(L)]
def no_rorbu_a(): return cabin('no_rorbu_a', 6.6, 5.0, 'red', seed=3, door_=-1.7, wins=(1.3,), back=False)
def no_rorbu_b(): return cabin('no_rorbu_b', 8.4, 6.0, 'red', Z=2.8, seed=11, door_=-2.6, wins=(.2, 2.0), loft=True)
def no_rorbu_c(): return cabin('no_rorbu_c', 7.2, 5.4, 'ochre', roof='turf', seed=19, door_=1.9, wins=(-1.4,), up='palev')
def no_rorbu_d(): return cabin('no_rorbu_d', 8.0, 5.6, 'white', roof='schiefer', seed=27, door_=0, wins=(-2.5, 2.5), up='whitev', trim='bluetrim', loft=True)
def no_rorbu_e(): return cabin('no_rorbu_e', 6.2, 5.2, 'red', roof='turf', seed=35, door_=1.4, wins=(-1.2,))
def no_naust():
    """Boathouse of grey boards: open to the water in front, a slip of logs, a boat inside."""
    s = town('no_naust'); s.ground = False; W, D, Z, P = 6.0, 9.0, 2.7, 42; S_, E_, N_, O_ = sides(W, D); k = {**K, 'out': 'barnv', 'inn': 'planks', 'trim': None}; wall(s, 'e', E_, D, 0, Z, (), (), seed=1, **k); wall(s, 'o', O_, D, 0, Z, (), (), seed=2, **k); wall(s, 'n', N_, W, 0, Z, (), [(1.3, .95, 1.98)], seed=3, **k); wall(s, 's', S_, W, 0, Z, (), [(W / 2, 4.2, Z - .25)], seed=4, frames=False, **k)
    gable2(s, 'ge', S_, W, Z, P, 'barnv', 'planks', .15, 4, [(W / 2, .9, Z + .6, Z + 1.5)], trim='wood', seed=5); gable2(s, 'go', N_, W, Z, P, 'barnv', 'planks', .15, 4, (), trim='wood', seed=6)
    sv = s.G.copy(); s.G = sv @ T(rz=90); turfroof(s, D, W, Z, P, seed=4); s.G = sv
    for g in (-1, 1): b = MB(); M = T(g * 2.1, -D / 2, 0) @ T(rz=g * -98) @ T(-g * 1.05, 0); ybox(b, -1.05, 1.05, -.03, .03, .05, Z - .3, 'planks', M); [ybox(b, -1.0, 1.0, -.06, -.03, z, z + .14, 'planks', M) for z in (.4, 1.9)]; s.put(b, f'ovi{g + 1}', 'door', 'wood', [mbox(M, (0, 0, 1.25), (1.0, .04, 1.2))], hp=40)
    b = MB(); boards(b, -W / 2 + .1, W / 2 - .1, -D / 2, D / 2 - .1, 0, 'x', seed=2); [b.tube([(-2.2, y, .06), (2.2, y, .06)], .07, 'oldcut', 7) for y in np.linspace(-D / 2 + .5, D / 2 - 2, 6)]; s.put(b, 'lattia', 'fixed', 'wood', [box(0, 0, -.06, W / 2, D / 2, .06)])
    b = MB(); [b.tube([(-1.5, y, z), (1.5, y, z)], .08, 'oldcut', 7) for y, z in ((-5.4, -.32), (-6.6, -.85), (-7.8, -1.4), (-9.0, -1.95))]; [b.tube([(x, -D / 2, -.02), (x, -10, -2.45)], .09, 'creosote', 7) for x in (-1.1, 1.1)]; quad(b, [(-1.6, -10.0, -2.5), (1.6, -10.0, -2.5), (1.6, -D / 2, -.1), (-1.6, -D / 2, -.1)], 'planks'); a = math.atan2(2.4, 5.5); s.put(b, 'luiska', 'fixed', 'wood', [box(0, -7.25, -1.32, 1.6, 3.0, .06, a)]); b = MB(); B = []; piles(b, B, [(x, y) for x in (-2.8, 0, 2.8) for y in (-4.3, -1.5, 1.5, 4.3)], -.12, seed=6); s.put(b, 'paalut', 'fixed', 'wood', B)
    b = MB(); M = T(.35, 1.0, .42, rz=90) @ T(0, 0, -.0); hull(b, 5.6, 1.6, .72, 'oldcut', 'wood', M); [b.box((x, 0, .5), (.24, 1.2 - abs(x) * .14, .03), 'planks', M=M, grain=1) for x in (-1.6, 0, 1.6)]; s.put(b, 'vene', 'panel', 'wood', [mbox(M, (0, 0, .28), (2.2, .6, .34))], inner=True, hp=90); goods(s, 'tv', [('tub', -2.3, 3.6, 0, 1), ('barrel', -2.4, 2.8, 0, 2), ('box', 2.2, 3.8, 0, 3)]); b = MB(); [b.tube([(-2.88, y, 2.2), (-2.78, y + .15, 1.2), (-2.88, y + .34, 2.2)], .025, 'burlap', 5) for y in np.linspace(-3, 1.4, 9)]; [b.sphere((-2.8, y, 1.5), .08, 'cork', 7, 5) for y in np.linspace(-2.8, 1.6, 6)]; s.put(b, 'verkot', 'window', 'cloth', [box(-2.8, -.7, 1.7, .06, 2.4, .5)], ghost=True, hp=10); return s
# ------------------------------------------------------------------ walks of planks
def walk(name, L=4.0, W=2.4, rail=0, seed=0, hole=False):
    s = town(name); s.ground = False; b = MB(); B = []; piles(b, B, [(x, y) for x in (-L / 2 + .3, L / 2 - .3) for y in (-W / 2 + .2, W / 2 - .2)], seed=seed); [ybox(b, x - .1, x + .1, -W / 2 - .12, W / 2 + .12, -.3, -.2, 'creosote') for x in (-L / 2 + .3, L / 2 - .3)]; b.tube([(-L / 2 + .3, -W / 2 + .2, -.6), (-L / 2 + .3, W / 2 - .2, -2.4)], .06, 'creosote', 6); s.put(b, 'p', 'fixed', 'wood', B); b = MB(); [ybox(b, -L / 2, L / 2, y - .07, y + .07, -.2, -.05, 'creosote') for y in (-W / 2 + .25, 0, W / 2 - .25)]; boards(b, -L / 2, L / 2, -W / 2, W / 2, 0, 'y', seed=seed, skip=.05 if hole else 0); s.put(b, 'd', 'beam', 'wood', [box(0, 0, -.06, L / 2, W / 2, .06)], hp=260)
    for g in ((-1, 1) if rail == 2 else (rail,) if rail else ()): handrail(s, f'k{g + 1}', [(-L / 2 + .05, g * (W / 2 - .06)), (L / 2 - .05, g * (W / 2 - .06))])
    return s
def no_kuja_a(): return walk('no_kuja_a', seed=1)
def no_kuja_b(): return walk('no_kuja_b', rail=1, seed=2)
def no_kuja_c(): return walk('no_kuja_c', rail=2, seed=3)
def no_kuja_d(): return walk('no_kuja_d', 2.0, seed=4)
def no_laituri():
    """Quay 8 x 8 m on strong piles, planks across, bollards, a ladder into the water."""
    s = town('no_laituri'); s.ground = False; platform(s, 'l', -4, 4, -4, 4, 'y', 2.66, seed=8); b = MB(); ybox(b, -4, 4, -4.08, -3.86, -.3, .16, 'creosote', ch=.02); [b.lathe([(.16, 0), (.13, .1), (.13, .38), (.2, .44), (.2, .52), (0, .56)], 'iron', 10, M=T(x, -3.5)) for x in (-2.6, 2.6)]; s.put(b, 'reuna', 'fixed', 'wood', [box(0, -3.97, -.07, 4, .11, .23)] + [box(x, -3.5, .27, .17, .17, .28) for x in (-2.6, 2.6)])
    b = MB(); [b.tube([(x, -4.2, -4.4), (x, -4.2, .7)], .03, 'rust', 6) for x in (-.24, .24)]; [b.tube([(-.24, -4.2, -4.2 + k * .3), (.24, -4.2, -4.2 + k * .3)], .017, 'rust', 5) for k in range(15)]; s.put(b, 'tikas', 'fixed', 'steel', [box(0, -4.2, -1.9, .24, .02, 2.5)], ghost=True); return s
def no_portaat():
    """Steps from the planks down to the shore, 1.6 m."""
    s = town('no_portaat'); s.ground = False; stairs(s, 'p', T(0, -2.45, -1.6), 2.0, 1.6, 9, .27, 2, 'planks', kind='fixed'); return s
def no_luiska():
    """Ramp from the planks down to the ground: 5 m long, 1.2 m deep."""
    s = town('no_luiska'); s.ground = False; b = MB(); a = math.atan2(1.2, 5); M = T(0, 0, 0, rx=math.degrees(a)); L = math.hypot(5, 1.2); [b.box((-1.2 + .19 * (k + .5) * (2.4 / (.19 * 12.63)), -L / 2, -.025), (.18, L, .05), 'planks', M=M, grain=1) for k in range(12)]; [ybox(b, -1.2, 1.2, -L * t - .03, -L * t + .03, 0, .035, 'wood', M) for t in np.linspace(.08, .92, 10)]; [ybox(b, x - .07, x + .07, -L, 0, -.2, -.05, 'creosote', M) for x in (-.95, .95)]; s.put(b, 'r', 'fixed', 'wood', [mbox(M, (0, -L / 2, -.06), (1.2, L / 2, .06))]); return s
if __name__ == '__main__': main('nororbu', [no_rorbu_a, no_rorbu_b, no_rorbu_c, no_rorbu_d, no_rorbu_e, no_naust, no_kuja_a, no_kuja_b, no_kuja_c, no_kuja_d, no_laituri, no_portaat, no_luiska])
