"""What is stamped into the weapons, as small pictures for finish2.py: python tools/blender/stamps.py  (needs Pillow, so it runs outside Blender)
where: top/left/right, y = along the gun (towards the muzzle), z = height (left and right only), w = width in mm, turn: 0 = read from behind the gun (top) or from the side, 90 = read along the barrel."""
import os, sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P = os.path.join(os.environ.get('TEMP', '/tmp'), 'fh', 'guns'); W = 'C:/Windows/Fonts/'; FONT = dict(n=W + 'arialbd.ttf', s=W + 'times.ttf', b=W + 'arialbd.ttf', j=W + 'YuGothB.ttc', c=W + 'arial.ttf')
def st(lines, where, y, w, z=0, font='n', turn=0, gap=1.18, deep=1.0, x=0): return dict(lines=lines, where=where, y=y, z=z, w=w, font=font, turn=turn, gap=gap, deep=deep, x=x)
STAMPS = {}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stamps.txt'), encoding='utf8').read())
# Our own letters, drawn with a few straight strokes as with an engraving needle (4 wide, 6 high): font='own' needs no font from anywhere
OWN = {'0': '10 30 41 45 36 16 05 01 10', '1': '11 20 26|16 36', '2': '01 10 30 41 42 06 46', '3': '01 10 30 41 42 33 44 45 36 16 05|13 33', '4': '30 04 44|33 36', '5': '40 00 02 32 43 45 36 06', '6': '41 30 10 01 05 16 36 45 44 33 13 04', '7': '00 40 16', '8': '10 30 41 42 33 13 02 01 10|13 04 05 16 36 45 44 33', '9': '05 16 36 45 41 30 10 01 02 13 33 42', 'Е': '40 00 06 46|03 33', 'А': '06 20 46|14 34', 'г': '06 02 32'}
def own(t):
    """Line of our own letters as a picture, 90 high like the others."""
    k = 13; im = Image.new('L', (max(1, len(t)) * 5 * k + 40, 6 * k + 60), 0); d = ImageDraw.Draw(im)
    for i, ch in enumerate(t):
        for l in OWN.get(ch, '').split('|'): d.line([(20 + (i * 5 + int(q[0])) * k, 20 + int(q[1]) * k) for q in l.split()], fill=255, width=10, joint='curve') if l else None
    return im
def draw(s):
    if s['font'] == 'own': return own(s['lines'][0]).filter(ImageFilter.GaussianBlur(1.6))
    f = ImageFont.truetype(FONT[s['font']], 90); L = s['lines']; box = [f.getbbox(t) for t in L]; wd = max(b[2] - b[0] for b in box); H = int(90 * s['gap']); im = Image.new('L', (wd + 40, H * len(L) + 40), 0); d = ImageDraw.Draw(im)
    for i, (t, b) in enumerate(zip(L, box)): d.text(((im.width - (b[2] - b[0])) / 2 - b[0], 20 + i * H + (H - 90) / 2 - 6), t, fill=255, font=f)
    return im.filter(ImageFilter.GaussianBlur(2.2))
if __name__ == '__main__':
    f = os.path.join(P, 'stamps.json'); only = sys.argv[1:]; out = json.load(open(f)) if only and os.path.exists(f) else {}  # names of weapons: just those
    for g, l in STAMPS.items():
        if only and g not in only: continue
        out[g] = []
        for i, s in enumerate(l): im = draw(s); f = os.path.join(P, f'stamp_{g}_{i}.png'); im.convert('RGB').save(f); out[g].append(dict(s, file=f, h=s['w'] * im.height / im.width))
    json.dump(out, open(os.path.join(P, 'stamps.json'), 'w')); print(sum(map(len, out.values())), 'stamps')
