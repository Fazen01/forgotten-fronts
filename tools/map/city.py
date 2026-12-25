"""Draws the dumped city from above: python tools/map/city.py <dump.json> <out.png> [x0 z0 x1 z1] [pixels a metre]"""
import sys, json, math
from PIL import Image, ImageDraw, ImageFont
d = json.load(open(sys.argv[1])); out = sys.argv[2]; box = [float(v) for v in sys.argv[3:7]] or [-155, -165, 115, 165]; K = float(sys.argv[7]) if len(sys.argv) > 7 else 4
n = d['size'] + 1; o = d['size'] / 2; X = lambda x: (x - box[0]) * K; Z = lambda z: (z - box[1]) * K; im = Image.new('RGB', (int(X(box[2])), int(Z(box[3])))); px = im.load(); COL = {5: (108, 128, 80), 6: (124, 108, 86), 7: (120, 140, 80), 9: (92, 96, 90), 10: (100, 120, 80), 11: (128, 124, 120), 12: (176, 168, 156), 13: (150, 140, 128)}
F = d['size'] * 4; fine = d['fine']
for j in range(im.height):
    z = box[1] + j / K
    for i in range(im.width):
        x = box[0] + i / K; k = int(z + o) * n + int(x + o); h = d['h'][k]; c = COL.get(d['s'][k], (120, 120, 120)); f = fine[int((z + o) * 4) * F + int((x + o) * 4)]
        if f: c = (182, 174, 160) if f == 1 else (160, 152, 140)
        if h < 0: c = (70, 92, 108)
        g = 0.8 + h * 0.05; px[i, j] = tuple(max(0, min(255, int(v * g))) for v in c)
g = ImageDraw.Draw(im); ft = ImageFont.truetype('arial.ttf', max(9, int(K * 2.6)))
def quad(x, z, yaw, b, fill, line=(40, 34, 30)):
    c, s = math.cos(yaw), math.sin(yaw); P = [(X(x + u * c + v * s), Z(z - u * s + v * c)) for u, v in ((b[0], b[2]), (b[1], b[2]), (b[1], b[3]), (b[0], b[3]))]; g.polygon(P, fill=fill, outline=line); return P
IN = ('kahvila', 'apteekki', 'pankki', 'kino', 'kirjapaino', 'kerrostalo', 'porttitalo', 'kauppias', 'halli', 'puutalo', 'tulli', 'makasiini', 'raunio', 'pyoreatorni', 'kellotorni', 'linnantorni', 'linnanhalli', 'ratikka')
for q in d['items'] + d['burnt']:
    m = q[0].split('@')[0]; b = d['foot'].get(m)
    if not b: continue
    big = (b[1] - b[0]) * (b[3] - b[2]) > 40; P = quad(q[1], q[2], q[3], b, (214, 150, 90) if m in IN else (150, 90, 80) if m.startswith('talo') else (110, 104, 100)); 
    if big: g.line([P[3], P[2]], fill=(255, 235, 120), width=2); g.text((X(q[1]), Z(q[2])), q[0].replace('talo_', '').replace('@', '\n'), fill=(255, 255, 255), font=ft, anchor='mm')
for b in d['hulks']: quad(*b, (-1.5, 1.5, -3, 3), (60, 60, 60))
for t in d['trees']: g.ellipse([X(t[0]) - 2 * K, Z(t[1]) - 2 * K, X(t[0]) + 2 * K, Z(t[1]) + 2 * K], outline=(30, 80, 30), width=2)
for f in d['flags']: g.ellipse([X(f['x'] - 15), Z(f['z'] - 15), X(f['x'] + 15), Z(f['z'] + 15)], outline=(255, 230, 0), width=2); g.text((X(f['x']), Z(f['z'])), f['name'], fill=(255, 240, 0), font=ft, anchor='mm')
for k, b in d['bases'].items(): g.text((X(b['x']), Z(b['z'])), 'CAMP ' + k, fill=(255, 255, 255), font=ft, anchor='mm')
e = d['edge']; g.rectangle([X(e[0]), Z(e[1]), X(e[2]), Z(e[3])], outline=(255, 0, 0), width=2)
for v in range(-150, 151, 25): g.text((X(v), 2), str(v), fill=(0, 0, 0), font=ft); g.text((2, Z(v)), str(v), fill=(0, 0, 0), font=ft)
im.save(out); print(len(d['items']), 'things', d['ms'], 'ms; missing', d['missing'], '\nspare', *d['spare'], sep='\n  ')
