import { DESERT_AFTERNOON, sunDirection } from '../src/render/Atmosphere';
// @ts-expect-error tests run in Node, which the game code itself never needs
import { writeFileSync } from 'node:fs';
// @ts-expect-error the same
import { env } from 'node:process';
import { expect, test } from 'vitest';
import { CLAYS } from '../src/maps/wadiclay';
import { bake, pack, type Baked } from '../tools/clay/bake';
/** The sculpted places of the desert map. WRITE=1 npx vitest run tests/claybake.test.ts works them out again after a formula has changed; ONLY=pits,ksar takes only some of them. */
const only = env.ONLY?.split(',');
test.runIf(env.WRITE).concurrent.each(CLAYS.filter((c) => !only || only.includes(c.key)))('sculpt $key', async (c) => { const b: Baked = bake(c, { rays: Number(env.RAYS ?? 96), to: ((d) => [d.x, d.y, d.z] as const)(sunDirection(DESERT_AFTERNOON)) }); expect(b.pos.every(Number.isFinite)).toBe(true); writeFileSync(`public/assets/models/clay_${c.key}.ffm`, pack(b)); }, 600000);
