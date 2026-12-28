import { expect, test } from 'vitest';
import { anyWorld } from './anyworld';
import { wander } from './wander';
import { EDGE, FLAGS, decks } from '../src/maps/suosaaret';
import { bogIslands } from '../src/testrange/suosaaret';
/** Nobody may get stuck anywhere in the bog: lanes, wagons, pit, tunnel, shed, footbridge, works. */
test.each([44, 45])('men who wander about in and on everything get away again (%i)', async (seed) => { const w = await anyWorld(bogIslands); expect(wander({ ...w, decks } as never, FLAGS, 90, seed, EDGE)).toEqual([]); }, 240000);
