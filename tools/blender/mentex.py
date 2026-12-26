"""Finish the soldiers' textures: fill the gaps between pieces and save small webp files."""
import os, sys, numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt
P = os.path.join(os.environ.get('TEMP', '/tmp'), 'fh', 'men'); O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'assets', 'men')
for s in sys.argv[1:] or ('fi', 'su'):
    for k, n, q in (('color', 2048, 86), ('normal', 1024, 90), ('orm', 512, 82)):
        a = np.load(os.path.join(P, f'{s}_{k}.npy')); hole = a[..., 3] < 128; i = edt(hole, return_distances=False, return_indices=True); c = a[..., :3][tuple(i)]
        if k == 'orm': c[..., 2] = 0
        if k == 'normal':  # wild directions at sharp rims (nostrils) would glint in the sun: no normal leans more than 45 degrees
            v = c[..., :2].astype(np.float32) / 127.5 - 1; l = np.hypot(v[..., 0], v[..., 1]); f = np.minimum(1, .7 / np.maximum(l, 1e-6)); v *= f[..., None]; z = np.sqrt(np.maximum(0, 1 - (v ** 2).sum(-1))); c = np.clip(np.dstack([v, z]) * 127.5 + 127.5 + .5, 0, 255).astype(np.uint8)
        im = Image.fromarray(c); im = im.resize((n, n), Image.LANCZOS) if im.size[0] != n else im; im.save(os.path.join(O, f'{s}_{k}.webp'), quality=q, method=5); im.save(os.path.join(P, f'{s}_{k}.png')); print(s, k, 'filled', round(100 * (1 - hole.mean())), '%', os.path.getsize(os.path.join(O, f'{s}_{k}.webp')) // 1024, 'KB')
