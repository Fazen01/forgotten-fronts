"""The golden hill: the great pagoda with a walk inside its base, small stupas, roofed and open stairways with gates, the wall of the court, pavilions, temple lions, bells.
Run: FF_SUMMER=1 tools/blender/build.sh burma.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from burmakit import *
import clay as K
NOFRONT = -9
# ------------------------------------------------------------------ the great pagoda
def pagoda():
    """22 x 22 m base, 4.2 m high, with a vaulted walk all round inside and a terrace on top; above it golden steps, bell, rings, umbrella. 30 m."""
    s = Set('b_pagoda', ground=True); s.sky = .55; A, I_, C_, H = 11.0, 9.6, 6.8, 4.2; dw, dh = 1.25, 2.45; HV = 2.55; RV = .75
    for k in range(4):
        M = T(rz=90 * k); b = MB(); B = []
        for x0, x1 in ((-A, -dw), (dw, A)):
            quad(b, [(x0, -A, -.3), (x1, -A, -.3), (x1, -A, H), (x0, -A, H)], W, M, cell=1.7); frieze(b, M, x0 + .02, x1 - .02, 3.55, .5, 'scroll', GC, -A - .02); fringe(b, M, x0, x1, 1.05, .34, GC, -A - .025, False, w=.46)
            for z, h, d, m in ((.0, .42, .26, W), (.42, .16, .16, GOLD), (.86, .14, .10, W), (3.30, .16, .12, W), (H - .14, .20, .24, W)): ybox(b, x0 - (.24 if x0 < 0 else 0), x1 + (d if x1 > 2 else 0), -A - d, -A + .02, z, z + h, m, M, ch=0, grain=0)
            xi0, xi1 = max(x0, -I_), min(x1, I_); quad(b, [(xi1, -I_, -.1), (xi0, -I_, -.1), (xi0, -I_, HV), (xi1, -I_, HV)], 'limein', M, cell=1.7); quad(b, [(xi1, -I_ + .012, .0), (xi0, -I_ + .012, .0), (xi0, -I_ + .012, .95), (xi1, -I_ + .012, .95)], LQ, M, cell=2.5); B.append(mbox(M, ((x0 + (min(x1, I_) if x0 > 0 else x1)) / 2, -(A + I_) / 2, H / 2 - .15), ((min(x1, I_) - x0) / 2 if x0 > 0 else (x1 - x0) / 2, (A - I_) / 2, H / 2 + .15)))
        for i in range(1, 6):
            for sg in (-1, 1):
                x = sg * (dw + 1.15 + (A - dw - 1.35) * (i - .5) / 5.0)
                if i in (2, 4): ybox(b, x - .62, x + .62, -A - .06, -A + .02, 1.55, 3.05, GC, M, ch=0, grain=0); sign(b, PANEL, (x, -A - .065, 2.3), 1.1, 1.36, M, GC)
        quad(b, [(-dw, -A, dh), (dw, -A, dh), (dw, -A, H), (-dw, -A, H)], W, M, cell=1.7); quad(b, [(dw, -I_, dh), (-dw, -I_, dh), (-dw, -I_, HV + .02), (dw, -I_, HV + .02)], 'limein', M); quad(b, [(-dw, -I_, dh), (dw, -I_, dh), (dw, -A, dh), (-dw, -A, dh)], 'limein', M); quad(b, [(-dw, -A, -.1), (-dw, -I_, -.1), (-dw, -I_, dh), (-dw, -A, dh)], LQ, M, cell=2); quad(b, [(dw, -I_, -.1), (dw, -A, -.1), (dw, -A, dh), (dw, -I_, dh)], LQ, M, cell=2)
        B += [mbox(M, (0, -(A + I_) / 2, (dh + H) / 2), (dw, (A - I_) / 2, (H - dh) / 2))]
        # the walk: core wall, vault
        quad(b, [(-C_, -C_, -.1), (C_, -C_, -.1), (C_, -C_, HV), (-C_, -C_, HV)], 'limein', M, cell=1.7); quad(b, [(-C_, -C_ - .012, .0), (C_, -C_ - .012, .0), (C_, -C_ - .012, .95), (-C_, -C_ - .012, .95)], LQ, M, cell=2.5); V_ = [(I_, HV), (I_ - .42, HV + .52), (I_ - 1.4, HV + RV), (C_ + .42, HV + .52), (C_, HV)]
        for (d0, z0), (d1, z1) in zip(V_, V_[1:]):
            n = 8; P = [(-d0 + 2 * d0 * i / n, -d0, z0) for i in range(n + 1)] + [(-d1 + 2 * d1 * i / n, -d1, z1) for i in range(n + 1)]; b.add(P, [(i, n + 1 + i, n + 2 + i, i + 1) for i in range(n)], [[(P[q][0], P[q][1]) for q in (i, n + 1 + i, n + 2 + i, i + 1)] for i in range(n)], 'limein', True, M)
        frieze(b, M, -C_, C_, HV - .30, .26, 'bead', GC, -C_ - .02); frieze(b, M @ T(0, -2 * I_ + .0, 0, rz=180), -I_ + .1, I_ - .1, HV - .30, .26, 'bead', GC, -I_ - .02 + .0)
        # altar with lamps in front of the core, opposite the door
        ybox(b, -.95, .95, -C_ - .42, -C_, .0, .78, W, M, ch=.02, grain=0); ybox(b, -1.02, 1.02, -C_ - .48, -C_, .78, .88, GOLD, M, ch=.01, grain=0); sign(b, PANEL, (0, -C_ - .03, 1.62), 1.35, 1.42, M, GC); B.append(mbox(M, (0, -C_ - .24, .44), (1.0, .24, .44)))
        for x, h in ((-.72, .30), (.72, .30)): b.lathe([(.10, .88), (.05, .93), (.05, .88 + h), (.11, .90 + h), (.02, .92 + h)], GOLD, 8, M @ T(x, -C_ - .26, 0))
        s.mark('lamp', *(M @ V((0, -C_ - .75, 1.45)))[:]); s.put(b, f'w{k}', 'fixed', 'rock', B)
        # door: pilasters and a golden flame over it
        b = MB()
        for sg in (-1, 1): qbox(b, sg * (dw + .30) - .28, sg * (dw + .30) + .28, -A - .42, -A, -.1, 2.72, W, M); ybox(b, sg * (dw + .30) - .34, sg * (dw + .30) + .34, -A - .50, -A, 2.72, 2.92, GOLD, M, ch=.015, grain=0); ybox(b, sg * (dw + .30) - .33, sg * (dw + .30) + .33, -A - .48, -A, -.1, .34, GOLD, M, ch=.015, grain=0); frieze(b, M, sg * (dw + .30) - .22, sg * (dw + .30) + .22, .6, 1.9, 'scroll', GC, -A - .43)
        ybox(b, -dw - .62, dw + .62, -A - .52, -A, 2.92, 3.20, GOLD, M, ch=.02, grain=0); flame(b, M @ T(0, -A - .30, 3.18), 4.3, 3.5, GC, .16, 4); flame(b, M @ T(0, -A - .44, 3.18), 2.7, 1.9, GC, .10, 3); s.put(b, f'd{k}', 'fixed', 'rock', [mbox(M, (sg * (dw + .30), -A - .22, 1.4), (.30, .24, 1.5)) for sg in (-1, 1)] + [mbox(M, (0, -A - .24, 3.06), (dw + .6, .26, .14)), mbox(M, (0, -A - .3, 4.2), (1.1, .10, 1.0))])
        # terrace and its wall, with a gap where the stairs arrive
        b = MB(); B = [mbox(M, (0, -(A + 7.6) / 2, H - .10), (A - (.0 if k % 2 == 0 else 3.4), (A - 7.6) / 2, .10))]; a = A - (.0 if k % 2 == 0 else 3.4); quad(b, [(-a, -A, H + .06), (a, -A, H + .06), (a, -7.6, H + .06), (-a, -7.6, H + .06)], CT, M, cell=1.8); gaps = [(-A, A)] if k % 2 == 0 else [(-A, -3.55), (-2.25, A)]
        for x0, x1 in gaps:
            ybox(b, x0, x1, -A, -A + .34, H, H + .84, W, M, ch=.02, grain=0); ybox(b, x0 - .02, x1 + .02, -A - .05, -A + .39, H + .84, H + .95, W, M, ch=.02, grain=0); B.append(mbox(M, ((x0 + x1) / 2, -A + .17, H + .47), ((x1 - x0) / 2, .20, .48))); n = max(2, round((x1 - x0) / 1.7)); [bud(b, *(M @ V((x0 + .2 + (x1 - x0 - .4) * i / n, -A + .17, 0)))[:2], H + .95, .13, .46) for i in range(n + 1) if not (abs(x0 + .2 + (x1 - x0 - .4) * i / n) > A - .3 and i == 0)]; fringe(b, M, x0 + .04, x1 - .04, H + .12, .40, GC, -A - .012, False, w=.55)
        s.put(b, f't{k}', 'fixed', 'rock', B)
    # stairs up to the terrace, on the east and west side
    for k in (1, 3):
        M = T(rz=90 * k); b = MB(); B = []; n = 24; steps(b, -.62, .62, 0, 0, n, .31, (H + .06) / n, -.2, CT, W, M @ T(-10.9, -A - .88, 0, rz=-90), B); x1 = -10.9 + n * .31; ybox(b, x1, -2.2, -A - 1.5, -A, -.2, H + .06, W, M, ch=0); quad(b, [(x1, -A - 1.5, H + .065), (-2.2, -A - 1.5, H + .065), (-2.2, -A, H + .065), (x1, -A, H + .065)], CT, M); B.append(mbox(M, ((x1 - 2.2) / 2, -A - .75, H / 2), ((-2.2 - x1) / 2, .76, H / 2 + .06)))
        ybox(b, x1 + .1, -2.2, -A - 1.5, -A - 1.24, H + .06, H + .95, W, M, ch=.02); ybox(b, -2.46, -2.2, -A - 1.5, -A, H + .06, H + .95, W, M, ch=.02); B += [mbox(M, ((x1 - 2.1) / 2, -A - 1.37, H + .5), ((-2.3 - x1) / 2, .13, .45)), mbox(M, (-2.33, -A - .75, H + .5), (.13, .75, .45))]; s.put(b, f'st{k}', 'fixed', 'rock', B)
    # golden steps
    b = MB(); B = []; R4 = math.sqrt(2)
    for h, z0, z1 in ((7.6, H, 5.25), (6.95, 5.25, 6.15), (6.3, 6.15, 7.0)):
        for k in range(4):
            M = T(rz=90 * k); quad(b, [(-h, -h, z0), (h, -h, z0), (h - .12, -h + .12, z1), (-h + .12, -h + .12, z1)], GOLD, M, cell=1.9); d = h - .60; quad(b, [(-h + .1, -h + .1, z1 + .02), (h - .1, -h + .1, z1 + .02), (d, -d, z1 + .02), (-d, -d, z1 + .02)], GOLD, M, cell=2.6); ybox(b, -h - .10, h + .10, -h - .10, -h + .06, z0, z0 + .24, GOLD, M, ch=0, grain=0); ybox(b, -h - .06, h + .06, -h - .06, -h + .2, z1 - .16, z1 + .04, GOLD, M, ch=0, grain=0); fringe(b, M, -h + .1, h - .1, z0 + .27, (z1 - z0) * .52, GC, -h - .0, False, w=.62)
        B.append(box(0, 0, (z0 + z1) / 2, h, h, (z1 - z0) / 2 + .02))
    s.put(b, 'g', 'fixed', 'rock', [box(0, 0, H / 2, C_, C_, H / 2 + .1), *B]); b = MB()
    for k in range(4):
        M = T(rz=90 * k + 45) @ T(0, -h * R4 - .95, 7.0 - 1.72); stupa_(b, M, 1.0, 3.3, GOLD, GOLD, 8, square=False)
    for r, z0, z1 in ((5.95, 7.0, 7.75), (5.45, 7.75, 8.45)): b.lathe([(r + .12, z0), (r + .12, z0 + .18), (r, z0 + .24), (r - .06, z1 - .14), (r + .06, z1 - .1), (r + .04, z1), (r - .7, z1 + .02)], GOLD, 8, T(rz=22.5), smooth=False)
    P = [(5.15, 8.45), (5.2, 8.75), (4.86, 8.95), (4.92, 9.2), (4.5, 9.42), (4.30, 9.9), (4.12, 10.8), (3.92, 11.0), (3.96, 11.25), (3.78, 11.35), (3.55, 12.2), (3.15, 13.2), (2.62, 14.05), (2.22, 14.55), (2.34, 14.8)]
    for i in range(7): r = 2.15 - .17 * i; z = 14.85 + .74 * i; P += [(r, z), (r + .10, z + .22), (r + .06, z + .46), (r - .12, z + .60)]
    P += [(1.15, 20.05), (1.45, 20.35), (1.40, 20.6), (.95, 20.8), (.92, 20.95), (1.28, 21.2), (1.2, 21.45), (.80, 21.7), (.95, 22.3), (.98, 22.8), (.82, 23.8), (.52, 24.9), (.30, 25.6), (.20, 26.0)]; b.lathe(P, GOLD, 28); [fringe_ring(b, r, z, h, n) for r, z, h, n in ((3.98, 11.05, -.85, 20), (1.42, 20.55, .5, 12))]
    for r, z, h in ((1.05, 25.9, .42), (.82, 26.6, .36), (.60, 27.2, .32), (.40, 27.7, .28)): b.lathe([(r, z), (r * .98, z + .10), (r * .52, z + h), (.05, z + h + .22)], GOLD, 14); b.lathe([(.05, z + .02), (r, z)], GOLD, 14); fringe_ring(b, r - .01, z + .02, -.26, 12)
    b.lathe([(.05, 27.9), (.05, 29.4), (.16, 29.55), (.16, 29.75), (0, 29.95)], GOLD, 8); s.put(b, 'b', 'fixed', 'rock', [mbox(T(rz=a), (0, 0, z), (r * w, r * n, h)) for r, z, h, n in ((5.85, 7.37, .38, .42), (5.4, 8.1, .36, .42), (4.9, 8.98, .52, .5), (4.2, 10.4, .9, .5), (3.6, 12.0, .7, .5), (2.8, 13.6, .9, .5), (1.95, 17.3, 2.8, .6), (.95, 22.7, 2.6, 1), (.6, 27, 2.6, 1)) for w, a in ([(.92, 45 * k) for k in range(4)] if n < .6 else [(.86, 0), (.86, 45)] if n < 1 else [(.86, 0)])]); return s
def fringe_ring(b, r, z, h, n, mat=GC):
    """Flames or petals standing in a ring; negative h: hanging."""
    for i in range(n): a = 360 / n * i; w = 2 * r * math.sin(math.pi / n); fringe(b, T(rz=a) @ T(0, -r * math.cos(math.pi / n) - .02, 0), -w / 2, w / 2, z, abs(h), mat, 0, h < 0, False, w=w)
def stupa_(b, M, r, h, body, tip, seg=14, square=True, gold_=True):
    """A small stupa: steps, bell, rings, umbrella; r = half width of the foot."""
    z = 0
    if square:
        for f, dz in ((1.0, .10), (.86, .09), (.74, .08)):
            for k in range(4): N = M @ T(rz=90 * k); a = r * f; quad(b, [(-a, -a, z - (.4 if z == 0 else 0)), (a, -a, z - (.4 if z == 0 else 0)), (a, -a, z + dz * h), (-a, -a, z + dz * h)], body, N, cell=1.2); quad(b, [(-a, -a, z + dz * h), (a, -a, z + dz * h), (a * .8, -a * .8, z + dz * h), (-a * .8, -a * .8, z + dz * h)], body, N, cell=2); ybox(b, -a - .03 * r, a + .03 * r, -a - .03 * r, -a + .05, z + dz * h - .035 * h, z + dz * h + .004, tip, N, ch=0, grain=0)
            z += dz * h
    k = (h - z) / 1.0; f = lambda P: [(q * r, z + t * k) for q, t in P]; b.lathe(f([(.72, 0), (.74, .05), (.62, .08), (.64, .12), (.55, .15), (.50, .26), (.42, .36), (.29, .44), (.25, .47)]), body, seg, M); b.lathe(f([(.27, .46), (.29, .49), (.21, .51), (.24, .55), (.17, .57), (.20, .61), (.13, .63), (.20, .67), (.12, .70), (.14, .76), (.05, .88)]), tip, max(8, seg - 4), M); b.lathe(f([(.03, .845), (.15, .85), (.13, .87), (.04, .92), (.02, .99), (0, 1.0)]), tip, 8, M)
def small(name, r, h, body, tip): s = Set(name); b = MB(); stupa_(b, I4, r, h, body, tip); s.put(b, 'a', 'fixed', 'rock', [box(0, 0, .13 * h, r, r, .15 * h), box(0, 0, .42 * h, .48 * r, .48 * r, .2 * h), box(0, 0, .75 * h, .18 * r, .18 * r, .2 * h)]); return s
def b_stupa_g(): return small('b_stupa_g', 1.25, 5.6, GOLD, GOLD)
def b_stupa_w(): return small('b_stupa_w', 1.7, 7.4, W, GOLD)
def b_stupa_s(): return small('b_stupa_s', .85, 3.4, W, GOLD)
def b_stupa_v(): return small('b_stupa_v', 1.9, 6.6, BR, W)
# ------------------------------------------------------------------ the court
def b_piha():
    s = Set('b_piha', ground=False); b = MB(); quad(b, [(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], CT, cell=2.7); [quad(b, [(-4, -4, -.3), (4, -4, -.3), (4, -4, 0), (-4, -4, 0)], W, T(rz=90 * k), cell=3) for k in range(4)]; s.put(b, 'a', 'fixed', 'rock', [box(0, 0, -.15, 4, 4, .15)]); return s
def muuri(name, L=4.0, door=False):
    """Piece of the wall that holds the court, with a parapet chest high. y = 0 is the edge of the court. door: the little gate in the north."""
    s = Set(name, ground=False); s.sky = .62; b = MB(); h = L / 2; quad(b, [(-h, -1.35, -4.8), (h, -1.35, -4.8), (h, -.92, -.35), (-h, -.92, -.35)], W, cell=1.4)
    for z, q, d, m in ((-3.65, .22, .16, W), (-.55, .20, .16, W), (-.32, .30, .24, W)): y = -.92 - .43 * (-.35 - z) / 4.45 if z < -.35 else -.92; ybox(b, -h, h, y - d, y + .1, z, z + q, m, ch=0, grain=0)
    frieze(b, I4, -h, h, -1.15, .5, 'scroll', GC, -1.035); quad(b, [(-h, -.98, -.02), (h, -.98, -.02), (h, .02, -.0), (-h, .02, -.0)], CT if door else W); B = [box(0, -.5, -2.4, h, .5, 2.38), box(0, -1.05, -2.6, h, .22, 2.2)]
    for x0, x1 in ((-h, -1.0), (1.0, h)) if door else ((-h, h),): ybox(b, x0, x1, -.92, -.55, 0, .82, W, ch=.0, grain=0); ybox(b, x0, x1, -.98, -.49, .82, .94, W, ch=.02, grain=0); fringe(b, I4, x0, x1, .10, .44, GC, -.935, False, w=.57); n = max(1, round((x1 - x0) / 2)); [bud(b, x0 + (x1 - x0) * (i + .5) / n, -.735, .94, .13, .44) for i in range(n)]; B.append(box((x0 + x1) / 2, -.735, .47, (x1 - x0) / 2, .22, .47))
    if door:
        for sg in (-1, 1): ybox(b, sg * 1.28 - .28, sg * 1.28 + .28, -1.02, -.44, -.1, 2.75, W, ch=.03, grain=0); ybox(b, sg * 1.28 - .34, sg * 1.28 + .34, -1.08, -.38, 2.55, 2.75, GOLD, ch=.02, grain=0); B.append(box(sg * 1.28, -.73, 1.35, .28, .29, 1.4))
        ybox(b, -1.72, 1.72, -1.06, -.40, 2.75, 3.10, W, ch=.03, grain=0); ybox(b, -1.80, 1.80, -1.12, -.34, 3.10, 3.22, GOLD, ch=.02, grain=0); [frieze(b, T(0, -.73, 0, rz=r), -1.6, 1.6, 2.80, .26, 'scroll', GC, -.34) for r in (0, 180)]; flame(b, T(0, -.73, 3.2), 2.7, 1.9, GC, .14, 4); B.append(box(0, -.73, 3.0, 1.75, .35, .25)); B.append(box(0, -.73, 3.7, .7, .1, .6))
    s.put(b, 'a', 'fixed', 'rock', B); return s
def b_muuri(): return muuri('b_muuri')
def b_muuri_k(): return muuri('b_muuri_k', 1.27)
def b_muuri_m(): return muuri('b_muuri_m', 3.25)
def b_muuri_o(): return muuri('b_muuri_o', 4.0, True)
def b_kulma():
    s = Set('b_kulma', ground=False); s.sky = .62; b = MB(); ybox(b, -1.45, .30, -1.45, .30, -4.8, 1.05, W, ch=.03, grain=0); [ybox(b, -1.45 - d, .30 + d * .3, -1.45 - d, .30 + d * .3, z, z + h, m, ch=.02, grain=0) for z, h, d, m in ((-3.65, .22, .12, W), (-.4, .34, .20, W), (.95, .16, .14, GOLD))]; stupa_(b, T(-.575, -.575, 1.1), .74, 2.9, W, GOLD, 12); s.put(b, 'a', 'fixed', 'rock', [box(-.575, -.575, -1.85, .9, .9, 2.95), box(-.575, -.575, 1.9, .5, .5, .85)]); return s
def tazaung():
    """Open pavilion: raised floor, red pillars, three roofs and a spire."""
    s = Set('b_tazaung'); s.sky = .55; h = 2.55; b = MB(); F = .32
    for k in range(4): M = T(rz=90 * k); quad(b, [(-h - .45, -h - .45, -.3), (h + .45, -h - .45, -.3), (h + .45, -h - .45, F), (-h - .45, -h - .45, F)], W, M, cell=1.8); ybox(b, -h - .5, h + .5, -h - .5, -h - .40, F - .1, F, GOLD, M, ch=0, grain=0)
    quad(b, [(-h - .45, -h - .45, F), (h + .45, -h - .45, F), (h + .45, h + .45, F), (-h - .45, h + .45, F)], CT, cell=1.8); s.put(b, 'f', 'fixed', 'rock', [box(0, 0, F / 2 - .1, h + .47, h + .47, F / 2 + .1)]); Z = 3.35
    for i, (x, y) in enumerate(((-h, -h), (h, -h), (h, h), (-h, h))): column(s, f'c{i}', x, y, F, Z, .17)
    for i, (x, y) in enumerate(((0, -h), (h, 0), (0, h), (-h, 0))): column(s, f'e{i}', x, y, F, Z, .13, hp=200)
    b = MB(); B = []
    for k in range(4): M = T(rz=90 * k); ybox(b, -h - .1, h + .1, -h - .09, -h + .09, Z - .02, Z + .30, RD, M, ch=0, grain=0); [frieze(b, M @ T(0, -h, 0, rz=r), -h, h, Z + .0, .28, 'scroll', GC, -.10) for r in (0, 180)]; [fringe(b, M, a, e, Z - .02, .36, GC, -h, True, True, w=.62) for a, e in ((-h + .2, -.15), (.15, h - .2))]; B.append(mbox(M, (0, -h, Z + .14), (h, .09, .16)))
    s.put(b, 'l', 'beam', 'wood', B, hp=260); q = MB(); quad(q, [(-h, h, Z + .26), (h, h, Z + .26), (h, -h, Z + .26), (-h, -h, Z + .26)], LQ, cell=1.8); s.put(q, 'k', 'roof', 'wood', [box(0, 0, Z + .28, h, h, .03)], hp=90); pyat(s, 'r', h, h, Z + .24, 3, .60, 1.0, .85); lampion(s, 0, 0, 2.75, Z + .26); return s
# ------------------------------------------------------------------ stairways
XW = 2.375  # middle of the side walls
RP = [(0, 6.62), (.75, 6.10), (1.62, 5.52), (1.18, 5.52), (1.18, 5.18), (2.0, 4.74), (3.12, 4.16)]  # outline of the roof over a stairway: across, height above the lower end of its section
def rh(x):
    """Height of the top of that roof at x."""
    x = abs(x); return 6.62 - .693 * x if x <= 1.62 else (4.16 + (3.12 - x) * .526 if x > 1.62 else 5.18)
def porras(name, broken=False):
    """6 m of roofed stairs, 3 m up. Two pieces of roof, each a step higher than the one before."""
    s = Set(name, ground=False); s.sky = .55; b = MB(); B = []; n = 18; steps(b, -2.2, 2.2, 0, 0, n, 6 / n, 3 / n, -.55, CT, W, None, B, sides=False); quad(b, [(-2.2, 6, 2.3), (-2.2, 6, 3), (2.2, 6, 3), (2.2, 6, 2.3)], W); s.put(b, 'st', 'fixed', 'rock', B); ang = math.degrees(math.atan(.5)); L = math.hypot(6, 3)
    for sg in (-1, 1):
        if broken and sg > 0: parts = [(0, 2.2), (4.6, 6)]
        else: parts = [(0, 6)]
        for i, (y0, y1) in enumerate(parts):
            b = MB(); zf = lambda y: y / 2; low, top = -1.3, .86; x0, x1 = sg * XW - .17, sg * XW + .17; P = lambda x, y, z: (x, y, zf(y) + z); quad(b, [P(x1, y0, low), P(x1, y1, low), P(x1, y1, top), P(x1, y0, top)], W, cell=1.4); quad(b, [P(x0, y1, low), P(x0, y0, low), P(x0, y0, top), P(x0, y1, top)], W, cell=1.4); quad(b, [P(x0, y0, top), P(x1, y0, top), P(x1, y1, top), P(x0, y1, top)], W, cell=1.4); quad(b, [P(x0, y0, low), P(x1, y0, low), P(x1, y0, top), P(x0, y0, top)], W); quad(b, [P(x1, y1, low), P(x0, y1, low), P(x0, y1, top), P(x1, y1, top)], W)
            M = T(sg * XW, (y0 + y1) / 2, zf((y0 + y1) / 2), rx=ang); l = (y1 - y0) / math.cos(rad(ang)); ybox(b, -.21, .21, -l / 2, l / 2, (top) * math.cos(rad(ang)) - .02, top * math.cos(rad(ang)) + .08, RD, M, ch=.012, grain=1); h = (top + .9) * math.cos(rad(ang)); s.put(b, f'w{"ab"[sg > 0]}{i}', 'wall' if broken else 'fixed', 'rock', [mbox(M @ T(0, 0, top * math.cos(rad(ang)) - h / 2 + .05), (0, 0, 0), (.18, l / 2, h / 2))], hp=420 if broken else None)
        for j, y in enumerate((.18, 3.0)):
            z0 = y / 2 + .92
            if broken and sg > 0 and j == 1: b = MB(); b.tube([(sg * XW, y, 0.3), (sg * XW, y, z0 + .75)], .15, RD, 10, endmat='splinter'); s.put(b, f'c{sg}{j}', 'beam', 'wood', [box(sg * XW, y, z0 - .1, .15, .15, .75)], hp=200); continue
            column(s, f'c{sg}{j}', sg * XW, y, z0, 1.5 * j + 4.12, .145, base=False, hp=240)
    for k in range(2):
        z = 1.5 * k; y0, y1 = 3 * k + .02, 3 * k + 3.02; N = T(0, 0, z); b = MB(); BX = []
        for sg in (-1, 1):
            if broken and sg > 0: continue
            ybox(b, sg * XW - .10, sg * XW + .10, y0, y1, 4.10, 4.34, RD, N, ch=0, grain=1); R = N @ T(sg * XW, (y0 + y1) / 2, 0, rz=90 * sg); BX.append(mbox(N, (sg * XW, (y0 + y1) / 2, 4.22), (.11, 1.5, .13)))
            for r in (0, 180): frieze(b, R @ T(rz=r), -1.5, 1.5, 4.10, .24, 'scroll', GC, -.108)
            fringe(b, R, -1.36, 1.36, 4.10, .34, GC, 0, True, True, w=.68)
        ybox(b, -XW, (0 if broken else XW), y0 + .04, y0 + .20, 4.12, 4.32, RD, N, ch=0, grain=0); BX.append(mbox(N, (-XW / 2 if broken else 0, y0 + .12, 4.22), (XW / 2 if broken else XW, .09, .11))); s.put(b, f'l{k}', 'beam', 'wood', BX, hp=240)
        for sg in (-1, 1):
            if broken and sg > 0 and k == 1:
                b = MB(); [strut(b, (.1, y, z + 6.45), (sg * (1.9 if y < 4.5 else 1.2), y, z + (5.2 if y < 4.5 else 5.7)), .07, .10, RD) for y in (3.4, 4.3, 5.4)]; ybox(b, -.08, .10, y0, y1, z + 6.42, z + 6.56, RD, ch=0, grain=1); s.put(b, f'x{k}', 'roof', 'wood', [box(.6, (y0 + y1) / 2, z + 6.1, .6, 1.3, .1)], hp=60); continue
            b = MB(); BX = []; a, e = y0 - .16, y1 + .02
            for (xa, za), (xb, zb), m in (((3.12, 4.16), (1.18, 5.18), RR), ((1.62, 5.52), (0, 6.62), RR)):
                p = [(sg * xa, a, z + za), (sg * xa, e, z + za), (sg * xb, e, z + zb), (sg * xb, a, z + zb)]; p = p if sg > 0 else [p[1], p[0], p[3], p[2]]; l = math.hypot(xa - xb, zb - za); uv = [(0, 0), (3, 0), (3, l), (0, l)]; quad(b, p, m, None, uv, 1.5); q = [(x, y, c - .06) for x, y, c in p[::-1]]; quad(b, q, RD, None, [(u, w) for u, w in uv[::-1]], 1.5); quad(b, [(sg * xa, (a, e)[sg < 0], z + za - .16), (sg * xa, (e, a)[sg < 0], z + za - .16), (sg * xa, (e, a)[sg < 0], z + za + .03), (sg * xa, (a, e)[sg < 0], z + za + .03)], GC, None, [(0, 1 - 446 / 1024), (3, 1 - 446 / 1024), (3, 1 - 386 / 1024), (0, 1 - 386 / 1024)], 9); an = math.degrees(math.atan2(zb - za, xa - xb)); BX.append(mbox(T(sg * (xa + xb) / 2, (a + e) / 2, z + (za + zb) / 2 - .02, ry=sg * an), (0, 0, 0), (l / 2, (e - a) / 2, .05)))
            xa, za = 3.13, 4.05; fringe(b, T(sg * xa, (a + e) / 2, z, rz=90 * sg), -(e - a) / 2, (e - a) / 2, za, .28, GC, 0, True, False, w=.42); R = T(sg * 1.18, (a + e) / 2, z, rz=90 * sg); quad(b, [(-(e - a) / 2, 0, 5.12), ((e - a) / 2, 0, 5.12), ((e - a) / 2, 0, 5.86), (-(e - a) / 2, 0, 5.86)], RD, R, cell=2); frieze(b, R, -(e - a) / 2, (e - a) / 2, 5.20, .30, 'scroll', GC, -.012); s.put(b, f'r{k}{"ab"[sg > 0]}', 'roof', 'wood', BX, hp=95)
        # the front of this piece of roof, over the back of the one below: red and gold, with flames along the edge
        b = MB(); X = [-3.1, -2.6, -2.1, -1.62, -1.6, -1.18, -.6, 0, .6, 1.18, 1.6, 1.62, 2.1, 2.6, 3.1]; X = [x for x in X if not (broken and k == 1 and x > 0)]; y = y0 - .14
        for x0, x1 in zip(X, X[1:]):
            m = (x0 + x1) / 2; f = lambda x, d: rh(x + (m - x) * .02) + z + d
            if x1 - x0 > .03: quad(b, [(x0, y, f(x0, -1.62)), (x1, y, f(x1, -1.62)), (x1, y, f(x1, -.04)), (x0, y, f(x0, -.04))], LQ, None, [(x0, rh(x0 + (m - x0) * .02) - 1.62), (x1, rh(x1 + (m - x1) * .02) - 1.62), (x1, rh(x1 + (m - x1) * .02) - .04), (x0, rh(x0 + (m - x0) * .02) - .04)], 9)
        for sg in (-1, 1):
            if broken and k == 1 and sg > 0: continue
            for (xa, za), (xb, zb) in (((3.12, 4.16), (1.62, 4.95)), ((1.62, 5.52), (0, 6.62))): l = math.hypot(xa - xb, zb - za); an = math.degrees(math.atan2(zb - za, xa - xb)); R = T(sg * (xa + xb) / 2, y - .03, z + (za + zb) / 2, ry=sg * an); ybox(b, -l / 2, l / 2, -.03, .05, -.14, .07, GOLD, R, ch=0, grain=0); fringe(b, R, -l / 2, l / 2, .05, .30, GC, 0, False, False, w=.40)
        flame(b, T(0, y - .03, z + 6.60), .62, .95, GC, .05, 2); s.put(b, f'g{k}', 'roof', 'wood', [box(0, y0 - .12, z + 5.0, 2.4, .04, .8), box(0, y0 - .12, z + 6.0, 1.0, .04, .5)], hp=90)
    if not broken: lampion(s, 0, 3.2, 4.1, 5.72)
    return s
def b_porras(): return porras('b_porras')
def b_porras_r(): return porras('b_porras_r', True)
def gate(name, X, D, Z, floor0=0, floor1=None, cols=(0,), n=4, sp=3.4, sides=False, low=-.6, base=False, k=.60, rise=1.15):
    """Hall over a stairway where it meets a level: X, D = half width and depth, open to all four sides, a tower of roofs above."""
    s = Set(name, ground=False); s.sky = .55; floor1 = D if floor1 is None else floor1; b = MB(); xo = X + .35
    if floor1 > floor0: quad(b, [(-xo, floor0, 0), (xo, floor0, 0), (xo, floor1, 0), (-xo, floor1, 0)], CT, cell=1.8); quad(b, [(-xo, floor0, low), (xo, floor0, low), (xo, floor0, 0), (-xo, floor0, 0)], W, cell=2); quad(b, [(xo, floor1, low), (-xo, floor1, low), (-xo, floor1, 0), (xo, floor1, 0)], W, cell=2); quad(b, [(xo, floor0, low), (xo, floor1, low), (xo, floor1, 0), (xo, floor0, 0)], W, cell=2); quad(b, [(-xo, floor1, low), (-xo, floor0, low), (-xo, floor0, 0), (-xo, floor1, 0)], W, cell=2); s.put(b, 'f', 'fixed', 'rock', [box(0, (floor0 + floor1) / 2, low / 2, xo, (floor1 - floor0) / 2, -low / 2)])
    ys = (.22, D - .22); i = 0
    for x in sorted({-X, X, *cols} - {0} if 0 in cols else {-X, X, *cols}):
        for y in ys: column(s, f'c{i}', x, y, 0, Z, .20 if abs(x) == X else .16, hp=340); i += 1
    cy = D / 2; hx, hy = X + .12, D / 2 - .10; b = MB(); B = []; top = Z + 1.25
    for q in range(4):
        M = T(0, cy, 0, rz=90 * q); a, d = (hx, hy) if q % 2 == 0 else (hy, hx)
        for r in (0, 180): N = M @ T(0, -d, 0, rz=r); quad(b, [(-a, -.09, Z), (a, -.09, Z), (a, -.09, top), (-a, -.09, top)], LQ, N, cell=9); frieze(b, N, -a, a, Z + .02, .34, 'scroll', GC, -.105); frieze(b, N, -a, a, top - .30, .24, 'bead', GC, -.105)
        quad(b, [(-a, -d - .09, Z), (-a, -d + .09, Z), (a, -d + .09, Z), (a, -d - .09, Z)], RD, M); XX = sorted([-a + .1, a - .1] + ([c for c in cols if c] if q % 2 == 0 else [])); [fringe(b, M, u + .12, w - .12, Z, .52, GC, -d, True, True, w=min(.9, (w - u) / 3)) for u, w in zip(XX, XX[1:])]; B.append(mbox(M, (0, -d, (Z + top) / 2), (a, .10, (top - Z) / 2)))
    s.put(b, 'l', 'beam', 'wood', B, hp=420); q = MB(); quad(q, [(-hx, cy + hy, top - .05), (hx, cy + hy, top - .05), (hx, cy - hy, top - .05), (-hx, cy - hy, top - .05)], RD, cell=1.8); s.put(q, 'k', 'roof', 'wood', [box(0, cy, top - .03, hx, hy, .04)], hp=130); pyat(s, 'r', hx, hy, top - .06, n, k, rise, .85, cy=cy, sp=sp, sr=.5, neck=.62); [flame(q := MB(), T(0, cy + sg * (hy + .62), top + .18), 2.0, 1.9, GC, .08, 4) or s.put(q, f'p{j}', 'roof', 'wood', [box(0, cy + sg * (hy + .62), top + .9, .7, .05, .7)], hp=60) for j, sg in enumerate((-1, 1))]; lampion(s, 0, cy, Z - .5, top - .05); return s
def b_tasanne(): return gate('b_tasanne', XW, 4.0, 3.75, 0, 4.0)
def b_portti(): return gate('b_portti', XW, 4.4, 3.9, 0, 1.0, n=5, sp=3.8)
def b_portti_s(): return gate('b_portti_s', 4.4, 4.6, 4.0, 0, 1.0, cols=(-1.6, 1.6), n=5, sp=4.2, k=.62)
def b_avoporras():
    """6 m of the wide white stairs, open to the sky."""
    s = Set('b_avoporras', ground=False); s.sky = .7; b = MB(); B = []; n = 18; X = 4.2; steps(b, -X, X, 0, 0, n, 6 / n, 3 / n, -.55, CT, W, None, B, sides=False); s.put(b, 'st', 'fixed', 'rock', B); ang = math.degrees(math.atan(.5)); c = math.cos(rad(ang))
    for sg in (-1, 1):
        b = MB(); x0, x1 = sg * 4.45 - .27, sg * 4.45 + .27; low, top = -1.4, .72; P = lambda x, y, z: (x, y, y / 2 + z); quad(b, [P(x1, 0, low), P(x1, 6, low), P(x1, 6, top), P(x1, 0, top)], W, cell=1.4); quad(b, [P(x0, 6, low), P(x0, 0, low), P(x0, 0, top), P(x0, 6, top)], W, cell=1.4); quad(b, [P(x0, 0, low), P(x1, 0, low), P(x1, 0, top), P(x0, 0, top)], W); quad(b, [P(x1, 6, low), P(x0, 6, low), P(x0, 6, top), P(x1, 6, top)], W); M = T(sg * 4.45, 3, 1.5, rx=ang); l = 6 / c; b.tube([(0, -l / 2, top * c + .02), (0, l / 2, top * c + .02)], .30, W, 10, caps=True, M=M); [b.lathe([(.325, y - .05), (.325, y + .05)], GOLD, 10, M @ T(0, 0, top * c + .02) @ T(rx=-90)) for y in (-2.2, 0, 2.2)]; h = (top + .9) * c; s.put(b, 'wab'[0] + 'ab'[sg > 0], 'fixed', 'rock', [mbox(M @ T(0, 0, top * c - h / 2 + .16), (0, 0, 0), (.29, l / 2, h / 2 + .1))])
    return s
def b_avotasanne():
    """Level place between two flights of the white stairs, with posts and golden buds."""
    s = Set('b_avotasanne', ground=False); s.sky = .7; b = MB(); X = 4.75; quad(b, [(-X, 0, 0), (X, 0, 0), (X, 4, 0), (-X, 4, 0)], CT, cell=2); [quad(b, q, W, cell=2) for q in ([(-X, 0, -.6), (X, 0, -.6), (X, 0, 0), (-X, 0, 0)], [(X, 4, -.6), (-X, 4, -.6), (-X, 4, 0), (X, 4, 0)], [(X, 0, -.6), (X, 4, -.6), (X, 4, 0), (X, 0, 0)], [(-X, 4, -.6), (-X, 0, -.6), (-X, 0, 0), (-X, 4, 0)])]; B = [box(0, 2, -.3, X, 2, .3)]
    for sg in (-1, 1):
        for y in (.3, 3.7): ybox(b, sg * 4.45 - .36, sg * 4.45 + .36, y - .36, y + .36, -.6, 1.55, W, ch=.03, grain=0); ybox(b, sg * 4.45 - .43, sg * 4.45 + .43, y - .43, y + .43, 1.45, 1.62, GOLD, ch=.02, grain=0); bud(b, sg * 4.45, y, 1.62, .27, .95); B.append(box(sg * 4.45, y, .8, .38, .38, .85))
    s.put(b, 'a', 'fixed', 'rock', B); return s
# ------------------------------------------------------------------ the lions
def lion():
    """Guardian lion of a Burmese temple, sculpted: it sits, chest out, mouth open, mane in curls, flames on its head. 4.2 m without its foot."""
    h = .040; G = K.Clay((-1.35, -2.0, -.1), (1.35, 2.0, 4.75), h); sm = K.smin
    def curls(P): x, y, z = P; m = K.ss(.05, .35, y + .55 + .25 * np.abs(x)) * K.ss(2.25, 2.55, z); return .075 * m * (np.sin(x * 15) * np.sin(y * 15 + 1) * np.sin(z * 15) > .0) * np.abs(np.sin(x * 15) * np.sin(y * 15 + 1) * np.sin(z * 15)) ** .5
    def f(P):
        x, y, z = P; a = np.abs(x); Q = (a, y, z); d = K.cap(Q, (0, .55, 1.0), (0, -.05, 2.35), .80, .70); d = sm(d, K.ell(Q, (0, -.42, 2.05), (.70, .52, .82)), .25); d = sm(d, K.ell(Q, (.62, .72, .72), (.44, .82, .76)), .18); d = sm(d, K.ell(Q, (.76, -.12, .19), (.27, .58, .22)), .12)
        leg = sm(K.cap(Q, (.47, -.52, 1.85), (.50, -.72, .55), .30, .235), K.ell(Q, (.51, -.95, .20), (.31, .44, .24)), .14); toes = np.minimum.reduce([K.cap(Q, (.51 + t * .19, -1.12, .16), (.51 + t * .20, -1.34, .12), .115, .10) for t in (-1, 0, 1)]); d = sm(d, sm(leg, toes, .03), .10); d = sm(d, np.minimum.reduce([K.cap(Q, (.76 + t * .16, -.45, .13), (.77 + t * .17, -.68, .11), .10, .09) for t in (-1, 0, 1)]), .03)
        d = sm(d, K.ell(Q, (0, -.12, 2.98), (.86, .74, .82)), .16)  # mane
        head = K.ell(Q, (0, -.70, 3.22), (.64, .62, .56)); up = K.box(Q, (0, -1.18, 3.20), (.42, .40, .17), .13); head = sm(head, up, .14); head = sm(head, K.ell(Q, (0, -1.56, 3.38), (.22, .15, .14)), .08); head = sm(head, K.box(Q, (0, -1.06, 2.66), (.35, .40, .11), .09), .12); mouth = K.box(Q, (0, -1.30, 2.905), (.36, .62, .115), .06); head = K.smax(head, -mouth, .04); head = sm(head, K.ell(Q, (0, -1.10, 2.80), (.20, .36, .07)), .02)
        head = np.maximum(head, -K.ell(Q, (.10, -1.70, 3.36), (.055, .09, .05))); head = sm(head, K.cap(Q, (.08, -1.22, 3.68), (.58, -.98, 3.80), .10, .07), .05); head = sm(head, K.ell(Q, (.31, -1.14, 3.52), (.17, .15, .16)), .015)
        for i in range(5): t = i / 4; head = np.minimum(head, K.cap(Q, (.06 + .30 * t, -1.52 + .10 * t * t * 3, 3.05), (.06 + .30 * t, -1.54 + .10 * t * t * 3, 2.94 - (.09 if i == 3 else 0)), .045, .02))
        for i in range(4): t = i / 3; head = np.minimum(head, K.cap(Q, (.08 + .24 * t, -1.38 + .10 * t * t * 2, 2.76), (.08 + .24 * t, -1.40 + .10 * t * t * 2, 2.86 + (.08 if i == 3 else 0)), .04, .018))
        d = sm(d, head, .06); d = sm(d, K.cap(Q, (.66, -.48, 3.50), (.98, -.40, 3.96), .17, .04), .05)
        for c, e, r in (((0, -.75, 3.72), (0, -.45, 4.62), .20), ((.30, -.62, 3.68), (.42, -.40, 4.32), .16), ((.52, -.35, 3.55), (.76, -.10, 4.02), .15), ((0, .1, 3.72), (0, .42, 4.22), .19), ((.40, .22, 3.45), (.60, .52, 3.82), .17), ((0, .52, 3.2), (0, .92, 3.52), .17), ((.45, .45, 2.95), (.66, .82, 3.15), .15)): d = sm(d, K.cap(Q, c, e, r, .025), .07)
        T_ = [(0, 1.38, .22), (0, 1.62, .75), (0, 1.40, 1.35), (0, 1.12, 1.80), (0, 1.26, 2.30), (0, 1.52, 2.62)]
        for i in range(5): d = sm(d, K.cap(Q, T_[i], T_[i + 1], .17 - .018 * i, .17 - .018 * (i + 1) if i < 4 else .03), .05)
        ring = np.sqrt((np.sqrt((x / .82) ** 2 + ((y + .16) / .70) ** 2) - 1) ** 2 * .55 + (z - 2.30 - .24 * (y + .16)) ** 2) - .085; d = sm(d, ring, .02); d = sm(d, K.ell(Q, (0, -.98, 2.02), (.15, .13, .17)), .03); return d.astype(np.float32)
    p, q = G.shape(f, curls, reach=.12); me = bpy.data.meshes.new('l'); me.from_pydata(p.tolist(), [], q.tolist()); me.update(); o = bpy.data.objects.new('l', me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = 6400 / (2 * len(q)); only(o); bpy.ops.object.modifier_apply(modifier='d'); me = o.data; v = [tuple(c.co) for c in me.vertices]; F = [tuple(c.vertices) for c in me.polygons]
    if sum((V(v[g[1]]) - V(v[g[0]])).cross(V(v[g[2]]) - V(v[g[0]])).dot(V(v[g[0]]) - V((0, 0, 1.7))) for g in F) < 0: F = [g[::-1] for g in F]
    def mat(c):
        x, y, z = c; a = abs(x); e = math.dist((a, y, z), (.31, -1.24, 3.52))
        if e < .15: return 'black_b' if math.dist((a, y, z), (.30, -1.31, 3.51)) < .085 else W
        if 2.74 < z < 3.02 and y < -.72 and a < .37 and not (y < -1.46 + .1 * a): return RD
        if z > 3.62 or (y > -.42 and z > 2.42) or (y > 1.05) or (abs(z - 2.30 - .24 * (y + .16)) < .12 and z > 1.9): return GOLD
        return GOLD if e < .24 or (z < .16 and y < -.95) else W
    s = Set('b_leijona'); s.sky = .62; b = MB(); N = T(0, 0, 1.15); by = {}
    for g in F: c = [sum(v[i][k] for i in g) / len(g) for k in range(3)]; by.setdefault(mat(c), []).append(g)
    for m, L in by.items(): use = sorted({i for g in L for i in g}); at = {i: k for k, i in enumerate(use)}; vv = [v[i] for i in use]; ff = [tuple(at[i] for i in g) for g in L]; b.add(vv, ff, autouv(vv, ff), m, True, N)
    bpy.data.objects.remove(o); ybox(b, -1.35, 1.35, -1.75, 1.95, -.6, .30, W, ch=.03, grain=0); ybox(b, -1.20, 1.20, -1.60, 1.80, .30, .98, RD, ch=0, grain=0); [frieze(b, M, -L, L, .38, .52, 'scroll', GC, y) for M, L, y in ((T(0, .1), 1.18, -1.715), (T(0, .1, rz=180), 1.18, -1.715), (T(0, .1, rz=90), 1.66, -1.215), (T(0, .1, rz=-90), 1.66, -1.215))]; ybox(b, -1.40, 1.40, -1.80, 2.0, .98, 1.16, W, ch=.03, grain=0); s.put(b, 'a', 'fixed', 'rock', [box(0, .1, .28, 1.38, 1.88, .88), box(0, .3, 2.2, .85, .95, 1.1), box(0, -.55, 4.0, .65, .8, .85), box(0, -.75, 1.9, .7, .45, .8)], sharp=70); return s
# ------------------------------------------------------------------ small things of the hill
def b_kello():
    """Large bronze bell between two red posts."""
    s = Set('b_kello'); [column(s, f'c{i}', x, 0, 0, 2.9, .17, kind='beam') for i, x in enumerate((-1.25, 1.25))]; b = MB(); ybox(b, -1.75, 1.75, -.16, .16, 2.86, 3.18, RD, ch=.02, grain=0); [frieze(b, T(rz=r), -1.7, 1.7, 2.88, .28, 'scroll', GC, -.17) for r in (0, 180)]; [flame(b, T(x, 0, 3.16), .8, .8, GC, .05, 2) for x in (-1.6, 0, 1.6)]; s.put(b, 'l', 'beam', 'wood', [box(0, 0, 3.02, 1.75, .17, .17)], hp=260); b = MB(); b.lathe([(.60, .78), (.64, .80), (.62, .92), (.54, 1.15), (.50, 1.55), (.47, 1.92), (.38, 2.12), (.18, 2.22), (.14, 2.3), (0, 2.32)], 'bronze', 20); b.lathe([(.54, .84), (.60, .78)], 'bronze', 20); b.lathe([(.44, 1.9), (.48, 1.5), (.54, .84)], 'bronze', 20); [b.lathe([(r, z - .02), (r + .02, z), (r, z + .02)], 'bronze', 20) for r, z in ((.565, 1.06), (.505, 1.5), (.485, 1.84))]; b.tube([(0, 0, 2.28), (.09, 0, 2.46), (0, 0, 2.62), (-.09, 0, 2.46), (0, 0, 2.28)], .035, 'bronze', 6); b.tube([(0, 0, 2.6), (0, 0, 2.9)], .03, 'iron', 6); s.put(b, 'k', 'panel', 'metal', [box(0, 0, 1.55, .5, .5, .78)], hp=600); return s
def b_tanko():
    """Tall prayer pole with a golden top and long streamers."""
    s = Set('b_tanko'); b = MB(); b.lathe([(.62, -.2), (.62, .3), (.5, .34), (.46, .62), (.3, .7), (.3, .8)], W, 12); b.tube([(0, 0, .7), (0, 0, 9.4)], [.12, .07], RD, 9); [b.lathe([(.13 - .004 * z, z), (.16 - .004 * z, z + .06), (.13 - .004 * z, z + .12)], GOLD, 9) for z in (1.0, 2.6, 4.2, 5.8, 7.4)]; b.lathe([(.08, 9.3), (.34, 9.42), (.30, 9.52), (.08, 9.62), (.2, 9.8), (.18, 9.95), (.05, 10.2), (.0, 10.7)], GOLD, 10); s.put(b, 'a', 'beam', 'wood', [box(0, 0, .25, .55, .55, .5), box(0, 0, 5, .11, .11, 4.6)], hp=300); b = MB(); n = 14; P = [(.12 + .34 * math.sin(i * .55) * (i / n) + .3 * i / n, 0, 9.2 - 6.2 * i / n) for i in range(n + 1)]; v = [(x + .10 * sg * (1 if i else .5), .05 * math.sin(i * .9), z) for i, (x, _, z) in enumerate(P) for sg in (-1, 1)]; F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]; [b.add(v, [g[::o] for g in F], [[(v[q][0], v[q][2]) for q in g[::o]] for g in F], 'clothw', True) for o in (1, -1)]; s.put(b, 'n', 'window', 'canvas', [box(.45, 0, 6, .3, .05, 3)], ghost=True, hp=8); return s
def b_varjo():
    """Golden umbrella on a pole."""
    s = Set('b_varjo'); b = MB(); b.lathe([(.26, -.1), (.26, .16), (.14, .22), (.05, .26)], W, 10); b.tube([(0, 0, .1), (0, 0, 2.7)], .035, RD, 7); b.lathe([(.98, 2.32), (.80, 2.48), (.42, 2.66), (.06, 2.76), (0, 2.95)], GOLD, 14); b.lathe([(.05, 2.70), (.42, 2.60), (.80, 2.42), (.98, 2.32)], RD, 14); fringe_ring(b, .97, 2.33, -.22, 14); s.put(b, 'a', 'panel', 'wood', [box(0, 0, 1.2, .08, .08, 1.3), box(0, 0, 2.5, .8, .8, .15)], hp=30); return s
def b_ruukut():
    """Stand with water jars for thirsty walkers, under a small thatched roof."""
    s = Set('b_ruukut'); b = MB(); [b.tube([(x, y, -.2), (x, y, 2.0 + (.35 if y == 0 else 0))], .05, TK, 7) for x in (-1.0, 1.0) for y in (-.42, .42)]; ybox(b, -1.1, 1.1, -.45, .45, .62, .70, TK, ch=0); s.put(b, 'a', 'wall', 'wood', [box(0, 0, .4, 1.1, .45, .32), *[box(x, 0, 1.2, .06, .45, .9) for x in (-1.0, 1.0)]], hp=120); b = MB(); [pot(b, x, 0, .70, .27, .46, 'terrab') or b.lathe([(.16, 1.17), (.10, 1.20), (0, 1.22)], TK, 9, T(x, 0, 0)) for x in (-.72, 0, .72)]; s.put(b, 'r', 'window', 'glass', [box(0, 0, .95, 1.0, .27, .26)], ghost=True, hp=8); b = MB(); [quad(b, q, m, cell=.8) for q, m in (([(-1.35, -.85, 1.85), (1.35, -.85, 1.85), (1.35, 0, 2.42), (-1.35, 0, 2.42)], 'olkih'), ([(1.35, .85, 1.85), (-1.35, .85, 1.85), (-1.35, 0, 2.42), (1.35, 0, 2.42)], 'olkih'), ([(-1.35, 0, 2.30), (1.35, 0, 2.30), (1.35, -.85, 1.74), (-1.35, -.85, 1.74)], TK), ([(1.35, 0, 2.30), (-1.35, 0, 2.30), (-1.35, .85, 1.74), (1.35, .85, 1.74)], TK), ([(-1.35, -.85, 1.74), (1.35, -.85, 1.74), (1.35, -.85, 1.85), (-1.35, -.85, 1.85)], 'olkih'), ([(1.35, .85, 1.74), (-1.35, .85, 1.74), (-1.35, .85, 1.85), (1.35, .85, 1.85)], 'olkih'))]; [b.prism([(-.85 * sg, 1.80), (0, 2.38), (.85 * sg, 1.80)], .05, TK, T(x, 0, 0)) for x, sg in ((-1.3, 1), (1.3, 1))]; s.put(b, 'k', 'roof', 'wood', [box(0, 0, 2.1, 1.35, .85, .25)], hp=60); return s
def b_lamput():
    """Row of small oil lamps on a white ledge."""
    s = Set('b_lamput'); b = MB(); ybox(b, -1.5, 1.5, -.22, .22, -.1, .74, W, ch=.02, grain=0); ybox(b, -1.56, 1.56, -.28, .28, .74, .84, GOLD, ch=.015, grain=0); [b.lathe([(.055, .84), (.075, .88), (.06, .91), (0, .895)], 'terrab', 7, T(-1.35 + .3 * i, .02 * (-1) ** i, 0)) for i in range(10)]; s.put(b, 'a', 'wall', 'rock', [box(0, 0, .38, 1.55, .26, .46)], hp=500); return s
def b_naula():
    """Small shrine of the spirits: a red box on a post with a tiny roof."""
    s = Set('b_naula'); b = MB(); b.tube([(0, 0, -.2), (0, 0, 1.25)], .07, TK, 8); ybox(b, -.42, .42, -.34, .34, 1.22, 1.30, TK, ch=.01); ybox(b, -.34, .34, .20, .26, 1.30, 1.92, RD, ch=0); [ybox(b, sg * .34 - .03, sg * .34 + .03, -.26, .26, 1.30, 1.92, RD, ch=0) for sg in (-1, 1)]; sign(b, PANEL, (0, .19, 1.60), .56, .56, I4, GC); [quad(b, q, RR, cell=2) for q in ([(-.52, -.46, 1.86), (.52, -.46, 1.86), (.40, 0, 2.30), (-.40, 0, 2.30)], [(.52, .46, 1.86), (-.52, .46, 1.86), (-.40, 0, 2.30), (.40, 0, 2.30)], [(.40, 0, 2.27), (.52, -.46, 1.83), (-.52, -.46, 1.83), (-.40, 0, 2.27)][::1], [(-.40, 0, 2.27), (-.52, .46, 1.83), (.52, .46, 1.83), (.40, 0, 2.27)][::1])]; fringe(b, I4, -.5, .5, 1.88, .16, GC, -.47, True, w=.22); flame(b, T(0, 0, 2.28), .34, .42, GC, .04, 2); s.put(b, 'a', 'panel', 'wood', [box(0, 0, .55, .08, .08, .7), box(0, 0, 1.75, .42, .36, .45)], hp=40); return s
ALL = [pagoda, b_stupa_g, b_stupa_w, b_stupa_s, b_stupa_v, b_piha, b_muuri, b_muuri_k, b_muuri_m, b_muuri_o, b_kulma, tazaung, b_porras, b_porras_r, b_tasanne, b_portti, b_portti_s, b_avoporras, b_avotasanne, lion, b_kello, b_tanko, b_varjo, b_ruukut, b_lamput, b_naula]
if __name__ == '__main__': main('burma', ALL)
