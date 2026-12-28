import { expect, test } from 'vitest';
import { marmoWorld } from './marmomap';
import { wander } from './wander';
import { BASES, EDGE, FLAGS, decks } from '../src/maps/marmo';
import { CROWN, CUTS, HALL, RAMPS, TUNNELS } from '../src/maps/marmoclay';
import { RAIL } from '../src/maps/marmoplan';
import { marble } from '../src/testrange/marmo';
/** Places inside, on and beside the mountain: every tunnel, cutting and stair, the hall, the benches, the top, the viaduct. */
const holes = () => {
  const o: { n: string; x: number; z: number; up: number; s: never }[] = [], add = (n: string, x: number, y: number, z: number, radius: number) => o.push({ n, x, z, up: y - 0.6, s: { radius, at: { x, y, z } } as never });
  for (const [n, l] of [['tunnel', TUNNELS], ['cutting', CUTS], ['stair', RAMPS]] as const) for (const w of l) for (let i = 0; i + 1 < w.p.length; i++) { const [a, b] = [w.p[i], w.p[i + 1]], k = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[2] - a[2]) / 7)); for (let q = 0; q < k; q++) { const t = (q + 0.5) / k; add(n, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t, w.half + 0.4); } }
  for (let x = HALL.x0 + 6; x < HALL.x1; x += 10) for (let z = HALL.z0 + 7; z < HALL.z1; z += 10) add('hall', x, 3, z, 6); for (let x = CROWN.x0 + 7; x < CROWN.x1; x += 14) for (let z = CROWN.z0 + 6; z < CROWN.z1; z += 13) add('crown', x, 25, z, 8); for (const z of [-44, -30, -14, 22, 36]) { add('lower bench', -55, 10, z, 5); add('upper bench', -43, 17, z, 5); } for (let i = 0; i < 6; i++) add('viaduct', RAIL.x0 + ((RAIL.x1 - RAIL.x0) * (i + 0.5)) / 6, RAIL.y, RAIL.z0 + ((RAIL.z1 - RAIL.z0) * (i + 0.5)) / 6, 4);
  for (const [x, y, z] of [[30, 28, -34], [34, 27, 0], [20, 22, 28], [-6, 17, 38], [42, 18, 24], [-30, 27, -56], [6, 30, -54], [-34, 14, 46]]) add('natural rock', x, y, z, 9); return o;
};
/** Nobody may get stuck anywhere on the marble mountain: hall, stairs, tunnels, benches, cleft, viaduct, stream, mill, village. */
export const run = (seed: number) => test('men who wander about in and on everything get away again', async () => { const w = await marmoWorld(), s = holes(); expect(wander({ ...w, decks: (x, z) => [...decks(x, z)], buried: marble.buried, placed: [...w.placed.filter((p) => !/^(lampada|binario|viadotto)/.test(p.n)).map((p) => (Math.abs(p.y - w.hf.height(p.x, p.z)) > 1.5 ? { ...p, up: p.y - 0.6 } : p)), ...s, ...s] }, [...FLAGS.filter((f) => !f.y), ...Object.values(BASES)], 90, seed, EDGE)).toEqual([]); }, 400000);
