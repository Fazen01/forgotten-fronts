import { expect, test } from 'vitest';
import { anyWorld } from './anyworld';
import { wander } from './wander';
import { EDGE, FLAGS, decks } from '../src/maps/saline';
import { thornWalls } from '../src/testrange/saline';
/** Nobody may get stuck anywhere at the thorn walls: passages, walls, towers, bridges, heaps. */
test.each([44, 45])('men who wander about in and on everything get away again (%i)', async (seed) => { const w = await anyWorld(thornWalls); expect(wander({ ...w, decks } as never, FLAGS, 90, seed, EDGE)).toEqual([]); }, 240000);
