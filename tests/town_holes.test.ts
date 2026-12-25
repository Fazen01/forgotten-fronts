import { expect, it } from 'vitest';
import { viipuri } from '../src/maps/viipuri';
import { Physics } from '../src/physics/Physics';
/** Paving hangs over the ground at its edges. Wherever it stands higher than the ground beside it there must be a face below it, or one looks in under the streets. */
it('nobody can look in under the paving of the city', async () => {
  const { town } = viipuri(), { hf } = town, ph = await Physics.create(); ph.addTerrain(hf); ph.addGround([0, 0], town.paving.pos, town.paving.index.subarray(0, town.paving.solid), 5, 'stone'); ph.refresh();
  const m = town.plan.size * 4, o = town.plan.size / 2, F = hf.fine!, holes: string[] = []; let edges = 0;
  for (let j = 4; j < m - 4; j++) for (let i = 4; i < m - 4; i++) {
    if (!F[j * m + i]) continue; const x = (i + 0.5) / 4 - o, z = (j + 0.5) / 4 - o;
    for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      if (F[(j + b) * m + i + a]) continue; const X = x + a * 0.75, Z = z + b * 0.75; if (hf.paved(X, Z)) continue; const g = hf.height(X, Z), t = hf.height(x, z); if (t - g < 0.16) continue; edges++;
      // from the ground outside, level, in under the edge; and then down: there must be ground or stone within reach, not a drop
      for (const k of [0.25, 0.5, 0.75]) { const y = g + (t - 0.05 - g) * k; if (!ph.cast({ x: X, y, z: Z }, { x: -a, y: 0, z: -b }, 1.5)) { holes.push(`${x.toFixed(1)},${z.toFixed(1)} ${(t - g).toFixed(2)} m`); break; } }
    }
  }
  expect(edges).toBeGreaterThan(500); expect(holes).toEqual([]);
}, 60000);
