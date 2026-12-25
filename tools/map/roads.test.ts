import { expect, test } from 'vitest';
import { cityWorld } from '../../tests/townworld';
import { NavGrid } from '../../src/nav/NavGrid';
import { closeHouses } from '../../src/nav/closed';
import * as V from '../../src/maps/viipuri';
/** How far it is on foot between the camps and the flags of Viipuri: npx vitest run --root . --dir tools/map tools/map/roads.test.ts */
test('distances', { timeout: 60000 }, async () => {
  const { ph, hf, d } = await cityWorld(), nav = new NavGrid(hf, 0.75), o: string[] = []; closeHouses(nav, d.structures); nav.build(ph, 40); const P = [...Object.entries({ ...V.BASES, 'fi west': { x: -44, z: -137 }, 'fi far west': { x: -56, z: -132 } }).map(([n, b]) => ({ n, x: b.x, z: b.z })), ...V.FLAGS.map((f) => ({ n: f.id, x: f.x, z: f.z }))], at = (p: { x: number; z: number }) => nav.point(nav.nearest({ x: p.x, y: hf.height(p.x, p.z), z: p.z }, 6));
  for (const a of P) o.push(a.n.padEnd(12) + P.slice(4).map((b) => { if (a === b) return '-'; const p = nav.find(at(a), at(b)) ?? []; let l = 0, w = 0; p.forEach((q, i) => { if (!i) return; const k = Math.hypot(q.x - p[i - 1].x, q.z - p[i - 1].z); l += k; for (let s = 0; s < k; s++) if (hf.height(p[i - 1].x + ((q.x - p[i - 1].x) * s) / k, p[i - 1].z + ((q.z - p[i - 1].z) * s) / k) < 0 && q.y < 0) w++; }); return `${b.n} ${l.toFixed(0)}${w ? ` (${w} in water)` : ''}`; }).join(', '));
  expect('\n' + o.join('\n')).toBe('');
});
