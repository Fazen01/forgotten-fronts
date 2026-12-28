"""The steel works by the Volga, second part: flues under the ground, chimneys, the goods yard, iron lying about.
Run: FF_SUMMER=1 tools/blender/build.sh teras2.py savukanava piiput pihateras ylikulku"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from teras import *
from kit import rock, grid, stairs, lamp
from rail44 import under, baseboxes, buffers, RT
# ------------------------------------------------------------------ flues: 2.6 m wide inside, the floor 2.7 m under the ground, the cover level with it
KW, KF, KO = 1.3, -2.7, 2.62  # half the width inside, height of the floor, half the width of the cover
def vault(b, x0, x1, holes=(), M=None):
    """Brick vault from wall to wall, seen from below."""
    n = 10; P = [(-KW * math.cos(math.pi * i / n), -1.15 + .72 * math.sin(math.pi * i / n)) for i in range(n + 1)]; v = [(x, y, z) for x in (x0, x1) for y, z in P]; f = [(i, i + 1, n + 2 + i, n + 1 + i)[::-1] for i in range(n)]; b.add(v, f, [[(v[k][0] * 1.0, math.pi * (k % (n + 1)) / n * 1.05) for k in q] for q in f], 'brick', True, M)
    return P
def lid(b, x0, x1, seed, y0=-KO, y1=KO, w=1.25, M=None, z=.03):
    """Cover slabs of concrete, one beside the other."""
    q = random.Random(seed); n = max(1, round((x1 - x0) / w)); d = (x1 - x0) / n; [b.box((x0 + (i + .5) * d, (y0 + y1) / 2, z - .13 + q.uniform(-.012, .012)), (d - .03, y1 - y0, .26), 'concrete' if q.random() < .8 else 'clinker', (0, q.uniform(-.4, .4), 0), ch=.02, M=M) for i in range(n)]
def side(b, sy, x0, x1, B, M=None, top=-.24, fine=False):
    """One wall of a flue. fine = in small pieces, so that the light of a lamp shows on it."""
    y = sy * (KW + .17); L = x1 - x0; n = max(1, round(L / .7)) if fine else 1; Z = [KF - .3, KF + .45, KF + 1.1, -.95, top] if fine else [KF - .3, top]
    for i in range(n):
        for z0, z1 in zip(Z, Z[1:]): a, e = x0 + L * i / n, x0 + L * (i + 1) / n; v = [(a, sy * KW, z0), (e, sy * KW, z0), (e, sy * KW, z1), (a, sy * KW, z1)]; v = v if sy > 0 else v[::-1]; b.add(v, [(0, 1, 2, 3)], [[(p[0], p[2]) for p in v]], 'brick', M=M)
    B.append(mbox(M or I4, ((x0 + x1) / 2, y, (KF - .3 + top) / 2), (L / 2, .17, (top - KF + .3) / 2)))
    e = [(x0, sy * KW, KF - .3), (x0, sy * (KW + .34), KF - .3), (x0, sy * (KW + .34), top), (x0, sy * KW, top)]; g = [(x1, p[1], p[2]) for p in e]; e = e if sy > 0 else e[::-1]; g = g[::-1] if sy > 0 else g; [b.add(k[::-1], [(0, 1, 2, 3)], [[(p[1], p[2]) for p in k[::-1]]], 'brick', M=M) for k in (e, g)]
def pour(b, seed, x0, x1, n=10):
    """What has fallen from the vault: bricks and soot along the walls."""
    q = random.Random(seed)
    for _ in range(n): x, sy = q.uniform(x0 + .3, x1 - .3), q.choice((-1, 1)); b.box((x, sy * q.uniform(.75, 1.2), KF + .05), (.25, .12, .08), q.choice(('brick', 'palob')), (q.uniform(-20, 20), q.uniform(-20, 20), q.uniform(0, 180)))
def kanava(name, L, gate=None, seed=0, start=None, hole=None, light=False):
    """L metres of flue along x. gate = where a side flue joins on the +y side (its middle). start = where the walls begin, if not at the end. hole = (x0, x1): the cover has been blown in there."""
    s = Set(name, ground=False); H = L / 2; b = MB(); B = []; a = -H if start is None else -H + start; side(b, -1, a, H, B, fine=light)
    if gate is None: side(b, 1, a, H, B, fine=light)
    else: side(b, 1, a, gate - KW, B); side(b, 1, gate + KW, H, B); b.box((gate, KW + .17, -.62), (2 * KW + .6, .4, .44), 'rust', ch=.02); B.append(box(gate, KW + .17, -.62, KW, .17, .22))
    spans = [(a, H)] if not hole else [(a, hole[0]), (hole[1], H)]
    if light: spans = [(a + (H - a) * i / 14, a + (H - a) * (i + 1) / 14) for i in range(14)]
    for x0, x1 in spans: vault(b, x0, x1)
    n = round(L / 2.5); [b.box((x, 0, -.5 - .02), (.16, 2 * KW, .1), 'rust', grain=1) for x in [(-H + (i + .5) * L / n) for i in range(n)] if not hole or not hole[0] - .2 < x < hole[1] + .2]; pour(b, seed, a, H, int(L * .9)); s.put(b, 'w', 'fixed', 'brick', B)
    b = MB(); B = []; e0 = -H if start is None else -H + KO
    for x0, x1 in ([(e0, H)] if not hole else [(e0, hole[0]), (hole[1], H)]): lid(b, x0, x1, seed); B.append(box((x0 + x1) / 2, 0, -.2, (x1 - x0) / 2, KO, .23))
    if hole:  # two strips stay beside the hole, over the walls; bent iron hangs into it
        h0, h1 = hole; [(lid(b, h0, h1, seed + sy, *sorted((sy * KW, sy * KO))), B.append(box((h0 + h1) / 2, sy * (KW + KO) / 2, -.2, (h1 - h0) / 2, (KO - KW) / 2, .23))) for sy in (-1, 1)]; q = random.Random(seed + 9); [b.tube([(x, y, -.1), (x + d * .25, y, -.16), (x + d * .5, y + q.uniform(-.2, .2), -.5)], .012, 'rust', 5) for x, d in ((h0, 1), (h1, -1)) for y in np.linspace(-1.1, 1.1, 6)]
        for x, d in ((h0, -1), (h1, 1)): P = [(-KW * math.cos(math.pi * i / 10), -1.15 + .72 * math.sin(math.pi * i / 10)) for i in range(11)]; o = [(x, y, z) for y, z in P] + [(x, KW, -.33), (x, -KW, -.33)]; o = o if d > 0 else o[::-1]; b.add(o, [tuple(range(13))], [[(p[1], p[2]) for p in o]], 'brick')
    s.put(b, 'c', 'fixed', 'concrete', B)
    if light: lamp(s, 3.7, .66, -1.02); lamp(s, 1.2, -.66, -1.02, 'lampb'); lamp(s, -1.3, .66, -1.02, 'lampc'); lamp(s, -3.8, -.66, -1.02, 'lampd')
    return s
def kanava_aukko():
    """Ten metres of flue with a hole blown through the cover: fallen slabs lie as a ramp, so one can climb out here."""
    s = kanava('kanava_aukko', 10, seed=31, hole=(-3.4, 3.0)); b = MB(); B = []; q = random.Random(4)
    for (x, y, z), (w, d, h), r in (((-1.15, -.62, -1.52), (4.1, 1.3, .24), (0, 33, 0)), ((1.9, -.72, -2.36), (1.5, .95, .24), (6, -20, 5)), ((-2.75, -.68, -.62), (1.0, 1.1, .24), (4, 28, -6))): b.box((x, y, z), (w, d, h), 'concrete', r, ch=.02); B.append(mbox(T(x, y, z, *r), (0, 0, 0), (w / 2, d / 2, h / 2)))
    [rock(b, (q.uniform(-2.8, 2.4), q.uniform(-1.15, .1), KF + q.uniform(.0, .12)), q.uniform(.12, .26), k, mat='concrete', seg=6, rings=4) for k in range(14)]; s.put(b, 'f', 'fixed', 'concrete', B); return s
def kanava_ramppi(name, L=9.0, seed=0):
    """Way down into a flue: the ground falls toward +x between two brick walls. The arch at the end is where the flue begins."""
    s = Set(name, ground=False); H = L / 2; b = MB(); B = []; low = lambda x: KF * min(1, max(0, (x + H) / (L - 1)))
    for sy in (-1, 1):
        n = 6
        for i in range(n):
            x0, x1 = -H + L * i / n, -H + L * (i + 1) / n; z0, z1 = low(x0) - .4, low(x1) - .4; v = [(x0, sy * KW, z0), (x1, sy * KW, z1), (x1, sy * KW, .0), (x0, sy * KW, .0)]; v = v[::-1] if sy > 0 else v; v = v[::-1]; b.add(v, [(0, 1, 2, 3)], [[(p[0], p[2]) for p in v]], 'brick'); B.append(box((x0 + x1) / 2, sy * (KW + .17), min(z0, z1) / 2, (x1 - x0) / 2, .17, -min(z0, z1) / 2))
        w = KO - KW; [b.box((-H + (i + .5) * L / 6, sy * (KW + w / 2 - .03), .02), (L / 6 - .025, w + .06, .24), 'concrete', ch=.025) for i in range(6)]; B.append(box(0, sy * (KW + w / 2 - .03), .02, H, w / 2 + .03, .12))
    b.box((-H - .12, 0, -.06), (.3, 2 * KO, .2), 'concrete', ch=.02); P = [(-KW * math.cos(math.pi * i / 10), -1.15 + .72 * math.sin(math.pi * i / 10)) for i in range(11)]; o = [(H - .01, y, z) for y, z in P] + [(H - .01, KW, .05), (H - .01, -KW, .05)]; b.add(o[::-1], [tuple(range(13))], [[(p[1], p[2]) for p in o[::-1]]], 'clinker'); b.box((H - .16, 0, .1), (.34, 2 * KW, .3), 'concrete', ch=.02)
    s.put(b, 'w', 'fixed', 'brick', B); return s
def kanava_paa():
    """Bricked-up end of a flue."""
    s = Set('kanava_paa', ground=False); b = MB(); v = [(0, -KW - .3, KF - .3), (0, KW + .3, KF - .3), (0, KW + .3, -.1), (0, -KW - .3, -.1)][::-1]; b.add(v, [(0, 1, 2, 3)], [[(p[1], p[2]) for p in v]], 'brick'); s.put(b, 'w', 'fixed', 'brick', [box(.17, 0, (KF - .4) / 2, .17, KW + .3, (-KF + .2) / 2)]); return s
def savukanava(): return [kanava('kanava', 10, seed=1), kanava('kanava_b', 10, seed=2), kanava('kanava_l', 10, seed=6, light=True), kanava('kanava_t', 10, gate=0, seed=3), kanava('kanava_haara', 10, seed=4, start=KW + .34), kanava_aukko(), kanava_ramppi('kanava_ramppi', seed=5), kanava_paa()]
# ------------------------------------------------------------------ chimneys
def pipe_(b, z0, z1, r0, r1, th, seg=22, mat='palob', inn='soot', rag=0, seed=0, M=None, bands=True, uvz=0):
    """Round brick shaft from z0 to z1, open at both ends. rag = how ragged the upper end is."""
    q = random.Random(seed); n = max(2, round((z1 - z0) / 2.4)); Z = [z0 + (z1 - z0) * i / n for i in range(n + 1)]; ph = [q.uniform(0, 6.28) for _ in range(3)]; top = [rag * (.5 * math.sin(2 * math.pi * k / seg + ph[0]) + .3 * math.sin(4 * math.pi * k / seg + ph[1]) + q.uniform(-.28, .28)) for k in range(seg)]; vo, vi = [], []
    for i, z in enumerate(Z):
        r = r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        for k in range(seg): a = 2 * math.pi * k / seg; zz = z + (top[k] if i == n else top[k] * .3 if i == n - 1 else 0); vo.append((r * math.cos(a), r * math.sin(a), zz)); vi.append(((r - th) * math.cos(a), (r - th) * math.sin(a), zz))
    c = 2 * math.pi * r0
    for v, mt, sg in ((vo, mat, 1), (vi, inn, -1)):
        f, u = [], []
        for i in range(n):
            for k in range(seg): k2 = (k + 1) % seg; g = (i * seg + k, i * seg + k2, (i + 1) * seg + k2, (i + 1) * seg + k); w = [(k / seg * c, v[g[0]][2] + uvz), ((k + 1) / seg * c, v[g[1]][2] + uvz), ((k + 1) / seg * c, v[g[2]][2] + uvz), (k / seg * c, v[g[3]][2] + uvz)]; f.append(g[::sg]); u.append(w[::sg])
        b.add(v, f, u, mt, True, M)
    for i, sg in ((n, 1), (0, -1)):
        v = [vo[i * seg + k] for k in range(seg)] + [vi[i * seg + k] for k in range(seg)]; f = [(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k)[::sg] for k in range(seg)]; b.add(v, f, [[(v[j][0], v[j][1]) for j in g] for g in f], 'brick', False, M)
    if bands: [b.lathe([(r0 + (r1 - r0) * (z - z0) / (z1 - z0) + .015, z - .05), (r0 + (r1 - r0) * (z - z0) / (z1 - z0) + .03, z - .05), (r0 + (r1 - r0) * (z - z0) / (z1 - z0) + .03, z + .05), (r0 + (r1 - r0) * (z - z0) / (z1 - z0) + .015, z + .05)], 'rust', seg, M=M) for z in Z[1:-1]]
def ringbox(r, th, z0, z1, n=8, M=None): return [mbox((M or I4) @ T(rz=360 * (k + .5) / n), (r - th / 2, 0, (z0 + z1) / 2), (th / 2, r * math.tan(math.pi / n), (z1 - z0) / 2)) for k in range(n)]
def foot_(b, B, door=True):
    """Eight-sided base with a cleaning door toward the front."""
    b.lathe([(2.55, -.6), (2.55, 2.9), (2.7, 3.0), (2.7, 3.25), (2.1, 3.5)], 'clinker', 8, smooth=False, M=T(rz=22.5)); b.lathe([(2.72, -.6), (2.72, .35), (2.55, .42)], 'concrete', 8, smooth=False, M=T(rz=22.5)); b.box((0, -2.4, 1.0), (1.3, .16, 1.8), 'iron', ch=.03); b.box((0, -2.5, 1.0), (1.05, .06, 1.5), 'rust', ch=.02); B.append(box(0, 0, 1.3, 2.3, 2.3, 1.95)); B.append(mbox(T(rz=45), (0, 0, 1.3), (2.3, 2.3, 1.95)))
def piippu():
    s = Set('piippu'); s.sky = 1; b = MB(); B = []; foot_(b, B); pipe_(b, 3.3, 34, 1.95, 1.25, .3, 20, bands=True); [b.lathe([(1.27, z), (1.27 + o, z + .1), (1.27 + o, z + .4), (1.27, z + .5)], 'palob', 20) for z, o in ((32.6, .16), (33.3, .24))]; [b.tube([(sx * .22, -1.97 + (z - 3.6) * .0229, z) for z in (3.6, 33)], .02, 'rust', 4, caps=False) for sx in (-1, 1)]; B.append(box(0, 0, 18, 1.45, 1.45, 15.5)); s.put(b, 'p', 'fixed', 'brick', B); return s
def piippu_b():
    """Shot through by a shell halfway up, the top gone."""
    s = Set('piippu_b'); s.sky = 1; b = MB(); B = []; foot_(b, B); pipe_(b, 3.3, 22, 1.95, 1.5, .3, 20, rag=2.6, seed=3); B.append(box(0, 0, 12, 1.5, 1.5, 9)); s.put(b, 'p', 'fixed', 'brick', B); return s
def piippu_c():
    """Stub of the fallen chimney, broken open toward -y: one can go in and down into the flue."""
    s = Set('piippu_c'); b = MB(); q = random.Random(6); B = []; R_, th, n = 2.5, .45, 16; H_ = [0 if k in (11, 12) else (2.6 + 1.5 * math.sin(k * .8 + .5) + q.uniform(-.4, .4)) for k in range(n)]
    for k in range(n):
        if not H_[k]: continue
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; h0 = H_[k]; h1 = H_[(k + 1) % n] or h0 * .7; m = (h0 + h1) / 2; p = lambda r, a, z: (r * math.cos(a), r * math.sin(a), z); f = [[p(R_, a0, -.5), p(R_, a1, -.5), p(R_, a1, h1), p(R_, a0, h0)], [p(R_ - th, a1, -.5), p(R_ - th, a0, -.5), p(R_ - th, a0, h0), p(R_ - th, a1, h1)], [p(R_, a0, h0), p(R_, a1, h1), p(R_ - th, a1, h1), p(R_ - th, a0, h0)]]
        [b.add(g, [(0, 1, 2, 3)], [[(k * .98 + (.98 if i in (1, 2) else 0), g[i][2]) for i in range(4)]] if j < 2 else [[(v[0], v[1]) for v in g]], mt) for j, (g, mt) in enumerate(zip(f, ('palob', 'soot', 'brick')))]
        for a, h, sg, o in ((a0, h0, -1, k - 1), (a1, h1, 1, (k + 1) % n)):
            if not H_[o]: g = [p(R_, a, -.5), p(R_ - th, a, -.5), p(R_ - th, a, h), p(R_, a, h)]; g = g if sg < 0 else g[::-1]; b.add(g[::-1], [(0, 1, 2, 3)], [[(v[0] + v[1], v[2]) for v in g[::-1]]], 'brick')
        B.append(mbox(T(rz=math.degrees((a0 + a1) / 2)), (R_ - th / 2, 0, m / 2 - .25), (th / 2, R_ * math.tan(math.pi / n), m / 2 + .25)))
    s.put(b, 'w', 'fixed', 'brick', B); return s
def tynkka(name, L, r0, r1, seed, rag, sunk=.55):
    """Length of the fallen chimney on its side, open at both ends: one can run through. x runs along it."""
    s = Set(name, ground=False); b = MB(); th = .3; z = r0 - sunk - .1; M = T(-L / 2, 0, z) @ T(ry=90); pipe_(b, 0, L, r0, r1, th, 20, rag=rag, seed=seed, M=M); B = []; m = 10
    for k in range(m):
        a = 360 * (k + .5) / m; r = (r0 + r1) / 2; c = math.cos(math.radians(a))
        if c < -.75: continue
        B.append(mbox(T(0, 0, z) @ T(rx=a), (0, 0, r - th / 2), (L / 2 - .1, r * math.tan(math.pi / m), th / 2)))
    q = random.Random(seed); [b.box((q.uniform(-L / 2, L / 2), q.uniform(-.9, .9), .06), (.25, .12, .08), q.choice(('brick', 'palob')), (q.uniform(-25, 25), q.uniform(-25, 25), q.uniform(0, 180))) for _ in range(int(L * 4))]; grid(b, -L / 2 + .2, L / 2 - .2, -1.35, 1.35, lambda x, y: .03 + .05 * nz(x * 2, y * 3) + .22 * abs(y / 1.35) ** 3, 'debris', max(4, int(L)), 6); s.put(b, 'p', 'fixed', 'brick', B); return s
def piiput(): return [piippu(), piippu_b(), piippu_c(), tynkka('piippu_maa', 9.0, 2.0, 1.85, 11, .9), tynkka('piippu_maa_b', 6.4, 1.92, 1.8, 14, 1.1), tynkka('piippu_maa_c', 4.0, 1.85, 1.75, 17, 1.2)]
# ------------------------------------------------------------------ goods yard
def sailiovaunu(name='sailiovaunu', holed=False):
    s = Set(name); L, F = 8.4, 1.42; r = 1.18; zc = F + .18 + r; b = MB(); under(b, L, F - .08, (-2.5, 2.5)); s.put(b, 'base', 'fixed', 'steel', baseboxes(L, F, (-2.5, 2.5))); b = MB(); A = T(-3.9, 0, zc) @ T(ry=90); mt = 'tankkir' if holed else 'tankkik'
    b.lathe([(0, 0), (.7, .04), (1.05, .16), (r, .4), (r, 7.4), (1.05, 7.64), (.7, 7.76), (0, 7.8)], mt, 22, M=A); [b.lathe([(r + .004, z - .05), (r + .02, z - .05), (r + .02, z + .05), (r + .004, z + .05)], 'rust', 22, M=A) for z in (.5, 2.2, 3.9, 5.6, 7.3)]; b.lathe([(.52, 0), (.52, .5), (.46, .56), (0, .6)], mt, 14, M=T(0, 0, zc + r - .06)); [b.box((x, sy * .72, F + .22), (.5, .5, .34), 'iron', (sy * -34, 0, 0)) for x in (-2.9, 0, 2.9) for sy in (-1, 1)]
    [b.tube([(x, sy * .9, F), (x, sy * .9, zc + r + .1), (x, sy * .55, zc + r + .3)], .02, 'rust', 5, caps=False) for x in (.62, 1.0) for sy in (-1,)]; [b.tube([(.62, -.9 - .0, F + .3 + j * .32), (1.0, -.9, F + .3 + j * .32)], .014, 'rust', 5, caps=False) for j in range(7)]; [b.box((0, sy * .5, zc + r + .05), (2.4, .3, .04), 'planks', grain=0) for sy in (-1, 1)]
    if holed: [b.lathe([(0, .012), (z * .7, .012), (z, 0)], 'char', 8, M=T(x, 0, zc) @ T(rx=-a) @ T(0, 0, r - .002)) for x, a, z in ((-2.2, 75, .1), (-1.7, 98, .06), (-1.5, 84, .05), (2.4, 82, .13), (2.75, 66, .05), (.4, -86, .1), (.8, -98, .05), (1.2, -80, .06), (-2.9, -70, .12), (-3.1, 91, .05))]
    s.put(b, 't', 'fixed', 'steel', [box(0, 0, zc, 3.85, r * .72, r * .96), box(0, 0, zc, 3.85, r * .96, r * .72), box(0, 0, zc + r + .2, .5, .5, .32)]); return s
def sailiovaunu_b():
    """Burst and burnt: the shell is torn open on one side, like a tin."""
    s = Set('sailiovaunu_b'); L, F = 8.4, 1.42; r = 1.18; zc = F + .18 + r; b = MB(); under(b, L, F - .08, (-2.5, 2.5)); s.put(b, 'base', 'fixed', 'steel', baseboxes(L, F, (-2.5, 2.5))); b = MB(); q = random.Random(5); nx, m = 14, 22; X = [-3.6 + 7.2 * i / nx for i in range(nx + 1)]
    def P(i, k, d=0): x = X[i]; a = 2 * math.pi * k / m; t = math.exp(-((x + .3) / 1.7) ** 2); op = t * max(0, math.cos(a - 2.0)) ** 2; rr = (r - d) * (1 + .75 * op) + .05 * nz(x * 2, a * 2) * (1 + 2 * t); return (x, rr * math.cos(a), zc + rr * math.sin(a))
    gone = {(i, k) for i in range(nx) for k in range(m) if abs(X[i] + .55) < 2.0 + .5 * math.sin(i * 2.3 + k) and abs(k - 7) <= 2 + (1 if abs(X[i] + .5) < 1 else 0)}
    for d, mt, sg in ((0, 'rust', 1), (.09, 'char', -1)): v = [P(i, k, d) for i in range(nx + 1) for k in range(m)]; f = [(i * m + k, (i + 1) * m + k, (i + 1) * m + (k + 1) % m, i * m + (k + 1) % m)[::-sg] for i in range(nx) for k in range(m) if (i, k) not in gone]; b.add(v, f, [[(v[j][0], (j % m) * .34) for j in g] for g in f], mt, True)
    [b.lathe([(0, .3), (.7, .26), (1.05, .14), (r, 0)], 'rust', 22, M=T(sx * 3.6, 0, zc) @ T(ry=90 * sx) ) for sx in (-1, 1)]; [b.box((x, sy * .72, F + .22), (.5, .5, .34), 'iron', (sy * -34, 0, 0)) for x in (-2.9, 0, 2.9) for sy in (-1, 1)]; s.put(b, 't', 'fixed', 'steel', [box(0, 0, F + .5, 3.7, .9, .42), box(0, -.85, zc, 3.7, .2, .7), box(-3.2, 0, zc, .5, .9, .95), box(3.0, 0, zc, .7, .9, .95)]); return s
def kuonavaunu(name='kuonavaunu', tip=0):
    """Small iron wagon with a round pot for slag; the pot can be tipped."""
    s = Set(name); b = MB(); [b.lathe([(0, -.05), (.36, -.05), (.4, -.08), (.4, -.03), (.36, .05), (0, .05)], 'iron', 14, M=T(x, sy * .72, .52) @ T(rx=90 * sy)) for x in (-1.05, 1.05) for sy in (-1, 1)]; [strut(b, (-1.7, sy * .5, .78), (1.7, sy * .5, .78), .14, .24, 'rust') for sy in (-1, 1)]; [b.box((sx * 1.62, 0, .78), (.16, 1.7, .3), 'rust', ch=.02) for sx in (-1, 1)]; [b.box((x, 0, .52), (.12, 1.4, .12), 'iron') for x in (-1.05, 1.05)]; [strut(b, (sx * 1.35, 0, .85), (sx * 1.35, 0, 2.0), .5, .16, 'rust') for sx in (-1, 1)]; K = T(0, 0, 1.95) @ T(rx=tip); s.put(b, 'f', 'fixed', 'steel', [box(0, 0, .6, 1.75, .75, .4)])
    b = MB(); b.lathe([(0, -1.15), (.45, -1.1), (.85, -.7), (1.1, .1), (1.16, .45), (1.26, .47), (1.26, .58), (1.06, .58), (1.0, .1), (.72, -.62), (0, -.95)], 'slagpot', 18, M=K); b.lathe([(0, .02), (.98, .1)], 'slag', 14, M=K @ T(0, 0, .1)) if abs(tip) < 40 else b.lathe([(0, -.75), (.7, -.55), (.92, -.1)], 'slag', 14, M=K); [b.tube([(sx * 1.1, 0, .1), (sx * 1.5, 0, .1)], .12, 'iron', 10, M=K) for sx in (-1, 1)]; s.put(b, 'p', 'fixed', 'steel', [mbox(K, (0, 0, -.2), (.9, .9, .72))]); return s
def harkot():
    """Stack of ingots, waist high."""
    s = Set('harkot'); q = random.Random(8); b = MB(); B = []
    for j, (n, y0) in enumerate(((3, -.62), (3, -.6))):
        for i in range(n): b.box((q.uniform(-.06, .06), y0 + i * .61, .29 + j * .54), (2.3, .54, .52), 'ingot', (0, 0, q.uniform(-2, 2)), ch=.07, grain=0)
    b.box((-.3, -1.35, .26), (2.2, .52, .5), 'ingot', (0, 0, 12), ch=.07); B = [box(0, 0, .54, 1.16, .9, .56), mbox(T(-.3, -1.35, .26, 0, 0, 12), (0, 0, 0), (1.1, .26, .25))]; s.put(b, 'h', 'fixed', 'steel', B); return s
def harkot_b():
    """Barricade of ingots: chest high on one side, a gap to shoot through."""
    s = Set('harkot_b'); q = random.Random(9); b = MB(); [b.box((-1.6 + i * .8 + q.uniform(-.03, .03), q.uniform(-.05, .05), .27 + j * .53), (.74, .6, .51), 'ingot', (0, 0, q.uniform(-3, 3)), ch=.07) for j in range(2) for i in range(5) if not (j == 1 and i == 2)]; b.box((-1.15, .02, 1.33), (1.5, .55, .5), 'ingot', (0, 0, 2), ch=.07); s.put(b, 'h', 'fixed', 'steel', [box(0, 0, .27, 2.0, .31, .27), box(-1.2, 0, .8, .78, .31, .27), box(1.2, 0, .8, .78, .31, .27), box(-1.15, 0, 1.33, .75, .28, .25)]); return s
def muotit():
    """Row of moulds standing on their plate, some still with the steel in them."""
    s = Set('muotit'); q = random.Random(10); b = MB(); b.box((0, 0, .1), (5.6, 1.3, .2), 'iron', ch=.03, grain=0); B = [box(0, 0, .1, 2.8, .65, .1)]
    for i in range(5):
        x = -2.2 + i * 1.1; r = q.uniform(-3, 3)
        if i == 3: b.box((x + .1, -.2, .5), (.62, 1.9, .62), 'ingot', (0, 0, 14), ch=.08); B.append(box(x + .1, -.2, .5, .34, .9, .3)); continue
        w = .84; [b.box((x + dx * w / 2, dy * w / 2, 1.15), (.14 if dx else w + .14, .14 if dy else w + .14, 1.9), 'slagpot', (0, 0, r), ch=.03, M=None) for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))]; b.box((x, 0, 1.0 if i % 2 else .7), (w - .1, w - .1, 1.6 if i % 2 else 1.0), 'ingot', (0, 0, r)); B.append(box(x, 0, 1.15, .5, .5, .95))
    s.put(b, 'm', 'fixed', 'steel', B); return s
def palkit():
    """Pile of rolled girders, slid apart."""
    s = Set('palkit'); q = random.Random(12); b = MB(); [ibeam(b, (-3.6 + q.uniform(-.5, .5), -.95 + i * .42 + j * .2 + q.uniform(-.03, .03), .2 + j * .37), (3.6 + q.uniform(-.5, .5), -.95 + i * .42 + j * .2 + q.uniform(-.12, .12), .2 + j * .37), .34, .3, .03, q.choice(('rust', 'rust', 'iron'))) for j in range(3) for i in range(5 - j)]; [ibeam(b, p, r, .34, .3, .03) for p, r in (((-3.0, -1.7, .17), (3.4, -1.2, .17)), ((-2.4, 1.0, 1.12), (4.6, 1.9, .2)))]; s.put(b, 'p', 'fixed', 'steel', [box(0, 0, .2, 3.8, 1.1, .2), box(0, .05, .62, 3.7, .85, .22), box(0, .1, 1.0, 3.6, .62, .17)]); return s
def romu():
    """Heap of scrap iron in front of the furnaces: plates, wheels, pipes, a boiler end."""
    s = Set('romu'); q = random.Random(13); b = MB(); hz = lambda x, y: 1.45 * max(0, 1 - math.hypot(x / 3.5, y / 2.2) ** 1.6); grid(b, -3.7, 3.7, -2.4, 2.4, lambda x, y: hz(x, y) * .72 - .12 * (hz(x, y) < .02) + .12 * nz(x * 2, y * 2) * min(1, hz(x, y) * 4), 'romurauta', 20, 13)
    for i in range(90):
        x, y = q.gauss(0, 1.5), q.gauss(0, .95); z = hz(x, y) * .86 + .04; k = i % 5; r = (q.uniform(-35, 35), q.uniform(-35, 35), q.uniform(0, 180)); mt = q.choice(('rust', 'rust', 'iron', 'olive', 'greypaint'))
        if z < .08: continue
        if k == 0: b.box((x, y, z), (q.uniform(.6, 1.4), q.uniform(.4, .9), .02), mt, r)
        elif k == 1: b.tube([(x - .7, y, z), (x, y + .1, z + .12), (x + .8, y - .1, z)], q.uniform(.03, .08), mt, 7, M=T(0, 0, 0))
        elif k == 2: b.lathe([(.28, -.06), (.36, -.06), (.36, .06), (.28, .06), (.28, -.06)], mt, 14, M=T(x, y, z, *r)); b.box((0, 0, 0), (.6, .06, .06), mt, M=T(x, y, z, *r))
        elif k == 3: ibeam(b, (x - .8, y - .2, z - .1), (x + .9, y + .3, z + .25), .16, .12, .02, mt)
        else: b.box((x, y, z), (.5, .3, .3), mt, r, ch=.03)
    b.lathe([(0, .3), (.5, .24), (.8, .05), (.82, -.5), (.78, -.5), (.76, .02), (0, .2)], 'tankkir', 16, M=T(1.5, -.7, .9, 60, 20, 0)); s.put(b, 'r', 'fixed', 'steel', [box(0, 0, .35, 2.7, 1.55, .35), box(0, 0, .85, 1.9, 1.05, .3), box(.1, 0, 1.2, 1.0, .5, .2)]); return s
def tiilikasa():
    """Heap of bricks where a wall came down, a piece of it still in one."""
    s = Set('tiilikasa', ground=False); q = random.Random(15); b = MB(); hz = lambda x, y: 1.25 * max(0, 1 - math.hypot(x / 3.6, y / 2.2) ** 1.7); grid(b, -3.8, 3.8, -2.4, 2.4, lambda x, y: hz(x, y) - .12 * (hz(x, y) < .02) + .09 * nz(x * 2.2, y * 2.2) * min(1, hz(x, y) * 4), 'tiilimurska', 20, 13); n = 0
    while n < 130: x, y = q.uniform(-3.6, 3.6), q.uniform(-2.3, 2.3); b.box((x, y, hz(x, y) + .02), (.25, .12, .075), q.choice(('brick', 'palob', 'brick', 'firebrick')), (q.uniform(-35, 35), q.uniform(-35, 35), q.uniform(0, 180))); n += 1
    M = T(-.7, .1, .85, 38, 8, 14); masonry(b, M, [[(-1.1, -.8), (1.0, -.9), (1.25, .3), (.5, .95), (-.6, .7), (-1.3, .2)]], .45); s.put(b, 'h', 'fixed', 'brick', [box(0, 0, .22, 2.7, 1.45, .3), box(-.1, 0, .72, 1.9, .95, .25), mbox(M, (0, 0, 0), (1.0, .22, .7))]); return s
def tehdasmuuri(name, kind, seed):
    """Wall round the works, five metres of it: brick posts with bays of brick between them."""
    s = Set(name); q = random.Random(seed); b = MB(); B = []; H = 2.5; th = .3; M = T(0, 0, 0); b.box((-2.25, 0, 1.3), (.5, .5, 3.1), 'palob'); b.box((-2.25, 0, 2.92), (.62, .62, .14), 'concrete', ch=.03); B.append(box(-2.25, 0, 1.2, .25, .25, 1.7))
    if kind == 'whole': masonry(b, M, [[(-2, -.4), (2.5, -.4), (2.5, 2.35), (-2, 2.35)]], th); b.box((.25, 0, 2.42), (4.5, .44, .14), 'concrete', ch=.03); B.append(box(.25, 0, 1.05, 2.25, .15, 1.44))
    elif kind == 'gap': masonry(b, M, [[(-2, -.4), (-1.0, -.4), *ragged(q, (-1.0, .3), (-1.5, 2.35), 5, .14), (-2, 2.35)], [(1.3, -.4), (2.5, -.4), (2.5, 2.35), (2.2, 2.35), *ragged(q, (2.2, 2.2), (1.3, .2), 6, .14)]], th); B += [box(-1.6, 0, .9, .4, .15, 1.3), box(2.0, 0, .75, .5, .15, 1.15)]; [b.box((q.uniform(-1.6, 1.9), q.uniform(-1.1, 1.1), .04), (.25, .12, .075), q.choice(('brick', 'palob')), (q.uniform(-25, 25), q.uniform(-25, 25), q.uniform(0, 180))) for _ in range(40)]
    else: masonry(b, M, [[(-2, -.4), (2.5, -.4), (2.5, 1.0), *ragged(q, (2.5, 1.0), (-2, 1.5), 9, .2), (-2, 1.6)]], th); B.append(box(.25, 0, .4, 2.25, .15, .8)); [b.box((q.uniform(-1.9, 2.4), q.uniform(-1.0, 1.0), .04), (.25, .12, .075), q.choice(('brick', 'palob')), (q.uniform(-25, 25), q.uniform(-25, 25), q.uniform(0, 180))) for _ in range(30)]
    s.put(b, 'w', 'fixed', 'brick', B); return s
def pihateras(): return [sailiovaunu(), sailiovaunu('sailiovaunu_c', True), sailiovaunu_b(), kuonavaunu(), kuonavaunu('kuonavaunu_b', 105), harkot(), harkot_b(), muotit(), palkit(), romu(), tiilikasa(), tehdasmuuri('tehdasmuuri', 'whole', 1), tehdasmuuri('tehdasmuuri_b', 'gap', 2), tehdasmuuri('tehdasmuuri_c', 'low', 3)]
# ------------------------------------------------------------------ footbridge
def ylikulku():
    """Iron footbridge over the tracks, 42 m long, with a stair at each end that comes down toward the front. A shell has torn off part of its side."""
    s = Set('ylikulku'); Z, H, w = 6.0, 21.0, 1.25; q = random.Random(7)
    for k, (x0, x1) in enumerate(((-21, -7), (-7, 7), (7, 21))):
        b = MB(); n = 7
        for sy in (-1, 1):
            strut(b, (x0, sy * w, Z - .12), (x1, sy * w, Z - .12), .14, .22, 'rust'); torn = k == 1 and sy < 0
            for i in range(n):
                a, e = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
                if torn and i in (2, 3, 4): i != 3 and strut(b, (a if i == 2 else e, sy * w, Z), ((a + e) / 2, sy * (w + .5), Z + .5), .05, .07, 'rust'); continue
                strut(b, (a, sy * w, Z + 1.15), (e, sy * w, Z + 1.15), .12, .1, 'rust'); strut(b, (a, sy * w + .019, Z), (e, sy * w + .019, Z + 1.12), .03, .07, 'rust'); strut(b, (e, sy * w - .019, Z), (a, sy * w - .019, Z + 1.12), .03, .07, 'rust'); b.tube([(a, sy * w, Z - .1), (a, sy * w, Z + 1.15)], .035, 'rust', 5, caps=False)
                if (i + k + (sy > 0)) % 3 != 0: b.box(((a + e) / 2, sy * (w - .05), Z + .56), (e - a - .1, .012, .96), 'greypaint', grain=0)
        m = 28; [b.box((x0 + (i + .5) * 14 / m, 0, Z - .03), (14 / m - .025, 2 * w - .1, .06), q.choice(('planks', 'oldcut', 'planks')), (0, q.uniform(-1, 1), 0), grain=1) for i in range(m) if not (k == 1 and i in (11, 16))]; s.put(b, f's{k}', 'fixed', 'steel', [box((x0 + x1) / 2, 0, Z - .1, 7, w, .1), box((x0 + x1) / 2, w, Z + .58, 7, .05, .6)] + ([box((x0 + x1) / 2, -w, Z + .58, 7, .05, .6)] if k != 1 else [box(-5, -w, Z + .58, 2, .05, .6), box(5, -w, Z + .58, 2, .05, .6)]))
    for i, x in enumerate((-20.6, -7, 7, 20.6)): b = MB(); [lattice(b, (x, sy * 1.05, 0), (x, sy * 1.05, Z - .2), .34, .2, 8, bar=.045) for sy in (-1, 1)]; [strut(b, (x, -1.05, z), (x, 1.05, z2), .06, .06, 'rust') for z, z2 in ((.4, 2.8), (2.8, .4), (3.1, 5.6), (5.6, 3.1))]; b.box((x, 0, .12), (.9, 2.9, .5), 'concrete', ch=.03); s.put(b, f'p{i}', 'fixed', 'steel', [box(x, sy * 1.05, Z / 2, .2, .14, Z / 2) for sy in (-1, 1)] + [box(x, 0, .12, .45, 1.45, .25)])
    for i, sx in enumerate((-1, 1)):
        x = sx * (H + 1.1); n = 28; run = .31; h = Z / n; y0 = -w - n * run; b = MB(); B = []; [b.box((x, y0 + (j + .5) * run, (j + 1) * h - .03), (1.8, run + .03, .05), 'planks', grain=0) for j in range(n)]; B = [box(x, y0 + (j + .5) * run, (j + 1) * h - .07, .9, run / 2 + .01, .07) for j in range(n)]; [strut(b, (x + s2 * .92, y0, .02), (x + s2 * .92, -w, Z - .08), .06, .26, 'rust') for s2 in (-1, 1)]; b.box((x, 0, Z - .04), (2.0, 2 * w, .08), 'planks', grain=0); B.append(box(x, 0, Z - .08, 1.05, w, .08)); [b.tube([(x + s2 * .92, y0 + n * run * t, Z * t), (x + s2 * .92, y0 + n * run * t, Z * t + 1.05)], .028, 'rust', 5, caps=False) for s2 in (-1, 1) for t in (0, .2, .4, .6, .8, 1)]; [b.tube([(x + s2 * .92, y0, z), (x + s2 * .92, -w, Z + z)], .026, 'rust', 5, caps=False) for s2 in (-1, 1) for z in (.55, 1.05)]
        [b.tube([(x + s2 * .92, -y * .98, 0), (x + s2 * .92, -y * .98, Z - .1)], .06, 'rust', 6, caps=False) for s2 in (-1, 1) for y in (-w, w)]; [strut(b, (x + sx * .97, -w, Z + z), (x + sx * .97, w, Z + z), .05, .06, 'rust') for z in (.55, 1.1)]; [strut(b, (x - .95, w, Z + z), (x + .95, w, Z + z), .05, .06, 'rust') for z in (.55, 1.1)]; s.put(b, f'st{i}', 'fixed', 'steel', B); b = MB(); strut(b, (x - .01, w, Z + .02), (x + .01, w, Z + .02), .02, .02, 'rust'); s.put(b, f'ra{i}', 'fixed', 'steel', [box(x + sx * .97, 0, Z + .6, .04, w, .55), box(x, w, Z + .6, .95, .04, .55)] + [mbox(along((x + s2 * .92, y0, z), (x + s2 * .92, -w, Z + z)), (math.hypot(n * run, Z) / 2, 0, 0), (math.hypot(n * run, Z) / 2, .025, .03)) for s2 in (-1, 1) for z in (.55, 1.05)])
    return s
TERAS2 = [savukanava, piiput, pihateras, ylikulku]
if __name__ == '__main__': main('teras2', TERAS2)
