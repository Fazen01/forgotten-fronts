// @ts-expect-error runs in Node
import { writeFileSync } from 'node:fs';
import { test } from 'vitest';
import { bocage, HOLES, ROOMS } from '../../src/maps/bocage';
/** Heights, ground and rooms of the hedge country for a drawing: OUT=file npx vitest run --root . --dir tools/map tools/map/bocage_ground.test.ts */
test('ground', { timeout: 60000 }, () => { const { land, rooms } = bocage(), f = (globalThis as unknown as { process: { env: Record<string, string> } }).process.env.OUT; writeFileSync(f + '.h', new Uint8Array(land.h.buffer)); writeFileSync(f + '.s', land.surf); writeFileSync(f + '.r', new Uint8Array(rooms.buffer)); writeFileSync(f + '.json', JSON.stringify({ rooms: ROOMS.map((r) => r[0]), holes: HOLES })); const a = ROOMS.map(() => 0); for (const r of rooms) if (r >= 0) a[r]++; console.log(ROOMS.map(([n], i) => `${n} ${a[i]}`).join(', ')); });
