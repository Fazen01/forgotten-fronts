import { expect, test } from 'vitest';
// @ts-expect-error node
import { writeFileSync } from 'node:fs';
import { townWorld } from './townworld';
import { scanFloors } from './floorscan';
import { BASES, RIM, decks } from '../src/maps/shanghai';
import saved from '../src/maps/shanghai_floors.json';
import { creek } from '../src/testrange/shanghai';
const env = (globalThis as unknown as { process: { env: Record<string, string | undefined> } }).process.env;
/** Things one can stand on, but which are no floors. */
export const LOOSE = /^(sakit|paalit|teet|karry|ruukut|laatikot|barrikadi|kasa|huangbaoche|puistokivi|lyhty|skyltti|ting|vesisailio|kattokyltti|tausta|qiang|yuemen)/;
/** The upper floors in src/maps/shanghai_floors.json are those that really stand there. After changes to the map or its models: WRITE=1 npx vitest run tests/shanghai_floors.test.ts */
test('the bots know every floor one can walk to', async () => {
  const w = await townWorld([], creek), r = scanFloors(w, RIM, [BASES.jp, BASES.cn], 17.5, LOOSE); if (env.WRITE) { writeFileSync('src/maps/shanghai_floors.json', JSON.stringify(r.floors)); console.log(`${r.floors.runs.length} runs, ${Math.round(r.area)} square metres to walk on`); return; }
  let same = 0, all = 0; for (const [j, i, l, h] of r.floors.runs) for (let k = 0; k < l; k++) { all++; if (decks((i + k + 0.5) * 0.75 - 160, (j + 0.5) * 0.75 - 160).some((q) => Math.abs(q - h / 10) < 0.5)) same++; } expect(all).toBeGreaterThan(5000); expect(same / all).toBeGreaterThan(0.98); expect(saved.runs.length).toBeLessThan(r.floors.runs.length * 1.05);
}, 240000);
