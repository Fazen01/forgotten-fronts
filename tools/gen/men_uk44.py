"""British soldiers in Burma, 1945: the same clothes as in the desert (uk_color.webp), dyed jungle green. Skin, hair, boots and metal keep their colours.
python tools/gen/men_uk44.py"""
import os, numpy as np
from PIL import Image
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'assets', 'men')
a = np.asarray(Image.open(os.path.join(M, 'uk_color.webp')).convert('RGB')).astype(float) / 255; r, g, b = a[..., 0], a[..., 1], a[..., 2]; mx, mn = a.max(-1), a.min(-1); L = .30 * r + .59 * g + .11 * b
smooth = lambda e0, e1, x: np.clip((x - e0) / (e1 - e0), 0, 1) ** 2 * (3 - 2 * np.clip((x - e0) / (e1 - e0), 0, 1))
cloth = smooth(.045, .085, g - b) * smooth(.115, .075, r - g) * smooth(.0, .022, r - g) * smooth(.10, .20, L)  # khaki: green lies well above blue and close below red; skin is far redder
web = smooth(.02, .05, g - b) * smooth(.0, -.02, r - g) * smooth(.2, .3, L)  # belts and gaiters, blancoed grey-green: only a little darker
t = L[..., None] ** 1.12 * np.array([.735, .79, .57]) * .94; o = a + (t - a) * cloth[..., None] * .94; o = o + (o * np.array([.80, .84, .72]) - o) * (web * (1 - cloth))[..., None]
Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8)).save(os.path.join(M, 'uk44_color.webp'), quality=88, method=5); print('uk44', os.path.getsize(os.path.join(M, 'uk44_color.webp')) // 1024, 'kB', cloth.mean())
