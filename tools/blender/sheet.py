"""Join preview pictures: python sheet.py out.png width a.png b.png ..."""
import sys
from PIL import Image
w = int(sys.argv[2]); I = [Image.open(p).convert('RGB') for p in sys.argv[3:]]; I = [x.resize((w, round(x.height * w / x.width))) for x in I]; o = Image.new('RGB', (w, sum(i.height for i in I))); y = 0
for i in I: o.paste(i, (0, y)); y += i.height
o.save(sys.argv[1])
