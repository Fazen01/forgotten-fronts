"""What is stamped into the weapons, as small pictures for finish2.py: python tools/blender/stamps.py  (needs Pillow, so it runs outside Blender)
where: top/left/right, y = along the gun (towards the muzzle), z = height (left and right only), w = width in mm, turn: 0 = read from behind the gun (top) or from the side, 90 = read along the barrel."""
import os, sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P = os.path.join(os.environ.get('TEMP', '/tmp'), 'fh', 'guns'); W = 'C:/Windows/Fonts/'; FONT = dict(n=W + 'arialbd.ttf', s=W + 'times.ttf', b=W + 'arialbd.ttf', j=W + 'YuGothB.ttc', c=W + 'arial.ttf')
def st(lines, where, y, w, z=0, font='n', turn=0, gap=1.18, deep=1.0, x=0): return dict(lines=lines, where=where, y=y, z=z, w=w, font=font, turn=turn, gap=gap, deep=deep, x=x)
STAMPS = {}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stamps.txt'), encoding='utf8').read())
def draw(s):
    f = ImageFont.truetype(FONT[s['font']], 90); L = s['lines']; box = [f.getbbox(t) for t in L]; wd = max(b[2] - b[0] for b in box); H = int(90 * s['gap']); im = Image.new('L', (wd + 40, H * len(L) + 40), 0); d = ImageDraw.Draw(im)
    for i, (t, b) in enumerate(zip(L, box)): d.text(((im.width - (b[2] - b[0])) / 2 - b[0], 20 + i * H + (H - 90) / 2 - 6), t, fill=255, font=f)
    return im.filter(ImageFilter.GaussianBlur(2.2))
if __name__ == '__main__':
    out = {}
    for g, l in STAMPS.items():
        out[g] = []
        for i, s in enumerate(l): im = draw(s); f = os.path.join(P, f'stamp_{g}_{i}.png'); im.convert('RGB').save(f); out[g].append(dict(s, file=f, h=s['w'] * im.height / im.width))
    json.dump(out, open(os.path.join(P, 'stamps.json'), 'w')); print(sum(map(len, out.values())), 'stamps')
