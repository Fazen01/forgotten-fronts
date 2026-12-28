import { expect, test } from 'vitest';
import { wallWorld } from './wallworld';
import { wander } from './wander';
import { stone } from './wallwander';
import { BASES, EDGE, FLAGS, PIT, TERRACES, WILD } from '../src/maps/bigwall';
import { MINE } from '../src/maps/bigwallclay';
import { YARD, beyond, crest, way } from '../src/maps/greatwall';
import { bigWall } from '../src/testrange/bigwall';
/** Places that are cut into the rock or stand on the broken Wall. */
const holes = () => { const o: { n: string; x: number; z: number; up: number; s: never }[] = [], add = (n: string, x: number, y: number, z: number, radius: number) => o.push({ n, x, z, up: y - 0.6, s: { radius, at: { x, y, z } } as never }); for (const b of MINE.bores) for (const t of [0.25, 0.75]) add('gallery', b.a[0] + (b.b[0] - b.a[0]) * t, b.a[1] + (b.b[1] - b.a[1]) * t, b.a[2] + (b.b[2] - b.a[2]) * t, 1.5); add('coal room', MINE.room.x, MINE.room.y, MINE.room.z, 5); add('pit', PIT.x, PIT.floor, PIT.z, 12); for (const q of [1, -1]) for (const [n, s, up, r] of [['gap', WILD.gap, -1, 5], ['wild wall', 145, 0, 3], ['wild wall', 166, 0, 2.5], ['ruined tower', WILD.tower, 9, 4]] as const) { const p = beyond(s, 0); add(n, p.x * q, up === 9 ? crest(s) + 0.4 : way(s) + up, p.z * q, r); } for (const t of TERRACES) add('court', (t.x0 + t.x1) / 2, t.y, (t.z0 + t.z1) / 2, 14); return o; };
/** Nobody may get stuck anywhere on the big map, neither in the pit nor in the galleries, on the broken Wall or in the monastery. */
export const run = (seed: number) => test('men who wander about in and on everything get away again', async () => { const w = await wallWorld(true), trees = w.wild.filter((t) => /^(pine|oak|locust|willow|peach|cypress)/.test(t.kind)).filter((_, i) => i % 40 === 0).map((t) => ({ n: t.kind, x: t.x, z: t.z, s: { radius: 3, at: { x: t.x, y: t.y, z: t.z } } as never })), s = [...stone(), ...holes()]; expect(wander({ ...w, decks: (x, z) => [...bigWall.decks!(x, z)], buried: bigWall.buried, placed: [...w.placed.filter((p) => !/^(rata|kapearata|laatat)/.test(p.n)).map((p) => (Math.abs(p.y - w.hf.height(p.x, p.z)) > 1.5 || (Math.abs(p.x) < 17 && Math.abs(p.z) < 13 && p.y > YARD - 0.1) ? { ...p, up: p.y - 0.6 } : p)), ...trees, ...s, ...s, ...s] }, [...FLAGS, ...Object.values(BASES)], 90, seed, EDGE)).toEqual([]); }, 400000);
