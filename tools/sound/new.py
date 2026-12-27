"""The New sounds: files made by somebody else, next to the game's own ones (tools/sound/make.py), which stay as they are.
python tools/sound/new.py list    -> every sound the game knows: name, how many versions, length, what it is
python tools/sound/new.py         -> packs sounds_new/<name>_<number>.wav (or mp3, ogg, flac, m4a) into public/assets/sounds/new.pack
python tools/sound/new.py surf mp40 -> only these; all others stay in the pack as they are
Cuts silence off the start, makes each sound as loud as the old one on small speakers too, takes away bass far beyond what the old one has, and makes engines, fire and water run round without a gap. A sound without a new file keeps the old one."""
import sys, os, re, json, struct, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); SRC = os.environ.get('NEWSOUNDS') or os.path.join(ROOT, 'sounds_new'); PACKS = os.path.join(ROOT, 'public', 'assets', 'sounds'); OUT = os.environ.get('NEWPACK') or os.path.join(PACKS, 'new.pack'); SR = 48000
ABOUT = json.load(open(os.path.join(HERE, 'soundlist.json'), encoding='utf8')); KINDS = ('.wav', '.mp3', '.ogg', '.flac', '.m4a', '.opus')
def run(a, x=b''): return subprocess.run(['ffmpeg', '-y', '-v', 'error', *a], input=x, capture_output=True, check=True).stdout
PACK = os.path.join(PACKS, 'new.pack')
def pack(name='sounds.pack'):
    b = open(os.path.join(PACKS, name), 'rb').read(); n = struct.unpack('<I', b[:4])[0]; return {k: (b[4 + n + a:4 + n + a + l], c) for k, (a, l, c) in json.loads(b[4:4 + n]).items()}
def loud(x):
    """Loudest twentieth of a second, dB."""
    h = SR // 20; e = (x ** 2).mean(1); e = e[:max(h, len(e) // h * h)]; e = np.pad(e, (0, -len(e) % h)); return 10 * np.log10(e.reshape(-1, h).mean(1).max() + 1e-12)
def steady(x): return 10 * np.log10((x ** 2).mean() + 1e-12)
EAR = 150  # small speakers play hardly anything below this, Hz
def ear(x):
    F = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F / np.sqrt(1 + (EAR / np.maximum(f, 1e-3)) ** 8)[:, None], len(x), 0)
def heard(x, loop): y = ear(x); return steady(y) if loop else loud(y)
def bass(x):
    """How much stronger the part below EAR is than the rest, dB."""
    e = (np.abs(np.fft.rfft(x, axis=0)) ** 2).sum(1); f = np.fft.rfftfreq(len(x), 1 / SR); return 10 * np.log10((e[f < EAR].sum() + 1e-12) / (e[f >= EAR].sum() + 1e-12))
def less(x, db, loop):
    """Turns the bass down by db, without smearing the start."""
    n = len(x); m = n if loop else n + SR // 5; w = 2j * np.pi * np.fft.rfftfreq(m, 1 / SR); c = 2 * np.pi * EAR; H = ((w + 10 ** (-db / 40) * c) / (w + c)) ** 2; return np.fft.irfft(np.fft.rfft(x, m, 0) * H[:, None], m, 0)[:n]
def model(old, base):
    """What the old versions of a sound are like: how loud on small speakers, and how much bass."""
    loop = ABOUT[base].get('loop'); o = [pcm(run(['-i', '-', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], v[0]), 2) for k, v in old.items() if re.sub(r'_\d+$', '', k) == base]; return (float(np.mean([heard(q, loop) for q in o])), float(np.mean([bass(q) for q in o]))) if o else None
def lift(x, k):
    """Brings up what comes after the first crack, for bangs so short and dry that they sound thin: k = 0 nothing, 0.5 much. The hiss at the very end stays down."""
    h = SR // 200; e = np.sqrt((np.pad(x, ((0, -len(x) % h), (0, 0))) ** 2).mean(1).reshape(-1, h).mean(1)); e = np.maximum(np.maximum(e, np.append(e[1:], 0)), np.append(0, e[:-1])); g = np.maximum(e / e.max(), .02) ** -k; g[e < e.max() * .004] = 1; return x * np.interp(np.arange(len(x)), np.arange(len(g)) * h + h / 2, g)[:, None]
def squash(x): t = np.abs(x).max(); return np.tanh(x / .97 * .9) / np.tanh(t / .97 * .9) * .97 if t > .97 else x  # keeps the loudness, rounds off the tips
def pcm(raw, ch): return np.frombuffer(raw, np.float32).reshape(-1, ch).astype(np.float64)
def one(k, path, like):
    base = re.sub(r'_\d+$', '', k); loop = ABOUT[base].get('loop'); ch = 2 if ABOUT[base].get('stereo') else 1; notes = []
    x = pcm(run(['-i', path, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-']), ch); amp = np.abs(x).max(1) if len(x) else np.zeros(0)
    if not len(x) or amp.max() < .002: return k, None, 0, ['silent file, left out']
    if (amp > .999).sum() > 60: notes.append('distorted: louder than a file can hold')
    if not loop:
        a = max(0, int(np.argmax(amp > amp.max() * .02)) - SR // 500); z = len(amp) - int(np.argmax(amp[::-1] > amp.max() * .0012)); x = x[a:z].copy()
        if a > SR // 5: notes.append(f'{a / SR:.2f} s of silence cut off the start')
        most = ABOUT[base]['seconds'] * 1.6 + .15
        if len(x) > most * SR: notes.append(f'cut from {len(x) / SR:.1f} to {most:.1f} s'); x = x[:int(most * SR)]
        r = min(len(x) // 3, SR // 25); x[-r:] *= np.linspace(1, 0, r)[:, None] ** 1.5; i = min(24, len(x)); x[:i] *= np.linspace(0, 1, i)[:, None]
    else:
        f = min(len(x) // 4, int(SR * .6)); t = np.linspace(0, np.pi / 2, f)[:, None]; head = x[:f] * np.sin(t) + x[-f:] * np.cos(t); x = np.concatenate([head, x[f:-f]])
        if len(x) < SR * 2: notes.append('a loop this short is heard as a rattle: 6 s or more is better')
    want = like.get(base); two = lambda q: q if ch == 2 else np.repeat(q, 2, 1)
    if want:
        more = bass(x) - want[1] - 4
        if more > 1: x = less(x, min(more, 30), loop)
        dry = x
        for up in (0, .15, .3, .45, .6):
            x = lift(dry, up) if up else dry; g = 10 ** ((want[0] - heard(two(x), loop)) / 20)
            for _ in range(5):  # rounding off the tips costs some loudness: give it back, within reason
                miss = want[0] - heard(two(squash(x * g)), loop)
                if miss < .5 or np.abs(x).max() * g > 7: break
                g *= 10 ** (min(miss, 4) / 20)
            if loop or miss < 2.5: break
    else: g = 10 ** ((ABOUT[base]['db'] - (steady(x) if loop else loud(x))) / 20)
    x = squash(x * g)
    kb = ABOUT[base].get('kb', 64); return k, run(['-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-c:a', 'libopus', '-b:a', f'{kb}k', '-vbr', 'on', '-f', 'ogg', '-'], x.astype(np.float32).tobytes()), len(x), notes
def main():
    if sys.argv[1:] == ['list']:
        for k, a in ABOUT.items(): print(f"{k:14s} {a['versions']} x {a['seconds']:.2f} s  {'LOOP ' if a.get('loop') else ''}{'stereo ' if a.get('stereo') else ''}{a['what']}")
        return
    found, odd = {}, []
    for f in sorted(os.listdir(SRC)) if os.path.isdir(SRC) else []:
        k, e = os.path.splitext(f)
        if e.lower() not in KINDS: continue
        if re.sub(r'_\d+$', '', k) in ABOUT and re.search(r'_[1-9]\d*$', k): found[k] = os.path.join(SRC, f)
        else: odd.append(f)
    if odd: print('NOT USED, no such name (see: python tools/sound/new.py list):', ', '.join(odd))
    if not found: print('No sounds in', os.path.normpath(SRC)); return
    for b in sorted({re.sub(r'_\d+$', '', k) for k in found}):  # versions without a hole in the numbers
        ks = sorted((k for k in found if re.sub(r'_\d+$', '', k) == b), key=lambda k: int(k.rsplit('_', 1)[1])); paths = [found.pop(k) for k in ks]
        for i, p in enumerate(paths): found[f'{b}_{i + 1}'] = p
    keep, only = [], set(sys.argv[1:])
    if only - set(ABOUT): print('No such name (see: python tools/sound/new.py list):', ', '.join(sorted(only - set(ABOUT)))); return
    if only:
        found = {k: p for k, p in found.items() if re.sub(r'_\d+$', '', k) in only}
        if os.path.isfile(PACK): keep = [(k, b, n, []) for k, (b, n) in pack('new.pack').items() if re.sub(r'_\d+$', '', k) not in only]
    old = pack()
    names = sorted({re.sub(r'_\d+$', '', k) for k in found})
    with ThreadPoolExecutor(6) as ex: like = dict(zip(names, ex.map(lambda b: model(old, b), names))); R = sorted(keep + list(ex.map(lambda q: one(*q, like), found.items())), key=lambda r: (re.sub(r'_\d+$', '', r[0]), int(r[0].rsplit('_', 1)[1])))
    idx, off, blob = {}, 0, b''
    for k, b, n, notes in R:
        if notes: print(f'  {k}: ' + '; '.join(notes))
        if b: idx[k] = [off, len(b), n]; off += len(b); blob += b
    head = json.dumps(idx, separators=(',', ':')).encode(); head += b' ' * (-len(head) % 4); open(OUT, 'wb').write(struct.pack('<I', len(head)) + head + blob); have = {re.sub(r'_\d+$', '', k) for k in idx}
    print(len(idx), 'files packed for', len(have), 'of', len(ABOUT), 'sounds,', round((len(head) + off) / 1e6, 2), 'MB (at most about 6 is fine)'); left = [k for k in ABOUT if k not in have]
    if left: print('Still the old sound:', ', '.join(left))
if __name__ == '__main__': main()
