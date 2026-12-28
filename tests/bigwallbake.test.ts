import { DAYBREAK, sunDirection } from '../src/render/Atmosphere';
// @ts-expect-error tests run in Node, which the game code itself never needs
import { writeFileSync } from 'node:fs';
// @ts-expect-error the same
import { env } from 'node:process';
import { expect, test } from 'vitest';
import { CLAYS } from '../src/maps/bigwallclay';
import { bake, pack, type Baked } from '../tools/clay/bake';
/** The sculpted places of the big Great Wall map: the galleries beside the coal pit and the broken stretches of the Wall. WRITE=1 npx vitest run tests/bigwallbake.test.ts works them out again after a formula or the ground there has changed; ONLY=mine takes only some of them. */
const only = env.ONLY?.split(',');
test.runIf(env.WRITE).concurrent.each(CLAYS.filter((c) => !only || only.includes(c.key)))('sculpt $key', async (c) => { const b: Baked = bake(c, { rays: Number(env.RAYS ?? 96), to: ((d) => [d.x, d.y, d.z] as const)(sunDirection(DAYBREAK)) }); expect(b.pos.every(Number.isFinite)).toBe(true); console.log(c.key, b.idx.length / 3, 'triangles'); writeFileSync(`public/assets/models/clay_${c.key}.ffm`, pack(b)); }, 600000);
