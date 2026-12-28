import { expect, test } from 'vitest';
// @ts-expect-error node
import { writeFileSync } from 'node:fs';
import { polderWorld } from './poldermap';
import { scanFloors } from './floorscan';
import { BASES, EDGE, decks } from '../src/maps/holland';
import saved from '../src/maps/holland_floors.json';

const env = (globalThis as unknown as { process: { env: Record<string, string | undefined> } }).process.env;
/** Things one can stand on, but which are no floors. */
export const LOOSE = /^(sandbags|nest|kratten|hoop|lorrie|bloemkar|kraam|pomp|punter|koudebak|barrikadi|kasa1|drums|crate|kisten|varasto|jeep|teltta|tent|pak40|heinakuorma|lanta|koirankoppi|penkki2|pyora|polkupyora|grave|hooiberg|maitolaituri|fieldkitchen|maptable|kniferest|hedgehog|smalspoor|stadsmuur|pand)/;
/** The upper floors in src/maps/holland_floors.json are those that really stand there. After changes to the map or its models: WRITE=1 npx vitest run tests/holland_floors.test.ts */
test('the bots know every floor one can walk to', async () => {
  const w = await polderWorld(), r = scanFloors(w, EDGE, [BASES.uk, BASES.de], 17, LOOSE); if (env.WRITE) { writeFileSync('src/maps/holland_floors.json', JSON.stringify(r.floors)); console.log(`${r.floors.runs.length} runs, ${Math.round(r.area)} square metres to walk on`); return; }
  let same = 0, all = 0; for (const [j, i, l, h] of r.floors.runs) for (let k = 0; k < l; k++) { all++; if (decks((i + k + 0.5) * 0.75 - 320, (j + 0.5) * 0.75 - 320).some((q) => Math.abs(q - h / 10) < 0.5)) same++; } expect(all).toBeGreaterThan(2000); expect(same / all).toBeGreaterThan(0.98); expect(saved.runs.length).toBeLessThan(r.floors.runs.length * 1.05);
}, 240000);
