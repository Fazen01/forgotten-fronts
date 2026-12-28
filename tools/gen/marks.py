"""Where flowers and vines belong on the models of a pack: writes a small table for the maps, which plant them before the models are loaded. python3 tools/gen/marks.py rodos src/maps/rodosmarks.json rodos rodoslinna"""
import json, struct, sys
out = {}
for p in sys.argv[2:]:
    b = open(f'public/assets/models/{p}_s.ffm', 'rb').read(); n = struct.unpack('<I', b[4:8])[0]
    for s in json.loads(b[8:8 + n])['structures']:
        m = {k: [[round(v, 2) for v in q[:3]] for q in l] for k, l in (s.get('marks') or {}).items() if k in ('vine', 'ger')}
        if m: out[s['name']] = m
json.dump(out, open(sys.argv[1], 'w'), separators=(',', ':')); print({k: {q: len(l) for q, l in v.items()} for k, v in out.items()})
