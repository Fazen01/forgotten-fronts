import { NOVEMBER_GORGE, sunDirection } from '../src/render/Atmosphere';
// @ts-expect-error tests run in Node, which the game code itself never needs
import { writeFileSync } from 'node:fs';
// @ts-expect-error the same
import { env } from 'node:process';
import { expect, test } from 'vitest';
import { CLAYS } from '../src/maps/bigwoodclay';
import { bake, pack, type Baked } from '../tools/clay/bake';
/** The sculpted places of the big Hürtgen map: the dam and the drowned village. WRITE=1 npx vitest run tests/bigwoodbake.test.ts works them out again after a formula or the ground there has changed; ONLY=dam takes only some of them. */
const only = env.ONLY?.split(',');
test.runIf(env.WRITE).concurrent.each(CLAYS.filter((c) => !only || only.includes(c.key)))('sculpt $key', async (c) => { const b: Baked = bake(c, { rays: Number(env.RAYS ?? 96), to: ((d) => [d.x, d.y, d.z] as const)(sunDirection(NOVEMBER_GORGE)) }); expect(b.pos.every(Number.isFinite)).toBe(true); console.log(c.key, b.idx.length / 3, 'triangles'); writeFileSync(`public/assets/models/clay_${c.key}.ffm`, pack(b)); }, 600000);
