"""What happened in the battles written by war.test.ts: python tools/map/war.py <city.png of city.py at 4 px/m, box -155 -165 115 165> <out.png> battle1.json ..."""
import sys, json
from PIL import Image, ImageDraw
im = Image.open(sys.argv[1]).convert('RGB'); im = Image.blend(im, Image.new('RGB', im.size, (30, 30, 30)), .35); g = ImageDraw.Draw(im, 'RGBA'); P = lambda x, z: ((x + 155) * 4, (z + 165) * 4); allst = {}
for f in sys.argv[3:]:
    d = json.load(open(f)); o = d['own']; hold = [[round(sum(1 for r in o if r[k] == t) / len(o) * 100) for t in (0, 1)] for k in range(len(d['names']))]
    print(f"seed {d['seed']}: {d['mins']:.1f} min in {d['ms'] / 1000:.0f} s, tickets left Fi {d['tick'][-1][0]:.0f} Su {d['tick'][-1][1]:.0f}, kills Fi {d['kills'][0]} Su {d['kills'][1]}, {len(d['taken'])} times a flag was taken, in houses {d['inside'] * 100:.0f} %, lost {d['lost'] * 100:.1f} %, high up {d['high']}"); print('   held % (Fi/Su):', ', '.join(f'{n} {a}/{b}' for n, (a, b) in zip(d['names'], hold)))
    for x, z, t in d['track'][::2]: X, Z = P(x, z); g.point((X, Z), fill=((120, 170, 255, 170) if t == 0 else (255, 150, 120, 170)))
    for x, z, t in d['dead']: X, Z = P(x, z); g.ellipse([X - 3, Z - 3, X + 3, Z + 3], fill=((40, 90, 255, 230) if t == 0 else (255, 40, 20, 230)))
    for k, n in d['stuck']: allst[k] = allst.get(k, 0) + n
print('lost longest at:', '; '.join(f'{k}: {n}' for k, n in sorted(allst.items(), key=lambda q: -q[1])[:24])); im.save(sys.argv[2])
