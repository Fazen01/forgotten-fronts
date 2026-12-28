import { burma } from './burma';
import { temples } from './burmaclay';
import { floors } from './clay';
/** Floors that lie over the ground: where they are in each model (to its right from, to; behind its middle from, to) and heights near which one of them lies. The bots look for a floor from 1.4 m above to 0.9 m below each of these. */
type Floor = readonly [u0: number, u1: number, v0: number, v1: number, ...y: number[]];
const HOUSE: Record<string, readonly Floor[]> = {
  b_pagoda: [[-12.6, 12.6, -11, 11, 4.26], [-12.7, -11, -11.2, 11.2, 2.0], [11, 12.7, -11.2, 11.2, 2.0]], b_luostari: [[-16.8, 16.8, -11.4, 11.4, 2.3]], b_makuu: [[-8.8, 8.8, -7.3, 7.3, 1.8]], b_mylly: [[-12.6, 12.6, 0.9, 6.3, 3.65], [-13, -3.6, 4.4, 6.3, 1.7]],
  b_talo_a: [[-4.3, 4.3, -4.8, 2.9, 1.7]], b_talo_b: [[-3, 3, -3.8, 2.5, 1.7]], b_talo_c: [[-4.4, 4.4, -4.8, 3, 1.7]], b_talo_d: [[-5.4, 5.4, -5.8, 3.6, 1.7]], b_lankku_a: [[-2.1, 2.1, -1, 1, 1.6]], b_lankku_b: [[-2.1, 2.1, -1, 1, 1.6]], b_tasku: [[-3, 3, -3, 3, 1.6]], b_vesiportaat: [[-0.8, 0.8, -3.6, 0, 1.2, -0.6]],
  b_silta_a: [[-3.1, 3.1, -1.2, 1.2, 0]], b_silta_b: [[-3.1, 3.1, -1.2, 1.2, 0]], b_silta_c: [[-3.1, 3.1, -1.2, 1.2, 0]], b_siltatupa: [[-3.6, 3.6, -3, 3, 0]], b_siltaaskel: [[-1.1, 1.1, -1.6, 0, 0]], b_siltaportaat: [[-1.1, 1.1, -3.4, 0, 0, -1.6]], b_saareke: [[-4, 4, -4, 4, 0.8]],
};
const CELL = 8; let grid: Map<number, { x: number; z: number; c: number; s: number; y: number; f: readonly Floor[] }[]> | null = null; const key = (a: number, b: number) => (a + 200) * 512 + b + 200, kept = new Map<number, number[]>(), none: number[] = [];
export function decks(x: number, z: number): number[] {
  if (!grid) { grid = new Map(); const { things } = burma(); for (const t of things.items) { const f = HOUSE[t.n]; if (!f) continue; const r = Math.max(...f.map((q) => Math.hypot(Math.max(-q[0], q[1]), Math.max(-q[2], q[3])))), v = { x: t.x, z: t.z, c: Math.cos(t.yaw), s: Math.sin(t.yaw), y: t.y, f }; for (let a = Math.floor((t.x - r) / CELL); a <= Math.floor((t.x + r) / CELL); a++) for (let b = Math.floor((t.z - r) / CELL); b <= Math.floor((t.z + r) / CELL); b++) { const k = key(a, b), l = grid.get(k); if (l) l.push(v); else grid.set(k, [v]); } } }
  const l = grid.get(key(Math.floor(x / CELL), Math.floor(z / CELL))), clays = temples.filter((c) => x > c.lo[0] && x < c.hi[0] && z > c.lo[2] && z < c.hi[2]); if (!l && !clays.length) return none; const id = Math.round((x + 400) * 100) * 100000 + Math.round((z + 400) * 100), was = kept.get(id); if (was) return was; const o: number[] = [];
  for (const h of l ?? []) { const dx = x - h.x, dz = z - h.z, u = dx * h.c - dz * h.s, v = -(dx * h.s + dz * h.c); for (const [a, b, c, d, ...ys] of h.f) if (u >= a && u <= b && v >= c && v <= d) for (const y of ys) if (!o.some((q) => Math.abs(q - h.y - y) < 1)) o.push(h.y + y); }
  for (const c of clays) for (const y of floors(c, x, z)) if (!o.some((q) => Math.abs(q - y) < 0.5)) o.push(y); kept.set(id, o); return o;
}
