"""Turn freshly baked PNG textures into small webp files for the game: python webp.py folder name ..."""
import sys, os
from PIL import Image
import numpy as np
from scipy import ndimage
P = os.path.join(os.environ.get('TEMP', '/tmp'), 'fh', 'guns'); O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'assets', sys.argv[1])
def filled(im):
    """The empty ground between the parts takes the colour of the nearest part, so that nothing dark creeps in from afar."""
    a = np.asarray(im); empty = (a == 0).all(2)
    if not empty.any() or empty.all(): return im
    i = ndimage.distance_transform_edt(empty, return_distances=False, return_indices=True); return Image.fromarray(a[i[0], i[1]])
for n in sys.argv[2:]:
    for k, q in (('color', 84), ('normal', 88), ('orm', 82)):
        f = os.path.join(P, f'{n}_{k}.png'); new = os.path.join(P, f'new_{n}_{k}.png'); f = new if sys.argv[1] == 'guns_new' and os.path.exists(new) else f
        if os.path.exists(f): filled(Image.open(f).convert('RGB')).save(os.path.join(O, f'{n}_{k}.webp'), quality=q, method=5)
