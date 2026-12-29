import { expect, test } from 'vitest';
import { pengerWorld } from './pengermap';
import { wander } from './wander';
import { BASES, EDGE, FLAGS, TOP, decks } from '../src/maps/penger';
/** Places in, on and beside the bank: tunnels, cellar, stairs, the breach, the wagons, the paths up its sides. */
const holes = () => {
  const o: { n: string; x: number; z: number; up: number; s: never }[] = [], add = (n: string, x: number, y: number, z: number, radius: number) => o.push({ n, x, z, up: y - 0.6, s: { radius, at: { x, y, z } } as never });
  for (const [n, x, y, z, r] of [['passage', 0, 0, -14, 6], ['passage', 0, 0, -2, 6], ['mouth of the passage', 0, 0, 9, 5], ['mouth of the passage', 0, 0, -24, 5], ['cellar', -6, 0, -12, 5], ['stair', -15, 3.5, -12.4, 5], ['stair', 10, 3.5, -4.1, 6], ['yard', -14, TOP, -12, 8], ['yard', 8, TOP, -8, 8], ['yard', 17, TOP, -14, 7], ['station house', -7.6, TOP, -14.4, 7], ['station house, upstairs', -7.6, TOP + 3.1, -14.4, 6], ['arch', -44, 0, 0, 8], ['creep', -84, 0, 0, 8], ['creep', 84, 0, 0, 8], ['breach', 44, 0, -3, 9], ['breach', 36, 3, 0, 7], ['breach', 54, 3, 0, 7], ['engine', 32, 5, 0, 7], ['steps', 10.1, 3.5, 10, 5], ['path up', -60, 4, -8, 7], ['path up', 66, 4, -8, 7], ['path up', -66, 4, 8, 7], ['path up', 71, 4, 8, 7], ['wagon', -12, TOP, 0, 6], ['wagon', -57, TOP, 0, 7], ['wagon', -97, TOP, 0, 7], ['wagon', 69, TOP, 0, 7], ['wagon', 101, TOP, 0, 7], ['chapel', 4, 7, -106, 8]] as const) add(n, x, y, z, r); return o;
};
/** Nobody may get stuck anywhere at the Railway Bank. */
export const run = (seed: number) => test('men who wander about in and on everything get away again', async () => { const w = await pengerWorld(), s = holes(); expect(wander({ ...w, decks: (x, z) => [...decks(x, z)], placed: [...w.placed.filter((p) => !/^(rata|pe_)/.test(p.n)).map((p) => (Math.abs(p.y - w.hf.height(p.x, p.z)) > 1.5 ? { ...p, up: p.y - 0.6 } : p)), ...s, ...s] }, [...FLAGS.filter((f) => !f.y), ...Object.values(BASES)], 90, seed, EDGE)).toEqual([]); }, 400000);
