import { expect, test } from 'vitest';
import { newWorld, type NewMap } from './newworld';
import { audit, navOf, tell } from './layoutchecks';
import * as holland from '../src/maps/hollandplan'; import * as shanghai from '../src/maps/shanghaiplan'; import * as lofoten from '../src/maps/lofotenplan'; import * as palace from '../src/maps/palaceplan'; import * as burma from '../src/maps/burmaplan'; import * as rodos from '../src/maps/rodos'; import * as alamein from '../src/maps/alamein';
import type { Post } from '../src/maps/honkajarvi';
/** What a good place to fight over needs (plans/layout.md), measured on every new map. The desert is open by nature. */
const ALL = { holland, shanghai, lofoten, palace, burma, rodos, alamein } as unknown as Record<string, { FLAGS: Post[]; BASES: Record<string, { x: number; z: number }> }>;
test.each(['alamein', 'rodos', 'burma', 'palace', 'shanghai', 'lofoten', 'holland'])('%s: many ways in, no long runs in the open', async (id) => {
  const w = await newWorld(id as NewMap), p = ALL[id], a = audit(w.ph, navOf(w as never), w.hf, p.FLAGS, Object.values(p.BASES), w.area.edge!), bad: string[] = [], open = id === 'alamein' ? 70 : 45;
  for (const q of a.places) { if (q.sides < 4) bad.push(`${q.id} can only be reached from ${q.sides} of 12 sides`); if (q.bare > (id === 'alamein' ? 0.85 : 0.25)) bad.push(`${q.id}: ${(q.bare * 100).toFixed(0)} % of it is seen from everywhere`); }
  for (const q of a.walks) { if (q.long > 320) bad.push(`${q.from} to ${q.to}: ${q.long.toFixed(0)} m`); if (q.open > open) bad.push(`${q.from} to ${q.to}: ${q.open.toFixed(0)} m without anything to hide behind, up to ${q.x.toFixed(0)}, ${q.z.toFixed(0)}`); }
  if (bad.length) console.log(tell(id, a)); expect(bad).toEqual([]);
}, 200000);
