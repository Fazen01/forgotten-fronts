import { AEGEAN_AFTERNOON, sunDirection } from '../src/render/Atmosphere';
// @ts-expect-error tests run in Node, which the game code itself never needs
import { writeFileSync } from 'node:fs';
// @ts-expect-error the same
import { env } from 'node:process';
import { expect, test } from 'vitest';
import { castleRock } from '../src/maps/rodosclay';
import { bake, pack } from '../tools/clay/bake';
/** The sculpted castle rock of Rhodes. WRITE=1 npx vitest run tests/rodosbake.test.ts works it out again after its formula has changed. */
test.runIf(env.WRITE)('sculpt the castle rock', async () => { const d = sunDirection(AEGEAN_AFTERNOON), b = bake(castleRock, { rays: Number(env.RAYS ?? 96), to: [d.x, d.y, d.z] }); expect(b.pos.every(Number.isFinite)).toBe(true); writeFileSync('public/assets/models/clay_castle.ffm', pack(b)); }, 1200000);
