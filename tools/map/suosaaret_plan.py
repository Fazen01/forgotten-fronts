"""Draws the bog islands from above, from the real ground (see suosaaret_ground.test.ts): python3 tools/map/suosaaret_plan.py <ground file> <out.png> [ways]"""
import sys, json, math, numpy as np
from PIL import Image, ImageDraw, ImageFont
g, out = sys.argv[1:3]; P = json.load(open(g + '_plan.json')); h = np.fromfile(g + '.h', np.float32); n = int(round(len(h) ** .5)); h = h.reshape(n, n); w = np.fromfile(g + '.w', np.float32).reshape(n, n); s = np.fromfile(g + '.s', np.uint8).reshape(n, n); o = (n - 1) / 2; x0, z0, x1, z1 = [int(v) for v in P['edge']]; x0 -= 6; x1 += 6; z0 -= 6; z1 += 6; K = 4
sl = (slice(int(z0 + o), int(z1 + o)), slice(int(x0 + o), int(x1 + o))); H, W_, Q = h[sl], w[sl], s[sl]; big = lambda a, r=Image.BILINEAR: np.asarray(Image.fromarray(a).resize((a.shape[1] * K, a.shape[0] * K), r)); HB = big(H.astype(np.float32)); gz, gx = np.gradient(HB, 1 / K); sh = np.clip(.78 + (gx * -.6 + gz * -.6) * .55, .35, 1.25)
C = {5: (150, 168, 104), 7: (128, 134, 88), 10: (196, 186, 122), 1: (168, 138, 96), 3: (120, 92, 66), 4: (74, 70, 66), 6: (170, 156, 128), 9: (92, 86, 64)}; col = np.zeros(Q.shape + (3,), np.float32)
for k in np.unique(Q): col[Q == k] = C.get(int(k), (200, 0, 200))
col = np.stack([big(col[..., i]) for i in range(3)], -1); col = col * (1 + np.clip(HB, 0, 9)[..., None] * .035); img = col * sh[..., None]; wet = big(np.where(W_ < -50, -50, W_).astype(np.float32), Image.NEAREST) > HB; img[wet] = np.array((64, 88, 104)) * .8 + img[wet] * .2; im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); X = lambda x: (x - x0) * K; Z = lambda z: (z - z0) * K
F = lambda k, b='': ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif%s.ttf' % b, k); line = lambda p, c, k: d.line([(X(q[0]), Z(q[1])) for q in p], fill=c, width=k, joint='curve')
import math
for x, z, a, b, t in P['thickets']: line([(x + a * math.cos(q) * math.cos(t) + b * math.sin(q) * math.sin(t), z - a * math.cos(q) * math.sin(t) + b * math.sin(q) * math.cos(t)) for q in [i * math.pi / 18 for i in range(37)]], (34, 74, 30), 5)
line(P['road'], (122, 82, 46), 9); line(P['tram'], (70, 62, 56), 5); [line(q, (236, 226, 196), 3) for q in P['boards']]; [line(q, (60, 74, 84), 3) for q in P['ditches']]; [line(q, (92, 58, 36), 5) for q in P['trench']]
SZ = {'pirtti': (13, 9), 'navetta': (27, 9), 'aitta': (8, 5), 'lato': (6.4, 5.4), 'savusauna': (7, 5), 'sauna': (6, 4), 'torppa': (8.6, 7), 'tsasouna': (10, 5), 'korsu': (8, 6.6), 'woodshed': (5, 3.6), 'kellari': (9, 4)}
def box(x, z, a, b, yaw, c): u, v = math.cos(yaw), -math.sin(yaw); d.polygon([(X(x + p * a / 2 * u - q * b / 2 * v), Z(z + p * a / 2 * v + q * b / 2 * u)) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], fill=c, outline=(20, 16, 12))
for m, x, z, y in P['items']:
    if m in SZ: box(x, z, *SZ[m], y, (160, 74, 60) if m != 'lato' else (120, 112, 104))
    elif m.startswith('su_') and 'kapula' not in m and 'pitkos' not in m and 'rata' not in m: box(x, z, 3.4, 1.5, y, (150, 104, 60))
if len(sys.argv) > 3:
    for q in P['ways']: f = next(f for f in P['flags'] if f['id'] == q[0]); line([*q[2:], (f['x'], f['z'])], (40, 60, 160), 2)
for f in P['flags']: c = {'fi': (30, 60, 140), 'su': (170, 30, 26), 'none': (250, 250, 250)}[f['side']]; x, z = X(f['x']), Z(f['z']); d.ellipse((x - 52, z - 52, x + 52, z + 52), outline=(180, 30, 26), width=2); d.ellipse((x - 9, z - 9, x + 9, z + 9), fill=c, outline=(0, 0, 0), width=3); d.text((x, z - 20), f['name'], font=F(23, '-Bold'), fill=(10, 10, 10), anchor='ms', stroke_width=4, stroke_fill=(244, 240, 222))
for k, b in P['bases'].items(): d.text((X(b['x']), Z(b['z'])), {'fi': 'Finnish\ncamp', 'su': 'Soviet\ncamp'}[k], font=F(20, '-Bold'), fill=(255, 255, 255), anchor='mm', align='center', stroke_width=4, stroke_fill={'fi': (30, 60, 140), 'su': (170, 30, 26)}[k])
for x, z, t in P['names']: d.text((X(x), Z(z)), t, font=F(17), fill=(20, 20, 20), anchor='mm', stroke_width=3, stroke_fill=(244, 240, 222))
d.line((X(-196), Z(114), X(-146), Z(114)), fill=(0, 0, 0), width=4); d.text((X(-171), Z(110)), '50 m', font=F(18), fill=(0, 0, 0), anchor='ms'); im.save(out)
