import { expect, test } from 'vitest';
import { anyWorld } from './anyworld';
import { wander } from './wander';
import { EDGE, FLAGS, decks } from '../src/maps/bocage';
import { hedgeland } from '../src/testrange/bocage';
/** Nobody may get stuck anywhere in the hedge country: lanes, banks, trench, glider, mill, church tower, brook. */
test.each([42, 43])('men who wander about in and on everything get away again (%i)', async (seed) => { const w = await anyWorld(hedgeland); expect(wander({ ...w, decks } as never, FLAGS, 90, seed, EDGE)).toEqual([]); }, 240000);
