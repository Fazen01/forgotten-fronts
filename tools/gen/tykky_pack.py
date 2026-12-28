"""Puts the pictures of the snow-laden spruces side by side: public/assets/textures/impostors_t.webp. Run: python tools/gen/tykky_pack.py <folder with imp0.png ...>"""
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
N = 3; o = np.zeros((1024, 512 * N, 4), np.uint8)
for i in range(N):
    a = np.asarray(Image.open(os.path.join(sys.argv[1], f'imp{i}.png')).convert('RGBA')).copy(); idx = ndi.distance_transform_edt(a[..., 3] < 110, return_distances=False, return_indices=True); a[..., :3] = a[idx[0], idx[1], :3]; a[:3, :, 3] = 0; a[:, :2, 3] = 0; a[:, -2:, 3] = 0; o[:, i * 512:i * 512 + 512] = a
Image.fromarray(o).save(os.path.join(os.path.dirname(__file__), '..', '..', 'public', 'assets', 'textures', 'impostors_t.webp'), quality=88, exact=True)
