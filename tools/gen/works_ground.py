"""Ground of a steel works that has been fought over for weeks: trodden cinders, slag, crushed stone between the rails, broken bricks. python tools/gen/works_ground.py [ash slag ballast brick]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hill_ground import *
def lumps(r, col, H, layers, colour, sides=6, ao=.6, rough=.10, wild=.35):
    """Lay broken lumps into the picture, layer upon layer. layers = (how many, smallest, largest, height); colour(r, u, v, L) paints one of them."""
    mid = norm01(GF(fnoise(N, 1.8, int(r.integers(1, 9999)), lo=8), 2.2)); fine = norm01(fnoise(N, .9, int(r.integers(1, 9999)), lo=40))
    for lv, (cnt, L0, L1, top0) in enumerate(layers):
        for _ in range(cnt):
            L = L0 * (L1 / L0) ** r.random(); m = int(L * .82) + 6; g = np.arange(-m, m + 1); X, Y = np.meshgrid(g, g); cx, cy = r.integers(0, N, 2); ix = np.ix_((cy + g) % N, (cx + g) % N); a = (np.arange(sides) + r.uniform(-.38, .38, sides)) * 2 * math.pi / sides + r.uniform(0, 6); d = np.full(X.shape, 1e9); fac = np.zeros(X.shape); e0 = np.full(X.shape, 1e9)
            for k, q in enumerate(a): R = L / 2 * r.uniform(1 - wild, 1.0); e = R - (X * math.cos(q) + Y * math.sin(q)); d = np.minimum(d, e)
            d = d + (mid[ix] - .5) * L * rough * 2; on = smooth(-.7, .9, d); tx, ty = r.normal(0, .55, 2); u, v = X / L, Y / L; q0 = r.uniform(0, 6.28); ridge = np.abs(X * math.cos(q0) + Y * math.sin(q0) + r.uniform(-.2, .2) * L) / L; hh = top0 + r.uniform(0, .14) + (u * tx + v * ty) * .32 + .13 * smooth(0, L * .16, d) - ridge * .22 + (fine[ix] - .5) * .05; s = smooth(-3 - L * .12, 0, d) * (1 - on); col[ix] = col[ix] * (1 - ao * s)[..., None]
            c = colour(r, u, v, L) * (.80 + .30 * fine[ix] - (u * tx + v * ty) * .20 - ridge * .22)[..., None]; col[ix] = col[ix] * (1 - on)[..., None] + c * on[..., None]; H[ix] = H[ix] * (1 - on) + hh * on
def finish(name, col, H, relief=7., deep=1.2):
    dark = np.clip((GF(H, 12) - H) * deep + (GF(H, 3) - H) * 1.0, -.3, .7); col = np.clip(col * (1 - dark)[..., None], 0, 1); dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * relief; dy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * relief; z = 1 / np.sqrt(1 + dx ** 2 + dy ** 2); save(name, col); save(name + '_n', np.stack([-dx * z * .5 + .5, .5 + dy * z * .5, np.clip(norm01(H), 0, 1)], -1)); print(name)
flat = lambda a, b, t, shape: mix(a, b, np.full(shape, np.clip(t, 0, 1)))
def ash():
    """Cinders and coal dust, trodden hard, with crumbs of brick, slag and rust; pale where the loam comes through."""
    r = np.random.default_rng(3001); b, h0 = earth(3002, C(58, 53, 49), C(112, 103, 93), .5); soft = norm01(GF(fnoise(N, 2.1, 3003), 3)); loam = smooth(.56, .86, norm01(fnoise(N, 2.2, 3004, lo=2))); fine = norm01(fnoise(N, .8, 3005, lo=70)); col = mix(b, C(150, 128, 99), loam * .55); col = col * (.80 + .34 * fine)[..., None]; pr = GF(prints(3006, 20), 1.2); col = col * (1 + .08 * np.clip(pr, -1, 1))[..., None]; H = .30 + .16 * soft + .10 * h0 + pr * .08 + .05 * fine
    def paint(r, u, v, L):
        t = r.random(); k = r.random(); s = u.shape
        return flat(C(52, 49, 50), C(104, 98, 95), t, s) if k < .52 else flat(C(118, 76, 62), C(150, 104, 86), t, s) if k < .72 else flat(C(86, 62, 46), C(118, 86, 62), t, s) if k < .84 else flat(C(134, 126, 114), C(180, 170, 152), t, s)
    lumps(r, col, H, [(2600, 4, 9, .36), (900, 8, 18, .40), (90, 18, 34, .44)], paint, 5); finish('w_ash', col, H, 6.5, 1.0)
def slag():
    """Slag as the ladles tipped it out: sharp lumps, violet black with a glassy side, rust in the hollows. Stands also upright."""
    r = np.random.default_rng(3011); n1 = norm01(fnoise(N, 2.0, 3012, lo=3)); n2 = norm01(fnoise(N, 1.4, 3013, lo=16)); col = mix(C(48, 42, 44), C(92, 78, 70), n2); col = mix(col, C(122, 74, 46), smooth(.55, .85, n1) * .6); H = .12 + .15 * n2
    def paint(r, u, v, L):
        t = r.random(); k = r.random(); s = u.shape; a = flat(C(50, 47, 51), C(96, 89, 92), t, s); a = a if k < .68 else flat(C(78, 70, 68), C(112, 98, 90), t, s) if k < .92 else flat(C(92, 64, 48), C(122, 86, 62), t, s); return mix(a, C(138, 134, 142), smooth(.16, .42, u * math.cos(t * 9) + v * math.sin(t * 9)) * .34)
    lumps(r, col, H, [(1900, 9, 24, .24), (1100, 20, 48, .34), (240, 42, 92, .44)], paint, 7, .60, .05, .42); pores = smooth(.70, .92, norm01(fnoise(N, .7, 3014, lo=60))); col = GF(col, (.7, .7, 0)) * (1 - .30 * pores)[..., None]; H = H - .05 * pores; finish('w_slag', col, H, 7.5, 1.4)
def ballast():
    """Crushed stone of a goods yard, brown with rust and black with oil."""
    r = np.random.default_rng(3021); n1 = norm01(fnoise(N, 2.1, 3022, lo=2)); n2 = norm01(fnoise(N, 1.4, 3023, lo=16)); col = mix(C(58, 50, 44), C(98, 84, 70), n2); H = .14 + .12 * n2
    def paint(r, u, v, L):
        t = r.random(); k = r.random(); s = u.shape; return flat(C(104, 98, 92), C(166, 156, 144), t, s) if k < .55 else flat(C(104, 86, 72), C(142, 120, 100), t, s) if k < .88 else flat(C(74, 68, 66), C(110, 102, 98), t, s)
    lumps(r, col, H, [(2400, 9, 18, .26), (2300, 16, 32, .36)], paint, 6, .6, .06, .25); oil = smooth(.62, .82, n1); col = col * (1 - .42 * oil)[..., None]; col = mix(col, C(128, 78, 48), smooth(.55, .85, norm01(fnoise(N, 2.1, 3024, lo=3))) * .30); finish('w_ballast', col, H, 6.5, 1.1)
def brick():
    """What is left of the walls: whole and broken bricks, lumps of mortar and plaster, red dust."""
    r = np.random.default_rng(3031); b, h0 = earth(3032, C(112, 88, 74), C(170, 142, 120), .8); H = h0 * .22; col = b.copy(); fine = norm01(fnoise(N, .9, 3033, lo=40)); mid = norm01(GF(fnoise(N, 1.8, 3034, lo=8), 1.2))
    def crumb(r, u, v, L): t = r.random(); return flat(C(128, 76, 58), C(176, 112, 86), t, u.shape) if r.random() < .6 else flat(C(150, 142, 130), C(196, 186, 170), t, u.shape)
    lumps(r, col, H, [(1500, 5, 14, .20), (420, 12, 32, .24)], crumb, 5)
    for lv, (cnt, S) in enumerate(((330, 62), (240, 62))):  # a brick is 25 x 12 cm: sixty-two dots long at this scale
        for q in range(cnt):
            L = S * (1 if r.random() < .4 else r.uniform(.35, .85)); W = S * (.48 if r.random() < .6 else .27); a = r.uniform(0, math.pi); cx, cy = r.integers(0, N, 2); m = int(math.hypot(S, W) / 2) + 6; g = np.arange(-m, m + 1); X, Y = np.meshgrid(g, g); ix = np.ix_((cy + g) % N, (cx + g) % N); u, v = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a); w = (mid[ix] - .5) * 7; d = np.minimum(np.minimum(u + S / 2, W / 2 - np.abs(v)), L - S / 2 - u + (w * 1.6 if L < S else 0)) + w * .25; on = smooth(-.6, .9, d); tx, ty = r.normal(0, .5, 2); top = .30 + .22 * lv + r.uniform(0, .18) + (u / S * tx + v / W * ty) * .26; hh = top + .08 * smooth(0, 4, d); s = smooth(-7, 0, d) * (1 - on); col[ix] = col[ix] * (1 - .55 * s)[..., None]
            t = r.random(); base = flat(C(120, 70, 56), C(164, 106, 84), t, X.shape); base = flat(C(150, 130, 108), C(176, 158, 134), t, X.shape) if r.random() < .07 else base; base = base * (.80 + .32 * fine[ix] - (u / S * tx + v / W * ty) * .20)[..., None]; base = mix(base, C(204, 196, 180), smooth(.58, .80, mid[ix]) * (.7 if r.random() < .4 else .15)); col[ix] = col[ix] * (1 - on)[..., None] + base * on[..., None]; H[ix] = H[ix] * (1 - on) + hh * on
    finish('w_brick', col, H, 7., 1.3)
if __name__ == '__main__':
    F = dict(ash=ash, slag=slag, ballast=ballast, brick=brick)
    for q in sys.argv[1:] or F: F[q]()
