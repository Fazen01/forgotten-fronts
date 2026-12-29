"""How well branches and bushes hide somebody: reads the real models and writes src/ai/leaves.json.
For every plant a table: rows = height (HZ metres each), columns = distance from the trunk (DR metres each),
value = how much of the view one metre of it takes away (1 / metre). Run it again after changing trees.py."""
import json, struct, numpy as np
from PIL import Image
DR, HZ, CUT = .25, .3, .42
def scan(model, picture, bare, solid=()):
    """solid: materials without holes, like snow on a bough."""
    raw = open(f'public/assets/models/{model}.glb', 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; g = json.loads(raw[20:20 + n]); data = raw[28 + n:]; img = np.asarray(Image.open(f'public/assets/textures/{picture}.webp').convert('RGBA'))[..., 3] / 255.; H, W = img.shape; R = np.random.default_rng(1); out = {}
    def get(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[a['componentType']]; k = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1}[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); return np.frombuffer(data, t, a['count'] * k, o).reshape(-1, k)
    for node in g['nodes']:
        name = node['name'].replace('_0', '')
        if name.endswith('_1') or 'mesh' not in node: continue
        for p in g['meshes'][node['mesh']]['primitives']:
            mat = g['materials'][p['material']]['name']
            if mat != 'foliage' and mat not in solid: continue
            P, uv, I = get(p['attributes']['POSITION']), get(p['attributes']['TEXCOORD_0']), get(p['indices']).reshape(-1, 3); A, B, C = (P[I[:, k]] for k in range(3)); ua, ub, uc = (uv[I[:, k]] for k in range(3)); N = np.cross(B - A, C - A); area = np.linalg.norm(N, axis=1) / 2; ok = area > 1e-6; A, B, C, ua, ub, uc, N, area = (q[ok] for q in (A, B, C, ua, ub, uc, N, area)); side = np.hypot(N[:, 0], N[:, 2]) / (2 * area) * 2 / np.pi  # how broad it looks from the side, on average
            cnt = np.maximum(4, (area * 4000).astype(int)); T = np.repeat(np.arange(len(area)), cnt); s, t = R.random(len(T)), R.random(len(T)); f = s + t > 1; s[f], t[f] = 1 - s[f], 1 - t[f]; q = A[T] + (B - A)[T] * s[:, None] + (C - A)[T] * t[:, None]; w = ua[T] + (ub - ua)[T] * s[:, None] + (uc - ua)[T] * t[:, None]; seen = img[(np.clip(w[:, 1], 0, .9999) * H).astype(int), (np.clip(w[:, 0], 0, .9999) * W).astype(int)] > CUT; seen |= mat in solid; q, wt = q[seen], (area / cnt * side)[T][seen]
            r = np.hypot(q[:, 0], q[:, 2]); nr, nz = int(np.ceil(np.quantile(r, .985) / DR)), int(np.ceil(q[:, 1].max() / HZ)); m = np.zeros((nz, nr)); ir, iz = (r / DR).astype(int), np.floor(q[:, 1] / HZ).astype(int); k = (ir < nr) & (iz >= 0) & (iz < nz); np.add.at(m, (iz[k], ir[k]), wt[k]); rings = np.pi * ((np.arange(nr) + 1) ** 2 - np.arange(nr) ** 2) * DR * DR * HZ; tab = [[round(float(x), 2) for x in row] for row in m / rings]; old = out.get(name, []); wide = max([len(r) for r in old + tab]); at = lambda a, i, k: a[i][k] if i < len(a) and k < len(a[i]) else 0.0; out[name] = [[round(at(old, i, k) + at(tab, i, k), 2) for k in range(wide)] for i in range(max(len(old), len(tab)))] if old else tab
    return out
SKIP = ('wallroot', 'litter', 'cabbage', 'sprout', 'liana', 'roots', 'log', 'twigs', 'boughs', 'plate', 'stump', 'ivy')  # flat on the ground, or only strings
def jungle(file='jungle', seed=2):
    """The tropical plants have their own file (tools/gen/jungle_trees.py), and so has the forest of the Eifel (forest_trees.py). Up in the crowns the table is coarser: every number there is rounded more."""
    raw = open(f'public/assets/models/{file}.ffm', 'rb').read(); n = struct.unpack('<I', raw[4:8])[0]; heads = json.loads(raw[8:8 + n]); base = (8 + n + 3) & ~3; img = np.asarray(Image.open(f'public/assets/textures/{file}.webp').convert('RGBA'))[::-1, :, 3] / 255.  # places in these pictures are counted from below
    H, W = img.shape; R = np.random.default_rng(seed); out = {}
    for h in heads:
        if h['n'].startswith(SKIP): continue
        Q, WT = [], []
        for p in h['lods'][0]:
            if p['m'] != 'leaf': continue
            P = np.frombuffer(raw, np.int16, p['v'] * 4, base + p['p']).reshape(-1, 4)[:, :3] / 32767. * p['k']; uv = np.frombuffer(raw, np.uint16, p['v'] * 2, base + p['t']).reshape(-1, 2) / 65535. * p['u']; I = np.frombuffer(raw, np.uint16, p['i'], base + p['x']).reshape(-1, 3); A, B, C = (P[I[:, k]] for k in range(3)); ua, ub, uc = (uv[I[:, k]] for k in range(3)); N = np.cross(B - A, C - A); area = np.linalg.norm(N, axis=1) / 2; ok = area > 1e-6; A, B, C, ua, ub, uc, N, area = (q[ok] for q in (A, B, C, ua, ub, uc, N, area)); side = np.hypot(N[:, 0], N[:, 2]) / (2 * area) * 2 / np.pi
            cnt = np.clip((area * 3000).astype(int), 6, 4000); T = np.repeat(np.arange(len(area)), cnt); s, t = R.random(len(T)), R.random(len(T)); f = s + t > 1; s[f], t[f] = 1 - s[f], 1 - t[f]; q = A[T] + (B - A)[T] * s[:, None] + (C - A)[T] * t[:, None]; w = ua[T] + (ub - ua)[T] * s[:, None] + (uc - ua)[T] * t[:, None]; seen = img[(np.clip(w[:, 1], 0, .9999) * H).astype(int), (np.clip(w[:, 0], 0, .9999) * W).astype(int)] > CUT; Q.append(q[seen]); WT.append((area / cnt * side)[T][seen])
        if not Q: continue
        q, wt = np.concatenate(Q), np.concatenate(WT); r = np.hypot(q[:, 0], q[:, 2]); nr, nz = int(np.ceil(np.quantile(r, .985) / DR)), int(np.ceil(np.quantile(q[:, 1], .998) / HZ)); m = np.zeros((nz, nr)); ir, iz = (r / DR).astype(int), np.floor(q[:, 1] / HZ).astype(int); k = (ir < nr) & (iz >= 0) & (iz < nz); np.add.at(m, (iz[k], ir[k]), wt[k]); m /= np.pi * ((np.arange(nr) + 1) ** 2 - np.arange(nr) ** 2) * DR * DR * HZ
        out[h['n']] = [[round(float(x), 2) if x >= .015 else 0 for x in row] for row in m]
    return out
t = {'dr': DR, 'hz': HZ, 'winter': scan('nature', 'foliage', True), 'summer': scan('nature_s', 'foliage_s', False), 'tropic': jungle(), 'woods': jungle('forest', 3), 'grove': jungle('summer', 4), 'hills': jungle('hills', 5), 'oasis': jungle('oasis', 6), 'polder': jungle('polder', 7), 'monsoon': jungle('monsoon', 7), 'autumn': jungle('autumn', 5), 'apuan': jungle('apuan', 8), 'veertree': jungle('veertree', 8), 'provence': jungle('provence', 9)}
t['winter'].update(scan('nature_t', 'foliage', True, ('tykkylumi',)))  # spruces under a load of snow
t['winter']['shrub'] = [[round(v * 1.75, 2) for v in r] for r in t['winter']['shrub']]  # measured on screen: thin bare twigs look thicker there than they are
for n, k in (('willow', 1.6), ('shrub', 1.6), ('juniper', 1.2)): t['summer'][n] = [[round(v * k, 2) for v in r] for r in t['summer'][n]]  # measured on screen with tools/look/leaves.js: small leaves in front of each other hide more than their area says
json.dump(t, open('src/ai/leaves.json', 'w'), separators=(',', ':'))
for s in ('winter', 'summer', 'tropic', 'woods', 'grove', 'hills', 'oasis', 'polder', 'monsoon', 'autumn', 'apuan', 'veertree', 'provence'):
    for n, m in t[s].items():
        m = np.array(m); rad = m.shape[1] * DR; line = lambda z: 2 * m[min(len(m) - 1, int(z / HZ))].sum() * DR; print(s, n, 'h %.1f r %.1f' % (len(m) * HZ, rad), 'seen straight through the middle at 0.3/0.7/1.1/1.6/2.5 m:', ' '.join('%d%%' % round(100 * np.exp(-line(z))) if z < len(m) * HZ else '-' for z in (.3, .7, 1.1, 1.6, 2.5)))
