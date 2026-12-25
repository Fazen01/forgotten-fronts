"""Join pictures in a grid: python grid.py out.png columns width a.png b.png ..."""
import sys
from PIL import Image, ImageDraw
import os
c, w = int(sys.argv[2]), int(sys.argv[3]); I = [(os.path.basename(p)[:-4], Image.open(p).convert('RGB')) for p in sys.argv[4:]]; h = max(round(i.height * w / i.width) for _, i in I); o = Image.new('RGB', (w * c, h * ((len(I) + c - 1) // c)))
for k, (n, i) in enumerate(I): i = i.resize((w, round(i.height * w / i.width))); ImageDraw.Draw(i).text((6, 6), n, fill=(255, 40, 40)); o.paste(i, (k % c * w, k // c * h))
o.save(sys.argv[1])
