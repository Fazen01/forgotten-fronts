"""Finds parts of a model that hang in the air: nothing joins them to the rest or to the ground.
   python tools/blender/loose.py [model ...]           prints piece, surface, size, where, and how wide the gap is at least"""
import sys, glob, os
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import twins as T, apart as A
def dots(P, step):
    """Points spread over triangles, none further than step from the next, and which triangle each belongs to."""
    n = np.maximum(1, np.ceil(np.linalg.norm(P - np.roll(P, 1, 1), axis=2).max(1) / step)).astype(int); out, who = [], []
    for k in np.unique(n):
        t = np.nonzero(n == k)[0]; w = np.array([(i, j, k - i - j) for i in range(k + 1) for j in range(k + 1 - i)]) / k
        for c in range(0, len(t), max(1, 2000000 // len(w))): q = t[c:c + max(1, 2000000 // len(w))]; out.append(np.einsum('ab,tbc->tac', w, P[q]).reshape(-1, 3)); who.append(np.repeat(q, len(w)))
    return np.concatenate(out), np.concatenate(who)
def loose(P, step=.03):
    """Groups of triangles that touch neither the ground nor anything that stands on it. A gap of less than step does not count."""
    d, who = dots(P, step * .8); c = np.floor(d / step).astype(np.int64); c -= c.min(0) - 1; m = c.max(0) + 2; key = (c[:, 0] * m[1] + c[:, 1]) * m[2] + c[:, 2]; cell, at = np.unique(key, return_inverse=True); at = at.ravel()
    a, b = [at], [who + len(cell)]
    for i, j, k in [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) > (0, 0, 0)]: o = cell + (i * m[1] + j) * m[2] + k; s = np.minimum(np.searchsorted(cell, o), len(cell) - 1); h = cell[s] == o; a.append(np.nonzero(h)[0]); b.append(s[h])
    a, b = np.concatenate(a), np.concatenate(b); n = len(cell) + len(P); _, l = connected_components(coo_matrix((np.ones(len(a), 'i1'), (a, b)), shape=(n, n)), False); l = l[len(cell):]; low = {x for x in l[P[:, :, 1].min(1) < .12]}
    return [np.nonzero(l == g)[0] for g in np.unique(l) if g not in low]
def one(f, names=()):
    j, b, o = T.read(f); bad = 0
    for s in j['structures']:
        got = A.meshes(j, b, o, s, 1)
        if not got: continue
        P, C, M, W, K, L = got; area = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1).sum() / 2
        for g in loose(P, .03 if area < 900 else .06):
            q = P[g].reshape(-1, 3); lo, hi = q.min(0), q.max(0)
            if np.linalg.norm(hi - lo) < .05: continue
            rest = np.delete(P, g, 0).reshape(-1, 3); bad += 1; ids = sorted({s['pieces'][w]['id'] for w in W[g]}); mats = sorted({j['mats'][m] for m in M[g]}); print(f"{os.path.basename(f)} {s['name']}: {','.join(ids[:4])} {'/'.join(mats[:4])} {len(g)} triangles, size {np.round(hi - lo, 2)}, at {np.round((lo + hi) / 2, 2)}")
    return bad
if __name__ == '__main__':
    fs = [f'public/assets/models/{n}.ffm' for n in sys.argv[1:]] or sorted(glob.glob('public/assets/models/*.ffm')); 
    def safe(f):
        try: return one(f)
        except (TypeError, KeyError, UnicodeDecodeError, ValueError): print('cannot read', f); return 0
    n = sum(safe(f) for f in fs); print(n, 'loose parts in', len(fs), 'files')
