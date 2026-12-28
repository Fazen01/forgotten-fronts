import { expect, test } from 'vitest';
import { polderWorld, shut } from './poldermap';
import { wander } from './wander';
import { EDGE, FLAGS, decks } from '../src/maps/holland';
/** Nobody may get stuck anywhere in the flower fields: ditches, mill, glasshouses, shed, lock, cellar, barge, town. */
test.each([35, 36])('men who wander about in and on everything get away again (%i)', async (seed) => { const w = await polderWorld(); expect(wander({ ...w, decks, shut }, FLAGS, 90, seed, EDGE)).toEqual([]); }, 240000);
