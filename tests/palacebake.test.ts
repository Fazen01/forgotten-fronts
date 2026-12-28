import { OCTOBER, sunDirection } from '../src/render/Atmosphere';
// @ts-expect-error tests run in Node, which the game code itself never needs
import { writeFileSync } from 'node:fs';
// @ts-expect-error the same
import { env } from 'node:process';
import { expect, test } from 'vitest';
import { sculpture } from '../src/maps/palaceclay';
import { bake, pack } from '../tools/clay/bake';
/** The ruin with its grotto. WRITE=1 npx vitest run tests/palacebake.test.ts works it out again after its formula has changed. */
test.runIf(env.WRITE)('sculpt the ruin in the palace park', async () => { const d = sunDirection(OCTOBER), b = bake(sculpture, { rays: Number(env.RAYS ?? 96), to: [d.x, d.y, d.z] }); expect(b.pos.every(Number.isFinite)).toBe(true); writeFileSync('public/assets/models/clay_ruin.ffm', pack(b)); }, 1200000);
