// @ts-expect-error runs in Node
import { writeFileSync } from 'node:fs';
import { test } from 'vitest';
import { ratapiha } from '../../src/maps/ratapiha';
/** Heights and ground of the railway depot for a drawing: OUT=file npx vitest run --root . --dir tools/map tools/map/ratapiha_ground.test.ts */
test('ground', { timeout: 60000 }, () => { const { land } = ratapiha(), f = (globalThis as unknown as { process: { env: Record<string, string> } }).process.env.OUT; writeFileSync(f + '.h', new Uint8Array(land.h.buffer)); writeFileSync(f + '.s', land.surf); });
