"""Shanghai: the evening market in the small street: stalls with striped roofs, a seller of lanterns, baskets, a fallen sign. Run: pk.sh shtori shtori"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shkit import *
def basket(b, x, y, z=0, r=.3, h=.36, fill=None, seed=0, tip=0, rz=0):
    """Round basket of split bamboo; fill: surface of what is heaped in it."""
    M = T(x, y, z, rz=rz) @ (T(0, 0, r * .8) @ T(rx=78 * tip) @ T(0, 0, -h / 2) if tip else I4); b.lathe([(0, 0), (r * .74, 0), (r * .92, h * .5), (r, h), (r * 1.05, h + .02), (r * .94, h + .02), (r * .84, h * .5), (r * .66, .03), (0, .03)], 'wicker', 14, M=M)
    if fill: q = random.Random(seed); b.lathe([(r * .9, h * .82), (r * .6, h * 1.06), (0, h * 1.2)], fill, 12, M=M); [b.sphere((math.cos(a) * r * t, math.sin(a) * r * t, h * (1.14 - t * .16)), q.uniform(.06, .085), fill, 7, 5, M=M) for a, t in [(q.uniform(0, 6.28), q.uniform(.1, .66)) for _ in range(9)]]
def paper(s, L):
    lanterns(s, 'ly', I4, L)
def sh_koju1():
    """Greengrocer."""
    s = town('sh_koju1'); stall(s, 'k', 0, 0, 0, 0, 2.8, 0); paper(s, [(-1.1, -.95, 1.98, .15), (1.1, -.95, 1.98, .15)]); b = MB(); basket(b, -1.0, -.86, 0, .27, .34, 'sagev', 1); basket(b, -.42, -.92, 0, .25, .3, 'silkg', 2); basket(b, 1.0, -.86, 0, .3, .38, 'redcloth', 3); s.put(b, 'korit', 'window', 'wood', [box(-.7, -.88, .17, .5, .26, .17), box(1.0, -.86, .19, .3, .28, .19)], ghost=True, hp=14)
    goods(s, 'hk', [('box', -.8, .95, 0, 1), ('sack', .3, .95, 0, 2), ('tub', 1.0, .9, 0, 1)]); return s
def sh_koju2():
    """Fishmonger: tubs of water, a scale on a string."""
    s = town('sh_koju2'); stall(s, 'k', 0, 0, 0, 0, 2.8, 1); paper(s, [(0, -.95, 1.98, .16, 'lanternw')]); b = MB()
    for x, y, r in ((-1.0, -.9, .34), (-.25, -.95, .3), (.95, -.92, .36)): b.lathe([(0, .0), (r * .9, 0), (r, .3), (r * 1.03, .3), (r * .95, .27), (r * .9, .24), (0, .24)], 'planks', 14, M=T(x, y), smooth=False); b.lathe([(0, .235), (r * .93, .235)][::-1], 'glazeb', 14, M=T(x, y, .012)); [b.tube([(x + math.cos(a) * r * 1.0, y + math.sin(a) * r * 1.0, z) for a in np.linspace(0, 6.283, 15)], .012, 'iron', 4) for z in (.08, .22)]
    b.tube([(.6, -.55, 1.72), (1.25, -.55, 1.66)], .012, 'shbrown', 5); b.tube([(1.2, -.55, 1.66), (1.2, -.55, 1.3)], .004, 'iron', 3, caps=False); b.lathe([(0, 1.28), (.13, 1.3), (.15, 1.33), (.13, 1.31), (0, 1.29)], 'brass', 12, M=T(1.2, -.55)); b.lathe([(.03, 1.5), (.045, 1.56), (.02, 1.62)], 'iron', 8, M=T(.72, -.55)); b.tube([(.9, -.55, 1.7), (.9, -.55, 2.3)], .005, 'iron', 3, caps=False)
    s.put(b, 'saavit', 'window', 'wood', [box(-.62, -.92, .15, .72, .34, .15), box(.95, -.92, .15, .36, .34, .15)], ghost=True, hp=16); goods(s, 'hk', [('barrel', -.9, .95, 0, 1), ('tub', .1, .95, 0, 3), ('tub', .75, .98, 0, 2)]); return s
def sh_koju3():
    """Dry goods and eggs; a low bench beside it."""
    s = town('sh_koju3'); stall(s, 'k', 0, 0, 0, 0, 2.8, 2); paper(s, [(-1.1, -.95, 1.98, .15), (.1, -.95, 1.98, .15, 'lanternw'), (1.1, -.95, 1.98, .15)]); b = MB(); basket(b, -.95, -.88, 0, .28, .3, 'silkg', 5); basket(b, .95, -.9, 0, .28, .3, 'clothw', 6); s.put(b, 'korit', 'window', 'wood', [box(-.95, -.88, .16, .28, .28, .16), box(.95, -.9, .16, .28, .28, .16)], ghost=True, hp=14); goods(s, 'hk', [('sack', -.9, .95, 0, 3), ('lay', -.1, 1.0, 0, 4), ('crate', .95, 1.02, 0, 1)]); return s
def sh_lyhtykauppa():
    """Seller of lanterns: a frame of bamboo full of them, a table with more, a screen behind."""
    s = town('sh_lyhtykauppa'); b = MB(); B = []; X, Y, H = 1.7, .75, 2.75
    for x in (-X, X):
        for y in (-Y, Y): b.tube([(x, y, -.1), (x, y, H + (.12 if y > 0 else 0))], .04, 'bambu', 7); B.append(box(x, y, H / 2, .05, .05, H / 2))
    for y, z in ((-Y, H - .1), (0, H - .02), (Y, H + .04)): b.tube([(-X - .25, y, z), (X + .25, y, z)], .032, 'bambu', 7)
    for x in (-X, 0, X): b.tube([(x, -Y - .2, H - .15), (x, Y + .15, H + .08)], .028, 'bambu', 6)
    for z in (1.5, 2.1): b.tube([(-X, Y, z), (X, Y, z)], .024, 'bambu', 6)
    s.put(b, 'runko', 'fixed', 'wood', B); q = random.Random(4); L = []
    for j, y in enumerate((-Y, 0, Y)):
        for i in range(6): r = (.17, .23, .14, .2)[(i + j * 3) % 4]; L.append((-X + .3 + i * .56, y, (H - .1, H - .02, H + .04)[j] - .22 - r * 1.1 - .12 * ((i + j) % 2), r, 'lanternw' if (i * 2 + j) % 5 == 0 else 'lanternr', .2 + .12 * ((i + j) % 2)))
    for i in range(5): r = (.18, .14, .2)[i % 3]; L.append((-X + .4 + i * .72, Y - .02, 1.5 - .1 - r * 1.1, r, 'lanternw' if i == 2 else 'lanternr', .1))
    for k in range(3): lanterns(s, f'l{k}', I4, L[k::3])
    b = MB(); ybox(b, -1.1, 1.1, -.62, -.05, .7, .75, 'shbrown', ch=.01); [ybox(b, x - .035, x + .035, y - .035, y + .035, 0, .7, 'shbrown') for x in (-1.0, 1.0) for y in (-.55, -.12)]; [lantern_(b, x, -.34, .75 + .22, .17, .4, m, .02) for x, m in ((-.8, 'lanternr'), (-.35, 'lanternw'), (.8, 'lanternr'))]; [b.tube([(.1 + k * .09, -.55, .775 + (k % 2) * .035), (.1 + k * .09, -.1, .775 + (k % 2) * .035)], .035, ('silkr', 'silkg', 'silkp', 'silkb')[k % 4], 8) for k in range(5)]
    s.put(b, 'poyta', 'panel', 'wood', [box(0, -.33, .38, 1.1, .29, .38)], hp=30); return s
def sh_vihannekset():
    """Baskets, carrying poles and cabbages at the kerb, 2.6 m wide."""
    s = town('sh_vihannekset'); b = MB(); [basket(b, *p) for p in ((-1.0, .1, 0, .34, .4, 'sagev', 1), (-.3, .3, 0, .3, .36, 'sagev', 2), (-.35, -.35, 0, .28, .32, 'redcloth', 3), (.5, .2, 0, .34, .42, 'silkg', 4), (1.1, -.1, 0, .32, .36, None, 5, 1, 70), (1.05, .5, 0, .3, .34, None, 6))]; basket(b, 1.05, .5, .3, .3, .34, None, 7); b.tube([(-1.3, -.55, .04), (0, -.62, .06), (1.2, -.5, .04)], .022, 'bambu', 6); q = random.Random(8); [b.sphere((q.uniform(.7, 1.5), q.uniform(-.8, -.3), .075), .08, 'sagev', 8, 6) for _ in range(6)]
    s.put(b, 'korit', 'window', 'wood', [box(-.65, .05, .2, .65, .5, .2), box(.75, .25, .22, .6, .4, .22)], hp=22); return s
def sh_kylttirauta():
    """A neon sign that fell off its wall: frame, a few dark tubes, wires."""
    s = town('sh_kylttirauta'); b = MB(); M = T(0, 0, .12, rx=7, ry=-4) @ T(rx=90); ybox(b, -1.6, 1.6, -.1, .1, -.52, .52, 'greypaint', M, ch=.02); pict(b, 'k3', (0, -.106, 0), 3.0, .86, M); pict(b, 'k3', (0, -.106, 0), 3.0, .86, M @ T(rz=180)); [tubes(b, [(-1.5 + k * .5, -.14, .46 * g), (-1.12 + k * .5, -.14, .46 * g)], 'whitel', .018, M) for k in range(7) for g in (-1, 1) if (k * 3 + g) % 4]; b.tube([(1.5, .3, .2), (2.0, .5, .1), (2.2, .1, .03), (2.6, .2, .02)], .012, 'dark', 4); b.tube([(-1.5, -.2, .3), (-1.7, -.3, .5), (-1.75, -.1, .7)], .03, 'iron', 5); s.put(b, 'kyltti', 'fixed', 'steel', [box(0, 0, .13, 1.6, .5, .13)]); return s
if __name__ == '__main__': main('shtori', [sh_koju1, sh_koju2, sh_koju3, sh_lyhtykauppa, sh_vihannekset, sh_kylttirauta])
