import { Rng } from '../core/Rng';
import { clamp, lerp, smoothstep } from '../core/math';
import { DRY, type SurfaceId } from '../physics/Heightfield';
import { floorsOf, type Floors } from './floors';
import floors from './suosaaret_floors.json';
import { Land, Things, noise, type Mark, type Pt } from './Land';
import { dress } from './suosaaretdress';
import { BANKS, BASES, BOARDS, BROOK, CREST, DITCHES, HOUSES, ISLES, LEVEL, PIT, POOLS, RIB, ROAD, TRAM, type Isle } from './suosaaretplan';
export * from './suosaaretplan';
/** Islands in the bog: the ground and everything on it. Where islands, ways and water lie is decided in suosaaretplan.ts. The Finns come from the west, the Red Army from the east. Made up after the wilderness of Ilomantsi, where two divisions were surrounded in August 1944; no real place. */
export const SIZE = 640, N = Math.PI, S = 0, E = Math.PI / 2, W = -Math.PI / 2;
/** Floors that lie over the ground. Written by tests/suosaaret_floors.test.ts. */ export const decks = floorsOf(floors as Floors);
/** Metres inside the shore of an island (positive) or out in the bog (negative). */
export const inland = (i: Isle, x: number, z: number) => { const c = Math.cos(i.t ?? 0), s = Math.sin(i.t ?? 0), u = (x - i.x) * c - (z - i.z) * s, v = (x - i.x) * s + (z - i.z) * c; return (1 - Math.hypot(u / i.a, v / i.b)) * Math.min(i.a, i.b) + 2.2 * noise(x / 10, z / 10, 41); };
/** Distance to a line of points, and how far along it. */
const to = (pts: readonly (readonly number[])[], x: number, z: number) => { let d = 1e9, k = 0, f = 0; for (let q = 0; q + 1 < pts.length; q++) { const [a, b] = pts[q], [c, e] = pts[q + 1], l = (c - a) ** 2 + (e - b) ** 2, t = clamp(((x - a) * (c - a) + (z - b) * (e - b)) / l, 0, 1), g = Math.hypot(x - a - t * (c - a), z - b - t * (e - b)); if (g < d) { d = g; k = q; f = t; } } return { d, k, f }; };
/** Dry land at the two ends of the map and beyond its edges: 0 = bog, 1 = forest floor. */
export const mainland = (x: number, z: number) => { const m = 5 * noise(x / 19, z / 19, 42); return Math.max(smoothstep(160, 173, Math.abs(x) + m), smoothstep(146, 160, Math.abs(z) + m)); };
/** The ridges of moss: 0 = hollow, 1 = top. They run from north to south in long bows, and are broken here and there. */
export function rib(x: number, z: number) {
  const u = x + 9 * noise(x / 60, z / 34, 43) + 3.4 * Math.sin(z / 17 + (x > 0 ? 1 : 0)), q = Math.abs(((((u / RIB) % 1) + 1) % 1) - 0.5) * RIB, gap = smoothstep(-0.62, -0.34, noise(x / 12, z / 9, 44)); return smoothstep(2.5, 0.7, q) * gap;
}
/** The bog and its islands without anything that men have made. */
export function lie(x: number, z: number) {
  const main = mainland(x, z), wet = noise(x / 15, z / 15, 45), r = rib(x, z); let y = 0.13 + 0.1 * noise(x / 13, z / 13, 46) + 0.05 * noise(x / 3.3, z / 3.3, 47) + (lerp(0.87, 0.95, smoothstep(-20, 20, x)) + 0.4 * smoothstep(-0.25, 0.25, noise(x / 19, z / 19, 57))) * r - 0.34 * smoothstep(0.05, 0.42, wet) * (1 - r);
  for (const i of ISLES) { const d = inland(i, x, z), k = smoothstep(-(i.soft ?? 5), i.soft ?? 5, d); if (k > 0) y = lerp(y, i.h + 0.4 * noise(x / 11, z / 11, 48) + 0.1 * noise(x / 4, z / 4, 49), k); }
  /* the ridge of sand */ { const { d, k, f } = to(CREST, x, z), h = lerp(CREST[k][2], CREST[k + 1][2], f); if (d < 24) y = Math.max(y, lerp(y, h + 0.25 * noise(x / 6, z / 6, 50), smoothstep(18.5, 2.2, d))); }
  /* the mound of the tar pit */ { const d = Math.hypot(x - PIT.x, z - PIT.z); if (d < PIT.foot + 4) { const up = lerp(PIT.high, 1.2, smoothstep(PIT.rim + 0.4, PIT.foot + 2, d)), inn = lerp(PIT.low, PIT.high, smoothstep(PIT.bowl, PIT.rim - 0.4, d)); y = Math.max(y, Math.min(up, inn) + 0.08 * noise(x / 3, z / 3, 51)); if (d < PIT.rim) y = inn; } }
  const bank = Math.abs(x) > 158 ? Math.max(...BANKS.map((b) => smoothstep(6.2, 1, to(b, x, z).d))) : 0; return lerp(y, 2.4 + 0.7 * noise(x / 24, z / 24, 52) + 0.2 * noise(x / 7, z / 7, 53), main) + (x > 0 ? 3.9 : 2.9) * bank;
}
/** Craters: x, z, radius, depth. Those in the bog are full of water. */
export const CRATERS: [number, number, number, number][] = [
  [-66, -46, 2.3, 0.9], [-46, -52, 2.5, 1], [-40, -8, 2.2, 0.9], [-30, -66, 2.4, 0.95], [-124, 12, 2.2, 0.9], [-86, -92, 2.3, 0.9], [-8, 30, 2.4, 0.95], [-36, 90, 2.1, 0.85], [-134, 78, 2.2, 0.9], [-150, -44, 2.3, 0.9],
  [66, -46, 2.4, 0.95], [46, -58, 2.3, 0.9], [42, -4, 2.2, 0.9], [30, -70, 2.4, 0.95], [126, 34, 2.2, 0.9], [86, -98, 2.3, 0.9], [12, 24, 2.2, 0.9], [34, 100, 2.1, 0.85], [134, 80, 2.2, 0.9], [150, -48, 2.3, 0.9], [70, 6, 2.2, 0.85], [-70, 2, 2.2, 0.85],
  [-30, 66, 2.2, 0.9], [-93, 63, 2.0, 0.8], [-128, -58, 2.2, 0.85], [131, -83, 2.2, 0.9], [92, -40, 2.1, 0.8], [20, -40, 1.9, 0.75], [-29, -30, 1.9, 0.75],
];
/** Trenches on the sand ridge: one along the slope that looks west, one across the southern hill, and ways back to the dugouts. */
export const TRENCH: [number, number][][] = [[[108, -90], [105, -82], [107.5, -72], [104.5, -62], [106.5, -52], [105.6, -44]], [[107.5, -72], [114, -70.5], [120, -72]], [[106.5, -52], [113, -53], [119.5, -50]], [[101.5, -18], [100.4, -10], [102.6, -2]], [[101.5, -18], [108, -14.4], [114.5, -15.6]]];
/** The middle of the brook at every metre. */ let line: Mark[] = [];
export const byBrook = (x: number, z: number) => { let d = 1e9; for (const m of line) d = Math.min(d, Math.hypot(m.x - x, m.z - z)); return d; };
/** Which way the water runs. */
export function flow(x: number, z: number): [number, number] { let d = 1e9, k = 0; for (let i = 1; i < line.length; i += 2) { const e = (line[i].x - x) ** 2 + (line[i].z - z) ** 2; if (e < d) { d = e; k = i; } } if (d > 30) return [0, 0]; const a = line[k - 1], b = line[k], l = Math.hypot(b.x - a.x, b.z - a.z) || 1; return [((b.x - a.x) / l) * 0.35, ((b.z - a.z) / l) * 0.35]; }
/** Over the covered drain of the tar pit? */ export const overDrain = (x: number, z: number, pad = 0) => Math.abs(x - PIT.x) < 2.8 + pad && z - PIT.z > PIT.from - pad && z - PIT.z < PIT.to + pad;
/** Height of the floor of the drain, d metres south of the middle of the pit. */ export const drainY = (d: number) => lerp(PIT.low, PIT.out, clamp((d - PIT.bowl) / (PIT.end - PIT.bowl), 0, 1));
export interface Bog { land: Land; things: Things; road: Mark[]; tram: Mark[] }
let made: Bog | null = null;
export function suosaaret(): Bog {
  if (made) return made; const land = new Land(SIZE, true), pt = (l: readonly (readonly [number, number, number?])[], w: number): Pt[] => l.map(([x, z, y]) => [x, z, y === undefined ? { w } : { y, w }]); land.tide = new Float32Array(land.n * land.n).fill(DRY);
  land.each((x, z, i) => { land.h[i] = lie(x, z); });
  /* what grows on it decides what the ground is made of */
  land.each((x, z, i) => { const g = noise(x / 6, z / 6, 54), f = noise(x / 2.6, z / 2.6, 55), main = mainland(x, z), r = rib(x, z), isle = Math.max(...ISLES.map((q) => inland(q, x, z))); let s: SurfaceId;
    if (main > 0.4) s = g > 0.3 ? 5 : 7; else if (isle > 1.5) { const id = ISLES.reduce((a, b) => (inland(b, x, z) > inland(a, x, z) ? b : a)).id; s = id === 'barns' ? (g > 0.5 ? 5 : 10) : id === 'croft' ? (g > 0.25 ? 10 : 5) : id === 'tar' ? (f > 0.1 ? 7 : 6) : id === 'ridge' ? (g > 0.2 ? 5 : 7) : g > 0.1 ? 5 : 7; } else s = r > 0.45 ? (f > 0.25 ? 5 : 7) : g + 0.3 * f > 0.34 ? 5 : 10; land.surf[i] = s; });
  /* black pools in the hollows */ land.each((x, z, i) => { if (mainland(x, z) < 0.3 && land.h[i] < POOLS + 0.1 && Math.max(...ISLES.map((q) => inland(q, x, z))) < -1) { land.tide![i] = POOLS; if (land.h[i] < POOLS - 0.05) land.surf[i] = 3; } });
  const tram = land.road(pt(TRAM, 1.5), { half: 1.5, soft: 2.6, grade: 0.12, surface: 6 }), road = land.road(pt(ROAD, 1.9), { half: 1.9, soft: 2.4, grade: 0.16, surface: 1 });
  line = land.brook(BROOK.map(([x, z]): Pt => [x, z, { w: 2.1, b: 2.4 }]), () => LEVEL, () => 0.6);
  /* under the duckboards the ridges of moss are trodden flat */ for (const l of BOARDS) for (let q = 0; q + 1 < l.length; q++) { const [a, b] = l[q], [c, e] = l[q + 1], n = Math.ceil(Math.hypot(c - a, e - b)); for (let k = 0; k <= n; k++) land.around(lerp(a, c, k / n), lerp(b, e, k / n), 2.6, (i, d) => { if (land.h[i] > 0.16 && land.h[i] < 1 && land.surf[i] !== 1 && land.surf[i] !== 6) land.h[i] = lerp(land.h[i], 0.16, smoothstep(2.6, 0.9, d)); }); }
  for (const [, x, z, , r] of HOUSES) land.pad(x, z, r, 0, 0.5);
  for (const d of DITCHES) land.gully(d.pts.map(([x, z]): Pt => [x, z]), d.deep, 0.9, 1.7);
  /* a little black water stands in the ditches */ land.each((x, z, i) => { if (land.h[i] < -0.72 && land.tide![i] === DRY) land.tide![i] = LEVEL - 0.08; });
  land.trenches(TRENCH, 1.3); for (const [x, z, r, d] of CRATERS) land.crater(x, z, r, d);
  /* where the ground was dug below the level of the pools there is water in it, except where a ditch leads it to the brook */
  for (const [x, z, r] of CRATERS) if (land.height(x + r + 2.5, z) < 0.75) land.around(x, z, r + 0.6, (i) => { if (land.tide![i] === DRY) land.tide![i] = Math.max(POOLS - 0.25, land.height(x, z) + 0.3); });
  /* the drain of the tar pit: a narrow cut with straight sides, hidden below its cover */ const P = PIT;
  land.each((x, z, i) => { const s = Math.abs(x - P.x), d = z - P.z; if (d < P.bowl - 1.5 || d > P.end + 1 || s > 1.6) return; const y = drainY(d); if (land.h[i] > y) { land.h[i] = y; land.surf[i] = 3; } });
  land.around(P.x, P.z, P.bowl + 1, (i) => { land.surf[i] = 3; });
  const things = new Things(land, new Rng(58)); dress(things, land, { road, tram }); return (made = { land, things, road, tram });
}
void BASES;
