"""Picture of what the soldiers know of the ground (ground.ts): python3 tools/map/ground.py in.json out.png. Dark = hidden, bright = on a plate, blue = roof, red = nobody walks there, green = thick leaves."""
import sys, json, numpy as np
from PIL import Image, ImageDraw
d = json.load(open(sys.argv[1])); n = d['n']; A = lambda k: np.array(d[k], float).reshape(n, n); o, r, v, h, w = A('open'), A('roof'), A('veil'), A('tall'), A('walk')
im = np.stack([o, o, o], 2); im[r > 0] = im[r > 0] * .4 + np.array([30, 70, 160]); im[w == 0] = im[w == 0] * .5 + np.array([90, 0, 0]); g = np.clip(v / 60, 0, 1)[..., None]; im = im * (1 - g * .5) + np.array([0, 90, 0]) * g
s = int(sys.argv[3]) if len(sys.argv) > 3 else 3; q = Image.fromarray(im.clip(0, 255).astype('uint8')).resize((n * s, n * s), 0); t = ImageDraw.Draw(q); C = d['cell']
for x, z, rad, name in d['points']: X, Z = ((k + n * C / 2) / C * s for k in (x, z)); R = rad / C * s; t.ellipse([X - R, Z - R, X + R, Z + R], outline=(255, 220, 0)); t.text((X - R, Z - R - 11), name, fill=(255, 220, 0))
q.save(sys.argv[2])
