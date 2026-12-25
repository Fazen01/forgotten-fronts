"""Pushes one of two surfaces that lie in the same place 4 mm back, so that they do not flicker (see twins.py). Changes the finished model files; adds no triangles.
   python tools/blender/apart.py [model ...]           run by build.sh after each build"""
import sys, glob, os
import numpy as np
import twins as T
# Whatever comes first here stays in front; a surface not named here gives way to one that is.
FRONT = ['snowcap', 'turf', 'whitel', 'white', 'trimstone', 'greentrim', 'steel', 'iron', 'wood', 'floor', 'parquet', 'checker', 'planks']
STEP, MOST = 4, 12  # mm: one push, and how far a corner may end up from where it was
def meshes(j, b, o, s, state):
    """Every triangle of the house as it stands (state 1) or damaged (2), with the place of its corners in the file."""
    P, C, M, W, K, L = [], [], [], [], [], []
    for mi, m in enumerate(s['meshes']):
        if m['set'] == 'glass': continue
        n = m['verts']; pos = np.frombuffer(b, '<i2', n * 3, o + m['p']).reshape(-1, 3); surf = np.frombuffer(b, 'u1', n * 4, o + m['s']).reshape(-1, 4); x = np.frombuffer(b, '<u4' if m['big'] else '<u2', m['count'], o + m['x'])
        for p, st, a, c in m['ranges']:
            if st not in (0, state) or s['pieces'][p]['kind'] == 'rubble': continue
            t = x[a:a + c].reshape(-1, 3).astype(np.int64); P.append(pos[t] / 1000.); C.append(t); M.append(surf[t[:, 0], 0]); L.append(surf[t, 1].astype(float).mean(1)); W.append(np.full(len(t), p)); K.append(np.full(len(t), mi))
    return [np.concatenate(q) for q in (P, C, M, W, K, L)] if P else None
def loser(j, s, P, M, W, a, c):
    """Which of two triangles gives way."""
    n = np.cross(P[a][1] - P[a][0], P[a][2] - P[a][0]); d = (n / np.linalg.norm(n)) @ (P[c].mean(0) - P[a][0])
    if abs(d) > .0008: return a if d > 0 else c  # nearly in the same place: the one behind goes further back
    ia, ic = s['pieces'][W[a]]['id'], s['pieces'][W[c]]['id']
    if (ia == 'base') != (ic == 'base'): return a if ia == 'base' else c
    ra, rc = [FRONT.index(j['mats'][M[q]]) if j['mats'][M[q]] in FRONT else 99 for q in (a, c)]
    if ra != rc: return a if ra > rc else c
    return a  # twins() names the larger one first
def joined(P, M, W, a, c):
    """Two triangles of one surface that share a corner would move together."""
    return M[a] == M[c] and W[a] == W[c] and np.abs(P[a][:, None] - P[c][None]).sum(2).min() < .0005
def one(f):
    j, b, o = T.read(f); first = b; b = bytearray(b); moved = 0; left = 0
    for s, state in [(s, q) for s in j['structures'] for q in (1, 2, 1)]:  # once more at the end: what moved for the damaged one also moved for the whole one
        for turn in range(5):
            got = meshes(j, bytes(b), o, s, state)
            if not got: break
            P, C, M, W, K, L = got; found = [q for q in T.twins(P, M, W, tol=.0026, least=6e-4, every=True) if not joined(P, M, W, q[1], q[2])]
            if not found: break
            if turn == 4: left += len(found); break
            push = {}  # a corner of one material in one piece -> where it goes
            for S, a, c, p, n in found:
                q = loser(j, s, P, M, W, a, c); nq = np.cross(P[q][1] - P[q][0], P[q][2] - P[q][0]); nq /= np.linalg.norm(nq); d = tuple(np.round(nq, 1) + 0.)
                for k in range(3): push.setdefault((K[q], W[q], M[q], *np.rint(P[q][k] * 1000).astype(int)), {})[d] = nq
            some = {(k[0], k[1], k[2]) for k in push}; code = K * 10 ** 8 + W * 1000 + M.astype(np.int64); hit = np.isin(code, [a * 10 ** 8 + c * 1000 + int(e) for a, c, e in some])
            for mi, m in enumerate(s['meshes']):
                if m['set'] == 'glass' or not (hit & (K == mi)).any(): continue
                at = o + m['p']; pos = np.frombuffer(bytes(b[at:at + m['verts'] * 6]), '<i2').reshape(-1, 3).copy(); old = pos.copy(); was = np.frombuffer(first[at:at + m['verts'] * 6], '<i2').reshape(-1, 3).astype(int); done = set()
                for t in np.nonzero(hit & (K == mi))[0]:
                    for k in range(3):
                        v = C[t][k]
                        if v in done: continue
                        g = push.get((mi, W[t], M[t], *old[v]))
                        if g: pos[v] = np.clip(old[v] - np.rint(sum(g.values()) * STEP).astype(int), was[v] - MOST, was[v] + MOST); done.add(v)
                moved += len(done); b[at:at + m['verts'] * 6] = pos.astype('<i2').tobytes()
    if moved: open(f + '.part', 'wb').write(b); os.replace(f + '.part', f)  # never half a file
    return moved, left
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    names = sys.argv[1:] or [os.path.basename(f)[:-4] for f in sorted(glob.glob(T.DIR + '*.ffm'))]
    with ProcessPoolExecutor(6) as ex:
        for n, (m, l) in zip(names, ex.map(one, [T.DIR + n + '.ffm' for n in names])):
            if m or l: print(f'APART {n}: moved {m} corners, {l} pairs left')
