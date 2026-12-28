import { expect, test } from 'vitest';
import { worksWorld } from './worksmap';
import { wander } from './wander';
import { EDGE, FLAGS, decks } from '../src/maps/stalingrad';
/** Nobody may get stuck anywhere in the steel works: flues, charging floor, crane, wagons, fallen chimney, ravine, burnt houses. */
test.each([26, 27])('men who wander about in and on everything get away again (%i)', async (seed) => { const w = await worksWorld(); expect(wander({ ...w, decks }, FLAGS, 90, seed, EDGE)).toEqual([]); }, 240000);
