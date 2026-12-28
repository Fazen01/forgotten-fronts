"""Finds a hold that really holds the gun and stays out of the line of sight.
The hand may shift, turn and bend every joint. What counts: no finger inside the gun, every finger pad and the palm touching it,
nothing of the hand higher in the picture than the limit when the soldier aims, a wrist that a real arm could have, fingers that bend alike."""
from hands import *
KEYS = [f'{f}{i}' for f in 'imrpt' for i in (1, 2, 3)]; PADS = [V((x, y, -.0045)) for y in (.022, .050, .078) for x in (-.026, 0, .026)]; PR = .0130
SAMPLES = [(n, t) for n in KEYS for t in (.15, .5, .85, 1.0)]
#         index ... little: bend 1, 2, 3, spread                     thumb: bend, swing, bend, bend
LIM = ([(-12, 86), (0, 100), (0, 62), (-9, 9)] * 4) + [(-20, 46), (-42, 42), (0, 55), (0, 62)]
class Sight:
    """The picture while aiming: how high a ball stands in it, seen from the eye behind the rear sight."""
    def __init__(s, w, back):
        e = w.ob['m_eye'].matrix_world.translation; f = w.ob['m_front'].matrix_world.translation; s.d = (f - e).normalized(); s.x = s.d.cross(V((0, 0, 1))).normalized(); s.u = s.x.cross(s.d); s.o = e - s.d * back
    def over(s, p, r, limit):
        """Metres that a ball sticks out above the limit (degrees, negative = under the line of sight)."""
        v = p - s.o; k = v.dot(s.d); return v.dot(s.u) + r - k * math.tan(rad(limit)) if k > .05 else 0
    def height(s, p, r): v = p - s.o; return math.degrees(math.atan2(v.dot(s.u) + r, max(.05, v.dot(s.d))))
    def cam(s): return Matrix(((s.x.x, s.d.x, s.u.x, s.o.x), (s.x.y, s.d.y, s.u.y, s.o.y), (s.x.z, s.d.z, s.u.z, s.o.z), (0, 0, 0, 1)))
def forearm(side, H, cam):
    """The way the forearm points, as the game places the arm (Arms.ts, ViewModel.ts)."""
    sg = 1 if side == 'R' else -1; S = cam @ (V((.19, -.10, -.30)) if side == 'R' else V((-.15, .04, -.42))); W = H @ V((0, -.02, 0)); L1, L2 = .285, .255; d = W - S
    if d.length > (L1 + L2) * .985: S = W - d.normalized() * (L1 + L2) * .985; d = W - S
    D = d.length; u = d / D; pole = cam.to_3x3() @ V((sg * .75, -.25, -1)); pole = (pole - u * pole.dot(u)).normalized(); x = (L1 * L1 - L2 * L2 + D * D) / (2 * D); E = S + u * x + pole * math.sqrt(max(0, L1 * L1 - x * x)); f = (W - E).normalized(); y = (H.to_3x3() @ V((0, 1, 0))).normalized(); 
    if side == 'L':  # the elbow swings out until the arm follows the hand, as in Arms.ts
        R3 = cam.to_3x3(); e = R3.transposed() @ -f; k = R3.transposed() @ -y; t = min(1, max(0, (math.hypot(k.x, k.y) - .25) / .45)); t = t * t * (3 - 2 * t); d = math.atan2(k.x, -k.y) - math.atan2(e.x, -e.y); d = math.atan2(math.sin(d), math.cos(d)) * t; f = R3 @ -(Matrix.Rotation(min(.25, max(-.75, d * .85)), 3, 'Z') @ e)
    return f
def find(bvh, side, H0, pose, sight, limit=-3.5, trig=None, stay=(6, 14, 6), touch='imrpt', bend=42, rounds=46, near=None, wrap=125, together=.35, wrist=1.0):
    """Improve a hand (matrix, 20 angles). stay = millimetres it may wander without a price; near = keep the angles close to where they were, wrap = how far a finger bends in all (degrees) when it closes round something, together = how much gaps between neighbouring fingers count, wrist = how much a bent left wrist counts."""
    M0 = H0.copy(); mid = V((0, PALM, -THICK)); mir = MIR if side == 'L' else I4(); C0 = M0 @ mir @ mid; cam = sight.cam(); start = list(pose)
    def build(q):
        R_ = Matrix.Rotation(q[3], 4, 'X') @ Matrix.Rotation(q[4], 4, 'Y') @ Matrix.Rotation(q[5], 4, 'Z'); return Matrix.Translation(C0 + V(q[:3]) * .001) @ R_ @ Matrix.Translation(-C0) @ M0
    def dist(p, r):
        a = bvh.find_nearest(p, .09)
        if a[0] is None: return .09
        return -a[3] if (p - a[0]).dot(a[1]) < 0 else a[3]
    def cost(q, tell=False):
        H = build(q); S = H @ mir; P = q[6:]; M = pose_mats(P); c = 0; pen = gap = up = 0; top = -90
        for n, t in SAMPLES:
            _, a, b, r = REST[n]; p = S @ M[n] @ (a + (b - a) * t); d = dist(p, r); e = (r * .93 - d) * 1000
            if e > 0: c += e * e * 1.6; pen = max(pen, e)
            o = sight.over(p, r * 1.06, limit) * 1000
            if o > 0: c += o * o * 1.5
            up = max(up, o); top = max(top, sight.height(p, r))
            if t == .5 and n[1] == '3' and n[0] in touch and not (trig and n[0] == 'i'): g = max(0, (d - r) * 1000); c += min(g * g, 40 * g) * 1.6; gap = max(gap, g)
            elif t == .5 and n[1] != '3' and n[0] in touch and not (trig and n[0] == 'i'): g = max(0, (d - r) * 1000 - 5); c += min(g * g, 30 * g) * .12
        near_ = 99
        for k in PADS:
            p = S @ k; d = dist(p, PR); e = (PR * .95 - d) * 1000
            if e > 0: c += e * e * 1.6; pen = max(pen, e)
            near_ = min(near_, (d - PR) * 1000); up = max(up, sight.over(p, PR, limit) * 1000); o = sight.over(p + H.to_3x3() @ V((0, 0, .012)), PR, limit) * 1000; c += o * o * 1.5 if o > 0 else 0
        g = max(0, near_); c += 3 * g * g
        if trig: t_ = pad(M, S, 'i'); e = (t_ - V(trig)).length * 1000; c += e * e * 3; th = S @ M['t3'] @ REST['t3'][2]; e = max(0, th.x * 1000 + 6) if th.z < .03 else 60; c += .10 * e * e  # the thumb belongs on the other side
        for k in range(4):
            a, b, c3, sp = P[k * 4:k * 4 + 4]; c += .010 * (c3 - .5 * b) ** 2 + .05 * sp * sp + (0 if trig and k == 0 else .022 * max(0, wrap - a - b - c3) ** 2)
            if k and not (trig and k == 1): a0, b0 = P[k * 4 - 4:k * 4 - 2]; c += .022 * ((a - a0) ** 2 + .5 * (b - b0) ** 2)
        # neighbours side by side, not through each other; the thumb not through the first two fingers
        for f, g_ in (('i', 'm'), ('m', 'r'), ('r', 'p')):
            for j in '23': A = M[f + j] @ REST[f + j][2]; B = M[g_ + j] @ REST[g_ + j][2]; l = (A - B).length; e = ((REST[f + j][3] + REST[g_ + j][3]) * .86 - l) * 1000; c += e * e * .8 if e > 0 else 0; e = (l - (REST[f + j][3] + REST[g_ + j][3]) * 1.12) * 1000; c += min(e * e, 24 * e) * together if e > 0 and not (trig and f == 'i') else 0
        for a in ('t2', 't3'):
            A = M[a] @ REST[a][2]
            for f in 'im':
                for j in '123':
                    _, a_, b_, r = REST[f + j]; a1, b1 = M[f + j] @ a_, M[f + j] @ b_; ab = b1 - a1; t = min(1, max(0, (A - a1).dot(ab) / ab.length_squared)); e = ((r + REST[a][3]) * .9 - (A - a1 - ab * t).length) * 1000; c += e * e if e > 0 else 0
        c += .012 * P[17] ** 2 + .004 * P[16] ** 2; y = (H.to_3x3() @ V((0, 1, 0))).normalized(); fa = forearm(side, H, cam); ang = math.degrees(y.angle(fa)); X_ = (H.to_3x3() @ V((1, 0, 0))).normalized(); Z_ = (H.to_3x3() @ V((0, 0, 1))).normalized(); dev = math.degrees(math.asin(max(-1, min(1, fa.dot(X_))))); ext = math.degrees(math.atan2(fa.dot(Z_), fa.dot(y)))
        c += .45 * max(0, ang - bend) ** 2 if side == 'R' else wrist * (.5 * max(0, abs(dev) - 16) ** 2 + .3 * max(0, abs(ext) - 52) ** 2)
        for k in range(3): e = max(0, abs(q[k]) - stay[k]); c += .3 * e * e
        if near is not None: c += near * sum((a - b) ** 2 for a, b in zip(P, start))
        return (c, dict(inside=round(pen, 1), gap=round(gap, 1), palm=round(max(0, near_), 1), over=round(up, 1), top=round(top, 1), wrist=(round(ang), round(dev), round(ext)))) if tell else c
    q = [0, 0, 0, 0, 0, 0] + [min(hi, max(lo, a)) for a, (lo, hi) in zip(start, LIM)]; st = [6, 8, 6, .22, .22, .22] + [16, 18, 12, 4] * 4 + [12, 14, 14, 14]; best = cost(q)
    for r in range(rounds):
        was = best
        for i in range(26):
            for sg in (1, -1):
                k = 0
                while k < 5:
                    n = list(q); n[i] += sg * st[i]
                    if i > 5: lo, hi = LIM[i - 6]; n[i] = min(hi, max(lo, n[i]))
                    if n[i] == q[i]: break
                    c = cost(n)
                    if c < best - 1e-6: best, q = c, n; k += 1
                    else: break
        if was - best < .02 * was: st = [x * .62 for x in st]
        if st[0] < .15: break
    c, d = cost(q, True); return round(c, 1), build(q), [round(x, 1) for x in q[6:]], d
def pad(M, S, f): n = f + '3'; _, a, b, r = REST[n]; return S @ M[n] @ (a + (b - a) * .62 + V((0, 0, -1)) * r * .95)
def cradle(w, bvh, y, sight, limit=-3.5, seeds=[(r, a, d) for r in (5, 22, 38, 54) for a in (32, 46, 60, 72) for d in (-.015, .012)], verbose=True, **k):
    """The hand that carries the front of the gun from below: the seeds are how far it reaches round from the left and how far the fingers point ahead (degrees)."""
    out = []
    for roll, ahead, dy in seeds:
        a, b = rad(roll), rad(ahead); n = V((math.sin(a), 0, math.cos(a))); f = V((math.cos(a), 0, -math.sin(a))) * math.cos(b) + V((0, math.sin(b), 0)); q = bvh.ray_cast(V((0, y + dy, w.bore)) - n * .12, n, .2)
        c = q[0] if q[0] is not None else V((0, y + dy, -.045)); H = frame('L', c, f, n); p = solve(bvh, H, 'L', spread=(3, 1, -1, -3)); out.append((*find(bvh, 'L', H, p, sight, limit, **k), (roll, ahead, dy)))
    out.sort(key=lambda t: t[0])
    if verbose: print('  hold', w.name, [(o[0], o[4]) for o in out[:3]], out[0][3])
    return out[0][1], out[0][2]
def grip(w, bvh, side, H0, pose, sight, limit, round_=None, **k):
    """A hand that closes round a grip: starts from several places round it (the palm at its side, or more behind it), fingers first open, then half closed."""
    out = []; mid = H0 @ (MIR if side == 'L' else I4()) @ V((0, PALM, -THICK)); at = lambda p, R_: Matrix.Translation(p) @ R_ @ Matrix.Translation(-p)
    tries = [I4(), at(mid, rot(V((0, 0, 1)), 14)), at(mid, rot(V((0, 0, 1)), -14)), at(mid, rot(V((0, 1, 0)), 16)), at(mid, rot(V((0, 1, 0)), -16)), at(mid, rot(V((1, 0, 0)), 14)), at(mid, rot(V((1, 0, 0)), -14))]
    if round_ is not None:
        for a in (18, 34, 50): tries += [at(V(round_), rot(V((0, 0, 1)), -a)), Matrix.Translation((0, -.008, 0)) @ at(V(round_), rot(V((0, 0, 1)), -a))]
    for T_ in tries:
        for half in (None, (52, 70, 34)):
            p = list(pose)
            if half:
                for f in range(1 if k.get('trig') else 0, 4): p[f * 4:f * 4 + 3] = half
            if k.get('trig'): p[16:20] = [20, 0, 20, 20] if half else p[16:20]
            out.append(find(bvh, side, T_ @ H0, p, sight, limit, **k))
    out.sort(key=lambda t: t[0]); print('  hold', w.name, side, [float(o[0]) for o in out[:4]], out[0][3]); return out[0][1], out[0][2]
