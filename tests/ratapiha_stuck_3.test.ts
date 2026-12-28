import { expect, test } from 'vitest';
import { anyWorld } from './anyworld';
import { wander } from './wander';
import { EDGE, FLAGS, decks } from '../src/maps/ratapiha';
import { turntable } from '../src/testrange/ratapiha';
/** Nobody may get stuck anywhere in the railway depot: lanes, wagons, pit, tunnel, shed, footbridge, works. */
test.each([46, 47])('men who wander about in and on everything get away again (%i)', async (seed) => { const w = await anyWorld(turntable); expect(wander({ ...w, decks } as never, FLAGS, 90, seed, EDGE)).toEqual([]); }, 240000);
