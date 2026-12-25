"""Pack the summer pictures: tree foliage, plants for the ground, and distant trees (when they have been rendered)."""
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
src = sys.argv[1]; T = os.path.join(os.path.dirname(__file__), '..', '..', 'public', 'assets', 'textures')
def cell(n, tint=(1, 1, 1), top=3):
    a = np.asarray(Image.open(os.path.join(src, n + '.png')).convert('RGBA')).astype(float).copy(); al = a[..., 3]; idx = ndi.distance_transform_edt(al < 110, return_distances=False, return_indices=True); a[..., :3] = np.clip(a[idx[0], idx[1], :3] * tint, 0, 255); a[:top, :, 3] = 0; a[:, :2, 3] = 0; a[:, -2:, 3] = 0; return a.astype(np.uint8)
def sheet(names, w, h, out, q=90, puffs=()):
    o = np.zeros((h * 2 + (w if puffs else 0), w * 4, 4), np.uint8)
    for i, n in enumerate(puffs): o[h * 2:, i * w:i * w + w] = cell(*n)
    for i, n in enumerate(names):
        if n is None: continue
        y, x = divmod(i, 4); o[y * h:y * h + h, x * w:x * w + w] = cell(*n) if isinstance(n, tuple) else cell(n)
    Image.fromarray(o).save(os.path.join(T, out + '.webp'), quality=q, exact=True); print(out, o.shape)
W = (1.32, 1.22, .86)  # sunnier green for needles
if 'trees' in sys.argv: sheet([f'imp{i}' for i in range(8)], 512, 1024, 'impostors_s')
else:
    sheet([('spruce_bare', W), ('s_birch', (1.30, 1.22, 1.15)), ('pine_bare', W), ('s_alder', (1.16, 1.14, .95)), ('tip_bare', W), ('s_juniper', (1.25, 1.15, .95)), 's_shrub', ('s_shrub', (1.35, 1.22, 1.3))], 512, 1024, 'foliage_s', puffs=[('s_pbirch', (1.30, 1.22, 1.15)), ('s_papple', (1.24, 1.18, .95)), ('s_plilac', (1.32, 1.24, 1.12)), ('s_pcurrant', (1.25, 1.24, 1.0))])
    if 'leaves' in sys.argv: sys.exit()
    sheet(['s_rye', 's_seed', 's_daisy', 's_fireweed', 's_parsley', 's_bilberry', 's_fern', 's_reed'], 512, 512, 'plants')
