"""The name of the game in letters of its own: stencil letters as on crates and vehicles, 100 units high, cut into pieces where the sheet of a stencil holds together.
python tools/gen/logo.py  writes src/ui/logo.svg"""
S, G = 21, 6.5  # width of a stroke, width of a gap
def box(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
C = 17  # cut corners
W = 62; M = W / 2; g = G / 2
def half(x, right, y0=0, y1=100, a=True, b=True):
    """Left or right half of an O: a stroke with cut corners, open towards the middle."""
    s = 1 if right else -1; o = x + (W if right else 0); i = o - s * S; m = x + M + s * g; c = C; k = 7
    return [(m, y0), (o - s * c, y0), (o, y0 + c), (o, y1 - c), (o - s * c, y1), (m, y1), (m, y1 - S + 2), (i - s * k, y1 - S + 2), (i, y1 - S + 2 - k), (i, y0 + S - 2 + k), (i - s * k, y0 + S - 2), (m, y0 + S - 2)]
T = S - 2  # flat strokes a little thinner, or they look heavier
def F(): return [box(0, 0, S, 100), box(S + G, 0, 57, T), box(S + G, 40, 50, 40 + T)], 57
def E(): return [box(0, 0, S, 100), box(S + G, 0, 57, T), box(S + G, 40.5, 50, 40.5 + T), box(S + G, 100 - T, 57, 100)], 57
def O(): return [half(0, False), half(0, True)], W
def R():
    o, i, k = 60, 60 - S, 7; return [box(0, 0, S, 100), [(S + G, 0), (o - C, 0), (o, C), (o, 60 - C), (o - C, 60), (S + G, 60), (S + G, 60 - T), (i - k, 60 - T), (i, 60 - T - k), (i, T + k), (i - k, T), (S + G, T)], [(S + G + 1, 60 + G), (S + G + 1 + 22, 60 + G), (o + 3, 100), (o + 3 - 24, 100)]], 63
def Gg():
    s = half(0, False); o, i = W, W - S; return [s, [(M + g, 0), (o - C, 0), (o, C), (o, 30), (i, 30), (i, T + 7), (i - 7, T), (M + g, T)], [(M + g - 1, 47), (o, 47), (o, 100 - C), (o - C, 100), (M + g, 100), (M + g, 100 - T), (i - 7, 100 - T), (i, 100 - T - 7), (i, 47 + T), (M + g - 1, 47 + T)]], W
def Tt(): return [box(0, 0, 60, T), box(30 - S / 2, T + G, 30 + S / 2, 100)], 60
def N():
    w = 76; a, b = S + G - 1, w - S - G + 1; return [box(0, 0, S, 100), box(w - S, 0, w, 100), [(a, 0), (a + 7, 0), (b, 48), (b, 100), (b - 7, 100), (a, 52)]], w
def Ss():
    w = 60; o, i = w, w - S; k = 7; up = [(o, 30), (o, C), (o - C, 0), (C, 0), (0, C), (0, 43), (C - 3, 57), (w / 2 - g - 1, 57), (w / 2 - g - 1, 57 - T), (S + 5, 57 - T), (S, 57 - T - 5), (S, T + k), (S + k, T), (i - k, T), (i, T + k), (i, 30)]
    return [up, [(w - x, 100 - y) for x, y in up]], w
L = {'F': F, 'O': O, 'R': R, 'G': Gg, 'T': Tt, 'E': E, 'N': N, 'S': Ss}
def word(t, gap=11.5):
    x = 0; out = []
    for n, c in enumerate(t):
        p, w = L[c](); out += [[(x + a, b) for a, b in q] for q in p]; x += w + gap + (-7 if t[n:n + 2] in ('FO',) else -4 if t[n:n + 2] in ('RG', 'TT') else 0)
    return out, x - gap
def path(polys, dx=0, dy=0, k=1): return ''.join('M' + 'L'.join(f'{round((x * k + dx) * 10) / 10:g} {round((y * k + dy) * 10) / 10:g}' for x, y in p) + 'z' for p in polys)
if __name__ == '__main__':
    a, wa = word('FORGOTTEN'); b, wb = word('FRONTS'); k = wa / wb; H = 100 + 14 + 100 * k
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wa:.0f} {H:.0f}" fill="currentColor"><title>Forgotten Fronts</title><path d="{path(a)}{path(b, 0, 114, k)}"/></svg>'
    open('src/ui/logo.svg', 'w', newline='\n').write(svg + '\n'); print(len(svg), 'bytes', round(wa), round(H))
