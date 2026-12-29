"""How the ways of the bog map are used in battles: python3 tools/map/suosaaret_ways.py <ground file> <battle json ...>: share of all steps, and how many fell there."""
import sys, json, math, numpy as np
P = json.load(open(sys.argv[1] + '_plan.json')); T = []; D = []
for f in sys.argv[2:]: d = json.load(open(f)); T += [t[:2] for t in d['track']]; D += [t[:2] for t in d['dead']]
T = np.array(T); D = np.array(D)
def dist(A, l):
    d = np.full(len(A), 1e9)
    for (a, b), (c, e) in zip([q[:2] for q in l], [q[:2] for q in l[1:]]): L = (c - a) ** 2 + (e - b) ** 2; u = np.clip(((A[:, 0] - a) * (c - a) + (A[:, 1] - b) * (e - b)) / L, 0, 1); d = np.minimum(d, np.hypot(A[:, 0] - a - u * (c - a), A[:, 1] - b - u * (e - b)))
    return d
def kinds(A):
    out = np.full(len(A), 'bog middle', object); out[A[:, 1] < -14] = 'bog north road side'; out[A[:, 1] < -72] = 'bog far north'; out[A[:, 1] > 26] = 'bog south'; out[A[:, 1] > 84] = 'bog far south'
    out[np.min([dist(A, l) for l in P['boards']], 0) < 1.1] = 'boards'; out[np.min([dist(A, l) for l in P['ditches']], 0) < 1.8] = 'ditches'; out[dist(A, P['tram']) < 3.4] = 'tramway'; out[dist(A, P['road']) < 3] = 'log road'; out[dist(A, P['brook']) < 3.4] = 'brook'
    for i in P['isles']: out[np.hypot((A[:, 0] - i['x']) / i['a'], (A[:, 1] - i['z']) / i['b']) < 1] = 'island ' + i['id']
    out[np.abs(A[:, 0]) > 165] = 'camps'; return out
t, d = kinds(T), kinds(D); print(len(T), 'steps'); print('; '.join(f'{k} {100 * np.mean(t == k):.1f} % ({np.sum(d == k)} fell)' for k in sorted(set(t), key=lambda k: -np.sum(t == k))))
