import { expect, test } from 'vitest';
import { provenceWorld } from './provencemap';
import { wander } from './wander';
import { BASES, EDGE, FLAGS, decks } from '../src/maps/provence';
import { DEEP, HEAPS, INNER, KEEP, ROOMS, TANK, WAYS_CUT } from '../src/maps/provenceclay';
import { at } from '../src/maps/provenceplan';
import { redGorge } from '../src/testrange/provence';
/** Places in, on and under the rock: every stair and cutting, both decks of the aqueduct, the terraces, the rooms, cistern and keep. */
const holes = () => {
  const o: { n: string; x: number; z: number; up: number; s: never }[] = [], add = (n: string, x: number, y: number, z: number, radius: number) => o.push({ n, x, z, up: y - 0.6, s: { radius, at: { x, y, z } } as never });
  for (const [n, l] of [['cutting', WAYS_CUT], ['stair', HEAPS], ['stair in the rock', INNER], ['tunnel', DEEP]] as const) for (const w of l) for (let i = 0; i + 1 < w.p.length; i++) { const [a, b] = [w.p[i], w.p[i + 1]], k = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[2] - a[2]) / 7)); for (let q = 0; q < k; q++) { const t = (q + 0.5) / k; add(n, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t, w.half + 0.4); } }
  for (const p of [-16, -8, 0, 8, 16]) for (const q of [-3.8, 3.8]) { const [x, z] = at(q, p); add('middle road', x, 7, z, 3); } for (const p of [-22, -11, 0, 11, 22]) for (const q of [-1.8, 1.4]) { const [x, z] = at(q, p); add('top of the aqueduct', x, 15, z, 2); }
  for (const [a, b, c, e, f] of ROOMS) add('room', (a + b) / 2, f, (c + e) / 2, 3.4); add('cistern', (TANK[0] + TANK[1]) / 2, 14, (TANK[2] + TANK[3]) / 2, 5); add('keep', KEEP.x + 1, 19, KEEP.z, 3); add('keep, above', KEEP.x + 1, KEEP.floor, KEEP.z, 3);
  for (const k of [1, -1]) for (const [x, z] of [[4, -44], [3, -54], [4, -64], [6, -74], [3, -88]]) add('terrace', x * k, 7, z * k, 6); return o;
};
/** Nobody may get stuck anywhere in the Red Gorge. */
export const run = (seed: number) => test('men who wander about in and on everything get away again', async () => { const w = await provenceWorld(), s = holes(); expect(wander({ ...w, decks: (x, z) => [...decks(x, z)], buried: redGorge.buried, placed: [...w.placed.filter((p) => !/^(lampada)/.test(p.n)).map((p) => (Math.abs(p.y - w.hf.height(p.x, p.z)) > 1.5 ? { ...p, up: p.y - 0.6 } : p)), ...s, ...s] }, [...FLAGS.filter((f) => !f.y), ...Object.values(BASES)], 90, seed, EDGE)).toEqual([]); }, 400000);
