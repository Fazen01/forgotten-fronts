"""Makes every weapon, tank and blast sound from scratch and packs them for the game.
python tools/sound/make.py [name ...]   -> public/assets/sounds/sounds.pack   (wav files for listening in %TEMP%/fh/sound)"""
import sys, os, json, struct, subprocess, tempfile, zlib
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', '..', 'public', 'assets', 'sounds'); WAV = os.path.join(os.environ.get('TEMP', '/tmp'), 'fh', 'sound')
n = lambda s: int(round(s * SR)); T = lambda s: np.arange(n(s)) / SR
class Rng:
    def __init__(s, seed): s.r = np.random.default_rng(zlib.crc32(seed.encode()))
    def noise(s, d): return s.r.standard_normal(n(d))
    def u(s, a, b): return float(s.r.uniform(a, b))
    def j(s, v, k=.06): return v * (1 + float(s.r.uniform(-k, k)))
def band(x, lo, hi, o=2):
    if lo and lo > 20: x = sosfilt(butter(o, lo, 'hp', fs=SR, output='sos'), x)
    return sosfilt(butter(o, min(hi, 22000), 'lp', fs=SR, output='sos'), x) if hi and hi < 22000 else x
def put(a, b, at=0.0, g=1.0):
    """Mix b into a at a time; a grows if needed."""
    i = n(at); need = i + len(b)
    if need > len(a): a = np.concatenate([a, np.zeros(need - len(a))])
    a[i:need] += b * g; return a
norm = lambda x, p=.97: x * (p / max(1e-9, np.abs(x).max()))
def fade(x, a=.0004, r=.02):
    x = x.copy(); i, k = max(1, n(a)), max(1, n(r)); w = np.linspace(0, 1, i); v = np.linspace(1, 0, k) ** 1.5
    if x.ndim == 1: x[:i] *= w; x[-k:] *= v
    else: x[:, :i] *= w; x[:, -k:] *= v
    return x
def burst(r, d, bands):
    """Noise whose high parts die out sooner than the low parts. bands: low, high, loudness, decay time, delay."""
    t = T(d); o = np.zeros(n(d))
    for lo, hi, g, tau, *at in bands: b = band(r.noise(d), lo, hi); b /= b.std() + 1e-9; e = np.exp(-np.maximum(0, t - (at[0] if at else 0)) / tau) * (t >= (at[0] if at else 0)); o += b * e * g
    return o
def sweep(f0, k, fall, tau, d, ph=0): t = T(d); f = f0 * (1 + k * np.exp(-t / fall)); return np.sin(2 * np.pi * np.cumsum(f) / SR + ph) * np.exp(-t / tau)
def modes(r, base, count, tau, spread=2.6, bright=.75, d=None):
    """Something hard that rings: a set of uneven tones, high ones die first."""
    d = d or tau * 7; t = T(d); o = np.zeros(n(d))
    for i in range(count): f = base * (1 + i * r.u(.35, .75) * spread / 2.6) * r.u(.97, 1.03); o += np.sin(2 * np.pi * f * t + r.u(0, 6.28)) * np.exp(-t / (tau * r.u(.6, 1.2) / (1 + i * .16))) * bright ** i if f < 17000 else 0
    return o / max(1e-9, np.abs(o).max())
def knock(r, f, tau=.012, hard=.5, d=.12): """Dull knock on wood or a filled magazine."""; return norm(sweep(f, .6, .004, tau, d) + sweep(f * 2.3, .3, .003, tau * .6, d) * .5 + burst(r, d, [(600, 5000, hard * .3, .004)]), 1)
def clack(r, base=1500, size=1.0, ring=.03, low=320):
    """Steel against steel, with some weight behind it."""
    d = .28; o = np.zeros(n(d)); o = put(o, burst(r, .05, [(1200, 9000, .5, .0035), (300, 1500, .5, .006)])); o = put(o, modes(r, base, 11, ring, d=.25), 0, .75); return norm(fade(put(o, knock(r, low, .011 * size), 0, .9 * size), .0001, .03), 1)
def scrape(r, d, lo=1400, hi=7000, grit=.5, shape=None):
    """Steel sliding on steel."""
    x = band(r.noise(d), lo, hi); x /= x.std(); t = np.linspace(0, 1, len(x)); g = band(r.noise(d), 0, 90); g = 1 + grit * g / (g.std() + 1e-9); return x * g * (shape(t) if shape else np.sin(np.pi * t) ** .7) * .22
def space(r, d, near=.14, width=1.0, dull=1.0, echo=None, dens=170):
    """What a snowy forest does with a bang: scattered reflections from trunks, then a soft roll. Stereo."""
    out = []
    for ch in range(2):
        h = np.zeros(n(d)); t = T(d)
        for _ in range(dens): at = r.u(.012, 1) ** 1.8 * min(.55, d * .5) + .008; i = n(at); h[min(i, len(h) - 1)] += r.r.choice([-1, 1]) * near * r.u(.3, 1) * np.exp(-at / .16)
        h = band(h, 180, 3800 / dull, 1); late = burst(r, d, [(45, 170, .0052, d * .30), (170, 600, .0050, d * .24), (600, 1800 / dull, .0030, d * .15), (1800, 5200 / dull, .0011, d * .07)]) * (1 - np.exp(-t / .03))
        h += late
        for at, g in echo or (): k = burst(r, .22, [(70, 1300 / dull, .010 * g, .05)]) * np.minimum(1, T(.22) / .035); h = put(h, k, at + ch * r.u(.0, .016) * width)[:len(t)]
        out.append(h)
    return np.stack(out)
def wetmix(x, h, L, db, w0=.06, w1=.16):
    """Add the surroundings at a chosen level below the bang itself."""
    ref = np.sqrt(np.mean(x[:n(.05)] ** 2)); o = np.stack([fftconvolve(x, c)[:n(L)] for c in h]); o = o - np.stack([sosfilt(butter(1, 60, 'lp', fs=SR, output='sos'), c) for c in o]); o *= ref * 10 ** (db / 20) / (np.sqrt(np.mean(o[:, n(w0):n(w1)] ** 2)) + 1e-9); m = min(o.shape[1], len(x)); o[:, :m] += x[:m]; return o
def shot(r, s, far=False):
    """One gunshot. s: f thump pitch, w weight, crack, hiss, len of the roll, mech (delay, pitch, loudness, weight), drive."""
    d = .42; f = r.j(s['f'], .03); w = s['w']; tt = T(.03); tf = .0007 * s.get('big', 1); fr = (1 - tt / tf) * np.exp(-1.1 * tt / tf); fr = band(fr, 0, 15000)
    c, h, B = s['crack'], s['hiss'], s.get('big', 1); x = np.zeros(n(d)); x = put(x, fr, 0, 2.0 * c); x = put(x, fr, r.j(.0042, .15), -.8 * c)
    x = put(x, burst(r, d, [(70, 170, .42 * w, r.j(.050) * B), (170, 420, .85 * w, r.j(.042) * B ** .5), (420, 1100, .95, r.j(.028)), (1100, 2600, .70 * c, r.j(.017))])); x = put(x, sweep(f, 2.4, .012, .050 * B, d), .0006, .95 * w); k = s.get('drive', 1.15) * 1.35; x = np.tanh(x * k) / np.tanh(k)
    x = put(x, burst(r, .2, [(1800, 5200, .34 * c, r.j(.013)), (5200, 15000, .22 * h, r.j(.0085))])); x = put(x, fr, 0, .9 * c); x = band(np.tanh(x * .9), 38, 17500)
    if far:
        q = fade(band(x, 40, 900, 1), .004); L = s['len'] * 1.5; h = space(r, L, .3, 1, 2.6, [(r.u(.28, .5), 2.6), (r.u(.7, 1.0), 1.7)]); o = wetmix(q, h[:1], L, -7, .08, .3); return norm(fade(o, .003, .4), .9)
    L = s['len']; h = space(r, L, .15, 1, s.get('dull', 1.0), [(r.u(.26, .42), 1.0 * w), (r.u(.55, .85), .55 * w)] if L > 1 else None); o = wetmix(x, h, L, s.get('room', -16))
    for at, base, g, z in s.get('mech', ()): k = clack(r, r.j(base), z, .022 + .012 * z, 260 / max(.5, z)); p = r.u(.42, .58); i = n(r.j(at, .05)); e = min(o.shape[1], i + len(k)); o[0, i:e] += k[:e - i] * g * (1.2 - p); o[1, i:e] += k[:e - i] * g * (.2 + p)
    return norm(fade(np.tanh(o * 1.05), .00012, .25 if L > 1 else .12), .97)
rifle = dict(f=64, w=1.0, crack=1.0, hiss=1.0, len=2.3, drive=1.3)
GUNS = {
    'mosin_fi': dict(rifle, f=66, crack=1.08), 'mosin_su': dict(rifle, f=61, w=1.05, hiss=.9), 'svt38': dict(rifle, f=70, w=.92, crack=1.12, hiss=1.2, len=1.9, mech=[(.034, 1900, .13, .8), (.085, 1500, .16, 1)]),
    'ls26': dict(rifle, f=82, w=.86, crack=1.0, hiss=1.0, len=1.15, room=-19, mech=[(.022, 2300, .15, .8), (.062, 1500, .17, 1.0)]), 'dp27': dict(rifle, f=74, w=.98, crack=.88, hiss=.8, len=1.2, room=-18, mech=[(.028, 1250, .2, 1.2), (.066, 1750, .14, .9)]),
    'suomi': dict(f=112, w=.66, crack=.62, hiss=.7, len=.85, room=-20, drive=1.0, mech=[(.016, 1700, .30, 1.0), (.044, 2300, .20, .7)]), 'ppd': dict(f=128, w=.58, crack=.82, hiss=1.05, len=.85, room=-19, drive=1.1, mech=[(.018, 2100, .26, .8), (.05, 2700, .17, .6)]),
    'l35': dict(f=122, w=.60, crack=.7, hiss=.75, len=1.1, room=-19, mech=[(.026, 2900, .16, .5), (.06, 3300, .12, .4)]), 'tt33': dict(f=136, w=.56, crack=1.0, hiss=1.25, len=1.2, room=-18, drive=1.25, mech=[(.024, 3200, .14, .45), (.056, 3600, .11, .4)]),
    'l39': dict(f=44, w=1.35, crack=1.05, hiss=.85, len=3.0, big=1.7, drive=1.7, mech=[(.075, 900, .2, 1.8), (.16, 1150, .17, 1.6)]), 'gun37': dict(f=41, w=1.35, crack=.95, hiss=.8, len=3.3, big=1.9, drive=1.8, mech=[(.15, 700, .13, 2)]), 'gun45': dict(f=36, w=1.5, crack=.9, hiss=.7, len=3.6, big=2.3, drive=2.0, mech=[(.17, 620, .13, 2.2)]),
    'ppsh': dict(f=121, w=.62, crack=.90, hiss=.95, len=.8, room=-19, drive=1.15, mech=[(.015, 1850, .28, .9), (.040, 2450, .18, .6)]), 'ptrd': dict(f=47, w=1.35, crack=1.25, hiss=1.05, len=3.1, big=1.6, drive=1.8, mech=[(.09, 1000, .18, 1.6), (.19, 1300, .15, 1.3)]),
    'gun75': dict(f=34, w=1.6, crack=1.12, hiss=.8, len=3.9, big=2.5, drive=2.1, mech=[(.19, 600, .12, 2.3)]), 'gun85': dict(f=31, w=1.75, crack=1.0, hiss=.7, len=4.1, big=2.9, drive=2.2, mech=[(.20, 540, .13, 2.5)]),
    'm1903': dict(rifle, f=62, crack=1.16, hiss=1.05, drive=1.4), 'type38': dict(rifle, f=80, w=.86, crack=.92, hiss=.75, len=2.1, drive=1.15), 'bar': dict(rifle, f=68, w=1.0, crack=1.02, hiss=.95, len=1.2, room=-18, mech=[(.030, 1150, .22, 1.3), (.072, 1500, .17, 1.1)]), 'type96': dict(rifle, f=88, w=.80, crack=.86, hiss=.8, len=1.1, room=-19, mech=[(.024, 2000, .17, .8), (.060, 2400, .15, .7)]),
    'thompson': dict(f=94, w=.86, crack=.46, hiss=.7, len=.95, room=-19, drive=1.25, mech=[(.022, 1350, .30, 1.2), (.058, 1800, .20, .9)]), 'type100': dict(f=138, w=.54, crack=.56, hiss=.85, len=.8, room=-20, drive=1.0, mech=[(.017, 2500, .27, .7), (.042, 3000, .18, .5)]),
    'm1911': dict(f=98, w=.80, crack=.62, hiss=.8, len=1.2, room=-18, drive=1.3, mech=[(.028, 2300, .17, .7), (.066, 2700, .14, .5)]), 'nambu': dict(f=150, w=.50, crack=.72, hiss=.9, len=1.0, room=-20, mech=[(.022, 3100, .14, .4), (.052, 3700, .11, .35)]),
    'k98k': dict(rifle, f=63, w=1.02, crack=1.14, hiss=.95, drive=1.45), 'garand': dict(rifle, f=65, w=1.0, crack=1.10, hiss=1.1, len=2.0, drive=1.35, mech=[(.030, 1700, .16, .9), (.078, 1350, .17, 1.1)]), 'mg42': dict(rifle, f=84, w=.84, crack=1.06, hiss=1.05, len=.95, room=-19, drive=1.4, mech=[(.016, 1900, .16, .9), (.036, 2500, .13, .8)]),
    'type24': dict(rifle, f=61, w=1.03, crack=1.12, hiss=1.0, len=1.05, drive=1.45), 'zb26': dict(rifle, f=71, w=.95, crack=1.05, hiss=1.0, len=1.0, room=-18, drive=1.4, mech=[(.022, 1600, .18, 1.0), (.052, 2100, .16, .9)]), 'm1932': dict(f=121, w=.64, crack=.86, hiss=.95, len=.9, room=-18, drive=1.2, mech=[(.018, 2600, .17, .6), (.040, 3100, .14, .5)]), 'c96': dict(f=119, w=.62, crack=.88, hiss=.98, len=1.15, room=-18, drive=1.2, mech=[(.022, 2700, .16, .5), (.050, 3300, .14, .4)]),
    'mp40': dict(f=106, w=.72, crack=.58, hiss=.75, len=.9, room=-19, drive=1.1, mech=[(.024, 1450, .30, 1.1), (.064, 1900, .22, .9)]), 'p38': dict(f=129, w=.58, crack=.82, hiss=.95, len=1.15, room=-18, drive=1.15, mech=[(.025, 2700, .16, .5), (.058, 3200, .13, .4)]),
    'smle': dict(rifle, f=64, w=1.0, crack=1.13, hiss=1.0, drive=1.42), 'carcano': dict(rifle, f=78, w=.88, crack=.96, hiss=.85, len=2.1, drive=1.2),
    'bren': dict(rifle, f=69, w=1.0, crack=1.0, hiss=.9, len=1.15, room=-18, drive=1.35, mech=[(.028, 1450, .20, 1.1), (.068, 1900, .17, 1.0)]), 'breda30': dict(rifle, f=86, w=.82, crack=.90, hiss=.85, len=1.05, room=-19, mech=[(.026, 1750, .20, .9), (.066, 1300, .20, 1.1)]),
    'sten': dict(f=110, w=.68, crack=.60, hiss=.85, len=.9, room=-19, drive=1.15, mech=[(.026, 1250, .36, 1.2), (.070, 1650, .27, 1.0)]), 'mab38': dict(f=116, w=.68, crack=.88, hiss=.9, len=.9, room=-19, drive=1.15, mech=[(.022, 1850, .24, .8), (.056, 2300, .18, .7)]),
    'enfield2': dict(f=104, w=.76, crack=.50, hiss=.9, len=1.15, room=-18, drive=1.15, mech=[(.040, 2600, .08, .4)]), 'm34': dict(f=146, w=.52, crack=.62, hiss=.85, len=1.0, room=-20, mech=[(.022, 2900, .15, .45), (.052, 3500, .12, .4)]),
    'coax': dict(rifle, f=78, w=.85, crack=.62, hiss=.5, len=1.0, room=-20, dull=1.3, mech=[(.026, 1350, .24, 1.1), (.062, 1800, .16, .9)]),
}
def blast(r, far=False):
    d = 1.5; x = burst(r, d, [(35, 100, .9, .22), (100, 300, 1.3, .15), (300, 900, 1.1, .095), (900, 2600, .7, .055), (2600, 12000, .45, .028)]); x = put(x, sweep(r.j(34), 2.6, .03, .22, d), 0, 1.5); x = np.tanh(x * 1.7); x = put(x, burst(r, .4, [(900, 3000, .25, .03), (3000, 13000, .22, .014)]))
    if far: q = fade(band(x, 25, 520, 1), .008); h = space(r, 4.2, .35, 1, 3, [(r.u(.3, .6), 3), (r.u(.8, 1.3), 2)]); return norm(fade(wetmix(q, h[:1], 4.2, -7, .2, .6), .006, .8), .92)
    h = space(r, 3.6, .12, 1, 1.5, [(r.u(.3, .5), 1.2), (r.u(.8, 1.1), .8)]); o = wetmix(x, h, 3.6, -15, .3, .7)
    for _ in range(46): # clods and splinters coming down again
        at = .25 + r.u(0, 1) ** 1.4 * 2.2; k = knock(r, r.u(110, 420), r.u(.006, .02), .8, .1) * r.u(.02, .09) * np.exp(-at * .55); p = r.u(0, 1); i = n(at); e = min(o.shape[1], i + len(k)); o[0, i:e] += k[:e - i] * (1 - p); o[1, i:e] += k[:e - i] * p
    return norm(fade(np.tanh(o * 1.1), .0002, .7), .97)
def tubeshot(r, far=False):
    """Panzerfaust: a hollow thump, a roar out of the back, and the bomb on its way."""
    d = 1.0; x = burst(r, d, [(45, 160, 1.2, .070), (160, 480, 1.1, .075), (480, 1500, .85, .080), (1500, 5000, .55, .060), (5000, 14000, .25, .035)]); x = put(x, sweep(r.j(58), 1.6, .02, .11, d), 0, 1.3); x = np.tanh(x * 1.5)
    if far: return norm(fade(wetmix(fade(band(x, 35, 700, 1), .006), space(r, 3.0, .3, 1, 2.8, [(r.u(.3, .5), 2)])[:1], 3.0, -7, .1, .4), .005, .5), .8)
    h = space(r, 2.4, .13, 1, 1.4, [(r.u(.26, .42), 1.0)]); o = wetmix(x, h, 2.4, -15, .15, .4); w = whoosh(r, .9, 260, 1900, .22) * .5; o[:, n(.05):n(.05) + len(w)] += w; return norm(fade(np.tanh(o * 1.1), .0002, .4), .97)
def small(f): return lambda r: norm(fade(f(r)))
def seq(*k):
    """Parts one after another: (time, sound, loudness)."""
    o = np.zeros(n(.05))
    for at, x, g in k: o = put(o, x, at, g)
    return o
def cloth(r, d=.3, g=1.0): t = np.linspace(0, 1, n(d)); x = band(r.noise(d), 250, 2600, 1); m = band(r.noise(d), 0, 22); m = np.maximum(0, .6 + m / (m.std() + 1e-9) * .5); return x / x.std() * m * np.sin(np.pi * t) ** 1.2 * .2 * g
def whoosh(r, d=.3, lo=180, hi=1500, at=.45): t = np.linspace(0, 1, n(d)); a, b = band(r.noise(d), lo, hi * .55), band(r.noise(d), lo * 2, hi); e = np.exp(-((t - at) / .2) ** 2); return (a / a.std() + b / b.std() * e) * e * .2
def shell(r, base, tau, hops): o = np.zeros(n(.05)); at = 0; g = 1.0; seed = [base * k * r.u(.99, 1.01) for k in (1, 1.52, 2.31, 2.9, 3.7)]; return norm(seq(*[(a, sum(np.sin(2 * np.pi * f * T(tau * 6) + r.u(0, 6)) * np.exp(-T(tau * 6) / (tau / (1 + i * .5))) * .7 ** i for i, f in enumerate(seed)) * (1 - np.exp(-T(tau * 6) / .0004)) + np.pad(burst(r, .02, [(2500, 12000, .4, .002)]), (0, max(0, n(tau * 6) - n(.02))))[:n(tau * 6)], q) for a, q in hops]))
def crunch(r, d=.3, hard=1.0):
    """Boot in cold snow: many tiny grains breaking, heel first, then the sole."""
    o = np.zeros(n(d + .08)); t = T(d + .08)
    for k in range(150): u = r.u(0, 1); at = (.055 * u if k < 55 else .07 + .13 * u ** .8) * d / .3; g = r.u(.15, 1) ** 2 * (1.1 * (1 - .5 * u) if k < 55 else .85 * (1 - u ** 2.5)); i = n(at); L = n(r.u(.002, .007)); x = r.r.standard_normal(L) * np.hanning(L); e = min(len(o), i + L); o[i:e] += x[:e - i] * g
    o = band(o, 420, 6800, 1) ; o /= o.std() * 6; b = burst(r, d, [(60, 220, .16, .03), (60, 260, .13, .045, .075)]); return norm(put(o, b * hard), .8)
def deepstep(r):
    """Boot sinking through deep snow: a soft whump, slow crunching on the way down, then the leg dragged out again."""
    d = .52; o = np.zeros(n(d))
    for k in range(210): u = r.u(0, 1); at = .015 + .20 * u ** .75; g = r.u(.15, 1) ** 2 * (1 - .75 * u); i = n(at); L = n(r.u(.004, .012)); x = r.r.standard_normal(L) * np.hanning(L); o[i:i + L] += x[:len(o) - i] * g
    o = band(o, 260, 3300, 1); o /= o.std() * 6; t = T(d); lift = band(r.noise(d), 500, 2600, 1); lift /= lift.std(); o += lift * .055 * np.exp(-((t - .36) / .055) ** 2); return norm(put(o, burst(r, d, [(45, 170, .30, .055), (90, 320, .16, .08, .03)])), .85)
def squeak(r):
    """Hard packed snow at ten below: short, dry and squeaking."""
    d = .24; o = crunch(r, .17, .8) * .8; t = T(d); f = r.u(820, 1080) * (1 - .28 * t / d); s = np.sin(2 * np.pi * np.cumsum(f * (1 + .02 * band(r.noise(d), 0, 60) * 40)) / SR); g = np.abs(band(r.noise(d), 0, 160)); g /= g.max(); s *= g * np.exp(-((t - .10) / .045) ** 2); return norm(put(o, band(s, 500, 4200, 1) * .20), .8)
def bodyfall(r):
    """A man drops into the snow with all he carries."""
    o = burst(r, .7, [(40, 140, .75, .07), (120, 420, .40, .05)]); o = put(o, deepstep(r), .01, .7); o = put(o, cloth(r, .3), .0, .5); return norm(put(o, deepstep(r), .16, .35), .9)
def snowslide(r):
    """Loose snow slides off a branch, falls and lands in soft lumps."""
    d = 1.5; t = T(d); x = band(r.noise(d), 900, 5200, 1); x /= x.std(); o = x * .10 * np.exp(-((t - .35) / .22) ** 2)
    for k in range(9): at = .62 + r.u(0, .6); o = put(o, burst(r, .2, [(70, 300, r.u(.12, .4), .04), (400, 2400, r.u(.04, .12), .03)]), at, 1)
    return norm(fade(o, .02, .2), .8)
def grass(r, d=.34):
    """Boot in long grass: stalks brushing past, then a soft heel on turf."""
    t = T(d); o = np.zeros(n(d)); a = band(r.noise(d), 1500, 7800, 1); a /= a.std(); g = np.abs(band(r.noise(d), 0, 70)); g /= g.max(); o += a * g * .13 * np.exp(-((t - .10) / .065) ** 2)
    for _ in range(26): i = n(.02 + .22 * r.u(0, 1) ** 1.2); L = n(r.u(.002, .006)); x = r.r.standard_normal(L) * np.hanning(L) * r.u(.02, .10); o[i:i + L] += x[:len(o) - i]
    return norm(put(o, burst(r, .18, [(55, 180, .20, .026), (180, 620, .07, .018), (55, 200, .11, .03, .075)]), .055), .7)
def soil(r, d=.26):
    """Boot on a dry dirt road: a dull thud and grit under the sole."""
    o = burst(r, d, [(60, 200, .34, .024), (200, 700, .15, .014), (60, 220, .20, .026, .080)]); t = T(d)
    for _ in range(60): i = n(.004 + .17 * r.u(0, 1)); L = n(r.u(.0012, .004)); x = r.r.standard_normal(L) * np.hanning(L) * r.u(.03, .20) ** 1.2; o[i:i + L] += x[:len(o) - i]
    return norm(band(o, 45, 7500, 1), .8)
def drops(r, o, count, lo, hi, a, b, g=.12):
    """Single drops: short rising blips."""
    for _ in range(count): q = r.u(.012, .035); t = T(q); f = r.u(lo, hi); o = put(o, np.sin(2 * np.pi * (f * t + f * 9 * t * t)) * np.exp(-t / (q * .3)) * (1 - np.exp(-t / .0008)), r.u(a, b), r.u(.2, 1) * g)
    return o
def wade(r, d=.55):
    t = T(d); x = band(r.noise(d), 350, 5200, 1); x /= x.std(); m = np.abs(band(r.noise(d), 0, 40)); m /= m.max(); o = x * .16 * (.35 + m) * (np.exp(-((t - .07) / .05) ** 2) + .6 * np.exp(-((t - .27) / .09) ** 2)); o = put(o, burst(r, .3, [(70, 300, .3, .04), (300, 900, .18, .03)]), .01); return norm(fade(drops(r, o, 26, 500, 1900, .1, .45), .002, .08), .75)
def splash(r, big=False):
    d = 1.9 if big else .5; t = T(d); o = burst(r, d, [(50, 260, .8, .10), (260, 1200, .7, .13), (1200, 6500, .5, .16)] if big else [(120, 700, .5, .02), (700, 5200, .5, .035)]); x = band(r.noise(d), 900, 7000, 1); x /= x.std(); o += x * (.20 * np.exp(-((t - .75) / .30) ** 2) if big else .05 * np.exp(-((t - .14) / .07) ** 2)); return norm(fade(drops(r, o, 90 if big else 12, 400, 1700, .3 if big else .08, 1.6 if big else .35, .10), .0006, .3 if big else .1), .85)
def wetstone(r, d=.30):
    """Boot on wet cobbles: a hard heel, a thin slap of water and the sole rolling off with a faint squelch."""
    t = T(d); o = seq((0, knock(r, r.u(120, 165), .013, .7), .9), (.002, burst(r, .06, [(500, 3000, .24, .008)]), 1), (r.u(.07, .095), knock(r, r.u(170, 240), .010, .5), .42)); o = put(np.zeros(n(d)), o)[:n(d)]; x = band(r.noise(d), 1400, 7600, 1); x /= x.std(); o += x * (.085 * np.exp(-((t - .022) / .014) ** 2) + .040 * np.exp(-((t - .105) / .028) ** 2)); return norm(fade(drops(r, o, 5, 900, 2600, .03, .16, .05), .0006, .06), .75)
def puddle(r, d=.42):
    """Boot in a shallow puddle on stone."""
    t = T(d); x = band(r.noise(d), 600, 7000, 1); x /= x.std(); m = np.abs(band(r.noise(d), 0, 60)); m /= m.max(); o = x * .20 * (.4 + m) * (np.exp(-((t - .03) / .022) ** 2) + .45 * np.exp(-((t - .15) / .05) ** 2)); o = put(o, knock(r, r.u(110, 150), .014, .5), .004, .5); o = put(o, burst(r, .15, [(200, 900, .22, .02)]), .006); return norm(fade(drops(r, o[:n(d)], 14, 700, 2600, .06, .34, .09), .001, .08), .8)
def gull(r):
    """Herring gulls over the harbour: a few falling cries, or a short mewing."""
    o = np.zeros(n(.05)); long_ = r.u(0, 1) < .6; at = 0.0; f = r.u(880, 1040)
    for i in range(r.r.integers(4, 8) if long_ else r.r.integers(1, 3)):
        q = r.u(.20, .27) if long_ else r.u(.45, .7); t = np.linspace(0, 1, n(q)); p = f * (1 + .55 * np.sin(np.pi * np.minimum(1, t * 1.6)) ** .7 * (1 - .35 * t)) * r.u(.97, 1.03) * (1 + .012 * np.sin(2 * np.pi * 31 * t * q)); ph = 2 * np.pi * np.cumsum(p) / SR; s = sum(g * np.sin(k * ph + k) for k, g in ((1, .5), (2, 1), (3, .8), (4, .35), (5, .22), (6, .1))); s += band(r.noise(q), 1500, 5000, 1)[:len(s)] * .25; o = put(o, s * np.sin(np.pi * t) ** .55, at, r.u(.75, 1) * (.6 + .4 * min(1, i / 2))); at += q + r.u(.07, .11)
    return aloft(r, band(o, 700, 6500, 1) * .4, 1.2)
def swift(r):
    """Swifts racing round the roofs: thin screams that sweep past."""
    d = r.u(1.0, 1.5); t = T(d); o = np.zeros(n(d))
    for k in range(3): f = r.u(4600, 5600) * (1 + .10 * np.sin(np.pi * t / d + k)) * (1 - .12 * t / d); o += np.sin(2 * np.pi * np.cumsum(f) / SR + k) * (.5 + .5 * np.sin(2 * np.pi * r.u(42, 60) * t)) * np.sin(np.pi * np.clip((t - .08 * k) / (d * .85), 0, 1)) ** 1.5 * .4
    return aloft(r, o, .7)
def clods(r): o = burst(r, .5, [(70, 260, .8, .022), (260, 1100, .45, .016), (1100, 5000, .2, .010)]); [o := put(o, knock(r, r.u(120, 380), .008, .8, .06), r.u(.08, .38), r.u(.03, .14)) for _ in range(9)]; return norm(o, .85)
def fallgrass(r): o = burst(r, .7, [(40, 140, .85, .07), (120, 420, .45, .05)]); o = put(o, grass(r), .02, .8); o = put(o, cloth(r, .3), .0, .7); o = put(o, clack(r, 1500, .8, .02, 320), .09, .10); return norm(put(o, grass(r), .20, .4), .9)
def leaves(r):
    """A tree shaken by a hit: a rush through the leaves and a few that flutter down."""
    d = 1.7; t = T(d); x = band(r.noise(d), 1700, 9000, 1); x /= x.std(); m = np.abs(band(r.noise(d), 0, 24)); m /= m.max(); return norm(fade(x * (.25 + m) * (np.exp(-((t - .22) / .16) ** 2) + .32 * np.exp(-((t - .8) / .4) ** 2)), .02, .3), .7)
def tweet(notes):
    """Whistled notes: (start, length, pitch from, pitch to, loudness, bend)."""
    o = np.zeros(n(.05))
    for at, q, a, b, g, k in notes: t = np.linspace(0, 1, n(q)); f = a + (b - a) * t + k * np.sin(np.pi * t); p = 2 * np.pi * np.cumsum(f) / SR; o = put(o, (np.sin(p) + .12 * np.sin(2 * p + .4)) * np.sin(np.pi * t) ** .6, at, g)
    return o
def aloft(r, x, L=.9):
    """Heard from up in a tree at the forest edge."""
    h = np.zeros(n(L))
    for _ in range(70): i = n(r.u(.01, 1) ** 1.6 * L * .8); h[i] += r.r.choice([-1, 1]) * np.exp(-i / SR / .2) * .10
    y = fftconvolve(np.concatenate([x, np.zeros(n(L))]), band(h, 600, 6000, 1))[:len(x) + n(L)]; y[:len(x)] += x; return norm(fade(y, .002, .2), .7)
def warbler(r):
    """Willow warbler: soft whistles sinking down the scale. The sound of a Finnish summer."""
    N, at, f = r.r.integers(13, 18), 0.0, r.u(5000, 5500); L = []
    for i in range(N): u = i / N; q = .055 + .05 * u + r.u(0, .012); g = (.25 + .75 * np.sin(np.pi * min(1, u * 1.1 + .15))); p = f * (1 - .47 * u) + r.u(-120, 120) + (250 if i % 2 else 0); L.append((at, q, p * 1.10, p * .90, g, -p * .03)); at += q + .035 + .05 * u + r.u(0, .015)
    return aloft(r, tweet(L))
def finch(r):
    at, f = 0.0, r.u(4300, 4800); L = []
    for part, (cnt, q, gap, k) in enumerate(((5, .055, .06, 1.0), (6, .05, .045, .82), (7, .04, .032, .66))):
        for i in range(cnt): p = f * k * r.u(.98, 1.02); L.append((at, q, p * 1.22, p * .82, .5 + .4 * part / 2, 0)); at += q + gap
    L += [(at + .02, .10, f * .60, f * .95, 1, 300), (at + .15, .13, f * .92, f * .55, .9, 200)]; return aloft(r, tweet(L))
def cuckoo(r):
    a = r.u(660, 700); L = [q for i in range(r.r.integers(4, 7)) for q in ((i * 1.28, .20, a * 1.01, a * .98, 1, 4), (i * 1.28 + .36, .32, a * .815, a * .80, .85, 3))]; return aloft(r, band(tweet(L), 300, 1800, 1), 1.4)
def lark(r):
    at = 0.0; L = []
    while at < 4.6:
        p, m, q = r.u(2700, 4700), r.r.integers(3, 9), r.u(.026, .055); b = p * r.u(.78, 1.28); k = r.u(-500, 500); g = r.u(.45, 1) * min(1, at / .8 + .3) * min(1, (4.9 - at) / .8)
        for _ in range(m): L.append((at, q, p, b, g, k)); at += q + r.u(.008, .02)
        at += r.u(.0, .035)
    return aloft(r, tweet(L), .5)
def loopable(x, f=.4): k = n(f); w = np.linspace(0, 1, k); y = x[..., :-k].copy(); y[..., :k] = x[..., :k] * np.sqrt(w) + x[..., -k:] * np.sqrt(1 - w); return y
def engine(r, hz=24.0, d=4.0):
    """Four air-cooled cylinders at a steady speed; the game bends the pitch."""
    N = int(round((d + .4) * hz * 2)); o = np.zeros(n(d + .8)); amp = [1, .86, .95, .8]
    for k in range(N):
        at = k / (hz * 2) + r.u(-.0009, .0009) + .002; g = amp[k % 4] * r.u(.85, 1.1); o = put(o, sweep(r.j(68, .03) + (k % 4) * 6, 1.1, .006, .017, .09), at, g); o = put(o, burst(r, .05, [(200, 900, .30, .008), (900, 3200, .13, .005)]), at + .001, g)
        o = put(o, modes(r, 2300 + (k % 4) * 260, 4, .006, d=.03), at + .009, .07)
    t = T(d + .4); o = o[:len(t)]; o = np.tanh(o * 1.2); fan = band(r.noise(d + .4), 300, 1500, 1); o += fan / fan.std() * .055 + np.sin(2 * np.pi * hz * 9.02 * t) * .025 + np.sin(2 * np.pi * hz * 14.1 * t) * .012; return norm(loopable(band(o, 38, 9000)), .85)
def motor(r, fire, amp, f0, clat, breath, whine=(), drive=1.2, tau=.012, d=4.0):
    """Water-cooled engine: fire = bangs a second, amp = how even the cylinders are, clat = hard knocking (diesel), whine = gears."""
    k_ = len(amp); fire = round(d * fire / k_) * k_ / d; o = np.zeros(n(d + 1.0)); late = [r.u(-.16, .16) / fire for _ in amp]; tone = [r.u(.75, 1.45) for _ in amp]
    for k in range(int((d + .4) * fire)):
        at = k / fire + .004 + late[k % k_] + r.u(-.05, .05) / fire; g = amp[k % k_] * r.u(.8, 1.15); o = put(o, sweep(f0 * tone[k % k_], .9, .005, tau, .07), at, g); o = put(o, burst(r, .035, [(110, 420, .34, .008), (420, 1400, .22, .006), (1400, 3600, .06, .003)]), at + .001, g)
        if clat: o = put(o, modes(r, 1750 + (k % k_) * 130, 5, .0035, d=.022), at + .003, clat * r.u(.6, 1.1))
    t = T(d + .4); o = np.tanh(o[:len(t)] * drive); air = band(r.noise(d + .4), 220, 1500, 1); o += air / air.std() * breath * (1 + .25 * np.sin(2 * np.pi * fire / k_ * t))
    for f, g in whine: o += np.sin(2 * np.pi * round(f * d) / d * t + .6 * np.sin(2 * np.pi * 3 * t)) * g
    return norm(loopable(band(o, 32, 8000)), .85)
def rolling(r, d=4.0):
    """Truck tyres and a rattling bed on a dirt road."""
    x = band(r.noise(d + .5), 55, 360); g = band(r.noise(d + .5), 500, 3800, 1); m = np.abs(band(r.noise(d + .5), 0, 14)); o = x / x.std() * .22 + g / g.std() * .05 * (.4 + m / m.max())
    for _ in range(70): o = put(o, burst(r, .02, [(700, 6000, 1, .002)]), r.u(0, d + .4), r.u(.03, .16))
    for _ in range(16): o = put(o, knock(r, r.u(130, 300), .016, .8, .1), r.u(0, d + .3), r.u(.08, .26))
    return norm(loopable(o[:n(d + .5)], .5), .8)
def river(r, d=7.0):
    """Slow water along the banks: soft murmur with small gurgles."""
    x = band(r.noise(d + .6), 240, 1500, 1); m = band(r.noise(d + .6), 0, 1.6); o = x / x.std() * (.10 + .03 * m / (m.std() + 1e-9)) + band(r.noise(d + .6), 1500, 5200, 1) * .012; o = drops(r, o, 150, 260, 900, 0, d + .5, .10); return norm(loopable(o[:n(d + .6)], .6), .6)
def lapping(r, d=9.0):
    """Small waves against a stone quay: slow slaps, hollow gulps under the edge and water running off."""
    L = d + .8; t = T(L); x = band(r.noise(L), 250, 1300, 1); m = band(r.noise(L), 0, .9); o = x / x.std() * (.05 + .02 * np.clip(m / (m.std() + 1e-9), -1.5, 2)); at = .2
    while at < d + .1:
        q = r.u(.35, .7); u = T(q); s = band(r.noise(q), 180, r.u(1500, 3200), 1); o = put(o, s / s.std() * np.sin(np.pi * np.minimum(1, u / q)) ** 1.5 * r.u(.08, .2), at); o = put(o, sweep(r.u(150, 260), .5, .05, .05, .25), at + r.u(.05, .2), r.u(.08, .24)); o = drops(r, o, r.r.integers(3, 9), 380, 1300, at + .15, at + q + .3, .09); at += r.u(.5, 1.3)
    return norm(loopable(o[:n(L)], .8), .6)
def dripping(r, d=8.0):
    """After the rain: gutters drip on stone and into puddles, and a drainpipe still trickles."""
    L = d + .6; o = np.zeros(n(L)); x = band(r.noise(L), 900, 4200, 1); m = np.abs(band(r.noise(L), 0, 22)); o += x / x.std() * (.010 + .030 * m / m.max()); o = drops(r, o, 70, 700, 1600, 0, d + .4, .06)
    for lane in range(6):
        step = r.u(.42, 1.35); at = r.u(0, step); f = r.u(900, 2300); wet = lane % 2
        while at < d + .4: o = put(o, burst(r, .03, [(1800, 8000, .5, .0022)]) if not wet else np.zeros(9), at, .35); o = drops(r, o, 1 if wet else 0, f * .96, f * 1.04, at, at + .002, .34); at += step * r.u(.97, 1.03)
    return norm(loopable(o[:n(L)], .5), .5)
def insects(r, d=8.0):
    """A meadow in the sun: grasshoppers far and near, very thin."""
    t = T(d + .6); o = np.zeros(len(t))
    for _ in range(5): f, p, w = r.u(6200, 9000), r.u(0, 6), round(r.u(9, 14) * d) / d; x = band(r.noise(d + .6), f * .9, f * 1.1, 1); x /= x.std(); slow = np.clip(np.sin(2 * np.pi * round(r.u(.12, .4) * d) / d * t + p) * 1.6, 0, 1); o += x * slow * np.maximum(0, np.sin(2 * np.pi * w * t + p)) ** 2 * r.u(.2, 1)
    f = 175 + 14 * band(r.noise(d + .6), 0, 1.2) * 60; b = np.sin(2 * np.pi * np.cumsum(f) / SR); b = np.tanh(b * 2.2) * np.exp(-((t - 3.1) / .9) ** 2); return norm(loopable(o + band(b, 150, 1800, 1) * .5, .6), .5)
def tracks(r, d=4.0):
    o = np.zeros(n(d + .8)); step = 1 / 12.0
    for k in range(int((d + .4) / step)): at = k * step + r.u(-.004, .004) + .004; o = put(o, clack(r, r.j(820 + (k % 3) * 140, .08), 1.2, .03, 210), at, r.u(.4, .8)); o = put(o, burst(r, .06, [(500, 3800, .22, .016)]), at + .02, r.u(.5, 1))
    for k in range(9): at = r.u(0, d); f = r.u(1500, 2700); q = .10 + r.u(0, .14); t = T(q); o = put(o, np.sin(2 * np.pi * np.cumsum(f * (1 + .06 * np.sin(2 * np.pi * r.u(5, 14) * t))) / SR) * np.sin(np.pi * t / q) ** 2, at, r.u(.05, .13))
    g = band(r.noise(d + .4), 60, 420); o = o[:n(d + .4)]; o += g / g.std() * .14; return norm(loopable(o), .85)
def crank(r, d=2.0):
    o = np.zeros(n(d + .5)); step = 1 / 17.0
    for k in range(int((d + .3) / step)): o = put(o, modes(r, 1500 + (k % 2) * 260, 6, .010, d=.05), k * step + .003, r.u(.35, .6))
    g = band(r.noise(d + .3), 250, 1400, 1); o = o[:n(d + .3)] + g / g.std() * .05 * (1 + .3 * np.sin(2 * np.pi * 2 * T(d + .3))); return norm(loopable(o, .3), .7)
def flames(r, d=5.0):
    x = band(r.noise(d + .5), 50, 420); m = band(r.noise(d + .5), 0, 5); o = x / x.std() * (.5 + .18 * m / (m.std() + 1e-9)) * .4; o += band(r.noise(d + .5), 600, 3500, 1) * .03
    for _ in range(120): o = put(o, burst(r, .02, [(900, 9000, 1, .0022)]), r.u(0, d + .4), r.u(.05, .3) ** 1.3)
    return norm(loopable(o[:n(d + .5)], .5), .75)
def clang(r, base=310): o = seq((0, modes(r, base, 16, .30, 2.2, .86, 1.8), 1.0), (0, modes(r, base * 2.7, 12, .09, 2.4, .85, .7), .8), (0, burst(r, .2, [(120, 600, .5, .03), (2000, 11000, .5, .006)]), 1), (0, sweep(95, 1.5, .01, .06, .3), 1.1)); return np.tanh(o * 1.3)
def churchbell(r, f=196.0, d=6.5):
    """A bell of half a ton that the wind has set going: one stroke, a little cracked."""
    t = T(d); o = sum(g * np.sin(2 * np.pi * f * k * (1 + e) * t + r.u(0, 6.28)) * np.exp(-t / tau) for k, g, tau in ((.5, .55, 3.2), (1, .8, 2.1), (1.19, .62, 1.7), (1.5, .30, 1.2), (2.0, .85, 1.25), (2.52, .26, .7), (2.98, .30, .55), (4.02, .18, .34), (5.3, .10, .2)) for e in (0, .0021)); o[:n(.004)] *= np.linspace(0, 1, n(.004)); o = put(o, burst(r, .08, [(900, 5200, .5, .012)]), 0, .5); return fade(o, r=.8)
def howl(r, d=4.4):
    """Shells on their way: a thin whistle far off that sinks and grows into a rush of air."""
    t = T(d); u = t / d; f0, f1 = r.u(1150, 1350), r.u(430, 520); f = f0 + (f1 - f0) * u ** 1.7; f = f * (1 + .006 * np.sin(2 * np.pi * r.u(7, 10) * t) + .012 * norm(band(r.noise(d), 0, 3), 1)); ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + .35 * np.sin(2.01 * ph + 1) + .16 * np.sin(2.98 * ph); w = band(r.noise(d), 350, 2600, 1); w /= w.std(); low = band(r.noise(d), 90, 420, 1); low /= low.std(); trem = 1 + .25 * norm(band(r.noise(d), 4, 22), 1)
    o = (tone * .30 * (1 - .45 * u) + w * .16 * (.25 + u) + low * .20 * u ** 3) * trem * (.05 + .95 * u ** 2.2) * np.minimum(1, t / .5); return fade(norm(o, .8), .05, .10)
def dustroar(r, d=11.0):
    """A wall of dust far off: a broad, rolling growl, more felt than heard, with slow swells."""
    L = d + 1.2; a = band(r.noise(L), 45, 170); b = band(r.noise(L), 150, 520, 1); c = band(r.noise(L), 480, 1500, 1); w = lambda f, k: np.clip(1 + k * norm(band(r.noise(L), 0, f), 1), .15, 2); o = a / a.std() * .26 * w(.8, .7) + b / b.std() * .17 * w(1.3, .8) + c / c.std() * .035 * w(2.2, .9); return norm(loopable(np.tanh(o * 1.5)[:n(L)], 1.2), .8)
def duststorm(r, d=13.0):
    """In the middle of it: the rush of the wind, and grains of sand that hiss over the ground, over cloth and against walls."""
    L = d + 1.2; g = lambda f, k: np.clip(1 + k * norm(band(r.noise(L), 0, f), 1), .08, 2.2); a = band(r.noise(L), 110, 420, 1); b = band(r.noise(L), 380, 1250, 1); s = band(r.noise(L), 3200, 9500, 1); s2 = band(r.noise(L), 1800, 4200, 1); slow = g(.5, .9)
    o = a / a.std() * .15 * g(.7, .6) + b / b.std() * .062 * slow + s / s.std() * .026 * slow ** 1.6 * g(9, .5) + s2 / s2.std() * .020 * g(1.6, 1.0) ** 2
    for _ in range(420): o = put(o, burst(r, .012, [(2600, 11000, 1, .0011)]), r.u(0, d + 1.0), r.u(.01, .09) ** 1.2)
    return norm(loopable(np.tanh(o[:n(L)] * 1.3), 1.2), .75)
def whistle(r, d=1.5):
    """An officer's pea whistle: one long breath, with the pea rattling round in it."""
    t = T(d); f0 = r.u(2650, 2850); rate = r.u(38, 44); swell = np.minimum(1, t / .035) * np.minimum(1, np.maximum(0, (d - .12 - t) / .07)); rock = np.sin(2 * np.pi * np.cumsum(rate * (.8 + .2 * np.minimum(1, t / .2)) * (1 + .05 * norm(band(r.noise(d), 0, 5), 1))) / SR)
    f = f0 * (1 - .05 * np.exp(-t / .05) + .016 * rock); ph = 2 * np.pi * np.cumsum(f) / SR; tone = np.sin(ph) + .22 * np.sin(2 * ph + .4) + .07 * np.sin(3 * ph + 1); b = band(r.noise(d), 1900, 7000, 1); b /= b.std(); return fade(norm((tone * (.62 + .38 * rock) + b * .07 * (1 + .5 * rock)) * swell, .7), .002, .05)
def crownburst(r, d=2.9):
    """A shell in the crown of a big tree: the crack, the trunk tearing, then branches coming down through the branches."""
    o = np.zeros(n(d)); o = put(o, burst(r, .5, [(60, 260, 1.5, .07), (260, 1400, 1.0, .045), (1400, 9000, .9, .018)]), 0, .55); o = put(o, sweep(88, 1.6, .02, .11, .6), 0, 1.1)
    for k in range(9): at = .03 + r.u(0, .55) ** 1.4; o = put(o, seq((0, burst(r, .05, [(900, 7000, .8, .004), (250, 1100, .7, .010)]), 1), (.004, knock(r, r.u(220, 620), .011, .7), .8)), at, r.u(.16, .55) * (1 - at * .6))
    t = T(2.4); g = norm(band(r.noise(2.4), 0, 9), 1); x = band(r.noise(2.4), 1300, 8500, 1); x /= x.std(); o = put(o, x * np.clip(.4 + g, 0, 1.3) * np.minimum(1, t / .35) * np.exp(-t / .75), .3, .085)
    for k in range(16): at = r.u(.45, 2.3); o = put(o, seq((0, burst(r, .06, [(500, 4200, .7, .008)]), 1), (0, knock(r, r.u(140, 420), .014, .5), .7)), at, r.u(.05, .22) * (1.25 - at * .35))
    return norm(fade(np.tanh(o[:n(d)] * 1.2), .0002, .3), .97)
def rico(r): d = r.u(.5, .8); t = T(d); f0 = r.u(2300, 3300); f = f0 * (1 - .55 * (t / d) ** .8) * (1 + .02 * np.sin(2 * np.pi * r.u(28, 60) * t)); w = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (d * .33)) * (1 - np.exp(-t / .006)); return seq((0, w, .5), (0, clack(r, 1900, .7, .03), .9), (0, whoosh(r, d, 900, 5000, .2), .5))
S = scrape
ONE = { # name: (how many versions, recipe)
    'bolt_up': (2, lambda r: seq((0, S(r, .05, 1800, 6500), .6), (.035, clack(r, 2400, .6, .016, 420), .8))), 'bolt_back': (2, lambda r: seq((0, S(r, .085, 1500, 7000, .6, lambda t: t ** .5 * (1 - t ** 6)), 1), (.075, clack(r, 1500, 1, .026, 300), 1))),
    'bolt_fwd': (2, lambda r: seq((0, S(r, .09, 1500, 7000, .6), .9), (.03, modes(r, 3600, 6, .012), .16), (.082, clack(r, 1750, .9, .022, 330), .9))), 'bolt_down': (2, lambda r: seq((0, S(r, .035, 1500, 5500), .5), (.028, clack(r, 1250, 1.3, .02, 240), 1), (.034, knock(r, 190, .02), .5))),
    'clip_in': (2, lambda r: seq((0, clack(r, 3000, .5, .014, 520), .8), (.05, modes(r, 4200, 6, .02), .2))), 'clip_push': (2, lambda r: seq((0, S(r, .14, 1100, 5200, .9, lambda t: .4 + t), .8), *[(.02 + i * .027, clack(r, 2600 + i * 120, .5, .012, 480), .35 + i * .05) for i in range(5)], (.155, clack(r, 1500, 1, .02, 300), .8))),
    'round_in': (3, lambda r: seq((0, modes(r, 3900, 6, .02), .3), (.012, S(r, .05, 1400, 6000), .5), (.06, clack(r, 2100, .7, .016, 380), .9))),
    'mag_out': (2, lambda r: seq((0, clack(r, 2300, .6, .014, 420), .7), (.05, S(r, .11, 900, 4500, .7), .8), (.15, knock(r, 260, .02), .35))), 'mag_in': (2, lambda r: seq((0, S(r, .08, 900, 4500, .7), .7), (.075, clack(r, 1500, 1.2, .02, 250), 1), (.12, clack(r, 2800, .4, .012, 500), .5))),
    'drum_out': (2, lambda r: seq((0, clack(r, 1900, .7, .02, 380), .8), (.06, S(r, .12, 700, 3800, .8), .8), *[(.08 + i * .03, modes(r, r.u(2600, 4200), 5, .012), .13) for i in range(5)])), 'drum_in': (2, lambda r: seq((0, S(r, .07, 700, 3800, .8), .7), (.07, clack(r, 1050, 1.6, .03, 190), 1), (.075, knock(r, 150, .03), .8), *[(.09 + i * .024, modes(r, r.u(2400, 4000), 5, .012), .16 / (1 + i * .4)) for i in range(5)])),
    'pan_out': (2, lambda r: seq((0, clack(r, 1500, .8, .03, 330), .8), (.05, S(r, .12, 600, 3600, .6), .8), (.07, modes(r, 780, 9, .07), .3))), 'pan_in': (2, lambda r: seq((0, modes(r, 700, 10, .08), .5), (0, clack(r, 1100, 1.4, .04, 210), .9), (.09, clack(r, 1900, .9, .022, 330), .8))),
    'pmag_out': (2, lambda r: seq((0, clack(r, 3300, .4, .01, 560), .8), (.03, S(r, .1, 1600, 6500, .4), .7))), 'pmag_in': (2, lambda r: seq((0, S(r, .05, 1600, 6500, .4), .6), (.05, clack(r, 2500, .8, .013, 400), 1))),
    'charge_back': (2, lambda r: seq((0, S(r, .09, 1100, 5500, .7), .9), (.08, clack(r, 1350, 1.2, .03, 260), 1))), 'charge_fwd': (2, lambda r: seq((0, S(r, .04, 1200, 6000), .6), (.035, clack(r, 1150, 1.5, .026, 220), 1), (.05, clack(r, 2300, .6, .02), .4))),
    'slide_back': (2, lambda r: seq((0, S(r, .06, 1800, 7500, .5), .9), (.055, clack(r, 2900, .6, .014, 460), .8))), 'slide_fwd': (2, lambda r: seq((0, S(r, .025, 1800, 7500), .5), (.02, clack(r, 2300, .9, .016, 380), 1))),
    'cloth': (3, lambda r: cloth(r, r.u(.22, .34))), 'raise': (2, lambda r: seq((0, cloth(r, .34), 1), (.1, clack(r, 2600, .4, .012, 500), .16), (.2, knock(r, 300, .014), .22), (.23, clack(r, 3100, .3, .01, 600), .12))), 'swing': (2, lambda r: whoosh(r, .32)), 'throw_': (2, lambda r: seq((0, whoosh(r, .3, 200, 1900), 1), (0, cloth(r, .26), .6))),
    'pull': (2, lambda r: seq((0, S(r, .07, 700, 3000, .8), .7), (.06, knock(r, 520, .008), .5), (.08, burst(r, .5, [(2200, 9000, .3, .16)]) * np.minimum(1, T(.5) / .03), .55))), 'pin': (2, lambda r: seq((0, S(r, .05, 3000, 9000), .5), (.045, modes(r, 4600, 7, .035), .8), (.12, modes(r, 5300, 5, .03), .3))), 'match': (2, lambda r: seq((0, S(r, .13, 2200, 9000, 1.0), .9), (.1, burst(r, .7, [(400, 2500, .35, .2), (2500, 9000, .3, .12)]) * np.minimum(1, T(.7) / .05), .8))),
    'ping': (2, lambda r: seq((0, modes(r, 3050, 5, .16, 2.3, .8, .8), .9), (.002, modes(r, 5200, 5, .07, 2.0, .7, .4), .4), (.0, clack(r, 2600, .5, .012, 600), .35))),  # the empty clip of the Garand flies out
    'churchbell': (2, lambda r: churchbell(r)), 'howl': (3, lambda r: howl(r)), 'whistle': (3, lambda r: whistle(r, r.u(1.1, 1.6))), 'crownburst': (4, lambda r: crownburst(r)),
    'empty': (2, lambda r: seq((0, clack(r, 3400, .4, .008, 700), 1))), 'case': (4, lambda r: shell(r, r.u(3300, 3900), .030, [(0, 1), (r.u(.07, .1), .45), (r.u(.13, .17), .22), (r.u(.19, .22), .1)])), 'case_small': (4, lambda r: shell(r, r.u(5000, 6100), .020, [(0, 1), (r.u(.05, .07), .5), (r.u(.09, .12), .25)])), 'case_big': (3, lambda r: shell(r, r.u(1250, 1500), .075, [(0, 1), (r.u(.11, .15), .5), (r.u(.21, .26), .28), (r.u(.3, .34), .12)])),
    'hit_body': (3, lambda r: seq((0, knock(r, r.u(115, 150), .022, .5), 1), (0, burst(r, .1, [(250, 1700, .3, .013)]), 1), (.006, cloth(r, .1), .5))), 'bipod': (2, lambda r: seq((0, clack(r, 1700, .8, .03, 350), .8), (.09, clack(r, 1400, 1, .03, 300), 1))),
    'step_deep': (6, deepstep), 'step_pack': (6, squeak), 'body_snow': (3, bodyfall), 'snow_drop': (4, snowslide), 'step_snow': (6, crunch), 'step_hard': (5, lambda r: seq((0, knock(r, r.u(95, 135), .020, .6), 1), (.004, burst(r, .08, [(400, 2600, .16, .012)]), 1), (r.u(.06, .085), knock(r, r.u(130, 190), .014, .5), .55), (.02, S(r, .09, 700, 3500, .8), .12))),
    'step_grass': (6, grass), 'step_dirt': (6, soil), 'step_water': (6, wade), 'step_stone': (6, wetstone), 'step_puddle': (6, puddle), 'gull': (5, gull), 'swift': (3, swift), 'hit_dirt': (4, clods), 'splash': (3, lambda r: splash(r, True)), 'splash_small': (4, splash), 'body_grass': (3, fallgrass), 'leaves': (4, leaves), 'bird_warbler': (4, warbler), 'bird_finch': (3, finch), 'bird_cuckoo': (2, cuckoo), 'bird_lark': (3, lark),
    'shell_in': (2, lambda r: seq((0, S(r, .28, 500, 3200, .6, lambda t: .3 + t), .8), (.05, modes(r, 1350, 7, .07), .28), (.27, clack(r, 900, 1.6, .05, 170), 1))), 'breech_open': (2, lambda r: seq((0, clack(r, 1000, 1.4, .04, 200), .8), (.05, S(r, .13, 500, 3000, .5), .8), (.17, clack(r, 760, 1.8, .06, 150), 1), (.32, shell(r, 820, .12, [(0, 1), (.16, .5), (.29, .25)]), .5))), 'breech_close': (2, lambda r: seq((0, S(r, .05, 500, 3000), .5), (.04, clack(r, 700, 2.0, .06, 130), 1), (.045, knock(r, 95, .05), .9))),
    'hit_armor': (3, lambda r: clang(r, r.u(270, 360))), 'pen_armor': (2, lambda r: seq((0, clang(r, r.u(200, 250)), 1), (0, burst(r, .5, [(40, 200, 1.2, .1), (300, 1800, .5, .05)]), .8), (.03, burst(r, .7, [(1500, 7000, .3, .15)]), .5))), 'ricochet': (4, rico), 'hatch': (2, lambda r: seq((0, S(r, .18, 300, 1900, .9), .5), (.2, clang(r, 230), .5), (.2, clack(r, 700, 2, .08, 140), 1))),
}
LOOPS = {'dustroar': (dustroar, 1), 'duststorm': (duststorm, 1), 'engine': (engine, 1), 'tracks': (tracks, 1), 'turret': (crank, 1), 'fire': (flames, 1), 'river': (river, 1), 'insects': (insects, 1), 'lapping': (lapping, 1), 'dripping': (dripping, 1), 'rolling': (rolling, 1), 'truck': (lambda r: motor(r, 46, (1, .62, .9, .7, .97, .55), 92, 0, .07, ((390, .018), (610, .010)), 1.2, .009), 1), 'petrol': (lambda r: motor(r, 104, (1, .3, .75, .42, .9, .35, .8, .3, .95, .45, .7, .38), 88, .03, .12, ((520, .020), (830, .012)), 1.5, .0065), 1),
    'diesel': (lambda r: motor(r, 88, (1, .2, .6, .34, .95, .22, .7, .3, 1, .26, .55, .4), 72, .22, .12, ((270, .020),), 2.0, .009), 1)}
def everything():
    J = {}
    for k, s in GUNS.items():
        for v in range(4 if s['len'] < 1.3 else 3): J[f'{k}_{v + 1}'] = (lambda k=k, s=s, v=v: shot(Rng(f'{k}{v}'), s), 88 if s['len'] < 1.3 else 96)
        J[f'{k}_far_1'] = (lambda k=k, s=s: shot(Rng(k + 'far'), s, True), 40)
    for v in range(3): J[f'explosion_{v + 1}'] = (lambda v=v: blast(Rng(f'blast{v}')), 96)
    J['explosion_far_1'] = (lambda: blast(Rng('blastfar'), True), 40)
    for v in range(3): J[f'faust_{v + 1}'] = (lambda v=v: tubeshot(Rng(f'faust{v}')), 96)
    J['faust_far_1'] = (lambda: tubeshot(Rng('faustfar'), True), 40)
    for k, (c, f) in ONE.items():
        for v in range(c): J[f'{k}_{v + 1}'] = (lambda f=f, k=k, v=v: small(f)(Rng(f'{k}{v}'))[None], 64)
    for k, (f, _) in LOOPS.items(): J[k + '_1'] = (lambda f=f, k=k: f(Rng(k))[None], 64)
    return J
def make(it):
    k, (f, kb) = it; x = np.asarray(f(), dtype=np.float32); assert np.isfinite(x).all() and np.abs(x).max() <= 1, k; p = os.path.join(WAV, k); ch = x.shape[0]; a = ['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-']; raw = x.T.tobytes(); subprocess.run(a + ['-c:a', 'pcm_s16le', p + '.wav'], input=raw, check=True); subprocess.run(a + ['-c:a', 'libopus', '-b:a', f'{kb}k', '-vbr', 'on', '-frame_duration', '20', p + '.ogg'], input=raw, check=True); return k, open(p + '.ogg', 'rb').read(), x.shape[1]
if __name__ == '__main__':
    os.makedirs(WAV, exist_ok=True); os.makedirs(OUT, exist_ok=True); J = everything(); want = sys.argv[1:]; add = want[:1] == ['add']; want = want[add:]; J = {k: v for k, v in J.items() if not want or any(k.startswith(w) for w in want)}
    with ThreadPoolExecutor(8) as ex: R = list(ex.map(make, J.items()))
    if add:  # python make.py add name ...: only these are made anew, the rest of the pack stays as it is
        old = open(os.path.join(OUT, 'sounds.pack'), 'rb').read(); h = struct.unpack('<I', old[:4])[0]; was = json.loads(old[4:4 + h]); new = {k: (b, ln) for k, b, ln in R}; R = [(k, *new.pop(k)) if k in new else (k, old[4 + h + a:4 + h + a + b], ln) for k, (a, b, ln) in was.items()] + [(k, *v) for k, v in new.items()]
    if not want or add:
        idx, off, blob = {}, 0, b''
        for k, b, ln in R: idx[k] = [off, len(b), ln]; off += len(b); blob += b
        head = json.dumps(idx, separators=(',', ':')).encode(); head += b' ' * (-len(head) % 4); open(os.path.join(OUT, 'sounds.pack'), 'wb').write(struct.pack('<I', len(head)) + head + blob); print(len(R), 'sounds', round((len(head) + off) / 1e6, 2), 'MB')
