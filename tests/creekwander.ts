import { expect, test } from 'vitest';
import { townWorld } from './townworld';
import { wander } from './wander';
import { reach } from './floorscan';
import { creek } from '../src/testrange/shanghai';
import { NavGrid } from '../src/nav/NavGrid';
import { closeHouses } from '../src/nav/closed';
import { BASES, EDGE, FLAGS, RIM, decks } from '../src/maps/shanghai';
/** Nobody may get stuck anywhere: lanes, terraces, warehouse, bank, boats, creek. Rooms whose doors are nailed up do not count, nor the strip behind the last bots' path at the very edge. */
export const run = (seed: number) => test(`men who wander about in and on everything get away again (${seed})`, async () => {
  const w = await townWorld([], creek), nav = new NavGrid(w.hf, 0.75, decks); closeHouses(nav, w.d.structures, RIM); nav.build(w.ph, 40); const seen = reach(nav, [BASES.jp]), shut = (x: number, y: number, z: number) => { const e = nav.nearest({ x, y, z }, 1); return y > -0.5 && y < 3 && z < -8 && (e < 0 || !seen[e]) && w.placed.some((p) => /^lilong/.test(p.n) && Math.abs(p.x - x) < 11 && Math.abs(p.z - z) < 6.5); };
  const left = wander({ ...w, decks, shut, placed: w.placed.filter((p) => !/^(tausta|katot)/.test(p.n) && p.x > EDGE[0] && p.x < EDGE[2] && p.z > EDGE[1] && p.z < EDGE[3]) }, FLAGS, 90, seed, EDGE); expect(left.filter((q) => q.x > RIM[0] && q.x < RIM[2] && q.z > RIM[1] && !shut(q.x, q.up, q.z))).toEqual([]);
}, 240000);
