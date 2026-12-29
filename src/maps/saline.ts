import { Rng } from '../core/Rng';
import { clamp01, lerp, smoothstep } from '../core/math';
import { DRY, type SurfaceId } from '../physics/Heightfield';
import { floorsOf, type Floors } from './floors';
import floors from './saline_floors.json';
import { Land, Things, noise } from './Land';
import { dress } from './salinedress';
import { BASES, FLAGS, HILL, HOUSES, INSIDE, PUMPHOUSE, RIVER, TOP, WALLS, WINDPUMP, at, long, type Wall, type XZ } from './salineplan';
export * from './salineplan';
/** The thorn walls: the ground and everything on it. The shape is decided in salineplan.ts, what stands there in salinedress.ts. The Americans come from the west, the Germans from the east. Made up: many German spa towns have such walls, but no building here is a copy. */
export const SIZE = 640, WATER = -1.35;
/** Floors that lie over the ground. Written by tests/saline_floors.test.ts. */ export const decks = floorsOf(floors as Floors);
/** Craters: x, z, radius, depth. */
export const CRATERS: [number, number, number, number][] = [
  [-62, -12, 2.4, 0.95], [-30, 4, 2.2, 0.9], [-14, 30, 2.3, 0.95], [-54, 44, 2.0, 0.8], [-22, -6, 1.8, 0.7], [-66, 14, 2.0, 0.8], [-36, 70, 2.2, 0.85], [22, 2, 2.4, 0.95], [20, 26, 2.2, 0.9], [62, -18, 2.4, 0.95], [40, -8, 2.0, 0.8], [72, 26, 2.1, 0.85], [66, 70, 2.2, 0.85],
  [-110, 6, 2.3, 0.9], [-104, 62, 2.2, 0.85], [-148, 6, 2.0, 0.8], [-140, 58, 2.0, 0.8], [112, 22, 2.3, 0.9], [110, 66, 2.2, 0.85], [150, -16, 2.0, 0.8], [146, 62, 2.0, 0.8], [-18, -60, 2.0, 0.8], [8, -50, 2.2, 0.85], [14, -80, 1.9, 0.7], [54, -79.5, 1.9, 0.7], [-112, -48, 2.0, 0.8], [106, -48, 2.0, 0.8],
];
/** How far from a wall: metres along it from its northern end and across. */
export const off = (w: Wall, x: number, z: number): XZ => { const c = Math.cos(w.yaw), s = Math.sin(w.yaw), a = x - w.x, b = z - w.z; return [a * s + b * c, a * c - b * s]; };
/** Close to one of the three walls (or on a stair beside it)? */
export const nearWall = (x: number, z: number, pad = 0) => WALLS.some((w) => { const [l, a] = off(w, x, z); return l > -1 - pad && l < long(w) + 1 + pad && Math.abs(a) < 5.8 + pad; });
/** The paths of gravel: middle line, half width. */
export const PATHS: readonly (readonly [number, ...XZ[]])[] = [
  [1.7, [-196, 8], [-164, 4], [-140, -8], [-112, -20], at(WALLS[0], 28, -5)], [1.4, at(WALLS[0], 28, 5), [-72, -32], [-62, -34]], [1.4, [-31, -32], [-18, -20], at(WALLS[1], 28, -5)], [1.4, at(WALLS[1], 28, 5), [16, -24], [24, -42], [32, -56]], [1.4, [32, -56], [64, -48], at(WALLS[2], 20, -5)], [1.5, at(WALLS[2], 20, 5), [112, -30], [130, -20], [160, -8], [196, -4]],
  [1.6, [-150, 2], [-128, 34], [-100, 52], [-75, 56], [-40, 52], [-16, 66], [2, 69]], [1.6, [12, 69], [30, 64], [46, 52], [66, 56], [88, 50], [112, 40], [132, 30], [164, 6]], [1.3, at(WALLS[0], 76, 5), [-60, 22], [-34, 16], [-10, 13]], [1.3, [10, 12], [34, 8], [60, 2], at(WALLS[2], 52, -5)], [1.3, at(WALLS[2], 52, 5), [108, 0], [118, 4]], [1.3, [-128, -36], [-124, -60], [-108, -84], [-100, -102]], [1.3, [126, -26], [124, -60], [110, -84], [104, -102]], [1.3, [32, -56], [32, -80], [32, -95]], [1.2, [-46, -52], [-38, -76], [-42, -102]],
];
const RIVERWALK: readonly XZ[] = [[-206, 80], [-150, 82], [-100, 84], [-40, 85], [20, 84], [80, 85], [150, 82], [206, 80]];
export const dist = (l: readonly XZ[], x: number, z: number) => { let d = 1e9; for (let q = 0; q + 1 < l.length; q++) { const [a, b] = l[q], [c, e] = l[q + 1], L = (c - a) ** 2 + (e - b) ** 2, u = clamp01(((x - a) * (c - a) + (z - b) * (e - b)) / L); d = Math.min(d, Math.hypot(x - a - u * (c - a), z - b - u * (e - b))); } return d; };
/** Nearest gravel path: how far outside it. */ export const path = (x: number, z: number) => Math.min(...PATHS.map(([w, ...l]) => dist(l, x, z) - w), dist(RIVERWALK, x, z) - 1.9);
/** The land without anything on it. */
export function lie(x: number, z: number) {
  const out = smoothstep(150, 210, Math.abs(x)), j = 1.5 * noise(x / 23, 3, 1), t = clamp01((HILL.foot + j - z) / (HILL.foot - HILL.top)), up = TOP * (0.35 * t + 0.65 * smoothstep(0, 1, t)), back = Math.max(0, -134 - z) * 0.4, bank = -2.6 * smoothstep(RIVER.bank - 1.5, RIVER.water + 2, z) + 2.6 * smoothstep(RIVER.water + 12, RIVER.water + 20, z) + (15 + 5 * noise(x / 46, 9, 5)) * smoothstep(RIVER.water + 22, RIVER.water + 88, z); /* wooded hills on the other side of the river */
  const ends = (7 + 4 * noise(z / 40, 11, 6)) * smoothstep(212, 262, Math.abs(x)); return up + back + bank + ends * (1 - t) + (0.10 + 0.7 * out) * noise(x / 31, z / 31, 2) * (1 - t) + 0.05 * noise(x / 6, z / 6, 3) + 0.02 * noise(x / 2.7, z / 2.7, 4);
}
export interface Works { land: Land; things: Things }
let made: Works | null = null;
export function saline(): Works {
  if (made) return made; const land = new Land(SIZE, true); land.tide = new Float32Array(land.n * land.n).fill(DRY);
  land.each((x, z, i) => { land.h[i] = lie(x, z); if (z > RIVER.bank - 2) land.tide![i] = WATER; });
  /* level ground under walls, houses, stairs */
  land.each((x, z, i) => { for (const w of WALLS) { const [l, a] = off(w, x, z), e = Math.max(-15 - l, l - long(w) - 14, Math.abs(a) - 8, 0); if (e < 6 && z > HILL.foot - 4) land.h[i] = lerp(0, land.h[i], smoothstep(0, 6, e)); } });
  for (const [, x, z, , r] of HOUSES) land.pad(x, z, r, 0, 0.45);
  /* what the ground is made of */ land.each((x, z, i) => { const n = noise(x / 6, z / 6, 11), g = noise(x / 2.3, z / 2.3, 12), p = path(x, z) + 0.25 * g, dz = Math.abs(land.height(x, z + 1) - land.height(x, z - 1)) / 2; let s: SurfaceId;
    if (land.h[i] < WATER + 0.12) s = 9; else if (z < HILL.street + 3.6 + 0.4 * n && z > HILL.street - 3.6 + 0.4 * n) s = 17; else if (p < 0) s = 17; else if (nearWall(x, z, 0.4 + 0.5 * g)) s = 6; else if (z > RIVER.bank - 1 || dz > 0.32) s = 14; else if (Math.hypot(x - 46, z - 46) < 32 + 5 * n && x > 14) s = n + 0.4 * g > 0.25 ? 5 : 6; else if (x > 104 && Math.abs(z - 14) < 62 + 8 * n) s = n + 0.4 * g > 0.1 ? 5 : 6; else s = n > 0.45 ? 10 : 5; land.surf[i] = s; });
  for (const [m, x, z, yaw, r] of [...HOUSES, ['', WINDPUMP[0], WINDPUMP[1], WINDPUMP[2], 8], ['', PUMPHOUSE[0], PUMPHOUSE[1], PUMPHOUSE[2], 8]] as [string, number, number, number, number][]) { const [a, b] = INSIDE[m] ?? [5.2, 5.6], c = Math.cos(yaw), s = Math.sin(yaw); land.around(x, z, r + 4, (i, _d, dx, dz) => { if (Math.abs(dx * c - dz * s) < a && Math.abs(dx * s + dz * c) < b) land.surf[i] = 17; }); }
  /* worn ground at the flags and the camps */ for (const [x, z, r] of [...FLAGS.map((f) => [f.x, f.z, 6] as const), ...Object.values(BASES).map((b) => [b.x, b.z, 9] as const)]) land.around(x, z, r + 2, (i, d) => { if (d < r + 1.6 * noise(i % 641 / 4, i / 2600, 13) && land.surf[i] !== 17) land.surf[i] = 6; });
  for (const [x, z, r, d] of CRATERS) if (!nearWall(x, z, r + 1.5) && path(x, z) > r + 0.3) land.crater(x, z, r, d);
  const things = new Things(land, new Rng(45)); dress(things, land); return (made = { land, things });
}

