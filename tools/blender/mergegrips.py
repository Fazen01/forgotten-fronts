"""Collect the solved hand holds into public/assets/guns/grips.json."""
import os, json, glob
P = os.path.join(os.environ.get('TEMP', '/tmp'), 'fh', 'guns'); O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'assets', 'guns', 'grips.json')
d = json.load(open(O)); d.update({os.path.basename(f)[6:-5]: json.load(open(f)) for f in sorted(glob.glob(os.path.join(P, 'grips_*.json')))}); json.dump(d, open(O, 'w'), separators=(',', ':')); print({k: list(v) for k, v in d.items()})
