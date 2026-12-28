"""Sheets of signs and furniture without their Finnish words, for the maps that lie elsewhere: python tools/gen/wordless.py
   Reads public/assets/textures/<sheet>.webp and writes <sheet>_w.webp. src/render/Surfaces.ts takes them on the maps named there; the relief stays the same."""
import os, numpy as np
from PIL import Image, ImageDraw
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'assets', 'textures') + os.sep
rng = np.random.default_rng(5)
def grow(m, r):
    for _ in range(r): q = m.copy(); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; m = q
    return m
def smooth(v, k=21): q = np.pad(v, ((0, 0), (k // 2, k // 2), (0, 0)), 'edge').cumsum(1); q = np.concatenate([np.zeros_like(q[:, :1]), q], 1); return (q[:, k:] - q[:, :-k]) / k
def erase(a, box, thr=22, side=0, r=2, edge=0):
    """Paint the letters over: the colour is joined from what lies left and right of them, the grain copied from beside them, so boards run on. side: -1 dark letters, 1 light ones, 0 both. edge: how many columns on the left belong to something else and stay."""
    x0, y0, x1, y1 = box; p = a[y0:y1, x0:x1].astype(float); c = p[..., :3]; e = np.median(c[:, -12:] if edge else np.concatenate([c[:, :12], c[:, -12:]], 1), 1, keepdims=True); d = c - e
    m = grow((np.abs(d).max(2) > thr) if side == 0 else (d.mean(2) * side > thr), r); m[:, :3] = m[:, -3:] = False; m[:, :edge] = False; xs = np.arange(x1 - x0); base = p.copy()
    for y in range(len(p)):
        for k in range(p.shape[2]): base[y, m[y], k] = np.interp(xs[m[y]], xs[~m[y]], p[y, ~m[y], k])
    low = smooth(base); out = base.copy(); todo = m.copy()
    for s in [q * f for q in range(9, x1 - x0, 7) for f in (1, -1)]:
        src = xs + s; ok = (src >= 0) & (src < x1 - x0); src = np.clip(src, 0, x1 - x0 - 1); g = todo & ok[None] & ~m[:, src]; out[g] = (low + (p - low)[:, src])[g]; todo &= ~g
    a[y0:y1, x0:x1] = np.clip(np.round(out), 0, 255).astype(np.uint8)
def sheet(name, boxes, more=None):
    im = Image.open(D + name + '.webp'); a = np.array(im)
    for b in boxes: erase(a, *(b if isinstance(b[0], tuple) else (b,)))
    if more: a = more(a)
    Image.fromarray(a, im.mode).save(D + name + '_w.webp', quality=88, method=6, exact=True); print(name, os.path.getsize(D + name + '_w.webp') // 1024, 'kB')
def rail(a):
    # the engine keeps its number but not the red star; the sacks of the mill get two blue stripes
    s = a[520:528, 962:1022]; a[448:520, 962:1022] = np.concatenate([s, s[::-1]] * 5)[:72]; p = a[916:1022, 386:766].astype(float); ink = np.array([52, 66, 110.])
    for y in (22, 34, 72, 84): h = 5; p[y:y + h] = p[y:y + h] * .35 + ink * .65 + rng.normal(0, 5, (h, p.shape[1], 1))
    a[916:1022, 386:766] = np.clip(p, 0, 255); return a
def plate(a): q = a[896:912, 671:752, :3].astype(float); a[896:912, 671:752, :3] = np.clip(np.percentile(q, 85, axis=1, keepdims=True) + rng.normal(0, 4, (*q.shape[:2], 1)), 0, 255); return a
if __name__ == '__main__':
    sheet('signs', [((3, 326, 374, 494), 30, -1), ((772, 326, 1022, 494), 30, 0), ((387, 500, 756, 670), 26, -1)])
    sheet('signs2', [((3, 900, 186, 950), 22, 1), ((3, 950, 74, 1000), 22, 1), ((186, 896, 380, 1004), 22, 1), ((386, 916, 766, 1022), 22, 0)], rail)
    sheet('signs3', [((4, 472, 188, 510), 26), ((4, 700, 188, 744), 26), ((197, 472, 380, 510), 24, 1), ((197, 700, 380, 744), 30, 1), ((389, 472, 572, 510), 30, -1), ((389, 702, 572, 744), 30, -1)])
    sheet('kaluste', [((430, 688, 540, 722), 20, -1, 2, 4), ((360, 762, 460, 786), 20, -1), ((632, 700, 776, 772), 18, -1)])
    sheet('koti', [((880, 816, 990, 848), 30, 1)], plate)
    sheet('saarikyltit', [((256 * i + 2, 258, 256 * i + 254, 382), 26, -1) for i in range(4)])
