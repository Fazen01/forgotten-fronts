import { expect, test } from 'vitest';
import { CITY, FOREST, ISLAND, STORM, VILLAGE, WALL, put } from './denchecks';
import { greenModels, models } from './models';
import { closedRooms } from './rooms';
/** Every room of every house can be entered. */
test.each([['village', VILLAGE], ['city', CITY], ['island', ISLAND], ['storm', STORM], ['forest', FOREST], ['wall', WALL]] as const)('no room is shut in: %s', async (_n, list) => {
  const bad: string[] = []; for (const [season, n] of list) { if (!(season === 'winter' ? models : greenModels).has(n)) continue; const { ph, s } = await put(season, n); bad.push(...closedRooms(ph, s).filter((b) => !b.startsWith('apteekki: 1.7 m2 at height 4.2')) /* the bay window on the corner of the pharmacy is bricked up inside */.map((b) => `${season} ${b}`)); } expect(bad).toEqual([]);
}, 240000);
