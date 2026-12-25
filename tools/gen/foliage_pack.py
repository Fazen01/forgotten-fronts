"""Pack rendered foliage cells into one 2048x2048 atlas, bleeding colour under transparent pixels."""
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
src = sys.argv[1]; names = ['spruce_snow', 'spruce_bare', 'pine_snow', 'pine_bare', 'birch', 'tip', 'grass', 'shrub']
out = np.zeros((2048, 2048, 4), np.uint8)
for i, c in enumerate(names):
    a = np.asarray(Image.open(os.path.join(src, c + '.png')).convert('RGBA')).copy(); al = a[..., 3]
    idx = ndi.distance_transform_edt(al < 110, return_distances=False, return_indices=True); a[..., :3] = a[idx[0], idx[1], :3]
    a[:3] = a[:3] * [1, 1, 1, 0]; a[:, :2, 3] = 0; a[:, -2:, 3] = 0; y, x = divmod(i, 4); out[y * 1024:y * 1024 + 1024, x * 512:x * 512 + 512] = a
Image.fromarray(out).save(fp=os.path.join(os.path.dirname(__file__), '..', '..', 'public', 'assets', 'textures', 'foliage.webp'), quality=90, exact=True)
bg = Image.new('RGB', (2048, 2048), (95, 110, 130)); im = Image.fromarray(out); bg.paste(im, (0, 0), im)
row = Image.new('RGB', (2048, 512)); s = bg.resize((1024, 1024)); row.paste(s.crop((0, 0, 1024, 512)), (0, 0)); row.paste(s.crop((0, 512, 1024, 1024)), (1024, 0)); row.save(os.path.join(src, 'sheet.png'))

if os.path.exists(os.path.join(src, 'imp3.png')):
    o = np.zeros((1024, 2048, 4), np.uint8)
    for i in range(4):
        a = np.asarray(Image.open(os.path.join(src, f'imp{i}.png')).convert('RGBA')).copy(); idx = ndi.distance_transform_edt(a[..., 3] < 110, return_distances=False, return_indices=True); a[..., :3] = a[idx[0], idx[1], :3]; a[:3, :, 3] = 0; a[:, :2, 3] = 0; a[:, -2:, 3] = 0; o[:, i * 512:i * 512 + 512] = a
    Image.fromarray(o).save(os.path.join(os.path.dirname(__file__), '..', '..', 'public', 'assets', 'textures', 'impostors.webp'), quality=90, exact=True)
