import { Rng } from '../core/Rng';
import { smoothstep } from '../core/math';
import type { Land, Things } from './Land';
import type { P2 } from './shapes';
/** The farm land in both valleys: fields of sorghum, banks of earth between the plots, a lane worn deep into the yellow soil, the graves of a family, granite boulders. All of it is cover for those who go the long way round. Loaded before the Wall itself, so nothing here may ask for its measures while loading. */
/** Fields of sorghum: middle, half length and half width, turn. One can creep through them unseen, and whoever stands inside sees no more than whoever stands outside. */
export const FIELDS: readonly (readonly [number, number, number, number, number])[] = [[-91, 58, 9, 7, 0.2], [-50, 79, 10, 6, -0.35], [-53, 36.5, 8, 4.5, -0.55], [-121, -34, 8, 6, 0.1], [-66, 73, 7, 5, -0.6]];
/** Which field a place lies in: along it and across it, metres, or null. */
export const inField = (x: number, z: number, more = 0): P2 | null => { for (const [a, b, l, w, t] of FIELDS) for (const q of [1, -1]) { const X = x * q - a, Z = z * q - b, u = X * Math.cos(t) - Z * Math.sin(t), v = X * Math.sin(t) + Z * Math.cos(t); if (Math.abs(u) < l + more && Math.abs(v) < w + more) return [u, v]; } return null; };
/** The sunken lane: carts have worn it into the soft yellow earth for a thousand years, now it is deeper than a man. It leads unseen from the camp round the fields to the terraces. Beside it the ways out of it. */
export const LANE: readonly P2[][] = [[[-134, 40], [-139, 60], [-124, 76], [-100, 84], [-78, 95], [-50, 101], [-22, 97], [2, 92], [20, 87]], [[-100, 84], [-98, 74], [-101, 64]], [[-22, 97], [-24, 86], [-21, 74]]];
/** Mounds of the family graves, x and z. */
const GRAVES: readonly P2[] = [[-36.6, 83.2], [-33.2, 84.8], [-29.8, 84.4], [-35.2, 79.8], [-31.6, 80.6], [-28.2, 80.2]];
/** Earth is heaped up and dug away here, on both sides of the map alike. free: how far the next road, house or flag is. */
export function farm(land: Land, things: Things, free: (x: number, z: number) => number, wild: (x: number, z: number) => number) {
  for (const [k, l] of LANE.entries()) for (const q of [1, -1]) { const p = l.map(([x, z]) => [x * q, z * q] as [number, number]), half = k ? 0.9 : 1.15; const s = land.gully(p, k ? 1.35 : 1.8, half, 2.1); for (const c of s) land.around(c.x, c.z, half + 2, (i, d) => { if (land.surf[i] === 6) return; land.surf[i] = d < half + 0.2 ? 6 : 3; }); }
  for (const [x, z] of GRAVES) for (const q of [1, -1]) land.around(x * q, z * q, 2.4, (i, d) => { land.h[i] += 1.25 * smoothstep(2.2, 0.35, d); land.open[i] = 1; });
  /** Bank between two plots: crouching behind it one is hidden. */
  const balk = (x: number, z: number, long: number, high: number, yaw: number) => { const c = Math.cos(yaw), s = Math.sin(yaw); for (const q of [1, -1]) land.around(x * q, z * q, long + 2, (i, _d, dx, dz) => { const u = Math.abs(dx * c - dz * s), v = Math.abs(dx * s + dz * c), h = high * smoothstep(1.75, 0.45, v) * smoothstep(long, long - 1.8, u); if (h > 0.02) { land.h[i] += h; land.open[i] = Math.max(land.open[i], 0.6); } }); };
  const rock = (n: string, x: number, z: number, s: number, a: number) => { things.stone(n, x, z, s, a); things.stone(n, -x, -z, s, a + Math.PI); }, level = (x: number, z: number) => Math.hypot(land.height(x + 2, z) - land.height(x - 2, z), land.height(x, z + 2) - land.height(x, z - 2)) / 4;
  const r = new Rng(406), late: (() => void)[] = [], took: P2[] = [];
  for (let gz = -114; gz <= 114; gz += 10) for (let gx = -170; gx < 0; gx += 12) {
    const x = gx + r.range(0, 7), z = gz + r.range(-2.5, 2.5), kind = r.next(), a = r.next(), b = r.next(), c = r.next(), slope = level(x, z), d = free(x, z); if (d < 5 || inField(x, z, 3) || GRAVES.some((g) => Math.hypot(g[0] - x, g[1] - z) < 7)) continue;
    if (slope < 0.16) { const yaw = (a < 0.4 ? Math.PI / 2 : 0) + 0.35 * (b - 0.5) + 0.2; if (kind < 0.62 && d > 6.5) { balk(x, z, Math.min(4 + 3.5 * c, d - 1.5), 0.85 + 0.2 * b, yaw); took.push([x, z]); } else if (kind < 0.86) late.push(() => { rock('rockC', x, z, 0.7 + 0.35 * a, b * 6.28); rock('rockA', x + 1.7 * Math.cos(c * 6.28), z + 1.7 * Math.sin(c * 6.28), 0.8 + 0.5 * b, a * 6.28); rock('rockB', x - 1.3 * Math.sin(c * 6.28), z + 1.9 * Math.cos(c * 6.28), 1, c * 6.28); }); }
    else if (slope < 0.62 && kind < 0.34 + 0.3 * wild(x, z)) late.push(() => { rock('rockC', x, z, 0.75 + 0.55 * a, b * 6.28); if (c > 0.4) rock('rockA', x + 1.9, z + 1.2 * (a - 0.5), 0.8 + 0.6 * c, a * 6.28); if (c < 0.7) rock('rockC', x - 2.3 * b, z + 2.4, 0.5 + 0.3 * c, c * 6.28); });
  }
  return () => { for (const f of late) f(); };
}
