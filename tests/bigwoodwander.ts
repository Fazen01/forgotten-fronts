import { expect, test } from 'vitest';
import { gorgeWorld } from './gorgemap';
import { wander } from './wander';
import { BASES, EDGE, FLAGS } from '../src/maps/bigwood';
import { FLUME, HALL, STAIR, VALVES } from '../src/maps/bigwoodclay';
import { CHAPEL, DAM, RUINS, SPAN, TEETH, damAt, teethAt } from '../src/maps/bigwoodplan';
import { bigGorge } from '../src/testrange/bigwood';
/** Places in and on the dam, and in the drowned village. */
const holes = (h: (x: number, z: number) => number) => { const o: { n: string; x: number; z: number; up: number; s: never }[] = [], add = (n: string, x: number, y: number, z: number, radius: number) => o.push({ n, x, z, up: y - 0.6, s: { radius, at: { x, y, z } } as never }), dam = (n: string, u: number, v: number, y: number, r: number) => { const [x, z] = damAt(u, v); add(n, x, y, z, r); };
  for (const u of [-44, -36, -26, -14, -5, 4, 15, 28, 38, 45]) dam('gallery', u, HALL.v, DAM.hall, 1.6); for (const u of [-55, -40, -25, -10, 6, 20, 34, 50, 60]) dam('crest', u, 0, DAM.crest, 3); for (const q of [1, -1]) { dam('valves', VALVES.u * q, VALVES.v, DAM.crest, 2); dam('stair', (STAIR.foot + 1) * q, STAIR.v, STAIR.low, 1.4); } dam('stream tunnel', 0, -4, DAM.low, FLUME.half); dam('stream tunnel', 0, 3, DAM.high, FLUME.half);
  for (const r of RUINS) add('ruin', r.x, h(r.x, r.z), r.z, Math.max(r.a, r.b) + 1); add('church', CHAPEL.x, h(CHAPEL.x, CHAPEL.z), CHAPEL.z, 9); add('old bridge', SPAN.x, h(SPAN.x, SPAN.z) + 2, SPAN.z, 6); for (let t = -TEETH.half; t <= TEETH.half; t += 6) { const [x, z] = teethAt(t, 0); add('teeth', x, h(x, z), z, 6); } return o; };
/** Nobody may get stuck anywhere on the big map: among the teeth, in the galleries of the dam, in the drowned village. */
export const run = (seed: number) => test('men who wander about in and on everything get away again', async () => { const w = await gorgeWorld(true, true), more = w.wild.filter((t) => /^(hedge|log|stump|shard|mast|snag)/.test(t.kind)).filter((_, i) => i % 12 === 0).map((t) => ({ n: t.kind, x: t.x, z: t.z, s: { radius: 3, at: { x: t.x, y: t.y, z: t.z } } as never })), s = holes((x, z) => w.hf.height(x, z)); expect(wander({ ...w, decks: (x, z) => [...bigGorge.decks!(x, z)], buried: bigGorge.buried, placed: [...w.placed.filter((p) => !/^(tunnelilamppu|hoecker|trench)/.test(p.n)).map((p) => (Math.abs(p.y - w.hf.height(p.x, p.z)) > 1.5 ? { ...p, up: p.y - 0.6 } : p)), ...more, ...s, ...s] }, [...FLAGS, ...Object.values(BASES)], 90, seed, EDGE)).toEqual([]); }, 400000);
