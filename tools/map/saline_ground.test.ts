// @ts-expect-error runs in Node
import { writeFileSync } from 'node:fs';
import { test } from 'vitest';
import * as P from '../../src/maps/saline';
/** Heights, water and ground of the salt works for the drawing, together with the numbers of the plan: OUT=file npx vitest run --root . --dir tools/map tools/map/saline_ground.test.ts, then tools/map/saline_plan.py file plan.png */
test('ground', { timeout: 60000 }, () => { const { land, things } = P.saline(), f = (globalThis as unknown as { process: { env: Record<string, string> } }).process.env.OUT; writeFileSync(f + '.h', new Uint8Array(land.h.buffer)); writeFileSync(f + '.w', new Uint8Array(land.tide!.buffer)); writeFileSync(f + '.s', land.surf);
  writeFileSync(f + '_plan.json', JSON.stringify({ edge: P.EDGE, bases: P.BASES, flags: P.FLAGS, walls: P.WALLS, pipes: P.PIPES, wind: P.WINDPUMP, pump: P.PUMPHOUSE, names: P.NAMES, ways: P.WAYS, items: things.items.map((i) => [i.n, +i.x.toFixed(1), +i.z.toFixed(1), +i.yaw.toFixed(2)]) })); });
