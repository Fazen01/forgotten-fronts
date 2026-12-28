import type { Things } from './Land';
import { BAY, QUAY, RISERS, fromBay, level, toBay } from './rodosplan';
import type { P2 } from './shapes';
/** The white town: four rows of houses in half circles round the bay, each one storey above the other. A house has its front door on the lane below and its back door on the lane above. */
const FRONT = 8.6, RAD = Math.PI / 180;
/** How wide every house is; s = stairs between two houses, f = a narrow filler. */
export const WIDE: Record<string, number> = { r_talo_a: 8.4, r_talo_b: 7.4, r_talo_c: 9, talo_ga: 8.4, talo_gb: 7.4, holvit: 17.4, kahvio: 8.4 };
type Step = 's' | 'f' | string;
/** The rows from west to east: where each begins (degrees from north, + = east) and what follows. */
export const ROWS: readonly { ring: number; from: number; list: readonly Step[] }[] = [
  { ring: 0, from: -70.6, list: ['s', 'r_talo_c@rose', 'f', 'r_talo_b', 's', 'holvit', 's', 'r_talo_a', 'f', 'r_talo_c', 's', 'r_talo_b@green', 'f', 'r_talo_a', 's', 'r_talo_c@sky', 'f', 'r_talo_b', 's', 'talo_ga', 'f', 'r_talo_a@green', 's', 'talo_gb'] },
  { ring: 1, from: -54, list: ['talo_ga', 'f', 'r_talo_b', 's', 'r_talo_a', 'f', 'talo_gb@green', 's', 'r_talo_c@sky', 'f', 'r_talo_a', 's', 'r_talo_b@green', 'f', 'talo_ga', 's', 'r_talo_a@green', 's', 'r_talo_c@rose', 'f', 'r_talo_b', 's', 'r_talo_a', 'f', 'talo_ga@green'] },
  { ring: 2, from: -31, list: ['talo_gb', 'f', 'r_talo_a@green', 's', 'r_talo_c', 'f', 'r_talo_b', 's', 'talo_ga', 'f', 'r_talo_a', 's', 'kahvio'] },
  { ring: 3, from: -12, list: ['talo_ga', 'f', 'r_talo_b', 's', 'r_talo_a', 'f', 'talo_gb@green', 's', 'r_talo_c@sky', 's', 'talo_ga@green', 'f', 'r_talo_b@green'] },
];
export interface Spot { n: string; ring: number; a: number; r: number; from: number; to: number }
/** Every house, stairs and filler with its place. */
export const SPOTS: readonly Spot[] = (() => {
  const o: Spot[] = []; for (const { ring, from, list } of ROWS) { const R = RISERS[ring].r, rf = R - FRONT; let a = from; for (const n of list) { const w = WIDE[n.split('@')[0]], wide = n === 's' ? 2.7 : 0.5, d = (w ? 2 * Math.atan(w / 2 / rf) : wide / Math.hypot(rf, 4.2)) / RAD; o.push({ n: n === 's' ? 'portaat_' + (ring + 1) : n === 'f' ? 'kiila_' + (ring + 1) : n, ring, a: a + d / 2, r: w ? R - 4.4 : R, from: a, to: a + d }); a += d; } } return o;
})();
/** The two open stairs from the square up to the lane behind it. */
export const OPEN = [{ ring: 2, a: 18.6 }, { ring: 2, a: 34.2 }] as const;
/** All stairs, those between the houses and the two open ones. */
const STAIRS = [...SPOTS.filter((s) => s.n.startsWith('portaat')), ...OPEN];
/** Where one walks on something that stands on the ground: the steps between two lanes and the outer edge of each lane. Heights, for the soldiers' map of the ways. */
export function lanes(x: number, z: number): number[] {
  const [r, a] = toBay(x, z); if (r < 58 || r > 108 || a < -92 || a > 84) return []; for (let k = 0; k < RISERS.length; k++) { const q = RISERS[k], v = r - q.r; if (a < q.from - 1 || a > q.to + 1) continue; if (v >= -0.35 && v < 2.6) return [level(k + 1)]; if (v < -7.2 || v > 0) continue;
    for (const s of STAIRS) if (s.ring === k && Math.abs(a - s.a) < 4) { const d = (a - s.a) * RAD, w = r * Math.cos(d) - q.r; if (Math.abs(r * Math.sin(d)) < 1.7 + 0.05 * (w + 7) && w > -7.1) return [level(k + 1) - (level(k + 1) - level(k)) * Math.max(0, (-0.3 - w) / 6.8)]; } } return [];
}
export const CUSTOMS = { a: -78.4, r: 61.6 } as const, CHURCH = { a: 42.4, r: 86.7 } as const;
/** The two moles: from, to; the wall is on the side of the open sea. */
export const MOLES: readonly { a: P2; b: P2; harbour: 1 | -1 }[] = [{ a: [-76.6, 111.6], b: [-51.4, 121.4], harbour: 1 }, { a: [16.6, 112], b: [0.6, 120.4], harbour: -1 }];
export function town(things: Things) {
  const at = (n: string, r: number, a: number, y: number, turn = 0) => { const [x, z] = fromBay(r, a); things.add(n, x, z, -a * RAD + turn, { y }); };
  // the quay, with stairs into the water at four places, and its straight ends
  for (let i = 0; i < 12; i++) at(i % 3 === 1 ? 'ranta_p' : 'ranta_a', BAY.r, -82.5 + 15 * i, QUAY); for (const s of [-1, 1]) for (const z of [103, 109]) things.add('ranta_s', BAY.x + s * BAY.r, z, -s * Math.PI / 2, { y: QUAY });
  for (const { a, b, harbour } of MOLES) { const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz), k = Math.floor(l / 6), nx = (dz / l) * harbour, nz = (-dx / l) * harbour, yaw = Math.atan2(nx, nz); for (let i = 0; i < k; i++) { const t = 6 * i + 3; things.add('aallonmurtaja', a[0] + (dx / l) * t, a[1] + (dz / l) * t, yaw, { y: QUAY }); } if (harbour > 0) things.add('karki', a[0] + (dx / l) * (6 * k + 1.6) - nx * 2.2, a[1] + (dz / l) * (6 * k + 1.6) - nz * 2.2, 0, { y: QUAY }); }
  // the terrace walls with the lanes on them
  const DEG = [10, 9, 7.5, 7.5]; RISERS.forEach((q, k) => { const n = Math.round((q.to - q.from) / DEG[k]); for (let i = 0; i < n; i++) at('kaari_' + (k + 1), q.r, q.from + DEG[k] * (i + 0.5), level(k + 1)); });
  for (const s of SPOTS) at(s.n, s.r, s.a, level(s.ring) + (s.r === RISERS[s.ring].r ? level(1) - level(0) : 0)); for (const o of OPEN) { at('portaat_3', RISERS[o.ring].r, o.a, level(o.ring + 1)); for (const d of [-1, 1]) at('poski', RISERS[o.ring].r, o.a + d * 1.42, level(o.ring + 1)); }
  at('tulli_r', CUSTOMS.r, CUSTOMS.a, level(0)); at('kirkko_r', CHURCH.r, CHURCH.a, level(2), -Math.PI / 2);
  // low walls along every edge where nothing stands
  RISERS.forEach((q, k) => { const w = 2.4 / q.r / RAD, taken: [number, number][] = [...SPOTS.filter((s) => s.ring === k).map((s): [number, number] => [s.from, s.to]), ...OPEN.filter((o) => o.ring === k).map((o): [number, number] => [o.a - 1.35, o.a + 1.35])]; if (k === 0) taken.push([CUSTOMS.a - 6.2, CUSTOMS.a + 6.2]); if (k === 2) taken.push([CHURCH.a - 4.2, CHURCH.a + 4.2]); taken.push([-99, q.from], [q.to, 99]); taken.sort((a, b) => a[0] - b[0]);
    for (let i = 0; i + 1 < taken.length; i++) { const a = Math.max(...taken.slice(0, i + 1).map((t) => t[1])), b = taken[i + 1][0], n = Math.floor((b - a) / w + 0.02); for (let j = 0; j < n; j++) at('reuna_a', q.r + 0.0, a + ((b - a) * (j + 0.5)) / n, level(k + 1) + 0.02); if (!n && b - a > w * 0.5) at('reuna_b', q.r, (a + b) / 2, level(k + 1) + 0.02); } });
}
