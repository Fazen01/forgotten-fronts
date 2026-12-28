import { shanghai } from './shanghai';
/** Floors that lie over the ground: where they are in each model (to its right from, to; behind its middle from, to) and heights near which one of them lies. The bots look for a floor from 1.4 m above to 0.9 m below each of these. */
type Floor = readonly [u0: number, u1: number, v0: number, v1: number, ...y: number[]];
/** A shop: its upper floor, and the stairs along its west wall. */
const shop = (w: number): readonly Floor[] => [[-w / 2, w / 2, -6, 6, 4], [-w / 2, -w / 2 + 1.7, -2.4, 3.5, 1.7, 2.8]];
/** A house in the lanes: rooms upstairs round the yard, the roof terrace over the kitchen. */
const home = (stairs: boolean): readonly Floor[] => [[-5.2, 5.2, -6.2, 6.2, 3.45], ...(stairs ? ([[-5.1, -3.3, -3.4, 1.1, 1.6, 2.7]] as Floor[]) : [])];
const HOUSE: Record<string, readonly Floor[]> = {
  sk_tee: shop(10), sk_laake: shop(8), sk_silkki: shop(9), sk_ravintola: shop(11), sk_kuva: shop(8), sk_kirja: shop(8), lo_iso: home(true), lo_iso2: home(true), lo_pari: home(false), lo_pari2: home(false),
  /* warehouse: two upper floors, the stairs in its corner, the iron ones outside */ sh_varasto: [[-18, 18, -12, 12, 5.4, 9.7], [12.4, 18, 4.6, 12, 2.2, 3.3, 4.4, 6.5, 7.6, 8.7], [18, 21.4, -7.2, 4, 1.1, 2.2, 3.3, 4.4, 5.4, 6.5, 7.6, 8.7, 9.7]],
  /* cinema: rooms over the foyer, the balcony, two flights of stairs, the stage */ sh_teatteri: [[-12, 12, -15, -0.2, 4.6], [-12, -9.6, -14, -7, 1.6, 2.7, 3.7], [9.6, 12, -14, -7, 1.6, 2.7, 3.7], [-8.6, 8.6, 7, 15, 1.4]],
  sh_hotelli: [[-12, 12, -13, 13, 4.9], [-4.9, -0.9, 3.2, 9.2, 1.6, 2.7, 3.8], [12, 13.8, -6.2, 2.6, 1.1, 2.2, 3.3, 4.4]], sh_varikko: [[-23, 23, -14.5, 14.5, 0.3], [-23, 23, -14.5, -5.4, 4], [-5, 1, -7.2, -5.2, 1.6, 2.7], [23, 24.8, -14.2, -6, 1.1, 2.2, 3.2]],
  sh_teetupa: [[-5, 5, -5, 5, 0.6, 4], [1.4, 2.9, -2.6, 2.3, 1.8, 2.9]], sh_mutka: [[-7.2, 7.2, -2.9, 2.9, 0.55]],
};
const CELL = 8; let grid: Map<number, { x: number; z: number; c: number; s: number; y: number; f: readonly Floor[] }[]> | null = null; const key = (a: number, b: number) => (a + 200) * 512 + b + 200, kept = new Map<number, number[]>(), none: number[] = [];
export function decks(x: number, z: number): number[] {
  if (!grid) { grid = new Map(); const { things, town } = shanghai(); for (const t of things) { const f = HOUSE[t.n]; if (!f) continue; const r = Math.max(...f.map((q) => Math.hypot(Math.max(-q[0], q[1]), Math.max(-q[2], q[3])))), v = { x: t.x, z: t.z, c: Math.cos(t.yaw), s: Math.sin(t.yaw), y: t.y ?? town.hf.height(t.x, t.z), f }; for (let a = Math.floor((t.x - r) / CELL); a <= Math.floor((t.x + r) / CELL); a++) for (let b = Math.floor((t.z - r) / CELL); b <= Math.floor((t.z + r) / CELL); b++) { const k = key(a, b), l = grid.get(k); if (l) l.push(v); else grid.set(k, [v]); } } }
  const l = grid.get(key(Math.floor(x / CELL), Math.floor(z / CELL))); if (!l) return none; const id = Math.round((x + 400) * 100) * 100000 + Math.round((z + 400) * 100), was = kept.get(id); if (was) return was; const o: number[] = [];
  for (const h of l) { const dx = x - h.x, dz = z - h.z, u = dx * h.c - dz * h.s, v = -(dx * h.s + dz * h.c); for (const [a, b, e, d, ...ys] of h.f) if (u >= a && u <= b && v >= e && v <= d) for (const y of ys) if (!o.some((q) => Math.abs(q - h.y - y) < 1)) o.push(h.y + y); }
  kept.set(id, o); return o;
}
