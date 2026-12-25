"""Tanks: T-26 model 1933 and the Finnish Vickers 6-ton. Run: blender -b --factory-startup -P tools/blender/tanks.py -- name [fast]
Origin = centre of the physics body; the ground lies at z = -0.75. Forward is +y."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
import gunkit; from gunkit import *
gunkit.OUT = os.path.join(ROOT, 'public', 'assets', 'tanks'); os.makedirs(gunkit.OUT, exist_ok=True)
G = -.75; S = 8.0; RX = Matrix.Rotation(math.pi / 2, 4, 'Y')
def aim(p, nrm): return Matrix.Translation(p) @ V(nrm).to_track_quat('Z', 'Y').to_matrix().to_4x4()
def rivet(b, p, nrm, r=.0095, mat='tsu'): b.lathe([(r, -.002), (r * .92, r * .35), (r * .5, r * .72), (1e-5, r * .82)], mat, 7, aim(p, nrm))
def rivets(b, a, c, nrm, step=.085, r=.0095, mat='tsu'):
    a, c = V(a), V(c); k = max(1, round((c - a).length / step)); [rivet(b, a.lerp(c, i / k), nrm, r, mat) for i in range(k + 1)]
def bolt(b, p, nrm, r=.012, mat='tsu'): b.lathe([(r, 0), (r, r * .8), (1e-5, r * .8)], mat, 6, aim(p, nrm), False)
def plate(b, pts, t, mat, ch=.004):
    """Flat plate from its corner points (in order), t thick towards the back."""
    P = [V(p) for p in pts]; nrm = (P[1] - P[0]).cross(P[2] - P[1]).normalized(); c = sum(P, V()) / len(P); ins = [p + (c - p).normalized() * ch * 1.4 for p in P]; b.loft([[(p - nrm * t)[:] for p in P], [(p - nrm * ch)[:] for p in P], [p[:] for p in ins]], mat, False); return nrm
def hinge(b, p, along, mat, L=.11, r=.013): a = V(along).normalized() * L / 2; p = V(p); b.tube([(p - a)[:], (p + a)[:]], r, mat, 8)
def handle(b, p, along, out, mat, L=.12, h=.035, r=.0065): a, o = V(along).normalized() * L / 2, V(out).normalized() * h; p = V(p); b.tube([(p - a)[:], (p - a * .92 + o)[:], (p + a * .92 + o)[:], (p + a)[:]], r, mat, 7)
def lamp(b, x, y, z, mat, r=.062): b.lathe([(1e-5, -.07), (r * .55, -.055), (r * .95, -.02), (r, .012), (r * .93, .018), (r * .90, .012)], mat, 18, T(x, y, z), True, 'Y'); b.lathe([(r * .9, .011), (r * .5, .02), (1e-5, .024)], 'white', 18, T(x, y, z), True, 'Y'); b.tube([(x, y - .02, z - r * .9), (x, y - .02, z - .11)], .009, mat, 7)
def shovel(b, x, y, z): b.tube([(x, y - .42, z), (x, y + .12, z)], .014, 'wood_raw', 8); b.loft([[(x + sx * w, yy, z + zz) for sx, zz in ((-1, .008), (0, .0), (1, .008), (1, .011), (0, .004), (-1, .011))] for yy, w in ((y + .10, .05), (y + .16, .085), (y + .30, .085), (y + .36, .045))], 'iron', False); [b.box((x, y + q, z), (.05, .02, .034), 'iron', ch=.002) for q in (-.3, .02)]
def pick(b, x, y, z): b.tube([(x, y - .4, z), (x, y + .36, z)], .015, 'wood_raw', 8); b.tube(curve([(x - .2, y + .30, z), (x, y + .36, z + .006), (x + .2, y + .30, z)], 5), [.007, .012, .015, .016, .017, .018, .017, .016, .015, .012, .007][:len(curve([(0, 0, 0), (1, 0, 0), (2, 0, 0)], 5))], 'iron', 7); [b.box((x, y + q, z), (.05, .02, .036), 'iron', ch=.002) for q in (-.28, .1)]
def cable(b, pts, r=.011): b.tube(curve(pts, 6), r, 'iron', 8)
def louvres(b, x0, x1, y0, y1, z, n, mat, zf=None):
    """Slatted air intake lying on the engine deck."""
    zf = zf or (lambda y: z); w = x1 - x0; cx = (x0 + x1) / 2
    for sx in (x0, x1): b.loft([[(sx + dx, y, zf(y) + dz) for dx, dz in ((-.014, -.01), (.014, -.01), (.014, .042), (-.014, .042))] for y in (y0, y1)], mat, False)
    for y in (y0, y1): b.box((cx, y, zf(y) + .017), (w + .028, .024, .052), mat, ch=.003)
    b.box((cx, (y0 + y1) / 2, zf((y0 + y1) / 2) - .004), (w, y1 - y0, .006), 'black', (math.degrees(math.atan2(zf(y1) - zf(y0), y1 - y0)), 0, 0))
    for i in range(n): y = y0 + (y1 - y0) * (i + .5) / n; b.box((cx, y, zf(y) + .02), (w, (y1 - y0) / n * .92, .005), mat, (32, 0, 0))
def chassis(g, m, fi):
    """Lower hull, track guards and everything bolted to them."""
    b = MB(); W = .655
    b.prism([(-2.06, .10), (-2.10, -.10), (-2.02, -.32), (-1.84, -.43), (1.62, -.43), (1.98, -.26), (2.14, -.06), (2.16, .06), (2.08, .17), (1.06, .40), (-.30, .46), (-1.62, .40), (-2.02, .22)], W * 2, m, ch=.006)
    for sx in (-1, 1): # rivet rows on the tub, final drives, brackets
        rivets(b, (sx * W, -1.80, -.39), (sx * W, 1.62, -.39), (sx, 0, 0), .11, .011, m); rivets(b, (sx * W, -1.98, .11), (sx * W, 2.02, .11), (sx, 0, 0), .11, .011, m); b.lathe([(.235, .0), (.235, .05), (.20, .075), (.17, .19), (.13, .21), (1e-5, .21)], m, 28, T(sx * W, 1.90, -.13) @ (RX if sx > 0 else RX.inverted())); [bolt(b, (sx * (W + .05), 1.90 + math.cos(a) * .215, -.13 + math.sin(a) * .215), (sx, 0, 0), .013, m) for a in np.linspace(0, 6.283, 13)[:-1]]
        b.lathe([(.10, .0), (.10, .12), (.075, .16), (1e-5, .16)], m, 20, T(sx * W, -1.90, -.24) @ (RX if sx > 0 else RX.inverted())); b.box((sx * (W + .05), -1.80, -.24), (.05, .20, .07), m, ch=.006)
        for y in (.74, -.74): b.box((sx * (W + .035), y, -.30), (.07, .30, .20), m, ch=.012); [bolt(b, (sx * (W + .07), y + dy, -.30 + dz), (sx, 0, 0), .014, m) for dy in (-.11, .11) for dz in (-.07, .07)]; b.lathe([(.075, 0), (.075, .20), (.055, .22), (1e-5, .22)], m, 20, T(sx * (W + .02), y, -.36) @ (RX if sx > 0 else RX.inverted()))
        for y in (1.25, .42, -.42, -1.25): b.box((sx * (W + .055), y, .0), (.12, .055, .05), m, ch=.008); b.box((sx * (W + .012), y, .0), (.02, .12, .12), m, ch=.004)
        # track guard with bent ends
        fz = .172; prof = [(2.34, .02), (2.30, .11), (2.20, fz - .008), (2.10, fz), (-1.96, fz), (-2.12, fz - .02), (-2.26, .07), (-2.30, .0)]; t = .007; up = [(y, z) for y, z in prof]; dn = [(y - (.006 if i < 3 else -.006 if i > 4 else 0), z - t) for i, (y, z) in enumerate(prof)]
        b.prism(up + dn[::-1], .575, m, T(sx * .943, 0, 0)); b.box((sx * 1.228, .07, fz - .012), (.006, 4.02, .034), m); rivets(b, (sx * .69, 2.0, fz), (sx * .69, -1.9, fz), (0, 0, 1), .17, .008, m)
        for y in (1.75, .95, .1, -.75, -1.55): b.prism([(0, 0), (.0, -.20), (.012, -.20), (.44, -.012), (.44, 0)], .008, m, T(sx * .67, y, fz - .006) @ Matrix.Rotation(-math.pi / 2 * sx, 4, 'Z')) # triangular brace
    # nose: bolted transmission cover, towing eyes, rivets
    n1 = plate(b, [(-.42, 2.085, .176), (.42, 2.085, .176), (.42, 1.62, .278), (-.42, 1.62, .278)][::1], .016, m); k = V((0, .215, .977)); [bolt(b, V((x, y, .182 + (2.07 - y) * .219)) + k * .004, k, .013, m) for x in np.linspace(-.38, .38, 7) for y in (2.05, 1.655)]; [bolt(b, V((sx * .39, y, .182 + (2.07 - y) * .219)) + k * .004, k, .013, m) for sx in (-1, 1) for y in (1.75, 1.85, 1.95)]
    handle(b, (0, 1.85, .24), (1, 0, 0), k, m, .2, .04)
    for sx in (-1, 1): b.prism([(0, -.05), (.10, -.045), (.13, 0), (.10, .045), (0, .05)], .03, m, T(sx * .42, 2.11, -.10), ch=.004); b.lathe([(.024, -.02), (.040, -.018), (.040, .018), (.024, .02)], m, 14, T(sx * .42, 2.215, -.10) @ RX); b.tube(curve([(sx * .42, -2.08, -.16), (sx * .42, -2.17, -.17), (sx * .42, -2.18, -.10), (sx * .42, -2.13, -.08)], 4), .016, m, 8); rivets(b, (sx * .60, 2.155, .05), (sx * .60, 1.99, -.225), (0, .8, -.6), .10, .010, m)
    rivets(b, (-.52, 2.15, -.04), (.52, 2.15, -.04), (0, 1, -.15), .13, .010, m); rivets(b, (-.60, -2.075, -.02), (.60, -2.075, -.02), (0, -1, 0), .12, .010, m); rivets(b, (-.60, -2.045, .19), (.60, -2.045, .19), (0, -1, .2), .12, .010, m)
    b.box((0, -2.10, -.03), (.30, .02, .20), m, (-10, 0, 0), ch=.004); [bolt(b, (sx * .13, -2.112, -.03 + sz * .08), (0, -1, 0), .011, m) for sx in (-1, 1) for sz in (-1, 1)]; b.lathe([(.045, 0), (.045, .02), (1e-5, .024)], m, 16, aim((0, -2.11, -.03), (0, -1, 0)))
    return b
def deck(b, m, fi):
    """Engine deck behind the turret."""
    zf = lambda y: .462 + (y + .30) * (.06 / 1.32) if y > -1.62 else .40 + (y + 1.62) * (.18 / .40)
    if not fi:
        louvres(b, -.52, .52, -.98, -.42, .46, 9, m, zf); b.loft([[(sx * w, y, z) for sx, z in ((-1, zf(y) - .01), (1, zf(y) - .01), (1, zf(y) + h), (-1, zf(y) + h))] for y, w, h in ((-1.05, .46, .0), (-1.10, .50, .10), (-1.60, .50, .13), (-1.68, .46, .05))], m, False); [b.box((0, -1.69, .40 + i * .025), (.86, .012, .010), m, (25, 0, 0)) for i in range(4)]; rivets(b, (-.50, -1.12, zf(-1.12) + .07), (-.50, -1.58, zf(-1.58) + .09), (-1, 0, 0), .11, .008, m); rivets(b, (.50, -1.12, zf(-1.12) + .07), (.50, -1.58, zf(-1.58) + .09), (1, 0, 0), .11, .008, m); handle(b, (-.2, -1.35, .52), (1, 0, 0), (0, 0, 1), m); handle(b, (.2, -1.35, .52), (1, 0, 0), (0, 0, 1), m)
        # silencer across the tail
        b.lathe([(1e-5, -.52), (.085, -.515), (.098, -.49), (.098, .49), (.085, .515), (1e-5, .52)], 'iron', 22, T(0, -1.99, .345) @ RX); [b.lathe([(.099, -.014), (.106, -.013), (.106, .013), (.099, .014)], m, 22, T(x, -1.99, .345) @ RX) for x in (-.33, .33)]; b.tube(curve([(.40, -1.68, .44), (.46, -1.80, .46), (.47, -1.93, .42)], 5), .03, 'iron', 12); b.tube(curve([(-.42, -2.05, .37), (-.42, -2.14, .39), (-.42, -2.20, .36)], 4), .026, 'iron', 12)
        # rolled tarpaulin with straps
        b.tube([(-.60, -.355, .545), (-.3, -.36, .552), (0, -.35, .546), (.3, -.36, .553), (.60, -.355, .545)], [.070, .078, .076, .079, .068], 'canvas', 16); [b.lathe([(.078, -.013), (.084, -.012), (.084, .012), (.078, .013)], 'leather_dk', 18, T(x, -.356, .549) @ RX) for x in (-.36, .34)]
    else:
        for sx in (-1, 1): louvres(b, .06 if sx > 0 else -.56, .56 if sx > 0 else -.06, -1.55, -.78, .44, 12, m, zf)
        plate(b, [(-.58, -.74, zf(-.74) + .016), (.58, -.74, zf(-.74) + .016), (.58, -.40, zf(-.40) + .016), (-.58, -.40, zf(-.40) + .016)][::1], .014, m); [hinge(b, (x, -.755, zf(-.755) + .02), (1, 0, 0), m) for x in (-.36, .36)]; [handle(b, (x, -.50, zf(-.5) + .016), (1, 0, 0), (0, 0, 1), m) for x in (-.3, .3)]; [bolt(b, (sx * x, y, zf(y) + .014), (0, 0, 1), .010, m) for sx in (-1, 1) for x in (.54,) for y in (-.70, -.57, -.44)]
        # silencer along the left side with its pipe
        b.lathe([(1e-5, -.40), (.075, -.395), (.09, -.37), (.09, .37), (.075, .395), (1e-5, .40)], 'iron', 22, T(-.80, -1.38, .285), True, 'Y'); [b.lathe([(.091, -.014), (.098, -.013), (.098, .013), (.091, .014)], m, 22, T(-.80, y, .285), True, 'Y') for y in (-1.62, -1.14)]; b.tube(curve([(-.62, -.93, .36), (-.74, -.92, .33), (-.80, -.99, .29)], 5), .028, 'iron', 12); b.tube(curve([(-.80, -1.77, .285), (-.80, -1.95, .285), (-.82, -2.10, .25)], 5), .027, 'iron', 12)
        b.tube([(-.46, -1.70, .47), (.46, -1.70, .47)], .055, 'canvas', 14); [b.lathe([(.056, -.012), (.061, -.011), (.061, .011), (.056, .012)], 'leather_dk', 16, T(x, -1.70, .47) @ RX) for x in (-.28, .28)]
    for i in range(3): rivets(b, (-.63, -1.62 + i * .44, zf(-1.62 + i * .44)), (-.63, -1.30 + i * .44, zf(-1.30 + i * .44)), (0, 0, 1), .11, .008, m); rivets(b, (.63, -1.62 + i * .44, zf(-1.62 + i * .44)), (.63, -1.30 + i * .44, zf(-1.30 + i * .44)), (0, 0, 1), .11, .008, m)
def upper(b, m, fi):
    """Fighting compartment: turret box, driver's cab with its hatch and sight slits."""
    W, y0, y1, zt = (.94, -.30, 1.02, .705) if not fi else (.86, -.26, 1.04, .690); s = .0 if not fi else .05
    b.loft([[(sx * (W - q), y, z) for sx, y in ((-1, y0), (1, y0), (1, y1), (-1, y1))] for q, z in ((0, .165), (s, zt - .006), (s + .012, zt))], 'tfi_num' if fi else m, False)
    for sx in (-1, 1):
        nx = (sx, 0, .05 if fi else 0); rivets(b, (sx * W, y0 + .04, .215), (sx * W, y1 - .04, .215), nx, .088, .0095, m); rivets(b, (sx * (W - s * .93), y0 + .04, zt - .045), (sx * (W - s * .93), y1 - .04, zt - .045), nx, .088, .0095, m); [rivets(b, (sx * W, y, .29), (sx * (W - s * .85), y, zt - .12), nx, .088, .0095, m) for y in (y0 + .04, y1 - .04)]
        rivets(b, (sx * (W - s - .045), y0 + .05, zt), (sx * (W - s - .045), y1 - .05, zt), (0, 0, 1), .11, .008, m)
        ym = (y0 + y1) / 2 + .06; b.loft([[(sx * (W - q + dx), ym + dy, z) for dx, dy in ((-.004, -.045), (.006, -.045), (.006, .045), (-.004, .045))] for q, z in ((s * .06, .20), (s * .98, zt - .012))], m, False); [rivets(b, (sx * (W + .006 - s * .1), ym + dy, .235), (sx * (W + .006 - s * .92), ym + dy, zt - .05), nx, .088, .0085, m) for dy in (-.028, .028)] # butt strap
        q = s * .72; b.box((sx * (W - q + .008), ym + (.30 if sx > 0 or fi else -.28), .575), (.02, .20, .07), m, (0, math.degrees(math.atan2(-s, .52)) * sx * -1, 0), ch=.004); b.box((sx * (W - q + .019), ym + (.30 if sx > 0 or fi else -.28), .578), (.004, .13, .011), 'black') # sight slit
    rivets(b, (-W + .05, y0, .24), (W - .05, y0, .24), (0, -1, 0), .1, .0095, m); rivets(b, (-W + .05, y0, zt - .05), (W - .05, y0, zt - .05), (0, -1, 0), .1, .0095, m); rivets(b, (-W + .05, y1, zt - .05), (-.05, y1, zt - .05), (0, 1, 0), .1, .0095, m); rivets(b, (-W + .05, y1, .44), (-.05, y1, .44), (0, 1, 0), .1, .0095, m)
    # driver's cab
    x0, x1, yf = (-.02, .74, 1.36) if not fi else (.0, .72, 1.42); f = .05 if not fi else .10; cz = zt - .02
    b.loft([[(x, y, z) for x, y in ((x0, y1 - .02), (x1, y1 - .02), (x1, yf - q), (x0, yf - q))] for q, z in ((0, .20), (f, cz - .005), (f + .012, cz))], m, False); nf = V((0, cz - .2, f)).normalized()
    fy = lambda z: yf - f * (z - .20) / (cz - .2); cx = (x0 + x1) / 2
    plate(b, [(cx - .23, fy(.40) + .016, .40), (cx + .23, fy(.40) + .016, .40), (cx + .23, fy(.655) + .016, .655), (cx - .23, fy(.655) + .016, .655)][::-1], .015, m); [hinge(b, (cx + q, fy(.665) + .018, .663), (1, 0, 0), m, .09) for q in (-.15, .15)]; b.box((cx, fy(.555) + .026, .555), (.17, .022, .055), m, (math.degrees(math.atan2(f, cz - .2)), 0, 0), ch=.004); b.box((cx, fy(.555) + .037, .557), (.12, .004, .010), 'black', (math.degrees(math.atan2(f, cz - .2)), 0, 0)); handle(b, (cx, fy(.44) + .018, .44), (1, 0, 0), nf, m, .10, .028)
    rivets(b, (x0 + .04, fy(.30) + .001, .30), (x1 - .04, fy(.30) + .001, .30), nf, .085, .0095, m); [rivets(b, (x, fy(.36) + .001, .36), (x, fy(cz - .05) + .001, cz - .05), nf, .085, .0095, m) for x in (x0 + .04, x1 - .04)]; rivets(b, (x1, y1 + .06, .62), (x1, yf - .09, .62), (1, 0, 0), .085, .0095, m); b.box((x1 + .004, y1 + .17, .53), (.012, .13, .05), m, ch=.003); b.box((x1 + .011, y1 + .17, .532), (.003, .09, .009), 'black')
    # turret ring collar
    b.lathe([(.60, zt - .01), (.63, zt - .01), (.63, zt + .012), (.60, zt + .016)], m, 40, T(TX, TY, 0)); return zt
TX, TY, TZ = -.20, .40, .715
def stowage(b, m, fi):
    z = .176
    if not fi:
        b.box((-.95, -.95, z + .085), (.36, .72, .17), m, ch=.01); [b.box((-.95 + .0, -.95 + q, z + .12), (.375, .03, .03), 'iron', ch=.002) for q in (-.22, .22)]; hinge(b, (-.77, -.95, z + .165), (0, 1, 0), m, .5, .008); shovel(b, 1.10, -.75, z + .03); pick(b, .92, -.80, z + .03); cable(b, [(.80, .35, z + .016), (.80, .9, z + .016), (.90, 1.42, z + .016), (1.02, 1.62, z + .016), (1.12, 1.45, z + .016), (1.13, .6, z + .016), (1.12, -.2, z + .016)])
        b.box((-.98, -1.72, z + .07), (.18, .40, .14), 'iron', ch=.01); lamp(b, -.86, 2.02, .33, m); b.lathe([(1e-5, -.06), (.03, -.055), (.034, 0), (.05, .02), (.047, .022), (1e-5, .0)], 'iron', 14, T(.86, 2.0, .27), True, 'Y'); b.box((.86, 1.97, .205), (.03, .03, .08), m)
        for i in range(3): spare(b, T(-.95, 1.36 + i * .105, z + .012))
    else:
        b.box((.96, -1.18, z + .08), (.33, .62, .16), m, ch=.01); hinge(b, (.80, -1.18, z + .155), (0, 1, 0), m, .45, .008); [b.box((.96, -1.18 + q, z + .12), (.345, .026, .03), 'iron', ch=.002) for q in (-.18, .18)]; shovel(b, -1.10, .55, z + .03); b.tube([(1.10, -.55 + i * .15, z + .06) for i in range(11)], [.052, .055, .057, .054, .058, .055, .053, .056, .052, .050, .048], 'log', 12); [b.lathe([(1e-5, 0), (.044, 0), (.044, .003), (1e-5, .003)], 'wood_raw', 12, aim((1.10, y, z + .06), (0, d, 0))) for y, d in ((-.551, -1), (.951, 1))]; [b.lathe([(.056, -.014), (.062, -.012), (.062, .012), (.056, .014)], 'iron', 16, T(1.10, y, z + .06), True, 'Y') for y in (-.3, .7)]
        cable(b, [(-.80, .30, z + .016), (-.80, .95, z + .016), (-.90, 1.45, z + .016), (-1.02, 1.60, z + .016), (-1.12, 1.42, z + .016), (-1.13, 1.0, z + .016)]); lamp(b, -.84, 2.02, .33, m, .055); lamp(b, .84, 2.02, .33, m, .055); [b.lathe([(.09, 0), (.10, .008), (.10, .15), (.03, .19), (.03, .215), (1e-5, .215)], 'pgreen2', 18, T(.95, -.70 + i * .215, z)) for i in range(2)]
        for i in range(2): spare(b, T(.94, 1.45 + i * .105, z + .012))
def spare(b, M): link(b, M)
def link(b, M=None, mat='track'):
    """One track link, inner side up, hinge line along x. Pitch .0985."""
    M = M or Matrix.Identity(4); w = .27; p = .0985
    b.box((0, 0, .0), (w, p * .80, .012), mat, ch=.003, M=M); b.box((0, .0, -.013), (w * .98, .014, .018), mat, ch=.003, M=M); [b.box((sx * w * .36, 0, .0), (w * .22, p * .96, .020), mat, ch=.004, M=M) for sx in (-1, 1)]
    for yy, xs in ((p / 2, (-.105, -.035, .035, .105)), (-p / 2, (-.07, 0, .07))): [b.tube([(x - .016, yy, 0), (x + .016, yy, 0)], .0105, mat, 7, M=M) for x in xs]
    for sx in (-1, 1): b.loft([[(sx * .021 + x, y, z) for x, y in ((-.007, -.024), (.007, -.024), (.007, .024), (-.007, .024))] if z < .02 else [(sx * .021 + x, y, z) for x, y in ((-.004, -.009), (.004, -.009), (.004, .009), (-.004, .009))] for z in (.004, .050)], mat, False, M=M)
def gear():
    """Everything that turns or springs, shared by both tanks. Each piece is built round its own axle."""
    g = Gun('gear', 2048, S); m = 'tgear'
    def wheel(name, r, w, gap, hub, at, holes=0, tire=.026):
        b = MB(); h = w / 2
        for sx in (-1, 1): a, c = sx * gap / 2, sx * h; b.lathe([(r - tire, a), (r, a + sx * .004), (r, c - sx * .006), (r - .006, c), (r - tire, c)], 'rubber', 30, RX); b.lathe([(r - tire + .001, a), (r - tire + .001, c), (r - tire - .012, c), (r - tire - .016, c - sx * .02), (hub * 1.5, c - sx * .026), (hub * 1.35, c + sx * .004), (hub, c + sx * .012), (hub * .7, c + sx * .016), (1e-5, c + sx * .016)], m, 26, RX); [bolt(b, (c + sx * .004, math.cos(q) * hub * 1.18, math.sin(q) * hub * 1.18), (sx, 0, 0), .008, m) for q in np.linspace(0, 6.283, 7)[:-1]]
        b.lathe([(r - tire - .004, -gap / 2 - .002), (r - tire - .004, gap / 2 + .002)], m, 26, RX); b.lathe([(hub * .9, -h * .8), (hub * .9, h * .8)], m, 14, RX); return b
    g.part('wheel', wheel('wheel', .15, .20, .056, .045, 0)); g.part('roller', wheel('roller', .10, .17, .056, .030, 0, tire=.016), (0, .5, 0), shift=True)
    # rear idler: two spoked rims
    b = MB(); r = .262
    for sx in (-1, 1):
        x = sx * .062; b.lathe([(r - .035, x - .026), (r - .006, x - .026), (r, x - .018), (r, x + .018), (r - .006, x + .026), (r - .035, x + .026), (r - .035, x - .026)], m, 34, RX); [b.loft([[(x + dx, math.cos(a) * q - math.sin(a) * dw, math.sin(a) * q + math.cos(a) * dw) for dx, dw in ((-.011, -wd), (.011, -wd), (.011, wd), (-.011, wd))] for q, wd in ((.05, .022), (r - .03, .016))], m, False) for a in np.linspace(0, 6.283, 9)[:-1]]
    b.lathe([(1e-5, -.115), (.045, -.115), (.052, -.10), (.062, -.09), (.062, .09), (.052, .10), (.045, .115), (1e-5, .115)], m, 22, RX); g.part('idler', b, (0, 1.2, 0), shift=True)
    # driving sprocket: two toothed rings on a dished hub
    b = MB(); r = .272; nt = 18
    for sx in (-1, 1):
        x = sx * .068; pts = []
        for i in range(nt):
            a = 2 * math.pi * i / nt
            for q, rr in ((-.31, r - .012), (-.13, r + .034), (.13, r + .034), (.31, r - .012)): t = a + q * 2 * math.pi / nt; pts.append((math.cos(t) * rr, math.sin(t) * rr))
        b.prism(pts, .017, m, T(x, 0, 0)); b.lathe([(r - .05, x - .008), (r - .05, x + sx * .02), (.13, x + sx * .036), (.10, x + sx * .03), (.075, x + sx * .055), (1e-5, x + sx * .055)], m, 30, RX); [bolt(b, (x + sx * .012, math.cos(q) * (r - .032), math.sin(q) * (r - .032)), (sx, 0, 0), .011, m) for q in np.linspace(0, 6.283, 13)[:-1]]; [bolt(b, (x + sx * .036, math.cos(q) * .115, math.sin(q) * .115), (sx, 0, 0), .011, m) for q in np.linspace(0, 6.283, 9)[:-1]]
    b.lathe([(.16, -.075), (.16, .075)], m, 26, RX); g.part('sprocket', b, (0, 2.0, 0), shift=True)
    # bogie: two wheel pairs on a balance beam with quarter springs above. Middle of it = pivot on the hull, wheels .21 below
    b = MB()
    for sy in (-1, 1):
        b.loft([[(x, sy * y, z) for x, z in ((-w, zc - h), (w, zc - h), (w, zc + h), (-w, zc + h))] for y, zc, h, w in ((.0, .0, .060, .034), (.16, -.055, .050, .030), (.30, -.13, .036, .026), (.37, -.165, .040, .030))], m, False); b.tube([(-.05, sy * .37, -.165), (.05, sy * .37, -.165)], .036, m, 14)
        b.loft([[(x, sy * (.37 + q), -.165 - abs(q) * .24 + dz) for x, dz in ((-.022, -.022), (.022, -.022), (.022, .022), (-.022, .022))] for q in (-.20, -.1, 0, .1, .20)], m, False); [b.tube([(-.115, sy * (.37 + q), -.21), (.115, sy * (.37 + q), -.21)], .024, m, 12) for q in (-.185, .185)]
        for i in range(6): L = .40 - i * .052; b.loft([[(x, sy * y, .085 + i * .013 - (y / .40) ** 2 * .10 + dz) for x, dz in ((-.030, 0), (.030, 0), (.030, .0105), (-.030, .0105))] for y in np.linspace(.0, L, 5)], 'iron', False)
        b.box((0, sy * .385, -.05), (.050, .045, .13), m, ch=.006)
    b.box((0, 0, .115), (.085, .15, .12), m, ch=.010); [bolt(b, (sx * .043, y, .13), (sx, 0, 0), .013, m) for sx in (-1, 1) for y in (-.045, .045)]; b.lathe([(.055, -.075), (.062, -.07), (.062, .07), (.055, .075), (1e-5, .075)], m, 18, RX); g.part('bogie', b, (0, 3.2, 0), shift=True)
    b = MB(); link(b); g.part('link', b, (0, 4.2, 0), shift=True); g.views = [((3.2, 1.6, .8), (0, 1.9, 0), 40, (1500, 700)), ((.5, 4.75, .35), (0, 4.2, 0), 70, (900, 600)), ((1.6, 3.0, .35), (0, 3.2, -.1), 50, (1100, 620))]; g.finish(tp=0)
def hull(name, fi):
    m = 'tfi' if fi else 'tsu'; g = Gun(name, 2048, S); b = chassis(g, m, fi); upper(b, m, fi); deck(b, m, fi); stowage(b, m, fi); g.part('hull', b)
    sg = MB(); # painted number on the front or side: thin panel
    g.mark('exhaust', (-.42, -2.20, .36) if not fi else (-.82, -2.12, .25)); g.mark('engine', (0, -1.2, .5)); g.mark('turret', (TX, TY, TZ)); g.mark('driver', (.36, 1.2, .55)); g.views = [((4.6, 5.0, 1.9), (0, .1, -.05), 50, (1500, 900)), ((-3.8, -4.8, 2.6), (0, -.1, 0), 50, (1500, 900)), ((1.9, 3.3, 1.2), (.3, 1.2, .35), 45, (1300, 800))]; g.finish(tp=0)
def outline(r, back, w, seg=40, rr=.16):
    """Round turret drawn from above, with a rounded box behind it."""
    a0 = math.asin(w / r); p = [(math.sin(a) * r, math.cos(a) * r) for a in np.linspace(-(math.pi - a0), math.pi - a0, seg)]; c = [(w - rr + math.cos(t) * rr, -back + rr - math.sin(t) * rr) for t in np.linspace(0, math.pi / 2, 7)]; return p + c + [(-x, y) for x, y in c[::-1]]
def top_t26():
    m, ms = 'tsu', 'tsu_star'; g = Gun('t26_top', 2048, S); o = (TX, TY, TZ); M = T(*o); R = .575; H = .50
    b = MB(); b.loft([[(math.sin(a) * r, math.cos(a) * r, z) for a in np.linspace(0, 6.2832, 49)[:-1]] for r, z in ((R + .03, .0), (R + .03, .025), (R, .032), (R, H - .02))], ms, True, M=M)
    ol = outline(R - .012, 1.02, .36); b.loft([[(x * k, y if y > -.45 else y + (dy if y < -.5 else 0), z) for x, y in ol] for k, dy, z in ((.985, .05, .135), (1.0, .0, .165), (1.0, .0, H - .02))], 'tsu_num', True, M=M); roof = outline(R + .010, 1.03, .37); b.loft([[(x, y, z) for x, y in q] for q, z in ((roof, H - .024), (roof, H - .004), ([(x * .975, y * .985) for x, y in roof], H + .004))], m, False, M=M)
    pt = lambda a, r=R: (math.sin(rad(a)) * r, math.cos(rad(a)) * r); P = lambda x, y, z: tuple(M @ V((x, y, z)))
    for a in list(range(38, 137, 7)) + list(range(-136, -37, 7)): x, y = pt(a); [rivet(b, P(x, y, z), (x, y, 0), .0095, m) for z in (.055, H - .055)]
    rivets(b, P(-.18, -1.02, .20), P(.18, -1.02, .20), (0, -1, 0), .08, .0095, m); rivets(b, P(-.18, -1.02, H - .06), P(.18, -1.02, H - .06), (0, -1, 0), .08, .0095, m); [rivets(b, P(sx * .36, -.55, z), P(sx * .36, -.86, z), (sx, 0, 0), .08, .0095, m) for sx in (-1, 1) for z in (.20, H - .06)]
    # rear door of the bustle, vision slits, pistol ports, lifting eyes
    b.box(P(0, -1.026, .32), (.40, .014, .20), m, ch=.005); [hinge(b, P(sx * .15, -1.036, .425), (1, 0, 0), m, .08) for sx in (-1, 1)]; b.lathe([(.032, 0), (.032, .012), (.018, .022), (1e-5, .022)], m, 14, aim(P(0, -1.033, .30), (0, -1, 0)))
    for a in (62, -62): x, y = pt(a); Q = M @ T(x, y, .33) @ Matrix.Rotation(-rad(a), 4, 'Z'); b.box((0, .010, 0), (.20, .022, .075), m, ch=.005, M=Q); b.box((0, .0225, .004), (.13, .004, .011), 'black', M=Q); x, y = pt(a + (70 if a > 0 else -70)); Q = M @ T(x, y, .28) @ Matrix.Rotation(-rad(a + (70 if a > 0 else -70)), 4, 'Z'); b.lathe([(.040, 0), (.040, .010), (.022, .016), (.020, .034), (1e-5, .036)], m, 16, Q @ T(0, .0, 0, -90))
    for a in (50, -50, 140, -140): x, y = pt(a, R - .09); b.tube(curve([P(x - .03, y, H - .005), P(x - .025, y, H + .035), P(x + .025, y, H + .035), P(x + .03, y, H - .005)], 4), .007, m, 7)
    # roof: ventilator, periscope heads
    b.lathe([(.085, H), (.085, H + .035), (.072, H + .05), (1e-5, H + .056)], m, 22, M @ T(-.02, .36, 0)); [bolt(b, P(-.02 + math.cos(q) * .07, .36 + math.sin(q) * .07, H + .046), (0, 0, 1), .007, m) for q in np.linspace(0, 6.283, 7)[:-1]]
    for x, y in ((-.27, .33), (.25, .33)): b.lathe([(.062, H), (.062, H + .03), (.046, H + .036), (.046, H + .13), (.040, H + .14), (1e-5, H + .145)], m, 18, M @ T(x, y, 0)); b.box(P(x, y + .044, H + .095), (.045, .008, .032), 'black')
    b.box(P(.01, .46, .265), (.76, .19, .41), m, ch=.012); [b.box(P(.01, .562, .265 + q), (.74, .022, .035), m, ch=.004) for q in (-.180, .180)]; [b.box(P(.01 + q, .562, .265), (.035, .022, .39), m, ch=.004) for q in (-.352, .352)]; [bolt(b, P(.01 + x, .573, .265 + z), (0, 1, 0), .009, m) for x in (-.352, .352) for z in (-.12, 0, .12)]; [bolt(b, P(.01 + x, .573, .265 + z), (0, 1, 0), .009, m) for x in (-.30, -.15, 0, .15, .30) for z in (-.18, .18)]
    # hatch rims
    [b.loft([[(sx * .17 + ex * (.150 + q), -.13 + ey * (.225 + q), z) for ex, ey in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, z in ((.012, H - .002), (.012, H + .012), (0, H + .013))], m, False, M=M) for sx in (-1, 1)]; [b.box(P(sx * .17, -.13, H + .0065), (.296, .446, .004), 'black') for sx in (-1, 1)]; g.part('turret', b, o)
    for sx, nm in ((-1, 'hatch_l'), (1, 'hatch_r')): b = MB(); c = P(sx * .17, -.13, H + .02); b.box(c, (.31, .46, .016), m, ch=.005); hinge(b, P(sx * .33, -.27, H + .024), (0, 1, 0), m, .10, .012); hinge(b, P(sx * .33, .01, H + .024), (0, 1, 0), m, .10, .012); handle(b, P(sx * .07, -.13, H + .027), (0, 1, 0), (0, 0, 1), m, .11, .03); b.lathe([(.036, 0), (.036, .008), (1e-5, .010)], m, 14, T(*P(sx * .19, -.24, H + .028))); g.part(nm, b, P(sx * .33, -.13, H + .022), parent='turret')
    # 45 mm gun in its curved shield, with the machine gun on the right
    pv = (0, .47, .265); Q = M @ T(*pv); b = MB(); arc = [(math.cos(a) * .165 + .02, math.sin(a) * .165) for a in np.linspace(-1.15, 1.15, 11)]; b.loft([[(x, y - d, z * k) for y, z in arc + [(-.02, .12), (-.02, -.12)]] for x, d, k in ((-.315, .02, .93), (-.300, 0, 1), (.320, 0, 1), (.335, .02, .93))], 'cast', False, M=Q); [bolt(b, tuple(Q @ V((x, .182 if abs(z) < .05 else .165, z))), (0, 1, 0), .010, 'cast') for x in (-.28, .295) for z in (-.09, .0, .09)]
    b.lathe([(.098, .14), (.098, .215), (.088, .235), (.076, .24), (.076, .40), (.070, .412), (.0, .412)], 'cast', 24, Q, True, 'Y'); b.lathe([(.047, .0), (.050, .20), (.046, .235), (.036, .24), (.036, .33), (.030, .335), (.0, .335)], 'cast', 18, Q @ T(.205, 0, .0), True, 'Y'); b.lathe([(.034, .14), (.034, .195), (.020, .20), (1e-5, .19)], 'cast', 16, Q @ T(-.19, 0, .045), True, 'Y'); g.part('gun', b, P(*pv), parent='turret')
    b = MB(); b.lathe([(1e-5, .30), (.056, .30), (.056, .62), (.050, .635), (.047, .90), (.0405, 1.52), (.0405, 1.545), (.046, 1.548), (.046, 1.60), (.0425, 1.606), (.0225, 1.606), (.0225, 1.45), (1e-5, 1.45)], m, 24, Q, True, 'Y'); b.lathe([(1e-5, .30), (.013, .30), (.012, .47), (.018, .475), (.018, .50), (.007, .502), (1e-5, .49)], 'blued_old', 12, Q @ T(.205, 0, 0), True, 'Y'); g.part('barrel', b, P(*pv), parent='gun')
    g.mark('muzzle', P(pv[0], pv[1] + 1.61, pv[2]), parent='barrel'); g.mark('coax', P(.205, pv[1] + .51, pv[2]), parent='gun'); g.mark('hatch', P(.0, -.13, H + .1), parent='turret'); g.views = [((3.0, 3.0, 2.0), (TX, .55, .95), 46, (1400, 800)), ((-2.6, -2.4, 2.4), (TX, .15, .95), 46, (1400, 800)), ((2.8, .7, 1.2), (TX, .5, .95), 50, (1400, 700))]; g.finish(local=(), tp=0)
def top_vickers():
    m, ms = 'tfi', 'tfi_band'; g = Gun('vickers_top', 2048, S); o = (TX, TY, TZ); M = T(*o); H = .52; P = lambda x, y, z: tuple(M @ V((x, y, z))); rz = lambda z: .625 - .135 * (z / H)
    ring = lambda r, z, k=48: [(math.sin(a) * r, math.cos(a) * r, z) for a in np.linspace(0, 6.2832, k + 1)[:-1]]
    b = MB(); b.loft([ring(.650, .0), ring(.650, .024), ring(rz(.03), .030), ring(rz(H - .012), H - .012), ring(rz(H) - .010, H), ring(.30, H + .012)], ms, True, M=M); nz = lambda a: (math.sin(rad(a)), math.cos(rad(a)), .26)
    for a in list(range(30, 331, 9)): [rivet(b, P(math.sin(rad(a)) * rz(z), math.cos(rad(a)) * rz(z), z), nz(a), .0095, m) for z in (.065, H - .045)]
    for a in (180, 90, -90): [rivet(b, P(math.sin(rad(a)) * rz(z), math.cos(rad(a)) * rz(z), z), nz(a), .0095, m) for z in np.linspace(.12, H - .09, 5)]
    # radio box behind, slits and ports at the sides
    b.loft([[(x, y, z) for x, y in ((-.27, -.42), (.27, -.42), (.27, -.80 + q), (-.27, -.80 + q))] for q, z in ((.05, .13), (.0, .17), (.03, H - .06), (.05, H - .045))], m, False, M=M); rivets(b, P(-.23, -.798, .21), P(.23, -.798, .21), (0, -1, 0), .08, .0095, m); rivets(b, P(-.23, -.775, H - .10), P(.23, -.775, H - .10), (0, -1, 0), .08, .0095, m); [rivets(b, P(sx * .27, -.55, .21), P(sx * .27, -.75, .21), (sx, 0, 0), .08, .0095, m) for sx in (-1, 1)]
    for a in (70, -70): z = .40; r = rz(z); Q = M @ T(math.sin(rad(a)) * r, math.cos(rad(a)) * r, z) @ Matrix.Rotation(-rad(a), 4, 'Z') @ Matrix.Rotation(rad(14.6), 4, 'X'); b.box((0, .010, 0), (.19, .022, .07), m, ch=.005, M=Q); b.box((0, .0225, .004), (.125, .004, .011), 'black', M=Q)
    for a in (118, -118): z = .20; r = rz(z); Q = M @ T(math.sin(rad(a)) * r, math.cos(rad(a)) * r, z) @ Matrix.Rotation(-rad(a), 4, 'Z') @ Matrix.Rotation(rad(14.6), 4, 'X'); b.lathe([(.040, 0), (.040, .010), (.022, .016), (.020, .034), (1e-5, .036)], m, 16, Q @ T(0, 0, 0, -90))
    [b.tube(curve([P(sx * .40 - .03, y, H - .012), P(sx * .40 - .025, y, H + .035), P(sx * .40 + .025, y, H + .035), P(sx * .40 + .03, y, H - .012)], 4), .007, m, 7) for sx, y in ((-1, .16), (1, .16), (0, -.42))]
    b.loft([[(x, y, z) for x, y in ((-.345, .30), (.345, .30), (.345, f), (-.345, f))] for f, z in ((.575, .075), (.575, H - .05), (.545, H - .025))], m, False, M=M); [b.box(P(0, .584, .275 + q), (.69, .020, .030), m, ch=.004) for q in (-.180, .180)]; [b.box(P(q, .584, .275), (.030, .020, .38), m, ch=.004) for q in (-.33, .33)]; [bolt(b, P(x, .594, .275 + z), (0, 1, 0), .009, m) for x in (-.33, .33) for z in (-.13, -.04, .04, .13)]
    # commander's raised hatch ring and sight housings
    b.loft([ring(.265, H + .005, 32), ring(.265, H + .055, 32), ring(.245, H + .062, 32), ring(.235, H + .05, 32)], m, True, M=M @ T(-.10, -.10, 0)); b.lathe([(1e-5, H + .058), (.246, H + .058), (.246, H + .064), (1e-5, H + .064)], 'black', 28, M @ T(-.10, -.10, 0)); [bolt(b, P(-.10 + math.cos(q) * .25, -.10 + math.sin(q) * .25, H + .058), (0, 0, 1), .008, m) for q in np.linspace(0, 6.283, 13)[:-1]]
    for x, y, h in ((-.23, .29, .13), (.21, .27, .09)): b.lathe([(.056, H), (.056, H + .03), (.042, H + .036), (.042, H + h), (.036, H + h + .01), (1e-5, H + h + .013)], m, 18, M @ T(x, y, 0)); b.box(P(x, y + .040, H + h - .032), (.04, .008, .030), 'black')
    b.lathe([(.06, H), (.06, H + .03), (.048, H + .042), (1e-5, H + .046)], m, 18, M @ T(.27, -.16, 0)); g.part('turret', b, o)
    for sx, nm in ((-1, 'hatch_l'), (1, 'hatch_r')): b = MB(); a = np.linspace(-math.pi / 2, math.pi / 2, 13); half = [(sx * (math.cos(t) * .243 + .003), math.sin(t) * .243) for t in a]; half = half if sx > 0 else half[::-1]; b.loft([[(-.10 + x, -.10 + y, z) for x, y in half] for z in (H + .066, H + .076)] + [[(-.10 + x * .97, -.10 + y * .97, H + .080) for x, y in half]], m, False, M=M); hinge(b, P(-.10 + sx * .255, -.10, H + .070), (0, 1, 0), m, .14, .012); handle(b, P(-.10 + sx * .06, -.10, H + .077), (0, 1, 0), (0, 0, 1), m, .11, .03); g.part(nm, b, P(-.10 + sx * .255, -.10, H + .068), parent='turret')
    # 37 mm Bofors: flat shield with cheeks, recoil cylinder under a long thin barrel, machine gun on the left
    pv = (0, .50, .275); Q = M @ T(*pv); b = MB(); arc = [(math.cos(a) * .15 + .02, math.sin(a) * .17) for a in np.linspace(-1.1, 1.1, 9)]; b.loft([[(x, y - d, z * k) for y, z in arc + [(-.02, .12), (-.02, -.12)]] for x, d, k in ((-.30, .03, .9), (-.27, 0, 1), (.27, 0, 1), (.30, .03, .9))], 'cast', False, M=Q); [bolt(b, tuple(Q @ V((x, .160, z))), (0, 1, 0), .010, 'cast') for x in (-.245, .245) for z in (-.085, .085)]
    b.box((0, .20, .0), (.20, .10, .20), 'cast', ch=.02, M=Q); b.lathe([(.074, .22), (.074, .46), (.066, .475), (1e-5, .475)], 'cast', 24, Q @ T(0, 0, .015), True, 'Y'); b.lathe([(1e-5, .22), (.032, .22), (.032, .52), (.024, .53), (1e-5, .53)], 'cast', 16, Q @ T(0, 0, -.075), True, 'Y'); b.lathe([(.046, .0), (.048, .19), (.040, .22), (.034, .225), (.034, .33), (1e-5, .33)], 'cast', 18, Q @ T(-.195, 0, .0), True, 'Y'); b.lathe([(.030, .14), (.030, .19), (.018, .195), (1e-5, .185)], 'cast', 16, Q @ T(.18, 0, .05), True, 'Y'); g.part('gun', b, P(*pv), parent='turret')
    b = MB(); b.lathe([(1e-5, .36), (.046, .36), (.046, .74), (.040, .755), (.036, .95), (.0305, 1.62), (.0305, 1.655), (.036, 1.66), (.036, 1.70), (.033, 1.706), (.0185, 1.706), (.0185, 1.55), (1e-5, 1.55)], m, 24, Q @ T(0, 0, .015), True, 'Y'); b.lathe([(1e-5, .30), (.016, .30), (.016, .56), (.011, .565), (.007, .565), (1e-5, .55)], 'blued_old', 12, Q @ T(-.195, 0, 0), True, 'Y'); g.part('barrel', b, P(*pv), parent='gun')
    g.mark('muzzle', P(0, pv[1] + 1.71, pv[2] + .015), parent='barrel'); g.mark('coax', P(-.195, pv[1] + .57, pv[2]), parent='gun'); g.mark('hatch', P(-.10, -.10, H + .1), parent='turret'); g.views = [((3.0, 3.0, 2.0), (TX, .55, .95), 46, (1400, 800)), ((-2.6, -2.4, 2.4), (TX, .15, .95), 46, (1400, 800)), ((2.8, .7, 1.2), (TX, .5, .95), 50, (1400, 700))]; g.finish(tp=0)
if __name__ == '__main__': {'gear': gear, 't26': lambda: hull('t26', 0), 'vickers': lambda: hull('vickers', 1), 't26_top': top_t26, 'vickers_top': top_vickers}[sys.argv[sys.argv.index('--') + 1]]()
