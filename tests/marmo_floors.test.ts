import { expect, test } from 'vitest';
// @ts-expect-error node
import { writeFileSync } from 'node:fs';
import { marmoWorld } from './marmomap';
import { scanFloors } from './floorscan';
import { BASES, EDGE, decks } from '../src/maps/marmo';
import saved from '../src/maps/marmo_floors.json';

const env = (globalThis as unknown as { process: { env: Record<string, string | undefined> } }).process.env;
/** Things one can stand on, but which are no floors. */
export const LOOSE = /^(blocco|lastre|lizza|carrello|derrick|muro|fontana|carbonaia|sandbags|nest|stapel|logpile|well|penkki2|pihapoyta|heinakuorma|aura|tynnyri|drums|crate|radio|jeep|kuorma|teltta|tent|fieldkitchen|maptable)/;
/** The floors in src/maps/marmo_floors.json (hall, tunnels, benches, the top, upper storeys, viaduct) are those that really stand there. After changes to the map or its models: WRITE=1 npx vitest run tests/marmo_floors.test.ts */
test('the bots know every floor one can walk to', async () => {
  const w = await marmoWorld(), r = scanFloors(w, EDGE, [BASES.us, BASES.de], 40, LOOSE); if (env.WRITE) { writeFileSync('src/maps/marmo_floors.json', JSON.stringify(r.floors)); console.log(`${r.floors.runs.length} runs, ${Math.round(r.area)} square metres to walk on`); return; }
  let same = 0, all = 0; for (const [j, i, l, h] of r.floors.runs) for (let k = 0; k < l; k++) { all++; if (decks((i + k + 0.5) * 0.75 - 224, (j + 0.5) * 0.75 - 224).some((q) => Math.abs(q - h / 10) < 0.5)) same++; } expect(all).toBeGreaterThan(9000);
  const room = (x0: number, x1: number, z0: number, z1: number, y0: number, y1: number) => r.floors.runs.reduce((s: number, [j, i, l, h]: number[]) => { const x = (i + l / 2) * 0.75 - 224, z = (j + 0.5) * 0.75 - 224; return x > x0 && x < x1 && z > z0 && z < z1 && h > y0 * 10 && h < y1 * 10 ? s + l : s; }, 0);
  expect(room(-46, -2, -14, 22, 2.5, 4), 'marble hall').toBeGreaterThan(1500); expect(room(-38, 18, -46, 6, 24.5, 25.6), 'crown quarry').toBeGreaterThan(3500); expect(room(-6, 6, 20, 62, 3, 8.6), 'rail tunnel').toBeGreaterThan(180); expect(room(0, 52, 2, 16, 3, 9.6), 'old drift').toBeGreaterThan(120); expect(room(3, 12, 64, 118, 7.5, 8.6), 'viaduct').toBeGreaterThan(180); expect(room(-52, -15, -14, -11, 9.6, 10.4), 'balcony').toBeGreaterThan(80); expect(room(76, 88, -19, -7, 10, 20), 'tower house, upstairs').toBeGreaterThan(40); expect(room(64, 145, -65, 50, 9.6, 12), 'upper floors of the village').toBeGreaterThan(150);
  expect(same / all).toBeGreaterThan(0.98); expect(saved.runs.length).toBeLessThan(r.floors.runs.length * 1.05);
}, 240000);
