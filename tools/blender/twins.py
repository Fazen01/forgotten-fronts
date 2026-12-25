"""Finds surfaces that lie in the same place and look the same way: the graphics chip cannot tell which is in front, so they flicker when the camera moves.
   python tools/blender/twins.py [model ...]            all models in public/assets/models by default; prints pairs one can see, largest first"""
import sys, glob, json, struct, gzip, os
import numpy as np
DIR = 'public/assets/models/'
def read(f):
    b = open(f, 'rb').read(); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b; n = struct.unpack('<I', b[4:8])[0]; return json.loads(b[8:8 + n]), b, 8 + n
def tris(j, b, o, s, state=1):
    """state 1: the house as it stands; 2: with every wall damaged. Pieces with only one look have state 0."""
    P, M, W = [], [], []
    for m in s['meshes']:
        if m['set'] == 'glass': continue
        n = m['verts']; pos = np.frombuffer(b, '<i2', n * 3, o + m['p']).reshape(-1, 3) / 1000.; surf = np.frombuffer(b, 'u1', n * 4, o + m['s']).reshape(-1, 4); x = np.frombuffer(b, '<u4' if m['big'] else '<u2', m['count'], o + m['x'])
        for p, st, a, c in m['ranges']:
            if st not in (0, state) or s['pieces'][p]['kind'] == 'rubble': continue
            t = x[a:a + c].reshape(-1, 3); P.append(pos[t]); M.append(surf[t[:, 0], 0]); W.append(np.full(len(t), p))
    return (np.concatenate(P), np.concatenate(M), np.concatenate(W)) if P else (np.zeros((0, 3, 3)),) * 3
def clip(a, b):
    """Area two flat triangles share."""
    def side(p, q, r): return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    if side(*b) < 0: b = b[::-1]
    out = [tuple(v) for v in a]
    for i in range(3):
        p, q = b[i], b[(i + 1) % 3]; src, out = out, []
        for k in range(len(src)):
            u, v = src[k], src[(k + 1) % len(src)]; du, dv = side(p, q, u), side(p, q, v)
            if du >= 0: out.append(u)
            if (du > 0) != (dv > 0) and du != dv: t = du / (du - dv); out.append((u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t))
        if len(out) < 3: return 0, None
    A = sum(out[i][0] * out[(i + 1) % len(out)][1] - out[(i + 1) % len(out)][0] * out[i][1] for i in range(len(out))) / 2; return abs(A), np.mean(out, 0)
def near(Q, n, tol, size=.4):
    """Pairs of triangles that face the same way and come to within tol of the same plane in the same corner of the house: a box of 40 cm at a time."""
    lo, hi = np.floor((Q.min(1) - .003) / size).astype(np.int64), np.floor((Q.max(1) + .003) / size).astype(np.int64); span = hi - lo + 1; many = span.prod(1); who = np.repeat(np.arange(len(Q)), many); k = np.arange(len(who)) - np.repeat(np.cumsum(many) - many, many); sp = span[who]
    cell = lo[who] + np.column_stack([k // (sp[:, 1] * sp[:, 2]), k // sp[:, 2] % sp[:, 1], k % sp[:, 2]]); off = np.einsum('ij,ij->i', n[who], Q[who, 0] - (cell + .5) * size); ok = np.abs(off) < size * .87 + .003; who, cell, off = who[ok], cell[ok], off[ok]
    out = []; N = len(Q)
    for ax in range(3):  # a slanted face is looked at along each way it leans clearly
        for sg in (-1, 1):
            t = n[who, ax] * sg > .5; w, c, o = who[t], cell[t], off[t]
            if not len(w): continue
            key = ((c[:, 0] + 512) * 1024 + c[:, 1] + 512) * 1024 + c[:, 2] + 512  # sorted by box, then by depth in it
            r = np.lexsort((o, key)); w, o, key = w[r], o[r], key[r]; pos = o + (np.unique(key, return_inverse=True)[1]) * size * 8; end = np.searchsorted(pos, pos + tol * 2 + .003, 'right'); cnt = end - np.arange(len(pos)) - 1; a = np.repeat(np.arange(len(pos)), cnt); b = a + 1 + np.arange(len(a)) - np.repeat(np.cumsum(cnt) - cnt, cnt); a, b = w[a], w[b]; g = a != b; a, b = a[g], b[g]; g = np.einsum('ij,ij->i', n[a], n[b]) > .999; out.append(np.unique(np.minimum(a, b)[g] * N + np.maximum(a, b)[g]))
    p = np.unique(np.concatenate(out)) if out else np.zeros(0, np.int64); return np.column_stack([p // N, p % N])
def twins(P, M, W, tol=.0013, least=4e-4, every=False):
    e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; N = np.cross(e1, e2); A = np.linalg.norm(N, axis=1); ok = A > least; idx = np.nonzero(ok)[0]; n = N[idx] / A[idx, None]; Q = P[idx]; d = np.einsum('ij,ij->i', n, Q[:, 0])
    pairs = near(Q, n, max(tol, .001))
    if not every and len(pairs): pairs = pairs[M[idx[pairs[:, 0]]] != M[idx[pairs[:, 1]]]]
    if not len(pairs): return []
    i, j = pairs.T; lo, hi = Q.min(1), Q.max(1); k = np.all((np.minimum(hi[i], hi[j]) - np.maximum(lo[i], lo[j])) > -1e-6, axis=1); i, j = i[k], j[k]
    big = A[idx][i] >= A[idx][j]; i, j = np.where(big, i, j), np.where(big, j, i); off = np.abs(np.einsum('ij,ikj->ik', n[i], Q[j] - Q[i][:, :1])).max(1); k = off < tol; i, j = i[k], j[k]
    if not len(i): return []
    u = np.cross(n[i], np.where(np.abs(n[i][:, 1:2]) < .9, [[0, 1, 0]], [[1, 0, 0]])); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(n[i], u); two = lambda T: np.stack([np.einsum('ikj,ij->ik', T, u), np.einsum('ikj,ij->ik', T, v)], 2); a, b = two(Q[i]), two(Q[j]); keep = np.ones(len(i), bool)
    for T in (a, b):
        for q in range(3):
            e = T[:, (q + 1) % 3] - T[:, q]; ax = np.stack([-e[:, 1], e[:, 0]], 1); ax /= np.linalg.norm(ax, axis=1)[:, None] + 1e-12; pa, pb = np.einsum('ikj,ij->ik', a, ax), np.einsum('ikj,ij->ik', b, ax); keep &= np.minimum(pa.max(1), pb.max(1)) - np.maximum(pa.min(1), pb.min(1)) > .004
    out = []
    for q in np.nonzero(keep)[0]:
        S, c = clip(a[q], b[q])
        if S > least: p3 = u[q] * c[0] + v[q] * c[1] + n[i[q]] * d[i[q]]; out.append((S, idx[i[q]], idx[j[q]], p3, n[i[q]]))
    return out
def seen(P, p, n, far=1.2):
    """Is there room in front of this spot, so that somebody could look at it?"""
    t = np.cross(n, [0, 1, 0] if abs(n[1]) < .9 else [1, 0, 0]); t /= np.linalg.norm(t); s = np.cross(n, t); o = p + n * .004; e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; free = 0
    for k in range(9):
        a = k * 2.399; r = .9 * (k / 9) ** .5; D = n * (1 - r * r) ** .5 + (t * np.cos(a) + s * np.sin(a)) * r; h = np.cross(D, e2); det = np.einsum('ij,ij->i', e1, h); g = np.abs(det) > 1e-10; f = np.where(g, 1 / np.where(g, det, 1), 0); w = o - P[:, 0]; U = f * np.einsum('ij,ij->i', w, h); q = np.cross(w, e1); V = f * (q @ D); T = f * np.einsum('ij,ij->i', e2, q); free += not np.any(g & (U >= 0) & (V >= 0) & (U + V <= 1) & (T > .001) & (T < far))
    return free >= 2
def check(f, every=False):
    j, b, o = read(f); found = []
    for s, state in [(s, q) for s in j['structures'] for q in (1, 2)]:
        if state == 2 and not any(r[1] == 2 for m in s['meshes'] for r in m['ranges']): continue
        P, M, W = tris(j, b, o, s, state); by = {}
        if not len(P): continue
        for S, a, c, p, n in twins(P, M, W, every=every):
            k = tuple(sorted(((s['pieces'][W[a]]['id'], j['mats'][M[a]]), (s['pieces'][W[c]]['id'], j['mats'][M[c]])))); by.setdefault(k, []).append((S, p, n))
        for k, l in by.items():
            l.sort(key=lambda q: -q[0]); some = l[:4] + l[4::max(1, len(l) // 5)][:5]; vis = [q for q in some if seen(P, q[1], q[2])]
            if not vis: continue
            tot = sum(q[0] for q in l) * len(vis) / len(some); found.append((tot, k[0][1] != k[1][1], s['name'] + ('' if state == 1 else ' HURT'), k, len(l), np.round(vis[0][1], 2).tolist(), np.round(vis[0][2], 2).tolist()))
    return sorted(found, key=lambda q: -q[0])
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    every = '--all' in sys.argv; args = [a for a in sys.argv[1:] if a[:2] != '--']  # --all: also two surfaces of the same material, which hardly show
    names = args or [os.path.basename(f)[:-4] for f in sorted(glob.glob(DIR + '*.ffm'))]; files = [DIR + n + '.ffm' for n in names]; total = 0
    with ProcessPoolExecutor(6) as ex:
        for n, l in zip(names, ex.map(check, files, [every] * len(files))):
            for tot, other, s, k, c, p, d in l:
                if tot < (.004 if other else .03): continue
                total += 1; print(f"{n:16s} {s:14s} {tot * 1e4:7.0f} cm2 {'DIFFERENT' if other else 'same     '} {k[0][0]}/{k[0][1]} + {k[1][0]}/{k[1][1]}  x{c}  at {p} facing {d}")
    print(total, 'pairs')
