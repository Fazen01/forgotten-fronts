"""Turns what tools/sky/clouds.html painted into pictures the game loads: python tools/sky/pack.py <folder with the .rgb files>
AVIF, because it keeps the three numbers of a dot apart at full size; WebP halves two of them, which shows as fringes along the clouds."""
import sys, os, glob
from PIL import Image, ImageChops, ImageStat
for f in glob.glob(os.path.join(sys.argv[1], 'sky_*.rgb')):
    name, size = os.path.basename(f)[:-4].rsplit('_', 1); w, h = map(int, size.split('x'))
    im = Image.frombytes('RGB', (w, h), open(f, 'rb').read()).transpose(Image.FLIP_TOP_BOTTOM); out = f'public/assets/textures/{name}.avif'
    im.save(out, quality=82, subsampling='4:4:4', speed=5); d = ImageChops.difference(im, Image.open(out).convert('RGB'))
    print(name, w, h, os.path.getsize(out) // 1024, 'KB, mean error', [round(v, 2) for v in ImageStat.Stat(d).mean])
