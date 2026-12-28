import { SPRING_AFTERNOON, sunDirection } from '../src/render/Atmosphere';
// @ts-expect-error tests run in Node, which the game code itself never needs
import { writeFileSync } from 'node:fs';
// @ts-expect-error the same
import { env } from 'node:process';
import { expect, test } from 'vitest';
import { CLAYS } from '../src/maps/marmoclay';
import { bake, pack, type Baked } from '../tools/clay/bake';
/** The Marble Mountain as triangles. WRITE=1 npx vitest run tests/marmobake.test.ts works it out again after a formula has changed; RAYS=2 STEP=0.4 is a quick draft with poor light. */
test.runIf(env.WRITE).each(CLAYS)('sculpt $key', async (c) => { const b: Baked = bake(env.STEP ? { ...c, step: Number(env.STEP) } : c, { rays: Number(env.RAYS ?? 96), to: ((d) => [d.x, d.y, d.z] as const)(sunDirection(SPRING_AFTERNOON)) }); expect(b.pos.every(Number.isFinite)).toBe(true); console.log(c.key, b.idx.length / 3, 'triangles'); writeFileSync(`public/assets/models/clay_${c.key}.ffm`, pack(b)); }, 1200000);
