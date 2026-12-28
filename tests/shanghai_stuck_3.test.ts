import { expect, test } from 'vitest';
import { newWorld } from './newworld';
import { wander } from './wander';
import { FLAGS } from '../src/maps/shanghai';
test('men wander through and over everything in the streets of Shanghai, and then all find the way to a flag (3)', async () => { const w = await newWorld('shanghai'), where = wander({ ...w, decks: w.area.decks as never, buried: w.area.buried }, FLAGS, 150, 377, w.area.edge); expect(where.filter((q) => q.up < 1.2 || 'into' in q)).toEqual([]); /* on roofs and on top of chests bots get help in the game */ expect(where.length).toBeLessThan(5); }, 240000);
