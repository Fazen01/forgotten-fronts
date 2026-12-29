"""Paints the maps for the M key from photographs of the real game taken from high above (tools/look/aerial.js).
   python tools/gen/sheets.py <folder with the photographs> front guadalcanal ...   writes public/assets/maps/<id>.avif and <id>.json
The light falls from the upper left on every map, whatever the sun does in the game: that is how relief on maps is read."""
import json, sys, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
SRC, IDS = sys.argv[1], sys.argv[2:]
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'public', 'assets', 'maps')
G = lambda a, s: nd.gaussian_filter(a, s, mode='nearest')
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, k): return a + (np.asarray(b, np.float32) - a) * k[..., None]
def rgb(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32) ** 2.2
def shift(a, dy, dx):
    """The picture moved by whole pixels; what comes in from outside is very low."""
    o = np.full_like(a, -1e3); H, W = a.shape; o[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = a[max(0, -dy):H + min(0, -dy), max(0, -dx):W + min(0, -dx)]; return o
def shadows(top, px, el, far):
    """How much sun reaches each spot when it comes from the upper left, el = its height as a tangent."""
    hi = np.full_like(top, -1e3); d = 1
    while d < far * px: k = max(1, round(d / 1.4142)); hi = np.maximum(hi, shift(top, k, k) - k * 1.4142 / px * el); d += max(1.5, d * 0.03)
    return 1 - step(0.05, 0.5, hi - top)
LOOK = { # gain: takes the blue of the sky out of the photograph; road, water (shallow, deep), roof: colour and how much of it; line: height lines; shade: colour of the shadows
    'front': dict(gain=(1.0, 0.985, 0.80), exposure=3.9, sat=0.9, road=('#8d7c6a', 0.62), water=('#a9bfca', '#7fa0b3', 0.85), roof=('#6b3426', 0.8), line='#5d6f86', shade=(0.60, 0.69, 0.85)),
    'kholm': dict(gain=(1.0, 0.985, 0.80), exposure=3.9, sat=0.9, road=('#8d7c6a', 0.62), water=('#a9bfca', '#7fa0b3', 0.85), roof=('#6b3426', 0.8), line='#5d6f86', shade=(0.60, 0.69, 0.85), even=3.2),
    'bigkholm': dict(gain=(1.0, 0.985, 0.80), exposure=3.9, sat=0.9, road=('#8d7c6a', 0.62), water=('#a9bfca', '#7fa0b3', 0.85), roof=('#6b3426', 0.8), line='#5d6f86', shade=(0.60, 0.69, 0.85), even=3.2),
    'raate': dict(gain=(1.0, 0.985, 0.80), exposure=3.9, sat=0.9, road=('#8d7c6a', 0.55), water=('#a9bfca', '#7fa0b3', 0.85), roof=('#6b3426', 0.8), line='#5d6f86', shade=(0.60, 0.69, 0.85), even=3.2),
    'stalingrad': dict(gain=(1.0, 0.935, 0.86), exposure=5.2, sat=0.72, road=('#b79c7c', 0.30), water=('#86a3ab', '#476979', 0.85), roof=('#6b3426', 0.25), line='#4a3a22', shade=(0.60, 0.67, 0.80), plain=5),
    'ruiskoski': dict(gain=(1.0, 0.97, 0.86), exposure=5.6, sat=0.80, road=('#d9c39a', 0.55), water=('#7fa4ae', '#3f6a7c', 0.85), roof=('#6b3426', 0.0), line='#4a3a22', shade=(0.62, 0.72, 0.80)),
    'suzhou': dict(gain=(1.0, 1.17, 0.66), exposure=8.5, sat=0.95, road=('#a59a8b', 0.0), water=('#6f929c', '#2f5061', 0.85), roof=('#6b3426', 0.0), line='#4a3a22', shade=(0.58, 0.66, 0.80), thin=True),
    'viipuri': dict(gain=(1.0, 0.97, 0.88), exposure=5.0, sat=0.85, road=('#a59a8b', 0.35), water=('#7d9fa8', '#3c6172', 0.85), roof=('#6b3426', 0.0), line='#4a3a22', shade=(0.60, 0.68, 0.80)),
    'huertgen': dict(gain=(1.0, 0.95, 0.88), exposure=6.6, sat=0.92, road=('#a98a63', 0.55), water=('#7fa0a6', '#3f6470', 0.85), roof=('#6b3426', 0.55), line='#4a3a22', shade=(0.62, 0.70, 0.80), plain=5),
    'bigwood': dict(gain=(1.0, 0.95, 0.88), exposure=6.6, sat=0.92, road=('#a98a63', 0.55), water=('#7fa0a6', '#3f6470', 0.85), roof=('#6b3426', 0.55), line='#4a3a22', shade=(0.62, 0.70, 0.80), plain=5),
    'greatwall': dict(gain=(1.0, 0.95, 0.86), exposure=4.7, sat=0.90, road=('#c9a878', 0.45), water=('#7fa0a6', '#3f6470', 0.85), roof=('#54585c', 0.45), line='#4a3a22', shade=(0.60, 0.68, 0.80), plain=5, under=(-21.4, -12.6, 21.4, 12.6)),
    'bigwall': dict(gain=(1.0, 0.95, 0.86), exposure=4.7, sat=0.90, road=('#c9a878', 0.45), water=('#7fa0a6', '#3f6470', 0.85), roof=('#54585c', 0.45), line='#4a3a22', shade=(0.60, 0.68, 0.80), plain=5, under=(-21.4, -12.6, 21.4, 12.6)),
    'alamein': dict(gain=(1.0, 0.83, 0.475), exposure=3.6, sat=1.12, road=('#fff6e2', 0.62), water=('#74c3bd', '#1f6a86', 0.9), roof=('#f4efe2', 0.35), line='#7a5c36', shade=(0.66, 0.65, 0.70), plain=(16, 17, 10, 18, 0, 3)),
    'palace': dict(gain=(1.0, 0.94, 0.80), exposure=4.6, sat=1.05, road=('#ecd9b0', 0.50), water=('#86a9ae', '#3b6472', 0.9), roof=('#7a2f28', 0.0), line='#6a4a22', shade=(0.62, 0.68, 0.80), plain=(0, 5, 7, 8, 9, 10)),
    'shanghai': dict(gain=(1.0, 0.97, 0.88), exposure=5.0, sat=0.95, road=('#a59a8b', 0.35), water=('#7d9fa8', '#2c4a66', 0.9), roof=('#54585c', 0.25), line='#4a3a22', shade=(0.60, 0.68, 0.80), plain=(0, 5, 7, 8, 9, 10)),
    'veerdam': dict(roofs=1, gain=(0.92, 1.0, 1.0), exposure=4.4, sat=0.95, road=('#d9b99a', 0.50), water=('#86a9ae', '#33586a', 0.9), roof=('#b8573a', 0.34), line='#5a4a2a', shade=(0.60, 0.68, 0.82), plain=(0, 5, 7, 8, 9, 10)),
    'lofoten': dict(roofs=1, gain=(1.16, 1.0, 0.64), exposure=4.2, sat=1.12, road=('#e6dcc4', 0.55), water=('#8fc0b8', '#2a6070', 0.88), roof=('#8a2f26', 0.10), line='#4a4a3a', shade=(0.60, 0.68, 0.82), plain=(0, 5, 7, 8, 9, 10)),
    'burma': dict(gain=(1.0, 0.92, 0.66), exposure=4.0, sat=1.10, road=('#f6dcc0', 0.55), water=('#6db9b2', '#2a6d84', 0.9), roof=('#f4efe2', 0.10), line='#7a5c36', shade=(0.62, 0.66, 0.76), plain=(0, 5, 7, 8, 9, 10)),
    'rodos': dict(gain=(1.0, 0.90, 0.64), exposure=4.0, sat=1.08, road=('#f6ecd6', 0.60), water=('#5fc2c6', '#17688f', 0.9), roof=('#f4efe2', 0.12), line='#7a5c36', shade=(0.62, 0.66, 0.76), plain=(0, 3, 5, 9, 16)),
    'wadi': dict(gain=(1.0, 0.885, 0.60), exposure=4.6, sat=1.0, road=('#f3dcb0', 0.62), water=('#6fb0a8', '#2c6f7c', 0.85), roof=('#efe6d4', 0.35), line='#6a4424', shade=(0.64, 0.64, 0.72), plain=(16, 17, 10, 18, 0, 3), mound=(-126, -32, -50, 32)),
    'bigwadi': dict(gain=(1.0, 0.885, 0.60), exposure=4.6, sat=1.0, road=('#f3dcb0', 0.62), water=('#6fb0a8', '#2c6f7c', 0.85), roof=('#efe6d4', 0.35), line='#6a4424', shade=(0.64, 0.64, 0.72), plain=(16, 17, 10, 0, 3), mound=(-126, -32, -50, 32)),
    'holland': dict(gain=(1.0, 0.95, 0.84), exposure=4.6, sat=0.95, road=('#d9c39a', 0.35), water=('#7fa4ae', '#3f6a7c', 0.85), roof=('#6b3426', 0.0), line='#4a3a22', shade=(0.62, 0.70, 0.80), thin=True, wade=True),
    'ratapiha': dict(gain=(1.0, 0.96, 0.88), exposure=4.4, sat=0.85, road=('#c9b48c', 0.35), water=('#7fa4ae', '#3f6a7c', 0.85), roof=('#6b3a2c', 0.0), line='#46382a', shade=(0.62, 0.68, 0.78), roads=(10,), wade=True),
    'suosaaret': dict(gain=(1.0, 0.98, 0.86), exposure=4.6, sat=0.9, road=('#c4ab7c', 0.45), water=('#5f7f84', '#2f4c52', 0.9), roof=('#4c4338', 0.0), line='#3a3526', shade=(0.60, 0.68, 0.76), roads=(1, 6), wade=True),
    'uzhok': dict(gain=(1.0, 0.95, 0.86), exposure=4.4, sat=0.85, road=('#c9ae80', 0.45), water=('#6f97a4', '#3c6475', 0.85), roof=('#6b4a34', 0.0), line='#41352a', shade=(0.60, 0.66, 0.76), roads=(1, 6), wade=True),
    'saline': dict(gain=(1.0, 0.96, 0.84), exposure=4.2, sat=0.85, road=('#d2bd92', 0.55), water=('#6f97a4', '#3c6475', 0.85), roof=('#7d4436', 0.0), line='#41352a', shade=(0.62, 0.66, 0.76), roads=(17,), wade=False),
    'bocage': dict(gain=(1.0, 0.95, 0.84), exposure=4.6, sat=0.95, road=('#cdb48a', 0.5), water=('#7fa4ae', '#3f6a7c', 0.85), roof=('#6b3426', 0.0), line='#4a3a22', shade=(0.62, 0.70, 0.80), roads=(6, 17), wade=True),
    'marmo': dict(gain=(1.0, 0.95, 0.84), exposure=4.4, sat=0.95, road=('#c9a878', 0.40), water=('#7fa4ae', '#3f6a7c', 0.85), roof=('#8a4a30', 0.0), line='#4a3a22', shade=(0.62, 0.70, 0.82), plain=5, mound=(-68, -80, 59, 69)),
    'penger': dict(gain=(1.0, 0.985, 0.80), exposure=3.9, sat=0.9, road=('#8d7c6a', 0.55), water=('#a9bfca', '#7fa0b3', 0.85), roof=('#6b3426', 0.8), line='#5d6f86', shade=(0.60, 0.69, 0.85), even=3.2),
    'provence': dict(gain=(1.0, 0.95, 0.84), exposure=4.4, sat=0.92, road=('#ecd9ae', 0.45), water=('#7fa4ae', '#3f6a7c', 0.85), roof=('#a5532f', 0.0), line='#5a3a1e', shade=(0.62, 0.68, 0.82), plain=5),
    'telakka': dict(gain=(1.0, 0.95, 0.86), exposure=4.6, sat=0.92, road=('#b9a688', 0.40), water=('#7fa0a6', '#3f6470', 0.85), roof=('#6b3426', 0.0), line='#4a3a22', shade=(0.62, 0.70, 0.80), plain=5),
    'guadalcanal': dict(gain=(1.0, 0.95, 0.85), exposure=6.5, sat=0.82, road=('#b08a60', 0.45), water=('#6fb0b4', '#2b6c86', 0.35), roof=('#6b3426', 0.0), line='#3a3a1c', shade=(0.60, 0.72, 0.78)),
}
LIKE = dict(range='front', village='front', meadow='ruiskoski', summer='ruiskoski', hamlet='ruiskoski', kortteli='viipuri', jungle='guadalcanal', laiva='guadalcanal', saari='guadalcanal')
def paint(name):
    I = json.load(open(f'{SRC}/{name}.json', encoding='utf8')); W, H, px, n = I['W'], I['H'], I['px'], I['n']; L = LOOK[LIKE.get(name, name)]; f32 = lambda k, s: np.fromfile(f'{SRC}/{name}_{k}.f32', np.float32).reshape(s)
    air, top = f32('air', (H, W, 3)), f32('top', (H, W)); hg, wg = f32('h', (n, n)), f32('wet', (n, n)); surf = np.fromfile(f'{SRC}/{name}_surf.u8', np.uint8).reshape(n, n)
    zz, xx = np.mgrid[0:H, 0:W].astype(np.float32); u = (I['box'][0] + (xx + .5) / px + I['size'] / 2) / I['cell']; v = (I['box'][1] + (zz + .5) / px + I['size'] / 2) / I['cell']; at = lambda g, o=1: nd.map_coordinates(g.astype(np.float32), [v, u], order=o, mode='nearest')
    ground = at(G(hg, 0.7), 3); alpha = lambda k: np.asarray(Image.open(f'{SRC}/{name}_{k}.png').convert('RGBA'), np.float32) / 255; houses = alpha('houses')[..., 3]; ink = alpha('ink')
    if L.get('thin'): top = nd.median_filter(top, 3)  # ropes and seams in the water, one pixel wide
    if 'plain' in L: near = step(0.75, 0.4, np.abs(G(top, 1.2) - ground)); top = top + (ground - top) * near  # heights that came as a grey picture have steps
    if 'mound' in L:  # a hill of clay with rooms in it: the ground under it has their shape, but one sees the hill
        X = I['box'][0] + xx / px; Z = I['box'][1] + zz / px; q = L['mound']; m = G(((X > q[0]) & (X < q[2]) & (Z > q[1]) & (Z < q[3])).astype(np.float32), 9)
        flat = G(top, 7); flat = np.where(np.abs(flat - top) < 0.45, flat, top); top = top + (flat - top) * m; ground = ground + (G(np.maximum(top, G(nd.maximum_filter(top[::4, ::4], 25), 3).repeat(4, 0).repeat(4, 1)[:H, :W] - 0.6), 9) - ground) * m
    if 'plain' in L: k = G((at(np.isin(surf, L['plain'])) * (top - ground < 0.35) * (1 - houses)).astype(np.float32), 1.5)[..., None]; air = air + (np.stack([G(air[..., i], 14) for i in range(3)], -1) * (0.85 + 0.15 * air.mean(-1, keepdims=True) / np.maximum(G(air.mean(-1), 14)[..., None], 1e-3)) - air) * k  # the picture of the grass repeats every few metres
    c = air * np.array(L['gain'], np.float32) * L['exposure']
    # --- light: the shape of the land strongly, houses and trees from the photograph's heights
    el = 0.78; sun = np.array([-1, -1, 0], np.float32) / 2 ** .5; k = 1 / (1 + el * el) ** .5
    def lit(z, more):
        gy, gx = np.gradient(z, 1 / px); gx, gy = gx * more, gy * more; return np.clip((gx + gy) / 2 ** .5 * k + el * k, 0, None) / np.sqrt(1 + gx * gx + gy * gy) / (el * k)
    land = lit(G(ground, px * 0.8), 2.2); thing = lit(G(top, 0.9), 0.9); free = G(shadows(G(top, 0.6), px, 1.5, 24), 0.8)
    deep = np.clip((G(top, px * 1.2) - top) / 5, 0, 1) * 0.35
    light = (0.46 + 0.54 * np.clip(thing, 0, 1.7) * free) * np.clip(land, 0.45, 1.35) ** 0.9 * (1 - deep)
    dark = 1 - np.clip(light, 0, 1); shade = np.array(L['shade'], np.float32)
    # --- roads and water get their own colour, so that they can be read at a glance
    town, green = I['town'], I['summer']; road = at(G(np.isin(surf, L.get('roads') or ((11, 13) if town else (6 if green else 1,))).astype(np.float32), 0.8)); wet = at(G((wg > 0).astype(np.float32) if green else (surf == 2).astype(np.float32), L.get('even', 0.8)))
    road = road * (1 - houses * L.get('roofs', 0)); r = step(0.4, 0.62, road); rim = step(0.2, 0.45, road) * (1 - r); c = mix(c, rgb(L['road'][0]) , r * L['road'][1]); c = c * (1 - 0.35 * rim[..., None])
    w = step(0.42, 0.56, wet); inner = step(0.5, 1.0, at(G((wet_mask(wg, surf, green)).astype(np.float32), 3.0))); wade = step(0.1, 0.95, at(G(wg, 0.8))) if L.get('wade') else 1; inner = inner * wade; col = rgb(L['water'][0]) + (rgb(L['water'][1]) - rgb(L['water'][0])) * inner[..., None]; ripple = c / np.maximum(G(c.mean(-1), 6), 1e-3)[..., None]; bare = w * (1 - step(0.25, 0.6, top - ground - 0.2)); c = mix(c, col * (0.6 + 0.4 * ripple), bare * L['water'][2] * (0.3 + 0.7 * wade))  # wade: how deep it is can be seen, where one can walk through it
    # --- roofs
    hs = step(0.3, 0.7, houses); lum = c.mean(-1); c = mix(c, rgb(L['roof'][0]) * (0.35 + 0.65 * (lum / max(1e-3, np.median(lum[hs > 0.5]) if hs.any() else 1)))[..., None], hs * L['roof'][1])
    c = c * (shade + (1 - shade) * (1 - dark)[..., None]) * np.maximum(light, 0.30)[..., None]
    # --- height lines, every 2 m
    g = G(ground, px * 1.0); gy, gx = np.gradient(g); steep = np.hypot(gx, gy) + 1e-6; lv = g / 2; d = np.abs(lv - np.round(lv)) * 2 / steep; five = (np.round(lv) % 5 == 0); line = np.clip((2.6 if px >= 6 else 2.0) * (1 + five * 0.7) - d, 0, 1) * step(0.002, 0.008, steep) * (1 - w) * (1 - r) * (1 - hs); c = mix(c, rgb(L['line']), G(line, 0.7) * (0.26 + 0.18 * five))
    # --- dark line round houses, and the signs of a map
    edge = np.clip(nd.maximum_filter(houses, size=5) - houses, 0, 1); c = mix(c, rgb('#1c1512'), G(edge, 0.6) * 0.85)
    # --- to screen colours: soft shoulder, colour strength, paper
    c = 1 - np.exp(-np.clip(c, 0, None) * 1.55); l = (c * np.array([.2126, .7152, .0722], np.float32)).sum(-1, keepdims=True); c = np.clip(l + (c - l) * L['sat'], 0, 1) ** (1 / 2.2)
    a = ink[..., 3:] * 0.9
    if 'under' in L: X = I['box'][0] + xx / px; Z = I['box'][1] + zz / px; q = L['under']; a = a * (1 - 0.62 * ((X > q[0]) & (X < q[2]) & (Z > q[1]) & (Z < q[3])))[..., None]  # a railway in its tunnel shows faintly through what stands above it
    c = c * (1 - a) + ink[..., :3] * a
    rng = np.random.default_rng(3); grain = G(rng.normal(size=(H, W)).astype(np.float32), 0.7) * 0.018 + nd.zoom(G(rng.normal(size=(H // 16 + 2, W // 16 + 2)).astype(np.float32), 1.5), 16, order=1)[:H, :W] * 0.02; c = c * (1 + grain[..., None])
    im = Image.fromarray((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)); return im, I
def wet_mask(wg, surf, green): return wg > 0 if green else surf == 2
os.makedirs(OUT, exist_ok=True); LIST = os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'ui', 'sheets.json')
for name in IDS:
    im, I = paint(name); im.save(f'{SRC}/../{name}_sheet.png'); real = name not in LIKE; im.save(f'{OUT}/{name}.avif', quality=62 if real else 52, speed=3); small = im.copy(); small.thumbnail((1000, 1000), Image.LANCZOS); small.save(f'{OUT}/{name}_s.avif', quality=55, speed=3); print(name, im.size, round(os.path.getsize(f'{OUT}/{name}.avif') / 1e3), 'kB', flush=True)
    done = json.load(open(LIST, encoding='utf8')) if os.path.exists(LIST) else {}; done[name] = {k: I[k] for k in ('box', 'mark', 'posts', 'words')}; open(LIST, 'w', encoding='utf8', newline='\n').write('{\n' + ',\n'.join(f'  {json.dumps(k)}: {json.dumps(done[k], ensure_ascii=False)}' for k in sorted(done)) + '\n}\n')
