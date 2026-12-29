import { expect, test } from 'vitest';
import { checkMap } from './mapchecks';
import { BASES, BROOK, CRATERS, DITCHES, EDGE, FLAGS, WAYS, decks, mainland, suosaaret } from '../src/maps/suosaaret';
import { bogIslands } from '../src/testrange/suosaaret';
import { Rng } from '../src/core/Rng';
import { SOLID } from '../src/physics/Physics';
const c = checkMap({ area: bogIslands, decks, edge: EDGE, flags: FLAGS, bases: [BASES.fi, BASES.su], ways: WAYS, craters: CRATERS, items: () => suosaaret().things.items.filter((i) => !/^su_(rata|kapula|pitkos)/.test(i.n)) /* what lies on the ways lies on logs, boards and rails */, part: /^(su_(rata|kapula|pitkos|silta|halssi|keha)|fence)/, house: /^(pirtti|aitta|lato|savusauna|sauna|tsasouna|korsu)/, plants: /^(pineA|pineB|pineC|birch|spruce|aspen|alder|rowan)/, far: 380, fight: [-160, -120, 160, 114],
  spots: { 'in the hollow of the tar pit': [0, -45.4, 3], 'in the drain': [0, -33, 2.2], 'over the drain, on the rim': [0, -33.6, 5.9], 'in the trench': [107.5, -72, 6.6], 'in the brook': [-66, 14, -1.1], 'by the sunken tank': [47, -99, 1] } });
test('whoever stoops in the brook or in a ditch is hardly seen from the bog, whoever stands on the log road is', () => {
  const w = c.world(), r = new Rng(3), at = (l: readonly (readonly [number, number])[]) => { const q = Math.floor(r.next() * (l.length - 1)), t = r.next(), [a, b] = l[q], [x, z] = l[q + 1]; return [a + (x - a) * t, b + (z - b) * t] as const; }, share = (pick: () => readonly [number, number], up: number) => { let seen = 0, n = 0; while (n < 500) { const [x, z] = pick(), a = r.range(0, 6.283), d = r.range(18, 60), X = x + Math.cos(a) * d, Z = z + Math.sin(a) * d; if (Math.abs(X) > 160 || mainland(X, Z) > 0.2) continue; const y = w.hf.height(X, Z); if (y > 1 || y < -0.3) continue; n++; if (w.ph.clear({ x: X, y: y + 1.64, z: Z }, { x, y: w.hf.height(x, z) + up, z }, SOLID)) seen++; } return seen / n; };
  const brook = share(() => at(BROOK), 1.05), ditch = share(() => at(r.pick(DITCHES as never as { pts: [number, number][] }[]).pts), 1.05), road = share(() => at([[-76, -32], [-48, -26], [-28, -21]]), 1.6); console.log(`stooping in the brook ${brook.toFixed(2)}, in a ditch ${ditch.toFixed(2)}, standing on the road ${road.toFixed(2)}`); expect(brook).toBeLessThan(0.4); expect(ditch).toBeLessThan(0.6); expect(road).toBeGreaterThan(0.5);
});
