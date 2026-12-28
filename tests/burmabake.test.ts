import { BURMA_MORNING, sunDirection } from '../src/render/Atmosphere';
// @ts-expect-error tests run in Node, which the game code itself never needs
import { writeFileSync } from 'node:fs';
// @ts-expect-error the same
import { env } from 'node:process';
import { expect, test } from 'vitest';
import { temples } from '../src/maps/burmaclay';
import { bake, pack, type Baked } from '../tools/clay/bake';
/** Several baked shapes in one file. */
const join = (l: Baked[]): Baked => { const names = [...new Set(l.flatMap((b) => b.names))], n = l.reduce((s, b) => s + b.pos.length / 3, 0), pos = new Float32Array(n * 3), nor = new Int8Array(n * 4), surf = new Uint8Array(n * 4), idx = new Uint32Array(l.reduce((s, b) => s + b.idx.length, 0)); let v = 0, i = 0; for (const b of l) { pos.set(b.pos, v * 3); nor.set(b.nor, v * 4); for (let k = 0; k < b.surf.length; k++) surf[v * 4 + k] = k % 4 ? b.surf[k] : names.indexOf(b.names[b.surf[k]]); for (let k = 0; k < b.idx.length; k++) idx[i + k] = b.idx[k] + v; v += b.pos.length / 3; i += b.idx.length; } return { key: 'temples', names, pos, nor, surf, idx }; };
/** The brick temples of Burma. WRITE=1 npx vitest run tests/burmabake.test.ts works them out again after their formula has changed. */
test.runIf(env.WRITE)('sculpt the brick temples', async () => { const d = sunDirection(BURMA_MORNING), list: Baked[] = []; for (const c of temples) { const b = bake(c, { rays: Number(env.RAYS ?? 96), to: [d.x, d.y, d.z] }); expect(b.pos.every(Number.isFinite)).toBe(true); list.push(b); } writeFileSync('public/assets/models/clay_temples.ffm', pack(join(list))); }, 1200000);
