"""Reads what the game wrote down about slow moments (folder lag/, src/ui/LagLog.ts).
   python tools/lag/read.py            all files of the last day with a file
   python tools/lag/read.py 5          the last five files
   python tools/lag/read.py raate      every file of one map"""
import collections, glob, json, os, sys
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lag'); want = sys.argv[1] if len(sys.argv) > 1 else ''
files = sorted(glob.glob(os.path.join(HERE, '*.jsonl'))); name = os.path.basename
files = files[-int(want):] if want.isdigit() else [f for f in files if want in name(f)] if want else [f for f in files if name(f)[:10] == name(files[-1])[:10]]
clock = lambda s: f'{int(s) // 60}:{int(s) % 60:02d}'; parts = lambda p, n=4: ', '.join(f'{k} {v}' for k, v in list(p.items())[:n]); ms = lambda v: '?' if v is None else v
for f in files:
    L = []
    for l in open(f, encoding='utf8'):
        try: L.append(json.loads(l))
        except ValueError: print('  (one broken line)')
    h = next((l for l in L if l['k'] == 'start'), {}); half = [l for l in L if l['k'] == 'half']; stops = [l for l in L if l['k'] == 'stop']; slow = [l for l in L if l['k'] == 'slow']; secs = sum(l['secs'] for l in half)
    print(f"\n=== {name(f)[:-6]}   {h.get('name')}, {h.get('quality')}, {h.get('each')} per side, {h.get('window')}, {'Firefox' if 'Firefox' in h.get('browser', '') else 'Chrome or Edge'}")
    if half:
        mean = lambda k: round(sum(l[k] * l['secs'] for l in half if l.get(k) is not None) / max(1, sum(l['secs'] for l in half if l.get(k) is not None)), 1)
        print(f"  {clock(secs)} played: {round(sum(l['fps'] * l['secs'] for l in half) / secs, 1)} fps, worst hundredth {min(l['low'] for l in half)}; a picture takes {mean('ms')} ms, processor {mean('work')}, graphics chip {mean('gpu') if any(l.get('gpu') is not None for l in half) else '?'}; {sum(l['hiccups'] for l in half)} hiccups, {len(stops)} stops, {len(slow)} slow stretches")
        for l in half: print(f"    {clock(l['at']):>6}  {l['fps']:5} fps  low {l['low']:5}  chip {ms(l['gpu']):>5}  work {l['work']:5}  {l['tris']} M triangles, {l['calls']} calls, sharpness {l['scale']}, at {l['pos'][0]:.0f}, {l['pos'][2]:.0f}; {parts(l['parts'], 3)}")
    for l in slow: print(f"  SLOW {clock(l['at'])} for {l['secs']} s: {l['fps']} fps. {l['why']}. chip {ms(l['gpu'])}, work {l['work']}: {parts(l['parts'])}")
    for l in sorted(stops, key=lambda l: -l['ms'])[:25]: print(f"  STOP {clock(l['at'])}  {l['ms']} ms ({l['pictures']} pictures): {l['why']}\n         work {l['work']} (drawing {l['draw']}), chip {ms(l['gpu'])}, {parts(l['parts'])}; at {l['pos'][0]:.0f}, {l['pos'][2]:.0f}; before: {'; '.join(l['before'][-7:]) or 'nothing special'}")
    if stops: print('  reasons:', '; '.join(f'{n} x {k}' for k, n in collections.Counter(l['why'].split(':')[0].split(';')[0].split('(')[0].strip() for l in stops).most_common()))
    for l in [l for l in L if l['k'] == 'aim'][:60]: print(f"  AIM  {clock(l['at'])}  {l['ms']} ms: {l['why']}  {l.get('gun', '')} {l.get('pos', '')}")
    for l in L:
        if l['k'] == 'error': print('  ERROR', l['text'][:300])
