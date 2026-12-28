import { floors } from './clay';
import { palace } from './palace';
import { sculpture } from './palaceclay';
/** Floors that lie over the ground: where they are in each model (to its right from, to; behind its middle from, to) and heights near which one of them lies. The bots look for a floor from 1.4 m above to 0.9 m below each of these. */
type Floor = readonly [u0: number, u1: number, v0: number, v1: number, ...y: number[]];
const side = (s: 1 | -1): readonly Floor[] => [[-10.2, 10.2, -8.6, 8.6, 5.6], [s > 0 ? -3.2 : 0.3, s > 0 ? -0.3 : 3.2, 2.1, 8.6, 1.9, 3.1, 4.4]];
const HOUSE: Record<string, readonly Floor[]> = {
  pl_keski: [[-11, 11, -7.4, 3.9, 5.6], [2.5, 6.9, 7.6, 9.7, 1.9], [-6.9, -2.5, 7.6, 9.7, 1.9], [6.7, 10.2, 7.6, 9.7, 3.1], [-10.2, -6.7, 7.6, 9.7, 3.1], [7.8, 10.2, 3.7, 7.8, 4.0, 5.2], [-10.2, -7.8, 3.7, 7.8, 4.0, 5.2]], pl_ita: side(1), pl_lansi: side(-1),
  lt_keski: [[-8, 8, -7, 7, 4.0], [0.9, 6.5, 5.5, 6.9, 1.5, 2.9]], pp_portaat: [[-5, 5, -4.1, 0.1, 1.2]], pp_portaatS: [[-2, 2, -4.1, 0.1, 1.2]], pu_silta: [[-7.6, 7.6, -1.4, 1.4, 0.5]],
};
const CELL = 8; let grid: Map<number, { x: number; z: number; c: number; s: number; y: number; f: readonly Floor[] }[]> | null = null; const key = (a: number, b: number) => (a + 200) * 512 + b + 200, kept = new Map<number, number[]>(), none: number[] = [];
export function decks(x: number, z: number): number[] {
  if (!grid) { grid = new Map(); const { things } = palace(); for (const t of things.items) { const f = HOUSE[t.n]; if (!f) continue; const r = Math.max(...f.map((q) => Math.hypot(Math.max(-q[0], q[1]), Math.max(-q[2], q[3])))), v = { x: t.x, z: t.z, c: Math.cos(t.yaw), s: Math.sin(t.yaw), y: t.y, f }; for (let a = Math.floor((t.x - r) / CELL); a <= Math.floor((t.x + r) / CELL); a++) for (let b = Math.floor((t.z - r) / CELL); b <= Math.floor((t.z + r) / CELL); b++) { const k = key(a, b), l = grid.get(k); if (l) l.push(v); else grid.set(k, [v]); } } }
  const l = grid.get(key(Math.floor(x / CELL), Math.floor(z / CELL))), c = sculpture, clay = x > c.lo[0] && x < c.hi[0] && z > c.lo[2] && z < c.hi[2]; if (!l && !clay) return none; const id = Math.round((x + 400) * 100) * 100000 + Math.round((z + 400) * 100), was = kept.get(id); if (was) return was; const o: number[] = [];
  for (const h of l ?? []) { const dx = x - h.x, dz = z - h.z, u = dx * h.c - dz * h.s, v = -(dx * h.s + dz * h.c); for (const [a, b, e, d, ...ys] of h.f) if (u >= a && u <= b && v >= e && v <= d) for (const y of ys) if (!o.some((q) => Math.abs(q - h.y - y) < 1)) o.push(h.y + y); }
  if (clay) for (const y of floors(c, x, z)) if (!o.some((q) => Math.abs(q - y) < 0.5)) o.push(y); kept.set(id, o); return o;
}
