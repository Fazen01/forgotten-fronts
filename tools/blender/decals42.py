"""Painted signs for the desert tanks, drawn line by line: numbers, the plain straight cross, squadron signs. Written next to the other work files."""
import os, math
from PIL import Image, ImageDraw
P = os.path.join(os.environ.get('TEMP', '/tmp'), 'fh', 'guns'); os.makedirs(P, exist_ok=True); K = 4
# digits as strokes in a box 0..4 wide, 0..7 high (y down)
D = {'0': [[(1, 0), (3, 0), (4, 1), (4, 6), (3, 7), (1, 7), (0, 6), (0, 1), (1, 0)]], '1': [[(.8, 1.2), (2.2, 0), (2.2, 7)]], '2': [[(0, 1.2), (1, 0), (3, 0), (4, 1), (4, 2.6), (0, 7), (4, 7)]], '3': [[(0, .9), (1, 0), (3, 0), (4, 1), (4, 2.4), (3, 3.3), (1.6, 3.3)], [(3, 3.3), (4, 4.2), (4, 6), (3, 7), (1, 7), (0, 6.1)]], '4': [[(3, 7), (3, 0), (0, 4.8), (4, 4.8)]], '5': [[(3.8, 0), (.3, 0), (.1, 3), (2.8, 2.9), (4, 3.9), (4, 6), (3, 7), (1, 7), (0, 6.1)]], '6': [[(3.6, 0), (1.6, 0), (0, 2.6), (0, 6), (1, 7), (3, 7), (4, 6), (4, 4.2), (3, 3.2), (.2, 3.2)]], '7': [[(0, 0), (4, 0), (1.4, 7)]], '8': [[(1, 0), (3, 0), (4, .9), (4, 2.4), (3, 3.3), (1, 3.3), (0, 2.4), (0, .9), (1, 0)], [(1, 3.3), (0, 4.2), (0, 6), (1, 7), (3, 7), (4, 6), (4, 4.2), (3, 3.3)]], '9': [[(3.8, 3.8), (1, 3.8), (0, 2.8), (0, 1), (1, 0), (3, 0), (4, 1), (4, 4.4), (2.4, 7), (.4, 7)]]}
def new(w, h): im = Image.new('RGBA', (w * K, h * K)); return im, ImageDraw.Draw(im)
def save(im, n): im.resize((im.width // K, im.height // K), Image.LANCZOS).save(os.path.join(P, n + '.png'))
def digits(d, txt, x, y, h, col, w, edge=None, ew=0):
    s = h / 7
    for q, c, t in ([(0, edge, w + ew * 2)] if edge else []) + [(1, col, w)]:
        for i, ch in enumerate(txt):
            for line in D[ch]:
                pts = [(x + i * 5.7 * s + a * s, y + b * s) for a, b in line]; d.line(pts, fill=c, width=int(t), joint='curve'); [d.ellipse((a - t / 2, b - t / 2, a + t / 2, b + t / 2), fill=c) for a, b in pts]
def wide(txt, h): return (len(txt) * 5.7 - 1.7) * h / 7
W, B, R, Y, BL = (222, 216, 200, 255), (22, 21, 20, 255), (132, 26, 18, 255), (196, 160, 52, 255), (40, 66, 104, 255)
def number(name, txt, col, edge): im, d = new(512, 256); h = 170 * K; digits(d, txt, (512 * K - wide(txt, h)) / 2, 43 * K, h, col, 26 * K, edge, 8 * K); save(im, name)
number('dak_312', '312', R, W); number('dak_431', '431', B, W)
im, d = new(256, 256); a, b = 20 * K, 236 * K; c = 128 * K; q = 34 * K; e = 13 * K  # straight cross: black bars, white edges beside them
for f in ((c - q, a, c + q, b), (a, c - q, b, c + q)): d.rectangle(f, fill=W)
for f in ((c - q + e, a, c + q - e, b), (a, c - q + e, b, c + q - e)): d.rectangle(f, fill=B)
save(im, 'cross42')
im, d = new(256, 256)
for i, c in enumerate((R, W, R)): d.rectangle(((8 + i * 80) * K, 60 * K, (88 + i * 80) * K, 196 * K), fill=c)
save(im, 'flash42')
def sign(name, kind, txt, col):
    im, d = new(256, 256); t = 15 * K; c = 128 * K; r = 108 * K
    if kind == 'ring': d.ellipse((c - r, c - r, c + r, c + r), outline=col, width=t)
    if kind == 'square': d.rectangle((c - r * .84, c - r * .84, c + r * .84, c + r * .84), outline=col, width=t)
    if kind == 'tri': p = [(c, c - r * 1.05), (c + r * 1.08, c + r * .84), (c - r * 1.08, c + r * .84), (c, c - r * 1.05), (c + r * 1.08, c + r * .84)]; d.line(p, fill=col, width=t, joint='curve')
    h = (62 if kind == 'tri' else 96) * K; digits(d, txt, c - wide(txt, h) / 2, c - h / 2 + (28 * K if kind == 'tri' else 0), h, col, (12 if kind == 'tri' else 15) * K); save(im, name)
sign('sq_tri', 'tri', '14', Y); sign('sq_ring', 'ring', '3', R); sign('sq_square', 'square', '22', W)
