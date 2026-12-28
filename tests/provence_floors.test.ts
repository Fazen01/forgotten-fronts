import { expect, test } from 'vitest';
// @ts-expect-error node
import { writeFileSync } from 'node:fs';
import { provenceWorld } from './provencemap';
import { scanFloors } from './floorscan';
import { BASES, EDGE, decks } from '../src/maps/provence';
import saved from '../src/maps/provence_floors.json';

const env = (globalThis as unknown as { process: { env: Record<string, string | undefined> } }).process.env;
/** Things one can stand on, but which are no floors. */
export const LOOSE = /^(blocco|lastre|lizza|carrello|derrick|muro|fontana|carbonaia|sandbags|nest|stapel|logpile|well|penkki2|pihapoyta|heinakuorma|aura|tynnyri|drums|crate|radio|jeep|kuorma|teltta|tent|fieldkitchen|maptable)/;
/** The floors in src/maps/provence_floors.json (stairs, decks, channel, rooms in the rock, cistern, keep, upper storeys) are those that really stand there. After changes to the map or its models: WRITE=1 npx vitest run tests/provence_floors.test.ts */
test('the bots know every floor one can walk to', async () => {
  const w = await provenceWorld(), r = scanFloors(w, EDGE, [BASES.uk, BASES.de], 40, LOOSE); if (env.WRITE) { writeFileSync('src/maps/provence_floors.json', JSON.stringify(r.floors)); console.log(`${r.floors.runs.length} runs, ${Math.round(r.area)} square metres to walk on`); return; }
  let same = 0, all = 0; for (const [j, i, l, h] of r.floors.runs) for (let k = 0; k < l; k++) { all++; if (decks((i + k + 0.5) * 0.75 - 224, (j + 0.5) * 0.75 - 224).some((q) => Math.abs(q - h / 10) < 0.5)) same++; } expect(all).toBeGreaterThan(5000);
  expect(same / all).toBeGreaterThan(0.98); expect(saved.runs.length).toBeLessThan(r.floors.runs.length * 1.05);
}, 240000);
