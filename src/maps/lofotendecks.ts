import { floors } from './clay';
import { lofoten } from './lofoten';
import { tunnel } from './lofotenclay';
/** Floors that lie over the ground: where they are in each model (to its right from, to; behind its middle from, to) and heights near which one of them lies. The bots look for a floor from 1.4 m above to 0.9 m below each of these. */
type Floor = readonly [u0: number, u1: number, v0: number, v1: number, ...y: number[]];
const HOUSE: Record<string, readonly Floor[]> = {
  no_rorbu_a: [[-3.6, 3.6, -4.2, 2.9, 0.1]], no_rorbu_b: [[-4.5, 4.5, -4.7, 4.2, 0.1, 1.5, 2.8]], no_rorbu_c: [[-3.9, 3.9, -4.4, 3.9, 0.1]], no_rorbu_d: [[-4.3, 4.3, -4.5, 4.0, 0.1, 1.5, 2.75]], no_rorbu_e: [[-3.4, 3.4, -4.3, 3.8, 0.1]],
  no_naust: [[-3, 3, -4.6, 4.6, 0], [-1.6, 1.6, -10, -4.5, -0.5, -1.7]], no_kuja_a: [[-2.05, 2.05, -1.2, 1.2, 0]], no_kuja_b: [[-2.05, 2.05, -1.2, 1.2, 0]], no_kuja_c: [[-2.05, 2.05, -1.2, 1.2, 0]], no_laituri: [[-4.05, 4.05, -4.05, 4.05, 0]],
  no_lofthus: [[-6.6, 6.6, -3.4, 3.4, 1.8, 3.15]], no_fjos: [[-7.5, 7.5, -3.8, 3.8, 1.5, 2.75], [-1.9, 1.9, 3.6, 12.4, 2.6, 1.3]], no_kirkko: [[-4.3, 4.3, -10.9, 0.3, 3.25, 1.9]],
  no_hoyri: [[-22.2, 24, -4.2, 4.2, 1.0], [-6.2, 17.6, -4.1, 4.1, -1.6, -0.3, 1.0], [-16.2, 6, -4.2, 4.2, 1.0, 2.3, 3.55], [-7.3, 5, -4.2, 4.2, 4.8, 6.05]], no_landgang: [[-0.9, 0.9, -0.2, 3.7, 0.5]], no_tran: [[-12.6, 17.6, -7.8, 7.8, 0.1, 1.9, 3.8]],
};
const CELL = 8; let grid: Map<number, { x: number; z: number; c: number; s: number; y: number; f: readonly Floor[] }[]> | null = null; const key = (a: number, b: number) => (a + 200) * 512 + b + 200, kept = new Map<number, number[]>(), none: number[] = [];
export function decks(x: number, z: number): number[] {
  if (!grid) { grid = new Map(); const { things } = lofoten(); for (const t of things.items) { const f = HOUSE[t.n]; if (!f) continue; const r = Math.max(...f.map((q) => Math.hypot(Math.max(-q[0], q[1]), Math.max(-q[2], q[3])))), v = { x: t.x, z: t.z, c: Math.cos(t.yaw), s: Math.sin(t.yaw), y: t.y, f }; for (let a = Math.floor((t.x - r) / CELL); a <= Math.floor((t.x + r) / CELL); a++) for (let b = Math.floor((t.z - r) / CELL); b <= Math.floor((t.z + r) / CELL); b++) { const k = key(a, b), l = grid.get(k); if (l) l.push(v); else grid.set(k, [v]); } } }
  const l = grid.get(key(Math.floor(x / CELL), Math.floor(z / CELL))), c = tunnel, rock = x > c.lo[0] && x < c.hi[0] && z > c.lo[2] && z < c.hi[2]; if (!l && !rock) return none; const id = Math.round((x + 400) * 100) * 100000 + Math.round((z + 400) * 100), was = kept.get(id); if (was) return was; const o: number[] = [];
  for (const h of l ?? []) { const dx = x - h.x, dz = z - h.z, u = dx * h.c - dz * h.s, v = -(dx * h.s + dz * h.c); for (const [a, b, p, q, ...ys] of h.f) if (u >= a && u <= b && v >= p && v <= q) for (const y of ys) if (!o.some((w) => Math.abs(w - h.y - y) < 1)) o.push(h.y + y); }
  if (rock) for (const y of floors(c, x, z)) if (!o.some((q) => Math.abs(q - y) < 0.5)) o.push(y); kept.set(id, o); return o;
}
