"""Like twins.py, but between neighbours: finds surfaces of two different houses of a map that lie in the same place and would flicker.
   python tools/blender/streets.py places.json [fix]
   places.json = what the game says stands where: JSON.stringify(ff.broken.structures.map((s) => [s.def.name, s.at.x, s.at.y, s.at.z, s.yaw, [s.rot.x, s.rot.y, s.rot.z, s.rot.w]]))
   The game keeps neighbours apart in Destruction.aside (city only); fix = try such steps on places that have none yet."""
import sys, json, glob, numpy as np
import twins as T
FIX = len(sys.argv) > 2; STEP = np.array([.005, .005, .007]); many = {}
place = json.load(open(sys.argv[1])); lib = {}
for f in sorted(glob.glob(T.DIR + '*.ffm'), key=lambda f: f.endswith('_s.ffm')):
    j, b, o = T.read(f)
    for s in j['structures']: lib[s['name']] = (j, b, o, s)
def rot(q, P):
    x, y, z, w = q; R = np.array([[1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y)], [2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x)], [2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)]]); return P @ R.T
cache = {}; L = []; miss = set()
for n, x, y, z, yaw, q in place:
    if n not in lib: miss.add(n); continue
    if n not in cache: j, b, o, s = lib[n]; cache[n] = T.tris(j, b, o, s, 1)
    P, M, W = cache[n]
    if not len(P): continue
    Q = rot(q, P) + [x, y, z]; l, h = Q.min((0, 1)), Q.max((0, 1)); c = 0
    if FIX and abs(q[0]) + abs(q[2]) < 1e-6 and not n.startswith('trench'):
        used = {e[7] for e in L if np.all(np.minimum(h, e[5]) - np.maximum(l, e[4]) > -.02)}; c = next((k for k in range(5) if k not in used), 0); many[c] = many.get(c, 0) + 1; Q = Q + STEP * [0, 1, -1, 2, -2][c]
    L.append((n, Q, M, W, l, h, (x, z), c))
print(len(L), 'placed; not found:', miss, many)
lo = np.array([l[4] for l in L]); hi = np.array([l[5] for l in L]); found = {}
for i in range(len(L)):
    for k in np.nonzero(np.all((np.minimum(hi[i], hi) - np.maximum(lo[i], lo)) > -.003, axis=1))[0]:
        if k <= i: continue
        a, b = L[i], L[k]; l, h = np.maximum(lo[i], lo[k]) - .01, np.minimum(hi[i], hi[k]) + .01; pa = np.all((a[1].max(1) >= l) & (a[1].min(1) <= h), axis=1); pb = np.all((b[1].max(1) >= l) & (b[1].min(1) <= h), axis=1)
        if not pa.any() or not pb.any(): continue
        P = np.concatenate([a[1][pa], b[1][pb]]); c0 = np.array([a[6][0], 0, a[6][1]]); W = np.concatenate([np.zeros(pa.sum(), int), np.ones(pb.sum(), int)]); M = W; idx = np.concatenate([np.nonzero(pa)[0], np.nonzero(pb)[0]])
        r = T.twins(P - c0, M, W, tol=.0026, least=4e-4)
        for S, u, v, p, n in r:
            if not T.seen(P - c0, p, n): continue
            def nm(t): q = a if W[t] == 0 else b; j, _, _, s = lib[q[0]]; e = idx[t]; return q[0] + ':' + s['pieces'][q[3][e]]['id'] + '/' + j['mats'][q[2][e]]
            key = (i, k); found.setdefault(key, []).append((S, nm(u), nm(v), np.round(p + c0, 2).tolist(), np.round(n, 1).tolist()))
tot = 0
for (i, k), l in sorted(found.items(), key=lambda q: -sum(r[0] for r in q[1])):
    l.sort(key=lambda r: -r[0]); s = sum(r[0] for r in l); tot += s; print(f'{s:.3f} m2 x{len(l)}', L[i][0], '|', L[k][0], l[0][1:], l[1][1:3] if len(l) > 1 else '')
print('pairs of houses:', len(found), 'area', round(tot, 2))
