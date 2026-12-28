"""How well the plants of the hedge country hide somebody: writes src/ai/leaves_bocage.json, in the same way as tools/leaves.py does for all others. Run it after tools/gen/bocage_trees.py."""
import re, json
src = open('tools/leaves.py').read(); g = {}; exec(src[:src.index("t = {'dr'")], g)
t = g['jungle']('bocage', 8); json.dump(t, open('src/ai/leaves_bocage.json', 'w'), separators=(',', ':')); print({k: (len(v), len(v[0])) for k, v in t.items()})
