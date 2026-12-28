import { expect, test } from 'vitest';
import { anyWorld } from './anyworld';
import { wander } from './wander';
import { EDGE, FLAGS, decks } from '../src/maps/uzhok';
import { mountainPass } from '../src/testrange/uzhok';
/** Nobody may get stuck anywhere in the pass: cliffs, tunnel, gallery, kilns, viaduct. */
test.each([42, 43])('men who wander about in and on everything get away again (%i)', async (seed) => { const w = await anyWorld(mountainPass); expect(wander({ ...w, decks } as never, FLAGS, 90, seed, EDGE)).toEqual([]); }, 240000);
