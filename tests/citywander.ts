import { expect, test } from 'vitest';
import { cityWorld } from './townworld';
import { wander } from './wander';
import { EDGE, FLAGS } from '../src/maps/viipuri';
/** 150 men wander through and over everything in Viipuri that one can get to; k = which share of the test this is. */
export const cityWander = (k: number, seed: number) => test(`men wander about in the whole city, and then all find the way to a flag (${k})`, async () => { const w = await cityWorld(), where = wander({ ...w, placed: w.placed.filter((p) => !/^talo_/.test(p.n) && p.x > EDGE[0] && p.x < EDGE[2] && p.z > EDGE[1] && p.z < EDGE[3]) }, FLAGS, 150, seed, EDGE); expect(where.filter((q) => q.up < 1.2)).toEqual([]); expect(where.length).toBeLessThan(5); }, 120000);
