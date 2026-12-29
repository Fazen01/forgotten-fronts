"""Draws the salt works from above, from the real ground (see saline_ground.test.ts): python3 tools/map/saline_plan.py <ground file> <out.png> [ways]. Walls dark brown with their gates light, the passage inside dotted, bridges and stairs orange."""
import sys, json, math, numpy as np
from PIL import Image, ImageDraw, ImageFont
g, out = sys.argv[1:3]; P = json.load(open(g + '_plan.json')); h = np.fromfile(g + '.h', np.float32); n = int(round(len(h) ** .5)); h = h.reshape(n, n); w = np.fromfile(g + '.w', np.float32).reshape(n, n); s = np.fromfile(g + '.s', np.uint8).reshape(n, n); o = (n - 1) / 2; x0, z0, x1, z1 = [int(v) for v in P['edge']]; z1 += 8; K = 4
sl = (slice(int(z0 + o), int(z1 + o)), slice(int(x0 + o), int(x1 + o))); H, W_, Q = h[sl], w[sl], s[sl]; big = lambda a, r=Image.BILINEAR: np.asarray(Image.fromarray(a).resize((a.shape[1] * K, a.shape[0] * K), r)); HB = big(H.astype(np.float32)); gz, gx = np.gradient(HB, 1 / K); sh = np.clip(.96 + (gx * -.5 + gz * -.25) * .5, .6, 1.2)
stops = [(-3, (150, 160, 116)), (0, (186, 192, 146)), (4, (196, 192, 142)), (9, (222, 208, 168)), (14, (210, 200, 160))]; img = np.stack([np.interp(HB, [a for a, _ in stops], [c[i] for _, c in stops]) for i in range(3)], -1); pav = big((Q == 17).astype(np.uint8), Image.NEAREST) > 0; img[pav] = (214, 196, 160); img = img * sh[..., None]; wet = big(np.where(W_ < -50, -50, W_).astype(np.float32), Image.NEAREST) > HB; img[wet] = (96, 132, 150)
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); X = lambda x: (x - x0) * K; Z = lambda z: (z - z0) * K
F = lambda k, b='': ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif%s.ttf' % b, k); line = lambda p, c, k: d.line([(X(q[0]), Z(q[1])) for q in p], fill=c, width=k, joint='curve')
def box(x, z, a, b, yaw, c, ol=(20, 16, 12)): u, v = math.cos(yaw), -math.sin(yaw); d.polygon([(X(x + p * a / 2 * u - q * b / 2 * v), Z(z + p * a / 2 * v + q * b / 2 * u)) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], fill=c, outline=ol)
SZ = {'sa_siede': (28, 15), 'sa_magazin': (26, 13), 'sa_halle': (32, 9), 'haus_a': (11, 9), 'haus_b': (13, 8), 'forsthaus': (9, 8), 'gasthaus': (16, 12), 'kirche': (20, 12), 'gutshof': (21, 13), 'scheune': (12, 9)}; C = {'sa_stapel': (6.4, 3.8), 'sa_stapel_b': (4.6, 3.4), 'sa_stapel_n': (4, 1.6)}
for m, x, z, y in P['items']:
    if m in SZ: box(x, z, *SZ[m], y, (168, 84, 66) if m.startswith('sa_') else (150, 128, 112))
    elif m in C: box(x, z, *C[m], y, (92, 68, 50))
    elif m == 'sa_bottich': d.ellipse((X(x - 2.5), Z(z - 2.5), X(x + 2.5), Z(z + 2.5)), fill=(150, 112, 70), outline=(20, 16, 12))
    elif m == 'sa_pavillon': d.ellipse((X(x - 5), Z(z - 5), X(x + 5), Z(z + 5)), fill=(168, 84, 66), outline=(20, 16, 12))
    elif m == 'sa_hecke': box(x, z, 4, .9, y, (70, 110, 56), None)
    elif m == 'feldmauer': box(x, z, 4, .7, y, (110, 100, 88), None)
    elif m.startswith('rp_') and 'rata' not in m: box(x, z, 7.4, 2.8, y, (110, 60, 44))
at = lambda w, a, b=0: (w['x'] + math.sin(w['yaw']) * a + math.cos(w['yaw']) * b, w['z'] + math.cos(w['yaw']) * a - math.sin(w['yaw']) * b); O = (214, 112, 34)
for w in P['walls']:
    for i, k in enumerate(w['row']):
        c = at(w, (i + .5) * 8)
        if k == '-': box(*c, 11, 8, w['yaw'], (150, 118, 84)); continue
        box(*c, 7.6, 8.1, w['yaw'], (74, 52, 38) if k not in 'ns' else (118, 84, 58), None); line([at(w, i * 8 + .8), at(w, i * 8 + 3.2)], (190, 160, 120), 3); line([at(w, i * 8 + 4.8), at(w, i * 8 + 7.2)], (190, 160, 120), 3)
        if k == 'g': box(*c, 9.6, 3.6, w['yaw'], (240, 224, 160))
    for side, a, dr in w['stairs']: b = 7 * (1 if side == 'e' else -1); line([at(w, a, b * .5), at(w, a, b), at(w, a + dr * 13, b)], O, 7)
A, B, C_ = P['walls']; line([at(B, 0), at(B, -12)], O, 8); line([at(C_, len(C_['row']) * 8), at(C_, len(C_['row']) * 8 + 12)], O, 8)
for p in P['pipes']: line([p['from'], p['to']], O, 8); line([p['from'], p['to']], (250, 220, 170), 2)
for k, a, b in (('wind', 8.8, 9.8), ('pump', 9.6, 10.4)): x, z, y = P[k]; box(x, z, a, b, y, (168, 84, 66))
if len(sys.argv) > 3:
    for q in P['ways']: f = next(f for f in P['flags'] if f['id'] == q[0]); line([*q[2:], (f['x'], f['z'])], (40, 60, 160), 2)
for f in P['flags']: c = {'de': (90, 90, 90), 'us': (60, 90, 50), 'none': (250, 250, 250)}[f['side']]; x, z = X(f['x']), Z(f['z']); r = f.get('r', 15) * K; d.ellipse((x - r, z - r, x + r, z + r), outline=(180, 30, 26), width=2); d.ellipse((x - 9, z - 9, x + 9, z + 9), fill=c, outline=(0, 0, 0), width=3); d.text((x, z - 18), f['name'], font=F(22, '-Bold'), fill=(10, 10, 10), anchor='ms', stroke_width=4, stroke_fill=(244, 240, 222))
for k, b in P['bases'].items(): d.text((X(b['x']), Z(b['z'])), {'de': 'German\ncamp', 'us': 'American\ncamp'}[k], font=F(18, '-Bold'), fill=(255, 255, 255), anchor='mm', align='center', stroke_width=4, stroke_fill={'de': (70, 70, 70), 'us': (60, 90, 50)}[k])
for x, z, t in P['names']: d.text((X(x), Z(z)), t, font=F(17), fill=(20, 20, 20), anchor='mm', stroke_width=3, stroke_fill=(244, 240, 222))
d.line((X(-196), Z(76), X(-146), Z(76)), fill=(0, 0, 0), width=4); d.text((X(-171), Z(73)), '50 m', font=F(18), fill=(0, 0, 0), anchor='ms'); im.save(out)
