import { expect, test } from 'vitest';
import { clay } from './wadiwander';
import { wadiWorld } from './wadiworld';
import { wander } from './wander';
import { BASES, BREACHES, DYERS, EDGE, FLAGS, GATES, INN, PAN, SABATS, TOWN, atGiant, decks } from '../src/maps/bigwadi';
import { buried } from '../src/maps/wadi';
/** Places in the white town and in the fallen plane. */
const holes = (h: (x: number, z: number) => number) => { const o: { n: string; x: number; z: number; up?: number; s: never }[] = [], add = (n: string, x: number, z: number, up: number, radius: number) => o.push({ n, x, z, up: up - 0.6, s: { radius, at: { x, y: h(x, z) + up, z } } as never }); for (const u of [-10, -6, -2, 2, 6, 9]) { const [x, z] = atGiant(u, 0); o.push({ n: 'hold', x, z, up: PAN.y - 0.3, s: { radius: 1.2, at: { x, y: PAN.y + 0.3, z } } as never }); }
  for (const f of [INN.up, INN.roof]) for (const [x, z] of [[-9, 0], [9, 0], [0, -8], [0, 8]]) add('inn floor', INN.x + x, INN.z + z, INN.floor + f, 2); add('inn court', INN.x, INN.z, 0, 4); for (const [x, z] of [...GATES, ...BREACHES]) add('gate', x, z, 0, 5); for (const [x, z] of SABATS) add('lane', x, z, 0, 3); add('dyers', (DYERS.x0 + DYERS.x1) / 2, 171, 0, 8); for (const [n, x, z, , , q] of TOWN) add(n, x, z, 0, q + 1); return o; };
/** Nobody may get stuck anywhere on the big map: in the lanes and houses of the town, on the roofs of the inn, in the plane, under the aqueduct. */
export const run = (seed: number) => test('men who wander about in and on everything get away again', async () => { const w = await wadiWorld(true), trees = w.wild.filter((t) => /^(date|olive|cactus)/.test(t.kind)).filter((_, i) => i % 30 === 0).map((t) => ({ n: t.kind, x: t.x, z: t.z, s: { radius: 3, at: { x: t.x, y: t.y, z: t.z } } as never })), s = holes((x, z) => w.hf.height(x, z)); expect(wander({ ...w, decks: (x, z) => [...decks(x, z)], buried, placed: [...w.placed.map((p) => (Math.abs(p.y - w.hf.height(p.x, p.z)) > 1.5 ? { ...p, up: p.y - 0.6 } : p)), ...trees, ...clay(), ...s, ...s] }, [...FLAGS, ...Object.values(BASES)], 90, seed, EDGE)).toEqual([]); }, 400000);
