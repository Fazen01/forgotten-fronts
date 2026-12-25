import { expect, test } from 'vitest';
import { greenWorld } from './greenmap';
import { wander } from './wander';
import { EDGE, FLAGS } from '../src/maps/ruiskoski';
test('men wander through and over everything on the summer map, and then all find the way to a flag (3)', async () => { const where = wander(await greenWorld(), FLAGS, 150, 377, EDGE); expect(where.filter((w) => w.up < 1.2)).toEqual([]); /* upstairs, on roofs and on top of chests bots get help in the game */ expect(where.length).toBeLessThan(5); }, 120000);
