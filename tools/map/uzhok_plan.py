"""Draws the three shelves from above, from the real ground (see uzhok_ground.test.ts): python3 tools/map/uzhok_plan.py <ground file> <out.png> [ways]. Walls of rock are dark: nobody walks there."""
import sys, json, math, numpy as np
from PIL import Image, ImageDraw, ImageFont
g, out = sys.argv[1:3]; P = json.load(open(g + '_plan.json')); h = np.fromfile(g + '.h', np.float32); n = int(round(len(h) ** .5)); h = h.reshape(n, n); w = np.fromfile(g + '.w', np.float32).reshape(n, n); s = np.fromfile(g + '.s', np.uint8).reshape(n, n); o = (n - 1) / 2; x0, z0, x1, z1 = [int(v) for v in P['edge']]; K = 4
sl = (slice(int(z0 + o), int(z1 + o)), slice(int(x0 + o), int(x1 + o))); H, W_, Q = h[sl], w[sl], s[sl]; big = lambda a, r=Image.BILINEAR: np.asarray(Image.fromarray(a).resize((a.shape[1] * K, a.shape[0] * K), r)); HB = big(H.astype(np.float32)); gz, gx = np.gradient(HB, 1 / K); sl_ = np.hypot(gx, gz); sh = np.clip(.95 + (gx * -.5 + gz * -.25) * .3, .5, 1.2)
stops = [(0, (182, 186, 142)), (6, (170, 180, 128)), (13, (205, 190, 146)), (20, (196, 176, 140)), (28, (226, 208, 172)), (45, (150, 160, 116)), (80, (130, 142, 104))]; col = np.stack([np.interp(HB, [a for a, _ in stops], [c[i] for _, c in stops]) for i in range(3)], -1)
rock = np.clip((sl_ - .8) / .35, 0, 1)[..., None]; col = col * (1 - rock) + np.array((92, 84, 78)) * rock; img = col * sh[..., None]; wet = big(np.where(W_ < -50, -50, W_).astype(np.float32), Image.NEAREST) > HB; img[wet] = (96, 132, 150)
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); X = lambda x: (x - x0) * K; Z = lambda z: (z - z0) * K
F = lambda k, b='': ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif%s.ttf' % b, k); line = lambda p, c, k: d.line([(X(q[0]), Z(q[1])) for q in p], fill=c, width=k, joint='curve')
line(P['road'], (150, 104, 62), 12); r = [q for q in P['rail'] if q[0] <= P['viaduct']['x0']] + [(P['viaduct']['x0'], P['viaduct']['z'])]; r2 = [(P['viaduct']['x1'], P['viaduct']['z'])] + [q for q in P['rail'] if q[0] > P['viaduct']['x1']]
for l in (r, r2): line(l, (52, 46, 42), 7); line(l, (150, 140, 128), 2)
line(P['path'], (150, 112, 74), 5); [line(q['pts'], (196, 92, 40), 6) for q in P['rungs']]
def box(x, z, a, b, yaw, c, ol=(20, 16, 12)): u, v = math.cos(yaw), -math.sin(yaw); d.polygon([(X(x + p * a / 2 * u - q * b / 2 * v), Z(z + p * a / 2 * v + q * b / 2 * u)) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], fill=c, outline=ol)
v = P['viaduct']; box((v['x0'] + v['x1']) / 2, v['z'], v['x1'] - v['x0'], 5.4, 0, (170, 160, 148)); t = P['tunnel']; [d.line((X(x), Z(t['z'] + q * 3), X(x + 3), Z(t['z'] + q * 3)), fill=(70, 30, 110), width=4) for x in range(t['x0'], t['x1'], 5) for q in (-1, 1)]; a = P['adit']; d.line((X(a['x']), Z(t['z'] + 3), X(a['x']), Z(a['z1'])), fill=(70, 30, 110), width=4)
gl = P['gallery']; rz = lambda x: next(p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) for p, q in zip(P['rail'], P['rail'][1:]) if p[0] <= x <= q[0]); line([(x, rz(x)) for x in range(gl['x0'], gl['x1'] + 1, 4)], (120, 130, 140), 24)
SZ = {'asema': (23.6, 11), 'talo': (16, 9), 'navetta': (27, 9), 'aitta': (8, 5), 'saegewerk': (13, 9), 'tsasouna': (10, 5), 'pirtti': (13, 9), 'lato': (6.4, 5.4), 'makasiini': (15, 11), 'forsthaus': (9, 8), 'muehle': (13, 9), 'torppa': (8.6, 7)}
for m, x, z, y in P['items']:
    if m in SZ: box(x, z, *SZ[m], y, (160, 74, 60))
    elif m.startswith('rp_') and 'rata' not in m: box(x, z, 7.4, 2.8, y, (110, 60, 44))
    elif m.startswith('uz_') and 'rata' not in m: box(x, z, 4, 2, y, (120, 110, 100))
if len(sys.argv) > 3:
    for q in P['ways']: f = next(f for f in P['flags'] if f['id'] == q[0]); line([*q[2:], (f['x'], f['z'])], (40, 60, 160), 2)
for f in P['flags']: c = {'de': (90, 90, 90), 'su': (170, 30, 26), 'none': (250, 250, 250)}[f['side']]; x, z = X(f['x']), Z(f['z']); r = f.get('r', 15) * K; d.ellipse((x - r, z - r, x + r, z + r), outline=(180, 30, 26), width=2); d.ellipse((x - 9, z - 9, x + 9, z + 9), fill=c, outline=(0, 0, 0), width=3); d.text((x, z - 18), f['name'], font=F(22, '-Bold'), fill=(10, 10, 10), anchor='ms', stroke_width=4, stroke_fill=(244, 240, 222))
for k, b in P['bases'].items(): d.text((X(b['x']), Z(b['z'])), {'de': 'German\ncamp', 'su': 'Soviet\ncamp'}[k], font=F(20, '-Bold'), fill=(255, 255, 255), anchor='mm', align='center', stroke_width=4, stroke_fill={'de': (70, 70, 70), 'su': (170, 30, 26)}[k])
for x, z, t in P['names']: d.text((X(x), Z(z)), t, font=F(17), fill=(20, 20, 20), anchor='mm', stroke_width=3, stroke_fill=(244, 240, 222))
d.line((X(-196), Z(98), X(-146), Z(98)), fill=(0, 0, 0), width=4); d.text((X(-171), Z(95)), '50 m', font=F(18), fill=(0, 0, 0), anchor='ms'); im.save(out)
