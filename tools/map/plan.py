"""Draws the plan of a map for people: heights and rooms from slices.test.ts, the ways in the colours of their kinds, flags, camps, landmarks, sight lines.
python tools/map/plan.py slices.json plan.json out.png [pixels per metre]
plan.json: {title, box: [x0, z0, x1, z1], ways: [{kind: open|cover|house|under|high, p: [[x, z], ...]}], marks: [[name, x, z]], sights: [[x, z, x, z]], levels: [[name of the floor drawn in the corner, y0, y1, [x0, z0, x1, z1]]]}"""
import json, sys, math
from PIL import Image, ImageDraw, ImageFont
d, p = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])); K = float(sys.argv[4]) if len(sys.argv) > 4 else 4; b = p['box']; c = d['cell'] / 2
def font(s):
    for n in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        try: return ImageFont.truetype(n, s)
        except OSError: pass
    return ImageFont.load_default(s)
ys = sorted(v[2] for v in d['cells'] if b[0] <= v[0] <= b[2] and b[1] <= v[1] <= b[3]); lo, hi = ys[len(ys) // 50], ys[-len(ys) // 200]
stops = [(0, (96, 128, 92)), (.25, (142, 160, 104)), (.5, (196, 184, 126)), (.75, (222, 206, 172)), (1, (248, 246, 240))]
def col(y):
    t = min(1, max(0, (y - lo) / (hi - lo)))
    for (a, u), (e, v) in zip(stops, stops[1:]):
        if t <= e: q = (t - a) / (e - a); return tuple(int(u[i] + (v[i] - u[i]) * q) for i in range(3))
KIND = {'open': ((214, 120, 20), 'open and quick'), 'cover': ((38, 120, 50), 'slow, behind cover'), 'house': ((150, 40, 130), 'through houses'), 'under': ((30, 70, 190), 'under the ground'), 'high': ((200, 30, 40), 'over the height')}
def paint(box, k, y0=-99, y1=999):
    im = Image.new('RGB', (int((box[2] - box[0]) * k), int((box[3] - box[1]) * k)), (58, 58, 60)); D = ImageDraw.Draw(im)
    for x, z, y, _ in sorted(d['cells'], key=lambda v: v[2]):
        if y0 <= y <= y1 and box[0] <= x <= box[2] and box[1] <= z <= box[3]: a, e = (x - box[0]) * k, (z - box[1]) * k; g = col(y); g = tuple(int(v * (.93 if int(y) % 2 else 1)) for v in g); D.rectangle((a - c * k, e - c * k, a + c * k, e + c * k), fill=g)
    return im, D
def text(D, x, y, s, f, fill=(20, 20, 24), anchor='mm'): D.text((x, y), s, font=f, fill=fill, anchor=anchor, stroke_width=3, stroke_fill=(255, 255, 255))
def ways(D, box, k, w=5):
    for q in p['ways']:
        l = [((x - box[0]) * k, (z - box[1]) * k) for x, z in q['p']]; g = KIND[q['kind']][0]
        for (ax, ay), (bx, by) in zip(l, l[1:]):
            n = math.hypot(bx - ax, by - ay)
            if q['kind'] == 'under':
                for i in range(0, int(n), 16): t, u = i / n, min(1, (i + 9) / n); D.line((ax + (bx - ax) * t, ay + (by - ay) * t, ax + (bx - ax) * u, ay + (by - ay) * u), fill=g, width=w)
            else: D.line((ax, ay, bx, by), fill=g, width=w)
        for (ax, ay), (bx, by) in (l[1::-1], l[-2:]) if len(l) > 1 else (): t = math.atan2(by - ay, bx - ax); D.polygon([(bx + 7 * math.cos(t), by + 7 * math.sin(t))] + [(bx - 10 * math.cos(t + s * .55), by - 10 * math.sin(t + s * .55)) for s in (1, -1)], fill=g)
im, D = paint(b, K); ways(D, b, K); at = lambda x, z: ((x - b[0]) * K, (z - b[1]) * K)
for x0, z0, x1, z1 in p.get('sights', []):
    (ax, ay), (bx, by) = at(x0, z0), at(x1, z1); n = math.hypot(bx - ax, by - ay)
    for i in range(0, int(n), 12): t = i / n; D.ellipse((ax + (bx - ax) * t - 1.6, ay + (by - ay) * t - 1.6, ax + (bx - ax) * t + 1.6, ay + (by - ay) * t + 1.6), fill=(20, 20, 20))
for f in d['flags']: x, y = at(f['x'], f['z']); r = f['r'] * K; D.ellipse((x - r, y - r, x + r, y + r), outline=(190, 20, 30), width=4); D.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(190, 20, 30))
for i, f in enumerate(d['camps']): x, y = at(f['x'], f['z']); g = ((40, 80, 180), (90, 90, 90))[i]; D.rectangle((x - 11, y - 11, x + 11, y + 11), fill=g, outline=(255, 255, 255), width=3); text(D, x, y + 24, p.get('camps', ['Camp', 'Camp'])[i], font(17))
for n, x, z in p.get('marks', []): x, y = at(x, z); text(D, x, y, n, font(15), (60, 60, 66))
for f in d['flags']: x, y = at(f['x'], f['z']); text(D, x, y - f['r'] * K - 13, f['n'], font(21), (150, 10, 20))
low = [(n, *paint(q, K * .95, y0, y1), q) for n, y0, y1, q in p.get('levels', [])]; foot = max([i.height for _, i, _, _ in low] + [0]) + (56 if low else 0); wide = max(im.width, 8 + sum(i.width + 20 for _, i, _, _ in low), 1560); out = Image.new('RGB', (wide, im.height + 96 + foot), (250, 249, 245)); out.paste(im, ((wide - im.width) // 2, 52)); O = ImageDraw.Draw(out); O.text((14, 26), p['title'], font=font(24), fill=(20, 20, 24), anchor='lm'); y = im.height + 74; x = 14
for k, (g, n) in KIND.items():
    if any(q['kind'] == k for q in p['ways']): O.line((x, y, x + 34, y), fill=g, width=6); O.text((x + 42, y), n, font=font(16), fill=(30, 30, 34), anchor='lm'); x += 62 + O.textlength(n, font=font(16))
O.ellipse((x, y - 9, x + 18, y + 9), outline=(190, 20, 30), width=4); O.text((x + 26, y), 'flag', font=font(16), fill=(30, 30, 34), anchor='lm'); x += 84
if p.get('sights'): [O.ellipse((x + i * 9, y - 2, x + i * 9 + 4, y + 2), fill=(20, 20, 20)) for i in range(4)]; O.text((x + 44, y), 'long view', font=font(16), fill=(30, 30, 34), anchor='lm'); x += 150
O.line((x, y, x + 50 * K, y), fill=(20, 20, 24), width=3); O.text((x + 50 * K + 8, y), '50 m   (dark = low, light = high)', font=font(16), fill=(30, 30, 34), anchor='lm'); x = 14; y = im.height + 96
for n, i, _, _ in low: O.text((x, y + 14), n, font=font(17), fill=(20, 20, 24), anchor='lm'); out.paste(i, (x, y + 32)); x += i.width + 20
out.save(sys.argv[3], optimize=True); print(sys.argv[3], out.size)
