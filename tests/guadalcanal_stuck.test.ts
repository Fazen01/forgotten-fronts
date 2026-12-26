import { expect, test } from 'vitest';
import { islandWorld } from './islandmap';
import { wander } from './wander';
import { EDGE, FLAGS } from '../src/maps/guadalcanal';
/** Nobody may get stuck anywhere on the jungle map: huts, ship, trenches, tents, wrecks, roots. */
test.each([21, 22, 23, 24])('men who wander about in and on everything get away again (%i)', async (seed) => { const w = await islandWorld(); expect(wander(w, FLAGS, 90, seed, EDGE)).toEqual([]); }, 240000);
