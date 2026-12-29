import { expect, test } from 'vitest';
// @ts-expect-error tests run in Node, which the game code itself never needs
import { existsSync, statSync } from 'node:fs';
import SHEETS from '../src/ui/sheets.json';
import { markOf, type Thing } from '../src/ui/sheet';
import { AREAS, type Area, type AreaName } from '../src/testrange/areas';
import { FRONTS } from '../src/ui/fronts';
import type { Heightfield } from '../src/physics/Heightfield';
import { mapWorld } from './mapworld';
import { greenWorld } from './greenmap';
import { cityWorld } from './townworld';
import { islandWorld } from './islandmap';
import { newWorld } from './newworld';
type Sheet = { box: number[]; mark: number; posts: [string, number, number, number][] }; const sheets = SHEETS as unknown as Record<string, Sheet>;
/** The maps for the M key are photographs. When a map is changed they have to be taken again: tools/look/aerial.js, then tools/gen/sheets.py. */
const fresh = (id: string, w: { hf: Heightfield; placed: readonly { s: Thing }[] }) => expect(sheets[id].mark, `${id} has changed: photograph it again (tools/look/aerial.js, tools/gen/sheets.py)`).toBe(markOf(w.hf, w.placed.map((p) => p.s)));
test('every place has a photograph from above, in two sizes, that covers its map', () => {
  for (const id of Object.keys(AREAS) as AreaName[]) { const a = AREAS[id] as Area, s = sheets[id]; expect(s, id).toBeDefined(); if (a.edge) expect(s.box, id).toEqual([...a.edge]); for (const k of ['', '_s']) { const p = `public/assets/maps/${id}${k}.avif`; expect(existsSync(p), p).toBe(true); expect(statSync(p).size, p).toBeLessThan(k ? 170e3 : 1.4e6); } }
  for (const f of FRONTS) { const s = sheets[f.id], war = (AREAS[f.id as AreaName] as Area).war!; expect(s.posts.filter((p) => p[3]).map((p) => p[0]), f.id).toEqual(war.flags.map((q) => q.name)); expect(s.posts.filter((p) => !p[3]).length, `${f.id}: both camps`).toBe(2); }
});
test('the photograph of the winter map is up to date', async () => { const w = await mapWorld(false); fresh('front', w); }, 90000);
test('the photograph of the summer map is up to date', async () => { fresh('ruiskoski', await greenWorld(false)); }, 90000);
test('the photograph of the city is up to date', async () => { fresh('viipuri', await cityWorld()); }, 90000);
test('the photograph of the jungle map is up to date', async () => { fresh('guadalcanal', await islandWorld(false)); }, 90000);
test('the photograph of the steel works is up to date', async () => { const { worksWorld } = await import('./worksmap'); fresh('stalingrad', await worksWorld()); }, 90000);
test('the photograph of the warehouse is up to date', async () => { const { townWorld } = await import('./townworld'), { creek } = await import('../src/testrange/suzhou'); fresh('suzhou', await townWorld([], creek)); }, 90000);
test('the photograph of the red gorge is up to date', async () => { const { provenceWorld } = await import('./provencemap'); fresh('provence', await provenceWorld()); }, 90000);
test('the photograph of the railway bank is up to date', async () => { const { pengerWorld } = await import('./pengermap'); fresh('penger', await pengerWorld()); }, 90000);
test('the photograph of the dockyard island is up to date', async () => { const { telakkaWorld } = await import('./telakkamap'); fresh('telakka', await telakkaWorld()); }, 90000);
test('the photograph of the marble mountain is up to date', async () => { const { marmoWorld } = await import('./marmomap'); fresh('marmo', await marmoWorld()); }, 90000);
test('the photograph of the flower fields is up to date', async () => { const { polderWorld } = await import('./poldermap'); fresh('holland', await polderWorld()); }, 90000);
test('the photograph of the forest road is up to date', async () => { const { roadWorld } = await import('./roadmap'); fresh('raate', await roadWorld()); }, 90000);
test('the photograph of El Alamein is up to date', async () => { fresh('alamein', await newWorld('alamein')); }, 90000);
test('the photograph of Rhodes is up to date', async () => { fresh('rodos', await newWorld('rodos')); }, 90000);
test('the photograph of the golden hill is up to date', async () => { fresh('burma', await newWorld('burma')); }, 90000);
test('the photograph of the palace park is up to date', async () => { fresh('palace', await newWorld('palace')); }, 90000);
test('the photograph of the neon streets is up to date', async () => { fresh('shanghai', await newWorld('shanghai')); }, 90000);
test('the photograph of the Dutch town is up to date', async () => { fresh('veerdam', await newWorld('veerdam')); }, 90000);
test('the photograph of the northern island is up to date', async () => { fresh('lofoten', await newWorld('lofoten')); }, 90000);
test('the photograph of the hedge country is up to date', async () => { const { anyWorld } = await import('./anyworld'), { hedgeland } = await import('../src/testrange/bocage'); fresh('bocage', await anyWorld(hedgeland, false)); }, 90000);
test('the photograph of the railway depot is up to date', async () => { const { anyWorld } = await import('./anyworld'), { turntable } = await import('../src/testrange/ratapiha'); fresh('ratapiha', await anyWorld(turntable, false)); }, 90000);
test('the photograph of the bog is up to date', async () => { const { anyWorld } = await import('./anyworld'), { bogIslands } = await import('../src/testrange/suosaaret'); fresh('suosaaret', await anyWorld(bogIslands, false)); }, 90000);
test('the photograph of the pass is up to date', async () => { const { anyWorld } = await import('./anyworld'), { mountainPass } = await import('../src/testrange/uzhok'); fresh('uzhok', await anyWorld(mountainPass, false)); }, 90000);
test('the photograph of the thorn walls is up to date', async () => { const { anyWorld } = await import('./anyworld'), { thornWalls } = await import('../src/testrange/saline'); fresh('saline', await anyWorld(thornWalls, false)); }, 90000);
