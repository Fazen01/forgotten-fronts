"""Many battles without pictures, to compare the kinds of soldiers: python3 tools/map/bots.py <folder for results> [-m kholm,viipuri] [-s 1,2,3] [-k cc,rr,cr] [-c 1,2] [-n 18] [-t 8] [-j 4] [--swap] [--story] [--track] [--show]
-m maps, -s seeds, -n men per side, -t minutes, -j battles at the same time (1 or 2 when the speed is to be measured).
-c cores: 2 = ways and sight on a second one, as with the setting in the game. -w = minutes at the beginning that are not measured.
-k kinds: cc = Classic on both sides, rr = Realistic on both, cr and rc = one against the other. --show only prints what is there already."""
import argparse, json, shutil, glob, os, subprocess, sys, math
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); JS = 'node_modules/.bots/bots.js'
ALL = 'honkajarvi,ruiskoski,viipuri,guadalcanal,kholm,huertgen,greatwall,wadi'; KIND = {'c': 'classic', 'r': 'real'}
a = argparse.ArgumentParser(); a.add_argument('dir'); a.add_argument('-m', default=ALL); a.add_argument('-s', default='1'); a.add_argument('-k', default='cc,rr'); a.add_argument('-c', default='1'); a.add_argument('-w', default='5'); a.add_argument('-n', default='18'); a.add_argument('-t', default='8'); a.add_argument('-j', type=int, default=4)
for f in ('film', 'swap', 'story', 'track', 'show', 'nobuild', 'each'): a.add_argument('--' + f, action='store_true')
o = a.parse_args(); os.makedirs(o.dir, exist_ok=True)
def run(j):
    m, s, k, n, w, c = j; out = os.path.abspath(f'{o.dir}/{m}_{k}_{n}_{s}{"_x" if w else ""}{"_2c" if c == "2" else ""}.json'); e = dict(os.environ, MAP=m, SEED=s, MIN=o.t, SIZE=n, WITS=f'{KIND[k[0]]},{KIND[k[1]]}', OUT=out, CORES=c, WARM=o.w)
    if w: e['SWAP'] = '1'
    if o.story: e['STORY'] = '1'
    if o.track: e['TRACK'] = '1'
    if o.film: e['FILM'] = '1'
    r = subprocess.run(['node', JS], cwd=ROOT, env=e, capture_output=True, text=True)
    if r.returncode: print('FAILED', m, s, k, r.stderr[-1500:], file=sys.stderr)
if not o.show:
    if not o.nobuild: subprocess.run(['npx', 'vite', 'build', '-c', 'tools/map/bots.config.ts', '--ssr', 'tools/map/bots.ts', '--outDir', 'node_modules/.bots', '--logLevel', 'warn'], cwd=ROOT, check=True)
    MINE = f'node_modules/.bots/run{os.getpid()}.js'; shutil.copy(f'{ROOT}/{JS}', f'{ROOT}/{MINE}'); JS = MINE  # so that one can build again while these battles go on
    jobs = [(m, s, k, n, w, c) for s in o.s.split(',') for m in o.m.split(',') for n in o.n.split(',') for k in o.k.split(',') for w in ([False, True] if o.swap else [False]) for c in o.c.split(',')]
    with ThreadPoolExecutor(o.j) as p: list(p.map(run, jobs))
    if os.path.exists(f'{ROOT}/{MINE}'): os.remove(f'{ROOT}/{MINE}')
ds = [json.load(open(f)) for f in sorted(glob.glob(o.dir + '/*.json'))]
maps, seeds, sizes = o.m.split(','), o.s.split(','), [int(n) for n in o.n.split(',')]; ds = [d for d in ds if d['map'] in maps and str(d['seed']) in seeds and d['size'] in sizes and ('2' if d.get('second') else '1') in o.c.split(',')]
R = lambda a, b, k=1: k * a / b if b else float('nan')
ROWS = [('in open ground %', lambda s, d: R(s['open'], s['secs'], 100)), ('  and nothing in front of him %', lambda s, d: R(s['bare'], s['secs'], 100)), ('an enemy could shoot at him %', lambda s, d: R(s['seen'], s['secs'], 100)), ('stands about in the open %', lambda s, d: R(s['stillSecs'], s['secs'], 100)), ('  longest, seconds', lambda s, d: s['longest']), ('in houses %', lambda s, d: R(s['roof'], s['secs'], 100)),
    ('moving %', lambda s, d: R(s['moving'], s['secs'], 100)), ('sprinting %', lambda s, d: R(s['sprint'], s['secs'], 100)), ('crouching %', lambda s, d: R(s['crouch'], s['secs'], 100)), ('lying %', lambda s, d: R(s['prone'], s['secs'], 100)), ('nearest comrade, metres', lambda s, d: R(s['mate'], s['mateN'])), ('closer than 2 m %', lambda s, d: R(s['bunch'], s['secs'], 100)),
    ('deaths per minute', lambda s, d: s['deaths'] / d['mins']), ('  fell running %', lambda s, d: R(s['dRun'], s['deaths'], 100)), ('  fell in the open %', lambda s, d: R(s['dOpen'], s['deaths'], 100)), ('  fell upright %', lambda s, d: R(s['dStand'], s['deaths'], 100)), ('  from behind %', lambda s, d: R(s['dBehind'], s['deaths'], 100)), ('  never knew who %', lambda s, d: R(s['dUnseen'], s['deaths'], 100)), ('  shot from, metres', lambda s, d: R(s['dDist'], s['deaths'])),
    ('ways used (squares)', lambda s, d: s['ways']), ('sides a flag is reached from', lambda s, d: R(s['rings'], s['ringN'])), ('attacks from two sides %', lambda s, d: R(s['sides2'], s['attack'], 100)), ('flags taken per 10 min', lambda s, d: s['flags'] / d['mins'] * 10), ('seconds to the fighting', lambda s, d: R(s['first'], s['firstN'])),
    ('shots per minute', lambda s, d: s['shots'] / d['mins']), ('  at nobody %', lambda s, d: R(s['aimless'], s['shots'], 100)), ('  standing %', lambda s, d: R(s['sStand'], s['shots'], 100)), ('  from no cover, not lying %', lambda s, d: R(s['sBare'], s['shots'], 100)), ('  on the move %', lambda s, d: R(s['sMove'], s['shots'], 100)), ('reloads in sight %', lambda s, d: R(s['lBare'], s['loads'], 100)), ('grenades per minute', lambda s, d: s['lob'] / d['mins']), ('shouts per minute', lambda s, d: s['say'] / d['mins']), ('tanks near a flag without infantry %', lambda s, d: R(s.get('tAlone', 0), s.get('tNear', 0), 100)), ('tanks lost per 10 min', lambda s, d: 10 * s.get('tLost', 0) / d['mins']), ('stuck %', lambda s, d: R(s['lost'], s['secs'], 100))]
def table(ds, title):
    g = {}
    for d in ds:
        for t in (0, 1): k = 'classic' if d['wits'][t] == 'classic' else 'real'; k = k if d['wits'][0] == d['wits'][1] else k + ' (mixed battle)'; k += ' 2 cores' if d.get('second') else ''; g.setdefault(k, []).append((d['side'][t], d))
    if not g: return
    ks = list(g); print(f'\n== {title}'); print(f"{'':34}" + ''.join(f'{k:>16}' for k in ks))
    for n, f in ROWS: v = [[x for x in (f(s, d) for s, d in g[k]) if not math.isnan(x)] for k in ks]; print(f'{n:34}' + ''.join(f'{(max(x) if "longest" in n else sum(x) / len(x)) if x else float("nan"):16.1f}' for x in v))
    for k in ks:
        l = {id(d): d for _, d in g[k]}.values(); q = lambda f: sum(f(d) for d in l) / len(l); n = len(l); print(f"{k:>8}: {n} battles, ms per step {q(lambda d: d['ms']['mean']):.3f} (bots {q(lambda d: d['ms']['bots']):.3f}, paths {q(lambda d: d['ms']['nav']):.3f}, cover {q(lambda d: d['ms']['cover']):.3f}, sight {q(lambda d: d['ms']['sense']):.3f}{', answers ' + format(q(lambda d: d['ms']['wire']), '.3f') if '2 cores' in k else ''}), 1 in 100 over {q(lambda d: d['ms']['p99']):.2f}, 1 in 1000 over {q(lambda d: d['ms']['p999']):.2f}, longest {max(d['ms']['max'] for d in l):.1f}; paths/min {q(lambda d: d['paths']['asked'] / d['mins']):.0f}, squares looked at per path {q(lambda d: d['paths']['nodes'] / max(1, d['paths']['asked'])):.0f}, waited {q(lambda d: d['paths']['waited']) * 1000:.0f} ms; helped out {q(lambda d: d['freed']):.1f}")
        W = [0, 0, 0]
        for d in l: t0, t1 = d['tickets']; s = 0 if t0 - t1 > 8 else 1 if t1 - t0 > 8 else 2; W[s] += 1
        print(f"{'':10}first side ahead {W[0]}, second {W[1]}, even {W[2]}; kills {sum(d['side'][0]['kills'] for d in l)} : {sum(d['side'][1]['kills'] for d in l)}")
    mix = [d for d in ds if d['wits'][0] != d['wits'][1]]
    if mix: r = [0 if d['wits'][0] == 'real' else 1 for d in mix]; print(f"  one kind against the other: Realistic kills {sum(d['side'][t]['kills'] for d, t in zip(mix, r))}, Classic kills {sum(d['side'][1 - t]['kills'] for d, t in zip(mix, r))}; Realistic ahead in {sum(1 for d, t in zip(mix, r) if d['tickets'][t] - d['tickets'][1 - t] > 8)}, behind in {sum(1 for d, t in zip(mix, r) if d['tickets'][1 - t] - d['tickets'][t] > 8)} of {len(mix)}")
    bad = {}
    for d in ds:
        for p, n in d['places']: bad[(d['map'], '/'.join(sorted(set(d['wits']))), p)] = bad.get((d['map'], '/'.join(sorted(set(d['wits']))), p), 0) + n
    if bad: print('  stuck longest:', '; '.join(f'{m} {w} {p}: {n} s' for (m, w, p), n in sorted(bad.items(), key=lambda q: -q[1])[:8]))
if o.each:
    for m in maps: table([d for d in ds if d['map'] == m], m)
table(ds, 'all: ' + o.m)
