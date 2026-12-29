import { expect, test } from 'vitest';
// @ts-expect-error node
import { writeFileSync } from 'node:fs';
import { anyWorld } from './anyworld';
import { scanFloors } from './floorscan';
import { bogIslands } from '../src/testrange/suosaaret';
import { BASES, EDGE, decks } from '../src/maps/suosaaret';
const env = (globalThis as unknown as { process: { env: Record<string, string | undefined> } }).process.env;
/** Things one can stand on, but which are no floors. */
export const LOOSE = /^(sandbags|nest|barrikadi|kasa|drums|crate|kisten|jeep|teltta|tent|pak40|heinakuorma|lanta|koirankoppi|grave|hayrack|haystack|fieldkitchen|maptable|kniferest|hedgehog|stonewall|pihamuuri|sherman|panzer|truck|kuorma|cart|su_(tukit|telit|veturi|tervas|tervatynnyrit|keha|rata|laavu)|romu|logpile|stapel|woodpile|trough|kivet|wegkreuz|roadblock|raunio|vinttikaivo|karry|oljymylly|katos)/;
/** The upper floors in src/maps/suosaaret_floors.json are those that really stand there. After changes to the map or its models: WRITE=1 npx vitest run tests/suosaaret_floors.test.ts */
test('the bots know every floor one can walk to', async () => {
  const w = await anyWorld(bogIslands); expect(w.missing).toEqual([]); const r = scanFloors(w as never, EDGE, [BASES.fi, BASES.su], 17, LOOSE); if (env.WRITE) { writeFileSync('src/maps/suosaaret_floors.json', JSON.stringify(r.floors)); console.log(`${r.floors.runs.length} runs, ${Math.round(r.area)} square metres to walk on`); return; }
  let same = 0, all = 0; for (const [j, i, l, h] of r.floors.runs) for (let k = 0; k < l; k++) { all++; if (decks((i + k + 0.5) * 0.75 - 320, (j + 0.5) * 0.75 - 320).some((q) => Math.abs(q - h / 10) < 0.5)) same++; } expect(all).toBeGreaterThan(20); expect(same / all).toBeGreaterThan(0.98);
}, 240000);
