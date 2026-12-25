"""Painted signs for the tanks: star and numbers with see-through ground, written next to the other work files."""
import os, math
from PIL import Image, ImageDraw, ImageFont
P = os.path.join(os.environ.get('TEMP', '/tmp'), 'fh', 'guns'); N = 512
im = Image.new('RGBA', (N, N)); d = ImageDraw.Draw(im); pt = lambda r, a: (N / 2 + r * math.sin(a), N * .52 - r * math.cos(a)); star = [pt(N * (.47 if i % 2 == 0 else .18), i * math.pi / 5) for i in range(10)]
d.polygon(star, fill=(150, 18, 14, 255)); im.save(os.path.join(P, 'star.png'))
for name, txt, col in (('num_su', '47', (150, 18, 14, 255)), ('num_fi', 'R-668', (230, 231, 228, 255)), ('num_t34', '326', (222, 220, 210, 255)), ('num_stug', 'Ps.531-19', (214, 214, 204, 255))):
    im = Image.new('RGBA', (N, N // 2)); d = ImageDraw.Draw(im); s = 250
    while True:
        f = ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', s); b = d.textbbox((0, 0), txt, font=f)
        if b[2] - b[0] < N * .9: break
        s -= 6
    d.text((N / 2 - (b[0] + b[2]) / 2, N / 4 - (b[1] + b[3]) / 2), txt, font=f, fill=col, stroke_width=2, stroke_fill=col); im.save(os.path.join(P, name + '.png'))
