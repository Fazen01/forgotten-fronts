import { expect, test } from 'vitest';
import { stormWorld } from './stormmap';
import { wander } from './wander';
import { EDGE, FLAGS } from '../src/maps/kholm';
/** Nobody may get stuck anywhere in the storm town: ruins, barge, plane, gliders, bridge, ice, snow walls. */
test.each([21, 22])('men who wander about in and on everything get away again (%i)', async (seed) => { const w = await stormWorld(); expect(wander(w, FLAGS, 90, seed, EDGE)).toEqual([]); }, 240000);
