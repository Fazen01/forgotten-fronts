// @ts-expect-error runs in Node
import { writeFileSync } from 'node:fs';
import { test } from 'vitest';
import * as P from '../../src/maps/suosaaret';
/** Heights, water and ground of the bog for the drawing, together with the numbers of the plan: OUT=file npx vitest run --root . --dir tools/map tools/map/suosaaret_ground.test.ts, then tools/map/suosaaret_plan.py file plan.png */
test('ground', { timeout: 60000 }, () => { const { land, things } = P.suosaaret(), f = (globalThis as unknown as { process: { env: Record<string, string> } }).process.env.OUT; writeFileSync(f + '.h', new Uint8Array(land.h.buffer)); writeFileSync(f + '.w', new Uint8Array(land.tide!.buffer)); writeFileSync(f + '.s', land.surf);
  writeFileSync(f + '_plan.json', JSON.stringify({ edge: P.EDGE, bases: P.BASES, isles: P.ISLES, flags: P.FLAGS, road: P.ROAD, tram: P.TRAM, brook: P.BROOK, boards: P.BOARDS, bridges: P.BRIDGES, ditches: P.DITCHES.map((d) => d.pts), crest: P.CREST, trench: P.TRENCH, names: P.NAMES, ways: P.WAYS, thickets: P.THICKETS, items: things.items.map((i) => [i.n, +i.x.toFixed(1), +i.z.toFixed(1), +i.yaw.toFixed(2)]) })); });
