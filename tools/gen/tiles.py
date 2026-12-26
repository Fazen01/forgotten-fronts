"""Puts the pieces together again that tools/look/tiles.js shows one after the other in the window and that were photographed there.
   python tools/gen/tiles.py sheet <folder> <id> <W> <H> <4 pieces of the light> <4 of the heights (grey = (metres + 2) * 4.6)> <4 of the signs: green ground, houses blue>   -> the files sheets.py wants
   python tools/gen/tiles.py join <out.png> <W> <H> <pieces from left to right, from top to bottom>"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
def join(W, H, files):
    out = Image.new('RGB', (W, H)); x = y = 0
    for f in files:
        im = Image.open(f).convert('RGB'); out.paste(im, (x, y)); x += im.width
        if x >= W: x = 0; y += im.height
    return out
if sys.argv[1] == 'join': join(int(sys.argv[3]), int(sys.argv[4]), sys.argv[5:]).save(sys.argv[2])
else:
    D, name, W, H = sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]); F = sys.argv[6:]; n = len(F) // 3; a = [np.asarray(join(W, H, F[i * n:(i + 1) * n]), np.float32) / 255 for i in range(3)]
    (a[0] ** 2 * 0.5).astype(np.float32).tofile(f'{D}/{name}_air.f32'); (a[1].mean(-1) * 255 / 4.6 - 2).astype(np.float32).tofile(f'{D}/{name}_top.f32')
    r, g, b = a[2][..., 0], a[2][..., 1], a[2][..., 2]; blue = np.clip((b - np.maximum(r, g)) * 1.3 - 0.1, 0, 1); al = 1 - np.clip((g - np.maximum(r, b)) * 1.15 - 0.03, 0, 1); al = np.clip(al - blue, 0, 1) * (1 - np.clip(nd.maximum_filter(blue, size=7) * 1.5, 0, 1) * (b > r + .12)); al[al < 0.12] = 0; q = np.stack([r, g - (1 - al), b], -1) / np.maximum(al, 0.2)[..., None]; q[..., 1] = np.minimum(q[..., 1], np.maximum(q[..., 0], q[..., 2]))
    Image.fromarray((np.dstack([np.zeros((H, W, 3)), blue]) * 255).astype('u1'), 'RGBA').save(f'{D}/{name}_houses.png'); Image.fromarray((np.clip(np.dstack([q, al]), 0, 1) * 255).astype('u1'), 'RGBA').save(f'{D}/{name}_ink.png')
