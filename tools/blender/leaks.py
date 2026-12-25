"""Looks out from inside every building and lists places where daylight gets through that are neither window nor doorway.
Run: blender -b --factory-startup -P tools/blender/leaks.py -- [names]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import kit, houses, forts
NEW = {'talo': (15.6, 7.2, [2.0, 4.6]), 'aitta': (6.8, 4.0, [1.9, 4.2]), 'navetta': (17.2, 9, [1.8]), 'asema': (8.8, 8.8, [2.2, 6.0]), 'koulu': (18.6, 9.6, [2.2, 6.0]), 'makasiini': (12.4, 6.8, [2.6]), 'meijeri': (12.8, 8.4, [2.4]), 'mylly': (9.0, 7.6, [3.0, 5.8, 8.4]), 'paja': (6.6, 5.2, [1.6]), 'pirtti': (12.4, 7.0, [2.3, 5.6]), 'vesitorni': (5.5, 5.5, [1.8]), 'kellari': (2.6, 3.6, [1.6]), 'savusauna': (4.9, 4.4, [1.6]), 'huussi': (2.3, 2.1, [1.3]), 'torppa': (8.2, 5.4, [2.0, 4.2]), 'kauppa': (12, 8, [2.0, 5.2]), 'tsasouna': (10.6, 4.6, [2.2])}
TOWN = {'apteekki': (12.8, 10.2, [2.0, 5.8, 9.3]), 'kahvila': (11.6, 8.4, [2.0, 5.7]), 'pankki': (13.6, 11.4, [2.2, 6.3]), 'kino': (19.2, 10.2, [2.0, 5.7]), 'kirjapaino': (15.6, 9.4, [2.0, 6.1]), 'kerrostalo': (14.6, 10.0, [2.0, 5.2, 8.4]), 'porttitalo': (12.8, 8.0, [6.2]), 'kauppias': (11.4, 8.0, [2.0, 5.7]), 'halli': (25.2, 13.2, [2.0]), 'kellotorni': (5.4, 5.4, [2.0, 6.0, 9.8]), 'pyoreatorni': (14.4, 14.4, [2.0, 6.1]), 'tulli': (20.4, 9.8, [2.6, 6.5]), 'puutalo': (15.2, 9.0, [2.4, 5.8]), 'linnantorni': (22.0, 22.0, [6.5, 10.7])}; NEW.update(TOWN)
if any(a in TOWN for a in sys.argv): import viipuri as houses, linna as forts
elif any(a in NEW for a in sys.argv): import works44 as houses
SIZE = {'farmhouse': None, 'cabin': (7.2, 5.4), 'sauna': (4.4, 3.4), 'shop': None, 'church': None, 'korsu': (6.0, 4.0), 'bunker': (7.6, 5.6)}
want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; kit.reset()
for name in want or SIZE:
    s = (getattr(houses, name, None) or getattr(forts, name, None) or getattr(__import__('small44'), name))(); s = s[0] if isinstance(s, list) else s; v, f, snow = [], [], []; n = 0
    for r in s.recs:
        if r['state'] == 'hurt' or r['kind'] == 'rubble': continue
        v += [V(p) for p in r['co']]; f += [tuple(int(k) + n for k in t) for t in r['tri']]; n += len(r['co']) ; snow += [r['mat'][r['mi'][t[0]]].startswith('snow') for t in r['tri']]
    if name in NEW: W, D = NEW[name][:2]; X0, X1, Y0, Y1 = -W / 2, W / 2, -D / 2, D / 2
    elif SIZE.get(name): W, D = SIZE[name]; X0, X1, Y0, Y1 = -W / 2, W / 2, -D / 2, D / 2
    else: q = [b for p in s.pieces.values() if p['kind'] == 'wall' for b in p['boxes']]; X0, X1, Y0, Y1 = min(b[0] - b[3] for b in q), max(b[0] + b[3] for b in q), min(-b[2] - b[5] for b in q), max(-b[2] + b[5] for b in q)
    t = BVHTree.FromPolygons(v, f, all_triangles=True)
    def look(p, d):
        """First surface that faces the eye; seen from behind a surface is invisible in the game."""
        o = p.copy()
        for _ in range(40):
            h = t.ray_cast(o, d)
            if h[0] is None: return None
            if h[1].dot(d) < 0: return None if snow[h[2]] else h[0]
            o = h[0] + d * .002
        return None
    seen = Counter(); eyes = 0; nx, ny = max(2, round((X1 - X0) / 1.6)), max(2, round((Y1 - Y0) / 1.6)); up = NEW[name][2] if name in NEW else [2.0] if name not in ('shop', 'farmhouse') else [1.6, 4.9]
    for i in range(nx):
        for j in range(ny):
            for z in up:
                if name == 'farmhouse' and z > 4: continue
                p = V((X0 + (X1 - X0) * (i + .5) / nx, Y0 + (Y1 - Y0) * (j + .5) / ny, z)); a, b = t.ray_cast(p, V((0, 0, 1))), t.ray_cast(p, V((0, 0, -1)))
                if a[0] is None or b[0] is None or b[1].z < .5: continue
                eyes += 1; mine = Counter()
                for k in range(200):
                    for e in range(-62, 63, 2):
                        A, E = (k + (e % 5) * .2) * math.pi / 100, math.radians(e + .37 * (k % 5)); d = V((math.cos(A) * math.cos(E), math.sin(A) * math.cos(E), math.sin(E))); h = look(p, d)
                        if h is not None and X0 - .45 < h.x < X1 + .45 and Y0 - .45 < h.y < Y1 + .45: continue
                        T = min(((X1 if d.x > 0 else X0) - p.x) / d.x if abs(d.x) > 1e-6 else 1e9, ((Y1 if d.y > 0 else Y0) - p.y) / d.y if abs(d.y) > 1e-6 else 1e9); c = p + d * T
                        side = 'e' if abs(c.x - X1) < .01 else 'w' if abs(c.x - X0) < .01 else 'n' if abs(c.y - Y1) < .01 else 's'; mine[side, round(c.z / .1) / 10, round((c.y if side in 'ew' else c.x) / .5) / 2] += 1
                if sum(mine.values()) > 1900: eyes -= 1; continue  # standing outside, under a porch roof
                seen += mine
    rows = {}
    for (sd, z, u), c in seen.items(): rows.setdefault((sd, z), []).append((u, c))
    print(f'== {name}: {eyes} viewpoints, {sum(seen.values())} open rays')
    tall = Counter((sd, u) for (sd, z, u), c in seen.items() if c > 3); rows = {k: [(u, c) for u, c in l if tall[k[0], u] < 9] for k, l in rows.items()}  # what is open over nearly a metre is a doorway
    for sd in 'senw':  # big openings: all of these must be doorways
        for u in sorted({u for a, u in tall if a == sd and tall[a, u] >= 9}): zs = sorted(z for (a, z, w) in seen if a == sd and w == u); print(f'  {sd} OPEN at {u:g}: {zs[0]:.1f} to {zs[-1]:.1f}')
    for (sd, z), l in sorted(rows.items()):
        if sum(c for _, c in l) < 4: continue
        print(f'  {sd} height {z:5.1f}:', ' '.join(f'{u:g}({c})' for u, c in sorted(l)))
