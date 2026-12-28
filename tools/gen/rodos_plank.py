"""Plain painted wood of the Greek island for boats, frames, tables and posts: only grain, brush marks and small chips, no joints. The grain runs along u. python tools/gen/rodos_plank.py"""
import os, numpy as np
from PIL import Image
from scipy import ndimage as nd
N = 512; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'assets', 'textures')
f = lambda s, k: (lambda a: (a - a.mean()) / a.std())(nd.gaussian_filter(np.random.default_rng(k).normal(size=(N, N)), s, mode='wrap'))
big, mid, fine, grain, hair = f(40, 1), f(7, 2), f(1.2, 3), f((1.0, 34), 4), f((.6, 9), 5)
chip = np.clip((.55 * f((3.2, 9), 6) + .50 * mid + .28 * fine + .22 * grain - 1.62) * 3.4, 0, 1); edge = np.clip(nd.gaussian_filter(chip, 1.6) - chip, 0, 1)
paint = np.array([.92, .925, .92]) * (1 + .028 * big + .018 * mid + .024 * grain + .012 * hair)[..., None]; bare = np.array([.66, .56, .44]) * (1 + .12 * grain + .06 * hair)[..., None]
c = np.clip((paint * (1 - chip[..., None]) + bare * chip[..., None]) * (1 - .5 * edge)[..., None], 0, 1); h = (.35 * grain + .18 * hair - 1.6 * nd.gaussian_filter(chip, .7)) * .55
gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2; n = np.dstack([-gx, gy, np.full_like(h, .9)]); n /= np.linalg.norm(n, axis=-1, keepdims=True)
Image.fromarray((c * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, 'gr_plank.webp'), quality=84, method=6); Image.fromarray(((n * .5 + .5) * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, 'gr_plank_n.webp'), quality=86, method=6); print('gr_plank', c.mean((0, 1)))
