"""Turns surfaces the right way out in the finished model files and works out their shade anew. A surface that looks inwards is not drawn: one sees through it, or its dark back.
   blender -b --factory-startup -P tools/blender/faces.py -- [model ...]            run by build.sh after each build; only says what it finds with FF_LOOK=1
Only bodies that are closed all round can be told apart this way; an open sheet (cloth, a front of stone) has to be right in its own script. Doing it twice changes nothing."""
import sys, os, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from kit import BVHTree, V, DIRS, UPS, CONE
import twins as T
def bodies(tri):
    """For each triangle the connected body it belongs to, corners at the same place counting as one."""
    _, inv = np.unique(np.rint(tri.reshape(-1, 3) * 1000).astype(np.int64), axis=0, return_inverse=True); v = inv.reshape(-1, 3); up = np.arange(v.max() + 1)
    def top(a):
        while up[a] != a: up[a] = up[up[a]]; a = up[a]
        return a
    for a, b, c in v: up[top(b)] = top(a); up[top(c)] = top(a)
    return np.array([top(a) for a in v[:, 0]]), v
def wrong(tri):
    """Which triangles of one surface of one piece look the wrong way."""
    out = np.zeros(len(tri), bool); who, v = bodies(tri)
    for g in np.unique(who):
        m = who == g; w, q = tri[m], v[m]; e = np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 0]]]); e = e[e[:, 0] != e[:, 1]]; there, back = e[:, 0] * 10 ** 7 + e[:, 1], e[:, 1] * 10 ** 7 + e[:, 0]
        if len(e) and np.isin(there, back).all():
            c = w.reshape(-1, 3).mean(0); vol = np.einsum('ij,ij->i', w[:, 0] - c, np.cross(w[:, 1] - c, w[:, 2] - c)).sum() / 6; area = np.linalg.norm(np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]), axis=1).sum() / 2; out[m] = vol < -1e-7 and area > .004
    return out
def shade(tree, lamps, p, n):
    """Light at a corner, as Set.bake in kit.py works it out."""
    p = p + n * .014; occ = w = 0
    for d in DIRS:
        k = n.dot(d)
        if k < .2: continue
        w += k; h = tree.ray_cast(p, d, 1.2)[3]
        if h is not None: occ += k * (1 - h / 1.2) ** .8
    op = sum(tree.ray_cast(p, d, 25)[0] is None for d in UPS) / len(UPS); sh = (1 - .8 * occ / max(w, .01)) * (.48 + .52 * min(1, op * 1.5)); la = 0
    for l in lamps:
        q = l - p; D = q.length
        if .16 < D < 7 and tree.ray_cast(p, q / D, D - .16)[0] is None: la += (max(0, n.dot(q) / D) * .85 + .15) * 1.25 / (1 + (D / 1.5) ** 2)
    return sh, min(1, la)
def one(f, look=False):
    j, b, o = T.read(f); b = bytearray(b); said = []
    for s in j['structures']:
        turned = []; every = [[], []]; n0 = 0
        for m in s['meshes']:
            if m['set'] == 'glass': continue
            n = m['verts']; ty = '<u4' if m['big'] else '<u2'; size = 4 if m['big'] else 2; pos = np.frombuffer(bytes(b[o + m['p']:o + m['p'] + n * 6]), '<i2').reshape(-1, 3) / 1000.; surf = np.frombuffer(bytes(b[o + m['s']:o + m['s'] + n * 4]), 'u1').reshape(-1, 4).copy(); nor = np.frombuffer(bytes(b[o + m['n']:o + m['n'] + n * 4]), 'i1').reshape(-1, 4).copy(); x = np.frombuffer(bytes(b[o + m['x']:o + m['x'] + m['count'] * size]), ty).copy(); hit = np.zeros(n, bool); keep = np.zeros(n, bool)
            for p, st, a, c in m['ranges']:
                t = x[a:a + c].reshape(-1, 3).astype(np.int64); bad = np.zeros(len(t), bool); kind = s['pieces'][p]['kind']
                if kind != 'rubble':
                    for k in np.unique(surf[t[:, 0], 0]):
                        q = surf[t[:, 0], 0] == k; w = wrong(pos[t[q]]); bad[np.nonzero(q)[0][w]] = True
                        if w.any(): said.append(f"{s['name']}: {s['pieces'][p]['id']}/{j['mats'][k]} {int(w.sum())}")
                hit[t[bad].ravel()] = True; keep[t[~bad].ravel()] = True; t[bad] = t[bad][:, ::-1]; x[a:a + c] = t.ravel().astype(ty)
                if st != 2 and kind not in ('rubble', 'window', 'door', 'glass'): every[1].append(t + n0)
            every[0].append(pos); n0 += n
            if (hit & keep).any(): said.append(f"{s['name']}: {int((hit & keep).sum())} corners shared with a surface that is right")
            hit &= ~keep; turned.append((m, pos, surf, nor, x, hit, ty))
        if look or not any(q[5].any() for q in turned): continue
        if not every[1]: continue  # nothing in it but looks
        co = np.concatenate(every[0]); fl = 60; g = len(co); tree = BVHTree.FromPolygons([V(v) for v in np.stack([co[:, 0], -co[:, 2], co[:, 1]], 1).tolist()] + [V((-fl, -fl, 0)), V((fl, -fl, 0)), V((fl, fl, 0)), V((-fl, fl, 0))], [tuple(t) for t in np.concatenate(every[1]).tolist()] + [(g, g + 1, g + 2), (g, g + 2, g + 3)], all_triangles=True); lamps = [V((l[0], -l[2], l[1])) for l in s['marks'].get('lamp', [])]
        for m, pos, surf, nor, x, hit, ty in turned:
            for i in np.nonzero(hit)[0]:
                nor[i, :3] = -np.maximum(nor[i, :3], -127); nv = V((nor[i, 0], -nor[i, 2], nor[i, 1])).normalized(); sh, la = shade(tree, lamps, V((pos[i, 0], -pos[i, 2], pos[i, 1])), nv); surf[i, 1] = round(255 * max(0, min(1, sh)))
                if surf[i, 3] < 255 and lamps: surf[i, 3] = round(255 * la)
            for key, a in (('n', nor), ('s', surf), ('x', x)): q = a.tobytes(); b[o + m[key]:o + m[key] + len(q)] = q
    if said and not look: open(f + '.part', 'wb').write(b); os.replace(f + '.part', f)  # never half a file
    return said
if __name__ == '__main__':
    want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; look = bool(os.environ.get('FF_LOOK'))
    for n in want or [os.path.basename(f)[:-4] for f in sorted(glob.glob(T.DIR + '*.ffm'))]:
        try: said = one(T.DIR + n + '.ffm', look)
        except (UnicodeDecodeError, TypeError, KeyError): continue  # trees and other files of another kind
        if said: print(f'FACES {n}: ' + '; '.join(said))
