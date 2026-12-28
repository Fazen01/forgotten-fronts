import { veerdam } from './veerdam';
/** Floors that lie over the ground: where they are in each model (to its right from, to; behind its middle from, to) and heights near which one of them lies. The bots look for a floor from 1.4 m above to 0.9 m below each of these. */
type Floor = readonly [u0: number, u1: number, v0: number, v1: number, ...y: number[]];
/** A shop: its upper floor, and the stairs along its west wall. */
const shop = (w: number): readonly Floor[] => [[-w / 2, w / 2, -6, 6, 3.7], [-w / 2, -w / 2 + 1.8, -2.6, 3.6, 1.5, 2.6]];
const HOUSE: Record<string, readonly Floor[]> = {
  hl_kahvila: shop(9), hl_leipomo: shop(7.6), hl_porvari: shop(8.4),
  /* weigh house: the room above and the stair outside */ hl_waag: [[-4.4, 4.4, -4, 4, 3.9], [-4.2, -2.5, 4.4, 5.7, 3.9], [-2.7, 3.6, 4.4, 5.7, 1.2, 2.3, 3.4]],
  /* mill: the floor of the stones, the gallery round it, the stair */ hl_mylly: [[-7.7, 7.7, -7.7, 7.7, 4.7], [-3.4, -2.1, -2.7, 2.8, 1.3, 2.4, 3.5]],
  /* kiln: the floor of the stokers on top, a stair at each end */ hl_uuni: [[-18, 18, -7.5, 7.5, 4.2], [18, 19.5, -7.9, -0.1, 1.1, 2.2, 3.3, 4.2], [-19.5, -18, 0.1, 7.9, 1.1, 2.2, 3.3, 4.2]],
  hl_hoeve: [[-3.3, 3.3, 7.6, 13.7, 3.1], [1.8, 3.0, 3.5, 7.8, 1.3, 2.4]], hl_kaarisilta: [[-8, 8, -2.4, 2.4, 1.2]], hl_sulku: [[-4.6, 4.6, -3.6, 3.6, 4]], hl_terassilta: [[-24, 24, -3.3, 3.3, -0.1]],
};
const CELL = 8; let grid: Map<number, { x: number; z: number; c: number; s: number; y: number; t: number; f: readonly Floor[] }[]> | null = null; const key = (a: number, b: number) => (a + 200) * 512 + b + 200, kept = new Map<number, number[]>(), none: number[] = [];
export function decks(x: number, z: number): number[] {
  if (!grid) { grid = new Map(); for (const t of veerdam().things.items) { const f = HOUSE[t.n]; if (!f) continue; const r = Math.max(...f.map((q) => Math.hypot(Math.max(-q[0], q[1]), Math.max(-q[2], q[3])))), v = { x: t.x, z: t.z, c: Math.cos(t.yaw), s: Math.sin(t.yaw), y: t.y, t: Math.tan(t.pitch), f }; for (let a = Math.floor((t.x - r) / CELL); a <= Math.floor((t.x + r) / CELL); a++) for (let b = Math.floor((t.z - r) / CELL); b <= Math.floor((t.z + r) / CELL); b++) { const k = key(a, b), l = grid.get(k); if (l) l.push(v); else grid.set(k, [v]); } } }
  const l = grid.get(key(Math.floor(x / CELL), Math.floor(z / CELL))); if (!l) return none; const id = Math.round((x + 400) * 100) * 100000 + Math.round((z + 400) * 100), was = kept.get(id); if (was) return was; const o: number[] = [];
  for (const h of l) { const dx = x - h.x, dz = z - h.z, u = dx * h.c - dz * h.s, v = -(dx * h.s + dz * h.c); for (const [a, b, e, d, ...ys] of h.f) if (u >= a && u <= b && v >= e && v <= d) for (const y of ys) if (!o.some((q) => Math.abs(q - h.y - y) < 1)) o.push(h.y + y + u * h.t); }
  kept.set(id, o); return o;
}
