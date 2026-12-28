import { NORTH_MORNING, sunDirection } from '../src/render/Atmosphere';
// @ts-expect-error tests run in Node, which the game code itself never needs
import { writeFileSync } from 'node:fs';
// @ts-expect-error the same
import { env } from 'node:process';
import { expect, test } from 'vitest';
import { tunnel } from '../src/maps/lofotenclay';
import { bake, pack } from '../tools/clay/bake';
/** The tunnel through the spur. WRITE=1 npx vitest run tests/lofotenbake.test.ts works it out again after its formula has changed. */
test.runIf(env.WRITE)('sculpt the rock with the road tunnel', async () => { const d = sunDirection(NORTH_MORNING), b = bake(tunnel, { rays: Number(env.RAYS ?? 96), to: [d.x, d.y, d.z] }); expect(b.pos.every(Number.isFinite)).toBe(true); writeFileSync('public/assets/models/clay_tunnel.ffm', pack(b)); }, 1200000);
