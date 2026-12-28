// @ts-expect-error runs in Node
import { writeFileSync } from 'node:fs';
import { test } from 'vitest';
import * as P from '../../src/maps/uzhok';
/** Heights, water and ground of the pass for the drawing, together with the numbers of the plan: OUT=file npx vitest run --root . --dir tools/map tools/map/uzhok_ground.test.ts, then tools/map/uzhok_plan.py file plan.png */
test('ground', { timeout: 60000 }, () => { const { land, things } = P.uzhok(), f = (globalThis as unknown as { process: { env: Record<string, string> } }).process.env.OUT; writeFileSync(f + '.h', new Uint8Array(land.h.buffer)); writeFileSync(f + '.w', new Uint8Array(land.tide!.buffer)); writeFileSync(f + '.s', land.surf);
  writeFileSync(f + '_plan.json', JSON.stringify({ edge: P.EDGE, bases: P.BASES, flags: P.FLAGS, road: P.ROAD, rail: P.RAIL, path: P.PATH, rungs: P.RUNGS, ravine: P.RAVINE, viaduct: P.VIADUCT, roadLip: P.ROAD_LIP, railLip: P.RAIL_LIP, railBack: P.RAIL_BACK, tunnel: P.TUNNEL, adit: P.ADIT, gallery: P.GALLERY, names: P.NAMES, ways: P.WAYS, items: things.items.map((i) => [i.n, +i.x.toFixed(1), +i.z.toFixed(1), +i.yaw.toFixed(2)]) })); });
