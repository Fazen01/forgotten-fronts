"""How the rooms, walls and ways of the salt works are used in battles: python3 tools/map/saline_ways.py <ground file> <battle json ...>: share of all steps and how many fell there; how often men crossed each wall, and where."""
import sys, json, math, numpy as np
P = json.load(open(sys.argv[1] + '_plan.json')); T = []; D = []
for f in sys.argv[2:]: d = json.load(open(f)); T += [[*t[:2], y] for t, y in zip(d['track'], d['yt'])]; D += [[*t[:2], y] for t, y in zip(d['dead'], d['yd'])]
print(len(T), 'steps'); U = {w['id']: w for w in P['walls']}
def off(w, x, z): c, s = math.cos(w['yaw']), math.sin(w['yaw']); a, b = x - w['x'], z - w['z']; return a * s + b * c, a * c - b * s
def kind(t):
    x, z, y = t[0], t[1], (t[2] if len(t) > 2 else 0)
    if abs(x) > 165: return 'camps'
    for k, w in U.items():
        l, a = off(w, x, z); L = len(w['row']) * 8
        if k == 'B' and 40 < l < 64 and abs(a) < 8 and y < 8.4: return 'breach'
        if 0 < l < L and y > 8 and abs(a) < 3.4: return f'top of {k}'
        if 0 < l < L and abs(a) < 1.6 and y < 3: return f'gate of {k}' if w['row'][int(l / 8)] == 'g' and abs(l % 8 - 4) < 1.8 else f'inside {k}'
        if 0 < l < L and abs(a) < 6 and y < 3 and w['row'][int(l / 8)] == 'g' and abs(l % 8 - 4) < 2: return f'gate of {k}'
    for k in ('wind', 'pump'):
        if math.hypot(x - P[k][0], z - P[k][1]) < 5.5: return k + ' tower'
    for p in P['pipes']:
        (a, b), (c, e) = p['from'], p['to']; q = (c - a) ** 2 + (e - b) ** 2; u = min(1, max(0, ((x - a) * (c - a) + (z - b) * (e - b)) / q)); d = math.hypot(x - a - u * (c - a), z - b - u * (e - b))
        if d < 1.6 and y > 8.5 and z > -95: return 'bridge ' + p['id']
    if y > 1 and z > -60 and x > 0 and math.hypot(x - 96, z + 12) < 16: return 'stair C'
    if z < -97: return 'upper street'
    if z < -68: return 'slope'
    if z > 77: return 'river walk'
    A, B, C = (off(U[k], x, z)[1] for k in 'ABC'); return 'west' if A < 0 else 'room 1' if B < 0 else 'room 2' if C < 0 else 'east'
t = [kind(q) for q in T]; d = [kind(q) for q in D]; n = len(t); from collections import Counter; a, b = Counter(t), Counter(d); print('; '.join(f'{k} {100 * v / n:.1f} % ({b[k]} fell)' for k, v in a.most_common()))
