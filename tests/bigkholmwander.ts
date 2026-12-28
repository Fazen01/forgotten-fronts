import { expect, test } from 'vitest';
import { stormWorld } from './stormmap';
import { wander } from './wander';
import { BASES, EDGE, FLAGS } from '../src/maps/bigkholm';
/** Upstairs in the new houses: model, place in it (x to its right, z to its front), height. */
const UP: [string, number, number, number, number][] = [['kalancha', 6.9, -2.1, 11.4, 2], ['kalancha', 6.9, -1.2, 7.5, 1.4], ['dom_a', -2.4, 0, 3.4, 3], ['dom_a', 3, 0.6, 3.4, 2.4], ['dom_b', 2.4, 0, 3.4, 3], ['ryady', -8, 1.6, 0.3, 4], ['ryady', 13.5, -1.5, 0.3, 3], ['ryady', 2, -2, 0.3, 4], ['ryady_b', -4, -1, 0.3, 4], ['lnozavod', -12, 0, 0.3, 7], ['lnozavod', 2, 0, 0.3, 7], ['lnozavod', 12, -1, 0.3, 6], ['kotelnaya', -1.5, 0, 0.3, 3], ['sushilka', 0, 0, 0, 5], ['prilavok', 0, 0, 0, 3], ['laryok', 0, 0, 0, 2]];
/** Nobody may get stuck anywhere on the big map of the storm town: in the trading rows, on the tower, among the machines and the stalls. */
export const run = (seed: number) => test('men who wander about in and on everything get away again', async () => {
  const w = await stormWorld(true, true), more = w.placed.flatMap((p) => UP.filter((u) => u[0] === p.n).map(([n, a, b, up, r]) => { const c = Math.cos(p.yaw), s = Math.sin(p.yaw), x = p.x + a * c + b * s, z = p.z - a * s + b * c; return { n: `${n} upstairs`, x, z, up: p.s.at.y + up, s: { radius: r, at: { x, y: p.s.at.y, z } } as never }; }));
  /* the lofts of the two-storey houses are shut on all sides */ const lofts = w.placed.filter((p) => p.n.startsWith('dom_')), shut = (x: number, y: number, z: number) => lofts.some((p) => y > p.s.at.y + 5 && Math.hypot(p.x - x, p.z - z) < 7);
  expect(wander({ ...w, shut, placed: [...w.placed.filter((p) => Math.abs(p.z) > 95 || Math.abs(p.x) > 150), ...more, ...more] }, [...FLAGS, ...Object.values(BASES)], 90, seed, EDGE)).toEqual([]);
}, 400000);
