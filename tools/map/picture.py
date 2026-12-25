import json, math, sys
from PIL import Image, ImageDraw
import numpy as np
d = json.load(open(sys.argv[1])); K = float(sys.argv[3]) if len(sys.argv) > 3 else 3; S = d['size']; n = S + 1; box = [float(v) for v in sys.argv[4].split(',')] if len(sys.argv) > 4 else [-S / 2, -S / 2, S / 2, S / 2]
print('ms', round(d['ms']), 'missing', d['missing'], 'nan', d['nan'], 'trees', len(d['trees']), 'items', len(d['items']), 'stones', len(d['stones']))
h = np.array(d['h']).reshape(n, n); s = np.array(d['s']).reshape(n, n); gx, gz = np.gradient(h, axis=1), np.gradient(h, axis=0); sh = np.clip(.78 + gx * -.55 + gz * .3, .25, 1.25); base = np.array([[232, 238, 246], [205, 188, 160], [150, 190, 225], [130, 105, 80], [120, 120, 125], [132, 158, 84], [196, 172, 126], [96, 122, 66], [214, 190, 92], [110, 120, 110], [176, 182, 104]])[s]; tint = (np.clip(h, 0, 20) / 20)[..., None]; img = base * sh[..., None] * (1 - .12 * tint)
con = (np.floor(h / 2) != np.floor(np.roll(h, 1, 0) / 2)) | (np.floor(h / 2) != np.floor(np.roll(h, 1, 1) / 2)); img[con] *= .86
if any(d.get('river', [])): img[np.array(d['river']).reshape(n, n) == 1] = (92, 130, 150)
im = Image.fromarray(np.clip(img, 0, 255).astype('uint8')).crop((int(box[0] + S / 2), int(box[1] + S / 2), int(box[2] + S / 2), int(box[3] + S / 2))); im = im.resize((int((box[2] - box[0]) * K), int((box[3] - box[1]) * K)), Image.BICUBIC); D = ImageDraw.Draw(im); P = lambda x, z: ((x - box[0]) * K, (z - box[1]) * K)
for x, z, k in d['trees']: a, b = P(x, z); r = (1.0 if k == 'birchA' else 1.3) * K * .7; D.ellipse((a - r, b - r, a + r, b + r), fill={'birchA': (190, 170, 110)}.get(k, (52, 92, 66)))
for nme, x, z, sz in d['stones']: a, b = P(x, z); r = max(1, sz * K * (.8 if nme[0] == 'r' else .4)); D.ellipse((a - r, b - r, a + r, b + r), fill=(110, 110, 115) if nme[0] == 'r' else (140, 120, 80))
for nme, x, z, yaw, y in d['items'] + [[b[0], b[1], b[2], b[3], 0] for b in d.get('burnt', [])]:
    if nme.split('@')[0] not in d['foot']: continue
    a0, a1, c0, c1 = d['foot'][nme.split('@')[0]]; c, q = math.cos(yaw), math.sin(yaw); pts = [P(x + u * c + v * q, z - u * q + v * c) for u, v in ((a0, c0), (a1, c0), (a1, c1), (a0, c1))]; big = nme.split('@')[0] in ('church', 'shop', 'farmhouse', 'barn', 'cabin', 'sauna', 'sawmill', 'bunker', 'korsu', 'woodshed', 'outhouse', 'talo', 'navetta', 'aitta', 'pirtti', 'torppa', 'kauppa', 'koulu', 'asema', 'makasiini', 'vesitorni', 'meijeri', 'mylly', 'paja', 'tsasouna', 'kellari', 'muuntamo', 'lato', 'savusauna', 'huussi'); D.polygon(pts, fill=(170, 60, 50) if big else (120, 80, 160) if nme in ('nest', 'sandbags', 'parapet') else (90, 70, 50), outline=(30, 20, 20))
    if big: f = P(x + (c1) * q, z + c1 * c); D.ellipse((f[0] - 3, f[1] - 3, f[0] + 3, f[1] + 3), fill=(255, 220, 60))
    if K >= 5: D.text(P(x, z), nme, fill=(0, 0, 90))
for x, z, yaw in d.get('hulks', []): a, b = P(x, z); D.ellipse((a - 3 * K, b - 3 * K, a + 3 * K, b + 3 * K), fill=(60, 60, 60))
for f in d['flags']: a, b = P(f['x'], f['z']); D.ellipse((a - 9, b - 9, a + 9, b + 9), fill={'fi': (40, 90, 220), 'su': (210, 30, 30), 'none': (250, 250, 250)}[f['side']], outline=(0, 0, 0)); D.text((a + 11, b - 6), f['name'], fill=(0, 0, 0))
for v in range(-300, 301, 50): a, _ = P(v, 0); _, b = P(0, v); D.line((a, 0, a, 6), fill=(255, 0, 0)); D.text((a + 2, 4), str(v), fill=(200, 0, 0)); D.line((0, b, 6, b), fill=(255, 0, 0)); D.text((8, b - 5), str(v), fill=(200, 0, 0))
im.save(sys.argv[2])
