import { expect, test } from 'vitest';
import { gorgeWorld } from './gorgemap';
import { wander } from './wander';
import { EDGE, FLAGS } from '../src/maps/huertgen';
/** Nobody may get stuck anywhere in the gorge: ruins, mills, bunker, tunnel, dugouts, rocks, fallen trees, hedges, stream. */
test.each([21, 22])('men who wander about in and on everything get away again (%i)', async (seed) => { const w = await gorgeWorld(), more = w.wild.filter((t) => /^(hedge|log|stump|shard|mast)/.test(t.kind)).filter((_, i) => i % 4 === 0).map((t) => ({ n: t.kind, x: t.x, z: t.z, s: { radius: 3, at: { x: t.x, y: t.y, z: t.z } } as never })); expect(wander({ ...w, placed: [...w.placed, ...more] }, FLAGS, 90, seed, EDGE)).toEqual([]); }, 300000);
