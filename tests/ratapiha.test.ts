import { expect, test } from 'vitest';
import { checkMap } from './mapchecks';
import { BASES, CRATERS, EDGE, FLAGS, HUB, SPOKES, WAYS, decks, polar, ratapiha } from '../src/maps/ratapiha';
import { turntable } from '../src/testrange/ratapiha';
import { SOLID } from '../src/physics/Physics';
const c = checkMap({ area: turntable, decks, edge: EDGE, flags: FLAGS, bases: [BASES.de, BASES.su], ways: WAYS, craters: CRATERS, items: () => ratapiha().things.items.filter((i) => !/^rp_rata/.test(i.n)) /* wagons, their steps and whatever else stand on the ballast */, part: /^(rp_rata|rp_keha|rp_poyta|rp_talli|kanava|ylikulku|puskin|pihamuuri|tehdasmuuri|laituri|fence)/, house: /^(haus_|asema|koulu|puutalo|raunio|makasiini|lato|rp_halli)/, plants: /^(pine|birch|spruce|aspen|alder|rowan)/, far: 420, fight: [-165, -125, 165, 120],
  spots: { 'on the footbridge': [0, -53, 6], 'in the ash tunnel': [4, -9, -2.7], 'on the gallery of the works': [94.8, -0.1, 3.3], 'in the pit': [6, 54, -1.1], 'in the armoured train': [0, -24, 1.2] } });
test('down a lane one sees far, across the lanes only through the gaps', () => {
  const w = c.world(), eye = (a: number, r: number) => { const [x, z] = polar(a, r); return { x, y: w.hf.height(x, z) + 1.6, z }; }; let along = 0, n = 0, over = 0, m = 0; const A = [...SPOKES.map((s) => s.a), 0].sort((p, q) => p - q);
  for (let i = 0; i + 1 < A.length; i++) for (const q of [0.4, 0.5, 0.6]) { const a = A[i] + (A[i + 1] - A[i]) * q; n++; if (w.ph.clear(eye(a, 26), eye(a, 66), SOLID)) along++; } for (let i = 0; i + 2 < A.length; i++) for (let r = 32; r < 74; r += 2) { m++; if (w.ph.clear(eye((A[i] + A[i + 1]) / 2, r), eye((A[i + 1] + A[i + 2]) / 2, r), SOLID)) over++; }
  console.log(`along ${along}/${n}, across ${over}/${m}`); expect(along / n).toBeGreaterThan(0.3); expect(over / m).toBeLessThan(0.52); expect(over / m).toBeGreaterThan(0.1); void HUB;
});
