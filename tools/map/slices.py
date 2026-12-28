"""Draws where one can stand, coloured by height, floor over floor: python tools/map/slices.py in.json out.png [pixels per metre] [x0,z0,x1,z1] [y0,y1]"""
import json, sys
from PIL import Image, ImageDraw
import numpy as np
d = json.load(open(sys.argv[1])); K = float(sys.argv[3]) if len(sys.argv) > 3 else 3; b = [float(v) for v in sys.argv[4].split(',')] if len(sys.argv) > 4 else [-206, -150, 206, 150]; lim = [float(v) for v in sys.argv[5].split(',')] if len(sys.argv) > 5 else [-99, 999]
W, H = int((b[2] - b[0]) * K), int((b[3] - b[1]) * K); im = Image.new('RGB', (W, H), (40, 40, 44)); D = ImageDraw.Draw(im); c = d['cell'] / 2
stops = [(-3, (40, 90, 160)), (2, (70, 150, 120)), (6, (130, 180, 90)), (10, (215, 200, 90)), (15, (225, 150, 70)), (20, (205, 90, 70)), (26, (235, 235, 240)), (34, (170, 120, 200))]
def col(y):
    for (a, p), (e, q) in zip(stops, stops[1:]):
        if y <= e: t = max(0, (y - a) / (e - a)); return tuple(int(p[i] + (q[i] - p[i]) * t) for i in range(3))
    return stops[-1][1]
for x, z, y, k in sorted(d['cells'], key=lambda v: v[2]):
    if not lim[0] <= y <= lim[1]: continue
    a, e = (x - b[0]) * K, (z - b[1]) * K; g = col(y); g = tuple(int(v * (0.82 if int(y / 1) % 2 else 1)) for v in g); D.rectangle((a - c * K, e - c * K, a + c * K, e + c * K), fill=g)
for f in d['flags']:
    a, e = (f['x'] - b[0]) * K, (f['z'] - b[1]) * K; r = f['r'] * K; D.ellipse((a - r, e - r, a + r, e + r), outline=(255, 0, 0), width=2); D.text((a + 4, e - 5), f['n'], fill=(0, 0, 0))
for f in d['camps']: a, e = (f['x'] - b[0]) * K, (f['z'] - b[1]) * K; D.ellipse((a - 8, e - 8, a + 8, e + 8), outline=(0, 0, 255), width=3)
for v in range(-200, 201, 20): a = (v - b[0]) * K; D.line((a, 0, a, 5), fill=(255, 255, 0)); D.text((a + 2, 3), str(v), fill=(255, 255, 0)); e = (v - b[1]) * K; D.line((0, e, 5, e), fill=(255, 255, 0)); D.text((6, e - 5), str(v), fill=(255, 255, 0))
im.save(sys.argv[2])
