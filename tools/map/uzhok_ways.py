"""How the three shelves of the pass and the ways between them are used in battles: python3 tools/map/uzhok_ways.py <ground file> <battle json ...>: share of all steps, how many fell there, and how often each way up or down was used."""
import sys, json, math, numpy as np
P = json.load(open(sys.argv[1] + '_plan.json')); T = []; D = []
for f in sys.argv[2:]: d = json.load(open(f)); T += [t[:2] for t in d['track']]; D += [t[:2] for t in d['dead']]
T = np.array(T); D = np.array(D)
def at(l, x): return np.interp(x, [p[0] for p in l], [p[1] for p in l])
def dist(A, l):
    d = np.full(len(A), 1e9)
    for (a, b), (c, e) in zip([q[:2] for q in l], [q[:2] for q in l[1:]]): L = (c - a) ** 2 + (e - b) ** 2; u = np.clip(((A[:, 0] - a) * (c - a) + (A[:, 1] - b) * (e - b)) / L, 0, 1); d = np.minimum(d, np.hypot(A[:, 0] - a - u * (c - a), A[:, 1] - b - u * (e - b)))
    return d
def kinds(A):
    x, z = A[:, 0], A[:, 1]; out = np.full(len(A), 'river shelf', object); out[z > 44] = 'river'; out[z > at([[-206,68],[-164,60],[-124,55],[-84,60],[-46,66],[-8,60],[28,55],[66,61],[102,65],[138,58],[206,64]], x)] = 'meadow over the river'; mid = (z < at(P['railLip'], x) + 3) & (z > at(P['railBack'], x) - 2); out[mid] = 'railway shelf'; out[z < at(P['roadLip'], x) + 3] = 'road shelf'; out[(np.abs(x - 10) < 16) & (z > -64) & (z < 6)] = 'side valley'
    out[(np.abs(x - 67) < 23) & (z > -34) & (z < 0)] = 'spur and tunnel'; out[(np.abs(x - 128) < 19) & (np.abs(z - at(P['rail'], x)) < 5)] = 'gallery'
    for r in P['rungs']: out[dist(A, r['pts']) < r['half'] + .6] = 'WAY ' + r['id']
    out[np.abs(x) > 165] = 'camps'; return out
t, d = kinds(T), kinds(D); print(len(T), 'steps'); print('; '.join(f'{k} {100 * np.mean(t == k):.1f} % ({np.sum(d == k)} fell)' for k in sorted(set(t), key=lambda k: -np.sum(t == k))))
