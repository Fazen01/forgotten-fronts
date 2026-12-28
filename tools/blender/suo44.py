"""Things of the great bog, August 1944: log road, duckboards, a narrow tramway for timber, the drain and the wood stacks of a tar pit, a survey tower.
Everything long runs along x; the ground is z = 0. The drain (su_halssi) is built with the real heights of its mound: +x goes down and out.
Run: FF_SUMMER=1 python3 tools/blender/suo44.py   then faces.py -- suo44_s and apart.py suo44_s"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from teras import *
def pole(b, p, q, r, mat='log', seg=6): b.tube([p, q], r, mat, seg)
def su_kapula():
    """Four metres of log road: round logs laid crosswise, held by a long one at each edge."""
    s = Set('su_kapula', ground=False); b = MB(); q = random.Random(3); n = 18
    for k in range(n): x = -2 + (k + .5) * 4 / n; w = q.uniform(1.72, 1.98); pole(b, (x + q.uniform(-.05, .05), -w, q.uniform(-.02, .02)), (x + q.uniform(-.05, .05), w, q.uniform(-.02, .02)), .115, q.choice(('log', 'oldlog', 'oldlog')))
    [pole(b, (-2.0, sy * 1.6, .17), (2.0, sy * 1.6, .17), .075, 'oldlog') for sy in (-1, 1)]; s.put(b, 'a', 'fixed', 'log', [box(0, 0, 0, 2.0, 1.85, .11)]); return s
def su_pitkos():
    """Four metres of duckboard: two split logs on cross pieces."""
    s = Set('su_pitkos', ground=False); b = MB(); [b.box((0, sy * .17, .2), (4.0, .28, .08), 'oldcut' if sy > 0 else 'oldlog', (0, 0, sy * .5), grain=0) for sy in (-1, 1)]; [pole(b, (x, -.55, .08), (x, .55, .08), .09, 'oldlog') for x in (-1.6, 1.6)]; s.put(b, 'a', 'fixed', 'log', [box(0, 0, .12, 2.0, .36, .12)]); return s
def su_silta():
    """A log bridge, seven metres, one man wide, with a rail on one side."""
    s = Set('su_silta', ground=False); b = MB(); [pole(b, (-3.6, y, .1), (3.6, y, .1), .16, 'oldlog', 7) for y in (-.45, 0, .45)]; n = 24; q = random.Random(5); [pole(b, (-3.5 + (k + .5) * 7 / n, -q.uniform(.75, .9), .31), (-3.5 + (k + .5) * 7 / n, q.uniform(.75, .9), .31), .08, 'log', 5) for k in range(n)]; s.put(b, 'a', 'fixed', 'log', [box(0, 0, .19, 3.6, .8, .19)])
    b = MB(); [pole(b, (x, .82, -.9), (x, .82, 1.25), .06, 'oldlog', 5) for x in (-2.6, 0, 2.6)]; pole(b, (-3.0, .82, 1.15), (3.0, .82, 1.15), .05, 'oldlog', 5); s.put(b, 'b', 'panel', 'wood', [box(0, .82, 1.15, 3.0, .05, .05)], hp=60); return s
def su_rata():
    """Six metres of narrow track."""
    s = Set('su_rata', ground=False); b = MB(); n = 9; [b.box((-3 + (k + .5) * 6 / n, 0, .03), (.16, 1.15, .1), 'oldlog', grain=1) for k in range(n)]; [b.box((0, sy * .33, .12), (6.0, .045, .08), 'rust', grain=0) for sy in (-1, 1)]; s.put(b, 'a', 'fixed', 'log', [], ghost=True); return s
def bogie(b, x):
    for sy in (-1, 1): [b.lathe([(0, .03), (.17, .03), (.19, -.03), (0, -.03)], 'rust', 9, M=T(x + d, sy * .33, .33, rx=-90 * sy)) for d in (-.35, .35)]; b.box((x, sy * .46, .36), (1.1, .08, .16), 'oldlog')
    b.box((x, 0, .52), (.2, 1.5, .16), 'oldlog', grain=1); [pole(b, (x, sy * .72, .5), (x, sy * .72, 1.35), .045, 'oldlog', 5) for sy in (-1, 1)]
def su_tukit():
    """Two bogies with a load of logs: a wall on wheels."""
    s = Set('su_tukit'); b = MB(); [bogie(b, x) for x in (-1.6, 1.6)]; q = random.Random(9)
    for k, (n, z) in enumerate(((4, .77), (3, 1.08), (2, 1.38))): [pole(b, (-2.9 + q.uniform(-.2, .2), (i - (n - 1) / 2) * .34, z), (2.9 + q.uniform(-.2, .2), (i - (n - 1) / 2) * .34, z), .165, 'log', 8) for i in range(n)]
    s.put(b, 'a', 'fixed', 'log', [box(0, 0, .95, 2.95, .66, .33), box(0, 0, 1.4, 2.95, .42, .14)] + [box(x, 0, .3, .6, .5, .3) for x in (-1.6, 1.6)]); return s
def su_telit():
    """An empty pair of bogies with a beam between them: cover for a man who lies down."""
    s = Set('su_telit'); b = MB(); [bogie(b, x) for x in (-1.3, 1.3)]; b.box((0, 0, .66), (3.4, .2, .16), 'oldlog', grain=0); pole(b, (-1.9, .1, .78), (1.9, -.25, .78), .13, 'log'); s.put(b, 'a', 'fixed', 'log', [box(x, 0, .35, .6, .55, .35) for x in (-1.3, 1.3)] + [box(0, 0, .72, 1.9, .3, .18)]); return s
def su_veturi():
    """A little motor tractor that pulls the timber."""
    s = Set('su_veturi'); b = MB(); b.box((0, 0, .45), (3.2, 1.3, .22), 'iron'); [b.lathe([(0, .03), (.24, .03), (.26, -.03), (0, -.03)], 'rust', 10, M=T(x, sy * .33, .27, rx=-90 * sy)) for x in (-.8, .8) for sy in (-1, 1)]; b.box((-.75, 0, .98), (1.5, .95, .86), 'greentrim', ch=.05); [b.box((-1.51, 0, .75 + k * .13), (.03, .7, .05), 'iron') for k in range(4)]; b.tube([(-.7, .3, 1.4), (-.7, .3, 1.95)], .05, 'rust', 6)
    b.box((.85, 0, 1.0), (.08, 1.2, .9), 'greentrim'); b.box((1.55, 0, 1.0), (.06, 1.2, .9), 'greentrim'); [b.tube([(x, sy * .57, .5), (x, sy * .57, 2.15)], .035, 'iron', 5) for x in (.2, 1.52) for sy in (-1, 1)]; b.box((.85, 0, 2.2), (1.7, 1.45, .06), 'rust', (0, 2, 0)); s.put(b, 'a', 'fixed', 'steel', [box(-.75, 0, .75, .8, .52, .75), box(.8, 0, .8, .8, .62, .65), box(.85, 0, 2.2, .85, .72, .04)]); return s
# ------------------------------------------------------------------ the tar pit
SM = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a)))); LE = lambda a, b, t: a + (b - a) * t
FLOOR = lambda d: LE(3.0, .9, min(1, max(0, (d - 4.6) / 18.4))); TOP = lambda d: min(LE(6, 1.2, SM(9.4, 23, d)), LE(3, 6, SM(4.6, 8.6, d)))
def su_halssi():
    """The covered drain: log walls, a roof of logs, turf on top that follows the mound. x = 0 lies 7.3 m from the middle of the pit, heights are heights above the bog."""
    s = Set('su_halssi', ground=False); D0, D1, W, O = 7.3, 14.6, 1.3, 3.25; n = 6; X = [(D1 - D0) * k / n for k in range(n + 1)]; b = MB(); B = []
    for i in range(n):
        a, c = X[i], X[i + 1]; za, zc = TOP(D0 + a) + .03, TOP(D0 + c) + .03; b.add([(a, -O, za), (c, -O, zc), (c, O, zc), (a, O, za)], [(0, 1, 2, 3)], [[(a, -O), (c, -O), (c, O), (a, O)]], 'turf', True); m = (a + c) / 2; B.append(mbox(T(m, 0, (za + zc) / 2 - .16, ry=math.degrees(math.atan2(za - zc, c - a))), (0, 0, 0), ((c - a) / 2 + .05, O, .15)))
    s.put(b, 'maa', 'fixed', 'dirt', B)
    b = MB(); k = 0; x = .1
    while x < D1 - D0: z = min(TOP(D0 + x) - .3, FLOOR(D0 + x) + 2.12); pole(b, (x, -W - .25, z), (x, W + .25, z), .13, 'oldlog', 6); x += .27; k += 1
    s.put(b, 'katto', 'fixed', 'log', [], ghost=True); b = MB(); B = []
    for sy in (-1, 1):
        for r in range(9): 
            z0, z1 = FLOOR(D0) - .1 + r * .26, FLOOR(D1) - .1 + r * .26; pole(b, (0, sy * (W + .1), z0), (D1 - D0, sy * (W + .1), z1), .14, 'log' if r % 3 else 'oldlog', 6)
        a = math.degrees(math.atan2(FLOOR(D0) - FLOOR(D1), D1 - D0)); B.append(mbox(T((D1 - D0) / 2, sy * (W + .12), (FLOOR(D0) + FLOOR(D1)) / 2 + 1.05, ry=a), (0, 0, 0), ((D1 - D0) / 2 + .02, .14, 1.15)))
        for q in (1.4, 3.6, 5.9): pole(b, (q, sy * (W - .12), FLOOR(D0 + q) - .2), (q, sy * (W - .12), FLOOR(D0 + q) + 2.05), .1, 'oldlog', 6)
    s.put(b, 'seinat', 'fixed', 'log', B); b = MB(); B = []
    for x, d, e in ((0, D0, -1), (D1 - D0, D1, 1)):  # the two fronts: logs left and right of the opening, and a beam over it
        t = TOP(d) + .08; f = FLOOR(d)
        for sy in (-1, 1): 
            r = 0
            while f + .1 + r * .26 < t: pole(b, (x, sy * W, f + .1 + r * .26), (x, sy * (O + .1), f + .1 + r * .26), .14, 'log' if r % 2 else 'oldlog', 6); r += 1
            B.append(box(x, sy * (W + O) / 2, (f + t) / 2, .14, (O - W) / 2 + .05, (t - f) / 2))
        r = 0
        while t - .1 - r * .26 > f + 2.0: pole(b, (x, -W - .1, t - .1 - r * .26), (x, W + .1, t - .1 - r * .26), .14, 'oldlog', 6); r += 1
        B.append(box(x, 0, (t + f + 2.03) / 2, .14, W, max(.05, (t - f - 2.03) / 2)))
    s.put(b, 'suut', 'fixed', 'log', B); return s
def su_tervas():
    """Split pine stumps, stacked crosswise to dry: the wood that becomes tar."""
    s = Set('su_tervas'); b = MB(); q = random.Random(21); H = 1.45
    for r in range(8):
        z = .1 + r * .185
        if r % 2: [pole(b, (-1.95, y, z), (1.95, y, z), .085, 'log', 5) for y in (-.42, .42)]
        else: [b.box((-1.85 + k * .335 + q.uniform(-.03, .03), q.uniform(-.05, .05), z), (.2, 1.2 + q.uniform(-.1, .1), .17), q.choice(('log', 'oldcut', 'oldlog')), (0, q.uniform(-8, 8), q.uniform(-3, 3)), grain=1) for k in range(12)]
    s.put(b, 'a', 'fixed', 'log', [box(0, 0, H / 2, 1.95, .56, H / 2)]); return s
def su_tervatynnyrit():
    """Tar barrels of wood, some standing, some lying."""
    s = Set('su_tervatynnyrit'); b = MB(); B = []; pr = [(0, 0), (.25, 0), (.3, .22), (.315, .42), (.3, .62), (.25, .84), (0, .84)]
    for x, y in ((-1.1, 0), (-.42, .12), (.27, -.05), (-.75, .62), (-.05, .7)): b.lathe(pr, 'oldlog', 9, M=T(x, y, 0)); [b.lathe([(r, z), (r + .012, z), (r + .012, z + .05), (r, z + .05)], 'rust', 9, M=T(x, y, 0)) for r, z in ((.292, .16), (.292, .62))]; B.append(box(x, y, .42, .27, .27, .42))
    b.lathe(pr, 'oldlog', 9, M=T(1.25, -.4, .31, rx=-90, rz=0)); B.append(box(1.25, 0, .3, .28, .42, .28)); s.put(b, 'a', 'fixed', 'log', B); return s
def su_keha():
    """Three logs between stakes on the rim of the pit."""
    s = Set('su_keha'); b = MB(); q = random.Random(4); [pole(b, (-1.35 + q.uniform(-.1, .1), q.uniform(-.03, .03), .1 + k * .24), (1.35 + q.uniform(-.1, .1), q.uniform(-.03, .03), .1 + k * .24), .135, q.choice(('log', 'oldlog')), 7) for k in range(3)]; [pole(b, (x, sy * .2, -.2), (x, sy * .2, .9), .05, 'oldlog', 5) for x in (-1.0, 1.0) for sy in (-1, 1)]; s.put(b, 'a', 'fixed', 'log', [box(0, 0, .37, 1.4, .15, .37)]); return s
def su_torni():
    """A survey tower on the ridge, seen from everywhere: three legs, cross poles, a small deck nobody climbs to any more."""
    s = Set('su_torni'); b = MB(); H, R0, R1 = 14.5, 2.4, .7; P = lambda k, t: (LE(R0, R1, t) * math.cos(k * 2.0944 + .5), LE(R0, R1, t) * math.sin(k * 2.0944 + .5), H * t); [b.tube([P(k, 0), P(k, .5), P(k, 1)], .11, 'oldlog', 6) for k in range(3)]; L = (0, .2, .4, .6, .8, 1)
    for i, t in enumerate(L): 
        for k in range(3): i and pole(b, P(k, t), P(k + 1, t), .05, 'oldlog', 5); i < 5 and pole(b, P(k, t + .01), P(k + 1, L[i + 1]), .04, 'oldlog', 4)
    b.box((0, 0, H * .86), (1.9, 1.9, .08), 'planks'); [pole(b, (sx * .9, sy * .9, H * .86), (sx * .9, sy * .9, H * .86 + 1.0), .04, 'oldlog', 4) for sx in (-1, 1) for sy in (-1, 1)]; [b.box((0, sy * .9, H * .86 + .95), (1.9, .05, .08), 'planks') for sy in (-1, 1)]; [b.box((sx * .9, 0, H * .86 + .95), (.05, 1.9, .08), 'planks') for sx in (-1, 1)]; pole(b, (0, 0, H), (0, 0, H + 1.8), .06, 'log', 5); b.box((0, 0, H + 1.5), (.7, .05, .7), 'planks')
    s.put(b, 'a', 'fixed', 'log', [box(P(k, .05)[0], P(k, .05)[1], .9, .16, .16, 1.0) for k in range(3)]); return s
def su_laavu():
    """A lean-to of poles and spruce bark: one side open."""
    s = Set('su_laavu'); b = MB(); [pole(b, (x, -.9, 0), (x, -.9, 1.75), .07, 'oldlog', 6) for x in (-1.6, 1.6)]; pole(b, (-1.9, -.9, 1.72), (1.9, -.9, 1.72), .07, 'oldlog', 6); q = random.Random(8)
    M = T(0, .25, .9, rx=-math.degrees(math.atan2(1.75, 2.35))); b.box((0, 0, 0), (3.7, 2.95, .1), 'turf', M=M); [pole(b, (x, -.95, 1.68), (x, 1.45, -.02), .06, 'log', 5) for x in np.linspace(-1.7, 1.7, 9)]; s.put(b, 'a', 'panel', 'wood', [mbox(M, (0, 0, 0), (1.85, 1.47, .07))], hp=140); return s
ALL = [su_kapula, su_pitkos, su_silta, su_rata, su_tukit, su_telit, su_veturi, su_halssi, su_tervas, su_tervatynnyrit, su_keha, su_torni, su_laavu]
def whole(f):
    """Parts nobody can bump into still need a place in the list of solid parts."""
    def g():
        s = f()
        for p in s.pieces.values():
            if not p['boxes']: p['boxes'] = [box(0, 0, 1.0, .1, .1, .1)]; p['ghost'] = True
        return s
    g.__name__ = f.__name__; return g
if __name__ == '__main__': main('suo44', [whole(f) for f in ALL])
