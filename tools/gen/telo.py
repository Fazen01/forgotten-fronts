"""The Italian camouflage cloth of 1929: big torn patches of ochre, green and brown on cotton. python tools/gen/telo.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hill_ground import *
def telo():
    edge = (norm01(fnoise(N, 1.3, 4103, lo=20)) - .5) * .05; a, c = norm01(GF(fnoise(N, 3.0, 4101, lo=3), 9)) + edge * .25, norm01(GF(fnoise(N, 3.0, 4111, lo=3), 9)) + edge * .25
    wear, fold = norm01(fnoise(N, 2.3, 4121, lo=2)), norm01(fnoise(N, 3.1, 4122, ax=.6, ay=2.2, lo=2)); tw = (.5 + .5 * np.sin(XX * 2 * np.pi / 6.4)) * .5 + (.5 + .5 * np.sin(YY * 2 * np.pi / 6.4)) * .5
    qa, qc = np.percentile(a, 58), np.percentile(c, 66); green, brown = smooth(qa - .004, qa + .004, a), smooth(qc - .004, qc + .004, c)
    col = np.ones((N, N, 3)) * C(186, 156, 104); col = mix(col, C(92, 96, 64), green); col = mix(col, C(112, 76, 52), brown); col = col * (.86 + .10 * tw + .16 * wear)[..., None]; col = mix(col, C(204, 184, 148), smooth(.62, .95, wear) * .35)
    seam = np.exp(-((((YY / N) % 1) - .5) / .005) ** 2); col *= (1 - .3 * seam)[..., None]; h = fold * 26 + tw * .5 + seam * 2; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 1.1; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 1.1; z = 1 / np.sqrt(1 + dx ** 2 + dy ** 2)
    save('telo', np.clip(col, 0, 1)); save('telo_n', np.stack([-dx * z * .5 + .5, .5 + dy * z * .5, .5 + .5 * z], -1)); print('telo')
if __name__ == '__main__': telo()
