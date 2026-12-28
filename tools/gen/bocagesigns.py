"""Paints the signs of the hedge country (made-up names) and writes public/assets/textures/normankyltit.webp + _n.webp.   python tools/gen/bocagesigns.py"""
import sys, os, glob, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eifel import *
from PIL import ImageDraw, ImageFont
def font(px, bold=True):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 'C:/Windows/Fonts/arialbd.ttf', *glob.glob('/usr/share/fonts/**/*Bold.ttf', recursive=True)):
        if os.path.exists(p): return ImageFont.truetype(p, px)
    return ImageFont.load_default(px)
def paint():
    n = 1024; im = Image.new('RGB', (n, n), (120, 100, 78)); d = ImageDraw.Draw(im); cream, blue, ink, wood = (226, 220, 200), (30, 52, 104), (32, 30, 28), (128, 104, 78)
    def board(x, y, w, h, c, edge=None): d.rectangle([x, y, x + w - 1, y + h - 1], fill=c); edge and d.rectangle([x + 5, y + 5, x + w - 6, y + h - 6], outline=edge, width=5)
    def text(cx, cy, t, px, c, wide=9999):
        f = font(px)
        while f.getlength(t) > wide: px -= 2; f = font(px)
        d.text((cx, cy), t, font=f, fill=c, anchor='mm')
    for i, t in enumerate(('LA FERME', 'LE MOULIN', "L'ÉGLISE", 'LE PRESSOIR', 'LE CARREFOUR', 'LE CLOS', 'LA GRANDE PRAIRIE', 'LA ROUTE')): x, y = (i % 2) * 512, (i // 2) * 88; board(x, y, 512, 88, cream, blue); text(x + 256, y + 45, t, 58, blue, 440)
    board(0, 352, 1024, 128, (92, 34, 28), cream); text(512, 418, 'AU BON CIDRE  ·  CAFÉ', 84, cream, 940); board(0, 480, 512, 128, cream, blue); text(256, 545, 'CIDRE  CALVADOS', 60, blue, 440); board(512, 480, 512, 128, wood); text(768, 545, 'MINEN', 92, ink)
    board(0, 608, 512, 96, (232, 226, 210)); text(256, 657, 'MINES CLEARED TO HEDGES', 60, ink, 470); board(512, 608, 512, 96, (70, 78, 48)); text(768, 657, 'U.S. ARMY  52174', 60, (224, 220, 200), 440)
    a = np.asarray(im, float) / 255; g = norm01(fnoise(n, 1.8, 71, lo=4)); f = norm01(fnoise(n, 1.3, 72, lo=20)); a *= (.84 + .20 * g)[..., None]; w = smooth(.80, .92, f * .6 + g * .45)[..., None]; a = a * (1 - w * .55) + np.array([.36, .30, .23]) * w * .55; save('normankyltit', a); nrm('normankyltit', f * .3 + w[..., 0] * -.4, 3)
if __name__ == '__main__': paint()
