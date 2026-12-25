"""Which things stand in each other or in a house: python tools/map/clash.py <dump.json>"""
import sys, json, math
d = json.load(open(sys.argv[1])); F = d['low']
def corners(x, z, yaw, b, m=0): c, s = math.cos(yaw), math.sin(yaw); return [(x + u * c + v * s, z - u * s + v * c) for u, v in ((b[0] + m, b[2] + m), (b[1] - m, b[2] + m), (b[1] - m, b[3] - m), (b[0] + m, b[3] - m))]
def apart(P, Q):
    best = 1e9
    for A in (P, Q):
        for i in range(2):
            nx, nz = A[i + 1][1] - A[i][1], A[i][0] - A[i + 1][0]; l = math.hypot(nx, nz) or 1; a = [(p[0] * nx + p[1] * nz) / l for p in P]; b = [(p[0] * nx + p[1] * nz) / l for p in Q]; best = min(best, min(max(a), max(b)) - max(min(a), min(b)))
    return best
FLAT = {'hylsyt', 'kasvimaa', 'rata', 'paarit', 'verkko', 'lankonki', 'linnansilta', 'puusilta', 'proomu'}; L = [(q[0], corners(*q[1:4], F[q[0].split('@')[0]]), q) for q in d['items'] + d['burnt'] if q[0].split('@')[0] in F] + [('HULK', corners(*b, (-1.5, 1.5, -3.1, 3.1)), ['hulk', *b]) for b in d['hulks']] + [('TREE ' + t[2], corners(t[0], t[1], 0, (-.35, .35, -.35, .35)), ['t', *t[:2], 0]) for t in d['trees']] + [('FLAG ' + f['id'], corners(f['x'], f['z'], 0, (-.9, .9, -.9, .9)), ['f', f['x'], f['z'], 0]) for f in d['flags']]
n = 0
for i, (a, P, p) in enumerate(L):
    for b, Q, q in L[:i]:
        if math.hypot(p[1] - q[1], p[2] - q[2]) > 26 or a.split('@')[0] in FLAT or b.split('@')[0] in FLAT: continue
        if a.startswith(('muuri', 'linnan', 'piha')) and b.startswith(('muuri', 'linnan', 'piha', 'talo')): continue
        k = apart(P, Q); lim = .7 if a.startswith('talo') and b.startswith(('talo', 'k', 'p')) else .12
        if k > lim: n += 1; print(f'{a} ({p[1]:.1f}, {p[2]:.1f}) in {b} ({q[1]:.1f}, {q[2]:.1f}): {k:.2f}')
print(n, 'clashes')
