import { expect, test } from 'vitest';
import { telakkaWorld } from './telakkamap';
import { wander } from './wander';
import { BASES, EDGE, FLAGS, decks } from '../src/maps/telakka';
import { DOCKS, Y } from '../src/maps/telakkaplan';
/** Places in and round the docks and the ship: floors, steps in the walls, culverts, gates, every deck of the ship, the submarine, the pontoons, the charging floor of the works. */
const holes = () => {
  const o: { n: string; x: number; z: number; up: number; s: never }[] = [], add = (n: string, x: number, y: number, z: number, radius: number) => o.push({ n, x, z, up: y - 0.6, s: { radius, at: { x, y, z } } as never }), F = Y.floor;
  DOCKS.forEach((d, i) => { if (i < 2) for (let x = -76; x < d.x1; x += 12) for (const g of [-1, 1]) add(`floor of dock ${i + 1}`, x, F, d.z + g * d.a * 0.72, 5); for (const g of [-1, 1]) for (let x = -76; x < d.x1; x += 14) add(`edge of dock ${i + 1}`, x, Y.quay, d.z + g * (d.top + 0.9), 4); add(`head stair ${i + 1}`, (d.x1 + d.end) / 2, (F + Y.quay) / 2, d.z, 5); add(`gate ${i + 1}`, -82, Y.quay, d.z, 6); });
  for (const [n, x, y, z, r] of [['culvert', -46.8, F, -28, 5], ['shaft', -43.3, -2, -26, 6], ['culvert', 4.6, F, 26, 5], ['shaft', 1.3, -2, 30, 6], ['hold 2', 0, -3.4, 0, 6], ['engine room', -25, -3.4, 0, 6], ['hold 3', -40, -3.4, 0, 6], ['deck', -2, 4.4, -5, 5], ['deck', -40, 4.4, 5, 5], ['deckhouse', -24, 4.4, 0, 7], ['boat deck', -24, 6.9, 0, 7], ['bridge', -20, 9.6, 0, 5], ['poop', -58, 6.8, 0, 6], ['forecastle', 16, 6.8, 0, 6], ['submarine', -26, 0.7, -52, 6], ['submarine', -44, 0.7, -52, 6], ['under the submarine', -30, F, -52, 6], ['pontoon', -30, 0.6, 52, 6], ['pontoon', -8, 0.6, 52, 6], ['pontoon', -82, 0.6, 52, 6], ['charging floor', 74, 5.5, -8, 8], ['charging floor', 60, 5.5, -8, 6], ['crane', 78, 13, 0, 6], ['lighthouse', -88, 9, 113, 5], ['terrace of the lighthouse', -88, 15, 113, 4], ['old tower', 97, 14, -106, 6]] as const) add(n, x, y, z, r); return o;
};
/** Nobody may get stuck anywhere on Dockyard Island. */
export const run = (seed: number) => test('men who wander about in and on everything get away again', async () => { const w = await telakkaWorld(), s = holes(); expect(wander({ ...w, decks: (x, z) => [...decks(x, z)], placed: [...w.placed.filter((p) => !/^(tk_[123]|tk_laiva|tk_silta|teras_)/.test(p.n)).map((p) => (Math.abs(p.y - w.hf.height(p.x, p.z)) > 1.5 ? { ...p, up: p.y - 0.6 } : p)), ...s, ...s] }, [...FLAGS.filter((f) => !f.y), ...Object.values(BASES)], 90, seed, EDGE)).toEqual([]); }, 400000);
