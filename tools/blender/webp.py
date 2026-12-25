"""Turn freshly baked PNG textures into small webp files for the game: python webp.py folder name ..."""
import sys, os
from PIL import Image
P = os.path.join(os.environ.get('TEMP', '/tmp'), 'fh', 'guns'); O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'assets', sys.argv[1])
for n in sys.argv[2:]:
    for k, q in (('color', 84), ('normal', 88), ('orm', 82)):
        f = os.path.join(P, f'{n}_{k}.png')
        if os.path.exists(f): Image.open(f).convert('RGB').save(os.path.join(O, f'{n}_{k}.webp'), quality=q, method=5)
