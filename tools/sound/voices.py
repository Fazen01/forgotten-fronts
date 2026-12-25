"""Voices of the soldiers, spoken by ElevenLabs.
python tools/sound/voices.py page   -> voices/Voice lines.html, the texts to paste, one per voice
python tools/sound/voices.py        -> cuts voices/fi1.mp3 .. fi3.mp3 and su1.mp3 .. su3.mp3 into single shouts: public/assets/sounds/voices.pack
Every recording holds all the lines after each other. The longest silences are where one line ends and the next begins."""
import sys, os, re, json, struct, subprocess, html, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); SRC = os.environ.get('VOICES') or os.path.join(ROOT, 'voices'); OUT = os.environ.get('VOICEPACK') or os.path.join(ROOT, 'public', 'assets', 'sounds', 'voices.pack'); LINES = json.load(open(os.path.join(HERE, 'voicelines.json'), encoding='utf8')); SR = 48000
KINDS = ('.mp3', '.wav', '.m4a', '.ogg', '.opus', '.flac', '.webm')
def text(side, v): return '\n\n'.join(f'[shouting] {l[side][v]}' for l in LINES)
def page():
    e = html.escape; cards = ''
    for side, name in (('fi', 'Finnish'), ('su', 'Russian')):
        cards += f'<h2>{name}</h2>'
        for v in range(3): cards += f'<section><header><h3>{name} voice {v + 1}</h3><span>Save the file as <b>{side}{v + 1}.mp3</b></span><button type="button">Copy the text</button></header><textarea readonly rows="{len(LINES) * 2 - 1}" lang="{"ru" if side == "su" else "fi"}">{e(text(side, v))}</textarea></section>'
    mean = ''.join(f'<li>{e(l["about"][0].upper() + l["about"][1:])}</li>' for l in LINES)
    open(os.path.join(SRC, 'Voice lines.html'), 'w', encoding='utf8').write(PAGE.replace('@CARDS', cards).replace('@MEAN', mean)); print('page written,', sum(len(text(s, v)) for s in ('fi', 'su') for v in range(3)), 'characters in all six texts')
PAGE = '''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Voice lines for Forgotten Fronts</title><style>
body{font:17px/1.55 system-ui,sans-serif;max-width:46rem;margin:0 auto;padding:2rem 1.25rem 5rem;color:#1d2733;background:#f3f5f7}h1{font-size:1.9rem;line-height:1.2;margin:0 0 .5rem}h2{margin:2.5rem 0 .75rem}h3{margin:0;font-size:1.05rem}ol,ul{padding-left:1.3rem}li{margin:.35rem 0}
section{background:#fff;border:1px solid #d5dbe2;border-radius:10px;margin:0 0 1rem;padding:1rem}header{display:flex;flex-wrap:wrap;gap:.4rem 1rem;align-items:center;margin-bottom:.75rem}header span{flex:1;min-width:12rem;color:#4b5866}button{font:inherit;font-weight:600;padding:.5rem 1rem;border:0;border-radius:8px;background:#24527a;color:#fff;cursor:pointer}button:hover{background:#1b4061}button:focus-visible,textarea:focus-visible{outline:3px solid #e0a85a;outline-offset:2px}
textarea{width:100%;box-sizing:border-box;height:11rem;font:15px/1.5 system-ui,sans-serif;border:1px solid #d5dbe2;border-radius:8px;padding:.75rem;background:#fafbfc;color:inherit;resize:vertical}details{margin-top:2rem}summary{cursor:pointer;font-weight:600}
@media(prefers-color-scheme:dark){body{background:#141a21;color:#e3e8ee}section{background:#1d252e;border-color:#33404d}header span{color:#a9b5c2}textarea{background:#161d25;border-color:#33404d}}
</style></head><body><h1>Voice lines for Forgotten Fronts</h1><p>Six texts, one for each voice. Paste one text, make one sound file. It is cut into single shouts afterwards.</p>
<ol><li>Start with <b>Finnish voice 1</b> only and listen. If it sounds bad, try another voice before you do the rest.</li><li>Copy the text, paste it into Text to Speech and pick a voice. Use a different voice for every text.</li><li>Pick the newest model you are allowed to use: Eleven v4, or else Eleven v3. Older ones may read the word [shouting] aloud.</li><li>Settings: <b>Stability about 30%</b>, <b>Similarity about 75%</b>, no voice effects. Too calm? Lower Stability to 15 or 20%. Strange, or lines missing? Raise it to about 45%.</li><li>Generate, listen, download, rename the file as it says and put it in the folder <b>voices</b>, next to this page.</li></ol>
@CARDS<details><summary>What the lines mean, from top to bottom</summary><ol>@MEAN</ol></details>
<script>document.querySelectorAll('button').forEach(b=>b.onclick=async()=>{const t=b.closest('section').querySelector('textarea');t.focus();t.select();let ok=false;try{await navigator.clipboard.writeText(t.value);ok=true}catch{try{ok=document.execCommand('copy')}catch{}}b.textContent=ok?'Copied':'Press Ctrl + C';setTimeout(()=>b.textContent='Copy the text',2500)})</script></body></html>'''
def read(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-af', 'highpass=f=110', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
HOP = SR // 100
def level(x): n = len(x) // HOP; return 20 * np.log10(np.sqrt((x[:n * HOP].reshape(n, HOP) ** 2).mean(1)) + 1e-6)
def spans(x):
    """Where somebody speaks, in hundredths of a second."""
    db = level(x); top = np.percentile(db, 95); on = db > max(top - 34, np.percentile(db, 5) + 6 if np.percentile(db, 5) > top - 40 else -99); out = []; i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            if j - i >= 4: out.append([i, j])
            i = j
        else: i += 1
    loud = [db[a:b].max() for a, b in out]; return [s for s, l in zip(out, loud) if l > np.median(loud) - 18]  # a breath is no shout
def cut(x, want):
    """One piece for every line. The longest silences are the ends of lines. Also says how sure that is: how much longer the shortest of them is than the longest pause inside a line."""
    s = spans(x)
    if len(s) < want: return None, 0, len(s)
    gaps = sorted(((s[i + 1][0] - s[i][1], i) for i in range(len(s) - 1)), reverse=True); ends = sorted(i for _, i in gaps[:want - 1]); last = gaps[want - 2][0]; inner = gaps[want - 1][0] if len(gaps) >= want else 0; out = []; a = 0
    for e in ends + [len(s) - 1]: out.append((s[a][0], s[e][1])); a = e + 1
    return out, last / max(1, inner), len(s)
def shape(y):
    """All shouts equally loud, dense like a shout across a field, without clicks at the ends."""
    e = np.sqrt((y ** 2).mean() + 1e-12); y = y / e * 0.2; y = np.tanh(y * 1.5) / 1.5; y = y / (np.abs(y).max() + 1e-9) * 0.92; a, r = int(.004 * SR), int(.06 * SR); y[:a] *= np.linspace(0, 1, a); y[-r:] *= np.linspace(1, 0, r); return y.astype(np.float32)
def fetch():
    """Recordings lying in the game folder or called 'Finnish voice 2' go to the folder voices as fi2. Nothing is ever overwritten."""
    for d in (ROOT, SRC):
        for f in sorted(os.listdir(d)):
            b, k = os.path.splitext(f); m = re.fullmatch(r'(fi|su|ru|finnish|russian|soviet)[a-z]*[ _-]*(?:voice)?[ _-]*([123])', b.strip().lower())
            if not m or k.lower() not in KINDS: continue
            to = os.path.join(SRC, ('fi' if m[1].startswith('fi') else 'su') + m[2] + k.lower()); at = os.path.join(d, f)
            if os.path.normcase(os.path.abspath(at)) == os.path.normcase(os.path.abspath(to)): continue
            if os.path.exists(to): print(f'{f}: there is already a {os.path.basename(to)}, left where it is'); continue
            os.rename(at, to); print(f'{f} -> voices/{os.path.basename(to)}')
def main():
    if not os.environ.get('VOICES'): fetch()
    got, bad = {}, 0; os.makedirs(os.path.join(SRC, 'check'), exist_ok=True)
    for side in ('fi', 'su'):
        nr = 0
        for v in range(3):
            f = next((os.path.join(SRC, side + str(v + 1) + k) for k in KINDS if os.path.exists(os.path.join(SRC, side + str(v + 1) + k))), None)
            if not f: continue
            x = read(f); c, sure, n = cut(x, len(LINES)); name = os.path.basename(f)
            if not c: print(f'{name}: only {n} shouts found, {len(LINES)} expected'); bad += 1; continue
            nr += 1; print(f'{name}: {len(c)} shouts, {len(x) / SR:.0f} s, surety {sure:.1f}' + ('   LISTEN TO THIS ONE: pauses between and inside lines are alike' if sure < 1.25 else ''))
            for l, (a, b) in zip(LINES, c):
                y = shape(x[max(0, a * HOP - int(.03 * SR)):min(len(x), b * HOP + int(.12 * SR))]); p = os.path.join(SRC, 'check', f'{side}{v + 1}_{l["id"]}.ogg'); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libopus', '-b:a', '56k', '-vbr', 'on', '-frame_duration', '20', p], input=y.tobytes(), check=True); got[f'{side}_{l["id"]}_{nr}'] = (open(p, 'rb').read(), len(y)); print(f'   {l["id"]:7}{(b - a) / 100:5.2f} s')
    if not got: print('No recordings in the folder voices yet.'); return
    idx, off, blob = {}, 0, b''
    for k, (b, ln) in got.items(): idx[k] = [off, len(b), ln]; off += len(b); blob += b
    head = json.dumps(idx, separators=(',', ':')).encode(); head += b' ' * (-len(head) % 4); open(OUT, 'wb').write(struct.pack('<I', len(head)) + head + blob); print(len(got), 'shouts', round((len(head) + off) / 1e3), 'KB', '' if not bad else f'({bad} recordings left out)')
if __name__ == '__main__': page() if sys.argv[1:] == ['page'] else main()
