"""Two kinds of ground for the Red Gorge out of pictures painted earlier (tools/gen/hills_ground.py and its sisters): grass burnt by the August sun, and bare ochre earth.
python tools/gen/provence_ground.py"""
import os, numpy as np
from PIL import Image
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'assets', 'textures')
def load(n): im = Image.open(os.path.join(T, n + '.webp')); return np.asarray(im.convert('RGB'), float) / 255, im.size
def save(a, n): Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(os.path.join(T, n + '.webp'), quality=88, method=5)  # their bumps are those of h_grass and h_earth, see Terrain.ts
g, _ = load('h_grass'); d, _ = load('h_dry'); l = g.mean(2, keepdims=True) / g.mean(); straw = np.array([.50, .43, .235]) * l ** 1.15; save(.52 * straw + .18 * g * np.array([1.5, 1.05, .9]) + .30 * d, 'o_grass')
p, _ = load('h_earth'); l = p.mean(2, keepdims=True) / p.mean(); q, _ = load('h_path'); m = q.mean(2, keepdims=True) / q.mean(); big = np.clip((m - .92) * 4, 0, 1); save((np.array([.70, .37, .155]) * (1 - big) + np.array([.80, .53, .25]) * big) * (.62 + .38 * l) * (.55 + .45 * m), 'o_ochre')
print([os.path.getsize(os.path.join(T, n + '.webp')) // 1024 for n in ('o_grass', 'o_ochre')], 'KB')
