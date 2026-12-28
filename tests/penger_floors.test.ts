import { expect, test } from 'vitest';
// @ts-expect-error node
import { writeFileSync } from 'node:fs';
import { pengerWorld } from './pengermap';
import { scanFloors } from './floorscan';
import { BASES, EDGE, decks } from '../src/maps/penger';
import saved from '../src/maps/penger_floors.json';

const env = (globalThis as unknown as { process: { env: Record<string, string | undefined> } }).process.env;
/** Things one can stand on, but which are no floors. */
export const LOOSE = /^(lumberstack|drums|umpivaunu|avovaunu|hiilivaunu|veturi|tenderi|sandbags|pe_sakit|pe_muuri|well|woodpile|fence|nest|concrete|logpile|crate|tent|haystack|hayrack|sleigh|rata|vesikurki|opastin|truck|fueldrum|campfire|kello)/;
/** The floors in src/maps/penger_floors.json (the yard of the halt where the bank is hollow, stairs, tunnel roofs, upper storeys) are those that really stand there. After changes to the map or its models: WRITE=1 npx vitest run tests/penger_floors.test.ts */
test('the bots know every floor one can walk to', async () => {
  const w = await pengerWorld(), r = scanFloors(w, EDGE, [BASES.us, BASES.de], 40, LOOSE, 0.75, /^(st|up)/); if (env.WRITE) { writeFileSync('src/maps/penger_floors.json', JSON.stringify(r.floors)); console.log(`${r.floors.runs.length} runs, ${Math.round(r.area)} square metres to walk on`); return; }
  let same = 0, all = 0; for (const [j, i, l, h] of r.floors.runs) for (let k = 0; k < l; k++) { all++; if (decks((i + k + 0.5) * 0.75 - 208, (j + 0.5) * 0.75 - 208).some((q) => Math.abs(q - h / 10) < 0.5)) same++; } expect(all).toBeGreaterThan(900);
  expect(same / all).toBeGreaterThan(0.98); expect(saved.runs.length).toBeLessThan(r.floors.runs.length * 1.05);
}, 240000);
