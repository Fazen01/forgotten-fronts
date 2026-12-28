"""What one sees and what stops a bullet must be the same: compares the drawn shape of every model in a pack with its solid boxes, looked at from many directions.
   python tools/blender/barriers.py kuilu_s [model,model] [least m2]
Prints, for every piece, the largest patch where its boxes stop a bullet although nothing is drawn there (wall), and for every model the largest patch that is drawn but lets a bullet through (air)."""
import sys, os, struct, json, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'assets', 'models')
pack, only, least = sys.argv[1], (sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] != '-' else None), float(sys.argv[3]) if len(sys.argv) > 3 else .12
b = open(f'{R}/{pack}.ffm', 'rb').read(); n = struct.unpack('<I', b[4:8])[0]; J = json.loads(b[8:8 + n]); O = 8 + n; K = 20.0
CUBE = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float); SIDES = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]
def turn(q, v): u = np.array(q[:3]); w = q[3]; t = 2 * np.cross(u, v); return v + w * t + np.cross(u, t)
DIRS = [(a, e) for a in range(0, 180, 20) for e in (0, 14, -10)]
for s in J['structures']:
    if only and s['name'] not in only: continue
    T, tags = [], []; soft = {p['id'] for p in s['pieces'] if p.get('ghost') or p['kind'] in ('window', 'glass', 'door')}
    for m in s['meshes']:
        P = np.frombuffer(b, np.int16, m['verts'] * 3, O + m['p']).reshape(-1, 3) / 1000.; X = np.frombuffer(b, np.uint32 if m['big'] else np.uint16, m['count'], O + m['x']).astype(int)
        for pi, st, a, c in m['ranges']:
            if st in (0, 'ok') and s['pieces'][pi]['kind'] != 'rubble': t = P[X[a:a + c]].reshape(-1, 3, 3); T.append(t); tags += [pi] * len(t)
    if not T: continue
    T = np.concatenate(T); tags = np.array(tags); boxes = [(i, turn(k[6:10], CUBE * np.array(k[3:6])) + np.array(k[:3])) for i, p in enumerate(s['pieces']) if p['kind'] not in ('rubble', 'glass') and not p.get('ghost') for k in p['boxes']]
    firm = np.array([s['pieces'][t]['id'] not in soft for t in tags]); wall, air = {}, (0, None)
    for a, e in DIRS:
        a_, e_ = math.radians(a), math.radians(e); r = np.array((math.cos(a_), 0, -math.sin(a_))); f = np.array((math.sin(a_) * math.cos(e_), -math.sin(e_), math.cos(a_) * math.cos(e_))); u = np.cross(f, r) * -1; u = u if u[1] > 0 else -u
        A = np.stack([T @ r, T @ u], -1); lo = A.min((0, 1)) - .5; W, H = (np.ceil((A.max((0, 1)) + .5 - lo) * K)).astype(int); pic = lambda: Image.new('L', (int(W), int(H))); D = pic(); g = ImageDraw.Draw(D); Q = (A - lo) * K; D2 = pic(); g2 = ImageDraw.Draw(D2)
        for t, ok in zip(Q, firm): p = [tuple(k) for k in t]; g.polygon(p, fill=1, outline=1); ok and g2.polygon(p, fill=1)
        G = np.array(D) > 0; S = pic(); gs = ImageDraw.Draw(S); per = {}
        low = (np.arange(int(H)) / K + lo[1]) / math.cos(e_) if e == 0 else None  # height over the ground, only known when one looks level
        for i, c in boxes:
            q = (np.stack([c @ r, c @ u], -1) - lo) * K; m = per.setdefault(i, pic()); gm = ImageDraw.Draw(m)
            for sd in SIDES: p = [tuple(q[k]) for k in sd]; gm.polygon(p, fill=1); gs.polygon(p, fill=1, outline=1)
        grown = ndimage.binary_dilation(G, iterations=2)
        for i, m in per.items():
            M = (np.array(m) > 0) & ~grown
            if low is not None: M[low < .05] = False
            else: M[:int(K * .6)] = False
            L, k = ndimage.label(M)
            if k: c = np.bincount(L.ravel())[1:]; j = int(c.argmax()); v = c[j] / K / K
            if k and v > wall.get(i, (0,))[0]: y, x = ndimage.center_of_mass(L == j + 1); wall[i] = (v, a, e, x / K + lo[0], y / K + lo[1])
        M = (np.array(D2) > 0) & ~ndimage.binary_dilation(np.array(S) > 0, iterations=2); L, k = ndimage.label(M)
        if k: c = np.bincount(L.ravel())[1:]; j = int(c.argmax()); y, x = ndimage.center_of_mass(L == j + 1); air = max(air, (c[j] / K / K, (a, e, round(x / K + lo[0], 1), round(y / K + lo[1], 1))))
    out = [f"wall {s['pieces'][i]['id']} {v[0]:.2f} m2 (from {v[1]}/{v[2]}: {v[3]:.1f}, {v[4]:.1f})" for i, v in sorted(wall.items(), key=lambda q: -q[1][0]) if v[0] > least][:6]
    if air[0] > least * 2: out.append(f'air {air[0]:.2f} m2 {air[1]}')
    if out: print(s['name'] + ': ' + '; '.join(out))
