import { EGYPT_MORNING, sunDirection } from '../src/render/Atmosphere';
// @ts-expect-error tests run in Node, which the game code itself never needs
import { writeFileSync } from 'node:fs';
// @ts-expect-error the same
import { env } from 'node:process';
import { expect, test } from 'vitest';
import { quarry } from '../src/maps/alameinclay';
import { bake, pack } from '../tools/clay/bake';
/** The sculpted quarry of El Alamein. WRITE=1 npx vitest run tests/alameinbake.test.ts works it out again after its formula has changed. */
test.runIf(env.WRITE)('sculpt the quarry', async () => { const d = sunDirection(EGYPT_MORNING), b = bake(quarry, { rays: Number(env.RAYS ?? 96), to: [d.x, d.y, d.z] }); expect(b.pos.every(Number.isFinite)).toBe(true); writeFileSync('public/assets/models/clay_quarry.ffm', pack(b)); }, 1200000);
