"""Last touch on the painted soldiers after the bake: skin tone, eyes and how strong the cloth's colour is. Does nothing to a picture it has already touched. Run: python tools/blender/mentint.py jp us"""
import sys, numpy as np
from PIL import Image
# skin: times this; eyes: this colour where they are blue; cloth: times this, and how much of its colour stays
HOW = {'jp': dict(skin=(.93, .91, .82), eye=(46, 29, 18), cloth=(.86, .88, .90), keep=.86), 'us': dict(skin=(.95, .94, .88), eye=None, cloth=(.92, .92, .90), keep=.94)}
for n in sys.argv[1:]:
    p = f'public/assets/men/{n}_color.webp'; im = Image.open(p); ex = im.getexif()
    if ex.get(270) == 'tinted': print(n, 'already done'); continue
    a = np.asarray(im.convert('RGB')).astype(np.float32); R, G, B = (a[..., k] for k in range(3)); h = HOW[n]; ss = lambda e0, e1, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - e0) / (e1 - e0), 0, 1))
    skin = ss(1.18, 1.30, R / (G + 1)) * ss(.74, .82, B / (G + 1)) * ss(70, 100, R); blue = ss(1.0, 1.12, B / (R + 1)) * ss(20, 45, B) * (h['eye'] is not None); g = a.mean(2, keepdims=True); cloth = (g + (a - g) * h['keep']) * np.array(h['cloth']); o = cloth * (1 - skin[..., None]) + a * np.array(h['skin']) * skin[..., None]
    if h['eye']: o = o * (1 - blue[..., None]) + np.array(h['eye']) * (.6 + .4 * g / 90) * blue[..., None]
    ex[270] = 'tinted'; Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(p, quality=88, method=6, exif=ex); print(n, f'skin {skin.mean():.3f} blue {blue.mean():.4f}')
