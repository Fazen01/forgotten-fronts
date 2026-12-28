import { expect, test } from 'vitest';
import { roadWorld } from './roadmap';
import { wander } from './wander';
import { EDGE, FLAGS } from '../src/maps/raate';
/** Nobody may get stuck anywhere on the road to Raate: column, felled trees, gorge, falls, towers, ice blocks. */
test.each([25, 26])('men who wander about in and on everything get away again (%i)', async (seed) => { const w = await roadWorld(); expect(wander(w, FLAGS, 90, seed, EDGE)).toEqual([]); }, 240000);
