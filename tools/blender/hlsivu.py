"""What hangs on the bare side walls at the ends of the rows in Veerdam: windows with shutters, iron ties, rain pipes, old painted advertisements. Everything is flat and lies on the wall. 0 = foot of the wall, the wall behind, outside = south. Run: pk.sh hlsivu hlsivu"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlkit import *
NO = [40]
def win(s, id, x, a, e, w=1.1, shut='hlgreen', acc='hlcream', closed=False, frame='hlcream', orn='trimstone'):
    """Sash window that lies on the wall: frame of oak, small panes, a room behind them."""
    b = MB(); W = w / 2; NO[0] += 1; k = NO[0]; u, v = k % 29 - 14, (k * 7) % 23 - 11; g = .004
    if closed:
        for sg in (-1, 1): b.box((x + sg * w / 4, -.045, (a + e) / 2), (w / 2 - .015, .05, e - a - .03), shut, grain=2); [b.box((x + sg * w / 4, -.08, a + (e - a) * q), (w / 2 - .1, .03, .09), shut) for q in (.16, .84)]
    else:
        quad(b, [(x - W, -.016, a), (x + W, -.016, a), (x + W, -.016, e), (x - W, -.016, e)], 'rooms', None, [(u + g, v + g), (u + 1 - g, v + g), (u + 1 - g, v + 1 - g), (u + g, v + 1 - g)], 9)
        for i in (1, 2): ybox(b, x - W + w * i / 3 - .016, x - W + w * i / 3 + .016, -.05, -.01, a, e, frame)
        for i in (1, 2, 3): t = .032 if i == 2 else .015; z = a + (e - a) * i / 4; ybox(b, x - W, x + W, -.052, -.01, z - t, z + t, frame)
    for sg in (-1, 1): ybox(b, x + sg * (W + .045) - .05, x + sg * (W + .045) + .05, -.085, .02, a - .04, e + .08, frame)
    ybox(b, x - W - .1, x + W + .1, -.09, .02, e, e + .09, frame); ybox(b, x - W - .16, x + W + .16, -.15, .02, a - .10, a - .02, orn, ch=.01); n = 9
    for i in range(n): c = (i - (n - 1) / 2) * (w + .3) / n; b.box((x + c, -.012, e + .22), ((w + .3) / n - .02, .05, .24), orn if i in (0, n // 2, n - 1) else 'hlred', (0, c * 16, 0))
    s.put(b, id, 'window', 'wood', [box(x, -.05, (a + e) / 2, W + .1, .05, (e - a) / 2 + .1)], ghost=True, hp=20)
    if not closed and shut: luik(s, id + 'l', T(x, -.02), 0, w + .1, a, e, shut, acc)
def iron(s, xs, z): b = MB(); ties(b, None, xs, z); s.put(b, f'anker{int(z * 10)}', 'panel', 'metal', [box(0, -.02, z, .1, .02, .2)], ghost=True, hp=60)
def pipe(s, x, h):
    b = MB(); b.tube([(x, -.10, h), (x, -.10, .45), (x, -.24, .2)], .05, 'greytin' if False else 'iron', 8); [ybox(b, x - .08, x + .08, -.13, .02, z - .025, z + .025, 'iron') for z in (.8, 2.6, 4.4, h - .3)]; s.put(b, 'putki', 'panel', 'metal', [box(x, -.10, h / 2, .05, .05, h / 2)], ghost=True, hp=40)
def advert(s, k, x, z, w, h):
    """Painted straight on the wall: a field of old white, letters, a border."""
    b = MB(); ybox(b, x - w / 2 - .16, x + w / 2 + .16, -.012, .01, z - h / 2 - .16, z + h / 2 + .16, 'hlwash'); hsign(b, k, (x, -.022, z), w, h); s.put(b, 'mainos', 'panel', 'brick', [box(x, -.01, z, w / 2, .01, h / 2)], ghost=True, hp=200)
def niche(s, id, x, a, e, w=1.0):
    """A window that was bricked up long ago."""
    b = MB(); ybox(b, x - w / 2, x + w / 2, -.012, .01, a, e, 'hlyel'); ybox(b, x - w / 2 - .12, x + w / 2 + .12, -.10, .02, a - .09, a - .01, 'trimstone'); [b.box((x + c * w / 7, -.014, e + .13), (w / 7 - .015, .05, .24), 'hldark' if c % 2 else 'trimstone', (0, c * 5, 0)) for c in range(-3, 4)]; s.put(b, id, 'panel', 'brick', [box(x, -.01, (a + e) / 2, w / 2, .01, (e - a) / 2)], ghost=True, hp=200)
def pinned(s):
    """It hangs on a wall of another house: nothing under it, and still it must not fall."""
    for p in s.pieces.values(): p['kind'] = 'fixed'
    return s
def hl_sivu_a():
    s = town('hl_sivu_a'); win(s, 'w0', -2.6, 1.15, 2.95); win(s, 'w1', 1.6, 1.15, 2.95); win(s, 'w2', -2.6, 4.35, 5.85); win(s, 'w3', 1.6, 4.35, 5.85); iron(s, (-4.4, -.5, 3.6), 3.75); pipe(s, 4.3, 6.2); return s
def hl_sivu_b():
    s = town('hl_sivu_b'); advert(s, 'melk', -.4, 4.75, 5.6, 1.4); win(s, 'w0', 2.7, 1.2, 2.7, closed=True, shut='hlox'); niche(s, 'n0', -2.4, 1.2, 2.9); iron(s, (-4.3, .2, 4.2), 3.45); return pinned(s)
def hl_sivu_c():
    s = town('hl_sivu_c'); advert(s, 'kruid', .3, 3.95, 5.6, 1.05); win(s, 'w0', -2.9, 1.2, 2.8, shut='hlblue'); win(s, 'w1', 1.2, 5.0, 6.1, w=.9, shut=None); niche(s, 'n0', 2.8, 1.15, 2.7, .9); pipe(s, -4.5, 6.0); iron(s, (-3.6, 3.9), 3.3); return s
def hl_sivu_d():
    s = town('hl_sivu_d'); win(s, 'w0', -1.1, 1.0, 2.35, w=1.0, shut='hlgreen'); iron(s, (-2.4, 1.6), 2.75); return pinned(s)
if __name__ == '__main__': main('hlsivu', [hl_sivu_a, hl_sivu_b, hl_sivu_c, hl_sivu_d])
